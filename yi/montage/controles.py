"""La porte mesurée du montage : ce qui se mesure sur le plan, la timeline et le rendu, avant de montrer une version.

Contrôles propres au montage, qui s'ajoutent aux contrôles du noyau (sonie, crête, durée, synchro, format, fichiers) :

- `plan` : scenes.json valide (couverture de la voix, mots, fichiers, modules, références si la bibliothèque est réglée) ;
- `couverture` : aucune plage « à couvrir » visible, aucun fragment de caméra plus court que `camera_min_s` entre deux
  médias opaques (recettes zero-flash-camera et couverture-par-le-regard) ;
- `noirs`, `gels`, `flashs` : défauts d'image du rendu (passage noir, image figée, image isolée très différente de ses
  voisines). Les cartons et les images fixes voulues sont exclus.
Le visage nu trop long est une alerte pour la revue, pas un échec.
"""
import json
import re
import tempfile
from pathlib import Path

from .. import controles as C
from ..media import executer, sonder
from ..reglages import charger

NOIR_MIN_S = 0.1
NOIR_SEUIL_PIXEL = 0.10
GEL_MIN_S = 1.5
GEL_BRUIT = 0.003
FLASH_ECART = 12.0          # écart moyen (0-255) d'une image avec ses deux voisines
FLASH_VOISINES = 4.0        # les deux voisines se ressemblent entre elles
VIGNETTE = (32, 18)


def _union(plages):
    sortie = []
    for a, b in sorted(p for p in plages if p[1] > p[0]):
        if sortie and a <= sortie[-1][1] + 1e-6:
            sortie[-1][1] = max(sortie[-1][1], b)
        else:
            sortie.append([a, b])
    return sortie


JOINTURE_S = 0.5 / 30           # sous une demi-image à 30 i/s, un trou entre deux visuels est un arrondi


def _complement(plages, debut, fin):
    sortie, curseur = [], debut
    for a, b in plages:
        if a > curseur:
            sortie.append([curseur, min(a, fin)])
        curseur = max(curseur, b)
    if curseur < fin:
        sortie.append([curseur, fin])
    return [p for p in sortie if p[1] - p[0] > 1e-6]


def couverture(res, clips, duree, reglages=None):
    """Renvoie (contrôle, alertes). `clips` : les clips de l'assembleur (secondes)."""
    m = (reglages if reglages is not None else charger())["montage"]
    opaques = _union([[c["debut"], c["fin"]] for c in clips
                      if c["piste"][0] == "V" and c.get("couche", int(c["piste"][1:])) in (2, 3)])
    visibles = _complement(opaques, 0.0, duree)
    defauts, alertes = [], []
    interdites = []
    for s in res["scenes"]:
        if s.get("camera") == "a-couvrir" and not s.get("plages_a_couvrir"):
            interdites.append([s["debut"], s["fin"]])
        interdites += s.get("plages_a_couvrir", [])
    for a, b in _union(interdites):
        for v0, v1 in visibles:
            x, y = max(a, v0), min(b, v1)
            if y - x > 0.5 / 30:
                defauts.append(f"caméra visible sur une plage à couvrir : {x:.2f} → {y:.2f} s")
    for v0, v1 in visibles:
        interieur = v0 > 1e-6 and v1 < duree - 1e-6
        if v1 - v0 < JOINTURE_S:
            continue                    # jointure de deux visuels arrondie à l'image : aucune image de caméra ne passe
        if v1 - v0 < m["camera_min_s"]:
            message = f"fragment de caméra de {v1 - v0:.2f} s ({v0:.2f} → {v1:.2f} s)"
            (defauts if interieur else alertes).append(message)
        elif v1 - v0 > m["visage_nu_max_s"]:
            evenements = [c for c in clips if c["piste"][0] == "V" and c.get("couche", int(c["piste"][1:])) >= 4
                          and c["debut"] < v1 and c["fin"] > v0]
            if not evenements:
                alertes.append(f"visage seul {v1 - v0:.1f} s sans événement ({v0:.2f} → {v1:.2f} s) : à regarder")
    controle = C.controle("couverture", not defauts, len(defauts), "0 défaut",
                          "; ".join(defauts[:6]) + (" …" if len(defauts) > 6 else ""))
    return controle, alertes


def _plages_exclues(clips):
    """Les plages où une image fixe ou un fond noir est voulu (cartons, images fixes sans zoom)."""
    sortie = []
    for c in clips:
        if c["sorte"] == "carton" or (c.get("image") and tuple(c.get("zoom") or (1.0, 1.0)) == (1.0, 1.0)):
            sortie.append([c["debut"], c["fin"]])
    return _union(sortie)


def _dans(t0, t1, plages, marge=0.1):
    return any(t0 >= a - marge and t1 <= b + marge for a, b in plages)


