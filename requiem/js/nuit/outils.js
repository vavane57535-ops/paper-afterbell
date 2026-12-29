// Ce que toutes les missions partagent : portes, provisions, papiers, traces de ce qui s'est passé avant.
import * as THREE from 'three';
import { Monde } from '../monde.js';
import { ang, clamp, lisse } from '../etres.js';
import { NOTES } from './textes.js';
export const V3 = THREE.Vector3, v = (x, y, z) => new V3(x, y, z), deg = Math.PI / 180, hasard = l => l[Math.random() * l.length | 0], entre = (x, y) => x + Math.random() * (y - x);
export { ang, clamp, lisse };
let trousse = null; export async function emprunte(S) { trousse ||= Monde.charge(S.jeu.rendu.R, 'nuit_objets', 'res/lieux/', { affiches: false }).catch(e => { trousse = null; console.warn('trousse', e.message); return null; }); const T = await trousse, O = S.monde.objets; if (T) for (const n in T.objets) O[n] ??= T.objets[n]; }
export const a2 = (S, n) => S.monde.objets[n]; // le lieu connaît-il cet objet ?
// ── portes ── nom : repère du gond. o : {m modèle, l largeur, v verrouillée (texte), cle, ouvert, sens}
export function porte(S, nom, o = {}) { const q = S.monde.reperes[nom]; if (!q) return console.warn('gond inconnu', nom); return S.porte(o.id || nom, new V3(...q.p), q.r, { modele: o.m || 'porte_simple', l: o.l || 1.1, verrouillee: !!o.v, verrou: o.v, cle: o.cle, ouvert: o.ouvert, sens: o.sens, plus: o.plus }); }
export const portes = (S, L) => { for (const [n, m, l, o] of L) porte(S, n, { m, l, ...o }); };
export const cachettes = (S, L, o = {}) => { for (const n of L) { const q = S.monde.reperes[n]; if (q) S.cachette(n, new V3(...q.p), q.r, { modele: o.m || 'casier_cachette', boite: o.boite || [.66, 2, .5], oeil: o.oeil || 1.4, plus: o.plus }); } };
// ── provisions : chacun trouve les siennes, personne ne vole personne ──
const PROV = { pile: ['piles', 'pile', 'Prendre la pile', 'Pile (R)'], fusee: ['fusees', 'fusee', 'Prendre la fusée', 'Fusée (G)'], soin: ['soins', 'soin', 'Prendre le bandage', 'Bandage (H)'] };
export function butin(S, id, sorte, p, r = Math.random() * 6) { const q = PROV[sorte], J = S.jeu.joueur, o = S.objet('b.' + id, { modele: a2(S, q[1]) ? q[1] : undefined, p, r, portee: 1.8, large: .5, texte: q[2], prio: .2, moi(S, o, J) { J.prend(q[0]); J.pris.add(o.id); o.actif = false; if (o.m) o.m.visible = false; S.jeu.son.joue('ramasse', { v: .7 }); S.hud.info(q[3], 0, 1.6); }, maj(o) { const pr = S.jeu.joueur?.pris.has(o.id); if (o.actif === !!pr) { o.actif = !pr; if (o.m) o.m.visible = !pr; } } }); if (J?.pris.has(o.id)) { o.actif = false; if (o.m) o.m.visible = false; } return o; }
// ── papiers : on lit debout, dans le noir, sans que rien ne s'arrête ──
export function papier(S, id, p, texte, de = '', o = {}) { return S.objet('n.' + id, { modele: o.m === undefined ? 'papier' : o.m, p, r: o.r ?? Math.random() * 6, portee: 1.9, large: .5, texte: o => S.jeu.hud.lit && S.lu === o.id ? 'Reposer' : (o.def.titre || 'Lire'), titre: o.titre, moi(S, q) { if (S.jeu.hud.lit) { S.jeu.hud.note(null); S.lu = null; return; } S.lu = q.id; S.luP = q.p.clone(); S.jeu.hud.note(texte, de); o.moi?.(S, q); }, fait: o.fait }); }
// un papier du carnet : son texte est dans textes.js, et tout ce qu'on a lu une fois se relit avec (J)
export function note(S, id, k, p, o = {}) { const N = NOTES[k]; if (!N) return console.warn('papier inconnu', k); return papier(S, id, p, N.x, N.de ? '— ' + N.de : '', { titre: 'Lire', ...o, moi(S, q) { S.demande('_lu', { k }); o.moi?.(S, q); } }); }
export function majPapier(S) { if (S.lu && S.jeu.hud.lit && S.luP.distanceTo(S.jeu.joueur.e.p) > 2.6) { S.jeu.hud.note(null); S.lu = null; } }
// ── un objet unique, partagé : clé, fragment ── var : clé de l'état commun
export function unique(S, id, o) { return S.objet(id, { portee: 1.9, large: .55, prio: .6, ...o, texte: o.texte, si: o.si, non: o.non, duree: o.duree, fait(S, q, j) { S.etatObjet(id, { actif: 0, cache: 1 }); if (o.var) S.mets(o.var, o.val ?? 1); S.sonA(o.son || 'clef', q.p); if (o.dit) S.evenement('info', { t: (j?.pseudo && S.joueurs().length > 1 ? j.pseudo + ' : ' : '') + o.dit }); o.fait?.(S, q, j); } }); }
// ── un appui long : vanne, chaîne, treuil. L'avancée ne se perd pas ──
export function effort(S, id, o) { return S.objet(id, { portee: 1.9, geste: 'pousse', perd: 0, ...o, fait(S, q, j) { S.etatObjet(id, { actif: 0, fini: 1 }); o.fait?.(S, q, j); } }); }
// ── le sang ──
export const chemin = (S, L, l = .6) => { const T = S.jeu.traces, P = L.map(q => Array.isArray(q) ? v(...q) : S.pos(q).clone()); for (let i = 1; i < P.length; i++) T.trainee(P[i - 1], P[i], l); };
export const flaque = (S, p, r = .8) => S.jeu.traces.flaque(Array.isArray(p) ? v(...p) : p, r);
export const mot = (S, t, p, an, h = .3, o) => S.jeu.traces.ecritMur(t, Array.isArray(p) ? v(...p) : p, an, h, o);
export const mains = (S, p, an, n = 4) => { for (let i = 0; i < n; i++) S.jeu.traces.mur(Math.random() < .3 ? 'mainT' : 'main', (Array.isArray(p) ? v(...p) : p.clone()).add(v(Math.cos(an) * entre(-.7, .7), entre(-.5, .4), -Math.sin(an) * entre(-.7, .7))), an, entre(.17, .24), { rot: entre(-.6, .6) }); };
export const deco = (S, n, p, r = 0, o = {}) => { if (!a2(S, n)) return null; const m = S.monde.objet(n, { p: Array.isArray(p) ? p : p.toArray(), r }); if (o.e) m.scale.setScalar(o.e); if (o.boite) S.phys.boite({ c: m.position.clone().setY(m.position.y + o.boite[1] / 2), h: v(o.boite[0] / 2, o.boite[1] / 2, o.boite[2] / 2), r, vue: o.boite[1] > 1.2 }); return m; };
// ── lumières posées ──
export const lumiere = (S, id, p, c, f, r, o = {}) => S.jeu.lampes.set(id, { p: Array.isArray(p) ? v(...p) : p.clone(), c: new THREE.Color(c), f, r, ...o });
export const eteint = (S, id) => S.jeu.lampes.delete(id);
// l'équipe est-elle là ?
export const reunis = (S, p, r = 7) => S.joueurs(true).every(j => j.p.distanceTo(p) < r);
export const manque = S => S.joueurs().length > 1 ? 'Attendez que tout le monde soit là.' : 'Pas maintenant.';
// joueurs de l'hôte dans une boîte (x0,z0)-(x1,z1)
export const dans = (S, x0, z0, x1, z1, y) => S.joueurs(true).filter(j => j.p.x > x0 && j.p.x < x1 && j.p.z > z0 && j.p.z < z1 && (y === undefined || Math.abs(j.p.y - y) < 2));
export const ici = (S, x0, z0, x1, z1) => { const p = S.moi?.p; return p && p.x > x0 && p.x < x1 && p.z > z0 && p.z < z1; };
// ── ce que voit la chose : un faisceau attaché à ses yeux ──
export function regardLumineux(S, x, o = {}) { const J = S.jeu, k = 'oeil.' + x.id; if (!x.perso || x.mort || x.a('invisible')) { J.lampes.delete(k); if (x.faisO) x.faisO.visible = false; return; } const F = x.perso.visee?.(); if (!F) return; x.cl = (x.cl ?? entre(3, 6)) - (o.dt || .016); if (x.cl < 0) x.cl = entre(3, 8); const cl = x.cl < .16 ? 0 : 1, d = (x.dO ||= F.d.clone()); const vis = x.vise.lengthSq() > .01 ? x.vise.clone().sub(F.c).normalize() : v(Math.sin(x.rb), -.16, Math.cos(x.rb)).normalize(); d.lerp(vis, lisse(5, o.dt || .016)).normalize(); const p = F.c.clone().addScaledVector(d, F.r * (o.avance ?? 1.1)); J.lampes.set(k, { p, c: o.c || JAUNE, f: (o.f ?? 9) * cl, r: o.r ?? 20, dir: d.clone(), ang: o.ang ?? .34, prio: 30 }); if (!x.faisO) { x.faisO = J.effets.faisceau(o.c || JAUNE); J.scene3.add(x.faisO); (x.sons ||= []).push({ stop: () => x.faisO?.removeFromParent() }); } x.faisO.visible = !!cl; x.faisO.position.copy(p); x.faisO.lookAt(p.clone().add(d)); }
const JAUNE = new THREE.Color('#ffcf3a');
// ── sonnerie, radio, tout ce qui tourne jusqu'à ce qu'on l'arrête (chez tout le monde) ──
export function boucle(S, id, n, p, oui, o = {}) { const B = S.boucles ||= new Map(), b = B.get(id); if (oui && !b) B.set(id, S.jeu.son.joue(n, { p: p.clone ? p.clone() : v(...p), boucle: true, ...o }) || { stop() { } }); else if (!oui && b) { b.stop(o.f ?? .1); B.delete(id); } }
export const finBoucles = S => { S.boucles?.forEach(b => b.stop?.(.2)); S.boucles?.clear(); };

