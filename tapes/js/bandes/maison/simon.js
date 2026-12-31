// Simon, le tueur. Une position réelle, des trajets continus, et seulement ce qu'il a vu ou entendu lui-même : le directeur ne lui donne que des pièces à visiter.
// Il marche lentement. Quand il voit quelqu'un, il se fige, penche la tête, puis court sans un mot. S'il attrape, il frappe.
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { Fils } from '../../noyau/fils.js';
import { OUV, OUVERTURES, INTERRUPTEURS, CACHETTES, LIEUX, PIECES, TERRAIN, E1, E2, nomDe } from './plan.js';
import { Cercle } from './ajouts/cercle.js';
import { Colere } from './ajouts/colere.js';
import { VisagePret } from './ajouts/visage_pret.js';
import { Directeur, VOISINES, etageDe } from './directeur.js';
const V = THREE.Vector3, DEG = Math.PI / 180, angle = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; }, lim = (x, a, b) => x < a ? a : x > b ? b : x;
export const BUREAU = [4.12, -6.62], EXTERIEURES = ['entree', 'derriere', 'rouge', 'balcon'];
const SOLS = { gravier: 'dehors', sol_terre: 'dehors', sol_herbe: 'dehors', planches: 'bois', damier: 'dur', carreaux: 'dur', boucle: 'mou', veine: 'bois', pierre: 'dur' };
// un point devant une ouverture : d mètres vers le dehors (ou vers la pièce si d < 0), u : décalage le long du mur
export function devant(n, d = .55, u = 0) { const t = OUV[n], s = t.a === 'dehors' ? -1 : 1, k = s * (t.ep / 2 * Math.sign(d) + d), y = t.y > 2 ? E1 : d > 0 && n !== 'entree' ? TERRAIN : 0; return t.axe === 'x' ? new V(t.pos + k, y, t.c + u) : new V(t.c + u, y, t.pos + k); }
export const face = (n, h = 1.35) => { const t = OUV[n]; return t.axe === 'x' ? new V(t.pos, (t.y > 2 ? E1 : 0) + h, t.c) : new V(t.c, (t.y > 2 ? E1 : 0) + h, t.pos); };
export const DE = n => ({ hall: 'dans l’entrée', cuisine: 'dans la cuisine', salon: 'dans le salon', cagibi: 'dans le cagibi', bains: 'dans la salle de bains', infirmerie: 'dans l’infirmerie', hobby: 'près du téléphone', couloirG: 'dans le couloir, à l’étage', couloirD: 'dans le couloir, à l’étage', mezzanine: 'sur la mezzanine', grenier: 'au grenier', dehors: 'dehors' })[n] || 'dans une chambre';
// ce qu'il dit : peu, jamais en courant, jamais deux fois de suite
const LIGNES = ['S01', 'S03', 'S04', 'S06', 'S02', 'S07', 'S05'];

export class Simon {
  constructor(F) {
    this.F = F; this.c = new Personnage(F.scene, F.espace, F.lum, { nom: 'simon', modele: 'simon_controle', base: F.base, ech: 1.10, allure: 'blesse', visage: 'absent', etat: { visible: false, arme: true, tueur: true, fin: 768, spectre: { h: .34, z: 0, t: 3, d: 0, a: 0, b: 0, k: 0 } } });
    this.fils = new Fils(); this.dir = new Directeur(F); this.tp = new V(); this.oeil = new V(); this.sq = new V(); this.reg = new V(); this.pp = new V(); this.su = new V(); this.c.passe = b => b.leger || !!b.porte; this.c.surPas = (c, k, p) => this.pas(c, k, p); this.c.surCoup = (n, q) => this.surCoup(n, q); this.c.surRacle = k => { this.racleK = k; }; this.cercle = new Cercle(this); this.colere = new Colere(this); this.remet(null);
  }
  async charge() { await this.c.charge(); if (this.c.perso.visage?.toile && this.F.rendu) { this.vp = new VisagePret(this.F.rendu, this.c.perso, ['absent', 'fixe']); const c = this.c, l = c.libere.bind(c); c.libere = () => { l(); this.vp.libere(); }; } this.c.montre = oui => this.montreCorps(oui); this.c.perso.u.uYeux.value = .16; this.c.contour = .10; this.c.fil = .075; }
  get actif() { return this.c.visible; } get piece() { const p = this.c.p; return this.F.espace.piece(p.x, p.z, p.y + .1); } get dedans() { return this.piece !== 'dehors'; } get etage() { return this.c.p.y > 2; } get but() { return this.tache?.nom || null; } get enChasse() { return this.but === 'chasse'; } get occupe() { const g = this.c.dem?.g; return !!g && g.nom !== 'cogne'; } // un coup sur le mur au passage ne l'arrête pas
  resume() { const c = this.c; return { la: this.actif, x: +c.p.x.toFixed(2), y: +c.p.y.toFixed(2), z: +c.p.z.toFixed(2), ry: +c.ry.toFixed(2) }; }
  remet() {
    this.fils?.vide(); this.cercle.remet(); this.colere.remet(); this.tache = null; this.jauge = 0; this.voit = false; this.dj = 99; this.nv = 0; this.dernierPas = this.arretT = this.teteT = this.recT = this.calme = this.ditT = -99; this.audible = 0; this.muet = false; this.scene = false; this.mouille = 0; this.teteBasse = null; this.lock = null; this.pd = null; this.nCoups = 0; this.rapide = 1; this.racleV?.stop(.05); this.racleV = null; this.racleK = 0; this.souffleS?.stop(.05); this.souffleS = null; this.iLigne = this.iLigne || 0; this.journal = []; this.mem = { vu: null, ouie: null, sources: {}, fouilles: {}, caches: [] };
    this.fixeT = -99; const c = this.c; Object.assign(c, { regard: null, leve: 0, tend: 0, traque: 0, racle: 0, haut: 0, allureCourse: undefined, tombe: undefined, lueur: 0 }); if (c.perso) { c.stop(null, .01); c.humeur('absent'); c.montre(false); } this.dir?.remet();
  }
  place(x, z, ry = 0, y = TERRAIN) { this.cercle.rend(); const c = this.c; if (!c.visible) c.perso?.visage?.net?.(); c.place(x, z, ry, y); c.montre(true); this.tasse(); this.neuf = true; c.tete(this.tp); this.audible = 0; }
  // montré, caché : seules les ombres qu'il touche sont refaites, tout de suite. Refaire celles de toute la maison prenait onze images, et la sienne arrivait en retard
  montreCorps(oui) { const c = this.c, change = c.visible !== oui; c.visible = oui; if (c.perso) c.perso.racine.visible = oui; if (change) this.F.lum.bouge(this.pp.copy(c.p).setY(c.p.y + .85), 1.1); }
  // avant sa première image : le corps, les mèches et la tête prennent leur place sans être vus ni entendus
  tasse(n = 24) { const c = this.c, d = c.dem, v = c.perso?.visage; if (!d || !c.visible) return; const g = d.g, s = [c.surPas, c.surRacle, c.vif]; d.g = null; c.surPas = c.surRacle = null; c.vif = true; if (v) v.gele = true; for (let i = 0; i < n; i++) c.maj(1 / 24); d.g = g; [c.surPas, c.surRacle, c.vif] = s; if (v) { v.gele = false; v.net?.(); } }
  cache() { this.libere(); this.cercle.rend(); this.c.montre(false); this.muet = false; }

