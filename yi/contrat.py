"""Validation du contrat v1 du dossier vidéo (voir docs/CONTRAT.md).

Chaque fonction lève ContratInvalide avec un message lisible ; rien n'est réparé en silence.
"""
import re

from . import CONTRAT

TYPES_PROJET = {"video", "shorts", "pub"}
STATUTS_ETAPE = {"a_venir", "en_cours", "a_toi", "fait", "erreur"}
# « remplacee » et « retiree » (08/11/2026, v1.2) : une carte fermée sans réponse, remplacée par une plus récente du même
# sujet, ou retirée parce qu'elle n'est plus d'actualité. Un lecteur v1 traite tout ce qui n'est pas « ouverte » comme fermé.
STATUTS_CARTE = {"ouverte", "repondue", "remplacee", "retiree"}
FERMEES_SANS_REPONSE = {"remplacee", "retiree"}
SOURCES = {"regie", "chat"}
ID_VALIDE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,79}$")

# Proposition v1.1 (docs/CONTRAT.md) : champs facultatifs, un fichier v1 reste valide tel quel.
# « storyboard » : l'ancien éditeur de croquis (22/10/2026, retiré le jour même). Plus aucune commande ne pose ce type,
# mais un etat.json qui en contient une doit rester lisible ; la régie l'affiche comme une carte de choix.
# « tri » (31/10/2026) : une liste d'éléments (des moments, des extraits) à garder ou retirer un par un, avec une note.
# « visuel » (08/11/2026) : l'identité visuelle des cartes animées (yi/visuel.py) ; trois cartes réelles qui suivent
# en direct l'accent, le fond et le duo de polices choisis, et la réponse porte le choix (`visuel`).
TYPES_CARTE = {"choix", "revue", "storyboard", "tri", "visuel"}
COULEUR = re.compile(r"^#[0-9A-Fa-f]{6}$")
STATUTS_TRI = {"garder", "retirer"}
ID_ELEMENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$")
MAX_ELEMENTS_TRI = 300
TYPES_RETOUR = {"commentaire", "coupe", "dessin", "sous_titre"}
STATUTS_RETOUR_CONNU = {"ouvert", "corrige"}
FORMATS_REVUE = {"16:9", "9:16", "1:1", "4:5"}
LETTRE = re.compile(r"^[A-Z]$")
# « methode » (08/11/2026) : la méthode versionnée que suit l'étape d'un skill à méthodes (yi/methodes.py).
METHODE = re.compile(r"^v[1-9][0-9]*$")
DEVISE = re.compile(r"^[A-Z]{3}$")
MAX_RETOURS = 500
MAX_POINTS_DESSIN = 4000
# « lecture » (08/11/2026) : le texte que le créateur a lu (dicté) de bout en bout depuis l'onglet « Ma lecture » de la
# régie, avec ses changements ; une à deux minutes de voix tiennent en quelques milliers de caractères.
MAX_LECTURE = 20000
# « retraits » (09/11/2026) : la revue d'un dérush. Le lecteur lit les rushes bruts (`sources`, sur la ligne globale du
# dérush) et chaque retrait proposé est une zone de la barre ; la réponse dit, retrait par retrait, s'il est gardé.
CONFIANCES_RETRAIT = {"sure", "doute"}
STATUTS_RETRAIT = {"garder", "rejeter"}
MAX_RETRAITS = 1000


class ContratInvalide(ValueError):
    pass


def _exiger(condition, message):
    if not condition:
        raise ContratInvalide(message)


def _texte(valeur, nom):
    _exiger(isinstance(valeur, str) and valeur.strip(), f"{nom} doit être un texte non vide")


def identifiant(valeur, nom="id"):
    _exiger(isinstance(valeur, str) and ID_VALIDE.match(valeur),
            f"{nom} « {valeur} » invalide : minuscules, chiffres, - et _ seulement, 80 caractères au plus")


