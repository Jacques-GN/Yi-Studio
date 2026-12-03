"""La revue d'une version du montage par le créateur, et le passage à la version suivante.

`poser` pose la carte de revue (aperçu à regarder, retours au timecode dans la régie, deux champs « Cette vidéo » et
« Le style ») et une carte de choix par passage qui a plusieurs propositions rendues ; elle refuse si la porte du passage
n'est pas ouverte. `suivante` ouvre le passage suivant, y recopie le plan et y applique les choix déjà répondus, et
rassemble les retours dans `retours.json` : ceux de « Cette vidéo » dans `retours`, ceux de « Le style » dans `style`,
que `apprendre.py` transforme en règles validées par le créateur.
"""
import json

from ..cartes import lire_reponse, poser as poser_carte
from ..contrat import ContratInvalide
from ..controles import dossier_passage
from ..projet import ecrire_json
from . import scenes as S


# Les deux champs de la page de revue (décision 54) : un retour vaut pour cette vidéo, ou pour toutes les suivantes.
PORTEES = [{"cle": "video", "libelle": "Cette vidéo"}, {"cle": "style", "libelle": "Le style"}]


class PorteNonOuverte(ContratInvalide):
    pass


def _version(relatif):
    return int(relatif.rsplit("/v", 1)[1])


def _format(doc):
    """Le format d'image de la revue, parmi ceux du contrat, au plus proche du cadre du document."""
    largeur, hauteur = float(doc.get("largeur") or 1920), float(doc.get("hauteur") or 1080)
    ratios = {"16:9": 16 / 9, "9:16": 9 / 16, "1:1": 1.0, "4:5": 0.8}
    return min(ratios, key=lambda f: abs(ratios[f] - largeur / hauteur))


def _bornes(element):
    """(debut, fin) d'un élément ou d'un son, ou None si le document ne donne pas les deux : une piste ne montre que ce
    qui a une place dans le temps."""
    debut, fin = element.get("debut"), element.get("fin")
    if debut is None or fin is None or float(fin) <= float(debut):
        return None
    return float(debut), float(fin)


def contexte(projet, doc, dossier):
    """Ce que la régie montre en plus de la vidéo : le transcript à suivre mot à mot, les chapitres du plan, la durée, le
    format, et de quoi dessiner les pistes de la timeline (éléments visuels et sons du montage). Chaque champ n'est là
    que si son fichier existe : une revue reste posable sur un montage partiel."""
    contexte = {"format": _format(doc)}
    derush = doc.get("derush")
    if derush and projet.chemin(f"{derush}/mots.json").is_file():
        contexte["transcription"] = f"{derush}/mots.json"
    contexte["scenes"] = [{"t_s": s["debut"], "libelle": s.get("intention") or s.get("fonction") or s["id"]}
                          for s in doc["scenes"]]
    if doc.get("largeur") and doc.get("hauteur"):
        contexte["cadre"] = {"largeur": doc["largeur"], "hauteur": doc["hauteur"]}
    if doc.get("format"):
        contexte["nom_format"] = doc["format"]
    # Les pistes de la timeline : MOTION pour le motion design et les images, SOUS-TITRE pour les textes de scène.
    scenes_par_id = {s["id"]: s for s in doc["scenes"]}
    elements, motion, sous_titres = [], [], []
    for e in doc.get("elements") or []:
        bornes = _bornes(e)
        if not bornes:
            continue
        element = {"id": e["id"], "type": e["type"], "debut": bornes[0], "fin": bornes[1],
                   "scene": e.get("scene")}
        elements.append(element)
        if e["type"] == "texte" and e.get("sous_titre"):
            scene = scenes_par_id.get(e.get("scene"), {})
            sous_titres.append({**element, "texte": scene.get("texte", "")})
        else:
            motion.append(element)
    contexte["elements"] = elements
    contexte["motion"] = motion
    contexte["sous_titres"] = sous_titres
    contexte["son"] = [{"id": s["id"], "type": s["type"], "debut": bornes[0], "fin": bornes[1]}
                       for s in (doc.get("son") or []) for bornes in [_bornes(s)] if bornes]
    rapport = dossier / "rapport.json"
    if rapport.is_file():
        duree = json.loads(rapport.read_text(encoding="utf-8")).get("duree_voix_s")
        if duree:
            contexte["duree_s"] = duree
    return contexte


