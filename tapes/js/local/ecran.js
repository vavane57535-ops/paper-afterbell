// Le tube cathodique : verre bombé, lignes, neige, image de la bande, et le reflet de la pièce quand il est éteint.
import * as THREE from 'three';
import { commun } from '../noyau/lumiere.js';
export const ECRAN = { l: .50, h: .375, bombe: .028 };
const VS = 'out vec2 u; out vec3 w, n; void main(){ u = uv; vec4 p = modelMatrix * vec4(position, 1.); w = p.xyz; n = normalize(mat3(modelMatrix) * normal + vec3(0., 1e-9, 0.)); gl_Position = projectionMatrix * viewMatrix * p; }';
const FS = `precision highp float; in vec2 u; in vec3 w, n; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform sampler2D tA, tB; uniform float uT, uMarche, uNeige, uMix, uPoint, uForce, uSaut, uPropre, uPorte, uLampe;
float h(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec3 lin(vec3 c){ return c * c * (c * .305 + .695); }
void main(){ vec2 q = u; float l = floor(q.y * 60.), g = step(1. - uSaut * .5, h(vec2(l, floor(uT * 14.)))); q.x += g * (h(vec2(l, uT)) - .5) * .12 * uSaut; q.y = fract(q.y + uSaut * uSaut * .4 * fract(uT * .7));
 vec3 a = texture(tA, q).rgb, b = texture(tB, q).rgb, c = lin(mix(a, b, uMix)); float z = h(floor(u * vec2(320., 240.)) + floor(uT * 30.) * 7.); c = mix(c, vec3(z * z * .55), clamp(uNeige, 0., 1.)); c *= 1. - (1. - uPropre) * .28 * (.5 + .5 * sin(u.y * 3.14159 * 480.)); c *= 1. + (1. - uPropre) * .10 * sin((u.y + uT * .11) * 6.283);
 vec2 m = u - .5; c *= 1. - (1. - uPropre) * dot(m, m) * .7;
 if (uPoint < 1.) { float y = smoothstep(.0, .55, uPoint), x = smoothstep(.45, 1., uPoint); vec2 d = abs(m) / vec2(mix(.012, .5, x), mix(.006, .5, y)); float k = (1. - smoothstep(.8, 1., d.x)) * (1. - smoothstep(.7, 1., d.y)); vec3 bl = vec3(.9, .95, 1.) * (1. - uPoint) * 3.; c = (c * uPoint + bl) * k + vec3(.7, .8, 1.) * exp(-length(m * vec2(1.33, 1.)) * 26.) * (1. - uPoint) * 1.2; }
 c *= uMarche * uForce; vec3 N = normalize(n), V = normalize(cameraPosition - w), R = reflect(-V, N); vec3 r = vec3(.0025, .003, .0036); // reflet : la porte vitrée derrière le fauteuil, la lampe
 if (R.z > .01) { float t = (2.9 - w.z) / R.z; vec2 p = (w + R * t).xy; vec2 d = abs(p - vec2(.35, 1.55)) - vec2(.30, .42); r += vec3(.030, .034, .038) * uPorte * (1. - smoothstep(-.02, .03, max(d.x, d.y))) * (abs(p.x - .35) < .02 ? .2 : 1.); vec2 f = abs(p - vec2(0., .75)) - vec2(.42, .42); r *= 1. - .75 * (1. - smoothstep(-.03, .05, max(f.x, f.y))); }
 r += vec3(.16, .09, .04) * uLampe * pow(max(dot(R, normalize(vec3(-1.02, 1.13, -.72) - w)), 0.), 60.); r += pow(1. - clamp(dot(N, V), 0., 1.), 5.) * .01; s = vec4(c + r * (1. - uPropre), 1.); sn = vec4(normalize((viewMatrix * vec4(N, 0.)).xyz), -distance(w, cameraPosition)); }`;
