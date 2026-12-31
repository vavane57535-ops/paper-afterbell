// CASSETTE 02, « La dernière danse ». Cette classe assemble la scène, garde l'état et distribue le temps. Aucune histoire ici.
// Chaque morceau vit dans son fichier et reçoit F, qui est cette scène. Personne n'importe le module d'un autre : on passe par F.
// Ordre et règles : voir MODULES ci-dessous. Les essais peuvent remplacer un morceau par un neutre (test/neutres_bal.mjs).
import * as THREE from 'three';
import { Acoustique } from '../../noyau/acoustique.js';
import { Interactions } from '../../noyau/interaction.js';
import { Joueur, ALLURES } from '../../noyau/joueur.js';
import { Fils, Uniques } from '../../noyau/fils.js';
import { Dialogue } from '../../noyau/dialogue.js';
import { installe as installeBabil } from '../../noyau/babil.js';
import { partage } from '../../noyau/papier.js';
import { commun } from '../../noyau/lumiere.js';
import { IMAGE } from '../../noyau/rendu.js';
import { reglages as R, nomTouche } from '../../noyau/reglages.js';
import { PIECES, OUVERTURES } from '../ecole/index.js';
import * as textes from './textes.js';
import { valeurs, NOMS_PORTES } from './valeurs.js';
import { cadences } from './cadences.js';
import { Decor } from './decor.js';
import { Casse } from './casse.js';
import { Issues } from './issues.js';
import { Lampions } from './lampions.js';
import { Gestes } from './gestes.js';
import { Porter } from './porter.js';
import { Cachettes } from './cachettes.js';
import { Objets } from './objets.js';
import { Bras } from './bras.js';
import { Manches } from './manches.js';
import { Alice } from './alice.js';
import { Pics } from './pics.js';
import { Morts } from './morts.js';
import { Allies } from './allies.js';
import { Fen } from './fen.js';
import { Figurants } from './figurants.js';
import { Peur } from './peur.js';
import { Histoire } from './histoire.js';
const V = THREE.Vector3, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, fini = (x, d = 0) => Number.isFinite(x) ? x : d;
const STYLE = { expo: 3.2, encre: .22, vignette: .42, bande: .5, cv: 1, hache: 0, halo: .6, seuil: 1.4, sature: 1.04 };
// la nuit (F.nuit = 1) : part de lumière de fond retirée, lueur autour du joueur, ouverture de l'image dans chaque pièce
const NUIT = { fond: .62, lueur: { alice: 3.2, couloir_alice: 2.6, coulisses: 3.2, musique: 2.6, gym: 1.9, infirmerie: .9, autre: 1.7 }, expo: { alice: 2.1, couloir_alice: 1.9, coulisses: 1.9, musique: 1.8, gym: 1.4, infirmerie: 1.1, autre: 1.35 } };
const BUTOIRS = { gym_coulisses: 1.25, toilettes: 1.2 }; // des battants qui, grands ouverts, enfermeraient le joueur contre un meuble

export const VERSION = 2;
export const ETAPES = ['fenetre', 'couloir', 'bal', 'princesse', 'manche1', 'usayuko', 'viande', 'chaine', 'plan', 'collier', 'fuite', 'duel'];
export const etatNeuf = () => ({
  v: VERSION, etape: 'fenetre', echecs: 0, temps: 0, joueur: { x: 16.6, y: 0, z: -8.2, l: Math.PI + .35, t: 0 },
  objets: { appareil: false, trousse: false, scalpel: false, cle: false, chaine: false }, vie: { blesse: 0, bandages: null, grace: false },
  alice: { colere: 0, plancher: 0, flashs: [], derniere: null }, manches: { n: 0, morts: 0 },
  allies: {}, eleves: [4, 4, 4], fen: { bandage: false, brique: false },
  monde: { portes: {}, cassees: [], cachettes: [], chaises: {}, disques: {}, corps: false, issues: 0 },
  faits: {}, indices: {}, uniques: [], sursauts: [], journal: [],
});
export const compatible = s => !!s && s.v === VERSION;

// Les morceaux, dans l'ordre où ils se montent : [clé dans F, classe]. Casse, Issues et Lampions sont des parties du décor : leurs fonctions se retrouvent sur F.D.
export const MODULES = [
  ['D', Decor], ['casse', Casse], ['issues', Issues], ['lampions', Lampions], ['gestes', Gestes], ['porter', Porter], ['cachettes', Cachettes], ['objets', Objets], ['bras', Bras],
  ['manches', Manches], ['alice', Alice], ['pics', Pics], ['morts', Morts], ['allies', Allies], ['fen', Fen], ['figurants', Figurants], ['peur', Peur], ['histoire', Histoire],
];
const PARTIES = ['casse', 'issues', 'lampions'], CLES = MODULES.map(m => m[0]);
// ordre d'un pas de temps ; ce qui n'est pas là est appelé à sa place dans maj()
const AVANT = ['gestes', 'porter', 'cachettes', 'objets', 'manches', 'alice', 'pics', 'morts', 'allies', 'fen', 'figurants', 'histoire'];
const noms = o => { const L = new Set(Object.keys(o)); for (let p = Object.getPrototypeOf(o); p && p !== Object.prototype; p = Object.getPrototypeOf(p)) for (const k of Object.getOwnPropertyNames(p)) L.add(k); return [...L].filter(k => k !== 'constructor' && k !== 'F' && !k.startsWith('_')); };
// F.D parle aussi pour ses parties : chaque fonction d'« autre » que « vrai » n'a pas se retrouve sur lui
function complete(vrai, autre, sauf) {
  for (const k of noms(autre)) { if (k in vrai || sauf.includes(k)) continue; Object.defineProperty(vrai, k, { configurable: true, enumerable: false, get: () => typeof autre[k] === 'function' ? (...a) => autre[k](...a) : autre[k], set: v => { autre[k] = v; } }); }
}
const VIE = ['monte', 'regle', 'applique', 'prend', 'maj', 'libere'];

