// PORTER, POSER, TENIR UNE MAIN. Le corps porté est le vrai personnage, collé au regard : il ne heurte rien, on ne voit que sa tête et son bras à droite de l'image.
// F.porter.prends(nom)   appelé par la cible de l'allié une fois E tenu ; F.porter.prendsMain('lysia') de même ; F.porter.lache(raison) pose tout, tout de suite
import * as THREE from 'three';
import { Perso } from '../../noyau/perso.js';
import { animations } from '../../noyau/personnage.js';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { commun, NP } from '../../noyau/lumiere.js';
const V = THREE.Vector3, Q = THREE.Quaternion, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, DEG = Math.PI / 180;
// place de la tête dans l'image quand on le porte, et ce qui est propre à chacun
const CORPS = { usayuko: { tete: [.405, -.155, -.50], cou: [10, 90, -10], tourne: 34, penche: 17, souffle: .9, gemit: 1 }, simon: { tete: [.41, -.10, -.54], cou: [-22, 108, -12], tourne: 30, penche: 14, souffle: 1.12, gemit: 1.2 } };
const NG = 44;
export class Porter {
  static SONS = ['halete', 'usayuko_gemit', 'simon_gemit', 'souffle_relache', 'tissu_frotte', 'main_agrippe', 'corps_tombe', 'souffle_simon'];
  constructor(F) { this.F = F; this.qui = null; this.main = null; this.corps = {}; this.t = 0; this.k = 0; this.fatigue = {}; this.tLache = -9; }
  async monte() {
    const F = this.F, bib = await animations(F.base || 'res/'); this.monteGouttes(); await Promise.all(Object.keys(CORPS).map(async nom => { const P = await Perso.charge(nom, bib, { base: (F.base || 'res/') + 'perso/', res: 256 }).catch(e => { F.journal('corps absent', { nom, e: e.message }); return null; }); if (!P) return; P.racine.visible = false; P.racine.traverse(o => { o.userData.sansOmbre = true; o.frustumCulled = false; }); if (P.u.uProf) P.u.uProf.value = .06; P.contour.material.uniforms?.uProf && (P.contour.material.uniforms.uProf.value = .06); P.humeur('dort'); F.scene.add(P.racine); this.corps[nom] = P; this.poseCorps(nom, P); }));
  }
  regle() { } prend() { }
  libere() { this.taitSouffle(); for (const n in this.corps) this.corps[n].libere(); }
  applique() { this.qui = this.main = this.main0 = null; this.videGouttes(); this.t = this.k = 0; this.fatigue = {}; this.tLache = -9; this.F.limite = null; this.taitSouffle(); for (const n in this.corps) this.corps[n].racine.visible = false; }
  taitSouffle() { this.souffle?.stop?.(.2); this.souffle = null; }

