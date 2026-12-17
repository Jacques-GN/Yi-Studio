/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Et", 0], ["l'IA", 0], ["va", 0]], "temps": [0.0, 0.22, 0.42], "debut": 0.0, "fin": 0.36000000000000004}, {"mots": [["m'aider,", 0], ["elle", 0], ["va", 0]], "temps": [0.56, 0.84, 1.0], "debut": 0.56, "fin": 0.8400000000000001}, {"mots": [["me", 0], ["donner", 0], ["la", 0]], "temps": [1.04, 1.12, 1.2], "debut": 1.04, "fin": 1.1}, {"mots": [["bonne", 0], ["réponse", 0], ["parce", 0]], "temps": [1.3, 1.42, 1.66], "debut": 1.3, "fin": 1.6400000000000001}, {"mots": [["que", 0], ["c'est", 0]], "temps": [1.84, 1.92], "debut": 1.84, "fin": 1.8800000000000001}, {"mots": [["l'intelligence", 0], ["artificielle.", 0]], "temps": [2.08, 2.46], "debut": 2.08, "fin": 2.952999999999997}];
E.module({
  id: "txt-st-s04", t0: 17.4200, dur: 3.0530, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s04",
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
