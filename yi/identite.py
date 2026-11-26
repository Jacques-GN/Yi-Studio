"""La banque de visages du créateur : choisie une fois, gardée pour toujours, réutilisée par toutes les miniatures.

Elle appartient à la personne, pas à une vidéo : elle vit dans son dossier de travail, à côté de son profil et de son
swipe-file, dans `<travail>/.claude/youtube/identite/banque/` (ou `$YI_IDENTITE`). Une banque validée avant, dans
`~/.config/yi/identite/`, reste lue tant que la nouvelle n'existe pas. Le choix passe par une carte de tri de la régie,
posée dans le dossier de la vidéo qui en a besoin la première fois :

1. `proposer` range les candidates dans `etapes/identite/v<N>/` et pose la carte « garder ou retirer » : les photos
   données par le créateur, et les meilleures captures de ses rushes, choisies par `visage.banque` (yeux ouverts,
   bouche fermée, de face ou de trois quarts, assez grand, net, bien éclairé), en écran entier et classées par pose
   et expression ;
2. `valider` lit la réponse et copie les captures gardées dans le dossier d'identité, avec leur pose, leur expression
   et leur séance (`identite.json`), un README, et l'empreinte de ressemblance (`yi ressemblance`).

Une banque rangée à la main par le créateur compte aussi : des captures et un `README.md` dont le tableau
(Capture | Séance | Pose | Expression | Usage) les décrit, sans `identite.json`. Une capture dont l'usage dit « à éviter »
reste dans l'empreinte mais n'est jamais donnée au générateur.

Tant qu'aucune banque n'existe, `etat()` renvoie None et `yi identite` ferme la porte (code 4) : aucune
miniature ne se génère avec un visage que le créateur n'a pas validé.
"""
import datetime as dt
import json
import os
import shutil
import tempfile
from pathlib import Path

from .cartes import lire_reponse, poser
from .contrat import ContratInvalide
from .media import executer
from .projet import ecrire_json, maintenant

MIN_PHOTOS = 2            # moins de deux angles et le générateur invente le reste du visage
MAX_CANDIDATES = 40       # au-delà, la carte devient une corvée
PAR_VIDEO = 8             # captures gardées au plus par rush vidéo
IMAGES = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
VIDEOS = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
CARTE = "identite"
FINI = "fini"


ANCIEN = "~/.config/yi/identite"


def dossier():
    """`$YI_IDENTITE`, sinon `<travail>/.claude/youtube/identite/banque/` ; l'ancien dossier tant que celui-ci est vide."""
    banque = dossier_banque()
    ancien = Path(ANCIEN).expanduser()
    if not os.environ.get("YI_IDENTITE") and not _images(banque) and (ancien / "identite.json").is_file():
        return ancien
    return banque


def dossier_banque():
    """Là où une nouvelle banque s'écrit : `$YI_IDENTITE`, sinon `<travail>/.claude/youtube/identite/banque/`."""
    if os.environ.get("YI_IDENTITE"):
        return Path(os.environ["YI_IDENTITE"]).expanduser()
    from .reglages import charger
    return Path(charger()["travail"]["dossier"]).expanduser() / ".claude" / "youtube" / "identite" / "banque"


def _images(d):
    return sorted(f for f in d.iterdir() if f.is_file() and f.suffix.lower() in IMAGES) if d.is_dir() else []


def _cellule(texte):
    return texte.replace("*", "").replace("`", "").strip()


