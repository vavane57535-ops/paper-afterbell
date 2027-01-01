// La même forêt sous la neige : tout ce qui regarde le ciel blanchit, le sol entier devient de la neige, et il en tombe.
import * as THREE from 'three';
import { MATS } from '../../noyau/papier.js';
import { poudre, bruit, lim } from '../../noyau/decor.js';
const NEIGE = MATS.indexOf('neige'), TERRE = new Set(['sol_terre', 'sol_herbe', 'herbe', 'terre'].map(n => MATS.indexOf(n)));
export function enneige(racine, o = {}) {
  const vus = new Set(), P = new THREE.Vector3(); racine.updateMatrixWorld(true); racine.traverse(m => {
    if (!m.isMesh || !m.geometry?.attributes.couleur || o.sauf?.(m)) return; if (m.isInstancedMesh) m.geometry = m.geometry.clone(); const g = m.geometry; if (vus.has(g)) return; vus.add(g); const p = g.attributes.position, n = g.attributes.normal, c = g.attributes.couleur, x = g.attributes.mat4x; if (!n || !x) return;
    for (let i = 0; i < p.count; i++) { const sol = TERRE.has(x.getX(i)); P.fromBufferAttribute(p, i); const b = bruit(P.x * .6 + 3, P.z * .6, 5), y = n.getY(i), k = sol ? .86 + .14 * b : lim((y - .30 - .25 * b) * 2.6); if (k <= 0) continue; const v = .80 + .20 * b; c.setXYZ(i, c.getX(i) * (1 - k) + .78 * v * k, c.getY(i) * (1 - k) + .83 * v * k, c.getZ(i) * (1 - k) + .95 * v * k); if (sol) x.setX(i, NEIGE); } c.needsUpdate = x.needsUpdate = true;
  });
}
export const flocons = () => poudre({ n: 2200, taille: 20, chute: [.35, -1.05, .12], col: '#dbe6ff', r: .013, agite: .5, fort: .85, bas: -.1 });
