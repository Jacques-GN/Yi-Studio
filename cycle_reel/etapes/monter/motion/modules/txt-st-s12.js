/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Je", 0], ["pourrais", 0], ["même", 0], ["te", 0]], "temps": [0.045, 0.275, 0.445, 0.595], "debut": 0.045, "fin": 0.5149999999999999}, {"mots": [["donner", 0], ["un", 0], ["autre", 0]], "temps": [0.715, 0.985, 1.175], "debut": 0.715, "fin": 1.115}, {"mots": [["exemple.", 0], ["Parce", 0]], "temps": [1.315, 1.445], "debut": 1.315, "fin": 1.495}, {"mots": [["qu'en", 0], ["ce", 0], ["moment,", 0]], "temps": [1.695, 1.925, 2.025], "debut": 1.695, "fin": 2.0949999999999998}, {"mots": [["je", 0], ["suis", 0], ["beaucoup", 0]], "temps": [2.295, 2.435, 2.755], "debut": 2.295, "fin": 3.155}, {"mots": [["sur", 0], ["le", 0], ["montage", 0]], "temps": [3.355, 3.515, 3.595], "debut": 3.355, "fin": 3.6149999999999998}, {"mots": [["vidéo", 0], ["avec", 0], ["l'IA.", 0]], "temps": [3.815, 4.135, 4.495], "debut": 3.815, "fin": 4.552999999999997}];
E.module({
  id: "txt-st-s12", t0: 55.5850, dur: 4.8030, fps: 30, alpha: true,
  format: '1080x1920', titre: "txt-st-s12",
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
