"""Un passage de dérush dans `etapes/derush/v<N>/` : analyser, proposer, appliquer, contrôler.

    analyser   ouvre le passage, transcrit chaque rush, analyse la voix, écrit transcript.txt et candidats.json
    proposer   valide retraits.json (écrit par l'assistant), écrit propositions.md, fait la finition sans aucun retrait
               (l'aperçu sans silences) et pose la carte de revue : retraits sur la barre, gardés ou rejetés un par un
    appliquer  refuse tant que la carte n'est pas validée ; pose les coupes gardées, resserre les jointures, rend la voix
    controler  retranscrit la voix livrée, la mesure et écrit la porte

Fichiers du passage :
    analyse.json        rushes (chemin relatif au dossier vidéo, décalage sur la ligne globale, durée, cadence), script
    transcript.txt      le transcript indexé que l'assistant juge ; candidats.json, les repères évidents
    retraits.json       les retraits de l'assistant ; propositions.json / .md, ce qui a été montré au créateur
    apercu/             l'aperçu que juge le créateur : finition faite, aucun retrait de mots (apercu.mp4, apercu.json)
    revue-mots.json     la transcription mot à mot que montre la carte de revue, sur l'horloge de l'aperçu
    decisions.json      retraits appliqués, morceaux gardés (ligne globale), sourdines, journal, jointures
    voix.wav            la voix livrée (l'image se coupe à la demande dans les rushes, d'après plan.json)
    plan.json           les segments gardés par rush, pour replacer l'image dans l'outil de montage de ton choix
    mots.json           la lecture neuve de la voix livrée, format canonique, horloge de la sortie
    controle.json       le détail des mesures ; porte.json, la porte
"""
import hashlib
import json
import os
import platform
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

from .. import controles, transcription
from ..cartes import lire_reponse, poser, retirer
from ..contrat import ContratInvalide
from ..media import champ_ffprobe, executer, extraire_voix, sonder, verrou_lourd
from ..projet import Projet, ecrire_json, maintenant
from ..reglages import charger
from . import acoustique as ac
from . import editorial, forme_onde, rendu, signal
from .controle import Correspondance, evaluer
from .palmier import DerushPalmier
from .pose import Acoustique, boucle, simuler
from .resserrage import resserrer

ETAPE = "derush"
VALIDER, RETOUCHER = "valider", "retoucher"
# Ce que tout navigateur sait lire tel quel dans la carte de revue ; le reste (HEVC 10 bits d'un DJI ou d'un iPhone,
# ProRes…) passe par une image légère, faite une seule fois.
IMAGES_LISIBLES = {("h264", "yuv420p"), ("h264", "yuvj420p")}
SONS_LISIBLES = {".mp3", ".m4a", ".aac", ".wav", ".ogg", ".flac", ".mp4"}
HAUTEUR_VUE = 540


class PassageInvalide(ContratInvalide):
    pass


def methode_du_passage(r, transcriptions_importees=False):
    """M5 (Palmier, puis zéro silence sur la forme d'onde) dès que Palmier répond ; M4 sinon, ou si le réglage le dit."""
    voulu = str(r.get("methode", "auto")).upper()
    if voulu == "M4" or transcriptions_importees:
        return "M4"
    if DerushPalmier.disponible():
        return "M5"
    if voulu == "M5":
        raise PassageInvalide("la méthode M5 demande Palmier Pro ouvert sur cet ordinateur : ouvre l'app, puis relance")
    return "M4"


def _fins_sur_le_son(mots, x, r):
    """Palmier ne donne que le début des mots : chacun finit à son dernier son avant le mot suivant."""
    db = forme_onde.niveaux(x)
    son = db > r["forme_onde_seuil_db"]
    for w in mots:
        i0, i1 = int(w["start"] / forme_onde.HOP), int(w["end"] / forme_onde.HOP)
        k = np.flatnonzero(son[i0:i1 + 1])
        if len(k):
            w["end"] = round(max(w["start"] + 0.04, (i0 + k[-1]) * forme_onde.HOP + forme_onde.FEN / 2), 3)


def _lire(chemin):
    return json.loads(Path(chemin).read_text(encoding="utf-8"))


def _empreinte(donnees):
    return hashlib.sha256(json.dumps(donnees, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def images_horodatees(fichier, debut, nombre, reglages=None):
    """Les `nombre` images du fichier à partir de `debut` (temps du conteneur), avec leur horodatage réel.

    Lecture sans duplication (`-fps_mode passthrough`) et horodatages d'origine (`-copyts`) : sur un rush à cadence
    irrégulière, ou dont l'image démarre après le son, chaque image garde l'instant où elle s'affiche vraiment."""
    # Les horodatages sont lus sur les images écrites elles-mêmes (matroska, à la milliseconde) : showinfo,
    # placé avant la sortie, voit passer une image de plus que `-frames:v` n'en écrit depuis ffmpeg 9.
    with tempfile.TemporaryDirectory() as dossier:
        images_mkv, brut = Path(dossier) / "images.mkv", Path(dossier) / "images.gray"
        executer(["ffmpeg", "-y", "-copyts", "-ss", f"{max(0.0, debut):.4f}", "-i", str(fichier),
                  "-frames:v", str(nombre), "-an", "-fps_mode", "passthrough", "-vf",
                  "scale=160:90,format=gray", "-c:v", "ffv1", "-f", "matroska", str(images_mkv)], reglages)
        temps = executer(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "frame=pts_time",
                          "-of", "csv=p=0", str(images_mkv)], reglages).stdout.split()
        executer(["ffmpeg", "-y", "-i", str(images_mkv), "-fps_mode", "passthrough", "-f", "rawvideo", str(brut)], reglages)
        images = np.fromfile(brut, dtype=np.uint8).reshape(-1, 90 * 160).astype(np.float32)
    horodatages = [float(t.strip(",")) for t in temps if t.strip(",") not in ("", "N/A")]
    if len(horodatages) != len(images):
        raise ValueError(f"{fichier} : {len(images)} images lues pour {len(horodatages)} horodatages")
    return list(zip(horodatages, images))


def depart_son(fichier, reglages=None):
    """L'instant du conteneur où commence le son : le temps des mots est compté depuis ce départ."""
    sortie = executer(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=start_time",
                       "-of", "csv=p=0", str(fichier)], reglages).stdout
    try:
        return float(champ_ffprobe(sortie))
    except ValueError:
        return 0.0


