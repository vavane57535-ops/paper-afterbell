// L'extérieur de la maison, d'après la capture de la façade sud la nuit : bardage bleu vif, grand pignon, toit de tuiles débordant,
// perron et balcon de bois brun-rouge. Le jardin est dans jardin.js.
import * as K from './commun.js';
import { OUVERTURES, LANTERNES, E1, E2, FAITAGE, PENTE, TERRAIN } from '../plan.js';
import { contour, sommet } from '../coque.js';
import { LANTERNE } from '../lampes.js';
import { papier } from '../../../noyau/papier.js';
import jardin from './jardin.js';
const { hasard, ici, vers } = K, D = Math.PI / 180;

const PX = .585, HX = FAITAGE + .22, HM = 6.25; // pente et faîtage du toit vu du dehors (celui du grenier est dessous), haut des murs
export const BLEU = '#2a27ff', ROUX = '#8e2c16', BRUN = '#5a2018', LILAS = '#7f6cc0', TUILE = '#2a1e34', POT = '#e05a1e';
// planche de bois : le fil suit la plus grande dimension ; lu : part de clarté propre (la nuit bleue de la capture)
export const B = (f, p, t, col = ROUX, lu = .07, o = {}) => f.boite(p, t, o.m || 'veine', col, { fil: t[1] > t[0] && t[1] > t[2] ? 1 : t[0] >= t[2] ? 0 : 2, b: .008, lueur: lu, ...o });
// panneau à quatre coins, tourné du côté de la normale n
export function pan(f, P, n, uv, mat, col, lu = 0, so = 0) { const [a, b, , d] = P, u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], w = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; f.brut(P, P.map(() => n), uv, w[0] * n[0] + w[1] * n[1] + w[2] * n[2] > 0 ? [[0, 1, 2], [0, 2, 3]] : [[0, 2, 1], [0, 3, 2]], mat, col, lu, so); }

/* La lumière que les lanternes laissent au loin sur les murs, l'herbe et les arbres : elle suit leur niveau (Simon peut les éteindre).
   Chaque maillage confié garde, pour les seuls sommets touchés, ce qu'il reçoit de chaque source ; on ne refait le calcul que si une source change, huit fois par seconde au plus. */
export function reflets(c, S) {
  const L = [], niv = S.map(() => 0), ns = S.length; let debut = true, neuf = 0, t0 = -1;
  const prend = (m, o = {}) => {
    const g = o.M ? m.geometry.clone().applyMatrix4(o.M) : m.geometry, P = g.attributes.position.array, N = g.attributes.normal.array, X = m.geometry.attributes.mat4x, C = m.geometry.attributes.couleur, I = [], W = [], w = new Float32Array(ns), F = S.map((s, k) => ({ a: (o.s ? o.s[k] : s.a ?? 1) * (o.a ?? .3), r: o.s && !s.pres ? 5.4 : s.r ?? 7, e: o.s && !s.pres ? 5 : s.e ?? 2.6 }));
    for (let i = 0, j = 0; i < P.length / 3; i++, j += 3) { let q = 0; for (let k = 0; k < ns; k++) { const s = S[k], f = F[k], x = s.p[0] - P[j], y = s.p[1] - P[j + 1], z = s.p[2] - P[j + 2], d = Math.hypot(x, y, z) || 1, nl = (N[j] * x + N[j + 1] * y + N[j + 2] * z) / d; w[k] = nl <= -.15 ? 0 : f.a * (s.pres ? 1 : d * d / (d * d + 7)) / (1 + (d / f.r) ** f.e) * Math.min(1, (nl + .15) * 1.5); q = Math.max(q, w[k]); } if (q > .004) { I.push(i); W.push(...w); } }
    L.push({ X, C, x0: Uint8Array.from(I, i => X.array[i * 4 + 1]), c0: Uint8Array.from(I.flatMap(i => [0, 1, 2].map(k => C.array[i * 4 + k]))), I: Uint32Array.from(I), W: Float32Array.from(W), pale: o.pale, k: o.k ?? 1, max: o.max ?? 150 }); neuf = 1;
  };
  const refait = () => { for (const l of L) { const x = l.X.array, k = l.C.array; for (let i = 0; i < l.I.length; i++) { const v = l.I[i] * 4; let e = 0; for (let s = 0; s < ns; s++) e += niv[s] * l.W[i * ns + s]; x[v + 1] = Math.min(Math.max(l.max, l.x0[i]), l.x0[i] + e * l.k * 255); if (l.pale) { const q = Math.min(1, e * l.pale[3]); for (let j = 0; j < 3; j++) k[v + j] = l.c0[i * 3 + j] + (l.pale[j] - l.c0[i * 3 + j]) * q; } } l.X.needsUpdate = true; if (l.pale) l.C.needsUpdate = true; } };
  c.anime((dt, t) => { if (debut) { debut = false; const m = c.G.children.find(m => m.name === 'meubles-dehors'); if (m) { prend(m, { a: .16, max: 90 }); m.material = c.M; } } if (!neuf && t - t0 < .12 && t >= t0) return; let ch = 0; S.forEach((s, k) => { ch = Math.max(ch, Math.abs(s.niv() - niv[k])); }); if (ch < .05 && !neuf) return; neuf = 0; t0 = t; S.forEach((s, k) => { niv[k] = s.niv(); }); refait(); });
  return prend;
}

const MURS = [.10, .02, 1.25, .45, .45, .5, .55];

