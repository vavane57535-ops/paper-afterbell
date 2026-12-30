// Porte réutilisable : panneau épais, poignée, verrou facultatif, obstacle qui tourne avec elle.
// « Fermer doucement » et « Claquer » sont deux gestes différents : la vitesse et le bruit ne sont pas les mêmes.
import * as THREE from 'three';
import { Forme } from './geo.js';
import { papier } from './papier.js';

export class Porte {
  /* o : { nom, x, z (gond), y : sol, dessin : f(forme, porte) pour un panneau particulier, dir : angle du panneau fermé (0 = vers +x), sens : ±1, l, h, col, verrou : null | 'libre' | 'mis' | 'vide', ajoure, jeu, dehors } */
  constructor(scene, espace, o) {
    Object.assign(this, { l: .9, h: 2.04, sens: 1, dir: 0, max: 1.75, verrou: null, calee: null, y: 0, ...o }); this.a = 0; this.cible = 0; this.vit = 2; this.g = new THREE.Group(); this.g.position.set(o.x, this.y, o.z); scene.add(this.g); this.espace = espace;
    const f = new Forme(), l = this.l, h = this.h, c = o.col || '#b9b5ab', e = .05, b = '#8f8a80'; if (!o.dessin) f.boite([l / 2, h / 2, 0], [l - .02, h - .02, e], 'bois', c, { fil: 1, b: .006 });
    if (o.dessin) o.dessin(f, this); else if (o.ajoure) for (let i = 0; i < 17; i++) for (const s of [-1, 1]) f.boite([l / 2, .35 + i * .09, s * .028], [l - .22, .055, .014], 'bois', b, { fil: 0, r: [s * 18, 0, 0], b: .003 });
    else for (const s of [-1, 1]) { f.boite([l / 2, h * .73, s * .027], [l - .26, h * .40, .012], 'bois', b, { fil: 1 }); f.boite([l / 2, h * .27, s * .027], [l - .26, h * .38, .012], 'bois', b, { fil: 1 }); f.boite([l / 2, h * .73, s * .030], [l - .34, h * .40 - .08, .012], 'bois', c, { fil: 1 }); f.boite([l / 2, h * .27, s * .030], [l - .34, h * .38 - .08, .012], 'bois', c, { fil: 1 }); }
    for (const y of [.25, h / 2, h - .25]) f.cyl([0, y - .05, .02], [0, y + .05, .02], .012, .012, 'metal', '#6c6a68', { n: 8 }); this.m = f.mesh(papier()); this.g.add(this.m);
    this.poignee = new THREE.Group(); this.poignee.position.set(l - .085, 1.02, 0); this.g.add(this.poignee); const p = new Forme(); for (const s of [-1, 1]) { p.boite([0, 0, s * .030], [.045, .17, .012], 'metal', '#5f5d5c'); p.cyl([0, .02, s * .03], [0, .02, s * .075], .010, .010, 'metal', '#77736d', { n: 8 }); p.tube([[0, .02, s * .072], [-.05, .02, s * .076], [-.115, .014, s * .074]], .0105, 'metal', '#77736d', { n: 8 }); } this.mp = p.mesh(papier()); this.poignee.add(this.mp);
    if (o.verrou) { this.pv = new THREE.Group(); this.pv.position.set(l - .12, 1.30, -(o.dedans ?? 1) * -.045); this.g.add(this.pv); const s = o.dedans ?? 1, q = new Forme(); q.boite([0, 0, s * -.008], [.12, .075, .016], 'metal', '#4c4a49'); this.pv.add(this.mv0 = q.mesh(papier())); this.barre = new THREE.Group(); this.pv.add(this.barre); const r = new Forme(); r.cyl([-.05, 0, s * .012], [.075, 0, s * .012], .011, .011, 'metal', '#8b867d', { n: 10 }); r.boite([-.005, 0, s * .034], [.020, .062, .016], 'metal', '#a59f94', { b: .005 }); r.boule([-.005, .034, s * .036], .014, 'metal', '#b8b1a4', { n: 8 }); this.barre.add(this.mv = r.mesh(papier())); }
    this.b = espace.boite({ c: [0, this.y + h / 2, 0], h: [l / 2, h / 2, .03], corps: true, vue: !o.ajoure && !o.vitre, mobile: true, son: 'porte', porte: this }); if (o.vitre) this.b2 = espace.boite({ c: [0, this.y + o.vitre / 2, 0], h: [l / 2, o.vitre / 2, .03], corps: false, vue: true, mobile: true, son: 'porte' }); this.pose(); // vitre : hauteur où commence le carreau, on voit au travers
  }
  get ouverte() { return this.a > .12; }
  get grande() { return this.a > 1.0; }
  get fermee() { return this.a < .02 && this.cible === 0; }
  get bloquee() { return this.verrou === 'mis' || !!this.calee; }
  // côté vers lequel elle s'ouvre (là où une chaise peut la caler), et de quel côté se trouve un point
  get vers() { const r = this.dir + this.sens * Math.PI / 2; return { x: Math.cos(r), z: -Math.sin(r) }; }
  cote(p) { const n = this.vers; return (p.x - this.x) * n.x + (p.z - this.z) * n.z > 0 ? 1 : -1; }
  // vecteur du milieu du passage
  milieu(o = new THREE.Vector3()) { return o.set(this.x + Math.cos(this.dir) * this.l / 2, this.y + 1, this.z - Math.sin(this.dir) * this.l / 2); }
  pose() { const r = this.dir + this.a * this.sens; this.g.rotation.y = r; const l = this.l / 2; this.b.c[0] = this.x + Math.cos(r) * l; this.b.c[2] = this.z - Math.sin(r) * l; this.espace.tourne(this.b, r); if (this.b2) { this.b2.c[0] = this.b.c[0]; this.b2.c[2] = this.b.c[2]; this.espace.tourne(this.b2, r); } this.g.updateMatrixWorld(true); }
  ouvre(vit = 2.2, a = this.max) { this.cible = a; this.vit = vit; this.fait = null; }
  ferme(vit = 1.5) { this.cible = 0; this.vit = vit; }
  // renvoie 'ferme' à l'instant où elle se referme ; gene(b) dit si un corps est dans le passage
  maj(dt, gene) {
    if (this.barre) { const c = this.verrou === 'mis' || this.verrou === 'vide' ? 1 : 0; this.vb = (this.vb ?? c) + (c - (this.vb ?? c)) * Math.min(1, dt * 14); this.barre.position.x = this.vb * .045; if (!this.main) this.barre.rotation.x += ((c ? 0 : -1.1) - this.barre.rotation.x) * Math.min(1, dt * 14); }
    this.ph = Math.max(0, (this.ph || 0) - dt); this.poignee.rotation.z = Math.sin(Math.min(1, this.ph * 3) * Math.PI) * -.0; this.mp.rotation.z = this.ph > 0 ? .45 * Math.min(1, this.ph * 4) : 0;
    if (this.a === this.cible) return null; const s = Math.sign(this.cible - this.a), a0 = this.a; let v = this.vit; if (this.vit < 5) v *= .35 + .65 * Math.min(1, Math.abs(this.cible - this.a) * 2.2); this.a += s * v * dt; if (s * (this.a - this.cible) >= 0) this.a = this.cible; this.pose(); if (gene?.(this)) { this.a = a0; this.pose(); return null; } return this.a === 0 ? 'ferme' : this.a === this.cible ? 'ouvre' : 'bouge';
  }
  remue(t = .35) { this.ph = t; }
}
