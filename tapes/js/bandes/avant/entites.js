// Les êtres de l'intro : les ombres et leur meute, les papiers soulevés, les élèves. Tout est de l'encre qui tient debout. Yiero et sa main : yiero.js.
// Aucun n'a de visage. On doit d'abord les prendre pour un arbre, un manteau, une tache ; puis voir que ça nous regarde.
import * as THREE from 'three';
import { LUMIERES, commun, NL, NP } from '../../noyau/lumiere.js';
import { animations } from '../../noyau/personnage.js';
import { Animateur } from '../../noyau/anim.js';
import { modele } from '../../noyau/perso.js';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { reglages } from '../../noyau/reglages.js';
const V = THREE.Vector3, Q = THREE.Quaternion, PI = Math.PI, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, doux = (x, a = 0, b = 1) => { x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const ang = a => { a = (a + PI) % (2 * PI); return (a < 0 ? a + 2 * PI : a) - PI; }, amorti = (k, dt) => 1 - Math.exp(-k * dt), hz = (a = 0, b = 1) => a + Math.random() * (b - a), suite = (g = 7) => () => (g = g * 16807 % 2147483647) / 2147483647;
const v1 = new V(), v2 = new V(), v3 = new V(), v4 = new V(), v5 = new V(), v6 = new V(), q1 = new Q(), q2 = new Q(), q3 = new Q(), e1 = new THREE.Euler(), HAUT = new V(0, 1, 0);

// ───────────────────────────── l'encre
// aG.x : ce que porte le sommet. 0 corps (y : bord effiloché, 0 à 1). 1 poil de plume autour du corps (y : épaisseur, m). 2 lambeau qui pend (y : longueur, z : demi-largeur signée, w : hasard).
// 3 éclat de papier brûlé (y : coin, z : taille, w : hasard). 4 œil (y, z : coin, w : rayon). uv en mètres : x autour du membre, y le long.
const VS = /*glsl*/`
#include <common>
#include <skinning_pars_vertex>
in vec4 aG; out vec3 vN, vW, vA; out vec2 vUv; flat out float vG, vO; uniform float uTac, uHaut, uEch, uTremble, uT, uSol, uPousse, uYeux, uGrosO, uGras; uniform vec3 uTraine;
float hs(float x){ return fract(sin(x * 127.1 + 3.7) * 43758.5453); }
void main(){ vec3 transformed = position, objectNormal = normal;
 #include <skinbase_vertex>
 mat4 sm = mat4(0.); sm += skinWeight.x * boneMatX; sm += skinWeight.y * boneMatY; sm += skinWeight.z * boneMatZ; sm += skinWeight.w * boneMatW; sm = bindMatrixInverse * sm * bindMatrix;
 vec4 p = modelMatrix * (sm * vec4(transformed, 1.)); vec3 n = normalize(mat3(modelMatrix) * mat3(sm) * objectNormal + vec3(0., 1e-9, 0.)), D = cameraPosition - p.xyz; float d = max(length(D), 1e-4); D /= d; vec3 X = normalize(cross(vec3(0., 1., 0.), D) + vec3(1e-4, 0., 0.)), Y = cross(D, X); vG = aG.x; vA = aG.yzw; vUv = uv; vO = 0.; if (aG.x < 1.5) p.xyz += n * uGras * uEch;
 if (aG.x < .5) p.xyz += n * (hs(dot(position, vec3(71., 37., 53.)) + uTac) - .5) * uTremble * uEch * aG.y;
 else if (aG.x < 1.5) p.xyz += n * aG.y * uEch * (.55 + .9 * hs(floor(uv.x * 60.) + floor(uv.y * 14.) * 7.1 + uTac * 3.));
 else if (aG.x < 2.5) { float u = aG.y * uEch, k = u / uEch; p.xyz += uTraine * k * k * 1.6 + vec3(sin(uT * 1.9 + aG.w * 40. + k * 3.1), 0., cos(uT * 1.5 + aG.w * 23. + k * 2.3)) * k * k * .10 * uEch; p.y -= u; if (uSol > -90.) p.y = max(p.y, uSol + .012 + .02 * hs(aG.w)); p.xyz += X * aG.z * uEch * (.75 + .5 * hs(aG.w * 9. + uTac + aG.y)); n = D; }
 else if (aG.x < 3.5) { float t = fract(aG.w * 7.13 + uT * (.09 + .13 * hs(aG.w))), a = aG.y * 1.5708 + aG.w * 50. + t * 5. * (hs(aG.w * 3.) - .5); vec3 o = vec3(hs(aG.w * 5.) - .5, .35 + .5 * hs(aG.w * 2.), hs(aG.w * 8.) - .5); p.xyz += (o * .55 * t + n * .05 * t) * uEch + uTraine * t * 1.4; p.xyz += (X * cos(a) + Y * sin(a) * .62) * aG.z * uEch * sin(3.1416 * t) * (.6 + .8 * hs(aG.w * 4. + aG.y)); n = D; }
 else { vO = clamp(uYeux * uv.y - uv.x, 0., 1.) * smoothstep(-.45, .15, dot(n, D)); float px = d * 2. / (projectionMatrix[1][1] * uHaut), r = max(aG.w * uEch * uGrosO, px * 1.25); p.xyz += (X * aG.y + Y * aG.z) * r + D * uPousse * uEch; n = D; }
 vN = n; vW = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`;
const FS = /*glsl*/`
precision highp float; in vec3 vN, vW, vA; in vec2 vUv; flat in float vG, vO; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform float uTac, uFond, uYeux, uBrk, uGrat, uGros, uFrange, uMono, uCoupeL; uniform vec4 uCoupe; uniform vec3 uBord, uOeil, uCiel;
${LUMIERES}
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
void main(){
 vec3 D = cameraPosition - vW; float d = max(length(D), 1e-4); D /= d; vec3 N = normalize(vN + vec3(0., 1e-9, 0.));
 if (vG > 3.5) { float r = length(vec2(vA.x, vA.y / (.12 + .88 * smoothstep(.0, .7, vO)))); if (r > 1. || vO < .01) discard; float c = smoothstep(.62, .0, r) + .28 * (1. - r); s = vec4(uOeil * c * vO, 1.); if (c * vO < .06) discard; s.rgb = mix(uBr.rgb, s.rgb, exp(-d * uBr.w * uBrk * .5)); sn = vec4(D, -d); return; }
 if (dot(N, D) < 0.) N = -N; float fr = 1. - max(dot(N, D), 0.), g = uGros, b = uTac * 17.3;
 // le trait de plume : fin en travers du membre, long dans son sens ; il change à chaque pas de l'horloge, comme un dessin refait image par image
 vec2 u = uMono > .5 ? vec2(vW.x + vW.z * .8, vW.y) : vUv; float t = n2(vec2(u.x * 95., u.y * 5.) / g + b), t2 = n2(vec2(u.x * 34., u.y * 11.) / g - b); t = t * .68 + t2 * .32;
 if (vG < .5) { if (t < (fr - .66) * 2.1 * vA.x * uFrange) discard; }
 else if (vG < 1.5) { if (t < .47 + 9. * vA.x) discard; }
 else if (vG < 2.5) { if (t2 < abs(vA.y) * 6. - .02 || t < .25) discard; }
 // le bras se perd dans le noir : au-delà d'un plan, il se défait en brins
 if (uCoupeL > 0.) { float q = clamp((dot(vW, uCoupe.xyz) - uCoupe.w) / uCoupeL, 0., 1.); if (q > 0. && t * .8 + n2(vW.xz * 5. / g + vW.y * 3. / g) * .2 < q * 1.02) discard; }
 if (uFond > 0.) { float q = n2(vW.xy * 9. / g + vW.z * 7. / g) * .65 + t * .35; if (q < uFond * 1.08) discard; }
 // presque noir ; à la lumière, des coups de grattoir clairs suivent le membre du côté de la lampe
 vec3 c = vec3(.0007, .0006, .0008); if (uGrat > 0. && vG < 2.5) { vec3 l = uPAmb[pieceDe(vW)].rgb * .5; for (int i = 0; i < ${NL}; i++) { if (i >= uNL) break; vec3 L; vec3 a = lampe(i, vW, N, L); l += a * smoothstep(-.05, .9, dot(N, L)); }
  float m = dot(l, vec3(.3, .55, .15)), e = lim01(m * 2.) * .40, tr = 0.; l /= 1. + m * 2.2; for (int i = 0; i < 2; i++) { float x = u.x * (i == 0 ? 150. : 46.) / g + (t2 - .5) * (i == 0 ? 2.4 : 1.4), w = fwidth(x), k = 1. - abs(fract(x) * 2. - 1.), f = i == 0 ? 1. - smoothstep(.35, .8, w) : smoothstep(.12, .3, w) * (1. - smoothstep(.5, 1.1, w)) * .6; tr += f * smoothstep(1. - e, 1. - e + .22, k) * step(i == 0 ? .42 : .60, t2 + e * .5); } tr += e * .012; c += l * tr * uGrat * .24 + l * .0035; }
 c += uBord * smoothstep(.55, .98, fr) * (.5 + t); if (vG < 2.5 && vG > 1.5) c += uBord * .25;
 c = mix(uCiel.r < 0. ? uBr.rgb : uCiel, c, exp(-d * uBr.w * uBrk)); s = vec4(sain(c), 1.); sn = vec4(normalize((viewMatrix * vec4(N, 0.)).xyz), -d); }`.replace('float h2(', 'float lim01(float x){ return clamp(x, 0., 1.); }\nfloat h2(');
let tac = 0, tacT = 0; // l'horloge du dessin refait : neuf fois par seconde, ou deux si les clignotements sont coupés
export const horloge = t => { const k = reglages.clignote !== false ? 9 : 2; const n = Math.floor(t * k); if (n !== tacT) { tacT = n; tac = Math.random() * 40; } return tac; };
export function encre(o = {}) {
  const u = { ...commun, uTac: { value: 0 }, uEch: { value: 1 }, uTremble: { value: o.tremble ?? .010 }, uSol: { value: -99 }, uPousse: { value: o.pousse ?? .03 }, uTraine: { value: new V() }, uFond: { value: 0 }, uYeux: { value: 0 }, uGrosO: { value: 1 }, uGras: { value: 0 }, uCoupe: { value: new THREE.Vector4() }, uCoupeL: { value: 0 }, uBrk: { value: o.brume ?? .4 }, uGrat: { value: o.grat ?? 1 }, uGros: { value: o.gros ?? 1 }, uFrange: { value: o.frange ?? 1 }, uMono: { value: o.mono ? 1 : 0 }, uBord: { value: new THREE.Color(0, 0, 0) }, uOeil: { value: new THREE.Color(1.7, .045, .03) }, uCiel: { value: new V(-1, 0, 0) } };
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, vertexShader: VS, fragmentShader: FS, side: THREE.DoubleSide }); m.u = u; return m;
}