export class Bal {
  constructor(ctx) {
    Object.assign(this, ctx); this.lum = this.rendu.nouvLum(); this.scene = new THREE.Scene(); this.t = 0; this.main = new THREE.Group(); this.cam.add(this.main); this.scene.add(this.cam); this.ETAPES = ETAPES; this.reglages = R;
    this.V = valeurs(R.mode); this.TEXTES = textes; this.fils = new Fils(); this.uni = new Uniques(); this.i = { ...IMAGE, ...STYLE, noir: 1 }; this.i0 = { ...this.i }; this.e = etatNeuf();
    this.evts = new Map(); this.verrous = new Map(); this.solides = new Set(); this.traces = []; this.bruitsAbsents = new Set(); this.reinit();
  }
  // ce qui repart de zéro à chaque reprise
  reinit() { Object.assign(this, { noir: 1, nuit: 0, vue: null, vueMain: false, limite: null, expoP: 1, expoN: 1, expoL: 1, mourant: null, fini: null, rec: '▶', regardP: null, glisse: null, calme: 0, invincible: 0, sauf: 0, dernierBruit: null }); this.verrous.clear(); }

  // ── chargement : le décor, puis tous les morceaux, puis tout ce qui doit être prêt avant la première image
  async charge() {
    this.cadences = cadences(R.mode);
    for (const k of ['D', ...PARTIES]) await this.pose(k); this.assembleD(); const D = this.D, B = this.B = D.B; this.espace = D.espace;
    this.voisines = {}; for (const k in B.voisines) this.voisines[k] = [...new Set(B.voisines[k].filter(v => v.t.type !== 'fenetre').map(v => v.vers))]; this.inter = new Interactions(this.espace); const J = this.joueur = new Joueur(this.cam, this.espace, this.ent); J.surPas = (a, s) => this.pas(a, s); this.acoustique();
    this.X = new Dialogue(this, this.TEXTES.REPLIQUES, { nomme: r => r.q }); this.X.moi = { v: 'elly', q: 'Elly' };
    // on lit, ou on écoute, jamais les deux : une feuille en main fait taire la réplique, qui reprend à son début une fois la feuille reposée
    { const X = this.X, dis = X.dis.bind(X), lu = () => !!this.hud.lecture || !!this.hud.carnetOuvert; X.dis = function* (id, o = {}) { for (;;) { yield () => !lu(); let coupe = false; const q = yield* dis(id, { ...o, tant: () => { if (lu()) { coupe = true; return false; } return !o.tant || o.tant(); } }); if (!coupe) return q; } }; }
    // tout est de plain-pied : accroupi, l'école cherche la pièce sous le sol et se croit dehors
    { const E = this.espace, piece = E.piece.bind(E); E.piece = (x, z, y) => piece(x, z, y === undefined ? y : Math.max(0, y)); } for (const [n, a] of Object.entries(BUTOIRS)) if (B.portes[n]) B.portes[n].max = a;
    this.nuitLisible(); const L = CLES.filter(k => k !== 'D' && !PARTIES.includes(k)); for (const k of L) this[k] = this.cree(k); await Promise.all(L.map(k => this[k].monte()));
    D.facettes?.(); this.scene.userData.chauffe = true; // la première image fait passer tout ce que contient la scène, même caché : programmes, sommets et textures prêts
    if (this.sons.ctx) { installeBabil(this.sons); const S = new Set(SONS); for (const [, C] of MODULES) for (const n of C.SONS || []) S.add(n); await this.sons.precharge([...S].filter(n => this.sons.table[n])); }
  }
  cree(k) { const C = globalThis.NEUTRES?.[k] || MODULES.find(m => m[0] === k)[1]; return new C(this); }
  async pose(k) { if (k === 'D') { this.D = this.cree('D'); await this.D.monte(); this.espace = this.D.espace; this.B = this.D.B; return; } (this.parties ||= {})[k] = this.cree(k); await this.parties[k].monte(); }
  assembleD() { for (const k in this.parties) complete(this.D, this.parties[k], VIE); }
  *tous(ordre = CLES) { for (const k of ordre) { const m = PARTIES.includes(k) ? this.parties?.[k] : this[k]; if (m) yield m; } }

