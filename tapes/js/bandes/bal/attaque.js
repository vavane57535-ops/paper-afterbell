// ÉTAPE 4, LA PRINCESSE : soixante secondes, les commandes restent au joueur. Tout se passe vraiment dans la salle, qu'il regarde, qu'il parte ou qu'il se jette dessus.
// Une seule horloge (this.t). Ce que le joueur fait la retient ou s'y ajoute, rien ne la casse. À la fin : « Un. »
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { FANTOME, SOUS_BUFFET } from './figurants.js';
import { lim, mix, doux } from './danse.js';
const V = THREE.Vector3, PI = Math.PI, hyp = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), vers = (a, b) => Math.atan2(b.x - a.x, b.z - a.z);
const ARRET = { x: 4.35, z: -38.05 }, SCENE = { x: -3.4, z: -38.9, ry: -PI / 2 };

export class Attaque {
  static SONS = ['bal_coupe', 'hp_clic', 'hp_coupe', 'foule_tait', 'foule_applaudit', 'foule_rit', 'foule_crie', 'alice_robe', 'alice_appuis', 'chair_courte', 'drap_dechire', 'corps_tombe', 'goutte', 'mange', 'chaise_racle', 'bois_craque', 'secours_coups', 'chaine_tire', 'metal_force', 'pic_sort', 'courant_coupe', 'silence_alice', 'usayuko_gemit'];
  constructor(F, H) { this.F = F; this.H = H; this.on = false; this.w = new V(); this.t = 0; }
  monte() {
    const F = this.F, m = papier();
    // ce qu'elle garde : un avant-bras d'adulte, sa manche de chemise, sa montre. On ne voit pas la coupe : une manche rouge.
    { const f = new Forme(), p = '#e0b594', c = '#e4e6ea'; f.tube([[0, .16, 0], [.006, .02, .004], [0, -.12, 0]], [.052, .047, .040], 'tissu', c, { n: 10 }); f.tube([[0, .17, 0], [0, .12, 0], [.004, .08, 0]], [.056, .055, .050], 'tissu', '#5a1013', { n: 10 }); f.tube([[0, -.11, 0], [0, -.17, .002]], [.031, .027], 'peau', p, { n: 9 }); f.boule([0, -.215, .004], [.042, .055, .022], 'peau', p, { n: 9 }); for (let i = 0; i < 4; i++) f.tube([[-.028 + i * .019, -.25, .004], [-.030 + i * .020, -.292, .018], [-.030 + i * .020, -.315, .040]], [.0095, .0085, .007], 'peau', p, { n: 6 }); f.tube([[.036, -.20, .006], [.062, -.225, .02], [.066, -.252, .032]], [.011, .010, .008], 'peau', p, { n: 6 }); f.tour([0, -.145, 0], [[.034, -.012], [.037, 0], [.034, .012]], 'cuir', '#3a2418', { n: 14 }); f.cyl([0, -.145, .034], [0, -.145, .046], .021, .021, 'metal', '#e2cf94', { n: 14 }); this.bras = f.mesh(m); this.bras.visible = false; this.bras.userData.sansOmbre = true; this.bras.frustumCulled = false; F.scene.add(this.bras); }
    { const f = new Forme(), b = '#a87a4c', k = '#4c4a49'; f.boite([0, .44, 0], [.40, .035, .40], 'bois', b, { b: .006 }); f.boite([0, .78, -.19], [.40, .26, .03], 'bois', b, { b: .006 }); for (const x of [-1, 1]) { f.cyl([x * .18, 0, .18], [x * .17, .43, .17], .013, .013, 'metal', k, { n: 6 }); f.cyl([x * .18, 0, -.2], [x * .17, .9, -.19], .013, .013, 'metal', k, { n: 6 }); } this.chaise = f.mesh(m); this.chaise.visible = false; F.scene.add(this.chaise); }
    F.ecoute('flash', () => { if (this.on && F.alice.actif && hyp(F.alice.p, F.joueur.p) < F.V.flash.portee) this.flashe(); });
  }
  stop() { this.on = false; this.bras.visible = this.chaise.visible = false; this.chaise.scale.y = 1; }
  geste(n, o) { const A = this.F.alice; A.jouer(A.C.geste(n, o), 'geste'); }
  dis(id, p, prio = 4, o = {}) { const F = this.F, r = F.TEXTES.REPLIQUES[id]; F.X.lance('attaque ' + id, function* () { if (r.q === 'Alice') F.alice.C.parle?.(r.t); yield* F.X.dis(id, { p, portee: 45, ...o }); }, { prio }); }
  *quand(s) { yield () => this.t >= s; }

