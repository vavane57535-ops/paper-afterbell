// La coque de la maison : murs percés, plafonds, sols, arches, escaliers, huisseries, vitres. Aucun meuble ici.
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier, verre } from '../../noyau/papier.js';
import { Porte } from '../../noyau/porte.js';
import { PIECES, NOMS, nomDe, BOITES, OUVERTURES, MARCHES, PALIER, TREMIE, MUR, EXT, E1, E2, FAITAGE, PENTE, TERRAIN, LIAISONS } from './plan.js';
import { dessinPorte, rideauPerles } from './portes.js';

// hauteur du haut d'une ouverture à l'abscisse u (arrondi compris)
export const sommet = (t, u) => { const r = t.type === 'arche' || t.arc ? t.l / 2 : t.r || 0; if (!r) return t.y + t.h; const d = Math.max(0, Math.abs(u - t.c) - (t.l / 2 - r)); return t.y + t.h - r + Math.sqrt(Math.max(0, r * r - d * d)); };
const coupes = t => { const a = t.c - t.l / 2, b = t.c + t.l / 2, r = t.type === 'arche' || t.arc ? t.l / 2 : t.r || 0; if (!r) return [a, b]; const L = [a], n = r > .6 ? 9 : 6; for (let i = 1; i < n; i++) L.push(t.c - t.l / 2 + r - r * Math.cos(i / n * Math.PI / 2)); L.push(a + r); if (b - r > a + r + .001) L.push(b - r); for (let i = n - 1; i > 0; i--) L.push(b - r + r * Math.cos(i / n * Math.PI / 2)); L.push(b); return L; };
// découpe un polygone [[u, y]…] entre deux hauteurs
const tranche = (P, y0, y1) => { for (const [s, h] of [[1, y0], [-1, y1]]) { const R = []; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], da = s * (a[1] - h), db = s * (b[1] - h); if (da >= 0) R.push(a); if (da * db < 0) { const k = da / (da - db); R.push([a[0] + (b[0] - a[0]) * k, h]); } } P = R; if (P.length < 3) return null; } return P; };

/* Une face de mur : axe ('x' : plan x = pos, on glisse sur z), de/a le long du mur, y0/y1 bas et haut (y1 peut dépendre de u), n = sens de la normale (±1), bandes de couleur, trous */
export function face(f, { axe, pos, de, a, y0, y1, n, bandes, trous = [], base = y0, planche }) {
  const U = [de, a]; const T = trous.filter(t => t.c + t.l / 2 > de && t.c - t.l / 2 < a); for (const t of T) U.push(...coupes(t)); const haut = typeof y1 === 'function' ? y1 : () => y1; if (typeof y1 === 'function') for (let i = 1; i < 12; i++) U.push(de + (a - de) * i / 12); const C = [...new Set(U.filter(u => u >= de - 1e-6 && u <= a + 1e-6).map(u => +u.toFixed(5)))].sort((x, y) => x - y);
  const N = axe === 'x' ? [n, 0, 0] : [0, 0, n], pt = (u, y) => axe === 'x' ? [pos, y, u] : [u, y, pos], inv = (axe === 'x') === (n > 0);
  for (let i = 0; i < C.length - 1; i++) { const u0 = C[i], u1 = C[i + 1]; if (u1 - u0 < 1e-4) continue; const m = (u0 + u1) / 2, D = T.filter(t => m > t.c - t.l / 2 && m < t.c + t.l / 2).sort((x, y) => x.y - y.y), S = []; let b0 = y0, b1 = y0; for (const t of D) { if (t.y > Math.min(b0, b1) + 1e-3) S.push([[u0, b0], [u1, b1], [u1, t.y], [u0, t.y]]); b0 = sommet(t, u0); b1 = sommet(t, u1); } if (haut(u0) > b0 + 1e-3 || haut(u1) > b1 + 1e-3) S.push([[u0, b0], [u1, b1], [u1, haut(u1)], [u0, haut(u0)]]); // une ouverture plus haute que le mur ne laisse rien au-dessus d'elle
    for (const P of S) { let bas = base; for (const [h, mat, col] of bandes) { const q = tranche(P, bas - (bas === base ? 1 : 0), base + h); bas = base + h; if (!q) continue; const F = []; for (let k = 1; k < q.length - 1; k++) F.push(inv ? [0, k + 1, k] : [0, k, k + 1]); f.brut(q.map(([u, y]) => pt(u, y)), q.map(() => N), q.map(([u, y]) => [u, y]), F, mat, col); } } }
}
// l'épaisseur d'une ouverture (tableau), et son encadrement en bois foncé de chaque côté
function tableau(f, t, col, o = {}) {
  const e = (o.ep ?? t.ep) / 2 + .001, C = coupes(t), P = [[C[0], t.y], ...C.map(u => [u, sommet(t, u)]), [C[C.length - 1], t.y]], pt = (u, y, d) => t.axe === 'x' ? [t.pos + d, y, u] : [u, y, t.pos + d]; for (let i = 0; i < P.length - 1; i++) { const [a, b] = [P[i], P[i + 1]]; if (Math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-4) continue; const q = [pt(...a, -e), pt(...b, -e), pt(...b, e), pt(...a, e)]; t.axe === 'x' ? f.quad(q[3], q[2], q[1], q[0], 'crepi', col) : f.quad(...q, 'crepi', col); } if (t.y > .01 && t.type !== 'arche' && t.type !== 'libre' && t.type !== 'porte') { const a = C[0], b = C[C.length - 1], q = [pt(a, t.y, -e), pt(a, t.y, e), pt(b, t.y, e), pt(b, t.y, -e)]; t.axe === 'x' ? f.quad(q[3], q[2], q[1], q[0], 'veine', '#8a4a2a') : f.quad(...q, 'veine', '#8a4a2a'); }
  if (o.cadre) for (const s of o.cotes || [-1, 1]) contour(f, t, s * (e + .012), o.cadre, o.large || .06, .026);
}
// bandeau qui suit l'ouverture
export function contour(f, t, d, col, l = .06, ep = .026, mat = 'veine', bas = false) { const C = coupes(t), Q = [[C[0], t.y], ...C.map(u => [u, sommet(t, u)]), [C[C.length - 1], t.y]].filter((p, i, A) => !i || Math.hypot(p[0] - A[i - 1][0], p[1] - A[i - 1][1]) > 1e-4); if (bas) Q.push([C[0], t.y]); const pt = (u, y, z) => t.axe === 'x' ? [t.pos + d + z, y, u] : [u, y, t.pos + d + z]; const N = Q.length - 1, ag = i => Math.atan2(Q[i + 1][1] - Q[i][1], Q[i + 1][0] - Q[i][0]), jo = (i, j) => i < 0 || j >= N ? (bas ? l / 2 : 0) : l / 2 * Math.min(1, Math.abs(Math.tan((ag(j) - ag(i)) / 2))); // chaque morceau s'allonge juste assez pour rejoindre le bord du suivant : sans cela l'arc est en dents de scie
  for (let i = 0; i < N; i++) { const a = Q[i], b = Q[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), e0 = jo(i - 1, i), e1 = jo(i, i + 1), k = (e1 - e0) / 2 / L, m = [(a[0] + b[0]) / 2 + dx * k, (a[1] + b[1]) / 2 + dy * k], w = L + e0 + e1; const c = pt(m[0], m[1], 0), an = Math.atan2(dy, dx) * 180 / Math.PI; if (t.axe === 'x') f.la(c, [0, -90, 0], g => g.la([0, 0, 0], [0, 0, an], h => h.boite([0, 0, 0], [w, l, ep], mat, col, { fil: 0, b: .004 }))); else f.la(c, [0, 0, an], h => h.boite([0, 0, 0], [w, l, ep], mat, col, { fil: 0, b: .004 })); } }

