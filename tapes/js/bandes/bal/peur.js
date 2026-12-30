// La peur : ce que la présence d'Alice et le silence font à l'image et au son. Les sursauts passent tous par ici, pour qu'ils restent rares.
import { reglages as R } from '../../noyau/reglages.js';
const lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export class Peur {
  constructor(F) { this.F = F; this.remet(); }
  remet() { for (const n of ['drone', 'coeur', 'musique', 'souffle', 'vide', 'ombres', 'foule']) { this[n]?.stop?.(.1); this[n] = null; } this.k = this.vu = this.choc = this.rouge = this.sil = this.coup = this.n = 0; this.tS = this.su = -99; this.silence = 0; this.dernier = this.F.t; const J = this.F.joueur; if (J) J.focale = 1; this.F.i.blanc = 0; this.blanc = 0; }
  signe(k) { if (k > .09) this.dernier = this.F.t; }
  // un vrai sursaut : tout s'est tu juste avant (voir tais), le choc est court, et la chose reste visible après
  sursaut(v = 1, n = 1) { const F = this.F, r = R.sursauts; if (v > .6 && F.t - this.tS < 3.5) { this.choc = Math.max(this.choc, .6 * r); return; } if (v > .6) this.tS = F.t; this.silence = 0; F.son('sursaut_' + n, { v: v * (.25 + .75 * r) }); if (v > .6) F.son('sursaute', { v: .8 }); this.choc = Math.max(this.choc, v * r); if (R.secousses) F.joueur.secoue = Math.max(F.joueur.secoue || 0, 1.5 * v * r); this.coup = 1.3 * v; this.dernier = F.t; F.note('Sursaut ' + n + '.'); }
  // l'instant où elle nous a vue : tout se tait, elle penche la tête
  vuPar() { this.tais(.6); this.choc = Math.max(this.choc, .5 * R.sursauts); this.coup = 1; this.dernier = this.F.t; }
  poursuit(oui) { const F = this.F; if (oui) { if (!this.musique || this.musique.mort) this.musique = F.son('poursuite_bal', { v: .9, boucle: true, bus: 'musique', debut: .001 }); } else if (this.musique) { this.musique.stop(1.2); this.musique = null; if (!F.histoire.pris) F.son('poursuite_fin', { v: .6, bus: 'musique' }); } }
  tais(d) { this.silence = Math.max(this.silence, d); this.F.sons.creux?.(d); }
  eclair(v = 1) { this.blanc = Math.max(this.blanc, v * (R.clignote ? 1 : .45)); }
  boucle(n, nom, v, o = {}) { if (v > .004 && (!this[n] || this[n].mort)) this[n] = this.F.son(nom, { v: 0, boucle: true, ...o }); this[n]?.vol(v, o.t || .4); }
  maj(dt) {
    const F = this.F, A = F.alice, H = F.histoire, I = F.i, J = F.joueur, M = F.musique, la = A.actif && !H.fini && H.chasseOuverte; this.silence = Math.max(0, this.silence - dt); const d = A.actif ? A.dj : 99;
    if (--this.n < 0) { this.n = 5; this.vu = A.actif && !A.scene && d < 24 && F.noir < .5 && H.regarde(A.tp, 1.3) ? 1 : 0; if (this.vu || A.actif && d < 7) this.dernier = F.t; }
    const chasse = la && A.enChasse, me = la ? A.menace : 0, proche = la ? lim(1 - d / 7) : 0, but = la ? lim(proche * .4 + this.vu * .22 * (1 + proche) + me * .45) : 0; this.k += (but - this.k) * Math.min(1, dt * (but > this.k ? 3.4 : .7)); this.choc = Math.max(0, this.choc - dt * 1.7); const k = this.k, bl = H.blesse || 0; this.rouge += ((bl ? .26 + .12 * Math.sin(F.t * 4.6) : 0) - this.rouge) * Math.min(1, dt * 3);
    // le silence se voit : l'image se resserre un peu, et ne bouge plus
    this.sil += ((M.tait && H.nuit ? 1 : M.phase === 'freine' && H.nuit ? .45 : 0) - this.sil) * Math.min(1, dt * 5);
    I.vignette = F.i0.vignette + .5 * k + .3 * this.choc + this.rouge + .30 * this.sil; F.expoP = (1 - .10 * k) * (1 - .07 * this.sil); F.rendu.u.grain.value = 1 + 1.1 * k + this.choc - .35 * this.sil; if (!H.fini && !H.pris) I.accroc = R.clignote && this.choc > .06 ? this.choc * .3 : 0;
    this.blanc = Math.max(0, this.blanc - dt * (this.blanc > .6 ? 2.2 : 1.1)); I.blanc = lim(this.blanc);
    if (F.sons.ctx) { const m = this.silence ? 0 : 1, nuit = H.nuit && !H.fini ? 1 : 0; this.boucle('drone', 'drone_bas', m * nuit * (.16 + .22 * k), { bus: 'ambiance' }); this.boucle('vide', F.zone === 'alice' ? 'chambre_alice' : 'couloir_vide', m * nuit * (M.tait ? .65 : .5), { bus: 'ambiance' }); if (this.vz !== F.zone && (this.vz === 'alice' || F.zone === 'alice')) { this.vide?.stop(.6); this.vide = null; } this.vz = F.zone;
      const c = la && !J.cache && (me > .15 || M.tait && d < 6) ? lim(.35 + me * .7) : J.cache && la && d < 6 ? .7 : bl ? .4 : 0; this.boucle('coeur', 'coeur_vite', m * c * .8); this.ess = lim((this.ess || 0) + dt * (chasse && J.vit > 2.5 ? .35 : -.12), bl ? .2 : 0, 1); this.boucle('souffle', 'halete', m * this.ess * .5); const o = F.ombres.nombre ? F.ombres.proche(J.p) : 99; this.boucle('ombres', 'ombres_valsent', m * (M.tait ? .1 : 1) * lim(1 - o / 8) * .9, { bus: 'ambiance' }); }
    // un coup de focale : le regard se jette vers ce qui vient d'arriver
    this.coup = Math.max(0, this.coup - dt * 2.6); const z = J.focale ?? 1, zo = 1 - (R.secousses ? .10 : .03) * this.coup + (chasse ? .05 : 0) - .02 * this.sil; J.focale = z + (zo - z) * Math.min(1, dt * (zo < z ? 14 : 5)); }
}
