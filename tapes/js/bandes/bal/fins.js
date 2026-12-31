// ÉTAPE 12, L'ÉGALE : Fen entre, Alice l'attend. Même force, mêmes blessures : aucune des deux ne peut finir. C'est le sol qui cède.
// Une horloge (this.t) : 0 à 18 s les échanges, 18 à 25 s front contre front, 25 à 40 s l'écroulement. Sortir ne la coupe pas. Prendre la chaîne à cinq la suspend.
// Fins : 'ecole' (Plus personne) et 'porte' (Devant la porte). F.histoire.duel : lance(reprise) ramasse() stop() maj(dt)
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { choisitNote, sortisAvec, ressortis, restes } from './textes.js';
import { NOMS } from './allies.js';
import { lim, mix, doux } from './danse.js';
const V = THREE.Vector3, PI = Math.PI, hyp = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), $ = (x, y, z) => new V(x, y, z), vers = (a, b) => Math.atan2(b.x - a.x, b.z - a.z);
const SEUIL = { x: .4, z: -49.2 }, DUEL = { x: 1.5, z: -41.4 }, ECHANGES = 18, FRONT = 25, FIN = 40, PORTE_A = { x: -16.9, z: -49.2 }, N = 150;

const VSM = 'out vec3 n; void main(){ mat4 m = modelMatrix * instanceMatrix; n = mat3(m) * normal; gl_Position = projectionMatrix * viewMatrix * m * vec4(position, 1.); }', FSM = 'precision highp float; in vec3 n; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; void main(){ vec3 N = normalize(n + vec3(0., 1e-5, 0.)); float h = .5 + .5 * N.y, e = pow(max(dot(N, normalize(vec3(.3, .8, .5))), 0.), 8.); s = vec4(vec3(.050, .052, .060) * (.25 + h) + vec3(.10, .09, .07) * e, 1.); sn = vec4(N * .5 + .5, 1.); }';

