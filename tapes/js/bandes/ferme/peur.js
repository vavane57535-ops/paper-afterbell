// La peur : ce que la présence de Simon fait à l'image, aux lampes et au son. Ce fichier ne change aucune règle du jeu.
import { reglages as R } from '../../noyau/reglages.js';
const lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;

export class Peur {
  constructor(F) { this.F = F; this.remet(); }
  remet() { this.k = this.vu = this.proche = this.choc = this.grille = 0; this.n = 0; this.tp = -99; this.tension = 1; this.zoom = 1; this.nappe = this.coeur = null; const J = this.F.joueur; if (J) J.focale = 1; }
  // un choc bref ; réglé par « Intensité des sursauts », jamais deux de suite
  pique(v = 1, repos = 9) { const F = this.F; if (F.t - this.tp < repos) return false; this.tp = F.t; F.son('piqure', { v: v * (.2 + .8 * R.sursauts), bus: 'effets' }); this.choc = Math.max(this.choc, v * R.sursauts); if (R.secousses) F.joueur.secoue = Math.max(F.joueur.secoue || 0, .7 * v * R.sursauts); return true; }
  voit() { return this.vu > 0; }
  maj(dt) {
    const F = this.F, S = F.simon, H = F.histoire, e = F.e, I = F.rendu.i, J = F.joueur, la = S.actif && S.c.visible && !H.fini; let d = 99; if (H.fini) this.zoom = 1;
    if (la) { d = S.tp.distanceTo(F.cam.position); if (--this.n < 0) { this.n = 5; this.vu = F.noir < .5 && H.regarde(S.tp, 1.5) ? 1 : 0; this.memeCote = S.dedans === (F.zone !== 'dehors') || this.vu; } } else this.vu = 0;
    this.proche = la ? lim(1 - d / 8) * (this.memeCote ? 1 : .45) : 0; const chasse = la && ['hesitation', 'poursuite', 'capture'].includes(S.etat), but = la ? lim(this.proche * .5 + this.vu * (.22 + .34 * this.proche) + (chasse ? .34 : 0)) : 0; this.k += (but - this.k) * Math.min(1, dt * (but > this.k ? 2.4 : .55)); this.choc = Math.max(0, this.choc - dt * 1.5); const k = this.k, f = la && S.c.visage === 'fixe' && this.vu ? this.proche : 0;
    // l'image se referme : bords noirs, grain, moins de lumière ; la bande accroche quand il te fixe
    I.vignette = .5 + .62 * k + .25 * this.choc; I.expo = 3.2 * (1 - .20 * k); F.rendu.u.grain.value = 1 + 1.2 * k + this.choc; const g = R.clignote && !H.pris ? f * .16 + this.choc * .30 : 0; if (!H.fini && !F.fils.actif('raccord') && (g || this.grille)) { I.accroc = g > .02 ? g : 0; this.grille = g > .02; }
    // la maison baisse avant de lâcher
    const bas = (e.phase === 'visite' || e.objectif === 'coups') ? (e.faits.panne ? .82 : .60) : 1; this.tension += ((bas - .22 * k * (bas < 1 ? 1 : .4)) - this.tension) * Math.min(1, dt * .9); F.tension = this.tension * (R.clignote ? 1 - .05 * k * (1 + Math.sin(F.t * 31) * Math.sin(F.t * 7.3)) : 1);
    // une nappe très grave, et le cœur quand on se cache près de lui
    if (F.sons.ctx) { if (!this.nappe || this.nappe.mort) this.nappe = F.son('presence', { v: 0, boucle: true, bus: 'ambiance' }); this.nappe.vol(1.1 * Math.pow(k, 1.15), .6); const c = la && S.dedans && F.zone !== 'dehors' && (J.cache || J.bas || chasse) ? lim(1.15 - d / 5.5) : 0; if (c && (!this.coeur || this.coeur.mort)) this.coeur = F.son('coeur', { v: 0, boucle: true, bus: 'effets' }); this.coeur?.vol(c * .9, .5); }
    const z = J.focale ?? 1, zo = R.secousses ? this.zoom : 1 - (1 - this.zoom) * .4; J.focale = z + (zo - z) * Math.min(1, dt * (zo < z ? 1.5 : 6));
  }
}
