"""Google Flow pour les chaînes de miniatures : le pilote du navigateur et les aides locales qui l'entourent.

Le pilote est `yi/pilote/flow.mjs` : il passe par
`dev-browser --connect` sur le Chrome du créateur, ou par la commande réglée dans `[generation] navigateur_commande`.
`yi flow` y ajoute ce qui se fait sans navigateur :

- `importer` convertit d'abord en JPG sur fond blanc les PNG transparents (logos) et les grandes captures, que Flow
  importe mal, en gardant le nom du fichier, qui devient le nom de l'ingrédient dans Flow ;
- `logos` assemble plusieurs logos sur une seule image, donnée en un seul ingrédient (« les quatre logos de la
  deuxième image ») ;
- `planche` met côte à côte des images numérotées, avec leur score `yi ressemblance` quand on donne la source, pour
  choisir à l'œil la meilleure d'une étape.

Sans dev-browser ni commande réglée, l'assistant pilote Flow avec son propre outil de navigateur en suivant
`skills/miniatures/methodes/<vN>/references/flow.md` : les aides locales servent de la même façon.
"""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from .contrat import ContratInvalide

PILOTE = Path(__file__).resolve().parent / "pilote" / "flow.mjs"
LARGEUR_MAX = 1920          # au-delà, Flow importe lentement et n'en tire rien de plus
FOND = (255, 255, 255)


class PiloteIndisponible(RuntimeError):
    """Node ou le pilote de Flow manquent."""


def _pil():
    try:
        from PIL import Image
    except ImportError as erreur:   # le Python du kit l'a toujours ; un Python système peut ne pas l'avoir
        raise PiloteIndisponible("Pillow manque : relance l'installateur du kit (yi installer)") from erreur
    return Image


def pour_flow(source, dossier):
    """La copie que Flow importe bien : JPG sur fond blanc (transparence aplatie), au plus LARGEUR_MAX de large, même
    nom de fichier (l'ingrédient s'appelle ainsi dans Flow). Une image déjà convenable est rendue telle quelle."""
    Image = _pil()
    source = Path(source)
    with Image.open(source) as img:
        transparente = img.mode in ("RGBA", "LA", "P") and ("transparency" in img.info or img.mode != "P")
        if source.suffix.lower() in (".jpg", ".jpeg") and img.width <= LARGEUR_MAX and not transparente:
            return source
        rgba = img.convert("RGBA")
    fond = Image.new("RGB", rgba.size, FOND)
    fond.paste(rgba, mask=rgba.split()[-1])
    if fond.width > LARGEUR_MAX:
        fond = fond.resize((LARGEUR_MAX, round(fond.height * LARGEUR_MAX / fond.width)), Image.LANCZOS)
    cible = Path(dossier) / f"{source.stem}.jpg"
    fond.save(cible, "JPEG", quality=92)
    return cible


