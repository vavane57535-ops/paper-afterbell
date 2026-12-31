// LES MANCHES : elle rentre, elle compte, elle cherche, elle rentre. Ici le temps, les nombres, les annonces et le DIRECTEUR.
// Le directeur sait où est le joueur, mais il ne donne à Alice que des SALLES. Ce qu'elle voit et entend, c'est alice.js.
// Règle d'or : un rire avant chaque triche. Un nombre a trois signes : le mot à l'écran, un coup de griffe entendu partout, les veilleuses qui baissent d'un cran.
import * as THREE from 'three';
import { chronologie } from '../../noyau/babil.js';
import { ANNONCES, NOMBRES } from './cadences.js';
const V = THREE.Vector3, hyp = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), lim = (x, a, b) => x < a ? a : x > b ? b : x;
// les pièces qu'elle peut visiter. Sa chambre seulement si l'on y est entré ; l'infirmerie seulement quand on s'y attarde ; les couloirs seulement si l'on y est.
const SALLES = ['hall', 'classe', 'maths', 'musique', 'coulisses', 'couloir_alice', 'reserve', 'biblio', 'cantine', 'cuisine', 'direction', 'info', 'toilettes', 'gym'];
const DEHORS = ['dehors', 'cour', 'toits'];

export class Manches {
  static SONS = ['alice_ricane', ...Array.from({ length: 20 }, (_, i) => 'compte_' + (i + 1))];
  constructor(F) { this.F = F; this.remet(); this.n = 0; this.morts = 0; }
  remet() { Object.assign(this, { phase: '', reste: 0, nombre: 0, actif_: false, suspendu: false, L: [], t: 0, duree: 0, options: null, impose_: null, prochaine: null, vues: new Set(), premiere: null, vraie: true, visites: 0, trouve_: false, gratteFait: false, depuisVingt: 99, garde: false, compteDe: 0, faussePaire: 0, vuJoueur: false, refugeT: 0, alerte: false, parti: false }); }
  monte() {
    const F = this.F; F.ecoute('piece', ({ vers }) => { if (vers === 'alice') this.chambre = true; });
  }
  regle() { }
  applique(e) {
    const C = this.F.cadences; this.remet(); this.n = e.manches.n; this.morts = e.manches.morts || 0; this.chambre = !!e.manches.chambre; this.garde = this.n > 0;
    this.renait = !!e.mort; if (e.mort) { this.morts++; if (e.echecs === 1 && this.n) this.n++; const k = e.mort.compte; this.compteDe = e.echecs >= 3 ? 1 : k || 1; this.reprise = e.echecs < 3; } else this.reprise = false; this.F.D.veilleuses(1);
  }
  prend(e) { e.manches = { n: this.n, morts: this.morts, chambre: !!this.chambre }; }
  libere() { }
  get C() { return this.F.cadences; } get A() { return this.F.alice; }
  // palier imposé par le numéro de manche
  get plancherPalier() { return this.n >= 6 ? 2 : this.n >= 4 ? 1 : 0; }
  get palier() { return Math.min(2, this.A.palier); }

  // ── commandes de l'histoire
  actif(oui = true) {
    if (!oui) { const etait = this.actif_; this.actif_ = false; if (this.phase) { this.phase = ''; this.reste = 0; this.F.D.veilleuses(1); } this.F.fils.stop('nombre'); if (etait) this.A.arrete('manches coupées'); return; }
    if (this.actif_) return; this.actif_ = true; if (this.phase) return; this.garde && this.n ? this.vaCompter(true) : this.vaCompter();
  }
  // un compte précis : { duree, de, entier }. Si elle est loin de la scène, elle y rentre d'abord.
  compte(o = {}) { this.options = { entier: true, ...o }; this.garde = !!o.meme; if (this.phase === 'compte' || this.A.surScene) return this.vaCompter(this.garde); this.vaRentrer(); }
  annonce(salle) { this.impose_ = salle; }
  // elle change d'avis en comptant : elle a entendu qu'on emmenait quelqu'un, et elle dira vrai
  commence(salle) { const dite = ANNONCES.find(a => a.p.includes(salle)); if (this.phase !== 'compte' || !dite) return false; this.premiere = { salle, vraie: true, dite }; return true; }
  ecourte(s = 0) { if (this.phase === 'cherche') this.reste = Math.min(this.reste, s); }
  regarde(piece) { if (!piece) return; this.prochaine = piece; if (this.phase === 'cherche') this.A.change?.('on lui a donné une salle : ' + piece); }
  // Simon la tient, ou une scène l'occupe : le temps des manches s'arrête où il est
  suspend(oui) { this.suspendu = !!oui; }

