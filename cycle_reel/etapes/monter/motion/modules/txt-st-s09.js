/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["L'IA", 0], ["va", 0], ["être", 0], ["super", 0]], "temps": [0.07, 0.43, 0.57, 0.71], "debut": 0.07, "fin": 0.8300000000000001}, {"mots": [["puissante", 0], ["si", 0], ["jamais", 0]], "temps": [1.03, 1.35, 1.47], "debut": 1.03, "fin": 1.43}, {"mots": [["tu", 0], ["l'utilises", 0], ["comme", 0]], "temps": [1.63, 1.75, 2.03], "debut": 1.63, "fin": 2.01}, {"mots": [["outil.", 0]], "temps": [2.21], "debut": 2.21, "fin": 2.4499999999999997}, {"mots": [["C'est-à-dire,", 0], ["toi,", 0]], "temps": [2.65, 3.49], "debut": 2.65, "fin": 3.61}, {"mots": [["t'as", 0], ["la", 0]], "temps": [3.81, 3.95], "debut": 3.81, "fin": 3.87}, {"mots": [["connaissance", 0], ["et", 0], ["tu", 0]], "temps": [4.07, 4.68, 4.91], "debut": 4.07, "fin": 4.85}, {"mots": [["l'utilises", 0], ["pour", 0]], "temps": [5.05, 5.69], "debut": 5.05, "fin": 5.85}, {"mots": [["pouvoir,", 0], ["ce", 0], ["que", 0]], "temps": [6.05, 6.82, 7.495], "debut": 6.05, "fin": 7.59}, {"mots": [["toi,", 0], ["tu", 0], ["dois", 0], ["faire", 0]], "temps": [7.79, 7.93, 8.07, 8.21], "debut": 7.79, "fin": 8.23}, {"mots": [["en", 0], ["fait", 0]], "temps": [8.43, 8.53], "debut": 8.43, "fin": 8.41}, {"mots": [["manuellement,", 0], ["tu", 0], ["le", 0]], "temps": [8.61, 9.3, 9.53], "debut": 8.61, "fin": 9.450000000000001}, {"mots": [["délègues", 0], ["à", 0], ["l'IA.", 0]], "temps": [9.65, 10.045, 10.21], "debut": 9.65, "fin": 10.200000000000003}];
E.module({
  id: "txt-st-s09", t0: 35.6100, dur: 10.4500, fps: 30, alpha: true,
  format: '1080x1920', titre: "txt-st-s09",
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
