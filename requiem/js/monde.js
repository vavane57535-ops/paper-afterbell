// Un lieu : géométrie par zone, cartes et volume de lumière mélangés par couches, objets répétés, visibilité, collisions.
import * as THREE from 'three';
import { matieres, TAILLES } from './matieres.js';
import { LAMPES, commun } from './encre.js';
export const NC = 6; // ombres portées des personnages
export const cadre = { uExp: { value: 1 }, uCap: { value: Array.from({ length: NC }, () => new THREE.Vector4(0, -99, 0, 0)) }, uCapD: { value: Array.from({ length: NC }, () => new THREE.Vector4(0, 1, 0, 0)) }, uCube: { value: null }, uCubeA: { value: new THREE.Vector3() }, uCubeB: { value: new THREE.Vector3() }, uCubeP: { value: new THREE.Vector4() }, uHach: { value: 0 }, uSuie: { value: .75 }, uMouille: { value: 0 }, uTeinteM: { value: new THREE.Color(1, 1, 1) }, uVent: { value: new THREE.Vector3(1, 0, .4) } };
const VS = /*glsl*/`
precision highp float; precision highp sampler3D;
in vec4 couleur; in vec4 mat4x; uniform float uT, uNeon; uniform vec3 uVent; uniform vec2 uUVd;
#ifndef OBJET
in vec2 carte; in vec4 bords; out vec2 vL; out vec4 vBord; uniform sampler2D uCarteL; out vec3 vSom;
#endif
#ifdef USE_INSTANCING
in vec3 teinte;
#endif
#ifdef SEUL
uniform vec3 uTeinteS;
#endif
flat out float vMat, vGenre, vId; out float vLueur, vAo; out vec3 vN, vW, vC; out vec2 vUv;
void main(){ vMat = mat4x.x; vGenre = mat4x.w; vLueur = mat4x.y / 255.; if (vLueur > .995) vLueur *= uNeon; vUv = uv + uUVd; vC = pow(couleur.rgb, vec3(2.2)); vAo = 1.; vId = 0.; vec4 p = vec4(position, 1.); vec3 n = normal;
 #ifdef OBJET
 vAo = couleur.a;
 #endif
 #ifdef USE_INSTANCING
 vC *= pow(teinte, vec3(2.2)); p = instanceMatrix * p; n = mat3(instanceMatrix) * n; vId = fract(float(gl_InstanceID) * .6180339 + .37);
 #endif
 #ifdef SEUL
 vC *= uTeinteS; vId = fract(modelMatrix[3].x * 1.37 + modelMatrix[3].z * 2.11);
 #endif
 #ifndef OBJET
 vL = carte; vBord = bords; vSom = mat4x.w == 2. ? textureLod(uCarteL, carte, 0.).rgb : vec3(0.); // grand maillage : une valeur de lumière par sommet
 #endif
 p = modelMatrix * p; vN = normalize(mat3(modelMatrix) * n); if (mat4x.z > 0.) { float s = mat4x.z / 255.; p.xyz += uVent * s * (.10 * sin(uT * 1.7 + p.x * .7 + p.z * .9) + .04 * sin(uT * 4.3 + p.x * 2.1 + p.y * 3.)); }
 vW = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`;