  // ── buts : un seul à la fois. 1 : ronde ; 2-3 : ce qu'il a entendu ; 4 : une scène courte ; 5 : la poursuite ; 6-9 : une scène
  veut(nom, raison, g, prio = 1, ...args) { if (this.tache && this.tache.prio > prio) return false; const T = { nom, raison, prio, t: this.F.t }; this.fils.stop('agit'); this.nettoie(); this.tache = T; this.journal.push([Math.round(this.F.e.temps), nom, raison]); if (this.journal.length > 60) this.journal.shift(); this.fils.lance(this.suit(T, g, args), 'agit'); return true; }
  *suit(T, g, args) { try { yield* g.apply(this, args); } finally { if (this.tache === T) { this.tache = null; this.nettoie(); } } }
  nettoie() { const c = this.c; Object.assign(c, { leve: 0, tend: 0, traque: 0, racle: 0, regard: null, chemin: null, allureCourse: undefined }); this.teteBasse = null; this.lock = null; this.pd = null; this.rapide = 1; if (c.perso) for (const n of ['tient', 'bouton', 'pousse', 'main_tendue', 'accroupi']) c.stop(n, .3); }
  libere(prio = 99) { if (this.tache && this.tache.prio <= prio) { this.fils.stop('agit'); this.tache = null; this.nettoie(); } }

