"""Le sélecteur de runtime : quel moteur rend une scène, et pourquoi.

Le registre ci-dessous est la source unique des moteurs candidats. Chaque moteur déclare les primitives qu'il
sait produire (`capacites`), sa licence, ses limites et comment le sonder sans rien installer. Les besoins sont
un vocabulaire stable, indépendant des marques :

- `module_dom`, `html_css`, `sous_titres_mots`, `sons_cales` : moteur de motion DOM du studio ;
- `react`, `composants_react`, `sous_titres_mots`, `svg`, `avatar` : Remotion ;
- `html_css_gsap`, `typographie_cinetique`, `motion_web`, `registre_blocs` : HyperFrames ;
- `decoupe`, `transcodage`, `muxage`, `filtres_audio`, `sous_titres_brules` : FFmpeg (média, pas composition).

Le choix est déterministe et traçable. Aucun repli silencieux : si le moteur demandé manque, un autre n'est retenu
que s'il couvre réellement tous les besoins, et `secours` vaut `True` avec une raison explicite. Sinon
`RuntimeIndisponible` est levée. Un même projet peut utiliser deux runtimes si deux scènes le justifient ; une
scène qui exigerait deux moteurs incompatibles est bloquée (à découper).

Les idées sont inspirées d'OpenMontage (`reference_only`, AGPL-3.0) et réimplémentées ici pour YI Studio ;
aucun code n'est copié (voir `docs/PLAN_ADOPTION_OPENMONTAGE.md` et `THIRD_PARTY.md`).
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from .projet import ecrire_json
from .reglages import charger, chemin

ORDRE = ("motion_dom", "remotion", "hyperframes", "ffmpeg")

MOTEURS = {
    "motion_dom": {
        "nom": "Motion DOM (studio)",
        "role": "composition",
        "capacites": ("module_dom", "html_css", "sous_titres_mots", "sons_cales"),
        "licence": "MIT (code du studio)",
        "teste": True,
        "operationnel": True,
        "limites": "sous-titres et textes validés en cycle réel ; habillages avancés à démontrer",
        "conseil": "python bin\\yi installer puis python bin\\yi motion verifier",
    },
    "remotion": {
        "nom": "Remotion",
        "role": "composition",
        "capacites": ("react", "composants_react", "sous_titres_mots", "svg", "avatar"),
        "licence": "licence commerciale Remotion : gratuite pour un individu ou une société de 3 salariés au plus",
        "teste": False,
        "operationnel": False,
        "limites": "non installé ni testé sur le PC de développement",
        "conseil": "installer Remotion dans le runtime (npm) puis le tester sur un brief de référence",
    },
    "hyperframes": {
        "nom": "HyperFrames",
        "role": "composition",
        "capacites": ("html_css_gsap", "typographie_cinetique", "motion_web", "registre_blocs"),
        "licence": "Apache-2.0 (paquet npm hyperframes)",
        "teste": False,
        "operationnel": False,
        "limites": "non installé ni testé sur le PC de développement",
        "conseil": "installer HyperFrames dans le runtime (npx hyperframes) puis le tester sur un brief de référence",
    },
    "ffmpeg": {
        "nom": "FFmpeg",
        "role": "media",
        "capacites": ("decoupe", "transcodage", "muxage", "filtres_audio", "sous_titres_brules"),
        "licence": "GPL/LGPL selon le build",
        "teste": True,
        "operationnel": True,
        "limites": "traitement média, pas un moteur de composition de scènes",
        "conseil": "installer ffmpeg et ffprobe dans le PATH",
    },
}


class ErreurRuntime(ValueError):
    """Besoins ou préférence invalides pour le sélecteur."""


class BesoinsNonCouverts(ErreurRuntime):
    """Aucun moteur du registre ne couvre tous les besoins d'une scène."""


class RuntimeIndisponible(RuntimeError):
    """Le moteur choisi (ou son remplaçant) n'est pas disponible sur cette machine."""


def _dossier_runtime(reglages=None):
    r = reglages if reglages is not None else charger()
    return chemin(r["montage"]["runtime_rendu"])


def _sonde_motion_dom(reglages=None):
    try:
        from .rendu import motion_dom
        return bool(motion_dom.disponible(reglages))
    except Exception:
        return False