export default c0 => {
  // dehors, la brume est plus légère et bleu-canard : même matière que partout, avec sa propre brume
  const ME = papier(); ME.u.uBr = { value: new c0.THREE.Vector4(.0016, .0050, .0060, .013) }; const c = { ...c0, M: ME, objet: (n, p, r, fn, o = {}) => c0.objet(n, p, r, fn, { mat: ME, ...o }) }, { f } = c;
  // la lampe du perron, et les six lanternes du jardin
  const pl = c.brille(g => g.boite([-.16, 2.14, 7.95], [.13, .13, .13], 'uni', '#fff6ea', { b: .01, lueur: 1 }), 5); f.cyl([-.16, 2.20, 7.95], [-.16, 2.44, 7.95], .010, .010, 'metal', '#1c1420', { n: 6 });
  const lan = LANTERNES.map(l => { const g = c.G.children.find(g => Math.abs(g.position.x - l.x) < .01 && Math.abs(g.position.z - l.z) < .01), m = g?.children.find(m => m.material?.u?.uEmis.value), a = l.dir * D; return { p: [l.x + LANTERNE.x * Math.cos(a), TERRAIN + LANTERNE.y, l.z - LANTERNE.x * Math.sin(a)], niv: () => m ? Math.max(0, Math.min(1.2, (m.material.u.uEmis.value - .03) / LANTERNE.eclat)) : 1 }; });
  // part de chaque lanterne sur le bardage : à la capture, seul le bout est de la façade est pâli
  const prend = reflets(c, [...lan, { p: [-.16, 1.9, 8.1], niv: () => (pl.u.uEmis.value - .03) / 5, pres: 1, r: 1.5, a: .8, e: 3 }]);
  for (const l of LANTERNES) c.col(l.x - .24, TERRAIN, l.z - .24, l.x + .24, 3, l.z + .24, { son: 'bois', vue: false });
  let vu = 0; c.anime(() => { if (vu++) return; for (const b of c.E.boites) if (b.porte && (b.porte.nom === 'entree' || b.porte.nom === 'balcon')) { b.porte.g.updateMatrixWorld(true); prend(b.porte.m, { a: b.porte.nom === 'entree' ? .5 : .28, M: b.porte.g.matrixWorld, max: 60 }); } });
  murs(c, prend); toit(f); fenetres(c); perron(c); balcon(c); arriere(c); jardin(c, prend);
};

/* ── bardage : des rangs de planches larges à recouvrement, en relief, percés aux ouvertures.
   trou : { a, b, y0, y1, r, bas(u), haut(u) } le long du mur */
const trouDe = t => ({ a: t.c - t.l / 2, b: t.c + t.l / 2, y0: t.y, y1: t.y + t.h, r: t.r || 0, bas: () => t.y, haut: u => sommet(t, Math.max(t.c - t.l / 2, Math.min(t.c + t.l / 2, u))) });
function bardage(f, { axe, pos, de, a, y0, y1, n, trous = [], pas = .348, faite, coupe }) {
  const pt = (u, y, d) => axe === 'x' ? [pos + n * d, y, u] : [u, y, pos + n * d], R = hasard(Math.round(pos * 90) + 7), nor = h => { const l = Math.hypot(1, h); return axe === 'x' ? [n / l, h / l, 0] : [0, h / l, n / l]; }, S = .13, ep = s => s < S ? .034 + .028 * s / S : .062 - .057 * (s - S) / (1 - S), nb = nor(-.6), nh = nor(.19);
  for (let y = y0, r = 0; y < y1 - .02; y += pas, r++) {
    const yt = Math.min(y1, y + pas), T = trous.filter(t => t.y0 < yt - .001 && t.y1 > y + .001).sort((p, q) => p.y0 - q.y0), U = [de, a]; for (let u = Math.ceil(de); u < a; u += 1) U.push(u); for (const t of T) { U.push(t.a, t.b); if (t.r) for (let i = 1; i <= 6; i++) { const k = t.r * (1 - Math.cos(i / 6 * Math.PI / 2)); U.push(t.a + k, t.b - k); } } if (coupe) for (const h of [y, yt]) U.push(...coupe(h));
    const C = [...new Set(U.filter(u => u >= de - 1e-6 && u <= a + 1e-6).map(u => +u.toFixed(4)))].sort((p, q) => p - q), g = .93 + .07 * R(), co = [42 * g, 39 * g, 255 * g], du = R() * 3, top = u => faite ? Math.min(yt, faite(u)) : yt;
    const pose = (u0, u1, l0, l1, h0, h1) => { const ys = y + S * pas; for (const [b, t, N] of [[y, ys, nb], [ys, yt, nh]]) { const q = [[u0, Math.min(t, Math.max(b, l0))], [u1, Math.min(t, Math.max(b, l1))], [u1, Math.max(b, Math.min(t, h1))], [u0, Math.max(b, Math.min(t, h0))]]; if (q[3][1] - q[0][1] < .001 && q[2][1] - q[1][1] < .001) continue; pan(f, q.map(([u, v]) => pt(u, v, ep((v - y) / pas))), N, q.map(([u, v]) => [u + du, v + r * .31]), 'veine', co, .064); } if (l0 < y + .002 && l1 < y + .002) pan(f, [pt(u0, y, .003), pt(u1, y, .003), pt(u1, y, .034), pt(u0, y, .034)], [0, -1, 0], [[u0, 0], [u1, 0], [u1, .03], [u0, .03]], 'veine', co, .012); };
    for (let i = 0; i < C.length - 1; i++) { const u0 = C[i], u1 = C[i + 1]; if (u1 - u0 < 1e-3) continue; const m = (u0 + u1) / 2; let l0 = y, l1 = y; for (const t of T) { if (m < t.a || m > t.b) continue; const b0 = Math.min(yt, t.bas(u0)), b1 = Math.min(yt, t.bas(u1)); if (b0 > l0 + .001 || b1 > l1 + .001) pose(u0, u1, l0, l1, b0, b1); l0 = Math.max(y, t.haut(u0)); l1 = Math.max(y, t.haut(u1)); } const h0 = top(u0), h1 = top(u1); if (h0 > l0 + .001 || h1 > l1 + .001) pose(u0, u1, Math.min(l0, h0), Math.min(l1, h1), h0, h1); }
  }
}
function murs(c, prend) {
  const { f } = c, H = HM, cotes = [{ axe: 'z', pos: 7.05, de: -9.45, a: 9.45, n: 1 }, { axe: 'z', pos: -8.60, de: -9.45, a: 9.45, n: -1 }, { axe: 'x', pos: -9.45, de: -8.60, a: 7.05, n: -1 }, { axe: 'x', pos: 9.45, de: -8.60, a: 7.05, n: 1 }];
  const g = c.objet('bardage', [0, 0, 0], 0, q => {
    for (const w of cotes) bardage(q, { ...w, y0: 0, y1: H, trous: OUVERTURES.filter(t => (t.a === 'dehors' || t.b === 'dehors') && t.axe === w.axe && Math.abs(t.pos - w.pos) < .2).map(trouDe) });
    // pignons du grenier ; œil-de-bœuf au sud
    const ha = HX + .03, y = u => ha - PX * Math.abs(u), cp = h => [-(ha - h) / PX, (ha - h) / PX], oy = E2 + 1.80, R = .74, dh = u => Math.sqrt(Math.max(0, R * R - u * u)); for (const [pos, n, trous] of [[6.98, 1, [{ a: -R, b: R, y0: oy - R, y1: oy + R, r: R, bas: u => oy - dh(u), haut: u => oy + dh(u) }]], [-6.68, -1, []]]) bardage(q, { axe: 'z', pos, n, de: -5.0, a: 5.0, y0: 6.45, y1: ha, faite: y, coupe: cp, trous });
  }); prend(g.userData.m, { a: 1, s: MURS, pale: [196, 176, 214, 1.5], k: .20, max: 74 });
  // soubassement de pierre et sa tablette
  for (const w of cotes) { const X = w.axe === 'x', L = w.a - w.de + .16, m = (w.a + w.de) / 2, p = (y, d) => X ? [w.pos + w.n * d, y, m] : [m, y, w.pos + w.n * d], t = (h, e) => X ? [e, h, L] : [L, h, e]; f.boite(p(-.24, .02), t(.50, .16), 'pierre', '#7d7596', { lueur: .05, b: .01, sauf: ['y-'] }); f.boite(p(-.012, .045), t(.045, .17), 'crepi', '#938ab0', { lueur: .06, b: .01 }); }
  // poteaux d'angle brun-rouge, avec leur socle
  for (const x of [-1, 1]) for (const z of [7.02, -8.57]) { B(f, [x * 9.61, 2.88, z], [.36, 6.66, .38], '#8a2a12', .085, { m: 'tronc', b: .02 }); f.boite([x * 9.61, -.30, z], [.46, .34, .48], 'crepi', '#8d84a6', { lueur: .05, b: .02 }); c.col(x * 9.61 - .19, TERRAIN, z - .19, x * 9.61 + .19, 3, z + .19, { son: 'bois' }); }
}

