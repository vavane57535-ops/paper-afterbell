// Le paquet de l'école : res/ecole.* (léger, partagé avec l'introduction) et res/bal.* (tous les autres meubles). Uniquement des objets : les murs sont construits par coque.js.
import * as THREE from 'three';
import { papier } from '../../noyau/papier.js';
const V = THREE.Vector3, DEG = Math.PI / 180, O = {}, planches = {}, matieres = {};
let poses = null, atlas = null, verres = {}, attente = {};
const json = u => fetch(u).then(r => r.json()), bin = u => fetch(u).then(r => r.arrayBuffer());

// charge le premier paquet, et le second si on le demande ; peut être rappelé
export async function chargeEcole(base = 'res/', { tout = true } = {}) {
  const un = attente.un ||= Promise.all([json(base + 'ecole.json'), bin(base + 'ecole.bin'), json(base + 'ecole_poses.json'), new THREE.ImageLoader().loadAsync(base + 'ecole_affiches.webp')]).then(([j, b, p, i]) => { for (const n in j.objets) O[n] ||= { g: j.objets[n], b }; poses = p; atlas = j.atlas; planches.image = i; }).catch(e => { attente.un = null; throw e; });
  const deux = tout ? attente.deux ||= Promise.all([json(base + 'bal.json'), bin(base + 'bal.bin')]).then(([j, b]) => { for (const n in j.objets) O[n] ||= { g: j.objets[n], b }; for (const n in j.verres) verres[n] = { g: j.verres[n], b }; for (const n in j.objets) if (j.objets[n].verre) verres[n] = { g: j.objets[n].verre, b }; }).catch(e => { attente.deux = null; throw e; }) : null;
  await Promise.all([un, deux]);
}
export const existe = n => !!O[n], posesDe = piece => poses[piece] || [], tailleDe = n => O[n].g.b, formeDe = n => lis(O[n]), aVerre = n => !!verres[n], nomsEcole = () => Object.keys(O);
// planche des affiches : en couleurs, ou passée (gris, seuls les rouges francs restent)
function planche(gris) {
  const k = gris ? 'gris' : 'couleur'; if (planches[k]) return planches[k]; const i = planches.image, c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(i, 0, 0);
  if (gris) { const d = x.getImageData(0, 0, c.width, c.height), D = d.data; for (let k = 0; k < D.length; k += 4) { const r = D[k], g = D[k + 1], v = D[k + 2]; if (r - Math.max(g, v) > 70) { D[k] = r * .82; D[k + 1] = g * .7; D[k + 2] = v * .7; continue; } const l = r * .3 + g * .55 + v * .15; D[k] = (l + (r - l) * .30) * .92; D[k + 1] = (l + (g - l) * .30) * .88; D[k + 2] = (l + (v - l) * .30) * .78; } x.putImageData(d, 0, 0); }
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 8; return planches[k] = t;
}
export const matImage = gris => matieres[gris ? 'g' : 'c'] ||= papier({ image: planche(gris), garde: gris ? 0 : .8 }), matObjet = () => matieres.o ||= papier();
const lus = new Map(), lis = e => { let r = lus.get(e.g); if (!r) { const { g, b } = e; lus.set(g, r = { v: new Float32Array(b, g.v[0], g.v[1] / 4), n: new Int8Array(b, g.nr[0], g.nr[1]), u: new Float32Array(b, g.uv[0], g.uv[1] / 4), c: new Uint8Array(b, g.c[0], g.c[1]), x: new Uint8Array(b, g.x[0], g.x[1]), f: new (g.g32 ? Uint32Array : Uint16Array)(b, g.f[0], g.f[1] / (g.g32 ? 4 : 2)) }); } return r; };
export const place = (p, r = 0, e = 1) => { const a = Array.isArray(r) ? r : [0, r, 0]; return new THREE.Matrix4().compose(new V(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(a[0] * DEG, a[1] * DEG, a[2] * DEG, 'YXZ')), Array.isArray(e) ? new V(...e) : new V(e, e, e)); };
const teinte = c => { if (!c || Array.isArray(c)) return c; const k = new THREE.Color().setStyle(c, THREE.LinearSRGBColorSpace); return [k.r, k.g, k.b]; };