const FS = /*glsl*/`
precision highp float; precision highp sampler2DArray; precision highp sampler3D; precision highp sampler2DShadow;
flat in float vMat, vGenre, vId; in float vLueur, vAo; in vec3 vN, vW, vC; in vec2 vUv; out vec4 sortie;
#ifndef OBJET
in vec2 vL; in vec4 vBord; in vec3 vSom; uniform sampler2D uCarteL;
#endif
uniform sampler2DArray uMat; uniform sampler2D uAff; uniform sampler3D uVA, uVB; uniform samplerCube uCube; uniform float uTaille[32]; uniform vec3 uVo, uVd, uVn, uCubeA, uCubeB, uTeinteM, uMarque; uniform vec4 uCubeP; uniform float uT, uHach, uSuie, uMouille, uEmis, uAlpha; uniform vec4 uCap[${NC}], uCapD[${NC}];
${LAMPES}
vec3 volume(vec3 p, vec3 n){ vec3 q = ((p + n * .16 - uVo) / uVd + .5) / uVn; q = q.xzy; vec3 a = texture(uVA, q).rgb; vec3 b = texture(uVB, q).xyz; return a * max(1. + 1.7 * dot(b, n), .12); }
float ha2(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float grain2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(ha2(i), ha2(i + vec2(1., 0.)), f.x), mix(ha2(i + vec2(0., 1.)), ha2(i + 1.), f.x), f.y); }
float capsules(vec3 p, vec3 n){ float s = 1.; for (int i = 0; i < ${NC}; i++) { vec4 C = uCap[i]; if (C.w <= 0.) continue; vec3 v = p - C.xyz; if (dot(v.xz, v.xz) > 16. * C.w * C.w) continue; vec4 D = uCapD[i]; vec3 a = vec3(0., C.w * .92, 0.), r = D.xyz; // distance entre le rayon vers la lumière et l'axe du corps
  float aa = dot(a, a), ar = dot(a, r), av = dot(a, v), rv = dot(r, v), den = aa - ar * ar; float h = clamp((av - rv * ar) / max(den, 1e-4), .10, 1.); float t = max(h * ar - rv, 0.); vec3 d = v + r * t - a * h; float l = length(d), R = C.w * .15 + t * .10; s *= 1. - D.w * smoothstep(R * 1.35 + .02, R * .55, l) * smoothstep(C.w * 2.4, C.w * .4, t); float c = length(v.xz) / (C.w * .26); s *= 1. - .55 * exp(-min(c * c, 30.)) * smoothstep(.35, 0., abs(v.y)) * step(.4, n.y); } return s; }
void main(){
 #ifdef FONDU
 { float q = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); if (q > uAlpha) discard; }
 #endif
 int m = int(vMat + .5); vec3 N = normalize(vN); if (!gl_FrontFacing) N = -N; vec3 V = cameraPosition - vW; float dist = length(V); V /= dist; vec4 t; vec3 a;
 if (m >= 250) { t = texture(uAff, vUv); if (t.a < .5) discard; a = pow(t.rgb, vec3(2.2)) * vC; t = vec4(.78, .12, 0., 1.); } else { t = texture(uMat, vec3(vUv / uTaille[m], float(m))); a = vC * (t.r / .76) * uTeinteM; }
 vec3 na = abs(N); vec2 h = na.y > .6 ? vW.xz : (na.x > na.z ? vW.zy : vW.xy);
 { float cr = grain2(h * .55) * .55 + grain2(h * 2.3 + 7.) * .3 + grain2(h * 9. + 3.) * .15; float sa = smoothstep(.42, .78, cr) * uSuie; a *= mix(vec3(1.), vec3(.42, .37, .31), sa); t.g *= 1. - sa * .6; // salissures
   if (dist < 9.) { float hh = t.r * .7 - t.b * .5 + cr * .12; vec3 dx = dFdx(vW), dy = dFdy(vW), r1 = cross(dy, N), r2 = cross(N, dx); float de = dot(dx, r1); vec3 gr = sign(de) * (dFdx(hh) * r1 + dFdy(hh) * r2); vec3 N2 = abs(de) * N - gr * .016 * (1. - dist / 9.); float n2 = dot(N2, N2); if (n2 > 1e-24 && n2 < 1e24) N = N2 * inversesqrt(n2); } } // relief sous la lampe
 float mo = uMouille * smoothstep(.5, .9, N.y); t.g = mix(t.g, 1., mo * .8); a *= 1. - mo * .35;
 vec3 lum;
 #ifndef OBJET
 lum = vGenre == 1. ? volume(vW, N) : vGenre == 2. ? vSom : texture(uCarteL, vL).rgb;
 #else
 lum = volume(vW, N) * vAo;
 #endif
 lum *= capsules(vW + N * .01, N); float ton = dot(lum, vec3(.3, .5, .2)) ; vec3 dyn = vec3(0.); vec3 sp = vec3(0.); float b = t.g;
 for (int i = 0; i < 6; i++) { if (i >= uNL) break; vec3 L; vec3 c = lampe(i, vW, N, L); float nl = max(dot(N, L), 0.); dyn += c * nl; sp += c * pow(max(dot(N, normalize(L + V)), 0.), mix(12., 220., b)) * mix(.05, 1.4, b * b) * step(1e-4, nl); }
 lum += dyn; float tt = dot(lum, vec3(.3, .5, .2)) * uExp1();
 float ink = t.b * .62;
 #ifndef OBJET
 if (vGenre == 0.) { float d = min(min(vBord.x, vBord.y), min(vBord.z, vBord.w)); ink = max(ink, (1. - smoothstep(0., .16, d)) * .34); } // crasse dans les angles
 #endif
 vec3 col = a * lum; col = mix(col, col * .16, ink);
 // reflets de la pièce
 vec3 R = reflect(-V, N); vec3 A = (uCubeA - vW) / R, B = (uCubeB - vW) / R; vec3 F3 = max(A, B); float f = min(min(F3.x, F3.y), F3.z); vec3 dd = vW + R * f - uCubeP.xyz; vec3 dans = step(uCubeA - .3, vW) * step(vW, uCubeB + .3); float fr = pow(1. - max(dot(N, V), 0.), 4.); vec3 re = textureLod(uCube, dd, mix(4.2, .0, b)).rgb * uCubeP.w * dans.x * dans.y * dans.z; if (any(isnan(re)) || any(isinf(re))) re = vec3(0.); float kr = b * b * mix(.10, .85, fr) * (1. - ink * .6); col = mix(col, re, clamp(kr, 0., 1.)); col += sp * (1. - ink);
 col += a * vLueur * uEmis * (1. - ink); col += uMarque * (.35 + .65 * pow(1. - max(dot(N, V), 0.), 1.5));
 if (any(isnan(col)) || any(isinf(col))) col = vec3(0.); sortie = vec4(brume(col, vW, cameraPosition), 1.); }`.replace('uExp1()', 'uExpM').replace('uniform float uT,', 'uniform float uExpM, uT,');
