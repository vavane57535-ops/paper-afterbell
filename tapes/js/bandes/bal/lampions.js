// LES LAMPIONS s'allument autour d'Alice, chacun avec un petit retard : la couleur de la fête devient l'avertissement. LES VEILLEUSES baissent d'un cran par nombre du compte, et ne servent qu'à cela.
//   F.D.lampions(p | null, r = 9)  F.D.lampionPres(p) → bool  F.D.veilleuses(k)
// Un lampion n'est pas une lampe : c'est du papier qui brille (sommets « lueur »). Trois lampes seulement passent de l'un à l'autre, vers les plus proches de la caméra.
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { PIECES } from '../ecole/plan.js';
import { hasard, lim } from '../ecole/outil.js';
const V = THREE.Vector3, PI = Math.PI, COUL = ['#ff8a2e', '#a45cff', '#ffc84a', '#ff5f8e', '#ff8a2e', '#7fd07a'], RAYON_OMBRE = 3.4;
// pièce, [x, z]…, hauteur du centre ; dans les couloirs, une rangée dans l'axe
const rang = (a, b, n, f) => Array.from({ length: n }, (_, i) => f(a + (b - a) * (i + .5) / n));
const OU = {
  boucle_n: [...rang(-16.4, 18, 12, x => [x, -30.4 + (Math.round(x) % 2 ? .5 : -.5)]), [-16.9, -31.75, 2.72, 'alice']], boucle_s: rang(-18, 18, 12, x => [x, -12.8 + (Math.round(x) % 2 ? .5 : -.5)]), boucle_o: rang(-27.6, -15.6, 5, z => [-16.8, z]), boucle_e: rang(-27.6, -15.6, 5, z => [16.8, z]), couloir_alice: rang(-48, -34, 4, z => [-16.9, z]),
  hall: [[-3.6, -3.2, 3.6], [3.6, -3.2, 3.5], [-1.2, -6.6, 3.9], [1.6, -7.4, 3.6]], gym: [[2.2, -44.4, 4.5], [9.9, -36.6, 4.6], [2.4, -36.9, 4.9], [10, -44.6, 4.7], [13.3, -40.6, 4.4], [6, -46, 4.5], [6, -35.2, 4.6]], cantine: [[21.5, -23], [27.5, -23], [21.5, -28], [27.5, -28]], cuisine: [[22.5, -14.6], [27.5, -14.6]], biblio: [[4.4, -26.4], [11.4, -26.4], [4.4, -17.2], [11.4, -17.2]], classe: [[-21, -14], [-25, -18]], maths: [[-21, -29.6], [-25, -25]], musique: [[-12.6, -34.4], [-8, -38]], coulisses: [[-13, -43.2], [-8, -45]], reserve: [[19.4, -34], [22, -37]], infirmerie: [[17.4, -8.6]], direction: [[9.8, -9]], info: [[-10, -9]], toilettes: [[-15.6, -8.2]], alice: [[-17.6, -51.4], [-14.2, -56]] };
const VEIL = [['boucle_n', -13, -31.98, 's'], ['boucle_n', 1.3, -28.82, 'n'], ['boucle_n', 15.6, -31.98, 's'], ['boucle_s', -11.6, -11.22, 'n'], ['boucle_s', 4.1, -14.38, 's'], ['boucle_s', 15, -11.22, 'n'], ['boucle_o', -18.38, -20.6, 'e'], ['boucle_e', 18.38, -21.4, 'o'], ['hall', -6.88, -6, 'e'], ['couloir_alice', -15.32, -45, 'o'], ['infirmerie', 17.6, -10.88, 's'], ['cantine', 18.72, -27.4, 'e'], ['cuisine', 24.4, -17.42, 's'], ['reserve', 18.6, -32.32, 'n'], ['gym', -.2, -32.32, 'n'], ['gym', 15.88, -43, 'o'], ['toilettes', -17, -10.88, 's'], ['coulisses', -11.6, -41.32, 'n'], ['classe', -18.72, -18.4, 'o'], ['maths', -18.72, -27, 'o'], ['biblio', 1.12, -24, 'e'], ['musique', -10.2, -32.32, 'n'], ['direction', 12.4, -10.88, 's'], ['info', -8.2, -10.88, 's']], VERT = '#9fe8b8', NORD = { s: 0, n: 180, e: 90, o: -90 };

