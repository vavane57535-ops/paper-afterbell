// SE CACHER : entrer, regarder par les fentes, retenir son souffle, tenir la poignée, taper pour attirer Alice.
// E entre. S'accroupir sort, et rien d'autre : E ne fait jamais sortir, à aucun moment.
// F.cachettes.dans      la cachette (objet de F.D.cachettes) ou null        .depuis  secondes passées dedans
// F.cachettes.souffle   air restant, 0 à 1        .retient  vrai pendant que l'on se retient
// const tenu = yield* F.cachettes.poignee(n, delai, elan)   n secousses ; delai : temps pour attraper la poignée ; elan : durée totale à tenir
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
const V = THREE.Vector3, DEG = Math.PI / 180, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, doux = k => k * k * (3 - 2 * k);
const ENTRE = .32; // secondes pour entrer
const GENRE = {
  casier: { d: .02, large: .42, y: 1.33, z: .235, sons: ['casier_ouvre', 'casier_ferme'], dit: 'Se cacher' },
  armoire: { d: .37, large: .6, y: 1.33, z: .60, sons: ['armoire_ouvre', 'armoire_ferme'], dit: 'Se cacher' },
  table: { d: .5, large: 1.2, y: .37, z: .72, sons: ['tissu_frotte', 'tissu_frotte'], dit: 'Se glisser dessous' },
};
export class Cachettes {
  static SONS = ['casier_ouvre', 'casier_ferme', 'casier_coup', 'armoire_ouvre', 'armoire_ferme', 'armoire_grince', 'tissu_frotte', 'souffle_retenu', 'souffle_relache', 'halete', 'poignee', 'poignee_resiste', 'metal_force', 'main_agrippe', 'porte_coup'];
  constructor(F) { this.F = F; this.vues = {}; this.zero(); }
  zero() { this.dans = null; this.depuis = 0; this.souffle = 1; this.retient = false; this.po = null; this.sortirDes = false; this.lacheCourir = true; this.vide = false; this.tT = -9; this.masque = false; }
  genre(k) { return GENRE[k.type] || GENRE.armoire; }
  monte() {
    const F = this.F, m = papier(); this.monteVues(m); for (const k of F.D.cachettes) { const G = this.genre(k), t = G === GENRE.table, a = new THREE.Object3D(); a.position.set(k.p[0], t ? .45 : 1.05, k.p[1]); a.rotation.y = k.ry * DEG; F.scene.add(a); a.updateMatrixWorld(true); const b = [...F.espace.boites].filter(b => b.corps !== undefined && !['mur', 'vitre', 'porte', 'sol'].includes(b.son) && Math.hypot(b.c[0] - k.p[0], b.c[2] - k.p[1]) < 1.1);
      F.inter.ajoute({ obj: a, c: [0, 0, t ? 0 : .12], h: t ? [.7, .4, .42] : [k.type === 'casier' ? .3 : .55, .85, .26], b, portee: 1.9, recule: .2, titre: () => k.titre, actif: () => !F.joueur.cache && !k.detruite && !F.porter.qui, actions: () => [{ l: G.dit, fait: () => this.entre(k) }] }); }
    F.ecoute('gratte', () => { if (this.dans) F.gestes.montre('taper'); });
  }
  // ce que l'on voit de dedans : la nuit en tranches, ou le bord d'une nappe
  monteVues(mat) {
    const F = this.F, met = (n, f, z) => { const g = f.mesh(mat); g.userData.sansOmbre = 1; g.visible = false; g.frustumCulled = false; F.scene.add(g); this.vues[n] = { g, z }; };
    for (const [type, l] of [['casier', .62], ['armoire', 1.24]]) { const f = new Forme(), c = type === 'casier', t = c ? '#4a4c5a' : '#4a372c', m = c ? 'metal' : 'bois', y0 = 1.10, y1 = 1.56, n = 8, pas = (y1 - y0) / n; f.boite([0, y0 / 2, 0], [l, y0, .012], m, t, { b: 0 }); f.boite([0, (y1 + 2) / 2, 0], [l, 2 - y1, .012], m, t, { b: 0 }); for (let i = 1; i < n; i++) f.la([0, y0 + i * pas, 0], [32, 0, 0], q => q.boite([0, 0, 0], [l, .021, .005], m, t, { b: 0 })); for (const x of c ? [-1, 1] : [-1, 0, 1]) f.boite([x * (l / 2 - .03), (y0 + y1) / 2, .002], [.075, y1 - y0, .014], m, t, { b: 0 }); if (c) { f.boite([.20, .985, -.022], [.05, .13, .03], 'metal', '#8b8f9a', { b: .004 }); f.boite([.20, .985, -.05], [.022, .10, .024], 'metal', '#b9bcc6', { b: .004 }); } met(type, f, GENRE[type].z); }
    { const f = new Forme(), l = 2, n = 26, y = i => .415 + .022 * Math.sin(i * 1.7) + .012 * Math.sin(i * 3.9), z = i => .014 * Math.sin(i * 1.25), x = i => -l / 2 + l * i / n; for (let i = 0; i < n; i++) f.quad([x(i + 1), y(i + 1), z(i + 1)], [x(i), y(i), z(i)], [x(i), .95, z(i) * .3], [x(i + 1), .95, z(i + 1) * .3], 'tissu', '#5c4a66'); met('table', f, GENRE.table.z); }
  }
  regle() { } prend() { } libere() { this.taitSouffle(); }
  applique() { this.taitSouffle(); this.montreVue(null); this.montreAlice(); this.zero(); this.F.hud.souffle(null); for (const k of this.F.D.cachettes) k.porte?.(0); }
  taitSouffle() { this.sonS?.stop?.(.1); this.sonS = null; }
  montreVue(k) { for (const t in this.vues) this.vues[t].g.visible = false; if (this.k0?.battant) this.k0.battant.visible = !this.k0.detruite; this.k0 = k; if (!k) return; const n = GENRE[k.type] ? k.type : 'armoire', v = this.vues[n], r = k.ry * DEG; v.g.position.set(k.p[0] + Math.sin(r) * v.z, 0, k.p[1] + Math.cos(r) * v.z); v.g.rotation.y = r; v.g.visible = true; v.g.updateMatrixWorld(true); if (k.battant) k.battant.visible = false; }

