// La peluche de Simon, sur le petit bureau : un vrai jouet cousu (outils/peluche.py), en velours, avec des mèches qui suivent le mouvement.
// On clique, elle se lève et danse ; on reclique, elle retombe assise. Tout est calculé à partir du temps de la musique, sans image clé : rien ne saute, à n'importe quelle cadence.
import * as THREE from 'three';
import { LUMIERES, commun, NL } from '../noyau/lumiere.js';
const V = THREE.Vector3, Q = THREE.Quaternion, PI = Math.PI, ECH = .0172, BPM = 132, TEMPS = 60 / BPM, COQUES = 4, E = new THREE.Euler();
const lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, doux = x => { x = lim(x); return x * x * x * (x * (x * 6 - 15) + 10); }, cloche = x => x > -1 && x < 1 ? Math.cos(x * PI / 2) ** 2 : 0, mod = (a, n) => (a % n + n) % n;

// ── le velours : des coques de poils très courts, un reflet rasant, les creux cuits dans le maillage
const VS = /*glsl*/`
#include <common>
#include <skinning_pars_vertex>
in vec4 aCol, aMat; out vec3 vN, vW, vL; out vec4 vC, vM; out float vK; uniform float uPoil;
void main(){ vC = aCol; vM = aMat; vL = position; vec3 transformed = position; float k = 0.;
 #ifdef COQUE
 k = float(gl_InstanceID + 1) / ${COQUES}.;
 #endif
 #include <skinbase_vertex>
 mat4 sm = mat4(0.); sm += skinWeight.x * boneMatX; sm += skinWeight.y * boneMatY; sm += skinWeight.z * boneMatZ; sm += skinWeight.w * boneMatW; sm = bindMatrixInverse * sm * bindMatrix;
 vec3 n = normalize(mat3(modelMatrix) * (mat3(sm) * normal) + vec3(0., 1e-9, 0.)); vec4 p = modelMatrix * (sm * vec4(transformed, 1.)); p.xyz += (n * k + vec3(0., -.35, 0.) * k * k) * uPoil * aMat.x; vN = n; vW = p.xyz; vK = k; gl_Position = projectionMatrix * viewMatrix * p; }`;
const FS = /*glsl*/`
precision highp float; in vec3 vN, vW, vL; in vec4 vC, vM; in float vK; layout(location = 0) out vec4 sortie; layout(location = 1) out vec4 sortieN; uniform sampler2D uVis; uniform vec3 uAmb, uDirL, uRim; uniform float uGam;
${LUMIERES}
float hash(vec3 p){ p = fract(p * .3183 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float nz(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void main(){
 // les fibres grossissent avec la distance : jamais plus fines qu'un pixel, donc jamais de fourmillement quand elle danse
 float px = length(fwidth(vL)), o = max(0., log2(px * 1.5 / .024)), o0 = floor(o), e0 = 1. / (.024 * exp2(o0)); float f = mix(nz(vL * e0), nz(vL * e0 * .5), fract(o));
 #ifdef COQUE
 if (f < .22 + vK * .42) discard;
 #endif
 vec3 a = pow(vC.rgb, vec3(2.2)); float fil = 0.; vec3 N = normalize(vN), Vu = normalize(cameraPosition - vW);
 if (vM.y > .5 && vL.z > 0.) { vec2 q = vec2((vL.x + 2.7) / 5.4, 1. - (vL.y - 6.08) / 4.05); vec4 t = texture(uVis, q); if (t.a > .02) { a = mix(a, pow(t.rgb / max(t.a, .01), vec3(2.2)), t.a); fil = t.a; }
  #ifdef COQUE
  if (fil > .35 && vK > .3) discard;
  #endif
 }
 float couche = nz(vL * 1.7) - .5, ao = vC.a; N = normalize(N + (vec3(nz(vL * 1.1 + 7.), nz(vL * 1.1 + 31.), nz(vL * 1.1 + 53.)) - .5) * .12);
 a *= mix(1., .93 + .14 * f, .8 * (1. - fil * .8)) * (1. + couche * .07); if (fil > .3) a *= 1. + .16 * sin((vL.x + vL.y * .8) * 95.) * (1. - smoothstep(.006, .02, px));
 #ifdef COQUE
 a *= mix(.90, 1.08, vK);
 #endif
 float om = mix(.24, 1., smoothstep(.02, .78, ao)), nv = clamp(dot(N, Vu), 0., 1.), ras = pow(1. - nv, 2.6); vec3 bleu = vec3(.86, .84, .88);
 float h = smoothstep(-.7, .9, dot(N, normalize(uDirL + vec3(0., 1e-4, 0.)))); vec3 lum = uAmb * mix(bleu * .62, vec3(1.18), h) * om, duvet = uAmb * ras * .55 * om;
 for (int i = 0; i < ${NL}; i++) { if (i >= uNL) break; vec3 l; vec3 c = lampe(i, vW, N, l); float d = dot(N, l), z = smoothstep(-.42, 1., d); lum += c * z * mix(.55, 1., om); duvet += c * ras * (.25 + .75 * smoothstep(-.6, .5, d)) * .8 * om; }
 float m = max(lum.r, max(lum.g, lum.b)); if (m > .42) lum *= (.42 + .30 * (1. - exp((.42 - m) / .30))) / m;
 vec3 col = a * lum + (a * .75 + .045) * duvet * (1. - fil * .6) + uRim * ras * (.3 + .7 * max(N.y, 0.)) * om * .35;
 col = brume(col, vW, cameraPosition); sortie = vec4(sain(pow(max(col, 0.), vec3(uGam))), 1.); sortieN = vec4(normalize((viewMatrix * vec4(N, 0.)).xyz), -distance(vW, cameraPosition)); }`;