def ecarts_synchro(sortie, segments, source, ips, reglages=None, points=6, net=0.5):
    """Écart réel (s) entre l'image livrée et l'instant du son attendu, à quelques milieux de morceaux.

    L'image livrée au milieu d'un segment est retrouvée parmi les images du rush voisines de l'instant attendu ;
    l'écart est l'horodatage de l'image retrouvée moins cet instant (positif : image en avance sur le son). Un point
    où l'image bouge trop peu pour départager deux images voisines (différence d'erreur < `net`) est ignoré.
    `source` rend le chemin d'un rush à partir du chemin relatif écrit dans le segment."""
    segs = [s for s in segments if s["fin"] - s["debut"] > 1.0]
    candidats = [segs[int(i)] for i in np.linspace(0, len(segs) - 1, min(4 * points, len(segs)))] if segs else []
    departs, ecarts = {}, []
    for s in candidats:
        chemin = source(s["source"])
        if chemin not in departs:
            departs[chemin] = depart_son(chemin, reglages)
        livree = images_horodatees(sortie, s["sortie_debut"] + (s["fin"] - s["debut"]) / 2, 1, reglages)
        if not livree:
            continue
        t_sortie, ref = livree[0]
        attendu = s["debut"] + (t_sortie - s["sortie_debut"]) + departs[chemin]
        voisines = images_horodatees(chemin, attendu - 0.35, int(0.7 * ips) + 4, reglages)
        erreurs = sorted((float(np.abs(ref - img).mean()), t) for t, img in voisines)
        if len(erreurs) < 2 or erreurs[1][0] - erreurs[0][0] < net:
            continue
        ecarts.append(erreurs[0][1] - attendu)
        if len(ecarts) == points:
            break
    return ecarts


def image_lisible(fichier, reglages=None):
    """Vrai si l'image du fichier se lit dans tout navigateur (H.264 8 bits) : la carte de revue peut lire le rush."""
    sortie = executer(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,pix_fmt",
                       "-of", "csv=p=0", str(fichier)], reglages).stdout.strip().splitlines()
    codec, _, pixels = (sortie[0] if sortie else "").partition(",")
    return (codec.strip(), pixels.strip()) in IMAGES_LISIBLES


_MATERIEL = {}


def _encodeur_vue(reglages=None):
    """H.264 matériel sur un Mac (une image légère de 17 minutes en moins d'une minute et demie), libx264 sinon."""
    if "vt" not in _MATERIEL:
        _MATERIEL["vt"] = platform.system() == "Darwin" and re.search(
            r"\sh264_videotoolbox\s", executer(["ffmpeg", "-encoders"], reglages).stdout) is not None
    if _MATERIEL["vt"]:
        return ["-c:v", "h264_videotoolbox", "-allow_sw", "1", "-b:v", "1500k"]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "28"]


def rendre_vue(source, sortie, reglages=None):
    """L'image légère d'un rush pour la carte de revue : H.264 en 540 lignes, son AAC, mêmes temps que le rush."""
    sortie = Path(sortie)
    provisoire = sortie.with_name(f".{sortie.stem}.part.mp4")
    accel = ["-hwaccel", "videotoolbox"] if platform.system() == "Darwin" else []
    executer(["ffmpeg", "-y", *accel, "-i", str(source), "-map", "0:v:0", "-map", "0:a:0?", "-dn", "-map_metadata", "-1",
              "-vf", f"scale=-2:{HAUTEUR_VUE},format=yuv420p", *_encodeur_vue(reglages), "-c:a", "aac", "-b:a", "128k",
              "-movflags", "+faststart", str(provisoire)], reglages)
    os.replace(provisoire, sortie)
    return sortie


