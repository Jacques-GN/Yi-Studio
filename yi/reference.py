"""Références de style : on analyse une vidéo avec rea-video et on range une fiche courte dans la bibliothèque.

`rea-video` est un outil requis (socle) : il fait l'analyse lourde (plans, textes, son) dans le runtime local, hors
dépôt. Ce module ne lit que son `breakdown.json` et en tire une fiche versionnée avec le pack :

    skills/monter/bibliotheque/<id>/fiche.json   données structurées
    skills/monter/bibliotheque/<id>/fiche.md     résumé lisible

Voir docs/REFERENCES.md et docs/CONTRAT.md §13. Aucune dépendance ajoutée.
"""
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path

PACK = Path(__file__).resolve().parents[1]
BIBLIOTHEQUE = PACK / "skills" / "monter" / "bibliotheque"
RUNTIME = Path(os.environ.get("YI_RUNTIME") or (Path.home() / ".local" / "share" / "yi-runtime"))
VERSION_FICHE = 1

# genres d'ancre d'effet qui signalent l'apparition d'un texte (rea-video : subtitle_in, label_in…)
_ANCRES_TEXTE = ("subtitle_in", "label_in", "text_in", "title_in")


class ReferenceIndisponible(RuntimeError):
    """rea-video manque ou a échoué : l'analyse de référence ne peut pas se faire."""


# ------------------------------------------------------------------ outil externe ------------------------------------

def executable(reglages=None):
    """Le `rea-video` du runtime local (ou YI_REA_VIDEO, ou le PATH), ou None.

    `reglages` : les réglages du studio, pour lire `[montage] runtime_rendu` ; sans eux, le dossier par défaut."""
    configure = os.environ.get("YI_REA_VIDEO")
    if configure:
        chemin = Path(configure)
        if chemin.is_file():
            return chemin
    runtime = RUNTIME
    if reglages is not None:
        from .reglages import chemin
        runtime = chemin(reglages["montage"]["runtime_rendu"])
    for candidat in (runtime / "rea-video" / "venv" / "Scripts" / "rea-video.exe",
                     runtime / "rea-video" / "venv" / "bin" / "rea-video"):
        if candidat.is_file():
            return candidat
    trouve = shutil.which("rea-video")
    return Path(trouve) if trouve else None


def conseil_installation():
    return ("rea-video est requis pour analyser une référence (outil du socle).\n"
            "Installe-le avec `yi installer` (Git et Python 3.12 requis ; voir docs/OUTILS.md), "
            "ou pointe YI_REA_VIDEO vers rea-video.exe.")


def verifier():
    """Le chemin de rea-video, ou lève ReferenceIndisponible (code 5 côté CLI)."""
    exe = executable()
    if exe is None:
        raise ReferenceIndisponible(conseil_installation())
    return exe


def _commande(exe):
    if isinstance(exe, (list, tuple)):
        return [str(x) for x in exe]
    return [str(exe)]


# ------------------------------------------------------------------ fiche --------------------------------------------

def slug(texte):
    """Identifiant stable en minuscules et tirets (« Download 2 » -> « download-2 »)."""
    texte = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode("ascii")
    texte = re.sub(r"[^a-zA-Z0-9]+", "-", texte).strip("-").lower()
    return texte


def id_depuis_fichier(nom):
    """Slug lisible du nom de fichier, débarrassé du bruit de téléchargement (« @r07qxo  - R⤓Download 2 »)."""
    tige = Path(nom).stem
    tige = re.sub(r"^@?\w+\s*-\s*", "", tige)            # préfixe « @r07qxo  - »
    tige = re.sub(r"R.{0,3}(?=Download)", "", tige, flags=re.IGNORECASE)  # « R⤓ » devant Download
    return slug(tige)


def _nombre(valeur, defaut=0.0):
    try:
        return float(valeur)
    except (TypeError, ValueError):
        return defaut


def _arrondi(valeur, decimales=3):
    return round(_nombre(valeur), decimales)


def _median(valeurs):
    valeurs = [v for v in valeurs if v is not None]
    return round(statistics.median(valeurs), 2) if valeurs else None


