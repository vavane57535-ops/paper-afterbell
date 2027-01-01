// La peluche de Simon, sur le petit bureau : le vrai modèle, ramassé comme un jouet cousu (grosse tête, yeux en boutons). On clique, elle se lève et danse ; on reclique, elle retombe assise.
import * as THREE from 'three';
import { Perso } from '../noyau/perso.js';
import { animations } from '../noyau/personnage.js';
import { commun } from '../noyau/lumiere.js';
import { Forme } from '../noyau/geo.js';
import { papier } from '../noyau/papier.js';
const V = THREE.Vector3, Q = THREE.Quaternion, PI = Math.PI, ECH = .124, TETE = 1.62, BPM = 132, TEMPS = 60 / BPM, QA = new Q(), QB = new Q(), E = new THREE.Euler(), va = new V(), vb = new V();
const doux = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k, rebond = x => Math.abs(Math.sin(x * PI));
const COUDE = { bras: 'avant', avant: 'main', cuisse: 'jambe', jambe: 'pied' };
export class Peluche {
  constructor(scene, lum, o = {}) { this.scene = scene; this.lum = lum; this.p = o.p.clone(); this.ry = o.ry || 0; this.k = 0; this.danse = false; this.t = 0; this.saut = 0; this.pret = false; this.triste = false; this.boite = new THREE.Mesh(new THREE.BoxGeometry(.17, .27, .17)); this.boite.visible = false; this.boite.position.copy(this.p).add(new V(0, .125, 0)); this.boite.userData.cible = { peluche: 1 }; scene.add(this.boite); }
  async charge(base = 'res/') {
    const P = this.perso = await Perso.charge('simon', await animations(base), { base: base + 'perso/', res: 256 }), R = P.racine; this.g = new THREE.Group(); this.g.position.copy(this.p); this.g.rotation.y = this.ry; this.g.scale.setScalar(ECH); R.removeFromParent(); this.g.add(R); this.scene.add(this.g); P.anim.racine.updateMatrixWorld(true);
    // repos : orientation et direction de chaque os, dans le repère du corps
    this.os = {}; const inv = new Q(); R.updateMatrixWorld(true); R.getWorldQuaternion(inv).invert(); P.os.forEach((b, n) => { if (/^ch_/.test(n)) return; const q = b.getWorldQuaternion(new Q()).premultiply(inv); this.os[n] = { b, q0: b.quaternion.clone(), w: q, d: new V(0, -1, 0), c: new Q() }; });
    for (const n in COUDE) for (const s of 'GD') { const a = this.os[`${n}_${s}`], b = this.os[`${COUDE[n]}_${s}`]; a.d.copy(b.b.getWorldPosition(va)).sub(a.b.getWorldPosition(vb)).applyQuaternion(inv).normalize(); } for (const s of 'GD') this.os['main_' + s].d.copy(this.os['avant_' + s].d);
    this.y0 = this.os.bassin.b.position.y; this.ordre = Object.keys(this.os); P.os.get('tete').scale.setScalar(TETE); for (const s of 'GD') { P.os.get('bras_' + s).scale.setScalar(1.22); P.os.get('cuisse_' + s).scale.set(1.18, 1, 1.18); P.os.get('pied_' + s).scale.setScalar(1.15); }
    for (const c of P.anim.ch) { c.poids *= ECH; c.raide *= 1.3; } P.u.uTrait.value = .0006; this.visage(); this.etiquette(); this.pose(0); for (const c of P.anim.ch) for (const k of c.k) k.init = false; this.pret = true; this.lumiere = this.lum.ajoute({ nom: 'boule_peluche', type: 'point', p: this.p.clone().add(new V(.16, .30, .14)), couleur: new THREE.Color('#ff5fa8'), force: 0, portee: 1.5, ombre: false, niveau: 0, prio: 2 }); return this;
  }
  // le visage est cousu une fois pour toutes : deux boutons, une bouche au fil, deux joues de feutrine
  visage(r = 0) {
    const v = this.perso.visage, c = v.c, N = v.N, O = v.F.oeil; v.maj(0); c.fillStyle = v.F.peau; c.fillRect(0, N * .42, N, N * .58); const y = O.y * N + N * .015;
    for (const s of [-1, 1]) { const x = N / 2 + s * O.x * N * .98, a = N * .083; c.fillStyle = 'rgba(214,120,140,.34)'; c.beginPath(); c.ellipse(x + s * N * .035, y + N * .125, N * .052, N * .03, 0, 0, 7); c.fill(); c.fillStyle = '#0d0a12'; c.beginPath(); c.arc(x, y, a * 1.09, 0, 7); c.fill(); c.fillStyle = r ? '#5c1018' : '#2b2436'; c.beginPath(); c.arc(x, y, a * .94, 0, 7); c.fill(); c.strokeStyle = r ? '#a02430' : '#57496b'; c.lineWidth = N * .009; c.beginPath(); c.arc(x, y, a * .68, 0, 7); c.stroke(); c.fillStyle = '#07050a'; for (const [u, w] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { c.beginPath(); c.arc(x + u * a * .24, y + w * a * .24, a * .11, 0, 7); c.fill(); } c.strokeStyle = '#e9e2d2'; c.lineWidth = N * .010; c.beginPath(); c.moveTo(x - a * .24, y - a * .24); c.lineTo(x + a * .24, y + a * .24); c.moveTo(x + a * .24, y - a * .24); c.lineTo(x - a * .24, y + a * .24); c.stroke(); c.fillStyle = 'rgba(255,255,255,.75)'; c.beginPath(); c.ellipse(x - a * .42, y - a * .46, a * .17, a * .10, -.7, 0, 7); c.fill();
      c.strokeStyle = '#17111f'; c.lineWidth = N * .016; c.lineCap = 'round'; c.beginPath(); c.moveTo(x - s * a * 1.15, y - a * 1.35); c.lineTo(x + s * a * 1.05, y - a * (r ? 1.35 : 1.75)); c.stroke(); }
    c.strokeStyle = '#17111f'; c.lineWidth = N * .012; const my = y + N * .135, l = N * .085, f = q => my + (1 - q * q) * N * .030; c.setLineDash([N * .020, N * .009]); c.beginPath(); for (let i = -10; i <= 10; i++) c[i > -10 ? 'lineTo' : 'moveTo'](N / 2 + i / 10 * l, f(i / 10)); c.stroke(); c.setLineDash([]); c.lineWidth = N * .009; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(N / 2 + s * l - N * .010, my - N * .015); c.lineTo(N / 2 + s * l + N * .010, my + N * .015); c.stroke(); } this.perso.tv.needsUpdate = true;
  }
  // l'étiquette de lavage, cousue sur la hanche
  etiquette() { const f = new Forme(); f.la([.165, -.02, -.06], [0, 70, -14], s => { s.boite([0, -.07, 0], [.085, .15, .006], 'tissu', '#efe9da', { b: .002 }); s.boite([0, -.045, .004], [.055, .012, .002], 'uni', '#a2443a'); s.boite([0, -.075, .004], [.055, .008, .002], 'uni', '#6d675c'); s.boite([0, -.095, .004], [.040, .008, .002], 'uni', '#6d675c'); }); this.os.bassin.b.add(f.mesh(papier())); }
  // un os, donné dans le repère du corps : R tourne depuis le repos ; d le pointe dans une direction
  tourne(n, R) { const o = this.os[n]; o.c.copy(R).multiply(o.w); }
  pointe(n, x, y, z, corps) { const o = this.os[n]; va.set(x, y, z).normalize(); QB.setFromUnitVectors(o.d, va); if (corps) QB.premultiply(corps); o.c.copy(QB).multiply(o.w); }
  // k : 0 assise, 1 debout en train de danser
  pose(k) {
    const t = this.t / TEMPS, m = Math.floor(t / 4) % 8, b = t % 4, B = Math.floor(t), f = t - B, O = this.os, lasso = m >= 4, pair = B % 2 ? 1 : -1, tape = rebond(f), ech = 1 - Math.pow(1 - Math.min(1, f * 1.5), 2);
    // ── debout : genoux souples, un sabot puis l'autre, le bassin qui trotte
    const tour = m === 7 ? doux((b - 1) / 2.4) * PI * 2 : 0, cap = (lasso ? (m % 2 ? -.55 : .55) : (m % 2 ? -.28 : .28)) * doux(b * 2) + tour, pen = .20 - .07 * tape, rl = pair * .09 * (1 - 2 * Math.abs(f - .5)), C = new Q().setFromEuler(E.set(pen, cap, rl, 'YXZ')), H = new Q().setFromEuler(E.set(.02, cap, -rl * .6, 'YXZ')), leve = Math.sin(Math.min(1, f * 1.25) * PI);
    const T = new Q().setFromEuler(E.set(.10 * Math.cos(f * PI * 2) - .20, (cap - tour) * .35 + tour + pair * .10, rl * 1.5, 'YXZ'));
    // ── assise, un peu de travers, la tête qui tombe
    const s = 1 - k, Cs = new Q().setFromEuler(E.set(-.16, 0, .05, 'YXZ')), Ts = new Q().setFromEuler(E.set(-.06, -.05, .16, 'YXZ')), c = C.clone().slerp(Cs, s), h = H.clone().slerp(Cs, s);
    this.tourne('bassin', h); for (const n of ['colonne', 'torse']) this.tourne(n, c); this.tourne('cou', c); this.tourne('tete', T.clone().slerp(Ts, s));
    for (const [n, sg] of [['G', 1], ['D', -1]]) {
      const mien = pair === sg, l = mien ? leve : 0, D = (a, b_, w) => [mix(b_[0], a[0], w), mix(b_[1], a[1], w), mix(b_[2], a[2], w)];
      this.tourne('epaule_' + n, c); const cu = D([sg * .50, -.80 + l * .42, .42 + l * .50], [sg * .34, -.10, 1], k), ja = D([sg * .10, -1, -.34 - l * .55], [sg * .20, -.06, 1], k); this.pointe('cuisse_' + n, ...cu, h); this.pointe('jambe_' + n, ...ja, h); QA.setFromEuler(E.set(mix(-.35, l * .35, k), sg * .35, 0, 'YXZ')).premultiply(h); this.tourne('pied_' + n, QA); this.tourne('orteil_' + n, QA);
      let br, av; if (lasso && n === 'D') { const a = t * PI * 2; br = [-.62 + .10 * Math.cos(a), .74, .12 + .10 * Math.sin(a)]; av = [.20 + .62 * Math.cos(a), .72, .62 * Math.sin(a)]; } // le lasso tourne au-dessus de la tête, un tour par temps
      else { const y = (tape - .5) * .46; br = [sg * .46, -.62 + y * .5, .62]; av = [-sg * (lasso ? .30 : .78), .06 + y * 1.5 + (n === 'D' ? .16 : 0), .72]; } // les poignets croisés tiennent les rênes et battent la mesure
      const a1 = D(br, [sg * .62, -.74, .18], k), a2 = D(av, [sg * .34, -.90, .34], k); this.pointe('bras_' + n, ...a1, c); this.pointe('avant_' + n, ...a2, c); this.pointe('main_' + n, ...a2, c); for (const d of ['doigts_', 'pouce_']) { QA.copy(O['main_' + n].c).multiply(QB.copy(O['main_' + n].w).invert()); this.tourne(d + n, QA); }
    }
    for (const n of this.ordre) { const o = O[n], p = o.b.parent, q = this.os[p.name]?.c || QA.identity(); o.b.quaternion.copy(QB.copy(q).invert().multiply(o.c)); }
    // les pieds (ou les fesses) touchent toujours le bureau
    const ba = O.bassin.b; ba.position.y = this.y0; this.perso.racine.updateMatrixWorld(true); const g = this.g.position.y, bas = Math.min(...['G', 'D'].map(n => O['pied_' + n].b.getWorldPosition(va).y)) - g, cible = mix(.085 * ECH * 1.15 - 0, .085 * ECH * 1.1, s), deb = this.y0 - (bas - cible) / ECH, ass = .155; ba.position.y = mix(ass, deb + .05 * Math.max(0, leve) * (k > .9 ? 1 : 0), doux(k)) + this.saut / ECH;
    const pas = lasso ? Math.sin((t % 16) / 8 * PI) * .035 : 0; this.g.position.x = this.p.x + pas * Math.cos(this.ry) * k; this.g.position.z = this.p.z - pas * Math.sin(this.ry) * k;
  }
  clic() { if (!this.pret) return null; this.danse = !this.danse; this.ecrase = 1; if (this.danse) this.t = 0; return this.danse; }
  arrete() { this.danse = false; this.k = 0; this.saut = 0; if (this.pret) { this.pose(0); this.lumiere.niveau = 0; this.lumiere.force = 0; } }
  humeur(rouge) { this.triste = rouge; if (this.pret && this.rg !== rouge) { this.rg = rouge; this.visage(rouge ? 1 : 0); } }
  maj(dt, oeil) {
    if (!this.pret) return; const P = this.perso, a = this.k, r = this.rythme || 1; this.k = Math.max(0, Math.min(1, this.k + dt * (this.danse ? 3.2 : -2.6))); if (this.danse) this.t += dt * r; this.ecrase = Math.max(0, (this.ecrase || 0) - dt * 4); this.saut = Math.sin(this.k * PI) * .035; const vif = this.k > 0 || a > 0 || this.ecrase > 0;
    if (vif || !this.calme) { this.pose(this.k); const e = Math.sin(this.ecrase * PI) * .16, rb = this.k * .05 * (rebond(this.t / TEMPS) - .5); this.g.scale.set(ECH * (1 + e * .6 - rb), ECH * (1 - e + rb), ECH * (1 + e * .6 - rb)); this.lum.bouge(va.copy(this.p).setY(this.p.y + .14), .24); }
    if (this.triste && oeil && !this.danse) { const q = Math.atan2(oeil.x - this.p.x, oeil.z - this.p.z) - this.ry, o = this.os.tete.b; QA.setFromEuler(E.set(-.12, Math.max(-1, Math.min(1, q)), 0, 'YXZ')); o.quaternion.premultiply(QA); } // dans la mauvaise pièce, elle te suit des yeux
    this.calme = !vif && (this.tc = (vif ? 0 : (this.tc || 0) + dt)) > 1.2 && !this.triste; if (!this.calme) P.anim.souple(dt);
    const B = commun.uPAmb.value[0], u = P.u; u.uAmb.value.setRGB(B.x * 2.6, B.y * 2.5, B.z * 2.5); u.uDirL.value.set(0, .001, 0); u.uRim.value.setRGB(B.x * .6, B.y * .62, B.z * .8);
    const L = this.lumiere, n = Math.floor(this.t / TEMPS), C = this.triste ? ['#ff2a18', '#8a0c08'] : ['#ff5fa8', '#5fd0ff', '#ffd75f', '#8f7bff']; L.couleur.set(C[n % C.length]); L.niveau = this.k; L.force = this.k > 0 ? .34 * (1 - .65 * (this.t / TEMPS % 1)) : 0;
  }
}
