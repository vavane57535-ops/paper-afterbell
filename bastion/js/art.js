// Vignettes : portraits, illustrations de cartes, têtes d'ennemis. Rendues une fois puis gardées.
import { POSES } from './rig.js';
import { drawHero, ART } from './heroes.js';
import { drawMonster } from './monsters.js';
import { drawIcon } from './icons.js';
import { CARDS, HEROES } from './cards.js';
import { ENEMIES } from './world.js';
const mem = new Map(), TAU = Math.PI * 2;
function make(key, w, h, fn) { let u = mem.get(key); if (u) return u; const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); u = c.toDataURL('image/webp', .86); mem.set(key, u); return u; }
export const hcol = h => HEROES[h] ? [HEROES[h].col, HEROES[h].col2] : h === 'neutre' ? ['#8d86a3', '#3b3552'] : ['#4a4458', '#1d1828'];
export const cvars = h => { const [a, b] = hcol(h); return `--c:${a};--c2:${b}`; };
export const avatar = (h, ex) => make('av' + h + (ex || ''), 144, 144, (c, w) => { const A = ART[h], [a, b] = hcol(h), g = c.createLinearGradient(0, 0, 0, w); g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g; c.fillRect(0, 0, w, w); const y = A.leg.l1 + A.leg.l2 + A.leg.foot + A.tor + 50; c.translate(w * .48, w * .56 + y * 1.02); c.scale(1.02, 1.02); drawHero(c, h, { ...POSES.idle, ...A.idle, lean: 0, head: 0 }, { t: 1, calm: 0, ex: ex || null }); });
export const foeImg = (k, as) => make('foe' + k + as, 300, 300, (c, w) => { const e = ENEMIES[k], s = Math.min(255 / e.w, 270 / e.ht, 1.6); c.translate(w * .5, w * .5 + (e.fly ? e.ht * .62 : e.ht * .5) * s + 4); c.scale(s, s); drawMonster(c, k, 1, { as }); });
export const cardArt = id => make('c' + id, 356, 218, (c, w, h) => {
  const d = CARDS[id], [a, b] = hcol(d.h), g = c.createLinearGradient(0, 0, w * .4, h); let s = 0; for (const x of id) s = (s * 31 + x.charCodeAt(0)) % 9973; const r = i => ((s * (i + 3) * 7919) % 1000) / 1000;
  g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = d.cine ? 'rgba(255,226,120,.42)' : 'rgba(255,255,255,.13)';
  if (d.t === 'A') { c.save(); c.translate(w * .55, h * .55); for (let i = 0; i < 18; i++) { const q = i * TAU / 18 + r(i) * .3, z = .03 + r(i + 4) * .08; c.beginPath(); c.moveTo(Math.cos(q) * 46, Math.sin(q) * 46); c.lineTo(Math.cos(q - z) * 330, Math.sin(q - z) * 330); c.lineTo(Math.cos(q + z) * 330, Math.sin(q + z) * 330); c.fill(); } c.restore(); }
  else if (d.t === 'P') for (let i = 5; i > 0; i--) { c.beginPath(); c.arc(w * .5, h * .56, i * 44, 0, TAU); c.fill(); }
  else for (let y = 0; y < 9; y++) for (let x = 0; x < 15; x++) { c.beginPath(); c.arc(x * 26 + (y % 2) * 13, y * 26, 2 + y * .95, 0, TAU); c.fill(); }
  const ic = d.ic || 'question'; if (ART[d.h] && d.pz) {
    const P = POSES[d.pz], A = ART[d.h], k = .72 + r(1) * .12, low = ['tete', 'ecrase', 'seme', 'saut', 'pied'].includes(d.pz) ? .62 : .74; drawIcon(c, ic, w * .8, h * (d.t === 'A' ? .42 : .46), 104, { halo: '#fff', hw: 5 }); c.save(); c.translate(w * .36, h * .5 + (A.leg.l1 + A.leg.l2 + A.leg.foot + A.tor * .62) * k * (low / .74) - (P.y || 0) * k * .6); c.scale(k, k); drawHero(c, d.h, P, { t: 1 + r(2) * 3, form: id.includes('instinct') ? 'instinct' : '', calm: 0 }); c.restore();
  } else drawIcon(c, ic, w * .5, h * .52, 158, { halo: d.t === 'X' ? '#e9d9c0' : '#fff', hw: 5 });
});
