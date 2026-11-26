"""La banque de visages : les captures des vidéos du créateur qui le montrent à son avantage.

Le générateur d'images recopie l'expression, les paupières, les cernes, l'angle et la lumière de la capture qu'on lui
donne : une image prise en pleine phrase, les yeux mi-clos, sous un jour gris ou en contre-plongée donne un créateur
fatigué et vieilli, et une main ou un regard détourné donne un inconnu. On ne garde donc que les instants où il a
les yeux grands ouverts, la bouche fermée (un silence entre deux phrases, un sourire), le visage de face ou de trois
quarts, assez grand, net et bien éclairé.

Les mesures, calées le 8/11/2026 sur les captures ratées et réussies du créateur et sur deux de ses rushes :
- bouche ouverte : part de pixels très sombres ou de dents entre les lèvres (bouche fermée 0,00-0,12 ; en pleine phrase
  0,16-0,55) ;
- yeux : contraste et part d'iris de l'œil le moins ouvert, classés à l'intérieur du rush, parce que la lumière et la
  caméra changent tout : on garde les 40 % du haut, et jamais un contraste sous 0,60 ;
- main ou micro devant la bouche : le bas du visage s'écarte de la médiane du rush de plus de 0,32 (0,19-0,30 sans
  rien devant) ;
- tangage : place du nez entre les yeux et la bouche (contre-plongée 0,52-0,56 ; à hauteur des yeux 0,60-0,62) ;
- lumière : luminance des joues (jour gris 0,37-0,51 ; belle lumière 0,61-0,74) ;
- sourire : largeur de la bouche sur l'écart des yeux (en parlant 0,78-0,81 ; sourire fermé 0,91-0,92).
Les captures sont toujours l'écran entier, jamais recadrées : c'est ce qui a donné les visages ressemblants.
"""
import shutil
import subprocess
from pathlib import Path

from . import VisageIndisponible

CADENCE = 2.0          # images analysées par seconde de rush
MAX_ANALYSE = 1500     # images analysées au plus par rush (la cadence baisse sur un long rush)
LARGEUR_ANALYSE = 960
ECART_S = 2.5          # deux captures gardées d'un même rush sont au moins à tant de secondes
# Filtres stricts : une image qui en rate un n'entre jamais dans la banque.
DETECTION_MIN = 0.85
TAILLE_RELATIVE_MIN = 0.12    # le visage fait au moins 12 % de la largeur de l'image (18 à 25 % chez le créateur)
LACET_MAX = 0.30              # de face ou de trois quarts, jamais de profil
ROULIS_MAX = 15.0
BOUCHE_OUVERTE_MAX = 0.12
YEUX_MIN = 0.60               # contraste de l'œil, en absolu ; puis les 40 % du haut du rush
YEUX_RANG_MIN = 0.6
YEUX_PHOTO_MIN = 0.75         # une photo seule n'a pas de rush pour la classer : seuil absolu
OCCLUSION_MAX = 0.32
MEDIANE_MIN = 15              # images de visage nécessaires pour une médiane du rush fiable
# Filtres souples : relâchés, et signalés, quand un rush n'a pas assez d'images qui les passent.
TANGAGE_MIN = 0.57
LUMIERE_MIN = 0.55
SOURIRE = 0.87
FACE = 0.12


def pose_de(v):
    if abs(v["lacet"]) < FACE:
        nom = "de face"
    else:
        nom = "trois quarts vers la droite" if v["lacet"] > 0 else "trois quarts vers la gauche"
    return nom + (", tête penchée" if abs(v["roulis"]) > 8 else "")


def expression_de(v):
    return "sourire fermé" if v["bouche"] >= SOURIRE else "neutre, bouche fermée"


def defauts_pose(v, largeur):
    """Les filtres stricts de détection et de pose que le visage rate (vide = il passe)."""
    d = []
    if v["score_det"] < DETECTION_MIN:
        d.append("visage en partie caché")
    if v["boite"][2] < TAILLE_RELATIVE_MIN * largeur:
        d.append("visage trop petit")
    if abs(v["lacet"]) > LACET_MAX:
        d.append("de profil")
    if abs(v["roulis"]) > ROULIS_MAX:
        d.append("tête trop penchée")
    return d


def defauts_expression(v, rang_yeux=None):
    """Les filtres stricts d'expression : bouche, yeux, main devant la bouche (`ecart` posé par la banque)."""
    d = []
    if v["bouche_ouverte"] > BOUCHE_OUVERTE_MAX:
        d.append("bouche ouverte")
    if v["yeux"] < (YEUX_MIN if rang_yeux is not None else YEUX_PHOTO_MIN) or (
            rang_yeux is not None and rang_yeux < YEUX_RANG_MIN):
        d.append("yeux mi-clos ou fermés")
    if v.get("ecart") is not None and v["ecart"] > OCCLUSION_MAX:
        d.append("main ou objet devant le visage")
    return d


