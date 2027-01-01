// Les mains de celui que l'on joue, vues de ses yeux : peau, manche, griffes ou gants. Simples et nettes, comme les modèles.
import * as THREE from 'three';
import { Forme } from './geo.js';
import { papier } from './papier.js';
export function mains({ peau = '#e8d8cc', manche = '#3a3846', bord = '#2b2935', griffe = null, large = 1 } = {}) {
  const une = s => {
    const f = new Forme(); f.boule([0, 0, 0], [.040, .019, .048], 'uni', peau, { n: 14 }); for (let i = 0; i < 4; i++) { const x = (-.028 + i * .0185) * s, l = [.036, .044, .042, .032][i]; f.tube([[x, .002, -.036], [x * 1.08, .004, -.044 - l * .6], [x * 1.12, -.006, -.046 - l * 1.1], [x * 1.12, -.020, -.046 - l * 1.45]], [.0100, .0095, .0085, .0060], 'uni', peau, { n: 8 }); if (griffe) f.cyl([x * 1.12, -.018, -.044 - l * 1.42], [x * 1.14, -.036, -.050 - l * 1.9], .006, .0008, 'uni', griffe, { n: 6 }); }
    f.tube([[-s * .030, -.002, .006], [-s * .052, -.004, -.018], [-s * .052, -.012, -.046]], [.0125, .0110, .0070], 'uni', peau, { n: 8 }); f.tube([[0, -.002, .034], [0, -.006, .075]], [.026, .026], 'uni', peau, { n: 12 }); f.tube([[0, -.005, .066], [0, -.008, .084]], [.037 * large, .039 * large], 'tissu', bord, { n: 14 }); f.tube([[0, -.008, .080], [s * .012, -.03, .20], [s * .05, -.10, .44]], [.036 * large, .050 * large, .066 * large], 'tissu', manche, { n: 14 });
    const m = f.mesh(papier({ garde: 1 })); m.material.u.uDevant.value = 1; m.userData.sansOmbre = 1; m.frustumCulled = false; return m;
  }; return { D: une(1), G: une(-1) };
}
// ce qu'une main peut tenir, à accrocher dessus
export function tenu(dessin, o = {}) { const f = new Forme(); dessin(f); const m = f.mesh(papier({ garde: 1, ...o })); m.material.u.uDevant.value = 1; m.userData.sansOmbre = 1; m.frustumCulled = false; return m; }
// une feuille que l'on lit
export function page(o) { const c = document.createElement('canvas'); c.width = 640; c.height = 820; const x = c.getContext('2d'); x.fillStyle = o.fond || '#efe6cf'; x.fillRect(0, 0, 640, 820); if (!o.uni) { x.strokeStyle = 'rgba(90,110,150,.25)'; for (let y = 170; y < 790; y += 62) { x.beginPath(); x.moveTo(40, y); x.lineTo(600, y); x.stroke(); } } x.fillStyle = o.encre || '#2b2740'; x.textAlign = 'left'; x.font = '700 42px Kalam'; x.fillText(o.titre, 48, 96, 545); x.font = '400 40px Kalam'; o.l.forEach((l, i) => x.fillText(l, 56, 160 + i * 62, 535)); return c; }
