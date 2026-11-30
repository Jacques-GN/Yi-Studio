"""Tests du contrat v1 : validation des fichiers du dossier vidéo."""
import json
import tempfile
import unittest
from pathlib import Path

# importe les validateurs du noyau
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from yi.contrat import (
    valider_projet, valider_etat, valider_carte, valider_reponse,
    ContratInvalide, STATUTS_ETAPE, STATUTS_CARTE, TYPES_CARTE,
)
from yi.projet import ecrire_json, Projet
from yi.montage.scenes import valider_structure, ScenesInvalides
from yi.montage.realisation import valider as valider_realisation
from yi.idees import migrer, _normaliser as valider_idee
from yi.transcription import normaliser


class TestProjet(unittest.TestCase):
    def test_projet_valide(self):
        data = {"contrat": 1, "type": "video", "titre": "Test", "chaine": "maslug", "cree": "2026-01-01T00:00:00Z"}
        valider_projet(data)

    def test_projet_contrat_invalide(self):
        data = {"contrat": 2, "type": "video", "titre": "Test", "chaine": "maslug", "cree": "2026-01-01T00:00:00Z"}
        with self.assertRaises(ContratInvalide):
            valider_projet(data)

    def test_projet_type_invalide(self):
        data = {"contrat": 1, "type": "film", "titre": "Test", "chaine": "maslug", "cree": "2026-01-01T00:00:00Z"}
        with self.assertRaises(ContratInvalide):
            valider_projet(data)


class TestEtat(unittest.TestCase):
    def test_etat_valide(self):
        data = {
            "contrat": 1,
            "maj": "2026-01-01T00:00:00Z",
            "etapes": {"derush": {"statut": "fait", "version": 1, "message": ""}},
            "cartes": []
        }
        valider_etat(data)

    def test_etat_statut_invalide(self):
        data = {"contrat": 1, "maj": "2026-01-01T00:00:00Z", "etapes": {"x": {"statut": "inconnu", "version": 0}}, "cartes": []}
        with self.assertRaises(ContratInvalide):
            valider_etat(data)


class TestCartes(unittest.TestCase):
    def test_choix_simple(self):
        carte = {
            "id": "c1", "etape": "monter", "question": "Choisis",
            "options": [{"valeur": "a", "libelle": "A"}, {"valeur": "b", "libelle": "B"}],
            "libre": False, "montre": [], "statut": "ouverte", "creee": "2026-01-01T00:00:00Z"
        }
        valider_carte(carte)

    def test_choix_avec_libre(self):
        carte = {
            "id": "c1", "etape": "monter", "question": "Note",
            "options": [{"valeur": "ok", "libelle": "OK"}],
            "libre": True, "montre": [], "statut": "ouverte", "creee": "2026-01-01T00:00:00Z"
        }
        valider_carte(carte)

    def test_revue_minimal(self):
        carte = {
            "id": "rev1", "etape": "monter", "question": "Revue",
            "options": [{"valeur": "valider", "libelle": "Valider"}, {"valeur": "retoucher", "libelle": "Retoucher"}],
            "libre": False, "montre": [], "statut": "ouverte", "creee": "2026-01-01T00:00:00Z",
            "type": "revue",
            "revue": {
                "video": "apercu.mp4", "format": "16:9",
                "scenes": [{"t_s": 0, "libelle": "Début"}],
                "passages": [],
                "avis": [], "retours": [], "sources": [], "retraits": [],
                "portees": [{"cle": "cette-video", "libelle": "Cette vidéo"}],
                "valider": "valider", "envoyer": "retoucher"
            }
        }
        valider_carte(carte)

    def test_tri_minimal(self):
        carte = {
            "id": "tri1", "etape": "derush", "question": "Garde ?",
            "options": [{"valeur": "fini", "libelle": "Fini"}],
            "libre": True, "montre": [], "statut": "ouverte", "creee": "2026-01-01T00:00:00Z",
            "type": "tri",
            "tri": {
                "elements": [{
                    "id": "e1", "titre": "Extrait 1", "media": "m1.mp4",
                    "depart_s": 0, "texte": "desc"
                }],
                "explication": "Choisis", "fini": "fini"
            }
        }
        valider_carte(carte)

    def test_visuel_minimal(self):
        carte = {
            "id": "vis1", "etape": "monter", "question": "Style",
            "options": [{"valeur": "ok", "libelle": "OK"}],
            "libre": False, "montre": [], "statut": "ouverte", "creee": "2026-01-01T00:00:00Z",
            "type": "visuel",
            "visuel": {
                "choix": {"accent": "#FF0000", "fond": "f1", "polices": "p1"},
                "fonds": [{"id": "f1", "nom": "Noir"}],
                "polices": [{"id": "p1", "nom": "Inter"}],
                "accents": ["#FF0000"]
            }
        }
        valider_carte(carte)


