// Scène de combat : décors en papier découpé, combattants, effets. Coordonnées en unités virtuelles.
import { Actor, POSES, ease, INK, P2, gfx } from './rig.js';
import { drawHero, ART } from './heroes.js';
import { drawMonster, drawDrone, drawCrop } from './monsters.js';
import { drawIcon } from './icons.js';
import { ENEMIES, CROPS } from './world.js';
import { HEROES } from './cards.js';
export const DISP = '"Lilita One",sans-serif';
const TAU = Math.PI * 2, rnd = (a, b) => a + Math.random() * (b - a), clamp = (v, a, b) => Math.max(a, Math.min(b, v));

/* ───────── décors ───────── */
function paper(c, W, H, fn, col, sh = 'rgba(8,4,24,.45)', off = 7) { c.save(); c.shadowColor = sh; c.shadowBlur = 16; c.shadowOffsetY = -off * .4; c.shadowOffsetX = off * .3; c.fillStyle = col; c.beginPath(); fn(c); c.lineTo(W + 40, H + 40); c.lineTo(-40, H + 40); c.closePath(); c.fill(); c.restore(); }
function ridge(W, y, amp, n, seed, sharp) { return c => { c.moveTo(-40, y); for (let i = 0; i <= n; i++) { const x = -20 + (W + 40) * i / n, k = Math.sin(i * 12.9898 + seed) * 43758.5453, r = (k - Math.floor(k)) * 2 - 1; if (sharp) c.lineTo(x, y + r * amp); else c.quadraticCurveTo(x - (W / n) * .5, y - amp * (i % 2 ? 1 : -.6), x, y + r * amp * .5); } }; }
export function paintBg(c, bg, W, H, G) {
  const g = c.createLinearGradient(0, 0, 0, G), st = a => a.forEach(([p, k]) => g.addColorStop(p, k));
  if (bg === 'ecole') {
    st([[0, '#1c1746'], [.55, '#4b3a8c'], [1, '#b0608e']]); c.fillStyle = g; c.fillRect(0, 0, W, H);
    c.save(); c.shadowColor = 'rgba(255,236,190,.6)'; c.shadowBlur = 60; c.fillStyle = '#fff0cd'; c.beginPath(); c.arc(W * .73, G * .3, 62, 0, TAU); c.fill(); c.restore(); c.fillStyle = 'rgba(214,186,150,.45)'; for (const [x, y, r] of [[-18, -10, 14], [20, 16, 10], [6, -28, 7]]) { c.beginPath(); c.arc(W * .73 + x, G * .3 + y, r, 0, TAU); c.fill(); }
    c.fillStyle = '#f6e7ff'; for (let i = 0; i < 46; i++) { const x = (i * 197.3) % W, y = (i * 83.7) % (G * .55); c.globalAlpha = .25 + (i % 5) * .13; c.fillRect(x, y, 2.5, 2.5); } c.globalAlpha = 1;
    paper(c, W, H, ridge(W, G * .62, 40, 9, 3), '#3a2d72');
    // l'école
    const X = W * .36, sw = Math.min(760, W * .62), top = G * .34, wall = '#2c2258'; c.save(); c.shadowColor = 'rgba(8,4,24,.5)'; c.shadowBlur = 18; c.shadowOffsetY = -4; c.fillStyle = wall; c.beginPath(); c.moveTo(X - sw / 2, H); c.lineTo(X - sw / 2, top + 70); c.lineTo(X - 90, top + 70); c.lineTo(X - 90, top - 30); c.lineTo(X, top - 110); c.lineTo(X + 90, top - 30); c.lineTo(X + 90, top + 70); c.lineTo(X + sw / 2, top + 70); c.lineTo(X + sw / 2, H); c.fill(); c.restore();
    c.fillStyle = '#43357e'; c.fillRect(X - sw / 2 - 12, top + 58, sw + 24, 16); c.beginPath(); c.moveTo(X - 108, top - 22); c.lineTo(X, top - 124); c.lineTo(X + 108, top - 22); c.lineTo(X + 90, top - 22); c.lineTo(X, top - 102); c.lineTo(X - 90, top - 22); c.fill();
    c.fillStyle = '#ffe9b8'; c.beginPath(); c.arc(X, top - 12, 40, 0, TAU); c.fill(); c.strokeStyle = INK; c.lineWidth = 6; c.stroke(); c.lineWidth = 5; c.lineCap = 'round'; c.beginPath(); c.moveTo(X, top - 12); c.lineTo(X - 18, top - 28); c.moveTo(X, top - 12); c.lineTo(X + 4, top + 18); c.stroke();
    for (let r = 0; r < 3; r++) for (let i = 0; i < Math.floor(sw / 78); i++) { const x = X - sw / 2 + 24 + i * 78, y = top + 98 + r * 74, on = (i * 7 + r * 5) % 4 === 0; c.fillStyle = on ? '#ffcf72' : '#1e1742'; c.fillRect(x, y, 46, 48); c.strokeStyle = '#4c3d8c'; c.lineWidth = 5; c.strokeRect(x, y, 46, 48); c.lineWidth = 3; c.beginPath(); c.moveTo(x + 23, y); c.lineTo(x + 23, y + 48); c.stroke(); }
    paper(c, W, H, ridge(W, G - 70, 16, 30, 8, 1), '#241b4b'); c.strokeStyle = '#1a1338'; c.lineWidth = 7; for (let x = -10; x < W + 40; x += 34) { c.beginPath(); c.moveTo(x, G - 10); c.lineTo(x, G - 118); c.stroke(); } c.lineWidth = 8; c.beginPath(); c.moveTo(0, G - 98); c.lineTo(W, G - 98); c.moveTo(0, G - 48); c.lineTo(W, G - 48); c.stroke();
    paper(c, W, H, ridge(W, G - 34, 5, 16, 2), '#6a4d86'); const f = c.createLinearGradient(0, G - 40, 0, H); f.addColorStop(0, 'rgba(255,190,170,.22)'); f.addColorStop(.35, 'rgba(20,10,50,.1)'); f.addColorStop(1, 'rgba(14,8,36,.86)'); c.fillStyle = f; c.fillRect(0, G - 34, W, H); c.strokeStyle = 'rgba(255,240,220,.4)'; c.lineWidth = 5; c.beginPath(); for (let i = -3; i < 9; i++) { const x = W * i / 6; c.moveTo(x + 90, G - 28); c.lineTo(x - 60, H); } c.stroke();
  } else if (bg === 'colore') {
    st([[0, '#2ba7a0'], [.5, '#ffd27a'], [1, '#ff8f8a']]); c.fillStyle = g; c.fillRect(0, 0, W, H);
    c.save(); c.translate(W * .5, G * .72); for (let i = 0; i < 22; i++) { c.rotate(TAU / 22); c.fillStyle = i % 2 ? 'rgba(255,255,255,.15)' : 'rgba(255,120,150,.1)'; c.beginPath(); c.moveTo(0, 0); c.lineTo(-90, -1400); c.lineTo(90, -1400); c.fill(); } c.restore();
    for (const [x, y, s] of [[.14, .2, 1], [.46, .12, .8], [.82, .24, 1.2]]) { c.save(); c.translate(W * x, G * y); c.scale(s, s); c.shadowColor = 'rgba(60,20,60,.3)'; c.shadowBlur = 12; c.shadowOffsetY = 7; c.fillStyle = '#fff8ea'; c.beginPath(); c.arc(-46, 0, 28, 0, TAU); c.arc(-8, -16, 38, 0, TAU); c.arc(36, -4, 30, 0, TAU); c.rect(-52, 0, 92, 27); c.fill(); c.restore(); }
    paper(c, W, H, ridge(W, G * .66, 76, 6, 5), '#e2607f'); paper(c, W, H, ridge(W, G * .76, 56, 8, 1), '#8e5bd0');
    for (const [x, h, col, r] of [[.09, 250, '#ffd23f', -5], [.2, 180, '#3ec3b5', 4], [.55, 210, '#ff6f59', 3], [.92, 270, '#4b8cf5', -4]]) { c.save(); c.translate(W * x, G - 20); c.rotate(r * Math.PI / 180); c.shadowColor = 'rgba(30,8,50,.4)'; c.shadowBlur = 12; c.shadowOffsetX = 5; c.fillStyle = col; c.fillRect(-26, -h, 52, h); c.fillStyle = '#ffe2b0'; c.beginPath(); c.moveTo(-26, -h); c.lineTo(0, -h - 62); c.lineTo(26, -h); c.fill(); c.shadowColor = 'transparent'; c.fillStyle = INK; c.beginPath(); c.moveTo(-9, -h - 41); c.lineTo(0, -h - 62); c.lineTo(9, -h - 41); c.fill(); c.fillStyle = 'rgba(0,0,0,.14)'; c.fillRect(9, -h, 17, h); c.restore(); }
    paper(c, W, H, ridge(W, G - 50, 18, 12, 9), '#36a86d'); for (let i = 0; i < 16; i++) { const x = (i * 173) % W, col = ['#ff6f9c', '#ffd23f', '#fff', '#6fb7ff'][i % 4]; c.fillStyle = '#1f6f48'; c.fillRect(x - 2, G - 70 - i % 3 * 8, 4, 40); c.fillStyle = col; for (let k = 0; k < 5; k++) { c.beginPath(); c.arc(x + Math.cos(k * 1.256) * 8, G - 72 - i % 3 * 8 + Math.sin(k * 1.256) * 8, 6, 0, TAU); c.fill(); } c.fillStyle = '#7a4a1c'; c.beginPath(); c.arc(x, G - 72 - i % 3 * 8, 5, 0, TAU); c.fill(); }
    paper(c, W, H, ridge(W, G - 32, 6, 14, 4), '#5cc985'); const f = c.createLinearGradient(0, G - 30, 0, H); f.addColorStop(0, 'rgba(255,255,220,.25)'); f.addColorStop(.4, 'rgba(20,70,80,.35)'); f.addColorStop(1, 'rgba(10,30,60,.9)'); c.fillStyle = f; c.fillRect(0, G - 32, W, H); for (const [x, col] of [[.12, '#ff6f9c'], [.42, '#ffd23f'], [.7, '#4b8cf5'], [.95, '#ff6f59']]) { c.fillStyle = col; c.globalAlpha = .8; c.beginPath(); c.ellipse(W * x, G + 44, 74, 13, 0, 0, TAU); c.ellipse(W * x + 70, G + 32, 18, 5, 0, 0, TAU); c.fill(); } c.globalAlpha = 1;
  } else {
    st([[0, '#07040f'], [.6, '#2a0d3a'], [1, '#6b1337']]); c.fillStyle = g; c.fillRect(0, 0, W, H);
    c.save(); c.translate(W * .64, G * .34); c.shadowColor = 'rgba(255,40,80,.75)'; c.shadowBlur = 80; c.fillStyle = '#d61f42'; c.beginPath(); c.arc(0, 0, 118, 0, TAU); c.fill(); c.shadowBlur = 0; c.fillStyle = '#ffdfc9'; c.beginPath(); c.moveTo(-104, 0); c.quadraticCurveTo(0, -92, 104, 0); c.quadraticCurveTo(0, 92, -104, 0); c.fill(); c.fillStyle = '#0a0412'; c.beginPath(); c.ellipse(-8, 0, 15, 44, 0, 0, TAU); c.fill(); c.restore();
    c.strokeStyle = 'rgba(255,90,120,.16)'; c.lineWidth = 3; for (let i = 0; i < 7; i++) { c.beginPath(); c.ellipse(W * .64, G * .34, 170 + i * 74, 130 + i * 60, .1 * i, 0, TAU); c.stroke(); }
    paper(c, W, H, ridge(W, G * .7, 120, 16, 7, 1), '#1d0a2b', 'rgba(255,30,80,.25)'); paper(c, W, H, ridge(W, G * .84, 90, 22, 2, 1), '#120619', 'rgba(255,30,80,.2)');
    for (const [x, y, r, s] of [[.08, .3, -14, 1], [.28, .16, 12, .7], [.44, .42, -6, .6], [.9, .16, 16, .9], [.94, .56, -10, .7]]) { c.save(); c.translate(W * x, G * y); c.rotate(r * Math.PI / 180); c.scale(s, s); c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 14; c.shadowOffsetY = 9; c.fillStyle = '#d9cbb4'; c.beginPath(); c.moveTo(-44, -60); c.lineTo(40, -64); c.lineTo(46, 50); c.lineTo(24, 62); c.lineTo(8, 48); c.lineTo(-14, 66); c.lineTo(-46, 52); c.fill(); c.shadowColor = 'transparent'; c.strokeStyle = '#8c7a78'; c.lineWidth = 3; for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(-32, -42 + i * 15); c.lineTo(30 - (i * 13) % 26, -44 + i * 15); c.stroke(); } c.restore(); }
    paper(c, W, H, ridge(W, G - 34, 7, 18, 6), '#2b0f33', 'rgba(255,40,90,.35)'); const f = c.createLinearGradient(0, G - 30, 0, H); f.addColorStop(0, 'rgba(255,60,100,.2)'); f.addColorStop(.4, 'rgba(10,2,18,.4)'); f.addColorStop(1, 'rgba(6,1,12,.95)'); c.fillStyle = f; c.fillRect(0, G - 34, W, H); c.strokeStyle = 'rgba(255,70,110,.45)'; c.lineWidth = 3; c.beginPath(); for (let i = 0; i < 9; i++) { let x = (i * 211) % W, y = G - 20; c.moveTo(x, y); for (let k = 0; k < 4; k++) { x += (k % 2 ? -1 : 1) * 34 + i * 3; y += 22; c.lineTo(x, y); } } c.stroke();
  }
}
let grain; // papier : fibres discrètes par-dessus toute la scène
export function paperTile() { if (grain) return grain; const c = grain = document.createElement('canvas'); c.width = c.height = 160; const x = c.getContext('2d'), d = x.createImageData(160, 160); for (let i = 0; i < d.data.length; i += 4) { const v = Math.random() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 13; } x.putImageData(d, 0, 0); x.strokeStyle = 'rgba(255,255,255,.05)'; for (let i = 0; i < 26; i++) { const a = Math.random() * 160, b = Math.random() * 160; x.beginPath(); x.moveTo(a, b); x.quadraticCurveTo(a + rnd(-20, 20), b + rnd(-20, 20), a + rnd(-34, 34), b + rnd(-34, 34)); x.stroke(); } return c; }
export function outText(c, s, x, y, size, col = '#fff', o = {}) { c.save(); c.translate(x, y); if (o.rot) c.rotate(o.rot); if (o.sx) c.scale(o.sx, o.sy || o.sx); c.font = `${size}px ${DISP}`; c.textAlign = o.al || 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.strokeStyle = o.ink || INK; c.lineWidth = o.lw || size * .24; c.strokeText(s, 0, size * .06); c.strokeText(s, 0, 0); c.fillStyle = col; c.fillText(s, 0, 0); c.restore(); }

