// ALICE. Deux cerveaux : le directeur (manches.js) sait où est le joueur et ne donne que des salles ; ici, elle ne sait que ce qu'elle VOIT et ENTEND.
// Tout ce qu'elle fait a une cause, écrite au journal (F.journal). Elle n'a qu'une tâche à la fois (this.fait) ; une plus pressante remplace l'autre.
// Son corps est dans alice_corps.js : ici on écrit C.p et C.ry, et l'on appelle C.maj(dt) en dernier.
import * as THREE from 'three';
import { Fils } from '../../noyau/fils.js';
import { AliceCorps } from './alice_corps.js';
const V = THREE.Vector3, PI = Math.PI, DEG = PI / 180, hyp = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, ang = a => Math.atan2(Math.sin(a), Math.cos(a)), am = (k, dt) => 1 - Math.exp(-k * dt), alea = (a, b) => a + Math.random() * (b - a);
export const SCENE = { x: -3.4, y: .9, z: -38.9, ry: -PI / 2 };
const PETITE = 1.3, MUR = { x: -5.75, z: -47.1, sort: { x: -4.2, z: -47.1 } };
const POURSUITE = ['REPERE', 'CHASSE', 'COUPE_ROUTE', 'VRAIE', 'COINCEE'], OCCUPEE = [...POURSUITE, 'FOUILLE', 'GRATTE', 'AVEUGLE', 'PERDU', 'TRANSFO', 'SCENE', 'RETENUE', 'TROUVE', 'ABSENTE'];
const MORT_DE = { vue: 'cachette_vue', habitude: 'cachette_reprise', bruit: 'bruit', sang: 'sang', porte: 'porte', premiere: 'poignee' };

export class Alice {
  static SONS = ['alice_appuis', 'alice_diademe', 'alice_ricane', 'alice_chantonne', 'alice_griffe_traine', 'alice_gratte_porte', 'alice_os', 'alice_craque', 'alice_cri', 'alice_robe', 'alice_vraie', 'alice_vue', 'transfo', 'porte_coup', 'porte_fend', 'porte_eclate', 'vraie_souffle', 'vraie_galop', 'mur_creve', 'brique_bombe', 'metal_force', 'casier_coup', 'tissu_frotte', 'drap_dechire'];
  constructor(F) { this.F = F; this.C = new AliceCorps(F); this.p = this.C.p; this.fils = new Fils(); this.tete = new V(); this.sq = new V(); this.pp = new V(); this.tr1 = new V(); this.tr2 = new V(); this.e = { p: this.p, v: new V(), r: .27, H: 1.9, passe: null }; this.remet(); }
  remet() {
    this.echecT = 0; Object.assign(this, { etat_: 'ABSENTE', nomScene: null, depuis: 0, reste: 0, chem: null, but: null, op: null, coup: null, allure: 'rail', regard_: null, jauge: 0, voit: false, vuT: -99, vuP: null, ouiT: -99, dj: 99, vue_: false, nv: 0, aveugleT: -1, bruit_: null, fouillees: new Map(), entree: null, prec: null, derniere: null, memo: new Map(), aDetruire: null, piedsT: 0, coinT: 0, nbCoin: 0, traverseT: -1, idT: 0, vitR: 0, passageFait: false, prevenu: false, surSceneJ: false, changeT: 0, echos: null, portesVues: new Map(), dansMort: false, vraieRaison: null, vraieFin: 0, attendVraie: null, coupR: 0, vraiePhase: 0, vite: false, coursJ: 0, pisteJ: [], passagesJ: [], repliT: -99, tapT: 0, sangJ: false, arretT: 0, coinceeT: 0, franchi: null, murFait: false, luT: 0, habN: 0, pj: null });
    this.fils?.vide(); this.chant?.stop(.1); this.chant = null;
  }
  async monte() {
    const F = this.F, C = this.C; await C.charge(); C.surPas = (p, fort, quoi) => { this.pasCorps = F.t; this.sonPas(p || this.p, fort, quoi); }; C.surOs = () => F.son('alice_os', this.tete, { v: .8, portee: 24 }); F.solide({ p: this.p, r: .40, si: () => this.actif && C.visible && !this.dansMort });
    F.ecoute('cache', ({ cachette }) => this.seCache(cachette)); F.ecoute('sorti', ({ cachette, force }) => this.sortCachette(cachette, force)); F.ecoute('trouve', r => { if (!this.moiTrouve) this.aTrouve(r); }); F.ecoute('grace', () => this.graciee()); F.ecoute('piece', d => this.franchit(d)); F.ecoute('allie', ({ etat }) => { if (etat === 'refuge') this.colere(this.K.colere.refuge, 'quelqu’un est à l’abri'); });
    F.ecoute('ferme', ({ id, qui, fort }) => { if (qui !== 'joueur') return; if (this.memo.get(id)) { this.fermees ||= new Map(); this.fermees.set(id, F.t); } if (fort) this.claquee(id); }); F.ecoute('claque', ({ id }) => this.claquee(id)); F.ecoute('cale', ({ id }) => { if (this.enChasse) this.colere(this.K.colere.claque, 'porte calée'); F.journal('porte calée', { id }); });
    F.ecoute('ouvre', ({ id, qui }) => { if (qui === 'alice') this.memo.set(id, true); });
  }
  regle() { }
  applique(e) {
    const F = this.F, a = e.alice; this.remet(); this.fermees = new Map(); this.col = +a.colere || 0; this.plancher = +a.plancher || 0; this.flashs = (a.flashs || []).slice(); this.derniere = a.derniere || null; this.rondN = a.rond || 0; this.sang = +a.sang || 0; if (e.mort) { this.col = Math.min(F.V.colereMort, this.col); this.plancher = Math.min(this.plancher, this.col); this.sang = 1; }
    this.C.cle = !e.objets.cle; this.C.sang?.(this.sang); this.C.pose(null); this.C.allure('rail'); this.C.regarde(null); for (let i = 0; i < 4; i++) this.C.bras(i, null); this.C.main('G', null); this.C.main('D', null); this.paliers(true);
    if (F.ETAPES.indexOf(e.etape) >= 4) { this.place(SCENE.x, SCENE.z, SCENE.ry); this.etat_ = 'SCENE'; } else { this.etat_ = 'ABSENTE'; this.p.set(SCENE.x, 0, SCENE.z); this.ry = SCENE.ry; this.C.montre(false); }
  }
  prend(e) { e.alice = { colere: Math.round(this.col), plancher: this.plancher, flashs: this.flashs.slice(-8), derniere: this.derniere, rond: this.rondN, sang: this.sang }; }
  libere() { this.fils.vide(); this.chant?.stop(.1); this.C.libere(); }

  // ── ce que les autres lisent
  get K() { return this.F.cadences; } get etat() { return this.op ? 'PORTE' : this.etat_; } get actif() { return this.etat_ !== 'ABSENTE'; } get enChasse() { return POURSUITE.includes(this.etat_); } get ry() { return this.C.ry; } set ry(v) { this.C.ry = v; }
  get piece() { return this.F.espace.piece(this.p.x, this.p.z, Math.max(0, this.p.y)); } get estVraie() { return this.C.k > 2; } get libreA() { return !['SCENE', 'RETENUE', 'TRANSFO', 'ABSENTE'].includes(this.etat_); }
  get surScene() { return hyp(this.p, SCENE) < .5; } get peutRentrer() { return !OCCUPEE.includes(this.etat_) && !this.op; } get peutGratter() { const k = this.F.cachettes.dans; if (k && this.habN === this.F.manches.n && this.F.t - this.partie < 35 && !this.fouillees.has(k.id)) return false; return this.peutRentrer && this.F.allies.portes().length > 0; }

  // ── LA COLÈRE : jamais affichée, son corps la montre
  paliers(vite) {
    const F = this.F, P = this.K.paliers, k = Math.max(this.col >= P[1] ? 2 : this.col >= P[0] ? 1 : 0, F.manches?.plancherPalier || 0); if (k === this.palier_ && !vite) return; const a = this.palier_; this.palier_ = k; if (this.estVraie && !vite) return; this.C.palier(k, vite); if (F.ETAPES.indexOf(F.e.etape) >= 4) F.D.issues([.3, .6, 1][k]); if (vite) return;
    this.arretT = F.t + this.K.change; F.son('alice_os', this.tete, { v: 1, portee: 34 }); if (k > a) this.jouer(this.C.geste('craque')); F.dit('palier', { k });
  }
  get palier() { return this.estVraie ? 3 : this.palier_ || 0; }
  colere(d, cause = '') { const v = this.col; this.col = lim(this.col + d, d < 0 ? Math.min(this.plancher, this.col) : 0, 100); if (Math.abs(d) >= 1) this.F.journal('colère', { de: Math.round(v), a: Math.round(this.col), cause }); this.paliers(); if (this.col >= 100 && this.libreA && !this.estVraie && !this.attendVraie) this.vraie(0, 'colere'); }
  planche(v) { this.plancher = lim(v, 0, this.K.colere.plancherMax); }

