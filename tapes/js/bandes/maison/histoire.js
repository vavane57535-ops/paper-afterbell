// Le déroulé de la cassette 01, sans ordre imposé : chaque chose arrive quand sa cause arrive. Un fait est acquis dès qu'il s'est produit, et rien n'attend une corvée.
// Une seule conversation à la fois (F.D). « grave » : une scène qu'aucune autre ne doit couper.
import * as THREE from 'three';
import { reglages as R, nomTouche } from '../../noyau/reglages.js';
import { OUV, LIEUX, TERRAIN, E1 } from './plan.js';
import { OBJECTIFS, AIDES, CONSEILS } from './textes.js';
import { NOM_PORTE, NOM_VITRE } from './acces.js';
import { devant, face, BUREAU } from './simon.js';
import { DEVANT } from './daniel.js';
import { fins } from './fins.js';
const V = THREE.Vector3, GRAVES = ['A', 'C', 'rep', 'D', 'F', 'HP', 'G', 'reste', 'saisie', 'photo', 'H'], FACADE = ['f-cuisine', 'f-salon'], tire = ([a, b]) => a + Math.random() * (b - a);
export class Histoire {
  constructor(F) { this.F = F; this.v = new V(); this.w = new V(); }
  get f() { return this.F.e.faits; } get promis() { return this.f.promis; }
  grave() { const n = this.F.D.conv?.nom; return !!n && GRAVES.includes(n) || !!this.F.tel.ligne || !!this.F.tel.hautLigne || !!this.F.tel.annonce; }

  // ce que Noa a perçu : jamais ce que le jeu sait. connu : Simon s'est présenté (ou l'on a coupé court plusieurs fois)
  percu(s = 20) { const m = this.F.simon.souvenirJ; return !!m && this.F.t - m.t < s; } get connu() { return !!this.f.D3 || (this.f.Dcoupe || 0) >= 3; } get croitDedans() { return !!this.F.simon.souvenirJ?.dedans; }

  // ── départ ou reprise de la bande
  debut() {
    const F = this.F, e = F.e, f = this.f; Object.assign(this, { fini: null, pris: false, lecon: null, force: null, enPlace: 0, voitT: 0, tObj: 0, dernObj: -99, relT: 0, montre: null, regT: -99, d11: -99, e06: -99, passeT: -99, flashs: [], tPhoto: 0, tVuPoste: 0, aide: 0, bruitT: -99, panneDans: f.panneArmee && !f.panne ? 25 : null, sansSigne: 0, gT: -99, sansRep: 0, photoN: 0, photoBas: true });
    for (const k of ['faceT', 'chasseT', 'reculeJusque']) if (f[k] > F.t) delete f[k]; if (f.cleTombee) { f.cleTombee = false; F.O.metCle(null); } // ces heures-là sont celles de la séance d'avant
    F.noir = 1; F.fils.lance((function* () { yield .25; F.noir = 0; })(), 'ouvre'); F.rec = '▶';
    if (!f.parti) { F.fils.lance(this.A(), 'daniel'); return; } if (f.cle && !f.C) F.fils.lance(this.appelC(3), 'C'); if (e.daniel === 'devant') { F.daniel.place(...(e.devant || DEVANT), Math.PI, TERRAIN); F.daniel.etat = 'devant'; F.O.gvo.visible = true; F.O.placeAuto(4.6, 13.6, Math.PI * .86, .6); F.fils.lance(this.attendDaniel(), 'daniel'); } if (!F.simon.actif) F.simon.place(-14.5, 22.5, 2.6, TERRAIN);
  }
  sauve() { const F = this.F; if (F.raz || this.fini || this.pris || F.simon.but === 'chasse') return; F.surSauve?.(F.prend()); this.sauveT = F.t; }
  // une conversation, et l'on attend qu'elle soit finie
  *parle(nom, g, prio = 3) { let fini = false; if (!this.F.D.lance(nom, g, { prio, fin: () => { fini = true; } })) return false; yield () => fini; return true; }

  // ── A. UNE MINUTE AVANT DE PARTIR ─────────────────────────
  *A() {
    const F = this.F, H = this, e = F.e, f = this.f, D = F.daniel, X = F.D, S = F.simon, d = F.M.portes.derriere, m = face('derriere', 1.15), ici = () => ({ p: D.tp, portee: 20 }); S.place(-8.1, -12.2, 2.5, TERRAIN); S.fige = true;
    const P = devant('derriere', -.66, .10); D.remet('maison'); D.place(P.x, P.z, Math.PI, 0); D.c.geste('tient', { masque: 'haut', tenir: true, fondu: .1 }); yield 1.0; d.remue(1); F.son('poignee_resiste', { p: m, v: .9 }); F.son('porte_grince', { p: m, v: .5 }); yield .9; D.reg = F.cam.position; D.c.regard = D.reg;
    // le prénom : dehors, quelque chose craque, puis du gravier
    F.fils.lance((function* () { yield .7; S.bruit('marche_grince', S.tp, null, 1.1, 26); yield .5; F.legende('Un craquement, dehors, puis du gravier', S.tp, 4); S.fige = false; f.nomEntendu = true; })(), 'dehors'); yield* this.parle('A', function* () { yield* X.dis('A01', ici()); }); F.objectif('porte');
    let mode = null, t = 0, k02 = false; const dit02 = () => { if (k02) return; k02 = true; X.lance('A', function* () { yield* X.dis('A02', ici()); }, { prio: 3 }); }, clac = () => { F.leve('derriere', 0); F.verrou('derriere', 'mis', 'daniel'); };
    this.lecon = { actions: () => [{ l: 'Maintenir la porte', maintien: R.gesteSimple ? 0 : 2.6, libre: true, debut: () => { d.remue(3); F.son('verrou_leve', { p: m, v: .8 }); dit02(); H.tient = true; H.c1 = false; }, pendant: k => { F.leve('derriere', k); if (k > .5 && !H.c1) { H.c1 = true; F.son('verrou_vide', { p: m, v: .9 }); F.legende('Premier clic', m, 1.6); } }, lache: () => { F.leve('derriere', 0); H.tient = false; }, fait: () => { H.tient = false; if (!k02) dit02(); clac(); F.legende('Deuxième clic', m, 1.8); mode = 'tenue'; } }] };
    yield dt => { if (!this.tient) t += dt; if (!mode && d.verrou === 'mis') mode = 'deja'; const loin = !D.proche(6.5); return mode || t > (loin ? 5 : 11) && !X.occupe; };
    this.lecon = null; if (!mode) { mode = 'montree'; if (!k02) { k02 = true; yield* this.parle('A', function* () { yield* X.dis('A02', ici()); }); } else yield () => !X.occupe; F.son('verrou_leve', { p: m, v: .9 }); let u = 0; yield dt => { u += dt; F.leve('derriere', Math.min(1, u / 1.2)); if (u > .7 && !H.c1) { H.c1 = true; F.son('verrou_vide', { p: m, v: .9 }); } return u > 1.4; }; clac(); }
    f.lecon = mode; F.evt('lecon', mode); D.c.stop('tient', .4); yield () => !X.occupe; if (mode === 'deja') { D.c.geste('bouton', { masque: 'haut' }); d.remue(); F.son('poignee_resiste', { p: m, v: .8 }); yield .7; yield* this.parle('A', function* () { yield* X.dis('A04', ici()); }); } else yield* this.parle('A', function* () { yield* X.dis('A03', ici()); }); if (D.proche(8)) F.indice('verrou');
    // pourquoi une serrure neuve : seulement si l'on demande
    if (D.proche(5)) yield* this.parle('A', function* () { const la = () => D.proche(6.5); if (!(yield* X.choix([{ l: 'T’as changé la serrure ?' }], { duree: 6, tant: la }))) { yield* X.dis('A05'); yield* X.dis('A06', ici()); if (!(yield* X.choix([{ l: 'Il en manque combien ?' }], { duree: 7, tant: la }))) { yield* X.dis('A07'); F.son('clefs', { p: D.tp, v: .7 }); D.c.geste('regarde', { masque: 'haut' }); yield .8; yield* X.dis('A08', ici()); f.manqueCle = true; yield .4; } } });
    // il part : les assiettes, l'entrée, la voiture
    D.reg = null; D.c.regard = null; yield* D.va([-4.05, 5.75], 1.5); yield D.vers(F.O.p.assiettes); if (!f.A09) { f.A09 = true; D.reg = F.cam.position; yield* this.parle('A', function* () { yield* X.dis('A09', ici()); }); D.reg = null; } yield* D.va([-.35, 5.75], 1.5); D.reg = F.cam.position; D.c.regard = D.reg; yield D.vers(F.joueur.p); yield* this.parle('A', function* () { yield* X.dis('A10', ici()); if (D.proche(9) && !(yield* X.choix([{ l: 'Et s’il est blessé ?' }], { duree: 6, tant: () => D.proche(11) }))) { yield* X.dis('A11'); yield .5; yield* X.dis('A12', ici()); } });
    D.reg = null; D.c.regard = null; let par = 'entree'; if (!(yield* D.va(devant('entree', 1.0), 1.5))) { par = 'derriere'; yield* X.seul('A14', { ...ici(), prio: 1 }); D.par = 'derriere'; yield* D.va(devant('derriere', 1.0), 1.55); } D.par = null; yield* D.referme(par); F.note('Daniel s’en va.'); f.partPar = par; yield* D.monte(); this.parti();
  }
  parti() { const F = this.F, e = F.e, f = this.f; if (f.parti) return; f.parti = true; f.partiT = e.temps; e.phase = 'seul'; e.pluie = Math.max(e.pluie, .12); F.simon.fige = false; if (!e.tel.lu) F.objectif('message'); else F.objectif('verifie'); this.sauve(); }
  // les deux scènes commencent quand la bande est finie, ou après un moment de liberté
  libreCle() { return !!this.f.bandeFinie || this.F.e.temps - (this.f.partiT || 0) > this.F.V.libre; }

