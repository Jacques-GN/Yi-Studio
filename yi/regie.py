"""La régie locale : la revue d'un montage dans le navigateur, sur 127.0.0.1 seulement.

`yi regie <dossier>` sert la carte de revue du passage courant (la pose si besoin, par `montage.revue.poser`) et ouvre
la page : lecteur de l'aperçu, transcript qui suit la lecture, retours au timecode avec leur portée (« Cette vidéo » /
« Le style »), puis « Valider » ou « Retoucher ». La réponse part par `cartes.repondre`, comme une réponse du chat :
`yi monter suivante` et l'apprentissage du style n'ont rien de particulier à faire. `?version=v1` affiche une autre
version déjà revue, en lecture seule si elle a une réponse.

Aucun cadriciel, aucune dépendance : `http.server`, une page HTML et un script. Deux garde-fous, parce qu'une page web
quelconque ne doit pas pouvoir répondre à la place du créateur :
- `Host` doit nommer la boucle locale avec le bon port (sinon 403) — le DNS rebinding est ainsi refusé ;
- `Origin`, quand il est présent, doit être cette même origine (sinon 403), et aucun en-tête CORS n'est jamais émis.

Les médias ne sont servis que depuis le dossier vidéo, par chemin relatif validé (`Projet.chemin`), avec les plages HTTP
qu'exige la lecture vidéo. Une carte n'a qu'une réponse : la seconde tentative reçoit 409, rien n'est réécrit.
"""
import json
import os
import shutil
import subprocess
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from . import cartes
from .contrat import ContratInvalide
from .controles import dossier_passage
from .montage import revue as R
from .montage import scenes as S
from .onde import ErreurOnde, niveaux as niveaux_onde
from .projet import lire_texte
from .transcription import mots as mots_prononces

STATIQUE = Path(__file__).resolve().parent / "regie_statique"
TYPES_MIME = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
              ".js": "text/javascript; charset=utf-8", ".woff2": "font/woff2", ".woff": "font/woff"}
MEDIAS = {".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm", ".m4v": "video/mp4",
          ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp",
          ".wav": "audio/wav", ".mp3": "audio/mpeg"}
HOTES_LOCAUX = {"127.0.0.1", "localhost", "::1", "[::1]"}
MAX_POST_OCTETS = 1_000_000
MAX_IMAGE_OCTETS = 10_000_000


class RevueIntrouvable(ContratInvalide):
    pass


def carte_revue(projet, version=None, poser_si_absente=True):
    """La carte de revue d'une version de `monter` (la courante par défaut), posée si elle n'existe pas encore.
    Rend (carte, passage). Une version passée en paramètre doit déjà avoir sa carte : on ne pose pas de revue sur
    une vieille version."""
    if version is not None:
        if not (version.startswith("v") and version[1:].isdigit()):
            raise RevueIntrouvable(f"version inconnue : {version}")
        relatif = f"etapes/monter/{version}"
        identifiant = f"monter-{version}-revue"
    else:
        relatif = dossier_passage(projet, "monter")
        n = relatif.rsplit("/v", 1)[1]
        identifiant = f"monter-v{n}-revue"
    etat = projet.etat()
    carte = next((c for c in etat["cartes"] if c["id"] == identifiant), None)
    if carte is None and poser_si_absente and version is None:
        R.poser(projet)
        carte = next(c for c in projet.etat()["cartes"] if c["id"] == identifiant)
    if carte is None:
        raise RevueIntrouvable(f"aucune carte de revue pour {relatif}")
    if carte.get("type") != "revue":
        raise RevueIntrouvable(f"{identifiant} n'est pas une revue avec vidéo : rends l'aperçu (`yi monter assembler`)")
    return carte, relatif


def _versions(projet):
    """Les versions du montage qui ont un aperçu et une carte de revue, de la plus récente à la plus ancienne."""
    cartes_connues = {c["id"]: c for c in projet.etat()["cartes"]}
    base = projet.chemin("etapes/monter")
    sorties = []
    for dossier in base.glob("v*"):
        nom = dossier.name
        if not dossier.is_dir() or not nom[1:].isdigit() or not (dossier / "apercu.mp4").is_file():
            continue
        carte = cartes_connues.get(f"monter-{nom}-revue")
        if carte is None:
            continue
        duree = None
        rapport = dossier / "rapport.json"
        if rapport.is_file():
            duree = json.loads(lire_texte(rapport)).get("duree_voix_s")
        clips = 0
        scenes = dossier / "scenes.json"
        if scenes.is_file():
            clips = len(json.loads(lire_texte(scenes)).get("scenes") or [])
        reponse = cartes.lire_reponse(projet, carte["id"])
        sorties.append({"id": nom, "duree_s": duree, "clips": clips, "statut": carte["statut"],
                        "valeur": (reponse or {}).get("valeur")})
    sorties.sort(key=lambda v: int(v["id"][1:]), reverse=True)
    return sorties