  lance() {
    const F = this.F, H = this, A = F.alice, G = F.figurants, L = F.allies, D = F.D, S = G.S.fantome.c, J = F.joueur; this.on = true; this.t = 0; this.pause = 0; this.recule = 0; this.mort_ = false; this.regle_ = [0, 0, 0, 0]; this.sol = new V(5.2, 0, -39.4); const dedans = () => F.zone === 'gym'; for (const n of ['usayuko', 'lysia', 'simon', 'frigy']) { const a = L.tiens(n); a.pose.photo(false); a.pose.pont(0); }
    F.fils.lance((function* () { while (H.on) { yield dt => { if (F.mourant) return false; H.pause = Math.max(0, H.pause - dt); if (!H.pause) H.t += dt; H.contact(dt); return true; }; } })(), 'attaque horloge');
    F.fils.lance((function* () {
      // 0 : le disque s'arrête, les lampions des couloirs se rallument un à un, en venant vers nous
      A.scene('princesse'); A.place(-14.5, -30.6, PI / 2); F.ouvrePorte('gym', null, 1.4); H.H.disque(false, true); F.son('hp_clic', { v: .8 }); H.dis('G03a', undefined, 4); yield* H.quand(1.7); F.X.arrete('attaque G03a'); F.son('hp_coupe', { v: 1 }); F.son('foule_tait', new V(6, 1.5, -41), { v: .9, portee: 60 }); H.H.foule(0); G.debout(G.E, 'surpris', H.w.set(1.6, 1.6, -32.5).clone()); H.H.gens('surpris', new V(1.6, 1.6, -32.5)); H.S_ = G.S; G.S.fantome.cible = G.S.citrouille.cible = new V(1.6, 0, -32.5); F.peur.tais(2.2);
      A.jouer((function* () { yield* A.va([[1.6, -30.6]], 4.4); })(), 'marche'); yield* H.quand(5);
      // 5 : elle baisse la tête pour passer la porte
      A.ry = PI; F.son('alice_robe', A.tete, { v: .8, portee: 40 }); A.jouer((function* () { yield* A.va([[1.6, -33.4], [2.5, -35.6], [ARRET.x, ARRET.z]], 1.55); })(), 'marche'); yield* H.quand(6.6); F.son('foule_applaudit', new V(7, 1.4, -42), { v: .35, portee: 40 }); G.recule(G.E.filter(g => hyp(g.c.p, ARRET) < 4.5), new V(ARRET.x, 0, ARRET.z), 1.6); H.dis('S06', L.de('simon').repere.position); L.de('simon').c.humeur('peur');
      yield* H.quand(10); A.regarde(() => H.w.copy(F.cam.position)); H.geste('salue'); H.dis('A01', A.tete); F.son('foule_rit', new V(8, 1.4, -43), { v: .3, portee: 40 }); yield* H.quand(13.6); const P = S.p.clone().setY(1.6); G.S.fantome.cible = A.p; H.dis('P03', P); A.regarde(null); H.tourne = P; yield* H.quand(16);
      // 16 : elle se penche, pince le haut du drap, et le soulève. Il monte avec.
      if (dedans()) F.regardeVers(new V(5.2, 1.9, -39.4), 1.2, 2.4); H.dis('A02', A.tete); A.C.pose('souleve'); H.tient = 1; F.son('tissu_frotte', P, { v: 1, portee: 30 }); yield .55; D.drap('souleve', 0); F.anime(1.6, k => { if (!H.on) return; D.drapO.position.y = .5 * k; S.p.y = .5 * k; }); S.geste('etourdi', { masque: 'haut', boucle: true, fondu: .3 }); yield* H.quand(18.3); F.son('foule_rit', new V(9, 1.4, -44), { v: .16, portee: 40 });
      // 19 : l'autre main, sous le drap. Un bruit court, mouillé.
      yield* H.quand(19); H.mort_ = true; A.bras(3, new V(5.05, 1.35, -39.25)); yield .25; F.son('chair_courte', P, { v: 1, portee: 40 }); F.son('drap_dechire', P, { v: .35, portee: 30 }); F.anime(2.6, k => { if (H.on) D.tache(k); }); S.humeur('mort'); yield 1; F.son('goutte', P, { v: .8, portee: 18 }); S.stop('etourdi', .8); G.S.fantome.cible = null; yield* H.quand(22);
      // 22 : elle nous tourne le dos. Une seconde, deux bruits sourds. Le drap retombe, trop plat.
      H.tourne = null; H.dos = true; A.bras(3, null); yield .35; H.geste('craque'); F.son('bois_craque', P, { v: .7, r: .7, portee: 40 }); yield .45; F.son('corps_tombe', P, { v: .8, portee: 40 }); S.montre(false); G.S.fantome.etat = 'mort'; yield .4; F.son('corps_tombe', P, { v: 1, r: .8, portee: 40 }); D.drapO.position.y = 0; D.drap('retombe', 1); H.tient = 0; A.C.pose(null);
      // 24 : elle se retourne. Elle tient un bras, avec sa montre.
      yield* H.quand(24); H.dos = false; H.bras.visible = true; A.C.sang?.(1); A.sang = 1; A.regarde(() => H.w.copy(F.cam.position)); A.C.pose('mange'); H.aLaMain = true; yield .7; F.son('mange', A.tete, { v: 1, portee: 40 }); H.geste('mord', { n: 2 }); yield 1.5; H.aLaMain = false; H.lache(); A.C.pose(null); H.geste('essuie'); yield .5; H.dis('A03', A.tete); G.recule(G.E.filter(g => hyp(g.c.p, A.p) < 6), A.p, 1); F.peur.tais(1); yield* H.quand(28);
      // 28 : une seconde sans aucun son. Puis tout le monde crie.
      F.son('silence_alice', { v: .5 }); yield 1; F.son('foule_crie', new V(6, 1.5, -44), { v: 1.2, portee: 80 }); F.peur.coup(.8); G.debout(G.E, 'terreur', A.p); H.H.gens('terreur', A.p); yield* H.quand(30);
      // 30 : la foule se jette sur la sortie de secours
      G.contreLaPorte(); const so = new V(.4, 1.1, -49.1), se = L.de('simon'); L.mene('simon', -.9, -46.6, 3.4); yield* H.quand(31.6); H.cogne = true; H.dis('S04', se.repere.position); yield* H.quand(34);
      // 34 : la surveillante à la citrouille lui lance une chaise
      { const c = G.S.citrouille, q = c.c, a = q.p.clone().setY(1.5), o = H.chaise; q.geste('lance', { fondu: .1 }); F.son('chaise_racle', a, { v: .8, portee: 40 }); o.visible = true; yield* H.vole(o, a, () => H.w.copy(A.p).setY(1.4), .7, 1.1); o.visible = false; F.son('bois_craque', A.p, { v: 1, portee: 40 }); F.secousse(A.p, .4); D.eclats?.(A.p.clone().setY(1.3), { x: -1, z: 0 }); H.geste('tressaille'); A.regarde(q.p); H.tourne = q.p; A.jouer(A.va([[11.6, -40.3]], 5.5), 'marche'); yield 1.05; A.bras(1, H.main1 ||= new V()); let t = 0; const b = q.p.clone(), f = new V(SOUS_BUFFET.x, 0, SOUS_BUFFET.z); c.etat = 'projete'; q.humeur('terreur'); q.geste('crie', { boucle: true, fondu: .1 }); yield dt => { t += dt; const k = lim(t / .75); H.main1.copy(b).setY(1.2 + .9 * doux(k)); q.p.y = .9 * doux(k); return k >= 1; }; F.son('chair_courte', b, { v: .7, portee: 40 }); t = 0; yield dt => { t += dt; const k = lim(t / .3); q.p.lerpVectors(b, f, k).y = .9 * (1 - k * k) + .5 * Math.sin(k * PI); return k >= 1; }; q.p.y = 0; q.stop('crie', .1); G.corps(c); D.buffet(true); A.bras(1, null); }
      yield* H.quand(37.2); H.tourne = null; A.regarde(null); A.jouer(A.va([[4.6, -43.6]], 5), 'marche'); yield* H.quand(38.3);
      // 38 : les bras noirs balaient la salle
      { const Q = [0, 1, 2, 3].map(() => new V()); Q.forEach((q, i) => A.bras(i, q)); let t = 0; const jete = G.E.slice().sort((a, b) => hyp(a.c.p, A.p) - hyp(b.c.p, A.p)).slice(0, 5); let f = false; F.son('alice_appuis', A.tete, { v: 1, portee: 50 }); yield dt => { t += dt; const k = lim(t / .9); Q.forEach((q, i) => { const a = A.ry + (i % 2 ? 1 : -1) * mix(1.9, -1.2, doux(k)); q.set(A.p.x + Math.sin(a) * 2.3, 1.1 + .25 * (i >> 1), A.p.z + Math.cos(a) * 2.3); }); if (!f && k > .5) { f = true; H.cogne = false; G.projette(jete, A.p); F.son('corps_tombe', A.p, { v: 1, portee: 50 }); F.secousse(A.p, .8); if (dedans() && hyp(J.p, A.p) < 2.6) F.repousse({ x: J.p.x - A.p.x, z: J.p.z - A.p.z }, 2); } return k >= 1; }; for (let i = 0; i < 4; i++) A.bras(i, null); }
      // 42 : quelqu'un a déjà fermé. Elle frappe du pied : les pics percent partout.
      yield* H.quand(41.6); A.regarde(so); H.tourne = so; H.dis('A04', A.tete); yield* H.quand(44); H.geste('pied'); yield .35; F.secousse(J.p, 1); F.son('bois_craque', A.p, { v: 1.2, portee: 80 }); F.son('courant_coupe', { v: .8 }); F.e.monde.corps = true; D.issues([.3, .6, 1][A.palier] || .3); F.nuit = 1; F.anime(1.6, k => { if (F.e.etape === 'princesse') D.fete(1 - k); });
      // 46 : Usayuko se met devant les plus petits
      const u = L.de('usayuko'); H.tourne = u.p; u.c.allure = 'garde'; u.c.humeur('colere'); L.mene('usayuko', 1.8, -41.6, 4.2); yield* H.quand(45.6); H.dis('U03', u.repere.position, 5); yield* H.quand(47.2); yield* H.saisit(u);
      G.fuit(); // 50 : Lysia, écartée d'un revers. Un bruit de métal.
      const l = L.de('lysia'); l.c.humeur('fixe'); L.met(l, -.55, -37.1, PI / 2); A.jouer(A.va([[1.2, -38.4]], 4.4), 'marche'); H.tourne = l.p; yield* H.quand(51.2); { const q = H.main2 ||= new V(); q.copy(l.p).setY(1.2); A.bras(2, q); yield .3; l.c.geste('sursaut', { fondu: .05 }); let t = 0; const x = l.p.x; yield dt => { t += dt; const k = lim(t / .22); l.p.x = mix(x, -1.5, k); q.copy(l.p).setY(1.2); return k >= 1; }; F.son('metal_force', l.p, { v: 1, portee: 50 }); F.secousse(l.p, .5); A.bras(2, null); A.C.penche(25); A.regarde(l.repere.position); yield 1.3; A.C.penche(0); }
      // 53 : ceux qui peuvent courir courent
      H.departs(); yield* H.quand(54); A.regarde(null); H.tourne = null; H.dis('A05', A.tete, 5); A.jouer((function* () { yield* A.va([[-3.1, -32.95], [-3.1, -34.8], [SCENE.x, SCENE.z]], 3.6); A.ry = SCENE.ry; A.C.pose('compte'); })(), 'marche'); yield* H.quand(57.6); H.dis('A06', A.tete, 5); yield* H.quand(60); yield () => !F.X.occupe || H.t > 62; H.finit();
    })(), 'attaque');
  }
  finit() { const F = this.F, A = F.alice; if (!this.on) return; this.stop(); F.D.fete(0); A.place(SCENE.x, SCENE.z, SCENE.ry); A.C.pose('compte'); A.regarde(null); if (F.figurants.E.some(g => g.etat !== 'cache' && !g.r && !g.vol)) F.figurants.fuit(); this.H.va('manche1'); }
  // un objet en cloche jusqu'à une cible
  *vole(o, a, b, d, h) { let t = 0; yield dt => { t += dt; const k = lim(t / d), q = b(); o.position.lerpVectors(a, q, k).y += h * Math.sin(k * PI) * .5; o.rotation.set(k * 8, k * 3, 0); return k >= 1; }; }
  lache() { const F = this.F, o = this.bras, p = o.position.clone(); F.anime(.45, k => { o.position.set(p.x + .3 * k, mix(p.y, .05, k * k), p.z + .2 * k); o.rotation.set(1.5 * k, k * 2, 1.4 * k); if (k >= 1) F.son('corps_tombe', o.position, { v: .3, r: 1.6, portee: 20 }); }); }
  // elle balance Usayuko une fois à gauche, une fois à droite, puis le lance contre la scène
  *saisit(u) {
    const F = this.F, A = F.alice, L = F.allies, q = this.main0 ||= new V(), b = u.p.clone(), c = u.c; u.r = null; A.bras(0, q); q.copy(b).setY(1.1); yield .28; this.dis('E15', undefined, 6); F.son('usayuko_gemit', b, { v: 1, portee: 40 }); c.humeur('terreur'); c.geste('porte', { boucle: true, fondu: .1 }); let t = 0; u.fantome = true; const n = { x: Math.cos(A.ry), z: -Math.sin(A.ry) };
    yield dt => { t += dt; const k = t / 1.5, m = Math.sin(k * 2 * PI) * 1.5, y = .8 * lim(t / .2); c.p.set(b.x + n.x * m, y + .2 * Math.abs(m), b.z + n.z * m); q.copy(c.p); q.y += 1.05; if (k > .24 && !this.b1) { this.b1 = 1; F.son('corps_tombe', c.p, { v: .7, portee: 40 }); } return k >= 1; }; this.b1 = 0; A.bras(0, null); const a = c.p.clone(), f = new V(-1.45, 0, -38.9); t = 0; yield dt => { t += dt; const k = lim(t / .34); c.p.lerpVectors(a, f, k).y = mix(a.y, .55, k); c.ry += dt * 9; return k >= 1; }; F.son('bois_craque', f, { v: 1.2, portee: 60 }); F.son('corps_tombe', f, { v: 1, portee: 60 }); F.secousse(f, .8); c.stop('porte', .1); u.fantome = false; u.tenu = false; L.change(u, 'blesse'); L.met(u, -1.2, -38.9, PI / 2); L.habille(u);
  }
  // Simon entraîne Lysia jusqu'à la salle de classe, puis file aux coulisses. Frigy court aux toilettes. On peut les suivre.
  departs() {
    const F = this.F, L = F.allies, s = L.de('simon'), l = L.de('lysia'), y = L.de('frigy'), H = this; this.dis('S05', s.repere.position, 3); s.c.allure = 'peur'; l.c.allure = 'zombi'; y.c.allure = 'peur'; for (const a of [s, y]) a.c.humeur('terreur');
    F.fils.lance((function* () { yield* L.va('simon', l.p.x + .5, l.p.z + .5, 4.6, { max: 4 }); L.mene('simon', -22, -16, 2.75, () => { }, { refait: 1 }); yield .35; let ok = false; L.mene('lysia', -23, -16.4, 2.7, () => { ok = true; }); let t = 0; yield dt => { t += dt; return ok || t > 45; }; l.tenu = false; L.change(l, 'fige'); if (!ok && F.e.etape !== 'princesse' && hyp(F.joueur.p, l.p) > 8) L.met(l, -23, -16.4, PI / 2); F.histoire.arrive('lysia'); yield 1.2; s.tenu = false; L.mene('simon', -10, -44.4, 3.1, a => { a.c.ry = PI / 2; }); })(), 'simon et lysia');
    L.mene('frigy', -16, -7.5, 3.1, a => { a.tenu = false; L.change(a, 'cache'); L.met(a, -16, -7.5, PI); });
  }
  // ── chaque image, tant que cela dure
  contact(dt) {
    const F = this.F, A = F.alice, J = F.joueur, D = F.D; if (!this.on) return; if (this.cogne && (this.coT = (this.coT || 0) - dt) < 0) { this.coT = .75; const p = D.portes.get('secours'); for (const q of [p, p.autre]) q?.remue(1); D.chaine.secoue(.8); F.son('secours_coups', p.milieu().setY(1.1), { v: .9, portee: 50 }); F.son('chaine_tire', p.milieu(), { v: .5, portee: 40 }); }
    if (this.dos) { const a = Math.atan2(A.p.x - J.p.x, A.p.z - J.p.z); this.versAngle(A, a, dt); } else if (this.tourne) this.versAngle(A, vers(A.p, this.tourne), dt); else if (this.aLaMain) this.versAngle(A, vers(A.p, J.p), dt);
    if (this.tient) { const h = this.w.set(F.D.drapO.position.x, 2.05 + F.D.drapO.position.y, F.D.drapO.position.z); A.C.main('D', this.hD ||= new V()); this.hD.copy(h); } else if (this.hD) { A.C.main('D', null); this.hD = null; }
    if (this.aLaMain) { const p = A.C.gueule(), o = this.bras; o.position.set(p.x + Math.sin(A.ry) * .17, p.y - .06, p.z + Math.cos(A.ry) * .17); o.rotation.set(0, A.ry, 1.45 + .05 * Math.sin(F.t * 23)); }
    // se jeter sur elle : une griffe à plat sur le front. Pendant la mise à mort, elle le jette au sol.
    if (!A.C.visible || F.zone !== 'gym' || J.cache) return; const d = hyp(J.p, A.p), dir = { x: J.p.x - A.p.x, z: J.p.z - A.p.z }; if (d < 1.25 && F.t > this.recule && this.t > 5) { this.recule = F.t + 2.5; const q = this.main3 ||= new V(); q.copy(F.cam.position); A.bras(0, q); F.fils.lance((function* () { yield .5; A.bras(0, null); })(), 'griffe front'); if (this.t > 18 && this.t < 27) { F.blesse('attaque', dir, 2) || F.repousse(dir, 2); F.son('chair_courte', J.p, { v: .5 }); } else { F.repousse(dir, 2); F.son('tissu_frotte', J.p, { v: .8 }); } F.secousse(J.p, .7); F.journal('elle l’écarte', { t: +this.t.toFixed(1) }); }
  }
  versAngle(A, a, dt) { let d = (a - A.ry) % (2 * PI); if (d > PI) d -= 2 * PI; if (d < -PI) d += 2 * PI; A.ry += d * (1 - Math.exp(-dt * 7)); }
  flashe() { const F = this.F, A = F.alice; if (this.t < 5 || this.t > 58) return; this.pause = 1.5; A.colere(F.cadences.colere.flash[0], 'flash pendant l’attaque'); const v = F.t; A.regarde(() => this.w.copy(F.cam.position)); F.fils.lance((function* () { yield 1.5; if (F.t - v < 3) A.regarde(null); })(), 'flash attaque'); F.journal('elle se fige', { t: +this.t.toFixed(1) }); }
}