  // ── corps
  visage(h) { this.lock = h; this.c.humeur(h || 'absent'); }
  presence(dt) {
    const F = this.F, c = this.c, sur = this.enChasse || this.voit && this.jauge > .4; if (sur) this.fixeT = F.t; if (!this.lock) { const h = sur || F.t - this.fixeT < 1.6 && c.visage === 'fixe' ? 'fixe' : 'absent'; if (h !== c.visage) c.humeur(h); } /* il ne change pas de visage à chaque fois qu'elle passe derrière un meuble */ c.vif = sur; c.tics = this.but === 'cherche'; c.tombe = this.teteBasse ?? undefined;
    if (--this.nl < 0 || !(this.nl >= 0)) { this.nl = 9; this.lit = Math.min(1, F.clarte(this.tp) * 2.4); } c.fil = .058 * (1 - .8 * this.lit); c.contour = .10 * (1 - this.lit); const l = this.lueurV || 0; c.lueur = (c.lueur || 0) + (l - (c.lueur || 0)) * Math.min(1, dt * (l > (c.lueur || 0) ? .7 : 6));
    // le fer qui traîne et son souffle : deux sons continus qui ne mentent jamais sur l'endroit où il est
    if (F.sons.ctx) { if (!this.racleV || this.racleV.mort) this.racleV = F.son('hache_traine', { p: this.tp, v: 0, boucle: true, portee: 15 }); this.racleV.v = this.muet || !this.actif || !this.cercle.enMain ? 0 : .55 * (this.racleK || 0); if (!this.souffleS || this.souffleS.mort) this.souffleS = F.son('respire_tueur', { p: this.tp, v: 0, boucle: true, portee: 7 }); this.souffleS.v = this.muet || !this.actif ? 0 : this.enChasse ? .9 : .6; } this.colere.presence(dt);
  }
  // sa tête ne vient jamais dans l'œil du joueur : trop près, on ne voyait plus que l'intérieur de ses cheveux. « colle » : une prise qui règle elle-même la distance
  ecarte(dt) { const F = this.F, J = F.joueur, c = this.c; if (this.colle || J.cache || F.histoire.pris || !this.cercle.enMain || Math.abs(J.p.y - c.p.y) > 1.2) return; const o = F.cam.position, x = this.tp.x - o.x, z = this.tp.z - o.z, d = Math.hypot(x, z), m = .92; if (d >= m) return; const X = c.p.x - J.p.x, Z = c.p.z - J.p.z, l = Math.hypot(X, Z) || 1, v = Math.min(2.4, (m - d) * 9); c.v.set(X / l * v, 0, Z / l * v); F.espace.bouge(c, dt); c.v.set(0, 0, 0); }
  // un son qu'il fait. Rend à quel point le joueur l'entend.
  bruit(n, p, t, v = .8, portee = 18) { const F = this.F; if (this.muet) return 0; p = p.clone(); if (n) F.son(n, { p, v, portee, clef: true }); const r = F.sons.trajet(p), k = v * Math.sqrt(r.g) * Math.max(0, 1 - r.d / portee); this.audible = k; if (k > .05) F.peur.signe(k); if (t && k > .09) F.legende(t, p); return k; }
  pas(cote, force = 1, pos) {
    const c = this.c, F = this.F, d = this.dedans, m = F.espace.matiere(c.p.x, c.p.z, c.p.y), n = SOLS[m] || 'bois', p = (pos || c.p).clone(), G = cote === 'G', court = c.vit > 1.8; if (!this.actif || c.vit < .12) return; p.y += .05;
    const k = this.bruit('pas_tueur_' + n, p, null, (G ? .62 : 1) * (court ? 1.25 : .72) * (this.colere.discret ? .30 : 1 + .45 * this.colere.n), court ? 26 : d ? 17 : 22); if (G && !this.muet && !this.colere.discret) F.son('traine_metal', { p, v: court ? .30 : .5, portee: 12 }); if (this.etage && F.joueur.p.y < 2 && d && !this.muet && !this.colere.discret) F.son('plafond_pas', { p, v: court ? 1.1 : .6, portee: 14 });
    this.cote = G ? 1 : -1; if (d) { if (this.mouille > 0) { F.O.trace(c.p.x, c.p.z, c.ry, this.cote, c.p.y); this.mouille -= .05; } } else this.mouille = 1; if (k > .05) { this.dernierPas = F.t; const haut = d && c.p.y - F.joueur.p.y > 2, bas = d && F.joueur.p.y - c.p.y > 2; if (F.t - (this.lg || -9) > 6) { this.lg = F.t; F.legende(haut ? 'Ses pas, au-dessus' : bas ? 'Ses pas, en dessous' : 'Ses pas, ' + DE(this.piece), p); } } if (court && this.dj < 7) F.joueur.secoue = Math.max(F.joueur.secoue || 0, .16 * (1 + .9 * this.colere.n) * (1 - this.dj / 7));
  }
  dit(id, o = {}) { return this.F.D.dis(id, { p: this.tp, portee: 24, ...o }); }
  // une phrase, seulement si on peut l'entendre, seulement s'il marche
  parle(p = .5) { const F = this.F; if (F.t - this.ditT < 38 || F.D.occupe || this.enChasse || this.muet || Math.random() > p || F.D.portee(this.tp, 24) < .12) return; this.ditT = F.t; const id = LIGNES[this.iLigne++ % LIGNES.length], S = this; F.D.lance('simon', function* () { yield* F.D.dis(id, { p: S.tp, portee: 24, tant: () => !S.enChasse }); }, { prio: 1 }); }