class Passage:
    def __init__(self, projet, relatif, reglages=None):
        self.projet, self.relatif = projet, relatif
        self.dossier = projet.chemin(relatif)
        self.travail = self.dossier / "travail"
        self.reglages = reglages if reglages is not None else charger(depart=projet.racine)
        self.r = self.reglages["derush"]

    @classmethod
    def courant(cls, dossier, reglages=None):
        projet = Projet(dossier)
        return cls(projet, controles.dossier_passage(projet, ETAPE), reglages)

    def fichier(self, nom):
        return self.dossier / nom

    def rel(self, nom):
        return f"{self.relatif}/{nom}"

    def version(self):
        return int(self.relatif.rsplit("/v", 1)[1])

    # ------------------------------------------------------------------ analyser

    @classmethod
    def analyser(cls, dossier, rushes, script=None, termes=(), transcriptions=(), reglages=None):
        projet = Projet(dossier)
        r = reglages if reglages is not None else charger(depart=projet.racine)
        sources = []
        for rush in rushes:
            absolu = Path(rush).expanduser()
            absolu = (absolu if absolu.is_absolute() else projet.racine / absolu).resolve()
            try:
                relatif = absolu.relative_to(projet.racine).as_posix()
            except ValueError:
                raise PassageInvalide(f"le rush {rush} doit être dans le dossier vidéo (copie-le dans rushes/)") from None
            if not projet.chemin(relatif).is_file():
                raise FileNotFoundError(f"rush introuvable : {relatif}")
            sources.append(relatif)
        if not sources:
            raise PassageInvalide("au moins un rush est attendu")
        if transcriptions and len(transcriptions) != len(sources):
            raise PassageInvalide("une transcription par rush, dans le même ordre")
        if script and not projet.chemin(script).is_file():
            raise FileNotFoundError(f"script introuvable : {script}")
        methode = methode_du_passage(r["derush"], bool(transcriptions))
        if methode == "M4" and not transcriptions:
            # jamais de passage ouvert sans service de transcription : l'étape resterait « en cours » pour toujours
            transcription.service_disponible(r["transcription"]["service"])
        _, relatif = projet.nouvelle_version(ETAPE)
        passage = cls(projet, relatif, r)
        try:
            passage._analyser(sources, script, list(termes), list(transcriptions), methode)
        except Exception as erreur:
            projet.etape(ETAPE, "erreur", f"analyse impossible : {erreur}")
            raise
        return passage

    def _transcrire(self, k, flac, termes, importee):
        sortie = self.travail / f"r{k}.mots.json"
        if importee:
            brut = _lire(importee)
            canonique = brut if brut.get("service") else transcription.normaliser(brut, "import")
            decal = float(brut.get("_t0") or 0.0)
            for w in canonique["words"]:
                for cle in ("start", "end"):
                    if w.get(cle) is not None:
                        w[cle] = round(w[cle] + decal, 3)
            ecrire_json(sortie, canonique)
            return canonique
        # une transcription déjà payée dans un passage précédent, sur le même son, est reprise
        for ancien in sorted(self.dossier.parent.glob(f"v*/travail/r{k}.mots.json")):
            if ancien.parent != self.travail and not sortie.exists():
                shutil.copyfile(ancien, sortie)
        canonique = transcription.transcrire(flac, sortie, termes, self.reglages)
        return canonique

    def _seconde_lecture(self, k, flac, termes):
        """M5 : la lecture whisper du rush (gratuite, sur l'ordinateur), qui protège les mots que Palmier saute.

        Reprise d'un passage précédent quand le son est le même. Sans whisper, la finition se fie à Palmier seul."""
        sortie = self.travail / f"r{k}.whisper.json"
        for ancien in sorted(self.dossier.parent.glob(f"v*/travail/r{k}.*.json")):
            if sortie.exists() or ancien.parent == self.travail or not ancien.name.endswith((".whisper.json", ".mots.json")):
                continue
            try:
                if _lire(ancien).get("service") == "whisper":
                    shutil.copyfile(ancien, sortie)
            except (ValueError, OSError):
                continue
        r = dict(self.reglages, transcription=dict(self.reglages["transcription"], service="whisper"))
        try:
            return transcription.transcrire(flac, sortie, termes, r)
        except (transcription.CleManquante, transcription.ErreurTranscription):
            return None

    def _ecoute_globale(self, analyse, mots=None):
        """Tout ce que l'une ou l'autre lecture a pris pour un mot, sur la ligne globale : [(debut, fin)]."""
        spans = [(w["start"], w["end"]) for w in (mots if mots is not None else self.mots()) if w["type"] == "word"]
        for k, rush in enumerate(analyse["rushes"]):
            f = self.travail / f"r{k}.whisper.json"
            if f.is_file():
                d = rush["decalage_s"]
                spans += [(w["start"] + d, (w.get("end") or w["start"]) + d) for w in _lire(f).get("words", [])
                          if w.get("type") == "word" and w.get("start") is not None]
        return sorted(spans)

    def _analyser(self, sources, script, termes, transcriptions, methode="M4"):
        self.travail.mkdir(parents=True, exist_ok=True)
        r = self.r
        rushes, decalage = [], 0.0
        infos_rushes = []
        for k, relatif in enumerate(sources):
            infos = sonder(self.projet.chemin(relatif), self.reglages)
            if infos["audio"] is None:
                raise PassageInvalide(f"{relatif} n'a pas de son")
            infos_rushes.append(infos)
        palmier = None
        if methode == "M5":
            # Palmier transcrit la timeline brute : ses indices de mots sont ceux que recevra remove_words
            ips = next(((i["video"] or {}).get("ips") for i in infos_rushes if (i["video"] or {}).get("ips")), 30)
            palmier = DerushPalmier(self)
            palmier.preparer([{"chemin": c} for c in sources], ips)
            par_rush = palmier.transcrire()
        for k, relatif in enumerate(sources):
            absolu, infos = self.projet.chemin(relatif), infos_rushes[k]
            flac = extraire_voix(absolu, self.travail / f"r{k}.flac", self.reglages)
            rushes.append({"chemin": relatif, "flac": f"travail/r{k}.flac", "decalage_s": decalage,
                           "duree_s": None, "ips": (infos["video"] or {}).get("ips") or None,
                           "video": infos["video"] is not None})
            if palmier is not None:
                self._seconde_lecture(k, flac, termes)
                canonique = {"words": par_rush.get(k, []), "service": "palmier", "language_code": "fr",
                             "text": " ".join(w["text"] for w in par_rush.get(k, [])),
                             "source": palmier.m.get("source")}
                ecrire_json(self.travail / f"r{k}.mots.json", canonique)
            else:
                canonique = self._transcrire(k, flac, termes, transcriptions[k] if transcriptions else None)
            rushes[-1]["service"] = canonique.get("service")
            with verrou_lourd(self.reglages):
                x = signal.lire(flac, self.reglages)
                duree = len(x) / ac.SR
                rushes[-1]["duree_s"] = round(duree, 4)
                p, meta = ac.analyser(x, ac.Juge.creer())
            np.savez_compressed(self.travail / f"r{k}.acoustique.npz", **p)
            ecrire_json(self.travail / f"r{k}.acoustique.json", meta)
            decalage = float(np.ceil((decalage + duree + r["ecart_rushes_s"]) / 0.05) * 0.05)
        A_meta = self._assembler(rushes)
        mots = self._mots_globaux(rushes, A_meta, methode)
        analyse = {"methode": methode, "quand": maintenant(), "rushes": rushes, "script": script,
                   "juge_silero": ac.Juge.creer() is not None, "mots": len([w for w in mots if w["type"] == "word"])}
        ecrire_json(self.fichier("analyse.json"), analyse)
        (self.fichier("transcript.txt")).write_text(editorial.transcript_indexe(mots), encoding="utf-8")
        ecrire_json(self.fichier("candidats.json"), editorial.candidats(mots, r["redite_fenetre_mots"]))
        for k, rush in enumerate(rushes):   # l'image que lira la carte de revue, prête avant `proposer`
            self.vue(k, rush)
        self.projet.journal("derush", action="analyser", passage=self.relatif, rushes=len(rushes), mots=analyse["mots"])

    def _assembler(self, rushes):
        """Profils de tous les rushes sur la ligne globale ; l'écart entre deux rushes est un bruit fort, jamais du calme."""
        metas = [_lire(self.travail / f"r{k}.acoustique.json") for k in range(len(rushes))]
        fond = float(np.median([m["fond"] for m in metas]))
        faig = float(np.median([m["fond_aigus"] for m in metas]))
        duree = rushes[-1]["decalage_s"] + rushes[-1]["duree_s"]
        n = int(duree / ac.PAS) + 10
        g = {cle: np.full(n, (faig if cle == "aig" else fond) + 40, np.float32) for cle in ("tot", "bas", "haut", "aig")}
        g["per"] = np.zeros(n, np.float32)
        ilots, evs = [], []
        for k, (rush, m) in enumerate(zip(rushes, metas)):
            z = np.load(self.travail / f"r{k}.acoustique.npz")
            k0 = int(round(rush["decalage_s"] / ac.PAS))
            for cle in g:
                v = z[cle]
                g[cle][k0:k0 + len(v)] = v[:max(0, n - k0)]
            d = rush["decalage_s"]
            ilots += [dict(x, a=round(x["a"] + d, 3), b=round(x["b"] + d, 3)) for x in m["ilots"]]
            evs += [dict(x, a=round(x["a"] + d, 3), b=round(x["b"] + d, 3)) for x in m["evenements"]]
        meta = {"fond": fond, "fond_aigus": faig, "duree": duree, "ilots": sorted(ilots, key=lambda x: x["a"]),
                "evenements": sorted(evs, key=lambda x: x["a"])}
        np.savez_compressed(self.travail / "acoustique.npz", **g)
        ecrire_json(self.travail / "acoustique.json", meta)
        return meta

    def _mots_globaux(self, rushes, meta, methode="M4"):
        mots = []
        for k, rush in enumerate(rushes):
            canonique = _lire(self.travail / f"r{k}.mots.json")
            for w in canonique["words"]:
                if w.get("type") not in ("word", "audio_event") or w.get("start") is None or not str(w.get("text", "")).strip():
                    continue
                mots.append({"text": w["text"], "type": w["type"], "start": round(w["start"] + rush["decalage_s"], 3),
                             "end": round((w["end"] if w.get("end") is not None else w["start"]) + rush["decalage_s"], 3),
                             "rush": rush["chemin"], **({"palmier": w["palmier"]} if "palmier" in w else {})})
        mots.sort(key=lambda w: w["start"])
        if methode == "M5":
            _fins_sur_le_son(mots, self.voix_globale({"rushes": rushes}), self.r)
        etires = editorial.mots_etires(mots, meta["ilots"])
        ecrire_json(self.travail / "mots.json", {"mots": mots, "mots_etires": etires})
        return mots

    # ------------------------------------------------------------------ lectures

    def analyse(self):
        if not self.fichier("analyse.json").is_file():
            raise PassageInvalide(f"{self.relatif} n'a pas d'analyse : lance d'abord `yi derush analyser`")
        return _lire(self.fichier("analyse.json"))

    def mots(self):
        return _lire(self.travail / "mots.json")["mots"]

    def acoustique(self):
        p = dict(np.load(self.travail / "acoustique.npz"))
        return Acoustique(p, _lire(self.travail / "acoustique.json"))

    def voix_globale(self, analyse):
        rushes = analyse["rushes"]
        duree = rushes[-1]["decalage_s"] + rushes[-1]["duree_s"]
        x = np.zeros(int(duree * ac.SR) + ac.SR, np.float32)
        for rush in rushes:
            seg = signal.lire(self.dossier / rush["flac"], self.reglages)
            i0 = int(round(rush["decalage_s"] * ac.SR))
            x[i0:i0 + len(seg)] = seg
        return x

    def script(self, analyse):
        return self.projet.chemin(analyse["script"]).read_text(encoding="utf-8") if analyse.get("script") else ""

    def retraits(self, mots):
        if not self.fichier("retraits.json").is_file():
            raise PassageInvalide(f"retraits.json manque dans {self.relatif} : l'assistant l'écrit après lecture de transcript.txt")
        try:
            return editorial.valider(_lire(self.fichier("retraits.json")), mots)
        except json.JSONDecodeError as erreur:
            raise PassageInvalide(f"retraits.json illisible : {erreur}") from erreur

    # ------------------------------------------------------------------ proposer

    def proposer(self):
        """Pose la carte de revue du dérush. Le créateur ne juge jamais sur le rush brut : le lecteur lit l'aperçu, la
        finition habituelle déjà faite sans aucun retrait de mots ; chaque retrait y est une zone de la barre avec son
        texte barré entre la phrase d'avant et celle d'après, et le créateur garde ou rejette chacun avant d'appliquer ou
        de demander une retouche."""
        analyse, mots = self.analyse(), self.mots()
        valides = self.retraits(mots)
        precedentes = _lire(self.fichier("propositions.json"))["cartes"] if self.fichier("propositions.json").is_file() else []
        carte = f"derush-v{self.version()}-{len(precedentes) + 1}"
        lignes, retraits = [], []
        doutes = [x for x in valides["retraits"] if x["confiance"] == "doute"]
        for n, x in enumerate(valides["retraits"], 1):
            avant = editorial.texte_de(mots, max(0, x["du"] - 8), x["du"] - 1) if x["du"] else ""
            apres = editorial.texte_de(mots, x["au"] + 1, min(len(mots) - 1, x["au"] + 8))
            marque = " · **à écouter**" if x["confiance"] == "doute" else ""
            lignes.append(f"{n}. {x['type']} ({x['du']}–{x['au']}){marque}\n   … {avant} ~~{x['texte']}~~ {apres} …\n"
                          f"   {x['raison']}")
            a, b = mots[x["du"]]["start"], max(mots[x["au"]]["end"], mots[x["du"]]["start"] + 0.05)
            retraits.append({"id": f"r{n}", "t_s": round(a, 3), "fin_s": round(b, 3), "type": x["type"],
                             "texte": x["texte"] or "(sans mot)", "avant": avant, "apres": apres, "raison": x["raison"],
                             "confiance": x["confiance"]})
        n = len(valides["retraits"])
        nombre = "Aucun retrait" if not n else ("Un retrait" if n == 1 else f"{n} retraits")
        ecouter = f", dont {len(doutes)} à écouter" if doutes else ""
        entete = (f"# Retraits proposés · {self.relatif}\n\n{nombre}{ecouter}. Le reste de la finition (pauses, souffles, "
                  "bruits, jointures) est automatique et mesuré par la porte.\n\n")
        self.fichier("propositions.md").write_text(entete + ("\n\n".join(lignes) or "Aucun retrait.") + "\n", encoding="utf-8")
        objet = "la finition seule, sans retrait" if not n else ("ce retrait" if n == 1 else f"ces {n} retraits")
        question = (f"Dérush v{self.version()} : on applique {objet}" + (f" ({len(doutes)} à écouter)" if doutes else "") + " ?")
        # Une seule carte de retraits ouverte : la nouvelle remplace la précédente (même sujet), et celles d'avant le
        # sujet commun (une par proposition) sont retirées. La même question déjà ouverte est rendue telle quelle.
        posee = poser(self.projet, carte, ETAPE, question, [(VALIDER, "Appliquer"), (RETOUCHER, "Retoucher")], libre=True,
                      montre=[self.rel("propositions.md")], type_="revue",
                      revue=self.revue(analyse, mots, retraits, valides["suspens"], valides.get("garder_s", ())),
                      sujet="derush-retraits")
        carte = posee["id"]
        ouvertes = {c["id"] for c in self.projet.etat()["cartes"] if c["statut"] == "ouverte"}
        for ancienne in precedentes:
            if ancienne["carte"] != carte and ancienne["carte"] in ouvertes:
                retirer(self.projet, ancienne["carte"])
        if precedentes and precedentes[-1]["carte"] == carte:
            precedentes[-1].update(empreinte=_empreinte(valides), quand=maintenant())
        else:
            precedentes.append({"carte": carte, "empreinte": _empreinte(valides), "quand": maintenant()})
        ecrire_json(self.fichier("propositions.json"), {"cartes": precedentes, "retraits": valides})
        resultat = {"carte": carte, "question": question, "retraits": len(valides["retraits"]), "doutes": len(doutes)}
        if analyse.get("methode") == "M5":
            resultat["voix_sans_mots"] = self.voix_sans_mots(analyse, mots, valides)
        return resultat

    def voix_sans_mots(self, analyse, mots, valides):
        """M5 : la voix que la finition retirerait sans retrait de mots (aucune lecture n'y a écrit de mot), écrite dans
        `voix-sans-mots.json`. Un fragment avorté part à bon droit ; deux prises fondues en une par les deux lectures
        perdraient la seconde : l'assistant écoute chaque cas et la garde avec `garder_s`."""
        with verrou_lourd(self.reglages):
            *_, comptes, _ = self._finir(analyse, mots, valides["retraits"], valides["suspens"], self.acoustique(),
                                         valides.get("garder_s", ()))
        cas = comptes.get("voix_sans_mots", [])
        ecrire_json(self.fichier("voix-sans-mots.json"), {"cas": cas, "note": "temps de la ligne globale (rush)"})
        return len(cas)

    def vue(self, k, rush):
        """L'image légère d'un rush, d'où l'aperçu de la carte de revue est coupé : le rush lui-même s'il est petit et que
        tout navigateur le lit, sinon son image légère (`travail/r<k>.vue.mp4`), faite une fois et reprise d'un passage
        précédent quand le rush n'a pas changé."""
        source = self.projet.chemin(rush["chemin"])
        if not rush["video"]:
            return rush["chemin"] if source.suffix.lower() in SONS_LISIBLES else self.rel(rush["flac"])
        video = sonder(source, self.reglages)["video"] or {}
        if image_lisible(source, self.reglages) and (video.get("hauteur") or 0) <= 720:
            return rush["chemin"]
        etat = source.stat()
        marque = {"source": rush["chemin"], "taille": etat.st_size, "modifie": int(etat.st_mtime), "hauteur": HAUTEUR_VUE}
        sortie, fiche = self.travail / f"r{k}.vue.mp4", self.travail / f"r{k}.vue.json"
        if sortie.is_file() and fiche.is_file() and _lire(fiche) == marque:
            return self.rel(f"travail/{sortie.name}")
        self.travail.mkdir(parents=True, exist_ok=True)
        for ancienne in sorted(self.dossier.parent.glob("v*/travail/r*.vue.json")):
            video = ancienne.with_name(ancienne.name.replace(".vue.json", ".vue.mp4"))
            if ancienne.parent != self.travail and video.is_file() and _lire(ancienne) == marque:
                shutil.copyfile(video, sortie)
                break
        else:
            with verrou_lourd(self.reglages):
                rendre_vue(source, sortie, self.reglages)
        ecrire_json(fiche, marque)
        return self.rel(f"travail/{sortie.name}")

    def revue(self, analyse, mots, retraits, suspens, garder_s=()):
        """La section `revue` de la carte : l'aperçu sans silences (finition faite, aucun retrait), la transcription mot
        à mot et les retraits, tous sur l'horloge de l'aperçu."""
        apercu = self.apercu(analyse, mots, suspens, garder_s)
        C = Correspondance(apercu["garder"], apercu["fondu_s"])
        sortie = lambda t: round(max(0.0, min(apercu["duree_s"], C.vers_sortie_proche(t))), 3)  # noqa: E731
        for x in retraits:
            x["t_s"], x["fin_s"] = sortie(x["t_s"]), max(sortie(x["fin_s"]), sortie(x["t_s"]) + 0.05)
        transcription = [{"mot": w["text"], "debut_s": sortie(w["start"]), "fin_s": sortie(w["end"])}
                         for w in mots if w["type"] == "word"]
        ecrire_json(self.fichier("revue-mots.json"), transcription)
        return {"video": apercu["video"], "transcription": self.rel("revue-mots.json"), "duree_s": apercu["duree_s"],
                "retraits": retraits, "valider": VALIDER, "envoyer": RETOUCHER}

    def validation(self):
        """La dernière carte de ce passage, répondue « valider » sur les retraits actuels ; sinon PassageInvalide.

        Rend les retraits à appliquer (ceux que le créateur a rejetés dans la régie en sont écartés), la carte et les
        retraits rejetés, avec leur numéro de la carte (`r3`)."""
        if not self.fichier("propositions.json").is_file():
            raise PassageInvalide("aucune proposition : lance d'abord `yi derush proposer`")
        derniere = _lire(self.fichier("propositions.json"))["cartes"][-1]
        reponse = lire_reponse(self.projet, derniere["carte"])
        if reponse is None:
            raise PassageInvalide(f"la carte {derniere['carte']} attend encore la réponse du créateur")
        if reponse["valeur"] != VALIDER:
            raise PassageInvalide(f"le créateur a demandé de retoucher ({reponse.get('texte') or 'sans note'}) : "
                                  "lis sa réponse (retraits rejetés, notes, retours), corrige retraits.json puis relance "
                                  "`yi derush proposer`")
        valides = self.retraits(self.mots())
        if _empreinte(valides) != derniere["empreinte"]:
            raise PassageInvalide("retraits.json a changé depuis la carte validée : relance `yi derush proposer`")
        decisions = reponse.get("retraits") or {}
        rejetes = [dict(x, id=f"r{n}", note=decisions[f"r{n}"].get("note", ""))
                   for n, x in enumerate(valides["retraits"], 1) if decisions.get(f"r{n}", {}).get("statut") == "rejeter"]
        if rejetes:
            ids = {x["id"] for x in rejetes}
            valides = dict(valides, retraits=[x for n, x in enumerate(valides["retraits"], 1) if f"r{n}" not in ids])
        return valides, derniere["carte"], rejetes

    # ------------------------------------------------------------------ appliquer

    def appliquer(self):
        valides, carte, rejetes = self.validation()
        analyse, mots, r = self.analyse(), self.mots(), self.r
        debut = time.monotonic()
        with verrou_lourd(self.reglages):
            A = self.acoustique()
            begaiements = editorial.begaiements_colles(mots, valides["retraits"], A)
            ecrire_json(self.travail / "mots-appliques.json", {"mots": mots, "begaiements_colles": begaiements})
            suspens, pose, garder, jointures, comptes, y = self._finir(analyse, mots, valides["retraits"], valides["suspens"], A,
                                                                       valides.get("garder_s", ()), valides.get("retirer_s", ()))
            signal.ecrire(y, self.fichier("voix.wav"), self.reglages)
            decisions = {"methode": analyse.get("methode", "M4"), "carte": carte, "retraits": valides["retraits"], "rejetes": rejetes,
                         "suspens": sorted(suspens),
                         "garder": garder, "sourdines": pose["sourdines"], "fondu_s": r["fondu_s"],
                         "journal": pose["journal"], "boucle": pose["historique"], "jointures": jointures,
                         "resserrage": comptes, "note_temps": "temps sur la ligne globale : temps du rush + decalage_s"}
            # pas d'image rendue ici : Palmier pose la caméra sur les rushes bruts (plan.json), une prise de Short se
            # coupe avec `yi derush extrait`, et seul le repli ffmpeg du montage fait rendre derush.mp4, à la demande
            video = [rush for rush in analyse["rushes"] if rush["video"]]
            avec_image = bool(video) and len(video) == len(analyse["rushes"])
            ecrire_json(self.fichier("decisions.json"), decisions)
            ecrire_json(self.fichier("plan.json"), self.plan(garder, analyse))
        for f in ("controle.json", "mots.json"):
            if self.fichier(f).exists():
                self.fichier(f).unlink()
        self.projet.journal("derush", action="appliquer", passage=self.relatif, morceaux=len(garder),
                            duree_s=round(len(y) / ac.SR, 2), temps_s=round(time.monotonic() - debut, 1))
        return {"duree_source_s": round(sum(x["duree_s"] for x in analyse["rushes"]), 2),
                "duree_sortie_s": round(len(y) / ac.SR, 2), "morceaux": len(garder), "retraits": len(valides["retraits"]),
                "rejetes": [x["id"] for x in rejetes],
                "jointures_resserrees": comptes["jointures_resserrees"], "video": avec_image}

    def _finir(self, analyse, mots, retraits, suspens_bruts, A, garder_s=(), retirer_s=()):
        """La finition acoustique du dérush (pauses, souffles, bruits, jointures resserrées à zéro silence) autour des
        retraits donnés : la même pour `appliquer` et pour l'aperçu sans retrait que juge le créateur."""
        r = self.r
        suspens = editorial.filtrer_suspens(suspens_bruts, mots, self.script(analyse))
        x = self.voix_globale(analyse)
        if analyse.get("methode") == "M5":
            return (suspens,) + self._finir_m5(analyse, mots, retraits, A, x, garder_s, retirer_s)
        pose = boucle(mots, retraits, suspens, A, x, r)
        retires = {i for ret in retraits for i in range(ret["du"], ret["au"] + 1)}
        garder, jointures, comptes = resserrer(pose["garder"], pose["sourdines"], mots, retires, A, x, r)
        y, _ = simuler(x, garder, pose["sourdines"], r["fondu_s"])
        return suspens, pose, garder, jointures, comptes, y

    def _finir_m5(self, analyse, mots, retraits, A, x, garder_s=(), retirer_s=()):
        """M5 : les retraits coupés au creux le plus proche, puis tout ce qu'aucune lecture (Palmier ou whisper) n'a pris
        pour un mot, puis zéro silence sur la forme d'onde."""
        r = self.r
        rushes = [(rush["decalage_s"], rush["decalage_s"] + rush["duree_s"]) for rush in analyse["rushes"]]
        db = forme_onde.niveaux(x)
        retires = forme_onde.plages_retirees(mots, retraits, db)
        retires = sorted(list(retires) + [tuple(p) for p in retirer_s])
        morceaux = forme_onde.soustraire(rushes, retires)
        lus = [s for s in self._ecoute_globale(analyse, mots)
               if not any(s[0] < b - 0.02 and s[1] > a + 0.02 for a, b in retires)]
        lus = sorted(lus + [tuple(g) for g in garder_s])
        parole = forme_onde.couverture(morceaux, lus, r["palmier_marge_s"], r["palmier_pause_min_s"])
        garder, comptes = forme_onde.resserrer(x, parole, A.v, r)
        if not garder:
            raise PassageInvalide("la finition n'a gardé aucun son : vérifie les retraits et la transcription")
        comptes["voix_sans_mots"] = forme_onde.voix_retiree(morceaux, parole, A.v)
        y, _ = simuler(x, garder, [], r["fondu_s"])
        comptes = dict(comptes, jointures_resserrees=len(garder) - 1)
        pose = {"sourdines": [], "journal": [{"retires": [[round(a, 3), round(b, 3)] for a, b in retires]}],
                "historique": [], "garder": garder}
        return pose, garder, [], comptes, y

    def apercu(self, analyse, mots, suspens_bruts, garder_s=()):
        """L'aperçu que juge le créateur : la finition habituelle déjà faite (silences, souffles, bruits, jointures
        resserrées), mais aucun retrait de mots, image légère calée sur la voix finie (`apercu/apercu.mp4`).

        Refait seulement si l'analyse, les suspens ou les réglages du dérush changent. Rend {video, duree_s, garder}."""
        dossier = self.dossier / "apercu"
        fiche, video = dossier / "apercu.json", dossier / "apercu.mp4"
        empreinte = _empreinte({"analyse": analyse["quand"], "suspens": sorted(suspens_bruts), "derush": self.r,
                                "hauteur": HAUTEUR_VUE, **({"garder_s": list(garder_s)} if garder_s else {})})
        if fiche.is_file() and video.is_file():
            deja = _lire(fiche)
            if deja.get("empreinte") == empreinte:
                return deja
        vues = {rush["chemin"]: self.projet.chemin(self.vue(k, rush)) for k, rush in enumerate(analyse["rushes"])}
        dossier.mkdir(parents=True, exist_ok=True)
        with verrou_lourd(self.reglages):
            _, _, garder, _, _, y = self._finir(analyse, mots, [], suspens_bruts, self.acoustique(), garder_s)
            voix = self.travail / "apercu-voix.wav"
            signal.ecrire(y, voix, self.reglages)
            plan = self.plan(garder, analyse)
            provisoire = dossier / ".apercu.part.mp4"
            if plan["ips"] and all(rush["video"] for rush in analyse["rushes"]):
                rendu.rendre_plage(plan["segments"], vues.get, plan["ips"], plan["fondu_s"], voix, provisoire,
                                   tranche_s=self.r["tranche_s"], reglages=self.reglages, crf=26)
            else:   # un rush sans image : la voix finie seule
                executer(["ffmpeg", "-y", "-i", str(voix), "-c:a", "aac", "-b:a", "160k", str(provisoire)], self.reglages)
            os.replace(provisoire, video)
            voix.unlink()
        resultat = {"empreinte": empreinte, "video": self.rel("apercu/apercu.mp4"), "duree_s": round(len(y) / ac.SR, 3),
                    "garder": garder, "fondu_s": self.r["fondu_s"]}
        ecrire_json(fiche, resultat)
        return resultat

    def plan(self, garder, analyse):
        """Les segments gardés, par rush (temps du rush) et dans la sortie : ce que lit l'assembleur du montage."""
        C = Correspondance(garder, self.r["fondu_s"])
        segments = []
        for (a, b), s in zip(garder, C.starts):
            rush = max((x for x in analyse["rushes"] if x["decalage_s"] <= a + 1e-6), key=lambda x: x["decalage_s"])
            segments.append({"source": rush["chemin"], "debut": round(a - rush["decalage_s"], 4),
                             "fin": round(b - rush["decalage_s"], 4), "sortie_debut": round(s, 4)})
        return {"contrat": 1, "methode": analyse.get("methode", "M4"), "fondu_s": self.r["fondu_s"], "duree_sortie_s": round(C.duree, 4),
                "ips": next((x["ips"] for x in analyse["rushes"] if x["ips"]), None),
                "note": "chaque segment après le premier recouvre le précédent de fondu_s (fondu enchaîné du son)",
                "segments": segments}

    # ------------------------------------------------------------------ contrôler

    def controler(self, accepter=(), voulues=(), carte_acceptation=None, appels=None):
        if not self.fichier("decisions.json").is_file():
            raise PassageInvalide("rien à contrôler : lance d'abord `yi derush appliquer`")
        analyse, decisions, r = self.analyse(), _lire(self.fichier("decisions.json")), self.r
        if accepter:
            reponse = lire_reponse(self.projet, carte_acceptation) if carte_acceptation else None
            if reponse is None or reponse["valeur"] != "accepter":
                raise PassageInvalide("un compteur ne s'accepte qu'après la réponse « accepter » du créateur à une carte "
                                      "(--carte)")
        flac = extraire_voix(self.fichier("voix.wav"), self.travail / "voix-livree.flac", self.reglages)
        try:
            if analyse.get("methode") == "M5" and appels is None:
                lecture = DerushPalmier(self).lire(self.fichier("voix.wav"))
                ecrire_json(self.travail / "voix-livree.mots.json", lecture)
            else:
                lecture = transcription.transcrire(flac, self.travail / "voix-livree.mots.json", reglages=self.reglages,
                                                   appels=appels)
        except (transcription.CleManquante, transcription.ErreurTranscription) as erreur:
            self.projet.etape(ETAPE, "erreur", f"contrôle impossible : {erreur}")
            raise
        ecrire_json(self.fichier("mots.json"), dict(lecture, horloge="sortie", passage=self.relatif))
        mots = _lire(self.travail / "mots-appliques.json")["mots"]
        retires = {i for ret in decisions["retraits"] for i in range(ret["du"], ret["au"] + 1)}
        with verrou_lourd(self.reglages):
            y = signal.lire(self.fichier("voix.wav"), self.reglages)
            mesure = evaluer(decisions, mots, retires, self.acoustique(), y, lecture, r, self.script(analyse),
                             set(decisions["suspens"]), voulues)
        liste = []
        attendus = {"mots_coupes": 0, "bruits": 0, "pauses": 0, "redites": 0, "morceaux_muets": 0, "jointures_lentes": 0}
        details = {"mots_coupes": "mots entamés, perdus, interrompus ou en sourdine",
                   "bruits": f"bruit hors parole > fond + {r['bruit_db']:g} dB pendant {r['bruit_min_s']:g} s",
                   "pauses": f"pause entendue > {r['pause_max_s']:g} s hors suspens écrit",
                   "redites": f"suite redite à moins de {r['redite_fenetre_mots']} mots",
                   "morceaux_muets": f"morceau sans parole < {r['morceau_min_s']:g} s (image muette)",
                   "jointures_lentes": f"silence entendu à une jointure > {r['jointure_max_s']:g} s"}
        for nom, valeur in mesure["compteurs"].items():
            accepte = nom in accepter and valeur
            liste.append(controles.controle(nom, valeur == 0 or accepte, valeur, attendus[nom],
                                            details[nom] + (f" · accepté par le créateur ({carte_acceptation})" if accepte else "")))
        mots_lus = len([w for w in lecture["words"] if w.get("type") == "word"])
        liste.append(controles.controle("mots_finaux", mots_lus > 0, mots_lus, "> 0", "lecture neuve de la voix livrée"))
        duree_plan = _lire(self.fichier("plan.json"))["duree_sortie_s"]
        liste += controles.duree(self.fichier("voix.wav"), duree_plan, 0.05, self.reglages)
        if self.fichier("derush.mp4").is_file():
            liste += controles.synchro(self.fichier("derush.mp4"), self.reglages)
            liste += controles.duree(self.fichier("derush.mp4"), duree_plan, 0.1, self.reglages)
            ecarts = decisions.get("rendu", {}).get("ecarts_images", [])
            liste.append(controles.controle("images", not ecarts, len(ecarts), 0, "tranches avec des images manquantes"))
            synchro = self._synchro_image(analyse, decisions)
            if not synchro["ok"] and "synchro_image" in accepter:
                # un rush de téléphone à cadence variable peut garder une image d'écart : le créateur juge à l'œil
                synchro = {**synchro, "ok": True, "detail": synchro["detail"] + f" · accepté par le créateur ({carte_acceptation})"}
            liste.append(synchro)
        ecrire_json(self.fichier("controle.json"), {"quand": maintenant(), **mesure})
        return controles.porte(self.projet, ETAPE, liste), mesure

    def _synchro_image(self, analyse, decisions, points=12):
        """L'image livrée, retrouvée dans le rush par horodatage réel, tombe-t-elle avec son son ?

        Le verdict porte sur l'écart médian : sur un rush à cadence irrégulière, chaque point peut s'écarter d'une
        demi-image du seul fait de l'intervalle entre deux images du rush. Un décalage n'est compté qu'à partir
        d'une image entière."""
        plan = _lire(self.fichier("plan.json"))
        ips = plan["ips"]
        ecarts = ecarts_synchro(self.fichier("derush.mp4"), plan["segments"], self.projet.chemin, ips, self.reglages,
                                points)
        if not ecarts:
            return controles.controle("synchro_image", True, 0, "décalage 0 image",
                                      "aucun morceau assez long ni assez animé pour comparer")
        mediane = float(np.median(ecarts))
        decalage = 0 if abs(mediane) < 1 / ips else int(round(mediane * ips))
        return controles.controle("synchro_image", decalage == 0, decalage, "décalage 0 image",
                                  f"{len(ecarts)} points comparés au rush par horodatage réel : écart médian "
                                  f"{mediane * 1000:+.0f} ms (de {min(ecarts) * 1000:+.0f} à {max(ecarts) * 1000:+.0f} ms)")
