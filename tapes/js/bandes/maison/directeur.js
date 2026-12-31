// Le directeur : il sait où est le joueur, Simon non. Il ne donne jamais un point à Simon, seulement deux ou trois pièces où aller voir,
// et il l'éloigne quand la pression a assez duré. Tout ce qui sent la triche s'arrête ici.
import { OUVERTURES, LIAISONS, nomDe, E1, E2 } from './plan.js';
const lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, tire = ([a, b]) => a + Math.random() * (b - a);
// pièces voisines, par les portes, les arches et les escaliers
export const VOISINES = {}; { const lie = (a, b) => { if (a === b || a === 'dehors' || b === 'dehors') return; (VOISINES[a] ||= new Set()).add(b); (VOISINES[b] ||= new Set()).add(a); }; for (const o of OUVERTURES) if (['arche', 'porte', 'libre'].includes(o.type)) lie(nomDe(o.a), nomDe(o.b)); for (const l of LIAISONS) if (nomDe(l.a) !== 'mezzanine' || l.trou) lie(nomDe(l.a), nomDe(l.b)); }
const BAS = ['cuisine', 'salon', 'cagibi', 'hobby', 'infirmerie', 'bains', 'hall'], HAUT = ['daniel', 'claire', 'engel', 'sofia', 'biscuit', 'anova', 'mezzanine'];
export const etageDe = y => y > E2 - .5 ? 2 : y > E1 - .8 ? 1 : 0;
export class Directeur {
  constructor(F) { this.F = F; this.remet(); }
  remet() { this.M = 15; this.loin = null; this.signe = this.F.t || 0; this.appel = null; this.pression = 0; }
  // il s'éloigne pour un temps : on l'entend vivre ailleurs
  eloigne(d) { const F = this.F; this.loin = F.t + (d ?? tire(F.V.absence)); this.appel = null; } get absent() { return !!this.loin && this.F.t < this.loin; }
  // un endroit précis de la maison réclame son attention (un grand bruit, un objectif) : des pièces, dans l'ordre
  demande(L) { this.appel = L; this.loin = null; }
  maj(dt) {
    const F = this.F, S = F.simon, W = F.V, J = F.joueur, d = S.dj ?? 99, chasse = S.enChasse, meme = Math.abs(S.c.p.y - J.p.y) < 1.8; let m = -2; if (!S.actif) { this.M = Math.max(0, this.M - 3 * dt); return; }
    if (chasse) m = 8; else if (S.voit && d < 8) m = 6; else if (J.cache && S.piece === F.zone && meme) m = 5; else if (S.piece === F.zone && meme) m = 3; else if (meme && F.t - S.dernierPas < 1.5) m = 2; else if (this.absent) m = -3; this.M = lim(this.M + m * dt, 0, 100); if (F.t - S.dernierPas < 1 && S.audible > .06 || chasse) this.signe = F.t;
    // lumière rallumée : il a une raison de rester, il va la couper
    if (this.M >= W.menaceMax && !F.e.courant && !this.absent && !chasse && (S.tache?.prio || 0) < 4) { this.eloigne(); this.M = W.menaceMax * .7; S.libere(3); }
  }
  // deux ou trois pièces, jamais la position du joueur
  zone() {
    const F = this.F, S = F.simon, z = F.zone, m = (a, n) => a.sort(() => Math.random() - .5).slice(0, n); if (this.appel) { const L = this.appel; this.appel = null; return L; }
    if (this.absent) { const e = etageDe(F.joueur.p.y), L = (e === 0 ? HAUT : BAS).filter(p => p !== z); return m([...L], 3); } if (z === 'dehors') return m([...BAS], 2);
    const v = [z, ...(VOISINES[z] || [])], long = F.t - this.signe > F.V.vide; if (this.M > F.V.menaceMin && !long) { const w = new Set(v.flatMap(p => [...(VOISINES[p] || [])])); w.delete(z); return m([...w], 2); } // tension moyenne : à deux pièces d'ici
    return m(v.filter(p => p !== 'mezzanine' || etageDe(F.joueur.p.y) === 1), 3); }
}