def etat_revue(projet, version=None):
    """Tout ce que la page affiche, en un seul document : la carte, sa réponse éventuelle, les mots à suivre, les
    versions du montage. Le contexte (transcript, scènes, format) est recalculé pour la version demandée, même si sa
    carte a été posée avant que ces champs n'existent."""
    carte, relatif = carte_revue(projet, version)
    revue = dict(carte["revue"])
    dossier = projet.chemin(relatif)
    if (dossier / "scenes.json").is_file():
        revue.update(R.contexte(projet, S.lire(dossier / "scenes.json"), dossier))
    if not revue.get("video") and (dossier / "apercu.mp4").is_file():
        revue["video"] = f"{relatif}/apercu.mp4"
    carte = {**carte, "revue": revue}
    mots = []
    if revue.get("transcription"):
        canonique = json.loads(lire_texte(projet.chemin(revue["transcription"])))
        mots = [{"t": m["start"], "fin": m.get("end") or m["start"], "texte": str(m["text"])}
                for m in mots_prononces(canonique)]
    ouverture_s = 0.0
    rapport = dossier / "rapport.json"
    if rapport.is_file():   # une ouverture décale les timecodes de l'aperçu par rapport à l'horloge de la voix
        ouverture_s = float(json.loads(lire_texte(rapport)).get("ouverture_s") or 0.0)
    return {"carte": carte, "passage": relatif, "version": relatif.rsplit("/", 1)[1],
            "titre": projet.projet().get("titre", ""), "versions": _versions(projet),
            "reponse": cartes.lire_reponse(projet, carte["id"]), "mots": mots, "ouverture_s": ouverture_s,
            "medias": {cle: f"/media/{revue[cle]}" for cle in ("video", "affiche") if revue.get(cle)}}


def repondre(projet, carte_id, donnees):
    """La réponse de la régie, validée et écrite une seule fois par le contrat des cartes."""
    valeur = donnees.get("valeur")
    if not isinstance(valeur, str):
        raise ContratInvalide("réponse : `valeur` est obligatoire")
    texte = donnees.get("texte") or ""
    if not isinstance(texte, str):
        raise ContratInvalide("réponse : `texte` doit être un texte")
    retours = donnees.get("retours") or []
    if not isinstance(retours, list):
        raise ContratInvalide("réponse : `retours` doit être une liste")
    return cartes.repondre(projet, carte_id, valeur, texte, source="regie", complements={"retours": retours})


def _cli_opencode():
    """Le CLI qui sait parler au service OpenCode local, sans dépendre du raccourci npm parfois cassé sous Windows."""
    configure = os.environ.get("OPENCODE_CLI")
    if configure and Path(configure).expanduser().is_file():
        return str(Path(configure).expanduser())
    trouve = shutil.which("opencode-cli")
    if trouve:
        return trouve
    appdata = os.environ.get("APPDATA")
    if appdata:   # le CLI Desktop sait retrouver le service et son auth ; le raccourci npm peut être cassé
        candidats = list((Path(appdata) / "ai.opencode.desktop" / "cli").glob("*/opencode-cli.exe"))
        candidats.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        if candidats:
            return str(candidats[0])
    return shutil.which("opencode")


def _texte_notification(carte_id, reponse):
    retours = reponse.get("retours") or []
    lignes = []
    for retour in retours:
        debut, fin = retour.get("t_s"), retour.get("fin_s")
        timecode = f"{debut:.2f} s" if isinstance(debut, (int, float)) else "?"
        if isinstance(fin, (int, float)):
            timecode += f" → {fin:.2f} s"
        detail = retour.get("note") or retour.get("citation") or retour.get("type", "retour")
        lignes.append(f"- [{retour.get('type', 'commentaire')} · {timecode}] {detail}")
    return (f"La revue {carte_id} vient d'être répondue : {reponse.get('valeur')}. "
            f"{len(retours)} retour(s) sont enregistrés dans le dossier vidéo.\n" + "\n".join(lignes) +
            "\nLis ces retouches et applique-les à la version suivante du montage, puis rends-la à revoir.")


