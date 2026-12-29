// Matière papier : grain de feuille, plis, encre du motif, puis des hachures qui remplacent les ombres douces.
import * as THREE from 'three';
import { LUMIERES, commun, NL } from './lumiere.js';
import { matieres, TAILLES } from './matieres.js';

export const MATS = ['uni', 'platre', 'carrelage', 'lino', 'parquet', 'bois', 'metal_peint', 'metal', 'beton', 'brique', 'tissu', 'moquette', 'cuir', 'papier', 'dalle', 'plastique', 'pierre', 'roche', 'neige', 'glace', 'ecorce', 'herbe', 'terre', 'asphalte', 'encre', 'faience', 'paille', 'tuile', 'chair', 'gravier', 'velours', 'feuille'];
export const partage = { uMat: { value: null }, uSat: { value: .34 }, uHach: { value: 1 }, uMouil: { value: 0 }, uVent: { value: .25 }, uExpoM: { value: 1 }, uNu: { value: 0 }, ...commun };

const VS = /*glsl*/`
in vec4 couleur, mat4x; out vec3 vW, vN, vC; out vec2 vUv; out vec3 vM; uniform float uT, uVent, uDevant;
void main(){ vec3 p = position; vec4 w = modelMatrix * vec4(p, 1.); float s = mat4x.z / 255.; if (s > 0.) { float a = uT * 1.7 + w.x * .8 + w.z * .6; w.xyz += vec3(sin(a) + .5 * sin(a * 2.7), 0., .6 * cos(a * .8)) * s * uVent * .35; }
 vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); vUv = uv; vC = couleur.rgb; vM = mat4x.xyw; gl_Position = projectionMatrix * viewMatrix * w; if (uDevant > .5) gl_Position.z = gl_Position.z * .06 - gl_Position.w * .94; }`; // uDevant : ce que l'on tient passe devant les meubles sans s'y enfoncer
const FS = /*glsl*/`
precision highp float; precision highp sampler2DArray; in vec3 vW, vN, vC, vM; in vec2 vUv; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn;
uniform sampler2DArray uMat; uniform float uSat, uHach, uMouil, uExpoM, uEmis, uGarde, uAlpha, uNu; uniform vec3 uTeinte, uMarque;
#ifdef IMAGE
uniform sampler2D uImage;
#endif
const float TA[34] = float[34](${TAILLES.map(x => x.toFixed(2)).join(',')});
${LUMIERES}
vec3 lin(vec3 c){ return c * c * (c * .305 + .695); }
float lu(vec3 c){ return dot(c, vec3(.3, .55, .15)); }
void main(){
 vec3 N = normalize(vN); if (!gl_FrontFacing) N = -N; int k = int(vM.x + .5); if (k > 33) k = 0; vec3 V = normalize(cameraPosition - vW);
 vec3 a = lin(vC); float g = lu(a); a = mix(vec3(g) * vec3(.985, 1., 1.03), a, max(uSat, uGarde));
 #ifdef IMAGE
 vec4 im = texture(uImage, vUv); if (im.a < .4) discard; a = lin(im.rgb);
 #endif
 a *= uTeinte; vec3 m = texture(uMat, vec3(vUv / TA[k], float(k))).rgb, f = texture(uMat, vec3(vUv / .7, 33.)).rgb;
 a *= mix(1., m.r / .78, .85) * (.72 + .56 * f.r) * (1. - .10 * f.b); float encre = m.b * .72; a *= 1. - .16 * f.g;
 float dehors = pieceDe(vW + N * .06) == 10 ? 1. : 0., eau = uMouil * dehors * smoothstep(.2, .8, N.y); a *= 1. - .35 * eau; float gl = max(m.g * .45, eau * .85);
 vec4 A = uPAmb[pieceDe(vW + N * .07)]; vec3 amb = A.rgb * (.74 + .26 * N.y) * (1. + .22 * max(0., dot(N, V)));
 vec3 dif = vec3(0.); float spe = 0.;
 for (int i = 0; i < ${NL}; i++) { if (i >= uNL) break; vec3 L; vec3 c = lampe(i, vW, N, L); float nl = clamp(dot(N, L) * .88 + .12, 0., 1.); dif += c * nl; spe += lu(c) * pow(max(dot(N, normalize(L + V)), 0.), 24. + 60. * gl) * gl * gl; }
 vec3 lum = amb + dif; float t = lu(lum) * uExpoM;
 vec3 h = texture(uMat, vec3(vUv / .55, 32.)).rgb; float o = h.r * (1. - smoothstep(.16, .62, t)) * .55 + h.g * (1. - smoothstep(.05, .26, t)) * .7 + h.b * (1. - smoothstep(.015, .10, t)) * .55; o = clamp(o, 0., 1.) * uHach; encre = max(encre, 0.);
 vec3 c = a * lum; c *= (1. - .62 * o) * (1. - .74 * encre); c += spe * .5 * (.4 + a);
 float em = vM.y / 255.; c = mix(c, a * uEmis, step(.001, uEmis) * em); c += uMarque * (.35 + .65 * pow(1. - max(dot(N, V), 0.), 2.)) * (.5 + .5 * f.r);
 c = brume(c, vW, cameraPosition); if (uNu > .5) c = a;
 #ifdef FONDU
 if (uAlpha < .999) { float q = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); if (q > uAlpha) discard; }
 #endif
 s = vec4(c, 1.); sn = vec4(normalize((viewMatrix * vec4(N, 0.)).xyz), distance(vW, cameraPosition)); }`;