def _sonde_paquet(nom, reglages=None):
    if shutil.which(nom):
        return True
    try:
        return (_dossier_runtime(reglages) / "node_modules" / nom).is_dir()
    except Exception:
        return False


def _sonde_ffmpeg(reglages=None):
    return shutil.which("ffmpeg") is not None


SONDES = {
    "motion_dom": _sonde_motion_dom,
    "remotion": lambda reglages=None: _sonde_paquet("remotion", reglages),
    "hyperframes": lambda reglages=None: _sonde_paquet("hyperframes", reglages),
    "ffmpeg": _sonde_ffmpeg,
}


def etat(reglages=None, disponibles=None):
    """L'état des moteurs du registre, sans rien installer.

    `disponibles` permet d'imposer la sonde (tests, diagnostic hors ligne) : {id: bool}.
    `detecte` et `disponible` viennent de la sonde ; `teste` et `operationnel` sont déclarés dans le registre et
    doivent rester honnêtes (voir `docs/REGISTRE_CAPACITES.md`).
    """
    disponibles = disponibles or {}
    resultat = {}
    for ident in ORDRE:
        m = MOTEURS[ident]
        if ident in disponibles:
            dispo = bool(disponibles[ident])
        else:
            try:
                dispo = bool(SONDES[ident](reglages))
            except Exception:
                dispo = False
        resultat[ident] = {
            "id": ident,
            "nom": m["nom"],
            "role": m["role"],
            "capacites": list(m["capacites"]),
            "licence": m["licence"],
            "detecte": dispo,
            "disponible": dispo,
            "teste": m["teste"],
            "operationnel": m["operationnel"],
            "limites": m["limites"],
            "conseil": m["conseil"],
        }
    return resultat


def choisir(besoins, prefere=None, disponibles=None, reglages=None):
    """Choisit un runtime pour une scène et renvoie un choix justifié et traçable.

    `besoins` : liste de capacités requises (par exemple `["react", "sous_titres_mots"]`).
    `prefere` : moteur demandé par l'EditPlan ou le créateur ; s'il manque, un autre moteur n'est utilisé que s'il
    couvre tous les besoins (`secours: True`), sinon `RuntimeIndisponible`.
    """
    besoins = tuple(dict.fromkeys(str(b).strip() for b in besoins if str(b).strip()))
    if not besoins:
        raise BesoinsNonCouverts("aucun besoin déclaré : impossible de choisir un runtime")

    etats = etat(reglages=reglages, disponibles=disponibles)
    candidats, manquants = [], {}
    for ident in ORDRE:
        absents = [b for b in besoins if b not in MOTEURS[ident]["capacites"]]
        if absents:
            manquants[ident] = absents
        else:
            candidats.append(ident)
    if not candidats:
        couvertes = sorted({c for m in MOTEURS.values() for c in m["capacites"]})
        raise BesoinsNonCouverts(
            f"aucun moteur ne couvre les besoins {list(besoins)} (capacités connues : {couvertes}) ; "
            "découper la scène ou ajouter un moteur au registre")
    if prefere is not None:
        if prefere not in MOTEURS:
            raise BesoinsNonCouverts(f"runtime inconnu : {prefere} (connus : {list(ORDRE)})")
        if prefere not in candidats:
            raise BesoinsNonCouverts(
                f"{prefere} ne couvre pas les besoins {list(besoins)} (il lui manque {manquants[prefere]})")

    ordre = ([prefere] + [i for i in candidats if i != prefere]) if prefere else list(candidats)
    disponibles_ici = [i for i in ordre if etats[i]["disponible"]]
    if not disponibles_ici:
        bloques = "; ".join(f"{MOTEURS[i]['nom']} : {MOTEURS[i]['conseil']}" for i in ordre)
        raise RuntimeIndisponible(f"aucun runtime disponible pour {list(besoins)} — {bloques}")

    choisi = disponibles_ici[0]
    secours = bool(prefere and choisi != prefere)
    if prefere and choisi == prefere:
        raison = f"{MOTEURS[choisi]['nom']} couvre {list(besoins)} et est disponible (choix demandé)."
    elif prefere:
        raison = (f"{MOTEURS[prefere]['nom']} est indisponible ; {MOTEURS[choisi]['nom']} couvre aussi "
                  f"{list(besoins)} et est disponible (repli explicite, pas silencieux).")
    else:
        raison = f"{MOTEURS[choisi]['nom']} couvre {list(besoins)} et est disponible."

    return {
        "besoins": list(besoins),
        "runtime": choisi,
        "nom": MOTEURS[choisi]["nom"],
        "role": MOTEURS[choisi]["role"],
        "licence": MOTEURS[choisi]["licence"],
        "secours": secours,
        "raison": raison,
        "limites": MOTEURS[choisi]["limites"],
        "candidats": [
            {
                "id": ident,
                "nom": MOTEURS[ident]["nom"],
                "disponible": etats[ident]["disponible"],
                "couvre": ident in candidats,
                "teste": etats[ident]["teste"],
                "operationnel": etats[ident]["operationnel"],
                **({"manque": manquants[ident]} if ident in manquants else {}),
            }
            for ident in ORDRE
        ],
    }


