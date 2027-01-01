// LES BRAS D'ELLY, vus de ses yeux : deux mains nues, deux manches de blouse blanche, en papier plat comme le reste. Chaque geste du joueur passe par ici, pour que rien ne se fasse sans que l'on voie sa main.
// F.bras.geste(nom, { p })   un geste court ; p : point du monde que la main va toucher (facultatif)
// F.bras.pose(cote, nom, o)  une pose tenue ('G', 'D' ou 'GD') ; F.bras.pose(cote, null) la relâche
// F.bras.tient(nom | null)   ce que la main droite garde : 'scalpel', 'cle', 'lame' (le scalpel qui scie). L'appareil photo vit dans objets.js.
// F.bras.soin(k)             0 à 1 : le bandage qui s'enroule sur la manche gauche
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { forme, L1, L2, OS } from './bras_forme.js';
const V = THREE.Vector3, Q = THREE.Quaternion, M4 = THREE.Matrix4, X = new V(1, 0, 0), Z = new V(0, 0, 1), lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const PEAU = '#f0cdbf', BLOUSE = '#dedbe6', SANG = [86, 8, 11], SECHE = [120, 34, 34], BANDE = [226, 218, 204];
const alea = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); }, bruit = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return (alea(i, j) * (1 - a) + alea(i + 1, j) * a) * (1 - b) + (alea(i, j + 1) * (1 - a) + alea(i + 1, j + 1) * a) * b; };

/* Une pose, écrite pour la main GAUCHE (la droite est son miroir) : p place du poignet dans l'image (x droite, y haut, -z devant), f sens des doigts, n sens de la paume,
   d doigts pliés (0 à 1, ou un par doigt), t pouce plié, c écart du coude vers l'extérieur, v vivacité */
const P = (p, f, n, d = .25, t = .2, c = .5, v = 17) => ({ p, f, n, d, t, c, v });
export const POSES = {
  range: P([-.34, -.66, -.10], [.1, .2, -1], [1, -.2, 0], .35, .3, .5, 9),
  course0: P([-.27, -.20, -.40], [.25, .62, -.75], [1, .05, 0], .92, .8, .7, 14), course1: P([-.285, -.30, -.27], [.2, .1, -1], [1, 0, 0], .92, .8, .7, 14),
  pousse: P([-.12, -.20, -.40], [.12, .93, -.30], [0, -.28, -1], [.06, .04, .06, .12], .05, .5, 24), pousse1: P([-.10, -.17, -.53], [.12, .95, -.22], [0, -.22, -1], [.10, .08, .10, .16], .05, .5, 26),
  saisit: P([-.09, -.21, -.40], [.42, .30, -.85], [.55, -.75, -.1], .78, .6, .6, 24), tire: P([-.15, -.165, -.33], [.42, .24, -.85], [.55, -.75, -.1], .85, .7, .6, 20),
  lance0: P([.16, -.18, -.40], [.55, .55, -.6], [.6, -.3, -.75], .15, .1, .6, 30), lance1: P([-.40, -.13, -.33], [-.75, .52, -.35], [-.82, -.35, .2], .06, .02, .3, 24),
  cale: P([-.17, -.20, -.42], [.55, .12, -.83], [.35, -.92, 0], .82, .7, .6, 20), calefort: P([-.15, -.33, -.46], [.52, -.10, -.85], [.35, -.92, 0], .90, .8, .7, 26),
  bouche: P([-.135, -.145, -.255], [.93, .30, -.05], [.05, .1, 1], [.16, .14, .18, .26], .1, .9, 15),
  tient: P([-.075, -.125, -.40], [.50, .30, -.80], [.30, -.80, -.45], .86, .8, .8, 26), tape0: P([-.10, -.11, -.27], [.25, .80, -.55], [.35, -.5, -.8], .96, .9, .7, 30), tape1: P([-.06, -.10, -.42], [.25, .72, -.65], [.35, -.5, -.8], .96, .9, .7, 42),
  soulever: P([-.15, -.33, -.44], [.30, -.25, -.90], [.35, .90, -.2], .35, .2, .6, 18), poser: P([-.17, -.42, -.46], [.25, -.45, -.85], [.5, .8, -.2], .2, .1, .6, 14),
  poignet: P([-.245, -.235, -.36], [.62, .40, -.62], [.70, -.45, .45], .80, .75, .75, 14),
  main: P([-.20, -.135, -.40], [-.90, .22, .30], [.25, .55, .80], .55, .5, .3, 10),
  bande: P([.11, -.165, -.42], [.90, .18, -.28], [.15, -.9, .35], .45, .35, .9, 12), enroule: P([-.115, -.095, -.35], [.55, -.30, -.70], [.80, -.35, .30], .68, .75, .7, 22),
  prend: P([-.07, -.23, -.50], [.30, -.05, -.95], [.25, -.95, -.1], .30, .15, .5, 24), ramene: P([-.12, -.20, -.36], [.35, .2, -.9], [.4, -.85, .1], .75, .6, .5, 18),
  blesse: P([-.115, -.195, -.36], [.84, .30, -.42], [.12, -.80, .58], .42, .35, .9, 9), choc: P([-.20, -.12, -.30], [.45, .82, -.25], [.25, .1, .95], .25, .1, .7, 26),
  scalpel: P([-.215, -.265, -.42], [.42, .28, -.85], [.72, -.62, 0], [.45, .62, .78, .86], .62, .5, 13), scie0: P([-.10, -.17, -.44], [.55, .10, -.82], [.55, -.82, 0], [.42, .60, .78, .86], .62, .6, 22), scie1: P([-.035, -.155, -.50], [.60, .14, -.78], [.55, -.82, 0], [.42, .60, .78, .86], .62, .6, 22),
  ouvre: P([-.13, -.21, -.42], [.35, .25, -.9], [.9, -.35, 0], .55, .45, .6, 22),
};
// gestes courts : [[durée, pose de la gauche, pose de la droite]…] ; null laisse la main où elle est
const G = {
  pousse: [[.10, 'pousse'], [.24, 'pousse1'], [.05, 'pousse']], ferme: [[.12, 'saisit'], [.24, 'tire']], loquet: [[.10, 'saisit'], [.10, 'tire'], [.08, 'saisit'], [.10, 'tire']],
  claque: [[.09, null, 'lance0'], [.26, null, 'lance1']], claqueG: [[.09, 'lance0'], [.26, 'lance1']], cache: [[.13, 'saisit', 'pousse'], [.24, 'pousse1', 'pousse1']], sort: [[.10, 'pousse', 'pousse'], [.24, 'pousse1', 'pousse1']],
  tape: [[.05, null, 'tape0'], [.075, null, 'tape1'], [.075, null, 'tape0'], [.08, null, 'tape1'], [.12, null, 'tape0']], prend: [[.17, null, 'prend'], [.18, null, 'ramene']], pose: [[.14, 'soulever', 'soulever'], [.40, 'poser', 'poser']], choc: [[.42, 'choc', 'choc']],
  touche: [[.18, 'prend'], [.12, 'ramene']],
};