/* ── le toit : pentes basses des ailes, large débord à liseré clair, et la grande toiture à deux pans du grenier */
function toit(f) {
  const Y0 = 6.40, Y1 = 6.78, X = 10.30, S = 8.02, N = -9.50, x = 4.95, s = 6.98, n = -6.70, R = hasard(5), T = ['#2c2032', '#3a2a40', '#251a2c', '#332639', '#41303f'];
  const cotes = [{ p: [[-X, S], [X, S], [x, s], [-x, s]], n: [0, .9, .4], d: S - s, L: 2 * X, a: 0, o: [0, S], rangs: 3 }, { p: [[X, N], [-X, N], [-x, n], [x, n]], n: [0, .98, -.2], d: n - N, L: 2 * X, a: 180, o: [0, N], rangs: 2 }, { p: [[X, S], [X, N], [x, n], [x, s]], n: [.1, .99, 0], d: X - x, L: S - N, a: 90, o: [X, (S + N) / 2], rangs: 2 }, { p: [[-X, N], [-X, S], [-x, s], [-x, n]], n: [-.1, .99, 0], d: X - x, L: S - N, a: -90, o: [-X, (S + N) / 2], rangs: 2 }];
  for (const k of cotes) {
    const h = i => i < 2 ? Y0 : Y1, l2 = Math.hypot(k.p[2][0] - k.p[3][0], k.p[2][1] - k.p[3][1]); pan(f, k.p.map(([u, v], i) => [u, h(i), v]), k.n, [[0, 0], [k.L, 0], [(k.L + l2) / 2, k.d], [(k.L - l2) / 2, k.d]], 'tuiles', TUILE, .035);
    const an = Math.atan2(Y1 - Y0, k.d) / D; f.la([k.o[0], Y0, k.o[1]], [0, k.a, 0], q => {
      for (let r = 0; r < k.rangs; r++) { let u = -k.L / 2 + r * .02 + .01; const fin = k.L / 2 - .01 - r * .34; if (r) u += r * .34; while (u < fin - .06) { const w = Math.min(fin - u, .30 + R() * .07), e = r ? .07 : .28, z = -.20 - r * .34; q.boite([u + w / 2, -z * Math.tan(an * D) + (r ? .055 : .02) + (R() - .5) * .03, z + (R() - .5) * .03], [w - .014, e, .42], 'veine', T[R() * 5 | 0], { fil: 2, b: 0, r: [an, 0, 0], lueur: .05, sauf: ['z-'] }); u += w; } }
      // liseré lilas et sous-face
      q.boite([0, -.175, -.03], [k.L + .02, .115, .05], 'veine', LILAS, { fil: 0, b: 0, lueur: .035 }); q.boite([0, -.245, -.05], [k.L - .04, .03, .05], 'veine', '#6a5c92', { fil: 0, b: 0, lueur: .07 }); const p = (u, z) => [u, -.165, z], e = Math.min(k.d, 1.4); pan(q, [p(-k.L / 2, -.04), p(k.L / 2, -.04), p(k.L / 2 - e, -e), p(-k.L / 2 + e, -e)], [0, -1, 0], [[0, 0], [k.L, 0], [k.L, e], [0, e]], 'planches', '#3f3260', .035);
    });
    // arêtiers
    const [a, b] = [k.p[1], k.p[2]]; f.tube([[a[0], Y0 + .06, a[1]], [b[0], Y1 + .06, b[1]]], .07, 'veine', '#2c2032', { n: 6, lueur: .04 });
  }
  // grande toiture du grenier
  const zs = 7.46, zn = -7.16, bx = 5.12, a = Math.atan(PX), cs = Math.cos(a), Lg = bx / cs, hy = HX, dz = zs - zn, mz = (zs + zn) / 2; for (const k of [-1, 1]) f.la([0, hy, 0], [0, k > 0 ? 0 : 180, 0], q => q.la([0, 0, 0], [0, 0, -a / D], g => {
    const z0 = k > 0 ? zn : -zs, z1 = k > 0 ? zs : -zn; pan(g, [[0, .15, z0], [0, .15, z1], [Lg, .15, z1], [Lg, .15, z0]], [0, 1, 0], [[z0, Lg], [z1, Lg], [z1, 0], [z0, 0]], 'tuiles', TUILE, .035); pan(g, [[0, .005, z0], [0, .005, z1], [Lg, .005, z1], [Lg, .005, z0]], [0, -1, 0], [[0, z0], [0, z1], [Lg, z1], [Lg, z0]], 'planches', '#3f3260', .035); g.boite([Lg - .02, .08, (z0 + z1) / 2], [.05, .17, z1 - z0], 'veine', '#2c2032', { fil: 2, b: 0, lueur: .04 });
    // rives : planche lilas, tuiles sombres en escalier par-dessus, petits tasseaux dessous
    for (const z of [z0, z1]) { const e = z === z1 ? 1 : -1; g.boite([Lg / 2 - .05, .055, z + e * .02], [Lg + .10, .20, .06], 'veine', LILAS, { fil: 0, b: 0, lueur: .035 }); let u = .02; while (u < Lg - .05) { const w = .24 + R() * .06; g.boite([u + w / 2, .185 + (R() - .5) * .025, z - e * .16], [w - .012, .085, .44], 'veine', T[R() * 5 | 0], { fil: 2, b: 0, r: [0, 0, 3], lueur: .045 }); if (u > .3) g.boite([u + w / 2, -.055, z - e * .015], [w * .62, .03, .05], 'veine', '#241a34', { b: 0 }); u += w; } }
  }));
  for (let z = zn + .16; z < zs; z += .32) f.boite([0, hy + .175 + (R() - .5) * .02, z], [.36, .10, .33], 'veine', T[R() * 5 | 0], { fil: 2, b: .02, lueur: .045 });
  // gouttières des côtés et du nord, descentes aux angles du fond
  for (const k of [-1, 1]) { f.tube([[k * 10.37, 6.28, N + .1], [k * 10.37, 6.25, S - .15]], .055, 'metal_peint', '#6f639a', { n: 7, lueur: .05 }); f.tube([[k * 10.35, 6.21, -8.30], [k * 10.20, 6.01, -8.32], [k * 9.92, 5.75, -8.36], [k * 9.86, 5.45, -8.38], [k * 9.86, -.10, -8.38], [k * 9.96, -.34, -8.38]], .045, 'metal_peint', '#6f639a', { n: 7, lueur: .05 }); for (const y of [.8, 2.9, 4.8]) f.boite([k * 9.84, y, -8.38], [.12, .03, .12], 'metal_peint', '#4a4068', { b: 0, lueur: .04 }); } f.tube([[-10.2, 6.27, N - .06], [10.2, 6.27, N - .06]], .055, 'metal_peint', '#6f639a', { n: 7, lueur: .05 });
  // œil-de-bœuf : couronne de bois
  const P = []; for (let i = 0; i <= 28; i++) { const u = i / 28 * Math.PI * 2; P.push([Math.cos(u) * .755, E2 + 1.80 + Math.sin(u) * .755, 7.05]); } f.tube(P, .062, 'veine', BRUN, { n: 7, lueur: .06 });
}

