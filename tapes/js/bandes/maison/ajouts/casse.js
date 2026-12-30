// Portes entamées puis défoncées à la hache : le vrai battant est coupé, on voit au travers des fentes.
import * as THREE from 'three';
import { Forme } from '../../../noyau/geo.js';
import { papier } from '../../../noyau/papier.js';
import { V, D, borne, lisse, mel, hasard, soupe, partage, etoile, couds, echarde, tranche, amande } from './outils.js';
const CRU = ['#f0c890', '#fadcae', '#dcae74', '#ffe9c4'], P = Math.PI;
// où la hache frappe : milieu du trou (x depuis le gond, y), demi-hauteur, faces du bois, sens des fentes hautes
export const COUPS = { 'cagibi-bains': [.54, 1.16, .175, .025, 1], 'bains-infirmerie': [.56, 1.14, .165, .032, 1], 'palier-bains': [.56, 1.06, .175, .025, 1], entree: [.63, .965, .150, .025, -1], derriere: [.52, 1.28, .175, .039, 1], rouge: [.56, 1.30, .175, .025, 1], balcon: [.56, .50, .165, .025, 1] };

export class Casse {
  constructor(F, g) { this.F = F; this.g = g; this.t = {}; this.mat = papier(); this.vol = new Set(); }
  porte(n) { let q = this.t[n]; if (q) return q; const p = this.F.M.portes[n]; if (!p) throw new Error('porte inconnue : ' + n); return this.t[n] = { n, p, neuf: p.m.geometry, vitre: p.vitre, T: null, i: 0, geo: [], brisee: false, z: -p.sens, sol: null, C: COUPS[n] || [p.l * .6, 1.15, .175, .025, 1] }; }
  // une porte fendue laisse voir la pièce d'à côté : la maison la dessine alors, comme derrière une vitre
  signale(q) { q.p.vitre = q.vitre || (q.i ? .01 : undefined); const m = q.p.milieu(new V()); this.F.lum?.bouge(m, 2.2); }