  // ── déplacement. Une porte verrouillée se traverse à la hache ; une porte enchaînée ne se traverse pas.
  passage(p) { const d = p.porte; if (!d) return 1; if (d.cassee) return 1; if (d.verrou === 'mis' && !this.cercle.enMain) return 0; if (d.dehors) { if (d.nom === 'balcon') return 0; const C = this.F.A?.chaines?.[d.nom]?.etat; return C === 'mise' && !d.libre ? 0 : 1.4; } return d.grande ? 1.05 : d.verrou === 'mis' ? 7 : 2; }
  trouve(q) { return this.F.espace.chemin(this.c.p, q, p => this.passage(p)); }
  // rend vrai s'il est arrivé. Un but inatteignable : il va au dernier point possible, puis change d'idée.
  *va(q, vit = null, arret = .16, o = {}) {
    q = q.isVector3 ? q.clone() : new V(q[0], q[2] ?? 0, q[1]); this.q = q; const W = this.F.V, f = typeof vit === 'function' ? vit : () => (vit ?? W.ronde) * this.allonge();
    for (let n = 0; n < 5; n++) { const C = this.trouve(q); if (!C) { let t = 0; yield dt => { this.c.freine(dt); return (t += dt) > .6; }; if (n > 1) return false; continue; } this.c.chemin = C; this.nb = 0; let stop = false; yield dt => { if (o.tant && !o.tant()) { stop = true; this.c.freine(dt); return true; } return this.marche(dt, f(), arret, o); }; this.c.chemin = null; if (stop) return false; if (Math.hypot(this.c.p.x - q.x, this.c.p.z - q.z) < Math.max(.7, arret + .3)) return true; } return false;
  }
  // loin, invisible et inaudible, il avance plus vite : c'est la seule triche, et elle s'arrête bien avant qu'on puisse le croiser
  allonge() { const F = this.F, J = F.joueur; return !this.enChasse && this.audible < .02 && this.dj > 10 && this.piece !== F.zone && !VOISINES[F.zone]?.has(this.piece) && !F.histoire.regarde(this.tp, 3) ? 2 : 1; }
  porteDevant() { const c = this.c, C = c.chemin; if (!C?.length) return null; for (const n in this.F.M.portes) { const d = this.F.M.portes[n]; if (d.cassee) continue; const m = d.milieu(this.sq); if (Math.abs(d.y - c.p.y) > 1.1 || Math.hypot(m.x - c.p.x, m.z - c.p.z) > 1.12) continue; const s = d.cote(c.p); for (let i = 0; i < Math.min(3, C.length); i++) if (d.cote(C[i]) !== s && Math.hypot(C[i].x - m.x, C[i].z - m.z) < 2.6) return d; } return null; }
  marche(dt, vit, arret, o = {}) {
    const F = this.F, c = this.c, W = F.V; if (F.t < this.arretT && !this.enChasse) { c.freine(dt); if (F.t < this.teteT) c.regard = this.reg; return false; } if (c.regard === this.reg && F.t > this.teteT && !o.garde) c.regard = null; if (this.occupe && !this.pd) { c.freine(dt); return false; }
    const d = this.porteDevant(); if (d && d.a < .95) { this.porteur(d, dt); return false; } this.pd = null; if (d?.perles && !(d.pt > F.t)) { d.pt = F.t + 3; d.perles.pousse(1.4); this.bruit('perles', d.milieu().setY(d.y + 1.4), 'Un rideau de perles remue', 1, 14); }
    const y = c.p.y, marche = [0, E1, E2, TERRAIN].every(h => Math.abs(y - h) > .06); if (marche && !this.enChasse && vit < W.course) vit = Math.min(vit, W.escalier * (this.allonge() > 1 ? 2 : 1)); c.racle = !this.enChasse && vit < 1.15 && !marche ? 1 : 0;
    if (c.coince > .7) { c.coince = 0; const C = this.trouve(this.q); if (C) c.chemin = C; if (++this.nb > 2) { this.nb = 0; this.glisseT = F.t + 1.1; } } c.traverse = null; const passe0 = c.passe; if (F.t < (this.glisseT || 0)) c.passe = b => b.son !== 'mur' && b.son !== 'vitre'; const r = c.suit(dt, vit * (F.t < (this.glisseT || 0) ? .6 : 1), arret); c.passe = passe0; return r; // coincé contre un meuble : il se dégage en marchant, jamais d'un saut
  }
  // une porte devant lui. Ouverte d'un geste quand il marche, à l'épaule quand il court, à la hache quand elle est verrouillée.
  porteur(d, dt) {
    const F = this.F, c = this.c, W = F.V, m = d.milieu(this.pp).setY(d.y + 1.1); let Q = this.pd; if (!Q || Q.d !== d) { Q = this.pd = { d, t: 0, n: F.e.A.entailles[d.nom] || 0 }; if (d.verrou === 'mis') this.bruit('poignee_resiste', m, 'La poignée résiste', 1.2, 18); } Q.t += dt; c.freine(dt); c.face(m, dt, 6); if (d.cible > 1) return;
    if (d.verrou === 'mis') { if (!c.dem.enCoup && Q.t > .8) { c.leve = 0; c.dem.coup('porte', { vitesse: 1.25 }); } return; }
    if (this.enChasse) { const T = W.porteFermee * (1 - .45 * this.colere.n); /* on lui a déjà claqué des portes au nez : il ne perd plus de temps */ if (Q.t > T * .45 && !Q.a) { Q.a = 1; this.bruit('porte_coup', m, 'Il se jette contre la porte', 1.5, 26); d.remue(1); F.secousse(m, .7); } if (Q.t > T) { d.ouvre(7); this.bruit('porte_claque', m, 'La porte cède', 1.5, 26); F.secousse(m, .8); } return; }
    if (Q.t > .7) { d.qui = 'simon'; d.ouvre(.8); d.remue(.6); c.geste('pousse', { masque: 'haut', boucle: false, fondu: .15, sortie: .3 }); this.bruit(d.dehors ? 'porte_grince' : 'porte_pousse', m, 'Une porte s’ouvre lentement', 1, 18); }
  }
  // les instants du geste de hache : dem les annonce, on en tire les conséquences
  surCoup(n, q) {
    const F = this.F, c = this.c; if (this.cercle.surCoup(n, q) || this.colere.surCoup(n, q)) return; if (q === 'siffle') { F.son('hache_siffle', { p: this.tp, v: .9, portee: 14 }); if (n === 'hache') this.surLeve?.(); return; }
    if (n === 'porte') { const Q = this.pd; if (!Q) return; const m = Q.d.milieu(new V()).setY(Q.d.y + 1.2); if (q === 'planté') { Q.n++; F.entaille(Q.d.nom, Q.n); this.bruit('hache_porte', m, 'La hache, dans la porte', 1.8, 34); F.secousse(m, 1); if (Q.n >= F.V.coupsPorte) { this.bruit('porte_eclate', m, 'La porte éclate', 1.8, 34); F.brisePorte(Q.d.nom); } } return; }
    if (q === 'touche') { if (this.coupVide) { this.coupVide(); this.coupVide = null; return; } const J = F.joueur, d = Math.hypot(J.p.x - c.p.x, J.p.z - c.p.z), a = Math.abs(angle(Math.atan2(J.p.x - c.p.x, J.p.z - c.p.z) - c.ry)), ok = d < F.V.portee && a < 1.05 && Math.abs(J.p.y - c.p.y) < 1.2 && F.espace.touche(this.sq.copy(c.p).setY(c.p.y + 1.1), this.pp.copy(J.p).setY(J.p.y + 1)) && this.cercle.entreNous() && (!J.cache || J.vuEntrer);
      if (ok && F.histoire.touche(this.cause)) { this.recT = F.t + F.V.plante; return; } this.bruit('hache_mur', this.tp, 'La hache se plante', 1.5, 24); F.secousse(this.tp, .8); this.recT = F.t + F.V.rate; this.colere.monte(F.V.colere.rate, 'coup dans le vide'); } }
  tourneVers(q) { let t = 0; return dt => { t += dt; this.c.freine(dt); return this.c.face(q, dt, 4) < .12 || t > 1.8; }; }
  regarde(p, duree = 1.4) { this.reg.copy(p); this.c.regard = this.reg; this.teteT = this.F.t + duree; }
  // reste sur place : f(dt, t) à chaque image, jusqu'à la durée ou jusqu'à ce que f rende vrai
  *reste(duree, f) { let t = 0; yield dt => { t += dt; this.c.freine(dt); return f?.(dt, t) || t > duree; }; }
  *scrute(duree, base, r = 1.8) { const o = base.clone(); this.reg.copy(o); this.c.regard = this.reg; this.teteT = this.F.t + duree; yield* this.reste(duree, (dt, t) => { const a = Math.sin(t * .8) * r, dx = o.x - this.c.p.x, dz = o.z - this.c.p.z, l = Math.hypot(dx, dz) || 1; this.reg.set(o.x - dz / l * a, o.y, o.z + dx / l * a); if (Math.abs(a) > r * .7) this.c.face(this.reg, dt, .8); }); this.c.regard = null; }
  *arret(duree) { this.c.chemin = null; this.tEcoute = this.F.t + duree; yield* this.scrute(duree, new V(this.c.p.x + Math.sin(this.c.ry) * 2.5, this.c.p.y + 1.3, this.c.p.z + Math.cos(this.c.ry) * 2.5), 1.6); }

