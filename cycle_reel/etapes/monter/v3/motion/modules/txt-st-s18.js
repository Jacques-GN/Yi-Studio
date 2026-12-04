/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Si", 0], ["jamais", 0], ["tu", 0], ["as", 0]], "temps": [0.065, 0.235, 0.825, 1.055], "debut": 0.065, "fin": 0.935}, {"mots": [["déjà", 0], ["l'expérience,", 0]], "temps": [1.135, 1.355], "debut": 1.135, "fin": 1.715}, {"mots": [["tu", 0], ["es", 0], ["un", 0], ["monteur,", 0]], "temps": [1.915, 2.135, 2.195, 2.315], "debut": 1.915, "fin": 2.4549999999999996}, {"mots": [["tu", 0], ["as", 0], ["énormément", 0], ["d'expérience,", 0]], "temps": [2.655, 2.905, 3.135, 3.375], "debut": 2.655, "fin": 4.245}, {"mots": [["tu", 0], ["vas", 0], ["faire", 0], ["des", 0]], "temps": [4.445, 4.675, 4.795, 4.955], "debut": 4.445, "fin": 4.915}, {"mots": [["montages", 0], ["super", 0], ["incroyables.", 0]], "temps": [5.115, 5.73, 6.155], "debut": 5.115, "fin": 6.414999999999992}];
E.module({
  id: "txt-st-s18", t0: 83.8250, dur: 6.6650, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s18",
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