def chemin_relatif(valeur, nom="chemin"):
    _exiger(isinstance(valeur, str) and valeur and not valeur.startswith("/")
            and ".." not in valeur.split("/"), f"{nom} « {valeur} » doit être relatif au dossier vidéo")


def valider_projet(donnees):
    _exiger(isinstance(donnees, dict), "projet.json doit être un objet")
    _exiger(donnees.get("contrat") == CONTRAT, f"projet.json : contrat {CONTRAT} attendu")
    _exiger(donnees.get("type") in TYPES_PROJET, f"projet.json : type parmi {sorted(TYPES_PROJET)}")
    _texte(donnees.get("titre"), "projet.json : titre")
    identifiant(donnees.get("chaine"), "projet.json : chaine")
    _texte(donnees.get("cree"), "projet.json : cree")
    return donnees


def _nombre(valeur, nom, minimum=0.0):
    _exiger(isinstance(valeur, (int, float)) and not isinstance(valeur, bool) and valeur >= minimum,
            f"{nom} doit être un nombre supérieur ou égal à {minimum:g}")


def _texte_court(valeur, nom, longueur=5000):
    _exiger(isinstance(valeur, str) and len(valeur) <= longueur, f"{nom} doit être un texte de {longueur} caractères au plus")


def _liste(valeur, nom, maximum=200):
    _exiger(isinstance(valeur, list) and len(valeur) <= maximum, f"{nom} doit être une liste de {maximum} éléments au plus")
    return valeur


def _ids_uniques(elements, nom):
    vus = set()
    for element in elements:
        _exiger(element["id"] not in vus, f"{nom} en double : {element['id']}")
        vus.add(element["id"])
    return vus


