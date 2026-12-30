// La peur : ce que la présence de Simon fait à l'image, aux lampes et au son, et les quelques scènes que le monde ajoute. Ce fichier ne change aucune règle du jeu.
import * as THREE from 'three';
import { reglages as R } from '../../noyau/reglages.js';
import { TERRAIN, OUV } from './plan.js';
import { devant } from './simon.js';
const V = THREE.Vector3, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export class Peur {
  constructor(F) { this.F = F; this.remet(); }
  remet() { this.k = this.vu = this.proche = this.choc = this.grille = 0; this.n = 0; this.tp = -99; this.pic = this.orT = -99; this.dernier = 0; this.tension = 1; this.zoom = 1; this.nappe = this.coeur = null; this.sat = 1; this.su = -99; this.silence = 0; this.eclairT = 45; this.flash = 0; this.sombre = this.sombreD = this.F.e?.phase === 'visite' ? .5 : 1; const J = this.F.joueur; if (J) J.focale = 1; }
  // un signe réel, vraiment audible : sert à ne jamais laisser trente secondes de vide
  signe(k) { if (k > .09) this.dernier = this.F.t; if (k > .3) this.su = this.F.t; }
  // un sommet : ensuite, on souffle
  sommet() { this.pic = this.F.t; } relache() { return this.F.t - this.pic < this.F.V.relache; }
  pique(v = 1, repos = 20) { const F = this.F; if (F.t - this.tp < repos) return false; this.tp = F.t; F.son('piqure', { v: v * (.2 + .8 * R.sursauts), bus: 'effets' }); this.choc = Math.max(this.choc, v * R.sursauts); if (R.secousses) F.joueur.secoue = Math.max(F.joueur.secoue || 0, .7 * v * R.sursauts); return true; }
  // tout se tait d'un coup, et revient lentement
  tais(d) { this.silence = Math.max(this.silence, d); }
  maj(dt) {
    const F = this.F, S = F.simon, H = F.histoire, e = F.e, I = F.i, J = F.joueur, la = S.actif && !H.fini; let d = 99; if (H.fini) this.zoom = 1; this.silence = Math.max(0, this.silence - dt);
    if (la) { d = S.tp.distanceTo(F.cam.position); if (--this.n < 0) { this.n = 5; const v = F.noir < .5 && H.regarde(S.tp, 1.3) && d < 22; if (v && !this.vu) this.vuT = F.t; this.vu = v ? 1 : 0; if (v) this.su = F.t; } } else this.vu = 0;
    const sait = F.t - this.su < 8, meme = Math.abs(S.c.p.y - J.p.y) < 1.6; this.proche = la && sait ? lim(1 - d / 8) * (meme ? 1 : .5) : 0; const chasse = la && ['chasse', 'saisit'].includes(S.but), but = la ? lim(this.proche * .5 + this.vu * (.16 + .34 * this.proche) + (chasse ? .34 : 0)) : 0; this.k += (but - this.k) * Math.min(1, dt * (but > this.k ? 2.4 : .55)); this.choc = Math.max(0, this.choc - dt * 1.5); const k = this.k, f = la && S.c.visage === 'fixe' && this.vu ? this.proche : 0;
    // l'image se referme, et les couleurs du Colorverse s'en vont quand il est là
    I.vignette = F.i0.vignette + .55 * k + .25 * this.choc; I.expo = F.i0.expo * (1 - .16 * k) * (1 + 1.6 * this.flash); this.sat += ((1 - .62 * k) - this.sat) * Math.min(1, dt * (k > .3 ? 1.8 : .35)); I.sature = F.i0.sature * this.sat; F.rendu.u.grain.value = 1 + 1.2 * k + this.choc; const g = R.clignote && !H.pris ? f * .16 + this.choc * .30 : 0; if (!H.fini && !F.fils.actif('raccord') && (g || this.grille)) { I.accroc = g > .02 ? g : 0; this.grille = g > .02; }
    // le courant fatigue avant de lâcher
    const bas = e.phase === 'visite' ? (e.faits.panne ? .86 : .72) : 1; this.tension += ((bas - .16 * k * (bas < 1 ? 1 : .4)) - this.tension) * Math.min(1, dt * .9); F.M.tension = this.tension * (R.clignote ? 1 - .05 * k * (1 + Math.sin(F.t * 31) * Math.sin(F.t * 7.3)) : 1);
    if (F.sons.ctx) { if (!this.nappe || this.nappe.mort) this.nappe = F.son('presence', { v: 0, boucle: true, bus: 'ambiance' }); this.nappe?.vol(this.silence ? 0 : 1.05 * Math.pow(k, 1.15), this.silence ? .05 : .6); const c = la && sait && S.dedans && F.zone !== 'dehors' && meme && (J.cache || J.bas || chasse) ? lim(1.15 - d / 5.5) : 0; if (c && (!this.coeur || this.coeur.mort)) this.coeur = F.son('coeur', { v: 0, boucle: true, bus: 'effets' }); this.coeur?.vol(this.silence ? 0 : c * .9, .5); }
    const z = J.focale ?? 1, zo = R.secousses ? this.zoom : 1 - (1 - this.zoom) * .4; J.focale = z + (zo - z) * Math.min(1, dt * (zo < z ? 1.5 : 6)); this.monde(dt); this.oreille();
  }
  // ── ce que fait le monde : la pluie, l'orage, une vitre qui renvoie la pièce
  monde(dt) {
    // la nuit s'épaissit : pleine de couleurs quand Daniel est là, presque noire une fois le courant coupé
    const F = this.F, e = F.e, l = F.eclair, seul = e.phase === 'visite' && !F.histoire.fini, vN = seul ? e.courant ? .74 : .40 : 1, vD = seul ? e.faits.panne ? .34 : e.faits.cle ? .46 : .62 : .8; this.sombre += (vN - this.sombre) * Math.min(1, dt * .5); this.sombreD += (vD - this.sombreD) * Math.min(1, dt * .25); this.flash = Math.max(0, this.flash - dt * (R.clignote ? 5 : 1.6)); l.niveau = this.flash; l.allumee = this.flash > .01; if (e.phase !== 'visite' || F.histoire.fini) return; if (e.faits.eclairs) { if ((this.eclairT -= dt) < 0 && !F.histoire.grave()) { this.eclairT = 38 + Math.random() * 34; this.eclair(.7, 1.5 + Math.random() * 2.5); } }
  }
  eclair(v = 1, d = 2) { const F = this.F; this.flash = v * (R.clignote ? 1 : .55); F.fils.lance((function* () { yield d; F.son(d < 1.8 ? 'tonnerre_pres' : 'tonnerre_loin', { v: d < 1.8 ? .85 : .8, bus: 'ambiance' }); F.legende(d < 1.8 ? 'Le tonnerre, tout près' : 'Le tonnerre, au loin', null, 2.4); })(), 'tonnerre'); }
  // trois éclairs : il est loin, il est près, il n'est plus là
  *trois() {
    const F = this.F, S = F.simon, H = F.histoire, e = F.e; if (e.faits.eclairs || S.dedans || H.fini) return; const X = F.zone === 'cuisine' ? -5.9 : F.zone === 'salon' ? 6.0 : .4, P = [new V(X * .92, TERRAIN, 16.5), new V(X, TERRAIN, 10.9)], vu = () => H.regarde(S.tp, 2.5), attend = (n, m) => { let t = 0; return dt => (t += dt) > m || H.enPlace !== n || vu(); }; if (!S.veut('cour', 'il recule pour regarder la façade', function* () { yield* this.va(P[0], F.V.presse); yield this.tourneVers(new V(0, 2, 7)); F.histoire.enPlace = 1; yield* this.reste(48, () => { this.regarde(vu() ? F.cam.position : new V(0, 3, 7), .5); return H.enPlace > 1; }); yield* this.va(P[1], F.V.presse); yield this.tourneVers(new V(0, 2, 7)); H.enPlace = 3; yield* this.reste(34, () => { this.regarde(vu() ? F.cam.position : new V(0, 3, 7), .5); return H.enPlace > 3; }); yield* this.va(new V(2.0, 0, 8.4), F.V.presse); }, 4)) return;
    let t = 0; yield dt => (t += dt) > 45 || H.enPlace === 1; if (H.enPlace !== 1) return; e.faits.eclairs = true; yield attend(1, 20); this.eclair(1, 2.5); e.pluie = Math.max(e.pluie, .7); yield .35; if (H.regarde(S.tp, 2.5)) { this.pique(.55, 5); F.note('Dans un éclair, quelqu’un, debout dans la cour.'); } H.enPlace = 2; t = 0; yield dt => (t += dt) > 24 || H.enPlace === 3; if (H.enPlace !== 3) return; yield 1.2; yield attend(3, 16); this.eclair(1.15, 1.5); yield .3; if (H.regarde(S.tp, 2.5)) this.pique(.8, 5); H.enPlace = 4; yield 8.5; this.eclair(1, 1.2); yield 1.6; F.son('pas_planches', { p: new V(1.6, 0, 8.2), v: 1.4, portee: 26 }); F.legende('Une planche craque, sous le porche', new V(1.6, 1, 8), 3.5); this.dernier = F.t; this.sommet();
  }
  // l'oreille contre une ouverture du rez-de-chaussée alors qu'il rôde tout près : il finit par le savoir. Rare, pour que l'on continue d'écouter
  oreille() {
    const F = this.F, S = F.simon, f = F.e.faits, n = F.oreille; if (!n || !S.actif || S.dedans || (f.oreille || 0) > 1 || F.t - this.orT < 80 || !f.cle || F.D.occupe || F.tel.sonne || F.histoire.grave() || (S.tache?.prio ?? 0) > 2 || S.perche) return; const t = OUV[n]; if (!t || t.y > 2.4 || t.a !== 'dehors' && t.b !== 'dehors' || F.M.portes[n]?.a > .1) return;
    const d = devant(n); if (Math.hypot(d.x - S.c.p.x, d.z - S.c.p.z) > 8) return; this.orT = F.t; S.veut('oreille', 'quelqu’un écoute, juste derrière', S.g_oreille, 3, n); }
  facade() { const F = this.F, c = F.cam, z = F.zone; const a = this.va ||= new V(); a.set(0, 0, -1).applyQuaternion(c.quaternion); return z === 'dehors' || a.z > .45 && ['cuisine', 'salon', 'hall', 'mezzanine'].includes(z); }
}
