// Vignettes : portraits, illustrations de cartes, têtes d'ennemis. Rendues une fois puis gardées.
import { POSES, SEQ, INK, gfx } from './rig.js';
import { drawHero, ART } from './heroes.js';
import { BEST, TAILLE, drawFoe, estMarionnette, artDe } from './bestiaire.js';
import { drawIcon } from './icons.js';
import { CARDS, HEROES } from './cards.js';
const mem = new Map(), TAU = Math.PI * 2;
function make(key, w, h, fn) { let u = mem.get(key); if (u) return u; const c = document.createElement('canvas'); c.width = w; c.height = h; const g = gfx.shade; gfx.shade = true; try { fn(c.getContext('2d'), w, h); } catch (e) { console.error('vignette', key, e); } gfx.shade = g; u = c.toDataURL('image/webp', .86); mem.set(key, u); return u; }
export const hcol = h => HEROES[h] ? [HEROES[h].col, HEROES[h].col2] : h === 'neutre' ? ['#8d86a3', '#3b3552'] : ['#4a4458', '#1d1828'];
export const cvars = h => { const [a, b] = hcol(h); return `--c:${a};--c2:${b}`; };
const fond = (c, w, h, a, b) => { const g = c.createLinearGradient(0, 0, w * .4, h); g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g; c.fillRect(0, 0, w, h); };
export const avatar = (h, ex) => make('av' + h + (ex || ''), 144, 144, (c, w) => { const A = ART[h], [a, b] = hcol(h); fond(c, w * .01, w, a, b); c.fillRect(0, 0, w, w); const y = A.leg.l1 + A.leg.l2 + A.leg.foot + A.tor + 50; c.translate(w * .48, w * .56 + y * 1.02); c.scale(1.02, 1.02); drawHero(c, h, { ...POSES.idle, ...A.idle, lean: 0, head: 0 }, { t: 1, calm: 0, ex: ex || null }); });
export const foeImg = (k, m) => { const id = BEST[k] ? k : m || k; return make('foe' + id, 300, 300, (c, w) => { const T = TAILLE[id] || [170, 300], s = Math.min(255 / T[0], 262 / T[1], 1.5); c.translate(w * .5, w * .5 + (T[3] ? T[1] * .62 : T[1] * .5) * s + 4); c.scale(s, s); drawFoe(c, id, 1, {}); }); };
const CADRE = { alice: [.92, .6], alice2: [.8, .58], yiero: [.8, .52], elly: [.82, .7], pique: [.62, .5], pique4: [.62, .5], loup: [.62, .62], jugement: [.85, .62], voltage: [.9, .72], fen: [.95, .64], werewolf: [.8, .66] };
export const tete = id => make('tete' + id, 120, 120, (c, w) => { const T = TAILLE[id] || [170, 300]; fond(c, w, w, '#fff6e2', '#d8c8a6'); const [K, Y] = CADRE[id] || [Math.min(1.1, 105 / T[0] * 1.3), .74], s = K; c.translate(w * .5, w * .5 + T[1] * Y * s); c.scale(s, s); drawFoe(c, id, 1, { dir: 1 }); });
// la pose forte d'un geste : celle de l'impact
const forte = g => { const s = SEQ[g] || SEQ.main, k = s.find(q => q.t) || s[0]; return POSES[k.p] || POSES.idle; };
const LAMB = { G: (c, w, h) => { c.lineWidth = 9; for (let i = 0; i < 6; i++) { c.beginPath(); c.ellipse(w * .82, h * .5, 40 + i * 44, 60 + i * 52, 0, 0, TAU); c.stroke(); } }, I: (c, w, h) => { c.lineWidth = 2; for (let i = 0; i < 20; i++) { c.beginPath(); c.moveTo(i * 24, 0); c.lineTo(i * 24, h); c.moveTo(0, i * 24); c.lineTo(w, i * 24); c.stroke(); } c.lineWidth = 6; c.setLineDash([16, 12]); c.beginPath(); c.moveTo(0, h * .82); c.lineTo(w, h * .82); c.stroke(); c.setLineDash([]); }, N: (c, w, h, r) => { c.font = '700 17px monospace'; for (let y = 0; y < 11; y++) { let s = ''; for (let x = 0; x < 34; x++) s += r(x * 7 + y * 31) > .5 ? '1' : '0'; c.fillText(s, 4 - y * 5, 20 + y * 21); } }, V: (c, w, h) => { for (let i = 0; i < 9; i++) { c.beginPath(); c.ellipse(i * 48, h * (.9 + (i % 2) * .04), 40, 13, 0, 0, TAU); c.fill(); } c.beginPath(); c.arc(w * .82, h * .22, 60, 0, TAU); c.fill(); } };
export const cardArt = id => make('c' + id, 356, 218, (c, w, h) => {
  const d = CARDS[id], ombre = !!d.recto, [a, b] = ombre ? ['#ff5a9c', '#1c0f1e'] : hcol(d.h); let s = 0; for (const x of id) s = (s * 31 + x.charCodeAt(0)) % 9973; const r = i => ((s * (i + 3) * 7919) % 1000) / 1000;
  fond(c, w, h, a, b); c.fillStyle = c.strokeStyle = d.cine ? 'rgba(255,226,120,.42)' : 'rgba(255,255,255,.14)';
  if (LAMB[d.t]) LAMB[d.t](c, w, h, r);
  else if (d.h === 'silva' && d.t !== 'P') { for (let i = 0; i < 46; i++) { c.globalAlpha = .3 + r(i) * .7; c.beginPath(); c.arc(r(i + 9) * w, r(i + 60) * h, 1.5 + r(i + 2) * 3, 0, TAU); c.fill(); } c.globalAlpha = 1; c.beginPath(); c.arc(w * .15, h * .2, 34, 0, TAU); c.fill(); }
  else if (d.t === 'A') { c.save(); c.translate(w * .55, h * .55); for (let i = 0; i < 18; i++) { const q = i * TAU / 18 + r(i) * .3, z = .03 + r(i + 4) * .08; c.beginPath(); c.moveTo(Math.cos(q) * 46, Math.sin(q) * 46); c.lineTo(Math.cos(q - z) * 330, Math.sin(q - z) * 330); c.lineTo(Math.cos(q + z) * 330, Math.sin(q + z) * 330); c.fill(); } c.restore(); }
  else if (d.t === 'P') for (let i = 5; i > 0; i--) { c.beginPath(); c.arc(w * .5, h * .56, i * 44, 0, TAU); c.fill(); }
  else for (let y = 0; y < 9; y++) for (let x = 0; x < 15; x++) { c.beginPath(); c.arc(x * 26 + (y % 2) * 13, y * 26, 2 + y * .95, 0, TAU); c.fill(); }
  c.fillStyle = 'rgba(10,4,26,.3)'; c.beginPath(); c.moveTo(0, h); c.lineTo(0, h * .86); for (let i = 0; i <= 12; i++) c.lineTo(w * i / 12, h * (.84 + (i % 2 ? .05 : 0) + r(i) * .03)); c.lineTo(w, h); c.fill();
  const ic = d.ic || 'poing', pz = d.pz || ART[d.h] && ({ N: ['cast2', 'cast', 'main', 'parle', 'penche'][Math.floor(r(5) * 5)], P: ['gagne', 'cast2', 'charge'][Math.floor(r(5) * 3)], A: 'poing2', S: 'main' }[d.t] || 'main'); if (ART[d.h] && !BEST[pz]) {
    const P = forte(pz), A = ombre ? artDe('shoda') : ART[d.h], k = .72 + r(1) * .12, bas = Math.max(0, (P.y || 0)), plie = ['abat', 'saut', 'genou', 'assis', 'fonce', 'glisse'].includes(pz) ? .83 : 1, dx = ['glisse', 'drop', 'penche', 'fonce'].includes(pz) ? .47 : .38; drawIcon(c, ic, w * .8, h * (d.t === 'A' ? .42 : .46), 104, { halo: '#fff', hw: 5 }); c.save(); c.translate(w * dx, h * .5 + (A.leg.l1 + A.leg.l2 + (A.leg.foot || 20) + A.tor * .62) * k * plie - bas * k * .6); c.scale(k, k);
    if (ombre) drawFoe(c, 'shoda', 1 + r(2) * 3, { dir: 1, pose: P, calm: 0 }); else drawHero(c, d.h, P, { t: 1 + r(2) * 3, calm: 0 }); c.restore();
  } else if (d.pz && BEST[d.pz]) { c.translate(w * .5, h * 1.05); drawFoe(c, d.pz, 1, {}); } else drawIcon(c, ic, w * .5, h * .5, 150, { halo: d.t === 'X' ? '#e9d9c0' : '#fff', hw: 5 });
});
