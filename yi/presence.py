"""Les baux de présence d'un dossier vidéo : `.yi/presence/<nom>.json`, `{pid, hote, depuis, vu}`.

Un bail dit « quelqu'un est là » : `yi attendre` en tient un par carte (`attendre-<carte>`) tant qu'il attend la
réponse, et `yi battement <dossier> <etape>` en renouvelle un pour l'étape (`<etape>`) entre deux gestes longs d'un
skill. La régie s'en sert comme signe de vie ; rien d'autre ne les lit. Un bail n'est jamais une décision : l'effacer,
ou le laisser périmer, ne change aucun état.
"""
import json
import os
import socket
from datetime import datetime, timedelta, timezone

from .contrat import identifiant
from .projet import ecrire_json, maintenant
from .systeme import processus_vivant

FRAICHEUR_S = 120   # un bail renouvelé toutes les 30 s est périmé après deux minutes sans nouvelle


def dossier(projet):
    return projet.racine / ".yi" / "presence"


def chemin(projet, nom):
    identifiant(nom.removeprefix("attendre-"), "bail")
    return dossier(projet) / f"{nom}.json"


def tenir(projet, nom, pid=None, depuis=None):
    """Écrit (ou renouvelle) le bail `nom` ; rend sa date de début."""
    depuis = depuis or maintenant()
    ecrire_json(chemin(projet, nom), {"pid": pid, "hote": socket.gethostname(), "depuis": depuis, "vu": maintenant()})
    return depuis


def lacher(projet, nom):
    try:
        chemin(projet, nom).unlink()
    except OSError:
        pass


def lire(projet, nom):
    try:
        bail = json.loads(chemin(projet, nom).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return bail if isinstance(bail, dict) else None


def _date(texte):
    try:
        return datetime.strptime(texte, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def vivant(bail, maintenant_=None):
    """Un bail renouvelé il y a moins de deux minutes, dont le processus (sur cette machine) tourne encore."""
    if not bail:
        return False
    vu = _date(bail.get("vu"))
    maintenant_ = maintenant_ or datetime.now(timezone.utc)
    if vu is None or maintenant_ - vu > timedelta(seconds=FRAICHEUR_S):
        return False
    pid = bail.get("pid")
    if isinstance(pid, int) and bail.get("hote") == socket.gethostname():
        return processus_vivant(pid)
    return True


def tous(projet):
    """Tous les baux du dossier : {nom: bail}."""
    baux = {}
    try:
        entrees = list(os.scandir(dossier(projet)))
    except OSError:
        return baux
    for entree in entrees:
        if entree.name.endswith(".json") and not entree.name.startswith("."):
            try:
                with open(entree.path, encoding="utf-8") as f:
                    bail = json.load(f)
            except (OSError, ValueError):
                continue
            if isinstance(bail, dict):
                baux[entree.name[:-5]] = bail
    return baux