def poser(projet):
    relatif = dossier_passage(projet, "monter")
    dossier = projet.chemin(relatif)
    porte = dossier / "porte.json"
    if not porte.is_file() or not json.loads(porte.read_text(encoding="utf-8"))["ok"]:
        raise PorteNonOuverte(f"la porte de {relatif} n'est pas ouverte : lance `yi monter controler` et corrige d'abord")
    n = _version(relatif)
    doc = S.lire(dossier / "scenes.json")
    options = [("valider", "Valider"), ("retoucher", "Retoucher")]
    if (dossier / "apercu.mp4").is_file():
        revue = {"video": f"{relatif}/apercu.mp4", "portees": PORTEES, "valider": "valider", "envoyer": "retoucher",
                 **contexte(projet, doc, dossier)}
        if (dossier / "planche.jpg").is_file():
            revue["affiche"] = f"{relatif}/planche.jpg"
        carte = poser_carte(projet, f"monter-v{n}-revue", "monter", f"On garde le montage v{n} ?", options, True,
                            type_="revue", revue=revue)
    else:   # montage sans aperçu rendu : la carte de choix v1 suffit
        montre = [f"{relatif}/planche.jpg"] if (dossier / "planche.jpg").is_file() else []
        carte = poser_carte(projet, f"monter-v{n}-revue", "monter", f"On garde le montage v{n} ?", options, True, montre)
    cartes = [carte["id"]]
    for s in doc["scenes"]:
        for p in s.get("passages", []):
            lettres = sorted(p.get("propositions", {}))
            fichiers = [f"{relatif}/variantes/{p['id']}-{x}.mp4" for x in lettres]
            if len(lettres) < 2 or not all(projet.chemin(f).is_file() for f in fichiers):
                continue
            carte = poser_carte(projet, f"monter-v{n}-{p['id']}", "monter",
                                f"Quelle proposition pour « {p['intention']} » ?",
                                [(x, f"Proposition {x.upper()}") for x in lettres], True, fichiers)
            cartes.append(carte["id"])
    return cartes


def suivante(projet):
    """Ouvre etapes/monter/v<N+1>/ avec le plan de v<N>, les choix A/B/C répondus et les retours. Renvoie un résumé."""
    precedent = dossier_passage(projet, "monter")
    n = _version(precedent)
    doc = json.loads(projet.chemin(f"{precedent}/scenes.json").read_text(encoding="utf-8"))
    choix, retours, style = {}, [], []
    for s in doc["scenes"]:
        for p in s.get("passages", []):
            reponse = lire_reponse(projet, f"monter-v{n}-{p['id']}") if p.get("propositions") else None
            if reponse is not None:
                p["choisie"] = reponse["valeur"]
                choix[p["id"]] = reponse["valeur"]
                if reponse.get("texte"):
                    retours.append({"passage": p["id"], "texte": reponse["texte"]})
    revue = lire_reponse(projet, f"monter-v{n}-revue")
    if revue is not None:
        retours.insert(0, {"revue": revue["valeur"], "texte": revue.get("texte", "")})
        for retour in revue.get("retours", []):
            (style if retour.get("portee") == "style" else retours).append(retour)
    _, relatif = projet.nouvelle_version("monter")
    ecrire_json(projet.chemin(f"{relatif}/scenes.json"), S.valider_structure(doc))
    ecrire_json(projet.chemin(f"{relatif}/retours.json"), {"depuis": precedent, "choix": choix, "retours": retours,
                                                             "style": style})
    projet.journal("etape", etape="monter", statut="en_cours", depuis=precedent, choix=choix)
    return {"passage": relatif, "depuis": precedent, "choix": choix, "retours": len(retours), "style": len(style)}