def valider_revue(revue, valeurs_options):
    """La section `revue` d'une carte de type « revue » (proposition v1.1)."""
    _exiger(isinstance(revue, dict), "carte revue : `revue` doit être un objet")
    chemin_relatif(revue.get("video"), "revue : video")
    for cle in ("transcription", "affiche"):
        if revue.get(cle) is not None:
            chemin_relatif(revue[cle], f"revue : {cle}")
    if revue.get("format") is not None:
        _exiger(revue["format"] in FORMATS_REVUE, f"revue : format parmi {sorted(FORMATS_REVUE)}")
    if revue.get("duree_s") is not None:
        _nombre(revue["duree_s"], "revue : duree_s")
    for scene in _liste(revue.get("scenes", []), "revue : scenes", 500):
        _exiger(isinstance(scene, dict), "revue : chaque scène est un objet {t_s, libelle}")
        _nombre(scene.get("t_s"), "scène : t_s")
        _texte_court(scene.get("libelle", ""), "scène : libelle", 200)
    passages = _liste(revue.get("passages", []), "revue : passages")
    for passage in passages:
        _exiger(isinstance(passage, dict), "revue : chaque passage est un objet")
        identifiant(passage.get("id"), "passage : id")
        _nombre(passage.get("t_s"), "passage : t_s")
        if passage.get("fin_s") is not None:
            _nombre(passage["fin_s"], "passage : fin_s")
            _exiger(passage["fin_s"] > passage["t_s"], f"passage {passage['id']} : fin_s doit suivre t_s")
        _texte(passage.get("libelle"), "passage : libelle")
        options = _liste(passage.get("options"), "passage : options", 8)
        _exiger(len(options) >= 2, f"passage {passage['id']} : au moins deux propositions")
        lettres = set()
        for option in options:
            _exiger(isinstance(option, dict), "passage : chaque proposition est un objet {lettre, …}")
            _exiger(isinstance(option.get("lettre"), str) and LETTRE.match(option["lettre"]),
                    "proposition : lettre majuscule seule (A, B, C…)")
            _exiger(option["lettre"] not in lettres, f"passage {passage['id']} : lettre en double {option['lettre']}")
            lettres.add(option["lettre"])
            _texte_court(option.get("libelle", ""), "proposition : libelle", 200)
            for cle in ("image", "video"):
                if option.get(cle) is not None:
                    chemin_relatif(option[cle], f"proposition : {cle}")
        if passage.get("recommande") is not None:
            _exiger(passage["recommande"] in lettres, f"passage {passage['id']} : recommande parmi {sorted(lettres)}")
        # plusieurs lettres possibles, ou aucune (par exemple : un Short par ouverture gardée, aucun si rien ne va)
        _exiger(isinstance(passage.get("multiple", False), bool), f"passage {passage['id']} : multiple doit être vrai ou faux")
    _ids_uniques(passages, "passage")
    avis = _liste(revue.get("avis", []), "revue : avis")
    for question in avis:
        _exiger(isinstance(question, dict), "revue : chaque avis est un objet {id, t_s, question}")
        identifiant(question.get("id"), "avis : id")
        _nombre(question.get("t_s"), "avis : t_s")
        _texte(question.get("question"), "avis : question")
    _ids_uniques(avis, "avis")
    connus = _liste(revue.get("retours", []), "revue : retours", MAX_RETOURS)
    for retour in connus:
        _exiger(isinstance(retour, dict), "revue : chaque retour connu est un objet")
        identifiant(retour.get("id"), "retour connu : id")
        _nombre(retour.get("t_s"), "retour connu : t_s")
        _exiger(retour.get("type", "commentaire") in TYPES_RETOUR, f"retour connu : type parmi {sorted(TYPES_RETOUR)}")
        _texte_court(retour.get("note", ""), "retour connu : note")
        _exiger(retour.get("statut", "ouvert") in STATUTS_RETOUR_CONNU,
                f"retour connu : statut parmi {sorted(STATUTS_RETOUR_CONNU)}")
    _ids_uniques(connus, "retour connu")
    valider_sources_revue(revue.get("sources", []))
    retraits = _liste(revue.get("retraits", []), "revue : retraits", MAX_RETRAITS)
    for retrait in retraits:
        _exiger(isinstance(retrait, dict), "revue : chaque retrait est un objet {id, t_s, fin_s, texte, …}")
        identifiant(retrait.get("id"), "retrait : id")
        _nombre(retrait.get("t_s"), "retrait : t_s")
        _nombre(retrait.get("fin_s"), "retrait : fin_s")
        _exiger(retrait["fin_s"] > retrait["t_s"], f"retrait {retrait['id']} : fin_s doit suivre t_s")
        _texte(retrait.get("texte"), f"retrait {retrait['id']} : texte")
        for cle in ("avant", "apres", "raison", "type"):
            _texte_court(retrait.get(cle, ""), f"retrait {retrait['id']} : {cle}", 2000)
        _exiger(retrait.get("confiance", "sure") in CONFIANCES_RETRAIT,
                f"retrait {retrait['id']} : confiance parmi {sorted(CONFIANCES_RETRAIT)}")
    _ids_uniques(retraits, "retrait")
    portees = _liste(revue.get("portees", []), "revue : portees", 4)
    for portee in portees:
        _exiger(isinstance(portee, dict), "revue : chaque portée est un objet {cle, libelle}")
        identifiant(portee.get("cle"), "portée : cle")
        _texte(portee.get("libelle"), "portée : libelle")
    for cle, defaut in (("valider", "valider"), ("envoyer", "reprendre")):
        valeur = revue.get(cle, defaut)
        _exiger(valeur in valeurs_options, f"revue : {cle} « {valeur} » doit être une des options de la carte")
    return revue


def valider_sources_revue(sources):
    """Les rushes que lit le lecteur d'une revue, placés sur une seule ligne de temps (`debut_s`), sans rendu préalable.
    `son` : le son seul du même rush, lu si le navigateur ne sait pas lire l'image ; `depart_son_s` : l'instant du
    conteneur où commence le son (les temps de la revue sont comptés depuis ce départ)."""
    for source in _liste(sources, "revue : sources", 50):
        _exiger(isinstance(source, dict), "revue : chaque source est un objet {video, debut_s, duree_s}")
        chemin_relatif(source.get("video"), "source : video")
        _nombre(source.get("debut_s"), "source : debut_s")
        _nombre(source.get("duree_s"), "source : duree_s")
        if source.get("son") is not None:
            chemin_relatif(source["son"], "source : son")
        if source.get("depart_son_s") is not None:
            _nombre(source["depart_son_s"], "source : depart_son_s")
    debuts = [s["debut_s"] for s in sources]
    _exiger(debuts == sorted(debuts), "revue : sources rangées dans l'ordre de la ligne de temps")
    return sources


