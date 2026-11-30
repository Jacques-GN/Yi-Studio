"""Le média : sonder, mesurer la sonie, normaliser, extraire la voix, accélérer.

Une seule implémentation pour tout le kit (le montage, les Shorts, la pub). Tout appel à ffmpeg passe par `executer`,
qui baisse la priorité du processus et limite ses fils selon les réglages, pour que la machine reste utilisable.
"""
import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from .reglages import charger
from .systeme import VerrouPris, deverrouiller, options_priorite_basse, priorite_basse, verrouiller


class ErreurMedia(RuntimeError):
    pass


def _reglages(reglages):
    return reglages if reglages is not None else charger()


@contextlib.contextmanager
def verrou_lourd(reglages=None):
    """Un seul traitement lourd à la fois sur la machine, entre toutes les vidéos et toutes les sessions.

    Même verrou que `/usr/bin/lockf -k <fichier> <commande>`. Un appelant qui le tient déjà le dit par
    YI_VERROU_LOURD_TENU=1, sinon le processus attendrait son propre parent. YI_VERROU_LOURD change le fichier (tests)."""
    if os.environ.get("YI_VERROU_LOURD_TENU") == "1":
        yield
        return
    r = _reglages(reglages)
    chemin = Path(os.environ.get("YI_VERROU_LOURD") or r["machine"]["verrou_lourd"]).expanduser()
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "a+", encoding="utf-8") as f:
        try:
            verrouiller(f, attendre=False)
        except VerrouPris:
            print(f"yi : un autre traitement lourd tourne, j'attends mon tour ({chemin})", file=sys.stderr, flush=True)
            verrouiller(f)
        try:
            yield
        finally:
            deverrouiller(f)


def executer(commande, reglages=None):
    """Lance ffmpeg ou ffprobe en priorité basse. Renvoie le processus terminé ; lève ErreurMedia en cas d'échec."""
    r = _reglages(reglages)
    outil = shutil.which(commande[0])
    if outil is None:
        raise ErreurMedia(f"{commande[0]} est introuvable : installe ffmpeg")
    argv = [outil, *commande[1:]]
    if commande[0] == "ffmpeg":
        argv[1:1] = ["-nostdin", "-hide_banner", "-threads", str(r["machine"]["fils_ffmpeg"])]
    resultat = subprocess.run(priorite_basse(argv, r["machine"]["nice"]), stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              **options_priorite_basse())
    if resultat.returncode != 0:
        derniere = (resultat.stderr.strip().splitlines() or ["?"])[-1]
        raise ErreurMedia(f"{commande[0]} a échoué : {derniere}")
    return resultat


_OPTION_FILTRE = []


def option_filtre():
    """`-/filter_complex` (ffmpeg 7 et plus) ou `-filter_complex_script` (avant, retiré de ffmpeg 9)."""
    if not _OPTION_FILTRE:
        version = executer(["ffmpeg", "-version"]).stdout.split()[2]
        majeure = re.match(r"n?(\d+)", version)
        _OPTION_FILTRE.append("-/filter_complex" if not majeure or int(majeure.group(1)) >= 7
                              else "-filter_complex_script")
    return _OPTION_FILTRE[0]


def champ_ffprobe(sortie):
    """Le premier champ d'une sortie `-of csv=p=0` : ffprobe 9 ajoute une virgule finale sur un flux à données annexes."""
    ligne = (sortie or "").strip().splitlines()[:1]
    return next((x.strip() for x in ligne[0].split(",") if x.strip()), "") if ligne else ""


_SONDES = {}
_SONDES_MAX = 256


def sonder(fichier, reglages=None):
    """Durée et flux d'un fichier : {duree_s, video: {...} | None, audio: {...} | None}.

    Un montage sonde plusieurs fois les mêmes sources (géométrie, timeline, contrôles). Le résultat
    est réutilisé seulement si taille et date de modification n'ont pas changé : un fichier réencodé
    au même chemin est donc toujours relu."""
    fichier = Path(fichier)
    if not fichier.is_file():
        raise FileNotFoundError(fichier)
    stat = fichier.stat()
    cle = (str(fichier.resolve()), stat.st_mtime_ns, stat.st_size)
    if cle in _SONDES:
        return _SONDES[cle]
    sortie = executer(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(fichier)],
                      reglages).stdout
    donnees = json.loads(sortie)
    infos = {"duree_s": float(donnees.get("format", {}).get("duration") or 0.0), "video": None, "audio": None}
    for flux in donnees.get("streams", []):
        duree = float(flux["duration"]) if flux.get("duration") not in (None, "N/A") else None
        if flux.get("codec_type") == "video" and infos["video"] is None and flux.get("disposition", {}).get("attached_pic") != 1:
            num, _, den = (flux.get("avg_frame_rate") or "0/1").partition("/")
            ips = float(num) / float(den) if float(den or 0) else 0.0
            infos["video"] = {"largeur": flux.get("width"), "hauteur": flux.get("height"), "ips": round(ips, 3),
                              "codec": flux.get("codec_name"), "duree_s": duree}
        elif flux.get("codec_type") == "audio" and infos["audio"] is None:
            infos["audio"] = {"frequence_hz": int(flux.get("sample_rate") or 0), "canaux": flux.get("channels"),
                              "codec": flux.get("codec_name"), "duree_s": duree}
    if len(_SONDES) >= _SONDES_MAX:
        _SONDES.pop(next(iter(_SONDES)))
    _SONDES[cle] = infos
    return infos


