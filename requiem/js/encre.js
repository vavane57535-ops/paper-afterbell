// Rendu « dessin en 3D » des personnages : aplats, ombre franche, contour à l'encre, liseré de lumière.
import * as THREE from 'three';
export const NL = 6; // lampes mobiles
export const commun = { uLP: { value: Array.from({ length: NL }, () => new THREE.Vector4()) }, uLC: { value: Array.from({ length: NL }, () => new THREE.Vector4()) }, uLD: { value: Array.from({ length: NL }, () => new THREE.Vector4(0, -1, 0, -2)) }, uNL: { value: 0 }, uOm: { value: null }, uOmM: { value: new THREE.Matrix4() }, uOmP: { value: new THREE.Vector4(0, 0, 0, 0) }, uBr: { value: new THREE.Vector4(0, 0, 0, 0) }, uBrH: { value: new THREE.Vector4(0, 1, 0, 0) }, uT: { value: 0 }, uHaut: { value: 900 }, uGam: { value: 1 }, uCle: { value: new THREE.Vector4(0, 0, 0, 0) } };
export const LAMPES = /*glsl*/`
uniform vec4 uLP[${NL}]; uniform vec4 uLC[${NL}]; uniform vec4 uLD[${NL}]; uniform int uNL; uniform highp sampler2DShadow uOm; uniform mat4 uOmM; uniform vec4 uOmP; uniform vec4 uBr; uniform vec4 uBrH;
float ombreL(vec3 w, vec3 n){ if (uOmP.x < .5) return 1.; vec4 p = uOmM * vec4(w + n * .02, 1.); vec3 q = p.xyz / p.w * .5 + .5; if (q.x < 0. || q.y < 0. || q.x > 1. || q.y > 1. || p.w < 0.) return 1.; float s = 0., e = uOmP.y; q.z -= uOmP.z; s += texture(uOm, q + vec3(-e, -e * .4, 0.)); s += texture(uOm, q + vec3(e * .4, -e, 0.)); s += texture(uOm, q + vec3(e, e * .4, 0.)); s += texture(uOm, q + vec3(-e * .4, e, 0.)); return s * .25; }
vec3 lampe(int i, vec3 w, vec3 n, out vec3 L){ vec4 P = uLP[i], C = uLC[i], D = uLD[i]; vec3 v = P.xyz - w; float d = length(v); L = v / max(d, 1e-3); float a = max(1. - pow(d / P.w, 4.), 0.); a = a * a / (max(d * d, .5) * .35 + 1.) * smoothstep(-.4, 1.1, d); if (D.w > -1.5) { a *= .34 + .66 * smoothstep(.4, 4.5, d); float c = dot(-L, D.xyz), q = clamp((c - D.w) / (1. - D.w), 0., 1.); a *= smoothstep(0., .22, q) * (.30 + .55 * smoothstep(.1, .75, q) + .5 * smoothstep(.72, .95, q) - .10 * smoothstep(.06, 0., abs(q - .62))); } if (i == 0) a *= ombreL(w, n); return C.rgb * a; }
vec3 brume(vec3 c, vec3 w, vec3 cam){ vec3 v = w - cam; float d = length(v); float h = uBr.w * mix(1., clamp(exp(-(w.y - uBrH.x) * uBrH.y), 0., 4.), uBrH.z); return mix(uBr.rgb, c, exp(-d * h)); }`;
const VS = /*glsl*/`
#include <common>
#include <skinning_pars_vertex>
in vec2 uv1; in vec4 _encre; in vec3 _silh; out vec3 vN, vW; out vec2 vUv, vUv1; out vec4 vE; uniform float uTrait, uHaut, uTr; uniform float uT;
void main(){ vUv = uv; vUv1 = uv1; vE = _encre; vec3 objectNormal = normal, sil = _silh; vec3 transformed = position;
 #include <skinbase_vertex>
 mat4 sm = mat4(0.); sm += skinWeight.x * boneMatX; sm += skinWeight.y * boneMatY; sm += skinWeight.z * boneMatZ; sm += skinWeight.w * boneMatW; sm = bindMatrixInverse * sm * bindMatrix;
 vec4 p = modelMatrix * (sm * vec4(transformed, 1.)); mat3 nm = mat3(modelMatrix) * mat3(sm); vN = normalize(nm * objectNormal);
 #ifdef CONTOUR
 vec3 s = normalize(nm * sil); float d = distance(cameraPosition, p.xyz), px = d * 2. / (projectionMatrix[1][1] * uHaut); float e = clamp(uTrait, px * 1.1, px * 7.) * _encre.a * 2.; p.xyz += s * e; vec3 vue = normalize(p.xyz - cameraPosition); p.xyz += vue * e * .35;
 #endif
 vW = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`;