  // ── C. L'APPEL DE DANIEL ──────────────────────────────────
  *appelC(delai) {
    const F = this.F, T = F.tel, X = F.D, f = this.f; yield delai; yield () => !this.grave() && !T.combine; if (f.C) return; T.arrete(); F.objectif('sonne'); T.sonne = true; T.repondu = false; F.e.pluie = Math.max(F.e.pluie, .35);
    for (let i = 0; i < F.V.sonneries && !T.repondu; i++) { T.vibre = true; const h = F.son('tel_sonne', { p: T.p, v: 1, portee: 40 }); F.legende('Le téléphone sonne, dans le bureau', T.p, 3); let t = 0; yield dt => { t += dt; if (t > 1.9) T.vibre = false; if (T.repondu) h?.stop(.03); return T.repondu || t > 3.7; }; } T.sonne = T.vibre = false; if (T.repondu) { yield* this.convC(); return; }
    T.annonce = true; try { const o = { p: T.prep, portee: 15, tant: () => !T.combine }; F.son('rep_clic', { p: T.prep, v: .8 }); yield* this.parle('rep', function* () { yield .5; if (!(yield* X.dis('R01', o)).fini) return; F.son('rep_bip', { p: T.prep, v: .7, portee: 15 }); yield 1; const a = yield* X.dis('C10', o); if (!a.fini) return; F.e.tel.C = true; const b = yield* X.dis('C11', o); if (a.ouie > .5 && b.ouie > .4) F.e.tel.lu = true; F.son('ligne_coupee', { p: T.prep, v: .5, portee: 12 }); yield 1; }, 4); } finally { T.annonce = false; } if (T.repondu && T.combine) { yield* this.convC(); return; } F.e.tel.C = true; if (!F.e.tel.lu) F.e.tel.neuf = true; f.C = 'repondeur'; F.note('Daniel laisse un message.'); this.apresAppel();
  }
  *convC() {
    const F = this.F, T = F.tel, X = F.D, f = this.f, o = { tant: () => T.combine }; if (f.D3) { T.ligne = 'F'; f.C = 'repondu'; f.neufVu = true; F.objectif('ligne'); F.note('Daniel appelle.'); yield .3; yield* this.parle('F', this.convF(), 4); if (!T.hautLigne) { T.ligne = null; if (T.combine) T.raccroche(); } this.apresAppel(); return; } T.ligne = 'C'; f.C = 'repondu'; F.objectif('ligne'); yield .3; yield* this.parle('C', function* () { for (const id of ['C01', 'C02', 'C03', ...(f.gesteEntendu ? ['C04', 'C05'] : ['C06']), 'C07', 'C08', 'C09']) if (!(yield* X.dis(id, o)).fini) return; yield .3; F.son('ligne_coupee', { v: .5, tel: true }); yield .8; }, 4); T.ligne = null; if (T.combine) T.raccroche(); f.neufVu = true; F.note((f.appels ? 'Noa appelle Daniel.' : 'Daniel appelle.') + ' Il fait demi-tour.'); this.apresAppel();
  }
  apresAppel() { const F = this.F; F.fils.lance((function* (H) { yield 1.2; if (!H.f.D && !H.fini) F.objectif('verifie'); })(this), 'apresC'); F.simon.calme = F.t; }
  apresC() { return !!this.f.C; }

  // ── appeler Daniel ────────────────────────────────────────
  appelle() {
    const F = this.F, T = F.tel, X = F.D, f = this.f, H = this; if (this.fini || this.grave() || T.lecture && !T.arrete()) return; T.prend(); T.ligne = 'F'; F.objectif('ligne'); F.e.faits.appels = (f.appels || 0) + 1;
    F.fils.lance((function* () { F.son('tel_compose', { v: .5 }); F.bruit(T.p, 4, 'le cadran du téléphone', 'tel'); yield 1.9; for (let i = 0; i < 2 && T.combine; i++) { F.son('tel_tonalite', { v: .45, tel: true }); yield 1.7; } if (!T.combine) { T.ligne = null; if (F.e.phase !== 'visite') F.objectif(F.e.tel.lu ? 'verifie' : 'message'); return; } if (!f.C) { yield* H.convC(); return; } yield* H.parle('F', H.convF(), 4); if (!T.hautLigne) { T.ligne = null; if (T.combine) T.raccroche(); } })(), 'appel');
  }
  convF() {
    const H = this, F = this.F, T = F.tel, X = F.D, f = this.f, S = F.simon, o = { tant: () => T.combine }; return function* () {
      const dis = function* (id) { return (yield* X.dis(id, o)).fini; }, tout = function* (L) { for (const id of L) if (!(yield* dis(id))) return false; return true; }; const devantLui = S.actif && S.dedans && S.piece === F.zone;
      if (f.promis === 'appel' && !f.F22) { f.F22 = true; if (!(yield* tout(['F22', 'F08']))) return; } else if (devantLui) { if (!(yield* dis('F09'))) return; } else if (f.F08) { if (!(yield* dis('F08'))) return; }
      else { const m = S.souvenirJ, la = m && F.t - m.t < 30 ? m.dedans ? 'F02b' : 'F02a' : 'F02c'; if (!(yield* tout(['F01', la, 'F03']))) return; if (f.demandeMessage) { if (!(yield* dis('F04'))) return; yield 1.2; if (!(yield* dis('F05'))) return; if (f.ouiB01) { if (!(yield* tout(['F06', 'F07']))) return; } } if (!(yield* dis('F08'))) return; } f.F08 = true;
      const sur = () => !S.actif || !S.dedans || S.dj > 6 && S.piece !== F.zone, etat = () => F.daniel.etat === 'devant' && !f.signe ? sur() ? 2 : 1 : 0; for (;;) { const e0 = etat(), dehors = e0 === 2; let ch = 0, tch = F.t; const L = [{ k: 'hp', l: 'Activer le haut-parleur' }, ...(dehors ? [{ k: 'loin', l: 'J’suis à l’écart. Vas-y.' }] : f.Happel || e0 ? [] : [{ k: 'sortir', l: 'Je veux sortir de là' }]), { k: 'fin', l: 'Raccrocher' }], r = yield* X.choix(L, { duree: f.Happel ? 400 : 60, tant: () => { if (etat() !== e0) ch += F.t - tch; else ch = 0; tch = F.t; return T.combine && ch < 1.2; } }); if (r === -2 && T.combine) continue; if (r < 0) return; const k = L[r].k;
        if (k === 'hp') { H.metHP(); return; } if (k === 'fin') return; if (k === 'loin') { yield* X.dis('H04', o); H.signe('combine'); return; } if (!(yield* tout(['H01', 'H02']))) return; f.Happel = true; F.e.appelT = F.e.temps; F.note('Noa demande à sortir.'); }
    };
  }
  // ── F. LA VOIX DE DANIEL, SUR HAUT-PARLEUR ────────────────
  metHP() { const F = this.F, T = F.tel, H = this; T.combine = false; F.O.reposeComb(); T.haut = T.hautLigne = true; T.ligne = 'HP'; F.son('hp_clic', { p: T.p, v: .9 }); F.objectif('hp'); this.f.F_coupe = false; F.fils.lance((function* () { yield () => !F.D.occupe; yield* H.parle('HP', H.convHP(), 5); if (!H.fini) H.finHP(); })(), 'HP'); }
  finHP() { const T = this.F.tel, f = this.f; T.haut = T.hautLigne = false; T.ligne = null; this.montreMain = 0; if (f.promis === 'appel' && !this.fini) { f.promis = null; this.gT = this.F.t + 40; } }
  coupeHP() { const F = this.F, T = F.tel; if (!T.hautLigne) return; F.son('hp_clic', { p: T.p, v: .8 }); F.son('tel_raccroche', { p: T.p, v: .6 }); this.f.F_coupe = true; F.note('Le haut-parleur est coupé.'); if (F.D.conv?.nom === 'HP') F.D.arrete('HP'); this.finHP(); }
  convHP() {
    const H = this, F = this.F, T = F.tel, X = F.D, S = F.simon, f = this.f, D = { p: T.p, portee: 17, tant: () => T.hautLigne }, Q = { p: S.tp, portee: 24, tant: () => T.hautLigne }; return function* () {
      const tout = function* (L) { for (const [id, o, a] of L) { if (a) yield a; if (!(yield* X.dis(id, o)).fini) return false; } return true; };
      yield 1.0; let ouvre = false; if (f.F12) { let t = 0; yield dt => { t += dt; return !T.hautLigne || H.simonEcoute(T.p) || t > 90; }; if (!T.hautLigne) return; ouvre = H.simonEcoute(T.p); if (ouvre) { S.nettoie(); S.libere(8); S.veut('voix', 'la voix de Daniel est revenue', S.g_voix, 8); } } else for (let i = 0; i < 2 && !ouvre; i++) { if (i) { let t = 0; F.annonce('La ligne reste ouverte. Il est trop loin pour entendre.', 5); yield dt => { t += dt; return !T.hautLigne || H.simonEcoute(T.p) || t > 90; }; if (!T.hautLigne) return; if (t > 90) break; } F.peur.tais(1); yield .9; ouvre = H.simonEcoute(T.p); if (ouvre) { F.peur.tais(6); S.nettoie(); S.libere(8); S.veut('voix', 'Daniel vient de dire son nom', S.g_voix, 8); S.bruit('metal_lache', S.tp, 'Le métal lâche', 1.6, 26); F.peur.sommet(); } if (!(yield* X.dis('F10', D)).fini) return; ouvre = ouvre || H.simonEcoute(T.p); if (ouvre && S.but !== 'voix') S.veut('voix', 'Daniel vient de dire son nom', S.g_voix, 8); }
      if (!ouvre) { F.son('ligne_coupee', { p: T.p, v: .6, portee: 14 }); F.legende('La ligne a coupé', T.p, 3); yield 1; return; } if (!f.F10) { f.F10 = true; F.note('Daniel l’appelle. Sa main s’arrête.'); } let t = 0; yield dt => { t += dt; return !T.hautLigne || S.placeVoix || t > 45; }; if (!T.hautLigne) return; yield 1.2; if (!f.F12) { if (!(yield* tout([['F11', Q], ['F12', Q, 1.1]]))) return; f.F12 = true; }
      // huit secondes où rien n'arrive : couper, parler, ou se taire
      const pres = () => T.pres; let r; { const L = pres() ? [{ l: 'Je coupe' }, { l: 'Parle-lui.' }] : [{ l: 'Parle-lui.' }]; r = yield* X.choix(L, { duree: F.V.choixF, tant: () => T.hautLigne }); if (r === -2) return; if (pres() && L.length > 1 && r === 0) { H.coupeHP(); return; } if (r >= 0) yield* X.dis('F12n', { tant: () => T.hautLigne }); }
      S.teteVoix = .2; if (!(yield* tout([['F13', Q, .6], ['F14', D, .1], ['F15', Q, .9], ['F16', D, .5], ['F17', Q, 2.6], ['F18', D, .4], ['F19', Q, 1.6], ['F20', D, .5], ['F21', Q, 1.4]]))) return; f.F21 = true; H.resolution('assiette');
    };
  }