  /* ── fentes : 1 une fente, 2 trois fentes larges, 3 un trou où passe une main */
  traces(q, i) {
    const [x, y, ry, , s] = q.C, R = hasard(q.n.length * 97 + q.n.charCodeAt(0)), k = i > 1 ? 1 : 0, L = [];
    L.push({ c: [x - .03, y + s * .15], P: amande([x - .03, y + s * .15], k ? .46 : .36, k ? .058 : .030, 83 + R() * 8, hasard(11)) });
    if (i > 1) { L.push({ c: [x + .065, y - .07], P: amande([x + .065, y - .07], s < 0 ? .30 : .38, .046, 98 + R() * 8, hasard(23)) }); L.push({ c: [x - .175, y + (s < 0 ? -.05 : .03)], P: amande([x - .175, y + (s < 0 ? -.05 : .03)], .27, .026, 74, hasard(31)) }); }
    if (i > 2) { const n = 18, H = []; for (let j = 0; j < n; j++) { const a = j / n * 2 * P, pic = j % 2 ? 1.14 : .82, v = Math.abs(Math.sin(a)); H.push([x + Math.cos(a) * .118 * (.86 + .26 * R()), y + Math.sin(a) * ry * (1 + (pic - 1) * v * 1.25) * (.9 + .2 * R())]); } L.push({ c: [x, y], P: H, trou: 1 }); L.push({ c: [x - .245, y - .21], P: amande([x - .245, y - .21], .34, .034, 86, hasard(41)) }); }
    return L;
  }
  entame(q, i) {
    if (q.geo[i]) return q.geo[i]; q.T ||= soupe(q.neuf); const [, , , e] = q.C, f = new Forme(), R = hasard(i * 71 + q.n.length * 13), Z = q.z; let T = q.T; const L = this.traces(q, i), dans = (p, sauf) => L.some(o => o !== sauf && dedans(p, o.P));
    for (const o of L) {
      T = etoile(T, o.c, o.P)[0]; const c = CRU[R() * 4 | 0]; tranche(f, o.P, -e, e, c, 'veine', { dedans: 1, saute: j => dans(mi(o.P[j], o.P[(j + 1) % o.P.length]), o) });
      // copeau arraché autour de la fente, sur les deux faces : le bois cru, plus clair
      for (const z of [-1, 1]) { const w = z === Z ? 1 : .55, n = o.P.length, Q = o.P.map((p, j) => { const dx = p[0] - o.c[0], dy = p[1] - o.c[1], l = Math.hypot(dx, dy) || 1, g = (.012 + .020 * R()) * w * (o.trou ? 1.5 : 1), v = Math.abs(dy) / l; return [p[0] + dx / l * g * (o.trou ? 1 : 0) + (o.trou ? 0 : (j < n / 2 ? 1 : -1) * 0) + (o.trou ? 0 : Math.sign(p[0] - axeX(o, p)) * g * .8), p[1] + dy / l * g * (.6 + 1.6 * v)]; }); for (let j = 0; j < n; j++) { const k = (j + 1) % n; if (dans(mi(Q[j], Q[k]), o) || dans(mi(o.P[j], o.P[k]), o)) continue; const A = [[...o.P[j], z * (e + .0008)], [...o.P[k], z * (e + .0008)], [...Q[k], z * (e + .0012)], [...Q[j], z * (e + .0012)]]; f.brut(A, A.map(() => [0, 0, z]), A.map(p => [p[1], p[0]]), [[0, 1, 2], [0, 2, 3]], 'veine', CRU[(j + (z > 0)) % 4]); } }
      // échardes : le long du fil, tirées vers l'intérieur
      const ne = i === 1 ? 7 : o.trou ? 30 : 12; for (let j = 0; j < ne; j++) { const k = R() * o.P.length | 0, a = o.P[k], b = o.P[(k + 1) % o.P.length], u = R(), p = [mel(a[0], b[0], u), mel(a[1], b[1], u)]; if (dans(p, o)) continue; const v = Math.sign(o.c[1] - p[1]) || 1, l = (o.trou ? .035 + .075 * R() : .02 + .045 * R()) * (i > 1 ? 1.2 : 1), z = Z * (e - .008) * (R() < .75 ? 1 : -1); echarde(f, [p[0], p[1], z], [(o.c[0] - p[0]) * .25 + (R() - .5) * .02, v * l * (R() < .8 ? 1 : -.6), z > 0 === Z > 0 ? Z * l * (.25 + .6 * R()) : -Z * l * .2], .008 + .012 * R(), CRU[R() * 4 | 0]); }
    } return q.geo[i] = couds(T, [f.geom()]);
  }
  entaille(n, i) { const q = this.porte(n); i = Math.max(0, Math.min(3, i | 0)); if (q.brisee) this.repare(n); q.i = i; q.p.m.geometry = i ? this.entame(q, i) : q.neuf; this.copeaux(q); this.signale(q); }
  // quelques copeaux au pied de la porte, du côté où l'on se tient
  copeaux(q) { if (q.sol) { q.sol.removeFromParent(); q.sol.geometry.dispose(); q.sol = null; } if (!q.i) return; const f = new Forme(), R = hasard(q.i * 5 + q.n.length), p = q.p, m = p.milieu(new V()), v = p.vers, y = p.y; for (let j = 0; j < [0, 7, 18, 34][q.i]; j++) { const d = .10 + .55 * R() * R(), l = (R() - .5) * .8, x = m.x + v.x * d + v.z * l, z = m.z + v.z * d - v.x * l, a = R() * 360, s = .03 + .07 * R(), h = this.F.espace.hauteur(x, z, y); f.la([x, h + .006, z], [R() * 12 - 6, a, R() * 20 - 10], g => echarde(g, [-s / 2, 0, 0], [s, .004, 0], .010 + .02 * R(), CRU[R() * 4 | 0])); } q.sol = f.mesh(this.mat); q.sol.userData.sansOmbre = 1; this.g.add(q.sol); }