def flouter(source, sortie):
    """Une copie de la source où chaque visage est fortement flouté, pour une source que Flow refuse d'importer (il
    refuse certains visages connus). Le nom du fichier reste celui de la source : la copie va dans un autre dossier
    (`sources/flou/rNN.jpg`) et prend le même nom d'ingrédient dans Flow. Renvoie (chemin écrit, nombre de visages)."""
    _pil()                                    # lève une erreur claire si Pillow manque, avant tout travail
    from PIL import ImageFilter
    from .visage.detection import ouvrir, visages
    img = ouvrir(source)
    trouves = visages(img, avec_empreinte=False, seuil=0.5, precis=False)
    for v in trouves:
        x, y, l, h = (int(c) for c in v["boite"])
        marge_x, marge_y = l // 8, h // 8
        boite = (max(0, x - marge_x), max(0, y - marge_y), min(img.width, x + l + marge_x), min(img.height, y + h + marge_y))
        zone = img.crop(boite).filter(ImageFilter.GaussianBlur(radius=max(8, l // 14)))
        img.paste(zone, boite[:2])
    sortie = Path(sortie)
    if sortie.suffix == "" or sortie.is_dir():
        sortie = sortie / f"{Path(source).stem}.jpg"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    img.save(sortie, "JPEG", quality=92)
    return sortie, len(trouves)


def logos(fichiers, sortie, cote=360, marge=60):
    """Les logos côte à côte, chacun centré dans un carré blanc, sur une seule image JPG. Renvoie le chemin écrit."""
    if len(fichiers) < 2:
        raise ContratInvalide("flow logos : donne au moins deux logos (un seul logo s'importe tel quel)")
    Image = _pil()
    planche = Image.new("RGB", (len(fichiers) * (cote + marge) + marge, cote + 2 * marge), FOND)
    for rang, fichier in enumerate(fichiers):
        with Image.open(fichier) as img:
            logo = img.convert("RGBA")
        logo.thumbnail((cote, cote), Image.LANCZOS)
        x = marge + rang * (cote + marge) + (cote - logo.width) // 2
        planche.paste(logo, (x, marge + (cote - logo.height) // 2), mask=logo.split()[-1])
    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    planche.save(sortie, "JPEG", quality=92)
    return sortie


def planche(images, sortie, noter=False, source=None, colonnes=4, largeur=688):
    """Une planche des images, chacune avec son nom et, avec `noter` (ou une `source`, dont le visage ne doit pas être
    resté), son verdict et son score de ressemblance, pour choisir à l'œil. Renvoie (chemin écrit, [notes])."""
    if not images:
        raise ContratInvalide("flow planche : donne au moins une image")
    Image = _pil()
    from PIL import ImageDraw
    notes = []
    if noter or source is not None:
        from .visage import ressemblance
        reference = ressemblance.charger()
        for image in images:
            r = ressemblance.noter(image, reference, source)
            notes.append({"image": str(image), "verdict": r["verdict"], "score": r.get("score")})
    hauteur = round(largeur * 9 / 16)
    lignes = -(-len(images) // colonnes)
    feuille = Image.new("RGB", (colonnes * largeur, lignes * hauteur), (20, 20, 20))
    dessin = ImageDraw.Draw(feuille)
    try:
        from PIL import ImageFont
        police = ImageFont.load_default(size=max(18, largeur // 24))
    except TypeError:   # Pillow d'avant 10.1 : police fixe
        police = None
    for rang, image in enumerate(images):
        with Image.open(image) as img:
            vignette = img.convert("RGB")
        vignette.thumbnail((largeur, hauteur), Image.LANCZOS)
        x, y = (rang % colonnes) * largeur, (rang // colonnes) * hauteur
        feuille.paste(vignette, (x + (largeur - vignette.width) // 2, y + (hauteur - vignette.height) // 2))
        etiquette = Path(image).stem
        if notes:
            n = notes[rang]
            etiquette += f" · {n['verdict']}" + (f" {n['score']:.2f}".replace(".", ",") if n["score"] is not None else "")
        boite = dessin.textbbox((x + 8, y + 8), etiquette, font=police)
        dessin.rectangle((boite[0] - 4, boite[1] - 3, boite[2] + 4, boite[3] + 3), fill=(0, 0, 0))
        dessin.text((x + 8, y + 8), etiquette, fill=(255, 220, 0), font=police)
    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    feuille.save(sortie, "PNG" if sortie.suffix.lower() == ".png" else "JPEG", **({} if sortie.suffix.lower() == ".png" else {"quality": 88}))
    return sortie, notes


def piloter(arguments, importer=False):
    """Lance le pilote de Flow (`flow.mjs`) et rend son code de sortie : 0 ok, 3 navigateur injoignable, 4 refus de
    Flow. Avec `importer`, les fichiers (après le projet) passent d'abord par `pour_flow`."""
    node = shutil.which("node")
    if node is None:
        raise PiloteIndisponible("Node est introuvable : installe-le (le moteur des Shorts en a besoin aussi), ou pilote "
                                 "Flow avec l'outil de navigateur de ton assistant (references/flow.md)")
    if not PILOTE.is_file():
        raise PiloteIndisponible(f"pilote de Flow introuvable : {PILOTE}")
    with tempfile.TemporaryDirectory(prefix="yi-flow-") as tampon:
        if importer:
            projet, *fichiers = arguments
            for f in fichiers:
                if not Path(f).is_file():
                    raise FileNotFoundError(f)
            arguments = [projet] + [str(pour_flow(f, tampon)) for f in fichiers]
        commande = "importer" if importer else arguments.pop(0)
        return subprocess.run([node, str(PILOTE), commande, *arguments], env=dict(os.environ)).returncode


def liste_json(chemin):
    """Vérifie une liste de générations avant de la donner au pilote (on n'apprend une faute qu'après un lancement)."""
    items = json.loads(Path(chemin).read_text(encoding="utf-8"))
    if not isinstance(items, list) or not items:
        raise ContratInvalide("flow generer : la liste est un tableau JSON non vide")
    for it in items:
        if not isinstance(it, dict) or not it.get("lab") or not it.get("prompt"):
            raise ContratInvalide("flow generer : chaque élément a un « lab » et un « prompt »")
        if str(it.get("taille", "2K")).upper() not in ("1K", "2K"):
            raise ContratInvalide(f"flow generer : {it['lab']} : taille 1K ou 2K")
    return items
