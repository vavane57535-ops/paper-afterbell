// Contrôleur à la première personne, commun à toutes les bandes. Course sans limite : ce qui coûte, c'est le bruit.
import * as THREE from 'three';
import { reglages as R } from './reglages.js';
export const ALLURES = { accroupi: { v: 1.1, bruit: 2, pas: .62 }, marche: { v: 2.1, bruit: 3.6, pas: .78 }, course: { v: 4.0, bruit: 7, pas: 1.15 } };
const HAUT = 1.60, BAS = .92;
export class Joueur {
  constructor(cam, espace, ent) { Object.assign(this, { cam, espace, ent, p: new THREE.Vector3(), v: new THREE.Vector3(), r: .23, H: 1.65, lacet: 0, tangage: 0, oeil: HAUT, bas: false, foulee: 0, bob: 0, fige: false, cache: null, secoue: 0, allure: 'marche' }); cam.rotation.order = 'YXZ'; this.fovL = R.fov; }
  place(x, z, lacet = 0, tangage = 0, y = 0) { this.p.set(x, this.espace.hauteur(x, z, y), z); this.lacet = lacet; this.tangage = tangage; this.v.set(0, 0, 0); }
  regarde(q, dt, k = 3) { const dx = q.x - this.cam.position.x, dz = q.z - this.cam.position.z, dy = q.y - this.cam.position.y, l = Math.atan2(-dx, -dz), t = Math.atan2(dy, Math.hypot(dx, dz)); let e = (l - this.lacet) % (Math.PI * 2); if (e > Math.PI) e -= Math.PI * 2; if (e < -Math.PI) e += Math.PI * 2; const a = 1 - Math.exp(-k * dt); this.lacet += e * a; this.tangage += (t - this.tangage) * a; }
  maj(dt) {
    const E = this.ent, C = this.cam; if (!this.fige || this.yeux) { const s = .0021 * R.sens * (this.zoom ? .55 : 1); this.lacet -= E.dx * s; this.tangage = Math.max(-1.45, Math.min(1.45, this.tangage - E.dy * s * (R.inverseY ? -1 : 1))); }
    if (this.cache) { const c = this.cache; let e = (this.lacet - c.lacet) % (Math.PI * 2); if (e > Math.PI) e -= Math.PI * 2; if (e < -Math.PI) e += Math.PI * 2; this.lacet = c.lacet + Math.max(-c.large, Math.min(c.large, e)); this.p.lerp(c.p, Math.min(1, dt * 6)); this.oeil += (c.y - this.oeil) * Math.min(1, dt * 6); this.v.set(0, 0, 0); this.vit = 0; }
    else {
      if (R.accroupiBascule) { if (E.presse('accroupi')) this.bas = !this.bas; if (this.bas && E.tenu('courir') && E.axe()[1] > 0) this.bas = false; } else this.bas = E.tenu('accroupi'); let [x, z] = this.fige ? [0, 0] : E.axe(); const l = Math.hypot(x, z) || 1; x /= l; z /= l; const court = E.tenu('courir') && z > .1 && !this.bas && !this.lent, al = this.allure = this.bas ? 'accroupi' : court ? 'course' : 'marche', V = ALLURES[al].v * (this.lent ? .6 : 1) * (this.vitesse ?? 1) * (z < 0 ? .8 : 1), s = Math.sin(this.lacet), c = Math.cos(this.lacet), vx = (x * c - z * s) * V, vz = (-x * s - z * c) * V, a = 1 - Math.exp(-dt * (x || z ? 10 : 14)); this.v.x += (vx - this.v.x) * a; this.v.z += (vz - this.v.z) * a; const x0 = this.p.x, z0 = this.p.z; this.H = this.bas ? 1.05 : 1.65; this.espace.bouge(this, dt); const d = Math.hypot(this.p.x - x0, this.p.z - z0); this.vit = d / Math.max(dt, 1e-4); if (this.vit > .25) { this.foulee += d; this.bob += d * Math.PI / ALLURES[al].pas; if (this.foulee > ALLURES[al].pas) { this.foulee = 0; this.surPas?.(al, this.sol); } } else this.foulee = Math.min(this.foulee, .3);
      this.oeil += ((this.bas ? this.yBas ?? BAS : this.yHaut ?? HAUT) - this.oeil) * Math.min(1, dt * 9);
    }
    const am = R.balance * Math.min(1, (this.vit || 0) / 2) * (this.allure === 'course' ? .034 : .016), se = R.secousses ? this.secoue : 0; this.secoue = this.secoue < .01 ? 0 : this.secoue * Math.exp(-4.6 * dt); C.position.set(this.p.x, this.p.y + this.oeil + Math.abs(Math.sin(this.bob * .5)) * am * 1.2 - am * .5, this.p.z); C.rotation.set(this.tangage + (Math.random() - .5) * se * .034, this.lacet + (Math.random() - .5) * se * .034, Math.sin(this.bob * .5) * am * .12); const f = R.fov * (this.zoom ? .62 : 1) * (this.focale ?? 1); this.fovL += (f - this.fovL) * Math.min(1, dt * 10); C.fov = this.fovL; C.updateMatrixWorld();
  }
}
