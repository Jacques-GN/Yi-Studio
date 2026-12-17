/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Par", 0], ["exemple,", 0]], "temps": [0.083, 0.378], "debut": 0.083, "fin": 0.438}, {"mots": [["je", 0], ["sais", 0], ["pas,", 0]], "temps": [0.638, 0.818, 0.878], "debut": 0.638, "fin": 0.758}, {"mots": [["tu", 0], ["veux", 0], ["plus", 0]], "temps": [0.958, 1.178, 1.478], "debut": 0.958, "fin": 1.4180000000000001}, {"mots": [["de", 0], ["visibilité", 0], ["sur", 0]], "temps": [1.618, 1.698, 2.243], "debut": 1.618, "fin": 2.3379999999999996}, {"mots": [["les", 0], ["réseaux,", 0]], "temps": [2.538, 2.658], "debut": 2.538, "fin": 2.808}, {"mots": [["je", 0], ["demande", 0]], "temps": [3.008, 3.238], "debut": 3.008, "fin": 3.298}, {"mots": [["à", 0], ["l'IA.", 0]], "temps": [3.498, 3.618], "debut": 3.498, "fin": 3.738000000000001}];
E.module({
  id: "txt-st-s03", t0: 13.5820, dur: 3.8380, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s03",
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
