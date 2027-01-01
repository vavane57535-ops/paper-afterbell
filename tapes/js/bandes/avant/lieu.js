// La forêt et la façade de l'introduction, servies comme un « Lieu » aux cassettes qui s'y passent.
import * as THREE from 'three';
import { construitAvant } from './decor.js';
import { chargeObjets } from '../../noyau/objets.js';
export class LieuForet {
  constructor(A, cam) { Object.assign(this, { A, cam, espace: A.espace, portes: {}, abris: [], lampes: {}, sur: A.sur, pres: A.pres, L: A.L, long: A.long, majs: [] }); A.cendres.scale.setScalar(.0001); }
  pt(x, y, z) { const o = new THREE.Object3D(); o.position.set(x, y, z); this.A.scene.add(o); o.updateMatrixWorld(); return o; }
  // point du chemin à la distance s du départ, décalé de d vers la droite
  ecart(s, d) { const q = this.sur(s); return { ...q, x: q.x - q.dz * d, z: q.z + q.dx * d }; }
  remet() { this.A.lune0 = true; for (const n of ['grille', 'grille_b']) { const p = this.A.portes[n]; if (p) { p.a = p.cible = n === 'grille' ? 1.3 : 1.3; p.pose(); } } this.A.lanterne.allume(0); this.A.fond = 1; for (const y of this.A.yeux) y.k = 0; }
  maj(dt) { this.A.maj(dt, this.cam); this.A.majPortes(dt); this.A.pieces(); for (const m of this.majs) m(dt); }
  acoustique() { return { zones: { dehors: { t: 14, dur: .12 }, hall: { t: 10, dur: .85 } }, passages: [] }; }
  libere() { this.A.libere(); }
}
export async function creeForet({ scene, lum, cam, rendu, base }) { await chargeObjets(base); return new LieuForet(await construitAvant({ scene, lum, rendu, base, nuit: true }), cam); }