  acoustique() {
    const Z = { dehors: { t: 14, dur: 0 }, cour: { t: 14, dur: 0 }, patio: { t: 10, dur: .3 }, toits: { t: 14, dur: 0 } }; for (const k in PIECES) { const b = PIECES[k].b; Z[k] = { t: Math.min(13, Math.sqrt((b[2] - b[0]) * (b[3] - b[1])) * .8), dur: { gym: .95, hall: .85, alice: .35, biblio: .35, musique: .45, coulisses: .5 }[k] ?? .75 }; }
    const P = OUVERTURES.map(t => { const p = this.B.portes[t.id], q = { a: t.a, b: t.b, x: t.axe === 'x' ? t.pos : t.c, z: t.axe === 'x' ? t.c : t.pos, y: t.y + 1.2 }, libre = { g: .9, lp: 11000 }, vitre = { g: .4, lp: 1900 }; q.passe = p ? () => { if (p.casse) return libre; const k = Math.min(1, Math.max(p.a, p.autre?.a || 0) / .9); return { g: .36 + .6 * k, lp: 900 + 13000 * k * k }; } : t.type === 'fenetre' ? () => vitre : () => libre; return q; });
    this.acou = this.sons.acou = new Acoustique(this.espace, { zones: Z, passages: P });
  }

  // ── événements : F.ecoute(nom, f) rend de quoi se désabonner ; F.dit(nom, données) prévient tout le monde. L'erreur d'un abonné n'empêche pas les autres.
  ecoute(nom, f) { let S = this.evts.get(nom); if (!S) this.evts.set(nom, S = new Set()); S.add(f); return () => S.delete(f); }
  dit(nom, d = {}) { if (this.raz) return; if (nom !== 'nombre') this.journal('·' + nom, d); this.surEvt(nom, d); for (const f of [...(this.evts.get(nom) || [])]) try { f(d); } catch (e) { console.error(`événement ${nom} :`, e); } }
  // ce que la scène fait elle-même, avant les autres
  surEvt(nom, d) {
    if (nom === 'etape') { this.e.etape = d.nom; if (!this.enPlace) { this.e.echecs = 0; this.aSauver = true; } } if (nom === 'cle' || nom === 'allie' && d.etat === 'refuge') this.aSauver = true;
    if (nom === 'mort') this.meurt(d); if (nom === 'fin' && !this.fini) { this.fini = d.id; this.rec = '■'; this.surFin?.(d.id); }
  }
  // journal d'essai : [seconde, quoi, données], les 3000 dernières lignes
  journal(quoi, d) { const l = [+this.t.toFixed(2), quoi, d === undefined ? null : d]; this.traces.push(l); if (this.traces.length > 3000) this.traces.splice(0, 500); this.surJournal?.(l); }

  // ── vie, sursauts, commandes
  // un coup. Faux si le joueur n'y survit pas : c'est à l'appelant de faire F.tue. dir : direction où l'on est repoussé (facultatif), m : mètres
  blesse(cause, dir, m = 1) {
    const v = this.e.vie; if (this.mourant || this.fini) return true; if (this.t < this.invincible) return true; if (v.blesse + 1 >= this.V.vies) return false; v.blesse++; this.calme = 0; this.invincible = this.t + .8; if (dir) this.repousse(dir, m); this.secousse(this.joueur.p, 1); this.peur.choc = 1; this.journal('blessé', { cause, coups: v.blesse }); this.dit('blesse', { cause }); return true;
  }
  soigne(n = 9) { const v = this.e.vie; if (!v.blesse) return false; v.blesse = Math.max(0, v.blesse - n); this.dit('soin', {}); return true; }
  // la première faute mortelle de la partie : vrai une seule fois ; blesse, repousse de deux mètres
  grace(cause, dir) {
    const v = this.e.vie; if (v.grace || this.mourant || this.fini) return false; v.grace = true; v.blesse = Math.max(1, Math.min(this.V.vies - 1, v.blesse)); this.calme = 0; this.invincible = this.sauf = this.t + this.V.grace.avance; const J = this.joueur, a = this.alice.p, d = dir || new V(J.p.x - a.x, 0, J.p.z - a.z);
    if (Math.hypot(d.x, d.z) < .01) d.set(Math.sin(J.lacet), 0, Math.cos(J.lacet)); this.porter.lache('grace'); this.cachettes.sort(true); this.repousse(d, this.V.grace.recule); this.secousse(J.p, 1); this.peur.choc = 1; this.dit('grace', { cause }); return true;
  }
  repousse(dir, m = 1, s = .28) { const l = Math.hypot(dir.x, dir.z); if (l < .001) return; this.glisse = { x: dir.x / l * m / s, z: dir.z / l * m / s, t: s }; }
  // seul chemin vers une mort. quoi : M1 à M5 ; o : { cause }. A joue la scène, puis fait F.dit('mort', { quoi, cause })
  tue(quoi, o = {}) {
    if (this.mourant || this.fini || this.noMort || this.t < this.sauf) return false; const p = this.joueur.p; this.mourant = { quoi, cause: o.cause || '', x: p.x, z: p.z, t: 0, porte: this.porter.qui || this.porter.perdu() }; this.journal('tué', { quoi, cause: o.cause }); this.commandes(false, false, 'mort'); this.X.arrete(); this.hud.souffle(null); this.porter.lache('mort'); this.morts.joue(quoi, o); return true;
  }
  meurt(d) { const m = this.mourant ||= { quoi: d.quoi, cause: d.cause || '', x: this.joueur.p.x, z: this.joueur.p.z }; if (m.dit) return; m.dit = true; this.e.echecs++; this.e.faits.captures = (this.e.faits.captures || 0) + 1; this.noir = this.i.noir = 1; this.sons.vide(.12); this.reprendDans = .45; }
  // vrai si ce sursaut peut se jouer : trois au plus par partie, jamais deux fois le même, même après une mort
  surprise(id) { const L = this.e.sursauts; if (L.includes(id) || L.length >= this.V.surprises) return false; L.push(id); this.journal('sursaut', { id }); return true; }
  // coupe ou rend les commandes. Chaque appelant a son verrou (qui) : le joueur ne bouge que lorsque plus personne ne le tient. regard : la tête reste libre.
  commandes(oui, regard = true, qui = 'scene') { if (oui) this.verrous.delete(qui); else this.verrous.set(qui, !!regard); const J = this.joueur; J.fige = this.verrous.size > 0; J.yeux = J.fige && [...this.verrous.values()].every(Boolean); }
  get tenu() { return this.verrous.size > 0; }
  // vrai si le joueur peut agir : ni tenu, ni en train de lire, ni caché, ni mourant
  get libre() { return !this.tenu && !this.mourant && !this.fini && !this.hud.lecture && !this.hud.carnetOuvert && !this.joueur.cache && this.noir < .5; }
  // attire doucement le regard vers p pendant s secondes ; le joueur garde la souris
  regardeVers(p, s = 1.2, force = 3) { this.regardP = p ? { p, t: s, k: force } : null; }
  // ce que les autres lisent du joueur
  get joueurEtat() { const J = this.joueur, v = this.e.vie, o = this.etatJ ||= { vuEntrer: false }; o.blesse = v.blesse > 0; o.coups = v.blesse; o.allure = J.vit > .25 ? J.allure : 'immobile'; o.accroupi = !!J.bas; o.ombre = !(J.bas && this.nuit > .5 && !this.D.lampionPres(J.p)); return o; }
  // un corps que l'on ne traverse pas : { p, r, si() } ; rend de quoi l'enlever
  solide(o) { this.solides.add(o); return () => this.solides.delete(o); }

