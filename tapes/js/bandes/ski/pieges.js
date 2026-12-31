// La forêt d'∆iden est piégée : fils tendus (boîtes de conserve, ou tronc qui balance), collets, fosses, mâchoires.
// Tout se voit si l'on regarde où l'on met les pieds. Tout marche aussi contre Werewolf.
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
const V = THREE.Vector3, PI = Math.PI;
export const CAMP = { x: 26, z: -47 }, CAGE = { x: 29.6, z: -49.6, r: -35 }; // le campement, au fond du bois
export const FILS = [
  [1.6, -24.9, 5.2, -22.4, 'boites'], [-2.4, -31.0, 1.4, -34.0, 'tronc'], [-3.4, -46.9, .4, -44.1, 'boites'], [-9.5, -40.5, -6.5, -43.5, 'tronc'], [10.2, -30.5, 13.2, -32.5, 'tronc'],
  [18.2, -55.2, 22.2, -57.4, 'boites'], [28.6, -57.4, 32.6, -56.0, 'tronc'], [15.2, -49.6, 16.6, -45.4, 'tronc'], [23.6, -60.2, 27.4, -60.4, 'tronc'], [33.8, -51.0, 36.8, -47.6, 'boites'], [20.4, -38.4, 24.4, -37.2, 'boites'], [29.4, -39.6, 33.4, -40.8, 'tronc'],
];
export const COLLETS = [[4.0, -57.2], [-8.4, -33.6], [12.4, -21.5], [22.6, -53.6], [32.8, -53.4], [18.4, -42.2], [27.4, -56.8]];
export const FOSSES = [[7.6, -30.4], [-4.6, -53.4], [16.2, -52.8], [25.4, -63.0], [34.2, -43.6], [21.4, -34.8]];
export const MACHOIRES = [[2.4, -28.6], [-5.0, -42.2], [1.0, -55.4], [23.4, -58.4], [30.4, -54.2], [19.2, -47.6], [31.4, -60.4], [21.8, -64.6], [35.4, -55.4], [24.2, -40.6], [30.6, -43.0], [17.2, -57.6]];
export const PRIS = [...FILS.flatMap(([a, b, c, d]) => [[a, b, .5], [c, d, .5], [(a + c) / 2, (b + d) / 2, 1.5]]), ...COLLETS.map(([x, z]) => [x, z, 1.3]), ...FOSSES.map(([x, z]) => [x, z, 1.7]), ...MACHOIRES.map(([x, z]) => [x, z, 1])];