// ── la danse, en temps de musique (32 temps, puis on recommence) : 8 de rênes, 8 de lasso, 8 de pas de côté, 8 pour revenir
// Un état : hanches, buste, tête (angles), pieds et mains (positions). Côté « G » : +x, la gauche de Simon.
const PAS = [1, -1, 1, 1, -1, 1, -1, -1], ALLER = .55; // droite, gauche, droite-droite, gauche, droite, gauche-gauche
const rebond = t => -Math.cos(t * 2 * PI) + .14 * Math.cos(t * 4 * PI), autour = (t, f) => { let s = 0; for (let b = Math.floor(t) - 2; b <= Math.floor(t) + 2; b++) s += f(b, PAS[mod(b, 8)]); return s; };
const leve = (t, s) => autour(t, (b, c) => c === s ? cloche((t - b - .42) / .60) : 0), appui = t => autour(t, (b, c) => -c * cloche(t - b - .40));
const vide = () => ({ hx: 0, hy: 2.96, hz: 0, by: 0, bx: 0, bz: 0, ty: 0, tx: 0, tz: 0, cy: 0, cx: 0, cz: 0, p: { G: [.98, .8, 0, 0, .22, 0], D: [-.98, .8, 0, 0, -.22, 0] }, m: { G: [2, 4, .6], D: [-2, 4, .6] }, c: { G: [1, -.2, -.6], D: [-1, -.2, -.6] }, g: { G: 0, D: 0 } });
function galop(t, e) { // le pas du cheval : un genou part sur le côté, l'autre jambe encaisse
  const a = appui(t), a2 = appui(t - .16), r = rebond(t - .02); e.hx = .46 * a; e.hy = 2.90 + .20 * r; e.hz = .05 * Math.sin(t * PI); e.bz = -.15 * a; e.by = .10 * a2; e.bx = .05 - .05 * r; e.tz = .11 * a2; e.ty = -.10 * a2; e.tx = .08 + .06 * rebond(t - .14);
  for (const [n, s] of [['G', 1], ['D', -1]]) { const l = leve(t, s), l2 = leve(t - .10, s); e.p[n] = [s * (1.08 + .98 * l), .8 + 1.52 * l, .05 + .46 * l, .34 * l - .6 * (l - l2), s * (.24 + .46 * l), s * .26 * l2]; e.g[n] = l; }
  e.cx = -.03 + .085 * rebond(t - .22); e.cz = -.09 * appui(t - .26); return e;
}
function renes(t) { const e = galop(t, vide()), r = rebond(t - .10), q = Math.sin(t * PI); e.m.G = [-.16 + .05 * q, 5.06 + .42 * r, 2.06]; e.m.D = [.20 + .05 * q, 4.74 + .42 * rebond(t - .16), 1.80]; e.c.G = [1, .05, .1]; e.c.D = [-1, .05, .1]; e.by += .20 * Math.sin(t * PI / 4); e.cy = .16 * Math.sin(t * PI / 4 - .5); return e; }
function lasso(t) { // un tour de lasso tous les deux temps, l'autre main tient le coude
  const e = galop(t, vide()), a = -t * PI - .6, r = rebond(t - .10); e.m.D = [-3.30 + .9 * e.hx + .74 * Math.cos(a), 7.10 + .86 * Math.sin(a), 1.20 + .50 * Math.cos(a + .9)]; e.c.D = [-1, -.5, .0]; e.m.G = [-.66, 5.04 + .26 * r, 1.90]; e.c.G = [1, .05, .1]; const b = .5 - .5 * Math.cos(t * PI / 4); e.by += .10 - .22 * b; e.cy = .10 - .42 * b; e.cz += -.10 + .03 * Math.sin(a); e.tz += -.05; e.cx -= .05; return e; }
