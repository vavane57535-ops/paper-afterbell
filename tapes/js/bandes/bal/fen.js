// FEN. Elle ne dit jamais un mot : une main, deux coups, un regard. Elle reste dehors jusqu'à la dernière étape, et on la voit souvent.
// F.fen.lieu : 'fenetre' (étape 1) 'assise' 'ronde' 'vitre' (elle coupe les pics) 'porte' (derrière la sortie de secours) 'scene' (fins.js la tient) 'loin'
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { lim, mix, doux, tend, enVue, aLEcran } from './danse.js';
const V = THREE.Vector3, Q = THREE.Quaternion, PI = Math.PI, hyp = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const FEN = { x: 18.4, z: -4 }, DEHORS = ['dehors', 'cour', 'patio', 'toits'], VITRES = ['manche1', 'usayuko', 'viande'], PORTE = ['chaine', 'plan', 'collier', 'fuite'];
export const ECH = 1.26;
// repos du corps enragé, venu du dessin
const Vf = (x, y, z) => new V(x, y, z).normalize(), base3 = (d, o) => new THREE.Matrix4().makeBasis(d, o, new V().crossVectors(d, o));
const BRAS = Object.fromEntries([['G', 1], ['D', -1]].map(([c, s]) => { const i = base3(Vf(s * .656, -.755, 0), Vf(s * .755, .656, 0)).invert(); return [c, (d, z) => { const D = Vf(...d), O = new V().crossVectors(D, Vf(...z)).multiplyScalar(-s).normalize(); return new Q().setFromRotationMatrix(base3(D, O).multiply(i)); }]; }));
const tour = (x, y, z) => new Q().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
const POSE = [['colonne', tour(.30, -.10, .22)], ['torse', tour(.38, -.22, .40)], ['cou', tour(.20, -.20, .40)], ['tete', tour(.10, -.16, .36)], ['bras_D', BRAS.D([-.40, -.90, .16], [0, .1, 1])], ['epaule_G', tour(.2, -.1, .42)], ['bras_G', BRAS.G([.985, -.10, .14], [-.12, 0, 1])], ['avant_G', BRAS.G([.10, -.98, .16], [-.1, .16, 1])]];

const AX = new V(-.491, -.795, -.355), U = new V(-.775, .585, -.239), W = new V(.398, .158, -.904);
// la main droite tournée d'un bloc : les doigts vers `vers`, le tranchant de la main debout
const sensMain = (vers, haut) => { const y = vers.clone().normalize(), x = haut.clone().addScaledVector(y, -haut.dot(y)).normalize(), m = new THREE.Matrix4().makeBasis(x, y, new V().crossVectors(x, y)), l = new THREE.Matrix4().makeBasis(U, AX, W.clone().negate()); return new Q().setFromRotationMatrix(m.multiply(l.transpose())); };
const HAUT = new V(0, 1, 0), DANS = sensMain(new V(0, -.10, 1), new V(0, 1, 0));