  // ── D. LA PREMIÈRE CONVERSATION ───────────────────────────
  // mode : vitre (n), face (dehors), seuil (il est entré, ou la porte est ouverte)
  lanceD(mode, n) { const H = this, f = this.f, F = this.F; if (f.D && (f.D !== 'absent' || this.connu) || this.fini || this.grave()) return false; this.ouD = { mode, n }; const deb = F.t; return F.D.lance('D', this.convD(mode, n), { prio: 3, fin: ok => { H.montre = null; if (f.D3) { f.D = mode; H.apresD(); } else if (F.t - deb > 1) f.Dcoupe = (f.Dcoupe || 0) + 1; } }); }
  convD(mode, n) {
    const H = this, F = this.F, S = F.simon, X = F.D, f = this.f, o = { p: S.tp, portee: mode === 'vitre' ? 30 : 26, canal: mode === 'vitre' ? 'vitre' : undefined }, la = () => S.actif && S.tp.distanceTo(F.cam.position) < 17 && !['chasse', 'saisit'].includes(S.but); return function* () {
      const b = H.sonAudible() ? 'D01' : 'D02'; if (!f.dAppel) { yield* X.dis(b, { ...o, tant: la }); f.dAppel = true; } else yield* X.dis('D02', { ...o, tant: la }); if (!la()) return; F.objectif(mode === 'vitre' ? 'parler' : 'face'); yield .9; const r = yield* X.dis('D03', { ...o, tant: la }); if (!r.fini || r.ouie < .3) return; // personne n'a entendu : il ira parler ailleurs
      f.D3 = true; F.note(mode === 'vitre' ? 'Quelqu’un parle, ' + H.nomVitre(n) + '.' : 'Quelqu’un pose une question.'); yield* H.questions(o, la, F.V.silenceD, mode === 'vitre')();
      if (H.peutD11()) { yield .8; H.montre = F.O.p.rep; if ((yield* X.dis('D11', { ...o, tant: la })).ouie > .3) f.demandeMessage = true; H.d11 = F.t; yield 1.2; }
    };
  }
  // les questions qui restent ; chacune se pose une fois, dans l'ordre que l'on veut
  questions(o, la, duree, silence) {
    const F = this.F, X = F.D, f = this.f, H = this; return function* () {
      let dit = 0; for (;;) { const L = [!f.D05 && { l: 'Comment tu connais mon prénom ?', k: 'D04' }, !f.D07 && { l: 'J’ai jamais parlé à Alice.', k: 'D06' }, !f.D09 && { l: 'Daniel t’a dit de plus venir.', k: 'D08' }].filter(Boolean); if (!L.length) return; const r = yield* X.choix(L, { duree: dit ? Math.min(7, duree) : duree, tant: la }); if (r === -2) return; if (r === -1) { if (!dit && silence && !f.D10) { f.D10 = true; yield* X.dis('D10', { ...o, tant: la }); } return; }
        dit++; const k = L[r].k; yield* X.dis(k); yield .7; if (k === 'D04') { f.D05 = true; H.montre = F.simon.dedans ? null : new V(-7.4, 1, -11.8); yield* X.dis('D05', { ...o, tant: la }); F.indice('prenom'); yield .7; H.montre = null; } else if (k === 'D06') { f.D07 = true; if ((yield* X.dis('D07', { ...o, tant: la })).ouie > .3) f.demandeMessage = true; } else { f.D09 = true; yield* X.dis('D09a', { ...o, tant: la }); yield 1.4; yield* X.dis('D09b', { ...o, tant: la }); } }
    };
  }
  get muetD() { const f = this.f; return !!(f.D05 && f.D07 && f.D09) && !(!f.simonAEcoute && (f.simonB?.B01 && !f.E01 || this.peutD11())); }
  // il attend une réponse : la première fois, puis de nouveau un peu plus tard si Noa s'est tu. Jamais de choix fait à sa place
  get attendReponse() { const f = this.f; return f.G === 'dit' && !f.promis && !f.suffit && !f.suiteLancee && !this.fini && this.sansRep < 2; }
  get veutG() { const f = this.f; return !!f.simonAEcoute && !f.promis && (f.G !== 'dit' || !f.suffit && !f.suiteLancee && this.F.t > this.gT); }
  // sa demande : une seule fois si Noa l'a entendue, et jamais quand il est déjà devant le répondeur
  peutD11() { const f = this.f, S = this.F.simon; return !f.demandeMessage && !f.simonAEcoute && !(S.dedans && S.piece === 'hobby'); }
  posture() { const F = this.F, S = F.simon; if (this.montre) S.regarde(this.montre, .5); else if (F.espace.voit(S.tp, F.cam.position)) S.regarde(F.cam.position, .5); }
  apresD() { const F = this.F, e = F.e, f = this.f; if (F.raz || e.phase === 'visite') return; e.phase = 'visite'; e.pluie = Math.max(e.pluie, .55); f.DT = e.temps; e.presence = 0; if (e.objets.torche !== 'joueur') f.sansLampe = true; F.objectif(this.objectifVisite()); this.sauve(); if (!F.simon.dedans) F.fils.lance((function* (H) { yield 9; yield () => !H.grave() && !F.D.occupe; if (Math.random() < .85) yield* F.peur.trois(); })(this), 'trois'); }
  // on lui reparle quand on veut : il répond toujours quelque chose, ou l'on voit qu'il se tait
  peutParler() { const F = this.F, S = F.simon; if (!S.actif || this.fini || this.pris || F.joueur.cache || F.D.occupe || ['chasse', 'saisit', 'voix', 'daniel', 'attend', 'grimpe'].includes(S.but)) return false; const d = S.tp.distanceTo(F.cam.position); return d < (S.dedans !== (F.zone !== 'dehors') ? 4.4 : 4.6) && F.espace.voit(F.cam.position, S.tp); }
  reparle(seul) {
    const F = this.F, S = F.simon, f = this.f, X = F.D, o = { p: S.tp, portee: 24 }, la = () => S.actif && S.tp.distanceTo(F.cam.position) < 9; if (!this.connu) { S.regarde(F.cam.position, 3); return this.lanceD(S.dedans ? 'seuil' : F.zone === 'dehors' ? 'face' : 'vitre', this.vitreProche()); } if (f.simonAEcoute && f.G !== 'dit') return this.rencontre(true); if (f.G && !f.promis && !(seul && f.suffit)) return this.lanceG(true); if (seul && this.muetD) return false; // il s'est approché de lui-même et n'a plus rien à dire : il regarde
    return X.lance('questions', (function* (H) { S.regarde(F.cam.position, 3); if (!f.D05 || !f.D07 || !f.D09) yield* H.questions(o, la, 7, false)(); else if (!f.simonAEcoute && (f.simonB?.B01 && !f.E01 || H.peutD11())) { yield .3; const id = f.simonB?.B01 && !f.E01 ? 'E01' : 'D11', r = yield* X.dis(id, o); if (r.ouie > .3) f.demandeMessage = true; if (id === 'E01') f.E01 = true; H.d11 = F.t; } else { S.regarde(F.O.p.rep, 3); F.annonce('Il ne répond pas.', 2.5); yield 1; } }).bind(null, this), { prio: 2 });
  }

