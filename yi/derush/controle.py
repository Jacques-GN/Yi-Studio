"""Le contrôle chiffré de la voix livrée : ce que la porte du dérush mesure.

La voix livrée est retranscrite par une lecture neuve (jamais une reprojection des temps du rush), puis comparée aux mots
attendus (la transcription du rush moins les retraits). On compte :

- mots coupés : jointure qui entame un mot gardé ou laisse entendre un bout de mot retiré, mot attendu absent de la
  lecture neuve (hors simple graphie), mot interrompu « - » resté, mot gardé mis en sourdine ;
- bruits : bruits hors parole dans une pause, collés à un mot ou hors morceau ;
- pauses : pauses entendues plus longues que `pause_max_s`, sauf après un suspens écrit dans le script ;
- redites : suites redites à moins de `redite_fenetre_mots` mots, sauf si le script les écrit ;
- morceaux muets : morceaux gardés plus courts que `morceau_min_s` sans aucun mot (une image muette) ;
- jointures lentes : silence entendu à une jointure au-delà de `jointure_max_s`.
"""
import bisect
import difflib
import re
import unicodedata

import numpy as np

from . import acoustique as ac
from .editorial import script_parle
from .resserrage import silences_jointures

COUPE_DB, COUPE_FEN = 25.0, 0.020                         # une coupe « dans le son » : fond + 25 dB des deux côtés
AIGU_AVANT_DB, AIGU_APRES_DB, AIGU_FEN = 15.0, 10.0, 0.025
HOMOPHONES = [{"ces", "ses"}, {"et", "eh", "est"}, {"t", "tu"}, {"a", "ah"}, {"ou", "où"}, {"ce", "se"}, {"c", "s"},
              {"sa", "ca"}, {"la", "l"}, {"mais", "mes"}, {"on", "ont"}]


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower().replace("’", "'")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", s)


def jetons(texte):
    """« l'IA » → ['l', 'ia'] ; « 14 » → ['14'] ; ponctuation seule → []."""
    t = re.sub(r"(\w')", r"\1 ", unicodedata.normalize("NFC", texte.lower()).replace("’", "'"))
    return [n for n in (norm(x) for x in t.split()) if n]


def phonetique(jeton):
    """Rapproche deux graphies d'un même nom (« Gemini » et « Jémini », « Notion » et « Nauchone »)."""
    j = jeton.replace("ph", "f").replace("y", "i").replace("ou", "u").replace("k", "c").replace("qu", "c")
    return re.sub(r"(.)\1+", r"\1", j)


def graphie(a, b):
    """Écart d'écriture seulement : chiffres contre lettres, homophones, noms propres approchés."""
    ja, jb = " ".join(a), " ".join(b)
    if any(ch.isdigit() for ch in ja + jb):
        return True
    if len(a) == len(b) and all(x == y or any({x, y} <= h for h in HOMOPHONES)
                                or (min(len(x), len(y)) >= 4 and difflib.SequenceMatcher(None, x, y).ratio() >= 0.6)
                                for x, y in zip(a, b)):
        return True
    return difflib.SequenceMatcher(None, "".join(a), "".join(b)).ratio() >= 0.75


class Correspondance:
    """Morceaux gardés (ligne globale) ↔ temps de la voix livrée."""

    def __init__(self, garder, fondu):
        self.g = garder
        f = int(ac.SR * fondu) / ac.SR
        self.starts, pos = [], 0.0
        for i, (a, b) in enumerate(garder):
            self.starts.append(pos - (f if i else 0.0))
            pos = self.starts[-1] + (b - a)
        self.duree = pos

    def vers_source(self, t):
        k = bisect.bisect_right(self.starts, t) - 1
        if k < 0:
            return None
        s = self.g[k][0] + (t - self.starts[k])
        return s if s <= self.g[k][1] + 1e-6 else None

    def vers_sortie(self, s):
        for (a, b), st in zip(self.g, self.starts):
            if a - 1e-6 <= s <= b + 1e-6:
                return st + (s - a)
        return None

    def vers_sortie_proche(self, s):
        best, bd = None, 1e9
        for (a, b), st in zip(self.g, self.starts):
            if a <= s <= b:
                return st + (s - a)
            d = min(abs(s - a), abs(s - b))
            if d < bd:
                best, bd = (st if abs(s - a) < abs(s - b) else st + (b - a)), d
        return best