function cote(t, s) { // pas chassés vers s, tête tournée de l'autre côté : un pied ouvre, l'autre part loin et se referme
  const e = vide(), c = lim(Math.floor(t / 2), 0, 3), u = t - 2 * c, x0 = c * ALLER, r = rebond(t - .02), cl = (m, w) => cloche((u - m) / w) + cloche((u + 2 - m) / w) + cloche((u - 2 - m) / w), k = cl(1.18, .74), f = cl(1.18, .56), o = cl(.42, .46), m = s > 0 ? 'G' : 'D', n = s > 0 ? 'D' : 'G', bal = Math.sin(t * PI);
  const X = x => s * x; e.hx = X(x0 + ALLER * doux(u / 1.7) + .40 * k - .10 * o); e.hy = 2.92 + .16 * r; e.bz = X(-.17 * k + .05 * o); e.by = X(-.12 - .10 * k); e.bx = .03 - .04 * r; e.tz = X(.10 * cl(1.30, .74)); e.ty = X(-.10 + .06 * bal); e.tx = .05 + .05 * rebond(t - .14);
  e.p[m] = [X(.98 + x0 + ALLER * doux(u / .86) + .22 * cl(.80, .80)), .8 + .52 * o, .10 * o, .12 * o, X(.25 + .2 * o), X(.14 * o)]; e.p[n] = [X(-.98 + x0 + ALLER * doux((u - .9) / 1.05) - 1.12 * f), .8 + .46 * f, .06 + .16 * f, .05 * f, X(-.22 - .30 * f), X(-.34 * f)];
  for (const [q, d] of [['G', 1], ['D', -1]]) { e.m[q] = [d * 1.98 + .10 * bal, 4.18 + .14 * rebond(t - .12), .82 + d * .34 * bal]; e.c[q] = [d, .1, -1.1]; } e.cy = X(-.44 + .10 * Math.sin(t * PI / 2)); e.cx = -.10 + .07 * rebond(t - .2); e.cz = X(.05 - .07 * cl(1.35, .8)); return e; }
const decale = (e, x) => { e.hx += x; e.p.G[0] += x; e.p.D[0] += x; return e; };
const assise = t => { const s = Math.sin(t * .9) * .012; return { hx: 0, hy: 1.46, hz: -.45, by: 0, bx: .02 + s, bz: .02, ty: 0, tx: .04 + s, tz: -.01, cy: 0, cx: .03, cz: .05, p: { G: [2.28, .8, 1.35, 0, .20, 0], D: [-2.28, .8, 1.35, 0, -.20, 0] }, m: { G: [1.96, 2.86, .92], D: [-1.96, 2.86, .92] }, c: { G: [1, .1, -.6], D: [-1, .1, -.6] }, g: { G: 0, D: 0 } }; };
const fond = (a, b, k) => { if (k <= 0) return a; if (k >= 1) return b; const m = (x, y) => typeof x === 'number' ? x + (y - x) * k : Array.isArray(x) ? x.map((v, i) => v + (y[i] - v) * k) : Object.fromEntries(Object.keys(x).map(n => [n, m(x[n], y[n])])); return m(a, b); };
const SECTIONS = [t => renes(t), t => lasso(t), t => cote(t, 1), t => decale(cote(t, -1), 4 * ALLER)];
export function danse(t) { t = mod(t, 32); const i = Math.floor(t / 8), u = t - 8 * i, L = .55; let e = SECTIONS[i](u); if (u < L) e = fond(SECTIONS[(i + 3) % 4](u + 8), e, .5 + .5 * doux(u / L)); else if (u > 8 - L) e = fond(e, SECTIONS[(i + 1) % 4](u - 8), .5 * doux((u - 8 + L) / L)); return e; }