def valider_carte(carte):
    _exiger(isinstance(carte, dict), "une carte doit être un objet")
    identifiant(carte.get("id"), "carte : id")
    identifiant(carte.get("etape"), "carte : etape")
    _texte(carte.get("question"), "carte : question")
    options = carte.get("options")
    _exiger(isinstance(options, list) and options, "carte : au moins une option")
    valeurs = set()
    for option in options:
        _exiger(isinstance(option, dict), "carte : chaque option est un objet {valeur, libelle}")
        identifiant(option.get("valeur"), "option : valeur")
        _texte(option.get("libelle"), "option : libelle")
        _exiger(option["valeur"] not in valeurs, f"option en double : {option['valeur']}")
        valeurs.add(option["valeur"])
        # v1.1 : une option peut montrer son média (planche A/B/C) et porter une phrase d'explication.
        if option.get("montre") is not None:
            chemin_relatif(option["montre"], "option : montre")
        if option.get("detail") is not None:
            _texte_court(option["detail"], "option : detail", 500)
    _exiger(isinstance(carte.get("libre", False), bool), "carte : libre doit être vrai ou faux")
    for chemin in carte.get("montre", []):
        chemin_relatif(chemin, "carte : montre")
    _exiger(carte.get("statut") in STATUTS_CARTE, f"carte : statut parmi {sorted(STATUTS_CARTE)}")
    # v1.2 : sujet (une seule carte ouverte par étape et par sujet), carte remplacée ou retirée.
    if carte.get("sujet") is not None:
        identifiant(carte["sujet"], "carte : sujet")
    if carte.get("remplacee_par") is not None:
        identifiant(carte["remplacee_par"], "carte : remplacee_par")
        _exiger(carte["statut"] == "remplacee", "carte : remplacee_par réservé à une carte remplacée")
    if carte["statut"] == "remplacee":
        _exiger(carte.get("remplacee_par") is not None, "carte remplacée : remplacee_par attendu")
    if carte.get("fermee") is not None:
        _texte(carte["fermee"], "carte : fermee")
        _exiger(carte["statut"] in FERMEES_SANS_REPONSE, "carte : fermee réservé à une carte remplacée ou retirée")
    # v1.1 : type de carte, option recommandée, section de revue.
    type_ = carte.get("type", "choix")
    _exiger(type_ in TYPES_CARTE, f"carte : type parmi {sorted(TYPES_CARTE)}")
    if carte.get("recommande") is not None:
        _exiger(carte["recommande"] in valeurs, f"carte : recommande parmi {sorted(valeurs)}")
    if type_ == "revue":
        valider_revue(carte.get("revue"), valeurs)
    else:
        _exiger("revue" not in carte, "carte : `revue` réservé aux cartes de type « revue »")
    if type_ == "tri":
        _exiger(carte.get("libre") is True, "carte tri : libre doit être vrai (la note générale)")
        valider_tri(carte.get("tri"), valeurs)
    else:
        _exiger("tri" not in carte, "carte : `tri` réservé aux cartes de type « tri »")
    if type_ == "visuel":
        valider_section_visuel(carte.get("visuel"))
    else:
        _exiger("visuel" not in carte, "carte : `visuel` réservé aux cartes de type « visuel »")
    return carte


