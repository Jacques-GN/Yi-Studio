"""Le système qui fait tourner le kit : macOS, Linux, Windows, ou Ubuntu dans WSL sous Windows.

Ce qui change d'un système à l'autre vit ici et nulle part ailleurs : les verrous de fichier, la question « ce
processus tourne-t-il ? », la priorité basse des traitements lourds et l'emplacement du Python d'un environnement.

Sous WSL, le créateur voit tout depuis Windows : le navigateur qui ouvre la régie et l'outil de montage qui lit le XML
sont des programmes Windows. Ce module leur parle avec des chemins et des commandes de Windows.
"""
import os
import re
import shutil
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path, PurePosixPath

WINDOWS = os.name == "nt"

if WINDOWS:
    import msvcrt
else:
    import fcntl


class VerrouPris(Exception):
    """Le verrou est tenu par un autre processus (essai non bloquant)."""


def verrouiller(f, attendre=True):
    """Verrou exclusif sur le fichier ouvert `f`, entre processus. Sans `attendre`, lève VerrouPris s'il est tenu."""
    if not WINDOWS:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | (0 if attendre else fcntl.LOCK_NB))
        except BlockingIOError:
            raise VerrouPris() from None
        return
    # Windows verrouille un octet ; LK_LOCK n'attend qu'une dizaine de secondes, d'où la boucle
    f.seek(0)
    while True:
        try:
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            return
        except OSError:
            if not attendre:
                raise VerrouPris() from None
            time.sleep(0.2)


def deverrouiller(f):
    if not WINDOWS:
        fcntl.flock(f, fcntl.LOCK_UN)
        return
    f.seek(0)
    try:
        msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
    except OSError:
        pass


def processus_vivant(pid):
    """Le processus `pid` tourne-t-il ? Sous Windows, os.kill(pid, 0) le tuerait : on demande au système."""
    if not WINDOWS:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        return True
    import ctypes
    noyau = ctypes.windll.kernel32
    poignee = noyau.OpenProcess(0x1000, False, pid)   # PROCESS_QUERY_LIMITED_INFORMATION
    if not poignee:
        return False
    try:
        code = ctypes.c_ulong()
        return bool(noyau.GetExitCodeProcess(poignee, ctypes.byref(code))) and code.value == 259   # STILL_ACTIVE
    finally:
        noyau.CloseHandle(poignee)


def priorite_basse(argv, niveau):
    """`argv` lancé en priorité basse : `nice -n niveau` là où il existe ; Windows règle la priorité à la création."""
    if WINDOWS or not shutil.which("nice"):
        return list(argv)
    return ["nice", "-n", str(niveau), *argv]


def options_priorite_basse():
    """Les arguments de subprocess qui baissent la priorité sous Windows (vides ailleurs, où `nice` s'en charge)."""
    return {"creationflags": subprocess.BELOW_NORMAL_PRIORITY_CLASS} if WINDOWS else {}