class UnBras {
  constructor(F, cote) {
    this.F = F; this.s = cote === 'G' ? 1 : -1; const s = this.s, Q0 = forme(), { N, NM, tri } = Q0, T = tri.length / 3; Object.assign(this, { N, NM, o: Q0.o, w: Q0.w });
    this.p0 = new Float32Array(N * 3); this.n0 = new Float32Array(N * 3); for (let i = 0; i < N * 3; i++) { const k = i % 3 ? 1 : s; this.p0[i] = Q0.p[i] * k; this.n0[i] = Q0.n[i] * k; }
    // la main, puis la manche ; l'intérieur de la manche est sombre
    const f = new Forme(), v = i => [this.p0[i * 3], this.p0[i * 3 + 1], this.p0[i * 3 + 2]], n = i => [this.n0[i * 3], this.n0[i * 3 + 1], this.n0[i * 3 + 2]]; for (const [a, b, mat, col] of [[0, NM, 'papier', PEAU], [NM, N, 'papier', BLOUSE]]) { const Pp = [], Nn = [], U = [], Ff = []; for (let i = a; i < b; i++) { const p = v(i); Pp.push(p); Nn.push(n(i)); U.push(a ? [Math.atan2(p[1], p[0]) * .055, p[2]] : [p[0] + p[1] * .6, p[2]]); } for (let i = 0; i < T * 3; i += 3) if (tri[i] >= a && tri[i] < b) Ff.push(s > 0 ? [tri[i] - a, tri[i + 1] - a, tri[i + 2] - a] : [tri[i] - a, tri[i + 2] - a, tri[i + 1] - a]); f.brut(Pp, Nn, U, Ff, mat, col); }
    this.m = f.mesh(papier({ garde: .7 })); this.m.name = 'bras' + cote; this.m.userData.sansOmbre = 1; this.m.frustumCulled = false; const g = this.m.geometry; this.pa = g.getAttribute('position'); this.na = g.getAttribute('normal'); this.pa.setUsage(THREE.DynamicDrawUsage); this.na.setUsage(THREE.DynamicDrawUsage); this.ca = g.getAttribute('couleur'); this.c0 = this.ca.array.slice(); this.k255 = this.ca.array instanceof Float32Array ? 1 / 255 : 1; for (let i = NM; i < N; i++) { const p = v(i), q = n(i); if (p[2] < .1 && q[0] * p[0] + q[1] * p[1] < 0) for (let j = 0; j < 3; j++) this.c0[i * 4 + j] *= .42; } for (let i = 0; i < N; i++) if (Q0.bord[i]) for (let j = 0; j < 3; j++) this.c0[i * 4 + j] *= .66; /* la tranche du carton, plus sombre */ this.colore('');
    this.B = Array.from({ length: 13 }, () => new M4()); this.po = new V(-.34 * s, -.66, -.1); this.q = new Q(); this.d = [.3, .3, .3, .3]; this.t = .3; this.c = .5; this.cible(POSES.range); this.q.copy(this.cq); this.vue = false;
  }
  // salissures de la manche : '' propre, 's' sang ; b : part du bandage enroulé
  colore(etat, b = 0) {
    const { N, NM } = this;
    const cle = etat + b.toFixed(2); if (cle === this.cle) return; this.cle = cle; const c = this.ca.array, k = this.k255; c.set(this.c0); this.gonfle = b; for (let i = NM; i < N; i++) { const x = this.p0[i * 3], y = this.p0[i * 3 + 1], z = this.p0[i * 3 + 2], a = Math.atan2(y, x), met = (q, m) => { for (let j = 0; j < 3; j++) c[i * 4 + j] += (q[j] * k - c[i * 4 + j]) * m; };
      if (etat) { const h = bruit(a * 2.2 + 9, z * 26) * .65 + bruit(a * 5 + 3, z * 70) * .35, m = lim(1.25 - Math.abs(z - .15) / .13); met(z < .07 ? SECHE : SANG, lim((h - .62 + m * .45) * 6) * .95); } if (b > 0 && z > .085 && z < .085 + .125 * b) { const u = (z * 46 + a * .16) % 1; met(BANDE, 1); if (u < .16) met([150, 140, 128], .7); if (etat && Math.abs(z - .15) < .03 && b < .98) met(SANG, .5); } } this.ca.needsUpdate = true;
  }
  cible(o) { const s = this.s, f = (this.vf ||= new V()).set(o.f[0] * s, o.f[1], o.f[2]).normalize(), z = (this.vz ||= new V()).copy(f).negate(), n = (this.vn ||= new V()).set(o.n[0] * s, o.n[1], o.n[2]), y = (this.vy ||= new V()).copy(n).negate().addScaledVector(z, n.dot(z)).normalize(), x = (this.vx ||= new V()).crossVectors(y, z); (this.cq ||= new Q()).setFromRotationMatrix((this.mm ||= new M4()).makeBasis(x, y, z)); (this.cp ||= new V()).set(o.p[0] * s, o.p[1], o.p[2]); this.o_ = o; }
  // vise la pose, puis déforme la main et la manche
  maj(dt, visible, tremble) {
    const o = this.o_, a = 1 - Math.exp(-dt * o.v), s = this.s; this.po.lerp(this.cp, a); this.q.slerp(this.cq, a); for (let i = 0; i < 4; i++) this.d[i] += ((Array.isArray(o.d) ? o.d[i] : o.d) - this.d[i]) * a; this.t += (o.t - this.t) * a; this.c += (o.c - this.c) * a; this.vue = visible && this.po.y > -.60; this.m.visible = this.vue; if (!this.vue) return;
    const W = (this.W ||= new V()).copy(this.po), q = (this.qh ||= new Q()).copy(this.q); if (tremble) { const t = this.F.t; W.x += tremble * .0045 * Math.sin(t * 41) * (1 + Math.sin(t * 7.3)); W.y += tremble * .0050 * Math.sin(t * 47 + 1); q.multiply((this.qt ||= new Q()).setFromAxisAngle(Z, tremble * .035 * Math.sin(t * 38))); }
    // coude : deux os, épaule hors de l'image
    const S = (this.S ||= new V()).set(-.19 * s, -.30, .10), d = (this.ds ||= new V()).copy(W).sub(S); let l = d.length(); const lm = (L1 + L2) * .995; if (l > lm) { S.addScaledVector(d, (l - lm) / l); d.copy(W).sub(S); l = lm; } d.divideScalar(l); const u = (l * l + L2 * L2 - L1 * L1) / (2 * l), h = Math.sqrt(Math.max(0, L2 * L2 - u * u)), pl = (this.pl ||= new V()).set(-this.c * s, -1, .15); pl.addScaledVector(d, -pl.dot(d)).normalize(); const E = (this.E ||= new V()).copy(S).addScaledVector(d, u).addScaledVector(pl, h);
    const B = this.B, qa = (this.qa ||= new Q()), qb = (this.qb ||= new Q()), z = (this.z1 ||= new V()), e = (this.e1 ||= new V()), r = (this.r1 ||= new Q()), un = (this.un ||= new V(1, 1, 1)); z.copy(Z).applyQuaternion(q); e.copy(E).sub(W).normalize(); qa.copy(r.setFromUnitVectors(z, e)).multiply(q); z.copy(Z).applyQuaternion(qa); e.copy(S).sub(E).normalize(); qb.copy(r.setFromUnitVectors(z, e)).multiply(qa);
    B[2].compose(W, q, un); B[1].compose(W, qa, un); B[0].compose(E, qb, un).multiply((this.mt ||= new M4()).makeTranslation(0, 0, -L1));
    const os = (k, pere, n, rx, ry, rz) => { const j = OS[n], A = this.ma ||= new M4(); this.eu ||= new THREE.Euler(); A.makeRotationFromEuler(this.eu.set(rx, ry * s, rz * s, 'YXZ')); const x = j[0] * s, el = A.elements; el[12] = x - (el[0] * x + el[4] * j[1] + el[8] * j[2]); el[13] = j[1] - (el[1] * x + el[5] * j[1] + el[9] * j[2]); el[14] = j[2] - (el[2] * x + el[6] * j[1] + el[10] * j[2]); B[k].multiplyMatrices(B[pere], A); };
    for (let i = 0; i < 4; i++) { const c = this.d[i], ec = (1 - c) * [-.10, -.02, .05, .13][i]; os(3 + i, 2, 'd' + (i + 1), .12 - 1.55 * c, ec, 0); os(7 + i, 3 + i, 'b' + (i + 1), .15 - 1.75 * c, 0, 0); } os(11, 2, 'pouce', -.25 * this.t, .55 * this.t, -.95 * this.t); os(12, 11, 'bp', -.30 * this.t, .75 * this.t, -.25 * this.t);
    const p0 = this.p0, n0 = this.n0, pa = this.pa.array, na = this.na.array, O = this.o, w = this.w, g = this.gonfle, { N, NM } = this; for (let i = 0, j = 0; i < N; i++, j += 3) {
      const a1 = B[O[i * 2]].elements, w1 = w[i]; let x = p0[j], y = p0[j + 1], zz = p0[j + 2]; const nx = n0[j], ny = n0[j + 1], nz = n0[j + 2]; if (g > 0 && i >= NM && zz > .085 && zz < .085 + .125 * g) { x += nx * .0045; y += ny * .0045; }
      let X_ = a1[0] * x + a1[4] * y + a1[8] * zz + a1[12], Y_ = a1[1] * x + a1[5] * y + a1[9] * zz + a1[13], Z_ = a1[2] * x + a1[6] * y + a1[10] * zz + a1[14], A = a1[0] * nx + a1[4] * ny + a1[8] * nz, C = a1[1] * nx + a1[5] * ny + a1[9] * nz, H = a1[2] * nx + a1[6] * ny + a1[10] * nz;
      if (w1 < .996) { const b = B[O[i * 2 + 1]].elements, w2 = 1 - w1; X_ = X_ * w1 + w2 * (b[0] * x + b[4] * y + b[8] * zz + b[12]); Y_ = Y_ * w1 + w2 * (b[1] * x + b[5] * y + b[9] * zz + b[13]); Z_ = Z_ * w1 + w2 * (b[2] * x + b[6] * y + b[10] * zz + b[14]); A = A * w1 + w2 * (b[0] * nx + b[4] * ny + b[8] * nz); C = C * w1 + w2 * (b[1] * nx + b[5] * ny + b[9] * nz); H = H * w1 + w2 * (b[2] * nx + b[6] * ny + b[10] * nz); }
      pa[j] = X_; pa[j + 1] = Y_; pa[j + 2] = Z_; na[j] = A; na[j + 1] = C; na[j + 2] = H; } this.pa.needsUpdate = this.na.needsUpdate = true;
  }
}

