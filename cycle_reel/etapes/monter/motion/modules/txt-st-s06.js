/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Et", 0], ["ça,", 0]], "temps": [0.055, 0.41], "debut": 0.055, "fin": 0.5049999999999999}, {"mots": [["t'as", 0], ["dû", 0], ["le", 0], ["voir,", 0]], "temps": [0.705, 0.865, 0.965, 1.085], "debut": 0.705, "fin": 1.125}, {"mots": [["c'est", 0], ["déjà", 0], ["bêté", 0]], "temps": [1.325, 1.545, 1.665], "debut": 1.325, "fin": 1.665}, {"mots": [["d'expertise", 0], ["dans", 0]], "temps": [1.865, 2.445], "debut": 1.865, "fin": 2.385}, {"mots": [["n'importe", 0], ["quelle", 0]], "temps": [2.585, 2.865], "debut": 2.585, "fin": 2.8249999999999997}, {"mots": [["expertise.", 0]], "temps": [3.025], "debut": 3.025, "fin": 3.0599999999999987}];
E.module({
  id: "txt-st-s06", t0: 23.7150, dur: 3.3100, fps: 30, alpha: true,
  format: '1080x1920', titre: "txt-st-s06",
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
