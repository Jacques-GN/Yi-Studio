"""L'équilibre d'un plan de montage, contrôlé par `yi monter valider` quand le passage a son `realisation.json`.

Chaque règle se mesure sur `scenes.json` (temps résolus sur les mots) et `realisation.json` ; un défaut est rendu avec
son timecode, et `valider` refuse (code de sortie non nul) tant qu'il en reste :

- `R1` chaque élément commence sur un mot (`{"mot": …}`), sauf les Shorts qui jouent (geste `ecran-reaction`) ;
- `R2` pas plus de `visage_nu_max_s` de visage nu sans événement (`visage_nu_emotion_max_s` pour un passage `visage`
  dont la raison est l'émotion) ;
- `R3` jamais deux fois de suite le même geste ;
- `R4` l'ouverture (`ouverture_s`) change d'image au moins toutes les `ouverture_ecart_max_s` ;
- `R5` Labs en dernier recours : au plus `labs_max_par_tranche` plans d'atelier `labs` par tranche de `labs_tranche_s`,
  et chacun dit `pourquoi_pas_reel` (pourquoi aucun média réel ne le dit) ;
- `R6` un burn de realisation.json seulement à une borne de partie ;
- `R7` aucun bout de caméra de moins de `camera_trou_max_s` entre deux éléments : ils se touchent ;
- `R8` pendant un Short qui joue à l'écran (`sons-shorts.json` du dérush, s'il existe), le geste est `ecran-reaction` ;
- `reference` : chaque passage d'atelier `motion` porte une référence de la bibliothèque ;
- `raccord` : chaque élément visuel (insert, calque, motion, texte, carton) dit son raccord ;
- `catalogue` : chaque geste existe dans le catalogue du créateur, s'il en a un (`[montage] catalogue`, sinon
  `.claude/youtube/montage/catalogue.md` de son projet), et chaque élément du film est porté par un passage ;
- `passages` : les passages couvrent toute la voix, sans trou.
"""
import json
import re
from pathlib import Path

from ..reglages import chemin
from . import realisation as RE
from . import scenes as S

EPS = 0.05
TROU_PASSAGES_S = 0.3
EXEMPTS_R3 = {"ecran-reaction"}
GESTE_SHORT = "ecran-reaction"