def choisir_scenes(scenes, disponibles=None, reglages=None):
    """Choisit un runtime scène par scène.

    `scenes` : liste d'objets `{"id": "...", "besoins": [...], "prefere": "..." (facultatif)}`.
    Renvoie les choix par scène et la liste des runtimes réellement retenus pour le projet (un ou deux moteurs si
    deux scènes le justifient ; une scène sans besoin n'a pas de runtime).
    """
    resultats = []
    for rang, scene in enumerate(scenes, 1):
        ident = scene.get("id") or f"scene-{rang}"
        besoins = scene.get("besoins") or []
        if not besoins:
            resultats.append({"scene": ident, "runtime": None, "raison": "aucun besoin de composition"})
            continue
        choix = choisir(besoins, prefere=scene.get("prefere"), disponibles=disponibles, reglages=reglages)
        resultats.append({"scene": ident, **choix})
    runtimes = sorted({r["runtime"] for r in resultats if r.get("runtime")})
    return {"scenes": resultats, "runtimes": runtimes}


def enregistrer(fichier, choix):
    """Écrit le choix (JSON atomique) pour qu'il soit lisible par la Régie et la suite du pipeline."""
    cible = Path(fichier)
    ecrire_json(cible, choix)
    return cible


def _json(donnees):
    print(json.dumps(donnees, ensure_ascii=False, indent=1))


def _commande_etat(args):
    etats = etat()
    if args.json:
        _json(etats)
        return
    for ident, e in etats.items():
        dispo = "disponible" if e["disponible"] else "absent"
        test = "testé" if e["teste"] else "non testé"
        print(f"{ident:<12} {dispo:<10} {test:<9} {e['licence']}")
        print(f"             capacités : {', '.join(e['capacites'])}")
        if not e["disponible"]:
            print(f"             conseil   : {e['conseil']}")


def _commande_choisir(args):
    besoins = [b.strip() for b in args.besoins.split(",") if b.strip()]
    choix = choisir(besoins, prefere=args.prefere)
    if args.enregistrer:
        choix["enregistre"] = str(enregistrer(args.enregistrer, choix))
    if args.json:
        _json(choix)
        return
    print(f"{choix['runtime']} · {choix['raison']}")
    print(f"licence : {choix['licence']}")
    print(f"limites : {choix['limites']}")
    if choix.get("enregistre"):
        print(f"enregistré : {choix['enregistre']}")


def ajouter_cli(sous):
    p = sous.add_parser("runtime", help="le sélecteur de runtime : état des moteurs, choix justifié pour une scène")
    sp = p.add_subparsers(dest="runtime_cmd", required=True)
    e = sp.add_parser("etat", help="quels moteurs sont disponibles sur cette machine")
    e.add_argument("--json", action="store_true")
    e.set_defaults(action=_commande_etat)
    c = sp.add_parser("choisir", help="choisit un runtime pour des besoins et affiche la justification")
    c.add_argument("--besoins", required=True, help="capacités séparées par des virgules (ex. react,sous_titres_mots)")
    c.add_argument("--prefere", help="moteur demandé (motion_dom, remotion, hyperframes, ffmpeg)")
    c.add_argument("--enregistrer", help="fichier JSON où écrire le choix (atomique)")
    c.add_argument("--json", action="store_true")
    c.set_defaults(action=_commande_choisir)
    p.set_defaults(action=lambda args: p.print_help())
