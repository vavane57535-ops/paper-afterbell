// LES PICS D'ALICE : ceux qui percent le sol des couloirs, et le mur qui barre le gymnase. (Ceux des portes et des fenêtres sont à D : issues.js.)
// Un pic prévient toujours : le sol craque, une fissure court vers son étoile, puis il sort. L'étoile ne s'ouvre jamais sous le bas de l'image : jamais à moins de 2,8 m.
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
const V = THREE.Vector3, PI = Math.PI, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, hyp = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const graine = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const NOIR = '#0e0b11', NOIR2 = '#241c28', GYM = { x0: -5, x1: 16 };
// une aiguille cassée, à cinq pans, un peu tordue, avec une arête plus claire
export function aiguille(f, x, z, r, h, R, dx = 0, dz = 0) { const n = 5, N = 5, P = [], M = [], U = [], T = [], a0 = R() * 6; for (let i = 0; i <= N; i++) { const k = i / N, c = [x + dx * k * k + (R() - .5) * r * .35 * (i && i < N), h * k, z + dz * k * k + (R() - .5) * r * .35 * (i && i < N)], q = r * (1 - k) ** .8 * (i % 2 ? .86 : 1) + .003; for (let j = 0; j <= n; j++) { const a = a0 + j / n * 2 * PI; P.push([c[0] + Math.cos(a) * q, c[1], c[2] + Math.sin(a) * q]); M.push([Math.cos(a), .25, Math.sin(a)]); U.push([j * .1, k]); } } for (let i = 0; i < N; i++) for (let j = 0; j < n; j++) { const a = i * (n + 1) + j, b = a + n + 1; T.push([a, b, b + 1], [a, b + 1, a + 1]); } f.brut(P, M, U, T, 'pierre', R() < .3 ? NOIR2 : NOIR); }

export class Pics {
  static SONS = ['pic_fissure', 'pic_sort', 'pic_casse', 'bois_craque', 'lame_bois'];
  constructor(F) { this.F = F; this.L = []; this.dep = -99; this.droit = 0; this.dir = new V(); this.mur_ = false; this.kMur = 0; }
  monte() {
    const F = this.F, E = F.espace, R = graine(4711); for (let i = 0; i < 3; i++) this.L.push(this.fabrique(R));
    // le mur du gymnase : trois rangs serrés, d'un mur à l'autre
    const f = new Forme(); for (let x = GYM.x0 + .1; x < GYM.x1; x += .19 + R() * .1) for (const z of [-.42, 0, .4]) aiguille(f, x + (R() - .5) * .14, z + (R() - .5) * .2, .09 + R() * .09, 2.3 + R() * 2.5 - Math.abs(z) * 1.6, R, (R() - .5) * .9, (R() - .5) * .9); const m = this.murM = f.mesh(papier({ garde: .35 })); m.position.z = -44; m.visible = false; m.userData.sansOmbre = 1; F.scene.add(m); this.boiteMur = E.boite({ c: [(GYM.x0 + GYM.x1) / 2, 2, -44], h: [(GYM.x1 - GYM.x0) / 2, 2, .5], corps: true, vue: false, leger: true, mobile: true, son: 'pic', actif: false }); E.passages.push({ nom: 'pics_gym', r: [GYM.x0, -44.4, GYM.x1, -43.6], y: 0, ouvert: () => !this.mur_ }); E.refait({ x: 5.5, z: -44 }, 11);
  }
  fabrique(R) {
    const F = this.F, g = new THREE.Group(), o = { etat: 0, t: 0, g, p: new V(), avert: 1 }; { const f = new Forme(); aiguille(f, 0, 0, .19, 2.2, R, .05, .1); for (let i = 0; i < 6; i++) { const a = i / 6 * 6.28 + R(); aiguille(f, Math.cos(a) * .2, Math.sin(a) * .2, .07, .5 + R() * .8, R, Math.cos(a) * .22, Math.sin(a) * .22); } o.pic = f.mesh(papier({ garde: .35 })); g.add(o.pic); }
    { const f = new Forme(), P = [[0, .009, 0]], T = []; for (let i = 0; i < 22; i++) { const a = i / 22 * 6.283, r = i % 2 ? .20 + R() * .12 : .42 + R() * .15; P.push([Math.cos(a) * r, .009, Math.sin(a) * r]); T.push([0, 1 + (i + 1) % 22, 1 + i]); } f.brut(P, P.map(() => [0, 1, 0]), P.map(p => [p[0], p[2]]), T, 'uni', '#030204'); for (let i = 0; i < 9; i++) { const a = R() * 6.28, r = .3 + R() * .3; f.boite([Math.cos(a) * r, .03, Math.sin(a) * r], [.1 + R() * .16, .02, .06 + R() * .1], 'parquet', '#8f8576', { r: [R() * 40, R() * 360, R() * 40], b: .003 }); } o.etoile = f.mesh(papier()); o.etoile.userData.sansOmbre = 1; g.add(o.etoile); }
    { const f = new Forme(); let x = 0; const q = []; for (let i = 0; i <= 24; i++) q.push([x += (R() - .5) * .16, .010, i / 24, .012 + .05 * i / 24 * (.6 + R() * .6)]); for (let i = 0; i < 24; i++) { const a = q[i], b = q[i + 1]; f.quad([a[0] - a[3], .010, a[2]], [b[0] - b[3], .010, b[2]], [b[0] + b[3], .010, b[2]], [a[0] + a[3], .010, a[2]], 'uni', '#040305'); } o.fente = f.mesh(papier()); o.fente.userData.sansOmbre = 1; F.scene.add(o.fente); o.x1 = x; }
    { const f = new Forme(); for (let i = 0; i < 16; i++) { const a = R() * 6.28, r = R() * .4, h = R() * 1.2; f.boule([Math.cos(a) * r, h, Math.sin(a) * r], .03 + R() * .08, 'platre', '#b9b2a8', { n: 6 }); } o.pouss = f.mesh(papier()); o.pouss.userData.sansOmbre = 1; g.add(o.pouss); } g.visible = o.fente.visible = false; F.scene.add(g);
    o.b = F.espace.boite({ c: [0, 1, 0], h: [.24, 1.1, .24], corps: true, vue: false, mobile: true, leger: true, son: 'pic', actif: false }); return o;
  }
  regle() { }
  applique() { for (const o of this.L) this.cache(o); this.dep = -99; this.droit = 0; this.mur_ = false; this.kMur = 0; this.murM.visible = false; this.boiteMur.actif = false; this.ombreMur = false; }
  prend() { } libere() { }
  cache(o) { o.etat = 0; o.g.visible = o.fente.visible = false; o.b.actif = false; }
  get K() { return this.F.cadences.pics; }
  // le mur du gymnase, debout tout de suite : l'obstacle existe avant l'image suivante
  mur(z = -44, oui = true) { this.mur_ = !!oui; this.murM.position.z = z; this.boiteMur.c[2] = z; this.boiteMur.actif = !!oui; if (oui) { this.murM.visible = true; this.kMur = this.F.enPlace ? 1 : .25; this.F.son('pic_sort', new V(this.F.joueur.p.x, 1, z), { v: 1, portee: 50 }); this.F.secousse(new V(this.F.joueur.p.x, 0, z), 1); } this.F.journal('mur de pics', { oui: !!oui }); }

