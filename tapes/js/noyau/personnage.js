// Personnage dans une scène : modèle animé, marche le long d'un chemin, regard, lumière de la pièce. Aucun comportement ici.
import * as THREE from 'three';
import { Perso } from './perso.js';
import { Biblio } from './anim.js';
import { commun } from './lumiere.js';
const ang = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; }, V = THREE.Vector3;
let bib; export const animations = async (base = 'res/') => bib ||= new Biblio(await (await fetch(base + 'anims.bin')).arrayBuffer());

export class Personnage {
  constructor(scene, espace, lum, o) { Object.assign(this, { nom: o.nom, scene, espace, lum, ech: o.ech || 1.1, p: new V(), v: new V(), r: .24, H: 1.65, ry: 0, chemin: null, vit: 0, vmax: 1.3, allure: o.allure || 'normal', regard: null, visible: true, visage: 'calme', prets: [], ...o.etat }); this.modele = o.modele || o.nom; this.base = o.base || 'res/'; this.q = new V(); }
  async charge() { const b = await animations(this.base); this.perso = await Perso.charge(this.modele, b, { base: this.base + 'perso/', res: 384 }); const P = this.perso; P.racine.scale.setScalar(this.ech); P.anim.surPas = (c, v) => this.surPas?.(c, v); this.scene.add(P.racine); P.racine.visible = this.visible; P.racine.position.copy(this.p); P.humeur(this.visage); this.lx = -999; return this; }
  place(x, z, ry = this.ry) { this.p.set(x, this.espace.hauteur(x, z), z); this.ry = this.rb = ry; this.chemin = null; this.vit = 0; if (this.perso) for (const c of this.perso.anim.ch) for (const k of c.k) k.init = false; }
  montre(oui) { this.visible = oui; if (this.perso) this.perso.racine.visible = oui; this.lum.liste.forEach(l => l.salit()); }
  humeur(h) { if (this.visage !== h) { this.visage = h; this.perso?.humeur(h); } }
  geste(n, o) { return this.perso?.anim.joue(n, o); } stop(n, f) { this.perso?.anim.stop(n, f); }
  // suit une liste de points ; vrai une fois arrivé
  suit(dt, vit = this.vmax, arret = .12) {
    const C = this.chemin; if (!C || !C.length) { this.freine(dt); return true; } const c = C[0], dx = c.x - this.p.x, dz = c.z - this.p.z, d = Math.hypot(dx, dz); if (d < (C.length > 1 ? .22 : arret)) { C.shift(); if (!C.length) { this.freine(dt); return true; } return this.suit(dt, vit, arret); }
    const veut = Math.atan2(dx, dz), e = ang(veut - this.ry); this.ry += e * Math.min(1, dt * 7); let v = vit * Math.max(.15, 1 - Math.abs(e) * .7); if (C.length === 1) v = Math.min(v, .35 + d * 2.2); this.vit += (v - this.vit) * Math.min(1, dt * 6); this.v.set(dx / d * this.vit, 0, dz / d * this.vit); const x0 = this.p.x, z0 = this.p.z; this.espace.bouge(this, dt, this.traverse); const fait = Math.hypot(this.p.x - x0, this.p.z - z0); this.coince = fait < this.vit * dt * .25 && this.vit > .2 ? (this.coince || 0) + dt : 0; return false;
  }
  freine(dt) { this.vit += (0 - this.vit) * Math.min(1, dt * 9); if (this.vit < .02) this.vit = 0; this.v.set(0, 0, 0); this.espace.bouge(this, dt); this.coince = 0; }
  face(p, dt, k = 6) { const e = ang(Math.atan2(p.x - this.p.x, p.z - this.p.z) - this.ry); this.ry += e * Math.min(1, dt * k); return Math.abs(e); }
  tete(o = new V()) { const b = this.perso?.os.get('tete'); if (!b) return o.set(this.p.x, this.p.y + 1.45, this.p.z); b.getWorldPosition(o); o.y += .14 * this.ech; return o; }
  main(cote = 'G', o = new V()) { const b = this.perso?.os.get('doigts_' + cote) || this.perso?.os.get('main_' + cote); return b ? b.getWorldPosition(o) : o.copy(this.p).setY(this.p.y + 1); }
  maj(dt) {
    const P = this.perso; if (!P || !this.visible) return; this.rb = this.rb ?? this.ry; this.rb += ang(this.ry - this.rb) * Math.min(1, dt * 12); P.racine.position.copy(this.p); P.racine.rotation.y = this.rb; P.anim.allure = this.allure; P.anim.regard = this.regard; P.maj(dt, this.vit, 0);
    const i = this.piece(); const a = commun.uPAmb.value[i]; P.u.uAmb.value.setRGB(a.x * 1.5, a.y * 1.5, a.z * 1.5); P.u.uDirL.value.set(0, .001, 0); P.u.uRim.value.setRGB(a.x * .6, a.y * .62, a.z * .8);
    this.bouge = (this.bouge || 0) + dt; if (this.bouge > (this.vit > .05 || P.anim.gestes.length ? 0 : .12)) { this.bouge = 0; this.q.set(this.p.x, this.p.y + .85, this.p.z); this.lum.bouge(this.q, .95); }
  }
  piece() { const n = this.espace.piece(this.p.x, this.p.z), i = this.espace.pieces.findIndex(p => p.nom === n); return i < 0 ? 10 : i; }
  libere() { this.perso?.libere(); this.perso = null; }
}
