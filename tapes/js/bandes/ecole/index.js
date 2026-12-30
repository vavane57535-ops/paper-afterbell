/* L'ÉCOLE COMMUNE. Même bâtiment pour l'introduction (« abandon ») et pour la cassette 02 (« bal »).
   const B = await construitEcoleCommune({ scene, lum, espace, etat: 'abandon' | 'bal', pieces: [noms], base })
   Options : murees [ids d'ouvertures bouchées], sansPortes [ids de portes laissées à un autre], meubles: false, veto(piece, nom, x, z) → true pour ne pas poser un meuble,
             portail: 'ferme' | 'ouvert' | false, rue: true | 'foret' | false, ciel: bool. Ouvertures et noms : plan.js. */
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier, verre } from '../../noyau/papier.js';
import { commun, NP } from '../../noyau/lumiere.js';
import { PIECES, NOMS, OUVERTURES, OUV, REPERES, LAMPES, PATIO, RUE } from './plan.js';
import { chargeEcole, Tas, matObjet, nomsEcole } from './paquet.js';
import { construitCoque, ep } from './coque.js';
import { construitPortes, portePeinte, CADRES } from './portes.js';
import { construitLampes, majLampes, pointsDe } from './lampes.js';
import { construitMeubles } from './meubles.js';
import { construitDehors, TERRAIN } from './dehors.js';
import { melange } from './outil.js';
export { chargeEcole, Tas, maille, matObjet, place, existe, tailleDe, nomsEcole } from './paquet.js';
export { PIECES, OUVERTURES, OUV, REPERES, PATIO, TERRAIN, nappeSur, melange };
import { nappeSur } from './meubles.js';
const V = THREE.Vector3, REG = ['patio', 'cour', 'dehors', 'toits'], AIR = new Set(REG);
const CADRE_FENETRE = { hall: '#e6d8bf', biblio: '#5a3424', direction: '#5a3424', alice: '#4a3040', gym: '#8d96a2', cuisine: '#dfe6e6', toilettes: '#dfe6e6' };
let simple; const matCoque = () => simple ||= papier({ simple: true });