  // ── état
  prend() {
    const e = this.e, J = this.joueur, n = x => +fini(x).toFixed(2), p = J.cache ? J.cache.sortie : J.p; e.v = VERSION; e.uniques = this.uni.liste(); e.joueur = { x: n(p.x), y: 0, z: n(p.z), l: n(J.lacet), t: n(J.tangage) }; e.journal = this.X.journal.slice(); for (const m of this.tous()) m.prend(e); return structuredClone(e);
  }
  applique(s) {
    this.raz = true; this.fils.vide(); this.X.conv = null; this.X.ote(); this.raz = false; const n = etatNeuf(), c = structuredClone(s), e = this.e = { ...n, ...c }; for (const k of ['objets', 'vie', 'alice', 'manches', 'fen', 'monde']) e[k] = { ...n[k], ...c[k] }; e.vie.bandages ??= this.V.bandages;
    this.reinit(); this.hud.vide(); this.X.journal = e.journal.slice(); this.inter.lache(); this.uni = new Uniques(e.uniques); const J = this.joueur; Object.assign(J, { cache: null, fige: false, yeux: false, bas: false, lent: false, zoom: false, secoue: 0, focale: 1 });
    this.enPlace = true; for (const m of this.tous(['D', ...PARTIES])) m.applique(e); const E = this.espace, i = E.case(e.joueur.x, e.joueur.z, 0, 8, 1), q = i >= 0 ? E.point(i) : e.joueur, loin = Math.hypot(q.x - e.joueur.x, q.z - e.joueur.z) > .3; J.place(loin ? q.x : e.joueur.x, loin ? q.z : e.joueur.z, e.joueur.l, e.joueur.t, 0); J.oeil = 1.6; J.maj(0); this.zoneCam = this.zone = E.piece(J.p.x, J.p.z, 0);
    try { for (const m of this.tous(CLES.filter(k => k !== 'D' && !PARTIES.includes(k)))) m.applique(e); } finally { this.enPlace = false; } delete e.mort; this.lum.liste.forEach(l => l.salit());
  }
  get titre() { return 'LA DERNIÈRE DANSE'; }
  /* Après une mort (appelé par main.js) : on repart de l'état présent, pas de l'ancienne sauvegarde, donc rien de ce qui est acquis ne se perd. Seule la place du joueur change.
     e.mort = { quoi, cause, x, z (lieu de la chute), porte (qui l'on portait), compte } n'existe que pendant applique(e) : c'est à cela qu'un morceau reconnaît une reprise après la mort. */
  reprend() { const m = this.mourant || {}, e = this.prend(), q = this.histoire.reprise() || {}; e.joueur = { x: q.x ?? 16, y: 0, z: q.z ?? -12.4, l: q.l ?? 0, t: 0 }; if (e.vie) e.vie = { ...e.vie, blesse: 0 }; /* on repart sur ses deux jambes : sinon le premier coup tue encore */ e.mort = { quoi: m.quoi || '', cause: m.cause || '', x: m.x ?? e.joueur.x, z: m.z ?? e.joueur.z, porte: m.porte || null, compte: q.compte ?? 0 }; this.conseil = this.TEXTES.CONSEILS[m.cause] || null; return e; }
  debut(s) {
    const ok = compatible(s); if (!s || !ok || !this.regle_ || this.V.mode !== R.mode) { this.V = valeurs(R.mode); this.cadences = cadences(R.mode); for (const m of this.tous()) m.regle(R.mode); this.regle_ = true; } this.applique(ok ? s : etatNeuf()); this.fond(); this.i.noir = 1; this.i.accroc = 0; this.hud.montre(true); this.reprendDans = 0; this.aSauver = true;
    if (!this.fils.actif('noir')) this.fils.lance((function* (F) { yield .35; F.noir = 0; })(this), 'noir'); if (s && !ok) this.annonce('La cassette a changé : elle repart du début.', 9); if (this.conseil) { this.annonce(this.conseil, 8); this.conseil = null; }
  }
  sauve() { if (this.raz || this.enPlace || this.mourant || this.fini) return false; this.aSauver = false; this.surSauve?.(this.prend()); return true; }

