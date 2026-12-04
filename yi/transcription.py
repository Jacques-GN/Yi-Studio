"""La transcription horodatée mot par mot, au format que lisent le dérush, le montage et les Shorts.

Format canonique, écrit dans `mots.json` :
    {"duration_seconds", "language_code", "text", "service", "empreinte",
     "words": [{"text", "start", "end", "type": "word"|"spacing"|"audio_event", "speaker_id"}]}

Le service vient des réglages (`transcription.service`) : `whisper` (whisper.cpp sur l'ordinateur, gratuit, posé par
l'installateur), `elevenlabs` (Scribe v2, clé ELEVENLABS_API_KEY, plus précis sur les reprises et les faux départs),
`replicate` (Scribe v2 par REPLICATE_API_TOKEN) ou `auto` : la clé rangée par le créateur d'abord (elevenlabs, puis
replicate), sinon whisper.cpp. Sans clé, la transcription est donc locale. Les clés restent dans l'environnement, jamais
dans un fichier. Une transcription déjà faite sur le même son, avec les mêmes réglages, n'est jamais refaite.

`whisper-cli` vient de WHISPER_CLI, du PATH, de `references/whisper/`, du runtime des Shorts ou de Homebrew. Le modèle
par défaut est `ggml-small.bin` (bon compromis français/vitesse sur CPU), cherché dans `references/whisper/models/`
puis dans le cache partagé ; WHISPER_MODEL et WHISPER_THREADS permettent une passe plus précise ou un autre réglage.
"""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
import uuid
import wave
from pathlib import Path

from .projet import ecrire_json
from .reglages import charger
from .systeme import WINDOWS, conseil_whisper, options_priorite_basse, priorite_basse

ELEVENLABS_STT = "https://api.elevenlabs.io/v1/speech-to-text"
REPLICATE = "https://api.replicate.com/v1"
CHAMPS_MOT = ("text", "start", "end", "type", "speaker_id")
DELAI_S = 900
CLES = {"elevenlabs": "ELEVENLABS_API_KEY", "replicate": "REPLICATE_API_TOKEN"}
SERVICES = ("elevenlabs", "replicate", "whisper")
MODELE_WHISPER = "small"   # bon compromis mesuré sur Windows CPU ; WHISPER_MODEL permet large-v3-turbo-q5_0
PACK = Path(__file__).resolve().parent.parent
URL_MODELES = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/"
# whisper oublie les reprises et les faux départs : une invite écrite avec des hésitations lui fait transcrire ce qui
# a vraiment été dit (la même que celle du moteur des Shorts)
VERBATIM = {
    "fr": "Euh, alors, j'ai, j'ai testé tous les, euh, tous les.",
    "en": "Um, so, I, I tried all the, uh, all the.",
    "es": "Eh, bueno, yo, yo probé todos los, eh, todos los.",
    "de": "Äh, also, ich, ich hab alle, äh, alle.",
    "it": "Ehm, allora, ho, ho provato tutti i, ehm, tutti i.",
    "pt": "Hum, então, eu, eu testei todos os, hum, todos os.",
}


class CleManquante(RuntimeError):
    """Aucun service de transcription n'a de clé dans l'environnement."""


class ErreurTranscription(RuntimeError):
    pass


def whisper_cli():
    """Le `whisper-cli` de whisper.cpp, ou None : WHISPER_CLI, le PATH, le runtime de référence,
    puis Homebrew et ~/.local/bin (souvent absents du PATH d'un assistant)."""
    configure = os.environ.get("WHISPER_CLI")
    if configure:
        candidat = Path(configure).expanduser()
        if candidat.is_file():
            return str(candidat)
        trouve = shutil.which(configure)
        if trouve:
            return trouve
    for nom in ("whisper-cli", "whisper-cpp"):
        trouve = shutil.which(nom)
        if trouve:
            return trouve
    runtimes = [PACK / "references" / "whisper",
                PACK / "references" / "kit-short-viral" / "skills" / "shorts" / ".runtime" / "whisper"]
    for candidat in (chemin for runtime in runtimes
                     for chemin in (runtime / "Release" / "whisper-cli.exe", runtime / "whisper-cli")):
        if candidat.is_file() and os.access(candidat, os.X_OK):
            return str(candidat)
    for dossier in ("/opt/homebrew/bin", "/usr/local/bin", Path.home() / ".local" / "bin"):
        candidat = Path(dossier) / "whisper-cli"
        if candidat.is_file() and os.access(candidat, os.X_OK):
            return str(candidat)
    return None