  // une place où l'on peut passer à côté, hors des portes, loin d'un blessé
  bonne(p) {
    const F = this.F, E = F.espace, K = this.K, n = E.case(p.x, p.z, 0, 0, 1); if (n < 0) return false; if (hyp(p, F.alice.p) < 1.2) return false; for (const d of F.D.portes.values()) { const m = d.milieu(this.w ||= new V()); if (Math.hypot(m.x - p.x, m.z - p.z) < K.porte + d.l / 2 + .2) return false; } for (const a of F.allies.liste) if (!['porte', 'perdu', 'sorti'].includes(a.etat) && hyp(a.p, p) < K.allie + .5) return false; for (const o of this.L) if (o.etat && hyp(o.p, p) < 1.6) return false;
    const d = this.dir, y = E.hauteur(p.x, p.z, .2), o = (this.o1 ||= new V()).set(p.x, y + .8, p.z); let ok = false; for (const s of [1, -1]) { const r = E.rayon(o, (this.o2 ||= new V()).set(d.z * s, 0, -d.x * s), 4, 'corps'); if ((r ? r.d : 4) > .3 + K.passage) ok = true; } return ok && E.voit(this.F.cam.position, (this.o3 ||= new V()).set(p.x, y + .5, p.z));
  }
  // un pic en p, dans « avertit » secondes
  sol(p, avertit = this.K.avert) {
    const F = this.F, o = this.L.find(o => !o.etat); if (!o) return false; const J = F.joueur.p, y = F.espace.hauteur(p.x, p.z, (p.y || 0) + .2); o.etat = 1; o.t = 0; o.avert = avertit; o.p.set(p.x, y, p.z); o.touche = false; o.porte = F.porter.qui; o.g.position.copy(o.p); o.g.visible = true; o.pic.visible = false; o.etoile.scale.setScalar(.01); o.pouss.scale.setScalar(.01); o.pouss.visible = true; const d = hyp(J, o.p); o.dO = d;
    const L = 5, x = J.x - p.x, z = J.z - p.z, l = Math.hypot(x, z) || 1, q = this.w4 ||= new V(); q.set(p.x - x / l * 2.2, y, p.z - z / l * 2.2); o.fente.position.copy(q); o.fente.rotation.y = Math.atan2(p.x - q.x, p.z - q.z); o.fente.scale.set(1, 1, .01); o.fL = 2.2; o.fente.visible = true; F.son('pic_fissure', o.p, { v: 1, portee: 24, clef: true }); F.gestes.montre('pic'); F.journal('pic annoncé', { d: +d.toFixed(2), avert: avertit }); return true;
  }
  maj(dt) {
    const F = this.F, K = this.K, J = F.joueur; for (const o of this.L) if (o.etat) this.anime(o, dt); if (this.murM.visible) { this.kMur = lim(this.kMur + dt * (this.mur_ ? 6 : -2)); this.murM.scale.y = this.kMur; if (!this.mur_ && this.kMur <= 0) this.murM.visible = false; }
    if (F.mourant || F.fini || F.enPlace) return; const v = Math.hypot(J.v.x, J.v.z), court = J.allure === 'course' && J.vit > 3 && !J.cache; if (v > .8) { const c = (J.v.x * this.dir.x + J.v.z * this.dir.z) / v; if (c < .95) this.droit = 0; this.dir.set(J.v.x / v, 0, J.v.z / v); if (court) this.droit += dt; else if (!F.porter.qui) this.droit = 0; } else this.droit = 0;
    const M = F.manches, A = F.alice; if (M.phase !== 'cherche' || M.n < K.manche || A.estVraie || F.t - this.dep < K.repos || F.tenu || J.cache) return; const chasse = A.enChasse && A.palier >= 1 && v > 1, long = this.droit > K.droit; if (!chasse && !long) return; this.essai = (this.essai || 0) - dt; if (this.essai > 0) return; this.essai = .2;
    const porte = F.porter.qui, av = porte ? K.avertPorte : K.avert, D = Math.max(K.min + .25, J.vit * av); if (this.poseA(D, av)) { this.dep = F.t; if (!porte && A.palier >= 1 && Math.random() < .5) { const i = this.L.filter(o => o.etat).length; if (i < K.max) this.poseA(D + 2.2, av + .25); } }
  }
  poseA(D, av) { const J = this.F.joueur.p, p = (this.w5 ||= new V()).set(J.x + this.dir.x * D, 0, J.z + this.dir.z * D); return this.bonne(p) && this.sol(p, av); }
  anime(o, dt) {
    const F = this.F, K = this.K, J = F.joueur; o.t += dt; if (o.etat === 1) { const k = lim(o.t / Math.min(.5, o.avert * .6)); o.fente.scale.z = o.fL * k; const e = lim((o.t - o.avert * .35) / (o.avert * .5)); o.etoile.scale.setScalar(.05 + .95 * e); o.pouss.scale.set(1, .1 + e, 1); o.pouss.position.y = -.2; o.pouss.material.u.uAlpha.value = .75 * e; o.g.position.x = o.p.x + (Math.random() - .5) * .02 * e; if (o.t < o.avert) return; o.etat = 2; o.t = 0; o.g.position.copy(o.p); o.pic.visible = true; o.pic.scale.setScalar(1); F.son('pic_sort', o.p, { v: 1, portee: 30, clef: true }); F.secousse(o.p, .7); this.perce(o); o.b.c[0] = o.p.x; o.b.c[1] = o.p.y + 1.1; o.b.c[2] = o.p.z; o.b.actif = !o.touche; }
    if (o.etat === 2) { o.pic.scale.y = lim(o.t / .07, .05, 1) * (1 + .06 * Math.exp(-o.t * 9) * Math.sin(o.t * 60)); o.pouss.material.u.uAlpha.value = Math.max(0, .75 - o.t); o.pouss.position.y = o.t * .3; if (o.t > .8) o.pouss.visible = false; if (!o.b.actif && hyp(J.p, o.p) > .6) o.b.actif = true; if (o.t > K.vit) { o.etat = 3; o.t = 0; o.b.actif = false; F.son('pic_casse', o.p, { v: .6, portee: 16 }); } }
    if (o.etat === 3) { const k = lim(o.t / .9); o.pic.scale.set(1 - k * .3, 1 - k, 1 - k * .3); if (k >= 1) this.cache(o); }
  }
  // il sort : touché, ou non
  perce(o) {
    const F = this.F, J = F.joueur, d = hyp(J.p, o.p); if (J.cache || F.mourant || d > this.K.r + .12 || Math.abs(J.p.y - o.p.y) > 1) return; o.touche = true; const s = d > .05 ? { x: J.p.x - o.p.x, z: J.p.z - o.p.z } : { x: this.dir.z, z: -this.dir.x }; F.journal('touché par un pic', { d: +d.toFixed(2) }); F.son('chair_courte', J.p, { v: 1 }); const porte = !!F.porter.qui; if (F.blesse('pic', s, 1)) { if (porte) F.porter.lache('pic'); return; } if (porte) { F.porter.lache('pic'); F.repousse(s, 1); return; } if (F.grace('pic', s)) return; o.g.visible = o.fente.visible = false; F.tue('M3', { cause: 'pic' });
  }
}
