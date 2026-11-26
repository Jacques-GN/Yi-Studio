"""Les recettes et les formats de montage, lus comme des données.

Chaque recette est un court fichier Markdown de `skills/monter/recettes/` avec un en-tête structuré ; chaque format est
un fichier de `skills/monter/formats/`. L'assembleur lit les en-têtes (paramètres par défaut d'un élément, réglages d'un
format) ; l'assistant lit le texte (quand l'utiliser, quand l'éviter). L'en-tête est un sous-ensemble simple de YAML :

    ---
    id: capture-preuve-sur-noir
    titre: Capture de preuve sur noir
    famille: preuves
    statut: socle
    element: insert
    formats: [face-camera-demos, documentaire-enquete]
    parametres:
      marge: 0.08
      zoom: [1.0, 1.05]
    ---
"""
import re
from functools import lru_cache
from pathlib import Path

from ..contrat import ContratInvalide

RACINE_SKILL = Path(__file__).resolve().parents[2] / "skills" / "monter"
FAMILLES = {"transitions", "cadrage", "typographie", "preuves", "demos", "illustrations", "motion", "broll", "son",
            "musique", "structure"}
STATUTS = {"socle", "candidate", "deconseillee"}
ELEMENTS = {"insert", "calque", "motion", "texte", "carton", "vignette", "plan", "son", "camera", "structure"}
CHAMPS_RECETTE = {"id", "titre", "famille", "statut", "element", "formats", "parametres", "son", "controles"}
CHAMPS_FORMAT = {"id", "titre", "camera", "punch_in", "burns", "multicam", "intro", "duree", "part_camera",
                 "recettes", "deconseillees", "parametres"}


def _valeur(texte):
    texte = texte.strip()
    if texte.startswith("[") and texte.endswith("]"):
        interieur = texte[1:-1].strip()
        return [_valeur(x) for x in _decouper(interieur)] if interieur else []
    if texte in ("true", "false"):
        return texte == "true"
    if re.fullmatch(r"-?\d+", texte):
        return int(texte)
    if re.fullmatch(r"-?\d+\.\d*", texte):
        return float(texte)
    if len(texte) >= 2 and texte[0] == texte[-1] and texte[0] in "\"'":
        return texte[1:-1]
    return texte


def _decouper(texte):
    """Les éléments d'une liste en ligne, en respectant les crochets imbriqués."""
    morceaux, niveau, courant = [], 0, ""
    for c in texte:
        if c == "," and niveau == 0:
            morceaux.append(courant)
            courant = ""
            continue
        niveau += c == "["
        niveau -= c == "]"
        courant += c
    morceaux.append(courant)
    return [m for m in (x.strip() for x in morceaux) if m]


def lire_entete(texte, nom="?"):
    """(en-tête, corps) d'un fichier Markdown à en-tête `---`. Lève ContratInvalide si l'en-tête est mal formé."""
    if not texte.startswith("---\n"):
        raise ContratInvalide(f"{nom} : en-tête `---` attendu en première ligne")
    fin = texte.find("\n---", 4)
    if fin < 0:
        raise ContratInvalide(f"{nom} : en-tête non fermé")
    entete, section = {}, None
    for numero, ligne in enumerate(texte[4:fin].splitlines(), start=2):
        if not ligne.strip() or ligne.lstrip().startswith("#"):
            continue
        ligne = re.sub(r"\s+#.*$", "", ligne)
        m = re.fullmatch(r"(\s*)([a-z_][a-z0-9_]*):\s*(.*)", ligne)
        if m is None:
            raise ContratInvalide(f"{nom}, ligne {numero} : « {ligne} » illisible")
        retrait, cle, valeur = m.groups()
        if retrait:
            if section is None:
                raise ContratInvalide(f"{nom}, ligne {numero} : clé indentée hors d'une section")
            entete[section][cle] = _valeur(valeur)
        elif valeur == "":
            section = cle
            entete[cle] = {}
        else:
            section = None
            entete[cle] = _valeur(valeur)
    return entete, texte[fin + 4:].lstrip("\n")


