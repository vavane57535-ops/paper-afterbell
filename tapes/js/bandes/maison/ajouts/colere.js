// La colère de Simon. Elle monte quand on se moque de lui, elle se voit et s'entend sur lui, et elle lui donne des idées :
// couper par l'autre côté et attendre à l'angle, passer à travers un plancher, charger tête baissée et plaquer contre un mur.
// Jamais deux fois la même réponse de suite. Tout s'annonce, tout s'esquive. Tourner autour d'un meuble (cercle.js) en est un cas.
import * as THREE from 'three';
import { reglages as R, nomTouche } from '../../../noyau/reglages.js';
import { Forme } from '../../../noyau/geo.js';
import { papier } from '../../../noyau/papier.js';
import { V, borne, lisse, mel } from './outils.js';
import { poing } from './tenus.js';
const TOUR = 2 * Math.PI, ang = a => { a = (a + Math.PI) % TOUR; return (a < 0 ? a + TOUR : a) - Math.PI; }, plat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const NOTES = { coupe: 'Il ne suit plus : il coupe par l’autre côté.', trou: 'Il ne prend pas l’escalier.', charge: 'Il baisse la tête et charge.', lance: 'Il lance sa hache.' };
const PASSE = b => b.leger || !!b.porte;

export class Colere {
  constructor(S) { this.S = S; this.F = S.F; this.F.regles = R; this.u = new V(); this.w = new V(); this.gorge = new V(); this.faits = []; this.force = null; this.remet(); }
  get W() { return this.F.V.colere; }
  // une partie neuve, une reprise, une mort : il ne se souvient de rien
  remet() {
    this.lache(); this.n = 0; this.pic = 0; this.chemin = []; this.arc = 0; this.boucle = null; this.fuite = this.etageT = this.tr = this.ts = 0; this.libreT = this.chargeT = this.prisT = this.trouT = this.chasT = this.feinteT = this.sortieT = this.cogneT = this.lourdT = -99;
    this.enCours = null; this.vides = 0; this.videT = -99; this.devantT = -99; this.cache = false; this.discret = false; this.t0 = this.F.t || 0; this.dir = null; if (this.S.c?.dem) this.S.c.dem.rage = 0;
  }
  // ── CE QUI L'ÉNERVE ────────────────────────────────────────
  monte(k, quoi) { const F = this.F, a = this.n; if (!F.histoire?.chasseOuverte || this.S.scene) return; this.n = Math.min(1, a + k); if (/vide|feinte/.test(quoi)) { this.vides = F.t - (this.videT ?? -99) < 7 ? (this.vides || 0) + 1 : 1; this.videT = F.t; if (this.vides > 1) this.S.recT = Math.max(this.S.recT, F.t) + .7; } (this.causes ||= []).push([+F.t.toFixed(1), quoi, +this.n.toFixed(2)]); if (this.causes.length > 40) this.causes.shift(); if (this.n > this.pic + .3) { this.pic = this.n; this.cogneT = Math.min(this.cogneT, F.t); this.S.bruit('tueur_expire', this.S.tp, 'Il s’énerve', .9 + .5 * this.n, 18); } }
  porteClaquee(p) { const S = this.S; if ((S.enChasse || S.voit) && plat(p, S.c.p) < 5 && Math.abs(p.y - 1 - S.c.p.y) < 1.5) this.monte(this.W.porte, 'porte claquée'); }
  maj(dt) {
    const F = this.F, S = this.S, J = F.joueur, c = S.c, W = this.W, H = F.histoire; if (!H.chasseOuverte || S.scene || !S.actif) { this.boucle = null; return; } const ch = S.enChasse, court = !J.cache && J.allure === 'course' && J.vit > 2.6;
    if (ch) { this.chasT = F.t; this.n = Math.min(1, this.n + dt * (W.poursuite + (court ? W.course : 0))); this.fuite = court ? this.fuite + dt : Math.max(0, this.fuite - dt * 2.5); this.feintes(); } else { this.fuite = 0; const s = F.t - this.chasT; if (s > 5) { this.n = Math.max(0, this.n - dt * W.oubli * (S.but === 'cherche' ? .5 : 1)); this.pic = Math.min(this.pic, this.n); } }
    // sortir d'une cachette en courant, sous son nez
    if (this.cache && !J.cache) this.sortieT = F.t; this.cache = !!J.cache; if (court && F.t - this.sortieT < 1.6 && F.t - this.sortieT > 0) { this.sortieT = -99; if (S.dj < 8 && (S.voit || ch)) this.monte(W.sortie, 'sortie de cachette'); }
    if ((this.ts -= dt) < 0) { this.ts = .2; this.suit(); if (!ch) this.surprend(); }
  }
  // une feinte : elle était devant lui, tout près, et la voilà dans son dos
  feintes() { const F = this.F, S = this.S, J = F.joueur, c = S.c, d = plat(J.p, c.p); if (d > 3 || J.cache || Math.abs(J.p.y - c.p.y) > .7) return; const e = Math.abs(ang(Math.atan2(J.p.x - c.p.x, J.p.z - c.p.z) - c.ry)); if (e < .75) this.devantT = F.t; else if (e > 1.75 && F.t - this.devantT < .9 && J.vit > 1.8 && F.t - this.feinteT > 1.6) { this.feinteT = F.t; this.monte(this.W.feinte, 'feinte'); } }
  // le chemin de la joueuse, tous les vingt-cinq centimètres : dès qu'il se referme sur lui-même, c'est une boucle, petite ou grande
  suit() {
    const F = this.F, J = F.joueur, C = this.chemin; if (J.cache || F.t - this.chasT > (this.boucle || this.arc - (C[0]?.s ?? 0) > 30 ? 40 : 12)) { C.length = 0; this.boucle = null; return; } const der = C[C.length - 1], d = der ? plat(der, J.p) : 0; if (der && (d > 2.5 || Math.abs(der.y - J.p.y) > 1.6)) { C.length = 0; this.boucle = null; } else if (der && d < .25) return; this.arc += d; const q = { x: J.p.x, z: J.p.z, y: J.p.y, s: this.arc, t: F.t, dx: der ? (J.p.x - der.x) / (d || 1) : 0, dz: der ? (J.p.z - der.z) / (d || 1) : 0 }; C.push(q); if (C.length > 420) C.shift();
    let L = 0; const B = this.boucle; for (let i = C.length - 1; i >= 0; i--) { const p = C[i], l = q.s - p.s; if (l < 7) continue; if (l > 120) break; if (Math.abs(p.y - q.y) > .6 || p.dx * q.dx + p.dz * q.dz < .1 || Math.hypot(p.x - q.x, p.z - q.z) > (B ? 1.7 : 1.25)) continue; if (B && Math.abs(l / B.L - 1) > .35 || !B && this.aire(i) < .018 * l * l) continue; L = l; break; }
    if (B) { if (L) { B.vu = F.t; const n = (q.s - B.s0) / B.L; if (n >= B.n + 1) { B.n++; this.monte(this.W.tour, 'boucle de ' + B.L.toFixed(0) + ' m, tour ' + B.n); } B.tours = n; } else if (F.t - B.vu > 1.7) this.boucle = null; }
    else if (L) { this.boucle = { L, s0: q.s - L, n: 1, tours: 1, vu: F.t }; this.monte(this.W.tour, 'boucle de ' + L.toFixed(0) + ' m'); }
  }
  aire(i) { const C = this.chemin; let a = 0; for (let k = i, n = C.length; k < n; k++) { const p = C[k], q = C[k + 1 < n ? k + 1 : i]; a += p.x * q.z - q.x * p.z; } return Math.abs(a) / 2; }

