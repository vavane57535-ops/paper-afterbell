// Les mains du joueur en vue subjective : ses vrais bras, pliés à la main dans l'espace de la caméra.
import * as THREE from 'three';
import { materiaux } from './encre.js';
const V3 = THREE.Vector3, M4 = THREE.Matrix4, v = (x, y, z) => new V3(x, y, z), lisse = (k, dt) => 1 - Math.exp(-k * dt);
// garde seulement les triangles attachés aux os voulus (mêmes sommets, autre index)
export function decoupe(g, os, garde) {
  const I = g.index, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, n = si.count, ok = new Uint8Array(n); for (let i = 0; i < n; i++) { let m = -1, q = 0; for (let k = 0; k < 4; k++) { const w = sw.getComponent(i, k); if (w > m) { m = w; q = si.getComponent(i, k); } } ok[i] = garde(os[q]) ? 1 : 0; }
  const o = []; for (let i = 0; i < I.count; i += 3) { const a = I.getX(i), b = I.getX(i + 1), c = I.getX(i + 2); if (ok[a] && ok[b] && ok[c]) o.push(a, b, c); } const h = new THREE.BufferGeometry(); for (const k in g.attributes) h.setAttribute(k, g.attributes[k]); h.setIndex(o); h.boundingSphere = new THREE.Sphere(v(0, 0, 0), 1e4); return h;
}
const BRAS = /^(bras|avant|main|doigts|pouce)_/;
// corps du joueur vu par lui-même : ni tête, ni cheveux, ni bras
export function corpsSeul(P) { const L = [...P.os].filter(([n]) => !/^(bassin|colonne|torse|cou|cuisse|jambe|pied|orteil|epaule)/.test(n)).map(([n]) => n), non = new Set(L); const noms = P.mail.skeleton.bones.map(b => b.name); non.delete('racine'); const tete = new Set(['tete', 'cou', ...noms.filter(n => BRAS.test(n))]); const sous = new Set(); P.os.get('tete')?.traverse(b => sous.add(b.name)); const g = decoupe(P.mail.geometry, noms, n => !tete.has(n) && !sous.has(n)); P.mail.geometry = g; P.contour.visible = false; P.contour.geometry = g; P.anim.ch = P.anim.ch.filter(c => !sous.has(c.k[0].b.name)); }
/* Poses : poignet W, sens des doigts F, dos de la main N, coude vers P, doigts repliés c. x vers l'extérieur du corps ; z négatif = devant. */
const POSES = {
  bas: { W: [.21, -.52, -.12], F: [0, -.9, -.4], N: [.9, 0, -.2], P: [.5, -.4, .7], c: .5 },
  lampe: { W: [.165, -.185, -.335], F: [-.52, .40, -.62], N: [.62, .74, .1], P: [.75, -.75, .2], c: 1.55 },
  lampeBas: { W: [.20, -.27, -.27], F: [-.42, -.1, -.8], N: [.6, .8, .1], P: [.75, -.7, .3], c: 1.55 },
  peur: { W: [.10, -.23, -.27], F: [-.62, .62, -.35], N: [.35, .35, -.85], P: [.8, -.6, .1], c: 1.1 },
  tend: { W: [.09, -.10, -.44], F: [-.05, .72, -.66], N: [.1, .62, .75], P: [.8, -.6, .1], c: .25 },
  protege: { W: [.17, -.10, -.36], F: [-.45, .85, -.2], N: [.1, .2, .95], P: [.9, -.4, .1], c: .45 },
  prise: { W: [.25, -.27, -.34], F: [-.35, .75, -.55], N: [.3, .1, .9], P: [.9, -.6, .1], c: .8 },
  bouche: { W: [.085, -.165, -.17], F: [-.85, .45, .1], N: [.3, .3, -.9], P: [.85, -.5, .1], c: .7 },
  volant: { W: [.17, -.245, -.40], F: [-.35, .7, -.6], N: [.45, .5, -.6], P: [.8, -.6, .1], c: 1.6 },
  objet: { W: [.10, -.19, -.32], F: [-.5, .25, -.8], N: [.2, -.8, -.4], P: [.8, -.7, .1], c: .9 },
  soin: { W: [.02, -.19, -.29], F: [-.9, .15, -.3], N: [.1, .75, .6], P: [.85, -.5, .1], c: .9 }
};
const R0 = new THREE.Matrix4().makeRotationY(Math.PI), t1 = v(0, 0, 0), t2 = v(0, 0, 0), t3 = v(0, 0, 0), A = new M4(), B = new M4(), C = new M4(), D = new M4();
const base = (o, x, n) => { t1.copy(x).normalize(); t2.copy(n).addScaledVector(t1, -n.dot(t1)); if (t2.lengthSq() < 1e-6) t2.set(t1.y, t1.z, t1.x).addScaledVector(t1, -t2.dot(t1)); t2.normalize(); t3.crossVectors(t1, t2); return o.makeBasis(t1.clone(), t2.clone(), t3.clone()); };
// transformation rigide : le point p (avec ses directions a, n) va au point q (directions b, m)
const rigide = (o, p, a, n, q, b, m) => { base(A, a, n); base(B, b, m); o.copy(B).multiply(A.transpose()); C.makeTranslation(-p.x, -p.y, -p.z); o.multiply(C); D.makeTranslation(q.x, q.y, q.z); return o.premultiply(D); };
export class Bras {
  constructor(jeu) { this.jeu = jeu; this.g = new THREE.Group(); this.g.matrixAutoUpdate = false; this.g.userData.sansOmbre = true; this.c = {}; this.lag = v(0, 0, 0); this.bal = v(0, 0, 0); this.tr = 0; this.forceD = null; this.forceG = null; for (const s of ['D', 'G']) this.c[s] = { W: v(.2, -.6, -.1), F: v(0, -1, 0), N: v(1, 0, 0), P: v(1, -1, 0), c: .5 }; this.torche(); }
  // personnage chargé : on reprend sa peau et ses manches
  pose(P) {
    this.vide(); const m = P.mail, S = m.skeleton, noms = S.bones.map(b => b.name), g = decoupe(P.origine || m.geometry, noms, n => BRAS.test(n)), M = materiaux(P.plein.uniforms.uCarte.value, null); this.u = M.u; this.u.uProf.value = .05; this.u.uTrait.value = .0012; if (P.x.contour) M.u.uCont.value.copy(P.u.uCont.value); this.P = P;
    this.os = S.bones.map(() => { const b = new THREE.Bone(); b.matrixAutoUpdate = b.matrixWorldAutoUpdate = false; return b; }); this.inv = S.boneInverses.map(b => b.clone()); const k = this.sk = new THREE.Skeleton(this.os, this.inv); this.X = this.inv.map(() => new M4()); this.bi = this.inv.map(b => b.clone().invert()); const I = Object.fromEntries(noms.map((n, i) => [n, i])), pos = n => v(0, 0, 0).setFromMatrixPosition(this.bi[I[n]]); this.I = I; this.L = {};
    for (const s of ['D', 'G']) { if (!(('bras_' + s) in I)) return this.vide(); const e = pos('bras_' + s), c = pos('avant_' + s), w = pos('main_' + s), d = pos('doigts_' + s), p = pos('pouce_' + s); const F = d.clone().sub(w).normalize(), N = v(s === 'G' ? 1 : -1, 1, 0).addScaledVector(F, -v(s === 'G' ? 1 : -1, 1, 0).dot(F)).normalize(); this.L[s] = { e, c, w, d, p, F, N, l1: c.distanceTo(e), l2: w.distanceTo(c), lat: v(0, 0, 0).crossVectors(F, N).normalize(), ar: v(0, 0, -1) }; }
    this.ech = Math.min(1.25, .39 / (this.L.D.l1 + this.L.D.l2)); this.m = []; for (const mat of [M.plein]) { const q = new THREE.SkinnedMesh(g, mat); q.bindMode = 'detached'; q.bind(k, new M4()); q.bindMatrix.copy(m.bindMatrix); q.bindMatrixInverse.identity(); q.frustumCulled = false; q.matrixAutoUpdate = false; q.userData.sansOmbre = true; q.renderOrder = -2; this.g.add(q); this.m.push(q); } this.mats = [M.plein, M.contour]; if (!this.g.parent) this.jeu.scene3.add(this.g);
  }
  vide() { for (const q of this.m || []) { q.removeFromParent(); q.geometry.dispose(); } this.mats?.forEach(m => m.dispose()); this.sk?.dispose(); this.m = []; this.u = null; this.L = null; }
  torche() { const pts = [[0, -.075], [.0125, -.075], [.0135, -.07], [.0135, .035], [.016, .042], [.0215, .062], [.0225, .085], [.019, .086]].map(([x, y]) => new THREE.Vector2(x, y)); const g = new THREE.LatheGeometry(pts, 18), T = this.t = new THREE.Group(), J = this.jeu; g.rotateX(-Math.PI / 2); this.mT = J.matLien('#3a3d42', 0).clone(); this.mT.uniforms = { ...J.matLien('#3a3d42', 0).uniforms, c: { value: new THREE.Color('#16181b') } }; this.mV = J.matLien('#ffffff', 1).clone(); this.mV.uniforms = { ...J.matLien('#ffffff', 1).uniforms, c: { value: new THREE.Color(0, 0, 0) }, l: { value: 1 } }; const a = new THREE.Mesh(g, this.mT), b = new THREE.Mesh(new THREE.CircleGeometry(.019, 16), this.mV), an = new THREE.Mesh(new THREE.TorusGeometry(.0142, .0016, 6, 18), this.mT); b.position.z = -.0855; b.rotation.y = Math.PI; an.position.z = -.03; for (const m of [this.mT, this.mV]) { m.vertexShader = m.vertexShader.replace(/gl_Position = ([^;]+);/, 'gl_Position = $1; gl_Position.z = mix(-gl_Position.w, gl_Position.z, .05);'); } T.add(a, b, an); T.traverse(o => { o.frustumCulled = false; o.userData.sansOmbre = true; o.renderOrder = -2; }); this.g.add(T); }
  /* o : {lampe, focus, course, peur, cache, vit, dl:[lacet, tangage], bob:[x,y]} */
  maj(dt, C, o) {
    if (!this.L) { this.g.visible = false; return; } this.g.visible = !o.cache; if (o.cache) return; const D = this.forceD || (o.lampe ? (o.course ? 'lampeBas' : 'lampe') : o.peur > .72 ? 'peur' : 'bas'), G = this.forceG || (o.peur > .6 && !o.course ? 'peur' : 'bas');
    this.lag.x += ((-(o.dl?.[0] || 0) * 2.6) - this.lag.x) * lisse(9, dt); this.lag.y += (((o.dl?.[1] || 0) * 2.2) - this.lag.y) * lisse(9, dt); this.lag.x = Math.max(-.09, Math.min(.09, this.lag.x)); this.lag.y = Math.max(-.07, Math.min(.07, this.lag.y)); this.tr += dt; const T = this.tr, am = .0025 + (o.peur || 0) * .008, ph = o.phase || 0, av = Math.min(1, (o.vit || 0) / 2.4), co = o.course ? 2.1 : 1; C.updateMatrixWorld(); const W = C.matrixWorld; this.g.matrix.identity(); this.g.matrixWorld.identity();
    for (const [s, n, S] of [['D', D, 1], ['G', G, -1]]) {
      const q = POSES[n] || POSES.bas, c = this.c[s], k = lisse(n === 'protege' ? 16 : 8.5, dt), L = this.L[s], tre = v(Math.sin(T * 31 + S) + Math.sin(T * 47), Math.sin(T * 37 + S * 2) + Math.cos(T * 53), Math.sin(T * 29)).multiplyScalar(am * .35); const dx = Math.sin(ph + (S > 0 ? 0 : Math.PI)) * .012 * av * co, dy = -Math.abs(Math.cos(ph)) * .011 * av * co + Math.sin(T * 1.6 + S) * .0035;
      c.W.lerp(t1.set(q.W[0] * S, q.W[1], q.W[2]), k); c.F.lerp(t1.set(q.F[0] * S, q.F[1], q.F[2]), k); c.N.lerp(t1.set(q.N[0] * S, q.N[1], q.N[2]), k); c.P.lerp(t1.set(q.P[0] * S, q.P[1], q.P[2]), k); c.c += (q.c - c.c) * k; const w = c.W.clone().add(tre).add(t1.set(dx + this.lag.x * .55, dy + this.lag.y * .55, Math.sin(ph * 2) * .006 * av)); const e = v(.135 * S, -.235, .03).add(t1.set(this.lag.x * .3, this.lag.y * .3, 0)); const l1 = L.l1 * this.ech, l2 = L.l2 * this.ech;
      const d = w.clone().sub(e); let l = d.length(); const mx = (l1 + l2) * .995; if (l > mx) { e.addScaledVector(d, (l - mx) / l); l = mx; } const dn = w.clone().sub(e).normalize(), a = (l1 * l1 - l2 * l2 + l * l) / (2 * l), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)), po = c.P.clone().addScaledVector(dn, -c.P.dot(dn)).normalize(), co2 = e.clone().addScaledVector(dn, a).addScaledVector(po, h);
      const X = (nom, m) => { const i = this.I[nom + '_' + s]; if (i !== undefined) this.X[i].copy(m); return m; }, ech = new M4().makeScale(this.ech, this.ech, this.ech), fait = (p, a1, n1, q1, b1, m1) => { const o2 = new M4(); rigide(o2, p, a1, n1, q1, b1, m1); return o2.multiply(new M4().makeTranslation(p.x, p.y, p.z)).multiply(ech).multiply(new M4().makeTranslation(-p.x, -p.y, -p.z)); };
      const mb = fait(L.e, t3.copy(L.c).sub(L.e).clone(), L.ar, e, co2.clone().sub(e), po); X('bras', mb); X('epaule', mb); const mf = fait(L.c, L.w.clone().sub(L.c), L.ar, co2, w.clone().sub(co2), po); X('avant', mf); const mm = fait(L.w, L.F, L.N, w, c.F, c.N); X('main', mm); const plie = (p, ax, an) => new M4().makeTranslation(p.x, p.y, p.z).multiply(new M4().makeRotationAxis(ax, an)).multiply(new M4().makeTranslation(-p.x, -p.y, -p.z)); X('doigts', mm.clone().multiply(plie(L.d, L.lat, -c.c * .95))); X('pouce', mm.clone().multiply(plie(L.p, L.lat, -c.c * .55)));
      if (s === 'D') { const pa = L.d.clone().lerp(L.w, .38).addScaledVector(L.N, -.026).applyMatrix4(mm); this.pris = pa; }
    }
    for (let i = 0; i < this.os.length; i++) this.os[i].matrixWorld.copy(W).multiply(this.X[i]).multiply(this.bi[i]);
    this.t.visible = D.startsWith('lampe') || !!o.lampeVue; if (this.t.visible && this.pris) { this.t.position.copy(this.pris); this.t.rotation.set(this.lag.y * 1.2 + (o.course ? -.35 : .02), -this.lag.x * 1.2 + .05 + (o.course ? .3 : 0), 0); this.t.updateMatrix(); this.t.matrix.premultiply(W); this.t.matrixAutoUpdate = false; this.t.matrixWorldNeedsUpdate = true; } this.mV.uniforms.c.value.setRGB(1, .93, .8).multiplyScalar(o.allume ? 14 * (o.fl ?? 1) : .02);
    const u = this.u, U = this.P.u; for (const k of ['uAmb', 'uDirL', 'uTeinte']) u[k].value.copy(U[k].value); const m = Math.max(u.uAmb.value.r, u.uAmb.value.g, u.uAmb.value.b), mi = o.allume ? .020 : .004; if (m < mi) u.uAmb.value.addScalar(mi - m); if (o.cabine) u.uAmb.value.multiplyScalar(.42); u.uRim.value.setRGB(0, 0, 0); u.uSang.value = o.sang || 0; u.uFroid.value = o.froid || 0;
  }
  libere() { this.vide(); this.g.removeFromParent(); }
}
