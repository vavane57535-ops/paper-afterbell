// Daniel : le départ, puis le retour. Il attend si on lui barre la route, demande à passer, et trouve un autre chemin. Il marche toujours pour de vrai.
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { AUTO } from './objets.js';
import { devant, face } from './simon.js';
import { TERRAIN } from './plan.js';
const V = THREE.Vector3, P = Math.PI;
// l'allée : il recule jusqu'à la route en partant, il revient face à la maison
const SORTIE = [[0, ...AUTO, 1], [1.6, ...AUTO, 1], [4.4, 3.3, 16.7, P * .90, 1], [7.4, .9, 21, P * .97, 1], [10.4, -.8, 26, P, 1], [14, -.9, 35, P, 1], [20, -.9, 64, P, 1]];
const ARRIVEE = [[0, -.9, 64, P, 1], [4.6, -.9, 36, P, 1], [7.6, -.8, 26.5, P, 1], [10.2, .5, 21, P * .96, 1], [12.8, 3.1, 16.8, P * .89, 1], [15, ...AUTO, 1]];
export const DEVANT = [1.5, 12.0]; // où il attend, devant la maison
export const ouAttendre = z => z === 'cuisine' ? [-6.3, 11.3] : z === 'salon' ? [6.7, 10.9] : DEVANT; // face à la fenêtre d'où l'on regarde
const SOLS = { gravier: 'pas_gravier', sol_terre: 'pas_gravier', sol_herbe: 'pas_herbe', planches: 'pas_planches', damier: 'pas_carrelage', carreaux: 'pas_carrelage', boucle: 'pas_moquette', veine: 'pas_escalier' };
export class Daniel {
  constructor(F) { this.F = F; this.c = new Personnage(F.scene, F.espace, F.lum, { nom: 'daniel', base: F.base, ech: 1.12, etat: { visible: false } }); this.tp = new V(); this.q = new V(); this.etat = 'maison'; this.c.passe = b => b.leger || !!b.porte; this.c.surPas = () => { const p = this.c.p; F.son(SOLS[F.espace.matiere(p.x, p.z, p.y)] || 'pas_parquet', { p: p.clone(), v: .5, portee: 18 }); }; }
  async charge() { await this.c.charge(); }
  remet(etat = 'maison') { this.porte = null; this.reg = null; this.c.regard = null; this.etat = etat; if (this.c.perso) { this.c.stop(null, .01); this.c.perso.anim.porte(null); this.c.montre(false); } }
  proche(d) { const J = this.F.joueur.p; return Math.hypot(J.x - this.c.p.x, J.z - this.c.p.z) < d && Math.abs(J.y - this.c.p.y) < 1.6; }
  place(x, z, ry, y = 0) { this.c.place(x, z, ry, y); this.c.montre(true); this.c.tete(this.tp); }
  // ── déplacement poli
  gene() { const J = this.F.joueur, c = this.c, n = c.chemin?.[0]; if (!n || J.cache || Math.abs(J.p.y - c.p.y) > 1) return false; const dx = J.p.x - c.p.x, dz = J.p.z - c.p.z, d = Math.hypot(dx, dz), l = Math.hypot(n.x - c.p.x, n.z - c.p.z) || 1; return d < .85 && (dx * (n.x - c.p.x) + dz * (n.z - c.p.z)) / (d * l) > .5; }
  trouve(q, evite) { const E = this.F.espace, f = p => p.porte ? p.porte.nom === 'balcon' ? 0 : p.porte.dehors && p.porte.nom !== 'entree' && this.par !== p.porte.nom ? 0 : p.porte.grande ? 1 : 2 : 1; return evite ? E.contourne(this.c.p, q, f, this.F.joueur.p) : E.chemin(this.c.p, q, f); }
  *va(a, vit = 1.45, arret = .1) {
    const q = a.isVector3 ? a.clone() : new V(a[0], a[2] ?? 0, a[1]), c = this.c; c.chemin = this.trouve(q); if (!c.chemin) return false; let bl = 0, tb = 0, dem = 0, nc = 0, gl = 0; this.bloque = false; const passe0 = c.passe;
    yield dt => { const d = this.devant(); if (d) { c.freine(dt); this.ouvre(d); return false; } if (this.gene()) { bl += dt; tb += dt; c.freine(dt); if (tb > 6 && Math.hypot(q.x - c.p.x, q.z - c.p.z) < 1.9) return true; if (tb > 30) { this.bloque = true; return true; } c.regard = this.F.cam.position; if (bl > 1.3 && !dem) { dem = 1; if (!this.F.D.occupe) this.F.fils.lance(this.F.D.seul('A13', { p: this.tp }), 'passer'); } if (bl > 4.5) { bl = 1.5; const C = this.trouve(q, true); if (C) c.chemin = C; else if (++dem > 2) { this.bloque = true; return true; } } return false; } if (dem === 0) c.regard = this.reg || null; if (bl > 0) bl -= dt * .5;
      if (c.coince > .9) { c.coince = 0; const C = this.trouve(q); if (C) c.chemin = C; if (++nc > 1) gl = 1.2; } if (gl > 0) { gl -= dt; c.passe = b => b.son !== 'mur' && b.son !== 'vitre'; } const r = c.suit(dt, vit, arret); c.passe = passe0; return r; }; c.regard = this.reg || null; return !this.bloque; }
  devant() { const c = this.c, C = c.chemin; if (!C?.length) return null; for (const n in this.F.M.portes) { const d = this.F.M.portes[n], m = d.milieu(this.q); if (Math.abs(d.y - c.p.y) > 1 || Math.hypot(m.x - c.p.x, m.z - c.p.z) > 1.05 || d.a > .95) continue; const s = d.cote(c.p); for (let i = 0; i < Math.min(3, C.length); i++) if (d.cote(C[i]) !== s && Math.hypot(C[i].x - m.x, C[i].z - m.z) < 2.6) return d; } return null; }
  ouvre(d) { const F = this.F; if (d.cible > 1) return; const m = d.milieu().setY(d.y + 1.1); if (d.verrou && d.verrou !== 'libre') { d.garde = d.verrou; d.verrou = 'libre'; F.son('clefs', { p: m, v: .6 }); F.son('verrou_ouvre', { p: m, v: .7 }); } d.ouvre(2); d.remue(); this.c.geste('bouton', { masque: 'haut' }); F.son('porte_ouvre', { p: m, v: .7 }); }
  // referme derrière lui ; un verrou que le joueur avait mis retrouve son état : il a la clé neuve
  *referme(n) { const d = this.F.M.portes[n]; let t = 0; d.qui = 'daniel'; d.ferme(1.8); yield dt => d.a === 0 || (t += dt) > 4; if (d.garde && d.a === 0) { d.verrou = d.garde; this.F.son('verrou_clac', { p: d.milieu(), v: .5 }); } d.garde = null; }
  vers(q) { let t = 0; return dt => { t += dt; this.c.freine(dt); return this.c.face(q, dt, 6) < .1 || t > 1.8; }; }
  maj(dt) { const c = this.c; if (!c.visible) return; if (!this.F.fils.actif('daniel') && !this.F.fils.actif('fin')) c.freine(dt); c.maj(dt); c.tete(this.tp); if (this.porte) { const a = this.porte; c.main('D', this.q); a.position.set(this.q.x + Math.sin(c.ry) * .10, this.q.y + .02, this.q.z + Math.cos(c.ry) * .10); a.rotation.y = c.ry; } }