def environnement_whisper():
    """ggml 0.28 compile sa bibliothèque Metal avec bfloat, que le compilateur de certains M1 refuse : on l'éteint."""
    return {**os.environ, "GGML_METAL_BF16_DISABLE": "1"}


def essai_whisper():
    """whisper-cli se lance-t-il vraiment avec le modèle ? None si rien n'est à essayer.
    On teste juste que le CLI répond à --help (instantané) ; l'inférence réelle se teste au premier dérush."""
    cli, modele = whisper_cli(), modele_whisper()
    if cli is None or not modele.is_file() or shutil.which("ffmpeg") is None:
        return None
    # Test rapide : --help ne charge pas le modèle
    r = subprocess.run([cli, "--help"], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=environnement_whisper(), timeout=30,
                       **options_priorite_basse())
    return r.returncode == 0


def modele_whisper():
    """Le modèle demandé, d'abord dans le runtime local du projet, puis dans le cache partagé avec les Shorts."""
    nom = os.environ.get("WHISPER_MODEL") or MODELE_WHISPER
    if nom.endswith(".bin"):
        return Path(nom).expanduser().resolve()
    local = PACK / "references" / "whisper" / "models" / f"ggml-{nom}.bin"
    if local.is_file():
        return local
    if WINDOWS:   # même dossier que skills/shorts/engine/whisper.mjs
        return Path(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()) / "whisper-cpp" / f"ggml-{nom}.bin"
    return Path.home() / ".cache" / "whisper-cpp" / f"ggml-{nom}.bin"


def service_disponible(demande="auto"):
    """Le service à utiliser, ou lève CleManquante (aucun service possible, avec le geste à faire)."""
    ordre = list(SERVICES) if demande == "auto" else [demande]
    for service in ordre:
        if service not in SERVICES:
            raise ValueError(f"service de transcription inconnu : {service} (auto, whisper, elevenlabs ou replicate)")
        if service == "whisper":
            if whisper_cli():
                return service
        elif os.environ.get(CLES[service]):
            return service
    if demande == "auto":
        raise CleManquante(f"transcription impossible : whisper.cpp est introuvable sur cet ordinateur ({conseil_whisper()}), "
                           "et aucune clé ELEVENLABS_API_KEY ni REPLICATE_API_TOKEN n'est rangée")
    if demande == "whisper":
        raise CleManquante(f"transcription impossible : whisper.cpp est introuvable ({conseil_whisper()})")
    raise CleManquante(f"transcription impossible : il faut {CLES[demande]} dans l'environnement")


def termes(liste):
    """Les mots-clés passés à Scribe (noms propres, jargon) : moins de 50 caractères et 5 mots chacun, 1000 au plus."""
    sortie = []
    for terme in liste or []:
        terme = "".join(c for c in str(terme).strip() if c not in "<>{}[]\\")
        if terme and len(terme) < 50 and len(terme.split()) <= 5 and terme not in sortie:
            sortie.append(terme)
    return sortie[:1000]


def normaliser(reponse, service):
    """Une réponse de Scribe, quel que soit le service, ramenée au format canonique."""
    mots = [{k: m.get(k) for k in CHAMPS_MOT} for m in reponse.get("words") or []]
    fin = max((m["end"] for m in mots if m.get("end") is not None), default=0.0)
    return {"duration_seconds": reponse.get("duration_seconds", reponse.get("audio_duration_secs", fin)),
            "language_code": reponse.get("language_code"), "text": reponse.get("text", ""), "service": service,
            "words": mots}


def _requete(url, entetes, corps=None, methode=None):
    requete = urllib.request.Request(url, data=corps, headers=entetes, method=methode)
    try:
        with urllib.request.urlopen(requete, timeout=DELAI_S) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as erreur:
        raise ErreurTranscription(f"{url} : {erreur.code} {erreur.read()[:300]!r}") from erreur


