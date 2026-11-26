"""Zéro silence entendu aux jointures : chaque coupe franche entre deux morceaux est resserrée.

À chaque jointure, le silence entendu (fin de la prise d'avant + début de la suivante) est ramené à la cible des
réglages quand il dépasse le seuil : au plus `jointure_tete_max_s` avant l'attaque du premier mot de la prise suivante, le
reste en queue après le dernier mot. Une coupe ne passe jamais devant un voisement et se pose au creux d'énergie le plus
proche ; si le silence tombe sous le minimum (risque de mot rogné), on rend de la tête, puis on annule. Les pauses à
l'intérieur d'un morceau ne sont pas touchées. Les morceaux muets plus courts que `morceau_min_s` sont retirés.
"""
import numpy as np

from . import acoustique as ac
from .pose import SR, simuler


def silences_jointures(y, starts, fondu, ref=None):
    """Silence entendu de part et d'autre de chaque jointure : [(queue, tête)] en secondes.

    RMS sur 10 ms ; parole = au-dessus du 95e percentile − 28 dB. `ref` fige la normalisation et le seuil (pour comparer
    avant et après sur la même échelle) ; sans `ref`, ils sont pris sur cette voix. Rend (mesures, ref)."""
    if ref is None:
        ref = {"max": float(np.abs(y).max()) or 1.0}
    h = int(SR * 0.01)
    n = len(y) // h
    db = 20 * np.log10(np.sqrt(((y[:n * h] / ref["max"]).reshape(n, h) ** 2).mean(1)) + 1e-9)
    if "seuil" not in ref:
        ref["seuil"] = float(np.percentile(db, 95) - 28)
    sp = db > ref["seuil"]
    out = []
    for k in range(len(starts) - 1):
        kk = min(n - 1, int(round((starts[k + 1] + fondu / 2) * 100)))
        a_ = kk
        while a_ > 0 and not sp[a_ - 1]:
            a_ -= 1
        b = kk
        while b < n and not sp[b]:
            b += 1
        out.append(((kk - a_) / 100, (b - kk) / 100))
    return out, ref


def _siffle(texte):
    t = texte.lower().lstrip("«\"' ")
    return t[:1] in ("s", "ç", "f", "x", "z", "j") or t[:2] in ("ce", "ci", "cè", "cé", "ch")


def _creux(A, lo, hi, cible):
    """Point le plus calme de [lo, hi], à égalité le plus proche de la cible."""
    if hi - lo < 0.006:
        return cible
    ts = np.arange(lo, hi + 1e-4, 0.005)
    e = np.array([A.sm[A.k(t)] for t in ts])
    ok = ts[e <= e.min() + 3]
    return float(ok[np.argmin(np.abs(ok - cible))])


def _voise(A, t0, t1):
    k0, k1 = A.k(t0), A.k(t1)
    return float(A.v[k0:k1].sum()) * ac.PAS if k1 > k0 else 0.0


