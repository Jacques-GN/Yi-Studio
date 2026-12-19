"""`yi installer` : prépare sur la machine du créateur ce que le kit ne peut pas embarquer.

Tout va dans un seul dossier, `[montage] runtime_rendu` des réglages (`~/.local/share/yi-runtime` par défaut) :
- `python/` : un Python avec numpy et onnxruntime (dérush, intro de podcast). `bin/yi` l'utilise dès qu'il existe ;
- `modeles/` : le modèle de ressemblance des visages (SFace, 39 Mo), téléchargé et vérifié par SHA-256 ;
- `node_modules/` : Playwright et son Chromium, pour le moteur de motion ;
- `rea-video/` : le dépôt rea-video et son Python dédié (analyse des vidéos de référence, outil du socle).

Rien n'est installé ailleurs, rien n'est écrit dans le dépôt, et une installation déjà faite n'est pas refaite.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import generation
from .reglages import charger, chemin
from .systeme import WINDOWS, conseil_whisper, python_de

RACINE = Path(__file__).resolve().parent.parent
PYTHON_VOULU = "3.12"


def dossier_runtime(reglages=None):
    r = reglages if reglages is not None else charger()
    return chemin(r["montage"]["runtime_rendu"])


def python_runtime(reglages=None):
    """Le Python du runtime s'il est installé, sinon None."""
    candidat = python_de(dossier_runtime(reglages) / "python")
    return candidat if candidat.is_file() else None


def _lancer(argv, cwd=None):
    print("  $", " ".join(str(a) for a in argv), flush=True)
    subprocess.run([str(a) for a in argv], cwd=cwd, check=True)


def installer_python(runtime):
    venv = runtime / "python"
    uv = shutil.which("uv")
    if not python_de(venv).is_file():
        if uv:
            _lancer([uv, "venv", "--quiet", "--python", PYTHON_VOULU, venv])
        else:
            _lancer([sys.executable, "-m", "venv", venv])
    python = python_de(venv)
    exigences = RACINE / "requirements.txt"
    if uv:
        _lancer([uv, "pip", "install", "--quiet", "--python", python, "-r", exigences])
    else:
        _lancer([python, "-m", "pip", "install", "--quiet", "-r", exigences])
    return python


def installer_motion(runtime):
    npm, npx = shutil.which("npm"), shutil.which("npx")
    if npm is None or npx is None:
        raise RuntimeError("Node.js est introuvable : installe-le (nodejs.org), puis relance `yi installer`")
    if not (runtime / "package.json").is_file():
        (runtime / "package.json").write_text(json.dumps({"name": "yi-runtime", "private": True}) + "\n", encoding="utf-8")
    if not (runtime / "node_modules" / "playwright").is_dir():
        _lancer([npm, "install", "--silent", "--no-fund", "--no-audit", "playwright"], cwd=runtime)
    _lancer([npx, "playwright", "install", "chromium"], cwd=runtime)


REA_VIDEO_URL = "https://github.com/JuneYaooo/rea-video.git"
REA_VIDEO_HEADLESS = "opencv-python-headless>=4.8,<5"


