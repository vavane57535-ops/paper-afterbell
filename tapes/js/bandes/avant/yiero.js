// Yiero et sa main, d'après le dessin : du papier découpé. Cheveux en éclats, visage en pointe, six yeux rouges, dents rouges, col et cravate clairs, manteau noir en lambeaux, une main géante à griffes cernée de crème.
// Les modèles viennent de outils/perso/yiero.py (res/perso/yiero.glb et yiero_main.glb) ; ici, la matière, les poses et les gestes.
import * as THREE from 'three';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { LUMIERES, commun, NL } from '../../noyau/lumiere.js';
import { modele } from '../../noyau/perso.js';
import { reglages } from '../../noyau/reglages.js';
import { present, parti } from '../../noyau/parleurs.js';
import { Papiers, atteint, vers, wp, wq, horloge, bruit, joueurDe } from './entites.js';
const V = THREE.Vector3, Q = THREE.Quaternion, PI = Math.PI, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, doux = (x, a = 0, b = 1) => { x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x); }, hz = (a = 0, b = 1) => a + Math.random() * (b - a);
const v1 = new V(), v2 = new V(), v3 = new V(), v4 = new V(), v5 = new V(), v6 = new V(), q1 = new Q(), q2 = new Q(), q3 = new Q(), e1 = new THREE.Euler(), HAUT = new V(0, 1, 0), H0 = new V(), M1 = new THREE.Matrix4(), M2 = new THREE.Matrix4();

// ───────────────────────────── le papier : aplats, grain, bord crème qui reste lisible dans le noir ; les rouges (yeux, dents) ont leur propre lumière
const VS = /*glsl*/`
#include <common>
#include <skinning_pars_vertex>
in vec4 _encre; out vec3 vN, vW, vL; out vec2 vU; out vec4 vE; uniform float uSol, uGueule;
void main(){ vec3 transformed = position, objectNormal = normal; vU = uv; vE = _encre; vL = position;
 if (uGueule > 0. && position.y > 1.19 && position.y < 1.304 && abs(position.x) < .15 && position.z > .06) transformed.y -= uGueule * (1.304 - position.y) * (1. - 28. * position.x * position.x); // la mâchoire descend
 #include <skinbase_vertex>
 mat4 sm = skinWeight.x * boneMatX + skinWeight.y * boneMatY + skinWeight.z * boneMatZ + skinWeight.w * boneMatW; sm = bindMatrixInverse * sm * bindMatrix;
 vec4 p = modelMatrix * (sm * vec4(transformed, 1.)); vN = normalize(mat3(modelMatrix) * mat3(sm) * objectNormal + vec3(0., 1e-9, 0.)); if (uSol > -90.) p.y = max(p.y, uSol + .012); vW = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`;
const FS = /*glsl*/`
precision highp float; in vec3 vN, vW, vL; in vec2 vU; in vec4 vE; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform sampler2D uCarte; uniform vec3 uBase, uBord; uniform float uBrk, uFeu, uGrain, uCoupeL, uFond, uTac; uniform vec4 uCoupe, uMur;
${LUMIERES}
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
void main(){
 if (dot(vW, uMur.xyz) < uMur.w) discard; vec3 D = cameraPosition - vW; float d = max(length(D), 1e-4); D /= d; vec3 N = normalize(vN); if (dot(N, D) < 0.) N = -N; vec2 g = vec2(vL.x + vL.z * .7, vL.y + vL.z * .4) * uGrain; float t = n2(g * 90.) * .6 + n2(g * 31. + 7.) * .4;
 if (uCoupeL > 0.) { float q = clamp((dot(vW, uCoupe.xyz) - uCoupe.w) / uCoupeL, 0., 1.); if (q > 0. && t * .9 + .05 < q) discard; } if (uFond > 0. && t < uFond * 1.05) discard;
 vec3 a = pow(texture(uCarte, vU).rgb, vec3(2.2)); float bord = step(.05, vE.b) * step(vE.b, .3), feu = smoothstep(.35, .5, vE.b); a *= .90 + .20 * t;
 vec3 l = uPAmb[pieceDe(vW)].rgb * mix(.55, 1., smoothstep(.3, .9, vE.r)) + uBase * (.72 + .28 * N.y); for (int i = 0; i < ${NL}; i++) { if (i >= uNL) break; vec3 L; vec3 c = lampe(i, vW, N, L); l += c * (bord > .5 ? .40 : .55 * smoothstep(-.10, .75, dot(N, L))); }
 float m = max(l.r, max(l.g, l.b)); l /= 1. + m * .9; vec3 c = a * l + bord * uBord * (.8 + .4 * t); c = mix(c, a * 1.45 * uFeu, feu * .92);
 c = mix(uBr.rgb, c, exp(-d * uBr.w * uBrk)); s = vec4(sain(c), 1.); sn = vec4(normalize((viewMatrix * vec4(N, 0.)).xyz), -d); }`;
export function papierNoir(carte, o = {}) {
  carte.colorSpace = THREE.NoColorSpace; carte.anisotropy = 8;
  const u = { ...commun, uCarte: { value: carte }, uBase: { value: new THREE.Color(...(o.base || [.02, .018, .018])) }, uBord: { value: new THREE.Color(...(o.bord || [.006, .0052, .0046])) }, uBrk: { value: o.brume ?? .4 }, uFeu: { value: 1 }, uGrain: { value: o.grain ?? 1 }, uCoupe: { value: new THREE.Vector4() }, uCoupeL: { value: 0 }, uMur: { value: new THREE.Vector4(0, 0, 0, 0) }, uFond: { value: 0 }, uSol: { value: -99 }, uGueule: { value: 0 }, uTac: { value: 0 } };
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, vertexShader: VS, fragmentShader: FS }); m.u = u; return m;
}
async function etre(F, nom, o) { const g = await modele(nom, (F.base || 'res/') + 'perso/'), s = clone(g.scene), os = new Map(); let m = null; s.traverse(n => { if (n.isBone) os.set(n.name, n); if (n.isSkinnedMesh) m = n; }); const M = papierNoir(m.material.map, o); m.material = M; m.frustumCulled = false; const b0 = new Map(); os.forEach((b, n) => b0.set(n, b.position.clone())); return { s, m, os, M, b0, x: g.parser.json.extras }; }
// tourne un os pour que son repère de repos (long, normale) prenne ces deux directions du monde
function oriente(b, l0, n0, l, n, k = 1) { const base = (M, a, c) => { v4.copy(a).normalize(); v5.copy(c).addScaledVector(v4, -v4.dot(c)).normalize(); return M.makeBasis(v4, v5, v6.crossVectors(v4, v5)); }; q1.setFromRotationMatrix(base(M1, l, n)); q2.setFromRotationMatrix(base(M2, l0, n0)).invert(); q1.multiply(q2); wq(b.parent, q3).invert(); q3.multiply(q1); k >= 1 ? b.quaternion.copy(q3) : b.quaternion.slerp(q3, k); b.updateMatrixWorld(true); }

