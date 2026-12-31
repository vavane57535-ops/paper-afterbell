// On ne tourne pas autour de Simon. Quand le joueur fait des ronds autour d'un meuble pendant une poursuite, il change de méthode :
// il casse le meuble, il passe par-dessus, ou il lance sa hache. Jamais deux fois la même de suite. Chacune s'annonce, s'esquive, et laisse une ouverture.
import * as THREE from 'three';
import { GLISSE } from '../../../noyau/demarche.js';
import { Forme } from '../../../noyau/geo.js';
import { V, borne, lisse, mel, hasard, echarde } from './outils.js';
const TOUR = 2 * Math.PI, ang = a => { a = (a + Math.PI) % TOUR; return (a < 0 ? a + TOUR : a) - Math.PI; }, plat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const NC = 4, BAS = 1.1; // au-delà de cette hauteur, on ne passe pas par-dessus
const NOTES = { casse: 'Il casse ce qui le gêne.', glisse: 'Il passe par-dessus.', lance: 'Il lance sa hache.' };

export class Cercle {
  constructor(S) { this.S = S; this.F = S.F; this.Q = new V(); this.u = new V(); this.w = new V(); this.dernier = null; this.force = null; this.arme = 'main'; this.faits = []; this.remet(); }
  // une nouvelle partie, une reprise, une scène : tout le monde a ses affaires en main
  remet() { this.rend(); this.oublie(); this.libreT = this.contreT = this.poingT = -99; this.enCours = null; this.S.c.passe = b => b.leger || !!b.porte; }
  oublie() { this.suivi = new Map(); this.traine = []; this.tr = 0; this.om = 0; this.a0 = null; this.essai = 0; }
  get R() { return this.F.V.cercle; } get enMain() { return this.arme === 'main'; }

