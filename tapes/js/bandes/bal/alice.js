// Alice. « Quand la musique s'arrête, plus personne ne bouge. »
// La musique joue : elle valse, les yeux clos, d'une pièce à l'autre. La musique se tait : elle s'arrête net et regarde ce qui BOUGE.
// Vu : elle glisse vers sa proie, un peu moins vite qu'une course. Elle ne sait que ce qu'elle voit et entend ; le Bal (en bas) ne lui donne que des pièces.
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { Fils } from '../../noyau/fils.js';
import { Corps, POSES as COMMUNES, poseDe, lim, mix, am, doux, ang } from './danse.js';
const V = THREE.Vector3, PI = Math.PI, DEG = PI / 180, hyp = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);

// F.V.alice (valeurs.js) peut remplacer n'importe laquelle de ces valeurs
// ses griffes sont énormes : quatre poses à elle, pour qu'elles ne traversent ni la tête ni la robe ; « dessin » est la pose du dessin
const POSES = { ...COMMUNES,
  dessin: poseDe({ t: [0, 0, 0], h: [3, -4, 0] }, [[0, 0], [.19, -.98, .04], [.045, -.93, .36], [.03, -.97, .22], [.99, .045, .10], 0], [[0, 0], [.26, -.966, .02], [.40, .91, .14], [.40, .91, .14], [.91, -.40, .05], 0]),
  repos: poseDe({ t: [2, 0, 0], h: [4, 0, 0] }, [[2, 2], [.28, -.95, .06], [.16, -.94, .30], [.12, -.96, .24], [.9, .12, .40], .04], [[2, 2], [.28, -.95, .06], [.16, -.94, .30], [.12, -.96, .24], [.9, .12, .40], .04]),
  aveugle: poseDe({ y: -.04, z: -.05, b: [-8, 0, 3], c: [-10, 6, 5], t: [-8, 8, 6], h: [12, 14, 10] }, [[-2, 20], [.62, -.66, .42], [-.52, .62, .58], [-.86, .44, .24], [-.1, .5, .8], .06], [[-2, 24], [.58, -.62, .52], [-.48, .54, .69], [-.90, .32, .28], [-.1, .5, .8], .06]),
  penche: poseDe({ y: -.05, z: -.17, b: [22, 0, 0], c: [42, 0, 0], t: [58, 0, 0], h: [-18, 0, 0] }, [[6, -10], [.62, -.74, -.26], [.10, -.96, -.26], [.02, -.98, .1], [-.3, 0, .95], .12], [[6, -10], [.62, -.74, -.26], [.10, -.96, -.26], [.02, -.98, .1], [-.3, 0, .95], .12]),
  etreinte: poseDe({ b: [2, 0, 0], c: [5, -4, -2], t: [9, -8, -4], h: [16, -16, -26] }, [[-6, 34], [.50, -.40, .77], [-.52, .10, .85], [-.90, .12, .42], [.10, .90, .30], .10], [[-4, 34], [.50, -.56, .66], [-.48, -.06, .88], [-.88, .02, .46], [.10, .85, .40], .10]),
};
export const REGLES = {
  mesure: .50, danse: 1.05, glisse: 3.45, approche: 1.35, // durée d'un temps (s : la valse fait 1,5 s par mesure), vitesses (m/s) : la course du joueur est à 4,0
  seuil: .35, grace: .40, reperePres: .28, repereLoin: .65, oubli: .8, portee: 28, cone: 65, // vitesse à partir de laquelle on « bouge » ; temps mort après la coupure ; temps pour être repéré ; portée ; demi-angle de vue
  frole: .95, frole2: 1.15, senti: .55, // immobile ou en musique, on n'est repéré qu'à la toucher presque, et pas d'un coup
  ouieDanse: .35, prise: .92, fige: .75, perdu: 1.5, poursuiteMax: 26, cherche: 9, repos: 9, // attraper, temps d'arrêt avant de partir, poursuite perdue, durées
  silenceMax: 10, chant: [13, 19], silenceChant: 4.5, absence: [18, 28], menaceMin: 45, menaceMax: 100, vide: 34, taille: 1,
};
export const HISTOIRE = { glisse: 3.0, reperePres: .45, repereLoin: 1.0, grace: .6, perdu: 1.0, prise: .85 }; // mode « histoire »
// sons (res/sons.json). Un nom absent de la table se tait.
export const SONS = { fredonne: ['alice_fredonne'], cri: ['alice_cri'], robe: ['alice_robe'], repere: ['alice_vue'], glisse: ['alice_glisse'], craque: ['alice_craque'], attrape: ['alice_deux_notes'], vraie: ['alice_vraie'] };