  // ── E. LE BUREAU ──────────────────────────────────────────
  // il demande, à travers une vitre
  demande(n) {
    const F = this.F, S = F.simon, X = F.D, f = this.f; if (X.occupe || this.fini || !this.presVitre(n, 6)) return; if (!this.connu) { this.lanceD('vitre', n); return; } if (this.veutG) { this.lanceG(f.G === 'dit'); return; } if (f.simonAEcoute) return; const o = { p: S.tp, portee: 26, canal: 'vitre' }; if (f.simonB?.B01 && !f.E01) { f.E01 = true; X.lance('E', function* () { yield* X.dis('E01', o); }, { prio: 1 }); } else if (F.t - this.d11 > 50 && this.peutD11()) { this.d11 = F.t; X.lance('E', function* () { if ((yield* X.dis('D11', o)).ouie > .3) f.demandeMessage = true; }, { prio: 1 }); }
  }
  // avant de toucher au téléphone devant lui : un avertissement, puis il s'interpose
  touchePoste() {
    const F = this.F, S = F.simon, f = this.f; if (!S.actif || !S.dedans || f.simonAEcoute || f.promis) return true; const d = Math.hypot(S.c.p.x - F.O.p.tel.x, S.c.p.z - F.O.p.tel.z); if (S.etage || d > 3.6 && !S.voit) return true; if (d < 1.5) { F.annonce('Il est devant le bureau.', 2.5); this.recule(); return false; } if (!f.avertiPoste) { f.avertiPoste = true; S.mem.averti++; this.recule(); return true; } if (S.voit) S.veut('chasse', 'on touche au téléphone avant lui', S.g_chasse, 5, 'poste'); return true;
  }
  recule() { const F = this.F, S = F.simon; if (F.t - this.e06 < 18 || F.D.occupe) return; this.e06 = F.t; F.D.lance('E', function* () { yield* F.D.dis('E06', { p: S.tp, portee: 14 }); }, { prio: 1 }); }
  barre() { const S = this.F.simon; if (this.f.simonAEcoute) return; S.mem.averti++; this.barres = (this.barres || 0) + 1; if (this.barres > 2) this.peutChasser('pres'); }
  auPoste() { const F = this.F; this.f.auPoste = true; this.f.simonPrese = true; if (!this.f.simonAEcoute && !this.grave()) F.objectif('detourner'); }
  // ce que Simon entend du répondeur
  simonEcoute(p) { const F = this.F, S = F.simon; return S.actif && !!F.acou.entendu(p, F.V.bruit.hp, S.c.p); }
  simonSaVoix(id) { const S = this.F.simon; if (id[0] === 'B' && !this.f.G) S.veut('saVoix', 'il entend sa propre voix', S.g_saVoix, 5); }
  simonEntendLigne(id, L) { const f = this.f, F = this.F, B = f.simonB ||= {}; B[id] = true; if (id === 'B03' && L.simon.includes('B01') && L.simon.includes('B02')) { f.simonAEcoute = true; F.evt('simon_ecoute'); } if (id[0] === 'C') f.simonC = true; }
  finitSaPhrase(L) { const F = this.F, S = F.simon, f = this.f, q = F.O.p.rep, w = devant('f-bureau', 1); if (f.G01 || !L.simon.includes('B01') || !L.simon.includes('B02')) return false; if (Math.min(Math.hypot(S.c.p.x - q.x, S.c.p.z - q.z), Math.hypot(S.c.p.x - w.x, S.c.p.z - w.z)) > 3) return false; f.G01 = true; F.note('Il finit sa propre phrase.'); return true; }

  // ── G. ENTENDRE SON ANCIENNE VOIX ─────────────────────────
  rencontre(force) { const f = this.f, F = this.F; if (this.fini || F.D.occupe) return false; if (!this.connu) return this.lanceD('seuil'); if (this.veutG || force && f.simonAEcoute && f.G !== 'dit') return this.lanceG(f.G === 'dit'); if (F.t - this.d11 > 40 && this.peutD11()) { this.d11 = F.t; return F.D.lance('E', function* () { if ((yield* F.D.dis('D11', { p: F.simon.tp, portee: 18 })).ouie > .3) f.demandeMessage = true; }, { prio: 1 }); } return false; }
  lanceG(suite) {
    const H = this, F = this.F, S = F.simon, X = F.D, f = this.f, o = { p: S.tp, portee: 24 }, la = () => S.actif && S.tp.distanceTo(F.cam.position) < 14; if (this.grave() || S.tp.distanceTo(F.cam.position) > 8) return false; if (!this.connu) return this.lanceD(S.dedans ? 'seuil' : F.zone === 'dehors' ? 'face' : 'vitre', this.vitreProche()); F.peur.sommet();
    return X.lance('G', function* () { if (!suite) { f.G = 'commence'; yield .6; yield* X.dis('G02', o); yield .7; yield* X.dis(f.dateVue ? 'G03' : 'G04'); yield 1.1; if ((yield* X.dis('G05', o)).ouie > .3) f.demandeMessage = true; } else F.annonce('Il attend une réponse.', 3.5); f.G = 'dit'; H.gT = F.t + 40; const r = yield* X.choix(['Lui faire écouter le reste', 'Je vais appeler Daniel', 'Ça suffit'].map(l => ({ l })), { duree: 16, tant: la }); if (r < 0) H.sansRep++; H.gT = F.t + (H.sansRep < 2 ? 40 : 100); if (r < 0) return; H.sansRep = 0; f.promis = ['reste', 'appel', 'suffit'][r]; if (r === 2) f.reculeJusque = F.t + 26; }, { prio: 3, fin: () => { H.suiteG(); } });
  }
  // au répondeur : « Lui faire écouter la suite », quoi qu'on lui ait répondu avant
  peutSuite() { const f = this.f; return !!f.simonAEcoute && f.G === 'dit' && !f.suiteLancee && !this.fini; }
  lanceSuite() { const S = this.F.simon, f = this.f; f.promis = 'reste'; f.suiteLancee = true; this.F.objectif(S.dedans ? 'reste' : 'attendFenetre'); if (S.but !== 'reste') S.veut('reste', 'il veut entendre les autres messages', this.gReste(), 6); }
  suiteG() {
    const F = this.F, S = F.simon, f = this.f; if (this.fini || F.raz) return; F.evt('G'); if (!f.promis) return; if (f.promis === 'reste') { F.objectif(S.dedans ? 'reste' : 'attendFenetre'); S.veut('reste', 'il veut entendre les autres messages', this.gReste(), 6); } else if (f.promis === 'appel') { F.objectif('bureau'); S.veut('laisse', 'on va appeler Daniel devant lui', this.gLaisse(), 5); } else { F.objectif(F.daniel.etat === 'devant' ? 'signe' : 'bureau'); if (!f.moteurDans) f.moteurDans = 14; S.decide(); }
  }
  // il va au répondeur et écoute la fin de la bande. Dehors, il attend qu'on la fasse tourner
  gReste() {
    const H = this; return function* () {
      const F = this.F, T = F.tel, X = F.D, f = H.f; for (let essai = 0; essai < 4; essai++) { if (this.dedans) { yield* this.auBureau(() => !(f.suiteLancee && this.tp.distanceTo(F.O.p.rep) < 4)); yield this.tourneVers(F.O.p.rep); } else { yield* this.va(devant('f-bureau', 1.4)); yield this.tourneVers(F.O.p.rep); }
        if (this.dedans) { yield* this.reste(1.2); if (!F.D.occupe && !T.ligne) { if (!f.suiteLancee) { this.c.geste('bouton', { masque: 'haut' }); yield .5; } break; } } else { F.annonce('Il attend à la fenêtre du bureau. Le répondeur peut lui faire entendre la suite.', 6); let ok = false; yield* this.reste(90, () => { this.regarde(F.O.p.rep, .5); if (f.suiteLancee) ok = true; return ok; }); if (!ok) { f.promis = null; H.gT = F.t + 40; return; } break; } yield* this.reste(2); }
      let fini = false; T.haut = true; T.lecture = { mode: 'hp', qui: 'suite', entendues: [], simon: [] }; const p = F.O.p.rep, o = { p, tel: true, canal: 'hp', portee: 15 }; X.lance('reste', function* () { F.son('rep_clic', { p, v: .8 }); yield .7; if (F.e.tel.C) { F.son('rep_bip', { p, v: .5, portee: 14 }); yield .7; for (const id of ['C10', 'C11']) { yield* X.dis(id, o); yield .3; } } F.peur.tais(4); F.son('bip_fin', { p, v: .8, portee: 18 }); F.legende('Le répondeur bipe. Plus de message', p, 3.5); yield 3.2; }, { prio: 5, fin: () => { fini = true; T.lecture = null; T.haut = false; } }); yield* this.reste(60, () => { this.regarde(p, .5); return fini; }); f.dernierBip = true; F.note('Il écoute jusqu’au bout.');
      const S = this; fini = false; X.lance('reste', function* () { yield .6; yield* X.dis('G06', { p: S.tp, portee: 26 }); yield 1.7; yield* X.dis('G07', { p: S.tp, portee: 26 }); }, { prio: 5, fin: () => { fini = true; } }); yield* this.reste(20, () => fini);
      if (this.dedans && (F.e.photo === 'cadre')) { const q = F.O.p.photo; yield* this.va(new V(q.x - .75, 0, q.z)); yield this.tourneVers(q); this.c.geste('ramasse', { masque: 'haut' }); yield .6; if (F.e.photo === 'cadre') { F.O.metPhoto('retournee'); this.bruit('photo', q, 'Un cadre est couché, face contre le bois', 1, 14); } yield* this.reste(1.2); } else if (!this.dedans) this.doigts('f-bureau'); H.resolution('vide');
    };
  }
  // il laisse le téléphone, et reste dans la pièce
  gLaisse() { const H = this; return function* () { const F = this.F, f = H.f; if (this.dedans) { yield* this.va(new V(6.7, 0, -3.5)); yield* this.reste(75, () => { this.regarde(F.O.p.tel, .5); return f.F10 || H.fini; }); } else { yield* this.va(devant('f-bureau', 1.4)); yield* this.reste(75, () => { this.regarde(F.O.p.tel, .5); return f.F10; }); } if (!f.F10 && f.promis === 'appel') { f.promis = null; H.gT = F.t + 40; } }; }
  // ── bonus : la bande, réécoutée au combiné après la coupure
  *sousLeDeclic() { const F = this.F, f = this.f; if (!f.panne || !(F.e.message.ecoutes >= 1) || f.coupe) return; f.coupe = true; yield .5; F.peur.tais(3); yield* F.D.dis('Z4', { canal: 'combine', v: .5 }); F.indice('coupe'); F.note('Deux secondes de plus, sur la bande.'); }

