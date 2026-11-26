"""Les méthodes versionnées des skills : une méthode publiée ne change plus, la suivante s'ajoute à côté.

Un skill à méthodes porte un catalogue `skills/<skill>/methodes/methodes.json` :

    {"defaut": "v2", "suit": "emballer",
     "methodes": {"v1": {"resume": "…", "change": "…", "empreinte": "<sha256>"}, "v2": {…}}}

Chaque méthode vit dans `methodes/<vN>/METHODE.md` (avec ses fichiers à côté), ou dans `methodes/archives/<vN>/` une
fois retirée : une méthode archivée ne se propose plus, mais une vidéo qui l'a commencée peut la finir.

`empreinte` est posée au moment où la méthode part chez les acheteurs (`/release`) : dès lors elle est gelée, et
`verifier` signale toute modification. Pour l'améliorer, on la copie en vN+1.

Le choix pour une vidéo, du plus fort au plus faible :
1. l'argument donné au skill (`/yi:miniatures v1`) ;
2. la méthode déjà notée sur la vidéo pour ce skill, sinon pour le skill qu'il suit (`suit`) : une vidéo commencée
   en v1 reste en v1 après une mise à jour du kit ;
3. le réglage `[methode] <skill>` de yi.toml ;
4. le défaut du kit (`defaut`).
"""
import hashlib
import json
import re
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
NOM = re.compile(r"^v[1-9][0-9]*$")
FICHIER = "METHODE.md"


class MethodeInconnue(ValueError):
    pass


def _numero(nom):
    return int(nom[1:])


def skills(racine=None):
    """Les skills qui ont des méthodes, dans l'ordre alphabétique."""
    racine = Path(racine or SKILLS)
    return sorted(p.parent.parent.name for p in racine.glob("*/methodes/methodes.json"))


def catalogue(skill, racine=None):
    racine = Path(racine or SKILLS)
    chemin = racine / skill / "methodes" / "methodes.json"
    if not chemin.is_file():
        raise MethodeInconnue(f"le skill {skill} n'a pas de méthodes (skills à méthodes : {', '.join(skills(racine)) or 'aucun'})")
    donnees = json.loads(chemin.read_text(encoding="utf-8"))
    methodes = donnees.get("methodes")
    if not isinstance(methodes, dict) or not methodes or not all(NOM.match(n) for n in methodes):
        raise MethodeInconnue(f"{chemin} : « methodes » doit lister des méthodes nommées v1, v2…")
    if donnees.get("defaut") not in methodes:
        raise MethodeInconnue(f"{chemin} : la méthode par défaut « {donnees.get('defaut')} » n'est pas listée")
    return donnees


def noms(skill, racine=None):
    """Les méthodes du skill, de la plus ancienne à la plus récente."""
    return sorted(catalogue(skill, racine)["methodes"], key=_numero)


def dossier(skill, nom, racine=None):
    """Le dossier de la méthode (archivée ou non) ; MethodeInconnue si elle n'existe pas."""
    racine = Path(racine or SKILLS)
    connues = noms(skill, racine)
    if nom not in connues:
        raise MethodeInconnue(f"méthode « {nom} » inconnue pour {skill} (méthodes : {', '.join(connues)})")
    for d in (racine / skill / "methodes" / nom, racine / skill / "methodes" / "archives" / nom):
        if (d / FICHIER).is_file():
            return d
    raise MethodeInconnue(f"méthode {skill} {nom} listée mais absente du kit ({FICHIER} introuvable)")


def archivee(skill, nom, racine=None):
    return dossier(skill, nom, racine).parent.name == "archives"


