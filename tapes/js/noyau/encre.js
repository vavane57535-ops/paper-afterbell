// Rendu « dessin en 3D » des personnages : aplats, ombre franche, contour à l'encre, liseré de lumière.
import * as THREE from 'three';
import { LUMIERES, commun, NL } from './lumiere.js';
export { commun };
const VS = /*glsl*/`
#include <common>
#include <skinning_pars_vertex>
in vec2 uv1; in vec4 _encre; in vec3 _silh; out vec3 vN, vW, vL; out vec2 vUv, vUv1; out vec4 vE; uniform float uTrait, uHaut, uTr; uniform float uT;
uniform float uProf; void main(){ vUv = uv; vUv1 = uv1; vE = _encre; vL = position; vec3 objectNormal = normal, sil = _silh; vec3 transformed = position;
 #include <skinbase_vertex>
 mat4 sm = mat4(0.); sm += skinWeight.x * boneMatX; sm += skinWeight.y * boneMatY; sm += skinWeight.z * boneMatZ; sm += skinWeight.w * boneMatW; sm = bindMatrixInverse * sm * bindMatrix;
 vec4 p = modelMatrix * (sm * vec4(transformed, 1.)); mat3 nm = mat3(modelMatrix) * mat3(sm); vN = normalize(nm * objectNormal + vec3(0., 1e-9, 0.));
 #ifdef CONTOUR
 vec3 s = normalize(nm * sil + vec3(0., 1e-9, 0.)); float d = distance(cameraPosition, p.xyz), px = d * 2. / (projectionMatrix[1][1] * uHaut); float e = clamp(uTrait, px * 1.1, px * 7.) * _encre.a * 2.; p.xyz += s * e; vec3 vue = normalize(p.xyz - cameraPosition); p.xyz += vue * e * .35;
 #endif
 vW = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; if (uProf > 0.) gl_Position.z = mix(-gl_Position.w, gl_Position.z, uProf); }`;
