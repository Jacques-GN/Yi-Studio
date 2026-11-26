// Tiles of the Flow grid that appeared since a snapshot. Pure functions: flow.mjs injects them into the browser
// script (their source text), and the tests call them directly.
//
// A tile is { cle, texte }: cle sums it up (name, media source, text), texte is what it says. The grid keeps the newest
// tiles on top, so the old snapshot shows up lower, shifted by the number of new tiles. A project that keeps « Échec »
// tiles from an earlier try must never read them as a new refusal: when the shift cannot be found, no tile is new.
export function tuilesNouvelles(avant, apres, max) {
  if (!avant.length) return apres.slice(0, max);
  for (let s = 0; s <= max && s < apres.length; s++) {
    const m = Math.min(avant.length, apres.length - s);
    let pareil = true;
    for (let i = 0; i < m && pareil; i++) pareil = avant[i].cle === apres[s + i].cle;
    if (pareil) return apres.slice(0, s);
  }
  return [];
}

// The failure text of a tile that appeared since the snapshot, else ''.
export function echecNouveau(avant, apres, max) {
  const t = tuilesNouvelles(avant, apres, max).find(x => /Échec|Failed|inhabituelle|unusual/i.test(x.texte));
  return t ? t.texte : '';
}