export class Lampions {
  static SONS = ['neon_meurt'];
  constructor(F) { this.F = F; this._t = 0; this._foyer = null; this._r = 9; this._v = 1; this._vk = 1; }
  monte() {
    const F = this.F, B = F.B, R = hasard(2027), mat = this._mat = papier(); mat.u.uEmis.value = 1.5; this._L = []; this._G = {}; let i = 0;
    for (const k in OU) { const f = new Forme(), H = PIECES[k].h, L = []; for (const [x, z, y = Math.min(H - .72, 3.0), nom] of OU[k]) { const r = k === 'gym' || k === 'hall' ? .23 + R() * .04 : .15 + R() * .025, c = nom ? '#ff8a2e' : COUL[i++ % COUL.length], n = 14, a = f.n; f.tour([x, y - r, z], Array.from({ length: 11 }, (_, j) => { const t = .16 + (PI - .32) * j / 10; return [Math.sin(PI - t) * r * (1 - (j % 2) * .04), r * .92 - Math.cos(t) * r * .92]; }), 'papier', c, { n }); const b = f.n; for (const s of [-1, 1]) f.cyl([x, y + s * r * .92 - .012, z], [x, y + s * r * .92 + .012, z], r * .17, r * .17, 'uni', '#1f1a24', { n: 10 }); f.cyl([x, y + r * .92, z], [x, k === 'gym' ? 6.28 : H - .01, z], .004, .004, 'tissu', '#1f1a24', { n: 4, bouts: false }); f.tube([[x, y - r * .92, z], [x + .008, y - r * 1.5, z], [x, y - r * 1.75, z + .006]], .006, 'tissu', '#d9487a', { n: 4 }); const q = { p: new V(x, y, z), k, a, b, c: new THREE.Color(c), n: 0, v: 0, ecrit: 0, retard: 0, nom, ph: R() * 6 }; L.push(q); this._L.push(q); }
      const m = f.mesh(mat); m.name = 'lampions'; m.userData.sansOmbre = 1; B.groupes[k].add(m); this._G[k] = { m, L, A: m.geometry.attributes.mat4x }; }
    this._porte = this._L.find(q => q.nom === 'alice'); this._la = [0, 1, 2].map(j => F.lum.ajoute({ nom: 'ecole_lampion_' + j, type: 'point', p: new V(0, -20, 0), couleur: new THREE.Color('#ff8a2e'), force: 1.5, portee: 5.6, niveau: 0, prio: 3, loin: 30, piece: 'gym', ombre: false }));
    // veilleuses : un petit bloc vert, haut sur le mur
    const mv = this._mv = papier(); mv.u.uEmis.value = 1; this._ve = VEIL.map(([k, x, z, n], j) => { const f = new Forme(), [nx, nz] = { s: [0, 1], n: [0, -1], e: [1, 0], o: [-1, 0] }[n]; f.la([x, 2.42, z], [0, NORD[n], 0], g => { g.boite([0, 0, .025], [.26, .11, .05], 'plastique', '#d8d6cf', { b: .008 }); g.boite([0, -.006, .054], [.22, .066, .012], 'plastique', VERT, { b: .004, lueur: 1 }); }); const m = f.mesh(mv); m.userData.sansOmbre = 1; B.groupes[k].add(m); return F.lum.ajoute({ nom: 'ecole_veilleuse_' + j, type: 'point', p: new V(x + nx * .34, 2.30, z + nz * .34), couleur: new THREE.Color('#8fdcae'), force: .74, portee: 7.4, niveau: 0, prio: 0, loin: 26, piece: k, ombre: false }); });
  }
  // allume autour de p ; à rappeler à chaque image avec la position d'Alice, ou une fois pour un point fixe. null : tout s'éteint
  lampions(p, r = 9) { this._foyer = p ? (this._pf ||= new V()).copy(p) : null; this._r = r; }
  lampionPres(p) { for (const q of this._L) if (q.v > .35 && (q.p.x - p.x) ** 2 + (q.p.z - p.z) ** 2 < RAYON_OMBRE ** 2 && Math.abs(q.p.y - p.y) < 6) return true; return false; }
  veilleuses(k) { this._v = lim(k); }
  regle() { }
  applique(e) { this._foyer = null; this._v = this._vk = 1; for (const q of this._L) { q.v = q.n = 0; q.retard = 0; } this._ecrit(true); }
  prend() { }
  _ecrit(tout) { const F = this.F; for (const k in this._G) { const g = this._G[k]; if (!tout && !F.B.groupes[k].visible) continue; let s = false; for (const q of g.L) { const e = Math.round(255 * q.v * (.90 + .10 * Math.sin(this._t * 5.1 + q.ph))); if (Math.abs(e - q.ecrit) < 4 && (e || !q.ecrit)) continue; q.ecrit = e; for (let i = q.a; i < q.b; i++) g.A.setY(i, g.A.normalized ? e / 255 : e); s = true; } if (s) g.A.needsUpdate = true; } }
  maj(dt, cam) {
    const F = this.F, f = this._foyer, r2 = this._r ** 2, fete = F.D.k ?? 0, avant = F.e.etape === 'couloir' || F.e.etape === 'bal'; this._t += dt;
    for (const q of this._L) { const d2 = f ? (q.p.x - f.x) ** 2 + (q.p.z - f.z) ** 2 : 1e9, oui = d2 < r2 || q.k === 'gym' && fete > .5 || q === this._porte && avant; if (oui !== !!q.n) { q.n = oui ? 1 : 0; q.retard = oui ? .05 + Math.sqrt(Math.min(d2, 900)) * .045 : .25 + (q.ph % 1) * .5; } if (q.retard > 0) { q.retard -= dt; continue; } if (q.v !== q.n) q.v = q.n ? Math.min(1, q.v + dt * 5) : Math.max(0, q.v - dt * 1.6); }
    this._ecrit(false); const c = cam?.position || F.joueur.p, U = F.B.utiles; const P = this._L.filter(q => q.v > .02 && U.has(q.k) && !(q.k === 'gym' && fete > .5)).sort((a, b) => a.p.distanceToSquared(c) - b.p.distanceToSquared(c)).slice(0, 3);
    // chaque lampe garde son lampion tant qu'il reste parmi les trois plus proches : pas de saut de lumière
    for (const l of this._la) if (!P.includes(l.q)) l.q = null; for (const q of P) if (!this._la.some(l => l.q === q)) { const l = this._la.find(l => !l.q); if (l) { l.q = q; l.p.copy(q.p); l.piece = q.k; l.couleur.copy(q.c); } } for (const l of this._la) l.niveau = l.q ? l.q.v * (.92 + .08 * Math.sin(this._t * 5.1 + l.q.ph)) : 0;
    this._vk += Math.sign(this._v - this._vk) * Math.min(Math.abs(this._v - this._vk), dt * 1.6); const n = lim(1 - fete * 1.6), k = this._vk; for (const l of this._ve) l.niveau = n * k; this._mv.u.uEmis.value = .12 + 1.5 * k * (.35 + .65 * n);
  }
  libere() { for (const l of [...this._la || [], ...this._ve || []]) this.F.lum.retire(l); this._mat?.dispose(); this._mv?.dispose(); }
}
