// Le visage de Simon, entièrement prêt avant qu'on le voie. Chaque humeur est dessinée une fois au chargement, sans pupilles, et gardée dans la carte graphique ;
// ensuite une petite passe assemble deux humeurs et pose les pupilles. Plus rien n'est redessiné ni envoyé pendant la partie : pas d'image vide, pas de visage à moitié changé.
// Remplace perso.visage en gardant sa façon de parler (humeur, maj, rx, ry, voix, e). Un modèle sans visage dessiné n'est pas touché.
import * as THREE from 'three';
import { HUMEURS, dessine } from '../../../noyau/visage.js';
const MAX = 6, VIDE = 'rgba(0,0,0,0)', lim = (x, a, b) => x < a ? a : x > b ? b : x, alea = i => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
const BASE = { rot: 0, ech: 1, oy: 0, uni: 0, ouv: 1, inc: 0, bas: 0, iris: 1, c: .35, o: 0, w: 1, dent: 0, trem: 0, larme: 0, sueur: 0, dx: 0, asy: 0, vide: 0, hor: 0, gueule: 0, ric: 0 };
const FS = `precision highp float; in vec2 v; out vec4 s; uniform sampler2D tA, tB, mA, mB, tP; uniform float uM, uPup, uK; uniform vec4 uG, uD; uniform vec2 uCG, uCD, uTG, uTD;
vec4 pm(vec4 c){ return vec4(c.rgb * c.a, c.a); }
float pupille(vec2 c, vec2 t, vec4 q, float gauche){ vec2 d = mat2(q.z, -q.w, q.w, q.z) * (v - c) - q.xy, u = d / t * .4 + .5; if (u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1.) return 0.; vec4 p = texture(tP, u); return gauche > .5 ? p.r : p.g; }
void main(){ vec4 c = mix(pm(texture(tA, v)), pm(texture(tB, v)), uM); if (uPup > .5) { float m = mix(texture(mA, v).r, texture(mB, v).r, uM), p = (pupille(uCG, uTG, uG, 1.) + pupille(uCD, uTD, uD, 0.)) * m; c.rgb *= 1. - min(p, 1.); c.a = max(c.a, min(p, 1.)); } s = vec4(c.a > 0. ? c.rgb / c.a : vec3(0.), c.a); }`;

