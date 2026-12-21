"""Tests du sélecteur de runtime : choix traçable, scènes multiples, pas de repli silencieux."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from yi import runtimes as R


TOUS = {"motion_dom": True, "remotion": True, "hyperframes": True, "ffmpeg": True}


class TestRegistre(unittest.TestCase):
    def test_moteurs_du_registre(self):
        self.assertEqual(set(R.MOTEURS), {"motion_dom", "remotion", "hyperframes", "ffmpeg"})
        self.assertEqual(R.MOTEURS["remotion"]["role"], "composition")
        self.assertEqual(R.MOTEURS["ffmpeg"]["role"], "media")
        self.assertIn("Apache-2.0", R.MOTEURS["hyperframes"]["licence"])
        self.assertIn("Remotion", R.MOTEURS["remotion"]["licence"])

    def test_etat_avec_sondes_injectees(self):
        etats = R.etat(disponibles={"motion_dom": True, "remotion": False, "hyperframes": True, "ffmpeg": True})
        self.assertTrue(etats["motion_dom"]["disponible"])
        self.assertFalse(etats["remotion"]["disponible"])
        self.assertFalse(etats["remotion"]["teste"])
        self.assertTrue(etats["motion_dom"]["teste"])
        self.assertIn("sous_titres_mots", etats["motion_dom"]["capacites"])


class TestChoix(unittest.TestCase):
    def test_react_va_a_remotion(self):
        choix = R.choisir(["react", "sous_titres_mots"], disponibles=TOUS)
        self.assertEqual(choix["runtime"], "remotion")
        self.assertFalse(choix["secours"])
        self.assertIn("couvre", choix["raison"])

    def test_html_gsap_va_a_hyperframes(self):
        choix = R.choisir(["html_css_gsap", "typographie_cinetique"], disponibles=TOUS)
        self.assertEqual(choix["runtime"], "hyperframes")

    def test_sous_titres_sans_preference_va_au_moteur_du_studio(self):
        choix = R.choisir(["sous_titres_mots"], disponibles=TOUS)
        self.assertEqual(choix["runtime"], "motion_dom")

    def test_preference_respectee(self):
        choix = R.choisir(["sous_titres_mots"], prefere="remotion", disponibles=TOUS)
        self.assertEqual(choix["runtime"], "remotion")
        self.assertFalse(choix["secours"])

    def test_repli_explicite_si_le_moteur_demande_manque(self):
        dispo = {"motion_dom": True, "remotion": False, "hyperframes": False, "ffmpeg": True}
        choix = R.choisir(["sous_titres_mots"], prefere="remotion", disponibles=dispo)
        self.assertEqual(choix["runtime"], "motion_dom")
        self.assertTrue(choix["secours"])
        self.assertIn("repli explicite", choix["raison"])

    def test_moteur_demande_manquant_sans_remplacant_valide_est_bloque(self):
        dispo = {"motion_dom": True, "remotion": False, "hyperframes": True, "ffmpeg": True}
        with self.assertRaises(R.RuntimeIndisponible):
            R.choisir(["react"], prefere="remotion", disponibles=dispo)

    def test_aucun_moteur_disponible_est_bloque_avec_conseil(self):
        dispo = {"motion_dom": False, "remotion": False, "hyperframes": False, "ffmpeg": False}
        with self.assertRaises(R.RuntimeIndisponible) as ctx:
            R.choisir(["react"], disponibles=dispo)
        self.assertIn("Remotion", str(ctx.exception))

    def test_besoin_inconnu_refuse(self):
        with self.assertRaises(R.BesoinsNonCouverts):
            R.choisir(["holo_3d"], disponibles=TOUS)

    def test_besoins_vides_refuses(self):
        with self.assertRaises(R.BesoinsNonCouverts):
            R.choisir([], disponibles=TOUS)

    def test_preference_inconnue_refusee(self):
        with self.assertRaises(R.BesoinsNonCouverts):
            R.choisir(["react"], prefere="moteur_magique", disponibles=TOUS)

    def test_preference_qui_ne_couvre_pas_les_besoins_est_refusee(self):
        with self.assertRaises(R.BesoinsNonCouverts):
            R.choisir(["react"], prefere="hyperframes", disponibles=TOUS)

    def test_candidats_traces(self):
        choix = R.choisir(["react"], disponibles=TOUS)
        candidats = {c["id"]: c for c in choix["candidats"]}
        self.assertTrue(candidats["remotion"]["couvre"])
        self.assertFalse(candidats["hyperframes"]["couvre"])
        self.assertIn("react", candidats["hyperframes"]["manque"])


class TestScenes(unittest.TestCase):
    def test_deux_scenes_peuvent_justifier_deux_runtimes(self):
        scenes = [
            {"id": "s01", "besoins": ["react"]},
            {"id": "s02", "besoins": ["html_css_gsap"]},
            {"id": "s03", "besoins": []},
        ]
        resultat = R.choisir_scenes(scenes, disponibles=TOUS)
        self.assertEqual(resultat["runtimes"], ["hyperframes", "remotion"])
        self.assertIsNone(resultat["scenes"][2]["runtime"])
        self.assertEqual(resultat["scenes"][0]["runtime"], "remotion")
        self.assertEqual(resultat["scenes"][1]["runtime"], "hyperframes")

    def test_scene_qui_exige_deux_moteurs_est_bloquee(self):
        scenes = [{"id": "s01", "besoins": ["react", "html_css_gsap"]}]
        with self.assertRaises(R.BesoinsNonCouverts):
            R.choisir_scenes(scenes, disponibles=TOUS)


class TestEnregistrer(unittest.TestCase):
    def test_ecrit_un_json_atomique(self):
        with tempfile.TemporaryDirectory() as dossier:
            cible = Path(dossier) / "etapes" / "monter" / "runtime.json"
            choix = R.choisir(["react"], disponibles=TOUS)
            R.enregistrer(cible, choix)
            relu = json.loads(cible.read_text(encoding="utf-8"))
            self.assertEqual(relu["runtime"], "remotion")
            self.assertEqual(relu["besoins"], ["react"])


if __name__ == "__main__":
    unittest.main()