const dir = (a, b) => b.clone().sub(a), qe = (x, y, z) => new Q().setFromEuler(E.set(x, y, z, 'YXZ')), UN = (a, b) => new Q().setFromUnitVectors(a, b);
export class Peluche {
  constructor(scene, lum, o = {}) { this.scene = scene; this.lum = lum; this.p = o.p.clone(); this.ry = o.ry || 0; this.k = 0; this.danse = false; this.t = 0; this.ta = 0; this.pret = false; this.triste = false; this.ecrase = 0; this.boite = new THREE.Mesh(new THREE.BoxGeometry(.17, .25, .17)); this.boite.visible = false; this.boite.position.copy(this.p).add(new V(0, .12, 0)); this.boite.userData.cible = { peluche: 1 }; scene.add(this.boite); }
  async charge(base = 'res/') {
    const r = await fetch(base + 'perso/peluche.bin'); if (!r.ok) throw new Error('peluche ' + r.status); const b = await r.arrayBuffer(), lg = new DataView(b).getUint32(0, true), x = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, lg))), n = x.nv; let d = 4 + lg;
    const G = this.geo = new THREE.BufferGeometry(), at = (nom, T, k, nor) => { const a = new T(b, d, n * k); d += a.byteLength; G.setAttribute(nom, new THREE.BufferAttribute(a, k, nor)); }; at('position', Float32Array, 3, false); at('normal', Int8Array, 4, true); at('aCol', Uint8Array, 4, true); at('aMat', Uint8Array, 4, true); at('skinIndex', Uint8Array, 4, false); at('skinWeight', Uint8Array, 4, true); G.setIndex(new THREE.BufferAttribute(new Uint16Array(b, d, x.ni), 1));
    this.os = x.os.map(([nom, p, X, Y, Z]) => { const bone = new THREE.Bone(); bone.name = nom; return { nom, bone, p, place: new V(X, Y, Z), c: new Q(), pos: new V(), etire: 1 }; }); this.N = Object.fromEntries(this.os.map(o => [o.nom, o])); for (const o of this.os) { const P = this.os[o.p]; o.par = P; o.off = P ? o.place.clone().sub(P.place) : o.place.clone(); o.bone.position.copy(o.off); P?.bone.add(o.bone); }
    const g = this.g = new THREE.Group(); g.position.copy(this.p); g.rotation.y = this.ry; g.scale.setScalar(ECH); this.scene.add(g); g.add(this.os[0].bone);
    const c = document.createElement('canvas'); c.width = 640; c.height = 480; this.toile = c; const tv = this.tv = new THREE.CanvasTexture(c); tv.flipY = false; tv.anisotropy = 4; tv.premultiplyAlpha = true; tv.colorSpace = THREE.NoColorSpace;
    const u = this.u = { uVis: { value: tv }, uAmb: { value: new THREE.Color(.3, .3, .3) }, uDirL: { value: new V(.25, .8, .5) }, uRim: { value: new THREE.Color(0, 0, 0) }, uPoil: { value: .024 * ECH }, ...commun }, o = { uniforms: u, vertexShader: VS, fragmentShader: FS, glslVersion: THREE.GLSL3 };
    const S = new THREE.Skeleton(this.os.map(o => o.bone), this.os.map(o => new THREE.Matrix4().makeTranslation(-o.place.x, -o.place.y, -o.place.z))), maille = (geo, mat) => { const m = new THREE.SkinnedMesh(geo, mat); m.frustumCulled = false; m.bind(S, new THREE.Matrix4()); g.add(m); return m; };
    this.corps = maille(G, new THREE.ShaderMaterial(o)); const I = new THREE.InstancedBufferGeometry(); I.index = G.index; I.setDrawRange(0, x.np); for (const k in G.attributes) I.setAttribute(k, G.attributes[k]); I.instanceCount = COQUES; this.coques = maille(I, new THREE.ShaderMaterial({ ...o, defines: { COQUE: 1 } })); this.coques.userData.sansOmbre = true;
    // les mèches : un ressort par os souple. Les pointes et l'épi flottent, la frange bouge à peine
    this.meches = this.os.filter(o => /^(m\d+|epi)_\d$/.test(o.nom)).map(o => ({ o, f: this.os.find(q => q.par === o) })).filter(m => m.f).map(({ o, f }) => { const l = f.off.length(), epi = o.nom.startsWith('epi'), front = o.place.z > .9 && !epi, arr = o.place.z < -1.6; return { o, l, d: f.off.clone().normalize(), w: epi ? 15 : front ? 25 : arr ? 15 : 18, z: epi ? .22 : front ? .42 : .30, max: epi ? .75 : front ? .14 : .42, p: null, v: new V(), r0: new V() }; });
    this.visage(); this.resout(assise(0), 0); this.pret = true; this.lumiere = this.lum.ajoute({ nom: 'boule_peluche', type: 'point', p: this.p.clone().add(new V(.16, .30, .14)), couleur: new THREE.Color('#ff5fa8'), force: 0, portee: 1.5, ombre: false, niveau: 0, prio: 2 }); return this;
  }
  // le visage est brodé : deux yeux à demi fermés qui regardent droit devant, pupilles au milieu, un sourire en coin
  visage(r = 0) {
    const c = this.toile.getContext('2d'), X = x => (x + 2.7) / 5.4 * 640, Y = y => (1 - (y - .0 + .2) / 4.05) * 480, k = 640 / 5.4; c.clearRect(0, 0, 640, 480); c.lineCap = c.lineJoin = 'round'; const noir = '#141118';
    for (const s of [-1, 1]) {
      const x = s * 1.25, P = (u, v) => [X(x + s * u), Y(1.72 + v)], cils = () => { c.moveTo(...P(-.88, -.17)); c.bezierCurveTo(...P(-.66, .12), ...P(-.42, .29), ...P(-.10, .33)); c.bezierCurveTo(...P(.25, .37), ...P(.55, .39), ...P(.88, .41)); }, oeil = () => { c.beginPath(); cils(); c.bezierCurveTo(...P(.90, .04), ...P(.62, -.52), ...P(.02, -.52)); c.bezierCurveTo(...P(-.40, -.52), ...P(-.70, -.34), ...P(-.88, -.17)); c.closePath(); };
      oeil(); c.fillStyle = r ? '#a51a1e' : '#cbc4c3'; c.fill(); c.save(); oeil(); c.clip(); c.fillStyle = 'rgba(60,50,62,.30)'; c.fillRect(0, Y(1.72 + .5), 640, k * .24); c.fillStyle = '#1b181e'; c.beginPath(); c.ellipse(X(x), Y(1.72 + (r ? .0 : .03)), k * (r ? .15 : .335), k * (r ? .17 : .42), 0, 0, 7); c.fill(); c.restore(); // la pupille est au milieu de l'œil, la paupière la coupe en haut
      c.strokeStyle = noir; c.lineWidth = k * .066; oeil(); c.stroke(); c.lineWidth = k * .125; c.beginPath(); cils(); c.stroke();
      c.strokeStyle = '#3a3442'; c.lineWidth = k * .046; c.beginPath(); c.moveTo(...P(-.70, r ? .52 : .60)); c.quadraticCurveTo(...P(-.34, r ? .70 : .86), ...P(.26, 1.02)); c.stroke(); }
    c.strokeStyle = noir; c.lineWidth = k * .052; c.beginPath(); if (r) { c.moveTo(X(-.42), Y(.56)); c.lineTo(X(.42), Y(.56)); } else { c.moveTo(X(-.54), Y(.64)); c.bezierCurveTo(X(-.30), Y(.44), X(.24), Y(.42), X(.56), Y(.70)); } c.stroke(); this.tv.needsUpdate = true;
  }
  // deux os vers une cible ; la peluche est molle, le membre s'étire un peu quand c'est trop loin
  membre(a, b, c, but, coude) { const O = this.N, A = O[a], B = O[b], C = O[c], P = A.par; A.pos.copy(A.off).applyQuaternion(P.c).add(P.pos); const l1 = B.off.length(), l2 = C.off.length(), D = dir(A.pos, but), L = Math.max(.3, D.length()), et = Math.max(1, L / ((l1 + l2) * .97)); D.normalize(); const p = (l1 * et) ** 2, q = (l2 * et) ** 2, x = lim((p - q + L * L) / (2 * L), -l1 * et, l1 * et), h = Math.sqrt(Math.max(0, p - x * x)), N = coude.clone().addScaledVector(D, -coude.dot(D)).normalize(), M = A.pos.clone().addScaledVector(D, x).addScaledVector(N, h), base = P.c; const d1 = dir(A.pos, M).normalize(), d2 = dir(M, but).normalize(); A.c.copy(UN(B.off.clone().normalize().applyQuaternion(base), d1)).multiply(base); B.c.copy(UN(C.off.clone().normalize().applyQuaternion(A.c), d2)).multiply(A.c); B.etire = C.etire = et; A.etire = 1; B.pos.copy(M); C.pos.copy(but); C.c.copy(B.c); }
  resout(e, dt) {
    const O = this.N; O.racine.pos.set(0, 0, 0); O.racine.c.identity(); const H = O.bassin; H.c.copy(qe(e.bx, e.by, e.bz)); H.pos.set(e.hx, e.hy + .2, e.hz); H.abs = true; O.torse.c.copy(qe(e.bx + e.tx, e.by + e.ty, e.bz + e.tz)); O.ventre.c.copy(H.c).slerp(O.torse.c, .5); for (const n of ['ventre', 'torse', 'tete']) O[n].pos.copy(O[n].off).applyQuaternion(O[n].par.c).add(O[n].par.pos); O.tete.c.copy(qe(e.cx + e.tx * .25, e.cy + e.by * .55 + e.ty * .5, e.cz + e.bz * .25));
    for (const s of 'GD') { this.membre('bras_' + s, 'avant_' + s, 'main_' + s, new V(...e.m[s]), new V(...e.c[s])); const f = e.p[s]; this.membre('cuisse_' + s, 'jambe_' + s, 'pied_' + s, new V(f[0], f[1], f[2]), new V((s === 'G' ? 1 : -1) * (.55 + 1.1 * e.g[s]), (this.genou || 0) + .5 * e.g[s], 1)); O['pied_' + s].c.copy(qe(f[3], f[4], f[5])); }
    this.souple(dt); const q = new Q(); for (const o of this.os) { if (!o.par) continue; q.copy(o.par.c).invert(); o.bone.quaternion.copy(q).multiply(o.c); if (o.abs) o.bone.position.copy(o.pos); else if (o.etire !== 1 || o.et0) { o.bone.position.copy(o.off).multiplyScalar(o.etire); o.et0 = o.etire !== 1; } }
  }
  souple(dt) { // masse au bout d'un ressort, recalculée 240 fois par seconde : même mouvement à 30 ou à 144 images
    const n = Math.max(1, Math.ceil(dt * 240)), h = dt / n, r = new V(), b = new V(), x = new V(); for (const m of this.meches) {
      const o = m.o, P = o.par; o.pos.copy(o.off).applyQuaternion(P.c).add(P.pos); r.copy(m.d).applyQuaternion(P.c); b.copy(o.pos).addScaledVector(r, m.l); if (!m.p || dt <= 0) { m.p = (m.p || new V()).copy(b); m.v.set(0, 0, 0); m.r0.copy(b); } else for (let i = 1; i <= n; i++) { x.copy(m.r0).lerp(b, i / n).sub(m.p); m.v.addScaledVector(x, m.w * m.w * h).multiplyScalar(Math.exp(-2 * m.z * m.w * h)); m.p.addScaledVector(m.v, h); } m.r0.copy(b);
      x.copy(m.p).sub(o.pos).normalize(); const a = Math.acos(lim(x.dot(r), -1, 1)), g = m.max * Math.tanh(a / m.max); if (a > 1e-4) { const q = UN(r, x); o.c.copy(new Q().slerp(q, g / a)).multiply(P.c); } else o.c.copy(P.c); }
  }
  clic() { if (!this.pret) return null; this.danse = !this.danse; this.ecrase = 1; if (this.danse) this.t = 0; return this.danse; }
  arrete() { this.danse = false; this.k = 0; if (this.pret) { for (const m of this.meches) m.p = null; this.resout(assise(0), 0); this.g.scale.setScalar(ECH); this.lumiere.niveau = 0; this.lumiere.force = 0; } }
  humeur(rouge) { this.triste = rouge; if (this.pret && this.rg !== rouge) { this.rg = rouge; this.visage(rouge ? 1 : 0); } }
  // « musique » : le temps de la chanson en battements, s'il y en a une qui joue ; on la suit sans à-coup
  maj(dt, oeil, musique = null) {
    if (!this.pret) return; const r = this.rythme || 1, k0 = this.k; this.ta += dt; this.k = lim(this.k + dt * (this.danse ? 1.9 : -1.7)); if (this.danse || this.k > 0) { this.t += dt * r / (this.temps || TEMPS); if (musique !== null && this.danse) { const d = musique - this.t; this.t += Math.abs(d) > 1.5 ? d : d * Math.min(1, dt * 3); } } this.ecrase = Math.max(0, this.ecrase - dt * 3.2);
    const bouge = this.k > 0 || k0 > 0 || this.ecrase > 0 || (this.calme || 0) < 2.5 || this.triste; this.calme = this.k > 0 || this.ecrase > 0 ? 0 : (this.calme || 0) + dt; if (bouge) {
      const k = doux(this.k), A = assise(this.ta); this.genou = .9 * (1 - k); let e = this.k > 0 ? fond(A, danse(this.t), k) : A; const saut = Math.sin(this.k * PI) ** 2; e.hy += saut * .9; for (const s of 'GD') e.p[s][1] += saut * .55;
      if (this.triste && oeil && !this.danse) { const a = Math.atan2(oeil.x - this.p.x, oeil.z - this.p.z) - this.ry; e.cy += lim(a, -1, 1) * (1 - k); e.cx -= .12 * (1 - k); } // dans la mauvaise pièce, elle te suit des yeux
      this.resout(e, dt); const q = Math.sin(this.ecrase * PI) * .15, b = k * .022 * rebond(this.t - .08); this.g.scale.set(ECH * (1 + q * .6 - b * .6), ECH * (1 - q + b), ECH * (1 + q * .6 - b * .6)); this.lum.bouge(new V(this.p.x, this.p.y + .12, this.p.z), .2); }
    const pres = oeil ? lim((1.12 - oeil.distanceTo(this.boite.position)) / .22) : 1; this.coques.visible = pres > 0; this.u.uPoil.value = .024 * ECH * pres; // de loin, les poils sont plus fins qu'un pixel : on ne les dessine pas
    const B = commun.uPAmb.value[0], u = this.u, j = 1 + .9 * this.k; u.uAmb.value.setRGB(B.x * 2.5 * j, B.y * 2.45 * j, B.z * 2.5 * j); u.uRim.value.setRGB(B.x * .8, B.y * .78, B.z * .84);
    const L = this.lumiere, C = this.triste ? ['#ff2a18', '#8a0c08'] : ['#ff5fa8', '#5fd0ff', '#ffd75f', '#8f7bff'], n = Math.floor(this.t / 2), v = doux((this.t / 2 - n - .8) / .2); L.couleur.set(C[mod(n, C.length)]).lerp(new THREE.Color(C[mod(n + 1, C.length)]), v); L.niveau = this.k; L.force = this.k > 0 ? .20 + .10 * (.5 + .5 * Math.cos(this.t * 2 * PI)) : 0;
  }
}
