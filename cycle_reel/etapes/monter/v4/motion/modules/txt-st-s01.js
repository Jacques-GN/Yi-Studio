/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["experts,", 0], ["coachs,", 0]], "temps": [0.22, 1.065], "debut": 0.22, "fin": 1.4200000000000002}, {"mots": [["consultants", 0], ["en", 0], ["fait,", 0]], "temps": [1.62, 2.15, 2.26], "debut": 1.62, "fin": 2.2249999999999996}, {"mots": [["des", 0], ["personnes", 0], ["qui", 0]], "temps": [2.425, 2.74, 3.02], "debut": 2.425, "fin": 2.94}, {"mots": [["ont", 0], ["une", 0], ["expertise,", 0]], "temps": [3.14, 3.22, 3.34], "debut": 3.14, "fin": 3.92}, {"mots": [["qui", 0], ["ont", 0], ["de", 0]], "temps": [4.12, 4.3, 4.4], "debut": 4.12, "fin": 4.29}, {"mots": [["l'expérience", 0], ["depuis", 0], ["des", 0]], "temps": [4.49, 5.09, 5.36], "debut": 4.49, "fin": 5.29}, {"mots": [["années", 0], ["et", 0], ["qui", 0]], "temps": [5.49, 5.87, 6.1], "debut": 5.49, "fin": 6.04}, {"mots": [["connaissent", 0], ["super", 0], ["bien", 0]], "temps": [6.24, 6.5, 6.88], "debut": 6.24, "fin": 6.859999999999999}, {"mots": [["leur", 0], ["sujet.", 0]], "temps": [7.06, 7.22], "debut": 7.06, "fin": 7.377000000000001}];
E.module({
  id: "txt-st-s01", t0: 2.5000, dur: 7.4770, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s01",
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