const VSO = 'void main(){ vec4 p = vec4(position, 1.);\n#ifdef USE_INSTANCING\np = instanceMatrix * p;\n#endif\ngl_Position = projectionMatrix * viewMatrix * modelMatrix * p; }';
export const matOmbre = () => new THREE.ShaderMaterial({ vertexShader: VSO, fragmentShader: 'void main(){ gl_FragColor = vec4(1.); }', side: THREE.DoubleSide, colorWrite: false });
const plein = (fs, u) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, vertexShader: 'out vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'precision highp float; precision highp sampler3D; in vec2 v; out vec4 s;' + fs, depthTest: false, depthWrite: false });
export class Passe { constructor(m) { this.s = new THREE.Scene(); this.c = new THREE.Camera(); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); this.q.frustumCulled = false; this.s.add(this.q); } fait(R, m, cible = null, couche = 0) { this.q.material = m; R.setRenderTarget(cible, couche); R.render(this.s, this.c); } }
const triangle = new THREE.Vector3();
export class Monde {
  static async charge(R, nom, base = 'res/lieux/', o = {}) {
    const J = await (await fetch(`${base}${nom}.json`)).json(), [bin, ...im] = await Promise.all([fetch(`${base}${nom}.bin`).then(r => r.arrayBuffer()), ...J.couches.map((_, i) => new THREE.TextureLoader().loadAsync(`${base}${nom}_${i}.webp`))]); let aff = null; if (o.affiches !== false) aff = await new THREE.TextureLoader().loadAsync(`${base}../affiches.webp`).catch(() => null); return new Monde(R, J, bin, im, aff);
  }
  constructor(R, J, bin, im, aff) {
    this.R = R; this.J = J; this.nom = J.nom; this.bin = bin; this.racine = new THREE.Group(); this.zones = J.zones; this.reperes = J.reperes; this.poids = J.couches.map((_, i) => i ? 0 : 1); this.dernier = null; this.passe = new Passe(); const nc = J.couches.length, V = J.volume, d = V.d;
    for (const t of im) { t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; t.flipY = false; }
    this.im = im; const hf = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }; this.rtC = new THREE.WebGLRenderTarget(J.carte[0], J.carte[1], hf); const t3 = (a, i) => { const t = new THREE.Data3DTexture(new Uint8Array(bin, a[0], a[1]), d[0], d[2], d[1]); t.minFilter = t.magFilter = THREE.NearestFilter; t.unpackAlignment = 1; t.needsUpdate = true; return t; };
    this.vol = V.t.map(([a, b]) => [t3(a), t3(b)]); const r3 = () => { const r = new THREE.WebGL3DRenderTarget(d[0], d[2], d[1], hf); r.texture.type = THREE.HalfFloatType; r.texture.minFilter = r.texture.magFilter = THREE.LinearFilter; r.texture.wrapS = r.texture.wrapT = r.texture.wrapR = THREE.ClampToEdgeWrapping; return r; }; this.rtA = r3(); this.rtB = r3();
    const w = { value: Array.from({ length: 4 }, () => 0) }; this.w = w; const S4 = 'uniform float w[4];', uC = { w }, uV = { w, k: { value: 0 }, n: { value: d[1] }, mx: { value: [0, 0, 0, 0].map((_, i) => V.max[i] || 0) } }; for (let i = 0; i < 4; i++) { uC['t' + i] = { value: im[i] || im[0] }; uV['a' + i] = { value: (this.vol[i] || this.vol[0])[0] }; uV['b' + i] = { value: (this.vol[i] || this.vol[0])[1] }; }
    uC.mx = { value: [0, 0, 0, 0].map((_, i) => J.max[i] || 0) }; const T = [0, 1, 2, 3];
    this.mC = plein(`uniform sampler2D t0,t1,t2,t3; ${S4} uniform float mx[4]; void main(){ vec3 c = vec3(0.), q; ${T.map(i => `if (w[${i}] > 0.) { q = texture(t${i}, v).rgb; c += q * q * q * mx[${i}] * w[${i}]; }`).join(' ')} s = vec4(c, 1.); }`, uC);
    this.mA = plein(`uniform sampler3D a0,a1,a2,a3; ${S4} uniform float mx[4], k, n; void main(){ vec3 c = vec3(0.), q, p = vec3(v, (k + .5) / n); ${T.map(i => `if (w[${i}] > 0.) { q = texture(a${i}, p).rgb; c += q * q * q * mx[${i}] * w[${i}]; }`).join(' ')} s = vec4(c, 1.); }`, uV);
    this.mB = plein(`uniform sampler3D a0,a1,a2,a3,b0,b1,b2,b3; ${S4} uniform float mx[4], k, n; void main(){ vec3 c = vec3(0.), q, p = vec3(v, (k + .5) / n); float z = 1e-5, l; ${T.map(i => `if (w[${i}] > 0.) { q = texture(a${i}, p).rgb; l = dot(q * q * q, vec3(.3333)) * mx[${i}] * w[${i}]; z += l; c += (texture(b${i}, p).xyz * 255. - 128.) / 127. * l; }`).join(' ')} s = vec4(c / z, 1.); }`, uV); this.uV = uV;
    this.cube = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cubeB = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.camC = new THREE.CubeCamera(.05, 80, this.cube); this.cubeZ = -1; this.cubeAge = 0; const noir = new THREE.CubeTexture(Array(6).fill(document.createElement('canvas'))); this.noir = noir;
    const blanc = new THREE.DataTexture(new Uint8Array([200, 200, 200, 255]), 1, 1); blanc.needsUpdate = true; if (aff) { aff.colorSpace = THREE.NoColorSpace; aff.anisotropy = 8; aff.flipY = false; }
    this.u = { uCarteL: { value: this.rtC.texture }, uVA: { value: this.rtA.texture }, uVB: { value: this.rtB.texture }, uVo: { value: new THREE.Vector3(...V.o) }, uVd: { value: new THREE.Vector3(...V.pas) }, uVn: { value: new THREE.Vector3(...d) }, uMat: { value: matieres(R) }, uAff: { value: aff || blanc }, uTaille: { value: TAILLES }, uEmis: { value: 2.2 }, uNeon: { value: 1 }, uExpM: cadre.uExp, uAlpha: { value: 1 }, uMarque: { value: new THREE.Color(0, 0, 0) }, uUVd: { value: new THREE.Vector2() }, uTeinteS: { value: new THREE.Color(1, 1, 1) }, ...cadre, ...commun };
    const M = (def, u = this.u, plus = {}) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, vertexShader: VS, fragmentShader: FS, defines: def, ...plus }); this.M = M; this.mFixe = M({}); this.mObj = M({ OBJET: 1 }, this.u, { side: THREE.DoubleSide }); this.mVerre = this.verre(); this.fixes = []; this.groupes = []; this.objets = {};
    for (const g of J.geo) { const m = new THREE.Mesh(this.geom(g), this.mFixe); m.matrixAutoUpdate = false; m.userData.z = g.zone; this.racine.add(m); this.fixes.push(m); } for (const g of J.verre) { const m = new THREE.Mesh(this.geom(g), this.mVerre); m.matrixAutoUpdate = false; m.userData.z = g.zone; m.renderOrder = 5; this.racine.add(m); this.fixes.push(m); }
    const I = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), e = new THREE.Vector3(); for (const n in J.objets) { const o = J.objets[n], g = this.geom(o), gv = o.verre && this.geom(o.verre); this.objets[n] = { g, gv, o }; const par = new Map(); (J.poses[n] || []).forEach(a => { if (!par.has(a[8])) par.set(a[8], []); par.get(a[8]).push(a); });
      for (const [z, L] of par) for (const [G, mt] of gv ? [[g, this.mObj], [gv, this.mVerre]] : [[g, this.mObj]]) { const gi = new THREE.BufferGeometry(); for (const k in G.attributes) gi.setAttribute(k, G.attributes[k]); gi.setIndex(G.index); const t = new Uint8Array(L.length * 4), m = new THREE.InstancedMesh(gi, mt, L.length), b = new THREE.Box3(), bb = new THREE.Box3(new THREE.Vector3(...o.b[0]), new THREE.Vector3(...o.b[1])); L.forEach((a, i) => { p.set(a[0], a[1], a[2]); q.set(a[3], a[4], a[5], a[6]); e.setScalar(a[7]); I.compose(p, q, e); m.setMatrixAt(i, I); t[i * 4] = a[9] >> 16; t[i * 4 + 1] = a[9] >> 8 & 255; t[i * 4 + 2] = a[9] & 255; b.union(bb.clone().applyMatrix4(I)); }); gi.setAttribute('teinte', new THREE.InstancedBufferAttribute(t, 4, true)); m.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); m.boundingBox = b; m.userData = { z, portee: o.portee, nom: n }; m.matrixAutoUpdate = false; if (mt === this.mVerre) m.renderOrder = 5; this.racine.add(m); this.groupes.push(m); } }
    this.vis = J.vis; this.cam = new THREE.Vector3(); this.A = V.t.map(([a]) => new Uint8Array(bin, a[0], a[1])); this.Bv = V.t.map(([, b]) => new Uint8Array(bin, b[0], b[1])); this.compose(true);
  }
  geom(g) { const b = this.bin, G = new THREE.BufferGeometry(), f = (a, T, n, norm) => new THREE.BufferAttribute(new T(b, a[0], a[1] / T.BYTES_PER_ELEMENT), n, norm); G.setAttribute('position', f(g.v, Float32Array, 3)); G.setAttribute('normal', f(g.nr, Int8Array, 4, true)); G.setAttribute('uv', f(g.uv, Float32Array, 2)); G.setAttribute('couleur', f(g.c, Uint8Array, 4, true)); G.setAttribute('mat4x', f(g.x, Uint8Array, 4, false)); if (g.l) G.setAttribute('carte', f(g.l, Uint16Array, 2, true)); if (g.e) G.setAttribute('bords', f(g.e, Float32Array, 4)); G.setIndex(f(g.f, g.g32 ? Uint32Array : Uint16Array, 1)); G.boundingBox = new THREE.Box3(new THREE.Vector3(...g.b[0]), new THREE.Vector3(...g.b[1])); G.boundingSphere = G.boundingBox.getBoundingSphere(new THREE.Sphere()); return G; }
  verre() { return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: this.u, vertexShader: VS, defines: { OBJET: 1 }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, fragmentShader: `precision highp float; precision highp sampler3D; precision highp sampler2DShadow; flat in float vMat, vGenre, vId; in float vLueur, vAo; in vec3 vN, vW, vC; in vec2 vUv; out vec4 s; uniform samplerCube uCube; uniform vec4 uCubeP; uniform vec3 uCubeA, uCubeB; uniform sampler3D uVA; uniform vec3 uVo, uVd, uVn; uniform float uT; ${LAMPES}
 void main(){ vec3 N = normalize(vN), V = normalize(cameraPosition - vW); if (dot(N, V) < 0.) N = -N; float fr = pow(1. - dot(N, V), 3.); vec3 q = ((vW - uVo) / uVd + .5) / uVn; vec3 l = texture(uVA, q.xzy).rgb; vec3 c = vC * l * .10; for (int i = 0; i < 6; i++) { if (i >= uNL) break; vec3 L; vec3 k = lampe(i, vW, N, L); float hs = max(dot(N, normalize(L + V)), 0.); c += min(k, vec3(1.1)) * (pow(hs, 2600.) * 1.6 + pow(hs, 160.) * .07) * smoothstep(2., 5., uLP[i].w) + k * .012; } vec3 R = reflect(-V, N); vec3 A = (uCubeA - vW) / R, B = (uCubeB - vW) / R, F = max(A, B); c += textureLod(uCube, vW + R * min(min(F.x, F.y), F.z) - uCubeP.xyz, 0.).rgb * uCubeP.w * mix(.06, .6, fr); s = vec4(brume(c, vW, cameraPosition), mix(.10, .5, fr)); }` }); }
  // ── objet mobile (porte, casier, caisse…) ──
  objet(nom, o = {}) { const d = this.objets[nom]; if (!d) { console.warn('objet inconnu', nom); return new THREE.Group(); } const u = { ...this.u, uMarque: { value: new THREE.Color(0, 0, 0) }, uAlpha: { value: 1 }, uTeinteS: { value: new THREE.Color(1, 1, 1) }, uEmis: { value: 2.2 }, uUVd: { value: new THREE.Vector2() } }; if (o.teinte) u.uTeinteS.value.set(o.teinte); const m = new THREE.Mesh(d.g, this.M({ OBJET: 1, SEUL: 1, FONDU: 1 }, u, { side: THREE.DoubleSide })); m.u = u; m.nom = nom; m.userData.mobile = 1; if (d.gv) { const v = new THREE.Mesh(d.gv, this.mVerre); v.renderOrder = 5; m.add(v); } if (o.p) m.position.set(...o.p); if (o.r) m.rotation.y = o.r; this.racine.add(m); return m; }
  retire(m) { m.removeFromParent(); m.traverse(q => q.userData.mobile && q.material.dispose()); }
  // ── lumière ──
  couche(nom, k) { const i = this.J.couches.indexOf(nom); if (i >= 0) this.poids[i] = k; }
  compose(force) {
    const P = this.poids, D = this.dernier; if (!force && D && P.every((p, i) => Math.abs(p - D[i]) < .004 + p * .01)) return false; this.dernier = P.slice(); for (let i = 0; i < 4; i++) this.w.value[i] = P[i] || 0; this.u.uNeon.value = Math.min(1.4, P[0]); const R = this.R, tm = R.toneMapping, ac = R.autoClear; R.toneMapping = THREE.NoToneMapping; this.passe.fait(R, this.mC, this.rtC); for (let y = 0; y < this.J.volume.d[1]; y++) { this.uV.k.value = y; this.passe.fait(R, this.mA, this.rtA, y); this.passe.fait(R, this.mB, this.rtB, y); } R.setRenderTarget(null); R.toneMapping = tm; this.cubeSale = true; return true;
  }
  // éclairage en un point pour un personnage : ambiance et direction dominante
  eclairage(p, amb, dir) {
    const V = this.J.volume, [nx, ny, nz] = V.d; let x = (p.x - V.o[0]) / V.pas[0], y = (p.y - V.o[1]) / V.pas[1], z = (p.z - V.o[2]) / V.pas[2]; x = Math.max(0, Math.min(nx - 1.001, x)); y = Math.max(0, Math.min(ny - 1.001, y)); z = Math.max(0, Math.min(nz - 1.001, z)); const X = x | 0, Y = y | 0, Z = z | 0, fx = x - X, fy = y - Y, fz = z - Z; let r = 0, g = 0, b = 0, dx = 0, dy = 0, dz = 0;
    for (let c = 0; c < this.A.length; c++) { const w = this.poids[c] * V.max[c]; if (!(w > 1e-5)) continue; const A = this.A[c], B = this.Bv[c]; for (let k = 0; k < 8; k++) { const q = (k & 1 ? fx : 1 - fx) * (k & 2 ? fy : 1 - fy) * (k & 4 ? fz : 1 - fz); if (q < 1e-4) continue; const i = ((Y + (k >> 1 & 1)) * nz + Z + (k >> 2)) * nx * 4 + (X + (k & 1)) * 4, a0 = (A[i] / 255) ** 3 * w * q, a1 = (A[i + 1] / 255) ** 3 * w * q, a2 = (A[i + 2] / 255) ** 3 * w * q, m = (a0 + a1 + a2) / 3; r += a0; g += a1; b += a2; dx += (B[i] - 128) / 127 * m; dy += (B[i + 1] - 128) / 127 * m; dz += (B[i + 2] - 128) / 127 * m; } } const m = (r + g + b) / 3 + 1e-6; amb.setRGB(r, g, b); dir.set(dx / m, dy / m, dz / m); return m;
  }
  zoneDe(p) { let k = 0, m = 1e18; this.zones.forEach((z, i) => { if (p.x > z.a[0] - .1 && p.x < z.b[0] + .1 && p.y > z.a[1] - .3 && p.y < z.b[1] + .3 && p.z > z.a[2] - .1 && p.z < z.b[2] + .1) { const v = (z.b[0] - z.a[0]) * (z.b[1] - z.a[1]) * (z.b[2] - z.a[2]); if (v < m) { m = v; k = i; } } }); return m < 1e18 ? k : this.zc ?? 0; }
  maj(cam, portee = 1) { const z = this.zc = this.zoneDe(cam.position), l = this.vis[z]; for (const m of this.fixes) m.visible = !l || l[m.userData.z] === '1'; for (const m of this.groupes) { m.visible = !l || l[m.userData.z] === '1'; if (m.visible && m.userData.portee < 400) { const s = m.boundingSphere; m.visible = s.center.distanceTo(cam.position) - s.radius < m.userData.portee * portee; } } }
  // reflets : une carte cubique de la zone courante, refaite quand la lumière change
  reflets(scene, cam, dt) {
    // une face par image, sur une seconde carte : pas d'à-coup en changeant de pièce
    this.cubeAge += dt; const z = this.zc, C = this.camC, R = this.R; let q = this.cubeQ;
    if (!q || q.z !== z) { if (z === this.cubeZ && !(this.cubeSale && this.cubeAge > .25)) { this.cubeQ = null; return; } const Z = this.zones[z], c = C.position; this.cubeSale = false; this.cubeAge = 0; c.set((Z.a[0] + Z.b[0]) / 2, Math.min(Z.a[1] + 1.6, (Z.a[1] + Z.b[1]) / 2 + .4), (Z.a[2] + Z.b[2]) / 2); if (Z.b[0] - Z.a[0] > 14) c.x = Math.max(Z.a[0] + 3, Math.min(Z.b[0] - 3, cam.position.x)); if (Z.b[2] - Z.a[2] > 14) c.z = Math.max(Z.a[2] + 3, Math.min(Z.b[2] - 3, cam.position.z)); q = this.cubeQ = { z, Z, k: 0, p: c.clone(), tout: !(this.cubeZ >= 0) }; if (C.coordinateSystem !== R.coordinateSystem) { C.coordinateSystem = R.coordinateSystem; C.updateCoordinateSystem(); } C.updateMatrixWorld(true); }
    const pw = cadre.uCubeP.value, w0 = pw.w, u0 = cadre.uCube.value, n = commun.uNL.value, T = this.cubeB; cadre.uCube.value = this.noir; commun.uNL.value = 0; pw.w = 0; const rt = R.getRenderTarget();
    do { T.texture.generateMipmaps = q.k === 5; R.setRenderTarget(T, q.k); R.render(scene, C.children[q.k]); q.k++; } while (q.tout && q.k < 6);
    R.setRenderTarget(rt); commun.uNL.value = n; cadre.uCube.value = u0; pw.w = w0; if (q.k < 6) return;
    T.texture.needsPMREMUpdate = true; this.cubeB = this.cube; this.cube = T; C.renderTarget = this.cubeB; this.cubeZ = q.z; this.cubeQ = null; cadre.uCube.value = T.texture; cadre.uCubeA.value.set(...q.Z.a); cadre.uCubeB.value.set(...q.Z.b); pw.set(q.p.x, q.p.y, q.p.z, q.Z.ext ? .35 : 1);
  }
  libere() { this.racine.removeFromParent(); for (const t of this.im) t.dispose(); this.vol.flat().forEach(t => t.dispose()); [this.rtC, this.rtA, this.rtB, this.cube, this.cubeB].forEach(t => t.dispose()); this.racine.traverse(m => m.geometry && m.geometry.dispose()); for (const n in this.objets) this.objets[n].g.dispose(); cadre.uCube.value = null; }
}