  // ── H. DANIEL REVIENT ─────────────────────────────────────
  *retour() { const F = this.F; F.e.daniel = 'approche'; F.peur.sommet(); F.fils.lance((function* (H) { yield 11; if (!H.fini) F.simon.F.histoire.phares(); })(this), 'phares'); yield* F.daniel.arrive(); F.e.daniel = 'devant'; this.sauve(); yield* this.attendDaniel(); }
  phares() { const S = this.F.simon; if (S.actif && S.dedans && !(S.tache?.prio > 4)) S.veut('ombre', 'des phares, sur les murs', function* () { this.bruit(null, this.tp, 'Les pas s’arrêtent', 1, 20); yield* this.reste(3.4, () => { this.regarde(new V(this.c.p.x * .6, 1.6, 9), .5); }); }, 3); else if (S.actif && !S.dedans && !(S.tache?.prio > 4) && S.c.p.z > 5) S.veut('ombre', 'des phares : il sort de la lumière', function* () { yield* this.reste(.8, () => { this.regarde(new V(0, 1, 24), .5); }); yield* this.va(devant('f-hobby', .5), this.F.V.presse); }, 3); }
  *attendDaniel() { const F = this.F, D = F.daniel, X = F.D, f = this.f; F.objectif('signe'); D.reg = new V(D.c.p.x * .9, 2.2, 7); D.c.regard = D.reg; for (let i = 0; !f.signe && !this.fini; i++) { yield () => !this.grave() && !X.occupe || !!f.signe; if (f.signe || this.fini) return; if (!f.Happel && !f.H03 && i < 4) { if ((yield* X.seul('H03', { p: D.tp, portee: 60, prio: 2 })).ouie > .3) f.H03 = true; } else F.son('klaxon_loin', { p: F.O.p.auto, v: .4, portee: 70 }); let t = 0; yield dt => { t += dt; const J = F.joueur.p; if (F.zone === 'dehors' && D.proche(5) && (F.simon.dedans || F.simon.tp.distanceTo(F.cam.position) > 5)) this.signe('dehors'); return !!f.signe || t > (i ? 34 : 26); }; } }
  peutSigner() { const F = this.F; return F.daniel.etat === 'devant' && !this.f.signe && !this.fini && !this.pris; }
  signe(par) {
    const F = this.F, D = F.daniel, S = F.simon, X = F.D, f = this.f, H = this; if (f.signe || this.fini) return; f.signe = par; F.note({ combine: 'Noa prévient Daniel au téléphone.', lampe: 'Deux éclairs de lampe, à une fenêtre.', vitre: 'Deux coups au carreau.', dehors: 'Noa rejoint Daniel.' }[par] || 'Daniel est prévenu.');
    F.fils.lance((function* () { yield () => !F.tel.hautLigne && (!X.occupe || X.conv?.nom === 'F'); if (H.fini) return; D.reg = null; yield .9; F.objectif('vu'); if (X.occupe) yield () => !X.occupe; X.arrete(); yield* X.seul('H05', { p: D.tp, portee: 70, prio: 6, attente: 8 }); F.peur.sommet(); S.libere(8); S.veut('daniel', 'Daniel l’appelle, dehors', S.g_versDaniel, 8, D.c.p.clone()); let t = 0; yield dt => { t += dt; return !!f.faceDaniel || t > 75; }; H.resolution('cote'); })(), 'signe');
  }
  // une lampe allumée et éteinte deux fois devant la maison
  flash(n) { const F = this.F; if (!F.e.courant || F.M.lampes.groupes[n]?.mort || !this.peutSigner() || !['cuisine', 'salon', 'mezzanine', 'hall'].includes(n)) return; this.flashs.push(F.t); this.flashs = this.flashs.filter(t => F.t - t < 20); if (this.flashs.length >= 3) this.signe('lampe'); }
  faitSigne(n) { const F = this.F, H = this, S = F.simon; if (S.actif && S.dedans && S.tp.distanceTo(F.cam.position) < 3.4) { F.annonce('Pas avec lui juste là.', 2.5); return; } const g = OUV[n]?.b === 'dehors' ? OUV[n].a : 'mezzanine', G = F.M.lampes.groupes[g]; if (F.e.courant && G && !G.mort) F.fils.lance((function* () { const a = G.actif; for (let i = 0; i < 4; i++) { F.lampe(g, i % 2 ? a : !a, 'signe'); yield .28; } F.lampe(g, a, 'signe'); H.signe('lampe'); })(), 'eclat'); else { F.son('toc_vitre', { p: face(n, 1.4), v: 1, portee: 60 }); F.bruit(face(n, 1.4), F.V.bruit.vitre, 'deux coups au carreau', 'vitre:' + n); this.signe('vitre'); } }

  // ── accès, coupure de courant ─────────────────────────────
  tentative(n) { const F = this.F, f = this.f, L = f.tentatives ||= []; if (!L.includes(n)) L.push(n); if (F.e.phase === 'visite' && !f.panneArmee) { f.panneArmee = true; this.panneDans = tire(F.V.panne); } F.note('Quelqu’un essaie ' + (NOM_PORTE[n] || 'la ' + this.nomVitre(n).replace(/^(la|une) /, '')) + '.'); }
  avantIntrusion() { const F = this.F; if (F.t - (this.sauveT ?? -99) > 25 && !this.grave() && F.simon.jauge < .3) this.sauve(); }
  panne() {
    const F = this.F, e = F.e, f = this.f; if (f.panne) return; f.panne = true; f.panneT = e.temps; F.note('Coupure de courant.'); F.son('transfo', { p: new V(-6, 5, 30), v: 1, portee: 80 }); if (!e.courant) { F.legende('Un transformateur claque, au loin', new V(-6, 2, 30), 4); return; } F.legende('Un transformateur claque. Tout s’éteint', new V(-6, 2, 30), 4); for (const n in F.M.lampes.groupes) F.M.lampes.groupes[n].scint = .4;
    F.fils.lance((function* () { yield .4; e.courant = false; F.M.courant = false; F.son('courant_coupe', { v: .8 }); for (const n in F.sources) if (F.sources[n].on && F.sources[n].def?.courant) F.source(n, false, 'panne'); F.peur.tais(2.2); F.peur.sommet(); yield 3.2; F.annonce(`Le courant est coupé. Le tableau est dans le cagibi. Le téléphone à fil marche encore.${e.objets.torche === 'joueur' ? ` Lampe : ${nomTouche('lampe')}.` : ''}`, 6); })(), 'coupure');
  }
  courant(oui, qui) {
    const F = this.F, e = F.e, f = this.f, p = new V(...LIEUX.tableau.p); if (oui && f.panne && e.temps - f.panneT < 25) { F.son('disjoncteur_bas', { p, v: .9 }); F.annonce('Il retombe tout de suite. C’est coupé au transformateur, il faut attendre un peu.', 4); F.bruit(p, 9, 'le tableau électrique'); return; } e.courant = oui; F.M.courant = oui; F.son(oui ? 'disjoncteur_haut' : 'disjoncteur_bas', { p, v: 1 }); F.son(oui ? 'courant_revient' : 'courant_coupe', { v: .6 }); F.bruit(p, F.V.bruit.disjoncteur, 'le tableau électrique', 'tableau'); const l = F.M.O['tableau-levier']; if (l) l.rotation.x = oui ? -1.25 : .6; for (const n in F.sources) if (!oui && F.sources[n].on && F.sources[n].def?.courant) F.source(n, false, 'panne'); if (oui) for (const n in F.M.lampes.groupes) F.M.lampes.groupes[n].scint = .3; F.note(oui ? 'Le courant est rétabli.' : 'Le courant est coupé, de l’intérieur.');
    if (!oui && F.daniel.etat === 'maison' && qui === 'joueur') F.fils.lance((function* (H) { yield 3.5; H.courant(true, 'daniel'); })(this), 'daniel_courant');
  }
  attente() { return ['F', 'C'].includes(this.F.tel.ligne) && !this.f.promis; }
  lacheFenetre() { if (!this.force) return; const n = this.force.n; this.force = null; this.F.fenetre(n, 0); }

