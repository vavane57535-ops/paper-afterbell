// Le laboratoire. Quand ça sonne trois fois, la lumière s'en va. Il ne bouge que dans le noir.
import * as THREE from 'three';
import { CHASSE, lache, plusPres, regarde, eclaire } from '../monstres.js';
import { V3, v, deg, ang, clamp, hasard, entre, butin, note, effort, chemin, flaque, mot, mains, deco, lumiere, eteint, a2, fragment, sortie, surgit, pres, boucle } from './outils.js';
const PI = Math.PI, P2 = PI / 2, la = S => S.v.la || 0;
const VEIL = [[-1.9, 0, 11.4], [-17.2, 0, 2.2], [19.4, 0, 2.6], [22.8, 4, 4.6], [8.3, 0, -7.9], [-8.2, -4, 7.8], [-6.2, -8, 7.9], [11.2, -8, 1.6]], PORTE = [-9, -8, 4];
const piece = p => p.x < -9 && p.y > -2 ? 1 : p.x > 9 && p.y > -2 && p.z > -9 ? 2 : p.x < -9 && p.y < -4 ? 3 : 0, eteinte = (S, n) => n === 1 ? S.v.laF1 : n === 2 ? S.v.laF2 : n === 3, noir = S => S.v.noir, charge = (S, i) => S.v['laV' + i] ?? 2;
const alabri = (S, p, r = 3.4) => VEIL.findIndex((q, i) => charge(S, i) > 0 && Math.hypot(p.x - q[0], p.z - q[2]) < r && Math.abs(p.y - q[1]) < 2);
// où on en est, recalculé depuis l'état
const AILE = [null, 'l\'aile est, à l\'étage', 'l\'aile ouest, près des cuves'], F1 = [-24.6, 1.45, 3.1], F2 = [24.6, 5.45, -2.9];
function vise(S) {
  const f = la(S), V = S.v; if (f >= 3) return S.but('la_monter', { c: [0, .8, -60] }); if (f === 2) return S.but('la_eclat', { c: [-15, -6.86, 3] }); if (f2(S)) return S.but('la_tableau', { c: [-8.5, -6.7, 6.6] });
  if (V.laF1) return S.but('la_fusible', { v: { ou: AILE[1] }, c: F2 }); if (V.laF2) return S.but('la_fusible', { v: { ou: AILE[2] }, c: F1 }); S.but('la_fusibles', { c: [F1, F2] });
}
const SUJET = { ...CHASSE.veilleur, regie: 0, statue: 1, portee: .3, decide(c, dt) {
  const S = c.S, e = c.e, n = noir(S), L = S.loc, q = plusPres(S, e.p); if (!q || c.att > 0) { c.att -= dt; c.stop(dt); return true; } const [j, d] = q; e.vise.copy(j.tete); let va = n; if (!n && eteinte(S, piece(e.p))) va = !eclaire(S, e, 12); if (la(S) >= 3) va = n || !eclaire(S, e, 9) && !regarde(S, e, .7, 16) && L.puls === 0; if (va && eclaire(S, e, 6) === 2) va = 0;
  if (!va) { e.v.set(0, 0, 0); c.path = null; return true; } const ab = alabri(S, j.p); if (ab >= 0) { const o = v(...VEIL[ab]), r = e.p.distanceTo(o); if (r < 4.6) { c.stop(dt); c.tourneVers(j.p, dt); return true; } }
  if (d < 1.15 && Math.abs(e.p.y - j.p.y) < 1.4) { S.capture(c, j); c.att = 3; return true; } c.vers(j.p, (la(S) >= 3 ? 5.2 : n ? 3.5 : 1.7) * (.9 + .1 * S.diff), dt, .6); return true;
} };
export const labo = {
  id: 'labo', vars: ['la', 'noir', 'laF1', 'laF2', 'laE', ...VEIL.map((_, i) => 'laV' + i)], ias: { sujet: SUJET }, noms: { sujet: 'Le sujet zéro', hyuto: 'Karl Hyuto, enregistrement' }, couls: { hyuto: '#9fb8c4', sujet: '#c9d6e2' },
  lieux: { labo: { brume: [.008, .010, .014, .03], air: 'poussiere', echo: [2.8, .3], image: { sat: .42, contraste: 1.12, expo: 2.3, grain: .1 } } }, quand: {},
  clignote(S, n, x, t) { const e = S.moi; if (!e || S.lieu !== 'labo') return x; const z = piece(e.p); if (n === 'dehors') return x; if (la(S) >= 3) { const p = S.pulsL ?? 1; return n === 'alarme' ? .62 * p : n === 'ambre' ? .05 : .02 * p; } if (z && eteinte(S, z)) return z === 3 ? n === 'ambre' ? x * .8 : x * .03 : x * .035; if (n === 'secteur' && !noir(S) && Math.sin(t * 1.7) > .985) return x * .4; },
  async monte(S) {
    const f = la(S); S.eauE = S.v.laE ?? -16;
    // ── contrôle
    note(S, 'l1', 'la_consigne', [.3, .79, 14.5], { titre: 'Lire la consigne de sécurité' });
    deco(S, 'corps_soldat1', [-8.62, 0, 14.4], P2); flaque(S, [-8, 0, 14.4], 1.1); chemin(S, [[-7.4, .01, 14], [-3, .01, 12], [0, .01, 9.8], [0, .01, 8.1]], .7); mains(S, v(1.4, 1.3, 9.16), 0, 7); mot(S, 'LAISSEZ ALLUMÉ', [-3.6, 2.6, 18.9], PI, .34);
    // ── les cuves
    deco(S, 'table_sangles', [-17.6, 0, -1.2], .3); flaque(S, [-17.4, 0, -.4], 1.2); chemin(S, [[-17.2, .01, -.2], [-13, .01, .6], [-9.6, .01, .2], [-8.4, .01, -1]], .5); mains(S, v(-24.86, 1.3, 1.2), P2, 9); mot(S, 'ÉTEINS', [-24.86, 2.2, -2.2], P2, .6); deco(S, 'corps_soldat2', [-12.4, 0, -7.4], 2); flaque(S, [-12.4, 0, -7.2], 1.3); deco(S, 'amas_chair', [-21.4, 0, 6.8], 1);
    note(S, 'l2', 'la_journal', [-15.4, .93, 3.4], { titre: 'Lire le journal de Hyuto' });
    // ── les machines
    deco(S, 'corps_soldat1', [24.6, 4, -8.2], -P2); flaque(S, [24, 4, -8], 1); mains(S, v(24.86, 5.3, -4), -P2, 5); mot(S, 'IL A MON VISAGE', [15, 2, 8.86], PI, .4); chemin(S, [[17.7, .01, -4.4], [17.4, .01, -1], [14, .01, 1.4], [9.6, .01, 1.8]], .6); deco(S, 'bras_gant', [16.6, 0, -.8], 1);
    // ── le fond
    flaque(S, [-3.4, -8, 5.6], 1.6); deco(S, 'corps_soldat2', [-3.4, -8, 4.2], .6); deco(S, 'corps_soldat1', [8.6, -8, 3.4], -P2); chemin(S, [[6, -7.99, 6], [0, -7.99, 5.6], [-5, -7.99, 4.4], [-8.4, -7.99, 4]], .8); mains(S, v(-8.86, -6.7, 6.2), P2, 6);
    note(S, 'l3', 'la_abri', [14.3, -7.2, .3], { titre: 'Lire le papier froissé' });
    for (const [i, q] of [[-17.9, -7.99, 3], [-15, -8, 6.4], [-12.6, -8, -.6]].entries()) { deco(S, i === 1 ? 'corps_drap' : i ? 'squelette_sol' : 'os_tas', q, i * 2); flaque(S, q, .9); } mot(S, 'IL MARCHE\nDANS LE NOIR', [-18.86, -5.9, 3], P2, .42);
    [1, 2].forEach(i => { const p = i === 1 ? v(-24.84, 1.45, 3.1) : v(24.84, 5.45, -2.9), r = i === 1 ? P2 : -P2; deco(S, 'pupitre', i === 1 ? [-24.3, 0, 2.1] : [24.4, 4, -3], r); S.objet('fus' + i, { modele: 'fusible', p, r, hv: 0, portee: 2, large: .8, duree: 1.6, geste: 'tire', sonB: 'metal', eclaire: { c: '#ffce7a', f: .7, r: 2.4, dec: [i === 1 ? .3 : -.3, .1, 0] }, texte: () => S.v['laF' + i] ? '' : 'Arracher le fusible', si: () => !S.v['laF' + i], fait(S) { S.mets('laF' + i, 1); S.evenement('la_f', { i }); S.evenement('info', { t: 'Fusible ' + (!!S.v.laF1 + !!S.v.laF2) + ' sur 2' }); const c = S.ia('sujet'); if (c) { const q = i === 1 ? v(-10.6, 0, -7.6) : v(22.8, 4, -8.2); if (!S.joueurs(true).some(j => j.p.distanceTo(q) < 5)) { c.e.p.copy(q); c.path = null; c.e.v.set(0, 0, 0); } c.att = 2.4; } S.apres(.6, () => S.sauve()); } }); if (S.v['laF' + i]) S.etatObjet('fus' + i, { actif: 0, cache: 1 }); });
    effort(S, 'tableau', { p: v(-8.7, -6.7, 6.6), hv: 0, portee: 2.1, large: .8, duree: 2.6, sonB: 'electric', bruit: 14, actif: f < 2, texte: () => f2(S) ? 'Remettre les fusibles (maintenir)' : 'Il manque ' + (S.v.laF1 || S.v.laF2 ? 'un fusible' : 'deux fusibles'), si: () => f2(S), non: 'Il faut les deux fusibles : un dans l\'aile ouest, un dans l\'aile est.', fait(S) { S.mets('la', 2); S.evenement('la_porte', {}); S.loc.tC = 4.5; S.sauve(); } }); deco(S, 'armoire_serveur', [-8.6, -8, 6.6], P2);
    S.objet('blinde', { modele: a2(S, 'porte_blindee') ? 'porte_blindee' : 'porte_fer', p: v(-9.05, -8, f >= 2 ? 6.6 : 4), r: P2, boite: [2.3, 2.6, .3], actif: true, vue: true });
    if (f >= 2) this.ouvre(S, 1);
    // ── la crypte
    if (f < 3) fragment(S, 'labo', v(-15, -6.86, 3), { fait(S) { S.mets('la', 3); S.mets('laE', -9.4); S.mets('noir', 0); S.loc.tE = 0; S.evenement('la_reveil', {});  S.apres(6, () => S.radio('la_fille')); const c = S.ia('sujet'); if (c) { c.e.p.set(-17.6, -8, 6.6); c.path = null; c.att = 5.4; } S.apres(1.2, () => S.sauve()); } }); deco(S, 'socle', [-15, -8, 3], P2);
    // ── les veilleuses
    VEIL.forEach((q, i) => { const p = v(...q); S.objet('veil' + i, { modele: 'lanterne', p, r: i, portee: 2.2, large: .6, duree: 2.4, geste: 'ramasse', sonB: 'roue_grince', bruit: 7, perd: .3, prio: .3, texte: () => charge(S, i) >= 2 ? '' : 'Remonter la veilleuse (maintenir)', si: () => charge(S, i) < 2, fait(S) { S.mets('laV' + i, 2); S.sonA('clic', p, { v: .7 }); } }); });
    for (const [id, s, p] of [['la1', 'pile', [-3.4, .95, 9.9]], ['la2', 'soin', [-12.8, .93, 3.4]], ['la3', 'fusee', [17.8, .86, .4]], ['la4', 'pile', [24.2, 4.95, .6]], ['la5', 'soin', [12.6, -7.4, -4.9]], ['la6', 'fusee', [14.6, -7.2, .9]], ['la7', 'pile', [17.4, -7.18, 2.4]], ['la8', 'soin', [5.8, 0, 14.6]]]) butin(S, id, s, p);
    S.jeu.peur.prepare(['veilleur', 'soldat', 'ombre', 'fillette']);
  },
  ouvre(S, net) { const o = S.objets.get('blinde'); if (!o || o.ouvre) return; o.ouvre = net ? 1 : .001; if (o.b) { S.phys.retire(o.b); o.b = null; } if (net && o.m) o.m.position.z = 6.5; },
  libereLieu(S) { S.mEncre?.removeFromParent(); S.mEncre?.geometry.dispose(); S.mEncre?.material.dispose(); S.mEncre = null; S.yeuxL?.removeFromParent(); S.yeuxL = null; S.pulsL = 1; for (let i = 0; i < 8; i++) S.jeu.lampes.delete('laV' + i); S.jeu.lampes.delete('laR'); S.jeu.lampes.delete('filleL'); S.filleL = S.filP = null; S.tFil = undefined; S.asV = 0; S.jeu.lampes.delete('sujetY'); for (const m of S.lantL || []) m.removeFromParent(); S.lantL = null; const J = S.jeu.joueur; if (J) J.lent = 1; },
  etapes: [{
    id: 'labo', nom: 'Sujet zéro', lieu: 'labo', depart: S => la(S) >= 3 ? 'crypte' : la(S) >= 2 || S.v.laF1 && S.v.laF2 ? 'fond_puits' : S.v.laF1 ? 'cuves' : S.v.laF2 ? 'mezzanine' : 'depart', sauve: 1, regles: { frayeurs: .35, sans: ['porteClaque', 'casier', 'plafond'] },
    debut(S) {
      const f = la(S), L = S.loc; S.mets('noir', 0); L.tC = f >= 3 ? 1e9 : 20; L.nC = 0; S.lum({ secteur: .2, alarme: .08, ambre: .2, dehors: .2 }, 20); S.ambiance({ labo: .5, neon: .25 }); S.musique(null); if (f < 2 && !S.v.laF1 && !S.v.laF2) S.apres(3, () => S.radio('b_labo'));
      if (f >= 3) { S.mets('laE', -9.2); S.apres(.6, () => S.evenement('la_reveil', { r: 1 })); } lache(S, 'sujet', 'veilleur', f >= 3 ? [-17.6, -8, 6.6] : [6, -8, -6], { type: 'sujet', ry: 0, ia: {} }); const c = S.ia('sujet'); if (c) c.att = f >= 3 ? 6 : 3; S.apres(34, () => la(S) < 2 && S.dit('hyuto', 'Ici Karl Hyuto. Sujet zéro, jour quarante. C\'est un échec. Je referme la porte.', 5.6)); S.apres(95, () => la(S) < 2 && S.dit('hyuto', 'Bienvenue dans le monde terrestre, Ashura. Je suis Karl Hyuto, ton père.', 5));
    },
    maj(S, dt) {
      const L = S.loc, c = S.ia('sujet'), f = la(S); if ((L.vi = (L.vi ?? 0) - dt) <= 0) { L.vi = .4; vise(S); }
      if (f < 3) {
        // le courant
        L.tC -= dt; if (!noir(S)) { if (L.tC < 2.7 && !L.bip) { L.bip = 1; S.evenement('la_bip', {}); if (!L.nC) S.radio('la_sonne'); } if (L.tC <= 0) { L.bip = 0; L.nC++; S.mets('noir', 1); L.tC = entre(4.6, 6.2) * (.85 + .15 * S.diff); S.lum({ secteur: 0, alarme: 0, ambre: .012, dehors: .05 }, 12); S.evenement('la_noir', { d: L.tC }); if (c) { c.att = .5; const q = plusPres(S, c.e.p); if (q && q[1] > 17) { for (let i = 0; i < 14; i++) { const p = S.phys.auHasard(q[0].p, 9, 16, .4); if (p && Math.abs(p.y - q[0].p.y) < 1.5 && !S.joueurs(true).some(j => j.p.distanceTo(p) < 8)) { c.e.p.copy(p); c.path = null; break; } } } } } }
        else if (L.tC <= 0) { S.mets('noir', 0); L.tC = entre(25, 36) / S.diff; S.lum({ secteur: .2, alarme: .08, ambre: .2, dehors: .2 }, 9); S.evenement('la_jour', {}); const u = new Set(S.joueurs(true).map(j => alabri(S, j.p)).filter(i => i >= 0)); for (const i of u) S.mets('laV' + i, charge(S, i) - 1); if (S.une('laS')) S.sauve(); }
      } else {
        // l'encre monte, la lumière bat
        L.tE = (L.tE || 0) + dt; const P = 2.7; L.puls = L.tE < 5 || L.tE % P < 1.75 ? 1 : 0; if (L.tE > 5.5 && S.v.laE < 2.6) { L.e = (L.e ?? S.v.laE) + dt * .235 * (.9 + .1 * S.diff); if (S.chaque('encre', .4, dt)) S.mets('laE', +L.e.toFixed(3)); } for (const j of S.joueurs(true)) if (j.p.y < (L.e ?? -20) - .45 && S.chaque('noie' + j.id, .7, dt)) S.blesse(j, 26, { type: 'encre' }); if (c && c.e.p.y < (L.e ?? -20) - 1) { const q = plusPres(S, c.e.p); if (q) { const p = S.phys.auHasard(q[0].p, 7, 12, .35); if (p && p.y > L.e && Math.abs(p.y - q[0].p.y) < 2) { c.e.p.copy(p); c.path = null; c.att = .4; } } }
        for (const [k, z] of [['t1', -11], ['t2', -30], ['t3', -44]]) if (!L[k] && S.joueurs(true).some(j => j.p.z < z)) { L[k] = 1; S.evenement('la_' + k, {}); } sortie(S, dt, j => j.p.z < -58, () => { S.evenement('la_fin', {}); S.mets('retour', 'labo'); S.apres(2.2, () => S.suite('vallee')); }, 14);
      }
    }
  }],
  surVar(S, k, x, av) { if (k === 'la' && x >= 2) this.ouvre(S); if (k === 'noir') S.peurN = x; },
  surEvenement(S, t, d) {
    const J = S.jeu, P = J.peur, son = J.son, b = J.joueur, e = S.moi; if (!e) return;
    if (t === 'la_bip') [0, .8, 1.6].forEach(k => setTimeout(() => son.joue('alarme_loin', { v: .5, duree: .45, r: 1.5 }), k * 1000));
    else if (t === 'la_noir') { son.joue('neon_claque', { v: 1 }); son.joue('coup_fort', { v: .5, r: .6 }); son.creux?.(d.d, .15); b.panne = d.d; S.yeuxT = d.d; if (Math.random() < .5) setTimeout(() => S.hote && S.dit('sujet', hasard(['Plus près.', 'Encore.', 'Merci d\'avoir éteint.', 'Je te vois très bien.', 'Père ?', 'Rallume, si tu oses.']), 2.4), 1800); }
    else if (t === 'la_jour') { son.joue('electric', { v: .5 }); son.joue('neon', { v: .5, duree: 1.5 }); const x = S.ias.get('sujet'); if (x) { const l = x.p.distanceTo(e.p); if (l < 7) { P.choc(1 - l / 9); son.joue(l < 3.6 ? 'sursaut' : 'sursaut_grave', { v: l < 3.6 ? 1 : .7 }); } } }
    else if (t === 'la_f') { son.joue('neon_claque', { v: 1 }); son.joue('metal', { v: .6 }); const p = d.i === 1 ? v(-19, 1, -4.6) : v(22, 5, -6); son.joue('oeil_ouvre', { p, v: 1 }); setTimeout(() => { son.joue(d.i === 1 ? 'verre_brise' : 'tentacule', { p, v: 1.1, portee: 40 }); if (pres(S, p, 14)) P.choc(.7); }, 1500); }
    else if (t === 'la_porte') { son.joue('porte_metal', { p: v(...PORTE), v: 1.5, portee: 50 }); son.joue('verrou', { p: v(...PORTE), v: 1.2 }); J.secoue(.4); setTimeout(() => S.hud.dit('Haut-parleur', 'Attention. Porte de la crypte ouverte. Ne laissez pas sortir le sujet zéro.', 5, '#9fb8c4'), 2200); }
    else if (t === 'la_reveil') { this.yeux(S); if (!d.r) { b.panne = 4.2; son.joue('neon_claque', { v: 1 }); setTimeout(() => { if (e.p.x < -9) { const y = b.yaw; surgit(S, 'veilleur', e.p.clone().add(v(Math.sin(y) * .95, 0, Math.cos(y) * .95)), y + PI, { t: .95, cri: 'cri_monte', leve: 0 }); } }, 2600); } setTimeout(() => { S.jeu.son.joue('alarme', { v: .5, duree: 4 }); son.joue('infiltration', { v: .9 }); }, d.r ? 200 : 4200); setTimeout(() => S.hud.info('L\'encre monte ! Remonte, vite !', 1, 4), d.r ? 400 : 4700); }
    else if (/^la_t[123]$/.test(t)) { const z = { la_t1: -8, la_t2: -21, la_t3: -35 }[t]; [0, 1, 2, 3].forEach(i => setTimeout(() => son.joue('neon_claque', { p: v(0, 6.4, z - i * 3), v: 1.2, portee: 40 }), i * 420)); if (t === 'la_t2') setTimeout(() => { const y = b.yaw; if (e.p.z < -24 && e.p.z > -48) surgit(S, 'soldat', e.p.clone().add(v(Math.sin(y) * 3, 0, Math.cos(y) * 3)), y + PI, { t: .7, vers: 3, cri: 'cri_etouffe', humeur: 'mort' }); }, 1300); }
    else if (t === 'la_fin') { son.joue('porte_coupe_feu', { v: 1.2 }); P.choc(.6); setTimeout(() => S.hud.dit('Le sujet zéro', 'Dehors aussi, il fait noir.', 3, '#c9d6e2'), 700); }
  },
  // la petite fille en blanc : elle court devant, elle attend, elle sait par où sortir. Personne d'autre ne la suit à ta place.
  guideF(S, dt, e, f) {
    const P = S.jeu.peur, q = S.filleL; if (f < 3 || S.jeu.joueur.mort) { if (q) { P.cache(q); S.filleL = null; } return; } if ((S.tFil = (S.tFil ?? 7) - dt) > 0) return; const x = q || P.sp.get('fillette'); if (!x?.perso) return; if (!q) { S.filleL = x; S.filP = []; S.tCh = 0; }
    if ((S.tCh -= dt) <= 0) { S.tCh = .7; const L = S.phys.chemin(e.p, v(0, 0, -59), .3, true, 16000); if (L?.length) S.filP = [e.p.clone(), ...L]; } let d = 6.5, c = null; const L = S.filP; for (let i = 1; i < L.length; i++) { const l = L[i].distanceTo(L[i - 1]); if (l >= d) { c = L[i - 1].clone().lerp(L[i], d / l); break; } d -= l; c = L[i]; } if (!c) return;
    if (!q || x.p.distanceTo(c) > 16) { P.montre('fillette', c, 0, { vit: 3, ech: .86, regarde: false }); if (!q) S.jeu.son.joue('chant_fillette', { p: c, v: .6, portee: 24 }); } x.masque = false; const u = c.clone().sub(x.p), l = u.length(); if (l > .3) { x.p.addScaledVector(u, Math.min(1, dt * 3)); x.ry = Math.atan2(u.x, u.z); x.vit = 3; x.vise.set(0, 0, 0); } else { x.vit = .001; x.ry = Math.atan2(e.p.x - x.p.x, e.p.z - x.p.z); x.vise.copy(S.jeu.cam.position); }
    lumiere(S, 'filleL', x.p.clone().setY(x.p.y + 1.1), '#cfe0ff', 1.1, 5);
  },
  yeux(S) { // les murs regardent
    if (S.yeuxL) return; const g = new THREE.CircleGeometry(.045, 10), m = new THREE.MeshBasicMaterial({ color: '#ffffff' }), G = new THREE.Group(); const L = []; for (let i = 0; i < 34; i++) { const mur = i % 4, u = Math.random(), y = -8 + entre(.5, 3.2), p = mur === 0 ? [-18.84, y, -1.6 + u * 9.2, P2] : mur === 1 ? [-18.6 + u * 9.2, y, 7.84, PI] : mur === 2 ? [-18.6 + u * 9.2, y, -1.84, 0] : [-9.2, y, u * 2.6 - 1.4, -P2]; const q = new THREE.Group(); for (const s of [-1, 1]) { const x = new THREE.Mesh(g, m); x.position.x = s * .1; q.add(x); } q.position.set(p[0], p[1], p[2]); q.rotation.y = p[3]; q.visible = false; G.add(q); L.push(q); } S.jeu.scene3.add(G); S.yeuxL = G; L.forEach((q, i) => setTimeout(() => { q.visible = true; if (i % 5 === 0) S.jeu.son.joue('oeil_ouvre', { p: q.position.clone(), v: .7 }); }, 500 + i * 60 * Math.random() * 2));
  },
  img(S, dt) {
    const J = S.jeu, b = J.joueur, e = b?.e; if (!e || S.lieu !== 'labo') return; const f = la(S), n = noir(S), x = S.ias.get('sujet'), son = J.son;
    if (S.v.laF1 && S.v.laF2 && f < 1 && S.hote) S.mets('la', 1);
    // le pouls rouge de la fin, le même pour tous à peu de chose près
    if (f >= 3) { S.tP = (S.tP || 0) + dt; S.pulsL = S.tP % 2.7 < 1.75 ? 1 : 0; } else { S.tP = 0; S.pulsL = 1; }
    this.guideF(S, dt, e, f); if (x && b.heros === 'ashura' && !S.asV && x.p.distanceTo(e.p) < 5 && !n) { S.asV = 1; S.hud.info('Il a ton visage.', 1, 4); }
    if (x) { const fig = !(n || f >= 3 && !S.pulsL || eteinte(S, piece(x.p)) && x.vit > .1); x.d.saccade = fig ? .001 : 10; if (!fig && x.vit > .4) { S.tPas = (S.tPas || 0) - dt; if (S.tPas <= 0) { S.tPas = .24; son.joue(x.p.y > -7.5 && Math.abs(x.p.x) < 9 ? 'metal' : 'pas_dur', { p: x.p.clone(), v: .7, r: entre(.9, 1.15), portee: 30 }); } } const l = x.p.distanceTo(e.p); if (n || f >= 3) S.frayeur?.(clamp(1.1 - l / 11, 0, .9)); lumiere(S, 'sujetY', x.p.clone().setY(x.p.y + (x.H || 1.5) * .9), '#eef4ff', n ? .22 : 0, 1.6); }
    VEIL.forEach((q, i) => { const c = charge(S, i); if (c > 0) lumiere(S, 'laV' + i, v(q[0], q[1] + .42, q[2]), '#ffb259', (c > 1 ? 1 : .55) * (n ? 1 : .55) * (c > 1 ? 1 : .75 + .25 * Math.sin(S.t * 13) * Math.sin(S.t * 7)), c > 1 ? 5.2 : 4); else S.jeu.lampes.delete('laV' + i); });
    const o = S.objets.get('blinde'); if (o?.ouvre && o.ouvre < 1) { o.ouvre = Math.min(1, o.ouvre + dt / 2.6); if (o.m) o.m.position.z = 4 + 2.5 * o.ouvre; }
    // l'encre
    if (f >= 3) { lumiere(S, 'laR', v(clamp(e.p.x, -7, 7), e.p.y + 3.2, e.p.z > -9 ? clamp(e.p.z, -7, 7) : e.p.z - 3), '#ff1c14', S.pulsL * 2.1, 13); S.eauE += ((S.v.laE ?? -9) - S.eauE) * Math.min(1, dt * 3); if (!S.mEncre) { S.mEncre = new THREE.Mesh(new THREE.PlaneGeometry(60, 30, 40, 20), new THREE.MeshBasicMaterial({ color: '#030205' })); S.mEncre.rotation.x = -P2; J.scene3.add(S.mEncre); S.eauE = S.v.laE ?? -9; } const m = S.mEncre; m.position.set(0, S.eauE, 0); const A = m.geometry.attributes.position; for (let i = 0; i < A.count; i++) A.setZ(i, Math.sin(A.getX(i) * 1.3 + S.t * 2) * .05 + Math.sin(A.getY(i) * 1.7 - S.t * 1.6) * .05); A.needsUpdate = true; const sous = S.eauE - e.p.y; b.lent = sous > .1 ? clamp(1 - sous * .55, .35, 1) : 1; boucle(S, 'encreL', 'eau', v(e.p.x, S.eauE, e.p.z), true, { v: .9, portee: 22 }); if (sous > .3 && (S.tEn = (S.tEn || 0) - dt) < 0) { S.tEn = .6; son.joue('pas_encre', { v: .8 }); } }
  }
};
const f2 = S => S.v.laF1 && S.v.laF2;
