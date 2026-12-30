// La fin de la cassette 01 : la vieille voiture, puis le bureau. Claire s'en sort, et c'est le téléphone qui parle.
import * as THREE from 'three';
import { TERRAIN } from './plan.js';
import { CARTONS } from './textes.js';
const V = THREE.Vector3;
// un point du repère de la voiture (x vers la gauche du conducteur, z vers le capot)
const dansAuto = (v, x, z, y = TERRAIN) => new V(v.p.x + x * Math.cos(v.ry) + z * Math.sin(v.ry), y, v.p.z - x * Math.sin(v.ry) + z * Math.cos(v.ry));
export const fins = {
  // la portière se ferme, et il faut démarrer : il marche dans les phares, et la clé ne prend pas
  *demarre(F, H) {
    const v = F.A.vieille, J = F.joueur, S = F.simon, E = F.ent, X = new V(), T0 = v.SORTIE[0], prises = [.85, 1.05, 1.25]; F.e.A.bache = 1; v.place?.(T0[1], T0[2], T0[3]); v.bache(1); v.pare(0); v.phares(0); F.e.pluie = 1; F.O.lt.bas = 0; F.e.torcheOn = false;
    const assise = () => { const s = v.siege(X), q = X.clone(); return { p: q, lacet: s.lacet }; }, a0 = assise(), h = a0.p.y - TERRAIN; J.vuEntrer = true; J.bas = false; J.cache = { nom: 'auto', type: 'siege', fixe: true, k: null, p: a0.p.clone().setY(TERRAIN), lacet: a0.lacet, large: 1.25, y: h, sortie: J.p.clone() }; J.p.copy(J.cache.p); J.oeil = h; J.lacet = a0.lacet; J.tangage = 0; F.anime(.5, k => v.portiere(1 - k)); F.son('portiere_vieille', { p: v.p, v: 1 }); S.scene = true; S.muet = false; S.libere(9); H.montre('demarre');
    // il vient de là où il est ; s'il était loin, il attend déjà dans le noir, devant le capot
    const d0 = S.actif ? Math.hypot(S.c.p.x - v.p.x, S.c.p.z - v.p.z) : 99, loin = dansAuto(v, .4, 13.5), pres = dansAuto(v, 1.10, 1.75), vitre = dansAuto(v, .25, .75, TERRAIN + 1.15); if (d0 > 12 || S.c.p.y > 1) S.place(loin.x, loin.z, v.ry + Math.PI, TERRAIN); let etat = 0, go = false;
    S.veut('auto', 'elle est dans la voiture', function* () { this.lueurV = .25; yield* this.reste(60, dt => { this.regarde(F.cam.position, .5); this.c.face(F.cam.position, dt, 2); return go; }); yield* this.va(dansAuto(v, .5, 5.2), .95, .35, { garde: true }); yield* this.reste(.7, dt => { this.regarde(F.cam.position, .5); this.c.face(F.cam.position, dt, 3); }); yield* this.va(pres, .95, .2, { garde: true }); yield this.tourneVers(vitre); etat = 1; this.c.leve = 1; yield 1.0; this.c.leve = 0; this.coupVide = () => { etat = 2; v.pare(1); F.e.A.pare = 1; F.son('pare_brise', { p: vitre, v: 1.6, clef: true, portee: 30 }); F.peur.sursaut(1, 4); }; this.c.dem.coup('hache'); yield () => etat === 2; yield* this.reste(400, dt => { this.c.face(F.cam.position, dt, 3); this.regarde(F.cam.position, .5); this.c.tics = true; }); }, 9);
    // la clé : on maintient, ça tousse. Elle ne part qu'une fois la hache plantée dans le pare-brise
    let k = 0, n = 0, mort = 0, t = 0, arme = false, tx = null, part = false, dit = false; F.force = { titre: () => 'La clé de contact', actions: () => [{ l: 'Démarrer', maintien: 1 }], bas: true, k: 0 };
    yield dt => {
      t += dt; const tenu = E.tenu('agir') && t > .8 && !(F.t < (tx?.fin || 0)); if (tenu && k === 0) tx = { s: F.son('moteur_tousse', { p: v.p, v: 1.1, portee: 30 }), fin: 0 }; k = tenu ? k + dt / prises[Math.min(2, n)] : Math.max(0, k - dt * 3); F.force.k = Math.min(1, k); v.tremble(tenu ? .6 : 0); J.secoue = Math.max(J.secoue, tenu ? .12 : 0);
      if (k >= 1) { k = 0; if (etat === 2) { part = true; return true; } n++; tx = { fin: F.t + .7 }; F.son('ui_clic', { v: .3 }); if (n === 1) { go = true; v.phares(1); F.son('interrupteur', { p: v.p, v: .6 }); F.peur.tais(1.2); if (S.tp.distanceTo(F.cam.position) < 16) F.peur.sursaut(.35, 2); } else if (!dit) { dit = true; H.dit('K06'); } }
      if (t > 14) go = true; if (etat === 2) { mort += dt; if (mort > 5.4 && !arme) { arme = true; S.c.leve = 1; F.son('metal_lache', { p: vitre, v: 1.5, portee: 30, clef: true }); F.peur.sursaut(.4, 2); } if (mort > 7.8) return true; } return false;
    }; F.force = null; S.c.leve = 0; v.tremble(0); if (!part) { H.meurt('auto'); yield () => false; }
    // elle part. Lui ne court pas.
    H.fait(); H.fini = 'route'; F.peur.poursuit(false); F.son('moteur_part', { p: v.p, v: 1.2 }); v.pare(2); F.peur.coup = 1; J.secoue = .9; yield .55; const mo = F.son('moteur_vieux', { v: .9, boucle: true }); S.libere(9); S.scene = true; S.c.regard = null; S.lueurV = .4; S.veut('maison', 'il regarde la maison', function* () { yield* this.reste(1.6, dt => { this.regarde(F.cam.position, .3); }); yield this.tourneVers(new V(0, 1.4, 6)); yield* this.reste(400, () => { this.regarde(new V(0, 3, 6), .5); }); }, 9);
    let fini = false, u = 0; v.roule(v.SORTIE, () => { fini = true; }); let ry = v.ry; yield dt => { u += dt; const s = assise(); J.cache.p.copy(s.p).setY(TERRAIN); J.p.copy(J.cache.p); J.oeil = s.p.y - TERRAIN; J.cache.lacet = s.lacet; J.lacet += v.ry - ry; ry = v.ry; if (u > 2.6 && u < 5.4) { J.cache.large = 3.2; J.regarde(S.tp, dt, 5); } else if (u >= 5.4) J.cache.large = 3.2; J.secoue = Math.max(J.secoue, .05); if (u > 6.2) F.noir = 1; return fini || u > 9; };
    F.noir = 1; mo.vol(0, 1.2); yield 1.4; mo.stop(.3); yield* fins.bureau(F, H); },
  // caméra fixe : le bureau, lui, et le téléphone qui sonne
  *bureau(F, H) {
    const S = F.simon, T = F.tel, J = F.joueur, tel = F.O.p.tel, branche = F.e.rep !== 'debranche', cam = new V(4.55, 1.52, -8.05), cible = new V(4.6, 1.18, -5.2); H.fini = branche ? 'matin' : 'jours'; H.aube = true; F.e.pluie = .12; T.mort = false; T.reste = true; F.i.accroc = 0; J.cache = null; J.fige = true; J.p.set(4.6, 0, -7.6); J.v.set(0, 0, 0); F.vue = c => { c.position.copy(cam); c.lookAt(cible); c.fov = 52; c.updateProjectionMatrix(); c.updateMatrixWorld(true); };
    S.libere(9); S.place(4.45, -4.9, .2, 0); S.scene = true; S.muet = true; S.lueurV = .55; S.c.regard = null; let quoi = 0; S.veut('bureau', 'il attend', function* () { yield* this.reste(400, () => quoi > 0); this.regarde(tel, 400); yield* this.reste(1.4); yield this.tourneVers(tel); yield* this.reste(400, () => quoi > 1); }, 9); yield .4; F.noir = 0; yield 2.6;
    const sonne = function* (n) { for (let i = 0; i < n; i++) { F.son('tel_sonne', { p: tel, v: 1.2, portee: 40 }); T.vibre = true; yield 1.6; T.vibre = false; yield 1.5; } };
    if (branche) {
      yield* sonne(2); F.son('rep_clic', { p: F.O.p.rep, v: .9, portee: 30 }); T.lecture = true; yield .5; F.son('rep_bip', { p: F.O.p.rep, v: .6, portee: 30 }); yield 1; const o = { p: F.O.p.rep, portee: 40, canal: 'hp' }; yield* H.parle('Z', function* () { yield* F.D.dis('Z01', o); yield .5; quoi = 1; yield* F.D.dis('Z02', o); yield 1.0; yield* F.D.dis('Z03', o); }, 9); T.lecture = false; F.son('rep_coupe', { p: F.O.p.rep, v: .9, portee: 30 }); yield 1.8;
    } else { yield* sonne(2); quoi = 1; yield* sonne(3); yield 3.2; }
    // il relève la hache ; la bande s'arrête là
    quoi = 2; yield .1; S.libere(9); S.c.regard = cam; S.muet = false; F.son('traine_metal', { p: S.tp, v: 1.2, portee: 20 }); S.c.leve = .55; yield branche ? 1.5 : 1.1; F.i.accroc = 1; F.son('bande_saute', { v: 1 }); yield .3; F.noir = 1; F.i.noir = 1; S.c.leve = 0; yield 1.2; F.i.accroc = 0; F.vue = null; T.reste = false; yield* H.carton(branche ? CARTONS.fin : CARTONS.cachee); yield .4; F.surFin?.(branche ? 'matin' : 'jours'); },
};