  // ── RENTRE
  vaRentrer(cause = 'temps') {
    const F = this.F; if (this.phase === 'cherche') this.A.finRecherche(); this.phase = 'rentre'; this.reste = this.C.rentre; this.t = 0; F.D.veilleuses(1); F.dit('rentre', { cause }); this.A.rentre(cause);
  }
  // ── COMPTE. « meme » : on reprend la même manche (chargement, mort)
  vaCompter(meme = false) {
    const F = this.F, C = this.C, o = this.options || {}, renait = !!this.renait; this.renait = false; if (!meme || !this.n) this.n++; this.garde = false; this.phase = 'compte'; this.nombre = 0; this.t = 0; this.alerte = false; this.trouve_ = false; this.gratteFait = false; this.vues.clear(); this.visites = 0; this.vuJoueur = false; this.A.compte(this.n);
    const k = this.palier; let T = o.duree ?? C.compte[k], de = o.de || 1; if (this.reprise && !this.options) { this.reprise = false; if (k === 0 && this.compteDe > 1) { de = this.compteDe; T = Math.max(C.reprise.min, T * (21 - de) / 20); } else if (this.compteDe > 1) T = Math.max(C.reprise.min, T * C.reprise.part); } else if (!o.duree) T = Math.max(C.compteMin, T);
    this.duree = this.reste = T; this.L = this.programme(T, o.entier ? 0 : k, de); this.options = null; if (de > 1) { this.nombre = de - 1; F.D.veilleuses(1 - (de - 1) / 20); } this.choisitPremiere(o.entier ? 0 : k, renait); F.dit('manche', { n: this.n });
  }
  // la suite des signes : [seconde, nombre (0 = un rire), combien de nombres sautés]
  programme(T, k, de = 1) {
    const L = []; if (k >= 2 && T >= 7.5) { const x = T - 5.8; return [[x * .3, 1, 0], [x * .65, 2, 0], [x, 3, 0], [T - 5.1, 0, 0], [T - .9, 19, 15], [T, 20, 0]]; }
    if (k >= 1 && T >= 10) { const s = 6 + (Math.random() * 9 | 0), pas = T / 18.4; let t = 0; for (let i = 1; i <= 20; i++) { if (i === s) { L.push([t + pas * .6, 0, 0]); t += pas * 1.4; i += 3; L.push([t += pas, i, 3]); continue; } L.push([t += pas, i, 0]); } L[L.length - 1][0] = T; return L; }
    const pas = T / (21 - de); for (let i = de; i <= 20; i++) L.push([(i - de + 1) * pas, i, 0]); return L;
  }
  dis(i, saute = 0) {
    const F = this.F, p = F.alice.p; this.nombre = i; F.D.veilleuses(1 - i / 20); F.annonce(NOMBRES[i] + (i === 20 ? '.' : ''), i === 20 ? 2 : Math.max(.6, Math.min(1.6, this.duree / 14))); const d = hyp(p, F.joueur.p), v = d > 25 && i <= 15 ? .5 : 1, id = 'compte_' + i; const q = this.tq ||= new V(); q.set(p.x - .6, 2, p.z);
    if (F.sons.table[id]) F.son(id, q, { v, portee: 140, clef: true }); else F.son('casier_coup', q, { v: v * .5, r: .8 + i * .03, portee: 140 }); F.dit('nombre', { i, saute });
    const P = F.sons.ctx && chronologie(NOMBRES[i], 'alice', {}); if (P?.bips?.length) F.fils.lance((function* () { let t = 0; for (const b of P.bips) { if (b.t > t) { yield b.t - t; t = b.t; } F.sons.joue(`babil_alice_${b.k}`, { p: q, v: b.v * .35, r: b.r, bus: 'voix', portee: 30 }); } })(), 'nombre');
  }
  rit() { const F = this.F; F.son('alice_ricane', F.alice.tete, { v: 1, portee: 140, clef: true }); F.dit('rire', {}); }
  // un flash ou un grand bruit pendant le compte : « Tricheur. » puis « Vingt. »
  interrompt(cause) { const F = this.F; if (this.phase !== 'compte' || this.coupe) return false; this.coupe = true; F.journal('compte interrompu', { cause }); this.A.colere(this.C.colere.compte, 'compte interrompu'); this.A.parle('A07', true); this.L = [[this.t + 1.3, 20, 0]]; this.reste = 1.3; return true; }