  // ── LES TÂCHES
  fait(etat, g, raison) { const F = this.F; this.fils.stop('agit'); this.nettoie(); this.etat_ = etat; this.depuis = F.t; const id = ++this.idT; F.journal('Alice : ' + etat, raison ? { raison } : null); this.fils.lance((function* (A) { yield* g; if (id === A.idT) A.suite(); })(this), 'agit'); }
  suite() { const m = this.F.manches; if (m.phase === 'cherche') this.fait('RONDE', this.g_ronde()); else if (m.phase === 'rentre') this.rentre('suite'); else if (m.phase === 'compte') { if (this.surScene) this.compte(); else { m.garde = true; m.vaRentrer('elle revient à la scène'); m.garde = true; } } else { this.etat_ = 'SCENE'; this.nettoie(); } }
  nettoie() { this.chem = null; this.but = null; this.op = null; this.coup = null; this.regard_ = null; this.allure = 'rail'; this.coinT = this.nbCoin = 0; this.vitR = 0; this.C.pose(null); this.chant?.stop(.4); this.chant = null; this.F.morts?.piece(null); this.C.main('D', null); this.C.main('G', null); for (let i = 0; i < 4; i++) this.C.bras(i, null); }
  arrete(raison) { if (!this.actif || this.estVraie || this.etat_ === 'RETENUE' || this.etat_ === 'SCENE') return; this.idT++; this.fils.stop('agit'); this.nettoie(); this.etat_ = 'SCENE'; this.F.journal('Alice : SCENE', { raison }); }
  jouer(g, nom = 'corps') { this.fils.lance(g, nom); }
  parle(id, fort) { const F = this.F, r = F.TEXTES.REPLIQUES[id]; if (!r || F.manches.phase === 'compte' && !fort && id !== 'A08') return false; const moi = this; return F.X.lance('alice_' + id, function* () { moi.C.parle(r.t); yield* F.X.dis(id, { p: moi.tete, portee: 26 }); }, { prio: fort ? 3 : 1 }); }
  // une nouvelle salle lui a été donnée : elle quitte sa ronde pour y aller
  change(raison) { if (['RONDE', 'ECOUTE'].includes(this.etat_)) this.fait('RONDE', this.g_ronde(), raison); }

  // ── L'HISTOIRE prend la main
  scene(nom) {
    const F = this.F; if (nom) { this.idT++; this.fils.stop('agit'); this.nettoie(); this.attendVraie = null; this.nomScene = nom; this.jauge = 0; this.reste = 0; if (this.etat_ === 'ABSENTE') this.C.montre(true); this.etat_ = 'SCENE'; F.manches.suspend(true); F.journal('Alice : SCENE', { nom }); }
    else { const etait = this.nomScene; this.nomScene = null; F.manches.suspend(false); if (this.etat_ === 'SCENE') { this.C.pose(null); if (F.manches.phase) this.suite(); } F.journal('scène finie', { nom: etait }); }
  }
  place(x, z, ry = this.ry) { const E = this.F.espace, y = E.hauteur(x, z, 1.2); this.C.place(x, z, ry, y); this.e.v.set(0, 0, 0); this.vitR = 0; this.chem = null; if (this.etat_ === 'ABSENTE') this.etat_ = 'SCENE'; this.C.montre(true); this.majTete(); return this; }
  regarde(p) { this.regard_ = p ? { p, t: 1e9 } : null; }
  bras(n, c) { this.C.bras(n, c); }
  *pose(nom, duree = 1) { this.C.pose(nom, duree); yield duree; return true; }
  *va(L, vit = this.K.v.ronde) { for (const q of Array.isArray(L) ? L : [L]) { const w = new V(q.x ?? q[0], q.y ?? 0, q.z ?? q[q.length - 1]); if (q.y === undefined) w.y = this.F.espace.hauteur(w.x, w.z, 1.2); if (!(yield* this.vers(w, vit, { arret: .15, droit: true }))) return false; } return true; }
  *griffe(p, elan = this.K.griffe.elan) { const t = yield* this.C.griffe(p, elan); const q = typeof p === 'function' ? p() : p, J = this.F.joueur; return !!t || hyp(q, this.p) < this.K.griffe.porte && hyp(q, J.p) < .5; }
  // placée dans une pièce, hors de vue et loin du joueur
  surgit(piece, dMin = 9) { const F = this.F, E = F.espace; if (this.actif && this.vue_ && this.C.visible) return false; for (let i = 0; i < 30; i++) { const q = E.hasard(piece); if (!q || hyp(q, F.joueur.p) < Math.max(9, dMin) || this.dansChamp(this.sq.copy(q).setY(q.y + 1.5))) continue; this.place(q.x, q.z, Math.random() * 6.28); F.journal('surgit', { piece }); return true; } return false; }
  graciee() { const F = this.F; if (!this.actif) return; this.parle('A09', true); this.C.sang?.(this.sang = Math.max(this.sang, .5)); if (this.etat_ === 'COMPTE' || !this.libreA) return; const vraie = this.estVraie; this.vuP = F.joueur.p.clone(); this.arretT = F.t + F.V.grace.avance; if (!vraie) this.fait('CHASSE', this.g_chasse(), 'la grâce : elle laisse trois secondes'); }

  // ── BOUGER
  passe = p => p.porte ? (p.porte.casse ? 1 : p.porte.verrou === 'mis' ? 0 : p.porte.calee ? 6 : 1.2) : p.ouvert && !p.ouvert() ? 0 : 1;
  // un point sans chemin (dans l'arc d'une grande porte ouverte, contre un meuble) : elle vise juste à côté, du côté où elle se trouve d'abord
  trouve(q) { const E = this.F.espace, F = this.F, C = E.chemin(this.p, q, this.passe); if (C || hyp(q, this.p) < .5 || F.t < (this.echecT || 0)) return C; const G = E.G, y = q.y || 0; let m = -1, s = 1e9; for (const vue of [1, 0]) { if (m < 0) for (let x = -7; x <= 7; x++) for (let z = -7; z <= 7; z++) { const X = q.x + x * .2, Z = q.z + z * .2, d = Math.hypot(x, z) * .2, n = d < s ? E.case(X, Z, y, 0, 1) : -1; if (n < 0 || G.bat[n] || Math.abs(G.h[n] - y) > .4 || d > 1.45) continue; if (!vue || E.touche(this.tr1.set(X, y + 1.2, Z), this.tr2.set(q.x, y + 1.2, q.z))) { s = d; m = n; } } } const D = m < 0 ? null : E.chemin(this.p, E.point(m), this.passe); if (D) D.long += s; else this.echecT = F.t + .5; return D; }
  // fil : aller en q. vit : nombre ou fonction. o : { arret, tant: () => continuer }. Vrai si elle y est.
  *vers(q, vit, o = {}) {
    const F = this.F; this.but = q; this.chem = this.trouve(q); if (!this.chem) { if (!o.droit) { F.journal('pas de chemin', { x: +q.x.toFixed(1), z: +q.z.toFixed(1) }); return false; } this.chem = [new V(q.x, q.y || 0, q.z)]; this.chem.long = hyp(q, this.p); }
    const T = 10 + this.chem.long / .7; let t = 0, ok = false; yield dt => { t += dt; if (o.tant && !o.tant(dt)) return true; if (t > T) return true; ok = this.avance(dt, typeof vit === 'function' ? vit() : vit, o.arret ?? .3); return ok || !this.chem; }; if (this.but === q) this.but = null; return ok;
  }
  pousse(dt, vx, vz) {
    const F = this.F, x = this.p.x, z = this.p.z, trav = F.t < this.traverseT, vr = this.estVraie; this.e.passe = b => b.leger || b.mobile && b.porte && (b.porte.a > .4 || vr) || b.mobile && !b.porte || (trav || vr) && b.son !== 'mur' && b.son !== 'vitre' && !b.porte && Math.min(b.h[0], b.h[2]) < 1.2 && (b.h[1] > .35 || b.c[1] + b.h[1] > 1); this.e.r = vr ? .32 : .27; this.e.v.set(vx, 0, vz); F.espace.bouge(this.e, dt); const d = hyp(this.p, { x, z }); this.vitR = d / Math.max(dt, 1e-4); return d;
  }
  avance(dt, v, arret = .3) {
    const p = this.p, C = this.chem; if (!C?.length) return true; if (this.F.t < this.arretT) { this.vitR = 0; return false; } if (this.portes(dt)) { this.vitR = 0; return false; } while (C.length > 1 && hyp(C[0], p) < (Math.abs(C[1].y - p.y) > .1 ? .09 : v > 5 ? .5 : .3)) C.shift(); const q = C[0], d = hyp(q, p); if (C.length === 1 && d < arret) { this.chem = null; return true; }
    const cap = Math.atan2(q.x - p.x, q.z - p.z), e = ang(cap - this.ry); this.ry = ang(this.ry + e * am(v > 3 ? 12 : 7, dt)); if (C.length > 1 && Math.abs(C[1].y - p.y) > .1 || q.y - p.y > .1) v = Math.min(v, Math.max(1.6, d * 5)); const w = v * lim(1.25 - Math.abs(e) * .55, .2, 1) * (C.length === 1 && !this.enChasse ? lim(.4 + d * 1.5, 0, 1) : 1); const f = this.pousse(dt, Math.sin(cap) * w, Math.cos(cap) * w);
    if (f < w * dt * .25 && w > .2) this.coinT += dt; else this.coinT = Math.max(0, this.coinT - 2 * dt); if (this.coinT > .5) { this.coinT = 0; this.nbCoin++; if (this.but) this.chem = this.trouve(this.but); if (this.nbCoin % 2 === 0) this.traverseT = this.F.t + 1; if (this.nbCoin > 6) { this.nbCoin = 0; this.F.journal('Alice coincée', { x: +p.x.toFixed(2), z: +p.z.toFixed(2) }); this.chem = null; } } return false;
  }
  tourneVers(q, dt, k = 9) { this.ry = ang(this.ry + ang(Math.atan2(q.x - this.p.x, q.z - this.p.z) - this.ry) * am(k, dt)); }

