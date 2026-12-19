/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Là,", 0], ["tu", 0], ["ne", 0]], "temps": [0.065, 0.305, 0.535], "debut": 0.065, "fin": 0.415}, {"mots": [["feras", 0], ["pas", 0], ["partie", 0]], "temps": [0.615, 0.775, 0.975], "debut": 0.615, "fin": 1.4200000000000002}, {"mots": [["des", 0], ["entrepreneurs", 0], ["qui", 0]], "temps": [1.62, 1.915, 2.435], "debut": 1.62, "fin": 2.5149999999999997}, {"mots": [["disent,", 0], ["oui,", 0]], "temps": [2.715, 3.035], "debut": 2.715, "fin": 3.255}, {"mots": [["j'utilise", 0], ["l'IA,", 0]], "temps": [3.455, 4.075], "debut": 3.455, "fin": 4.655}, {"mots": [["mais", 0], ["j'ai", 0], ["pas", 0]], "temps": [4.855, 5.495, 5.855], "debut": 4.855, "fin": 5.755}, {"mots": [["gagné", 0], ["d'argent.", 0]], "temps": [5.955, 6.155], "debut": 5.955, "fin": 6.320000000000002}];
E.module({
  id: "txt-st-s11", t0: 49.1650, dur: 6.4200, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s11",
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