export class VisagePret {
  // noms : les humeurs utiles, la première est celle du repos
  constructor(rendu, perso, noms) {
    const V = this.V0 = perso.visage; this.rendu = rendu; this.perso = perso; this.F = V.F; const N = this.N = V.N; this.nom = V.nom; this.rx = this.ry = this.voix = 0; this.e = { iris: 1, rx: 0, ry: 0, voix: 0, pau: 1, t: 0 }; this.h = {}; this.m = 1; this.pup = this.F.oeil?.forme === 'vide'; // les autres formes d'œil gardent leur pupille dans le dessin, regard droit
    this.rt = new THREE.WebGLRenderTarget(N, N, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: 4 }); const t = n => ({ value: null });
    this.mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { tA: t(), tB: t(), mA: t(), mB: t(), tP: { value: this.pup ? this.points() : null }, uM: { value: 1 }, uK: { value: 1 }, uPup: { value: this.pup ? 1 : 0 }, uG: { value: new THREE.Vector4(0, 0, 1, 0) }, uD: { value: new THREE.Vector4(0, 0, 1, 0) }, uCG: { value: new THREE.Vector2() }, uCD: { value: new THREE.Vector2() }, uTG: { value: new THREE.Vector2(1, 1) }, uTD: { value: new THREE.Vector2(1, 1) } }, vertexShader: 'out vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: FS, depthTest: false, depthWrite: false, blending: THREE.NoBlending });
    for (const n of noms) this.prepare(n); this.a = this.b = this.h[noms[0]] ? noms[0] : Object.keys(this.h)[0]; this.nom = this.b; perso.visage = this; perso.tv?.dispose(); perso.tv = this.rt.texture; perso.u.uVis.value = this.rt.texture; perso.voile = () => this.meches(); this.net();
  }
  // une humeur : le dessin sans pupilles, et la forme de l'œil où la pupille a le droit d'être
  prepare(nom) {
    if (this.h[nom] || !HUMEURS[nom] || Object.keys(this.h).length >= MAX) return; const F = this.F, N = this.N, H = { ...BASE, ...F.base, ...HUMEURS[nom], ...F.humeurs?.[nom] }, e = { ...H, t: 1, rx: 0, ry: 0, pau: 1, voix: 0, trem: 0 }, R = this.rendu.R;
    const image = (f, format) => { const c = document.createElement('canvas'); c.width = c.height = N; dessine(c.getContext('2d', { willReadFrequently: true }), N, f, e); const t = new THREE.CanvasTexture(c); t.flipY = false; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; if (format) t.format = format; R.initTexture(t); return t; }, sans = o => o && { ...o, pupille: VIDE };
    this.h[nom] = { e: H, vit: HUMEURS[nom].vit || 14, t: image(this.pup ? { ...F, oeil: sans(F.oeil), oeilG: sans(F.oeilG), oeilD: sans(F.oeilD) } : F), m: this.pup ? image({ trait: '#000', oeil: { ...F.oeil, pupille: VIDE, blanc: '#fff', ombre: 0, cerne: 0 }, oeilG: sans(F.oeilG), oeilD: sans(F.oeilD) }) : null };
  }
  // les deux taches d'encre, rayon 0,4 de l'image, au bord mangé
  points() { const N = 256, D = new Uint8Array(N * N * 4); for (const [k, gr] of [[0, 900], [1, 960]]) { const c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d'); x.translate(N / 2, N / 2); x.scale(N * .4, N * .4); x.beginPath(); for (let i = 0; i < 44; i++) { const a = i / 44 * Math.PI * 2, r = 1 + (alea(i + gr) - .5) * .09; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.closePath(); x.fill(); x.lineWidth = .035; for (let i = 0; i < 9; i++) { const a = alea(i + 930) * Math.PI * 2, r = 1.04 + alea(i + 945) * .12; x.beginPath(); x.moveTo(Math.cos(a) * .94, Math.sin(a) * .94); x.lineTo(Math.cos(a + .1) * r, Math.sin(a + .1) * r); x.stroke(); } const I = x.getImageData(0, 0, N, N).data; for (let i = 0; i < N * N; i++) D[i * 4 + k] = I[i * 4 + 3]; } const t = new THREE.DataTexture(D, N, N); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; this.rendu.R.initTexture(t); return t; }
  humeur(h, net) { if (h !== this.nom && this.h[h]) { if (h === this.a && this.m < 1) { this.a = this.b; this.m = 1 - this.m; } else { if (this.m > .5) this.a = this.b; this.m = 0; } this.b = this.nom = h; } if (net) this.net(); }
  // tout de suite à l'état final : à faire tant qu'on ne le voit pas
  net() { this.m = 1; this.a = this.b; this.e.iris = this.h[this.b].e.iris; this.e.rx = lim(this.rx, -1, 1); this.e.ry = lim(this.ry, -1, 1); this.sale = true; this.maj(0); }
  maj(dt) {
    const e = this.e, B = this.h[this.b], a = B.vit; let ch = this.sale; e.t += dt; if (this.m < 1) { this.m = Math.min(1, this.m + dt * (a > 14 ? 24 : 3.2)); ch = true; } const i = B.e.iris, k = 1 - Math.exp(-dt * a), g = 1 - Math.exp(-dt * 22); if (Math.abs(i - e.iris) > .002) { e.iris += (i - e.iris) * k; ch = true; } const rx = lim(this.rx, -1, 1), ry = lim(this.ry, -1, 1); if (this.pup && Math.abs(rx - e.rx) + Math.abs(ry - e.ry) > .004) { e.rx += (rx - e.rx) * g; e.ry += (ry - e.ry) * g; ch = true; } if (ch && !this.gele) this.assemble(); return false; } // jamais d'envoi : la texture est faite sur place
  assemble() {
    this.sale = false; const u = this.mat.uniforms, A = this.h[this.a], B = this.h[this.b], e = this.e, F = this.F; u.tA.value = A.t; u.tB.value = B.t; u.mA.value = A.m; u.mB.value = B.m; u.uM.value = this.m * this.m * (3 - 2 * this.m);
    if (this.pup) for (const [s, q, c, t, o] of [[1, u.uG.value, u.uCG.value, u.uTG.value, F.oeilG], [-1, u.uD.value, u.uCD.value, u.uTD.value, F.oeilD]]) { const O = { ...F.oeil, ...o }, k = lim(e.iris, 0, 1.8), l = O.l, h = O.h, r = s * (O.rot || 0); c.set(.5 + s * O.x, O.y); t.set(l * (.080 + .56 * k), h * (.105 + .74 * k)); q.set(e.rx * l * .40 + s * (O.vers || 0) * l * k, h * ((O.iy || 0) * k - .02) + e.ry * h * (.20 + .34 * k), Math.cos(r), Math.sin(r)); }
    const R = this.rendu.R, rt = R.getRenderTarget(); this.rendu.fait(this.mat, this.rt); R.setRenderTarget(rt);
  }
  // deux coiffes de devant : l'une couvre le front quand il fixe, l'autre l'ouvre quand son regard est vide. Pendant l'échange, la nouvelle est là avant que l'ancienne parte : jamais de front nu
  meches() { const o = this.perso.os, v = o.get('voile0'), w = o.get('vide0'); if (!v || !w) return; const d = n => (this.h[n].e.iris > .4 ? 1 : 0), k = d(this.a) + (d(this.b) - d(this.a)) * this.m; v.scale.setScalar(Math.max(.001, Math.min(1, 2 * (1 - k)))); w.scale.setScalar(Math.max(.001, Math.min(1, 2 * k))); }
  libere() { this.rt.dispose(); this.mat.uniforms.tP.value?.dispose(); this.mat.dispose(); for (const n in this.h) { this.h[n].t.dispose(); this.h[n].m?.dispose(); } }
}