export async function construitEcoleCommune(o) { await chargeEcole(o.base || 'res/'); return construitSync(o); }
// la même chose sans attendre, si chargeEcole(base) a déjà été attendu
export function construitSync(o) {
  const { scene, lum, espace } = o, vieux = o.etat !== 'bal', B = { etat: vieux ? 'abandon' : 'bal', groupes: {}, portes: {}, cachettes: [], lampes: {}, platines: [], fenetres: [], reperes: REPERES, voisines: {}, espace, t: 0, utiles: new Set(), visiblesNoms: [] }, demandes = (o.pieces || NOMS).filter(k => PIECES[k]), faites = new Set(demandes), murees = new Set(o.murees || (vieux ? ['couloir_alice'] : []));
  const n0 = { sols: espace.sols.length, pieces: espace.pieces.length, passages: espace.passages.length }, b0 = new Set(espace.boites), formes = {}, douces = {}, vitres = {}, tas = {}; scene.userData.groupes ||= [];
  const K = B.K = { scene, lum, espace, etat: B.etat, vieux, B, faites, pieces: PIECES, regions: new Set(['patio', 'cour', 'dehors']), sans: new Set(o.sansPortes || []), exterieurs: [], divers: [], fenetres: B.fenetres, cadres: Object.fromEntries(NOMS.map(k => [k, CADRE_FENETRE[k] || '#e2ddd0'])), cadresPorte: CADRES, portePeinte, veto: o.veto, ton: vieux ? [.80, .76, .70] : null, vx: (c, k = .22) => vieux ? melange(c, '#7d766a', k) : c, matVerre: verre({ buee: vieux ? .30 : .05 }),
    portail: o.portail ?? (vieux ? 'ouvert' : 'ferme'), rue: o.rue ?? !vieux, ciel: o.ciel ?? !vieux,
    groupe: n => { if (!B.groupes[n]) { const g = B.groupes[n] = new THREE.Group(); g.name = 'ecole:' + n; scene.add(g); scene.userData.groupes.push(g); } return B.groupes[n]; }, F: k => formes[k] ||= new Forme(), Fm: k => douces[k] ||= new Forme(), V: k => vitres[k] ||= new Forme(), tas: k => tas[k] ||= new Tas(vieux), lampesDe: k => (LAMPES[k] || []).flatMap(pointsDe) };
  const la = k => PIECES[k] ? faites.has(k) : true; K.ouv = OUVERTURES.filter(t => !murees.has(t.id) && (la(t.a) || la(t.b))); K.trousDe = (k, w) => K.ouv.filter(t => t.axe === w.axe && Math.abs(t.pos - w.pos) < .01 && (t.a === k || t.b === k));
  for (const k of faites) K.groupe(k); for (const k of REG) K.groupe(k);
  // une ouverture vers une pièce absente est un renfoncement fermé, pas un passage
  const ferme = K.ouv.filter(t => !la(t.a) || !la(t.b)); for (const t of ferme) { if (t.type === 'porte') K.sans.add(t.id); }
  construitCoque(K); for (const t of ferme) if (t.type !== 'fenetre') { const m = t.y + t.h / 2, h = [t.axe === 'x' ? .05 : t.l / 2, t.h / 2, t.axe === 'x' ? t.l / 2 : .05]; espace.boite({ c: t.axe === 'x' ? [t.pos, m, t.c] : [t.c, m, t.pos], h, son: 'mur' }); }
  construitPortes(K); construitLampes(K); construitDehors(K); if (o.meubles !== false) construitMeubles(K);
  if (K.tombes) for (const k in K.tombes) if (o.gravats !== false) K.tombes[k].forEach(([x, z, r], i) => { const n = ['dalles_tombees', 'dalles_tombees_1', 'dalles_tombees_4', 'dalles_tombees_5'][i % 4]; if (nomsEcole().includes(n)) K.tas(k).pose(n, [x, .045, z], r, .8, [.72, .68, .6]); });
  // tout l'immobile d'une pièce : une coque, un tas de meubles, ses images, ses vitres
  for (const k in formes) if (formes[k].n) K.groupe(k).add(formes[k].mesh(matCoque())); for (const k in douces) if (douces[k].n) K.tas(k).forme(douces[k]); for (const k in tas) if (tas[k].L.length) tas[k].mailles(K.groupe(k)); for (const k in vitres) if (vitres[k].n) { const m = vitres[k].mesh(K.matVerre); m.renderOrder = 2; m.userData.sansOmbre = 1; K.groupe(k).add(m); }
  B.pieces = [...faites].map(nom => ({ nom, x0: PIECES[nom].b[0], z0: PIECES[nom].b[1], x1: PIECES[nom].b[2], z1: PIECES[nom].b[3], y0: 0, y1: PIECES[nom].h })); B.pieces.push({ nom: 'patio', x0: PATIO[0], z0: PATIO[1], x1: PATIO[2], z1: PATIO[3], y0: 0, y1: 12 }, { nom: 'cour', x0: -22, z0: 0, x1: 26, z1: 16.4, y0: 0, y1: 12 }); espace.range(); scene.updateMatrixWorld(true);
  // voisinage : ce que l'on voit d'une pièce à l'autre, à travers chaque ouverture
  const lie = (a, b, t) => { const A = t.a === a ? -1 : 1, u0 = t.c - t.l / 2, u1 = t.c + t.l / 2, q = t.axe === 'x' ? (u, y) => [t.pos, y, u] : (u, y) => [u, y, t.pos]; (B.voisines[a] ||= []).push({ vers: b, t, P: [q(u0, t.y), q(u1, t.y), q(u1, t.y + t.h), q(u0, t.y + t.h)], porte: t.type === 'porte' ? t.id : null, A }); }; for (const t of K.ouv) if (la(t.a) && la(t.b)) { lie(t.a, t.b, t); lie(t.b, t.a, t); }
  const mienne = lum.utile; lum.utile = l => (!mienne || mienne(l)) && (!l.nom?.startsWith?.('ecole_') || B.utiles.has(l.piece));
  // ombres : une lampe ne redessine que les pièces que sa lumière peut atteindre, d'ouverture en ouverture (une porte pleine fermée l'arrête, mais la pièce de l'autre côté compte encore : le mur commun peut être à elle), et trois faces par image au plus
  lum.parImage = o.parImage ?? 3; scene.userData.chauffe = true; const pres = (p, t, r) => { const u = t.axe === 'x' ? p.z : p.x, w = t.axe === 'x' ? p.x : p.z; return Math.hypot(w - t.pos, Math.max(0, Math.abs(u - t.c) - t.l / 2)) < r; };
  const atteint = lum.atteint = l => { if (l.type === 'lune') return null; if (l.vuA === lum.tour) return l.vuS; let ici = espace.piece(l.p.x, l.p.z, Math.max(.1, l.p.y - 1.2)); if (!B.groupes[ici]) ici = 'cour'; const S = new Set(), P = new Set(), pile = [ici]; while (pile.length) { const k = pile.pop(); if (P.has(k)) continue; P.add(k); if (AIR.has(k)) { for (const q of REG) if (!P.has(q)) pile.push(q); } for (const v of B.voisines[k] || []) if (pres(l.p, v.t, l.portee + .4)) { for (const g of [B.groupes['o:' + v.t.id], B.groupes[v.vers]]) if (g) S.add(g); if (!v.porte || ouverte(B, v.porte) || vitree(B, v.porte)) pile.push(v.vers); } } for (const k of P) if (B.groupes[k]) S.add(B.groupes[k]); if (B.groupes.toits) S.add(B.groupes.toits); l.vuA = lum.tour; return l.vuS = S; };
  // la lune n'éclaire que dehors et près des fenêtres : ailleurs, rien de ce qui bouge ne change son ombre. La carte couvre toute l'école, on ne la refait pas plus de vingt fois par seconde
  const jour = K.ouv.filter(t => (AIR.has(t.a) || AIR.has(t.b)) && la(t.a) && la(t.b)); let tl = -9, ecart = .05; B.lunaire = (p, e = .05) => { const L = lum.liste.find(l => l.type === 'lune' && l.concerne), aval = t => !L || (t.axe === 'x' ? (p.x - t.pos) * L.d.x : (p.z - t.pos) * L.d.z) > -.6, k = espace.piece(p.x, p.z, Math.max(.1, p.y - .8)); if (!(AIR.has(k) || !PIECES[k] || jour.some(t => (t.a === k || t.b === k) && aval(t) && pres(p, t, 4)))) return false; ecart = e; if (B.t - tl < e && B.t >= tl) { B.lunaireDu = true; return false; } tl = B.t; return true; };
  // « p_secours » et « secours » désignent la même porte ; ces doublons ne sont pas parcourus par for…in
  for (const n of Object.keys(B.portes)) Object.defineProperty(B.portes, 'p_' + n, { value: B.portes[n], enumerable: false });
  B.visibles = cam => visibles(B, cam);
  B.maj = (dt, cam) => { if (B.lunaireDu && !(B.t - tl < ecart && B.t >= tl)) { B.lunaireDu = false; tl = B.t; for (const l of lum.liste) if (l.type === 'lune' && l.concerne) l.salit(); } cam.updateMatrixWorld(); const S = visibles(B, cam), F = B.force ? new Set([...S, ...B.force]) : S; B.visiblesNoms = [...F]; B.utiles.clear(); for (const k of F) { B.utiles.add(k); for (const v of B.voisines[k] || []) if (!v.porte || ouverte(B, v.porte) || vitree(B, v.porte)) B.utiles.add(v.vers); } for (const k in B.groupes) if (!k.startsWith('o:')) B.groupes[k].visible = !!B.tout || F.has(k); for (const t of K.ouv) { const g = B.groupes['o:' + t.id]; if (g) g.visible = !!B.tout || F.has(t.a) || F.has(t.b); } majLampes(B, dt); for (const p of B.platines) { p.v += ((p.tourne ? 3.49 : 0) - p.v) * Math.min(1, dt * 2.5); if (p.v > .001) for (const d of p.disques) d.rotation.y -= p.v * dt; } };
  // lumière de fond : { nom: [r, g, b], defaut, dehors } ; sans argument, un réglage convenable. « fond » d'une pièce multiplie le tout
  B.ambiante = (T = {}, force = 1) => { const L = [...faites, 'patio'], d = T.defaut || (vieux ? [.030, .033, .040] : [.135, .118, .104]), dehors = T.dehors || (vieux ? [.050, .046, .050] : [.055, .060, .105]); L.slice(0, NP).forEach((k, i) => { const b = PIECES[k]?.b || PATIO, c = T[k] || (k === 'patio' ? dehors : d.map((x, j) => x * PIECES[k].fond[j])); commun.uPieces.value[i].set(...b); commun.uPieceY.value[i].set(-1, k === 'patio' ? 12 : PIECES[k].h + .7); commun.uPAmb.value[i].set(c[0] * force, c[1] * force, c[2] * force, 0); }); commun.uNP.value = Math.min(NP, L.length); commun.uPAmb.value[NP].set(dehors[0] * force, dehors[1] * force, dehors[2] * force, 0); };
  B.ouvre = (id, k = 1.5) => { for (const n of [id, id + '_b']) if (B.portes[n]) { B.portes[n].a = B.portes[n].cible = k; B.portes[n].pose(); } };
  B.libere = () => { lum.utile = mienne; lum.parImage = 0; if (lum.atteint === atteint) lum.atteint = null; for (const q of B.toutes) lum.retire(q.l); for (const b of [...espace.boites]) if (!b0.has(b)) espace.retire(b); espace.sols.splice(n0.sols); espace.pieces.splice(n0.pieces); espace.passages.splice(n0.passages); const G = Object.values(B.groupes); for (const g of [...G, ...K.divers]) { scene.remove(g); g.traverse(m => { if (m.isMesh) { m.geometry.dispose(); if (m.userData.ciel) { m.material.u.uImage.value.dispose(); m.material.dispose(); } } }); } scene.userData.groupes = scene.userData.groupes.filter(g => !G.includes(g)); B.groupes = {}; espace.range(); };
  return B;
}
const ouverte = (B, id) => (B.portes[id]?.a ?? 1) > .015 || (B.portes[id + '_b']?.a ?? 0) > .015, vitree = (B, id) => !!B.portes[id]?.vitre;
const MVP = new THREE.Matrix4(), Q = new THREE.Vector4(), PLEIN = [-1, -1, 1, 1], O = new V();
function ecran(P) { let a = 9, b = 9, c = -9, d = -9, der = 0; for (const p of P) { Q.set(p[0], p[1], p[2], 1).applyMatrix4(MVP); if (Q.w < .05) { der++; continue; } const x = Q.x / Q.w, y = Q.y / Q.w; a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); d = Math.max(d, y); } return der === 4 ? null : der ? PLEIN : [a, b, c, d]; }
function visibles(B, cam) {
  MVP.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); O.setFromMatrixPosition(cam.matrixWorld); let ici = B.espace.piece(O.x, O.z, Math.max(0, O.y - 1.2)); if (!B.groupes[ici]) ici = O.z > -4 ? 'cour' : 'dehors'; const S = new Set(), vu = {}, pile = [[ici, PLEIN, null, 0]]; let n = 0;
  while (pile.length && n++ < 400) { const [k, r, vient, prof] = pile.pop(); S.add(k); if (AIR.has(k)) { S.add('toits'); if (k !== 'patio') { S.add('cour'); S.add('dehors'); } } if (prof > 9) continue; const suite = !AIR.has(k) ? B.voisines[k] : k === 'patio' ? [...B.voisines.patio || [], ...B.voisines.toits || []] : ['cour', 'dehors', 'toits'].flatMap(q => B.voisines[q] || []);
    for (const x of suite || []) { if (x.t === vient) continue; if (x.porte && !ouverte(B, x.porte) && !vitree(B, x.porte)) continue; const t = x.t, dx = t.axe === 'x' ? Math.abs(O.x - t.pos) : Math.max(0, Math.abs(O.x - t.c) - t.l / 2), dz = t.axe === 'x' ? Math.max(0, Math.abs(O.z - t.c) - t.l / 2) : Math.abs(O.z - t.pos), e = Math.hypot(dx, dz) < .9 ? PLEIN : ecran(x.P); if (!e) continue; const m = .01, q = [Math.max(r[0], e[0] - m), Math.max(r[1], e[1] - m), Math.min(r[2], e[2] + m), Math.min(r[3], e[3] + m)]; if (q[2] - q[0] < .004 || q[3] - q[1] < .004) continue; const u = vu[x.vers]; if (u) { if (q[0] >= u[0] - .001 && q[1] >= u[1] - .001 && q[2] <= u[2] + .001 && q[3] <= u[3] + .001) continue; q[0] = Math.min(q[0], u[0]); q[1] = Math.min(q[1], u[1]); q[2] = Math.max(q[2], u[2]); q[3] = Math.max(q[3], u[3]); } vu[x.vers] = q; pile.push([x.vers, q, u ? null : x.t, prof + 1]); } }
  return S;
}