def avertir_assistant(projet, carte_id, reponse):
    """Prévient la session OpenCode associée à la régie. L'échec ne remet jamais la réponse en cause."""
    session = os.environ.get("YI_OPENCODE_SESSION") or os.environ.get("OPENCODE_SESSION_ID")
    if not session:
        return {"envoye": False, "raison": "aucune session OpenCode associée à la régie"}
    cli = _cli_opencode()
    if not cli:
        return {"envoye": False, "raison": "CLI OpenCode introuvable"}
    message = _texte_notification(carte_id, reponse) + f"\nDossier vidéo : {projet.racine}"
    corps = json.dumps({"text": message, "resume": True}, ensure_ascii=False)
    try:
        resultat = subprocess.run([cli, "api", "post", f"/api/session/{session}/synthetic", "--data", corps],
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=10)
    except (OSError, subprocess.TimeoutExpired) as erreur:
        return {"envoye": False, "raison": str(erreur)}
    if resultat.returncode != 0:
        return {"envoye": False, "raison": (resultat.stderr or resultat.stdout).strip()[-300:]}
    return {"envoye": True, "session": session}


def _hote_sans_port(hote):
    return hote.rsplit(":", 1)[0].strip("[]") if hote.count(":") == 1 else hote.strip("[]")


def creer_serveur(projet, port=0):
    """Un serveur de régie sur la boucle locale. `port=0` : le système choisit un port libre (jamais de conflit)."""

    class Regie(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        server_version = "YiRegie/1"

        # ---------- plomberie ----------

        def log_message(self, format_, *args):   # pas de journal des requêtes : la CLI parle, pas le serveur
            pass

        def handle_one_request(self):
            """Un navigateur qui ferme un onglet coupe parfois une connexion avant la réponse : ce n'est pas une
            erreur de la régie, et cela ne doit pas remplir le terminal de tracebacks."""
            try:
                super().handle_one_request()
            except ConnectionError:
                self.close_connection = True

        def _autorise(self):
            """Host de boucle locale avec le bon port, et Origin de même origine s'il est là. Sinon 403."""
            hote = self.headers.get("Host", "")
            nom, _, port = hote.rpartition(":")
            if _hote_sans_port(nom) not in HOTES_LOCAUX or port != str(self.server.server_address[1]):
                self._json(403, {"erreur": "hôte refusé : la régie ne répond que sur sa propre adresse locale"})
                return False
            origine = self.headers.get("Origin")
            if origine and urlparse(origine).netloc != hote:
                self._json(403, {"erreur": "origine refusée : une autre page ne peut pas répondre à ta place"})
                return False
            return True

        def _octets(self, code, corps, mime, taille=None, extra=None):
            self.send_response(code)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(corps) if taille is None else taille))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            for cle, valeur in (extra or {}).items():
                self.send_header(cle, valeur)
            self.end_headers()
            if self.command != "HEAD" and corps:
                self.wfile.write(corps)

        def _json(self, code, donnees):
            self._octets(code, json.dumps(donnees, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def _texte(self, code, message):
            self._octets(code, message.encode("utf-8"), "text/plain; charset=utf-8")

        def _statique(self, relatif):
            """Un fichier de la page (HTML, script, Tailwind, polices), borné au dossier `regie_statique`."""
            base = STATIQUE.resolve()
            fichier = (base / relatif).resolve()
            if fichier != base and base not in fichier.parents:
                self._json(403, {"erreur": "chemin refusé : la page ne sort pas de son dossier"})
                return
            mime = TYPES_MIME.get(fichier.suffix.lower())
            if mime is None:
                self._json(403, {"erreur": "ce type de fichier n'est pas servi par la régie"})
                return
            if not fichier.is_file():
                self._texte(404, f"introuvable : {relatif}")
                return
            self._octets(200, fichier.read_bytes(), mime)

        # ---------- routes ----------

        def do_GET(self):
            if not self._autorise():
                return
            url = urlparse(self.path)
            chemin = unquote(url.path)
            if chemin == "/":
                self._octets(200, (STATIQUE / "revue.html").read_bytes(), TYPES_MIME[".html"])
            elif chemin.startswith("/statique/"):
                self._statique(chemin[len("/statique/"):])
            elif chemin == "/api/revue":
                version = parse_qs(url.query).get("version", [None])[0] or None
                try:
                    self._json(200, etat_revue(self.server.projet, version))
                except (ContratInvalide, FileNotFoundError) as erreur:
                    self._json(409, {"erreur": str(erreur)})
            elif chemin == "/api/evenements":
                self._evenements(parse_qs(url.query).get("version", [None])[0] or None)
            elif chemin == "/api/onde":
                self._onde(parse_qs(url.query).get("version", [None])[0] or None)
            elif chemin.startswith("/media/"):
                self._media(chemin[len("/media/"):])
            else:
                self._texte(404, "introuvable")

        def do_HEAD(self):
            self.do_GET()

        def do_POST(self):
            if not self._autorise():
                return
            url = urlparse(self.path)
            chemin = unquote(url.path)
            if chemin == "/api/image":
                self._image(parse_qs(url.query).get("carte", [""])[0])
                return
            if chemin != "/api/repondre":
                self._texte(404, "introuvable")
                return
            try:
                taille = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                self._json(400, {"erreur": "Content-Length illisible"})
                return
            if not 0 < taille <= MAX_POST_OCTETS:
                self._json(413, {"erreur": "corps de requête vide ou trop grand"})
                return
            try:
                donnees = json.loads(self.rfile.read(taille).decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError) as erreur:
                self._json(400, {"erreur": f"JSON illisible : {erreur}"})
                return
            try:
                if not isinstance(donnees, dict):
                    raise ContratInvalide("la réponse doit être un objet")
                reponse = repondre(self.server.projet, donnees.get("carte"), donnees)
            except cartes.DejaRepondue as erreur:
                self._json(409, {"erreur": str(erreur)})
            except (ContratInvalide, FileNotFoundError) as erreur:
                self._json(400, {"erreur": str(erreur)})
            else:
                try:
                    notification = self.server.notifier(self.server.projet, donnees.get("carte"), reponse)
                except Exception as erreur:   # la réponse est déjà écrite : une notification ne doit jamais la perdre
                    notification = {"envoye": False, "raison": str(erreur)}
                self._json(200, {"ok": True, "reponse": reponse, "notification": notification})

        # ---------- médias, avec plages pour la lecture vidéo ----------

        def _evenements(self, version):
            """SSE local : signale seulement qu'un fichier de la revue a changé ; le navigateur décide quoi recharger."""
            try:
                carte, relatif = carte_revue(self.server.projet, version)
            except (ContratInvalide, FileNotFoundError) as erreur:
                self._json(409, {"erreur": str(erreur)})
                return
            projet = self.server.projet
            dossier = projet.chemin(relatif)
            surveilles = {"reponse": projet.racine / "reponses" / f"{carte['id']}.json",
                          "plan": dossier / "scenes.json", "rendu": dossier / "apercu.mp4",
                          "rapport": dossier / "rapport.json", "versions": projet.racine / "etat.json"}

            def signatures():
                valeurs = {}
                for nom, fichier in surveilles.items():
                    try:
                        statut = fichier.stat()
                        valeurs[nom] = (statut.st_mtime_ns, statut.st_size)
                    except FileNotFoundError:
                        valeurs[nom] = None
                return valeurs

            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Accel-Buffering", "no")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            if self.command == "HEAD":
                return

            def evenement(nom, donnees):
                corps = f"event: {nom}\ndata: {json.dumps(donnees, ensure_ascii=False)}\n\n".encode("utf-8")
                self.wfile.write(corps)
                self.wfile.flush()

            try:
                precedent = signatures()
                evenement("pret", {"version": relatif.rsplit("/", 1)[1]})
                debut = time.monotonic()
                while time.monotonic() - debut < 300:
                    time.sleep(1)
                    courant = signatures()
                    changes = [nom for nom in surveilles if courant[nom] != precedent[nom]]
                    if changes:
                        evenement("changement", {"fichiers": changes})
                    precedent = courant
                    if int(time.monotonic() - debut) % 15 == 0:
                        self.wfile.write(b": revue locale\n\n")
                        self.wfile.flush()
            except ConnectionError:
                pass

        def _image(self, carte_id):
            """Une image de référence déposée dans la revue : type vérifié sur les octets, nom choisi par le serveur."""
            try:
                taille = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                self._json(400, {"erreur": "Content-Length illisible"})
                return
            if not 0 < taille <= MAX_IMAGE_OCTETS:
                self._json(413, {"erreur": "image vide ou supérieure à 10 Mo"})
                return
            projet = self.server.projet
            carte = next((c for c in projet.etat()["cartes"] if c["id"] == carte_id and c.get("type") == "revue"), None)
            if carte is None:
                self._json(404, {"erreur": "carte de revue inconnue"})
                return
            if cartes.lire_reponse(projet, carte_id):
                self._json(409, {"erreur": "cette revue a déjà une réponse"})
                return
            corps = self.rfile.read(taille)
            if corps.startswith(b"\x89PNG\r\n\x1a\n"):
                extension = ".png"
            elif corps.startswith(b"\xff\xd8\xff"):
                extension = ".jpg"
            elif corps.startswith(b"RIFF") and corps[8:12] == b"WEBP":
                extension = ".webp"
            else:
                self._json(415, {"erreur": "image PNG, JPEG ou WebP seulement (jamais de SVG)"})
                return
            relatif = f"medias/revue/{carte_id}/{uuid.uuid4().hex}{extension}"
            fichier = projet.chemin(relatif)
            fichier.parent.mkdir(parents=True, exist_ok=True)
            partiel = fichier.with_suffix(fichier.suffix + ".part")
            try:
                partiel.write_bytes(corps)
                os.replace(partiel, fichier)
            finally:
                if partiel.exists():
                    partiel.unlink()
            self._json(200, {"fichier": relatif, "url": f"/media/{relatif}"})

        def _onde(self, version):
            """Le vrai niveau du mix de l'aperçu, calculé une fois par version de fichier sur ce serveur."""
            try:
                carte, relatif = carte_revue(self.server.projet, version)
                dossier = self.server.projet.chemin(relatif)
                video = carte["revue"].get("video") or f"{relatif}/apercu.mp4"
                fichier = self.server.projet.chemin(video)
                ouverture = 0.0
                rapport = dossier / "rapport.json"
                if rapport.is_file():
                    ouverture = float(json.loads(lire_texte(rapport)).get("ouverture_s") or 0.0)
                statut = fichier.stat()
                cle = (str(fichier), statut.st_size, statut.st_mtime_ns, ouverture)
                if cle not in self.server.ondes:
                    self.server.ondes[cle] = niveaux_onde(fichier, ouverture)
                self._json(200, self.server.ondes[cle])
            except (ContratInvalide, FileNotFoundError, ErreurOnde, ValueError) as erreur:
                self._json(409, {"erreur": str(erreur)})

        def _media(self, relatif):
            try:
                fichier = self.server.projet.chemin(relatif)
            except ContratInvalide as erreur:
                self._json(403, {"erreur": str(erreur)})
                return
            mime = MEDIAS.get(fichier.suffix.lower())
            if mime is None:
                self._json(403, {"erreur": "ce type de fichier n'est pas servi par la régie"})
                return
            if not fichier.is_file():
                self._texte(404, f"introuvable : {relatif}")
                return
            total = fichier.stat().st_size
            debut, fin = 0, total - 1
            plage = self.headers.get("Range", "")
            if plage.startswith("bytes="):   # une seule plage, comme en envoie le lecteur vidéo du navigateur
                try:
                    a, _, b = plage[6:].partition("-")
                    if a:
                        debut, fin = int(a), (min(int(b), total - 1) if b else total - 1)
                    else:            # plage suffixe « bytes=-500 » : les 500 derniers octets
                        debut, fin = max(0, total - int(b or 0)), total - 1
                except ValueError:
                    self._json(400, {"erreur": "plage mal formée"})
                    return
                if debut > fin or debut >= total:
                    self._octets(416, b"", mime, 0, {"Content-Range": f"bytes */{total}"})
                    return
            with fichier.open("rb") as f:
                f.seek(debut)
                corps = f.read(fin - debut + 1)
            extra = {"Accept-Ranges": "bytes"}
            if plage:
                extra["Content-Range"] = f"bytes {debut}-{fin}/{total}"
            self._octets(206 if plage else 200, corps, mime, extra=extra)

    serveur = ThreadingHTTPServer(("127.0.0.1", port), Regie)
    serveur.projet = projet
    serveur.ondes = {}
    serveur.notifier = avertir_assistant
    serveur.daemon_threads = True
    return serveur


def adresse(serveur):
    return f"http://127.0.0.1:{serveur.server_address[1]}/"


def servir(projet, port=0, ouvrir=True):
    """Sert la revue jusqu'à Ctrl+C. Renvoie l'adresse si le serveur s'arrête."""
    _, relatif = carte_revue(projet)       # la carte est posée avant d'ouvrir, pour ne pas servir une page vide
    serveur = creer_serveur(projet, port)
    url = adresse(serveur)
    print(f"régie sur {url} — la revue du montage {relatif}. Ctrl+C pour arrêter.")
    if ouvrir:
        webbrowser.open(url)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        serveur.server_close()
    return url
