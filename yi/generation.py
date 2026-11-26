"""Le générateur d'images et de vidéos choisi à l'installation : Google Labs (recommandé) ou l'abonnement Codex.

- `labs` : Flow ou Whisk, pilotés dans le navigateur par l'assistant avec le compte et l'abonnement du créateur. Rien ne
  passe par ce module : les skills suivent `skills/demarrer/references/images.md`.
- `codex` : l'outil intégré `image_gen` de Codex, compris dans l'abonnement ChatGPT. `yi image` le lance sans clé d'API
  (OPENAI_API_KEY est retirée de son environnement) et copie l'image produite dans le dossier vidéo. Codex ne génère pas
  de vidéo : une image s'anime alors avec Google Labs si le créateur y a accès, sinon avec le moteur de motion.

Jamais une API d'image payante, quel que soit le choix.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .reglages import ReglagesInvalides, charger, trouver
from .systeme import options_priorite_basse, priorite_basse

FOURNISSEURS = {"labs": "Google Labs (Flow, Whisk), dans le navigateur", "codex": "abonnement Codex (outil image_gen)"}
RECOMMANDE = "labs"
EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


class GenerateurIndisponible(RuntimeError):
    pass


def fournisseur(reglages=None):
    r = reglages if reglages is not None else charger()
    valeur = r["generation"]["fournisseur"]
    if valeur not in FOURNISSEURS:
        raise ReglagesInvalides(f"generation.fournisseur : {valeur!r}, attendu parmi {sorted(FOURNISSEURS)}")
    return valeur


def _codex_home():
    return Path(os.environ.get("CODEX_HOME") or "~/.codex").expanduser()


def etat_codex():
    """(prêt, détail) pour l'abonnement Codex, sans rien lancer de coûteux."""
    if shutil.which("codex") is None:
        return False, "Codex est introuvable : installe-le (npm i -g @openai/codex), puis `codex login`"
    if not (_codex_home() / "auth.json").is_file():
        return False, "Codex n'est pas connecté : lance `codex login` avec ton compte ChatGPT"
    return True, "Codex connecté"


def etat(reglages=None):
    choix = fournisseur(reglages)
    if choix == "labs":
        return {"fournisseur": choix, "pret": True, "detail": "ton assistant doit pouvoir piloter ton navigateur (dans Claude Code : l'extension Claude in Chrome) ; connexion à ton compte Google au premier usage"}
    pret, detail = etat_codex()
    return {"fournisseur": choix, "pret": pret, "detail": detail}


# Écrire le choix

def fichier_reglages():
    """Le yi.toml où écrire le choix : celui qui s'applique déjà, sinon ~/.config/yi/yi.toml."""
    return trouver() or Path("~/.config/yi/yi.toml").expanduser()


def ecrire_choix(valeur, fichier=None):
    """Écrit `[generation] fournisseur = "<valeur>"` sans toucher au reste du fichier."""
    if valeur not in FOURNISSEURS:
        raise ReglagesInvalides(f"générateur {valeur!r} : attendu parmi {sorted(FOURNISSEURS)}")
    fichier = Path(fichier) if fichier else fichier_reglages()
    lignes = fichier.read_text(encoding="utf-8").splitlines() if fichier.is_file() else []
    ligne = f'fournisseur = "{valeur}"'
    try:
        debut = next(i for i, l in enumerate(lignes) if l.strip() == "[generation]")
    except StopIteration:
        if lignes and lignes[-1].strip():
            lignes.append("")
        lignes += ["[generation]", ligne]
    else:
        fin = next((i for i in range(debut + 1, len(lignes)) if lignes[i].lstrip().startswith("[")), len(lignes))
        existante = next((i for i in range(debut + 1, fin) if lignes[i].split("=")[0].strip() == "fournisseur"), None)
        if existante is None:
            lignes.insert(debut + 1, ligne)
        else:
            lignes[existante] = ligne
    fichier.parent.mkdir(parents=True, exist_ok=True)
    fichier.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    charger(fichier)   # le fichier écrit doit rester lisible
    return fichier


def demander_choix(entree=input, sortie=sys.stdout):
    """La question posée par `yi installer` dans un terminal ; Entrée garde la recommandation."""
    print("Avec quoi générer les images et les vidéos ?", file=sortie)
    print("  1. Google Labs (Flow, Whisk), dans le navigateur : recommandé", file=sortie)
    print("  2. Ton abonnement Codex (images seulement, les vidéos passent par Labs ou le moteur de motion)", file=sortie)
    reponse = entree("Ton choix [1] : ").strip().lower()
    return {"": "labs", "1": "labs", "labs": "labs", "2": "codex", "codex": "codex"}.get(reponse, "labs")


# Générer avec Codex

def _consigne(prompt):
    return ("Utilise uniquement ton outil intégré image_gen pour générer une seule image. N'utilise jamais le script CLI "
            "de génération ni une clé OPENAI_API_KEY, et ne modifie aucun fichier. Si l'outil image_gen est indisponible, "
            "réponds seulement IMAGE_GEN_INDISPONIBLE. Image à générer :\n\n" + prompt)


def _images_depuis(depart):
    racine = _codex_home() / "generated_images"
    if not racine.is_dir():
        return []
    return sorted((f for f in racine.rglob("*") if f.suffix.lower() in EXTENSIONS and f.stat().st_mtime >= depart),
                  key=lambda f: f.stat().st_mtime)


def generer_image(prompt, sortie, references=(), reglages=None, delai_s=600):
    """Génère une image avec l'abonnement Codex et la copie dans `sortie`. Renvoie le chemin écrit."""
    r = reglages if reglages is not None else charger()
    if fournisseur(r) != "codex":
        raise GenerateurIndisponible("le générateur choisi est Google Labs : génère dans Flow ou Whisk, piloté dans le "
                                     "navigateur (voir skills/demarrer/references/images.md)")
    pret, detail = etat_codex()
    if not pret:
        raise GenerateurIndisponible(detail)
    sortie = Path(sortie)
    if sortie.suffix.lower() not in EXTENSIONS:
        raise ReglagesInvalides(f"{sortie.name} : extension parmi {sorted(EXTENSIONS)}")
    for ref in references:
        if not Path(ref).is_file():
            raise FileNotFoundError(f"image de référence introuvable : {ref}")
    env = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "OPENAI_BASE_URL")}
    commande = [shutil.which("codex") or "codex", "exec", "--skip-git-repo-check", "--sandbox", "read-only", "--color", "never"]
    for ref in references:
        commande += ["--image", str(ref)]
    commande.append(_consigne(prompt))
    depart = time.time() - 1
    try:
        fini = subprocess.run(priorite_basse(commande, r["machine"]["nice"]), env=env, **options_priorite_basse(), cwd=sortie.parent if sortie.parent.is_dir() else None,
                              capture_output=True, text=True, timeout=delai_s)
    except subprocess.TimeoutExpired as erreur:
        raise GenerateurIndisponible(f"Codex n'a rendu aucune image en {delai_s} s") from erreur
    images = _images_depuis(depart)
    if fini.returncode != 0 or not images:
        message = (fini.stdout + fini.stderr).strip().splitlines()[-3:]
        raise GenerateurIndisponible("Codex n'a produit aucune image" + (f" : {' / '.join(message)}" if message else ""))
    sortie.parent.mkdir(parents=True, exist_ok=True)
    source = images[-1]
    if source.suffix.lower() == sortie.suffix.lower():
        shutil.copyfile(source, sortie)
    else:
        from .media import executer
        executer(["ffmpeg", "-y", "-loglevel", "error", "-i", str(source), str(sortie)], r)
    return sortie