def _redites(vmots, script_txt, fenetre):
    """Suites redites dans la lecture neuve, hors répétitions écrites dans le script."""
    sc_toks = [phonetique(t) for w in script_parle(script_txt) for t in jetons(w)] if script_txt else []
    sc = " " + " ".join(sc_toks) + " "
    pos_sc = {}
    for k, t_ in enumerate(sc_toks):
        pos_sc.setdefault(t_, []).append(k)

    def ecrit_deux_fois(gram):
        n = len(gram)
        ps = [k for k in pos_sc.get(gram[0], []) if sc_toks[k:k + n] == gram]
        return any(b - a <= 30 + n for a, b in zip(ps, ps[1:]))

    def proche_du_script(toks_):
        n = len(toks_)
        if n < 3 or not sc_toks:
            return 0.0
        premiers, best = set(toks_[:2]), 0.0
        for k in range(len(sc_toks) - n + 1):
            if sc_toks[k] in premiers:
                best = max(best, difflib.SequenceMatcher(None, toks_, sc_toks[k:k + n + 2], autojunk=False).ratio())
        return best

    toks = [(phonetique(t), w) for w in vmots for t in jetons(w["text"])]
    tt = [t for t, _ in toks]
    redites, pris = [], set()
    for n in (5, 4, 3, 2):
        for i in range(len(tt) - n):
            gram = tt[i:i + n]
            for j in range(i + n, min(len(tt) - n + 1, i + n + fenetre)):
                if tt[j:j + n] != gram or any(k in pris for k in range(i, j + n)):
                    continue
                seg = " " + " ".join(tt[i:j + n]) + " "
                if seg in sc or ecrit_deux_fois(gram) or (n == 2 and gram[0] == gram[1]):
                    continue
                if proche_du_script(tt[i:j + n]) >= 0.85:
                    continue
                pris.update(range(i, j + n))
                redites.append({"t": round(toks[i][1]["start"], 2), "t2": round(toks[j][1]["start"], 2),
                                "texte": " ".join(w["text"] for w in vmots
                                                  if toks[i][1]["start"] <= w["start"] <= toks[j + n - 1][1]["start"])})
                break
    return sorted(redites, key=lambda r: r["t"])


