// AVANT LES CASSETTES : la nuit où Yiero a gagné. La forêt, l'école, une porte qui n'existe pas. Une seule règle : la lumière les arrête.
/* Chaque étape est un petit script e_nom qui rend le nom de la suivante : depart, arbre, clairiere, grille, hall, couloir, classeA, classeB, casier, porte.
   On ne meurt que si l'on s'arrête dehors, ou si l'on se montre. Rien n'attend sans fin : au pire, l'histoire avance seule.
   Essais : ?intro&etape=casier, ou scene.va('casier'). this.e.etape dit où l'on en est, this.e.faits ce qui a été fait. */
import * as THREE from 'three';
import { Interactions } from '../../noyau/interaction.js';
import { Joueur } from '../../noyau/joueur.js';
import { Fils, Uniques } from '../../noyau/fils.js';
import { Dialogue } from '../../noyau/dialogue.js';
import { installe as installeBabil } from '../../noyau/babil.js';
import { chargeObjets } from '../../noyau/objets.js';
import { papier, partage } from '../../noyau/papier.js';
import { Forme } from '../../noyau/geo.js';
import { Acoustique } from '../../noyau/acoustique.js';
import { IMAGE } from '../../noyau/rendu.js';
import { reglages as R, nomTouche } from '../../noyau/reglages.js';
import { construitAvant, STYLE } from './decor.js';
import { Meute, Ombre, Eleves, vu, dansChamp } from './entites.js';
import { Yiero, Main } from './yiero.js';
import { PorteGlitch } from './glitch.js';
import { TEXTES, CARTONS, OBJECTIFS } from './textes.js';
const V = THREE.Vector3, PI = Math.PI, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, doux = (x, a = 0, b = 1) => { x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x); }, hz = (a, b) => a + Math.random() * (b - a);

// ── les étapes : où l'on reprend (s : mètres le long du sentier, ou p : x, z, lacet), l'état du décor, et si l'on y enregistre
const NOIR = [0, 0, 0, 0, 0, 0, 0], F1 = { a: 0, verrou: 'mis' }, DEDANS = { tronc: 1, portail: 0, lampe: false, barre: 1, portes: { entree: { a: 0 }, entree_b: { a: 0 }, entre: F1, classeB: F1 } }, avec = (p, o = {}) => ({ ...DEDANS, ...o, portes: { ...DEDANS.portes, ...p } }), ROMPUE = { entree: { a: 1.35 }, entree_b: { a: 1.2 } };
export const ETAPES = {
  depart: { s: 0, sauve: 1 }, arbre: { s: 46.6, sauve: 1, A: { tronc: 1 } }, clairiere: { s: 74, sauve: 1, A: { tronc: 1 } }, grille: { s: 104, A: { tronc: 1 } },
  hall: { p: [.1, -2.4, PI], sauve: 1, A: { ...DEDANS, lampe: true, barre: 0 } }, couloir: { p: [-1.4, -12.7, PI / 2], sauve: 1, torche: 1, A: DEDANS },
  classeA: { p: [-19.8, -29.9, PI / 2], torche: 1, A: DEDANS }, classeB: { p: [-20.3, -20.7, PI], torche: 1, A: avec({ classeA: F1, entre: { a: 1.35 }, classeB: { a: 0 } }) },
  casier: { p: [-17.9, -13.5, -PI / 2], sauve: 1, torche: 1, A: avec({ classeA: F1, entre: { a: 1.35 }, classeB: { a: 1.5 } }, { neons: NOIR, nerfs: NOIR }) }, porte: { p: [-9.1, -12.5, PI / 2], sauve: 1, torche: 1, A: avec({ classeA: F1, entre: { a: 1.35 }, classeB: { a: 1.5 }, ...ROMPUE }, { neons: NOIR, nerfs: NOIR }) },
};
const etatNeuf = () => ({ v: 1, etape: 'depart', phase: 'depart', temps: 0, objectif: null, faits: { morts: 0, mortsEtape: {} }, indices: {}, releve: [], uniques: [], joueur: { x: 0, y: 0, z: 0, l: 0, t: 0 }, message: { entendu: false, ecoutes: 0 }, photo: null });
const SOLS = { terre: 'pas_feuilles', sol_terre: 'pas_feuilles', herbe: 'pas_herbe', sol_herbe: 'pas_herbe', asphalte: 'pas_gravier', gravier: 'pas_gravier', pierre: 'pas_gravier', beton: 'pas_gravier', carrelage: 'pas_carrelage', carreaux: 'pas_carrelage', damier: 'pas_carrelage', lino: 'pas_carrelage', parquet: 'pas_parquet', bois: 'pas_parquet' };
const CHEMIN = [[4, -12.8], [-16.8, -12.8], [-16.8, -31.9]]; // le couloir, du hall à la porte : la nuit l'avale dans ce sens
const LONG = 20.8 + 19.1, surChemin = u => u < 20.8 ? [4 - u, -12.8] : [-16.8, -12.8 - (u - 20.8)], abscisse = p => p.x > -15.2 ? 4 - p.x : 20.8 + Math.max(0, -12.8 - p.z);
const SONS = ['pas_feuilles', 'pas_herbe', 'pas_gravier', 'pas_carrelage', 'pas_parquet', 'foret_rouge', 'halete', 'poursuite', 'poursuite_2', 'ombre_glisse', 'ombre_cri', 'ombre_murmure', 'branche', 'arbre_tombe', 'sursaut_foret', 'main_abat', 'yiero_souffle', 'yiero_tourne', 'mort', 'tele_neige', 'coeur_vite', 'drone_bas', 'couloir_vide', 'ampoule_claque', 'porte_coup', 'barre_porte', 'piqure', 'sursaut_4'];
const SONS2 = ['porte_ecole', 'porte_ouvre', 'porte_pousse', 'toc_porte', 'lampe_clic', 'ramasse', 'radio_ecole', 'casier_coup', 'casier_ouvre', 'casier_ferme', 'neon_meurt', 'bande_saute', 'porte_claque', 'porte_grince', 'poignee_resiste', 'piqure', 'souffle_porte', 'courant_coupe', 'metal_lache', 'porte_eclate', 'plafond_pas', 'main_vitre', 'doigts_vitre', 'doigt_verre', 'sursaut_3', 'armoire_grince', 'souffle_retenu', 'souffle_relache', 'glitch_porte', 'glitch_saut', 'glitch_ferme', 'main_agrippe', 'sursaut_1', 'sursaut_2', 'transfo', 'sursaute', 'chaise_racle'];

// l'encre des ombres : dans la forêt, un liseré rouge et des yeux plus gros, sinon elles se perdent dans le noir ; dans l'école la lampe suffit, et des hachures plus douces
const BOIS = { bord: [.013, .0016, .0012], gros: 1.6 }, MURS = { bord: null, gros: 1.25, grat: .4 };
const FENETRE = { bord: [.07, .010, .006], gros: 2.6, grat: .12 }; // derrière un carreau : la lune la détoure

// les pièces portent les noms du plan de l'école ; l'histoire, elle, ne connaît que cinq endroits
const ENDROITS = { hall: 'hall', boucle_s: 'couloir', boucle_o: 'couloir', boucle_n: 'couloir', boucle_e: 'couloir', maths: 'classeA', classe: 'classeB' }, endroit = n => ENDROITS[n] || 'dehors';
class AcoustiqueAvant extends Acoustique { zone(x, z, y) { return endroit(super.zone(x, z, y)); } }

export class Avant {
  constructor(ctx) {
    Object.assign(this, ctx); this.lum = this.rendu.nouvLum(1); this.scene = new THREE.Scene(); this.scene.add(this.cam); this.main = new THREE.Group(); this.cam.add(this.main); this.t = 0; this.i = { ...IMAGE, ...STYLE, noir: 1 }; this.noir = 1; this.vNoir = 2.4; this.fils = new Fils(); this.uni = new Uniques(); this.portes = {}; this.e = etatNeuf(); this.nuque = new V(); this.zone = 'dehors'; this.rep = null;
    this.remet();
  }
  get titre() { return 'AVANT LES CASSETTES'; }
  remet() { Object.assign(this, { mort: null, fini: false, fin: false, veutReprise: false, veutFin: false, elan: 0, sous: false, danger: false, torcheOn: false, choc: 0, k: 0, kBut: 0, coeurV: 0, essouffle: 0, fond: 1, vague: null, avance: 4, s: 0, sP: 0, echo: 0, coup: 0, objV: null, tenteK: 0, serreVue: 0, redresse: false, baisse: false, franchi: false, plonge: 0, bute: 0, clos: false, vision: false }); }
  async charge() {
    await chargeObjets(this.base); const A = this.A = await construitAvant({ scene: this.scene, lum: this.lum, rendu: this.rendu, base: this.base }), E = this.espace = A.espace, P = this.portes = A.portes; this.inter = new Interactions(E);
    this.ordres = commandes(this.ent, this); this.joueur = new Joueur(this.cam, E, this.ordres); this.joueur.surPas = (a, s) => this.pas(a, s);
    this.D = new Dialogue(this, TEXTES, {}); this.D.moi = { v: 'noa', q: 'Noa' };
    this.torche = this.lum.ajoute({ nom: 'torche', type: 'cone', d: new V(0, 0, -1), couleur: new THREE.Color('#ffe9c8'), force: 3.7, portee: 20, cone: 56, taille: 2, dyn: true, prio: 5, niveau: 0, allumee: false });
    const prise = O => this.meurt('ombre', O); this.meute = new Meute(this, 5, { surTouche: prise }); this.meute.surTouche = prise; this.rode = new Ombre(this, { ech: 1.06 }); this.yiero = new Yiero(this, { ech: 9.6 }); this.poing = new Main(this, {}); this.eleves = new Eleves(this, A.places); this.glitch = new PorteGlitch(this, { p: A.L.glitch.p, l: A.L.glitch.l, mur: { g: 1.7, d: 1.7, h: 3.3 }, portee: 11 });
    for (const x of [this.meute, this.rode, this.yiero, this.poing, this.eleves]) await x.charge(); this.vitres = regards(); this.scene.add(this.vitres); this.neige = neige(); this.scene.add(this.neige); this.lampeMain = tenue(); this.main.add(this.lampeMain); this.gestes();
    const ouv = (n, k = 1) => () => { const a = lim(P[n].a / .8); return { g: mix(.16, 1, a) * k, lp: mix(700, 15000, a) }; }, libre = (g = 1) => () => ({ g, lp: 14000 });
    this.acou = new AcoustiqueAvant(E, { zones: { dehors: { t: 14, dur: .12 }, hall: { t: 10, dur: .85 }, couloir: { t: 8, dur: .8 }, classeA: { t: 7, dur: .5 }, classeB: { t: 7, dur: .5 } }, passages: [{ a: 'dehors', b: 'hall', x: 0, z: 0, y: 1.4, passe: ouv('entree') }, { a: 'hall', b: 'couloir', x: 0, z: -11, y: 1.6, passe: libre() }, { a: 'couloir', b: 'classeA', x: -18.6, z: -29.8, y: 1.4, passe: ouv('classeA') }, { a: 'couloir', b: 'classeB', x: -18.6, z: -13.4, y: 1.4, passe: ouv('classeB') }, { a: 'classeA', b: 'classeB', x: -20, z: -21.6, y: 1.4, passe: ouv('entre') }] });
    if (this.sons.ctx) { installeBabil(this.sons); await this.sons.precharge(SONS); this.sons.precharge(SONS2); }
  }
  // ── reprise, enregistrement
  prend() { const J = this.joueur, e = this.e; e.phase = e.etape; e.uniques = this.uni.liste(); e.joueur = { x: +J.p.x.toFixed(2), y: 0, z: +J.p.z.toFixed(2), l: +J.lacet.toFixed(2), t: 0 }; return structuredClone(e); }
  sauve() { this.rep = this.prend(); this.surSauve?.(structuredClone(this.rep)); }
  va(nom) { const e = etatNeuf(); e.etape = nom; e.uniques = ['cartons']; this.debut(e); return nom; }
  debut(s) {
    this.fils.vide(); this.D.arrete(); this.D.ote(); this.hud.vide(); this.inter.lache(); this.sons.vide(.1); this.remet(); this.mus = null; if (this.hud.tcE) this.hud.tcE.style.display = 'none'; if (!s && this.test && !this.saute) { const n = new URLSearchParams(location.search).get('etape'); this.saute = true; if (ETAPES[n]) return void this.va(n); }
    const N = etatNeuf(), e = this.e = { ...N, ...(s && s.v === N.v && ETAPES[s.etape] ? structuredClone(s) : {}) }; e.faits = { ...N.faits, ...e.faits }; this.uni = new Uniques(e.uniques); if (!s) this.rep = null; else this.rep = structuredClone(e); const T = ETAPES[e.etape], A = this.A, J = this.joueur; A.applique(T.A || {}); A.barreMesh.visible = !(e.etape === 'casier' || e.etape === 'porte'); const q = T.p ? { x: T.p[0], z: T.p[1], l: T.p[2] } : A.sur(T.s);
    Object.assign(J, { fige: false, yeux: false, cache: null, secoue: 0, focale: 1, zoom: false, lent: false, bas: false, bob: 0 }); J.place(q.x, q.z, q.l, 0, 0); J.oeil = 1.6; J.maj(.001); this.s = this.sP = T.s ?? A.long;
    this.meute.montre(false); this.meute.mode = null; this.meute.L.forEach(O => { O.touchee = false; O.surTouche = this.meute.surTouche; O.mode('fige'); O.gele = false; }); this.rode.montre(false); this.rode.mode('fige'); this.habit(T.p ? MURS : BOIS); this.vitres.children.forEach(m => { m.visible = false; }); this.poing.bord(null); this.yiero.montre(false); this.yiero.auto = null; Object.assign(this.yiero, { k: 0, kT: 0, kY: 0, kO: 0, kC: 0, kR: 0 }); this.poing.cache(); this.range(); this.eleves.surTourne = null; this.glitch.remet(); this.glitch.montre(false); this.neige.visible = false;
    this.torcheOn = !!T.torche; this.lampeMain.visible = this.torcheOn; this.torche.niveau = this.torcheOn ? 1 : 0; this.noir = this.i.noir = 1; this.i.accroc = 0; this.vNoir = 2.4; this.sons.acou = this.acou; this.sons.ecoute = 0; this.fond_(); this.lum.liste.forEach(l => l.salit()); this.hud.montre(true); this.fils.lance(this.recit(e.etape), 'recit');
  }
  *recit(n) { while (n) { this.e.etape = this.e.phase = n; this.echo = 0; const T = ETAPES[n]; if (T.sauve) this.sauve(); n = yield* this['e_' + n](); } }

