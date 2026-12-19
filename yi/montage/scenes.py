"""`scenes.json` : le plan d'un montage, la seule chose que l'assistant écrit pour monter une vidéo.

Le fichier vit dans le passage `etapes/monter/v<N>/scenes.json`. L'assembleur le lit, résout les temps, place les plans
caméra, les habillages, les textes et le son, puis rend l'aperçu et la timeline. Aucun script par vidéo.

Schéma (version 1) :

    {
      "contrat_scenes": 1,
      "format": "face-camera-demos",              // un format de skills/monter/formats/
      "derush": "etapes/derush/v1",               // passage du dérush lu (voix.wav, mots.json, plan.json)
      "ips": 30, "largeur": 1920, "hauteur": 1080, // facultatifs : réglages [montage] et caméra par défaut
      "motion": "etapes/monter/motion",           // facultatif : racine du projet de motion (c'est la valeur par défaut)
      "camera": {                                 // facultatif
        "punch_in": true,                         // cadrage alterné aux jointures du dérush (défaut : celui du format)
        "angles": {"invite": {"fichier": "rushes/invite.mp4", "decalage": 0.0, "nom": "Lou"}},   // multicaméra : angle → rush
        "angle_defaut": "invite",
        "disposition": "plein" | "duo"            // duo : les deux angles côte à côte, celui qui parle en grand
      },
      "scenes": [{
        "id": "s01-accroche", "debut": 0, "fin": 6.2,
        "fonction": "accroche", "intention": "ce que le spectateur doit comprendre ou ressentir",
        "camera": "visible" | "a-couvrir" | "partielle",
        "plages_a_couvrir": [[1.2, 2.0]],
        "passages": [{"id": "p01", "debut": 0.4, "fin": 6.0, "intention": "…", "decision": "habiller" | "visage",
                      "raison": "…", "references": ["id1", "id2", "id3"],
                      "propositions": {"a": "e-p01-a", "b": "e-p01-b", "c": "e-p01-c"}, "choisie": "a"}]
      }],
      "elements": [{
        "id": "e-p01-a", "type": "insert" | "calque" | "motion" | "texte" | "carton" | "vignette" | "plan",
        "debut": {"mot": "Trois"}, "fin": 6.0,    // ou "duree" ; voir « Temps » plus bas
        "scene": "s01-accroche", "passage": "p01", "proposition": "a",
        "raccord": "glisse",                      // insert, calque, motion, texte, carton : voir « Raccords »
        "fichier": "medias/capture.png",          // insert, calque
        "entree": 0.0, "vitesse": 1.0, "zoom": [1.0, 1.0], "marge": 0.06,     // insert ; une capture ne zoome pas
        "surligne": "le texte exact cité",        // insert image : texte (ou liste de textes) à surligner
        "module": "p01-a",                        // motion : modules/<module>.js du projet de motion
        "texte": "Trois étapes suffisent", "accent": ["étapes"],              // texte, carton
        "mots": "exacts",                         // texte : ne prendre que les mots commencés dans l'intervalle (sous-titres)
        "sous_titre": true,                       // texte : police de texte (sans empattement), plus lisible en petit ;
                                                  //   défaut : 3 mots par ligne, placé plus haut, entrée franche
        "entree": "franche",                      // texte, carton : "monte" (défaut), "franche" (hard in), "machine" (type-on)
        "mots_par_groupe": 3,                     // texte, carton : mots par ligne (défaut 4, 3 pour un sous-titre et un carton)
        "son_entree": true,                       // texte, carton : un souffle (rôle transition) à l'entrée de chaque ligne
        "angle": "invite"                         // plan, vignette
      }],
      "son": [{"id": "m1", "type": "musique" | "bruitage", "fichier": "…", "debut": 0, "fin": 42.0,
               "entree": 0.0, "gain_db": -20, "fondu_entree": 0.5, "fondu_sortie": 1.5}],
      "ouverture": {"fichier": "etapes/monter/intro/versions/A/APERCU-A-720.mp4", "intention": "…"},  // facultatif
  "voix": {"nivellement": true, "gains_db": {"invite": 2.0}}   // facultatif
    }

Ouverture : une vidéo avec son propre son (l'intro « bande-annonce » d'un podcast) jouée AVANT la voix. Elle ne change pas
l'horloge du plan : tous les temps restent ceux de la voix, et l'assembleur colle l'ouverture devant le rendu.

Temps : un nombre de secondes sur l'horloge de la sortie du dérush, ou un mot de la voix :
`{"mot": "virales", "n": 0, "fin": false, "decalage": -0.1}` (la n-ième occurrence du mot après le début de la scène de
l'élément, ou après le début de la vidéo ; `fin` prend la fin du mot). Les scènes se suivent sans trou ni chevauchement
et couvrent toute la voix.

Types d'éléments : `insert` (média opaque plein cadre : vidéo ou image), `calque` (média transparent posé sur l'image),
`motion` (module du moteur de motion DOM, opaque ou transparent selon le module), `texte` (phrase centrée en bas, mot à mot
sur la voix, sur la caméra), `carton` (phrase centrée seule sur noir), `vignette` (angle de caméra en vignette en haut à
droite, pour les rires et les réactions), `plan` (angle de caméra plein cadre, multicaméra). Une proposition non choisie
d'un passage n'entre pas dans le film : elle sert à la revue A/B/C.

Textes et cartons : ils commencent 0,15 s avant leur premier mot et finissent 0,45 s après le dernier quand le plan leur
laisse plus de 0,5 s de vide autour (la résolution des temps les resserre, le plan n'est pas réécrit). Ils sont muets,
sauf `son_entree: true` qui pose un souffle court (rôle `transition` de la palette) à l'entrée de chaque ligne.

Captures et médias d'un autre format : un insert image avec `marge` est posé à l'échelle 1 − 2·marge, entier, sur un fond
plein (`[montage] fond_plein`) ; un insert dont le format n'est pas celui du cadre (un Short 9:16) est posé entier sur ce
même fond, jamais étiré ni recadré. Un calque de même taille d'image et de mêmes bornes qu'une capture (son entourage)
prend sa géométrie. `surligne` (insert image) : le kit lit l'image (OCR) et trace un surlignage translucide
(`[montage] surligne_couleur`) sur la boîte de chaque texte cité, de gauche à droite en 0,4 s, 0,3 s après le début ; un
texte introuvable donne une alerte et aucun surlignage.

Raccords (champ facultatif `raccord`, sur insert, calque, motion, texte et carton) : il dit comment l'élément entre.
`glisse` : il entre en glissant depuis la droite ; si un visuel finit au même instant, celui-ci sort par la gauche
(effet « pousse »). `zoom` : il entre de l'échelle 1,12 à 1 avec un flou de 18 à 0 px. `continuite` : rien n'est posé
(la carte motion assure elle-même la continuité avec la précédente). `burn` : un burn de pellicule sur la borne
(`[montage] burn`). Une transition dure `[montage] raccord_s`. Un élément suivi de la caméra sort en rejouant son entrée
à l'envers (`glisse`, `zoom`), ou sous un burn de sortie (`continuite`, `burn`). Sans `raccord`, la pose applique `glisse` et le signale. Les burns de `realisation.json` (bornes de partie)
et ceux des raccords `burn` sont les seuls burns du montage.
"""
import json
import re
import unicodedata
from pathlib import Path