  entre(k) {
    const F = this.F, J = F.joueur; if (this.dans || J.cache || k.detruite || F.mourant) return false; F.porter.lache('cache'); const G = this.genre(k), a = k.ry * DEG; F.joueurEtat.vuEntrer = !!(F.alice.enChasse || F.alice.vue?.(J.p)); let e = (J.lacet - a - Math.PI) % (Math.PI * 2); if (e > Math.PI) e -= Math.PI * 2; if (e < -Math.PI) e += Math.PI * 2; J.lacet = a + Math.PI + e; this.e0 = e; this.t0g = J.tangage;
    J.cache = { nom: k.id, type: k.type, k, p: new V(k.p[0] + Math.sin(a) * G.d, 0, k.p[1] + Math.cos(a) * G.d), lacet: a + Math.PI, large: Math.max(G.large, Math.abs(e)), y: G.y, sortie: new V(k.sortie[0], 0, k.sortie[1]) }; J.bas = false; J.lent = J.zoom = false;
    this.dans = k; this.depuis = 0; this.sortirDes = false; this.lacheCourir = F.ent.tenu('courir'); this.lacheAgir = true; this.vide = false; F.ent.mange('agir'); F.ent.mange('accroupi'); F.ent.clicNeuf[0] = false; F.bras.geste('cache'); F.son(G.sons[0], J.cache.p, { v: .5 }); F.secousse(J.p, .4); F.bruit(J.cache.p, F.V.bruit.casier, 'une cachette', 'joueur'); F.fils.lance((function* () { yield ENTRE; if (F.cachettes.dans === k) F.son(G.sons[1], J.p, { v: .4, r: .95 }); })(), 'cachette'); F.dit('cache', { cachette: k.id, vu: F.joueurEtat.vuEntrer }); return true;
  }
  // force : arraché ou repoussé, sans bruit de sortie tranquille
  sort(force) {
    const F = this.F, J = F.joueur, c = J.cache, k = this.dans; if (!c) return false; const p = this.po; if (p) { p.fini = true; p.tenu = false; } J.cache = null; this.dans = null; this.retient = false; this.taitSouffle(); this.montreVue(null); this.montreAlice(); F.hud.souffle(null); F.bras.pose('GD', null); F.joueurEtat.vuEntrer = false; const E = F.espace, i = E.case(c.sortie.x, c.sortie.z, 0, 8, 1), q = i >= 0 ? E.point(i) : c.sortie; J.place(q.x, q.z, J.lacet, J.tangage, 0); J.oeil = c.y; J.bas = false; E.degage(J);
    const G = this.genre(k); if (!force) { F.bras.geste('sort'); F.son(G.sons[0], q, { v: .5, r: 1.05 }); F.bruit(q, F.V.bruit.casier, 'une cachette', 'joueur'); } if (k.porte && k.battant && !k.detruite) F.anime(.6, x => k.porte(Math.sin(x * Math.PI) * .9)); F.dit('sorti', { cachette: c.nom, force: !!force }); return true;
  }

