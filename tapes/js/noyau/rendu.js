// Chaîne d'image : scène (couleur + relief), ombre de contact, traits d'encre, puis bande vidéo. Une seule caméra principale.
import { VUE } from './parleurs.js';
import * as THREE from 'three';
import { commun, Lumieres, SAIN } from './lumiere.js';
import { prepare, partage } from './papier.js';

export const QUALITES = {
  leger:   { nom: 'Léger',   ech: .66, msaa: 0, ombre: 256, contact: 0, faces: 3 },
  normal:  { nom: 'Normal',  ech: .9, msaa: 2, ombre: 512, contact: 1, faces: 6 },
  detaille:{ nom: 'Détaillé', ech: 1, msaa: 4, ombre: 512, contact: 1, faces: 12 },
};
const VP = 'out vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }', TETE = 'precision highp float; in vec2 v; out vec4 s; float h(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }\n' + SAIN;
const passe = (u, fs) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, vertexShader: VP, fragmentShader: TETE + fs, depthTest: false, depthWrite: false });

// réglages d'image modifiables par une scène
export const IMAGE = { expo: 3.2, encre: 1, vignette: .5, bande: 1, noir: 0, blanc: 0, accroc: 0, flou: 0, voile: 0, chaud: 0, halo: 0, seuil: 1, sature: 1, cv: 0, hache: 1, assist: 0 }; // assist : contours colorés et clarté d'un œil artificiel ; halo : lumière qui bave autour des lampes ; cv : couleurs du Colorverse ; sature : 0 gris, 1 normal

