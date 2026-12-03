/* Module écrit par le kit (yi/rendu/motion_dom/gabarits.py, gabarit phrase) : ne pas l'éditer, il est réécrit
   à chaque assemblage. Pas du tout. */
const GROUPES = [{"mots": [["Pas", 0], ["du", 0], ["tout.", 0]], "temps": [0.105, 0.4, 0.56], "debut": 0.105, "fin": 0.9500000000000028}];
E.module({
  id: "txt-e-pas-du-tout", t0: 20.4000, dur: 1.2000, fps: 30, alpha: false,
  format: '1080x1920', titre: "Pas du tout.",
  build(S) {
    // l'identité de la chaîne (E.identite) : police des titres et accent, même dans un projet au thème plus ancien
    if (E.identite) { const P = E.identite.polices;
      S.style.setProperty('--police-titre', P.titre.famille); S.style.setProperty('--police-accent', P.titre.famille);
      S.style.setProperty('--accent', E.identite.couleurs.accent); }
    E.el('div', 'bg-noir', S);
    this.G = GROUPES.map(g => E.groupe(S, g.mots, { y: 836, size: 249 }));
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
