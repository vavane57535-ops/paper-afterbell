// Lampes du jeu : une seule table d'uniformes et un seul atlas d'ombres, partagés par le décor et les personnages.
// Une lampe « point » éclaire dans les six directions, un « cone » devant elle, une « lune » en rayons parallèles.
// Les ombres sont gardées en mémoire et redessinées seulement quand quelque chose a bougé devant la lampe.
import * as THREE from 'three';

export const NL = 9; // lampes visibles en même temps
const GRILLE = 8;    // l'atlas est un damier de 8 × 8 tuiles
const v4 = () => Array.from({ length: NL }, () => new THREE.Vector4());

export const commun = {
  uLP: { value: v4() }, uLC: { value: v4() }, uLD: { value: v4() }, uLR: { value: v4() }, uLM: { value: Array.from({ length: NL }, () => new THREE.Matrix4()) },
  uNL: { value: 0 }, uAtlas: { value: null }, uPas: { value: 1 / 4096 },
  uBr: { value: new THREE.Vector4(.012, .014, .019, .03) }, // brume : couleur, densité
  uT: { value: 0 }, uHaut: { value: 900 }, uGam: { value: 1 }, uCle: { value: new THREE.Vector4(0, 0, 0, 0) },
  uPieces: { value: Array.from({ length: 10 }, () => new THREE.Vector4(9999, 9999, 9999, 9999)) }, // xmin, zmin, xmax, zmax
  uPAmb: { value: Array.from({ length: 11 }, () => new THREE.Vector4(.01, .01, .012, 0)) },       // lumière diffuse de chaque pièce ; la 11e est le dehors
  uPlafond: { value: 2.6 },
};

export const LUMIERES = /*glsl*/`
uniform vec4 uLP[${NL}], uLC[${NL}], uLD[${NL}], uLR[${NL}]; uniform mat4 uLM[${NL}]; uniform int uNL;
uniform highp sampler2DShadow uAtlas; uniform float uPas, uPlafond; uniform vec4 uBr, uPieces[10], uPAmb[11];
float lisOmbre(vec2 u, vec4 r, float z){ // quatre lectures dans la tuile, sans déborder sur la voisine
  vec2 a = r.xy + uPas * 1.5, b = r.xy + r.z - uPas * 1.5, q = r.xy + u * r.z; float e = uPas, s = 0.;
  s += texture(uAtlas, vec3(clamp(q + vec2(-e, -e * .4), a, b), z)); s += texture(uAtlas, vec3(clamp(q + vec2(e * .4, -e), a, b), z));
  s += texture(uAtlas, vec3(clamp(q + vec2(e, e * .4), a, b), z)); s += texture(uAtlas, vec3(clamp(q + vec2(-e * .4, e), a, b), z)); return s * .25; }
float ombreDe(int i, vec3 w, vec3 n){
  float t = uLC[i].w; if (uLR[i].z <= 0.) return 1.;
  if (t < .5) { // point : la face du cube où tombe le rayon
    vec3 v = w + n * .035 - uLP[i].xyz, a = abs(v); float m; int f; vec2 u;
    if (a.x >= a.y && a.x >= a.z) { m = a.x; f = v.x > 0. ? 0 : 1; u = vec2(v.x > 0. ? v.z : -v.z, v.y); }
    else if (a.z >= a.y) { m = a.z; f = v.z > 0. ? 2 : 3; u = vec2(v.z > 0. ? -v.x : v.x, v.y); }
    else { m = a.y; f = v.y > 0. ? 4 : 5; u = vec2(v.x, v.y > 0. ? v.z : -v.z); }
    float k = uLR[i].w, N = .05, F = uLP[i].w; u = u / m * k * .5 + .5; float z = ((F + N) / (F - N) - 2. * F * N / ((F - N) * m)) * .5 + .5 - .0006;
    int id = int(uLR[i].x) + f; return lisOmbre(u, vec4(float(id % ${GRILLE}) / ${GRILLE}., float(id / ${GRILLE}) / ${GRILLE}., 1. / ${GRILLE}., 0.), z); }
  vec4 p = uLM[i] * vec4(w + n * (t > 1.5 ? .05 : .03), 1.); vec3 q = p.xyz / p.w * .5 + .5; if (p.w < 0. || q.x < 0. || q.y < 0. || q.x > 1. || q.y > 1. || q.z > 1.) return t > 1.5 ? 1. : 0.;
  return lisOmbre(q.xy, uLR[i], q.z - (t > 1.5 ? .0009 : .0004)); }
vec3 lampe(int i, vec3 w, vec3 n, out vec3 L){
  float t = uLC[i].w; if (t > 1.5) { L = -uLD[i].xyz; return uLC[i].rgb * ombreDe(i, w, n); }
  vec3 v = uLP[i].xyz - w; float d = length(v); L = v / max(d, 1e-3); if (d > uLP[i].w) return vec3(0.);
  float a = max(1. - pow(d / uLP[i].w, 4.), 0.); a = a * a / (d * d * .30 + .55);
  if (t > .5) { float c = dot(-L, uLD[i].xyz), q = clamp((c - uLD[i].w) / (1. - uLD[i].w), 0., 1.); a *= smoothstep(0., .34, q) * .72 + smoothstep(.5, 1., q) * .5; }
  if (a < .0008) return vec3(0.); return uLC[i].rgb * a * ombreDe(i, w, n); }
int pieceDe(vec3 w){ if (w.y > uPlafond + .1) return 10; for (int i = 0; i < 10; i++) { vec4 p = uPieces[i]; if (w.x > p.x && w.x < p.z && w.z > p.y && w.z < p.w) return i; } return 10; }
vec3 brume(vec3 c, vec3 w, vec3 cam){ float d = distance(w, cam); return mix(uBr.rgb, c, exp(-d * uBr.w)); }`;

