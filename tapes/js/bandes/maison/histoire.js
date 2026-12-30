// CASSETTE 01, « Daniel n'est pas là » : le déroulé. Une suite d'étapes, un objectif à la fois.
// Affichage linéaire, code tolérant : chaque étape attend un état du monde, jamais un ordre. Ce qui est déjà fait se valide tout seul.
import * as THREE from 'three';
import { reglages as R, nomTouche } from '../../noyau/reglages.js';
import { OUV, CACHETTES, LIEUX, TERRAIN, E1, E2 } from './plan.js';
import { devant, face } from './simon.js';
import { etageDe } from './directeur.js';
import { fins } from './fins.js';
import { OBJECTIFS, AIDES, CARTONS, CONSEILS } from './textes.js';
const V = THREE.Vector3, tire = ([a, b]) => a + Math.random() * (b - a);
export const ETAPES = ['depart', 'porte', 'manger', 'rideaux', 'tele', 'appel', 'retour', 'bruit', 'monter', 'appel2', 'face', 'cles', 'pince', 'chaine', 'auto', 'demarre'];
export const RIDEAUX = ['f-salon', 'f-salon2', 'f-salon3'], CHAINEES = ['entree', 'rouge', 'derriere', 'balcon'];
const rang = k => ETAPES.indexOf(k);
// où il peut attendre quand la bande reprend : loin, jamais en vue
const LOIN = [[-6.2, 0, 1.2], [-6, 0, -5], [6.4, 0, 1.0], [6.2, 0, -5.2], [-4, E1, -7], [4, E1, -7], [7, E1, 4.2], [-7, E1, 4.2], [-7, E1, -1], [1.5, E2, -2]];

export class Histoire {
  constructor(F) { this.F = F; this.v = new V(); this.w = new V(); }
  get f() { return this.F.e.faits; } get etape() { return this.F.e.etape; } apres(k) { return rang(this.etape) >= rang(k); }
  // la nuit du tueur : plus de courant, plus de couleurs
  get noir() { return this.apres('face') && this.etape !== 'depart'; } get soir() { return !this.noir; } get chasseOuverte() { return this.ouverte && !this.fini && !this.pris; }
  debut() {
    const F = this.F, e = F.e; Object.assign(this, { fini: null, pris: false, ouverte: false, obj: null, objV: undefined, force: null, dehors: null, blesse: 0, coups: 0, saufT: -99, air: 1, ecoute: null, retient: false, apnee: 0, aide: 0, aideN: 0, lumiere: 1, aube: false, etrange: rang(e.etape) > 4 ? .6 : rang(e.etape) > 2 ? .25 : 0, sauveT: -99, kT: {}, fin: null });
    F.rec = '▶'; F.fils.lance(this.recit(), 'recit'); if (e.etape !== 'depart') { F.noir = 1; F.fils.lance((function* () { yield .3; F.noir = 0; })(), 'ouvre'); }
  }
  sauve() { const F = this.F; if (F.raz || this.fini || this.pris) return; F.surSauve?.(F.prend()); this.sauveT = F.t; }
  *recit() { for (let i = Math.max(0, rang(this.etape)); i < ETAPES.length; i++) { const k = this.F.e.etape = ETAPES[i]; if (i) this.sauve(); this.aide = this.aideN = 0; this.F.note('— ' + k); yield* this[k](); } }
  // une conversation, et l'on attend qu'elle soit finie
  *parle(nom, g, prio = 3) { let fini = false; if (!this.F.D.lance(nom, g, { prio, fin: () => { fini = true; } })) return false; yield () => fini; return true; }
  // une pensée de Claire, dite tout bas ; une seule fois
  dit(id, o = {}) { const F = this.F; if (!o.encore && !F.uni.fois('dit:' + id)) return; F.fils.lance(F.D.seul(id, { v: .45, ...o }), 'dit' + id); }
  montre(k) { this.obj = k; this.aide = 0; this.aideN = 0; } fait() { this.obj = null; this.F.hud.objectifFait?.(); }
  *carton(L) { const F = this.F; for (const l of L) { F.hud.carton(l); let t = 0; const T = 1.5 + l.join(' ').length / 13; yield dt => (t += dt) > T || t > .5 && F.ent.presse('agir'); F.hud.carton(null); yield .55; } }

