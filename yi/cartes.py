"""Les cartes : une décision qui attend l'humain, dans le chat ou dans la régie.

Une seule carte ouverte par étape et par sujet (v1.2) : poser une carte du même sujet qu'une carte encore ouverte la
remplace (statut « remplacee », jamais une réponse inventée) ; reposer la même question ne pose rien de neuf.
"""
import json
import os
import tempfile
import time

from . import presence
from .contrat import (COMPLEMENTS, FERMEES_SANS_REPONSE, ContratInvalide, _texte_court, accepte_lecture, identifiant,
                      sujet_de, valider_carte, valider_elements_tri, valider_lecture, valider_reponse)
from .projet import ecrire_json, maintenant

RENOUVELLEMENT_S = 30


class DejaRepondue(RuntimeError):
    pass


class CarteFermee(DejaRepondue):
    """La carte a été remplacée par une plus récente, ou retirée : on ne peut plus y répondre."""

    def __init__(self, carte):
        self.carte_id = carte["id"]
        self.remplacee_par = carte.get("remplacee_par")
        if self.remplacee_par:
            message = f"la carte « {carte['id']} » a été remplacée par « {self.remplacee_par} »"
        else:
            message = f"la carte « {carte['id']} » a été retirée : elle n'est plus d'actualité"
        super().__init__(message)


def _meme_question(a, b):
    cles = ("etape", "question", "options", "libre", "montre", "type", "revue", "tri", "visuel", "recommande")
    return all(a.get(k) == b.get(k) for k in cles)


def chemin_reponse(projet, carte_id):
    identifiant(carte_id, "carte")
    return projet.racine / "reponses" / f"{carte_id}.json"


def lire_reponse(projet, carte_id):
    chemin = chemin_reponse(projet, carte_id)
    if not chemin.is_file():
        return None
    return json.loads(chemin.read_text(encoding="utf-8"))


def remplacements_lus(etat):
    """Les cartes d'avant la v1.2 (sans `sujet` noté) encore ouvertes alors qu'une carte plus récente du même sujet et de
    la même étape a été posée depuis : {id: id de la plus récente}. Elles se lisent comme remplacées, sans que rien ne
    soit réécrit dans le dossier."""
    remplacees = {}
    for carte in etat["cartes"]:
        if carte["statut"] != "ouverte" or carte.get("sujet"):
            continue
        sujet = sujet_de(carte)
        suivantes = [c for c in etat["cartes"] if c["id"] != carte["id"] and c["etape"] == carte["etape"]
                     and sujet_de(c) == sujet and c.get("creee", "") > carte.get("creee", "")]
        if suivantes:
            remplacees[carte["id"]] = max(suivantes, key=lambda c: c.get("creee", ""))["id"]
    return remplacees


def cartes_lues(etat):
    """Les cartes telles que la régie les montre : celles d'avant la v1.2 dépassées par une plus récente deviennent
    « remplacee » (copies, l'état n'est pas modifié)."""
    remplacees = remplacements_lus(etat)
    return [dict(c, statut="remplacee", remplacee_par=remplacees[c["id"]], lue_remplacee=True) if c["id"] in remplacees
            else c for c in etat["cartes"]]


def trouver(etat, carte_id):
    for carte in etat["cartes"]:
        if carte["id"] == carte_id:
            return carte
    raise ContratInvalide(f"aucune carte « {carte_id} »")


def _medias(carte):
    """Tous les fichiers qu'une carte demande d'afficher (v1 : `montre` ; v1.1 : options, revue)."""
    yield from carte.get("montre", [])
    for option in carte["options"]:
        if option.get("montre"):
            yield option["montre"]
    revue = carte.get("revue") or {}
    for cle in ("video", "transcription", "affiche"):
        if revue.get(cle):
            yield revue[cle]
    for source in revue.get("sources", []):
        yield source["video"]
        if source.get("son"):
            yield source["son"]
    for passage in revue.get("passages", []):
        for option in passage["options"]:
            for cle in ("image", "video"):
                if option.get(cle):
                    yield option[cle]
    for element in (carte.get("tri") or {}).get("elements", []):
        if element.get("media"):
            yield element["media"]
        if element.get("affiche"):
            yield element["affiche"]