/* ── autour des fenêtres : chambranles, volets sur les côtés et au fond, jardinières fleuries en façade, toit et consoles des fenêtres en saillie */
function fenetres(c) {
  const { f } = c; for (const t of OUVERTURES) {
    if (t.a !== 'dehors' && t.b !== 'dehors') continue; const s = t.a === 'dehors' ? -1 : 1, r = t.axe === 'x' ? s * 90 : s > 0 ? 0 : 180, p0 = d => t.axe === 'x' ? [t.pos + s * d, 0, t.c] : [t.c, 0, t.pos + s * d], q0 = p0(.10);
    if (t.type === 'fenetre') {
      contour(f, t, s * .150, '#3f1c22', t.fleurs ? .11 : .13, .075, 'veine', true); const G = new Set(['f-bains', 'f-infirmerie', 'f-couloirG', 'f-couloirD']); if (!t.fleurs && !G.has(t.id)) for (const k of [-1, 1]) volet(f, q0, r, k * (t.l / 2 + (t.pos < 0 && t.axe === 'z' ? .265 : .36)), t.y, t.pos < 0 && t.axe === 'z' ? .36 : .52, t.h);
      if (t.fleurs) jardiniere(f, q0, r, t.y - .20, t.l + .12, t.c > 0 ? 5 : 9); else ici(c, q0, r, q => { q.boite([0, t.y - .055, .09], [t.l + .26, .06, .18], 'crepi', '#8d84a6', { lueur: .05, b: .01 }); });
    }
    if (t.type === 'bow') ici(c, q0, r, q => { // q : z vers le dehors, le caisson va jusqu'à .52
      const l = t.l + .34, y1 = t.y + t.h + .06, R = hasard(Math.round(t.c * 10) + 77); pan(q, [[-l / 2, y1, .68], [l / 2, y1, .68], [l / 2 - .1, y1 + .40, -.02], [-l / 2 + .1, y1 + .40, -.02]], [0, .87, .5], [[0, 0], [l, 0], [l, .8], [0, .8]], 'tuiles', TUILE, .04); for (const k of [-1, 1]) pan(q, [[k * l / 2, y1, .68], [k * l / 2, y1, -.02], [k * (l / 2 - .1), y1 + .40, -.02], [k * (l / 2 - .1), y1 + .40, -.02]], [k, .2, 0], [[0, 0], [.7, 0], [.7, .4], [.7, .4]], 'veine', BRUN, .05); for (let u = -l / 2; u < l / 2 - .05; u += .2) q.boite([u + .1, y1 + .02 + (R() - .5) * .02, .60], [.19, .09, .24], 'veine', ['#2c2032', '#3a2a40', '#251a2c'][R() * 3 | 0], { fil: 2, b: 0, r: [27, 0, 0], lueur: .05 }); B(q, [0, y1 - .02, .665], [l, .07, .04], LILAS, .10);
      for (const k of [-.62, .62]) { B(q, [k, t.y - .32, .06], [.09, .56, .08], ROUX, .07); B(q, [k, t.y - .105, .28], [.09, .08, .50], ROUX, .07); q.la([k, t.y - .36, .27], [44, 0, 0], g => B(g, [0, 0, 0], [.075, .52, .075], ROUX, .07)); } });
  }
}
// volet à lames ; x : décalage le long du mur, y : bas
function volet(f, p, r, x, y, l, h) { f.la(p, [0, r, 0], q => { const c = '#7c2713'; for (const k of [-1, 1]) B(q, [x + k * (l / 2 - .035), y + h / 2, .075], [.07, h, .045], c, .06, { b: 0 }); for (const v of [.035, h / 2, h - .035]) B(q, [x, y + v, .075], [l - .14, .07, .045], c, .06, { b: 0 }); B(q, [x, y + h / 2, .058], [l - .12, h - .06, .012], '#45160f', .05, { b: 0 }); const n = Math.round((h - .2) / .085); for (let i = 0; i < n; i++) { const v = .09 + (h - .18) * (i + .5) / n; if (Math.abs(v - h / 2) < .05) continue; q.boite([x, y + v, .076], [l - .15, .062, .010], 'veine', '#943018', { fil: 0, b: 0, r: [-32, 0, 0], lueur: .07 }); } for (const v of [.18, h - .18]) q.boite([x - Math.sign(x) * (l / 2 - .02), y + v, .10], [.12, .035, .012], 'metal_peint', '#221a2c', { b: 0 }); }); }
// jardinière : bac de bois sombre, feuillage et petites fleurs
function jardiniere(f, p, r, y, l, g) {
  const R = hasard(g * 91), C = ['#d04a78', '#e8a8c4', '#b03058', '#8a5ad0', '#e8d8f0', '#d86a9a']; f.la(p, [0, r, 0], q => {
    B(q, [0, y, .20], [l, .26, .26], '#4a1c1c', .055, { b: .012 }); B(q, [0, y + .12, .335], [l + .03, .045, .03], '#5e2420', .06); B(q, [0, y - .10, .335], [l + .03, .04, .03], '#5e2420', .06); for (const k of [-1, 0, 1]) B(q, [k * (l / 2 - .02), y, .335], [.05, .26, .032], '#5e2420', .06); for (const k of [-1, 1]) q.la([k * l * .36, y - .20, .15], [45, 0, 0], h => B(h, [0, 0, 0], [.05, .26, .04], '#3a1616', .05)); q.boite([0, y + .125, .20], [l - .04, .02, .22], 'sol_terre', '#2a1814', { b: 0 });
    for (let i = 0; i < 26; i++) { const x = (R() - .5) * (l - .14), z = .11 + R() * .17, h = .07 + R() * .13; q.la([x, y + .13 + h * .4, z], [(R() - .5) * 60, R() * 360, (R() - .5) * 60], b => b.boite([0, 0, 0], [.12 + R() * .06, h, .10], 'feuillage', R() < .5 ? '#1d4a34' : '#143a2e', { b: 0, lueur: .05, souple: .06 })); }
    for (let i = 0; i < 24; i++) { const x = (R() - .5) * (l - .26), z = .10 + R() * .20, h = .19 + R() * .10 - (z > .28 ? .08 : 0), co = C[R() * C.length | 0], e = .020 + R() * .014; q.boite([x, y + .11 + h / 2, z], [.007, h, .007], 'feuillage', '#1c5236', { b: 0, lueur: .05, sauf: ['y-', 'y+'] }); q.la([x, y + .10 + h, z], [(R() - .5) * 50, R() * 90, 0], b => { b.boite([0, 0, 0], [e * 2.4, e, e], 'uni', co, { b: 0, lueur: .16 }); b.boite([0, 0, 0], [e, e, e * 2.4], 'uni', co, { b: 0, lueur: .16 }); b.boite([0, e * .5, 0], [e * .8, e * .5, e * .8], 'uni', '#f0c850', { b: 0, lueur: .14 }); }); }
    for (let i = 0; i < 7; i++) { const x = (R() - .5) * (l - .1), h = .12 + R() * .16; q.tube([[x, y + .14, .30], [x + .02, y + .10, .36], [x + (R() - .5) * .08, y + .10 - h, .365]], .014, 'feuillage', '#1c5236', { n: 4, lueur: .05 }); }
  });
}
// garde-corps de bois à deux lisses entre deux points, n poteaux ; h : hauteur
function gardeCorps(f, a, b, n, h, o = {}) { const L = Math.hypot(b[0] - a[0], b[2] - a[2]), r = Math.atan2(-(b[2] - a[2]), b[0] - a[0]) / D, e = o.e || .11, col = o.c || '#862a15'; f.la(a, [0, r, 0], q => { for (let i = 0; i < n; i++) { if (o.sauf?.includes(i)) continue; const x = L * i / (n - 1); B(q, [x, h / 2, 0], [e, h, e], col, .06, { b: .012 }); B(q, [x, h + .012, 0], [e + .03, .03, e + .03], col, .06); } for (const y of [h - .115, h * .43]) B(q, [L / 2, y, 0], [L, .095, .05], '#8a2c16', .06); }); }

