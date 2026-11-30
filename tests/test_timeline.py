"""Tests timeline : scenes.json → timeline.json (coupes à ±1 image)."""
import json
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from yi.montage.scenes import valider_structure, resoudre, Horloge, verifier
from yi.montage.assembleur import Assemblage
from yi.contrat import ContratInvalide


class TestHorloge(unittest.TestCase):
    def setUp(self):
        self.mots = [
            {"text": "Bonjour", "start": 0.1, "end": 0.4},
            {"text": "le", "start": 0.5, "end": 0.6},
            {"text": "monde", "start": 0.7, "end": 1.0},
        ]
        self.horloge = Horloge(self.mots)

    def test_temps_nombre(self):
        self.assertEqual(self.horloge.temps(5.0), 5.0)

    def test_temps_mot_debut(self):
        self.assertAlmostEqual(self.horloge.temps({"mot": "Bonjour"}), 0.1, places=2)

    def test_temps_mot_fin(self):
        self.assertAlmostEqual(self.horloge.temps({"mot": "monde", "fin": True}), 1.0, places=2)

    def test_temps_mot_decalage(self):
        self.assertAlmostEqual(self.horloge.temps({"mot": "le", "decalage": -0.1}), 0.4, places=2)

    def test_temps_mot_n_ieme(self):
        mots = [{"text": "a", "start": 0.1, "end": 0.2}, {"text": "a", "start": 1.0, "end": 1.1}]
        h = Horloge(mots)
        self.assertAlmostEqual(h.temps({"mot": "a", "n": 1}), 1.0, places=2)


class TestResolution(unittest.TestCase):
    def test_scenes_nombres(self):
        doc = {
            "contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
            "scenes": [{"id": "s1", "debut": 0, "fin": 5, "fonction": "autre", "intention": "T", "camera": "visible", "passages": []}],
            "elements": [], "son": []
        }
        mots = [{"text": "a", "start": 0.1, "end": 0.2}]
        res = resoudre(doc, Horloge(mots))
        self.assertEqual(res["scenes"][0]["debut"], 0.0)
        self.assertEqual(res["scenes"][0]["fin"], 5.0)

    def test_elements_mots(self):
        doc = {
            "contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
            "scenes": [{"id": "s1", "debut": 0, "fin": 10, "fonction": "autre", "intention": "T", "camera": "visible", "passages": []}],
            "elements": [{
                "id": "e1", "type": "texte", "debut": {"mot": "Bonjour"}, "fin": {"mot": "monde", "fin": True},
                "scene": "s1", "texte": "Bonjour le monde"
            }],
            "son": []
        }
        mots = [
            {"text": "Bonjour", "start": 0.1, "end": 0.4},
            {"text": "le", "start": 0.5, "end": 0.6},
            {"text": "monde", "start": 0.7, "end": 1.0},
        ]
        res = resoudre(doc, Horloge(mots))
        e = res["elements"][0]
        # Pas de serrage : pas assez de silence autour (TEXTE_VIDE_S = 0.5)
        self.assertAlmostEqual(e["debut"], 0.1, places=2)
        self.assertAlmostEqual(e["fin"], 1.0, places=2)


class TestVerifier(unittest.TestCase):
    def setUp(self):
        self.mots = [
            {"text": "Bonjour", "start": 0.1, "end": 0.4},
            {"text": "le", "start": 0.5, "end": 0.6},
            {"text": "monde", "start": 0.7, "end": 1.0},
        ]
        self.horloge = Horloge(self.mots)

    def test_verifier_ok(self):
        doc = {
            "contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
            "scenes": [{"id": "s1", "debut": 0, "fin": 1.0, "fonction": "autre", "intention": "T", "camera": "visible", "passages": []}],
            "elements": [], "son": []
        }
        res, erreurs, alertes = verifier(doc, self.horloge, 1.0)
        self.assertEqual(erreurs, [])

    def test_verifier_premiere_scene_pas_zero(self):
        doc = {
            "contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
            "scenes": [{"id": "s1", "debut": 0.5, "fin": 1.0, "fonction": "autre", "intention": "T", "camera": "visible", "passages": []}],
            "elements": [], "son": []
        }
        res, erreurs, alertes = verifier(doc, self.horloge, 1.0)
        self.assertTrue(any("commence à" in e for e in erreurs))

    def test_verifier_derniere_scene_pas_fin(self):
        doc = {
            "contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
            "scenes": [{"id": "s1", "debut": 0, "fin": 0.5, "fonction": "autre", "intention": "T", "camera": "visible", "passages": []}],
            "elements": [], "son": []
        }
        res, erreurs, alertes = verifier(doc, self.horloge, 1.0)
        self.assertTrue(any("finit à" in e for e in erreurs))

    def test_verifier_trou_entre_scenes(self):
        doc = {
            "contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
            "scenes": [
                {"id": "s1", "debut": 0, "fin": 0.4, "fonction": "autre", "intention": "T", "camera": "visible", "passages": []},
                {"id": "s2", "debut": 0.6, "fin": 1.0, "fonction": "autre", "intention": "T", "camera": "visible", "passages": []},
            ],
            "elements": [], "son": []
        }
        res, erreurs, alertes = verifier(doc, self.horloge, 1.0)
        self.assertTrue(any("trou" in e for e in erreurs))


class TestAssemblageTimeline(unittest.TestCase):
    """Test que scenes.json produit un timeline.json reproductible."""

    def setUp(self):
        self.mots = [
            {"text": "Un", "start": 0.1, "end": 0.3},
            {"text": "deux", "start": 0.4, "end": 0.6},
            {"text": "trois", "start": 0.7, "end": 1.0},
        ]
        self.horloge = Horloge(self.mots)

    def test_timeline_deterministe(self):
        """Deux résolutions successives donnent le même timeline."""
        doc = {
            "contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
            "ips": 30, "largeur": 1920, "hauteur": 1080,
            "scenes": [
                {"id": "s1", "debut": 0, "fin": 1.0, "fonction": "autre", "intention": "T", "camera": "visible", "passages": []}
            ],
            "elements": [], "son": []
        }
        res1 = resoudre(doc, self.horloge)
        res2 = resoudre(doc, self.horloge)
        self.assertEqual(res1, res2)

    def test_passage_choisi_seul_dans_film(self):
        doc = {
            "contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
            "scenes": [{
                "id": "s1", "debut": 0, "fin": 10, "fonction": "autre", "intention": "T", "camera": "visible",
                "passages": [{
                    "id": "p1", "debut": 1, "fin": 2, "intention": "I", "decision": "habiller",
                    "propositions": {"a": "e-a", "b": "e-b"}, "choisie": "a"
                }]
            }],
            "elements": [
                {"id": "e-a", "type": "texte", "debut": 1, "fin": 2, "scene": "s1", "passage": "p1", "proposition": "a", "texte": "A"},
                {"id": "e-b", "type": "texte", "debut": 1, "fin": 2, "scene": "s1", "passage": "p1", "proposition": "b", "texte": "B"},
            ],
            "son": []
        }
        from yi.montage.scenes import passages, elements_du_film
        res = resoudre(doc, self.horloge)
        p = passages(res)
        self.assertEqual(p["p1"]["choisie"], "a")
        film = elements_du_film(res)
        ids = {e["id"] for e in film}
        self.assertIn("e-a", ids)
        self.assertNotIn("e-b", ids)


if __name__ == "__main__":
    unittest.main(verbosity=2)