def _option(option):
    if isinstance(option, dict):
        return dict(option)
    valeur, libelle = option
    return {"valeur": valeur, "libelle": libelle}


def poser(projet, carte_id, etape, question, options, libre=False, montre=(), type_="choix", revue=None,
          recommande=None, tri=None, visuel=None, sujet=None, garder_ouverte=False):
    """Ajoute une carte ouverte et la rend. `options` : couples (valeur, libellé), ou objets {valeur, libelle, montre,
    detail} (v1.1).

    `type_`, `revue` et `recommande` sont les champs facultatifs de la proposition v1.1 (docs/CONTRAT.md) ; `tri` est
    la section d'une carte de type « tri », `visuel` celle d'une carte de type « visuel » (yi/visuel.py).

    v1.2 : une carte encore ouverte de la même étape et du même `sujet` (donné, sinon tiré de l'identifiant sans ses
    marques de version) passe en « remplacee » ; `garder_ouverte` la laisse ouverte. La même question déjà ouverte
    du même sujet (une commande relancée) n'en pose pas une seconde : la carte existante est rendue. Une étape déjà
    faite le reste."""
    carte = {
        "id": carte_id, "etape": etape, "question": question, "options": [_option(o) for o in options],
        "libre": bool(libre), "montre": list(montre), "statut": "ouverte", "creee": maintenant(),
    }
    if type_ != "choix":
        carte["type"] = type_
    if revue is not None:
        carte["revue"] = revue
    if tri is not None:
        carte["tri"] = tri
    if visuel is not None:
        carte["visuel"] = visuel
    if recommande is not None:
        carte["recommande"] = recommande
    carte["sujet"] = sujet or sujet_de(carte)
    carte = valider_carte(carte)
    for relatif in _medias(carte):
        if not projet.chemin(relatif).is_file():
            raise FileNotFoundError(f"fichier à montrer introuvable : {relatif}")
    remplacees = []
    with projet.modifier_etat() as etat:
        deja = next((c for c in etat["cartes"] if c["statut"] == "ouverte" and _meme_question(c, carte)
                     and sujet_de(c) == carte["sujet"] and (c["id"] == carte_id or not garder_ouverte)), None)
        if deja is not None:
            return deja   # la même question est déjà posée : rien de neuf, ni dans l'état ni au journal
        if any(c["id"] == carte_id for c in etat["cartes"]):
            raise ContratInvalide(f"la carte « {carte_id} » existe déjà")
        if not garder_ouverte:
            for ancienne in etat["cartes"]:
                if ancienne["statut"] == "ouverte" and ancienne["etape"] == etape and sujet_de(ancienne) == carte["sujet"]:
                    ancienne.update(statut="remplacee", remplacee_par=carte_id, fermee=carte["creee"])
                    remplacees.append(ancienne["id"])
        etat["cartes"].append(carte)
        etape_etat = etat["etapes"].setdefault(etape, {"statut": "a_venir", "version": 0, "message": ""})
        if etape_etat["statut"] != "fait":   # une question annexe sur une étape faite ne la rouvre pas
            etape_etat["statut"] = "a_toi"
    for ancienne in remplacees:
        projet.journal("carte_remplacee", carte=ancienne, etape=etape, par=carte_id)
    projet.journal("carte", carte=carte_id, etape=etape, question=question)
    return carte


def retirer(projet, carte_id):
    """Ferme une carte ouverte sans réponse, parce qu'elle n'est plus d'actualité (statut « retiree »)."""
    with projet.modifier_etat() as etat:
        carte = trouver(etat, carte_id)
        if carte["statut"] != "ouverte":
            raise DejaRepondue(f"la carte « {carte_id} » n'est plus ouverte ({carte['statut']})")
        carte.update(statut="retiree", fermee=maintenant())
    projet.journal("carte_retiree", carte=carte_id, etape=carte["etape"])
    return carte


