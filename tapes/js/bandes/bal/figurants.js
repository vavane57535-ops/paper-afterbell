// La foule : douze élèves et deux surveillants. Ils dansent, prennent peur, courent vraiment jusqu'aux salles où ils se cachent, et on les y retrouve.
// Prix léger : animés plus rarement de loin, pas du tout hors du champ, aucune ombre portée pour les élèves (un simple disque sous les pieds).
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { lim, enVue, aLEcran, avance } from './danse.js';
const V = THREE.Vector3, PI = Math.PI, SANS = { bouge() {}, liste: [] }, hyp = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const TEINTES = [[1, 1, 1], [1, .84, .70], [.80, .90, 1], [.88, 1, .82], [1, .80, .90], [.86, .82, 1], [1, .96, .74], [.76, .96, .94], [.94, .86, .80], [.98, .76, .72], [.80, .84, .92], [.95, .92, 1]];
const DANSES = [['danse1', 1], ['danse2', 1], ['danse4', .95], ['danse3', .8], ['danse2', 1.08], ['danse1', .93]], HUM = ['content', 'sourire', 'rire', 'content'];
// où chaque groupe se cache : quatre en maths, quatre à la bibliothèque, quatre derrière le comptoir d'informatique
const SALLES = [{ piece: 'maths', porte: 'maths', x: -25.4, z: -24.2 }, { piece: 'biblio', porte: 'biblio_s', x: 3.2, z: -25.8 }, { piece: 'info', porte: 'info', x: -8.4, z: -5.2 }];
export const FANTOME = { x: 5.2, z: -39.4, ry: PI }, PUNCH = { x: 14.35, z: -40.7, ry: -PI / 2 }, SOUS_BUFFET = { x: 14.2, z: -41.3, ry: 2.1 };
const FETE = ['fenetre', 'couloir', 'bal', 'princesse'];

export class Figurants {
  static SONS = ['foule_bal', 'foule_rit', 'foule_applaudit', 'foule_tait', 'foule_crie', 'toc_porte'];
  constructor(F) {
    this.F = F; this.t = 0; this.w = new V(); const mk = (nom, modele, i, o) => ({ nom, i, etat: 'cache', c: new Personnage(F.scene, F.espace, o.lum, { nom, modele, base: F.base, ech: o.ech, allure: 'normal', visage: 'content', etat: { visible: false, fin: o.fin } }), acc: Math.random() * .1, dep: Math.random() * 6, ry: 0, salle: i / 4 | 0 });
    this.E = Array.from({ length: 12 }, (_, i) => mk('eleve_' + (i + 1), 'eleve' + (i % 4 + 1), i, { lum: SANS, ech: .94 + (i * 37 % 11) / 100, fin: 160 })); this.S = { fantome: mk('fantome', 'daniel', 0, { lum: F.lum, ech: 1.12, fin: 160 }), citrouille: mk('citrouille', 'daniel', 1, { lum: F.lum, ech: 1.04, fin: 160 }) }; this.tous = [...this.E, ...Object.values(this.S)];
  }
  async monte() {
    const F = this.F; await Promise.all(this.tous.map(g => g.c.charge())); for (const g of this.tous) { const P = g.c.perso; if (P.contour) P.contour.userData.sansOmbre = true; if (this.E.includes(g)) { P.u.uTeinte?.value.setRGB?.(...TEINTES[g.i]); P.mail.userData.sansOmbre = true; } else { P.u.uTeinte?.value.setRGB?.(...(g.nom === 'fantome' ? [.82, .82, .9] : [.95, .8, .74])); F.solide({ p: g.c.p, r: .42, si: () => g.c.visible && g.etat !== 'mort' }); } P.anim.t = Math.random() * 5; }
    // le masque de citrouille de la surveillante
    { const f = new Forme(); for (let i = 0; i < 9; i++) { const a = i / 9 * 2 * PI; f.boule([Math.sin(a) * .085, 0, Math.cos(a) * .085], .125, 'papier', i % 2 ? '#d9772b' : '#c9661f', { n: 10 }); } f.cyl([0, .12, 0], [.02, .2, .01], .022, .014, 'veine', '#5d6b34', { n: 7 }); for (const s of [-1, 1]) f.boite([s * .075, .035, .2], [.055, .045, .02], 'tissu', '#17110d', { r: [0, 0, s * 24], b: .008 }); f.boite([0, -.055, .205], [.14, .03, .02], 'tissu', '#17110d', { b: .008 }); const m = this.masque = f.mesh(papier()); m.userData.sansOmbre = true; const b = this.S.citrouille.c.perso.os.get('tete'); m.position.set(0, .13, .015); m.scale.setScalar(1.12); b.add(m); }
    // une chaussure d'élève, seule, dans le couloir
    this.chaussures = Array.from({ length: 3 }, () => { const f = new Forme(); f.boite([0, .018, 0], [.085, .03, .24], 'tissu', '#e6e0d2', { b: .012 }); f.boite([0, .055, -.045], [.08, .06, .14], 'tissu', '#8d3b3f', { b: .024 }); f.boite([0, .045, .065], [.076, .035, .09], 'tissu', '#8d3b3f', { b: .016 }); f.boite([0, .088, -.03], [.03, .008, .09], 'tissu', '#efe9dc'); const m = f.mesh(papier()); m.visible = false; m.userData.sansOmbre = true; F.scene.add(m); return m; });
    const g = new THREE.CircleGeometry(.34, 18).rotateX(-PI / 2); this.disques = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, vertexShader: 'out vec2 u; void main(){ u = position.xz / .34; gl_Position = projectionMatrix * viewMatrix * modelMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'precision highp float; in vec2 u; layout(location = 0) out vec4 s; layout(location = 1) out vec4 n; void main(){ float a = 1. - smoothstep(.15, 1., length(u)); s = vec4(0., 0., 0., a * .62); n = vec4(0.); }' }), 12); this.disques.frustumCulled = false; this.disques.userData.sansOmbre = true; this.disques.renderOrder = 1; F.scene.add(this.disques); this.im = new THREE.Matrix4();
    F.ecoute('ouvre', d => { if (d.qui !== 'joueur' || FETE.includes(F.e.etape)) return; const k = SALLES.findIndex(s => s.porte === d.id || d.id === 'biblio_n' && s.piece === 'biblio' || d.id === 'classe_maths' && s.piece === 'maths' || d.id === 'hall_info' && s.piece === 'info'); if (k >= 0 && F.e.eleves[k] > 0) this.parle(k); });
    F.ecoute('gratte', d => { const k = SALLES.findIndex(s => s.porte === d?.porte); if (k >= 0 && F.e.eleves[k] > 0) F.fils.lance(F.X.seul('X04', { p: F.D.portes.get(SALLES[k].porte).milieu().clone(), portee: 22 }), 'eleveX4'); }); F.ecoute('flash', () => this.flash());
  }
  parle(k) { const F = this.F, id = 'X0' + (k + 1); if (!F.uni.fois('dit:' + id)) return; const g = this.E.find(g => g.salle === k && g.etat !== 'pris'); F.fils.lance(F.X.seul(id, { p: g ? g.c.p.clone().setY(1) : undefined, portee: 18 }), 'eleveX'); }
  get restants() { return this.F.e.eleves.reduce((a, b) => a + b, 0); }