def evaluer(decisions, mots, retires, A, y, lecture, r, script_txt="", suspens=(), voulues=()):
    """Mesure la voix livrée `y` contre les décisions. `lecture` : transcription canonique neuve de la voix.

    Rend {compteurs, listes}."""
    garder, sourd, fondu = decisions["garder"], decisions["sourdines"], r["fondu_s"]
    C = Correspondance(garder, fondu)
    gardes = [(i, w) for i, w in enumerate(mots) if w["type"] == "word" and i not in retires and norm(w["text"])
              and garder[0][0] - 0.05 <= w["start"] and w["end"] <= garder[-1][1] + 0.05]
    retires_l = [(i, w) for i, w in enumerate(mots) if w["type"] == "word" and i in retires and norm(w["text"])]
    st_g, st_r = [w["start"] for _, w in gardes], [w["start"] for _, w in retires_l]

    def contexte(t, n=4):
        s = C.vers_source(t) if t is not None else None
        if s is None:
            return ""
        k = bisect.bisect_left(st_g, s)
        return " ".join(w["text"] for _, w in gardes[max(0, k - n):k]) + " ‖ " + " ".join(w["text"] for _, w in gardes[k:k + n])

    juge = ac.Juge.creer()
    p = ac.profils(y)
    plancher = ac.fond(p)
    ils, parole = ac.parole(p, plancher, y, juge)
    listes = {}

    # pauses
    pauses = []
    for g, d in zip(ils, ils[1:]):
        t0, t1 = ac.t_trame(g["j"]), ac.t_trame(d["i"])
        if t1 - t0 > r["pause_max_s"]:
            s = C.vers_source(t0)
            k = bisect.bisect_left(st_g, s) if s is not None else 0
            apres_suspens = k > 0 and gardes[k - 1][0] in suspens and t1 - t0 <= r["pause_effet_max_s"]
            pauses.append({"t": round(t0, 2), "duree_s": round(t1 - t0, 3), "suspens_ecrit": apres_suspens,
                           "contexte": contexte(t0 + 0.01)})
    listes["pauses"] = [x for x in pauses if not x["suspens_ecrit"]]

    # bruits hors parole, classés
    bruits = []
    for i, j in ac.runs((p["tot"] > plancher + r["bruit_db"]) & ~parole):
        if (j - i) * ac.PAS < r["bruit_min_s"]:
            continue
        b = {"t": round(ac.t_trame(i), 3), "fin": round(ac.t_trame(j), 3), "crete_db": round(float(p["tot"][i:j].max()) - plancher, 1)}
        s0, s1 = C.vers_source(b["t"]), C.vers_source(b["fin"])
        if s0 is None or s1 is None:
            b["classe"] = "hors_morceau"
        else:
            k = bisect.bisect_left(st_g, s0)
            b["classe"] = "pause"
            for _, w in gardes[max(0, k - 3):k + 3]:
                if w["start"] < s1 and w["end"] > s0:
                    b["classe"], b["mot"] = "dans_mot", w["text"]
                    break
                if min(abs(w["start"] - s1), abs(s0 - w["end"])) < 0.06:
                    b["classe"], b["mot"] = "colle_mot", w["text"]
        b["contexte"] = contexte(b["t"])
        bruits.append(b)
    listes["bruits"] = [b for b in bruits if b["classe"] != "dans_mot"]

    # jointures réelles (mot entamé, bout de mot retiré audible), mesurées sur le rush
    sp, aigu = A.tot, A.aig

    def du_son(t0, t1):
        return ac.moyenne_db(sp, t0, t1) > A.fond + 20 or ac.moyenne_db(aigu, t0, t1) > A.faig + 15
    reelles = []
    for n in range(len(garder) - 1):
        fs, ds = garder[n][1], garder[n + 1][0]
        raisons = []
        kf, kd = bisect.bisect_left(st_g, fs), bisect.bisect_left(st_g, ds)
        for _, w in gardes[max(0, kf - 2):kf + 1]:
            if w["start"] < fs - 0.03 and w["end"] > fs + 0.03 and du_son(fs, min(w["end"], fs + 0.08)):
                raisons.append(f"fin qui entame « {w['text']} »")
        for _, w in gardes[max(0, kd - 1):kd + 2]:
            if w["start"] < ds - 0.03 and w["end"] > ds + 0.03 and du_son(max(w["start"], ds - 0.08), ds):
                raisons.append(f"attaque qui entame « {w['text']} »")
        kf, kd = bisect.bisect_left(st_r, fs), bisect.bisect_left(st_r, ds)
        for _, w in retires_l[max(0, kf - 2):kf + 2]:
            if w["start"] < fs - 0.04 < w["end"] and w["start"] > garder[n][0] and du_son(max(w["start"], fs - 0.08), fs):
                raisons.append(f"début du mot retiré « {w['text']} » audible")
        for _, w in retires_l[max(0, kd - 2):kd + 2]:
            if w["end"] > ds + 0.04 > w["start"] and w["end"] < garder[n + 1][1] and du_son(ds, min(w["end"], ds + 0.08)):
                raisons.append(f"fin du mot retiré « {w['text']} » audible")
        if raisons:
            reelles.append({"t": round(C.starts[n + 1], 2), "raison": " ; ".join(raisons), "contexte": contexte(C.starts[n + 1])})
    listes["jointures_reelles"] = reelles

    en_sourdine = []
    for z in sourd:
        k = bisect.bisect_left(st_g, z[0])
        for _, w in gardes[max(0, k - 2):k + 2]:
            rec = min(z[1], w["end"]) - max(z[0], w["start"])
            if rec > 0.02 and z[2] < -6:
                t = C.vers_sortie(max(z[0], w["start"]))
                if t is not None:
                    en_sourdine.append({"t": round(t, 2), "mot": w["text"], "gain_db": z[2]})
    listes["mots_en_sourdine"] = en_sourdine

    # lecture neuve : mots perdus, interrompus, redites
    vmots = [w for w in lecture["words"] if w.get("type") == "word" and w.get("start") is not None and norm(w["text"])]
    attendus = [(t, w) for _, w in gardes for t in jetons(w["text"])]
    entendus = [(t, w) for w in vmots for t in jetons(w["text"])]
    sm = difflib.SequenceMatcher(None, [t for t, _ in attendus], [t for t, _ in entendus], autojunk=False)
    perdus, en_trop = [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        A_, B_ = [t for t, _ in attendus[i1:i2]], [t for t, _ in entendus[j1:j2]]
        if op == "replace" and graphie(A_, B_):
            continue
        if i2 > i1:
            t = C.vers_sortie_proche(attendus[i1][1]["start"])
            perdus.append({"t": round(t, 2) if t is not None else None, "attendu": " ".join(A_), "entendu": " ".join(B_),
                           "contexte": contexte(t)})
        else:
            en_trop.append({"t": round(entendus[j1][1]["start"], 2), "entendu": " ".join(B_)})
    listes["mots_perdus"], listes["mots_en_trop"] = perdus, en_trop
    listes["mots_interrompus"] = [{"t": round(w["start"], 2), "texte": w["text"]} for w in vmots
                                  if re.search(r"-$", w["text"].rstrip(",.?!"))]
    voulues_n = [norm(v) for v in voulues if norm(v)]
    listes["redites"] = [x for x in _redites(vmots, script_txt, r["redite_fenetre_mots"])
                         if not any(v in norm(x["texte"]) for v in voulues_n)]

    # morceaux muets et jointures lentes
    avec_mot = set()
    for _, w in gardes:
        m = (w["start"] + w["end"]) / 2
        k = bisect.bisect_right([g[0] for g in garder], m) - 1
        if k >= 0 and garder[k][0] - 0.02 <= m <= garder[k][1] + 0.02:
            avec_mot.add(k)
    listes["morceaux_muets"] = [{"t": round(C.starts[k], 2), "duree_s": round(b - a, 3)}
                                for k, (a, b) in enumerate(garder) if b - a < r["morceau_min_s"] and k not in avec_mot]
    silences, _ = silences_jointures(y, C.starts, int(ac.SR * fondu) / ac.SR)
    listes["jointures"] = [{"t": round(C.starts[k + 1], 2), "silence_s": round(q + t, 3)} for k, (q, t) in enumerate(silences)]
    listes["jointures_lentes"] = [j for j in listes["jointures"] if j["silence_s"] > r["jointure_max_s"]]

    compteurs = {
        "mots_coupes": len(reelles) + len(perdus) + len(listes["mots_interrompus"]) + len(en_sourdine),
        "bruits": len(listes["bruits"]),
        "pauses": len(listes["pauses"]),
        "redites": len(listes["redites"]),
        "morceaux_muets": len(listes["morceaux_muets"]),
        "jointures_lentes": len(listes["jointures_lentes"]),
    }
    infos = {"duree_s": round(len(y) / ac.SR, 3), "morceaux": len(garder), "jointures": len(garder) - 1,
             "mots_attendus": len(attendus), "mots_entendus": len(entendus), "alignement": round(sm.ratio(), 4),
             "pause_mediane_s": round(float(np.median([ac.t_trame(d["i"]) - ac.t_trame(g["j"]) for g, d in zip(ils, ils[1:])])), 3)
             if len(ils) > 1 else None,
             "silence_max_jointure_s": max((j["silence_s"] for j in listes["jointures"]), default=0.0)}
    return {"compteurs": compteurs, "infos": infos, "listes": listes}