def attente_vivante(projet, carte_id):
    """Un `yi attendre` de cette carte tourne-t-il encore (bail renouvelé, processus vivant) ?"""
    return presence.vivant(presence.lire(projet, f"attendre-{carte_id}"))


def _reprendre(etat, etape_nom):
    """La main revient à l'assistant : l'étape « à toi » sans autre carte ouverte passe en cours. Rend vrai si elle a
    changé (il faut alors l'écrire au journal)."""
    etape = etat["etapes"].get(etape_nom)
    encore = any(c["statut"] == "ouverte" and c["etape"] == etape_nom for c in etat["cartes"])
    if etape is not None and etape["statut"] == "a_toi" and not encore:
        etape["statut"] = "en_cours"
        return True
    return False


def repondre(projet, carte_id, valeur, texte="", source="chat", complements=None):
    """Écrit la réponse une seule fois (création exclusive) et marque la carte répondue.

    `complements` (v1.1, carte de type « revue ») : retours horodatés, choix des passages, avis, retours résolus.
    Carte de type « tri » : `elements` ({id: {statut, note}}). S'ils manquent (réponse donnée dans le chat), le brouillon
    enregistré par la régie les donne, et sa note générale sert de texte quand aucun texte n'est fourni.
    Carte de choix libre : `lecture`, le texte lu par le créateur (onglet « Ma lecture ») ; sans elle, celle du
    brouillon part avec la réponse."""
    complements = {k: v for k, v in (complements or {}).items() if v not in (None, [], {}, "")}
    inconnus = set(complements) - set(COMPLEMENTS)
    if inconnus:
        raise ContratInvalide(f"réponse : champs inconnus {sorted(inconnus)}")
    reprise = False
    with projet.modifier_etat() as etat:
        carte = trouver(etat, carte_id)
        if carte["statut"] in FERMEES_SANS_REPONSE:
            raise CarteFermee(carte)
        if carte["id"] in (dejas := remplacements_lus(etat)):
            raise CarteFermee(dict(carte, remplacee_par=dejas[carte["id"]]))
        if carte.get("type") == "tri":
            brouillon = lire_brouillon(projet, carte_id) or {}
            if "elements" not in complements and brouillon.get("elements"):
                complements["elements"] = brouillon["elements"]
            if not texte and brouillon.get("note"):
                texte = brouillon["note"]
        elif accepte_lecture(carte) and "lecture" not in complements:
            lecture = (lire_brouillon(projet, carte_id) or {}).get("lecture", "")
            if isinstance(lecture, str) and lecture.strip():
                complements["lecture"] = lecture
        reponse = valider_reponse({"carte": carte_id, "valeur": valeur, "texte": texte or "",
                                   "source": source, "quand": maintenant(), **complements}, carte)
        final = chemin_reponse(projet, carte_id)
        final.parent.mkdir(parents=True, exist_ok=True)
        fd, temporaire = tempfile.mkstemp(dir=final.parent, prefix=f".{final.name}.", suffix=".part")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(reponse, f, ensure_ascii=False, indent=1)
            f.write("\n")
        try:
            os.link(temporaire, final)
        except FileExistsError:
            raise DejaRepondue(f"la carte « {carte_id} » a déjà une réponse") from None
        finally:
            os.unlink(temporaire)
        carte["statut"] = "repondue"
        # La main revient à l'assistant s'il est là pour la prendre : réponse donnée dans le chat, ou `yi attendre` qui
        # tourne. Sinon l'étape reste « à toi » et la régie dit « Réponse envoyée, à reprendre dans ton assistant ».
        if source == "chat" or attente_vivante(projet, carte_id):
            reprise = _reprendre(etat, carte["etape"])
    projet.journal("reponse", carte=carte_id, valeur=valeur, source=source)
    if reprise:
        projet.journal("etape", etape=carte["etape"], statut="en_cours", message="", par="reponse")
    return reponse


# ---------- brouillon d'une carte de tri ou d'une lecture : gardé côté serveur, avant la réponse ----------

def chemin_brouillon(projet, carte_id):
    identifiant(carte_id, "carte")
    return projet.racine / "reponses" / "brouillons" / f"{carte_id}.json"


