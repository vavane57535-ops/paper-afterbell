// Construit la maison à partir du plan : murs percés, cadres, vitres, sols, plafond, meubles fixes, et leurs obstacles.
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { objet } from '../../noyau/objets.js';
import { papier, verre, feuille } from '../../noyau/papier.js';
import { Porte } from '../../noyau/porte.js';
import { H, SOL, PIECES, MURS, PORTES, FENETRES, SOLS, COMMODE } from './plan.js';

const E_EXT = .2, E_INT = .12, C = { mur: '#cbc8bf', murC: '#c3c6c4', bard: '#7e7f80', plinthe: '#8b867c', cadre: '#a39e93', poutre: '#6d675d', bois: '#8c857a', sombre: '#45434a', noir: '#2b2a30', clair: '#d8d4c9', chaud: '#c79a62' };

function murs(f, espace) {
  for (const m of MURS) {
    const e = m.ext ? E_EXT : E_INT, T = [...m.t].sort((a, b) => a.a - b.a), R = []; let u = m.a; for (const t of T) { if (t.a > u) R.push([u, t.a, 0, H]); if (t.y0 > 0) R.push([t.a, t.b, 0, t.y0]); if (t.y1 < H) R.push([t.a, t.b, t.y1, H]); u = t.b; } if (u < m.b) R.push([u, m.b, 0, H]);
    const met = (a, b, y0, y1, d, ep, mat, col) => { const c = (a + b) / 2, l = b - a, y = (y0 + y1) / 2, h = y1 - y0; m.ax === 'x' ? f.boite([c, y, m.p + d], [l, h, ep], mat, col, { b: .004, fil: 0 }) : f.boite([m.p + d, y, c], [ep, h, l], mat, col, { b: .004, fil: 2 }); };
    for (const [a, b, y0, y1] of R) {
      if (m.ext) { met(a, b, y0, y1, -m.ext * e * .27, e * .46, 'platre', C.mur); met(a, b, y0 === 0 ? SOL : y0, y1, m.ext * e * .24, e * .52, 'beton', '#5a5a5c'); } else met(a, b, y0, y1, 0, e, 'platre', C.mur);
      const c = (a + b) / 2, l = (b - a) / 2, y = (y0 + y1) / 2, h = (y1 - y0) / 2; espace.boite(m.ax === 'x' ? { c: [c, y, m.p], h: [l, h, e / 2], son: 'mur' } : { c: [m.p, y, c], h: [e / 2, h, l], son: 'mur' });
      if (y0 === 0) for (const s of m.ext ? [-m.ext] : [-1, 1]) met(a, b, 0, .11, s * (e / 2 + .008), .018, 'bois', C.plinthe);
      if (m.ext) for (let y = Math.max(y0, SOL) + .1; y < y1; y += .19) met(a, b, y, Math.min(y1, y + .172), m.ext * (e / 2 + .012), .022, 'bois', (y * 100 | 0) % 3 ? C.bard : '#757678'); // bardage : lames épaisses, on l'entend quand une main passe dessus
    }
    for (const t of m.t) { // encadrements
      const l = t.b - t.a, ep = e + .05, b = .07, c = (t.a + t.b) / 2, q = (cu, y, lu, h) => m.ax === 'x' ? f.boite([cu, y, m.p], [lu, h, ep], 'bois', C.cadre, { fil: h > lu ? 1 : 0 }) : f.boite([m.p, y, cu], [ep, h, lu], 'bois', C.cadre, { fil: h > lu ? 1 : 2 });
      q(t.a - b / 2 + .012, (t.y0 + t.y1) / 2, b, t.y1 - t.y0 + .02); q(t.b + b / 2 - .012, (t.y0 + t.y1) / 2, b, t.y1 - t.y0 + .02); q(c, t.y1 + b / 2 - .012, l + b * 2, b); if (t.y0 > 0) { m.ax === 'x' ? f.boite([c, t.y0 - .02, m.p], [l + .22, .045, ep + .10], 'bois', C.cadre, { fil: 0 }) : f.boite([m.p, t.y0 - .02, c], [ep + .10, .045, l + .22], 'bois', C.cadre, { fil: 2 }); }
    }
  }
}
function sols(f) {
  f.boite([0, -.04, 0], [12, .08, 9], 'parquet', '#8e867a', { b: 0 }); f.boite([-.5, .002, -2.8], [4.08, .012, 3.4], 'carrelage', '#b9b8b2', { b: 0 }); f.boite([3.8, .002, -3], [4.28, .012, 2.88], 'carrelage', '#a5a6a6', { b: 0 });
  f.boite([0, H + .04, 0], [12, .08, 9], 'platre', '#b7b4ab', { b: 0 }); for (const x of [-5.1, -3.9, -1.5, -.1, 1.0]) f.boite([x, H - .07, 1.7], [.14, .15, 5.4], 'bois', C.poutre, { fil: 2 }); for (const x of [-1.6, .6]) f.boite([x, H - .07, -2.8], [.14, .15, 3.2], 'bois', C.poutre, { fil: 2 }); f.boite([-.5, H - .11, -1.1], [4.08, .22, .18], 'bois', C.poutre, { fil: 0 });
}
function toit(f) { // deux pans épais, débord et bandes de rive
  const L = 13.2, d = 5.5, y0 = H + .02, y1 = H + 2.05, a = Math.atan2(y1 - y0, d), l = Math.hypot(d, y1 - y0); for (const s of [-1, 1]) { f.la([0, (y0 + y1) / 2, s * d / 2], [s * a * 180 / Math.PI, 0, 0], g => { g.boite([0, 0, 0], [L, .12, l + .1], 'tuile', '#515158', { b: .01 }); for (let i = 0; i < 9; i++) g.boite([0, .07, -l / 2 + (i + .5) * l / 9], [L, .035, l / 9 - .03], 'tuile', i % 2 ? '#4a4a51' : '#56565d', { b: .008, r: [-s * -1.6, 0, 0] }); }); f.cyl([-L / 2, H - .02, s * (d + .05)], [L / 2, H - .02, s * (d + .05)], .055, .055, 'metal', '#3d3d42', { n: 8 }); }
  for (const s of [-1, 1]) { f.brut([[s * 6.05, H, -4.6], [s * 6.05, H, 4.6], [s * 6.05, y1 - .18, 0]], [[s, 0, 0], [s, 0, 0], [s, 0, 0]], [[-4.6, 0], [4.6, 0], [0, 1.9]], s > 0 ? [[0, 2, 1]] : [[0, 1, 2]], 'bois', '#67676a'); } f.boite([-2.6, H + 2.3, -.8], [.6, 1.1, .6], 'brique', '#57555a');
}
// meubles fixes ; pose(nom, x, z, angle, obstacle [l, h, p]) ajoute l'objet et sa boîte
function meubles(f, espace) {
  const pose = (n, x, z, r = 0, o = {}) => { f.la([x, o.y || 0, z], [0, r, 0], o.e || 1, g => g.greffe(objet(n), { teinte: o.t })); if (o.b) { const [l, h, p, y = 0] = o.b; espace.boite({ c: [x, (o.y || 0) + y + h / 2, z], h: [l / 2, h / 2, p / 2], r: r * Math.PI / 180, vue: h > 1.2 || !!o.vue, son: 'meuble', nom: n }); } };
  // cuisine : plan de travail et évier sous la grande fenêtre
  const x0 = -1.76, x1 = .77, z = -4.09, p = .62, y = .90; f.boite([(x0 + x1) / 2, .45, z], [x1 - x0, .74, p - .06], 'bois', '#8d9190', { fil: 1 }); f.boite([(x0 + x1) / 2, .05, z - .03], [x1 - x0, .1, p - .14], 'uni', C.noir); f.boite([(x0 - 1.0) / 2 - .02, y - .02, z + .01], [-1.0 - x0 + .02, .05, p + .02], 'pierre', '#5e5d62'); f.boite([(x1 + .0) / 2, y - .02, z + .01], [x1 + .0, .05, p + .02], 'pierre', '#5e5d62'); f.boite([-.5, y - .02, z + .28], [1.02, .05, .07], 'pierre', '#5e5d62'); f.boite([-.5, y - .02, z - .27], [1.02, .05, .09], 'pierre', '#5e5d62');
  f.boite([-.5, y - .17, z], [1.0, .02, .5], 'metal', '#8f9294'); for (const s of [-1, 1]) f.boite([-.5 + s * .49, y - .09, z], [.02, .18, .5], 'metal', '#9b9ea0'); for (const s of [-1, 1]) f.boite([-.5, y - .09, z + s * .24], [1.0, .18, .02], 'metal', '#9b9ea0'); f.tube([[-.5, y, z - .25], [-.5, y + .26, z - .25], [-.5, y + .33, z - .19], [-.5, y + .33, z - .08], [-.5, y + .27, z - .04]], .016, 'metal', '#a9acad', { n: 8 }); for (const s of [-1, 1]) f.cyl([-.5 + s * .12, y, z - .25], [-.5 + s * .12, y + .06, z - .25], .022, .018, 'metal', '#8f9294', { n: 8 });
  for (let i = 0; i < 4; i++) { const w = (x1 - x0) / 4, c = x0 + w * (i + .5); f.boite([c, .47, z + p / 2 - .02], [w - .03, .66, .025], 'bois', '#a4a7a4', { fil: 1 }); f.cyl([c + (i % 2 ? -1 : 1) * (w / 2 - .06), .62, z + p / 2 + .02], [c + (i % 2 ? -1 : 1) * (w / 2 - .06), .74, z + p / 2 + .02], .009, .009, 'metal', '#55545a', { n: 6 }); }
  espace.boite({ c: [(x0 + x1) / 2, .45, z], h: [(x1 - x0) / 2, .46, p / 2], vue: false, son: 'meuble' }); pose('cuisiniere', 1.10, -4.10, 0, { b: [.64, .93, .66] }); f.boite([-.5, 1.5 + .82, -4.36], [0.01, .01, .01], 'uni', C.noir); pose('poubelle', 1.36, -3.55, 0, { b: [.34, .48, .34] });
  f.boite([1.12, 1.78, -4.24], [.62, .5, .34], 'bois', '#9a9d9b', { fil: 1 }); f.boite([1.12, 1.78, -4.06], [.58, .46, .02], 'bois', '#a9aca9', { fil: 1 }); espace.boite({ c: [1.12, 1.78, -4.24], h: [.31, .25, .18], son: 'meuble' }); // meuble haut
  f.boite([1.12, 1.28, -4.38], [.8, .42, .012], 'faience', '#b9bbb8'); f.boite([-2.12, 2.2, -4.2], [.7, .3, .4], 'bois', '#9a9d9b', { fil: 0 });
  // table et chaises
  pose('table', -.65, .75, 0, { b: [1.6, .77, .85] }); pose('chaise', -.95, 1.42, 180, { b: [.44, .9, .46] }); pose('chaise', -1.72, .78, 90, { b: [.44, .9, .46] }); 
  // séjour
  pose('commode', COMMODE.x, COMMODE.z, -90, { b: [1.07, .82, .54] }); pose('pile_livres', 1.3, .22, -80, { y: .82 }); pose('plante', -2.15, 4.02, 20, { b: [.4, .7, .4], e: .85 });
  f.boite([-4.3, .008, 2.6], [2.4, .016, 2.6], 'moquette', '#77727a', { b: .004 }); f.boite([-4.3, .012, 2.6], [2.1, .016, 2.3], 'moquette', '#8f8a90', { b: .004 }); pose('canape', -2.95, 2.55, -90, { b: [2.04, .8, .88] }); pose('table_basse', -4.25, 2.55, 90, { b: [1.3, .46, .7] }); pose('meuble_tele', -5.58, 2.55, 90, { b: [1.5, .44, .44] }); pose('fauteuil', -5.1, .1, 35, { b: [.85, .95, .8] }); pose('etagere', -3.12, -.88, 0, { b: [1.0, 2.0, .3], e: [.84, 1, 1] }); pose('radiateur', -4.3, 4.33, 180, { y: .12 }); pose('miroir', -.9, 4.385, 180, { y: 1.15 });
  f.boite([-1.05, 1.62, 4.372], [.34, .09, .02], 'bois', C.bois, { fil: 0 }); for (const i of [-1, 0, 1]) f.cyl([-1.05 + i * .1, 1.6, 4.36], [-1.05 + i * .1, 1.61, 4.32], .006, .006, 'metal', C.noir, { n: 6 });
  // bureau
  pose('etagere', -5.2, -1.34, 180, { b: [1.2, 2.0, .3] }); pose('tabouret', -4.4, -3.1, 10, { b: [.36, .7, .36], e: [1, .7, 1] }); pose('carton', -3.0, -4.1, 12, { b: [.45, .36, .36] }); pose('carton', -3.02, -4.13, -8, { y: .36, e: .85 }); f.boite([-4.3, .008, -2.7], [1.9, .014, 1.3], 'moquette', '#5f5d66', { b: .004 });
  // buanderie : lave-linge, bac, étagère, bottes
  f.boite([2.15, .43, -4.08], [.6, .86, .6], 'metal_peint', '#c2c4c3', { b: .02 }); f.cyl([2.15, .45, -3.785], [2.15, .45, -3.76], .20, .20, 'metal', '#6c6e72', { n: 22 }); f.cyl([2.15, .45, -3.77], [2.15, .45, -3.745], .15, .13, 'uni', '#23232a', { n: 22 }); f.boite([2.15, .77, -3.775], [.52, .1, .02], 'plastique', '#8f9294'); espace.boite({ c: [2.15, .43, -4.08], h: [.3, .43, .3], vue: false, son: 'meuble' });
  f.boite([2.95, .82, -4.12], [.72, .34, .5], 'faience', '#c4c5c1', { b: .03, sauf: ['y+'] }); f.boite([2.95, .86, -4.12], [.6, .22, .38], 'faience', '#8a8c8b', { b: .02, sauf: ['y+'] }); f.boite([2.95, .32, -4.2], [.3, .64, .24], 'faience', '#b2b3b0'); espace.boite({ c: [2.95, .5, -4.12], h: [.36, .5, .25], vue: false, son: 'meuble' }); pose('etagere', 5.1, -4.2, 0, { b: [1.0, 1.9, .3], e: [.85, .95, 1] }); pose('caisse', 5.45, -1.95, 6, { b: [.6, .56, .6], e: .8 }); pose('jerrycan', 5.0, -1.72, 30);
  for (const [x, z, r] of [[5.72, -2.12, 8], [5.72, -1.86, -14]]) f.la([x, 0, z], [0, r, 0], g => { g.boite([0, .04, .05], [.1, .08, .28], 'plastique', C.noir, { b: .02 }); g.cyl([0, .06, -.03], [0, .36, -.03], .055, .062, 'plastique', '#33323a', { n: 10 }); });
  // couloir : portemanteau au fond ; placard : manteaux et cartons
  f.boite([2.28, 1.68, 4.37], [1.0, .1, .025], 'bois', C.bois, { fil: 0 }); for (const [x, c, l] of [[1.98, '#4b4a52', .95], [2.28, '#6a675f', .8], [2.58, '#39383f', 1.05]]) manteau(f, x, 1.66, 4.27, 0, c, l);
  f.cyl([4.3, 1.78, -.7], [5.88, 1.78, -.7], .016, .016, 'metal', '#6c6a68', { n: 8 }); for (let i = 0; i < 5; i++) manteau(f, 4.45 + i * .27, 1.76, -.7, 90 + (i * 37 % 30 - 15), ['#3c3b43', '#5d5a55', '#4a4d52', '#706c64', '#34333b'][i], .9 + (i % 3) * .14); f.boite([4.45, 2.05, -.7], [2.9, .03, 1.3], 'bois', C.bois, { fil: 0 }); espace.boite({ c: [5.35, 1, -.7], h: [.55, 1, .75], son: 'meuble' }); pose('carton', 4.52, -.14, 5, { b: [.45, .34, .3] }); pose('carton', 5.2, -.9, 80);
  // chambre
  pose('lit', 5.3, 3.35, 180, { b: [1.0, .3, 2.0, .3] }); pose('table_nuit', 4.45, 4.15, 180, { b: [.46, .54, .41] }); pose('commode', 3.3, .62, 90, { b: [1.0, .82, .5], e: [.95, 1, 1] }); pose('rideau', 5.86, 1.35, -90, { e: [.36, .82, .8], y: .3 }); pose('rideau', 5.86, 2.76, -90, { e: [.36, .82, .8], y: .3 }); pose('rideau', -5.86, -3.76, 90, { e: [.36, .82, .8], y: .3 }); pose('rideau', -5.86, -2.34, 90, { e: [.36, .82, .8], y: .3 }); pose('cadre', 4.4, .185, 0, { y: 1.45 });
}
function manteau(f, x, y, z, r, c, l) { f.la([x, y, z], [0, r, 0], g => { const n = 9, P = []; for (let i = 0; i <= n; i++) { const t = i / n, w = .19 + .07 * t; P.push([w, -l * t, .055 + .05 * t]); } const V = [], N = [], U = [], F = []; for (let i = 0; i <= n; i++) for (let k = 0; k <= 12; k++) { const a = k / 12 * Math.PI * 2, [w, yy, d] = P[i], pl = 1 + .10 * Math.sin(a * 5 + x * 7) * (i / n); V.push([Math.cos(a) * w * pl, yy - (Math.abs(Math.cos(a)) * .09 * (1 - i / n)), Math.sin(a) * d * pl]); N.push([Math.cos(a) * .5, .1, Math.sin(a)]); U.push([a * .2, yy]); } for (let i = 0; i < n; i++) for (let k = 0; k < 12; k++) { const p = i * 13 + k, q = p + 13; F.push([p, q + 1, p + 1], [p, q, q + 1]); } g.brut(V, N, U, F, 'tissu', c); for (const s of [-1, 1]) g.tube([[s * .16, -.07, 0], [s * .25, -.3, .02], [s * .27, -l * .62, .03]], [.055, .055, .048], 'tissu', c, { n: 8 }); g.tube([[0, .05, 0], [0, .02, 0], [0, -.03, 0]], .006, 'metal', '#77736d', { n: 5 }); }); }

