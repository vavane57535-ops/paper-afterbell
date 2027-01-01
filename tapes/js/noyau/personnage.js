// Personnage dans une scène : modèle animé, marche le long d'un chemin, regard, lumière de la pièce. Aucun comportement ici.
import * as THREE from 'three';
import { Perso } from './perso.js';
import { Biblio } from './anim.js';
import { Demarche } from './demarche.js';
import { commun, NP } from './lumiere.js';
import { VUE, present, parti } from './parleurs.js';
const ang = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; }, V = THREE.Vector3;
const FERME = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, 1.42)), POUCE = new THREE.Quaternion().setFromEuler(new THREE.Euler(.5, 0, .75));
const X = new V(1, 0, 0), Z = new V(0, 0, 1), QA = new THREE.Quaternion(), QB = new THREE.Quaternion(), E1 = new THREE.Euler();
// orientation d'un os du bras droit : d = où il pointe, k = côté du pouce (au repos : bras oblique, pouce devant)
const vise = (() => { const m = (d, k) => { const D = d.clone().normalize(), K = k.clone().addScaledVector(D, -k.dot(D)).normalize(); return new THREE.Matrix4().makeBasis(D, new V().crossVectors(K, D), K); }, r = m(new V(-Math.cos(50 * Math.PI / 180), -Math.sin(50 * Math.PI / 180), 0), Z).invert(); return (d, k) => new THREE.Quaternion().setFromRotationMatrix(m(d, k).multiply(r)); })();
const LEVE = (() => { const b = vise(new V(-.80, .52, .30), new V(.35, .55, -.75)), a = vise(new V(.06, .92, .38), new V(.10, .38, -.92)); return { bras: b, avant: b.clone().invert().multiply(a) }; })();
let bib; export const animations = async (base = 'res/') => bib ||= new Biblio(await (await fetch(base + 'anims.bin')).arrayBuffer());