  joue(g, clip, o = {}) { if (g.clip === clip) return; if (g.clip) g.c.stop(g.clip, .25); g.clip = clip; if (clip) g.c.geste(clip, { boucle: true, fondu: .3, ...o }); }
  met(g, x, z, ry = g.c.ry) { g.c.place(x, z, ry, 0); g.ry = ry; g.r = null; g.acc = 1; g.c.regard = null; }
  // éparpille les élèves sur la piste, à distance les uns des autres, sans jamais boucher le passage des portes à la scène ni l'endroit de la photo
  piste() {
    const F = this.F, E = F.espace, P = [], sauf = [[1.6, -33.6, 2.2], [1.6, -36, 1.9], [1.6, -38.5, 2.2], [1.6, -41, 2], [1.6, -43.2, 1.7], [-.6, -40.4, 2.2], [FANTOME.x, FANTOME.z, 1.7], [12, -33.8, 1.8], [.4, -47.6, 1.9], [13.6, -40.7, 1.6]];
    this.E.forEach((g, i) => { let m = null, dm = -1; for (let e = 0; e < 70; e++) { const x = 3.6 + Math.random() * 8.6, z = -46.6 + Math.random() * 11.4; if (sauf.some(s => Math.hypot(s[0] - x, s[1] - z) < s[2]) || E.case(x, z, 0, 1, 1) < 0) continue; let d = 9; for (const p of P) d = Math.min(d, Math.hypot(p[0] - x, p[1] - z)); if (d > dm) { dm = d; m = [x, z]; } if (d > 2) break; } if (!m) m = [6 + i % 4, -44 + (i >> 2)]; P.push(m); this.met(g, m[0], m[1], Math.random() * 2 * PI); g.c.montre(true); this.danse(g); });
  }
  danse(g) { g.etat = 'danse'; const [n, v] = DANSES[g.i * 5 % DANSES.length]; this.joue(g, n, { vitesse: v, fondu: .5 }); g.c.humeur(HUM[g.i * 7 % 4]); }
  // debout, qui regarde ; hum : son visage
  debout(L = this.E, hum = 'surpris', p = null) { for (const g of L) { if (g.etat === 'pris') continue; g.etat = 'debout'; this.joue(g, null); g.c.humeur(hum); g.cible = p; } }
  recule(L, p, d = 1.6) { for (const g of L) { const x = g.c.p.x - p.x, z = g.c.p.z - p.z, l = Math.hypot(x, z) || 1; g.etat = 'debout'; this.joue(g, null); g.c.humeur('peur'); g.cible = p; g.r = { x: g.c.p.x + x / l * d, z: g.c.p.z + z / l * d, vit: 1.1, fin: b => { b.c.face(p, 1, 9); } }; } }
  court(g, x, z, vit = 3.6, fin) { g.etat = 'court'; this.joue(g, null); g.c.allure = 'normal'; g.c.humeur('terreur'); g.cible = null; g.r = { x, z, vit, fin, refait: 9 }; }
  // la foule contre la sortie de secours
  contreLaPorte() { this.E.forEach((g, i) => this.court(g, .4 + (i % 4 - 1.5) * .62, -48.1 + (i >> 2) * .62, 3.2 + (i % 3) * .5, b => { b.etat = 'pousse'; this.joue(b, 'pousse'); b.ry = b.c.ry = PI; })); }
  // un bras noir les envoie au sol ; ils se relèvent ou rampent, puis repartent
  projette(L, p) { for (const [i, g] of L.entries()) { const x = g.c.p.x - p.x, z = g.c.p.z - p.z, l = Math.hypot(x, z) || 1; g.r = null; g.etat = 'projete'; g.vol = { t: 0, x: x / l * (3.4 + i % 2) + (i % 3 - 1) * 1.3, z: z / l * 2.6 }; g.c.humeur('mal'); this.joue(g, null); g.c.geste(i % 2 ? 'chute_arriere' : 'chute_avant', { fondu: .06, sortie: .4 }); } }
  // chacun file à sa salle et s'y cache pour de bon
  fuit() { this.E.forEach((g, i) => { const go = () => { const q = this.coin(g); this.court(g, q.x, q.z, 3.1 + (i % 4) * .28, b => this.tapi(b)); }; if (g.etat === 'projete') { g.puis = go; return; } go(); }); }
  coin(g) { const s = SALLES[g.salle], k = g.i % 4, E = this.F.espace, i = E.case(s.x + (k % 2) * .95, s.z + (k >> 1) * .95, 0, 14, 1); return i >= 0 ? E.point(i) : new V(s.x, 0, s.z); }
  tapi(g) { g.etat = 'cache'; g.r = null; g.c.allure = 'peur'; g.c.humeur('terreur'); this.joue(g, g.i % 3 ? 'cache' : 'a_genoux'); const p = this.F.D.portes.get(SALLES[g.salle].porte).milieu(this.w); g.c.ry = g.ry = Math.atan2(p.x - g.c.p.x, p.z - g.c.p.z); }
  // Alice en a pris un dans la salle k. On n'en voit rien : une chaussure glisse jusque dans le couloir.
  pris(k) { const F = this.F, g = [...this.E].reverse().find(g => g.salle === k && !g.aOter && g.etat !== 'pris'); if (g) g.aOter = true; const p = F.D.portes.get(SALLES[k].porte), m = p.milieu(this.w).clone(), n = p.vers, s = -1, o = this.chaussures[k]; o.visible = true; const y = .005, a0 = Math.random() * 3; F.anime(.9, q => { const d = .2 + 1.5 * q; o.position.set(m.x + n.x * s * d, y, m.z + n.z * s * d + (Math.abs(n.x) > .5 ? .3 * q : 0)); o.rotation.set(0, a0 + 5 * q, q > .97 ? .1 : 0); o.updateMatrixWorld(true); }); this.F.son('drap_dechire', m, { v: .25, portee: 14 }); }
  flash() { const F = this.F, c = F.cam.position, d = new V(0, 0, -1).applyQuaternion(F.cam.quaternion); let n = 0; for (const g of this.E) { if (!g.c.visible || hyp(g.c.p, c) > 8) continue; this.w.copy(g.c.p).setY(1.3).sub(c).normalize(); if (this.w.dot(d) < .85 || !enVue(F, g.c.p)) continue; if (g.etat === 'danse' || g.etat === 'cache') g.c.geste('sursaut', { masque: 'haut', fondu: .08, sortie: .4 }); n++; } return n; }
  // les fenêtres : au duel, ceux qui restent sortent. Vus de dehors, ils courent dans l'herbe.
  delivre() { let i = 0; for (const g of this.E) { if (g.etat === 'pris' || g.aOter) continue; const k = i++; if (enVue(this.F, g.c.p)) continue; this.met(g, -9 + k * 1.35, -54.5 - (k % 3) * 1.7, PI); this.court(g, -11 + k * 1.8, -66 - (k % 4), 3.2, b => { b.etat = 'debout'; b.c.humeur('peur'); b.ry = b.c.ry = 0; }); } }