  // ── vitres ────────────────────────────────────────────────
  nomVitre(n) { return NOM_VITRE[n] || 'une fenêtre'; } nomPorte(n) { return NOM_PORTE[n] || 'une porte'; }
  vitreProche() { const J = this.F.joueur.p; let r = 'f-cuisine', m = 99; for (const n in NOM_VITRE) { const q = face(n), d = Math.hypot(q.x - J.x, q.z - J.z); if (d < m) { m = d; r = n; } } return r; }
  presVitre(n, d = 5) { const F = this.F, q = face(n, 1.4), J = F.joueur.p; if (J.y > 2 || F.joueur.cache) return false; const l = Math.hypot(q.x - J.x, q.z - J.z); return l < d && (l < 2.2 || F.espace.voit(F.cam.position, F.simon.tp)); }
  vitreActive(n) { return this.force?.n === n || this.f.parti && !this.fini && !['D', 'questions'].includes(this.F.D.conv?.nom); }
  surVitre(n) { const F = this.F, L = []; if (this.force?.n === n) return [{ l: 'Retenir la fenêtre', maintien: 40, continu: true, libre: true, pendant: () => { if (this.force) this.force.tenu = .3; }, fait: () => 0 }]; if (this.peutSigner() && FACADE.includes(n) && F.zone !== 'dehors') L.push({ l: 'Faire signe à Daniel', fait: () => this.faitSigne(n) }); else L.push({ l: 'Toquer', fait: () => { const p = face(n, 1.4); F.son('main_vitre', { p, v: .8, portee: 30 }); F.bruit(p, F.V.bruit.vitre, 'des coups au carreau', 'vitre:' + n); F.evt('toque', n); } }); return L; }
  // regarde-t-on vraiment ce point ?
  regarde(q, large = 1.6) { const c = this.F.cam, a = this.v, b = this.w; a.copy(q).sub(c.position); const d = a.length(); a.normalize(); b.set(0, 0, -1).applyQuaternion(c.quaternion); return a.dot(b) > Math.cos(Math.min(.62, .12 + large / d)) && this.F.espace.voit(c.position, q); }
  regardeVers(q, l) { return this.F.zone !== undefined && this.F.cam.position.distanceTo(q) < l * 2 && this.regarde(q, 2.2); }
  // un son continu que Simon peut entendre : il demandera de le couper
  sonAudible() { const F = this.F, S = F.simon; if (F.tel.haut) return true; for (const n in F.sources) { const s = F.sources[n]; if (s.on && F.acou.entendu(s.p, (s.def.r || 8) + 3, S.c.p)) return true; } return false; }

  // ── ce que Simon perçoit, et ce qu'il en fait ─────────────
  peutChasser(cause) { const F = this.F, S = F.simon, f = this.f; if (this.fini || this.pris || this.grave() || !S.dedans || S.tache?.prio >= 5 || F.t < S.calme || F.t - (f.chasseT ?? -999) < (f.contacts === 1 && ['poste', 'pres'].includes(cause) ? F.V.chasseEncore : F.V.chasseRepos) || S.mem.averti < 1 || f.promis === 'reste' || f.promis === 'appel' || F.joueur.cache && !F.joueur.vuEntrer) return false; f.chasseT = F.t; return S.veut('chasse', { poste: 'on touche au téléphone avant lui', pres: 'on lui barre la route', bruit: 'on court devant lui', coupe: 'on a coupé la voix de Daniel', cachette: 'il a trouvé la cachette', fouille: 'il a trouvé la cachette en fouillant' }[cause], S.g_chasse, 5, cause); }
  simonVoit(dt) {
    const F = this.F, S = F.simon, f = this.f, J = F.joueur; if (F.t < this.voitT || this.fini) return; this.voitT = F.t + .4; const but = S.but, prio = S.tache?.prio || 0, d = S.dj; if (this.grave() || prio >= 5) return;
    if (!this.connu && f.parti && !['vitre', 'face', 'seuil'].includes(but) && (f.cle || F.zone === 'dehors' && d < 9 || S.dedans)) { if (S.dedans) { if (this.lanceD('seuil')) S.veut('seuil', 'quelqu’un est là', this.gSeuil(), 5); } else S.veut('face', 'quelqu’un est là, dehors', S.g_face, 4); return; } if (!f.D) return;
    if (!S.dedans) { if (F.zone === 'dehors' && but !== 'face' && F.t - (f.faceT ?? -99) > (!f.cle || this.muetD ? 75 : 24) && d < 13) S.veut('face', 'quelqu’un est dehors', S.g_face, 4); return; }
    if (but === 'passe') return; if (!f.passe) { F.peur.sommet(); S.mem.averti++; this.passeT = F.t; S.veut('passe', 'il vérifie qui est là', S.g_passe, 4); return; } if (this.veutG) { if (but !== 'approche') S.veut('approche', 'il a une question', S.g_approche, 4); return; }
    const pt = F.O.p.tel, dp = Math.hypot(J.p.x - pt.x, J.p.z - pt.z); if (!f.simonAEcoute && dp < 2.4 && J.p.y < 1) { this.tVuPoste += .4; if (!f.avertiPoste) { f.avertiPoste = true; S.mem.averti++; this.recule(); } else if (this.tVuPoste > 5) this.peutChasser('poste'); return; } this.tVuPoste = Math.max(0, this.tVuPoste - .2); if (J.allure === 'course' && J.vit > 2 && d < 8) this.peutChasser('bruit'); else if (f.F_coupe && d < 6) this.peutChasser('coupe'); else if (d < 1.5 && S.mem.averti > 1 && !f.simonAEcoute && F.t - Math.max(this.passeT, this.e06) > 7 && !F.D.occupe) this.peutChasser('pres'); else if (!S.c.regard) S.regarde(F.cam.position, 1.2);
  }
  gSeuil() { const H = this; return function* () { yield dt => { this.c.freine(dt); if (this.voit) this.c.face(this.F.joueur.p, dt, 3); H.posture(dt); return this.F.D.conv?.nom !== 'D'; }; }; }
  simonEntend(p, r, quoi, src) {
    const F = this.F, S = F.simon, f = this.f, prio = S.tache?.prio || 0; if (this.fini || !f.parti || this.grave() || prio >= 4) return; const q = p.clone();
    if (!S.dedans) { if (src?.startsWith?.('vitre:') && f.D && S.but !== 'longe') { const n = src.slice(6); if (OUV[n]) S.veut('longe', 'on a toqué au carreau', S.g_longe, 2, n); } return; } if (F.t - this.bruitT < 7) return; if (src && F.sources[src]) { const k = S.mem.sources[src] || 0; if (k < 1 && prio <= 2) { this.bruitT = F.t; S.mem.sources[src] = k + 1; S.veut('leurre', 'un bruit : ' + quoi, S.g_vaVoir, 3, q, src); } return; }
    if (src === 'rep' || src === 'tel') { this.bruitT = F.t; if (S.but !== 'poste' && prio <= 3) S.veut('poste', 'on touche au téléphone', S.g_poste, 3); return; } if (src === 'tableau') { this.bruitT = F.t; S.veut('leurre', 'le tableau électrique claque', S.g_vaVoir, 3, q); return; } if (r >= 7 && prio <= 2) { this.bruitT = F.t; S.veut('leurre', 'un bruit : ' + quoi, S.g_vaVoir, 3, q); }
  }
  trouve(k, vu) { const F = this.F, f = this.f, S = F.simon; F.peur.pique(.9, 6); F.peur.sommet(); S.libere(5); if (this.veutG) { S.veut('approche', 'il a une question', S.g_approche, 4); return; } S.mem.averti++; f.chasseT = -999; S.calme = -99; if (!this.peutChasser(vu ? 'cachette' : 'fouille')) S.veut('approche', 'il a trouvé quelqu’un', S.g_approche, 4); }