def _choix_visuel(choix, section, nom):
    _exiger(isinstance(choix, dict) and set(choix) == {"accent", "fond", "polices"},
            f"{nom} : objet {{accent, fond, polices}} attendu")
    _exiger(isinstance(choix["accent"], str) and COULEUR.match(choix["accent"]),
            f"{nom} : accent « {choix['accent']} » invalide, un code couleur #RRGGBB")
    fonds = {f["id"] for f in section["fonds"]}
    polices = {p["id"] for p in section["polices"]}
    _exiger(choix["fond"] in fonds, f"{nom} : fond parmi {sorted(fonds)}")
    _exiger(choix["polices"] in polices, f"{nom} : polices parmi {sorted(polices)}")


def valider_section_visuel(section):
    """La section `visuel` d'une carte de type « visuel » : le choix de départ, les fonds, les duos et les pastilles."""
    _exiger(isinstance(section, dict), "carte visuel : `visuel` doit être un objet")
    for cle in ("fonds", "polices"):
        liste = _liste(section.get(cle), f"visuel : {cle}", 12)
        _exiger(liste and all(isinstance(x, dict) and isinstance(x.get("id"), str) and ID_VALIDE.match(x["id"])
                              for x in liste), f"visuel : {cle}, une liste d'objets {{id, …}}")
        _ids_uniques(liste, f"visuel : {cle}")
    for pastille in _liste(section.get("accents", []), "visuel : accents", 24):
        _exiger(isinstance(pastille, str) and COULEUR.match(pastille), f"visuel : pastille « {pastille} » invalide")
    _choix_visuel(section.get("choix"), section, "visuel : choix")
    return section


def valider_reponse_visuel(choix, carte):
    """Le complément `visuel` d'une réponse : le choix fait dans la régie, parmi ceux que propose la carte."""
    _exiger(carte.get("type") == "visuel", "réponse : visuel réservé aux cartes de type « visuel »")
    _choix_visuel(choix, carte["visuel"], "réponse : visuel")
    return choix


def valider_tri(tri, valeurs_options):
    """La section `tri` d'une carte de type « tri » : les éléments à garder ou retirer un par un."""
    _exiger(isinstance(tri, dict), "carte tri : `tri` doit être un objet")
    elements = _liste(tri.get("elements"), "tri : elements", MAX_ELEMENTS_TRI)
    _exiger(elements, "tri : au moins un élément")
    for element in elements:
        _exiger(isinstance(element, dict), "tri : chaque élément est un objet")
        _exiger(isinstance(element.get("id"), str) and ID_ELEMENT.match(element["id"]),
                f"élément : id « {element.get('id')} » invalide (lettres, chiffres, - et _, 80 caractères au plus)")
        _texte(element.get("titre"), f"élément {element['id']} : titre")
        _texte_court(element["titre"], f"élément {element['id']} : titre", 200)
        for cle in ("media", "affiche"):
            if element.get(cle) is not None:
                chemin_relatif(element[cle], f"élément {element['id']} : {cle}")
        if element.get("depart_s") is not None:
            _nombre(element["depart_s"], f"élément {element['id']} : depart_s")
        if element.get("lien") is not None:
            _exiger(isinstance(element["lien"], str) and re.match(r"^https?://\S{3,500}$", element["lien"]),
                    f"élément {element['id']} : lien http(s) attendu")
        for cle, longueur in (("texte", 20000), ("pourquoi", 5000), ("recommandation", 500), ("meta", 200)):
            if element.get(cle) is not None:
                _texte_court(element[cle], f"élément {element['id']} : {cle}", longueur)
        for badge in _liste(element.get("badges", []), f"élément {element['id']} : badges", 12):
            _texte(badge, f"élément {element['id']} : badge")
            _texte_court(badge, f"élément {element['id']} : badge", 500)
    _ids_uniques(elements, "élément")
    if tri.get("explication") is not None:
        _texte_court(tri["explication"], "tri : explication", 20000)
    fini = tri.get("fini", "fini")
    _exiger(fini in valeurs_options, f"tri : fini « {fini} » doit être une des options de la carte")
    return tri