  // ── ACTE 1. LE SOIR ───────────────────────────────────────
  *depart() {
    const F = this.F, H = this, D = F.daniel, X = F.D, J = F.joueur; F.noir = 1; F.i.noir = 1; D.remet('maison'); D.place(.30, 5.15, Math.PI, 0); D.reg = F.cam.position; D.c.regard = D.reg; J.fige = true; if (F.uni.fois('cartons')) yield* this.carton(CARTONS.debut); F.noir = 0; yield .7; J.fige = false; J.yeux = false; F.son('clefs', { p: D.tp, v: .5 }); yield .5;
    const pres = function* () { let t = 0; yield dt => D.proche(6.5) || (t += dt) > 9; };
    yield* this.parle('A', function* () {
      for (const id of ['A01', 'A02', 'A03', 'A04', 'A05', 'A06', 'A07', 'A08', 'A09', 'A10', 'A11', 'A12', 'A13', 'A14', 'A15', 'A17']) { yield* pres(); if (id === 'A09') D.c.geste('tient', { masque: 'haut', fondu: .3 }); if (id === 'A10') D.c.stop('tient', .4);
        if (id === 'A17') { D.c.geste('main_tendue', { masque: 'haut', fondu: .25 }); } yield* X.dis(id, { p: D.tp, portee: 26 }); if (id === 'A17') { F.e.objets.torche = 'joueur'; F.son('ramasse', { v: .8 }); D.c.stop('main_tendue', .4); F.annonce(`Lampe de poche : ${nomTouche('lampe')}.`, 5); } }
      yield* X.dis('A18', { p: D.tp, portee: 26 }); });
    D.reg = null; D.c.regard = null; F.fils.lance(D.monte(), 'daniel'); yield () => D.c.p.z > 8.3 || !D.c.visible; }
  *porte() { const F = this.F, d = F.M.portes.entree; this.montre('porte'); yield () => d.fermee && d.verrou === 'mis' && F.zone !== 'dehors'; this.fait(); F.indice('soir'); yield 1.0; this.dit('P01'); yield 1.8; }
  *manger() { const F = this.F, p = F.O.p.assiettes; this.montre('manger'); F.fils.lance(this.apparition(), 'apparition'); yield () => this.f.mange; this.fait(); yield 1.1; this.dit('R02'); yield 2.6; if (F.uni.fois('grille')) { const g = F.M.prises['grille-pain'].p; F.peur.tais(1.4); yield 1.5; F.son('grille_pain_saute', { p: g, v: 2, portee: 30, clef: true }); F.legende('Le grille-pain saute', g); F.joueur.secoue = R.secousses ? .7 : 0; F.peur.coup = .5; F.peur.choc = .25 * R.sursauts; yield 1.6; } }
  // première apparition : loin, sous une lanterne. Il ne fait rien, et rien ne le signale. On peut ne pas le voir.
  *apparition() { const F = this.F, S = F.simon; if (F.uni.a('vu1')) return; yield () => F.zone === 'cuisine'; S.place(-6.0, 15.4, Math.PI, TERRAIN); S.scene = S.muet = true; S.c.regard = F.cam.position; let vu = 0, t = 0; yield dt => { t += dt; const r = F.noir < .5 && this.regarde(S.tp, 1.2); if (r) vu += dt; return vu > 1.8 && !r || t > 90 || F.zone === 'dehors' || rang(this.etape) > 3; }; S.cache(); S.scene = false; F.uni.fois('vu1'); if (vu > .5) { this.f.vu1 = true; F.note('Quelqu’un se tenait sous la lanterne de l’allée.'); } }
  *rideaux() {
    const F = this.F, A = F.A.rideaux, n = () => RIDEAUX.filter(k => A[k].but > .5).length; this.montre('rideaux'); yield () => n() >= 2; const r = RIDEAUX.find(k => A[k].but < .5); if (r && F.uni.fois('lanterne')) { const l = r === 'f-salon' ? 'portail' : 'est', L = F.M.lampes.lanternes[l], q = face(r, 1.4); let t = 0; yield dt => (t += dt) > 14 || n() === 3 || F.cam.position.distanceTo(q) < 2.6 && this.regarde(q, 1.4); if (n() < 3) { yield .35; L.actif = false; F.peur.tais(1.3); yield 1.25; L.actif = true; this.etrange = .25; F.note('La lanterne s’est éteinte une seconde, comme si quelqu’un passait devant.'); } }
    yield () => n() === 3 && RIDEAUX.every(k => A[k].k > .85); this.fait(); yield .9; }
  *tele() {
    const F = this.F, H = this, A = F.A, S = F.simon, X = F.D, s = F.sources.tele; this.montre('tele'); yield () => this.f.assis || s.on && F.zone === 'salon'; if (!s.on) { yield .5; F.source('tele', true, 'histoire'); } this.fait(); let L = F.son('tele_dessin', { p: s.p, v: .8, boucle: true, portee: 14 }); A.tele('dessin'); yield 5; L.stop(.05); A.tele('saute'); F.son('tele_clic', { p: s.p, v: .7 }); yield .35; A.tele('infos'); F.son('tele_infos', { p: s.p, v: .9, portee: 16 }); yield 2.6;
    const dis = id => X.dis(id, { p: s.p, portee: 20, canal: 'hp', tant: () => s.on }); let ombre = false; yield* this.parle('tele', function* () { A.tele('photo'); yield* dis('T01'); F.indice('infos'); yield .4; F.fils.lance(H.ombre(), 'ombre'); ombre = true; yield* dis('T02'); yield 1.2; A.tele('numero'); yield* dis('T03'); }, 2); if (!ombre) F.fils.lance(H.ombre(), 'ombre'); let t = 0; yield dt => (t += dt) > 12 || !F.fils.actif('ombre'); if (s.on) A.tele('neige'); yield .8; }
  // deuxième apparition : son ombre passe derrière un rideau, puis derrière l'autre
  *ombre() { const F = this.F, S = F.simon, A = F.A; if (F.uni.a('vu2')) return; F.uni.fois('vu2'); S.place(11.0, 7.4, Math.PI, TERRAIN); S.scene = S.muet = true; S.veut('ombre', 'il longe la maison', function* () { yield* this.va(new V(11.0, TERRAIN, -2.6), .95, .3); }, 6); let sa = 0, vu = false; yield dt => { const z = S.c.p.z; for (const n of ['f-salon2', 'f-salon3']) { const t = OUV[n], d = Math.abs(z - t.c), k = Math.max(0, 1 - Math.max(0, d - .5) / .9); A.silhouette(n, k); if (k > .5 && F.zone === 'salon' && this.regarde(face(n, 1.4), 1.6)) vu = true; } if (Math.abs(z - 2.35) < .35 && !sa && F.sources.tele.on) { sa = 1; A.tele('saute'); F.son('tele_clic', { p: F.sources.tele.p, v: .8 }); } if (sa === 1 && z < 1.9) { sa = 2; if (F.sources.tele.on) A.tele('numero'); } return z < -2.2 || !S.actif || S.but !== 'ombre'; }; A.silhouette('f-salon2', 0); A.silhouette('f-salon3', 0); S.cache(); S.scene = false; this.etrange = .45; if (vu) F.note('Une ombre est passée derrière les rideaux.'); }
  *appel() {
    const F = this.F, T = F.tel; this.montre('appel'); T.appelle(); yield () => T.repondu; this.fait(); T.repondu = false; const o = { tant: () => T.combine, canal: 'moi' }; let a, b; yield .5; yield* this.parle('appel', function* () { yield* F.D.dis('U01', o); a = F.son('souffle_combine', { v: .9, boucle: true }); yield 2.4; yield* F.D.dis('U02', o); if (!T.combine) return; b = F.son('horloge_combine', { v: .8, boucle: true }); yield 3.6; if (!T.combine) return; a.stop(.02); b.stop(.02); F.son('ligne_coupee', { v: .4 }); yield .9; yield* F.D.dis('U03', o); }); a?.stop(.05); b?.stop(.05); T.raccroche(); F.note('Dans le combiné, il y avait l’horloge du hall.');
    const f = F.A.rideaux['f-salon2']; F.source('tele', false, 'simon'); F.A.tele(null); F.lampe('salon', false, 'simon'); yield () => !this.regarde(face('f-salon2', 1.4), 2.5); F.A.rideau('f-salon2', false, 20); this.etrange = .6; yield .6; }
  *retour() {
    const F = this.F, A = F.A, S = F.simon, q = face('f-salon2', 1.4), r = A.rideaux['f-salon2']; if (r.but < .5) { this.montre('retour'); yield () => F.zone === 'salon' && F.joueur.p.y < 1; let t = 0; yield dt => (t += dt) > 3 || this.regarde(q, 1.4); this.dit('V01'); yield .8; this.montre('rideau1'); F.fils.lance(this.reflet(), 'reflet'); yield () => r.but > .5 && r.k > .85; this.fait(); } F.indice('rideau'); yield () => !F.fils.actif('reflet') || F.zone !== 'salon'; yield 1.2; }
  // troisième apparition : la vitre noire renvoie la pièce, et quelqu'un dans l'arche, derrière. On se retourne : personne.
  *reflet() {
    const F = this.F, S = F.simon, r = F.A.rideaux['f-salon2'], q = face('f-salon2', 1.4); if (F.uni.a('vu3')) return; yield () => F.cam.position.distanceTo(q) < 3.1 && this.regarde(q, 1.2) || r.but > .5; if (r.but > .5 && r.k > .5) return; const C = F.cam.position, xr = Math.max(3.4, C.x - 2.4), x = 2 * 9.35 - xr, z = Math.max(-.6, Math.min(6.3, C.z + (q.z - C.z) * (x - C.x) / Math.max(.3, 9.35 - C.x))); S.place(x, z, Math.atan2(C.x - x, C.z - z), 0); S.c.p.y = 0; S.scene = S.muet = true; S.lueurV = 1; S.c.lueur = 1; S.c.regard = F.cam.position; S.veut('reflet', 'dans la vitre', function* () { yield () => false; }, 9); let t = 0, vu = 0; F.peur.tais(2.2); yield dt => { t += dt; S.c.p.y = 0; const v = this.regarde(S.tp, 1.3); if (v) vu += dt; return t > 9 || r.k > .55 || vu > .35 && !v || vu > 3.2; }; S.lueurV = 0; S.cache(); S.scene = false; if (vu > .2) { F.uni.fois('vu3'); F.note('Dans la vitre, quelqu’un se tenait dans l’arche.'); } yield .45; const p = new V(3.0, .1, 2.25); F.son('bois_craque', { p, v: 1.6, portee: 20, clef: true }); F.legende('Une lame de parquet, derrière', p); this.etrange = .7; }
  *bruit() {
    const F = this.F, O = F.O, S = F.simon, p = O.p.assiettes; yield () => F.zone !== 'cuisine'; O.placeAssiette('haut', 'vide'); F.traces(); F.son('fourchette', { p, v: 2.2, portee: 40, clef: true }); F.legende('Une fourchette, dans la cuisine', p, 4); yield 1.0; this.montre('bruit'); yield () => F.zone === 'cuisine' && F.cam.position.distanceTo(p) < 3 && this.regarde(p, .8); this.fait(); F.indice('assiette'); yield .5; yield* F.D.seul('M01', { v: .7 }); yield 1.1; yield* F.D.seul('M02', { v: 1 }); F.peur.tais(1.2); yield 1.3; F.fils.lance(this.monteSeul(), 'monteSeul'); yield 2.6; this.dit('M03'); yield 1.4; }
  // des pas lourds au plafond, qui vont vers l'échelle du grenier
  *monteSeul() { const F = this.F; for (let i = 0; i < 11; i++) { const k = i / 10, p = new V(-4, E1, -1 + 6.6 * k); F.son('plafond_pas', { p, v: 1.5 * (i % 2 ? .75 : 1), portee: 26, clef: true }); if (!i) F.legende('Des pas, à l’étage', p, 4); yield .72; } for (let i = 0; i < 5; i++) { F.son('marche_grince', { p: new V(-2.44, E1 + i * .5, 3.6), v: .9, portee: 26 }); yield .7; } }
  *monter() {
    const F = this.F, A = F.A, S = F.simon; A.lit(true); A.mur(true); F.e.A.lit = F.e.A.mur = true; if (!this.f.pince) { A.pince('sol'); F.e.A.pince = 'sol'; } F.M.lampes.groupes.grenier.mort = true; if (!F.e.mortes.includes('grenier')) F.e.mortes.push('grenier'); this.montre('monter'); yield () => F.zone === 'grenier'; this.fait(); this.etrange = .9; F.son('tension_monte', { v: .5, bus: 'musique' }); let t = 0; yield dt => { t += dt; return t > 9 || t > 1.5 && F.O.lt.allumee && this.regarde(this.mur, 1.6) || t > 4 && F.cam.position.distanceTo(this.mur) < 3; }; F.indice('grenier'); yield .8; yield* F.D.seul('G01', { v: .7 }); yield 1.8; }
  get mur() { return this._m ||= new V(...(this.F.A.murP || [0, E2 + 1.3, -6.5])); }
  *appel2() {
    const F = this.F, H = this, S = F.simon, T = F.tel, X = F.D; for (const n of CHAINEES) F.chaine(n, 'mise'); this.montre('appel'); T.appelle(); F.fils.lance((function* () { yield () => H.etape !== 'appel2' || F.cam.position.distanceTo(face('entree', 1.1)) < 4.2 && H.regarde(face('entree', 1.1), 1.2); if (H.etape === 'appel2' && !F.D.occupe) H.dit('H01'); })(), 'chaine'); yield () => T.repondu; this.fait(); T.repondu = false; F.lampe('salon', false, 'simon'); let coupe = false; const o = { tant: () => T.combine && !coupe, canal: 'combine' };
    F.fils.lance((function* () { yield 4; S.place(6.2, 0, -.2, Math.PI); S.scene = S.muet = true; S.c.regard = F.cam.position; S.veut('derriere', 'il écoute la conversation', function* () { yield* this.va(new V(6.75, 0, -4.6), .62, .2); yield* this.reste(400, dt => { this.c.face(F.joueur.p, dt, 2); }); }, 6); let vu = 0; yield dt => { if (H.regarde(S.tp, 1.0) && S.tp.distanceTo(F.cam.position) < 7) vu += dt; if (vu > .3) coupe = true; return coupe || H.etape !== 'appel2'; }; })(), 'approche');
    yield .4; yield* this.parle('B', function* () { yield* X.dis('B01', o); yield* X.dis('B02', { tant: o.tant }); yield* X.dis('B03', o); yield* X.dis('B04', o); yield* X.dis('B05', o); F.indice('armee'); yield* X.dis('B06', o); yield* X.dis('B07', { tant: o.tant }); yield* X.dis('B08', { ...o, apres: 0 }); }); F.fils.stop('approche'); T.mort = true; }
  // ── ACTE 2. LA RENCONTRE ──────────────────────────────────
  *face() {
    const F = this.F, H = this, S = F.simon, T = F.tel, X = F.D, J = F.joueur, c = S.c; T.mort = true; if (F.e.courant) this.courant(false, 'simon', true); F.e.pluie = Math.max(F.e.pluie, .55);
    if (!this.f.vuFace) {
      F.peur.tais(2.4); yield 1.9; S.scene = true; S.muet = false; const d = Math.hypot(S.c.p.x - J.p.x, S.c.p.z - J.p.z); if (!S.actif || d > 4 || d < 1.7 || Math.abs(S.c.p.y - J.p.y) > 1 || !F.espace.voit(S.tp, F.cam.position)) this.derriere(2.5); S.libere(9); c.regard = F.cam.position; let fuit = false; const o = { p: S.tp, portee: 26, tant: () => !(fuit ||= Math.hypot(c.p.x - J.p.x, c.p.z - J.p.z) > 5 || Math.abs(J.p.y - c.p.y) > 1.4) }; let pas = false; const fixe = f => dt => { S.c.face(J.p, dt, 3); S.regarde(F.cam.position, .5); return f?.(); }; S.veut('face', 'elle sait où est Alice', function* () { yield* this.reste(400, fixe(() => pas)); yield* this.va(J.p.clone(), .52, 1.35, { garde: true, tant: () => Math.hypot(c.p.x - J.p.x, c.p.z - J.p.z) > 1.4 }); yield* this.reste(400, fixe()); }, 7);
      yield* this.parle('C', function* () { yield* X.dis('C01', o); T.raccroche(); S.lueurV = 1.5; let t = 0; yield dt => (t += dt) > 2.4 || t > .25 && H.regarde(S.tp, 1.2); if (!o.tant()) return; F.peur.sursaut(.5, 2); yield 1.1; yield* X.dis('C02', o); yield .3; yield* X.dis('C03', { tant: o.tant }); pas = true; t = 0; yield dt => (t += dt) > 2.8 || Math.hypot(c.p.x - J.p.x, c.p.z - J.p.z) < 1.55; if (!o.tant()) return; S.visage('fixe'); F.peur.coup = .8; yield .35; yield* X.dis('C04', o); yield* X.dis('C05', { tant: o.tant }); yield .7; yield* X.dis('C06', o); }, 5); T.raccroche(true);
      c.leve = 1; F.son('metal_force', { p: S.tp, v: .9 }); F.peur.tais(1.2); let t = 0; yield dt => { t += dt; c.tics = true; c.p.x += Math.sin(t * 61) * .0012; return t > 1.25; }; F.indice('bras'); c.leve = 0; S.coupVide = () => { F.son('hache_mur', { p: S.tp, v: 2, portee: 34, clef: true }); F.peur.sursaut(1, 1); F.secousse(S.tp, 1); this.f.vuFace = true; }; c.dem.coup('hache', { vitesse: 1.1 }); yield () => !!this.f.vuFace; S.lueurV = .3; S.scene = false; S.libere(9); this.ouverte = true; S.recT = F.t + F.V.plante; S.chasse('premiere', { premiere: true }); this.sauveFace = true; yield 1; }
    else { this.loin(); this.ouverte = true; }
    this.montre('cache'); let t = 0; yield dt => { if (S.enChasse) t = 0; else t += dt; return !S.enChasse && (F.joueur.cache || t > 18); }; if (J.cache?.k && F.uni.fois('main')) { S.veut('main', 'il écoute devant la porte', S.g_cachette, 4, J.cache.k, { main: true }); yield () => S.but !== 'main'; } this.fait(); S.lueurV = 0; yield () => !S.enChasse; yield 1.6; }
  // arrachée à sa cachette : elle roule sur le côté, assez loin de lui pour pouvoir se relever et courir
  arrache() { const F = this.F, J = F.joueur, E = F.espace, S = F.simon.c.p; let m = null, b = 1e9; for (let i = 0; i < 32; i++) { const a = i / 16 * 6.283, r = i < 16 ? 1.25 : 1.6, k = E.case(S.x + Math.sin(a) * r, S.z + Math.cos(a) * r, J.p.y, 1, 1); if (k < 0) continue; const q = E.point(k), d = Math.hypot(q.x - S.x, q.z - S.z); if (d < 1.05 || E.touche(this.v.copy(q).setY(q.y + 1), this.w.copy(S).setY(S.y + 1)) === false) continue; const n = q.distanceTo(J.p); if (n < b) { b = n; m = q; } } if (m) J.place(m.x, m.z, Math.atan2(m.x - S.x, m.z - S.z), 0, m.y); J.oeil = .45; }
  // il apparaît dans le dos, à la bonne distance, là où il y a la place
  derriere(d) { const F = this.F, J = F.joueur, E = F.espace; let m = null, b = -9; for (let i = 0; i < 24; i++) { const a = i / 24 * 6.283, r = d + (i % 3) * .25, k = E.case(J.p.x + Math.sin(a) * r, J.p.z + Math.cos(a) * r, J.p.y, 2); if (k < 0) continue; const q = E.point(k); if (!E.touche(this.v.copy(q).setY(q.y + 1.1), this.w.copy(J.p).setY(J.p.y + 1.1))) continue; const n = Math.sin(J.lacet) * (q.x - J.p.x) + Math.cos(J.lacet) * (q.z - J.p.z) - Math.abs(q.distanceTo(J.p) - d); if (n > b) { b = n; m = q; } } if (m) F.simon.place(m.x, m.z, Math.atan2(J.p.x - m.x, J.p.z - m.z), m.y); else F.simon.place(6.6, -4.8, -2, 0); }
  // loin de Claire, hors de vue : pour reprendre après une mort
  loin(min = 10) { const F = this.F, J = F.joueur, S = F.simon, L = LOIN.map(([x, y, z]) => ({ x, y, z, d: Math.hypot(x - J.p.x, z - J.p.z) + Math.abs(y - J.p.y) * 3 })).filter(q => q.d > min && !F.espace.voit(new V(q.x, q.y + 1.4, q.z), F.cam.position)).sort((a, b) => b.d - a.d), q = L[Math.random() * Math.min(3, L.length) | 0] || { x: 7, y: E1, z: 4.2 }; S.place(q.x, q.z, 0, q.y); S.scene = S.muet = false; S.sourdT = F.t + F.V.repit * .6; this.saufT = F.t + 3; S.dir.eloigne(F.V.repit); }

