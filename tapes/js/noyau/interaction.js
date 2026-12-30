// Interactions par un rayon court parti du centre du regard. Rien ne s'attrape à travers un mur.
/* Une cible : { obj : Object3D, c, h : boîte locale, portee, b : son propre obstacle (ignoré), titre : () => texte ou null, actions : () => [{ t : touche, l : libellé, maintien, fait, pendant, lache }] } */
import * as THREE from 'three';
const O = new THREE.Vector3(), D = new THREE.Vector3(), M = new THREE.Matrix4(), A = new THREE.Vector3(), B = new THREE.Vector3(), P = new THREE.Vector3();
export class Interactions {
  constructor(espace) { this.espace = espace; this.L = new Set(); this.vise = null; this.tient = null; this.k = 0; }
  ajoute(c) { c.portee ??= 1.75; c.c ??= [0, 0, 0]; c.h ??= [.1, .1, .1]; this.L.add(c); return c; } retire(c) { this.L.delete(c); if (this.vise === c) this.vise = null; if (this.tient?.c === c) this.lache(); }
  // la cible sous le regard : la plus proche dont la boîte coupe le rayon, si rien ne la cache
  // (seul : ne regarde que celle-là, avec un peu de marge, pour ne pas perdre un geste que l'on maintient)
  cherche(cam, bras, seul) {
    O.copy(cam.position); D.set(0, 0, -1).applyQuaternion(cam.quaternion); let r = null, m = 9; for (const c of seul ? [seul] : this.L) { if (c.actif && !c.actif()) continue; if (c.obj && !visible(c.obj)) continue; M.copy(c.obj.matrixWorld).invert(); A.copy(O).applyMatrix4(M); B.copy(O).add(D).applyMatrix4(M).sub(A); let t0 = 0, t1 = c.portee + (bras || 0), ok = true; const marge = (c.marge ?? .02) + (seul ? .07 : 0); for (let i = 0; i < 3; i++) { const o = A.getComponent(i) - c.c[i], d = B.getComponent(i), h = c.h[i] + marge; if (Math.abs(d) < 1e-7) { if (Math.abs(o) > h) ok = false; continue; } let a = (-h - o) / d, b = (h - o) / d; if (a > b) [a, b] = [b, a]; t0 = Math.max(t0, a); t1 = Math.min(t1, b); if (t0 > t1) { ok = false; break; } } if (!ok || t0 + (c.recule || 0) >= m) continue; if (!c.titre()) continue;
      const q = this.espace.rayon(O, D, Math.max(.01, t0 - .015), 'vue', c.b), q2 = this.espace.rayon(O, D, Math.max(.01, t0 - .015), 'corps', c.b); if (q || (q2 && q2.b.son !== 'meuble' && !(c.vitre && q2.b.son === 'vitre'))) continue; m = t0 + (c.recule || 0); r = c; } return r;
  }
  maj(cam, ent, dt, bloque) {
    if (this.tient) { const T = this.tient; if (bloque || !ent.tenu(T.a.t || 'agir') || (!T.a.libre && this.cherche(cam, .35, T.c) !== T.c)) { this.lache(); } else { this.k += dt / T.a.maintien; T.a.pendant?.(Math.min(1, this.k), dt); if (this.k >= 1 && !T.a.continu) { const a = T.a; this.tient = null; this.k = 0; ent.mange(a.t || 'agir'); a.fait?.(); } } return; }
    this.vise = bloque ? null : this.cherche(cam); if (!this.vise) return; const L = this.vise.actions(); for (const a of L) { const t = a.t || 'agir'; if (a.avec && !ent.tenu(a.avec)) continue; if (ent.presse(t)) { ent.mange(t); if (a.maintien) { this.tient = { c: this.vise, a }; this.k = 0; a.debut?.(); } else a.fait?.(); return; } }
  }
  lache() { const T = this.tient; this.tient = null; this.k = 0; T?.a.lache?.(); }
  point(c = this.vise) { return c ? P.set(...c.c).applyMatrix4(c.obj.matrixWorld) : null; }
}
const visible = o => { for (let x = o; x; x = x.parent) if (!x.visible) return false; return true; };
