/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Tu", 0], ["sais,", 0]], "temps": [0.045, 0.275], "debut": 0.045, "fin": 0.22499999999999998}, {"mots": [["il", 0], ["n'est", 0], ["pas", 0]], "temps": [0.425, 0.655, 0.775], "debut": 0.425, "fin": 0.6950000000000001}, {"mots": [["meilleur", 0], ["que", 0], ["toi.", 0]], "temps": [0.895, 1.135, 1.295], "debut": 0.895, "fin": 1.305}, {"mots": [["L'IA", 0], ["par", 0], ["rapport", 0]], "temps": [1.505, 1.905, 2.135], "debut": 1.505, "fin": 2.6149999999999998}, {"mots": [["à", 0], ["ton", 0], ["expérience,", 0]], "temps": [2.815, 3.18, 3.475], "debut": 2.815, "fin": 3.715}, {"mots": [["la", 0], ["connaissance", 0], ["que", 0]], "temps": [3.915, 4.135, 4.435], "debut": 3.915, "fin": 4.415}, {"mots": [["tu", 0], ["as.", 0]], "temps": [4.615, 4.715], "debut": 4.615, "fin": 4.760000000000003}];
E.module({
  id: "txt-st-s07", t0: 27.0250, dur: 4.8600, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s07",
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