const FS = /*glsl*/`
precision highp float; in vec3 vN, vW, vL; in vec2 vUv, vUv1; in vec4 vE; layout(location = 0) out vec4 sortie; layout(location = 1) out vec4 sortieN; uniform float uMouille; uniform sampler2D uCarte, uVis; uniform float uGam, uAVis, uT, uAlpha, uGlitch, uEncre, uFlash, uFroid, uSang, uYeux, uFeu, uFil; uniform vec4 uCle; uniform vec3 uCont; uniform vec3 uAmb, uDirL, uRim, uTeinte, uLueur, uMarque;
${LUMIERES}
vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
float hash(vec3 p){ p = fract(p * .3183 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float nz(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void main(){
 if (uAlpha < .999) { float q = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); if (q > uAlpha) discard; }
 vec3 a = lin(texture(uCarte, vUv).rgb); float oe = 0.;
 #ifndef CONTOUR
 if (uAVis > .5 && vUv1.x > 0. && vUv1.x < 1. && vUv1.y > 0. && vUv1.y < 1.) { vec4 f = texture(uVis, vUv1); a = mix(a, lin(f.rgb), f.a); oe = f.a * smoothstep(.5, .85, min(f.r, min(f.g, f.b))) * uYeux; }
 #endif
 a *= uTeinte; if (uEncre > 0.) { float m = nz(vW * 9. + uT * .3) * .6 + nz(vW * 23.) * .4; a = mix(a, vec3(.004, .003, .006), smoothstep(m - .06, m + .02, uEncre * 1.1)); }
 if (uSang > 0.) { vec3 q = vL * vec3(7., 2.6, 7.); float m = nz(q) * .62 + nz(vL * 19.) * .38, g2 = smoothstep(m - .035, m + .02, .20 + uSang * .34); a = mix(a, vec3(.062, .0022, .003) * (.5 + m), g2 * .95); }
 vec3 N = normalize(vN + vec3(0., 1e-9, 0.)), V = normalize(cameraPosition - vW); float k = clamp(length(uDirL) * 1.55, 0., 1.); vec3 L = uDirL / max(length(uDirL), 1e-4);
 float ao = vE.r, b = (ao - .80) * 1.15, s = smoothstep(-.45, .75, dot(N, L) * .9 + b); vec3 om = vec3(.74, .74, .82); vec3 lum = uAmb * mix(mix(vec3(1.), om, .55) * (1. - .55 * k) * mix(.72, 1., smoothstep(.35, .75, ao)), vec3(1.05 + .75 * k), s), plein = uAmb * (1.05 + .75 * k);
 float sp = 0.; vec3 H = normalize(L + V + vec3(0., 1e-9, 0.)); sp += pow(max(dot(N, H), 0.), 40.) * .35 * s;
 for (int i = 0; i < ${NL}; i++) { if (i >= uNL) break; vec3 l; vec3 c = lampe(i, vW, N, l); float z = smoothstep(-.12, .72, dot(N, l) * .95 + b); lum += c * z; plein += c; sp += pow(max(dot(N, normalize(l + V + vec3(0., 1e-9, 0.))), 0.), mix(36., 110., uSang)) * (.45 + uSang) * z * min(1., dot(c, vec3(.33))); }
 { vec3 l = uCle.xyz - vW; float d = length(l); vec3 c = vec3(1., .95, .98) * uCle.w / (1. + d * d * .03); lum += c * (.25 + .75 * smoothstep(-.01, .05, dot(N, l / d) * .9 + b)); plein += c; }
 // épaule : l'exposition suit la pleine lumière, l'ombre garde donc son écart ; les blancs plafonnent plus bas pour rester dessinés
 float g = smoothstep(.45, .9, min(a.r, min(a.g, a.b))), k0 = .27 - .05 * g, k1 = .16 - .07 * g, mm = max(plein.r, max(plein.g, plein.b)); if (mm > k0) lum *= (k0 + k1 * (1. - exp((k0 - mm) / k1))) / mm;
 vec3 col = a * lum;
 #ifdef CONTOUR
 col = uCont.x < 0. ? a * lum * .22 : uCont * (lum * .85 + .03); col = mix(col, uMarque, step(.001, dot(uMarque, vec3(1.))));
 #else
 col += sp * (vE.g + uMouille * .5) * lum * .55; float fr = 1. - clamp(dot(N, V), 0., 1.); col += uRim * .35 * smoothstep(.45, .95, fr * (.55 + .6 * max(0., dot(N, normalize(vec3(-V.z, .9, V.x)) )))) * mix(.5, 1., ao) * (a * .6 + .4); { float f2 = smoothstep(.58, .70, fr) * smoothstep(-.15, .35, dot(N, normalize(vec3(-V.z * .9, .75, V.x * .9)))); col += uFil * vec3(.62, .74, 1.) * f2 * mix(.35, 1., ao); } col += a * vE.b * 3. * uFeu + oe * vec3(1., .97, .92); col += uLueur * (.25 + pow(fr, 2.)); col = mix(col, vec3(.74, .68, .8), uFlash);
 #endif
 col = mix(col, col * vec3(.72, .86, 1.15) + vec3(.02, .03, .05) * nz(vW * 14.), uFroid); col = brume(col, vW, cameraPosition); sortie = vec4(sain(pow(max(col, 0.), vec3(uGam))), 1.); sortieN = vec4(normalize((viewMatrix * vec4(N, 0.)).xyz), -distance(vW, cameraPosition)); }`;
export function materiaux(carte, visage) {
  const u = { uCarte: { value: carte }, uVis: { value: visage }, uAVis: { value: visage ? 1 : 0 }, uAmb: { value: new THREE.Color(.5, .5, .5) }, uDirL: { value: new THREE.Vector3(.3, .45, .35) }, uRim: { value: new THREE.Color(0, 0, 0) }, uTeinte: { value: new THREE.Color(1, 1, 1) }, uLueur: { value: new THREE.Color(0, 0, 0) }, uMarque: { value: new THREE.Color(0, 0, 0) }, uCont: { value: new THREE.Vector3(-1, 0, 0) }, uAlpha: { value: 1 }, uGlitch: { value: 0 }, uEncre: { value: 0 }, uFlash: { value: 0 }, uFroid: { value: 0 }, uSang: { value: 0 }, uYeux: { value: 0 }, uFil: { value: 0 }, uFeu: { value: 1 }, uProf: { value: 0 }, uMouille: { value: 0 }, uTrait: { value: .0017 }, uTr: { value: 1 }, ...commun };
  const o = { uniforms: u, vertexShader: VS, fragmentShader: FS, glslVersion: THREE.GLSL3 }; return { u, plein: new THREE.ShaderMaterial(o), contour: new THREE.ShaderMaterial({ ...o, defines: { CONTOUR: 1 }, side: THREE.BackSide }) };
}