  habit(h) { this.rode.taille(1.06); this.meute.habit(h); this.rode.habit(h === BOIS ? { bord: [.045, .0055, .004], gros: 2.1 } : h); this.eleves.mat.u.uGrosO.value = h === BOIS ? 1.9 : 1.5; }

  // ═════════ la forêt
  *e_depart() {
    const M = this.meute; this.essouffle = 1; this.fils.lance(this.pasDansLeNoir(), 'pasnoirs');
    if (this.uni.fois('cartons')) { yield .5; for (const c of CARTONS) { this.hud.carton(c); let t = 0; yield dt => { t += dt; if (t > .4 && (this.ent.presse('agir') || this.ent.clicNeuf[0])) return true; return t > 2.5; }; this.hud.carton(null); yield .55; } this.sauve(); } else yield .25;
    this.fils.stop('pasnoirs'); this.elan = 2.6; this.vNoir = 6; this.noir = 0; M.poursuite(this.A.route, { ecart: 5, vitesse: .4, bord: 3, front: 12 }); this.objectif('cours'); this.musique('poursuite', .55); if (this.uni.fois('regarde')) this.dit('N01'); yield .4; this.aide(`${nomTouche('avant')} : avancer · ${nomTouche('courir')} : courir`, 5);
    this.fils.lance(this.presse_(5), 'presse'); this.fils.lance(this.plantee(), 'plantee'); yield () => this.s > 11; const v = this.lieu(8, -5.5); if (this.uni.fois('voix1')) this.parle([['V01', { p: v, portee: 60, vite: .72 }], ['N02']]);
    // l'arbre : le bois craque deux secondes avant de tomber, juste ce qu'il faut pour freiner
    yield () => this.s > 26.5; this.clos = true; this.tais(1.5, .05); yield () => this.s > 31; const T = this.A.tronc.p.clone().setY(3); this.son('branche', { p: T, v: 1, portee: 50 }); this.son('arbre_tombe', { p: T, v: 1.3, portee: 70 }); yield 1.05; yield* this.anime(1.29, k => this.A.tronc.tombe(k)); this.secousse(T, 1.6); this.choc = Math.max(this.choc, .5); this.objectif('arbre'); this.aide(`${nomTouche('accroupi')} : t’accroupir`, 5); this.fils.stop('presse'); this.clos = false; this.fils.lance(this.surLeTronc(), 'tronc'); M.p.vitesse = this.doux ? .25 : .5;
    { let t = 0; yield dt => { t += dt; if (t > 5) { t = 0; if (!this.joueur.bas) this.aide(`${nomTouche('accroupi')} : t’accroupir`, 5); } return this.s > 45.4 && !this.dessous(); }; } this.franchi = true; return 'arbre';
  }
  // debout sous la seule lanterne allumée, immobile. La lanterne claque : ses yeux s'ouvrent, elle tombe à quatre pattes et charge… puis passe à côté de nous. La règle du jeu, sans un mot.
  *plantee() {
    const O = this.rode, J = this.joueur, q = this.A.sur(33.5), d = () => Math.hypot(J.p.x - q.x, J.p.z - q.z); if (this.uni.a('charge')) { this.A.lanterne.allume(0); return; } yield () => this.s > 2; if (this.s > 24) return; O.surTouche = null; O.taille(1.32); O.place(q.x, q.z, Math.atan2(J.p.x - q.x, J.p.z - q.z)); O.prend('repos', .4, { h: .16 }); O.tilt = O.tiltBut = .34; O.mode('fige', { yeux: 0 }); O.montre(true); const N = this.A.lanterne; N.allume(1);
    let t = 0; yield () => d() < 17; this.tais(1.3, .10); yield dt => { t += dt; if (R.clignote && t > .15) N.allume(Math.sin(t * 37) * Math.sin(t * 11) > .2 ? .35 : 1); return d() < 10.8 || t > 7; }; this.uni.fois('charge'); N.allume(0); this.son('ampoule_claque', { p: N.p, v: 1, portee: 50 }); O.m.yeux = 30; yield .26; this.son('ombre_cri', { p: O.p, v: 1.4, portee: 60 }); this.pique(.5); const but = new V(); let pris = 0; O.mode('poursuit', { vitesse: 7, but, yeux: 40 }); t = 0;
    yield dt => { t += dt; const a = this.A.sur(this.s); if (!pris) but.set(J.p.x + a.dz * .85 - a.dx * 1.6, 0, J.p.z - a.dx * .85 - a.dz * 1.6); const e = (O.p.x - J.p.x) * a.dx + (O.p.z - J.p.z) * a.dz; if (!pris && (e < 1.9 || O.distance < 1.7)) { pris = 1; this.sursaut(.95, 'sursaut_4'); this.son('ombre_cri', { p: O.p, v: 1, r: .8 }); const b = this.A.sur(Math.max(0, this.s - 16)); but.set(b.x + b.dz * 1.4, 0, b.z - b.dx * 1.4); } return pris && e < -7 || t > 4; }; O.montre(false, .4);
  }
  // pendant que l'on rampe dessous, quelque chose marche sur le tronc, juste au-dessus. On sort : elle passe par-dessus nous, se retourne une seconde, et disparaît dans les bois.
  *surLeTronc() {
    if (this.uni.a('surtronc')) return; const J = this.joueur, O = this.rode, T = this.A.tronc.p; yield () => this.sous; yield .15; this.uni.fois('surtronc'); this.tais(1.6, .06); const a = this.A.sur(this.s), dos = d => new V(T.x - a.dz * d, 1.95, T.z + a.dx * d);
    for (const d of [-1.7, -.9, -.2]) { this.son('plafond_pas', { p: dos(d), v: .75, r: 1.25, portee: 16 }); this.secousse(J.p, .22); yield .24; } let t = 0; yield dt => { t += dt; return !this.sous && !this.dessous() || t > 9; }; if (t > 9 || J.p.distanceTo(T) > 4) return;
    const q = this.A.sur(Math.min(this.A.long, this.s + 7.2)), p0 = dos(-.3), p1 = new V(q.x - q.dz * .5, 0, q.z + q.dx * .5); O.surTouche = null; O.taille(1.2); O.place(p0.x, p0.z, Math.atan2(p1.x - p0.x, p1.z - p0.z)); O.mode('fige', { yeux: 40 }); O.court(); O.montre(true); this.son('ombre_cri', { p: p0, v: .9, portee: 40 });
    yield* this.anime(.62, k => { O.p.lerpVectors(p0, p1, k); O.p.y = 1.75 * (1 - k * k) + 1.5 * Math.sin(k * PI); O.vit = 5; O.redessine = true; }); O.p.y = 0; O.vit = 0; O.prend('bete_repos', .5, { h: 0 }); this.son('main_abat', { p: p1, v: .35, r: 1.5 }); this.pique(.8); this.secousse(p1, .7); O.tourneVers(J.p, 0); O.tilt = O.tiltBut = .7; yield .5; O.taille(1.2); O.mode('fuit', { vitesse: 7.5, duree: 1.1, dir: new V(q.dx * .55 - q.dz, 0, q.dz * .55 + q.dx).normalize() }); yield 1.3; O.montre(false); O.taille(1.06);
  }
  // un enfant au bord du chemin, de dos : c'est lui qui parle. À cinq mètres, sa tête fait le tour, pas le reste.
  *perdu() {
    const L = this.eleves, J = this.joueur, q = this.A.sur(62), l = -1.35, x = q.x - q.dz * l, z = q.z + q.dx * l, d = () => Math.hypot(J.p.x - x, J.p.z - z); if (this.uni.a('perdu')) return; const e = L.deplace(7, x, z, q.l + PI + .15); e.visible = true; this.lum.bouge(new V(x, .8, z), 1); { let t = 0; yield dt => { t += dt; return !this.fils.actif('tronc') || t > 2.2 || this.s > 56; }; } this.parle([['V02', { p: new V(x, 1.3, z), portee: 60, vite: .78, v: 1.1 }]]);
    yield () => d() < 7.5 || this.s > 58; this.tais(1.1, .08); yield () => d() < 5 || this.s > 59.5; this.uni.fois('perdu'); L.vrille(7); this.pique(1); this.secousse(e.position, .5); yield () => this.s > 66 || d() > 4 && !vu(this, e.position, 1.4, 1.1) && this.s > 63; yield .3; e.visible = false; L.vrille(7, 0); this.lum.bouge(e.position, 1);
  }
  *pasDansLeNoir() { for (;;) { this.son('pas_feuilles', { v: .7 }); yield .285; } }
  // l'écart se tient tant que l'on court ; il se referme si l'on marche, et vite si l'on s'arrête
  *presse_(grace) { const M = this.meute; if (M.mode !== 'poursuite') return; M.p.vitesse = .4; yield grace; M.p.vitesse = this.doux ? 2 : 2.7; }
  // après deux morts au même endroit, tout ralentit ; après cinq, on ne meurt presque plus : personne ne reste bloqué ici
  get pitie() { const M = this.e.faits.mortsEtape, n = Math.max(M[this.e.etape] || 0, M[this.rep?.etape] || 0); return n >= 5 ? 2 : n >= 2 || R.mode === 'histoire' ? 1 : 0; }
  get doux() { return this.pitie > 0; }
  *e_arbre() {
    const M = this.meute; this.essouffle = Math.max(.6, this.essouffle); if (M.mode !== 'poursuite') { M.poursuite(this.A.route, { ecart: 5, vitesse: .4, bord: 3, front: 12 }); yield .2; } this.leve(6); this.elan = this.joueur.bas ? 0 : .8; this.objectif('cours'); this.musique('poursuite', .7); M.L.forEach(O => { if (O.c?.role === 'dos') O.c.e = Math.max(O.c.e ?? 0, 7); }); this.fils.lance(this.presse_(3), 'presse');
    yield () => this.s > 48.5 && !this.joueur.bas || this.s > 51; this.fils.lance(this.perdu(), 'perdu');
    yield () => this.s > 66.5; if (this.uni.fois('voix3')) { this.parle([['V03', { p: this.nuque, portee: 14, vite: .62, v: .85 }]]); this.fils.lance(this.anime(.6, k => { this.choc = Math.max(this.choc, .3 * k); }), 'frisson'); }
    yield () => this.s > 74; return 'clairiere';
  }
  // ── la clairière : plus rien ne court. C'est pire.
  *e_clairiere() {
    const M = this.meute, J = this.joueur, Y = this.yiero, A = this.A; this.fils.stop('presse'); this.musique(null, .25); this.tais(3.4); this.objectif('cours'); if (M.mode === 'poursuite') M.disperse({ vitesse: 8, duree: 1.2 }); this.essouffle = 1; if (this.noir) { this.leve(6); this.elan = 1.2; } Y.place(-72, 50, A.L.horizon.l); Y.montre(true);
    { let t = 0; yield dt => { t += dt; return J.p.z < A.L.clairiere.p[2] + 9.5 || t > 12; }; } this.objectif(null); J.lent = true; this.elan = 0; const vuY = !this.uni.fois('yiero'), q = vuY ? .35 : 1; this.fils.lance(this.anime(3.4 * q, k => { Y.k = k; }), 'monte'); if (this.uni.fois('drone')) this.son('drone_bas', { v: .9, boucle: false, bus: 'ambiance' }); yield 1.5 * q;
    // le regard va tout seul vers ce qui se lève. La première fois il insiste, même si la souris bouge : c'est le plan de la forêt, personne ne doit passer à côté. Ensuite, la main du joueur décide.
    const tire = !vuY && !!R.secousses;
    this.fils.lance(this.tourneRegard(() => Y.oeilP().clone(), (tire ? 4.6 : 2.6) * q, tire ? 3.2 : 2.1, tire), 'regard'); yield 1.4 * q; if (!vuY) this.dit('N03'); this.fils.lance(this.anime(2.7 * q, k => Y.tourne(k)), 'tete'); this.fils.lance(this.anime(3.6 * q, k => { this.serreVue = .24 * doux(k); }), 'serrevue'); yield 2.8 * q; Y.yeux(1); this.tais(1.4, .02); yield 1.25 * q;
    // la main tombe entre lui et nous, sous nos yeux
    const H = this.devant(); yield .22; this.serreVue = 0; this.fils.lance(this.tourneRegard(() => H, vuY ? .5 : 1.05, 7, tire), 'regard'); yield .13; this.sursaut(1, 'sursaut_foret'); yield vuY ? .3 : .95; J.lent = false; this.elan = 1.1; this.objV = null; this.objectif('cours', true); this.musique('poursuite_2', .8); this.fils.lance(this.mains(), 'mains');
    yield () => J.p.z < 45; this.fils.lance(this.anime(2.5, k => { Y.k = Math.min(Y.k, 1 - k); }), 'monte'); return 'grille';
  }
  // le premier coup : du côté de Yiero, à cinq mètres, les doigts vers nous, et le regard tombe avec lui
  devant() { const J = this.joueur, l = 5.4, Y = this.yiero.p, d = Math.hypot(Y.x - J.p.x, Y.z - J.p.z), x = (Y.x - J.p.x) / d, z = (Y.z - J.p.z) / d; this.poing.bord([.020, .0024, .0018]); this.poing.abat(new V(J.p.x + x * l, 0, J.p.z + z * l), Math.atan2(-x, -z), { ech: 1.9, reste: 1.0, force: 1.4 }); return new V(J.p.x + x * l, .75, J.p.z + z * l); }
  // la main frappe derrière, à la trace ; elle ne se rapproche que si l'on ralentit. cote : à côté de nous, un peu devant, pour qu'on la voie tomber
  frappe(d, cote) { const q = this.A.sur(Math.max(0, cote ? Math.min(this.A.long, this.s + 6.5) : this.s - d)), l = cote ? cote * 3.5 : 0; this.poing.abat(new V(q.x - q.dz * l, 0, q.z + q.dx * l), Math.atan2(q.dx, q.dz) + (cote ? cote * .5 : 0), { ech: 1.9, reste: .4 }); }
  *mains() { let d = 3.9, n = 0; const J = this.joueur; for (;;) { yield () => !this.poing.etat; yield this.doux ? .7 : .12; if (J.p.z < 34 || J.p.z > 72) return; d = n++ && this.avance < 1.7 ? d - 1.25 : Math.min(4.2, d + .7); if (this.pitie > 1) d = Math.max(d, 1.8); if (d < .9) { this.meurt('main'); if (this.mort) return; } this.frappe(d, this.avance > 3 && (n === 1 || n === 3) ? n === 1 ? -1 : 1 : 0); } }
  *e_grille() {
    const M = this.meute, J = this.joueur, A = this.A, C = [0, 16.4]; this.essouffle = 1; if (this.noir) { this.leve(6); this.elan = 1; } this.objectif('cours'); this.musique('poursuite_2', .8); M.poursuite(A.route, { ecart: 5, vitesse: .4, bord: 3, front: 11 }); this.fils.lance(this.presse_(2), 'presse');
    // la lumière du portail : tout s'arrête à son bord
    yield () => Math.hypot(J.p.x - C[0], J.p.z - C[1]) < 3.1 || J.p.z < 14; this.fils.stop('presse'); M.cercle(C, 3.8, { de: -1.3, a: 1.3, vitesse: 6 }); this.musique(null, .15); this.tais(1.1); this.kBut = 0; if (this.uni.fois('demitour')) yield* this.demitour(); else { yield .9; this.dit('N04'); } this.objectif('ecole'); let t = 0, dit = false;
    yield dt => { t += dt; if (t > 11 && this.pitie < 2) { A.portail = 1 - .55 * lim((t - 11) / 9) - (R.clignote && Math.sin(t * 23) * Math.sin(t * 7.1) > .55 ? .3 : 0); if (!dit) { dit = true; this.dit('N05'); this.son('transfo', { p: new V(0, 3.4, 16.4), v: .8, portee: 24 }); } }
      if (J.p.z > 16 && Math.hypot(J.p.x, J.p.z - 16.4) > 3.3) { const O = M.plusPres; if (O && O.distance < 1.25) { this.meurt('ombre', O); return false; } } return J.p.z < 8.6 || t > (this.pitie > 1 ? 120 : 21); };
    this.son('ampoule_claque', { p: new V(0, 3.4, 16.4), v: 1.3, portee: 60 }); A.portail = 0; this.choc = .5; yield .45; this.objV = null; this.objectif('ecole', true); this.musique('poursuite', .8); M.mode = null; M.L.forEach((O, i) => { O.touchee = false; const z = Math.min(19, J.p.z + 5.6 + i * .9), x = J.p.x + [-1.2, 1.4, -.2, -2.4, 2.6][i]; if (i < 4 && z < 15.5 && !vu(this, O.p, 2.1, 1.1) && !vu(this, { x, y: 0, z }, 2.1, 1.1)) O.place(x, z, PI); O.mode('poursuit', { vitesse: [3.1, 2.5, 1.5][this.pitie] + i * .12, pres: 1.15, yeux: 30 }); if (i === 0) this.son('ombre_cri', { p: O.p, v: .8, portee: 40 }); });
    let po = false; yield () => { if (!po && J.p.z < 4.6) { po = true; this.portes.entree.ouvre(3.4, 1.5); this.portes.entree_b.ouvre(2.9, 1.45); this.son('porte_pousse', { p: this.portes.entree.milieu(), v: .9 }); } return J.p.z < -.75; }; return 'hall';
  }

