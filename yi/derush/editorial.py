"""L'éditorial du dérush : le transcript indexé que l'assistant juge, et la validation de ses retraits.

L'assistant (Claude, ChatGPT ou un autre) lit `transcript.txt`, où chaque mot porte son indice, et écrit `retraits.json` :

    {"retraits": [{"du": 12, "au": 18, "type": "prise_abandonnee", "raison": "…", "confiance": "sure"|"doute"}],
     "suspens": [indices de mots suivis d'un suspens écrit « ... » dans le script]}

Le texte de chaque retrait est relu ici depuis les indices, jamais recopié de la réponse. Ce module ne juge rien : il
prépare la lecture, repère les candidats évidents et refuse un fichier incohérent.
"""
import re
import unicodedata

TYPES = ("prise_abandonnee", "repetition", "faux_depart", "begaiement", "hesitation", "regie", "respiration", "bruit")
CONFIANCES = ("sure", "doute")
HESITATIONS = {"euh", "heu", "euhm", "hum", "hmm", "hm", "mmh", "mh", "mm", "bah", "ben"}
BLOC_MOTS = 500


class RetraitsInvalides(ValueError):
    pass


def norm(s):
    s = unicodedata.normalize("NFKD", str(s).lower().replace("’", "'")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", s)


def script_parle(texte):
    """Les mots dits d'un script Markdown : sans titres, séparateurs, didascalies [..] ni gras."""
    lignes = []
    for ligne in (texte or "").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith(("#", "---")) or (ligne.startswith("[") and ligne.endswith("]")):
            continue
        lignes.append(re.sub(r"\[[^\]]*\]", "", ligne).replace("**", ""))
    return " ".join(lignes).split()


def mots_avant_suspens(texte):
    """Couples (mot précédent, mot) suivis dans le script d'un suspens écrit « ... » ou « … »."""
    txt = " ".join(script_parle(texte))
    return {(norm(m.group(1)), norm(m.group(2)))
            for m in re.finditer(r"([\w'’-]+)[,;:]?\s+([\w'’-]+)\s*(\.\.\.|…)", txt)}


def filtrer_suspens(suspens, mots, script):
    """Garde un suspens seulement si le script écrit bien « ... » après ce mot (sans script : tous)."""
    if not script:
        return set(suspens)
    ecrits = mots_avant_suspens(script)

    def precedent(i):
        return next((norm(mots[k]["text"]) for k in range(i - 1, max(-1, i - 4), -1)
                     if mots[k]["type"] == "word" and norm(mots[k]["text"])), "")
    return {i for i in suspens if 0 <= i < len(mots) and (precedent(i), norm(mots[i]["text"])) in ecrits}


def transcript_indexe(mots):
    """Le transcript à juger : « indice:mot », blancs ≥ 0,25 s notés ‖0.62s‖, événements entre accolades, un en-tête par
    bloc d'environ 500 mots et à chaque changement de rush."""
    out, ligne, prev, n_mots = [], [], None, 0
    for i, w in enumerate(mots):
        if w["type"] == "word" and n_mots % BLOC_MOTS == 0:
            if ligne:
                out.append(" ".join(ligne))
                ligne = []
            out.append(f"\n=== bloc {n_mots // BLOC_MOTS + 1} (à partir de l'indice {i}) ===")
        if prev is not None:
            gap = w["start"] - prev["end"]
            if prev["rush"] != w["rush"]:
                out.append(" ".join(ligne))
                out.append(f"=== changement de rush : {w['rush']} ===")
                ligne = []
            elif gap >= 0.25:
                ligne.append(f"‖{gap:.2f}s‖")
            if gap >= 0.8 and ligne:
                out.append(" ".join(ligne))
                ligne = []
        if w["type"] == "audio_event":
            ligne.append(f"{{{i}:{w['text']}}}")
        else:
            if not ligne:
                ligne.append(f"@{w['start']:.1f}s")
            ligne.append(f"{i}:{w['text']}")
            n_mots += 1
        prev = w
    out.append(" ".join(ligne))
    return "\n".join(l for l in out if l.strip()) + "\n"


# Les génériques de sous-titres que whisper invente sur un silence (appris sur des émissions sous-titrées)
HALLUCINATIONS = ("soustitrage", "soustitresrealises", "mercidavoirregarde", "abonnezvous", "thanksforwatching",
                  "subtitlesby", "amaraorg")


def hallucinations(mots, idx, toks):
    """Les suites de mots qui commencent par une formule connue de whisper sur un silence : signalées comme `bruit`."""
    out, k = [], 0
    while k < len(toks):
        n = next((j for j in range(1, 6) if "".join(toks[k:k + j]) in HALLUCINATIONS), 0)
        if not n:
            k += 1
            continue
        fin = k + n
        while fin < len(toks) and fin < k + n + 2 and not mots[idx[fin - 1]]["text"].rstrip().endswith((".", "!", "?")):
            fin += 1   # la formule va jusqu'au bout de sa phrase (« Sous-titrage Société Radio-Canada »)
        out.append({"du": idx[k], "au": idx[fin - 1], "type": "bruit",
                    "texte": " ".join(mots[i]["text"] for i in idx[k:fin]) + " (formule inventée par whisper ?)"})
        k = fin
    return out


def candidats(mots, fenetre=12):
    """Repères évidents pour l'assistant : mots interrompus, hésitations, redites proches, événements sonores."""
    out = []
    idx = [i for i, w in enumerate(mots) if w["type"] == "word" and norm(w["text"])]
    toks = [norm(mots[i]["text"]) for i in idx]
    for k, i in enumerate(idx):
        texte = mots[i]["text"].strip()
        if texte.rstrip(",.?!").endswith("-"):
            out.append({"du": i, "au": i, "type": "faux_depart", "texte": texte})
        elif toks[k] in HESITATIONS:
            out.append({"du": i, "au": i, "type": "hesitation", "texte": texte})
    pris = set()
    for n in (4, 3, 2, 1):
        for a in range(len(toks) - n):
            gram = toks[a:a + n]
            if n == 1 and len(gram[0]) < 3:
                continue
            for b in range(a + n, min(len(toks) - n + 1, a + n + fenetre)):
                if toks[b:b + n] == gram and not any(k in pris for k in range(a, b + n)):
                    pris.update(range(a, b + n))
                    out.append({"du": idx[a], "au": idx[b + n - 1], "type": "repetition",
                                "texte": " ".join(mots[i]["text"] for i in idx[a:b + n])})
                    break
    out += [{"du": i, "au": i, "type": "bruit", "texte": w["text"]} for i, w in enumerate(mots) if w["type"] == "audio_event"]
    out += hallucinations(mots, idx, toks)
    return sorted(out, key=lambda c: (c["du"], c["au"]))


def texte_de(mots, du, au):
    return " ".join(mots[i]["text"] for i in range(du, au + 1) if mots[i]["type"] == "word")


def valider(donnees, mots):
    """Retraits validés et triés, texte relu depuis les indices. Lève RetraitsInvalides avec un message lisible."""
    if not isinstance(donnees, dict) or not isinstance(donnees.get("retraits"), list):
        raise RetraitsInvalides("retraits.json : un objet {\"retraits\": [...], \"suspens\": [...]} est attendu")
    retraits = []
    for n, r in enumerate(donnees["retraits"]):
        if not isinstance(r, dict):
            raise RetraitsInvalides(f"retrait {n} : objet attendu")
        du, au = r.get("du"), r.get("au")
        if not (isinstance(du, int) and isinstance(au, int) and 0 <= du <= au < len(mots)):
            raise RetraitsInvalides(f"retrait {n} : indices du={du} au={au} hors du transcript (0 à {len(mots) - 1})")
        if r.get("type") not in TYPES:
            raise RetraitsInvalides(f"retrait {n} : type parmi {', '.join(TYPES)}")
        confiance = r.get("confiance", "sure")
        if confiance not in CONFIANCES:
            raise RetraitsInvalides(f"retrait {n} : confiance « sure » ou « doute »")
        bornes = {}
        for cle in ("debut_s", "fin_s"):     # M5 : borne forcée quand la transcription colle deux prises
            if r.get(cle) is not None:
                if not isinstance(r[cle], (int, float)):
                    raise RetraitsInvalides(f"retrait {n} : {cle} en secondes de la ligne globale")
                bornes[cle] = float(r[cle])
        retraits.append({"du": du, "au": au, "type": r["type"], "confiance": confiance,
                         "raison": str(r.get("raison", "")).strip(), "texte": texte_de(mots, du, au), **bornes})
    retraits.sort(key=lambda r: (r["du"], r["au"]))
    for a, b in zip(retraits, retraits[1:]):
        if b["du"] <= a["au"]:
            raise RetraitsInvalides(f"retraits qui se chevauchent : {a['du']}-{a['au']} et {b['du']}-{b['au']}")
    suspens = donnees.get("suspens", [])
    if not isinstance(suspens, list) or not all(isinstance(i, int) and 0 <= i < len(mots) for i in suspens):
        raise RetraitsInvalides("suspens : liste d'indices de mots attendue")
    retires = {i for r in retraits for i in range(r["du"], r["au"] + 1)}
    if not any(w["type"] == "word" and i not in retires for i, w in enumerate(mots)):
        raise RetraitsInvalides("les retraits couvrent tous les mots : rien ne resterait")
    sortie = {"retraits": retraits, "suspens": sorted(set(suspens) - retires)}
    # M5 : garder_s, passages gardés même sans mot lu (deux prises fondues en une) ; retirer_s, sons sans mot retirés
    # à la demande du créateur (un souffle collé à un mot qu'il a entendu)
    for cle in ("garder_s", "retirer_s"):
        plages = donnees.get(cle, [])
        if not isinstance(plages, list) or not all(isinstance(g, list) and len(g) == 2
                                                   and all(isinstance(t, (int, float)) for t in g) and g[0] < g[1]
                                                   for g in plages):
            raise RetraitsInvalides(f"{cle} : liste de [début, fin] en secondes de la ligne globale attendue")
        if plages:
            sortie[cle] = sorted([float(a), float(b)] for a, b in plages)
    return sortie


def begaiements_colles(mots, retraits, A):
    """Bégaiement collé en un seul jeton par la transcription (« L'entrepr-l'entreprise ») : le mot garde son indice mais
    commence au creux d'énergie qui sépare les deux morceaux ; le faux départ devient de la pause, coupée. Modifie `mots`."""
    retires = {k for r in retraits for k in range(r["du"], r["au"] + 1)}
    faits = []
    for i, w in enumerate(mots):
        m_ = re.match(r"^(\S+?)-+(\S+)$", w["text"])
        if w["type"] != "word" or not m_ or i in retires:
            continue
        a_, b_ = norm(m_.group(1)), norm(m_.group(2))
        if len(a_) >= 2 and b_.startswith(a_) and len(b_) > len(a_) and w["end"] - w["start"] > 0.4:
            t_ = A.creux(w["start"] + 0.12, w["end"] - 0.25)
            faits.append({"indice": i, "texte": w["text"], "debut": w["start"], "nouveau_debut": round(t_ + 0.01, 3)})
            w["start"] = round(t_ + 0.01, 3)
            w["text"] = m_.group(2)
    return faits


def mots_etires(mots, ilots, attente_s=1.5):
    """Un mot que la transcription étire sur une longue attente muette est ramené au dernier îlot avant le trou."""
    ils = sorted((d["a"], d["b"]) for d in ilots)
    faits = []
    for i, w in enumerate(mots):
        if w["type"] != "word" or w["end"] - w["start"] < attente_s:
            continue
        bord = w["start"]
        for a, b in ((a, b) for a, b in ils if b > w["start"] and a < w["end"]):
            if a - bord >= attente_s:
                break
            bord = max(bord, b)
        if w["end"] - bord >= attente_s:
            faits.append({"indice": i, "texte": w["text"], "fin": w["end"], "nouvelle_fin": round(max(bord, w["start"] + 0.15), 3)})
            w["end"] = round(max(bord, w["start"] + 0.15), 3)
    return faits
