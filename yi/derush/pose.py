"""La pose des coupes M4 : des mots retirés (indices) aux morceaux de son gardés, en boucle fermée.

1. Chaque mot gardé est rattaché à ses îlots de parole. Entre deux mots gardés d'un même îlot, sans retrait, rien n'est
   coupé. Sinon la pause gardée est ramenée à la cible de sa catégorie (phrase, fin, question, suspens écrit), avec de la
   matière prise uniquement dans le calme : un souffle ou un bruit est retiré entier, ou gardé entier en sourdine.
2. Chaque borne est vérifiée par les critères du contrôle (pas de coupe dans le son, pas d'aigus forts des deux côtés)
   et déplacée vers le point propre le plus proche.
3. Boucle fermée : la voix est reconstruite en mémoire (sourdines et fondus), mesurée avec le même détecteur d'îlots que
   le contrôle ; les pauses trop longues sont raccourcies de leur excès, les bruits hors parole mis en sourdine.

Les temps sont sur la ligne globale (rushes bout à bout). Les constantes de ce fichier décrivent la forme d'une voix
(consonnes, plosives, expirations) mesurée sur le banc ; les cibles de rythme viennent des réglages.
"""
import bisect

import numpy as np

from . import acoustique as ac

SR = ac.SR
QUEUE = 0.120          # une queue de mot s'arrête au plus 120 ms après le dernier voisement
PONCT = set("«»:;?!.,…%–-\"'")
TYPE_JOURNAL = {"prise_abandonnee": "repetition", "begaiement": "faux_depart"}


