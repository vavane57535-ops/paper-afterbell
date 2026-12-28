// Marionnettes en papier découpé : squelette, passes de dessin, poses et animations.
export const INK = '#1b1530';
const cache = new Map();
// Les tracés animés changent à chaque image : on vide la réserve avant qu'elle ne remplisse la mémoire du téléphone
export const P2 = d => { let p = cache.get(d); if (!p) { if (cache.size > 4000) cache.clear(); cache.set(d, p = new Path2D(d)); } return p; };
const D = Math.PI / 180;
export const gfx = { shade: true, rim: true };
export const vent = { w: 0 }; // vent relatif : ce que les cheveux et tissus ressentent quand le corps bouge

export class Rig {
  constructor(c) { this.c = c; this.pass = 1; this.ink = INK; this.lw = 3; this.out = '#cfc4ff'; this.ow = 15; this.flat = null; }
  at(x, y, rot, fn, sx = 1, sy = sx) { const c = this.c; c.save(); c.translate(x, y); if (rot) c.rotate(rot * D); if (sx !== 1 || sy !== 1) c.scale(sx, sy); fn(); c.restore(); }
  f(d, col, o = {}) { // forme pleine cernée
    const c = this.c, p = typeof d === 'string' ? P2(d) : d; c.lineJoin = c.lineCap = 'round';
    if (this.pass === 0) { c.strokeStyle = c.fillStyle = this.out; c.lineWidth = this.ow; c.stroke(p); return; }
    c.fillStyle = this.flat || col; c.fill(p);
    if (!this.flat && gfx.shade && o.sh !== 0) { c.save(); c.clip(p); c.translate(o.sx ?? 5, o.sy ?? -4); c.strokeStyle = o.shc || 'rgba(20,8,48,.2)'; c.lineWidth = o.sw || 13; c.stroke(p); if (gfx.rim && o.rim !== 0) { c.translate(-(o.sx ?? 5) - 3.5, (-(o.sy ?? -4)) + 3); c.strokeStyle = o.rimc || this.rimc || 'rgba(255,255,255,.2)'; c.lineWidth = 6; c.stroke(p); } c.restore(); }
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
  poing2: pz({ lean: 10, head: -16, aB: [150, 20], aA: [-42, 60], lA: [-34, -10], lB: [34, -30], ex: 'a' }), revers0: pz({ lean: 14, head: -4, aA: [-40, 30], aB: [30, 118], lA: [-26, -8], lB: [28, -26], ex: 'a' }), revers: pz({ lean: 2, head: -8, aA: [-64, -10], aB: [112, -14], lA: [-34, -4], lB: [34, -22], ex: 'a' }),
  pique0: pz({ lean: -10, head: 6, aA: [62, 30], aB: [-40, 96], lA: [-18, -26], lB: [20, -8], ex: 'a' }), pique: pz({ lean: 26, head: -16, aA: [-78, -10], aB: [90, 0], lA: [-48, -4], lB: [48, -46], ex: 'a' }), drop: pz({ rot: -58, y: -96, lean: -8, head: 22, aA: [-70, -30], aB: [-50, -40], lA: [28, -8], lB: [36, -4], ex: 'a' }), drop0: pz({ lean: 20, head: -10, y: -40, aA: [-60, 40], aB: [-70, 40], lA: [40, -110], lB: [70, -120], ex: 'a' }),
  glisse: pz({ lean: -38, head: 24, aA: [-60, -20], aB: [50, 30], lA: [58, -92], lB: [84, -6], ex: 'a' }), cast2: pz({ lean: 12, head: -8, aA: [80, 12], aB: [98, 6], lA: [-30, -4], lB: [30, -24], ex: 'a' }), cast20: pz({ lean: -10, head: 4, aA: [-40, 70], aB: [-30, 84], lA: [-16, -20], lB: [18, -10], ex: 'a' }), tir2: pz({ lean: 6, head: -4, aA: [86, 2], aB: [94, 0], lA: [-26, -2], lB: [26, -16], ex: 'a' }),
  bloc: pz({ lean: 6, head: 2, aA: [58, 112], aB: [80, 104], lA: [-28, -8], lB: [28, -36], ex: 'a' }), soin: pz({ lean: 6, head: 6, aA: [46, 62], aB: [74, 48], lA: [-8, 0], lB: [10, -4], ex: 's' }), main: pz({ lean: 8, head: -6, aA: [-30, 30], aB: [84, 14], lA: [-16, 0], lB: [18, -10], ex: 'n' }), charge: pz({ lean: 8, head: -10, aA: [-46, 88], aB: [-28, 96], lA: [-30, -24], lB: [34, -46], ex: 'a' }),
  crie: pz({ lean: -14, head: -16, aA: [-66, -16], aB: [-54, -20], lA: [-24, -4], lB: [24, -14], ex: 'a' }), crie0: pz({ lean: 24, head: 14, aA: [20, 70], aB: [30, 74], lA: [-14, -24], lB: [18, -30], ex: 'a' }), penche: pz({ lean: 26, head: 8, aA: [-16, 40], aB: [40, 40], lA: [-14, 0], lB: [16, -10], ex: 'n' }), gonfle: pz({ lean: -12, head: -8, aA: [-34, 60], aB: [28, 74], lA: [-14, 0], lB: [16, -4], ex: 's' }), genou: pz({ lean: 12, head: 4, aA: [-20, 20], aB: [48, 40], lA: [-14, -88], lB: [82, -86], ex: 'n' }), assis: pz({ lean: -4, head: 4, aA: [20, 40], aB: [34, 50], lA: [82, -78], lB: [92, -80], ex: 'n' }),
  course2: pz({ lean: 26, head: -14, aA: [-58, 62], aB: [58, 78], lA: [62, -46], lB: [-52, -44], ex: 'a' }), plane: pz({ rot: 0, y: -46, lean: 30, head: -18, aA: [-96, -10], aB: [100, 6], lA: [-60, -20], lB: [-30, -50], ex: 'a' }), arrive: pz({ lean: 24, head: -8, aA: [-60, -20], aB: [20, 30], lA: [-30, -60], lB: [66, -92], ex: 'a' })
};
/* ── Gestes : suites de clés [pose, durée, courbe, avancée 0..1, options]. t:1 = moment de l'impact. ── */
const K = (p, d, e = 'io', ox = 0, o = {}) => ({ p, d, e, ox, ...o });
const frappe = (av, coup, o = {}) => [K(av, o.a || .17, 'out', -.05), K(coup, .075, 'in', 1, { t: 1, sq: -.7 }), K(coup, o.h || .2, 'lin', 1.02), K('idle', .32, 'io', 0)], reste = (p, a = .2, h = .34, o = {}) => [K(p, a, o.e || 'back', o.ox || 0, { t: 1, sq: o.sq ?? .3, oy: o.oy }), K(p, h, 'lin', o.ox || 0, { oy: o.oy }), K('idle', .3, 'io', 0)];
export const SEQ = {
  poing: frappe('arme', 'poing'), poing2: [K('arme', .12, 'out', .1), K('poing', .06, 'in', .92, { sq: -.4 }), K('poing', .07, 'lin', .94), K('poing2', .08, 'in', 1, { t: 1, sq: -.8, oy: -26 }), K('poing2', .16, 'out', 1, { oy: -34 }), K('idle', .32, 'io', 0)], taille: frappe('taille0', 'taille'), abat: [K('ecrase0', .2, 'out', .5, { oy: -70 }), K('ecrase0', .07, 'lin', .7, { oy: -84 }), K('ecrase', .08, 'in', 1, { t: 1, sq: 1 }), K('ecrase', .22, 'lin', 1), K('idle', .34, 'io', 0)], revers: frappe('revers0', 'revers'), pique: frappe('pique0', 'pique', { a: .2 }), tete: frappe('arme', 'tete'),
  pied: [K('arme', .14, 'out', 0), K('course', .1, 'lin', .6), K('pied', .09, 'in', 1, { t: 1, sq: -.6 }), K('pied', .2, 'lin', 1.01), K('idle', .32, 'io', 0)], drop: [K('course', .1, 'lin', .2), K('course2', .1, 'lin', .45), K('drop0', .12, 'out', .68, { oy: -60 }), K('drop', .1, 'in', 1, { t: 1, sq: -1, oy: -40 }), K('drop', .16, 'lin', 1.02, { oy: -40 }), K('arrive', .16, 'in', .8, { sq: .9 }), K('idle', .34, 'io', 0)], saut: [K('charge', .14, 'out', 0, { sq: .6 }), K('saut', .16, 'out', .55, { oy: -90 }), K('ecrase', .1, 'in', 1, { t: 1, sq: 1 }), K('ecrase', .16, 'lin', 1), K('idle', .34, 'io', 0)],
  vrille: [K('arme', .13, 'out', 0), K('tour', .3, 'io', 1, { spin: 2, t: 1 }), K('tour', .12, 'lin', 1.02), K('idle', .34, 'io', 0)], tourne: [K('arme', .12, 'out', 0), K('tour', .34, 'io', 0, { spin: 2, t: 1 }), K('idle', .28, 'io', 0)], glisse: [K('charge', .1, 'out', 0, { sq: .5 }), K('glisse', .18, 'out', .9, { t: 1 }), K('glisse', .16, 'out', 1), K('idle', .36, 'io', 0)], fonce: [K('charge', .16, 'out', -.06, { sq: .5 }), K('course', .07, 'lin', .3), K('course2', .07, 'lin', .6), K('tete', .09, 'in', 1, { t: 1, sq: -.8 }), K('tete', .18, 'lin', 1.03), K('idle', .34, 'io', 0)],
  cast: reste('cast', .24, .3, { oy: -10 }), cast2: [K('cast20', .2, 'out', -20), K('cast2', .09, 'in', 26, { t: 1, sq: -.5 }), K('cast2', .3, 'lin', 28), K('idle', .3, 'io', 0)], tir: [K('vise', .16, 'out', 0), K('vise', .05, 'lin', 0, { t: 1 }), K('tir', .06, 'out', -18, { sq: .4 }), K('vise', .2, 'io', -8), K('idle', .28, 'io', 0)], tir2: [K('tir2', .15, 'out', 0, { t: 1 }), K('tir2', .05, 'lin', -14), K('tir2', .06, 'lin', 0), K('tir2', .05, 'lin', -16), K('tir2', .1, 'lin', 0), K('idle', .28, 'io', 0)], lance: [K('tir0', .19, 'out', -14), K('tir', .08, 'in', 26, { t: 1, sq: -.4 }), K('tir', .2, 'lin', 28), K('idle', .3, 'io', 0)],
  bloc: reste('bloc', .14, .38, { sq: .5 }), soin: reste('soin', .22, .4), parle: reste('parle', .2, .55, { sq: .15 }), main: reste('main', .18, .4), gagne: [K('charge', .16, 'out', 0, { sq: .5 }), K('gagne', .16, 'back', 0, { t: 1, oy: -30, sq: -.5 }), K('gagne', .14, 'in', 0, { sq: .5 }), K('gagne', .4, 'lin', 0), K('idle', .3, 'io', 0)], charge: [K('charge', .2, 'out', 0, { sq: .7, t: 1 }), K('charge', .4, 'lin', 0, { tr: 1 }), K('idle', .3, 'io', 0)], crie: [K('crie0', .2, 'out', 0, { sq: .5 }), K('crie', .1, 'in', 0, { t: 1, sq: -.6 }), K('crie', .45, 'lin', 0, { tr: 1 }), K('idle', .3, 'io', 0)], siffle: reste('siffle', .16, .4), seme: reste('seme', .24, .3),
  esquive: [K('esquive', .09, 'out', -60, { t: 1 }), K('esquive', .16, 'lin', -64), K('idle', .28, 'io', 0)], penche: reste('penche', .22, .4), saute: [K('charge', .12, 'out', 0, { sq: .7 }), K('saut', .18, 'out', 0, { oy: -80, t: 1, sq: -.5 }), K('saut', .16, 'in', 0), K('arrive', .1, 'out', 0, { sq: .8 }), K('idle', .28, 'io', 0)], salto: [K('charge', .12, 'out', 0, { sq: .7 }), K('drop0', .32, 'io', 0, { oy: 0, arc: 130, tourne: 360, t: 1 }), K('arrive', .1, 'out', 0, { sq: .9 }), K('idle', .28, 'io', 0)], gonfle: reste('gonfle', .24, .36, { sq: -.4 }), genou: reste('genou', .22, .5, { sq: .3 }), assis: reste('assis', .24, .7), course: [K('course', .1, 'lin', .3), K('course2', .1, 'lin', .7, { t: 1 }), K('idle', .3, 'io', 0)], idle: [K('idle', .1, 'io', 0, { t: 1 })]
};
SEQ.ecrase = SEQ.abat; SEQ.tour = SEQ.vrille; SEQ.vise = SEQ.tir; SEQ.garde = SEQ.bloc;
const MELEE = new Set(['poing', 'poing2', 'taille', 'abat', 'revers', 'pique', 'tete', 'pied', 'drop', 'saut', 'vrille', 'glisse', 'fonce', 'course', 'ecrase', 'tour']); export const melee = n => MELEE.has(n);
const mix = (a, b, t) => Array.isArray(a) ? a.map((v, i) => v + (b[i] - v) * t) : typeof a === 'number' ? a + (b - a) * t : t < .35 ? a : b;
export function lerpPose(a, b, t) { const o = {}; for (const k in N) o[k] = mix(a[k] ?? N[k], b[k] ?? N[k], t); return o; }
export const ease = { out: t => 1 - (1 - t) ** 3, in: t => t * t * t, io: t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2, back: t => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2, lin: t => t, el: t => t === 0 || t === 1 ? t : 2 ** (-9 * t) * Math.sin((t * 10 - .75) * 2.094) + 1 };

/* ── Dessin d'un héros. A = membres de derrière, B = membres de devant. ── */
export function drawPuppet(ctx, H, pose, o = {}) {
  const R = new Rig(ctx), t = o.t || 0; R.out = o.out || H.out || '#cfc4ff'; R.ow = o.ow ?? 15; if (H.ink) R.ink = H.ink; if (H.rimc) R.rimc = H.rimc; R.flat = o.flat || null; R.t = t; R.form = o.form || ''; R.wind = vent.w = o.wind || 0; R.ex = o.ex || pose.ex || 'n'; R.blink = o.blink;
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

/* ── Acteur : joue les gestes, avec élan, écrasement, vent dans les cheveux et images fantômes ── */
export class Actor {
  constructor(idle) { this.idle = idle || N; this.pose = { ...N, ...this.idle }; this.q = []; this.ox = 0; this.oy = 0; this.shake = 0; this.flash = 0; this.alpha = 1; this.t = Math.random() * 9; this.ko = false; this.sq = 0; this.vs = 0; this.vent = 0; this.vv = 0; this.trace = []; this.rot = 0; }
  P(p) { return typeof p === 'string' ? (p === 'idle' ? { ...N, ...this.idle } : POSES[p] || N) : p; }
  clear() { this.q = []; this.rot = 0; return this; }
  act(name, dx = 0, o = 1) { // rend le temps (s) jusqu'à l'impact ; o = vitesse, ou { vite, hold } pour garder la pose finale un peu plus longtemps
    if (this.ko) return 0; const vite = typeof o === 'number' ? o : o.vite || 1, hold = o.hold || 0; const S = SEQ[name] || SEQ.main; this.clear(); let T = 0, hit = 0; for (const k of S) { const m = MELEE.has(name); this.q.push({ to: this.P(k.p), dur: k.d / vite, e: k.e, ox: m ? k.ox * dx : k.ox * Math.sign(dx || 1), oy: k.oy || 0, sq: k.sq, spin: k.spin, arc: k.arc, tourne: k.tourne, tr: k.tr }); T += k.d / vite; if (k.t) hit = T; } if (hold && this.q.length > 1) this.q[this.q.length - 2].dur += hold; return hit;
  }
  hit(s = 1) { if (this.ko) return; this.clear(); this.shake = .34 * s; this.flash = .13; this.vs = 5 * s; this.q.push({ to: POSES.hurt, dur: .06, e: 'out', ox: -24 * s }, { to: POSES.hurt, dur: .17, ox: -28 * s }, { to: this.P('idle'), dur: .34, e: 'io', ox: 0 }); }
  fall() { this.ko = true; this.clear(); this.q.push({ to: POSES.hurt, dur: .12, e: 'out', ox: -30, oy: -26 }, { to: POSES.ko, dur: .36, e: 'in', ox: -56, sq: 1 }); }
  rise() { this.ko = false; this.clear(); this.q.push({ to: POSES.genou, dur: .35, e: 'out', ox: 0 }, { to: POSES.gagne, dur: .22, e: 'back', ox: 0, oy: -20 }, { to: this.P('idle'), dur: .35, e: 'io' }); }
  update(dt) {
    this.t += dt; this.shake = Math.max(0, this.shake - dt); this.flash = Math.max(0, this.flash - dt); const px = this.ox, py = this.oy;
    this.vs += (-this.sq * 260 - this.vs * 17) * dt; this.sq += this.vs * dt;
    const s = this.q[0]; if (!s) { if (!this.ko) { this.pose = { ...N, ...this.idle }; this.ox = this.oy = 0; } }
    else {
      if (!s.from) { s.from = { ...this.pose }; s.fx = this.ox; s.fy = this.oy; s.k = 0; if (s.ox == null) s.ox = this.ox; s.oy = s.oy || 0; }
      s.k += dt / s.dur; const k = Math.min(1, s.k), e = ease[s.e || 'lin'](k); this.pose = lerpPose(s.from, s.to, Math.max(-.2, Math.min(1.25, e))); this.ox = s.fx + (s.ox - s.fx) * e; this.oy = s.fy + (s.oy - s.fy) * e - (s.arc ? Math.sin(k * Math.PI) * s.arc : 0); this.rot = s.tourne ? s.tourne * k : 0; if (s.tr) this.ox += (Math.random() - .5) * 4;
      if (s.spin) this.pose.sx = Math.cos(k * Math.PI * 2 * s.spin); if (k >= 1) { this.q.shift(); if (s.sq) this.vs += s.sq * 7; this.rot = 0; }
    }
    if (dt > 0) { const v = (this.ox - px) / dt, cible = Math.max(-2.2, Math.min(2.2, -v / 700)) + Math.max(-1, Math.min(1, (this.oy - py) / dt / 900)); this.vv += ((cible - this.vent) * 120 - this.vv * 11) * dt; this.vent += this.vv * dt; if (Math.abs(v) > 850) { this.trace.push({ ox: px, oy: py, pose: { ...this.pose }, l: .16, r: this.rot }); if (this.trace.length > 3) this.trace.shift(); } for (const g of this.trace) g.l -= dt; if (this.trace.length) this.trace = this.trace.filter(g => g.l > 0); }
  }
  // Applique décalage, écrasement et rotation autour des pieds (ou du bassin pendant un salto)
  place(c, sh = 0) { c.translate(this.ox + sh, this.oy); if (this.rot) { c.translate(0, -120); c.rotate(this.rot * D); c.translate(0, 120); } const q = Math.max(-.35, Math.min(.35, this.sq * .5)); if (Math.abs(q) > .004) c.scale(1 + q * .55, 1 - q * .55); }
}