export class Bras {
  constructor(F) { this.F = F; this.fixe = { G: null, D: null }; this.an = null; this.objet = null; this.k = 0; this.kSoin = 0; this.app = { G: null, D: null }; this.scie = 0; }
  monte() {
    const F = this.F; this.g = new THREE.Group(); this.g.name = 'bras'; F.main.add(this.g); this.G = new UnBras(F, 'G'); this.D = new UnBras(F, 'D'); /* les bras ne se voient plus, seulement ce qu'ils portent */ const mat = papier({ garde: .5 }), range = (n, f) => { const g = new THREE.Group(), m = f.mesh(mat); m.userData.sansOmbre = 1; g.add(m); g.visible = false; g.name = n; this.g.add(g); return g; };
    // ce que la main droite garde : repère de la main, -z vers les doigts, -y vers la paume
    { const f = new Forme(); f.la([-.030, -.035, -.092], [-18, 24, 0], q => { q.boite([0, 0, 0], [.0085, .0035, .100], 'metal', '#c4c9d2', { b: .0012 }); for (let i = 0; i < 6; i++) q.boite([0, 0, .010 + i * .006], [.0094, .0044, .0022], 'metal', '#8f95a0', { b: .0005 }); q.boite([0, 0, -.054], [.0062, .0028, .012], 'metal', '#9aa0ac', { b: .0006 }); q.brut([[-.0040, 0, -.058], [.0042, 0, -.058], [.0046, 0, -.078], [.0008, 0, -.098], [-.0040, 0, -.086]], [[0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0]], [[0, 0], [.01, 0], [.01, .02], [.005, .04], [0, .03]], [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 2, 1], [0, 3, 2], [0, 4, 3]], 'metal', '#eef2f8', .25); }); this.scalpel = range('scalpel', f); }
    { const f = new Forme(); f.la([-.018, -.040, -.075], [0, 60, 0], q => { q.tour([0, 0, 0], [[.010, -.003], [.018, -.003], [.018, .003], [.010, .003], [.010, -.003]], 'metal', '#b98f45', { n: 14 }); q.cyl([.018, 0, 0], [.072, 0, 0], .0036, .0036, 'metal', '#b98f45', { n: 8 }); q.boite([.062, 0, .008], [.006, .004, .014], 'metal', '#b98f45', { b: .001 }); q.boite([.070, 0, .006], [.004, .004, .010], 'metal', '#b98f45', { b: .001 }); }); this.cle = range('cle', f); }
    { const f = new Forme(); f.la([-.028, -.045, -.090], [90, 0, 25], q => { q.cyl([0, -.022, 0], [0, .022, 0], .021, .021, 'tissu', '#e2dacc', { n: 16 }); q.cyl([0, -.0225, 0], [0, .0225, 0], .007, .007, 'tissu', '#a79c8a', { n: 10 }); }); this.rouleau = range('rouleau', f); }
  }
  regle() { }
  applique(e) { this.fixe.G = this.fixe.D = this.an = null; this.kSoin = 0; this.scie = 0; this.app.G = this.app.D = null; this.tient(null); this.sale(); for (const b of [this.G, this.D]) { b.cible(POSES.range); b.po.copy(b.cp); b.q.copy(b.cq); } }
  prend() { } libere() { }
  geste(nom, o = {}) { const g = G[nom]; if (!g) return false; this.an = { nom, g, t: 0, i: 0, p: o.p || null, k: o.k || 1 }; this.F.journal('bras', { nom }); return true; }
  pose(cote, nom, o) { for (const c of cote) this.fixe[c] = nom ? { nom, ...o } : null; }
  // F.bras.tient('scalpel') ; F.bras.tient('lame') le fait scier (le collier) ; null range
  tient(nom = null) { this.objet = nom; }
  soin(k) { this.kSoin = k; }
  sale() { const v = this.F.e.vie; this.G.colore(v.blesse > 0 ? 's' : '', this.kSoin || (v.bande && !v.blesse ? 1 : 0)); }
  get occupe() { return !!this.an; }
  maj(dt) {
    const F = this.F, J = F.joueur, e = F.e, bl = e.vie.blesse > 0; let g = null, d = null, pt = null; if (this.an) { const A = this.an; A.t += dt; while (A.t > A.g[A.i][0]) { A.t -= A.g[A.i][0]; if (++A.i >= A.g.length) { this.an = null; break; } } if (this.an) { [, g, d] = A.g[A.i]; pt = A.p; } }
    const libre = !F.mourant && !F.fini && !F.hud.lecture && !F.hud.carnetOuvert, choisit = (nom, cote) => { if (nom) return POSES[nom]; const q = this.fixe[cote]; if (q) return POSES[q.nom] || q.pose; if (this.app[cote]) return this.app[cote]; return null; };
    let a = choisit(g, 'G'), b = choisit(d, 'D'), tr = 0, tra = 0; const court = libre && !J.cache && J.vit > 2.6 && J.allure === 'course' && !F.vue; this.kc = (this.kc || 0) + ((court ? 1 : 0) - (this.kc || 0)) * Math.min(1, dt * 7);
    if (!b && this.objet === 'lame') { this.scie += dt * 7.5; b = Math.sin(this.scie) > 0 ? POSES.scie1 : POSES.scie0; } else if (!b && (this.objet === 'scalpel' || this.objet === 'cle')) b = POSES.scalpel;
    if (court) { const k = Math.sin(J.bob * .5); if (!a) { a = this.melange('mG', POSES.course0, POSES.course1, .5 + .5 * k); } if (!b) b = this.melange('mD', POSES.course0, POSES.course1, .5 - .5 * k); }
    if (!a && bl && libre && !J.cache) { a = POSES.blesse; } if (bl) tr = a === POSES.blesse ? 1 : .55; if (F.cachettes.retient) tra = .35;
    a = a || POSES.range; b = b || POSES.range; this.G.cible(a); this.D.cible(b);
    // la main va vraiment toucher ce qu'elle vise : on la rapproche du point, sans dépasser la longueur du bras
    if (pt) { const q = (this.tq ||= new V()).copy(pt).applyMatrix4(F.cam.matrixWorldInverse); if (q.z < -.12) for (const [B, nom] of [[this.G, g], [this.D, d]]) if (nom) { const l = q.length(), m = Math.min(l, .58) / l; q.multiplyScalar(m); B.cp.x += (lim(q.x, -.30, .30) - B.cp.x) * .55; B.cp.y += (lim(q.y - .10, -.36, .02) - B.cp.y) * .5; } }
    // balancement des pas et souffle : les mains suivent le corps, un peu en retard
    const v = Math.min(1, (J.vit || 0) / 2.4), h = J.bob * .5; for (const B of [this.G, this.D]) { B.cp.x += Math.sin(h) * .006 * v; B.cp.y += -Math.abs(Math.cos(h)) * .008 * v + Math.sin(F.t * 1.4) * .0025; } this.lx = (this.lx ?? J.lacet) + (J.lacet - (this.lx ?? J.lacet)) * Math.min(1, dt * 12); const re = lim(J.lacet - this.lx, -.3, .3); this.G.cp.x += re * .16; this.D.cp.x += re * .16;
    if (this.fixe.D?.tourne) { const t = F.t * 9; this.D.cp.y += Math.sin(t) * .045; this.D.cp.z += Math.cos(t) * .045; } if (this.fixe.G?.secoue) { const k = this.fixe.G.secoue; for (const B of [this.G, this.D]) { B.cp.x += Math.sin(F.t * 53) * .012 * k; B.cp.z += Math.sin(F.t * 37) * .014 * k; } }
    this.sale(); this.G.maj(dt, true, tr + tra); this.D.maj(dt, true, bl ? .25 : tra * .7);
    // les objets suivent la main droite
    for (const [n, o, oui] of [['s', this.scalpel, this.objet === 'scalpel' || this.objet === 'lame'], ['c', this.cle, this.objet === 'cle'], ['r', this.rouleau, this.kSoin > 0]]) { o.visible = oui && this.D.vue && !this.app.D; if (o.visible) { o.matrixAutoUpdate = false; o.matrix.copy(this.D.B[2]); o.matrixWorldNeedsUpdate = true; } }
  }
  melange(cle, a, b, k) { const o = (this[cle] ||= { p: [0, 0, 0], f: [0, 0, 0], n: [0, 0, 0] }); for (const x of ['p', 'f', 'n']) for (let i = 0; i < 3; i++) o[x][i] = a[x][i] + (b[x][i] - a[x][i]) * k; o.d = a.d; o.t = a.t; o.c = a.c; o.v = 20; return o; }
}