class Acoustique:
    """Profils et îlots de la ligne globale, avec les bords d'îlots affinés pour la coupe."""

    def __init__(self, p, meta):
        self.p, self.m = p, meta
        self.fond, self.faig = meta["fond"], meta["fond_aigus"]
        self.tot, self.aig = p["tot"], p["aig"]
        self.v = ac.voise(p, self.fond)
        self.sm = np.convolve(self.tot, np.ones(3) / 3, mode="same")   # 15 ms lissé
        self.evs = meta["evenements"]
        self._evs_a = [e["a"] for e in self.evs]
        self.ilots = [dict(d) for d in meta["ilots"]]
        for d in self.ilots:
            self._affine(d)
        self._a2s = [d["a2"] for d in self.ilots]

    def k(self, t):
        return int(np.clip(ac.k_temps(t), 0, len(self.tot) - 1))

    def t(self, k):
        return ac.t_trame(k)

    def _debut_evenement(self, a):
        """Début de l'événement sonore qui contient (ou touche) le bord d'îlot a."""
        i = bisect.bisect_right(self._evs_a, a + 0.005) - 1
        debut = a
        while i >= 0 and self.evs[i]["b"] >= a:
            debut = min(debut, self.evs[i]["a"])
            i -= 1
        return debut

    def _affine(self, d):
        """Bords d'îlot pour la coupe.

        Attaque : jusqu'à 150 ms avant le premier voisement, dans l'événement ; si un creux net sépare un souffle non
        voisé de l'attaque (inspiration collée), la borne va au creux et l'inspiration est retirée entière ; sinon,
        prolongation jusqu'au vrai calme (fond + 6 dB, 60 ms au plus).
        Queue : au plus QUEUE après le dernier voisement ; une remontée sans voisement est gardée si c'est l'explosion d'une
        plosive (≤ 80 ms) ou le relâchement d'une consonne finale (≤ 0,26 s, aigus très forts), coupée au creux sinon."""
        n = len(self.tot)
        i, j = self.k(d["a"]), self.k(d["b"])
        vs = np.flatnonzero(self.v[i:j])
        longs = [a for a, b in ac.runs(self.v[i:j]) if b - a >= 10]
        fc = i + (longs[0] if longs else (vs[0] if len(vs) else int(0.09 / ac.PAS)))
        lc = i + vs[-1] if len(vs) else j - int(0.15 / ac.PAS)
        if (j - lc) * ac.PAS > 0.30:
            lc = j - int(0.15 / ac.PAS)
        d["coeur_a"], d["coeur_b"] = self.t(fc), self.t(lc)
        ev_a = self._debut_evenement(d["a"])
        sa = np.convolve(self.aig, np.ones(3) / 3, mode="same") if not hasattr(self, "_sa") else self._sa
        self._sa = sa
        # attaque
        a = max(ev_a, d["coeur_a"] - 0.15, d["a"] - 0.06)
        k0, k1 = self.k(max(ev_a - 0.02, d["a"] - 0.02, d["coeur_a"] - 0.35)), self.k(d["coeur_a"] - 0.02)
        creux = None
        if k1 - k0 > 6:
            for serie, marge, plafond in ((self.sm, 8, self.sm[fc] - 20), (sa, 15, self.faig + 22)):
                seg = serie[k0:k1]
                km = int(np.argmin(seg))
                court = all(b - a_ < 10 for a_, b in ac.runs(self.v[k0:k0 + km + 1]))
                if km > 1 and seg[:km].max() > seg[km] + marge and seg[km] < plafond and court:
                    t = self.t(k0 + km)
                    creux = t if creux is None else max(creux, t)
        if creux is not None:
            a = creux - 0.005
            d["creux_attaque"] = True
        else:
            k, kmin = self.k(a), self.k(a - 0.06)
            while k > kmin and self.tot[k - 1] > self.fond + 6:
                k -= 1
            a = self.t(k) - 0.01
        d["a2"] = a
        # queue
        kc = min(lc, n - 2)
        kq = min(n - 2, kc + int(QUEUE / ac.PAS))
        k, fin, raison = kc, None, "limite"
        while k < kq:
            if self.tot[k] <= self.fond + 6:
                fin, raison = k, "calme"
                break
            if (k > kc + 1 and self.tot[k] < self.fond + 25 and self.sm[k] <= self.sm[k - 1] and self.sm[k] < self.sm[k + 1]
                    and self.sm[k:k + 12].max() > self.sm[k] + 6 and not self.v[k:k + 10].any()):
                kk = k + 1
                while kk < n - 1 and self.tot[kk] > self.fond + 10:
                    kk += 1
                duree = (kk - k) * ac.PAS
                pic_aig = float(self.aig[k:kk].max()) - self.faig if kk > k else 0.0
                pic_tot = float(self.tot[k:kk].max()) - self.fond if kk > k else 0.0
                if duree <= 0.08:
                    fin, raison = kk, "plosive"
                elif duree <= 0.26 and pic_aig >= 50 and pic_tot <= 60:
                    fin, raison = kk, "relachement"
                else:
                    fin, raison = k, "expiration"
                break
            k += 1
        if fin is None:
            fin = k
        d["b2"] = self.t(fin) + (0.01 if raison in ("calme", "plosive", "relachement") else 0.0)
        d["queue"] = raison

    # îlots d'un mot (recherche par dichotomie, fichiers longs)

    def _voisins(self, w):
        i = bisect.bisect_left(self._a2s, w["start"] - 8)
        j = bisect.bisect_right(self._a2s, w["end"] + 1)
        return range(max(0, i), min(len(self.ilots), j))

    def ilot_de(self, w):
        best, bo = None, 0.0
        for n in self._voisins(w):
            d = self.ilots[n]
            o = min(d["b2"], w["end"] + 0.02) - max(d["a2"], w["start"] - 0.02)
            if o > bo:
                best, bo = n, o
        return best

    def ilots_du_mot(self, w):
        """Premier et dernier îlot touchés par le mot (un mot peut en couvrir deux)."""
        ns = [n for n in self._voisins(w)
              if min(self.ilots[n]["b2"], w["end"] + 0.02) - max(self.ilots[n]["a2"], w["start"] - 0.02) > 0.015]
        if not ns:
            n = self.ilot_de(w)
            return n, n
        return ns[0], ns[-1]

    # mesures locales

    def creux(self, t0, t1):
        """Point le plus calme (lissé) entre t0 et t1."""
        k0, k1 = self.k(min(t0, t1)), self.k(max(t0, t1))
        if k1 <= k0:
            return (t0 + t1) / 2
        return self.t(k0 + int(np.argmin(self.sm[k0:k1 + 1])))

    def bruits(self, t0, t1):
        """Bruits francs hors parole dans [t0, t1] : ≥ 40 ms à fond + 30 dB ou ≥ 20 ms à fond + 40 dB."""
        k0, k1 = self.k(t0), self.k(t1)
        out = []
        for seuil, dmin in ((30, 0.04), (40, 0.02)):
            for a, b in ac.runs(self.tot[k0:k1] > self.fond + seuil):
                if (b - a) * ac.PAS >= dmin:
                    out.append((self.t(k0 + a), self.t(k0 + b)))
        return out

    def sourdines(self, t0, t1):
        """Sourdines sur les bruits d'une pause gardée : crête ramenée à fond + 12 dB (au plus −40 dB), aigus à fond + 8."""
        out = []
        k0, k1 = self.k(t0), self.k(t1)
        for a, b in ac.runs(self.tot[k0:k1] > self.fond + 20):
            ta, tb = self.t(k0 + a), self.t(k0 + b) + ac.FEN / 2
            if tb - ta < 0.01:
                continue
            gain = min(self.fond + 12, -40.0) - float(self.tot[k0 + a:k0 + b].max())
            gain = min(gain, self.faig + 8 - float(self.aig[k0 + a:k0 + b].max()))
            if gain < -6:
                out.append([round(max(t0, ta - 0.012), 4), round(min(t1, tb + 0.012), 4), round(gain, 1)])
        return out

    def moy(self, v, t0, t1):
        return ac.moyenne_db(v, t0, t1)

    def dans_le_son(self, t):
        """Énergie > fond + 25 dB des deux côtés sur 20 ms : coupe en pleine voix."""
        return self.moy(self.tot, t - 0.02, t) > self.fond + 25 and self.moy(self.tot, t, t + 0.02) > self.fond + 25

    def suspect_fin(self, t):
        aig = self.moy(self.aig, t - 0.025, t) > self.faig + 15 and self.moy(self.aig, t, t + 0.025) > self.faig + 10
        return self.dans_le_son(t) or aig

    suspect_debut = dans_le_son

    def calme_en(self, t):
        k = self.k(t)
        return (self.tot[k] < self.fond + 12 and self.tot[max(0, k - 1)] < self.fond + 20
                and self.tot[min(len(self.tot) - 1, k + 1)] < self.fond + 20)

    def calme_avant(self, t, limite, seuil):
        k, kl = self.k(t) - 1, self.k(limite)
        while k > kl and self.tot[k] < self.fond + seuil:
            k -= 1
        return max(0.0, t - self.t(k + 1))


