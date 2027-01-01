// Ce que l'on tient et ce que l'on lit. On ne voit jamais ses propres mains : seulement l'objet, quand il y en a un.
import * as THREE from 'three';
import { Forme } from './geo.js';
import { papier } from './papier.js';
// deux repères vides, à droite et à gauche : les objets tenus les suivent
export function mains() { return { D: new THREE.Group(), G: new THREE.Group() }; }
// ce qu'une main peut tenir, à accrocher dessus
export function tenu(dessin, o = {}) { const f = new Forme(); dessin(f); const m = f.mesh(papier({ garde: 1, ...o })); m.material.u.uDevant.value = 1; m.userData.sansOmbre = 1; m.frustumCulled = false; return m; }
// une feuille que l'on lit
export function page(o) { const c = document.createElement('canvas'); c.width = 640; c.height = 820; const x = c.getContext('2d'); x.fillStyle = o.fond || '#efe6cf'; x.fillRect(0, 0, 640, 820); if (!o.uni) { x.strokeStyle = 'rgba(90,110,150,.25)'; for (let y = 170; y < 790; y += 62) { x.beginPath(); x.moveTo(40, y); x.lineTo(600, y); x.stroke(); } } x.fillStyle = o.encre || '#2b2740'; x.textAlign = 'left'; x.font = '700 42px Kalam'; x.fillText(o.titre, 48, 96, 545); x.font = '400 40px Kalam'; o.l.forEach((l, i) => x.fillText(l, 56, 160 + i * 62, 535)); return c; }
