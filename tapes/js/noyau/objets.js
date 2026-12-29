// Paquet d'objets importés (res/objets.bin) : géométries prêtes à poser ou à greffer dans un décor.
import * as THREE from 'three';
let J, B; const cache = new Map();
export async function chargeObjets(base = 'res/') { if (J) return; [J, B] = await Promise.all([fetch(base + 'objets.json').then(r => r.json()), fetch(base + 'objets.bin').then(r => r.arrayBuffer())]); }
export function objet(nom, verre = false) {
  const k = nom + (verre ? '#v' : ''); if (cache.has(k)) return cache.get(k); const o = verre ? J[nom]?.verre : J[nom]; if (!o) throw new Error('objet absent : ' + k);
  const g = new THREE.BufferGeometry(), f = (a, T, n, norme) => new THREE.BufferAttribute(new T(B, a[0], a[1] / T.BYTES_PER_ELEMENT), n, norme); g.setAttribute('position', f(o.v, Float32Array, 3)); g.setAttribute('normal', f(o.nr, Int8Array, 4, true)); g.setAttribute('uv', f(o.uv, Float32Array, 2)); g.setAttribute('couleur', f(o.c, Uint8Array, 4, true)); g.setAttribute('mat4x', f(o.x, Uint8Array, 4, false)); g.setIndex(f(o.f, o.g32 ? Uint32Array : Uint16Array, 1)); g.boundingBox = new THREE.Box3(new THREE.Vector3(...o.b[0]), new THREE.Vector3(...o.b[1])); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere()); cache.set(k, g); return g;
}
export const nomsObjets = () => Object.keys(J);
