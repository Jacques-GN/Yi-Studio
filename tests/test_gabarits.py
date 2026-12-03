"""Tests des gabarits de motion : la taille des textes et la coupe des lignes, en 16:9 comme en 9:16."""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from yi.rendu.motion_dom import gabarits
from yi.montage import scenes as S


def mots_longs(n=4, longueur=6):
    return [{"texte": "x" * longueur, "t": i * 0.5, "fin": i * 0.5 + 0.4, "accent": False} for i in range(n)]


class TestTaille(unittest.TestCase):
    def test_16_9_garde_les_tailles_d_origine(self):
        self.assertEqual(gabarits.taille_texte(1920, 1080), 84)
        self.assertEqual(gabarits.taille_texte(1920, 1080, carton=True), 140)

    def test_9_16_ne_deborde_pas_en_largeur(self):
        taille = gabarits.taille_texte(1080, 1920)
        self.assertLessEqual(taille, round(0.09 * 1080))
        self.assertGreater(taille, 84)          # plus lisible qu'une taille calée sur la largeur seule
        carton = gabarits.taille_texte(1080, 1920, carton=True)
        self.assertLessEqual(carton, round(0.11 * 1080))

    def test_apercu_404x720(self):
        self.assertLessEqual(gabarits.taille_texte(404, 720), 37)
        self.assertGreaterEqual(gabarits.taille_texte(404, 720), 20)


class TestGroupes(unittest.TestCase):
    def test_groupe_trop_large_est_coupe(self):
        taille = gabarits.taille_texte(1080, 1920)
        budget = gabarits.LARGEUR_LIGNE_PART * 1080 / taille
        groupes = gabarits.grouper(mots_longs(6), budget_em=budget)
        self.assertGreater(len(groupes), 1)
        for g in groupes:
            self.assertLessEqual(gabarits.largeur_estimee(g), budget + 1e-9)
        self.assertEqual(sum(len(g) for g in groupes), 6)       # aucun mot perdu

    def test_fin_de_phrase_coupe(self):
        mots = [{"texte": "bonjour", "t": 0, "fin": 0.3}, {"texte": "je", "t": 0.4, "fin": 0.5},
                {"texte": "viens.", "t": 0.6, "fin": 0.8}, {"texte": "tout", "t": 0.9, "fin": 1.0},
                {"texte": "de", "t": 1.1, "fin": 1.2}, {"texte": "suite", "t": 1.3, "fin": 1.6}]
        groupes = gabarits.grouper(mots)
        self.assertEqual([m["texte"] for m in groupes[0]], ["bonjour", "je", "viens."])
        self.assertEqual([m["texte"] for m in groupes[1]], ["tout", "de", "suite"])

    def test_phrase_9_16_tient_dans_le_cadre(self):
        code = gabarits.phrase("txt-s01", 0.0, 3.0, mots_longs(6), "transparent", 30, 1080, 1920)
        taille = int(re.search(r"size: (\d+)", code).group(1))
        budget = gabarits.LARGEUR_LIGNE_PART * 1080 / taille
        groupes = json.loads(re.search(r"const GROUPES = (\[.*?\]);", code, re.S).group(1))
        for g in groupes:
            em = (sum(len(t) * gabarits.EPAISSEUR_EM for t, _ in g["mots"]) + gabarits.ESPACE_EM * (len(g["mots"]) - 1))
            self.assertLessEqual(em, budget + 1e-9)

    def test_sous_titre_prend_la_police_de_texte(self):
        titre = gabarits.phrase("t1", 0.0, 3.0, mots_longs(3), "transparent", 30, 1080, 1920)
        sous_titre = gabarits.phrase("t2", 0.0, 3.0, mots_longs(3), "transparent", 30, 1080, 1920, sous_titre=True)
        self.assertIn("P.titre.famille", titre)
        self.assertNotIn("P.titre.famille", sous_titre)
        self.assertIn("P.texte.famille", sous_titre)


class TestMotsExacts(unittest.TestCase):
    def test_element_exact_garde_ses_bornes(self):
        doc = {"contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
               "scenes": [{"id": "s01", "debut": 0, "fin": 6, "fonction": "autre", "intention": "test",
                           "passages": []}],
               "elements": [{"id": "sub1", "type": "texte", "debut": 0.5, "fin": 5.0, "mots": "exacts"}]}
        horloge = S.Horloge([{"text": "bonjour", "start": 1.0, "end": 1.3},
                             {"text": "tout", "start": 1.4, "end": 1.6},
                             {"text": "le", "start": 1.7, "end": 1.8},
                             {"text": "monde", "start": 1.9, "end": 2.3}])
        S.valider_structure(doc)
        res = S.resoudre(doc, horloge)
        e = res["elements"][0]
        self.assertAlmostEqual(e["debut"], 0.5)
        self.assertAlmostEqual(e["fin"], 5.0)

    def test_element_ordinaire_est_resserre(self):
        doc = {"contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
               "scenes": [{"id": "s01", "debut": 0, "fin": 6, "fonction": "autre", "intention": "test",
                           "passages": []}],
               "elements": [{"id": "t1", "type": "texte", "debut": 0.0, "fin": 6.0, "texte": "bonjour tout le monde"}]}
        horloge = S.Horloge([{"text": "bonjour", "start": 1.0, "end": 1.3},
                             {"text": "tout", "start": 1.4, "end": 1.6},
                             {"text": "le", "start": 1.7, "end": 1.8},
                             {"text": "monde", "start": 1.9, "end": 2.3}])
        S.valider_structure(doc)
        res = S.resoudre(doc, horloge)
        self.assertAlmostEqual(res["elements"][0]["debut"], 0.85)   # 1,0 - 0,15
        self.assertAlmostEqual(res["elements"][0]["fin"], 2.75)     # 2,3 + 0,45


if __name__ == "__main__":
    unittest.main()