// ───────────────────────────── la peau : des tubes tirés d'anneau en anneau, chaque anneau suit un ou deux os
class Peau {
  constructor(os) { this.os = Object.fromEntries(os.map((n, i) => [n, i])); this.P = []; this.N = []; this.U = []; this.I = []; this.W = []; this.G = []; this.F = []; this.n = 0; this.poils = []; }
  poids(o) { const L = typeof o === 'string' ? [[o, 1]] : o, i = [0, 0, 0, 0], w = [0, 0, 0, 0]; L.forEach(([n, k], j) => { if (this.os[n] === undefined) throw new Error('os inconnu ' + n); i[j] = this.os[n]; w[j] = k; }); return [i, w]; }
  sommet(p, n, u, o, g) { this.P.push(...p); this.N.push(...n); this.U.push(...u); this.I.push(...o[0]); this.W.push(...o[1]); this.G.push(...g); return this.n++; }
  // A : [{ p, r (nombre ou [travers, avant]), o: os ou [[os, poids]…] }]. frange : longueur des poils de plume autour (m) ; e : bord mangé
  tube(A, { n = 8, e = 1, poil = .012, axe = [1, 0, 0] } = {}) {
    const C = A.map(a => new V(...a.p)), x = new V(...axe), T = new V(), y = new V(), q = new V(), nn = new V(), R = A.map(a => Array.isArray(a.r) ? a.r : [a.r, a.r]), O = A.map(a => this.poids(a.o)); let L = 0; const rangs = [];
    C.forEach((c, i) => { T.copy(C[Math.min(i + 1, C.length - 1)]).sub(C[Math.max(0, i - 1)]); const l = T.length() || 1e-4; T.normalize(); x.addScaledVector(T, -x.dot(T)); if (x.lengthSq() < 1e-5) x.set(T.y, T.z, T.x).addScaledVector(T, -(T.y * T.x + T.z * T.y + T.x * T.z)); x.normalize(); y.crossVectors(T, x); if (i) L += c.distanceTo(C[i - 1]); const pente = -(R[Math.min(i + 1, R.length - 1)][0] - R[Math.max(0, i - 1)][0]) / l, K = [];
      for (let k = 0; k <= n; k++) { const t = k / n * PI * 2, a = Math.cos(t), b = Math.sin(t); q.copy(c).addScaledVector(x, a * R[i][0]).addScaledVector(y, b * R[i][1]); nn.copy(x).multiplyScalar(a * R[i][1]).addScaledVector(y, b * R[i][0]).normalize().addScaledVector(T, lim(pente, -2, 2)).normalize(); K.push([[q.x, q.y, q.z], [nn.x, nn.y, nn.z], [t / 6.28 * 2 * PI * .5 * (R[i][0] + R[i][1]) + .003, L], O[i]]); } rangs.push(K); });
    for (const [g, ep] of poil ? [[0, e], [1, poil], [1, poil * 2.4]] : [[0, e]]) { const B = this.n; for (const K of rangs) for (const s of K) this.sommet(...s, [g, ep, 0, 0]); for (let i = 0; i < C.length - 1; i++) for (let k = 0; k < n; k++) { const a = B + i * (n + 1) + k, b = a + n + 1; this.F.push(a, a + 1, b + 1, a, b + 1, b); } }
    return this;
  }
  // un lambeau pendu en p : plusieurs rangs, large puis effilé ; il tombe toujours, quoi que fasse le membre
  lambeau(p, o, L, l, g, n = 5) { const O = this.poids(o), B = this.n; for (let i = 0; i <= n; i++) { const k = i / n, w = l * (1 - k * k * .86) * (.8 + .4 * ((g * 13 * (i + 1)) % 1)) + .0012; for (const s of [-1, 1]) this.sommet(p, [0, 0, 1], [s * w + g * 3, k * L], O, [2, k * L, s * w, g]); } for (let i = 0; i < n; i++) { const a = B + i * 2; this.F.push(a, a + 1, a + 3, a, a + 3, a + 2); } return this; }
  eclat(p, no, o, t, g) { const O = this.poids(o), B = this.n; for (let k = 0; k < 4; k++) this.sommet(p, no, [g * 5 + k * .01, g], O, [3, k, t, g]); this.F.push(B, B + 1, B + 2, B, B + 2, B + 3); return this; }
  // i, n : le i-ème œil sur n ; uYeux de 0 à 1 les ouvre l'un après l'autre
  oeil(p, o, r, i = 0, n = 1) { const O = this.poids(o), B = this.n; for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) this.sommet(p, [0, 0, 1], [i, n], O, [4, x, y, r]); this.F.push(B, B + 1, B + 2, B, B + 2, B + 3); return this; }
  geom() { const g = new THREE.BufferGeometry(), a = (n, T, L, k) => g.setAttribute(n, new THREE.BufferAttribute(new T(L), k)); a('position', Float32Array, this.P, 3); a('normal', Float32Array, this.N, 3); a('uv', Float32Array, this.U, 2); a('skinIndex', Uint16Array, this.I, 4); a('skinWeight', Float32Array, this.W, 4); a('aG', Float32Array, this.G, 4); g.setIndex(this.F); g.computeBoundingSphere(); return g; }
}
// squelette posé droit, sans rotation au repos : { nom: [père, x, y, z] }
function squelette(D) { const os = new Map(), monde = {}, L = []; for (const n in D) { const [p, x, y, z] = D[n], b = new THREE.Bone(); b.name = n; b.position.set(x, y, z); os.set(n, b); L.push(b); if (p) { os.get(p).add(b); monde[n] = [monde[p][0] + x, monde[p][1] + y, monde[p][2] + z]; } else monde[n] = [x, y, z]; } return { os, L, monde }; }
function maille(g, D, mat) { const S = squelette(D), m = new THREE.SkinnedMesh(g, mat); m.add(S.L[0]); m.updateMatrixWorld(true); m.bind(new THREE.Skeleton(S.L)); m.frustumCulled = false; return { m, os: S.os }; }

