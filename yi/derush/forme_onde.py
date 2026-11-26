"""Zéro silence sur la forme d'onde, le resserrage de la machine à Shorts (07/11/2026, « 100x mieux »).

Dans chaque morceau gardé, le son est ce qui dépasse `forme_onde_seuil_db` (RMS sur 20 ms, toutes les 5 ms) ; un
creux plus court que `forme_onde_fusion_s` reste dans le son, un son isolé plus court que `forme_onde_son_min_s` part,
et chaque plage garde `forme_onde_marge_s` de part et d'autre. Ne se fie à aucun temps de transcription.

Ajout du kit : une plage de son sans aucune trame voisée (ni voyelle ni consonne sonore), plus courte que
`respiration_max_s`, est une respiration ou un bruit de bouche et part aussi, même au-dessus du seuil, sauf si elle
sort au niveau de la voix (un mot soufflé, que le voisement ne voit pas).
"""
import numpy as np

from . import acoustique as ac

SR = ac.SR
HOP = 0.005
FEN = 0.020
RESPIRATION_SOUS_VOIX_DB = 3.0   # une respiration culmine plus bas que la médiane de la voix moins 3 dB


def niveaux(x):
    """Le niveau (dBFS) de la voix toutes les 5 ms, sur une fenêtre de 20 ms centrée."""
    h, n = int(SR * HOP), int(SR * FEN)
    carres = np.concatenate([[0.0], np.cumsum(x.astype(np.float64) ** 2)])
    centres = np.arange(0, len(x), h)
    a = np.clip(centres - n // 2, 0, len(x))
    b = np.clip(centres + n // 2, 0, len(x))
    rms = np.sqrt((carres[b] - carres[a]) / np.maximum(b - a, 1))
    return 20 * np.log10(rms + 1e-9)


def _plages(son, i0, i1):
    plages, debut = [], None
    for i in range(i0, i1):
        if son[i] and debut is None:
            debut = i
        elif not son[i] and debut is not None:
            plages.append([debut * HOP, i * HOP])
            debut = None
    if debut is not None:
        plages.append([debut * HOP, i1 * HOP])
    return plages


def resserrer(x, morceaux, voise, r):
    """Les morceaux [(a, b)] (secondes de `x`) ramenés à leur seul son, et le compte de ce qui est parti.

    `voise` : trames voisées de l'analyse acoustique (pas `ac.PAS`), sur la même horloge que `x`."""
    db = niveaux(x)
    son = db > r["forme_onde_seuil_db"]
    n = len(son)
    garder, comptes = [], {"respirations": 0, "sons_isoles": 0, "secondes_retirees": 0.0}
    # garde : si le voisement n'est presque jamais détecté (pièce bruyante, micro saturé), on ne juge aucune respiration
    trames = np.concatenate([voise[int(a / ac.PAS):int(b / ac.PAS)] for a, b in morceaux]) if morceaux else voise[:0]
    juger_souffles = trames.size > 0 and trames.mean() > 0.05
    comptes["respirations_jugees"] = bool(juger_souffles)
    # un son aussi fort que la voix n'est jamais une respiration : un mot soufflé (« ciao » en fin de vidéo) n'a
    # parfois aucune trame voisée, mais il sort au niveau de la parole, quand un souffle reste bien en dessous
    plafond = np.inf
    if juger_souffles:
        k = np.flatnonzero(voise[:int(len(db) * HOP / ac.PAS)])
        if k.size:
            plafond = float(np.median(db[np.minimum((k * ac.PAS / HOP).astype(int), n - 1)])) - RESPIRATION_SOUS_VOIX_DB
    comptes["respiration_plafond_db"] = None if plafond == np.inf else round(plafond, 1)
    for a, b in morceaux:
        i0, i1 = max(0, int(a / HOP)), min(n, int(np.ceil(b / HOP)) + 1)
        fus = []
        for p in _plages(son, i0, i1):
            p = [max(a, p[0]), min(b, p[1])]
            if fus and p[0] - fus[-1][1] < r["forme_onde_fusion_s"]:
                fus[-1][1] = p[1]
            else:
                fus.append(p)
        for p0, p1 in fus:
            if p1 - p0 < r["forme_onde_son_min_s"]:
                comptes["sons_isoles"] += 1
                continue
            k0, k1 = int(p0 / ac.PAS), int(np.ceil(p1 / ac.PAS))
            if (juger_souffles and p1 - p0 <= r["respiration_max_s"] and not voise[k0:k1].any()
                    and db[int(p0 / HOP):max(int(p0 / HOP) + 1, int(p1 / HOP))].max() < plafond):
                comptes["respirations"] += 1
                continue
            m = r["forme_onde_marge_s"]
            garder.append((max(a, p0 - m), min(b, p1 + m)))
        comptes["secondes_retirees"] += (b - a) - sum(q1 - q0 for q0, q1 in garder if a <= q0 and q1 <= b)
    fusionnes = []
    for q in garder:                      # deux plages qui se touchent n'en font qu'une
        if fusionnes and q[0] <= fusionnes[-1][1] + 1e-6:
            fusionnes[-1] = (fusionnes[-1][0], max(fusionnes[-1][1], q[1]))
        else:
            fusionnes.append(q)
    comptes["secondes_retirees"] = round(comptes["secondes_retirees"], 2)
    return fusionnes, comptes


def _creux(db, t0, t1):
    """L'instant le plus calme entre t0 et t1 (secondes)."""
    i0, i1 = max(0, int(t0 / HOP)), min(len(db), int(np.ceil(t1 / HOP)) + 1)
    if i1 <= i0:
        return t0
    return (i0 + int(np.argmin(db[i0:i1]))) * HOP


def plages_retirees(mots, retraits, db, avant=0.08, apres=0.10):
    """Chaque retrait [du, au] devient une plage de temps : du début de son premier mot à la fin de son dernier, chaque
    bord posé au creux d'énergie le plus proche, sans jamais entamer le mot gardé voisin. `debut_s` et `fin_s`, quand
    l'assistant les donne (deux prises collées dans un seul mot transcrit), fixent le bord tel quel."""
    plages = []
    for x in sorted(retraits, key=lambda x: x["du"]):
        a, b = mots[x["du"]]["start"], mots[x["au"]]["end"]
        prec = next((mots[i]["end"] for i in range(x["du"] - 1, -1, -1) if mots[i]["type"] == "word"), a - avant)
        suiv = next((mots[i]["start"] for i in range(x["au"] + 1, len(mots)) if mots[i]["type"] == "word"), b + apres)
        a = x["debut_s"] if "debut_s" in x else _creux(db, max(prec, a - avant), a + 0.02)
        b = x["fin_s"] if "fin_s" in x else _creux(db, max(a, b - 0.02), max(b, min(suiv, b + apres)))
        if plages and a <= plages[-1][1]:
            plages[-1] = (plages[-1][0], max(plages[-1][1], b))
        else:
            plages.append((a, b))
    return plages


def soustraire(morceaux, retires):
    """Les morceaux [(a, b)] privés des plages retirées."""
    sortie = []
    for a, b in morceaux:
        t = a
        for d, f in retires:
            if f <= t or d >= b:
                continue
            if d > t:
                sortie.append((t, d))
            t = max(t, f)
        if t < b:
            sortie.append((t, b))
    return sortie


def couverture(morceaux, mots, marge, pause_min):
    """Dans chaque morceau, ce que couvrent les mots [(debut, fin)] à `marge` près ; un blanc entre deux mots plus
    court que `pause_min` reste (la forme d'onde le resserre ensuite). Ce qu'aucun mot ne couvre part."""
    sortie = []
    for a, b in morceaux:
        dedans = [(max(a, d - marge), min(b, f + marge)) for d, f in mots if f > a and d < b]
        for d, f in sorted(dedans):
            if f <= d:
                continue
            if sortie and sortie[-1][1] >= a and d - sortie[-1][1] < pause_min and sortie[-1][0] >= a:
                sortie[-1] = (sortie[-1][0], max(sortie[-1][1], f))
            else:
                sortie.append((d, f))
    return sortie


def voix_retiree(morceaux, gardes, voise, min_s=0.25):
    """Les passages voisés plus longs que `min_s` retirés sans retrait de mots (aucune lecture n'y a vu de mot) :
    un fragment de mot avorté, le plus souvent, mais à écouter. Rend [{debut, fin, voise_s}] en temps global."""
    trous, k = [], 0
    for a, b in morceaux:
        t = a
        for d, f in gardes:
            if f <= a or d >= b:
                continue
            if d > t:
                trous.append((t, d))
            t = max(t, f)
        if t < b:
            trous.append((t, b))
    sortie = []
    for d, f in trous:
        n = int(voise[int(d / ac.PAS):int(f / ac.PAS)].sum())
        if n * ac.PAS >= min_s:
            sortie.append({"debut": round(d, 2), "fin": round(f, 2), "voise_s": round(n * ac.PAS, 2)})
    return sortie


__all__ = ["couverture", "niveaux", "plages_retirees", "resserrer", "soustraire", "voix_retiree"]
