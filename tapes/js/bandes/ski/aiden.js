// ∆iden : en haut de sa tour, une lunette qui brille quand elle vise. Il faut bouger quand elle s'éteint. Pas un mot.
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { reglages as R } from '../../noyau/reglages.js';
import { commun } from '../../noyau/lumiere.js';
import { TOUR, clair, lim } from './decor.js';
const V = THREE.Vector3, O = new V(), Q = new V();
export class Aiden extends Personnage {
  constructor(F) { super(F.scene, F.espace, F.lum, { nom: 'aiden', modele: 'aiden', ech: 1.08, base: F.base, allure: 'garde', etat: { visible: false, fin: 512, pasDeRegard: true, contour: .6 } }); this.F = F; this.oeil = new V(TOUR.x - .5, TOUR.y + 1.55, TOUR.z + .7); this.remet(); this.eclat = eclat(); this.eclat.position.copy(this.oeil); F.scene.add(this.eclat); }
  remet() { this.actif = false; this.t = 0; this.vise = 0; this.regle = 0; this.coups = 0; this.lum0 = 0; this.furie = 0; }
  poste() { this.place(TOUR.x, TOUR.z, -2.4, TOUR.y); this.montre(true); this.allure = 'vise'; }
  // le joueur est-il à découvert ? Le corps entier compte ; accroupi, les rochers et les troncs suffisent
  expose() { const J = this.F.joueur; if (J.cache || this.F.sauf || !clair(J.p.x, J.p.z, 1)) return 0; let n = 0; for (const h of J.bas ? [.55, .85] : [.45, 1.05]) { Q.set(J.p.x, h, J.p.z); if (this.espace.voit(this.oeil, Q)) n++; } return n / 2; }
  maj(dt) {
    const F = this.F, J = F.joueur; if (!this.visible) { this.eclat.visible = false; return; } if (this.auSol) { this.eclat.visible = false; return super.maj(dt); }
    this.face(J.p, dt, 2); this.regard = O.copy(F.cam.position); const la = this.actif && clair(J.p.x, J.p.z, 2.5) && !F.mort; if (!la) { this.vise = Math.max(0, this.vise - dt); this.t = 0; this.lum0 += (0 - this.lum0) * Math.min(1, dt * 4); }
    else { this.t += dt; const P = this.phase = this.t % this.cycle < this.voitT ? 'vise' : 'recharge', e = P === 'vise' ? this.expose() : 0; if (P !== this.der) { this.der = P; if (P === 'recharge') { F.son('fusil_arme', { p: this.oeil, v: 1.6, portee: 90 }); if (F.uni.fois('recharge')) F.dit('H08', { retard: .2 }); F.indice('lunette'); } else { F.son('laser_vise', { p: this.oeil, v: .5, portee: 80 }); if (F.uni.fois('brille')) F.dit('H07'); } }
      const v = e * (J.pris ? .34 : J.vit > 3 ? .80 : J.vit > .3 ? .45 : J.bas ? .22 : .34) * (F.torcheOn ? 1.35 : 1) * (R.mode === 'histoire' ? .65 : 1) * (1 + this.furie); this.vise = lim(this.vise + (v ? v * dt : -dt * .5)); if (this.vise >= 1) this.tire(); this.lum0 += ((P === 'vise' ? 1 : 0) - this.lum0) * Math.min(1, dt * 8); if (this.t > 50) this.furie = Math.min(.8, (this.t - 50) / 60); }
    const u = this.eclat.material.uniforms; this.eclat.visible = this.lum0 > .02; u.uK.value = this.lum0 * (.55 + .45 * Math.sin(F.t * 5) ** 2 + this.vise * 1.2); u.uR.value = this.vise; super.maj(dt);
  }
  get cycle() { return this.voitT + (this.coups ? 3.0 : 3.6); } get voitT() { return 5.2; }
  // le premier coup passe à côté. Le deuxième, non.
  tire() { const F = this.F, J = F.joueur; this.vise = 0; this.coups++; F.son('fusil', { p: this.oeil, v: 2.2, portee: 140 }); const mort = this.coups > (R.mode === 'histoire' ? 2 : 1) || J.pris; if (mort) { F.meurt('tir'); return; } F.son('ricochet', { p: J.p, v: 1 }); F.son('neige', { p: J.p, v: 1.2 }); F.secousse(J.p, 1.3); F.choc = .7; const a = Math.random() * 6.3; F.A.traces.goutte(J.p.x + Math.cos(a) * .7, J.p.z + Math.sin(a) * .7, .16); this.t = this.voitT; }
  libere() { this.eclat.geometry.dispose(); this.eclat.material.dispose(); super.libere(); }
}
// l'éclat de la lunette : une étoile, tournée vers la caméra, visible de très loin
function eclat() { const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uK: { value: 0 }, uR: { value: 0 }, uBr: commun.uBr }, vertexShader: 'out vec2 v; void main(){ v = position.xy; vec4 p = modelViewMatrix * vec4(0., 0., 0., 1.); p.xy += position.xy * (.5 + length(p.xyz) * .026); gl_Position = projectionMatrix * p; }', fragmentShader: `precision highp float; in vec2 v; uniform float uK, uR; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; void main(){ float d = length(v), a = max(0., 1. - d); float r = pow(a, 9.) * 3. + pow(a, 2.) * .16 + .10 * a * (exp(-abs(v.x) * 26.) + exp(-abs(v.y) * 26.)) * 3.; vec3 c = mix(vec3(.75, .88, 1.), vec3(1., .16, .10), clamp(uR * 1.2, 0., 1.)); s = vec4(c * r * uK * 1.6, clamp(r * uK, 0., 1.)); sn = vec4(0.); }` })); m.renderOrder = 6; m.frustumCulled = false; m.userData.sansOmbre = 1; m.visible = false; return m; }