  // on se retourne en reculant, une seule fois : elles freinent au bord de la lumière, une par une. Puis l'école.
  *demitour() {
    const J = this.joueur, f = R.secousses; let t = 0; yield dt => { t += dt; return J.p.z < 18 || t > .5; }; J.fige = f; J.lent = true; this.fils.lance(this.tourneRegard(() => new V(J.p.x * .3, 1.3, 24), 2.4, 7, f), 'regard'); this.dit('N04', { retard: .9 }); t = 0;
    yield dt => { t += dt; if (f) { const v = 1.5 * dt; J.p.z += lim(16.7 - J.p.z, -v, v); J.p.x += lim(lim(J.p.x, -.7, .7) - J.p.x, -v, v); this.espace.degage(J); J.bob += dt * 5; } return t > 2.3; }; this.fils.stop('regard'); yield* this.tourneRegard(() => new V(0, 1.7, 0), .7, 7, f); J.fige = false; J.lent = false;
  }

  // ═════════ l'école
  *e_hall() {
    const A = this.A, J = this.joueur, P = this.portes, M = this.meute, B = new V(0, 1.4, 0), f = this.e.faits; if (this.noir) this.leve(5); this.essouffle = Math.max(.7, this.essouffle); this.eleves.montre(false); M.L.forEach(O => { O.surTouche = null; }); P.entree.ferme(7); { let t = 0; yield dt => { t += dt; if (t > 1.6 && P.entree.a > 0) { P.entree.a = P.entree_b.a = P.entree.cible = P.entree_b.cible = 0; P.entree.pose(); P.entree_b.pose(); } return P.entree.a < .01 && P.entree_b.a < .01; }; } M.montre(false); this.habit(MURS); M.L.forEach(O => { O.surTouche = M.surTouche; }); this.son('porte_claque', { p: B, v: 1.2 }); this.secousse(B, .8); this.musique('poursuite', .35);
    if (A.kBarre < 1) { this.objectif('barre', true); this.barrable = true; this.fils.lance(this.coups(B), 'coups'); if (this.uni.fois('barre')) this.dit('N06', { attend: 1.4 }); let t = 0; yield dt => { t += dt; return this.barree || t > 24; };
      if (!this.barree) { this.fils.stop('coups'); this.son('porte_coup', { p: B, v: 1.4 }); this.son('barre_porte', { p: B, v: 1.1, debut: .3 }); yield* this.anime(.5, k => A.barre(k)); } this.barrable = false; this.barree = false; }
    this.objectifFait(); yield .7; this.fils.stop('coups'); this.musique(null, .1); this.tais(5, .02); this.essouffle = .35; this.coeurV = .5; yield 3.4;
    // trois petits coups, très polis
    if (this.uni.fois('polie')) { for (let i = 0; i < 3; i++) { this.son('toc_porte', { p: B, v: .75, clef: true }); yield .62; } yield .7; yield* this.dis('V04', { p: new V(.2, 1.45, .3), portee: 26, vite: .66, v: 1.2 }); yield* this.carreaux(B); } this.coeurV = 0; this.objectif('lampe'); this.fils.lance(this.facade(), 'facade');
    let t = 0, n = 0; yield dt => { t += dt; if (t > 28 + n * 30) { n++; this.dit('N07'); } return f.lampe; }; this.objectifFait();
    // dans le premier faisceau, au bout, quelque chose se tenait là depuis le début
    if (this.uni.fois('silhouette')) { let u = 0; yield dt => { u += dt; return !this.fils.actif('facade') || u > 7; }; const O = M.L[0]; O.place(-1.1, -13.1, .1); O.hasardPose(9); O.mode('fige'); O.montre(true); let v = 0; t = 0; yield dt => { t += dt; if (vu(this, O.p, 2.1, .8) && O.distance < 14) v += dt; return v > 1.1 || t > 16 || O.distance < 4.2; }; if (v > .2) { this.torche.niveau = 0; yield .17; O.montre(false); this.son('ombre_glisse', { p: new V(-4, 1, -12.8), v: 1.1 }); if (R.clignote) { yield .1; this.torche.niveau = 1; yield .06; this.torche.niveau = 0; yield .1; } this.torche.niveau = 1; } O.montre(false); yield 1.2; }
    this.radio(true); yield 1.6; this.objectif('voix'); this.dit('N11', { attend: 6 }); yield () => this.zone === 'couloir'; if (this.fils.actif('facade')) { this.fils.stop('facade'); this.rode.montre(false); this.rode.p.y = 0; this.rode.taille(1.06); this.rode.habit(MURS); } return 'couloir';
  }
  // elle ne passe pas par la porte : elle fait le tour par la façade. D'abord son ombre sur le damier, énorme ; et si l'on lève la tête, elle, contre les hautes fenêtres.
  *facade() {
    if (this.uni.a('facade')) return; const O = this.rode, J = this.joueur; let t = 0; yield dt => { t += dt; return J.p.z < -3.6 || t > 9; }; yield .5; this.uni.fois('facade'); this.tais(5, .04); O.surTouche = null; O.taille(1.35); O.habit(FENETRE); O.place(-6.6, .75, PI / 2); O.mode('fige', { yeux: 30 }); O.court(); O.p.y = 4.15; O.montre(true); let n = 0;
    const va = function* (F, x0, x1, d) { yield* F.anime(d, k => { O.p.set(mix(x0, x1, k), 4.15 + Math.sin(k * 9) * .16, .75); O.ry = PI / 2; O.vit = 2.4; O.redessine = true; if (k * d * 2.6 > n) { n++; F.son(n % 3 ? 'doigts_vitre' : 'ombre_glisse', { p: new V(O.p.x, 4.6, 0), v: .75, portee: 26, r: hz(.8, 1.05) }); } }); };
    yield* va(this, -6.6, -.4, 2.7); O.vit = 0; O.p.set(-.2, 3.95, .55); O.ry = O.rb = PI; O.prend('bete_repos', .5, { h: 0 }); O.tilt = O.tiltBut = .75; yield 1.5; n = 0; O.court(); O.pose = null; yield* va(this, -.2, 6.8, 2.1); O.montre(false); O.taille(1.06); O.habit(MURS); O.p.y = 0;
  }
  // personne ne répond. Alors, derrière les carreaux, les yeux s'ouvrent, deux par deux. Puis un seul coup.
  *carreaux(B) { const L = this.vitres.children; this.tais(4, .02); yield .9; for (const m of L) { m.visible = true; this.son('doigt_verre', { p: m.position, v: .7, r: hz(.8, 1.1) }); yield [.75, .45, .3, .9, 1.25][L.indexOf(m)]; } for (const m of L) m.visible = false; yield .07; this.son('porte_coup', { p: B, v: 1.5 }); this.secousse(B, 1.1); this.sursaut(.7, 'sursaut_3'); yield 1.3; }
  *coups(B) { const P = this.portes; let v = .55, n = 0; yield .35; for (;;) { const g = n++ % 4 === 3 ? hz(1.1, 1.6) : hz(.16, .5); this.son('porte_coup', { p: B, v: Math.min(1.3, v), r: hz(.85, 1.05) }); this.secousse(B, .35 * v); if (n % 3 === 1) this.son('ombre_cri', { p: new V(hz(-1, 1), 1.2, .7), v: .35, r: hz(.7, .9) }); for (const p of [P.entree, P.entree_b]) { p.a = p.cible = .018 + .02 * v; p.pose(); } yield .07; for (const p of [P.entree, P.entree_b]) { p.a = p.cible = 0; p.pose(); } v = Math.min(1.25, v + .06); yield g; } }
  // la radio du fond répète toujours le même message
  radio(oui) { const q = this.radioP ||= this.A.radio.position.clone().setY(.95); if (!oui) { this.fils.stop('radio'); this.radioS?.stop(.05); this.radioS = null; this.D.arrete('radio'); return; } if (this.radioS) return; this.radioS = this.son('radio_ecole', { p: q, v: .55, boucle: true, portee: 46 }); const F = this; let n = 0; this.fils.lance(function* () { for (;;) { for (const id of ['R01', 'R02', 'R03']) { yield () => !F.D.occupe; F.D.lance('radio', function* () { yield* F.D.dis(id, { p: q, portee: 46, v: 1.1 }); }, { prio: 0 }); yield 1; yield () => !F.D.occupe; yield .5; } yield n++ ? 14 : 4; } }, 'radio'); }
  *e_couloir() {
    const J = this.joueur, A = this.A, M = this.meute; if (this.noir) this.leve(3); this.radio(true); this.objectif('voix'); this.fils.lance(this.enFace(), 'enface'); this.fils.lance(this.casierQuiCogne(), 'cogne'); this.fils.lance(this.silhouettes(), 'silhouettes'); this.fils.lance(this.pasDerriere(), 'suiveur'); this.fils.lance(this.vitre2(), 'vitre2');
    let t = 0, n = 0; yield dt => { t += dt; if (t > 45 + n * 35) { n++; this.dit('N13'); } return this.zone === 'classeA'; }; for (const f of ['enface', 'cogne', 'silhouettes', 'suiveur', 'vitre', 'vitre2']) this.fils.stop(f); this.range(); this.rode.montre(false); this.echo = 0; this.torche.niveau = 1; M.montre(false); A.neons[6].allume(.7, true); return 'classeA';
  }
  // les élèves à leur place, dans la classe, rangés
  range() { const L = this.eleves; L.remet(); L.L.forEach(x => x.rac.position.copy(x.p)); L.montre(false); this.rode.p.y = 0; this.vision = false; }
  // la lampe meurt : dans la cour intérieure, sous la lune, ils sont huit, en rang, de dos. Elle hoquette : ils nous regardent. Elle revient : l'herbe est vide. On les retrouvera en classe.
  *enFace() {
    if (this.uni.a('enface')) return; const J = this.joueur, L = this.eleves, T = this.torche, f = new V(-4.3, 1.2, -18.6); yield () => J.p.x < -1.5 && this.zone === 'couloir'; this.vision = true; let t = 0, v = 0; const vois = (d, max) => { t = v = 0; return dt => { t += dt; if (dansChamp(this.cam, f, .7) && J.p.x > -7) v += dt; return v > d || t > max || J.p.x < -8.4; }; };
    [[-6.2, 0], [-5.45, .1], [-4.7, 0], [-3.95, -.1], [-3.2, .05], [-5.1, -1.1], [-4.3, -1.2], [-3.5, -1.1]].forEach(([x, z], i) => L.deplace(i, x, -18.3 + z, PI)); L.montre(true); L.b?.forEach(b => { b.actif = false; });
    this.son('neon_meurt', { p: J.p, v: .5 }); this.son('doigts_vitre', { p: new V(-3.8, 1.6, -14.7), v: .8, portee: 14 }); if (R.clignote) for (const d of [.05, .09]) { T.niveau = .15; yield d; T.niveau = .9; yield d; } T.niveau = 0; yield vois(1.2, 4.5); if (v < .4) { T.niveau = 1; this.range(); return; }
    this.uni.fois('enface'); this.tais(3.6, .03); T.niveau = R.clignote ? .8 : 0; yield .09; T.niveau = 0; L.L.forEach(e => { const p = e.rac.position; e.rac.rotation.y = Math.atan2(J.p.x - p.x, J.p.z - p.z); this.lum.bouge(p, 1); }); this.pique(.7); yield vois(.9, 1.8);
    this.son('lampe_clic', { v: .6 }); L.montre(false); L.L.forEach(e => this.lum.bouge(e.rac.position, 1)); this.range(); T.niveau = 1; yield 1;
  }
  // quelque chose cogne dans un casier. On l'ouvre : il est vide. On saura où se cacher.
  *casierQuiCogne() {
    const J = this.joueur, C = this.A.casier, q = C.p.clone().setY(1.3); if (this.uni.a('cogne')) return; yield () => J.p.x < -4.2 && this.zone === 'couloir' && !this.vision; this.uni.fois('cogne'); C.porte(0); this.son('casier_ferme', { p: q, v: 1 }); yield .9; for (const [a, v] of [[.6, .55], [.4, .7], [1, .85], [.5, 1.2]]) { this.son('casier_coup', { p: q, v: v * 1.2 }); this.secousse(q, .4 * v); C.porte(.05 * v); yield .06; C.porte(0); if (J.p.distanceTo(q) < 1.6 && v > .8) break; yield a; }
    this.tais(4, .05); this.casierPret = true; yield 14; if (!this.casierVu) C.porte(.32);
  }
  // pendant qu'on avait le nez dans le casier, elle est venue se coller à la fenêtre d'en face. On se retourne.
  *vitre() {
    if (this.uni.a('vitre')) return; const O = this.rode, f = new V(-9.6, 1.8, -14.62); let t = 0; yield 1.2; yield dt => { t += dt; return !dansChamp(this.cam, f, 1.35) || t > 12; }; if (t > 12) return; this.colle(O, -9.5, -15.04, 0); this.tais(5, .03); t = 0; let v = 0; yield dt => { t += dt; if (dansChamp(this.cam, f, .8) && vu(this, O.p, 2.2, .85)) v += dt; return v > .1 || t > 14; }; if (v > .1) { this.uni.fois('vitre'); this.sursaut(.9, 'sursaut_2'); this.son('doigts_vitre', { p: f, v: 1 }); yield .75; this.decolle(O, .5, -.86); yield .9; } O.montre(false);
  }
  // plus loin, l'autre arrive en courant et frappe le carreau au moment où l'on passe
  *vitre2() {
    if (this.uni.a('vitre2')) return; const J = this.joueur, O = this.rode, f = new V(-15.0, 1.7, -26.3); yield () => J.p.z < -23.4 && J.p.x < -15; this.colle(O, -14.52, -26.35, -PI / 2, true); O.montre(false); yield () => J.p.z < -24.3; this.uni.fois('vitre2'); O.montre(true); this.son('main_vitre', { p: f, v: 1.6, portee: 30 }); this.son('ombre_cri', { p: f, v: .7, r: .8 }); this.sursaut(.75, 'sursaut_3'); this.secousse(f, .9); yield .5; this.son('main_vitre', { p: f, v: 1.3, r: .85 }); this.secousse(f, .5); yield .8; this.son('doigts_vitre', { p: f, v: .9 }); yield .5; this.decolle(O, .95, .3); yield .9; O.montre(false);
  }
  // elle se jette en arrière avant de se retourner : à quatre pattes, elle est longue, et le mur est juste devant elle
  decolle(O, x, z) { O.main = null; O.place(O.p.x + x * 1.5, O.p.z + z * 1.5, Math.atan2(x, z)); O.mode('fuit', { vitesse: 5.5, duree: .9, dir: new V(x, 0, z) }); }
  // debout contre un carreau, les deux mains à plat, la tête penchée ; ry : vers où elle regarde
  colle(O, x, z, ry, haut) { const fx = Math.sin(ry), fz = Math.cos(ry); O.surTouche = null; O.habit(FENETRE); O.place(x, z, ry); O.prend('repos', .4, { h: .30 }); O.mode('fige', { yeux: 30 }); O.tilt = O.tiltBut = haut ? -.45 : .5; O.doigts = -.05; O.main = {}; for (const [k, s] of [['G', 1], ['D', -1]]) { const p = new V(x + fx * .30 + fz * s * (haut ? .46 : .40), haut ? 2.05 + s * .12 : 1.72 - s * .10, z + fz * .30 - fx * s * (haut ? .46 : .40)); O.main[k] = { p, pole: new V(fz * s, -.7, -fx * s), vers: p.clone().add(new V(fz * s * .06, .4, -fx * s * .06)) }; } O.montre(true); for (let i = 0; i < 12; i++) O.anim.maj(.05, 0); O.redessine = true; }
  // sous le dernier néon, au bout du couloir : à chaque coupure, plus près
  *silhouettes() {
    const J = this.joueur, O = this.meute.L[0], N = this.A.neons[6]; if (this.uni.a('fond')) return; yield () => J.p.z < -15.2 && J.p.x < -14.6; this.uni.fois('fond'); O.place(-16.8, -30.6, 0); O.hasardPose(9); O.mode('fige'); O.montre(true); let v = 0, t = 0; const vois = d => dt => { t += dt; if (vu(this, O.p, 2.1, .9)) v += dt; return v > d || t > 14 || J.p.z < -24; }; const coupe = function* (F, s) { N.allume(0, true); F.son('neon_meurt', { p: N.p, v: .5, portee: 30 }); F.torche.niveau = R.clignote ? .12 : .5; yield s; };
    yield vois(1.0); this.tais(3.5, .05); yield* coupe(this, .5); if (J.p.z > -20) { O.place(-16.6, Math.max(-26.5, J.p.z - 8), 0); O.hasardPose(5); } N.allume(.7, true); this.torche.niveau = 1; v = t = 0; yield vois(.55); yield* coupe(this, .42); O.montre(false); this.torche.niveau = 1; yield .35; N.allume(.7, true); this.son('souffle_porte', { p: this.nuque, v: 1.1, portee: 6 }); this.choc = Math.max(this.choc, .25); yield 6; O.montre(false);
  }
  // des pas dans les siens ; quand on s'arrête, il y en a deux de trop
  *pasDerriere() { const J = this.joueur; if (this.uni.a('pas')) return; yield () => J.p.x < -10.8 && J.p.z > -14.6; this.uni.fois('pas'); this.echo = 1; let t = 0, a = 0; yield dt => { t += dt; a = J.vit < .3 ? a + dt : 0; return a > .12 || t > 11 || J.p.z < -19; }; this.echo = 0; if (a > .12) for (const d of [.34, .5]) { yield d; this.son('pas_carrelage', { p: this.dos(2.1), v: .75, r: .86 }); } }
  *e_classeA() {
    const J = this.joueur, A = this.A, P = this.portes, M = this.meute, q = this.A.radio.position; if (this.noir) this.leve(3); this.radio(true); this.objectif('voix'); let t = 0; yield dt => { t += dt; return Math.hypot(J.p.x - q.x, J.p.z - q.z) < 2.5 || t > 26; };
    // la radio cesse de réciter
    this.objectifFait(); this.radio(false); this.son('bande_saute', { p: this.radioP, v: 1 }); this.tais(1.7, .04); this.son('tele_neige', { p: this.radioP, v: .12, portee: 14, fin: null }).stop(1.6); yield 1.7; if (!vu(this, P.classeA.milieu(), 2, 1.1)) { P.classeA.a = P.classeA.cible = 1.5; P.classeA.pose(); } const O = M.L[1]; O.place(-17.75, -29.95, -PI / 2); O.hasardPose(3); O.mode('fige'); O.montre(true); yield* this.dis('V05', { p: this.radioP, portee: 20, vite: .6 });
    t = 0; let v = 0; yield dt => { t += dt; if (vu(this, O.p, 2.1, .95)) v += dt; return v > .55 || t > 4.6 || J.p.x > -20.4 && t > .4; }; P.classeA.ferme(9); { let u = 0; yield dt => (u += dt, P.classeA.a < .01 || u > 1.2); } P.classeA.a = P.classeA.cible = 0; P.classeA.pose(); P.classeA.verrou = 'mis'; this.son('porte_claque', { p: P.classeA.milieu().setY(1.3), v: 1.3 }); if (this.uni.fois('claque')) this.sursaut(.75, 'sursaut_2'); O.montre(false); A.neons[6].allume(0, true); A.neons[1].allume(0, true); A.neons[1].nerf = A.neons[6].nerf = 0;
    yield 2.2; this.objectif('cachette'); yield 1.6; this.eleves.montre(true); P.entre.verrou = null; P.entre.ouvre(.7, 1.35); this.son('porte_grince', { p: P.entre.milieu().setY(1.3), v: 1.4 }); t = 0; let n = 0; yield dt => { t += dt; if (t > 14 + n * 22) { n++; this.dit('N14'); } return this.zone === 'classeB'; }; return 'classeB';
  }
  *e_classeB() {
    const J = this.joueur, A = this.A, P = this.portes, L = this.eleves, T = new V(...A.L.tableau.p), S = P.classeB.milieu().setY(1.3); if (this.noir) this.leve(3); this.objectif('cachette'); L.montre(true); P.classeB.verrou = null; this.tais(2.5, .03); this.coeurV = .25; yield 1.3; if (this.uni.fois('huit')) this.dit('N15'); let v = 0, t = 0;
    yield dt => { t += dt; const d = J.p.distanceTo(T); if (d < 9.3 && dansChamp(this.cam, T, .7) && !this.D.occupe && t > 3) v += dt; return v > .7 || J.p.distanceTo(S) < 2.9 || t > 32 || P.classeB.a > .1; }; if (v > .5) this.dit('N16');
    // dès qu'on ne les regarde plus, ils sont tournés vers nous. Il en manque un. Et chaque fois qu'on leur tourne le dos, ils se remettent face à nous.
    let fait = false; L.surTourne = () => { fait = true; L.deplace(7, -10.35, -12.15, .75); this.lum.bouge(A.places[7].p.clone().setY(.8), 1); }; const nous = p => Math.atan2(J.p.x - p.x, J.p.z - p.z); L.tourne(nous); t = 0; yield dt => { t += dt; return fait && (L.vus && t > .3) || this.zone === 'couloir'; };
    if (this.zone !== 'couloir') { this.son('chaise_racle', { p: new V(-22.5, .5, -15.5), v: .7 }); this.pique(.8); yield 1.5; if (this.uni.fois('sept')) this.dit('N17'); this.fils.lance((function* () { for (;;) { yield () => L.attente === null; yield .5; L.tourne(nous); } })(), 'regards'); } t = 0; let n = 0; yield dt => { t += dt; if (t > 24 + n * 30) { n++; this.dit('N18'); } if (t > 50 && P.classeB.cible === 0) { P.classeB.ouvre(.8, 1.5); this.son('porte_grince', { p: S, v: 1 }); } return this.zone === 'couloir'; }; this.fils.stop('regards'); L.attente = null; this.coeurV = 0; return 'casier';
  }
  // ── il entre
  *e_casier() {
    const J = this.joueur, A = this.A, P = this.portes, L = this.eleves, Y = this.yiero, C = A.casier, H = new V(0, 1.6, -.5), x = L.L[7].rac; if (this.noir) { this.leve(3); L.montre(true); L.tourne((p, i) => A.places[i].retour, true); } L.deplace(7, -10.35, -12.15, .75); x.visible = true; C.porte(.62); this.casierPret = this.cachable = true; this.objectif('cachette'); this.fils.lance(this.guide(x), 'guide'); yield 1.5;
    this.tais(1.0, .02); yield .9; this.son('porte_eclate', { p: H, v: 1.6, portee: 80, clef: true }); this.son('metal_lache', { p: H, v: 1.1, portee: 60 }); this.secousse(J.p, .9); this.choc = Math.max(this.choc, .6); A.barreMesh.visible = false; for (const [p, a] of [[P.entree, 1.35], [P.entree_b, 1.2]]) { p.a = p.cible = a; p.pose(); } A.ce = 1.35; this.torche.niveau = .2; yield .3; this.torche.niveau = 1; this.tais(1.4, .05); yield 1.5;
    const tot = !!J.cache; this.dis_('Y01', { p: new V(1, 1.7, -7), portee: 70, vite: .8, v: 1.3 }); yield .5; if (!J.cache) { this.objectif('cache', true); this.son('casier_ouvre', { p: C.p.clone().setY(1.4), v: .8 }); C.porte(.8); } this.kBut = .45; this.coeurV = .8; this.fils.lance(this.approche(), 'approche');
    // le temps qu'il lui faut pour traverser le hall ; il s'allonge si l'on s'est déjà fait prendre
    const D = this.doux ? [0, 40, 240][this.pitie] : 21 + 5 * (this.e.faits.mortsEtape.casier || 0); let t = 0, dit = false; yield dt => { t += dt; if (t > 7 && !dit && !J.cache) { dit = true; this.dit('N19'); } if (!J.cache && (t > D || (this.zone === 'hall' || J.p.x > -3.5) && t > 1)) { this.meurt('traine'); return false; } return !!J.cache && (!tot || t > 5); }; // déjà caché avant l'appel : on l'entend venir quand même
    this.fils.stop('approche'); this.fils.stop('guide'); x.visible = false; this.lum.bouge(x.position, 1); this.objectifFait(); this.danger = true; this.son('souffle_retenu', { v: .8 }); this.essouffle = 0; this.kBut = .55; yield 1.3;
    // il passe d'abord au plafond, de droite à gauche. Puis plus rien. Puis il revient.
    for (const i of [0, 1, 2]) { A.neons[i].allume(.8); yield .12; } yield .8; for (let i = 0; i < 7; i++) { if (i % 2 === 0 && i) { const n = A.neons[i / 2 - 1]; n.meurt(); this.son('neon_meurt', { p: n.p, v: .6, portee: 30 }); } this.son('plafond_pas', { p: new V(-3 - i * 2.1, 3.3, -12.6), v: 1.15 - Math.abs(i - 3) * .12, r: .8 }); this.secousse(new V(-3 - i * 2.1, 2, -12.6), .16); yield i === 3 ? 1.0 : .46; } this.tais(2, .03); yield 1.7;
    this.fils.lance(this.anime(5, k => { this.kBut = .55 + .3 * k; }), 'serre'); Y.montre(true); Y.passage(C, { sens: 1, durees: { arrive: 5.2, arret: 1.6, penche: 1.7, oeil: 4.6, retire: 1.2, part: 4.2 }, surEtape: e => this.etapeYiero(e) }); yield () => Y.fini; Y.montre(false); this.danger = false; this.kBut = 0; this.coeurV = .35; this.son('souffle_relache', { v: .8 }); yield 1.7; return 'porte';
  }
  etapeYiero(e) { if (e === 'arret') { this.tais(3, .02); this.coeurV = 1; } else if (e === 'oeil') { this.kBut = 1; this.pique(.7); } else if (e === 'retire') { this.kBut = .5; this.coeurV = .6; } }
  // l'enfant qui manquait montre le casier du regard. On s'approche, ou on cligne : il n'y est plus.
  *guide(x) { let v = 0; yield dt => { const d = this.joueur.p.distanceTo(x.position), la = vu(this, x.position, 1.4, 1); if (la) v += dt; return d < 2.7 || v > 1 && !la && d < 5; }; if (vu(this, x.position, 1.4, 1)) { this.torche.niveau = 0; yield .12; } x.visible = false; this.lum.bouge(x.position, 1); this.torche.niveau = 1; }
  *approche() { let n = 0; for (;;) { const k = Math.min(1, n++ / 11); this.son('plafond_pas', { p: new V(mix(3, -5, k), 3.4, mix(-3, -12.4, k)), v: .8 + .6 * k, portee: 44, r: .74 }); this.secousse(this.joueur.p, .07 + .16 * k); this.kBut = .4 + .35 * k; yield mix(1.6, 1.05, k); } }

