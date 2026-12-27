// Marionnettes en papier découpé : squelette, passes de dessin, poses et animations.
export const INK = '#1b1530';
const cache = new Map();
export const P2 = d => { let p = cache.get(d); if (!p) cache.set(d, p = new Path2D(d)); return p; };
const D = Math.PI / 180;
export const gfx = { shade: true };

export class Rig {
  constructor(c) { this.c = c; this.pass = 1; this.ink = INK; this.lw = 3; this.out = '#cfc4ff'; this.ow = 15; this.flat = null; }
  at(x, y, rot, fn, sx = 1, sy = sx) { const c = this.c; c.save(); c.translate(x, y); if (rot) c.rotate(rot * D); if (sx !== 1 || sy !== 1) c.scale(sx, sy); fn(); c.restore(); }
  f(d, col, o = {}) { // forme pleine cernée
    const c = this.c, p = typeof d === 'string' ? P2(d) : d; c.lineJoin = c.lineCap = 'round';
    if (this.pass === 0) { c.strokeStyle = c.fillStyle = this.out; c.lineWidth = this.ow; c.stroke(p); return; }
    c.fillStyle = this.flat || col; c.fill(p);
    if (!this.flat && gfx.shade && o.sh !== 0) { c.save(); c.clip(p); c.translate(o.sx ?? 5, o.sy ?? -4); c.strokeStyle = o.shc || 'rgba(20,8,48,.2)'; c.lineWidth = o.sw || 13; c.stroke(p); c.restore(); }
    if (o.ink !== 0) { c.strokeStyle = this.flat || o.ic || this.ink; c.lineWidth = o.lw || this.lw; c.stroke(p); }
  }
  l(d, col, w = 3) { if (this.pass === 0 || (this.flat && col !== this.flat)) return; const c = this.c; c.lineJoin = c.lineCap = 'round'; c.strokeStyle = col || this.ink; c.lineWidth = w; c.stroke(typeof d === 'string' ? P2(d) : d); }
  lo(d, col, w) { if (this.pass === 0) { const c = this.c; c.lineJoin = c.lineCap = 'round'; c.strokeStyle = this.out; c.lineWidth = this.ow + w - 3; c.stroke(P2(d)); } else this.l(d, this.flat || col, w); }
  p(d, col) { if (this.pass === 0 || this.flat) return; this.c.fillStyle = col; this.c.fill(P2(d)); }
  dot(x, y, r, col, ink) { const c = this.c; if (this.pass === 0) { if (ink) { c.beginPath(); c.arc(x, y, r, 0, 7); c.strokeStyle = this.out; c.lineWidth = this.ow; c.stroke(); } return; } if (this.flat && !ink) return; c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = this.flat || col; c.fill(); if (ink) { c.strokeStyle = this.flat || this.ink; c.lineWidth = ink === 1 ? this.lw : ink; c.stroke(); } }
  cap(len, a, b, col, o) { // membre : de (0,0) vers le bas, largeurs a puis b
    this.f(`M${-a} 0A${a} ${a} 0 0 1 ${a} 0L${b} ${len}A${b} ${b} 0 0 1 ${-b} ${len}Z`, col, o);
  }
  rope(pts, w, col, end) { // ruban souple passant par des points, largeur w → end
    const n = pts.length, L = [], Q = []; end = end ?? w;
    for (let i = 0; i < n; i++) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, r = (w + (end - w) * i / (n - 1)) / 2, nx = -(b[1] - a[1]) / d * r, ny = (b[0] - a[0]) / d * r; L.push([pts[i][0] + nx, pts[i][1] + ny]); Q.unshift([pts[i][0] - nx, pts[i][1] - ny]); }
    this.f(smooth(L.concat(Q)), col);
  }
}
export function smooth(p, closed = true) { // courbe lisse par points
  const q = new Path2D(), n = p.length, m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  if (closed) { let s = m(p[n - 1], p[0]); q.moveTo(...s); for (let i = 0; i < n; i++) q.quadraticCurveTo(...p[i], ...m(p[i], p[(i + 1) % n])); q.closePath(); }
  else { q.moveTo(...p[0]); for (let i = 1; i < n - 1; i++) q.quadraticCurveTo(...p[i], ...m(p[i], p[i + 1])); q.lineTo(...p[n - 1]); }
  return q;
}