  // ── perception
  // un bruit de rayon r au point p : l'entend-il ?
  entend(p, r, quoi, src) {
    const F = this.F, H = F.histoire; if (!this.actif || r <= 0 || !H.chasseOuverte || this.scene) return false; if (F.t < (this.sourdT || 0) && r < 9 && !this.enChasse) return false; if (!F.acou.entendu(p, r * (F.t < (this.tEcoute || 0) ? 1.3 : 1), this.c.p)) return false; this.mem.ouie = { p: p.clone(), t: F.t, quoi, r, src }; if (this.voit || (this.tache?.prio || 0) >= 4) return true;
    if (this.but === 'voir' && F.t - this.tache.t < 2.5) { this.vq.copy(p); return true; } if (src === 'pas' && F.t < this.calme) return true; F.note('Il a entendu : ' + quoi + '.'); this.veut('voir', 'il a entendu ' + quoi, this.g_vaVoir, 3, p.clone(), src); return true;
  }
  // vrai si, à cet instant, rien ne cache le joueur et qu'il est dans son champ de vision
  voitVraiment() {
    if (!this.actif) return false; const F = this.F, J = F.joueur, c = this.c, W = F.V, o = F.cam.position; c.tete(this.oeil); const dx = o.x - this.oeil.x, dz = o.z - this.oeil.z, d = Math.hypot(dx, dz, o.y - this.oeil.y); this.dj = d; if (J.cache && !J.vuEntrer) return false; if (d > W.vueLampe) return false;
    const a = c.regard ? Math.atan2(c.regard.x - c.p.x, c.regard.z - c.p.z) : c.ry, axe = c.ry + lim(angle(a - c.ry), -1.1, 1.1), lampe = F.O.lt.allumee && F.O.lt.d.dot(this.sq.copy(this.oeil).sub(o).normalize()) > .9, max = lampe ? W.vueLampe : W.vueNoir + (W.vueClair - W.vueNoir) * lim(((F.cl ?? .5) - .06) / .4, 0, 1); this.portee = this.enChasse ? Math.max(max, 12) : max; if (d > this.portee) return false; const dir = Math.atan2(dx, dz); if (d > .9 && Math.abs(angle(dir - axe)) > (d < (J.bas ? 1.3 : 2.2) ? 1.75 : W.cone * DEG / 2) && (J.bas || d > W.coin || Math.abs(angle(dir - c.ry)) > 1.31)) return false; this.sq.set(J.p.x, J.p.y + (J.bas ? .5 : 1.15), J.p.z); return F.espace.voit(this.oeil, o) || F.espace.voit(this.oeil, this.sq);
  }
  percoit(dt) {
    const F = this.F, W = F.V, J = F.joueur, H = F.histoire; if (--this.nv < 0) { this.nv = 2; this.voit = this.voitVraiment(); } if (!H.chasseOuverte || this.scene) { this.jauge = 0; return; }
    if (this.voit) { const k = Math.min(1, this.dj / this.portee), T = W.repereProche + (W.repereLoin - W.repereProche) * k; this.jauge = Math.min(1.3, this.jauge + dt / (T * (J.bas ? 1.6 : 1))); this.mem.vu = { p: J.p.clone(), t: F.t, piece: F.zone }; if (this.jauge > .35 && !this.enChasse && (this.tache?.prio || 0) < 4) { this.regarde(F.cam.position, .6); this.arretT = Math.max(this.arretT, F.t + .25); } } else { const v = this.mem.vu; if (this.jauge > 0 && v && F.t - v.t < .4 && !this.enChasse && !J.cache && !J.bas && this.dj < 4.5 && (this.tache?.prio || 0) < 3) { this.jauge = 0; this.veut('voir', 'il a cru voir quelqu’un', this.g_vaVoir, 3, v.p.clone(), 'vue'); } /* aperçu du coin de l'œil : il s'arrête et se retourne */ this.jauge = Math.max(0, this.jauge - dt / W.oubli); }
    if (this.jauge >= 1 && !this.enChasse && (this.tache?.prio || 0) < 5) this.chasse('vue');
  }
  chasse(cause, o = {}) { this.cause = cause; return this.veut('chasse', { vue: 'il a vu quelqu’un', cachette: 'il a trouvé la cachette', premiere: 'elle a menti', souffle: 'il l’a entendue respirer' }[cause] || cause, this.g_chasse, 5, o); }