// côtés d'une pièce : n (z0), s (z1), o (x0), e (x1)
const COTES = { n: b => ({ axe: 'z', pos: b[1], de: b[0], a: b[2], n: 1 }), s: b => ({ axe: 'z', pos: b[3], de: b[0], a: b[2], n: -1 }), o: b => ({ axe: 'x', pos: b[0], de: b[1], a: b[3], n: 1 }), e: b => ({ axe: 'x', pos: b[2], de: b[1], a: b[3], n: -1 }) };
export const trousDe = (k, c) => { const w = COTES[c](PIECES[k].b); return OUVERTURES.filter(t => t.axe === w.axe && (t.a === k || t.b === k) && Math.abs(t.pos - w.pos) < .25); };

// puits ouvert dans le plafond de la salle de bains, au-dessus des marches qui montent au palier
export const PUITS = { x0: -.64, z0: -4.60, x1: .635, z1: -2.90, y1: 3.90 };
export function construitCoque(scene, espace) {
  const G = {}, F = {}, M = papier(), portes = {}, vitres = {}, grp = n => G[n] ||= Object.assign(new THREE.Group(), { name: n }), fo = n => F[n] ||= new Forme(); espace.pieces.push(...BOITES); espace.bas = TERRAIN;
  for (const k of NOMS) {
    const p = PIECES[k], [x0, z0, x1, z1] = p.b, f = fo(nomDe(k)), y = p.y, h = p.y + p.h; if (k === 'grenier') { grenier(f, espace); espace.sols.push([x0, z0, TREMIE.x0, z1, E2, p.sol[0]], [TREMIE.x1, z0, x1, z1, E2, p.sol[0]], [TREMIE.x0, z0, TREMIE.x1, TREMIE.z0, E2, p.sol[0]], [TREMIE.x0, TREMIE.z1, TREMIE.x1, z1, E2, p.sol[0]]); continue; }
    // sol et plafond
    const R = k === 'cage' ? [[x0, PALIER.z0, x1, z1]] : [[x0, z0, x1, z1]]; for (const [a, b, c, d] of R) sol(f, p.sol, a, b, c, d, y); espace.sols.push([x0 - MUR / 2 - .01, z0 - MUR / 2 - .01, x1 + MUR / 2 + .01, z1 + MUR / 2 + .01, y, p.sol[0]]);
    if (k === 'mezzanine') { const T = TREMIE; for (const [a, b, c, d] of [[x0, z0, x1, T.z0], [T.x1, T.z0, x1, T.z1], [x0, T.z1, x1, z1]]) plafond(f, p.plafond, a, b, c, d, h); for (const [a, b] of [[[T.x1, T.z0], [T.x1, T.z1]], [[T.x1, T.z1], [T.x0, T.z1]], [[T.x0, T.z0], [T.x1, T.z0]]]) f.quad([a[0], h, a[1]], [b[0], h, b[1]], [b[0], E2, b[1]], [a[0], E2, a[1]], 'veine', '#6b4030'); } else if (k === 'bains') { // au-dessus des marches du palier, le plafond s'ouvre en puits : sans lui, la tête passait à travers en haut de l'escalier
      const Q = PUITS, bd = [[9, ...p.murs[p.murs.length - 1].slice(1)]], w = { y0: h, y1: Q.y1, base: h, bandes: bd }; for (const [a, b, c, d] of [[x0, z0, x1, Q.z0], [x0, Q.z0, Q.x0, z1], [Q.x1, Q.z0, x1, z1]]) plafond(f, p.plafond, a, b, c, d, h); plafond(f, p.plafond, Q.x0, Q.z0, Q.x1, z1, Q.y1); face(f, { ...w, axe: 'z', pos: Q.z0, de: Q.x0, a: Q.x1, n: 1 }); face(f, { ...w, axe: 'x', pos: Q.x0, de: Q.z0, a: z1, n: 1 }); face(f, { ...w, axe: 'x', pos: Q.x1, de: Q.z0, a: z1, n: -1 }); face(f, { ...w, axe: 'z', pos: z1, de: Q.x0, a: Q.x1, n: -1, trous: trousDe('bains', 's') }); }
    else plafond(f, p.plafond, x0, z0, x1, z1, h);
    // murs
    for (const c of 'nsoe') { const w = COTES[c](p.b), trous = trousDe(k, c), bd = Array.isArray(p.murs) ? p.murs : p.murs[c] || p.murs.d; if (p.sans === c) { if (k === 'cage') { f.quad([x0, 2.85, .90], [x1, 2.85, .90], [x1, E1, .90], [x0, E1, .90], 'veine', '#5c2b24'); } continue; } face(f, { ...w, y0: y, y1: h, bandes: bd, trous });
      // plinthe en relief
      const S = segments(w, trous.filter(t => t.y - y < .3)); for (const [a, b] of S) { const l = b - a, m = (a + b) / 2, pl = bd[0]; if (w.axe === 'x') f.boite([w.pos + w.n * .012, y + pl[0] / 2, m], [.024, pl[0], l], pl[1], pl[2], { fil: 2, b: .004 }); else f.boite([m, y + pl[0] / 2, w.pos + w.n * .012], [l, pl[0], .024], pl[1], pl[2], { fil: 0, b: .004 }); }
      if (bd === PIECES.couloirG.murs) for (const [a, b] of segments(w, trous)) { const l = b - a, m = (a + b) / 2; if (w.axe === 'x') f.boite([w.pos + w.n * .014, y + 1.03, m], [.028, .04, l], 'veine', '#a3653f', { fil: 2, b: .004 }); else f.boite([m, y + 1.03, w.pos + w.n * .014], [l, .04, .028], 'veine', '#a3653f', { fil: 0, b: .004 }); }
      // obstacles : une demi-épaisseur de mur de ce côté, percée
      const ep = (trous[0]?.ep ?? (Math.abs(w.pos) > 6 ? EXT : MUR)) / 2; obstacles(espace, w, trous, y, h + .25, ep); }
  }
  // ouvertures
  for (const t of OUVERTURES) {
    const n = 'o:' + t.id, f = fo(n), dk = '#3b1d1a'; t.milieu = t.axe === 'x' ? { x: t.pos, y: t.y, z: t.c } : { x: t.c, y: t.y, z: t.pos };
    seuil(f, t); if (t.type === 'arche') { const haut = t.y > 1, [q] = PIECES[t.b].murs; tableau(f, t, haut ? '#7a5458' : '#74608c'); contour(f, t, 0, dk, .030, .035); for (const s of [-1, 1]) f.boite(t.axe === 'x' ? [t.pos, t.y + q[0] / 2, t.c + s * (t.l / 2 - .009)] : [t.c + s * (t.l / 2 - .009), t.y + q[0] / 2, t.pos], t.axe === 'x' ? [t.ep + .048, q[0], .020] : [.020, q[0], t.ep + .048], q[1], q[2], { fil: t.axe === 'x' ? 0 : 2, b: .004 }); passe(espace, t); }
    else if (t.type === 'libre') { tableau(f, t, '#8d6a70', { cadre: dk }); }
    else if (t.type === 'porte') { portes[t.id] = porte(scene, grp(n), f, espace, t); }
    else vitres[t.id] = t.type === 'bow' ? bow(grp(n), f, espace, t) : fenetre(scene, grp(n), f, espace, t);
  }
  escaliers(fo('hall'), fo('bains'), fo('mezzanine'), espace);
  for (const n in F) { const m = F[n].mesh(M); m.name = 'coque-' + n; grp(n).add(m); }
  for (const n in G) scene.add(G[n]); (scene.userData.groupes ||= []).push(...Object.values(G)); return { G, portes, vitres, M };
}
// le sol passe sous les arches et les portes : chaque pièce va jusqu'au milieu du mur (jusqu'au bord dehors) ; une latte de bois sous les portes
function seuil(f, t) {
  if (t.type !== 'arche' && t.type !== 'porte') return; const a = t.c - t.l / 2, b = t.c + t.l / 2, e = t.ep / 2 + .002, da = t.a === 'dehors', db = t.b === 'dehors';
  for (const [k, u, v] of [[t.a, -e, db ? e : 0], [t.b, da ? -e : 0, e]]) { const p = PIECES[k]; if (!p || Math.abs(p.y - t.y) > .01) continue; t.axe === 'x' ? sol(f, p.sol, t.pos + u, a, t.pos + v, b, t.y) : sol(f, p.sol, a, t.pos + u, b, t.pos + v, t.y); }
  if (t.type === 'porte' && t.y !== 1.5) { const y = t.y + .007, w = t.ep / 2 + .012, q = t.axe === 'x' ? [[t.pos - w, y, b], [t.pos + w, y, b], [t.pos + w, y, a], [t.pos - w, y, a]] : [[a, y, t.pos + w], [b, y, t.pos + w], [b, y, t.pos - w], [a, y, t.pos - w]]; f.quad(...q, 'veine', '#4e2c20', { uv: t.axe === 'x' ? [[b, 0], [b, w * 2], [a, w * 2], [a, 0]] : [[a, 0], [b, 0], [b, w * 2], [a, w * 2]] }); for (const s of [-1, 1]) { const d = t.pos + s * w; t.axe === 'x' ? f.quad([d, t.y, a], [d, t.y, b], [d, y, b], [d, y, a], 'veine', '#4e2c20') : f.quad([a, t.y, d], [b, t.y, d], [b, y, d], [a, y, d], 'veine', '#4e2c20'); } }
}
function sol(f, [mat, col, sens], x0, z0, x1, z1, y) { const uv = sens ? [[z1, x0], [z1, x1], [z0, x1], [z0, x0]] : [[x0, z1], [x1, z1], [x1, z0], [x0, z0]]; f.quad([x0, y, z1], [x1, y, z1], [x1, y, z0], [x0, y, z0], mat, col, { uv }); }
function plafond(f, [mat, col], x0, z0, x1, z1, y) { f.quad([x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1], mat, col, { uv: [[z0, x0], [z0, x1], [z1, x1], [z1, x0]] }); }
// morceaux pleins d'un mur entre ses ouvertures
export const segments = (w, trous) => { const L = []; let u = w.de; for (const t of [...trous].sort((a, b) => a.c - b.c)) { if (t.c - t.l / 2 > u + .02) L.push([u, t.c - t.l / 2]); u = Math.max(u, t.c + t.l / 2); } if (w.a > u + .02) L.push([u, w.a]); return L; };
function obstacles(E, w, trous, y0, y1, ep) { const b = (u0, u1, a, c, o = {}) => { if (c - a < .01) return; const m = (u0 + u1) / 2, l = (u1 - u0) / 2, p = w.pos - w.n * ep / 2; E.boite(w.axe === 'x' ? { c: [p, (a + c) / 2, m], h: [ep / 2, (c - a) / 2, l], son: 'mur', ...o } : { c: [m, (a + c) / 2, p], h: [l, (c - a) / 2, ep / 2], son: 'mur', ...o }); }; for (const [a, c] of segments({ ...w, de: w.de - .1, a: w.a + .1 }, trous)) b(a, c, y0, y1); for (const t of trous) { const r = t.type === 'arche' || t.arc ? t.l / 2 : 0; b(t.c - t.l / 2, t.c + t.l / 2, t.y + t.h - r * .3, y1); if (t.y > y0 + .05) b(t.c - t.l / 2, t.c + t.l / 2, y0, t.y); } }
// passage d'une arche ou d'une porte dans la grille des chemins
function passe(E, t, o = {}) { const d = .16, l = t.l / 2; E.passages.push({ nom: t.id, y: t.y, r: t.axe === 'x' ? [t.pos - d, t.c - l, t.pos + d, t.c + l] : [t.c - l, t.pos - d, t.c + l, t.pos + d], ouvert: () => true, ...o }); }