// Un tas : beaucoup d'objets réunis en un seul maillage, plus un pour les images de la planche. gris : la planche passée.
export class Tas {
  constructor(gris = false) { this.L = []; this.gris = gris; this.ton = null; }
  // angles en degrés [x, y, z] ou un seul lacet ; e échelle ; t teinte
  pose(nom, p, r, e, t) { const g = O[nom]; if (!g) throw new Error('objet absent : ' + nom); this.L.push([lis(g), place(p, r, e), teinte(t)]); return this; }
  met(nom, m, t, verre) { this.L.push([lis(verre ? verres[nom] : O[nom]), m, t]); return this; }
  forme(f) { const nn = new Int8Array(f.n * 4); f.soigne(); for (let i = 0; i < f.n; i++) for (let k = 0; k < 3; k++) nn[i * 4 + k] = Math.max(-127, Math.min(127, f.N[i * 3 + k] * 127)); this.L.push([{ v: f.P, n: nn, u: f.U, c: f.K, x: f.X, f: f.F }, null, null]); return this; }
  // image de la planche, face vers +z du repère ; roulis en degrés
  image(nom, p, r, l, h, roulis = 0) { const [x, y, w, k] = atlas[nom], a = l / 2, b = h / 2; this.L.push([{ v: [-a, -b, 0, a, -b, 0, a, b, 0, -a, b, 0], n: [0, 0, 127, 0, 0, 0, 127, 0, 0, 0, 127, 0, 0, 0, 127, 0], u: [x, y + k, x + w, y + k, x + w, y, x, y], c: new Array(16).fill(255), x: [250, 0, 0, 0, 250, 0, 0, 0, 250, 0, 0, 0, 250, 0, 0, 0], f: [0, 1, 2, 0, 2, 3] }, place(p, Array.isArray(r) ? r : [0, r, roulis])]); return this; }
  mailles(G, M = matObjet()) {
    let nv = 0, nf = 0; for (const [g] of this.L) { nv += g.v.length / 3; nf += g.f.length; } const P = new Float32Array(nv * 3), N = new Int8Array(nv * 4), U = new Float32Array(nv * 2), C = new Uint8Array(nv * 4), X = new Uint8Array(nv * 4), F = new Uint32Array(nf), I = []; let k = 0, q = 0; const v = new V(), nm = new THREE.Matrix3();
    for (const [g, m, t] of this.L) { const n = g.v.length / 3, neg = m && m.determinant() < 0; if (m) nm.getNormalMatrix(m);
      for (let i = 0; i < n; i++) { const a = i * 3, b = i * 4, o = k + i; v.set(g.v[a], g.v[a + 1], g.v[a + 2]); if (m) v.applyMatrix4(m); P[o * 3] = v.x; P[o * 3 + 1] = v.y; P[o * 3 + 2] = v.z; v.set(g.n[b], g.n[b + 1], g.n[b + 2]); if (m) v.applyMatrix3(nm); if (v.lengthSq() < 1e-9) v.set(0, 1, 0); v.normalize(); N[o * 4] = v.x * 127; N[o * 4 + 1] = v.y * 127; N[o * 4 + 2] = v.z * 127; U[o * 2] = g.u[i * 2]; U[o * 2 + 1] = g.u[i * 2 + 1]; for (let j = 0; j < 3; j++) C[o * 4 + j] = Math.max(0, Math.min(255, g.c[b + j] * (t ? t[j] : 1))); C[o * 4 + 3] = 255; X[o * 4] = g.x[b] >= 250 ? 0 : g.x[b]; X[o * 4 + 1] = g.x[b + 1]; X[o * 4 + 2] = g.x[b + 2]; }
      for (let i = 0; i < g.f.length; i += 3) { const a = g.f[i], b = g.f[i + 1], c = g.f[i + 2], T = neg ? [a, c, b] : [a, b, c]; if (g.x[a * 4] >= 250) I.push(...T.map(z => z + k)); else for (const z of T) F[q++] = z + k; } k += n; }
    const A = { position: new THREE.BufferAttribute(P, 3), normal: new THREE.BufferAttribute(N, 4, true), uv: new THREE.BufferAttribute(U, 2), couleur: new THREE.BufferAttribute(C, 4, true), mat4x: new THREE.BufferAttribute(X, 4, false) }, R = [];
    for (const [ix, mt] of [[F.slice(0, q), M], [I, I.length ? matImage(this.gris) : null]]) { if (!ix.length) continue; const g = new THREE.BufferGeometry(); for (const n in A) g.setAttribute(n, A[n]); g.setIndex(new THREE.BufferAttribute(new Uint32Array(ix), 1)); g.computeBoundingBox(); g.computeBoundingSphere(); const o = new THREE.Mesh(g, mt); if (ix === I) o.userData.sansOmbre = 1; G?.add(o); R.push(o); } this.L.length = 0; return R;
  }
}
export const maille = (nom, M = matObjet(), gris = false) => new Tas(gris).pose(nom, [0, 0, 0]).mailles(null, M)[0];
