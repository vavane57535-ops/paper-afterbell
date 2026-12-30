// Les figurants du bal : douze élèves et trois amis. Ils dansent, ils se figent, ils posent pour la photo, et le noir du sol peut les prendre.
// Prix léger : animés plus rarement de loin, pas du tout hors du champ, aucune ombre portée pour les élèves (un simple disque sous les pieds).
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { Corps, poseDe, lim, mix, am, doux } from './danse.js';
import { Flaque } from './ombres.js';
const V = THREE.Vector3, PI = Math.PI, DEG = PI / 180, SANS = { bouge() {}, liste: [] };
export const ELEVES = Array.from({ length: 12 }, (_, i) => 'eleve_' + (i + 1)), AMIS = ['simon', 'lysia', 'usayuko'];
const TEINTES = [[1, 1, 1], [1, .84, .70], [.80, .90, 1], [.88, 1, .82], [1, .80, .90], [.86, .82, 1], [1, .96, .74], [.76, .96, .94], [.94, .86, .80], [.98, .76, .72], [.80, .84, .92], [.95, .92, 1]];
// danses : [clip, vitesse]. Chacun part à un moment différent, personne ne fait la même chose que son voisin.
const DANSES = [['danse1', 1], ['danse2', 1], ['danse4', .95], ['danse3', .8], ['danse2', 1.08], ['danse1', .93]];
// poses de la photo : Simon plastronne, Lysia lève les bras, Usayuko serre les mains
const PHOTO = {
  simon: poseDe({ b: [-3, 8, 0], c: [-6, 6, 0], t: [-9, 4, -3], h: [-7, -8, 8] }, [[-4, -10], [.78, -.62, -.10], [-.86, -.46, .22], [-.70, -.50, .50], [0, -.2, 1], .75], [[-4, -10], [.78, -.62, -.10], [-.86, -.46, .22], [-.70, -.50, .50], [0, -.2, 1], .75]),
  lysia: poseDe({ y: .012, b: [-2, -6, 4], c: [-6, -4, 2], t: [-8, 0, -4], h: [-8, 4, -14] }, [[-24, 2], [.58, .80, .12], [.36, .92, .16], [.30, .94, .10], [-.5, .1, .8], .02], [[-18, 6], [.80, .40, .44], [-.10, .88, .46], [-.18, .96, .16], [-.7, .1, .6], .10]),
  usayuko: poseDe({ y: -.004, b: [3, 5, 0], c: [4, 4, 0], t: [4, 0, 2], h: [8, -6, 14] }, [[-8, 24], [.30, -.88, .36], [-.60, .36, .72], [-.66, .72, .20], [.1, .3, .9], .55], [[-8, 24], [.30, -.88, .36], [-.56, .30, .77], [-.62, .76, .20], [.1, .3, .9], .55]),
};
const HUM = { simon: 'rire', lysia: 'rire', usayuko: 'content' }, GARDE = { simon: [.66, .1], lysia: [-.74, .0], usayuko: [.02, -.40] };