def _multipart(champs, fichier):
    limite = uuid.uuid4().hex
    morceaux = []
    for nom, valeur in champs:
        morceaux.append(f'--{limite}\r\nContent-Disposition: form-data; name="{nom}"\r\n\r\n{valeur}\r\n'.encode())
    morceaux.append(f'--{limite}\r\nContent-Disposition: form-data; name="file"; filename="{fichier.name}"\r\n'
                    f"Content-Type: application/octet-stream\r\n\r\n".encode() + fichier.read_bytes() + b"\r\n")
    morceaux.append(f"--{limite}--\r\n".encode())
    return b"".join(morceaux), f"multipart/form-data; boundary={limite}"


def _elevenlabs(audio, langue, cles):
    champs = [("model_id", "scribe_v2"), ("language_code", langue), ("tag_audio_events", "true"), ("diarize", "false"),
              ("no_verbatim", "false"), ("timestamps_granularity", "word")] + [("keyterms", k) for k in cles]
    corps, type_ = _multipart(champs, audio)
    return _requete(ELEVENLABS_STT, {"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": type_}, corps)


def _replicate(audio, langue, cles):
    jeton = {"Authorization": "Bearer " + os.environ["REPLICATE_API_TOKEN"]}
    corps, type_ = _multipart([], audio)
    corps = corps.replace(b'name="file"', b'name="content"', 1)
    url = _requete(f"{REPLICATE}/files", {**jeton, "Content-Type": type_}, corps)["urls"]["get"]
    entree = {"audio": url, "language_code": langue, "tag_audio_events": True, "diarize": False, "no_verbatim": False,
              "timestamps_granularity": "word"}
    if cles:
        entree["keyterms"] = ",".join(cles)
    prediction = _requete(f"{REPLICATE}/models/elevenlabs/scribe-v2/predictions",
                          {**jeton, "Content-Type": "application/json", "Prefer": "wait=60"},
                          json.dumps({"input": entree}).encode())
    while prediction["status"] not in ("succeeded", "failed", "canceled"):
        time.sleep(2)
        prediction = _requete(prediction["urls"]["get"], jeton)
    if prediction["status"] != "succeeded":
        raise ErreurTranscription(f"replicate : {prediction['status']} {str(prediction.get('error'))[:300]}")
    return prediction["output"]


def _telecharger_modele(fichier):
    fichier.parent.mkdir(parents=True, exist_ok=True)
    partiel = fichier.with_name(fichier.name + ".part")
    url = URL_MODELES + fichier.name
    print(f"whisper : téléchargement du modèle {fichier.name} (0,5 Go, une seule fois) -> {fichier.parent}", flush=True)
    try:
        with urllib.request.urlopen(url, timeout=60) as r, partiel.open("wb") as sortie:
            while morceau := r.read(1 << 20):
                sortie.write(morceau)
    except (urllib.error.URLError, OSError) as erreur:
        partiel.unlink(missing_ok=True)
        raise ErreurTranscription(f"le modèle de whisper.cpp n'a pas pu se télécharger ({erreur}) : vérifie la "
                                  "connexion, puis relance") from erreur
    partiel.rename(fichier)


PRESETS_DTW = {"tiny", "tiny.en", "base", "base.en", "small", "small.en", "medium", "medium.en", "large.v1", "large.v2",
               "large.v3", "large.v3.turbo"}


def preset_dtw(modele):
    """Le réglage `-dtw` de whisper.cpp pour ce modèle (ggml-large-v3-turbo-q5_0.bin → large.v3.turbo), ou None."""
    nom = Path(modele).name.removeprefix("ggml-").removesuffix(".bin")
    nom = nom.split("-q")[0].replace("-", ".")
    return nom if nom in PRESETS_DTW else None


def _ponctuation(texte):
    return not any(c.isalnum() for c in texte)


