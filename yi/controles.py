"""Les portes mesurées : une étape n'est livrée que si ses contrôles passent.

Un contrôle mesure une chose précise (sonie, durée, format, synchro, fichiers attendus) et la compare à une valeur
attendue, lue dans les réglages ou donnée par le skill. Une porte réunit les contrôles d'un passage et s'écrit dans
`etapes/<etape>/v<N>/porte.json`, où la régie et le skill la lisent. Les seuils vivent ici et dans les réglages,
jamais dans la prose d'un skill.
"""
import json
from pathlib import Path

from .media import mesurer_sonie, sonder
from .projet import ecrire_json, maintenant
from .reglages import charger

ECART_SYNCHRO_MAX_S = 0.05     # écart toléré entre la durée de l'image et celle du son


def controle(nom, ok, mesure, attendu, detail=""):
    return {"nom": nom, "ok": bool(ok), "mesure": mesure, "attendu": attendu, "detail": detail}


def sonie(fichier, reglages=None):
    r = reglages if reglages is not None else charger()
    cible, tolerance, crete = r["son"]["sonie_lufs"], r["son"]["tolerance_lu"], r["son"]["crete_vraie_dbtp"]
    m = mesurer_sonie(fichier, r)
    ok_sonie = abs(m["lufs"] - cible) <= tolerance
    ok_crete = m["crete_vraie_dbtp"] <= crete + 0.1
    return [controle("sonie", ok_sonie, round(m["lufs"], 1), f"{cible} ± {tolerance} LUFS"),
            controle("crete_vraie", ok_crete, round(m["crete_vraie_dbtp"], 1), f"≤ {crete} dBTP")]


def duree(fichier, attendue_s, tolerance_s, reglages=None):
    mesuree = sonder(fichier, reglages)["duree_s"]
    return [controle("duree", abs(mesuree - attendue_s) <= tolerance_s, round(mesuree, 3),
                     f"{attendue_s} ± {tolerance_s} s")]


def format_video(fichier, largeur, hauteur, ips=None, reglages=None):
    video = sonder(fichier, reglages)["video"]
    if video is None:
        return [controle("format", False, None, f"{largeur}x{hauteur}", "aucune image dans le fichier")]
    mesure = f"{video['largeur']}x{video['hauteur']}@{video['ips']:g}"
    ok = (video["largeur"], video["hauteur"]) == (largeur, hauteur) and (ips is None or abs(video["ips"] - ips) < 0.01)
    attendu = f"{largeur}x{hauteur}" + (f"@{ips:g}" if ips else "")
    return [controle("format", ok, mesure, attendu)]


def synchro(fichier, reglages=None):
    infos = sonder(fichier, reglages)
    if infos["video"] is None or infos["audio"] is None:
        return [controle("synchro", False, None, "image et son", "il manque l'image ou le son")]
    dv, da = infos["video"]["duree_s"], infos["audio"]["duree_s"]
    if dv is None or da is None:
        return [controle("synchro", True, None, f"écart ≤ {ECART_SYNCHRO_MAX_S} s", "durées des flux non déclarées")]
    ecart = abs(dv - da)
    return [controle("synchro", ecart <= ECART_SYNCHRO_MAX_S, round(ecart, 3), f"écart ≤ {ECART_SYNCHRO_MAX_S} s")]


def fichiers(dossier, attendus):
    dossier = Path(dossier)
    manquants = [n for n in attendus if not (dossier / n).is_file()]
    return [controle("fichiers", not manquants, len(attendus) - len(manquants), len(attendus),
                     ("manquants : " + ", ".join(manquants)) if manquants else "")]


def dossier_passage(projet, etape):
    etat = projet.etat()
    if etape not in etat["etapes"] or not etat["etapes"][etape]["version"]:
        raise FileNotFoundError(f"l'étape {etape} n'a pas de passage ouvert : lance d'abord `yi version`")
    return f"etapes/{etape}/v{etat['etapes'][etape]['version']}"


def derniere_porte(projet, etape):
    """La porte du dernier passage de l'étape, ou None si ce passage n'en a pas."""
    try:
        relatif = dossier_passage(projet, etape)
    except FileNotFoundError:
        return None
    fichier = projet.chemin(f"{relatif}/porte.json")
    return json.loads(fichier.read_text(encoding="utf-8")) if fichier.is_file() else None


def porte(projet, etape, controles):
    """Écrit la porte du passage en cours de l'étape et renvoie {ok, controles, ...}."""
    relatif = dossier_passage(projet, etape)
    resultat = {"etape": etape, "passage": relatif, "quand": maintenant(), "ok": all(c["ok"] for c in controles),
                "controles": controles}
    ecrire_json(projet.chemin(f"{relatif}/porte.json"), resultat)
    projet.journal("porte", etape=etape, passage=relatif, ok=resultat["ok"],
                   echecs=[c["nom"] for c in controles if not c["ok"]])
    return resultat


def resume(resultat):
    lignes = [f"porte {resultat['etape']} ({resultat['passage']}) : {'ouverte' if resultat['ok'] else 'FERMÉE'}"]
    for c in resultat["controles"]:
        detail = f" · {c['detail']}" if c["detail"] else ""
        lignes.append(f"  {'ok ' if c['ok'] else 'NON'} {c['nom']:<12} {c['mesure']} (attendu {c['attendu']}){detail}")
    return "\n".join(lignes)