  // elle court, encore et encore, et il enrage : il allonge la foulée, sans jamais la dépasser tout à fait
  get foulee() { return 1 + this.W.foulee * this.n * lisse(borne((this.fuite - 3) / 5)); }

  // deux coups dans le vide de suite : il ne frappera pas une troisième fois de la même façon
  get moque() { return this.vides >= 2 && this.F.t - this.videT < 4; }

  // ── CE QUI SE VOIT ET S'ENTEND ─────────────────────────────
  // épaules hautes, torse en avant, souffle court, pas lourds ; et la hache cogne le mur qu'il longe
  presence(dt) {
    const F = this.F, S = this.S, c = S.c, n = S.scene || F.histoire.pris ? 0 : this.n; if (!c.dem) return; c.dem.rage = n; if (S.souffleS && !S.souffleS.mort) { S.souffleS.v *= (1 + .7 * n) * (this.discret ? .35 : 1); const s = S.souffleS, r = 1 + .30 * n; if (s.src && !F.sons.gele && Math.abs((this.ry || 1) - r) > .03) { this.ry = r; s.rythme = r; s.src.playbackRate.setTargetAtTime?.(r, F.sons.ctx.currentTime, .4); } } if (this.discret && S.racleV) S.racleV.v = 0;
    if (n < .35 || this.discret || S.muet || F.t < this.cogneT || !S.cercle.enMain || c.dem.enCoup || S.pd || c.vit < .3 || this.enCours || c.leve || (S.tache?.prio || 0) > 5) return; const x = -Math.cos(c.ry), z = Math.sin(c.ry), r = F.espace.rayon(this.u.set(c.p.x, c.p.y + 1.15, c.p.z), this.w.set(x, 0, z), 1.15, 'corps'); if (!r || !['mur', 'bois', 'porte'].includes(r.b.son)) { this.cogneT = F.t + .2; return; } this.cogneT = F.t + mel(4.2, 1.7, n) * (.8 + .5 * Math.random()); this.pMur = new V(c.p.x + x * r.d, c.p.y + 1.2, c.p.z + z * r.d); this.dMur = new V(x, 0, z); c.dem.coup('cogne', { vitesse: 1.1 });
  }
  surCoup(nom, q) { const F = this.F; if (nom === 'cogne') { if (q === 'touche' && this.pMur) { const p = this.pMur; this.S.bruit('hache_mur', p, 'Sa hache cogne le mur', .9 + .6 * this.n, 26); F.secousse(p, .45); if (this.S.dj < 9) this.S.cercle.jaillit(p, this.dMur, 'mur'); } return true; } return ['appui', 'sonne', 'etrangle', 'repousse'].includes(nom); }
  // l'image pendant la prise : les bords se ferment, les couleurs partent
  image(I) { const p = this.prise, k = p?.nuit || 0; if (k <= 0) return; I.vignette += 1.1 * k * k; I.sature *= 1 - .7 * k; I.expo *= 1 - .35 * k * k; I.flou = Math.max(I.flou || 0, .55 * k); this.flou = true; }