def mots_whisper(sortie_json):
    """Les jetons de whisper.cpp (`-ojf`, des morceaux de mots) rassemblés en mots : un jeton qui commence par une
    espace ouvre un mot. Mots sans recouvrement, « spacing » entre deux mots, comme Scribe.

    Les temps : `offsets` seuls tombent souvent dans les silences ; avec `-dtw`, chaque jeton porte `t_dtw`, l'instant
    (en centièmes) où il finit d'être dit, juste à quelques centièmes près. La fin d'un mot est alors le `t_dtw` de son
    dernier jeton (hors ponctuation), et son début, au plus tard que permettent le mot précédent, `offsets` et une durée
    plausible pour sa longueur (un mot ne s'étire jamais sur un silence vers l'arrière)."""
    bruts = []
    for segment in sortie_json.get("transcription") or []:
        for jeton in segment.get("tokens") or []:
            texte = jeton.get("text") or ""
            if not texte.strip() or (texte.strip().startswith("[") and texte.strip().endswith("]")):
                continue
            debut, fin = jeton["offsets"]["from"] / 1000, jeton["offsets"]["to"] / 1000
            dtw = jeton.get("t_dtw", -1)
            dtw = dtw / 100 if isinstance(dtw, (int, float)) and dtw >= 0 else None
            if bruts and not texte[:1].isspace():
                m = bruts[-1]
                m["text"] += texte
                m["end"] = max(m["end"], fin)
                if dtw is not None and not _ponctuation(texte):
                    m["dtw"] = dtw
                continue
            bruts.append({"text": texte.strip(), "start": debut, "end": max(fin, debut + 0.02),
                          "dtw": None if _ponctuation(texte) else dtw})
    mots, fin_prec = [], 0.0
    for m in bruts:
        if not m["text"]:
            continue
        if m["dtw"] is not None:
            fin = max(m["dtw"], fin_prec + 0.04)
            plausible = 0.10 + 0.065 * len(m["text"])   # un peu large : un début tôt garde un souffle, jamais ne coupe
            debut = max(fin_prec, min(m["start"], fin - 0.04), fin - plausible)
        else:
            debut = max(m["start"], fin_prec)
            fin = max(m["end"], debut + 0.02)
        mots.append({"text": m["text"], "start": debut, "end": fin})
        fin_prec = fin
    words = []
    for k, m in enumerate(mots):
        if k:
            words.append({"text": " ", "start": round(mots[k - 1]["end"], 3), "end": round(m["start"], 3),
                          "type": "spacing", "speaker_id": None})
        words.append({"text": m["text"], "start": round(m["start"], 3), "end": round(m["end"], 3), "type": "word",
                      "speaker_id": None})
    return words


