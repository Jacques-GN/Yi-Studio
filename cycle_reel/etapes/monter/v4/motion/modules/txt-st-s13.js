/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["C'est", 0], ["parce", 0], ["que", 0]], "temps": [0.027, 0.452, 0.612], "debut": 0.027, "fin": 0.512}, {"mots": [["moi,", 0], ["je", 0], ["me", 0]], "temps": [0.712, 0.832, 0.912], "debut": 0.712, "fin": 0.812}, {"mots": [["suis", 0], ["formé", 0], ["sur", 0]], "temps": [1.012, 1.052, 1.332], "debut": 1.012, "fin": 1.232}, {"mots": [["le", 0], ["montage", 0], ["vidéo.", 0]], "temps": [1.432, 1.532, 1.692], "debut": 1.432, "fin": 1.712}, {"mots": [["Donc,", 0], ["je", 0], ["sais", 0]], "temps": [1.912, 2.112, 2.232], "debut": 1.912, "fin": 2.1319999999999997}, {"mots": [["par", 0], ["exemple", 0], ["comment", 0]], "temps": [2.332, 2.512, 2.732], "debut": 2.332, "fin": 2.892}, {"mots": [["monter", 0], ["le", 0], ["vidéo.", 0]], "temps": [3.092, 3.392, 3.512], "debut": 3.092, "fin": 3.622000000000001}];
E.module({
  id: "txt-st-s13", t0: 60.3880, dur: 3.7220, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s13",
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