  // ── QUE FAIRE ? ────────────────────────────────────────────
  get pret() { const F = this.F, S = this.S, H = F.histoire; return H.chasseOuverte && !S.scene && !S.pd && !S.occupe && !H.cogneur && (F.t > S.recT || this.moque) && F.t > this.libreT && S.cercle.enMain && !F.trous?.suite && !S.c.vy; }
  // à chaque image de la poursuite : la réponse qu'il choisit, ou null
  vu(dt) {
    const F = this.F, S = this.S, J = F.joueur, c = S.c, W = this.W, K = S.cercle; const dy = Math.abs(J.p.y - c.p.y); this.etageT = dy > 1.9 && !J.cache ? this.etageT + dt : 0; if ((this.tr -= dt) > 0 && !(this.moque && this.tr < .12)) return null; this.tr = .12; if (!this.pret || J.cache) return null; const non = q => q === K.dernier && F.t - (this.repT ?? -99) < W.memoire || this.force && this.force !== q; const assez = this.n > W.seuil || this.fuite > W.ligne && this.n > W.seuil * .5 || this.boucle && this.boucle.tours >= W.tours, sauve = F.t < F.histoire.saufT || F.t - this.t0 < W.sauf, jet = () => assez && !sauve && !non('lance') && this.fuite > 2 && dy < 2.4 && plat(J.p, c.p) > 3 && K.peutLancer(); // il s'interdit deux fois la même réponse de suite, mais pas pour toute la nuit
    if (dy > 1.9) { if (this.etageT > W.etage && !non('trou')) { this.tr = .5; const t = this.parTrou(); if (t) return { quoi: 'trou', q: t }; } return jet() ? { quoi: 'lance' } : null; } if (dy > .5) return jet() ? { quoi: 'lance' } : null; const B = this.boucle;
    if (B && B.L >= 13 && B.tours >= W.tours && !non('coupe')) { this.tr = .3; const q = this.embuscade(); if (q) return { quoi: 'coupe', q }; }
    if (!assez || sauve) return null;
    if (!non('charge') && F.t - this.chargeT > W.entreCharges && this.ligne()) return { quoi: 'charge' }; if (jet()) return { quoi: 'lance' }; return null;
  }
  *repond(r) {
    const F = this.F, S = this.S, K = S.cercle, c = S.c; K.dernier = r.quoi; this.repT = F.t; this.enCours = r.quoi; this.vides = 0; this.faits.push({ quoi: r.quoi, t: F.t, n: +this.n.toFixed(2) }); F.note(NOTES[r.quoi]); c.leve = c.tend = 0; S.pd = null; try { if (r.quoi === 'lance') { K.enCours = 'lance'; try { yield* K.lance(); } finally { K.enCours = null; K.surPart = null; } } else yield* this[r.quoi](r.q); } finally { this.enCours = null; this.discret = false; c.passe = PASSE; S.teteBasse = null; } this.libreT = F.t + W_(this) * (1 - .4 * this.n); this.fuite = 0; this.n = Math.max(0, this.n - .08); K.oublie();
  }

  // ── 1. COUPER PAR L'AUTRE CÔTÉ ─────────────────────────────
  // un point de sa boucle, après un angle, où il peut être avant elle
  embuscade() {
    const F = this.F, S = this.S, B = this.boucle, C = this.chemin, E = F.espace, der = C[C.length - 1], a = p => new V(p.x, p.y + 1.35, p.z); let essais = 0; const v = Math.max(2.4, Math.min(4, F.joueur.vit || 4)); const pas = Math.max(1.2, B.L / 40), V0 = S.dedans ? F.V.course : F.V.courseDehors; let k = 0; while (k < C.length && C[k].s < der.s - B.L + 6) k++; let vieux = null;
    for (; k < C.length && essais < 5; k++) { const p = C[k], u = p.s - (der.s - B.L); if (u > B.L - 3) break; if (vieux && p.s - vieux.s < pas || plat(p, this.S.c.p) / V0 > u / v) continue; vieux = p; let i = k; while (i > 0 && p.s - C[i].s < 2.9) i--; const q = C[i], P = E.case(p.x, p.z, p.y, 2, 1); if (P < 0 || E.touche(a(q), a(p)) || E.touche(a(der), a(p))) continue; essais++; const pt = E.point(P), T = S.trouve(pt), tj = u / v; if (!T) continue; const ts = T.long / V0 + .35; if (ts < tj + .1) return { p: pt, vers: new V(q.x, q.y + 1.3, q.z), eta: tj }; }
    return null;
  }
  *coupe(q) {
    const F = this.F, S = this.S, c = S.c, J = F.joueur, E = F.espace, W = this.W; let t = 0; const pres = () => S.voit && !J.cache && Math.abs(J.p.y - c.p.y) < .6 && plat(J.p, c.p) < 3.3; this.discret = true; F.peur.poursuit(false); c.regard = null; S.q = q.p.clone(); c.chemin = S.trouve(q.p); let sur = false;
    yield dt => { t += dt; if (t > .6 && pres()) return sur = true; if (t < .25) { c.freine(dt); return false; } return S.marche(dt, S.dedans ? F.V.course : F.V.courseDehors, .15, { garde: true }) || t > q.eta + 2.5; }; c.chemin = null; this.poste = c.p.clone();
    if (!sur) { let u = 0, vue = 0, dv = 99; c.regard = q.vers; yield dt => { u += dt; c.freine(dt); c.face(q.vers, dt, 6); const d = plat(J.p, c.p); vue = S.voit && d > dv - .01 ? vue + dt : Math.max(0, vue - dt); dv = d; /* elle l'a vu, elle ne vient pas : inutile d'attendre */ return sur = pres(), sur || J.cache || vue > .9 || u > W.attend + Math.max(0, q.eta - t); }; } this.discret = false; F.peur.poursuit(true);
    if (!sur) { S.jauge = 1; return; } // elle est passée ailleurs : il repart de ce qu'il sait
    c.regard = F.cam.position; c.leve = 1; S.bruit('simon_leve', S.tp, 'Il était là', 1.6, 20); F.peur.sursaut(.7, 2); yield* S.reste(W.surgit, dt => { c.face(J.p, dt, 10); }); c.leve = 0; if (plat(J.p, c.p) < 3 && Math.abs(J.p.y - c.p.y) < 1) { S.cause = 'coupe'; c.dem.coup('hache', { vitesse: 1.15 }); yield dt => { c.freine(dt); return !c.dem.enCoup; }; S.cause = 'course'; }
  }

