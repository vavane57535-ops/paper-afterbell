// CE QUI SE CASSE : portes, chaises, casiers. Une porte cassée laisse un trou pour toute la partie ; le chemin et la vue passent au travers.
// Tout est façonné et ajouté à la scène au chargement, caché. Casser ne fait que montrer, cacher et désactiver : aucun programme ni maillage à préparer en jeu.
//   F.D.casse(id, d)  F.D.chaise(id) → { p, prise, cassee, casse(d) } | null  F.D.casier(cachette, i)  F.D.eclats(p, d, o)
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { Tas, matObjet, posesDe } from '../ecole/paquet.js';
import { MODELES } from '../ecole/portes.js';
import { hasard, melange } from '../ecole/outil.js';
const V = THREE.Vector3, PI = Math.PI, DEG = PI / 180;
const AVEC_CHAISE = ['infirmerie', 'direction', 'info', 'classe', 'maths', 'musique', 'reserve', 'cuisine'];

// un morceau plat au bord brisé : L contour [x, y] (étoilé autour de son centre), e épaisseur ; la tranche montre la matière à vif
export function eclat(f, L, e, mat, col, vif = '#d9b98a', mv = mat) {
  const n = L.length, c = L.reduce((s, p) => [s[0] + p[0] / n, s[1] + p[1] / n], [0, 0]), Q = [c, ...L]; let A = 0; for (let i = 0; i < n; i++) { const a = L[i], b = L[(i + 1) % n]; A += a[0] * b[1] - b[0] * a[1]; }
  const T = L.map((_, i) => A > 0 ? [0, 1 + i, 1 + (i + 1) % n] : [0, 1 + (i + 1) % n, 1 + i]); for (const s of [1, -1]) f.brut(Q.map(p => [p[0], p[1], s * e / 2]), Q.map(() => [0, 0, s]), Q, s > 0 ? T : T.map(t => [t[0], t[2], t[1]]), mat, col);
  const P = [], N = [], U = [], F = []; let l = 0; for (let i = 0; i < n; i++) { const a = L[i], b = L[(i + 1) % n], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1e-6, s = A > 0 ? 1 : -1, m = [(b[1] - a[1]) / d * s, -(b[0] - a[0]) / d * s, 0], k = P.length; P.push([a[0], a[1], -e / 2], [b[0], b[1], -e / 2], [b[0], b[1], e / 2], [a[0], a[1], e / 2]); N.push(m, m, m, m); U.push([l, 0], [l + d, 0], [l + d, e], [l, e]); l += d; F.push(...(A > 0 ? [[k, k + 1, k + 2], [k, k + 2, k + 3]] : [[k, k + 2, k + 1], [k, k + 3, k + 2]])); } f.brut(P, N, U, F, mv, vif);
}
// un bord qui a cédé dans le fil du bois : longues dents
const dents = (R, y0, y1, x, creux, n) => Array.from({ length: n * 2 + 1 }, (_, i) => [x + (i % 2 ? 1 : -.35) * creux * (.35 + R() * .9), y0 + (y1 - y0) * i / (n * 2)]);