def lire_brouillon(projet, carte_id):
    chemin = chemin_brouillon(projet, carte_id)
    if not chemin.is_file():
        return None
    try:
        return json.loads(chemin.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def ecrire_brouillon(projet, carte_id, note="", elements=None, lecture=None):
    """Garde le travail en cours d'une carte ouverte (`reponses/brouillons/<carte>.json`), réécrit au fil de l'eau : le
    tri d'une carte de type « tri », ou la lecture dictée d'une carte de choix libre (`lecture`, onglet « Ma lecture »).
    Ce n'est pas une réponse : la carte reste ouverte et rien n'est écrit au journal."""
    elements = elements or {}
    _texte_court(note, "brouillon : note")
    with projet.verrou():
        carte = trouver(projet.etat(), carte_id)
        if lecture is None and carte.get("type") != "tri":
            raise ContratInvalide("seule une carte de type « tri », ou la lecture d'une carte de choix, garde un brouillon")
        if carte["statut"] != "ouverte":
            raise DejaRepondue(f"la carte « {carte_id} » a déjà une réponse")
        if lecture is None:
            valider_elements_tri(elements, carte)
            brouillon = {"carte": carte_id, "note": note, "elements": elements, "maj": maintenant()}
        else:
            if note or elements:
                raise ContratInvalide("brouillon de lecture : ni note ni éléments")
            valider_lecture(lecture, carte, vide_permis=True)
            brouillon = {"carte": carte_id, "lecture": lecture, "maj": maintenant()}
        ecrire_json(chemin_brouillon(projet, carte_id), brouillon)
    return brouillon


def attendre(projet, carte_id, delai_s=3600, intervalle_s=0.5):
    """Attend la réponse à une carte ; renvoie la réponse, ou lève TimeoutError après `delai_s`.

    Pendant l'attente, un bail (`.yi/presence/attendre-<carte>.json`) dit à `repondre` que quelqu'un écoute. Une carte
    remplacée ou retirée termine l'attente par CarteFermee (avec `remplacee_par`). La réponse reçue rend la main à
    l'assistant : l'étape « à toi » sans autre carte ouverte repasse en cours."""
    if (fermee := _fermee(projet.etat(), carte_id)) and lire_reponse(projet, carte_id) is None:
        raise CarteFermee(fermee)
    nom = f"attendre-{carte_id}"
    depuis = presence.tenir(projet, nom, os.getpid())
    limite = time.monotonic() + delai_s
    renouveler = time.monotonic() + RENOUVELLEMENT_S
    relire = time.monotonic() + 2
    try:
        while True:
            reponse = lire_reponse(projet, carte_id)
            if reponse is not None:
                _apres_reponse(projet, carte_id)
                return reponse
            if time.monotonic() > limite:
                raise TimeoutError(f"pas de réponse à « {carte_id} » après {delai_s:g} s")
            if time.monotonic() > relire:
                relire = time.monotonic() + 2
                if fermee := _fermee(projet.etat(), carte_id):
                    raise CarteFermee(fermee)
            if time.monotonic() > renouveler:
                renouveler = time.monotonic() + RENOUVELLEMENT_S
                presence.tenir(projet, nom, os.getpid(), depuis)
            time.sleep(intervalle_s)
    finally:
        presence.lacher(projet, nom)


def _fermee(etat, carte_id):
    """La carte si elle est fermée sans réponse (remplacée, retirée, ou dépassée par une plus récente), sinon None."""
    carte = next(c for c in cartes_lues(etat) if c["id"] == carte_id) if trouver(etat, carte_id) else None
    return carte if carte["statut"] in FERMEES_SANS_REPONSE else None


def _apres_reponse(projet, carte_id):
    etat = projet.etat()
    etape = trouver(etat, carte_id)["etape"]
    if not _reprendre(etat, etape):   # rien à changer : l'état n'est pas réécrit
        return
    with projet.modifier_etat() as etat:
        reprise = _reprendre(etat, etape)
    if reprise:
        projet.journal("etape", etape=etape, statut="en_cours", message="", par="attendre")