  // ── 2. À TRAVERS LE PLANCHER ───────────────────────────────
  // seulement s'il sait à peu près où elle est, et si c'est vraiment plus court que l'escalier
  parTrou() {
    const F = this.F, S = this.S, J = F.joueur, c = S.c, W = this.W, T = F.trous, v = S.mem.vu, o = S.mem.ouie; if (!T || J.cache || F.t - this.trouT < W.entreTrous || !(v && F.t - v.t < 4 || o && F.t - o.t < 3)) return null; const sens = c.p.y > J.p.y ? 'bas' : 'haut', p = J.p.clone().addScaledVector(J.v, .7); if (T.liste?.length >= T.max) return null; const t = T.possible(p, sens) || T.possible(J.p, sens, { loin: 5 }); if (!t) { this.trouT = F.t - W.entreTrous + 2; return null; } const A = S.trouve(t.depart), B = S.trouve(J.p); if (!A || A.long > 11 || B && B.long < A.long + mel(5, 2, this.n)) { this.trouT = F.t - W.entreTrous + 1.2; return null; } return t;
  }
  *trou(t) { const F = this.F, S = this.S; this.trouT = F.t; const r = yield* F.trous.perce(t); this.trouT = F.t; S.su.copy(F.joueur.p); this.dernierTrou = r; if (r.ouvert) S.jauge = 1.3; }
  // il la cherche, il entend courir au-dessus ou au-dessous de lui, et il est déjà en colère : il ne prend pas l'escalier
  surprend() {
    const F = this.F, S = this.S, J = F.joueur, W = this.W, o = S.mem.ouie; if (F.t < (this.surT || 0) || this.n < W.surprise || !this.pret || (S.tache?.prio || 0) > 4 || J.cache || J.bas) return; this.surT = F.t + 1; const B = this.boucle, Q = this;
    if (B && B.L >= 13 && S.but !== 'coupe' && S.cercle.dernier !== 'coupe' && Math.abs(J.p.y - S.c.p.y) < .6) { const q = this.embuscade(); if (q) return S.veut('coupe', 'elle tourne en rond : il l’attend', function* () { S.tache.prio = 5; yield* Q.repond({ quoi: 'coupe', q }); if (S.voit) { S.tache.prio = 4; S.chasse('vue'); } }, 4); }
    if (Math.abs(J.p.y - S.c.p.y) < 1.9 || !o || F.t - o.t > 1.5 || o.src === 'pas' && J.allure !== 'course' || S.cercle.dernier === 'trou') return; const t = this.parTrou(); if (!t) return;
    S.veut('trou', 'il l’a entendue courir de l’autre côté du plancher', function* () { S.tache.prio = 5; yield* Q.repond({ quoi: 'trou', q: t }); if (S.voit) { S.tache.prio = 4; S.chasse('vue'); } }, 4);
  }

