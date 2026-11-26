"""Le dossier d'une vidéo : lecture, écriture atomique sous verrou, journal (voir docs/CONTRAT.md)."""
import contextlib
import json
import os
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from . import CONTRAT
from .systeme import VerrouPris, deverrouiller, verrouiller
from .contrat import ContratInvalide, chemin_relatif, identifiant, valider_cout, valider_etat, valider_projet

DELAI_VERROU_S = 10
# Sous Windows, un fichier qu'un autre processus remplace (os.replace) ou lit est refusé un court instant
# (PermissionError) : `yi attendre` qui relit etat.json pendant que `yi repondre` l'écrit. On réessaie ce temps-là.
DELAI_PARTAGE_S = 1.0


class VerrouIndisponible(RuntimeError):
    pass


def maintenant():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _scalaire(valeur):
    """Les scalaires numpy (bool, entier, flottant) que json ne sait pas écrire, ramenés à leur type Python."""
    if hasattr(valeur, "item"):
        return valeur.item()
    raise TypeError(f"Object of type {valeur.__class__.__name__} is not JSON serializable")


def _malgre_un_partage(action):
    """`action()`, réessayée tant que Windows refuse le fichier parce qu'un autre processus l'ouvre ou le remplace."""
    limite = time.monotonic() + DELAI_PARTAGE_S
    while True:
        try:
            return action()
        except PermissionError:
            if os.name != "nt" or time.monotonic() >= limite:
                raise
            time.sleep(0.02)


def lire_texte(chemin):
    """Le texte d'un fichier du dossier vidéo, même pendant qu'un autre processus le remplace (Windows)."""
    return _malgre_un_partage(lambda: Path(chemin).read_text(encoding="utf-8"))


def ecrire_json(chemin, donnees):
    """Écrit un JSON de façon atomique : fichier temporaire dans le même dossier, puis renommage."""
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fd, temporaire = tempfile.mkstemp(dir=chemin.parent, prefix=f".{chemin.name}.", suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(donnees, f, ensure_ascii=False, indent=1, default=_scalaire)
            f.write("\n")
        _malgre_un_partage(lambda: os.replace(temporaire, chemin))
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporaire)
        raise


class Projet:
    def __init__(self, dossier):
        self.racine = Path(dossier).expanduser().resolve()
        if not (self.racine / "projet.json").is_file():
            raise FileNotFoundError(f"{self.racine} n'est pas un dossier vidéo (projet.json manque)")

    @classmethod
    def creer(cls, dossier, titre, chaine, type_="video"):
        racine = Path(dossier).expanduser().resolve()
        if (racine / "projet.json").exists():
            raise FileExistsError(f"{racine} contient déjà un projet")
        projet = valider_projet({"contrat": CONTRAT, "type": type_, "titre": titre, "chaine": chaine,
                                 "cree": maintenant()})
        ecrire_json(racine / "projet.json", projet)
        ecrire_json(racine / "etat.json", valider_etat({"contrat": CONTRAT, "maj": maintenant(),
                                                        "etapes": {}, "cartes": []}))
        instance = cls(racine)
        instance.journal("projet", titre=titre)
        return instance

    # Lecture

    def projet(self):
        return valider_projet(json.loads(lire_texte(self.racine / "projet.json")))

    def etat(self):
        return valider_etat(json.loads(lire_texte(self.racine / "etat.json")))

    def chemin(self, relatif):
        """Chemin absolu d'un fichier du projet, refusé s'il sort du dossier."""
        chemin_relatif(relatif)
        absolu = (self.racine / relatif).resolve()
        if absolu != self.racine and self.racine not in absolu.parents:
            raise ContratInvalide(f"« {relatif} » sort du dossier vidéo")
        return absolu

    # Écriture

    @contextlib.contextmanager
    def verrou(self):
        with open(self.racine / ".yi.lock", "a+", encoding="utf-8") as f:
            limite = time.monotonic() + DELAI_VERROU_S
            while True:
                try:
                    verrouiller(f, attendre=False)
                    break
                except VerrouPris:
                    if time.monotonic() > limite:
                        raise VerrouIndisponible(f"verrou de {self.racine} occupé depuis {DELAI_VERROU_S} s")
                    time.sleep(0.05)
            try:
                yield
            finally:
                deverrouiller(f)

    @contextlib.contextmanager
    def modifier_etat(self):
        """Donne l'état à modifier ; il est validé puis écrit à la sortie du bloc, sous verrou."""
        with self.verrou():
            etat = self.etat()
            yield etat
            etat["maj"] = maintenant()
            ecrire_json(self.racine / "etat.json", valider_etat(etat))

    def journal(self, type_, **donnees):
        ligne = json.dumps({"quand": maintenant(), "type": type_, **donnees}, ensure_ascii=False)
        with open(self.racine / "journal.jsonl", "a", encoding="utf-8") as f:
            f.write(ligne + "\n")

    def etape(self, nom, statut, message="", version=None):
        identifiant(nom, "etape")
        with self.modifier_etat() as etat:
            courante = etat["etapes"].setdefault(nom, {"statut": "a_venir", "version": 0, "message": ""})
            courante["statut"] = statut
            courante["message"] = message
            if version is not None:
                courante["version"] = version
        self.journal("etape", etape=nom, statut=statut, message=message)
        return courante

    def nouvelle_version(self, nom, methode=None):
        """Crée etapes/<nom>/v<N+1>/ et renvoie (N+1, chemin relatif du dossier).

        `methode` (skills à méthodes, voir yi/methodes.py) : la méthode que suit ce passage, notée sur l'étape et dans
        la ligne du journal ; les passages suivants la gardent.
        """
        identifiant(nom, "etape")
        with self.modifier_etat() as etat:
            courante = etat["etapes"].setdefault(nom, {"statut": "a_venir", "version": 0, "message": ""})
            courante["version"] += 1
            courante["statut"] = "en_cours"
            courante["message"] = ""   # l'erreur d'une version précédente ne suit pas la nouvelle
            if methode:
                courante["methode"] = methode
            version = courante["version"]
        relatif = f"etapes/{nom}/v{version}"
        self.chemin(relatif).mkdir(parents=True, exist_ok=True)
        self.journal("etape", etape=nom, statut="en_cours", version=version, **({"methode": methode} if methode else {}))
        return version, relatif

    def cout(self, etape, montant, devise="USD", libelle=""):
        """Note une dépense réelle (hors abonnement) dans le journal : ligne `cout`, proposition v1.1."""
        donnees = valider_cout({"etape": etape, "montant": montant, "devise": devise, "libelle": libelle})
        self.journal("cout", **donnees)
        return donnees
