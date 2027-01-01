// Ce qui fait qu'un corps a l'air vivant, par-dessus la marche : il se penche au démarrage et dans les virages, fait des petits pas pour pivoter,
// souffle plus fort après avoir couru, change de jambe d'appui, et pose ses pieds sur les pentes et les marches.
// Tout se calcule dans le repère du personnage (racine du squelette), sans toucher aux matrices : quelques dizaines d'opérations par image.
import * as THREE from 'three';
const V = THREE.Vector3, Q = THREE.Quaternion, lim = (x, a, b) => x < a ? a : x > b ? b : x, am = (k, dt) => 1 - Math.exp(-k * dt), doux = x => x * x * (3 - 2 * x);
const X = new V(1, 0, 0), Z = new V(0, 0, 1), E = new THREE.Euler(), q0 = new Q(), q1 = new Q(), q2 = new Q(), q3 = new Q(), qh = new Q(), qk = new Q(), n = new V(), d0 = new V(), d1 = new V(), t = new V(), k1 = new V(), pb = new V();
// allures où les pieds ne sont pas au sol, ou pas à plat
const SANS = new Set(['assis', 'flotte', 'quadru', 'bete']);
const jambe = () => ({ h: new V(), k: new V(), a: new V(), qh: new Q(), qk: new Q(), qa: new Q(), dy: 0, pente: 0 });