  // ── 3. LA CHARGE ───────────────────────────────────────────
  // rien entre eux, tout à plat, ni trop près ni trop loin
  ligne() {
    const F = this.F, S = this.S, J = F.joueur, c = S.c, E = F.espace, G = E.G, I = E.iles(), d = plat(J.p, c.p), W = this.W; if (!S.voit || d < (this.moque ? W.pres : W.de) || d > W.a || J.bas && d < 4) return false; for (let s = .2; s < d - .3; s += .2) { const k = s / d, X = Math.floor((mel(c.p.x, J.p.x, k) - G.x0) / G.pas), Z = Math.floor((mel(c.p.z, J.p.z, k) - G.z0) / G.pas), n = E.voisin(X * G.nz + Z, c.p.y); if (n < 0 || Math.abs(G.h[n] - c.p.y) > .16) return false; } return E.touche(this.u.copy(c.p).setY(c.p.y + .7), this.w.copy(J.p).setY(J.p.y + .7));
  }
  *charge() {
    const F = this.F, S = this.S, c = S.c, J = F.joueur, E = F.espace, W = this.W, y0 = c.p.y; c.chemin = null; c.regard = F.cam.position; this.chargeT = F.t; S.teteBasse = .75; c.dem.coup('appui', { vitesse: .72 / W.annonce }); S.bruit('tueur_expire', S.tp, 'Il baisse la tête', 1.7, 26); let pied = 0;
    yield* S.reste(W.annonce, (dt, t) => { c.face(J.p, dt, 9); if (!pied && t > W.annonce * .55) { pied = 1; S.bruit('main_abat', c.p, 'Il prend appui', 1.5, 24); F.secousse(c.p, .5); } });
    c.dem.g = null; c.passe = b => b.leger || b.porte?.cible > .9 && b.porte.a > .5; let a = c.ry, v = 2, t = 0, bute = 0, passe = 0, fin = null, prox = 99; this.enCharge = true; F.son('simon_voit', { p: S.tp, v: .7, portee: 22 });
    try { yield dt => {
      t += dt; v = Math.min(W.vite, v + dt * 24); const d = plat(J.p, c.p), e = ang(Math.atan2(J.p.x - c.p.x, J.p.z - c.p.z) - a), la = !J.cache && !J.fige && Math.abs(J.p.y - c.p.y) < .8; prox = Math.min(prox, d); if (la && d > W.fixe && Math.abs(e) < 1.2) a += borne(e, -W.virage * dt, W.virage * dt); c.ry = a; c.vit = v; c.v.set(Math.sin(a) * v, 0, Math.cos(a) * v); const x = c.p.x, z = c.p.z; S.teteBasse = .75; c.regard = null; c.leve = 0; c.tend = d < 3 ? 1 : 0;
      E.bouge(c, dt); const av = (c.p.x - x) * Math.sin(a) + (c.p.z - z) * Math.cos(a); if (c.vy || Math.abs(c.p.y - y0) > .45) { fin = 'chute'; return true; } if (la && plat(J.p, c.p) < W.touche && Math.abs(e) < 1.15 && d * Math.abs(Math.sin(e)) < W.large) { fin = 'touche'; return true; } bute = av < v * dt * .5 ? bute + dt : 0; if (bute > .03) { fin = 'percute'; return true; } if (!la || Math.abs(e) > 1.3 || d > prox + .7) passe += v * dt; if (passe > W.depasse || t > W.duree) { fin = 'rate'; return true; } return false;
    }; } finally { this.enCharge = false; c.passe = PASSE; c.v.set(0, 0, 0); S.teteBasse = null; c.tend = 0; this.chargeT = F.t; } this.finCharge = fin;
    if (fin === 'touche') { c.vit = 0; if (F.t - this.prisT > W.entrePrises && !F.histoire.pris && F.t > F.histoire.saufT) yield* this.plaque(a); else this.renverse(a); return; }
    if (fin === 'chute') { let t = 0; const vx = Math.sin(a) * 1.6, vz = Math.cos(a) * 1.6; yield dt => { t += dt; if (c.vy) { c.vit = 0; c.v.set(vx, 0, vz); F.espace.bouge(c, dt); } else c.freine(dt); return !c.vy || t > 3; }; /* l'élan le jette dans le trou : il tombe pour de bon */ S.recT = F.t + .6; return; }
    this.monte(W.rate, 'charge ratée'); if (fin === 'rate') { c.dem.coup('repousse', { vitesse: 1.2 }); S.bruit('pas_tueur_bois', c.p, 'Il dérape', 1.6, 24); let u = 0; yield dt => { u += dt; v *= Math.exp(-7 * dt); c.v.set(Math.sin(a) * v, 0, Math.cos(a) * v); E.bouge(c, dt); c.v.set(0, 0, 0); return u > .85; }; return; }
    // le mur, la porte ou le meuble : tout le corps y passe, et il reste sonné
    c.vit = 0; const o = this.u.copy(c.p).setY(c.p.y + .75), dir = new V(Math.sin(a), 0, Math.cos(a)), r = E.rayon(o, dir, 1.4, 'corps'), m = c.p.clone().addScaledVector(dir, r?.d ?? .5).setY(c.p.y + 1.1), po = r?.b.porte, q = S.cercle.aCasser({ meubles: Object.values(F.A.Me.t).filter(q => q.i < 2 && Math.abs(q.c.y - q.D.h / 2 - c.p.y) < .3) });
    S.bruit('hache_mur', m, 'Il percute ' + (po ? 'la porte' : 'le mur'), 1.7, 34); F.son('porte_coup', { p: m, v: 1.6, portee: 30 }); F.son('simon_choc', { p: m, v: 1.1, portee: 26 }); F.secousse(m, 1.3); if (po && !po.cassee) { if (po.verrou === 'mis') { const n = (F.e.A.entailles[po.nom] || 0) + 1; F.entaille(po.nom, n); if (n >= F.V.coupsPorte) { S.bruit('porte_eclate', m, 'La porte éclate', 1.8, 34); F.brisePorte(po.nom); } } else { po.ouvre(8); S.bruit('porte_claque', m, null, 1.5, 28); } } else if (q && plat(q.c, m) < 1.4) { F.brise(q.id, q.i + 1, { de: c.p.clone(), ou: S.cercle.pointDe(q, c.p) }); S.bruit('bois_craque', m, null, 1.4, 30); } else S.cercle.jaillit(m, dir, 'mur');
    c.dem.coup('sonne', { vitesse: 1.5 / W.sonne }); const P = c.p.clone(); yield* S.reste(W.sonne, (dt, t) => { if (t < .22) { c.v.set(-dir.x * 1.5, 0, -dir.z * 1.5); E.bouge(c, dt); c.v.set(0, 0, 0); } }); this.sonneT = F.t;
  }