/* ── Poses. Angles en degrés : 0 = vers le bas, positif = vers l'avant (droite). [épaule, coude], [hanche, genou] ── */
const N = { x: 0, y: 0, rot: 0, lean: 0, head: 0, aA: [-14, 8], aB: [14, 10], lA: [-5, 0], lB: [6, 0], ex: 'n', sx: 1 };
const pz = o => ({ ...N, ...o });
export const POSES = {
  idle: N,
  garde: pz({ lean: -5, head: 4, aA: [38, 104], aB: [58, 96], lA: [-20, -4], lB: [20, -22], ex: 'a' }),
  arme: pz({ lean: -14, head: 6, aA: [48, 50], aB: [-52, -66], lA: [-14, -24], lB: [16, -8], ex: 'a' }),
  hurt: pz({ lean: -20, head: -14, aA: [34, 34], aB: [66, 26], lA: [-24, -8], lB: [12, -4], ex: 'h' }),
  ko: pz({ rot: -86, y: -16, lean: -6, head: -10, aA: [-40, -10], aB: [150, 10], lA: [-6, -10], lB: [14, -18], ex: 'x' }),
  gagne: pz({ lean: -4, head: -4, aA: [-22, 24], aB: [158, 14], lA: [-8, 0], lB: [10, 0], ex: 's' }),
  poing: pz({ lean: 20, head: -12, aA: [-58, -62], aB: [80, 2], lA: [-40, -6], lB: [40, -34], ex: 'a' }),
  pied: pz({ lean: -28, head: 14, aA: [-74, -18], aB: [36, 74], lA: [-2, -8], lB: [98, -6], ex: 'a' }),
  tete: pz({ lean: 34, head: 10, aA: [-62, -22], aB: [-46, -26], lA: [-38, -8], lB: [36, -36], ex: 'a' }),
  taille: pz({ lean: 18, head: -10, aA: [-50, -40], aB: [66, 12], lA: [-36, -4], lB: [36, -30], ex: 'a' }),
  taille0: pz({ lean: -16, head: 8, aA: [36, 30], aB: [168, 26], lA: [-12, -20], lB: [14, -6], ex: 'a' }),
  ecrase: pz({ lean: 30, head: -14, aA: [64, 4], aB: [58, 4], lA: [-40, -10], lB: [38, -40], ex: 'a' }),
  ecrase0: pz({ lean: -18, head: 10, y: -34, aA: [168, 14], aB: [176, 10], lA: [-20, -50], lB: [30, -60], ex: 'a' }),
  tir: pz({ lean: 12, head: -8, aA: [-48, -30], aB: [94, 0], lA: [-30, -4], lB: [30, -22], ex: 'a' }),
  tir0: pz({ lean: -14, head: 8, aA: [50, 40], aB: [-134, -46], lA: [-10, -18], lB: [16, -4], ex: 'a' }),
  vise: pz({ lean: -6, head: 6, aA: [62, 36], aB: [90, 0], lA: [-20, -2], lB: [20, -14], ex: 'a' }),
  cast: pz({ lean: -5, head: -6, aA: [-118, -24], aB: [124, 24], lA: [-12, 0], lB: [14, 0], ex: 's' }),
  parle: pz({ lean: 5, head: -3, aA: [-34, 40], aB: [66, 58], lA: [-8, 0], lB: [10, -4], ex: 's' }),
  siffle: pz({ lean: 2, head: 2, aA: [-28, 30], aB: [52, 128], lA: [-10, 0], lB: [10, 0], ex: 'n' }),
  seme: pz({ lean: 34, head: -10, aA: [-10, 20], aB: [30, 16], lA: [-24, -30], lB: [40, -62], ex: 'n' }),
  course: pz({ lean: 26, head: -14, aA: [58, 78], aB: [-58, 62], lA: [-52, -44], lB: [62, -46], ex: 'a' }),
  saut: pz({ lean: 10, head: -6, y: -62, aA: [-112, -30], aB: [122, 18], lA: [-18, -74], lB: [46, -84], ex: 'a' }),
  tour: pz({ lean: 12, head: -4, aA: [-86, -8], aB: [92, 0], lA: [-22, -6], lB: [26, -14], ex: 'a' }),
  esquive: pz({ lean: -34, head: 18, x: -26, aA: [-52, -20], aB: [40, 40], lA: [-26, -16], lB: [38, -8], ex: 'n' }),
};
// Élan avant le coup : quelle pose précède
export const WIND = { taille: 'taille0', ecrase: 'ecrase0', tir: 'tir0', poing: 'arme', pied: 'arme', tete: 'arme', tour: 'arme', saut: 'garde' };
const mix = (a, b, t) => Array.isArray(a) ? a.map((v, i) => v + (b[i] - v) * t) : typeof a === 'number' ? a + (b - a) * t : t < .35 ? a : b;
export function lerpPose(a, b, t) { const o = {}; for (const k in N) o[k] = mix(a[k] ?? N[k], b[k] ?? N[k], t); return o; }
export const ease = { out: t => 1 - (1 - t) ** 3, in: t => t * t * t, io: t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2, back: t => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2, lin: t => t, el: t => t === 0 || t === 1 ? t : 2 ** (-9 * t) * Math.sin((t * 10 - .75) * 2.094) + 1 };

