"""yi : le noyau d'outils de YouTube Ingénieur v1."""
import os
import subprocess
import sys
from pathlib import Path



def _version():
    """La version déclarée dans `.claude-plugin/plugin.json`, la seule que /release monte (jamais recopiée ici)."""
    import json
    try:
        return json.loads((Path(__file__).resolve().parent.parent / ".claude-plugin" / "plugin.json").read_text())["version"]
    except (OSError, ValueError, KeyError):
        return "0.0.0"


VERSION = _version()
CONTRAT = 1

# Les filtres de ffmpeg dont le montage a besoin : drawtext (textes, polices) et rubberband (voix accélérée sans
# changer sa hauteur). Le ffmpeg de base de Homebrew (depuis la 9) ne les a plus ; ffmpeg-full les a, mais Homebrew
# ne le met pas dans le PATH. On le place devant, une fois, dès que le paquet se charge : chaque appel à ffmpeg,
# direct ou par un sous-processus (moteur de motion, moteur des Shorts), prend alors le complet.
FILTRES_REQUIS = ("drawtext", "rubberband")
FFMPEG_COMPLET = ("/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin")


def _ffmpeg_complet_devant():
    chemins = os.environ.get("PATH", "").split(os.pathsep)
    for dossier in (os.environ.get("YI_FFMPEG_DIR", ""), *FFMPEG_COMPLET):
        if dossier and (Path(dossier) / "ffmpeg").is_file():
            if chemins[:1] != [dossier]:
                os.environ["PATH"] = os.pathsep.join([dossier, *[c for c in chemins if c != dossier]])
            return dossier
    return None


_ffmpeg_complet_devant()


# Les clés de transcription et de voix : l'environnement d'abord, sinon le trousseau macOS, où `yi installer --cle`
# les range (service « youtube-ingenieur », compte = nom de la variable). Elles ne sont jamais écrites dans un fichier.
CLES = ("ELEVENLABS_API_KEY", "REPLICATE_API_TOKEN")
TROUSSEAU = "youtube-ingenieur"


def lire_trousseau(nom):
    """La clé `nom` rangée dans le trousseau macOS, ou None (autre système, trousseau verrouillé, clé absente)."""
    if sys.platform != "darwin" or os.environ.get("YI_TROUSSEAU") == "0":
        return None
    try:
        r = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", TROUSSEAU, "-a", nom, "-w"],
                           capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() or None if r.returncode == 0 else None


def _cles_du_trousseau():
    for nom in CLES:
        if not os.environ.get(nom):
            valeur = lire_trousseau(nom)
            if valeur:
                os.environ[nom] = valeur


_cles_du_trousseau()
