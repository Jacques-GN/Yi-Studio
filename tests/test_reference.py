"""Tests des références de style : lecture d'un breakdown rea-video, fiche, bibliothèque, outil requis."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from yi import reference
from yi.reference import ReferenceIndisponible


def _breakdown():
    return {
        "source": {"filename": "ref.mp4", "sha256_head": "abc123", "duration": 12.0,
                   "width": 720, "height": 1280, "fps": 30, "aspect_ratio": "9:16"},
        "summary": {
            "duration": 12.0,
            "verdict": "code render",
            "production_mix": [{"label": "code_render", "seconds": 9.0, "ratio": 0.75},
                               {"label": "screen_capture", "seconds": 3.0, "ratio": 0.25}],
            "transitions": {"start": 1, "cut": 2, "wipe": 1},
        },
        "shots": [
            {"start": 0.0, "end": 2.0, "transition_in": "start"},
            {"start": 2.0, "end": 6.0, "transition_in": "cut"},
            {"start": 6.0, "end": 12.0, "transition_in": "wipe"},
        ],
        "packaging": {
            "text_cues": [
                {"kind": "subtitle", "text": "deux mots", "anim_in": {"kind_zh": "hard in"},
                 "style": {"fill_name": "white"}},
                {"kind": "subtitle", "text": "trois mots ici", "anim_in": {"kind_zh": "hard in"},
                 "style": {"fill_name": "yellow"}},
                {"kind": "subtitle", "text": "seul", "anim_in": {"kind_zh": "type-on"},
                 "style": {"fill_name": "white"}},
                {"kind": "label", "text": "Librosa", "anim_in": {"kind_zh": "fade in"}},
            ],
            "sfx_anchored": [],
        },
        "audio": {
            "tempo_bpm": 120.0,
            "cuts_on_beat_ratio": 0.5,
            "sfx": {"events": [
                {"type": "whoosh", "on": {"type": "subtitle_in"}},
                {"type": "click", "on": {"type": "cut"}},
                {"type": "pop", "on": {"type": "label_in"}},
                {"type": "whoosh", "on": {"type": "other"}},
            ]},
        },
    }


class TestFiche(unittest.TestCase):
    def test_slug_et_id(self):
        self.assertEqual(reference.slug("Download 2 — Remotion !"), "download-2-remotion")
        self.assertEqual(reference.id_depuis_fichier("@r07qxo  - R⤓Download 2.MP4"), "download-2")
        self.assertEqual(reference.id_depuis_fichier("Download 5.MP4"), "download-5")

    def test_fiche_depuis_breakdown(self):
        fiche = reference.fiche_depuis_breakdown(_breakdown(), "ref-essai")
        self.assertEqual(fiche["version"], 1)
        self.assertEqual(fiche["id"], "ref-essai")
        self.assertEqual(fiche["source"]["duree_s"], 12.0)
        self.assertEqual(fiche["source"]["sha256"], "abc123")
        self.assertEqual(fiche["source"]["ratio"], "9:16")
        # plans et rythme
        self.assertEqual([p["n"] for p in fiche["plans"]], [1, 2, 3])
        self.assertEqual(fiche["plans"][2]["duree_s"], 6.0)
        self.assertEqual(fiche["rythme"]["plans"], 3)
        self.assertEqual(fiche["rythme"]["coupes_par_minute"], 10.0)
        self.assertEqual(fiche["rythme"]["duree_mediane_s"], 4.0)
        self.assertEqual(fiche["rythme"]["plus_long_s"], 6.0)
        # transitions sans « start »
        self.assertNotIn("start", fiche["transitions"])
        self.assertEqual(fiche["transitions"], {"cut": 2, "wipe": 1})
        # textes : seules les sous-titres, médiane sur 2 mots et plus
        t = fiche["textes"]
        self.assertEqual(t["lignes_sous_titre"], 3)
        self.assertEqual(t["mots_par_ligne_median"], 2.5)
        self.assertEqual(t["lignes_d_un_mot"], 1)
        self.assertEqual(t["entrees"], {"hard in": 2, "type-on": 1})
        self.assertEqual(t["couleurs"], {"white": 2, "yellow": 1})
        # son
        s = fiche["son"]
        self.assertEqual(s["bpm"], 120.0)
        self.assertEqual(s["effets"], 4)
        self.assertEqual(s["familles"], {"whoosh": 2, "click": 1, "pop": 1})
        self.assertEqual(s["effets_sur_texte"], 2)
        self.assertEqual(s["effets_sur_coupe"], 1)
        # production
        self.assertEqual(fiche["production"][0], {"type": "code_render", "secondes": 9.0, "part": 0.75})
        # règles tirées des faits
        texte_regles = " ".join(fiche["regles"])
        self.assertIn("3 lignes", texte_regles)
        self.assertIn("2.5 mots", texte_regles)
        self.assertIn("120 BPM", texte_regles)

    def test_fiche_sans_plans_ni_sous_titres(self):
        fiche = reference.fiche_depuis_breakdown({"source": {"duration": 5.0}}, "vide")
        self.assertEqual(fiche["plans"], [])
        self.assertEqual(fiche["textes"]["lignes_sous_titre"], 0)
        self.assertEqual(fiche["son"]["effets"], 0)
        self.assertIsNone(fiche["son"]["bpm"])
        self.assertIn("Source", reference._markdown(fiche))


class TestBibliotheque(unittest.TestCase):
    def test_ecrire_lire_lister(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(reference.lister(tmp), [])
            fiche = reference.fiche_depuis_breakdown(_breakdown(), "download-2")
            dossier = reference.ecrire_fiche(fiche, tmp)
            self.assertTrue((dossier / "fiche.json").is_file())
            self.assertTrue((dossier / "fiche.md").is_file())
            relu = reference.lire_fiche("download-2", tmp)
            self.assertEqual(relu["id"], "download-2")
            md = (dossier / "fiche.md").read_text(encoding="utf-8")
            self.assertIn("# download-2", md)
            self.assertIn("| 1 | 0 s | 2 s | 2 s | start |", md)
            self.assertEqual([f["id"] for f in reference.lister(tmp)], ["download-2"])
            self.assertTrue(reference.existe("download-2", tmp))
            self.assertFalse(reference.existe("inconnue", tmp))
            self.assertFalse(reference.existe("", tmp))
            with self.assertRaises(FileNotFoundError):
                reference.lire_fiche("inconnue", tmp)

    def test_lister_ignore_dossier_sans_fiche(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "brouillon").mkdir()
            (Path(tmp) / "casse" / "x").mkdir(parents=True)
            (Path(tmp) / "casse" / "fiche.json").write_text("{", encoding="utf-8")
            self.assertEqual(reference.lister(tmp), [])


class TestAnalyser(unittest.TestCase):
    def test_analyse_depuis_breakdown_existant(self):
        with tempfile.TemporaryDirectory() as tmp:
            analyse = Path(tmp) / "out" / "ref"
            analyse.mkdir(parents=True)
            (analyse / "breakdown.json").write_text(json.dumps(_breakdown()), encoding="utf-8")
            video = Path(tmp) / "Download 2.mp4"
            video.write_bytes(b"")
            sortie = Path(tmp) / "biblio"
            with mock.patch.object(reference, "verifier", side_effect=AssertionError("rea-video ne doit pas être lancé")):
                fiche = reference.analyser(video, sortie=sortie, dossier_analyse=analyse)
            self.assertEqual(fiche["id"], "download-2")
            self.assertTrue((sortie / "download-2" / "fiche.json").is_file())

    def test_analyse_dossier_sans_breakdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "v.mp4"
            video.write_bytes(b"")
            with self.assertRaises(ReferenceIndisponible):
                reference.analyser(video, sortie=Path(tmp) / "b", dossier_analyse=Path(tmp) / "vide")

    def test_video_introuvable(self):
        with self.assertRaises(FileNotFoundError):
            reference.analyser(Path("n'existe-pas.mp4"))

    def test_empreinte_differente_refusee_sans_forcer(self):
        with tempfile.TemporaryDirectory() as tmp:
            analyse = Path(tmp) / "out"
            analyse.mkdir()
            (analyse / "breakdown.json").write_text(json.dumps(_breakdown()), encoding="utf-8")
            video = Path(tmp) / "Download 2.mp4"
            video.write_bytes(b"")
            sortie = Path(tmp) / "biblio"
            reference.analyser(video, sortie=sortie, dossier_analyse=analyse)
            autre = _breakdown()
            autre["source"]["sha256_head"] = "different"
            (analyse / "breakdown.json").write_text(json.dumps(autre), encoding="utf-8")
            with self.assertRaises(ValueError):
                reference.analyser(video, sortie=sortie, dossier_analyse=analyse)
            # --forcer réécrit la fiche avec la nouvelle empreinte
            fiche = reference.analyser(video, sortie=sortie, dossier_analyse=analyse, forcer=True)
            self.assertEqual(fiche["source"]["sha256"], "different")

    def test_analyser_sans_rea_video_echoue(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "v.mp4"
            video.write_bytes(b"")
            with mock.patch.object(reference, "RUNTIME", Path(tmp) / "runtime"), \
                 mock.patch.object(reference, "executable", return_value=None):
                with self.assertRaises(ReferenceIndisponible) as ctx:
                    reference.analyser(video, sortie=Path(tmp) / "b")
            self.assertIn("docs/OUTILS.md", str(ctx.exception))

    def test_analyser_avec_commande_simulee(self):
        """Avec un faux rea-video : la commande est bien appelée et la fiche est lue."""
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "Download 3.mp4"
            video.write_bytes(b"")
            sortie = Path(tmp) / "biblio"
            analyse = sortie / "out"

            def faux_run(commande, **kwargs):
                self.assertEqual(commande[:2], ["rea-video", "decompose"])
                self.assertIn(str(video), commande)
                self.assertIn("--lang", commande)
                out = Path(commande[commande.index("-o") + 1])
                out.mkdir(parents=True, exist_ok=True)
                (out / "breakdown.json").write_text(json.dumps(_breakdown()), encoding="utf-8")
                return mock.Mock(returncode=0, stdout="", stderr="")

            with mock.patch.object(reference, "RUNTIME", Path(tmp) / "runtime"), \
                 mock.patch.object(reference.subprocess, "run", side_effect=faux_run):
                fiche = reference.analyser(video, sortie=sortie, exe="rea-video")
            self.assertEqual(fiche["id"], "download-3")
            self.assertTrue((sortie / "download-3" / "fiche.md").is_file())

    def test_rea_video_echec(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "v.mp4"
            video.write_bytes(b"")
            with mock.patch.object(reference, "RUNTIME", Path(tmp) / "runtime"), \
                 mock.patch.object(reference.subprocess, "run",
                                   return_value=mock.Mock(returncode=2, stdout="", stderr="boom\n")):
                with self.assertRaises(ReferenceIndisponible) as ctx:
                    reference.analyser(video, sortie=Path(tmp) / "b", exe="rea-video")
            self.assertIn("boom", str(ctx.exception))


def _ecrire_fiche_biblio(racine, ident, median, entrees):
    dossier = Path(racine) / ident
    dossier.mkdir(parents=True)
    fiche = {"id": ident, "textes": {"mots_par_ligne_median": median, "entrees": entrees}}
    (dossier / "fiche.json").write_text(json.dumps(fiche), encoding="utf-8")


class TestStyleSousTitre(unittest.TestCase):
    """Les défauts du gabarit de sous-titres sont lus dans les fiches de style, pas codés en dur."""

    def test_sans_fiche_valeurs_par_defaut(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(reference.style_sous_titre(tmp), {"mots_par_ligne": 3, "entree": "franche"})

    def test_medianes_des_fiches_et_entree_dominante(self):
        with tempfile.TemporaryDirectory() as tmp:
            _ecrire_fiche_biblio(tmp, "download-2", 3, {"hard in": 18, "type-on": 2, "fade in": 1})
            _ecrire_fiche_biblio(tmp, "download-5", 2, {"hard in": 26, "type-on": 4, "slide in": 4})
            self.assertEqual(reference.style_sous_titre(tmp), {"mots_par_ligne": 3, "entree": "franche"})

    def test_entree_type_on_dominante(self):
        with tempfile.TemporaryDirectory() as tmp:
            _ecrire_fiche_biblio(tmp, "a", 4, {"type-on": 9, "hard in": 2})
            self.assertEqual(reference.style_sous_titre(tmp), {"mots_par_ligne": 4, "entree": "machine"})

    def test_mots_par_ligne_borne(self):
        with tempfile.TemporaryDirectory() as tmp:
            _ecrire_fiche_biblio(tmp, "a", 1, {"hard in": 1})
            _ecrire_fiche_biblio(tmp, "b", 9, {"hard in": 1})
            self.assertEqual(reference.style_sous_titre(tmp)["mots_par_ligne"], 4)

    def test_bibliotheque_du_pack(self):
        """Les neuf fiches versionnées donnent bien le défaut du gabarit : 2 mots par ligne, entrée franche."""
        self.assertEqual(reference.style_sous_titre(), {"mots_par_ligne": 2, "entree": "franche"})


class TestOutilRequis(unittest.TestCase):
    def test_executable_dans_le_runtime_des_reglages(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "rea-video" / "venv" / ("Scripts" if reference.os.name == "nt" else "bin") / \
                ("rea-video.exe" if reference.os.name == "nt" else "rea-video")
            exe.parent.mkdir(parents=True)
            exe.write_bytes(b"")
            without = {k: v for k, v in reference.os.environ.items() if k != "YI_REA_VIDEO"}
            with mock.patch.dict(reference.os.environ, without, clear=True), \
                 mock.patch.object(reference.shutil, "which", return_value=None):
                self.assertEqual(reference.executable({"montage": {"runtime_rendu": tmp}}), exe)

    def test_verifier_leve_si_absent(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(reference, "RUNTIME", Path(tmp)), \
                 mock.patch.object(reference, "executable", return_value=None):
                with self.assertRaises(ReferenceIndisponible) as ctx:
                    reference.verifier()
            self.assertIn("docs/OUTILS.md", str(ctx.exception))

    def test_executable_par_variable(self):
        with tempfile.TemporaryDirectory() as tmp:
            faux = Path(tmp) / "rea-video.exe"
            faux.write_bytes(b"")
            with mock.patch.dict(reference.os.environ, {"YI_REA_VIDEO": str(faux)}):
                self.assertEqual(reference.executable(), faux)


if __name__ == "__main__":
    unittest.main()
