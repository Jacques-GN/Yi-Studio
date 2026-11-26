"""La diffusion d'une vidéo sur les plateformes : un plan validé, puis une publication notée par plateforme.

L'assistant écrit `etapes/diffuser/v<N>/plan.json` ; ce module le vérifie, le traduit pour la voie choisie et note ce
qui a été publié. Deux voies, choisies dans `[diffusion] voie` :

- `navigateur` (par défaut) : l'assistant pose la vidéo lui-même dans le studio de chaque plateforme, dans le
  navigateur du créateur déjà connecté. Rien ne passe par ce module, sauf la note de chaque publication.
- `postiz` : la CLI officielle de Postiz (`postiz upload`, `postiz posts:create`), en cloud ou auto-hébergé
  (`POSTIZ_API_URL`). `postiz_commandes` écrit les commandes ; le code de Postiz n'est jamais repris.

Rien ne part sans la réponse du créateur à la carte du plan, et une publication déjà notée ne se relance pas.
"""
import json
import os
import shlex
import shutil
import subprocess
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from .contrat import ContratInvalide
from .controles import controle, dossier_passage
from .projet import ecrire_json, maintenant
from .reglages import ReglagesInvalides, charger

VOIES = ("navigateur", "postiz")
VISIBILITES = ("public", "unlisted", "private")
# Longueurs maximales des textes, repères des plateformes au 20/10/2026 : à revérifier quand une plateforme refuse.
LIMITES = {
    "youtube": {"titre": 100, "texte": 5000},
    "tiktok": {"texte": 2200},
    "instagram": {"texte": 2200},
    "facebook": {"texte": 63206},
    "linkedin": {"texte": 3000},
    "x": {"texte": 280},
    "threads": {"texte": 500},
}
VERTICALES = {"tiktok", "instagram"}          # une vidéo horizontale y est acceptée, mais mal servie
STATUTS = ("programme", "publie", "brouillon", "erreur")


class EnvoiImpossible(RuntimeError):
    pass


def voie(reglages=None):
    r = reglages if reglages is not None else charger()
    valeur = r["diffusion"]["voie"]
    if valeur not in VOIES:
        raise ReglagesInvalides(f"diffusion.voie : {valeur!r}, attendu parmi {list(VOIES)}")
    return valeur


# Le plan

def _date(valeur):
    if valeur == "maintenant":
        return None
    try:
        quand = datetime.fromisoformat(str(valeur).replace("Z", "+00:00"))
    except ValueError:
        raise ContratInvalide(f"plan : date {valeur!r}, attendu « maintenant » ou une date ISO avec fuseau") from None
    if quand.tzinfo is None:
        raise ContratInvalide("plan : la date doit porter son fuseau (par exemple 2026-10-22T18:00:00+02:00)")
    return quand


def lire_plan(projet):
    relatif = dossier_passage(projet, "diffuser")
    fichier = projet.chemin(f"{relatif}/plan.json")
    if not fichier.is_file():
        raise ContratInvalide(f"{relatif}/plan.json absent : écris d'abord le plan de diffusion")
    return relatif, json.loads(fichier.read_text(encoding="utf-8"))


def valider(projet, reglages=None, maintenant_=None):
    """Vérifie le plan ; renvoie (relatif, plan, controles). Une erreur de forme lève ContratInvalide."""
    from .media import sonder
    relatif, plan = lire_plan(projet)
    if not isinstance(plan, dict) or not isinstance(plan.get("publications"), list) or not plan["publications"]:
        raise ContratInvalide("plan : `publications` doit être une liste non vide")
    controles = []
    quand = _date(plan.get("date", "maintenant"))
    if quand is not None:
        futur = quand > (maintenant_ or datetime.now(timezone.utc))
        controles.append(controle("date", futur, quand.isoformat(), "dans le futur"))
    video = plan.get("video")
    if not isinstance(video, str) or not projet.chemin(video).is_file():
        raise ContratInvalide(f"plan : vidéo introuvable ({video!r}), chemin relatif au dossier vidéo")
    format_ = (sonder(projet.chemin(video), reglages).get("video") or {})
    horizontale = format_.get("largeur", 0) > format_.get("hauteur", 0)
    if plan.get("miniature") is not None and not projet.chemin(plan["miniature"]).is_file():
        raise ContratInvalide(f"plan : miniature introuvable ({plan['miniature']!r})")
    vues = set()
    for i, pub in enumerate(plan["publications"], 1):
        nom = f"publication {i}"
        if not isinstance(pub, dict) or pub.get("plateforme") not in LIMITES:
            raise ContratInvalide(f"{nom} : plateforme parmi {sorted(LIMITES)}")
        p = pub["plateforme"]
        if p in vues:
            raise ContratInvalide(f"{nom} : {p} apparaît deux fois")
        vues.add(p)
        texte = pub.get("texte", "")
        if not isinstance(texte, str) or (p != "youtube" and not texte.strip()):
            raise ContratInvalide(f"{nom} ({p}) : `texte` non vide")
        controles.append(controle(f"{p}_texte", len(texte) <= LIMITES[p]["texte"], len(texte),
                                  f"≤ {LIMITES[p]['texte']} caractères"))
        if p == "youtube":
            titre = pub.get("titre", "")
            if not isinstance(titre, str) or not titre.strip():
                raise ContratInvalide(f"{nom} (youtube) : `titre` non vide")
            controles.append(controle("youtube_titre", len(titre) <= LIMITES[p]["titre"], len(titre),
                                      f"≤ {LIMITES[p]['titre']} caractères"))
            if pub.get("visibilite", "public") not in VISIBILITES:
                raise ContratInvalide(f"{nom} (youtube) : visibilité parmi {list(VISIBILITES)}")
        if pub.get("video") is not None and not projet.chemin(pub["video"]).is_file():
            raise ContratInvalide(f"{nom} ({p}) : vidéo propre introuvable ({pub['video']!r})")
        if p in VERTICALES and horizontale and pub.get("video") is None:
            controles.append(controle(f"{p}_format", True, "horizontale", "verticale conseillée",
                                      "alerte : vidéo horizontale sur une plateforme verticale"))
    return relatif, plan, controles


