"""La forme d'onde de la régie est mesurée sur le son, pas simulée."""
import math
import shutil
import struct
import unittest
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

from yi.onde import ErreurOnde, niveaux


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg est nécessaire pour mesurer l'onde")
class OndeTest(unittest.TestCase):
    def test_sinus_et_silence(self):
        with TemporaryDirectory() as tmp:
            fichier = Path(tmp) / "signal.wav"
            with wave.open(str(fichier), "wb") as sortie:
                sortie.setnchannels(1)
                sortie.setsampwidth(2)
                sortie.setframerate(8000)
                echantillons = [int(15000 * math.sin(2 * math.pi * 440 * i / 8000)) for i in range(8000)]
                echantillons += [0] * 8000
                sortie.writeframes(b"".join(struct.pack("<h", x) for x in echantillons))
            resultat = niveaux(fichier, seaux=20)
        self.assertEqual(resultat["duree_s"], 2.0)
        self.assertEqual(len(resultat["niveaux"]), 20)
        self.assertGreater(sum(resultat["niveaux"][:10]) / 10, 0.95)
        self.assertEqual(resultat["niveaux"][10:], [0.0] * 10)

    def test_ouverture_retiree(self):
        with TemporaryDirectory() as tmp:
            fichier = Path(tmp) / "signal.wav"
            with wave.open(str(fichier), "wb") as sortie:
                sortie.setnchannels(1)
                sortie.setsampwidth(2)
                sortie.setframerate(8000)
                sortie.writeframes(b"\0\0" * 8000 + b"".join(
                    struct.pack("<h", int(12000 * math.sin(2 * math.pi * 220 * i / 8000))) for i in range(8000)))
            resultat = niveaux(fichier, ouverture_s=1.0, seaux=10)
        self.assertEqual(resultat["duree_s"], 1.0)
        self.assertTrue(all(v > 0.95 for v in resultat["niveaux"]))

    def test_fichier_inexistant(self):
        with self.assertRaises(ErreurOnde):
            niveaux("fichier-qui-nexiste-pas.wav")