from ..contrat import ContratInvalide, chemin_relatif, identifiant
from . import recettes as R

CONTRAT_SCENES = 1
TYPES = {"insert", "calque", "motion", "texte", "carton", "vignette", "plan"}
OPAQUES = {"insert", "carton", "plan"}          # couvrent la caméra (une motion opaque aussi, selon son module)
FONCTIONS = {"accroche", "promesse", "question", "explication", "demonstration", "preuve", "histoire", "respiration",
             "transition", "appel-action", "autre"}
CAMERAS = {"visible", "a-couvrir", "partielle"}
DECISIONS = {"habiller", "visage"}
RACCORDS = ("glisse", "zoom", "continuite", "burn")
AVEC_RACCORD = {"insert", "calque", "motion", "texte", "carton"}   # les éléments visuels qui ont une entrée
TEXTE_AVANCE_S = 0.15              # un texte commence tant avant son premier mot…
TEXTE_TRAINE_S = 0.45              # … et finit tant après le dernier…
TEXTE_VIDE_S = 0.5                 # … quand le plan lui laisse plus de tant de vide
DISPOSITIONS = {"plein", "duo"}    # plein : un angle plein cadre à la fois ; duo : les deux côte à côte, celui qui parle en grand
TYPES_SON = {"musique", "bruitage"}
ENTREES_TEXTE = ("monte", "franche", "machine")   # entrée des mots d'un texte : montée douce, hard in, type-on
ECART_COUVERTURE_S = 0.05          # trou ou chevauchement toléré entre deux scènes (arrondi à l'image)
MOTS_DITS_MIN = 0.8                # part des mots d'un texte qui doivent être prononcés pendant l'élément