def installer_rea_video(runtime, reglages=None):
    """Installe rea-video (outil du socle) dans `<runtime>/rea-video` : dépôt cloné, venv dédié, extrait `[ocr]`.

    Recette manuelle de docs/OUTILS.md : pip install `[ocr]` pose opencv-python (GUI), que l'on remplace par la version
    headless. Ne refait rien si l'exécutable est déjà là. Renvoie le chemin de l'exécutable."""
    from . import reference
    exe = reference.executable(reglages)
    if exe is not None:
        return exe
    git = shutil.which("git")
    if git is None:
        raise RuntimeError("Git est introuvable : installe-le (git-scm.com), puis relance `yi installer`")
    racine = runtime / "rea-video"
    src, venv = racine / "src", racine / "venv"
    racine.mkdir(parents=True, exist_ok=True)
    if not (src / ".git").exists():
        if src.exists():
            shutil.rmtree(src)
        _lancer([git, "clone", "--depth", "1", REA_VIDEO_URL, src])
    python = python_de(venv)
    uv = shutil.which("uv")
    if not python.is_file():
        if uv:
            _lancer([uv, "venv", "--quiet", "--python", PYTHON_VOULU, venv])
        else:
            _lancer([python_runtime(reglages) or sys.executable, "-m", "venv", venv])
    pip = ([uv, "pip", "install", "--quiet", "--python", python] if uv
           else [python, "-m", "pip", "install", "--quiet", "--disable-pip-version-check"])
    _lancer(pip + [f"{src}[ocr]"])
    desinstaller = ([uv, "pip", "uninstall", "--python", python, "opencv-python"] if uv
                    else [python, "-m", "pip", "uninstall", "-y", "opencv-python"])
    _lancer(desinstaller)
    _lancer(pip + ["--force-reinstall", "--no-deps", REA_VIDEO_HEADLESS])
    exe = reference.executable(reglages)
    if exe is None:
        raise RuntimeError(f"rea-video installé dans {racine} mais son exécutable est introuvable")
    return exe


def etat(reglages=None, essayer=False):
    """Ce qui est prêt et ce qui manque, sans rien installer ; `essayer` lance whisper.cpp une fois pour de vrai."""
    r = reglages if reglages is not None else charger()
    runtime = dossier_runtime(r)
    python = python_runtime(r)
    modules = {}
    if python is not None:
        for module in ("numpy", "onnxruntime", "PIL"):
            ok = subprocess.run([str(python), "-c", f"import {module}"], capture_output=True).returncode == 0
            modules[module] = ok
    from .rendu.motion_dom import MotionIndisponible, verifier
    try:
        verifier(r)
        motion = True
    except MotionIndisponible:
        motion = False
    from . import reference
    from .visage import modeles
    return {"runtime": str(runtime), "python": str(python) if python else None, "modules": modules,
            "visage": modeles.sface_pret(r), "reference": reference.executable(r) is not None,
            "ffmpeg": shutil.which("ffmpeg") is not None, "filtres_manquants": filtres_manquants(), "node": shutil.which("node") is not None, "motion": motion,
            **etat_transcription(r, essayer), "generation": generation.etat(r)}


def etat_transcription(reglages=None, essayer=False):
    """La transcription du dérush : whisper.cpp sur la machine par défaut, une clé ElevenLabs ou Replicate en option."""
    from . import transcription
    r = reglages if reglages is not None else charger()
    cle = bool(os.environ.get("ELEVENLABS_API_KEY") or os.environ.get("REPLICATE_API_TOKEN"))
    try:
        service = transcription.service_disponible(r["transcription"]["service"])
    except (transcription.CleManquante, ValueError):
        service = None
    essai = transcription.essai_whisper() if essayer and service == "whisper" else None
    return {"transcription": service is not None and essai is not False, "service_transcription": service,
            "cle_transcription": cle, "whisper": transcription.whisper_cli() is not None,
            "modele_whisper": transcription.modele_whisper().is_file(), "whisper_lance": essai}