export class Duel {
  static SONS = ['duel_choc', 'fen_bond', 'fen_grogne', 'secours_ouvre', 'pic_sort', 'pic_casse', 'bois_craque', 'metal_force', 'lame_bois', 'drap_dechire', 'chair_courte', 'chaine_tire', 'chaine_tombe', 'traine_metal', 'porte_claque', 'porte_coup', 'alice_vraie', 'alice_griffe_traine', 'ecole_tombe', 'vitre_brise', 'corps_tombe', 'toc_porte', 'marche_grince', 'ramasse', 'vent_toit', 'silence_alice'];
  constructor(F, H) { this.F = F; this.H = H; this.on = false; this.t = 0; this.w = new V(); this.a = new V(); this.f = new V(); }
  monte() {
    const F = this.F, m = papier();
    // le parquet soulevé en vague, là où elle lui enfonce la tête
    { const f = new Forme(); for (let i = 0; i < 26; i++) { const a = i / 26 * 2 * PI + .1 * Math.sin(i * 5), r = .75 + .55 * ((i * 7) % 5) / 5, l = .5 + .35 * ((i * 3) % 4) / 4, x = Math.cos(a) * r, z = Math.sin(a) * r; f.la([x, .10 + .07 * (i % 3), z], [-(28 + (i * 11) % 34) * Math.sin(a), (i % 2 ? 4 : -7), (28 + (i * 13) % 30) * Math.cos(a)], q => q.boite([0, 0, 0], [l, .03, .11], 'bois', ['#a8743f', '#8f5f33', '#b98a5c'][i % 3], { b: .004 })); } f.cyl([0, .004, 0], [0, .010, 0], .95, .8, 'uni', '#1a0f0a', { n: 18 }); this.vague = f.mesh(m); this.vague.visible = false; F.scene.add(this.vague); }
    // le pic qu'Alice lui plante dans l'épaule
    { const f = new Forme(); f.cyl([0, 0, -.55], [0, .02, .45], .045, .002, 'uni', '#0d0b13', { n: 7 }); f.cyl([0, 0, -.55], [.01, -.02, -.75], .045, .03, 'uni', '#15111d', { n: 7 }); this.pic = f.mesh(m); this.pic.visible = false; this.pic.userData.sansOmbre = true; F.scene.add(this.pic); }
    // la chaîne tendue : une seule géométrie, cent cinquante maillons
    { const g = new THREE.TorusGeometry(.034, .0095, 5, 8); g.scale(1.45, 1, 1); const L = this.lien = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VSM, fragmentShader: FSM }), N); L.frustumCulled = false; L.count = 0; L.visible = false; L.userData.sansOmbre = true; F.scene.add(L); this.o3 = new THREE.Object3D(); }
    // leurs ombres géantes, au plafond : on les voit du dehors, par les fenêtres hautes
    { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#000'; x.filter = 'blur(2px)'; const P = L => { x.beginPath(); L.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.fill(); }; P([[40, 250], [52, 160], [40, 120], [58, 84], [84, 66], [122, 74], [126, 92], [102, 104], [98, 150], [112, 250]]); for (let i = 0; i < 7; i++) P([[46 + i * 4, 90 + i * 14], [8 + i * 3, 62 + i * 22], [48 + i * 4, 104 + i * 14]]); P([[216, 250], [206, 160], [214, 120], [196, 84], [170, 66], [132, 74], [128, 92], [154, 104], [158, 150], [142, 250]]); P([[178, 74], [184, 34], [194, 78]]); P([[196, 84], [214, 50], [208, 98]]); P([[206, 130], [250, 60], [214, 150]]); P([[60, 76], [66, 40], [78, 68]]); const t = new THREE.CanvasTexture(c), M = this.omM = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { t: { value: t }, k: { value: 0 } }, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: 'out vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'precision highp float; in vec2 u; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform sampler2D t; uniform float k; void main(){ float a = texture(t, u).a * k; if (a < .01) discard; s = vec4(vec3(.004, .003, .006), a); sn = vec4(0.); }' }); this.ombre = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), M); this.ombre.rotation.x = PI / 2; this.ombre.position.set(3, 6.72, -44.5); this.ombre.visible = false; this.ombre.userData.sansOmbre = true; F.scene.add(this.ombre); }
    // le bandage, pris dans un buisson
    { const f = new Forme(), v = '#2f4a2c'; for (let i = 0; i < 18; i++) { const a = i * 2.4, r = .10 + .22 * ((i * 5) % 7) / 7; f.boule([Math.cos(a) * r, .16 + .20 * ((i * 3) % 5) / 5, Math.sin(a) * r], [.13, .11, .13], 'tissu', i % 2 ? v : '#263d25', { n: 6 }); } f.tube([[-.22, .36, .26], [-.08, .42, .30], [.05, .35, .34], [.16, .40, .28], [.24, .22, .32], [.21, .05, .36]], .016, 'tissu', '#efece4', { n: 5 }); this.buisson = f.mesh(m); this.buisson.position.set(1.95, 0, -52.6); this.buisson.visible = false; F.scene.add(this.buisson); }
    // une fois dehors et le cadre tombé, on ne rentre plus
    F.solide({ p: $(SEUIL.x, 0, SEUIL.z - .1), r: 1.15, si: () => this.bouche }); this.cible();
  }
  libere() { this.stop(); this.lien.geometry.dispose(); this.lien.material.dispose(); this.omM.uniforms.t.value.dispose(); this.omM.dispose(); }
  stop() { const F = this.F; this.on = false; F.noMort = false; this.fige = false; this.bouche = false; this.tire = 0; this.lie = null; if (this.vague) for (const o of [this.vague, this.pic, this.lien, this.ombre, this.buisson]) o.visible = false; if (this.vueM) { F.vue = null; this.vueM = false; } this.fini = false; this.chute = this.partis = this.front = this.lame = this.traine = this.pret = this.frigyDonne = this.muet = false; this.donne = this.tireurs = this.tourneA = this.tourneF = this.picP = null; this.tireL = 0; F.commandes(true, true, 'fin'); F.commandes(true, true, 'pousse'); }
  dis(id, o) { return this.F.X.seul(id, { ...this.H.bouche(id), attente: 6, prio: 3, ...o }); }
  geste(n, o) { const A = this.F.alice; A.jouer(A.C.geste(n, o), 'geste'); }
  *quand(s) { yield () => this.t >= s; }
  choc(p, v = 1) { const F = this.F; F.son('duel_choc', p, { v, portee: 70 }); F.secousse(p, 1.1 * v); }

  // ceux qui étaient au refuge quand elle a hurlé
  get quatre() { return ['usayuko', 'lysia', 'frigy'].every(n => (this.F.e.faits.sauves || []).includes(n)); }
  simonLa() { const F = this.F, s = F.allies.de('simon'); return s.etat === 'porte' || s.etat === 'sorti' || hyp(s.p, SEUIL) < 6.5 && s.p.z > -60; }
  tous() { return this.quatre && this.simonLa(); }

  lance(reprise) {
    const F = this.F, H = this, A = F.alice, D = F.D, S = F.allies, fen = F.fen, c = fen.tiens(); this.stop(); this.on = true; this.t = 0; this.arrives = false; this.frigyDonne = false; this.sortis = []; F.noMort = true; F.D.lampions($(3, 0, -42), 14); F.pics.mur(-44, false); 
    // Alice : là où elle est, sauf si on ne peut pas y croire
    A.scene('duel'); A.C.palier(3, true); A.C.cle = false; A.C.montre(true); const loin = reprise || F.espace.piece(A.p.x, A.p.z, 0) !== 'gym' && !(A.p.x > -7.5 && A.p.z < -45); if (loin) { D.murCoulisses(1); A.place(-4.4, -46.9, PI / 2); } A.C.allure('galop');
    const p = D.portes.get('secours'); for (const q of [p, p.autre]) if (q) { q.verrou = null; q.calee = null; q.ouvre?.(5, q.max); } F.son('secours_ouvre', $(.4, 1.2, -49.2), { v: 1.2, portee: 50 }); if (D.chaine.etat === 'porte') D.chaine.pose('sol', { x: .62, y: 0, z: -48.45 });
    c.place(.4, -51.0, 0, 0); c.humeur('serre'); c.allure = 'normal'; fen.forme(0, 0); fen.poseR = 1; fen.lutte = false; fen.herisse = 0;
    S.fuite(); this.f0 = c.p; F.fils.lance(this.combat(A, fen, c), 'duel'); F.fils.lance(this.refuge(), 'duel refuge');
  }
  // glisse un corps de a vers b
  *glisse(o, b, d, saut = 0, y1 = b.y ?? 0) { const a = o.clone(); let t = 0; yield dt => { t += dt; const k = lim(t / d), e = doux(k); o.set(mix(a.x, b.x, e), mix(a.y, y1, e) + saut * Math.sin(k * PI), mix(a.z, b.z, e)); return k >= 1; }; }
  *combat(A, fen, c) {
    const F = this.F, H = this, J = F.joueur, D = F.D, C = DUEL;
    // elle nous regarde une seconde. Tout va bien ? Puis elle passe devant.
    c.regard = F.cam.position; F.fils.lance(this.glisse(c.p, { x: .75, z: -47.3 }, 1.0), 'fen entre'); c.vit = 3; if (J.p.z < -46 && hyp(J.p, { x: .75, z: -47.3 }) < 1.2) F.repousse({ x: -1, z: .3 }, 1); yield 1.0; c.vit = 0; c.ry = vers(c.p, J.p); F.regardeVers($(.75, 1.5, -47.3), .8, 3); c.humeur('peur'); yield .9; c.humeur('colere'); F.regardeVers($(C.x, 1.6, C.z), 1, 2); c.regard = null;
    A.jouer(H.glisse(A.p, { x: C.x - 1.5, z: C.z + .2 }, 1.3, .5), 'duel va'); H.tourneA = c.p; H.dis('A33', { p: A.tete, portee: 60, prio: 6 }); yield .5; c.ry = vers(c.p, A.p); fen.herisse = 1; F.son('fen_grogne', c.p, { v: 1, portee: 50 }); yield .5; fen.forme(1, 1); c.humeur('rage'); H.tourneF = A.p; yield .5;
    // 1 : la tête dans le parquet
    F.son('fen_bond', c.p, { v: 1.2, portee: 50 }); yield* H.glisse(c.p, { x: C.x - .35, z: C.z }, .5, 1.5); const t0 = H.a.set(A.p.x, .25, A.p.z).clone(); fen.main('G', H.pg = $(A.p.x, .3, A.p.z), 9); A.C.pose('ecrasee', 0, 14); c.geste('frappe3', { fondu: .05, masque: 'haut' }); yield .16; H.vague.position.set(A.p.x + .3, 0, A.p.z); H.vague.visible = true; F.anime(.25, k => H.vague.scale.set(1, .1 + .9 * k, 1)); H.choc(t0, 1.2); F.son('bois_craque', t0, { v: 1.2, portee: 60 }); D.eclats?.(t0, { x: 0, z: 1 }); F.D.issues(0); F.pics.mur(-44, false); F.figurants.delivre(); F.journal('duel : premier choc'); yield 1.3;
    // 2 : un pic dans l'épaule
    yield* H.quand(6.4); fen.main('G', null); A.C.pose('debout', 0, 10); F.son('pic_sort', c.p, { v: 1, portee: 50 }); H.picP = 'epaule'; H.pic.visible = true; H.choc(c.p, .6); c.humeur('mal'); c.geste('sursaut', { fondu: .04 }); F.son('chair_courte', c.p, { v: .8, portee: 40 }); yield* H.glisse(c.p, { x: C.x + .55, z: C.z - .2 }, .35); yield .9; c.humeur('rage'); H.picP = 'tombe'; F.son('pic_casse', c.p, { v: 1.1, portee: 50 }); yield .5;
    // 3 : la lame la traverse. Elle se referme dessus, et la garde.
    yield* H.quand(9); yield* H.glisse(c.p, { x: C.x + .05, z: C.z }, .22); fen.main('D', H.pd = $(0, 1.4, 0), 12); H.lame = true; yield .12; F.son('lame_bois', A.p, { v: 1, portee: 50 }); F.son('drap_dechire', A.p, { v: 1, portee: 50 }); H.choc(A.p, .8); A.C.sang?.(1); H.geste('tressaille'); yield .8; F.son('alice_vraie', A.tete, { v: .8, portee: 60 }); H.tireL = 1; for (let i = 0; i < 4; i++) { F.son('metal_force', c.p, { v: .7, portee: 40 }); F.secousse(c.p, .35); yield .62; } H.tireL = 0; H.lame = false; fen.main('D', null); F.son('metal_lache', c.p, { v: 1, portee: 50 }); A.jouer(H.glisse(A.p, { x: C.x - 1.9, z: C.z + .5 }, .35), 'duel va'); yield* H.glisse(c.p, { x: C.x + 1.2, z: C.z - .3 }, .35);
    // 4 : coup pour coup, jusqu'à la gorge
    for (let i = 0; H.t < 16.2; i++) { const elle = i % 2, m = $(C.x - .3 + .5 * Math.sin(i * 2.1), 0, C.z + .4 * Math.cos(i * 3)); if (elle) { A.jouer(A.C.griffe(() => H.f.copy(c.p).setY(1.3), .22), 'duel griffe'); F.son('alice_griffe_traine', A.p, { v: 1, portee: 50 }); yield .32; } else { c.geste(['frappe1', 'frappe2', 'frappe3'][i % 3], { fondu: .05, vitesse: 1.3, masque: 'haut' }); yield .24; } H.choc(m.clone().setY(1.4), .7); const q = elle ? c : A, r = elle ? 1 : -1; if (elle) yield* H.glisse(c.p, { x: C.x + .9 + .3 * (i % 3), z: C.z - .4 + .3 * (i % 4) }, .22); else yield* H.glisse(q.p, { x: C.x - 1.8 + .2 * (i % 3), z: C.z + .4 - .3 * (i % 3) }, .22); yield .34; if (elle) c.humeur('mal'); else c.humeur('rage'); if (r > 0 && i % 3 === 1) c.geste('pied', { fondu: .05 }); }
    // 5 : une griffe sur chaque gorge, front contre front. Ni l'une ni l'autre ne peut finir.
    yield* H.quand(16.4); A.jouer(H.glisse(A.p, { x: C.x - 1.05, z: C.z + .05 }, .5), 'duel va'); yield* H.glisse(c.p, { x: C.x + .42, z: C.z }, .5); H.front = true; A.C.pose('front', 0, 5); H.choc($(C.x, 1.6, C.z), 1.1); fen.main('G', H.pg = $(0, 1.6, 0), 8); A.C.main('G', () => H.f.copy(c.p).setY(c.p.y + 1.62)); c.humeur('serre'); F.journal('duel : front contre front', { t: +H.t.toFixed(1) });
    yield* H.quand(22); F.son('bois_craque', $(C.x, .2, C.z), { v: 1, portee: 70 }); F.secousse(J.p, .4); yield* H.quand(24); F.son('bois_craque', $(4, 6, -42), { v: 1.3, r: .8, portee: 80 }); F.secousse(J.p, .8); yield* H.quand(FRONT); if (H.fige) return; H.ecroulement();
  }
  // ceux du refuge entrent par la porte est, six secondes après Fen, et passent près de nous
  *refuge() {
    const F = this.F, S = F.allies, H = this, L = ['frigy', 'lysia', 'usayuko'].filter(n => ['refuge', 'libre', 'pose'].includes(S.de(n).etat) && (F.e.faits.sauves || []).includes(n)); if (!L.length) { yield* this.quand(12); return; } const PL = { frigy: [1.35, -48.2], lysia: [1.9, -47.3], usayuko: [2.5, -48.1] };
    yield* this.quand(6); F.ouvrePorte('gym_e', 'allie', 3); let n = 0; for (const [i, q] of L.entries()) { const a = S.de(q); S.tiens(q); if (a.lit) { a.lit.pris = null; a.lit = null; } if (F.espace.piece(a.p.x, a.p.z, 0) !== 'gym' && !(hyp(a.p, { x: 12, z: -31.2 }) < 3)) S.met(a, 12 + (i - 1) * .7, -30.6, PI, 0); a.fuit = false; a.c.allure = q === 'usayuko' ? 'blesse' : q === 'lysia' ? 'zombi' : 'peur'; a.c.humeur('peur'); S.mene(q, ...PL[q], 2.9, b => { n++; b.c.ry = PI; b.c.regard = null; }, { max: 14 }); }
    F.journal('ceux du refuge entrent', { qui: L }); yield dt => n >= L.length || H.t > 12.5 || H.fige; this.arrives = true;
    // la chaîne est restée par terre : Frigy la ramasse et la tend
    yield () => H.t >= 12; if (H.on && !H.fige && H.tous() && F.D.chaine.etat === 'sol' && !H.tire) { const y = S.de('frigy'), q = F.D.chaine.p; S.mene('frigy', q.x + .55, q.z + .35, 2.6); yield 1.1; y.c.ry = vers(y.p, F.joueur.p); y.c.geste('ramasse', { fondu: .15 }); yield .7; if (F.D.chaine.etat === 'sol') { F.D.chaine.pose('main'); H.frigyDonne = true; H.donne = y; y.c.geste('main_tendue', { fondu: .2, tenir: true, masque: 'haut' }); y.c.regard = F.cam.position; F.son('chaine_tire', y.p, { v: .8, portee: 24 }); H.H.but('chaine'); yield* H.dis('Y20'); } }
    yield () => H.t >= FRONT - 7 || H.fige; if (!H.fige) H.dehors();
  }
  // ils sortent par la même porte que nous, dans l'herbe
  dehors() { if (this.partis) return; this.partis = true; const F = this.F, L = ['usayuko', 'lysia', 'frigy'].filter(n => (F.e.faits.sauves || []).includes(n) && F.allies.de(n).etat !== 'sorti'); if (this.donne) this.donne.c.stop('main_tendue', .2); if (L.length) F.fils.lance(F.allies.sort(L), 'duel sort'); }

  // ── la chaîne
  ramasse() {
    const F = this.F, H = this; if (!this.on || this.fige || this.t >= FRONT) return; F.bras.geste('prend', { p: F.D.chaine.p }); F.son('chaine_tire', F.D.chaine.p, { v: 1, portee: 40 });
    if (!this.tous()) { this.seul = true; F.D.chaine.pose('main'); F.fils.lance((function* () { yield .5; H.but0(); H.lie = 'file'; H.tT = 0; F.son('chaine_tire', { v: 1 }); F.secousse(F.joueur.p, .6); yield* H.dis('E60'); yield .6; H.lie = null; H.lien.visible = false; F.D.chaine.pose('sol', { x: 1.2, y: 0, z: -45.6 }); })(), 'chaine seul'); return; }
    if (this.donne) this.donne.c.stop('main_tendue', .2); this.frigyDonne = false; F.D.chaine.pose('main'); F.e.objets.chaine = true; this.fige = true; this.tire = 0; F.journal('la chaîne, à cinq', { t: +this.t.toFixed(1) }); H.H.but('chaine');
    F.fils.lance(this.acinq(), 'duel chaine');
  }
  but0() { this.H.but('sors'); }
  *acinq() {
    const F = this.F, H = this, S = F.allies, A = F.alice, fen = F.fen, c = fen.c, J = F.joueur, s = S.de('simon'); if (s.etat === 'porte') F.porter.lache('chaine'); if (!H.arrives) { H.t = Math.max(H.t, 6.1); yield dt => H.arrives || H.t > 60; }
    // le combat se fige, front contre front
    if (!H.front) { F.fils.stop?.('duel'); for (const q of 'GD') fen.main(q, null); H.lame = false; H.tireL = 0; H.pic.visible = false; H.picP = null; fen.forme(1, 1); H.tourneA = c.p; H.tourneF = A.p; A.jouer(H.glisse(A.p, { x: DUEL.x - 1.05, z: DUEL.z + .05 }, .6), 'duel va'); yield* H.glisse(c.p, { x: DUEL.x + .42, z: DUEL.z }, .6); H.front = true; A.C.pose('front', 0, 5); fen.main('G', H.pg = $(0, 1.6, 0), 8); A.C.main('G', () => H.f.copy(c.p).setY(c.p.y + 1.62)); H.choc($(DUEL.x, 1.6, DUEL.z), 1); }
    // chacun prend sa place le long de la chaîne, derrière nous
    H.lie = 'tend'; H.lT = 0; const P = { usayuko: [1.65, -46.7], frigy: [.30, -47.9], lysia: [1.75, -48.4] }; for (const n in P) { S.tiens(n); S.de(n).fuit = false; S.mene(n, ...P[n], 2.4, b => { b.c.ry = vers(b.p, DUEL); b.c.geste('tient', { boucle: true, fondu: .2 }); b.c.humeur('serre'); }, { max: 4 }); } H.tireurs = Object.keys(P); yield* H.dis('E61'); H.pret = true; H.H.but('chaine');
    F.fils.lance((function* () { yield* H.dis('L20'); yield* H.dis('U20'); })(), 'duel voix'); let t = 0; yield dt => { t += dt; return H.tire >= 1; }; H.pret = false; H.H.but('');
    // elle serre, et tient. Elle ne prend qu'Alice.
    H.lie = 'serre'; H.choc(A.p, 1); F.son('alice_vraie', A.tete, { v: 1, portee: 70 }); A.C.pose('ecrasee', 0, 6); F.commandes(false, true, 'fin'); F.regardeVers($(DUEL.x - .3, 1.3, DUEL.z), 3, 3); yield .7; fen.main('G', null); A.C.main('G', null); yield* H.dis('E62'); fen.sig = null; H.front = false; c.humeur('serre'); yield* fen.oui(false);
    // Fen la traîne jusqu'à sa chambre
    H.traine = true; H.tourneF = null; F.son('traine_metal', A.p, { v: 1.1, portee: 60 }); F.ouvrePorte('gym', 'allie', 3); c.ry = 0; c.allure = 'normal'; const v = 1.7; t = 0; yield dt => { t += dt; c.p.z += v * dt; c.vit = v; c.ry = Math.PI * 0; A.p.x += (c.p.x - A.p.x) * dt; A.p.z = Math.max(A.p.z, c.p.z - 1.7); if (t > 2.2) F.noir = lim((t - 2.2) / 1.2); return t > 3.6; }; F.i.noir = F.noir = 1; yield .6; F.son('traine_metal', { v: .5 }); yield 1.1; F.son('porte_claque', { v: 1.2 }); F.son('chaine_tire', { v: .7 }); yield 1.6; yield* H.matin();
  }
  // le matin, devant la porte
  *matin() {
    const F = this.F, H = this, A = F.alice, fen = F.fen, c = fen.c, D = F.D, W = $(PORTE_A.x, 1.0, PORTE_A.z); H.on = false; H.lie = null; H.lien.visible = false; H.traine = false; H.tourneA = H.tourneF = null; A.C.montre(false); for (const id of ['alice', 'couloir_alice']) { const p = D.portes.get(id); for (const q of [p, p.autre]) if (q) { q.a = q.cible = 0; q.pose(); } } F.expoL = 3; F.nuit = 0; D.fete(0); D.lampions(PORTE_A, 5); fen.forme(0, 1); fen.herisse = 0; fen.bas = 0; c.vit = 0; c.place(PORTE_A.x, PORTE_A.z + .42, 0, 0); { const o = H.H.attaque.chaise; o.position.set(PORTE_A.x, 0, PORTE_A.z + .36); o.rotation.set(0, 0, 0); o.scale.y = 1.17; o.visible = true; } c.humeur('fatigue'); c.geste('assis', { boucle: true, fondu: .01 }); c.regard = null; H.lameG = true; fen.main('D', H.pd = $(PORTE_A.x + .28, .52, PORTE_A.z + 1.0), 6);
    H.lie = 'porte'; H.vueM = true; let t = 0; F.vue = (cam, dt) => { t += dt; const k = doux(t / 16); cam.position.set(PORTE_A.x + .25 - .1 * k, mix(1.42, 1.28, k) + .006 * Math.sin(t * 1.3), PORTE_A.z + mix(4.6, 3.3, k)); cam.lookAt(PORTE_A.x + .02, .82, PORTE_A.z); }; F.son('vent_toit', { v: .3 }); F.noir = 0; yield 2.6; yield* F.X.seul('E63', { prio: 5 }); yield .8; yield* F.X.seul('E64', { prio: 5 }); yield .3; fen.sig = { t: 0, n: 2, type: 'oui' }; yield .3; for (let i = 0; i < 2; i++) { F.son('marche_grince', c.p, { v: .6 }); F.son('toc_porte', c.p, { v: .5, r: .8, portee: 20 }); yield .34; } yield 1.6;
    // un seul souffle derrière. Une griffe racle le bas de la porte. Sans se retourner, un coup de coude.
    F.son('alice_griffe_traine', W, { v: .5, portee: 14 }); yield 1.5; fen.main('G', $(PORTE_A.x - .34, .75, PORTE_A.z + .12), 14); yield .16; F.son('porte_coup', W, { v: .8, portee: 20 }); D.portes.get('alice').remue?.(.6); yield .4; fen.main('G', null); F.son('silence_alice', { v: .3 }); yield 3.2; yield* H.cartons('porte');
  }

  // ── 25 s : le sol cède
  ecroulement() {
    const F = this.F, H = this, J = F.joueur, D = F.D; if (this.chute) return; this.chute = true; F.journal('l’école s’écroule', { dehors: J.p.z < -49.5 }); this.dehors(); H.H.but(J.p.z < -49.7 ? '' : 'sors', true); F.son('ecole_tombe', $(5, 4, -41), { v: 1.1, portee: 90 });
    F.fils.lance((function* () { yield dt => { D.ecroule(lim((H.t - FRONT) / 15)); return H.t >= FIN; }; })(), 'duel toit');
    F.fils.lance((function* () {
      yield 1.6; if (J.p.z > -49.6) yield* H.jette(); H.bouche = true; for (const n of ['usayuko', 'lysia', 'frigy', 'simon']) { const a = F.allies.de(n); if (a.etat === 'sorti') H.sortis.push(n); } H.H.but('');
      // on se retourne
      F.commandes(false, true, 'fin'); if (F.porter.qui) H.pose(); H.buisson.visible = true; const p0 = J.p.clone(), p1 = F.espace.piece(J.p.x, J.p.z, 0), b = J.p.z < -52.4 ? J.p.clone() : $(.4 + .4 * Math.sign(J.p.x - .4 || 1) * 0, 0, -55.6); F.fils.lance((function* () { let t = 0; yield dt => { t += dt; const k = doux(t / 2.4); if (J.p.z > -56.5) J.place?.(mix(p0.x, lim(b.x, -2, 3), k), mix(p0.z, Math.min(b.z, -55.6), k), J.lacet, J.tangage); if (t > 2.4) F.commandes(true, true, 'fin'); return t > 2.4; }; })(), 'duel recule'); F.regardeVers($(1.4, 2.2, -45), 12, 2.4); yield* H.quand(36.5);
      F.commandes(false, true, 'fin'); F.son('silence_alice', { v: .5 }); H.muet = true; F.peur.tais?.(3); F.regardeVers($(1.95, .55, -52.6), 5, 1.6); yield* H.quand(FIN + 1.2); F.i.accroc = 1; F.son('hp_coupe', { v: .5 }); F.noir = F.i.noir = 1; yield .8; F.i.accroc = 0; yield* H.cartons('ecole'); })(), 'duel dehors');
  }
  // une seule main, à plat dans le dos : dehors
  *jette() {
    const F = this.F, J = F.joueur, fen = F.fen, H = this; F.commandes(false, false, 'pousse'); F.journal('Fen le pousse dehors', { zone: F.zone }); if (F.zone !== 'gym' || J.cache) { F.i.noir = F.noir = 1; F.cachettes.sort(true); yield .7; J.place(.4, -47.4, PI); F.noir = 0; yield .15; } F.regardeVers($(.4, 1.4, -53), 2.2, 6); F.son('tissu_frotte', J.p, { v: 1 }); F.secousse(J.p, .8); H.main_ = true; const a = J.p.clone(), P = [a, a.z > -47 ? $(.4, 0, -46.8) : a.clone(), $(.4, 0, -50.2), $(.4, 0, -53.6)], d = hyp(P[0], P[1]); if (d > 5) { F.i.noir = 1; F.noir = 1; yield .35; J.place(.4, -47, PI); P[0].copy(P[1]); F.noir = 0; }
    for (let i = 0; i < 3; i++) { const l = hyp(P[i], P[i + 1]); if (l < .05) continue; let t = 0; const T = l / 6.5; yield dt => { t += dt; const k = lim(t / T); J.place(mix(P[i].x, P[i + 1].x, k), mix(P[i].z, P[i + 1].z, k), J.lacet, J.tangage); return k >= 1; }; } H.main_ = false; F.commandes(true, true, 'pousse');
  }
  pose() { const F = this.F, a = F.porter.qui; if (!a) return; F.porter.lache('dehors'); const b = F.allies.de(a), J = F.joueur; F.allies.met(b, J.p.x + .9, J.p.z + .3, 0); F.allies.change(b, 'sorti'); b.c.geste('a_terre', { boucle: true, fondu: .1 }); if (!this.sortis.includes(a)) this.sortis.push(a); }
  *cartons(id) {
    const F = this.F, T = F.TEXTES.CARTONS; if (this.fini) return; this.fini = true; F.i.noir = F.noir = 1; F.commandes(false, false, 'fin'); choisitNote(id); const N_ = ['usayuko', 'lysia', 'frigy', 'simon'].filter(n => this.sortis.includes(n)).map(n => NOMS[n]), r = F.figurants.restants; F.journal('fin', { id, avec: N_, eleves: r });
    try { for (const L of id === 'porte' ? T.cachee : T.fin) { if (L[0] === '{autres}' && !restes(N_.length)) continue; F.hud.carton(L.map(l => l.replace('{noms}', sortisAvec(N_)).replace('{autres}', restes(N_.length) || '').replace('{r}', ressortis(r)))); F.i.noir = F.noir = 1; yield 3; F.hud.carton(null); yield .35; } } finally { F.hud.carton(null); } F.dit('fin', { id });
  }

  // ── chaque image
  maj(dt) {
    const F = this.F, A = F.alice, fen = F.fen, c = fen.c, J = F.joueur.p; if (this.lie) this.majLien(dt); if (!this.on) return; F.noMort = true; if (!this.fige || !this.front) this.t += dt; if (F.mourant) return;
    if (this.tourneA) this.vire(A, vers(A.p, c.p), dt, 6); if (this.tourneF) this.vire(c, vers(c.p, A.p), dt, 9); if (!this.chuteSon && !this.fige) F.D.lampions(this.w.set(3, 0, -42), 14);
    // leurs corps se balancent, même force
    if (this.front) { const s = Math.sin(this.t * 2.1 + F.t * .9) * .10; A.p.x = DUEL.x - 1.05 + s; c.p.x = DUEL.x + .42 + s; this.pg?.set(A.p.x + .62, 1.55 + .03 * Math.sin(F.t * 17), A.p.z); if ((this.gr = (this.gr || 0) - dt) < 0) { this.gr = 1.3; F.son('metal_force', c.p, { v: .4, portee: 40 }); } }
    if (this.lame) { const q = this.tireL ? .16 * Math.sin(this.t * 6) : 0; this.pd.set(A.p.x + .35 + q, 1.35, A.p.z); c.p.x = DUEL.x + .05 + q * 1.3; }
    if (this.pic.visible) { const o = this.pic; if (this.picP === 'epaule') { c.perso.os.get('bras_G').getWorldPosition(o.position); o.rotation.set(-.35, c.ry + 2.7, 0); } else if (this.picP === 'tombe') { o.position.y -= dt * 3; o.rotation.z += dt * 6; if (o.position.y < .04) { o.position.y = .04; this.picP = 'sol'; } } }
    this.ombre.visible = this.t > 2 && !(this.chute && this.t > 33); this.omM.uniforms.k.value = .62 * lim((this.t - 2) / 2) * (this.chute ? 1 - lim((this.t - 30) / 3) : 1); this.ombre.scale.x = 1 + .10 * Math.sin(F.t * 2.3); this.ombre.rotation.z = .08 * Math.sin(F.t * 1.7);
    // se mettre entre elles : Fen l'écarte
    const m = this.w.set((A.p.x + c.p.x) / 2, 0, (A.p.z + c.p.z) / 2); if (hyp(m, J) < 1.5 && F.t > (this.ecT || 0) && F.zone === 'gym') { this.ecT = F.t + 1.6; F.repousse({ x: J.x - m.x, z: J.z - m.z || -1 }, 2.2); F.secousse(J, .6); F.son('tissu_frotte', J, { v: 1 }); F.journal('Fen l’écarte'); }
    // Simon amené dehors ou posé près de la sortie compte ; ceux du refuge sortent quand nous sortons
    const s = F.allies.de('simon'); if (J.z < -50.4 && F.zone !== 'gym') { if (F.porter.qui === 'simon' && J.z < -52) this.pose(); if (!this.fige && !this.partis && (this.arrives || this.t > 9)) this.dehors(); if (this.H.objectif === 'sors') this.H.but(''); } else if (this.t > 2.4 && !this.H.objectif && !this.fige && !this.chute) this.but0();
    if (['pose', 'blesse'].includes(s.etat) && s.p.z < -49.6) { F.allies.change(s, 'sorti'); s.c.geste('a_terre', { boucle: true, fondu: .1 }); if (!this.sortis.includes('simon')) this.sortis.push('simon'); }
    if (this.tireurs && this.pret && this.tire > 0) for (const n of this.tireurs) { const a = F.allies.de(n); a.c.p.z += Math.sin(F.t * 9 + n.length) * .0025; }
  }
  vire(o, a, dt, k) { let d = (a - o.ry) % (2 * PI); if (d > PI) d -= 2 * PI; if (d < -PI) d += 2 * PI; o.ry += d * (1 - Math.exp(-dt * k)); }

  // cibles : la chaîne tendue par Frigy, puis « Tirer »
  cible() {
    const F = this.F; if (this.rep) return; const o = this.rep = new THREE.Object3D(); F.scene.add(o); F.inter.ajoute({ obj: o, c: [0, 0, 0], h: [.45, .4, .45], portee: 3.2, marge: .2, titre: () => 'La chaîne', actif: () => { if (!this.on || F.porter.qui && !this.frigyDonne && !this.pret) return false; if (this.frigyDonne) { o.position.copy(this.donne.p).setY(1.0); o.updateMatrixWorld(true); return true; } if (this.pret) { F.cam.getWorldDirection(o.position).multiplyScalar(1.1).add(F.cam.position); o.updateMatrixWorld(true); return true; } return false; }, actions: () => this.frigyDonne ? [{ l: 'Prendre la chaîne', fait: () => this.ramasse() }] : [{ l: 'Tirer', maintien: F.V.tient.chaine * (1 - (this.tire || 0)), debut: () => { this.tB = this.tire || 0; F.bras.geste('prend'); F.son('chaine_tire', { v: 1 }); }, pendant: k => { this.tire = Math.min(.999, this.tB + (1 - this.tB) * k); if ((this.tiT = (this.tiT || 0) - 1 / 60) < 0) { this.tiT = .5; F.son('chaine_tire', F.alice.p, { v: 1, portee: 60 }); F.secousse(F.joueur.p, .25); } }, fait: () => { this.tire = 1; } }] });
  }
  // la chaîne : des mains au cou d'Alice, puis trois tours serrés ; au matin, en travers de la porte
  majLien(dt) {
    const F = this.F, A = F.alice, L = this.lien, o = this.o3; this.lT = (this.lT || 0) + dt; L.visible = true; let n = 0; const pose = (p, q, i) => { if (n >= N) return; o.position.copy(p); o.lookAt(q); o.rotateY(PI / 2); if (i % 2) o.rotateX(PI / 2); o.updateMatrix(); L.setMatrixAt(n++, o.matrix); }, p = this.la ||= new V(), q = this.lb ||= new V();
    if (this.lie === 'porte') { const T = k => q.set(PORTE_A.x + mix(-.62, .62, k), 1.52 - .20 * Math.sin(k * PI), PORTE_A.z + .09); for (let i = 0; i < 26; i++) { p.copy(T(i / 26)); pose(p, T((i + 1) / 26), i); } }
    else { const main = this.lc ||= new V(); main.set(.16, -.30, -.45).applyMatrix4(F.cam.matrixWorld); const but = this.ld ||= new V(); if (this.lie === 'file') { this.tT += dt; but.set(DUEL.x - .6, .1, DUEL.z - .6); main.y = mix(main.y, .05, lim(this.tT * 1.2)); } else but.set(A.p.x + .1, this.lie === 'serre' ? 1.0 : 1.25, A.p.z - .1); const k0 = this.lie === 'tend' ? lim(this.lT / 1.2) : 1, creux = this.lie === 'tend' ? mix(.9, .08, this.tire || 0) : .05, T = k => q.lerpVectors(main, but, k * k0).setY(Math.max(.03, mix(main.y, but.y, k * k0) - creux * Math.sin(k * PI))), l = Math.min(96, Math.ceil(main.distanceTo(but) * k0 / .078)); for (let i = 0; i < l; i++) { p.copy(T(i / l)); pose(p, T((i + 1) / l), i); }
      if (this.lie !== 'file' && k0 >= 1) { const r = this.lie === 'serre' ? .52 : mix(.95, .60, this.tire || 0), m = N - n, co = A.C.cou?.() || A.tete, y1 = Math.max(.75, co.y - .10), y0 = Math.max(.15, y1 - .9), cx = co.x, cz = co.z, C = i => { const a = i * .105 / r * .75 + A.ry; return q.set(mix(A.p.x, cx, i / m) + Math.cos(a) * r, mix(y0, y1, i / m), mix(A.p.z, cz, i / m) + Math.sin(a) * r); }; for (let i = 0; i < m; i++) { p.copy(C(i)); pose(p, C(i + 1), i); } } }
    L.count = n; L.instanceMatrix.needsUpdate = true;
  }
}
