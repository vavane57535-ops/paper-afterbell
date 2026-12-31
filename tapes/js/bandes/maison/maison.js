// La maison entière : coque, meubles, jardin, lampes, et ce qu'on en voit depuis la caméra.
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier, feuille } from '../../noyau/papier.js';
import { objet } from '../../noyau/objets.js';
import { Espace } from '../../noyau/espace.js';
import { construitCoque } from './coque.js';
import { construitLampes, majLampes, ambiante } from './lampes.js';
import { PIECES, OUVERTURES, LIAISONS, LIEUX, CACHETTES, JARDIN, TERRAIN, TREMIE, E1, E2, surface, nomDe } from './plan.js';
import meubles from './pieces/index.js';

// réglages d'image : couleurs franches, lampes qui bavent, noirs violets
export const STYLE = { expo: 3.2, encre: .22, vignette: .42, bande: .5, cv: 1, hache: 0, halo: .6, seuil: 1.4, sature: 1.04 };

/* Ce que reçoit chaque pièce à meubler (pieces/<nom>.js, une fonction (c) => { … }) :
   c.f        forme fusionnée dans la pièce (tout ce qui ne bouge pas) ; coordonnées de la maison, en mètres
   c.col(x0, y0, z0, x1, y1, z1, o)  obstacle droit ; o : { vue: false } si l'on voit au travers, { corps: false } si l'on passe
   c.colr([x, y, z], [dx, dy, dz], angle°, o)  obstacle tourné (demi-tailles)
   c.pose(nom, [x, y, z], angle°, échelle, o)  objet importé greffé (o.teinte, o.col = false pour ne pas créer d'obstacle)
   c.objet(nom, [x, y, z], angle°, f => { … })  petit groupe à part, mobile ou utilisable par le scénario ; rendu dans maison.O[nom]
   c.image([x, y, z], angle°, largeur, hauteur, (ctx, W, H) => { … }, o)  image dessinée posée à plat, face vers +z tourné de l'angle ; o.nom pour la retrouver, o.emis pour un écran
   c.brille(f => { … }, force, groupe)  volumes qui éclairent (ampoules, voyants) ; suivent l'interrupteur et le courant de la pièce, ou restent allumés si groupe vaut 'pile'
   c.prise(nom, [x, y, z], titre, o)  point avec lequel on pourra interagir (radio, robinet, peluche…) ; le scénario le retrouve dans maison.prises[nom]
   c.fouille(nom, [x, y, z], titre, { objet, type, sens, texte })  tiroir, placard, boîte à ouvrir ; objet : nom du groupe mobile ; type : 'tiroir' (glisse de sens mètres vers son +z) ou 'porte' (tourne de sens radians autour de son gond)
   c.anime(f(dt, t))  appelé à chaque image tant que la pièce est visible */
// un volume n'éclaire que là où sa lueur est positive : sans aucune lueur indiquée, il éclaire tout entier (la valeur est posée, jamais ajoutée)
function eclaire(m, tout) { const a = m.geometry.getAttribute('mat4x'); if (!tout) for (let i = 0; i < a.count; i++) if (a.getY(i) > 0) return; for (let i = 0; i < a.count; i++) a.setY(i, 255); }
function atelier(M, piece, G) {
  const f = new Forme(), D = Math.PI / 180, c = {
    f, piece, G, E: M.espace, M: M.mat, O: M.O, P: PIECES[piece], THREE, Forme,
    col: (x0, y0, z0, x1, y1, z1, o = {}) => M.espace.boite({ c: [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], h: [Math.abs(x1 - x0) / 2, Math.abs(y1 - y0) / 2, Math.abs(z1 - z0) / 2], son: 'meuble', vue: Math.abs(y1 - y0) > .9, piece, ...o }),
    colr: (p, h, r = 0, o = {}) => M.espace.boite({ c: p, h, r: r * D, son: 'meuble', vue: h[1] > .45, piece, ...o }),
    pose(n, p, r = 0, e = 1, o = {}) { const g = objet(n), k = Array.isArray(e) ? e : [e, e, e]; f.la(p, [o.rx || 0, r, o.rz || 0], k, q => q.greffe(g, o)); if (o.col !== false) { const b = g.boundingBox, s = b.getSize(new THREE.Vector3()), m = b.getCenter(new THREE.Vector3()), a = r * D; c.colr([p[0] + (m.x * k[0]) * Math.cos(a) + (m.z * k[2]) * Math.sin(a), p[1] + m.y * k[1], p[2] - (m.x * k[0]) * Math.sin(a) + (m.z * k[2]) * Math.cos(a)], [s.x * k[0] / 2, s.y * k[1] / 2, s.z * k[2] / 2], r, o); } return c; },
    objet(n, p, r = 0, fn, o = {}) { const g = new THREE.Group(), q = new Forme(); g.name = n; g.position.set(...p); g.rotation.y = r * D; fn(q, g); if (q.n) { g.userData.m = q.mesh(o.mat || (o.emis ? papier({ emis: o.emis }) : M.mat)); g.add(g.userData.m); } G.add(g); M.O[n] = g; g.userData.piece = piece; return g; },
    image(p, r, l, h, dessin, o = {}) { const t = feuille(l, h, dessin, o.px || 256), m = new THREE.Mesh(new Forme().image([0, 0, 0], l, h).geom(), papier({ image: t, emis: o.emis || 0 })); m.position.set(...p); m.rotation.set((o.rx || 0) * D, r * D, (o.rz || 0) * D, 'YXZ'); m.userData.sansOmbre = 1; m.userData.texture = t; if (o.emis) eclaire(m, 1); G.add(m); if (o.nom) M.O[o.nom] = m; return m; },
    prise(n, p, titre, o = {}) { M.prises[n] = { nom: n, p: new THREE.Vector3(...p), piece, titre, ...o }; },
    fouille(n, p, titre, o = {}) { M.fouilles[n] = { nom: n, p: new THREE.Vector3(...p), piece, titre, type: 'porte', sens: 1.5, texte: '', ...o }; },
    brille(fn, force = 2, groupe = piece) { const q = new Forme(), mt = papier({ emis: .02 }); fn(q); const m = q.mesh(mt); eclaire(m); m.userData.sansOmbre = 1; G.add(m); const o = { m, u: mt.u, force, groupe, k: 1 }; M.brillants.push(o); return o; },
    anime(fn) { (M.anims[piece] ||= []).push(fn); },
  }; return c;
}

