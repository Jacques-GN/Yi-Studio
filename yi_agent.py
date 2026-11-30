#!/usr/bin/env python3
"""yi_agent : fait tourner les skills et agents du pack « yi » avec n'importe quel modèle compatible OpenAI.

Aucune dépendance (bibliothèque standard seulement). Le pack de skills et d'agents peut être n'importe où : indique son dossier
dans le .env (YI_PACK=C:\\chemin\\du\\pack).

Deux modes exclusifs, choisis dans le .env (YI_MODE) ou avec --mode : « gratuit » (OpenRouter :free, Google, NVIDIA NIM...)
ou « payant ». Un seul fournisseur et un seul modèle sont utilisés à la fois, jamais un mélange.
Les clés se rangent dans le .env (une variable par fournisseur) et ne doivent jamais être publiées.

Usage :
    python yi_agent.py --mode gratuit --travail C:\\mes-videos\\machaine
puis, dans la conversation : /yi:demarrer, /yi:emballer, /yi:ecrire ... ; /quitter pour sortir.
"""
import argparse
import datetime
import json
import os
import re
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.request
from itertools import islice
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent   # dossier de ce programme
RACINE = DOSSIER                            # dossier du pack (skills, agents, bin/yi) : fixé dans main()
WINDOWS = os.name == "nt"
MAX_SORTIE = 5000        # caractères renvoyés au modèle par outil (les offres gratuites ont peu de contexte)
MAX_ETAPES = 40          # allers-retours outils par tour
MEMOIRE_MAX = 3000       # caractères de mémoire injectés dans les consignes (garde le contexte court)
# `run` reste limité aux exécutables du pack. Les moteurs Node passent par leurs outils dédiés,
# pour ne pas permettre à un binaire « short » ou « page » du PATH de contourner le pont.
COMMANDES_OK = {"yi", "ffmpeg", "ffprobe"}

# nom : (adresse, variable de la clé, modèle gratuit par défaut, modèle payant par défaut)
# Les noms de modèles changent souvent : à vérifier chez le fournisseur, et à surcharger dans le .env.
PRESETS = {
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai", "GEMINI_API_KEY", "gemini-3.6-flash", "gemini-3.1-pro-preview"),
    "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY", "meta-llama/llama-3.3-70b-instruct:free", ""),
    "nvidia": ("https://integrate.api.nvidia.com/v1", "NVIDIA_API_KEY", "", ""),
    "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY", "qwen/qwen3.8-27b", ""),
    "ollama": ("http://localhost:11434/v1", "", "qwen2.5:7b", ""),
    "openai": ("https://api.openai.com/v1", "OPENAI_API_KEY", "", ""),
    "anthropic": ("https://api.anthropic.com/v1", "ANTHROPIC_API_KEY", "", "claude-sonnet-5-5"),
}

