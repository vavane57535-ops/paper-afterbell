// Qui parle ? Chaque bip d'une voix ouvre la bouche du personnage à qui elle appartient.
const LA = new Set();
// l'œil du joueur : mis à jour à chaque image par rendu.js
export const VUE = { x: 0, y: -999, z: 0 };
export const present = P => { LA.add(P); }, parti = P => { LA.delete(P); };
/* voix : gabarit (babil.js) ; p : d'où part le son ; k : voyelle ; v : force. Le nom d'abord, sinon le plus proche de la bouche. */
export function bip(voix, p, k, v) {
  let m = null, dm = 1.3; const nom = String(voix).split('_')[0]; for (const P of LA) { if (!P.perso?.visage || !P.visible || P.muet) continue; const memes = P.nom === nom || P.modele === nom || String(P.modele).startsWith(nom + '_'); let d = 9; if (p) d = Math.hypot(P.p.x - p.x, P.p.z - p.z); if (memes) d = p ? d * .2 : 0; else if (!p) continue; if (d < dm) { dm = d; m = P; } }
  m?.dit?.(k, v); return m;
}