/* ───────── effets ───────── */
export class FX {
  constructor() { this.l = []; }
  add(o) { o.t = -(o.delay || 0); o.life = o.life || .6; this.l.push(o); if (this.l.length > 420) this.l.splice(0, this.l.length - 420); return o; }
  num(x, y, s, col, size = 46, o = {}) { this.add({ x: x + rnd(-14, 14), y, vx: rnd(-40, 40), vy: -190, g: 330, life: .95, d: (c, p, k) => { const z = k < .15 ? .5 + k / .15 * .8 : k < .25 ? 1.3 - (k - .15) * 3 : 1; c.globalAlpha = k > .7 ? 1 - (k - .7) / .3 : 1; outText(c, s, p.x, p.y, size, col, { sx: z }); }, ...o }); }
  text(x, y, s, col = '#fff', size = 30, o = {}) { this.add({ x, y, vy: -36, life: 1.3, d: (c, p, k) => { const z = Math.min(1, k / .1); c.globalAlpha = k > .75 ? 1 - (k - .75) / .25 : 1; outText(c, s, p.x, p.y, size, col, { sx: .7 + .3 * ease.back(z) }); }, ...o }); }
  burst(x, y, col = '#fff', r = 70, o = {}) { const n = 9, a0 = Math.random() * 6; this.add({ x, y, life: .26, d: (c, p, k) => { const R = r * ease.out(Math.min(1, k * 1.8)), q = 1 - k; c.beginPath(); for (let i = 0; i < n * 2; i++) { const a = a0 + i * Math.PI / n, l = i % 2 ? R * .42 : R * (.8 + (i % 4) * .13); c.lineTo(p.x + Math.cos(a) * l, p.y + Math.sin(a) * l); } c.closePath(); c.globalAlpha = Math.min(1, q * 2); c.fillStyle = col; c.strokeStyle = INK; c.lineWidth = 5; c.lineJoin = 'round'; c.stroke(); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(p.x, p.y, R * .3 * q, 0, TAU); c.fill(); }, ...o }); }
  slash(x, y, col = '#fff', len = 170, rot = rnd(-.9, -.4), o = {}) { this.add({ x, y, life: .3, d: (c, p, k) => { const e = ease.out(Math.min(1, k * 2)), w = 26 * (1 - k); c.save(); c.translate(p.x, p.y); c.rotate(rot); c.beginPath(); c.moveTo(-len * .5, 10); c.quadraticCurveTo(0, -w - 10, -len * .5 + len * e, 0); c.quadraticCurveTo(0, w * .3, -len * .5, 10); c.fillStyle = col; c.strokeStyle = INK; c.lineWidth = 6; c.globalAlpha = Math.min(1, (1 - k) * 2); c.stroke(); c.fill(); c.restore(); }, ...o }); }
  ring(x, y, col, r = 90, o = {}) { this.add({ x, y, life: .45, d: (c, p, k) => { c.globalAlpha = 1 - k; c.strokeStyle = col; c.lineWidth = 14 * (1 - k) + 1; c.beginPath(); c.ellipse(p.x, p.y, r * ease.out(k), r * ease.out(k) * (o.flat || 1), 0, 0, TAU); c.stroke(); }, ...o }); }
  bits(x, y, cols, n = 12, sp = 300, o = {}) { cols = [].concat(cols); for (let i = 0; i < n; i++) { const a = rnd(0, TAU), v = rnd(.35, 1) * sp, z = rnd(5, 13), rv = rnd(-9, 9), col = cols[i % cols.length]; this.add({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - sp * .4, g: 780, life: rnd(.5, .95), d: (c, p, k) => { c.save(); c.translate(p.x, p.y); c.rotate(rv * k * 2); c.globalAlpha = k > .7 ? (1 - k) / .3 : 1; c.fillStyle = col; c.beginPath(); c.moveTo(-z, -z * .6); c.lineTo(z * .8, -z); c.lineTo(z, z * .5); c.lineTo(-z * .5, z * .8); c.fill(); c.restore(); }, ...o }); } }
  icon(ic, x0, y0, x1, y1, o = {}) { const h = o.arc ?? 90; this.add({ x: x0, y: y0, life: o.life || .42, d: (c, p, k) => { const e = o.e ? ease[o.e](k) : k, x = x0 + (x1 - x0) * e, y = y0 + (y1 - y0) * e - Math.sin(k * Math.PI) * h; c.save(); c.translate(x, y); if (o.spin) c.rotate(k * o.spin); c.globalAlpha = o.fade && k > .7 ? (1 - k) / .3 : 1; drawIcon(c, ic, 0, 0, (o.size || 46) * (o.pop ? 1 + Math.sin(k * Math.PI) * .5 : 1), { halo: '#fff', hw: 8 }); c.restore(); }, end: o.end, ...o }); }
  beam(x0, y0, x1, y1, col, w = 26, o = {}) { this.add({ x: x0, y: y0, life: .32, d: c => { }, ...o, d: (c, p, k) => { const e = Math.min(1, k * 4), q = 1 - Math.max(0, (k - .5) * 2), x = x0 + (x1 - x0) * e, y = y0 + (y1 - y0) * e; c.lineCap = 'round'; for (const [cc, m] of [[INK, 1.5], [col, 1], ['#fff', .4]]) { c.strokeStyle = cc; c.lineWidth = Math.max(.5, w * m * q); c.beginPath(); c.moveTo(x0, y0); c.lineTo(x, y); c.stroke(); } } }); }
  bolt(x0, y0, x1, y1, col = '#ffe45c', o = {}) { this.add({ x: x0, y: y0, life: .34, d: (c, p, k) => { if (Math.random() < .2) return; c.lineCap = c.lineJoin = 'round'; const pt = [[x0, y0]]; for (let i = 1; i < 7; i++) pt.push([x0 + (x1 - x0) * i / 7 + rnd(-24, 24), y0 + (y1 - y0) * i / 7 + rnd(-24, 24)]); pt.push([x1, y1]); for (const [cc, w] of [[INK, 14], [col, 8], ['#fff', 3]]) { c.strokeStyle = cc; c.lineWidth = w * (1 - k * .6); c.beginPath(); pt.forEach(q => c.lineTo(...q)); c.stroke(); } }, ...o }); }
  shield(x, y, col = '#8cc0ff', r = 80, o = {}) { this.add({ x, y, life: .5, d: (c, p, k) => { c.save(); c.translate(p.x, p.y); const z = .7 + .35 * ease.back(Math.min(1, k * 2.4)); c.scale(z * r / 22, z * r / 22); c.globalAlpha = k > .55 ? (1 - k) / .45 : .9; c.translate(-24, -24); c.fillStyle = col; c.globalAlpha *= .5; const q = P2('M24 4C31 9 38 10 43 10C43 26 38 38 24 45C10 38 5 26 5 10C10 10 17 9 24 4Z'); c.fill(q); c.globalAlpha = Math.min(1, c.globalAlpha * 2); c.strokeStyle = '#fff'; c.lineWidth = 1.6; c.stroke(q); c.restore(); }, ...o }); }
  update(dt) { for (const p of this.l) { p.t += dt; if (p.t < 0) continue; if (p.g) p.vy += p.g * dt; if (p.vx) p.x += p.vx * dt; if (p.vy) p.y += p.vy * dt; if (p.t >= p.life && p.end) p.end(); } this.l = this.l.filter(p => p.t < p.life); }
  draw(c) { for (const p of this.l) { if (p.t < 0) continue; c.save(); p.d(c, p, Math.min(1, p.t / p.life)); c.restore(); } }
}

