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
TAILLE_CAMERA_PX = 84        # à 1080p ; mis à l'échelle de la hauteur du module
TAILLE_CARTON_PX = 140
SORTIE_AVANT_SUIVANT_S = 0.2


def grouper(mots, par_groupe=MOTS_PAR_GROUPE):
    """Coupe une suite de mots [{texte, t, fin, accent}] en groupes d'une ligne, aux fins de phrase si possible."""
    groupes, courant = [], []
    for m in mots:
        courant.append(m)
        fin_phrase = m["texte"].endswith((".", "?", "!", ",", ":"))
        if len(courant) >= par_groupe or (fin_phrase and len(courant) >= 2):
            groupes.append(courant)
            courant = []
    if courant:
        if groupes and len(courant) == 1 and len(groupes[-1]) < par_groupe:
            groupes[-1].extend(courant)
        else:
            groupes.append(courant)
    return groupes


def phrase(id_, t0, duree, mots, fond="transparent", ips=30, largeur=1920, hauteur=1080, titre="", clic=False):
    """Le code JavaScript du module. `mots` : [{texte, t, fin, accent}] avec `t` et `fin` sur l'horloge du film."""
    if fond not in ("transparent", "noir"):
        raise ValueError("fond : transparent ou noir")
    if not mots:
        raise ValueError(f"{id_} : aucun mot à afficher")
    echelle = hauteur / 1080
    taille = round((TAILLE_CARTON_PX if fond == "noir" else TAILLE_CAMERA_PX) * echelle)
    y = round(hauteur / 2 - taille / 2) if fond == "noir" else round(hauteur * 0.833)
    groupes = []
    for g in grouper(mots, MOTS_PAR_LIGNE_CARTON if fond == "noir" else MOTS_PAR_GROUPE):
        groupes.append({"mots": [[m["texte"], 1 if m.get("accent") else 0] for m in g],
                        "temps": [round(m["t"] - t0, 3) for m in g],
                        "debut": round(g[0]["t"] - t0, 3), "fin": round(g[-1]["fin"] - t0, 3)})
    for a, b in zip(groupes, groupes[1:]):
        a["fin"] = min(a["fin"] + 0.4, b["debut"] - SORTIE_AVANT_SUIVANT_S)
    groupes[-1]["fin"] = min(groupes[-1]["fin"] + 0.4, duree - 0.25)
    donnees = json.dumps(groupes, ensure_ascii=False)
    fond_js = "E.el('div', 'bg-noir', S);" if fond == "noir" else ""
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
      S.style.setProperty('--police-titre', P.titre.famille); S.style.setProperty('--police-accent', P.titre.famille);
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
