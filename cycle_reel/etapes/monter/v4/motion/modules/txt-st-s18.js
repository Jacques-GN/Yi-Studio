/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Si", 0], ["jamais", 0], ["tu", 0]], "temps": [0.065, 0.235, 0.825], "debut": 0.065, "fin": 0.855}, {"mots": [["as", 0], ["déjà", 0], ["l'expérience,", 0]], "temps": [1.055, 1.135, 1.355], "debut": 1.055, "fin": 1.715}, {"mots": [["tu", 0], ["es", 0], ["un", 0]], "temps": [1.915, 2.135, 2.195], "debut": 1.915, "fin": 2.1149999999999998}, {"mots": [["monteur,", 0], ["tu", 0], ["as", 0]], "temps": [2.315, 2.655, 2.905], "debut": 2.315, "fin": 2.9349999999999996}, {"mots": [["énormément", 0], ["d'expérience,", 0]], "temps": [3.135, 3.375], "debut": 3.135, "fin": 4.245}, {"mots": [["tu", 0], ["vas", 0], ["faire", 0]], "temps": [4.445, 4.675, 4.795], "debut": 4.445, "fin": 4.755}, {"mots": [["des", 0], ["montages", 0]], "temps": [4.955, 5.115], "debut": 4.955, "fin": 5.53}, {"mots": [["super", 0], ["incroyables.", 0]], "temps": [5.73, 6.155], "debut": 5.73, "fin": 6.564999999999992}];
E.module({
  id: "txt-st-s18", t0: 83.8250, dur: 6.6650, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s18",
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
