// Ceux qui rôdent dans l'intro : leur corps est dans creature.js, ici on trouve ce qu'ils font. Et les papiers soulevés par un coup. Yiero et sa main : yiero.js.
// On doit d'abord les prendre pour un arbre ou un drap, puis voir que ça a des mains.
import * as THREE from 'three';
import { LUMIERES, commun, NL } from '../../noyau/lumiere.js';
import { reglages } from '../../noyau/reglages.js';
import { Corps } from './creature.js';
export { Corps, vers, atteint, wp, wq } from './creature.js';
const V = THREE.Vector3, PI = Math.PI, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, doux = (x, a = 0, b = 1) => { x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const ang = a => { a = (a + PI) % (2 * PI); return (a < 0 ? a + 2 * PI : a) - PI; }, amorti = (k, dt) => 1 - Math.exp(-k * dt), hz = (a = 0, b = 1) => a + Math.random() * (b - a), suite = (g = 7) => () => (g = g * 16807 % 2147483647) / 2147483647;
const v1 = new V(), v2 = new V(), v3 = new V(), v4 = new V(), v5 = new V();
let tac = 0, tacT = -1;
export const horloge = t => { const k = reglages.clignote !== false ? 9 : 2; const n = Math.floor(t * k); if (n !== tacT) { tacT = n; tac = Math.random() * 40; } return tac; };

// ───────────────────────────── voir et être vu
const P0 = new V(), P1 = new V();
// le point est-il dans l'image ? marge > 1 : un peu plus large que l'image
export function dansChamp(cam, p, marge = 1) { P0.copy(p).project(cam); return P0.z < 1 && P0.z > -1 && Math.abs(P0.x) < marge && Math.abs(P0.y) < marge * 1.15; }
// un être debout en p (hauteur h) est-il visible ? tête, poitrine, puis genoux
export function vu(F, p, h = 2.2, marge = 1.02) { const c = F.cam.position; for (const k of [.88, .55, .2]) { P1.set(p.x, p.y + h * k, p.z); if (dansChamp(F.cam, P1, marge) && F.espace.voit(c, P1)) return true; } return false; }
export const bruit = (F, n, o) => F.sons?.table?.[n] ? F.sons.joue(n, o) : null; // un son qui n'existe pas encore ne casse rien
export const joueurDe = F => F.joueur?.p || F.cam.position;

// ───────────────────────────── une créature
/* Modes (mode(nom, options)) :
   fige     elle garde sa pose (debout, tapie : réglés par pose(dr, bas)) et regarde ce qu'on lui dit
   marche   { route: [[x, z]…], vitesse, dr, pas: son, surArrive } va d'un point à l'autre, debout ou à quatre pattes
   poursuit { vitesse: 3.7, ecart: 0, but: Vector3 } court à quatre pattes vers le joueur (ou vers but)
   attend   { centre: [x, z], r: 4, angle, pose: 0…3 } au bord d'un cercle de lumière, qu'elle ne franchit jamais ; elle penche la tête, trop loin
   fuit     { vitesse: 7, dir } repart dans le bois ; elle n'y est plus quand on ne peut plus la voir
   attrape  { t: .16 } bondit devant les yeux : pour une prise. surTouche(créature) est appelé quand elle arrive au contact. */
const DEBOUT = [1, 0, 1, .12], TAPIE = [0, .1, 0, 1]; // les quatre façons d'attendre
export class Bete {
  constructor(F, o = {}) { Object.assign(this, { F, o, p: new V(), v: new V(), r: .26, H: 1.5, ry: 0, rb: 0, ech: o.ech || 1, visible: false, nomMode: 'fige', m: {}, vit: 0, t: 0, tm: 0, distance: 99, regardee: false, tVu: 0, tPasVu: 9, fond: 0, fondBut: 0, dr: 0, drBut: 0, vDr: 2.2, bas: 0, basBut: 0, tilt: 0, tiltBut: 0, vTilt: 1.2, gueule: 0, courbe: 0, tChoc: 0, tVue: Math.random() * .05, surTouche: o.surTouche || null, id: Math.random(), muette: !!o.muette }); this.prete = false; }
  async charge() { const C = this.corps = new Corps(this.o.type || 'bouche', this.ech); this.g = C.g; this.u = C.u; if (this.o.brume !== undefined) C.u.uBrk.value = this.o.brume; C.maille.visible = false; C.surPas = (n, v, q) => this.pas(n, v, q); this.F.scene.add(C.g); this.prete = true; return this; }
  place(x, z, ry = this.ry) { this.p.set(x, this.F.espace.hauteur(x, z, this.p.y), z); this.ry = this.rb = ry; this.v.set(0, 0, 0); this.vit = 0; { const J = joueurDe(this.F); this.distance = Math.hypot(this.p.x - J.x, this.p.z - J.z); } if (this.corps) this.corps.neuf = true; return this; }
  montre(oui, fondu = 0) { if (!oui) this.tais(); if (oui && !this.visible) { this.fond = fondu ? 1 : 0; if (this.corps) this.corps.neuf = true; } this.visible = oui; this.fondBut = oui ? 0 : 1; this.fondu = fondu; if (!fondu) { this.fond = oui ? 0 : 1; if (this.corps) this.corps.maille.visible = oui; } this.ombre(); return this; }
  ombre() { v1.copy(this.p); v1.y += 1.1; this.F.lum?.bouge?.(v1, 1.6); }
  tais() { this.mur?.stop?.(.4); this.mur = null; }
  mode(n, o = {}) { if (n !== 'attend') this.tais(); this.nomMode = n; this.m = o; this.tm = 0; this.tVu = 0; this.mains = null; if (n !== 'attrape') this.saute = 0; if (n === 'attend') this.posee = false; if (n === 'attrape') this.dep = this.p.clone(); if (n === 'marche') this.etape = 0; return this; }
  // l'habit : amb (combien la lumière de la pièce la touche), bord (un liseré, en couleur), brume (combien elle s'y fond), lampe (combien les lampes la trouvent : .2, une silhouette)
  habit({ amb = 1, bord = [0, 0, 0], brume = .55, lampe = 1 } = {}) { const u = this.u; if (u) { u.uAmb.value = amb; u.uLam.value = lampe; u.uBord.value.setRGB(...bord); u.uBrk.value = brume; } return this; }
  taille(e) { this.ech = e; this.corps?.echelle(e); return this; }
  pose(dr = 1, bas = 0, vite = true) { this.drBut = dr; this.basBut = bas; if (vite) { this.dr = dr; this.bas = bas; if (this.corps) this.corps.neuf = true; } return this; }
  tete(o = new V()) { return this.corps.tete(o); }
  pas(n, v, q) { if (!this.visible || this.muette || this.distance > 26 || this.dr < .5 && n[1] === 'D') return; const s = this.sonPas || (this.F.zone === 'foret' ? 'pas_feuilles' : 'pas_carrelage'); bruit(this.F, s, { p: q, v: lim((this.dr > .5 ? .5 : .42) + v * .05, 0, .85), r: (n[0] === 'm' ? .82 : .66) * hz(.94, 1.06), portee: 26 }); }
  // avance vers un point en glissant le long des obstacles ; un tronc pris de plein fouet la couche
  marche(dt, q, vit, tour = 7) {
    const dx = q.x - this.p.x, dz = q.z - this.p.z, d = Math.hypot(dx, dz); if (this.corps?.tombe) { this.arrete(); return d; } if (d < .05) { this.arrete(); return d; } const e = ang(Math.atan2(dx, dz) - this.ry); this.ry += e * Math.min(1, dt * tour); const v0 = Math.min(vit, d / dt) * Math.max(.35, 1 - Math.abs(e) * .35); this.va = (this.va ?? 0) + lim(v0 - (this.va ?? 0), -dt * 26, dt * 15); const v = Math.min(this.va, v0); this.v.set(Math.sin(this.ry) * v, 0, Math.cos(this.ry) * v);
    const x = this.p.x, z = this.p.z; this.bute = null; if (this.m.libre) { this.p.addScaledVector(this.v, dt); this.p.y = this.F.espace.hauteur(this.p.x, this.p.z, this.p.y); } else this.F.espace.bouge(this, dt); this.vit = Math.hypot(this.p.x - x, this.p.z - z) / Math.max(dt, 1e-4); this.coince = this.vit < vit * .3 ? (this.coince || 0) + dt : 0;
    if (this.tombable && this.bute?.son === 'arbre' && v > 3.4 && this.vit < v * .62 && this.t > this.tChoc) this.choc(); return d;
  }
  choc() { this.tChoc = this.t + hz(5, 9); this.corps.chute(Math.random() < .5 ? 1 : -1, hz(1.25, 1.7)); this.arrete(); this.nbChocs = (this.nbChocs || 0) + 1; bruit(this.F, 'main_abat', { p: this.p, v: .7, r: .8, portee: 30 }); bruit(this.F, 'branche', { p: this.p, v: .9, r: .8, portee: 30 }); }
  passe(b) { return !!b.bord; } // les murs invisibles du sentier retiennent le joueur, pas elles ; les troncs, si
  arrete() { this.v.set(0, 0, 0); this.vit = 0; this.va = 0; }
  court() { this.drBut = 0; this.basBut = 0; this.vDr = 3.2; }
  tourneVers(q, dt, k = 5) { this.ry += ang(Math.atan2(q.x - this.p.x, q.z - this.p.z) - this.ry) * (dt ? Math.min(1, dt * k) : 1); if (!dt) this.rb = this.ry; }
  craque(v = .6) { bruit(this.F, 'branche', { p: this.p, v, r: hz(1.5, 1.9), portee: 18 }); } // une articulation
  maj(dt) {
    if (!this.prete) return; const F = this.F, J = joueurDe(F), c = F.cam.position, K = this.corps; this.t += dt; if (this.fondu) { const k = dt / this.fondu; this.fond += lim(this.fondBut - this.fond, -k, k); if (this.fond === this.fondBut) this.fondu = 0; } const la = this.visible || this.fond < 1; K.maille.visible = la; if (!la) { this.regardee = false; return; }
    this.tm += dt; this.distance = Math.hypot(this.p.x - J.x, this.p.z - J.z); if ((this.tVue -= dt) <= 0) { this.tVue = .05; this.regardee = vu(F, this.p, this.H * (.7 + this.dr) + .4); } if (this.regardee) { this.tVu += dt; this.tPasVu = 0; } else this.tPasVu += dt;
    this.regard = c; this['m_' + this.nomMode]?.(dt, J, c); this.dr += lim(this.drBut - this.dr, -dt * this.vDr, dt * this.vDr); this.bas += (this.basBut - this.bas) * amorti(5, dt); this.tilt += (this.tiltBut - this.tilt) * Math.min(1, dt * this.vTilt); this.rb += ang(this.ry - this.rb) * Math.min(1, dt * 14);
    K.p.copy(this.p); K.ry = this.rb; K.dr = doux(this.dr); K.bas = this.bas; K.tilt = this.tilt; K.regard = this.yeux0 ? null : this.vise || this.regard; K.gueule = this.gueule; K.courbe = this.courbe; K.mains = this.mains; K.saute = this.saute || 0; K.u.uFond.value = this.fond; K.maj(dt);
    if ((this.tOmb = (this.tOmb || 0) - dt) < 0 && (this.vit > .1 || this.dr !== this.drBut)) { this.tOmb = .06; this.ombre(); }
  }
  m_fige() { this.arrete(); }
  m_marche(dt) { const o = this.m, R = o.route, q = R[this.etape]; if (!q) { this.arrete(); return; } this.drBut = o.dr ?? 1; v3.set(q[0], 0, q[1]); if (this.marche(dt, v3, o.vitesse ?? 1.5, o.tour ?? 5) < (o.pres ?? .18) || this.coince > 1.5) { this.coince = 0; if (++this.etape >= R.length) { this.arrete(); if (o.ry !== undefined) this.ry = this.ry + ang(o.ry - this.ry); const f = o.surArrive; o.surArrive = null; f?.(this); } } if (o.regard) this.vise = o.regard; }
  touche() { if (this.touchee) return; this.touchee = true; this.surTouche?.(this); this.m.surTouche?.(this); }
  // ── à quatre pattes
  m_poursuit(dt, J, c) {
    const o = this.m, but = o.but || J, d = Math.hypot(but.x - this.p.x, but.z - this.p.z); this.court(); this.gueule = lim(1.4 - d / 7, .2, 1); this.tiltBut = Math.sin(this.t * 1.3 + this.id * 9) * .3; if (o.fixe && this.regardee) { this.arrete(); return; }
    if (!o.but && d < (o.ecart || 0)) { const j = o.ecart - d; this.p.x -= (but.x - this.p.x) / d * Math.min(j, dt * 3); this.p.z -= (but.z - this.p.z) / d * Math.min(j, dt * 3); this.tourneVers(but, dt); return; } if (!o.but && d < (o.pres ?? 1.15)) { this.arrete(); this.tourneVers(J, dt); this.touche(); return; }
    this.marche(dt, but, o.vitesse ?? 3.7, 8); if (this.coince > .7 && !this.regardee) this.contourne(J);
  }
  contourne(J) { for (let i = 0; i < 8; i++) { const a = Math.random() * 6.28, d = Math.max(2.5, this.distance * .9); v1.set(J.x + Math.sin(a) * d, this.p.y, J.z + Math.cos(a) * d); if (vu(this.F, v1, 2.2, 1.25)) continue; this.place(v1.x, v1.z); this.F.espace.degage?.(this); this.coince = 0; return; } }
  // ── au bord de la lumière
  m_attend(dt, J, c) {
    const o = this.m, C = o.centre || [0, 0], r = (o.r ?? 4) + .45, a0 = o.angle ?? Math.atan2(this.p.x - C[0], this.p.z - C[1]), but = v3.set(C[0] + Math.sin(a0) * r, this.p.y, C[1] + Math.cos(a0) * r), loin = Math.hypot(but.x - this.p.x, but.z - this.p.z), P = o.pose ?? 0;
    if (loin > .35 && !this.posee) { this.court(); this.marche(dt, but, o.vitesse ?? 4.4, 9); const dc = Math.hypot(this.p.x - C[0], this.p.z - C[1]); if (dc < r) { const k = r / dc; this.p.x = C[0] + (this.p.x - C[0]) * k; this.p.z = C[1] + (this.p.z - C[1]) * k; } if (this.coince > 1) this.posee = true; return; }
    if (!this.posee) this.posee = true; if (!this.rangee) { this.rangee = true; this.tTic = hz(.6, 2.5); this.tDr = hz(.4, 1.8); } this.arrete(); const e = ang(Math.atan2(J.x - this.p.x, J.z - this.p.z) - this.ry); this.ry += e * Math.min(1, dt * 2.2);
    if ((this.tDr -= dt) < 0 && this.drBut !== DEBOUT[P]) { this.vDr = .62; this.drBut = DEBOUT[P]; this.basBut = TAPIE[P]; this.craque(.5); } if (!o.muet && !this.mur) this.mur = bruit(this.F, 'ombre_murmure', { p: this.p, v: .5, boucle: true });
    if ((this.tTic -= dt) < 0) { this.tTic = hz(1.8, 5); const b = Math.random() < .35; this.vTilt = b ? 20 : .9; if (b) this.craque(.35); this.tiltBut = (this.tilt > 0 ? -1 : 1) * hz(.35, b ? 1.9 : 1); this.gueule = hz(0, .5); if (P === 2) this.tendre = !this.tendre; }
    // une main cherche la limite, la touche, se retire
    if (P === 2) { this.kM = (this.kM || 0) + ((this.tendre && this.dr > .9 ? 1 : 0) - (this.kM || 0)) * Math.min(1, dt * (this.tendre ? 1.1 : 14)); const s = this.id < .5 ? 'G' : 'D', k = s === 'G' ? 1 : -1, x = Math.sin(this.ry), z = Math.cos(this.ry), l = .30 + .34 * this.kM; this.mains = this.kM > .02 ? { [s]: { p: new V(this.p.x + x * l + z * k * .2, this.p.y + (1.05 + .55 * this.kM) * this.ech, this.p.z + z * l - x * k * .2), pole: new V(z * k, -.8, -x * k), k: Math.min(1, this.kM * 1.6), vers: new V(this.p.x + x * (l + .15) + z * k * .2, this.p.y + 3, this.p.z + z * (l + .15) - x * k * .2) } } : null; }
  }
  m_fuit(dt, J) { const o = this.m; this.rangee = false; if (!o.dir) o.dir = new V(this.p.x - J.x, 0, this.p.z - J.z).normalize(); if (!o.cri && !o.muet) { o.cri = 1; bruit(this.F, 'ombre_cri', { p: this.p, v: .5, r: 1.2 }); } this.court(); v3.copy(this.p).addScaledVector(o.dir, 4); this.marche(dt, v3, o.vitesse ?? 7, 10); if (this.fondBut < 1 && (this.tm > .4 && !this.regardee || this.distance > 21 || this.tm > (o.duree ?? 5))) this.montre(false, this.regardee ? .8 : 0); }
  // ── devant les yeux : le visage collé, les mains de chaque côté de l'image
  m_attrape(dt, J, c) {
    const F = this.F, k = lim(this.tm / (this.m.t ?? .16)), D = F.cam.getWorldDirection(v5), l = Math.atan2(-D.x, -D.z), fx = -Math.sin(l), fz = -Math.cos(l), d = this.m.d ?? .46, K = this.corps; this.drBut = this.dr = mix(this.dr, .9, k); this.basBut = 0; this.gueule = .3 + .8 * doux(this.tm, .05, .5); this.tilt = this.tiltBut = .3 + Math.sin(this.tm * 31) * .05; this.ry = this.rb = Math.atan2(-fx, -fz); this.arrete(); K.vTete = 40; this.yeux0 = false;
    this.tete(v3); v4.copy(c).addScaledVector(D, d); v4.y -= .02; const e = k >= 1 ? 1 : k * .5; this.p.x += (v4.x - v3.x) * e; this.p.z += (v4.z - v3.z) * e; this.saute = (this.saute || 0) + (v4.y - v3.y) * e; K.p.copy(this.p);
    const ec = Math.max(0, this.ech - .93) * .75; // les plus grandes ont les doigts plus longs : ils encadrent le visage, ils ne le barrent pas
    this.mains = {}; for (const [s, j] of [['G', 1], ['D', -1]]) { const px = fz * j, pz = -fx * j; this.mains[s] = { p: new V(c.x + fx * .36 + px * (.34 + ec), c.y - .10 - ec * .5 + D.y * .3, c.z + fz * .36 + pz * (.34 + ec)), pole: new V(px, .5, pz), k, vers: new V(c.x + px * (.16 + ec) + fx * ec, c.y + .10 + ec + D.y * .2, c.z + pz * (.16 + ec) + fz * ec), doigts: .5 }; }
  }
  etat() { return { p: this.p.toArray(), ry: this.ry, visible: this.visible, mode: this.nomMode, dr: this.dr }; }
  libere() { this.tais(); this.corps?.libere(); this.prete = false; }
}
// ───────────────────────────── la meute : quatre, jamais deux pareilles
/* poursuite(route, { ecart: 7, vitesse: 3.7, bord: 3, front: 12 }) : route = axe du chemin [[x, z]…], du départ vers l'école.
   Deux derrière, sur le chemin ; une sur le côté, entre les troncs ; la dernière coupe la route, toujours loin devant : debout, puis d'un trait.
   Celle que l'on regarde bien en face s'arrête et se redresse ; elle a gagné du terrain dès qu'on se retourne. Fixée plus de deux secondes, elle vient debout, en marchant. Si l'on ralentit, celles de derrière arrivent : surTouche(créature).
   cercle([x, z], r, { de, a }) : elles viennent se ranger au bord de la lumière, entre les angles de et a (0 = vers +z), et n'entrent pas. */
const SORTES = [['cheveux', 1.16], ['bouche', 1.10], ['lisse', 1.10], ['grand', 1.02]];
export class Meute {
  constructor(F, n = 4, o = {}) { Object.assign(this, { F, o, mode: null, L: Array.from({ length: Math.max(1, n) }, (_, i) => new Bete(F, { type: SORTES[i % 4][0], ech: SORTES[i % 4][1], ...o })), surTouche: o.surTouche || null, t: 0, tBruit: 1 }); this.L.forEach((O, i) => { O.tombable = i > 1; }); }
  async charge() { for (const O of this.L) await O.charge(); return this; }
  // position le long du chemin
  axe(route) { const L = [0]; for (let i = 1; i < route.length; i++) L.push(L[i - 1] + Math.hypot(route[i][0] - route[i - 1][0], route[i][1] - route[i - 1][1])); this.route = route; this.long = L; this.sJ = null; }
  point(s, l = 0, o = new V()) { const R = this.route, L = this.long, fin = L[L.length - 1]; let i = 1; while (i < R.length - 1 && L[i] < s) i++; const k = (s - L[i - 1]) / Math.max(.01, L[i] - L[i - 1]), dx = (R[i][0] - R[i - 1][0]) / Math.max(.01, L[i] - L[i - 1]), dz = (R[i][1] - R[i - 1][1]) / Math.max(.01, L[i] - L[i - 1]), K = s > fin || s < 0 ? (s - L[i - 1]) : k * (L[i] - L[i - 1]); return o.set(R[i - 1][0] + dx * K - dz * l, 0, R[i - 1][1] + dz * K + dx * l); }
  abscisse(p) { const R = this.route, L = this.long; let m = 1e9, s = 0; for (let i = 1; i < R.length; i++) { const ax = R[i - 1][0], az = R[i - 1][1], dx = R[i][0] - ax, dz = R[i][1] - az, l2 = dx * dx + dz * dz || 1, k = lim(((p.x - ax) * dx + (p.z - az) * dz) / l2), d = Math.hypot(p.x - ax - dx * k, p.z - az - dz * k); if (d < m) { m = d; s = L[i - 1] + k * Math.sqrt(l2); } } return s; }
  poursuite(route, o = {}) {
    this.mode = 'poursuite'; this.p = { ecart: 7, vitesse: 3.7, bord: 3, front: 12, ...o }; this.axe(route); const J = joueurDe(this.F), s = this.sJ = this.abscisse(J); this.vJ = 4;
    this.L.forEach((O, i) => { const c = O.c = { role: i < 2 && this.L.length > 3 || !i ? 'dos' : i === this.L.length - 1 && this.L.length > 2 ? 'coupe' : 'flanc', cote: i & 1 ? 1 : -1, k: hz(), t: 0, vu: 0 }; c.ds = c.role === 'dos' ? -this.p.ecart - i * 4.5 : c.role === 'coupe' ? this.p.front + 6 : hz(3, 9); c.l = c.role === 'dos' ? (i ? 1.6 : -.3) : c.cote * (this.p.bord + hz(1, 4)); O.mode('meute'); O.montre(true, .5); O.surTouche = q => this.surTouche?.(q); O.touchee = false; O.rangee = false; const q = this.point(s + c.ds, c.l, v3); O.place(q.x, q.z, Math.atan2(J.x - q.x, J.z - q.z)); O.pose(0, 0); }); return this;
  }
  cercle(C, r, o = {}) { this.mode = 'cercle'; const c = Array.isArray(C) ? C : [C.x, C.z], n = this.L.length, de = o.de ?? -1.2, a = o.a ?? 1.2; this.L.forEach((O, i) => { const an = de + (a - de) * (n < 2 ? .5 : i / (n - 1)) + hz(-.06, .06); O.rangee = false; if (!O.visible) O.montre(true, .4); O.mode('attend', { centre: c, r: r + (i % 3) * .22, angle: an, pose: o.poses?.[i] ?? [0, 3, 2, 1, 0][i % 5], vitesse: o.vitesse ?? 5, muet: i % 3 > 0 }); }); return this; }
  disperse(o) { this.mode = 'disperse'; this.L.forEach(O => O.visible && O.mode('fuit', { ...o })); return this; }
  montre(oui, f) { this.L.forEach(O => O.montre(oui, f)); if (!oui) this.mode = null; return this; }
  habit(o) { this.L.forEach(O => O.habit(o)); return this; }
  get plusPres() { return this.L.reduce((m, O) => O.visible && O.distance < (m?.distance ?? 1e9) ? O : m, null); }
  maj(dt) { this.t += dt; if (this.mode === 'poursuite') { this.mene(dt); this.autour(dt); } for (const O of this.L) O.maj(dt); }
  // on en voit quatre ; on en entend partout
  autour(dt) { if ((this.tBruit -= dt) > 0) return; this.tBruit = hz(.5, 1.5); const J = joueurDe(this.F), a = Math.random() * 6.28, d = hz(6, 15), p = new V(J.x + Math.sin(a) * d, 1, J.z + Math.cos(a) * d), k = Math.random(); k < .62 ? bruit(this.F, 'branche', { p, v: hz(.35, .7), r: hz(.7, 1.1), portee: 24 }) : k < .9 ? bruit(this.F, 'pas_feuilles', { p, v: .6, r: .7, portee: 24 }) : bruit(this.F, 'ombre_cri', { p, v: .35, r: hz(.7, .9), portee: 34 }); }
  mene(dt) {
    const F = this.F, J = joueurDe(F), P = this.p, s = this.abscisse(J), ds = lim((s - this.sJ) / Math.max(dt, 1e-3), -6, 6); this.vJ += (ds - this.vJ) * Math.min(1, dt * 2.5); this.sJ = s; const fw = F.cam.getWorldDirection(v5);
    for (const O of this.L) {
      const c = O.c; if (!O.visible) continue; c.t += dt; const dx = O.p.x - F.cam.position.x, dz = O.p.z - F.cam.position.z, d = Math.hypot(dx, dz) || 1, face = (dx * fw.x + dz * fw.z) / (d * Math.hypot(fw.x, fw.z)), fixe = O.regardee && face > .955 && d < 26 && c.role !== 'coupe'; c.vu = fixe ? c.vu + dt : 0; c.pat = fixe ? (c.pat || 0) + dt : Math.max(0, (c.pat || 0) - dt * .5); O.gueule = lim(1.25 - d / 9, .1, 1);
      if (O.corps.tombe) { O.arrete(); continue; } if (!fixe && (c.role !== 'coupe' || c.passe)) O.court(); if (O.vit > .5) { O.tiltBut = Math.sin(this.t * 1.1 + c.k * 9) * .35; O.vTilt = 3; }
      if (c.vu > .12) { O.arrete(); if (!c.lev) { c.lev = 1; O.craque(.7); } O.vDr = .85; O.drBut = 1; O.tiltBut = (c.k < .5 ? 1 : -1) * 1.15; O.vTilt = 1.1; O.tourneVers(J, dt, 4);
        // la fixer ne la tient pas longtemps : elle vient quand même, debout, sans courir, de plus en plus vite
        if (c.pat > 2.2 && O.dr > .8) { O.marche(dt, v3.set(J.x, 0, J.z), Math.min(2.6, .8 + (c.pat - 2.2) * .3), 5); c.e = Math.max(.9, d); if (Math.hypot(O.p.x - J.x, O.p.z - J.z) < (P.pres ?? 1.15)) O.touche(); } continue; } c.lev = 0; // regardée en face : elle se redresse, sans hâte
      if (c.role === 'dos') { // l'écart se resserre dès que l'on n'avance plus assez vite
        c.e = Math.max(.9, Math.min(P.ecart * 1.6 + 5, (c.e ?? -c.ds) + (this.vJ - P.vitesse) * dt)); if (this.vJ > P.vitesse && c.e > -c.ds) c.e += (-c.ds - c.e) * dt * .5; const q = this.point(s - c.e, c.l * lim((c.e - 1) / 3) + Math.sin(this.t * .9 + c.k * 6) * .5 * lim(c.e / 6), v3); O.marche(dt, q, Math.max(P.vitesse, this.vJ) * 1.5, 8); if (Math.hypot(O.p.x - J.x, O.p.z - J.z) < (P.pres ?? 1.15)) O.touche();
      } else if (c.role === 'flanc') { // entre les troncs, un peu devant, un peu derrière
        if ((c.chg = (c.chg ?? 2) - dt) < 0) { c.chg = hz(1.6, 4); c.ds = hz(1, 11); c.l = c.cote * (P.bord + hz(.8, 5.5)); } const q = this.point(s + c.ds, c.l, v3); if (d > 20 && !O.regardee || O.coince > 1 && !O.regardee) this.replace(O, s); else O.marche(dt, q, Math.max(P.vitesse, this.vJ) * 1.45, 8);
      } else { // loin devant : elle attend debout au bord, puis traverse d'une traite
        const e = c.s === undefined ? 99 : c.s - s; if ((c.s === undefined || e < 4 && !c.passe || c.passe && !O.regardee && c.t > 1) && !(O.regardee && O.fond < .5)) { if (e < 9 || !O.regardee || c.s === undefined) { c.cote *= -1; c.passe = false; c.s = s + P.front + hz(5, 9); const q = this.point(c.s, c.cote * (P.bord + 1.6), v3); if (c.s < this.long[this.long.length - 1] - 6 && (Math.hypot(q.x - J.x, q.z - J.z) > 19 || !vu(F, q, 2.2, 1))) { O.montre(false); O.arrete(); O.place(q.x, q.z, Math.atan2(J.x - q.x, J.z - q.z)); O.pose(1, 0); O.tiltBut = hz(-.7, .7); O.montre(true, .8); } else { c.s = undefined; if (O.p.distanceTo(J) < 12 && !O.regardee) this.replace(O, s); } } }
        else if (!c.passe) { if (e < P.front) { c.passe = true; c.t = 0; bruit(F, 'ombre_cri', { p: O.p, v: .5, portee: 40 }); } } else { const q = this.point(c.s + 1.5, -c.cote * (P.bord + 6), v3); O.marche(dt, q, 8.5, 12); }
      } }
  }
  // hors de la vue : elle a coupé à travers bois
  replace(O, s) { const c = O.c; for (let i = 0; i < 6; i++) { const q = this.point(s + hz(-6, 9), c.cote * (this.p.bord + hz(1.5, 6)), v3); if (vu(this.F, q, 2.2, 1.1)) { c.cote *= -1; continue; } O.place(q.x, q.z, Math.atan2(joueurDe(this.F).x - q.x, joueurDe(this.F).z - q.z)); this.F.espace.degage?.(O); O.coince = 0; return; } }
  libere() { this.L.forEach(O => O.libere()); }
}

// ───────────────────────────── les papiers soulevés par un coup : quatre-vingts bouts, un seul appel ; tout près de l'œil ils rétrécissent, jamais une feuille ne bouche la vue
const VP = /*glsl*/`in vec4 aP; out vec3 vN, vW; out vec2 vU; flat out float vH; uniform vec3 uO; uniform float uAge, uF; float hs(float x){ return fract(sin(x * 127.1 + 3.7) * 43758.5453); }
void main(){ float g = aP.z, a = g * 6.2832, v = (2.2 + 6.5 * hs(g * 7.)) * uF, t = max(0., uAge - .05 * hs(g * 3.)), f = 1. - exp(-t * 2.6); vec3 p = uO + vec3(cos(a), 0., sin(a)) * (.5 * uF + v * f / 2.6); float h0 = (1.2 + 4.2 * hs(g * 11.)) * sqrt(uF), tc = .38 + .12 * hs(g * 5.); float y = h0 * f / 2.6 * 2.2 - .55 * max(0., t - tc) * (1. + hs(g * 13.)); float pose = step(y, .015); y = max(y, .012 + .004 * hs(g)); p.y += y; p.xz += (1. - pose) * .16 * vec2(sin(t * 3.1 + g * 50.), cos(t * 2.7 + g * 31.));
 float b = mix(t * (3. + 6. * hs(g * 17.)) + g * 40., 0., pose), c = mix(t * (2. + 5. * hs(g * 19.)), 0., pose), e = g * 90.; vec3 q = vec3(aP.x, 0., aP.y) * aP.w * (1. - smoothstep(5., 6.5, uAge)) * step(.001, uAge); vec3 n = vec3(0., 1., 0.); mat3 R = mat3(cos(e), 0., -sin(e), 0., 1., 0., sin(e), 0., cos(e)) * mat3(1., 0., 0., 0., cos(b), sin(b), 0., -sin(b), cos(b)) * mat3(cos(c), sin(c), 0., -sin(c), cos(c), 0., 0., 0., 1.); vN = R * n; vH = hs(g * 23.); vU = aP.xy; q *= smoothstep(.45, 2., distance(p, cameraPosition)); p += R * q; vW = p; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`;
const FP = /*glsl*/`precision highp float; in vec3 vN, vW; in vec2 vU; flat in float vH; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn;
${LUMIERES}
void main(){ if (abs(vU.x) > .92 - .22 * fract(sin(floor(vU.y * 9.) * 91. + vH * 60.) * 437.) || abs(vU.y) > .94 - .18 * fract(sin(floor(vU.x * 8.) * 53. + vH * 31.) * 837.)) discard; vec3 D = cameraPosition - vW; float d = max(length(D), 1e-4); D /= d; vec3 N = normalize(vN + vec3(0., 1e-9, 0.)); if (dot(N, D) < 0.) N = -N; vec3 l = uPAmb[pieceDe(vW)].rgb; for (int i = 0; i < ${NL}; i++) { if (i >= uNL) break; vec3 L; vec3 a = lampe(i, vW, N, L); l += a * (.25 + .75 * max(0., dot(N, L))); } float li = step(.35, vH) * step(.55, fract(vU.y * 5.)) * step(abs(vU.x), .7) * step(.2, vU.y + .9); vec3 c = mix(vec3(.62, .58, .52), vec3(.02), step(.62, vH) * .97) * (1. - .55 * li) * l * 1.6; c = mix(uBr.rgb, c, exp(-d * uBr.w)); s = vec4(sain(c), 1.); sn = vec4(normalize((viewMatrix * vec4(N, 0.)).xyz), d); }`;
export class Papiers {
  constructor(F, n = 80) { const P = [], I = [], h = suite(19); for (let i = 0; i < n; i++) { const g = (i + h() * .8) / n, t = .05 + h() * h() * .16; for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) P.push(x, y * 1.35, g, t); const b = i * 4; I.push(b, b + 1, b + 2, b, b + 2, b + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 12), 3)); g.setAttribute('aP', new THREE.BufferAttribute(new Float32Array(P), 4)); g.setIndex(I); this.u = { ...commun, uO: { value: new V() }, uAge: { value: 0 }, uF: { value: 1 } }; this.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: this.u, vertexShader: VP, fragmentShader: FP, side: THREE.DoubleSide })); this.m.frustumCulled = false; this.m.userData.sansOmbre = 1; this.m.visible = false; F.scene.add(this.m); }
  jette(p, force = 1) { this.u.uO.value.copy(p); this.u.uAge.value = .001; this.u.uF.value = force; this.m.visible = true; return this; }
  maj(dt) { if (this.m.visible && (this.u.uAge.value += dt) > 6.6) this.m.visible = false; }
  libere() { this.m.removeFromParent(); this.m.geometry.dispose(); this.m.material.dispose(); }
}
