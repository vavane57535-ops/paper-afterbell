// La forêt. Elle appelle avec la voix des gens qu'on aime. Il ne faut ni répondre, ni se retourner.
import { CHASSE, lache, plusPres } from '../monstres.js';
import { V3, v, deg, ang, clamp, hasard, entre, butin, note, unique, effort, chemin, flaque, deco, lumiere, eteint, a2, fragment, sortie, surgit, pres, tenu, murNoir, leveNoir, enVue, boucle } from './outils.js';
const PI = Math.PI, fo = S => S.v.fo || 0, sol = (S, x, z, y = 0) => { const q = S.phys.sol(x, 15, z, 0, 24); return v(x, (q ? q.y : 0) + y, z); };
const GRIS = [[-23, 31], [25, 33], [1.5, 21.5]], CREUX = [[-25, -42], [0, -36], [24, -48]], NID = [-10, -29], CLAIR = [9, -66], RETOUR = [[3, -58.4], [-5, -61], [-15, -57], [-16, -49], [-25, -42], [-20, -33], [-10, -29]];
const allume = (S, k) => S.v['foL' + k], N = (S, a, b) => { let n = 0; for (let i = a; i < b; i++) n += allume(S, i) ? 1 : 0; return n; };
const MAMAN = ['Maman… où es-tu ?', 'J\'ai si peur… dans le noir…', 'C\'est moi. Viens.', 'Pourquoi tu ne réponds pas ?', 'Attends-moi…', 'Tu marches trop vite.', 'Je t\'ai trouvé.', 'Aide-moi… je suis tombé.'];
// où on en est, recalculé depuis l'état
function vise(S) {
  const f = fo(S), y = ([x, z]) => sol(S, x, z, .6), n1 = N(S, 0, 3), n2 = N(S, 3, 6); if (f === 0) return S.but('fo_gris', { v: { n: n1 }, c: GRIS.filter((_, i) => !allume(S, i)).map(y) }); if (f === 1) return S.but('fo_pre', { c: y(NID), loin: 1 }); if (f === 2) return S.but('fo_feu', { c: y(NID) });
  if (f < 5) return S.v.foP == null ? S.but('fo_feu', { c: [NID, ...CREUX.filter((_, i) => allume(S, i + 3))].map(y) }) : S.but('fo_porter', { v: { n: n2 }, c: CREUX.filter((_, i) => !allume(S, i + 3)).map(y) }); if (f === 5) return S.but('fo_eclat', { c: y(CLAIR) }); S.but('fo_fuir', { c: y([-10, -21]) });
}
// tout ce qui la tient à distance
const feux = S => { const L = []; if (fo(S) >= 6) return L; [...GRIS, ...CREUX].forEach((q, i) => allume(S, i) && L.push([q[0], q[1], 6.2])); if (fo(S) >= 2) L.push([NID[0], NID[1], 6.2]); const x = S.v.foP != null && S.ent(S.v.foP); if (x) L.push([x.p.x, x.p.z, 4.4]); return L; };
const VOIX = { ...CHASSE.entite, vit: [1.6, 2.9, 4.5], vue: 26, regie: 1, oubli: 12, decide(c, dt) {
  const S = c.S, e = c.e; if (fo(S) >= 6) { c.o.vit = [4, 4.4, S.joueurs().length > 1 ? 4.75 : 4.3]; c.repu = 0; const q = plusPres(S, e.p); if (q && c.etat !== 'chasse') { c.dern.copy(q[0].p); c.cible = q[0]; c.vuIlya = 0; c.va('chasse'); } return false; }
  for (const [x, z, r] of feux(S)) { const dx = e.p.x - x, dz = e.p.z - z, d = Math.hypot(dx, dz); if (d < r) { c.annule(); c.avance(Math.atan2(dx, dz), 3.4, dt); if (S.chaque('fob', 1.1, dt)) S.sonA('gresille', e.p, { v: .8, duree: .5 }); return true; } if (d < r + 1.6) { const q = plusPres(S, e.p); if (q && Math.hypot(q[0].p.x - x, q[0].p.z - z) < r) { c.stop(dt); c.tourneVers(q[0].p, dt); e.vise.copy(q[0].tete); if (S.chaque('fow', 5, dt)) S.evenement('fo_voix', { p: e.p.toArray(), f: 1 }); return true; } } }
  return fo(S) < 2 ? CHASSE.entite.decide(c, dt) : false;
} };
// quelqu'un que tu connais, de dos. Il avance quand tu avances.
const DOUBLE = { vit: [1, 1.8, 2.6], portes: false, decide(c, dt) { const S = c.S, e = c.e, q = plusPres(S, e.p); c.age = (c.age || 0) + dt; if (!q) { c.stop(dt); return true; } if (q[1] < 3.4 || c.age > 70) { if (!c.fini) { c.fini = 1; const p = e.p.toArray(), ry = Math.atan2(q[0].p.x - e.p.x, q[0].p.z - e.p.z); S.enleve(e.id); if (c.age < 70) { S.evenement('fo_double', { p, ry, id: q[0].id }); S.apres(.75, () => { lache(S, 'voix', 'entite', p, { type: 'voix', ia: {} }); const k = S.ia('voix'); if (k) k.repu = 3.5; }); } else S.apres(1, () => lache(S, 'voix', 'entite', p, { type: 'voix', ia: {} })); } return true; } const b = v(-31, 0, 36); if (q[1] < 13 && Math.hypot(b.x - e.p.x, b.z - e.p.z) > 1.6) c.vers(b, q[1] < 7 ? 2.4 : 1.7, dt, 1.2); else c.stop(dt); return true; } };
export const foret = {
  id: 'foret', vars: ['fo', 'foP', 'foF', ...Array.from({ length: 6 }, (_, i) => 'foL' + i)], ias: { voix: VOIX, double: DOUBLE }, noms: { voix: 'Une voix, dans le noir' }, couls: { voix: '#cfc4dd' },
  lieux: { foret: { brume: [.0032, .0036, .0055, .062], brumeH: [0, 1, 0], air: 'brouillard', echo: [2.2, .2], image: { sat: 0, contraste: 1.12, expo: 2.5, grain: .11 } } },
  quand: {
    foTourne(S, d, de) { const j = S.joueurs(true).find(x => x.id === de) || S.joueurs(true)[0]; if (!j || S.loc.tr > S.t) return; S.loc.tr = S.t + 5; let c = S.ia('voix'); const an = d.a, p = [j.p.x + Math.sin(an) * .95, j.p.y, j.p.z + Math.cos(an) * .95]; if (!c) { lache(S, 'voix', 'entite', p, { type: 'voix', ia: {} }); c = S.ia('voix'); } if (!c) return; c.e.p.set(...p); c.repu = 0; c.e.met('invisible', false); S.capture(c, j); S.apres(4, () => { if (fo(S) < 3) S.enleve('voix'); }); }
  },
  async monte(S) {
    const f = fo(S); S.poup = []; const poupees = (x, z, n, r = 1.1, d = 0) => { for (let i = 0; i < n; i++) { const a = d + i * 2 * PI / n + .3, m = deco(S, 'poupee', sol(S, x + Math.sin(a) * r, z + Math.cos(a) * r).toArray(), a, { e: 1.35 }); if (m) S.poup.push(m); } };
    if (f < 1) murNoir(S, 'a', v(0, 0, 12.4), 140, 90); if (f < 4) murNoir(S, 'b', v(9, 0, -60.6), 9, 40);
    [...GRIS, ...CREUX].forEach(([x, z], i) => { const p = sol(S, x, z); poupees(x, z, i < 3 ? 5 : 4, 1.15, i); deco(S, 'os_tas', p.toArray(), i, { e: .5 }); S.objet('lan' + i, { modele: 'lanterne', p: p.clone().setY(p.y + .16), e: 1.5, portee: 2.3, large: .7, duree: i < 3 ? 2.8 : 1.6, geste: 'ramasse', sonB: 'allumette' in S.jeu.son.table ? 'allumette' : 'gratte', perd: 1, texte: (o, S, J) => allume(S, i) ? (i >= 3 && fo(S) < 6 && (S.v.foP == null || S.v.foP === J?.e.id && (S.v.foF ?? 1) < .8) ? 'Reprendre une flamme' : '') : i < 3 ? 'Allumer la lanterne (maintenir)' : S.v.foP === J?.e.id ? 'Allumer la lanterne' : 'Il faut une flamme (au campement)', si: (S, o, j) => allume(S, i) || i < 3 || S.v.foP === (j?.id ?? S.moi.id), non: 'Il faut apporter une flamme du campement.', fait(S, o, j) { if (allume(S, i)) { if (i >= 3 && fo(S) < 6) { S.mets('foP', j?.id ?? S.moi.id); S.mets('foF', 1); } return; } S.mets('foL' + i, 1); S.bruit(o.p, 18, null, true); if (i >= 3) S.mets('foF', 1); eclaire3(S, i); } }); if (allume(S, i)) this.feu(S, i); });
    S.objet('nid', { modele: 'lanterne_feu', p: sol(S, ...NID, .16), e: 1.6, portee: 2.4, large: .8, texte: (o, S, J) => fo(S) >= 6 ? '' : S.v.foP == null || S.v.foP === J?.e.id && (S.v.foF ?? 1) < .8 ? 'Prendre une flamme' : '', fait(S, o, j) { if (fo(S) >= 6) return; if (fo(S) < 3) { S.mets('fo', 3); S.radio('fo_porter'); S.apres(3, () => { if (!S.ia('voix')) lache(S, 'voix', 'entite', sol(S, -16, -49).toArray(), { type: 'voix', ia: {} }); }); } S.mets('foP', j?.id ?? S.moi.id); S.mets('foF', 1); } }); if (f < 6) lumiere(S, 'fo_nid', sol(S, ...NID, .9), '#ff9a48', 1.5, 9); poupees(...NID, 6, 1.4);
    // ── avant nous
    deco(S, 'corps_soldat2', sol(S, -28.5, 33.4).toArray(), 2.1); flaque(S, sol(S, -28.5, 33), 1.3); chemin(S, [[-28, 33], [-25.6, 32.2], [-23.6, 31.4]].map(q => sol(S, ...q)), .5); deco(S, 'corps_soldat1', sol(S, 21.8, 30.4).toArray(), .8); deco(S, 'carcasse_cerf', sol(S, 3.4, 19.6).toArray(), 2); flaque(S, sol(S, 3.4, 19.4), 1.5); deco(S, 'squelette_sol', sol(S, -21.6, -35).toArray(), 1); deco(S, 'corps_soldat2', sol(S, 14, -33.4).toArray(), -1.2); flaque(S, sol(S, 14, -33.4), 1.2); deco(S, 'bras_gant', sol(S, -12.4, -47.6).toArray(), 1);
    for (const n of ['pieu0', 'pieu1', 'pieu2']) { const q = S.repere(n); deco(S, 'carcasse_crochet', [q.p.x, q.p.y + 2.5, q.p.z], q.p.x); flaque(S, q.p.clone(), .9); } for (const [x, z, r] of [[-7, -2, 1], [3, -9, 2.6], [-14, -15, .4], [8, -17, 4]]) deco(S, 'epouvantail_vide', sol(S, x, z).toArray(), r);
    [[-1.05, 0], [1.05, 0], [0, 1], [0, -1], [-.8, .8], [.8, -.8]].forEach(([x, z]) => { const m = deco(S, 'poupee', sol(S, CLAIR[0] + x * 1.5, CLAIR[1] + z * 1.35).toArray(), Math.atan2(-x, -z), { e: 1.8 }); if (m) S.poup.push(m); });
    note(S, 'fo1', 'fo_regles', sol(S, 3, 54.4, .02).toArray(), { titre: 'Lire l\'écriteau' });
    note(S, 'fo2', 'fo_soldat', sol(S, -27.4, 34.6, .02).toArray(), { titre: 'Lire la lettre' });
    note(S, 'fo3', 'fo_fox', sol(S, -7.6, -27.2, .02).toArray(), { titre: 'Lire le témoignage' });
    for (const [id, s, x, z] of [['w1', 'pile', -19, 28.6], ['w2', 'soin', 22.6, 31.6], ['w3', 'fusee', 5.4, 22.6], ['w4', 'pile', 30, 35], ['w5', 'pile', -8.4, -31], ['w6', 'soin', -6.4, -46.4], ['w7', 'fusee', 21.4, -39]]) butin(S, id, s, sol(S, x, z, .02).toArray());
    if (f === 5) this.morceau(S); S.jeu.peur.prepare(['entite', 'ombre', 'fantome', 'eleve', 'clara']);
  },
  feu(S, i) { const [x, z] = [...GRIS, ...CREUX][i], p = sol(S, x, z, .16), o = S.objets.get('lan' + i); if (o?.m && a2(S, 'lanterne_feu') && !o.fe) { o.fe = 1; const m = deco(S, 'lanterne_feu', p.toArray(), 0, { e: 1.52 }); if (m) o.m.visible = false; S.feuxM = [...(S.feuxM || []), m]; } if (fo(S) < 6) { lumiere(S, 'fo_l' + i, p.clone().setY(p.y + .75), '#ff9a48', 1.5, 9); } },
  morceau(S) { if (S.morF) return; S.morF = 1; const p = sol(S, ...CLAIR); fragment(S, 'foret', p.setY(p.y + .92), { texte: 'Prendre le fragment', fait(S) { S.mets('fo', 6); S.mets('foP', null); S.enleve('voix'); S.apres(2.6, () => { lache(S, 'voix', 'entite', sol(S, 9.4, -73).toArray(), { type: 'voix', echelle: 1.5, ia: {} }); S.evenement('fo_crie', {}); }); } }); },
  libereLieu(S) { S.morF = 0; S.poup = null; S.feuxM = null; for (let i = 0; i < 6; i++) S.jeu.lampes.delete('fo_l' + i); for (const k of ['fo_nid', 'fo_fl', 'fo_r0', 'fo_r1', 'fo_r2']) S.jeu.lampes.delete(k); },
  etapes: [{
    id: 'foret', nom: 'La voix', lieu: 'foret', depart: S => ({ 0: 'depart', 1: 'seuil', 2: 'entree', 3: 'entree', 4: 'entree', 5: 'goulot', 6: 'clairiere' })[fo(S)] || 'depart', sauve: 1, regles: { frayeurs: .8, sans: ['plafond', 'mots', 'porteClaque', 'lampe', 'casier'] },
    debut(S) { let f = fo(S); if (f === 6) { S.mets('fo', 5); f = 5; } S.mets('foP', null); S.lum({ jour: .035, soir: 0, nuit: f ? .34 : .2, lueurs: f ? .25 : .06 }, 20); S.ambiance({ foret_nuit: .3, vent: .4 }); S.musique(null); S.apres(3, () => S.radio(f === 1 ? 'fo_pre' : 'b_foret')); if (f === 3 || f === 4) lache(S, 'voix', 'entite', sol(S, -16, -49).toArray(), { type: 'voix', ia: {} }); if (N(S, 0, 3) >= 2 && f === 0) lache(S, 'voix', 'entite', sol(S, -2, 36).toArray(), { type: 'voix', ia: {} }); },
    maj(S, dt) {
      const L = S.loc, V = S.v, f = fo(S), D = S.joueurs(true); if ((L.vi = (L.vi ?? 0) - dt) <= 0) { L.vi = .4; vise(S); }
      if (f === 1 && D.length && D.every(j => j.p.z < -25.5)) { S.mets('fo', 2); S.sauve(); }
      if (V.foP != null) { const x = D.find(j => j.id === V.foP); if (!x) S.mets('foP', null); else { const c = x.vit > 3.3 ? 8 : x.vit > 2.6 ? 1.8 : 1; L.fl = (L.fl ?? 0) + dt; if (L.fl > .25) { S.mets('foF', Math.max(0, (V.foF ?? 1) - L.fl * c / 62)); L.fl = 0; } if (V.foF <= 0) { S.mets('foP', null); S.mets('foF', 1); S.evenement('fo_mort', { id: x.id }); const k = S.ia('voix'); if (k) { k.repu = 0; k.dern.copy(x.p); k.va('enquete', { tEnq: 0 }); } } } }
      if (f >= 3 && f < 6) { L.vx = (L.vx ?? 8) - dt; if (L.vx <= 0) { L.vx = entre(9, 17); const c = S.ia('voix'); if (c && c.etat !== 'chasse') S.evenement('fo_voix', { p: c.e.p.toArray() }); } }
      if (f === 6) sortie(S, dt, j => j.p.z > -24, () => { S.enleve('voix'); S.mets('retour', 'foret'); S.suite('vallee'); }, 12);
    }
  }],
  surVar(S, k, x) {
    if (k.startsWith('foL') && x) { this.feu(S, +k[3]); S.jeu.son.joue('feu_prend', { p: sol(S, ...[...GRIS, ...CREUX][+k[3]]), v: 1 }); }
    if (k === 'fo') { if (x >= 1) leveNoir(S, 'a'); if (x >= 4) leveNoir(S, 'b'); if (x >= 5) this.morceau(S); if (x === 6) this.nuit(S); }
    if (k === 'foP' && x === S.moi?.id) S.hud.info('Marche, ne cours pas : la flamme s\'éteindrait.', 1, 5);
  },
  nuit(S) { const J = S.jeu; let i = 0; const L = ['fo_nid', ...Array.from({ length: 6 }, (_, k) => 'fo_l' + k)].filter(k => J.lampes.has(k)); const t = setInterval(() => { if (i >= L.length || !S.monde) return clearInterval(t); J.lampes.delete(L[i++]); J.son.joue('feu_meurt', { v: .9 }); }, 330); S.feuxM?.forEach(m => m && (m.visible = false)); RETOUR.filter((_, k) => k % 2 === 0).forEach(([x, z], k) => lumiere(S, 'fo_r' + k, sol(S, x, z, .6), '#c01010', 1.3, 9)); },
  surEvenement(S, t, d) {
    const J = S.jeu, P = J.peur, son = J.son;
    if (t === 'fo_voix') { const p = v(...d.p).setY(d.p[1] + 1.5); if (!(S.joueurs().length > 1 && Math.random() < .75 && J.voix?.imite?.(p, { v: 2, r: entre(.86, .97) }))) { if (Math.random() < .5 && S.hote) S.dit('voix', hasard(MAMAN), 3); son.joue(hasard(['sanglot', 'chuchote', 'chant_fillette', 'murmure' in son.table ? 'murmure' : 'chuchote']), { p, v: 1.3, portee: 46, r: .9 }); } if (d.f) P.choc(.12); }
    else if (t === 'fo_double') { if (pres(S, d.p, 9)) surgit(S, 'entite', v(...d.p), d.ry, { t: .8, vers: 6, cri: 'cri_monte', noir: 1.6 }); else son.joue('cri_monte', { p: v(...d.p), v: 1.2, portee: 80 }); }
    else if (t === 'fo_mort') { son.joue('feu_meurt', { v: 1 }); if (d.id === S.moi?.id) { P.choc(.6); S.hud.info('Ta flamme s\'est éteinte. Retourne en chercher une.', 1, 5); setTimeout(() => son.joue('respire', { v: 1.1, r: .7 }), 900); } }
    else if (t === 'fo_crie') { son.joue('cri_monte', { p: sol(S, 9.4, -73, 2), v: 1.6, portee: 130 }); son.joue('poursuite', { v: .5 }); P.choc(1); J.secoue(.9); }
  },
  img(S, dt) {
    const J = S.jeu, moi = J.joueur, e = moi?.e; if (!e) return; const f = fo(S), son = J.son, V = S.v;
    // les poupées suivent du regard, seulement quand on ne les voit pas
    S.tPou = (S.tPou || 0) - dt; if (S.tPou <= 0 && S.poup) { S.tPou = .4; const C = J.cam, F = C.getWorldDirection(new V3()); for (const m of S.poup) { const dx = m.position.x - C.position.x, dz = m.position.z - C.position.z, d = Math.hypot(dx, dz); if (d < 22 && (dx * F.x + dz * F.z) / (d || 1) < .35) m.rotation.y = Math.atan2(-dx, -dz); } }
    // la couleur revient mal, en montant vers le nord
    S.sat = (S.sat ?? 0) + ((f === 6 ? .55 : e.p.z < 8 ? .36 : 0) - (S.sat ?? 0)) * Math.min(1, dt * .8);
    // le feu qu'on porte
    const x = V.foP != null && S.ent(V.foP), k = V.foF ?? 1; if (x) { const h = x === e ? 1.15 : 1; lumiere(S, 'fo_fl', v(x.p.x + Math.sin(x.ry) * .35, x.p.y + h, x.p.z + Math.cos(x.ry) * .35), '#ffa050', (.5 + k) * (.92 + Math.sin(S.t * 13) * .05 + Math.sin(S.t * 29) * .04), 5 + k * 4); if (x !== e) tenu(S, x, 'lanterne_feu', [0, 0, 0], [0, -.36, 0]); } else { eteint(S, 'fo_fl'); for (const j of S.joueurs()) if (j.mTenu) j.mTenu.visible = false; }
    enVue(S, x === e ? 'lanterne_feu' : null, [-.3, -.42, -.62]); if (x === e) { moi.lampe = false; S.hud.jauge('Feu', k, '#d06a1c'); S.fJ = 1; } else if (S.fJ) { S.fJ = 0; S.hud.jauge(null); }
    // le pré : quelqu'un marche derrière
    if (f === 1 && !moi.mort && !moi.capt && e.p.z < 7 && e.p.z > -25) {
      const Q = S.suivi ||= { t: 0, k: 0, d: 7, v: 6 }; Q.d = Math.max(1.1, 7 - (7 - e.p.z) * .19); const der = v(e.p.x + Math.sin(moi.yaw + PI) * Q.d, e.p.y, e.p.z + Math.cos(moi.yaw + PI) * Q.d), rel = Math.abs(ang(moi.yaw - PI));
      if (e.vit > .6) { Q.arr = 0; Q.t += dt * e.vit; if (Q.t > 1.75) { Q.t = 0; son.joue('pas_herbe', { p: der, v: 1.5, r: .82 }); } } else if (!Q.arr) { Q.arr = 1; setTimeout(() => son.joue('pas_herbe', { p: der, v: 1.7, r: .8 }), 520); setTimeout(() => son.joue('pas_herbe', { p: der, v: 1.7, r: .78 }), 980); }
      Q.v -= dt; if (Q.v <= 0) { Q.v = entre(4.5, 8); const h = der.clone().setY(e.p.y + 1.6); if (!(S.joueurs().length > 1 && Math.random() < .6 && J.voix?.imite?.(h, { v: 2 }))) son.joue(hasard(['chuchote', 'sanglot', 'respire', 'rire_enfant']), { p: h, v: 1.4 }); if (Math.random() < .6) S.hud.dit('Une voix, derrière toi', hasard(['Retourne-toi.', 'C\'est moi. Regarde-moi.', 'Tu as fait tomber quelque chose.', 'Attends ! Je n\'arrive pas à te suivre.', 'Je suis juste derrière toi.', 'Agetha te ment. Retourne-toi.']), 2.6, '#cfc4dd', 'entite'); }
      if (rel > 1.25) J.peur.choc(dt * .6); if (rel > 1.8) { Q.k += dt; if (Q.k > .16) { Q.k = -3; S.demande('foTourne', { a: moi.yaw }); } } else Q.k = Math.min(0, Q.k + dt); if (!S.pre) { S.pre = 1; S.hud.info('Ne te retourne pas. Marche tout droit.', 1, 5); }
    } else if (e.p.z > 9) S.pre = 0;
  }
};
// ce que chaque lanterne réveille
function eclaire3(S, i) {
  if (i < 3) { const n = N(S, 0, 3); if (n === 1) { const L = S.joueurs(), x = L.length > 1 ? hasard(L) : null, h = x?.d?.heros || hasard(['lysia', 'daniel', 'usayuko', 'lun'].filter(k => k !== S.jeu.joueur.heros)); const q = GRIS[i][0] < 0 ? [-26, 37] : GRIS[i][0] > 10 ? [18, 38] : [-6, 27]; S.apres(5, () => { S.cree('double', { modele: h, type: 'double', eq: 'neutre', nom: '', p: sol(S, ...q).toArray(), ry: Math.atan2(-31 - q[0], 36 - q[1]), ia: {} }); S.evenement('fo_voix', { p: sol(S, ...q).toArray() }); S.dit(h, 'Par ici ! J\'ai trouvé la sortie !', 3); S.apres(5, () => S.radio('fo_sosie')); }); } if (n === 2 && !S.ia('voix') && !S.ia('double')) S.apres(3, () => lache(S, 'voix', 'entite', sol(S, -2, 36).toArray(), { type: 'voix', ia: {} })); if (n === 3) { S.enleve('double'); S.enleve('voix'); S.mets('fo', 1); S.radio('fo_pre', { u: 1 }); S.sauve(); } }
  else { const n = N(S, 3, 6); if (n === 3) { S.mets('fo', 5); S.sauve(); } else S.apres(1.5, () => { const c = S.ia('voix'); if (c) S.evenement('fo_voix', { p: c.e.p.toArray() }); }); }
}
