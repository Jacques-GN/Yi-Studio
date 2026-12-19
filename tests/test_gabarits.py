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


class TestSousTitre(unittest.TestCase):
    """Sous-titres inspirés des fiches de style : 2–3 mots, plus haut, entrée franche, souffle optionnel."""

    def _mots(self, n):
        return [{"texte": f"mot{i}", "t": i * 0.4, "fin": i * 0.4 + 0.3} for i in range(n)]

    def test_deux_a_trois_mots_par_ligne(self):
        for n in (5, 8, 12, 17):
            groupes = gabarits.grouper(self._mots(n), gabarits.MOTS_PAR_GROUPE_SOUS_TITRE, repartir=True)
            tailles = [len(g) for g in groupes]
            self.assertTrue(all(2 <= t <= 3 for t in tailles), (n, tailles))
            self.assertEqual(sum(tailles), n)

    def test_trois_plus_un_devient_deux_plus_deux(self):
        mots = self._mots(4)
        groupes = gabarits.grouper(mots, 3, repartir=True)
        self.assertEqual([len(g) for g in groupes], [2, 2])
        self.assertEqual([m["texte"] for g in groupes for m in g], [m["texte"] for m in mots])

    def test_sous_titre_plus_haut_et_entree_franche(self):
        code = gabarits.phrase("st", 0.0, 3.0, self._mots(6), "transparent", 30, 1920, 1080, sous_titre=True)
        self.assertIn(f"y: {round(1080 * gabarits.POSITION_SOUS_TITRE_PART)}", code)
        self.assertIn('entree: "franche"', code)
        self.assertNotIn("E.son(grp.spans[0]", code)
        titre = gabarits.phrase("tx", 0.0, 3.0, self._mots(6), "transparent", 30, 1920, 1080)
        self.assertIn(f"y: {round(1080 * 0.833)}", titre)
        self.assertIn('entree: "monte"', titre)

    def test_entree_machine_et_souffle(self):
        code = gabarits.phrase("st", 0.0, 3.0, self._mots(6), "transparent", 30, 1080, 1920, sous_titre=True,
                               entree="machine", son_entree=True)
        self.assertIn('entree: "machine"', code)
        self.assertIn("this.G.forEach(grp => E.son(grp.spans[0], 'transition', 'secondaire', 'souffle'));", code)
        with self.assertRaises(ValueError):
            gabarits.phrase("st", 0.0, 3.0, self._mots(2), entree="inconnue")

    def test_mots_par_groupe_choisi(self):
        code = gabarits.phrase("st", 0.0, 3.0, self._mots(6), "transparent", 30, 1080, 1920, par_groupe=2)
        groupes = json.loads(re.search(r"const GROUPES = (\[.*?\]);", code, re.S).group(1))
        self.assertEqual([len(g["mots"]) for g in groupes], [2, 2, 2])

    def test_sous_titre_suit_les_fiches_de_style(self):
        from unittest import mock
        with mock.patch("yi.reference.style_sous_titre", return_value={"mots_par_ligne": 2, "entree": "machine"}):
            code = gabarits.phrase("st", 0.0, 3.0, self._mots(6), "transparent", 30, 1080, 1920, sous_titre=True)
            groupes = json.loads(re.search(r"const GROUPES = (\[.*?\]);", code, re.S).group(1))
            self.assertEqual([len(g["mots"]) for g in groupes], [2, 2, 2])
            self.assertIn('entree: "machine"', code)
            # un réglage explicite de scenes.json passe avant la fiche
            choisi = gabarits.phrase("st", 0.0, 3.0, self._mots(6), "transparent", 30, 1080, 1920, sous_titre=True,
                                     entree="franche", par_groupe=3)
            self.assertIn('entree: "franche"', choisi)
            self.assertNotIn('entree: "machine"', choisi)

    def test_scenes_valide_les_options_de_texte(self):
        base = {"contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
                "scenes": [{"id": "s01", "debut": 0, "fin": 6, "fonction": "autre", "intention": "test", "passages": []}],
                "elements": [{"id": "t1", "type": "texte", "debut": 0.0, "fin": 5.0, "sous_titre": True,
                              "entree": "machine", "mots_par_groupe": 3, "son_entree": True}]}
        S.valider_structure(base)
        for champ, valeur in (("entree", "flou"), ("mots_par_groupe", 9), ("mots_par_groupe", True),
                              ("son_entree", "oui")):
            mauvais = json.loads(json.dumps(base))
            mauvais["elements"][0][champ] = valeur
            with self.assertRaises(S.ScenesInvalides):
                S.valider_structure(mauvais)

    def test_derniere_ligne_visible(self):
        # dernière ligne : la fin ne passe jamais avant son début (bug de la dernière ligne trop courte)
        mots = [{"texte": "l'IA.", "t": 5.0, "fin": 5.2}]
        code = gabarits.phrase("st", 0.0, 5.15, mots, "transparent", 30, 1920, 1080, sous_titre=True)
        g = json.loads(re.search(r"const GROUPES = (\[.*?\]);", code, re.S).group(1))[0]
        self.assertGreaterEqual(g["fin"], g["debut"])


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
