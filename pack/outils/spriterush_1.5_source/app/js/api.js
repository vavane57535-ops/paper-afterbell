/* SpriteRush — automation API ("Mode Claude").
   Every command runs inside the app exactly like a user action (undo works, the UI updates live).
   Transport: the desktop app exposes POST http://127.0.0.1:<port>/api  { "cmd": "...", "args": {...} }
   (or an array of such objects, executed in order). */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const store = () => SR.store;
  const scene = () => SR.store.project.scene;
  const API = (SR.api = { commands: {} });

  /* ---------- host file access (Electron, headless runner or plain browser) ---------- */
  SR.host = SR.host || {
    async readFile(path) {
      if (window.native) return new Uint8Array(await window.native.readFile(path));
      throw new Error('Lecture de fichier impossible hors de l’application de bureau.');
    },
    async writeFile(path, data) {
      if (window.native) return window.native.writeFile(path, data);
      const bytes = typeof data === 'string' ? new TextEncoder().encode(data) : data;
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([bytes]));
      a.download = U.baseName(path);
      a.click();
      return path;
    },
    async defaultDir() {
      if (window.native) return (await window.native.paths()).exports;
      return '.';
    },
    // Files shipped with the app (demo sheets...)
    async readAsset(rel) {
      if (window.native) return new Uint8Array(await window.native.readAsset(rel));
      const r = await fetch(rel);
      if (!r.ok) throw new Error(rel + ' (' + r.status + ')');
      return new Uint8Array(await r.arrayBuffer());
    },
    join(dir, name) {
      const sep = String(dir).includes('\\') && !String(dir).includes('/') ? '\\' : '/';
      return String(dir).replace(/[\\/]+$/, '') + sep + name;
    },
  };

  function toFrame(v, def) {
    if (v == null || v === '') return def;
    if (typeof v === 'number') return Math.round(v);
    const s = String(v).trim();
    const m = s.match(/^(-?[\d.]+)\s*s$/i);
    if (m) return Math.round(parseFloat(m[1]) * scene().fps);
    const n = Number(s);
    if (!isFinite(n)) throw new Error('Temps invalide : ' + v);
    return Math.round(n);
  }
  function need(args, k) {
    if (args[k] == null || args[k] === '') throw new Error('Argument manquant : ' + k);
    return args[k];
  }
  function getChar(ref) {
    const c = store().findChar(ref);
    if (!c) throw new Error('Perso introuvable : ' + ref + ' (persos : ' + store().project.chars.map((c) => c.name).join(', ') + ')');
    return c;
  }
  function getAnim(char, ref) {
    const a = store().findAnimIn(char, ref);
    if (!a) throw new Error('Animation introuvable : ' + ref + ' (anims de ' + char.name + ' : ' + char.anims.map((a) => a.name).join(', ') + ')');
    return a;
  }
  // a sprite of a character by index (as in char.sheet) or id
  function getSprite(char, ref) {
    const s = typeof ref === 'number' || /^\d+$/.test(String(ref)) ? char.sprites[Number(ref)] : char.sprites.find((x) => x.id === ref);
    if (!s) throw new Error('Sprite introuvable : ' + ref + ' (' + char.name + ' a ' + char.sprites.length + ' sprites, indices 0 à ' + (char.sprites.length - 1) + ')');
    return s;
  }
  const L_OPS = () => SR.lib.SPRITE_OPS.join('|');
  function checkOp(op) {
    if (!SR.lib.SPRITE_OPS.includes(op)) throw new Error('op inconnu : ' + op + ' (' + L_OPS() + ')');
    return op;
  }
  const spriteIndex = (char, id) => (char ? char.sprites.findIndex((s) => s.id === id) : -1);
  function getActor(ref) {
    const a = store().findActor(ref);
    if (!a) throw new Error('Acteur introuvable : ' + ref + ' (acteurs : ' + scene().actors.map((a) => a.name).join(', ') + ')');
    return a;
  }
  function getFx(ref) {
    const f = store().fxItem(ref);
    if (!f) throw new Error('Effet introuvable : ' + ref);
    return f;
  }
  async function outPath(args, fallbackName) {
    if (args.out) return args.out;
    return SR.host.join(await SR.host.defaultDir(), fallbackName);
  }
  async function writeOrReturn(args, bytes, name, mime) {
    if (args.out || args.save) {
      const p = await outPath(args, name);
      await SR.host.writeFile(p, bytes);
      return { path: p, bytes: bytes.length };
    }
    return { dataUrl: U.bytesToDataUrl(bytes, mime || 'image/png'), bytes: bytes.length };
  }
  const actorInfo = (a, f) => {
    const st = SR.render.actorState(a, f || 0);
    const r = SR.render.actorRect(a, f || 0, st);
    const ch = store().char(a.char);
    const pose = st.animKey && st.animKey.mode === 'sprite';
    return {
      id: a.id, name: a.name, char: (ch || {}).name, from: a.from, to: a.to,
      at: {
        f: f || 0, x: +st.x.toFixed(1), y: +st.y.toFixed(1), scale: st.scale, sx: st.sx, sy: st.sy, rot: st.rot, opacity: st.opacity, flip: st.flip, flipY: !!st.flipY,
        anim: pose ? null : st.anim ? st.anim.name : null, sprite: pose ? spriteIndex(ch, st.animKey.sprite) : undefined, frame: st.frameIdx,
        box: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.w), h: Math.round(r.h) }, w: Math.round(r.w), h: Math.round(r.h),
      },
      keys: Object.fromEntries(Object.entries(a.keys).filter(([, v]) => v.length).map(([k, v]) => [k, v.map((x) => [x.f, x.v, x.e])])),
      anims: a.anims.map((k) => (k.mode === 'sprite' ? { f: k.f, sprite: spriteIndex(ch, k.sprite), mode: 'sprite' }
        : k.mode === 'rig' ? { f: k.f, mode: 'rig', ease: k.e || 'smooth', pose: ch && ch.rig ? SR.rig.named(ch.rig, k.pose || {}) : k.pose }
          : { f: k.f, anim: (store().anim(k.anim) || {}).name, mode: k.mode, loop: k.loop || 'auto' })),
      fx: a.fx.map((x) => ({ id: x.id, type: x.type, f: x.f, dur: x.dur })),
    };
  };

  async function loadSheet(args, allowGif) {
    if (args.path) {
      const bytes = await SR.host.readFile(args.path);
      if (allowGif && /\.gif$/i.test(args.path)) {
        const g = await SR.lib.gifSheet(bytes);
        if (g) return { canvas: g.canvas, src: null, name: U.stripExt(U.baseName(args.path)), gif: g };
      }
      const canvas = await U.bytesToCanvas(bytes, U.mimeFromName(args.path));
      const src = /\.png$/i.test(args.path) ? U.bytesToDataUrl(bytes, 'image/png') : null;
      return { canvas, src, name: U.stripExt(U.baseName(args.path)) };
    }
    if (args.dataUrl) return { canvas: await U.dataUrlToCanvas(args.dataUrl), src: null, name: 'Planche' };
    throw new Error('Donne "path" (chemin de l’image) ou "dataUrl".');
  }
  function analyzeCanvas(canvas, options, gif) {
    const img = canvas.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, canvas.width, canvas.height);
    const an = SR.slicer.analyze(img, gif ? Object.assign({}, options || {}, { mode: 'grid', grid: gif.grid }) : options || {});
    if (gif) SR.lib.gifGroups(an, gif);
    // stable index order: groups first, then leftovers
    const order = [];
    const seen = new Set();
    an.groups.forEach((g) => g.ids.forEach((id) => { order.push(id); seen.add(id); }));
    an.sprites.filter((s) => !seen.has(s.id)).sort((a, b) => a.y - b.y || a.x - b.x).forEach((s) => order.push(s.id));
    return { an, img, order };
  }
  async function annotated(canvas, an, order) {
    const S = canvas.width * canvas.height > 1.5e6 ? 1 : 2;
    const out = U.canvas(canvas.width * S, canvas.height * S);
    const c = U.ctx2d(out);
    c.drawImage(canvas, 0, 0, out.width, out.height);
    const byId = new Map(an.sprites.map((s) => [s.id, s]));
    const gi = new Map();
    an.groups.forEach((g, i) => g.ids.forEach((id) => gi.set(id, i)));
    const cols = ['#ffd23f', '#4cc2ff', '#ff4f6d', '#5be38a', '#c25bff', '#ff9a3c'];
    order.forEach((id, i) => {
      const s = byId.get(id);
      const col = gi.has(id) ? cols[gi.get(id) % cols.length] : '#ffffff';
      c.strokeStyle = col;
      c.lineWidth = 1;
      c.strokeRect(s.x * S + 0.5, s.y * S + 0.5, s.w * S - 1, s.h * S - 1);
      c.font = 'bold 10px sans-serif';
      c.textBaseline = 'top';
      const label = String(i);
      const tw = c.measureText(label).width + 3;
      c.fillStyle = col;
      c.fillRect(s.x * S, s.y * S, tw, 11);
      c.fillStyle = '#000';
      c.fillText(label, s.x * S + 1.5, s.y * S);
    });
    for (const s of an.ignored) {
      c.strokeStyle = 'rgba(255,255,255,.35)';
      c.setLineDash([2, 2]);
      c.strokeRect(s.x * S + 0.5, s.y * S + 0.5, s.w * S - 1, s.h * S - 1);
      c.setLineDash([]);
    }
    return U.canvasToPngBytes(out);
  }

  function def(name, doc, args, run) {
    API.commands[name] = { doc, args, run };
  }

  /* ---------- general ---------- */
  def('info', 'App, project and scene summary.', {}, async () => {
    const sc = scene();
    return {
      app: 'SpriteRush', version: SR.version || '1.0.0', project: store().project.name, file: store().filePath, dirty: store().dirty,
      scene: { width: sc.w, height: sc.h, fps: sc.fps, frames: sc.len, seconds: +(sc.len / sc.fps).toFixed(2), ground: sc.ground, bg: sc.bg },
      chars: SR.lib.summary(),
      actors: sc.actors.map((a) => ({ id: a.id, name: a.name, char: (store().char(a.char) || {}).name })),
      fx: sc.fx.map((x) => ({ id: x.id, type: x.type, f: x.f, dur: x.dur })),
      layers: sc.layers.map((l) => ({ id: l.id, name: l.name })),
      audio: sc.audio.map((a) => ({ id: a.id, f: a.f, sound: (store().project.sounds[a.snd] || {}).name })),
    };
  });
  def('help', 'List commands, or details of one command.', { cmd: 'optional command name' }, async (a) => {
    if (a.cmd) {
      const c = API.commands[a.cmd];
      if (!c) throw new Error('Commande inconnue : ' + a.cmd);
      return { cmd: a.cmd, doc: c.doc, args: c.args };
    }
    return {
      usage: 'POST /api {"cmd": "...", "args": {...}} — or an array of commands (a list stops at the first failure). Times: frame number or "1.5s".',
      commands: Object.fromEntries(Object.entries(API.commands).map(([k, c]) => [k, { doc: c.doc, args: c.args }])),
    };
  });
  def('undo', 'Undo the last change.', {}, async () => ({ undone: store().undo() }));
  def('redo', 'Redo.', {}, async () => ({ redone: store().redo() }));

  /* ---------- project ---------- */
  def('project.new', 'Start an empty project.', { name: 'string', width: 'art px (480)', height: 'art px (270)', fps: '30', seconds: '8' }, async (a) => {
    const fps = Number(a.fps) || 30;
    store().reset(a.name || 'Sans titre', { w: Number(a.width) || 480, h: Number(a.height) || 270, fps, len: Math.round((Number(a.seconds) || 8) * fps) });
    if (a.height) store().project.scene.ground = Math.round(Number(a.height) * 0.8);
    return API.commands.info.run({});
  });
  def('project.open', 'Open a .srush project file.', { path: 'file path' }, async (a) => {
    const bytes = await SR.host.readFile(need(a, 'path'));
    await store().load(new TextDecoder().decode(bytes), a.path);
    return API.commands.info.run({});
  });
  def('project.save', 'Save the project (.srush). Uses the current file if no path.', { path: 'file path (optional)' }, async (a) => {
    const p = a.path || store().filePath || (await outPath({}, (store().project.name || 'projet').replace(/[^\w\- ]+/g, '_') + '.srush'));
    await SR.host.writeFile(p, store().serialize());
    store().filePath = p;
    store().dirty = false;
    SR.bus.emit('dirty', false);
    return { path: p };
  });
  def('project.get', 'Full project JSON without image data (chars, anims, scene).', {}, async () => {
    const p = store().project;
    return { name: p.name, chars: p.chars, scene: p.scene };
  });
  def('scene.set', 'Change scene settings.', { width: 'art px', height: 'art px', fps: 'number', seconds: 'length', frames: 'length in frames', bg: '#color', ground: 'y of the floor', pixelSnap: 'bool', name: 'project name' }, async (a) =>
    store().change('Réglages de scène', (p) => {
      const sc = p.scene;
      if (a.width) sc.w = Math.max(16, a.width | 0);
      if (a.height) sc.h = Math.max(16, a.height | 0);
      if (a.fps) SR.ops.rescaleFps(sc, a.fps | 0); // keeps every timing
      if (a.seconds) sc.len = Math.max(1, Math.round(a.seconds * sc.fps));
      if (a.frames) sc.len = Math.max(1, a.frames | 0);
      if (a.bg) sc.bg = a.bg;
      if (a.ground != null) sc.ground = Number(a.ground);
      if (a.pixelSnap != null) sc.pixelSnap = !!a.pixelSnap;
      if (a.name) p.name = a.name;
      return { width: sc.w, height: sc.h, fps: sc.fps, frames: sc.len, ground: sc.ground };
    })
  );

  /* ---------- sheets & library ---------- */
  const SLICE_OPTS = 'optional { tolerance, gap (2), minArea (12), ignoreText (true), autoPanels (true), animSplit: how readily a row is cut into several animations "row" (one per row) | "less" | "auto" (default) | "more" | "max", mode: "auto"|"grid", grid: {cw,ch,ox,oy,gx,gy} }';
  def('sheet.analyze', 'Detect sprites on a sheet without importing. Returns sprite indices grouped into animations; "preview" writes an annotated PNG (boxes + indices) you can look at.', { path: 'image path', options: SLICE_OPTS, preview: 'output PNG path (optional)' }, async (a) => {
    const sh = await loadSheet(a, true);
    const { an, order } = analyzeCanvas(sh.canvas, a.options, sh.gif);
    const idx = new Map(order.map((id, i) => [id, i]));
    const byId = new Map(an.sprites.map((s) => [s.id, s]));
    const res = {
      size: [sh.canvas.width, sh.canvas.height], background: an.bg.map(U.intToHex), transparent: an.transparent, panels: an.panels.length,
      groups: an.groups.map((g) => ({ name: g.name, sprites: g.ids.map((id) => idx.get(id)) })),
      sprites: order.map((id, i) => { const s = byId.get(id); return { i, x: s.x, y: s.y, w: s.w, h: s.h }; }),
      ignored: an.ignored.map((s) => ({ x: s.x, y: s.y, w: s.w, h: s.h, reason: s.reason })),
    };
    if (a.preview) {
      await SR.host.writeFile(a.preview, await annotated(sh.canvas, an, order));
      res.preview = a.preview;
    }
    return res;
  });
  def('sheet.import', 'Slice a sheet and add a character to the library. Without "groups", rows/panels become animations automatically. An animated GIF becomes one animation (frame timing kept).', {
    path: 'image path', name: 'character name', char: 'existing character to extend (optional)', options: SLICE_OPTS,
    groups: 'optional [{name, sprites:[indices from sheet.analyze]}]', names: 'optional names for the auto groups, in order', fps: 'anim fps (12)', align: '"auto" (default) | "feet"',
  }, async (a) => {
    const sh = await loadSheet(a, true);
    const { an, order } = analyzeCanvas(sh.canvas, a.options, sh.gif);
    let groups = an.groups.map((g) => ({ name: g.name, ids: g.ids.slice(), durs: g.durs ? g.durs.slice() : null }));
    if (Array.isArray(a.groups) && a.groups.length) {
      groups = a.groups.map((g, i) => ({ name: g.name || 'Anim ' + (i + 1), ids: (g.sprites || []).map((k) => order[k]).filter(Boolean) }));
    }
    if (Array.isArray(a.names)) a.names.forEach((n, i) => { if (groups[i] && n) groups[i].name = n; });
    const existing = a.char ? getChar(a.char) : null;
    const r = store().change('Import de planche', () =>
      SR.lib.importAnalysis(sh.canvas, an, { name: a.name || sh.name, charId: existing ? existing.id : null, fps: Number(a.fps) || (sh.gif ? sh.gif.fps : 12), align: a.align || (sh.gif ? 'feet' : 'auto'), groups, sheetSrc: sh.src })
    );
    return { char: { id: r.char.id, name: r.char.name, sprites: r.char.sprites.length }, anims: r.anims.map((x) => ({ id: x.id, name: x.name, frames: x.frames.length })) };
  });
  def('char.list', 'Characters and their animations.', {}, async () => SR.lib.summary());
  def('char.sheet', 'PNG of every sprite of a character with its index (to choose frames).', { char: 'name or id', out: 'PNG path (optional)', scale: '2' }, async (a) => {
    const c = getChar(need(a, 'char'));
    return writeOrReturn(a, await SR.exporter.charSheet(c, { scale: Number(a.scale) || 2 }), c.name + '_sprites.png');
  });
  def('char.rename', 'Rename a character.', { char: 'name or id', name: 'new name' }, async (a) =>
    store().change('Renommer', () => { const c = getChar(need(a, 'char')); c.name = need(a, 'name'); return { id: c.id, name: c.name }; }));
  def('char.update', 'Character settings. facesLeft: true when the sprites of the sheet look to the LEFT (the scene then shows them facing right unless flipped, like the others).', { char: 'name or id', name: 'rename', facesLeft: 'bool' }, async (a) =>
    store().change('Modifier perso', () => {
      const c = getChar(need(a, 'char'));
      if (a.name) c.name = String(a.name);
      if (a.facesLeft != null) c.facesLeft = !!a.facesLeft;
      return { id: c.id, name: c.name, facesLeft: !!c.facesLeft };
    }));
  def('sprite.transform', 'Make a transformed copy of one sprite (the original stays). op: flipX (mirror) | flipY (upside down) | rot90 | rot180 | rot270 | stretch (sx, sy factors) | outline (color). Returns the index of the new sprite (usable in anim.create, actor.pose…).', { char: 'name or id', sprite: 'index or id', op: L_OPS(), sx: 'width factor (stretch)', sy: 'height factor (stretch)', color: '#hex (outline)' }, async (a) =>
    store().change('Outil sprite', () => {
      const c = getChar(need(a, 'char'));
      const s = getSprite(c, need(a, 'sprite'));
      const ns = SR.lib.transformSprite(c, s.id, checkOp(a.op), a);
      store().reindex();
      return { sprite: c.sprites.length - 1, id: ns.id, w: ns.w, h: ns.h };
    }));
  def('anim.transform', 'Apply a sprite tool to frames of an animation (copies; originals stay in the character). op as in sprite.transform. frames: frame indices (default: all).', { char: 'name or id', anim: 'name or id', op: L_OPS(), frames: 'optional [frame indices]', sx: '', sy: '', color: '' }, async (a) =>
    store().change('Outil sprite', () => {
      const c = getChar(need(a, 'char'));
      const an = getAnim(c, need(a, 'anim'));
      SR.lib.transformFrames(c, an, Array.isArray(a.frames) ? a.frames.map(Number) : null, checkOp(a.op), a);
      return { id: an.id, name: an.name, frames: an.frames.map((fr) => spriteIndex(c, fr.sprite)) };
    }));
  def('char.delete', 'Delete a character (and its actors).', { char: 'name or id' }, async (a) =>
    store().change('Supprimer perso', () => { const c = getChar(need(a, 'char')); SR.lib.deleteChar(c.id); return { deleted: c.name }; }));
  def('anim.create', 'Create an animation from sprite indices (see char.sheet).', { char: 'name or id', name: 'string', sprites: '[indices]', fps: '12', loop: 'loop|once|pingpong', durs: 'optional [hold per frame]', align: 'auto|feet|center' }, async (a) =>
    store().change('Nouvelle anim', () => {
      const c = getChar(need(a, 'char'));
      const ids = (a.sprites || []).map((k) => (typeof k === 'number' ? c.sprites[k] : c.sprites.find((s) => s.id === k))).filter(Boolean).map((s) => s.id);
      if (!ids.length) throw new Error('Aucun sprite valide dans "sprites".');
      const an = SR.lib.newAnim(c, a.name, ids, Number(a.fps) || 12);
      if (a.loop) an.loop = a.loop;
      if (Array.isArray(a.durs)) an.frames.forEach((fr, i) => (fr.dur = Math.max(1, a.durs[i] | 0 || 1)));
      store().reindex();
      SR.lib.alignAnim(an, a.align || 'auto');
      return { id: an.id, name: an.name, frames: an.frames.length };
    }));
  def('anim.update', 'Edit an animation.', { char: 'name or id', anim: 'name or id', name: 'rename', fps: 'number', loop: 'loop|once|pingpong', sprites: 'replace frames with sprite indices', durs: '[hold per frame]', offsets: '[[dx,dy],...]' }, async (a) =>
    store().change('Modifier anim', () => {
      const c = getChar(need(a, 'char'));
      const an = getAnim(c, need(a, 'anim'));
      if (a.name) an.name = a.name;
      if (a.fps) an.fps = Math.max(1, Number(a.fps));
      if (a.loop) an.loop = a.loop;
      if (Array.isArray(a.sprites)) an.frames = a.sprites.map((k) => c.sprites[k]).filter(Boolean).map((s) => ({ sprite: s.id, dur: 1, dx: 0, dy: 0 }));
      if (Array.isArray(a.durs)) an.frames.forEach((fr, i) => (fr.dur = Math.max(1, a.durs[i] | 0 || 1)));
      if (Array.isArray(a.offsets)) an.frames.forEach((fr, i) => { if (a.offsets[i]) { fr.dx = a.offsets[i][0] | 0; fr.dy = a.offsets[i][1] | 0; } });
      return { id: an.id, name: an.name, frames: an.frames.length, fps: an.fps, loop: an.loop };
    }));
  def('anim.align', 'Re-align frames: "auto" (overlap, feet on ground), "auto2d", "feet", "center".', { char: 'name or id', anim: 'name or id', mode: 'auto|auto2d|feet|center' }, async (a) =>
    store().change('Aligner', () => { const c = getChar(need(a, 'char')); const an = getAnim(c, need(a, 'anim')); SR.lib.alignAnim(an, a.mode || 'auto'); return an.frames.map((f) => [f.dx, f.dy]); }));
  def('anim.delete', 'Delete an animation.', { char: 'name or id', anim: 'name or id' }, async (a) =>
    store().change('Supprimer anim', () => { const c = getChar(need(a, 'char')); const an = getAnim(c, need(a, 'anim')); SR.lib.deleteAnim(c, an.id); return { deleted: an.name }; }));
  def('anim.export', 'Export one animation: "gif" (transparent), "strip" (PNG strip + JSON for game engines).', { char: 'name or id', anim: 'name or id', out: 'file path', format: 'gif|strip', scale: 'number' }, async (a) => {
    const c = getChar(need(a, 'char'));
    const an = getAnim(c, need(a, 'anim'));
    if ((a.format || 'gif') === 'gif') return writeOrReturn(Object.assign({ save: true }, a), await SR.exporter.animGif(an, { scale: Number(a.scale) || 3 }), an.name + '.gif', 'image/gif');
    const r = await SR.exporter.animStrip(an, { scale: Number(a.scale) || 1 });
    const png = await outPath(a, an.name + '_strip' + r.json.count + '.png');
    await SR.host.writeFile(png, r.png);
    const jsonPath = png.replace(/\.png$/i, '') + '.json';
    await SR.host.writeFile(jsonPath, JSON.stringify(r.json, null, 2));
    return { png, json: jsonPath, meta: r.json };
  });

  /* ---------- scene content ---------- */
  def('layer.add', 'Add a background (or foreground) image layer.', { path: 'image path', fit: 'height|width|cover|none', x: 'number', y: 'number', scale: 'number', parallax: '0..1 (1 = moves with the world)', repeatX: 'bool (tile horizontally)', scrollX: 'px/s auto-scroll', front: 'bool (in front of characters)', from: 'frame', to: 'frame', name: 'string' }, async (a) => {
    const sh = await loadSheet(a);
    return store().change('Ajouter un fond', () => {
      const id = store().addImageCanvas(sh.canvas, sh.src);
      const l = SR.ops.addLayer(scene(), id, Object.assign({}, a, { name: a.name || sh.name, fit: a.fit || (a.scale ? 'none' : 'height'), from: a.from != null ? toFrame(a.from) : null, to: a.to != null ? toFrame(a.to) : null }));
      return { id: l.id, name: l.name, w: Math.round(sh.canvas.width * l.scale), h: Math.round(sh.canvas.height * l.scale), x: l.x, y: l.y, scale: l.scale };
    });
  });
  def('layer.update', 'Change a layer.', { layer: 'id or name', x: '', y: '', scale: '', parallax: '', repeatX: '', scrollX: '', opacity: '', front: '', from: '', to: '', hidden: '' }, async (a) =>
    store().change('Modifier le fond', () => {
      const l = scene().layers.find((l) => l.id === a.layer || l.name === a.layer);
      if (!l) throw new Error('Fond introuvable : ' + a.layer);
      for (const k of ['x', 'y', 'scale', 'parallax', 'scrollX', 'scrollY', 'opacity']) if (a[k] != null) l[k] = Number(a[k]);
      for (const k of ['repeatX', 'repeatY', 'front', 'hidden', 'flip']) if (a[k] != null) l[k] = !!a[k];
      if (a.from !== undefined) l.from = a.from === null ? null : toFrame(a.from);
      if (a.to !== undefined) l.to = a.to === null ? null : toFrame(a.to);
      return l;
    }));
  def('actor.add', 'Place a character in the scene (x,y = feet position in art pixels). Give "sprite" instead of "anim" to place one sliced sprite as a still (no animation).', { char: 'name or id', anim: 'starting anim', sprite: 'sprite index or id (still pose)', rig: 'true or a pose: start as a puppet', name: 'actor name', x: 'number', y: 'number (default: ground)', flip: 'bool (face left)', scale: 'number', f: 'frame' }, async (a) =>
    store().change('Ajouter un perso', () => {
      const c = getChar(need(a, 'char'));
      const o = Object.assign({}, a, { f: toFrame(a.f, 0) });
      if (a.sprite != null) o.sprite = getSprite(c, a.sprite).id;
      const act = SR.ops.addActor(scene(), c, o);
      if (a.rig) {
        act.anims = [];
        SR.ops.setActorRig(act, o.f, posePick(c, typeof a.rig === 'object' ? { pose: a.rig } : {}), 'smooth');
      }
      return actorInfo(act, 0);
    }));
  def('actor.key', 'Set a key on an actor at frame f: x, y, scale, sx / sy (stretch factors, 1 = normal: squash 1.3/0.75, stretch 0.8/1.25), rot (deg), opacity, flip (mirror, faces left), flipY (upside down). ease = movement towards the NEXT key: linear|smooth|out|in|step. A first sx/sy/flip/flipY key placed after frame 0 keeps the normal value before it.', { actor: 'name or id', f: 'frame or "1.2s"', x: '', y: '', scale: '', sx: '', sy: '', rot: '', opacity: '', flip: '', flipY: '', ease: 'string' }, async (a) =>
    store().change('Clé', () => {
      const act = getActor(need(a, 'actor'));
      const f = toFrame(need(a, 'f'));
      SR.ops.setActorProps(act, f, a, a.ease || 'keep');
      if (a.ease) SR.ops.setActorEaseAt(act, f, a.ease);
      return actorInfo(act, f).at;
    }));
  def('actor.anim', 'Switch the animation of an actor from frame f. mode "hold" freezes on "frame". loop overrides the anim loop (auto|loop|once|pingpong).', { actor: 'name or id', f: 'frame', anim: 'name or id', mode: 'play|hold', frame: 'index', speed: '1', loop: 'auto|loop|once|pingpong' }, async (a) =>
    store().change('Animation', () => {
      const act = getActor(need(a, 'actor'));
      const an = getAnim(store().char(act.char), need(a, 'anim'));
      SR.ops.setActorAnim(act, toFrame(need(a, 'f')), an.id, { mode: a.mode || 'play', frame: a.frame || 0, speed: a.speed || 1, loop: a.loop || 'auto' });
      return { ok: true, length_frames: Math.round(SR.render.animLength(an) * scene().fps) };
    }));
  def('actor.pose', 'Show one sliced sprite as a still pose from frame f (no animation) until the next actor.anim / actor.pose.', { actor: 'name or id', f: 'frame', sprite: 'sprite index (see char.sheet) or id' }, async (a) =>
    store().change('Pose fixe', () => {
      const act = getActor(need(a, 'actor'));
      const s = getSprite(store().char(act.char), need(a, 'sprite'));
      SR.ops.setActorPose(act, toFrame(need(a, 'f')), s.id);
      return { ok: true, w: s.w, h: s.h };
    }));
  /* ---------- puppets (body parts) ---------- */
  const rigOf = (c) => {
    if (!SR.rig.has(c)) throw new Error(c.name + ' n’a pas de pantin (rig.create).');
    return c.rig;
  };
  def('rig.create', 'Make a puppet: a character cut into body parts that turn around their joints. parts = [{name, sprite (index or id: the part picture; its pivot px/py = the joint it turns around) OR rect [x, y, w, h] on "sheet" with pivot [px, py], parent (part name, none for the root), jx, jy (where this joint sits, from the parent\'s joint, in the parent\'s picture; for the root: from the feet point), z (drawing order), rest (deg)}]. alts = other pictures for a part, by name, for pose.s: [{name, part, sprite | rect + pivot}]. facesLeft: the parts look to the left. Replaces an existing puppet (saved poses kept).', { char: 'name or id', parts: '[...]', sheet: 'optional parts sheet (image path) for rect parts', pivots: 'optional {part name: [px, py]} to set the joint inside each part picture', alts: 'optional [...]', facesLeft: 'bool' }, async (a) => {
    const sheet = a.sheet ? (await loadSheet({ path: a.sheet })).canvas : null;
    return store().change('Pantin', () => {
      const c = getChar(need(a, 'char'));
      if (!Array.isArray(a.parts) || !a.parts.length) throw new Error('Donne "parts".');
      const pic = (p) => {
        if (p.rect) {
          if (!sheet) throw new Error('"rect" demande "sheet" (la planche des pièces).');
          return SR.lib.spriteFromRect(c, sheet, p.rect, p.pivot);
        }
        const sp = getSprite(c, need(p, 'sprite'));
        if (p.pivot) { sp.px = Number(p.pivot[0]); sp.py = Number(p.pivot[1]); }
        return sp;
      };
      const parts = a.parts.map((p) => {
        const sp = pic(p);
        if (a.pivots && a.pivots[p.name]) {
          sp.px = Number(a.pivots[p.name][0]);
          sp.py = Number(a.pivots[p.name][1]);
        }
        const o = Object.assign({}, p, { sprite: sp.id });
        delete o.rect; delete o.pivot;
        return o;
      });
      const alts = Array.isArray(a.alts) ? a.alts.map((x) => ({ name: need(x, 'name'), part: x.part, sprite: pic(x).id })) : null;
      const rig = SR.rig.build(c, parts, { alts, facesLeft: a.facesLeft });
      store().reindex();
      return {
        parts: rig.parts.map((p) => ({ id: p.id, name: p.name, parent: p.parent ? SR.rig.part(rig, p.parent).name : null, z: p.z, sprite: spriteIndex(c, p.sprite) })),
        alts: rig.alts.map((x) => ({ name: x.name, part: x.part ? SR.rig.part(rig, x.part).name : null, sprite: spriteIndex(c, x.sprite) })),
        facesLeft: rig.facesLeft,
      };
    });
  });
  def('rig.info', 'Parts and saved poses of a character\'s puppet.', { char: 'name or id' }, async (a) => {
    const c = getChar(need(a, 'char'));
    const rig = rigOf(c);
    return {
      parts: rig.parts.map((p) => { const sp = store().sprite(p.sprite); return { id: p.id, name: p.name, parent: p.parent ? SR.rig.part(rig, p.parent).name : null, jx: p.jx, jy: p.jy, z: p.z, rest: p.rest || 0, sprite: spriteIndex(c, p.sprite), w: sp && sp.w, h: sp && sp.h, px: sp && sp.px, py: sp && sp.py }; }),
      poses: rig.poses.map((q) => ({ name: q.name, pose: SR.rig.named(rig, q.pose) })),
      alts: (rig.alts || []).map((x) => ({ name: x.name, part: x.part ? (SR.rig.part(rig, x.part) || {}).name : null, sprite: spriteIndex(c, x.sprite) })),
      facesLeft: !!rig.facesLeft,
    };
  });
  def('rig.pose.save', 'Save a named pose in the puppet\'s library. pose = {a: {part: degrees}, ox, oy, s: {part: sprite index or id}, h: {part: true}, plant}.', { char: 'name or id', name: 'pose name', pose: 'object' }, async (a) =>
    store().change('Pose', () => {
      const c = getChar(need(a, 'char'));
      const rig = rigOf(c);
      const pose = SR.rig.normalize(rig, poseSprites(c, need(a, 'pose')));
      const name = String(need(a, 'name'));
      const old = rig.poses.find((q) => q.name.toLowerCase() === name.toLowerCase());
      if (old) old.pose = pose;
      else rig.poses.push({ id: U.uid('pose'), name, pose });
      return { name, poses: rig.poses.length };
    }));
  function poseSprites(c, pose) {
    // part picture swaps may be given as sprite indices
    if (!pose || !pose.s) return pose;
    const o = Object.assign({}, pose, { s: {} });
    for (const [k, v] of Object.entries(pose.s)) o.s[k] = c.rig && SR.rig.alt(c.rig, v) ? v : getSprite(c, v).id;
    return o;
  }
  function posePick(c, a) {
    const rig = rigOf(c);
    if (a.poseName) {
      const q = rig.poses.find((x) => x.name.toLowerCase() === String(a.poseName).toLowerCase());
      if (!q) throw new Error('Pose introuvable : ' + a.poseName + ' (' + rig.poses.map((x) => x.name).join(', ') + ')');
      return JSON.parse(JSON.stringify(q.pose));
    }
    return SR.rig.normalize(rig, poseSprites(c, a.pose || {}));
  }
  def('actor.rig', 'Animate an actor with its puppet: from frame f its body parts take this pose, and move smoothly to the next actor.rig pose (ease = linear|smooth|out|in|step). Give "pose" or "poseName" (a saved pose). An actor.anim / actor.pose later switches back to sprites.', { actor: 'name or id', f: 'frame', pose: '{a: {part: deg}, ox, oy, s, h, plant}', poseName: 'saved pose', ease: 'smooth' }, async (a) =>
    store().change('Pose du pantin', () => {
      const act = getActor(need(a, 'actor'));
      const c = store().char(act.char);
      const pose = posePick(c, a);
      SR.ops.setActorRig(act, toFrame(need(a, 'f')), pose, a.ease || 'smooth');
      return { ok: true };
    }));
  def('rig.compose', 'Draw a puppet pose (PNG) and say where each part landed: px/py = feet point inside the picture; parts = [{name, left, top, w, h, x, y (joint), angle}]. With "map": a second PNG where each pixel\'s red value = 1 + index of the visible part (for exact contact checks). Facing as on the sheet.', { char: 'name or id', pose: 'object', poseName: 'saved pose', map: 'bool', out: 'PNG path (optional)' }, async (a) => {
    const c = getChar(need(a, 'char'));
    const rig = rigOf(c);
    const pose = posePick(c, a);
    const cmp = SR.rig.compose(c, pose);
    const sp = cmp.sprite;
    const img = SR.assets.getImg(sp.img);
    const res = {
      w: sp.w, h: sp.h, px: sp.px, py: sp.py,
      parts: cmp.items.map((it) => { const s = cmp.solved.get(it.id); return { name: SR.rig.part(rig, it.id).name, left: it.left, top: it.top, w: it.w, h: it.h, x: +s.x.toFixed(2), y: +(s.y - cmp.plantShift).toFixed(2), angle: +s.ang.toFixed(2) }; }),
    };
    const png = await U.canvasToPngBytes(img);
    if (a.out) {
      await SR.host.writeFile(a.out, png);
      res.path = a.out;
    } else res.png = U.bytesToDataUrl(png, 'image/png');
    if (a.map) {
      const m = U.canvas(sp.w, sp.h);
      const mx = m.getContext('2d');
      cmp.items.forEach((it, i) => {
        const t = U.canvas(it.canvas.width, it.canvas.height);
        const tx = t.getContext('2d');
        tx.drawImage(it.canvas, 0, 0);
        tx.globalCompositeOperation = 'source-in';
        tx.fillStyle = 'rgb(' + (i + 1) + ',0,0)';
        tx.fillRect(0, 0, t.width, t.height);
        mx.drawImage(t, it.left, it.top);
      });
      res.mapOrder = cmp.items.map((it) => SR.rig.part(rig, it.id).name);
      const mp = await U.canvasToPngBytes(m);
      if (a.out) {
        const mpath = a.out.replace(/\.png$/i, '') + '_map.png';
        await SR.host.writeFile(mpath, mp);
        res.mapPath = mpath;
      } else res.map = U.bytesToDataUrl(mp, 'image/png');
    }
    return res;
  });
  def('actor.fx', 'Add an effect on an actor: afterimage, flash, shake, blink, tint, aura.', { actor: 'name or id', type: 'string', f: 'frame', dur: 'frames', params: 'object (see fx.types)' }, async (a) =>
    store().change('Effet de perso', () => {
      const act = getActor(need(a, 'actor'));
      const fx = SR.ops.addActorFx(act, need(a, 'type'), toFrame(need(a, 'f')), { dur: a.dur ? toFrame(a.dur) : null, p: a.params });
      return { id: fx.id };
    }));
  def('actor.update', 'Rename / set visibility range (from/to frames) / delete keys at a frame.', { actor: 'name or id', name: '', from: 'frame', to: 'frame or null', deleteKeysAt: 'frame' }, async (a) =>
    store().change('Modifier acteur', () => {
      const act = getActor(need(a, 'actor'));
      if (a.name) act.name = a.name;
      if (a.from !== undefined) act.from = a.from == null ? 0 : toFrame(a.from);
      if (a.to !== undefined) act.to = a.to == null ? null : toFrame(a.to);
      if (a.deleteKeysAt != null) SR.ops.removeActorKeysAt(act, toFrame(a.deleteKeysAt), true);
      return actorInfo(act, 0);
    }));
  def('actor.state', 'Where is an actor at frame f (position, anim, size, keys).', { actor: 'name or id', f: 'frame' }, async (a) => actorInfo(getActor(need(a, 'actor')), toFrame(a.f, 0)));
  def('actor.remove', 'Remove an actor.', { actor: 'name or id' }, async (a) =>
    store().change('Supprimer acteur', () => { const act = getActor(need(a, 'actor')); SR.ops.removeActor(scene(), act.id); return { removed: act.name }; }));
  def('fx.types', 'Available effects with their parameters.', {}, async () => ({
    scene: Object.fromEntries(Object.entries(SR.fx.types).map(([k, d]) => [k, { label: d.label, space: d.space, dur: d.dur, hint: d.hint, params: Object.fromEntries(Object.entries(d.params).map(([pk, pd]) => [pk, pd.opts ? { def: pd.def, options: pd.opts.map((o) => o[0]) } : { def: pd.def }])) }])),
    actor: Object.fromEntries(Object.entries(SR.fx.actorTypes).map(([k, d]) => [k, { label: d.label, dur: d.dur, params: Object.fromEntries(Object.entries(d.params).map(([pk, pd]) => [pk, pd.opts ? { def: pd.def, options: pd.opts.map((o) => o[0]) } : { def: pd.def }])) }])),
  }));
  def('fx.add', 'Add a scene effect. World effects use world x,y; screen effects (text, speedlines…) use screen x,y.', { type: 'see fx.types', f: 'frame', dur: 'frames', x: '', y: '', behind: 'bool', params: 'object' }, async (a) =>
    store().change('Effet', () => {
      const fx = SR.ops.addFx(scene(), need(a, 'type'), toFrame(need(a, 'f')), { dur: a.dur ? toFrame(a.dur) : null, x: a.x, y: a.y, behind: a.behind, p: a.params });
      return { id: fx.id, f: fx.f, dur: fx.dur };
    }));
  def('fx.update', 'Change an effect.', { fx: 'id', f: '', dur: '', x: '', y: '', behind: '', params: 'object (merged)' }, async (a) =>
    store().change('Modifier effet', () => {
      const fx = getFx(need(a, 'fx'));
      if (a.f != null) fx.f = toFrame(a.f);
      if (a.dur != null) fx.dur = Math.max(1, toFrame(a.dur));
      if (a.x != null) fx.x = Number(a.x);
      if (a.y != null) fx.y = Number(a.y);
      if (a.behind != null) fx.behind = !!a.behind;
      if (a.params) Object.assign(fx.p, a.params);
      return fx;
    }));
  def('fx.remove', 'Remove a scene effect (or an actor effect by id).', { fx: 'id' }, async (a) =>
    store().change('Supprimer effet', () => {
      const sc = scene();
      const i = sc.fx.findIndex((x) => x.id === a.fx);
      if (i >= 0) { sc.fx.splice(i, 1); return { removed: a.fx }; }
      for (const act of sc.actors) {
        const j = act.fx.findIndex((x) => x.id === a.fx);
        if (j >= 0) { act.fx.splice(j, 1); return { removed: a.fx }; }
      }
      throw new Error('Effet introuvable : ' + a.fx);
    }));
  def('env.add', 'Add a 3D set (« Décor 3D »): a 360° sky panorama, a ground seen in perspective and objects standing on it (billboards). The fighters stay sprites on the action line (z = 0); with a 3D set the camera can turn around them (camera.key yaw), go low or high (height) and change its perspective (dist). sky/ground = image paths; objects = [{path, x, z (depth, + = behind the action), scale}].', { name: 'string', sky: 'panorama image path (360° wide)', skyRow: 'row of the sky image on the horizon', skyStretch: 'the panorama repeats this many times around (bigger = farther looking sky, 1)', ground: 'tileable ground image path', tile: 'world px per ground pixel (1)', fog: '#hex distance colour', fogNear: 'px', fogFar: 'px', objects: '[...]', shadows: 'bool (true)', from: 'frame', to: 'frame' }, async (a) => {
    const load = async (path) => (await loadSheet({ path })).canvas;
    const skyC = a.sky ? await load(a.sky) : null, gndC = a.ground ? await load(a.ground) : null;
    const objs = [];
    const objImg = new Map();
    for (const o of a.objects || []) {
      if (!objImg.has(o.path)) objImg.set(o.path, await load(o.path));
      objs.push({ c: objImg.get(o.path), x: Number(o.x) || 0, z: Number(o.z) || 0, scale: Number(o.scale) || 1, flip: !!o.flip });
    }
    return store().change('Décor 3D', () => {
      const sc = scene();
      sc.envs = sc.envs || [];
      const ids = new Map();
      const idOf = (c) => { if (!ids.has(c)) ids.set(c, store().addImageCanvas(c)); return ids.get(c); };
      const e = SR.ops.addEnv(sc, {
        name: a.name, sky: skyC ? idOf(skyC) : null, skyRow: a.skyRow, skyStretch: a.skyStretch,
        ground: gndC ? idOf(gndC) : null, tile: a.tile, fog: a.fog, fogNear: a.fogNear, fogFar: a.fogFar, shadows: a.shadows,
        objects: objs.map((o) => ({ img: idOf(o.c), x: o.x, z: o.z, scale: o.scale, flip: o.flip })),
        from: a.from != null ? toFrame(a.from) : null, to: a.to != null ? toFrame(a.to) : null,
      });
      return { id: e.id, name: e.name, objects: e.objects.length };
    });
  });
  def('env.update', 'Change a 3D set (name or id): from, to, fog, fogNear, fogFar, skyRow, skyStretch, tile, shadows, hidden.', { env: 'name or id', from: '', to: '', fog: '', fogNear: '', fogFar: '', skyRow: '', skyStretch: '', tile: '', shadows: '', hidden: '' }, async (a) =>
    store().change('Décor 3D', () => {
      const e = (scene().envs || []).find((x) => x.id === a.env || x.name === a.env);
      if (!e) throw new Error('Décor 3D introuvable : ' + a.env);
      for (const k of ['fogNear', 'fogFar', 'skyRow', 'tile', 'skyStretch']) if (a[k] != null) e[k] = Number(a[k]);
      if (a.fog) e.fog = a.fog;
      for (const k of ['shadows', 'hidden']) if (a[k] != null) e[k] = !!a[k];
      if (a.from !== undefined) e.from = a.from === null ? null : toFrame(a.from);
      if (a.to !== undefined) e.to = a.to === null ? null : toFrame(a.to);
      return { id: e.id, name: e.name, from: e.from, to: e.to };
    }));
  def('camera.key', 'Camera key at frame f: x,y = centre of view (world px), zoom, rot (deg). With a 3D set: yaw (deg, turn around the action), height (camera height above the ground, px: low = low-angle shot), dist (distance to the action: small = strong perspective). ease towards next key.', { f: 'frame', x: '', y: '', zoom: '', rot: '', yaw: '', height: '', dist: '', ease: 'smooth|linear|out|in|step' }, async (a) =>
    store().change('Caméra', () => { SR.ops.setCamera(scene(), toFrame(need(a, 'f')), a, a.ease || 'smooth'); return SR.render.cameraAt(scene(), toFrame(a.f)); }));
  def('audio.add', 'Add a sound file (wav/mp3/ogg) at frame f.', { path: 'file path', f: 'frame', volume: '0..1' }, async (a) => {
    const bytes = await SR.host.readFile(need(a, 'path'));
    const sid = await store().addSoundBytes(bytes, U.baseName(a.path));
    return store().change('Son', () => { const c = SR.ops.addAudio(scene(), sid, toFrame(a.f, 0), a.volume); return { id: c.id, frames: c.dur }; });
  });
  def('preset.list', 'Assisted moves and their parameters.', {}, async () =>
    SR.presets.list.map((p) => ({ id: p.id, label: p.label, hint: p.hint, params: Object.fromEntries(Object.entries(p.params).map(([k, d]) => [k, d.t === 'anim' ? 'anim name (' + d.kind + ')' : d.t === 'actor' ? 'actor name/id' : d.opts ? d.opts.map((o) => o[0]).join('|') + ' (' + d.def + ')' : d.def])) })));
  def('preset.apply', 'Apply an assisted move to an actor at frame f. Returns the frame where it ends.', { preset: 'move|dash|jump|hit|combo|launch|teleport|zoom|follow', actor: 'name or id', f: 'frame', params: 'object' }, async (a) =>
    store().change('Preset', () => {
      const act = getActor(need(a, 'actor'));
      const end = SR.presets.apply(need(a, 'preset'), act, toFrame(need(a, 'f')), a.params || {});
      return { endFrame: end, sceneFrames: scene().len };
    }));
  def('time.insert', 'Insert empty frames at f (shifts everything after).', { f: 'frame', frames: 'count' }, async (a) =>
    store().change('Insérer du temps', () => { SR.ops.insertTime(scene(), toFrame(need(a, 'f')), toFrame(need(a, 'frames'))); return { frames: scene().len }; }));
  def('time.remove', 'Remove frames [f, f+frames).', { f: 'frame', frames: 'count' }, async (a) =>
    store().change('Supprimer du temps', () => { SR.ops.removeTime(scene(), toFrame(need(a, 'f')), toFrame(need(a, 'frames'))); return { frames: scene().len }; }));

  /* ---------- rendering / export ---------- */
  def('render.frame', 'Render one frame to PNG (look at your work).', { f: 'frame', scale: '2', out: 'PNG path (optional, else dataUrl)' }, async (a) =>
    writeOrReturn(a, await SR.exporter.framePng(toFrame(a.f, 0), Number(a.scale) || 2), 'frame_' + toFrame(a.f, 0) + '.png'));
  def('render.strip', 'Contact sheet of many frames with their numbers (review motion at a glance).', { from: 'frame', to: 'frame', step: 'frames between thumbs', cols: 'columns', scale: '1', out: 'PNG path' }, async (a) =>
    writeOrReturn(a, await SR.exporter.strip({ from: toFrame(a.from, 0), to: a.to != null ? toFrame(a.to) : null, step: a.step ? toFrame(a.step) : 0, cols: Number(a.cols) || 0, scale: Number(a.scale) || 1 }), 'planche_contact.png'));
  def('export.video', 'Export the scene: mp4 (H.264), webm, gif or png (frame sequence into a folder).', { out: 'file path (folder for png)', format: 'mp4|webm|gif|png', scale: 'output pixels per art pixel (4 → 1920x1080 for 480x270)', from: 'frame', to: 'frame', audio: 'bool', quality: 'high|max', frame: '"vertical" = centred in 1080x1920 for TikTok (video only)' }, async (a) => {
    const fmt = a.format || (a.out && /\.gif$/i.test(a.out) ? 'gif' : a.out && /\.webm$/i.test(a.out) ? 'webm' : 'mp4');
    const o = { scale: Number(a.scale) || (fmt === 'gif' ? 2 : 4), from: a.from != null ? toFrame(a.from) : null, to: a.to != null ? toFrame(a.to) : null, audio: a.audio !== false, quality: a.quality, format: fmt, frame: a.frame };
    if (fmt === 'png') {
      const dir = a.out || (await SR.host.defaultDir());
      const r = await SR.exporter.pngSequence(o, (name, bytes) => SR.host.writeFile(SR.host.join(dir, name), bytes));
      return { folder: dir, frames: r.frames };
    }
    const r = fmt === 'gif' ? await SR.exporter.gif(o) : await SR.exporter.video(o);
    let p = await outPath(a, (store().project.name || 'animation').replace(/[^\w\- ]+/g, '_') + '.' + r.ext);
    if (!new RegExp('\\.' + r.ext + '$', 'i').test(p)) p = p.replace(/\.[^.\\/]+$/, '') + '.' + r.ext;
    await SR.host.writeFile(p, r.bytes);
    return Object.assign({ path: p, bytes: r.bytes.length }, r.info);
  });

  /* ---------- UI ---------- */
  def('ui.show', 'Show a tab to the user: slice | anim | scene.', { tab: 'slice|anim|scene' }, async (a) => { SR.bus.emit('ui:tab', a.tab || 'scene'); return { tab: a.tab }; });
  def('ui.seek', 'Move the playhead.', { f: 'frame' }, async (a) => { SR.bus.emit('ui:seek', toFrame(a.f, 0)); return { f: toFrame(a.f, 0) }; });
  def('ui.select', 'Select an actor or effect in the editor.', { actor: 'name or id', fx: 'id' }, async (a) => {
    if (a.actor) SR.bus.emit('ui:select', { kind: 'actor', id: getActor(a.actor).id });
    else if (a.fx) SR.bus.emit('ui:select', { kind: 'fx', id: a.fx });
    return { ok: true };
  });

  /* ---------- dispatch ---------- */
  let queue = Promise.resolve();
  API.dispatch = function (req) {
    const run = async () => {
      if (Array.isArray(req)) {
        // a list stops at the first failure (later commands usually depend on earlier ones)
        const out = [];
        let failed = false;
        for (const r of req) {
          if (failed) {
            out.push({ ok: false, cmd: r && (r.cmd || r.command), skipped: true, error: 'Non exécutée : une commande précédente a échoué.' });
            continue;
          }
          const res = await API.dispatch1(r);
          out.push(res);
          if (!res.ok) failed = true;
        }
        return out;
      }
      return API.dispatch1(req);
    };
    const p = queue.then(run, run);
    queue = p.catch(() => {});
    return p;
  };
  API.dispatch1 = async function (req) {
    const name = req && (req.cmd || req.command);
    const c = API.commands[name];
    if (!c) return { ok: false, cmd: name, error: 'Commande inconnue : ' + name + '. Utilise "help".' };
    try {
      SR.bus.emit('api:activity', name);
      const result = await c.run(req.args || {});
      return { ok: true, cmd: name, result };
    } catch (e) {
      return { ok: false, cmd: name, error: String((e && e.message) || e) };
    }
  };
})();
