// Les fins de la cassette 01. Une seule par partie. Simon s'en va toujours à pied, et Daniel rentre pour de vrai.
import * as THREE from 'three';
import { OUV, TERRAIN, LIEUX } from './plan.js';
import { devant, face, BUREAU } from './simon.js';
import { DEVANT } from './daniel.js';
const V = THREE.Vector3;
function* noir(F, id, d = 2.8) { F.noir = 1; yield d; F.surFin?.(id); }
// Daniel arrive s'il n'est pas déjà là
function* revient(F) { const D = F.daniel; if (D.etat === 'devant' || D.etat === 'dedans') return; if (D.etat === 'approche') { yield () => D.etat === 'devant'; return; } F.fils.stop('daniel'); F.e.daniel = 'approche'; yield* D.arrive(); F.e.daniel = 'devant'; }
function* dit(F, id, o = {}) { yield () => !F.D.occupe; return yield* F.D.seul(id, { prio: 9, attente: 6, ...o }); }
// il s'éloigne ; il disparaît seulement quand il est vraiment loin
const part = (F, r = 'il s’en va') => F.simon.veut('part', r, F.simon.g_part, 9);
export const fins = {
  // 1. il a parlé à Daniel, et rendu la clé
  *assiette(F) {
    const S = F.simon, D = F.daniel, O = F.O, A = O.assiettes, X = F.D; F.tel.haut = F.tel.hautLigne = true; let q; if (S.dedans) q = new V(LIEUX.telephone.p[0] + .16, LIEUX.telephone.p[1] + .008, LIEUX.telephone.p[2] + .24); else { const t = OUV['f-bureau']; q = new V(t.c + .32, t.y + .02, t.pos - .16); } let fait = false; S.libere(9); S.veut('cle_rend', 'il rend la clé', function* () { yield* this.poseCle(q); this.bruit('doigt_metal', q, null, 1, 14); yield* this.reste(1.8, () => { this.regarde(F.O.p.tel, .5); }); fait = true; yield* this.g_part(); }, 9); let t = 0; yield dt => (t += dt) > 12 || fait; F.objectif('part'); yield 1.6; F.son('ligne_coupee', { p: F.O.p.tel, v: .5, portee: 12 }); F.tel.haut = F.tel.hautLigne = false; yield 5; F.e.pluie = .15; F.peur.eclairT = 999; yield* revient(F); F.objectif('fin'); D.reg = null; yield* D.entre();
    // il voit la clé, la range, et sort l'assiette du dessus
    yield* D.va(new V(4.35, 0, -6.1), 1.5); yield D.vers(q); D.reg = q; D.c.regard = q; yield 1.6; D.c.geste('ramasse', { masque: 'haut' }); yield .55; O.metCle(null); F.son('clefs', { p: D.tp, v: .6 }); yield 1; D.reg = null; yield* D.va(new V(-4.05, 0, 5.75), 1.5); yield D.vers(O.p.assiettes); D.c.geste('ramasse', { masque: 'haut' }); yield .5; F.e.objets.haut = 'daniel'; O.g.add(A.haut); A.haut.couvre.visible = A.haut.repas.visible = true; D.porte = A.haut; D.c.perso.anim.porte('porte', 'bras', .8); F.son('assiette', { p: D.tp, v: .7 }); yield .7; t = 0; D.reg = F.cam.position; D.c.regard = D.reg; yield dt => { t += dt; D.c.freine(dt); D.c.face(F.joueur.p, dt, 3); return D.proche(6) || t > 9; }; yield* dit(F, 'Z1a'); yield .5; yield* dit(F, 'Z1b', { p: D.tp, portee: 40 }); D.reg = null; D.c.regard = null;
    yield* D.va(devant('entree', 1.05, .55), 1.3); yield .4; D.c.geste('ramasse'); yield .55; D.porte = null; D.c.perso.anim.porte(null); O.placeAssiette('haut', 'porche'); F.son('assiette', { p: new V(.75, 0, 8.55), v: 1, portee: 30 }); F.note('Une assiette est posée sous le porche.'); D.reg = new V(-14, 1, 22); D.c.regard = D.reg; yield 5.5; yield* noir(F, 'assiette'); },
  // 2. il a écouté jusqu'au bout, et il est parti
  *vide(F) {
    const S = F.simon, D = F.daniel, X = F.D, e = F.e; part(F, 'il n’y a plus de message'); F.objectif('part'); let t = 0; yield dt => (t += dt) > 34 || !S.actif || t > 9 && !S.dedans; yield 3; F.e.pluie = .2; F.peur.eclairT = 999; yield* revient(F); F.objectif('fin'); D.reg = null; yield* D.entre(); yield* D.va(new V(BUREAU[0] + .25, 0, BUREAU[1]), 1.5); yield D.vers(F.O.p.rep); D.reg = F.O.p.rep; D.c.regard = D.reg; F.e.tel.neuf = false; t = 0; F.annonce('Daniel est au bureau.', 4); yield dt => { t += dt; D.c.freine(dt); return D.proche(6.5) && t > 1.5 || t > 22; };
    yield* dit(F, 'Z2a', { p: D.tp, portee: 40 }); yield .6; yield* dit(F, 'Z2b'); yield 1.4; D.c.geste('bouton', { masque: 'haut' }); yield .5; F.son('rep_clic', { p: F.O.p.rep, v: .8, portee: 30 }); yield .8; F.tel.haut = true; let k = 0; yield* F.D.seul('Z2c', { p: F.O.p.rep, portee: 30, prio: 9, tant: () => (F.D.ligne?.n ?? 0) < 8 }); F.tel.haut = false; F.son('rep_coupe', { p: F.O.p.rep, v: .9, portee: 30 }); D.c.humeur('triste'); F.note('Daniel coupe la bande au premier mot.'); yield 3; yield* noir(F, 'vide'); },
  // 3. ils se sont vus, et personne n'a cédé
  *cote(F) {
    const S = F.simon, D = F.daniel, J = F.joueur; let t = 0; D.reg = S.tp; D.c.regard = D.reg; yield dt => { t += dt; D.c.freine(dt); D.c.face(S.c.p, dt, 3); return t > 6.5; }; S.libere(9); part(F, 'il n’avance pas plus'); F.objectif('part'); yield 5; D.reg = null; D.c.regard = null; F.objectif('fin');
    // Daniel rejoint Noa, où que soit Noa
    t = 0; for (let i = 0; i < 9 && !D.proche(2.9); i++) { const q = J.cache ? F.devantCachette(J.cache.k) : J.p.clone(); const la = F.fils; let fini = false; const g = D.va(q, 1.75, 1.7); let u = 0; let r = g.next(); while (!r.done) { const c = r.value; if (typeof c === 'number') yield c; else yield dt => { t += dt; u += dt; return c(dt) || D.proche(2.6) || u > 3.5; }; if (D.proche(2.6) || u > 3.5) { g.return(); break; } r = g.next(); } if (t > 45) break; }
    D.reg = F.cam.position; D.c.regard = D.reg; D.etat = 'dedans'; yield D.vers(J.p); yield .5; yield* dit(F, 'Z3a'); yield .9; yield* dit(F, 'Z3b', { p: D.tp, portee: 60 }); yield 3.2; yield* noir(F, 'cote'); },
};