/* ── le perron : plancher, marches, garde-corps, auvent, topiaires devant */
function perron(c) {
  const { f } = c, Z = 9.05, X = 2.75, R = hasard(21), H = 2.24;
  // plancher et jupe de planches debout
  for (let i = 0; i < 9; i++) { const z = 7.07 + (Z - 7.03) / 9 * (i + .5); B(f, [0, -.03, z], [X * 2 + .06, .06, .216], ['#a8482a', '#9a3e22', '#b0502e'][i % 3], .075, { b: .006 }); } B(f, [0, -.09, Z + .025], [X * 2 + .10, .11, .05], '#8a2c16', .085); f.boite([0, -.26, 8.05], [X * 2 - .1, .36, 1.9], 'veine', '#2a1016', { b: 0 });
  for (const k of [-1, 1]) { for (let x = 1.04; x < X; x += .175) B(f, [k * (x + .083), -.28, Z + .01], [.16, .33, .035], R() < .5 ? '#7a2513' : '#8a2d17', .08, { b: .004 }); for (let z = 7.12; z < Z; z += .19) B(f, [k * (X + .015), -.26, z + .09], [.035, .37, .175], R() < .5 ? '#6d2013' : '#7e2815', .07, { b: .004 }); }
  c.E.sols.push([-X, 6.90, X, Z, 0, 'planches']);
  // deux marches, giron .32, entre deux poteaux
  for (const [y, z] of [[-.15, Z], [-.30, Z + .32]]) { B(f, [0, y - .03, z + .16], [1.96, .06, .35], '#a5401f', .085); B(f, [0, y - .105, z + .30], [1.90, .10, .03], '#7a2412', .08); B(f, [0, (y - .06 - .45) / 2, z + .15], [1.90, y - .06 + .45, .28], '#5e1c12', .06, { b: 0 }); c.E.sols.push([-.98, z - .02, .98, z + .32, y, 'planches']); } B(f, [0, -.10, Z + .03], [1.90, .10, .03], '#7a2412', .08);
  for (const k of [-1, 1]) { B(f, [k * 1.04, .36, Z + .02], [.15, 1.62, .15], '#8e2c16', .07, { b: .014 }); B(f, [k * 1.04, 1.18, Z + .02], [.19, .04, .19], '#8e2c16', .07);
    // garde-corps : façade puis côté ; grands poteaux d'angle qui portent l'auvent
    gardeCorps(f, [k * 1.04, 0, Z + .02], [k * 2.87, 0, Z + .02], 3, 1.08, { sauf: [0, 2] }); gardeCorps(f, [k * 2.87, 0, 7.20], [k * 2.87, 0, Z + .02], 3, 1.08, { sauf: [0, 2] });
    B(f, [k * 2.87, (H + TERRAIN) / 2, Z + .02], [.18, H - TERRAIN, .18], '#8e2c16', .07, { b: .016 }); B(f, [k * 2.87, (H + .10 + TERRAIN) / 2, 7.21], [.16, H + .10 - TERRAIN, .16], '#4e1a14', .05, { b: .014 }); c.col(k * 1.04 - .08, TERRAIN, Z - .06, k * 1.04 + .08, 1.2, Z + .10, { vue: false, son: 'bois' }); c.col(k * 1.04, TERRAIN, Z - .02, k * 2.90, 1.08, Z + .06, { vue: false, son: 'bois' }); c.col(k * 2.87 - .04, TERRAIN, 7.05, k * 2.87 + .04, 1.08, Z + .04, { vue: false, son: 'bois' }); c.col(k * 2.87 - .09, TERRAIN, Z - .07, k * 2.87 + .09, H, Z + .11, { vue: false, son: 'bois' }); }
  // auvent : mince, il remonte un peu vers le mur ; on en voit le dessus sombre
  const za = Z + .13, x = 2.99, y0 = H + .10, y1 = H + .30; pan(f, [[-x, y0, za], [x, y0, za], [x, y1, 7.08], [-x, y1, 7.08]], [0, .99, .1], [[0, 0], [2 * x, 0], [2 * x, 2], [0, 2]], 'planches', '#4a1712', .05); pan(f, [[-x, y0 - .09, za], [x, y0 - .09, za], [x, y1 - .09, 7.08], [-x, y1 - .09, 7.08]], [0, -1, -.1], [[0, 0], [2 * x, 0], [2 * x, 2], [0, 2]], 'planches', '#5a2018', .04); B(f, [0, y0 - .045, za + .01], [2 * x + .04, .11, .05], '#a5361a', .10); for (const k of [-1, 1]) f.la([k * x, (y0 + y1) / 2 - .045, (za + 7.08) / 2], [Math.atan2(y1 - y0, za - 7.08) / D, 0, 0], q => B(q, [0, 0, 0], [.05, .11, za - 7.06], '#8a2c16', .07));
  c.col(-x, H, 7.05, x, y1, za, { corps: false, vue: true });
  // topiaires devant le perron, les deux du dehors à carrés jaunes
  for (const k of [-1, 1]) for (const [u, car] of [[1.42, 0], [2.47, 1]]) topiaire(c, [k * u, TERRAIN, 9.62], 0, { carres: car, k: 1 });
  // encadrement brun de la porte, seuil, sonnette, paillasson
  chambranle(f, 0, 0, 2.10, 1.02, '#5a3020', .07); B(f, [0, .012, 7.06], [1.05, .03, .26], '#8a5a3c', .08); f.boite([0, .012, 7.62], [.86, .024, .50], 'boucle', '#5a3a2a', { b: .006, lueur: .05 });
  f.boite([.88, 1.25, 7.115], [.085, .15, .03], 'metal', '#b89a5a', { b: .008, lueur: .08 }); f.cyl([.88, 1.235, 7.128], [.88, 1.235, 7.142], .017, .015, 'plastique', '#efe6da', { n: 12, lueur: .16 }); f.boite([.88, 1.29, 7.131], [.05, .022, .004], 'uni', '#3a2a1c', { b: 0 }); c.prise('sonnette', [.88, 1.25, 7.15], 'Sonnette');
  // treillis et lierre du côté est : c'est par là qu'on grimpe au balcon
  for (let i = 0; i < 4; i++) B(f, [2.965, 1.05, 7.32 + i * .26], [.025, 2.9, .035], '#6d2013', .06, { b: 0 }); for (let i = 0; i < 8; i++) B(f, [2.985, -.25 + i * .37, 7.71], [.02, .035, .92], '#6d2013', .06, { b: 0 });
  const Rl = hasard(31), V = ['#1c4a34', '#24563a', '#163e30', '#2c5e36']; for (let i = 0; i < 120; i++) { const h = i < 88, y = h ? -.35 + 3.1 * Math.sqrt(Rl()) : 2.75 + Rl() * 1.35, z = h ? 7.30 + Rl() * (.45 + .45 * (y + .4) / 3.1) : 7.35 + Rl() * 1.25, e = .10 + Rl() * .09; f.la([h ? 3.02 + Rl() * .07 : 2.72 + (y < 3.1 ? .14 : 0) + Rl() * .08, y, z], [Rl() * 50 - 25, Rl() * 90, Rl() * 90], q => q.boite([0, 0, 0], [e, e * .9, .05], 'feuillage', V[Rl() * 4 | 0], { b: 0, lueur: .05, souple: .05 })); }
  for (let i = 0; i < 5; i++) { const z = 7.34 + i * .17, P = []; for (let k = 0; k < 7; k++) P.push([3.015, TERRAIN + k * .52, z + Math.sin(k * 1.4 + i) * .07]); f.tube(P, .013, 'tronc', '#4a2a1c', { n: 4, lueur: .04 }); }
}
// encadrement large d'une porte de façade ; y : seuil
function chambranle(f, x, y, h, l, col, lu) { const w = .21, z = 7.125; for (const k of [-1, 1]) { B(f, [x + k * (l / 2 + w / 2 - .035), y + h / 2, z], [w, h, .075], col, lu, { b: .01 }); B(f, [x + k * (l / 2 + w - .035), y + h / 2 + .02, z + .015], [.05, h + .1, .08], '#3a1a14', lu * .8); } B(f, [x, y + h + .055, z], [l + w * 2 - .07, .13, .08], col, lu, { b: .01 }); B(f, [x, y + h + .13, z + .02], [l + w * 2 + .04, .045, .11], '#3a1a14', lu * .8); }

