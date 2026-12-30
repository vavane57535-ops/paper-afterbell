// Lumières du bal qui passent par les programmes graphiques : taches de la boule à facettes, noir et blanc, fenêtres rouges.
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { SAIN, LUMIERES, commun, NL } from '../../noyau/lumiere.js';
import { partage } from '../../noyau/papier.js';
import { PIECES } from '../ecole/plan.js';
const V = THREE.Vector3, G3 = THREE.GLSL3;

// ── la boule : centre, angle, force. Les taches sont calculées dans la matière même de ce qu'elles touchent (murs, sol, danseurs), sans une lampe de plus.
export const boule = { uBou: { value: new THREE.Vector4(0, 5, 0, 0) }, uBouA: { value: 0 }, uBouC: { value: new THREE.Vector4(0, 0, 0, 0) }, uBouH: { value: 7 } }; // uBou : centre et force ; uBouC : salle (x0, z0, x1, z1) hors de laquelle rien ne passe
const TACHES = /*glsl*/`
uniform vec4 uBou, uBouC; uniform float uBouA, uBouH;
float bhash(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec3 btache(vec3 d, float pas, float a, float g, vec3 c1, vec3 c2){ // d : direction depuis la boule ; une grille de petits miroirs, chacun renvoie une tache
  float la = asin(clamp(d.y, -1., 1.)), i = floor(la / pas), lc = (i + .5) * pas, co = max(cos(lc), .08), n = floor(6.2831853 * co / pas), lo = (abs(d.x) + abs(d.z) < 1e-5 ? 0. : atan(d.z, d.x)) + a + 6.2831853, j = floor(lo / 6.2831853 * n), h = bhash(vec2(i + g, mod(j, n) + 3.)); if (h < .42) return vec3(0.);
  vec2 e = vec2((lo - (j + .5) * 6.2831853 / n) * co, la - lc) / pas - (vec2(bhash(vec2(j, i + g)), h) - .5) * .30; float r = max(abs(e.x), abs(e.y)) * .55 + length(e) * .55; return mix(c1, c2, step(.70, h)) * smoothstep(.25, .165, r) * (.55 + .75 * h); }
vec3 facettes(vec3 w, vec3 n){
  if (uBou.w <= 0. || w.x < uBouC.x || w.x > uBouC.z || w.z < uBouC.y || w.z > uBouC.w || w.y > uBouH) return vec3(0.);
  vec3 v = w - uBou.xyz; float l = length(v); if (l < .5) return vec3(0.); v /= l; float k = clamp(-dot(n, v) * 1.3 + .1, 0., 1.) * uBou.w * 9. / (9. + l * l * .55) * (1. - .75 * smoothstep(.25, .8, v.y));
  return k <= 0. ? vec3(0.) : (btache(v, .112, uBouA, 0., vec3(1., .80, .52), vec3(1., .93, .84)) + .8 * btache(v, .139, uBouA * .83 + 1.7, 41., vec3(.70, .36, 1.), vec3(1., .46, .14))) * k; }
`;
const PORTE = 'void main(){';
// ajoute les taches à une matière du jeu (décor ou personnage) ; rend vrai si c'était une matière connue
function greffe(m) {
  if (!m?.isShaderMaterial || m.userData.boule !== undefined) return false; const f = m.fragmentShader, d = f.includes('vec3 lum = amb + dif;'), p = f.includes('vec3 col = a * lum;'); m.userData.boule = d || p; if (!d && !p) return false;
  const i = f.lastIndexOf(PORTE); m.fragmentShader = f.slice(0, i) + TACHES + f.slice(i).replace('vec3 lum = amb + dif;', 'vec3 lum = amb + dif; lum += facettes(vW, N);').replace('vec3 col = a * lum;', 'lum += facettes(vW, N) * .85; vec3 col = a * lum;'); Object.assign(m.uniforms, boule); m.needsUpdate = true; return true;
}
export function greffeBoule(racine) { let n = 0; racine.traverse(o => { if (!o.isMesh) return; for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (greffe(m)) n++; }); return n; }

