/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Même", 0], ["si", 0], ["ce", 0], ["n'est", 0]], "temps": [0.07, 0.11, 0.15, 0.23], "debut": 0.07, "fin": 0.07}, {"mots": [["pas", 0], ["besoin", 0], ["d'être", 0], ["incroyable", 0]], "temps": [0.27, 0.39, 0.63, 0.85], "debut": 0.27, "fin": 1.01}, {"mots": [["pour", 0], ["ce", 0], ["que", 0], ["nous,", 0]], "temps": [1.21, 1.39, 1.51, 1.59], "debut": 1.21, "fin": 1.51}, {"mots": [["on", 0], ["fait.", 0]], "temps": [1.71, 1.85], "debut": 1.71, "fin": 2.05}, {"mots": [["Mais", 0], ["tu", 0], ["vas", 0], ["forcément", 0]], "temps": [2.25, 3.02, 3.25, 3.39], "debut": 2.25, "fin": 3.53}, {"mots": [["avoir", 0], ["des", 0], ["meilleurs", 0], ["montages", 0]], "temps": [3.73, 3.91, 4.01, 4.17], "debut": 3.73, "fin": 4.694999999999999}, {"mots": [["que", 0], ["quelqu'un", 0], ["qui", 0], ["ne", 0]], "temps": [4.895, 5.19, 5.615, 5.91], "debut": 4.895, "fin": 5.89}, {"mots": [["connaissait", 0], ["rien", 0], ["au", 0], ["montage.", 0]], "temps": [6.09, 6.37, 6.57, 6.65], "debut": 6.09, "fin": 7.0020000000000095}];
E.module({
  id: "txt-st-s19", t0: 90.4900, dur: 7.2520, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s19",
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
