// LA PEUR : ce que la présence d'Alice, le silence et la blessure font à l'image et au son. Jamais de musique de poursuite : on n'entend qu'elle, et soi.
// F.peur.sursaut(v, n)  un vrai sursaut (0 à 1, son 1 à 4)      F.peur.tais(s)  tout se tait      F.peur.eclair(v)  blanc
// F.peur.coup(v)        le regard encaisse : un coup de focale    F.peur.choc    0 à 1, s'éteint seul
import { reglages as R } from '../../noyau/reglages.js';
const lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export class Peur {
  static SONS = ['drone_bas', 'coeur_vite', 'halete', 'couloir_vide', 'chambre_alice', 'sursaut_1', 'sursaut_2', 'sursaut_3', 'sursaut_4', 'sursaute'];
  constructor(F) { this.F = F; this.L = {}; this.zero(); }
  zero() { for (const n in this.L) this.L[n]?.stop?.(.1); this.L = {}; this.k = this.vu = this.choc = this.rouge = this.sil = this.poussee = this.n = this.ess = this.silence = this.blanc = 0; this.tS = -99; }
  monte() { const F = this.F; F.ecoute('repere', () => { this.tais(.45); this.choc = Math.max(this.choc, .5 * R.sursauts); this.coup(1); F.son('sursaute', { v: .7 }); }); F.ecoute('blesse', () => this.coup(.9)); F.ecoute('claque', () => this.coup(.3)); }
  regle() { } prend() { }
  libere() { this.zero(); }
  applique() { this.zero(); const F = this.F; F.joueur.focale = 1; F.i.blanc = 0; F.i.accroc = 0; F.i.vignette = F.i0.vignette; F.expoP = 1; }
  sursaut(v = 1, n = 1) { const F = this.F, r = R.sursauts; if (v > .6 && F.t - this.tS < 3.5) { this.choc = Math.max(this.choc, .6 * r); return; } if (v > .6) this.tS = F.t; this.silence = 0; F.son('sursaut_' + n, { v: v * (.25 + .75 * r) }); if (v > .6) F.son('sursaute', { v: .8 }); this.choc = Math.max(this.choc, v * r); if (R.secousses) F.joueur.secoue = Math.max(F.joueur.secoue || 0, 1.5 * v * r); this.coup(1.3 * v); F.journal('sursaut joué', { n, v }); }
  tais(d) { this.silence = Math.max(this.silence, d); this.F.sons.creux?.(d); }
  eclair(v = 1) { this.blanc = Math.max(this.blanc, v * (R.clignote ? 1 : .45)); }
  coup(v = 1) { this.poussee = Math.max(this.poussee, v); }
  boucle(n, nom, v, o = {}) { const L = this.L; if (v > .004 && (!L[n] || L[n].mort)) L[n] = this.F.son(nom, { v: 0, boucle: true, ...o }); L[n]?.vol?.(v, o.t || .4); }
  maj(dt) {
    const F = this.F, A = F.alice, I = F.i, J = F.joueur, fin = F.fini || F.mourant, nuit = F.nuit > .5 && !fin ? 1 : 0, bl = F.e.vie.blesse > 0, d = A.p && nuit ? Math.hypot(A.p.x - J.p.x, A.p.z - J.p.z) : 99; this.silence = Math.max(0, this.silence - dt);
    if (--this.n < 0) { this.n = 6; const c = F.cam, q = A.p; this.vu = 0; if (q && d < 24 && F.noir < .5 && !F.vue) { const e = c.matrixWorldInverse.elements, y = (q.y || 0) + 1.6, z = e[2] * q.x + e[6] * y + e[10] * q.z + e[14]; if (z < -.3) { const x = e[0] * q.x + e[4] * y + e[8] * q.z + e[12]; if (Math.abs(x / z) < 1.25) this.vu = F.espace.voit(c.position, { x: q.x, y, z: q.z }) ? 1 : 0; } } }
    const ch = nuit && A.enChasse ? 1 : 0, proche = lim(1 - d / 8), but = nuit ? lim(proche * .45 + this.vu * .25 * (1 + proche) + ch * .30) : 0; this.k += (but - this.k) * Math.min(1, dt * (but > this.k ? 3.4 : .7)); this.choc = Math.max(0, this.choc - dt * 1.7); const k = this.k, C = F.cachettes, ret = C.retient ? 1 : 0, po = C.po ? 1 : 0, F4 = F.t * (ch ? 6.4 : 4.6);
    this.rouge += ((bl ? .26 + .12 * Math.sin(F4) : 0) - this.rouge) * Math.min(1, dt * 3); this.sil += ((ret ? .5 + .5 * (1 - C.souffle) : po ? .6 : 0) - this.sil) * Math.min(1, dt * 5);
    I.vignette = F.i0.vignette + .5 * k + .3 * this.choc + this.rouge + .34 * this.sil; F.expoP = (1 - .10 * k) * (1 - .10 * this.sil) * (1 - (bl ? .05 : 0)); F.rendu.u.grain.value = 1 + 1.1 * k + this.choc; if (!fin) I.accroc = R.clignote && this.choc > .06 ? this.choc * .3 : 0; this.blanc = Math.max(0, this.blanc - dt * (this.blanc > .6 ? 2.2 : 1.1)); I.blanc = lim(this.blanc);
    if (F.sons.ctx) { const m = this.silence ? 0 : 1; this.boucle('drone', 'drone_bas', m * nuit * (.16 + .22 * k), { bus: 'ambiance' }); if (this.vz !== F.zone) { if (this.vz === 'alice' || F.zone === 'alice') { this.L.vide?.stop?.(.6); this.L.vide = null; } this.vz = F.zone; } this.boucle('vide', F.zone === 'alice' ? 'chambre_alice' : 'couloir_vide', m * nuit * .5, { bus: 'ambiance' });
      const c = !nuit ? 0 : po ? .95 : ret ? .5 + .45 * (1 - C.souffle) : J.cache && d < 7 ? .75 : ch ? .85 : bl ? .4 : lim(k - .25); this.boucle('coeur', 'coeur_vite', m * c * .8); const co = J.vit > 2.5 && !J.cache; this.ess = lim(this.ess + dt * (co ? (ch ? .35 : .12) : -.12), bl && nuit ? .22 : 0, 1); this.boucle('souffle', 'halete', ret || fin ? 0 : m * this.ess * (J.cache ? .3 : .5), { t: ret ? .06 : .4 }); }
    // le regard se jette vers ce qui vient d'arriver ; il se resserre quand on vise ou que l'on se retient
    this.poussee = Math.max(0, this.poussee - dt * 2.6); if (F.mourant) return; const z = J.focale ?? 1, zo = (1 - (R.secousses ? .10 : .03) * this.poussee + (ch && !J.cache ? .05 : 0) - .05 * this.sil) * (1 - .20 * (F.objets.viseK || 0)); J.focale = z + (zo - z) * Math.min(1, dt * (zo < z ? 14 : 6));
  }
}
