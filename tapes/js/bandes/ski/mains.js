// Ce que Shoda tient : l'étoile de Simon, la hachette, le mot, les boules de Simon. On ne voit pas ses mains.
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { hachette } from './jets.js';
import { papier } from '../../noyau/papier.js';
const devant = (...L) => { for (const o of L) { o.material.u.uDevant.value = 1; o.userData.sansOmbre = 1; } return L; };
// l'étoile à quatre branches de la veste de Simon
function branches(f, R = .062) { for (let i = 0; i < 4; i++) { const a = Math.PI / 4 + i * Math.PI / 2, c = Math.cos(a), s = Math.sin(a), k = i > 1 ? .82 : 1.12, p = [c * R * k, s * R * k, 0], u = [-s * .017, c * .017], m = [c * R * .42, s * R * .42]; for (const z of [.006, -.006]) f.quad([0, 0, z], [m[0] + u[0], m[1] + u[1], 0], p, [m[0] - u[0], m[1] - u[1], 0], 'uni', '#ffffff', { lueur: 1 }); } f.boule([0, 0, 0], [.013, .013, .010], 'uni', '#c9bfff', { n: 10, lueur: 1 }); }
export function etoile() {
  const g = new THREE.Group(), h = new Forme(); branches(h); const v = h.mesh(papier({ garde: 1 })); v.position.set(-.030, .086, -.012); v.rotation.set(-.12, .28, .10); v.material.side = THREE.DoubleSide; devant(v); g.add(v); g.userData.v = v; g.visible = false; return g;
}
export function mainGauche() { const g = new THREE.Group(); g.visible = false; return g; }
export function hachetteMain() { const f = new Forme(); hachette(f); const m = f.mesh(papier({ garde: 1 })); devant(m); m.scale.setScalar(.72); m.visible = false; return m; }
// la boule qui éblouit
export function boule() { const f = new Forme(); f.boule([0, 0, 0], [.034, .034, .034], 'plastique', '#2f7fc4', { n: 14 }); f.tour([0, -.004, 0], [[.0355, 0], [.0355, .008]], 'plastique', '#f1ecd8', { n: 14 }); f.cyl([0, .03, 0], [0, .044, 0], .010, .008, 'metal', '#d9c14a', { n: 8 }); const m = f.mesh(papier({ garde: 1 })); m.userData.sansOmbre = 1; m.visible = false; return m; }
// le mot : une page pliée en deux ; « moitie » : ce qu'il en reste quand elle l'a déchiré
export function feuillet(moitie = false) { const f = new Forme(); if (!moitie) f.quad([-.10, -.07, .012], [0, -.07, 0], [0, .07, 0], [-.10, .07, .012], 'uni', '#f2ead2'); f.quad([0, -.07, 0], [.10, -.07, .012], [.10, .07, .012], [moitie ? .022 : 0, .07, 0], 'uni', '#fbf4df'); if (moitie) f.quad([0, -.07, 0], [.022, .07, 0], [-.012, .01, .002], [-.004, -.03, .002], 'uni', '#f2ead2'); for (let i = 0; i < 4; i++) f.boite([moitie || i % 2 ? .05 : -.05, .045 - i * .026, .0085], [.075, .004, .001], 'uni', '#3a3450', { b: 0 }); const m = f.mesh(papier({ garde: 1 })); m.userData.sansOmbre = 1; m.visible = false; return m; }
// une feuille que l'on lit
export function page(o) { const c = document.createElement('canvas'); c.width = 640; c.height = 820; const x = c.getContext('2d'); if (o.coupe) { x.beginPath(); x.moveTo(300, 0); for (let i = 0; i <= 16; i++) x.lineTo(290 + (i % 2 ? 34 : -12) + Math.sin(i * 2.1) * 16, i * 51.25); x.lineTo(640, 820); x.lineTo(640, 0); x.closePath(); x.clip(); } x.fillStyle = '#efe6cf'; x.fillRect(0, 0, 640, 820); x.strokeStyle = 'rgba(90,110,150,.25)'; for (let y = 170; y < 790; y += 62) { x.beginPath(); x.moveTo(40, y); x.lineTo(600, y); x.stroke(); } x.fillStyle = '#2b2740'; x.textAlign = 'left'; x.font = '700 42px Kalam'; if (!o.coupe) x.fillText(o.titre, 48, 96, 545); x.font = '400 40px Kalam'; o.l.forEach((l, i) => x.fillText(l, 56, 160 + i * 62, 535)); return c; }