function porte(scene, g, f, E, t) {
  const cadre = { entree: '#d9d2de', palier: '#c98a4a', verte: '#e4dcea', derriere: '#c9bfcf', balcon: '#d9d2de', rouge: '#4b1c16', blanche: '#c9bfcf', brune: '#3b1d1a' }[t.style] || '#c9bfcf'; tableau(f, t, '#a898b8', {}); contour(f, t, (t.ep / 2 + .014), cadre, t.style === 'verte' ? .15 : .10, .03); contour(f, t, -(t.ep / 2 + .014), cadre, t.style === 'verte' ? .15 : .10, .03);
  // gond du côté négatif du mur ; elle s'ouvre vers l'intérieur de la pièce indiquée par « dans »
  const S = { entree: 'hall', derriere: 'cagibi', rouge: 'hobby', balcon: 'mezzanine', 'palier-bains': 'bains', 'cagibi-bains': 'cagibi', 'bains-infirmerie': 'infirmerie' }[t.id] || (t.b.startsWith('couloir') ? t.a : t.b); const vers = t.a === S ? -1 : 1; let x, z, dir, sens; const l = t.l - .02; if (t.axe === 'z') { x = t.c - t.l / 2 + .01; z = t.pos; dir = 0; sens = vers < 0 ? 1 : -1; } else { x = t.pos; z = t.c + t.l / 2 - .01; dir = Math.PI / 2; sens = vers < 0 ? 1 : -1; } // panneau fermé : vers +x, ou vers −z
  const p = new Porte(g, E, { nom: t.id, x, z, y: t.y, dir, sens, l, h: t.h - .02, verrou: t.verrou || null, dedans: t.axe === 'z' ? (t.a === 'dehors' ? 1 : -1) : 1, max: 1.62, style: t.style, dehors: t.a === 'dehors' || t.b === 'dehors', dessin: dessinPorte(t) }); p.ouv = t; p.pieces = [nomDe(t.a), nomDe(t.b)]; if (t.perles) p.perles = rideauPerles(g, t);
  passe(E, t, { ouvert: () => !p.bloquee, porte: p }); return p;
}
// vitre : panneau transparent, obstacle pour les corps mais pas pour les yeux (sauf dépoli)
function vitre(g, E, t, o = {}) { const f = new Forme(), C = coupes(t), P = C.map(u => [u, sommet(t, u)]), pt = (u, y) => t.axe === 'x' ? [t.pos, y, u] : [u, y, t.pos], a = C[0], b = C[C.length - 1], N = t.axe === 'x' ? [1, 0, 0] : [0, 0, 1], pol = [[a, t.y], [b, t.y], ...P.reverse()]; const F = []; for (let i = 1; i < pol.length - 1; i++) F.push([0, i, i + 1]); f.brut(pol.map(p => pt(...p)), pol.map(() => N), pol.map(([u, y]) => [(u - a) / (b - a), (y - t.y) / t.h]), F, 'uni', '#ffffff'); const mv = verre(o), m = f.mesh(mv); m.userData.sansOmbre = 1; m.renderOrder = 5; g.add(m); const bo = E.boite({ ...bx(t, t.y + t.h / 2, t.h / 2, .02), corps: true, vue: !!t.depoli, son: 'vitre' }); return { m, u: mv.u, b: bo, ouv: t }; }
const bx = (t, y, h, e, du = 0, l = t.l / 2) => t.axe === 'x' ? { c: [t.pos, y, t.c + du], h: [e, h, l] } : { c: [t.c + du, y, t.pos], h: [l, h, e] };
function fenetre(scene, g, f, E, t) {
  tableau(f, t, '#7a5a68', {}); const dk = '#4a2722', dehors = t.a === 'dehors' ? -1 : 1, w = new Forme(); contour(f, t, -dehors * (t.ep / 2 + .014), '#3a2030', .09, .035, 'veine', true); contour(f, t, dehors * (t.ep / 2 + .014), dk, .08, .035, 'veine', true);
  const loc = (F, u, y, z, l, h, e, c = dk) => F.boite(t.axe === 'x' ? [t.pos + z, y, u] : [u, y, t.pos + z], t.axe === 'x' ? [e, h, l] : [l, h, e], 'veine', c, { fil: h > l ? 1 : t.axe === 'x' ? 2 : 0, b: .004 });
  loc(f, t.c, t.y - .02, -dehors * (t.ep / 2 + .05), t.l + .16, .045, .16, '#5a2c22'); const v = vitre(g, E, t, {}); v.dehors = dehors; const mt = sommet(t, t.c) - .02, mil = t.y + t.h * .46;
  if (t.coulisse) { // châssis du bas qui se lève
    v.chassis = new THREE.Group(); g.add(v.chassis); loc(f, t.c, mil + .02, -.025, t.l, .045, .035); loc(f, t.c, (mil + mt) / 2, -.02, .03, mt - mil, .03); for (const [u, y, l, h] of [[0, t.y + .03, t.l - .02, .055], [0, mil - .01, t.l - .02, .045], [-t.l / 2 + .03, (t.y + mil) / 2, .045, mil - t.y], [t.l / 2 - .03, (t.y + mil) / 2, .045, mil - t.y], [0, (t.y + mil) / 2, .025, mil - t.y]]) loc(w, t.c + u, y, .025, l, h, .035, '#d8cfd6'); v.chassis.add(w.mesh(papier())); v.course = mil - t.y - .10; v.haut = 0; }
  else if (!t.depoli) { loc(f, t.c, mil, 0, t.l, .045, .045); if (t.l > .95) loc(f, t.c, (t.y + mt) / 2, 0, .035, mt - t.y, .04); }
  if (t.store) { const s = new Forme(); for (let i = 0; i < 17; i++) { const y = t.y + t.h - .06 - i * .072; s.la(t.axe === 'x' ? [t.pos - dehors * .13, y, t.c] : [t.c, y, t.pos - dehors * .13], [0, t.axe === 'x' ? 90 : 0, 0], q => q.boite([0, 0, 0], [t.l + .04, .008, .06], 'plastique', i % 2 ? '#c9c6d8' : '#9fa4c8', { r: [28, 0, 0], b: .002 })); } g.add(s.mesh(papier())); }
  return v;
}
// fenêtre en saillie des chambres : caisson de bois orangé, trois vitres
function bow(g, f, E, t) {
  const s = t.a === 'dehors' ? -1 : 1, x0 = t.pos, d = .62, y0 = t.y, y1 = t.y + t.h, z0 = t.c - t.l / 2, z1 = t.c + t.l / 2, c1 = '#c4621f', c2 = '#8f4316', X = x0 + s * d; const q = (...a) => f.quad(...a), b = (c, tl, col = c1, o = {}) => f.boite(c, tl, 'veine', col, { b: .006, ...o });
  tableau(f, { ...t, type: 'trou' }, '#6b3a24', {}); b([x0 + s * d / 2, y0 - .03, t.c], [d + .10, .06, t.l + .10], c1, { fil: 2 }); b([x0 + s * d / 2, y1 + .03, t.c], [d + .10, .06, t.l + .10], c2, { fil: 2 }); contour(f, { ...t, type: 'trou' }, -s * (t.ep / 2 + .014), c1, .11, .04, 'veine', true);
  for (const z of [z0 + .03, z1 - .03]) b([X - s * .03, (y0 + y1) / 2, z], [.07, t.h, .07], c1, { fil: 1 }); b([X - s * .02, y0 + t.h * .50, t.c], [.045, .05, t.l], c1, { fil: 2 }); b([X - s * .02, (y0 + y1) / 2, t.c], [.045, t.h, .045], c1, { fil: 1 }); for (const z of [z0 + .02, z1 - .02]) b([x0 + s * d / 2, y0 + t.h * .50, z], [d, .05, .035], c1, { fil: 0 });
  const w = new Forme(); w.quad([X, y0, z0], [X, y0, z1], [X, y1, z1], [X, y1, z0], 'uni', '#fff'); for (const z of [z0, z1]) w.quad([x0, y0, z], [X, y0, z], [X, y1, z], [x0, y1, z], 'uni', '#fff'); const mv = verre(), m = w.mesh(mv); m.userData.sansOmbre = 1; m.renderOrder = 5; g.add(m); E.boite({ c: [x0 + s * .1, (y0 + y1) / 2, t.c], h: [.05, t.h / 2, t.l / 2], corps: true, vue: false, son: 'vitre' }); return { m, u: mv.u, ouv: t, dehors: s };
}