# Les publications notées

def _publications(projet, relatif):
    f = projet.chemin(f"{relatif}/publications.json")
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def noter(projet, plateforme, statut, url="", detail=""):
    """Note le résultat d'une publication (une par plateforme) et l'inscrit au journal."""
    relatif, plan = lire_plan(projet)
    if plateforme not in {p["plateforme"] for p in plan["publications"]}:
        raise ContratInvalide(f"{plateforme} n'est pas dans le plan de diffusion")
    if statut not in STATUTS:
        raise ContratInvalide(f"statut parmi {list(STATUTS)}")
    notes = _publications(projet, relatif)
    notes[plateforme] = {"statut": statut, "url": url, "detail": detail, "quand": maintenant()}
    ecrire_json(projet.chemin(f"{relatif}/publications.json"), notes)
    projet.journal("etape", etape="diffuser", statut="en_cours", plateforme=plateforme, publication=statut, url=url)
    return notes[plateforme]


def controler(projet):
    """Les contrôles de la porte : chaque plateforme du plan a une publication programmée ou faite."""
    relatif, plan = lire_plan(projet)
    notes = _publications(projet, relatif)
    controles = []
    for pub in plan["publications"]:
        p = pub["plateforme"]
        note = notes.get(p)
        ok = note is not None and note["statut"] in ("programme", "publie")
        controles.append(controle(f"{p}_publication", ok, note["statut"] if note else "absente",
                                  "programmée ou publiée", (note or {}).get("url") or (note or {}).get("detail", "")))
    return controles


def deja_notee(projet, plateforme):
    relatif, _ = lire_plan(projet)
    note = _publications(projet, relatif).get(plateforme)
    return note is not None and note["statut"] in ("programme", "publie")


# La forme Postiz (CLI officielle et API publique compatible)

def reglages_plateforme(pub):
    """Les réglages propres à une plateforme, dans la forme documentée par la CLI de Postiz."""
    p = pub["plateforme"]
    if p == "youtube":
        return {"title": pub["titre"], "type": pub.get("visibilite", "public"), "selfDeclaredMadeForKids": "no",
                "tags": [{"value": t, "label": t} for t in pub.get("tags", [])]}
    if p == "tiktok":
        return {"privacy_level": pub.get("confidentialite", "PUBLIC_TO_EVERYONE"), "duet": True, "stitch": True,
                "content_posting_method": "DIRECT_POST"}
    if p == "instagram":
        return {"post_type": pub.get("type", "post")}
    return {}


def postiz_commandes(projet, comptes, reglages=None):
    """Les commandes de la CLI officielle `postiz` pour ce plan. `comptes` : {plateforme: identifiant d'intégration}."""
    r = reglages if reglages is not None else charger()
    relatif, plan, _ = valider(projet, r)
    quand = _date(plan.get("date", "maintenant")) or datetime.now(timezone.utc)
    lignes = ["# Diffusion par la CLI officielle de Postiz (POSTIZ_API_KEY ou `postiz auth:login` ;",
              "# POSTIZ_API_URL pour une instance auto-hébergée). Une ligne par plateforme.", "set -e"]
    if r["diffusion"]["postiz_url"]:
        lignes.append(f"export POSTIZ_API_URL={shlex.quote(r['diffusion']['postiz_url'])}")
    medias = {}
    for pub in plan["publications"]:
        p = pub["plateforme"]
        if p not in comptes:
            raise ContratInvalide(f"aucune intégration Postiz donnée pour {p} (`postiz integrations:list`)")
        if deja_notee(projet, p):
            lignes.append(f"# {p} : déjà publiée, rien à relancer")
            continue
        video = pub.get("video") or plan["video"]
        if video not in medias:
            var = f"MEDIA_{len(medias) + 1}"
            medias[video] = var
            lignes.append(f"{var}=$(postiz upload {shlex.quote(str(projet.chemin(video)))} | jq -r '.path')")
        texte = pub.get("texte") or ""
        commande = ["postiz", "posts:create", "-c", texte, "-s", quand.isoformat(), "-i", comptes[p]]
        reglages = reglages_plateforme(pub)
        if reglages:
            commande += ["--settings", json.dumps(reglages, ensure_ascii=False)]
        lignes.append(" ".join(shlex.quote(c) for c in commande) + f' -m "${medias[video]}"')
    return "\n".join(lignes) + "\n"