def filtres_manquants():
    """Les filtres requis par le montage que le ffmpeg trouvé n'a pas (vide si ffmpeg manque : c'est dit ailleurs)."""
    from . import FILTRES_REQUIS
    outil = shutil.which("ffmpeg")
    if outil is None:
        return []
    sortie = subprocess.run([outil, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    presents = {ligne.split()[1] for ligne in sortie.splitlines() if len(ligne.split()) > 2}
    return [f for f in FILTRES_REQUIS if f not in presents]


def complet(e):
    """Tout ce que le kit demande est-il prêt ?"""
    g = e.get("generation") or {"pret": True}
    return bool(e["ffmpeg"] and not e.get("filtres_manquants") and e["python"] and all(e["modules"].values())
                and e["motion"] and e["transcription"] and g["pret"] and e.get("visage", True)
                and e.get("reference", False))


def ranger_cle(service):
    """Range la clé ELEVENLABS_API_KEY ou REPLICATE_API_TOKEN dans le trousseau macOS, saisie par le créateur."""
    from . import TROUSSEAU, lire_trousseau
    nom = {"elevenlabs": "ELEVENLABS_API_KEY", "replicate": "REPLICATE_API_TOKEN"}[service]
    if sys.platform != "darwin":
        raise RuntimeError(f"le trousseau est propre à macOS : ajoute {nom} à ton environnement")
    print(f"Colle ta clé {service.capitalize()} quand macOS la demande (elle ne s'affiche pas), puis Entrée, deux fois.",
          flush=True)
    # -w en dernier : `security` demande la clé lui-même, elle ne passe ni par la ligne de commande ni par un fichier.
    subprocess.run(["/usr/bin/security", "add-generic-password", "-U", "-s", TROUSSEAU, "-a", nom, "-w"], check=True)
    if not lire_trousseau(nom):
        raise RuntimeError("la clé n'a pas été rangée dans le trousseau")
    return f"Clé {nom} rangée dans le trousseau macOS (service {TROUSSEAU})."


def resume(e):
    oui = lambda b: "prêt" if b else "MANQUE"  # noqa: E731
    lignes = [f"dossier du runtime : {e['runtime']}",
              f"  ffmpeg ........................ {oui(e['ffmpeg'] and not e.get('filtres_manquants'))}"
              + (f" (il manque {', '.join(e['filtres_manquants'])} : installe ffmpeg-full, `brew install ffmpeg-full` sur Mac)"
                 if e["ffmpeg"] and e.get("filtres_manquants") else ""),
              f"  Python du kit (numpy, onnx) ... {oui(e['python'] and all(e['modules'].values()))}",
              f"  ressemblance des visages ...... {oui(e.get('visage', True))}"
              + ("" if e.get("visage", True) else " (le modèle SFace se télécharge en relançant `yi installer`)"),
              f"  motion (Node, Playwright) ..... {oui(e['motion'])}",
              f"  rea-video (références) ........ {oui(e.get('reference'))}"
              + ("" if e.get("reference") else " (relance `yi installer`)"),
              f"  transcription du dérush ....... {oui(e['transcription'])}" + _detail_transcription(e)]
    g = e.get("generation")
    if g:
        nom = generation.FOURNISSEURS[g["fournisseur"]]
        lignes.append(f"  images et vidéos .............. {oui(g['pret'])} : {nom}"
                      + (" (recommandé)" if g["fournisseur"] == generation.RECOMMANDE else "") + f", {g['detail']}")
    return "\n".join(lignes)


def _detail_transcription(e):
    service = e.get("service_transcription")
    if service == "whisper" and e.get("whisper_lance") is False:
        reparer = "relance l'installateur du kit" if WINDOWS else "`brew upgrade whisper-cpp`, puis relance l'installateur du kit"
        return (f" : whisper.cpp est installé mais plante au lancement ({reparer}) ; en attendant, une clé ElevenLabs le remplace : `yi installer --cle elevenlabs`")
    if service == "whisper":
        return (" : whisper.cpp sur ton ordinateur, gratuit" + ("" if e.get("modele_whisper") else
                " (le modèle de 0,5 Go se télécharge au premier dérush)")
                + " ; une clé ElevenLabs, en option, est plus précise : `yi installer --cle elevenlabs`")
    if service:
        return f" : {'ElevenLabs' if service == 'elevenlabs' else 'Replicate'} (Scribe), avec ta clé"
    return f" (installe whisper.cpp : {conseil_whisper()})"


def installer(sans_motion=False, reglages=None):
    runtime = dossier_runtime(reglages)
    runtime.mkdir(parents=True, exist_ok=True)
    print("Python du kit (numpy, onnxruntime)…", flush=True)
    installer_python(runtime)
    print("Modèle de ressemblance des visages (SFace)…", flush=True)
    from .visage import modeles
    modeles.telecharger_sface(reglages, dire=lambda texte: print(texte, flush=True))
    if not sans_motion:
        print("Moteur de motion (Playwright et Chromium)…", flush=True)
        installer_motion(runtime)
    print("rea-video (analyse des vidéos de référence)…", flush=True)
    installer_rea_video(runtime, reglages)
    return etat(reglages)