  // ── LES PORTES. Une porte l'arrête, un verrou jamais franchi : le chemin les évite. Rend vrai tant qu'elle attend.
  porteDevant() {
    const F = this.F, C = this.chem, p = this.p; if (!C?.length) return null; for (const [id, d] of F.D.portes) { if (d.casse) continue; const m = d.milieu(this.pp); if (Math.hypot(m.x - p.x, m.z - p.z) > (this.estVraie ? 1.5 : 1.7) + (this.vitR > 5 ? .8 : 0)) continue; const s = d.cote(p); for (let i = 0; i < Math.min(3, C.length); i++) if (d.cote(C[i]) !== s && Math.hypot(C[i].x - m.x, C[i].z - m.z) < 3) return { id, d }; } return null;
  }
  portes(dt) {
    const F = this.F, K = this.K.porte; if (this.op) return this.forcePorte(dt); if (this.estVraie) return false; const D = this.porteDevant(); if (!D) return false; const { id, d } = D, u = this.portesVues.get(id), claquee = this.enChasse && u && F.t - u.t < 6 && !u.fait;
    if (d.calee) { const k = this.palier; this.op = { id, d, quoi: 'calee', n: K.calee[k], T: K.caleeT[k] / K.calee[k], t: .35 }; F.journal('elle force une porte calée', { id }); return true; }
    if (claquee) { u.fait = true; const casse = u.n > 1; this.op = { id, d, quoi: 'claquee', n: casse ? 1 : 0, T: K.claque[Math.min(2, this.palier)], t: casse ? .5 : K.claque[Math.min(2, this.palier)] }; F.journal('porte claquée devant elle', { id, fois: u.n }); return true; }
    if (d.cible < d.max * .6) F.ouvrePorte(id, 'alice', this.vitR > 5 ? 9 : this.enChasse ? 5.5 : 2); return d.a < d.max * .45;
  }
  dirPorte(d) { const s = d.cote(this.p), n = d.vers; return { x: -n.x * s, z: -n.z * s }; }
  forcePorte(dt) {
    const F = this.F, o = this.op, d = o.d; if (d.casse) { this.op = null; return false; } this.tourneVers(d.milieu(this.pp), dt); if ((o.t -= dt) > 0) return true; const m = d.milieu(new V()).setY(1.2);
    if (o.quoi === 'claquee' && !o.n) { this.op = null; F.ouvrePorte(o.id, 'alice', 6); return true; }
    if (--o.n > 0) { o.t = o.T; F.son('porte_coup', m, { v: 1, portee: 34 }); F.son('porte_fend', m, { v: .8, portee: 26 }); F.secousse(m, .5); this.jouer(this.C.griffe(m, .15)); return true; }
    F.D.casse(o.id, this.dirPorte(d)); this.jouer(this.C.griffe(m, .1)); F.journal('porte détruite', { id: o.id }); this.op = null; return false;
  }
  claquee(id) { const F = this.F, d = F.D.portes.get(id), u = this.portesVues.get(id) || { n: 0, t: -99 }; if (!d || F.t - u.t < .5) return; u.n = this.enChasse ? u.n + 1 : 0; u.t = F.t; u.fait = false; this.portesVues.set(id, u); if (this.enChasse && hyp(d.milieu(this.pp), this.p) < 12) this.colere(this.K.colere.claque, 'porte claquée devant elle'); }

  // ── VOIR
  dansChamp(q) { const c = this.F.cam, d = this.sq2 ||= new V(); d.copy(q).sub(c.position); const l = d.length(); if (l > 45) return false; if (l < .5) return true; const f = (this.fr ||= new V()).set(0, 0, -1).applyQuaternion(c.quaternion); if (d.dot(f) / l < Math.cos(Math.min(75, c.fov * .5 * 1.9 + 4) * DEG)) return false; return this.F.espace.voit(c.position, q); }
  // le joueur la voit-il ? (tête ou ourlet)
  majVue() { const F = this.F; this.vue_ = !F.noMort && F.i.noir > .9 ? false : this.dansChamp(this.sq.set(this.p.x, this.p.y + 1.9, this.p.z)) || this.dansChamp(this.sq.set(this.p.x, this.p.y + .7, this.p.z)); }
  // voit-elle ce point ?
  vue(q, o = {}) {
    const F = this.F, W = this.K.vue; if (!this.actif || F.t < this.aveugleT) return false; const d = hyp(q, this.p), R = this.estVraie ? this.K.vraie.portee : o.portee ?? W.portee; if (d > R) return false; const cone = this.enChasse ? 160 : this.estVraie ? 150 : W.cone; if (d > .6 && Math.abs(ang(Math.atan2(q.x - this.p.x, q.z - this.p.z) - this.lacetTete)) > cone / 2 * DEG) return false; const o1 = this.tete;
    return F.espace.voit(o1, this.sq.set(q.x, (q.y || 0) + (o.haut ?? 1.45), q.z)) || F.espace.voit(o1, this.sq.set(q.x, (q.y || 0) + .6, q.z));
  }
  get lacetTete() { const r = this.regard_; if (!r) return this.ry; const p = typeof r.p === 'function' ? r.p() : r.p, a = ang(Math.atan2(p.x - this.p.x, p.z - this.p.z) - this.ry); return this.ry + lim(a, -1.3, 1.3); }
  fixe(p, d = 1.5) { this.regard_ = { p: p.clone ? p.clone().setY((p.y || 0) + 1.4) : p, t: this.F.t + d }; }
  majTete() { const c = this.C.tete(); if (c && Number.isFinite(c.x)) this.tete.copy(c); else this.tete.set(this.p.x, this.p.y + 1.95, this.p.z); if (!this.estVraie && hyp(this.tete, this.p) > .8) this.tete.set(this.p.x, this.p.y + 1.95, this.p.z); }
  voitJoueur() { const J = this.F.joueur, j = this.F.joueurEtat; if (J.cache || this.F.mourant) return false; if (this.estVraie && this.vraieRaison !== 'cle' && (J.vit || 0) < .5 && this.dj > 2.2) return false; return this.vue(J.p, { portee: this.K.vue.portee * (this.enChasse ? 1.35 : j.ombre ? 1 : this.K.vue.sansOmbre), haut: J.bas ? .9 : 1.5 }); }
  percoit(dt) {
    const F = this.F, J = F.joueur, W = this.K.vue; this.dj = Math.hypot(J.p.x - this.p.x, J.p.z - this.p.z); if ((this.nv = (this.nv + 1) % 3) === 0) { this.voit = this.libreA && this.etat_ !== 'COMPTE' && this.voitJoueur(); this.majVue(); } if (this.voit) { this.vuT = F.t; (this.vuP ||= new V()).copy(J.p); }
    if (!this.libreA || F.t < this.aveugleT || ['COMPTE', 'AVEUGLE', 'VRAIE', 'COINCEE'].includes(this.etat_)) { this.jauge = 0; return; } if (this.enChasse) { this.jauge = 1; return; } if (this.etat_ === 'PART' && F.t - this.depuis < .9) return;
    const proche = !J.cache && this.dj < W.contact && Math.abs(J.p.y - this.p.y) < 1.2 && F.espace.touche(this.sq.copy(this.p).setY(this.p.y + 1.1), this.pp.copy(J.p).setY(J.p.y + 1)); const k = lim(this.dj / W.portee); if (this.voit || proche) { const T = this.voit ? W.pres + (W.loin - W.pres) * k : W.contactT; this.jauge += dt / T; if (this.jauge > .4) this.fixe(J.p, .8); } else this.jauge = Math.max(0, this.jauge - dt / W.oubli);
    if (this.jauge >= 1) this.reperee(this.voit ? 'vu' : 'touché');
  }
  reperee(raison) { const F = this.F; if (this.enChasse || !this.libreA) return; (this.vuP ||= new V()).copy(F.joueur.p); this.vuT = F.t; if (this.etat_ === 'RENTRE') { this.jauge = 0; return; } this.fait('REPERE', this.g_repere(), raison); F.dit('repere', { raison }); }

  // ── ENTENDRE. src : 'joueur' 'allie' 'monde'
  entend(p, r, quoi = 'un bruit', src = 'joueur') {
    const F = this.F; if (!this.actif || F.mourant || !r) return false; if (quoi === 'un souffle' && F.cachettes.dans?.id === this.lasse && F.t - this.lasseT < 12) return false; /* elle vient de renoncer : le soupir qui suit ne la ramène pas, sinon la même fouille recommence sans fin */ const E = this.etat_, compte = E === 'COMPTE', R = compte ? r / 2 : r, q = new V(p.x, p.y || 0, p.z), z = F.espace.piece(q.x, q.z, 0);
    if (E === 'GRATTE' && src === 'joueur' && r > this.K.gratte.bruit && !(r <= this.K.gratte.bruit)) { this.bruit_ = { p: q, piece: z, t: F.t, quoi, src }; F.journal('le bruit la détourne', { quoi, r }); this.fait('VA_VOIR', this.g_vaVoir(q, quoi), 'elle a entendu : ' + quoi); return true; }
    if (!(F.acou?.entendu ? F.acou.entendu(q, R, this.tete) : hyp(q, this.p) < R) && !(z === this.piece && hyp(q, this.p) < R)) return false; this.bruit_ = { p: q, piece: z, t: F.t, quoi, src }; if (!this.libreA) return true;
    if (compte) { if (r > 10 && z === 'gym' && src === 'joueur') F.manches.interrompt(quoi); return true; } if (this.enChasse) { if (src === 'joueur') { this.ouiT = F.t; if (!this.voit) (this.vuP ||= new V()).copy(q); } return true; } if (E === 'AVEUGLE') { if (src === 'joueur') { this.ouiT = F.t; (this.vuP ||= new V()).copy(q); } return true; }
    if (E === 'FOUILLE' || E === 'RENTRE' || E === 'PART' || E === 'TROUVE') return true; if (/disque/.test(quoi)) { this.fait('VA_VOIR', this.g_disque(q), 'un disque joue'); return true; }
    if (E === 'VA_VOIR' || E === 'ECOUTE') { if (this.but) { this.ouB = q; } return true; } this.fait('ECOUTE', this.g_ecoute(q, quoi), 'elle a entendu : ' + quoi); return true;
  }