def depuis_readme(d):
    """Une banque rangée à la main : ses captures, décrites par le tableau de son README (Capture | Séance | Pose |
    Expression | Usage, colonnes facultatives sauf la première). Une ligne peut nommer plusieurs captures, séparées
    par des virgules. Sans tableau, toutes les images du dossier comptent, sans description."""
    images = {f.stem: f for f in _images(d)}
    lecture = d / "README.md"
    lignes = lecture.read_text(encoding="utf-8").splitlines() if lecture.is_file() else []
    entete, photos, vues = None, [], set()
    for ligne in lignes:
        if not ligne.strip().startswith("|"):
            entete = None if ligne.strip() else entete
            continue
        cellules = [_cellule(c) for c in ligne.strip().strip("|").split("|")]
        if entete is None:
            entete = [c.lower() for c in cellules]
            continue
        if all(set(c) <= set("-: ") for c in cellules):
            continue
        champs = dict(zip(entete, cellules))
        noms = [n.strip() for n in cellules[0].split(",") if n.strip()]
        for nom in noms:
            fichier = images.get(Path(nom).stem)
            if fichier is None or fichier.stem in vues:
                continue
            vues.add(fichier.stem)
            usage = next((v for k, v in champs.items() if k.startswith(("usage", "statut"))), "")
            photos.append({"fichier": fichier.name, "source": fichier.stem, "meta": "",
                           "seance": next((v for k, v in champs.items() if k.startswith("séance")), ""),
                           "pose": next((v for k, v in champs.items() if k.startswith("pose")), ""),
                           "expression": next((v for k, v in champs.items() if k.startswith("expression")), ""),
                           "note": usage, "eviter": "éviter" in usage.lower()})
    if not photos:
        photos = [{"fichier": f.name, "source": f.stem, "meta": "", "seance": "", "pose": "", "expression": "",
                   "note": "", "eviter": False} for f in images.values()]
    date = dt.datetime.fromtimestamp((lecture if lecture.is_file() else d).stat().st_mtime).strftime("%Y-%m-%d")
    return {"valide_le": date, "carte": "rangée à la main (README.md)", "photos": photos, "consigne": ""}


def etat():
    """La banque validée : {valide_le, photos: [{fichier, chemin, source, seance, pose, expression, note, eviter}]},
    ou None s'il n'y en a pas encore."""
    d = dossier()
    fiche = d / "identite.json"
    if fiche.is_file():
        donnees = json.loads(fiche.read_text(encoding="utf-8"))
    elif _images(d):
        donnees = depuis_readme(d)
    else:
        return None
    for photo in donnees.get("photos", []):
        photo["chemin"] = str(d / photo["fichier"])
        photo.setdefault("eviter", "éviter" in (photo.get("note") or "").lower())
    if len([p for p in donnees.get("photos", []) if Path(p["chemin"]).is_file()]) < MIN_PHOTOS:
        return None
    return donnees


def _sources(sources):
    """Les fichiers à proposer : chaque photo ou rush donné, et ceux d'un dossier donné (sans descendre plus bas)."""
    fichiers = []
    for source in map(Path, sources):
        if source.is_dir():
            fichiers += sorted(f for f in source.iterdir() if f.is_file() and f.suffix.lower() in IMAGES | VIDEOS)
        elif source.is_file():
            fichiers.append(source)
        else:
            raise FileNotFoundError(source)
    return fichiers


def _reference():
    """L'empreinte du créateur si elle peut servir à écarter ses invités, sinon None (première banque, SFace absent)."""
    from .visage import VisageIndisponible, modeles
    from .visage.ressemblance import SansIdentite, charger
    if etat() is None or not modeles.sface_pret():
        return None
    try:
        return charger()
    except (VisageIndisponible, SansIdentite):
        return None


def _photo(source):
    """Pose, expression et défauts d'une photo donnée par le créateur (elle est proposée même imparfaite)."""
    from .visage import banque
    from .visage.detection import ouvrir, visages
    img = ouvrir(source)
    trouves = visages(img, avec_empreinte=False, avec_expression=True)
    if not trouves:
        return {"defauts": ["aucun visage trouvé"]}
    v = trouves[0]
    v.pop("_trame", None)
    return {"pose": banque.pose_de(v), "expression": banque.expression_de(v),
            "defauts": banque.defauts(v, img.width) + banque.reserves(v),
            "mesures": {k: v[k] for k in ("yeux", "bouche_ouverte", "lacet", "tangage", "lumiere")}}


def proposer(projet, sources, par_video=PAR_VIDEO):
    """Range les candidates dans un nouveau passage et pose la carte de tri. Renvoie (id de la carte, nombre)."""
    fichiers = _sources(sources or [])
    if not fichiers:
        raise ContratInvalide("identite : donne au moins une photo, un rush ou un dossier de rushes")
    for f in fichiers:
        if f.suffix.lower() not in IMAGES | VIDEOS:
            raise ContratInvalide(f"identite : {f.name} n'est ni une photo ni une vidéo")
    reference = _reference()
    tampon = tempfile.TemporaryDirectory(prefix="yi-banque-")
    try:
        return _proposer(projet, fichiers, par_video, reference, tampon.name)
    finally:
        tampon.cleanup()


