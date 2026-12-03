/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage. tu le délègues à l'IA */
const GROUPES = [{"mots": [["tu", 0], ["le", 0], ["délègues", 1], ["à", 0]], "temps": [0.06, 0.29, 0.41, 0.805], "debut": 0.06, "fin": 0.77}, {"mots": [["l'IA", 0]], "temps": [0.97], "debut": 0.97, "fin": 0.9499999999999957}];
E.module({
  id: "txt-e-delegues", t0: 44.8500, dur: 1.2000, fps: 30, alpha: true,
  format: '1080x1920', titre: "tu le délègues à l'IA",
  build(S) {
    // l'identité de la chaîne (E.identite) : police des titres et accent, même dans un projet au thème plus ancien
    if (E.identite) { const P = E.identite.polices;
      S.style.setProperty('--police-titre', P.titre.famille); S.style.setProperty('--police-accent', P.titre.famille);
      S.style.setProperty('--accent', E.identite.couleurs.accent); }
    
    this.G = GROUPES.map(g => E.groupe(S, g.mots, { y: 1599, size: 149 }));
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