  // ── sons, textes, carnet
  // F.son(id, p, { v, portee, boucle… }) ou F.son(id, { p, v… }). Un son qui n'existe pas encore s'écrit au journal et ne casse rien.
  son(id, p, o) {
    const q = p && p.x !== undefined ? { ...o, p } : { ...p, ...o }; if (!this.sons.table[id]) { if (!this.bruitsAbsents.has(id)) { this.bruitsAbsents.add(id); this.journal('son absent', { id }); } return { nom: id, p: q.p || null, v: q.v ?? 1, mort: true, stop() { }, vol() { } }; } return this.sons.joue(id, q);
  }
  // un bruit que l'on peut entendre à r mètres. src : 'joueur', 'allie', 'monde'
  bruit(p, r, quoi = 'un bruit', src = 'joueur') { this.dernierBruit = { quoi, r, src, t: this.t, x: p.x, z: p.z }; if (!this.enPlace) this.alice.entend(p, r, quoi, src); }
  legende(t, p, d) { this.hud.legende(t, p, d); }
  annonce(t, d) { this.hud.annonce(this.texte(t), d); this.sousObjectif(); }
  // le message passe toujours SOUS l'objectif, même quand celui-ci tient sur deux lignes
  sousObjectif() { const H = this.hud, o = H.objE, i = H.info; if (!o || !i) return; const b = o.offsetHeight ? o.offsetTop + o.offsetHeight + 10 : 0, h = H.r.clientHeight || 1; i.style.top = b > h * .19 ? b + 'px' : ''; }
  // remplace {agir}, {courir}, {accroupi}, {objet}, {lampe}, {carnet} par le nom de la touche
  texte(t) { return t.replace(/\{(\w+)\}/g, (m, k) => R.touches[k] ? nomTouche(k) : m); }
  indice(k) { const I = this.TEXTES.INDICES; if (this.e.indices[k] || !I[k]) return; this.e.indices[k] = true; this.surIndice?.(k); if (this.uni.fois('carnet')) this.annonce('Carnet : {carnet}.', 3); }
  // une feuille en main : { recto : toile, texte }
  lit(o) { this.hud.lit(o); this.commandes(false, false, 'lecture'); this.lisait = 0; }
  repose() { this.hud.lit(null); this.commandes(true, true, 'lecture'); this.son('papier', { v: .4 }); this.dit('lu', {}); }
  carnet() {
    const e = this.e, T = this.TEXTES, H = this.histoire, MOT = { porte: 'avec moi', suit: 'avec moi', refuge: 'à l’infirmerie', scene: 'devant la scène', perdu: '…', sorti: 'dehors' };
    const amis = this.allies.liste.map(a => { const z = this.espace.piece(a.p.x, a.p.z, 0); return `${a.nom.toUpperCase()} : ${MOT[a.etat] || (z === 'coulisses' ? 'aux coulisses' : z === 'gym' ? 'devant la scène' : 'dehors')}`; });
    this.hud.carnet({ titre: 'Le bal', objectif: T.OBJECTIFS[H.objectif] || '', pages: [{ t: 'Qui manque ?', l: ETAPES.indexOf(e.etape) >= 5 ? amis : [] }, { t: 'Ce que je sais', l: Object.keys(e.indices).map(k => T.INDICES[k]).filter(Boolean) }, { t: 'Ce qu’on m’a dit', l: this.X.journal.slice(-5).map(x => `${x.q} : « ${x.t} »`) }].filter(p => p.l.length) });
  }
  anime(d, f) { let t = 0; this.fils.lance((function* () { yield dt => { t = Math.min(d, t + dt); const k = t / d; f(k * k * (3 - 2 * k)); return t >= d; }; })(), 'anime' + (this.nAnime = (this.nAnime || 0) + 1)); }
  secousse(p, k = 1) { if (!R.secousses) return; const J = this.joueur, d = Math.hypot(J.p.x - p.x, J.p.z - p.z); J.secoue = Math.max(J.secoue || 0, k * Math.max(0, 1 - d / 13)); }
  pas(al, sol) { const v = { accroupi: .16, marche: .38, course: .8 }[al]; const q = this.porter.qui, m = this.porter.main; this.son(SOLS[sol] || (['dehors', 'cour', 'patio'].includes(this.zone) ? 'pas_herbe' : 'pas_carrelage'), { v: q ? v * 1.25 : v, r: q ? .9 : 1 }); this.bruit(this.joueur.p, q ? this.V.bruit[q] ?? this.V.bruit[al] : m ? this.V.bruit[m] ?? this.V.bruit[al] : this.V.bruit[al], q ? 'des pas lourds' : 'des pas', 'joueur'); }