  // ── ACTE 3. LA CHASSE ─────────────────────────────────────
  *chasse(k) { const S = this.F.simon; if (k) this.montre(k); if (!S.actif) this.loin(); S.scene = S.muet = false; this.ouverte = true; }
  *cles() { const F = this.F; yield* this.chasse(this.f.cles ? null : 'cles'); if (!this.f.cles) { this.dit('K01'); yield () => this.f.cles; F.simon.dir.demande(['couloirG', 'daniel', 'claire']); } this.fait(); yield 1.2; }
  *pince() { const F = this.F; yield* this.chasse(this.f.pince ? null : 'pince'); if (!this.f.pince) { this.dit('K02'); F.fils.lance(this.couloir(), 'couloir'); yield () => this.f.pince; F.fils.stop('couloir'); this.fait(); yield* this.treize(); } this.fait(); yield .8; }
  // la lumière revient deux secondes, toute seule. Il est au bout du couloir.
  *couloir() {
    const F = this.F, S = F.simon, J = F.joueur; if (F.uni.a('couloir')) return; let x, z; yield () => { if (F.e.courant || S.enChasse || F.D.occupe || J.cache || F.t - S.dernierPas < 1.5 || S.dj < 6 || (S.tache?.prio || 0) > 3) return false; if (!['couloirG', 'couloirD'].includes(F.zone)) return false; x = F.zone === 'couloirG' ? -4 : 4; const c = -Math.cos(J.lacet) < 0 ? -1 : 1; z = c < 0 ? -7.6 : 6.0; return Math.abs(z - J.p.z) > 7.5 && !this.regarde(this.v.set(x, E1 + 1.3, z).clone(), .3) === false; }; F.uni.fois('couloir');
    const G = F.M.lampes.groupes[F.zone], a0 = G.actif; F.peur.tais(1.6); yield 1.4; S.place(x, z, Math.atan2(J.p.x - x, J.p.z - z), E1); S.scene = S.muet = true; S.c.regard = F.cam.position; S.c.traque = 1; F.M.courant = true; G.actif = true; G.scint = 1.2; F.son('courant_revient', { v: .9 }); let t = 0, vu = false; yield dt => { t += dt; if (!vu && this.regarde(S.tp, 1.4)) { vu = true; F.peur.sursaut(.9, 2); } return t > 2.1 || S.dj < 4; }; F.M.courant = F.e.courant; G.actif = a0; F.son('courant_saute', { v: .8 }); S.c.traque = 0; S.scene = S.muet = false; F.peur.sommet(); if (S.actif) S.veut('voir', 'il a vu quelqu’un dans le couloir', S.g_vaVoir, 3, J.p.clone(), 'lumiere'); }
  // treize marches : il en monte douze
  *treize() {
    const F = this.F, S = F.simon, J = F.joueur; if (F.uni.a('treize') || S.enChasse || F.zone !== 'grenier' || S.etage && S.c.p.y > E1 + .6) return; F.uni.fois('treize'); this.montre('cache'); this.f.treize = true; const haut = new V(-2.44, 0, 4.25), q = new V(-2.44, 0, 2.05); q.y = F.espace.hauteur(q.x, q.z, E2 - .3); S.libere(4); if (S.dj > 9) S.place(0, 5.6, -Math.PI / 2, E1); let etat = 0; S.veut('echelle', 'du bruit au grenier', function* () { yield* this.va(new V(-2.44, E1, 4.9), 1, .25); etat = 1; yield* this.va(q, .55, .2, { tant: () => !this.voit }); etat = 2; yield* this.reste(6.5, () => { this.teteBasse = -.2; this.regarde(new V(0, E2 + 1, -1), .5); return this.voit && this.jauge > .8; }); if (this.voit) return; etat = 3; yield* this.va(new V(-2.44, E1, 5.4), .7, .25); this.dir.eloigne(28); }, 4); yield () => S.but !== 'echelle' || F.zone !== 'grenier' && F.zone !== 'mezzanine'; F.peur.sommet(); }
  *chaine() {
    const F = this.F; yield* this.chasse('chaine'); this.dit('K03'); yield () => F.zone === 'dehors'; this.fait(); this.sortie = F.joueur.p.clone(); F.e.pluie = 1; yield .5; }
  // la première entaille, à la porte d'entrée : il est dehors, juste derrière
  *cogne() {
    const F = this.F, S = F.simon, d = F.M.portes.entree, m = face('entree', 1.2); if (S.enChasse || S.dj < 8 || F.t - S.dernierPas < 2 || F.uni.a('cogne')) return; F.uni.fois('cogne'); S.libere(4); const P = devant('entree', 1.0); S.place(P.x, P.z, Math.PI, 0); S.scene = S.muet = true; S.c.regard = F.cam.position; F.peur.tais(1.5); yield 1.5; S.muet = false; d.ouvre(6, .12); F.A.tend('entree', 1); F.son('cadenas_choc', { p: m, v: 2, portee: 34, clef: true }); F.peur.sursaut(1, 3); F.secousse(m, 1); S.c.dem.coup('porte', { vitesse: 1.2 }); yield .55; F.son('hache_porte', { p: m, v: 2, portee: 34, clef: true }); yield 1.7; d.ferme(4); F.A.tend('entree', 0); yield .5; S.c.dem.coup('porte', { vitesse: 1.2 }); yield .55; F.son('hache_porte', { p: m, v: 2, portee: 34, clef: true }); F.secousse(m, .8); yield 1.3;
    // il fait le tour de la maison en courant, et rentre par la fenêtre du bureau
    for (let i = 0; i < 9; i++) { const k = i / 8, p = new V(9.9 * Math.min(1, k * 2), 0, 8.6 - 17 * Math.max(0, k * 1.6 - .6)); F.son('pas_tueur_dehors', { p, v: 1.2, portee: 30, clef: true }); if (!i) S.cache(), S.scene = true; yield .33; } const w = face('f-bureau', 1.2); F.son('fenetre_leve', { p: w, v: 1.6, portee: 34, clef: true }); F.legende('Une fenêtre se soulève, près du téléphone', w, 4); yield 1.4; S.place(4.9, -7.2, 0, 0); S.scene = false; S.veut('voir', 'elle est à la porte d’entrée', S.g_vaVoir, 3, new V(0, 0, 6), 'chaine'); }
  *auto() {
    const F = this.F, S = F.simon; if (F.zone !== 'dehors' && !this.f.auto) { /* reprise : on repart de là où l'on est sorti */ } yield* this.chasse('auto'); F.e.pluie = 1; this.dehors = new V(-7.6, TERRAIN, 12.4); if (!S.enChasse) S.libere(3); S.dir.loin = null; this.dit('K04'); yield () => this.f.auto; this.fait(); }
  *demarre() { const F = this.F; this.ouverte = false; yield* fins.demarre(F, this); }