  // ── LE FLASH. p, d : d'où il part et vers où. Vrai s'il l'atteint.
  flash(p, d) {
    const F = this.F, f = F.V.flash, v = this.sq3 ||= new V(); if (!this.actif) return false; v.copy(this.tete).sub(p); const l = v.length(), dn = Math.hypot(d.x, d.y, d.z) || 1; if (l > f.portee || v.dot(d) / (l * dn || 1) < Math.cos(f.angle * DEG) || !F.espace.voit(p, this.pp.copy(this.tete))) return false;
    if (this.estVraie) { this.C.tressaille?.(); F.journal('flash sans effet', { etat: this.etat_ }); return true; } if (this.etat_ === 'RETENUE') { this.reste = Math.max(0, this.reste - this.K.retenue.flash); this.jouer(this.C.geste('rit')); F.son('alice_ricane', this.tete, { v: 1, portee: 40 }); F.journal('flash : il perd prise', { reste: this.reste }); return true; } if (!this.libreA) return true;
    const T = F.e.temps, C = this.K.colere, L = this.flashs, recents = L.filter(t => T - t < C.flashsT).length + 1; let rang = 0; for (let i = 0, t0 = null; i < L.length; i++) { if (t0 !== null) rang = Math.max(0, rang - Math.floor((L[i] - t0) / f.cran)); rang++; t0 = L[i]; } if (L.length) rang = Math.max(0, rang - Math.floor((T - L[L.length - 1]) / f.cran)); rang = Math.min(3, rang); const n = Math.min(2, L.length); L.push(+T.toFixed(1)); this.planche(this.plancher + C.plancher);
    const D = this.K.aveugle[rang]; F.journal('flash reçu', { rang, duree: D, recents }); if (this.etat_ === 'COMPTE') { this.colere(C.flash[n], 'flash'); F.manches.interrompt('un flash'); return true; }
    if (recents >= C.flashs) { this.col = 100; this.F.journal('trois flashs rapprochés', { recents }); F.dit('aveugle', { d: 0 }); this.vraie(0, 'colere'); return true; } this.colere(C.flash[n], 'flash'); if (this.attendVraie) return true; this.aveugleT = F.t + D; this.voit = false; this.jauge = 0; this.vuP = F.joueur.p.clone(); F.son('alice_cri', this.tete, { v: 1, portee: 34, clef: true }); F.dit('aveugle', { d: D }); this.fait('AVEUGLE', this.g_aveugle(D), 'un flash, rang ' + (rang + 1)); return true;
  }

  // ── LES COUPS
  // un coup porté au joueur : blesse, sinon grâce (une fois), sinon mort
  touche(cause, quoi = 'M1', m = this.K.griffe.recul) {
    const F = this.F, J = F.joueur, d = { x: J.p.x - this.p.x, z: J.p.z - this.p.z }; if (F.t < F.sauf || F.mourant) return false; if (F.zone === 'infirmerie' && F.ETAPES.indexOf(F.e.etape) >= 6) { this.jetteDehors(cause); return true; } const porte = F.porter.qui; F.son('chair_courte', J.p, { v: 1 }); if (F.blesse(cause, d, m)) { if (porte) F.porter.lache('griffe'); this.C.sang?.(this.sang = Math.max(this.sang, .4)); return true; } return this.acheve(quoi, cause, d);
  }
  acheve(quoi, cause, d) { const F = this.F; if (F.grace(cause, d)) return true; return F.tue(quoi, { cause }); }
  // dans l'infirmerie, elle tient parole : dehors, mais vivant
  jetteDehors(cause) { const F = this.F, J = F.joueur; F.cachettes.sort(true); F.porter.lache('griffe'); F.journal('jeté dehors', { cause }); F.secousse(J.p, 1); F.i.noir = 1; F.son('corps_tombe', J.p, { v: 1 }); J.place(16, -12.7, PI, 0); if (F.e.vie.blesse + 1 < F.V.vies) F.blesse(cause, null, 0); F.invincible = F.sauf = F.t + 3; this.arretT = F.t + 3; }
  *g_coup(cause, o = {}) { const F = this.F, J = F.joueur, G = this.K.griffe, elan = o.elan ?? G.elan; F.son('alice_griffe_traine', this.tete, { v: .7, portee: 18 }); this.jouer(this.C.griffe(() => (this.cj ||= new V()).copy(J.p).setY(J.p.y + 1.15), elan, Math.random() < .5 ? 'G' : 'D')); yield elan; if (!J.cache && this.peutToucher(o.porte ?? G.porte)) this.touche(cause); }
  peutToucher(R) { const J = this.F.joueur; return hyp(J.p, this.p) < R && Math.abs(J.p.y - this.p.y) < 1.3 && this.F.espace.touche(this.sq.copy(this.p).setY(this.p.y + 1.2), this.pp.copy(J.p).setY(J.p.y + .9)); }

  // ── COMPTE, PART
  compte(n) { if (!this.surScene) this.place(SCENE.x, SCENE.z, SCENE.ry); this.nomScene = null; this.fait('COMPTE', this.g_compte(), n ? 'manche ' + n : ''); this.fouillees.clear(); this.portesVues.clear(); this.paliers(); const k = this.F.cachettes.dans; if (k && n > 1) { this.prec = k.id; if (n - (this.habN || 0) >= 2 && Math.random() < .5) { this.habN = n; this.F.manches.prochaine ||= k.piece; } } }
  *g_compte() {
    const F = this.F, J = F.joueur; this.C.pose('compte'); let prevenu = false; yield dt => {
      this.p.x += (SCENE.x - this.p.x) * am(5, dt); this.p.z += (SCENE.z - this.p.z) * am(5, dt); this.ry = ang(this.ry + ang(SCENE.ry - this.ry) * am(6, dt)); const d = this.dj, proche = Math.abs(J.p.y - this.p.y) < .75; if (F.t < F.sauf || J.cache) return false;
      if (d < 1.2 && proche) { F.journal('trop près pendant le compte', { d: +d.toFixed(2) }); this.acheve('M5', 'compte', null); } else if (d < 2 && proche && !prevenu) { prevenu = true; this.parle('A08'); F.journal('elle prévient'); } return false; };
  }
  part(P) { this.partie = this.F.t; for (const [id, d] of this.F.D.portes) this.memo.set(id, !d.casse && d.a > .3); this.fermees.clear(); this.fait('PART', this.g_part(P), P.vraie ? 'elle dit vrai' : 'elle ment'); }
  *g_part(P) {
    const F = this.F, b = this.bruit_, souvenir = b && F.t - b.t < 5 && b.piece === 'gym' && b.src === 'joueur' ? b : null; this.C.pose('repos'); if (!P.vraie) { F.manches.rit(); this.jouer(this.C.geste('rit')); yield .7; } F.son('alice_diademe', this.tete, { v: .8, portee: 24 }); const r0 = this.ry; let t = 0; if (P.dite) this.parle(P.dite.id); else F.journal('sans annonce');
    yield dt => { t += dt; const k = t < .25 ? t / .25 * .5 : t < .8 ? .5 : lim(.5 + (t - .8) / .2 * .5); this.ry = ang(r0 + PI * k); return t > this.K.part - (P.vraie ? 0 : .7); }; this.premiereRonde = true; this.C.pose(null); if (souvenir) { this.fait('VA_VOIR', this.g_vaVoir(souvenir.p, souvenir.quoi), 'elle l’a entendu en comptant : ' + souvenir.quoi); }
  }
  // tant qu'on ne la voit pas elle file ; vue, elle marche
  vitCachee(v = this.K.v.ronde) { return this.vue_ && this.dj < 30 ? v : this.K.v.vol; }

  // ── RONDE
  *g_ronde() {
    const F = this.F, M = F.manches; for (;;) {
      if (M.phase !== 'cherche') return; const s = M.salleSuivante(), prem = this.premiereRonde; F.journal('elle va voir', { salle: s }); this.premiereRonde = false; let q = s === 'gym' ? F.espace.point(F.espace.case(-.6, -37, 0, 10, 1)) : s === F.zone || /^boucle/.test(s) ? F.espace.hasard(s) : M.centre(s) || F.espace.hasard(s); if (!q) continue; this.sal = s;
      const zone = () => { const c = this.chem?.[0]; return c && F.espace.piece(c.x, c.z, 0) === F.zone; }, tot = this.K.auPlusTot[Math.min(2, this.palier)]; let att = false; const ok = yield* this.vers(q, () => { att = M.depuisVingt < tot && zone() && this.piece !== F.zone; return att ? 0 : prem ? this.vitCachee() : this.K.v.ronde; }, { arret: .6 });
      if (!ok && !this.chem) { yield .4; continue; } yield* this.regardeAutour(1.4); if (M.phase !== 'cherche') return; yield* this.inspecte(s); }
  }
  *regardeAutour(T) { const r = this.ry, s = Math.random() < .5 ? -1 : 1; let t = 0; this.F.son('alice_diademe', this.tete, { v: .5, portee: 18 }); yield dt => { t += dt; const k = t / T; this.ry = ang(r + s * (k < .45 ? lim(k / .12) * 1.0 : 1.0 - lim((k - .45) / .15) * 2.1)); return t >= T; }; }
  // les cachettes de la pièce : la nôtre si une cause le permet, sinon une autre, pour rien
  *inspecte(s) {
    const F = this.F, k = F.cachettes.dans; if (k && k.piece === s) { const c = this.cause(k); if (c) return void (yield* this.fouille(k, c)); if (!this.fouillees.has(k.id)) return void (yield* this.passeDevant(k)); }
    const L = F.D.cachettes.filter(c => c.piece === s && !c.detruite && c !== F.cachettes.dans && !this.fouillees.has(c.id)); if (!L.length) return; const c = L[Math.random() * L.length | 0]; this.fouillees.set(c.id, F.t); F.journal('elle regarde une cachette vide', { cachette: c.id }); const q = new V(c.sortie[0], 0, c.sortie[1]); if (!(yield* this.vers(q, this.K.v.ronde, { arret: .45 }))) return; yield dt => { this.tourneVers({ x: c.p[0], z: c.p[1] }, dt); return F.t - this.fouillees.get(c.id) > 0 && Math.abs(ang(Math.atan2(c.p[0] - this.p.x, c.p[1] - this.p.z) - this.ry)) < .2; };
    if (F.manches.n >= 3) { this.jouer(this.C.griffe(new V(c.p[0], 1.1, c.p[1]), .4)); yield .45; F.D.casier(c, 0); } else { this.C.penche?.(20); yield 1.3; this.C.penche?.(0); }
  }
  // pourquoi elle ouvrirait notre cachette. Pas de cause, pas de fouille.
  cause(k) {
    const F = this.F, M = F.manches, b = this.bruit_, K = this.K, deja = this.fouillees.get(k.id); if (this.entree === k.id) return 'vue'; if (b && b.src === 'joueur' && b.piece === k.piece && F.t - b.t < K.memoire0 && (!deja || b.t > deja + 1)) return 'bruit'; if (deja) return null;
    if ((F.porter.gouttes || []).some(g => F.t - g.t < K.sangT && Math.hypot(g.x - k.p[0], g.z - k.p[1]) < K.sangR)) return 'sang'; for (const [id] of this.fermees) { const o = F.D.portes.get(id)?.ouv; if (o && (o.a === k.piece || o.b === k.piece || o.vers === k.piece)) return 'porte'; } if (this.prec === k.id) return 'habitude'; if (M.n <= 1) return 'premiere'; return null;
  }
  seCache(id) { const F = this.F; this.prec = this.derniere; this.derniere = id; this.entree = null; if (this.actif && this.libreA && (this.etat_ === 'CHASSE' || this.etat_ === 'VRAIE' || this.etat_ === 'REPERE') && (this.voit || F.t - this.vuT < .5) || this.libreA && this.etat_ !== 'COMPTE' && this.voit) { this.entree = id; F.journal('elle t’a vu entrer', { cachette: id }); } if (F.manches.phase !== 'cherche') this.prec = null; }
  sortCachette(id, force) { const F = this.F; if (this.aDetruire === id) { this.aDetruire = null; F.D.casier(id, 0); } this.entree = null; if (!force && this.etat_ === 'FOUILLE' && this.dj < 6) { F.morts.piece(null); this.voit = true; this.reperee('il sort devant elle'); } }

