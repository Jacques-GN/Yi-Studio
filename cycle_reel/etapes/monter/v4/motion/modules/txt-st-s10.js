/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Et", 0], ["là,", 0]], "temps": [0.02, 0.285], "debut": 0.02, "fin": 0.455}, {"mots": [["quand", 0], ["tu", 0], ["l'utilises", 0]], "temps": [0.655, 1.08, 1.2], "debut": 0.655, "fin": 1.4000000000000001}, {"mots": [["comme", 0], ["ça,", 0]], "temps": [1.6, 1.78], "debut": 1.6, "fin": 1.845}, {"mots": [["là,", 0], ["t'as", 0]], "temps": [2.045, 2.34], "debut": 2.045, "fin": 2.32}, {"mots": [["des", 0], ["résultats.", 0]], "temps": [2.52, 2.64], "debut": 2.52, "fin": 3.004999999999997}];
E.module({
  id: "txt-st-s10", t0: 46.0600, dur: 3.1050, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s10",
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