  // ═════════ la porte qui n'existe pas
  *e_porte() {
    const J = this.joueur, A = this.A, G = this.glitch, M = this.meute, B = G.devant(.5, 1.5); if (this.noir) this.leve(3); this.objectif(null); G.montre(true); this.fils.lance(this.anime(3.2, k => { G.k = k; }), 'pousse'); if (this.uni.fois('hep')) { yield .6; this.dis_('G01', { p: B, portee: 80, v: 1.25 }); yield 1.6; } this.sortable = true; let t = 0;
    if (J.cache) { this.aide(`${nomTouche('agir')} : sortir`, 6); yield dt => { t += dt; if (t > 16 && J.cache) this.sort(); return !J.cache; }; } A.neons.forEach(n => { n.nerf = 0; }); this.fils.lance(this.piste(), 'piste'); t = 0; yield dt => { t += dt; return !this.D.occupe && t > .5 || t > 5; }; if (this.uni.fois('oubli')) { this.dis_('G02', { p: B, portee: 80, v: 1.25 }); t = 0; yield dt => { t += dt; return t > .8 && !this.D.occupe || J.p.z < -23; }; } else yield .8; yield .25;
    // la nuit arrive derrière, lampe après lampe
    this.fils.stop('piste'); A.neons.forEach(n => n.allume(1, true)); const u0 = abscisse(J.p); this.vague = { u: Math.min(u0 - 9.5, 9), v: [2.9, 2.1, 1.3][this.pitie], t: 0 }; this.son('courant_coupe', { p: new V(3, 2, -12.8), v: 1.2, portee: 60 }); this.dis_('Y02', { p: this.vagueP = new V(4, 1.7, -12.8), portee: 60, vite: .95, v: 1.2 }); this.objectif('porte', true); this.musique('poursuite_2', 1); this.kBut = .6; this.essouffle = .6; this.fils.lance(this.anime(1.4, k => G.ouvre(k)), 'battant');
    M.mode = null; M.L.slice(0, 4).forEach((O, i) => { const [x, z] = surChemin(Math.max(0, this.vague.u - 1 - i)); O.place(x + (i & 1 ? .5 : -.5), z + (i > 1 ? .4 : -.4), -PI / 2); O.touchee = false; O.surTouche = null; O.mode('poursuit', { vitesse: 5.5, ecart: 7 + i * 1.3, yeux: 40 }); O.montre(true, .3); }); yield 1.5; this.dis_('G03', { p: B, portee: 80, v: 1.4 });
    yield () => J.p.z < -29.7; yield* this.cheville(); yield () => J.p.z < -31.05 || Math.hypot(J.p.x - G.p.x, J.p.z - G.p.z) < 1.02; yield* this.sortie(); return null;
  }
  // les néons s'allument l'un après l'autre et montrent le chemin
  *piste() { for (const i of [1, 2, 3, 4, 5, 6]) { const n = this.A.neons[i]; n.allume(1); this.son('lampe_clic', { p: n.p, v: .9, r: .6, portee: 34 }); yield .42; } }
  // au dernier mètre, elle attrape la cheville : il faut tirer
  *cheville() {
    if (!this.uni.fois('cheville') && !this.e.faits.mortsEtape.porte) return; const J = this.joueur, W = this.vague, P = J.p.clone().setY(0); J.fige = true; W.arret = true; this.sP = 0; this.poing.agrippe(P, PI, { ech: .40 }); this.sursaut(.8, 'sursaut_1'); this.musique('poursuite_2', .45); this.fils.lance(this.tourneRegard(() => new V(J.p.x, .1, J.p.z + .55), .75, 7, true), 'regard'); this.objectif('degage', true); this.aide(`${nomTouche('avant')} : tirer`, 3); const p0 = J.p.z; let k = 0, t = 0;
    yield dt => { t += dt; const tire = this.ent.tenu('avant'); k = lim(k + (tire ? dt / 1.15 : -dt * .25)); this.poing.tire(tire ? 1 : .2); const z = p0 + .42 * Math.sin(Math.min(1, t * 5) * PI / 2) - .5 * k + (tire ? Math.sin(t * 17) * .012 : 0); J.p.z = z; P.z = p0 + .42 + .18; if (t > [7, 14, 60][this.pitie]) { this.meurt('traine'); return false; } return k >= 1 && t > 1.0; };
    this.poing.lache(); J.fige = false; this.hud.info.classList.remove('oui'); this.objectif('porte', true); this.elan = 1.2; this.musique('poursuite_2', 1); this.secousse(J.p, .5); W.arret = false;
  }
  // de l'autre côté : on se retourne juste à temps pour voir ce qui arrivait. La porte claque.
  *sortie() {
    const J = this.joueur, M = this.meute, A = this.A; this.fini = true; this.lampeMain.visible = false; this.hud.info.classList.remove('oui'); this.objectif(null); J.fige = true; this.vague.arret = true; A.neons.forEach((n, i) => { if (i < 6) n.allume(0, true); }); A.neons[6].allume(.8, true); const l0 = J.lacet, x0 = J.p.x, z0 = J.p.z; let d = (PI - l0) % (2 * PI); if (d > PI) d -= 2 * PI; if (d < -PI) d += 2 * PI; M.L.slice(0, 5).forEach((O, i) => { O.place([-16.8, -17.5, -16.1, -17.0, -16.4][i], -27.3 + i * .8, PI); O.surTouche = null; O.mode('poursuit', { vitesse: 4.4 - i * .2, but: new V(-16.8 + (i - 2) * .3, 0, -31.2), yeux: 40 }); O.montre(true); });
    yield* this.anime(.42, k => { const e = doux(k); J.lacet = l0 + d * e; J.tangage *= .8; J.p.x = mix(x0, -16.8, e); J.p.z = mix(z0, -31.62, e); }); yield .42; M.L[0].mode('attrape', { t: .24, d: .75 }); this.son('ombre_cri', { p: M.L[0].p, v: 1.2 }); yield .2;
    this.noir = this.i.noir = 1; this.D.arrete(); this.sons.vide(.03); this.mus = null; this.amb = null; this.son('porte_claque', { v: 1.5, sys: false }); this.son('glitch_ferme', { v: .5, debut: 1.15 }); this.hud.vide(); M.montre(false); this.glitch.montre(false); yield 1.1; this.sons.vide(.2); yield 1.5; this.veutFin = true; yield () => false;
  }

