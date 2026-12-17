/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Parce", 0], ["que", 0], ["la", 0]], "temps": [0.018, 0.443, 0.563], "debut": 0.018, "fin": 0.463}, {"mots": [["plupart", 0], ["des", 0], ["gens,", 0]], "temps": [0.663, 0.863, 1.023], "debut": 0.663, "fin": 0.923}, {"mots": [["ils", 0], ["pensent", 0], ["que", 0]], "temps": [1.123, 1.283, 1.563], "debut": 1.123, "fin": 1.483}, {"mots": [["l'IA", 0], ["va", 0], ["pouvoir", 0]], "temps": [1.683, 1.903, 2.023], "debut": 1.683, "fin": 2.033}, {"mots": [["faire", 0], ["le", 0], ["travail", 0]], "temps": [2.233, 2.443, 2.553], "debut": 2.233, "fin": 2.718}, {"mots": [["à", 0], ["leur", 0], ["place.", 0]], "temps": [2.918, 3.083, 3.223], "debut": 2.918, "fin": 3.5050000000000003}];
E.module({
  id: "txt-st-s02", t0: 9.9770, dur: 3.6050, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s02",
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