def defauts(v, largeur):
    """Tous les filtres stricts, pour une photo seule (sans rush pour classer les yeux)."""
    return defauts_pose(v, largeur) + defauts_expression(v)


def reserves(v):
    """Les filtres souples que le visage rate : il peut entrer, mais la carte le dit."""
    r = []
    if v.get("tangage") is not None and v["tangage"] < TANGAGE_MIN:
        r.append("caméra un peu basse (contre-plongée)")
    if v["lumiere"] < LUMIERE_MIN:
        r.append("lumière terne")
    return r


def note(v):
    """Plus c'est haut, mieux c'est : yeux ouverts, bouche bien fermée, de face, lumière, netteté, silence."""
    return (2.0 * min(v["yeux"], 1.1) + 1.0 * v.get("rang_yeux", 0.5) - 4.0 * v["bouche_ouverte"] - 1.5 * abs(v["lacet"])
            + 1.0 * min(v["lumiere"], 0.75) + 0.6 * (not reserves(v)) + 0.15 * min(v["nettete"], 6.0) / 6.0
            + 0.3 * bool(v.get("silence")) + 0.2 * (v["bouche"] >= SOURIRE))


def choisir(candidats, nombre, ecart_s=ECART_S):
    """Les meilleures captures, variées : chaque pose et expression à tour de rôle, jamais deux trop proches."""
    classes = {}
    for c in sorted(candidats, key=lambda c: -c["note"]):
        classes.setdefault((c["pose"], c["expression"]), []).append(c)
    ordre = sorted(classes.values(), key=lambda l: -l[0]["note"])
    gardes = []

    def libre(c):
        return all(g["video"] != c["video"] or abs(g["instant"] - c["instant"]) >= ecart_s for g in gardes)

    while len(gardes) < nombre and any(ordre):
        for liste in ordre:
            while liste and not libre(liste[0]):
                liste.pop(0)
            if liste and len(gardes) < nombre:
                gardes.append(liste.pop(0))
        ordre = [l for l in ordre if l]
    return gardes


def _images(video, reglages):
    """(instant, image réduite à LARGEUR_ANALYSE, image en pleine résolution) pour chaque image analysée du rush.

    L'image gardée est celle-là même qui a été mesurée : la réextraire à son instant tombe souvent une image à côté,
    et en pleine phrase la bouche s'ouvre d'une image à l'autre.
    """
    from PIL import Image
    from ..media import sonder
    duree = sonder(video, reglages)["duree_s"] or 0.0
    cadence = min(CADENCE, MAX_ANALYSE / duree) if duree > 0 else CADENCE
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise VisageIndisponible("ffmpeg est introuvable : installe ffmpeg")
    proc = subprocess.Popen([ffmpeg, "-nostdin", "-v", "error", "-i", str(video), "-vf",
                             f"fps={cadence:.4f}", "-f", "image2pipe", "-vcodec", "ppm", "-"],
                            stdout=subprocess.PIPE)
    rang = 0
    try:
        while True:
            entete = b""
            while entete.count(b"\n") < 3:   # P6\n<l> <h>\n255\n
                octet = proc.stdout.read(1)
                if not octet:
                    return
                entete += octet
            _, dims, _ = entete.split(b"\n")[:3]
            l, h = map(int, dims.split())
            donnees = proc.stdout.read(l * h * 3)
            if len(donnees) < l * h * 3:
                return
            grande = Image.frombytes("RGB", (l, h), donnees)
            petite = grande if l <= LARGEUR_ANALYSE else grande.resize(
                (LARGEUR_ANALYSE, max(2, round(h * LARGEUR_ANALYSE / l))), Image.BILINEAR)
            yield rang / cadence, petite, grande
            rang += 1
    finally:
        proc.stdout.close()
        proc.wait()


def _silences(video, instants, reglages):
    """Pour chaque instant, vrai si le créateur se tait (±0,25 s sous le quart du niveau de sa parole) ; None sans son."""
    import numpy as np
    ffmpeg = shutil.which("ffmpeg")
    r = subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "8000",
                        "-f", "s16le", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        return [None] * len(instants)
    son = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32)
    fen = 2000   # 0,25 s à 8 kHz
    niveaux = [float(np.sqrt(np.mean(son[max(0, int(t * 8000) - fen):int(t * 8000) + fen] ** 2) + 1e-9))
               for t in instants]
    parole = float(np.percentile(niveaux, 90)) if niveaux else 0.0
    return [n < 0.25 * parole for n in niveaux] if parole > 0 else [None] * len(instants)


def _rangs(valeurs):
    """Le rang de chaque valeur dans la liste, de 0 (la plus basse) à 1 (la plus haute)."""
    import numpy as np
    v = np.asarray(valeurs, dtype=np.float64)
    if len(v) < 2:
        return [1.0] * len(v)
    return list(v.argsort().argsort() / (len(v) - 1))