def resserrer(garder, sourd, mots, retires, A, x, r):
    """Rend (garder resserré, journal des jointures, compteurs). `retires` : indices des mots retirés."""
    seuil, cible, tete_max, mini = r["jointure_seuil_s"], r["jointure_cible_s"], r["jointure_tete_max_s"], r["jointure_min_s"]
    dur, fondu = r["jointure_queue_serree"], int(SR * r["fondu_s"]) / SR

    def repartir(garder):
        par = [[] for _ in garder]
        starts = [g[0] for g in garder]
        for i, w in enumerate(mots):
            if w["type"] != "word" or i in retires:
                continue
            m = (w["start"] + w["end"]) / 2
            k = next((k for k, (a, b) in enumerate(garder) if a - 0.02 <= m <= b + 0.02), None) if starts else None
            if k is not None:
                w = dict(w)
                w["ilot_a"], w["ilot_b"] = A.ilots_du_mot(w)
                par[k].append(w)
        return par

    garder = [list(g) for g in garder]
    par = repartir(garder)
    compteurs = {"morceaux_muets_retires": 0}
    muets = [k for k, (a, b) in enumerate(garder) if not par[k] and b - a < r["morceau_min_s"]]
    if muets and len(muets) < len(garder):
        garder = [g for k, g in enumerate(garder) if k not in muets]
        compteurs["morceaux_muets_retires"] = len(muets)
        par = repartir(garder)
    neuf = [list(g) for g in garder]

    def attaque(k):
        """Début de l'attaque du premier mot du morceau k : premier voisement, puis remontée de la consonne d'attaque."""
        if not par[k]:
            return None
        w = par[k][0]
        k0 = A.k(max(neuf[k][0], w["start"] - 0.03))
        vs = np.flatnonzero(A.v[k0:A.k(w["end"] + 0.05)])
        kv = k0 + vs[0] if len(vs) else A.k(w["start"])
        lim = max(A.k(neuf[k][0]), kv - int(0.10 / ac.PAS))
        kk, sif = kv, _siffle(w["text"])
        while kk > lim and (A.tot[kk - 1] > A.fond + 30 or (sif and A.aig[kk - 1] > A.faig + 15)):
            kk -= 1
        return min(A.t(kk), w["start"])

    def relachement(k):
        """Fin du dernier mot du morceau k, jamais avant son dernier voisement, prolongée sur la finale sourde."""
        if not par[k]:
            return None
        w = par[k][-1]
        d = A.ilots[w["ilot_b"]] if w["ilot_b"] is not None else None
        t = max(d["b2"] if d else w["end"], w["end"])
        if dur:
            k0, k1 = A.k(w["start"]), A.k(min(t, w["end"] + 0.06))
            vs = np.flatnonzero(A.v[k0:k1])
            t = max(w["end"], A.t(k0 + vs[-1] + 1)) if len(vs) else w["end"]
        kk, lim = A.k(t), min(A.k(neuf[k][1]), A.k(t + (0.04 if dur else 0.08)))
        while kk < lim and A.tot[kk] > A.fond + (30 if dur else 25):
            kk += 1
        return A.t(kk), t

    def dans_le_mot(t, fin_mot=None):
        fort = A.moy(A.tot, t - 0.02, t) > A.fond + 40 or A.moy(A.tot, t, t + 0.02) > A.fond + 40
        aig = A.moy(A.aig, t - 0.025, t) > A.faig + 15 and A.moy(A.aig, t, t + 0.025) > A.faig + 10
        if dur and fin_mot is not None and t > fin_mot + 0.03:
            return _voise(A, t - 0.01, t + 0.01) > 0      # loin du mot, sans voisement : une respiration, qui se coupe
        return fort or aig or _voise(A, t - 0.01, t + 0.01) > 0

    def dans_l_attaque(t, mot=""):
        continu = A.moy(A.tot, t - 0.02, t) > A.fond + 40 and A.moy(A.tot, t, t + 0.02) > A.fond + 40
        k0, k1 = A.k(t - 0.03), A.k(t + 0.03)
        long_v = any(b - a_ >= 6 for a_, b in ac.runs(A.v[k0:k1]))
        sifflante = _siffle(mot) and A.moy(A.aig, t - 0.025, t) > A.faig + 15 and A.moy(A.aig, t, t + 0.025) > A.faig + 10
        return continu or long_v or sifflante

    def mesure(g, ref):
        y, starts = simuler(x, g, sourd, r["fondu_s"])
        return silences_jointures(y, starts, fondu, ref)[0]

    ref = {}
    y0, s0 = simuler(x, garder, sourd, r["fondu_s"])
    avant, ref = silences_jointures(y0, s0, fondu)
    cibles = {k for k, (q, t) in enumerate(avant) if q + t > seuil or (t > tete_max + 0.02 and q + t >= cible)}
    notes = {}
    for k in sorted(cibles):
        (x0, x1), (y0_, y1) = neuf[k], neuf[k + 1]
        on, off = attaque(k + 1), relachement(k)
        tete = 0.0
        if on is not None and on - y0_ > tete_max + 0.005:
            c = _creux(A, max(y0_, on - 0.06), on - 0.005, on - 0.02)
            if y1 - c >= 0.15:
                borne = max(y0_, on - 0.12)
                while c > borne and dans_l_attaque(c, par[k + 1][0]["text"]):
                    c = max(borne, c - 0.005)
                neuf[k + 1][0] = round(c, 5)
            tete = on - neuf[k + 1][0]
        elif on is not None:
            tete = on - y0_
        else:
            notes[k] = "aucun mot au début de la prise : tête inchangée"
        if off is not None:
            off, bord = off
            fin = max(off + 0.02, bord + max(mini - tete, cible - tete))
            if x1 - fin > 0.01:
                c = _creux(A, max(off + 0.02, fin - 0.02), min(x1, fin + 0.02), fin)
                while c < x1 and dans_le_mot(c, off):
                    c = min(x1, c + 0.005)
                if c - x0 >= 0.15:
                    neuf[k][1] = round(c, 5)
        else:
            notes.setdefault(k, "aucun mot à la fin de la prise précédente : queue inchangée")
    apres = mesure(neuf, ref)
    for k in sorted(cibles):     # silence tombé sous le minimum : on rend de la tête, prise dans la pose retirée
        if sum(apres[k]) < mini - 0.02 <= sum(avant[k]) and neuf[k + 1][0] > garder[k + 1][0]:
            c = max(garder[k + 1][0], neuf[k + 1][0] - (mini - sum(apres[k])))
            while c > garder[k + 1][0] and dans_l_attaque(c, par[k + 1][0]["text"]):
                c = max(garder[k + 1][0], c - 0.005)
            neuf[k + 1][0] = round(c, 5)
            notes[k] = "fin de prise collée à la coupe : tête rendue"
    apres = mesure(neuf, ref)
    for k in sorted(cibles):
        if sum(apres[k]) < mini - 0.02 <= sum(avant[k]):
            neuf[k][1], neuf[k + 1][0] = garder[k][1], garder[k + 1][0]
            notes[k] = "resserrage annulé : le silence tombait sous le minimum (risque de mot rogné)"
    apres = mesure(neuf, ref)
    journal = []
    for k in range(len(neuf) - 1):
        mots_ = lambda lst: " ".join(w["text"] for w in lst)
        journal.append({"jointure": k, "mots": f"{mots_(par[k][-2:])} / {mots_(par[k + 1][:2])}",
                        "silence_avant_s": round(sum(avant[k]), 3), "silence_apres_s": round(sum(apres[k]), 3),
                        "tete_apres_s": round(apres[k][1], 3), "queue_apres_s": round(apres[k][0], 3),
                        "modifiee": neuf[k][1] != garder[k][1] or neuf[k + 1][0] != garder[k + 1][0],
                        "note": notes.get(k, "")})
    compteurs["jointures_resserrees"] = sum(1 for j in journal if j["modifiee"])
    return neuf, journal, compteurs
