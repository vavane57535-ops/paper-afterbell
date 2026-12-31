// Ce qui vole : blocs de roche et troncs que Werewolf arrache, haches d'∆iden, et la neige qui tombe des branches.
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { commun } from '../../noyau/lumiere.js';
const V = THREE.Vector3, G = 9.8, D = new V();
// la hachette d'∆iden, manche vers le bas, tranchant vers +x
export const hachette = f => { f.cyl([0, -.34, 0], [0, .30, 0], .020, .024, 'bois', '#5c5048', { n: 7 }); f.boite([.075, .24, 0], [.17, .13, .035], 'metal', '#4a4b55', { b: .01 }); f.quad([.155, .15, .012], [.215, .13, 0], [.215, .35, 0], [.155, .33, .012], 'metal', '#c9ced8'); f.quad([.215, .13, 0], [.155, .15, -.012], [.155, .33, -.012], [.215, .35, 0], 'metal', '#c9ced8'); };
export class Jets {
  constructor(F) {
    this.F = F; const M = papier(), S = F.scene; this.L = [];
    const fait = (type, n, forme) => { const f = new Forme(); forme(f); const geo = f.geom(); for (let i = 0; i < n; i++) { const m = new THREE.Mesh(geo, M); m.visible = false; S.add(m); const o = { type, m, p: new V(), v: new V(), etat: 'range', t: 0 }; if (type === 'tronc') o.b = F.espace.boite({ c: [0, .4, 0], h: [1.75, .5, .3], son: 'arbre', mobile: true, actif: false }); this.L.push(o); } };
    fait('pierre', 5, f => { f.boule([0, 0, 0], [.34, .27, .31], 'roche', '#5b6172', { n: 7 }); f.boule([.10, .14, .02], [.20, .10, .18], 'neige', '#cfdaf0', { n: 7 }); });
    fait('tronc', 4, f => { f.cyl([-1.9, 0, 0], [1.9, .04, 0], .33, .25, 'ecorce', '#54443d', { n: 9 }); for (let i = 0; i < 9; i++) { const a = i * 2.3, x = -1.6 + i * .4; f.cyl([x, 0, 0], [x + .12, Math.cos(a) * .85, Math.sin(a) * .85], .05, .006, 'ecorce', '#43362f', { n: 5 }); } });
    fait('hache', 3, hachette);
    this.poudre = poudre(); S.add(this.poudre.m);
  }
  remet() { for (const o of this.L) { o.etat = 'range'; o.m.visible = false; if (o.b) o.b.actif = false; } this.poudre.vide(); }
  // une branche se décharge : de la neige tombe de là-haut
  neige(x, y, z, n = 26, r = .7) { this.poudre.jette(x, y, z, n, r, -.6, .5); } gerbe(x, z, n = 34, f = 2.6) { this.poudre.jette(x, .1, z, n, .35, f, f * .55); }
  // tir en cloche (pierre, tronc) ou tendu (hache) : arrive en « q » après d / vitesse
  lance(type, de, q, qui) {
    let o = this.L.find(o => o.type === type && o.etat === 'range') || this.L.filter(o => o.type === type).sort((a, b) => b.t - a.t)[0]; const F = this.F, d = Math.hypot(q.x - de.x, q.z - de.z), T = Math.max(.28, d / { pierre: 14, tronc: 11, hache: 17 }[type]); if (o.b) o.b.actif = false; o.qui = qui; o.etat = 'vol'; o.t = 0; o.p.copy(de); o.v.set((q.x - de.x) / T, ((type === 'hache' ? .75 : .15) - de.y + .5 * G * T * T) / T, (q.z - de.z) / T); o.ry = Math.atan2(o.v.x, o.v.z); o.m.visible = true; o.touche = false; F.son(type === 'hache' ? 'hache_siffle' : 'pioche_vol', { p: o.p, v: 1.2, r: { pierre: .8, tronc: .5, hache: 1 }[type], portee: 34 }); return o;
  }
  tombe(o) {
    const F = this.F, J = F.joueur, p = o.p, d = Math.hypot(p.x - J.p.x, p.z - J.p.z), R = { pierre: 1.0, tronc: 1.5, hache: .0 }[o.type]; o.t = 0; o.p.y = o.type === 'tronc' ? .30 : o.type === 'pierre' ? .16 : .12;
    if (o.type === 'hache') { F.son('hache_mur', { p, v: 1.1, portee: 30 }); this.gerbe(p.x, p.z, 10, 1.4); } else { F.son('neige', { p, v: 1.5 }); F.son(o.type === 'tronc' ? 'arbre_tombe' : 'pioche', { p, v: 1.3, r: o.type === 'tronc' ? 1.15 : .6, portee: 46 }); F.secousse(p, o.type === 'tronc' ? 1.5 : .8); this.gerbe(p.x, p.z, o.type === 'tronc' ? 60 : 30, 3); }
    if (!o.touche && d < R) { o.touche = true; F.blesse(p, o.type); } o.etat = 'sol';
    if (o.b) { const r = o.ry; Object.assign(o.b, { c: [p.x, .4, p.z], actif: d > 1.9 }); F.espace.tourne(o.b, r); }
  }
  maj(dt) {
    const F = this.F, J = F.joueur; for (const o of this.L) {
      if (o.etat === 'range') continue; o.t += dt; const h = o.type === 'hache';
      if (o.etat === 'vol') {
        const l = o.v.length(), pas = l * dt; D.copy(o.v).multiplyScalar(1 / l); const mur = o.type !== 'tronc' && F.espace.rayon(o.p, D, pas + .15, 'corps'); o.p.addScaledVector(o.v, dt); o.v.y -= G * dt; if (h) o.m.rotation.set(0, o.ry - Math.PI / 2, -o.t * 17, 'YXZ'); else o.m.rotation.set(o.type === 'tronc' ? o.t * 5 : o.t * 7, o.ry, 0, 'YXZ');
        if (!o.touche && !J.cache && Math.hypot(o.p.x - J.p.x, o.p.z - J.p.z) < (o.type === 'tronc' ? 1.1 : h ? .42 : .55) && o.p.y > J.p.y - .1 && o.p.y < J.p.y + (J.bas ? .85 : 1.35)) { o.touche = true; F.blesse(o.p, o.type); if (h) { this.tombe(o); continue; } }
        const L = F.loup; if (h && o.qui === 'aiden' && L.visible && !o.toL && Math.hypot(o.p.x - L.p.x, o.p.z - L.p.z) < 1) { o.toL = true; o.etat = 'range'; o.m.visible = false; L.sonne(2.6); F.son('hache_touche', { p: L.p, v: 1.4 }); F.son('hurle', { p: L.p, v: 1.1, portee: 80 }); continue; }
        if (mur) { F.son(mur.b.son === 'roche' ? 'pioche' : 'bois_craque', { p: o.p, v: 1.3, portee: 34 }); if (mur.b.son === 'arbre') this.neige(o.p.x, 4.5, o.p.z, 30, 1); o.v.set(0, -1, 0); o.touche = true; if (h) { o.etat = 'sol'; o.t = 0; } } if (o.p.y < .16 && o.etat === 'vol') this.tombe(o); }
      else { if (o.b && !o.b.actif && o.t > .5 && Math.hypot(o.p.x - J.p.x, o.p.z - J.p.z) > 2.3) o.b.actif = true; if (o.b?.actif) { const nx = Math.sin(o.ry), nz = Math.cos(o.ry), x = J.p.x - o.p.x, z = J.p.z - o.p.z, n = Math.abs(x * nx + z * nz), l = Math.abs(x * nz - z * nx), W = F.loup; o.k = n < .85 && l < 2 && J.vit < 1.4 && !J.fige && F.ent.tenu('avant') && (x * nx + z * nz) * (Math.sin(J.lacet) * nx + Math.cos(J.lacet) * nz) > .2 ? (o.k || 0) + dt : 0; if (o.k > .16) { o.k = 0; F.enjambe(o); } if (W.visible && W.mode !== 'scene' && Math.hypot(W.p.x - o.p.x, W.p.z - o.p.z) < 1.9) { F.son('bois_craque', { p: o.p, v: 1.6, portee: 44 }); this.gerbe(o.p.x, o.p.z, 40, 3); o.t = 99; } }
        if (o.t > (o.type === 'tronc' ? 16 : 9)) { o.etat = 'range'; o.m.visible = false; o.toL = false; if (o.b) o.b.actif = false; continue; } if (!h) o.m.rotation.set(0, o.ry, 0, 'YXZ'); }
      o.m.position.copy(o.p); }
    this.poudre.maj(dt);
  }
}
// un seul nuage de points, réutilisé
function poudre(n = 420) {
  const P = new Float32Array(n * 3).fill(-50), W = new Float32Array(n * 3), T = new Float32Array(n), g = new THREE.BufferGeometry(), at = new THREE.BufferAttribute(P, 3); g.setAttribute('position', at); let i = 0, vif = 0;
  const m = new THREE.Points(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, uniforms: { uHaut: commun.uHaut, uC: { value: new THREE.Vector3(.10, .12, .16) } }, vertexShader: 'uniform float uHaut; out float vA; void main(){ gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); float d = max(.25, gl_Position.w); vA = smoothstep(16., 5., d) * smoothstep(.2, .7, d); gl_PointSize = clamp(uHaut * .035 / d, 1., 22.); }', fragmentShader: 'precision highp float; uniform vec3 uC; in float vA; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; void main(){ float d = length(gl_PointCoord - .5) * 2., a = vA * smoothstep(1., .35, d) * .8; if (a < .01) discard; s = vec4(uC, a); sn = vec4(0.); }' })); m.frustumCulled = false; m.renderOrder = 5; m.userData.sansOmbre = 1; m.visible = false;
  return { m, vide() { P.fill(-50); T.fill(0); at.needsUpdate = true; m.visible = false; }, jette(x, y, z, k, r, vy, vh) { for (let q = 0; q < k; q++) { const j = i++ % n, a = Math.random() * 6.28, d = Math.sqrt(Math.random()) * r; P[j * 3] = x + Math.cos(a) * d; P[j * 3 + 1] = y + Math.random() * .5; P[j * 3 + 2] = z + Math.sin(a) * d; W[j * 3] = Math.cos(a) * vh * Math.random(); W[j * 3 + 1] = vy * (.5 + Math.random() * .6); W[j * 3 + 2] = Math.sin(a) * vh * Math.random(); T[j] = 1.2 + Math.random() * .8; } vif = 2.2; m.visible = true; },
    maj(dt) { if (vif <= 0) return; vif -= dt; for (let j = 0; j < n; j++) { if (T[j] <= 0) continue; T[j] -= dt; if (T[j] <= 0) { P[j * 3 + 1] = -50; continue; } W[j * 3 + 1] -= 6 * dt; for (let c = 0; c < 3; c++) P[j * 3 + c] += W[j * 3 + c] * dt; if (P[j * 3 + 1] < .03) { P[j * 3 + 1] = .03; W[j * 3] = W[j * 3 + 2] = 0; } } at.needsUpdate = true; if (vif <= 0) m.visible = false; } };
}