// ── la boule elle-même : des carreaux de miroir
const VB = 'out vec3 vW, vO, vN; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vO = position; vN = mat3(modelMatrix) * normal; vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }';
const FB = `precision highp float; precision highp sampler2DArray; in vec3 vW, vO, vN; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform float uK, uT; ${LUMIERES}
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void main(){ vec3 o = normalize(vO + vec3(0., 1e-6, 0.)), V = normalize(cameraPosition - vW); float p = .135, la = asin(clamp(o.y, -1., 1.)), i = floor(la / p), lc = (i + .5) * p, co = max(cos(lc), .1), n = floor(6.2831853 * co / p), lo = (abs(o.x) + abs(o.z) < 1e-5 ? 0. : atan(o.z, o.x)) + 6.2831853, j = floor(lo / 6.2831853 * n); vec2 e = abs(vec2((lo - (j + .5) * 6.2831853 / n) * co, la - lc)) / p;
 float joint = smoothstep(.40, .47, max(e.x, e.y)), h = h2(vec2(i + 9., mod(j, n))); vec3 N = normalize(vN + (vec3(h, h2(vec2(j, i)), h2(vec2(i, j + 5.))) - .5) * .34 + vec3(0., 1e-6, 0.)), R = reflect(-V, N);
 vec3 A = uPAmb[pieceDe(vW)].rgb, c = A * (.45 + .5 * h) * vec3(.9, .95, 1.); for (int q = 0; q < ${NL}; q++) { if (q >= uNL) break; vec3 L; vec3 l = lampe(q, vW, N, L); c += l * (.10 + 5. * pow(max(dot(R, L), 0.), 26.)); }
 float t = floor(uT * 5. + h * 7.); float ec = step(.90, h2(vec2(i * 3. + t, j + t * .7))); c += uK * (ec * mix(vec3(3.4, 2.5, 1.5), vec3(1.7, .9, 3.2), step(.95, h)) + vec3(.20, .15, .22) * h); c = mix(c, c * .10, joint); s = vec4(sain(brume(c, vW, cameraPosition)), 1.); sn = vec4(normalize((viewMatrix * vec4(vN + vec3(0., 1e-6, 0.), 0.)).xyz), distance(vW, cameraPosition)); }`;
export function creeBoule(r) { const u = { ...partage, uK: { value: 0 } }, m = new THREE.ShaderMaterial({ glslVersion: G3, uniforms: u, vertexShader: VB, fragmentShader: FB }), o = new THREE.Mesh(new THREE.SphereGeometry(r, 40, 28), m); o.name = 'boule'; o.userData.u = u; return o; }
// faisceaux des deux projecteurs braqués sur elle : de l'air éclairé, à peine
const FF = `precision highp float; in vec3 vW, vO, vN; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform float uK; uniform vec3 uC; ${SAIN} void main(){ vec3 N = normalize(vN + vec3(0., 1e-6, 0.)), V = normalize(cameraPosition - vW); float f = pow(abs(dot(N, V)), 2.2); s = vec4(sain(uC * uK * f * (.25 + .75 * vO.y)), 1.); sn = vec4(0.); }`;
export function creeFaisceau(a, b, r0, r1, c) { const A = new V(...a), B = new V(...b), l = A.distanceTo(B), g = new THREE.CylinderGeometry(r0, r1, 1, 26, 1, true); g.translate(0, .5, 0); const m = new THREE.ShaderMaterial({ glslVersion: G3, uniforms: { uK: { value: 0 }, uC: { value: new THREE.Color(c) } }, vertexShader: VB, fragmentShader: FF, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }), o = new THREE.Mesh(g, m); o.position.copy(B); o.scale.set(1, l, 1); o.quaternion.setFromUnitVectors(new V(0, 1, 0), A.sub(B).normalize()); o.userData.sansOmbre = 1; o.renderOrder = 3; return o; }