  // ═════════ mourir : elle est déjà là, noir net, une seconde de neige, et l'on repart
  meurt(cause, O) { if (this.mort || this.fini || this.noir > .5) return;
    // la pitié : elles bousculent, elles ne prennent plus
    if (this.pitie > 1 && cause !== 'yiero' && cause !== 'traine') { if (O) O.touchee = false; if (this.vague) this.vague.u -= 3.5; if (this.t > (this.heurt || 0)) { this.heurt = this.t + 4; this.choc = .7; this.kBut = 1; this.secousse(this.joueur.p, 1); this.son('ombre_cri', { p: this.dos(1), v: .9 }); } return; }
    this.mort = cause; const f = this.e.faits, n = this.rep?.etape || this.e.etape; f.morts++; f.mortsEtape[n] = (f.mortsEtape[n] || 0) + 1; if (n !== this.e.etape) f.mortsEtape[this.e.etape] = (f.mortsEtape[this.e.etape] || 0) + 1; this.e.releve.push([Math.round(this.e.temps), 'Prise : ' + cause]); this.fils.vide(); this.D.arrete(); this.D.ote(); this.fils.lance(this.capture(cause, O), 'capture'); }
  *capture(cause, O) {
    const J = this.joueur, C = this.A.casier; J.fige = true; J.lent = false; this.elan = 0; this.hud.vide(); this.inter.lache(); this.musique(null, .05); this.radio(false); this.coeurV = 0; this.son('sursaut_foret', { v: .5 + .5 * R.sursauts }); this.choc = 1; let t = 0;
    if (cause === 'ombre' && O) { O.mode('attrape', { t: .16, d: .60 }); this.son('ombre_cri', { p: O.p, v: 1.1 }); if (R.secousses) J.secoue = 1.6; yield dt => { t += dt; J.tangage *= 1 - Math.min(1, dt * 8); J.focale = 1 - .26 * lim(t / .5); return t > .62; }; }
    else if (cause === 'main') { const a = J.lacet; this.poing.bord([.03, .0036, .0026]); this.poing.abat(new V(J.p.x - Math.sin(a) * 2.1, 0, J.p.z - Math.cos(a) * 2.1), a, { ech: 2, reste: 2 }); yield dt => { t += dt; J.tangage = mix(J.tangage, .62 - 1.0 * lim((t - .2) / .2), Math.min(1, dt * 14)); return t > .5; }; }
    else if (cause === 'yiero') { C.porte(1); this.son('casier_ouvre', { p: C.p, v: 1.3 }); this.son('porte_eclate', { p: C.p, v: 1 }); this.yiero.auto = null; this.yiero.kC = 1; if (R.secousses) J.secoue = 1.8; yield dt => { t += dt; this.yiero.kO = 1; J.regarde(C.oeil, dt, 12); J.focale = 1 - .4 * lim(t / .5); return t > .6; }; }
    else { const q = J.p.clone().setY(0), a = J.lacet, l = 3.6; this.torche.niveau = .5; this.poing.bord([.05, .006, .0045]); this.poing.agrippe(q, a + PI, { ech: .42 }); yield dt => { t += dt; const k = lim(t / .7) ** 2; J.p.x = q.x + Math.sin(a) * l * k; J.p.z = q.z + Math.cos(a) * l * k; this.espace.degage(J); J.oeil = mix(1.6, .35, lim(t / .35)); J.tangage = mix(J.tangage, .35, Math.min(1, dt * 8)); return t > .7; }; }
    this.noir = this.i.noir = 1; this.sons.vide(.03); this.amb = this.mus = null; this.son('mort', { v: .8 }); this.meute.montre(false); this.rode.montre(false); this.yiero.montre(false); this.poing.cache(); this.eleves.montre(false); this.glitch.montre(false); yield .3; const u = this.neige.material.uniforms; this.neige.visible = true; this.noir = this.i.noir = 0; const s = this.son('tele_neige', { v: .5, boucle: true }); yield* this.anime(1.2, k => { u.uV.value = 1 - doux(k, .8, 1); }); s.stop(.06); this.noir = this.i.noir = 1; this.neige.visible = false; yield .1; this.veutReprise = true; yield () => false;
  }
  // ce qui est joué reste joué : aucun sursaut ne revient deux fois
  reprend() { const r = this.rep, e = this.e; if (!r) return null; r.uniques = [...new Set([...r.uniques, ...this.uni.liste()])].filter(x => x !== 'cheville'); r.faits.morts = e.faits.morts; r.faits.mortsEtape = { ...e.faits.mortsEtape }; r.releve = e.releve; r.temps = Math.max(r.temps, e.temps); return r; }