def tc(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def catalogue(projet, reglages):
    """(chemin, gestes) du catalogue du créateur, ou (None, None) s'il n'en a pas."""
    regle = chemin(reglages["montage"]["catalogue"])
    candidats = [regle] if regle else [d / ".claude" / "youtube" / "montage" / "catalogue.md"
                                        for d in (projet.racine, *projet.racine.parents)]
    for f in candidats:
        if f and f.is_file():
            return f, set(re.findall(r"^\|\s*`([a-z0-9-]+)`\s*\|", f.read_text(encoding="utf-8"), re.M))
    return None, None


def controler(assemblage, res, rea):
    """Les défauts [(t, règle, texte)] du plan résolu `res` contre `rea` (realisation.json), triés par instant."""
    a = assemblage
    m = a.r["montage"]
    duree = a.duree
    defauts = []

    def defaut(t, regle, texte):
        defauts.append((round(float(t), 3), regle, texte))

    passages = sorted(rea.get("passages", []), key=lambda p: p.get("debut_s", 0))
    geste_de = {}
    for p in passages:
        for eid in p.get("elements", []):
            geste_de[eid] = p.get("geste")
    elements = sorted(S.elements_du_film(res), key=lambda e: e["debut"])
    bruts = {e["id"]: e for e in a.doc.get("elements", [])}

    # R1 et raccords
    for e in elements:
        brut = bruts.get(e["id"], {})
        if not isinstance(brut.get("debut"), dict) and geste_de.get(e["id"]) != GESTE_SHORT:
            defaut(e["debut"], "R1", f"élément {e['id']} : début en secondes, pas sur un mot")
        if e["type"] in S.AVEC_RACCORD and not brut.get("raccord"):
            defaut(e["debut"], "raccord", f"élément {e['id']} : aucun raccord (glisse, zoom, continuite ou burn)")

    # catalogue
    f_cat, gestes = catalogue(a.projet, a.r)
    for p in passages:
        if gestes is not None and p.get("geste") not in gestes:
            defaut(p.get("debut_s", 0), "catalogue",
                   f"passage {p.get('id')} : geste « {p.get('geste')} » absent du catalogue ({f_cat.name})")
    for e in elements:
        if e["id"] not in geste_de:
            defaut(e["debut"], "catalogue", f"élément {e['id']} : aucun passage de realisation.json ne le porte")

    # R2 et R7 : visage nu et bouts de caméra
    zooms = [(z0, z1) for z0, z1, _ in RE.zooms(rea)]
    couverts = sorted([(e["debut"], e["fin"]) for e in elements if e.get("fin") is not None] + zooms)
    emotion = [(p["debut_s"], p["fin_s"]) for p in passages if p.get("geste") == "visage"
               and "émotion" in (str(p.get("raison", "")) + str(p.get("intention", ""))).lower()]
    t = 0.0
    for debut, fin in couverts + [(duree, duree)]:
        if debut > t + EPS:
            trou = debut - t
            emu = any(x - EPS <= t and y + EPS >= debut for x, y in emotion)
            limite = m["visage_nu_emotion_max_s"] if emu else m["visage_nu_max_s"]
            if trou > limite:
                defaut(t, "R2", f"{trou:.1f} s de visage nu sans événement ({tc(t)} → {tc(debut)})")
            elif trou < m["camera_trou_max_s"] and t > 0 and debut < duree:
                defaut(t, "R7", f"{trou:.2f} s de caméra entre deux éléments ({tc(t)} → {tc(debut)}) : faire se toucher")
        t = max(t, fin)

    # R3 : deux fois de suite le même geste
    for x, y in zip(passages, passages[1:]):
        if x.get("geste") == y.get("geste") and x.get("geste") not in EXEMPTS_R3:
            defaut(y.get("debut_s", 0), "R3", f"deux fois de suite « {x.get('geste')} » ({x.get('id')}, {y.get('id')})")

    # R4 : rythme de l'ouverture
    ouverture = min(m["ouverture_s"], duree)
    changements = sorted({round(v, 2) for e in elements for v in (e["debut"], e.get("fin") or e["debut"]) if v <= ouverture}
                         | {round(v, 2) for z in zooms for v in z if v <= ouverture} | {0.0, round(ouverture, 2)})
    for x, y in zip(changements, changements[1:]):
        if y - x > m["ouverture_ecart_max_s"] + EPS:
            defaut(x, "R4", f"ouverture : {y - x:.1f} s sans changement ({tc(x)} → {tc(y)})")

    # R5 : Labs en dernier recours
    labs = [p for p in passages if p.get("atelier") == "labs"]
    tranche = m["labs_tranche_s"]
    par_tranche = {}
    for p in labs:
        par_tranche.setdefault(int(p.get("debut_s", 0) // tranche), []).append(p)
        if not str(p.get("pourquoi_pas_reel") or "").strip():
            defaut(p.get("debut_s", 0), "R5", f"passage {p.get('id')} : plan Labs sans « pourquoi_pas_reel »")
    for k, ps in sorted(par_tranche.items()):
        if len(ps) > m["labs_max_par_tranche"]:
            defaut(k * tranche, "R5", f"{len(ps)} plans Labs entre {tc(k * tranche)} et {tc((k + 1) * tranche)}, "
                                      f"{m['labs_max_par_tranche']} au plus : le réel d'abord "
                                      f"({', '.join(p.get('id', '?') for p in ps)})")

    # références des passages motion
    for p in passages:
        if p.get("atelier") == "motion" and RE.reference_id(p) is None:
            defaut(p.get("debut_s", 0), "reference", f"passage {p.get('id')} : motion sans référence de la bibliothèque")

    # R6 : burns aux bornes de partie
    bornes = [p["debut_s"] for p in rea.get("parties", [])[1:]]
    for b in rea.get("burns", []):
        if not any(abs(b - x) < 0.6 for x in bornes):
            defaut(b, "R6", f"burn à {tc(b)} hors d'une borne de partie")

    # R8 : Shorts à l'écran
    f_shorts = a.derush.dossier / "sons-shorts.json" if hasattr(a.derush, "dossier") else None
    if f_shorts is not None and f_shorts.is_file():
        for s in json.loads(f_shorts.read_text(encoding="utf-8")):
            x, y = s["sortie_debut"], s["sortie_debut"] + s["duree"]
            for p in passages:
                if p.get("debut_s", 0) < y - EPS and p.get("fin_s", 0) > x + EPS and p.get("geste") != GESTE_SHORT:
                    defaut(max(x, p["debut_s"]), "R8", f"passage {p['id']} ({p.get('geste')}) pendant un Short qui joue "
                                                       f"({tc(x)} → {tc(y)})")

    # couverture des passages
    t = 0.0
    for p in passages:
        if p["debut_s"] > t + TROU_PASSAGES_S:
            defaut(t, "passages", f"trou dans les passages ({tc(t)} → {tc(p['debut_s'])})")
        t = max(t, p["fin_s"])
    if passages and t < duree - 0.5:
        defaut(t, "passages", f"passages arrêtés à {tc(t)} sur {tc(duree)}")
    return sorted(defauts)


def bilan(rea, res):
    """Une ligne : gestes, passages, éléments, zooms, burns, Labs."""
    compte = {}
    for p in rea.get("passages", []):
        compte[p.get("geste")] = compte.get(p.get("geste"), 0) + 1
    labs = sum(p.get("atelier") == "labs" for p in rea.get("passages", []))
    return (f"passages {len(rea.get('passages', []))} · éléments {len(S.elements_du_film(res))} · "
            f"zooms {len(rea.get('zooms', []))} · burns {len(rea.get('burns', []))} · Labs {labs} · gestes : "
            + ", ".join(f"{g} {n}" for g, n in sorted(compte.items(), key=lambda x: -x[1])))


__all__ = ["controler", "bilan", "catalogue", "tc"]