// ── tout en noir et blanc sauf Alice : ses matières écrivent une normale de longueur 2 (alice.js), l'image finale garde leur couleur
export function prepareGris(rendu) {
  const u = rendu.u; if (u.nb) return u.nb; u.nb = { value: 0 }; const m = rendu.mF, a = 'if (sature != 1.) c = max(vec3(0.), mix(vec3(dot(c, vec3(.3, .55, .15))), c, sature));', b = 'c += chaud * vec3(.05, .02, -.02) * g;', f = m.fragmentShader; if (!f.includes(a) || !f.includes(b)) { console.warn('noir et blanc : la dernière passe de rendu.js a changé'); return u.nb; }
  m.fragmentShader = f.replace('uniform sampler2D tC, tN, tO;', 'uniform sampler2D tC, tN, tO; uniform float nb;').replace(a, '{ float mq = smoothstep(1.35, 1.75, length(texture(tN, u).xyz)), sa = mix(sature * (1. - nb), max(1., sature), mq); if (nb <= 0.) sa = sature; if (sa != 1.) c = max(vec3(0.), mix(vec3(dot(c, vec3(.3, .55, .15))), c, sa)); }').replace(b, 'c += chaud * (1. - nb) * vec3(.05, .02, -.02) * g;'); if (m.uniforms !== u) m.uniforms.nb = u.nb; m.needsUpdate = true; return u.nb;
}

// ── les fenêtres qui s'allument en rouge, une par une : la plus proche du point « depuis » d'abord
const VR = 'in float rang; out float vR; out vec2 vU; out vec3 vW, vN; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vR = rang; vU = uv; vW = w.xyz; vN = normal; gl_Position = projectionMatrix * viewMatrix * w; }';
const FR = `precision highp float; precision highp sampler2DArray; in float vR; in vec2 vU; in vec3 vW, vN; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform float uK, uT; ${LUMIERES}
void main(){ float k = smoothstep(vR, vR + .045, uK); if (k <= 0.) discard; vec2 e = min(vU, 1. - vU); float b = smoothstep(0., .25, min(e.x, e.y)), cl = .92 + .08 * sin(uT * 2.1 + vR * 40.); vec3 c = mix(vec3(.75, .015, .010), vec3(1.7, .07, .025), b * (.35 + .65 * vU.y)) * k * cl; s = vec4(sain(brume(c, vW, cameraPosition)), 1.); sn = vec4(normalize((viewMatrix * vec4(vN + vec3(0., 1e-6, 0.), 0.)).xyz), distance(vW, cameraPosition)); }`;
export function creeFenetres(fenetres, depuis) {
  const L = fenetres.filter(f => f.dehors !== 'patio' && f.b !== 'patio').map(f => { const X = f.axe === 'x', c = PIECES[f.piece].b, m = X ? (c[0] + c[2]) / 2 : (c[1] + c[3]) / 2, n = f.pos > m ? 1 : -1, d = f.pos - n * .06, p = X ? [d, f.y + f.h / 2, f.c] : [f.c, f.y + f.h / 2, d]; return { f, n, X, p, l: Math.hypot(p[0] - depuis[0], p[2] - depuis[1]) }; }).sort((a, b) => a.l - b.l), g = new Forme(), R = [];
  L.forEach((q, i) => { const a = q.f.l / 2 - .04; g.la(q.p, [0, q.X ? q.n * 90 : q.n > 0 ? 0 : 180, 0], h => h.image([0, 0, 0], a * 2, q.f.h - .08)); q.rang = L.length > 1 ? i / (L.length - 1) * .95 : 0; for (let k = 0; k < 4; k++) R.push(q.rang); }); if (!g.n) return null;
  const G = g.geom(); G.setAttribute('rang', new THREE.BufferAttribute(new Float32Array(R), 1)); const m = new THREE.ShaderMaterial({ glslVersion: G3, uniforms: { ...commun, uK: { value: 0 } }, vertexShader: VR, fragmentShader: FR }), o = new THREE.Mesh(G, m); o.name = 'fenetres_rouges'; o.userData.sansOmbre = 1; o.visible = false; o.userData.ordre = L.map(q => ({ id: q.f.id, p: q.p, k: q.rang })); return o;
}