/* ── Dessin d'un héros. A = membres de derrière, B = membres de devant. ── */
export function drawPuppet(ctx, H, pose, o = {}) {
  const R = new Rig(ctx), t = o.t || 0; R.out = o.out || H.out || '#cfc4ff'; R.ow = o.ow ?? 15; if (H.ink) R.ink = H.ink; R.flat = o.flat || null; R.t = t; R.form = o.form || ''; R.wind = o.wind || 0; R.ex = o.ex || pose.ex || 'n'; R.blink = o.blink;
  const L = H.leg, A = H.arm, reach = ([h, k]) => Math.cos(h * D) * L.l1 + Math.cos((h + k) * D) * L.l2;
  const hip = -(Math.max(reach(pose.lA), reach(pose.lB)) + (L.foot || 20)), br = Math.sin(t * 2.1) * (o.calm ?? 1);
  const leg = (s, a, x) => R.at(x, 0, -a[0], () => { L.th(R, L.l1, s); R.at(0, L.l1, -a[1], () => { L.sh(R, L.l2, s); R.at(0, L.l2, (a[0] + a[1]) * (Math.abs(a[0]) > 60 ? .25 : .92), () => L.ft(R, s)); }); });
  const arm = (s, a, x, y) => R.at(x, y, -a[0], () => { A.up(R, A.l1, s); R.at(0, A.l1, -a[1], () => { A.fo(R, A.l2, s); R.at(0, A.l2, 0, () => A.hd(R, s, pose)); }); });
  for (R.pass = R.ow && !o.noOut ? 0 : 1; R.pass < 2; R.pass++) {
    R.at((pose.x || 0), (pose.y || 0), pose.rot, () => R.at(0, hip + br * .8, 0, () => {
      const T = -H.tor - br * 1.2;
      const head = fn => R.at(H.nx || 0, T, (pose.head || 0) + br * .8, fn, H.hs || 1);
      H.tail && H.tail(R, t, pose);
      R.at(0, 0, pose.lean, () => { H.hairBack && head(() => H.hairBack(R, t, pose)); H.back && H.back(R, t, pose); arm('A', [pose.aA[0] - br, pose.aA[1]], -H.sh, T + (H.sy || 12)); });
      leg('A', pose.lA, -H.hw); leg('B', pose.lB, H.hw);
      R.at(0, 0, pose.lean, () => { H.torso(R, t, pose); if (H.neck) H.neck(R, T); head(() => H.head(R, t, pose)); H.front && H.front(R, t, pose); arm('B', [pose.aB[0] + br, pose.aB[1]], H.sh, T + (H.sy || 12)); H.over && head(() => H.over(R, t, pose)); });
    }), pose.sx || 1, 1);
  }
}

/* ── Acteur : enchaîne des poses ── */
export class Actor {
  constructor(idle) { this.idle = idle || N; this.pose = { ...N, ...this.idle }; this.q = []; this.ox = 0; this.oy = 0; this.shake = 0; this.flash = 0; this.alpha = 1; this.t = Math.random() * 9; this.ko = false; }
  to(name, dur, o = {}) { this.q.push({ to: typeof name === 'string' ? (name === 'idle' ? this.idle : POSES[name] || N) : name, dur, ...o }); return this; }
  clear() { this.q = []; return this; }
  act(name, dx = 0, o = {}) { // élan, coup, retour. Rend le moment (s) de l'impact.
    this.clear(); const w = WIND[name], a = o.a ?? .16, b = .1;
    if (w) this.to(w, a, { e: 'out', ox: dx * .06 }); this.to(name, b, { e: 'in', ox: dx, spin: name === 'tour' ? 1 : 0 }); this.to(name, o.hold ?? .22, { ox: dx }); this.to('idle', .3, { e: 'io', ox: 0 });
    return (w ? a : 0) + b;
  }
  hit(s = 1) { if (this.ko) return; this.clear(); this.shake = .32 * s; this.flash = .14; this.to('hurt', .07, { e: 'out', ox: -16 * s }).to('hurt', .16, { ox: -16 * s }).to('idle', .3, { e: 'io', ox: 0 }); }
  fall() { this.ko = true; this.clear(); this.to('hurt', .12, { e: 'out', ox: -24 }).to('ko', .42, { e: 'in', ox: -44 }); }
  rise() { this.ko = false; this.clear(); this.to('garde', .4, { e: 'back', ox: 0 }).to('idle', .35, { e: 'io' }); }
  update(dt) {
    this.t += dt; this.shake = Math.max(0, this.shake - dt); this.flash = Math.max(0, this.flash - dt);
    const s = this.q[0]; if (!s) { if (!this.ko) this.pose = { ...N, ...this.idle }; return; }
    if (!s.from) { s.from = { ...this.pose }; s.fx = this.ox; s.k = 0; if (s.ox == null) s.ox = this.ox; }
    s.k += dt / s.dur; const k = Math.min(1, s.k), e = ease[s.e || 'lin'](k); this.pose = lerpPose(s.from, s.to, e); this.ox = s.fx + (s.ox - s.fx) * e;
    if (s.spin) this.pose.sx = Math.cos(k * Math.PI * 2); if (k >= 1) this.q.shift();
  }
}