  /* La posture : chaque os est tourné pour que son segment suive une direction donnée (repère du corps : +z devant lui, +y haut, +x sa gauche). Marche avec tout squelette aux mêmes noms. */
  oriente(P, a, b, d, roule = 0) { const o = P.os.get(a), e = P.os.get(b); if (!o || !e) return; const pere = o.parent.getWorldQuaternion(new Q()), inv = P.racine.getWorldQuaternion(new Q()).invert(), pr = inv.multiply(pere), but = new V(...d).normalize().applyQuaternion(pr.clone().invert()), repos = o.userData.q0 ||= o.quaternion.clone(), dir = e.position.clone().normalize().applyQuaternion(repos); o.quaternion.setFromUnitVectors(dir, but).multiply(repos); if (roule) o.quaternion.multiply(new Q().setFromAxisAngle(e.position.clone().normalize(), roule * DEG)); o.updateMatrixWorld(true); }
  poseCorps(nom, P) {
    const R = P.racine; R.position.set(0, 0, 0); R.quaternion.identity(); R.updateMatrixWorld(true); const o = (a, b, d, r) => this.oriente(P, a, b, d, r); o('bassin', 'colonne', [0, 1, .20]); o('colonne', 'torse', [.05, 1, .30]); o('torse', 'cou', [.10, 1, .45]); o('cou', 'tete', [.12, .75, .75]); { const t = P.os.get('tete'); t.userData.q0 ||= t.quaternion.clone(); t.quaternion.copy(t.userData.q0).multiply(new Q().setFromEuler(new THREE.Euler(...CORPS[nom].cou.map(a => a * DEG), 'YXZ'))); }
    // son bras gauche passe sur notre nuque, le droit pend
    o('bras_G', 'avant_G', [.95, .35, -.10]); o('avant_G', 'main_G', [.80, .1, .65]); o('main_G', 'doigts_G', [.5, -.75, .5]); o('bras_D', 'avant_D', [-.10, -.75, .62]); o('avant_D', 'main_D', [.10, -.60, .78]); o('main_D', 'doigts_D', [.05, -.92, .35]); for (const c of 'GD') { o('cuisse_' + c, 'jambe_' + c, [0, -1, .15]); o('jambe_' + c, 'pied_' + c, [0, -1, -.35]); } { const b = P.os.get('bras_G'); b?.scale.setScalar(.001); } /* ce bras-là est derrière notre nuque : on ne le voit jamais */ R.updateMatrixWorld(true); const v = P.visee(); this.centres ||= {}; this.centres[nom] = v ? v.c.clone() : new V(0, 1.4, 0); P.b0 = P.os.get('bras_D')?.quaternion.clone(); P.t0 = P.os.get('tete')?.quaternion.clone();
  }

  // ── prendre
  prends(nom) {
    const F = this.F; if (this.qui || this.t || !F.allies.porte(nom)) return false; if (this.main) this.lacheMain('prend'); this.qui = nom; this.k = 0; const f = this.fatigue[nom] ||= { t: 0, pose: 0 }; if (f.pose && F.t - f.pose > F.V.porte.reveil) f.t = 0; f.pose = 0; this.allure(); F.bras.geste('pose'); F.bras.pose('D', 'poignet'); F.son('main_agrippe', { v: .4 }); F.son('tissu_frotte', { v: .7 }); F.secousse(F.joueur.p, .35); F.joueur.bas = false; this.gemit(.5, true);
    this.souffle = F.son('halete', { v: .20, r: .72 * (CORPS[nom]?.souffle || 1), boucle: true }); F.dit('porte', { nom }); F.gestes.montre?.('poser'); return true;
  }
  allure() { const F = this.F, V_ = F.V.porte, n = this.qui; F.limite = n ? Math.max(.7, (V_[n] ?? V_.usayuko) - ((this.fatigue[n]?.t || 0) > V_.evanouiA ? V_.evanoui : 0)) : this.main ? V_.lysia : null; }
  get evanoui() { return !!this.qui && (this.fatigue[this.qui]?.t || 0) > this.F.V.porte.evanouiA; }
  prendsMain(nom = 'lysia') { const F = this.F; if (this.main || this.qui) return false; this.main = this.main0 = nom; this.allure(); F.allies.main(nom, true); F.bras.pose('G', 'main'); F.son('main_agrippe', { v: .5 }); F.gestes.montre?.('poser'); F.journal('main', { nom }); return true; }
  lacheMain(raison) { const F = this.F, n = this.main; if (!n) return; this.main = this.main0 = null; this.allure(); F.bras.pose('G', null); F.allies.main(n, false); this.tLache = F.t; F.journal('main lâchée', { nom: n, raison }); }

