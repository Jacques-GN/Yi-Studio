"""La banque d'idées de vidéos : `idees.json` à la racine du dossier de travail (format v2, docs/CONTRAT.md).

Une idée tient en un titre ; la note, l'objectif et le format viennent ensuite. Un seul ordre compte, le rang des
idées actives (`idee`, `prete`) : 1 est la prochaine. L'assistant y dépose ses propositions en `suggestion`, que le
créateur garde ou jette. Une idée jetée garde sa ligne, rien ne se perd. « Lancer » crée le dossier de la vidéo
comme `/yi:demarrer` (`yi creer`), y range la note et l'objectif dans `idee.md`, passe l'idée en `lancee` avec le nom
de son dossier, et rend la phrase à coller dans l'assistant.

Le fichier v1 (les premières idées, sans rang ni source) se lit tel quel : il devient v2 à la première écriture, dans
le même ordre, sans rien perdre. Toute écriture se fait sous le verrou `.idees.lock` du dossier de travail, par fichier
temporaire et renommage (`ecrire_json`).
"""
import argparse
import contextlib
import json
import re
import time
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path

from .contrat import ContratInvalide
from .projet import DELAI_VERROU_S, Projet, VerrouIndisponible, ecrire_json, maintenant
from .systeme import VerrouPris, deverrouiller, verrouiller

FICHIER = "idees.json"
VERSION = 2
STATUTS = ("suggestion", "idee", "prete", "lancee", "jetee")
ACTIFS = ("idee", "prete")
FORMATS = ("video", "short")
TYPE_PROJET = {"video": "video", "short": "shorts"}
NOTE_FICHIER = ("Banque d'idées de vidéos de la chaîne. Une idée devient un dossier vidéo quand on la lance ; elle "
                "garde alors le lien vers ce dossier.")
CHAMPS_SOURCE = ("par", "skill", "pourquoi", "lien", "veille", "original")
TAILLES = {"titre": 200, "note": 4000, "objectif": 300}
MAX_IDEES = 5000
# Une nouvelle idée arrive en tête de « Plus tard » (4e place) : visible, sans doubler les trois prochaines.
PLACE_NOUVELLE = 4


class IdeeInconnue(ContratInvalide):
    pass


# ---------- lecture ----------

def chemin(travail):
    return Path(travail).expanduser().resolve() / FICHIER


def _slug(texte, longueur=6):
    texte = unicodedata.normalize("NFKD", str(texte).lower())
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    mots = [m for m in re.split(r"[^a-z0-9]+", texte) if m]
    return "-".join(mots[:longueur])[:60].strip("-") or "idee"


def _comparable(titre):
    return _slug(titre, 40)


def _texte(valeur, nom, obligatoire=False):
    if valeur is None:
        valeur = ""
    if not isinstance(valeur, str):
        raise ContratInvalide(f"idée : {nom} doit être un texte")
    valeur = valeur.strip()
    if obligatoire and not valeur:
        raise ContratInvalide(f"idée : {nom} vide")
    if len(valeur) > TAILLES.get(nom, 2000):
        raise ContratInvalide(f"idée : {nom} trop long ({TAILLES.get(nom, 2000)} caractères au plus)")
    return valeur


def _source(source):
    if source is None:
        return {"par": "yannis"}
    if not isinstance(source, dict) or source.get("par") not in ("yannis", "assistant"):
        raise ContratInvalide("idée : source.par vaut « yannis » ou « assistant »")
    propre = {}
    for cle in CHAMPS_SOURCE:
        if source.get(cle) not in (None, ""):
            propre[cle] = _texte(source[cle], f"source.{cle}")
    if propre.get("lien") and not re.match(r"https?://", propre["lien"]):
        raise ContratInvalide("idée : source.lien doit être une adresse http(s)")
    return propre


