/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Tu", 0], ["vas", 0], ["dire", 0], ["fais", 0]], "temps": [0.025, 0.255, 0.335, 0.535], "debut": 0.025, "fin": 0.575}, {"mots": [["moi", 0], ["des", 0], ["recharges.", 0]], "temps": [0.775, 1.32, 1.615], "debut": 0.775, "fin": 1.945}, {"mots": [["Il", 0], ["ne", 0], ["va", 0], ["pas", 0]], "temps": [2.145, 2.375, 2.475, 2.515], "debut": 2.145, "fin": 2.395}, {"mots": [["le", 0], ["faire", 0], ["ça.", 0]], "temps": [2.595, 2.675, 2.815], "debut": 2.595, "fin": 2.769999999999996}];
E.module({
  id: "txt-st-s17", t0: 80.8050, dur: 3.0200, fps: 30, alpha: true,
  format: '1080x1920', titre: "txt-st-s17",
  build(S) {
    // l'identité de la chaîne (E.identite) : police des titres et accent, même dans un projet au thème plus ancien
    if (E.identite) { const P = E.identite.polices;
      S.style.setProperty('--police-titre', P.texte.famille); S.style.setProperty('--police-accent', P.texte.famille);
      S.style.setProperty('--accent', E.identite.couleurs.accent); }
    
    this.G = GROUPES.map(g => E.groupe(S, g.mots, { y: 1599, size: 97 }));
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