export class Fen {
  static SONS = ['doigt_verre', 'toc_vitre', 'toc_porte', 'secours_coups', 'metal_force', 'metal_lache', 'fenetre_leve', 'fenetre_ouvre', 'pic_casse', 'pic_sort', 'brique_bombe', 'film_papier', 'tissu_frotte', 'fen_grogne', 'pointe_verre'];
  constructor(F) { this.F = F; this.lieu = 'loin'; this.t = 0; this.w = new V(); this.w2 = new V(); this.bras = { G: { p: null, k: 0, but: 0, q: new V() }, D: { p: null, k: 0, but: 0, q: new V() } }; this.sig = null; this.herisse = this.herisse_ = 0; this.bas = this.bas_ = 0; this.rage_ = this.rageV = this.lame_ = this.lameV = 0; this.ouv = 0; }
  async monte() {
    const F = this.F, c = this.c = new Personnage(F.scene, F.espace, F.lum, { nom: 'fen', modele: 'fen', base: F.base, ech: ECH, allure: 'normal', visage: 'triste', etat: { visible: false, fin: 384 } }); await c.charge(); c.muet = true; const P = c.perso, o = P.os; if (P.contour) P.contour.userData.sansOmbre = true; this.forme(0, 0); P.anim.apres = (A, dt) => this.pose(A, dt);
    F.solide({ p: c.p, r: .5, si: () => c.visible && this.lieu === 'scene' });
    // l'éclat noir, planté dans la paume, et le bandage
    { const f = new Forme(); f.cyl([0, -.04, 0], [.010, .09, .008], .017, .012, 'uni', '#7d6aa6', { n: 5 }); f.cyl([.010, .09, .008], [.026, .17, .002], .012, .001, 'uni', '#c9bce6', { n: 5 }); f.cyl([.004, .03, .002], [.050, .085, -.012], .008, .001, 'uni', '#a898cf', { n: 5 }); this.eclat = f.mesh(papier()); this.eclat.userData.sansOmbre = true; this.eclat.frustumCulled = false; F.scene.add(this.eclat); this.eclat.visible = false; }
    // (sa main, vue, est l'os griffe_D : AX va du poignet au bout des doigts, U en travers, W en épaisseur ; mesuré sur le modèle)
    { const f = new Forme(), L = [], n = 60; for (let i = 0; i <= n; i++) { const a = i * 1.05, y = -.040 + .080 * i / n; L.push([Math.cos(a) * .0425, y + .003 * Math.sin(i * 2.3), Math.sin(a) * .0300]); } f.tube(L, .0078, 'tissu', '#efece4', { n: 5 }); f.boite([.040, .020, .012], [.012, .036, .026], 'tissu', '#dcd6c8', { b: .003, r: [0, 0, 14] }); this.bande = f.mesh(papier()); this.bande.userData.sansOmbre = true; this.bande.frustumCulled = false; this.nBande = this.bande.geometry.index.count; const d = o.get('griffe_D'), M = new THREE.Matrix4().makeBasis(U, AX, W.clone().negate());
      this.gBande = new THREE.Group(); this.gBande.add(this.bande); d.add(this.gBande); this.gBande.quaternion.setFromRotationMatrix(M); this.gBande.position.copy(AX).multiplyScalar(.500).addScaledVector(U, .0145).addScaledVector(W, -.004); this.creux = new THREE.Object3D(); d.add(this.creux); this.creux.position.copy(AX).multiplyScalar(.27).addScaledVector(U, .015).addScaledVector(W, .042); this.creux.quaternion.copy(this.gBande.quaternion); }
    this.fenetre(); this.cibles();
    F.ecoute('repere', () => { this.tape_ = true; }); F.ecoute('rentre', () => this.alarme()); F.ecoute('piece', d => { if (d?.vers === 'hall') this.passe(); }); F.ecoute('flash', () => { if (this.c.visible && this.lieu !== 'scene' && hyp(this.c.p, F.cam.position) < 7 && enVue(F, this.c.p) && F.t - (this.flT ?? -99) > 15) { this.flT = F.t; this.non(false); } });
  }
  // la fenêtre de l'infirmerie : son carreau du milieu coulisse vers le haut
  fenetre() {
    const F = this.F, B = F.B, w = this.wF = B.fenetres.find(q => q.id === 'if0'), t = w.ouv, m = .055, nx = t.nx || 3, ny = t.ny || 2, lx = (t.l - 2 * m) / nx, ly = (t.h - 2 * m) / ny, x0 = t.c - t.l / 2 + m, y0 = t.y + m, i0 = nx >> 1; this.baie = { x0: x0 + i0 * lx, x1: x0 + (i0 + 1) * lx, y0, y1: y0 + ly, ly };
    // le verre de ce carreau quitte le décor : il appartient maintenant au châssis mobile
    for (const k in B.groupes) if (!k.startsWith('o:')) B.groupes[k].traverse(q => { if (!q.isMesh || !q.material.transparent || !q.geometry.index) return; const P = q.geometry.attributes.position.array, I = q.geometry.index, b = this.baie; let fait = false; for (let i = 0; i < I.count; i += 3) if ([0, 1, 2].every(j => { const a = I.array[i + j] * 3; return Math.abs(P[a + 2] - t.pos) < .04 && P[a] > b.x0 - .01 && P[a] < b.x1 + .01 && P[a + 1] > b.y0 - .01 && P[a + 1] < b.y1 + .01; })) { I.array[i + 1] = I.array[i + 2] = I.array[i]; fait = true; } if (fait) I.needsUpdate = true; });
    const g = this.chassis = new THREE.Group(), f = new Forme(), b = this.baie, L = b.x1 - b.x0, c = '#e2dccd'; f.boite([0, .02, 0], [L, .045, .034], 'metal_peint', c, { b: .006 }); f.boite([0, ly - .02, 0], [L, .04, .034], 'metal_peint', c, { b: .006 }); for (const s of [-1, 1]) f.boite([s * (L / 2 - .018), ly / 2, 0], [.036, ly, .034], 'metal_peint', c, { b: .006 }); f.boite([0, .052, -.026], [.16, .018, .03], 'metal', '#b9a26a', { b: .005 }); g.add(f.mesh(papier())); g.position.set(t.c, y0, t.pos - .046); F.scene.add(g);
    // la buée de D (une seule vitre peinte) est recoupée carreau par carreau : celle du milieu bouge avec le châssis
    const o = F.D._vitre; if (o) { o.updateMatrixWorld(true); const P = o.geometry.attributes.position, U = o.geometry.attributes.uv, Z = new V().fromBufferAttribute(P, 0).applyMatrix4(o.matrixWorld).z, X0 = t.c - (t.l - .1) / 2, X1 = t.c + (t.l - .1) / 2, Y0 = t.y + .05, Y1 = t.y + t.h - .05, plan = (a0, b0, a1, b1, z, ox = 0, oy = 0) => { const G = new THREE.BufferGeometry(), L = [[a1, b0], [a0, b0], [a0, b1], [a1, b1]]; G.setAttribute('position', new THREE.Float32BufferAttribute(L.flatMap(([a, b]) => [a - ox, b - oy, z]), 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(L.flatMap(() => [0, 0, -1]), 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(L.flatMap(([a, b]) => [(X1 - a) / (X1 - X0), (b - Y0) / (Y1 - Y0)]), 2)); G.setIndex([0, 1, 2, 0, 2, 3]); const M = new THREE.Mesh(G, o.material); M.userData.sansOmbre = true; M.renderOrder = 3; this.voiles.push(M); return M; };
      this.voiles = []; o.geometry.setDrawRange(0, 0); for (const q of [plan(X0, Y0, b.x0, Y1, Z), plan(b.x1, Y0, X1, Y1, Z), plan(b.x0, b.y1, b.x1, Y1, Z)]) F.scene.add(q); g.add(plan(b.x0, Y0, b.x1, b.y1, Z - (t.pos - .046), t.c, y0)); this.toile = { X0, X1, Y0, Y1 }; }
  }
  buee(k) { this.F.D.lapin?.(this.dessin = k); }
  // où est le bout du trait, dans le monde
  trait(k, o) { let r = k * LAPIN_L, p = LAPIN[0][0]; boucle: for (const S of LAPIN) for (let i = 1; i < S.length; i++) { const l = Math.hypot(S[i][0] - S[i - 1][0], S[i][1] - S[i - 1][1]); p = S[i]; if ((r -= l) <= 0) break boucle; } const t = this.toile || { X0: 17, X1: 19.8, Y0: .9, Y1: 2.75 }, L = t.X1 - t.X0, H = t.Y1 - t.Y0, h = H / L, q = Math.min(h * .78, .42), u = .5 - q / 2 + .16 + p[0] / 256 * q, v = 1 - (h * .5 - q / 2 + p[1] / 256 * q) / h; return o.set(t.X1 - u * L, t.Y0 + v * H, this.wF.ouv.pos + .05); }

  cibles() {
    const F = this.F, T = F.V.tient, o = this.rep = new THREE.Object3D(), b = this.baie; o.position.set(FEN.x, (b.y0 + b.y1) / 2, -4.10); F.scene.add(o); o.updateMatrixWorld(true); const m = this.repM = new THREE.Object3D(); F.scene.add(m);
    F.inter.ajoute({ obj: o, c: [0, 0, 0], h: [1.25, .5, .05], b: this.wF.b, portee: 2.2, marge: .02, titre: () => this.phase === 'ferme' ? 'Fen, à la vitre' : 'La fenêtre', actif: () => this.phase === 'ferme' && this.lieu === 'fenetre', actions: () => [{ l: 'Ouvrir', fait: () => this.ouvre() }] });
    F.inter.ajoute({ obj: m, c: [0, 0, 0], h: [.24, .20, .22], b: this.wF.b, portee: 1.9, marge: .12, titre: () => 'La main de Fen', actif: () => ['eclat', 'bande'].includes(this.phase) && !this.occupee, actions: () => this.phase === 'eclat' ? [{ l: 'Retirer l’éclat', maintien: T.eclat, pendant: k => this.tire(k), lache: () => this.tire(0), fait: () => this.retire() }] : [{ l: 'Bander', maintien: T.bandage, pendant: k => this.enroule(k), lache: () => this.enroule(0), fait: () => this.bandee() }] });
  }
  dis(id, o) { return this.F.X.dis(id, o); }
  parle(nom, L, prio = 2, fin) { const F = this.F; F.X.lance('fen ' + nom, L, { prio, fin }); }
  ouvre() {
    const F = this.F, H = this; if (this.phase !== 'ferme') return; this.phase = 'monte'; F.e.faits.fenetre = true; F.bras.geste?.('pousse', { p: this.rep.position }); F.son('fenetre_leve', this.rep.position, { v: .9 }); F.anime(1.1, k => { H.ouv = k; H.glisse(); }); F.histoire.but?.('main'); this.c.humeur('triste');
    F.fils.lance((function* () { yield .9; H.main('D', H.w2.set(FEN.x + .06, 1.17, -4.42).clone(), 1.6); yield 1.1; H.phase = 'eclat'; })(), 'fen main'); this.parle('main', function* () { yield .6; yield* H.dis('E02'); });
  }
  glisse() { this.chassis.position.y = this.baie.y0 + this.ouv * (this.baie.ly - .10); }
  tire(k) { this.tireK = k; if (k > 0 && !this.tireS) { this.tireS = this.F.son('pointe_verre', this.repM.position, { v: .35 }); this.c.humeur('mal'); } if (!k) { this.tireS?.stop?.(.1); this.tireS = null; } }
  retire() {
    const F = this.F, H = this, e = this.eclat, p0 = e.getWorldPosition(new V()), sol = new V(p0.x + .1, .015, p0.z - .28); this.tire(0); this.occupee = true; this.lacheE = true; F.son('pic_casse', p0, { v: .4 }); this.c.humeur('surpris'); F.anime(.55, k => { e.position.lerpVectors(p0, sol, k).y = mix(p0.y, sol.y, k * k); e.rotation.set(k * 7, 0, k * 4); if (k >= 1) { F.son('brique_bombe', sol, { v: .12 }); } });
    this.parle('eclat', function* () { yield .5; yield* H.dis('E03'); H.phase = 'bande'; H.occupee = false; H.c.humeur('triste'); yield* H.oui(); }); F.fils.lance((function* () { yield 1.4; F.anime(1.2, k => e.scale.setScalar(Math.max(.001, 1 - k))); yield 1.3; e.visible = false; })(), 'fen poudre'); // il tombe en poussière
  }
  enroule(k) { if (k > 0 && !this.parlB) { this.parlB = true; this.parle('soin', this.causeSoin()); } this.gBande.visible = k > 0 || this.F.e.fen.bandage; this.bande.geometry.setDrawRange(0, Math.floor(this.nBande / 3 * lim(k || (this.F.e.fen.bandage ? 1 : 0))) * 3); const n = Math.floor(k * 4); if (n && n !== this.nT) { this.F.son('film_papier', this.repM.position, { v: .35 }); } this.nT = n; }
  *causeSoin_() { yield* this.dis('E04'); yield* this.oui(); yield* this.dis('E04b'); }
  causeSoin() { const H = this; return function* () { yield* H.causeSoin_(); }; }
  bandee() {
    const F = this.F, H = this; F.e.fen.bandage = true; this.enroule(1); this.phase = 'dessine'; F.indice('code'); F.dit('bande', { nom: 'fen' }); this.c.humeur('calme'); F.histoire.but?.('');
    F.fils.lance((function* () { yield .8; H.main('D', new V(FEN.x + .1, 1.75, -3.74), 2.2); yield .7; F.regardeVers(H.trait(.5, new V()).lerp(new V(FEN.x, 1.55, -3.9), .5), 1.3, 2.6); /* on regardait sa main : le dessin et son visage sont plus haut */ F.son('fenetre_leve', H.rep.position, { v: .5, r: 1.15 }); F.anime(.9, k => { H.ouv = 1 - k; H.glisse(); }); yield 1; H.main('D', H.trait(0, new V()), 2.2); yield .5; let k = 0, s = 0; H.main('D', H.tr ||= new V(), 3); yield dt => { k = Math.min(1, k + dt / 3.6); H.trait(k, H.tr); if ((s -= dt) < 0) { s = .45; F.son('doigt_verre', H.tr, { v: .35, r: .9 + Math.random() * .3 }); } if (k - H.dessin > .02 || k >= 1) H.buee(k); return k >= 1; }; H.main('D', null); yield .4;
      yield () => !F.X.occupe; yield* F.X.seul('E05'); yield .5;
      // elle regarde derrière nous. Il n'y a rien.
      H.c.humeur('peur'); H.herisse = 1; H.oeil = new V(16, 1.6, -11); F.son('fen_grogne', H.c.p, { v: .35 }); F.peur.tais?.(1.6); yield 2.6; H.herisse = 0; H.oeil = null; H.c.humeur('triste');
      yield* F.X.seul('E06a'); yield* H.non(); yield* F.X.seul('E06b'); H.phase = 'finie'; F.e.faits.soignee = true; F.histoire.soignee?.(); })(), 'fen dessin');
  }
  // ── son langage : un geste ET des coups
  *oui(coups = true) { this.sig = { t: 0, n: 2, type: 'oui' }; yield .28; for (let i = 0; i < 2; i++) { if (coups) this.coup(); yield .30; } yield .25; }
  *non_(coups = true) { this.sig = { t: 0, n: 2, type: 'non' }; yield .45; if (coups) this.coup(); yield .6; }
  non(coups = true) { const g = this.non_(coups); if (coups) return g; this.F.fils.lance(g, 'fen non'); }
  coup(v = .8) { const F = this.F, porte = this.lieu === 'porte', p = this.w.copy(this.c.p).setY(1.3); F.son(porte ? 'toc_porte' : 'toc_vitre', p, { v, r: porte ? .7 : .85, portee: 26 }); if (porte) F.legende('toc', p, 1); }
  // la main cote va vers p (suivi) ; null la relâche
  main(cote, p, vif = 3) { const b = this.bras[cote]; if (p) { b.p = p; b.but = 1; if (b.k < .02) b.q.copy(p); } else b.but = 0; b.vif = vif; }

  // ── forme enragée : lame au bras droit, grosse patte à gauche
  forme(k, lame = k) { const o = this.c.perso.os, e = (n, v) => o.get(n)?.scale.setScalar(v ? 1 : .001); this.rageV = k ? 1 : 0; this.lameV = lame ? 1 : 0; for (const n of ['gueule', 'dard0', 'panache0', 'patte_G', 'tache_T', 'tache_H']) e(n, k); e('queue0', !k); e('griffe_G', !k); e('lame_D', lame); e('avant_D', !lame); }
  pose(A, dt) {
    const P = this.c.perso, o = P.os, am = 1 - Math.exp(-dt * 14); this.rage_ += (this.rageV - this.rage_) * am; this.herisse_ += (this.herisse - this.herisse_) * (1 - Math.exp(-dt * 6)); this.bas_ += (this.bas - this.bas_) * (1 - Math.exp(-dt * 4)); const R = this.Ra ||= new Q(), a = this.Rb ||= new Q(), t = this.Rc ||= new Q(), E = this.Re ||= new THREE.Euler();
    if (this.bas_ > .01) { const k = this.bas_; o.get('bassin').position.y -= .34 * k; for (const c of 'GD') { o.get('cuisse_' + c).quaternion.multiply(t.setFromEuler(E.set(-1.05 * k, 0, 0))); o.get('jambe_' + c).quaternion.multiply(t.setFromEuler(E.set(1.55 * k, 0, 0))); o.get('pied_' + c).quaternion.multiply(t.setFromEuler(E.set(-.5 * k, 0, 0))); } o.get('colonne').quaternion.multiply(t.setFromEuler(E.set(.26 * k, 0, 0))); o.get('torse').quaternion.multiply(t.setFromEuler(E.set(.24 * k, 0, 0))); o.get('cou').quaternion.multiply(t.setFromEuler(E.set(-.30 * k, 0, 0))); }
    if (this.rage_ > .004 && !this.lutte) { A.racine.updateWorldMatrix(true, false); A.racine.getWorldQuaternion(R).invert(); for (const [n, q] of POSE) { const b = o.get(n); b.parent.updateWorldMatrix(true, false); b.parent.getWorldQuaternion(a).premultiply(R).invert(); b.quaternion.slerp(t.copy(a).multiply(q), this.rage_ * (this.poseR ?? 1)); } }
    if (this.herisse_ > .01) { const k = 1 + .32 * this.herisse_ + .04 * Math.sin(this.t * 31) * this.herisse_; for (const n of ['epi0', 'ch_tempe_D0', 'ch_tempe_G0', 'queue1', 'queue3']) o.get(n)?.scale.setScalar(k); this.her = true; } else if (this.her) { this.her = false; for (const n of ['epi0', 'ch_tempe_D0', 'ch_tempe_G0', 'queue1', 'queue3']) o.get(n)?.scale.setScalar(1); }
    const s = this.sig; if (s) { s.t += dt; const k = s.t / .95; if (k >= 1) this.sig = null; else { const e = Math.sin(k * PI); o.get('tete').quaternion.multiply(t.setFromEuler(s.type === 'oui' ? E.set(.34 * Math.sin(k * PI * 4) * e + .10 * e, 0, 0) : E.set(0, .55 * Math.sin(k * PI * 4) * e, 0))); } }
    for (const c of 'GD') { const b = this.bras[c]; b.k += lim(b.but - b.k, -dt * 2.2, dt * 2.2); if (b.k > 0 && b.p) { b.q.lerp(b.p, 1 - Math.exp(-dt * (b.vif || 3) * 2)); tend(P, c, b.q, doux(b.k), this.coude ||= new V(-.5, -.6, .4)); if (c === 'D' && (this.doigt || this.lieu === 'fenetre' && ['ferme', 'dessine'].includes(this.phase))) { const m = o.get('griffe_D'); m.parent.updateWorldMatrix(true, false); m.quaternion.slerp(m.parent.getWorldQuaternion(a).invert().multiply(this.doigt ? DANS : sensMain(this.vise_ = m.getWorldPosition(this.vise_ || new V()).sub(b.q).negate(), HAUT)), doux(b.k)); } } }
  }

  // ── où elle est, selon l'histoire
  va(lieu) {
    const F = this.F, c = this.c; if (this.lieu === lieu) return; this.lieu = lieu; this.bas = 0; this.bras.G.but = this.bras.D.but = 0; this.wV = null; this.oeil = null; this.clip && c.stop(this.clip, .2); this.clip = null; c.chemin = null; c.montre(lieu !== 'loin'); const joue = (n, o) => { this.clip = n; c.geste(n, { boucle: true, fondu: .3, ...o }); };
    if (lieu === 'fenetre') { c.place(FEN.x + .02, FEN.z + (this.phase === 'ferme' ? 1.27 : .80), PI, 0); this.bas = 1; this.main('G', new V(FEN.x - .42, .98, -3.46), 3); c.humeur('triste'); } if (lieu === 'assise') { c.place(FEN.x - 1.2, FEN.z + 2.4, .35, 0); joue('assis'); c.humeur('fatigue'); } if (lieu === 'porte') { c.place(.4, -50.05, 0, 0); c.humeur('serre'); } if (lieu === 'vitre') c.montre(false);
  }
  regleLieu() { const k = this.F.e.etape; if (this.lieu === 'scene' || this.lieu === 'ronde') return; if (k === 'fenetre') this.va('fenetre'); else if (['couloir', 'bal', 'princesse'].includes(k)) this.va(this.phase === 'finie' || k !== 'couloir' ? 'assise' : 'suivre'); else if (VITRES.includes(k)) this.va('vitre'); else if (PORTE.includes(k)) this.va('porte'); else this.va('loin'); }
  derriere(oui) { if (oui) this.va('porte'); this.aux = !!oui; }
  // elle passe une fois derrière les vitres du hall
  passe() { const F = this.F, k = F.e.etape, H = this, c = this.c; if (!['couloir', 'bal'].includes(k) || !F.uni.fois('fen passe')) return; this.va('loin'); this.lieu = 'ronde'; c.place(-8.5, -1.6, PI / 2, 0); c.montre(true); c.allure = 'furtif'; c.chemin = [new V(9, 0, -1.6)]; F.fils.lance((function* () { let t = 0; yield dt => { t += dt; return c.suit(dt, 2.1) || t > 9; }; c.allure = 'normal'; H.lieu = 'loin'; H.regleLieu(); })(), 'fen passe'); }
  // Alice revient vers le gymnase : elle tape vite, on peut s'y fier
  alarme() { const F = this.F, H = this; if (this.lieu !== 'porte' || F.zone !== 'gym' && F.zone !== 'coulisses') return; F.fils.lance((function* () { for (let i = 0; i < 6; i++) { H.coup(1); yield .17; } })(), 'fen alarme'); }
  // la fenêtre la plus proche du joueur, dans sa pièce
  autreVitre() { const F = this.F, J = F.joueur.p; let m = null, d = 1e9; for (const w of F.B.fenetres) { if (w.piece !== F.zone || !w.dehors || w.dehors === 'patio' || w.y > 1.6 || w.ouv.depoli) continue; const x = w.axe === 'x' ? w.pos : w.c, z = w.axe === 'x' ? w.c : w.pos, l = Math.hypot(J.x - x, J.z - z); if (l < d) { d = l; m = w; } } return m; }
  devant(w) { const E = this.F.espace, a = w.axe === 'x', s = E.piece(a ? w.pos + .8 : w.c, a ? w.c : w.pos + .8, 0) === w.piece ? -1 : 1, x = a ? w.pos + s * .75 : w.c, z = a ? w.c : w.pos + s * .75; return { x, z, ry: a ? -s * PI / 2 : s > 0 ? PI : 0, v: new V(a ? w.pos + s * .05 : w.c + .2, 1.45, a ? w.c + .2 : w.pos + s * .05), s }; }

  regle() { }
  applique(e) {
    const F = this.F, c = this.c; this.forme(0, 0); this.rage_ = 0; this.poseR = 1; this.lutte = false; c.perso.anim.gestes.length = 0; this.clip = null; c.allure = 'normal'; this.lieu = ''; this.sig = null; this.herisse = this.herisse_ = 0; this.oeil = null; this.aux = false; this.tape_ = false; this.occupee = false; this.parlB = false; this.montreT = 0; for (const b of Object.values(this.bras)) { b.k = b.but = 0; b.p = null; }
    const soin = !!e.fen.bandage, ouv = !!e.faits.fenetre; this.phase = soin ? 'finie' : e.etape !== 'fenetre' ? 'partie' : 'ferme'; if (this.phase === 'ferme' && ouv) { e.faits.fenetre = false; } this.ouv = 0; this.glisse(); this.buee(soin ? 1 : 0); this.lacheE = false; this.eclat.visible = !soin && this.phase === 'ferme'; this.eclat.scale.setScalar(1); this.gBande.visible = soin; this.bande.geometry.setDrawRange(0, soin ? Infinity : 0); if (soin && !e.faits.soignee) e.faits.soignee = true; this.regleLieu(); this.bas_ = this.bas; if (this.c.visible) this.c.maj(0);
  }
  prend(e) { e.fen.bandage = !!this.F.e.fen.bandage; e.fen.brique = !!this.F.e.fen.brique; }

  maj(dt) {
    const F = this.F, c = this.c, J = F.joueur.p; this.t += dt; if (this.lieu !== 'scene') this.regleLieu(); const d = hyp(c.p, J);
    // pour toucher la vitre du bout du doigt, elle recule d'un demi-pas ; pour tendre la main à l'intérieur, elle se colle au mur
    if (this.lieu === 'fenetre') { const z = FEN.z + (this.phase === 'ferme' ? 1.27 : this.phase === 'dessine' && this.bras.D.but ? 1.34 : .80); c.p.z += (z - c.p.z) * (1 - Math.exp(-dt * 4)); c.regard = this.oeil || F.cam.position; if (this.phase === 'ferme') { this.tapT = (this.tapT ?? 2) - dt; if (this.tapT < 0) { this.tapT = 5.5; const H = this; this.main('D', this.w2.set(FEN.x + .16, 1.36, -3.90).clone(), 4); F.fils.lance((function* () { yield .55; for (let i = 0; i < 2; i++) { H.bras.D.q.z += .05; F.son('doigt_verre', H.rep.position, { v: .7, portee: 20 }); yield .26; } yield 1.2; if (H.phase === 'ferme') H.main('D', null); })(), 'fen tape'); if (F.uni.fois('dit:E01') && F.t > 1) F.fils.lance((function* () { yield 1; yield* F.X.seul('E01'); })(), 'fen E01'); } }
      // planté devant elle : elle finit par montrer la porte
      if (this.phase === 'finie' && d < 3 && F.zone === 'infirmerie') { this.montreT += dt; if (this.montreT > 20) { this.montreT = -20; this.main('G', this.w.set(FEN.x - .7, 1.6, -3.92).clone(), 3); const H = this; F.fils.lance((function* () { yield 3; H.main('G', null); })(), 'fen montre'); } } }
    else if (this.lieu === 'suivre') { if (!c.visible) { c.place(10.3, -3.3, PI, 0); c.montre(true); c.humeur('triste'); this.bas = .6; } if (F.zone === 'direction' && d < 5 && F.uni.fois('fen suit')) this.coup(); c.regard = F.cam.position; }
    else if (this.lieu === 'assise') { const pres = F.zone === 'infirmerie' && Math.abs(J.x - c.p.x) < 3 && J.z > -7; c.regard = pres ? F.cam.position : null; }
    else if (this.lieu === 'vitre') this.auxVitres(dt, d); else if (this.lieu === 'porte') { c.regard = d < 7 ? F.cam.position : null; if (!this.aux) this.bras.D.but = this.bras.D.p && this.doigt ? 1 : 0; }
    this.suitMain(); if (!c.visible) return; const vu = this.lieu === 'scene' || aLEcran(F, c.p, 1.8) || d < 3; c.perso.racine.visible = vu; if (c.perso.contour && !c.perso.x?.vivant) c.perso.contour.visible = vu; if (vu) c.maj(dt);
  }
  // l'éclat et la cible suivent la main
  suitMain() { const m = this.creux; if (!['ferme', 'monte', 'eclat', 'bande'].includes(this.phase) || !this.c.visible) { if (!this.lacheE) this.eclat.visible = false; return; } const p = m.getWorldPosition(this.w); this.repM.position.copy(p); this.repM.updateMatrixWorld(true); if (this.lacheE) return; const e = this.eclat; e.visible = true; m.getWorldQuaternion(e.quaternion).multiply(this.piq ||= new Q().setFromEuler(new THREE.Euler(-PI / 2 + .35, 0, .22))); e.position.copy(p).addScaledVector(this.w2.set(0, 1, 0).applyQuaternion(e.quaternion), .012 + .10 * (this.tireK || 0)); }
  // dehors, elle coupe les pics des vitres. Si on la regarde, elle s'arrête et pose la main à plat sur le verre.
  auxVitres(dt, d) {
    const F = this.F, c = this.c, w = this.wV; this.vT = (this.vT || 0) - dt; if (this.vT <= 0) { this.vT = 1.2; const n = this.autreVitre(); if (n && n !== w && (!c.visible || !enVue(F, c.p))) { const q = this.devant(n); if (!enVue(F, q)) { this.wV = n; this.pV = q; c.place(q.x, q.z, q.ry, 0); c.montre(true); c.humeur('colere'); this.calme = 0; } } }
    if (!this.wV || !c.visible) return; const q = this.pV, vue = F.zone === this.wV.piece && d < 6 && enVue(F, c.p) && this.w.copy(c.p).setY(1.4).sub(F.cam.position).normalize().dot(this.w2.set(0, 0, -1).applyQuaternion(F.cam.quaternion)) > .9;
    if (this.tape_) { this.tape_ = false; if (F.zone === this.wV.piece && d < 9) { c.geste('frappe2', { masque: 'haut', fondu: .06, sortie: .3 }); F.son('toc_vitre', q.v, { v: 1.3, r: .6, portee: 30 }); F.secousse(q.v, .2); } }
    this.calme = vue ? Math.min(3, (this.calme || 0) + dt) : Math.max(0, (this.calme || 0) - dt * .5); if (this.calme > .5) { c.regard = F.cam.position; this.main('G', q.v, 4); c.humeur('triste'); return; } c.regard = null; this.main('G', null); c.humeur('colere'); this.cT = (this.cT ?? 1) - dt;
    if (this.cT <= 0) { this.cT = 1.5 + Math.random() * 1.6; c.geste(['frappe1', 'frappe2', 'balaye'][Math.random() * 3 | 0], { masque: 'haut', fondu: .08, sortie: .3 }); const H = this; F.fils.lance((function* () { yield .22; if (F.zone === H.wV?.piece) F.son('pic_casse', q.v, { v: .5, portee: 16 }); yield .8; if (F.zone === H.wV?.piece) F.son('pic_sort', q.v, { v: .25, portee: 12 }); })(), 'fen coupe'); }
  }

  // ── derrière la sortie de secours
  // la porte s'ouvre de dix centimètres : un doigt bandé, un œil, des cheveux roux
  entrouvre(k) { const p = this.F.D.portes.get('secours'); for (const q of [p, p.autre]) if (q) { q.cible = q.a = .24 * k; q.pose(); } }
  doigtDans(oui) { this.doigt = !!oui; if (oui) this.main('D', this.w2.set(.45, 1.07, -48.61).clone(), 9); else this.main('D', null); if (oui) { this.c.place(.565, -50.09, -.12, 0); this.bas = .30; } }
  // elle lâche la porte et crève le mur, à côté. Le trou est déjà plein de pics. Elle les casse, ils repoussent.
  *brique() {
    const F = this.F, c = this.c, D = F.D, p = new V(2, 1.35, -49.2); this.doigtDans(false); this.bas = 0; c.place(2, -50.1, 0, 0); F.regardeVers(p, 1.4, 4); yield .55; F.son('brique_bombe', p, { v: .8 }); c.geste('frappe3', { fondu: .06 }); yield .28; F.son('mur_creve', p, { v: 1, portee: 34 }); F.secousse(p, .8); D.brique(1, 0); F.e.fen.brique = true; const R = this.poing ||= new V(2, 1.35, -49.0); this.main('D', R, 9); yield .3; F.son('pic_sort', p, { v: .7 }); D.brique(1, 1); yield .5; for (let i = 0; i < 2; i++) { F.son('pic_casse', p, { v: .8 }); D.brique(1, 0); yield .28; F.son('pic_sort', p, { v: .6 }); D.brique(1, 1); yield .42; } this.main('D', null); this.sig = { t: 0, type: 'non' }; yield .4; this.lieu = 'porte'; this.coup(); yield .6; c.place(.4, -50.05, 0, 0);
  }
  // Alice passe devant une vitre et Fen est derrière : la vitre de cette pièce, ou null (alice.js le demande pour s'arrêter net, une fois)
  vitre(piece) { const w = this.wV; return this.lieu === 'vitre' && w && w.piece === piece && this.c.visible ? new V(this.pV.v.x, 1.45, this.pV.v.z) : null; }
  // fins.js la prend et la rend
  tiens() { this.va('scene'); this.c.montre(true); return this.c; }
  libere() { this.c?.libere(); for (const m of this.voiles || []) m.geometry.dispose(); }
}
// le lapin de D (decor.js, dessinLapin), dans le même ordre : pour que le doigt suive le trait
const arc = (cx, cy, rx, ry, a, b, n, r = 0) => Array.from({ length: n + 1 }, (_, i) => { const t = (a + (b - a) * i / n) * PI / 180, u = Math.cos(t) * rx, v = Math.sin(t) * ry, q = r * PI / 180; return [cx + u * Math.cos(q) - v * Math.sin(q), cy + u * Math.sin(q) + v * Math.cos(q)]; });
const LAPIN = [arc(128, 178, 50, 42, -112, 250, 46), arc(104, 84, 15, 56, 78, 446, 40, -9), arc(152, 82, 15, 58, 100, 462, 40, 10), arc(110, 170, 3, 4, 0, 360, 8), arc(147, 169, 3, 4, 0, 360, 8), [[122, 187], [134, 187], [128, 194], [128, 202]], arc(120, 201, 8, 6, 0, 170, 9), arc(136, 201, 8, 6, 180, 10, 9), [[96, 190], [58, 183]], [[96, 197], [60, 203]], [[160, 189], [198, 180]], [[160, 197], [197, 202]]];
const LAPIN_L = LAPIN.reduce((s, S) => { for (let i = 1; i < S.length; i++) s += Math.hypot(S[i][0] - S[i - 1][0], S[i][1] - S[i - 1][1]); return s; }, 0);