OUTILS = [
    {"name": "read_file", "description": "Lit un fichier texte (extrait possible par numéros de ligne).",
     "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "debut": {"type": "integer"},
                                                       "fin": {"type": "integer"}}, "required": ["path"]}},
    {"name": "list_dir", "description": "Liste un dossier.",
     "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "grep", "description": "Cherche une expression régulière dans les fichiers texte d'un dossier.",
     "parameters": {"type": "object", "properties": {"pattern": {"type": "string"}, "path": {"type": "string"}},
                     "required": ["pattern", "path"]}},
    {"name": "write_file", "description": "Écrit un fichier, uniquement dans le dossier de travail.",
     "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
                     "required": ["path", "content"]}},
    {"name": "run", "description": "Lance une commande autorisée : yi, ffmpeg ou ffprobe. Donne la liste des arguments, "
                                     "le premier élément étant le nom de la commande, par exemple [\"yi\", \"etat\", \"dossier\"].",
     "parameters": {"type": "object", "properties": {"argv": {"type": "array", "items": {"type": "string"}}},
                     "required": ["argv"]}},
    {"name": "ask_user", "description": "Pose UNE question au créateur et attend sa réponse. À utiliser pour chaque décision.",
     "parameters": {"type": "object", "properties": {"question": {"type": "string"}}, "required": ["question"]}},
    {"name": "memoire_lire", "description": "Lit la mémoire de la chaîne : profil mémorisé et préférences déjà dites par le créateur.",
     "parameters": {"type": "object", "properties": {}}},
    {"name": "memoire_ajouter", "description": "Note UNE préférence, correction ou décision DURABLE que le créateur vient d'exprimer "
                                                "(une phrase). Jamais une supposition, jamais une clé ou une information sensible.",
     "parameters": {"type": "object", "properties": {"texte": {"type": "string"},
                                                       "portee": {"type": "string", "description": "chaine, skill:<nom> ou video:<id>"}},
                     "required": ["texte"]}},
    {"name": "agent", "description": "Délègue une tâche à un agent du kit (dossier agents/), qui rend un rapport.",
     "parameters": {"type": "object", "properties": {"name": {"type": "string"}, "task": {"type": "string"}},
                     "required": ["name", "task"]}},
    {"name": "short", "description": "Lance le moteur Shorts (short.mjs) sur un projet : init, words, prepare, voix, regles, rough, render, audio, final, all, capture, stills, scenes, zones, externes. Le premier argument est la sous-commande, le second le dossier projet (relatif au dossier de travail), le reste sont les options.",
     "parameters": {"type": "object", "properties": {"argv": {"type": "array", "items": {"type": "string"}}},
                     "required": ["argv"]}},
    {"name": "page", "description": "Lance vision-web.mjs (détection visage MediaPipe dans Chrome) : faces <camDir> <out.json> | matte <camDir> <outDir> <jobFile> | fetch. Premier argument = commande.",
     "parameters": {"type": "object", "properties": {"argv": {"type": "array", "items": {"type": "string"}}},
                     "required": ["argv"]}},
]
LECTURE_SEULE = {"read_file", "list_dir", "grep", "memoire_lire"}

PREAMBULE = """Tu es l'assistant d'un créateur YouTube et tu suis à la lettre le skill ci-dessous.
Règles de l'environnement :
- Réponds en français.
- Dossier du kit (${{CLAUDE_PLUGIN_ROOT}}) : {racine}
- Dossier de travail du créateur : {travail} (les chemins relatifs partent de là ; tu n'y écris que là).
- Tes outils : read_file, list_dir, grep, write_file, run (yi, ffmpeg, ffprobe), short, page, ask_user, agent, memoire_lire, memoire_ajouter.
- La commande `yi` s'appelle avec run, par exemple run(["yi", "etat", "<dossier>"]).
- `short` : moteur Shorts (short.mjs) — init, words, prepare, voix, regles, rough, render, audio, final, all, capture, stills, scenes, zones, externes.
- `page` : vision-web.mjs (MediaPipe dans Chrome) — faces, matte, fetch.
- Chaque décision se pose au créateur avec ask_user, UNE question à la fois, puis tu attends sa réponse.
- Tu n'as ni navigateur ni recherche web : si le skill en demande, dis-le au créateur et propose l'alternative manuelle.
- N'invente jamais le résultat d'une commande : lance-la et lis sa sortie.
- Mémoire : le bloc MÉMOIRE en fin de consignes, s'il existe, contient ce que le créateur a déjà dit : respecte-le sans le redemander.
  Quand le créateur exprime une préférence, une correction ou une décision DURABLE, note-la avec memoire_ajouter (une phrase).
  Ne note jamais une supposition, une clé d'API ou une information sensible.

=== SKILL ===
"""


# ---------------------------------------------------------------- fichiers du kit

def lire_md(chemin):
    texte = Path(chemin).read_text(encoding="utf-8")
    meta, corps = {}, texte
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", texte, re.S)
    if m:
        for ligne in m.group(1).splitlines():
            if ":" in ligne:
                k, v = ligne.split(":", 1)
                meta[k.strip()] = v.strip()
        corps = m.group(2)
    return meta, corps.replace("${CLAUDE_PLUGIN_ROOT}", str(RACINE))


def liste_skills():
    return sorted(p.parent.name for p in (RACINE / "skills").glob("*/SKILL.md"))


# ---------------------------------------------------------------- outils

class Contexte:
    def __init__(self, travail):
        self.travail = Path(travail).resolve()
        self.travail.mkdir(parents=True, exist_ok=True)

    def chemin(self, p, ecriture=False):
        p = Path(p.replace("${CLAUDE_PLUGIN_ROOT}", str(RACINE)))
        cible = (p if p.is_absolute() else self.travail / p).resolve()
        racines = [self.travail] if ecriture else [self.travail, RACINE]
        if not any(cible == r or r in cible.parents for r in racines):
            raise PermissionError(f"chemin refusé (hors du dossier {'de travail' if ecriture else 'du kit ou de travail'}) : {cible}")
        return cible