// plie un membre à deux os pour que son bout atteigne un point du monde ; pole : côté où part le coude
export const wq = (b, o) => b.getWorldQuaternion(o), wp = (b, o) => b.getWorldPosition(o);
export function vers(b, enfant, but, k = 1) { b.updateWorldMatrix(true, false); wp(b, v4); wq(b, q1); v5.copy(enfant.position).applyQuaternion(q1).normalize(); v6.copy(but).sub(v4).normalize(); q2.setFromUnitVectors(v5, v6).multiply(q1); wq(b.parent, q3).invert(); q3.multiply(q2); k >= 1 ? b.quaternion.copy(q3) : b.quaternion.slerp(q3, k); b.updateMatrixWorld(true); }
export const BAS = { position: new V(0, -1, 0) }; const vers2 = (b, but, k = 1) => vers(b, BAS, but, k); // os sans enfant : son bout est vers le bas
export function atteint(b1, b2, b3, but, pole, k = 1) {
  b1.updateWorldMatrix(true, true); const e = b1.matrixWorld.getMaxScaleOnAxis(), l1 = b2.position.length() * e, l2 = b3.position.length() * e, a = wp(b1, new V()), d = new V().copy(but).sub(a), D = lim(d.length(), Math.abs(l1 - l2) + .01, l1 + l2 - .004); d.normalize(); const c = lim((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1), p = new V().copy(pole).addScaledVector(d, -pole.dot(d)); if (p.lengthSq() < 1e-6) p.set(0, 1, 0); p.normalize();
  const coude = new V().copy(a).addScaledVector(d, l1 * c).addScaledVector(p, l1 * Math.sqrt(1 - c * c)), bout = new V().copy(a).addScaledVector(d, D); vers(b1, b2, coude, k); vers(b2, b3, bout, k);
}

// ───────────────────────────── l'ombre : deux mètres cinquante, des bras jusqu'aux chevilles, une tête lisse
// Mêmes noms d'os que les personnages : elle sait donc marcher, ramper et courir comme eux, avec un corps qui n'est pas fait pour ça.
const OS_OMBRE = (() => { const D = { bassin: [null, 0, 1.22, 0], colonne: ['bassin', 0, .16, 0], torse: ['colonne', 0, .24, -.01], cou: ['torse', 0, .36, -.01], tete: ['cou', 0, .27, .03] };
  for (const [c, s] of [['G', 1], ['D', -1]]) Object.assign(D, { ['epaule_' + c]: ['torse', .04 * s, .30, 0], ['bras_' + c]: ['epaule_' + c, .135 * s, -.015, 0], ['avant_' + c]: ['bras_' + c, .385 * s, -.46, 0], ['main_' + c]: ['avant_' + c, .412 * s, -.49, .01], ['doigts_' + c]: ['main_' + c, .075 * s, -.090, 0], ['pouce_' + c]: ['main_' + c, .022 * s, -.028, .045], ['phal_' + c]: ['doigts_' + c, .094 * s, -.112, 0], ['ongle_' + c]: ['phal_' + c, .080 * s, -.095, 0], ['cuisse_' + c]: ['bassin', .080 * s, -.02, 0], ['jambe_' + c]: ['cuisse_' + c, 0, -.60, .012], ['pied_' + c]: ['jambe_' + c, 0, -.54, -.022], ['orteil_' + c]: ['pied_' + c, 0, -.045, .13] });
  return D; })();
let gOmbre = null;
function corpsOmbre() {
  if (gOmbre) return gOmbre; const K = new Peau(Object.keys(OS_OMBRE)), M = squelette(OS_OMBRE).monde, h = suite(41), b = 1.22; // b : hauteur du bassin
  K.tube([{ p: [0, b - .15, 0], r: [.012, .012], o: 'bassin' }, { p: [0, b - .09, 0], r: [.088, .062], o: 'bassin' }, { p: [0, b + .01, 0], r: [.108, .072], o: 'bassin' }, { p: [0, b + .16, .004], r: [.074, .058], o: [['bassin', .5], ['colonne', .5]] }, { p: [0, b + .30, .012], r: [.082, .072], o: [['colonne', .7], ['torse', .3]] }, { p: [0, b + .46, .016], r: [.132, .100], o: [['colonne', .3], ['torse', .7]] }, { p: [0, b + .60, .008], r: [.150, .104], o: 'torse' }, { p: [0, b + .70, -.006], r: [.112, .078], o: 'torse' }, { p: [0, b + .765, -.012], r: [.052, .050], o: [['torse', .6], ['cou', .4]] }, { p: [0, b + .86, -.010], r: [.036, .040], o: 'cou' }, { p: [0, b + .97, .000], r: [.034, .040], o: [['cou', .7], ['tete', .3]] }, { p: [0, b + 1.03, .020], r: [.046, .058], o: [['cou', .15], ['tete', .85]] }], { n: 12 });
  // la tête : un galet étiré, le menton en avant, un creux à la place du visage
  K.tube([{ p: [0, b + .985, .055], r: [.004, .004], o: 'tete' }, { p: [0, b + 1.01, .050], r: [.040, .044], o: 'tete' }, { p: [0, b + 1.07, .038], r: [.062, .080], o: 'tete' }, { p: [0, b + 1.15, .022], r: [.082, .102], o: 'tete' }, { p: [0, b + 1.24, .006], r: [.094, .116], o: 'tete' }, { p: [0, b + 1.33, -.010], r: [.090, .110], o: 'tete' }, { p: [0, b + 1.41, -.024], r: [.062, .078], o: 'tete' }, { p: [0, b + 1.445, -.030], r: [.022, .030], o: 'tete' }, { p: [0, b + 1.455, -.032], r: [.002, .002], o: 'tete' }], { n: 14, poil: .009 });
  for (const [x, y, r] of [[.034, 1.205, .0125], [-.039, 1.192, .0105]]) K.oeil([x, b + y, .120], 'tete', r);
  for (const [c, s] of [['G', 1], ['D', -1]]) {
    const P = n => M[n + '_' + c], o = n => n + '_' + c, e = (a, t, k, dz = 0) => [mix(a[0], t[0], k), mix(a[1], t[1], k), mix(a[2], t[2], k) + dz], B = P('bras'), A = P('avant'), H = P('main'), D = P('doigts'), F1 = P('phal'), F2 = P('ongle');
    K.tube([{ p: [.03 * s, b + .60, 0], r: [.03, .05], o: 'torse' }, { p: [.10 * s, b + .665, 0], r: [.050, .056], o: [['torse', .6], [o('epaule'), .4]] }, { p: B, r: [.045, .050], o: [[o('epaule'), .5], [o('bras'), .5]] }, { p: e(B, A, .22), r: [.038, .043], o: o('bras') }, { p: e(B, A, .6), r: [.027, .031], o: o('bras') }, { p: e(B, A, .92), r: [.026, .029], o: [[o('bras'), .75], [o('avant'), .25]] }, { p: A, r: [.032, .034], o: [[o('bras'), .5], [o('avant'), .5]] }, { p: e(A, H, .10), r: [.027, .031], o: [[o('bras'), .2], [o('avant'), .8]] }, { p: e(A, H, .35), r: [.026, .031], o: o('avant') }, { p: e(A, H, .75), r: [.017, .021], o: o('avant') }, { p: H, r: [.014, .019], o: [[o('avant'), .5], [o('main'), .5]] }, { p: e(H, D, .4), r: [.014, .034], o: o('main') }, { p: e(H, D, .95), r: [.012, .040], o: o('main') }, { p: e(D, F1, .10), r: [.004, .030], o: o('main') }], { n: 8 });
    [[.034, .92, .10], [.012, 1.12, .03], [-.012, 1.06, -.04], [-.033, .84, -.12]].forEach(([z, l, ec], i) => { const d = [.642 * s, -.766], q = (k, bas = 0) => [D[0] + d[0] * k * l - .766 * s * bas, D[1] + d[1] * k * l - .642 * bas, D[2] + z + ec * k * l]; K.tube([{ p: q(-.02), r: [.008, .010], o: o('main') }, { p: q(.03), r: [.0095, .011], o: o('doigts') }, { p: q(.08), r: .0072, o: o('doigts') }, { p: q(.146, .004), r: .0092, o: [[o('doigts'), .5], [o('phal'), .5]] }, { p: q(.20, .008), r: .0066, o: o('phal') }, { p: q(.270, .014), r: .0076, o: [[o('phal'), .5], [o('ongle'), .5]] }, { p: q(.33, .026), r: .0050, o: o('ongle') }, { p: q(.42, .050), r: .0010, o: o('ongle') }], { n: 5, poil: .004 }); });
    { const T = P('pouce'), d = [.50 * s, -.62, .60]; K.tube([0, .04, .09, .15, .20, .25].map((k, i) => ({ p: [T[0] + d[0] * k, T[1] + d[1] * k, T[2] - .02 + d[2] * k * (1 - k)], r: [.011, .0125, .0075, .0088, .0055, .0008][i], o: i < 1 ? o('main') : o('pouce') })), { n: 5, poil: .004 }); }
    const C = P('cuisse'), J = P('jambe'), E = P('pied'), O = P('orteil');
    K.tube([{ p: [C[0] - .02 * s, C[1] + .10, 0], r: [.03, .04], o: 'bassin' }, { p: [C[0] - .006 * s, C[1], 0], r: [.056, .062], o: [['bassin', .5], [o('cuisse'), .5]] }, { p: e(C, J, .25), r: [.050, .056], o: o('cuisse') }, { p: e(C, J, .65), r: [.034, .040], o: o('cuisse') }, { p: e(C, J, .93), r: [.031, .036], o: [[o('cuisse'), .75], [o('jambe'), .25]] }, { p: J, r: [.036, .040], o: [[o('cuisse'), .5], [o('jambe'), .5]] }, { p: e(J, E, .12), r: [.029, .034], o: [[o('cuisse'), .15], [o('jambe'), .85]] }, { p: e(J, E, .32, -.012), r: [.028, .037], o: o('jambe') }, { p: e(J, E, .75, -.004), r: [.017, .022], o: o('jambe') }, { p: E, r: [.019, .024], o: [[o('jambe'), .5], [o('pied'), .5]] }, { p: [E[0], E[1] - .045, E[2] - .012], r: [.017, .022], o: o('pied') }], { n: 8 });
    for (const [x, l] of [[.024, .22], [0, .27], [-.024, .24]]) K.tube([{ p: [E[0] + x * .3, E[1] - .022, E[2] - .035], r: .012, o: o('pied') }, { p: [E[0] + x * .6, E[1] - .018, E[2] + .05], r: .016, o: o('pied') }, { p: [O[0] + x, O[1] + .000, O[2]], r: .011, o: [[o('pied'), .4], [o('orteil'), .6]] }, { p: [O[0] + x * 1.6, O[1] - .008, O[2] + l * .4], r: .008, o: o('orteil') }, { p: [O[0] + x * 2.1, O[1] - .014, O[2] + l * .62], r: .001, o: o('orteil') }], { n: 5, poil: .004 });
    // lambeaux : ils pendent des avant-bras et des coudes comme de l'encre trop lourde
    for (let i = 0; i < 9; i++) { const k = i / 8, bas = k < .3, a = bas ? e(B, A, .35 + k * 2) : e(A, H, (k - .3) * 1.2); K.lambeau(a, bas ? o('bras') : o('avant'), .10 + h() * .26 * (1 - Math.abs(k - .4)), .008 + h() * .012, h()); }
    for (let i = 0; i < 3; i++) K.lambeau(e(C, J, .05 + h() * .4), o('cuisse'), .22 + h() * .45, .018 + h() * .022, h());
  }
  // la robe : des bandes déchirées, longues derrière, qui cachent l'entrejambe et rendent le pas illisible
  for (let i = 0; i < 26; i++) { const a = i / 26 * PI * 2, ar = .5 - .5 * Math.cos(a), k = h(); K.lambeau([Math.sin(a) * .100, b + .02 + k * .10, Math.cos(a) * .070], 'bassin', .34 + ar * .42 + h() * .30, .024 + h() * .026, h(), 6); }
  for (let i = 0; i < 12; i++) { const a = PI * (.55 + i / 12 * .9); K.lambeau([Math.sin(a) * .13, b + .48 + h() * .20, Math.cos(a) * .095], 'torse', .26 + h() * .5, .018 + h() * .024, h(), 6); }
  for (let i = 0; i < 5; i++) K.lambeau([(h() - .5) * .06, b + 1.00 + h() * .03, .03 + h() * .05], 'tete', .05 + h() * .16, .004 + h() * .005, h(), 4);
  for (let i = 0; i < 30; i++) { const c = h() < .5 ? 'G' : 'D', k = h(), [n, p] = k < .35 ? ['torse', [(h() - .5) * .22, b + .45 + h() * .3, -.09]] : k < .6 ? ['bassin', [(h() - .5) * .2, b - .1 + h() * .2, -.06]] : k < .8 ? ['avant_' + c, M['main_' + c]] : k < .9 ? ['tete', [(h() - .5) * .12, b + 1.38, -.02]] : ['jambe_' + c, M['jambe_' + c]]; K.eclat(p, [h() - .5, .3, -.6], n, .010 + h() * .024, h()); }
  return gOmbre = K.geom();
}

// ───────────────────────────── voir et être vu
const P0 = new V(), P1 = new V(), H0 = new V();
// le point est-il dans l'image ? marge > 1 : un peu plus large que l'image
export function dansChamp(cam, p, marge = 1) { P0.copy(p).project(cam); return P0.z < 1 && P0.z > -1 && Math.abs(P0.x) < marge && Math.abs(P0.y) < marge * 1.15; }
// un être debout en p (hauteur h) est-il visible ? tête, poitrine, puis genoux
export function vu(F, p, h = 2.2, marge = 1.02) { const c = F.cam.position; for (const k of [.88, .55, .2]) { P1.set(p.x, p.y + h * k, p.z); if (dansChamp(F.cam, P1, marge) && F.espace.voit(c, P1)) return true; } return false; }
export const bruit = (F, n, o) => F.sons?.table?.[n] ? F.sons.joue(n, o) : null; // un son qui n'existe pas encore ne casse rien
export const joueurDe = F => F.joueur?.p || F.cam.position;

// ───────────────────────────── l'ombre
/* Modes (mode(nom, options)) :
   fige     rien, elle garde sa pose
   guette   { tronc: [x, z], r: .3, cote: ±1, patience: 2.4 s, pres: 7 m } immobile, à demi cachée, une main sur l'écorce ; trop regardée ou approchée, elle se retire derrière et n'y est plus
   suit     { vitesse: 2.4, bond: 0, pres: 1.1 } avance seulement quand on ne la regarde pas ; bond (ex. .55) : à chaque regard détourné, la distance est multipliée d'un coup
   poursuit { vitesse: 3.7, ecart: 0, but: Vector3 } court à quatre pattes vers le joueur (ou vers but)
   attend   { centre: [x, z], r: 4, angle, pose: 0…3 } au bord d'un cercle de lumière, qu'elle ne franchit jamais ; elle penche la tête
   fuit     { vitesse: 7, duree: 1.6 } s'éloigne et se défait
   attrape  { t: .16 } bondit devant les yeux : pour une prise. surTouche(ombre) est appelé quand elle arrive au contact (suit, poursuit). */
export const POSES = [['repos', .4, { h: .34 }], ['bete_repos', .5, { h: 0 }], ['furtif', .25, { h: .15 }], ['peur', .5, { h: .35 }], ['zombi', .3, { h: .2 }], ['furtif', .7, { h: .10 }], ['quadru', .35, { h: 0 }]];
export class Ombre {
  constructor(F, o = {}) { Object.assign(this, { F, o, p: new V(), v: new V(), r: .26, H: 1.5, ry: 0, rb: 0, ech: o.ech || hz(.93, 1.06), visible: false, nomMode: 'fige', m: {}, vit: 0, t: 0, tm: 0, distance: 99, regardee: false, tVu: 0, tPasVu: 9, yeux: 0, fond: 0, fondBut: 0, tilt: 0, tiltBut: 0, plie: .3, saccade: o.saccade || 12, tSac: 0, tVue: Math.random() * .05, pose: null, surTouche: o.surTouche || null, traine: new V(), id: Math.random() }); this.prete = false; }
  async charge() {
    const bib = await animations(this.F.base || 'res/'), M = this.mat = encre({ brume: this.o.brume }), { m, os } = maille(corpsOmbre(), OS_OMBRE, M); this.g = new THREE.Group(); this.g.scale.setScalar(this.ech); this.g.add(m); this.os = os; this.u = M.u; this.u.uEch.value = this.ech; this.maille = m; m.visible = false; this.F.scene.add(this.g); this.anim = new Animateur(bib, this.g, os, {}); this.anim.apres = (A, dt) => this.corps(dt); this.prend('repos', .4); this.prete = true; return this;
  }
  place(x, z, ry = this.ry) { this.p.set(x, this.F.espace.hauteur(x, z, this.p.y), z); this.ry = this.rb = ry; this.v.set(0, 0, 0); this.vit = 0; this.traine.set(0, 0, 0); { const J = joueurDe(this.F); this.distance = Math.hypot(this.p.x - J.x, this.p.z - J.z); } this.redessine = true; return this; }
  montre(oui, fondu = 0) { if (!oui) this.tais(); if (oui && !this.visible) { this.fond = fondu ? 1 : 0; } this.visible = oui; this.fondBut = oui ? 0 : 1; this.fondu = fondu; if (!fondu) { this.fond = oui ? 0 : 1; if (this.maille) this.maille.visible = oui; } this.redessine = true; if (this.prete) this.ombre(); return this; }
  ombre() { H0.copy(this.p); H0.y += 1.1; this.F.lum?.bouge?.(H0, 1.5); }
  tais() { this.mur?.stop?.(.4); this.mur = null; }
  mode(n, o = {}) { if (n !== 'attend') this.tais(); this.nomMode = n; this.m = o; this.tm = 0; this.tVu = 0; this.main = null; this.anim && (this.anim.regard = null); this.retire = 0; this.fini = this.gele = false; if (this.nomMode !== 'attrape') { this.saute = 0; this.yeuxBut = undefined; this.habit(); } if (n === 'attend') { this.pose = null; this.variante = o.pose ?? (Math.random() * 4 | 0); } if (n === 'guette') { this.penche = 0; this.guetteP = false; } if (n === 'attrape') { this.dep = this.p.clone(); } return this; }
  // l'habit garde d'un mode à l'autre : bord (couleur du liseré, null dans l'école), gros (taille des yeux), grat (force des hachures à la lumière)
  habit(o) { if (o) this.tenue = o; const { bord, gros = 1, grat = 1 } = this.tenue || {}, u = this.u; if (!u) return this; bord ? u.uBord.value.setRGB(...bord) : u.uBord.value.setRGB(0, 0, 0); u.uGrosO.value = gros; u.uGrat.value = grat; return this; }
  taille(e) { this.ech = e; this.g?.scale.setScalar(e); if (this.u) this.u.uEch.value = e; return this; }
  // une image arrêtée d'une animation : elle n'en bougera plus
  prend(clip, t, o = {}) { this.pose = [clip, t, o]; this.plie = o.h ?? .3; const A = this.anim, c = A.b.clips[clip]; A.gestes.length = 0; A.joue(clip, { tenir: true, boucle: false, fondu: 0, vitesse: 0, debut: t * c.dur }); A.gestes[0].w = 1; this.redessine = true; }
  hasardPose(d) { const L = d < 2.4 ? [2, 3, 4, 5] : d < 4 ? [1, 2, 4, 5, 6] : [0, 1, 2, 3, 5]; let i; do i = L[Math.random() * L.length | 0]; while (i === this.dernPose); this.dernPose = i; this.prend(...POSES[i]); this.tilt = this.tiltBut = (Math.random() < .5 ? -1 : 1) * hz(.1, .62); }
  // appelé après l'animation : le dos, la tête qui penche, les mains posées, rien sous le sol
  corps(dt) {
    const o = n => this.os.get(n), t = (n, x, y, z) => o(n).quaternion.multiply(q1.setFromEuler(e1.set(x, y, z))), h = this.plie, c = this.tilt, w = this.penche || 0; if (h) { t('colonne', h * .55, 0, 0); t('torse', h * .75, 0, 0); t('cou', -h * .15, 0, 0); t('tete', -h * .55, 0, 0); } if (w) { t('colonne', 0, 0, -w * .5); t('torse', 0, 0, -w * .6); t('cou', 0, 0, -w * .3); } if (c) { t('cou', 0, 0, c * .4); t('tete', 0, 0, c * .75); } const gal = this.galop = mix(this.galop || 0, this.pose || this.gele ? (this.pose?.[0] === 'quadru' ? .6 : this.gele ? 1 : 0) : lim(this.vit / 2), .35); if (gal > .02) { t('torse', gal * .10, 0, 0); t('cou', gal * .72, 0, 0); t('tete', -gal * .30, 0, 0); }
    for (const [k, s] of [['G', 1], ['D', -1]]) { const d = this.doigts ?? .25; o('phal_' + k).quaternion.setFromEuler(e1.set(0, 0, -s * d)); o('ongle_' + k).quaternion.setFromEuler(e1.set(0, 0, -s * d * 1.2)); }
    // debout, les mains pendent droit : trop lourdes, trop longues ; accroupie, elles sont posées à plat devant elle
    this.g.updateMatrixWorld(true); let M = this.main; const cl = this.pose?.[0], fx = Math.sin(this.rb), fz = Math.cos(this.rb), E = this.ech; if (cl && cl !== 'quadru') for (const [k, s] of [['G', 1], ['D', -1]]) { if (M?.[k]) continue; const m = o('main_' + k); if (cl === 'bete_repos') { const X = this.p.x + (fx * .40 + fz * s * (.40 + s * .05)) * E, Z = this.p.z + (fz * .40 - fx * s * (.40 + s * .05)) * E; atteint(o('bras_' + k), o('avant_' + k), m, new V(X, this.p.y + .10, Z), new V(fz * s - fx * .4, .5, -fx * s - fz * .4)); vers(m, o('doigts_' + k), new V(X + fx * .4 + fz * s * .16, this.p.y + .02, Z + fz * .4 - fx * s * .16)); } else { o('doigts_' + k).quaternion.slerp(q1.identity(), .8); wp(m, v1); vers(m, o('doigts_' + k), v1.clone().add(v2.set(fz * s * .06 + fx * .10, -1, -fx * s * .06 + fz * .10)), .88); } }
    if (M) for (const k of ['G', 'D']) if (M[k]) { const b = M[k]; atteint(o('bras_' + k), o('avant_' + k), o('main_' + k), b.p, b.pole || v3.set(0, -1, 0), b.k ?? 1); if (b.vers) vers(o('main_' + k), o('doigts_' + k), b.vers, b.k ?? 1); }
    // ni pied ni main sous le sol
    const y0 = this.p.y; for (const [a, b, d, e] of [['cuisse_G', 'jambe_G', 'pied_G', .05], ['cuisse_D', 'jambe_D', 'pied_D', .05], ['bras_G', 'avant_G', 'main_G', .10], ['bras_D', 'avant_D', 'main_D', .10]]) { const z = o(d); wp(z, v1); if (v1.y < y0 + e) { v1.y = y0 + e; v2.set(Math.sin(this.rb), .2, Math.cos(this.rb)); if (e > .06) v2.multiplyScalar(-1).setY(.4); atteint(o(a), o(b), z, v1.clone(), v2.clone()); if (e > .06) { wp(z, v1); v1.addScaledVector(v2.set(Math.sin(this.rb), 0, Math.cos(this.rb)), .3); v1.y = y0 + .03; vers(z, o(d.replace('main', 'doigts')), v1.clone(), .8); } } }
  }
  tete(o = new V()) { return wp(this.os.get('tete'), o).add(v1.set(0, .16 * this.ech, 0)); }
  // avance vers un point en glissant le long des obstacles
  marche(dt, q, vit, tour = 7) { const dx = q.x - this.p.x, dz = q.z - this.p.z, d = Math.hypot(dx, dz); if (d < .05) { this.arrete(dt); return d; } const e = ang(Math.atan2(dx, dz) - this.ry); this.ry += e * Math.min(1, dt * tour); const v = Math.min(vit, d / dt) * Math.max(.35, 1 - Math.abs(e) * .35); this.v.set(Math.sin(this.ry) * v, 0, Math.cos(this.ry) * v); const x = this.p.x, z = this.p.z; this.F.espace.bouge(this, dt); this.vit = Math.hypot(this.p.x - x, this.p.z - z) / Math.max(dt, 1e-4); this.coince = this.vit < vit * .3 ? (this.coince || 0) + dt : 0; return d; }
  passe(b) { return !!b.bord; } // les murs invisibles du sentier retiennent le joueur, pas elles ; les troncs, si
  arrete() { this.v.set(0, 0, 0); this.vit = 0; }
  court() { if (this.pose) { this.pose = null; this.anim.gestes.forEach(g => g.fin = true); this.anim.gestes.forEach(g => g.fo = .12); } this.anim.allure = 'quadru'; this.plie = mix(this.plie, 0, .3); }
  tourneVers(q, dt, k = 5) { this.ry += ang(Math.atan2(q.x - this.p.x, q.z - this.p.z) - this.ry) * (dt ? Math.min(1, dt * k) : 1); }
  maj(dt) {
    if (!this.prete) return; const F = this.F, J = joueurDe(F), c = F.cam.position; this.t += dt; if (this.fondu) { const k = dt / this.fondu; this.fond += lim(this.fondBut - this.fond, -k, k); if (this.fond === this.fondBut) this.fondu = 0; } const la = this.visible || this.fond < 1; this.maille.visible = la; if (!la) { this.regardee = false; return; }
    this.tm += dt; this.distance = Math.hypot(this.p.x - J.x, this.p.z - J.z); if ((this.tVue -= dt) <= 0 || this.nomMode === 'suit') { this.tVue = .05; this.regardee = vu(F, this.p, this.H + .7); } if (this.regardee) { this.tVu += dt; this.tPasVu = 0; } else { this.tPasVu += dt; } const f = this['m_' + this.nomMode]; const anime = f ? f.call(this, dt, J, c) : false;
    // les yeux : deux points, seulement de près
    const y = this.yeuxBut ?? (this.distance < (this.m.yeux ?? 10) && this.visible ? 1 : 0); this.yeux += lim(y - this.yeux, -dt * 2.5, dt * 4); this.u.uYeux.value = this.yeux * (.82 + .18 * Math.sin(this.t * 1.7 + this.id * 9)); this.tilt += (this.tiltBut - this.tilt) * Math.min(1, dt * (this.vTilt || 1.2));
    this.rb += ang(this.ry - this.rb) * Math.min(1, dt * 14); this.g.position.copy(this.p); if (this.saute) this.g.position.y += this.saute; this.g.rotation.y = this.rb; v1.copy(this.v).multiplyScalar(-.15); this.traine.lerp(v1, Math.min(1, dt * 6)); this.u.uTraine.value.copy(this.traine); this.u.uFond.value = this.fond; this.u.uSol.value = this.p.y; this.u.uTac.value = horloge(F.t || this.t) + this.id * 5;
    // le corps n'avance que douze fois par seconde ; le déplacement, lui, reste continu
    this.tSac += dt; if (anime || this.redessine) { if (this.redessine || this.tSac >= 1 / this.saccade) { this.anim.maj(Math.min(.12, this.tSac), this.vit, 0); this.tSac = 0; this.redessine = false; this.ombre(); } }
  }
  m_fige() { return !this.pose && !this.gele; }
  // ── à demi cachée derrière un tronc
  m_guette(dt, J, c) {
    const o = this.m, T = o.tronc || (o.tronc = [this.p.x, this.p.z]), r = o.r ?? .3; if (!this.guetteP || !this.regardee && this.tPasVu > .4 && !this.retire) { // elle se replace pendant qu'on regarde ailleurs
      const a = Math.atan2(c.x - T[0], c.z - T[1]), s = this.cote = o.cote || this.cote || (Math.random() < .5 ? 1 : -1), n = r + .16; const x = T[0] - Math.sin(a) * n + Math.cos(a) * s * (r + .02), z = T[1] - Math.cos(a) * n - Math.sin(a) * s * (r + .02); if (!this.guetteP || Math.hypot(x - this.p.x, z - this.p.z) > .2) { this.place(x, z, a); this.prend(...POSES[o.accroupie ? 1 : 0]); this.plie = o.accroupie ? 0 : .16; this.penche = 0; this.guetteP = true; this.neuf = true; }
      const k = s > 0 ? 'G' : 'D', y = o.accroupie ? 1.0 : 1.62; v1.set(T[0] + Math.sin(a) * r * .72 + Math.cos(a) * s * r * .80, this.p.y + y * this.ech, T[1] + Math.cos(a) * r * .72 - Math.sin(a) * s * r * .80); v2.set(Math.cos(a) * s, -.35, -Math.sin(a) * s); this.main = { [k]: { p: v1.clone(), pole: v2.clone(), vers: v1.clone().add(new V(-Math.cos(a) * s * .3, -.02, Math.sin(a) * s * .3)) } }; this.doigts = .42; this.penche = s * .30; this.tilt = this.tiltBut = -s * .42; this.anim.regard = c.clone(); if (this.neuf) { this.neuf = false; for (let i = 0; i < 30; i++) this.anim.maj(.05, 0); } this.redessine = true; }
    if (!this.retire && (this.distance < (o.pres ?? 7) || this.regardee && this.tVu > (o.patience ?? 2.4) && this.distance < 30)) { this.retire = .001; this.dep = this.p.clone(); bruit(this.F, 'ombre_glisse', { p: this.p, v: .7 }); o.surRetrait?.(this); }
    if (this.retire) { this.retire += dt; const k = doux(this.retire, .05, .42), a = Math.atan2(c.x - T[0], c.z - T[1]); this.p.set(mix(this.dep.x, T[0] - Math.sin(a) * (r + .25), k), this.p.y, mix(this.dep.z, T[1] - Math.cos(a) * (r + .25), k)); this.penche *= Math.exp(-dt * 9); this.tiltBut = 0; if (this.main) for (const q of Object.values(this.main)) q.k = 1 - k; if (this.retire > .30 && !this.fini) { this.fini = true; this.montre(false, .22); } if (this.fond >= 1) { this.retire = 0; this.fini = false; this.nomMode = 'fige'; } return true; } return false;
  }
  // ── un deux trois
  m_suit(dt, J, c) {
    const o = this.m, pres = o.pres ?? 1.1; if (this.regardee) { this.arrete(); if (this.distance < pres + .25 && this.tVu > .25) this.touche(); return false; } if (this.tPasVu < (o.delai ?? .18)) return false;
    if (o.bond) { if (this.tPasVu - dt < (o.delai ?? .18)) { const d = Math.max(pres * .9, this.distance * o.bond), x = J.x + (this.p.x - J.x) / this.distance * d, z = J.z + (this.p.z - J.z) / this.distance * d; const y = this.ry; v1.copy(this.p); this.place(x, z, y); this.F.espace.degage?.(this); if (vu(this.F, this.p, this.H + .7, 1.2)) this.p.copy(v1); this.tourneVers(J); this.rb = this.ry; this.hasardPose(d); bruit(this.F, 'ombre_glisse', { p: this.p, v: .8 }); this.poseMains(c); } if (this.distance < pres && this.tPasVu > .8) this.touche(); return false; }
    // par à-coups : trois pas, un arrêt
    this.elan = (this.elan ?? 0) - dt; if (this.elan < -.28) { this.elan = hz(.35, .8); bruit(this.F, 'ombre_glisse', { p: this.p, v: .5 }); } if (this.elan < 0) { this.arrete(); return false; } if (this.distance <= pres) { this.arrete(); if (this.tPasVu > .8) this.touche(); return false; } const d = this.marche(dt, J, o.vitesse ?? 2.4, 12); if (this.coince > .8 && this.tPasVu > .8) { this.contourne(J); } if ((this.tPose = (this.tPose || 0) - dt) < 0) { this.tPose = .3; this.tourneVers(J); this.rb = this.ry; this.hasardPose(d); this.poseMains(c); } return false;
  }
  // de près, les mains sont déjà tendues
  poseMains(c) { this.main = null; this.anim.regard = c.clone(); this.doigts = hz(-.02, .16); if (this.distance < 3.2 && this.pose[0] !== 'quadru') { const s = Math.random() < .5 ? 'G' : 'D', k = s === 'G' ? 1 : -1, l = Math.min(1.15, this.distance - .55); v1.set(this.p.x + Math.sin(this.ry) * l + Math.cos(this.ry) * k * .16, c.y - .10, this.p.z + Math.cos(this.ry) * l - Math.sin(this.ry) * k * .16); v2.set(Math.cos(this.ry) * k, -.6, -Math.sin(this.ry) * k); this.main = { [s]: { p: v1.clone(), pole: v2.clone(), vers: c.clone() } }; this.doigts = -.12; } this.redessine = true; for (let i = 0; i < 12; i++) this.anim.maj(.05, 0); }
  contourne(J) { for (let i = 0; i < 8; i++) { const a = Math.random() * 6.28, d = Math.max(2.5, this.distance * .9); v1.set(J.x + Math.sin(a) * d, this.p.y, J.z + Math.cos(a) * d); if (vu(this.F, v1, 2.2, 1.25)) continue; this.place(v1.x, v1.z); this.F.espace.degage?.(this); this.coince = 0; return; } }
  touche() { if (this.touchee) return; this.touchee = true; this.surTouche?.(this); this.m.surTouche?.(this); }
  // ── à quatre pattes
  m_poursuit(dt, J, c) {
    const o = this.m, but = o.but || J, d = Math.hypot(but.x - this.p.x, but.z - this.p.z); this.court(); this.main = null; this.anim.regard = c; this.doigts = .1; this.tiltBut = Math.sin(this.t * 1.3 + this.id * 9) * .3; if (o.fixe && this.regardee) { this.arrete(); return false; } if (!o.but && d < (o.ecart || 0)) { this.vit = o.vitesse ?? 3.7; const j = o.ecart - d; this.p.x -= (but.x - this.p.x) / d * Math.min(j, dt * 3); this.p.z -= (but.z - this.p.z) / d * Math.min(j, dt * 3); this.tourneVers(but, dt); return true; } if (!o.but && d < (o.pres ?? 1.15)) { this.arrete(); this.tourneVers(J, dt); this.touche(); return true; }
    this.marche(dt, but, o.vitesse ?? 3.7, 8); if ((this.tPas = (this.tPas || 0) - dt) < 0) { this.tPas = .34; bruit(this.F, 'ombre_glisse', { p: this.p, v: .55, r: hz(.9, 1.2) }); } if (this.coince > .7 && !this.regardee) this.contourne(J); return true;
  }
  // ── au bord de la lumière
  m_attend(dt, J, c) {
    const o = this.m, C = o.centre || [0, 0], r = (o.r ?? 4) + .30, a0 = o.angle ?? Math.atan2(this.p.x - C[0], this.p.z - C[1]), aj = Math.atan2(J.x - C[0], J.z - C[1]), dc = Math.hypot(this.p.x - C[0], this.p.z - C[1]); const but = v3.set(C[0] + Math.sin(a0) * r, this.p.y, C[1] + Math.cos(a0) * r), loin = Math.hypot(but.x - this.p.x, but.z - this.p.z);
    if (loin > .35 && !this.posee) { this.court(); this.anim.regard = c; this.marche(dt, but, o.vitesse ?? 4.4, 9); if (Math.hypot(this.p.x - C[0], this.p.z - C[1]) < r) { const k = r / Math.hypot(this.p.x - C[0], this.p.z - C[1]); this.p.x = C[0] + (this.p.x - C[0]) * k; this.p.z = C[1] + (this.p.z - C[1]) * k; } if (this.coince > 1) this.posee = true; return true; }
    if (!this.posee || !this.pose) { this.posee = true; this.arrete(); this.tourneVers(J); const V0 = this.variante; this.prend(...POSES[[0, 1, 3, 6][V0]]); this.plie = [.22, 0, .30, 0][V0]; this.tTic = hz(.6, 2.5); this.doigts = [.05, .10, .05, .1][V0]; this.anim.regard = c.clone(); this.redessine = true; if (!o.muet && !this.mur) this.mur = bruit(this.F, 'ombre_murmure', { p: this.p, v: .5, boucle: true }); }
    // elle ne bouge que pour nous garder en face, d'un coup, et pour pencher la tête, lentement, trop loin
    if ((this.tTic -= dt) < 0) { this.tTic = hz(1.4, 5); this.vTilt = Math.random() < .35 ? 26 : .9; this.tiltBut = (this.tilt > 0 ? -1 : 1) * hz(.25, .85); if (this.variante === 2) this.tendre = !this.tendre; const e = ang(Math.atan2(J.x - this.p.x, J.z - this.p.z) - this.ry); if (Math.abs(e) > .3) this.ry += e; }
    // une main cherche la limite, la touche, se retire
    if (this.variante === 2) { this.kM = (this.kM || 0) + ((this.tendre ? 1 : 0) - (this.kM || 0)) * Math.min(1, dt * (this.tendre ? 1.1 : 14)); const s = this.id < .5 ? 'G' : 'D', k = s === 'G' ? 1 : -1, x = Math.sin(this.ry), z = Math.cos(this.ry), l = .30 + .34 * this.kM; this.main = this.kM > .02 ? { [s]: { p: new V(this.p.x + x * l + z * k * .18, this.p.y + (1.05 + .50 * this.kM) * this.ech, this.p.z + z * l - x * k * .18), pole: new V(z * k, -.8, -x * k), k: Math.min(1, this.kM * 1.6), vers: new V(this.p.x + x * (l + .1) + z * k * .18, this.p.y + 3, this.p.z + z * (l + .1) - x * k * .18) } } : null; }
    this.anim.regard = this.regard0 ||= new V(); this.regard0.lerp(c, Math.min(1, dt * 1.5)); return Math.abs(this.tiltBut - this.tilt) > .01 || this.variante === 2 || this.tm < 3;
  }
  m_fuit(dt, J) { const o = this.m; if (!o.dir) { o.dir = new V(this.p.x - J.x, 0, this.p.z - J.z).normalize(); bruit(this.F, 'ombre_cri', { p: this.p, v: .5, r: 1.2 }); } this.court(); this.anim.regard = null; v3.copy(this.p).addScaledVector(o.dir, 4); this.marche(dt, v3, o.vitesse ?? 7, 10); const T = o.duree ?? 1.6; if (this.tm > T * .35 && this.fondBut < 1) this.montre(false, T * .65); return true; }
  // ── devant les yeux : la tête collée, les mains de chaque côté de l'image
  m_attrape(dt, J, c) {
    const F = this.F, k = lim(this.tm / (this.m.t ?? .16)), D = F.cam.getWorldDirection(new V()), l = Math.atan2(-D.x, -D.z), fx = -Math.sin(l), fz = -Math.cos(l), pl = Math.hypot(D.x, D.z), d = (this.m.d ?? .62) * Math.max(.45, pl), my = lim(D.y, -.8, .6) * (this.m.d ?? .62); if (!this.pose || this.pose[0] !== 'furtif') { this.prend('furtif', .25, { h: .30 }); } this.yeuxBut = 1; this.u.uBord.value.setRGB(.016 * k, .0016 * k, .0014 * k); this.u.uGrosO.value = 1.1 + .35 * k; this.tilt = this.tiltBut = Math.sin(this.tm * 31) * .05 + .28; this.anim.regard = c; this.ry = this.rb = l + PI; this.ry = Math.atan2(-fx, -fz); this.rb = this.ry; this.g.position.copy(this.p); this.g.rotation.y = this.rb; this.g.updateMatrixWorld(true); this.tete(v3); const X = c.x + fx * d, Z = c.z + fz * d; v3.set(this.p.x + X - v3.x, 0, this.p.z + Z - v3.z); this.p.x = mix(this.dep.x, v3.x, k * k); this.p.z = mix(this.dep.z, v3.z, k * k); this.saute = (c.y + .02 + my - this.tete(v4).y) * k; this.doigts = .5;
    this.main = {}; for (const [s, j] of [['G', 1], ['D', -1]]) { const px = fz * j, pz = -fx * j; this.main[s] = { p: new V(c.x + fx * .34 + px * .36, c.y - .12 + my * .5, c.z + fz * .34 + pz * .36), pole: new V(px, .5, pz), k, vers: new V(c.x - fx * .1 + px * .20, c.y + .02 + my * .2, c.z - fz * .1 + pz * .20) }; } return true;
  }
  etat() { return { p: this.p.toArray(), ry: this.ry, visible: this.visible, mode: this.nomMode }; }
  libere() { this.tais(); this.g?.removeFromParent(); this.mat?.dispose(); this.maille?.skeleton.dispose(); this.prete = false; }
}
// ───────────────────────────── la meute : plusieurs ombres, un seul modèle
/* poursuite(route, { ecart: 7, vitesse: 3.7, bord: 3, front: 12 }) : route = axe du chemin [[x, z]…], du départ vers l'école.
   Deux derrière, sur le chemin ; les autres de chaque côté, entre les troncs ; l'une d'elles coupe la route, toujours loin devant, et repart aussitôt.
   Celle que l'on regarde bien en face s'arrête net ; elle se rattrape dès qu'on la quitte des yeux. Si l'on ralentit, celles de derrière arrivent : surTouche(ombre).
   cercle([x, z], r, { de, a }) : elles viennent se ranger au bord de la lumière, entre les angles de et a (0 = vers +z), et n'entrent pas. */
export class Meute {
  constructor(F, n = 5, o = {}) { Object.assign(this, { F, o, mode: null, L: Array.from({ length: Math.max(1, n) }, (_, i) => new Ombre(F, { ech: [1, 1.08, .92, 1.04, .88, 1.12][i % 6], ...o })), surTouche: o.surTouche || null, t: 0 }); }
  async charge() { for (const O of this.L) await O.charge(); return this; }
  // position le long du chemin
  axe(route) { const L = [0]; for (let i = 1; i < route.length; i++) L.push(L[i - 1] + Math.hypot(route[i][0] - route[i - 1][0], route[i][1] - route[i - 1][1])); this.route = route; this.long = L; this.sJ = null; }
  point(s, l = 0, o = new V()) { const R = this.route, L = this.long, fin = L[L.length - 1]; let i = 1; while (i < R.length - 1 && L[i] < s) i++; const k = (s - L[i - 1]) / Math.max(.01, L[i] - L[i - 1]), dx = (R[i][0] - R[i - 1][0]) / Math.max(.01, L[i] - L[i - 1]), dz = (R[i][1] - R[i - 1][1]) / Math.max(.01, L[i] - L[i - 1]), K = s > fin || s < 0 ? (s - L[i - 1]) : k * (L[i] - L[i - 1]); return o.set(R[i - 1][0] + dx * K - dz * l, 0, R[i - 1][1] + dz * K + dx * l); }
  abscisse(p) { const R = this.route, L = this.long; let m = 1e9, s = 0; for (let i = 1; i < R.length; i++) { const ax = R[i - 1][0], az = R[i - 1][1], dx = R[i][0] - ax, dz = R[i][1] - az, l2 = dx * dx + dz * dz || 1, k = lim(((p.x - ax) * dx + (p.z - az) * dz) / l2), d = Math.hypot(p.x - ax - dx * k, p.z - az - dz * k); if (d < m) { m = d; s = L[i - 1] + k * Math.sqrt(l2); } } return s; }
  poursuite(route, o = {}) {
    this.mode = 'poursuite'; this.p = { ecart: 7, vitesse: 3.7, bord: 3, front: 12, ...o }; this.axe(route); const s = this.sJ = this.abscisse(joueurDe(this.F)); this.vJ = 4;
    this.L.forEach((O, i) => { const c = O.c = { role: i < 2 && this.L.length > 3 || !i ? 'dos' : i === this.L.length - 1 && this.L.length > 2 ? 'coupe' : 'flanc', cote: i & 1 ? 1 : -1, k: hz(), gel: 0, t: 0 }; c.ds = c.role === 'dos' ? -this.p.ecart - i * 4.5 : c.role === 'coupe' ? this.p.front + 6 : hz(3, 9); c.l = c.role === 'dos' ? (i ? 1.6 : -.3) : c.cote * (this.p.bord + hz(1, 4)); O.mode('fige'); O.montre(true, .5); O.surTouche = q => this.surTouche?.(q); O.touchee = false; const q = this.point(s + c.ds, c.l, v3); O.place(q.x, q.z, Math.atan2(joueurDe(this.F).x - q.x, joueurDe(this.F).z - q.z)); O.court(); }); return this;
  }
  cercle(C, r, o = {}) { this.mode = 'cercle'; const c = Array.isArray(C) ? C : [C.x, C.z], n = this.L.length, de = o.de ?? -1.2, a = o.a ?? 1.2; this.L.forEach((O, i) => { const an = de + (a - de) * (n < 2 ? .5 : i / (n - 1)) + hz(-.06, .06); O.posee = false; if (!O.visible) O.montre(true, .4); O.mode('attend', { centre: c, r: r + (i % 3) * .22, angle: an, pose: o.poses?.[i] ?? [0, 3, 2, 1, 0, 2][i % 6], vitesse: o.vitesse ?? 5, yeux: o.yeux ?? 12, muet: i % 3 > 0 }); }); return this; }
  disperse(o) { this.mode = 'disperse'; this.L.forEach(O => O.visible && O.mode('fuit', { ...o })); return this; }
  montre(oui, f) { this.L.forEach(O => O.montre(oui, f)); if (!oui) this.mode = null; return this; }
  habit(o) { this.L.forEach(O => O.habit(o)); return this; }
  get plusPres() { return this.L.reduce((m, O) => O.visible && O.distance < (m?.distance ?? 1e9) ? O : m, null); }
  maj(dt) { this.t += dt; if (this.mode === 'poursuite') this.mene(dt); for (const O of this.L) O.maj(dt); }
  mene(dt) {
    const F = this.F, J = joueurDe(F), P = this.p, s = this.abscisse(J), ds = lim((s - this.sJ) / Math.max(dt, 1e-3), -6, 6); this.vJ += (ds - this.vJ) * Math.min(1, dt * 2.5); this.sJ = s; const fw = F.cam.getWorldDirection(v5);
    for (const O of this.L) {
      const c = O.c; if (!O.visible) continue; c.t += dt; const dx = O.p.x - F.cam.position.x, dz = O.p.z - F.cam.position.z, d = Math.hypot(dx, dz) || 1, face = (dx * fw.x + dz * fw.z) / (d * Math.hypot(fw.x, fw.z)); const fixe = O.regardee && face > .955 && d < 26 && c.role !== 'coupe'; c.vu = fixe ? c.vu + dt : 0;
      O.anim.regard = F.cam.position; O.doigts = .1; O.main = null; if (O.pose && !fixe && (c.role !== 'coupe' || c.passe)) O.court(); O.tiltBut = Math.sin(this.t * 1.1 + c.k * 9) * .35; if (c.vu > .12) { O.arrete(); O.gele = true; O.m = { yeux: 24 }; continue; } O.gele = false; O.m = { yeux: c.role === 'coupe' ? 30 : 17 }; // regardée en face : figée au milieu d'un bond
      if (c.role === 'dos') { // l'écart se resserre dès que l'on n'avance plus assez vite
        c.e = Math.max(.9, Math.min(P.ecart * 1.6 + 5, (c.e ?? -c.ds) + (this.vJ - P.vitesse) * dt)); if (this.vJ > P.vitesse && c.e > -c.ds) c.e += (-c.ds - c.e) * dt * .5; const q = this.point(s - c.e, c.l * lim((c.e - 1) / 3) + Math.sin(this.t * .9 + c.k * 6) * .5 * lim(c.e / 6), v3); this.va(O, q, dt, Math.max(P.vitesse, this.vJ) * 1.5); if (Math.hypot(O.p.x - J.x, O.p.z - J.z) < (P.pres ?? 1.15)) O.touche();
      } else if (c.role === 'flanc') { // entre les troncs, un peu devant, un peu derrière
        if ((c.chg = (c.chg ?? 2) - dt) < 0) { c.chg = hz(1.6, 4); c.ds = hz(1, 11); c.l = c.cote * (P.bord + hz(.8, 5.5)); } const q = this.point(s + c.ds, c.l, v3); if (d > 20 && !O.regardee || O.coince > 1 && !O.regardee) this.replace(O, s); else this.va(O, q, dt, Math.max(P.vitesse, this.vJ) * 1.45);
      } else { // loin devant : elle attend debout au bord, puis traverse d'une traite
        const e = c.s === undefined ? 99 : c.s - s; if (c.s === undefined || e < 4 && !c.passe || c.passe && !O.regardee && c.t > 1) { if (e < 9 || !O.regardee || c.s === undefined) { c.cote *= -1; c.passe = false; c.s = s + P.front + hz(5, 9); const q = this.point(c.s, c.cote * (P.bord + 1.6), v3); if (c.s < this.long[this.long.length - 1] - 6 && (Math.hypot(q.x - J.x, q.z - J.z) > 19 || !vu(F, q, 2.2, 1))) { O.montre(false); O.place(q.x, q.z, Math.atan2(J.x - q.x, J.z - q.z)); O.hasardPose(9); O.montre(true, .8); } else { c.s = undefined; if (O.p.distanceTo(J) < 12 && !O.regardee) this.replace(O, s); } } }
        else if (!c.passe) { if (e < P.front) { c.passe = true; c.t = 0; bruit(F, 'ombre_cri', { p: O.p, v: .5, portee: 40 }); } } else { const q = this.point(c.s + 1.5, -c.cote * (P.bord + 6), v3); this.va(O, q, dt, 8.5, 12); }
      } }
  }
  va(O, q, dt, vit, tour = 8) { O.marche(dt, q, vit, tour); if ((O.tPas = (O.tPas || 0) - dt) < 0) { O.tPas = hz(.3, .42); bruit(this.F, 'ombre_glisse', { p: O.p, v: .5, r: hz(.85, 1.25) }); } }
  // hors de la vue : elle a coupé à travers bois
  replace(O, s) { const c = O.c; for (let i = 0; i < 6; i++) { const q = this.point(s + hz(-6, 9), c.cote * (this.p.bord + hz(1.5, 6)), v3); if (vu(this.F, q, 2.2, 1.1)) { c.cote *= -1; continue; } O.place(q.x, q.z, Math.atan2(joueurDe(this.F).x - q.x, joueurDe(this.F).z - q.z)); this.F.espace.degage?.(O); O.coince = 0; return; } }
  libere() { this.L.forEach(O => O.libere()); }
}

// ───────────────────────────── les papiers soulevés par un coup : quatre-vingts bouts, un seul appel ; tout près de l'œil ils rétrécissent, jamais une feuille ne bouche la vue
const VP = /*glsl*/`in vec4 aP; out vec3 vN, vW; out vec2 vU; flat out float vH; uniform vec3 uO; uniform float uAge, uF; float hs(float x){ return fract(sin(x * 127.1 + 3.7) * 43758.5453); }
void main(){ float g = aP.z, a = g * 6.2832, v = (2.2 + 6.5 * hs(g * 7.)) * uF, t = max(0., uAge - .05 * hs(g * 3.)), f = 1. - exp(-t * 2.6); vec3 p = uO + vec3(cos(a), 0., sin(a)) * (.5 * uF + v * f / 2.6); float h0 = (1.2 + 4.2 * hs(g * 11.)) * sqrt(uF), tc = .38 + .12 * hs(g * 5.); float y = h0 * f / 2.6 * 2.2 - .55 * max(0., t - tc) * (1. + hs(g * 13.)); float pose = step(y, .015); y = max(y, .012 + .004 * hs(g)); p.y += y; p.xz += (1. - pose) * .16 * vec2(sin(t * 3.1 + g * 50.), cos(t * 2.7 + g * 31.));
 float b = mix(t * (3. + 6. * hs(g * 17.)) + g * 40., 0., pose), c = mix(t * (2. + 5. * hs(g * 19.)), 0., pose), e = g * 90.; vec3 q = vec3(aP.x, 0., aP.y) * aP.w * (1. - smoothstep(5., 6.5, uAge)) * step(.001, uAge); vec3 n = vec3(0., 1., 0.); mat3 R = mat3(cos(e), 0., -sin(e), 0., 1., 0., sin(e), 0., cos(e)) * mat3(1., 0., 0., 0., cos(b), sin(b), 0., -sin(b), cos(b)) * mat3(cos(c), sin(c), 0., -sin(c), cos(c), 0., 0., 0., 1.); vN = R * n; vH = hs(g * 23.); vU = aP.xy; q *= smoothstep(.45, 2., distance(p, cameraPosition)); p += R * q; vW = p; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`;
const FP = /*glsl*/`precision highp float; in vec3 vN, vW; in vec2 vU; flat in float vH; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn;
${LUMIERES}
void main(){ if (abs(vU.x) > .92 - .22 * fract(sin(floor(vU.y * 9.) * 91. + vH * 60.) * 437.) || abs(vU.y) > .94 - .18 * fract(sin(floor(vU.x * 8.) * 53. + vH * 31.) * 837.)) discard; vec3 D = cameraPosition - vW; float d = max(length(D), 1e-4); D /= d; vec3 N = normalize(vN + vec3(0., 1e-9, 0.)); if (dot(N, D) < 0.) N = -N; vec3 l = uPAmb[pieceDe(vW)].rgb; for (int i = 0; i < ${NL}; i++) { if (i >= uNL) break; vec3 L; vec3 a = lampe(i, vW, N, L); l += a * (.25 + .75 * max(0., dot(N, L))); } float li = step(.35, vH) * step(.55, fract(vU.y * 5.)) * step(abs(vU.x), .7) * step(.2, vU.y + .9); vec3 c = mix(vec3(.62, .58, .52), vec3(.02), step(.62, vH) * .97) * (1. - .55 * li) * l * 1.6; c = mix(uBr.rgb, c, exp(-d * uBr.w)); s = vec4(sain(c), 1.); sn = vec4(normalize((viewMatrix * vec4(N, 0.)).xyz), d); }`;
export class Papiers {
  constructor(F, n = 80) { const P = [], I = [], h = suite(19); for (let i = 0; i < n; i++) { const g = (i + h() * .8) / n, t = .05 + h() * h() * .16; for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) P.push(x, y * 1.35, g, t); const b = i * 4; I.push(b, b + 1, b + 2, b, b + 2, b + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 12), 3)); g.setAttribute('aP', new THREE.BufferAttribute(new Float32Array(P), 4)); g.setIndex(I); this.u = { ...commun, uO: { value: new V() }, uAge: { value: 0 }, uF: { value: 1 } }; this.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: this.u, vertexShader: VP, fragmentShader: FP, side: THREE.DoubleSide })); this.m.frustumCulled = false; this.m.userData.sansOmbre = 1; this.m.visible = false; F.scene.add(this.m); }
  jette(p, force = 1) { this.u.uO.value.copy(p); this.u.uAge.value = .001; this.u.uF.value = force; this.m.visible = true; return this; }
  maj(dt) { if (this.m.visible && (this.u.uAge.value += dt) > 6.6) this.m.visible = false; }
  libere() { this.m.removeFromParent(); this.m.geometry.dispose(); this.m.material.dispose(); }
}