// une volée d'éclats : un seul maillage, déplacé morceau par morceau pendant deux secondes, puis laissé au sol
class Volee {
  constructor(scene, R, n = 22) {
    const f = new Forme(); this.n = n; this.M = []; for (let i = 0; i < n; i++) { const a = f.n, l = i < 7 ? .16 + R() * .22 : .03 + R() * .08, h = i < 7 ? .03 + R() * .07 : .008 + R() * .02; eclat(f, [[-l, -h * .3], [-l * .3, -h], [l * .8, -h * .5], [l, h * .2], [l * .2, h], [-l * .7, h * .6]], .008 + R() * .014, 'veine', '#d8d2c8', '#f2e2c4'); this.M.push({ a, b: f.n, p: new V(), v: new V(), q: new THREE.Quaternion(), w: new V() }); }
    this.m = f.mesh(papier()); this.P0 = new Float32Array(this.m.geometry.attributes.position.array); this.N0 = new Float32Array(this.m.geometry.attributes.normal.array); this.m.frustumCulled = false; this.m.userData.sansOmbre = 1; this.m.visible = false; scene.add(this.m); this.t = 9;
  }
  lance(p, d, col, R, large = .4, haut = 1.9, force = 3.4) { this.t = 0; this.m.visible = true; this.m.material.u.uTeinte.value.set(col); for (const k of this.M) { k.p.set(p.x + (R() - .5) * large * 2 * Math.abs(d.z) + (R() - .5) * .1, .15 + R() * haut, p.z + (R() - .5) * large * 2 * Math.abs(d.x) + (R() - .5) * .1); const s = force * (.35 + R()); k.v.set(d.x * s + (R() - .5) * 2.2, R() * 2.6, d.z * s + (R() - .5) * 2.2); k.q.set(R() - .5, R() - .5, R() - .5, R() + .1).normalize(); k.w.set(R() - .5, R() - .5, R() - .5).multiplyScalar(26); } this.maj(0); }
  cache() { this.t = 9; this.m.visible = false; }
  maj(dt) {
    if (this.t > 2.4) return; this.t += dt; const g = this.m.geometry, P = g.attributes.position, N = g.attributes.normal, v = Volee.v ||= new V(), dq = Volee.q ||= new THREE.Quaternion(); for (const k of this.M) { const sol = k.p.y <= .02; if (!sol) { k.v.y -= 9.8 * dt; k.p.addScaledVector(k.v, dt); const w = k.w.length() * dt; if (w > 1e-5) k.q.premultiply(dq.setFromAxisAngle(v.copy(k.w).normalize(), w)).normalize(); if (k.p.y < .016) { if (k.v.y < -1.6) { k.p.y = .021; k.v.y *= -.28; k.v.x *= .5; k.v.z *= .5; k.w.multiplyScalar(.4); } else { k.p.y = .012; k.q.setFromEuler(new THREE.Euler(-PI / 2 + (k.w.x > 0 ? .05 : -.05), 0, k.w.y)); } } }
      for (let i = k.a; i < k.b; i++) { v.fromArray(this.P0, i * 3).applyQuaternion(k.q).add(k.p); P.setXYZ(i, v.x, v.y, v.z); v.fromArray(this.N0, i * 3).applyQuaternion(k.q); N.setXYZ(i, v.x, v.y, v.z); } } P.needsUpdate = N.needsUpdate = true;
  }
}