// ───────────────────────────── Yiero
/* Horizon : place(x, z, ry), k 0…1 (0 invisible ; .35 la tête et les épaules au-dessus des arbres ; 1 debout, une quarantaine de mètres avec ech 9.6 : le ciel se déchire derrière lui), tourne(k) (la tête vient vers nous par crans), yeux(k) (ils s'ouvrent un par un, puis ceux qui flottent autour).
   École : approche(casier, { sens, haut, large, face }), puis couloir(k) 0…1 (il glisse jusqu'à la porte, s'arrête, se penche), oeil(k) 0…1 (l'œil contre les fentes), repart(k) 0…1. Ou passage(casier, o) : tout seul, à sa vitesse ; .etape, .fini, surEtape(nom). */
const TAILLE = 2.93, COTES = [['G', 1], ['D', -1]], LONG = { G: new V(.6428, -.7660, 0), D: new V(-.6428, -.7660, 0) }, AVANT = new V(0, 0, 1); // le modèle fait 1,50 m ; à cette échelle, 4,40 m pour ech 1
// l'œil géant : la même amande rouge que sur son visage, une fente noire, rien d'autre
const VO = /*glsl*/`out vec3 vP, vN2, vW2; void main(){ vP = position; vN2 = normalize(mat3(modelMatrix) * normal + vec3(0., 1e-9, 0.)); vec4 p = modelMatrix * vec4(position, 1.); vW2 = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`;
const FO = /*glsl*/`precision highp float; in vec3 vP, vN2, vW2; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform vec2 uReg; uniform float uOuv, uPup, uTac, uFeu;
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); } float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
void main(){ vec3 q = normalize(vP); float gr = n2(q.xy * 60.) * .6 + n2(q.xy * 17. + 4.) * .4; vec3 noir = vec3(.0042, .0034, .0034) * (.7 + .6 * gr), rouge = vec3(.62, .020, .022) * (.82 + .36 * gr);
 float x = q.x / .90, b = max(0., 1. - pow(abs(x), 1.75)), h = .50 * b * uOuv, y = q.y + .10 * q.x * uOuv; float in_ = step(abs(x), 1.) * smoothstep(.0, .012, h - abs(y)) * step(0., q.z);
 vec2 e = vec2(q.x - uReg.x * .42, y - uReg.y * .10); float w = (.030 + uPup * .17) * max(0., 1. - pow(abs(e.y) / max(.44 * uOuv, .02), 1.6)); float p = smoothstep(.0, .010, w - abs(e.x));
 vec3 c = mix(noir, rouge * (.72 + .28 * smoothstep(0., .12, h - abs(y))), in_); c = mix(c, vec3(.0016, .0009, .0010), in_ * p); s = vec4(c * uFeu, 1.); sn = vec4(normalize((viewMatrix * vec4(vN2, 0.)).xyz), -distance(cameraPosition, vW2)); }`;
