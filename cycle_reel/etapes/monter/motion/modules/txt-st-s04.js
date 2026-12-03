/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Et", 0], ["l'IA", 0], ["va", 0], ["m'aider,", 0]], "temps": [0.0, 0.22, 0.42, 0.56], "debut": 0.0, "fin": 0.6399999999999999}, {"mots": [["elle", 0], ["va", 0], ["me", 0], ["donner", 0]], "temps": [0.84, 1.0, 1.04, 1.12], "debut": 0.84, "fin": 1.0}, {"mots": [["la", 0], ["bonne", 0], ["réponse", 0]], "temps": [1.2, 1.3, 1.42], "debut": 1.2, "fin": 1.46}, {"mots": [["parce", 0], ["que", 0], ["c'est", 0]], "temps": [1.66, 1.84, 1.92], "debut": 1.66, "fin": 1.8800000000000001}, {"mots": [["l'intelligence", 0]], "temps": [2.08], "debut": 2.08, "fin": 2.26}, {"mots": [["artificielle.", 0]], "temps": [2.46], "debut": 2.46, "fin": 2.8029999999999973}];
E.module({
  id: "txt-st-s04", t0: 17.4200, dur: 3.0530, fps: 30, alpha: true,
  format: '1080x1920', titre: "txt-st-s04",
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