def empreinte(chemin):
    """L'empreinte d'un dossier de méthode : chaque fichier, son chemin relatif et son texte (fins de ligne LF)."""
    chemin = Path(chemin)
    h = hashlib.sha256()
    for f in sorted(p for p in chemin.rglob("*") if p.is_file() and p.name != ".DS_Store"):
        h.update(f.relative_to(chemin).as_posix().encode() + b"\0")
        h.update(f.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()


def gelee(skill, nom, racine=None):
    return bool(catalogue(skill, racine)["methodes"][nom].get("empreinte"))


def verifier(racine=None):
    """Les problèmes des méthodes du kit : défaut absent, méthode listée introuvable ou non listée, méthode gelée modifiée."""
    racine = Path(racine or SKILLS)
    problemes = []
    for skill in skills(racine):
        try:
            cat = catalogue(skill, racine)
        except (MethodeInconnue, ValueError) as erreur:
            problemes.append(str(erreur))
            continue
        base = racine / skill / "methodes"
        sur_disque = {d.name for d in base.iterdir() if d.is_dir() and NOM.match(d.name)}
        if (base / "archives").is_dir():
            sur_disque |= {d.name for d in (base / "archives").iterdir() if d.is_dir()}
        for nom in sorted(sur_disque - set(cat["methodes"]), key=lambda n: (len(n), n)):
            problemes.append(f"{skill} {nom} : dossier présent mais absent de methodes.json")
        for nom, infos in cat["methodes"].items():
            try:
                d = dossier(skill, nom, racine)
            except MethodeInconnue as erreur:
                problemes.append(str(erreur))
                continue
            if nom == cat["defaut"] and d.parent.name == "archives":
                problemes.append(f"{skill} : la méthode par défaut {nom} est archivée")
            attendue = infos.get("empreinte")
            if attendue and empreinte(d) != attendue:
                problemes.append(f"{skill} {nom} : méthode gelée modifiée (publiée, elle ne se modifie plus : "
                                 f"copie-la en v{_numero(nom) + 1} pour l'améliorer)")
    return problemes


def _notee(etat, skill):
    entree = etat.get("etapes", {}).get(skill) or {}
    return entree.get("methode")


def choisir(skill, demande=None, projet=None, reglages=None, racine=None):
    """(méthode, d'où vient le choix) pour ce skill et cette vidéo, sans rien écrire."""
    cat = catalogue(skill, racine)
    connues = noms(skill, racine)

    def valide(nom, origine):
        if nom not in connues:
            raise MethodeInconnue(f"{origine} : méthode « {nom} » inconnue pour {skill} (méthodes : {', '.join(connues)})")
        dossier(skill, nom, racine)
        return nom

    if demande:
        return valide(demande.strip().lower(), "argument"), "argument"
    if projet is not None:
        etat = projet.etat()
        notee = _notee(etat, skill)
        if notee:
            return valide(notee, "méthode notée sur la vidéo"), "notée sur la vidéo"
        suivi = cat.get("suit")
        notee = _notee(etat, suivi) if suivi else None
        if notee and notee in connues:
            return valide(notee, f"méthode notée sur la vidéo pour {suivi}"), f"notée sur la vidéo pour {suivi}"
    if reglages is None:
        from .reglages import charger
        reglages = charger()
    reglee = (reglages.get("methode") or {}).get(skill, "")
    if reglee:
        return valide(reglee, f"réglage methode.{skill}"), "réglage yi.toml"
    return cat["defaut"], "défaut du kit"


def noter(projet, skill, nom):
    """Note la méthode sur la vidéo : les passages suivants de ce skill la gardent."""
    with projet.modifier_etat() as etat:
        entree = etat["etapes"].setdefault(skill, {"statut": "a_venir", "version": 0, "message": ""})
        ancienne = entree.get("methode")
        entree["methode"] = nom
    if ancienne != nom:
        projet.journal("methode", etape=skill, methode=nom)
    return nom


def controler_reglages(reglages, racine=None):
    """Erreur claire si `[methode]` de yi.toml nomme un skill sans méthodes ou une méthode inconnue."""
    from .reglages import ReglagesInvalides
    for skill, nom in (reglages.get("methode") or {}).items():
        if not nom:
            continue
        try:
            connues = noms(skill, racine)
        except MethodeInconnue:
            continue   # kit sans ce catalogue (copie partielle) : le défaut du code s'applique
        if nom not in connues:
            raise ReglagesInvalides(f"methode.{skill} : « {nom} » inconnue (méthodes : {', '.join(connues)} ; "
                                    f"laisse vide pour suivre le défaut du kit)")


def lister(racine=None, reglages=None):
    """Pour `yi methodes` : chaque skill, sa méthode par défaut, le réglage et chaque méthode avec ce qui change."""
    sortie = []
    reglees = (reglages or {}).get("methode") or {}
    for skill in skills(racine):
        cat = catalogue(skill, racine)
        methodes = []
        for nom in noms(skill, racine):
            infos = cat["methodes"][nom]
            try:
                arch = archivee(skill, nom, racine)
            except MethodeInconnue:
                arch = None
            methodes.append({"nom": nom, "resume": infos.get("resume", ""), "change": infos.get("change", ""),
                             "defaut": nom == cat["defaut"], "archivee": arch, "gelee": bool(infos.get("empreinte"))})
        sortie.append({"skill": skill, "defaut": cat["defaut"], "reglage": reglees.get(skill, ""),
                       "suit": cat.get("suit"), "methodes": methodes})
    return sortie