def fiche_depuis_breakdown(breakdown, identifiant):
    """La fiche de style (dict) tirée d'un breakdown.json de rea-video. Pure, sans effet de bord."""
    src = breakdown.get("source") or {}
    summary = breakdown.get("summary") or {}
    audio = breakdown.get("audio") or {}
    packaging = breakdown.get("packaging") or {}
    duree = _nombre(src.get("duration") or summary.get("duration"))

    # plans et rythme
    shots = sorted(breakdown.get("shots") or [], key=lambda s: _nombre(s.get("start")))
    plans = []
    for i, s in enumerate(shots, 1):
        debut, fin = _arrondi(s.get("start")), _arrondi(s.get("end"))
        plans.append({"n": i, "debut_s": debut, "fin_s": fin, "duree_s": round(max(0.0, fin - debut), 3),
                      "transition": s.get("transition_in")})
    durees = [p["duree_s"] for p in plans]
    rythme = {"plans": len(plans)}
    if plans and duree > 0:
        rythme["coupes_par_minute"] = round((len(plans) - 1) / (duree / 60.0), 1)
        rythme["duree_mediane_s"] = _median(durees)
        rythme["plus_court_s"] = min(durees)
        rythme["plus_long_s"] = max(durees)

    # transitions mesurées (on retire « start », qui n'en est pas une)
    transitions = {k: v for k, v in (summary.get("transitions") or {}).items() if k != "start"}

    # textes : sous-titres et entrées
    cues = packaging.get("text_cues") or []
    sous_titres = [c for c in cues if c.get("kind") == "subtitle"]
    # rea-video lit parfois un sous-titre mot à mot : la médiane ne porte que sur les lignes de 2 mots et plus
    tous_les_mots = [len(str(c.get("text") or "").split()) for c in sous_titres if str(c.get("text") or "").strip()]
    multi = [n for n in tous_les_mots if n >= 2]
    entrees = Counter()
    for c in sous_titres:
        entree = (c.get("anim_in") or {}).get("kind_zh")
        if entree:
            entrees[entree] += 1
    couleurs = Counter((c.get("style") or {}).get("fill_name") or (c.get("style") or {}).get("fill")
                       for c in sous_titres)
    textes = {
        "lignes_sous_titre": len(sous_titres),
        "mots_par_ligne_median": _median(multi),
        "lignes_d_un_mot": sum(1 for n in tous_les_mots if n == 1),
        "entrees": dict(entrees.most_common()),
        "couleurs": {k: v for k, v in couleurs.most_common() if k},
    }

    # son
    events = ((audio.get("sfx") or {}).get("events")) or []
    familles = Counter(e.get("type") or "autre" for e in events)
    sur_texte = sum(1 for e in events if ((e.get("on") or {}).get("type") in _ANCRES_TEXTE))
    sur_coupe = sum(1 for e in events if ((e.get("on") or {}).get("type") == "cut"))
    musique = audio.get("music") or {}
    bpm = audio.get("tempo_bpm") if audio.get("tempo_bpm") is not None else musique.get("tempo_bpm")
    son = {
        "bpm": round(_nombre(bpm), 1) if bpm is not None else None,
        "coupes_sur_beat": audio.get("cuts_on_beat_ratio"),
        "effets": len(events),
        "familles": dict(familles.most_common()),
        "effets_sur_texte": sur_texte,
        "effets_sur_coupe": sur_coupe,
    }

    # production
    production = [{"type": p.get("label"), "secondes": _arrondi(p.get("seconds")),
                   "part": round(_nombre(p.get("ratio")), 4)}
                  for p in (summary.get("production_mix") or [])]

    return {
        "version": VERSION_FICHE,
        "id": identifiant,
        "source": {
            "fichier": src.get("filename") or src.get("path"),
            "sha256": src.get("sha256_head"),
            "duree_s": _arrondi(duree),
            "largeur": src.get("width"),
            "hauteur": src.get("height"),
            "ips": _nombre(src.get("fps")),
            "ratio": src.get("aspect_ratio"),
        },
        "verdict": summary.get("verdict"),
        "production": production,
        "rythme": rythme,
        "plans": plans,
        "transitions": transitions,
        "textes": textes,
        "son": son,
        "regles": _regles(production, rythme, transitions, textes, son),
    }


