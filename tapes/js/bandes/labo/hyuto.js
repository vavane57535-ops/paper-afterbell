// Karl Hyuto. Trop grand, poli, jamais pressé… jusqu'à ce qu'il le soit.
// Il regarde ses écrans, il fait sa ronde, il vient quand il entend, il fouille les cachettes qu'il connaît déjà. En vision assistée, il s'efface de notre image.
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { reglages as R } from '../../noyau/reglages.js';
import { lim, doux } from './decor.js';
const PI = Math.PI, V = THREE.Vector3, O = new V(), Q = new V(), ang = a => { a = (a + PI) % (2 * PI); return (a < 0 ? a + 2 * PI : a) - PI; };
export const POSTE = [10.2, 4.1, PI];
const RONDE = [['couloir', 5.3, 4.3], ['couloir', -5.3, 4.3], ['couloir', -5.3, -5.3], ['couloir', 5.3, -5.3], ['bloc', 2.4, .9], ['bloc', -2.6, 1.6], ['chambre', -9.2, 2.6], ['reserve', -8.0, -3.6], ['repare', 9.6, -1.8], ['froid', 1.2, -8.8], ['couloir', 0, 4.3], ['couloir', -5.3, 0]];
export class Hyuto extends Personnage {
  constructor(F) { super(F.scene, F.espace, F.lum, { nom: 'hyuto', modele: 'hyuto', ech: 1.13, base: F.base, etat: { visible: false, fin: 512, r: .29, H: 2.6 } }); this.F = F; this.remet(); this.surPas = (c, v) => { if (!this.visible || this.muetPas) return; const vite = this.vit > 2.4; F.son(vite ? 'pas_tueur_dur' : 'pas_tueur_dur', { p: this.p, v: vite ? 1.5 : 1.0, r: vite ? .74 : .66, portee: 26 }); if (this.distance < 7) F.secousse(this.p, vite ? .32 : .14); }; }
  remet() { Object.assign(this, { actif: false, m: 'absent', tm: 0, alerte: 0, colere: 0, but: null, vite: 1, pause: 0, tC: 0, k: 0, sonneT: 0, memo: {}, porteT: 0, porteA: null, dit_: 0, revele: false, vu: null, vuT: 0, cibleA: null, muetPas: false, efface: 0, poussee: 0, brasT: 0, elan: 0, vScene: 1.3 }); this.chemin = null; this.regard = null; this.sorti = false; }
  get enChasse() { return this.actif && this.sonneT <= 0 && !['scene', 'saisit', 'absent'].includes(this.m); }
  get distance() { const J = this.F.joueur; return Math.hypot(this.p.x - J.p.x, this.p.z - J.p.z); }
  arrive(x, z, m = 'ronde', ry = 0) { this.place(x, z, ry); this.actif = true; this.montre(true); this.stop(); this.met(m); }
  part() { this.actif = false; this.montre(false); this.chemin = null; this.met('absent'); this.F.surChasse?.(false); }
  met(m) { if (this.m === m) return; const av = this.m, F = this.F; this.m = m; this.tm = 0; this.chemin = null; this.tC = 0; this.pause = 0; this.cibleA = null; this.regard = null; if (m === 'fouille') this.vuA = false; if (m === 'traque') { F.surChasse(true); if (F.t - this.dit_ > 9) { this.dit_ = F.t; F.dit(F.uni.fois('vuH') ? 'HY32' : F.e.etape === 'traque' ? 'HY60' : 'HY33', { p: this.bo_ ||= new V(), portee: 26 }); } } else if (av === 'traque' && m !== 'scene') F.surChasse(false); }
  vers(x, z) { this.tC = .45; const L = this.espace.chemin(this.p, { x, y: 0, z }, a => a.porteC?.verrou === 'scelle' ? 0 : 1); this.chemin = L && L.length ? L : null; return !!L; }
  // ── ce qu'il voit : dans le noir, un corps accroupi et immobile dont les yeux sont éteints n'existe pas
  voit() {
    const F = this.F, J = F.joueur; if (J.cache || F.sauf || F.mort || this.sonneT > 0) return 0; const d = this.distance, y = F.yeux.oui ? 1.3 : 1, p = F.fondu ? 1.25 : (J.bas ? 4.6 : J.allure === 'course' && J.vit > 1 ? 11 : 8) * y; if (d > p) return 0; if (Math.abs(ang(Math.atan2(J.p.x - this.p.x, J.p.z - this.p.z) - this.ry)) > (d < 1.6 ? 2.3 : 1.0)) return 0; this.tete(O); O.y = Math.min(O.y, 2.2); return this.espace.voit(O, F.cam.position) ? d < 2.6 ? 3 : 1.5 * (1 - d / 15) : 0;
  }
  entend(p, force) { if (!this.actif || ['traque', 'scene', 'saisit'].includes(this.m) || this.sonneT > 0) return false; if (!this.F.acou.entendu(p, (4 + force * 16) * (1 - .45 * (this.F.pitie || 0)), this.p)) return false; this.but = p.clone(); this.vite = force; this.met('vient'); this.tm = 0; this.tC = 0; return true; }
  // il sait où l'on est, d'un coup
  sait(p) { if (!this.actif || ['scene', 'saisit'].includes(this.m)) return; this.but = p.clone(); this.vite = 1; this.met('vient'); this.tm = 0; this.tC = 0; }
  sonne(t) { this.sonneT = Math.max(this.sonneT, t); this.chemin = null; this.vit = 0; this.geste('etourdi', { boucle: true, tenir: true, fondu: .15 }); this.humeur('mal'); this.alerte = .2; }
  portesDevant(dt) { // une porte fermée devant lui : il l'ouvre, ou il l'arrache
    const F = this.F, T = this.m === 'traque'; if (this.porteA) { const P = this.porteA; this.freine(dt); this.face(P.obj.position, dt, 8); this.porteT -= dt; if (this.porteT <= 0) { if (P.rage) { P.rage = false; P.arrache(-P.cote(this.p)); F.son('metal_force', { p: P.obj.position, v: 1.6, portee: 40 }); F.son('porte_eclate', { p: P.obj.position, v: 1.3, portee: 40 }); F.secousse(P.obj.position, 1.6); F.lum.liste.forEach(l => l.salit()); if (F.uni.fois('arrache')) F.dit('HY39', { p: this.tete(this.bo_ ||= new V()), portee: 26, retard: .7 }); } else { P.ouvre(T ? 3.2 : 1.7); P.lui = F.t; F.son('porte_grince', { p: P.obj.position, v: .9, r: 1.3, portee: 26 }); } this.porteA = null; } return true; }
    if (!this.chemin?.length) return false; for (const n in F.A.portes) { const P = F.A.portes[n]; if (P.casse || P.ouverte || P.cible === 1) continue; const m = P.obj.position, d = Math.hypot(m.x - this.p.x, m.z - this.p.z); if (d > 1.15) continue; const s = P.cote(this.p); if (!this.chemin.slice(0, 5).some(q => P.cote(q) !== s && Math.hypot(q.x - m.x, q.z - m.z) < 2.6)) continue; this.porteA = P; P.rage = T && P.claquee && this.colere > .25 && n !== 'ascenseur' && P.verrou !== 'scelle'; this.porteT = P.rage ? 1.05 : T ? .55 : .85; if (P.rage) { this.geste('frappe2', { masque: 'haut', duree: .9 }); F.son('metal_force', { p: m, v: 1.2, portee: 40 }); F.secousse(m, .8); } else this.geste('main_tendue', { masque: 'haut', duree: .7 }); P.claquee = false; return true; } return false;
  }
  maj(dt) {
    if (!this.visible) return; const F = this.F; this.tm += dt; this.tC -= dt; if (this.actif && !F.mort && !F.fini && this.m !== 'scene' && this.m !== 'saisit') this.pense(dt); else if (this.m === 'scene') { if (this.chemin?.length && !this.portesDevant(dt)) { this.suit(dt, this.vScene); this.ecarte(); } else if (!this.porteA) this.freine(dt); }
    if (this.bo_) this.tete(this.bo_); super.maj(dt); const cache = F.yeux.oui && !this.revele; this.perso.racine.visible = !cache; if (cache !== this.cacheA) { this.cacheA = cache; this.lum.bouge(this.q, 1.6); }
  }
  // un chariot en travers : il l'envoie valser
  ecarte() { const F = this.F; if (this.coince > .45) for (const c of F.A.chariots) if (Math.hypot(c.p.x - this.p.x, c.p.z - this.p.z) < 1.25) { c.v.set(Math.sin(this.ry) * 5, 0, Math.cos(this.ry) * 5); c.vr = .8; F.son('metal_force', { p: c.p, v: 1.1, portee: 30 }); this.coince = 0; break; } }
  pense(dt) {
    const F = this.F, J = F.joueur, d = this.distance; if (this.sonneT > 0) { this.sonneT -= dt; this.freine(dt); if (this.sonneT <= 0) { this.stop('etourdi'); this.humeur('sourire'); this.colere = lim(this.colere + .18); this.vu = J.p.clone(); this.met('fouille'); } return; }
    const v = this.voit(); this.alerte = lim(this.alerte + (v ? v * dt * (R.mode === 'histoire' ? .55 : .95) * (1 - .45 * (F.pitie || 0)) : -dt * .25)); if (v) { this.vu = J.p.clone(); this.vuT = 0; } else this.vuT += dt; if (this.alerte > .3 && v) this.regard = Q.copy(F.cam.position); else if (this.vuT > 1) this.regard = null; if (this.alerte >= 1 && this.m !== 'traque') this.met('traque');
    // assez près : il attrape
    if (d < 1.28 && !J.cache && !F.sauf && (this.m === 'traque' || v && this.alerte > .5) && this.espace.touche(O.set(this.p.x, 1, this.p.z), Q.set(J.p.x, 1, J.p.z))) { F.saisi('pris'); return; } if (this.portesDevant(dt)) return;
    this.ecarte();
    const col = this.colere; if (this.m === 'ecran') { this.freine(dt); this.ry += ang(POSTE[2] - this.ry) * Math.min(1, dt * 4); if (this.alerte > .4) { this.met('fouille'); return; } if (this.tm > this.duree_) this.met('ronde'); }
    else if (this.m === 'ronde') { if (this.alerte > .4 && this.vu) { this.freine(dt); this.face(this.vu, dt, 3); return; } if (this.pause > 0) { this.pause -= dt; this.freine(dt); this.ry += Math.sin(F.t * .9) * dt * .7; return; } if (!this.chemin && this.tC <= 0) this.choisit(); if (this.suit(dt, 1.35 + .35 * col) && this.tC <= 0) { if (this.vaEcran) { this.vaEcran = false; this.duree_ = 13 + Math.random() * 9; this.met('ecran'); return; } this.chemin = null; this.pause = 1 + Math.random() * 2; if (d < 9 && F.t - this.dit_ > 30 && Math.random() < .6) { this.dit_ = F.t; F.dit(F.yeux.brut > 14 ? 'HY38' : 'HY30', { p: this.bo_ ||= new V(), portee: 20 }); } } if (this.coince > 1.6) this.chemin = null; }
    else if (this.m === 'vient') { if (this.tC <= 0 && !this.chemin) this.vers(this.but.x, this.but.z); if (this.suit(dt, 1.9 + this.vite * 1.1 + .4 * col, .9) || this.tm > 16) { this.vu ||= this.but.clone(); this.met('fouille'); } }
    else if (this.m === 'fouille') this.fouille(dt);
    else if (this.m === 'traque') this.poursuit(dt, d, v);
  }
  // la ronde passe plus souvent par la pièce où l'on est, sans jamais foncer dessus
  choisit() { const F = this.F, z = F.zone; this.n_ = (this.n_ || 0) + 1; if (this.n_ % 5 === 0 && F.e.etape !== 'traque') { this.vaEcran = true; this.vers(POSTE[0], POSTE[1]); return; } const L = RONDE.filter(([n, x, y]) => Math.hypot(x - this.p.x, y - this.p.z) > 2.5 && (n !== 'bloc' || this.n_ > 3)), pr = L.filter(([n]) => n === z), c = pr.length && Math.random() < .26 * (1 - .6 * (F.pitie || 0)) ? pr[Math.random() * pr.length | 0] : L[Math.random() * L.length | 0]; if (c) this.vers(c[1], c[2]); }
  // il regarde derrière, et il ouvre les cachettes dont on s'est déjà servi
  fouille(dt) {
    const F = this.F, J = F.joueur; if (this.cibleA) { const a = this.cibleA; if (this.ouvreT > 0) { this.freine(dt); this.face(a.p, dt, 7); this.ouvreT -= dt; if (this.ouvreT <= 0) { F.son('armoire_ouvre', { p: a.p, v: 1 }); if (J.cache?.a === a) { F.meurt('cachette'); return; } this.cibleA = null; this.memo[a.nom] = 0; } return; } if (this.tC <= 0 && !this.chemin) this.vers(a.sortie.x, a.sortie.z); if (this.suit(dt, 2.1) || Math.hypot(this.p.x - a.sortie.x, this.p.z - a.sortie.z) < .9) { this.ouvreT = 1.7 + .9 * (F.pitie || 0); this.chemin = null; this.geste('main_tendue', { masque: 'haut', duree: 1.4 }); if (F.t - this.dit_ > 6) { this.dit_ = F.t; F.dit('HY35', { p: this.bo_ ||= new V(), portee: 22 }); } } else if (this.coince > 1.5) this.cibleA = null; return; }
    if (!this.vuA) { this.vuA = true; const c = this.vu || this.p, L = F.A.abris.filter(a => (this.memo[a.nom] || 0) >= 2 && Math.hypot(a.p.x - c.x, a.p.z - c.z) < 7 && this.memo[a.nom + 't'] !== this.tour); if (L.length) { this.cibleA = L[0]; this.ouvreT = 0; this.memo[L[0].nom + 't'] = this.tour; return; } }
    if (this.tC <= 0 && !this.chemin) { const c = this.vu || this.p, a = Math.random() * 6.3, q = .8 + Math.random() * 3; this.vers(c.x + Math.cos(a) * q, c.z + Math.sin(a) * q); this.tC = 1.5; } if (this.suit(dt, 1.7 + .5 * this.colere)) this.ry += Math.sin(F.t * 1.5) * dt * 1.5; if (this.tm > 7.5 + 4 * this.colere) { this.vu = null; this.vuA = false; this.tour = (this.tour || 0) + 1; if (this.distance < 12 && F.t - this.dit_ > 8 && Math.random() < .5) { this.dit_ = F.t; F.dit('HY37', { p: this.bo_ ||= new V(), portee: 22 }); } this.met('ronde'); }
  }
  poursuit(dt, d, v) {
    const F = this.F, J = F.joueur, fin = F.e.etape === 'traque'; this.colere = lim(this.colere + dt * .012); if (J.cache) { if (J.cache.vuEntrer) { this.cibleA = J.cache.a; this.ouvreT = 0; const a = this.cibleA; this.met('fouille'); this.cibleA = a; this.vuA = true; return; } }
    // de l'autre côté d'une trappe : il se penche et passe le bras
    for (const t of F.A.trappes) { const moi = Math.abs(this.p.x - t.p.x) < .9 && Math.abs(this.p.z - t.p.z) < 1.0, lui = Math.abs(J.p.x - t.p.x) < 1.0 && Math.abs(J.p.z - t.p.z) < 1.25 && (J.p.z - t.p.z) * (this.p.z - t.p.z) < .05; if (moi && lui) { this.freine(dt); this.face(t.p, dt, 8); this.brasT += dt; if (this.brasT > .15 && F.uni.fois('bras')) { F.dit('HY34', { p: this.bo_ ||= new V(), portee: 20 }); F.indice('trappe'); } if (this.brasT > 1.25) { this.brasT = 0; F.saisi('trappe'); } return; } }
    this.brasT = Math.max(0, this.brasT - dt);
    // tant qu'il l'a en tête, il sait encore un peu où l'on va
    if (v || this.vuT < .9) this.vu = J.p.clone(); if (this.tC <= 0) { this.tC = .22; const t = F.A.trappes.find(t => this.vu && Math.abs(this.vu.x - t.p.x) < .8 && Math.abs(this.vu.z - t.p.z) < .6 && Math.hypot(this.p.x - t.p.x, this.p.z - t.p.z) < 5 && Math.sign(this.p.z - t.p.z) !== Math.sign(J.p.z - t.p.z)); if (!(t && Math.random() < .5 && this.vers(t.p.x, t.p.z + Math.sign(this.p.z - t.p.z) * .55))) this.vers(this.vu.x, this.vu.z); this.tC = .22; }
    const el = R.mode === 'histoire' ? .86 : 1, vm = (fin ? 3.95 + .5 * lim(this.tm / 40) : 3.45 + .55 * this.colere) * el * (1 - .13 * (F.pitie || 0)); const la = this.suit(dt, vm, .4); if (fin) { if (this.vuT > 1.2) this.vu = J.p.clone(); return; } if (this.vuT > 3 && (la || this.vuT > 6)) { this.vuA = false; this.met('fouille'); }
  }
}
export { ang };
