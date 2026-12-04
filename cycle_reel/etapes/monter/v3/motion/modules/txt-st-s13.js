/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["C'est", 0], ["parce", 0], ["que", 0], ["moi,", 0]], "temps": [0.027, 0.452, 0.612, 0.712], "debut": 0.027, "fin": 0.6319999999999999}, {"mots": [["je", 0], ["me", 0], ["suis", 0], ["formé", 0]], "temps": [0.832, 0.912, 1.012, 1.052], "debut": 0.832, "fin": 1.1320000000000001}, {"mots": [["sur", 0], ["le", 0], ["montage", 0], ["vidéo.", 0]], "temps": [1.332, 1.432, 1.532, 1.692], "debut": 1.332, "fin": 1.712}, {"mots": [["Donc,", 0], ["je", 0], ["sais", 0], ["par", 0]], "temps": [1.912, 2.112, 2.232, 2.332], "debut": 1.912, "fin": 2.312}, {"mots": [["exemple", 0], ["comment", 0], ["monter", 0], ["le", 0]], "temps": [2.512, 2.732, 3.092, 3.392], "debut": 2.512, "fin": 3.312}, {"mots": [["vidéo.", 0]], "temps": [3.512], "debut": 3.512, "fin": 3.4720000000000013}];
E.module({
  id: "txt-st-s13", t0: 60.3880, dur: 3.7220, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s13",
  build(S) {
    // l'identité de la chaîne (E.identite) : police des titres et accent, même dans un projet au thème plus ancien
    if (E.identite) { const P = E.identite.polices;
      S.style.setProperty('--police-titre', P.texte.famille); S.style.setProperty('--police-accent', P.texte.famille);
      S.style.setProperty('--accent', E.identite.couleurs.accent); }
    
    this.G = GROUPES.map(g => E.groupe(S, g.mots, { y: 900, size: 84 }));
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
