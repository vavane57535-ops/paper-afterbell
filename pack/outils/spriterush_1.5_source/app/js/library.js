/* SpriteRush — library operations: characters, animations, sprites (shared by UI and API). */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const L = (SR.lib = {});
  const store = () => SR.store;

  // Build (or extend) a character from a slicing analysis. Must be called inside store.change().
  // sheet: canvas, an: analysis, o: { name, charId, fps, align: 'auto'|'feet', groups (override), sheetSrc }
  L.importAnalysis = function (sheet, an, o) {
    o = o || {};
    const p = store().project;
    const ctx = sheet.getContext('2d', { willReadFrequently: true });
    const img = ctx.getImageData(0, 0, sheet.width, sheet.height);
    let char = o.charId ? store().char(o.charId) : null;
    if (!char) {
      char = { id: U.uid('chr'), name: o.name || 'Perso ' + (p.chars.length + 1), sheet: null, sprites: [], anims: [] };
      p.chars.push(char);
    }
    char.sheet = store().addImageCanvas(sheet, o.sheetSrc);
    const map = new Map();
    const groups = o.groups || an.groups;
    const used = new Set();
    groups.forEach((g) => g.ids.forEach((id) => used.add(id)));
    // keep every detected sprite (unused ones stay available in the sprite picker)
    const ordered = an.sprites.slice().sort((a, b) => (used.has(b.id) - used.has(a.id)) || a.y - b.y || a.x - b.x);
    for (const sp of ordered) {
      const raw = SR.slicer.extractData(img, an, sp);
      const t = SR.slicer.trim(raw);
      if (!t) continue;
      const c = U.canvas(t.width, t.height);
      c.getContext('2d').putImageData(new ImageData(t.data, t.width, t.height), 0, 0);
      const imgId = store().addImageCanvas(c);
      const s = {
        id: U.uid('spr'), img: imgId, w: t.width, h: t.height,
        px: sp.px != null ? sp.px - t.ox : Math.floor(t.width / 2),
        py: sp.py != null ? sp.py - t.oy : t.height,
        sx: sp.x + t.ox, sy: sp.y + t.oy,
      };
      char.sprites.push(s);
      map.set(sp.id, s.id);
    }
    const created = [];
    const preAligned = new Set();
    groups.forEach((g, i) => {
      const frames = [];
      g.ids.forEach((id, k) => {
        if (map.has(id)) frames.push({ sprite: map.get(id), dur: (g.durs && g.durs[k]) || 1, dx: 0, dy: 0 });
      });
      if (!frames.length) return;
      // automatic names keep counting when a sheet is added to an existing character
      let name = g.name && !/^Anim \d+$/.test(g.name) ? g.name : 'Anim ' + (char.anims.length + 1);
      if (char.anims.some((a) => a.name === name)) name += ' (2)';
      const anim = { id: U.uid('anm'), name, fps: o.fps || 12, loop: 'loop', frames };
      // offsets already computed in the background during the slicing (same method)
      if (o.align !== 'feet' && g.offs && g.offsKey === g.ids.join(',') && g.offs.length === frames.length) {
        frames.forEach((f, k) => (f.dx = g.offs[k]));
        preAligned.add(anim);
      }
      char.anims.push(anim);
      created.push(anim);
    });
    store().reindex();
    if (o.align !== 'feet') for (const a of created) if (!preAligned.has(a)) L.alignAnim(a, 'auto');
    return { char, anims: created };
  };

  function frameImageData(fr) {
    const s = store().sprite(fr.sprite);
    const c = s && SR.assets.getImg(s.img);
    if (!c) return null;
    const d = c.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, c.width, c.height);
    return { data: d.data, width: c.width, height: c.height, px: s.px, py: s.py, s };
  }

  // mode: 'feet' (bottom-centre), 'center', 'auto' (overlap, feet stay on the ground), 'auto2d'
  L.alignAnim = function (anim, mode) {
    if (!anim.frames.length) return;
    if (mode === 'feet') {
      anim.frames.forEach((fr) => (fr.dx = fr.dy = 0));
      return;
    }
    if (mode === 'center') {
      const hs = anim.frames.map((fr) => (store().sprite(fr.sprite) || { h: 0 }).h);
      const H = Math.max(...hs);
      anim.frames.forEach((fr, i) => {
        fr.dx = 0;
        fr.dy = Math.round((hs[i] - H) / 2);
      });
      return;
    }
    const datas = anim.frames.map(frameImageData);
    if (datas.some((d) => !d)) return;
    const offs = SR.slicer.alignOverlap(datas, { vertical: mode === 'auto2d' });
    anim.frames.forEach((fr, i) => {
      fr.dx = offs[i].dx;
      fr.dy = offs[i].dy;
    });
    // re-centre so the average offset is ~0 (keeps the character on its anchor)
    const mean = Math.round(offs.reduce((a, o) => a + o.dx, 0) / offs.length);
    if (mean) anim.frames.forEach((fr) => (fr.dx -= mean));
  };

  L.newAnim = function (char, name, spriteIds, fps) {
    const anim = { id: U.uid('anm'), name: name || 'Anim ' + (char.anims.length + 1), fps: fps || 12, loop: 'loop', frames: (spriteIds || []).map((id) => ({ sprite: id, dur: 1, dx: 0, dy: 0 })) };
    char.anims.push(anim);
    return anim;
  };
  L.duplicateAnim = function (char, anim) {
    const c = U.clone(anim);
    c.id = U.uid('anm');
    c.name = anim.name + ' (copie)';
    const i = char.anims.indexOf(anim);
    char.anims.splice(i + 1, 0, c);
    return c;
  };
  L.deleteAnim = function (char, animId) {
    char.anims = char.anims.filter((a) => a.id !== animId);
    for (const act of store().project.scene.actors) {
      if (act.char !== char.id) continue;
      act.anims = act.anims.filter((k) => k.anim !== animId);
      if (!act.anims.length && char.anims.length) act.anims.push({ f: 0, anim: char.anims[0].id, mode: 'play', frame: 0, speed: 1 });
    }
  };
  L.deleteChar = function (charId) {
    const p = store().project;
    p.chars = p.chars.filter((c) => c.id !== charId);
    p.scene.actors = p.scene.actors.filter((a) => a.char !== charId);
  };
  L.reverseAnim = (anim) => anim.frames.reverse();
  L.makePingPong = function (anim) {
    const n = anim.frames.length;
    for (let i = n - 2; i >= 1; i--) anim.frames.push(U.clone(anim.frames[i]));
  };

  // Sprite tools. Each makes a new sprite (the original stays in the library).
  // op: flipX | flipY | rot90 | rot180 | rot270 | stretch {sx, sy} | outline {color}
  L.SPRITE_OPS = ['flipX', 'flipY', 'rot90', 'rot180', 'rot270', 'stretch', 'outline'];
  L.transformSprite = function (char, spriteId, op, o) {
    o = o || {};
    const s = store().sprite(spriteId);
    const src = s && SR.assets.getImg(s.img);
    if (!src) return null;
    const W = src.width, H = src.height;
    let c, px = s.px, py = s.py;
    const make = (w, h) => {
      c = U.canvas(Math.max(1, w), Math.max(1, h));
      const x = U.ctx2d(c);
      x.imageSmoothingEnabled = false;
      return x;
    };
    if (op === 'flipX') {
      const x = make(W, H);
      x.translate(W, 0);
      x.scale(-1, 1);
      x.drawImage(src, 0, 0);
      px = W - s.px;
    } else if (op === 'flipY') {
      const x = make(W, H);
      x.translate(0, H);
      x.scale(1, -1);
      x.drawImage(src, 0, 0);
      py = H;
    } else if (op === 'rot90' || op === 'rot270' || op === 'rot180') {
      const turn = op === 'rot180' ? 2 : op === 'rot90' ? 1 : 3;
      const x = turn === 2 ? make(W, H) : make(H, W);
      if (turn === 1) {
        x.translate(H, 0);
        x.rotate(Math.PI / 2);
      } else if (turn === 2) {
        x.translate(W, H);
        x.rotate(Math.PI);
      } else {
        x.translate(0, W);
        x.rotate(-Math.PI / 2);
      }
      x.drawImage(src, 0, 0);
      px = Math.floor(c.width / 2);
      py = c.height;
    } else if (op === 'stretch') {
      const kx = U.clamp(Number(o.sx) || 1, 0.1, 8), ky = U.clamp(Number(o.sy) || 1, 0.1, 8);
      const x = make(Math.round(W * kx), Math.round(H * ky));
      x.drawImage(src, 0, 0, c.width, c.height);
      px = Math.round(s.px * kx);
      py = Math.round(s.py * ky);
    } else if (op === 'outline') {
      const x = make(W + 2, H + 2);
      const sil = SR.render.silhouette(s, o.color || '#000000');
      for (const [dx, dy] of [[0, 1], [2, 1], [1, 0], [1, 2]]) x.drawImage(sil, dx, dy);
      x.drawImage(src, 1, 1);
      px = s.px + 1;
      py = s.py + 1;
    } else throw new Error('Outil inconnu : ' + op);
    const imgId = store().addImageCanvas(c);
    const ns = Object.assign({}, s, { id: U.uid('spr'), img: imgId, w: c.width, h: c.height, px, py });
    char.sprites.push(ns);
    return ns;
  };
  // Apply a sprite tool to some frames of an animation (all frames when idxs is null).
  L.transformFrames = function (char, anim, idxs, op, o) {
    o = o || {};
    const cache = new Map();
    const set = idxs ? new Set(idxs) : null;
    anim.frames.forEach((fr, i) => {
      if (set && !set.has(i)) return;
      if (!cache.has(fr.sprite)) cache.set(fr.sprite, L.transformSprite(char, fr.sprite, op, o));
      const ns = cache.get(fr.sprite);
      if (!ns) return;
      fr.sprite = ns.id;
      if (op === 'flipX') fr.dx = -fr.dx;
      if (op === 'stretch') {
        fr.dx = Math.round(fr.dx * (Number(o.sx) || 1));
        fr.dy = Math.round(fr.dy * (Number(o.sy) || 1));
      }
    });
    store().reindex();
  };
  L.flipSprite = (char, spriteId) => L.transformSprite(char, spriteId, 'flipX');
  L.flipAnimSprites = (char, anim) => L.transformFrames(char, anim, null, 'flipX');

  /* ---------- animated GIFs ---------- */
  // Decode an animated GIF into a grid sheet (frames keep their alignment). Returns null for still images.
  L.gifSheet = async function (bytes) {
    if (typeof ImageDecoder === 'undefined') return null;
    let dec = null;
    const frames = [];
    try {
      dec = new ImageDecoder({ data: bytes, type: 'image/gif' });
      await dec.tracks.ready;
      await dec.completed;
      const tr = dec.tracks.selectedTrack;
      const n = tr ? tr.frameCount : 0;
      if (!tr || n < 2) return null;
      for (let i = 0; i < Math.min(n, 240); i++) {
        const r = await dec.decode({ frameIndex: i });
        const vf = r.image;
        const c = U.canvas(vf.displayWidth, vf.displayHeight);
        c.getContext('2d').drawImage(vf, 0, 0);
        frames.push({ canvas: c, ms: Math.max(10, (vf.duration || 100000) / 1000) });
        vf.close();
      }
    } catch (e) {
      console.warn('gif', e);
      return null;
    } finally {
      try {
        if (dec) dec.close();
      } catch (e) {}
    }
    const fw = frames[0].canvas.width, fh = frames[0].canvas.height, gap = 2;
    const cols = Math.max(1, Math.min(frames.length, Math.floor(2048 / (fw + gap))));
    const rows = Math.ceil(frames.length / cols);
    const canvas = U.canvas(cols * (fw + gap) - gap, rows * (fh + gap) - gap);
    const x = canvas.getContext('2d', { willReadFrequently: true });
    frames.forEach((f, i) => x.drawImage(f.canvas, (i % cols) * (fw + gap), Math.floor(i / cols) * (fh + gap)));
    const fps = U.clamp(Math.round(1000 / Math.min(...frames.map((f) => f.ms))), 1, 60);
    return { canvas, cols, fw, fh, gap, fps, ms: frames.map((f) => f.ms), grid: { cw: fw, ch: fh, ox: 0, oy: 0, gx: gap, gy: gap } };
  };
  // After a grid analysis of a GIF sheet: one animation in frame order, with each frame's hold.
  L.gifGroups = function (an, g) {
    if (!an.sprites.length) return;
    const idx = (sp) => Math.round(sp.clip.y / (g.fh + g.gap)) * g.cols + Math.round(sp.clip.x / (g.fw + g.gap));
    const list = an.sprites.slice().sort((a, b) => idx(a) - idx(b));
    const unit = 1000 / g.fps;
    an.groups = [{ name: 'Anim 1', ids: list.map((sp) => sp.id), durs: list.map((sp) => Math.max(1, Math.round((g.ms[idx(sp)] || unit) / unit))) }];
  };

  // A new sprite of a character from a picture (canvas); px/py = its pivot. Inside store.change().
  L.addSprite = function (char, canvas, px, py) {
    const imgId = store().addImageCanvas(canvas);
    const s = { id: U.uid('spr'), img: imgId, w: canvas.width, h: canvas.height, px: px != null ? Number(px) : Math.floor(canvas.width / 2), py: py != null ? Number(py) : canvas.height };
    char.sprites.push(s);
    return s;
  };
  // Cut a rectangle [x, y, w, h] out of a canvas (a parts sheet) as a new sprite.
  L.spriteFromRect = function (char, sheet, rect, pivot) {
    const [x, y, w, h] = rect.map(Number);
    const c = U.canvas(w, h);
    c.getContext('2d').drawImage(sheet, -x, -y);
    return L.addSprite(char, c, pivot ? pivot[0] : null, pivot ? pivot[1] : null);
  };

  L.summary = function () {
    return store().project.chars.map((c) => ({
      id: c.id, name: c.name, sprites: c.sprites.length, facesLeft: !!c.facesLeft,
      anims: c.anims.map((a) => ({ id: a.id, name: a.name, frames: a.frames.length, fps: a.fps, loop: a.loop, seconds: +SR.render.animLength(a).toFixed(2) })),
    }));
  };
})();