  // ── ce que Simon lui fait
  elan() { const n = this.f.morts?.[this.etape] || 0; return n >= 3 ? .88 : n === 2 ? .94 : 1; }
  // un coup. Vrai s'il a porté.
  touche(cause, tire) {
    const F = this.F, J = F.joueur, S = F.simon; if (this.fini || this.pris || F.t < this.saufT) return false; this.coups++; F.son('hache_touche', { p: S.tp, v: 1.6, portee: 20, clef: true }); if (this.coups >= F.V.vies) { this.meurt(cause); return true; } this.blesse = 1; this.blesseT = F.t; this.saufT = F.t + 2.2; F.peur.sursaut(1, 1 + this.coups % 4); F.son('sursaute', { v: 1 }); F.note('Touchée.');
    if (J.cache) { F.sortCache(); this.arrache(); } const x = J.p.x - S.c.p.x, z = J.p.z - S.c.p.z, l = Math.hypot(x, z) || 1; J.v.x += x / l * 5; J.v.z += z / l * 5; if (F.uni.fois('blesse')) F.annonce('Tu es blessée. Un autre coup et c’est fini.', 4); return true; }
  meurt(cause = 'course') { const f = this.f; if (this.pris) return; this.pris = true; this.cause = cause; (f.morts ||= {})[this.etape] = (f.morts[this.etape] || 0) + 1; f.captures = (f.captures || 0) + 1; this.F.fils.lance(this.capture(cause), 'capture'); }
  // elle tombe, il se tient au-dessus, la hache monte, et l'image saute avant le coup
  *capture(cause) {
    const F = this.F, J = F.joueur, S = F.simon, c = S.c, court = (this.f.captures || 0) > 1; J.fige = true; if (J.cache && J.cache.type !== 'siege') { F.sortCache(); this.arrache(); } F.D.arrete(); F.tel.raccroche(true); F.O.lt.bas = 1; F.fils.stop('recit'); for (const n of ['couloir', 'cogne', 'chaine', 'approche', 'reflet']) F.fils.stop(n); S.scene = true; S.libere(9); F.peur.poursuit(false); const C = F.cam.position.clone(), y0 = C.y, l0 = J.lacet; let t = 0, seq = 0; const q = new V(); c.regard = F.cam.position; c.recule = true;
    if (J.cache?.type !== 'siege') F.vue = (cam, dt) => { const k = Math.min(1, t / .55), s = k * k; cam.position.set(C.x, J.p.y + .30 + (y0 - J.p.y - .30) * (1 - s), C.z); q.copy(S.tp); q.y -= .1; cam.lookAt(q); cam.rotateZ(.55 * s + Math.sin(t * 2.2) * .015); cam.updateMatrixWorld(true); }; F.son('sursaute', { v: 1 }); F.son('tissu_frotte', { v: 1 });
    S.veut('mort', 'il lève la hache', function* () { yield* this.reste(400, dt => { this.c.face(J.p, dt, 6); this.c.regard = F.cam.position; }); }, 9); let fini = false; S.surLeve = () => { fini = true; }; yield dt => { t += dt; if (t > (court ? .5 : 1.25) && !seq) { seq = 1; S.lueurV = .7; c.dem.coup('hache', { vitesse: court ? .95 : .72 }); } F.i.accroc = Math.max(0, t - (court ? .6 : 1.4)) * .25; return fini || t > 4; }; S.surLeve = null;
    F.son('mort', { v: 1, bus: 'effets' }); F.i.accroc = 1; yield .10; F.noir = 1; F.i.noir = 1; F.son('bande_saute', { v: 1 }); yield court ? .7 : 1.1; F.son('rembobine', { v: .8 }); yield court ? .5 : .9; F.i.accroc = 0; F.vue = null; S.lueurV = 0; F.conseil = CONSEILS[cause] || CONSEILS.course; F.surCapture?.(); }
  perdue() { this.F.evt('semee'); }

