#!/usr/bin/env python3
"""yi_agent : fait tourner les skills et agents du pack « yi » avec n'importe quel modèle compatible OpenAI.

Aucune dépendance (bibliothèque standard seulement). À poser à la racine du dossier equipe-agents-youtube.

Fournisseurs prêts à l'emploi (--fournisseur) : gemini, groq, openrouter, ollama, ou perso (YI_API_BASE).
La clé se range dans une variable d'environnement (YI_API_KEY), jamais dans un fichier du kit.

Usage :
    python yi_agent.py --fournisseur gemini --travail C:\\mes-videos\\machaine
puis, dans la conversation : /yi:demarrer, /yi:emballer, /yi:ecrire ... ; /quitter pour sortir.
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent
WINDOWS = os.name == "nt"
MAX_SORTIE = 12000       # caractères renvoyés au modèle par outil (les modèles gratuits ont peu de contexte)
MAX_ETAPES = 40          # allers-retours outils par tour
COMMANDES_OK = {"yi", "ffmpeg", "ffprobe"}

FOURNISSEURS = {   # base, modèle par défaut (à vérifier : les offres gratuites changent souvent)
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai", "gemini-2.5-flash"),
    "groq": ("https://api.groq.com/openai/v1", "llama-3.3-70b-versatile"),
    "openrouter": ("https://openrouter.ai/api/v1", "meta-llama/llama-3.3-70b-instruct:free"),
    "ollama": ("http://localhost:11434/v1", "qwen2.5:7b"),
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
    {"name": "agent", "description": "Délègue une tâche à un agent du kit (dossier agents/), qui rend un rapport.",
     "parameters": {"type": "object", "properties": {"name": {"type": "string"}, "task": {"type": "string"}},
                    "required": ["name", "task"]}},
]
LECTURE_SEULE = {"read_file", "list_dir", "grep"}

PREAMBULE = """Tu es l'assistant d'un créateur YouTube et tu suis à la lettre le skill ci-dessous.
Règles de l'environnement :
- Réponds en français.
- Dossier du kit (${{CLAUDE_PLUGIN_ROOT}}) : {racine}
- Dossier de travail du créateur : {travail} (les chemins relatifs partent de là ; tu n'y écris que là).
- Tes outils : read_file, list_dir, grep, write_file, run (yi, ffmpeg, ffprobe), ask_user, agent.
- La commande `yi` s'appelle avec run, par exemple run(["yi", "etat", "<dossier>"]).
- Chaque décision se pose au créateur avec ask_user, UNE question à la fois, puis tu attends sa réponse.
- Tu n'as ni navigateur ni recherche web : si le skill en demande, dis-le au créateur et propose l'alternative manuelle.
- N'invente jamais le résultat d'une commande : lance-la et lis sa sortie.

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


def executer(ctx, nom, a, autorises, profondeur):
    if nom not in autorises:
        return f"outil indisponible : {nom}"
    try:
        if nom == "read_file":
            lignes = ctx.chemin(a["path"]).read_text(encoding="utf-8", errors="replace").splitlines()
            d, f = a.get("debut") or 1, a.get("fin") or len(lignes)
            return tronquer("\n".join(f"{i}\t{l}" for i, l in enumerate(lignes[d - 1:f], d)))
        if nom == "list_dir":
            p = ctx.chemin(a["path"])
            return "\n".join(sorted(e.name + ("/" if e.is_dir() else "") for e in p.iterdir())) or "(vide)"
        if nom == "grep":
            rx, base, sortie = re.compile(a["pattern"]), ctx.chemin(a["path"]), []
            for f in ([base] if base.is_file() else base.rglob("*")):
                if f.is_file() and f.suffix.lower() in {".md", ".txt", ".json", ".toml", ".py", ".js"}:
                    for i, l in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                        if rx.search(l):
                            sortie.append(f"{f}:{i}:{l}")
                            if len(sortie) >= 200:
                                return tronquer("\n".join(sortie))
            return tronquer("\n".join(sortie)) or "aucun résultat"
        if nom == "write_file":
            p = ctx.chemin(a["path"], ecriture=True)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(a["content"], encoding="utf-8")
            return f"écrit : {p}"
        if nom == "run":
            argv = a["argv"]
            if isinstance(argv, str):
                argv = [s.strip('"') for s in shlex.split(argv, posix=not WINDOWS)]
            if not argv or Path(argv[0]).stem not in COMMANDES_OK:
                return f"commande refusée : seules {sorted(COMMANDES_OK)} sont autorisées"
            if Path(argv[0]).stem == "yi":
                argv = [sys.executable, str(RACINE / "bin" / "yi")] + argv[1:]
            env = dict(os.environ, PYTHONUTF8="1")
            r = subprocess.run(argv, cwd=ctx.travail, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=1800, env=env)
            return tronquer(f"code {r.returncode}\n{r.stdout}{('STDERR:\n' + r.stderr) if r.stderr.strip() else ''}")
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

class Modele:
    def __init__(self, base, cle, modele):
        self.url, self.cle, self.modele = base.rstrip("/") + "/chat/completions", cle, modele

    def appeler(self, messages, outils):
        corps = {"model": self.modele, "messages": messages,
                 "tools": [{"type": "function", "function": o} for o in outils], "temperature": 0.3}
        for essai in range(6):
            req = urllib.request.Request(self.url, json.dumps(corps).encode("utf-8"), {
                "Content-Type": "application/json", "Authorization": f"Bearer {self.cle or 'none'}",
                "User-Agent": "yi-agent/1.0", "Accept": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    return json.load(r)["choices"][0]["message"]
            except urllib.error.HTTPError as e:
                detail = e.read().decode("utf-8", "replace")[:400]
                if e.code in (429, 500, 502, 503) and essai < 5:
                    attente = 5 * 2 ** essai
                    print(f"  (limite ou erreur {e.code}, nouvel essai dans {attente}s)")
                    time.sleep(attente)
                    continue
                raise SystemExit(f"Le fournisseur a répondu {e.code} : {detail}")
            except urllib.error.URLError as e:
                raise SystemExit(f"Impossible de joindre {self.url} : {e.reason}")


def boucle(modele, ctx, messages, autorises, profondeur=0):
    """Tourne jusqu'à ce que le modèle réponde sans appeler d'outil. Renvoie son texte."""
    outils = [o for o in OUTILS if o["name"] in autorises]
    for _ in range(MAX_ETAPES):
        msg = modele.appeler(messages, outils)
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
            res = executer(ctx, f["name"], args, autorises, profondeur) if args or f["name"] == "list_dir" \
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
    messages = [{"role": "system", "content": PREAMBULE.format(racine=RACINE, travail=ctx.travail) + corps},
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


def main():
    global MODELE_GLOBAL
    charger_env(RACINE, Path.cwd())
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fournisseur", default=os.environ.get("YI_FOURNISSEUR", "gemini"),
                    help="gemini, groq, openrouter, ollama, ou perso (avec YI_API_BASE)")
    ap.add_argument("--modele", default=os.environ.get("YI_MODELE"))
    ap.add_argument("--travail", default=os.getcwd(), help="dossier de la chaîne (où vivent profil et vidéos)")
    args = ap.parse_args()

    if args.fournisseur == "perso":
        base, defaut = os.environ.get("YI_API_BASE", ""), ""
    elif args.fournisseur in FOURNISSEURS:
        base, defaut = FOURNISSEURS[args.fournisseur]
    else:
        raise SystemExit(f"fournisseur inconnu : {args.fournisseur}")
    base = os.environ.get("YI_API_BASE", base)
    nom_modele = args.modele or defaut
    cle = os.environ.get("YI_API_KEY", "")
    if not base or not nom_modele:
        raise SystemExit("il manque l'adresse (YI_API_BASE) ou le modèle (--modele)")
    if not cle and args.fournisseur != "ollama":
        raise SystemExit("Il manque la clé : dans PowerShell, lance  $env:YI_API_KEY = \"ta-clé\"  puis relance.")

    MODELE_GLOBAL = Modele(base, cle, nom_modele)
    ctx = Contexte(args.travail)
    print(f"yi_agent · {args.fournisseur} · {nom_modele} · travail : {ctx.travail}")
    print("Skills :", ", ".join("/yi:" + s for s in liste_skills()), "· /quitter pour sortir\n")

    messages, autorises = [], {o["name"] for o in OUTILS}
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
        m = re.match(r"^/(?:yi:)?(\w+)\s*(.*)$", ligne)
        if m and m.group(1) in liste_skills():
            _, corps = lire_md(RACINE / "skills" / m.group(1) / "SKILL.md")
            messages = [{"role": "system", "content": PREAMBULE.format(racine=RACINE, travail=ctx.travail) + corps}]
            ligne = m.group(2) or f"Lance /yi:{m.group(1)}."
        elif not messages:
            print("Commence par un skill, par exemple /yi:demarrer")
            continue
        messages.append({"role": "user", "content": ligne})
        print(f"\n{boucle(MODELE_GLOBAL, ctx, messages, autorises)}\n")


if __name__ == "__main__":
    main()