  // ── 4. LE PLAQUAGE ─────────────────────────────────────────
  // le mur le plus proche, de préférence dans l'élan : une vraie surface, de haut en bas, avec rien devant ni sur le chemin, et la place pour lui en face. Jamais une vitre ni une porte.
  mur(a) {
    const E = this.F.espace, p = this.F.joueur.p; let m = null, b = 9; const o = new V(), d = new V(); for (let i = 0; i < 32; i++) { const k = a + i / 32 * TOUR, sx = Math.sin(k), sz = Math.cos(k); d.set(sx, 0, sz); let D = 0, ok = true; for (const [l, h] of [[0, 1.1], [.2, 1.1], [-.2, 1.1], [0, .35], [0, .75], [0, 1.75]]) { const r = E.rayon(o.set(p.x + sz * l, p.y + h, p.z - sx * l), d, 6, 'corps'); if (!r || r.b.porte || r.b.leger || ['vitre', 'perles'].includes(r.b.son) || D && Math.abs(r.d - D) > .07) { ok = false; break; } D ||= r.d; }
      const n = D + (1 - Math.cos(k - a)) * 1.6; if (!ok || n >= b || !this.place(p, sx, sz, Math.max(0, D - .26))) continue; b = n; m = { d: D, x: sx, z: sz }; } return m;
  }
  // de là où elle est jusqu'au mur : un sol continu ; et Simon tient debout devant elle sans entrer dans rien
  place(p, sx, sz, l) { const E = this.F.espace, plan = (x, z) => Math.abs(E.hauteur(x, z, p.y + .1) - p.y) < .06; for (let s = -.9; s <= l; s += .15) if (s > l - 1.05 && !plan(p.x + sx * s, p.z + sz * s)) return false; for (let s = 0; s < l; s += .15) if (!plan(p.x + sx * s, p.z + sz * s)) return false; return plan(p.x + sx * l, p.z + sz * l) && this.vide(p.x + sx * l, p.y, p.z + sz * l) > .10 && this.vide(p.x + sx * (l - .80), p.y, p.z + sz * (l - .80)) > .16; }
  // distance à l'obstacle le plus proche, entre le genou et la tête
  vide(X, y, Z) { let m = 9; for (const b of this.F.espace.pres(X, Z)) { if (!b.actif || !b.corps || b.leger || b.c[1] + b.h[1] < y + .25 || b.c[1] - b.h[1] > y + 1.6) continue; const x = X - b.c[0], z = Z - b.c[2], u = Math.abs(x * b.co - z * b.si) - b.h[0], v = Math.abs(x * b.si + z * b.co) - b.h[2]; m = Math.min(m, Math.hypot(Math.max(0, u), Math.max(0, v)) + Math.min(0, Math.max(u, v))); } return m; }
  // aucun mur où la plaquer (au milieu du jardin, devant une vitre), ou bien trop tôt après la dernière prise : l'épaule la renverse, et il s'arrête un peu plus loin
  renverse(a) { const F = this.F, S = this.S, J = F.joueur; S.cercle.bouscule(); J.v.x += Math.sin(a) * 3; J.v.z += Math.cos(a) * 3; J.oeil = Math.max(.72, J.oeil - .7); J.secoue = Math.max(J.secoue || 0, 1.1); S.bruit('main_abat', S.tp, 'Il te renverse', 1.6, 24); F.son('sursaute', { v: .8 }); S.recT = F.t + 1.5; S.c.dem.coup('repousse', { vitesse: 1.1 }); this.finCharge = 'renverse'; }
  *plaque(a) {
    const F = this.F, S = this.S, c = S.c, J = F.joueur, H = F.histoire, W = this.W, T = S.tache, m = this.mur(a); if (!m) { this.renverse(a); return; } const dir = new V(m.x, 0, m.z), A = J.p.clone(), y = J.p.y, B = A.clone().addScaledVector(dir, Math.max(0, m.d - .26)), C = c.p.clone(), r0 = c.ry, oeil0 = F.cam.position.clone(), dtS = Math.max(.14, plat(C, B.clone().addScaledVector(dir, -.95)) / 7), dt1 = Math.max(dtS, .16 + plat(A, B) / 7.5);
    if (T) T.prio = 8; S.colle = true; J.fige = true; this.tenue = true; J.basTorche = .10; /* la lampe pend au bout du bras */ J.bas = false; J.v.set(0, 0, 0); F.inter.lache(); F.hud.carnet?.(null); if (F.tel?.combine) F.tel.raccroche(true); H.finEcoute(); this.plaques = (this.plaques || 0) + 1; const p = this.prise = { t: 0, k: 0, serre: 0, nuit: 0, haut: 0, eff: 0, dir, B, y, ecart: .95, fin: null, regard: new V(), roule: 0, mur: true, cam: oeil0.clone() }; S.visage('fixe'); c.leve = c.tend = 0; c.regard = null;
    this.vue ||= (cam, dt) => this.oeil(cam, dt); F.vue = this.vue; F.son('main_agrippe', { p: S.tp, v: 1.6 }); F.son('sursaute', { v: 1 }); F.peur.sursaut(1, 3); const g = c.dem.coup('etrangle'); let choc = false; const cible = Math.atan2(dir.x, dir.z);
    const tient = dt => { J.p.x = p.px ?? J.p.x; J.p.z = p.pz ?? J.p.z; J.p.y = y; J.v.set(0, 0, 0); c.vit = 0; c.v.set(0, 0, 0); c.ry += ang(cible - c.ry) * Math.min(1, dt * 16); const k = p.arrive; c.p.x = mel(C.x, p.px - dir.x * p.ecart, k); c.p.z = mel(C.z, p.pz - dir.z * p.ecart, k); c.p.y = y; J.lacet = Math.atan2(dir.x, dir.z); J.tangage = 0; c.regard = F.cam.position; S.teteBasse = -.16; S.lueurV = .8; c.dem.gorge = this.gorge.set(p.px - dir.x * .10, F.cam.position.y - .27 + .015 * p.eff, p.pz - dir.z * .10); if (g.t > .62 && !p.fin) g.v = 0; };
    try {
      let t = 0; yield dt => { t += dt; const k = Math.min(1, t / dt1); p.px = mel(A.x, B.x, k); p.pz = mel(A.z, B.z, k); p.arrive = Math.min(1, t / dtS); tient(dt); if (k >= 1 && !choc) { choc = true; { const q = B.clone().setY(y + 1.2); S.bruit('porte_coup', q, 'Il te plaque contre le mur', 1.7, 30); F.son('main_abat', { p: q, v: 1.5 }); F.son('bois_craque', { p: q, v: .8 }); S.cercle.jaillit(q, dir, 'mur'); } J.secoue = 1.2; F.i.accroc = R.clignote ? .5 : 0; F.bruit(q0(B, y), 9, 'une lutte', 'lutte'); } return k >= 1; };
      // il la soulève, et elle a trois secondes et demie
      S.visage('absent'); this.assourdit(true); this.montreMains(true); F.son('halete', { v: .8 }); const coeur = this.coeur = F.son('coeur_vite', { v: 1, boucle: true }); void coeur; const N = W.appuis, hold = !!R.maintenir; this.consigne(true, hold); let cran = 0; t = 0;
      yield dt => {
        t += dt; p.t = t; p.haut = lisse(borne(t / .5)); tient(dt); if (t > .15) { if (hold) { if (F.ent.tenu('agir')) { p.k += dt / W.maintien; p.eff = Math.max(p.eff, .5); } } else if (F.ent.presse('agir')) { F.ent.mange('agir'); p.k += 1 / N; p.n = (p.n || 0) + 1; p.eff = 1; p.roule = (p.n % 2 ? 1 : -1); F.son('tissu_frotte', { v: .9 }); J.secoue = Math.max(J.secoue, .3); this.bat(); } }
        p.eff = Math.max(0, p.eff - dt * 4.5); p.serre = Math.max(0, p.serre - dt * 2.2); const j = Math.floor(Math.min(.99, p.k) * 3); if (j > cran) { cran = j; p.serre = 1; F.son('main_agrippe', { p: S.tp, v: 1.4 }); F.son('halete', { v: .7 }); } p.nuit = borne(.22 + .78 * Math.pow(t / W.prise, 1.4) - .25 * p.k); if (p.k >= .999) p.fin = 'libre'; else if (t > W.prise + .15) p.fin = 'mort'; return !!p.fin;
      };
      this.consigne(false); this.coeur?.stop?.(.3); this.coeur = null; g.v = 1; if (p.fin === 'mort') { yield* this.acheve(p, tient); return; }
      // repoussé : elle retombe, il recule de deux pas
      this.prisT = F.t; F.son('main_abat', { p: S.tp, v: 1.4 }); F.son('sursaute', { v: .9 }); c.dem.coup('repousse'); S.bruit('metal_lache', S.tp, 'Il lâche prise', .9, 20); this.montreMains(false); this.assourdit(false); if (!H.coups) { H.coups = 1; } H.blesse = 1; H.blesseT = F.t; H.saufT = F.t + W.avance + .4; S.recT = F.t + W.avance; F.note('Elle l’a repoussé.'); p.tombe = 0; t = 0; let pose = false;
      yield dt => { t += dt; p.tombe = Math.min(1, t / .30); p.nuit = Math.max(0, p.nuit - dt * 1.6); J.v.set(0, 0, 0); const v = t < 1.05 ? 1.15 * (.45 + .55 * Math.abs(Math.sin(t * 6))) : 0; if (v) { c.v.set(-dir.x * v, 0, -dir.z * v); F.espace.bouge(c, dt); c.v.set(0, 0, 0); } if (!pose && t >= .32) { pose = true; const l = F.cam.position; J.oeil = Math.max(.55, l.y - y); const e = new THREE.Euler().setFromQuaternion(F.cam.quaternion, 'YXZ'); J.lacet = e.y; J.tangage = borne(e.x, -.9, .38); J.fige = false; if (F.vue === this.vue) F.vue = null; S.colle = false; this.rend(); J.secoue = .9; F.son('pas_planches', { v: 1.2 }); F.son('halete', { v: 1 }); } else if (pose && J.tangage > .04) J.tangage = Math.max(.04, J.tangage - dt * .8); /* elle se relève : son regard redescend sur lui, pas au plafond */ return t > 1.1; };
      p.nuit = 0; this.prise = null; S.visage('fixe'); S.lock = null; yield* S.reste(Math.max(0, S.recT - F.t - .1), (dt, t) => { if (t > .8) c.face(J.p, dt, 3); });
    } finally { this.lache(); if (T && S.tache === T) T.prio = 5; }
  }
  // raté : court. La main se ferme, la tête tombe, le noir.
  *acheve(p, tient) { const F = this.F, S = this.S; let t = 0; F.son('main_agrippe', { p: S.tp, v: 1.8 }); F.son('souffle_relache', { v: .8 }); this.montreMains(true); yield dt => { t += dt; p.mort = Math.min(1, t / .8); p.nuit = 1; tient(dt); F.i.accroc = Math.max(0, t - .55) * .8; return t > .85; }; F.noir = 1; F.i.noir = 1; F.histoire.meurt('etrangle'); yield () => false; }
  // l'œil pendant la prise : dos au mur, les pieds dans le vide, son visage à quarante centimètres
  oeil(cam, dt) {
    const p = this.prise, S = this.S, F = this.F; if (!p) { F.vue = null; return; } const J = F.joueur, W = this.W, tp = S.tp, e = p.eff, m = p.mort || 0, f = p.tombe || 0, tr = R.secousses ? 1 : 0; const X = J.p.x, Z = J.p.z, h = p.y + mel(1.56 + p.haut * W.leve + .02 * Math.sin(p.t * 7) * p.haut + .03 * e - .05 * p.serre - .10 * m, .62, f * f);
    const c = p.cam, k = 1 - Math.exp(-dt * 18); c.x += (X + p.dir.x * .06 + p.dir.z * .025 * e * p.roule - c.x) * k; c.z += (Z + p.dir.z * .06 - p.dir.x * .025 * e * p.roule - c.z) * k; c.y += (h - c.y) * (f ? 1 : k); cam.position.copy(c); if (p.arrive >= 1 && !f) { const d = Math.hypot(tp.x - c.x, tp.z - c.z); p.ecart = borne(p.ecart - (d - W.visage) * Math.min(1, dt * 7), .36, 1.25); }
    const q = this.u.copy(tp); q.y -= .06 + .12 * m + .50 * f; if (!p.v0) { p.v0 = true; p.regard.copy(c).add(this.w.set(0, 0, -1.2).applyQuaternion(cam.quaternion)); } p.regard.lerp(q, 1 - Math.exp(-dt * 13)); cam.lookAt(p.regard); cam.rotateZ((.05 * Math.sin(p.t * 2.3) + .05 * e * p.roule + .5 * m) * (1 - f) + (Math.random() - .5) * .02 * p.serre * tr); cam.rotateX((Math.random() - .5) * .03 * (p.serre + .5 * e) * tr); cam.fov = R.fov * (1 - .08 * p.haut); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); this.poseMains(cam, e, p);
  }
  // ses deux mains, refermées sur le poignet de métal
  montreMains(oui) { if (oui && !this.mains) this.mains = [1, -1].map(s => { const f = new Forme(); poing(f, s); const m = f.mesh(papier()); m.name = 'main-prise'; m.material.u.uTeinte.value.setRGB(3.6, 3.2, 1.9); m.frustumCulled = false; m.userData.sansOmbre = 1; m.matrixAutoUpdate = false; this.F.scene.add(m); return m; }); for (const m of this.mains || []) m.visible = !!oui; }
  poseMains(cam, e, p) {
    if (!this.mains?.[0].visible) return; const o = this.S.c.perso.os, a = o.get('main_G').getWorldPosition(new V()), b = o.get('avant_G').getWorldPosition(new V()), x = b.clone().sub(a).normalize(), cote = new V(1, 0, 0).applyQuaternion(cam.quaternion), bas = new V(0, -1, 0).applyQuaternion(cam.quaternion); this.mains.forEach((m, i) => { const s = i ? -1 : 1, g = this.W.main; const P = a.clone().addScaledVector(x, (i ? .015 : .150) + .03 * e * (i ? 1 : -.4)), E = cam.position.clone().addScaledVector(cote, s * .30).setY(cam.position.y - .62), z = E.sub(P), sy = z.dot(x) > 0 ? -1 : 1; z.addScaledVector(x, -z.dot(x)); if (z.lengthSq() < 1e-6) z.copy(bas); z.normalize(); P.addScaledVector(z, .022); P.y += .040; z.applyAxisAngle(x, i ? .75 : -.45); z.negate(); /* le poing de tenus.js est dessiné dos à la caméra */ const y = x.clone().multiplyScalar(sy), X = new V().crossVectors(y, z).normalize(); m.matrix.makeBasis(X, y, z).scale(new V(g, g, g)).setPosition(P); m.matrixWorldNeedsUpdate = true; });
  }
  // tout ce qui passe par l'oreille se bouche
  assourdit(oui) { const s = this.F.sons, f = s?.bande?.frequency; if (!f || !s.ctx || !!this.sourd === oui) return; this.sourd = oui; f.cancelScheduledValues(s.ctx.currentTime); f.setTargetAtTime(oui ? 620 : 15000, s.ctx.currentTime, oui ? .18 : .5); }
  // « E ! E ! E ! » : la touche réglée, et rien d'autre
  consigne(oui, tenir) { const h = this.F.hud?.r; if (!h) return; if (this.F.hud.st) this.F.hud.st.style.marginBottom = oui ? '4.6em' : ''; /* une réplique en cours monte d'un cran : jamais deux textes l'un sur l'autre */ if (oui && !this.mot) { this.mot = document.createElement('div'); this.mot.className = 'marteler'; h.append(this.mot); } if (!this.mot) return; if (oui) { const k = nomTouche('agir'); this.mot.textContent = tenir ? `Maintiens ${k}` : `${k} ! ${k} ! ${k} !`; this.mot.classList.toggle('tenir', !!tenir); } this.mot.classList.toggle('oui', !!oui); }
  bat() { const m = this.mot; if (!m) return; m.classList.remove('bat'); void m.offsetWidth; m.classList.add('bat'); }
  // quoi qu'il arrive (libérée, morte, reprise, éjection) : tout est rendu
  lache() { const F = this.F, S = this.S; this.consigne(false); this.montreMains(false); this.assourdit(false); this.coeur?.stop?.(.2); this.coeur = null; S.colle = false; this.rend(); if (this.flou && F.i) { F.i.flou = F.i0?.flou || 0; this.flou = false; } if (this.prise) { this.prise = null; if (F.vue === this.vue) F.vue = null; if (!F.histoire?.pris) F.joueur.fige = false; } }
  // ce que la prise avait emprunté : sa main, son visage, la lampe qui pendait
  rend() { if (!this.tenue) return; this.tenue = false; const S = this.S; if (S.c?.dem) S.c.dem.gorge = null; S.lueurV = 0; S.teteBasse = null; this.F.joueur.basTorche = undefined; }
  libere() { this.lache(); this.mot?.remove(); this.mot = null; }
}
const W_ = Q => Q.W.repos, q0 = (B, y) => new V(B.x, y, B.z);