def valider_elements_tri(elements, carte):
    """Le complément `elements` d'une réponse (ou d'un brouillon) de tri : {id: {statut, note}}."""
    _exiger(carte.get("type") == "tri", "réponse : elements réservé aux cartes de type « tri »")
    _exiger(isinstance(elements, dict), "réponse : elements doit être un objet {element: {statut, note}}")
    connus = {e["id"] for e in carte["tri"]["elements"]}
    for ident, choix in elements.items():
        _exiger(ident in connus, f"réponse : élément inconnu « {ident} »")
        _exiger(isinstance(choix, dict) and set(choix) <= {"statut", "note"},
                f"réponse : élément {ident}, objet {{statut, note}} attendu")
        _exiger(choix.get("statut") is None or choix["statut"] in STATUTS_TRI,
                f"réponse : élément {ident}, statut parmi {sorted(STATUTS_TRI)} ou null")
        _texte_court(choix.get("note", ""), f"réponse : élément {ident}, note")
    return elements


VERSION_DANS_ID = re.compile(r"^(v[0-9]+|r[0-9]+|[0-9]{3,4}p)$")


def sujet_de(carte):
    """Le sujet d'une carte : le sien s'il est donné, sinon son identifiant sans ses marques de version
    (`monter-v41-revue` → `monter-revue`, `shorts-v1-pieges-rgpd-r3` → `shorts-pieges-rgpd`,
    `derush-v4-revue-360p` → `derush-revue`)."""
    if carte.get("sujet"):
        return carte["sujet"]
    morceaux = [m for m in carte["id"].split("-") if not VERSION_DANS_ID.match(m)]
    return "-".join(morceaux) or carte["id"]


def valider_etat(donnees):
    _exiger(isinstance(donnees, dict), "etat.json doit être un objet")
    _exiger(donnees.get("contrat") == CONTRAT, f"etat.json : contrat {CONTRAT} attendu")
    etapes = donnees.get("etapes")
    _exiger(isinstance(etapes, dict), "etat.json : etapes doit être un objet")
    for nom, etape in etapes.items():
        identifiant(nom, "etape")
        _exiger(isinstance(etape, dict), f"etape {nom} : objet attendu")
        _exiger(etape.get("statut") in STATUTS_ETAPE, f"etape {nom} : statut parmi {sorted(STATUTS_ETAPE)}")
        _exiger(isinstance(etape.get("version", 0), int) and etape.get("version", 0) >= 0,
                f"etape {nom} : version entière positive")
        _exiger(etape.get("methode") is None or (isinstance(etape["methode"], str) and METHODE.match(etape["methode"])),
                f"etape {nom} : methode de la forme v1, v2…")
    cartes = donnees.get("cartes")
    _exiger(isinstance(cartes, list), "etat.json : cartes doit être une liste")
    ids = set()
    for carte in cartes:
        valider_carte(carte)
        _exiger(carte["id"] not in ids, f"carte en double : {carte['id']}")
        ids.add(carte["id"])
    return donnees


def valider_reponse(donnees, carte=None):
    _exiger(isinstance(donnees, dict), "la réponse doit être un objet")
    identifiant(donnees.get("carte"), "réponse : carte")
    _exiger(donnees.get("source") in SOURCES, f"réponse : source parmi {sorted(SOURCES)}")
    _exiger(isinstance(donnees.get("texte", ""), str), "réponse : texte doit être un texte")
    if carte is not None:
        valeurs = {o["valeur"] for o in carte["options"]}
        _exiger(donnees.get("valeur") in valeurs, f"réponse : valeur parmi {sorted(valeurs)}")
        if donnees.get("texte") and not carte.get("libre", False):
            raise ContratInvalide("cette carte n'accepte pas de note libre")
        valider_complements_revue(donnees, carte)
        if "elements" in donnees:
            valider_elements_tri(donnees["elements"], carte)
        if "lecture" in donnees:
            valider_lecture(donnees["lecture"], carte)
        if "visuel" in donnees:
            valider_reponse_visuel(donnees["visuel"], carte)
    return donnees