def points_sourdine(A, t0, t1, pas=0.005, marge=0.015):
    """Points de [t0, t1] dans une zone mise en sourdine, à plus de 15 ms de ses bords : y couper est aussi propre que
    couper dans le calme, puisque le son joué des deux côtés est au niveau du fond."""
    if t1 - t0 < 2 * marge:
        return []
    out = []
    for a, b, _ in A.sourdines(t0, t1):
        out += [float(t) for t in np.arange(a + marge, b - marge + 1e-4, pas)]
    return out


def etendre_sourdines(zs, debut=None, fin=None):
    """Une sourdine collée au bord d'un morceau déborde de 30 ms, pour que sa rampe tombe hors du son joué."""
    out = []
    for a, b, g in zs:
        if debut is not None and abs(a - debut) < 0.002:
            a = debut - 0.03
        if fin is not None and abs(b - fin) < 0.002:
            b = fin + 0.03
        out.append([round(a, 4), round(b, 4), g])
    return out


def categorie(w, i, suspens):
    txt = w["text"].strip()
    if i in suspens:
        return "effet"
    if txt.endswith(("?", "!", "…", "...")):
        return "question"
    if txt.endswith((".", ":")):
        return "fin"
    return "phrase"


def mots_gardes(mots, retire, A):
    """Les mots gardés (indice, mot), ponctuation isolée rattachée au mot précédent, îlots attachés."""
    garde = []
    for i, w in enumerate(mots):
        if w["type"] != "word" or i in retire:
            continue
        if all(ch in PONCT or ch.isspace() for ch in w["text"]) and w["text"].strip() != "%":
            if garde:
                j, pw = garde[-1]
                garde[-1] = (j, dict(pw, text=pw["text"] + w["text"].strip()))
            continue
        garde.append((i, dict(w)))
    for _, w in garde:
        w["ilot"] = A.ilot_de(w)
        w["ilot_a"], w["ilot_b"] = A.ilots_du_mot(w)
    return garde


