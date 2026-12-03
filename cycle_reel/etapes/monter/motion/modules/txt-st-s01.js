/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["experts,", 0], ["coachs,", 0]], "temps": [0.22, 1.065], "debut": 0.22, "fin": 1.4200000000000002}, {"mots": [["consultants", 0], ["en", 0]], "temps": [1.62, 2.15], "debut": 1.62, "fin": 2.0599999999999996}, {"mots": [["fait,", 0], ["des", 0], ["personnes", 0]], "temps": [2.26, 2.425, 2.74], "debut": 2.26, "fin": 2.82}, {"mots": [["qui", 0], ["ont", 0], ["une", 0]], "temps": [3.02, 3.14, 3.22], "debut": 3.02, "fin": 3.1399999999999997}, {"mots": [["expertise,", 0], ["qui", 0], ["ont", 0]], "temps": [3.34, 4.12, 4.3], "debut": 3.34, "fin": 4.2}, {"mots": [["de", 0], ["l'expérience", 0]], "temps": [4.4, 4.49], "debut": 4.4, "fin": 4.89}, {"mots": [["depuis", 0], ["des", 0], ["années", 0]], "temps": [5.09, 5.36, 5.49], "debut": 5.09, "fin": 5.67}, {"mots": [["et", 0], ["qui", 0], ["connaissent", 0]], "temps": [5.87, 6.1, 6.24], "debut": 5.87, "fin": 6.3}, {"mots": [["super", 0], ["bien", 0], ["leur", 0]], "temps": [6.5, 6.88, 7.06], "debut": 6.5, "fin": 7.02}, {"mots": [["sujet.", 0]], "temps": [7.22], "debut": 7.22, "fin": 7.227}];
E.module({
  id: "txt-st-s01", t0: 2.5000, dur: 7.4770, fps: 30, alpha: true,
  format: '1080x1920', titre: "txt-st-s01",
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
