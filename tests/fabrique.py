"""Fabrique de médias de synthèse pour les tests (stdlib + ffmpeg).

Crée des vidéos de test avec :
- couleurs unies à coupes connues
- silences calibrés
- audio tonal à fréquence connue
- transcription `mots.json` fabriquée à la main
"""
import json
import subprocess
import tempfile
from pathlib import Path
from typing import List, Tuple


def creer_video_test(
    segments: List[Tuple[str, float]],  # [(couleur_hex, duree_s), ...]
    sortie: Path,
    fps: int = 30,
    largeur: int = 1920,
    hauteur: int = 1080,
    audio_hz: int = 440,  # La4
) -> None:
    """
    Crée une vidéo MP4 avec des segments de couleur et un ton audio continu.
    `segments` : liste de (couleur "#RRGGBB", durée_en_secondes).
    """
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parties = []
        for i, (couleur, duree) in enumerate(segments):
            f = tmp / f"part_{i:03d}.mp4"
            # vidéo : couleur unie
            # audio : ton sinusoïdal
            r = int(couleur[1:3], 16)
            g = int(couleur[3:5], 16)
            b = int(couleur[5:7], 16)
            subprocess.run([
                "ffmpeg", "-v", "error", "-y",
                "-f", "lavfi", "-i", f"color=c={couleur}:s={largeur}x{hauteur}:d={duree}:r={fps}",
                "-f", "lavfi", "-i", f"sine=frequency={audio_hz}:duration={duree}:sample_rate=48000",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(f)
            ], check=True)
            parties.append(f)

        # concat
        liste = tmp / "liste.txt"
        liste.write_text("\n".join(f"file '{p}'" for p in parties), encoding="utf-8")
        subprocess.run([
            "ffmpeg", "-v", "error", "-y",
            "-f", "concat", "-safe", "0", "-i", str(liste),
            "-c", "copy", str(sortie)
        ], check=True)


def creer_video_avec_silences(
    segments: List[Tuple[str, float, bool]],  # [(couleur, duree, avec_audio), ...]
    sortie: Path,
    fps: int = 30,
    largeur: int = 1920,
    hauteur: int = 1080,
) -> None:
    """Comme `creer_video_test` mais certains segments sont muets (`avec_audio=False`)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parties = []
        for i, (couleur, duree, audio) in enumerate(segments):
            f = tmp / f"part_{i:03d}.mp4"
            if audio:
                subprocess.run([
                    "ffmpeg", "-v", "error", "-y",
                    "-f", "lavfi", "-i", f"color=c={couleur}:s={largeur}x{hauteur}:d={duree}:r={fps}",
                    "-f", "lavfi", "-i", f"sine=frequency=440:duration={duree}:sample_rate=48000",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(f)
                ], check=True)
            else:
                subprocess.run([
                    "ffmpeg", "-v", "error", "-y",
                    "-f", "lavfi", "-i", f"color=c={couleur}:s={largeur}x{hauteur}:d={duree}:r={fps}",
                    "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-t", str(duree), str(f)
                ], check=True)
            parties.append(f)

        liste = tmp / "liste.txt"
        liste.write_text("\n".join(f"file '{p}'" for p in parties), encoding="utf-8")
        subprocess.run([
            "ffmpeg", "-v", "error", "-y",
            "-f", "concat", "-safe", "0", "-i", str(liste),
            "-c", "copy", str(sortie)
        ], check=True)


def extraire_audio(video: Path, sortie_wav: Path) -> None:
    """Extrait la piste audio en WAV mono 48 kHz (pour transcription)."""
    subprocess.run([
        "ffmpeg", "-v", "error", "-y",
        "-i", str(video),
        "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(sortie_wav)
    ], check=True)


def mots_json_de_test(
    segments: List[Tuple[float, float, str]],  # [(debut_s, fin_s, "texte"), ...]
    sortie: Path,
    langue: str = "fr",
) -> None:
    """
    Crée un `mots.json` artificiel pour tester le dérush/montage sans vraie transcription.
    `segments` : liste de (début, fin, texte) où le texte est une phrase complète.
    """
    words = []
    temps = 0.0
    for debut, fin, texte in segments:
        # découpe naïve en mots (pour le test)
        for mot in texte.split():
            duree_mot = (fin - debut) / max(len(texte.split()), 1)
            words.append({
                "text": mot,
                "start": round(debut + temps, 3),
                "end": round(debut + temps + duree_mot, 3),
                "type": "word",
                "speaker_id": 0
            })
            temps += duree_mot
        # espace
        words.append({
            "text": " ",
            "start": round(fin, 3),
            "end": round(fin + 0.1, 3),
            "type": "spacing",
            "speaker_id": 0
        })

    data = {
        "duration_seconds": round(max(s[1] for s in segments), 3),
        "language_code": langue,
        "text": " ".join(s[2] for s in segments),
        "service": "test",
        "empreinte": "test-empreinte",
        "words": words
    }
    sortie.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def scenes_json_minimal(
    duree_totale: float,
    format_id: str = "face-camera-demos",
    derush: str = "etapes/derush/v1",
    sortie: Path = None,
) -> dict:
    """Un `scenes.json` minimal valide couvrant toute la durée."""
    doc = {
        "contrat_scenes": 1,
        "format": format_id,
        "derush": derush,
        "ips": 30,
        "largeur": 1920,
        "hauteur": 1080,
        "scenes": [
            {
                "id": "s01",
                "debut": 0,
                "fin": duree_totale,
                "fonction": "autre",
                "intention": "Test complet",
                "camera": "visible",
                "passages": []
            }
        ],
        "elements": [],
        "son": []
    }
    if sortie:
        sortie.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    return doc


if __name__ == "__main__":
    import sys
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("test_video.mp4")
    # Vidéo 10 s : 3s rouge (audio), 2s bleu (silence), 3s vert (audio), 2s jaune (silence)
    creer_video_avec_silences([
        ("#FF0000", 3.0, True),
        ("#0000FF", 2.0, False),
        ("#00FF00", 3.0, True),
        ("#FFFF00", 2.0, False),
    ], out)
    print(f"Créé : {out}")