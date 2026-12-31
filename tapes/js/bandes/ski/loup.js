// Werewolf. Elle ne « voit » presque pas : elle suit les pas dans la neige. Elle s'arrête quand la piste s'arrête, renifle, et repart.
// Modes : rode → piste → renifle → chasse ; plus « scene » quand l'histoire la dirige, « absente » quand elle n'est pas là.
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { reglages as R } from '../../noyau/reglages.js';
import { lim, doux, dansGrotte, clair, surLac } from './decor.js';
const V = THREE.Vector3, PI = Math.PI, O = new V(), Q = new V(), D = new V(), ang = a => { a = (a + PI) % (2 * PI); return (a < 0 ? a + 2 * PI : a) - PI; };
export class Loup extends Personnage {
  constructor(F) {
    super(F.scene, F.espace, F.lum, { nom: 'werewolf', modele: 'werewolf', ech: 1.18, base: F.base, allure: 'zombi', visage: 'calme', etat: { r: .42, H: 2.4, visible: false, fin: 640, pasDeRegard: true, contour: .8, fil: .30 } }); this.F = F; this.mode = 'absente'; this.gueule = 0; this.foulee = 0; this.cote = 1; this.remet();
    this.surPas = (c, v) => { if (!this.visible) return; F.son('pas_neige', { p: this.p, v: .9 + Math.min(.6, this.vit * .12), r: .62, portee: 26 }); if (this.vit > 2.6) F.secousse(this.p, .22); };
  }
  async charge() {
    await super.charge(); const f = new Forme(); for (const c of [0, 1]) f.tube([[0, 0, 0], [c ? .1 : -.1, .16, .10], [c ? .30 : -.30, .20, .34], [c ? .34 : -.34, .06, .58]], [.045, .05, .036, .004], 'metal', '#8f1620', { n: 7 }); f.cyl([0, 0, 0], [0, -.05, -.5], .03, .024, 'bois', '#3a2a26', { n: 6 }); this.croc = f.mesh(papier()); this.croc.visible = false; this.scene.add(this.croc);
    const c = new Forme(); c.cyl([0, 0, 0], [0, 0, 1], .018, .018, 'metal', '#6c6f78', { n: 5, bouts: false }); this.chaine = c.mesh(papier()); this.chaine.visible = false; this.scene.add(this.chaine); const P = this.perso.anim, av = P.apres; P.apres = (A, dt) => { av?.(A, dt); this.pose(dt); }; return this;
  }
  remet() { Object.assign(this, { colere: 0, alerte: 0, tV: 0, tM: 0, tour: 0, aP: null, perdu: 0, trace: null, tChem: 0, dit0: 0, lanceT: 6, vol: null, grandit: 0, assomme: 0, cible: null, tCache: 0, gueuleV: 0, bras: 0, brasV: 0, porteV: 1, tVoix: 8, zone: null, surprise: 0, penche: 0, grand: false }); if (this.croc) this.croc.visible = this.chaine.visible = false; this.poseVol = null; }
  // la mâchoire, le dos qui se voûte quand elle suit une piste, le bras levé quand elle lance
  pose(dt) {
    const o = n => this.perso.os.get(n), r = (n, x, y = 0, z = 0) => { const b = o(n); if (b) b.rotation.x += x, b.rotation.y += y, b.rotation.z += z; }; this.gueule += (this.gueuleV - this.gueule) * Math.min(1, dt * 14); const p = this.mode === 'piste' || this.mode === 'renifle' ? 1 : this.mode === 'scene' ? this.penche || 0 : 0; this.nez = (this.nez || 0) + (p - (this.nez || 0)) * Math.min(1, dt * 3); r('machoire', this.gueule * .62 + Math.sin(this.F.t * 2.1) * .02); r('colonne', this.nez * .34); r('torse', this.nez * .22); r('cou', this.nez * .30); r('tete', this.nez * .14 + (this.mode === 'renifle' ? Math.sin(this.F.t * 9) * .05 : 0), this.mode === 'renifle' ? Math.sin(this.F.t * 1.7) * .5 : 0); this.bras += (this.brasV - this.bras) * Math.min(1, dt * 8); if (this.bras > .01) { r('bras_D', -2.2 * this.bras, 0, -.3 * this.bras); r('avant_D', -.6 * this.bras); }
  }
  get distance() { return Math.hypot(this.p.x - this.F.joueur.p.x, this.p.z - this.F.joueur.p.z); }
  montre(v) { super.montre(v); if (!v && this.croc) this.croc.visible = this.chaine.visible = false; }
  // apparaît hors de la vue, assez loin
  arrive(x, z, mode = 'rode') { const n = this.espace.case(x, z, 0, 20, 1), q = n >= 0 ? this.espace.point(n) : { x, z }; this.remet(); this.place(q.x, q.z, Math.atan2(this.F.joueur.p.x - q.x, this.F.joueur.p.z - q.z)); this.montre(true); this.met(mode); }
  part() { this.montre(false); this.mode = 'absente'; }
  met(m) { if (this.mode === m) return; const a = this.mode; this.mode = m; this.tM = 0; this.chemin = null; this.tChem = 0; if (m === 'chasse') { this.gueuleV = .8; if (a !== 'absente' || this.F.uni.fois('cri')) this.F.son('hurle', { p: this.p, v: 1, portee: 80 }); this.tV = 0; this.tour = 0; this.aP = null; this.lanceT = 3.2; this.F.surChasse?.(true); } else { if (a === 'chasse') this.F.surChasse?.(false); this.gueuleV = .08; } if (m === 'renifle') { this.F.son('flaire', { p: this.p, v: 1, portee: 24 }); this.perdu = 0; } }
  va(x, z) { this.tChem = .55; const L = this.espace.chemin(this.p, { x, y: 0, z }); this.chemin = L && L.length ? L : null; return !!L; }
  crie(id, prio = 1) { if (this.F.t < this.dit0) return; this.dit0 = this.F.t + 9; this.F.parle([[id, { p: this.bouche ||= new V(), portee: 40 }]], prio); }
  // ce qu'elle remarque de ses yeux : peu, et de près. Se cacher ou s'accroupir compte.
  voit() { const J = this.F.joueur; if (J.cache || this.F.sauf) return 0; const d = this.distance, p = J.bas ? 7 : J.allure === 'course' && J.vit > 1 ? 17 : 12; if (d > p + (this.F.torcheOn ? 6 : 0)) return 0; const a = Math.abs(ang(Math.atan2(J.p.x - this.p.x, J.p.z - this.p.z) - this.ry)); if (a > 1.25 && d > 2.2) return 0; this.tete(O); Q.copy(J.cam.position); if (!this.espace.voit(O, Q)) return 0; return d < 4 ? 3 : 1.2 * (1 - d / 24); }
  // la piste : l'empreinte la plus récente à portée de nez, puis celles qui suivent
  sent(R0 = 8) { const L = this.F.A.traces.L; let k = -1; for (let i = L.length - 1; i >= 0; i--) { const q = L[i]; if ((q.x - this.p.x) ** 2 + (q.z - this.p.z) ** 2 < R0 * R0) { k = i; break; } } return k; }
  maj(dt) {
    const F = this.F, J = F.joueur; if (this.mode === 'absente') return; this.tM += dt; (this.bouche ||= new V()); this.tete(this.bouche); this.lanceT -= dt; const d = this.distance; this.regard = null;
    if (this.assomme > 0) { this.assomme -= dt; this.freine(dt); this.allure = 'garde'; } else if (this.mode !== 'scene' && !F.mort) this[this.mode]?.(dt, d); else if (this.mode === 'scene') { if (this.chemin) this.suit(dt, this.vScene || 1.6); else this.freine(dt); }
    // elle grandit en chassant : la silhouette qui arrive n'a pas la même taille que celle qui repart
    const g = this.mode === 'chasse' || this.grand ? 1.36 : 1.18; this.ech += (g - this.ech) * Math.min(1, dt * .7); this.perso?.racine.scale.setScalar(this.ech); if (this.mode !== 'scene') this.allure = this.vit > 2.9 ? 'course' : this.vit > .1 ? 'zombi' : 'bete_repos';
    if (this.vit > .3 && !dansGrotte(this.p.x, this.p.z) && !surLac(this.p.x, this.p.z)) { this.foulee += this.vit * dt; if (this.foulee > (this.vit > 3 ? 1.7 : 1.05)) { this.foulee = 0; this.cote *= -1; F.A.traces.patte(this.p.x + Math.cos(this.ry) * .24 * this.cote, this.p.z - Math.sin(this.ry) * .24 * this.cote, this.ry); } }
    if ((this.tVoix -= dt) < 0) { this.tVoix = 6 + Math.random() * 7; if (this.mode === 'rode' || this.mode === 'piste') F.son(Math.random() < .5 ? 'gronde' : 'flaire', { p: this.p, v: .8, portee: 34 }); }
    if (this.volG) this.majVol(dt); super.maj(dt);
  }
  // ── elle tourne autour, sans savoir. Plus elle attend, plus elle se rapproche
  rode(dt, d) {
    const F = this.F, J = F.joueur; if (this.remarque(dt)) return; const k = this.sent(9 + Math.min(16, this.tM * 1.6)); if (k >= 0 && this.tM > 1.2) { this.trace = k; this.met('piste'); if (F.uni.fois('piste')) { this.crie('W01', 3); F.indice('traces'); } else this.crie(Math.random() < .5 ? 'W04' : 'W05'); return; }
    if (J.cache) this.tCache += dt; this.file = J.vit > 3 && !J.cache ? (this.file || 0) + dt : Math.max(0, (this.file || 0) - dt * .5); const file = this.file > 1.2; /* on court : elle coupe la route au lieu de tourner */ if (file && !this.filait) { this.chemin = null; this.tChem = 0; this.coince = 9; } this.filait = file; if (this.suit(dt, (file ? 3.7 : 1.7) + this.colere * .8) || this.coince > 1) { this.coince = 0; if ((this.tChem -= dt) > 0) return; if (file) { const zz = lim(J.p.z + J.v.z * 2.2, F.borne?.[0] ?? -60, F.borne?.[1] ?? -9), xx = lim(J.p.x + J.v.x * 2.2, -36, 36); this.tChem = .5; if (this.va(xx, zz)) return; } const r = lim(24 - this.tM * .25 - this.colere * 8, 6, 24), a = Math.random() * 2 * PI, x = lim(J.p.x + Math.cos(a) * r, -36, 36), z = lim(J.p.z + Math.sin(a) * r, F.borne?.[0] ?? -60, F.borne?.[1] ?? -9); if (!this.va(x, z)) this.tChem = .8; }
  }
  remarque(dt) { const v = this.voit(); this.alerte = lim(this.alerte + (v ? v * dt * (R.mode === 'histoire' ? .55 : .85) * (1 + this.colere * .5) : -dt * .35)); if (this.alerte > .35) this.regard = Q.copy(this.F.cam.position); if (this.alerte >= 1) { this.met('chasse'); return true; } return false; }
  // ── le nez dans la neige, d'une empreinte à la suivante
  piste(dt, d) {
    const F = this.F, L = F.A.traces.L, J = F.joueur; if (this.remarque(dt)) return; let q = L[this.trace]; if (!q) { this.trace = this.sent(); if (this.trace < 0) { this.finPiste(); } return; }
    while (this.trace < L.length - 1 && Math.hypot(q.x - this.p.x, q.z - this.p.z) < 1.3) { const n = L[this.trace + 1]; if (Math.hypot(n.x - q.x, n.z - q.z) > 3.4) { const s = this.sent(3.0); if (s > this.trace) { this.trace = s; q = L[s]; continue; } this.finPiste(q); return; } this.trace++; q = n; }
    if (this.trace >= L.length - 1 && Math.hypot(q.x - this.p.x, q.z - this.p.z) < 1.3) { this.finPiste(q); return; }
    // fraîche, elle accélère
    const age = F.t - q.t, v = (age < 12 ? 3.0 : age < 40 ? 2.5 : 2.1) * (1 + this.colere * .35); const D2 = Math.hypot(q.x - this.p.x, q.z - this.p.z); if ((this.tChem -= dt) <= 0 || !this.chemin) if (!this.va(q.x, q.z)) { this.trace++; return; } this.suit(dt, v, .3); if (this.coince > 1.2) { this.coince = 0; this.trace = Math.min(L.length - 1, this.trace + 2); this.chemin = null; } if (D2 > 12) this.trace = this.sent(12);
  }
  // la piste s'arrête ici. Si c'est devant une cachette occupée, elle le sait.
  finPiste(q) { const F = this.F, J = F.joueur; if (J.cache && Math.hypot(J.cache.p.x - this.p.x, J.cache.p.z - this.p.z) < 3.6 && q) { this.met('trouve'); return; } this.met('renifle'); if (this.tM === 0 && this.F.uni.fois('perdue')) this.crie('W06'); }
  renifle(dt, d) {
    const F = this.F, J = F.joueur; if (this.remarque(dt)) return; this.freine(dt); this.ry += Math.sin(F.t * .9) * dt * 1.1; const k = this.sent(6); if (k >= 0 && this.tM > 1.5 && F.A.traces.L[k].t > F.t - 4) { this.trace = k; this.met('piste'); return; } if (this.tM > 5.5 - this.colere * 2) { if (!J.cache) F.A.traces.efface(); this.colere = lim(this.colere + .12); if (J.cache && this.tCache > 45) this.met('fouille'); else this.met('rode'); }
  }
  // elle a trouvé la cachette : trois secondes pour en sortir
  trouve(dt) { const F = this.F, J = F.joueur; if (!J.cache) { this.met('chasse'); return; } const c = J.cache; this.regard = Q.copy(F.cam.position); if (Math.hypot(c.sortie.x - this.p.x, c.sortie.z - this.p.z) > 1.0) { if ((this.tChem -= dt) <= 0) this.va(c.sortie.x, c.sortie.z); this.suit(dt, 1.5, .4); if (this.tM < 6) return; } this.freine(dt); this.face(c.p, dt); if (!this.dite) { this.dite = true; F.D.arrete(); this.dit0 = 0; this.crie('W09', 4); this.tM = 0; } if (this.tM > 1.7) { this.dite = false; F.meurt('trouvee'); } }
  // on ne reste pas caché pour toujours : elle passe les rochers en revue
  fouille(dt) { const F = this.F, J = F.joueur; if (!J.cache) { this.met('rode'); this.tCache = 0; return; } if (this.remarque(dt)) return; const c = J.cache; if (F.uni.fois('sors')) this.crie('W08', 2); if (Math.hypot(c.sortie.x - this.p.x, c.sortie.z - this.p.z) > 1.4) { if ((this.tChem -= dt) <= 0) this.va(c.sortie.x, c.sortie.z); this.suit(dt, 1.25, .5); } else this.met('trouve'); }
  // ── elle court. Tourner autour d'un arbre ne marche qu'un moment
  chasse(dt, d) {
    const F = this.F, J = F.joueur, E = this.espace; this.regard = Q.copy(F.cam.position); this.colere = lim(this.colere + dt * .018); if (J.cache) { if (Math.hypot(J.cache.p.x - this.p.x, J.cache.p.z - this.p.z) < 9) this.met('trouve'); else this.finChasse(); return; }
    this.tete(O); const vu = d < 26 && E.voit(O, F.cam.position); this.tV = vu ? 0 : this.tV + dt; { const a = Math.atan2(this.p.x - J.p.x, this.p.z - J.p.z); if (this.aP !== null && d < 7) this.tour += ang(a - this.aP); else this.tour *= 1 - dt * .3; this.aP = a; if (Math.abs(this.tour) > 7.5) { this.tour = 0; this.colere = lim(this.colere + .34); this.crie('W07', 3); this.surprise = 2.2; } }
    // cachée derrière quelque chose : la piste fraîche la ramène, sinon elle abandonne
    if (this.tV > 2.6) { const k = this.sent(7); if (k >= 0 && F.t - F.A.traces.L[k].t < 9) { this.trace = k; this.met('piste'); } else this.met('renifle'); return; }
    this.surprise -= dt; if ((this.tChem -= dt) <= 0) { let x = J.p.x, z = J.p.z; if (this.surprise > 0) { x += J.v.x * .9; z += J.v.z * .9; } this.va(x, z); this.tChem = d < 5 ? .22 : .5; }
    const doux_ = R.mode === 'histoire' ? .9 : 1, vmax = ((F.course ?? 4.35) + this.colere * .75 + (d > 14 ? .8 : 0)) * doux_ * Math.min(1, .35 + this.tM * .5); if (this.volG) { this.freine(dt); this.face(J.p, dt); } else this.suit(dt, vmax, .1); if (this.coince > .8) { this.coince = 0; this.chemin = null; this.tChem = 0; }
    if (d < 1.55 && !F.sauf) { F.meurt('loup'); return; } if (vu && d > 5.5 && d < 13 && this.lanceT < 0 && !this.volG && !F.sansCroc) this.lance();
  }
  finChasse() { this.met('renifle'); }
  // ── le grappin : bras levé, sifflement, puis il part tout droit. On peut l'éviter en changeant de direction.
  lance() { const F = this.F; this.lanceT = 7 - this.colere * 2.5; this.brasV = 1; F.son('siffle', { p: this.p, v: 1, portee: 34 }); this.volG = { t: -.75, p: new V(), d: new V(), l: 0 }; }
  majVol(dt) {
    const F = this.F, J = F.joueur, G = this.volG; G.t += dt; const m = this.main('D', O).clone(); if (G.t < 0) return; if (!G.parti) { G.parti = true; this.brasV = 0; G.p.copy(m); G.d.set(J.p.x + J.v.x * .28 - m.x, J.p.y + .75 - m.y, J.p.z + J.v.z * .28 - m.z).normalize(); this.croc.visible = this.chaine.visible = true; F.son('pioche_vol', { p: G.p, v: 1, portee: 30 }); }
    if (!G.fin) { const v = 15 * dt; const mu = this.espace.rayon(G.p, G.d, v + .1, 'corps'); G.p.addScaledVector(G.d, v); G.l += v; if (mu) { G.fin = 'mur'; F.son('pioche', { p: G.p, v: 1, portee: 34 }); G.t = 0; } else if (Math.hypot(G.p.x - J.p.x, G.p.z - J.p.z) < .55 && Math.abs(G.p.y - J.p.y - .75) < .8 && !J.cache && !F.sauf) { G.fin = 'pris'; G.t = 0; F.accroche(); } else if (G.l > 15 || G.p.y < .05) { G.fin = 'rate'; G.t = 0; F.son('pioche', { p: G.p, v: .7 }); } }
    else if (G.fin === 'pris') { G.p.set(J.p.x, J.p.y + .6, J.p.z); if (G.t > .9) this.range_(); } else if (G.t > .45) { D.copy(m).sub(G.p); const l = D.length(); if (l < .6) this.range_(); else G.p.addScaledVector(D, Math.min(1, 16 * dt / l)); }
    if (!this.volG) return; this.croc.position.copy(G.p); this.croc.lookAt(O.copy(G.p).add(G.d)); this.chaine.position.copy(m); this.chaine.lookAt(G.p); this.chaine.scale.set(1, 1, Math.max(.01, m.distanceTo(G.p)));
  }
  range_() { this.volG = null; this.croc.visible = this.chaine.visible = false; }
}