  /* ── porte défoncée */
  // morceaux qui restent aux gonds, et une languette côté serrure ; découpés une seule fois
  eclate(q) {
    if (q.morceaux) return; q.T ||= soupe(q.neuf); const p = q.p, l = p.l, h = p.h, R = hasard(q.n.length * 7 + 5), e = q.C[3]; const T = q.T, reste = [], f = new Forme(), dent = (y0, y1, w0, w1, n) => { const A = [[-.02, y0]]; for (let i = 0; i <= n; i++) { const t = i / n; A.push([mel(w0, w1, t) * (i % 2 ? 1.25 : .55) * (.8 + .4 * R()), mel(y0, y1, t)]); } A.push([-.02, y1]); return A; };
    for (const [y0, y1, w0, w1, n, a] of [[-.01, .52, .20, .07, 7, 9], [h * .5 - .13, h * .5 + .16, .09, .11, 5, 24], [h - .40, h + .01, .08, .30, 7, 15]]) { const Q = dent(y0, y1, w0, w1, n), c = [-.015, (y0 + y1) / 2], de = etoile(T, c, Q)[1], g = new Forme(); tranche(g, Q, -e, e, CRU[1], 'veine', { saute: j => j === 0 || j >= Q.length - 2 }); for (let j = 1; j < Q.length - 2; j++) if (Q[j][0] > .05) echarde(g, [Q[j][0] - .012, Q[j][1], (R() - .5) * .02], [.03 + .07 * R(), (R() - .5) * .05, (R() - .5) * .03], .014, CRU[R() * 4 | 0]); reste.push({ g: couds(de, [g.geom()]), a: a * D * p.sens }); }
    { const Q = [[l + .02, .93], [l + .02, 1.24], [l - .03, 1.26], [l - .075, 1.19], [l - .045, 1.12], [l - .10, 1.06], [l - .06, .98], [l - .035, .90]], de = etoile(T, [l - .01, 1.08], Q)[1], g = new Forme(); tranche(g, Q, -e, e, CRU[0], 'veine', { saute: j => j < 1 }); if (de.length) reste.push({ g: couds(de, [g.geom()]), a: 0 }); }
    // le reste part en longs éclats : cellules allongées dans le sens du fil
    const G = [], nx = 4, ny = 5, AL = 2.6; for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) G.push([(i + .5 + (R() - .5) * .8) / nx * l, (j + .5 + (i % 2 ? .25 : -.25) + (R() - .5) * .6) / ny * h]);
    const M = []; for (const s of G) { let Q = [[0, 0], [l, 0], [l, h], [0, h]]; for (const t of G) { if (t === s) continue; const nx = t[0] - s[0], ny = (t[1] - s[1]) / (AL * AL), d = nx * (s[0] + t[0]) / 2 + ny * (s[1] + t[1]) / 2, O = []; for (let i = 0; i < Q.length; i++) { const a = Q[i], b = Q[(i + 1) % Q.length], u = nx * a[0] + ny * a[1] - d, v = nx * b[0] + ny * b[1] - d; if (u <= 0) O.push(a); if (u < 0 && v > 0 || u > 0 && v < 0) O.push([mel(a[0], b[0], u / (u - v)), mel(a[1], b[1], u / (u - v))]); } Q = O; if (Q.length < 3) break; } if (Q.length < 3) continue;
      const de = partage(T, Q)[1]; if (de.length < 3) continue; const g = new Forme(), c = [0, 1].map(k => Q.reduce((a, p) => a + p[k], 0) / Q.length); tranche(g, Q, -e + .002, e - .002, CRU[R() * 4 | 0], 'veine', { saute: j => { const a = Q[j], b = Q[(j + 1) % Q.length], bord = (k, v) => Math.abs(a[k] - v) < .02 && Math.abs(b[k] - v) < .02; return bord(0, 0) || bord(0, l) || bord(1, 0) || bord(1, h); } }); for (let j = 0; j < 5; j++) { const k = R() * Q.length | 0, a = Q[k], b = Q[(k + 1) % Q.length], u = R(), y = mel(a[1], b[1], u); echarde(g, [mel(a[0], b[0], u), y, (R() - .5) * e], [(R() - .5) * .03, Math.sign(y - c[1]) * (.04 + .09 * R()), (R() - .5) * .03], .016, CRU[R() * 4 | 0]); }
      M.push({ T: en3([...de, ...soupe(g.geom())]), c: [c[0], c[1], 0], r: Math.max(...Q.map(p => Math.hypot(p[0] - c[0], p[1] - c[1]))) }); }
    { const c = [p.poignee.position.x, p.poignee.position.y, 0]; M.push({ T: en3(soupe(p.mp.geometry)).map(t => t.map(s => { s = [...s]; s[0] += c[0]; s[1] += c[1]; return s; })), c, r: .1, fer: 1 }); }
    for (let i = 0; i < 26; i++) { const g = new Forme(), c = [l * (.1 + .8 * R()), h * (.15 + .7 * R()), 0], s = .04 + .11 * R(); echarde(g, [c[0], c[1] - s / 2, 0], [.004, s, .004], .012 + .02 * R(), CRU[R() * 4 | 0]); M.push({ T: en3(soupe(g.geom())), c, r: s / 2, fin: 1 }); }
    q.reste = reste; q.morceaux = M; const n = M.reduce((a, m) => a + m.T.length * 3, 0); q.base = new Float32Array(n * 6); let k = 0; for (const m of M) { m.k0 = k; for (const t of m.T) for (const s of t) { q.base.set([s[0] - m.c[0], s[1] - m.c[1], s[2] - m.c[2], s[3], s[4], s[5]], k * 6); k++; } m.k1 = k; } q.gm = couds(M.flatMap(m => m.T)); for (const m of M) m.T = null; q.gm.boundingSphere = null;
  }
  brise(n, o = {}) {
    const q = this.porte(n), F = this.F, p = q.p; this.repare(n); this.eclate(q); q.brisee = true; q.i = 3; const anime = o.anime !== false; p.g.visible = false; const G = q.g = new THREE.Group(); G.name = 'casse-' + n; this.g.add(G);
    for (const r of q.reste) { const m = new THREE.Mesh(r.g, this.mat); m.position.set(p.x, p.y, p.z); m.rotation.y = p.dir + r.a; G.add(m); }
    // les éclats partent du côté opposé à Simon, sinon du côté où s'ouvre la porte
    const v = p.vers, S = F.simon?.c, mil = p.milieu(new V()); let c = o.cote; if (!c) { c = 1; if (anime && S?.visible && Math.hypot(S.p.x - mil.x, S.p.z - mil.z) < 3 && Math.abs(S.p.y - p.y) < 1.6) c = -p.cote(S.p); } const R = hasard(n.length * 3 + 1), dir = [v.x * c, v.z * c], lat = [Math.cos(p.dir), -Math.sin(p.dir)], m = q.vm = new THREE.Mesh(q.gm, this.mat); G.add(m); m.frustumCulled = false; m.name = 'eclats'; const r0 = p.dir + (anime ? p.a * p.sens : 0), co = Math.cos(r0), si = Math.sin(r0), Q0 = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, r0, 0)), E = new THREE.Euler(), esp = F.espace;
    q.L = q.morceaux.map((x, i) => { const a = { ...x, p0: new V(p.x + x.c[0] * co, p.y + x.c[1], p.z - x.c[0] * si), q0: Q0, T: .34 + .12 * R() + .12 * x.c[1], d: Math.abs(x.c[1] - q.C[1]) * .035 }; let ok = 0; for (let e = 0; e < 14 && !ok; e++) { const k = 1 - e * .055, u = (x.fin ? .10 + 2.0 * R() ** 1.4 : .22 + 1.65 * R() ** 1.25) * k + (x.r > .3 ? .12 : 0), w = ((x.c[0] / p.l - .5) * .75 + (R() - .5) * (x.fin ? 1.5 : .7)) * (.6 + .4 * u) * k, X = mil.x + dir[0] * u + lat[0] * w, Z = mil.z + dir[1] * u + lat[1] * w, h = esp.hauteur(X, Z, p.y + .1); ok = Math.abs(h - p.y) < .5 && this.libre(X, Z, h, Math.min(.14, x.r)); if (ok || e === 13) { if (!ok) { a.p1 = new V(mil.x + dir[0] * .3, p.y + .03, mil.z + dir[1] * .3); } else a.p1 = new V(X, h + (x.fin ? .008 : x.fer ? .03 : .027 + (i % 6) * .007), Z); } }
      E.set((x.fin ? R() * 6 : (R() < .5 ? -1 : 1) * P / 2 + (R() - .5) * .10), R() * 2 * P, (R() - .5) * .10, 'YXZ'); a.q1 = new THREE.Quaternion().setFromEuler(E); a.ax = new V(R() - .5, R() - .5, R() - .5).normalize(); a.to = (R() < .5 ? -1 : 1) * (1 + R() * 1.6) * P; a.h = .15 + .35 * R(); return a; });
    q.tv = anime ? 0 : 99; this.vole(q); if (anime) this.vol.add(q); this.signale(q);
  }
  libre(x, z, y, r) { for (const b of this.F.espace.pres(x, z)) { if (!b.actif || !b.corps || b.porte) continue; if (y + .3 < b.c[1] - b.h[1] || y + .02 > b.c[1] + b.h[1]) continue; const X = x - b.c[0], Z = z - b.c[2], dx = Math.max(0, Math.abs(X * b.co - Z * b.si) - b.h[0]), dz = Math.max(0, Math.abs(X * b.si + Z * b.co) - b.h[2]); if (dx * dx + dz * dz < r * r) return false; } return true; }
  vole(q) {
    const A = q.gm.attributes.position.array, N = q.gm.attributes.normal.array, B = q.base, v = this.v1 ||= new V(), pos = this.v2 ||= new V(), Q = this.q1 ||= new THREE.Quaternion(), S = this.q2 ||= new THREE.Quaternion(); let fini = true;
    for (const m of q.L) { const t = q.tv - m.d, u = borne(t / m.T), r = t - m.T; if (r < .34) fini = false; pos.lerpVectors(m.p0, m.p1, 1 - (1 - u) ** 1.35); pos.y = m.p0.y + (m.p1.y - m.p0.y) * u * u + 4 * m.h * u * (1 - u) * .5; if (r > 0 && r < .16) pos.y += .06 * Math.sin(r / .16 * P); else if (r > .16 && r < .30) pos.y += .018 * Math.sin((r - .16) / .14 * P); Q.slerpQuaternions(m.q0, m.q1, u); if (u < 1) Q.premultiply(S.setFromAxisAngle(m.ax, m.to * Math.sin(u * P) * .8)); for (let k = m.k0; k < m.k1; k++) { const b = k * 6, a = k * 3; v.set(B[b], B[b + 1], B[b + 2]).applyQuaternion(Q); A[a] = v.x + pos.x; A[a + 1] = v.y + pos.y; A[a + 2] = v.z + pos.z; v.set(B[b + 3], B[b + 4], B[b + 5]).applyQuaternion(Q); N[a] = v.x; N[a + 1] = v.y; N[a + 2] = v.z; } }
    q.gm.attributes.position.needsUpdate = q.gm.attributes.normal.needsUpdate = true; if (fini) { q.gm.computeBoundingSphere(); q.vm.frustumCulled = true; } return fini;
  }
  repare(n) { const q = this.porte(n); this.vol.delete(q); if (q.g) { q.g.removeFromParent(); q.g = null; } if (q.brisee) q.p.g.visible = true; q.brisee = false; q.i = 0; q.p.m.geometry = q.neuf; this.copeaux(q); this.signale(q); }
  maj(dt) { for (const q of this.vol) { q.tv += dt; const f = this.vole(q); this.signale(q); if (f) this.vol.delete(q); } }
}
const en3 = T => T.flatMap(t => t.length === 3 ? [t] : t.slice(1, -1).map((s, i) => [t[0], s, t[i + 2]])); // facettes en triangles
const mi = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], axeX = (o, p) => { const n = o.P.length, a = o.P[0], b = o.P[n / 2 | 0], t = (p[1] - a[1]) / ((b[1] - a[1]) || 1); return a[0] + (b[0] - a[0]) * t; };
function dedans(p, P) { let d = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i][1] > p[1] !== P[j][1] > p[1] && p[0] < (P[j][0] - P[i][0]) * (p[1] - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) d = !d; return d; }