def construire(mots, garde, retire, A, suspens, ajust, forcees, pauses, fondu):
    """Une passe de placement. ajust[ia] = secondes à retrancher de la pause qui suit le mot ia ; forcees = pauses
    naturelles à couper. Rend (garder, journal, sourdines, frontières)."""
    def bf(w):
        d = A.ilots[w["ilot_b"]] if w["ilot_b"] is not None else None
        return max(d["b2"], w["end"] - 0.03) if d else w["end"] + 0.1

    def bd(w):
        d = A.ilots[w["ilot_a"]] if w["ilot_a"] is not None else None
        return min(d["a2"], w["start"] - 0.02) if d else w["start"] - 0.05

    def ilot_b(w):
        return A.ilots[w["ilot_b"]]["b"] if w["ilot_b"] is not None else w["end"] + 0.1

    def ilot_a(w):
        return A.ilots[w["ilot_a"]]["a"] if w["ilot_a"] is not None else w["start"] - 0.05

    def comprime(k):
        """Temps de mot comprimés (passage parlé bas) : on ne s'y fie pas pour couper au milieu d'un îlot."""
        w_ = mots[k]
        n_ = len(w_["text"].strip(".,;:!?«» -"))
        d_ = w_["end"] - w_["start"]
        return w_["type"] == "word" and n_ >= 1 and (d_ < 0.03 or (n_ >= 4 and d_ < 0.07))

    garder, journal, sourd, frontieres = [], [], [], []
    debut = max(0.0, bd(garde[0][1]) - 0.03)
    # un faux départ en tête partage souvent l'îlot du premier mot gardé : jamais de matière avant le dernier mot retiré
    avant = [mots[k] for k in range(garde[0][0]) if k in retire and mots[k]["type"] in ("word", "audio_event")]
    if avant:
        w0 = garde[0][1]
        debut = min(max(debut, avant[-1]["end"] + 0.05, w0["start"] - 0.20), w0["start"] - 0.02)
    for n in range(len(garde) - 1):
        (ia, wa), (ib, wb) = garde[n], garde[n + 1]
        ret = sorted({id(retire[k]): retire[k] for k in range(ia + 1, ib)
                      if k in retire and mots[k]["type"] in ("word", "audio_event")}.values(), key=lambda r: r["du"])
        cat = categorie(wa, ia, suspens)
        cible, plafond = pauses[cat]
        meme = wa["ilot_b"] is not None and wa["ilot_b"] == wb["ilot_a"]
        if not ret and meme:
            continue
        colle_g = colle_d = False
        if ret:
            ks = [k for k in range(ia + 1, ib) if k in retire and mots[k]["type"] in ("word", "audio_event")]
            premier, dernier = mots[ks[0]], mots[ks[-1]]
            ip, idn = A.ilots_du_mot(premier)[0], A.ilots_du_mot(dernier)[1]
            colle_g = ip is not None and ip == wa["ilot_b"]
            colle_d = idn is not None and idn == wb["ilot_a"]
            if colle_d and (comprime(ks[-1]) or comprime(ib)) and wb["start"] - A.ilots[idn]["a2"] <= 0.5:
                colle_d = False
            if colle_g and (comprime(ks[0]) or comprime(ia)) and A.ilots[ip]["b2"] - wa["end"] <= 0.5:
                colle_g = False
            L = (A.creux(wa["end"] - 0.02, premier["start"] + 0.03) if colle_g
                 else (A.ilots[ip]["b2"] if ip is not None and ip == wa["ilot_b"] else bf(wa)))
            R = (A.creux(dernier["end"] - 0.03, wb["start"] + 0.02) if colle_d
                 else (A.ilots[idn]["a2"] if idn is not None and idn == wb["ilot_a"] else bd(wb)))
            R = max(R, L)
            cache_g = 0.0 if colle_g else max(0.0, L - ilot_b(wa))
            cache_d = 0.0 if colle_d else max(0.0, ilot_a(wb) - R)
        else:
            L, R = bf(wa), bd(wb)
            gap_ilots = ilot_a(wb) - ilot_b(wa)
            if R - L <= 0 and ia in forcees and wb["start"] - wa["end"] > 0.35:
                # îlots qui se touchent alors que la voix mesurée montre une pause trop longue : temps des mots
                L, R = wa["end"] + QUEUE, wb["start"] - 0.06
                gap_ilots = R - L
            if R - L <= 0:
                continue
            if max(gap_ilots, R - L) <= min(plafond, pauses["fin"][1]) and ia not in forcees:
                sourd.extend(A.sourdines(L, R))
                continue
            cache_g, cache_d = max(0.0, L - ilot_b(wa)), max(0.0, ilot_a(wb) - R)
            cible = min(cible, max(0.0, gap_ilots))
        voulu = max(0.0, cible - cache_g - cache_d - ajust.get(ia, 0.0)) + fondu
        note = []
        if ret:
            pa, pb = A.ilots_du_mot(premier)[0], A.ilots_du_mot(dernier)[1]
            borne_g = min(R, A.ilots[pa]["a2"] if pa is not None else premier["start"] - 0.05)
            borne_d = max(L, A.ilots[pb]["b2"] if pb is not None else dernier["end"] + 0.1)
        else:
            borne_g, borne_d = R, L
        # début du morceau suivant
        if ret and colle_d:
            deb_s = R
            cands = [t for t in np.arange(R - 0.015, min(wb["start"] + 0.02, R + 0.015), 0.005) if not A.suspect_debut(t)]
            if cands:
                deb_s = float(min(cands, key=lambda t: abs(t - R)))
            elif A.suspect_debut(deb_s):
                note.append("début suspect sans alternative (jonction dans un îlot)")
        else:
            voulu_y = min(A.calme_avant(R, L, 20), voulu * 0.4)
            cands = [t for t in np.arange(max(L, borne_d, R - voulu), R + 0.0001, 0.005)
                     if A.calme_en(t) and not A.suspect_debut(t)]
            zone_d = [t for t in points_sourdine(A, max(L, borne_d), R)
                      if t >= R - voulu - 0.05 and wa["end"] + 0.04 < t < wb["start"] - 0.03]
            if zone_d and (not cands or min(abs((R - t) - voulu_y) for t in cands) > 0.12):
                cands = cands + zone_d
            insp = wb["ilot_a"] is not None and A.ilots[wb["ilot_a"]].get("creux_attaque")
            if not cands and insp:
                cands = [R]      # inspiration collée séparée au creux : retirée entière
            if not cands:
                # fond très bas : le calme strict n'existe pas entre l'inspiration et l'attaque, on accepte fond + 22 dB
                haut = max(R, min(ilot_a(wb) - 0.01, wb["start"] - 0.03))
                cands = [t for t in np.arange(max(L, borne_d, R - 0.35), haut + 0.0001, 0.005)
                         if A.tot[A.k(t)] < A.fond + 22 and not A.suspect_debut(t)]
            if not cands:
                cands = [t for t in np.arange(max(L, borne_d), R + 0.0001, 0.005) if A.calme_en(t) and not A.suspect_debut(t)]
            if cands:
                deb_s = float(min(cands, key=lambda t: abs((R - t) - voulu_y)))
            else:
                k0, k1 = A.k(max(borne_d, R - 0.08)), A.k(R + 0.005)
                deb_s = A.t(k0 + int(np.argmin(A.sm[k0:k1 + 1]))) if k1 > k0 else R
                if A.dans_le_son(deb_s):
                    note.append("début suspect sans alternative")
        y = R - deb_s
        # fin du morceau courant
        if ret and colle_g:
            fin_m = L
            cands = [t for t in np.arange(max(wa["end"] - 0.02, L - 0.015), min(deb_s - 0.01, L + 0.015), 0.005)
                     if not A.suspect_fin(t)]
            if cands:
                fin_m = float(min(cands, key=lambda t: abs(t - L)))
            elif A.suspect_fin(fin_m):
                note.append("fin suspecte sans alternative (jonction dans un îlot)")
        else:
            voulu_x = max(0.0, voulu - y)
            hi = min(deb_s - 0.01, borne_g)
            exp = wa["ilot_b"] is not None and A.ilots[wa["ilot_b"]].get("queue") == "expiration"
            proche = [t for t in np.arange(L, min(hi, L + voulu_x + 0.1) + 0.0001, 0.005)
                      if A.calme_en(t) and not A.suspect_fin(t)]
            proche += [t for t in points_sourdine(A, L, hi)
                       if t <= L + voulu_x + 0.1 and wa["end"] + 0.04 < t < wb["start"] - 0.03]
            if proche:
                cands = proche
            elif exp:
                cands = [L]      # expiration collée coupée au creux : retirée entière
            else:
                cands = [t for t in np.arange(L, hi + 0.0001, 0.005) if A.calme_en(t) and not A.suspect_fin(t)]
            if cands:
                fin_m = float(min(cands, key=lambda t: abs((t - L) - voulu_x)))
            else:
                k0, k1 = A.k(L - 0.005), A.k(min(borne_g, deb_s - 0.01, L + 0.08))
                fin_m = A.t(k0 + int(np.argmin(A.sm[k0:k1 + 1]))) if k1 > k0 else L
                if A.dans_le_son(fin_m):
                    note.append("fin suspecte sans alternative")
        if not ret and deb_s - fin_m < 0.03:
            continue
        if not ret and note:
            sourd.extend(A.sourdines(L, R))      # pause naturelle sans point propre : on ne coupe pas dans la voix
            continue
        sourd.extend(etendre_sourdines(A.sourdines(L, fin_m), fin=fin_m))
        sourd.extend(etendre_sourdines(A.sourdines(deb_s, R), debut=deb_s))
        garder.append([round(debut, 5), round(fin_m, 5)])
        frontieres.append({"ia": ia, "ib": ib, "fin": fin_m, "debut": deb_s, "cat": cat, "cible": cible,
                           "cache": round(cache_g + cache_d, 3), "retrait": bool(ret), "note": note})
        debut = deb_s
        if ret:
            for r in ret:
                journal.append({"debut": round(fin_m, 3), "fin": round(deb_s, 3), "type": TYPE_JOURNAL.get(r["type"], r["type"]),
                                "sous_type": r["type"], "texte": r["texte"], "raison": r.get("raison", ""),
                                "confiance": r.get("confiance")})
        else:
            bs = A.bruits(fin_m, deb_s)
            souffle = any(e["type"] == "audio_event" and e["start"] < deb_s and e["end"] > fin_m for e in mots)
            journal.append({"debut": round(fin_m, 3), "fin": round(deb_s, 3),
                            "type": ("respiration" if souffle else "bruit") if bs else "silence", "texte": "",
                            "raison": f"pause {cat} ramenée à {cible:.2f} s"})
    duree = A.m["duree"]
    fin = min(bf(garde[-1][1]) + 0.25, duree)
    suite = [w for w in mots[garde[-1][0] + 1:] if w["type"] == "word"]
    if suite:     # la queue de fin ne reprend pas le début d'un passage retiré qui suit
        fin = max(bf(garde[-1][1]), min(fin, suite[0]["start"] - 0.05))
    garder.append([round(debut, 5), round(fin, 5)])
    return garder, journal, sourd, frontieres


