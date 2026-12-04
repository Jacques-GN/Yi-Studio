"""La forme d'onde de la régie, calculée sur le vrai mix audio avec ffmpeg, sans dépendance Python."""
import array
import math
import shutil
import subprocess


class ErreurOnde(RuntimeError):
    pass


def niveaux(fichier, ouverture_s=0.0, seaux=1200):
    """Renvoie `{duree_s, niveaux}` : les niveaux RMS du mix, normalisés de 0 à 1 sur `seaux` tranches.

    L'ouverture éventuelle de l'aperçu est retirée pour rester sur l'horloge de la voix, comme la timeline.
    Le calcul ne garde que du PCM mono 8 kHz en mémoire, jamais la vidéo décodée.
    """
    executable = shutil.which("ffmpeg")
    if executable is None:
        raise ErreurOnde("ffmpeg est introuvable : la forme d'onde ne peut pas être calculée")
    commande = [executable, "-nostdin", "-hide_banner", "-loglevel", "error"]
    if ouverture_s > 0:
        commande += ["-ss", f"{ouverture_s:.3f}"]
    commande += ["-i", str(fichier), "-map", "0:a:0", "-ac", "1", "-ar", "8000", "-f", "s16le", "pipe:1"]
    try:
        resultat = subprocess.run(commande, stdin=subprocess.DEVNULL, capture_output=True, check=False)
    except OSError as erreur:
        raise ErreurOnde(f"ffmpeg ne démarre pas : {erreur}") from erreur
    if resultat.returncode != 0:
        detail = resultat.stderr.decode("utf-8", errors="replace").strip().splitlines()
        raise ErreurOnde(f"aucun mix audio lisible : {detail[-1] if detail else 'erreur ffmpeg'}")
    echantillons = array.array("h")
    echantillons.frombytes(resultat.stdout[:len(resultat.stdout) - (len(resultat.stdout) % 2)])
    if not echantillons:
        return {"duree_s": 0.0, "niveaux": []}

    largeur = max(1, math.ceil(len(echantillons) / seaux))
    rms = []
    for debut in range(0, len(echantillons), largeur):
        bloc = echantillons[debut:debut + largeur]
        rms.append(math.sqrt(sum(x * x for x in bloc) / len(bloc)) / 32768)
    maximum = max(rms, default=0.0)
    niveaux_normalises = [round(v / maximum, 4) if maximum > 0 else 0.0 for v in rms]
    return {"duree_s": round(len(echantillons) / 8000, 3), "niveaux": niveaux_normalises}