COMPLEMENTS_REVUE = ("retours", "passages", "avis", "resolus", "retraits")
COMPLEMENTS_TRI = ("elements",)
COMPLEMENTS_CHOIX = ("lecture",)
COMPLEMENTS_VISUEL = ("visuel",)
COMPLEMENTS = COMPLEMENTS_REVUE + COMPLEMENTS_TRI + COMPLEMENTS_CHOIX + COMPLEMENTS_VISUEL


def accepte_lecture(carte):
    """Une carte de choix libre (un script, un plan à relire) peut recevoir la lecture du créateur ; une revue ou un tri
    ont leurs propres compléments."""
    return carte.get("type", "choix") not in ("revue", "tri", "visuel") and bool(carte.get("libre", False))


def valider_lecture(lecture, carte, vide_permis=False):
    """Le complément `lecture` d'une réponse (ou d'un brouillon) : le texte lu par le créateur, tel qu'il l'a dicté."""
    _exiger(accepte_lecture(carte), "réponse : lecture réservée aux cartes de choix libres (pas de revue ni de tri)")
    _texte_court(lecture, "réponse : lecture", MAX_LECTURE)
    _exiger(vide_permis or lecture.strip(), "réponse : lecture vide")
    return lecture


def _valider_traits(traits):
    _liste(traits, "dessin : traits", 200)
    _exiger(traits, "dessin : au moins un trait")
    points = 0
    for trait in traits:
        _exiger(isinstance(trait, list) and trait, "dessin : chaque trait est une liste de points [x, y]")
        for point in trait:
            _exiger(isinstance(point, list) and len(point) == 2
                    and all(isinstance(c, (int, float)) and not isinstance(c, bool) and -0.5 <= c <= 1.5 for c in point),
                    "dessin : un point est [x, y], relatif à l'image (0 à 1)")
        points += len(trait)
    _exiger(points <= MAX_POINTS_DESSIN, f"dessin : {MAX_POINTS_DESSIN} points au plus")


def valider_retour(retour, portees=()):
    """Un retour horodaté envoyé depuis la revue (proposition v1.1)."""
    _exiger(isinstance(retour, dict), "chaque retour est un objet")
    if retour.get("id") is not None:
        _exiger(isinstance(retour["id"], str) and 0 < len(retour["id"]) <= 80, "retour : id de 80 caractères au plus")
    type_ = retour.get("type")
    _exiger(type_ in TYPES_RETOUR, f"retour : type parmi {sorted(TYPES_RETOUR)}")
    _nombre(retour.get("t_s"), "retour : t_s")
    if type_ == "coupe" or retour.get("fin_s") is not None:
        _nombre(retour.get("fin_s"), "retour : fin_s")
        _exiger(retour["fin_s"] > retour["t_s"], "retour : fin_s doit suivre t_s")
    _texte_court(retour.get("note", ""), "retour : note")
    if retour.get("citation") is not None:
        _texte_court(retour["citation"], "retour : citation", 2000)
    if retour.get("fichier") is not None:
        chemin_relatif(retour["fichier"], "retour : fichier")
        _exiger(retour["fichier"].lower().endswith((".png", ".jpg", ".jpeg", ".webp")),
                "retour : fichier image PNG, JPEG ou WebP")
    if retour.get("portee") is not None:
        _exiger(retour["portee"] in portees, f"retour : portee parmi {sorted(portees)}")
    if retour.get("seulement_ici") is not None:     # le retour ne doit pas devenir une règle pour les vidéos suivantes
        _exiger(retour["seulement_ici"] is True, "retour : seulement_ici vaut true, ou est absent")
    if retour.get("propositions") is not None:
        _exiger(isinstance(retour["propositions"], int) and not isinstance(retour["propositions"], bool)
                and 2 <= retour["propositions"] <= 5, "retour : propositions entre 2 et 5")
    if type_ == "dessin":
        _valider_traits(retour.get("traits"))
        zone = retour.get("zone")
        if zone is not None:
            _exiger(isinstance(zone, dict) and set(zone) == {"x0", "x1", "y0", "y1"}
                    and all(isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 100
                            for v in zone.values())
                    and zone["x0"] <= zone["x1"] and zone["y0"] <= zone["y1"],
                    "dessin : zone {x0, x1, y0, y1} ordonnée, en pourcentages")
    elif not retour.get("note", "").strip() and type_ in {"commentaire", "sous_titre"}:
        raise ContratInvalide("retour : un commentaire ou un sous-titre corrigé a besoin d'un texte")
    return retour