class ScenesInvalides(ContratInvalide):
    pass


def _exiger(condition, message):
    if not condition:
        raise ScenesInvalides(message)


def normaliser_mot(texte):
    t = unicodedata.normalize("NFD", str(texte).lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[^a-z0-9'-]", "", t)
    return t.strip("'-")


def _est_temps(v):
    return (isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0) or (
        isinstance(v, dict) and isinstance(v.get("mot"), str) and v["mot"].strip()
        and set(v) <= {"mot", "n", "fin", "decalage"})


def valider_structure(doc):
    """Vérifie la forme du document (types, champs, identifiants). Lève ScenesInvalides au premier défaut."""
    _exiger(isinstance(doc, dict), "scenes.json doit être un objet")
    _exiger(doc.get("contrat_scenes") == CONTRAT_SCENES, f"scenes.json : contrat_scenes {CONTRAT_SCENES} attendu")
    inconnus = set(doc) - {"contrat_scenes", "format", "derush", "ips", "largeur", "hauteur", "motion", "camera", "scenes",
                           "elements", "son", "notes", "ouverture", "voix"}
    _exiger(not inconnus, f"scenes.json : champs inconnus {sorted(inconnus)}")
    _exiger(isinstance(doc.get("format"), str), "scenes.json : format manquant")
    chemin_relatif(doc.get("derush"), "scenes.json : derush")
    if "motion" in doc:
        chemin_relatif(doc["motion"], "scenes.json : motion")
    for champ in ("ips", "largeur", "hauteur"):
        if champ in doc:
            _exiger(isinstance(doc[champ], int) and doc[champ] > 0, f"scenes.json : {champ} entier positif")
    camera = doc.get("camera", {})
    _exiger(isinstance(camera, dict) and set(camera) <= {"punch_in", "angles", "angle_defaut", "disposition"},
            "scenes.json : camera = {punch_in, angles, angle_defaut, disposition}")
    _exiger(camera.get("disposition", "plein") in DISPOSITIONS, f"camera.disposition parmi {sorted(DISPOSITIONS)}")
    if camera.get("disposition") == "duo":
        _exiger(len(camera.get("angles", {})) == 2 and camera.get("angle_defaut") in camera.get("angles", {}),
                "camera.disposition duo : deux angles, dont angle_defaut (à gauche)")
    for nom, angle in camera.get("angles", {}).items():
        identifiant(nom, "angle")
        _exiger(isinstance(angle, dict) and "fichier" in angle and set(angle) <= {"fichier", "decalage", "nom"},
                f"angle {nom} : {{fichier, decalage, nom}} attendu")
        chemin_relatif(angle["fichier"], f"angle {nom} : fichier")
    if camera.get("angle_defaut") is not None:
        _exiger(camera["angle_defaut"] in camera.get("angles", {}), "camera.angle_defaut : angle inconnu")

    if "voix" in doc:
        vx = doc["voix"]
        _exiger(isinstance(vx, dict) and set(vx) <= {"nivellement", "gains_db"},
                "scenes.json : voix = {nivellement, gains_db}")
        _exiger(isinstance(vx.get("nivellement", False), bool), "voix.nivellement : vrai ou faux")
        gains = vx.get("gains_db", {})
        _exiger(isinstance(gains, dict) and all(n in camera.get("angles", {}) for n in gains),
                "voix.gains_db : {angle: gain en dB}, angles connus de camera")
        _exiger(all(isinstance(g, (int, float)) and abs(g) <= 12 for g in gains.values()),
                "voix.gains_db : gains entre -12 et +12 dB")

    if "ouverture" in doc:
        o = doc["ouverture"]
        _exiger(isinstance(o, dict) and "fichier" in o and set(o) <= {"fichier", "intention"},
                "scenes.json : ouverture = {fichier, intention}")
        chemin_relatif(o["fichier"], "ouverture : fichier")

    vus = set()
    scenes = doc.get("scenes")
    _exiger(isinstance(scenes, list) and scenes, "scenes.json : au moins une scène")
    for s in scenes:
        _exiger(isinstance(s, dict), "une scène est un objet")
        identifiant(s.get("id"), "scène : id")
        _exiger(s["id"] not in vus, f"identifiant en double : {s['id']}")
        vus.add(s["id"])
        _exiger(_est_temps(s.get("debut")) and _est_temps(s.get("fin")), f"scène {s['id']} : debut et fin sont des temps")
        _exiger(s.get("fonction") in FONCTIONS, f"scène {s['id']} : fonction parmi {sorted(FONCTIONS)}")
        _exiger(isinstance(s.get("intention"), str) and s["intention"].strip(), f"scène {s['id']} : intention écrite")
        _exiger(s.get("camera", "visible") in CAMERAS, f"scène {s['id']} : camera parmi {sorted(CAMERAS)}")
        for plage in s.get("plages_a_couvrir", []):
            _exiger(isinstance(plage, list) and len(plage) == 2 and all(_est_temps(x) for x in plage),
                    f"scène {s['id']} : plages_a_couvrir = [[debut, fin], …]")
        for p in s.get("passages", []):
            identifiant(p.get("id"), "passage : id")
            _exiger(p["id"] not in vus, f"identifiant en double : {p['id']}")
            vus.add(p["id"])
            _exiger(_est_temps(p.get("debut")) and _est_temps(p.get("fin")), f"passage {p['id']} : debut et fin")
            _exiger(p.get("decision") in DECISIONS, f"passage {p['id']} : decision habiller ou visage")
            _exiger(isinstance(p.get("intention"), str) and p["intention"].strip(), f"passage {p['id']} : intention")
            _exiger(isinstance(p.get("references", []), list), f"passage {p['id']} : references est une liste")
            props = p.get("propositions", {})
            _exiger(isinstance(props, dict) and set(props) <= {"a", "b", "c"}, f"passage {p['id']} : propositions a, b, c")
            if props:
                _exiger(p.get("choisie", "a") in props, f"passage {p['id']} : choisie parmi {sorted(props)}")

    ids_elements = set()
    for e in doc.get("elements", []):
        _exiger(isinstance(e, dict), "un élément est un objet")
        identifiant(e.get("id"), "élément : id")
        _exiger(e["id"] not in vus and e["id"] not in ids_elements, f"identifiant en double : {e['id']}")
        ids_elements.add(e["id"])
        _exiger(e.get("type") in TYPES, f"élément {e['id']} : type parmi {sorted(TYPES)}")
        _exiger(_est_temps(e.get("debut")), f"élément {e['id']} : debut est un temps")
        _exiger(_est_temps(e.get("fin")) or (isinstance(e.get("duree"), (int, float)) and e["duree"] > 0)
                or e["type"] == "motion", f"élément {e['id']} : fin ou duree")
        if e["type"] in ("insert", "calque"):
            chemin_relatif(e.get("fichier"), f"élément {e['id']} : fichier")
        if e["type"] == "motion":
            identifiant(e.get("module"), f"élément {e['id']} : module")
        if e["type"] in ("texte", "carton"):
            _exiger(e.get("texte") is None or isinstance(e["texte"], str), f"élément {e['id']} : texte")
            _exiger(isinstance(e.get("accent", []), list), f"élément {e['id']} : accent est une liste de mots")
            if "entree" in e:
                _exiger(e["entree"] in ENTREES_TEXTE, f"élément {e['id']} : entree parmi {list(ENTREES_TEXTE)}")
            if "mots_par_groupe" in e:
                _exiger(isinstance(e["mots_par_groupe"], int) and not isinstance(e["mots_par_groupe"], bool)
                        and 1 <= e["mots_par_groupe"] <= 6, f"élément {e['id']} : mots_par_groupe de 1 à 6")
            if "son_entree" in e:
                _exiger(isinstance(e["son_entree"], bool), f"élément {e['id']} : son_entree est un booléen")
        if e["type"] in ("plan", "vignette"):
            _exiger(e.get("angle") in camera.get("angles", {}), f"élément {e['id']} : angle inconnu")
        if "zoom" in e:
            _exiger(isinstance(e["zoom"], list) and len(e["zoom"]) == 2, f"élément {e['id']} : zoom = [début, fin]")
        if "raccord" in e:
            _exiger(e["type"] in AVEC_RACCORD, f"élément {e['id']} : raccord sur {sorted(AVEC_RACCORD)} seulement")
            _exiger(e["raccord"] in RACCORDS, f"élément {e['id']} : raccord parmi {list(RACCORDS)}")
        if "surligne" in e:
            textes = e["surligne"] if isinstance(e["surligne"], list) else [e["surligne"]]
            _exiger(e["type"] == "insert" and textes and all(isinstance(t, str) and t.strip() for t in textes),
                    f"élément {e['id']} : surligne = texte cité (ou liste de textes), sur un insert image")
        if "marge" in e:
            _exiger(isinstance(e["marge"], (int, float)) and 0 <= e["marge"] < 0.5,
                    f"élément {e['id']} : marge de 0 à 0,5")
        if e.get("proposition") is not None:
            _exiger(e["proposition"] in ("a", "b", "c") and e.get("passage"),
                    f"élément {e['id']} : une proposition a, b ou c appartient à un passage")
    for son in doc.get("son", []):
        identifiant(son.get("id"), "son : id")
        _exiger(son.get("type") in TYPES_SON, f"son {son['id']} : type musique ou bruitage")
        _exiger(isinstance(son.get("fichier"), str) and son["fichier"], f"son {son['id']} : fichier")
        _exiger(_est_temps(son.get("debut")), f"son {son['id']} : debut")
    return doc


def lire(chemin):
    return valider_structure(json.loads(Path(chemin).read_text(encoding="utf-8")))


# Résolution des temps ---------------------------------------------------------------------------------------------

class Horloge:
    """Résout un temps (nombre ou mot de la voix) en secondes sur l'horloge de la sortie."""

    def __init__(self, mots):
        self.mots = [(normaliser_mot(m["text"]), m["start"], m.get("end") or m["start"]) for m in mots]

    def temps(self, valeur, apres=0.0):
        if isinstance(valeur, (int, float)):
            return float(valeur)
        cible = normaliser_mot(valeur["mot"])
        trouves = [(d, f) for (m, d, f) in self.mots if m == cible and d >= apres - 0.3]
        n = int(valeur.get("n", 0))
        if n >= len(trouves):
            raise ScenesInvalides(f"mot absent de la voix : « {valeur['mot']} » n°{n} après {apres:.2f} s")
        debut, fin = trouves[n]
        return round((fin if valeur.get("fin") else debut) + float(valeur.get("decalage", 0.0)), 4)

    def entre(self, debut, fin):
        return [m for (m, d, _) in self.mots if d >= debut - 0.05 and d < fin]

    def resserrer(self, texte, debut, fin):
        """(début, fin) d'un texte ou d'un carton resserrés sur ses mots : TEXTE_AVANCE_S avant le premier mot écrit
        et dit pendant l'élément, TEXTE_TRAINE_S après le dernier, seulement quand le vide dépasse TEXTE_VIDE_S."""
        dits = [(m, d, f) for (m, d, f) in self.mots if debut - 0.05 <= d < fin]
        if texte:
            cibles = {normaliser_mot(x) for x in str(texte).split()} - {""}
            dits = [x for x in dits if x[0] in cibles]
        if not dits:
            return debut, fin
        avant = dits[0][1] - TEXTE_AVANCE_S - debut
        apres = fin - (dits[-1][2] + TEXTE_TRAINE_S)
        if avant >= TEXTE_VIDE_S:
            debut = round(debut + avant, 4)
        if apres >= TEXTE_VIDE_S:
            fin = round(fin - apres, 4)
        return debut, fin


def resoudre(doc, horloge):
    """Une copie du document où chaque temps est un nombre de secondes (scènes, passages, éléments, sons)."""
    sortie = json.loads(json.dumps(doc))
    debuts = {}
    precedente = 0.0
    for s in sortie["scenes"]:
        s["debut"] = horloge.temps(s["debut"], precedente)
        s["fin"] = horloge.temps(s["fin"], s["debut"])
        precedente = s["fin"]
        debuts[s["id"]] = s["debut"]
        s["plages_a_couvrir"] = [[horloge.temps(a, s["debut"]), horloge.temps(b, s["debut"])]
                                 for a, b in s.get("plages_a_couvrir", [])]
        for p in s.get("passages", []):
            p["debut"] = horloge.temps(p["debut"], s["debut"])
            p["fin"] = horloge.temps(p["fin"], p["debut"])
            p["scene"] = s["id"]
            debuts[p["id"]] = p["debut"]
    for e in sortie.get("elements", []):
        depart = debuts.get(e.get("passage")) or debuts.get(e.get("scene")) or 0.0
        e["debut"] = horloge.temps(e["debut"], depart)
        if "fin" in e:
            e["fin"] = horloge.temps(e["fin"], e["debut"])
        elif "duree" in e:
            e["fin"] = round(e["debut"] + float(e["duree"]), 4)
        if e["type"] in ("texte", "carton") and "fin" in e and e["fin"] > e["debut"] and e.get("mots") != "exacts":
            e["debut"], e["fin"] = horloge.resserrer(e.get("texte"), e["debut"], e["fin"])
    for son in sortie.get("son", []):
        son["debut"] = horloge.temps(son["debut"], 0.0)
        if "fin" in son:
            son["fin"] = horloge.temps(son["fin"], son["debut"])
        elif "duree" in son:
            son["fin"] = round(son["debut"] + float(son["duree"]), 4)
    return sortie


def passages(doc):
    return {p["id"]: p for s in doc["scenes"] for p in s.get("passages", [])}


def elements_du_film(doc):
    """Les éléments qui entrent dans le film : tout élément hors proposition, et la proposition choisie de chaque passage."""
    tous = passages(doc)
    garde = []
    for e in doc.get("elements", []):
        lettre = e.get("proposition")
        if lettre is None:
            garde.append(e)
            continue
        p = tous.get(e["passage"])
        if p is not None and p.get("choisie", "a") == lettre:
            garde.append(e)
    return garde


# Vérification complète --------------------------------------------------------------------------------------------

def verifier(doc, horloge, duree_voix, projet=None, reglages=None, modules=None, avec_references=False):
    """Vérifie un document déjà validé dans sa forme. Renvoie (document résolu, erreurs, alertes).

    Erreurs (bloquantes) : couverture de la voix, ordre des scènes, mots absents, bornes, fichiers manquants, modules de
    motion absents, recettes ou format inconnus, propositions orphelines, références manquantes quand la bibliothèque est
    réglée. Alertes : durée d'un passage hors des repères, texte non prononcé, recette déconseillée."""
    from ..reglages import charger
    r = reglages if reglages is not None else charger()
    m = r["montage"]
    erreurs, alertes = [], []
    try:
        res = resoudre(doc, horloge)
    except ScenesInvalides as erreur:
        return None, [str(erreur)], []
    try:
        fmt = R.format_(res["format"])
    except ContratInvalide as erreur:
        erreurs.append(str(erreur))
        fmt = {"deconseillees": []}

    scenes = res["scenes"]
    if abs(scenes[0]["debut"]) > ECART_COUVERTURE_S:
        erreurs.append(f"la première scène commence à {scenes[0]['debut']:.2f} s, pas à 0")
    if abs(scenes[-1]["fin"] - duree_voix) > max(ECART_COUVERTURE_S, m["tolerance_duree_s"]):
        erreurs.append(f"la dernière scène finit à {scenes[-1]['fin']:.2f} s, la voix dure {duree_voix:.2f} s")
    for a, b in zip(scenes, scenes[1:]):
        if abs(b["debut"] - a["fin"]) > ECART_COUVERTURE_S:
            sorte = "trou" if b["debut"] > a["fin"] else "chevauchement"
            erreurs.append(f"{sorte} entre {a['id']} et {b['id']} ({a['fin']:.2f} → {b['debut']:.2f} s)")
    for s in scenes:
        if s["fin"] <= s["debut"]:
            erreurs.append(f"scène {s['id']} : fin ≤ début")
        for p in s.get("passages", []):
            if not (s["debut"] - ECART_COUVERTURE_S <= p["debut"] < p["fin"] <= s["fin"] + ECART_COUVERTURE_S):
                erreurs.append(f"passage {p['id']} hors de sa scène {s['id']}")
            duree = p["fin"] - p["debut"]
            if p["decision"] == "habiller":
                if not (m["passage_min_s"] <= duree <= m["passage_max_s"]):
                    alertes.append(f"passage {p['id']} : {duree:.1f} s, repère {m['passage_min_s']:g} à {m['passage_max_s']:g} s")
                n_refs = len(p.get("references", []))
                attendu = m["references_par_passage"]
                if n_refs != attendu:
                    message = f"passage {p['id']} : {n_refs} référence(s), {attendu} attendues (documentaliste)"
                    (erreurs if avec_references else alertes).append(message)
                if not p.get("propositions"):
                    alertes.append(f"passage {p['id']} : habillé sans proposition rendue")
            elif not p.get("raison"):
                alertes.append(f"passage {p['id']} : visage sans raison écrite")

    ids_elements = {e["id"]: e for e in res.get("elements", [])}
    for p in passages(res).values():
        for lettre, eid in p.get("propositions", {}).items():
            e = ids_elements.get(eid)
            if e is None:
                erreurs.append(f"passage {p['id']} : la proposition {lettre} renvoie à un élément absent ({eid})")
            elif e.get("passage") != p["id"] or e.get("proposition") != lettre:
                erreurs.append(f"élément {eid} : passage et proposition doivent valoir {p['id']} et {lettre}")
    connus_recettes = R.recettes()
    for e in res.get("elements", []):
        if e["type"] != "motion" and e.get("fin") is not None and e["fin"] <= e["debut"]:
            erreurs.append(f"élément {e['id']} : fin ≤ début")
        if e.get("debut", 0) > duree_voix + ECART_COUVERTURE_S:
            erreurs.append(f"élément {e['id']} commence après la fin de la voix")
        if e.get("recette"):
            if e["recette"] not in connus_recettes:
                erreurs.append(f"élément {e['id']} : recette inconnue {e['recette']}")
            elif connus_recettes[e["recette"]]["statut"] == "deconseillee" or e["recette"] in fmt["deconseillees"]:
                alertes.append(f"élément {e['id']} : recette {e['recette']} déconseillée")
        if projet is not None and e["type"] in ("insert", "calque"):
            if not projet.chemin(e["fichier"]).is_file():
                erreurs.append(f"élément {e['id']} : fichier manquant {e['fichier']}")
        if e["type"] == "motion" and modules is not None and e["module"] not in modules:
            erreurs.append(f"élément {e['id']} : module de motion absent (modules/{e['module']}.js)")
        if e["type"] in ("texte", "carton") and e.get("texte"):
            ecrits = [normaliser_mot(x) for x in e["texte"].split() if normaliser_mot(x)]
            dits = set(horloge.entre(e["debut"] - 0.3, (e.get("fin") or e["debut"]) + 0.3))
            part = sum(1 for x in ecrits if x in dits) / max(len(ecrits), 1)
            if part < MOTS_DITS_MIN:
                alertes.append(f"élément {e['id']} : {part:.0%} des mots du texte sont dits pendant l'élément "
                               "(rien d'affiché qui n'ait été dit)")
    if projet is not None and res.get("ouverture") and not projet.chemin(res["ouverture"]["fichier"]).is_file():
        erreurs.append(f"ouverture : fichier manquant {res['ouverture']['fichier']}")
    for son in res.get("son", []):
        if projet is not None and not Path(son["fichier"]).is_absolute() and not projet.chemin(son["fichier"]).is_file():
            erreurs.append(f"son {son['id']} : fichier manquant {son['fichier']}")
        elif Path(son["fichier"]).is_absolute() and not Path(son["fichier"]).is_file():
            erreurs.append(f"son {son['id']} : fichier manquant {son['fichier']}")
    return res, erreurs, alertes


# Squelette ------------------------------------------------------------------------------------------------------

def squelette(mots, duree_voix, format_id, derush_relatif, pause_s=0.7, duree_min_s=3.0, duree_max_s=20.0):
    """Un premier scenes.json à compléter : des scènes coupées aux fins de phrase et aux pauses, de 3 à 20 s.

    Chaque scène a son texte prononcé, une fonction `autre` et une intention à écrire : l'assistant les remplit."""
    bornes = [0.0]
    debut_scene, precedent = 0.0, None
    for m in mots:
        if precedent is not None:
            pause = m["start"] - (precedent.get("end") or precedent["start"])
            fin_phrase = str(precedent["text"]).strip().endswith((".", "?", "!"))
            longue = m["start"] - debut_scene
            if longue >= duree_max_s or (longue >= duree_min_s and (fin_phrase or pause >= pause_s)):
                coupe = round(((precedent.get("end") or precedent["start"]) + m["start"]) / 2, 3)
                bornes.append(coupe)
                debut_scene = coupe
        precedent = m
    if duree_voix - bornes[-1] < duree_min_s / 2 and len(bornes) > 1:
        bornes.pop()
    bornes.append(round(duree_voix, 3))
    scenes = []
    for k, (a, b) in enumerate(zip(bornes, bornes[1:]), start=1):
        texte = " ".join(str(m["text"]).strip() for m in mots if a <= m["start"] < b)
        scenes.append({"id": f"s{k:02d}", "debut": a, "fin": b, "texte": texte, "fonction": "autre",
                       "intention": "à écrire", "camera": "visible", "passages": []})
    return {"contrat_scenes": CONTRAT_SCENES, "format": format_id, "derush": derush_relatif, "scenes": scenes,
            "elements": [], "son": []}