  // ═════════ gestes
  gestes() {
    const A = this.A, I = this.inter, P = this.portes, f = () => this.e.faits, coin = (x, y, z, ry = 0) => { const o = new THREE.Object3D(); o.position.set(x, y, z); o.rotation.y = ry; this.scene.add(o); o.updateMatrixWorld(true); return o; };
    I.ajoute({ obj: coin(0, 1.35, -.44), h: [2.5, 1.05, .12], portee: 2.9, actif: () => this.barrable && !this.barree, titre: () => 'La barre', actions: () => [{ l: 'Bloquer la porte', maintien: R.gesteSimple ? 0 : .95, debut: () => this.son('barre_porte', { p: new V(1.5, 1.6, -.3), v: .5, r: .8 }), pendant: k => A.barre(k * .8), lache: () => { if (!this.barree) A.barre(0); }, fait: () => { this.barree = true; this.barrable = false; const k0 = A.kBarre; this.son('barre_porte', { p: new V(0, 1.3, -.2), v: 1.2, debut: .32 }); this.fils.lance(this.anime(.2, k => A.barre(mix(k0, 1, k))), 'barre'); } }] });
    I.ajoute({ obj: coin(3.86, 1.03, -5.05), h: [.16, .12, .22], marge: .08, portee: 2.2, actif: () => A.lampe.visible, titre: () => 'Une lampe', actions: () => [{ l: 'Prendre', fait: () => { f().lampe = true; A.lampe.visible = false; this.son('ramasse', { v: .7 }); this.fils.lance(this.allume(), 'allume'); } }] });
    const lit = (k, p, h, titre, id) => I.ajoute({ obj: coin(...p), h, portee: 2.6, actif: () => !this.D.occupe && !this.barrable, titre: () => titre, actions: () => [{ l: 'Lire', fait: () => { f()[k] = true; this.dit(id); } }] }); lit('avis', [4.62, 1.62, -10.9], [.46, .62, .06], 'Avis', 'N08'); lit('bus', [-5.55, 1.66, -10.87], [.5, .5, .06], 'Les trois bus', 'N09'); lit('photo', [-4.42, 1.62, -10.87], [.46, .42, .06], 'La photo de classe', 'N10');
    // les portes : fermées à clé, sauf quand l'histoire passe par là
    for (const [n, t] of [['classeA', 'Salle 102'], ['entre', 'Porte'], ['classeB', 'Salle 101']]) { const p = P[n]; I.ajoute({ obj: p.g, c: [p.l * .55, 1.08, 0], h: [p.l * .42, .46, .06], b: p.b, portee: 1.9, actif: () => p.a < .3 && !(p.cible > p.a), titre: () => t, actions: () => [p.verrou ? { l: 'Pousser', fait: () => { p.remue(); this.son('poignee_resiste', { p: p.milieu().setY(1.1), v: .8 }); } } : { l: 'Ouvrir', fait: () => { p.ouvre(2.4, 1.5); this.son('porte_ouvre', { p: p.milieu().setY(1.1), v: .8 }); } }] }); }
    // la grande armoire de la 101 : on y pense tous ; elle ne s'ouvre pas
    I.ajoute({ obj: coin(-22, 1.05, -20.86), h: [.62, .80, .06], portee: 2.1, actif: () => !this.D.occupe && (this.e.etape === 'classeB' || this.e.etape === 'casier'), titre: () => 'Armoire', actions: () => [{ l: 'Ouvrir', fait: () => { const p = new V(-22, 1.2, -20.9); this.son('poignee_resiste', { p, v: .9 }); this.son('armoire_grince', { p, v: .35 }); this.dit('N20', { retard: .5 }); } }] });
    const C = A.casier; I.ajoute({ obj: coin(-9.1, 1.25, -11.62), h: [.32, .80, .16], marge: .10, portee: 2.3, recule: .1, actif: () => this.casierPret && !this.joueur.cache && !this.fini, titre: () => 'Casier', actions: () => this.cachable && this.e.etape === 'casier' ? [{ l: 'Se cacher', fait: () => this.cache() }] : C.k < .2 && this.e.etape === 'couloir' ? [{ l: 'Ouvrir', fait: () => { this.casierVu = true; this.son('casier_ouvre', { p: C.p.clone().setY(1.3), v: .9 }); this.fils.lance(this.anime(.5, k => C.porte(k * .95)), 'ouvrecas'); this.dit('N12', { attend: 3, retard: .8 }); this.fils.lance(this.vitre(), 'vitre'); } }] : [] });
  }
  *allume() { yield .35; this.lampeMain.visible = true; this.son('lampe_clic', { v: .8 }); if (R.clignote) { this.torche.niveau = .5; this.torcheOn = true; yield .05; this.torche.niveau = 0; yield .16; this.son('lampe_clic', { v: .6 }); } this.torcheOn = true; this.torche.niveau = 1; }
  cache() { const J = this.joueur, C = this.A.casier; this.objectifFait(); J.cache = { nom: 'casier', type: 'casier', k: 1, p: C.p.clone(), lacet: 0, large: C.large, y: C.y, sortie: C.sortie }; J.bas = false; J.lacet = ((J.lacet + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI; this.torcheOn = false; this.lampeMain.visible = false; this.tCache = this.t; this.son('lampe_clic', { v: .4 }); this.fils.lance((function* (F) { const l0 = J.lacet, k0 = C.k; yield* F.anime(.45, k => { J.lacet = l0 * (1 - doux(k)); J.tangage *= .85; }); F.son('casier_ferme', { p: C.p, v: .45 }); yield* F.anime(.35, k => C.porte(k0 * (1 - k))); })(this), 'entrecas'); }
  // dans le casier : un appui suffit pour sortir quand il est parti ; tant qu'il est là, il faut pousser longtemps, et l'on voit la porte s'entrouvrir
  pousse(dt) { const E = this.ent, C = this.A.casier; if (E.presse('agir')) { E.mange('agir'); if (!this.danger) return this.sort(); this.tenteK = .01; this.son('casier_coup', { p: C.p, v: .18, r: 1.3 }); } if (!this.tenteK) return; const t = E.tenu('agir') && this.danger; this.tenteK = lim(this.tenteK + (t ? dt / .9 : -dt * 3)); C.porte(.22 * this.tenteK); if (this.tenteK >= 1 && this.pitie < 2) { this.tenteK = 0; this.sort(); } }
  sort() { const J = this.joueur, C = this.A.casier; if (!J.cache) return; if (this.danger) { this.meurt('yiero'); return; } if (!this.sortable) return; this.hud.info.classList.remove('oui'); this.son('casier_ouvre', { p: C.p, v: .7 }); this.fils.stop('entrecas'); this.fils.lance((function* (F) { yield* F.anime(.3, k => C.porte(k)); J.cache = null; J.p.set(C.sortie[0], 0, C.sortie[1]); F.torcheOn = true; F.torche.niveau = 1; F.lampeMain.visible = true; F.son('lampe_clic', { v: .5 }); })(this), 'sortcas'); }

  // ═════════ petits outils
  son(n, o) { return this.sons.joue(n, o); }
  // o.attend : secondes d'attente si quelqu'un parle déjà ; o.retard ; o.prio
  dit(id, o = {}) { const F = this; this.fils.lance(function* () { if (o.retard) yield o.retard; let t = 0; yield dt => (t += dt, !F.D.occupe || t > (o.attend ?? 2.5)); if (!F.D.occupe) F.D.lance(id, function* () { yield* F.D.dis(id, o); }, { prio: 1 }); }, 'dit' + id); }
  // une réplique qui passe devant les autres
  dis_(id, o) { const F = this; this.D.arrete(); this.D.lance(id, function* () { yield* F.D.dis(id, o); }, { prio: 3 }); }
  *dis(id, o) { this.dis_(id, o); yield () => this.D.conv?.nom !== id; }
  parle(L) { const F = this; this.D.lance('suite', function* () { for (const [id, o] of L) yield* F.D.dis(id, o || {}); }, { prio: 2 }); }
  *anime(d, f) { let t = 0; yield dt => { t = Math.min(d, t + dt); f(t / d); return t >= d; }; }
  *tourneRegard(q, d, k, ferme) { let t = 0, m = 0; yield dt => { t += dt; if (Math.abs(this.ent.dx) + Math.abs(this.ent.dy) > 3) m = .5; m -= dt; if (ferme || m <= 0) this.joueur.regarde(q(), dt, k * Math.min(1, t * 2.5)); return t > d; }; }
  objectif(k, alerte = false) { if (!k) { this.objV = null; this.e.objectif = null; this.hud.objectif(''); return; } if (this.objV === k) return; this.objV = k; this.e.objectif = OBJECTIFS[k]; if (alerte) this.hud.obt = null; this.hud.objectif(OBJECTIFS[k], true, alerte); }
  objectifFait() { this.objV = null; this.hud.objectifFait(); }
  aide(t, d) { this.hud.annonce(t, d); }
  leve(v = 2.4) { this.vNoir = v; this.noir = 0; }
  // un point du sentier, d mètres plus loin, l mètres à droite
  lieu(d, l) { const q = this.A.sur(Math.min(this.A.long, this.s + d)); return new V(q.x - q.dz * l, 1.5, q.z + q.dx * l); }
  dos(d) { const J = this.joueur; return new V(J.p.x + Math.sin(J.lacet) * d, .2, J.p.z + Math.cos(J.lacet) * d); }
  tais(d, n = .05) { this.sons.creux?.(d, n); this.muet_ = Math.max(this.muet_ || 0, d); }
  secousse(p, v) { if (!R.secousses) return; const J = this.joueur; J.secoue = Math.max(J.secoue || 0, v * lim(1.25 - J.p.distanceTo(p) / 16) * (.4 + .6 * R.sursauts)); }
  pique(v = 1) { this.son('piqure', { v: v * (.25 + .75 * R.sursauts) }); this.choc = Math.max(this.choc, .45 * v); this.coup = .6 * v; }
  sursaut(v, n) { this.son(n, { v: v * (.25 + .75 * R.sursauts) }); this.son('sursaute', { v: .7 }); this.choc = Math.max(this.choc, v); this.coup = v; if (R.secousses) this.joueur.secoue = Math.max(this.joueur.secoue || 0, 1.3 * v * R.sursauts); }
  musique(n, v = .7) { if (!n) { this.mus?.stop(v); this.mus = null; return; } if (this.mus?.nom === n && !this.mus.mort) { this.mus.vol(v, .5); return; } this.mus?.stop(.4); this.mus = this.son(n, { v, boucle: true, bus: 'musique', debut: .001 }); }
  pas(a, s) { const n = SOLS[s] || 'pas_carrelage', v = { accroupi: .16, marche: .42, course: .8 }[a]; this.son(n, { v }); if (this.echo && a !== 'accroupi') { const F = this; this.fils.lance(function* () { yield .24; F.son(n, { p: F.dos(2.3), v: .7, r: .88 }); }); } }
  // les fonds : la forêt dehors, le vide dedans, le souffle et le cœur
  fond_() { const b = (n, bus = 'ambiance') => this.son(n, { v: 0, boucle: true, bus }); this.amb = { foret: b('foret_rouge'), ecole: b('couloir_vide'), souffle: b('halete', 'effets'), coeur: b('coeur_vite', 'effets') }; }
  majFond(dt) {
    const a = this.amb, J = this.joueur; this.muet_ = Math.max(0, (this.muet_ || 0) - dt); this.essouffle = lim(this.essouffle + dt * (J.vit > 3 ? .10 : this.essouffle > .3 ? -.055 : -.03)); if (!a) return; const d = this.zone === 'dehors', m = this.muet_ ? .12 : 1; a.foret.vol((d ? .75 : this.zone === 'hall' ? .10 : .02) * m, .4); a.ecole.vol(d ? 0 : .7 * m, .6); a.souffle.vol(this.danger || this.mort ? 0 : doux(this.essouffle, .12, 1) * .6, .3); a.coeur.vol(Math.max(this.coeurV, d ? this.k * .6 : 0) * .85, .3);
  }

  // ═════════ une image
  maj(dt) {
    const J = this.joueur, A = this.A, c = this.cam.position, f = this.e.faits; this.t += dt; this.e.temps += dt; this.zone = endroit(this.espace.piece(c.x, c.z, Math.max(c.y - 1, 0))); const la = this.zone === 'dehors';
    if (la) { this.s = A.pres(J.p.x, J.p.z).s; this.avance += ((this.s - this.sP) / Math.max(dt, 1e-3) - this.avance) * Math.min(1, dt * 2.5); this.sP = this.s; } this.elan = Math.max(0, this.elan - dt); this.sous = J.bas && this.dessous(); if (this.baisse && (!this.ent.tenu('courir') || this.franchi)) this.baisse = false; this.franchi = false; if (this.redresse && !this.sous) { this.redresse = false; J.bas = false; }
    if (!this.mort && !this.fini) { if (J.cache && this.t - this.tCache > 1.2) this.pousse(dt); if (f.lampe && !J.cache && this.ent.presse('lampe') && !this.fils.actif('allume') || ETAPES[this.e.etape].torche && !J.cache && this.ent.presse('lampe')) { this.torcheOn = !this.torcheOn; this.son('lampe_clic', { v: .6 }); } }
    // au premier élan, sans souris, les pieds suivent le sentier
    if (this.elan > 0 && la && Math.abs(this.ent.dx) < 1 && !J.fige) { const q = A.sur(Math.min(A.long, this.s + 5)); J.regarde({ x: q.x, y: c.y, z: q.z }, dt, 2.2); }
    this.fils.maj(dt); if (!this.veutReprise) J.maj(dt); this.penche(dt); this.nuque.set(c.x + Math.sin(J.lacet) * .4 - Math.cos(J.lacet) * .28, c.y, c.z + Math.cos(J.lacet) * .4 + Math.sin(J.lacet) * .28); A.majPortes(dt, q => this.gene(q)); A.maj(dt, this.cam); this.majYeux(dt); if (this.vague) this.majVague(dt);
    // l'écart reste entre deux bornes : jamais hors de vue, jamais mortel tant que l'on avance
    if (this.meute.mode === 'poursuite') this.meute.L.forEach((O, i) => { if (O.c?.role === 'dos') O.c.e = lim(O.c.e, this.avance > 1.5 || this.pitie > 1 ? 2.3 + i * .7 : 0, 7.6 + i * 1.8); }); this.meute.maj(dt); this.rode.maj(dt); this.yiero.maj(dt); this.poing.maj(dt); this.eleves.maj(dt); this.glitch.maj(dt); this.image(dt); this.inter.maj(this.cam, this.ent, dt, J.fige || !!J.cache || !!this.mort || this.i.noir > .6); const v = this.inter.tient?.c || this.inter.vise; this.hud.vise(v && v.actions().length ? v : null, this.inter.k); this.hud.majChoix(this.ent); this.hud.maj(dt, this.cam); this.majFond(dt); this.sons.maj(this.cam, this.zone, dt); if (this.test) this.hud.diag(this.diagnostic());
    // en tout dernier : ces deux-là relancent ou libèrent la scène
    if (this.veutFin) { this.veutFin = false; this.surFin?.(); } else if (this.veutReprise) { this.veutReprise = false; const r = this.reprend(); if (r) this.surSauve?.(structuredClone(r)); if (this.surCapture) this.surCapture(); else this.debut(r); }
  }
  // debout contre le tronc, l'écorce remplirait l'écran : le corps se penche en approchant, on voit le chemin dessous. Qui pousse une seconde s'accroupit tout seul.
  penche(dt) {
    const T = this.A.tronc.b, J = this.joueur; let k = 0; if (T.actif && !J.bas && this.zone === 'dehors' && !this.mort) { const x = J.p.x - T.c[0], z = J.p.z - T.c[2]; k = Math.abs(x * T.co - z * T.si) < T.h[0] ? 1 - doux(Math.abs(x * T.si + z * T.co) - T.h[2], .3, 1.35) : 0; } this.plonge += (k - this.plonge) * Math.min(1, dt * 7); if (this.plonge > .003) { this.cam.position.y -= .52 * this.plonge; this.cam.updateMatrixWorld(); }
    this.bute = k > .85 && !J.fige && this.ent.axe()[1] > .1 && J.vit < 1 ? this.bute + dt : 0; if (this.bute > .9) { this.bute = 0; J.bas = true; this.baisse = this.ent.tenu('courir'); if (R.accroupiBascule) this.redresse = true; }
  }
  // sous le tronc, impossible de se relever : la course n'y change rien
  dessous() { const b = this.A.tronc.b, J = this.joueur; if (!b.actif) return false; const x = J.p.x - b.c[0], z = J.p.z - b.c[2], lx = Math.abs(x * b.co - z * b.si) - b.h[0], lz = Math.abs(x * b.si + z * b.co) - b.h[2]; return Math.max(lx, lz) < J.r + .12; }
  gene(p) { const J = this.joueur; if (J.cache || p.nom?.startsWith('grille')) return false; const B = p.b, x = J.p.x - B.c[0], z = J.p.z - B.c[2], lx = x * B.co - z * B.si, lz = x * B.si + z * B.co, pris = Math.abs(J.p.y - p.y) < 1.2 && Math.hypot(Math.max(0, Math.abs(lx) - B.h[0]), Math.max(0, Math.abs(lz) - B.h[2])) < J.r - (p.cible > p.a ? .13 : .01); if (pris) { const c = p.cote(J.p) > 0 ? 1 : -1, n = p.vers; J.p.x += n.x * c * .02; J.p.z += n.z * c * .02; this.espace.degage(J); } return pris; }
  // les yeux dans l'écorce s'ouvrent à notre passage
  majYeux(dt) { if (this.zone !== 'dehors') return; for (const y of this.A.yeux) { const d = y.s - this.s, b = this.e.temps > 1 && !this.clos && d > -1 && d < 13 && this.s > 8 && !(this.joueur.p.z < 70 && this.joueur.p.z > 44) ? 1 : 0; y.k += lim(b - y.k, -dt * (this.clos ? 14 : 3), dt * 5); } }
  // la nuit avance dans le couloir et mange les lampes
  majVague(dt) { const W = this.vague, J = this.joueur, u = abscisse(J.p), g = u - W.u, M = this.meute; W.t += dt; if (!W.arret) W.u += dt * W.v * (W.t < 2.4 ? .5 : g > 10 ? 1.4 : 1); this.A.neons.forEach(n => { if (n.k > .2 && abscisse(n.p) < W.u + 1.2 && !n.mange) { n.mange = true; n.meurt(); this.son('neon_meurt', { p: n.p, v: 1.1, portee: 34 }); } else if (n.k < .1) n.mange = false; }); const [x, z] = surChemin(lim(W.u, 0, LONG)); this.vagueP.set(x, 1.7, z); M.L.slice(0, 4).forEach((O, i) => { if (O.nomMode === 'poursuit') O.m.ecart = Math.max(1.3, g - 1 + i * 1.1); }); if (!this.fini && !W.arret && g < .9) this.meurt('ombre', M.plusPres); this.kBut = .35 + .5 * lim(1 - g / 9); }
  image(dt) {
    const A = this.A, I = this.i, c = this.cam, J = this.joueur, d = this.zone === 'dehors'; if (d && !this.mort) { const O = this.meute.mode && this.meute.mode !== 'cercle' ? this.meute.plusPres : null; this.kBut = O ? lim(1 - (O.distance - 1.2) / 7) : 0; }
    this.k += (this.kBut - this.k) * Math.min(1, dt * (this.kBut > this.k ? 2.5 : 1)); this.choc = Math.max(0, this.choc - dt * 1.6); this.coup = Math.max(0, this.coup - dt * 2.4); const f = d ? 1.25 : this.zone === 'hall' ? .95 : 1.10; this.fond += (f - this.fond) * Math.min(1, dt * 1.2); A.fond = this.fond; A.pieces();
    this.hud.viseur.style.visibility = I.noir > .5 || this.neige.visible || J.cache || this.fini ? 'hidden' : ''; I.vignette = STYLE.vignette + .42 * this.k + .3 * this.choc; I.noir += (this.noir - I.noir) * Math.min(1, dt * this.vNoir); if (this.noir < .5 && I.noir < .004) I.noir = 0; this.rendu.u.grain.value = 1 + 1.1 * this.k + this.choc; const g = this.glitch.k > .5 && !this.mort ? lim(1 - J.p.distanceTo(this.glitch.p) / 6) * .16 : 0; I.accroc = R.clignote ? Math.max(g, this.choc * .22) : 0; if (I.accroc < .02) I.accroc = 0;
    if (!this.mort) { const z = 1 - (R.secousses ? .10 : .03) * this.coup + (d && J.allure === 'course' && J.vit > 3 ? .05 : 0) - (J.cache ? .10 * this.k : 0) - this.serreVue; J.focale = (J.focale ?? 1) + (z - (J.focale ?? 1)) * Math.min(1, dt * 9); }
    // la lampe à la main : elle suit le regard avec un peu de retard
    const T = this.torche, on = this.torcheOn && !J.cache; T.allumee = on && T.niveau > .01; this.balance ||= new V(0, 0, -1); const q = this.tq ||= new V(); q.set(-.03, .03, -1).normalize().applyQuaternion(c.quaternion); this.balance.lerp(q, Math.min(1, dt * 13)).normalize(); T.d.copy(this.balance); T.p.set(.16, -.15, -.2).applyQuaternion(c.quaternion).add(c.position); const mu = on ? this.espace.rayon(c.position, this.balance, 3, 'corps')?.d ?? 3 : 3; this.pres_ = (this.pres_ ?? 1) + (Math.max(.11, (mu / 3) ** 1.35) - (this.pres_ ?? 1)) * Math.min(1, dt * 8); T.force = 3.4 * this.pres_ * (R.clignote && this.k > .75 && Math.sin(this.t * 41) * Math.sin(this.t * 13.7) > .7 ? .55 : 1); this.lampeMain.position.y = -.215 + Math.abs(Math.sin(J.bob * .5)) * .008; this.lampeMain.visible = this.lampeMain.visible && !J.cache;
    if (this.neige.visible) { const u = this.neige.material.uniforms; u.uT.value = R.clignote ? Math.floor(this.t * 20) : 1; }
  }
  diagnostic() { const J = this.joueur, O = this.meute.plusPres; return `étape ${this.e.etape} · objectif ${this.e.objectif || '—'} · ${this.e.temps.toFixed(0)} s · ${this.zone} (${J.p.x.toFixed(1)}, ${J.p.z.toFixed(1)}) s ${this.s.toFixed(0)}\nombre la plus proche ${O ? O.distance.toFixed(1) + ' ' + O.nomMode : '—'} · avance ${this.avance.toFixed(1)} · morts ${this.e.faits.morts} · réplique ${this.D.ligne?.id || '—'}${this.vague ? ' · vague ' + (abscisse(J.p) - this.vague.u).toFixed(1) : ''}\nfils ${[...this.fils.L.keys()].join(' ')}\n${this.rendu.tris} tri · ${this.rendu.appels} appels · ${this.ips || 0} i/s`; }
  libere() {
    this.fils.vide(); this.D.arrete(); this.D.ote(); this.sons.vide(.2); this.sons.acou = null; this.sons.ecoute = 0; this.main.removeFromParent(); this.cam.removeFromParent(); for (const x of [this.meute, this.rode, this.yiero, this.poing, this.eleves, this.glitch]) x.libere(); this.neige.geometry.dispose(); this.neige.material.dispose(); this.lampeMain.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } }); this.A.libere(); this.lum.libere(); this.hud.vide(); this.hud.viseur.style.visibility = ''; this.hud.diag(null); this.hud.montre(false); partage.uVent.value = .25; partage.uNuit.value = 1; partage.uMouil.value = 0; this.rendu.u.grain.value = 1;
  }
}
// les commandes telles que le joueur les reçoit : un élan forcé au début, pas moyen de se relever sous un tronc, et s'accroupir l'emporte sur la touche « courir » restée enfoncée
const commandes = (ent, F) => { const P = Object.create(ent); P.tenu = a => a === 'courir' ? !F.sous && !F.baisse && (F.elan > 0 || ent.tenu(a)) : a === 'accroupi' ? F.sous || ent.tenu(a) : ent.tenu(a); P.presse = a => { if (a === 'accroupi' && !F.sous && ent.presse(a)) { F.baisse = !F.joueur.bas && ent.tenu('courir'); return true; } if (a !== 'accroupi' || !F.sous) return ent.presse(a); if (ent.presse(a)) F.redresse = !F.redresse; return false; }; P.axe = () => { const [x, z] = ent.axe(); return F.elan > 0 && !F.mort ? [x * .4, 1] : [x, z]; }; return P; };
// la lampe dans la main droite, dessinée devant le décor : un manche strié, une tête évasée, vue de dos
function tenue() {
  const f = new Forme(), n = 18; f.cyl([0, 0, .20], [0, 0, -.05], .019, .019, 'plastique', '#26242b', { n }); for (let i = 0; i < 7; i++) f.cyl([0, 0, .15 - i * .024], [0, 0, .140 - i * .024], .0212, .0212, 'cuir', '#131217', { n }); f.cyl([0, 0, -.05], [0, 0, -.115], .021, .043, 'metal', '#3d3b44', { n }); f.cyl([0, 0, -.115], [0, 0, -.150], .045, .045, 'metal', '#4b4853', { n }); f.cyl([0, 0, -.150], [0, 0, -.160], .049, .049, 'metal', '#2e2c34', { n }); f.boite([0, .021, -.012], [.012, .007, .026], 'plastique', '#8c161b', { b: .003 });
  const m = f.mesh(papier({ teinte: '#5a565f' })), o = new THREE.Group(); m.material.u.uDevant.value = 1; m.userData.sansOmbre = 1; o.add(m); o.position.set(.225, -.215, -.40); o.rotation.set(.13, .13, 0); o.visible = false; return o;
}
// quatre paires d'yeux derrière les carreaux de l'entrée
function regards() { const g = new THREE.Group(), m = papier({ emis: 4, garde: 1 }); for (const [x, y, e, r] of [[.75, 2.32, .040, .0135], [-.75, 1.98, .036, .012], [1.12, 1.90, .036, .012], [-1.12, 2.42, .040, .013], [.38, 1.56, .072, .024]]) { const f = new Forme(); for (const s of [-1, 1]) f.boule([s * e, s * .004, 0], [r, r * 1.15, .003], 'uni', '#ff2418', { lueur: 1, n: 10 }); const o = f.mesh(m); o.position.set(x, y, -.046); o.userData.sansOmbre = 1; o.visible = false; g.add(o); } return g; }
// l'écran de neige : du papier blanc et noir haché très fin, devant tout le reste
function neige() {
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, transparent: true, blending: THREE.NoBlending, uniforms: { uT: { value: 0 }, uV: { value: 1 } }, vertexShader: 'out vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `precision highp float; in vec2 v; uniform float uT, uV; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn;
float h(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void main(){ vec2 c = floor(v * vec2(420., 250.)); float l = floor(v.y * 250.), a = h(c + uT * 7.3), b = h(vec2(floor(v.x * 60. + h(vec2(l, uT)) * 60.), l) + uT * 3.1), g = step(.62, a) * .10 + step(.93, b) * .16; g *= .45 + .55 * h(vec2(floor(v.y * 9. + uT * .21), 3.)); vec2 q = v - .5; g *= 1. - .9 * dot(q, q) * 2.; s = vec4(vec3(g) * uV, 1.); sn = vec4(0., 0., 1., -60.); }` }), n = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); n.frustumCulled = false; n.renderOrder = 999; n.visible = false; n.userData.sansOmbre = 1; return n;
}