/* ───────── combattants ───────── */
class Hero {
  constructor(p) { this.id = p.id; this.kind = 'hero'; this.key = p.hero; const A = ART[p.hero]; this.actor = new Actor({ ...POSES.idle, ...A.idle }); this.form = ''; this.drones = []; this.crops = []; this.h = 300; this.w = 150; this.x = this.y = 0; this.s = 1; this.alpha = 1; this.lift = 0; }
  get cx() { return this.x + this.actor.ox * this.s; } get cy() { return this.y - 150 * this.s; }
  attack(pose, tx, half = 60) { const d = tx == null ? 60 : clamp((tx - half - this.x) / this.s - 95, 20, 1200); this.front = .8; return this.actor.act(pose, d); }
  draw(c, t, dt) {
    const a = this.actor; a.update(dt); this.front = Math.max(0, (this.front || 0) - dt); const sh = a.shake > 0 ? Math.sin(a.shake * 90) * 9 * a.shake * 3 : 0;
    c.save(); c.globalAlpha = .34; c.fillStyle = '#0b0620'; c.beginPath(); c.ellipse(this.x + a.ox * this.s, this.y + 4, 78 * this.s, 15 * this.s, 0, 0, TAU); c.fill(); c.restore();
    this.crops.forEach((q, i) => { c.save(); c.translate(this.x + (-86 + i * 58) * this.s, this.y + 24 * this.s); c.scale(this.s * 1.15, this.s * 1.15); drawCrop(c, q.k, 1 - clamp(q.t / CROPS[q.k].t, 0, 1), t + i); c.restore(); });
    c.save(); c.translate(this.x + (a.ox + sh) * this.s, this.y + a.oy * this.s); c.scale(this.s, this.s); c.globalAlpha = this.alpha;
    if (this.form === 'instinct') { c.save(); const g = c.createRadialGradient(0, -170, 20, 0, -170, 190); g.addColorStop(0, 'rgba(90,150,255,.5)'); g.addColorStop(1, 'rgba(90,110,255,0)'); c.fillStyle = g; c.fillRect(-200, -380, 400, 400); c.restore(); }
    drawHero(c, this.key, a.pose, { t: a.t, form: this.form, blink: (a.t % 4.1) < .12, ex: this.away ? 'x' : null, flat: a.flash > 0 && a.flash % .1 > .05 ? '#fff' : null }); c.restore();
    this.drones.forEach((d, i) => { d.x = this.x + [74, 0, -74][i % 3] * this.s; d.y = this.y - [342, 372, 342][i % 3] * this.s; d.a = Math.max(0, (d.a || 0) - dt * 3); c.save(); c.translate(d.x, d.y + Math.sin(t * 2 + i) * 4 + 30 * this.s); c.scale(this.s * 1.25, this.s * 1.25); drawDrone(c, d.k, t + i, d.a); c.restore(); });
  }
}
class Foe {
  constructor(e) { this.id = e.id; this.kind = 'foe'; this.key = e.k; const d = ENEMIES[e.k]; this.d = d; this.w = d.w; this.h = d.ht; this.as = e.as; this.p2 = e.p2; this.t = Math.random() * 9; this.x = this.y = 0; this.s = 1; this.ox = 0; this.a = 0; this.shake = 0; this.flash = 0; this.dead = 0; this.gone = 0; this.q = []; this.enter = 0; }
  get cx() { return this.x + this.ox; } get cy() { return this.y - (this.d.fly ? this.h * .62 : this.h * .5) * this.s; }
  attack(tx, o = {}) { this.front = .8; const dx = tx == null ? 0 : clamp(tx - this.x + (this.w * .42 + 70) * this.s, -1600, -20); this.q = [{ ox: 26, a: .25, d: .16, e: 'out' }, { ox: o.stay ? -40 : dx, a: 1, d: .13, e: 'in' }, { ox: o.stay ? -40 : dx, a: 1, d: o.hold || .2 }, { ox: 0, a: 0, d: .32, e: 'io' }]; return .29; }
  cast() { this.q = [{ ox: 0, a: .8, d: .2, e: 'out' }, { ox: 0, a: .8, d: .2 }, { ox: 0, a: 0, d: .3, e: 'io' }]; return .25; }
  hit(s = 1) { this.shake = .3 * s; this.flash = .13; this.hurt = .3; }
  draw(c, t, dt) {
    this.t += dt; this.front = Math.max(0, (this.front || 0) - dt); this.enter = Math.min(1, this.enter + dt * 2.6); this.shake = Math.max(0, this.shake - dt); this.flash = Math.max(0, this.flash - dt); this.hurt = Math.max(0, (this.hurt || 0) - dt);
    const s = this.q[0]; if (s) { if (s.k == null) { s.k = 0; s.x0 = this.ox; s.a0 = this.a; } s.k = Math.min(1, s.k + dt / s.d); const e = ease[s.e || 'lin'](s.k); this.ox = s.x0 + (s.ox - s.x0) * e; this.a = s.a0 + (s.a - s.a0) * e; if (s.k >= 1) this.q.shift(); }
    if (this.dead > 0) this.dead += dt; if (this.gone > 0) this.gone += dt; const sh = this.shake > 0 ? Math.sin(this.shake * 95) * 26 * this.shake : 0, en = ease.back(this.enter);
    if (this.dead > 1.1 || this.gone > 1.6) return false;
    if (!this.dead) { c.save(); c.globalAlpha = .34 * this.enter; c.fillStyle = '#0b0620'; c.beginPath(); c.ellipse(this.x + this.ox, this.y + 5, this.w * .46 * this.s, 15 * this.s, 0, 0, TAU); c.fill(); c.restore(); }
    const o = { a: this.a, ex: this.dead || this.gone ? 'x' : this.hurt > 0 ? 'h' : this.stun ? 'x' : 'n', blink: (this.t % 3.7) < .12, as: this.as, p2: this.p2, flat: this.flash > .06 ? '#fff' : null }, D = () => drawMonster(c, this.key, this.stun ? 0 : this.t, o);
    c.save(); c.translate(this.x + this.ox + sh, this.y); c.scale(this.s * (this.dead ? 1 : 1), this.s * (this.dead ? 1 : en));
    if (this.dead) { // déchiré en deux
      const k = this.dead / 1.1, e = ease.in(k); for (const d of [-1, 1]) { c.save(); c.globalAlpha = 1 - e; c.translate(d * 60 * ease.out(k), 90 * e); c.rotate(d * .5 * ease.out(k)); c.beginPath(); const T = -this.h * 1.25, B = 40; c.moveTo(d * 700, T); for (let i = 0; i <= 10; i++) c.lineTo((i % 2 ? 16 : -16) + (i % 3) * 7, T + (B - T) * i / 10); c.lineTo(d * 700, B); c.closePath(); c.clip(); D(); c.restore(); }
    } else if (this.gone) { const k = this.gone / 1.6; c.globalAlpha = 1 - k; c.translate(k * 160, 0); c.scale(-1, 1); D(); }
    else D();
    c.restore(); return true;
  }
}
export class Scene {
  constructor(cv) { this.cv = cv; this.c = cv.getContext('2d'); this.fx = new FX(); this.u = new Map(); this.bg = 'ecole'; this.shake = 0; this.t = 0; this.W = 1600; this.H = 900; this.q = 1; this.motes = Array.from({ length: 34 }, () => ({ x: Math.random(), y: Math.random(), s: rnd(.5, 1.6), v: rnd(.4, 1.4), r: rnd(0, 6) })); this.dark = 0; this.cost = 0; }
  resize(W, H, k, L) { this.W = W; this.H = H; this.k = k; this.L = L; this.cv.width = Math.round(W * k); this.cv.height = Math.round(H * k); this.bgc = null; this.layout(); }
  setBg(b) { if (b !== this.bg) { this.bg = b; this.bgc = null; } }
  get(id) { return this.u.get(id); }
  actor(h, solo) { const k = '_' + h; this.casts = this.casts || {}; let u = this.casts[k]; if (!u) u = this.casts[k] = new Hero({ id: k, hero: h }); if (solo && this.lastSolo !== h) { this.lastSolo = h; u.actor.clear().to('gagne', .18, { e: 'back' }).to('gagne', .5).to('idle', .3, { e: 'io' }); } u.solo = solo; return u; }
  all(k) { return [...this.u.values()].filter(u => u.kind === k); }
  clear() { this.u.clear(); this.fx.l = []; }
  sync(players, foes, meId) { // crée ce qui manque, retire ce qui n'existe plus
    const keep = new Set(); this.meId = meId;
    for (const p of players) { keep.add(p.id); let u = this.u.get(p.id); if (!u || u.key !== p.hero) this.u.set(p.id, u = new Hero(p)); u.away = p.away; u.form = p.st && p.st.instinct ? 'instinct' : ''; if (p.hp <= 0 && !u.actor.ko && !this.busy) { u.actor.fall(); } if (p.hp > 0 && u.actor.ko && !this.busy) u.actor.rise(); if (p.c && !this.busy) { u.drones = p.c.drones.map(d => ({ ...u.drones.find(o => o.u === d.u), ...d })); u.crops = p.c.crops.map(q => ({ ...q })); } else if (!p.c) { u.drones = []; u.crops = []; } }
    for (const e of foes || []) { if (e.hp <= 0 || e.gone) { if (this.u.has(e.id)) keep.add(e.id); continue; } keep.add(e.id); let u = this.u.get(e.id); if (!u) this.u.set(e.id, u = new Foe(e)); u.stun = !!e.st.stun; u.p2 = e.p2; }
    for (const [id, u] of this.u) if (!keep.has(id) && !(u.dead || u.gone)) this.u.delete(id);
    this.layout();
  }
  layout() {
    const L = this.L; if (!L) return; const { W } = this, hs = this.all('hero'), fs = this.all('foe').filter(f => !f.dead && !f.gone), av = L.ground - L.top, port = L.port;
    // Mon héros est devant, les autres derrière en quinconce
    const me = hs.findIndex(h => h.id === this.meId); if (me > 0) hs.unshift(...hs.splice(me, 1)); const n = hs.length, s0 = Math.min(1.12, av / 470);
    const X = port ? [[.24], [.32, .13], [.37, .22, .08], [.42, .305, .19, .08]][n - 1] : [[.23], [.3, .15], [.34, .21, .09], [.37, .265, .165, .07]][n - 1]; if (L.bas && n > 2) { const Y = n === 3 ? [.37, .255, .15] : [.41, .32, .235, .15]; X.splice(0, n, ...Y); } const hsF = port ? [.86, .72, .6, .54][n - 1] : [1, .94, .86, .8][n - 1], hs1 = Math.min(s0, port ? W / 640 : 9) * hsF;
    hs.forEach((h, i) => { h.x = W * X[i]; h.y = L.ground - (i % 2 ? 46 : 0) * (n > 1 ? 1 : 0) * Math.min(1, s0); h.s = hs1 * (i % 2 ? .93 : 1); h.z = h.y; });
    const m = fs.length; if (!m) return; const tot = fs.reduce((a, f) => a + Math.max(150, f.w), 0) + (m - 1) * 26, room = W * (port ? .5 : .5), s1 = Math.min(s0 * 1.02, room / tot, av / (Math.max(...fs.map(f => f.h)) + (port ? 60 : 84))); let x = W * (port ? .995 : .985) - Math.max(0, (room - tot * s1) * .42);
    for (let i = m - 1; i >= 0; i--) { const f = fs[i], w = Math.max(150, f.w) * s1; x -= w / 2; f.x = x; f.s = s1; f.y = L.ground - (m > 2 && i % 2 ? 40 * s1 : 0) - (f.d.fly ? 34 * s1 : 0); f.g = L.ground; f.z = f.y; x -= w / 2 + 26 * s1; }
  }
  hitAt(x, y, kinds) { let best = null, bd = 1e9; for (const u of this.u.values()) { if (!kinds.includes(u.kind) || u.dead || u.gone) continue; const w = Math.max(80, u.w * .62) * u.s, h = u.h * u.s; if (x > u.x - w && x < u.x + w && y > u.y - h - 90 && y < u.y + 80) { const d = Math.abs(x - u.x); if (d < bd) { bd = d; best = u; } } } return best; }
  frame(dt) {
    const t0 = performance.now(), { c, W, H, k } = this; this.t += dt; if (!this.L) return;
    if (!this.bgc) { const b = this.bgc = document.createElement('canvas'), r = Math.min(k, 1.25); b.width = Math.ceil((W + 60) * r); b.height = Math.ceil((H + 40) * r); const x = b.getContext('2d'); x.scale(r, r); paintBg(x, this.bg, W + 60, H + 40, this.L.ground + 20); x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = x.createPattern(paperTile(), 'repeat'); x.fillRect(0, 0, b.width, b.height); }
    this.shake = Math.max(0, this.shake - dt * 42); const sx = this.shake ? rnd(-1, 1) * this.shake : 0, sy = this.shake ? rnd(-1, 1) * this.shake : 0;
    c.setTransform(k, 0, 0, k, sx * k, sy * k); c.globalAlpha = 1; c.drawImage(this.bgc, -30 + Math.sin(this.t * .12) * 10, -20, W + 60, H + 40);
    if (!this.quiet) this.drawMotes(c, dt);
    if (this.dark > 0) { c.fillStyle = `rgba(6,2,18,${this.dark})`; c.fillRect(-40, -40, W + 80, H + 80); }
    if (this.prop) { const X = W * (this.L.port ? .74 : .4), z = (this.L.port ? 170 : 200) * Math.min(1, (this.L.ground - this.L.top) / 400); if (this.prop === 'feu') { const g = c.createRadialGradient(X, this.L.ground - 50, 10, X, this.L.ground - 50, 330); g.addColorStop(0, `rgba(255,180,80,${.42 + Math.sin(this.t * 9) * .05})`); g.addColorStop(1, 'rgba(255,150,60,0)'); c.fillStyle = g; c.fillRect(X - 340, this.L.ground - 390, 680, 560); } drawIcon(c, this.prop, X, this.L.ground - z * .44 + Math.sin(this.t * 2) * 3, z, { halo: '#f3e9d6', hw: 5 }); }
    if (this.cast && this.cast.length === 1 && Math.floor(this.t / 3.2) !== this.lastPose) { this.lastPose = Math.floor(this.t / 3.2); const P = ['garde', 'poing', 'cast', 'pied', 'gagne', 'taille', 'parle', 'saut']; if (this.t > 2) { const a = this.cast[0].actor; if (!a.q.length) a.act(P[this.lastPose % P.length], 10, { hold: .7 }); } }
    const us = [...(this.cast || this.u.values())].sort((a, b) => (a.front > 0) - (b.front > 0) || a.z - b.z); if (this.hot) { const h = this.u.get(this.hot); if (h) this.halo(c, h, '#ffe27a'); } if (this.hots) for (const id of this.hots) { const h = this.u.get(id); if (h) this.halo(c, h, 'rgba(255,255,255,.65)'); }
    for (const u of us) if (u.draw(c, this.t, dt) === false) this.u.delete(u.id);
    this.fx.update(dt); this.fx.draw(c); const q = this.arrow; if (q) { c.save(); c.lineCap = 'round'; const mx = q.x0 + (q.x1 - q.x0) * .15, my = q.y1 + (q.y0 - q.y1) * .1; for (let i = 0; i <= 15; i++) { const t = i / 15, a = (1 - t) ** 2, b = 2 * (1 - t) * t, d = t * t, x = a * q.x0 + b * mx + d * q.x1, y = a * q.y0 + b * my + d * q.y1; c.beginPath(); c.arc(x, y, 6 + t * 7, 0, TAU); c.fillStyle = q.hot ? '#ff5a4a' : '#ffe27a'; c.strokeStyle = INK; c.lineWidth = 5; c.stroke(); c.fill(); } c.restore(); } this.cost = this.cost * .95 + (performance.now() - t0) * .05;
  }
  halo(c, h, col) { c.save(); c.strokeStyle = col; c.lineWidth = 7; c.setLineDash([26, 16]); c.lineDashOffset = -this.t * 60; c.beginPath(); c.ellipse(h.x, (h.g || h.y) + 6, h.w * .62 * h.s + 14, 26 * h.s + 6, 0, 0, TAU); c.stroke(); c.restore(); }
  drawMotes(c, dt) {
    const { W, H } = this, G = this.L.ground; for (const m of this.motes) { m.r += dt * m.v; c.save();
      if (this.bg === 'ecole') { m.x += dt * .012 * m.v; m.y += dt * .02 * m.v; c.translate(m.x * W, m.y * G); c.rotate(m.r); c.globalAlpha = .55; c.fillStyle = '#f0b56a'; c.beginPath(); c.ellipse(0, 0, 7 * m.s, 3.4 * m.s * Math.abs(Math.cos(m.r)) + .5, 0, 0, TAU); c.fill(); }
      else if (this.bg === 'colore') { m.y -= dt * .025 * m.v; c.translate(m.x * W + Math.sin(m.r) * 20, m.y * G); c.globalAlpha = .6; c.fillStyle = ['#ff6f9c', '#fff', '#ffd23f', '#6fb7ff'][Math.floor(m.s * 7) % 4]; c.beginPath(); c.arc(0, 0, 4.5 * m.s, 0, TAU); c.fill(); }
      else { m.y -= dt * .035 * m.v; c.translate(m.x * W, m.y * G); c.rotate(m.r); c.globalAlpha = .7; c.fillStyle = m.s > 1 ? '#e8d9c0' : '#ff4768'; c.fillRect(-4 * m.s, -2.5 * m.s, 8 * m.s, 5 * m.s); }
      c.restore(); if (m.y > 1.02) m.y = -.02; if (m.y < -.04) m.y = 1; if (m.x > 1.03) m.x = -.03; }
  }
}
