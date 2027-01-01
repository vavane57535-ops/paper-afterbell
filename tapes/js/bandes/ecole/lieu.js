// L'école commune, servie comme un « Lieu » (noyau/lieu.js) : mêmes portes, cachettes, lampes et meubles pour les cassettes qui s'y passent.
// const A = await creeEcole({ scene, lum, base, pieces, murees, etat }) ; A.meuble(…) ; A.affiche(…) ; A.fini() ; A.niveau('boucle_s', .5) ; A.nerf('boucle_s', .6) ; A.ambiance({ … })
import * as THREE from 'three';
import { Lieu, lim } from '../../noyau/lieu.js';
import { Forme } from '../../noyau/geo.js';
import { construitEcoleCommune, PIECES, OUVERTURES, REPERES } from './index.js';
import { chargeObjets } from '../../noyau/objets.js';
export { PIECES, REPERES };
const V = THREE.Vector3;
// une ou deux feuilles de porte, vues comme une seule
class PorteE {
  constructor(A, id, p) { const t = this.ouv = p.ouv; Object.assign(this, { A, nom: id, L: p.autre ? [p, p.autre] : [p], axe: t.axe === 'x' ? 'z' : 'x', pos: t.pos, c: t.c, l: t.l, h: t.h, genre: 'ecole', verrou: null, casse: false, max: p.max }); this.b = this.L.length > 1 ? this.L.map(q => q.b) : p.b; this.obj = A.pt(t.axe === 'x' ? t.pos : t.c, 1.1, t.axe === 'x' ? t.c : t.pos); for (const a of A.espace.passages) if (a.porte === p) { a.porteC = this; a.ouvert = () => !this.verrou; } }
  get k() { return this.casse ? 1 : this.L[0].a / this.max; } get cible() { return this.L[0].cible > 0 ? 1 : 0; } get ouverte() { return !this.casse && this.k > .5; } get fermee() { return !this.casse && this.k < .03 && !this.cible; }
  cote(p) { return (this.axe === 'z' ? p.x : p.z) > this.pos ? 1 : -1; }
  ouvre(v = 2.2) { for (const q of this.L) q.ouvre(v, this.max); } ferme(v = 2) { for (const q of this.L) q.ferme(v); }
  arrache(cote) { this.casse = true; this.chute = { t: 0, cote }; for (const q of this.L) { q.casse = true; q.b.actif = false; if (q.b2) q.b2.actif = false; } }
  remet(v = null) { this.verrou = v; this.casse = false; this.chute = null; this.lui = null; this.claquee = false; this.fixe_ = false; for (const q of this.L) { q.casse = false; q.a = q.cible = 0; q.b.actif = true; if (q.b2) q.b2.actif = true; q.g.rotation.set(0, 0, 0); q.g.position.y = q.y; q.g.visible = true; q.pose(); } }
  grandOuvert() { for (const q of this.L) { q.a = q.cible = this.max; q.pose(); } }
  maj(dt, gene) { const C = this.chute; if (C && C.t < 1) { C.t = Math.min(1, C.t + dt * 2.2); for (const q of this.L) { q.g.rotation.order = 'YXZ'; const s = (this.axe === 'z' ? 1 : 1) * C.cote * (Math.cos(q.dir) + Math.sin(q.dir) > 0 ? 1 : -1); q.g.rotation.x = -s * C.t * C.t * 1.5 * (this.axe === 'z' ? -1 : 1); q.g.position.y = q.y + .04 * C.t; q.g.updateMatrixWorld(true); } } if (this.casse) return null; let r = null; for (const q of this.L) r = q.maj(dt, gene) || r; return r; }
}
export class LieuEcole extends Lieu {
  f(x, z) { const k = this.ou(x, z); return this.formesE[k] ||= new Forme(); }
  ou(x, z) { const n = this.espace.piece(x, z, 0); return this.B.groupes[n] ? n : 'cour'; }
  dans(x, z) { const n = this.espace.piece(x, z, 0), p = PIECES[n]; return p ? { nom: n, h: p.h, f: this.f(x, z) } : { nom: n, h: 12, f: this.divers }; }
  groupe(x, z) { return this.B.groupes[this.ou(x, z)] || this.scene; }
  fini() { for (const k in this.formesE) if (this.formesE[k].n) { const m = this.formesE[k].mesh(this.M); (this.B.groupes[k] || this.scene).add(m); m.updateMatrixWorld(true); } this.formesE = {}; if (this.divers.n) this.pose(this.divers); this.espace.range(); this.espace.grille(...(this.etendue || [-37, -67, 40, 17.5]), .2, .27); return this; }
  niveau(p, k) { for (const n of [].concat(p)) for (const q of this.B.lampes[n] || []) q.niveau = k; } nerfs(p, k) { for (const n of [].concat(p)) for (const q of this.B.lampes[n] || []) q.nerf = k; } tout(k) { for (const n in this.B.lampes) this.niveau(n, k); } lampesDe(p) { return this.B.lampes[p] || []; }
  couleur(p, c) { const q0 = new THREE.Color(c); for (const n of [].concat(p)) for (const q of this.B.lampes[n] || []) { q.c0 ||= q.l.couleur.clone(); q.l.couleur.copy(q0); q.m.u.uTeinte.value.copy(q0); } }
  ambiance(T, k = 1) { this.amb_ = [T, k]; }
  pieces() { }
  remet() { for (const n in this.portes) this.portes[n].remet(this.portes[n].v0 || null); for (const q of this.B.toutes) { q.niveau = 1; q.nerf = 0; if (q.c0) { q.l.couleur.copy(q.c0); q.m.u.uTeinte.value.set('#ffffff'); } } for (const l of Object.values(this.lampes)) { l.k = l.vu = 1; l.nerf0 = undefined; l.couleur.set(l.c0); } }
  maj(dt, J) {
    this.t = (this.t || 0) + dt; const gene = q => { if (!J || q.cible > q.a) return false; const x = J.p.x - q.b.c[0], z = J.p.z - q.b.c[2], a = x * q.b.co - z * q.b.si, b = x * q.b.si + z * q.b.co; return Math.abs(a) < q.b.h[0] + J.r && Math.abs(b) < q.b.h[2] + J.r - .02; };
    for (const n in this.portes) { const P = this.portes[n], r = P.maj(dt, gene); if (r) { this.lum.bouge(P.obj.position, 1.2); if (r === 'ferme') this.surFerme?.(P); } } for (const l of Object.values(this.lampes)) { const n = l.nerf0 ?? l.nerf, t = this.t + l.ph; let q = l.k; if (n) { const s = Math.sin(t * 31) * Math.sin(t * 7.3) + .35 * Math.sin(t * 53); q *= s > 1.05 - n ? .15 : 1 - .08 * n * Math.sin(t * 19); } l.vu = q; l.force = l.f0 * q; l.allumee = q > .01; if (l.tube) l.tube.material.u.uEmis.value = 2.2 * q + .01; }
    this.B.maj(dt, this.cam); this.B.ambiante(...(this.amb_ || [])); for (const m of this.majs) m(dt);
  }
  acoustique() { const Z = { dehors: { t: 14, dur: .15 }, cour: { t: 14, dur: .15 }, patio: { t: 9, dur: .3 } }, P = []; for (const k in PIECES) { const b = PIECES[k].b; Z[k] = { t: Math.sqrt((b[2] - b[0]) * (b[3] - b[1])), dur: k === 'gym' || k.startsWith('boucle') || k === 'hall' ? .8 : .45 }; } for (const t of OUVERTURES) { const p = this.portes[t.id]; P.push({ a: t.a, b: t.b, x: t.axe === 'x' ? t.pos : t.c, z: t.axe === 'x' ? t.c : t.pos, y: t.y + 1.2, passe: () => p ? p.casse || p.k > .25 ? { g: .9, lp: 11000 } : { g: .30, lp: 1000 } : t.type === 'fenetre' ? { g: .14, lp: 900 } : { g: .95, lp: 13000 } }); } return { zones: Z, passages: P }; }
  libere() { this.B.libere(); super.libere(); }
}
const TITRES = { casier: 'Un casier', armoire: 'Une armoire', table: 'Sous la nappe' }, H = { casier: [.24, .9, .14], armoire: [.5, .95, .14], table: [.6, .35, .2] };
export async function creeEcole({ scene, lum, cam, base, etat = 'bal', graine, etendue, ...o }) {
  const A = new LieuEcole({ scene, lum, graine }); A.cam = cam; A.etendue = etendue; A.formesE = {}; await chargeObjets(base); const B = A.B = await construitEcoleCommune({ scene, lum, espace: A.espace, etat, base, ...o }); const E = A.espace, piece = E.piece.bind(E); E.piece = (x, z, y) => piece(x, z, y === undefined ? y : Math.max(0, y));
  for (const id in B.portes) { const p = B.portes[id]; if (!id.endsWith('_b')) A.portes[id] = new PorteE(A, id, p); }
  for (const c of B.cachettes) { const r = c.ry * Math.PI / 180, sx = Math.sin(r), sz = Math.cos(r), [x, z] = c.p, T = c.type; const a = { nom: c.id, genre: T === 'casier' ? 'casiers' : T === 'table' ? 'bache' : 'armoire', titre: c.titre || TITRES[T], o: A.pt(x + sx * (T === 'table' ? .4 : .24), T === 'table' ? .42 : 1.0, z + sz * (T === 'table' ? .4 : .24)), h: H[T], p: new V(x, 0, z), sortie: new V(c.sortie[0], 0, c.sortie[1]), lacet: Math.atan2(-sx, -sz), y: T === 'table' ? .62 : 1.42, salle: c.piece, battant: c.porte }; a.o.rotation.y = r; a.o.updateMatrixWorld(); A.abris.push(a); }
  return A;
}
