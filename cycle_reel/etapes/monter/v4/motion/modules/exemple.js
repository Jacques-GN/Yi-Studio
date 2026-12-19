/* Module exemple neutre (4 s) : une carte posée sur le papier, une étiquette, un chiffre qui défile puis se pose, une phrase
   centrée mot à mot. Les mots sont locaux pour que l'exemple tourne sans voix ; dans un vrai passage, t0 = début du passage sur
   l'horloge du film et E.w('mot') donne le temps local du mot dit (mots.js). Chaque élément apparaît sur son mot.
   Socle : couleurs et polices viennent de l'identité de la chaîne (E.identite, ou les variables --id-*), jamais en dur. */
E.mots([{ w: 'Trois', t: 0.6, fin: 0.9 }, { w: 'étapes', t: 0.95, fin: 1.4 }, { w: 'suffisent', t: 1.5, fin: 2.0 }, { w: 'vraiment.', t: 2.1, fin: 2.6 }]);
const C = E.identite.couleurs, P = E.identite.polices;
E.module({
  id: 'exemple', t0: 0, dur: 4, titre: 'Exemple neutre : carte, étiquette, chiffre, phrase centrée',
  build(S) {
    this.T = { trois: E.w('Trois'), etapes: E.w('étapes'), suff: E.w('suffisent'), vrai: E.w('vraiment.') };
    this.cam = E.el('div', 'full', S); E.css(E.el('div', 'full', this.cam), { inset: '-200px', background: C.papier });
    // le son vient de l'animation : chaque élément animé est marqué, le moteur mesure l'instant où il se pose
    this.carte = E.son(E.el('div', 'carte', this.cam), 'carte', 'principal');
    E.css(this.carte, { left: '660px', top: '220px', width: '600px', height: '380px', background: C.blanc, borderColor: C.encre });
    this.tag = E.son(E.el('div', 'tag', this.cam, 'Méthode'), 'mot', 'secondaire');
    E.css(this.tag, { left: '700px', top: '190px', fontFamily: P.texte.famille, color: C.accent, borderColor: C.encre });
    this.ch = E.son(E.el('div', 'center chiffre', this.cam, '0'), 'impact', 'principal');
    E.css(this.ch, { top: '410px', fontFamily: P.titre.famille, color: C.accent, webkitTextStroke: '0' });
    this.g = E.groupe(this.cam, [['Trois'], ['étapes', 1], ['suffisent'], ['vraiment.']], { y: 720, size: 72, color: C.encre });
    E.css(this.g.g, { textShadow: 'none', fontFamily: P.titre.famille, fontWeight: P.titre.graisse, letterSpacing: P.titre.interlettre });
    this.g.spans.forEach(s => E.son(s, 'mot', 'secondaire'));
    E.el('div', 'vignette', S);
  },
  render(t) {
    const T = this.T, { eo5, prog, spring, lerp } = E;
    const c = eo5(prog(t, 0, 0.5)); this.carte.style.transform = `translateY(${(1 - c) * 500}px) rotate(${(1 - c) * 6 - 1}deg)`;
    const g = spring(prog(t, 0.2, 0.8)); this.tag.style.transform = `scale(${0.5 + 0.5 * g}) rotate(-3deg)`; this.tag.style.opacity = E.clamp(g * 4);
    const k = spring(prog(t, T.trois - 0.12, T.trois + 0.6)); this.ch.textContent = String(Math.min(3, Math.floor(prog(t, T.trois - 0.12, T.trois + 0.2) * 3.99)));
    this.ch.style.opacity = E.clamp((t - T.trois + 0.12) * 8); this.ch.style.transform = `translate(-50%,-50%) scale(${0.6 + 0.4 * k})`;
    E.montrerMots(this.g, [T.trois, T.etapes, T.suff, T.vrai], t);
    this.cam.style.transform = `scale(${lerp(1, 1.04, prog(t, 0, 4))})`;
  }
});