// ── escaliers, paliers, rampes
function escaliers(f, fb, fm, E) {
  const N = '#1d1216', T = '#64281a', R = '#5a3524', FER = '#1a1a26';
  for (const m of MARCHES) { const g = m.v === 'bains' ? fb : m.v === 'grenier' ? fm : f; E.sols.push([m.x0, m.z0, m.x1, m.z1, m.y, 'escalier']); const cx = (m.x0 + m.x1) / 2, cz = (m.z0 + m.z1) / 2, l = m.x1 - m.x0, p = m.z1 - m.z0; g.boite([cx, m.y - .025, cz], [l + (m.v === 'gauche' || m.v === 'droite' ? .03 : 0), .05, p + (m.v === 'gauche' || m.v === 'droite' ? 0 : .03)], 'veine', m.v === 'centre' && l < 1.7 && m.y < 1.45 ? T : m.v === 'grenier' ? '#8a5230' : N, { fil: m.v === 'gauche' || m.v === 'droite' ? 2 : 0, b: .008 });
    if (m.v === 'centre') { if (m.y < 1.49) { g.boite([cx, m.y - .11, m.z1 - .02], [l - .3, .14, .02], 'boucle', '#5a1c14', { b: .002 }); } } if (m.v === 'bains') g.boite([cx, m.y / 2 - .02, cz], [l - .04, m.y - .05, p], 'veine', '#2a161a', { fil: 0, b: .004 }); if (m.y > .5 && m.v !== 'grenier') { const plein = m.v === 'centre' || m.v === 'bains', bas = plein ? 0 : m.y - .60, ht = m.y - .42; if (ht > bas + .05) E.boite({ c: [cx, (bas + ht) / 2, cz], h: [l / 2, (ht - bas) / 2, p / 2], corps: true, vue: false, son: 'marche' }); } }
  // salle de bains : la volée est ouverte à l'ouest, une rampe pleine empêche de prendre les marches de côté
  rampe(fb, [[-.63, 0, -5.80], [-.63, 1.36, -4.32]], R, .86, 5); for (const m of MARCHES) if (m.v === 'bains' && m.z0 < -4.2) E.boite({ c: [-.65, (m.y + .86) / 2, (m.z0 + m.z1) / 2], h: [.03, (m.y + .86) / 2, (m.z1 - m.z0) / 2], corps: true, vue: false, son: 'bois' });
  // tapis de la volée centrale, limons et palier
  for (const s of [-1, 1]) { f.la([s * .80, 0, 0], g => { const L = Math.hypot(2.56, 1.5), a = Math.atan2(1.5, 2.56) * 180 / Math.PI; g.boite([0, .70, -.08], [.05, .24, L + .2], 'veine', R, { fil: 2, r: [a, 0, 0], b: .006 }); }); rampe(f, [[s * .82, 0, 1.24], [s * .82, 1.5, -1.36]], R, .90, 7); }
  f.boite([0, 1.40, (PALIER.z0 + PALIER.z1) / 2], [1.64, .12, 1.48], 'veine', '#3b1d1a', { fil: 0 }); E.boite({ c: [0, 1.40, (PALIER.z0 + PALIER.z1) / 2], h: [.80, .06, .73], corps: true, vue: true, son: 'marche' });
  // dessous du palier fermé de planches sur les côtés : on peut s'y glisser accroupi par l'avant gauche
  for (const s of [-1, 1]) { const a = Math.atan2(1.55, 2.12) * 180 / Math.PI, L = Math.hypot(1.55, 2.12); f.la([s * 1.86, 2.26, -1.50], [0, 0, s * a], g => g.boite([0, -.12, 0], [L, .24, .05], 'veine', FER, { fil: 0, b: .006 })); f.la([s * 1.86, 2.26, -2.80], [0, 0, s * a], g => g.boite([0, -.12, 0], [L, .24, .05], 'veine', FER, { fil: 0, b: .006 })); rampe(f, [[s * .82, 1.5, -1.50], [s * 2.90, E1, -1.50]], FER, .92, 9, true);
    for (const [x, z] of [[1.30, -1.52], [2.35, -1.52], [2.35, -2.78]]) { const h = 1.5 + (x - .80) * .73 - .1; f.cyl([s * x, 0, z], [s * x, h, z], .028, .028, 'metal_peint', FER, { n: 8 }); f.cyl([s * x, h * .42, z], [s * x, h * .42 + .05, z], .042, .042, 'metal_peint', FER, { n: 8 }); f.cyl([s * x, 0, z], [s * x, .03, z], .06, .05, 'metal_peint', FER, { n: 10 }); E.boite({ c: [s * x, h / 2, z], h: [.04, h / 2, .04], corps: true, vue: false, son: 'metal' }); }
    // garde-corps invisibles des volées
    const n = 6; for (let i = 0; i < n; i++) { const x = .80 + (i + .5) * 2.12 / n, y = 1.5 + (x - .80) * .73; E.boite({ c: [s * x, y + .55, -1.46], h: [2.12 / n / 2, .55, .03], corps: true, vue: false, son: 'metal' }); } for (let i = 0; i < 6; i++) { const z = 1.2 - (i + .5) * 2.56 / 6, y = (1.2 - z) / 2.56 * 1.5; E.boite({ c: [s * .84, y + .45, z], h: [.03, .55, 2.56 / 12], corps: true, vue: false, son: 'bois' }); } }
  // demi-lune orange au pied des marches
  const P = [[0, .012, 1.24]], Nn = [[0, 1, 0]], Uv = [[0, 0]], Fc = []; for (let i = 0; i <= 18; i++) { const a = i / 18 * Math.PI; P.push([Math.cos(a) * .72, .012, 1.24 + Math.sin(a) * .62]); Nn.push([0, 1, 0]); Uv.push([Math.cos(a), Math.sin(a)]); if (i) Fc.push([0, i + 1, i]); } f.brut(P, Nn, Uv, Fc, 'boucle', '#a8431a');
  // balustrade de la mezzanine et de la trappe
  rampe(fm, [[-2.90, E1, .94], [2.90, E1, .94]], FER, .98, 26, true); E.boite({ c: [0, E1 + .5, .94], h: [2.92, .5, .04], corps: true, vue: false, son: 'metal' });
  for (const x of [-2.88, -2.0]) fm.la([x, (E1 + E2) / 2, 3.07], [Math.atan2(E2 - E1, 2.665) * 180 / Math.PI, 0, 0], g => g.boite([0, 0, 0], [.05, .20, Math.hypot(E2 - E1, 2.665)], 'veine', '#6b3a22', { fil: 2 })); for (let i = 0; i < 6; i++) { const z = 4.2 - i * .42, y = E1 + (4.40 - z) / 2.665 * (E2 - E1); E.boite({ c: [-1.98, y - .2, z], h: [.03, Math.min(1, (y - E1) / 2 + .35), .21], corps: true, vue: false, son: 'bois' }); }
}
// rampe à barreaux entre deux points
export function rampe(f, [a, b], col, h, n, fer) { const L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]); f.tube([[a[0], a[1] + h, a[2]], [b[0], b[1] + h, b[2]]], fer ? .026 : .034, fer ? 'metal_peint' : 'veine', col, { n: 8 }); if (fer) f.tube([[a[0], a[1] + .12, a[2]], [b[0], b[1] + .12, b[2]]], .016, 'metal_peint', col, { n: 6 }); else f.tube([[a[0], a[1] + h * .55, a[2]], [b[0], b[1] + h * .55, b[2]]], .018, 'veine', col, { n: 6 }); for (let i = 0; i <= n; i++) { const k = i / n, x = a[0] + (b[0] - a[0]) * k, y = a[1] + (b[1] - a[1]) * k, z = a[2] + (b[2] - a[2]) * k; f.cyl([x, y - (fer ? .02 : .1), z], [x, y + h, z], fer ? .011 : .017, fer ? .011 : .017, fer ? 'metal_peint' : 'veine', col, { n: 6 }); } }