// arbuste taillé en cube, comme sur la capture : gros pot orange évasé à rebord, tige, départ de branches, bloc de feuilles
export function topiaire(c, p, r = 0, o = {}) {
  const k = o.k || 1, lu = o.lu ?? .085, F = o.feuilles || '#3c3c22', pot = o.pot || POT; ici(c, p, r, f => f.la([0, 0, 0], null, k, f => {
    f.boite([0, .27, 0], [.56, .54, .56], 'crepi', pot, { b: .02, lueur: o.lp ?? .15 }); f.boite([0, .55, 0], [.66, .11, .66], 'crepi', pot, { b: .018, lueur: o.lp ?? .16 }); f.boite([0, .603, 0], [.56, .012, .56], 'sol_terre', '#3a2018', { b: 0 }); f.cyl([0, .58, 0], [.01, 1.08, 0], .035, .028, 'tronc', '#8a3018', { n: 7, lueur: .07 }); for (const [x, z] of [[-.17, .05], [.16, -.06], [.03, .17]]) f.cyl([.01, .93, 0], [x, 1.12, z], .018, .014, 'tronc', '#8a3018', { n: 5, lueur: .07 });
    const y0 = 1.08, H = 1.02, l = .50; f.boite([0, y0 + H / 2, 0], [l, H, l], 'crepi', F, { b: .012, lueur: lu, sauf: ['y-'] }); f.boite([0, y0 + .10, 0], [l + .012, .20, l + .012], 'crepi', o.bas || '#5a5628', { b: .01, lueur: lu }); if (o.carres) for (const [i, a] of [0, 90, 180, 270].entries()) f.la([0, y0, 0], [0, a, 0], q => { for (const [x, y] of [[-.13, .84], [.10, .89], [.11, .62], [-.11, .37], [-.155, .14], [.15, .20]]) q.boite([x * (i % 2 ? -1 : 1), y, l / 2 + .006], [.125, .125, .018], 'crepi', '#e8a81c', { b: .003, lueur: .20 }); });
  })); if (o.col !== false) c.col(p[0] - .31 * k, p[1], p[2] - .31 * k, p[0] + .31 * k, p[1] + 2.1 * k, p[2] + .31 * k, { son: 'pot' });
}