def _regles(production, rythme, transitions, textes, son):
    """Phrases courtes tirées des seuls faits mesurés (aucune invention)."""
    regles = []
    if textes["lignes_sous_titre"]:
        phrase = f"Sous-titres : {textes['lignes_sous_titre']} lignes"
        if textes.get("mots_par_ligne_median") is not None:
            phrase += f", médiane {textes['mots_par_ligne_median']:g} mots sur les lignes de 2 mots et plus"
        if textes.get("lignes_d_un_mot"):
            phrase += f" ({textes['lignes_d_un_mot']} d'un seul mot)"
        if textes["entrees"]:
            dominante = next(iter(textes["entrees"]))
            phrase += f", entrée dominante « {dominante} »"
        regles.append(phrase + ".")
    if son["effets"]:
        if son["effets_sur_texte"]:
            regles.append(f"{son['effets_sur_texte']} effets sur {son['effets']} tombent sur l'apparition d'un texte.")
        if son["effets_sur_coupe"]:
            regles.append(f"{son['effets_sur_coupe']} effets tombent sur une coupe.")
        familles = ", ".join(f"{k} ×{n}" for k, n in list(son["familles"].items())[:3])
        if familles:
            regles.append(f"Familles d'effets dominantes : {familles}.")
    if son["bpm"]:
        phrase = f"Musique à {son['bpm']:g} BPM"
        if son["coupes_sur_beat"] is not None:
            phrase += f", {son['coupes_sur_beat'] * 100:.0f} % des coupes sur un beat"
        regles.append(phrase + ".")
    if transitions:
        regles.append("Transitions : " + ", ".join(f"{k} ×{n}" for k, n in transitions.items()) + ".")
    if rythme.get("plans"):
        morceaux = [f"{rythme['plans']} plans"]
        if rythme.get("coupes_par_minute") is not None:
            morceaux.append(f"{rythme['coupes_par_minute']:g} coupes/min")
        if rythme.get("plus_long_s") is not None:
            morceaux.append(f"plan le plus long {rythme['plus_long_s']:g} s")
        regles.append("Rythme : " + ", ".join(morceaux) + ".")
    if production:
        regles.append("Production : " + ", ".join(f"{p['type']} {p['part'] * 100:.0f} %" for p in production) + ".")
    return regles


def _markdown(fiche):
    s = fiche["source"]
    lignes = [f"# {fiche['id']}", "", f"Source : `{s.get('fichier')}` — {s['duree_s']:g} s, "
              f"{s.get('largeur')}×{s.get('hauteur')}, {s['ips']:g} i/s, {s.get('ratio')}.", ""]
    if fiche.get("verdict"):
        lignes += [f"Verdict rea-video : {fiche['verdict']}", ""]
    lignes += ["## Règles retenues", ""] + [f"- {r}" for r in fiche["regles"]] + [""]
    if fiche["plans"]:
        lignes += ["## Plans", "", "| # | Début | Fin | Durée | Transition |", "|---|---|---|---|---|"]
        for p in fiche["plans"]:
            lignes.append(f"| {p['n']} | {p['debut_s']:g} s | {p['fin_s']:g} s | {p['duree_s']:g} s | "
                          f"{p.get('transition') or '—'} |")
        lignes.append("")
    t, son = fiche["textes"], fiche["son"]
    lignes += ["## Textes et son", ""]
    if t["lignes_sous_titre"]:
        entrees = ", ".join(f"{k} ×{v}" for k, v in t["entrees"].items()) or "—"
        mots = (f"médiane {t['mots_par_ligne_median']:g} mots sur les lignes de 2 mots et plus, "
                f"{t.get('lignes_d_un_mot', 0)} lignes d'un seul mot"
                if t.get("mots_par_ligne_median") is not None else "aucune ligne de 2 mots et plus")
        lignes.append(f"- Sous-titres : {t['lignes_sous_titre']} lignes ({mots}), entrées : {entrees}.")
    if son["effets"]:
        familles = ", ".join(f"{k} ×{v}" for k, v in list(son["familles"].items())[:5])
        lignes.append(f"- Effets : {son['effets']} ({familles}) ; {son['effets_sur_texte']} sur un texte, "
                      f"{son['effets_sur_coupe']} sur une coupe.")
    if son["bpm"]:
        lignes.append(f"- Musique : {son['bpm']:g} BPM" +
                      (f" ; {son['coupes_sur_beat'] * 100:.0f} % des coupes sur un beat."
                       if son["coupes_sur_beat"] is not None else "."))
    lignes.append("")
    return "\n".join(lignes).rstrip() + "\n"