  /* La poignée. Rend vrai si on l'a tenue jusqu'au bout. Si E est déjà enfoncé, cela compte. Avec l'option « gestes simples », un seul appui suffit. */
  *poignee(n = 2, delai, elan) {
    const F = this.F, C = F.V.poignee, k = this.dans; if (!k) return false; const un = F.uni.fois('poignee'), p = this.po = { n, k: 0, t: 0, pris: false, fini: false, tenu: false, delai: delai ?? (un ? C.premier : C.delai), elan: elan ?? C.tient }, moi = this, simple = F.reglages.gesteSimple, q = new V(k.sortie[0], 1, k.sortie[1]); this.retient = false; this.taitSouffle(); F.gestes.montre('poignee'); F.dit('poignee', { n }); let i = 0, tS = 0;
    const remue = v => { F.son(p.pris ? 'poignee_resiste' : 'poignee', q, { v }); F.secousse(F.joueur.p, p.pris ? .55 : .25); if (p.pris) { F.bras.pose('GD', 'tient', { secoue: 1 }); F.peur.coup?.(.25); } }; remue(.9); F.bras.geste('touche');
    yield dt => { if (p.fini || this.dans !== k || F.mourant) return p.fini = true; p.t += dt; const E = F.ent;
      if (!p.pris) { p.k = p.t / p.delai; if (E.tenu('agir') || E.presse('agir')) { E.mange('agir'); p.pris = true; p.t = p.k = 0; tS = .12; F.son('main_agrippe', { v: .7 }); F.bras.pose('GD', 'tient'); } else if (p.t > p.delai) return p.fini = true; return false; }
      if (!simple && !E.tenu('agir')) return p.fini = true; E.mange('agir'); p.k = p.t / p.elan; if (i < n && p.t >= tS) { i++; tS += p.elan / n; remue(1); if (i === n) F.son('metal_force', q, { v: .5 }); } if (p.t >= p.elan) { p.tenu = true; return p.fini = true; } return false; };
    if (this.po === p) this.po = null; if (this.dans) F.bras.pose('GD', null); this.lacheAgir = true; F.journal('poignée', { tenue: p.tenu, pris: p.pris }); if (p.tenu) { F.son('souffle_relache', { v: .5 }); moi.souffle = Math.max(moi.souffle, .5); } return p.tenu;
  }

