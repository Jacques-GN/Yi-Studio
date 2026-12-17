/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Et", 0], ["puis", 0], ["comment", 0]], "temps": [0.045, 0.575, 0.935], "debut": 0.045, "fin": 1.225}, {"mots": [["tu", 0], ["réfléchis,", 0]], "temps": [1.425, 1.655], "debut": 1.425, "fin": 2.4}, {"mots": [["trouver", 0], ["des", 0], ["solutions.", 0]], "temps": [2.6, 3.155, 3.295], "debut": 2.6, "fin": 3.624999999999998}];
E.module({
  id: "txt-st-s08", t0: 31.8850, dur: 3.7250, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s08",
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