export class Casse {
  static SONS = ['porte_eclate', 'porte_fend', 'chaise_brise', 'casier_coup', 'metal_force'];
  constructor(F) { this.F = F; this._R = hasard(90211); }
  monte() {
    const F = this.F, B = F.B, D = F.D; this._restes = {}; this._volees = [0, 1, 2].map(() => new Volee(F.scene, this._R)); this._iv = 0; this._anims = [];
    for (const [id, p] of D.portes) this._porte(id, p);
    this._chaises = {}; for (const id of AVEC_CHAISE) if (D.portes.has(id)) this._chaise(id); this._casiers(); F.scene.updateMatrixWorld(true);
  }
  // ── portes
  _porte(id, p) {
    const F = this.F, B = F.B, R = hasard(id.length * 977 + id.charCodeAt(0) * 31 + 7), t = p.ouv, G = B.groupes['o:' + id], [c0, mat] = MODELES[t.modele], col = t.col || c0, metal = mat !== 'veine', vif = metal ? '#c4c8cc' : melange(col, '#e8c795', .72), O = { L: [] };
    for (const q of [p, p.autre]) if (q) {
      // casser ne referme rien : un battant détruit ne gêne plus les chemins, mais reste « ouvert » pour la vue et le son
      Object.defineProperty(q, 'grande', { configurable: true, get() { return !this.casse && this.a > 1; } }); const f = new Forme(), h = q.h, g = new THREE.Group();
      for (const [y0, y1, x] of [[.004, h * .43, .15 + R() * .10], [h * .435, h - .004, .07 + R() * .10]]) eclat(f, [[.004, y0], ...dents(R, y0, y1, x, metal ? .05 : .11, metal ? 3 : 5), [.004, y1]], .042, mat, col, vif); for (const y of [.25, h / 2, h - .25]) { f.boite([.045, y, .026], [.085, .10, .006], 'metal', '#6c6a68', { b: .001 }); f.cyl([0, y - .05, .02], [0, y + .05, .02], .012, .012, 'metal', '#6c6a68', { n: 7 }); }
      g.add(f.mesh(matObjet())); g.position.set(q.x, 0, q.z); g.rotation.y = q.dir + q.max * q.sens; g.visible = false; G.add(g); O.L.push(g);
    }
    // les morceaux au sol : de gros pans presque à plat et des échardes, du côté où elle a été poussée (+z du groupe)
    const f = new Forme(), l = t.l / t.battants, n = t.battants; for (let k = 0; k < n; k++) { const x0 = n > 1 ? (k - .5) * l : 0; for (let i = 0; i < 3; i++) { const w = l * (.24 + R() * .16), h = [.52, .38, .27][i] * (1 + R() * .2), Y = .03 + i * .018; f.la([x0 + (R() - .5) * l * .5, Y, .42 + i * .40 + R() * .2], [-90 + (R() - .5) * 5, 0, (R() - .5) * 110], g => { eclat(g, [[-w, -h], [w * .4, -h * .92], ...dents(R, -h * .9, h, w, .10, 3), [-w * .6, h * .85], [-w, h * .2]], .04, mat, col, vif); if (!metal) g.boite([-w * .2, 0, .022], [w * .9, h * .8, .010], mat, melange(col, '#000000', .25), { b: .002, fil: 1 }); }); } }
    for (let i = 0; i < 16 * n; i++) { const L = .05 + R() * .16, a = R() * 360; f.la([(R() - .5) * t.l * 1.35, .012, -.25 + R() * 1.9], [-90, 0, a], g => eclat(g, [[-L, -.008], [L * .3, -.018], [L, 0], [L * .2, .014]], .012, mat, i % 3 ? vif : col, vif)); }
    if (MODELES[t.modele][2]) for (let i = 0; i < 26; i++) { const r = .015 + R() * .045; f.la([(R() - .5) * t.l * 1.1, .006 + (i % 4) * .0012, R() * 1.7], [-90, 0, R() * 360], g => g.brut([[-r, -r * .6, 0], [r, -r * .2, 0], [r * .1, r, 0]], Array(3).fill([0, 0, 1]), [[0, 0], [r, 0], [0, r]], [[0, 1, 2]], 'glace', '#b9ccd2')); }
    const m = f.mesh(matObjet()), c = p.milieu(); m.position.set(c.x, 0, c.z); m.visible = false; m.userData.sansOmbre = 1; G.add(m); O.sol = m; O.col = metal ? '#b9bdc2' : melange(col, '#ffffff', .25); this._restes[id] = O;
  }
  casse(id, d) {
    const F = this.F, p = F.D.portes.get(id); if (!p || p.casse) return false; const O = this._restes[id], n = p.vers, c = p.milieu(new V()), k = typeof d === 'number' ? Math.sign(d) || 1 : d ? (Math.sign(d.x * n.x + (d.z ?? d.y ?? 0) * n.z) || 1) : 1, w = { x: n.x * k, z: n.z * k }, ch = this._chaises[id];
    if (ch?.prise) ch.casse(w); for (const q of [p, p.autre]) if (q) { q.verrou = q.calee = null; q.a = q.cible = q.max; q.pose(); q.casse = true; q.g.visible = false; q.b.actif = false; if (q.b2) q.b2.actif = false; }
    for (const g of O.L) g.visible = true; O.sol.rotation.y = Math.atan2(w.x, w.z); O.sol.visible = true; O.sol.updateMatrixWorld(true); F.lum.bouge(c, 1.6); const L = F.e.monde.cassees; if (!L.includes(id)) L.push(id);
    if (!F.enPlace) { this.eclats(c, w, { col: O.col, large: p.l * (p.autre ? 1 : .5) }); F.son('porte_eclate', c.setY(1.1), { v: 1, portee: 30 }); F.secousse(c, .9); F.dit('casse', { id }); } return true;
  }
  // une gerbe d'éclats en p, poussée vers d. Sert aussi à qui veut montrer du bois qui saute.
  eclats(p, d, o = {}) { const v = this._volees[this._iv++ % this._volees.length]; v.lance(p, d || { x: 0, z: 1 }, o.col || '#c9a06a', this._R, o.large ?? .4, o.haut ?? 1.9, o.force ?? 3.4); }
  // ── chaises : contre le mur, puis coincées sous la poignée
  _chaise(id) {
    const F = this.F, p = F.D.portes.get(id), E = F.espace, n = p.vers, u = { x: Math.cos(p.dir), z: -Math.sin(p.dir) }, m = p.milieu(new V()), ry = Math.atan2(n.x, n.z), moi = this, g = new THREE.Group(), G = F.B.groupes[p.ouv.vers], D = p.l / 2 + .46, repos = [m.x + n.x * .42 + u.x * D, m.z + n.z * .42 + u.z * D], cale = [m.x + n.x * .40 + u.x * p.l * .30, m.z + n.z * .40 + u.z * p.l * .30];
    for (const o of new Tas().pose('chaise_1', [0, 0, 0]).mailles(null)) g.add(o); G.add(g); const f = new Forme(), R = hasard(id.length * 71 + 5), bo = '#7a4d30'; for (const [x, z, a, l] of [[-.2, .1, 20, .42], [.16, .3, -48, .44], [.05, .62, 74, .38], [-.3, .5, -15, .30]]) f.la([x, .022, z], [0, a, 0], q => q.boite([0, 0, 0], [l, .034, .036], 'veine', bo, { fil: 0, b: .004 })); f.la([.22, .03, .1], [-86, 0, 24], q => eclat(q, [[-.2, -.2], [.08, -.18], ...dents(R, -.17, .2, .16, .07, 3), [-.18, .2]], .03, 'veine', bo, '#dcb888')); f.la([-.12, .05, .44], [-80, 0, -60], q => { for (const x of [-.14, 0, .14]) q.boite([x, 0, 0], [.04, .40, .018], 'veine', bo, { fil: 1, b: .003 }); q.boite([0, .2, 0], [.38, .07, .022], 'veine', bo, { fil: 0, b: .004 }); });
    const debris = f.mesh(matObjet()); debris.visible = false; debris.userData.sansOmbre = 1; G.add(debris); const b = E.boite({ c: [repos[0], .24, repos[1]], h: [.20, .24, .20], r: ry, corps: true, vue: false, son: 'bois' }); let prise = false;
    const pose = (k, w = n) => { prise = k === 1; const q = k === 1 ? cale : repos; g.visible = k < 2; debris.visible = k === 2; b.actif = k < 2; if (k < 2) { g.position.set(q[0], k ? .045 : 0, q[1]); g.rotation.set(k ? -17 * DEG : 0, k ? ry : ry + .25, 0, 'YXZ'); b.c[0] = q[0]; b.c[2] = q[1]; o.p.set(q[0], .5, q[1]); } else { debris.position.set(m.x + w.x * .25, 0, m.z + w.z * .25); debris.rotation.y = Math.atan2(w.x, w.z); } g.updateMatrixWorld(true); debris.updateMatrixWorld(true); for (const r of [p, p.autre]) if (r) { if (prise) r.calee = o; else if (r.calee === o) r.calee = null; } E.range(); E.refait({ x: m.x, z: m.z }, 1.9); F.lum.bouge(m, 1.2); };
    const o = this._chaises[id] = { id, p: new V(repos[0], .5, repos[1]), porte: p, obj: g, cassee: false, get prise() { return prise; }, set prise(v) { if (!o.cassee && !p.casse && !!v !== prise) pose(v ? 1 : 0); }, casse(w) { if (o.cassee) return false; o.cassee = true; pose(2, w && typeof w === 'object' ? w : n); if (!F.enPlace) { moi.eclats(o.p, w && typeof w === 'object' ? w : n, { col: '#a8764c', large: .25, haut: .8, force: 2.6 }); F.son('chaise_brise', o.p, { v: .9, portee: 22 }); } return true; }, _pose: pose };
    pose(0);
  }
  chaise(id) { const c = this._chaises[id]; return c && !c.cassee ? c : null; }
  // ── casiers : les battants d'à côté, posés devant la rangée ; derrière, un fond noir et une tablette
  _casiers() {
    const F = this.F, trou = (l, h, y0) => { const f = new Forme(), y = y0 + h / 2; f.boite([0, y, .006], [l, h, .010], 'uni', '#0b0809', { b: 0 }); for (const s of [-1, 1]) f.boite([s * (l / 2 - .008), y, .018], [.016, h, .024], 'metal_peint', '#4a5d74', { b: .002 }); for (const Y of [y0 + .008, y0 + h - .008]) f.boite([0, Y, .018], [l, .016, .024], 'metal_peint', '#4a5d74', { b: .002 }); f.boite([0, y0 + h * .80, .014], [l - .03, .014, .010], 'metal_peint', '#2c3846', { b: 0 }); for (const s of [-.3, .3]) f.tube([[s * l, y0 + h * .74, .012], [s * l, y0 + h * .725, .024], [s * l, y0 + h * .75, .028]], .005, 'metal', '#6a7078', { n: 4 }); for (const Y of [y0 + h * .16, y0 + h * .84]) f.boite([-l / 2 + .02, Y, .032], [.03, .07, .014], 'metal', '#b7bcc2', { b: .002, r: [0, 25, 8] }); return f.geom(); };
    // battant arraché : tôle pliée, trois coups de griffe
    const tole = (l, h) => { const f = new Forme(), c = '#6f93ad', k = 7, P = [], N = [], U = [], T = [], z = y => .055 * Math.sin(y / h * 3.1 + .3) + (y > h * .62 ? (y - h * .62) * .16 : 0); for (const s of [1, -1]) { const a = P.length; for (let i = 0; i <= k; i++) for (const x of [-l / 2, l / 2]) { const y = h * i / k; P.push([x, y - h / 2, z(y) + s * .006 + (x > 0 ? .02 * Math.sin(i * 1.7) : 0)]); N.push([0, -.15 * s, s]); U.push([x, y]); } for (let i = 0; i < k; i++) { const b = a + i * 2; T.push(...(s > 0 ? [[b, b + 1, b + 3], [b, b + 3, b + 2]] : [[b, b + 3, b + 1], [b, b + 2, b + 3]])); } } f.brut(P, N, U, T, 'metal_peint', c); for (let i = 0; i < 4; i++) f.boite([0, h * (.30 + i * .028), z(h * (.8 + i * .028)) + .012], [l * .5, .010, .010], 'metal_peint', '#4a5d74', { b: .002 }); for (let i = 0; i < 3; i++) f.tube(Array.from({ length: 5 }, (_, j) => { const y = h * (.22 + j * .11); return [-.10 + i * .06 + j * .018, y - h / 2, z(y) + .010]; }), .006, 'uni', '#15100f', { n: 4 }); return f.geom(); };
    const GT = trou(.41, 1.76, .11), GB = tole(.40, 1.74), GT0 = trou(.60, 1.84, .13), GB0 = tole(.58, 1.80), GA = trou(1.2, 1.80, .12), GAB = tole(.60, 1.76), M = matObjet(), T = new Forme(); { const L = []; for (let i = 0; i < 16; i++) { const a = i / 16 * 2 * PI; L.push([Math.cos(a) * (.5 + .14 * Math.sin(i * 2.3)), Math.sin(a) * (.34 + .1 * Math.cos(i * 3.1))]); } T.la([0, .02, 0], [-90, 0, 0], g => eclat(g, L, .025, 'tissu', '#6a3a52', '#6a3a52')); } const GN = T.geom(); this._voisins = new Map();
    for (const c of F.D.cachettes) {
      const a = c.ry * DEG, n = [Math.sin(a), Math.cos(a)], u = [Math.cos(a), -Math.sin(a)], G = F.B.groupes[c.piece], L = [], ajoute = (d, avant, gt, gb, i) => { const x = c.p[0] + u[0] * d, z = c.p[1] + u[1] * d, t = gt && new THREE.Mesh(gt, M), b = new THREE.Mesh(gb, M); if (t) { t.position.set(x + n[0] * avant, 0, z + n[1] * avant); t.rotation.y = a; t.visible = false; t.userData.sansOmbre = 1; G.add(t); } b.visible = false; b.userData.sansOmbre = 1; G.add(b); const s = i % 2 ? 1 : -1, A = { p: new V(x + n[0] * (avant + .03), 1.0, z + n[1] * (avant + .03)), q: new THREE.Quaternion().setFromEuler(new THREE.Euler(0, a, 0)) }, Z = gb === GN ? { p: A.p.clone().setY(.004), q: A.q.clone() } : { p: new V(x + n[0] * (avant + .72 + (i % 3) * .16) + u[0] * s * .1, .075, z + n[1] * (avant + .72 + (i % 3) * .16) + u[1] * s * .1), q: new THREE.Quaternion().setFromEuler(new THREE.Euler(-PI / 2, a + s * (.35 + i * .2), 0, 'YXZ')) }; if (gb === GN) Z.p.x += n[0] * .5, Z.p.z += n[1] * .5; L.push({ d, t, b, A, Z }); };
      if (c.type === 'casier') { ajoute(0, .252, null, GB0, 0); const D = []; for (const [nom, x, , z] of posesDe(c.piece)) if (/^bloc_casiers/.test(nom)) { const X = x - c.p[0], Z = z - c.p[1]; if (Math.abs(X * n[0] + Z * n[1]) > .3) continue; const m = X * u[0] + Z * u[1]; for (const k of [-.63, -.21, .21, .63]) if (Math.abs(m + k) < 1.5) D.push(m + k); } D.sort((p, q) => Math.abs(p) - Math.abs(q)).slice(0, 5).forEach((d, i) => ajoute(d, .252, GT, GB, i + 1)); }
      else if (c.type === 'armoire') ajoute(0, .345, GA, GAB, 0); else ajoute(0, .1, null, GN, 0); this._voisins.set(c.id, L);
    }
  }
  // i = 0 : la porte de la cachette elle-même, elle ne sert plus ; 1, 2, 3… : ses voisins, du plus proche au plus éloigné. Rend faux s'il n'y a rien à arracher.
  // abîme ce qui est bas et léger autour d'un point (les chaises) ; vrai si quelque chose a cédé
  brise(p, r = 1.2) { let v = false; for (const id of AVEC_CHAISE) { const c = this.chaise(id); if (c && !c.cassee && !c.prise && Math.hypot(c.p.x - p.x, c.p.z - p.z) < r) { c.casse(); v = true; } } return v; }
  casier(c, i = 0) {
    const F = this.F, k = typeof c === 'string' ? F.D.cachettes.find(q => q.id === c) : c, v = k && this._voisins.get(k.id)?.[i]; if (!v || v.fait) return false; v.fait = true; if (!i) { k.detruite = true; if (k.battant) k.battant.visible = false; } if (v.t) v.t.visible = true; v.b.visible = true; const fin = F.enPlace; v.b.position.copy(fin ? v.Z.p : v.A.p); v.b.quaternion.copy(fin ? v.Z.q : v.A.q); v.b.updateMatrixWorld(true);
    if (!fin) { this._anims.push({ ...v, u: 0 }); F.son(k.type === 'table' ? 'tissu_frotte' : 'casier_coup', v.A.p, { v: 1, portee: 24 }); if (k.type !== 'table') { F.son('metal_force', v.A.p, { v: .6, portee: 20 }); F.secousse(v.A.p, .5); } } return true;
  }
  voisins(c) { return Math.max(0, (this._voisins.get(c?.id ?? c)?.length || 1) - 1); } // combien de battants on peut arracher autour
  // ── état
  regle() { }
  applique(e) {
    for (const id in this._restes) { const O = this._restes[id]; for (const g of O.L) g.visible = false; O.sol.visible = false; } for (const v of this._volees) v.cache(); this._anims.length = 0;
    for (const [id, L] of this._voisins) for (const v of L) { v.fait = false; v.b.visible = false; if (v.t) v.t.visible = false; } for (const id in this._chaises) { const c = this._chaises[id], s = e.monde.chaises[id]; c.cassee = s === 'cassee'; c._pose(c.cassee ? 2 : s === 'calee' ? 1 : 0); }
    for (const id of [...e.monde.cassees]) this.casse(id); for (const id of e.monde.cachettes) this.casier(id, 0);
  }
  prend(e) { e.monde.chaises = {}; for (const id in this._chaises) { const c = this._chaises[id]; if (c.cassee) e.monde.chaises[id] = 'cassee'; else if (c.prise) e.monde.chaises[id] = 'calee'; } }
  maj(dt) {
    for (const v of this._volees) v.maj(dt); for (const a of [...this._anims]) { a.u = Math.min(1, a.u + dt / .62); const k = a.u, m = a.b; m.position.lerpVectors(a.A.p, a.Z.p, 1 - (1 - k) ** 1.6); m.position.y = a.A.p.y + (a.Z.p.y - a.A.p.y) * k * k + .25 * Math.sin(k * PI); m.quaternion.slerpQuaternions(a.A.q, a.Z.q, Math.min(1, k * 1.15)); if (k >= 1) { this._anims.splice(this._anims.indexOf(a), 1); if (a.t) this.F.lum.bouge(a.Z.p, .8); } }
  }
  libere() { for (const v of this._volees) v.m.material.dispose(); }
}