// tirage propre à la partie : le même pour tout le monde
export const sort = (S, k, n) => { const x = Math.sin((S.v.graine || .37) * 917.3 + k * 78.233) * 43758.5453; return Math.floor((x - Math.floor(x)) * n); };
// un morceau du collier
export function fragment(S, f, p, o = {}) { const N = ['hopital', 'ferme', 'foret', 'montagne', 'labo', 'abysses'].indexOf(f) + 1; return unique(S, 'fragment', { modele: a2(S, 'frag' + N) ? 'frag' + N : 'cristal', p, portee: 2, large: .6, prio: 1, duree: o.duree ?? 1.4, geste: 'ramasse', son: 'fragment', texte: 'Prendre le fragment', eclaire: { c: '#ff2a3a', f: .8, r: 3.2, dec: [0, .25, 0] }, ...o, fait(S, q, j) { S.mets('frag', { ...S.v.frag, [f]: 1 }); S.jeu.lampes.delete('o.fragment'); S.evenement('fragment', { f, id: j?.id }); o.fait?.(S, q, j); } }); }
// tout le monde est sorti (ou presque : on n'attend pas éternellement)
export function sortie(S, dt, dehors, vers, t = 16) { const D = S.joueurs(true), n = D.filter(dehors).length, L = S.loc; if (n) L.sort = (L.sort || 0) + dt; if (n && (n === D.length || L.sort > t) && !L.parti) { L.parti = 1; vers(); } }
// une frayeur montée à la main : quelqu'un, là, tout près, un instant
export function surgit(S, n, p, ry, o = {}) { const J = S.jeu, P = J.peur, e = P.montre(n, p, ry, { geste: 'agrippe', humeur: 'gouffre', ...o }); if (!e) return; const son = J.son; son.joue('sursaut', { v: 1 }); if (o.cri !== 0) son.joue(o.cri || 'cri_aigu', { v: .95 }); J.secoue(o.sec ?? 1.1); P.choc(1); if (o.flash !== 0) J.eclair(J.cam.position.clone().add(v(0, -.35, 0)), '#ffd9c0', 1.5, o.t || .55); const t1 = o.t || .55; P.joue((dt, t) => { e.vise.copy(J.cam.position); if (o.vers) { const d = J.cam.position.clone().setY(e.p.y).sub(e.p), l = d.length(); if (l > .85) e.p.addScaledVector(d, Math.min(1, dt * o.vers / l)); } return t > t1 && (J.joueur.panne = Math.max(J.joueur.panne || 0, o.noir ?? .45), true); }, [e], o.fin); return e; }
export const pres = (S, p, r) => S.jeu.joueur.e.p.distanceTo(Array.isArray(p) ? v(...p) : p) < r;
// ce qu'une créature tient en main (chez tout le monde)
const eu = new THREE.Euler(), qt = new THREE.Quaternion(), dv = new V3();
export function tenu(S, x, n, r = [-Math.PI / 2, 0, 0], d = [0, 0, 0], os = 'main_D') { if (!x?.perso || !a2(S, n)) return; let m = x.mTenu; if (!m || m.lieu !== S.monde) { m = x.mTenu = S.monde.objet(n, {}); m.lieu = S.monde; const M = S.monde; (x.sons ||= []).push({ stop: () => M.retire(m) }); } const b = x.perso.os.get(os); if (!b) return; m.visible = !x.masque && x.perso.racine.visible; b.getWorldPosition(m.position); b.getWorldQuaternion(m.quaternion).multiply(qt.setFromEuler(eu.set(...r))); m.position.add(dv.set(...d).applyQuaternion(m.quaternion)); }
// un trou dans le sol : du noir, et rien dessous
export function gouffre(S, p, l, h, r = 0) { const m = new THREE.Mesh(new THREE.PlaneGeometry(l, h), new THREE.MeshBasicMaterial({ color: 0 })); m.rotation.set(-Math.PI / 2, 0, r); m.position.copy(p).y += .025; S.jeu.scene3.add(m); (S.gouffres ||= []).push(m); return m; }
export const finGouffres = S => { S.gouffres?.forEach(m => { m.removeFromParent(); m.geometry.dispose(); m.material.dispose(); }); S.gouffres = null; };
// un mur de noir plein : ça ne se traverse pas, et ça ne se voit pas venir
export function murNoir(S, id, p, l, h, r = 0) { const M = S.noirs ||= new Map(); if (M.has(id)) return; const m = new THREE.Mesh(new THREE.PlaneGeometry(l, h), new THREE.MeshBasicMaterial({ color: 0, side: THREE.DoubleSide })); m.position.copy(p).y += h / 2 - 2; m.rotation.y = r; S.jeu.scene3.add(m); M.set(id, { m, b: S.phys.boite({ c: m.position.clone(), h: v(l / 2, h / 2, .25), r, vue: true, nav: true }) }); }
export function leveNoir(S, id) { const q = S.noirs?.get(id); if (!q) return; S.noirs.delete(id); S.phys.retire?.(q.b); q.b.actif = false; let t = 0; const J = S.jeu; q.m.material.transparent = true; J.tics.add(function f(dt) { t += dt; q.m.material.opacity = Math.max(0, 1 - t / 2.5); if (t > 2.5) { J.tics.delete(f); q.m.removeFromParent(); q.m.geometry.dispose(); q.m.material.dispose(); } }); }
export const finNoirs = S => { S.noirs?.forEach(q => { q.m.removeFromParent(); q.m.geometry.dispose(); q.m.material.dispose(); }); S.noirs = null; };
// un objet porté, vu de ses propres yeux
const de = new V3();
export function enVue(S, n, d = [-.3, -.36, -.62], r = [0, 0, 0]) { let m = S.enV; if (m && (m.nom2 !== n || m.lieu !== S.monde)) { m.lieu.retire?.(m); m = S.enV = null; } if (!n || !a2(S, n)) return null; if (!m) { m = S.enV = S.monde.objet(n, {}); m.nom2 = n; m.lieu = S.monde; } const C = S.jeu.cam, J = S.jeu.joueur, b = Math.min(1, J.e.vit / 4), t = S.t * 7; de.set(d[0] + Math.sin(t) * .012 * b, d[1] + Math.abs(Math.cos(t)) * .018 * b, d[2]).applyQuaternion(C.quaternion); m.position.copy(C.position).add(de); m.quaternion.copy(C.quaternion).multiply(qt.setFromEuler(eu.set(r[0], r[1], r[2] + Math.sin(t) * .06 * b))); m.visible = !J.capt && !J.mort; return m; }