def _verifier_recette(r, nom):
    inconnus = set(r) - CHAMPS_RECETTE
    if inconnus:
        raise ContratInvalide(f"{nom} : champs inconnus {sorted(inconnus)}")
    for champ in ("id", "titre", "famille", "statut", "element"):
        if not r.get(champ):
            raise ContratInvalide(f"{nom} : champ « {champ} » manquant")
    if r["id"] != Path(nom).stem:
        raise ContratInvalide(f"{nom} : l'id « {r['id']} » doit être le nom du fichier")
    if r["famille"] not in FAMILLES:
        raise ContratInvalide(f"{nom} : famille parmi {sorted(FAMILLES)}")
    if r["statut"] not in STATUTS:
        raise ContratInvalide(f"{nom} : statut parmi {sorted(STATUTS)}")
    if r["element"] not in ELEMENTS:
        raise ContratInvalide(f"{nom} : element parmi {sorted(ELEMENTS)}")
    if not isinstance(r.get("formats", []), list) or not isinstance(r.get("parametres", {}), dict):
        raise ContratInvalide(f"{nom} : formats est une liste, parametres une section")
    return r


@lru_cache(None)
def recettes(dossier=None):
    """{id: recette} : l'en-tête de chaque fiche, avec `chemin` et `resume` (la première phrase utile du corps)."""
    dossier = Path(dossier) if dossier else RACINE_SKILL / "recettes"
    sortie = {}
    for f in sorted(dossier.glob("*.md")):
        if f.name.startswith(("_", "INDEX")):
            continue
        entete, corps = lire_entete(f.read_text(encoding="utf-8"), f.name)
        r = _verifier_recette(entete, f.name)
        r.setdefault("formats", [])
        r.setdefault("parametres", {})
        r["chemin"] = str(f)
        r["resume"] = _resume(corps)
        sortie[r["id"]] = r
    return sortie


@lru_cache(None)
def formats(dossier=None):
    dossier = Path(dossier) if dossier else RACINE_SKILL / "formats"
    sortie = {}
    for f in sorted(dossier.glob("*.md")):
        entete, corps = lire_entete(f.read_text(encoding="utf-8"), f.name)
        inconnus = set(entete) - CHAMPS_FORMAT
        if inconnus:
            raise ContratInvalide(f"{f.name} : champs inconnus {sorted(inconnus)}")
        if entete.get("id") != f.stem:
            raise ContratInvalide(f"{f.name} : l'id doit être le nom du fichier")
        entete.setdefault("punch_in", True)
        entete.setdefault("burns", True)
        entete.setdefault("multicam", False)
        entete.setdefault("recettes", [])
        entete.setdefault("deconseillees", [])
        entete.setdefault("parametres", {})
        entete["chemin"] = str(f)
        entete["resume"] = _resume(corps)
        sortie[entete["id"]] = entete
    return sortie


def _resume(corps):
    for ligne in corps.splitlines():
        ligne = ligne.strip()
        if ligne and not ligne.startswith(("#", "|", "-", "`")):
            return ligne.split(". ")[0].rstrip(".") + "."
    return ""


def recette(id_):
    toutes = recettes()
    if id_ not in toutes:
        raise ContratInvalide(f"recette inconnue : {id_} (voir `yi monter recettes`)")
    return toutes[id_]


def format_(id_):
    tous = formats()
    if id_ not in tous:
        raise ContratInvalide(f"format inconnu : {id_} (parmi {', '.join(sorted(tous))})")
    return tous[id_]


def index_markdown():
    """L'index des recettes, famille par famille, tel qu'il est écrit dans skills/monter/recettes/INDEX.md."""
    lignes = ["# Index des recettes de montage", "",
              "Généré par `yi monter recettes --index` depuis l'en-tête de chaque fiche : ne pas l'éditer à la main.", ""]
    par_famille = {}
    for r in recettes().values():
        par_famille.setdefault(r["famille"], []).append(r)
    for famille in sorted(par_famille):
        lignes += [f"## {famille.capitalize()}", "", "| id | rôle | élément | statut |", "|---|---|---|---|"]
        for r in sorted(par_famille[famille], key=lambda x: (x["statut"] != "socle", x["id"])):
            lignes.append(f"| `{r['id']}` | {r['titre']} | {r['element']} | {r['statut']} |")
        lignes.append("")
    return "\n".join(lignes)
