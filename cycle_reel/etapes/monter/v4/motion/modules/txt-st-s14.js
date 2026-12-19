/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["C'est", 0], ["un", 0], ["truc", 0]], "temps": [0.01, 0.27, 0.33], "debut": 0.01, "fin": 0.22999999999999998}, {"mots": [["tout", 0], ["bête,", 0]], "temps": [0.43, 0.55], "debut": 0.43, "fin": 0.53}, {"mots": [["mais", 0], ["si", 0], ["tu", 0]], "temps": [0.73, 0.95, 1.09], "debut": 0.73, "fin": 0.99}, {"mots": [["ne", 0], ["le", 0], ["sais", 0]], "temps": [1.19, 1.25, 1.29], "debut": 1.19, "fin": 1.19}, {"mots": [["pas.", 0], ["Par", 0], ["exemple,", 0]], "temps": [1.39, 1.91, 2.01], "debut": 1.39, "fin": 2.05}, {"mots": [["à", 0], ["chaque", 0], ["cut", 0]], "temps": [2.25, 2.4, 2.73], "debut": 2.25, "fin": 2.73}, {"mots": [["que", 0], ["tu", 0], ["fais,", 0]], "temps": [2.93, 3.05, 3.23], "debut": 2.93, "fin": 3.4099999999999997}, {"mots": [["il", 0], ["faut", 0], ["faire", 0]], "temps": [3.61, 3.83, 4.02], "debut": 3.61, "fin": 4.13}, {"mots": [["un", 0], ["zoom", 0], ["et", 0]], "temps": [4.33, 4.46, 4.86], "debut": 4.33, "fin": 4.89}, {"mots": [["dézoomer", 0], ["à", 0], ["chaque", 0]], "temps": [5.09, 5.545, 5.71], "debut": 5.09, "fin": 6.115}, {"mots": [["cut", 0], ["et", 0], ["de", 0]], "temps": [6.315, 6.64, 6.87], "debut": 6.315, "fin": 6.77}, {"mots": [["garder", 0], ["les", 0], ["yeux", 0]], "temps": [6.97, 7.19, 7.37], "debut": 6.97, "fin": 7.38}, {"mots": [["exacts", 0], ["au", 0], ["même", 0]], "temps": [7.58, 8.07, 8.15], "debut": 7.58, "fin": 8.09}, {"mots": [["endroit", 0], ["où", 0], ["tu", 0]], "temps": [8.29, 8.86, 9.09], "debut": 8.29, "fin": 8.99}, {"mots": [["as", 0], ["zoomé", 0], ["ou", 0]], "temps": [9.19, 9.23, 9.49], "debut": 9.19, "fin": 9.430000000000001}, {"mots": [["tu", 0], ["as", 0], ["dézoomé.", 0]], "temps": [9.63, 9.73, 9.79], "debut": 9.63, "fin": 10.029999999999996}];
E.module({
  id: "txt-st-s14", t0: 64.1100, dur: 10.1300, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s14",
  build(S) {
    // l'identité de la chaîne (E.identite) : police des titres et accent, même dans un projet au thème plus ancien
    if (E.identite) { const P = E.identite.polices;
      S.style.setProperty('--police-titre', P.texte.famille); S.style.setProperty('--police-accent', P.texte.famille);
      S.style.setProperty('--accent', E.identite.couleurs.accent); }
    
    this.G = GROUPES.map(g => E.groupe(S, g.mots, { y: 821, size: 84, entree: "franche" }));
    
  },
  sons() { },
  render(t) {
    this.G.forEach((grp, i) => {
      const g = GROUPES[i], vu = t >= g.debut - 0.3 && t < g.fin + 0.3;
      grp.g.style.visibility = vu ? 'visible' : 'hidden';
      E.montrerMots(grp, g.temps, t, g.fin);
    });
  }
});
