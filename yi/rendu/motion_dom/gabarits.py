"""Gabarits de modules : des modules de motion écrits par le kit à partir de données, pour les gestes mécaniques.

`phrase` écrit le module d'une phrase centrée qui monte mot à mot sur la voix (recettes mots-progressifs-voix et
phrase-forte-sur-noir). Le texte est toujours centré : en bas du cadre sur la caméra (calque transparent), au milieu sur
noir (carton). Les instants sont ceux des mots de la voix, jamais un espacement uniforme. Dans le montage long, les
textes sont muets : aucun son de mot (`clic`) par défaut. La police des titres et l'accent sont ceux de l'identité
visuelle de la chaîne (`E.identite`, yi/visuel.py).
"""
import json

MOTS_PAR_GROUPE = 4          # sur la caméra : une seule ligne visible, quatre mots au plus
MOTS_PAR_LIGNE_CARTON = 3    # carton noir : trois mots par ligne au plus
TAILLE_CAMERA_PX = 84        # à 1080p de haut ; plafonnée par la largeur du cadre (voir `taille_texte`)
TAILLE_CARTON_PX = 140
PART_LARGEUR = 0.09          # part de la largeur du cadre que prend la police d'un texte sur la caméra
PART_LARGEUR_CARTON = 0.11
LARGEUR_LIGNE_PART = 0.92    # une ligne écrite tient dans cette part de la largeur
EPAISSEUR_EM = 0.55          # largeur moyenne d'un caractère, en em (gras sans empattement) : estimation prudente
ESPACE_EM = 0.3              # largeur d'une espace, en em
SORTIE_AVANT_SUIVANT_S = 0.2


def taille_texte(largeur, hauteur, carton=False):
    """Taille de police (px) d'un texte : la hauteur du cadre la fait grandir, sa largeur la plafonne.

    Un module 16:9 garde les tailles d'origine (84 px sur la caméra, 140 px sur un carton). En vertical, une taille
    calée sur la hauteur seule (149 px à 1080×1920) débordait du cadre : la police suit donc aussi la largeur."""
    base = TAILLE_CARTON_PX if carton else TAILLE_CAMERA_PX
    part = PART_LARGEUR_CARTON if carton else PART_LARGEUR
    return max(1, round(min(base * hauteur / 1080, part * largeur)))


def largeur_estimee(mots):
    """Largeur d'une ligne en em (estimation prudente : polices grasses, accents un peu plus larges)."""
    return (sum(len(str(m["texte"])) * EPAISSEUR_EM * (1.1 if m.get("accent") else 1.0) for m in mots)
            + ESPACE_EM * max(0, len(mots) - 1))


def grouper(mots, par_groupe=MOTS_PAR_GROUPE, budget_em=None):
    """Coupe une suite de mots [{texte, t, fin, accent}] en groupes d'une ligne, aux fins de phrase si possible.

    `budget_em` : largeur de ligne disponible en em (largeur du cadre / taille de police). Un groupe qui la dépasse est
    coupé, pour qu'une ligne de sous-titre ne sorte jamais du cadre."""
    groupes, courant = [], []
    for m in mots:
        courant.append(m)
        fin_phrase = str(m["texte"]).endswith((".", "?", "!", ",", ":"))
        if budget_em is not None and len(courant) > 1 and largeur_estimee(courant) > budget_em:
            courant.pop()
            groupes.append(courant)
            courant = [m]
            continue
        if len(courant) >= par_groupe or (fin_phrase and len(courant) >= 2):
            groupes.append(courant)
            courant = []
    if courant:
        if (groupes and len(courant) == 1 and len(groupes[-1]) < par_groupe
                and (budget_em is None or largeur_estimee(groupes[-1] + courant) <= budget_em)):
            groupes[-1].extend(courant)
        else:
            groupes.append(courant)
    return groupes


def phrase(id_, t0, duree, mots, fond="transparent", ips=30, largeur=1920, hauteur=1080, titre="", clic=False,
           sous_titre=False):
    """Le code JavaScript du module. `mots` : [{texte, t, fin, accent}] avec `t` et `fin` sur l'horloge du film.

    `sous_titre` : les mots prennent la police de texte de l'identité (sans empattement, lisible en petit), pas la police
    de titre : un sous-titre se lit, un titre se regarde."""
    if fond not in ("transparent", "noir"):
        raise ValueError("fond : transparent ou noir")
    if not mots:
        raise ValueError(f"{id_} : aucun mot à afficher")
    taille = taille_texte(largeur, hauteur, carton=(fond == "noir"))
    budget = LARGEUR_LIGNE_PART * largeur / taille
    y = round(hauteur / 2 - taille / 2) if fond == "noir" else round(hauteur * 0.833)
    groupes = []
    for g in grouper(mots, MOTS_PAR_LIGNE_CARTON if fond == "noir" else MOTS_PAR_GROUPE, budget):
        groupes.append({"mots": [[m["texte"], 1 if m.get("accent") else 0] for m in g],
                        "temps": [round(m["t"] - t0, 3) for m in g],
                        "debut": round(g[0]["t"] - t0, 3), "fin": round(g[-1]["fin"] - t0, 3)})
    for a, b in zip(groupes, groupes[1:]):
        a["fin"] = min(a["fin"] + 0.4, b["debut"] - SORTIE_AVANT_SUIVANT_S)
    groupes[-1]["fin"] = min(groupes[-1]["fin"] + 0.4, duree - 0.25)
    donnees = json.dumps(groupes, ensure_ascii=False)
    fond_js = "E.el('div', 'bg-noir', S);" if fond == "noir" else ""
    polices_js = ("P.texte.famille" if sous_titre else "P.titre.famille")
    sons = ("GROUPES.forEach(g => g.temps.forEach(t => E.son(t - 0.1, 'word_click', -16, 'mot'))); "
            if clic else "")
    return f"""/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage. {titre} */
const GROUPES = {donnees};
E.module({{
  id: {json.dumps(id_)}, t0: {t0:.4f}, dur: {duree:.4f}, fps: {ips}, alpha: {'false' if fond == 'noir' else 'true'},
  format: '{largeur}x{hauteur}', titre: {json.dumps(titre or id_, ensure_ascii=False)},
  build(S) {{
    // l'identité de la chaîne (E.identite) : police des titres et accent, même dans un projet au thème plus ancien
    if (E.identite) {{ const P = E.identite.polices;
      S.style.setProperty('--police-titre', {polices_js}); S.style.setProperty('--police-accent', {polices_js});
      S.style.setProperty('--accent', E.identite.couleurs.accent); }}
    {fond_js}
    this.G = GROUPES.map(g => E.groupe(S, g.mots, {{ y: {y}, size: {taille} }}));
  }},
  sons() {{ {sons}}},
  render(t) {{
    this.G.forEach((grp, i) => {{
      const g = GROUPES[i], vu = t >= g.debut - 0.3 && t < g.fin + 0.3;
      grp.g.style.visibility = vu ? 'visible' : 'hidden';
      E.montrerMots(grp, g.temps, t, g.fin);
    }});
  }}
}});
"""