  // ── se cacher : quand il écoute, il faut retenir son souffle
  ecouteCachette(k, S) { const F = this.F; this.ecoute = k; if ((this.f.ecoutes = (this.f.ecoutes || 0) + 1) < 4) F.annonce(`Maintiens ${nomTouche('courir')} : retenir ton souffle.`, 3.6); } finEcoute() { this.ecoute = null; }
  souffle(dt) {
    const F = this.F, J = F.joueur, W = F.V, la = J.cache && J.cache.type !== 'siege', veut = la && this.chasseOuverte && F.ent.tenu('courir') && F.t > this.apnee; if (veut && !this.retient) F.son('souffle_retenu', { v: .7 }); if (this.retient && !veut) F.son('souffle_relache', { v: this.air < .2 ? 1.1 : .5 }); this.retient = !!veut; if (veut) { this.air -= dt / W.souffle; if (this.air <= 0) { this.air = 0; this.apnee = F.t + 1.6; this.retient = false; F.son('souffle_relache', { v: 1.3 }); F.bruit(J.p, 5, 'un souffle', 'cachette'); } } else this.air = Math.min(1, this.air + dt / 5); this.jaugeV = la && (veut || this.air < .98) ? this.air : null; }

  // ── le courant : le tableau est dans le cagibi. La lumière revient, mais il viendra la couper.
  courant(oui, qui, muet) { const F = this.F, e = F.e, p = new V(...LIEUX.tableau.p); if (e.courant === oui) return; e.courant = oui; F.M.courant = oui; if (!muet || !oui) F.son(oui ? 'disjoncteur_haut' : 'disjoncteur_bas', { p, v: 1.1, portee: 26 }); F.son(oui ? 'courant_revient' : 'courant_saute', { v: .9 }); if (qui === 'joueur') F.bruit(p, F.V.bruit.disjoncteur, 'le tableau électrique', 'tableau'); const l = F.M.O['tableau-levier']; if (l) l.rotation.x = oui ? -1.25 : .6; for (const n in F.sources) if (!oui && F.sources[n].on && F.sources[n].def?.courant) F.source(n, false, 'panne'); if (oui) for (const n in F.M.lampes.groupes) F.M.lampes.groupes[n].scint = .3; if (oui && qui === 'joueur' && this.noir && F.simon.actif) F.simon.tabT = F.t + 3; F.note(oui ? 'Le courant est rétabli.' : 'Le courant est coupé.'); if (!oui && this.soir && qui === 'joueur') F.annonce('Le tableau électrique : le levier, dans le cagibi.', 4); }
  peutRaccrocher() { return !['appel', 'B', 'C'].includes(this.F.D.conv?.nom); }
  // la nuit tombe pendant la soirée, d'une étape à l'autre
  get nuitK() { return Math.max(0, Math.min(1, (rang(this.etape) - 1) / 5)); }
  // regarde-t-on vraiment ce point ?
  regarde(q, large = 1.6) { const c = this.F.cam, a = this.v, b = this.w; a.copy(q).sub(c.position); const d = a.length(); a.normalize(); b.set(0, 0, -1).applyQuaternion(c.quaternion); return a.dot(b) > Math.cos(Math.min(.62, .12 + large / d)) && this.F.espace.voit(c.position, q); }