  // ── I. LA MAIN ────────────────────────────────────────────
  contact(cause) { const F = this.F, f = this.f, S = F.simon; if (this.fini || this.pris) return; f.contacts = (f.contacts || 0) + 1; f.saisies = (f.saisies || 0) + 1; this.pris = true; if (f.contacts > 1) { F.fils.lance(this.capture(cause), 'saisie'); return; } S.veut('saisit', 'il attrape la manche', this.gSaisit(), 9); F.fils.lance(this.saisie(cause), 'saisie'); }
  gSaisit() { const H = this; return function* () { const c = this.c, F = this.F; c.geste('attrape', { masque: 'gauche', tenir: true, fondu: .12 }); const bras = (H.f.saisies || 0) <= 1 && F.V.mode !== 'histoire' ? this.arme(1) : null; this.visage('fixe'); yield* this.reste(60, dt => { c.face(F.joueur.p, dt, 6); bras?.(dt); this.regarde(F.cam.position, .5); return !H.pris; }); c.stop('attrape', .4); c.leve = 0; c.course = 0; this.visage(null); this.bruit('metal_lache', this.tp, 'Le métal lâche', 1.2, 14); this.mem.vu = this.mem.ouie = null; this.jauge = 0; this.calme = F.t + F.V.sauf + 12; const m = new V(); yield* this.reste(F.V.sauf, () => { c.main('D', m); this.regarde(m, .5); }); }; }
  *saisie(cause) {
    const F = this.F, J = F.joueur, S = F.simon, X = F.D, e = F.e, H = this; if (J.cache) F.sortCache(); X.arrete(); if (F.tel.combine) F.tel.raccroche(); F.inter.lache(); J.fige = true; J.yeux = true; F.peur.pique(1, 0); F.peur.sommet(); F.son('tissu_frotte', { v: 1 }); let t = 0; yield dt => { t += dt; J.regarde(S.tp, dt, 7); return t > .8; }; const tenu = e.photoHaute || e.photo === 'joueur' ? 'photo' : e.objets.torche === 'joueur' ? 'torche' : null; let r = -9; const L = [tenu && { l: tenu === 'photo' ? 'Lâcher la photo' : 'Lâcher la lampe', k: 'lache' }, { l: 'Se dégager', k: 'degage' }].filter(Boolean); X.lance('saisie', function* () { r = yield* X.choix(L, { duree: Math.max(3.5, F.V.choixCapture * 2) }); }, { prio: 9 }); yield () => r > -9; if (L[r]?.k === 'lache') { if (tenu === 'photo') { F.O.metPhoto('sol', J.p); } else F.O.poseTorche(J.p); F.son('chute_objet', { v: .5, r: 1.4 }); }
    const a = S.c.p, l = Math.hypot(J.p.x - a.x, J.p.z - a.z) || 1; J.fige = false; J.yeux = false; this.pris = false; t = 0; F.son('tissu_frotte', { v: .8 }); yield dt => { t += dt; J.v.x += (J.p.x - a.x) / l * 14 * dt; J.v.z += (J.p.z - a.z) / l * 14 * dt; return t > .3; }; F.annonce('Il a lâché. Il regarde son propre bras.', 3.5); F.note('Une main se ferme sur une manche, puis s’ouvre.'); F.fils.lance((function* () { yield F.V.oubliMain; H.f.contacts = 0; })(), 'oubli');
  }
  *capture(cause) { const F = this.F, J = F.joueur, S = F.simon; J.fige = true; F.D.arrete(); F.peur.pique(1, 0); let t = 0; yield dt => { t += dt; J.regarde(S.tp, dt, 8); F.i.accroc = Math.min(1, t * 1.4); return t > .75; }; F.son('bande_saute', { v: 1 }); F.noir = 1; F.i.noir = 1; yield .9; F.i.accroc = 0; F.conseil = CONSEILS[cause] || CONSEILS.pres; F.surCapture?.(); }

  // ── LES FINS ──────────────────────────────────────────────
  resolution(id) { const F = this.F, S = F.simon; if (this.fini) return; this.fini = id; F.note({ assiette: 'Il pose sa vieille clé.', vide: 'Il s’en va, sa clé dans la main.', cote: 'Simon et Daniel, face à face.' }[id]); F.D.arrete(); for (const n of ['C', 'appel', 'signe', 'coupure', 'trois', 'phares', 'saisie', 'HP', 'F', 'rencontre', 'invite']) F.fils.stop(n); if (F.joueur.fige) F.joueur.fige = false; F.tel.sonne = F.tel.annonce = F.tel.vibre = false; if (F.tel.combine) F.tel.raccroche(); F.tel.ligne = null; F.peur.sommet(); this.f.finT = F.e.temps; F.fils.lance(fins[id](F), 'fin'); }

  // ── événements ────────────────────────────────────────────
  evt(n, d) {
    const F = this.F, e = F.e, f = this.f, S = F.simon, H = this; switch (n) {
      case 'assiette': if (!f.A09 && F.daniel.etat === 'maison' && F.daniel.proche(14) && !F.D.occupe) { f.A09 = true; F.D.lance('A', function* () { yield* F.D.dis('A09', { p: F.daniel.tp, portee: 24 }); }, { prio: 1 }); } break;
      case 'repas': f.repas = true; F.note('Noa mange sa part.'); break; case 'photo_vue': F.indice('photo'); break; case 'dos': F.indice('dos'); f.dosVu = true; break;
      case 'photo_prise': F.indice('photo'); f.vuPrendre = S.voit && S.jauge > .3; F.note('La photo de l’entrée change de main.'); break;
      case 'ligne': if (d.id === 'B01') f.ouiB01 = true; if (d.id === 'B02') f.B02 = true; if (d.id === 'B03') { F.indice('message'); } if (d.id === 'C11') e.tel.lu = true; break;
      case 'bande_fin': f.bandeFinie ||= d.entendues.includes('B02'); if (d.entendues.includes('B02')) { e.tel.lu = e.tel.C ? d.entendues.includes('C10') || e.tel.lu : true; if (d.entendues.includes('B01')) { e.message.entendu = true; if (d.fini) e.message.ecoutes++; } if (d.fini) e.tel.neuf = false; if (!f.dateVue && F.zone === 'hobby') { f.dateVue = true; F.indice('date'); } } if (d.simon.length && f.simonAEcoute && !f.G) F.fils.lance((function* () { yield 1.4; if (!F.D.occupe && S.tp.distanceTo(F.cam.position) < 7 && F.espace.voit(F.cam.position, S.tp)) H.rencontre(); })(), 'rencontre'); if (e.objectif === 'message' && e.tel.lu) F.objectif('verifie'); break;
      case 'cle': F.note('Quelqu’un essaie une clé, porte de derrière.'); if (!f.C && !F.fils.actif('C')) F.fils.lance(this.appelC(f.gesteEntendu ? d === 'ferme' ? 6 : 3 : d === 'ferme' ? 11 : F.V.apresCle), 'C'); this.sauve(); break;
      case 'porte_ouverte': if (['entree', 'derriere', 'rouge'].includes(d) && f.D && !this.fini && S.actif && !S.dedans && !this.grave() && !(S.tache?.prio > 4)) { const m = F.M.portes[d].milieu(); if (Math.hypot(S.c.p.x - m.x, S.c.p.z - m.z) < 5) { f.invite = d; S.mem.essais[d] = 'ouvert'; F.note('La porte est ouverte de l’intérieur.'); this.e06 = -99; F.fils.lance((function* () { yield 1; H.recule(); })(), 'invite'); S.veut('entre', 'on lui a ouvert', S.g_entre, 4, d); } } break;
      case 'verrou': if (d.qui === 'joueur') { if (d.etat === 'mis') { S.mem.essais[d.n] = S.dedans ? S.mem.essais[d.n] : undefined; F.indice('verrou'); } else if (S.mem.essais[d.n] === 'ferme' && Math.random() < .5) S.mem.essais[d.n] = undefined; } break;
      case 'lampe_mur': if (d.oui && S.mem.eteintes.has(d.n)) { S.mem.eteintes.delete(d.n); e.rallume[d.n] = (e.rallume[d.n] || 0) + 1; } this.flash(d.n); break; case 'lampe': if (!e.torcheDite) { e.torcheDite = true; F.annonce(`Lampe de poche : ${nomTouche('lampe')}.`, 3.5); } break;
      case 'eteint': if (F.zone === d || this.percu(8)) F.indice('lampes'); if ((e.rallume[d] || 0) >= 2) { const G = F.M.lampes.groupes[d]; G.mort = true; e.mortes.push(d); F.son('ampoule_claque', { p: S.tp, v: .9, portee: 20 }); F.legende('Une ampoule claque, ' + (F.zone === d ? 'juste au-dessus' : 'là-bas'), S.tp, 3); if (F.zone === d) F.peur.pique(.6, 10); } break;
      case 'intrusion': F.note('Il est dans la maison.'); F.peur.sommet(); if (e.phase !== 'visite') this.apresD(); break; case 'chasse': F.sons.joue('tension', { v: .55, bus: 'musique' }); F.peur.sommet(); F.note('Il a vu Noa.'); break; case 'perdu': f.contacts = 0; break;
      case 'coups': F.peur.sommet(); break; case 'force': F.note('La fenêtre du bureau se soulève.'); if (F.sons.trajet(face('f-bureau', 1.2)).d < 12) F.annonce(this.connu ? 'Il force la fenêtre du bureau. On peut la retenir.' : 'On force la fenêtre du bureau. On peut la retenir.', 4.5); break; case 'fenetre_tenue': F.annonce('Il lâche. La fenêtre est fermée pour de bon.', 3.5); f.loquet = true; F.peur.sommet(); break;
    }
  }