// ── grenier : plancher, pentes de planches, pignons, poutres
function grenier(f, E) {
  const [x0, z0, x1, z1] = PIECES.grenier.b, T = TREMIE, S = PIECES.grenier.sol, yb = x => FAITAGE - PENTE * Math.abs(x), W = '#7a4f30', D = '#5a3520'; for (const [a, b, c, d] of [[x0, z0, T.x0, z1], [T.x1, z0, x1, z1], [T.x0, z0, T.x1, T.z0], [T.x0, T.z1, T.x1, z1]]) sol(f, S, a, b, c, d, E2);
  for (const s of [-1, 1]) { const X = s * 4.70, y = yb(4.70); const q = [[X, y, z0], [X, y, z1], [0, FAITAGE, z1], [0, FAITAGE, z0]], L = Math.hypot(4.70, FAITAGE - y), uv = [[z0, 0], [z1, 0], [z1, L], [z0, L]]; s < 0 ? f.quad(...q, 'planches', W, { uv }) : f.quad(q[1], q[0], q[3], q[2], 'planches', W, { uv: [uv[1], uv[0], uv[3], uv[2]] }); if (s < 0) f.quad([X, E2, z1], [X, E2, z0], [X, y, z0], [X, y, z1], 'planches', D); else f.quad([X, E2, z0], [X, E2, z1], [X, y, z1], [X, y, z0], 'planches', D);
    // le mur invisible suit la hauteur sous pente
    E.boite({ c: [s * 3.95, E2 + 1.2, (z0 + z1) / 2], h: [.75, 1.2, (z1 - z0) / 2], corps: true, vue: false, son: 'mur' }); E.boite({ c: [s * 4.75, E2 + .8, (z0 + z1) / 2], h: [.05, .8, (z1 - z0) / 2], son: 'mur' }); }
  // pignons, avec un œil-de-bœuf au sud
  const O = { type: 'arche', c: 0, l: 1.5, h: 1.5, y: E2 + 1.05, r: .75 }; for (const [z, n] of [[z0, 1], [z1, -1]]) { const N = [0, 0, n], pts = [[x0, E2], [x1, E2], [x1, yb(x1)], [0, FAITAGE], [x0, yb(x0)]]; if (n > 0) f.brut(pts.map(([x, y]) => [x, y, z]), pts.map(() => N), pts.map(([x, y]) => [y, x]), [[0, 1, 2], [0, 2, 3], [0, 3, 4]], 'planches', W); else { const c = [0, E2 + 1.80], R = .72, C = []; const bord = a => { const dx = Math.cos(a), dy = Math.sin(a); let k = 99; for (let i = 0; i < 5; i++) { const p = pts[i], q = pts[(i + 1) % 5], ex = q[0] - p[0], ey = q[1] - p[1], de = dx * ey - dy * ex; if (Math.abs(de) < 1e-9) continue; const px = p[0] - c[0], py = p[1] - c[1], t = (px * ey - py * ex) / de, u = (px * dy - py * dx) / de; if (t > 0 && u >= -1e-6 && u <= 1 + 1e-6 && t < k) k = t; } return [c[0] + dx * k, c[1] + dy * k]; }; const An = []; for (let i = 0; i < 40; i++) An.push(i / 40 * Math.PI * 2); for (const p of pts) An.push((Math.atan2(p[1] - c[1], p[0] - c[0]) + Math.PI * 2) % (Math.PI * 2)); An.sort((a, b) => a - b); for (let i = 0; i < An.length; i++) { const a = An[i], b = An[(i + 1) % An.length], P = [[c[0] + Math.cos(a) * R, c[1] + Math.sin(a) * R], bord(a), bord(b), [c[0] + Math.cos(b) * R, c[1] + Math.sin(b) * R]]; f.brut(P.map(([x, y]) => [x, y, z]), P.map(() => N), P.map(([x, y]) => [y, x]), [[0, 2, 1], [0, 3, 2]], 'planches', W); f.quad([P[0][0], P[0][1], z], [P[3][0], P[3][1], z], [P[3][0], P[3][1], z + .22], [P[0][0], P[0][1], z + .22], 'veine', '#6b3a22'); } for (const r of [0, 90]) f.boite([0, c[1], z + .06], r ? [.05, R * 2, .05] : [R * 2, .05, .05], 'veine', '#6b3a22', { fil: r ? 1 : 0 }); }
    E.boite({ c: [0, E2 + 1.7, z - n * .1], h: [4.8, 1.8, .1], son: 'mur' }); }
  // fermes : entrait et arbalétriers
  for (const z of [-5.0, -2.3, .4, 3.1, 5.6]) { for (const s of [-1, 1]) { const a = Math.atan(PENTE) * 180 / Math.PI, L = 4.7 / Math.cos(Math.atan(PENTE)); f.la([s * 2.35, yb(2.35) - .10, z], [0, 0, -s * a], g => g.boite([0, 0, 0], [L, .18, .14], 'veine', '#6b4226', { fil: 0 })); } f.boite([0, E2 + 2.35, z], [3.4, .16, .14], 'veine', '#6b4226', { fil: 0 }); } f.boite([0, FAITAGE - .12, (z0 + z1) / 2], [.16, .20, z1 - z0], 'veine', '#5a3520', { fil: 2 });
  // garde-corps de la trappe
  const c = '#6b3a22'; rampe(f, [[T.x1 + .04, E2, T.z0], [T.x1 + .04, E2, T.z1]], c, .9, 8); rampe(f, [[T.x0, E2, T.z1 + .04], [T.x1, E2, T.z1 + .04]], c, .9, 3); E.boite({ c: [T.x1 + .04, E2 + .45, (T.z0 + T.z1) / 2], h: [.04, .45, (T.z1 - T.z0) / 2], corps: true, vue: false, son: 'bois' }); E.boite({ c: [(T.x0 + T.x1) / 2, E2 + .45, T.z1 + .04], h: [.5, .45, .04], corps: true, vue: false, son: 'bois' });
}