def valider_complements_revue(donnees, carte):
    """Retours, choix des passages, avis et retours résolus : seulement pour une carte de type « revue »."""
    presents = [cle for cle in COMPLEMENTS_REVUE if cle in donnees]
    if not presents:
        return donnees
    _exiger(carte.get("type") == "revue", f"réponse : {', '.join(presents)} réservé aux cartes de type « revue »")
    revue = carte["revue"]
    portees = {p["cle"] for p in revue.get("portees", [])}
    for retour in _liste(donnees.get("retours", []), "réponse : retours", MAX_RETOURS):
        valider_retour(retour, portees)
    passages = {p["id"]: ({o["lettre"] for o in p["options"]}, p.get("multiple", False)) for p in revue.get("passages", [])}
    choix = donnees.get("passages", {})
    _exiger(isinstance(choix, dict), "réponse : passages doit être un objet {passage: lettre}")
    for passage, lettre in choix.items():
        _exiger(passage in passages, f"réponse : passage inconnu « {passage} »")
        lettres, multiple = passages[passage]
        if multiple:
            _exiger(isinstance(lettre, list) and len(set(lettre)) == len(lettre) and all(x in lettres for x in lettre),
                    f"réponse : passage {passage} à choix multiple, liste de lettres distinctes parmi {sorted(lettres)} "
                    f"(vide si aucune)")
        else:
            _exiger(isinstance(lettre, str) and lettre in lettres, f"réponse : passage {passage}, lettre parmi {sorted(lettres)}")
    questions = {a["id"] for a in revue.get("avis", [])}
    avis = donnees.get("avis", {})
    _exiger(isinstance(avis, dict), "réponse : avis doit être un objet {avis: oui|non}")
    for question, valeur in avis.items():
        _exiger(question in questions, f"réponse : avis inconnu « {question} »")
        _exiger(valeur in ("oui", "non"), f"réponse : avis {question}, oui ou non")
    connus = {r["id"] for r in revue.get("retours", [])}
    for ident in _liste(donnees.get("resolus", []), "réponse : resolus", MAX_RETOURS):
        _exiger(ident in connus, f"réponse : retour résolu inconnu « {ident} »")
    proposes = {r["id"] for r in revue.get("retraits", [])}
    decisions = donnees.get("retraits", {})
    _exiger(isinstance(decisions, dict), "réponse : retraits doit être un objet {retrait: {statut, note}}")
    for ident, decision in decisions.items():
        _exiger(ident in proposes, f"réponse : retrait inconnu « {ident} »")
        _exiger(isinstance(decision, dict) and decision.get("statut") in STATUTS_RETRAIT,
                f"réponse : retrait {ident}, statut parmi {sorted(STATUTS_RETRAIT)}")
        _exiger(set(decision) <= {"statut", "note"}, f"réponse : retrait {ident}, seulement statut et note")
        _texte_court(decision.get("note", ""), f"réponse : retrait {ident}, note", 2000)
    return donnees


def valider_cout(donnees):
    """Une ligne `cout` du journal (proposition v1.1) : une dépense réelle, hors abonnement."""
    _exiger(isinstance(donnees, dict), "coût : objet attendu")
    identifiant(donnees.get("etape"), "coût : etape")
    _nombre(donnees.get("montant"), "coût : montant")
    _exiger(isinstance(donnees.get("devise"), str) and DEVISE.match(donnees["devise"]), "coût : devise en trois lettres (USD, EUR…)")
    _texte_court(donnees.get("libelle", ""), "coût : libelle", 200)
    return donnees
