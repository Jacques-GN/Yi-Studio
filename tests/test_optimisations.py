"""Tests des corrections de robustesse et des petits gains de performance."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import yi_agent
from yi.media import executer as executer_media, sonder
from yi.transcription import modele_whisper, whisper_cli
from yi.rendu import motion_dom


class TestAgent(unittest.TestCase):
    def test_preambule_se_formate(self):
        texte = yi_agent.PREAMBULE.format(racine="PACK", travail="TRAVAIL")
        self.assertIn("${CLAUDE_PLUGIN_ROOT}", texte)
        self.assertIn("PACK", texte)
        self.assertIn("TRAVAIL", texte)

    def test_run_ne_contourne_pas_les_outils_node(self):
        self.assertNotIn("short", yi_agent.COMMANDES_OK)
        self.assertNotIn("page", yi_agent.COMMANDES_OK)
        with tempfile.TemporaryDirectory() as d:
            ctx = yi_agent.Contexte(d)
            resultat = yi_agent.executer(ctx, "run", {"argv": ["short", "init", "x"]}, {"run"}, 0)
        self.assertIn("commande refusée", resultat)

    def test_read_file_ne_lit_que_la_plage_demandee(self):
        with tempfile.TemporaryDirectory() as d:
            ctx = yi_agent.Contexte(d)
            Path(d, "journal.txt").write_text("".join(f"ligne {i}\n" for i in range(1, 10001)), encoding="utf-8")
            resultat = yi_agent.executer(ctx, "read_file", {"path": "journal.txt", "debut": 9998, "fin": 10000},
                                         {"read_file"}, 0)
        self.assertEqual(resultat, "9998\tligne 9998\n9999\tligne 9999\n10000\tligne 10000")

    def test_short_resout_le_projet_dans_le_travail(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as pack:
            ctx = yi_agent.Contexte(d)
            moteur = Path(pack, "references", "kit-short-viral", "skills", "shorts", "engine", "short.mjs")
            moteur.parent.mkdir(parents=True)
            moteur.write_text("// test", encoding="utf-8")
            fini = subprocess.CompletedProcess([], 0, "ok\n", "")
            with patch.object(yi_agent, "RACINE", Path(pack)), patch("yi_agent.subprocess.run", return_value=fini) as run:
                resultat = yi_agent.executer(ctx, "short", {"argv": ["init", "mon short"]}, {"short"}, 0)
            self.assertIn("code 0", resultat)
            argv = run.call_args.args[0]
            self.assertEqual(argv[2:4], ["init", str(Path(d, "mon short").resolve())])
            self.assertEqual(run.call_args.kwargs["cwd"], ctx.travail)
            self.assertEqual(run.call_args.kwargs["env"]["SHORT_EDITING_HOME"], str(ctx.travail))
            self.assertIs(run.call_args.kwargs["stdin"], subprocess.DEVNULL)


class TestTranscription(unittest.TestCase):
    def test_whisper_trouve_le_runtime_de_reference(self):
        with tempfile.TemporaryDirectory() as d:
            binaire = Path(d, "references", "kit-short-viral", "skills", "shorts", ".runtime", "whisper", "Release",
                         "whisper-cli.exe")
            binaire.parent.mkdir(parents=True)
            binaire.write_bytes(b"test")
            with patch("yi.transcription.PACK", Path(d)), patch("yi.transcription.shutil.which", return_value=None), \
                    patch.dict(os.environ, {"WHISPER_CLI": ""}):
                self.assertEqual(whisper_cli(), str(binaire))

    def test_whisper_prefere_le_runtime_et_le_modele_locaux(self):
        with tempfile.TemporaryDirectory() as d:
            binaire = Path(d, "references", "whisper", "Release", "whisper-cli.exe")
            binaire.parent.mkdir(parents=True)
            binaire.write_bytes(b"test")
            modele = Path(d, "references", "whisper", "models", "ggml-small.bin")
            modele.parent.mkdir(parents=True)
            modele.write_bytes(b"test")
            with patch("yi.transcription.PACK", Path(d)), patch("yi.transcription.shutil.which", return_value=None), \
                    patch.dict(os.environ, {"WHISPER_CLI": "", "WHISPER_MODEL": ""}):
                self.assertEqual(whisper_cli(), str(binaire))
                self.assertEqual(modele_whisper(), modele)


class TestMotion(unittest.TestCase):
    def test_disponible_ne_relance_pas_chromium(self):
        reglages = {"montage": {"runtime_rendu": "~/.local/share/yi-runtime-test"}}
        motion_dom._DISPONIBILITES.clear()
        with patch("yi.rendu.motion_dom.verifier", return_value={"chromium": "test"}) as verifier:
            self.assertTrue(motion_dom.disponible(reglages))
            self.assertTrue(motion_dom.disponible(reglages))
        self.assertEqual(verifier.call_count, 1)


class TestMedia(unittest.TestCase):
    def test_ffmpeg_sortie_utf8_et_entree_fermee(self):
        reglages = {"machine": {"nice": 0, "fils_ffmpeg": 2}}
        fini = subprocess.CompletedProcess([], 0, "{}", "")
        with patch("yi.media.shutil.which", return_value="ffprobe"), \
                patch("yi.media.subprocess.run", return_value=fini) as run:
            executer_media(["ffprobe", "fichier.mp4"], reglages)
        options = run.call_args.kwargs
        self.assertEqual(options["encoding"], "utf-8")
        self.assertEqual(options["errors"], "replace")
        self.assertIs(options["stdin"], subprocess.DEVNULL)

    def test_sonder_reutilise_une_source_inchangee(self):
        reponse = json.dumps({"format": {"duration": "2.0"}, "streams": [
            {"codec_type": "video", "width": 1920, "height": 1080, "avg_frame_rate": "30/1", "duration": "2.0"}
        ]})
        reglages = {"machine": {"nice": 0, "fils_ffmpeg": 2}}
        with tempfile.TemporaryDirectory() as d:
            media = Path(d, "source.mp4")
            media.write_bytes(b"une version")
            with patch("yi.media.executer", return_value=subprocess.CompletedProcess([], 0, reponse, "")) as probe:
                premier = sonder(media, reglages)
                second = sonder(media, reglages)
                self.assertIs(premier, second)
                self.assertEqual(probe.call_count, 1)
                media.write_bytes(b"une autre version")
                sonder(media, reglages)
                self.assertEqual(probe.call_count, 2)


if __name__ == "__main__":
    unittest.main()