export class Figurants {
  constructor(F) {
    this.F = F; this.G = {}; this.t = 0; this.k = 0; this.gel = false; this.n = 0; this.fr = new THREE.Frustum(); this.mm = new THREE.Matrix4(); this.s = new THREE.Sphere(new V(), 1.2); const mk = (nom, modele, i, o) => { const c = new Personnage(F.scene, F.espace, o.lum, { nom, modele, base: F.base, ech: o.ech, allure: 'normal', visage: o.hum || 'content', etat: { visible: false, fin: o.fin } }); this.G[nom] = { nom, i, c, visible: false, pris: null, acc: Math.random() * .1, d: 9, k: 0, pose: null, poids: 0, dep: Math.random() * 6, ry: 0, eleve: o.eleve, photo: false }; };
    ELEVES.forEach((n, i) => mk(n, 'eleve' + (i % 4 + 1), i, { lum: SANS, ech: .94 + (i * 37 % 11) / 100, fin: 160, eleve: 1, hum: ['content', 'sourire', 'rire', 'content'][i * 7 % 4] })); AMIS.forEach((n, i) => mk(n, n, i, { lum: F.lum, ech: { simon: 1.02, lysia: 1, usayuko: 1 }[n], fin: 320 })); this.flaques = [new Flaque(F.scene)]; // la première est prête d'avance : son programme ne se compile pas au moment où quelqu'un disparaît
    const g = new THREE.CircleGeometry(.34, 18).rotateX(-PI / 2); this.disques = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, vertexShader: 'out vec2 u; void main(){ u = position.xz / .34; gl_Position = projectionMatrix * viewMatrix * modelMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'precision highp float; in vec2 u; layout(location = 0) out vec4 s; layout(location = 1) out vec4 n; void main(){ float a = 1. - smoothstep(.15, 1., length(u)); s = vec4(0., 0., 0., a * .62); n = vec4(0.); }' }), ELEVES.length); this.disques.frustumCulled = false; this.disques.userData.sansOmbre = true; this.disques.renderOrder = 1; F.scene.add(this.disques); this.im = new THREE.Matrix4(); }
  async charge() { const L = Object.values(this.G); await Promise.all(L.map(g => g.c.charge())); for (const g of L) { const P = g.c.perso; if (g.eleve) { P.u.uTeinte.value.setRGB(...TEINTES[g.i]); P.mail.userData.sansOmbre = true; P.contour.userData.sansOmbre = true; } else P.contour.userData.sansOmbre = true; P.anim.t = Math.random() * 5; } return this; }

  // ── mise en place
  qui(n) { return this.G[n] || this.G['eleve_' + n]; }
  place(nom, x, z, ry = 0, y = 0) { const g = this.qui(nom); if (!g) return; g.c.place(x, z, ry, y); g.ry = ry; g.c.regard = null; g.pris = null; g.corps?.remet(); const u = g.c.perso?.u; if (u) u.uEncre.value = 0; g.acc = 1; }
  montre(nom, oui = true) { if (nom === 'tous' || nom === 'eleves') { for (const n of nom === 'tous' ? Object.keys(this.G) : ELEVES) this.montre(n, oui); return; } const g = this.qui(nom); if (!g) return; g.visible = oui; g.acc = 1; g.c.montre(oui); if (!oui) this.finPris(g); }
  // éparpille les élèves sur une piste [x0, z0, x1, z1], à distance les uns des autres ; sauf : points à laisser libres [{ x, z, r }]
  piste(z, sauf = [], y = 0) { const P = [], [x0, z0, x1, z1] = z, E = this.F.espace; ELEVES.forEach((n, i) => { let m = null, dm = -1; for (let e = 0; e < 60; e++) { const x = x0 + Math.random() * (x1 - x0), w = z0 + Math.random() * (z1 - z0); if (sauf.some(s => Math.hypot(s.x - x, s.z - w) < (s.r || 1.4))) continue; if (E.G) { const c = E.case(x, w, y, 1); if (c < 0) continue; } let d = 9; for (const p of P) d = Math.min(d, Math.hypot(p[0] - x, p[1] - w)); if (d > dm) { dm = d; m = [x, w]; } if (d > 2.2) break; } if (!m) return; P.push(m); this.place(n, m[0], m[1], Math.random() * 2 * PI, y); this.montre(n, true); }); }

  // ── ce qu'ils font
  // k : 0 debout, 1 en pleine danse. noms : qui (les élèves par défaut)
  danse(k = 1, noms = ELEVES) { this.gel = false; this.k = k; for (const n of noms) { const g = this.qui(n); if (!g || g.pris) continue; g.gel = false; g.k = k; g.photo = false; g.c.humeur(g.eleve ? ['content', 'sourire', 'rire', 'content'][g.i * 7 % 4] : HUM[g.nom]); if (k > .05) { const [c, v] = DANSES[(g.i * 5 + (g.eleve ? 0 : 2)) % DANSES.length]; if (g.clip !== c) { g.clip = c; g.c.geste(c, { boucle: true, fondu: .5, vitesse: v * (.9 + .1 * k), v }); } } else if (g.clip) { g.c.stop(g.clip, .6); g.clip = null; } } }
  // plus personne ne bouge. Les yeux restent ouverts.
  fige(noms = Object.keys(this.G)) { this.gel = noms.length > 12; for (const n of noms) { const g = this.qui(n); if (!g || g.pris) continue; g.gel = true; g.c.humeur('peur'); g.acc = 1; } }
  libre(noms = Object.keys(this.G)) { this.gel = false; for (const n of noms) { const g = this.qui(n); if (g) g.gel = false; } }
  // l'un d'eux n'y tient plus : un sursaut, un pas. À suivre d'avale(nom).
  bronche(nom) { const g = this.qui(nom); if (!g || g.pris) return; g.gel = false; g.c.humeur('terreur'); if (g.clip) { g.c.stop(g.clip, .15); g.clip = null; } g.c.geste('sursaut', { fondu: .08, sortie: .4 }); }
  // le groupe prend la pose devant p, tourné vers ry. oui = false : ils se relâchent
  photo(p, ry = 0, oui = true) { for (const n of AMIS) { const g = this.G[n]; if (!oui) { g.photo = false; continue; } if (!g.visible) continue; if (p) { const [a, b] = GARDE[n], s = Math.sin(ry), c = Math.cos(ry), q = p.x === undefined ? { x: p[0], y: 0, z: p[p.length - 1] } : p; this.place(n, q.x + a * c + b * s, q.z - a * s + b * c, ry, q.y || 0); } if (g.clip) { g.c.stop(g.clip, .3); g.clip = null; } g.gel = false; g.photo = true; g.c.humeur(HUM[n]); } }
  // Lysia fait le pont : la tête à l'envers, face à qui arrive dans son dos. k de 0 (debout) à 1. Son visage regarde vers -ry : place-la de dos.
  pont(k = 1) { this.pontBut = lim(k); const g = this.G.lysia; if (k > 0) { g.photo = false; if (g.clip) { g.c.stop(g.clip, .2); g.clip = null; } g.c.humeur('rire'); } }
  regarde(nom, p) { const g = this.qui(nom); if (g) g.c.regard = p || null; }
  // le noir du sol le prend, sans un cri : la flaque s'ouvre, il s'enfonce, elle se referme. d : durée en secondes
  avale(nom, d = 2.4) { const g = this.qui(nom); if (!g || g.pris || !g.visible) return false; const f = this.flaques.find(f => !f.pris) || (this.flaques.push(new Flaque(this.F.scene)), this.flaques[this.flaques.length - 1]); f.pris = g; f.place(g.c.p.x, g.c.p.y, g.c.p.z); g.pris = { t: 0, d, f, y: g.c.p.y }; g.gel = false; this.F.son?.('avale_noir', { p: new V(g.c.p.x, g.c.p.y + .4, g.c.p.z), v: 1, portee: 24 }); return true; }
  finPris(g) { if (g.pris) { g.c.p.y = g.pris.y; g.pris.f.pris = null; g.pris.f.maj(0, 0); g.pris = null; } }

  // ── chaque image
  maj(dt) {
    this.t += dt; this.n++; const F = this.F, cam = F.cam; cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.mm.multiplyMatrices(cam.projectionMatrix, this.mm.copy(cam.matrixWorld).invert())); for (const n in this.G) { const g = this.G[n], c = g.c; if (!g.visible || !c.perso) continue; const R = c.perso.racine, d = g.d = Math.hypot(c.p.x - cam.position.x, c.p.z - cam.position.z); this.s.center.set(c.p.x, c.p.y + .8, c.p.z); this.s.radius = 1.3; const vu = d < 2 || this.fr.intersectsSphere(this.s) && this.ouverte(c.p); g.acc += dt;
      if (g.pris) { const q = g.pris; q.t += dt; const k = q.t / q.d, s = doux(k, .22, .84); c.p.y = q.y - s * (c.perso.H + .35) * c.ech; c.perso.u.uEncre.value = doux(k, .10, .62) * 1.05; q.f.maj(dt, doux(k, 0, .24) * (1 - doux(k, .80, 1))); if (k >= 1) { this.finPris(g); g.visible = false; c.montre(false); c.perso.u.uEncre.value = 0; continue; } }
      if (g.eleve) R.visible = vu; if (c.perso.contour.visible !== d < (g.eleve ? 9 : 20)) c.perso.contour.visible = d < (g.eleve ? 9 : 20); if (g.gel && !g.pris) { if (g.acc > 1e3) g.acc = 0; if (!g.fige_) { g.fige_ = true; c.maj(1e-4); } continue; } g.fige_ = false; if (!vu && g.eleve) { g.acc = Math.min(g.acc, .1); continue; }
      const pas = !g.eleve || d < 4 ? 0 : d < 8 ? 1 / 31 : d < 14 ? 1 / 21 : 1 / 13; if (g.acc < pas) continue; const h = Math.min(g.acc, .1); g.acc = 0; if (g.eleve && g.clip && !g.pris) c.ry = g.ry + .5 * Math.sin(this.t * .37 + g.dep); this.poses(g, h); c.maj(h); }
    let j = 0; for (const n of ELEVES) { const g = this.G[n]; if (!g.visible || g.pris) continue; this.im.makeTranslation(g.c.p.x, g.c.p.y + .008, g.c.p.z); this.disques.setMatrixAt(j++, this.im); } this.disques.count = j; this.disques.instanceMatrix.needsUpdate = true; }
  // sa pièce est-elle à l'écran ? (l'école le sait déjà, d'ouverture en ouverture)
  ouverte(p) { const B = this.F.B, V = B?.visiblesNoms; if (!V?.length || B.tout) return true; const k = this.F.espace.piece(p.x, p.z, p.y + .3); return !B.groupes[k] || V.includes(k); }
  poses(g, dt) {
    const c = g.c, P = c.perso, pt = g.nom === 'lysia' ? this.pontK = (this.pontK || 0) + lim((this.pontBut || 0) - (this.pontK || 0), -dt / 1.3, dt / 1.3) : 0; g.poids += lim((g.photo ? 1 : 0) - g.poids, -dt / .5, dt / .5); if (g.poids <= 0 && !pt) { if (P.anim.apres && g.nom === 'lysia') for (const h of P.anim.ch) if (h.m0) [h.max, h.raide, h.poids] = h.m0; P.anim.apres = null; return; } if (!g.corps) { g.corps = new Corps(P, { sol: (x, z, y) => this.F.espace.hauteur(x, z, y) }); g.o = { v: new V(), but: PHOTO[g.nom], temps: 0, houle: 0, vif: 6 }; }
    if (g.nom === 'lysia') for (const h of P.anim.ch) { h.m0 ??= [h.max, h.raide, h.poids, h.amorti]; const e = doux(pt), tresse = h.k.length > 4; h.max = mix(h.m0[0], tresse ? 3.1 : h.m0[0], e); h.raide = h.m0[1] * mix(1, tresse ? .02 : 1, e); h.poids = mix(h.m0[2], tresse ? 1.6 : h.m0[2], e); } // la tête en bas, les tresses pendent vraiment
    P.anim.apres = () => { const K = g.corps; if (pt > 0) { K.poids = doux(pt, 0, .22); pont(K, this.t, doux(pt, .08, 1)); return; } K.poids = doux(g.poids); g.o.tr = PHOTO[g.nom][13] + 3 * Math.sin(this.t * .9 + g.dep); g.o.tl = undefined; if (c.regard) { const h = c.tete(new V()); g.o.tl = lim((Math.atan2(c.regard.x - h.x, c.regard.z - h.z) - c.ry) / DEG % 360, -60, 60); } K.maj(dt, g.o); }; }
  libere() { for (const n in this.G) this.G[n].c.libere(); this.disques.removeFromParent(); this.disques.geometry.dispose(); this.disques.material.dispose(); this.flaques.forEach(f => f.libere()); }
}
// Le pont, à partir de debout : le bassin monte vers le ciel, le dos se renverse, les mains rejoignent le sol, la tête pend.
const a = new V(), b = new V(), d = new V(), k = new V(), u = new V(), w = new V(), E = new THREE.Euler();
function pont(C, t, e) {
  const G = C.G, l = Math.sin(t * 2.3) * 1.5, la = C.la.G + C.lb.G, H = C.b0.y, hb = mix(H * .985, Math.min(H * .86, la * .92), e), os = C.os; C.eul('bassin', (-82 + l) * e, 0, 0); C.eul('colonne', (-108 + l) * e, 0, 0); C.eul('torse', (-138 + l) * e, 0, 0); C.eul('cou', -158 * e, 0, 0); C.eul('tete', (-176 + l * 2) * e, 0, 9 * Math.sin(t * 1.1) * e); C.PB.set(C.b0.x, hb, C.b0.z + .06 * e);
  for (const c of ['G', 'D']) { const s = c === 'G' ? 1 : -1; a.copy(C.hc[c]).applyQuaternion(G.bassin).add(C.PB); b.set(s * mix(.09, .13, e), C.ha[c], mix(-.01, .34 * (la / .64), e)); d.copy(b).sub(a); const A = C.la[c], B = C.lb[c], D = lim(d.length(), .1, A + B - .002); d.normalize(); u.set(-1, 0, 0); k.crossVectors(u, d).normalize(); const co = lim((A * A + D * D - B * B) / (2 * A * D), -1, 1), si = Math.sqrt(1 - co * co); w.copy(d).multiplyScalar(co).addScaledVector(k, si); C.viseX('cuisse_' + c, w, u); d.multiplyScalar(D).addScaledVector(w, -A); C.viseX('jambe_' + c, d, u); G['pied_' + c].setFromEuler(E.set(.12, s * .25, 0, 'YXZ')); G['orteil_' + c].setFromEuler(E.set(0, s * .25, 0, 'YXZ'));
    // épaule : la chaîne bassin, colonne, torse, puis le bras jusqu'au sol
    a.copy(C.PB); let q = 'bassin'; for (const n of ['colonne', 'torse', 'epaule_' + c, 'bras_' + c]) { a.add(w.copy(os.get(n).position).applyQuaternion(G[q])); q = n; if (n[0] === 'e') G[n].copy(G.torse); } const A2 = os.get('avant_' + c).position.length(), B2 = os.get('main_' + c).position.length(); b.set(s * .20, .035, a.z - .10).lerp(w.set(s * .12, 1, .05).normalize().multiplyScalar(A2 + B2).applyQuaternion(G.torse).add(a), 1 - doux(e, .55, .95)); d.copy(b).sub(a); const D2 = lim(d.length(), .1, A2 + B2 - .002); d.normalize(); const c2 = lim((A2 * A2 + D2 * D2 - B2 * B2) / (2 * A2 * D2), -1, 1), s2 = Math.sqrt(1 - c2 * c2); k.set(s * .5, 0, -.9); k.addScaledVector(d, -k.dot(d)).normalize(); w.copy(d).multiplyScalar(c2).addScaledVector(k, s2); u.set(0, 0, -1); C.vise('bras_' + c, w, u); d.multiplyScalar(D2).addScaledVector(w, -A2); C.vise('avant_' + c, d, u); k.set(s * .35, -.12, -1).lerp(d.normalize(), 1 - doux(e, .7, 1)); C.vise('main_' + c, k, w.set(-s, 0, -.2)); G['doigts_' + c].copy(G['main_' + c]); G['pouce_' + c].copy(G['main_' + c]); }
  C.applique();
}