def analyser(video, reglages=None, reference=None, a_revoir=0.60, garder_dans=None):
    """Tous les visages candidats d'un rush, mesurés. `reference` (empreinte du créateur) écarte les autres personnes.
    `garder_dans` : dossier où ranger en pleine résolution les images qui peuvent devenir des captures (`capture`).

    Renvoie {candidats: [...], images: n, rejets: {défaut: n}}.
    """
    import numpy as np
    from .detection import empreinte, visages
    video = Path(video)
    vus, rejets, n = [], {}, 0

    def rejeter(defaut):
        rejets[defaut] = rejets.get(defaut, 0) + 1

    for instant, img, grande in _images(video, reglages):
        n += 1
        trouves = visages(img, avec_empreinte=False, avec_expression=True, reglages=reglages, precis=False)[:3]
        if not trouves:
            rejeter("aucun visage")
            continue
        retenu = None
        for v in trouves:   # le créateur et, sur un plateau, ses invités : la référence tranche
            if reference is not None:
                v["ressemblance"] = round(float(empreinte(img, v["points"], reglages) @ reference), 3)
                if v["ressemblance"] < a_revoir:
                    continue
            retenu = v
            break
        if retenu is None:
            rejeter("une autre personne")
            continue
        retenu.update(video=str(video), instant=round(instant, 2), largeur=img.width)
        if garder_dans is not None and not defauts_pose(retenu, img.width) \
                and retenu["bouche_ouverte"] <= BOUCHE_OUVERTE_MAX and retenu["yeux"] >= YEUX_MIN:
            retenu["capture"] = str(Path(garder_dans) / f"{video.stem}-{n:05d}.jpg")
            grande.save(retenu["capture"], quality=95)
        vus.append(retenu)

    # Ce qui se juge contre le rush lui-même : les yeux (la meilleure moitié) et le bas du visage (sa médiane).
    if len(vus) >= MEDIANE_MIN:
        mediane = np.median([v["_trame"] for v in vus], 0)
        for v in vus:
            v["ecart"] = round(float(np.abs(v["_trame"] - mediane).mean()), 3)
    rangs = [(a + b) / 2 for a, b in zip(_rangs([v["yeux"] for v in vus]), _rangs([v["yeux_sombres"] for v in vus]))]
    candidats = []
    for v, rang in zip(vus, rangs):
        v.pop("_trame", None)
        v["rang_yeux"] = round(float(rang), 3)
        d = defauts_pose(v, v["largeur"]) + defauts_expression(v, rang)
        for defaut in d:
            rejeter(defaut)
        if not d:
            candidats.append(v)
    silences = _silences(video, [c["instant"] for c in candidats], reglages) if candidats else []
    for c, s in zip(candidats, silences):
        c["silence"] = s
        c["pose"], c["expression"], c["reserves"] = pose_de(c), expression_de(c), reserves(c)
        c["note"] = round(note(c), 3)
    return {"candidats": candidats, "images": n, "rejets": rejets}


def extraire(c, sortie):
    """La capture en pleine résolution et en écran entier : l'image mesurée si elle a été gardée, sinon celle du rush
    à son instant."""
    if c.get("capture") and Path(c["capture"]).is_file():
        from PIL import Image
        with Image.open(c["capture"]) as img:
            img.convert("RGB").save(sortie, quality=95)
        return sortie
    from ..media import executer
    video, instant = c["video"], c["instant"]
    executer(["ffmpeg", "-y", "-v", "error", "-ss", f"{instant:.3f}", "-i", str(video), "-frames:v", "1", "-q:v", "2",
              str(sortie)])
    return sortie


def meta(c):
    """Ce que la carte de tri dit d'une capture : où, la pose, l'expression et ses réserves."""
    minutes, secondes = divmod(int(c["instant"]), 60)
    morceaux = [f"à {minutes} min {secondes:02d} s", c["pose"], c["expression"]]
    if c.get("silence"):
        morceaux.append("entre deux phrases")
    morceaux += c.get("reserves", [])
    return " · ".join(morceaux)[:200]


def constituer(videos, nombre_par_video, reglages=None, reference=None, a_revoir=0.60, garder_dans=None):
    """Les meilleures captures de chaque rush, choisies pour la banque. Renvoie (choisies, bilan par rush)."""
    choisies, bilan = [], []
    for video in videos:
        a = analyser(video, reglages, reference, a_revoir, garder_dans)
        prises = choisir(a["candidats"], nombre_par_video)
        bilan.append({"video": str(video), "images": a["images"], "candidats": len(a["candidats"]),
                      "gardees": len(prises), "rejets": a["rejets"]})
        choisies += prises
    return choisies, bilan