  regle() { }
  applique(e) {
    const F = this.F, bal = FETE.includes(e.etape), D = F.D; for (const g of this.tous) { Object.assign(g, { r: null, vol: null, puis: null, cible: null, aOter: false, clip: null }); g.c.perso.anim.gestes.length = 0; g.c.allure = 'normal'; g.c.montre(false); } for (const o of this.chaussures) o.visible = false; const { fantome: f, citrouille: c } = this.S;
    if (bal) { this.piste(); this.met(f, FANTOME.x, FANTOME.z, FANTOME.ry); f.etat = 'debout'; f.c.montre(true); f.c.humeur('rire'); this.met(c, PUNCH.x, PUNCH.z, PUNCH.ry); c.etat = 'debout'; c.c.montre(true); D.drap?.('pose'); return; }
    this.E.forEach(g => { const reste = e.eleves[g.salle], k = g.i % 4; if (k >= reste) { g.etat = 'pris'; return; } const q = this.coin(g); this.met(g, q.x, q.z); g.c.montre(true); this.tapi(g); }); f.etat = 'mort'; this.corps(c);
  }
  corps(c = this.S.citrouille) { this.met(c, SOUS_BUFFET.x, SOUS_BUFFET.z, SOUS_BUFFET.ry); c.etat = 'mort'; c.c.humeur('mort'); c.c.montre(true); this.joue(c, 'a_terre', { fondu: 0, vitesse: 0 }); }
  prend() { }

