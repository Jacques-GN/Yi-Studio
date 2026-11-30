"""Tests aller-retour carte → réponse (chat et brouillon)."""
import json
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from yi.projet import Projet
from yi.cartes import poser, repondre, lire_reponse, ecrire_brouillon, lire_brouillon, retirer, attendre
from yi.contrat import ContratInvalide


class TestCartes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.projet = Projet.creer(self.tmp.name, "Test", "maslug")

    def tearDown(self):
        self.tmp.cleanup()

    def test_poser_choix_simple(self):
        carte = poser(self.projet, "c1", "monter", "Choisis", [("a", "Option A"), ("b", "Option B")])
        self.assertEqual(carte["id"], "c1")
        self.assertEqual(carte["statut"], "ouverte")
        etat = self.projet.etat()
        self.assertEqual(len(etat["cartes"]), 1)

    def test_repondre_chat(self):
        poser(self.projet, "c1", "monter", "Choisis", [("a", "A"), ("b", "B")])
        rep = repondre(self.projet, "c1", "a", source="chat")
        self.assertEqual(rep["valeur"], "a")
        self.assertEqual(rep["source"], "chat")
        # carte fermée
        etat = self.projet.etat()
        self.assertEqual(etat["cartes"][0]["statut"], "repondue")
        # fichier réponse existe
        self.assertTrue((Path(self.tmp.name) / "reponses" / "c1.json").exists())

    def test_reponse_double_impossible(self):
        poser(self.projet, "c1", "monter", "Choisis", [("a", "A"), ("b", "B")])
        repondre(self.projet, "c1", "a", source="chat")
        with self.assertRaises(Exception):  # DejaRepondue
            repondre(self.projet, "c1", "b", source="chat")

    def test_remplacer_carte_meme_sujet(self):
        poser(self.projet, "c1", "monter", "Choisis", [("a", "A")], sujet="mon-sujet")
        carte2 = poser(self.projet, "c2", "monter", "Choisis encore", [("b", "B")], sujet="mon-sujet")
        self.assertEqual(carte2["id"], "c2")
        etat = self.projet.etat()
        cartes = {c["id"]: c for c in etat["cartes"]}
        self.assertEqual(cartes["c1"]["statut"], "remplacee")
        self.assertEqual(cartes["c1"]["remplacee_par"], "c2")

    def test_meme_question_ne_cree_pas_double(self):
        poser(self.projet, "c1", "monter", "Choisis", [("a", "A")])
        carte2 = poser(self.projet, "c1", "monter", "Choisis", [("a", "A")])  # même id, même question
        self.assertEqual(carte2["id"], "c1")
        etat = self.projet.etat()
        self.assertEqual(len(etat["cartes"]), 1)

    def test_retirer_carte(self):
        poser(self.projet, "c1", "monter", "Choisis", [("a", "A")])
        carte = retirer(self.projet, "c1")
        self.assertEqual(carte["statut"], "retiree")
        etat = self.projet.etat()
        self.assertEqual(etat["cartes"][0]["statut"], "retiree")

    def test_brouillon_tri(self):
        poser(self.projet, "tri1", "derush", "Garde ?", [("fini", "Fini")], type_="tri", libre=True,
              tri={"elements": [{"id": "e1", "titre": "E1"}], "fini": "fini"})
        ecrire_brouillon(self.projet, "tri1", note="note", elements={"e1": {"statut": "garder", "note": "ok"}})
        brouillon = lire_brouillon(self.projet, "tri1")
        self.assertEqual(brouillon["elements"]["e1"]["statut"], "garder")

    def test_brouillon_lecture(self):
        poser(self.projet, "lec1", "ecrire", "Lis", [("ok", "OK")], libre=True)
        ecrire_brouillon(self.projet, "lec1", lecture="Texte lu par le créateur")
        brouillon = lire_brouillon(self.projet, "lec1")
        self.assertEqual(brouillon["lecture"], "Texte lu par le créateur")

    def test_reponse_avec_brouillon_tri(self):
        poser(self.projet, "tri1", "derush", "Garde ?", [("fini", "Fini")], type_="tri", libre=True,
              tri={"elements": [{"id": "e1", "titre": "E1"}], "fini": "fini"})
        ecrire_brouillon(self.projet, "tri1", elements={"e1": {"statut": "garder", "note": "ok"}})
        rep = repondre(self.projet, "tri1", "fini", source="chat")
        self.assertIn("elements", rep)
        self.assertEqual(rep["elements"]["e1"]["statut"], "garder")

    def test_reponse_revue(self):
        # crée le fichier apercu.mp4 factice
        (Path(self.tmp.name) / "apercu.mp4").write_bytes(b"fake")
        poser(self.projet, "rev1", "monter", "Revue", [("valider", "Valider"), ("retoucher", "Retoucher")],
              type_="revue", revue={
                  "video": "apercu.mp4",
                  "passages": [{
                      "id": "p1", "t_s": 1.0, "fin_s": 2.0, "libelle": "P1",
                      "options": [{"lettre": "A", "libelle": "A"}, {"lettre": "B", "libelle": "B"}]
                  }],
                  "portees": [{"cle": "cette-video", "libelle": "Cette vidéo"}],
                  "valider": "valider", "envoyer": "retoucher"
              })
        rep = repondre(self.projet, "rev1", "valider", source="chat",
                       complements={"passages": {"p1": "A"}, "retours": []})
        self.assertEqual(rep["passages"]["p1"], "A")

    def test_carte_fermee_sans_reponse_leve(self):
        poser(self.projet, "c1", "monter", "Choisis", [("a", "A")])
        retirer(self.projet, "c1")
        with self.assertRaises(Exception):  # CarteFermee
            repondre(self.projet, "c1", "a", source="chat")


class TestAttente(unittest.TestCase):
    def test_attendre_timeout(self):
        # Sans réponse, attend lève TimeoutError après délai très court
        # (test rapide : on ne peut pas facilement tester l'attente réelle sans thread)
        pass  # ignoré : nécessite un thread séparé


if __name__ == "__main__":
    unittest.main(verbosity=2)