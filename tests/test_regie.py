"""La régie locale : la carte de revue servie, les médias à plages, la réponse écrite une seule fois, Host/Origin."""
import http.client
import json
import threading
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from yi import regie
from yi.montage import revue as R
from yi.projet import Projet

from fabrique import mots_json_de_test, scenes_json_minimal


def appel(url, methode="GET", donnees=None, entetes=None):
    """(code, corps) sans lever d'exception sur les 4xx : c'est ce qu'on veut vérifier."""
    corps = json.dumps(donnees).encode("utf-8") if donnees is not None else None
    requete = Request(url, data=corps, method=methode)
    if corps:
        requete.add_header("Content-Type", "application/json")
    for cle, valeur in (entetes or {}).items():
        requete.add_header(cle, valeur)
    try:
        with urlopen(requete, timeout=10) as reponse:
            return reponse.status, reponse.read()
    except HTTPError as erreur:
        return erreur.code, erreur.read()


class RegieTest(unittest.TestCase):
    def setUp(self):
        self._temp = TemporaryDirectory()
        self.racine = Path(self._temp.name)
        self.projet = Projet.creer(self.racine, "Prise d'essai", "ma-chaine")
        _, relatif = self.projet.nouvelle_version("monter")
        self.passage = self.racine / relatif
        doc = scenes_json_minimal(12.0, derush="etapes/derush/v1", sortie=self.passage / "scenes.json")
        doc["largeur"], doc["hauteur"] = 1080, 1920
        doc["scenes"][0]["texte"] = "Bonjour à tous"
        doc["elements"] = [
            {"id": "e1", "type": "texte", "scene": "s01", "debut": 0.5, "fin": 4.0, "mots": "exacts",
             "sous_titre": True},
            {"id": "e2", "type": "motion", "scene": "s01", "debut": 5.0, "fin": 6.5, "module": "test"},
        ]
        doc["son"] = [{"id": "b1", "type": "bruitage", "fichier": "etapes/monter/v1/apercu.mp4",
                       "debut": 2.0, "fin": 2.5}]
        (self.passage / "scenes.json").write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        (self.passage / "apercu.mp4").write_bytes(b"0123456789abcdef" * 64)
        (self.passage / "porte.json").write_text('{"ok": true}', encoding="utf-8")
        (self.passage / "rapport.json").write_text('{"duree_voix_s": 12.0, "ouverture_s": 1.5}', encoding="utf-8")
        derush = self.racine / "etapes" / "derush" / "v1"
        derush.mkdir(parents=True)
        (derush / "voix.wav").write_bytes(b"RIFF")
        mots_json_de_test([(0.0, 2.0, "L'IA est une révolution"), (2.0, 4.0, "surtout pour les experts")],
                          derush / "mots.json")
        regie.carte_revue(self.projet)      # comme `servir` : la carte est posée avant de répondre aux requêtes
        self.serveur = regie.creer_serveur(self.projet)
        self.notifications = []
        def notifier(projet, carte_id, reponse):
            self.notifications.append((carte_id, reponse))
            return {"envoye": True, "session": "test"}
        self.serveur.notifier = notifier
        self.port = self.serveur.server_address[1]
        self.thread = threading.Thread(target=self.serveur.serve_forever, daemon=True)
        self.thread.start()
        self.url = regie.adresse(self.serveur)

    def tearDown(self):
        self.serveur.shutdown()
        self.serveur.server_close()
        self.thread.join(timeout=5)
        self._temp.cleanup()

    def get(self, chemin, entetes=None):
        return appel(self.url.rstrip("/") + chemin, entetes=entetes)

    def post(self, donnees, entetes=None):
        return appel(self.url.rstrip("/") + "/api/repondre", "POST", donnees, entetes)

    def test_carte_enrichie_pour_la_regie(self):
        carte, relatif = regie.carte_revue(self.projet)
        self.assertEqual(relatif, "etapes/monter/v1")
        revue = carte["revue"]
        self.assertEqual(revue["format"], "9:16")
        self.assertEqual(revue["transcription"], "etapes/derush/v1/mots.json")
        self.assertEqual(revue["duree_s"], 12.0)
        self.assertEqual(revue["scenes"][0]["t_s"], 0)
        self.assertEqual({p["cle"] for p in revue["portees"]}, {"video", "style"})
        self.assertEqual(revue["cadre"], {"largeur": 1080, "hauteur": 1920})
        self.assertEqual(revue["nom_format"], "face-camera-demos")
        self.assertEqual(revue["elements"], [
            {"id": "e1", "type": "texte", "debut": 0.5, "fin": 4.0, "scene": "s01"},
            {"id": "e2", "type": "motion", "debut": 5.0, "fin": 6.5, "scene": "s01"},
        ])
        self.assertEqual(revue["sous_titres"], [
            {"id": "e1", "type": "texte", "debut": 0.5, "fin": 4.0, "scene": "s01", "texte": "Bonjour à tous"},
        ])
        self.assertEqual(revue["motion"], [
            {"id": "e2", "type": "motion", "debut": 5.0, "fin": 6.5, "scene": "s01"},
        ])
        self.assertEqual(revue["son"], [{"id": "b1", "type": "bruitage", "debut": 2.0, "fin": 2.5}])

    def test_api_revue_mots_et_medias(self):
        code, corps = self.get("/api/revue")
        self.assertEqual(code, 200)
        donnees = json.loads(corps)
        self.assertEqual(donnees["medias"]["video"], "/media/etapes/monter/v1/apercu.mp4")
        self.assertEqual(donnees["ouverture_s"], 1.5)
        self.assertEqual(donnees["titre"], "Prise d'essai")
        self.assertGreater(len(donnees["mots"]), 4)
        self.assertEqual(donnees["mots"][0]["texte"], "L'IA")
        self.assertIn("t", donnees["mots"][0])
        self.assertIsNone(donnees["reponse"])
        self.assertEqual(donnees["version"], "v1")
        self.assertEqual(donnees["versions"][0]["id"], "v1")
        self.assertEqual(donnees["versions"][0]["clips"], len(donnees["carte"]["revue"]["scenes"]))
        self.assertIsNone(donnees["versions"][0]["valeur"])

    def test_api_revue_version_demandee(self):
        code, corps = self.get("/api/revue?version=v1")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(corps)["version"], "v1")
        self.assertEqual(self.get("/api/revue?version=v9")[0], 409)

    def test_page_et_script_servis(self):
        code, corps = self.get("/")
        self.assertEqual(code, 200)
        self.assertIn(b"/statique/js/revue.js", corps)
        for module in ("revue", "etat", "api", "lecteur", "timeline", "transcript", "feedback", "sidebar", "format",
                       "toast", "dessin", "options", "fichiers", "evenements"):
            self.assertEqual(self.get(f"/statique/js/{module}.js")[0], 200, module)
        self.assertEqual(self.get("/statique/tiers/tailwind.js")[0], 200)
        self.assertEqual(self.get("/statique/tiers/polices.css")[0], 200)
        self.assertEqual(self.get("/statique/autre.js")[0], 404)
        self.assertEqual(self.get("/statique/%2e%2e/etat.json")[0], 403)

    def test_hote_etranger_refuse(self):
        code, _ = self.get("/api/revue", {"Host": "exemple.evil"})
        self.assertEqual(code, 403)
        code, _ = self.get("/api/revue", {"Host": f"127.0.0.1:{self.port}"})
        self.assertEqual(code, 200)

    def test_origine_etrangere_refusee(self):
        reponse = {"carte": "monter-v1-revue", "valeur": "valider", "retours": []}
        code, _ = self.post(reponse, {"Origin": "http://exemple.evil"})
        self.assertEqual(code, 403)
        code, _ = self.post(reponse, {"Origin": f"http://127.0.0.1:{self.port}"})
        self.assertEqual(code, 200)

    def test_media_avec_plage(self):
        code, corps = self.get("/media/etapes/monter/v1/apercu.mp4", {"Range": "bytes=0-3"})
        self.assertEqual(code, 206)
        self.assertEqual(corps, b"0123")
        code, corps = self.get("/media/etapes/monter/v1/apercu.mp4", {"Range": "bytes=-4"})
        self.assertEqual(code, 206)
        self.assertEqual(corps, b"cdef")          # plage suffixe : les quatre derniers octets
        self.assertEqual(self.get("/media/etapes/monter/v1/apercu.mp4")[0], 200)
        code, _ = self.get("/media/etapes/monter/v1/apercu.mp4", {"Range": "bytes=99999-"})
        self.assertEqual(code, 416)

    def test_media_chemins_et_types_refuses(self):
        self.assertEqual(self.get("/media/../etat.json")[0], 403)
        self.assertEqual(self.get("/media/etat.json")[0], 403)          # le JSON du projet n'est pas un média
        self.assertEqual(self.get("/media/etapes/monter/v1/absent.mp4")[0], 404)

    def test_message_notification_contient_les_retours(self):
        message = regie._texte_notification("monter-v1-revue", {"valeur": "retoucher", "retours": [
            {"type": "sous_titre", "t_s": 2.0, "fin_s": 3.5, "note": "Texte corrigé"},
            {"type": "commentaire", "t_s": 4.0, "note": "Monter les sous-titres"},
        ]})
        self.assertIn("monter-v1-revue", message)
        self.assertIn("Texte corrigé", message)
        self.assertIn("Monter les sous-titres", message)
        self.assertIn("2.00 s → 3.50 s", message)

    def test_reponse_ecrite_une_seule_fois(self):
        retours = [{"id": "r1", "t_s": 3.2, "type": "commentaire", "note": "Trop lent", "portee": "style"}]
        code, corps = self.post({"carte": "monter-v1-revue", "valeur": "retoucher", "texte": "Bien", "retours": retours})
        self.assertEqual(code, 200, corps)
        reponse = json.loads((self.racine / "reponses" / "monter-v1-revue.json").read_text(encoding="utf-8"))
        self.assertEqual(reponse["source"], "regie")
        self.assertEqual(reponse["retours"][0]["portee"], "style")
        self.assertEqual(reponse["valeur"], "retoucher")
        self.assertEqual(self.notifications[0][0], "monter-v1-revue")
        self.assertEqual(json.loads(corps)["notification"], {"envoye": True, "session": "test"})
        code, _ = self.post({"carte": "monter-v1-revue", "valeur": "valider", "retours": []})
        self.assertEqual(code, 409)                                    # jamais deux réponses à la même carte

    def test_retour_sous_titre_accepte(self):
        retours = [{"id": "st1", "t_s": 1.0, "fin_s": 2.5, "type": "sous_titre",
                    "note": "Nouveau sous-titre", "citation": "Ancien", "portee": "video"}]
        code, corps = self.post({"carte": "monter-v1-revue", "valeur": "retoucher", "texte": "", "retours": retours})
        self.assertEqual(code, 200, corps)
        reponse = json.loads((self.racine / "reponses" / "monter-v1-revue.json").read_text(encoding="utf-8"))
        self.assertEqual(reponse["retours"][0]["type"], "sous_titre")
        self.assertEqual(reponse["retours"][0]["note"], "Nouveau sous-titre")
        self.assertEqual(reponse["retours"][0]["citation"], "Ancien")

    def test_dessin_et_image_dans_les_retours(self):
        retours = [
            {"id": "d1", "t_s": 2.0, "type": "dessin", "note": "Ici", "portee": "video",
             "traits": [[[0.1, 0.2], [0.3, 0.4]]], "zone": {"x0": 10, "x1": 30, "y0": 20, "y1": 40}},
            {"id": "i1", "t_s": 3.0, "type": "commentaire", "note": "Prendre cette image", "portee": "video",
             "fichier": "medias/revue/monter-v1-revue/reference.png"},
        ]
        code, corps = self.post({"carte": "monter-v1-revue", "valeur": "retoucher", "retours": retours})
        self.assertEqual(code, 200, corps)
        reponse = json.loads((self.racine / "reponses" / "monter-v1-revue.json").read_text(encoding="utf-8"))
        self.assertEqual(reponse["retours"][0]["traits"], [[[0.1, 0.2], [0.3, 0.4]]])
        self.assertEqual(reponse["retours"][1]["fichier"], "medias/revue/monter-v1-revue/reference.png")

    def test_depot_image_local(self):
        png = b"\x89PNG\r\n\x1a\n" + b"image-de-test"
        requete = Request(self.url + "api/image?carte=monter-v1-revue", data=png, method="POST")
        requete.add_header("Content-Type", "application/octet-stream")
        with urlopen(requete, timeout=10) as reponse:
            donnees = json.loads(reponse.read())
        self.assertTrue(donnees["fichier"].startswith("medias/revue/monter-v1-revue/"))
        self.assertTrue(donnees["fichier"].endswith(".png"))
        self.assertEqual(self.get("/media/" + donnees["fichier"]), (200, png))

        requete = Request(self.url + "api/image?carte=monter-v1-revue", data=b"<svg></svg>", method="POST")
        with self.assertRaises(HTTPError) as refuse:
            urlopen(requete, timeout=10)
        self.assertEqual(refuse.exception.code, 415)
        self.post({"carte": "monter-v1-revue", "valeur": "valider", "retours": []})
        requete = Request(self.url + "api/image?carte=monter-v1-revue", data=png, method="POST")
        with self.assertRaises(HTTPError) as deja:
            urlopen(requete, timeout=10)
        self.assertEqual(deja.exception.code, 409)

    def test_evenements_sse_signale_la_reponse(self):
        connexion = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        connexion.request("GET", "/api/evenements")
        flux = connexion.getresponse()
        self.assertEqual(flux.status, 200)
        self.assertEqual(flux.fp.readline().strip(), b"event: pret")
        while flux.fp.readline().strip():
            pass
        self.post({"carte": "monter-v1-revue", "valeur": "valider", "retours": []})
        evenements = []
        for _ in range(8):
            ligne = flux.fp.readline().strip()
            if ligne.startswith(b"event:"):
                evenements.append(ligne)
            if ligne.startswith(b"data:") and b"reponse" in ligne:
                break
        self.assertIn(b"event: changement", evenements)
        connexion.close()

    def test_reponses_invalides_refusees(self):
        sans_note = [{"id": "r1", "t_s": 1.0, "type": "commentaire", "note": "", "portee": "video"}]
        code, _ = self.post({"carte": "monter-v1-revue", "valeur": "valider", "retours": sans_note})
        self.assertEqual(code, 400)
        sous_titre_vide = [{"id": "st1", "t_s": 1.0, "fin_s": 2.0, "type": "sous_titre", "note": "",
                            "portee": "video"}]
        code, _ = self.post({"carte": "monter-v1-revue", "valeur": "valider", "retours": sous_titre_vide})
        self.assertEqual(code, 400)
        code, _ = self.post({"carte": "monter-v1-revue", "valeur": "n-importe-quoi", "retours": []})
        self.assertEqual(code, 400)
        mauvaise_portee = [{"id": "r1", "t_s": 1.0, "type": "commentaire", "note": "x", "portee": "inconnue"}]
        code, _ = self.post({"carte": "monter-v1-revue", "valeur": "valider", "retours": mauvaise_portee})
        self.assertEqual(code, 400)
        zone_inversee = [{"id": "d1", "t_s": 1.0, "type": "dessin", "note": "", "traits": [[[0, 0], [1, 1]]],
                          "zone": {"x0": 80, "x1": 20, "y0": 0, "y1": 100}}]
        code, _ = self.post({"carte": "monter-v1-revue", "valeur": "valider", "retours": zone_inversee})
        self.assertEqual(code, 400)
        mauvais_fichier = [{"id": "i1", "t_s": 1.0, "type": "commentaire", "note": "x", "fichier": "../secret.png"}]
        code, _ = self.post({"carte": "monter-v1-revue", "valeur": "valider", "retours": mauvais_fichier})
        self.assertEqual(code, 400)
        self.assertFalse((self.racine / "reponses" / "monter-v1-revue.json").exists())

    def test_api_revue_apres_reponse(self):
        self.post({"carte": "monter-v1-revue", "valeur": "valider", "texte": "Vu", "retours": []})
        code, corps = self.get("/api/revue")
        self.assertEqual(code, 200)
        donnees = json.loads(corps)
        self.assertEqual(donnees["reponse"]["valeur"], "valider")
        self.assertEqual(donnees["versions"][0]["valeur"], "valider")


if __name__ == "__main__":
    unittest.main()
