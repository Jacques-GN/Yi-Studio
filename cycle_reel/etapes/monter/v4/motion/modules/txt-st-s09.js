/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage. L'IA va être super puissante si jamais tu l'utilises comme outil. C'est-à-dire, toi, t'as la connaissance et tu l'utilises pour pouvoir, ce que toi, tu dois faire en fait manuellement, tu le délègues à l'IA. */
const GROUPES = [{"mots": [["L'IA", 0], ["va", 0], ["être", 0]], "temps": [0.07, 0.43, 0.57], "debut": 0.07, "fin": 0.51}, {"mots": [["super", 0], ["puissante", 0], ["si", 0]], "temps": [0.71, 1.03, 1.35], "debut": 0.71, "fin": 1.27}, {"mots": [["jamais", 0], ["tu", 0], ["l'utilises", 0]], "temps": [1.47, 1.63, 1.75], "debut": 1.47, "fin": 1.8299999999999998}, {"mots": [["comme", 0], ["outil.", 0]], "temps": [2.03, 2.21], "debut": 2.03, "fin": 2.4499999999999997}, {"mots": [["C'est-à-dire,", 0], ["toi,", 0]], "temps": [2.65, 3.49], "debut": 2.65, "fin": 3.61}, {"mots": [["t'as", 0], ["la", 0], ["connaissance", 0]], "temps": [3.81, 3.95, 4.07], "debut": 3.81, "fin": 4.4799999999999995}, {"mots": [["et", 0], ["tu", 0], ["l'utilises", 0]], "temps": [4.68, 4.91, 5.05], "debut": 4.68, "fin": 5.49}, {"mots": [["pour", 0], ["pouvoir,", 0]], "temps": [5.69, 6.05], "debut": 5.69, "fin": 6.62}, {"mots": [["ce", 0], ["que", 0], ["toi,", 0]], "temps": [6.82, 7.495, 7.79], "debut": 6.82, "fin": 7.7299999999999995}, {"mots": [["tu", 0], ["dois", 0], ["faire", 0]], "temps": [7.93, 8.07, 8.21], "debut": 7.93, "fin": 8.23}, {"mots": [["en", 0], ["fait", 0], ["manuellement,", 0]], "temps": [8.43, 8.53, 8.61], "debut": 8.43, "fin": 9.100000000000001}, {"mots": [["tu", 0], ["le", 0], ["délègues", 0]], "temps": [9.3, 9.53, 9.65], "debut": 9.3, "fin": 9.845}, {"mots": [["à", 0], ["l'IA.", 0]], "temps": [10.045, 10.21], "debut": 10.045, "fin": 10.350000000000003}];
E.module({
  id: "txt-st-s09", t0: 35.6100, dur: 10.4500, fps: 30, alpha: true,
  format: '1920x1080', titre: "L'IA va être super puissante si jamais tu l'utilises comme outil. C'est-à-dire, toi, t'as la connaissance et tu l'utilises pour pouvoir, ce que toi, tu dois faire en fait manuellement, tu le délègues à l'IA.",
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