  // ── FOUILLE de notre cachette
  *approche(k) { const F = this.F, q = new V(k.sortie[0], 0, k.sortie[1]); yield* this.vers(q, () => hyp(q, this.p) > 2.6 ? this.K.v.ronde : this.K.v.fouille, { arret: .3, tant: () => F.cachettes.dans === k, droit: true }); return F.cachettes.dans === k; }
  *passeDevant(k) {
    const F = this.F, K = this.K; this.fouillees.set(k.id, F.t); this.etat_ = 'FOUILLE'; F.journal('elle passe devant ta cachette, sans cause', { cachette: k.id }); if (!(yield* this.approche(k))) return; const t0 = F.t; yield* this.piece_('ombre', k, .8); if (F.cachettes.dans !== k) return; F.gestes.montre('souffle');
    const vu = yield* this.oeilColle(k, alea(1.8, 2.6)); if (F.cachettes.dans !== k) return; if (vu || this.bruit_ && this.bruit_.t > t0 && this.bruit_.src === 'joueur') return void (yield* this.fouille(k, 'bruit', true)); yield* this.piece_('ombre', k, .6); this.etat_ = 'RONDE';
  }
  // l'œil (ou les griffes) contre la fente. Rend vrai si l'on a respiré trop fort.
  *oeilColle(k, T) { const F = this.F, K = this.K, nom = Math.random() < .68 ? 'oeil' : 'griffes', delai = F.manches.n <= 1 ? K.souffleDelai1 : K.souffleDelai; let t = 0, s = 0; F.journal('à la fente', { piece: nom }); yield dt => { t += dt; F.morts.piece(nom, k, lim(Math.min(t / .5, (T - t) / .35))); if (t > delai && t < T - .3 && !F.cachettes.retient) s += dt; return t >= T || F.cachettes.dans !== k; }; F.morts.piece(null); if (s > .55) F.journal('souffle entendu', { s: +s.toFixed(1) }); return s > .55; }
  *piece_(nom, k, T) { const F = this.F; let t = 0; F.son('tissu_frotte', new V(k.sortie[0], 1.1, k.sortie[1]), { v: .8, portee: 10 }); yield dt => { t += dt; F.morts.piece(nom, k, lim(t / T)); return t >= T || F.cachettes.dans !== k; }; F.morts.piece(null); }
  *fouille(k, cause, court = false) {
    const F = this.F, K = this.K, M = F.manches, la = () => F.cachettes.dans === k; this.etat_ = 'FOUILLE'; this.fouillees.set(k.id, F.t); F.dit('fouille', { cachette: k.id, cause }); if (!(yield* this.approche(k)) || !la()) return;
    if (!court) { const n = 2 + (Math.random() < .5 ? 1 : 0); for (let i = 1; i <= n; i++) { yield alea(.15, .3); if (!la()) return; if (i === 2 && M.n <= 1 && F.surprise('casier')) F.peur.sursaut(1); if (!F.D.casier(k, i)) F.son(k.type === 'table' ? 'tissu_frotte' : 'casier_coup', new V(k.sortie[0], 1, k.sortie[1]), { v: 1, portee: 24 }); yield K.voisins[i - 1]; if (!la()) return; } yield* this.piece_('ombre', k, .7); if (!la()) return; F.gestes.montre('souffle'); }
    let vu = false; if (!court) { vu = yield* this.oeilColle(k, alea(...K.oeil)); if (!la()) return; } yield .35; if (!la()) return;
    if (cause === 'vue' && this.palier >= 2) { F.journal('pas de poignée : elle t’a vu entrer'); return void this.prise(k, cause); } const prem = M.n <= 1; F.gestes.montre('poignee'); F.journal('la poignée bouge', { cachette: k.id }); const tient = yield* F.cachettes.poignee(vu || court ? 3 : 2, prem ? K.poignee.delai1 : K.poignee.delai, K.poignee.tenir); if (!la()) return; if (!tient) return void this.prise(k, cause);
    this.entree = null; this.prec = null; F.journal('elle renonce', { cachette: k.id }); this.lasse = k.id; this.lasseT = F.t; this.bruit_ = null; if (M.n >= 3) this.aDetruire = k.id; F.son('alice_ricane', this.tete, { v: .5, portee: 16 }); yield .8; this.etat_ = 'RONDE';
  }
  prise(k, cause) { const F = this.F; if (F.zone === 'infirmerie' && F.ETAPES.indexOf(F.e.etape) >= 6) return this.jetteDehors(MORT_DE[cause]); if (F.manches.n >= 3) this.aDetruire = k.id; this.acheve('M2', MORT_DE[cause] || 'poignee', { x: k.sortie[0] - k.p[0], z: k.sortie[1] - k.p[1] }); }

  // ── ÉCOUTE, VA VOIR
  *g_ecoute(q, quoi) { const F = this.F; this.C.pose('ecoute'); this.C.penche?.(18); this.fixe(q, 2); yield dt => { this.tourneVers(q, dt, 5); return F.t - this.depuis > this.K.ecoute; }; this.C.penche?.(0); this.C.pose(null); this.fait('VA_VOIR', this.g_vaVoir(this.bruit_?.p || q, quoi), quoi); }
  *g_vaVoir(q, quoi) {
    const F = this.F, M = F.manches; this.ouB = null; let ok = yield* this.vers(q, () => { if (this.ouB) { const b = this.ouB; this.ouB = null; if (hyp(b, q) > 1.5) { q = b; this.but = b; this.chem = this.trouve(b) || this.chem; } } return this.K.v.voir; }, { arret: .8 }); yield* this.regardeAutour(this.K.regarde * .6); const k = F.cachettes.dans; if (k && k.piece === this.piece) { const c = this.cause(k); if (c) { yield* this.fouille(k, c); return; } } yield this.K.regarde * .4;
  }
  *g_disque(q) { const F = this.F; if (!(yield* this.vers(q, this.K.v.voir, { arret: 1 }))) return; this.C.penche?.(25); yield 8; this.C.penche?.(0); this.jouer(this.C.griffe(q, .4)); yield .5; F.son('bois_craque', q, { v: 1, portee: 26 }); F.dit('disque', { x: q.x, z: q.z }); }

