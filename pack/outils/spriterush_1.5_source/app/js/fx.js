/* SpriteRush — procedural pixel effects (impacts, slashes, dust...) + per-actor effect definitions.
   World effects are drawn at "art pixel" resolution, then made crisp (alpha threshold,
   palette snap, ordered dithering for fades) and upscaled with nearest-neighbour. */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const FX = (SR.fx = {});

  FX.PALETTES = {
    feu: ['#ffffff', '#ffe14d', '#ff8a1f', '#d9361a'],
    electrique: ['#ffffff', '#a6f4ff', '#3fa9ff', '#2a4bd7'],
    blanc: ['#ffffff', '#eef3ff', '#b9c8ff', '#7d8fd9'],
    violet: ['#ffffff', '#f3b8ff', '#c25bff', '#6a2bd9'],
    rouge: ['#ffffff', '#ff9aa8', '#ff3355', '#a0102a'],
    vert: ['#ffffff', '#c8ffb0', '#5be35b', '#1f8f3a'],
    glace: ['#ffffff', '#d8fbff', '#86e3ff', '#3a8fd9'],
    ombre: ['#e6dcff', '#9a86d6', '#5a3f9e', '#2a1a4f'],
  };
  const PAL_OPTS = [
    ['feu', 'Feu'], ['electrique', 'Électrique'], ['blanc', 'Blanc'], ['violet', 'Violet'],
    ['rouge', 'Rouge'], ['vert', 'Vert'], ['glace', 'Glace'], ['ombre', 'Ombre'],
  ];
  const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

  /* ---------- drawing helpers (art-res) ---------- */
  function circle(c, x, y, r, col) {
    if (r <= 0.2) return;
    c.fillStyle = col;
    c.beginPath();
    c.arc(x, y, r, 0, Math.PI * 2);
    c.fill();
  }
  function ellipse(c, x, y, rx, ry, col, rot) {
    if (rx <= 0.2 || ry <= 0.2) return;
    c.fillStyle = col;
    c.beginPath();
    c.ellipse(x, y, rx, ry, rot || 0, 0, Math.PI * 2);
    c.fill();
  }
  function star(c, x, y, n, R, r, rot, jit, col) {
    c.fillStyle = col;
    c.beginPath();
    for (let i = 0; i < n * 2; i++) {
      const a = rot + (i / (n * 2)) * Math.PI * 2;
      const rr = i % 2 === 0 ? R * jit[i % jit.length] : r;
      const px = x + Math.cos(a) * rr, py = y + Math.sin(a) * rr;
      if (i === 0) c.moveTo(px, py);
      else c.lineTo(px, py);
    }
    c.closePath();
    c.fill();
  }
  function rect(c, x, y, w, h, col) {
    c.fillStyle = col;
    c.fillRect(Math.round(x), Math.round(y), Math.max(1, Math.round(w)), Math.max(1, Math.round(h)));
  }
  function erase(c, fn) {
    c.globalCompositeOperation = 'destination-out';
    fn();
    c.globalCompositeOperation = 'source-over';
  }
  const pal = (p) => FX.PALETTES[p.palette] || FX.PALETTES.feu;

  // Make an art-res canvas crisp: threshold alpha, optional palette snap, dithered opacity.
  FX.crisp = function (canvas, opacity, snapPal) {
    const c = canvas.getContext('2d', { willReadFrequently: true });
    const im = c.getImageData(0, 0, canvas.width, canvas.height);
    const d = im.data;
    const W = canvas.width;
    const palRgb = snapPal ? snapPal.map(U.hexToRgb) : null;
    const op = opacity == null ? 1 : opacity;
    for (let i = 0, p = 0; i < d.length; i += 4, p++) {
      if (d[i + 3] < 110) {
        d[i + 3] = 0;
        continue;
      }
      if (op < 1) {
        const x = p % W, y = (p / W) | 0;
        if ((BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16 > op) {
          d[i + 3] = 0;
          continue;
        }
      }
      d[i + 3] = 255;
      if (palRgb) {
        let best = 0, bd = 1e9;
        for (let k = 0; k < palRgb.length; k++) {
          const q = palRgb[k];
          const dd = (q[0] - d[i]) ** 2 + (q[1] - d[i + 1]) ** 2 + (q[2] - d[i + 2]) ** 2;
          if (dd < bd) { bd = dd; best = k; }
        }
        d[i] = palRgb[best][0];
        d[i + 1] = palRgb[best][1];
        d[i + 2] = palRgb[best][2];
      }
    }
    c.putImageData(im, 0, 0);
    return canvas;
  };

  const num = (label, def, min, max, step) => ({ t: 'num', label, def, min, max, step: step || 1 });
  const sel = (label, def, opts) => ({ t: 'sel', label, def, opts });
  const col = (label, def) => ({ t: 'color', label, def });
  const bool = (label, def) => ({ t: 'bool', label, def });
  const txt = (label, def) => ({ t: 'text', label, def });

  /* ---------- world effects ---------- */
  FX.types = {
    impactframe: {
      label: 'Image d’impact', cat: 'combat', space: 'world', dur: 2, special: true,
      hint: 'Une ou deux images où tout devient à plat (fond uni, persos en silhouette, traits qui jaillissent du coup) : le choc d’un coup très fort',
      params: { mode: sel('Couleurs', 'blanc', [['blanc', 'Fond blanc, silhouettes noires'], ['noir', 'Fond noir, silhouettes blanches'], ['rouge', 'Fond rouge'], ['bleu', 'Fond bleu']]), alternate: bool('Alterne à chaque image', true), rays: num('Traits', 26, 0, 80) },
      extent: () => 12,
      draw(c, R, p) {
        // (preview only: the real impact frame covers the whole picture)
        star(c, R, R, 8, R * 0.9, R * 0.3, 0, [1, 0.7, 0.9], '#000000');
        return { opacity: 1, pal: null };
      },
    },
    impact: {
      label: 'Impact', cat: 'combat', space: 'world', dur: 9,
      hint: 'Explosion lumineuse au point de contact',
      params: { size: num('Taille', 34, 8, 200), palette: sel('Couleurs', 'feu', PAL_OPTS), rays: num('Pointes', 9, 5, 16) },
      extent: (p) => p.size * 1.7 + 4,
      draw(c, R, p, k, dur, seed) {
        const P = pal(p);
        const rng = U.rng(seed);
        const n = p.rays | 0;
        const jit = [];
        for (let i = 0; i < n * 2; i++) jit.push(0.72 + rng() * 0.56);
        const rot = rng() * Math.PI * 2;
        const t = dur > 1 ? k / (dur - 1) : 1;
        if (k === 0) {
          circle(c, R, R, p.size * 0.42, P[0]);
          return { opacity: 1, pal: P };
        }
        const grow = Math.min(1, (k + 1) / 3);
        const Ro = p.size * (0.55 + 0.45 * grow) * (1 + 0.18 * t);
        star(c, R, R, n, Ro, Ro * 0.42, rot, jit, P[2]);
        star(c, R, R, n, Ro * 0.78, Ro * 0.34, rot + 0.15, jit, P[1]);
        circle(c, R, R, Ro * 0.38 * (1 - t * 0.5), P[0]);
        if (t > 0.5) erase(c, () => circle(c, R, R, Ro * (t - 0.42) * 1.25, '#000'));
        if (k >= 2) {
          for (let i = 0; i < 8; i++) {
            const a = rng() * Math.PI * 2;
            const dist = Ro * (0.7 + t * 0.9) * (0.6 + rng() * 0.5);
            const s = rng() < 0.4 ? 3 : 2;
            rect(c, R + Math.cos(a) * dist - s / 2, R + Math.sin(a) * dist - s / 2, s, s, rng() < 0.5 ? P[1] : P[2]);
          }
        }
        return { opacity: t < 0.45 ? 1 : 1 - (t - 0.45) / 0.55, pal: P };
      },
    },

    explosion: {
      label: 'Explosion', cat: 'combat', space: 'world', dur: 22,
      hint: 'Boule de feu puis fumée',
      params: { size: num('Taille', 40, 10, 240), palette: sel('Couleurs', 'feu', PAL_OPTS), smoke: col('Fumée', '#8f8aa3') },
      extent: (p) => p.size * 1.9 + 4,
      draw(c, R, p, k, dur, seed) {
        const P = pal(p);
        const rng = U.rng(seed);
        const t = dur > 1 ? k / (dur - 1) : 1;
        const s = p.size;
        const smoke = p.smoke || '#8f8aa3';
        const smokeDark = U.shade(smoke, -0.35);
        // smoke puffs (rise and spread)
        const nP = 9;
        for (let i = 0; i < nP; i++) {
          const a = (i / nP) * Math.PI * 2 + rng() * 0.6;
          const sp = 0.35 + rng() * 0.45;
          const appear = 0.18 + rng() * 0.12;
          if (t < appear) continue;
          const tt = (t - appear) / (1 - appear);
          const dist = s * sp * (0.4 + U.ease.out(tt) * 0.9);
          const x = R + Math.cos(a) * dist, y = R + Math.sin(a) * dist * 0.7 - s * 0.55 * tt;
          const rr = s * (0.22 + rng() * 0.16) * (0.7 + tt * 0.6) * (1 - Math.max(0, tt - 0.75) * 2.5);
          circle(c, x, y + 1, rr, smokeDark);
          circle(c, x - 1, y - 1, rr * 0.92, smoke);
        }
        // fireball
        if (t < 0.55) {
          const ft = t / 0.55;
          const rr = s * (0.35 + 0.65 * U.ease.out(Math.min(1, ft * 1.6))) * (1 - Math.max(0, ft - 0.6) * 1.4);
          const wob = [];
          for (let i = 0; i < 24; i++) wob.push(0.85 + rng() * 0.3);
          star(c, R, R, 12, rr, rr * 0.86, rng() * 6, wob, P[3]);
          circle(c, R, R, rr * 0.82, P[2]);
          circle(c, R + rr * 0.08, R - rr * 0.1, rr * 0.6, P[1]);
          if (ft < 0.5) circle(c, R, R - rr * 0.15, rr * 0.35 * (1 - ft), P[0]);
        }
        return { opacity: t < 0.6 ? 1 : 1 - (t - 0.6) / 0.4, pal: null };
      },
    },

    splash: {
      label: 'Éclat', cat: 'combat', space: 'world', dur: 10,
      hint: 'Éclats colorés projetés dans une direction',
      params: { size: num('Taille', 30, 8, 160), palette: sel('Couleurs', 'rouge', PAL_OPTS), dir: num('Direction (°)', 0, -180, 180), spread: num('Ouverture (°)', 110, 10, 360), count: num('Nombre', 10, 3, 30) },
      extent: (p) => p.size * 2 + 6,
      draw(c, R, p, k, dur, seed) {
        const P = pal(p);
        const rng = U.rng(seed);
        const t = dur > 1 ? k / (dur - 1) : 1;
        const dir = (p.dir * Math.PI) / 180, spread = (p.spread * Math.PI) / 180;
        if (k <= 1) circle(c, R, R, p.size * (k === 0 ? 0.32 : 0.22), P[0]);
        for (let i = 0; i < (p.count | 0); i++) {
          const a = dir + (rng() - 0.5) * spread;
          const speed = 0.55 + rng() * 0.7;
          const len = p.size * (0.22 + rng() * 0.3) * (1 - t * 0.6);
          const dist = p.size * speed * U.ease.out(Math.min(1, t * 1.3)) * 1.4;
          const x = R + Math.cos(a) * dist, y = R + Math.sin(a) * dist + p.size * 0.6 * t * t;
          const w = Math.max(1.2, 3.2 * (1 - t));
          c.fillStyle = i % 3 === 0 ? P[1] : P[2];
          c.beginPath();
          c.moveTo(x + Math.cos(a) * len * 0.5, y + Math.sin(a) * len * 0.5);
          c.lineTo(x + Math.cos(a + Math.PI / 2) * w, y + Math.sin(a + Math.PI / 2) * w);
          c.lineTo(x - Math.cos(a) * len * 0.5, y - Math.sin(a) * len * 0.5);
          c.lineTo(x - Math.cos(a + Math.PI / 2) * w, y - Math.sin(a + Math.PI / 2) * w);
          c.closePath();
          c.fill();
        }
        return { opacity: t < 0.5 ? 1 : 1 - (t - 0.5) / 0.5, pal: P };
      },
    },

    slash: {
      label: 'Slash', cat: 'combat', space: 'world', dur: 7,
      hint: "Arc tranchant (coup d'épée, griffe, coup de pied)",
      params: { size: num('Rayon', 30, 8, 200), angle: num('Angle (°)', -40, -180, 180), sweep: num('Ouverture (°)', 190, 30, 340), thickness: num('Épaisseur', 7, 2, 30), palette: sel('Couleurs', 'blanc', PAL_OPTS), flip: bool('Miroir', false) },
      extent: (p) => p.size + p.thickness + 4,
      draw(c, R, p, k, dur, seed) {
        const P = pal(p);
        const t = dur > 1 ? k / (dur - 1) : 1;
        const prog = k === 0 ? 0.5 : k === 1 ? 0.85 : 1;
        const thin = t < 0.3 ? 1 : 1 - (t - 0.3) / 0.75;
        const a0 = (p.angle * Math.PI) / 180;
        const sw = ((p.sweep * Math.PI) / 180) * prog;
        const r = p.size;
        const th = Math.max(1.5, p.thickness * thin);
        c.save();
        if (p.flip) {
          c.translate(2 * R, 0);
          c.scale(-1, 1);
        }
        const mid = a0 + sw / 2;
        const crescent = (outerR, thick, color) => {
          const off = thick * 0.75;
          c.fillStyle = color;
          c.beginPath();
          c.arc(R, R, outerR, a0, a0 + sw);
          c.arc(R - Math.cos(mid) * off, R - Math.sin(mid) * off, Math.max(1, outerR - thick * 0.35), a0 + sw, a0, true);
          c.closePath();
          c.fill();
        };
        crescent(r, th, P[2]);
        crescent(r - 1, th * 0.62, P[1]);
        crescent(r - 1.5, th * 0.32, P[0]);
        c.restore();
        return { opacity: t < 0.45 ? 1 : 1 - (t - 0.45) / 0.55, pal: P };
      },
    },

    dust: {
      label: 'Poussière', cat: 'sol', space: 'world', dur: 16,
      hint: 'Nuage de poussière au sol (départ, atterrissage, freinage)',
      params: { size: num('Taille', 14, 4, 100), dir: sel('Direction', '0', [['0', 'Des deux côtés'], ['1', 'Vers la droite'], ['-1', 'Vers la gauche']]), color: col('Couleur', '#d9d2c9'), count: num('Bouffées', 5, 1, 14) },
      extent: (p) => p.size * 2.8 + 6,
      draw(c, R, p, k, dur, seed) {
        const rng = U.rng(seed);
        const t = dur > 1 ? k / (dur - 1) : 1;
        const s = p.size;
        const dir = Number(p.dir) || 0;
        const base = p.color || '#d9d2c9';
        const dark = U.shade(base, -0.28);
        const hi = U.shade(base, 0.45);
        for (let i = 0; i < (p.count | 0); i++) {
          const side = dir === 0 ? (i % 2 ? 1 : -1) : dir;
          const reach = s * (0.3 + rng() * 1.6);
          const rise = s * (0.15 + rng() * 0.55);
          const x = R + side * (s * 0.15 + reach * U.ease.out(t));
          const y = R - s * 0.35 - rise * t;
          const r0 = s * (0.3 + rng() * 0.25);
          const rr = r0 * (0.55 + 0.75 * Math.sin(Math.min(1, t * 1.4) * Math.PI * 0.5)) * (t > 0.7 ? 1 - (t - 0.7) / 0.3 * 0.6 : 1);
          circle(c, x, y + rr * 0.25, rr, dark);
          circle(c, x - rr * 0.12, y - rr * 0.05, rr * 0.88, base);
          circle(c, x - rr * 0.3, y - rr * 0.3, rr * 0.38, hi);
        }
        return { opacity: t < 0.4 ? 1 : 1 - (t - 0.4) / 0.6, pal: null };
      },
    },

    shockwave: {
      label: 'Onde de choc', cat: 'sol', space: 'world', dur: 10,
      hint: 'Anneau qui s’élargit',
      params: { size: num('Taille', 48, 8, 260), flat: num('Aplatissement', 0.35, 0.1, 1, 0.05), color: col('Couleur', '#ffffff'), thickness: num('Épaisseur', 3, 1, 16) },
      extent: (p) => p.size * 1.15 + 4,
      draw(c, R, p, k, dur) {
        const t = dur > 1 ? k / (dur - 1) : 1;
        const rad = p.size * (0.15 + 0.85 * U.ease.out(t));
        const th = Math.max(1, p.thickness * (1 - t * 0.5));
        ellipse(c, R, R, rad, rad * p.flat, p.color);
        erase(c, () => ellipse(c, R, R, Math.max(0.1, rad - th), Math.max(0.1, rad * p.flat - th * Math.max(0.6, p.flat)), '#000'));
        return { opacity: 1 - t, pal: null };
      },
    },

    sparks: {
      label: 'Étincelles', cat: 'combat', space: 'world', dur: 12,
      hint: 'Particules qui jaillissent',
      params: { size: num('Portée', 30, 6, 200), count: num('Nombre', 14, 3, 60), color: col('Couleur', '#fff27a'), gravity: num('Gravité', 0.6, 0, 3, 0.1) },
      extent: (p) => p.size * 1.8 + 6,
      draw(c, R, p, k, dur, seed) {
        const rng = U.rng(seed);
        const t = dur > 1 ? k / (dur - 1) : 1;
        for (let i = 0; i < (p.count | 0); i++) {
          const a = rng() * Math.PI * 2;
          const v = p.size * (0.4 + rng() * 0.8);
          const dist = v * U.ease.out(t);
          const x = R + Math.cos(a) * dist, y = R + Math.sin(a) * dist + p.gravity * p.size * 0.5 * t * t;
          const tail = Math.max(1, 5 * (1 - t));
          c.strokeStyle = rng() < 0.3 ? '#ffffff' : p.color;
          c.lineWidth = 1.6;
          c.beginPath();
          c.moveTo(x, y);
          c.lineTo(x - Math.cos(a) * tail, y - Math.sin(a) * tail);
          c.stroke();
        }
        return { opacity: 1 - t * t, pal: null };
      },
    },

    /* ---------- screen effects ---------- */
    speedlines: {
      noPos: true,
      label: 'Lignes de vitesse', cat: 'ecran', space: 'screen', dur: 18,
      hint: 'Traits de vitesse plein écran (horizontaux ou concentriques)',
      params: { mode: sel('Style', 'h', [['h', 'Horizontales'], ['radial', 'Concentriques (focus)'], ['v', 'Verticales']]), density: num('Densité', 18, 4, 80), color: col('Couleur', '#ffffff'), opacity: num('Opacité', 1, 0.1, 1, 0.05), dir: sel('Sens', '-1', [['-1', 'Vers la gauche / le haut'], ['1', 'Vers la droite / le bas']]) },
      drawScreen(c, W, H, p, k, dur, seed) {
        const rng = U.rng(seed);
        const n = p.density | 0;
        const dir = Number(p.dir) || -1;
        c.fillStyle = p.color;
        if (p.mode === 'radial') {
          const r2 = U.rng(seed + Math.floor(k / 2) * 7919);
          const cx = W / 2, cy = H / 2;
          const Rmax = Math.hypot(W, H) / 2 + 4;
          for (let i = 0; i < n * 2; i++) {
            const a = r2() * Math.PI * 2;
            const inner = Math.min(W, H) * (0.3 + r2() * 0.22);
            const wd = 0.012 + r2() * 0.02;
            c.beginPath();
            c.moveTo(cx + Math.cos(a) * inner, cy + Math.sin(a) * inner);
            c.lineTo(cx + Math.cos(a - wd) * Rmax, cy + Math.sin(a - wd) * Rmax);
            c.lineTo(cx + Math.cos(a + wd) * Rmax, cy + Math.sin(a + wd) * Rmax);
            c.closePath();
            c.fill();
          }
        } else {
          const horiz = p.mode !== 'v';
          const L = horiz ? W : H, M = horiz ? H : W;
          for (let i = 0; i < n; i++) {
            const pos = Math.floor(rng() * M);
            const len = L * (0.15 + rng() * 0.45);
            const spd = L * (0.06 + rng() * 0.08);
            const th = rng() < 0.25 ? 2 : 1;
            let x = (rng() * (L + len) + k * spd * -dir) % (L + len);
            if (x < 0) x += L + len;
            x = dir < 0 ? L - x : x - len;
            if (horiz) c.fillRect(Math.round(x), pos, Math.round(len), th);
            else c.fillRect(pos, Math.round(x), th, Math.round(len));
          }
        }
        const t = dur > 1 ? k / (dur - 1) : 1;
        const fade = t < 0.15 ? t / 0.15 : t > 0.8 ? 1 - (t - 0.8) / 0.2 : 1;
        return { opacity: p.opacity * fade };
      },
    },

    flash: {
      noPos: true,
      label: 'Flash écran', cat: 'ecran', space: 'screen', dur: 5,
      hint: 'Tout l’écran devient blanc (ou couleur) puis s’efface',
      params: { color: col('Couleur', '#ffffff'), opacity: num('Intensité', 1, 0.1, 1, 0.05), dither: bool('Fondu tramé (rétro)', false) },
      direct(ctx, OW, OH, p, k, dur) {
        const t = dur > 1 ? k / (dur - 1) : 1;
        const a = p.opacity * (1 - t);
        if (a <= 0.01) return;
        ctx.save();
        ctx.globalAlpha = a;
        ctx.fillStyle = p.color;
        ctx.fillRect(0, 0, OW, OH);
        ctx.restore();
      },
    },

    fade: {
      noPos: true,
      label: 'Fondu', cat: 'ecran', space: 'screen', dur: 15,
      hint: 'Fondu au noir (ou couleur), en entrée ou en sortie',
      params: { mode: sel('Type', 'out', [['out', 'Vers la couleur (sortie)'], ['in', 'Depuis la couleur (entrée)']]), color: col('Couleur', '#000000') },
      direct(ctx, OW, OH, p, k, dur) {
        const t = (k + 1) / dur;
        const a = p.mode === 'in' ? 1 - t : t;
        if (a <= 0.003) return;
        ctx.save();
        ctx.globalAlpha = U.clamp(a, 0, 1);
        ctx.fillStyle = p.color;
        ctx.fillRect(0, 0, OW, OH);
        ctx.restore();
      },
      holdAfter: true,
    },

    tint: {
      noPos: true,
      label: 'Teinte écran', cat: 'ecran', space: 'screen', dur: 30,
      hint: 'Voile de couleur (ambiance, moment dramatique)',
      params: { color: col('Couleur', '#ff2a4d'), opacity: num('Intensité', 0.3, 0.05, 1, 0.05) },
      direct(ctx, OW, OH, p, k, dur) {
        const ramp = Math.min(1, (k + 1) / 4, (dur - k) / 4);
        ctx.save();
        ctx.globalAlpha = p.opacity * ramp;
        ctx.fillStyle = p.color;
        ctx.fillRect(0, 0, OW, OH);
        ctx.restore();
      },
    },

    letterbox: {
      noPos: true,
      label: 'Bandes cinéma', cat: 'ecran', space: 'screen', dur: 60,
      hint: 'Bandes noires en haut et en bas',
      params: { size: num('Hauteur', 26, 4, 120), color: col('Couleur', '#000000') },
      direct(ctx, OW, OH, p, k, dur, S) {
        const ramp = Math.min(1, (k + 1) / 8, (dur - k) / 8);
        const h = Math.round(p.size * ramp) * S;
        if (h <= 0) return;
        ctx.fillStyle = p.color;
        ctx.fillRect(0, 0, OW, h);
        ctx.fillRect(0, OH - h, OW, h);
      },
    },

    text: {
      label: 'Texte', cat: 'ecran', space: 'screen', dur: 60,
      hint: 'Titre, dialogue ou onomatopée (police pixel)',
      params: { text: txt('Texte', 'BAM !'), size: num('Taille', 16, 6, 96), color: col('Couleur', '#ffffff'), outline: col('Contour', '#1c1930'), box: bool('Boîte de dialogue', false), typewriter: num('Machine à écrire (lettres/s)', 0, 0, 120), pop: bool('Apparition « pop »', true) },
      drawScreen(c, W, H, p, k, dur, seed, fx, fps) {
        let s = String(p.text || '');
        if (p.typewriter > 0) s = s.slice(0, Math.floor((k / fps) * p.typewriter) + 1);
        if (!s) return { opacity: 1 };
        let size = p.size;
        if (p.pop && k < 4) size = Math.round(size * [1.6, 1.3, 1.1, 1][k]);
        c.font = `${size}px "Pixelify Sans", monospace`;
        c.textBaseline = 'middle';
        c.textAlign = 'center';
        const lines = s.split('\n');
        const lh = Math.round(size * 1.15);
        const x = Math.round(fx.x), y0 = Math.round(fx.y - ((lines.length - 1) * lh) / 2);
        if (p.box) {
          const wMax = Math.max(...lines.map((l) => c.measureText(l).width));
          const bw = Math.round(wMax + 16), bh = Math.round(lines.length * lh + 10);
          const bx = Math.round(x - bw / 2), by = Math.round(y0 - lh / 2 - 5);
          c.fillStyle = p.outline;
          c.fillRect(bx - 2, by - 2, bw + 4, bh + 4);
          c.fillStyle = '#f4f0ff';
          c.fillRect(bx - 1, by - 1, bw + 2, bh + 2);
          c.fillStyle = '#26203f';
          c.fillRect(bx, by, bw, bh);
        }
        lines.forEach((l, i) => {
          const y = y0 + i * lh;
          if (!p.box) {
            c.fillStyle = p.outline;
            for (const [ox, oy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, 1], [-1, 1], [1, -1], [0, 2], [1, 2], [-1, 2]]) c.fillText(l, x + ox, y + oy);
          }
          c.fillStyle = p.color;
          c.fillText(l, x, y);
        });
        const t = dur > 1 ? k / (dur - 1) : 1;
        return { opacity: t > 0.85 ? 1 - (t - 0.85) / 0.15 : 1, threshold: true };
      },
    },

    /* ---------- timing / camera effects (no picture) ---------- */
    shake: {
      label: 'Tremblement', cat: 'temps', space: 'none', dur: 10,
      hint: 'Secoue la caméra (impact lourd, explosion)',
      params: { intensity: num('Force (px)', 4, 1, 40), axis: sel('Axe', 'xy', [['xy', 'Toutes directions'], ['x', 'Horizontal'], ['y', 'Vertical']]), decay: bool('Diminue avec le temps', true) },
    },
    hitstop: {
      label: 'Arrêt sur coup', cat: 'temps', space: 'none', dur: 5,
      hint: 'Fige les persos quelques images au moment du coup (hit-stop)',
      params: {},
    },
  };

  FX.cats = [
    ['combat', 'Combat'],
    ['sol', 'Sol'],
    ['ecran', 'Écran'],
    ['temps', 'Temps & caméra'],
  ];

  /* ---------- per-actor effects ---------- */
  FX.actorTypes = {
    afterimage: {
      label: 'Traînée (afterimages)', dur: 10, hint: 'Copies fantômes derrière le perso pendant un mouvement rapide',
      params: { count: num('Copies', 4, 1, 12), gap: num('Écart (images)', 1, 1, 8), mode: sel('Style', 'color', [['color', 'Couleur unie'], ['ghost', 'Fantôme (transparent)'], ['rgb', 'Arc-en-ciel RVB']]), color: col('Couleur', '#4cc2ff'), opacity: num('Opacité', 0.65, 0.1, 1, 0.05) },
    },
    flash: {
      noPos: true,
      label: 'Flash (touché)', dur: 3, hint: 'Le perso devient une silhouette blanche (ou couleur)',
      params: { color: col('Couleur', '#ffffff'), blink: bool('Clignote', false) },
    },
    shake: {
      label: 'Tremble', dur: 6, hint: 'Le perso vibre (quand il encaisse un coup)',
      params: { intensity: num('Force (px)', 2, 1, 12) },
    },
    blink: {
      label: 'Clignotement', dur: 30, hint: 'Disparaît/réapparaît (invincibilité, téléportation)',
      params: { interval: num('Rythme (images)', 2, 1, 10) },
    },
    tint: {
      noPos: true,
      label: 'Teinte', dur: 20, hint: 'Colore le perso (rage, poison, pouvoir)',
      params: { color: col('Couleur', '#ff3355'), amount: num('Intensité', 0.5, 0.05, 1, 0.05) },
    },
    aura: {
      label: 'Aura', dur: 40, hint: 'Contour lumineux qui scintille autour du perso',
      params: { color: col('Couleur', '#ffd23f'), size: num('Épaisseur', 2, 1, 6), flicker: bool('Scintille', true) },
    },
  };

  FX.defaults = function (schema) {
    const p = {};
    for (const k in schema) p[k] = schema[k].def;
    return p;
  };
  FX.paramsFor = (type) => (FX.types[type] ? FX.types[type].params : FX.actorTypes[type] ? FX.actorTypes[type].params : {});

  /* ---------- rendering helpers used by render.js ---------- */
  const pool = new Map();
  function scratch(w, h, key) {
    const k = key + ':' + w + 'x' + h;
    let c = pool.get(k);
    if (!c) {
      c = U.canvas(w, h);
      pool.set(k, c);
      if (pool.size > 64) pool.delete(pool.keys().next().value);
    }
    const ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.clearRect(0, 0, w, h);
    ctx.imageSmoothingEnabled = false;
    return c;
  }

  // Render a world effect at local frame k -> {canvas, ox, oy} (anchor offset), or null.
  FX.renderWorld = function (fx, k) {
    const def = FX.types[fx.type];
    if (!def || def.space !== 'world') return null;
    const p = Object.assign(FX.defaults(def.params), fx.p || {});
    const R = Math.ceil(def.extent(p));
    const c = scratch(R * 2, R * 2, 'w' + fx.type);
    const ctx = c.getContext('2d');
    const seed = U.hash(fx.id || 'fx', fx.seed || 0);
    const res = def.draw(ctx, R, p, k, fx.dur, seed) || {};
    FX.crisp(c, res.opacity, res.pal);
    return { canvas: c, ox: R, oy: R };
  };

  // Render a screen effect (art-res) -> canvas of W x H, or null if drawn directly.
  FX.renderScreen = function (fx, k, W, H, fps) {
    const def = FX.types[fx.type];
    if (!def || !def.drawScreen) return null;
    const p = Object.assign(FX.defaults(def.params), fx.p || {});
    const c = scratch(W, H, 's' + fx.type);
    const ctx = c.getContext('2d');
    const seed = U.hash(fx.id || 'fx', fx.seed || 0);
    const res = def.drawScreen(ctx, W, H, p, k, fx.dur, seed, fx, fps) || {};
    FX.crisp(c, res.opacity, null);
    return c;
  };

  // Thumbnail for the effect palette (rendered once, then copied: the palette is rebuilt often).
  const thumbCache = new Map();
  FX.thumb = function (type, size) {
    size = size || 44;
    const key = type + ':' + size;
    if (!thumbCache.has(key)) {
      const c = FX.renderThumb(type, size);
      // the text thumbnail needs the pixel font: only cache it once the font is ready
      let fontOk = true;
      try {
        fontOk = type !== 'text' || document.fonts.check('16px "Pixelify Sans"');
      } catch (e) {}
      if (!fontOk) return c;
      thumbCache.set(key, c);
    }
    const out = U.canvas(size, size);
    U.ctx2d(out).drawImage(thumbCache.get(key), 0, 0);
    return out;
  };
  FX.renderThumb = function (type, size) {
    const out = U.canvas(size, size);
    const o = U.ctx2d(out);
    const def = FX.types[type];
    if (!def) return out;
    const dur = def.dur;
    const k = Math.max(0, Math.round(dur * 0.3));
    if (def.space === 'world') {
      const p = FX.defaults(def.params);
      const scaleP = { size: 13, };
      const fx = { id: 'thumb' + type, type, dur, p: Object.assign({}, p, scaleP, type === 'shockwave' ? { size: 18 } : {}, type === 'dust' ? { size: 6 } : {}, type === 'slash' ? { size: 14, thickness: 5 } : {}) };
      const r = FX.renderWorld(fx, k);
      const s = Math.max(1, Math.floor(size / Math.max(r.canvas.width, r.canvas.height) * 1.6));
      const w = r.canvas.width * s, h = r.canvas.height * s;
      o.drawImage(r.canvas, Math.round(size / 2 - r.ox * s), Math.round(size / 2 - r.oy * s + (type === 'dust' ? size * 0.25 : 0)), w, h);
    } else {
      o.fillStyle = '#2b2648';
      o.fillRect(0, 0, size, size);
      o.fillStyle = { flash: '#ffffff', fade: '#000000', tint: '#ff2a4d', letterbox: '#000000' }[type] || '#ffffff';
      if (type === 'flash') o.fillRect(6, 6, size - 12, size - 12);
      else if (type === 'fade') {
        for (let i = 0; i < 6; i++) {
          o.globalAlpha = (i + 1) / 6;
          o.fillRect(6 + i * ((size - 12) / 6), 6, (size - 12) / 6 + 1, size - 12);
        }
        o.globalAlpha = 1;
      } else if (type === 'tint') {
        o.globalAlpha = 0.6;
        o.fillRect(6, 6, size - 12, size - 12);
        o.globalAlpha = 1;
      } else if (type === 'letterbox') {
        o.fillRect(4, 8, size - 8, 7);
        o.fillRect(4, size - 15, size - 8, 7);
      } else if (type === 'speedlines') {
        o.fillStyle = '#ffffff';
        const r = U.rng(3);
        for (let i = 0; i < 9; i++) o.fillRect(Math.floor(r() * 18), 6 + i * 4, 14 + Math.floor(r() * 18), 1);
      } else if (type === 'text') {
        o.font = '18px "Pixelify Sans", monospace';
        o.textAlign = 'center';
        o.textBaseline = 'middle';
        o.fillStyle = '#ffd23f';
        o.fillText('Aa', size / 2, size / 2 + 1);
      } else if (type === 'shake') {
        o.strokeStyle = '#ffd23f';
        o.lineWidth = 2;
        o.strokeRect(9, 12, size - 22, size - 24);
        o.globalAlpha = 0.45;
        o.strokeRect(13, 10, size - 22, size - 24);
        o.globalAlpha = 1;
      } else if (type === 'hitstop') {
        o.fillStyle = '#ffd23f';
        o.fillRect(13, 11, 6, size - 22);
        o.fillRect(size - 19, 11, 6, size - 22);
      }
    }
    return out;
  };
})();