export function construit(scene, espace) {
  const mat = papier(), f = new Forme(), portes = {}, fenetres = {}, g = new THREE.Group(); scene.add(g); for (const p of PIECES) espace.pieces.push(p); for (const s of SOLS) espace.sols.push(s);
  murs(f, espace); sols(f); toit(f); const gros = f.mesh(mat); g.add(gros); const fm = new Forme(); meubles(fm, espace); const mob = fm.mesh(mat); g.add(mob);
  for (const [n, o] of Object.entries(PORTES)) { portes[n] = new Porte(scene, espace, o); espace.passages.push({ nom: n, porte: portes[n], r: boitePorte(o), ouvert: () => portes[n].grande }); }
  for (const [n, o] of Object.entries(FENETRES)) fenetres[n] = fenetre(scene, espace, o);
  return { groupe: g, portes, fenetres, mat };
}
const boitePorte = o => { const x = o.x + Math.cos(o.dir) * o.l / 2, z = o.z - Math.sin(o.dir) * o.l / 2, long = Math.abs(Math.cos(o.dir)) > .5; return long ? [x - o.l / 2, z - .42, x + o.l / 2, z + .42] : [x - .42, z - o.l / 2, x + .42, z + o.l / 2]; };
// vitre : traverse la vue, arrête le corps ; la buée et les traces de doigts sont dessinées dans une toile
function fenetre(scene, espace, o) {
  const long = !!o.n[1], h = o.y1 - o.y0, g = new THREE.Group(); g.position.set(o.x, (o.y0 + o.y1) / 2, o.z); g.rotation.y = Math.atan2(-o.n[0], -o.n[1]); scene.add(g); // +z du repère = vers l'intérieur
  const f = new Forme(), b = .045; for (const s of [-1, 1]) { f.boite([s * (o.l / 2 - b / 2), 0, 0], [b, h, .05], 'bois', '#b1ada2', { fil: 1 }); f.boite([0, s * (h / 2 - b / 2), 0], [o.l, b, .05], 'bois', '#b1ada2', { fil: 0 }); } for (let i = 1; i < o.croix; i++) f.boite([-o.l / 2 + o.l * i / o.croix, 0, 0], [.038, h, .045], 'bois', '#b1ada2', { fil: 1 }); if (h > .8) f.boite([0, h * .12, 0], [o.l, .03, .04], 'bois', '#b1ada2', { fil: 0 }); g.add(f.mesh(papier()));
  const c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * h / o.l); const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); const t = new THREE.CanvasTexture(c), mv = verre({ trace: t, buee: .0 }), pl = new THREE.PlaneGeometry(o.l - .05, h - .05), v = new THREE.Mesh(pl, mv); v.renderOrder = 4; v.userData.sansOmbre = 1; g.add(v);
  const bx = espace.boite({ c: [o.x, g.position.y, o.z], h: long ? [o.l / 2, h / 2, .03] : [.03, h / 2, o.l / 2], vue: false, son: 'vitre', vitre: o.nom }); g.updateMatrixWorld(true);
  return { ...o, g, m: mv, toile: c, x2: x, tex: t, b: bx, long,
    // dessine une trace à (u, v) en mètres depuis le centre ; e : effacer la buée (1) ou la marquer en clair (2)
    trace(fn) { fn(x, c.width, c.height, c.width / (o.l - .05)); t.needsUpdate = true; }, efface() { x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); t.needsUpdate = true; } };
}
