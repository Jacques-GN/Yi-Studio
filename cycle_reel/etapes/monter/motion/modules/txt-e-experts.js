/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage. pour les experts */
const GROUPES = [{"mots": [["pour", 0], ["les", 0], ["experts", 1]], "temps": [0.0, 0.26, 0.62], "debut": 0.0, "fin": 0.9499999999999997}];
E.module({
  id: "txt-e-experts", t0: 2.1000, dur: 1.2000, fps: 30, alpha: true,
  format: '1080x1920', titre: "pour les experts",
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