def _proposer(projet, fichiers, par_video, reference, tampon):
    from .visage import banque
    photos = [f for f in fichiers if f.suffix.lower() in IMAGES]
    captures, bilan = banque.constituer([f for f in fichiers if f.suffix.lower() in VIDEOS], par_video,
                                        reference=reference, garder_dans=tampon)
    if len(photos) + len(captures) > MAX_CANDIDATES:
        raise ContratInvalide(f"identite : {len(photos) + len(captures)} candidates, {MAX_CANDIDATES} au plus : "
                              "donne moins de rushes ou baisse --par-video")
    if not photos and not captures:
        raisons = {}
        for b in bilan:
            for defaut, n in b["rejets"].items():
                raisons[defaut] = raisons.get(defaut, 0) + n
        detail = ", ".join(f"{d} ({n})" for d, n in sorted(raisons.items(), key=lambda x: -x[1])[:4])
        raise ContratInvalide("identite : aucune image de ces rushes ne te montre à ton avantage"
                              + (f" ({detail})" if detail else "") + " : donne un rush où tu regardes l'objectif "
                              "en souriant bouche fermée entre deux phrases, ou tes meilleures photos")

    version, relatif = projet.nouvelle_version("identite")
    cible = projet.chemin(relatif)
    elements, details = [], {}

    def ajouter(titre, meta, extraire, infos):
        ident = f"c{len(elements) + 1:02d}"
        nom = f"{ident}.jpg"
        extraire(cible / nom)
        elements.append({"id": ident, "titre": f"{ident} · {titre}", "media": f"{relatif}/{nom}", "meta": meta[:200]})
        details[ident] = {"source": titre, **infos}

    for source in photos:
        infos = _photo(source)
        morceaux = ["photo"] + [x for x in (infos.get("pose"), infos.get("expression")) if x]
        if infos["defauts"]:
            morceaux.append("attention : " + ", ".join(infos["defauts"]))
        ajouter(source.name, " · ".join(morceaux),
                lambda sortie, s=source: executer(["ffmpeg", "-y", "-v", "error", "-i", str(s), "-frames:v", "1",
                                                   "-q:v", "2", str(sortie)]),
                {**infos, "seance": source.stem})
    # Les captures classées par pose puis expression, la meilleure d'abord dans chaque classe.
    for c in sorted(captures, key=lambda c: (c["pose"], c["expression"], -c["note"])):
        video = Path(c["video"])
        ajouter(video.name, banque.meta(c), lambda sortie, c=c: banque.extraire(c, sortie),
                {"pose": c["pose"], "expression": c["expression"], "seance": video.name, "instant": c["instant"],
                 "reserves": c["reserves"], "mesures": {k: c.get(k) for k in (
                     "yeux", "rang_yeux", "bouche_ouverte", "ecart", "lacet", "tangage", "lumiere", "nettete",
                     "silence", "ressemblance") if c.get(k) is not None}})

    ecrire_json(cible / "sources.json", {i: d["source"] for i, d in details.items()})
    ecrire_json(cible / "banque.json", {"candidates": details, "rushes": bilan})
    ecartes = sum(sum(b["rejets"].values()) for b in bilan)
    tri = {"elements": elements, "fini": FINI, "explication": (
        "## Ta banque de visages pour toutes tes miniatures\n"
        "Le générateur recopie ce qu'il voit : des yeux mi-clos, une bouche ouverte en pleine phrase, une lumière grise "
        "ou une caméra trop basse donnent un toi fatigué ou un inconnu. Ces captures ont été choisies dans tes rushes "
        "pour l'inverse : yeux ouverts vers l'objectif, bouche fermée, de face ou de trois quarts, net et bien éclairé, "
        "en écran entier, classées par pose et expression."
        + (f" {ecartes} images ont été écartées automatiquement." if ecartes else "") + "\n\n"
        "Garde seulement celles où tu te trouves vraiment à ton avantage. Retire toutes celles où tu portes un casque "
        "ou as un micro devant la bouche : le générateur les fait revenir sur une miniature sur deux. "
        f"Il en faut au moins {MIN_PHOTOS}, idéalement plusieurs de la même séance : toutes tes prochaines miniatures "
        "partiront de ces captures.")}
    carte_id = f"{CARTE}-v{version}"
    poser(projet, carte_id, "identite", "Quelles captures de toi on garde pour toutes tes miniatures ?",
          [(FINI, "J'ai fini")], libre=True, type_="tri", tri=tri)
    return carte_id, len(elements)


