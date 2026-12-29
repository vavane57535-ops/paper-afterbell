// Les lampes de la maison : ampoule, interrupteur, couleur chaude, et la lumière diffuse qu'elles donnent à chaque pièce.
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { objet } from '../../noyau/objets.js';
import { papier } from '../../noyau/papier.js';
import { Lampe, commun } from '../../noyau/lumiere.js';
import { PIECES, H } from './plan.js';
const CH = '#ffdcae', BL = '#dfe4ea';
/* p : ampoule ; amb : part donnée à la pièce ; inter : interrupteur mural [x, y, z, angle] ou null (on clique sur la lampe) */
export const LAMPES = {
  cuisine:   { piece: 'cuisine', p: [-.5, 1.93, -2.45], force: 1.35, portee: 9, amb: .040, inter: [-2.52, 1.25, -1.28, 90], titre: 'la cuisine', allumee: true },
  sejour:    { piece: 'sejour', p: [-5.55, 1.48, 1.25], force: 1.05, portee: 8.5, amb: .030, sol: [-5.55, 0, 1.25], titre: 'le lampadaire', allumee: true },
  bureau:    { piece: 'bureau', p: [-5.0, 1.12, -4.05], force: .8, portee: 6.5, amb: .028, pose: [-5.0, .76, -4.12], titre: 'la lampe du bureau', allumee: false },
  chambre:   { piece: 'chambre', p: [4.45, .86, 4.14], force: .6, portee: 6, amb: .024, pose: [4.45, .54, 4.15], titre: 'la lampe de chevet', allumee: false },
  buanderie: { piece: 'buanderie', p: [3.8, H - .19, -2.9], force: .85, portee: 7, amb: .032, plafond: [3.8, -2.9], couleur: BL, inter: [1.69, 1.25, -2.05, 90], titre: 'la buanderie', allumee: false },
  couloir:   { piece: 'couloir', p: [2.28, H - .19, 1.0], force: .7, portee: 7, amb: .026, plafond: [2.28, 1.0], couleur: BL, inter: [1.69, 1.25, 3.02, 90], titre: 'le couloir', allumee: false },
};
export function construitLampes(scene, lum) {
  const L = {}; for (const [n, o] of Object.entries(LAMPES)) {
    const g = new THREE.Group(); scene.add(g); const f = new Forme(), a = new Forme(), corps = papier(), abat = papier({ emis: 0, garde: .9 });
    if (o.sol) { const [x, , z] = o.sol; f.cyl([x, 0, z], [x, .03, z], .16, .15, 'metal', '#3b3a40', { n: 16 }); f.cyl([x, .03, z], [x, 1.35, z], .013, .013, 'metal', '#55535a', { n: 8 }); a.tour([x, 1.32, z], [[.21, 0], [.13, .32]], 'tissu', '#e9d9ba', { lueur: 1, n: 20 }); }
    if (o.pose) { const [x, y, z] = o.pose; f.tour([x, y, z], [[0, 0], [.075, 0], [.08, .02], [.03, .05], [.018, .12], [.018, .24]], 'faience', '#6f6d73', { n: 14 }); a.tour([x, y + .20, z], [[.135, 0], [.075, .20]], 'tissu', '#e9d9ba', { lueur: 1, n: 18 }); }
    if (o.plafond) { const [x, z] = o.plafond; f.cyl([x, H, z], [x, H - .04, z], .17, .17, 'metal', '#6d6c72', { n: 18 }); a.tour([x, H - .13, z], [[0, 0], [.10, .015], [.145, .05], [.155, .09]], 'uni', '#eceef0', { lueur: 1, n: 18 }); }
    if (n === 'cuisine') { const [x, y, z] = o.p; f.cyl([x, H, z], [x, H - .03, z], .05, .05, 'metal', '#4c4a50', { n: 12 }); f.cyl([x, H, z], [x, y + .13, z], .006, .006, 'uni', '#2b2a30', { n: 5 }); f.tour([x, y - .01, z], [[.20, 0], [.19, .012], [.055, .13], [.03, .17]], 'metal', '#8d5f4a', { n: 22 }); a.boule([x, y + .01, z], .05, 'uni', '#fff0d2', { lueur: 1, n: 10 }); }
    const m = f.n && f.mesh(corps), ma = a.mesh(abat); if (m) g.add(m); ma.userData.sansOmbre = 1; g.add(ma); if (!o.plafond) m && (m.userData.sansOmbre = 1);
    const l = lum.ajoute({ nom: n, type: 'point', p: new THREE.Vector3(...o.p), couleur: new THREE.Color(o.couleur || CH), force: o.force, portee: o.portee, allumee: false, niveau: 0 }); let bouton = null;
    if (o.inter) { const [x, y, z, r] = o.inter, q = new Forme(); bouton = new THREE.Group(); bouton.position.set(x, y, z); bouton.rotation.y = r * Math.PI / 180; q.boite([0, 0, .006], [.085, .085, .014], 'plastique', '#d5d3cc', { b: .006 }); bouton.add(q.mesh(papier())); const t = new Forme(); t.boite([0, 0, .018], [.034, .046, .016], 'plastique', '#b9b7af', { b: .004 }); bouton.levier = t.mesh(papier()); bouton.add(bouton.levier); scene.add(bouton); }
    L[n] = { nom: n, ...o, g, lampe: l, abat: ma, bouton, actif: o.allumee, scint: 0, clic: 0 };
  }
  return L;
}
// état du soir : courant présent ou non ; renvoie les niveaux de lumière diffuse par pièce
const VOISINS = { cuisine: ['sejour', .30], sejour: ['cuisine', .25], couloir: ['buanderie', .3], buanderie: ['couloir', .3], bureau: ['sejour', .10] };
export function majLampes(L, dt, courant, base, extra = {}) {
  const A = {}, te = extra.tension ?? 1; for (const p of PIECES) A[p.nom] = new THREE.Color(base.r, base.g, base.b);
  for (const n in L) { const o = L[n], v = o.actif && courant ? 1 : 0; o.niv = (o.niv ?? v) + (v - (o.niv ?? v)) * Math.min(1, dt * (v ? 9 : 16)); let k = o.niv; if (o.scint > 0) { o.scint -= dt; k *= Math.random() < .4 ? .25 : 1; } k *= te; o.lampe.niveau = k; o.lampe.allumee = k > .01; o.abat.material.u.uEmis.value = .04 + 1.15 * k; if (o.bouton) o.bouton.levier.rotation.x = o.actif ? -.28 : .28; const c = o.lampe.couleur, a = A[o.piece], q = o.amb * k; a.r += c.r * q; a.g += c.g * q; a.b += c.b * q; const w = VOISINS[o.piece]; if (w) { const b = A[w[0]], z = q * w[1]; b.r += c.r * z; b.g += c.g * z; b.b += c.b * z; } }
  for (const n in extra) if (A[n]) { A[n].r += extra[n][0]; A[n].g += extra[n][1]; A[n].b += extra[n][2]; }
  PIECES.forEach((p, i) => { commun.uPieces.value[i].set(p.x0, p.z0, p.x1, p.z1); const a = A[p.nom]; commun.uPAmb.value[i].set(a.r, a.g, a.b, 1); }); return A;
}
