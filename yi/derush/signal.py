"""Le son du dérush en mémoire : décodage et écriture, par le seul `yi.media.executer`."""
import os
import tempfile
from pathlib import Path

import numpy as np

from ..media import executer
from .acoustique import SR


def lire(source, reglages=None):
    """La première piste son d'un fichier, en mono 48 kHz, float32."""
    fd, brut = tempfile.mkstemp(suffix=".f32")
    os.close(fd)
    try:
        executer(["ffmpeg", "-y", "-i", str(source), "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", brut],
                 reglages)
        return np.fromfile(brut, dtype=np.float32)
    finally:
        os.unlink(brut)


def ecrire(y, chemin, reglages=None):
    """Écrit la voix en WAV mono 48 kHz, PCM 24 bits."""
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fd, brut = tempfile.mkstemp(suffix=".f32")
    os.close(fd)
    try:
        np.clip(np.asarray(y, np.float32), -1, 1).tofile(brut)
        executer(["ffmpeg", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", brut, "-c:a", "pcm_s24le", str(chemin)],
                 reglages)
    finally:
        os.unlink(brut)
    return chemin