  // ── portes, pour tout le monde : les deux battants d'une porte double bougent ensemble. qui : 'joueur', 'alice', 'allie', null (sans bruit entendu)
  ouvrePorte(id, qui = null, vit = 2.2, a) { const p = this.D.portes.get(id); if (!p || p.casse || p.bloquee) return false; for (const q of [p, p.autre]) if (q) { q.ouvre(vit, a ?? q.max); q.remue(); } const c = p.milieu().setY(1.1); this.son('porte_ouvre', c, { v: .7 }); if (qui === 'joueur') this.bruit(c, this.V.bruit.porte, 'une porte'); this.dit('ouvre', { id, qui }); return true; }
  fermePorte(id, fort = false, qui = null) { const p = this.D.portes.get(id); if (!p || p.casse) return false; for (const q of [p, p.autre]) if (q) { q.ferme(fort ? Math.max(6, q.a / this.V.claque.ferme) : 1.7); q.fort = fort; q.qui = qui; } return true; }
  porteFermee(p) { const c = p.milieu().setY(1.1); this.son(p.fort ? 'porte_claque' : 'porte_ferme', c, { v: p.fort ? 1 : .5 }); if (p.qui === 'joueur') this.bruit(c, p.fort ? this.V.bruit.claque : this.V.bruit.porte, p.fort ? 'une porte claquée' : 'une porte'); this.dit('ferme', { id: p.ouv.id, qui: p.qui, fort: !!p.fort }); p.fort = false; p.qui = null; }
  majPortes(dt) { for (const n in this.B.portes) { const p = this.B.portes[n]; if (p.casse) continue; const r = p.maj(dt, q => this.gene(q)); if (r) { this.lum.bouge(p.milieu(this.tmp1 ||= new V()), 1.1); if (r === 'ferme' && !n.endsWith('_b')) this.porteFermee(p); } } }
  // une porte pousse doucement le joueur, sans jamais se refermer sur lui
  gene(p) { const J = this.joueur; if (J.cache) return false; const x = J.p.x - p.b.c[0], z = J.p.z - p.b.c[2], lx = x * p.b.co - z * p.b.si, lz = x * p.b.si + z * p.b.co, dx = Math.max(0, Math.abs(lx) - p.b.h[0]), dz = Math.max(0, Math.abs(lz) - p.b.h[2]), pris = Math.hypot(dx, dz) < J.r - (p.cible > p.a ? .13 : .01); if (pris && p.cible < p.a) { const gx = J.p.x - p.x, gz = J.p.z - p.z, g = Math.hypot(gx, gz) || 1, c = p.cote(J.p) > 0 ? 1 : -1, n = p.vers, d = .024; J.p.x += (gx / g * .85 + n.x * c * .5) * d; J.p.z += (gz / g * .85 + n.z * c * .5) * d; this.espace.degage(J); } return pris; }

  // ── ambiance continue
  fond() { this.sons.vide(.1); const b = (n, v = 0) => this.son(n, { v, boucle: true, bus: 'ambiance' }); this.amb = { vent: b('nuit_dehors'), piece: b('fond_maison', .3) }; }
  majFond() { const a = this.amb; if (!a) return; const o = ['dehors', 'cour', 'patio', 'toits'].includes(this.zoneCam) ? 1 : 0, s = this.peur.silence ? .08 : 1; a.vent.vol((.05 + .5 * o + (this.zone === 'gym' ? this.B.portes.secours.a * .3 : 0)) * s, .4); a.piece.vol((o ? 0 : .30 - .2 * this.nuit) * s, .5); }
  // la nuit, on baisse la lumière de fond et on ouvre l'image, pièce par pièce. Une faible lueur suit le joueur : de quoi voir où l'on pose les pieds.
  nuitLisible() {
    const D = this.D, p = D.pieces?.bind(D); this.nuitK = 0; if (p) D.pieces = () => { p(); const k = this.nuitK * NUIT.fond; if (k > 0) for (const v of commun.uPAmb.value) v.set(v.x * (1 - k), v.y * (1 - k), v.z * (1 - k), v.w); };
    this.lueur = this.lum.ajoute({ nom: 'lueur', type: 'point', p: new V(), couleur: new THREE.Color('#dfe4ff'), force: NUIT.lueur.autre, portee: 7.5, ombre: false, dyn: true, prio: 8, niveau: 0, allumee: false });
  }
  majNuit(dt) {
    const l = this.lueur, c = this.cam, E = 1 + ((NUIT.expo[this.zoneCam] ?? NUIT.expo.autre) - 1) * this.nuitK; this.nuitK += (lim(this.nuit) - this.nuitK) * Math.min(1, dt * 1.5); this.expoN += (E - this.expoN) * Math.min(1, dt * 2.5); l.niveau = this.nuitK * (this.joueur.cache ? 0 : 1);
    { const D = (this.tmpD ||= new V()).set(0, 0, -1).applyQuaternion(c.quaternion), mu = Math.min(this.espace.rayon(c.position, D, 2, 'corps')?.d ?? 2, D.y < -.1 ? c.position.y / -D.y : 2); this.pres_ = (this.pres_ ?? 1) + (lim(mu / 2, .38, 1) - (this.pres_ ?? 1)) * Math.min(1, dt * 7); } // tout près d'un mur ou d'une feuille, elle baisse
    this.lueurF = (this.lueurF ?? l.force) + ((NUIT.lueur[this.zoneCam] ?? NUIT.lueur.autre) - (this.lueurF ?? l.force)) * Math.min(1, dt * 2.5); l.force = this.lueurF * this.pres_; l.allumee = l.niveau > .02; if (l.allumee) { const d = (this.tmpL ||= new V()).set(-.7, 0, .9).applyQuaternion(c.quaternion).setY(.75); l.p.copy(c.position).add(d); }
  }

