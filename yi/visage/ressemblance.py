"""`yi ressemblance` : le visage d'une image est-il bien celui du créateur ?

Le score est la similarité cosinus entre l'empreinte SFace du visage le plus proche du créateur et son empreinte de
référence. Les seuils vivent dans les réglages (`[ressemblance]` de yi.toml), calés le 8 novembre 2026 sur un vrai
lot de 156 images générées dans Flow avec de bonnes captures : aucune n'atteint 0,80, les six visages gardés à l'œil
font 0,74 à 0,77, la miniature publiée du créateur 0,78 et ses vraies captures 0,78 à 0,84.

Le score est un filet contre les ratés grossiers (visage de la source gardé, une autre personne, un visage déformé) :
il ne garantit pas une tête flatteuse. Le choix final se fait à l'œil, contre une miniature publiée du créateur, puis
par son tri.

- `lui` : à partir de `lui` (0,70) ;
- `à revoir` : entre `a_revoir` (0,60) et `lui` ; marqué dans la planche, jamais montré comme réussi ;
- `pas lui` : sous `a_revoir`, rejeté sans être montré ;
- `visage de la source gardé` : pour une reprise, le visage ressemble à plus de `source` (0,60) à celui de la
  miniature d'origine : le générateur n'a pas remplacé la personne, quel que soit le score ;
- `sans visage` : aucun visage assez grand.

L'empreinte de référence est la moyenne des visages de la banque validée (`.claude/youtube/identite/banque/` du dossier de travail), construite une
fois et rangée dans `empreinte.json` à côté des photos. Elle se reconstruit d'elle-même quand la banque change.
"""
import datetime as dt
import json
import time
from pathlib import Path

from . import VisageIndisponible

FICHIER = "empreinte.json"
MODELE = "sface-2021dec"
TAILLE_REFERENCE = 120     # un visage plus petit n'entre pas dans l'empreinte
ACCORD_REFERENCE = 0.55    # un visage de la banque trop loin de la moyenne (un invité, un reflet) en est retiré
CODES = {"lui": "lui", "à revoir": "a_revoir", "pas lui": "pas_lui", "visage de la source gardé": "source_gardee",
         "sans visage": "sans_visage"}
REJETS = {"pas lui", "visage de la source gardé", "sans visage"}


class SansIdentite(ValueError):
    """Aucune photo validée du créateur : l'empreinte ne peut pas se construire."""


def seuils(reglages=None):
    from ..reglages import charger
    r = (reglages if reglages is not None else charger())["ressemblance"]
    if not 0 < r["a_revoir"] <= r["lui"] <= 1:
        from ..reglages import ReglagesInvalides
        raise ReglagesInvalides("ressemblance : il faut 0 < a_revoir ≤ lui ≤ 1")
    return r


