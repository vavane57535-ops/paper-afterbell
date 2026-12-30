// Outils des ajouts : couper des volumes déjà faits (portes, lit, affiches), les recoudre, et petites formes communes.
import * as THREE from 'three';
export const V = THREE.Vector3, D = Math.PI / 180, borne = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lisse = x => { x = borne(x); return x * x * (3 - 2 * x); }, mel = (a, b, k) => a + (b - a) * k;
export const hasard = g => () => { g = (g * 1664525 + 1013904223) >>> 0; return g / 4294967296; };

/* Une soupe est une liste de facettes convexes ; chaque sommet porte quatorze nombres : place, normale, uv, couleur (0..255), matière, lueur, souplesse. */
const NS = 14;
export function soupe(g) {
  const p = g.getAttribute('position'), n = g.getAttribute('normal'), u = g.getAttribute('uv'), c = g.getAttribute('couleur'), m = g.getAttribute('mat4x'), I = g.index, T = [], s = i => [p.getX(i), p.getY(i), p.getZ(i), n.getX(i), n.getY(i), n.getZ(i), u.getX(i), u.getY(i), c.getX(i) * 255, c.getY(i) * 255, c.getZ(i) * 255, m.getX(i), m.getY(i), m.getZ(i)], x = i => I.getX(i);
  // deux triangles qui se suivent et forment une facette plane n'en font qu'une
  for (let i = 0; i < I.count; i += 3) { const a = s(x(i)), b = s(x(i + 1)), d = s(x(i + 2)); if (i + 5 < I.count && x(i) === x(i + 3) && x(i + 2) === x(i + 4)) { const e = s(x(i + 5)); if (a[3] * e[3] + a[4] * e[4] + a[5] * e[5] > .9999 && a[3] * b[3] + a[4] * b[4] + a[5] * b[5] > .9999) { T.push([a, b, d, e]); i += 3; continue; } } T.push([a, b, d]); } return T;
}
const milieu = (a, b, k) => { const o = new Array(NS); for (let i = 0; i < NS; i++) o[i] = a[i] + (b[i] - a[i]) * k; o[11] = a[11]; return o; };
// coupe par le plan a·x + b·y + c·z = d : rend [devant (au-delà), derrière]
export function fend(T, [a, b, c, d]) {
  const av = [], ar = []; for (const t of T) {
    let n = 0, m = 0; const h = t.map(s => { const v = a * s[0] + b * s[1] + c * s[2] - d; if (v > 1e-6) n++; else if (v < -1e-6) m++; return v; }); if (!n) { ar.push(t); continue; } if (!m) { av.push(t); continue; }
    const P = [], Q = [], l = t.length; for (let i = 0; i < l; i++) { const j = (i + 1) % l, x = t[i], y = t[j], hx = h[i], hy = h[j]; if (hx >= 0) P.push(x); if (hx <= 0) Q.push(x); if (hx > 0 && hy < 0 || hx < 0 && hy > 0) { const q = milieu(x, y, hx / (hx - hy)); P.push(q); Q.push(q); } } if (P.length > 2) av.push(P); if (Q.length > 2) ar.push(Q);
  } return [av, ar];
}
// plans d'un polygone convexe tracé dans x-y (sens inverse des aiguilles) et tiré le long de z : le dedans est derrière chaque plan
const plans = P => P.map((p, i) => { const q = P[(i + 1) % P.length], x = q[1] - p[1], y = p[0] - q[0], l = Math.hypot(x, y) || 1; return [x / l, y / l, 0, (x * p[0] + y * p[1]) / l]; });
export const aire = P => P.reduce((s, p, i) => { const q = P[(i + 1) % P.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;
// partage par un polygone convexe : [hors, dedans] ; un triangle que le polygone ne touche pas vraiment n'est pas coupé
export function partage(T, P) {
  if (aire(P) < 0) P = [...P].reverse(); const x0 = Math.min(...P.map(p => p[0])), x1 = Math.max(...P.map(p => p[0])), y0 = Math.min(...P.map(p => p[1])), y1 = Math.max(...P.map(p => p[1])), hors = [], dans = [], L = plans(P);
  for (const t of T) {
    let a = 1e9, b = -1e9, c = 1e9, e = -1e9; for (const s of t) { if (s[0] < a) a = s[0]; if (s[0] > b) b = s[0]; if (s[1] < c) c = s[1]; if (s[1] > e) e = s[1]; } if (b <= x0 || a >= x1 || e <= y0 || c >= y1) { hors.push(t); continue; }
    let de = [t]; const h = []; for (const p of L) { const [av, ar] = fend(de, p); for (const u of av) h.push(u); de = ar; if (!de.length) break; } if (de.length) { for (const u of h) hors.push(u); for (const u of de) dans.push(u); } else hors.push(t);
  } return [hors, dans];
}
// partage par un polygone en étoile autour de c (troué, déchiqueté) : [hors, dedans]
export function etoile(T, c, P) { let h = T; const d = []; if (aire(P) < 0) P = [...P].reverse(); for (let i = 0; i < P.length; i++) { const w = [c, P[i], P[(i + 1) % P.length]]; if (Math.abs(aire(w)) < 1e-7) continue; const [a, b] = partage(h, w); h = a; for (const t of b) d.push(t); } return [h, d]; }
// géométrie d'une soupe, avec les attributs de l'atelier ; plus = [géométrie de Forme à joindre]
export function couds(T, plus = []) {
  const S = [T, ...plus.map(soupe)], n = S.reduce((a, L) => a + L.reduce((b, t) => b + (t.length - 2) * 3, 0), 0), P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2), K = new Uint8Array(n * 4), X = new Uint8Array(n * 4); let k = 0;
  for (const L of S) for (const t of L) for (let i = 1; i < t.length - 1; i++) for (const s of [t[0], t[i], t[i + 1]]) { P.set([s[0], s[1], s[2]], k * 3); N.set([s[3], s[4], s[5]], k * 3); U.set([s[6], s[7]], k * 2); K.set([borne(s[8], 0, 255), borne(s[9], 0, 255), borne(s[10], 0, 255), 255], k * 4); X.set([s[11], borne(s[12], 0, 255), borne(s[13], 0, 255), 0], k * 4); k++; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); g.setAttribute('couleur', new THREE.BufferAttribute(K, 4, true)); g.setAttribute('mat4x', new THREE.BufferAttribute(X, 4, false)); const I = new (n > 65535 ? Uint32Array : Uint16Array)(n); for (let i = 0; i < n; i++) I[i] = i; g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}
// déplace une soupe (matrice rigide)
export function bouge(T, M) { const v = new V(), n = new THREE.Matrix3().getNormalMatrix(M); return T.map(t => t.map(s => { const o = [...s]; v.set(s[0], s[1], s[2]).applyMatrix4(M); o[0] = v.x; o[1] = v.y; o[2] = v.z; v.set(s[3], s[4], s[5]).applyMatrix3(n).normalize(); o[3] = v.x; o[4] = v.y; o[5] = v.z; return o; })); }
export const repere = (p, r = [0, 0, 0], e = 1) => new THREE.Matrix4().compose(new V(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(r[0] * D, r[1] * D, r[2] * D, 'YXZ')), new V(e, e, e));
// retire d'un maillage déjà fusionné les triangles que choisit garde(p1, p2, p3) ; rend { hors, dedans } : les deux listes d'indices
export function extrait(m, dans) { const g = m.geometry, p = g.getAttribute('position'), I = g.index, a = new V(), hors = [], de = []; for (let i = 0; i < I.count; i += 3) { let ok = 1; for (let j = 0; j < 3 && ok; j++) { a.fromBufferAttribute(p, I.getX(i + j)); ok = dans(a); } (ok ? de : hors).push(I.getX(i), I.getX(i + 1), I.getX(i + 2)); } return { hors, dedans: de }; }
// sous-géométrie qui partage les sommets mais pas les indices
export function sous(g, L) { const o = new THREE.BufferGeometry(); for (const k in g.attributes) o.setAttribute(k, g.attributes[k]); o.setIndex(new THREE.BufferAttribute(new (g.getAttribute('position').count > 65535 ? Uint32Array : Uint16Array)(L), 1)); o.boundingSphere = g.boundingSphere?.clone() || null; return o; }

// éclat de bois : longue pointe à trois faces, de p vers p + d, large de w
export function echarde(f, p, d, w, col, mat = 'veine') { const L = Math.hypot(...d) || 1e-3, a = d.map(x => x / L), h = Math.abs(a[1]) < .9 ? [0, 1, 0] : [1, 0, 0], u = [a[1] * h[2] - a[2] * h[1], a[2] * h[0] - a[0] * h[2], a[0] * h[1] - a[1] * h[0]], l = Math.hypot(...u), U = u.map(x => x / l), W = [a[1] * U[2] - a[2] * U[1], a[2] * U[0] - a[0] * U[2], a[0] * U[1] - a[1] * U[0]], q = i => { const t = i * 2.0944 + .6, c = Math.cos(t) * w * .5, s = Math.sin(t) * w * .28; return [0, 1, 2].map(k => p[k] + U[k] * c + W[k] * s); }, B = [0, 1, 2].map(q), S = [0, 1, 2].map(k => p[k] + d[k]); for (let i = 0; i < 3; i++) { const x = B[i], y = B[(i + 1) % 3], e1 = [0, 1, 2].map(k => y[k] - x[k]), e2 = [0, 1, 2].map(k => S[k] - x[k]), n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]], m = Math.hypot(...n) || 1; f.brut([x, y, S], [n, n, n].map(z => z.map(v => v / m)), [[0, 0], [w, 0], [w / 2, L]], [[0, 1, 2]], mat, col); } }
// tranche d'un polygone tracé dans x-y : bois cru entre z0 et z1
export function tranche(f, P, z0, z1, col, mat = 'veine', o = {}) { const s = Math.sign(aire(P)) * (o.dedans ? -1 : 1); P.forEach((p, i) => { if (o.saute?.(i)) return; const q = P[(i + 1) % P.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l < 1e-4) return; const n = [(q[1] - p[1]) / l * s, (p[0] - q[0]) / l * s, 0], v = Math.abs(q[1] - p[1]) > Math.abs(q[0] - p[0]); f.brut([[p[0], p[1], z0], [q[0], q[1], z0], [q[0], q[1], z1], [p[0], p[1], z1]], [n, n, n, n], v ? [[p[1], z0], [q[1], z0], [q[1], z1], [p[1], z1]] : [[p[0], z0], [q[0], z0], [q[0], z1], [p[0], z1]], [[0, 1, 2], [0, 2, 3]], mat, col); }); }
// fente en amande : n points de part et d'autre d'un axe de longueur L, large de w, tournée de a degrés autour de c
export function amande(c, L, w, a, R, n = 5) { const P = [], ca = Math.cos(a * D), sa = Math.sin(a * D), pt = (u, v) => P.push([c[0] + u * ca - v * sa, c[1] + u * sa + v * ca]); pt(-L / 2, 0); for (let i = 1; i < n; i++) { const t = i / n; pt((t - .5) * L, -w / 2 * Math.sin(t * Math.PI) ** .7 * (.75 + .5 * R())); } pt(L / 2, 0); for (let i = n - 1; i > 0; i--) { const t = i / n; pt((t - .5) * L, w / 2 * Math.sin(t * Math.PI) ** .7 * (.75 + .5 * R())); } return P; }
