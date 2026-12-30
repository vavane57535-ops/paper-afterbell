// Atelier de volumes : boîtes biseautées, cylindres, tubes, plaques… avec les mêmes attributs que les objets importés.
// Tout est en mètres. Les uv aussi : le grain et les hachures gardent donc la même taille partout.
import * as THREE from 'three';
import { MATS } from './papier.js';
const V = THREE.Vector3, idx = Object.fromEntries(MATS.map((n, i) => [n, i])), C = new THREE.Color();
const rvb = c => { if (Array.isArray(c)) return c; C.setStyle(c, THREE.LinearSRGBColorSpace); return [C.r * 255, C.g * 255, C.b * 255]; };

export class Forme {
  constructor() { this.P = []; this.N = []; this.U = []; this.K = []; this.X = []; this.F = []; this.n = 0; this.pile = [new THREE.Matrix4()]; }
  get m() { return this.pile[this.pile.length - 1]; }
  // repère local : f.la([x, y, z], [rx, ry, rz] en degrés, échelle, () => …)
  la(p, r, e, f) { if (typeof r === 'function') { f = r; r = null; e = 1; } else if (typeof e === 'function') { f = e; e = 1; } const d = Math.PI / 180, q = new THREE.Quaternion().setFromEuler(new THREE.Euler((r?.[0] || 0) * d, (r?.[1] || 0) * d, (r?.[2] || 0) * d, 'YXZ')), m = new THREE.Matrix4().compose(new V(...p), q, Array.isArray(e) ? new V(...e) : new V(e, e, e)); this.pile.push(this.m.clone().multiply(m)); f(this); this.pile.pop(); return this; }
  brut(P, N, U, F, mat = 'uni', col = '#ffffff', lueur = 0, souple = 0) {
    const m = this.m, nm = new THREE.Matrix3().getNormalMatrix(m), v = new V(), c = rvb(col), k = typeof mat === 'number' ? mat : idx[mat] ?? 0, neg = m.determinant() < 0;
    for (let i = 0; i < P.length; i++) { v.set(...P[i]).applyMatrix4(m); this.P.push(v.x, v.y, v.z); v.set(...N[i]).applyMatrix3(nm).normalize(); this.N.push(v.x, v.y, v.z); this.U.push(U[i][0], U[i][1]); this.K.push(c[0], c[1], c[2], 255); this.X.push(k, lueur * 255, (typeof souple === 'function' ? souple(P[i]) : souple) * 255, 0); }
    for (const f of F) neg ? this.F.push(f[0] + this.n, f[2] + this.n, f[1] + this.n) : this.F.push(f[0] + this.n, f[1] + this.n, f[2] + this.n); this.n += P.length; return this;
  }
  // tire la couleur des derniers sommets posés vers une autre (dégradé) : une part de 0 à 1 par sommet
  fonce(parts, col) { const c = rvb(col), d = this.K.length - parts.length * 4; parts.forEach((p, i) => { for (let j = 0; j < 3; j++) this.K[d + i * 4 + j] += (c[j] - this.K[d + i * 4 + j]) * Math.max(0, Math.min(1, p)); }); return this; }
  // boîte : c centre, t tailles, b biseau, sauf faces absentes ('x-', 'y+'…), fil axe du bois
  boite(c, t, mat, col, o = {}) {
    const h = t.map(x => x / 2), b = Math.min(o.b ?? .008, Math.min(...h) * .8), P = [], N = [], U = [], F = [], sauf = o.sauf || [], id = {}, R = o.r ? new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...o.r.map(x => x * Math.PI / 180), 'YXZ')) : null;
    for (let a = 0; a < 3; a++) { const i = (a + 1) % 3, j = (a + 2) % 3; for (const s of [-1, 1]) { const nom = 'xyz'[a] + (s > 0 ? '+' : '-'), k = P.length; id[nom] = k; for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const p = [0, 0, 0]; p[a] = s * h[a]; p[i] = u * (h[i] - b); p[j] = v * (h[j] - b); P.push(p); const n = [0, 0, 0]; n[a] = s; N.push(n); let uv = a === 0 ? [p[2], p[1]] : a === 1 ? [p[0], p[2]] : [p[0], p[1]]; if (o.fil !== undefined) { const L = o.fil, q = [0, 1, 2].filter(z => z !== L); uv = a === L ? [p[q[0]], p[q[1]]] : [p[L], p[q.find(z => z !== a)]]; } U.push([uv[0] + (c[0] + c[2]) * .73, uv[1] + c[1] * .73]); } if (!sauf.includes(nom)) F.push(...(s > 0 ? [[k, k + 1, k + 2], [k, k + 2, k + 3]] : [[k, k + 2, k + 1], [k, k + 3, k + 2]])); } }
    if (b > .0005) { const coin = (a, s) => { const i = (a + 1) % 3, j = (a + 2) % 3, k = id['xyz'[a] + (s[a] > 0 ? '+' : '-')]; return k + (s[i] < 0 ? (s[j] < 0 ? 0 : 3) : s[j] < 0 ? 1 : 2); };
      for (let a = 0; a < 3; a++) { const i = (a + 1) % 3, j = (a + 2) % 3; for (const si of [-1, 1]) for (const sj of [-1, 1]) { if (sauf.includes('xyz'[i] + (si > 0 ? '+' : '-')) || sauf.includes('xyz'[j] + (sj > 0 ? '+' : '-'))) continue; const A = [0, 0, 0], B = [0, 0, 0]; A[a] = -1; B[a] = 1; A[i] = B[i] = si; A[j] = B[j] = sj; const q = [coin(i, A), coin(i, B), coin(j, B), coin(j, A)]; F.push(...(si * sj < 0 ? [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] : [[q[0], q[2], q[1]], [q[0], q[3], q[2]]])); } }
      for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) { const q = [0, 1, 2].map(a => coin(a, [x, y, z])); F.push(x * y * z > 0 ? q : [q[0], q[2], q[1]]); } }
    if (R) { const v = new V(); for (const L of [P, N]) for (let i = 0; i < L.length; i++) { v.set(...L[i]).applyMatrix4(R); L[i] = [v.x, v.y, v.z]; } } for (const p of P) { p[0] += c[0]; p[1] += c[1]; p[2] += c[2]; }
    return this.brut(P, N, U, F, mat, col, o.lueur, o.souple);
  }
  // cylindre ou cône de a vers b
  cyl(a, b, r0, r1, mat, col, o = {}) {
    const A = new V(...a), B = new V(...b), d = B.clone().sub(A), L = d.length(); d.normalize(); const n = o.n || 12, x = new V().crossVectors(d, Math.abs(d.z) < .9 ? new V(0, 0, 1) : new V(1, 0, 0)).normalize(), y = new V().crossVectors(d, x), P = [], N = [], U = [], F = [], pente = (r0 - r1) / L, R = Math.max(r0, r1), q = new V();
    for (const [z, r] of [[0, r0], [L, r1]]) for (let i = 0; i <= n; i++) { const t = i / n * Math.PI * 2; q.copy(x).multiplyScalar(Math.cos(t)).addScaledVector(y, Math.sin(t)); P.push([A.x + d.x * z + q.x * r, A.y + d.y * z + q.y * r, A.z + d.z * z + q.z * r]); q.addScaledVector(d, pente).normalize(); N.push([q.x, q.y, q.z]); U.push([t * R, z]); }
    for (let i = 0; i < n; i++) F.push([i, i + 1, n + 2 + i], [i, n + 2 + i, n + 1 + i]);
    if (o.bouts !== false) for (const [z, r, s] of [[0, r0, -1], [L, r1, 1]]) { if (r < 1e-4) continue; const k = P.length; for (let i = 0; i < n; i++) { const t = i / n * Math.PI * 2; q.copy(x).multiplyScalar(Math.cos(t)).addScaledVector(y, Math.sin(t)); P.push([A.x + d.x * z + q.x * r, A.y + d.y * z + q.y * r, A.z + d.z * z + q.z * r]); N.push([d.x * s, d.y * s, d.z * s]); U.push([Math.cos(t) * r, Math.sin(t) * r]); } for (let i = 1; i < n - 1; i++) F.push(s > 0 ? [k, k + i, k + i + 1] : [k, k + i + 1, k + i]); }
    return this.brut(P, N, U, F, mat, col, o.lueur, o.souple);
  }
  // tuyau, câble : suit les points
  tube(pts, r, mat, col, o = {}) {
    const Q = pts.map(p => new V(...p)), n = o.n || 6, P = [], N = [], U = [], F = [], x = new V(1, 0, 0), T = new V(), y = new V(), q = new V(); let L = 0; const ray = i => Array.isArray(r) ? r[i] : r; T.copy(Q[1]).sub(Q[0]).normalize(); if (Math.abs(T.x) > .9) x.set(0, 1, 0);
    Q.forEach((p, i) => { T.copy(Q[Math.min(i + 1, Q.length - 1)]).sub(Q[Math.max(0, i - 1)]).normalize(); x.addScaledVector(T, -x.dot(T)).normalize(); y.crossVectors(T, x); if (i) L += p.distanceTo(Q[i - 1]); for (let k = 0; k <= n; k++) { const t = k / n * Math.PI * 2; q.copy(x).multiplyScalar(Math.cos(t)).addScaledVector(y, Math.sin(t)); P.push([p.x + q.x * ray(i), p.y + q.y * ray(i), p.z + q.z * ray(i)]); N.push([q.x, q.y, q.z]); U.push([t * ray(i), L]); } });
    for (let i = 0; i < Q.length - 1; i++) for (let k = 0; k < n; k++) { const a = i * (n + 1) + k, b = a + n + 1; F.push([a, a + 1, b + 1], [a, b + 1, b]); } return this.brut(P, N, U, F, mat, col, o.lueur, o.souple);
  }
  // objet tourné : profil [[rayon, hauteur]…] de bas en haut
  tour(c, pr, mat, col, o = {}) {
    const n = o.n || 18, P = [], N = [], U = [], F = []; let L = 0; for (let i = 0; i < pr.length - 1; i++) { const [a, b] = [pr[i], pr[i + 1]], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nr = [dy / l, -dx / l], k = P.length; for (const [p, w] of [[a, L], [b, L + l]]) for (let j = 0; j <= n; j++) { const t = j / n * Math.PI * 2, cs = Math.cos(t), sn = -Math.sin(t); P.push([c[0] + cs * p[0], c[1] + p[1], c[2] + sn * p[0]]); N.push([cs * nr[0], nr[1], sn * nr[0]]); U.push([t * .2, w]); } L += l; for (let j = 0; j < n; j++) { const p = k + j, q = p + n + 1; F.push([p, p + 1, q + 1], [p, q + 1, q]); } }
    return this.brut(P, N, U, F, mat, col, o.lueur, o.souple);
  }
  // boule ou gélule écrasée
  boule(c, r, mat, col, o = {}) { const R = Array.isArray(r) ? r : [r, r, r], n = o.n || 12, m = Math.max(5, n / 2 + 1 | 0), P = [], N = [], U = [], F = [], q = new V(); for (let i = 0; i < m; i++) for (let j = 0; j <= n; j++) { const a = i / (m - 1) * Math.PI, b = j / n * Math.PI * 2, d = [Math.sin(a) * Math.cos(b), Math.cos(a), -Math.sin(a) * Math.sin(b)]; P.push([c[0] + d[0] * R[0], c[1] + d[1] * R[1], c[2] + d[2] * R[2]]); q.set(d[0] / R[0], d[1] / R[1], d[2] / R[2]).normalize(); N.push([q.x, q.y, q.z]); U.push([b * R[0], a * R[1]]); } for (let i = 0; i < m - 1; i++) for (let j = 0; j < n; j++) { const p = i * (n + 1) + j, s = p + n + 1; if (i < m - 2) F.push([p, s, s + 1]); if (i) F.push([p, s + 1, p + 1]); } return this.brut(P, N, U, F, mat, col, o.lueur, o.souple); }
  quad(a, b, c, d, mat, col, o = {}) { const A = new V(...a), B = new V(...b), D = new V(...d), n = new V().crossVectors(B.clone().sub(A), D.clone().sub(A)).normalize(), l1 = A.distanceTo(B), l2 = A.distanceTo(D), uv = o.uv || [[0, 0], [l1, 0], [l1, l2], [0, l2]], N = [n.x, n.y, n.z]; return this.brut([a, b, c, d], [N, N, N, N], uv, [[0, 1, 2], [0, 2, 3]], mat, col, o.lueur, o.souple); }
  // image posée à plat, face vers +z du repère courant
  image(c, l, h) { const x = l / 2, y = h / 2; return this.quad([c[0] - x, c[1] - y, c[2]], [c[0] + x, c[1] - y, c[2]], [c[0] + x, c[1] + y, c[2]], [c[0] - x, c[1] + y, c[2]], 'uni', '#ffffff', { uv: [[0, 0], [1, 0], [1, 1], [0, 1]] }); }
  // ajoute un objet importé dans ce volume
  greffe(g, o = {}) { const p = g.getAttribute('position'), n = g.getAttribute('normal'), u = g.getAttribute('uv'), c = g.getAttribute('couleur'), x = g.getAttribute('mat4x'), i = g.index, m = this.m, nm = new THREE.Matrix3().getNormalMatrix(m), v = new V(), te = o.teinte ? rvb(o.teinte).map(z => z / 255) : [1, 1, 1], neg = m.determinant() < 0; for (let k = 0; k < p.count; k++) { v.fromBufferAttribute(p, k).applyMatrix4(m); this.P.push(v.x, v.y, v.z); v.set(n.getX(k), n.getY(k), n.getZ(k)).applyMatrix3(nm).normalize(); this.N.push(v.x, v.y, v.z); this.U.push(u.getX(k), u.getY(k)); this.K.push(c.getX(k) * 255 * te[0], c.getY(k) * 255 * te[1], c.getZ(k) * 255 * te[2], 255); this.X.push(x.getX(k), x.getY(k), x.getZ(k), 0); } for (let k = 0; k < i.count; k += 3) { const a = i.getX(k) + this.n, b = i.getX(k + 1) + this.n, d = i.getX(k + 2) + this.n; neg ? this.F.push(a, d, b) : this.F.push(a, b, d); } this.n += p.count; return this; }
  // un sommet sans normale (branches effilées des modèles) reçoit celle de ses faces : normalize(0) donne un pixel invalide sur une vraie carte
  soigne() {
    const { P, N, F } = this, bon = i => Math.hypot(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]) > .01, M = new Map(); for (let i = 0; i < this.n; i++) if (!bon(i)) M.set(i, [0, 0, 0]); if (!M.size) return; const a = new V(), b = new V(), c = new V();
    for (let i = 0; i < F.length; i += 3) { const T = [F[i], F[i + 1], F[i + 2]]; if (!T.some(k => M.has(k))) continue; a.fromArray(P, T[0] * 3); b.fromArray(P, T[1] * 3).sub(a); c.fromArray(P, T[2] * 3).sub(a); b.cross(c); for (const k of T) { const n = M.get(k); if (n) { n[0] += b.x; n[1] += b.y; n[2] += b.z; } } }
    for (const [i, n] of M) { a.fromArray(n); if (a.length() < 1e-12 || !Number.isFinite(a.length())) a.set(0, 1, 0); a.normalize().toArray(N, i * 3); }
  }
  geom() {
    this.soigne();
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(this.N), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(this.U), 2)); g.setAttribute('couleur', new THREE.BufferAttribute(new Uint8Array(this.K.map(x => Math.max(0, Math.min(255, x)))), 4, true)); g.setAttribute('mat4x', new THREE.BufferAttribute(new Uint8Array(this.X), 4, false)); g.setIndex(new THREE.BufferAttribute(this.n > 65535 ? new Uint32Array(this.F) : new Uint16Array(this.F), 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
  }
  mesh(mat) { return new THREE.Mesh(this.geom(), mat); }
}