export class Rendu {
  constructor(toile) {
    const R = this.R = new THREE.WebGLRenderer({ canvas: toile, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' }); R.toneMapping = THREE.NoToneMapping; R.outputColorSpace = THREE.LinearSRGBColorSpace; R.info.autoReset = false; R.setClearColor(0, 1);
    prepare(R); this.lums = new Set(); this.i = { ...IMAGE }; this.q = QUALITES.normal; this.cote = 0; this.lumi = 1; this.contraste = 0; this.accrocs = true;
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.sq = new THREE.Scene(); this.sq.add(this.quad); this.cq = new THREE.Camera(); this.expoL = 1; this.adapt = 1;
    const px = { value: new THREE.Vector2() }, tN = { value: null }, pr = { value: new THREE.Vector2(1, 1) };
    this.mC = passe({ tN, px, pr }, `uniform sampler2D tN; uniform vec2 px, pr; vec3 pos(vec2 u, float d){ vec3 r = normalize(vec3((u * 2. - 1.) * pr, -1.)); return r * d; }
void main(){ vec4 n = texture(tN, v); float d = abs(n.w); if (d < .01 || d > 45.) { s = vec4(1.); return; } vec3 p = pos(v, d), N = normalize(n.xyz + vec3(0., 1e-9, 0.)); float o = 0., a0 = h(gl_FragCoord.xy) * 6.28, R = .34; for (int i = 0; i < 10; i++) { float a = a0 + float(i) * 2.4, r = (float(i) + .5) / 10.; vec2 u = v + vec2(cos(a), sin(a)) * r * R / (pr * d) * .5; vec4 q = texture(tN, u); float e = abs(q.w); if (e < .01) continue; vec3 w = pos(u, e) - p; float l = length(w); o += max(0., dot(w / max(l, 1e-3), N) - .12) * smoothstep(R * 2.2, R * .4, l); } s = vec4(vec3(clamp(1. - o / 10. * 2.1, 0., 1.)), 1.); }`);
    this.u = { tC: { value: null }, tN, tO: { value: null }, px, T: { value: 0 }, asp: { value: 1 }, ep: { value: 1 }, contact: { value: 1 }, lumi: { value: 1 }, contr: { value: 0 }, grain: { value: 1 }, tB1: { value: null }, tB2: { value: null }, tB3: { value: null } }; for (const k in this.i) this.u[k] = { value: this.i[k] };
    this.mF = passe(this.u, `uniform sampler2D tC, tN, tO; uniform vec2 px; uniform float T, asp, ep, contact, lumi, contr, grain, expo, encre, vignette, bande, noir, blanc, accroc, flou, voile, chaud, halo, sature, cv, assist; uniform sampler2D tB1, tB2, tB3;
vec3 net(vec2 u){ return sain(texture(tC, u).rgb); }
vec3 im(vec2 u){ if (flou <= 0.) return net(u); vec3 c = vec3(0.); for (int i = 0; i < 9; i++) { float a = float(i) * 2.4, r = sqrt(float(i) / 9.) * flou * 9.; c += net(u + vec2(cos(a), sin(a)) * r * px); } return c / 9.; }
void main(){
 vec2 u = v; float ac = accroc; if (ac > 0.) { float l = floor(u.y * 38.), t = floor(T * 12.), k = step(1. - ac * .35, h(vec2(l, t))); u.x += k * (h(vec2(l * 3., t)) - .5) * .06 * ac + sin(u.y * 9. + T * 21.) * .002 * ac; u.y = fract(u.y + ac * ac * .03 * sin(T * 9.)); }
 vec2 e = px * ep; vec3 c = im(u);
 if (bande > 0.) { // bande : la luminance reste assez nette, la couleur traîne à droite et se décale dans les hautes lumières
  vec3 a = net(u - vec2(e.x * 1.2, 0.)), b = net(u + vec2(e.x * 1.2, 0.)); vec3 W = vec3(.3, .55, .15); float y = dot(c * .5 + (a + b) * .25, W); vec3 ch = vec3(0.); for (int i = 0; i < 5; i++) ch += net(u - vec2(e.x * (float(i) * 1.5 - 1.), 0.)); ch /= 5.; float hl = smoothstep(.25, 1.2, y * expo); ch.r = mix(ch.r, net(u - vec2(e.x * 2., 0.)).r, hl * .45); ch.b = mix(ch.b, net(u + vec2(e.x * 2., 0.)).b, hl * .45); float yc = dot(ch, W); c = mix(c, max(vec3(0.), ch * (y / max(yc, 1e-4)) * .35 + (vec3(y) + ch - vec3(yc)) * .65), bande); }
 if (contact > 0.) { float o = sain(texture(tO, u).r + texture(tO, u + vec2(px.x * 2., px.y)).r + texture(tO, u + vec2(-px.x, px.y * 2.)).r + texture(tO, u - px * 1.5).r) * .25; c *= mix(1., o, .85 * contact); }

 float ar = 0.; { // traits : encre dans les creux et autour des formes, fibre claire sur les arêtes
  vec4 n = texture(tN, u), l = texture(tN, u - vec2(e.x, 0.)), r = texture(tN, u + vec2(e.x, 0.)), b = texture(tN, u - vec2(0., e.y)), t = texture(tN, u + vec2(0., e.y)); float d = max(abs(n.w), .05), dz = max(abs(abs(l.w) + abs(r.w) - 2. * d), abs(abs(b.w) + abs(t.w) - 2. * d)) / d, bo = smoothstep(.02, .06, dz), cv = (r.x - l.x) + (t.y - b.y), pe = n.w < 0. ? 0. : 1., loin = 1. - smoothstep(9., 30., d); float cx = smoothstep(.35, 1.1, cv) * pe * (1. - bo), cc = smoothstep(.35, 1.1, -cv) * pe; ar = max(bo, cx) * (1. - smoothstep(14., 34., d)); c *= 1. - encre * loin * .72 * max(bo * (.35 + .65 * pe), cc * .8); c *= 1. + encre * loin * cx * .75 * step(.5, h(floor(u / e * .5)) + .35); }
 if (halo > 0.) c += halo * sain(texture(tB1, u).rgb * .55 + texture(tB2, u).rgb * .40 + texture(tB3, u).rgb * .34);
 c = sain(c * expo * lumi); float L = dot(c, vec3(.3, .55, .15)), k = (1. + L / 16.) / (1. + L * .78); c *= k; c = mix(c, vec3(dot(c, vec3(.33))), smoothstep(.9, 2.2, L) * mix(.5, .28, cv)); if (sature != 1.) c = max(vec3(0.), mix(vec3(dot(c, vec3(.3, .55, .15))), c, sature)); c = pow(clamp(c, 0., 1.), vec3(1. / 2.2)); c = mix(c, c * c * (3. - 2. * c), .28 + contr * .35); c = c * (1. + contr * .12) - contr * .02;
 float g = dot(c, vec3(.3, .55, .15)); c = mix(c, mix(c * vec3(.97, 1., 1.045), c * vec3(1.03, 1., .95), smoothstep(.12, .75, g)), 1. - cv); c += chaud * vec3(.05, .02, -.02) * g;
 if (assist > 0.) { c = mix(c, c * vec3(.90, .97, 1.12) + vec3(.012, .012, .030), assist); c += assist * ar * mix(vec3(.10, .34, .44), vec3(.34, .20, .50), v.x); c *= 1. - .05 * assist * step(.5, fract(gl_FragCoord.y / max(1., ep) / 3.)); }
 vec2 q = (v - .5) * vec2(min(asp, 1.7) / 1.35, 1.); c *= 1. - vignette * smoothstep(.12, .95, dot(q, q) * 1.55);
 float bn = h(floor(gl_FragCoord.xy / max(1., ep)) + fract(T) * 71.) - .5; c += bn * (.030 + .045 * bande) * (.4 + .6 * (1. - g)) * grain; if (bande > 0.) { c *= 1. - .045 * bande * (.5 + .5 * sin(v.y * 3.1416 * 480.)); float bas = smoothstep(.007, .0, v.y); c = mix(c, vec3(h(vec2(floor(v.x * 300.), floor(T * 24.)))) * .5, bas * .4 * bande); float ra = step(.99985, h(vec2(floor(v.y * 240.), floor(T * 18.)))) * step(h(vec2(T, v.y)), v.x); c += ra * .22 * bande; if (ac > 0.) c += step(.82, h(vec2(floor(v.y * 120.), floor(T * 22.)))) * h(vec2(v.x * 200., T)) * .5 * ac; }
 c = mix(c, vec3(.045, .046, .052), voile); c = mix(c, vec3(.93, .92, .89), blanc); c = mix(c, vec3(.012), noir); s = vec4(c, 1.); }`);
    // halo : on garde ce qui dépasse le seuil, puis on l'étale sur trois tailles d'image
    this.mB = passe({ t: { value: null }, d: { value: new THREE.Vector2() }, seuil: { value: 1 }, k: { value: 0 } }, `uniform sampler2D t; uniform vec2 d; uniform float seuil, k;
void main(){ vec3 c = vec3(0.); if (k < .5) { for (int i = 0; i < 4; i++) { vec2 o = vec2(float(i & 1) - .5, float(i >> 1) - .5) * 2.; c += min(sain(texture(t, v + d * o).rgb), vec3(24.)); } c *= .25; float m = max(c.r, max(c.g, c.b)); c *= max(0., m - seuil) / max(m, 1e-4); }
 else { float w[5] = float[5](.227, .1946, .1216, .054, .0162); c = texture(t, v).rgb * w[0]; for (int i = 1; i < 5; i++) c += (texture(t, v + d * float(i)).rgb + texture(t, v - d * float(i)).rgb) * w[i]; } s = vec4(c, 1.); }`);
    this.taille(innerWidth, innerHeight);
  }
  halo(seuil) {
    const u = this.mB.uniforms, B = this.rtB; let src = this.rt.textures[0], w = this.rt.width, h = this.rt.height; for (let i = 0; i < 3; i++) { const [a, b] = B[i]; u.k.value = i ? 1 : 0; u.seuil.value = seuil; u.t.value = src; u.d.value.set(1 / w, 1 / h); if (i) { u.d.value.set(1.2 / w, 0); this.fait(this.mB, b); u.t.value = b.texture; u.d.value.set(0, 1.2 / a.height); this.fait(this.mB, a); u.t.value = a.texture; } else this.fait(this.mB, a); u.k.value = 1; u.t.value = a.texture; u.d.value.set(1.3 / a.width, 0); this.fait(this.mB, b); u.t.value = b.texture; u.d.value.set(0, 1.3 / a.height); this.fait(this.mB, a); src = a.texture; w = a.width; h = a.height; } this.u.tB1.value = B[0][0].texture; this.u.tB2.value = B[1][0].texture; this.u.tB3.value = B[2][0].texture;
  }
  // chaque scène a ses lampes et son atlas d'ombres ; ech réduit la finesse des ombres
  nouvLum(ech = 1) { const l = new Lumieres(this.R, this.q.ombre * ech); l.ech = ech; this.lums.add(l); const f = l.libere.bind(l); l.libere = () => { this.lums.delete(l); f(); }; return l; }
  get lum() { return this.l0 ||= this.nouvLum(); }
  fait(m, cible) { this.quad.material = m; this.R.setRenderTarget(cible); this.R.render(this.sq, this.cq); }
  qualite(n) { this.q = QUALITES[n] || QUALITES.normal; for (const l of this.lums) l.resolution(this.q.ombre * l.ech); this.taille(this.W, this.H); }
  // format : 0 plein écran, 1 cadre d'archive 4/3
  taille(W, H, dpr = Math.min(devicePixelRatio || 1, 2)) {
    this.W = W; this.H = H; let l = W, h = H; if (this.cote) { l = Math.min(W, H * 4 / 3); h = Math.min(H, W * 3 / 4); } this.l = l; this.h = h; const R = this.R; R.setPixelRatio(dpr); R.setSize(l, h, false); const t = R.domElement; Object.assign(t.style, { width: l + 'px', height: h + 'px', left: (W - l) / 2 + 'px', top: (H - h) / 2 + 'px' });
    const w = Math.max(64, Math.round(l * dpr * this.q.ech)), g = Math.max(64, Math.round(h * dpr * this.q.ech)); this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(w, g, { count: 2, type: THREE.HalfFloatType, samples: this.q.msaa, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); this.rt.textures[1].minFilter = this.rt.textures[1].magFilter = THREE.NearestFilter; this.rtO?.dispose(); this.rtO = new THREE.WebGLRenderTarget(Math.max(32, w >> 1), Math.max(32, g >> 1), { depthBuffer: false }); this.rtB?.flat().forEach(r => r.dispose()); this.rtB = [4, 8, 16].map(k => [0, 1].map(() => new THREE.WebGLRenderTarget(Math.max(16, w / k | 0), Math.max(16, g / k | 0), { depthBuffer: false, type: THREE.HalfFloatType })));
    commun.uHaut.value = g; this.u.px.value.set(1 / w, 1 / g); this.u.asp.value = l / h; this.u.ep.value = Math.max(1, g / 760);
  }
  // Première image d'une scène qui le demande (scene.userData.chauffe) : tout ce qu'elle contient, même caché ou hors du champ, passe une fois dans un seul point de l'image. Programmes compilés, sommets et textures envoyés : plus de saccade en ouvrant une porte.
  chauffe(scene, cam, lum) {
    const R = this.R, L = [], ac = R.autoClear, fond = scene.background; scene.traverse(o => { if (!o.visible || o.frustumCulled) { L.push([o, o.visible, o.frustumCulled]); o.visible = true; o.frustumCulled = false; } }); R.autoClear = false; scene.background = null; commun.uNL.value = 0; commun.uAtlas.value = lum.rt.depthTexture;
    const passe = (rt, m) => { const v = rt.viewport.clone(); rt.viewport.set(0, 0, 1, 1); scene.overrideMaterial = m; R.setRenderTarget(rt); R.render(scene, cam); rt.viewport.copy(v); }, T = []; scene.traverse(o => { if (o.isMesh && (o.userData.sansOmbre || o.material.transparent) || o.isPoints || o.isLine) T.push(o); }); for (const o of T) o.visible = false;
    passe(lum.rt, lum.mat); for (const o of T) o.visible = true; passe(this.rt, null); scene.background = fond; R.autoClear = ac; for (const [o, v, c] of L) { o.visible = v; o.frustumCulled = c; } for (const l of lum.liste) l.salit(); R.setRenderTarget(null); R.info.reset();
  }
  // o.lum : lampes de la scène ; o.i, o.adapt : réglages d'image propres ; o.vers, o.aspect : dessiner dans une texture
  image(scene, cam, dt, o = {}) {
    VUE.x = cam.position.x; VUE.y = cam.position.y; VUE.z = cam.position.z;
    const R = this.R, u = this.u; R.info.reset(); commun.uT.value += dt; u.T.value = (u.T.value + dt) % 600; const I = o.i || this.i, ad = o.adapt ?? this.adapt, lum = o.lum || this.lum; for (const k in this.i) u[k].value = I[k] ?? IMAGE[k]; cam.aspect = o.aspect || this.l / this.h; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    u.contact.value = this.q.contact; u.lumi.value = (o.vers ? 1 : this.lumi) * ad; u.contr.value = this.contraste; if (!this.accrocs) u.accroc.value = 0; partage.uExpoM.value = I.expo * ad * .5; partage.uCv.value = I.cv; partage.uHach.value = I.hache; lum.sec = !!o.sec;
    scene.updateMatrixWorld(); if (scene.userData.chauffe) { scene.userData.chauffe = false; this.chauffe(scene, cam, lum); } lum.maj(scene, cam.position, this.q.faces, dt); R.setRenderTarget(this.rt); R.setClearColor(0, 1); R.render(scene, cam); this.tris = R.info.render.triangles; this.appels = R.info.render.calls;
    u.tC.value = this.rt.textures[0]; u.tN.value = this.rt.textures[1]; const p = cam.projectionMatrix.elements; this.mC.uniforms.pr.value.set(1 / p[0], 1 / p[5]); if (this.q.contact) { this.fait(this.mC, this.rtO); u.tO.value = this.rtO.texture; } if (I.halo > 0) this.halo(I.seuil / I.expo); this.fait(this.mF, o.vers || null); if (o.vers) R.setRenderTarget(null);
  }
}