class TestReponse(unittest.TestCase):
    def test_reponse_choix(self):
        carte = {
            "id": "c1", "etape": "monter", "question": "Choisis",
            "options": [{"valeur": "A", "libelle": "A"}, {"valeur": "B", "libelle": "B"}],
            "libre": False, "statut": "ouverte"
        }
        rep = {"carte": "c1", "valeur": "A", "texte": "", "source": "chat", "quand": "2026-01-01T00:00:00Z"}
        valider_reponse(rep, carte)

    def test_reponse_revue(self):
        carte = {
            "id": "rev1", "etape": "monter", "question": "Revue",
            "options": [{"valeur": "valider", "libelle": "Valider"}, {"valeur": "retoucher", "libelle": "Retoucher"}],
            "libre": False, "statut": "ouverte", "type": "revue",
            "revue": {
                "passages": [{"id": "p1", "options": [{"lettre": "A", "libelle": "A"}, {"lettre": "B", "libelle": "B"}]}],
                "portees": [{"cle": "cette-video", "libelle": "Cette vidéo"}],
                "valider": "valider", "envoyer": "retoucher"
            }
        }
        rep = {
            "carte": "rev1", "valeur": "valider", "texte": "", "source": "chat", "quand": "2026-01-01T00:00:00Z",
            "retours": [{"id": "r1", "t_s": 1.0, "type": "commentaire", "note": "Ok", "portee": "cette-video"}],
            "passages": {"p1": "A"}, "avis": {}, "resolus": [], "retraits": {}
        }
        valider_reponse(rep, carte)


class TestScenes(unittest.TestCase):
    def test_scenes_minimal(self):
        doc = {
            "contrat_scenes": 1,
            "format": "face-camera-demos",
            "derush": "etapes/derush/v1",
            "scenes": [{"id": "s1", "debut": 0, "fin": 10, "fonction": "autre", "intention": "Test", "camera": "visible", "passages": []}],
            "elements": [], "son": []
        }
        valider_structure(doc)

    def test_scenes_mot_temps(self):
        doc = {
            "contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
            "scenes": [{"id": "s1", "debut": {"mot": "Bonjour"}, "fin": 10, "fonction": "autre", "intention": "Test", "camera": "visible", "passages": []}],
            "elements": [], "son": []
        }
        valider_structure(doc)

    def test_scenes_element_motion(self):
        doc = {
            "contrat_scenes": 1, "format": "face-camera-demos", "derush": "etapes/derush/v1",
            "scenes": [{"id": "s1", "debut": 0, "fin": 10, "fonction": "autre", "intention": "Test", "camera": "visible", "passages": []}],
            "elements": [{"id": "e1", "type": "motion", "debut": 0, "fin": 5, "scene": "s1", "module": "mod1"}],
            "son": []
        }
        valider_structure(doc)


class TestRealisation(unittest.TestCase):
    def test_realisation_minimal(self):
        doc = {"parties": [], "passages": [], "zooms": [], "burns": []}
        valider_realisation(doc)

    def test_realisation_partie(self):
        doc = {"parties": [{"id": "P1", "debut_s": 0, "fin_s": 10, "titre": "Partie"}], "passages": [], "zooms": [], "burns": []}
        valider_realisation(doc)


class TestIdees(unittest.TestCase):
    def test_idee_v1_migration(self):
        v1 = {"version": 1, "idees": [{"id": "i1", "titre": "Test", "format": "video", "note": ""}]}
        v2 = migrer(v1)
        self.assertEqual(v2["version"], 2)
        self.assertEqual(v2["idees"][0]["statut"], "idee")
        self.assertIn("source", v2["idees"][0])

    def test_idee_valide(self):
        idee = {"id": "i1", "titre": "Test", "format": "video", "note": "", "statut": "idee",
                "source": {"par": "yannis"}, "creee": "2026-01-01", "rang": 1}
        valider_idee(idee)


class TestTranscription(unittest.TestCase):
    def test_normaliser_scribe(self):
        reponse = {
            "words": [{"text": "Bonjour", "start": 0.1, "end": 0.5, "type": "word", "speaker_id": 0}],
            "text": "Bonjour", "duration_seconds": 1.0, "language_code": "fr"
        }
        norm = normaliser(reponse, "elevenlabs")
        self.assertEqual(norm["service"], "elevenlabs")
        self.assertEqual(len(norm["words"]), 1)


class TestEcritureAtomique(unittest.TestCase):
    def test_ecrire_json_atomique(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "test.json"
            ecrire_json(f, {"a": 1})
            self.assertTrue(f.exists())
            self.assertEqual(json.loads(f.read_text()), {"a": 1})

    def test_projet_creer_et_lire(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Projet.creer(tmp, "Titre", "maslug")
            self.assertTrue((Path(tmp) / "projet.json").exists())
            self.assertTrue((Path(tmp) / "etat.json").exists())
            self.assertEqual(p.projet()["titre"], "Titre")
            self.assertEqual(p.etat()["etapes"], {})


if __name__ == "__main__":
    unittest.main(verbosity=2)