  // ── la voiture
  *monte() { const F = this.F, O = F.O, c = this.c; yield* this.va(new V(3.35, TERRAIN, 12.9), 1.6, .3); yield .2; F.son('portiere', { p: O.p.auto, v: .8, portee: 34 }); yield .5; c.montre(false); yield .5; F.son('portiere', { p: O.p.auto, v: .9, portee: 34 }); yield .8; F.son('moteur_demarre', { p: O.p.auto, v: .9, portee: 46 }); yield 1.2; const m = this.mot = F.son('moteur', { p: O.p.auto, v: .8, boucle: true, portee: 60 }); O.placeAuto(...AUTO, 1); F.legende('Un moteur démarre, devant la maison', O.p.auto); let fini = false; F.son('pneus_gravier', { p: O.p.auto, v: .7, portee: 40 }); O.roule(SORTIE, () => { fini = true; }); this.etat = 'route'; yield 9; m?.vol(.3, 3); yield () => fini; m?.stop(2.5); this.mot = null; O.gvo.visible = false; O.bvo.actif = false; O.phs = 0; }
  // le retour : phares, moteur coupé, portière, puis Daniel debout devant la maison
  *arrive() {
    const F = this.F, O = F.O; let fini = false; this.etat = 'approche'; O.placeAuto(-.9, 64, P, 1); O.gvo.visible = true; const m = this.mot = F.son('moteur', { p: O.p.auto, v: .9, boucle: true, portee: 72 }); O.roule(ARRIVEE, () => { fini = true; }); F.fils.lance((function* () { yield 7.4; yield* O.balaye(); })(), 'balaye'); F.son('moteur_loin', { p: new V(0, 1, 50), v: .8, portee: 120 }); F.legende('Un moteur, sur la route', new V(0, 1, 27), 4); yield 6.5; F.son('pneus_gravier', { p: O.p.auto, v: .9, portee: 44 }); yield () => fini; yield 1.1; m?.stop(.4); this.mot = null; F.son('moteur_coupe', { p: O.p.auto, v: .8, portee: 40 }); yield .8; F.son('portiere', { p: O.p.auto, v: .9, portee: 34 }); F.legende('Une portière, devant la maison', O.p.auto, 3); this.place(3.1, 12.7, P, TERRAIN); yield .7; F.son('portiere', { p: O.p.auto, v: .9, portee: 34 }); O.phs = .6; yield .3; const q = F.e.devant = ouAttendre(F.zone); yield* this.va(new V(q[0], TERRAIN, q[1]), 1.5, .2); yield this.vers(new V(q[0] * .9, 1, 7)); this.etat = 'devant'; }
  // il entre par la porte d'entrée, avec sa clé
  *entre() { const F = this.F, e = F.M.portes.entree; yield* this.va(devant('entree', .7), 1.8); yield* this.va(devant('entree', -1.1), 1.6); this.etat = 'dedans'; return e; }
}