// ───────────────────────────── les élèves : des ombres d'enfants, debout, de dos ; elles ne bougent jamais
/* Eleves(F, places) : places [{ p, ry }…]. tourne(ry) (un angle, une fonction (p, i) → angle, ou un point à regarder) : dès que plus aucune n'est à l'écran, toutes sont tournées d'un coup ; tourne(ry, true) : tout de suite. surTourne() ensuite.
   Aucune image de mouvement, jamais : ni respiration, ni bord qui tremble. C'est ce qui les rend fausses. */
// les yeux d'un élève : deux carrés sans surface, accrochés à l'os de la tête et ouverts par le dessin de l'encre ; la figure de papier, elle, n'en a pas
function regardPale(geo, sq) {
  const A = geo.attributes, n = A.position.count, os = sq.bones.findIndex(b => b.name === 'tete'), M = sq.boneInverses[os].clone().invert(), P = new V().setFromMatrixPosition(M), q = new V(); let haut = -9, face = -9; for (let i = 0; i < n; i++) haut = Math.max(haut, A.position.getY(i)); const y = Math.min(P.y + .13, mix(P.y, haut, .42)); for (let i = 0; i < n; i++) { q.fromBufferAttribute(A.position, i); if (Math.abs(q.y - y) < .035 && Math.abs(q.x - P.x) < .06) face = Math.max(face, q.z); } if (face < -8) face = P.z + .1;
  const aG = new Float32Array((n + 8) * 4), I = geo.index ? [...geo.index.array] : Array.from({ length: n }, (_, i) => i); for (let i = 0; i < n; i++) aG[i * 4 + 1] = 1;
  for (const nom in A) { const a = A[nom], T = new a.array.constructor((n + 8) * a.itemSize); if (a.isInterleavedBufferAttribute) { for (let i = 0; i < n; i++) for (let k = 0; k < a.itemSize; k++) T[i * a.itemSize + k] = a.data.array[i * a.data.stride + a.offset + k]; } else T.set(a.array); geo.setAttribute(nom, new THREE.BufferAttribute(T, a.itemSize, a.normalized)); }
  if (!A.uv) geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array((n + 8) * 2), 2));
  const B = geo.attributes; for (let e = 0; e < 2; e++) for (let k = 0; k < 4; k++) { const j = n + e * 4 + k; B.position.setXYZ(j, P.x + (e ? .036 : -.036), y + (e ? .003 : 0), face + .004); B.normal.setXYZ(j, 0, 0, 1); B.uv.setXY(j, e, 2); B.skinIndex.setXYZW(j, os, 0, 0, 0); B.skinWeight.setXYZW(j, 1, 0, 0, 0); aG.set([4, k === 1 || k === 2 ? 1 : -1, k > 1 ? 1 : -1, .0105], j * 4); }
  geo.setAttribute('aG', new THREE.BufferAttribute(aG, 4)); for (const b of [n, n + 4]) I.push(b, b + 1, b + 2, b, b + 2, b + 3); geo.setIndex(I);
}
const POSE_E = [['repos', .1, 0], ['repos', .55, .10], ['peur', .2, 0], ['repos', .8, -.12], ['peur', .7, .06], ['repos', .35, 0]];
export class Eleves {
  constructor(F, places, o = {}) { Object.assign(this, { F, o, places: places.map(q => ({ p: Array.isArray(q.p) ? new V(...q.p) : q.p.clone(), ry: q.ry ?? 0 })), L: [], attente: null, visible: false, surTourne: null, yeux: 0 }); this.prete = false; }
  async charge() {
    const base = this.F.base || 'res/', [bib, ...G] = await Promise.all([animations(base), ...[1, 2, 3, 4].map(i => modele('eleve' + i, base + 'perso/'))]); this.mat = encre({ mono: true, tremble: 0, gros: 1.1, brume: .55, frange: 1.3, grat: .10 }); this.mat.u.uYeux.value = 1; this.mat.u.uOeil.value.setRGB(.62, .56, .48);
    this.places.forEach((q, i) => { const g = G[i % 4], s = clone(g.scene), os = new Map(); let m = null; s.traverse(n => { if (n.isBone) os.set(n.name, n); if (n.isSkinnedMesh) m = n; }); const geo = m.geometry; if (!geo.attributes.aG) regardPale(geo, m.skeleton); m.material = this.mat; m.frustumCulled = false; if (this.F.espace && !this.b?.[i]) (this.b ||= [])[i] = this.F.espace.boite({ c: [q.p.x, .7, q.p.z], h: [.20, .7, .20], vue: false, actif: false, son: 'meuble' }); const rac = new THREE.Group(); rac.add(s); rac.position.copy(q.p); rac.rotation.y = q.ry; rac.scale.setScalar([1, 1.06, .96, 1.03, .99, 1.08, .94, 1.02][i % 8]); rac.visible = false; this.F.scene.add(rac);
      const A = new Animateur(bib, s, os, g.parser.json.extras || {}), [c, t, inc] = POSE_E[i % POSE_E.length], cl = bib.clips[c] ? c : 'repos'; A.joue(cl, { tenir: true, boucle: false, fondu: 0, vitesse: 0, debut: t * bib.clips[cl].dur }); A.gestes[0].w = 1; for (let k = 0; k < 8; k++) A.maj(.03, 0); const te = os.get('tete'), co = os.get('cou'); te.quaternion.multiply(q1.setFromEuler(e1.set(.10, 0, inc))); co.quaternion.multiply(q1.setFromEuler(e1.set(.06, 0, inc * .6))); this.L.push({ rac, m, os, p: q.p, i }); });
    this.prete = true; return this;
  }
  montre(oui) { this.visible = oui; for (const e of this.L) { e.rac.visible = oui; if (this.b?.[e.i]) this.b[e.i].actif = oui; this.F.lum?.bouge?.(H0.copy(e.p).setY(e.p.y + .8), .8); } return this; }
  // un seul, posé ailleurs : p, lacet ; les autres restent où ils sont. Sa boîte de la classe ne gêne plus.
  deplace(i, x, z, ry) { const e = this.L[i]; e.rac.position.set(x, 0, z); e.rac.rotation.y = ry; if (this.b?.[i]) this.b[i].actif = false; return e.rac; }
  // la tête d'un seul fait le tour, d'un coup ; k 0 : elle revient en place
  vrille(i, k = 1) { const e = this.L[i], b = e.os.get('tete'); e.q0 ||= b.quaternion.clone(); b.quaternion.copy(e.q0); if (k) { b.updateWorldMatrix(true, false); wq(b, q1); q2.setFromAxisAngle(HAUT, PI * k).multiply(q1); wq(b.parent, q3).invert(); b.quaternion.copy(q3.multiply(q2)); } b.updateMatrixWorld(true); return this; }
  get vus() { return this.visible && this.L.some(e => vu(this.F, e.p, 1.4, 1.12)); }
  tourne(ry, vite = false) { this.attente = ry; if (vite) this.applique(); return this; }
  applique() { const r = this.attente; this.attente = null; for (const e of this.L) { const a = typeof r === 'number' ? r : typeof r === 'function' ? r(e.p, e.i) : Math.atan2((r.x ?? r[0]) - e.p.x, (r.z ?? r[2]) - e.p.z); e.rac.rotation.y = a; this.F.lum?.bouge?.(H0.copy(e.p).setY(e.p.y + .8), .8); } this.tournees = true; this.surTourne?.(); }
  remet() { this.attente = null; this.tournees = false; this.places.forEach((q, i) => { this.vrille(i, 0); this.L[i].rac.rotation.y = q.ry; }); return this; }
  maj(dt) { if (!this.prete) return; if (this.attente !== null) { this.hors = this.vus ? 0 : (this.hors || 0) + dt; if (this.hors > .12) { this.hors = 0; this.applique(); } } }
  libere() { for (const e of this.L) { e.rac.removeFromParent(); e.m.skeleton.dispose(); } this.mat?.dispose(); this.L.length = 0; this.prete = false; }
}