const FV = /*glsl*/`
precision highp float; in vec3 vW, vN, vC, vM; in vec2 vUv; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform float uBuee, uT, uGoutte; uniform sampler2D uTrace; ${LUMIERES}
float h(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void main(){ vec3 N = normalize(vN); vec3 V = normalize(cameraPosition - vW); if (dot(N, V) < 0.) N = -N; float fr = pow(1. - max(dot(N, V), 0.), 4.); vec3 l = uPAmb[pieceDe(vW + N * .12)].rgb * .8; for (int i = 0; i < ${NL}; i++) { if (i >= uNL) break; vec3 L; vec3 c = lampe(i, vW + N * .05, N, L); l += c * (.10 + pow(max(dot(N, normalize(L + V)), 0.), 180.) * 1.5); }
 vec4 tr = texture(uTrace, vUv); float b = uBuee * (1. - tr.r) * (.55 + .45 * h(floor(vUv * 300.))) + tr.g * .5; float a = .05 + fr * .35 + b * .62; vec3 c = l * (.35 + b * .9);
 if (uGoutte > 0.) { // gouttes posées au hasard, et quelques-unes qui coulent en laissant une trace
  vec2 m = vec2(vW.x + vW.z, vW.y), g = m / .021, q = floor(g); float d = h(q), e = h(q + 7.3), ra = mix(.10, .27, e * e) * step(d, .42 * uGoutte); vec2 r = fract(g) - .5 - (vec2(h(q + 3.1), h(q + 5.7)) - .5) * .44; r.y *= .82; float z = ra > 0. ? smoothstep(ra, ra * .72, length(r)) : 0., br = ra > 0. ? smoothstep(ra * .42, 0., length(r - ra * vec2(-.32, .34))) : 0.;
  float k = floor(m.x / .058), a1 = h(vec2(k, 3.)), a2 = h(vec2(k, 9.)), y = fract(m.y * .52 + uT * (.035 + .10 * a1) + a2 * 7.), dx = fract(m.x / .058) - .5 - (a2 - .5) * .5 - .07 * sin(m.y * 21. + a1 * 9.); if (a1 < .55 * uGoutte) { float t = smoothstep(.055, .0, abs(dx)) * smoothstep(.0, .012, y) * smoothstep(.30, .02, y), n = smoothstep(.11, .06, length(vec2(dx, (y - .012) * 30.))); z = max(z, max(t * .38, n)); br = max(br, n * .5); }
  a += z * .13; c = mix(c, l * .30, z * .55) + min(l, vec3(1.)) * br * .55; }
 s = vec4(brume(c, vW, cameraPosition), clamp(a, 0., .95)); sn = vec4(0.); }`;

const propres = () => ({ uTeinte: { value: new THREE.Color(1, 1, 1) }, uMarque: { value: new THREE.Color(0, 0, 0) }, uEmis: { value: 0 }, uGarde: { value: 0 }, uAlpha: { value: 1 }, uDevant: { value: 0 } });
export function prepare(R) { partage.uMat.value = matieres(R); }
export function papier(o = {}) {
  const u = { ...partage, ...propres() }, d = {}; if (o.image) { d.IMAGE = 1; u.uImage = { value: o.image }; } if (o.fondu) d.FONDU = 1; if (o.teinte) u.uTeinte.value.set(o.teinte); if (o.emis) u.uEmis.value = o.emis; if (o.garde) u.uGarde.value = o.garde;
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, defines: d, vertexShader: VS, fragmentShader: FS, side: o.simple ? THREE.FrontSide : THREE.DoubleSide }); m.u = u; return m;
}
let vide; const noir = () => vide ||= Object.assign(new THREE.DataTexture(new Uint8Array(4), 1, 1), { needsUpdate: true });
export function verre(o = {}) {
  const u = { ...partage, uBuee: { value: o.buee || 0 }, uGoutte: { value: 0 }, uTrace: { value: o.trace || noir() } }, m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, vertexShader: VS, fragmentShader: FV, transparent: true, depthWrite: false, side: THREE.DoubleSide }); m.u = u; return m;
}
// une feuille dessinée (note, photo, affiche…) : image faite dans une toile
export function feuille(l, h, dessin, px = 512) {
  const c = document.createElement('canvas'); c.width = px; c.height = Math.round(px * h / l); const x = c.getContext('2d'); dessin(x, c.width, c.height); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; t.colorSpace = THREE.NoColorSpace; return t;
}