export class Personnage {
  constructor(scene, espace, lum, o) { Object.assign(this, { nom: o.nom, scene, espace, lum, ech: o.ech || 1.1, p: new V(), v: new V(), r: .24, H: 1.65, ry: 0, chemin: null, vit: 0, vmax: 1.3, allure: o.allure || 'normal', regard: null, visible: true, visage: 'calme', prets: [], ...o.etat }); this.modele = o.modele || o.nom; this.base = o.base || 'res/'; this.q = new V(); }
  async charge() { const b = await animations(this.base); this.perso = await Perso.charge(this.modele, b, { base: this.base + 'perso/', res: this.fin || 384 }); const P = this.perso; P.racine.scale.setScalar(this.ech); P.anim.surPas = (c, v) => this.surPas?.(c, v); if (this.arme) P.anim.apres = (A, dt) => this.poing(dt); if (this.tueur) this.metTueur(P); this.haut = 0; this.scene.add(P.racine); P.racine.visible = this.visible; P.racine.position.copy(this.p); P.humeur(this.visage); this.lx = -999; present(this); return this; }
  // démarche de tueur : remplace la pose du corps après l'animateur ; les sons de pas viennent des vrais contacts
  metTueur(P) { const d = this.dem = new Demarche(P, { sol: (x, z, y) => this.espace.hauteur(x, z, y) + (this.perche || 0), surPas: (c, f, p) => this.surPas?.(c, f, p), surCoup: (n, q) => this.surCoup?.(n, q), surRacle: (f, p) => this.surRacle?.(f, p) }), av = P.anim.apres, o = {}; P.anim.surPas = null; P.anim.apres = (A, dt) => { av?.(A, dt); o.cible = this.regard; o.leve = this.leve || 0; o.tend = this.tend || 0; o.racle = this.racle || 0; o.traque = this.traque || 0; o.tics = this.tics ? 1 : 0; o.tombe = this.tombe; o.course = this.allureCourse; d.maj(this.dtv, o); }; }
  // un bip de sa voix : la bouche suit, et les mains accompagnent s'il ne fait rien d'autre
  dit(k, v) {
    const P = this.perso; P.visage?.parle?.(k, v); this.muetDepuis = 0; if (this.tueur || this.arme || this.spectre || this.gele || this.vit > .1 || P.anim.gestes.length || P.anim.apres || !['normal', 'triste', 'fier'].includes(this.allure)) return;
    this.tourne = !(this.tourne ?? this.modele.length % 2); this.causerie = this.geste('parle', { masque: 'haut', miroir: this.tourne, fondu: .45, sortie: .5, vitesse: .8 + Math.random() * .3 });
  }
  place(x, z, ry = this.ry, y = 0) { this.p.set(x, this.espace.hauteur(x, z, y), z); this.ry = this.rb = ry; this.chemin = null; this.vit = 0; this.dem?.remet(); if (this.perso) for (const c of this.perso.anim.ch) for (const k of c.k) k.init = false; }
  montre(oui) { this.visible = oui; if (this.perso) this.perso.racine.visible = oui; this.lum.liste.forEach(l => l.salit()); }
  humeur(h) { if (this.visage !== h) { this.visage = h; this.perso?.humeur(h); } }
  // une main occupée par une arme : les gestes passent à l'autre main (sauf « deux » : à deux mains)
  geste(n, o = {}) { if (this.arme && !o.deux && o.masque) o = { ...o, miroir: true, masque: { haut: 'sansD', droite: 'gauche' }[o.masque] || o.masque }; return this.perso?.anim.joue(n, o); }
  // présence : tête baissée et yeux levés (tombe), tête qui penche (incline), tics, épaules hautes. Rien n'est étiré.
  posture(dt) {
    const S = this.spectre, o = n => this.perso.os.get(n), a = (n, x, y, z) => o(n).quaternion.multiply(QB.setFromEuler(E1.set(x, y, z))); S.h += ((this.tombe ?? .34) - S.h) * Math.min(1, dt * (this.vif ? 9 : 2)); S.z += ((this.incline || 0) - S.z) * Math.min(1, dt * (this.incline ? .8 : 11));
    if (this.tics && (S.t -= dt) < 0) { S.t = 1.6 + Math.random() * 4.2; S.d = .05 + Math.random() * .05; S.a = (Math.random() < .5 ? -1 : 1) * (.22 + Math.random() * .22); S.b = (Math.random() - .5) * .5; } S.d -= dt; const v = S.d > 0 ? 1 : 0; S.k += (v - S.k) * Math.min(1, dt * (v ? 60 : 13));
    a('cou', S.h * .4, 0, S.z * .3); a('tete', S.h * .6, S.b * S.k, S.z * .7 + S.a * S.k); a('epaule_G', 0, 0, .10); a('epaule_D', 0, 0, -.10);
  }
  // les yeux suivent la cible quoi que fasse la tête ; sans cible, ils se perdent un peu vers le haut
  yeux() { const v = this.perso.visage, b = this.perso.os.get('tete'), q = this.qy ||= new V(); if (!this.regard) { v.rx = 0; v.ry = -.4; return; } b.updateWorldMatrix(true, false); b.worldToLocal(q.copy(this.regard)); q.y -= .15; const l = Math.max(.05, q.z); v.rx = Math.max(-1, Math.min(1, Math.atan2(q.x, l) / .75)); v.ry = Math.max(-1, Math.min(1, -Math.atan2(q.y, l) / .55)); }
  // personne ne fixe un point tout le temps : il te regarde quand tu es là, détourne les yeux, revient ; loin de tout, il regarde autour de lui
  coupdoeil(dt) {
    const g = this.oe ||= { p: new V(), but: new V(), t: 0, toi: false, x: 0, y: 0 }, h = this.tete(this.qz ||= new V()), dx = VUE.x - h.x, dz = VUE.z - h.z, d = Math.hypot(dx, dz), a = Math.abs(ang(Math.atan2(dx, dz) - this.ry)), pres = d < 5.5 && d > .2 && a < 1.7 && Math.abs(VUE.y - h.y) < 2, parle = this.muetDepuis < .5;
    if ((g.t -= dt) < 0 || g.toi && !pres) { g.toi = pres && (!g.toi || parle && Math.random() < .5 || Math.random() < .25); g.t = g.toi ? 2 + Math.random() * 3.5 : .7 + Math.random() * (pres ? 1.1 : 2.6); g.x = (Math.random() < .5 ? -1 : 1) * (.15 + Math.random() * .75); g.y = (Math.random() - .55) * .55; if (this.vit > .3) { g.x *= .4; g.y *= .4; } }
    if (g.toi) g.but.set(VUE.x, VUE.y, VUE.z); else { const l = this.ry + g.x; g.but.set(h.x + Math.sin(l) * 3, h.y + g.y * 2, h.z + Math.cos(l) * 3); } return g.but;
  }
  regardVif() { const v = this.perso.visage, b = this.perso.os.get('tete'); if (!v || v.fixeYeux) return; const c = this.perso.anim.regard; if (!c) { v.rx = v.ry = 0; return; } b.updateWorldMatrix(true, false); const q = b.worldToLocal((this.qy ||= new V()).copy(c)); q.y -= .15; const l = Math.max(.05, q.z); v.rx = Math.max(-1, Math.min(1, Math.atan2(q.x, l) / .6)); v.ry = Math.max(-1, Math.min(1, -Math.atan2(q.y, Math.hypot(q.x, l)) / .5)); }
  // le poing droit reste fermé sur le manche
  poing(dt) {
    if (this.spectre) this.posture(dt); const o = n => this.perso.os.get(n); o('doigts_D').quaternion.copy(FERME); o('pouce_D').quaternion.copy(POUCE); this.haut += ((this.leve || 0) - this.haut) * Math.min(1, dt * (this.leve ? 9 : 4)); const k = this.haut; if (k < .004) return;
    // l'arme levée : bras écarté, lame au-dessus de l'épaule ; « course » la ramène vers l'avant
    const x = QA.setFromAxisAngle(X, this.course || 0); o('torse').quaternion.multiply(QB.setFromEuler(E1.set(-.10 * k, -.22 * k, 0))); o('epaule_D').quaternion.slerp(QB.setFromAxisAngle(Z, -.30), k); o('bras_D').quaternion.slerp(QB.copy(x).multiply(LEVE.bras), k); o('avant_D').quaternion.slerp(LEVE.avant, k); o('main_D').quaternion.slerp(QB.identity(), k);
  } stop(n, f) { this.perso?.anim.stop(n, f); }
  // suit une liste de points ; vrai une fois arrivé
  suit(dt, vit = this.vmax, arret = .12) {
    const C = this.chemin; if (!C || !C.length) { this.freine(dt); return true; } const c = C[0], dx = c.x - this.p.x, dz = c.z - this.p.z, d = Math.hypot(dx, dz); if (d < (C.length > 1 ? .22 : arret)) { C.shift(); if (!C.length) { this.freine(dt); return true; } return this.suit(dt, vit, arret); }
    const veut = Math.atan2(dx, dz), e = ang(veut - this.ry), tour = this.tueur ? (this.vit > 1.8 ? 5.6 : 3.5) * dt : 9; this.ry += Math.max(-tour, Math.min(tour, e * Math.min(1, dt * 7))); let v = vit * Math.max(.15, 1 - Math.abs(e) * .7); if (C.length === 1) v = Math.min(v, .35 + d * 2.2); this.vit += (v - this.vit) * Math.min(1, dt * 6); this.v.set(dx / d * this.vit, 0, dz / d * this.vit); const x0 = this.p.x, z0 = this.p.z; this.espace.bouge(this, dt, this.traverse); const fait = Math.hypot(this.p.x - x0, this.p.z - z0); this.coince = fait < this.vit * dt * .25 && this.vit > .2 ? (this.coince || 0) + dt : 0; return false;
  }
  freine(dt) { this.vit += (0 - this.vit) * Math.min(1, dt * 9); if (this.vit < .02) this.vit = 0; this.v.set(0, 0, 0); this.espace.bouge(this, dt); this.coince = 0; }
  face(p, dt, k = 6) { const e = ang(Math.atan2(p.x - this.p.x, p.z - this.p.z) - this.ry); this.ry += e * Math.min(1, dt * k); return Math.abs(e); }
  tete(o = new V()) { const b = this.perso?.os.get('tete'); if (!b) return o.set(this.p.x, this.p.y + 1.45, this.p.z); b.getWorldPosition(o); o.y += .14 * this.ech; return o; }
  main(cote = 'G', o = new V()) { const b = this.perso?.os.get('doigts_' + cote) || this.perso?.os.get('main_' + cote); return b ? b.getWorldPosition(o) : o.copy(this.p).setY(this.p.y + 1); }
  maj(dt) {
    this.dtv = dt; const P = this.perso; if (!P || !this.visible) return; this.rb = this.rb ?? this.ry; this.rb += ang(this.ry - this.rb) * Math.min(1, dt * 12); P.racine.position.copy(this.p); P.racine.rotation.y = this.rb; P.anim.allure = this.allure; this.corps(dt); const vivant = !this.spectre && !this.tueur && !this.gele && !this.pasDeRegard && !/^(alice|fen|yiero)/.test(this.modele); P.anim.regard = this.regard || (vivant ? this.coupdoeil(dt) : null); if (vivant) this.regardVif(); if (this.spectre) { P.anim.maj(dt * (this.vit < .05 && !this.vif && !P.anim.gestes.length && this.haut < .01 ? .24 : 1), this.vit, 0); this.yeux(); if (P.visage.maj(dt)) P.tv.needsUpdate = true; P.voile(); } else P.maj(dt, this.vit, 0); // immobile, il respire à peine
    if (this.causerie && ((this.muetDepuis += dt) > .7 || this.vit > .3)) { this.causerie.fin = true; this.causerie = null; }
    const a = this.ambiante?.() || commun.uPAmb.value[this.piece()]; { const l = (this.lueur || 0) * .07; const g = this.spectre ? .55 : 0, m = (a.x + a.y + a.z) / 3; /* la lumière colorée ne mange plus le sang ni les gris de Simon */ P.u.uAmb.value.setRGB((a.x + (m - a.x) * g) * 1.5 + l, (a.y + (m - a.y) * g) * 1.5 + l * .86, (a.z + (m - a.z) * g) * 1.5 + l * .92); if (this.spectre) P.u.uYeux.value = .30; } P.u.uDirL.value.set(0, .001, 0); const c = (this.contour || 0) * Math.max(0, 1 - a.y * 22); P.u.uRim.value.setRGB(a.x * .6 + .52 * c, a.y * .62 + .66 * c, a.z * .8 + c); P.u.uFil.value = Math.max(this.spectre ? .035 : 0, (this.fil || 0) * Math.max(.12, 1 - a.y * 24)); // liseré froid des dessins
    this.bouge = (this.bouge || 0) + dt; if (this.bouge > (this.vit > .05 || P.anim.gestes.length ? 0 : .12)) { this.bouge = 0; this.q.set(this.p.x, this.p.y + .85, this.p.z); this.lum.bouge(this.q, .95); }
  }
  // ce que le corps ressent : élan, virage, sol sous chaque pied. Simon (la démarche) et les spectres ont leur propre corps.
  corps(dt) {
    const A = this.perso.anim, c = this.co; if (this.tueur || this.spectre || this.gele || this.sansVie || dt <= 0) { A.vivant = null; return; } if (!c) { this.co = { v: this.vit, ry: this.rb, a: 0, w: 0, libre: true, sol: null, pied: (x, z) => { const e = this.ech, s = Math.sin(this.rb), k = Math.cos(this.rb); return (this.espace.hauteur(this.p.x + (x * k + z * s) * e, this.p.z + (z * k - x * s) * e, this.p.y + .1) - this.p.y) / e; } }; return; }
    c.a += ((this.vit - c.v) / dt - c.a) * Math.min(1, dt * 12); c.v = this.vit; c.w = ang(this.rb - c.ry) / dt; c.ry = this.rb; const pres = Math.abs(VUE.x - this.p.x) < 15 && Math.abs(VUE.z - this.p.z) < 15; c.sol = pres && Math.abs(c.pied(0, 0)) < .07 ? c.pied : null; A.vivant = c; // loin de l'œil, ou en l'air : rien à poser
  }
  piece() { const p = this.p, i = this.espace.pieces.findIndex(q => p.x > q.x0 && p.x < q.x1 && p.z > q.z0 && p.z < q.z1 && (q.y0 === undefined || (p.y > q.y0 - .3 && p.y < q.y1 - .3))); return i < 0 || i >= NP ? NP : i; }
  libere() { parti(this); this.perso?.libere(); this.perso = null; }
}
