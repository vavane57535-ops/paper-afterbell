// Le chef d'orchestre. Une seule musique à la fois, posée sur une platine. Elle joue, elle ralentit, elle se tait, elle repart.
// phase : tu (pas de musique du tout), joue, freine (1,36 s : le joueur est prévenu), silence, bras (le bras revient sur le disque, 2,48 s).
import * as THREE from 'three';
const V = THREE.Vector3, tire = ([a, b]) => a + Math.random() * (b - a);
export const FREIN = 1.36, BRAS = 2.48;
const ENTREES = { bal: [.001, 16, 32, 48], valse: [24, 48, 96] }, NOMS = { bal: ['valse_bal', 'bal_loin', 'bal_coupe'], valse: ['valse', 'valse_loin', 'valse_coupe'] };
export class Musique {
  constructor(F) { this.F = F; this.L = []; this.phase = 'tu'; this.p = new V(); }
  remet() { this.arrete(.05); this.phase = 'tu'; this.auto = false; this.puis = null; this.genre = 'valse'; this.source = 'gym'; this.t = 0; this.T = 0; this.n = 0; this.sT = -99; this.silences = 0; this.tournes(); }
  get joue() { return this.phase === 'joue' || this.phase === 'freine'; } get tait() { return this.phase === 'silence' || this.phase === 'bras'; }
  tournes() { for (const q of this.F.B.platines) q.tourne = this.phase === 'joue' && q.id === this.source; }
  arrete(f = .03) { for (const h of this.L) h.stop(f); this.L = []; }
  // la même musique deux fois : celle de la platine, dans l'espace, et son écho lointain, partout dans l'école
  sons(debut, v = 1) { const F = this.F, [a, b] = NOMS[this.genre], q = F.B.platines.find(q => q.id === this.source) || F.B.platines[0]; this.p.set(...q.p); this.arrete(); this.va = 1.4; this.L = [F.son(a, { p: this.p, portee: 60, v: 1.4 * v, boucle: true, debut, bus: 'musique' }), F.son(b, { v: 0, boucle: true, debut, bus: 'musique' })]; this.loin = v ? 1 : 0; this.volT = 0; }
  // le début d'une phrase, jamais au milieu
  entree() { const E = ENTREES[this.genre]; return E[this.n++ % E.length]; }
  debut_() { const e = this.entree(); return e > 90 ? .001 : e; }
  lance(genre = this.genre, id = 'gym') { this.genre = genre; this.source = id; this.sons(this.debut_()); this.phase = 'joue'; this.t = 0; this.T = tire(this.F.V.musique.joue); this.tournes(); this.F.surMusique(true); }
  premier(d) { if (this.phase === 'bras') this.puis = d; else { this.t = 0; this.T = d; } }
  // elle ralentit, puis plus rien
  coupe(d) { if (this.phase !== 'joue') return false; this.phase = 'freine'; this.t = 0; this.apres = d ?? tire(this.F.V.musique.coupe); this.F.alice.ralentit(FREIN); this.F.son('valse_frein', { v: 1, bus: 'musique' }); this.F.legende('La musique ralentit', null, 2); this.tournes(); return true; }
  // coupée net, sans prévenir : quelqu'un a pris la clé
  net(d) { this.arrete(.04); this.F.son(NOMS[this.genre][2], { v: 1, bus: 'musique' }); this.seTait(d); }
  seTait(d) { this.arrete(.03); this.phase = 'silence'; this.t = 0; this.T = d ?? 8; this.sT = this.F.t; this.silences++; this.tournes(); this.F.surMusique(false); }
  bras(id = this.source) { this.arrete(); this.source = id; this.genre = 'valse'; const q = this.F.B.platines.find(q => q.id === id); this.p.set(...q.p); this.F.son('platine_relance', { p: this.p, portee: 60, v: 1.4 }); this.F.son('platine_relance', { v: .3 }); const e = this.entree(); this.sons(e - 2.5, 0); this.phase = 'bras'; this.t = 0; this.T = BRAS; this.F.legende('On repose le bras sur le disque', this.p, 2.4); }
  // le joueur pose lui-même le bras : la valse repart d'ici, et le silence est fini
  platine(id) { this.source = id; this.genre = 'valse'; const f = this.phase === 'tu'; this.sons(this.debut_()); this.phase = 'joue'; this.t = 0; this.T = tire(this.F.V.musique.joue) * (f ? 1 : .8); this.tournes(); this.F.surMusique(true); }
  maj(dt) {
    this.t += dt; const F = this.F, t = this.t; if (this.phase === 'freine') { const r = .16 + .84 * (1 - Math.pow(Math.min(1, t / FREIN), 1.7)), c = F.sons.ctx; if (c) for (const h of this.L) if (h.src) { h.rythme = r; h.src.playbackRate.setTargetAtTime(r, c.currentTime, .025); } if (t >= FREIN) this.seTait(this.apres); }
    else if (this.phase === 'bras') { if (t >= this.T) { this.phase = 'joue'; this.t = 0; this.T = this.puis ?? tire(F.V.musique.joue); this.puis = null; this.loin = 1; if (this.L[0]) { this.L[0].v = 1.4; } this.volT = 0; this.tournes(); F.surMusique(true); } }
    else if (this.auto && t > this.T && !F.histoire.pris && !F.histoire.fini) { if (this.phase === 'joue') this.coupe(); else if (this.phase === 'silence') this.bras(); }
    // l'écho lointain : plus fort dans les couloirs que près de la platine
    if ((this.volT -= dt) <= 0 && this.L[1]) { this.volT = .4; const q = F.B.platines.find(q => q.id === this.source); this.L[1].vol(this.loin * (F.zone === q?.piece ? .25 : F.zone === 'alice' ? .45 : .75), .5); } }
}