def simuler(x, garder, sourd, fondu):
    """La voix telle que le rendu la produit (sourdines, fondus en cosinus), et le début de chaque morceau en sortie."""
    y0 = np.array(x, dtype=np.float32, copy=True)
    ramp = int(0.008 * SR)
    for a, b, g in sourd:
        i0, i1 = max(0, int(a * SR)), min(len(y0), int(b * SR))
        if i1 <= i0:
            continue
        gain = np.ones(i1 - i0, dtype=np.float32) * (10 ** (g / 20))
        if len(gain) > 2 * ramp:
            gain[:ramp] = np.linspace(1, gain[ramp], ramp)
            gain[-ramp:] = np.linspace(gain[-ramp - 1], 1, ramp)
        y0[i0:i1] *= gain
    f = int(SR * fondu)
    ms = [y0[int(round(a * SR)):int(round(b * SR))] for a, b in garder]
    t = np.linspace(0, np.pi / 2, f, dtype=np.float32)
    entree, sortie_ = np.sin(t) ** 2, np.cos(t) ** 2
    y = np.zeros(sum(len(m) for m in ms) - f * (len(ms) - 1), np.float32)
    y[:len(ms[0])] = ms[0]
    starts, pos = [0.0], len(ms[0])
    for m in ms[1:]:
        s = pos - f
        starts.append(s / SR)
        y[s:s + f] = y[s:s + f] * sortie_ + m[:f] * entree
        y[s + f:s + len(m)] = m[f:]
        pos = s + len(m)
    return y, starts