def valider(projet, carte_id):
    """Copie les photos gardées dans le dossier d'identité et écrit identite.json. Renvoie l'état validé."""
    reponse = lire_reponse(projet, carte_id)
    if reponse is None:
        raise ContratInvalide(f"identite : la carte « {carte_id} » n'a pas encore de réponse")
    carte = next(c for c in projet.etat()["cartes"] if c["id"] == carte_id)
    par_id = {e["id"]: e for e in carte["tri"]["elements"]}
    gardees = [(i, (c or {}).get("note", "")) for i, c in (reponse.get("elements") or {}).items()
               if (c or {}).get("statut") == "garder"]
    if len(gardees) < MIN_PHOTOS:
        raise ContratInvalide(f"identite : {len(gardees)} photo(s) gardée(s), il en faut au moins {MIN_PHOTOS}")

    cible = dossier_banque()
    cible.mkdir(parents=True, exist_ok=True)
    anciennes = [p for p in cible.iterdir() if p.is_file()]
    if any(f.suffix.lower() in IMAGES for f in anciennes):   # l'ancien jeu n'est jamais effacé : anciennes/<date>/
        archive = cible / "anciennes" / dt.datetime.now().strftime("%Y-%m-%d-%H%M%S")
        archive.mkdir(parents=True)
        for fichier in anciennes:
            shutil.move(str(fichier), archive / fichier.name)

    passage = projet.chemin(par_id[gardees[0][0]]["media"]).parent
    details = {}
    if (passage / "banque.json").is_file():
        details = json.loads((passage / "banque.json").read_text(encoding="utf-8")).get("candidates", {})
    photos = []
    for rang, (ident, note) in enumerate(sorted(gardees), start=1):
        element = par_id[ident]
        nom = f"photo-{rang:02d}.jpg"
        shutil.copy2(projet.chemin(element["media"]), cible / nom)
        infos = details.get(ident, {})
        photos.append({"fichier": nom, "source": element["titre"].split(" · ", 1)[1], "meta": element.get("meta", ""),
                       "note": note, "pose": infos.get("pose", ""), "expression": infos.get("expression", ""),
                       "seance": infos.get("seance", "")})
    fiche = {"valide_le": maintenant(), "carte": f"{projet.racine.name}/{carte_id}", "photos": photos,
             "consigne": reponse.get("texte", "")}
    ecrire_json(cible / "identite.json", fiche)
    lignes = ["# Ma banque de visages", "",
              f"Validée dans la régie le {fiche['valide_le']}. Seul visage à reproduire dans les miniatures : on en donne "
              "toujours deux captures de la même séance, dont l'expression colle à la source.", "",
              "| Capture | Séance | Pose | Expression | Usage |", "|---|---|---|---|---|"]
    lignes += [f"| {Path(p['fichier']).stem} | {p['seance'] or p['source']} | {p['pose']} | {p['expression']} | "
               f"{p['note']} |" for p in photos]
    lignes += ["", "Note dans la colonne Usage la paire qui donne les visages les plus fidèles (« meilleure, avec photo-02 »), "
               "et « à éviter » pour une capture qui fait revenir un casque, un micro ou des lunettes : elle ne sera plus "
               "donnée au générateur.", "",
               "L'empreinte de ressemblance (`empreinte.json`) se reconstruit d'elle-même quand la banque change."]
    if fiche["consigne"]:
        lignes += ["", f"Consigne : {fiche['consigne']}"]
    (cible / "README.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    projet.etape("identite", "fait", f"{len(photos)} captures validées dans la banque de visages")
    empreinte_de_la_banque()
    return etat()


def empreinte_de_la_banque():
    """Construit l'empreinte de ressemblance de la banque si SFace est installé ; sinon `yi ressemblance` le fera."""
    from .visage import VisageIndisponible, modeles
    from .visage.ressemblance import SansIdentite, construire
    if not modeles.sface_pret():
        return None
    try:
        return construire()
    except (VisageIndisponible, SansIdentite):
        return None