export class Yiero {
  constructor(F, o = {}) { Object.assign(this, { F, o, g: new THREE.Group(), ech: o.ech || 5, k: 0, kT: 0, kY: 0, t: 0, ry: 0, mode: 'horizon', p: new V(), tSac: 1, visible: true, etape: null, fini: false, kO: 0, kC: 0, kR: 0, surEtape: o.surEtape || null }); this.prete = false; }
  async charge() {
    const E = await etre(this.F, 'yiero', { brume: .1 }); Object.assign(this, { m: E.m, os: E.os, b0: E.b0, mat: E.M, u: E.M.u }); this.os.get('racine').scale.setScalar(TAILLE); this.g.add(E.s); this.g.visible = false; this.F.scene.add(this.g); const L = E.x.chaines || []; this.meches = L.map((c, i) => ({ l: c.map(n => this.os.get(n)), pan: /^(pan|cravate)/.test(c[0]), gros: /corne|boucle/.test(c[0]), g: i * 2.399 })); this.flotte = [...this.os.keys()].filter(n => n.startsWith('flotte')).map((n, i) => ({ b: this.os.get(n), p0: this.b0.get(n), i }));
    const mo = this.matO = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VO, fragmentShader: FO, uniforms: { uReg: { value: new THREE.Vector2() }, uOuv: { value: 0 }, uPup: { value: .3 }, uTac: { value: 0 }, uFeu: { value: 1 } } }); this.o1 = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 28), mo); this.o1.userData.sansOmbre = 1; this.o1.visible = false; this.F.scene.add(this.o1); this.prete = true; present(this.voixP = { nom: 'yiero', modele: 'yiero', p: this.p, visible: true, perso: { visage: 1 }, dit: (k, v) => { this.bip = .13; this.bipK = [1, .6, .45, .8, .5, .6, .75, .95][k] ?? .8; } }); return this;
  }
  montre(oui) { this.visible = oui; if (!oui) { this.tais(); this.g.visible = this.o1.visible = false; if (this.lampe) this.lampe.allumee = false; } return this; }
  tais() { this.souf?.stop?.(.8); this.souf = null; if (this.lueur) this.lueur.allumee = false; }
  place(x, z, ry = 0, y = 0) { if (this.mode !== 'horizon') { this.tais(); this.auto = null; this.o1.visible = false; if (this.lampe) this.lampe.allumee = false; } this.mode = 'horizon'; this.ech = this.o.ech || 5.8; this.p.set(x, y, z); this.ry = ry; this.g.scale.setScalar(this.ech); this.u.uGrain.value = .5; this.u.uSol.value = -99; this.u.uMur.value.set(0, 0, 0, 0); this.u.uBase.value.setRGB(.30, .26, .25); this.u.uBord.value.setRGB(.05, .040, .034); this.tSac = 1; return this; }
  tourne(k) { if (k > this.kT + 1e-4 && Math.floor(k * 3 + .45) > Math.floor(this.kT * 3 + .45)) bruit(this.F, 'yiero_tourne', { p: this.oeilP(), v: 1, portee: 200 }); this.kT = k; return this; }
  yeux(k) { this.kY = k; return this; }
  oeilP(o = this.pT ||= new V()) { return this.os ? wp(this.os.get('tete'), o) : o.copy(this.p); }
  neuve() { this.os.forEach((b, n) => { b.quaternion.identity(); b.position.copy(this.b0.get(n)); }); this.g.updateMatrixWorld(true); }
  plie(n, x = 0, y = 0, z = 0) { const b = this.os.get(n); b.quaternion.multiply(q1.setFromEuler(e1.set(x, y, z, 'YXZ'))); e1.order = 'XYZ'; return b; }
  l(x, y, z, o = new V()) { return this.g.localToWorld(o.set(x, y, z).multiplyScalar(TAILLE)); } // un point du dessin (mètres du modèle) dans le monde
  tourneTete(cible, tangage, roulis, k, fort = 1) { const b = this.os.get('tete'); wp(b, v1); v2.copy(cible).sub(v1); const l = Math.atan2(v2.x, v2.z), t = -Math.atan2(v2.y, Math.hypot(v2.x, v2.z)); q1.setFromEuler(e1.set(t * k + tangage, l, roulis, 'YXZ')); e1.order = 'XYZ'; wq(b.parent, q3).invert(); q3.multiply(q1); fort >= 1 ? b.quaternion.copy(q3) : b.quaternion.slerp(q3, fort); b.updateMatrixWorld(true); }
  // les doigts géants : f la première phalange, h la griffe, vers la paume
  doigts(f, h, e = 0, w = 0) { for (let i = 0; i < 4; i++) { const u = w * Math.sin(this.t * 1.7 + i * 1.9); 'abc'.split('').forEach((c, j) => { const b = this.os.get('grand' + i + c + '_D'), d = this.b0.get('grand' + i + (c === 'a' ? 'b' : 'c') + '_D'); b.quaternion.setFromAxisAngle(v1.set(d.y, -d.x, 0).normalize(), -(j ? h : f) * (i === 3 ? .6 : 1) - u * (j ? .7 : 1)); if (!j) b.quaternion.premultiply(q1.setFromAxisAngle(AVANT, e * [-1, 1, 0, -1][i])); }); } }
  // ce qui pend et ce qui se dresse bouge à peine, chacun à son temps ; les yeux s'ouvrent, clignent, dérivent
  vit(v = 1, traine = 0) {
    const t = this.t, y6 = [0, 3, 2, 5, 4, 1]; for (const c of this.meches) c.l.forEach((b, j) => { const a = (c.pan ? .085 : c.gros ? .030 : .055) * v * (1 + j * .5); b.quaternion.setFromEuler(e1.set(Math.sin(t * .9 + c.g + j * .8) * a + (c.pan ? traine * .22 : 0), 0, Math.sin(t * .7 + c.g * 1.7 + j) * a * .8)); });
    for (let i = 0; i < 6; i++) { const o = doux(this.kY * 1.35 - y6[i] * .07, 0, .35) * (1 - lim(this.kO * 2.5)), p = (t * .37 + i * .61) % 5.3, cl = p < .22 && reglages.clignote !== false ? Math.abs(p / .11 - 1) : 1; this.os.get('oeil' + i).scale.set(1, Math.max(.02, o * cl), 1); }
  }
  derive(ouv) { const c = this.F.cam.position, t = this.t; for (const f of this.flotte) { const o = ouv * doux(this.kY * 1.6 - .3 - f.i * .03, 0, .3), p = (t * .29 + f.i * .83) % 6.1; f.b.visible = true; f.b.position.set(f.p0.x + Math.sin(t * .31 + f.i * 2.1) * .018, f.p0.y + Math.sin(t * .43 + f.i * 1.3) * .022, f.p0.z); f.b.scale.set(Math.max(.001, o), Math.max(.001, o * (p < .24 ? Math.abs(p / .12 - 1) : 1)), Math.max(.001, o)); if (o > .001) { f.b.updateWorldMatrix(true, false); wp(f.b, v1); v2.copy(c).sub(v1); q1.setFromEuler(e1.set(-Math.atan2(v2.y, Math.hypot(v2.x, v2.z)), Math.atan2(v2.x, v2.z), Math.sin(f.i * 5) * .12, 'YXZ')); e1.order = 'XYZ'; wq(f.b.parent, q3).invert(); f.b.quaternion.copy(q3.multiply(q1)); } } }
  maj(dt) {
    if (!this.prete) return; const F = this.F; this.t += dt; this.bip = Math.max(0, (this.bip || 0) - dt); { const but = Math.max(this.bip > 0 ? this.bipK : 0, this.mode === 'horizon' ? .55 * lim(this.kY * 1.5 - .5) + 1.1 * (this.coup || 0) : .35 * this.kC); this.gueule = mix(this.gueule || 0, but, 1 - Math.exp(-dt * 16)); this.u.uGueule.value = this.gueule; } if (this.auto) this.avance(dt); if (!this.visible) return; const la = this.mode === 'horizon' ? this.k > .002 : this.kC > 0 && this.kR < 1; this.g.visible = la; if (this.mode === 'ecole') this.majOeil(dt); if (!la) { this.tais(); return; }
    const so = this.mode === 'horizon' ? doux(this.k, .3, 1) : 1; if (so > .05 && !this.souf) this.souf = bruit(F, 'yiero_souffle', { p: this.pS ||= new V(), v: .9, boucle: true, portee: this.mode === 'horizon' ? 160 : 16 }); if (this.souf) { this.oeilP(this.pS); this.souf.vol?.(.9 * so); }
    this.tSac += dt; if (this.mode === 'ecole') this.poseEcole(dt); else { this.kM = mix(this.kM || 0, this.kY > .4 && !(this.tC < 6) ? 1 : 0, 1 - Math.exp(-dt * 2.4)); this.tC = this.tC === undefined ? 9 : this.tC + dt; this.coup = this.tC < .14 ? this.tC / .14 : Math.exp(-(this.tC - .14) * 1.1); this.poseHorizon(); }
  }
  // il abat le bras : à appeler quand la main tombe du ciel
  abat() { this.tC = 0; return this; }
  // ── à l'horizon : il se déplie derrière les arbres, voûté, les bras pendants ; quand ses yeux s'ouvrent il lève la main géante, puis l'abat
  poseHorizon() {
    const F = this.F, c = F.cam.position, t = this.t, k = this.k, f = lim(k / .4), D = doux(k, .32, 1), d = Math.hypot(this.p.x - c.x, this.p.z - c.z), o = n => this.os.get(n), w = Math.sin(t * .21); this.u.uBrk.value = -Math.log(mix(.015, this.o.net ?? .93, f * f)) / Math.max(1, d * commun.uBr.value.w);
    this.g.position.copy(this.p); this.g.position.y -= (1 - D) * .58 * 1.5 * TAILLE * this.ech; const face = Math.atan2(c.x - this.p.x, c.z - this.p.z); this.g.rotation.y = this.ry + mix(0, Math.atan2(Math.sin(face - this.ry), Math.cos(face - this.ry)), .8 * D); this.neuve(); o('aureole').scale.setScalar(Math.max(.001, doux(k, .55, 1)));
    const kM = this.kM || 0, co = this.coup || 0, vo = 1 - D, so = Math.sin(t * .9), le = kM * (1 - co), pl = 1 - doux(this.kT); this.plie('bassin', .02 + .22 * vo, w * .05, Math.sin(t * .33) * .025); this.plie('colonne', .06 + .42 * vo + .02 * so + .26 * co - .10 * le, .10 * pl * w, Math.sin(t * .33 + .6) * .03); this.plie('torse', .08 + .30 * vo + .025 * so + .22 * co - .06 * le, .16 * le - .20 * co, Math.sin(t * .33 + 1.1) * .03); this.plie('epaule_D', 0, 0, -.04 - .025 * so - .30 * le); this.plie('epaule_G', 0, 0, .04 + .025 * so); this.g.updateMatrixWorld(true);
    { const q = this.kT * 3, n = Math.floor(Math.min(q, 2.999)), a = (n + doux(q - n, .45, .95)) / 3, l = face + (1 - a) * (this.o.profil ?? 1.6); wp(o('tete'), v4); v3.set(this.p.x + Math.sin(l) * 60, v4.y - 6 - 14 * a, this.p.z + Math.cos(l) * 60); this.tourneTete(v3.clone(), .04, (a - .5) * -.10 + Math.sin(t * .17) * .02, 1); } // elle vient par crans, comme quelque chose de rouillé
    // la main géante devant lui, griffes ouvertes ; l'autre pend, un peu écartée
    const av = v => this.l(0, 0, 1, new V()).sub(this.l(0, 0, 0, new V())).normalize().multiplyScalar(v), dr = v => this.l(1, 0, 0, new V()).sub(this.l(0, 0, 0, new V())).normalize().multiplyScalar(v), b = Math.sin(t * .33) * .02; o('main_D').scale.setScalar(1.02);
    const pend = this.l(-.40 + b, .60 - b, .10 + .05 * so), haut = this.l(-.46, 1.72 + b * 2, .10), bas = this.l(-.10, .62, .78), M = pend.lerp(haut, doux(le)).lerp(bas, co);
    atteint(o('bras_D'), o('avant_D'), o('main_D'), M, new V().add(dr(-1)).add(av(-.35)).setY(.15)); { const L0 = new V(0, -1, 0).add(dr(-.12)).add(av(.08)), L1 = new V(0, 1, 0).add(av(.45)).add(dr(-.1)), L2 = new V(0, -.75, 0).add(av(.8)); oriente(o('main_D'), LONG.D, AVANT, L0.lerp(L1, doux(le)).lerp(L2, co), av(1).setY(-.35 * le)); } this.doigts(mix(-.22, .10, le) - .25 * co, mix(-.34, .06, le) - .2 * co, .02 + .12 * le, .06);
    atteint(o('bras_G'), o('avant_G'), o('main_G'), this.l(.385 - b, .60 + b, .08 + .06 * Math.sin(t * .9 + 1)), new V().add(dr(1)).add(av(-.4)).setY(.1)); oriente(o('main_G'), LONG.G, AVANT, new V(0, -1, 0).add(dr(.08)).add(av(.12 + .05 * so)), av(1).add(dr(-.25))); this.vit(1); this.derive(doux(k, .6, 1)); this.g.updateMatrixWorld(true);
  }
  // ── dans l'école : trop grand pour le couloir, il glisse, la tête baissée sous le plafond ; la main géante se plante devant lui et le tire
  approche(cas, o = {}) {
    if (this.mode !== 'ecole') this.tais(); this.mode = 'ecole'; const p = Array.isArray(cas.p) ? cas.p : cas.p.toArray(), l = cas.l ?? 0, f = new V(-Math.sin(l), 0, -Math.cos(l)), E = this.F.espace; const face = o.face ?? cas.face ?? .34, a = new V(p[0], p[1] + 1.2, p[2]).addScaledVector(f, face + .15), r = E.rayon?.(a, f, 6), large = o.large ?? lim((r?.d ?? 2.2) + .15, 1.5, 4), r2 = E.rayon?.(a, HAUT, 6), pc = E.pieces?.find(q => a.x > q.x0 && a.x < q.x1 && a.z > q.z0 && a.z < q.z1 && a.y > q.y0 && a.y < q.y1), haut = o.haut ?? lim(r2 ? r2.d + 1.2 : pc ? pc.y1 - p[1] : 3, 2.4, 4.2), sens = o.sens ?? 1;
    this.c = { p: new V(...p), f, face, large, haut, y: cas.y ?? 1.5, dir: new V(Math.cos(l), 0, -Math.sin(l)).multiplyScalar(sens), O: new V(p[0], p[1], p[2]).addScaledVector(f, face + large * .5) }; this.ech = o.ech ?? haut * 1.03 / (1.5 * TAILLE); this.ry = Math.atan2(this.c.dir.x, this.c.dir.z); this.g.scale.setScalar(this.ech); this.u.uGrain.value = 1; this.u.uBrk.value = .6; this.u.uSol.value = p[1]; this.u.uMur.value.set(f.x, 0, f.z, f.x * p[0] + f.z * p[2] + face + .012); /* rien de lui ne traverse la rangée de casiers */ this.u.uBase.value.setRGB(.012, .010, .010); this.u.uBord.value.setRGB(.010, .0084, .0072); this.kC = this.kO = this.kR = 0; this.pas = null; this.s0 = null; this.loin = o.loin ?? 9; this.kY = 1; this.reg = { x: 0, y: 0, tx: 0, ty: 0, t: 0, cl: 0 }; return this;
  }
  couloir(k) { this.kC = k; return this; }
  oeil(k) { this.kO = k; return this; }
  repart(k) { this.kR = k; return this; }
  // tout le passage à sa vitesse : il arrive (6 s), s'arrête (1,3), se penche (1,7), l'œil (4,2), se retire (1,2), repart (5)
  passage(cas, o = {}) { this.approche(cas, o); this.auto = { t: 0, D: { arrive: 6, arret: 1.3, penche: 1.7, oeil: 4.2, retire: 1.2, part: 5, ...(o.durees || {}) } }; this.etape = null; this.fini = false; this.surEtape = o.surEtape || this.surEtape; return this; }
  avance(dt) {
    const a = this.auto; a.t += dt; let t = a.t, e = null; for (const n in a.D) { if (t < a.D[n]) { e = n; break; } t -= a.D[n]; } if (!e) { this.auto = null; this.fini = true; this.kR = 1; this.etape = 'fini'; this.surEtape?.('fini'); return; } if (e !== this.etape) { this.etape = e; this.surEtape?.(e); } const x = t / a.D[e];
    if (e === 'arrive') this.kC = .001 + .62 * (1 - Math.pow(1 - x, 1.5)); else if (e === 'arret') this.kC = .621; else if (e === 'penche') this.kC = mix(.621, 1, x); else if (e === 'oeil') { this.kC = 1; this.kO = Math.min(doux(x, 0, .10), 1 - doux(x, .93, 1)); } else if (e === 'retire') { this.kO = 0; this.kC = mix(1, .621, x); } else { this.kC = .621; this.kR = x * x * (1.6 - .6 * x); }
  }
  poseEcole(dt) {
    this.u.uMur.value.w = this.c.f.x * this.c.p.x + this.c.f.z * this.c.p.z + this.c.face + .012 + .42 * this.kO; const F = this.F, C = this.c, H = C.haut, t = this.t, k = this.kC, s = k < .62 ? -this.loin * (1 - k / .62) : this.kR * this.loin, pe = doux(k, .66, 1); if (this.s0 === null) this.s0 = s; const vit = lim((s - this.s0) / Math.max(dt, 1e-3), -4, 4); this.s0 = s; this.vL = mix(this.vL || 0, vit, .15); const o = n => this.os.get(n), u = this.ech * TAILLE;
    // repère du couloir : z le long, y en haut, c vers le casier
    const G = (z, y, c, q = new V()) => q.copy(C.O).addScaledVector(C.dir, z).addScaledVector(C.f, -c).setY(C.p.y + y), x0 = -C.large * .10, tour = Math.atan2(-C.f.x, -C.f.z), dl = Math.atan2(Math.sin(tour - this.ry), Math.cos(tour - this.ry)); G(s, 0, x0, this.g.position); this.g.rotation.y = this.ry + dl * .86 * pe; this.neuve(); o('aureole').scale.setScalar(.001); for (const f of this.flotte) f.b.scale.setScalar(.001);
    const bal = Math.sin(t * 1.5) * lim(Math.abs(this.vL)) * .05; o('bassin').scale.set(mix(.84, 1, .3 * pe), 1, .90); this.plie('bassin', .05 + .16 * pe, 0, bal); this.plie('colonne', .16 + .46 * pe, 0, -bal * 1.4); this.plie('torse', .22 + .30 * pe, 0, bal * .6); this.plie('cou', .10 + .06 * pe, 0, 0); this.g.updateMatrixWorld(true);
    // la tête regarde devant ; à l'arrêt elle écoute ; puis le visage vient se coller aux fentes
    const fente = v3.copy(C.p).setY(C.p.y + C.y).clone(), but = G(s + 3, 1.35, x0).lerp(fente, doux(k, .635, .80) * (1 - lim(this.kR * 6))); if (pe > 0) { const T = fente.clone().addScaledVector(C.f, C.face + .125 * u + .30).setY(C.p.y + C.y - .185 * u), h = wp(o('tete'), new V()); this.g.position.add(T.sub(h).multiplyScalar(pe)); this.g.updateMatrixWorld(true); }
    this.tourneTete(but, .04, Math.sin(t * .7) * .05 + pe * .16 * Math.sign(dl || 1), .8);
    // la main géante : plantée au sol, elle attend qu'il arrive, puis repart devant ; à l'arrêt elle se pose sur la porte, à côté des fentes
    const L2 = C.large * .5 - .05, P = this.pas ||= { p: G(s + .75, 0, x0 + .30), de: new V(), a: new V(), v: -1, z: s }, idee = z => G(z + .95 * Math.sign(vit || 1), 0, x0 + .28 * Math.sin(z * 3.1)); if (P.v < 0) { if (Math.abs(s - P.z) > .85) { P.v = 0; P.de.copy(P.p); P.z = s + Math.sign(s - P.z) * .5; P.a.copy(idee(P.z)); } } else { P.v += dt / .42; const w = doux(P.v); P.p.lerpVectors(P.de, P.a, w); P.p.y += Math.sin(PI * w) * .55; if (P.v >= 1) { P.v = -1; P.p.copy(P.a); bruit(F, 'ombre_glisse', { p: P.p.clone(), v: .8, r: hz(.5, .65) }); this.surPas?.(P.p); } }
    const lat = C.f.clone().multiplyScalar(-1), porte = pe * (1 - lim(this.kR * 5)), av = C.dir, pg = P.p.clone().add(v1.set(0, .60 * u * .72, 0)).addScaledVector(av, -.10 * u), pp = C.p.clone().addScaledVector(C.f, C.face + .10 * u).addScaledVector(av, -.80).setY(C.p.y + C.y + .30 * u); o('main_D').scale.setScalar(1.06);
    atteint(o('bras_D'), o('avant_D'), o('main_D'), pg.lerp(pp, porte), av.clone().multiplyScalar(-.5).addScaledVector(C.f, .8).setY(.5)); oriente(o('main_D'), LONG.D, AVANT, new V(0, -1, 0).addScaledVector(av, mix(.30, .30, porte)).addScaledVector(lat, .12 * porte), av.clone().multiplyScalar(-(1 - porte)).addScaledVector(lat, porte).setY(-.1)); this.doigts(mix(-.12, -.30, porte), mix(-.10, -.38, porte), .10, .05);
    atteint(o('bras_G'), o('avant_G'), o('main_G'), this.l(.36, .60, .16), this.l(1, 0, -.4).sub(this.l(0, 0, 0)).normalize()); oriente(o('main_G'), LONG.G, AVANT, new V(0, -1, 0).addScaledVector(av, .15), av.clone()); this.vit(1.3, -lim(this.vL, -1.5, 1.5)); this.g.updateMatrixWorld(true);
    this.F.lum?.bouge?.(H0.copy(G(s, H * .6, 0)), 1.8);
    // ses yeux éclairent le mur d'en face, d'un rouge sale qui avance avec lui : derrière les fentes, il se découpe dessus
    const l = this.lueur ||= F.lum?.ajoute({ nom: 'lueur', type: 'cone', p: new V(), d: new V(), couleur: new THREE.Color(1, .10, .05), force: 0, portee: 5.5, cone: 150, ombre: false, prio: 4 }); if (l) { const v = lim(k * 5) * (1 - lim(this.kR * 1.3)); l.allumee = v > .02; l.force = v * (1.5 - .75 * this.kO); l.p.copy(G(s + .15, H * .56, -C.large * .10)); l.d.copy(C.f).addScaledVector(C.dir, .25).normalize(); }
  }
  majOeil(dt) {
    const C = this.c, k = this.kO, u = this.matO.uniforms, r = this.reg, o = this.o1; o.visible = k > .01 && this.visible; if (this.o.lampe !== false) { if (k > .01 && !this.lampe) this.lampe = this.F.lum?.ajoute({ nom: 'oeil', type: 'point', p: new V(), couleur: new THREE.Color(1, .05, .03), force: 0, portee: 1.6, ombre: false, allumee: false }); if (this.lampe) { this.lampe.allumee = k > .05; this.lampe.force = k * .42; } } if (!o.visible) return;
    const R = .50, d = C.face + R + .035 + (1 - k) * .5; o.scale.setScalar(R); o.position.copy(C.p).addScaledVector(C.f, d).setY(C.p.y + C.y + (1 - k) * .12 + Math.sin(this.t * 1.1) * .004); o.rotation.y = Math.atan2(-C.f.x, -C.f.z); if (this.lampe) this.lampe.p.copy(o.position).addScaledVector(C.f, -R - .03);
    // il cherche, par saccades ; puis il trouve
    if ((r.t -= dt) < 0) { r.n = (r.n || 0) + 1; const trouve = r.n > 4; r.tx = trouve ? 0 : hz(-.55, .55); r.ty = trouve ? 0 : hz(-.32, .28); r.t = trouve ? 9 : hz(.28, .75); if (r.n === 3) r.cl = 1; } if (k < .05) r.n = 0; const v = 1 - Math.exp(-dt * 26); r.x += (r.tx - r.x) * v; r.y += (r.ty - r.y) * v; r.cl = Math.max(0, r.cl - dt * 4.5); const cl = Math.sin(PI * r.cl); u.uReg.value.set(r.x, r.y); u.uOuv.value = doux(k, .3, 1) * (1 - cl); r.pu = mix(r.pu ?? .5, r.n > 4 ? .16 : .55, 1 - Math.exp(-dt * (r.n > 4 ? 9 : 2))); u.uPup.value = r.pu; u.uTac.value = horloge(this.t); u.uFeu.value = 1;
  }
  etat() { return { mode: this.mode, k: this.k, kT: this.kT, kY: this.kY, p: this.p.toArray(), ry: this.ry }; }
  libere() { this.tais(); this.g.removeFromParent(); this.o1?.removeFromParent(); this.o1?.geometry.dispose(); this.matO?.dispose(); this.mat?.dispose(); this.m?.skeleton.dispose(); for (const l of [this.lampe, this.lueur]) if (l) this.F.lum.retire?.(l); if (this.voixP) parti(this.voixP); this.prete = false; }
}