  // ── la photo, montrée pour de vrai : devant lui, assez longtemps, sans mur entre les deux ──
  photo(dt) {
    const F = this.F, S = F.simon, f = this.f, X = F.D, e = F.e; if (!e.photoHaute) this.photoBas = true; const ok = e.photo === 'joueur' && e.photoHaute && this.photoBas && this.photoN < 4 && !f.photoMontree && f.D && S.actif && !X.occupe && !this.fini && !['chasse', 'saisit', 'voix'].includes(S.but) && S.tp.distanceTo(F.cam.position) < (S.dedans !== (F.zone !== 'dehors') ? 3.6 : 5) && this.regarde(S.tp, 1) && Math.abs(((Math.atan2(F.cam.position.x - S.c.p.x, F.cam.position.z - S.c.p.z) - S.c.ry + 9.4248) % 6.2832) - 3.1416) < 1.5; this.tPhoto = ok ? this.tPhoto + dt : 0; if (this.tPhoto < 1.1) return; this.tPhoto = 0; this.photoBas = false; this.photoN++; const deja = !!f.photoDite; // elle ne l'arrête qu'une fois ; ensuite on peut seulement la retourner devant lui
    const haute = () => e.photoHaute && e.photo === 'joueur' && S.tp.distanceTo(F.cam.position) < 6, o = { p: S.tp, portee: 22, tant: haute }; const arret = () => S.veut('photo', 'on lui montre la photo', function* () { let t = 0; this.visage('perdu'); yield* this.reste(60, dt => { t += dt; if (t > 9 && !f.photoMontree) return true; this.c.face(F.joueur.p, dt, 3); this.regarde(F.cam.position, .5); return X.conv?.nom !== 'photo'; }); this.visage(null); yield* this.reste(1.5); }, 5); if (!deja) arret();
    X.lance('photo', function* () { yield .6; if (!deja) { if (!(yield* X.dis('E02a', o)).fini) return; f.photoDite = true; } const r = yield* X.choix([{ l: 'Retourner la photo' }], { duree: 6, tant: haute }); if (r) return; if (S.but !== 'photo') arret(); F.O.tournePhoto(1); F.son('papier', { v: .6 }); F.indice('dos'); yield 1.6; f.photoMontree = true; F.note('Il lit le dos de la photo.'); if (!(yield* X.dis('E02b', o)).fini) return; if (!(yield* X.choix([{ l: 'Tu t’en souviens ?' }], { duree: 7, tant: haute }))) { yield* X.dis('E03'); yield .9; yield* X.dis('E04', { p: S.tp, portee: 22 }); } yield .6; }, { prio: 3, fin: () => { F.O.tournePhoto(0); } });
  }

  // ── une image ─────────────────────────────────────────────
  maj(dt) {
    const F = this.F, e = F.e, f = this.f, S = F.simon, T = F.tel; if (this.fini) return; if (S.actif && (F.peur.vu || F.peur.dernier === F.t)) S.souvenirJ = { t: F.t, dedans: S.dedans }; // ce que Noa a vraiment vu ou entendu de lui
    if (f.cleT && f.cle === undefined && !this.vuCle) { this.vuCle = true; F.objectif('ecoute'); } this.photo(dt); if (!f.parti) return;
    // le temps ne fait pas gagner : il ouvre seulement une sortie de plus
    if (e.phase === 'visite' && !e.daniel) { if (S.actif) e.presence += dt; if (f.moteurDans === undefined && (f.Happel || (f.tentatives || []).length >= 2 || e.presence > F.V.presence)) f.moteurDans = f.Happel ? F.V.moteurAppel : tire(F.V.moteur); if (f.Happel && f.moteurDans > F.V.moteurAppel) f.moteurDans = F.V.moteurAppel; if (f.moteurDans !== undefined && (!this.grave() || f.Happel && T.ligne === 'F') && !this.pris && !['chasse', 'reste', 'laisse'].includes(S.but)) { f.moteurDans -= dt; if (f.moteurDans <= 0 && !F.fils.actif('daniel')) F.fils.lance(this.retour(), 'daniel'); } }
    if (this.panneDans !== null && this.panneDans !== undefined && !f.panne) { this.panneDans -= dt; if (this.panneDans < 0 && !this.grave() && !F.D.occupe && !this.force && !['chasse', 'saisit', 'reste', 'voix', 'daniel', 'photo'].includes(S.but)) this.panne(); }
    if (f.F10 && S.but === 'voix' && F.peur.vu) F.indice('main'); if (!f.T01 && F.sources.tele?.on && !f.panne && !F.D.occupe && !this.grave() && F.t - F.sources.tele.depuis > 3 && F.cam.position.distanceTo(F.sources.tele.p) < 8) { f.T01 = true; F.D.lance('tele', function* () { yield* F.D.dis('T01', { p: F.sources.tele.p, portee: 15, canal: 'hp', tant: () => F.sources.tele.on }); }, { prio: 1 }); }
    // une source qui dure finit toujours par être entendue : s'il était occupé, il ira vérifier après
    if (S.actif && S.dedans && !this.grave() && F.t > (this.srcT || 0)) { this.srcT = F.t + 1; for (const n in F.sources) { const s = F.sources[n]; if (s.on && !S.mem.sources[n] && F.t - s.depuis > 1.5 && F.acou.entendu(s.p, s.def.r || 8, S.c.p)) { this.simonEntend(s.p, s.def.r || 8, n, n); break; } } }
    if (!f.C && !T.ligne && !T.combine && !T.sonne && !T.annonce && !F.fils.actif('C') && e.temps > Math.max(f.partiT + 170, (f.cleT || 0) + 40)) F.fils.lance(this.appelC(0), 'C'); // quoi qu'il arrive, le téléphone sonne
    // jamais trente secondes sans un signe réel : il fait un bruit, là où il est vraiment
    if (S.actif && (f.cle || f.parti && F.zone === 'dehors') && !this.grave() && !F.D.occupe && F.t - F.peur.dernier > (F.peur.relache() ? 42 : f.cle ? 27 : 20)) { F.peur.dernier = F.t - 6; S.faitSigne(); } if (S.actif && F.peur.relache() === false && F.t > this.relT) this.relT = F.t + 5; this.tObj -= dt; if (this.tObj < 0) { this.tObj = 1; this.majObjectif(); } this.aides(dt);
  }
  // d'après ce que Noa a vu ou entendu, pas d'après ce que le jeu sait
  objectifVisite() {
    const F = this.F, f = this.f, S = F.simon, T = F.tel; if (f.simonAEcoute && !f.G && (f.G01oui || this.percu(25))) return 'cherche'; if (f.promis === 'reste') return S.dedans ? 'reste' : 'attendFenetre'; if (F.zone === 'dehors' && S.souvenirJ) { if (this.croitDedans) return 'entre'; if (this.percu(30)) return 'dehors'; }
    if (S.dedans && !f.simonAEcoute && !S.etage && this.percu(20) && Math.hypot(S.c.p.x - BUREAU[0], S.c.p.z - BUREAU[1]) < 3) return 'detourner'; if (!this.connu && !S.souvenirJ && !F.e.tel.lu) return 'verifie'; return T.pres ? 'choisir' : 'bureau';
  }
  majObjectif() {
    const F = this.F, e = F.e, f = this.f, S = F.simon, T = F.tel; if (e.phase !== 'visite' || this.pris || f.signe || ['G', 'photo', 'reste', 'saisie'].includes(F.D.conv?.nom)) return; let k; if (T.hautLigne) k = 'hp'; else if (T.ligne) k = 'ligne'; else if (F.daniel.etat === 'devant') k = 'signe'; else if (F.D.conv?.nom === 'D') k = this.ouD?.mode === 'vitre' ? 'parler' : 'face'; else k = this.objectifVisite();
    if (k === e.objectif) { this.candidat = null; return; } if (this.candidat !== k) { this.candidat = k; this.candT = F.t; return; } if (F.t - this.candT < (['hp', 'ligne', 'signe', 'cherche'].includes(k) ? 0 : 4)) return; this.candidat = null; F.objectif(k);
  }
  // aides : un signe du monde, puis le rappel, puis une phrase claire dans le carnet. On n'est pas obligé de la lire.
  aides(dt) { const F = this.F, k = F.e.objectif, A = AIDES[k]; if (this.aideK !== k) { this.aideK = k; this.aide = 0; this.aideN = 0; } if (!A || this.grave()) return; this.aide += dt; if (this.aideN < 1 && this.aide > 25) { this.aideN = 1; if (k === 'message') { F.son('rep_bip', { p: F.O.p.rep, v: .8, portee: 30 }); F.legende('Un bip, du côté du bureau', F.O.p.rep, 3.5); } } if (this.aideN < 2 && this.aide > 50) { this.aideN = 2; if (R.indications) F.annonce(OBJECTIFS[k], 5); } if (this.aideN < 3 && this.aide > 80) { this.aideN = 3; if (R.indications) F.annonce(`Un coup de pouce est écrit dans le carnet (${nomTouche('carnet')}).`, 4); } }
  coupDePouce() { const k = this.F.e.objectif, A = AIDES[k === 'detourner' && !this.F.e.courant ? 'detournerNoir' : k]; return A && this.aideN >= 2 ? [A[Math.min(2, this.aideN - 1)]] : []; }
}