  // ── LA RONDE ───────────────────────────────────────────────
  // il éteint la pièce qu'il traverse
  *eteint(g) { const F = this.F, q = INTERRUPTEURS[g], G = F.M.lampes.groupes[g]; if (!q || !G?.actif || G.mort) return; const a = q[3] * DEG, P = new V(q[0] + Math.sin(a) * .5, q[1] - 1.3, q[2] + Math.cos(a) * .5); if (!(yield* this.va(P, null, .3)) || !G.actif) return; this.c.geste('bouton', { masque: 'haut' }); yield .5; G.actif = false; F.e.lampes[g] = false; this.bruit('interrupteur_simon', this.tp, 'Un interrupteur, ' + DE(nomDe(g)), 1, 18); }
  // traverse la maison en éteignant ce qu'il croise (jamais plus d'un petit détour)
  *traverse(q, vit, o) { const F = this.F, fait = new Set(); for (let n = 0; n < 3 && F.e.courant; n++) { const C = this.trouve(q); if (!C) return false; let g = null, a = this.c.p; const vus = [[this.piece, this.c.p]]; for (const b of C) { const l = Math.hypot(b.x - a.x, b.z - a.z), k = Math.ceil(l / .8); for (let i = 1; i <= k; i++) { const x = a.x + (b.x - a.x) * i / k, z = a.z + (b.z - a.z) * i / k, y = a.y + (b.y - a.y) * i / k; vus.push([F.espace.piece(x, z, y + .1), { x, y, z }]); } a = b; } for (const [s, p] of vus) { const i = INTERRUPTEURS[s], G = F.M.lampes.groupes[s]; if (i && G?.actif && !G.mort && !fait.has(s) && Math.hypot(i[0] - p.x, i[2] - p.z) < 4.2) { g = s; break; } } if (!g) break; fait.add(g); yield* this.eteint(g); } return yield* this.va(q, vit, .16, o || {}); }
  // deux ou trois pièces, l'une après l'autre. Il s'arrête, il écoute, parfois il ouvre une armoire.
  *g_ronde(L) { const F = this.F; for (const p of L) { const q = F.espace.hasard(p); if (!q) continue; this.mem.fouilles[p] = F.t; if (!(yield* this.traverse(q))) continue; this.parle(.55); yield* this.arret(2.4 + Math.random() * 2.2); const K = CACHETTES.filter(k => k.piece === p); if (K.length && Math.random() < .42) yield* this.g_cachette(K[Math.random() * K.length | 0]); } }
  // il s'éloigne : on l'entend vivre ailleurs, et l'on souffle
  *g_ailleurs(L) { const F = this.F; for (const p of L) { const q = F.espace.hasard(p); if (!q || !this.dir.absent) return; yield* this.traverse(q); const B = [['armoire_grince', 'Une armoire grince, au loin'], ['hache_mur', 'Un coup, quelque part dans la maison'], ['chaise_racle', 'Une chaise racle le sol'], ['tiroir', 'Un tiroir s’ouvre']][(this.iB = (this.iB || 0) + 1) % 4]; yield* this.arret(3); this.bruit(B[0], this.tp, B[1], 1.4, 34); yield* this.reste(6 + Math.random() * 6, () => !this.dir.absent); } }
  // un bruit : il s'arrête, tourne la tête, puis il y va
  *g_vaVoir(p, src) { const F = this.F, W = F.V; this.vq = p; this.regarde(p, 1.2); yield* this.reste(.8, dt => { this.c.face(p, dt, 1.8); }); this.regarde(p, 2); const q = this.vq.clone(); q.y = F.espace.hauteur(q.x, q.z, q.y); yield* this.va(q, () => W.alerte * this.allonge(), src && F.sources[src] ? .95 : .5); if (src && F.sources[src]?.on) { yield this.tourneVers(p); yield* this.reste(1.1, () => { this.regarde(p, .5); }); this.c.geste('bouton', { masque: 'haut' }); yield .4; if (F.sources[src].on) F.source(src, false, 'simon'); this.mem.sources[src] = (this.mem.sources[src] || 0) + 1; } this.parle(.6); yield* this.arret(3 + Math.random() * 1.5); const K = CACHETTES.filter(k => k.piece === this.piece); if (K.length && src === 'cachette') yield* this.g_cachette(K.sort((a, b) => Math.hypot(a.p[0] - q.x, a.p[1] - q.z) - Math.hypot(b.p[0] - q.x, b.p[1] - q.z))[0]); else if (K.length && Math.random() < .3) yield* this.g_cachette(K[Math.random() * K.length | 0]); }
  // le courant est revenu : il va le couper
  *g_tableau() { const F = this.F, p = new V(...LIEUX.tableau.p), q = new V(p.x + .75, 0, p.z); if (!(yield* this.va(q, () => F.V.alerte * this.allonge(), .3))) return; yield this.tourneVers(p); this.c.geste('bouton', { masque: 'haut' }); yield .5; if (F.e.courant) F.histoire.courant(false, 'simon'); yield* this.arret(3); }
  // il sort derrière elle
  *g_sort(q) { const F = this.F; yield* this.va(q, () => F.zone === 'dehors' ? F.V.alerte * 1.6 : F.V.alerte, 1.2, { tant: () => !this.voit }); yield* this.arret(2.5); }