def _whisper(audio, langue, cles):
    """whisper.cpp sur cet ordinateur : gratuit, hors ligne, environ le temps réel avec le modèle par défaut."""
    from .media import executer
    cli = whisper_cli()
    if cli is None:
        raise CleManquante("transcription impossible : whisper.cpp est introuvable (relance l'installateur du kit)")
    modele = modele_whisper()
    if not modele.is_file():
        _telecharger_modele(modele)
    with tempfile.TemporaryDirectory(prefix="yi-whisper-") as dossier:
        wav, base = Path(dossier) / "a.wav", Path(dossier) / "sortie"
        executer(["ffmpeg", "-y", "-i", str(audio), "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)])
        # Sur le Core Ultra de développement, 16 fils divisent presque par deux le temps de calcul par rapport à 8.
        fils = os.environ.get("WHISPER_THREADS") or str(max(2, min(16, os.cpu_count() or 2)))
        argv = priorite_basse([cli, "-m", str(modele), "-f", str(wav), "-l", langue or "auto", "-t", fils, "-ojf",
                               "-of", str(base), "-np"], charger()["machine"]["nice"])
        invite = " ".join(x for x in (VERBATIM.get(langue, ""), ", ".join(cles[:40])) if x)[:600]
        if invite:
            argv += ["--prompt", invite]   # les termes du créateur (noms propres, jargon) aident aussi whisper
        dtw = preset_dtw(modele)
        env = environnement_whisper()
        options = dict(stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env, timeout=DELAI_S, **options_priorite_basse())
        def lancer(arguments):
            try:
                return subprocess.run(arguments, **options)
            except subprocess.TimeoutExpired as erreur:
                raise ErreurTranscription(f"whisper.cpp n'a pas terminé en {DELAI_S} s : le processus a été arrêté. "
                                          "Vérifie WHISPER_MODEL (small par défaut) et WHISPER_THREADS.") from erreur

        r = lancer(argv + (["-dtw", dtw, "-nfa"] if dtw else []))
        if r.returncode != 0:   # le GPU refusé (Metal de certains M1) : le même passage sur le processeur
            r = lancer(argv + ["-ng"] + (["-dtw", dtw, "-nfa"] if dtw else []))
        if dtw and r.returncode != 0:   # un whisper.cpp ancien, sans -dtw ni -nfa : les temps de `offsets` seuls
            r = lancer(argv)
        if r.returncode != 0 or not base.with_suffix(".json").is_file():
            raise ErreurTranscription(f"whisper.cpp a échoué ({r.returncode}) : {(r.stderr or '').strip()[-300:]}")
        brut = json.loads(base.with_suffix(".json").read_text(encoding="utf-8", errors="replace"))
        # Le WAV de ffmpeg peut contenir des chunks LIST/bext : sa taille moins 44 n'est pas sa durée.
        with wave.open(str(wav), "rb") as piste:
            duree = piste.getnframes() / piste.getframerate()
    words = mots_whisper(brut)
    if not any(w["type"] == "word" for w in words):
        raise ErreurTranscription("whisper.cpp n'a lu aucun mot : le son est-il muet, ou dans une autre langue ?")
    return {"language_code": (brut.get("result") or {}).get("language") or langue,
            "text": " ".join(w["text"] for w in words if w["type"] == "word"), "words": words,
            "duration_seconds": round(max(duree, words[-1]["end"]), 3)}


APPELS = {"elevenlabs": _elevenlabs, "replicate": _replicate, "whisper": _whisper}


def empreinte(audio, langue, cles):
    h = hashlib.sha256()
    with open(audio, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    h.update(json.dumps([langue, cles]).encode())
    return h.hexdigest()


def transcrire(audio, sortie, termes_cles=None, reglages=None, appels=None):
    """Transcrit `audio` dans `sortie` (mots.json), sauf si la même transcription y est déjà. Renvoie le format canonique."""
    r = reglages if reglages is not None else charger()
    audio, sortie = Path(audio), Path(sortie)
    langue, cles = r["transcription"]["langue"], termes(termes_cles)
    signature = empreinte(audio, langue, cles)
    if sortie.is_file():
        existant = json.loads(sortie.read_text(encoding="utf-8"))
        if existant.get("empreinte") == signature:
            return existant
    service = service_disponible(r["transcription"]["service"])
    debut = time.monotonic()
    canonique = normaliser((appels or APPELS)[service](audio, langue, cles), service)
    canonique["empreinte"] = signature
    canonique["duree_appel_s"] = round(time.monotonic() - debut, 1)
    ecrire_json(sortie, canonique)
    return canonique


def mots(canonique, avec_evenements=False):
    """Les mots prononcés (et, si demandé, les événements sonores), triés, sans les espaces."""
    types = {"word", "audio_event"} if avec_evenements else {"word"}
    return sorted((m for m in canonique["words"] if m.get("type") in types and str(m.get("text", "")).strip()
                   and m.get("start") is not None), key=lambda m: m["start"])


def diviser_temps(canonique, facteur):
    """Les temps ramenés sur un média accéléré par `facteur` (Shorts : voix et image accélérées avant tout)."""
    copie = json.loads(json.dumps(canonique))
    for m in copie["words"]:
        for cle in ("start", "end"):
            if m.get(cle) is not None:
                m[cle] = round(m[cle] / facteur, 3)
    copie["duration_seconds"] = round((copie.get("duration_seconds") or 0) / facteur, 3)
    return copie


def horodatage(secondes):
    minutes, reste = divmod(max(secondes, 0.0), 60)
    return f"{int(minutes):02d}:{reste:05.2f}"


def lignes(canonique, pause_s=0.6, longueur_max=120):
    """Le transcript lisible, une ligne horodatée par phrase ou après chaque pause : « [mm:ss.cc] texte »."""
    sortie, courante, debut, fin_prec = [], [], None, None
    for m in mots(canonique):
        coupe = courante and (m["start"] - fin_prec > pause_s or len(" ".join(courante)) > longueur_max
                              or courante[-1].endswith((".", "?", "!")))
        if coupe:
            sortie.append(f"[{horodatage(debut)}] {' '.join(courante)}")
            courante = []
        if not courante:
            debut = m["start"]
        courante.append(m["text"].strip())
        fin_prec = m["end"] if m.get("end") is not None else m["start"]
    if courante:
        sortie.append(f"[{horodatage(debut)}] {' '.join(courante)}")
    return sortie