// ───────────────────────────── la main
/* abat(p, ry, { force, reste }) : elle tombe du ciel sur p en 0,35 s, doigts tournés vers ry, soulève les papiers, reste, gratte, remonte. surImpact(p).
   agrippe(p, ry, { ech }) : elle sort du noir au ras du sol, venant de derrière (elle pointe vers ry), et se ferme sur la cheville ; p est suivi tant qu'elle tient. tire(k) la tend. lache() : elle s'ouvre et repart dans le noir. etat : 'tombe' 'posee' 'monte' 'sort' 'tient' 'lache' ou null. */
// le modèle : trois doigts et un pouce, comme sur le dessin ; [travers, long, écart, phalange, phalange, griffe]
const DOIGTS = [[.31, .86, -.34, .52, .47, .92], [0, .98, 0, .57, .52, 1.0], [-.31, .86, .34, .52, .47, .92]];
export class Main {
  constructor(F, o = {}) { Object.assign(this, { F, o, etat: null, t: 0, p: new V(), ry: 0, surImpact: o.surImpact || null, kTire: 0, id: Math.random() }); this.prete = false; }
  async charge() { const E = await etre(this.F, 'yiero_main', { brume: .5, grain: .22 }); this.mat = E.M; this.u = E.M.u; this.m = E.m; this.os = E.os; this.u.uBase.value.setRGB(.05, .040, .038); this.g = new THREE.Group(); this.g.add(E.s); this.g.visible = false; this.F.scene.add(this.g); this.papiers = new Papiers(this.F); this.prete = true; return this; }
  taille(e) { this.ech = e; this.g.scale.setScalar(e); }
  abat(p, ry = 0, o = {}) { Object.assign(this, { etat: 'tombe', t: 0, ry, m_: { force: 1, reste: 1.1, ...o } }); this.p.set(p.x ?? p[0], p.y ?? p[1] ?? 0, p.z ?? p[2]); this.taille(o.ech ?? 1.9); this.u.uCoupe.value.set(0, 1, 0, this.p.y + (o.cime ?? 11)); this.u.uCoupeL.value = 7; this.u.uFond.value = 0; this.u.uSol.value = this.p.y; this.g.visible = true; this.pose(); return this; }
  agrippe(p, ry = 0, o = {}) { Object.assign(this, { etat: 'sort', t: 0, ry, m_: { ...o }, cible: p, kTire: 0 }); this.p.set(p.x ?? p[0], p.y ?? p[1] ?? 0, p.z ?? p[2]); this.taille(o.ech ?? .40); this.u.uCoupeL.value = 1.5; this.u.uFond.value = 0; this.u.uSol.value = this.p.y; this.g.visible = true; this.pose(); return this; }
  tire(k) { this.kTire = k; return this; }
  bord(c) { this.u.uBord.value.setRGB(.012 + (c?.[0] || 0), .010 + (c?.[1] || 0), .009 + (c?.[2] || 0)); return this; } // le liseré : de quoi la voir venir sur du noir
  lache() { if (this.etat === 'tient' || this.etat === 'sort') { this.etat = 'lache'; this.t = 0; bruit(this.F, 'ombre_cri', { p: this.p, v: .5, r: .6 }); } return this; }
  cache() { this.etat = null; if (this.g) this.g.visible = false; if (this.papiers) this.papiers.m.visible = false; return this; }
  // les doigts : f flexion de la première phalange, g et h des suivantes, e écartement, w vie
  doigts(f, g, h, e = 1, w = 0) { DOIGTS.forEach(([, , ec], i) => { const o = j => this.os.get('d' + i + j).quaternion, b = w * Math.sin(this.t * 9 + i * 2.1), a = new V(Math.cos(ec), 0, Math.sin(ec)); const d = Math.max(0, e - 1); q1.setFromAxisAngle(HAUT, -ec * (e - 1) + [.20, .62, -.10][i] * Math.min(1, d)); /* la main s'écrase de travers : l'œil passe entre les doigts */ o(1).copy(q1).multiply(q2.setFromAxisAngle(a, f + b + i * .03 + [0, .16, -.10][i] * Math.min(1, d))); o(2).setFromAxisAngle(a, g + b * .6); o(3).setFromAxisAngle(a, h); }); }
  pouce(a, b, c) { const x = v1.set(.74, 0, -.67); this.os.get('t1').quaternion.setFromAxisAngle(HAUT, -b).multiply(q1.setFromAxisAngle(x, a)); this.os.get('t2').quaternion.setFromAxisAngle(x, c); this.os.get('t3').quaternion.setFromAxisAngle(x, c); }
  bras(P) { const N = ['a1', 'a2', 'a3', 'a4', 'a5']; for (const n of N) this.os.get(n).quaternion.identity(); this.g.updateMatrixWorld(true); for (let i = 0; i < 4; i++) vers(this.os.get(N[i]), this.os.get(N[i + 1]), P[i]); }
  maj(dt) {
    if (!this.prete) return; this.papiers.maj(dt); if (!this.etat) return; this.t += dt; const t = this.t, e = this.etat; if (e === 'tombe' && t >= .35) { this.etat = 'posee'; this.t = 0; bruit(this.F, 'main_abat', { p: this.p, v: 1, portee: 60 }); this.papiers.jette(this.p, this.m_.force); if (this.F.joueur) { const d = Math.hypot(this.p.x - joueurDe(this.F).x, this.p.z - joueurDe(this.F).z); this.F.joueur.secoue = Math.max(this.F.joueur.secoue || 0, 1.2 * lim(1.5 - d / 12)); } this.surImpact?.(this.p); }
    else if (e === 'posee' && t > this.m_.reste) { this.etat = 'monte'; this.t = 0; } else if (e === 'monte' && t > 1.6) { this.etat = null; this.g.visible = false; return; } else if (e === 'sort' && t > .26) { this.etat = 'tient'; this.t = 0; bruit(this.F, 'main_agrippe', { p: this.p, v: 1 }); if (this.F.joueur) this.F.joueur.secoue = Math.max(this.F.joueur.secoue || 0, .7); this.m_.surPrise?.(this); } else if (e === 'lache' && t > .75) { this.etat = null; this.g.visible = false; return; }
    this.pose(); this.u.uTac.value = horloge(this.F.t || t) + 3; H0.copy(this.p); H0.y += 1; this.F.lum?.bouge?.(H0, 3 * this.ech);
  }
  pose() {
    const t = this.t, e = this.etat, E = this.ech, g = this.g, d = v6.set(Math.sin(this.ry), 0, Math.cos(this.ry)).clone(), dr = new V(Math.cos(this.ry), 0, -Math.sin(this.ry)), at = (z, y, x = 0) => new V().copy(g.position).addScaledVector(d, z * E).addScaledVector(dr, x * E).setY(this.p.y + y * E);
    if (e === 'tombe' || e === 'posee' || e === 'monte') {
      const u = e === 'tombe' ? lim(t / .35) : 1, haut = e === 'tombe' ? 7.5 * (1 - u * u) : e === 'monte' ? 9 * Math.pow(t / 1.6, 2.2) : 0, reb = e === 'posee' ? Math.exp(-t * 10) * Math.sin(t * 26) * .10 : 0, gr = e === 'posee' ? doux(t, .40, this.m_.reste) : e === 'monte' ? 1 : 0, y = mix(.40, .84, gr) + reb + haut, inc = mix(-.15, .30, e === 'tombe' ? u : 1) + (e === 'monte' ? .5 * lim(t * 2) : 0);
      g.position.copy(this.p).addScaledVector(d, (-1.35 + gr * .10) * E); g.position.y = this.p.y + y * E; g.rotation.set(e === 'tombe' ? -.55 * (1 - u) : mix(0, -.12, gr) + inc * .15 * gr, this.ry, e === 'tombe' ? .25 * (1 - u) : gr * .16, 'YXZ'); g.updateMatrixWorld(true);
      if (e === 'tombe') { this.doigts(mix(-.30, -.20, u), mix(.45, .10, u), mix(.45, .12, u), mix(1.3, 2.1, u)); this.pouce(-.2, .2, .2); } else if (e === 'monte') { const m = lim(t * 2.4); this.doigts(mix(-.10, .55, m), mix(.92, .45, m), mix(.80, .35, m), mix(1.5, 1, m), .03); this.pouce(mix(.55, .8, m), .2, .4); } else { const c = 1 - Math.exp(-t * 30); this.doigts(mix(mix(-.20, -.15, c), -.26, gr), mix(mix(.10, .62, c), 1.0, gr), mix(mix(.12, .50, c), .85, gr), mix(1.9, 1.35, gr), gr > .05 ? .014 : 0); this.pouce(mix(mix(-.2, .06, c), .50, gr), mix(.1, .3, gr), mix(.05, .55, gr)); }
      { const l = 1 - gr * .3; this.bras([at(-1.75 * l, y + 1.0), at(-3.0 * l, y + 2.7, .2), at(-3.7 * l, y + 5.0, .5), at(-3.6 * l, y + 7.8, .4)]); } if (e !== 'monte') this.auSol();
    } else {
      if (e === 'tient' && this.cible) { const c = this.cible; this.p.set(c.x ?? c[0], c.y ?? c[1] ?? 0, c.z ?? c[2]); } const s = e === 'sort' ? 1 - doux(t, 0, .20) : e === 'lache' ? doux(t, .10, .75) * 1.2 : 0, f = e === 'sort' ? doux(t, .17, .26) : e === 'lache' ? 1 - doux(t, 0, .10) : 1, tr = e === 'tient' ? (Math.exp(-((t % 1.1)) * 7) * .10 + this.kTire * .10) : 0;
      g.position.copy(this.p).addScaledVector(d, -(.86 + s * 13 + tr) * E).addScaledVector(dr, -.30 * E); g.position.y = this.p.y + (.52 + .10 * s) * E; g.rotation.set(.12, this.ry, .80, 'YXZ'); g.updateMatrixWorld(true);
      this.doigts(mix(-.25, .58, f), mix(.25, 1.10, f), mix(.2, 1.15, f), mix(1.8, .55, f), e === 'tient' ? .012 : .05); this.pouce(mix(-.4, .75, f), mix(.6, -.1, f), mix(.1, .75, f)); this.u.uCoupe.value.set(-d.x, 0, -d.z, -d.x * this.p.x - d.z * this.p.z + 1.25); const w = Math.sin(t * 5) * .1; this.bras([at(-2.1, .26, .05 + w * .4), at(-4.1, .55, -.25), at(-6.4, .22, .25 - w), at(-9, .3, 0)]); if (e === 'lache') this.u.uFond.value = doux(t, .30, .75) * .98;
    }
  }
  // le bout des doigts ne s'enfonce pas : chaque phalange du bout s'arrête au sol
  auSol() { for (let i = 0; i < 3; i++) { const b = this.os.get('d' + i + 3); for (let k = 0; k < 6; k++) { b.updateWorldMatrix(true, false); const c = DOIGTS[i][5], s = DOIGTS[i][2]; v1.set(-Math.sin(s) * c * 1.3, -.09, Math.cos(s) * c * 1.3).applyMatrix4(b.matrixWorld); wp(b, v2); const y = Math.min(v1.y, v2.y) - this.p.y; if (y > -.01) break; const a = this.os.get('d' + i + (v2.y < v1.y ? 1 : k % 2 + 1)); q1.setFromAxisAngle(v3.set(Math.cos(s), 0, Math.sin(s)), y / (1.1 * this.ech)); a.quaternion.multiply(q1); } } }
  libere() { this.g?.removeFromParent(); this.mat?.dispose(); this.m?.skeleton.dispose(); this.papiers?.libere(); this.prete = false; }
}