  maj(dt) {
    const F = this.F, E = F.ent, J = F.joueur, k = this.dans, S = F.V.souffle; if (!k || !J.cache) { if (k && !J.cache) { this.dans = null; this.montreVue(null); this.montreAlice(); F.hud.souffle(null); } this.souffle = Math.min(1, this.souffle + dt / S.revient); return; }
    this.depuis += dt; const c = J.cache, G = this.genre(k), a = doux(lim(this.depuis / ENTRE)); if (this.depuis < ENTRE + .1) { const v = this.e0 * (1 - a); J.lacet = c.lacet + v; c.large = Math.max(G.large, Math.abs(v)); J.tangage = this.t0g * (1 - a); c.y = G.y; if (k.battant && !k.detruite && k.porte) k.porte(Math.sin(a * Math.PI) * .8); } else c.large = G.large;
    if (this.depuis > ENTRE * .7 && this.k0 !== k) this.montreVue(k); this.voile();
    // sortir : s'accroupir, jamais rien d'autre. Demandé pendant que l'on entre : fait dès que l'on est dedans.
    if (E.presse('accroupi') && !F.mourant && !F.fini) { E.mange('accroupi'); this.sortirDes = true; } E.mange('agir'); if (F.mourant || F.fini) return; if (this.sortirDes && this.depuis >= ENTRE && !F.tenu) { this.sortirDes = false; this.sort(); return; }
    if (this.depuis > .7) F.gestes.montre('sortir'); if (this.depuis > 6 && F.nuit > .5 && this.alicePres() < 7) F.gestes.montre('souffle');
    // retenir son souffle : jamais en même temps que la poignée
    const tient = E.tenu('courir'); if (!tient) { this.lacheCourir = false; this.vide = false; } const veut = tient && !this.lacheCourir && !this.vide && !this.po && this.depuis > ENTRE; if (veut && !this.retient && this.souffle > .08) { this.retient = true; F.bras.pose('G', 'bouche'); F.son('souffle_retenu', { v: .55 }); F.uni.fois('geste-souffle'); F.dit('souffle', { oui: true }); }
    else if (!veut && this.retient) this.expire(false); if (this.retient) { this.souffle -= dt / S.air; if (this.souffle <= 0) { this.souffle = 0; this.vide = true; this.expire(true); } } else this.souffle = Math.min(1, this.souffle + dt / S.revient); F.hud.souffle(this.retient || this.souffle < 1 ? this.souffle : null);
    // taper contre la porte : on l'attire, exprès
    if (E.clicNeuf[0]) { E.clicNeuf[0] = false; if (this.depuis > .5 && F.t - this.tT > .7 && !this.po && !F.tenu) this.tape(); }
  }
  // l'air qui sort s'entend : un filet si l'on a lâché tôt, un râle si l'on a tout vidé
  expire(vide) { const F = this.F, court = !vide && this.souffle > .85; this.retient = false; this.taitSouffle(); if (!this.po) F.bras.pose('G', null); F.son(vide ? 'halete' : 'souffle_relache', { v: vide ? .9 : court ? .3 : .6 }); if (!court) F.bruit(F.joueur.p, F.V.bruit.souffle, 'un souffle', 'joueur'); F.dit('souffle', { oui: false, vide }); }
  tape() { const F = this.F, k = this.dans; this.tT = F.t; if (this.retient) { this.retient = false; this.vide = true; F.bras.pose('G', null); } F.bras.geste('tape'); F.son(k.type === 'casier' ? 'casier_coup' : 'porte_coup', F.joueur.p, { v: 1 }); F.secousse(F.joueur.p, .5); F.peur.coup?.(.2); F.uni.fois('geste-taper'); F.bruit(F.joueur.p, F.V.bruit.taper, 'des coups', 'joueur'); F.dit('tape', { cachette: k.id }); if (!F.X.occupe && F.t - (this.tE || -99) > 12) { this.tE = F.t; F.fils.lance(F.X.dis('E19', { v: .9 }), 'e19'); } }

  // jamais son corps coupé par le cadre : à moins de 1,2 m de la porte, son modèle disparaît, les pièces de F.morts prennent sa place
  alicePres() { const A = this.F.alice, k = this.dans; if (!A?.p || !k) return 99; const r = k.ry * DEG, z = this.genre(k).z; return Math.hypot(A.p.x - k.p[0] - Math.sin(r) * z, A.p.z - k.p[1] - Math.cos(r) * z); }
  voile() { const d = this.alicePres(), m = this.masque ? d < 1.45 : d < 1.2; if (m !== this.masque) { this.masque = m; this.F.alice.masque?.(m); } }
  montreAlice() { if (this.masque) { this.masque = false; this.F.alice.masque?.(false); } }
}
