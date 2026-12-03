/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage. Et ça, tu ne sais pas. Même si tu connais l'intelligence artificielle, tu as l'outil super puissant. */
const GROUPES = [{"mots": [["Et", 0], ["ça,", 0]], "temps": [0.095, 0.185], "debut": 0.095, "fin": 0.07500000000000001}, {"mots": [["tu", 0], ["ne", 0], ["sais", 0], ["pas.", 0]], "temps": [0.275, 0.425, 0.605, 0.645], "debut": 0.275, "fin": 0.625}, {"mots": [["Même", 0], ["si", 0], ["tu", 0], ["connais", 0]], "temps": [0.825, 1.185, 1.285, 1.405], "debut": 0.825, "fin": 1.405}, {"mots": [["l'intelligence", 0]], "temps": [1.605], "debut": 1.605, "fin": 1.555}, {"mots": [["artificielle,", 0], ["tu", 0], ["as", 0]], "temps": [1.755, 2.365, 2.485], "debut": 1.755, "fin": 2.3249999999999997}, {"mots": [["l'outil", 0], ["super", 0]], "temps": [2.525, 2.805], "debut": 2.525, "fin": 2.945}, {"mots": [["puissant.", 0]], "temps": [3.145], "debut": 3.145, "fin": 3.240000000000009}];
E.module({
  id: "txt-st-s16", t0: 77.3150, dur: 3.4900, fps: 30, alpha: true,
  format: '1080x1920', titre: "Et ça, tu ne sais pas. Même si tu connais l'intelligence artificielle, tu as l'outil super puissant.",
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
