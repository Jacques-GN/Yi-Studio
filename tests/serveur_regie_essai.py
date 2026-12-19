"""Petit projet réel pour les tests navigateur de la régie. À lancer depuis la racine, puis Entrée pour arrêter."""
import json
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fabrique import mots_json_de_test, scenes_json_minimal
from yi import regie
from yi.projet import Projet


def main():
    if shutil.which("ffmpeg") is None:
        raise SystemExit("ffmpeg est requis")
    temp = TemporaryDirectory(prefix="yi-regie-navigateur-")
    racine = Path(temp.name)
    projet = Projet.creer(racine, "Revue navigateur", "ma-chaine")
    _, relatif = projet.nouvelle_version("monter")
    passage = racine / relatif
    doc = scenes_json_minimal(4.0, derush="etapes/derush/v1", sortie=passage / "scenes.json")
    doc["largeur"], doc["hauteur"] = 360, 640
    doc["scenes"][0]["texte"] = "Bonjour à tous les experts"
    doc["elements"] = [
        {"id": "st1", "type": "texte", "scene": "s01", "debut": 0.5, "fin": 3.5, "mots": "exacts",
         "sous_titre": True},
        {"id": "e2", "type": "motion", "scene": "s01", "debut": 1.0, "fin": 2.0, "module": "test"},
    ]
    (passage / "scenes.json").write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x334455:s=360x640:r=30:d=4",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=2,apad=pad_dur=2",
                    "-t", "4", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                    str(passage / "apercu.mp4")], check=True)
    (passage / "porte.json").write_text('{"ok": true}', encoding="utf-8")
    (passage / "rapport.json").write_text('{"duree_voix_s": 4.0, "ouverture_s": 0.0}', encoding="utf-8")
    derush = racine / "etapes" / "derush" / "v1"
    derush.mkdir(parents=True)
    mots_json_de_test([(0.0, 4.0, " ".join(f"mot{i}" for i in range(160)))], derush / "mots.json")
    regie.carte_revue(projet)
    serveur = regie.creer_serveur(projet)
    serveur.notifier = lambda projet, carte_id, reponse: {"envoye": True, "session": "test"}
    thread = threading.Thread(target=serveur.serve_forever, daemon=True)
    thread.start()
    print(regie.adresse(serveur), flush=True)
    try:
        sys.stdin.readline()
    finally:
        serveur.shutdown()
        serveur.server_close()
        thread.join(timeout=5)
        temp.cleanup()


if __name__ == "__main__":
    main()