# Le PATH du compte Windows. Une fenêtre (VS Code, et l'assistant qui y tourne) garde le PATH lu à son ouverture :
# ouverte avant l'installation, elle ne voit ni `yi`, ni ffmpeg, ni whisper-cli, pourtant installés. On relit donc
# celui que Windows garde dans le registre (le compte, puis la machine) et on y ajoute ce qui manque à cette session.
_CLES_PATH = (("HKEY_CURRENT_USER", "Environment"),
              ("HKEY_LOCAL_MACHINE", r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"))


def path_du_registre():
    """Les dossiers du PATH que Windows garde pour le compte et la machine ; [] ailleurs ou illisible."""
    if not WINDOWS:
        return []
    import winreg
    dossiers = []
    for ruche, cle in _CLES_PATH:
        try:
            with winreg.OpenKey(getattr(winreg, ruche), cle) as ouverte:
                valeur, _ = winreg.QueryValueEx(ouverte, "Path")
        except OSError:
            continue
        dossiers += [os.path.expandvars(d.strip().strip('"')) for d in str(valeur).split(";") if d.strip()]
    return dossiers


def completer_path(environ=None, lus=None):
    """Ajoute au PATH de cette session les dossiers du registre qui y manquent ; renvoie ceux ajoutés. Les chemins se
    comparent comme Windows les lit (sans casse, barre finale ignorée), séparés par des points-virgules."""
    import ntpath
    environ = os.environ if environ is None else environ
    lus = path_du_registre() if lus is None else lus
    if not lus:
        return []
    actuel = environ.get("PATH", "")
    vus = {ntpath.normcase(ntpath.normpath(d)) for d in actuel.split(";") if d}
    ajoutes = []
    for dossier in lus:
        norme = ntpath.normcase(ntpath.normpath(dossier))
        if norme not in vus:
            vus.add(norme)
            ajoutes.append(dossier)
    if ajoutes:
        environ["PATH"] = ";".join([d for d in [actuel.rstrip(";"), *ajoutes] if d])
    return ajoutes


def conseil_whisper():
    """Comment installer whisper.cpp ici : l'installateur du kit partout, Homebrew en plus sur un Mac."""
    if WINDOWS:
        return "relance l'installateur du kit, installer.cmd dans le dossier youtube-ingenieur"
    if sys.platform == "darwin":
        return "relance l'installateur du kit, ou `brew install whisper-cpp`"
    return "relance l'installateur du kit"


def police_des_textes(reglee):
    """La police des textes que ffmpeg incruste : celle réglée si le fichier existe ; sinon, sous Windows, une police du
    système (ffmpeg n'y trouve pas de police par défaut et s'arrête) ; ailleurs None, et ffmpeg prend celle du système."""
    if reglee:
        police = Path(os.path.expanduser(str(reglee)))
        if police.is_file():
            return police
    if WINDOWS:
        polices = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        for nom in ("segoeui.ttf", "arial.ttf", "calibri.ttf"):
            if (polices / nom).is_file():
                return polices / nom
    return None


def python_de(venv):
    """Le Python d'un environnement virtuel : bin/python, ou Scripts\\python.exe sous Windows."""
    venv = Path(venv)
    return venv / "Scripts" / "python.exe" if WINDOWS else venv / "bin" / "python"


@lru_cache(maxsize=1)
def est_wsl():
    """Vrai sous Ubuntu (ou une autre distribution) dans WSL."""
    if os.environ.get("WSL_DISTRO_NAME"):
        return True
    try:
        return "microsoft" in Path("/proc/version").read_text(encoding="utf-8", errors="ignore").lower()
    except OSError:
        return False


def chemin_windows(chemin):
    """Le chemin Windows d'un fichier vu depuis WSL : /mnt/c/A/b.mp4 → C:/A/b.mp4, ~/x → //wsl.localhost/Ubuntu/…/x.

    Barres obliques, comme les écrivent les outils de montage dans leurs XML. Renvoie None hors de WSL, ou si le
    chemin ne se traduit pas."""
    if not est_wsl():
        return None
    posix = str(PurePosixPath(str(chemin)))
    m = re.fullmatch(r"/mnt/([a-zA-Z])(/.*)?", posix)
    if m:
        return f"{m.group(1).upper()}:{m.group(2) or '/'}"
    distribution = os.environ.get("WSL_DISTRO_NAME")
    if distribution:
        return f"//wsl.localhost/{distribution}{posix}"
    if shutil.which("wslpath"):
        try:
            r = subprocess.run(["wslpath", "-w", posix], capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.SubprocessError):
            return None
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip().replace("\\", "/")
    return None


def ouvrir_navigateur(url):
    """Ouvre `url` dans le navigateur du créateur : celui de Windows sous WSL, sinon le navigateur par défaut."""
    if est_wsl():
        powershell = shutil.which("powershell.exe") or "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"
        try:
            # Start-Process garde le fragment #jeton=… de l'adresse, que l'Explorateur perd
            subprocess.Popen([powershell, "-NoProfile", "-NonInteractive", "-Command",
                              "Start-Process '" + url.replace("'", "''") + "'"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except OSError:
            pass
    import webbrowser
    return webbrowser.open(url)