def mesurer(y, juge, bruit_db=30.0, bruit_min_s=0.04):
    """Pauses entre îlots et bruits hors parole d'une voix montée, avec le détecteur du contrôle."""
    p = ac.profils(y)
    pl = ac.fond(p)
    ils, parole = ac.parole(p, pl, y, juge)
    pauses = [(ac.t_trame(g["j"]), ac.t_trame(d["i"])) for g, d in zip(ils, ils[1:])]
    bruits = [(ac.t_trame(i), ac.t_trame(j)) for i, j in ac.runs((p["tot"] > pl + bruit_db) & ~parole)
              if (j - i) * ac.PAS >= bruit_min_s]
    return pauses, bruits


def vers_source(t, garder, starts):
    for (a, b), s in zip(garder, starts):
        if s <= t <= s + (b - a):
            return a + (t - s)
    return None


def _rogneur(spans):
    """Rogne une sourdine qui mord sur un mot gardé ; la retire si un mot est au milieu ou si rien ne reste."""
    sa = sorted(spans)
    starts = [s[0] for s in sa]

    def rogner(z):
        a0, b0 = z[0], z[1]
        i = bisect.bisect_left(starts, b0)
        for a, b in sa[max(0, i - 50):i]:
            if a0 < b and b0 > a:
                if a <= a0 and b >= b0:
                    return None
                if a <= a0:
                    a0 = b
                elif b >= b0:
                    b0 = a
                else:
                    return None
        return [round(a0, 4), round(b0, 4), z[2]] if b0 - a0 >= 0.02 else None
    return rogner