  // ── une image de jeu. Ordre : scripts, joueur, gestes, porter, cachettes, objets, manches, alice, pics, morts, allies, fen, figurants, histoire, décor, bras, peur, image
  maj(dt) {
    if (this.hud.ti > 0 && !((this.nInfo = (this.nInfo || 0) + 1) & 7)) this.sousObjectif();
    const E = this.ent, J = this.joueur, e = this.e, H = this.hud; this.t += dt; if (!this.mourant) e.temps += dt; if (this.reprendDans > 0 && (this.reprendDans -= dt) <= 0) { this.surCapture?.(); return; } if (this.mourant && !this.mourant.dit && (this.mourant.t += dt) > 7) { this.journal('mort sans fin', this.mourant); this.dit('mort', { quoi: this.mourant.quoi, cause: this.mourant.cause }); }
    this.touches(dt); this.fils.maj(dt); this.majJoueur(dt); for (const k of AVANT) { this[k].maj(dt); if (this.mourant?.dit) break; }
    if (this.vue) { this.vue(this.cam, dt); this.cam.updateMatrixWorld(true); } this.porter.suit?.(dt); this.majPortes(dt); this.majNuit(dt); this.D.maj(dt, this.cam); for (const m of this.tous(PARTIES)) m.maj(dt, this.cam); this.bras.maj(dt); this.enMain(); this.main.visible = !this.vue || this.vueMain; this.peur.maj(dt); this.image(dt);
    this.inter.maj(this.cam, E, dt, !this.libre); const v = this.inter.tient?.c || this.inter.vise; const g = !this.inter.tient && this.gestes.jauge?.(); if (g) H.vise(g.c, g.k, null); else H.vise(v, this.inter.k, v && this.ecranDe(v)); H.maj(dt, this.cam); H.temps(e.temps + 2712, this.rec); this.majFond(); this.sons.maj(this.cam, this.zoneCam, dt); if (this.aSauver && !this.X.occupe) this.sauve(); if (this.test) H.diag(this.diagnostic());
  }
  // carnet et feuilles
  touches(dt) {
    const E = this.ent, H = this.hud, lecture = !!H.lecture; if (H.carnetOuvert) { if (E.presse('carnet') || E.presse('pause')) { E.mange('carnet'); E.mange('pause'); H.carnet(null); } } else if (E.presse('carnet') && !lecture && !this.mourant) { E.mange('carnet'); this.carnet(); this.son('papier', { v: .4 }); }
    if (lecture) { this.lisait += dt; if (this.lisait > .15 && (E.presse('agir') || E.presse('carnet') || E.presse('pause') || E.clicNeuf[2] || E.clicNeuf[0] || Math.abs(E.axe()[0]) + Math.abs(E.axe()[1]) > 0 && this.lisait > .8)) { for (const a of ['carnet', 'agir', 'pause']) E.mange(a); E.clicNeuf = [false, false, false]; this.repose(); } }
  }
  majJoueur(dt) {
    const J = this.joueur, L = this.limite, r = this.regardP; if (r) { J.regarde(r.p, dt, r.k); if ((r.t -= dt) <= 0) this.regardP = null; }
    // F.limite : vitesse imposée (on porte quelqu'un). Pas de course, et l'accroupi ne va pas plus vite.
    if (L !== null) { const a = ALLURES, m = a.marche.v, b = a.accroupi.v; J.lent = true; a.marche.v = L / .6; a.accroupi.v = Math.min(L, b) / .6; try { J.maj(dt); } finally { a.marche.v = m; a.accroupi.v = b; J.lent = false; } } else J.maj(dt);
    const g = this.glisse; if (g) { const c = this.tmpG ||= { p: J.p, v: new V(), r: J.r, H: 1.65 }; c.p = J.p; c.v.set(g.x, 0, g.z); this.espace.bouge(c, Math.min(dt, g.t)); if ((g.t -= dt) <= 0) this.glisse = null; }
    if (!J.cache && !this.vue && !this.mourant) for (const c of this.solides) if (!c.si || c.si()) this.pousse(c, c.r || .44); const p = this.cam.position, z = this.zone; this.zoneCam = this.zone = this.espace.piece(p.x, p.z, Math.max(.1, p.y - 1)); if (z !== this.zone) this.dit('piece', { de: z, vers: this.zone });
    // une blessure guérit seule quand personne ne nous court après
    const v = this.e.vie; if (v.blesse && !this.mourant) { this.calme = this.alice.enChasse ? 0 : this.calme + dt; if (this.calme > this.V.guerit) { this.calme = 0; this.soigne(1); } }
  }
  pousse(c, r) { const J = this.joueur, x = J.p.x - c.p.x, z = J.p.z - c.p.z, d = Math.hypot(x, z); if (d > r || Math.abs((c.p.y || 0) - J.p.y) > 1) return; const k = d > .02 ? (r - d) / d : 0; J.p.x += k ? x * k : r; J.p.z += k ? z * k : 0; this.espace.degage(J); }
  enMain() { this.main.traverse(o => { const u = o.material?.u; if (u?.uDevant) u.uDevant.value = 1; }); }
  ecranDe(c) { const p = this.inter.point(c); if (!p) return null; const q = (this.tmp4 ||= new V()).copy(p).project(this.cam); if (q.z > 1) return null; const t = this.rendu.R.domElement; return { x: parseFloat(t.style.left) + (q.x + 1) / 2 * this.rendu.l, y: parseFloat(t.style.top) + (1 - q.y) / 2 * this.rendu.h }; }
  image(dt) { const I = this.i; I.expo = this.i0.expo * this.expoP * this.expoN * this.expoL; I.bande = this.i0.bande * R.bande; partage.uVent.value = .16; I.noir += (this.noir - I.noir) * Math.min(1, dt * 2.2); }
  diagnostic() {
    const e = this.e, a = this.alice, m = this.manches, b = this.dernierBruit, j = this.joueurEtat, P = this.joueur.p, d = Math.hypot(a.p.x - P.x, a.p.z - P.z);
    return `étape ${e.etape} · objectif ${this.histoire.objectif || '—'} · ${e.temps.toFixed(0)} s · pièce ${this.zone} (${P.x.toFixed(1)}, ${P.z.toFixed(1)})\nmanche ${m.n} ${m.phase} ${fini(m.reste).toFixed(1)} s · nombre ${m.nombre}\nAlice ${a.etat} palier ${a.palier} · ${a.piece} · ${d.toFixed(1)} m${a.enChasse ? ' · CHASSE' : ''}\njoueur : coups ${j.coups} · ${j.allure}${j.ombre ? '' : ' · sans ombre'}${this.porter.qui ? ' · porte ' + this.porter.qui : ''}${this.cachettes.dans ? ' · caché ' + fini(this.cachettes.depuis).toFixed(0) + ' s' : ''} · bruit ${b ? b.quoi + ' ' + b.r.toFixed(1) + ' m' : '—'}\nréplique ${this.X.ligne?.id || '—'} · ${this.rendu.tris} tri · ${this.rendu.appels} appels · ${this.ips || 0} i/s`;
  }
  libere() {
    this.raz = true; this.fils.vide(); this.X.ote(); this.rendu.u.grain.value = 1; this.sons.vide(.2); this.sons.acou = null; for (const m of [...this.tous()].reverse()) m.libere(); this.evts.clear(); this.solides.clear(); this.main.traverse(o => o.geometry?.dispose?.()); this.main.removeFromParent(); this.cam.removeFromParent();
    this.lum.libere(); this.scene.traverse(o => { o.geometry?.dispose?.(); }); this.hud.vide(); this.hud.montre(false); this.hud.info.style.top = ''; partage.uVent.value = .25;
  }
}
Bal.prototype.NOMS_PORTES = NOMS_PORTES;
const SOLS = { parquet: 'pas_parquet', planches: 'pas_planches', veine: 'pas_planches', damier: 'pas_carrelage', carrelage: 'pas_carrelage', carreaux: 'pas_carrelage', faience: 'pas_carrelage', lino: 'pas_carrelage', beton: 'pas_carrelage', dalle: 'pas_carrelage', moquette: 'pas_moquette', tapis: 'pas_moquette', boucle: 'pas_moquette', herbe: 'pas_herbe', sol_herbe: 'pas_herbe', gravier: 'pas_gravier', escalier: 'pas_escalier' };
// sons de base, prêts avant la première image ; chaque morceau ajoute les siens avec « static SONS = [...] »
const SONS = ['porte_ouvre', 'porte_ferme', 'porte_claque', 'poignee_resiste', 'pas_parquet', 'pas_carrelage', 'pas_planches', 'pas_herbe', 'pas_moquette', 'casier_ouvre', 'casier_ferme', 'armoire_ouvre', 'armoire_ferme', 'tissu_frotte', 'papier', 'ramasse', 'hp_clic', 'hp_coupe'];