// Elle seule garde ses couleurs : ses matériaux écrivent une normale de longueur 2 (toutes les autres font 1). La passe finale n'a qu'à lire cette longueur.
export function marque(perso) { for (const m of [perso.plein, perso.contour.material]) { if (m.userData.alice) continue; m.userData.alice = 1; m.fragmentShader = m.fragmentShader.replace(/sortieN = vec4\(normalize\((.+?)\), -distance/, 'sortieN = vec4(2. * normalize($1), -distance'); m.needsUpdate = true; } }
// son œil est rouge sombre sur le bandeau : la lueur du visage suit ici le rouge, pas le blanc
export function oeilRouge(perso) { const m = perso.plein; m.fragmentShader = m.fragmentShader.replace('smoothstep(.5, .85, min(f.r, min(f.g, f.b))) * uYeux', 'smoothstep(.20, .34, f.r - f.g) * uYeux').replace('oe * vec3(1., .97, .92)', 'oe * vec3(1., .20, .26)'); m.needsUpdate = true; }

// la cape et les manches suivent la direction du bras, pas sa torsion : sinon elles tournent autour de lui et s'ouvrent dans le dos
export function drape(os) { for (const c of ['G', 'D']) { const d = os.get('drape_' + c), b = os.get('bras_' + c); if (!d) continue; const a = d.userData.axe ??= os.get('avant_' + c).position.clone().normalize(), q = b.quaternion, k = q.x * a.x + q.y * a.y + q.z * a.z; d.quaternion.set(-a.x * k, -a.y * k, -a.z * k, q.w); if (d.quaternion.lengthSq() < 1e-6) d.quaternion.identity(); else d.quaternion.normalize(); } }

export class Alice {
  // la difficulté choisie : relue à chaque rembobinage
  regle() { const F = this.F; this.R = { ...REGLES, ...(F.V?.mode === 'histoire' || F.V?.histoire ? HISTOIRE : {}), ...(F.V?.alice || {}) }; }
  constructor(F) {
    this.F = F; this.regle();
    this.c = new Personnage(F.scene, F.espace, F.lum, { nom: 'alice', ech: this.R.taille, base: F.base, allure: 'dame', visage: 'dort', etat: { visible: false, r: .27, H: 1.9 } }); this.w = new Personnage(F.scene, F.espace, F.lum, { nom: 'alice_vraie', ech: .92, base: F.base, allure: 'dame', visage: 'calme', etat: { visible: false, H: 3.2 } });
    this.c.passe = b => b.leger || !!b.porte; this.fils = new Fils(); this.tp = new V(); this.sq = new V(); this.pp = new V(); this.su = new V(); this.vj = new V(); this.vj0 = new V(); this.o = { v: new V(), but: POSES.cadre }; this.ow = { v: new V(), but: POSES.monstre, houle: .5 }; this.bal = new Bal(this); this.remet();
  }
  async charge() {
    const esp = this.F.espace, sol = (x, z, y) => esp.hauteur(x, z, y); await Promise.all([this.c.charge(), this.w.charge()]); const P = this.c.perso, W = this.w.perso; P.anim.surPas = W.anim.surPas = null;
    marque(P); marque(W); oeilRouge(P); P.contour.userData.sansOmbre = W.contour.userData.sansOmbre = true; this.corps = new Corps(P, { sol, surPas: (c, p) => this.surPas(c, p) }); this.monstre = new Corps(W, { sol, garde: .05, gr: 2.2 }); P.anim.apres = (A, dt) => { this.corps.maj(this.c.dtv, this.o); drape(P.os); }; W.anim.apres = (A, dt) => { const q = this.posee && W.x.poses[this.posee]; if (!q) return this.monstre.maj(this.w.dtv, this.ow); for (const n in q.q) W.os.get(n).quaternion.fromArray(q.q[n]); W.os.get('bassin').position.fromArray(q.bassin); }; return this;
  }

  // ── état
  remet() {
    this.fils.vide(); this.tache = null; Object.assign(this, { actif: false, scene: false, son_: true, gele: false, ral: null, silT: 0, chante: 0, chantT: 0, jauge: 0, frotte: 0, voit: false, dj: 99, aveugleT: -1, repasT: -1, finT: -99, cause: '', but: null, vuEntrer: false, avantCache: null, bruit_: null, kv: 0, cap: 0, sens: 1, nb: 0, coinT: 0, figure: 0, numMes: -1, inclT: 0, incl: 0, dernierVu: -99, traverseT: -1, pos: null, regarde_: null, glisseK: 0, posee: null, grandK: 1 }); this.mem = { salles: {}, cachette: -99 }; this.journal = [];
    this.stopChant(.1); this.c.montre(false); this.w.montre(false); this.c.humeur('dort'); if (this.c.perso) { const u = this.c.perso.u; u.uEncre.value = 0; u.uAlpha.value = 1; this.c.ech = this.R.taille; this.c.perso.racine.scale.setScalar(this.R.taille); } this.bal.remet();
  }
  resume() { const c = this.c, n = x => +x.toFixed(2); return { actif: this.actif, x: n(c.p.x), y: n(c.p.y), z: n(c.p.z), ry: n(c.ry), repos: this.F.t < this.repasT ? 1 : 0 }; }
  reprend(d) { if (d?.actif) { this.place(d.x, d.z, d.ry, d.y); } }
  place(x, z, ry = this.c.ry, y = 0) { this.c.place(x, z, ry, y); this.cap = ry; this.actif = true; this.kv = 0; this.w.montre(false); this.c.montre(true); this.corps?.remet(); this.c.tete(this.tp); this.F.lum?.liste.forEach(l => l.salit?.()); return this; }
  cache() { this.libere(); this.stopChant(.3); this.actif = false; this.c.montre(false); this.w.montre(false); this.jauge = 0; this.voit = false; this.dj = 99; }
  get enChasse() { return this.tache?.nom === 'chasse'; } get p() { return this.c.p; } get ry() { return this.c.ry; } get piece() { return this.F.espace.piece(this.c.p.x, this.c.p.z, this.c.p.y); }
  get danse() { return !this.gele && this.F.t >= this.aveugleT; }
  // la jauge à montrer (0 rien, 1 vue) : bord d'image, cœur qui bat… au choix de la scène
  get menace() { return this.enChasse ? 1 : lim(this.jauge); }

  // ── LA MUSIQUE : la scène la dirige, Alice obéit
  ralentit(d = 1.5) { this.ral = { t: this.F.t, d }; }
  musique(oui) { this.jouee = !!oui; if (oui) { this.stopChant(.3); this.chante = 0; if (this.gele) this.reprise(); } else this.fige(); }
  fige() { this.ral = null; if (this.gele) return; this.gele = true; this.silT = this.F.t; this.jauge = 0; this.ouvreT = this.F.t + .12; this.inclT = this.F.t + .9 + Math.random() * .8; this.incl = (Math.random() < .5 ? -1 : 1) * (26 + Math.random() * 14); this.balT = this.F.t + .7; this.bal0 = null; const c = this.c; c.vit = 0; c.v.set(0, 0, 0); }
  reprise() { this.gele = false; this.ral = null; this.incl = 0; this.regarde_ = null; this.c.perso && (this.c.perso.u.uYeux.value = 0); if (this.bruit_ && this.F.t - this.bruit_.t < 12 && !this.scene) { const b = this.bruit_; this.bruit_ = null; this.veut('voir', 'elle a entendu : ' + b.quoi, this.g_vaVoir, 3, b.p.clone()); } }
  // plus de musique depuis longtemps : elle fredonne la valse, et se tait elle aussi en ralentissant. Elle n'attend donc jamais.
  chant() {
    const F = this.F, R = this.R; if (this.jouee !== false || this.scene || this.enChasse || F.t < this.aveugleT) return; const n = this.nomSon('fredonne');
    if (!this.chante) { if (this.gele && F.t - this.silT > R.silenceMax) { this.chante = 1; this.chantT = F.t + R.chant[0] + Math.random() * (R.chant[1] - R.chant[0]); this.reprise(); this.hCT = 0; F.legende?.('Elle fredonne', this.tp, 3); } }
    else if (!this.gele) { if (n && !this.ral && F.t > this.hCT) { this.hCT = F.t + 12 * R.mesure; this.hC = F.son?.(n, { p: this.tp, v: 1, portee: 18, clef: true }); } if (!this.ral && F.t > this.chantT) { this.ralentit(1.5); if (this.hC) { this.hC.vol?.(.35, 1.4); } } else if (this.ral && F.t > this.ral.t + this.ral.d) { this.stopChant(.05); this.chante = 1; this.fige(); this.silT = F.t - (R.silenceMax - R.silenceChant); this.chante = 0; } }
  }
  stopChant(f) { this.hC?.stop(f); this.hC = null; }
  nomSon(k) { const T = this.F.sons?.table || {}; return SONS[k].find(n => T[n]); }
  joue(k, o = {}) { const n = this.nomSon(k); return n && this.F.son?.(n, { p: this.tp, ...o }); }
  surPas(c, p) { if (!this.c.visible) return; const n = this.nomSon('robe'); if (n) this.F.son(n, { p: p.clone(), v: .55 + (this.numMes % 2 ? .1 : 0), portee: 13 }); this.bal.signe = this.F.t; }

  // ── LES TÂCHES (1 valse, 2 à 3 bruit et platine, 4 recherche, 5 poursuite, 6 et plus : la scène)
  veut(nom, raison, g, prio = 1, ...args) { if (this.tache && this.tache.prio > prio) return false; const T = { nom, raison, prio, t: this.F.t }; this.fils.stop('agit'); this.nettoie(); this.tache = T; this.journal.push([Math.round(this.F.t), nom, raison]); if (this.journal.length > 60) this.journal.shift(); this.fils.lance(this.suit(T, g, args), 'agit'); return true; }
  *suit(T, g, args) { try { yield* g.apply(this, args); } finally { if (this.tache === T) { this.tache = null; this.nettoie(); } } }
  nettoie() { this.c.chemin = null; this.but = null; this.pos = null; this.regarde_ = null; this.glisseK = 0; }
  libere(prio = 99) { if (this.tache && this.tache.prio <= prio) { this.fils.stop('agit'); this.tache = null; this.nettoie(); } }
  *reste(d, f) { let t = 0; yield dt => { t += dt; return !!f?.(dt, t) || t >= d; }; }
  // va(q) en valsant ; va(q, v) en glissant à v mètres par seconde. o : { arret, tant: () => bool (continuer), pose, prio }. Rend vrai si elle est arrivée.
  *va(q, vit = null, o = {}) {
    const c = this.c, F = this.F; if (Array.isArray(q)) q = new V(q[0], q[2] === undefined ? c.p.y : q[1], q[2] ?? q[1]); q = this.but = q.clone(); let C = this.trouve(q); if (!C) { this.but = null; return false; } c.chemin = C; this.nb = 0; let ok = false, t = 0; const T = 12 + (C.long || 10) / Math.max(.4, (vit || this.R.danse) * .6);
    yield dt => { if (this.gele && !vit && !this.libreSilence) return false; t += dt; if (o.tant && !o.tant()) return true; if (t > T) return true; const v = typeof vit === 'function' ? vit() : vit; if (v) this.pos = o.pose || 'invite'; ok = v ? this.glisse(dt, v, o.arret ?? .25) : this.valseVers(dt, o.arret ?? .35); return ok || !c.chemin; };
    if (this.but === q) this.but = null; if (this.pos === (o.pose || 'invite')) this.pos = null; this.glisseK = 0; return ok; }
  trouve(q) { return this.F.espace.chemin(this.c.p, q, a => a.porte ? (a.porte.bloquee ? 0 : 1.2) : a.ouvert && !a.ouvert() ? 0 : 1); }
  // une porte devant elle s'ouvre toute seule, sans qu'elle la touche
  portes(dt) {
    const c = this.c, C = c.chemin; this.baisse = 0; let att = false; for (const a of this.F.espace.passages) { const d = a.porte, x = (a.r[0] + a.r[2]) / 2, z = (a.r[1] + a.r[3]) / 2, y = a.y ?? d?.y ?? 0; if (Math.abs(y - c.p.y) > 1.1) continue; const l = Math.hypot(x - c.p.x, z - c.p.z); if (l > 2.6) continue;
      const h = a.h ?? d?.h ?? 2.2; if (h < 2.42) this.baisse = Math.max(this.baisse, (1 - doux(l, .55, 1.35)) * lim((2.46 - h) / .4)); if (!d || !C?.length || d.a > d.max * .8 || d.bloquee) continue; const s = d.cote(c.p); let trav = false; for (let i = 0; i < Math.min(3, C.length); i++) if (d.cote(C[i]) !== s && Math.hypot(C[i].x - x, C[i].z - z) < 3) trav = true; if (!trav) continue;
      if (d.cible < .5) { d.qui = 'alice'; d.ouvre(this.enChasse ? 5.5 : 1.5); this.F.bruitPorte?.(d, 'alice'); this.F.legende?.('Une porte s’ouvre', d.milieu(new V()), 2); } if (l < 1.1 && d.a < .9) att = true; } return att; }
  coince(dt, fait, veut) { if (veut > .2 && fait < veut * dt * .25) this.coinT += dt; else this.coinT = Math.max(0, this.coinT - dt * 2); if (this.coinT > .6) { this.coinT = 0; this.nb++; const c = this.c; if (this.but) { const C = this.trouve(this.but); if (C) c.chemin = C; else c.chemin = null; } if (this.nb === 2 || this.nb === 4) this.traverseT = this.F.t + 1.2; if (this.nb > 5) { c.chemin = null; this.nb = 0; } } }
  bouge(dt, vx, vz) { const c = this.c, x = c.p.x, z = c.p.z, p0 = c.passe; if (this.F.t < this.traverseT) c.passe = b => !b.mur && b.son !== 'mur' && b.son !== 'vitre' && b.h[1] < 1.2 || p0(b); c.v.set(vx, 0, vz); this.F.espace.bouge(c, dt); c.passe = p0; const d = Math.hypot(c.p.x - x, c.p.z - z); this.vj.set((c.p.x - x) / dt, 0, (c.p.z - z) / dt); this.vj0.copy(this.vj); c.vit = Math.min(d / dt, 6); return d; }
  // tempo : 1 quand la musique joue, il tombe pendant le ralenti
  get tempo() { const r = this.ral; return r ? mix(1, .30, lim((this.F.t - r.t) / r.d)) : 1; }
  // la valse : elle avance sur une courbe, et son corps tourne sans rapport avec le chemin
  tourne(dt) { const k = this.corps?.temps || 0, m = Math.floor(k / 3); if (m !== this.numMes) { this.numMes = m; if (m % 5 === 4) this.sens = -this.sens; this.figure = [0, 1, 0, 2, 3, 0, 1, 3, 2, 1][m % 10]; } const pl = this.figure === 2 ? 2 : m % 5 === 4 ? .35 : 1, f = 1 + .55 * Math.cos(2 * PI * (k / 3) - .5); this.wd = this.sens * pl * PI / (3 * this.R.mesure) * f * this.tempo; this.c.ry = ang(this.c.ry + this.wd * dt); }
  valseVers(dt, arret) {
    const c = this.c, C = c.chemin; this.pos = null; this.tourne(dt); if (this.portes(dt)) { this.bouge(dt, 0, 0); return false; } while (C?.length > 1 && hyp(C[0], c.p) < .38) C.shift(); if (!C?.length) return true; const q = C[0], d = hyp(q, c.p); if (C.length === 1 && d < arret) { c.chemin = null; return true; }
    const e = ang(Math.atan2(q.x - c.p.x, q.z - c.p.z) - this.cap); this.cap += e * am(d < .8 ? 9 : 4.5, dt); const k = this.corps.temps, serre = lim(1 - Math.abs(e) * .55, .15), v = this.R.danse * this.tempo * (.86 + .34 * Math.cos(2 * PI * k / 3)) * serre * lim(.35 + d, 0, 1), on = d > 1.6 ? .30 * Math.sin(2 * PI * k / 12) : 0, a = this.cap + on; const f = this.coule(dt, Math.sin(a) * v, Math.cos(a) * v); this.coince(dt, f, v); return false; }
  // la vitesse se fond d'un mouvement à l'autre ; seul le silence l'arrête net
  coule(dt, vx, vz) { const k = am(7, dt), w = this.vj0; w.x += (vx - w.x) * k; w.z += (vz - w.z) * k; return this.bouge(dt, w.x, w.z); }
  valseIci(dt) { this.tourne(dt); const k = this.corps?.temps || 0, a = 2 * PI * k / 12, v = .28 * this.tempo; this.portes(dt); this.coule(dt, Math.cos(a) * v, Math.sin(a) * v); }
  // la glissade : le corps ne marche pas, il arrive
  glisse(dt, vit, arret) {
    const c = this.c, C = c.chemin; this.glisseK = 1; if (this.portes(dt)) { c.vit *= .9; this.bouge(dt, 0, 0); return false; } while (C?.length > 1 && hyp(C[0], c.p) < .30) C.shift(); if (!C?.length) return true; const q = C[0], d = hyp(q, c.p); if (C.length === 1 && d < arret) { c.chemin = null; this.vg = 0; return true; }
    const veut = Math.atan2(q.x - c.p.x, q.z - c.p.z), e = ang(veut - this.cap); this.cap += e * am(d < .9 ? 14 : 8, dt); if (!this.regardFixe) c.ry = ang(c.ry + ang(this.cap - c.ry) * am(6, dt)); this.vg = (this.vg || 0) + (vit * lim(1 - Math.abs(e) * .45, .3) * (C.length === 1 ? lim(.35 + d * 1.6, 0, 1) : 1) - (this.vg || 0)) * am(vit > 2 ? 3.6 : 2.2, dt); const f = this.bouge(dt, Math.sin(this.cap) * this.vg, Math.cos(this.cap) * this.vg); this.coince(dt, f, this.vg); return false; }

  // ── CE QU'ELLE PERÇOIT
  // vrai si elle a le joueur sous les yeux (cône autour de sa tête, rien d'opaque entre eux). Les yeux clos ou éblouie : jamais.
  voitVraiment() {
    const F = this.F, J = F.joueur, W = this.R; if (!this.actif || F.t < this.aveugleT || J.cache || !this.gele && !this.enChasse && this.tache?.nom !== 'cherche') return false; const d = this.dj; if (d > W.portee || Math.abs(J.p.y - this.c.p.y) > 5) return false;
    if (d > 1.1) { const a = Math.abs(ang(Math.atan2(J.p.x - this.tp.x, J.p.z - this.tp.z) - (this.corps?.lacetTete ?? this.c.ry))); if (a > (this.enChasse ? 105 : W.cone) * DEG) return false; } const E = F.espace, y = J.p.y + (J.oeil ?? (J.bas ? .92 : 1.45)); return E.voit(this.tp, this.sq.set(J.p.x, y, J.p.z)) || E.voit(this.tp, this.sq.set(J.p.x, J.p.y + (J.bas ? .45 : .8), J.p.z)); }
  // le joueur bouge-t-il vraiment ? Tourner la tête, respirer, se baisser sur place : non. Faire un pas : oui.
  get bougeJ() { const J = this.F.joueur; return !J.cache && (J.vit || 0) > this.R.seuil; }
  percoit(dt) {
    const F = this.F, J = F.joueur, W = this.R, H = F.histoire, t = F.t; this.dj = Math.hypot(J.p.x - this.c.p.x, J.p.z - this.c.p.z); if (Math.abs(J.p.y - this.c.p.y) > 1.8) this.dj += 6; this.nv = (this.nv || 0) - 1; if (this.nv < 0) { this.nv = 2; this.voit = this.voitVraiment(); }
    if (J.cache && !this.avantCache) this.vuEntrer = this.enChasse && t - this.dernierVu < .45; if (!J.cache) this.vuEntrer = false; this.avantCache = J.cache; if (this.voit) this.dernierVu = t;
    if (this.scene || H?.chasseOuverte === false || H?.pris || H?.fini || t < this.aveugleT || t < this.repasT) { this.jauge = Math.max(0, this.jauge - dt * 2); this.frotte = 0; return; } if (this.enChasse) { this.jauge = 1; return; }
    // tout près : elle le sent, les yeux clos ou non
    const pres = !J.cache && this.dj < (this.gele ? W.frole : W.frole2) && F.espace.touche(this.sq.copy(this.c.p).setY(this.c.p.y + 1.1), this.pp.copy(J.p).setY(J.p.y + 1)); this.frotte = pres && this.tache?.nom !== 'penche' ? this.frotte + dt : Math.max(0, this.frotte - dt * 2);
    let g = this.frotte / W.senti; if (this.gele) { if (this.voit && this.bougeJ && t - this.silT > W.grace) { const k = Math.min(1, this.dj / W.portee), T = (W.reperePres + (W.repereLoin - W.reperePres) * k) * (J.bas ? 1.6 : 1); this.jauge = Math.min(1.2, this.jauge + dt / T); this.su.copy(J.p); this.fixe(J.p, 1.6); } else this.jauge = Math.max(0, this.jauge - dt / W.oubli); } else this.jauge = Math.max(0, this.jauge - dt / W.oubli); if (g >= 1) this.jauge = 1.2;
    if (this.jauge >= 1 && (this.tache?.prio || 0) < 5) { this.su.copy(J.p); this.chasse(g >= 1 ? 'contact' : 'mouvement'); } }
  fixe(p, d) { this.regarde_ = { p: p.clone().setY((p.y || 0) + 1.35), t: this.F.t + d }; }
  // un bruit en p, qui porte à r mètres. En dansant elle n'entend que le tout proche ; frôler une ombre (src « ombre ») la prévient toujours.
  entend(p, r, quoi = 'bruit', src = '') {
    const F = this.F, H = F.histoire; if (!this.actif || this.scene || F.t < this.aveugleT || H?.chasseOuverte === false || H?.pris || H?.fini) return false; const omb = src === 'ombre', q = p.clone ? p : new V(p[0], p[1], p[2]), R = omb ? 60 : r * (this.gele || this.enChasse ? 1 : this.R.ouieDanse); if (!omb && !(F.acou ? F.acou.entendu(q, R, this.tp) : q.distanceTo(this.tp) < R)) return false; if (F.t < this.repasT && !omb) return false;
    if (this.enChasse) { if (!this.voit && !omb || omb && !this.voit) { this.su.copy(q); this.ouieT = F.t; } return true; } if ((this.tache?.prio || 0) > 3) return false; this.fixe(q, 2.4); const mien = { p: q.clone(), t: F.t, quoi };
    if (omb || this.gele) { this.bruit_ = null; if (this.tache?.nom === 'voir') { this.vq?.copy(q); return true; } return this.veut('voir', 'elle a entendu : ' + quoi, this.g_vaVoir, 3, mien.p, omb); } if (this.tache?.nom === 'voir') this.vq?.copy(q); else this.veut('voir', 'elle a entendu : ' + quoi, this.g_vaVoir, 2, mien.p); return true; }
  // une platine rejoue la musique : elle y va en dansant. Pendant une poursuite, seulement si elle a perdu sa proie de vue.
  leurre(p) { if (!this.actif || this.scene || this.F.t < this.aveugleT) return false; if (this.enChasse) { if (this.voit) return false; } this.libere(5); const q = p.clone ? p.clone() : new V(p[0], p.length > 2 ? p[1] : 0, p[p.length - 1]); this.bruit_ = null; return this.veut('platine', 'on rejoue la valse', this.g_leurre, 3, q); }
  eblouit(d = 3) { if (!this.actif) return; if (!this.scene) this.libere(8); this.aveugleT = this.F.t + d; this.jauge = 0; this.voit = false; this.bruit_ = null; this.joue('cri', { v: 1, portee: 34, clef: true }); this.F.evt?.('eblouie'); if (!this.scene) this.veut('aveugle', 'un flash', this.g_aveugle, 8, d); }
  // l'éclair parti de o dans la direction d l'atteint-il ?
  dansFlash(o, d, portee = 11, angle = 36) { if (!this.actif) return false; const v = this.sq.copy(this.tp).sub(o), l = v.length(); return l < portee && v.dot(d) / Math.max(l, .01) > Math.cos(angle * DEG) && this.F.espace.voit(o, this.pp.copy(this.tp)); }
  repos(d = this.R.repos) { this.repasT = this.F.t + d; this.jauge = this.frotte = 0; this.bal.eloigne(d + 6); }

  // ── LA VALSE : deux ou trois pièces, l'une après l'autre
  *g_valse(L) { const F = this.F; for (const n of L) { let q = null; for (let e = 0; e < 6 && !q; e++) { q = F.espace.hasard(n); const k = F.joueur.cache; if (q && k && k.p && hyp(q, k.p) < 2.6) q = null; } if (!q) continue; this.mem.salles[n] = F.t; if (!(yield* this.va(q, null, { arret: .6 }))) continue; yield* this.reste(3 * this.R.mesure * (2 + (Math.random() * 3 | 0)), dt => { if (!this.gele) this.valseIci(dt); return false; }); } if (!L.length) yield* this.reste(2, dt => { if (!this.gele) this.valseIci(dt); }); }
  // elle a entendu : elle glisse jusque-là, s'arrête à deux pas, et se penche. Qui ne bouge pas ne risque rien.
  *g_vaVoir(p, vite) {
    const F = this.F, c = this.c; this.vq = p; this.fixe(p, 1.4); yield* this.reste(vite ? .35 : .9); const g = this.gele || vite; const pt = p.clone(); pt.y = F.espace.hauteur(p.x, p.z, (p.y || 0) + .3); const v = () => { pt.copy(this.vq); return vite ? this.R.approche * 1.9 : this.R.approche; }; if (!(yield* this.va(pt, g ? v : null, { arret: 1.7, pose: 'cherche', tant: () => F.t < this.aveugleT || hyp(c.p, this.vq) > 1.7 || !F.espace.voit(this.tp, this.pp.copy(this.vq).setY(this.vq.y + 1)) })) && hyp(c.p, this.vq) > 2.2) return; yield* this.g_penche(this.vq, 2.6); this.bal.M = Math.max(0, this.bal.M - 8); }
  // se penche vers un point, très lentement, et reste
  *g_penche(p, d = 2.6) { const T = this.tache, n0 = T?.nom, q = p.clone(); if (T) T.nom = 'penche'; this.pos = 'penche'; this.fixe(q, d); this.incl = (Math.random() < .5 ? -1 : 1) * 30; this.inclT = this.F.t + .5; yield* this.reste(d, dt => { this.glisseK = 0; this.bouge(dt, 0, 0); this.c.ry = ang(this.c.ry + ang(Math.atan2(q.x - this.c.p.x, q.z - this.c.p.z) - this.c.ry) * am(3, dt)); }); this.pos = null; if (T) T.nom = n0; }
  *g_leurre(p) { yield* this.reste(.4); yield* this.va(p, null, { arret: 1.3 }); this.F.evt?.('platine_alice'); const n = 5 + (Math.random() * 3 | 0); yield* this.reste(3 * this.R.mesure * n, dt => { if (!this.gele) this.valseIci(dt); return false; }); this.bal.M = Math.max(0, this.bal.M - 15); }
  *g_aveugle(d) { const c = this.c; this.pos = 'aveugle'; c.vit = 0; const a = Math.random() * 6; yield* this.reste(d, (dt, t) => { const v = .5 * (1 - t / d); this.bouge(dt, Math.sin(a + t) * v, Math.cos(a + t) * v); c.ry = ang(c.ry + Math.sin(t * 4.2) * 1.2 * dt); }); this.pos = 'cherche'; this.finT = this.F.t; yield* this.reste(1.1, dt => this.bouge(dt, 0, 0)); this.bal.eloigne(6); }

  // ── LA POURSUITE
  chasse(cause = 'mouvement') { if (!this.actif || this.F.t < this.aveugleT) return false; this.cause = cause; return this.veut('chasse', { mouvement: 'elle l’a vue bouger', contact: 'elle l’a sentie', ombre: 'une ombre l’a prévenue', cachette: 'elle l’a vue se cacher' }[cause] || cause, this.g_chasse, 5); }
  *g_chasse() {
    const F = this.F, W = this.R, c = this.c, J = F.joueur, E = F.espace; this.su.copy(J.p); F.evt?.('chasse', this.cause); F.peur?.vuPar?.(); this.joue('repere', { v: 1, portee: 30, clef: true }); this.pos = 'cherche'; this.incl = (Math.random() < .5 ? -1 : 1) * 34; this.inclT = F.t; this.dernierVu = F.t; this.stopChant(.2);
    yield* this.reste(F.t - this.finT < 5 ? .35 : W.fige, dt => { this.bouge(dt, 0, 0); this.fixe(this.voit ? J.p : this.su, .4); c.ry = ang(c.ry + ang(Math.atan2(this.su.x - c.p.x, this.su.z - c.p.z) - c.ry) * am(5, dt)); }); this.cap = c.ry; this.vg = 0; this.incl = 14 * Math.sign(this.incl); F.peur?.poursuit?.(true); this.hG = this.joue('glisse', { v: 1, portee: 20, boucle: true, clef: true }); let tr = 0, perdu = 0, t = 0, fin = null; const dir = new V();
    try {
      yield dt => {
        t += dt; tr -= dt; const d = Math.hypot(J.p.x - c.p.x, J.p.z - c.p.z), el = F.histoire?.elan?.() ?? 1; if (F.histoire?.pris || F.histoire?.fini) return fin = 'pris';
        if (this.voit) { perdu = 0; this.su.copy(J.p); dir.copy(J.v); } else { perdu += dt; if (F.t - (this.ouieT ?? -9) < .3) perdu = Math.min(perdu, .8); else if (perdu < .5 && !J.cache) this.su.copy(J.p); } this.fixe(this.voit ? J.p : this.su, .3); this.pos = d < 2.4 && this.voit ? 'prise' : 'invite';
        if (J.cache && this.vuEntrer) { fin = 'cachette'; return true; } if (!J.cache && d < W.prise && Math.abs(J.p.y - c.p.y) < 1.1 && E.touche(this.sq.copy(c.p).setY(c.p.y + 1.1), this.pp.copy(J.p).setY(J.p.y + 1))) { fin = 'prise'; return true; }
        if (tr <= 0) { tr = .2; this.but = this.su.clone(); const C = this.trouve(this.su); if (C) c.chemin = C; else perdu += .3; } const arr = this.glisse(dt, W.glisse * el * (t < .5 ? .7 : 1), .3); if (t > W.poursuiteMax && d > 4) return true; return !this.voit && (arr && perdu > W.perdu || perdu > 5);
      };
    } finally { this.hG?.stop?.(.5); this.hG = null; F.peur?.poursuit?.(false); this.finT = F.t; this.glisseK = 0; }
    if (fin === 'pris') return; if (fin === 'cachette') { const k = J.cache, s = k?.sortie; this.cause = 'cachette'; if (k) { const q = new V(s ? s.x : k.p.x, c.p.y, s ? s.z : k.p.z); yield* this.va(q, W.glisse * .8, { arret: .5, tant: () => J.cache === k }); if (J.cache === k) { this.pos = 'penche'; this.fixe(k.p, 2); yield* this.reste(.9, dt => { this.bouge(dt, 0, 0); c.ry = ang(c.ry + ang(Math.atan2(k.p.x - c.p.x, k.p.z - c.p.z) - c.ry) * am(6, dt)); }); if (J.cache === k) { this.attrape('cachette'); return; } } } if (this.voit) { this.tache.prio = 4; this.jauge = 1; } return; }
    if (fin === 'prise') { this.attrape(this.cause); return; }
    F.evt?.('perdu'); F.histoire?.perdue?.(); this.jauge = 0; this.tache.nom = 'cherche'; this.tache.prio = 4; yield* this.g_cherche(this.su.clone(), dir); }
  attrape(cause) { const F = this.F; this.joue('attrape', { v: 1, portee: 20 }); this.pos = 'danse'; this.repos(); if (this.tache) this.tache.prio = 4; this.journal.push([Math.round(F.t), 'attrape', cause]); F.histoire?.attrape?.(cause); }
  // perdue de vue : elle va au dernier endroit, écoute, passe peut-être devant UNE cachette, puis repart danser plus loin
  *g_cherche(p, dir) {
    const F = this.F, W = this.R, t0 = F.t; this.pos = 'cherche'; yield* this.reste(1.5, dt => { this.bouge(dt, 0, 0); this.balaye(); }); if (dir?.lengthSq() > .4) { const q = p.clone().addScaledVector(dir.clone().normalize(), 2.6); q.y = p.y; yield* this.va(q, W.approche, { arret: .5, pose: 'cherche' }); yield* this.reste(1.2, dt => { this.pos = 'cherche'; this.bouge(dt, 0, 0); this.balaye(); }); }
    const K = (F.B?.cachettes || F.D?.B?.cachettes || F.cachettes || []).filter(k => k.piece === this.piece && this.mem.derniere !== k.id); if (K.length && Math.random() < .5 && F.t - this.mem.cachette > 45 && F.t - t0 < W.cherche) { const k = K[Math.random() * K.length | 0], s = k.sortie || k.p, q = Array.isArray(s) ? new V(s[0], s.length > 2 ? s[1] : this.c.p.y, s[s.length - 1]) : new V(s.x, s.y ?? this.c.p.y, s.z); this.mem.cachette = F.t; this.mem.derniere = k.id; if (yield* this.va(q, W.approche, { arret: .5, pose: 'cherche' })) { const m = Array.isArray(k.p) ? new V(k.p[0], this.c.p.y, k.p[k.p.length - 1]) : new V(k.p.x, this.c.p.y, k.p.z); F.evt?.('devantCachette', k.id); yield* this.g_penche(m, 2.4); } }
    this.bal.M = Math.max(this.bal.M, 60); this.bal.eloigne(); }
  balaye() { if (!this.regarde_ || this.F.t > this.regarde_.t) this.tl_ = 62 * Math.sin(this.F.t * 1.15); }

  // ── POUR LES SCÈNES
  // elle tient le joueur et le fait tourner autour d'elle : yield* alice.valseAvec(4, 1.5)
  *valseAvec(d = 4, tours = 1.5) { const F = this.F, J = F.joueur, c = this.c, E = F.espace; let a = Math.atan2(c.p.x - J.p.x, c.p.z - J.p.z), t = 0; this.pos = 'danse'; J.fige = true; J.v.set(0, 0, 0); const s = Math.random() < .5 ? 1 : -1; yield dt => { t += dt; a += s * tours * 2 * PI / d * dt * (1.4 - .8 * Math.cos(2 * PI * t / d)) / 1.4; let r = .80; const p = this.sq.copy(J.p).setY(J.p.y + 1); for (; r > .45; r -= .07) if (E.touche(p, this.pp.set(J.p.x + Math.sin(a) * (r + .25), J.p.y + 1, J.p.z + Math.cos(a) * (r + .25)))) break; const k = am(12, dt), x = J.p.x + Math.sin(a) * r, z = J.p.z + Math.cos(a) * r, x0 = c.p.x, z0 = c.p.z; c.p.x += (x - x0) * k; c.p.z += (z - z0) * k; this.vj.set((c.p.x - x0) / dt, 0, (c.p.z - z0) / dt); c.vit = this.vj.length(); c.ry = ang(a + PI); this.wd = 0; this.enTour = 1; this.fixe(J.p, .3); J.regarde(this.tp, dt, 9); return t >= d; }; this.enTour = 0; this.pos = null; }
  // k de 0 à 1 : l'encre la couvre, elle s'allonge, et ce qui sort de l'encre n'est plus elle
  vraie(k) {
    const c = this.c, w = this.w, P = c.perso, W = w.perso; if (!P || !W) return; k = lim(k); this.kv = k; const a = lim(k / .5), b = lim((k - .42) / .58); P.u.uEncre.value = doux(a, .05, .9) * 1.05; c.ech = this.R.taille * (1 + .34 * a * a); P.racine.scale.set(this.R.taille * (1 + .06 * a), c.ech, this.R.taille * (1 + .06 * a)); if (k > 0) { this.pos = a < .55 ? 'etreinte' : 'aveugle'; this.trK = 58 * a; } else this.trK = 0; P.u.uAlpha.value = 1 - doux(b, .06, .22); c.montre(this.actif && k < .56);
    const on = this.actif && b > .02; if (on !== w.visible) { if (on) { w.place(c.p.x, c.p.z, c.ry, c.p.y); this.monstre.remet(); this.joue('vraie', { v: 1.2, portee: 60 }); } w.montre(on); } if (on) { const e = .92 * this.grandK * mix(.72, 1, doux(b, 0, .7)); w.ech = e; W.racine.scale.setScalar(e); W.u.uEncre.value = 1.05 * (1 - doux(b, .30, .95)); W.u.uAlpha.value = doux(b, 0, .16); W.u.uYeux.value = .8 * doux(b, .5, 1); W.u.uFeu.value = 1 + 1.4 * doux(b, .5, 1); } }

  // ── CHAQUE IMAGE
  decide() { const F = this.F; if (this.scene || F.histoire?.chasseOuverte === false || F.histoire?.pris || F.histoire?.fini) return; if (this.gele) return; this.veut('valse', this.bal.absent ? 'elle danse plus loin' : 'elle danse', this.g_valse, 1, this.bal.zone()); }
  maj(dt) {
    if (!this.actif || dt <= 0) return; const F = this.F, c = this.c; this.baisse = 0; this.wd = 0; this.vj.set(0, 0, 0); this.aBouge = false; this.percoit(dt); if (!this.scene) this.bal.maj(dt); this.chant(); if (!this.tache) this.decide(); this.fils.maj(dt); if (!this.actif) return;
    if (!this.tache && !this.gele && !this.scene) this.valseIci(dt); else if (!this.tache && this.scene && this.danseSurPlace && !this.gele) this.valseIci(dt); if (this.vj.lengthSq() < 1e-6) { c.vit = 0; this.vj0.set(0, 0, 0); } if (this.kv > 0 && this.w.visible) { const w = this.w; w.p.copy(c.p); w.ry = c.ry; w.vit = c.vit; this.ow.v.copy(this.vj); const a = this.angles(this.ow, w); this.ow.tl = a[0]; this.ow.tt = a[1]; this.ow.tr = 12 * Math.sin(F.t * .7); this.ow.vif = 3.5; this.ow.temps = 0; w.maj(dt); }
    this.apparence(dt); c.maj(dt); c.tete(this.tp); if (this.w.visible) this.w.tete(this.tp); }
  // tête : où tourner pour regarder un point, en degrés dans le repère du corps
  angles(o, c = this.c) { const F = this.F, r = this.regarde_ && F.t < this.regarde_.t ? this.regarde_.p : null, q = r || (c === this.w ? F.cam?.position : null); if (!q) return [0, 0]; const h = c.tete(this.sq), dx = q.x - h.x, dz = q.z - h.z; return [ang(Math.atan2(dx, dz) - (c.rb ?? c.ry)) / DEG, -Math.atan2(q.y - h.y, Math.max(.2, Math.hypot(dx, dz))) / DEG]; }
  apparence(dt) {
    const F = this.F, c = this.c, o = this.o, P = c.perso, t = F.t, T = this.tache, act = T && T.prio >= 3 && T.nom !== 'platine' && !(T.nom === 'voir' && !this.gele && !this.glisseK && !this.pos), fig = this.gele && !act && !this.pos && !this.enTour && t >= this.aveugleT, av = t < this.aveugleT, dans = !fig && !this.glisseK && !this.pos && !av; if (this.regarde_ && t > this.regarde_.t) this.regarde_ = null;
    o.v.copy(this.vj); o.w = dans ? this.wd : 0; o.gel = fig ? 1 : 0; o.temps = dans || this.enTour ? this.R.mesure / Math.max(.2, this.tempo) : 0; o.glisse = this.glisseK && !fig ? 1 : 0; o.vol = this.glisseK ? .07 : 0; o.baisse = this.baisse || 0; o.houle = dans || this.enTour ? 1 : 0; o.vif = this.glisseK ? (this.pos === 'prise' ? 7 : 4) : this.pos === 'penche' ? 2.1 : av ? 13 : dans ? 4.2 : 4.5; o.but = POSES[this.pose_ || (av ? 'aveugle' : this.pos)] || (dans ? this.baisse > .12 ? POSES.etreinte : POSES[['cadre', 'ouvre', 'tourne', 'etreinte'][this.figure]] : POSES.cherche);
    // la tête
    const oeil = fig ? t > this.ouvreT : !dans; if (dans) { o.tl = o.tt = o.tr = undefined; o.vt = 4; o.vr = undefined; const J = F.joueur; if (!J.cache && this.dj < 2.4 && !this.scene && !this.enTour) { this.sent = Math.min(1, (this.sent || 0) + dt * .8); } else this.sent = Math.max(0, (this.sent || 0) - dt); if (this.sent > .1 && !J.cache) { const h = c.tete(this.sq), a = ang(Math.atan2(J.p.x - h.x, J.p.z - h.z) - (c.rb ?? c.ry)) / DEG; if (Math.abs(a) < 115) { o.tl = lim(a, -105, 105) * this.sent; o.tt = 14 * this.sent; o.tr = 24 * this.sent * Math.sign(a || 1); } } }
    else { const [l, h] = this.angles(o), vu = !!this.regarde_; if (fig) { if (vu) { this.bal0 = null; o.tl = l; o.tt = h; o.vt = this.jauge > .1 ? 11 : 4.5; } else if (t < this.balT) { this.bal0 = null; o.tl = this.corps?.tete.l ?? 0; o.tt = 2; o.vt = 6; this.craq = 1; } else { // elle balaie, par à-coups : une pause, un quart de tour lent, une pause
          this.bal0 ??= { t, a: lim(this.corps?.tete.l ?? 0, -50, 50), s: Math.random() < .5 ? 1 : -1 }; const b = this.bal0, k = (t - b.t) / 1.9, n = Math.floor(k), f = doux(k - n, .30, .95), C = [b.a, 68 * b.s, -4 * b.s, -72 * b.s, 10 * b.s]; o.tl = n === 0 ? mix(C[0], C[1], f) : mix(C[1 + (n - 1) % 4], C[1 + n % 4], f); o.tt = 4; o.vt = 7; } }
      else { o.tl = vu ? l : this.pos === 'cherche' ? this.tl_ ?? 0 : undefined; o.tt = vu ? h : undefined; o.vt = this.enChasse ? 9 : 4.5; } o.tr = av ? undefined : t > this.inclT ? this.incl : 0; o.vr = t < this.inclT + .1 ? 9 : 1.9; if (fig && this.craq && t > this.inclT) { this.craq = 0; this.joue('craque', { v: .8, portee: 16 }); } if (av) { o.tl = 16 * Math.sin(t * 7); o.tt = undefined; } } if (this.trK) { o.tr = this.trK; o.vr = 2.6; }
    // le visage : fermé en dansant, grand ouvert dès le silence
    const h = this.visage_ || (av ? 'dort' : dans || fig && !oeil ? 'dort' : this.enChasse ? (this.pos === 'prise' ? 'surpris' : 'sourire') : this.pos === 'danse' ? 'sourire' : fig && this.jauge > .4 ? 'sourire' : 'fixe'); c.humeur(h); const vi = P.visage; if (vi) { vi.rx = 0; vi.ry = 0; if (!dans && !av) { const [l, a] = this.angles(o), Te = this.corps.tete; if (this.regarde_) { vi.rx = lim((l - Te.l) / 40, -1, 1); vi.ry = lim((a - Te.t) / 34, -1, 1); } } } P.u.uYeux.value += ((dans || av ? 0 : .55) - P.u.uYeux.value) * am(9, dt); { const g = 1 - lim(F.i?.sature ?? 1); c.fil = mix(.22, .05, g); c.contour = mix(.22, .04, g); c.lueur = mix(0, .24, g); this.w.lueur = mix(0, this.posee ? 6 : .42, g); } // quand tout est gris, un peu de lumière à elle : son œil se voit de loin
  }
}

// ── LE BAL : il sait où est le joueur, Alice non. Il ne donne que des pièces, et l'éloigne quand la pression a assez duré.
export class Bal {
  constructor(A) { this.A = A; this.remet(); }
  remet() { this.M = 20; this.loin = 0; this.signe = this.A.F.t || 0; this.appel = null; }
  eloigne(d) { const [a, b] = this.A.R.absence; this.loin = this.A.F.t + (d ?? a + Math.random() * (b - a)); this.appel = null; } get absent() { return this.A.F.t < this.loin; }
  demande(L) { this.appel = L; this.loin = 0; if ((this.A.tache?.prio || 0) <= 1) this.A.libere(1); } // une scène l'envoie quelque part : des pièces, dans l'ordre
  // pièces voisines : données par l'école, sinon déduites des passages et des bords communs
  get voisines() {
    if (this.V) return this.V; const F = this.A.F, d = F.voisines || F.B?.voisines || F.D?.B?.voisines, V_ = this.V = {}, lie = (a, b) => { if (!a || !b || a === b || a === 'dehors' || b === 'dehors') return; (V_[a] ||= new Set()).add(b); (V_[b] ||= new Set()).add(a); }; if (d) { for (const k in d) for (const b of d[k]) lie(k, b); return V_; }
    const E = F.espace; for (const p of E.passages) { const x = (p.r[0] + p.r[2]) / 2, z = (p.r[1] + p.r[3]) / 2, y = (p.y ?? p.porte?.y ?? 0) + .2, S = [[.8, 0], [-.8, 0], [0, .8], [0, -.8]].map(([a, b]) => E.piece(x + a, z + b, y)); lie(S[0], S[1]); lie(S[2], S[3]); }
    const L = E.pieces; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const a = L[i], b = L[j]; if (a.nom === b.nom || Math.abs((a.y0 ?? 0) - (b.y0 ?? 0)) > .6) continue; const x0 = Math.max(a.x0, b.x0) - .2, x1 = Math.min(a.x1, b.x1) + .2, z0 = Math.max(a.z0, b.z0) - .2, z1 = Math.min(a.z1, b.z1) + .2; if (x0 > x1 || z0 > z1) continue; const y = (a.y0 ?? 0) + .05, n = E.case((x0 + x1) / 2, (z0 + z1) / 2, y, 2, 1); if (n >= 0 && !E.G.pass[n]) lie(a.nom, b.nom); } return V_; }
  maj(dt) { const A = this.A, F = A.F, R = A.R, J = F.joueur, meme = A.piece === F.zone; let m = -2.5; if (A.enChasse) m = 8; else if (A.gele && A.dj < 9 && A.voit) m = 6; else if (J.cache && meme) m = 5; else if (meme) m = 3; else if (this.absent) m = -4; this.M = lim(this.M + m * dt, 0, 100); if (A.enChasse || meme) this.signe = F.t; if (this.M >= R.menaceMax && !this.absent && !A.enChasse && (A.tache?.prio || 0) < 4) { this.eloigne(); this.M = R.menaceMax * .65; A.libere(3); } }
  zone() {
    const A = this.A, F = A.F, z = F.zone, N = this.voisines, ici = A.piece, m = (a, n) => a.map(x => [x, (A.mem.salles[x] || -99) + Math.random() * 25]).sort((a, b) => a[1] - b[1]).slice(0, n).map(x => x[0]); if (this.appel) { const L = this.appel; this.appel = null; return L; }
    const noms = [...new Set(F.espace.pieces.map(p => p.nom))].filter(n => n !== 'dehors' && n !== 'cour' && !F.interdites?.includes?.(n) && this.accessible(n)); const D = this.distances(z); if (!noms.length) return []; const L = (a, b) => noms.filter(n => (D[n] ?? 9) >= a && (D[n] ?? 9) <= b); if (this.absent) { const l = L(2, 99), pr = l.filter(n => !F.joueur.cache || n !== z); return m(pr.length ? pr : noms.filter(n => n !== z), 2); }
    const long = F.t - this.signe > A.R.vide; if (this.M > A.R.menaceMin && !long) { const l = L(1, 2); return m(l.length ? l : noms, 2); } const l = L(0, 1); return m(l.length ? l : noms, 3); }
  distances(z) { const D = { [z]: 0 }, f = [z]; while (f.length) { const a = f.shift(); for (const b of this.voisines[a] || []) if (D[b] === undefined) { D[b] = D[a] + 1; f.push(b); } } return D; }
  accessible(n) { const F = this.A.F, C = this.acc ||= {}, c = C[n]; if (c && F.t - c.t < 20) return c.ok; const q = F.espace.hasard(n), ok = !!q && !!this.A.trouve(q); C[n] = { t: F.t, ok }; return ok; }
}