def boucle(mots, retraits, suspens, A, x, r):
    """Pose les coupes puis corrige en boucle fermée. `r` : section [derush] des réglages.

    Rend {garder, journal, sourdines, frontieres, voix, starts, historique}."""
    pauses = {"phrase": (r["pause_phrase_cible_s"], r["pause_phrase_max_s"]),
              "fin": (r["pause_fin_cible_s"], r["pause_fin_max_s"]),
              "question": (r["pause_question_cible_s"], r["pause_question_max_s"]),
              "effet": (r["pause_effet_cible_s"], r["pause_effet_max_s"])}
    fondu, tours = r["fondu_s"], r["boucle_tours"]
    retire = {}
    for ret in retraits:
        for i in range(ret["du"], ret["au"] + 1):
            retire[i] = ret
    garde = mots_gardes(mots, retire, A)
    if not garde:
        raise ValueError("aucun mot gardé : les retraits couvrent tout le rush")
    juge = ac.Juge.creer()
    ajust, forcees, sourd_extra, histo = {}, set(), [], []
    # protection d'un mot gardé : temps des mots, prolongés par l'îlot de 200 ms au plus ; pour les bruits mesurés dans
    # la voix, seuls les temps des mots protègent (un souffle collé hors du mot se met en sourdine)
    spans = [(min(w["start"] - 0.03, max(A.ilots[w["ilot_a"]]["a2"], w["start"] - 0.20) if w["ilot_a"] is not None else 1e9),
              max(w["end"] + 0.04, min(A.ilots[w["ilot_b"]]["b2"], w["end"] + 0.20) if w["ilot_b"] is not None else w["end"] + 0.04))
             for _, w in garde]
    rogner = _rogneur(spans)
    rogner_mots = _rogneur([(w["start"] - 0.03, w["end"] + 0.04) for _, w in garde])
    plafond_max, plafond_effet = r["pause_fin_max_s"], r["pause_effet_max_s"]
    for tour in range(tours + 1):
        garder, journal, sourd, front = construire(mots, garde, retire, A, suspens, ajust, forcees, pauses, fondu)
        sourd = [z for z in [rogner(z) for z in sourd] + [rogner_mots(z) for z in sourd_extra]
                 if z is not None and z[0] < garder[-1][1]]
        y, starts = simuler(x, garder, sourd, fondu)
        mes_pauses, bruits = mesurer(y, juge, r["bruit_db"], r["bruit_min_s"])
        joints = [(starts[n + 1], front[n]) for n in range(min(len(front), len(starts) - 1))]
        jt = [t for t, _ in joints]
        trop = []
        for a, b in mes_pauses:
            i = bisect.bisect_left(jt, a - 0.02)
            fr = [f for t, f in joints[i:i + 3] if a - 0.02 <= t <= b + 0.02]
            lim = max(f["cible"] for f in fr) + 0.03 if fr else plafond_max
            lim = min(lim, plafond_effet if any(f["cat"] == "effet" for f in fr) else plafond_max)
            if b - a > lim:
                trop.append((a, b, fr))
        histo.append({"tour": tour, "pauses_trop_longues": len(trop), "bruits": len(bruits),
                      "duree_s": round(len(y) / SR, 2), "morceaux": len(garder)})
        if tour == tours or (not trop and not bruits):
            break
        for a, b, fr in trop:
            if fr:
                ajust[fr[0]["ia"]] = ajust.get(fr[0]["ia"], 0.0) + (b - a) - fr[0]["cible"]
            else:
                s = vers_source((a + b) / 2, garder, starts)
                if s is not None:
                    k = bisect.bisect_left([w["start"] for _, w in garde], s)
                    if 0 < k < len(garde):
                        forcees.add(garde[k - 1][0])
        for a, b in bruits:
            s0, s1 = vers_source(a, garder, starts), vers_source(b, garder, starts)
            if s0 is None or s1 is None or s1 <= s0:
                continue
            k0, k1 = A.k(s0), A.k(s1)
            crete = float(A.tot[k0:k1].max()) if k1 > k0 else A.fond + 30
            sourd_extra.append([round(s0 - 0.012, 4), round(s1 + 0.012, 4), round(min(A.fond + 12, -40.0) - crete, 1)])
    return {"garder": garder, "journal": journal, "sourdines": sourd, "frontieres": front, "voix": y, "starts": starts,
            "historique": histo}