export class Vie {
  constructor(anim) { const I = anim.b.I, O = anim.os, o = s => O[I[s]]; this.A = anim; this.G = ['G', 'D'].map(c => ({ cu: o('cuisse_' + c), ja: o('jambe_' + c), pi: o('pied_' + c), ...jambe() })); this.ok = this.G.every(g => g.cu && g.ja && g.pi); this.ba = o('bassin'); this.co = o('colonne'); this.to = o('torse'); this.eG = o('epaule_G'); this.eD = o('epaule_D'); if (this.ok) for (const g of this.G) { g.la = g.ja.position.length(); g.lb = g.pi.position.length(); } this.t = Math.random() * 9; this.effort = 0; this.cote = Math.random() < .5 ? -1 : 1; this.ap = 0; this.ta = Math.random() * 5; this.bas = 0; this.w = 0; this.pivot = 0; this.ph = Math.random(); }
  /* avant la pose : o = { v: vitesse (m/s), a: accélération, w: vitesse de rotation (rad/s), libre: rien ne commande le corps entier } */
  prepare(dt, o) {
    const A = this.A, ech = A.hy * (A.racine.scale.y || 1); this.w += (lim(o.w, -7, 7) - this.w) * am(10, dt); A.accel = o.libre ? lim(o.a / ech, -5, 5) * .75 : 0; A.vire = o.libre ? lim(o.v * this.w / ech, -5, 5) * .8 : 0;
    this.effort = lim(this.effort + (o.v > 2.3 ? dt * .22 : -dt * .13), 0, 1); const p = o.libre && o.v < .25 && Math.abs(this.w) > .45 ? Math.min(.62, Math.abs(this.w) / 3.4) : 0; this.pivot += (p - this.pivot) * am(p ? 11 : 7, dt); this.ph += dt * Math.min(1.65, Math.abs(this.w) / 1.7 + .5);
  }
  // le corps entier est pris par un geste (chute, à terre, saut…) : on n'y touche pas
  pris() { for (const g of this.A.gestes) if (g.masque === 'tout' && g.w > .05) return Math.min(1, g.w * 1.6); return 0; }
  // après la pose : souffle, appui, puis les pieds
  applique(dt, vv, o) {
    const A = this.A, k = 1 - this.pris(); this.t += dt * (1.45 + this.effort * 3.6); if (k > .01 && o.souffle !== 0) { const s = Math.sin(this.t), e = (.011 + this.effort * .045) * k * (1 - Math.min(.6, vv * .2)), a = (b, x, y, z) => b?.quaternion.multiply(q0.setFromEuler(E.set(x, y, z))); a(this.co, e * .5 * s + this.effort * .10 * k, 0, 0); a(this.to, -e * s, 0, 0); a(this.eG, 0, 0, e * 1.1 * s); a(this.eD, 0, 0, -e * 1.1 * s); }
    if (!this.ok || !o.sol || SANS.has(A.allure) || k < .02) { this.bas = 0; this.ap = 0; return; }
    // appui : il passe d'une jambe à l'autre, toutes les quelques secondes
    if ((this.ta -= dt) < 0) { this.ta = 3.5 + Math.random() * 6; this.cote = Math.random() < .2 ? 0 : -Math.sign(this.cote || 1) * (.55 + Math.random() * .45); } const im = vv < .04 && this.pivot < .05 && o.appui !== 0 ? 1 : 0; this.ap += ((im ? this.cote : 0) - this.ap) * am(im ? 1.5 : 7, dt);
    const B = this.ba, hy = A.hy, ap = this.ap * k; pb.copy(B.position); q1.copy(B.quaternion); let bas = 0, bouge = Math.abs(ap) > .01;
    for (const g of this.G) {
      g.h.copy(g.cu.position).applyQuaternion(q1).add(pb); g.qh.copy(q1).multiply(g.cu.quaternion); g.k.copy(g.ja.position).applyQuaternion(g.qh).add(g.h); g.qk.copy(g.qh).multiply(g.ja.quaternion); g.a.copy(g.pi.position).applyQuaternion(g.qk).add(g.k); g.qa.copy(g.qk).multiply(g.pi.quaternion);
      const y = lim(o.sol(g.a.x, g.a.z), -.34 * hy, .34 * hy); g.dy += ((Math.abs(y) < .004 ? 0 : y) - g.dy) * am(16, dt); let pe = 0; if (Math.abs(g.dy) > .004 || Math.abs(y) > .004) { d0.copy(Z).applyQuaternion(g.qa); const l = Math.hypot(d0.x, d0.z) || 1, ux = d0.x / l, uz = d0.z / l; pe = lim(Math.atan2(o.sol(g.a.x + ux * .13 * hy, g.a.z + uz * .13 * hy) - o.sol(g.a.x - ux * .05 * hy, g.a.z - uz * .05 * hy), .18 * hy), -.42, .42); } g.pente += (pe - g.pente) * am(14, dt); bas = Math.min(bas, g.dy); if (Math.abs(g.dy) > .004) bouge = true;
    }
    this.bas += (bas - this.bas) * am(11, dt); if (!bouge && this.bas > -.004) return;
    // le bassin descend vers le pied le plus bas, et passe au-dessus de la jambe d'appui ; le dos compense
    B.position.y += this.bas * k; B.position.x += ap * .042 * hy; B.position.y -= Math.abs(ap) * .008 * hy; const r = ap * .055; B.quaternion.premultiply(q0.setFromAxisAngle(Z, r)); B.quaternion.multiply(q0.setFromAxisAngle(THREE.Object3D.DEFAULT_UP, -ap * .05)); this.co?.quaternion.premultiply(q0.setFromAxisAngle(Z, -r * 1.25)); this.to?.quaternion.premultiply(q0.setFromAxisAngle(Z, -r * .5)); q2.copy(B.quaternion).invert();
    for (const g of this.G) {
      t.copy(g.a); t.y += g.dy * k; k1.copy(g.cu.position).applyQuaternion(B.quaternion).add(B.position); const a = g.la, b = g.lb; d1.copy(t).sub(k1); const D = lim(d1.length(), Math.abs(a - b) + .02, (a + b) * .9985); d1.normalize(); t.copy(k1).addScaledVector(d1, D);
      // plan du genou : celui de la pose, et de face quand la jambe est tendue
      d0.copy(g.k).sub(g.h).normalize(); n.copy(g.a).sub(g.k).normalize(); n.crossVectors(d0, n).addScaledVector(q3.copy(g.qh) && pb.copy(X).applyQuaternion(g.qh), .05); n.addScaledVector(d1, -n.dot(d1)).normalize();
      const al = Math.acos(lim((a * a + D * D - b * b) / (2 * a * D), -1, 1)); d1.applyQuaternion(q0.setFromAxisAngle(n, -al)); q0.setFromUnitVectors(d0, d1); qh.copy(q0).multiply(g.qh); k1.addScaledVector(d1, a);
      d0.copy(g.a).sub(g.k).applyQuaternion(q0).normalize(); d1.copy(t).sub(k1).normalize(); q3.setFromUnitVectors(d0, d1); qk.copy(q3).multiply(q0).multiply(g.qk);
      g.cu.quaternion.copy(q2).multiply(qh); g.ja.quaternion.copy(qh).invert().multiply(qk); pb.copy(X).applyQuaternion(g.qa); g.pi.quaternion.copy(qk).invert().multiply(q0.setFromAxisAngle(pb.setY(0).normalize(), -g.pente * k)).multiply(g.qa);
    }
  }
}