  // ── LES CACHETTES ──────────────────────────────────────────
  // où il se plante devant une cachette : assez loin pour qu'on le voie, de l'intérieur ; du côté ouvert d'un lit
  devantLui(k) { return this.F.devantCachette({ ...k, ry: k.cote ?? k.ry }, k.cote === undefined ? 1.3 : 1.6); }
  dedansK(k) { const c = this.F.joueur.cache; return !!c && c.nom === k.id; }
  // il s'approche, il écoute. Un souffle, et il ouvre. Rien : il s'en va… sauf si l'on s'est trop servi de cet endroit.
  *g_cachette(k, o = {}) {
    const F = this.F, W = F.V, J = F.joueur, H = F.histoire, y = k.piece === 'grenier' ? E2 : PIECES[k.piece].y, q = new V(k.p[0], y + 1, k.p[1]), P = this.devantLui(k); if (!(yield* this.va(P, o.vite ? W.course : null, .25, { garde: true }))) return; yield this.tourneVers(q); if (o.sur && this.dedansK(k)) { yield* this.tire(k); return; }
    const la = this.dedansK(k), n = this.mem.caches.filter(x => x === k.id).length; this.teteBasse = k.type === 'lit' ? .55 : null; this.regarde(q, 9); this.c.traque = 1; if (la) { H.ecouteCachette(k, this); if (o.main) { yield 1; this.c.geste('tient', { masque: 'haut', fondu: .5 }); const K = F.cachK[k.id]; if (K) K.but = Math.min(1, K.but + .12); F.son('doigt_metal', { p: q, v: .9 }); F.peur.sursaut(.35); } }
    let bruit = 0, T = W.attend[0] + Math.random() * (W.attend[1] - W.attend[0]); if (o.main) T += .8; let pris = false; yield* this.reste(T, dt => { this.regarde(q, .5); if (!this.dedansK(k)) return la; if (H.retient) bruit = Math.max(0, bruit - dt * .5); else bruit += dt; if (bruit > W.tolere) pris = true; return pris; }); this.c.traque = 0; this.c.stop('tient', .4); this.teteBasse = null; if (la) H.finEcoute();
    if (la && !this.dedansK(k)) return; // elle est sortie : il la voit, la poursuite prend le relais
    if (la && (pris || n >= 3 && Math.random() < W.fouille[2])) { this.cause = pris ? 'souffle' : 'souvent'; yield* this.tire(k); return; }
    if (la) { this.mem.calmeK = F.t; this.dir.M = Math.max(0, this.dir.M - 20); yield* this.reste(.5); this.dir.eloigne(16 + Math.random() * 10); return; } F.ouvreCachette(k, true); yield* this.reste(1.6, () => { this.regarde(q, .5); }); }
  // il l'arrache à sa cachette : un coup, pas deux
  *tire(k) { const F = this.F, J = F.joueur, c = this.c, T = this.tache; if (T) T.prio = 6; F.ouvreCachette(k, true); this.voit = true; this.jauge = 1.2; J.vuEntrer = true; c.regard = F.cam.position; c.tend = 1; F.peur.sursaut(1, 2); yield* this.reste(.35, dt => { c.face(J.p, dt, 9); J.regarde(this.tp, dt, 10); }); c.tend = 0; if (F.histoire.touche(this.cause || 'cachette', true)) { this.recT = F.t + F.V.plante; yield* this.reste(F.V.plante); } this.cause = 'cachette'; if (T) T.prio = 4; if (this.voit && F.histoire.chasseOuverte) this.chasse('vue'); }

