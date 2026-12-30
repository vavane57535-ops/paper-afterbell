// Le corps d'une danseuse : poses fluides, vrais pas de valse, glissade au ras du sol, tête indépendante. Aucun comportement ici.
// Remplace, chaque image, la pose des os du corps ; les mèches et la robe restent au moteur (elles continuent donc de bouger quand elle s'arrête net).
// Repère du corps : +Z devant, +X sa gauche, +Y haut. Angles en degrés, distances en unités du modèle.
import * as THREE from 'three';
const V = THREE.Vector3, Q = THREE.Quaternion, PI = Math.PI, T2 = PI * 2, DEG = PI / 180;
export const lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, am = (k, dt) => 1 - Math.exp(-k * dt), doux = (x, a = 0, b = 1) => { x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const ang = a => { a = (a + PI) % T2; return (a < 0 ? a + T2 : a) - PI; };
const COTES = ['G', 'D'], CORPS = ['bassin', 'colonne', 'torse', 'cou', 'tete', ...COTES.flatMap(c => ['epaule_', 'bras_', 'avant_', 'main_', 'doigts_', 'pouce_', 'cuisse_', 'jambe_', 'pied_', 'orteil_'].map(n => n + c))];

/* ── une pose : bassin [avance, hauteur] ; b c t : bassin, colonne, torse [tangage + devant, lacet, roulis] ; h : tête, en plus [tangage, lacet, roulis]
   par bras : e épaule [baisse, avance], b et a : où pointent le bras et l'avant-bras, m : où pointe la main, k : côté du pouce, f : doigts repliés (0 tendus, négatif renversés)
   Les bras sont écrits pour le côté gauche (+X) ; « miroir » les retourne pour le droit. */
const bras = (e, b, a, m, k, f) => ({ e, b, a, m, k, f }), miroir = B => ({ ...B, b: [-B.b[0], B.b[1], B.b[2]], a: [-B.a[0], B.a[1], B.a[2]], m: [-B.m[0], B.m[1], B.m[2]], k: [-B.k[0], B.k[1], B.k[2]] });
const pose = (o, G, D) => { const p = { y: 0, z: 0, b: [0, 0, 0], c: [0, 0, 0], t: [0, 0, 0], h: [0, 0, 0], ...o }; return aplat({ ...p, G, D }); };
// tout tient dans un seul tableau de nombres : mélanges et ressorts n'ont rien à connaître des membres
const aplat = p => new Float32Array([p.y, p.z, ...p.b, ...p.c, ...p.t, ...p.h, ...['G', 'D'].flatMap(c => { const B = p[c]; return [...B.e, ...B.b, ...B.a, ...B.m, ...B.k, B.f]; })]);
const NC = 14 + 2 * 15, BR = { G: 14, D: 29 };

// une main posée sur l'épaule de personne, l'autre tenue par personne
const EPAULE = bras([-9, 16], [.70, -.12, .70], [-.34, .26, .90], [-.30, -.30, .90], [-.90, .1, -.3], .25), TENUE = miroir(bras([-6, 6], [.86, -.06, .40], [.58, .56, .58], [.66, .20, .72], [-.45, .35, .8], .30));
const PENDU = bras([4, 4], [.30, -.94, .06], [.12, -.98, .16], [.06, -.99, .10], [-.30, 0, .95], .12);
export const POSES = {
  repos: pose({ t: [2, 0, 0], h: [4, 0, 0] }, PENDU, miroir(PENDU)),
  cadre: pose({ y: .012, b: [-3, 0, 0], c: [-6, 5, 2], t: [-11, 9, 4], h: [-10, 30, 13] }, EPAULE, TENUE),
  // un bras s'envole, l'autre traîne derrière elle ; le dos se casse trop loin
  ouvre: pose({ y: .02, z: .03, b: [-9, -6, -4], c: [-15, -8, -8], t: [-20, -14, -13], h: [-26, -22, -16] }, bras([2, -14], [.74, -.42, -.52], [.80, -.44, -.40], [.80, .10, -.58], [.30, .60, -.70], -.12), miroir(bras([-24, 4], [.56, .80, .20], [.20, .95, .20], [.62, .74, .25], [-.75, .30, .55], -.10))),
  // les poignets croisés au-dessus de la couronne
  tourne: pose({ y: .03, b: [-2, 0, 0], c: [-5, 0, 3], t: [-8, 0, 5], h: [-6, 10, 20] }, bras([-28, 6], [.62, .76, .18], [-.42, .90, .08], [-.70, .66, .20], [-.10, -.30, .95], .12), miroir(bras([-28, 6], [.62, .76, .06], [-.40, .91, .16], [-.74, .60, .30], [-.10, -.30, .95], .12))),
  // elle serre quelqu'un qui n'est pas là
  etreinte: pose({ y: 0, b: [2, 0, 0], c: [5, -4, -2], t: [9, -8, -4], h: [16, -16, -26] }, bras([-6, 34], [.44, -.46, .77], [-.80, .18, .58], [-.95, .16, .10], [.10, .90, .30], .22), miroir(bras([-4, 34], [.44, -.54, .72], [-.74, .34, .58], [-.90, .40, .10], [.10, .85, .40], .22))),
  // la glissade : le buste ne bouge plus, une main offerte, l'autre laissée derrière
  invite: pose({ z: -.02, b: [7, -5, 0], c: [7, -9, 0], t: [6, -12, 0], h: [0, 0, 0] }, bras([6, -16], [.62, -.62, -.48], [.66, -.62, -.42], [.72, -.12, -.68], [.2, .5, -.8], -.06), miroir(bras([-10, 30], [.30, -.14, .95], [.02, .10, 1], [-.06, -.16, .98], [.95, .20, 0], .06))),
  // tout près : les deux mains, grandes ouvertes
  prise: pose({ z: .02, b: [11, 0, 0], c: [13, 0, 0], t: [15, 0, 0], h: [-6, 0, 0] }, bras([-16, 34], [.46, .16, .88], [.10, .16, .98], [-.10, -.24, .95], [-.80, .55, .2], -.10), miroir(bras([-16, 34], [.46, .10, .90], [.08, .20, .98], [-.12, -.20, .95], [-.80, .55, .2], -.10))),
  // aveuglée : elle se couvre les yeux, le dos renversé
  aveugle: pose({ y: -.04, z: -.05, b: [-8, 0, 3], c: [-10, 6, 5], t: [-8, 8, 6], h: [12, 14, 10] }, bras([-22, 30], [.62, -.14, .78], [-.50, .80, .10], [-.72, .52, -.42], [-.2, .5, .7], .30), miroir(bras([-24, 34], [.58, -.04, .79], [-.46, .82, .06], [-.74, .46, -.46], [-.2, .5, .7], .36))),
  // elle se penche sur quelque chose, les mains dans le dos : une grande sœur, en trop grand
  penche: pose({ y: -.05, z: -.17, b: [22, 0, 0], c: [42, 0, 0], t: [58, 0, 0], h: [-18, 0, 0] }, bras([6, -22], [.44, -.72, -.54], [-.34, -.70, -.62], [-.80, -.55, -.2], [0, -.4, .9], .30), miroir(bras([6, -22], [.44, -.72, -.54], [-.30, -.74, -.60], [-.80, -.55, -.2], [0, -.4, .9], .30))),
  // elle cherche : les bras écartés du corps, les doigts comme des antennes
  cherche: pose({ y: -.01, b: [5, 0, 0], c: [7, 0, 0], t: [8, 0, 0], h: [-4, 0, 0] }, bras([-4, 6], [.66, -.72, .20], [.50, -.62, .60], [.62, -.14, .77], [-.62, .30, .72], -.14), miroir(bras([-2, 2], [.62, -.76, .10], [.58, -.66, .48], [.70, -.20, .68], [-.62, .30, .72], -.14))),
  // elle vous tient et vous fait tourner
  danse: pose({ y: 0, z: 0, b: [6, 0, 0], c: [9, 0, 2], t: [12, 0, 4], h: [8, 0, 12] }, bras([-6, 34], [.52, -.20, .83], [-.16, -.10, .98], [-.42, -.34, .84], [-.8, .5, .2], .28), miroir(bras([-14, 22], [.74, .16, .65], [.42, .34, .84], [.30, .10, .95], [-.7, .6, .3], .40))),
  // la vraie forme : voûtée, les bras trop longs largement ouverts
  monstre: pose({ y: -.075, z: -.05, b: [5, 0, 0], c: [13, 0, 0], t: [20, 0, 0], h: [-12, 0, 0] }, bras([-12, -8], [.66, .34, -.66], [.16, -.96, .24], [.06, -.94, .34], [-.35, .1, .93], .04), miroir(bras([-6, 6], [.74, .10, -.52], [.26, -.88, .40], [.14, -.86, .48], [-.35, .1, .93], .10))),
  salut: pose({ y: -.06, z: -.04, b: [16, 0, 0], c: [18, 0, 0], t: [14, 0, 0], h: [14, 0, 0] }, bras([0, -6], [.74, -.62, .10], [.82, -.44, .30], [.90, .10, .40], [-.2, .6, .7], .02), miroir(bras([0, 26], [.40, -.72, .56], [-.72, -.10, .68], [-.92, .10, .30], [.1, .9, .3], .10))),
};

// même chose, en tableaux, pour les autres fichiers : poseDe({ corps }, [e, b, a, m, k, f] gauche, [...] droite (écrit comme un gauche))
export const poseDe = (o, G, D) => pose(o, bras(...G), miroir(bras(...D)));

export class Corps {
  /* perso : Perso ; o : { sol(x, z, y) → hauteur, surPas(cote, pos) } */
  constructor(perso, o = {}) {
    Object.assign(this, { P: perso, os: perso.os, sol: null, surPas: null, vol: 0, garde: .055, gr: 1 }, o); const os = this.os, pos = n => os.get(n).position, n0 = new V(0, 0, 1); this._x = new V(); this._y = new V(); this._z = new V(); this._m = new THREE.Matrix4(); this.inv = {}; this.G = { racine: new Q() }; this.pere = {};
    for (const n of CORPS) { this.G[n] = new Q(); this.pere[n] = os.get(n).parent?.name; if (!this.G[this.pere[n]]) this.pere[n] = 'racine'; }
    const cle = (n, d) => { this.inv[n] = this.repere(d, n0, new Q()).invert(); }; this.hc = {}; this.la = {}; this.lb = {}; this.ha = {}; this.zb = {}; this.b0 = pos('bassin').clone();
    for (const c of COTES) { cle('cuisse_' + c, pos('jambe_' + c)); cle('jambe_' + c, pos('pied_' + c)); cle('bras_' + c, pos('avant_' + c)); cle('avant_' + c, pos('main_' + c)); cle('main_' + c, pos('doigts_' + c)); this.hc[c] = pos('cuisse_' + c).clone(); this.la[c] = pos('jambe_' + c).length(); this.lb[c] = pos('pied_' + c).length(); this.ha[c] = this.b0.y + pos('cuisse_' + c).y + pos('jambe_' + c).y + pos('pied_' + c).y; this.zb[c] = pos('orteil_' + c).z; }
    this.ox = this.b0.x; this.O = new Float32Array(NC); this.X = POSES.repos.slice(); this.W = new Float32Array(NC); this.pied = {}; for (const c of COTES) this.pied[c] = { L: new V(), y: 0, pit: 0, A: new V(), A0: new V(), s: 1, m: new V(), o: new V(), p0: 0, y0: 0 };
    this.M = new THREE.Matrix4(); this.Mi = new THREE.Matrix4(); this.PB = new V(); this.v = new V(); this.w = 0; this.temps = 0; this.kg = 0; this.neuf = true; this.tete = { l: 0, t: 0, r: 0, vl: 0, vt: 0, vr: 0 }; this.poids = 1; this.stoop = 0; this.yB = null;
  }
  repere(d, k, o) { const y = this._y.copy(d).normalize(), z = this._z.copy(k).addScaledVector(y, -k.dot(y)); if (z.lengthSq() < 1e-6) z.set(y.y, -y.x, .01).addScaledVector(y, -.01 * y.z); z.normalize(); const x = this._x.crossVectors(y, z); return o.setFromRotationMatrix(this._m.makeBasis(x, y, z)); }
  vise(n, d, k) { return this.repere(d, k, this.G[n]).multiply(this.inv[n]); }
  viseX(n, d, cote) { const y = this._y.copy(d).normalize(), x = this._x.copy(cote).addScaledVector(y, -cote.dot(y)).normalize(), z = this._z.crossVectors(x, y); return this.G[n].setFromRotationMatrix(this._m.makeBasis(x, y, z)).multiply(this.inv[n]); }
  eul(n, t, l, r) { return this.G[n].setFromEuler(E.set(t * DEG, l * DEG, r * DEG, 'YXZ')); }
  hSol(x, z, y) { const h = this.sol ? this.sol(x, z, y) : y; return Number.isFinite(h) && Math.abs(h - y) < .5 ? h : y; }
  remet() { this.neuf = true; this.W.fill(0); this.kg = 0; this.vol = 0; Object.assign(this.tete, { vl: 0, vt: 0, vr: 0 }); }
  // plante la pose sans transition
  net(p) { this.X.set(p); this.W.fill(0); }

  /* une fois par image, après l'animateur. o : { but : pose voulue (tableau), vif : raideur des bras (6 lent, 14 vif), v : Vector3 (vitesse réelle), w : rotation (rad/s), temps : durée d'un temps en secondes (0 : arrêtée),
     gel : 0/1 fige tout sauf la tête, glisse : 0 à 1, baisse : 0 à 1 (linteau), vol : hauteur au-dessus du sol, tl tt tr : tête voulue (degrés, repère du corps), vt : raideur de la tête, houle : 0 à 1 } */
  maj(dt, o) {
    this.dt = dt = lim(dt, 0, .1); const S = this.P.racine; S.updateWorldMatrix(true, false); this.M.copy(S.matrixWorld); this.Mi.copy(this.M).invert(); const m = this.M.elements, e = this.ech = Math.hypot(m[4], m[5], m[6]), ry = this.ry = Math.atan2(m[8], m[10]), p = this.p = (this.p || new V()).setFromMatrixPosition(this.M);
    if (this.neuf) { this.neuf = false; this.X.set(o.but); this.pose0(); this.tete.l = o.tl || 0; this.tete.t = o.tt || 0; this.tete.r = o.tr || 0; }
    const gel = o.gel, X = this.X, W = this.W; if (gel) W.fill(0); else { const k = o.vif || 7, n = Math.max(1, Math.ceil(dt / .012)), h = dt / n; for (let j = 0; j < n; j++) for (let i = 0; i < NC; i++) { W[i] += ((o.but[i] - X[i]) * k * k - 1.8 * k * W[i]) * h; X[i] += W[i] * h; } }
    const kg0 = this.kg; if (!gel || (o.glisse || 0) > this.kg) this.kg += ((o.glisse || 0) - this.kg) * am((o.glisse || 0) > this.kg ? 5 : 3.4, dt); if (this.kg < .003 && !o.glisse) this.kg = 0; if (kg0 > .97 && this.kg < kg0 && !o.glisse && !this.repose) { this.repose = 1; this.pose0(); } if (this.kg < .5) this.repose = 0;
    this.stoop += ((o.baisse || 0) - this.stoop) * am(5, dt); this.vol += ((o.vol || 0) - this.vol) * am(5, dt); if (o.v) this.v.lerp(o.v, am(10, dt)); this.w += ((o.w || 0) - this.w) * am(8, dt); this.t = (this.t || 0) + dt;
    this.pas(dt, o, e, ry, p); this.squelette(o, e, ry); this.regard(dt, o); this.applique();
  }

  // ── les pieds : un pas par temps, l'un après l'autre. Le pied posé ne glisse pas : il pivote sur sa pointe.
  neutre(c, o, x = 0, z = 0, r = this.ry) { const s = c === 'G' ? 1 : -1, X = (this.ox + s * .072 * this.gr) * this.ech, Z = .06 * this.gr * this.ech, a = Math.sin(r), b = Math.cos(r); o.set(this.p.x + x + X * b + Z * a, 0, this.p.z + z - X * a + Z * b); o.y = this.hSol(o.x, o.z, this.p.y); return o; }
  pose0() { for (const c of COTES) { const f = this.pied[c]; this.neutre(c, f.L); f.y = this.ry + (c === 'G' ? 14 : -14) * DEG; f.pit = .3; f.s = 1; this.cheville(c, f.L, f.y, f.pit, f.A); } }
  // cheville au-dessus d'une pointe posée en L, talon levé de pit
  cheville(c, L, y, pit, o) { const e = this.ech, s = Math.sin(pit), k = Math.cos(pit), h = this.ha[c] * e, z = this.zb[c] * e, r = z * k - h * s; return o.set(L.x - Math.sin(y) * r, L.y + h * k + z * s, L.z - Math.cos(y) * r); }
  pas(dt, o, e, ry, p) {
    const T = o.temps || 0, av0 = this.temps; if (T > 0 && !o.gel) this.temps += dt / T; const n0 = Math.floor(av0), n = Math.floor(this.temps), pr = this.pied, v = this.v, Ts = Math.max(.2, T || .5), q = this.temps - n; this.leve = .5 - .5 * Math.cos(T2 * ((this.temps + 3000.75) % 3) / 3); // monte sur deux et trois, redescend sur un
    if (n !== n0 && T > 0) this.lance(n % 2 ? 'G' : 'D', Ts * .80);
    for (const c of COTES) { const f = pr[c], e0 = ang(f.y - ry), y9 = 62 * DEG; if (!o.gel && f.s >= 1 && Math.abs(e0) > y9) f.y = ry + Math.sign(e0) * y9; } // la pointe pivote : le genou ne se retourne jamais
    for (const c of COTES) { const f = pr[c], sg = c === 'G' ? 1 : -1, pitS = (14 + 22 * this.leve) * DEG;
      if (f.s >= 1) { // posé
        if (!o.gel) { f.y += ang(ry + sg * 14 * DEG - f.y) * am(7, dt); f.pit += (pitS - f.pit) * am(9, dt); } this.neutre(c, a1); const d = Math.hypot(a1.x - f.L.x, a1.z - f.L.z); if (d > .40 * e * this.gr && pr[c === 'G' ? 'D' : 'G'].s >= 1 && this.kg < .5 && !o.gel) this.lance(c, .20); else if (d > .95 * e * this.gr) { f.L.copy(a1); f.L.y = a1.y; } this.cheville(c, f.L, f.y, f.pit, f.A); }
      if (f.s < 1) { f.s = Math.min(1, f.s + dt / (o.gel ? .16 : f.d)); const reste = (1 - f.s) * f.d + (o.gel ? 0 : Ts * .58), dx = v.x * reste, dz = v.z * reste, av = lim(this.w * reste * .6, -.75, .75), r = ry + av; if (!o.gel) { this.neutre(c, f.L, dx, dz, r); const lx = f.L.x - p.x - v.x * (1 - f.s) * f.d, lz = f.L.z - p.z - v.z * (1 - f.s) * f.d, l = Math.hypot(lx, lz), mx = .44 * e * this.gr; if (l > mx) { f.L.x -= lx * (1 - mx / l); f.L.z -= lz * (1 - mx / l); } }
        const k = doux(f.s); f.e ??= lim(ang(f.y0 - ry), -1.2, 1.2); f.y = ry + mix(f.e, sg * 14 * DEG + av, k); f.pit = mix(f.p0, pitS, k) + .42 * Math.sin(PI * f.s); this.cheville(c, f.L, f.y, f.pit, a1); const b = Math.sin(PI * f.s); f.A.lerpVectors(f.A0, a1, k); f.A.y += .045 * e * this.gr * b; if (f.s >= 1) { f.A.copy(a1); this.surPas?.(c, f.L); } } }
  }
  lance(c, d) { const f = this.pied[c]; if (f.s < 1) return; f.s = 0; f.d = d; f.e = null; f.A0.copy(f.A); f.y0 = f.y; f.p0 = f.pit; }

  squelette(o, e, ry) {
    const X = this.X, G = this.G, os = this.os, st = this.stoop, kg = this.kg, ho = (o.houle ?? 1) * (o.gel ? 0 : 1), q = T2 * this.temps / 3; this.hou = (this.hou ?? 0) + (ho - (this.hou ?? 0)) * (o.gel ? 0 : am(4, this.dt)); const H = this.hou, s1 = Math.sin(q), c1 = Math.cos(q), t = this.t;
    // la houle de la valse : le corps se balance d'un côté sur une mesure, de l'autre sur la suivante, la tête en dernier
    const bal = Math.sin(q / 2); this.eul('bassin', X[2] + st * 10, X[3] + 3 * s1 * H, X[4] + 3.4 * bal * H); this.eul('colonne', X[5] + st * 30, X[6] + 4 * s1 * H, X[7] + 5.5 * Math.sin(q / 2 - .35) * H); this.eul('torse', X[8] + st * 44, X[9] + 5 * Math.sin(q - .4) * H, X[10] + 7 * Math.sin(q / 2 - .7) * H);
    const B = this.PB, haut = this.b0.y + X[0] * this.gr + (.018 * this.leve - .014) * H - st * .15 + kg * .035 + .008 * Math.sin(t * 2.1) * kg, vol = this.vol / e; let ymax = 9;
    for (const c of COTES) { const f = this.pied[c]; f.m.copy(f.A).applyMatrix4(this.Mi); f.o.copy(this.hc[c]).applyQuaternion(G.bassin);
      if (kg > 0) { const s = c === 'G' ? 1 : -1, tr = Math.min(1, Math.hypot(this.v.x, this.v.z) / 3.4), w = Math.sin(t * 1.7 + (s > 0 ? 0 : 2.4)); a2.set(this.ox + s * .046 + .006 * w, this.ha[c] + this.zb[c] * .9 + this.garde + (s > 0 ? .02 : .05), -.10 - (s > 0 ? .05 : .16) * tr - .015 * w); f.m.lerp(a2, kg); }
      const l = (this.la[c] + this.lb[c]) * .985, x = f.m.x - this.b0.x - f.o.x, z = f.m.z - X[1] * this.gr - this.b0.z - f.o.z; ymax = Math.min(ymax, f.m.y + Math.sqrt(Math.max(.02, l * l - x * x - z * z)) - f.o.y); }
    const y1 = Math.min(haut, ymax); this.yB = this.yB === null || this.poids < 1 ? y1 : this.yB + (y1 - this.yB) * (o.gel ? 0 : am(y1 > this.yB ? 14 : 34, this.dt)); B.set(this.b0.x, this.yB, this.b0.z + X[1] * this.gr);
    for (const c of COTES) { const f = this.pied[c], a = this.la[c], b = this.lb[c], u = b1.copy(B).add(f.o), w = b2.copy(f.m).sub(u), dm = a + b - .002; let d = w.length(); w.multiplyScalar(1 / Math.max(d, 1e-4)); d = lim(d, Math.abs(a - b) + .05, dm); const s = c === 'G' ? 1 : -1, y = mix(lim(ang(f.y - ry), -1.12, 1.12), s * .10, kg), yp = y * .6, cote = b3.set(-Math.cos(yp), 0, Math.sin(yp)), K = b4.crossVectors(cote, w).normalize(), co = lim((a * a + d * d - b * b) / (2 * a * d), -1, 1), si = Math.sqrt(1 - co * co), cu = b5.copy(w).multiplyScalar(co).addScaledVector(K, si), ja = b6.copy(w).multiplyScalar(d).addScaledVector(cu, -a); this.viseX('cuisse_' + c, cu, cote); this.viseX('jambe_' + c, ja, cote);
      const pit = mix(f.pit, 1.12, kg); G['pied_' + c].setFromEuler(E.set(pit, y, 0, 'YXZ')); G['orteil_' + c].setFromEuler(E.set(mix(f.s < 1 ? f.pit * .8 : 0, 1.25, kg), y, 0, 'YXZ')); }
    B.y += vol;
    // bras : la main suit l'avant-bras avec un temps de retard, comme dans l'eau
    for (const c of COTES) { const s = c === 'G' ? 1 : -1, i = BR[c], r = H * (c === 'G' ? 1 : .8), o1 = Math.sin(q - .5 + (s < 0 ? 1.3 : 0)), o2 = Math.sin(q - 1.3 + (s < 0 ? 1.3 : 0)), o3 = Math.sin(q - 2.1 + (s < 0 ? 1.3 : 0)); q1.setFromEuler(E.set(0, -s * X[i + 1] * DEG, -s * X[i] * DEG, 'YXZ')); G['epaule_' + c].copy(G.torse).multiply(q1); // les bras suivent le buste à moitié : ils flottent
      q2.identity().slerp(G.torse, .55); const B_ = b1.set(X[i + 2], X[i + 3] + .05 * o1 * r, X[i + 4]), A_ = b2.set(X[i + 5], X[i + 6] + .09 * o2 * r, X[i + 7]), M_ = b3.set(X[i + 8], X[i + 9] + .20 * o3 * r + .02 * Math.sin(t * 3.1 + s) * kg, X[i + 10]), k = b4.set(X[i + 11], X[i + 12], X[i + 13]).applyQuaternion(q2);
      for (const v of [B_, A_, M_]) { const m = 1 - v.length(); if (m > 0) { v.x += s * .9 * m; v.z += .7 * m; } v.normalize().applyQuaternion(q2); } // d'une pose à l'autre, le bras passe toujours par le dehors : pas de raccourci à travers le corps
      this.vise('bras_' + c, B_, b5.copy(A_).addScaledVector(B_, -A_.dot(B_)).multiplyScalar(2.2).addScaledVector(k, .5)); this.vise('avant_' + c, A_, b6.copy(k).addScaledVector(b5.set(0, 0, 1).applyQuaternion(G['bras_' + c]), .35)); this.vise('main_' + c, M_, k); const f = X[i + 14] + .10 * o3 * r + .05 * Math.sin(t * 2.3 + s * 2) * kg; q1.setFromEuler(E.set(0, 0, -s * f * 1.5, 'XYZ')); G['doigts_' + c].copy(G['main_' + c]).multiply(q1); q1.setFromEuler(E.set(.2 * f, 0, -s * (.1 + .5 * f), 'XYZ')); G['pouce_' + c].copy(G['main_' + c]).multiply(q1); }
  }
  // ── la tête : un ressort à part, qui vit encore quand tout le reste est figé
  regard(dt, o) {
    const T = this.tete, X = this.X, H = this.hou || 0, k = o.vt || 6, n = Math.max(1, Math.ceil(dt / .012)), h = dt / n, q = T2 * this.temps / 3, buste = X[8] * .35 + X[5] * .2 + this.stoop * 6, L = lim((o.tl ?? X[12]) + (o.gel ? 0 : 5 * Math.sin(q - 1.2) * H), -118, 118), P = lim((o.tt ?? X[11] + buste) + (o.tl === undefined && !o.gel ? 3 * Math.sin(q * 2 - .8) * H : 0), -55, 60), R = lim((o.tr ?? X[13]) + (o.gel ? 0 : 5 * Math.sin(q / 2 - 1.1) * H), -62, 62), kr = o.vr || k;
    for (let i = 0; i < n; i++) { T.vl += ((L - T.l) * k * k - 2 * k * T.vl) * h; T.l += T.vl * h; T.vt += ((P - T.t) * k * k - 2 * k * T.vt) * h; T.t += T.vt * h; T.vr += ((R - T.r) * kr * kr - 2 * kr * T.vr) * h; T.r += T.vr * h; }
    this.eul('tete', T.t, T.l, T.r); this.G.cou.copy(this.G.torse).slerp(this.G.tete, .46);
  }
  applique() { const G = this.G, k = this.poids; for (const n of CORPS) { const b = this.os.get(n); q1.copy(G[this.pere[n]]).invert().multiply(G[n]); if (k >= .999) b.quaternion.copy(q1); else b.quaternion.slerp(q1, k); } this.os.get('bassin').position.lerp(this.PB, k); }
  // lacet de la tête dans le monde (radians)
  get lacetTete() { return this.ry + this.tete.l * DEG; }
}
const E = new THREE.Euler(), a1 = new V(), a2 = new V(), b1 = new V(), b2 = new V(), b3 = new V(), b4 = new V(), b5 = new V(), b6 = new V(), q1 = new Q(), q2 = new Q();