export class Ecran {
  constructor() {
    const t = document.createElement('canvas'); t.width = 768; t.height = 576; this.x = t.getContext('2d'); this.t = new THREE.CanvasTexture(t); this.t.anisotropy = 4;
    this.u = { tA: { value: this.t }, tB: { value: null }, uT: commun.uT, uMarche: { value: 0 }, uNeige: { value: 0 }, uMix: { value: 0 }, uPoint: { value: 1 }, uForce: { value: .55 }, uSaut: { value: 0 }, uPropre: { value: 0 }, uPorte: { value: 1 }, uLampe: { value: 1 } };
    const g = new THREE.PlaneGeometry(ECRAN.l, ECRAN.h, 24, 18), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / ECRAN.l * 2, y = p.getY(i) / ECRAN.h * 2; p.setZ(i, ECRAN.bombe * (1 - (x * x + y * y) * .5)); } g.computeVertexNormals(); this.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: this.u, vertexShader: VS, fragmentShader: FS })); this.m.userData.sansOmbre = 1; this.page('vide');
  }
  // quelqu'un, de dos, devant le même téléviseur ; f : ce qui se lève derrière lui (0 à 1)
  dos(f = 0) { const x = this.x, W = 768, H = 576; x.fillStyle = '#10131b'; x.fillRect(0, 0, W, H); const d = x.createRadialGradient(W * .5, H * .42, 20, W * .5, H * .45, 340); d.addColorStop(0, '#8fa6c8'); d.addColorStop(.35, '#39455e'); d.addColorStop(1, '#0b0d14'); x.fillStyle = d; x.fillRect(0, 0, W, H); x.fillStyle = '#05060a'; x.fillRect(W * .5 - 120, H * .30, 240, 180); x.fillStyle = '#c9d8f0'; x.fillRect(W * .5 - 96, H * .33, 160, 124); x.fillStyle = '#05060a'; x.beginPath(); x.ellipse(W * .5 - 16, H * .33 + 130, 30, 50, 0, 0, 7); x.fill(); x.beginPath(); x.arc(W * .5 - 16, H * .33 + 66, 17, 0, 7); x.fill(); x.fillRect(W * .5 - 190, H * .61, 380, 90); x.fillStyle = '#020308'; x.beginPath(); x.ellipse(384, 600, 170, 250, 0, 0, 7); x.fill(); x.beginPath(); x.arc(384, 320, 84, 0, 7); x.fill(); if (f > 0) { const y = 560 - 400 * f * f * (3 - 2 * f); x.fillStyle = '#000'; x.beginPath(); x.ellipse(590, y + 300, 110, 320, 0, 0, 7); x.fill(); x.beginPath(); x.ellipse(590, y, 74, 92, 0, 0, 7); x.fill(); x.fillStyle = '#ff2a18'; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(590 + s * 28, y - 6, 15, 10 * Math.min(1, f * 2), s * .2, 0, 7); x.fill(); } } this.nom = ''; this.t.needsUpdate = true; }
  // carton affiché par le téléviseur
  page(nom, o = {}) {
    if (nom === 'vide' && this.hante) { this.dos(0); this.nom = 'dos'; return; }
    if (this.nom === nom + (o.t || '') + (o.s || '')) return; this.nom = nom + (o.t || '') + (o.s || ''); const x = this.x, L = 768, H = 576; x.fillStyle = nom === 'noir' ? '#050507' : '#101318'; x.fillRect(0, 0, L, H); x.textAlign = 'center'; x.fillStyle = '#e8e6df'; const T = (t, y, p, g = 600, c) => { x.font = `${g} ${p}px Barlow`; if (c) x.fillStyle = c; const w = x.measureText(t).width; if (w > L * .88) x.font = `${g} ${p * L * .88 / w}px Barlow`; x.fillText(t, L / 2, y); };
    if (nom === 'vide') { x.strokeStyle = '#8a8c90'; x.lineWidth = 3; x.strokeRect(70, 150, L - 140, 226); T('THE KAATIEVERSE', 238, 66); T('TAPES', 324, 84); T('AUCUNE CASSETTE DANS LE LECTEUR', 450, 27, 400, '#a9acb0'); }
    if (nom === 'charge') { T(o.n, 130, 40, 400, '#a9acb0'); T(o.t, 222, 66, 600, '#f2f0e8'); T(o.change, 296, 32, 600, '#e6b26a'); T(o.epoque, 380, 38, 400, '#d5d4ce'); T(o.lieu, 432, 38, 400); T('LECTURE  ▶', 530, 26, 600, '#a9acb0'); }
    if (nom === 'fin') { T(o.n, 130, 34, 400, '#a9acb0'); T('FIN DE LA BANDE', 262, 62, 600, '#f2f0e8'); T(o.t || '', 340, 36, 400, '#d5d4ce'); }
    if (nom === 'ejecte') { T('BANDE ÉJECTÉE', 262, 62, 600, '#f2f0e8'); T(o.t || '', 340, 32, 400, '#d5d4ce'); }
    if (nom === 'compteur') { x.textAlign = 'left'; x.font = '600 44px Barlow'; x.fillText(o.t, 60, 90); x.textAlign = 'center'; }
    this.t.needsUpdate = true;
  }
}