def tronquer(texte):
    if len(texte) <= MAX_SORTIE:
        return texte
    return texte[:MAX_SORTIE // 2] + f"\n[... {len(texte) - MAX_SORTIE} caractères coupés ...]\n" + texte[-MAX_SORTIE // 2:]


def arguments_outil(a):
    """Les arguments d'un outil de commande, toujours sous forme de liste de chaînes."""
    argv = a.get("argv") or []
    if isinstance(argv, str):
        argv = shlex.split(argv, posix=not WINDOWS)
    return [str(x).strip('"') for x in argv]


def lancer_processus(argv, cwd, env=None, timeout=1800):
    """Lance un outil sans console interactive et ramène une sortie bornée au modèle.

    `stdin=DEVNULL` évite qu'un ffmpeg ou un script Node lise la conversation de l'agent ;
    UTF-8 et `errors=replace` évitent les plantages de décodage sous Windows."""
    r = subprocess.run(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return tronquer(f"code {r.returncode}\n{r.stdout}{('STDERR:\n' + r.stderr) if r.stderr.strip() else ''}")


# ---------------------------------------------------------------- mémoire persistante (dossier memoire/ de la chaîne)

CLES_SECRETES = re.compile(r"(sk-[A-Za-z0-9_\-]{10,}|nvapi-[A-Za-z0-9_\-]{10,}|gsk_[A-Za-z0-9]{10,}|AIza[0-9A-Za-z_\-]{20,}|\b[A-Za-z0-9]{32,}\b)")


def memoire_active():
    return os.environ.get("YI_MEMOIRE", "oui").strip().lower() not in ("non", "0", "off", "false")


def dossier_memoire(ctx):
    d = ctx.travail / "memoire"
    d.mkdir(parents=True, exist_ok=True)
    return d


def lire_memoire(ctx, limite=MEMOIRE_MAX):
    """Profil mémorisé de la chaîne + dernières préférences dites par le créateur (texte court)."""
    if not memoire_active():
        return ""
    d, morceaux = ctx.travail / "memoire", []
    f = d / "chaine.md"
    if f.is_file():
        morceaux.append("Profil de la chaîne :\n" + f.read_text(encoding="utf-8", errors="replace").strip()[:1500])
    f = d / "preferences.md"
    if f.is_file():
        lignes = [l for l in f.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
        if lignes:
            morceaux.append("Préférences et décisions durables :\n" + "\n".join(lignes[-25:])[-1500:])
    return "\n\n".join(morceaux)[:limite]


def ajouter_memoire(ctx, texte, portee):
    if not memoire_active():
        return "mémoire désactivée (YI_MEMOIRE=non)"
    texte = " ".join((texte or "").split())
    if not texte:
        return "rien à noter"
    if len(texte) > 300:
        return "trop long : résume en une phrase de 300 caractères maximum"
    if CLES_SECRETES.search(texte):
        return "refusé : on ne note jamais de clé ni de secret dans la mémoire"
    portee = (portee or "chaine").strip()[:40]
    f = dossier_memoire(ctx) / "preferences.md"
    if texte.lower() in (f.read_text(encoding="utf-8").lower() if f.is_file() else ""):
        return "déjà noté"
    with f.open("a", encoding="utf-8") as fh:
        fh.write(f"- [{datetime.date.today().isoformat()}] ({portee}) {texte}\n")
    return "noté"


def oublier_memoire(ctx, motif):
    f = ctx.travail / "memoire" / "preferences.md"
    if not f.is_file() or not motif.strip():
        return 0
    lignes = f.read_text(encoding="utf-8").splitlines()
    garde = [l for l in lignes if motif.lower() not in l.lower()]
    f.write_text("\n".join(garde) + ("\n" if garde else ""), encoding="utf-8")
    return len(lignes) - len(garde)


def sauver_session(ctx, skill, demande, reponse):
    """Garde de quoi reprendre : le skill en cours et le dernier échange (pas tout l'historique)."""
    if not memoire_active() or not skill:
        return
    (dossier_memoire(ctx) / "session.json").write_text(json.dumps({
        "skill": skill, "date": datetime.datetime.now().isoformat(timespec="seconds"),
        "demande": demande[:400], "reponse": reponse[:800]}, ensure_ascii=False, indent=1), encoding="utf-8")


def prompt_skill(ctx, corps):
    base = PREAMBULE.format(racine=RACINE, travail=ctx.travail) + corps
    rappel = lire_memoire(ctx)
    if rappel:
        base += "\n\n=== MÉMOIRE DE LA CHAÎNE (dite par le créateur : respecte-la) ===\n" + rappel
    return base


def executer(ctx, nom, a, autorises, profondeur):
    if nom not in autorises:
        return f"outil indisponible : {nom}"
    try:
        if nom == "read_file":
            # Ne pas charger un transcript ou un journal entier pour n'en montrer que vingt lignes.
            d = max(1, int(a.get("debut") or 1))
            f = a.get("fin")
            f = max(d - 1, int(f)) if f is not None else None
            with ctx.chemin(a["path"]).open(encoding="utf-8", errors="replace") as lignes:
                extrait = islice(enumerate(lignes, 1), d - 1, f)
                return tronquer("\n".join(f"{i}\t{l.rstrip(chr(13) + chr(10))}" for i, l in extrait))
        if nom == "list_dir":
            p = ctx.chemin(a["path"])
            return "\n".join(sorted(e.name + ("/" if e.is_dir() else "") for e in p.iterdir())) or "(vide)"
        if nom == "grep":
            rx, base, sortie = re.compile(a["pattern"]), ctx.chemin(a["path"]), []
            for f in ([base] if base.is_file() else base.rglob("*")):
                if f.is_file() and f.suffix.lower() in {".md", ".txt", ".json", ".toml", ".py", ".js"}:
                    with f.open(encoding="utf-8", errors="replace") as lignes:
                        for i, l in enumerate(lignes, 1):
                            if rx.search(l):
                                sortie.append(f"{f}:{i}:{l.rstrip()}")
                                if len(sortie) >= 200:
                                    return tronquer("\n".join(sortie))
            return tronquer("\n".join(sortie)) or "aucun résultat"
        if nom == "write_file":
            p = ctx.chemin(a["path"], ecriture=True)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(a["content"], encoding="utf-8")
            return f"écrit : {p}"
        if nom == "run":
            argv = arguments_outil(a)
            if not argv or Path(argv[0]).stem not in COMMANDES_OK:
                return f"commande refusée : seules {sorted(COMMANDES_OK)} sont autorisées"
            if Path(argv[0]).stem == "yi":
                argv = [sys.executable, str(RACINE / "bin" / "yi")] + argv[1:]
            return lancer_processus(argv, ctx.travail, dict(os.environ, PYTHONUTF8="1"))
        if nom in ("short", "page"):
            argv = arguments_outil(a)
            if not argv:
                return f"{nom} : argv vide"
            moteur = RACINE / "references" / "kit-short-viral" / "skills" / "shorts" / "engine" / (
                "short.mjs" if nom == "short" else "vision-web.mjs")
            if not moteur.is_file():
                return f"{moteur.name} introuvable : {moteur} (mission 1 non faite ?)"
            if nom == "short":
                if len(argv) < 2 or argv[0].startswith("-"):
                    return "short : attendu [sous-commande, projet, ...options]"
                # short.mjs fait path.resolve(argv[1]) : le projet doit être absolu, sinon il serait
                # cherché dans engine/ plutôt que dans le dossier de travail du créateur.
                projet = ctx.chemin(argv[1], ecriture=True)
                argv = [argv[0], str(projet), *argv[2:]]
            elif argv[0] in ("faces", "matte"):
                attendu = 3 if argv[0] == "faces" else 4
                if len(argv) != attendu:
                    return f"page {argv[0]} : {attendu - 1} chemin(s) attendu(s)"
                argv = [argv[0], *(str(ctx.chemin(p, ecriture=True)) for p in argv[1:])]
            # Le moteur résout ses propres imports depuis ENGINE ; cwd sert aux médias et au .env du créateur.
            env = dict(os.environ, PYTHONUTF8="1", SHORT_EDITING_HOME=os.environ.get("SHORT_EDITING_HOME") or str(ctx.travail))
            return lancer_processus(["node", str(moteur), *argv], ctx.travail, env)
        if nom == "memoire_lire":
            return lire_memoire(ctx) or "(mémoire vide)"
        if nom == "memoire_ajouter":
            return ajouter_memoire(ctx, a.get("texte", ""), a.get("portee", "chaine"))
        if nom == "ask_user":
            print(f"\n? {a['question']}")
            return input("> ").strip() or "(pas de réponse)"
        if nom == "agent":
            if profondeur >= 1:
                return "un agent ne peut pas en appeler un autre"
            return lancer_agent(ctx, a["name"], a["task"], profondeur + 1)
    except Exception as e:  # le modèle doit voir l'erreur pour se corriger
        return f"erreur : {type(e).__name__}: {e}"
    return "outil inconnu"


# ---------------------------------------------------------------- modèle

class ContexteTropGrand(Exception):
    """Le fournisseur refuse la requête parce qu'elle dépasse sa limite de tokens (HTTP 413)."""


class Modele:
    def __init__(self, base, cle, modele):
        self.url, self.cle, self.modele = base.rstrip("/") + "/chat/completions", cle, modele

    def appeler(self, messages, outils):
        corps = {"model": self.modele, "messages": messages,
                 "tools": [{"type": "function", "function": o} for o in outils], "temperature": 0.3}
        donnees = json.dumps(corps).encode("utf-8")   # les tentatives renvoient exactement la même requête
        for essai in range(8):
            req = urllib.request.Request(self.url, data=donnees, headers={
                "Content-Type": "application/json", "Authorization": f"Bearer {self.cle or 'none'}",
                "User-Agent": "yi-agent/1.0", "Accept": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    return json.load(r)["choices"][0]["message"]
            except urllib.error.HTTPError as e:
                detail = e.read().decode("utf-8", "replace")[:400]
                if e.code == 413:
                    raise ContexteTropGrand(detail)
                if e.code in (429, 500, 502, 503) and essai < 7:
                    try:
                        attente = min(float(e.headers.get("retry-after")) + 1, 90)
                    except (TypeError, ValueError):
                        attente = min(5 * 2 ** essai, 60)
                    print(f"  (limite ou erreur {e.code}, nouvel essai dans {attente:.0f}s)")
                    time.sleep(attente)
                    continue
                raise SystemExit(f"Le fournisseur a répondu {e.code} : {detail}")
            except urllib.error.URLError as e:
                raise SystemExit(f"Impossible de joindre {self.url} : {e.reason}")


RETIRE = "[résultat retiré pour économiser le contexte : relis le fichier si besoin]"


def estimer(messages, outils):
    """Estimation prudente du nombre de tokens (environ 3 caractères par token)."""
    return (len(json.dumps(messages, ensure_ascii=False)) + len(json.dumps(outils, ensure_ascii=False))) // 3


def compacter(messages, outils, budget):
    """Remplace les plus vieux résultats d'outils par une ligne, jusqu'à tenir dans le budget."""
    for m in messages[:-1]:
        if estimer(messages, outils) <= budget:
            return
        if m["role"] == "tool" and m["content"] != RETIRE:
            m["content"] = RETIRE
    # le plus récent résultat est encore trop gros : on le raccourcit
    dernier = messages[-1]
    if estimer(messages, outils) > budget and dernier["role"] == "tool":
        reste = max(800, len(dernier["content"]) - (estimer(messages, outils) - budget) * 3)
        dernier["content"] = dernier["content"][:int(reste)] + "\n[... coupé : limite du fournisseur ...]"


def boucle(modele, ctx, messages, autorises, profondeur=0):
    """Tourne jusqu'à ce que le modèle réponde sans appeler d'outil. Renvoie son texte."""
    outils = [o for o in OUTILS if o["name"] in autorises]
    budget = int(os.environ.get("YI_BUDGET", "4500"))   # tokens d'entrée visés par requête
    for _ in range(MAX_ETAPES):
        compacter(messages, outils, budget)
        try:
            msg = modele.appeler(messages, outils)
        except ContexteTropGrand as e:
            budget = int(budget * 0.7)
            print(f"  (requête trop grosse pour le fournisseur, je réduis le contexte à ~{budget} tokens)")
            if budget < 1500:
                raise SystemExit(f"Le fournisseur refuse même une requête minimale : {e}")
            continue
        messages.append({k: v for k, v in msg.items() if v is not None and k in ("role", "content", "tool_calls")})
        appels = msg.get("tool_calls") or []
        if not appels:
            return msg.get("content") or ""
        for ap in appels:
            f = ap["function"]
            try:
                args = json.loads(f.get("arguments") or "{}")
            except json.JSONDecodeError:
                args = {}
            if f["name"] != "ask_user":
                print(f"  · {f['name']} {json.dumps(args, ensure_ascii=False)[:110]}")
            res = executer(ctx, f["name"], args, autorises, profondeur) if args or f["name"] in ("list_dir", "memoire_lire") \
                else "arguments illisibles : renvoie un JSON valide"
            messages.append({"role": "tool", "tool_call_id": ap["id"], "content": res})
    return "(arrêt : trop d'étapes sans réponse finale ; relance ou précise ta demande)"


def lancer_agent(ctx, nom, tache, profondeur):
    fichier = RACINE / "agents" / f"{nom}.md"
    if not fichier.exists():
        return f"agent inconnu : {nom} (agents : {', '.join(p.stem for p in (RACINE / 'agents').glob('*.md'))})"
    meta, corps = lire_md(fichier)
    autorises = set(LECTURE_SEULE)
    if "Write" in meta.get("tools", "") or "Edit" in meta.get("tools", ""):
        autorises |= {"write_file"}
    if "Bash" in meta.get("tools", ""):
        autorises |= {"run"}
    print(f"  ▶ agent {nom}")
    messages = [{"role": "system", "content": prompt_skill(ctx, corps)},
                {"role": "user", "content": tache}]
    return boucle(MODELE_GLOBAL, ctx, messages, autorises, profondeur)


# ---------------------------------------------------------------- conversation

MODELE_GLOBAL = None


def charger_env(*dossiers):
    """Lit les fichiers .env (CLE=valeur) sans écraser les variables déjà définies dans PowerShell."""
    for d in dossiers:
        f = Path(d) / ".env"
        if not f.is_file():
            continue
        for ligne in f.read_text(encoding="utf-8-sig").splitlines():
            ligne = ligne.strip()
            if not ligne or ligne.startswith("#") or "=" not in ligne:
                continue
            k, v = ligne.split("=", 1)
            v = v.strip().strip('"').strip("'")
            if v and k.strip() not in os.environ:
                os.environ[k.strip()] = v


def trouver_pack():
    """Cherche le dossier du pack : YI_PACK, puis ./pack, puis ./equipe-agents-youtube, puis le dossier du programme."""
    candidats = []
    if os.environ.get("YI_PACK"):
        candidats.append(Path(os.environ["YI_PACK"]).expanduser())
    candidats += [DOSSIER / "pack", DOSSIER / "equipe-agents-youtube", DOSSIER]
    for c in candidats:
        if (c / "skills").is_dir() and (c / "bin").is_dir():
            return c.resolve()
    raise SystemExit("Je ne trouve pas le pack (dossier avec skills/ et bin/). Indique son chemin dans le .env : "
                     "YI_PACK=C:\\chemin\\du\\pack")


def configurer(args):
    """Choisit le mode (gratuit ou payant), puis le fournisseur, le modèle et la clé de CE mode seulement."""
    mode = (args.mode or os.environ.get("YI_MODE") or "gratuit").strip().lower()
    if mode not in ("gratuit", "payant"):
        raise SystemExit(f"mode inconnu : {mode} (gratuit ou payant)")
    pre = mode.upper()
    env = os.environ.get
    ancien = not args.fournisseur and not env(f"{pre}_FOURNISSEUR") and env("YI_FOURNISSEUR")  # ancien .env
    fourn = (args.fournisseur or env(f"{pre}_FOURNISSEUR") or env("YI_FOURNISSEUR") or "").strip().lower()
    if not fourn:
        raise SystemExit(f"Il manque {pre}_FOURNISSEUR dans le .env (gemini, openrouter, nvidia, groq, ollama, openai, anthropic ou perso).")
    if fourn == "perso":
        base, var, d_gratuit, d_payant = env(f"{pre}_API_BASE") or env("YI_API_BASE", ""), "YI_API_KEY", "", ""
    elif fourn in PRESETS:
        base, var, d_gratuit, d_payant = PRESETS[fourn]
        base = (env("YI_API_BASE") if ancien else env(f"{pre}_API_BASE")) or base
    else:
        raise SystemExit(f"fournisseur inconnu : {fourn}")
    modele = args.modele or env(f"{pre}_MODELE") or (env("YI_MODELE") if ancien else "") \
        or (d_gratuit if mode == "gratuit" else d_payant)
    cle = (env(var) if var else "") or env("YI_API_KEY", "")
    if not base or not modele:
        raise SystemExit(f"Il manque le modèle : indique {pre}_MODELE dans le .env.")
    if not cle and fourn != "ollama":
        raise SystemExit(f"Il manque la clé : indique {var} dans le .env.")
    if mode == "gratuit" and fourn == "openrouter" and not modele.endswith(":free"):
        raise SystemExit(f"Mode gratuit : le modèle OpenRouter « {modele} » n'est pas gratuit (il doit finir par :free). "
                         "Choisis un modèle :free, ou passe en mode payant.")
    return mode, fourn, base, modele, cle


def main():
    global MODELE_GLOBAL, RACINE
    charger_env(DOSSIER, Path.cwd())
    RACINE = trouver_pack()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", help="gratuit ou payant (sinon YI_MODE dans le .env)")
    ap.add_argument("--fournisseur", help="force le fournisseur du mode actif")
    ap.add_argument("--modele", help="force le modèle du mode actif")
    ap.add_argument("--travail", default=os.getcwd(), help="dossier de la chaîne (où vivent profil et vidéos)")
    args = ap.parse_args()
    mode, fourn, base, nom_modele, cle = configurer(args)

    MODELE_GLOBAL = Modele(base, cle, nom_modele)
    ctx = Contexte(args.travail)
    print(f"yi_agent · mode {mode.upper()} · {fourn} · {nom_modele} · travail : {ctx.travail}")
    print("Skills :", ", ".join("/yi:" + s for s in liste_skills()), "· /quitter pour sortir\n")

    if (ctx.travail / "memoire" / "session.json").is_file() and memoire_active():
        print("Une session précédente existe : tape /reprendre pour continuer. /memoire pour voir la mémoire.\n")
    messages, autorises, skill_courant = [], {o["name"] for o in OUTILS}, None
    while True:
        try:
            ligne = input("toi> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not ligne:
            continue
        if ligne in ("/quitter", "/exit", "/q"):
            break
        if ligne == "/memoire":
            print("\n" + (lire_memoire(ctx, 6000) or "(mémoire vide)") + "\n")
            continue
        if ligne.startswith("/oublier"):
            print(f"{oublier_memoire(ctx, ligne[len('/oublier'):].strip())} ligne(s) oubliée(s)\n")
            continue
        if ligne == "/reprendre":
            f = ctx.travail / "memoire" / "session.json"
            etat = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
            if etat.get("skill") not in liste_skills():
                print("Aucune session à reprendre.\n")
                continue
            _, corps = lire_md(RACINE / "skills" / etat["skill"] / "SKILL.md")
            messages, skill_courant = [{"role": "system", "content": prompt_skill(ctx, corps)}], etat["skill"]
            ligne = (f"Reprends où nous nous sommes arrêtés ({etat.get('date', '')}). Dernière demande du créateur : "
                     f"« {etat.get('demande', '')} ». Ta dernière réponse : « {etat.get('reponse', '')} ». "
                     "Vérifie l'état réel dans les fichiers avant de continuer.")
        else:
            m = re.match(r"^/(?:yi:)?(\w+)\s*(.*)$", ligne)
            if m and m.group(1) in liste_skills():
                _, corps = lire_md(RACINE / "skills" / m.group(1) / "SKILL.md")
                messages, skill_courant = [{"role": "system", "content": prompt_skill(ctx, corps)}], m.group(1)
                ligne = m.group(2) or f"Lance /yi:{m.group(1)}."
            elif not messages:
                print("Commence par un skill, par exemple /yi:demarrer")
                continue
        messages.append({"role": "user", "content": ligne})
        reponse = boucle(MODELE_GLOBAL, ctx, messages, autorises)
        sauver_session(ctx, skill_courant, ligne, reponse)
        print(f"\n{reponse}\n")


if __name__ == "__main__":
    main()