def noirs_et_gels(rendu, exclues, reglages=None):
    stderr = executer(["ffmpeg", "-i", str(rendu), "-an", "-vf",
                       f"blackdetect=d={NOIR_MIN_S}:pix_th={NOIR_SEUIL_PIXEL},freezedetect=n={GEL_BRUIT}:d={GEL_MIN_S}",
                       "-f", "null", "-"], reglages).stderr
    noirs = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", stderr)]
    debuts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", stderr)]
    fins = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", stderr)]
    duree = sonder(rendu, reglages)["duree_s"]
    gels = [(a, fins[i] if i < len(fins) else duree) for i, a in enumerate(debuts)]
    noirs = [p for p in noirs if not _dans(*p, exclues)]
    gels = [p for p in gels if not _dans(*p, exclues)]
    return noirs, gels


def flashs(rendu, exclues, reglages=None):
    """Images isolées très différentes de leurs deux voisines, qui se ressemblent entre elles (flash d'une image)."""
    w, h = VIGNETTE
    infos = sonder(rendu, reglages)["video"]
    ips = infos["ips"] or 30
    with tempfile.TemporaryDirectory() as tmp:
        brut = Path(tmp) / "gris.raw"
        executer(["ffmpeg", "-y", "-i", str(rendu), "-an", "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo",
                  str(brut)], reglages)
        donnees = brut.read_bytes()
    n = w * h
    images = [donnees[i:i + n] for i in range(0, len(donnees) - n + 1, n)]

    def ecart(x, y):
        return sum(abs(p - q) for p, q in zip(x, y)) / n

    trouves = []
    for i in range(1, len(images) - 1):
        a, b, c = images[i - 1], images[i], images[i + 1]
        if ecart(a, c) < FLASH_VOISINES and ecart(a, b) > FLASH_ECART and ecart(b, c) > FLASH_ECART:
            t = i / ips
            if not _dans(t, t, exclues):
                trouves.append(round(t, 3))
    return trouves


def controles_rendu(rendu, clips, reglages=None):
    exclues = _plages_exclues(clips)
    noirs, gels = noirs_et_gels(rendu, exclues, reglages)
    fl = flashs(rendu, exclues, reglages)
    return [C.controle("noirs", not noirs, len(noirs), "0 passage noir",
                       ", ".join(f"{a:.2f}→{b:.2f} s" for a, b in noirs[:6])),
            C.controle("gels", not gels, len(gels), f"0 image figée plus de {GEL_MIN_S} s",
                       ", ".join(f"{a:.2f}→{b:.2f} s" for a, b in gels[:6])),
            C.controle("flashs", not fl, len(fl), "0 image isolée", ", ".join(f"{t:.2f} s" for t in fl[:8]))]


def porte(projet, final=False, reglages=None):
    """Passe la porte du passage courant de l'étape monter. Renvoie le résultat écrit dans porte.json."""
    from .assembleur import Assemblage
    r = reglages if reglages is not None else charger()
    a = Assemblage(projet, reglages=r)
    nom_rendu = "final.mp4" if final else "apercu.mp4"
    attendus = ["scenes.json", "timeline.json", "rapport.json", nom_rendu]
    liste = C.fichiers(a.dossier, attendus)
    res, erreurs, alertes = a.verifier()
    liste.append(C.controle("plan", not erreurs, len(erreurs), "0 erreur dans scenes.json",
                            "; ".join(erreurs[:5]) + (" …" if len(erreurs) > 5 else "")))
    rendu = a.dossier / nom_rendu
    if res is not None and not erreurs:
        clips = a.clips(res, rendre=False)
        controle, alertes_couverture = couverture(res, clips, a.duree, r)
        liste.append(controle)
        alertes += alertes_couverture
        if rendu.is_file():
            # le rendu commence par l'ouverture : les clips sont décalés d'autant, et l'ouverture (whips, coupes rapides)
            # est jugée par les contrôles de son propre moteur
            d = a.duree_ouverture
            decales = [dict(c, debut=c["debut"] + d, fin=c["fin"] + d) for c in clips]
            if d:
                decales.append({"sorte": "carton", "id": "ouverture", "debut": 0.0, "fin": d})
            liste += controles_rendu(rendu, decales, r)
    if rendu.is_file():
        hauteur = a.hauteur if final else min(r["montage"]["hauteur_apercu"], a.hauteur)
        largeur = int(round(a.largeur * hauteur / a.hauteur / 2)) * 2
        liste += C.sonie(rendu, r)
        liste += C.duree(rendu, round(a.duree_ouverture + a.duree, 3), r["montage"]["tolerance_duree_s"], r)
        liste += C.synchro(rendu, r)
        liste += C.format_video(rendu, largeur, hauteur, None, r)
    resultat = C.porte(projet, "monter", liste)
    resultat["alertes"] = alertes
    (a.dossier / "alertes.json").write_text(json.dumps(alertes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return resultat


__all__ = ["couverture", "controles_rendu", "porte", "noirs_et_gels", "flashs"]
