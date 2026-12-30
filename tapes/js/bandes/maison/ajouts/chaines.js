// Les chaînes neuves de Simon : deux brins croisés devant la porte, pris dans la poignée, tenus par un cadenas. Elles pendent, se tendent, tombent.
import * as THREE from 'three';
import { Forme } from '../../../noyau/geo.js';
import { papier } from '../../../noyau/papier.js';
import { V, D, borne, mel, hasard } from './outils.js';
const P = Math.PI, PAS = .0585, LG = .083, LA = .052, FIL = .0094, ACIER = '#e2e7ef';
export const CHAINEES = ['entree', 'rouge', 'derriere', 'balcon'];

// un maillon : anneau allongé le long de x ; coupe 0..1 creuse une entaille, ouvert l'écarte
function anneau(f, k = 0, ouvert = 0, col = ACIER, n = 14, m = 6) {
  const a = (LG - LA) / 2, r = (LA - 2 * FIL) / 2 + FIL / 2, Q = [], N = [], U = [], K = [], F = [], per = 2 * a * 2 + 2 * P * r;
  for (let i = 0; i <= n; i++) { let s = (i / n) * per, x, y, nx, ny; if (ouvert) s = mel(.012, per - .012, i / n); s = (s + a) % per; if (s < 2 * a) { x = -a + s; y = r; nx = 0; ny = 1; } else if (s < 2 * a + P * r) { const t = P / 2 - (s - 2 * a) / r; x = a + Math.cos(t) * r; y = Math.sin(t) * r; nx = Math.cos(t); ny = Math.sin(t); } else if (s < 4 * a + P * r) { x = a - (s - 2 * a - P * r); y = -r; nx = 0; ny = -1; } else { const t = -P / 2 - (s - 4 * a - P * r) / r; x = -a + Math.cos(t) * r; y = Math.sin(t) * r; nx = Math.cos(t); ny = Math.sin(t); }
    const h = y > r * .9 ? Math.max(0, 1 - Math.abs(x) / .0105) : 0, w = FIL * (1 - .58 * k * h); if (ouvert && y > 0) { const e = (x < 0 ? -1 : 1) * ouvert; x += e * .013; y += ouvert * .012 * (1 - Math.abs(x) / LG * 2); } for (let j = 0; j <= m; j++) { const t = j / m * 2 * P, c = Math.cos(t), z = Math.sin(t); Q.push([x + nx * c * w, y + ny * c * w - k * h * FIL * .75, z * w]); N.push([nx * c, ny * c, z]); U.push([t * FIL * 2, i / n * per]); K.push(k * h); } }
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const p = i * (m + 1) + j, q = p + m + 1; F.push([p, p + 1, q + 1], [p, q + 1, q]); } f.brut(Q, N, U, F, 'metal', col, .035); if (k) f.fonce(K.map(x => Math.min(1, x * 3)), '#ffffff'); if (k) for (let i = f.X.length - K.length * 4, j = 0; j < K.length; j++) f.X[i + j * 4 + 1] = K[j] > .02 ? 90 : 9;
}

