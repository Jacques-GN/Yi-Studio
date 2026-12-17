/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Pas", 0], ["du", 0], ["tout.", 0]], "temps": [0.032, 0.327, 0.487], "debut": 0.032, "fin": 0.447}, {"mots": [["Moi,", 0], ["je", 0], ["sais,", 0]], "temps": [0.647, 1.007, 1.147], "debut": 0.647, "fin": 1.147}, {"mots": [["les", 0], ["réponses", 0], ["qu'ils", 0]], "temps": [1.347, 1.487, 1.787], "debut": 1.347, "fin": 1.687}, {"mots": [["donnent,", 0], ["elles", 0]], "temps": [1.887, 2.142], "debut": 1.887, "fin": 2.367}, {"mots": [["sont", 0], ["éclatées.", 0]], "temps": [2.567, 2.727], "debut": 2.567, "fin": 3.142000000000001}];
E.module({
  id: "txt-st-s05", t0: 20.4730, dur: 3.2420, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s05",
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