_RESUME = {"lufs": r"I:\s*(-?[\d.]+|-inf) LUFS", "lra": r"LRA:\s*(-?[\d.]+) LU", "crete_vraie_dbtp": r"Peak:\s*(-?[\d.]+|-inf) dBFS"}


def mesurer_sonie(fichier, reglages=None):
    """Sonie intégrée (LUFS), étendue (LU) et crête vraie (dBTP), mesurées par ebur128."""
    stderr = executer(["ffmpeg", "-i", str(fichier), "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
                      reglages).stderr
    resume = stderr[stderr.rfind("Summary"):]
    mesure = {}
    for cle, motif in _RESUME.items():
        m = re.search(motif, resume)
        if m is None:
            raise ErreurMedia(f"sonie illisible pour {fichier}")
        mesure[cle] = float("-inf") if m.group(1) == "-inf" else float(m.group(1))
    return mesure


def normaliser(source, sortie, reglages=None):
    """Normalise la sonie en deux passes (loudnorm linéaire), à la cible et sous la crête des réglages.

    Le réencodage (AAC surtout) peut remonter la crête vraie après loudnorm : si la mesure du fichier écrit
    dépasse la crête des réglages, on recommence avec une marge agrandie du dépassement (trois essais au plus).
    La vidéo est copiée sans réencodage. Renvoie la mesure du fichier écrit."""
    r = _reglages(reglages)
    cible, crete = r["son"]["sonie_lufs"], r["son"]["crete_vraie_dbtp"]
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    video = sonder(source, r)["video"] is not None
    marge, mesure = 0.3, None
    for _ in range(3):
        filtre = f"loudnorm=I={cible}:TP={crete - marge:.2f}:LRA=20"
        stderr = executer(["ffmpeg", "-i", str(source), "-map", "0:a:0", "-af", f"{filtre}:print_format=json",
                           "-f", "null", "-"], r).stderr
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr)
        if m is None:
            raise ErreurMedia(f"première passe de normalisation illisible pour {source}")
        p = json.loads(m.group(0))
        second = (f"{filtre}:measured_I={p['input_i']}:measured_TP={p['input_tp']}:measured_LRA={p['input_lra']}"
                  f":measured_thresh={p['input_thresh']}:offset={p['target_offset']}:linear=true")
        commande = ["ffmpeg", "-y", "-i", str(source), "-af", second, "-ar", str(r["son"]["frequence_hz"])]
        commande += ["-c:v", "copy"] if video else ["-vn"]
        executer(commande + [str(sortie)], r)
        mesure = mesurer_sonie(sortie, r)
        depassement = mesure["crete_vraie_dbtp"] - crete
        if depassement <= 0:
            break
        marge += depassement + 0.2
    return mesure


def extraire_voix(source, sortie, reglages=None):
    """La piste son en FLAC mono, à la fréquence des réglages : l'entrée de la transcription et du dérush."""
    r = _reglages(reglages)
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    executer(["ffmpeg", "-y", "-i", str(source), "-map", "0:a:0", "-ac", "1", "-ar", str(r["son"]["frequence_hz"]),
              "-c:a", "flac", str(sortie)], r)
    return Path(sortie)


_RUBBERBAND = None


def _rubberband_disponible(reglages):
    global _RUBBERBAND
    if _RUBBERBAND is None:
        filtres = executer(["ffmpeg", "-filters"], reglages).stdout
        _RUBBERBAND = re.search(r"\srubberband\s", filtres) is not None
    return _RUBBERBAND


def accelerer(source, sortie, facteur, reglages=None):
    """Accélère voix et image ensemble, hauteur de voix conservée (rubberband si ffmpeg l'a, atempo sinon).

    Renvoie {facteur, methode, duree_source_s, duree_sortie_s, rapport_mesure}."""
    r = _reglages(reglages)
    if not 1.0 <= facteur <= 2.0:
        raise ValueError("le facteur d'accélération doit être entre 1 et 2")
    infos = sonder(source, r)
    methode = "rubberband" if _rubberband_disponible(r) else "atempo"
    audio = f"rubberband=tempo={facteur}:pitchq=quality" if methode == "rubberband" else f"atempo={facteur}"
    commande = ["ffmpeg", "-y", "-i", str(source)]
    if infos["video"] is not None:
        # Le rubberband de certains ffmpeg (celui d'Ubuntu 24.04) perd la fin du son, 0,1 s sur 6 s : on complète par du
        # silence jusqu'à la durée accélérée, sans rien changer quand le son a déjà sa longueur.
        if infos["duree_s"]:
            audio += f",apad=whole_dur={infos['duree_s'] / facteur:.3f}"
        commande += ["-filter_complex", f"[0:v]setpts=PTS/{facteur}[v];[0:a]{audio}[a]", "-map", "[v]", "-map", "[a]",
                     "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p"]
    else:
        commande += ["-af", audio, "-vn"]
    commande += ["-ar", str(r["son"]["frequence_hz"])]
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    executer(commande + [str(sortie)], r)
    duree_sortie = sonder(sortie, r)["duree_s"]
    return {"facteur": facteur, "methode": methode, "duree_source_s": infos["duree_s"], "duree_sortie_s": duree_sortie,
            "rapport_mesure": round(infos["duree_s"] / duree_sortie, 4) if duree_sortie else None}

