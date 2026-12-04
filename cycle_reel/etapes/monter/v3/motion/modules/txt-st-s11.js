/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Là,", 0], ["tu", 0], ["ne", 0], ["feras", 0]], "temps": [0.065, 0.305, 0.535, 0.615], "debut": 0.065, "fin": 0.575}, {"mots": [["pas", 0], ["partie", 0], ["des", 0], ["entrepreneurs", 0]], "temps": [0.775, 0.975, 1.62, 1.915], "debut": 0.775, "fin": 2.235}, {"mots": [["qui", 0], ["disent,", 0]], "temps": [2.435, 2.715], "debut": 2.435, "fin": 2.835}, {"mots": [["oui,", 0], ["j'utilise", 0], ["l'IA,", 0]], "temps": [3.035, 3.455, 4.075], "debut": 3.035, "fin": 4.655}, {"mots": [["mais", 0], ["j'ai", 0], ["pas", 0], ["gagné", 0]], "temps": [4.855, 5.495, 5.855, 5.955], "debut": 4.855, "fin": 5.955}, {"mots": [["d'argent.", 0]], "temps": [6.155], "debut": 6.155, "fin": 6.170000000000002}];
E.module({
  id: "txt-st-s11", t0: 49.1650, dur: 6.4200, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s11",
  build(S) {
    // l'identité de la chaîne (E.identite) : police des titres et accent, même dans un projet au thème plus ancien
    if (E.identite) { const P = E.identite.polices;
      S.style.setProperty('--police-titre', P.texte.famille); S.style.setProperty('--police-accent', P.texte.famille);
      S.style.setProperty('--accent', E.identite.couleurs.accent); }
    
    this.G = GROUPES.map(g => E.groupe(S, g.mots, { y: 900, size: 84 }));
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