def ecrire_fiche(fiche, racine=None):
    """Écrit fiche.json et fiche.md dans <racine>/<id>/. Renvoie le dossier."""
    racine = Path(racine) if racine else BIBLIOTHEQUE
    dossier = racine / fiche["id"]
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "fiche.json").write_text(json.dumps(fiche, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (dossier / "fiche.md").write_text(_markdown(fiche), encoding="utf-8")
    return dossier


def lire_fiche(identifiant, racine=None):
    """La fiche (dict) d'un identifiant, ou FileNotFoundError."""
    racine = Path(racine) if racine else BIBLIOTHEQUE
    fichier = racine / identifiant / "fiche.json"
    if not fichier.is_file():
        raise FileNotFoundError(f"référence inconnue : {identifiant} (dans {racine})")
    return json.loads(fichier.read_text(encoding="utf-8"))


def existe(identifiant, racine=None):
    """Vrai si la bibliothèque contient une fiche pour cet identifiant."""
    racine = Path(racine) if racine else BIBLIOTHEQUE
    return bool(identifiant) and (racine / str(identifiant) / "fiche.json").is_file()


def lister(racine=None):
    """Les fiches de la bibliothèque, triées par identifiant (ignore un dossier sans fiche.json)."""
    racine = Path(racine) if racine else BIBLIOTHEQUE
    if not racine.is_dir():
        return []
    fiches = []
    for dossier in sorted(racine.iterdir()):
        fichier = dossier / "fiche.json"
        if dossier.is_dir() and fichier.is_file():
            try:
                fiches.append(json.loads(fichier.read_text(encoding="utf-8")))
            except ValueError:
                continue
    return fiches


# entrees de rea-video qui ont un équivalent dans le gabarit ; les autres (fade in, slide in, scale pop) restent hors calcul
_ENTREES_FICHE = {"hard in": "franche", "type-on": "machine"}


def style_sous_titre(racine=None):
    """Les réglages de sous-titres déduits des fiches de style de la bibliothèque (lues par le gabarit `phrase`).

    - `mots_par_ligne` : médiane des « mots par ligne » de chaque fiche, arrondie à l'entier le plus proche (2,5 -> 3),
      bornée de 2 à 4 ; 3 sans fiche.
    - `entree` : entrée dominante des sous-titres de toutes les fiches (`hard in` -> `franche`, `type-on` -> `machine`) ;
      `franche` sans fiche. Les autres noms d'entrée ne changent pas le défaut du gabarit.
    """
    fiches = lister(racine)
    par_ligne = [int((f.get("textes") or {}).get("mots_par_ligne_median") or 0) for f in fiches]
    par_ligne = [n for n in par_ligne if n > 0]
    mots = max(2, min(4, int(_median(par_ligne) + 0.5))) if par_ligne else 3
    entrees = Counter()
    for f in fiches:
        for nom, n in ((f.get("textes") or {}).get("entrees") or {}).items():
            if nom in _ENTREES_FICHE and isinstance(n, (int, float)) and n > 0:
                entrees[_ENTREES_FICHE[nom]] += n
    ordre = list(dict.fromkeys(_ENTREES_FICHE.values()))
    entree = max(entrees, key=lambda e: (entrees[e], -ordre.index(e))) if entrees else "franche"
    return {"mots_par_ligne": mots, "entree": entree}


# ------------------------------------------------------------------ analyse -----------------------------------------

def analyser(video, identifiant=None, forcer=False, sortie=None, exe=None, dossier_analyse=None, timeout=7200):
    """Analyse une vidéo avec rea-video (si le breakdown manque) et écrit sa fiche de style.

    `exe` : chemin de rea-video ou commande (liste), pour les tests. `dossier_analyse` : un dossier qui contient
    déjà breakdown.json. Sans rea-video, lève ReferenceIndisponible (pas d'analyse approximative).
    """
    video = Path(video)
    if not video.is_file():
        raise FileNotFoundError(f"vidéo introuvable : {video}")
    racine = Path(sortie) if sortie else BIBLIOTHEQUE
    ident = slug(identifiant) if identifiant else id_depuis_fichier(video.name)
    if not ident:
        raise ValueError(f"identifiant illisible depuis « {video.name} » ; donne --id")
    if dossier_analyse:
        # breakdown déjà fourni : --forcer ne fait que réécrire la fiche (jamais relancer l'analyse)
        out = Path(dossier_analyse)
        breakdown_path = out / "breakdown.json"
        if not breakdown_path.is_file():
            raise ReferenceIndisponible(f"aucun breakdown.json dans {out}")
    else:
        out = RUNTIME / "rea-video" / "out" / ident
        breakdown_path = out / "breakdown.json"
    if not dossier_analyse and (forcer or not breakdown_path.is_file()):
        exe = exe or verifier()
        out.mkdir(parents=True, exist_ok=True)
        commande = _commande(exe) + ["decompose", str(video), "-o", str(out), "--lang", "en"]
        essai = subprocess.run(commande, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=timeout)
        if essai.returncode != 0 or not breakdown_path.is_file():
            fin = (essai.stderr or essai.stdout or "").strip().splitlines()
            raise ReferenceIndisponible(f"rea-video a échoué (code {essai.returncode}) : "
                                        f"{fin[-1] if fin else 'aucune sortie'}\n"
                                        f"commande : {' '.join(commande)}")
    breakdown = json.loads(breakdown_path.read_text(encoding="utf-8"))
    fiche = fiche_depuis_breakdown(breakdown, ident)
    ancien = racine / ident / "fiche.json"
    if ancien.is_file() and not forcer:
        try:
            sha_ancien = (json.loads(ancien.read_text(encoding="utf-8")).get("source") or {}).get("sha256")
        except ValueError:
            sha_ancien = None
        if sha_ancien and fiche["source"]["sha256"] and sha_ancien != fiche["source"]["sha256"]:
            raise ValueError(f"la référence « {ident} » existe avec une autre empreinte ; donne --id ou --forcer")
    ecrire_fiche(fiche, racine)
    return fiche


# ------------------------------------------------------------------ CLI ---------------------------------------------

def _commande_analyser(args):
    fiche = analyser(args.video, identifiant=args.identifiant, forcer=args.forcer, sortie=args.sortie,
                     dossier_analyse=args.analyse)
    r = fiche["rythme"]
    print(f"{fiche['id']} : {r.get('plans', 0)} plans, {r.get('coupes_par_minute', '—')} coupes/min")
    for regle in fiche["regles"]:
        print(f"  - {regle}")
    racine = Path(args.sortie) if args.sortie else BIBLIOTHEQUE
    print(f"fiche : {racine / fiche['id']}")


def _commande_lister(args):
    fiches = lister(args.sortie)
    if not fiches:
        print("bibliothèque vide")
        return
    for f in fiches:
        s = f.get("source") or {}
        r = f.get("rythme") or {}
        verdict = (f.get("verdict") or "")
        verdict = verdict if len(verdict) <= 72 else verdict[:69].rstrip() + "…"
        print(f"{f.get('id'):<24} {s.get('duree_s', 0):>6g} s  {r.get('plans', '?'):>3} plans  {verdict}")


def _commande_montrer(args):
    racine = Path(args.sortie) if args.sortie else BIBLIOTHEQUE
    fiche = lire_fiche(args.identifiant, racine)
    if args.json:
        print(json.dumps(fiche, ensure_ascii=False, indent=1))
    else:
        md = racine / args.identifiant / "fiche.md"
        print(md.read_text(encoding="utf-8") if md.is_file() else _markdown(fiche))


def _commande_verifier(args):
    exe = verifier()
    print(exe)


def ajouter_cli(sous):
    p = sous.add_parser("reference", help="analyse une vidéo de référence et range sa fiche de style dans la "
                                          "bibliothèque (rea-video requis)")
    sp = p.add_subparsers(dest="reference_cmd")
    a = sp.add_parser("analyser", help="analyse une vidéo (rea-video) et écrit sa fiche de style")
    a.add_argument("video")
    a.add_argument("--id", dest="identifiant", help="identifiant de la fiche (défaut : le nom de la vidéo)")
    a.add_argument("--forcer", action="store_true", help="refait l'analyse et réécrit la fiche")
    a.add_argument("--sortie", help="dossier de la bibliothèque (défaut : skills/monter/bibliotheque)")
    a.add_argument("--analyse", help="dossier qui contient déjà le breakdown.json de rea-video")
    a.set_defaults(action=_commande_analyser)
    l = sp.add_parser("lister", help="les références de la bibliothèque")
    l.add_argument("--sortie")
    l.set_defaults(action=_commande_lister)
    m = sp.add_parser("montrer", help="affiche une fiche de style")
    m.add_argument("identifiant")
    m.add_argument("--sortie")
    m.add_argument("--json", action="store_true", help="sort le JSON complet")
    m.set_defaults(action=_commande_montrer)
    v = sp.add_parser("verifier", help="vérifie que rea-video est installé (outil requis)")
    v.set_defaults(action=_commande_verifier)
    p.set_defaults(action=lambda args: p.print_help())