  // ── REPÈRE, CHASSE
  *g_repere() { const F = this.F; this.C.humeur?.('ravie'); this.vitR = 0; F.son('alice_diademe', this.tete, { v: 1, portee: 30, clef: true }); this.regard_ = { p: () => (this.cj2 ||= new V()).copy(F.joueur.p).setY(1.5), t: F.t + 9 }; yield dt => { this.tourneVers(F.joueur.p, dt, 14); return F.t - this.depuis > this.K.repere; }; this.C.humeur?.(null); this.fait('CHASSE', this.g_chasse(), 'elle t’a vu'); }
  // collé derrière un battant ouvert : il se croit à l'abri. Elle arrache la porte.
  derriere(dt) {
    const F = this.F, J = F.joueur; if (this.dj > 1.7 || J.cache || this.peutToucher(1.7)) { this.derT = 0; return; } if ((this.derT = (this.derT || 0) + dt) < .7) return; this.derT = .2; let q = null, s = 1.7; const m = this.tr1.copy(this.p).lerp(J.p, .5); for (const [id, d] of F.D.portes) { if (d.casse || d.a < .3) continue; const e = hyp(d.milieu(this.tr2), m); if (e < s ) { s = e; q = [id, d]; } } if (!q) return;
    this.derT = 0; F.journal('elle arrache la porte', { id: q[0], raison: 'tu es derrière' }); F.D.casse(q[0], this.dirPorte(q[1])); F.secousse(this.p, .7); this.arretT = F.t + .35; this.chem = null;
  }
  *g_chasse() {
    const F = this.F, J = F.joueur, K = this.K, G = K.griffe; this.allure = 'chasse'; this.debutC = F.t; this.pisteJ = []; this.coursJ = 0; this.passagesJ = []; this.regard_ = { p: () => (this.cj2 ||= new V()).copy(this.vuP || J.p).setY(1.45), t: 1e9 }; this.ouiT = F.t; let tc = 0, coup = 0; this.C.bras(1, null);
    for (;;) {
      let quoi = null; yield dt => {
        this.piste(dt); if (F.t < this.arretT) { this.tourneVers(J.p, dt); return false; } const but = this.voit || F.t - this.ouiT < .4 ? J.p : this.vuP; if (!but) { quoi = 'perdu'; return true; } if (J.cache && this.entree) { quoi = 'cache'; return true; } if (F.t - Math.max(this.vuT, this.ouiT) > K.perd) { quoi = 'perdu'; return true; }
        if (F.t > coup && !J.cache && !this.op && this.dj < G.a && this.peutToucher(G.a)) { quoi = 'griffe'; return true; } this.derriere(dt); const r = this.tourneEnRond(); if (r) { quoi = 'rond'; this.rondC = r; return true; } if (this.fenVitre()) { quoi = 'fen'; return true; }
        if ((tc -= dt) <= 0 || !this.chem) { tc = .3; const fin = this.chem?.length; this.but = but.clone(); const C = this.dj < 2.5 && this.voit && F.espace.touche(this.sq.copy(this.p).setY(this.p.y + .8), this.pp.copy(but).setY(but.y + .8)) && Math.abs(but.y - this.p.y) < .3 ? [but.clone()] : this.op ? this.chem : this.trouve(but); this.chem = C || (fin ? this.chem : this.voit ? [but.clone()] : null); if (!this.chem) { quoi = 'perdu'; return true; } } this.avance(dt, K.v.chasse, .25); return false; };
      if (quoi === 'griffe') { const c = F.porter.qui ? 'portant' : 'course', g = this.g_coup(c), id = this.idT; this.jouer(g, 'coup'); let t = 0; const T = G.elan + G.apres; yield dt => { t += dt; const v = t < G.elan ? K.v.chasse * .72 : .5; if (this.dj > .75) { const a = Math.atan2(J.p.x - this.p.x, J.p.z - this.p.z); this.ry = ang(this.ry + ang(a - this.ry) * am(14, dt)); this.pousse(dt, Math.sin(this.ry) * v, Math.cos(this.ry) * v); } this.piste(dt); return t > T; }; if (id !== this.idT) return; coup = F.t + .25; this.chem = null; tc = 0; if (F.invincible > F.t && F.invincible - F.t < .81) this.arretT = F.t + .9; }
      else if (quoi === 'cache') { const k = F.cachettes.dans; this.fait('FOUILLE', this.fouille(k, 'vue'), 'elle t’a vu entrer'); return; }
      else if (quoi === 'rond') { this.fait('COUPE_ROUTE', this.g_coupe(this.rondC), 'tu tournes en rond : ' + this.rondC.pourquoi); return; }
      else if (quoi === 'fen') { this.vitR = 0; this.jouer(this.C.geste('coucou')); this.regard_ = { p: this.fenP, t: F.t + 2.5 }; yield K.distrait; this.ouiT = F.t; this.regard_ = { p: () => (this.cj2 ||= new V()).copy(this.vuP || J.p).setY(1.45), t: 1e9 }; }
      else { const T = F.t - this.debutC; F.dit('perdu', {}); if (T > K.colere.echappeT) this.colere(K.colere.echappe, 'il lui a échappé'); this.fait('PERDU', this.g_perdu(), 'plus rien à voir ni à entendre'); return; } }
  }
  fenVitre() { const F = this.F, z = F.zone; if (!['cantine', 'classe', 'maths', 'info', 'direction'].includes(z) || this.piece !== z || !F.fen.vitre || F.uni.a('fen_vitre') || this.dj > 7) return false; const p = F.fen.vitre(z); if (!p) return false; F.uni.fois('fen_vitre'); this.fenP = p; F.journal('Fen frappe au carreau', { piece: z }); return true; }
  *g_perdu() {
    const F = this.F, K = this.K, q = this.vuP?.clone(); if (q) yield* this.vers(q, K.v.perdu, { arret: .5 }); this.C.pose('ecoute'); yield* this.regardeAutour(2); this.C.pose(null); const k = F.cachettes.dans; if (k && k.piece === this.piece) { const c = this.cause(k); if (c) return void (yield* this.fouille(k, c)); yield* this.passeDevant(k); return; }
    const L = F.D.cachettes.filter(c => !c.detruite && c.piece === this.piece && Math.hypot(c.p[0] - this.p.x, c.p[1] - this.p.z) < 8).slice(0, 2); for (const c of L) { yield* this.vers(new V(c.sortie[0], 0, c.sortie[1]), K.v.perduPuis * 1.4, { arret: .5 }); yield .7; }
  }

  // ── TOURNER EN ROND : une règle, deux réponses en alternance
  piste(dt) { const J = this.F.joueur; const w = this.pj ||= J.p.clone(), d = Math.hypot(J.p.x - w.x, J.p.z - w.z); w.copy(J.p); if (d < 1) this.coursJ += d; const L = this.pisteJ; if (!L.length || this.coursJ - L[L.length - 1].s > .8) { L.push({ x: J.p.x, z: J.p.z, y: J.p.y, s: this.coursJ, t: this.F.t }); if (L.length > 140) L.shift(); } }
  franchit({ de, vers }) { const F = this.F; if (!this.enChasse) return; const p = F.joueur.p; let id = null, m = 2.2; for (const [n, d] of F.D.portes) { const c = d.milieu(this.pp), l = Math.hypot(c.x - p.x, c.z - p.z); if (l < m) { m = l; id = n; } } if (id) this.passagesJ.push({ id, t: F.t }); }
  tourneEnRond() {
    const F = this.F, R = this.K.rond, L = this.pisteJ, J = F.joueur.p; if (F.t - this.repliT < R.repos || F.porter.qui) return null; let pourquoi = null; for (const a of L) { if (this.coursJ - a.s < R.cours) break; if (Math.hypot(a.x - J.x, a.z - J.z) < R.ecart) { pourquoi = '35 m pour rien'; break; } }
    if (!pourquoi) { const P = this.passagesJ, d = P[P.length - 1]; if (d && F.t - d.t < .5) { const n = P.filter(x => x.id === d.id && F.t - x.t < R.seuil).length; if (n >= 3) pourquoi = 'encore la même porte'; } } if (!pourquoi) return null; let boucle = 0; for (let i = L.length - 1; i >= 0; i--) { const s = this.coursJ - L[i].s; if (s > 5 && Math.hypot(L[i].x - J.x, L[i].z - J.z) < 1.8) { boucle = s; break; } } return { pourquoi, boucle };
  }
  *g_coupe(r) {
    const F = this.F, R = this.K.rond, J = F.joueur; this.repliT = F.t; this.passagesJ = []; const methode = this.rondN++ % 2; this.colere(this.K.colere.rond, 'tourner en rond'); F.dit('rond', { methode: methode ? 'traverse' : 'demi-tour', pourquoi: r.pourquoi }); if (this.etat_ !== 'COUPE_ROUTE') return; this.vitR = 0; this.parle(this.palier >= 2 ? 'A17' : 'A16'); yield R.arret; this.vuT = this.ouiT = F.t;
    if (!methode) { // sans un bruit, dans l'autre sens : elle vise l'endroit où il repassera
      this.muet = true; let q = null; if (r.boucle) { const s = this.coursJ - r.boucle * .55; q = this.pisteJ.reduce((a, b) => Math.abs(b.s - s) < Math.abs(a.s - s) ? b : a); } q = q ? new V(q.x, q.y || 0, q.z) : J.p.clone(); const t0 = F.t; try { yield* this.vers(q, this.K.v.coupe, { arret: .6, tant: () => F.t - t0 < R.coupe + 1.5 && !(this.voit && this.dj < 5) }); } finally { this.muet = false; } }
    else { const t0 = F.t; let casse = false; yield dt => { this.traverseT = F.t + .2; const D = this.porteDevant(); if (D && !D.d.casse) { F.D.casse(D.id, this.dirPorte(D.d)); casse = true; } const b = this.e.bute; if (F.D.brise?.(this.p, 1.1)) casse = true; const C = this.trouve(J.p), droit = F.espace.voit(this.tete, this.sq.copy(J.p).setY(J.p.y + 1.4)); if (droit || !C) this.chem = [J.p.clone()]; else this.chem = C; this.avance(dt, this.K.v.coupe, .6); return F.t - t0 > R.coupe || this.dj < 1.3; }; F.journal('elle a traversé', { casse }); }
    this.vuP = J.p.clone(); this.vuT = this.ouiT = F.t; const L = this.repliT; this.fait('CHASSE', this.g_chasse(), 'après le tour en rond'); this.repliT = L;
  }

  // ── AVEUGLE : elle ne s'en va pas, elle griffe tout autour d'elle et elle écoute
  *g_aveugle(D) {
    const F = this.F, K = this.K, J = F.joueur; this.C.pose('aveugle'); this.C.humeur?.('aveugle'); const fin = F.t + D; let a = this.ry, premier = true; this.ouiT = -99; while (F.t < fin) {
      const e = Math.min(K.aveugleElan, Math.max(.2, fin - F.t)); this.jouer(this.C.griffe(() => (this.cj ||= new V()).set(this.p.x + Math.sin(a) * 1.6, this.p.y + 1.1, this.p.z + Math.cos(a) * 1.6), e, Math.random() < .5 ? 'G' : 'D')); let t = 0; yield dt => { t += dt; this.ry = ang(this.ry + ang(a - this.ry) * am(8, dt)); this.pousse(dt, Math.sin(a) * K.aveugleV, Math.cos(a) * K.aveugleV); return t >= e; };
      F.son('alice_griffe_traine', this.p, { v: .8, portee: 20 }); if (!J.cache && this.peutToucher(K.aveugleR)) this.touche('flash'); if (F.mourant) return; a = this.ouiT > this.depuis && Math.random() < .7 ? Math.atan2(this.vuP.x - this.p.x, this.vuP.z - this.p.z) : a + alea(1.2, 3.4); premier = false; yield .18; }
    this.C.humeur?.(null); this.C.pose(null); this.parle(this.palier >= 2 ? 'A15' : 'A14'); if (this.ouiT > this.depuis + .1 && !J.cache) { this.vuT = F.t; this.fait('CHASSE', this.g_chasse(), 'elle a entendu où il courait'); } else this.fait('ECOUTE', this.g_ecoute(this.vuP || this.p.clone(), 'le flash venait de là'), 'elle cherche d’où venait le flash');
  }