  // ── ce qu'elle annonce, où elle va
  // renait : on vient de mourir ; elle ne commence jamais par la salle où l'on se réveille
  choisitPremiere(k, renait = false) {
    const J = this.pieceJ(), imp = this.impose_; this.impose_ = null; this.coupe = false; let vraie = true, salle = imp || this.prochaine; if (!imp && k >= 2) vraie = false; else if (!imp && k === 1) { this.faussePaire = 1 - this.faussePaire; vraie = !this.faussePaire; }
    if (!salle) { const L = SALLES.filter(s => s !== J && s !== 'gym' && s !== 'couloir_alice'); salle = L[Math.random() * L.length | 0]; if (this.chambre && this.n > 1 && !this.chambreVue) { salle = 'alice'; this.chambreVue = true; } }
    // elle ment : l'annonce désigne une autre salle que celle où elle va, et de préférence rassure le joueur
    let dite = ANNONCES.find(a => a.p.includes(salle)); if (!vraie) { const L = ANNONCES.filter(a => !a.p.includes(salle) && !a.p.includes(J) && a.id !== 'A49'); dite = L[Math.random() * L.length | 0]; if (!renait && Math.random() < .6 && J && !DEHORS.includes(J)) salle = J; } this.premiere = { salle, vraie, dite }; this.prochaine = null;
  }
  pieceJ() { const F = this.F, z = F.cachettes.dans ? F.cachettes.dans.piece : F.zone; return DEHORS.includes(z) ? 'hall' : z; }
  // la prochaine salle : jamais deux fois la même, celle du joueur au plus tard en dernier
  salleSuivante() {
    const F = this.F, C = this.C, k = this.palier, J = this.pieceJ(), N = C.salles[k]; let s = null; if (this.prochaine) { s = this.prochaine; this.prochaine = null; } else if (!this.visites && this.premiere) s = this.premiere.salle;
    else { const abri = J === 'infirmerie' || J === 'coulisses' && this.refugeT < C.coulisses; if (!abri && !this.vues.has(J) && (this.visites >= N - 1 || Math.random() < .3 + .2 * k)) s = J; else { const L = SALLES.filter(x => !this.vues.has(x) && x !== J).map(x => { const q = this.centre(x); return [x, q ? hyp(q, this.A.p) * (.6 + Math.random() * .8) : 99]; }).sort((a, b) => a[1] - b[1]); s = L[0]?.[0] || J; } }
    this.vues.add(s); this.visites++; if (s === J) this.vuJoueur = true; F.journal('salle', { salle: s, visite: this.visites }); return s;
  }
  centre(nom) { this.centres ||= {}; if (this.centres[nom]) return this.centres[nom]; const E = this.F.espace, P = E.pieces.filter(p => p.nom === nom); if (!P.length) return null; const p = P[0], n = E.case((p.x0 + p.x1) / 2, (p.z0 + p.z1) / 2, .05, 14, 1); return this.centres[nom] = n >= 0 ? E.point(n) : null; }

  // ── CHERCHE
  vaChercher() {
    const F = this.F, C = this.C, k = this.palier; this.phase = 'cherche'; this.reste = this.duree = C.cherche[k]; this.t = 0; this.depuisVingt = 0; this.refugeT = 0; if (!this.actif_) { this.phase = ''; return; } const P = this.premiere; F.dit('cherche', { salle: P.salle, dite: P.dite?.p[0], vraie: P.vraie }); this.A.part(P);
  }
  // elle a pris quelqu'un : la manche s'arrête là
  trouve(r) { this.trouve_ = true; if (this.phase === 'cherche') this.vaRentrer('trouve'); }

  maj(dt) {
    const F = this.F, C = this.C, A = this.A; if (!this.phase || this.suspendu || F.mourant || F.fini) return; this.t += dt; this.reste = Math.max(0, this.reste - dt); this.depuisVingt += dt;
    if (this.phase === 'rentre') { if (A.surScene && this.reste <= 0) this.vaCompter(this.garde); else if (this.reste <= 0) A.presse(); }
    else if (this.phase === 'compte') { while (this.L.length && this.t >= this.L[0][0] - 1e-6) { const [, i, s] = this.L.shift(); if (!i) this.rit(); else this.dis(i, s); if (i === 20) { this.reste = 0; this.vaChercher(); return; } } }
    else if (this.phase === 'cherche') {
      const z = this.pieceJ(); this.refugeT = z === 'infirmerie' || z === 'coulisses' ? this.refugeT + dt : 0; const abri = z === 'infirmerie' && F.ETAPES.indexOf(F.e.etape) > 6 ? C.refuge : z === 'coulisses' && !['collier', 'fuite', 'duel'].includes(F.e.etape) ? C.coulisses : 1e9;
      if (this.refugeT > abri && !A.enChasse) { this.refugeT = -30; F.journal('trop longtemps dans un abri', { piece: z }); if (z === 'infirmerie') A.parle('A26'); this.regarde(z); }
      const k = F.cachettes; if (!this.gratteFait && k.dans && k.depuis > C.gratte.apres && this.depuisVingt > C.gratte.apres * .6 && A.peutGratter) { this.gratteFait = true; A.gratte(); }
      if (this.reste <= 0 && A.peutRentrer) this.vaRentrer('temps');
    }
  }
}
