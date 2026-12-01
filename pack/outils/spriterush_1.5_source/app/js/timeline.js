/* SpriteRush — timeline widget (canvas): camera, actors (anims, keys, effects), scene effects, sounds, backgrounds. */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const UI = SR.ui;
  const el = U.el;

  const LABEL_W = 156, RULER_H = 26;
  const COLORS = {
    bg: '#1f1b36', row: '#252041', rowAlt: '#221e3c', line: '#342e5a', text: '#ece8ff', dim: '#a39ccb', faint: '#6e6796',
    playhead: '#ffd23f', key: '#ff4f6d', keySel: '#ffd23f', cam: '#4cc2ff', end: 'rgba(10,8,20,.55)',
    cat: { combat: '#ff8a3c', sol: '#c9b28f', ecran: '#b07bff', temps: '#ffd23f' },
    afx: { afterimage: '#4cc2ff', flash: '#ffffff', shake: '#ff9a3c', blink: '#9aa0c8', tint: '#ff4f6d', aura: '#ffd23f' },
    audio: '#5be38a', layer: '#6f86d9',
  };
  const ANIM_COLS = ['#3f5bb5', '#7a3fb5', '#2f8f7a', '#a8572f', '#8f2f5a', '#4f7f2f', '#2f6fa8', '#8a7a2f'];
  const animColor = (id) => ANIM_COLS[U.hash(id) % ANIM_COLS.length];

  class Timeline {
    constructor(host) {
      this.host = host;
      this.ppf = 8; // pixels per frame
      this.sx = 0; // horizontal scroll (px)
      this.sy = 0; // vertical scroll (px)
      this.canvas = el('canvas.tl-canvas');
      host.appendChild(this.canvas);
      this.ctx = this.canvas.getContext('2d');
      this.base = document.createElement('canvas'); // everything but the play head, redrawn only when needed
      this.baseKey = '';
      this.rows = [];
      this.dirty = true;
      this.drag = null;
      this.bind();
      this.size = UI.watchSize(host, () => this.redraw());
    }
    get scene() {
      return SR.store.project.scene;
    }
    // content changed (keys, effects, selection, zoom...)
    redraw() {
      this.dirty = true;
      this.schedule();
    }
    // only the play head moved (playback, scrubbing): no need to redraw the rows
    redrawHead() {
      this.schedule();
    }
    schedule() {
      if (!this.raf) this.raf = requestAnimationFrame(() => { this.raf = 0; this.draw(); });
    }
    fx(f) {
      return LABEL_W + f * this.ppf - this.sx;
    }
    frameAt(x) {
      return Math.round((x - LABEL_W + this.sx) / this.ppf);
    }

    buildRows() {
      const sc = this.scene;
      const rows = [];
      rows.push({ kind: 'camera', label: 'Caméra', h: 24 });
      for (const a of sc.actors) rows.push({ kind: 'actor', id: a.id, label: a.name, h: 44, actor: a });
      // pack effects into lanes
      const lanes = [];
      const items = sc.fx.slice().sort((a, b) => a.f - b.f);
      const laneOf = new Map();
      for (const it of items) {
        let li = lanes.findIndex((end) => end <= it.f);
        if (li < 0) {
          lanes.push(0);
          li = lanes.length - 1;
        }
        lanes[li] = it.f + Math.max(it.dur, Math.ceil(70 / this.ppf));
        laneOf.set(it.id, li);
      }
      const nFx = Math.max(1, lanes.length);
      for (let i = 0; i < nFx; i++) rows.push({ kind: 'fx', lane: i, label: i === 0 ? 'Effets' : '', h: 24 });
      this.fxLane = laneOf;
      const alanes = [];
      const alaneOf = new Map();
      for (const it of sc.audio.slice().sort((a, b) => a.f - b.f)) {
        let li = alanes.findIndex((end) => end <= it.f);
        if (li < 0) {
          alanes.push(0);
          li = alanes.length - 1;
        }
        alanes[li] = it.f + Math.max(it.dur || 1, 4);
        alaneOf.set(it.id, li);
      }
      const nA = Math.max(1, alanes.length);
      for (let i = 0; i < nA; i++) rows.push({ kind: 'audio', lane: i, label: i === 0 ? 'Sons' : '', h: 26 });
      this.audioLane = alaneOf;
      for (const l of sc.layers) rows.push({ kind: 'layer', id: l.id, label: l.name, h: 18, layer: l });
      let y = RULER_H - this.sy;
      for (const r of rows) {
        r.y = y;
        y += r.h;
      }
      this.contentH = y + this.sy - RULER_H;
      this.rows = rows;
      return rows;
    }

    draw() {
      const W = Math.round(this.size.w), H = Math.round(this.size.h);
      if (!W || !H) return;
      const dpr = UI.fitCanvas(this.canvas, W, H);
      this.W = W;
      this.H = H;
      this.sy = U.clamp(this.sy, 0, Math.max(0, (this.contentH || 0) - (H - RULER_H) + 8));
      const key = W + 'x' + H + '@' + dpr + ':' + this.ppf + ':' + this.sx + ':' + this.sy;
      if (this.dirty || key !== this.baseKey) {
        const b = this.base;
        if (b.width !== this.canvas.width || b.height !== this.canvas.height) {
          b.width = this.canvas.width;
          b.height = this.canvas.height;
        }
        const bc = b.getContext('2d');
        bc.setTransform(dpr, 0, 0, dpr, 0, 0);
        bc.imageSmoothingEnabled = false;
        this.drawBase(bc, W, H);
        this.baseKey = key;
        this.dirty = false;
      }
      const c = this.ctx;
      c.setTransform(1, 0, 0, 1, 0, 0);
      c.drawImage(this.base, 0, 0);
      c.setTransform(dpr, 0, 0, dpr, 0, 0);
      const sc = this.scene;
      // header of label column (current frame)
      c.fillStyle = '#17142b';
      c.fillRect(0, 0, LABEL_W, RULER_H - 1);
      c.fillStyle = COLORS.dim;
      c.font = '600 11px "Segoe UI", system-ui, sans-serif';
      c.textBaseline = 'middle';
      c.fillText('f ' + UI.state.f + ' · ' + (UI.state.f / sc.fps).toFixed(2) + ' s', 10, 13);
      // playhead
      const px = Math.round(this.fx(UI.state.f));
      if (px >= LABEL_W && px <= W) {
        c.fillStyle = COLORS.playhead;
        c.fillRect(px, RULER_H - 2, 1, H);
        c.beginPath();
        c.moveTo(px - 5, 2);
        c.lineTo(px + 6, 2);
        c.lineTo(px + 6, 12);
        c.lineTo(px + 0.5, 18);
        c.lineTo(px - 5, 12);
        c.closePath();
        c.fill();
      }
    }
    drawBase(c, W, H) {
      const sc = this.scene;
      const rows = this.buildRows();
      c.fillStyle = COLORS.bg;
      c.fillRect(0, 0, W, H);
      const sel = UI.state.sel;
      const f0 = Math.max(0, this.frameAt(LABEL_W) - 1), f1 = this.frameAt(W) + 1;
      c.font = '11px "Segoe UI", system-ui, sans-serif';
      c.textBaseline = 'middle';
      // rows
      rows.forEach((r, i) => {
        if (r.y + r.h < RULER_H || r.y > H) return;
        const isSel = (r.kind === 'actor' && sel.kind === 'actor' && sel.id === r.id) || (r.kind === 'camera' && sel.kind === 'camera') || (r.kind === 'layer' && sel.kind === 'layer' && sel.id === r.id);
        c.fillStyle = isSel ? '#2d2752' : i % 2 ? COLORS.rowAlt : COLORS.row;
        c.fillRect(0, r.y, W, r.h);
        c.fillStyle = COLORS.line;
        c.fillRect(0, r.y + r.h - 1, W, 1);
      });
      // scene end shade
      const xe = this.fx(sc.len);
      if (xe < W) {
        c.fillStyle = COLORS.end;
        c.fillRect(Math.max(LABEL_W, xe), RULER_H, W - Math.max(LABEL_W, xe), H - RULER_H);
      }
      // second grid lines
      c.fillStyle = 'rgba(255,255,255,.04)';
      for (let f = Math.ceil(f0 / sc.fps) * sc.fps; f <= f1; f += sc.fps) c.fillRect(Math.round(this.fx(f)), RULER_H, 1, H - RULER_H);

      c.save();
      c.beginPath();
      c.rect(LABEL_W, RULER_H, W - LABEL_W, H - RULER_H);
      c.clip();
      for (const r of rows) {
        if (r.y + r.h < RULER_H || r.y > H) continue;
        if (r.kind === 'camera') this.drawKeys(c, r, SR.ops.cameraKeyFrames(sc), COLORS.cam, sel.kind === 'camera' ? sel.key : null);
        else if (r.kind === 'actor') this.drawActor(c, r, sel);
        else if (r.kind === 'fx') this.drawFxLane(c, r, sel);
        else if (r.kind === 'audio') this.drawAudioLane(c, r, sel);
        else if (r.kind === 'layer') this.drawLayer(c, r, sel);
      }
      c.restore();

      // labels column
      c.fillStyle = '#1b1830';
      c.fillRect(0, RULER_H, LABEL_W, H - RULER_H);
      for (const r of rows) {
        if (r.y + r.h < RULER_H || r.y > H || !r.label) continue;
        const isSel = (r.kind === 'actor' && sel.kind === 'actor' && sel.id === r.id) || (r.kind === 'camera' && sel.kind === 'camera');
        c.fillStyle = isSel ? '#ffd23f' : r.kind === 'actor' ? COLORS.text : COLORS.dim;
        c.font = (r.kind === 'actor' ? '600 ' : '') + '12px "Segoe UI", system-ui, sans-serif';
        const ty = r.y + (r.kind === 'actor' ? 14 : r.h / 2);
        c.fillText(this.ellipsis(c, r.label, LABEL_W - 26), 22, ty);
        c.fillStyle = r.kind === 'camera' ? COLORS.cam : r.kind === 'actor' ? '#ff4f6d' : r.kind === 'fx' ? '#ff8a3c' : r.kind === 'audio' ? COLORS.audio : COLORS.layer;
        c.fillRect(9, ty - 3, 6, 6);
        if (r.kind === 'actor') {
          const ch = SR.store.char(r.actor.char);
          c.fillStyle = COLORS.faint;
          c.font = '11px "Segoe UI", system-ui, sans-serif';
          c.fillText(this.ellipsis(c, ch ? ch.name : '?', LABEL_W - 26), 22, r.y + 31);
        }
      }
      c.fillStyle = COLORS.line;
      c.fillRect(LABEL_W - 1, RULER_H, 1, H - RULER_H);

      // ruler
      c.fillStyle = '#17142b';
      c.fillRect(0, 0, W, RULER_H);
      const steps = [1, 2, 3, 5, 10, 15, 30, 60, 90, 150, 300, 600, 1800];
      let st = steps.find((s) => s * this.ppf >= 46) || 1800;
      if (st >= 10 && st % sc.fps && st > sc.fps / 2) st = steps.find((s) => s >= st && s % sc.fps === 0) || st;
      c.font = '10px "Segoe UI", system-ui, sans-serif';
      c.fillStyle = COLORS.dim;
      for (let f = Math.floor(f0 / st) * st; f <= f1; f += st) {
        const x = Math.round(this.fx(f));
        if (x < LABEL_W) continue;
        c.fillStyle = COLORS.faint;
        c.fillRect(x, RULER_H - 8, 1, 8);
        c.fillStyle = COLORS.dim;
        const lab = f % sc.fps === 0 ? f / sc.fps + 's' : String(f);
        c.fillText(lab, x + 3, 9);
      }
      const minor = Math.max(1, Math.round(st / 5));
      c.fillStyle = 'rgba(163,156,203,.35)';
      for (let f = Math.floor(f0 / minor) * minor; f <= f1; f += minor) {
        const x = Math.round(this.fx(f));
        if (x >= LABEL_W) c.fillRect(x, RULER_H - 4, 1, 4);
      }
      c.fillStyle = COLORS.line;
      c.fillRect(0, RULER_H - 1, W, 1);
      // header of label column (its text is drawn with the play head)
      c.fillStyle = '#17142b';
      c.fillRect(0, 0, LABEL_W, RULER_H - 1);
    }
    // text cut with "…" to fit (binary search, remembered per font/text/width)
    ellipsis(c, s, w) {
      const key = c.font + '|' + s + '|' + Math.round(w);
      const memo = this.ellMemo || (this.ellMemo = new Map());
      let r = memo.get(key);
      if (r != null) return r;
      if (c.measureText(s).width <= w) r = s;
      else {
        let lo = 0, hi = s.length;
        while (lo < hi) {
          const mid = (lo + hi + 1) >> 1;
          if (c.measureText(s.slice(0, mid) + '…').width <= w) lo = mid;
          else hi = mid - 1;
        }
        r = (lo ? s.slice(0, lo) : s.slice(0, 1)) + '…';
      }
      if (memo.size > 2000) memo.clear();
      memo.set(key, r);
      return r;
    }
    diamond(c, x, y, r, col, hollow) {
      c.fillStyle = col;
      for (let i = -r; i <= r; i++) {
        const w = r - Math.abs(i);
        if (hollow && Math.abs(i) !== r) {
          c.fillRect(x - w, y + i, 1, 1);
          c.fillRect(x + w, y + i, 1, 1);
        } else c.fillRect(x - w, y + i, w * 2 + 1, 1);
      }
    }
    drawKeys(c, r, frames, col, selF) {
      const y = Math.round(r.y + r.h / 2);
      for (const f of frames) {
        const x = Math.round(this.fx(f));
        if (x < LABEL_W - 6 || x > this.W + 6) continue;
        this.diamond(c, x, y, 5, '#120f22');
        this.diamond(c, x, y, 4, f === selF ? COLORS.keySel : col);
      }
    }
    drawActor(c, r, sel) {
      const a = r.actor;
      const sc = this.scene;
      const isSel = sel.kind === 'actor' && sel.id === a.id;
      // visibility range
      if (a.from > 0) {
        c.fillStyle = 'rgba(0,0,0,.35)';
        c.fillRect(this.fx(0), r.y, this.fx(a.from) - this.fx(0), r.h - 1);
      }
      if (a.to != null && a.to !== '') {
        c.fillStyle = 'rgba(0,0,0,.35)';
        c.fillRect(this.fx(a.to + 1), r.y, this.W, r.h - 1);
      }
      // anim segments
      const ks = a.anims.slice().sort((p, q) => p.f - q.f);
      ks.forEach((k, i) => {
        const fEnd = i + 1 < ks.length ? ks[i + 1].f : Math.max(sc.len, k.f + 1);
        const x0 = this.fx(i === 0 ? Math.min(k.f, 0) : k.f), x1 = this.fx(fEnd);
        if (x1 < LABEL_W || x0 > this.W) return;
        const an = k.mode === 'sprite' || k.mode === 'rig' ? null : SR.store.anim(k.anim);
        c.fillStyle = an ? animColor(an.id) : k.mode === 'sprite' ? '#7a6a3a' : k.mode === 'rig' ? '#3a6a5a' : '#444';
        c.globalAlpha = 0.55;
        c.fillRect(Math.round(x0), r.y + 20, Math.round(x1 - x0) - 1, 14);
        c.globalAlpha = 1;
        c.fillStyle = '#ece8ff';
        c.fillRect(Math.round(this.fx(k.f)), r.y + 20, 2, 14);
        c.font = '10px "Segoe UI", system-ui, sans-serif';
        c.fillStyle = '#f4f0ff';
        const label = k.mode === 'sprite' ? 'Sprite fixe' : k.mode === 'rig' ? 'Pantin' : (an ? an.name : '?') + (k.mode === 'hold' ? ' (figée)' : k.loop === 'once' ? ' ·1×' : '');
        const tx = Math.max(this.fx(k.f) + 5, LABEL_W + 4);
        if (x1 - tx > 18) c.fillText(this.ellipsis(c, label, x1 - tx - 4), tx, r.y + 27.5);
      });
      // keys
      const frames = SR.ops.actorKeyFrames(a);
      const y = r.y + 10;
      c.fillStyle = 'rgba(255,79,109,.25)';
      c.fillRect(LABEL_W, y, this.W, 1);
      for (const f of frames) {
        const x = Math.round(this.fx(f));
        if (x < LABEL_W - 6 || x > this.W + 6) continue;
        this.diamond(c, x, y, 5, '#120f22');
        this.diamond(c, x, y, 4, isSel && sel.key === f ? COLORS.keySel : COLORS.key);
      }
      // actor effects
      for (const x of a.fx) {
        const x0 = this.fx(x.f), x1 = this.fx(x.f + x.dur);
        if (x1 < LABEL_W || x0 > this.W) continue;
        c.fillStyle = COLORS.afx[x.type] || '#fff';
        c.globalAlpha = isSel && sel.afx === x.id ? 1 : 0.8;
        c.fillRect(Math.round(x0), r.y + 36, Math.max(2, Math.round(x1 - x0) - 1), 5);
        c.globalAlpha = 1;
        if (isSel && sel.afx === x.id) {
          c.strokeStyle = '#ffd23f';
          c.strokeRect(Math.round(x0) - 0.5, r.y + 35.5, Math.max(2, Math.round(x1 - x0)), 6);
        }
      }
    }
    fxRect(r, it) {
      const x0 = this.fx(it.f), x1 = this.fx(it.f + it.dur);
      return { x: Math.round(x0), y: r.y + 3, w: Math.max(4, Math.round(x1 - x0) - 1), h: r.h - 6 };
    }
    drawFxLane(c, r, sel) {
      for (const it of this.scene.fx) {
        if (this.fxLane.get(it.id) !== r.lane) continue;
        const def = SR.fx.types[it.type];
        const b = this.fxRect(r, it);
        if (b.x + b.w < LABEL_W || b.x > this.W) continue;
        const col = COLORS.cat[def ? def.cat : 'combat'] || '#888';
        c.fillStyle = col;
        c.globalAlpha = 0.85;
        c.fillRect(b.x, b.y, b.w, b.h);
        c.globalAlpha = 1;
        if (it.type === 'hitstop') {
          c.fillStyle = 'rgba(0,0,0,.35)';
          for (let k = 0; k < b.w; k += 6) c.fillRect(b.x + k, b.y, 3, b.h);
        }
        c.fillStyle = '#1c1930';
        c.font = '600 10px "Segoe UI", system-ui, sans-serif';
        const lab = def ? def.label + (it.type === 'text' ? ' « ' + ((it.p && it.p.text) || '') + ' »' : '') : it.type;
        if (b.w > 16) c.fillText(this.ellipsis(c, lab, b.w - 6), Math.max(b.x + 4, LABEL_W + 2), b.y + b.h / 2 + 0.5);
        if (sel.kind === 'fx' && sel.id === it.id) {
          c.strokeStyle = '#ffd23f';
          c.lineWidth = 2;
          c.strokeRect(b.x - 1, b.y - 1, b.w + 2, b.h + 2);
          c.lineWidth = 1;
        }
      }
    }
    drawAudioLane(c, r, sel) {
      const sc = this.scene;
      for (const it of sc.audio) {
        if (this.audioLane.get(it.id) !== r.lane) continue;
        const b = this.fxRect(r, it);
        if (b.x + b.w < LABEL_W || b.x > this.W) continue;
        c.fillStyle = '#1f5a3a';
        c.fillRect(b.x, b.y, b.w, b.h);
        const pk = SR.audio.peaks(it.snd, 400);
        const snd = SR.store.project.sounds[it.snd];
        if (pk && snd) {
          c.fillStyle = COLORS.audio;
          const secPerPx = 1 / (this.ppf * sc.fps);
          for (let x = 0; x < b.w; x++) {
            const t = (it.off || 0) + x * secPerPx;
            const i = Math.floor((t / snd.duration) * pk.length);
            if (i >= pk.length) break;
            const h = Math.max(1, pk[i] * (b.h - 4));
            c.fillRect(b.x + x, b.y + (b.h - h) / 2, 1, h);
          }
        }
        c.fillStyle = '#eafff1';
        c.font = '10px "Segoe UI", system-ui, sans-serif';
        if (b.w > 20) c.fillText(this.ellipsis(c, snd ? snd.name : 'son', b.w - 6), Math.max(b.x + 4, LABEL_W + 2), b.y + 7);
        if (sel.kind === 'audio' && sel.id === it.id) {
          c.strokeStyle = '#ffd23f';
          c.lineWidth = 2;
          c.strokeRect(b.x - 1, b.y - 1, b.w + 2, b.h + 2);
          c.lineWidth = 1;
        }
      }
    }
    layerRange(l) {
      const sc = this.scene;
      const a = l.from != null && l.from !== '' ? l.from : 0;
      const b = l.to != null && l.to !== '' ? l.to + 1 : sc.len;
      return [a, b];
    }
    drawLayer(c, r, sel) {
      const l = r.layer;
      const [a, b] = this.layerRange(l);
      const x0 = this.fx(a), x1 = this.fx(b);
      c.fillStyle = COLORS.layer;
      c.globalAlpha = l.hidden ? 0.25 : 0.6;
      c.fillRect(Math.round(x0), r.y + 4, Math.round(x1 - x0), r.h - 8);
      c.globalAlpha = 1;
      if (sel.kind === 'layer' && sel.id === l.id) {
        c.strokeStyle = '#ffd23f';
        c.strokeRect(Math.round(x0) - 0.5, r.y + 3.5, Math.round(x1 - x0) + 1, r.h - 7);
      }
    }

    /* ---------- hit testing ---------- */
    rowAt(y) {
      return this.rows.find((r) => y >= r.y && y < r.y + r.h) || null;
    }
    hit(x, y) {
      if (y < RULER_H) return { type: 'ruler' };
      const r = this.rowAt(y);
      if (!r) return { type: 'empty' };
      if (x < LABEL_W) return { type: 'label', row: r };
      const sc = this.scene;
      const near = (f) => Math.abs(this.fx(f) - x) <= 6;
      if (r.kind === 'camera') {
        const f = SR.ops.cameraKeyFrames(sc).find(near);
        if (f != null) return { type: 'camkey', row: r, f };
        return { type: 'row', row: r };
      }
      if (r.kind === 'actor') {
        const a = r.actor;
        const ly = y - r.y;
        if (ly < 18) {
          const f = SR.ops.actorKeyFrames(a).find(near);
          if (f != null) return { type: 'key', row: r, actor: a, f };
        }
        if (ly >= 34) {
          for (let i = a.fx.length - 1; i >= 0; i--) {
            const it = a.fx[i];
            const x0 = this.fx(it.f), x1 = this.fx(it.f + it.dur);
            if (x >= x0 - 2 && x <= x1 + 2) return { type: 'afx', row: r, actor: a, item: it, edge: x > x1 - 5 && x1 - x0 > 8 ? 'end' : null };
          }
        }
        if (ly >= 18 && ly < 36) {
          const k = a.anims.find((k) => Math.abs(this.fx(k.f) - x) <= 4);
          if (k) return { type: 'animkey', row: r, actor: a, key: k };
          const ks = a.anims.slice().sort((p, q) => p.f - q.f);
          const f = this.frameAt(x);
          let seg = null;
          for (const k2 of ks) if (k2.f <= f) seg = k2;
          return { type: 'animseg', row: r, actor: a, key: seg || ks[0] };
        }
        return { type: 'row', row: r, actor: a };
      }
      if (r.kind === 'fx') {
        for (let i = sc.fx.length - 1; i >= 0; i--) {
          const it = sc.fx[i];
          if (this.fxLane.get(it.id) !== r.lane) continue;
          const b = this.fxRect(r, it);
          if (x >= b.x && x <= b.x + b.w) return { type: 'fx', row: r, item: it, edge: x > b.x + b.w - 6 && b.w > 12 ? 'end' : null };
        }
        return { type: 'row', row: r };
      }
      if (r.kind === 'audio') {
        for (const it of sc.audio) {
          if (this.audioLane.get(it.id) !== r.lane) continue;
          const b = this.fxRect(r, it);
          if (x >= b.x && x <= b.x + b.w) return { type: 'audio', row: r, item: it, edge: x > b.x + b.w - 6 && b.w > 12 ? 'end' : null };
        }
        return { type: 'row', row: r };
      }
      if (r.kind === 'layer') {
        const [a, b] = this.layerRange(r.layer);
        const x0 = this.fx(a), x1 = this.fx(b);
        if (Math.abs(x - x0) <= 5) return { type: 'layeredge', row: r, layer: r.layer, edge: 'from' };
        if (Math.abs(x - x1) <= 5) return { type: 'layeredge', row: r, layer: r.layer, edge: 'to' };
        return { type: 'layer', row: r, layer: r.layer };
      }
      return { type: 'row', row: r };
    }

    /* ---------- interaction ---------- */
    bind() {
      const cv = this.canvas;
      const pos = (e) => {
        const r = cv.getBoundingClientRect();
        return { x: e.clientX - r.left, y: e.clientY - r.top };
      };
      const seek = (x) => SR.bus.emit('ui:seek', U.clamp(this.frameAt(x), 0, Math.max(0, this.scene.len - 1)));
      cv.addEventListener('pointerdown', (e) => {
        const p = pos(e);
        const h = this.hit(p.x, p.y);
        cv.setPointerCapture(e.pointerId);
        UI.closeMenu();
        if (e.button === 2) return;
        const sel = UI.state.sel;
        const select = (s) => SR.bus.emit('ui:select', s);
        if (h.type === 'ruler') {
          this.drag = { kind: 'seek' };
          seek(p.x);
          return;
        }
        if (h.type === 'label') {
          if (h.row.kind === 'actor') select({ kind: 'actor', id: h.row.id });
          else if (h.row.kind === 'camera') select({ kind: 'camera' });
          else if (h.row.kind === 'layer') select({ kind: 'layer', id: h.row.id });
          return;
        }
        if (h.type === 'key') {
          select({ kind: 'actor', id: h.actor.id, key: h.f });
          SR.bus.emit('ui:seek', h.f);
          this.drag = { kind: 'key', actor: h.actor, f: h.f, x0: p.x, orig: U.clone(h.actor.keys) };
          return;
        }
        if (h.type === 'camkey') {
          select({ kind: 'camera', key: h.f });
          SR.bus.emit('ui:seek', h.f);
          this.drag = { kind: 'camkey', f: h.f, x0: p.x, orig: U.clone(this.scene.camera.keys) };
          return;
        }
        if (h.type === 'animkey') {
          select({ kind: 'actor', id: h.actor.id });
          this.drag = { kind: 'animkey', actor: h.actor, key: h.key, x0: p.x, f0: h.key.f };
          return;
        }
        if (h.type === 'afx') {
          select({ kind: 'actor', id: h.actor.id, afx: h.item.id });
          this.drag = { kind: 'item', item: h.item, edge: h.edge, x0: p.x, f0: h.item.f, d0: h.item.dur, label: 'Effet du perso' };
          return;
        }
        if (h.type === 'fx' || h.type === 'audio') {
          select({ kind: h.type, id: h.item.id });
          this.drag = { kind: 'item', item: h.item, edge: h.edge, x0: p.x, f0: h.item.f, d0: h.item.dur, label: h.type === 'fx' ? 'Effet' : 'Son' };
          return;
        }
        if (h.type === 'layeredge' || h.type === 'layer') {
          select({ kind: 'layer', id: h.layer.id });
          const [a, b] = this.layerRange(h.layer);
          this.drag = { kind: 'layer', layer: h.layer, edge: h.type === 'layer' ? 'move' : h.edge, x0: p.x, a, b };
          return;
        }
        if (h.type === 'animseg' || h.type === 'row') {
          if (h.actor && !(sel.kind === 'actor' && sel.id === h.actor.id)) select({ kind: 'actor', id: h.actor.id });
          else if (h.row && h.row.kind === 'camera') select({ kind: 'camera' });
          this.drag = { kind: 'seek' };
          seek(p.x);
        }
      });
      cv.addEventListener('pointermove', (e) => {
        const p = pos(e);
        const d = this.drag;
        if (!d) {
          const h = this.hit(p.x, p.y);
          cv.style.cursor = h.edge || h.type === 'layeredge' ? 'ew-resize' : h.type === 'key' || h.type === 'camkey' || h.type === 'animkey' || h.type === 'fx' || h.type === 'afx' || h.type === 'audio' || h.type === 'layer' ? 'grab' : 'default';
          return;
        }
        const df = Math.round((p.x - (d.x0 || 0)) / this.ppf);
        if (d.kind === 'seek') return seek(p.x);
        if (d.kind === 'key') {
          const nf = Math.max(0, d.f + df);
          if (nf === (d.cur == null ? d.f : d.cur)) return;
          SR.store.begin('Déplacer la clé');
          // always start from the original keys so passing over other keys never deletes them
          SR.store.change('Déplacer la clé', () => {
            d.actor.keys = U.clone(d.orig);
            SR.ops.moveActorKeys(d.actor, d.f, nf, false);
          });
          d.cur = nf;
          SR.bus.emit('ui:select', { kind: 'actor', id: d.actor.id, key: nf });
          SR.bus.emit('ui:seek', nf);
          return;
        }
        if (d.kind === 'camkey') {
          const nf = Math.max(0, d.f + df);
          if (nf === (d.cur == null ? d.f : d.cur)) return;
          SR.store.begin('Déplacer la clé caméra');
          SR.store.change('Déplacer la clé caméra', (pr) => {
            pr.scene.camera.keys = U.clone(d.orig);
            for (const t of Object.values(pr.scene.camera.keys)) {
              const k = SR.ops.keyAt(t, d.f);
              if (!k) continue;
              SR.ops.removeKey(t, nf);
              k.f = nf;
              t.sort((a, b) => a.f - b.f);
            }
          });
          d.cur = nf;
          SR.bus.emit('ui:select', { kind: 'camera', key: nf });
          SR.bus.emit('ui:seek', nf);
          return;
        }
        if (d.kind === 'animkey') {
          const nf = Math.max(0, d.f0 + df);
          if (nf === d.key.f) return;
          if (d.actor.anims.some((k) => k !== d.key && k.f === nf)) return;
          SR.store.begin('Déplacer l’animation');
          SR.store.change('Déplacer l’animation', () => {
            d.key.f = nf;
            d.actor.anims.sort((a, b) => a.f - b.f);
          });
          return;
        }
        if (d.kind === 'item') {
          SR.store.begin(d.label);
          SR.store.change(d.label, () => {
            if (d.edge === 'end') d.item.dur = Math.max(1, d.d0 + df);
            else d.item.f = Math.max(0, d.f0 + df);
            SR.ops.ensureLen(this.scene, d.item.f + d.item.dur - 1);
          });
          return;
        }
        if (d.kind === 'layer') {
          SR.store.begin('Durée du fond');
          SR.store.change('Durée du fond', () => {
            const l = d.layer;
            if (d.edge === 'from') l.from = U.clamp(d.a + df, 0, d.b - 1) || null;
            else if (d.edge === 'to') l.to = Math.max(d.a, d.b - 1 + df) >= this.scene.len - 1 ? null : Math.max(d.a, d.b - 1 + df);
            else {
              const len = d.b - d.a;
              const na = Math.max(0, d.a + df);
              l.from = na || null;
              l.to = na + len - 1 >= this.scene.len - 1 ? null : na + len - 1;
            }
          });
        }
      });
      const up = () => {
        if (this.drag && this.drag.kind !== 'seek') SR.store.end();
        this.drag = null;
      };
      cv.addEventListener('pointerup', up);
      cv.addEventListener('pointercancel', up);
      cv.addEventListener('dblclick', (e) => {
        const p = pos(e);
        const h = this.hit(p.x, p.y);
        if (h.type === 'row' && h.actor) {
          const f = U.clamp(this.frameAt(p.x), 0, this.scene.len - 1);
          SR.store.change('Clé', () => SR.ops.pinActor(h.actor, f));
          SR.bus.emit('ui:select', { kind: 'actor', id: h.actor.id, key: f });
        } else if (h.type === 'animseg') SR.bus.emit('ui:animMenu', { actor: h.actor, f: this.frameAt(p.x), x: e.clientX, y: e.clientY });
        else if (h.type === 'label' && h.row.kind === 'actor') SR.bus.emit('ui:renameActor', h.row.actor);
      });
      cv.addEventListener('contextmenu', (e) => {
        e.preventDefault();
        const p = pos(e);
        SR.bus.emit('ui:timelineMenu', { hit: this.hit(p.x, p.y), f: U.clamp(this.frameAt(p.x), 0, this.scene.len - 1), x: e.clientX, y: e.clientY });
      });
      cv.addEventListener('wheel', (e) => {
        e.preventDefault();
        const p = pos(e);
        if (e.ctrlKey || e.metaKey) {
          const fAt = (p.x - LABEL_W + this.sx) / this.ppf;
          this.ppf = U.clamp(this.ppf * (e.deltaY < 0 ? 1.2 : 1 / 1.2), 1, 48);
          this.sx = Math.max(0, fAt * this.ppf - (p.x - LABEL_W));
        } else if (e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) {
          this.sx = Math.max(0, this.sx + (e.deltaX || e.deltaY));
        } else this.sy = Math.max(0, this.sy + e.deltaY * 0.6);
        this.redraw();
      }, { passive: false });
    }
    // keep the playhead visible during playback
    follow(f) {
      const x = this.fx(f);
      if (x > this.W - 40) this.sx = Math.max(0, f * this.ppf - (this.W - LABEL_W) * 0.25);
      else if (x < LABEL_W) this.sx = Math.max(0, f * this.ppf - 20);
    }
    zoomToFit() {
      const w = (this.W || this.size.w || this.host.clientWidth) - LABEL_W - 20;
      this.ppf = U.clamp(w / Math.max(1, this.scene.len), 1, 48);
      this.sx = 0;
      this.redraw();
    }
  }
  SR.Timeline = Timeline;
  Timeline.animColor = animColor;
})();