export class Pieges {
  constructor(F) {
    this.F = F; const M = papier(), S = F.scene, fixe = new Forme(); this.fils = FILS.map(([ax, az, bx, bz, type]) => {
      const f = new Forme(), dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz); for (const [x, z] of [[ax, az], [bx, bz]]) { fixe.cyl([x, -.1, z], [x, .62, z], .055, .035, 'bois', '#5a4a3e', { n: 6 }); fixe.cyl([x, .30, z], [x, .36, z], .06, .06, 'tissu', '#8d7d62', { n: 6 }); }
      f.cyl([ax, .33, az], [bx, .31, bz], .009, .009, 'uni', '#c9c2ae', { n: 4, bouts: false }); if (type === 'boites') for (let i = 0; i < 4; i++) { const k = .2 + i * .2; f.cyl([ax + dx * k, .30, az + dz * k], [ax + dx * k, .18, az + dz * k], .035, .035, 'metal', i % 2 ? '#a8a294' : '#8c3a2e', { n: 8 }); }
      const m = f.mesh(M); m.userData.sansOmbre = 1; S.add(m); const o = { type, ax, az, bx, bz, dx: dx / l, dz: dz / l, l, m, pris: false, c: 0, p: new V((ax + bx) / 2, 0, (az + bz) / 2) };
      if (type === 'tronc') { const g = new THREE.Group(), t = new Forme(); t.cyl([0, -4.0, -1.5], [0, -4.0, 1.5], .30, .27, 'ecorce', '#4f4038', { n: 9 }); for (let i = 0; i < 9; i++) { const a = i * 2.4; t.cyl([Math.cos(a) * .24, -4.0 + Math.sin(a) * .24, -1.3 + i * .32], [Math.cos(a) * .62, -4.0 + Math.sin(a) * .62, -1.3 + i * .32], .05, .004, 'bois', '#8a7763', { n: 5 }); } for (const z of [-1.1, 1.1]) t.cyl([0, 0, z], [0, -3.8, z], .018, .018, 'tissu', '#8d7d62', { n: 4, bouts: false }); g.add(t.mesh(M)); g.position.set(o.p.x, 5.1, o.p.z); g.rotation.y = Math.atan2(o.dx, o.dz); S.add(g); o.g = g; } return o; });
    this.collets = COLLETS.map(([x, z]) => { const f = new Forme(), P = []; for (let i = 0; i <= 16; i++) { const a = i / 16 * 2 * PI; P.push([x + Math.cos(a) * .42, .035, z + Math.sin(a) * .42]); } f.tube(P, .016, 'tissu', '#9a8a6a', { n: 5 }); f.cyl([x + .42, .04, z], [x + .9, 5.2, z - .5], .012, .012, 'tissu', '#9a8a6a', { n: 4, bouts: false }); const m = f.mesh(M); m.userData.sansOmbre = 1; S.add(m); return { p: new V(x, 0, z), m, pris: false, type: 'collet' }; });
    this.fosses = FOSSES.map(([x, z]) => { const f = new Forme(); f.boite([x, .012, z], [1.7, .02, 1.7], 'uni', '#10141f', { r: [0, x * 37, 0], b: 0 }); const m = f.mesh(M), b = new Forme(); for (let i = 0; i < 11; i++) { const k = -.8 + i * .16, a = i % 2; b.cyl(a ? [x + k, .05, z - .95] : [x - .95, .06, z + k], a ? [x + k + .1, .06, z + .95] : [x + .95, .05, z + k - .1], .024, .014, 'ecorce', '#5f5044', { n: 5 }); } b.boule([x + .3, .06, z - .2], [.4, .05, .3], 'neige', '#cfdaf0', { n: 8 }); b.boule([x - .4, .06, z + .35], [.3, .05, .35], 'neige', '#cfdaf0', { n: 8 }); const c = b.mesh(M); for (const q of [m, c]) { q.userData.sansOmbre = 1; S.add(q); } return { p: new V(x, 0, z), m, c, pris: false, type: 'fosse' }; });
    const m = fixe.mesh(M); m.userData.sansOmbre = 1; S.add(m); this.remet();
  }
  // un piège qui a déjà servi reste défait quand on recommence la même étape
  remet(garde) { if (garde) { for (const o of this.fils) { o.t = -1; if (!o.pris) o.c = 0; } return; } for (const o of this.fils) { o.pris = false; o.t = -1; o.m.visible = true; o.c = 0; if (o.g) { o.g.rotation.z = 1.42; o.g.visible = true; } } for (const o of this.collets) { o.pris = false; o.m.visible = true; } for (const o of this.fosses) { o.pris = false; o.c.visible = true; } }
  // de quel côté du fil se trouve ce corps, s'il est entre les deux piquets
  cote(o, p) { const x = p.x - o.ax, z = p.z - o.az, u = x * o.dx + z * o.dz; return u < -.15 || u > o.l + .15 ? 0 : Math.sign(x * o.dz - z * o.dx) || 1; }
  proche(p, r) { let m = null, d = r * r; for (const L of [this.fils, this.collets, this.fosses]) for (const o of L) { if (o.pris) continue; const q = (o.p.x - p.x) ** 2 + (o.p.z - p.z) ** 2; if (q < d) { d = q; m = o; } } return m; }
  declenche(o, qui) {
    const F = this.F; o.pris = true; o.m.visible = false; if (o.type === 'boites') { F.son('clefs', { p: o.p, v: 1.6, r: .72, portee: 50 }); F.son('chute_objet', { p: o.p, v: 1.1, portee: 50 }); F.bruit(o.p, 1, qui); }
    else { o.t = 0; o.qui = qui; F.son('metal_lache', { p: o.p, v: 1.1 }); F.son('bois_craque', { p: o.p, v: 1.5, r: .7, portee: 40 }); F.bruit(o.p, .7, qui); }
  }
  maj(dt) {
    const F = this.F, J = F.joueur, L = F.loup, libre = !F.mort && !F.sauf && !J.cache && !J.pris && !F.elastique;
    for (const o of this.fils) {
      if (!o.pris) { const c = this.cote(o, J.p); if (c && o.c && c !== o.c && libre) { if (J.bas && J.vit < 1.6) { if (F.uni.fois('enjambe')) F.indice('fils'); } else { this.declenche(o, 'joueur'); F.indice('fils'); } } if (c) o.c = c; else o.c = 0; if (o.pris) continue; if (L.visible && L.mode !== 'scene') { const k = this.cote(o, L.p); if (k && o.cl && k !== o.cl && L.vit > .5) this.declenche(o, 'loup'); o.cl = k; } continue; }
      if (!o.g || o.t < 0) continue; o.t += dt; const t = o.t - .32; if (t < 0) continue; o.g.rotation.z = 1.42 * Math.cos(t * 2.15) * Math.exp(-t * .16); if (!o.ouf && t > .35) { o.ouf = true; F.son('hache_siffle', { p: o.p, v: 1.2, r: .5 }); }
      if (t < 2.6 && Math.abs(o.g.rotation.z) < .30) { const bat = (p, h) => { const x = p.x - o.p.x, z = p.z - o.p.z, u = x * o.dx + z * o.dz, v = x * o.dz - z * o.dx; return Math.abs(u) < 1.7 && Math.abs(v) < 1.1 && h > .82; }; if (libre && !o.touche && bat(J.p, J.oeil + .1)) { o.touche = true; F.blesse(o.p, 'tronc'); } if (L.visible && !o.touL && bat(L.p, 2)) { o.touL = true; L.sonne(3.2); F.son('hurle', { p: L.p, v: .9, portee: 60 }); F.son('hache_touche', { p: L.p, v: 1.2 }); } } else if (t > 9) { o.t = -1; o.ouf = o.touche = o.touL = false; }
    }
    if (libre) { for (const o of this.collets) if (!o.pris && (o.p.x - J.p.x) ** 2 + (o.p.z - J.p.z) ** 2 < .15) { o.pris = true; o.m.visible = false; F.pendue(o); return; } for (const o of this.fosses) if (!o.pris && Math.abs(o.p.x - J.p.x) < .72 && Math.abs(o.p.z - J.p.z) < .72) { o.pris = true; o.c.visible = false; F.son('branche', { p: o.p, v: 1.4 }); F.son('bois_craque', { p: o.p, v: 1.3 }); if (F.sang > .02) F.meurt('fosse'); else F.trou(o); return; } }
    if (L.visible && L.mode === 'chasse') for (const o of this.fosses) if (!o.pris && (o.p.x - L.p.x) ** 2 + (o.p.z - L.p.z) ** 2 < .8) { o.pris = true; o.c.visible = false; F.son('bois_craque', { p: o.p, v: 1.5, portee: 50 }); L.sonne(4); F.son('gronde', { p: L.p, v: 1.4, portee: 50 }); }
  }
}