export async function construitMaison(scene, lum, o = {}) {
  const espace = new Espace({ surface, bas: TERRAIN }), M = { espace, O: {}, anims: {}, lum, scene, t: 0, courant: true, tension: 1, ajoute: {}, visibles: [], liens: [], brillants: [], prises: {}, fouilles: {} }; const C = construitCoque(scene, espace); Object.assign(M, { G: C.G, portes: C.portes, vitres: C.vitres, mat: C.M }); const neuf = n => { if (!C.G[n]) { const g = C.G[n] = new THREE.Group(); g.name = n; scene.add(g); scene.userData.groupes.push(g); } return C.G[n]; };
  neuf('dehors'); M.lampes = construitLampes(scene, lum, C.G);
  for (const k in meubles) { if (o.seul && !o.seul.includes(k)) continue; const G = neuf(k), c = atelier(M, k, G); await meubles[k](c); if (c.f.n) { const m = c.f.mesh(C.M); m.name = 'meubles-' + k; G.add(m); } await o.avance?.(k); }
  espace.boite({ c: [0, 2, JARDIN.z1 + .3], h: [24, 4, .3], son: 'haie' }); espace.boite({ c: [0, 2, JARDIN.z0 - .3], h: [24, 4, .3], son: 'haie' }); for (const s of [-1, 1]) espace.boite({ c: [s * 20.3, 2, 5], h: [.3, 4, 26], son: 'haie' });
  espace.range(); lum.utile = l => !l.piece || M.utiles.has(l.piece); M.utiles = new Set(['dehors']); M.maj = (dt, cam, q) => majMaison(M, dt, cam, q); return M;
}