  // ── GRATTE, TROUVE : le prix de la cachette
  gratte() {
    const F = this.F, L = F.allies.portes().map(o => ({ ...o, d: hyp(o.p, this.p) })).filter(o => hyp(o.p, F.joueur.p) > 4).sort((a, b) => a.d - b.d); if (!L.length) { F.journal('personne à gratter'); return; } this.fait('RONDE', this.g_gratte(L[0]), 'tu te caches depuis vingt secondes');
  }
  *g_gratte(o) {
    const F = this.F, K = this.K, i = F.espace.case(o.p.x, o.p.z, 0, 10, 1), q = i >= 0 ? F.espace.point(i) : o.p; if (!(yield* this.vers(q, () => this.vitCachee(K.v.voir), { arret: .8 }))) return; this.etat_ = 'GRATTE'; this.C.pose('gratte'); F.dit('gratte', { porte: o.id, x: o.p.x, z: o.p.z }); F.gestes.montre('taper'); const c = new V(o.p.x, 1.1, o.p.z); let t = 0, ts = 0; F.legende('Elle gratte à une porte', c, 5);
    yield dt => { t += dt; this.tourneVers(c, dt); if ((ts -= dt) <= 0) { ts = alea(.9, 1.7); F.son('alice_gratte_porte', c, { v: 1, portee: 140, clef: true }); } return t >= K.gratte.duree; }; const r = F.allies.emporte(o.p); if (!r) { F.journal('la porte était vide'); this.etat_ = 'RONDE'; return; } this.etat_ = 'TROUVE'; this.moiTrouve = true; F.dit('trouve', r); this.moiTrouve = false; this.trouveBien(r); yield 1.6; F.manches.trouve(r);
  }

  trouveBien(r) { this.C.sang?.(this.sang = 1); this.parle(r.premiere && r.nom !== 'eleve' ? 'A13' : 'A10'); this.colere(this.K.colere.trouve, 'elle a trouvé quelqu’un'); }
  // Allies a vu qu'elle passait devant un ami posé : la prise est déjà faite, elle réagit
  aTrouve(r) { if (!this.libreA || this.enChasse) return; this.trouveBien(r); const M = this.F.manches; this.fait('TROUVE', (function* () { yield 1.6; M.trouve(r); })(), 'un ami posé à découvert'); }

  // ── RENTRE
  finRecherche() { if (!F_trouve(this.F) && this.actif) this.parle('A12'); this.sansA11 = !F_trouve(this.F); }
  rentre(cause) { if (['SCENE', 'RETENUE', 'TRANSFO'].includes(this.etat_) && this.nomScene) return; this.vite = false; this.passageFait = false; this.fait('RENTRE', this.g_rentre(), cause); if (!this.sansA11) this.parle('A11'); this.sansA11 = false; }
  presse() { this.vite = true; }
  *g_rentre() {
    const F = this.F, K = this.K, M = F.manches, J = F.joueur; if (!this.surScene) { this.chant = F.son('alice_chantonne', this.tete, { v: .9, portee: 34, boucle: true }); const q = new V(SCENE.x, SCENE.y, SCENE.z); let essai = 0;
      while (!this.surScene && essai++ < 4) yield* this.vers(q, () => { const l = this.long(), T = Math.max(.6, M.phase === 'rentre' ? M.reste - .6 : 1), v = l / T, cache = !this.vue_ || this.dj > 34; this.allure = cache && v > K.v.vol ? 'plafond' : 'rail'; return cache ? lim(v, K.v.rentreMin, K.v.volMax) : lim(this.vite ? 9 : v, K.v.rentreMin, K.v.vol); }, { arret: .2, droit: true, tant: () => { this.griffePassage(); return true; } });
      if (!this.surScene && !this.vue_ && hyp(F.joueur.p, SCENE) > 9) this.place(SCENE.x, SCENE.z, SCENE.ry); }
    this.chant?.stop(.6); this.chant = null; this.allure = 'rail'; this.C.pose('repos'); yield dt => { this.ry = ang(this.ry + ang(SCENE.ry - this.ry) * am(5, dt)); this.griffePassage(); return M.phase !== 'rentre'; };
  }
  long() { let l = 0, a = this.p; for (const c of this.chem || []) { l += hyp(a, c); a = c; } return l; }
  griffePassage() { const F = this.F; if (this.passageFait || F.joueur.cache || this.dj > this.K.passage || F.t < F.sauf || !this.peutToucher(this.K.passage)) return; this.passageFait = true; F.journal('un coup de griffe au passage'); this.jouer(this.g_coup('passage', { porte: this.K.passage }), 'coup'); }

  // ── RETENUE (étape 10) : un vrai état du monde. Il la tient, le temps court, où que soit le joueur.
  retient(rest = this.K.retenue.duree) { const F = this.F; this.idT++; this.fils.stop('agit'); this.nettoie(); this.etat_ = 'RETENUE'; this.reste = rest; this.nomScene = null; this.coupR = this.K.retenue.coup * .8; F.manches.suspend(true); this.C.pose('retenue'); this.C.montre(true); F.journal('Alice : RETENUE', { reste: rest }); this.r0 = this.p.clone(); }
  majRetenue(dt) {
    const F = this.F, R = this.K.retenue, J = F.joueur; if (this.reste <= 0) return; this.reste = Math.max(0, this.reste - dt); const passe = R.duree - this.reste, deux = passe > 10; this.tourneVers(J.p, dt, this.dj < 5 ? 2.5 : .6); if (deux && passe < 20 && hyp(this.p, this.r0) < 1 && this.dj > 1.2 && this.dj < 6) this.pousse(dt, Math.sin(this.ry) * .1, Math.cos(this.ry) * .1); this.C.bandeau?.(passe > 20 ? 1 : 0); this.regard_ = { p: () => (this.cj2 ||= new V()).copy(J.p).setY(J.p.y + 1.5), t: F.t + 1 };
    if ((this.coupR -= dt) <= 0) { this.coupR = R.coup; this.jouer(this.g_coupRetenue(), 'coupR'); if (deux) this.jouer((function* (A) { yield .55; yield* A.g_coupRetenue(); })(this), 'coupR2'); }
    if (this.reste <= 0) { F.dit('lachee', {}); this.fils.lance((function* (A) { yield .3; if (A.etat_ === 'RETENUE') { F.journal('personne ne l’a prise : vraie forme'); A.vraie(0, 'colere'); } })(this), 'apresRetenue'); }
  }
  *g_coupRetenue() { const F = this.F, J = F.joueur, R = this.K.retenue; const cible = J.p.clone().setY(J.p.y + 1.1); if (this.dj > 6) return; F.son('alice_griffe_traine', this.tete, { v: .8, portee: 18 }); this.jouer(this.C.griffe(() => cible, R.elan), 'griffeR'); yield R.elan; if (this.etat_ !== 'RETENUE') return; if (this.dj < R.portee && hyp(cible, J.p) < .75 && Math.abs(J.p.y - this.p.y) < 1) this.touche('collier', 'M1', R.recul); }