  // ── ce que le joueur vient de faire
  evt(n, d) {
    const F = this.F, f = this.f, S = F.simon; switch (n) {
      case 'repas': f.mange = true; break; case 'assis': f.assis = true; break; case 'cles': f.cles = true; if (rang(this.etape) < rang('cles')) this.dit('K05'); break; case 'pince': f.pince = true; break; case 'auto': f.auto = true; break;
      case 'cachette': S.mem.caches.push(d.id); if (S.mem.caches.length > 4) S.mem.caches.shift(); break; case 'chaine_coupee': if (d.i === 1 && d.n === 'entree') F.fils.lance(this.cogne(), 'cogne'); if (d.i === 3) this.dehors = devant(d.n, 1.6); break;
      case 'lache_combine': break; }
  }
  // elle ne sort pas : il fait nuit, et la maison est à elle
  refuse() { const F = this.F; if (F.t - (this.refT || -9) < 5) return; this.refT = F.t; this.dit('P02', { encore: true }); }
  // les portes du dehors restent fermées pendant la soirée, une fois le verrou mis
  enferme() { return this.soir && rang(this.etape) > rang('porte'); }

  maj(dt) {
    const F = this.F, S = F.simon; this.souffle(dt); if (this.blesse && F.t - this.blesseT > F.V.guerit && !S.enChasse) { this.blesse = 0; this.coups = 0; }
    // l'objectif affiché : pendant une poursuite, il n'y en a qu'un
    const k = this.fini || this.pris ? null : S.enChasse ? 'cours' : this.obj; if (k !== this.objV) { const ecl = k === 'cours' || this.objV === 'cours'; this.objV = k; if (k || ecl) F.hud.objectif(R.indications === false && k !== 'cours' ? '' : OBJECTIFS[k] || '', !ecl, k === 'cours'); }
    if (!this.obj || S.enChasse || F.noir > .5) return; this.aide += dt; const A = AIDES[this.obj], T = [45, 90, 150]; if (A?.[this.aideN] && this.aide > T[this.aideN] && !F.D.occupe && R.indications !== false) { F.annonce(A[this.aideN], 6); this.aideN++; }
  }
  // dessins du carnet : ce que l'on sait faire
  gestes() { const f = this.f; return ['oreille', ...(this.noir ? ['cache', 'souffle', 'bruit', 'bas', 'porte', 'courant'] : [])]; }
}
