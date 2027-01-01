// Porte de métal qui rentre dans le mur : verrou, voyant, et un panneau que l'on peut arracher.
import * as THREE from 'three';
import { Forme } from './geo.js';
import { papier } from './papier.js';
const V = THREE.Vector3, PI = Math.PI, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, HP = 2.95;

// une porte de métal qui rentre dans le mur
export class Coulisse {
  constructor(scene, E, [nom, axe, pos, c, l, sens]) {
    Object.assign(this, { nom, axe, pos, c, l, sens, k: 0, cible: 0, v: 1.6, verrou: null, casse: false }); const f = new Forme(), g = this.g = new THREE.Group(); f.boite([0, HP / 2, 0], [l + .06, HP, .07], 'metal_peint', '#6f7480', { b: .01 }); for (const s of [-1, 1]) { f.boite([0, HP * .72, s * .042], [l - .22, HP * .34, .014], 'metal', '#5d626d', { b: .006 }); f.boite([0, .5, s * .042], [l - .22, .62, .014], 'metal', '#5d626d', { b: .006 }); f.boite([-sens * (l / 2 - .13), 1.12, s * .055], [.05, .34, .035], 'metal', '#b9bcc4', { b: .01 }); for (let i = 0; i < 5; i++) f.boite([-l / 2 + .15 + i * (l - .3) / 4, .13, s * .044], [.10, .13, .01], 'uni', i % 2 ? '#26262c' : '#8f7a2c', { b: 0, r: [0, 0, 28] }); }
    this.m = f.mesh(papier()); g.add(this.m); if (axe === 'z') g.rotation.y = PI / 2; const e = new Forme(); for (const s of [-1, 1]) e.boite([-sens * (l / 2 + .30), 1.38, s * .115], [.13, .20, .03], 'plastique', '#33343c', { b: .01 }); this.lecteur = e.mesh(papier()); this.voyant = []; const w = new Forme(); for (const s of [-1, 1]) w.boule([-sens * (l / 2 + .30), 1.40, s * .134], [.035, .035, .012], 'uni', '#ffffff', { n: 10, lueur: 1 }); this.voy = w.mesh(papier({ garde: 1, emis: 1.6 })); this.fixe = new THREE.Group(); this.fixe.add(this.lecteur, this.voy); if (axe === 'z') this.fixe.rotation.y = PI / 2; this.fixe.position.set(axe === 'z' ? pos : c, 0, axe === 'z' ? c : pos); scene.add(g, this.fixe);
    this.b = E.boite({ c: [0, HP / 2, 0], h: axe === 'z' ? [.05, HP / 2, l / 2] : [l / 2, HP / 2, .05], mobile: true, son: 'porte', porte: this }); this.pose(); this.obj = new THREE.Object3D(); this.obj.position.set(axe === 'z' ? pos : c, 1.2, axe === 'z' ? c : pos); scene.add(this.obj); this.obj.updateMatrixWorld();
    const d = .2; E.passages.push({ nom, r: axe === 'z' ? [pos - d, c - l / 2, pos + d, c + l / 2] : [c - l / 2, pos - d, c + l / 2, pos + d], ouvert: () => !this.verrou, porteC: this });
  }
  get ouverte() { return this.k > .6; } get fermee() { return this.k < .03 && !this.cible; }
  milieu(o = new V()) { return o.copy(this.obj.position); }
  cote(p) { return (this.axe === 'z' ? p.x : p.z) > this.pos ? 1 : -1; }
  pose() { const q = this.c + this.sens * (this.axe === 'z' ? 1 : 1) * this.k * (this.l + .02), z = this.axe === 'z'; this.g.position.set(z ? this.pos : q, 0, z ? q : this.pos); this.b.c[0] = z ? this.pos : q; this.b.c[2] = z ? q : this.pos; this.b.actif = !this.casse && this.k < .97; }
  ouvre(v = 1.6) { this.cible = 1; this.v = v; } ferme(v = 1.6) { this.cible = 0; this.v = v; }
  remet(verrou = null) { Object.assign(this, { k: 0, cible: 0, verrou, casse: false }); this.g.rotation.set(0, this.axe === 'z' ? PI / 2 : 0, 0); this.pose(); }
  // il l'arrache : le panneau tombe, on ne la refermera plus
  arrache(cote) { this.casse = true; this.k = 1; this.pose(); const z = this.axe === 'z'; this.chute = { t: 0, cote }; this.g.position.set(z ? this.pos + cote * .35 : this.c, 0, z ? this.c : this.pos + cote * .35); this.b.actif = false; }
  maj(dt) {
    this.voy.material.u.uTeinte.value.set(this.casse ? '#201010' : this.verrou ? '#ff3b30' : '#46e07c'); if (this.chute && this.chute.t < 1) { const C = this.chute; C.t = Math.min(1, C.t + dt * 1.9); const a = C.t * C.t * PI * .485 * C.cote; this.g.rotation.order = 'YXZ'; this.g.rotation.x = a; this.g.position.y = .06 * C.t; } if (this.casse) return null; if (this.k === this.cible) return null; const s = Math.sign(this.cible - this.k); this.k = lim(this.k + s * dt * this.v); if (s * (this.k - this.cible) >= 0) this.k = this.cible; this.pose(); return this.k === this.cible ? this.k ? 'ouvre' : 'ferme' : 'bouge';
  }
}
