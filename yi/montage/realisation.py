"""`realisation.json` : le travail du réalisateur, à côté de `scenes.json` dans le passage `etapes/monter/v<N>/`.

Fichier facultatif : sans lui, le montage se pose comme avant. Avec lui, la pose (Palmier et ffmpeg) y prend les burns
aux bornes de partie et les zooms d'appui de la caméra, et `yi monter valider` contrôle l'équilibre du plan
(`equilibre.py`). Les temps sont en secondes sur l'horloge de la sortie du dérush.

    {
      "parties": [{"id": "P1", "titre": "Accroche et promesse", "debut_s": 0.0, "fin_s": 64.75,
                   "musique": "medias/musiques/neon.mp3", "gain_db": -26, "densite": "tres-dense"}],
      "passages": [{
        "id": "p001", "debut_s": 0.0, "fin_s": 2.03, "texte": "En un mois, j'ai lancé deux podcasts.",
        "geste": "chiffre-choc",                  // un geste du catalogue du créateur, s'il en a un
        "atelier": "motion" | "preuves" | "labs" | "ecran" | "pose",
        "elements": ["e-p001"],                   // les éléments de scenes.json qui le portent
        "raison": "…",
        "reference": "SamouraiDansant-h369b5S5OhY-08942",   // motion : obligatoire, un moment de la bibliothèque
                                                  // de références (identifiant, ou {"id": …, "on_prend": …})
        "pourquoi_pas_reel": "…"                  // labs : obligatoire, pourquoi aucun média réel ne dit ça
      }],
      "zooms": [{"debut_s": 17.73, "fin_s": 20.05, "echelle": 1.1}],   // zooms d'appui de la caméra (1,10 par défaut)
      "burns": [64.75, 182.5],                    // burns de pellicule, aux bornes de partie
      "commandes": {"motion": […], "labs": […], "preuves": […], "ecran": […]}   // pour les ateliers, libre
    }
"""
import json
from pathlib import Path

from ..contrat import ContratInvalide

FICHIER = "realisation.json"
ECHELLE_ZOOM = 1.1


class RealisationInvalide(ContratInvalide):
    pass


def _nombre(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _exiger(condition, message):
    if not condition:
        raise RealisationInvalide(f"{FICHIER} : {message}")


def valider(doc):
    """Vérifie la forme (les champs que le kit lit) ; les autres champs restent libres."""
    _exiger(isinstance(doc, dict), "un objet est attendu")
    for p in doc.get("parties", []):
        _exiger(isinstance(p, dict) and _nombre(p.get("debut_s")) and _nombre(p.get("fin_s")),
                "parties = [{id, titre, debut_s, fin_s, …}]")
    for p in doc.get("passages", []):
        _exiger(isinstance(p, dict) and isinstance(p.get("id"), str) and _nombre(p.get("debut_s"))
                and _nombre(p.get("fin_s")), "passages = [{id, debut_s, fin_s, geste, atelier, elements, …}]")
        _exiger(isinstance(p.get("elements", []), list), f"passage {p['id']} : elements est une liste")
    for z in doc.get("zooms", []):
        _exiger(isinstance(z, dict) and _nombre(z.get("debut_s")) and _nombre(z.get("fin_s"))
                and z["fin_s"] > z["debut_s"], "zooms = [{debut_s, fin_s, echelle}] avec fin_s > debut_s")
        _exiger(_nombre(z.get("echelle", ECHELLE_ZOOM)) and 1.0 < z.get("echelle", ECHELLE_ZOOM) <= 1.5,
                "zooms : echelle entre 1 et 1,5")
    _exiger(isinstance(doc.get("burns", []), list) and all(_nombre(b) and b >= 0 for b in doc.get("burns", [])),
            "burns = [secondes]")
    return doc


def lire(dossier):
    """Le realisation.json du passage, validé, ou None s'il n'y en a pas."""
    f = Path(dossier) / FICHIER
    if not f.is_file():
        return None
    try:
        doc = json.loads(f.read_text(encoding="utf-8"))
    except ValueError as erreur:
        raise RealisationInvalide(f"{FICHIER} illisible : {erreur}") from erreur
    return valider(doc)


def zooms(doc):
    """[(debut_s, fin_s, echelle)] des zooms d'appui."""
    return [(float(z["debut_s"]), float(z["fin_s"]), float(z.get("echelle", ECHELLE_ZOOM)))
            for z in (doc or {}).get("zooms", [])]


def reference_id(p):
    """L'identifiant de la référence d'un passage (texte ou {"id": …}), ou None."""
    ref = p.get("reference")
    if isinstance(ref, dict):
        ref = ref.get("id")
    return ref.strip() if isinstance(ref, str) and ref.strip() else None


__all__ = ["FICHIER", "RealisationInvalide", "lire", "valider", "zooms", "reference_id"]