  // ── LA VRAIE FORME
  vraie(depart = 0, raison = 'colere') {
    const F = this.F; if (raison !== 'cle' && (this.estVraie || this.etat_ === 'TRANSFO')) return; if (raison === 'colere' && F.porter.qui && !this.attendVraie) { this.attendVraie = { t: F.t + this.K.vraie.attend }; F.journal('elle attend que tu poses quelqu’un'); return; } this.attendVraie = null; this.nomScene = null; if (raison === 'cle') { this.col = 100; this.planche(60); } F.manches.suspend(true); this.vraieRaison = raison; this.murFait = false; this.fait('TRANSFO', this.g_transfo(depart, raison), raison);
  }
  *g_transfo(depart, raison) {
    const F = this.F, K = this.K.vraie, t0 = F.t; if (!this.estVraie) { const T = raison === 'cle' && depart > .5 ? Math.min(K.transfo, depart) : K.transfo; F.son('transfo', this.tete, { v: 1, portee: 60, clef: true }); F.son('drap_dechire', this.p, { v: 1, portee: 40 }); this.parle('A32', true); yield* this.C.transforme(T); } this.C.allure('galop'); yield dt => F.t - t0 >= depart; this.vraieFin = raison === 'cle' ? 1e9 : F.t + K.colere; this.fait('VRAIE', this.g_vraie(), raison === 'cle' ? 'tu as la clé' : 'trop de colère');
  }
  *g_vraie() {
    const F = this.F, K = this.K.vraie, J = F.joueur, cle = this.vraieRaison === 'cle'; let tc = 0, galop = K.elan, cap = this.ry; this.vuP ||= J.p.clone(); this.vuT = this.ouiT = F.t; this.coinceeT = 0; F.son('alice_vraie', this.tete, { v: 1, portee: 60 }); this.regard_ = { p: () => (this.cj2 ||= new V()).copy(this.vuP).setY(1.3), t: 1e9 };
    yield dt => {
      if (F.t > this.vraieFin && !this.coinceeT) return true; if (F.t < this.arretT) return false; if (cle) { this.vuP.copy(J.p); this.vuT = F.t; }
      // coincée dans une porte
      if (this.coinceeT > 0) { this.coinceeT -= dt; this.vitR = 0; if (this.coinceeT <= 0) { this.etat_ = 'VRAIE'; this.C.allure('galop'); if (!this.coinD.casse) F.D.casse(this.coinId, this.dirPorte(this.coinD)); this.libreT = F.t + .7; } return false; }
      const sait = J.cache ? this.entree || cle : this.voit || this.ouiT > F.t - 1.2; if (this.dj < K.prise && (sait || cle) && (J.cache || F.espace.touche(this.sq.copy(this.p).setY(this.p.y + 1), this.pp.copy(J.p).setY(J.p.y + .9)))) { if (J.cache) F.cachettes.sort(true); this.acheve('M4', this.vraieRaison === 'colere' && this.flashs.length >= 3 && F.e.temps - this.flashs[this.flashs.length - 1] < 60 ? 'flashs' : 'vraie', null); this.arretT = F.t + 2.5; return false; }
      if (F.t - Math.max(this.vuT, this.ouiT) > K.oubli && hyp(this.p, this.vuP) < 1.2) { const v = F.voisines[this.piece], q = v?.length && F.espace.hasard(v[Math.random() * v.length | 0]); if (q) { this.vuP.copy(q); tc = 0; } }
      if ((tc -= dt) <= 0) { tc = .35; this.but = this.vuP.clone(); this.chem = this.trouve(this.but) || this.chem; } galop -= dt; if (galop <= -K.souffle) { galop = K.elan; F.son('vraie_galop', this.tete, { v: 1, portee: 40 }); this.C.gorge?.(0); } const souffle = galop < 0; if (souffle && !this.souffleB) { F.son('vraie_souffle', this.tete, { v: 1, portee: 34, clef: true }); this.C.gorge?.(1); } this.souffleB = souffle;
      const D = this.F.t < (this.libreT || 0) ? null : this.porteVraie(); if (D) { if (D.mur && !this.murFait) { this.murFait = true; this.fait('COINCEE', this.g_mur(), 'la petite porte des coulisses'); return false; } this.coinceeT = D.d.casse ? K.cassee : D.d.calee ? K.vraie0 ?? .4 : (D.d.ouv.l ?? D.d.l) < PETITE ? K.petite : K.grande; this.coinD = D.d; this.coinId = D.id; this.etat_ = 'COINCEE'; this.C.allure('coincee'); F.son('porte_eclate', D.d.milieu(new V()), { v: 1, portee: 40 }); F.secousse(this.p, 1); F.journal('coincée dans une porte', { id: D.id, t: this.coinceeT, dj: +this.dj.toFixed(1) }); return false; }
      const c = this.chem?.[0]; if (c) { const a = Math.atan2(c.x - this.p.x, c.z - this.p.z), e = Math.abs(ang(a - cap)); if (e > 1.05 && hyp(c, this.p) > .7) { this.arretT = F.t + K.angle * lim(e / 1.57, .5, 1.2); F.son('alice_griffe_traine', this.p, { v: 1, portee: 30 }); } cap = a; } this.avance(dt, souffle ? K.vSouffle : K.v, .3); return false; };
    if (this.vraieRaison === 'cle') return; F.journal('elle reprend sa robe'); this.etat_ = 'TRANSFO'; this.C.allure('rail'); yield* this.C.reprend(2); this.vraieRaison = null; this.col = Math.min(this.col, this.K.colere.apresVraie); this.plancher = Math.min(this.plancher, this.col); this.palier_ = null; this.paliers(true); F.manches.suspend(false); if (F.manches.actif_) F.manches.vaRentrer('fin de la vraie forme');
  }
  // la porte qu'elle va franchir, cassée ou non : chaque passage la retient
  porteVraie() { const F = this.F, C = this.chem, p = this.p; if (!C?.length) return null; for (const [id, d] of F.D.portes) { const m = d.milieu(this.pp); if (Math.hypot(m.x - p.x, m.z - p.z) > .75) continue; const s = d.cote(p); for (let i = 0; i < Math.min(4, C.length); i++) if (d.cote(C[i]) !== s && Math.hypot(C[i].x - m.x, C[i].z - m.z) < 3.5) return { id, d, mur: id === 'gym_coulisses' && m.x > p.x && this.vraieRaison === 'cle' }; } return null; }
  // le mur des coulisses : quatre secondes, un bras de quatre mètres, trois élans
  *g_mur() {
    const F = this.F, K = this.K.vraie, J = F.joueur, m = new V(-5, 1.4, MUR.z); this.C.allure('galop'); let t = 0; yield dt => { t += dt; const d = Math.hypot(MUR.x - this.p.x, MUR.z - this.p.z); if (d > .15 && t < .8) { const a = Math.atan2(MUR.x - this.p.x, MUR.z - this.p.z); this.pousse(dt, Math.sin(a) * 3, Math.cos(a) * 3); return false; } return true; }; this.ry = PI / 2; F.son('brique_bombe', m, { v: 1, portee: 40, clef: true }); F.secousse(m, .6); yield .5; F.D.murCoulisses(1); F.son('mur_creve', m, { v: 1, portee: 60, clef: true }); F.secousse(m, 1); if (F.surprise('bras')) F.peur.sursaut(1); this.C.allure('coincee'); F.journal('elle crève le mur', { dj: +this.dj.toFixed(1) });
    const B = this.brasMur = new V(-4.4, .5, MUR.z); this.C.etire?.('D', B); for (let i = 0; i < 3; i++) { const L = 2.6 + i * .7, T = (K.mur - .5) / 3; let u = 0, fait = false; const d = this.sq4 ||= new V(); yield dt => { u += dt; d.set(J.p.x + 5, 0, J.p.z - MUR.z); const l = d.length() || 1, k = u < T * .45 ? u / (T * .45) : 1 - (u - T * .45) / (T * .55) * .5, r = Math.min(L, Math.max(.6, l - .85)) * k; B.set(-5 + d.x / l * r, .25 + .5 * (1 - k), MUR.z + d.z / l * r); if (!fait && k > .85) { fait = true; F.son('alice_griffe_traine', B, { v: 1, portee: 34 }); if (l < 1.1) this.touche('vraie', 'M4'); } return u >= T; }; }
    this.C.etire?.('D', null); this.brasMur = null; F.journal('elle est dégagée', { dj: +this.dj.toFixed(1) }); let g = 0; this.traverseT = F.t + 1; yield dt => { g += dt; this.p.x += dt * 2.4; this.p.z = MUR.z; this.p.y = F.espace.hauteur(this.p.x, this.p.z, this.p.y); return this.p.x > MUR.sort.x || g > 1.2; }; this.fait('VRAIE', this.g_vraie(), 'par le mur');
  }

  // ── PAS : on l'entend avant de la voir
  sonPas(p, fort, quoi) { const F = this.F; if (this.muet || !this.actif) return; const vol = this.vitR > 5 && !this.estVraie; F.son(this.estVraie ? 'vraie_galop' : F.sons.table.alice_appuis ? 'alice_appuis' : 'alice_robe', vol ? (this.pq ||= new V()).copy(p).setY(3.2) : p, { v: vol ? .9 : lim(.35 + this.vitR * .14, .3, 1), portee: vol ? 26 : 19 + this.palier * 3, clef: true }); }
  pas(dt) { if (this.F.t - (this.pasCorps ?? -9) < 2 || this.vitR < .1) return; this.piedsT += this.vitR * dt; if (this.piedsT > .62) { this.piedsT = 0; this.sonPas(this.p, 1); } }

  // ── UNE IMAGE
  maj(dt) {
    const F = this.F, C = this.C; if (this.dansMort) return; if (!this.actif) return; if (F.mourant) { this.corps(dt); return; } this.majTete(); this.percoit(dt); if (this.regard_ && F.t > this.regard_.t) this.regard_ = null;
    if (this.etat_ === 'RENTRE' || this.etat_ === 'COMPTE') { this.tapT += dt; if (this.tapT > this.K.colere.temps) { this.tapT = 0; if (this.col > this.plancher) this.colere(-1); } } if (this.attendVraie && (!F.porter.qui || F.t > this.attendVraie.t) && this.libreA) { if (F.porter.qui) F.porter.lache('vraie'); this.attendVraie = { t: 0 }; this.vraie(0, 'colere'); }
    const x = this.p.x, z = this.p.z; this.fils.maj(dt); if (this.etat_ === 'RETENUE') this.majRetenue(dt); const d = Math.hypot(this.p.x - x, this.p.z - z) / Math.max(dt, 1e-4); if (this.nomScene || d < .01) this.vitR = Math.min(d, 13); this.pas(dt); if ((this.luT -= dt) <= 0) { this.luT = .25; F.D.lampions(this.actif ? this.p : null, 9); } this.corps(dt);
  }
  // F.cachettes l'appelle quand elle est contre la porte : son modèle s'efface, son état ne change pas
  masque(oui) { this.masque_ = !!oui; if (oui) this.C.montre(false); }
  corps(dt) {
    const F = this.F, C = this.C, J = F.joueur, k = J.cache; if (this.allure !== this.al0) { this.al0 = this.allure; if (!this.estVraie) C.allure(this.allure); } if (this.regard_ && !this.nomScene || this.regard_ && this.nomScene) C.regarde(this.regard_.p); else C.regarde(null);
    // vue d'une cachette : jamais sa tête ni son corps coupé par une fente. De près, elle n'est plus dessinée ; restent l'ombre, l'œil, les griffes.
    const pres = k && Math.hypot(k.p.x - this.p.x, k.p.z - this.p.z) < (this.cacheK ? 2.3 : 2.0); this.cacheK = !!pres; const oui = !pres && !(this.masque_ && k) && this.etat_ !== 'ABSENTE'; if (C.visible !== oui) C.montre(oui); C.maj(dt); this.majTete();
  }
}
const F_trouve = F => F.manches.trouve_;
