"""Les deux modèles de visage : YuNet livré avec le kit, SFace téléchargé une fois et vérifié.

SFace va dans `<runtime>/modeles/` (`[montage] runtime_rendu`, `~/.local/share/yi-runtime` par défaut), à côté du
Python du kit ; `YI_MODELES_VISAGE` désigne un autre dossier. Un fichier dont l'empreinte SHA-256 ne correspond pas
n'est jamais gardé.
"""
import hashlib
import os
import urllib.error
import urllib.request
from pathlib import Path

from . import VisageIndisponible

ICI = Path(__file__).resolve().parent / "modeles"

YUNET = {"fichier": "face_detection_yunet_2023mar.onnx",
         "sha256": "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"}
SFACE = {"fichier": "face_recognition_sface_2021dec.onnx",
         "sha256": "0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79",
         "taille": 38_696_353,
         "urls": ["https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/"
                  "face_recognition_sface_2021dec.onnx",
                  "https://huggingface.co/opencv/face_recognition_sface/resolve/main/"
                  "face_recognition_sface_2021dec.onnx"]}


def yunet():
    return ICI / YUNET["fichier"]


def dossier(reglages=None):
    if os.environ.get("YI_MODELES_VISAGE"):
        return Path(os.environ["YI_MODELES_VISAGE"]).expanduser()
    from ..installer import dossier_runtime
    return dossier_runtime(reglages) / "modeles"


def sface(reglages=None):
    return dossier(reglages) / SFACE["fichier"]


def sha256(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def sface_pret(reglages=None):
    """SFace est là, à la bonne taille (l'empreinte complète est vérifiée au téléchargement)."""
    f = sface(reglages)
    return f.is_file() and f.stat().st_size == SFACE["taille"]


def telecharger_sface(reglages=None, ouvrir=None, dire=print):
    """Télécharge SFace s'il manque, vérifie son SHA-256 et le range. Renvoie son chemin ; VisageIndisponible sinon."""
    cible = sface(reglages)
    if sface_pret(reglages) and sha256(cible) == SFACE["sha256"]:
        return cible
    cible.parent.mkdir(parents=True, exist_ok=True)
    partiel = cible.with_name(cible.name + ".part")
    ouvrir = ouvrir or (lambda url: urllib.request.urlopen(url, timeout=60))
    erreurs = []
    for url in SFACE["urls"]:
        dire(f"visage : téléchargement du modèle SFace (39 Mo, une seule fois) -> {cible.parent}")
        try:
            with ouvrir(url) as r, partiel.open("wb") as sortie:
                while morceau := r.read(1 << 20):
                    sortie.write(morceau)
        except (urllib.error.URLError, OSError) as erreur:
            erreurs.append(f"{url.split('/')[2]} : {erreur}")
            partiel.unlink(missing_ok=True)
            continue
        recue = sha256(partiel)
        if recue != SFACE["sha256"]:
            erreurs.append(f"{url.split('/')[2]} : empreinte {recue[:12]}… au lieu de {SFACE['sha256'][:12]}…")
            partiel.unlink(missing_ok=True)
            continue
        os.replace(partiel, cible)
        return cible
    raise VisageIndisponible("le modèle de ressemblance SFace n'a pas pu se télécharger (" + " ; ".join(erreurs)
                             + ") : vérifie la connexion, puis relance `yi installer`")
