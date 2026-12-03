/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Et", 0], ["ça", 0], ["donne", 0], ["un", 0]], "temps": [0.0, 0.18, 0.28, 0.42], "debut": 0.0, "fin": 0.34}, {"mots": [["effet", 0], ["en", 0], ["fait", 0], ["où", 0]], "temps": [0.54, 0.93, 1.16, 1.31], "debut": 0.54, "fin": 1.34}, {"mots": [["la", 0], ["personne", 0], ["ne", 0], ["voit", 0]], "temps": [1.54, 1.68, 1.9, 2.0], "debut": 1.54, "fin": 1.9200000000000002}, {"mots": [["pas", 0], ["que", 0], ["tu", 0], ["as", 0]], "temps": [2.12, 2.3, 2.4, 2.48], "debut": 2.12, "fin": 2.32}, {"mots": [["cuté", 0], ["en", 0], ["fait.", 0]], "temps": [2.52, 2.78, 2.88], "debut": 2.52, "fin": 2.825000000000003}];
E.module({
  id: "txt-st-s15", t0: 74.2400, dur: 3.0750, fps: 30, alpha: true,
  format: '1080x1920', titre: "txt-st-s15",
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