/* ── le balcon : dalle de bois épaisse, garde-corps à deux lisses, deux arbustes sombres */
function balcon(c) {
  const { f } = c, X = 2.70, Z = 8.98, e = .22; for (let i = 0; i < 9; i++) { const z = 7.07 + (Z - 7.07) / 9 * (i + .5); B(f, [0, E1 - .025, z], [X * 2, .05, .205], ['#8a3a24', '#7c321e', '#92402a'][i % 3], .06, { b: .005 }); } B(f, [0, E1 - .13, (Z + 7.07) / 2], [X * 2 - .06, .16, Z - 7.09], '#3f1512', .035, { b: 0 }); B(f, [0, E1 - e / 2, Z + .02], [X * 2 + .20, e, .09], '#7a2414', .085, { b: .012 }); for (const k of [-1, 1]) B(f, [k * (X + .05), E1 - e / 2, (Z + 7.07) / 2], [.09, e, Z - 7.05], '#6b2014', .07, { b: .012 });
  c.E.sols.push([-2.75, 6.90, 2.75, 9.05, E1, 'planches']); c.col(-X, E1 - e, 7.05, X, E1 - .03, Z, { corps: false, vue: true });
  // poteaux qui portent le balcon : au droit de l'auvent et contre le mur
  for (const k of [-1, 1]) { B(f, [k * 2.55, 2.62, Z - .02], [.17, .62, .17], '#8e2c16', .09, { b: .014 }); B(f, [k * 2.55, 2.68, 7.18], [.14, .50, .14], '#5a1c14', .05); }
  gardeCorps(f, [-2.62, E1, Z - .02], [2.62, E1, Z - .02], 5, 1.06, { e: .12 }); for (const k of [-1, 1]) { gardeCorps(f, [k * 2.62, E1, 7.16], [k * 2.62, E1, Z - .02], 2, 1.06, { sauf: [1] }); c.col(k * 2.62 - .05, E1, 7.05, k * 2.62 + .05, E1 + 1.1, Z + .05, { vue: false, son: 'bois' }); } c.col(-2.70, E1, Z - .08, 2.70, E1 + 1.1, Z + .05, { vue: false, son: 'bois' });
  for (const k of [-1, 1]) topiaire(c, [k * 1.80, E1, 7.66], 0, { k: .80, feuilles: '#0e2420', bas: '#0c1f1c', lu: .03, pot: '#c8471c', lp: .10 }); f.boite([-2.28, E1 + .20, 7.42], [.36, .40, .36], 'crepi', '#b9808c', { b: .02, lueur: .09 }); f.boite([-2.28, E1 + .42, 7.42], [.42, .07, .42], 'crepi', '#b9808c', { b: .012, lueur: .09 }); f.boite([-2.28, E1 + .452, 7.42], [.36, .01, .36], 'sol_terre', '#3a2018', { b: 0 }); c.col(-2.49, E1, 7.21, -2.07, E1 + .46, 7.63, { vue: false, son: 'pot' });
  chambranle(f, 0, E1, 2.06, .96, '#43201a', .05);
}