def _normaliser(idee):
    """Une idée v1 ou v2, rendue v2 et vérifiée. Les champs inconnus restent tels quels (niveau b, versions futures)."""
    if not isinstance(idee, dict):
        raise ContratInvalide("idees.json : chaque idée doit être un objet")
    propre = dict(idee)
    if not isinstance(idee.get("id"), str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", idee["id"]):
        raise ContratInvalide(f"idees.json : id « {idee.get('id')} » invalide")
    propre["titre"] = _texte(idee.get("titre"), "titre", obligatoire=True)
    propre["format"] = idee.get("format") or "video"
    if propre["format"] not in FORMATS:
        raise ContratInvalide(f"idée {idee['id']} : format parmi {FORMATS}")
    propre["note"] = _texte(idee.get("note"), "note")
    if idee.get("objectif") not in (None, ""):
        propre["objectif"] = _texte(idee.get("objectif"), "objectif")
    else:
        propre.pop("objectif", None)
    propre["statut"] = idee.get("statut") or "idee"
    if propre["statut"] not in STATUTS:
        raise ContratInvalide(f"idée {idee['id']} : statut parmi {STATUTS}")
    propre["source"] = _source(idee.get("source"))
    propre["creee"] = idee.get("creee") or date.today().isoformat()
    propre["dossier"] = idee.get("dossier") or None
    if propre["dossier"] is not None and (not isinstance(propre["dossier"], str) or propre["dossier"].startswith("/")
                                          or "\\" in propre["dossier"] or ".." in propre["dossier"].split("/")):
        raise ContratInvalide(f"idée {idee['id']} : dossier « {propre['dossier']} » invalide (relatif au dossier de travail)")
    rang = idee.get("rang")
    propre["rang"] = rang if isinstance(rang, int) and not isinstance(rang, bool) and rang > 0 else None
    return propre


def _renumeroter(idees):
    """Les idées actives prennent les rangs 1..n dans leur ordre (rang, puis place dans le fichier) ; les autres aucun."""
    actives = [i for i in idees if i["statut"] in ACTIFS]
    ordre = sorted(range(len(actives)), key=lambda k: (actives[k]["rang"] is None, actives[k]["rang"] or 0, k))
    for n, k in enumerate(ordre, 1):
        actives[k]["rang"] = n
    for i in idees:
        if i["statut"] not in ACTIFS:
            i["rang"] = None
    return idees


def migrer(donnees):
    """Le contenu d'un idees.json (v1 ou v2) en v2, sans rien perdre : même ordre, mêmes champs, rang et source ajoutés."""
    if not isinstance(donnees, dict) or not isinstance(donnees.get("idees", []), list):
        raise ContratInvalide("idees.json doit être un objet avec une liste « idees »")
    if donnees.get("version", 1) not in (1, 2):
        raise ContratInvalide(f"idees.json : version {donnees.get('version')} inconnue de ce kit, mets-le à jour")
    idees = [_normaliser(i) for i in donnees.get("idees", [])]
    vus = Counter(i["id"] for i in idees)
    doublons = [k for k, n in vus.items() if n > 1]
    if doublons:
        raise ContratInvalide(f"idees.json : id en double ({', '.join(doublons)})")
    v2 = {k: v for k, v in donnees.items() if k not in ("version", "idees")}
    v2.setdefault("note", NOTE_FICHIER)
    return {"version": VERSION, **v2, "idees": _renumeroter(idees)}


def lire(travail):
    """La banque en v2 (migrée en mémoire seulement ; le fichier ne change qu'à la première écriture)."""
    fichier = chemin(travail)
    if not fichier.is_file():
        return {"version": VERSION, "note": NOTE_FICHIER, "idees": []}
    return migrer(json.loads(fichier.read_text(encoding="utf-8")))


def ordonnees(banque):
    """Les idées dans l'ordre de l'écran : actives par rang, puis suggestions, lancées (plus récentes d'abord), jetées."""
    idees = banque["idees"]
    actives = sorted((i for i in idees if i["statut"] in ACTIFS), key=lambda i: i["rang"])
    lancees = sorted((i for i in idees if i["statut"] == "lancee"), key=lambda i: i.get("lancee") or "", reverse=True)
    return (actives + [i for i in idees if i["statut"] == "suggestion"] + lancees
            + [i for i in idees if i["statut"] == "jetee"])


def phrase(idee):
    """La phrase à coller dans l'assistant pour qu'une idée lancée démarre."""
    if not idee.get("dossier"):
        return None
    return f"/yi:{'emballer' if idee['format'] == 'video' else 'ecrire'} {idee['dossier']}"


def vue(travail):
    """Ce que la régie affiche : la banque ordonnée, la phrase et l'existence du dossier de chaque idée lancée."""
    travail = Path(travail).expanduser().resolve()
    banque = lire(travail)
    idees = []
    for i in ordonnees(banque):
        i = dict(i)
        if i["statut"] == "lancee":
            i["phrase"] = phrase(i)
            i["video"] = bool(i.get("dossier")) and (travail / i["dossier"] / "projet.json").is_file()
        idees.append(i)
    return {"version": VERSION, "idees": idees}


# ---------- écriture ----------

@contextlib.contextmanager
def modifier(travail):
    """Donne la banque v2 à modifier ; elle est vérifiée, renumérotée puis écrite à la sortie du bloc, sous verrou."""
    travail = Path(travail).expanduser().resolve()
    if not travail.is_dir():
        raise FileNotFoundError(f"dossier de travail introuvable : {travail}")
    with open(travail / ".idees.lock", "a+", encoding="utf-8") as f:
        limite = time.monotonic() + DELAI_VERROU_S
        while True:
            try:
                verrouiller(f, attendre=False)
                break
            except VerrouPris:
                if time.monotonic() > limite:
                    raise VerrouIndisponible(f"la banque d'idées est occupée depuis {DELAI_VERROU_S} s") from None
                time.sleep(0.05)
        try:
            banque = lire(travail)
            yield banque
            banque = migrer(banque)
            if len(banque["idees"]) > MAX_IDEES:
                raise ContratInvalide(f"la banque d'idées est pleine ({MAX_IDEES} idées)")
            banque["maj"] = maintenant()
            ecrire_json(travail / FICHIER, banque)
        finally:
            deverrouiller(f)


def _trouver(banque, id_):
    for i in banque["idees"]:
        if i["id"] == id_:
            return i
    raise IdeeInconnue(f"idée « {id_} » introuvable dans la banque")


def _nouvel_id(banque, titre):
    base = _slug(titre)
    pris = {i["id"] for i in banque["idees"]}
    id_, n = base, 2
    while id_ in pris:
        id_, n = f"{base}-{n}", n + 1
    return id_


def _placer(banque, idee, rang):
    """Met une idée active au rang voulu (1 = la prochaine) en décalant les suivantes."""
    actives = sorted((i for i in banque["idees"] if i["statut"] in ACTIFS and i is not idee), key=lambda i: i["rang"] or 0)
    rang = max(1, min(rang, len(actives) + 1))
    actives.insert(rang - 1, idee)
    for n, i in enumerate(actives, 1):
        i["rang"] = n


def ajouter(travail, titre, format_="video", note="", objectif="", rang=None):
    """Une idée du créateur, rangée en tête de « Plus tard » (ou au rang demandé)."""
    with modifier(travail) as banque:
        idee = _normaliser({"id": _nouvel_id(banque, titre), "titre": titre, "format": format_, "note": note,
                            "objectif": objectif, "statut": "idee", "source": {"par": "yannis"},
                            "creee": date.today().isoformat(), "dossier": None})
        banque["idees"].append(idee)
        _placer(banque, idee, rang or PLACE_NOUVELLE)
    return idee


def proposer(travail, titre, skill, pourquoi="", lien=None, format_="video", note="", veille=None, original=None):
    """Une suggestion de l'assistant. Une idée déjà connue (même lien ou même titre, jetée comprise) n'est pas
    reproposée : elle est rendue telle quelle, avec `deja` à vrai."""
    source = _source({"par": "assistant", "skill": skill, "pourquoi": pourquoi, "lien": lien, "veille": veille,
                      "original": original})
    if not source.get("skill"):
        raise ContratInvalide("une suggestion dit quel skill la propose (--skill)")
    with modifier(travail) as banque:
        for i in banque["idees"]:
            if (lien and (i.get("source") or {}).get("lien") == lien) or _comparable(i["titre"]) == _comparable(titre):
                return {**i, "deja": True}
        idee = _normaliser({"id": _nouvel_id(banque, titre), "titre": titre, "format": format_, "note": note,
                            "statut": "suggestion", "source": source, "creee": date.today().isoformat(),
                            "dossier": None})
        banque["idees"].append(idee)
    return idee


def changer(travail, id_, **champs):
    """Change le titre, le format, la note ou l'objectif d'une idée, ou la passe de `idee` à `prete` et retour."""
    with modifier(travail) as banque:
        idee = _trouver(banque, id_)
        for cle, valeur in champs.items():
            if valeur is None:
                continue
            if cle == "statut":
                if idee["statut"] not in ACTIFS or valeur not in ACTIFS:
                    raise ContratInvalide("seule une idée active passe de « idee » à « prete » et retour")
                idee["statut"] = valeur
            elif cle in ("titre", "format", "note", "objectif"):
                if idee["statut"] == "lancee" and cle in ("titre", "format"):
                    raise ContratInvalide("une idée lancée garde son titre et son format : change-les dans sa vidéo")
                idee[cle] = valeur
            else:
                raise ContratInvalide(f"champ « {cle} » non modifiable")
        idee.update(_normaliser(idee))
    return idee


def ordonner(travail, ids):
    """Range les idées actives dans l'ordre donné ; celles qui manquent suivent, dans leur ordre d'avant."""
    if not isinstance(ids, list) or not all(isinstance(x, str) for x in ids):
        raise ContratInvalide("ordonner attend une liste d'identifiants")
    with modifier(travail) as banque:
        actives = sorted((i for i in banque["idees"] if i["statut"] in ACTIFS), key=lambda i: i["rang"])
        par_id = {i["id"]: i for i in actives}
        inconnus = [x for x in ids if x not in par_id]
        if inconnus:
            raise IdeeInconnue(f"pas une idée active : {', '.join(inconnus)}")
        nouvel = [par_id[x] for x in dict.fromkeys(ids)] + [i for i in actives if i["id"] not in ids]
        for n, i in enumerate(nouvel, 1):
            i["rang"] = n
    return [i["id"] for i in nouvel]


def _statut(travail, id_, depuis, vers, rang=None):
    with modifier(travail) as banque:
        idee = _trouver(banque, id_)
        if idee["statut"] not in depuis:
            raise ContratInvalide(f"l'idée « {id_} » est « {idee['statut']} » : impossible de la passer en « {vers} »")
        if vers == "jetee":
            idee["etait"] = idee["statut"]
        elif idee["statut"] == "jetee":
            vers = idee.pop("etait", None) if idee.get("etait") in ("suggestion", *ACTIFS) else vers
        idee["statut"] = vers
        idee["rang"] = None
        if vers in ACTIFS:
            _placer(banque, idee, rang or len(banque["idees"]) + 1)
    return idee


def garder(travail, id_):
    """Une suggestion gardée devient une idée, en bas de la liste."""
    return _statut(travail, id_, ("suggestion",), "idee")


def jeter(travail, id_):
    """L'idée sort de la liste mais garde sa ligne (statut `jetee`)."""
    return _statut(travail, id_, ("suggestion", "idee", "prete"), "jetee")


def retablir(travail, id_):
    """Une idée jetée revient là d'où elle venait : une suggestion dans les suggestions, une idée en tête de
    « Plus tard »."""
    return _statut(travail, id_, ("jetee",), "idee", PLACE_NOUVELLE)


def chaine_du_travail(travail):
    """Le slug de la chaîne : celui du profil (`.claude/youtube/profile.md`), sinon le plus fréquent des vidéos."""
    travail = Path(travail).expanduser().resolve()
    profil = travail / ".claude" / "youtube" / "profile.md"
    if profil.is_file():
        trouve = re.search(r"Slug de la cha[iî]ne\*\*[^:\n]*:\s*`?([a-z0-9][a-z0-9_-]*)", profil.read_text(encoding="utf-8"))
        if trouve:
            return trouve.group(1)
    chaines = Counter()
    for projet in list(travail.glob("*/projet.json")) + list(travail.glob("*/*/projet.json")):
        try:
            chaines[json.loads(projet.read_text(encoding="utf-8"))["chaine"]] += 1
        except (OSError, ValueError, KeyError, TypeError):
            continue
    chaines.pop("exemple", None)
    if chaines:
        return chaines.most_common(1)[0][0]
    raise ContratInvalide("chaîne inconnue : lance /yi:demarrer pour écrire le profil, ou passe --chaine")


def _fiche(idee):
    """Le contenu de `idee.md`, rangé dans le dossier de la vidéo lancée : tout ce que le créateur a dit de l'idée."""
    lignes = [f"# {idee['titre']}", "", f"- Format : {'Vidéo' if idee['format'] == 'video' else 'Short'}"]
    if idee.get("objectif"):
        lignes.append(f"- Objectif : {idee['objectif']}")
    lignes.append(f"- Idée notée le {idee['creee']}, lancée depuis la banque d'idées (`idees.json`, id `{idee['id']}`)")
    source = idee.get("source") or {}
    if source.get("par") == "assistant":
        lignes += ["", "## D'où vient l'idée", "",
                   f"Proposée par l'assistant ({source.get('skill', '?')}) et gardée par le créateur."]
        if source.get("pourquoi"):
            lignes.append(f"Pourquoi : {source['pourquoi']}")
        if source.get("lien"):
            lignes.append(f"Original : {source['lien']}")
        if source.get("veille"):
            lignes.append(f"Veille : `{source['veille']}`, vidéo `{source.get('original', '?')}`")
    lignes += ["", "## Note du créateur", "", idee.get("note") or "(aucune note : le titre suffit pour démarrer)", ""]
    return "\n".join(lignes)


def lancer(travail, id_, chaine=None, jour=None):
    """Crée le dossier `AAAA-MM-JJ-<id>` de l'idée (comme `yi creer`), y écrit `idee.md`, passe l'idée en `lancee`.

    Rend l'idée lancée, avec sa phrase à coller. Rien n'est écrit dans la banque si la création du dossier échoue."""
    travail = Path(travail).expanduser().resolve()
    chaine = chaine or chaine_du_travail(travail)
    with modifier(travail) as banque:
        idee = _trouver(banque, id_)
        if idee["statut"] not in ACTIFS:
            raise ContratInvalide(f"l'idée « {id_} » est « {idee['statut']} » : seule une idée de la liste se lance")
        jour = jour or date.today().isoformat()
        base = f"{jour}-{idee['id']}"[:80]
        dossier, n = base, 2
        while (travail / dossier).exists():
            dossier, n = f"{base}-{n}", n + 1
        projet = Projet.creer(travail / dossier, idee["titre"], chaine, TYPE_PROJET[idee["format"]])
        (projet.racine / "idee.md").write_text(_fiche(idee), encoding="utf-8")
        projet.journal("idee", id=idee["id"], source=(idee.get("source") or {}).get("par", "yannis"))
        idee.update(statut="lancee", dossier=dossier, lancee=maintenant(), rang=None)
    return {**idee, "phrase": phrase(idee)}


# ---------- la route /api/idees de la régie ----------

def requete(travail, corps):
    """Une écriture demandée par la régie (`POST /api/idees`) : `action` et ses champs. Rend la banque à jour."""
    action = corps.get("action")
    idee = None
    if action == "ajouter":
        idee = ajouter(travail, corps.get("titre"), corps.get("format") or "video", corps.get("note") or "",
                       corps.get("objectif") or "")
    elif action == "modifier":
        idee = changer(travail, corps.get("id"), **{k: corps[k] for k in ("titre", "format", "note", "objectif",
                                                                          "statut") if k in corps})
    elif action == "ordonner":
        ordonner(travail, corps.get("ids"))
    elif action in ("garder", "jeter", "retablir"):
        idee = {"garder": garder, "jeter": jeter, "retablir": retablir}[action](travail, corps.get("id"))
    elif action == "lancer":
        idee = lancer(travail, corps.get("id"))
    else:
        raise ContratInvalide("action parmi ajouter, modifier, ordonner, garder, jeter, retablir, lancer")
    return {**vue(travail), "idee": idee}


# ---------- `yi idees` ----------

def _travail(args):
    from .reglages import charger
    from .reglages import chemin as chemin_reglage
    return chemin_reglage(args.travail) if args.travail else chemin_reglage(charger()["travail"]["dossier"])


def _afficher(idee):
    format_ = "Short" if idee["format"] == "short" else "Vidéo"
    rang = f"{idee['rang']:>3}." if idee.get("rang") else "    "
    plus = ""
    if idee["statut"] == "suggestion":
        source = idee.get("source") or {}
        plus = f"  · proposée par {source.get('skill', 'l’assistant')}" + (f" : {source['pourquoi']}" if source.get("pourquoi") else "")
    elif idee["statut"] == "lancee":
        plus = f"  · {idee.get('dossier')}"
    print(f"{rang} {idee['titre']}  [{format_} · {idee['id']}]{plus}")


def _cli(args):
    travail = _travail(args)
    action = args.idees_action or "lister"
    if action == "lister":
        idees = vue(travail)["idees"]
        if not args.tout:
            idees = [i for i in idees if i["statut"] in ("idee", "prete", "suggestion")]
        if args.json:
            print(json.dumps(idees, ensure_ascii=False, indent=1))
            return
        if not idees:
            print(f"aucune idée dans {travail / FICHIER}")
        groupes = [("Les prochaines", lambda i: i["statut"] in ACTIFS and i["rang"] <= 3),
                   ("Plus tard", lambda i: i["statut"] in ACTIFS and i["rang"] > 3),
                   ("Suggestions de l'assistant", lambda i: i["statut"] == "suggestion"),
                   ("Lancées", lambda i: i["statut"] == "lancee"), ("Jetées", lambda i: i["statut"] == "jetee")]
        for titre, garde in groupes:
            liste = [i for i in idees if garde(i)]
            if liste:
                print(titre)
                for i in liste:
                    _afficher(i)
        return
    if action == "ajouter":
        idee = ajouter(travail, args.titre, args.format, args.note or "", args.objectif or "", args.rang)
    elif action == "proposer":
        idee = proposer(travail, args.titre, args.skill, args.pourquoi or "", args.lien, args.format, args.note or "",
                        args.veille, args.original)
    elif action == "modifier":
        idee = changer(travail, args.id, titre=args.titre, format=args.format, note=args.note, objectif=args.objectif,
                       statut=args.statut)
    elif action == "ordonner":
        print(" ".join(ordonner(travail, args.ids)))
        return
    elif action in ("garder", "jeter", "retablir"):
        idee = {"garder": garder, "jeter": jeter, "retablir": retablir}[action](travail, args.id)
    elif action == "lancer":
        idee = lancer(travail, args.id, args.chaine)
    if args.json:
        print(json.dumps(idee, ensure_ascii=False, indent=1))
    elif action == "lancer":
        print(f"{travail / idee['dossier']}\n{idee['phrase']}")
    elif idee.get("deja"):
        print(f"déjà dans la banque ({idee['statut']}) : {idee['id']}")
    else:
        print(idee["id"])


def ajouter_cli(sous):
    s = sous.add_parser("idees", help="la banque d'idées de vidéos (idees.json du dossier de travail) : lister, "
                                      "ajouter, proposer une suggestion, garder, jeter, ordonner, lancer")
    s.add_argument("--travail", help="dossier de travail (par défaut, celui des réglages)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(action=_cli, idees_action=None, tout=False)
    a = s.add_subparsers(dest="idees_action")
    d = a.add_parser("lister", help="les idées dans l'ordre, puis les suggestions (--tout : lancées et jetées aussi)")
    d.add_argument("--tout", action="store_true")
    for nom, aide in (("ajouter", "ajoute une idée du créateur, en tête de « Plus tard »"),
                      ("proposer", "dépose une suggestion de l'assistant, que le créateur gardera ou jettera")):
        d = a.add_parser(nom, help=aide)
        d.add_argument("titre")
        d.add_argument("--format", default="video", choices=FORMATS)
        d.add_argument("--note")
        if nom == "ajouter":
            d.add_argument("--objectif")
            d.add_argument("--rang", type=int, help="place dans la liste (1 = la prochaine)")
        else:
            d.add_argument("--skill", required=True, help="le skill qui propose (reperer, veille…)")
            d.add_argument("--pourquoi", help="en une phrase, pourquoi cette idée")
            d.add_argument("--lien", help="l'adresse de l'original")
            d.add_argument("--veille", help="le dossier de la veille, relatif au dossier de travail")
            d.add_argument("--original", help="l'identifiant de l'original dans la veille")
    d = a.add_parser("modifier", help="change le titre, le format, la note, l'objectif ou le statut (idee, prete)")
    d.add_argument("id")
    d.add_argument("--titre"); d.add_argument("--format", choices=FORMATS); d.add_argument("--note")
    d.add_argument("--objectif"); d.add_argument("--statut", choices=ACTIFS)
    d = a.add_parser("ordonner", help="range les idées dans cet ordre (les autres suivent)")
    d.add_argument("ids", nargs="+")
    for nom, aide in (("garder", "garde une suggestion"), ("jeter", "jette une idée (elle garde sa ligne)"),
                      ("retablir", "fait revenir une idée jetée")):
        d = a.add_parser(nom, help=aide)
        d.add_argument("id")
    d = a.add_parser("lancer", help="crée le dossier de la vidéo et affiche la phrase à coller")
    d.add_argument("id")
    d.add_argument("--chaine", help="slug de la chaîne (par défaut, celui du profil ou des vidéos)")
    # `yi idees ajouter … --travail X` comme `yi idees --travail X ajouter …` : SUPPRESS laisse la valeur du parent.
    for d in a.choices.values():
        d.add_argument("--travail", default=argparse.SUPPRESS, help="dossier de travail (par défaut, celui des réglages)")
        d.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