export class Chaines {
  constructor(F, g) {
    this.F = F; this.t = {}; this.mat = papier({ garde: .5 }); this.pose3 = new THREE.Matrix4();
    { const f = new Forme(); anneau(f, 0, 0, ACIER, 10, 5); this.an = f.geom(); }
    // cadenas : corps de laiton, serrure, anse d'acier ; l'anse passe dans les maillons (origine en haut de l'anse)
    { const f = new Forme(); f.tube([[-.022, -.052, 0], [-.022, -.020, 0], [-.016, -.007, 0], [0, 0, 0], [.016, -.007, 0], [.022, -.020, 0], [.022, -.052, 0]], .0062, 'metal', '#d8dce6', { n: 8 }); f.boite([0, -.084, 0], [.078, .070, .032], 'metal', '#d6a23a', { b: .008 }); for (const s of [-1, 1]) { f.boite([0, -.066, s * .0165], [.070, .006, .003], 'metal', '#9a6f22', { b: .001 }); f.boite([0, -.102, s * .0165], [.070, .006, .003], 'metal', '#9a6f22', { b: .001 }); } for (const s of [-1, 1]) { f.cyl([0, -.086, s * .016], [0, -.086, s * .0185], .012, .012, 'metal', '#d9dee8', { n: 14 }); f.boite([0, -.086, s * .0188], [.004, .014, .001], 'uni', '#120c08', { b: 0 }); } this.ca = f.geom(); }
    this.ci = [0, 1, 2].map(k => { const f = new Forme(); anneau(f, [0, .55, 1][k], 0, '#e2e7ef', 72, 8); return f.geom(); }); { const f = new Forme(); anneau(f, 1, 1, '#e2e7ef', 72, 8); this.ci.push(f.geom()); }
    for (const n of CHAINEES) this.t[n] = this.fait(n, g);
  }
  fait(n, g) {
    const p = this.F.M.portes[n], G = new THREE.Group(), s = -p.sens, l = p.l; G.position.set(p.x, p.y, p.z); G.rotation.y = p.dir; G.name = 'chaine-' + n; g.add(G); G.visible = false; G.updateMatrixWorld(true);
    // repère : x du gond vers la poignée, y vers le haut, s·z vers l'intérieur ; pitons vissés dans l'encadrement
    const Z = s * .150, A = [[-.055, 1.36], [l + .055, .80], [-.055, .84], [l + .055, 1.27]], f = new Forme(); for (const [x, y] of A) { const z = s * .114; f.boite([x, y, z + s * .003], [.055, .085, .007], 'metal', '#aab0bc', { b: .002 }); for (const k of [-1, 1]) f.cyl([x, y + k * .028, z + s * .006], [x, y + k * .028, z + s * .0105], .0065, .005, 'metal', '#8a90a0', { n: 7 }); f.tube([[x, y - .012, z + s * .005], [x, y - .014, z + s * .026], [x, y, z + s * .040], [x, y + .014, z + s * .026], [x, y + .012, z + s * .005]], .0058, 'metal', '#cfd4de', { n: 6 }); }
    const pit = f.mesh(this.mat); G.add(pit); const C = { n, p, G, s, etat: null, i: 0, tend: 0, cible: new THREE.Object3D(), Z, A, brins: [], calme: 9, cote: s };
    // deux brins : le premier passe derrière la poignée ; ils se croisent au milieu, le cadenas les tient
    for (const [a, b] of [[0, 1], [2, 3]]) { const L = Math.hypot(A[a][0] - A[b][0], A[a][1] - A[b][1]) * 1.045, k = Math.round(L / PAS) + 1; C.brins.push({ a, b, k, X: new Float32Array(k * 3), O: new Float32Array(k * 3), pas: L / (k - 1), fixe: [true, true], coupe: -1 }); }
    const [B0, B1] = C.brins; C.cr = [Math.round((B0.k - 1) * .5), Math.round((B1.k - 1) * .5)]; C.im = C.cr[0] + 3; C.im += C.im % 2; // maillon visé : le premier bien dégagé à côté du cadenas
    const nb = B0.k + B1.k - 2, sv = this.an.attributes.position.count, si = this.an.index.count, ge = new THREE.BufferGeometry(); C.nb = nb; for (const [k, d] of [['position', 3], ['normal', 3]]) ge.setAttribute(k, new THREE.BufferAttribute(new Float32Array(nb * sv * d), d)); for (const [k, d, no] of [['uv', 2, false], ['couleur', 4, true], ['mat4x', 4, false]]) { const a = this.an.attributes[k].array, t = new a.constructor(nb * sv * d); for (let i = 0; i < nb; i++) t.set(a, i * sv * d); ge.setAttribute(k, new THREE.BufferAttribute(t, d, no)); } const I = new Uint16Array(nb * si); for (let i = 0; i < nb; i++) for (let j = 0; j < si; j++) I[i * si + j] = this.an.index.array[j] + i * sv; ge.setIndex(new THREE.BufferAttribute(I, 1)); C.m = new THREE.Mesh(ge, this.mat); C.m.frustumCulled = false; G.add(C.m);
    C.ca = new THREE.Mesh(this.ca, this.mat); C.ca.scale.setScalar(1.4); G.add(C.ca); C.mc = new THREE.Mesh(this.ci[0], this.mat); C.cible.add(C.mc); G.add(C.cible); C.q = { p: new V(), v: new V() }; return C;
  }
  // tendu en ligne, puis on laisse retomber ; sert aussi à retrouver l'état de repos d'un coup
  neuve(C) { for (const b of C.brins) { b.fixe = [true, true]; b.coupe = -1; const A = C.A[b.a], B = C.A[b.b]; for (let i = 0; i < b.k; i++) { const t = i / (b.k - 1); b.X[i * 3] = mel(A[0], B[0], t); b.X[i * 3 + 1] = mel(A[1], B[1], t) - .05 * Math.sin(t * P); b.X[i * 3 + 2] = C.Z + C.s * (b.a ? .030 : .008) * Math.sin(t * P); } b.O.set(b.X); } C.noue = true; C.calme = 0; C.sol = null; }
  pas(C, h) {
    const p = C.p, a = p.g.visible ? p.a * p.sens : 0, ca = Math.cos(a), sa = Math.sin(a), s = C.s, l = p.l, amort = C.etat === 'coupee' ? .985 : .965, gy = -9.8 * h * h; let m = 0; const T = Math.max(C.tend, C.etat === 'mise' && p.g.visible ? borne((p.a - .05) / .08) * .8 : 0), rac = 1 - .058 * T, pl = p.g.visible;
    for (const b of C.brins) { const X = b.X, O = b.O; for (let i = 0; i < b.k; i++) { const k = i * 3; if (i === 0 && b.fixe[0]) { [X[k], X[k + 1]] = C.A[b.a]; X[k + 2] = C.Z; continue; } if (i === b.k - 1 && b.fixe[1]) { [X[k], X[k + 1]] = C.A[b.b]; X[k + 2] = C.Z; continue; } for (let d = 0; d < 3; d++) { const v = (X[k + d] - O[k + d]) * amort; O[k + d] = X[k + d]; X[k + d] += v + (d === 1 ? gy : 0); m = Math.max(m, Math.abs(v)); } if (T > .02) X[k + 2] += (Math.random() - .5) * .0016 * T; } }
    const lie = (X, i, Y, j, d, wi, wj) => { const x = Y[j] - X[i], y = Y[j + 1] - X[i + 1], z = Y[j + 2] - X[i + 2], q = Math.hypot(x, y, z) || 1e-6, e = (q - d) / q / (wi + wj || 1); X[i] += x * e * wi; X[i + 1] += y * e * wi; X[i + 2] += z * e * wi; Y[j] -= x * e * wj; Y[j + 1] -= y * e * wj; Y[j + 2] -= z * e * wj; };
    for (let it = 0; it < 16; it++) {
      for (const b of C.brins) { const X = b.X; for (let i = 0; i < b.k - 1; i++) { if (i === b.coupe) continue; const w0 = i === 0 && b.fixe[0] ? 0 : 1, w1 = i === b.k - 2 && b.fixe[1] ? 0 : 1; if (w0 + w1) lie(X, i * 3, X, i * 3 + 3, b.pas * rac, w0, w1); } }
      if (C.noue) { const [A, B] = C.brins; lie(A.X, C.cr[0] * 3, B.X, C.cr[1] * 3, .026, 1, 1); }
      // la porte pousse la chaîne, l'encadrement et le sol l'arrêtent
      for (const b of C.brins) for (let i = 0; i < b.k; i++) { const k = i * 3, X = b.X; if (i === 0 && b.fixe[0] || i === b.k - 1 && b.fixe[1]) continue; const u = X[k] * ca - X[k + 2] * sa, w = (X[k] * sa + X[k + 2] * ca) * s, e = .038 + (b.a ? .020 : 0); if (pl && u > 0 && u < l && w < e && w > -.12) { const z = (e - w) * s; X[k] += sa * z; X[k + 2] += ca * z; }
        if (X[k] < 0 || X[k] > l) { if (X[k + 2] * s < .128) X[k + 2] = .128 * s; } const y0 = C.y0 ?? 0; if (X[k + 1] < y0 + .012) { X[k + 1] = y0 + .012; b.O[k] += (X[k] - b.O[k]) * .55; b.O[k + 2] += (X[k + 2] - b.O[k + 2]) * .55; b.O[k + 1] = X[k + 1]; } }
      if (!pl) continue; // la poignée retient le premier brin
      if (C.noue) { const b = C.brins[1], i = Math.round((b.k - 1) * .80), k = i * 3, X = b.X, px = (l - .17) * ca, pz = -(l - .17) * sa + 0, wx = px + sa * s * .062, wz = pz + ca * s * .062; if (a) { X[k + 2] += (wz - X[k + 2]) * .25; } }
    } C.calme = m < .00035 ? C.calme + h : 0;
  }
  // place les maillons le long des brins, un sur deux tourné d'un quart
  dessine(C) {
    const B = this.an.attributes.position.array, N = this.an.attributes.normal.array, sv = B.length / 3, A = C.m.geometry.attributes.position.array, M = C.m.geometry.attributes.normal.array; let q = 0;
    for (const [w, b] of C.brins.entries()) { const X = b.X; for (let i = 0; i < b.k - 1; i++, q++) { const k = i * 3; let x = X[k + 3] - X[k], y = X[k + 4] - X[k + 1], z = X[k + 5] - X[k + 2]; const L = Math.hypot(x, y, z) || 1e-6; x /= L; y /= L; z /= L; const mx = (X[k] + X[k + 3]) / 2, my = (X[k + 1] + X[k + 4]) / 2, mz = (X[k + 2] + X[k + 5]) / 2; let ux = -y * x, uy = 1 - y * y, uz = -y * z, l = Math.hypot(ux, uy, uz); if (l < .05) { ux = 1 - x * x; uy = -x * y; uz = -x * z; l = Math.hypot(ux, uy, uz); } ux /= l; uy /= l; uz /= l; let vx = y * uz - z * uy, vy = z * ux - x * uz, vz = x * uy - y * ux; const vise = !w && i === C.im, t = vise ? 0 : (i % 2 ? 1 : 0) * P / 2 + .35 * Math.sin(i * 1.7 + w), c = Math.cos(t), s = Math.sin(t), ax = ux * c + vx * s, ay = uy * c + vy * s, az = uz * c + vz * s, bx = vx * c - ux * s, by = vy * c - uy * s, bz = vz * c - uz * s;
        if (vise) { const m = this.pose3.set(x, ux, vx, mx, y, uy, vy, my, z, uz, vz, mz, 0, 0, 0, 1); C.cible.position.set(mx, my, mz); C.cible.quaternion.setFromRotationMatrix(m); } const e = vise ? 0 : 1; for (let j = 0; j < sv; j++) { const o = j * 3, d = (q * sv + j) * 3, X1 = B[o] * e, Y1 = B[o + 1] * e, Z1 = B[o + 2] * e; A[d] = mx + x * X1 + ax * Y1 + bx * Z1; A[d + 1] = my + y * X1 + ay * Y1 + by * Z1; A[d + 2] = mz + z * X1 + az * Y1 + bz * Z1; M[d] = x * N[o] + ax * N[o + 1] + bx * N[o + 2]; M[d + 1] = y * N[o] + ay * N[o + 1] + by * N[o + 2]; M[d + 2] = z * N[o] + az * N[o + 1] + bz * N[o + 2]; } } }
    C.m.geometry.attributes.position.needsUpdate = C.m.geometry.attributes.normal.needsUpdate = true;
    // cadenas : pend au croisement ; tombé, il est couché dans le tas
    const [b0, b1] = C.brins, i0 = C.cr[0] * 3, i1 = C.cr[1] * 3, no = C.noue ? .5 : 0, x = mel(b0.X[i0], b1.X[i1], no), y = mel(b0.X[i0 + 1], b1.X[i1 + 1], no), z = mel(b0.X[i0 + 2], b1.X[i1 + 2], no), y0 = (C.y0 ?? 0) + .024, bas = borne((y - y0 - .02) / .10), vx = (b0.X[i0] - b0.O[i0]) * 60; C.ca.position.set(x, Math.max(y, y0), z + C.s * .012); C.ca.rotation.set(C.s * (1 - bas) * (P / 2 - .06), 0, borne(vx, -.5, .5) + (1 - bas) * .5); C.ca.updateMatrixWorld(true); C.cible.updateMatrixWorld(true);
  }
  met(n, etat, anime = false) {
    const C = this.t[n]; C.etat = etat || null; C.G.visible = !!etat; C.tend = 0; C.i = etat === 'coupee' ? 3 : 0; C.mc.geometry = this.ci[C.i]; if (!etat) return this.signale(C); const p = C.p, m = p.milieu(new V()), v = p.vers; C.y0 = this.F.espace.hauteur(m.x + v.x * .25, m.z + v.z * .25, p.y + .1) - p.y; this.neuve(C); for (let i = 0; i < 60; i++) this.pas(C, 1 / 60); if (etat === 'coupee') { this.lache(C); if (!anime) for (let i = 0; i < 240 && C.calme < .1; i++) this.pas(C, 1 / 60); } this.dessine(C); this.signale(C);
  }
  // coupée : le côté des gonds lâche, le côté de la serrure garde deux bouts qui pendent contre l'encadrement, hors du passage
  lache(C) { const R = hasard(7), [a, b] = C.brins; a.coupe = C.im; a.fixe = [false, true]; b.fixe = [false, true]; C.noue = false; for (const x of C.brins) for (let i = 0; i < x.k; i++) { x.O[i * 3 + 2] -= C.s * (.002 + .004 * R()); x.O[i * 3] -= (i < x.k * .5 ? .004 : .009) * R(); } C.calme = 0; }
  maillon(n, i) { const C = this.t[n]; i = Math.max(0, Math.min(3, i | 0)); if (C.etat !== 'mise') { if (i < 3) this.met(n, 'mise'); else return; } C.i = i; C.mc.geometry = this.ci[i]; if (i >= 3) { C.etat = 'coupee'; C.tend = 0; this.lache(C); } else if (i) { for (const b of C.brins) for (let k = 1; k < b.k - 1; k++) { b.O[k * 3 + 2] += (Math.random() - .5) * .012; b.O[k * 3 + 1] += (Math.random() - .5) * .010; } C.calme = 0; } }
  tend(n, k) { const C = this.t[n]; if (!C || C.etat !== 'mise') return; k = borne(k); if (Math.abs(k - C.tend) > .001) C.calme = 0; C.tend = k; }
  signale(C) { this.F.lum?.bouge(C.p.milieu(new V()), 1.4); }
  maj(dt) { for (const n in this.t) { const C = this.t[n]; if (!C.etat) continue; const a = C.p.g.visible ? C.p.a : -1; if (a !== C.a0) { C.a0 = a; C.calme = 0; } if (C.calme > .35 && C.tend < .02) continue; let r = Math.min(dt, .05); C.reste = Math.min(.05, (C.reste || 0) + r); let k = 0; while (C.reste >= 1 / 60 && k++ < 3) { this.pas(C, 1 / 60); C.reste -= 1 / 60; } if (k) { this.dessine(C); this.signale(C); } } }
}
