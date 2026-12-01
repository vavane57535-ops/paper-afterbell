/* SpriteRush — automatic sprite sheet slicing + frame alignment.
   Pure pixel algorithms (work on {data,width,height}); extraction helpers build canvases. */
(function (root) {
  'use strict';
  const S = {};

  const rgbAt = (d, i) => (d[i] << 16) | (d[i + 1] << 8) | d[i + 2];

  /* ---------- background detection ---------- */
  S.detectBackground = function (img) {
    const { data: d, width: W, height: H } = img;
    const N = W * H;
    // Border rings (depth 0..2)
    const border = new Map();
    let bTotal = 0;
    let bTransp = 0;
    const visit = (x, y) => {
      const i = (y * W + x) * 4;
      bTotal++;
      if (d[i + 3] < 16) {
        bTransp++;
        return;
      }
      const c = rgbAt(d, i);
      border.set(c, (border.get(c) || 0) + 1);
    };
    for (let k = 0; k < 3; k++) {
      if (k >= W - k || k >= H - k) break;
      for (let x = k; x < W - k; x++) {
        visit(x, k);
        if (H - 1 - k !== k) visit(x, H - 1 - k);
      }
      for (let y = k + 1; y < H - 1 - k; y++) {
        visit(k, y);
        if (W - 1 - k !== k) visit(W - 1 - k, y);
      }
    }
    // Global histogram (sampled for big images) + transparency + unique colors
    const stride = N > 4e6 ? 7 : N > 1e6 ? 3 : 1;
    const glob = new Map();
    let transp = 0;
    let samples = 0;
    for (let p = 0; p < N; p += stride) {
      const i = p * 4;
      samples++;
      if (d[i + 3] < 16) {
        transp++;
        continue;
      }
      const c = rgbAt(d, i);
      glob.set(c, (glob.get(c) || 0) + 1);
    }
    const res = { transparent: transp / samples > 0.05 || bTransp / Math.max(1, bTotal) > 0.3, colors: [], tolerance: 0, unique: glob.size };
    // Candidate: frequent on the border AND frequent globally
    let best = null;
    let bestScore = 0;
    for (const [c, n] of border) {
      const share = n / bTotal;
      if (share < 0.08) continue;
      const g = (glob.get(c) || 0) / samples;
      const score = share * 0.5 + g;
      if (score > bestScore) {
        best = c;
        bestScore = score;
      }
    }
    if (best === null && !res.transparent) {
      // fallback: most frequent color overall
      for (const [c, n] of glob)
        if (n > bestScore) {
          best = c;
          bestScore = n;
        }
    }
    if (best !== null) {
      const g = (glob.get(best) || 0) / samples;
      // When the sheet is transparent, only add a colour bg if it is substantial.
      if (!res.transparent || g > 0.15) res.colors.push(best);
    }
    res.tolerance = glob.size > 3000 ? 28 : 0; // JPEG-like sheets need tolerance
    return res;
  };

  /* ---------- masks ---------- */
  function buildFg(img, bgList, tol, erase, useAlpha, out) {
    const { data: d, width: W, height: H } = img;
    const N = W * H;
    const fg = out || new Uint8Array(N);
    const set = new Set(bgList);
    const rgbs = bgList.map((c) => [(c >> 16) & 255, (c >> 8) & 255, c & 255]);
    const exact = tol <= 0;
    for (let p = 0, i = 0; p < N; p++, i += 4) {
      if ((useAlpha && d[i + 3] < 16) || (erase && erase[p])) {
        fg[p] = 0;
        continue;
      }
      if (exact) {
        fg[p] = set.has((d[i] << 16) | (d[i + 1] << 8) | d[i + 2]) ? 0 : 1;
      } else {
        let isBg = 0;
        const r = d[i], g = d[i + 1], b = d[i + 2];
        for (let k = 0; k < rgbs.length; k++) {
          const c = rgbs[k];
          if (Math.abs(r - c[0]) <= tol && Math.abs(g - c[1]) <= tol && Math.abs(b - c[2]) <= tol) {
            isBg = 1;
            break;
          }
        }
        fg[p] = isBg ? 0 : 1;
      }
    }
    return fg;
  }

  function dilate(mask, W, H, r) {
    if (r <= 0) return mask;
    const tmp = new Uint8Array(W * H);
    const out = new Uint8Array(W * H);
    // horizontal
    for (let y = 0; y < H; y++) {
      const row = y * W;
      let run = -1e9; // last index of a set pixel
      for (let x = 0; x < W; x++) {
        if (mask[row + x]) run = x;
        if (x - run <= r) tmp[row + x] = 1;
      }
      run = 1e9;
      for (let x = W - 1; x >= 0; x--) {
        if (mask[row + x]) run = x;
        if (run - x <= r) tmp[row + x] = 1;
      }
    }
    // vertical
    for (let x = 0; x < W; x++) {
      let run = -1e9;
      for (let y = 0; y < H; y++) {
        if (tmp[y * W + x]) run = y;
        if (y - run <= r) out[y * W + x] = 1;
      }
      run = 1e9;
      for (let y = H - 1; y >= 0; y--) {
        if (tmp[y * W + x]) run = y;
        if (run - y <= r) out[y * W + x] = 1;
      }
    }
    return out;
  }

  // Connected components by flood fill. Returns count; lab gets 1..count.
  function label(mask, W, H, lab, conn8) {
    lab.fill(0);
    let n = 0;
    let stack = new Int32Array(Math.min(W * H, 1 << 20) + 16);
    let sp = 0;
    const push = (p) => {
      if (sp >= stack.length) {
        const ns = new Int32Array(stack.length * 2);
        ns.set(stack);
        stack = ns;
      }
      stack[sp++] = p;
    };
    const N = W * H;
    for (let s = 0; s < N; s++) {
      if (!mask[s] || lab[s]) continue;
      n++;
      lab[s] = n;
      push(s);
      while (sp > 0) {
        const p = stack[--sp];
        const x = p % W;
        const y = (p - x) / W;
        const xm = x > 0, xp = x < W - 1, ym = y > 0, yp = y < H - 1;
        let q;
        if (xm) { q = p - 1; if (mask[q] && !lab[q]) { lab[q] = n; push(q); } }
        if (xp) { q = p + 1; if (mask[q] && !lab[q]) { lab[q] = n; push(q); } }
        if (ym) { q = p - W; if (mask[q] && !lab[q]) { lab[q] = n; push(q); } }
        if (yp) { q = p + W; if (mask[q] && !lab[q]) { lab[q] = n; push(q); } }
        if (conn8) {
          if (xm && ym) { q = p - W - 1; if (mask[q] && !lab[q]) { lab[q] = n; push(q); } }
          if (xp && ym) { q = p - W + 1; if (mask[q] && !lab[q]) { lab[q] = n; push(q); } }
          if (xm && yp) { q = p + W - 1; if (mask[q] && !lab[q]) { lab[q] = n; push(q); } }
          if (xp && yp) { q = p + W + 1; if (mask[q] && !lab[q]) { lab[q] = n; push(q); } }
        }
      }
    }
    return n;
  }

  // Stats of fg pixels grouped by label.
  function compStats(img, fg, lab, n) {
    const { data: d, width: W, height: H } = img;
    const minx = new Int32Array(n + 1).fill(1e9), miny = new Int32Array(n + 1).fill(1e9);
    const maxx = new Int32Array(n + 1).fill(-1), maxy = new Int32Array(n + 1).fill(-1);
    const area = new Int32Array(n + 1);
    const c1 = new Int32Array(n + 1).fill(-1), c2 = new Int32Array(n + 1).fill(-1);
    const many = new Uint8Array(n + 1);
    for (let y = 0, p = 0; y < H; y++) {
      for (let x = 0; x < W; x++, p++) {
        if (!fg[p]) continue;
        const L = lab[p];
        if (!L) continue;
        area[L]++;
        if (x < minx[L]) minx[L] = x;
        if (x > maxx[L]) maxx[L] = x;
        if (y < miny[L]) miny[L] = y;
        if (y > maxy[L]) maxy[L] = y;
        if (!many[L]) {
          const c = rgbAt(d, p * 4);
          if (c1[L] === -1) c1[L] = c;
          else if (c1[L] !== c) {
            if (c2[L] === -1) c2[L] = c;
            else if (c2[L] !== c) many[L] = 1;
          }
        }
      }
    }
    const comps = [];
    for (let L = 1; L <= n; L++) {
      if (!area[L]) continue;
      comps.push({
        L, x: minx[L], y: miny[L], w: maxx[L] - minx[L] + 1, h: maxy[L] - miny[L] + 1, area: area[L],
        ncolors: many[L] ? 3 : c2[L] !== -1 ? 2 : 1,
      });
    }
    return comps;
  }

  // Per-component colour and shape details used to tell text from sprites:
  //  - major: number of colours (4-bit buckets) covering >= 6% of the pixels (text: 1-3, pixel-art sprites: 4+)
  //  - ink1:  share of the main colour bucket (anti-aliased text is one ink + blends)
  //  - pieces: undilated 8-connected parts (letters of a word are separate parts)
  function compDetails(img, fg, lab, comps) {
    const { data: d, width: W, height: H } = img;
    const N = W * H;
    // undilated pieces
    const plab = new Int32Array(N);
    const np = label(fg, W, H, plab, true);
    const px0 = new Int32Array(np + 1).fill(1e9), py0 = new Int32Array(np + 1).fill(1e9);
    const px1 = new Int32Array(np + 1).fill(-1), py1 = new Int32Array(np + 1).fill(-1);
    const parea = new Int32Array(np + 1), pparent = new Int32Array(np + 1);
    for (let y = 0, p = 0; y < H; y++)
      for (let x = 0; x < W; x++, p++) {
        const q = plab[p];
        if (!q) continue;
        parea[q]++;
        if (x < px0[q]) px0[q] = x;
        if (x > px1[q]) px1[q] = x;
        if (y < py0[q]) py0[q] = y;
        if (y > py1[q]) py1[q] = y;
        pparent[q] = lab[p];
      }
    const byL = new Map();
    for (const c of comps) {
      c.pieces = [];
      byL.set(c.L, c);
    }
    for (let q = 1; q <= np; q++) {
      if (!parea[q]) continue;
      const c = byL.get(pparent[q]);
      if (c) c.pieces.push({ q, x: px0[q], y: py0[q], w: px1[q] - px0[q] + 1, h: py1[q] - py0[q] + 1, area: parea[q] });
    }
    comps.plab = plab;
    // colours: how many "inks" are needed to explain the component once the anti-aliasing blends
    // (between an ink and the background, or between two inks) are set aside.
    const NB = 32768;
    const hist = new Uint32Array(NB), sr = new Float64Array(NB), sg = new Float64Array(NB), sb = new Float64Array(NB);
    const touched = new Int32Array(NB);
    const ring = new Map();
    for (const c of comps) {
      c.inks = 9;
      c.boxInk = 0;
      c.ink1 = 0;
      if (c.h > 160 || c.area > 60000) continue;
      // local background around the component
      ring.clear();
      let nOpaque = 0, nRing = 0;
      for (let y = Math.max(0, c.y - 2); y < Math.min(H, c.y + c.h + 2); y++)
        for (let x = Math.max(0, c.x - 2); x < Math.min(W, c.x + c.w + 2); x++) {
          const p = y * W + x;
          if (fg[p]) continue;
          nRing++;
          const i = p * 4;
          if (d[i + 3] < 16) continue;
          nOpaque++;
          const k = rgbAt(d, i);
          ring.set(k, (ring.get(k) || 0) + 1);
        }
      let B = null;
      if (nOpaque > nRing * 0.5) {
        let bn = 0;
        for (const [k, n] of ring) if (n > bn) { bn = n; B = [(k >> 16) & 255, (k >> 8) & 255, k & 255]; }
      }
      let nt = 0, tot = 0;
      for (let y = c.y; y < c.y + c.h; y++)
        for (let x = c.x; x < c.x + c.w; x++) {
          const p = y * W + x;
          if (!fg[p] || lab[p] !== c.L) continue;
          const i = p * 4;
          const k = ((d[i] >> 3) << 10) | ((d[i + 1] >> 3) << 5) | (d[i + 2] >> 3);
          if (!hist[k]) touched[nt++] = k;
          hist[k]++;
          sr[k] += d[i];
          sg[k] += d[i + 1];
          sb[k] += d[i + 2];
          tot++;
        }
      const cols = [];
      for (let t = 0; t < nt; t++) {
        const k = touched[t], n = hist[k];
        cols.push({ n, c: [sr[k] / n, sg[k] / n, sb[k] / n] });
        hist[k] = 0;
        sr[k] = sg[k] = sb[k] = 0;
      }
      if (!tot) continue;
      cols.sort((a, b) => b.n - a.n);
      c.ink1 = cols[0].n / tot;
      const sig = cols.filter((q) => q.n >= Math.max(2, tot * 0.004)).slice(0, 64);
      const d2 = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2;
      if (B) sig.sort((a, b) => d2(b.c, B) - d2(a.c, B));
      const pal = B ? [B] : [];
      const inkN = [];
      for (const q of sig) {
        let near = -1;
        for (let j = 0; j < pal.length; j++) if (d2(q.c, pal[j]) <= 18 * 18) { near = j; break; }
        if (near >= 0) {
          const ii = near - (B ? 1 : 0);
          if (ii >= 0) inkN[ii] += q.n;
          continue;
        }
        let blend = false;
        for (let a = 0; a < pal.length && !blend; a++)
          for (let b = a + 1; b < pal.length && !blend; b++) {
            const A = pal[a], Bc = pal[b];
            const v = [Bc[0] - A[0], Bc[1] - A[1], Bc[2] - A[2]];
            const L2 = v[0] * v[0] + v[1] * v[1] + v[2] * v[2] || 1;
            const t = ((q.c[0] - A[0]) * v[0] + (q.c[1] - A[1]) * v[1] + (q.c[2] - A[2]) * v[2]) / L2;
            if (t < -0.05 || t > 1.05) continue;
            if (d2(q.c, [A[0] + t * v[0], A[1] + t * v[1], A[2] + t * v[2]]) <= 22 * 22) blend = true;
          }
        if (blend) continue;
        pal.push(q.c);
        inkN.push(q.n);
      }
      c.inkCols = [];
      // minor = other colours used a little (not blends): a small character drawn inside a big
      // two-colour effect has them, a label does not
      let minorN = 0, minorPx = 0;
      for (let j = 0; j < inkN.length; j++) {
        if (inkN[j] >= Math.max(3, tot * 0.04)) c.inkCols.push(pal[j + (B ? 1 : 0)]);
        else if (inkN[j] >= 3) {
          minorN++;
          minorPx += inkN[j];
        }
      }
      c.inks = c.inkCols.length;
      c.minorN = minorN;
      c.minor = minorPx / tot;
      // ClearType-style text: one ink, each channel blended on its own (coloured fringes)
      if (B && sig.length) {
        const I = sig[0].c;
        let ok = 0;
        for (const q of cols) {
          let pass = true;
          for (let ch = 0; ch < 3 && pass; ch++) {
            const span = I[ch] - B[ch];
            if (Math.abs(span) >= 48) {
              const t = (q.c[ch] - B[ch]) / span;
              pass = t >= -0.12 && t <= 1.12;
            } else pass = Math.abs(q.c[ch] - B[ch]) <= 28;
          }
          if (pass) ok += q.n;
        }
        c.boxInk = ok / tot;
      }
    }
  }

  // A word: several letter-like parts side by side on a common line.
  function glyphRun(c) {
    const majors = c.pieces.filter((p) => p.h >= c.h * 0.38 && p.area >= 2).sort((a, b) => a.x - b.x);
    if (majors.length < 2) return 0;
    let top = -1e9, bot = 1e9;
    for (const p of majors) {
      if (p.w > c.h * 1.5) return 0;
      top = Math.max(top, p.y);
      bot = Math.min(bot, p.y + p.h);
    }
    if (top >= bot) return 0; // no common line through every letter
    for (let i = 1; i < majors.length; i++) {
      const a = majors[i - 1], b = majors[i];
      const ov = a.x + a.w - b.x;
      if (ov > 0.35 * Math.min(a.w, b.w)) return 0;
    }
    if (majors.length >= 3) {
      // repeated identical blobs (a row of coins) are not letters
      const same = majors.every((p) => Math.abs(p.w - majors[0].w) <= 1 && Math.abs(p.h - majors[0].h) <= 1 && Math.abs(p.area - majors[0].area) <= 0.1 * majors[0].area);
      if (same) return 0;
    }
    return majors.length;
  }

  /* ---------- auto analysis ---------- */
  S.defaults = { tolerance: null, gap: 2, minArea: 12, ignoreText: true, autoPanels: true, bgColors: null, mode: 'auto', grid: null, useAlpha: true, splitGaps: true, animSplit: 'auto' };
  // how readily a row of sprites is cut into several animations
  S.SPLIT_LEVELS = { less: 1.6, auto: 1, more: 0.72, max: 0.5 };

  S.analyze = function (img, options) {
    const o = Object.assign({}, S.defaults, options || {});
    const { width: W, height: H } = img;
    const N = W * H;
    const det = S.detectBackground(img);
    const tol = o.tolerance == null ? det.tolerance : o.tolerance;
    const bg = o.bgColors ? o.bgColors.slice() : det.colors.slice();
    const erase = new Uint8Array(N);
    let fg = buildFg(img, bg, tol, null, o.useAlpha);
    const panels = [];
    const lab = new Int32Array(N);
    const d = img.data;

    if (o.mode === 'auto' && o.autoPanels) {
      // Secondary backgrounds: large components dominated by one colour (boxes behind rows).
      for (let iter = 0; iter < 3; iter++) {
        const n = label(fg, W, H, lab, false);
        const comps = compStats(img, fg, lab, n);
        let added = false;
        for (const c of comps) {
          if (c.area < N * 0.015 || c.w < 40 || c.h < 20) continue;
          // dominant colour (bucketed when the sheet is noisy, e.g. JPEG)
          const hist = new Map();
          const sums = new Map();
          for (let y = c.y; y < c.y + c.h; y++)
            for (let x = c.x; x < c.x + c.w; x++) {
              const p = y * W + x;
              if (lab[p] !== c.L) continue;
              const i = p * 4;
              let key;
              if (tol > 0) {
                key = ((d[i] >> 4) << 8) | ((d[i + 1] >> 4) << 4) | (d[i + 2] >> 4);
                let sm = sums.get(key);
                if (!sm) sums.set(key, (sm = [0, 0, 0]));
                sm[0] += d[i];
                sm[1] += d[i + 1];
                sm[2] += d[i + 2];
              } else key = rgbAt(d, i);
              hist.set(key, (hist.get(key) || 0) + 1);
            }
          let dc = -1, dn = 0;
          for (const [col, k] of hist) if (k > dn) { dc = col; dn = k; }
          if (tol > 0 && dc >= 0) {
            const sm = sums.get(dc);
            dc = (Math.round(sm[0] / dn) << 16) | (Math.round(sm[1] / dn) << 8) | Math.round(sm[2] / dn);
          }
          if (dn / c.area >= 0.55 && dn / (c.w * c.h) >= 0.4) {
            panels.push({ x: c.x, y: c.y, w: c.w, h: c.h, color: dc });
            if (!bg.includes(dc)) {
              bg.push(dc);
              added = true;
            }
          }
        }
        if (!added) break;
        fg = buildFg(img, bg, tol, null, o.useAlpha);
      }
      // Remove frame outlines / separator lines left by panels.
      const n = label(fg, W, H, lab, true);
      const comps = compStats(img, fg, lab, n);
      let erased = false;
      for (const c of comps) {
        const big = c.w >= 40 || c.h >= 40;
        const fill = c.area / (c.w * c.h);
        let kill = false;
        if ((c.h <= 2 && c.w >= Math.max(40, W * 0.25)) || (c.w <= 2 && c.h >= Math.max(40, H * 0.25))) kill = true;
        else if (big && fill < 0.25) {
          let edge = 0;
          for (let y = c.y; y < c.y + c.h; y++)
            for (let x = c.x; x < c.x + c.w; x++) {
              const p = y * W + x;
              if (lab[p] !== c.L) continue;
              if (x - c.x <= 1 || c.x + c.w - 1 - x <= 1 || y - c.y <= 1 || c.y + c.h - 1 - y <= 1) edge++;
            }
          if (edge / c.area >= 0.85) kill = true;
        }
        if (kill) {
          erased = true;
          // a box drawn as an outline still separates what is inside it from the rest
          if (c.w >= 40 && c.h >= 20 && c.h > 2 && c.w > 2) panels.push({ x: c.x, y: c.y, w: c.w, h: c.h, color: null, outline: true });
          for (let y = c.y; y < c.y + c.h; y++)
            for (let x = c.x; x < c.x + c.w; x++) {
              const p = y * W + x;
              if (lab[p] === c.L) erase[p] = 1;
            }
        }
      }
      if (erased) fg = buildFg(img, bg, tol, erase, o.useAlpha);
    }

    const an = { W, H, fg, lab: new Int32Array(N), bg, tol, transparent: det.transparent, panels, erase, options: o, sprites: [], ignored: [], groups: [] };

    if (o.mode === 'grid' && o.grid) {
      gridSlice(img, an, o.grid);
      return an;
    }

    const r = Math.ceil(Math.max(0, o.gap) / 2);
    const dil = dilate(fg, W, H, r);
    const n = label(dil, W, H, an.lab, true);
    const comps = compStats(img, fg, an.lab, n);
    // noisy (JPEG) sheets produce compression specks: be stricter on tiny bits
    const minArea = o.minArea + (tol > 0 ? 30 : 0);
    const kept = [];
    for (const c of comps) {
      if (c.area < minArea) c.reason = 'petit';
      else if ((c.h <= 2 && c.w >= 30) || (c.w <= 2 && c.h >= 30)) c.reason = 'ligne';
      else kept.push(c);
    }
    compDetails(img, fg, an.lab, kept);
    an.plab = kept.plab;
    if (o.ignoreText) for (const c of detectText(kept, W, H)) c.reason = 'texte';
    const parts = splitGlued(kept, minArea);
    const live = kept.filter((c) => !c.reason).concat(parts);
    attachSatellites(live);
    if (S.debug) S._lastComps = comps.concat(parts);
    for (const c of comps.concat(parts)) {
      if (c.reason === 'attached' || c.reason === 'split') continue;
      const sp = { id: c.id || 'p' + c.L, x: c.x, y: c.y, w: c.w, h: c.h, area: c.area, labels: c.plabels ? c.labels || null : c.labels || [c.L] };
      if (c.plabels) sp.plabels = c.plabels;
      if (c.reason) {
        sp.reason = c.reason;
        an.ignored.push(sp);
      } else an.sprites.push(sp);
    }
    an.groups = S.group(an.sprites, panels, o);
    rescueTinyFrames(an);
    if (o.previewAlign) S.alignGroups(img, an);
    return an;
  };

  // Horizontal offsets that keep each animation still (same method as the import), for previews.
  S.alignGroups = function (img, an) {
    const byId = new Map(an.sprites.map((s) => [s.id, s]));
    for (const g of an.groups) S.alignGroup(img, an, g, byId);
  };
  S.alignGroup = function (img, an, g, byId) {
    const key = g.ids.join(',');
    if (g.ids.length < 2) {
      g.offs = g.ids.map(() => 0);
      g.offsKey = key;
      return;
    }
    const frames = g.ids.map((id) => {
      const sp = byId ? byId.get(id) : an.sprites.find((s) => s.id === id);
      const t = sp && S.trim(S.extractData(img, an, sp));
      return t ? { data: t.data, width: t.width, height: t.height, px: Math.floor(t.width / 2), py: t.height } : null;
    });
    if (frames.some((f) => !f)) {
      // tried once: the import aligns these frames its own way
      g.offs = null;
      g.offsKey = key;
      return;
    }
    const offs = S.alignOverlap(frames, {});
    const mean = Math.round(offs.reduce((a, q) => a + q.dx, 0) / offs.length);
    g.offs = offs.map((q) => q.dx - mean);
    g.offsKey = key;
  };

  // The smallest frames of a tiny effect (a sparkle growing from 3 px) look like specks:
  // keep the ones that continue a row of small sprites.
  function rescueTinyFrames(an) {
    const specks = an.ignored.filter((s) => s.reason === 'petit' && s.area >= 3);
    if (!specks.length || !an.groups.length) return;
    const byId = new Map(an.sprites.map((s) => [s.id, s]));
    for (const g of an.groups) {
      const row = g.ids.map((id) => byId.get(id)).filter(Boolean);
      if (!row.length) continue;
      const areas = row.map((s) => s.area).sort((a, b) => a - b);
      if (areas[Math.floor(areas.length / 2)] > 400) continue;
      const y0 = Math.min(...row.map((s) => s.y)), y1 = Math.max(...row.map((s) => s.y + s.h));
      const xs = row.slice().sort((a, b) => a.x - b.x);
      const gaps = xs.slice(1).map((s, i) => s.x - (xs[i].x + xs[i].w)).sort((a, b) => a - b);
      const maxGap = Math.max(6, 2 * (gaps.length ? gaps[Math.floor(gaps.length / 2)] : 6));
      for (const s of specks) {
        if (s.rescued) continue;
        const cy = s.y + s.h / 2;
        if (cy < y0 || cy > y1) continue;
        if (row.some((m) => s.x < m.x + m.w && s.x + s.w > m.x)) continue;
        const near = Math.min(...row.map((m) => Math.max(m.x - (s.x + s.w), s.x - (m.x + m.w))));
        if (near > maxGap) continue;
        s.rescued = true;
        delete s.reason;
        row.push(s);
        an.sprites.push(s);
      }
      if (row.length !== g.ids.length) g.ids = row.sort((a, b) => a.x - b.x).map((s) => s.id);
    }
    an.ignored = an.ignored.filter((s) => !s.rescued);
  }

  const boxGap = (a, b) => Math.max(0, b.x - (a.x + a.w), a.x - (b.x + b.w), b.y - (a.y + a.h), a.y - (b.y + b.h));
  function growBox(t, p) {
    const x0 = Math.min(t.x, p.x), y0 = Math.min(t.y, p.y);
    t.w = Math.max(t.x + t.w, p.x + p.w) - x0;
    t.h = Math.max(t.y + t.h, p.y + p.h) - y0;
    t.x = x0;
    t.y = y0;
    t.area += p.area;
  }
  // Frames packed 1 px apart get glued together: a blob made of several full-height parts of
  // similar size, side by side, is a row of frames -> one sprite per part.
  function splitGlued(comps, minArea) {
    const out = [];
    for (const c of comps) {
      // (one- or two-colour blobs are left alone: letters of a word look the same)
      if (c.reason || !c.pieces || c.pieces.length < 2 || c.inks <= 2) continue;
      const big = c.pieces.filter((p) => p.area >= Math.max(minArea, c.area * 0.12) && p.h >= c.h * 0.6).sort((a, b) => a.x - b.x);
      if (big.length < 2) continue;
      let ok = true;
      for (let i = 1; i < big.length && ok; i++) if (big[i - 1].x + big[i - 1].w - big[i].x > 0.25 * Math.min(big[i - 1].w, big[i].w)) ok = false;
      if (!ok) continue;
      const ws = big.map((p) => p.w), as = big.map((p) => p.area);
      if (Math.max(...ws) > 2.5 * Math.min(...ws) || Math.max(...as) > 3 * Math.min(...as)) continue;
      if (big.reduce((s, p) => s + p.area, 0) < c.area * 0.8) continue;
      const parts = big.map((p, i) => ({ id: 'p' + c.L + 's' + i, L: c.L, x: p.x, y: p.y, w: p.w, h: p.h, area: p.area, plabels: [p.q], pieces: [p] }));
      for (const p of c.pieces) {
        if (big.includes(p)) continue;
        let best = parts[0], bd = 1e9;
        for (const t of parts) {
          const g = boxGap(p, t);
          if (g < bd) { bd = g; best = t; }
        }
        growBox(best, p);
        best.plabels.push(p.q);
        best.pieces.push(p);
      }
      c.reason = 'split';
      out.push(...parts);
    }
    return out;
  }

  // Small detached bits (a sweat drop, a spark, a hand drawn a few pixels away) belong to the nearest sprite.
  function attachSatellites(list) {
    if (list.length < 2) return;
    const mid = (arr) => arr.slice().sort((a, b) => a - b)[Math.floor(arr.length / 2)];
    const refH = mid(list.map((c) => c.h));
    const refA = mid(list.map((c) => c.area));
    const maxGap = Math.max(6, Math.round(refH * 0.12));
    const small = list.filter((c) => c.area < refA * 0.15 && c.h < refH * 0.45).sort((a, b) => a.area - b.area);
    for (const c of small) {
      if (c.reason) continue;
      let best = null, bd = 1e9;
      for (const s of list) {
        if (s === c || s.reason || s.area < c.area * 4) continue;
        const g = Math.max(0, s.x - (c.x + c.w), c.x - (s.x + s.w), s.y - (c.y + c.h), c.y - (s.y + s.h));
        if (g <= maxGap && g < bd) { bd = g; best = s; }
      }
      if (!best) continue;
      growBox(best, c);
      if (best.plabels || c.plabels) {
        const toP = (x) => x.plabels || (x.pieces || []).map((p) => p.q);
        best.plabels = toP(best).concat(toP(c));
        best.labels = null;
      } else best.labels = (best.labels || [best.L]).concat(c.labels || [c.L]);
      c.reason = 'attached';
    }
  }

  // Text on sheets (titles, animation names, credits, frame numbers) is never a sprite.
  function detectText(comps, W, H) {
    const out = new Set();
    if (!comps.length) return out;
    const med = (arr) => {
      const s = arr.slice().sort((a, b) => a - b);
      return s.length ? s[Math.floor(s.length / 2)] : 0;
    };
    // text is drawn with one or two inks (plus anti-aliasing); pixel-art sprites use many colours
    // (ClearType text: one ink with coloured fringes, each fringe colour is rare; a shaded shape
    // made of one main colour has several well-used shades)
    const simple = (c) => c.inks <= 2 || (c.boxInk >= 0.85 && c.inks <= 3);
    for (const c of comps) c.glyphs = glyphRun(c);
    // reference size of a real sprite on this sheet
    const solid = comps.filter((c) => !simple(c) && c.h >= 8);
    const refH = med((solid.length >= 2 ? solid : comps).map((c) => c.h)) || 32;
    const textMaxH = Math.max(24, refH * 0.6);
    S._last = { refH, textMaxH };
    const fill = (c) => c.area / (c.w * c.h);
    // a filled one-colour blob (dust, shadow) is not text: one-ink letters are thin strokes
    const blob = (c) => c.inks <= 1 && fill(c) >= 0.65 && c.glyphs < 2 && Math.min(c.w, c.h) >= Math.max(4, 0.3 * c.h);
    const smallInk = (c) => simple(c) && c.h >= 3 && c.h <= textMaxH && !blob(c);
    for (const c of comps) {
      const ar = c.w / c.h;
      // a word or a whole label: simple colours, short and wide (or made of letter-like parts)
      if (smallInk(c) && ((ar >= 1.6 && (c.glyphs >= 2 || fill(c) < 0.62 || c.h <= refH * 0.5)) || (c.glyphs >= 3 && ar >= 1.2) || (c.inks <= 1 && c.glyphs >= 2 && ar >= 1.2))) out.add(c);
      // fancy titles (gradients, outlines): many separate letters on one line, smaller than the sprites
      else if (c.glyphs >= 4 && c.h >= 12 && c.h <= Math.min(100, refH * 0.8) && ar >= 2.5) out.add(c);
    }
    // lines of text: letters/words of similar height side by side
    const cand = comps.filter((c) => smallInk(c) || out.has(c));
    const used = new Set();
    for (const c of cand) {
      if (used.has(c)) continue;
      const line = [c];
      used.add(c);
      for (let grown = true; grown; ) {
        grown = false;
        for (const o of cand) {
          if (used.has(o)) continue;
          const near = line.some((m) => {
            const ov = Math.min(m.y + m.h, o.y + o.h) - Math.max(m.y, o.y);
            const hs = Math.min(m.h, o.h), hb = Math.max(m.h, o.h);
            const gap = Math.max(o.x - (m.x + m.w), m.x - (o.x + o.w));
            return ov >= 0.5 * hs && hs >= 0.4 * hb && gap <= Math.max(10, 1.6 * hb);
          });
          if (near) {
            line.push(o);
            used.add(o);
            grown = true;
          }
        }
      }
      if (line.length < 2) continue;
      const x0 = Math.min(...line.map((m) => m.x)), x1 = Math.max(...line.map((m) => m.x + m.w));
      const hMax = Math.max(...line.map((m) => m.h));
      // words in the line, or separate one-ink letters close together (big pixel fonts).
      // A row of small round sprites (balls, dust) is not a line of text: letters are strokes.
      const solidish = line.filter((m) => !out.has(m) && m.glyphs < 2 && fill(m) >= 0.6).length;
      if (solidish * 2 > line.length) continue;
      const wordy = line.some((m) => out.has(m) || m.glyphs >= 2 || (m.w / m.h >= 1.2 && fill(m) < 0.6));
      let letters = false;
      if (line.length >= 3 && line.every((m) => m.inks <= 1)) {
        const xs = line.slice().sort((a, b) => a.x - b.x);
        letters = xs.every((m, i) => i === 0 || m.x - (xs[i - 1].x + xs[i - 1].w) <= Math.max(4, 0.6 * hMax));
      }
      if ((x1 - x0) / hMax < (letters ? 1.8 : 2.5)) continue;
      if (wordy || letters) line.forEach((m) => out.add(m));
    }
    // punctuation and accents next to a word (dashes, dots, parentheses...)
    const words = [...out];
    for (const c of comps) {
      if (out.has(c) || !(simple(c) || (c.inks <= 3 && c.area <= 120))) continue;
      const host = words.find((m) => c.h <= m.h * 1.3 && c.y >= m.y - m.h * 0.4 && c.y + c.h <= m.y + m.h * 1.4 && c.x + c.w >= m.x - m.h * 1.2 && c.x <= m.x + m.w + m.h * 1.2);
      if (host) out.add(c);
    }
    // labels drawn in the same style as text already found (same inks, e.g. white letters with a
    // black outline), even on two or three lines or with the letters glued together by the outline
    // (only clear words set the style, several letters or a long label: a lone small shape found
    // above is not proof enough)
    const sigs = [];
    for (const m of out) if (m.inkCols && m.inkCols.length && m.inks <= 2 && (m.glyphs >= 2 || m.w / m.h >= 2.5)) sigs.push(m.inkCols);
    if (sigs.length) {
      const close = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2 <= 34 * 34;
      const sameInks = (cols) => sigs.some((sg) => cols.every((col) => sg.some((s) => close(col, s))));
      for (const c of comps) {
        if (out.has(c) || !c.inkCols || !c.inkCols.length || c.inks > 2 || blob(c) || c.minorN >= 3 || c.minor > 0.06) continue;
        if (c.h <= Math.max(textMaxH * 2.2, refH * 1.4) && sameInks(c.inkCols)) out.add(c);
      }
    }
    let rest = comps.filter((c) => !out.has(c));
    // frame numbers written just under (or over) each sprite
    for (const c of rest) {
      if (!simple(c) || c.h < 4 || c.h > 16 || c.w > c.h * 1.4 || c.h > refH * 0.45) continue;
      const cx = c.x + c.w / 2;
      const host = rest.find((s) => s !== c && s.h > c.h * 2 && cx >= s.x - 4 && cx <= s.x + s.w + 4 && ((c.y >= s.y + s.h && c.y - (s.y + s.h) <= 14) || (s.y >= c.y + c.h && s.y - (c.y + c.h) <= 14)));
      if (host) out.add(c);
    }
    const sprites = () => comps.filter((c) => !out.has(c));
    // titles and credits: wide blocks above or below everything else
    for (let pass = 0; pass < 2; pass++) {
      const rest = sprites();
      for (const c of rest) {
        if (c.w / c.h < (c.inks <= 3 ? 2 : 3) || c.h > 100) continue;
        const others = rest.filter((s) => s !== c && !(s.y >= c.y - 2 && s.y + s.h <= c.y + c.h + 2 && s.h <= c.h * 1.5));
        if (!others.length) continue;
        const above = others.every((s) => s.y + s.h / 2 > c.y + c.h);
        const below = others.every((s) => s.y + s.h / 2 < c.y);
        if (above || below) {
          out.add(c);
          // the rest of that line (other words of the title)
          for (const s of rest) if (s !== c && Math.min(s.y + s.h, c.y + c.h) - Math.max(s.y, c.y) >= 0.5 * Math.min(s.h, c.h) && s.h <= c.h * 1.5) out.add(s);
        }
      }
    }
    return out;
  }

  function gridSlice(img, an, g) {
    const { W, H, fg } = an;
    const cw = Math.max(1, g.cw | 0), ch = Math.max(1, g.ch | 0);
    const ox = g.ox | 0, oy = g.oy | 0, gx = g.gx | 0, gy = g.gy | 0;
    const cols = Math.max(0, Math.floor((W - ox + gx) / (cw + gx)));
    const rows = Math.max(0, Math.floor((H - oy + gy) / (ch + gy)));
    an.groups = [];
    let k = 0;
    for (let rr = 0; rr < rows; rr++) {
      const ids = [];
      for (let cc = 0; cc < cols; cc++) {
        const cx = ox + cc * (cw + gx), cy = oy + rr * (ch + gy);
        let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1, area = 0;
        for (let y = cy; y < Math.min(H, cy + ch); y++)
          for (let x = cx; x < Math.min(W, cx + cw); x++) {
            if (!fg[y * W + x]) continue;
            area++;
            if (x < x0) x0 = x;
            if (x > x1) x1 = x;
            if (y < y0) y0 = y;
            if (y > y1) y1 = y;
          }
        if (!area) continue;
        const sp = { id: 'g' + k++, x: x0, y: y0, w: x1 - x0 + 1, h: y1 - y0 + 1, area, labels: null, clip: { x: cx, y: cy, w: cw, h: ch },
          // keep the cell alignment: pivot = cell bottom-centre
          px: Math.round(cx + cw / 2 - x0), py: cy + ch - y0 };
        an.sprites.push(sp);
        ids.push(sp.id);
      }
      if (ids.length) an.groups.push({ name: 'Anim ' + (an.groups.length + 1), ids });
    }
  }

  /* ---------- grouping into animations: rows of sprites, cut where the spacing says so ---------- */
  S.group = function (sprites, panels, opts) {
    const splitGaps = !opts || (opts.splitGaps !== false && opts.animSplit !== 'row');
    // each sprite belongs to the smallest panel (box) that contains its centre
    const boxes = (panels || []).slice().sort((a, b) => a.w * a.h - b.w * b.h);
    const inside = (s, pn) => {
      const cx = s.x + s.w / 2, cy = s.y + s.h / 2;
      return cx >= pn.x && cx < pn.x + pn.w && cy >= pn.y && cy < pn.y + pn.h;
    };
    const owner = new Map();
    for (const s of sprites) owner.set(s, boxes.findIndex((pn) => inside(s, pn)));
    // a box around a single sprite (sheets that draw each frame in its own cell) does not make it a
    // separate animation: the sprite then counts with the bigger box around it, or with the free rows
    for (let pass = 0; pass < 4; pass++) {
      const count = new Map();
      for (const k of owner.values()) count.set(k, (count.get(k) || 0) + 1);
      let changed = false;
      for (const [s, k] of owner) {
        if (k < 0 || count.get(k) > 1) continue;
        owner.set(s, boxes.findIndex((pn, i) => i > k && inside(s, pn)));
        changed = true;
      }
      if (!changed) break;
    }
    const buckets = new Map();
    for (const s of sprites) {
      const k = owner.get(s);
      if (!buckets.has(k)) buckets.set(k, []);
      buckets.get(k).push(s);
    }
    const ws = sprites.map((s) => s.w).sort((a, b) => a - b);
    const medW = ws[Math.floor(ws.length / 2)] || 16;
    const st = { minGap: Math.max(6, 0.22 * medW), bigGap: Math.max(16, 0.7 * medW), cut: opts && opts.animCut > 0 ? opts.animCut : (opts && S.SPLIT_LEVELS[opts.animSplit]) || 1 };
    const groups = [];
    for (const list of buckets.values())
      for (const row of S.rows(list)) {
        // reading order: row by row (top of the whole row), then left to right
        const top = Math.min(...row.map((s) => s.y));
        for (const part of splitGaps ? segmentRow(row, st) : [row]) groups.push({ ids: part.map((s) => s.id), y: top, x: part[0].x });
      }
    groups.sort((a, b) => a.y - b.y || a.x - b.x);
    return groups.map((g, i) => ({ name: 'Anim ' + (i + 1), ids: g.ids }));
  };

  // A row often holds several animations side by side. Each animation keeps its own spacing
  // between frames; a gap clearly wider than the spacing on both sides of it starts a new one.
  // st.cut scales how readily a row is cut (1 = default, lower = more animations).
  function segmentRow(row, st) {
    const n = row.length;
    if (n < 2) return [row];
    const k = st.cut || 1;
    const g = [];
    for (let i = 1; i < n; i++) g.push(row[i].x - (row[i - 1].x + row[i - 1].w));
    const med = (arr) => {
      const s = arr.slice().sort((a, b) => a - b);
      return Math.max(0, s[Math.floor(s.length / 2)]);
    };
    // distance between frames (left edges, centres or right edges): constant when frames sit in a
    // regular grid of cells, whatever their width
    const pitch = (f) => {
      const v = row.map(f), out = [];
      for (let i = 1; i < n; i++) out.push(v[i] - v[i - 1]);
      return out;
    };
    const pitches = [pitch((s) => s.x), pitch((s) => s.x + s.w / 2), pitch((s) => s.x + s.w)];
    const side = (arr) => {
      if (!arr.length) return null;
      const m = med(arr), M = Math.max(...arr), sp = M - Math.min(...arr);
      // evenly spaced frames: even a slightly wider gap stands out
      return { m, M, regular: arr.length >= 2 && sp <= Math.max(2, 0.15 * m) };
    };
    const parts = [[row[0]]];
    for (let i = 0; i < g.length; i++) {
      const L = side(g.slice(Math.max(0, i - 3), i)), R = side(g.slice(i + 1, i + 4));
      let cut;
      if (!L && !R) cut = g[i] >= st.bigGap * Math.max(0.6, k); // only two sprites
      else {
        const a = L || R, b = R || L;
        const lo = a.m <= b.m ? a : b, hi = a.m <= b.m ? b : a;
        const lo2 = Math.max(2, lo.m);
        let tLo = (g[i] - lo2) / (0.6 * lo2 + 3), tHi = (g[i] - hi.m) / (0.2 * hi.m + 2);
        if (hi.regular) tHi = Math.max(tHi, (g[i] - hi.M) / 2.5);
        if (lo.regular && lo !== hi) tLo = Math.max(tLo, Math.min(tHi, (g[i] - lo.M) / (0.4 * lo2 + 3)));
        let t = Math.min(tLo, tHi);
        // tightly packed frames next to widely spaced ones: two animations laid out differently,
        // the gap between them only has to stand out from the tight side
        if (lo !== hi && hi.m >= 2.5 * lo.M + 2) {
          const loM = Math.max(2, lo.M);
          t = Math.max(t, Math.min((g[i] - loM) / (0.6 * loM + 3), g[i] / (0.6 * hi.m)));
        }
        cut = g[i] >= st.minGap * Math.min(1.5, Math.max(0.6, k)) && t >= k;
        // frames placed in equal cells: the gap only looks wide because this frame is narrow
        if (cut)
          for (const p of pitches) {
            const np = p.slice(Math.max(0, i - 2), i).concat(p.slice(i + 1, i + 3));
            if (np.length >= (n <= 4 ? 1 : 2) && np.every((q) => Math.abs(q - p[i]) <= Math.max(2, 0.06 * p[i]))) cut = false;
          }
      }
      if (cut) parts.push([]);
      parts[parts.length - 1].push(row[i + 1]);
    }
    return parts;
  }

  // Rows of sprites, top to bottom, each sorted left to right. Rows are told apart by the horizontal
  // gutters between them; a few tall sprites reaching into the next row do not merge two rows.
  S.rows = function (list) {
    if (!list.length) return [];
    // bands separated by empty gutters
    const bands = [];
    let cur = null;
    for (const s of list.slice().sort((a, b) => a.y - b.y)) {
      if (cur && s.y < cur.y1) {
        cur.items.push(s);
        cur.y1 = Math.max(cur.y1, s.y + s.h);
      } else bands.push((cur = { y0: s.y, y1: s.y + s.h, items: [s] }));
    }
    const out = [];
    const hs = list.map((s) => s.h).sort((p, q) => p - q);
    const medH = hs[Math.floor(hs.length / 2)] || 1;
    // best cut: many sprites fully above and below it, very few crossing it.
    // core = only use the middle half of each sprite (dense sheets: lines overlap a little)
    const findCut = (items, core) => {
      const top = (s) => (core ? s.y + s.h * 0.25 : s.y);
      const bot = (s) => (core ? s.y + s.h * 0.75 : s.y + s.h);
      let a = 1e9, b = -1e9;
      for (const s of items) {
        a = Math.min(a, top(s));
        b = Math.max(b, bot(s));
      }
      let best = null;
      for (let y = Math.floor(a) + 1; y < b; y++) {
        let above = 0, below = 0, cross = 0;
        for (const s of items) {
          if (bot(s) <= y) above++;
          else if (top(s) >= y) below++;
          else cross++;
        }
        if (!above || !below) continue;
        if (cross > Math.max(1, Math.floor(0.34 * Math.min(above, below)))) continue;
        const score = Math.min(above, below) * 4 - cross * 5;
        if (!best || score > best.score || (score === best.score && cross < best.cross)) best = { y, score, cross };
      }
      return best;
    };
    const splitBand = (items) => {
      if (items.length < 2) return out.push(items);
      let a = 1e9, b = -1e9;
      for (const s of items) {
        a = Math.min(a, s.y);
        b = Math.max(b, s.y + s.h);
      }
      let best = findCut(items, false);
      // a band much taller than the sprites holds several lines whose sprites overlap a bit:
      // cut between the bodies, then each sprite goes with the side that holds its centre
      if (!best && b - a > medH * 1.6 && items.length >= 4) {
        const c = findCut(items, true);
        if (c) {
          const up = [], down = [];
          for (const s of items) (s.y + s.h / 2 < c.y ? up : down).push(s);
          if (up.length && down.length) {
            splitBand(up);
            splitBand(down);
            return;
          }
        }
      }
      if (!best) return out.push(items);
      const up = items.filter((s) => s.y + s.h <= best.y), down = items.filter((s) => s.y >= best.y);
      const span = (arr) => [Math.min(...arr.map((s) => s.y)), Math.max(...arr.map((s) => s.y + s.h))];
      const su = span(up), sd = span(down);
      for (const s of items) {
        if (up.includes(s) || down.includes(s)) continue;
        const ou = Math.min(s.y + s.h, su[1]) - Math.max(s.y, su[0]);
        const od = Math.min(s.y + s.h, sd[1]) - Math.max(s.y, sd[0]);
        (ou > od ? up : down).push(s);
      }
      splitBand(up);
      splitBand(down);
    };
    for (const bd of bands) splitBand(bd.items);
    out.sort((p, q) => Math.min(...p.map((s) => s.y)) - Math.min(...q.map((s) => s.y)));
    return out.map((r) => r.slice().sort((a, b) => a.x - b.x || a.y - b.y));
  };

  /* ---------- manual edits on an analysis ---------- */
  S.mergeSprites = function (an, ids) {
    const list = an.sprites.filter((s) => ids.includes(s.id));
    if (list.length < 2) return null;
    const x0 = Math.min(...list.map((s) => s.x)), y0 = Math.min(...list.map((s) => s.y));
    const x1 = Math.max(...list.map((s) => s.x + s.w)), y1 = Math.max(...list.map((s) => s.y + s.h));
    const allLabels = list.every((s) => s.labels || s.plabels);
    const m = { id: 'm' + Math.random().toString(36).slice(2, 8), x: x0, y: y0, w: x1 - x0, h: y1 - y0, area: list.reduce((a, s) => a + s.area, 0),
      labels: allLabels ? [].concat(...list.map((s) => s.labels || [])) : null };
    if (allLabels && list.some((s) => s.plabels)) m.plabels = [].concat(...list.map((s) => s.plabels || []));
    an.sprites = an.sprites.filter((s) => !ids.includes(s.id));
    an.sprites.push(m);
    // replace in groups: merged sprite takes the place of the first one
    for (const g of an.groups) {
      const idx = g.ids.findIndex((id) => ids.includes(id));
      if (idx >= 0) {
        g.ids = g.ids.filter((id) => !ids.includes(id));
        g.ids.splice(Math.min(idx, g.ids.length), 0, m.id);
        break;
      }
    }
    an.groups.forEach((g) => (g.ids = g.ids.filter((id) => !ids.includes(id) || id === m.id)));
    an.groups = an.groups.filter((g) => g.ids.length);
    return m;
  };

  S.addRect = function (an, rect) {
    const { W, fg } = an;
    let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1, area = 0;
    for (let y = Math.max(0, rect.y); y < Math.min(an.H, rect.y + rect.h); y++)
      for (let x = Math.max(0, rect.x); x < Math.min(W, rect.x + rect.w); x++) {
        if (!fg[y * W + x]) continue;
        area++;
        if (x < x0) x0 = x;
        if (x > x1) x1 = x;
        if (y < y0) y0 = y;
        if (y > y1) y1 = y;
      }
    if (!area) return null;
    const sp = { id: 'r' + Math.random().toString(36).slice(2, 8), x: x0, y: y0, w: x1 - x0 + 1, h: y1 - y0 + 1, area, labels: null, clip: { x: rect.x, y: rect.y, w: rect.w, h: rect.h } };
    an.sprites.push(sp);
    return sp;
  };

  /* ---------- extraction ---------- */
  // Returns ImageData-like {data,width,height} of one sprite with background removed.
  S.extractData = function (img, an, sp) {
    const { data: d } = img;
    const W = an.W;
    const out = new Uint8ClampedArray(sp.w * sp.h * 4);
    const set = sp.labels ? new Set(sp.labels) : null;
    const pset = sp.plabels && an.plab ? new Set(sp.plabels) : null;
    const clip = sp.clip;
    for (let yy = 0; yy < sp.h; yy++) {
      const y = sp.y + yy;
      for (let xx = 0; xx < sp.w; xx++) {
        const x = sp.x + xx;
        const p = y * W + x;
        if (!an.fg[p]) continue;
        if ((set || pset) && !((set && set.has(an.lab[p])) || (pset && pset.has(an.plab[p])))) continue;
        if (clip && (x < clip.x || y < clip.y || x >= clip.x + clip.w || y >= clip.y + clip.h)) continue;
        const i = p * 4, o = (yy * sp.w + xx) * 4;
        out[o] = d[i];
        out[o + 1] = d[i + 1];
        out[o + 2] = d[i + 2];
        out[o + 3] = d[i + 3];
      }
    }
    return { data: out, width: sp.w, height: sp.h };
  };

  // Trim transparent borders of an extracted image; returns {data,width,height,ox,oy}
  S.trim = function (im) {
    const { data: d, width: W, height: H } = im;
    let x0 = W, y0 = H, x1 = -1, y1 = -1;
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++)
        if (d[(y * W + x) * 4 + 3] > 0) {
          if (x < x0) x0 = x;
          if (x > x1) x1 = x;
          if (y < y0) y0 = y;
          if (y > y1) y1 = y;
        }
    if (x1 < 0) return null;
    if (x0 === 0 && y0 === 0 && x1 === W - 1 && y1 === H - 1) return Object.assign({ ox: 0, oy: 0 }, im);
    const w = x1 - x0 + 1, h = y1 - y0 + 1;
    const out = new Uint8ClampedArray(w * h * 4);
    for (let y = 0; y < h; y++) out.set(d.subarray(((y + y0) * W + x0) * 4, ((y + y0) * W + x0 + w) * 4), y * w * 4);
    return { data: out, width: w, height: h, ox: x0, oy: y0 };
  };

  /* ---------- alignment ---------- */
  // frames: [{data,width,height,px,py}] -> offsets [{dx,dy}] (relative to pivot placement)
  // Best shift of frame `cur` so that it covers `ref` (placed with offset ro): returns {dx, dy, score}.
  function bestShift(ref, ro, cur, pts, R, RY) {
    let best = { dx: 0, dy: 0, score: -1 };
    for (let dy = -RY; dy <= RY; dy++)
      for (let dx = -R; dx <= R; dx++) {
        let score = 0;
        // world = s - cpx + dx ; ref pixel u = world + rpx - rdx
        const offX = -cur.px + dx + ref.px - ro.dx;
        const offY = -cur.py + dy + ref.py - ro.dy;
        for (let j = 0; j < pts.length; j += 3) {
          const u = pts[j] + offX, v = pts[j + 1] + offY;
          if (u < 0 || v < 0 || u >= ref.width || v >= ref.height) continue;
          const q = (v * ref.width + u) * 4;
          if (ref.data[q + 3] === 0) continue;
          const k = pts[j + 2];
          const dc = Math.max(Math.abs(ref.data[q] - cur.data[k]), Math.abs(ref.data[q + 1] - cur.data[k + 1]), Math.abs(ref.data[q + 2] - cur.data[k + 2]));
          if (dc <= 24) score += 2;
          else score -= 1;
        }
        if (score > best.score || (score === best.score && Math.abs(dx) + Math.abs(dy) < Math.abs(best.dx) + Math.abs(best.dy))) best = { dx, dy, score };
      }
    return best;
  }
  // Each frame is lined up on the first one when they look alike (no drift over the loop),
  // otherwise on the frame just before it.
  // Share of opaque pixels that have an opaque mirror pixel (rings, coins, orbs: ~1; characters: lower).
  function symmetry(f) {
    let n = 0, m = 0;
    for (let t = 0; t < f.height; t++)
      for (let s = 0; s < f.width; s++) {
        if (!f.data[(t * f.width + s) * 4 + 3]) continue;
        n++;
        if (f.data[(t * f.width + (f.width - 1 - s)) * 4 + 3]) m++;
      }
    return n ? m / n : 1;
  }
  S.alignOverlap = function (frames, opts) {
    opts = opts || {};
    // symmetric objects (a spinning ring) stay centred: overlap would glue thin frames to the rim
    if (frames.length > 1 && frames.filter((f) => symmetry(f) >= 0.85).length >= frames.length * 0.8) return frames.map(() => ({ dx: 0, dy: 0 }));
    const out = [{ dx: 0, dy: 0 }];
    const RY = opts.vertical ? opts.rangeY || 8 : 0;
    for (let i = 1; i < frames.length; i++) {
      const cur = frames[i];
      const pts = [];
      for (let t = 0; t < cur.height; t++)
        for (let s = 0; s < cur.width; s++) {
          const k = (t * cur.width + s) * 4;
          if (cur.data[k + 3] > 0) pts.push(s, t, k);
        }
      const nCur = pts.length / 3;
      const range = (ref) => opts.range || Math.ceil(Math.max(ref.width, cur.width) / 2) + 2;
      const prev = frames[i - 1];
      const chain = bestShift(prev, out[i - 1], cur, pts, range(prev), RY);
      const first = i > 1 ? bestShift(frames[0], out[0], cur, pts, range(frames[0]), RY) : chain;
      let pick = chain;
      if (i > 1 && first.score >= nCur * 0.25 && first.score >= chain.score * 0.7) pick = first;
      // Too different to register (e.g. a ball pose after a standing pose): keep feet alignment.
      if (pick.score < nCur * 0.25) out.push({ dx: 0, dy: 0 });
      else out.push({ dx: pick.dx, dy: pick.dy });
    }
    return out;
  };

  S._internal = { buildFg, dilate, label, compStats };
  root.SR = root.SR || {};
  root.SR.slicer = S;
  if (typeof module !== 'undefined') module.exports = S;
})(typeof window !== 'undefined' ? window : globalThis);