  // ── LES ÎLOTS : tout ce dont on peut faire le tour, lu sur la grille des chemins. Recalculé seulement quand la grille change.
  ilots(y) {
    const E = this.F.espace, G = E.G, k = Math.round(y * 2), C = this.cache ||= new Map(); if (this.cacheN !== G.neuf) { C.clear(); this.cacheN = G.neuf; } if (C.has(k)) return C.get(k); const nz = G.nz, I = E.iles(), n = G.nx * nz, lib = new Uint8Array(n), vu = new Uint8Array(n), out = [];
    for (let c = 0; c < n; c++) for (let q = 0; q < NC; q++) { const m = c * NC + q; if (G.libre[m] && I[m] === G.grand && Math.abs(G.h[m] - y) < .5) lib[c] = 1; }
    for (let c = 0; c < n; c++) { if (lib[c] || vu[c]) continue; const P = [c], L = []; vu[c] = 1; let bord = false; while (P.length) { const a = P.pop(), x = a / nz | 0, z = a % nz; L.push(a); if (!x || !z || x === G.nx - 1 || z === nz - 1) { bord = true; continue; } for (const b of [a - 1, a + 1, a - nz, a + nz]) if (!lib[b] && !vu[b]) { vu[b] = 1; P.push(b); } } if (bord || L.length < 3 || L.length > 900) continue;
      const i = { id: L[0], y, L: new Set(L), c: new V(), x0: 99, x1: -99, z0: 99, z1: -99, n: L.length }; for (const a of L) { const x = G.x0 + ((a / nz | 0) + .5) * G.pas, z = G.z0 + (a % nz + .5) * G.pas; i.c.x += x / L.length; i.c.z += z / L.length; i.x0 = Math.min(i.x0, x); i.x1 = Math.max(i.x1, x); i.z0 = Math.min(i.z0, z); i.z1 = Math.max(i.z1, z); } i.c.y = y; i.meubles = Object.values(this.F.A.Me.t).filter(q => q.i < 2 && Math.abs(q.c.y - q.D.h / 2 - y) < .3 && L.includes(Math.floor((q.c.x - G.x0) / G.pas) * nz + Math.floor((q.c.z - G.z0) / G.pas))); out.push(i); }
    C.set(k, out); return out;
  }
  // distance d'un point à l'îlot (à sa vraie forme, pas à son rectangle)
  ecart(i, p) { const G = this.F.espace.G, nz = G.nz, dx = Math.max(i.x0 - p.x, 0, p.x - i.x1), dz = Math.max(i.z0 - p.z, 0, p.z - i.z1); if (dx * dx + dz * dz > 9) return 9; let m = 9; const X = Math.floor((p.x - G.x0) / G.pas), Z = Math.floor((p.z - G.z0) / G.pas), r = 12; for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) { const d = a * a + b * b; if (d < m * m / .04 && i.L.has((X + a) * nz + Z + b)) m = Math.sqrt(d) * G.pas; } return m; }

  // ── TOURNE-T-ON AUTOUR DE LUI ? Appelé à chaque image de la poursuite ; rend l'îlot, ou null.
  vu(dt) {
    const F = this.F, J = F.joueur, c = this.S.c, W = this.R; if (J.cache || Math.abs(J.p.y - c.p.y) > .7) { this.oublie(); return null; } this.tr -= dt; this.dts = (this.dts || 0) + dt; if (this.tr > 0) return null; this.tr = .1; const d = this.dts; this.dts = 0; let trouve = null; const y = Math.round(F.espace.hauteur(J.p.x, J.p.z, J.p.y) * 20) / 20;
    for (const i of this.ilots(y)) { const dj = this.ecart(i, J.p), T = this.suivi.get(i.id); if (dj > W.pres || this.ecart(i, c.p) > W.pres + 1) { if (T && (T.loin += d) > .7) this.suivi.delete(i.id); continue; } const a = Math.atan2(J.p.x - i.c.x, J.p.z - i.c.z), l = Math.hypot(J.p.x - c.p.x, J.p.z - c.p.z); if (!T) { this.suivi.set(i.id, { a, s: 0, v: 0, t: 0, loin: 0, d: l }); continue; }
      const e = ang(a - T.a); T.a = a; T.s += e; T.v += Math.abs(e); T.t += d; T.loin = 0; if (l < T.d - 1.2) T.d = l; this.om += (e / d - this.om) * .25; // un tour complet, ou bien plusieurs secondes de jeu de chat et de souris autour du même meuble
      const k = 1 - .3 * (this.S.colere?.n || 0); if (Math.abs(T.s) > W.tour * k || T.t > W.duree * k && T.v > 2.2) trouve = i; }
    // petite zone : beaucoup de chemin, presque sur place, en tournant toujours dans le même sens
    const P = this.traine; P.push([J.p.x, J.p.z, J.p.y, l0(J, c)]); if (P.length > 52) P.shift(); if (!trouve && P.length > 50) { let x = 0, z = 0, L = 0, r = 0, s = 0, h = 0, m = 0; for (const p of P) { x += p[0] / P.length; z += p[1] / P.length; m += p[3] / P.length; } for (let i = 0; i < P.length; i++) { r = Math.max(r, Math.hypot(P[i][0] - x, P[i][1] - z)); h = Math.max(h, Math.abs(P[i][2] - P[0][2])); if (i) { L += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); s += ang(Math.atan2(P[i][0] - x, P[i][1] - z) - Math.atan2(P[i - 1][0] - x, P[i - 1][1] - z)); } } if (h < .3 && r < 2.3 && L > 9 && Math.abs(s) > 5.6 && m < 4) trouve = { id: -1, y, L: new Set(), c: new V(x, y, z), meubles: [], x0: x - 1, x1: x + 1, z0: z - 1, z1: z + 1 }; }
    if (F.t < this.libreT) return null; return trouve;
  }
  // ce qu'il peut faire ici, maintenant
  possibles(i) { const L = []; if (!this.enMain) return L; const m = this.aCasser(i); if (m) L.push(['casse', m]); const g = this.traversee(i); if (g) L.push(['glisse', g]); if (this.peutLancer()) L.push(['lance', null]); return L; }
  choisit(i) { let L = this.possibles(i); if (this.force) return L.find(q => q[0] === this.force) || null; L = L.filter(q => q[0] !== this.dernier); return L.length ? L[Math.random() * L.length | 0] : null; }
  // rend vrai s'il a changé de méthode ; sinon, il repart dans l'autre sens et retente un peu plus tard
  *repond(i) {
    const F = this.F, S = this.S, q = this.choisit(i); if (!q) { this.libreT = F.t + .35; if (F.t > this.contreT + 2.4) { this.contreT = F.t; } return false; }
    this.dernier = q[0]; this.enCours = q[0]; this.faits.push({ quoi: q[0], t: F.t, ilot: i.id, c: [+i.c.x.toFixed(1), +i.c.z.toFixed(1)] }); F.note(NOTES[q[0]]); S.c.chemin = null; S.c.leve = S.c.tend = 0; S.pd = null; try { yield* this[q[0]](q[1], i); } finally { this.enCours = null; S.c.passe = b => b.leger || !!b.porte; S.coupVide = this.surPart = this.surMain = this.surArrache = this.surPrend = null; } this.oublie(); S.colere?.monte(F.V.colere.tour, 'tour de meuble'); this.libreT = F.t + this.R.repos * (1 - .35 * (S.colere?.n || 0)); return true;
  }
  // quand rien d'autre n'est possible, il prend le meuble par l'autre côté
  chemin(q) { const F = this.F, S = this.S, c = S.c, t = F.t - this.contreT; if (t < 0 || t > 1.3) return null; if (!this.contreP || t < .25) (this.contreP ||= new V()).set(c.p.x + Math.sin(c.ry) * .9, c.p.y, c.p.z + Math.cos(c.ry) * .9); return F.espace.contourne(c.p, q, p => S.passage(p), this.contreP, .55); }
  *approche(q, vit, tmax, arret = .12) { const S = this.S, c = S.c; let t = 0; S.q = q.clone(); const C = S.trouve(q); if (!C) return; c.chemin = C; yield dt => { t += dt; return S.marche(dt, vit, arret, { garde: true }) || t > tmax; }; c.chemin = null; }

  // ── 1. CASSER ──────────────────────────────────────────────
  aCasser(i) { const p = this.S.c.p; let r = null, b = 2.7; for (const q of i.meubles) { if (q.i >= 2) continue; const d = plat(p, this.pointDe(q, p)); if (d < b) { b = d; r = q; } } return r; }
  pointDe(q, p) { const [x0, z0, x1, z1] = q.D.frappe || q.D.r, e = q.id === 'ronde' ? .22 : .06; return new V(borne(p.x, x0 + e, x1 - e), q.D.h, borne(p.z, z0 + e, z1 - e)); }
  *casse(q) {
    const F = this.F, S = this.S, c = S.c, J = F.joueur, W = this.R; let P = this.pointDe(q, c.p); if (plat(P, c.p) > 1.05) { const E = F.espace, l = plat(P, c.p), n = E.case(P.x + (c.p.x - P.x) / l * .72, P.z + (c.p.z - P.z) / l * .72, c.p.y, 4, 1); if (n >= 0) yield* this.approche(E.point(n), F.V.course, 1.5, .14); P = this.pointDe(q, c.p); }
    // il s'arrête, il lève la hache au-dessus du meuble : c'est le moment de partir
    c.regard = P; S.bruit('tueur_expire', S.tp, 'Il lève sa hache', 1, 16); c.leve = 1; yield* S.reste(W.annonce, dt => { c.face(P, dt, 9); }); c.leve = 0;
    for (let n = q.i; n < q.D.coups; n++) {
      let fait = false; c.dem.coup('hache', { vitesse: n ? 1.35 : 1.12 }); S.coupVide = () => { fait = true; const fin = n + 1 >= q.D.coups; this.frappe(1.35, .6); F.brise(q.id, fin ? 2 : 1, { de: c.p.clone(), ou: P }); S.bruit('hache_porte', P, null, 1.7, 34); S.bruit(fin ? 'porte_eclate' : 'bois_craque', P, fin ? 'Le meuble s’effondre' : 'Le bois se fend', fin ? 1.5 : 1.2, 34); if (fin) F.son('chute_objet', { p: P, v: 1.2 }); F.secousse(P, fin ? 1.1 : .8); };
      let t = 0; yield dt => { t += dt; c.freine(dt); if (!fait) c.face(P, dt, 7); return fait && t > (n + 1 >= q.D.coups ? .55 : .66) || t > 2; }; S.coupVide = null;
      if (plat(J.p, c.p) > 7.5 && n + 1 < q.D.coups) break; // elle est déjà loin : un seul coup suffit à dire ce qu'il avait à dire
    }
    c.regard = F.cam.position; yield* S.reste(W.apresCasse, (dt, t) => { if (t > .5) c.face(J.p, dt, 4); });
  }

  // ── 2. GLISSER PAR-DESSUS ──────────────────────────────────
  // ce qu'il y a à cet endroit : 0 rien, 9 infranchissable, sinon la hauteur du meuble
  dessus(x, z, y, r = .23) { let h = 0; for (const b of this.F.espace.pres(x, z)) { if (!b.actif || !b.corps || b.leger) continue; const haut = b.c[1] + b.h[1] - y, bas = b.c[1] - b.h[1] - y; if (haut < .22 || bas > 2) continue; const X = x - b.c[0], Z = z - b.c[2], dx = Math.max(0, Math.abs(X * b.co - Z * b.si) - b.h[0]), dz = Math.max(0, Math.abs(X * b.si + Z * b.co) - b.h[2]); if (dx * dx + dz * dz > r * r) continue; if (haut > BAS || bas > .9 || b.porte) return 9; h = Math.max(h, haut); } return h; }
  libre(x, z, y) { const E = this.F.espace, G = E.G, X = Math.floor((x - G.x0) / G.pas), Z = Math.floor((z - G.z0) / G.pas); if (X < 0 || Z < 0 || X >= G.nx || Z >= G.nz) return false; const n = E.voisin(X * G.nz + Z, y); return n >= 0 && Math.abs(G.h[n] - y) < .06 && E.iles()[n] === G.grand; }
  // où sera-t-elle dans t secondes, si elle continue à tourner ? À mi-chemin entre la ligne droite et le rond.
  prevoit(i, t) { const J = this.F.joueur, a = borne(this.om, -2.6, 2.6) * t * .8, x = J.p.x - i.c.x, z = J.p.z - i.c.z, co = Math.cos(a), si = Math.sin(a); return new V(i.c.x + x * co + z * si, J.p.y, i.c.z - x * si + z * co); }
  traversee(i) {
    const S = this.S, F = this.F, E = F.espace, c = S.c, y = E.hauteur(c.p.x, c.p.z, c.p.y); if (i.id < 0) return null; let m = null, b = 3.2; const but = this.prevoit(i, 1.35), J = F.joueur, evite = i.meubles.flatMap(q => q.D.evite || []); const D = []; for (let k = 0; k < 13; k++) { const r = k ? k < 7 ? .5 : .95 : 0, a = k * 1.047, x = c.p.x + Math.cos(a) * r, z = c.p.z + Math.sin(a) * r; if (!k || this.libre(x, z, y) && E.touche(this.u.set(c.p.x, y + .4, c.p.z), this.w.set(x, y + .4, z))) D.push([x, z, r]); }
    for (const [x, z, r] of D) for (let k = 0; k < 32; k++) { const a = k / 32 * TOUR, dx = Math.sin(a), dz = Math.cos(a); let s0 = -1, s1 = -1, h = 0, ok = true, e = 0, vrai = 0; for (let s = .1; s < 4; s += .1) { const X = x + dx * s, Z = z + dz * s, d = this.dessus(X, Z, y); if (d === 9) { if (s0 >= 0 && s1 >= 0 && s - s1 > .55) break; ok = false; break; } if (d) { if (s0 < 0) { if (s < .25 || s > .85) { ok = false; break; } s0 = s; } s1 = s; h = Math.max(h, d); if (this.dessus(X, Z, y, .03)) vrai++; if (s1 - s0 > 2.2) { ok = false; break; } if (evite.some(q => X > q[0] && X < q[2] && Z > q[1] && Z < q[3])) e = 1; } else if (s0 < 0 && s > .9 || s1 >= 0 && s - s1 > .55) break; }
      if (!ok || s0 < 0 || vrai < 5 || e || h < .34) continue; const f = s1 + .40, L = new V(x + dx * f, y, z + dz * f); if (!this.libre(L.x, L.z, y) || !i.L.has(this.cellule(x + dx * (s0 + s1) / 2, z + dz * (s0 + s1) / 2))) continue; const T = new V(x + dx * Math.max(0, s0 - .32), y, z + dz * Math.max(0, s0 - .32)); if (!this.libre(T.x, T.z, y)) continue;
      const d = plat(L, but), n = Math.abs(d - 1.35) + r * .5 + (plat(L, J.p) < 1 ? 2 : 0) + (s1 - s0) * .15; if (n < b) { b = n; m = { T, L, h, a }; } } return m;
  }
  cellule(x, z) { const G = this.F.espace.G; return Math.floor((x - G.x0) / G.pas) * G.nz + Math.floor((z - G.z0) / G.pas); }
  *glisse(g) {
    const F = this.F, S = this.S, c = S.c, J = F.joueur, W = this.R, P = c.p.clone(), vise = g.L.clone().setY(g.L.y + 1), v = W.glisse; if (plat(P, g.T) > .2) yield* this.approche(g.T, F.V.course, .9, .1);
    const T = c.p.clone(), dessus = T.clone().lerp(g.L, .4).setY(T.y + g.h), d = plat(T, g.L); let t = 0, son = 0; c.regard = F.cam.position; c.allureCourse = 0; const geste = c.dem.coup('glisse', { haut: g.h, vitesse: v }); let heurte = false; this.surMain = () => { S.bruit('main_abat', dessus, 'Sa main s’abat sur le meuble', 1.5, 24); F.secousse(dessus, .5); }; // il reste ramassé, la main à plat : une bonne demi-seconde pour comprendre
    yield dt => {
      geste.v = t < GLISSE.part ? v * W.appui : v; t += dt * geste.v; c.ry += ang(Math.atan2(g.L.x - T.x, g.L.z - T.z) - c.ry) * Math.min(1, dt * 11); const u = borne((t - GLISSE.part) / (GLISSE.pose - GLISSE.part)); c.passe = u > 0 ? () => true : b => b.leger || !!b.porte; if (u > .55 && !heurte && !J.cache && !J.fige && plat(J.p, c.p) < .72) { heurte = true; this.bouscule(); } if (u > 0 && u < 1) { if (!son) { son = 1; F.son('tissu_frotte', { p: dessus, v: 1.3 }); F.son('simon_leve', { p: dessus, v: .9 }); } const k = u * u * (3 - 2 * u) * .55 + u * .45; c.p.x = mel(T.x, g.L.x, k); c.p.z = mel(T.z, g.L.z, k); c.v.set(0, 0, 0); c.vit = 0; }
      else if (u >= 1) { if (son < 2) { son = 2; c.p.x = g.L.x; c.p.z = g.L.z; if (!J.cache && !J.fige && plat(J.p, c.p) < .60) this.bouscule(); S.bruit('pas_tueur_' + (F.espace.matiere(c.p.x, c.p.z, c.p.y) === 'boucle' ? 'mou' : 'bois'), c.p, 'Il retombe', 1.6, 26); F.son('hache_mur', { p: c.p.clone(), v: .7 }); F.secousse(c.p, .8); c.passe = b => b.leger || !!b.porte; } c.freine(dt); } else c.freine(dt);
      return t > GLISSE.pose + .06; }; this.surMain = null; c.passe = b => b.leger || !!b.porte;
    // accroupi, la hache au sol : le temps de freiner et de repartir dans l'autre sens
    yield* S.reste(W.apresGlisse, (dt, t) => { if (t > .25) c.face(J.p, dt, 3); }); c.allureCourse = undefined;
  }

  // elle est là où il retombe : l'épaule la repousse, sans la blesser. Personne ne finit dans personne.
  bouscule() { const F = this.F, J = F.joueur, c = this.S.c, x = J.p.x - c.p.x, z = J.p.z - c.p.z, l = Math.hypot(x, z), a = l > .05 ? Math.atan2(x, z) : c.ry; J.v.x += Math.sin(a) * 6; J.v.z += Math.cos(a) * 6; F.son('tissu_frotte', { p: this.S.tp, v: 1.4 }); F.secousse(J.p, .9); }

  // ── 3. LANCER LA HACHE ─────────────────────────────────────
  buste(o) { const J = this.F.joueur; return o.set(J.p.x, J.p.y + (J.bas ? .55 : 1.12), J.p.z); }
  peutLancer() { const F = this.F, S = this.S, J = F.joueur, d = plat(J.p, S.c.p); if (d < 1.9 || d > 9 || J.cache || !S.voit) return false; return F.espace.touche(this.w.set(S.c.p.x, S.c.p.y + 1.62, S.c.p.z), this.buste(this.u)); }
  *lance() {
    const F = this.F, S = this.S, c = S.c, J = F.joueur, W = this.R; c.regard = F.cam.position; S.bruit('tueur_expire', S.tp, 'Il arme son bras', 1.1, 18); let t = 0, parti = false; c.dem.coup('lance', { vitesse: W.lance }); this.surPart = () => { parti = true; this.jette(); };
    yield dt => { t += dt; c.freine(dt); if (t < .80 / W.lance) c.face(J.p, dt, 9); return parti && !c.dem.enCoup || t > 3; }; this.surPart = null; yield* S.reste(.15); yield* this.reprendArme();
  }
  objet() {
    if (this.g) return this.g; const P = this.S.c.perso, m = P.mail, sk = m.skeleton, k = sk.bones.findIndex(b => b.name === 'hache'), s = m.geometry, I = s.index.array, X = s.attributes.skinIndex, G = new THREE.BufferGeometry(), M = new THREE.Matrix4().multiplyMatrices(sk.boneInverses[k], m.bindMatrix), N = new THREE.Matrix3().getNormalMatrix(M), L = [], N0 = new Map(); for (let i = 0; i < I.length; i += 3) if (X.getX(I[i]) === k && X.getX(I[i + 1]) === k && X.getX(I[i + 2]) === k) for (let j = 0; j < 3; j++) { const a = I[i + j]; if (!N0.has(a)) N0.set(a, N0.size); L.push(N0.get(a)); }
    const S = [...N0.keys()], n = S.length, v = new V(); for (const nom in s.attributes) { const A = s.attributes[nom], q = A.itemSize, f = new Float32Array(n * q); S.forEach((a, i) => { for (let j = 0; j < q; j++) f[i * q + j] = A.getComponent(a, j); if (nom === 'position') v.fromArray(f, i * 3).applyMatrix4(M).toArray(f, i * 3); if (nom === 'normal' || nom === '_silh') v.fromArray(f, i * 3).applyMatrix3(N).normalize().toArray(f, i * 3); }); if (nom === 'skinIndex') f.fill(0); if (nom === 'skinWeight') for (let i = 0; i < n; i++) { f[i * 4] = 1; f[i * 4 + 1] = f[i * 4 + 2] = f[i * 4 + 3] = 0; } G.setAttribute(nom, nom === 'skinIndex' ? new THREE.BufferAttribute(new Uint16Array(f), q) : new THREE.BufferAttribute(f, q)); } G.setIndex(L);
    const g = this.g = new THREE.Bone(); g.name = 'hache-lancee'; g.scale.setScalar(this.S.c.ech); const ske = new THREE.Skeleton([g], [new THREE.Matrix4()]); this.mail = [m.material, P.contour.material].map(mt => { const o = new THREE.SkinnedMesh(G, mt); o.frustumCulled = false; o.bind(ske, new THREE.Matrix4()); o.visible = false; this.F.scene.add(o); return o; }); this.F.scene.add(g); const b = this.S.c.dem.os.get('hache').userData.bout; this.bout = new V(...b); this.fer = this.S.c.dem.inv.hache; this.ecl = this.eclats(); return g;
  }
  montre(oui) { if (this.mail) for (const m of this.mail) m.visible = oui; }
  pose(centre, h, f) { const g = this.g, d = this.S.c.dem; d.repere(h, f, g.quaternion).multiply(this.fer); g.position.copy(this.bout).multiplyScalar(-g.scale.x).applyQuaternion(g.quaternion).add(centre); g.updateMatrixWorld(true); this.F.lum.bouge(centre, .5); }
  // le bras se détend : la hache part vers l'endroit exact où elle se trouve à cet instant
  jette() {
    const F = this.F, S = this.S, W = this.R, c = S.c, E = F.espace; this.objet(); const x = Math.sin(c.ry), z = Math.cos(c.ry), p = new V(c.p.x + x * .42 - z * .20, c.p.y + 1.62, c.p.z + z * .42 + x * .20), b = this.buste(new V()); if (!E.touche(this.u.copy(c.p).setY(p.y), p)) p.set(c.p.x, p.y, c.p.z); const d = b.clone().sub(p); d.y += .8 * (d.length() / W.vol) ** 2; const l = d.length(); d.normalize(); // de la main au mur, un vrai trajet : si un meuble se trouve entre les deux, il s'y plante
    S.c.dem.nue = true; this.arme = 'vol'; const n = Math.max(1, Math.round(l / W.vol * 2.6)); this.h = { p, v: d.clone().multiplyScalar(W.vol), a: -n * TOUR, w: n * TOUR / (l / W.vol), t: 0, d: d.clone().setY(0).normalize() }; this.montre(true); F.son('hache_siffle', { p, v: 1.3, portee: 20 }); this.souffle = F.son('hache_siffle', { p, v: .9, portee: 16, r: .7 }); this.tourne();
  }
  tourne() { const h = this.h, u = Math.cos(h.a), s = Math.sin(h.a), P = this.Q2 ||= new V(); P.set(h.d.z * .57, .82, -h.d.x * .57); const H = this.u.copy(h.d).multiplyScalar(s).addScaledVector(P, u), f = this.w.copy(h.d).multiplyScalar(u).addScaledVector(P, -s); // le plan de rotation est penché : de face, on voit le fer tourner
    this.pose(h.p, H, f); }
  maj(dt) {
    if (this.ecl?.t > 0) this.volent(dt); const h = this.h; if (this.arme !== 'vol' || !h) return; const F = this.F, E = F.espace, J = F.joueur, W = this.R; h.t += dt; h.v.y -= 1.6 * dt; const l = h.v.length() * dt, d = this.Q.copy(h.v).normalize(), r = E.rayon(h.p, d, l + .10, 'corps'); let pas = r ? Math.max(0, r.d - .02) : l; const y = E.hauteur(h.p.x, h.p.z, h.p.y - .2), sol = h.p.y + d.y * pas < y + .05;
    // elle, sur le trajet ?
    const vx = d.x * pas, vz = d.z * pas, k = borne(((J.p.x - h.p.x) * vx + (J.p.z - h.p.z) * vz) / (vx * vx + vz * vz || 1)), hx = h.p.x + vx * k - J.p.x, hz = h.p.z + vz * k - J.p.z, hy = h.p.y + d.y * pas * k; if (!J.cache && !h.touche && Math.hypot(hx, hz) < W.rayon && hy > J.p.y - .1 && hy < J.p.y + (J.bas ? 1.05 : 1.75)) { h.touche = true; if (F.histoire.touche('lancee')) { h.p.x += vx * k; h.p.z += vz * k; this.tombe(); return; } }
    h.p.addScaledVector(d, pas); h.a += h.w * dt; this.tourne(); if (this.souffle?.p) this.souffle.p.copy?.(h.p); if (r) { const b = r.b; if (b.son === 'vitre' || b.porte?.perles || b.leger) this.tombe(); else this.plante(b); } else if (sol) this.plante(null); else if (h.t > 2.2) this.tombe();
  }
  plante(b) {
    const F = this.F, h = this.h, d = this.Q.copy(h.v).normalize(); this.arme = 'plantee'; const M = !b ? 'sol' : ['mur', 'pierre', 'metal'].includes(b.son) ? 'mur' : 'bois'; if (b) { const H = this.u.copy(h.d).multiplyScalar(.42).setY(.90).normalize(), f = this.w.copy(h.d).setY(-.42).normalize(); this.pose(h.p.clone().addScaledVector(h.d, -.035), H, f); } else { const H = this.u.copy(h.d).multiplyScalar(.80).setY(-.42).normalize(), f = this.w.copy(h.d).multiplyScalar(-.42).setY(-.80).normalize(); h.p.y += .02; this.pose(h.p, H, f); } // le manche pend du côté d'où elle vient
    const p = h.p.clone(); this.S.bruit(M === 'bois' ? 'hache_porte' : 'hache_mur', p, 'La hache se plante', 1.8, 34); F.son(M === 'bois' ? 'lame_bois' : 'lame_mur', { p, v: 1 }); F.secousse(p, 1); if (F.cam.position.distanceTo(p) < 3) F.peur.sursaut(.55); this.jaillit(p, d, M); this.fin = p; this.poignee = this.g.position.clone(); this.souffle?.stop?.(.05);
  }
  tombe() { const F = this.F, h = this.h, E = F.espace; this.arme = 'plantee'; let p = h.p.clone().addScaledVector(h.d, -.25); const n = E.case(p.x, p.z, F.joueur.p.y, 8, 1); if (n >= 0) { const q = E.point(n); if (plat(q, p) > .3) p.copy(q); p.y = q.y; } else p.y = E.hauteur(p.x, p.z, p.y); const H = this.u.copy(h.d).setY(0).applyAxisAngle(HAUT, .7).normalize(), f = this.w.set(H.z, -.18, -H.x); p.y += .035; this.pose(p, H, f); this.g.position.y = Math.max(this.g.position.y, p.y); this.S.bruit('metal_lache', p, 'La hache tombe', 1.2, 24); this.fin = p; this.poignee = this.g.position.clone(); this.souffle?.stop?.(.05); }
  // une gerbe d'éclats à l'endroit du choc : bois clair ou plâtre
  eclats() { const f = [], g = new THREE.Group(); g.name = 'eclats-hache'; const R = hasard(23); for (const [n, col] of [['bois', '#f0c890'], ['mur', '#b9a9c9']]) { const F_ = new Forme(); for (let i = 0; i < 14; i++) { const l = .03 + .09 * R(); echarde(F_, [i * 2, 0, 0], [l, .01, .01], .008 + .014 * R(), col); } const geo = F_.geom(), m = new THREE.Mesh(geo, this.F.M.G.salon.getObjectByName('meubles-salon').material); m.frustumCulled = false; m.visible = false; m.userData = { sansOmbre: 1, b: geo.getAttribute('position').array.slice(), qui: Array.from({ length: geo.getAttribute('position').count }, (_, k) => Math.round(geo.getAttribute('position').getX(k) / 2)) }; g.add(m); f.push([n, m]); } this.F.scene.add(g); return { g, m: Object.fromEntries(f), t: 0 }; }
  jaillit(p, d, M) { const e = this.ecl, m = e.m[M === 'bois' ? 'bois' : 'mur']; for (const n in e.m) e.m[n].visible = false; m.visible = true; e.vue = m; e.t = 9; e.L = Array.from({ length: 14 }, () => ({ p: p.clone(), v: new V(-d.x * 2.2 + (Math.random() - .5) * 3, 1 + Math.random() * 2, -d.z * 2.2 + (Math.random() - .5) * 3), r: new THREE.Euler(Math.random() * 6, Math.random() * 6, 0), w: 6 + Math.random() * 12 })); this.volent(.01); }
  volent(dt) { const e = this.ecl, m = e.vue, A = m.geometry.getAttribute('position'), B = m.userData.b, Q = m.userData.qui, E = this.F.espace; e.t -= dt; if (e.t <= 0) { m.visible = false; return; } let bouge = false; for (const s of e.L) { if (s.fini) continue; bouge = true; s.v.y -= 9.8 * dt; s.p.addScaledVector(s.v, dt); s.r.x += s.w * dt; const y = E.hauteur(s.p.x, s.p.z, s.p.y + .1) + .008; if (s.p.y < y) { s.p.y = y; s.r.x = s.r.z = 0; s.fini = true; } } if (!bouge) return; const v = this.u; for (let k = 0; k < A.count; k++) { const s = e.L[Q[k]]; v.set(B[k * 3] - Q[k] * 2, B[k * 3 + 1], B[k * 3 + 2]).applyEuler(s.r).add(s.p); A.setXYZ(k, v.x, v.y, v.z); } A.needsUpdate = true; }

  // sans arme, il va d'abord la reprendre. Il n'est pas inoffensif pour autant : son bras de métal frappe de près.
  *reprendArme() {
    const F = this.F, S = this.S, c = S.c, J = F.joueur, W = this.R; let t = 0; yield dt => { c.freine(dt); return (t += dt) > 2.6 || this.arme !== 'vol'; }; if (this.arme !== 'plantee') { this.rend(); return; }
    const E = F.espace, a = this.poignee, q = this.abord(a); if (!q) { this.rend(); return; } const y = q.y, fini = () => plat(c.p, q) < .32 || plat(c.p, a) < .72 && Math.abs(c.p.y - y) < .6; t = 0; let tr = 0; S.q = q.clone(); c.chemin = null; c.leve = c.tend = 0;
    yield dt => { t += dt; tr -= dt; c.regard = S.voit && plat(J.p, c.p) < 3.2 ? F.cam.position : this.fin; if (c.dem.enCoup && !S.pd) { c.freine(dt); if ((S.tCoup = (S.tCoup || 0) + dt) < .3) c.face(J.p, dt, 6); return false; } S.tCoup = 0; if (F.t < S.recT) { c.freine(dt); return false; } if (F.t > this.poingT && this.presDeMain()) { this.poingT = F.t + W.entrePoings; c.dem.coup('poing', { vitesse: 1.05 }); return false; } if (fini()) return true; if (tr <= 0 && !S.pd) { tr = .5; const C = S.trouve(q); if (C) c.chemin = C; } S.marche(dt, F.V.course * W.sansArme, .1, { garde: true }); return t > 9 && !F.histoire.regarde(S.tp, 1.6) || t > 16; };
    // la main se referme, il tire : une demi-seconde de dos
    c.chemin = null; t = 0; let pris = false; c.dem.coup('reprend', { haut: borne(a.y - c.p.y, .08, 1.7), vitesse: W.reprend }); this.surArrache = () => { pris = true; this.rend(); }; this.surPrend = () => { F.son('main_agrippe', { p: a, v: .9 }); }; yield dt => { t += dt; c.freine(dt); if (!pris) c.face(a, dt, 8); return pris && t > .72 / W.reprend || t > 2; }; this.surArrache = this.surPrend = null; if (!pris) this.rend(); S.bruit('lame_bois', S.tp, 'Il a repris sa hache', 1.2, 22); c.regard = F.cam.position;
  }
  // d'où la reprendre : la place libre la plus proche, du bon côté du mur, où il peut vraiment aller
  abord(a) { const E = this.F.espace, G = E.G, S = this.S, h = this.h?.d || HAUT, x = a.x - h.x * .25, z = a.z - h.z * .25, L = []; for (let i = -9; i <= 9; i++) for (let k = -9; k <= 9; k++) { const n = E.case(x + i * G.pas, z + k * G.pas, S.c.p.y, 0, 1); if (n < 0) continue; const q = E.point(n); if (Math.abs(q.y - S.c.p.y) < 1.6 && a.y - q.y > -.2 && a.y - q.y < 2.2) L.push([q, Math.hypot(q.x - x, q.z - z)]); } L.sort((p, q) => p[1] - q[1]); let m = null, b = 1e9; for (let i = 0; i < L.length && i < 60; i += i < 6 ? 1 : 6) { const C = S.trouve(L[i][0]); if (!C) continue; const c = C.long + L[i][1] * 6; if (c < b) { b = c; m = L[i][0]; } if (i < 6 && C.long < 12) break; } return m; }
  // il la tient de nouveau
  rend() { this.arme = 'main'; this.h = null; const d = this.S.c?.dem; if (d) d.nue = false; this.montre(false); this.souffle?.stop?.(.05); this.souffle = null; }
  presDeMain() { const S = this.S, J = this.F.joueur, c = S.c, d = plat(J.p, c.p); return S.voit && !J.cache && d < this.R.poing && Math.abs(J.p.y - c.p.y) < 1 && this.F.t > S.recT; }
  // vrai si aucun meuble plus haut que la cuisse ne les sépare : la hache ne passe pas à travers une table ni un canapé
  entreNous() { const J = this.F.joueur, p = this.S.c.p; return this.F.espace.touche(this.u.copy(p).setY(p.y + .62), this.w.copy(J.p).setY(J.p.y + .62)); }
  // un coup porte-t-il ? même règle pour le poing et pour la hache
  frappe(portee, large = 1.05) { const F = this.F, S = this.S, c = S.c, J = F.joueur, d = plat(J.p, c.p), a = Math.abs(ang(Math.atan2(J.p.x - c.p.x, J.p.z - c.p.z) - c.ry)); return d < portee && a < large && Math.abs(J.p.y - c.p.y) < 1.2 && (!J.cache || J.vuEntrer) && F.espace.touche(this.u.copy(c.p).setY(c.p.y + 1.1), this.w.copy(J.p).setY(J.p.y + 1)) && this.entreNous() && F.histoire.touche(S.cause || 'course'); }
  // les instants des gestes, annoncés par la démarche. Vrai si c'était l'affaire de ce fichier.
  surCoup(n, q) {
    const F = this.F, S = this.S; if (n === 'poing') { if (q === 'siffle') { F.son('tissu_frotte', { p: S.tp, v: 1.2 }); F.son('simon_leve', { p: S.tp, v: .9 }); S.surLeve?.(); } if (q === 'touche') { if (this.frappe(this.R.poing + .28)) S.recT = F.t + F.V.plante * .8; else S.recT = F.t + .55; } return true; }
    if (n === 'lance') { if (q === 'pret') F.son('simon_leve', { p: S.tp, v: .8 }); if (q === 'part') this.surPart?.(); return true; }
    if (n === 'reprend') { if (q === 'prend') this.surPrend?.(); if (q === 'arrache') this.surArrache?.(); return true; }
    if (n === 'glisse' && q === 'main') this.surMain?.(); return n === 'glisse';
  }
}
const HAUT = new V(0, 1, 0), l0 = (J, c) => Math.hypot(J.p.x - c.p.x, J.p.z - c.p.z);
