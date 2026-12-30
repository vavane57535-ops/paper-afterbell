// Un personnage à l'écran : modèle, encre, visage vivant, animations, lumière du lieu.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { materiaux, commun } from './encre.js';
import { Visage, CONTROLE } from './visage.js';
import { Animateur } from './anim.js';
const L = new GLTFLoader(), cache = new Map(); export const modele = (n, base = 'res/perso/') => { if (!cache.has(n)) cache.set(n, L.loadAsync(`${base}${n}.glb`).catch(e => { cache.delete(n); throw e; })); return cache.get(n); }; // un chargement raté se retente au lancement suivant
const VSO = `#include <common>
#include <skinning_pars_vertex>
void main(){ vec3 transformed = position;
#include <skinbase_vertex>
#include <skinning_vertex>
gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(transformed, 1.); }`; const mOmbre = new THREE.ShaderMaterial({ vertexShader: VSO, fragmentShader: 'void main(){ gl_FragColor = vec4(1.); }', colorWrite: false });
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
export class Perso {
  static async charge(nom, bib, o = {}) { const g = await modele(nom, o.base); return new Perso(nom, g, bib, o); }
  constructor(nom, g, bib, o = {}) {
    this.nom = nom; this.x = g.parser.json.extras; this.racine = new THREE.Group(); const s = this.corps = clone(g.scene); this.racine.add(s); this.os = new Map(); s.traverse(n => { if (n.isBone) this.os.set(n.name, n); if (n.isSkinnedMesh) this.mail = n; }); const m = this.mail, map = m.material.map; if (map) { map.colorSpace = THREE.NoColorSpace; map.anisotropy = 8; }
    const F = o.controle ? CONTROLE : this.x.visage; this.visage = F && new Visage(F, o.res || 384); if (this.visage) { const t = this.tv = new THREE.CanvasTexture(this.visage.toile); t.flipY = false; t.anisotropy = 4; } const M = materiaux(map, this.tv || null); this.u = M.u; this.plein = M.plein; m.material = M.plein; m.frustumCulled = false; if (this.x.contour) { const k = new THREE.Color(this.x.contour); M.u.uCont.value.set(k.r, k.g, k.b); }
    const c = this.contour = new THREE.SkinnedMesh(m.geometry, M.contour); c.frustumCulled = false; c.bind(m.skeleton, m.bindMatrix); m.parent.add(c); c.matrixAutoUpdate = m.matrixAutoUpdate; this.anim = new Animateur(bib, s, this.os, this.x); this.H = this.x.taille || (this.os.get('tete') ? 1.55 : 1); this.amb = new THREE.Color(); this.dir = new THREE.Vector3(); this.p = new THREE.Vector3(); this.id = Math.random(); this.lisse = 0;
  }
  // centre et rayon de la tête, dans le repère de son os (pour regarder un monstre en face)
  face() { const g = this.origine || this.mail.geometry; if (!g.userData.face) { const S = this.mail.skeleton, k = S.bones.findIndex(b => b.name === 'tete'); let f = null; if (k >= 0) { const P = g.attributes.position, I = g.attributes.skinIndex, W = g.attributes.skinWeight, a = new THREE.Vector3(1e9, 1e9, 1e9), b = new THREE.Vector3(-1e9, -1e9, -1e9), v = new THREE.Vector3(); for (let i = 0; i < P.count; i++) for (let q = 0; q < 4; q++) if (I.getComponent(i, q) === k && W.getComponent(i, q) > .7) { v.fromBufferAttribute(P, i).applyMatrix4(this.mail.bindMatrix).applyMatrix4(S.boneInverses[k]); a.min(v); b.max(v); break; } if (b.x > a.x) f = { c: a.clone().add(b).multiplyScalar(.5), r: Math.min((b.y - a.y) / 2, (b.x - a.x) / 2) }; } g.userData.face = f || { c: new THREE.Vector3(), r: .25 }; } return g.userData.face; }
  // rend {c: centre du visage, d: direction du regard, r: rayon} dans le monde
  visee(o = this.vz ||= { c: new THREE.Vector3(), d: new THREE.Vector3(), r: .3 }) { const f = this.face(), b = this.os.get('tete'); if (!b) return null; b.updateWorldMatrix(true, false); o.c.copy(f.c).applyMatrix4(b.matrixWorld); const e = b.matrixWorld.elements; o.r = f.r * Math.hypot(e[0], e[1], e[2]); const S = this.mail.skeleton, k = S.bones.indexOf(b); this.bz ||= new THREE.Vector3(0, 0, 1).transformDirection(S.boneInverses[k]); o.d.copy(this.bz).transformDirection(b.matrixWorld); return o; }
  ombre(oui) { this.mail.material = oui ? mOmbre : this.plein; this.contour.visible = !oui; }
  controle(oui) { const v = this.visage; if (!v) return; v.F = oui ? CONTROLE : this.x.visage; v.sale = true; }
  humeur(h) { this.visage?.humeur(h); }
  lumiere(monde, dt, k = 1) { const u = this.u, b = this.lisse ? 1 - Math.exp(-dt * 8) : 1; this.p.copy(this.racine.position); this.p.y += this.H * .6; monde.eclairage(this.p, this.amb, this.dir); this.lisse = 1; this.dir.y *= .5; let m = Math.max(this.amb.r, this.amb.g, this.amb.b); const s = m > .28 ? (.28 + .22 * (1 - Math.exp((.28 - m) / .22))) / m : 1; this.mL = m; k *= 1.25 * s; m *= s; u.uAmb.value.lerp(this.amb.multiplyScalar(k), b); u.uDirL.value.lerp(this.dir, b); const r = u.uRim.value, q = .35 * m + .012; r.setRGB(q * .92, q * .86, q * 1.25); }
  maj(dt, vitesse = 0, dir = 0) { this.anim.maj(dt, vitesse, dir); if (this.visage?.maj(dt)) this.tv.needsUpdate = true; this.voile(); }
  // Simon sous contrôle a deux coiffes de devant, jamais là ensemble : « voile0 » quand il fixe (petite pupille), « vide0 » (front ouvert) quand son regard est vide
  voile() { const v = this.os.get('voile0'), w = this.os.get('vide0'); if (!v || !w) return; const k = Math.min(1, Math.max(0, (this.visage?.e.iris ?? 0) - .1) / .6); v.scale.setScalar(Math.max(.001, 1 - k)); w.scale.setScalar(Math.max(.001, k)); }
  fin(dt) { this.anim.souple(dt); }
  libere() { this.racine.removeFromParent(); this.plein.dispose(); this.contour.material.dispose(); this.tv?.dispose(); this.mail.skeleton.dispose(); }
}