/* ── ce qu'on voit : on part de la pièce de la caméra et on traverse les ouvertures dont le cadre est dans le champ. */
const V = new THREE.Vector4(), MVP = new THREE.Matrix4(), PLEIN = [-1, -1, 1, 1];
const voisines = {}; { const met = (a, b, x) => { (voisines[a] ||= []).push([b, x]); (voisines[b] ||= []).push([a, x]); }; for (const t of OUVERTURES) { const l = t.l / 2, h0 = t.y, h1 = t.y + t.h; met(nomDe(t.a), nomDe(t.b), { t, P: t.axe === 'x' ? [[t.pos, h0, t.c - l], [t.pos, h0, t.c + l], [t.pos, h1, t.c + l], [t.pos, h1, t.c - l]] : [[t.c - l, h0, t.pos], [t.c + l, h0, t.pos], [t.c + l, h1, t.pos], [t.c - l, h1, t.pos]] }); } met('hall', 'mezzanine', { P: [[-2.95, E1, .9], [2.95, E1, .9], [2.95, 5.7, .9], [-2.95, 5.7, .9]] }); met('mezzanine', 'grenier', { P: [[TREMIE.x0, 5.7, TREMIE.z0], [TREMIE.x1, 5.7, TREMIE.z0], [TREMIE.x1, 5.7, TREMIE.z1], [TREMIE.x0, 5.7, TREMIE.z1]] }); }
// sur l'échelle, la tête dans la trappe : le grenier et la mezzanine se voient tous les deux, où que l'on regarde
const dansTremie = (P, p) => P[0][1] === P[2][1] && Math.abs(p.y - P[0][1]) < 1.2 && p.x > P[0][0] - .3 && p.x < P[2][0] + .3 && p.z > P[0][2] - .3 && p.z < P[2][2] + .3;
// les pièces qui touchent celle-ci ; M.liens : ce que la nuit a ouvert, trous de Simon compris ({ a, b, P : cadre à plat, g : son dessin })
const autour = (M, k) => M.liens.length ? [...voisines[k] || [], ...M.liens.filter(l => l.a === k || l.b === k).map(l => [l.a === k ? l.b : l.a, l])] : voisines[k] || [];
// rectangle à l'écran d'un cadre, ou null ; un cadre coupé par le plan de la caméra compte comme plein écran
function ecran(P) { let a = 9, b = 9, c = -9, d = -9, der = 0; for (const p of P) { V.set(p[0], p[1], p[2], 1).applyMatrix4(MVP); if (V.w < .05) { der++; continue; } const x = V.x / V.w, y = V.y / V.w; a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); d = Math.max(d, y); } if (der === 4) return null; return der ? PLEIN : [a, b, c, d]; }
export function visible(M, cam) {
  MVP.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); const p = cam.position; let ici = M.espace.piece(p.x, p.z, Math.max(p.y - 1, M.yBas ?? -9)); const S = new Set(), F = new Set([ici]), pile = [[ici, PLEIN, null, 0]], deja = { [ici]: [[...PLEIN, 0]] }; let n = 0; // deja : une pièce déjà vue par un cadre plus grand n'est pas refaite (sinon les boucles de la maison usent tous les essais et une pièce visible manque)
  while (pile.length && n++ < 120) { const [k, r, vient, prof] = pile.pop(); S.add(k); if (prof > 7) continue; for (const [b, x] of autour(M, k)) { if (x === vient) continue; const po = x.t && M.portes[x.t.id]; F.add(b); if (po && po.a < .02 && !po.vitre && !(x.t.perles && Math.hypot(x.t.milieu.x - p.x, x.t.milieu.z - p.z) < 7)) continue; /* le haut des portes des chambres est ouvert derrière ses perles : on voit la pièce, même porte fermée */ const pres = x.t && Math.hypot(x.t.milieu.x - p.x, x.t.milieu.z - p.z) < 1.1 && Math.abs(x.t.milieu.y + 1 - p.y) < 2 || !x.t && dansTremie(x.P, p); const e = pres ? PLEIN : ecran(x.P); if (!e) continue; const q = [Math.max(r[0], e[0]), Math.max(r[1], e[1]), Math.min(r[2], e[2]), Math.min(r[3], e[3])]; if (q[2] - q[0] < .002 || q[3] - q[1] < .002) continue; { const L = deja[b] ||= []; if (L.some(v => v[4] <= prof + 1 && v[0] <= q[0] && v[1] <= q[1] && v[2] >= q[2] && v[3] >= q[3])) continue; L.push([...q, prof + 1]); } pile.push([b, q, x, prof + 1]); } }
  return { S, F };
}
function majMaison(M, dt, cam, q = {}) {
  M.t += dt; cam.updateMatrixWorld(); cam.updateProjectionMatrix(); const { S, F } = visible(M, cam); if (q.tout) for (const k in M.G) if (!k.startsWith('o:')) S.add(k); M.visibles = [...S];
  // lampes utiles : celles des pièces visibles et de leurs voisines ouvertes
  M.utiles.clear(); for (const k of S) { M.utiles.add(k); for (const [b, x] of autour(M, k)) { const po = x.t && M.portes[x.t.id]; if (!po || po.a > .02) M.utiles.add(b); } }
  for (const k in M.G) M.G[k].visible = k.startsWith('o:') ? false : S.has(k); for (const t of OUVERTURES) { const g = M.G['o:' + t.id]; if (g) g.visible = S.has(nomDe(t.a)) || S.has(nomDe(t.b)); }
  for (const l of M.liens) l.g.visible = S.has(l.a) || S.has(l.b);
  for (const k in M.portes) M.portes[k].perles?.maj(dt); majLampes(M.lampes, dt, M); for (const b of M.brillants) b.u.uEmis.value = .03 + b.force * b.k * (b.groupe === 'pile' ? 1 : M.lampes.groupes[b.groupe]?.niv ?? (M.courant ? 1 : 0)); for (const k in M.anims) if (S.has(k)) for (const f of M.anims[k]) f(dt, M.t);
}
export { ambiante, LIEUX, CACHETTES };
