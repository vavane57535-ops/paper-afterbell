// Fiches des monstres : leur corps (données partagées) et leur façon de chasser (calculée chez l'hôte).
import * as THREE from 'three';
import { ang, clamp } from './etres.js';
const V3 = THREE.Vector3, a = new V3(), b = new V3(), c = new V3();
// quelqu'un me regarde-t-il ? (regard réel de chaque joueur, murs compris)
export function regarde(S, e, demi = .82, max = 32) { const h = e.H * .62; for (const j of S.joueurs(true)) { if (j.a('cache')) continue; const dx = e.p.x - j.p.x, dz = e.p.z - j.p.z, d = Math.hypot(dx, dz); if (d > max) continue; if (d > 1 && Math.abs(ang(Math.atan2(dx, dz) - j.ry)) > demi) continue; a.copy(j.p).setY(j.p.y + 1.4); if (S.phys.vue(a, b.copy(e.p).setY(e.p.y + h)) || S.phys.vue(a, b.setY(e.p.y + e.H * .9))) return j; } return null; }
// la lampe de quelqu'un est-elle braquée dessus ? rend 0, 1, ou 2 si le faisceau est concentré (clic droit)
export function eclaire(S, e, max = 15) { let m = 0; for (const j of S.joueurs(true)) { if (!j.a('lampe')) continue; const d = j.p.distanceTo(e.p); if (d > max) continue; a.copy(j.p).setY(j.p.y + 1.35); b.copy(e.p).setY(e.p.y + e.H * .6); c.copy(j.vise).sub(j.tete).normalize(); const u = b.clone().sub(a).normalize(); if (d > .8 && c.dot(u) < (j.a('vise') ? .93 : .86)) continue; if (!S.phys.vue(a, b)) continue; m = Math.max(m, j.a('vise') ? 2 : 1); } return m; }
export const plusPres = (S, p, max = 99) => { let m = null, d = max; for (const j of S.joueurs(true)) { const q = j.p.distanceTo(p); if (q < d) { d = q; m = j; } } return m && [m, d]; };
// corps : ce que tout le monde doit voir pareil
export const CORPS = {
  belier: { modele: 'belier', nom: 'Le Bélier Noir', trait: .16, sous: 1.5, r: .55, poids: 8, lourd: 1, saccade: 14, sang: .5, allure: 'bete', humeur: 'rage', cri: 'hurle', criRepere: 'hurle', criDoute: 'gronde', aura: 26, face: 1.5, mise: 'os_brises', visage: .02 },
  controle: { modele: 'eleve1', nom: '', controle: 1, r: .26, saccade: 8, tic: .6, sang: .75, allure: 'raide', cri: 'cri_etouffe', criRepere: 'os_craque', pas: 'pas_dur', aura: 9, tete: [.15, 0, .5] },
  sourire: { modele: 'miller', nom: 'Le Sourire', r: .3, saccade: 13, tic: .35, humeur: 'rictus', yeux: .5, horrible: 1, cri: 'rire_grave', criRepere: 'rire_grave', aura: 22 },
  koshi: { modele: 'koshi', nom: 'Koshi', r: .3, saccade: 12, tic: .6, teinte: '#7f95ad', eteint: .1, humeur: 'creux', yeux: 1, horrible: 1, muet: 1, allure: 'raide', cri: 'cri_aigu', criRepere: 'rire_enfant', aura: 20 },
  locky: { modele: 'locky', nom: 'Miss Locky', r: .35, poids: 2.5, saccade: 11, tic: .8, sang: .8, allure: 'zombi', humeur: 'creux', horrible: 1, yeux: .5, cri: 'locky_cri', criRepere: 'locky_cri', criDoute: 'flaire', aura: 20, os: { avant_D: 2.1, avant_G: 2.1, main_D: 2.3, main_G: 2.3 }, pas: 'griffes_sol', face: 1.1 },
  entite: { modele: 'fantome', nom: '', r: .32, saccade: 12, tic: .7, sang: .2, allure: 'flotte', muet: 1, cri: 'cri_aigu', criRepere: 'cri_aigu', aura: 13, teinte: '#4a4650', eteint: .12, humeur: 'creux', horrible: 1, yeux: .5, os: { cou: 1.6, avant_D: 1.5, avant_G: 1.5 } },
  alice: { modele: 'alice', nom: 'Alice', r: .3, poids: 3, saccade: 12, tic: .5, sang: .45, allure: 'dame', humeur: 'sourire', horrible: 1, yeux: .8, cri: 'cri_monte', criRepere: 'alice_souffle', pas: 'alice_pas', aura: 24, vpas: 1.3 },
  alice_vraie: { modele: 'alice_vraie', nom: 'Alice', r: .5, poids: 9, lourd: 1, saccade: 13, tic: .4, sang: .8, allure: 'dame', humeur: 'rage', cri: 'hurle', criRepere: 'hurle', pas: 'alice_pas', aura: 34, face: 1.5, mise: 'os_brises' },
  traqueur: { modele: 'simon', nom: '', controle: 1, r: .28, poids: 1.6, saccade: 13, tic: .5, sang: .95, allure: 'boite', humeur: 'creux', horrible: 1, yeux: .5, cri: 'cri_etouffe', criRepere: 'os_craque', aura: 18, pas: 'pas_lourd', mise: 'os_brises' },
  fen: { modele: 'loup', nom: '', r: .5, poids: 6, lourd: 1, saccade: 15, sang: .6, allure: 'quadru', cri: 'fen_grogne', criRepere: 'fen_grogne', criDoute: 'flaire', aura: 26, face: 1.4, humeur: 'creux', horrible: 1, yeux: .7 },
  veilleur: { modele: 'ashura', nom: '', r: .28, poids: 2, saccade: 10, tic: .9, encre: 1, sang: .2, allure: 'zombi', humeur: 'creux', horrible: 1, cri: 'cri_aigu', criRepere: 'cri_aigu', aura: 16, muet: 1, yeux: 1.6 },
  yiero: { modele: 'yiero', nom: 'Yiero', r: .8, poids: 12, saccade: 12, sang: .4, cri: 'yiero', criRepere: 'yiero', aura: 40, face: 1.8, hc: 1.7 },
  squelette: { modele: 'soldat', nom: '', r: .26, saccade: 9, tic: 1, sang: .95, allure: 'boite', cri: 'os_craque', criRepere: 'os_craque', pas: 'os_craque', aura: 9, tete: [.3, 0, .8] }
};
const gel = c => { c.e.v.set(0, 0, 0); c.path = null; };
// cerveaux
export const CHASSE = {
  // aveugle, énorme : il n'a que ses oreilles. Un micro ouvert suffit.
  belier: { vit: [1.15, 2.5, 5], aveugle: 1, ouie: 1.45, portee: 1.9, recup: 2.6, elan: .4, memoire: 2.2, cherche: 13, tourne: 2.6, attaques: ['bete_griffe'], gesteBond: 'bete_griffe', cri: 'hurle', regie: 1, lourd: 1, marge: .6, sansPeur: 0, flaire: 'gronde', oubli: 20, surBruit(c, p, r, qui) { const d = c.e.p.distanceTo(p); if (qui && (d < 5.5 || r > 12 && d < 20) && !qui.a('cache')) { c.cible = qui; c.vuIlya = 0; if (c.etat !== 'chasse') { c.S.evenement('repere', { id: c.e.id, q: qui.id }); c.va('chasse'); } return true; } } },
  // ne bouge que si personne ne le regarde
  controle: { vit: [2.2, 5.4, 5.4], portee: .95, ouie: 0, elan: .04, recup: 1.5, attaques: ['agrippe'], tourne: 30, portes: false, decide(c, dt) { const S = c.S, e = c.e, v = c.o.vu ? c.o.vu(c) : regarde(S, e); if (v) { gel(c); e.met('invisible', false); c.fixe = (c.fixe || 0) + dt; if (e.d.saccade !== .01) { e.d.saccade = .01; S.mets('c.' + e.id, { ...S.v['c.' + e.id], saccade: .01, p: e.p.toArray(), ry: e.ry }); } return true; } if (e.d.saccade === .01) { e.d.saccade = 8; S.mets('c.' + e.id, { ...S.v['c.' + e.id], saccade: 8, p: e.p.toArray(), ry: e.ry }); } c.fixe = 0; const q = plusPres(S, e.p, c.o.rayon || 22); if (!q || q[0].a('cache')) { gel(c); return true; } if (q[1] < 1.25) { S.capture(c, q[0]); return true; } c.vers(q[0].p, c.o.vit[2] * (S.diff > 1.2 ? 1.15 : 1), dt, .8); if (S.chaque('cg' + e.id, .55, dt) && Math.random() < .5) S.sonA('os_craque', e.p, { v: .5 }); return true; } },
  // sent et entend, cherche avec des bras de cinq mètres
  locky: { vit: [1.1, 2.6, 4.3], aveugle: 1, ouie: 1.3, nez: 3.4, portee: 2.6, elan: .32, recup: 2, attaques: ['agrippe'], gesteBond: 'agrippe', cherche: 18, regie: 1, oubli: 22, flaire: 'flaire', surBruit(c, p, r, qui) { return CHASSE.belier.surBruit(c, p, r, qui); } },
  // brûlée par la lumière : immobile dans le faisceau large, elle fuit devant le faisceau serré
  entite: { vit: [1.3, 2.6, 4.7], vue: 20, angle: 170, ouie: 1.2, portee: 1.1, elan: .16, recup: 1.6, attaques: ['agrippe'], cherche: 12, regie: 1, oubli: 18, portes: false, decide(c, dt) { const k = eclaire(c.S, c.e); if (k) { c.brule = (c.brule || 0) + dt * (k > 1 ? 1.5 : .35); if (c.S.chaque('gr' + c.e.id, .7, dt)) c.S.sonA('gresille', c.e.p, { v: .9, duree: .6 }); if (c.brule > 1.4) { c.brule = 0; c.effraye(plusPres(c.S, c.e.p)?.[0].p || c.e.p); c.repu = 11; c.S.sonA('cri_aigu', c.e.p, { v: 1, portee: 45 }); return true; } if (k > 1) { gel(c); return true; } c.lent = .2; } else c.brule = Math.max(0, (c.brule || 0) - dt * .3); return false; } },
  alice: { vit: [1.4, 2.8, 4.75], vue: 26, angle: 95, ouie: 1.15, portee: 1.35, elan: .2, recup: 1.8, attaques: ['alice_griffe'], gesteBond: 'alice_griffe', cherche: 20, memoire: 3, regie: 1, oubli: 16, nez: 1.4, flaire: 'alice_souffle' },
  alice_vraie: { vit: [1.8, 3.2, 5.2], vue: 34, angle: 110, ouie: 1.4, portee: 2.3, elan: .34, recup: 2, attaques: ['alice_griffe'], gesteBond: 'alice_griffe', cherche: 16, memoire: 4, lourd: 1, marge: .7, tourne: 3.4 },
  // suit les traces : le sang, la boue. Boite, mais ne se fatigue pas.
  traqueur: { vit: [1.5, 2.3, 3.7], vue: 12, angle: 50, ouie: 1, portee: 1.5, elan: .34, recup: 2.2, attaques: ['hache'], gesteBond: 'hache', cherche: 16, memoire: 2.5, regie: 1, oubli: 26, flaire: 'flaire', lourd: 1 },
  fen: { vit: [1.6, 3.6, 6.2], vue: 20, angle: 70, ouie: 1.35, portee: 1.9, elan: .3, recup: 2.6, attaques: ['quadru_bond'], gesteBond: 'quadru_bond', gestePrise: 'quadru_bond', gesteMort: 'bete_griffe', cherche: 12, regie: 1, oubli: 18, marge: .6, lourd: 1, flaire: 'flaire' },
  // n'existe que dans le noir : la lumière le cloue sur place, l'obscurité le libère
  veilleur: { vit: [1.5, 3, 4.4], vue: 24, angle: 170, ouie: 1.1, portee: 1.1, elan: .12, recup: 1.6, attaques: ['agrippe'], cherche: 10, regie: 1, oubli: 14, decide(c, dt) { const S = c.S, e = c.e, l = S.clarte(a.copy(e.p).setY(e.p.y + 1)); if (l > .42 || eclaire(S, e, 13)) { gel(c); c.pris2 = (c.pris2 || 0) + dt; if (c.pris2 > 5.5) { c.pris2 = 0; c.effraye(e.p); c.repu = 9; } return true; } return false; } },
  squelette: { vit: [.9, 1.6, 2.6], vue: 13, angle: 80, ouie: 1.2, portee: 1, elan: .2, recup: 1.8, attaques: ['agrippe'], cherche: 8 }
};
// place un monstre prêt à chasser
export function lache(S, id, sorte, p, o = {}) { const { ia, ...r } = o; return S.cree(id, { ...CORPS[sorte], type: sorte, eq: 'ennemi', p: S.pos(p), ...r, ...(ia ? { ia } : {}) }); }