def _images_banque():
    """Les photos validées du créateur, ou à défaut les photos du dossier d'identité."""
    from .. import identite
    donnees = identite.etat()
    if donnees:
        return [Path(p["chemin"]) for p in donnees["photos"] if Path(p["chemin"]).is_file()]
    d = identite.dossier()
    return sorted(p for p in d.glob("photo-*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}) if d.is_dir() else []


def _signature(images):
    return [[p.name, p.stat().st_size, int(p.stat().st_mtime)] for p in images]


def construire(reglages=None, images=None):
    """Construit l'empreinte du créateur depuis sa banque et l'écrit. Renvoie la fiche (sans le vecteur)."""
    import numpy as np
    from .. import identite
    from .detection import visages
    images = [Path(p) for p in (images if images is not None else _images_banque())]
    if not images:
        raise SansIdentite(f"aucune photo validée du créateur dans {identite.dossier()} : "
                           "constitue d'abord sa banque de visages (`yi identite proposer`)")
    retenus = []
    for chemin in images:
        trouves = [v for v in visages(chemin, reglages=reglages) if v["taille"] >= TAILLE_REFERENCE]
        if trouves:
            retenus.append((chemin, trouves[0]["emb"]))   # le plus grand visage : la banque ne montre que lui
    if not retenus:
        raise SansIdentite("aucun visage assez grand dans la banque : garde des captures où le visage est bien visible")
    moyenne = np.mean([e for _, e in retenus], 0)
    moyenne /= np.linalg.norm(moyenne)
    gardes = [(c, e) for c, e in retenus if float(e @ moyenne) >= ACCORD_REFERENCE] or retenus
    vecteur = np.mean([e for _, e in gardes], 0)
    vecteur /= np.linalg.norm(vecteur)
    fiche = {"modele": MODELE, "fait_le": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
             "visages": len(gardes), "ecartees": [c.name for c, _ in retenus if all(c != g for g, _ in gardes)],
             "sans_visage": [c.name for c in images if all(c != r for r, _ in retenus)],
             "banque": _signature(images), "vecteur": [round(float(x), 6) for x in vecteur]}
    cible = identite.dossier() / FICHIER
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_text(json.dumps(fiche, ensure_ascii=False) + "\n", encoding="utf-8")
    return {k: v for k, v in fiche.items() if k != "vecteur"}


def charger(reglages=None):
    """L'empreinte du créateur (vecteur numpy), reconstruite si elle manque ou si la banque a changé."""
    import numpy as np
    from .. import identite
    fichier = identite.dossier() / FICHIER
    images = _images_banque()
    fiche = None
    if fichier.is_file():
        try:
            fiche = json.loads(fichier.read_text(encoding="utf-8"))
        except ValueError:
            fiche = None
    if not fiche or fiche.get("modele") != MODELE or (images and fiche.get("banque") != _signature(images)):
        construire(reglages, images if images else None)
        fiche = json.loads(fichier.read_text(encoding="utf-8"))
    return np.asarray(fiche["vecteur"], dtype=np.float64)


def verdict(score, proche_source, s):
    """Le verdict d'un score (et de la ressemblance à la source pour une reprise), selon les seuils s."""
    if score is None:
        return "sans visage"
    if proche_source is not None and proche_source > s["source"]:
        return "visage de la source gardé"
    if score >= s["lui"]:
        return "lui"
    if score >= s["a_revoir"]:
        return "à revoir"
    return "pas lui"


def noter(image, reference=None, source=None, reglages=None):
    """Le score, le verdict, la boîte du visage, sa pose et le contrôle de la source d'une image."""
    if reglages is None:
        from ..reglages import charger as charger_reglages
        reglages = charger_reglages()
    s = seuils(reglages)
    debut = time.perf_counter()
    reference = charger(reglages) if reference is None else reference
    from .detection import visages
    trouves = [v for v in visages(image, reglages=reglages) if v["taille"] >= s["taille_min_px"]]
    sortie = {"image": str(image), "visages": len(trouves),
              "seuils": {"lui": s["lui"], "a_revoir": s["a_revoir"], "source": s["source"]}}
    if not trouves:
        sortie.update(score=None, verdict="sans visage", code="sans_visage", boite=None, profil=None, de_profil=None)
    else:
        for v in trouves:
            v["score"] = round(float(v["emb"] @ reference), 3)
        choisi = max(trouves, key=lambda v: v["score"])
        sortie.update(score=choisi["score"], boite=choisi["boite"], profil=round(abs(choisi["lacet"]), 2),
                      de_profil=abs(choisi["lacet"]) > s["profil"],
                      autres_visages=[v["score"] for v in trouves if v is not choisi])
    proche = None
    if source is not None:
        sortie["source"] = str(source)
        faces_source = visages(source, reglages=reglages)
        if not faces_source:
            sortie["proche_source"] = None
            sortie["note_source"] = "aucun visage dans la source : contrôle de la source impossible"
        elif trouves:
            proche = round(max(float(choisi["emb"] @ f["emb"]) for f in faces_source), 3)
            sortie["proche_source"] = proche
    nom = verdict(sortie["score"], proche, s)
    sortie["verdict"], sortie["code"] = nom, CODES[nom]
    if trouves and sortie["de_profil"] and nom != "lui":
        sortie["note"] = "visage de profil : le score y est moins fiable, regarde-le"
    sortie["duree_ms"] = round((time.perf_counter() - debut) * 1000)
    return sortie


def resume(r):
    """Une ligne lisible pour un résultat de `noter`."""
    if r["score"] is None:
        return f"{r['image']} · sans visage"
    morceaux = [f"{r['image']} · {r['verdict']} · score {r['score']:.2f}",
                f"visage {r['boite'][2]}×{r['boite'][3]} px en ({r['boite'][0]}, {r['boite'][1]})",
                "de profil" if r["de_profil"] else "de face ou de trois quarts"]
    if r.get("proche_source") is not None:
        morceaux.append(f"ressemble à {r['proche_source']:.2f} au visage de la source")
    if r.get("note_source"):
        morceaux.append(r["note_source"])
    if r.get("note"):
        morceaux.append(r["note"])
    return " · ".join(morceaux)


__all__ = ["VisageIndisponible", "SansIdentite", "construire", "charger", "noter", "verdict", "seuils", "resume"]