  // ── poser : une place où il tient couché, joignable, jamais dans un mur ni sous une porte s'il y a mieux
  ou() {
    const F = this.F, J = F.joueur, E = F.espace, a0 = J.lacet, haut = new V(J.p.x, .5, J.p.z), q = new V(), d = new V(); { const x = J.p.x - Math.sin(a0) * .7, z = J.p.z - Math.cos(a0) * .7, l = F.D.lits.find(l => !l.pris && (Math.hypot(l.p.x - x, l.p.z - z) < 1.3 || Math.hypot(l.p.x - J.p.x, l.p.z - J.p.z) < 1.5)); if (l) return { p: l.p.clone(), ry: l.ry, lit: true }; }
    const libre = (x, z, r) => { const i = E.case(x, z, 0, 0, 1); if (i < 0) return false; for (const b of E.boites) { if (!b.actif || !b.corps || b.c[1] - b.h[1] > .6) continue; const dx = x - b.c[0], dz = z - b.c[2], lx = Math.abs(dx * (b.co ?? 1) - dz * (b.si ?? 0)) - b.h[0], lz = Math.abs(dx * (b.si ?? 0) + dz * (b.co ?? 1)) - b.h[2]; if (Math.max(lx, lz) < r) return false; } return true; }; let mieux = null;
    for (const r of [.75, .55, .95, .35]) for (const da of [0, 28, -28, 60, -60, 95, -95, 135, -135, 180]) {
      const a = a0 + da * DEG, x = J.p.x - Math.sin(a) * r, z = J.p.z - Math.cos(a) * r; if (!libre(x, z, .20)) continue; q.set(x, .5, z); if (!E.touche(haut, q)) continue; let porte = E.voit(F.cam.position, d.set(x, .42, z)) ? 0 : 1.5; for (const p of F.D.portes.values()) { const m = p.milieu(d); if (Math.hypot(m.x - x, m.z - z) < p.l * .5 + .75) { porte += 1; break; } }
      for (let k = 0; k < 8; k++) { const ry = a0 + k * 45 * DEG, ux = Math.sin(ry), uz = Math.cos(ry); let n = 0; for (const s of [-.72, -.36, .36, .72]) if (libre(x + ux * s, z + uz * s, .14)) n++; const note = n * 3 - porte * 4 - Math.abs(da) / 60 - Math.abs(r - .75) - k * .02; if (!mieux || note > mieux.note) mieux = { note, p: new V(x, 0, z), ry, n, porte }; } if (mieux && mieux.n === 4 && !mieux.porte && Math.abs(da) < 40) return mieux; }
    return mieux || { p: J.p.clone().setY(0), ry: a0, n: 0 };
  }
  pose(raison = 'geste') {
    const F = this.F, n = this.qui; if (!n) return false; const o = this.ou(); if (o.lit && raison !== 'geste') { o.p = F.joueur.p.clone().setY(0); o.lit = false; } this.qui = null; this.arrache = ['geste', 'mort'].includes(raison) ? null : { nom: n, t: F.t }; /* tombé des bras sous un coup : il n'est à l'abri que si on l'a couché soi-même */ this.t = 0; this.tLache = F.t; const f = this.fatigue[n]; if (f) f.pose = F.t; this.taitSouffle(); this.allure(); F.bras.pose('D', null); if (this.corps[n]) this.corps[n].racine.visible = false; if (raison !== 'mort') { F.son('corps_tombe', o.p, { v: .4 }); F.son('tissu_frotte', o.p, { v: .6 }); } F.allies.pose(n, o.p, o.ry, raison); F.dit('pose', { nom: n, raison }); return true;
  }
  // qui l'on vient de nous arracher des bras : si l'on meurt là, elle le garde comme si on le portait encore
  perdu() { const q = this.arrache, a = q && this.F.allies.de(q.nom); return a && this.F.t - q.t < 25 && a.etat === 'pose' && Math.hypot(a.p.x - this.F.joueur.p.x, a.p.z - this.F.joueur.p.z) < 14 ? q.nom : null; }
  lache(raison) { if (this.qui) this.pose(raison); if (this.main) this.lacheMain(raison); }
  // il gémit si l'on essaie de courir : on l'entend de loin
  gemit(v = .8, muet) { const F = this.F, c = CORPS[this.qui] || CORPS.usayuko; if (F.t < (this.tG || 0)) return; this.tG = F.t + (muet ? .4 : 1.6); const nom = this.qui + '_gemit', ok = !!F.sons.table[nom]; F.son(ok ? nom : 'souffle_simon', { v, r: ok ? 1 : c.gemit }); this.plainte = 1; if (!muet) { F.bruit(F.joueur.p, F.V.bruit.gemit, 'un gémissement', 'allie'); F.dit('gemit', { nom: this.qui }); } }
  maj(dt) {
    const F = this.F, E = F.ent, J = F.joueur; if (this.t > 0 && (this.t -= dt) <= 0) { this.t = 0; this.pose('geste'); }
    if (this.main0 && !this.main) { this.main0 = null; this.tLache = F.t; F.bras.pose('G', null); this.allure(); } // l'allié a lâché de lui-même
    this.majGouttes(dt); if (!this.qui && !this.main) return; if (F.libre && !this.t && E.presse('objet')) { E.mange('objet'); if (this.main) this.lacheMain('geste'); else { this.t = F.V.tient.poser; F.bras.geste('pose'); F.son('tissu_frotte', { v: .5 }); } }
    if (this.main) { if (J.cache) this.lacheMain('cache'); return; } if (!this.qui) return; if (F.limite === null) this.allure(); const f = this.fatigue[this.qui], av = f.t > F.V.porte.evanouiA; f.t += dt; if (!av && f.t > F.V.porte.evanouiA) { this.allure(); F.son('tissu_frotte', { v: .6 }); F.secousse(J.p, .3); this.souffle?.vol?.(.08, .5); F.dit('evanoui', { nom: this.qui }); F.annonce('Il s’évanouit. Pose-le un moment.', 4); }
    const force = F.libre && E.tenu('courir') && E.axe()[1] > 0; if (!force) this.force = false; else if (!this.force && F.t >= (this.tG || 0)) { this.force = true; this.gemit(); }
  }
  /* Ce qui goutte : Usayuko non bandé laisse une goutte tous les 1,5 m, visible et gênante pendant 60 s (F.porter.gouttes, lu par Alice). */
  monteGouttes() { const f = new Forme(); this.gouttes = []; this.iG = 0; for (let i = 0; i < NG; i++) { const P = [[0, 0, 0]], N = [[0, 1, 0]], U = [[0, 0]], T = []; for (let k = 0; k < 9; k++) { P.push([0, 0, 0]); N.push([0, 1, 0]); U.push([k * .01, i * .01]); T.push([0, 1 + (k + 1) % 9, 1 + k]); } f.brut(P, N, U, T, 'uni', '#5c0a0d'); } const m = this.mG = f.mesh(papier({ garde: 1 })); m.frustumCulled = false; m.userData.sansOmbre = 1; m.geometry.getAttribute('position').setUsage(THREE.DynamicDrawUsage); this.F.scene.add(m); }
  goutte(x, z, r) { const A = this.mG.geometry.getAttribute('position'), i = this.iG++ % NG, y = this.F.espace.hauteur(x, z, 0) + .006 + i * .00005; for (let k = 0; k < 10; k++) { const a = k / 9 * Math.PI * 2, q = k && r ? r * (.72 + .5 * Math.abs(Math.sin(i * 7.3 + k * 2.1))) : 0; A.setXYZ(i * 10 + k, x + Math.cos(a) * q, r ? y : -9, z + Math.sin(a) * q); } A.needsUpdate = true; return i; }
  videGouttes() { if (!this.mG) return; this.gouttes.length = 0; for (let i = 0; i < NG; i++) this.goutte(0, 0, 0); }
  majGouttes() { const F = this.F, G = this.gouttes, P = F.joueur.p; while (G.length && F.t - G[0].t > 60) { const g = G.shift(), A = this.mG.geometry.getAttribute('position'); for (let k = 0; k < 10; k++) A.setY(g.i * 10 + k, -9); A.needsUpdate = true; } if (this.qui !== 'usayuko' || F.allies.de('usayuko')?.bande) return; const d = this.dG; if (d && Math.hypot(P.x - d.x, P.z - d.z) < 1.5) return; this.dG = { x: P.x, z: P.z }; const a = F.joueur.lacet, x = P.x + Math.cos(a) * .3, z = P.z - Math.sin(a) * .3; if (G.length >= NG) G.shift(); G.push({ x, z, t: F.t, i: this.goutte(x, z, .05 + Math.random() * .03) % NG }); }
  // la même lumière de fond que ceux qui marchent
  eclaire(P) { const F = this.F, p = F.joueur.p; let i = F.espace.pieces.findIndex(q => p.x > q.x0 && p.x < q.x1 && p.z > q.z0 && p.z < q.z1 && (q.y0 === undefined || 1 > q.y0 - .3 && 1 < q.y1 - .3)); if (i < 0 || i >= NP) i = NP; const a = commun.uPAmb.value[i], u = P.u; u.uAmb.value.setRGB(a.x * 1.5 + .004, a.y * 1.5 + .004, a.z * 1.5 + .006); u.uDirL.value.set(0, .001, 0); u.uRim.value.setRGB(a.x * .6 + .02, a.y * .62 + .02, a.z * .8 + .03); }
  // le corps suit le regard ; appelé par index.js une fois la caméra en place
  suit(dt) {
    const F = this.F, n = this.qui, P = n && this.corps[n]; for (const x in this.corps) if (x !== n) this.corps[x].racine.visible = false; if (!P) return; const oui = !F.vue && !F.mourant; P.racine.visible = oui; if (!oui) return; const J = F.joueur, c = CORPS[n], mou = this.fatigue[n].t > F.V.porte.evanouiA ? 1 : 0, but = this.t > 0 ? 0 : 1; this.k += (but - this.k) * (1 - Math.exp(-dt * (but ? 7 : 9))); this.mou = (this.mou || 0) + (mou - (this.mou || 0)) * Math.min(1, dt * 3); this.plainte = Math.max(0, (this.plainte || 0) - dt * 2);
    const h = J.bob * .5, v = lim((J.vit || 0) / 1.4), so = Math.sin(F.t * 2.3), t = P.os.get('tete'), b = P.os.get('bras_D'); if (t && P.t0) t.quaternion.copy(P.t0).multiply((this.q1 ||= new Q()).setFromEuler((this.e1 ||= new THREE.Euler()).set((.05 * so + .07 * Math.sin(h * 2) * v + .22 * this.mou - .30 * this.plainte), .05 * Math.sin(h) * v, .06 * Math.sin(h + .6) * v))); if (b && P.b0) b.quaternion.copy(P.b0).multiply(this.q1.setFromEuler(this.e1.set(.16 * Math.sin(h * 1 + 1) * v + .02 * so, 0, .12 * Math.sin(h) * v)));
    const R = P.racine, q = (this.q2 ||= new Q()).setFromEuler(this.e1.set(-c.penche * DEG * .3, Math.PI + c.tourne * DEG, c.penche * DEG, 'YXZ')); this.e1.order = 'XYZ'; const C = this.centres[n], o = (this.v1 ||= new V()).copy(C).applyQuaternion(q), p = (this.v2 ||= new V()).set(c.tete[0] + Math.sin(h) * .010 * v, c.tete[1] - (1 - this.k) * .75 + .006 * so - Math.abs(Math.cos(h)) * .014 * v - .03 * this.mou, c.tete[2] - (1 - this.k) * .12).sub(o); const w = F.cam.getWorldQuaternion(this.q3 ||= new Q()); R.quaternion.copy(w).multiply(q); R.position.copy(p).applyQuaternion(w).add(F.cam.position); R.updateMatrixWorld(true); this.eclaire(P); if (P.visage?.maj(dt)) P.tv.needsUpdate = true;
  }
}
