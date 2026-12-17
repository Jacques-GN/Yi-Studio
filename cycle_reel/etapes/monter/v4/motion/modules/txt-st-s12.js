/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage.  */
const GROUPES = [{"mots": [["Je", 0], ["pourrais", 0], ["même", 0]], "temps": [0.045, 0.275, 0.445], "debut": 0.045, "fin": 0.39499999999999996}, {"mots": [["te", 0], ["donner", 0], ["un", 0]], "temps": [0.595, 0.715, 0.985], "debut": 0.595, "fin": 0.9750000000000001}, {"mots": [["autre", 0], ["exemple.", 0]], "temps": [1.175, 1.315], "debut": 1.175, "fin": 1.245}, {"mots": [["Parce", 0], ["qu'en", 0], ["ce", 0]], "temps": [1.445, 1.695, 1.925], "debut": 1.445, "fin": 1.825}, {"mots": [["moment,", 0], ["je", 0], ["suis", 0]], "temps": [2.025, 2.295, 2.435], "debut": 2.025, "fin": 2.5549999999999997}, {"mots": [["beaucoup", 0], ["sur", 0], ["le", 0]], "temps": [2.755, 3.355, 3.515], "debut": 2.755, "fin": 3.395}, {"mots": [["montage", 0], ["vidéo", 0]], "temps": [3.595, 3.815], "debut": 3.595, "fin": 3.9349999999999996}, {"mots": [["avec", 0], ["l'IA.", 0]], "temps": [4.135, 4.495], "debut": 4.135, "fin": 4.702999999999998}];
E.module({
  id: "txt-st-s12", t0: 55.5850, dur: 4.8030, fps: 30, alpha: true,
  format: '1920x1080', titre: "txt-st-s12",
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