/* ── derrière : chambranles, paliers et marches de pierre des deux portes, tas de bûches, tonneau */
function arriere(c) {
  const { f } = c, pi = '#8f87a6', dalle = (x, y, z, l, p, h, g = 0) => f.boite([x, y - h / 2, z], [l, h, p], 'crepi', ['#8f87a6', '#837b9a', '#9a92ae'][g % 3], { b: .015, lueur: .055 });
  for (const [x, l] of [[-6.30, 1.50], [8.35, 1.35]]) { dalle(x, 0, -8.98, l, .84, .46); for (const [y, z] of [[-.15, -9.56], [-.30, -9.88]]) { dalle(x, y, z, l + (y < -.2 ? .3 : .15), .34, .32, y < -.2 ? 1 : 2); c.E.sols.push([x - l / 2 - .07, z - .17, x + l / 2 + .07, z + .17, y, 'pierre']); } c.E.sols.push([x - l / 2, -9.40, x + l / 2, -8.44, 0, 'pierre']); const w = .16; for (const k of [-1, 1]) B(f, [x + k * (.48 + w / 2 - .02), 1.03, -8.675], [w, 2.08, .07], '#5a2a2c', .07); B(f, [x, 2.13, -8.675], [.96 + w * 2 + .02, .14, .075], '#5a2a2c', .07); }
  // auvent de la porte de derrière et sa lampe éteinte
  f.la([-6.30, 2.62, -8.66], [0, 180, 0], q => { pan(q, [[-.95, -.12, .92], [.95, -.12, .92], [.95, .04, 0], [-.95, .04, 0]], [0, .98, .17], [[0, 0], [1.9, 0], [1.9, 1], [0, 1]], 'tuiles', TUILE, .04); pan(q, [[-.95, -.16, .92], [.95, -.16, .92], [.95, 0, 0], [-.95, 0, 0]], [0, -.98, -.17], [[0, 0], [1.9, 0], [1.9, 1], [0, 1]], 'planches', '#3f3260', .03); B(q, [0, -.14, .93], [1.94, .10, .05], LILAS, .09); for (const k of [-1, 1]) { B(q, [k * .82, -.36, .05], [.08, .70, .08], ROUX, .06); B(q, [k * .82, -.12, .45], [.07, .07, .86], ROUX, .06, { r: [10, 0, 0] }); q.la([k * .82, -.40, .32], [48, 0, 0], g => B(g, [0, 0, 0], [.065, .66, .065], ROUX, .06)); } });
  // tas de bûches entre la porte et la salle de bains, sous sa bâche de planches
  const R = hasard(61), X0 = -4.95, X1 = -2.55, z = -8.95; for (const x of [X0, X1]) { B(f, [x, .28, z], [.08, 1.46, .10], '#5a2018', .05); } let n = 0; for (let j = 0; j < 8; j++) for (let i = 0; i < 15 - j % 2; i++) { if (j > 5 && R() < .25) continue; const x = X0 + .13 + (i + (j % 2) * .5) * .158, y = TERRAIN + .085 + j * .139, r = .066 + R() * .015, l = .42 + R() * .10, co = ['#5a3322', '#6b3d26', '#4a2a20'][R() * 3 | 0]; f.cyl([x, y, z + l / 2], [x, y, z - l / 2], r, r, 'tronc', co, { n: 7, lueur: .03, bouts: false }); f.cyl([x, y, z - l / 2 + .02], [x, y, z - l / 2 - .001], r, r, 'veine', ['#c98a52', '#b87a44', '#d29a62'][n++ % 3], { n: 7, lueur: .06 }); } f.la([(X0 + X1) / 2, 1.02, z - .02], [-8, 0, 0], q => { for (let i = 0; i < 4; i++) B(q, [0, 0, -.30 + i * .20], [2.75, .03, .19], i % 2 ? '#7a2a18' : '#8a321c', .06, { b: .004 }); }); c.col(X0 - .06, TERRAIN, z - .30, X1 + .06, .98, -8.6, { son: 'bois' });
  // tonneau d'eau sous la descente nord-est
  f.tour([10.18, TERRAIN, -7.72], [[.24, 0], [.29, .18], [.31, .42], [.29, .66], [.25, .84], [.22, .84], [.22, .76], [0, .76]], 'veine', '#6b3524', { n: 14, lueur: .05 }); for (const y of [.16, .66]) f.tour([10.18, TERRAIN + y, -7.72], [[.296, 0], [.300, .05]], 'metal', '#5a5670', { n: 14, lueur: .04 }); f.cyl([10.18, TERRAIN + .765, -7.72], [10.18, TERRAIN + .775, -7.72], .215, .215, 'uni', '#0c1826', { n: 14 }); c.colr([10.18, 0, -7.72], [.28, .45, .28], 0, { vue: false, son: 'bois' });
}