  maj(dt) {
    const F = this.F, cam = F.cam.position, J = F.joueur; this.t += dt; let j = 0; for (const g of this.tous) { const c = g.c; if (!c.visible) continue; if (g.aOter && !enVue(F, c.p)) { g.aOter = false; g.etat = 'pris'; c.montre(false); continue; }
      const d = Math.hypot(c.p.x - cam.x, c.p.z - cam.z), eleve = this.E.includes(g), vu = g !== this.S.fantome && (d < 1.6 || aLEcran(F, c.p)); c.perso.racine.visible = vu; if (c.perso.contour && !c.perso.x?.vivant) c.perso.contour.visible = vu && d < (eleve ? 9 : 18); g.acc += dt;
      if (g.vol) { const v = g.vol, k = Math.max(0, 1 - v.t / .7); v.t += dt; if (k > 0) { c.v.set(v.x * k, 0, v.z * k); c.vit = 0; F.espace.bouge(c, dt); } if (v.t > 2.3 && !v.leve) { v.leve = true; c.geste('releve_ventre', { fondu: .25, sortie: .3, vitesse: 1.6 }); } if (v.t > 4) { g.vol = null; const f = g.puis; g.puis = null; g.etat = 'debout'; f?.(); } }
      else if (g.r) { if (avance(F, c, g.r, dt)) { const f = g.r.fin; g.r = null; f?.(g); } }
      else { c.vit = 0; if (g.etat === 'danse') { c.ry = g.ry + .5 * Math.sin(this.t * .37 + g.dep); if (d < .75 && !J.cache) { const x = c.p.x - J.p.x, z = c.p.z - J.p.z, l = Math.hypot(x, z) || 1; c.v.set(x / l, 0, z / l); F.espace.bouge(c, dt); } } else if (g.cible) { c.face(g.cible, dt, 3); c.regard = g.regard ||= new V(); c.regard.copy(g.cible).setY(2); } else if (g.etat === 'cache') c.regard = vu && d < 4 ? cam : null; else if (g.nom === 'citrouille' && g.etat === 'debout') c.regard = d < 3.5 ? cam : null; }
      if (g.etat !== 'mort' && eleve) { this.im.makeTranslation(c.p.x, c.p.y + .008, c.p.z); this.disques.setMatrixAt(j++, this.im); }
      if (g.etat === 'mort') { if (!g.pose_) { c.maj(.05); g.pose_ = true; } c.perso.racine.position.copy(c.p); continue; } g.pose_ = false; if (!vu) { g.acc = Math.min(g.acc, .1); continue; } const pas = !eleve || d < 4 || g.vol ? 0 : d < 8 ? 1 / 31 : d < 14 ? 1 / 21 : 1 / 13; if (g.acc < pas) continue; const h = lim(g.acc, 0, .1); g.acc = 0; c.maj(h); }
    this.disques.count = j; this.disques.instanceMatrix.needsUpdate = true;
  }
  libere() { for (const g of this.tous) g.c.libere(); this.disques.geometry.dispose(); this.disques.material.dispose(); }
}