  // ── LA POURSUITE ───────────────────────────────────────────
  *g_chasse(o = {}) {
    const F = this.F, W = F.V, c = this.c, J = F.joueur, H = F.histoire, E = F.espace; F.evt('chasse', this.cause); c.regard = F.cam.position; this.jauge = 1.2; const K = this.cercle; K.oublie();
    if (!o.premiere && F.t - (this.finT ?? -99) > 6) { c.traque = 1; F.peur.vuPar(); yield* this.reste(W.fige * (1 - .5 * this.colere.n), dt => { c.face(J.p, dt, 7); if (this.voit) c.regard = F.cam.position; }); c.traque = 0; } F.peur.poursuit(true); this.su.copy(J.p); let rond = null, rep = null, tr = 0, perdu = 0, t = 0, fin = null; const dir = new V();
    try { do { rond = rep = null; if (!K.enMain) yield* K.reprendArme(); // sa hache est plantée quelque part : elle d'abord
      yield dt => {
        t += dt; tr -= dt; const d = Math.hypot(J.p.x - c.p.x, J.p.z - c.p.z), haut = Math.abs(J.p.y - c.p.y), vit = (o.premiere ? W.premiere : this.dedans ? W.course : W.courseDehors) * H.elan() * (o.premiere ? 1 : this.colere.foulee);
        if (this.voit) { perdu = 0; this.su.copy(J.p); dir.copy(J.v); c.regard = F.cam.position; } else { perdu += dt; const m = this.mem.ouie; if (m && F.t - m.t < .3 && m.src === 'pas') { this.su.copy(m.p); perdu = Math.min(perdu, .9); } else if (perdu < .8 && !J.cache) this.su.copy(J.p); if (perdu > .3 && c.regard === F.cam.position) c.regard = null; }
        c.tend = d < 3 && this.voit ? 1 : 0; c.leve = d < 3.6 && this.voit && !this.occupe ? 1 : 0; if (this.occupe && !this.pd) { c.vit = 0; const k = c.dem.enCoup; if (d > .8) { const s = Math.sin(c.ry), z = Math.cos(c.ry); c.v.set(s * .9, 0, z * .9); E.bouge(c, dt); } else c.freine(dt); if ((this.tCoup = (this.tCoup || 0) + dt) < .42) c.face(J.p, dt, 5); return false; } this.tCoup = 0;
        if (F.t < this.recT) { c.freine(dt); if (F.t > this.recT - .5 && this.voit) c.face(J.p, dt, 5); return false; }
        if (J.cache && J.vuEntrer) { const k = J.cache.k; if (k) { fin = 'cachette'; return true; } } const libre = haut < 1 && E.touche(this.sq.copy(c.p).setY(c.p.y + 1.1), this.pp.copy(J.p).setY(J.p.y + 1)) && K.entreNous(); if (!J.cache && this.voit && d < W.armes && libre) { this.cause ||= 'course'; c.leve = 0; c.dem.coup('hache', { vitesse: 1.12 }); return false; }
        if (!this.pd && !o.premiere && (rond = K.vu(dt))) return true; // elle tourne autour d'un meuble : il change de méthode
        if (!this.pd && !o.premiere && (rep = this.colere.vu(dt))) return true; // une grande boucle, une longue fuite, un autre étage : il s'adapte
        if (tr <= 0 && !this.pd) { tr = .22; this.q = this.su.clone(); const C = K.chemin(this.su) || this.trouve(this.su); if (C) c.chemin = C; else perdu += .3; } const arr = this.marche(dt, vit, .3, { garde: true }); if (t > W.poursuiteMax * (1 + .8 * this.colere.n) && d > 3.5) return true; return !this.voit && (arr && perdu > W.perdu || perdu > 6);
      }; if (rond) { yield* K.repond(rond); tr = perdu = 0; } if (rep) { yield* this.colere.repond(rep); tr = perdu = 0; c.regard = F.cam.position; } } while (rond || rep);
    } finally { c.leve = c.tend = 0; c.traque = 0; F.peur.poursuit(false); this.finT = F.t; }
    if (fin === 'cachette') { const k = J.cache?.k; if (k) { this.cause = 'cachette'; yield* this.g_cachette(k, { sur: true, vite: true }); } return; }
    F.evt('perdu'); this.jauge = 0; const p = this.su.clone(), v = dir.clone(); this.mem.vu = null; this.tache.nom = 'cherche'; this.tache.prio = 4; yield* this.g_cherche(p, v); }
  // il l'a perdue : il s'arrête, il écoute, il fouille autour, puis il laisse tomber
  *g_cherche(p, v) {
    const F = this.F, W = F.V, J = F.joueur, t0 = F.t, fin = () => F.t - t0 > W.cherche; this.F.histoire.perdue(); if (v?.lengthSq() > .1) this.regarde(new V(p.x + v.x * 2, p.y + 1.3, p.z + v.z * 2), 2); yield* this.arret(2.2); this.parle(.8); const z = this.piece, R = [z, ...(VOISINES[z] || [])], K = CACHETTES.filter(k => R.includes(k.piece)).sort((a, b) => Math.hypot(a.p[0] - p.x, a.p[1] - p.z) + (a.piece === z ? 0 : 3) - Math.hypot(b.p[0] - p.x, b.p[1] - p.z) - (b.piece === z ? 0 : 3)); let n = 0;
    for (const k of K) { if (fin() || n >= 2) break; const la = this.dedansK(k), u = this.mem.caches.filter(x => x === k.id).length, r = la ? W.fouille[lim(u - 1, 0, 2)] : .5; if (Math.random() > r) continue; n++; yield* this.g_cachette(k); } while (!fin()) { const q = F.espace.hasard(R[Math.random() * R.length | 0]); if (!q) break; yield* this.va(q, W.alerte); yield* this.arret(2); } this.calme = F.t + 5; this.dir.M = Math.max(this.dir.M, 60); if (Math.random() < .6) this.dir.eloigne(); }

  // ── que faire maintenant ? Le directeur propose des pièces, jamais un endroit
  decide() {
    const F = this.F, H = F.histoire, e = F.e; if (!H.chasseOuverte || H.fini || H.pris || this.scene) return; if (!this.cercle.enMain) return this.veut('reprend', 'il va reprendre sa hache', function* () { yield* this.cercle.reprendArme(); }, 3); if (e.courant && F.t > (this.tabT || 0)) { this.tabT = F.t + 30; return this.veut('tableau', 'le courant est revenu', this.g_tableau, 2); }
    if (F.zone === 'dehors' && H.dehors) return this.veut('sort', 'la porte est ouverte', this.g_sort, 2, H.dehors); if (this.dir.absent) return this.veut('ailleurs', 'il cherche plus loin', this.g_ailleurs, 1, this.dir.zone()); return this.veut('ronde', 'il fait le tour', this.g_ronde, 1, this.dir.zone()); }
  // une radio, un robinet, une télé : il finit par l'entendre
  sources() { const F = this.F; if (F.t < (this.srcT || 0) || (this.tache?.prio || 0) >= 3) return; this.srcT = F.t + 1; for (const n in F.sources) { const s = F.sources[n]; if (s.on && s.def && F.t - s.depuis > 1.2 && (this.mem.sources[n] || 0) < 4 && F.acou.entendu(s.p, (s.def.r || 8) * 1.2, this.c.p)) { this.mem.ouie = { p: s.p.clone(), t: F.t, quoi: n, src: n }; F.note('Il va éteindre : ' + n + '.'); this.veut('voir', 'du bruit : ' + n, this.g_vaVoir, 3, s.p.clone(), n); return; } } }
  maj(dt) { if (!this.actif) { this.presence(dt); this.dir.maj(dt); this.dj = 99; return; } this.percoit(dt); if (this.F.histoire.chasseOuverte && !this.scene) { this.dir.maj(dt); this.sources(); } if (!this.tache) this.decide(); this.fils.maj(dt); if (!this.actif) return; if (!this.fils.actif('agit')) this.c.freine(dt); this.ecarte(dt); this.presence(dt); if (this.neuf) { this.neuf = false; this.tasse(10); } this.c.maj(dt); this.c.tete(this.tp); this.cercle.maj(dt); this.colere.maj(dt); }
}
export { etageDe };