const FS = /*glsl*/`
precision highp float; in vec3 vN, vW; in vec2 vUv, vUv1; in vec4 vE; out vec4 sortie; uniform sampler2D uCarte, uVis; uniform float uGam, uAVis, uT, uAlpha, uGlitch, uEncre, uFlash, uFroid; uniform vec4 uCle; uniform vec3 uCont; uniform vec3 uAmb, uDirL, uRim, uTeinte, uLueur, uMarque;
${LAMPES}
vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
float hash(vec3 p){ p = fract(p * .3183 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float nz(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void main(){
 if (uAlpha < .999) { float q = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); if (q > uAlpha) discard; }
 vec3 a = lin(texture(uCarte, vUv).rgb);
 #ifndef CONTOUR
 if (uAVis > .5 && vUv1.x > 0. && vUv1.x < 1. && vUv1.y > 0. && vUv1.y < 1.) { vec4 f = texture(uVis, vUv1); a = mix(a, lin(f.rgb), f.a); }
 #endif
 a *= uTeinte; if (uEncre > 0.) { float m = nz(vW * 9. + uT * .3) * .6 + nz(vW * 23.) * .4; a = mix(a, vec3(.004, .003, .006), smoothstep(m - .06, m + .02, uEncre * 1.1)); }
 vec3 N = normalize(vN), V = normalize(cameraPosition - vW); float k = clamp(length(uDirL) * 1.55, 0., 1.); vec3 L = uDirL / max(length(uDirL), 1e-4);
 float ao = vE.r, b = (ao - .80) * 1.15, s = smoothstep(-.015, .035, dot(N, L) * .9 + b); vec3 om = vec3(.70, .64, .92); vec3 lum = uAmb * mix(mix(vec3(1.), om, .55) * (1. - .55 * k) * mix(.72, 1., smoothstep(.35, .75, ao)), vec3(1.05 + .75 * k), s), plein = uAmb * (1.05 + .75 * k);
 float sp = 0.; vec3 H = normalize(L + V); sp += smoothstep(.955, .97, dot(N, H)) * s;
 for (int i = 0; i < ${NL}; i++) { if (i >= uNL) break; vec3 l; vec3 c = lampe(i, vW, N, l); float z = smoothstep(-.01, .05, dot(N, l) * .9 + b); lum += c * z; plein += c; sp += smoothstep(.96, .975, dot(N, normalize(l + V))) * z * min(1., dot(c, vec3(.33))); }
 { vec3 l = uCle.xyz - vW; float d = length(l); vec3 c = vec3(1., .95, .98) * uCle.w / (1. + d * d * .03); lum += c * (.25 + .75 * smoothstep(-.01, .05, dot(N, l / d) * .9 + b)); plein += c; }
 // épaule : l'exposition suit la pleine lumière, l'ombre garde donc son écart ; les blancs plafonnent plus bas pour rester dessinés
 float g = smoothstep(.45, .9, min(a.r, min(a.g, a.b))), k0 = .27 - .05 * g, k1 = .16 - .07 * g, mm = max(plein.r, max(plein.g, plein.b)); if (mm > k0) lum *= (k0 + k1 * (1. - exp((k0 - mm) / k1))) / mm;
 vec3 col = a * lum;
 #ifdef CONTOUR
 col = uCont.x < 0. ? a * lum * .10 + vec3(.0045, .003, .008) : uCont * (lum * .85 + .03); col = mix(col, uMarque, step(.001, dot(uMarque, vec3(1.))));
 #else
 col += sp * vE.g * lum * .55; float fr = 1. - max(dot(N, V), 0.); col += uRim * smoothstep(.60, .66, fr * (.55 + .6 * max(0., dot(N, normalize(vec3(-V.z, .9, V.x)) )))) * mix(.5, 1., ao) * (a * .6 + .4); col += a * vE.b * 3.; col += uLueur * (.25 + pow(fr, 2.)); col = mix(col, vec3(.74, .68, .8), uFlash);
 #endif
 col = mix(col, col * vec3(.72, .86, 1.15) + vec3(.02, .03, .05) * nz(vW * 14.), uFroid); col = brume(col, vW, cameraPosition); sortie = vec4(pow(max(col, 0.), vec3(uGam)), 1.); }`;
export function materiaux(carte, visage) {
  const u = { uCarte: { value: carte }, uVis: { value: visage }, uAVis: { value: visage ? 1 : 0 }, uAmb: { value: new THREE.Color(.5, .5, .5) }, uDirL: { value: new THREE.Vector3(.3, .45, .35) }, uRim: { value: new THREE.Color(0, 0, 0) }, uTeinte: { value: new THREE.Color(1, 1, 1) }, uLueur: { value: new THREE.Color(0, 0, 0) }, uMarque: { value: new THREE.Color(0, 0, 0) }, uCont: { value: new THREE.Vector3(-1, 0, 0) }, uAlpha: { value: 1 }, uGlitch: { value: 0 }, uEncre: { value: 0 }, uFlash: { value: 0 }, uFroid: { value: 0 }, uTrait: { value: .0052 }, uTr: { value: 1 }, ...commun };
  const o = { uniforms: u, vertexShader: VS, fragmentShader: FS, glslVersion: THREE.GLSL3 }; return { u, plein: new THREE.ShaderMaterial(o), contour: new THREE.ShaderMaterial({ ...o, defines: { CONTOUR: 1 }, side: THREE.BackSide }) };
}