const VS = `#include <common>
#include <skinning_pars_vertex>
void main(){ vec3 transformed = position;
#include <skinbase_vertex>
#include <skinning_vertex>
 gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(transformed, 1.); }`;
const DIRS = [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0], [0, -1, 0]].map(d => new THREE.Vector3(...d)), HAUTS = [[0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 0, 1], [0, 0, -1]].map(d => new THREE.Vector3(...d));
const T = new THREE.Vector3(), U = new THREE.Vector3();

export class Lampe {
  constructor(o) { Object.assign(this, { type: 'point', p: new THREE.Vector3(), d: new THREE.Vector3(0, -1, 0), couleur: new THREE.Color(1, 1, 1), force: 1, portee: 8, cone: 40, ombre: true, allumee: true, niveau: 1, taille: 1 }, o); this.sale = 63; this.tuile = -1; this.mat = new THREE.Matrix4(); }
  get actif() { return this.allumee && this.niveau > .003 && this.force > 0; }
  salit() { this.sale = 63; }
}

export class Lumieres {
  constructor(R, tuile = 512) { this.R = R; this.liste = []; this.places = new Array(GRILLE * GRILLE).fill(null); this.mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'void main(){ gl_FragColor = vec4(1.); }', colorWrite: false, side: THREE.DoubleSide }); this.camP = new THREE.PerspectiveCamera(92, 1, .05, 10); this.camO = new THREE.OrthographicCamera(-1, 1, 1, -1, .5, 100); this.resolution(tuile); }
  resolution(t) {
    if (this.tuile === t) return; this.tuile = t; this.rt?.depthTexture.dispose(); this.rt?.dispose(); const n = t * GRILLE, rt = this.rt = new THREE.WebGLRenderTarget(n, n, { depthBuffer: true }), d = rt.depthTexture = new THREE.DepthTexture(n, n, THREE.UnsignedIntType);
    d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; for (const l of this.liste) l.salit();
  }
  ajoute(o) {
    const l = o instanceof Lampe ? o : new Lampe(o); this.liste.push(l); if (!l.ombre) return l; const n = l.type === 'point' ? 6 : l.taille * l.taille, P = this.places;
    if (l.type === 'point') { for (let i = 0; i + 6 <= P.length; i++) if (P.slice(i, i + 6).every(x => !x)) { P.fill(l, i, i + 6); l.tuile = i; break; } }
    else for (let i = 0; i < P.length && l.tuile < 0; i++) { const x = i % GRILLE, y = i / GRILLE | 0; if (x + l.taille > GRILLE || y + l.taille > GRILLE) continue; const L = []; for (let a = 0; a < l.taille; a++) for (let b = 0; b < l.taille; b++) L.push((y + b) * GRILLE + x + a); if (L.every(k => !P[k])) { L.forEach(k => P[k] = l); l.tuile = i; } }
    if (l.tuile < 0) { console.warn('plus de place pour l’ombre de', l.nom, n); l.ombre = false; } return l;
  }
  libere() { this.liste = []; this.rt.depthTexture.dispose(); this.rt.dispose(); }
  retire(l) { this.liste = this.liste.filter(x => x !== l); this.places = this.places.map(x => x === l ? null : x); }
  // quelque chose a bougé en p (rayon r) : seules les faces concernées seront redessinées
  bouge(p, r = 1) {
    for (const l of this.liste) { if (!l.ombre || !l.actif) continue; if (l.type === 'lune') { l.sale = 63; continue; } T.copy(p).sub(l.p); const d = T.length(); if (d - r > l.portee) continue; if (l.type === 'cone') { l.sale = 63; continue; }
      for (let f = 0; f < 6; f++) { const m = T.dot(DIRS[f]); U.copy(T).addScaledVector(DIRS[f], -m); if (m + r * 1.5 > 0 && Math.max(Math.abs(U.x), Math.abs(U.y), Math.abs(U.z)) - r * 1.5 < Math.max(m, 0)) l.sale |= 1 << f; } }
  }
  // choisit les lampes utiles, redessine leurs ombres si besoin et remplit les uniformes
  maj(scene, oeil, max = 99) {
    const R = this.R, A = this.liste.filter(l => l.actif && (l.type === 'lune' || l.p.distanceTo(oeil) < l.portee + 26)); A.sort((a, b) => (b.prio || 0) - (a.prio || 0) || a.p.distanceToSquared(oeil) - b.p.distanceToSquared(oeil)); A.length = Math.min(A.length, NL); let fait = 0, pret = null; this.dessins = 0;
    for (const l of A) if (l.ombre && (l.sale || l.dyn)) { if (l.type !== 'point') { this.cadre(l); l.sale = l.sale || 1; } if (!pret) pret = this.prepare(scene); for (let f = 0; f < (l.type === 'point' ? 6 : 1); f++) if (l.sale & (l.type === 'point' ? 1 << f : 63)) { if (fait >= max) break; this.face(scene, l, f); l.sale &= l.type === 'point' ? ~(1 << f) : 0; fait++; } } else if (l.type !== 'point') this.cadre(l);
    if (pret) { pret(); R.setRenderTarget(null); } this.dessins = fait; commun.uAtlas.value = this.rt.depthTexture; commun.uPas.value = 1 / (this.tuile * GRILLE);
    A.forEach((l, i) => { const t = l.type === 'point' ? 0 : l.type === 'cone' ? 1 : 2, k = l.force * l.niveau; commun.uLP.value[i].set(l.p.x, l.p.y, l.p.z, l.portee); commun.uLC.value[i].set(l.couleur.r * k, l.couleur.g * k, l.couleur.b * k, t); commun.uLD.value[i].set(l.d.x, l.d.y, l.d.z, Math.cos(l.cone * Math.PI / 360)); if (!l.ombre) commun.uLR.value[i].set(0, 0, -1, 0); else if (t === 0) commun.uLR.value[i].set(l.tuile, 0, 1, 1 / Math.tan(46 * Math.PI / 180)); else commun.uLR.value[i].set((l.tuile % GRILLE) / GRILLE, (l.tuile / GRILLE | 0) / GRILLE, l.taille / GRILLE, 0); commun.uLM.value[i].copy(l.mat); }); commun.uNL.value = A.length;
  }
  cadre(l) {
    if (l.type === 'cone') { const c = this.camP; c.position.copy(l.p); c.up.set(0, 1, 0); if (Math.abs(l.d.y) > .99) c.up.set(0, 0, 1); T.copy(l.p).add(l.d); c.lookAt(T); c.fov = Math.min(150, l.cone + 3); c.near = .05; c.far = l.portee; c.updateProjectionMatrix(); c.updateMatrixWorld(); l.mat.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); }
    else { const c = this.camO, e = l.etendue || 12; c.left = c.bottom = -e; c.right = c.top = e; c.near = .5; c.far = 70; c.up.set(0, 1, 0); T.copy(l.centre || U.set(0, 0, 0)); c.position.copy(T).addScaledVector(l.d, -35); c.lookAt(T); c.updateProjectionMatrix(); c.updateMatrixWorld(); l.mat.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); }
  }
  prepare(scene) { const caches = [], f = scene.background, o = scene.overrideMaterial; scene.traverseVisible(m => { if (m.isMesh && (m.userData.sansOmbre || m.material.transparent) || m.isPoints || m.isLine) caches.push(m); }); for (const m of caches) m.visible = false; scene.background = null; scene.overrideMaterial = this.mat; const R = this.R, ac = R.autoClear; R.autoClear = false; return () => { for (const m of caches) m.visible = true; scene.background = f; scene.overrideMaterial = o; R.autoClear = ac; this.rt.scissorTest = false; }; }
  face(scene, l, f) {
    const R = this.R, t = this.tuile; let c, k, s = t; if (l.type === 'point') { c = this.camP; c.position.copy(l.p); c.up.copy(HAUTS[f]); T.copy(l.p).add(DIRS[f]); c.lookAt(T); c.fov = 92; c.near = .05; c.far = l.portee; c.updateProjectionMatrix(); c.updateMatrixWorld(); k = l.tuile + f; } else { this.cadre(l); c = l.type === 'cone' ? this.camP : this.camO; k = l.tuile; s = t * l.taille; }
    const x = (k % GRILLE) * t, y = (k / GRILLE | 0) * t; this.rt.viewport.set(x, y, s, s); this.rt.scissor.set(x, y, s, s); this.rt.scissorTest = true; const cache = l.cache?.filter(m => m.visible) || []; cache.forEach(m => m.visible = false); R.setRenderTarget(this.rt); R.clear(false, true, false); R.render(scene, c); cache.forEach(m => m.visible = true);
  }
}
