/* SpriteRush — project model, assets, undo/redo, save/load.

Project shape (JSON, saved as .srush):
{
  format: 'spriterush', version: 1, name,
  images: { [imgId]: { src: dataURL(png), w, h } },          // immutable bitmaps
  sounds: { [sndId]: { src: dataURL, name, duration } },
  chars: [ { id, name, sheet: imgId|null,
             sprites: [ { id, img, w, h, px, py, sx, sy } ],    // px/py = pivot (feet), sx/sy = position on sheet
             anims:   [ { id, name, fps, loop: 'loop'|'pingpong'|'once',
                          frames: [ { sprite, dur, dx, dy } ] } ] } ],
  scene: {
    w, h, fps, len (frames), bg, ground, pixelSnap,
    layers: [ { id, name, img, x, y, scale, parallax, repeatX, scrollX, scrollY, opacity, from, to, front } ],
    actors: [ { id, name, char, from, to, keys: { x:[], y:[], scale:[], rot:[], opacity:[], flip:[] },
                anims: [ { f, anim, mode:'play'|'hold', frame, speed } ],
                fx: [ { id, type, f, dur, p:{} } ] } ],
    camera: { keys: { x:[], y:[], zoom:[], rot:[] } },
    fx: [ { id, type, f, dur, x, y, behind, p:{} } ],
    audio: [ { id, snd, f, vol, off } ]
  }
}
A key is { f, v, e } with e = ease to the next key (linear|smooth|out|in|step).
*/
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;

  const assets = (SR.assets = {
    img: new Map(), // imgId -> canvas
    snd: new Map(), // sndId -> AudioBuffer
    cache: new Map(), // derived bitmaps (silhouettes, auras)
    peaks: new Map(),
    getImg: (id) => assets.img.get(id) || null,
  });

  function defaultScene() {
    return {
      w: 480, h: 270, fps: 30, len: 240, bg: '#2a2552', ground: 216, pixelSnap: true,
      layers: [], actors: [],
      camera: { keys: { x: [], y: [], zoom: [], rot: [] } },
      fx: [], audio: [],
    };
  }
  function newProject(name) {
    return { format: 'spriterush', version: 1, name: name || 'Sans titre', images: {}, sounds: {}, chars: [], scene: defaultScene() };
  }

  const store = (SR.store = {
    project: newProject(),
    dirty: false,
    filePath: null,
    undoStack: [],
    redoStack: [],
    gesture: null,
    index: { chars: new Map(), anims: new Map(), sprites: new Map(), actors: new Map(), fx: new Map() },
    defaultScene,
  });

  /* ---------- index / lookups ---------- */
  store.reindex = function () {
    const ix = { chars: new Map(), anims: new Map(), sprites: new Map(), actors: new Map(), fx: new Map() };
    for (const c of store.project.chars) {
      ix.chars.set(c.id, c);
      for (const s of c.sprites) ix.sprites.set(s.id, { char: c, sprite: s });
      for (const a of c.anims) ix.anims.set(a.id, { char: c, anim: a });
    }
    const sc = store.project.scene;
    for (const a of sc.actors) ix.actors.set(a.id, a);
    for (const f of sc.fx) ix.fx.set(f.id, f);
    store.index = ix;
  };
  store.char = (id) => store.index.chars.get(id) || store.project.chars.find((c) => c.id === id) || null;
  store.animRef = (id) => store.index.anims.get(id) || null;
  store.anim = (id) => {
    const r = store.animRef(id);
    return r ? r.anim : null;
  };
  store.sprite = (id) => {
    const r = store.index.sprites.get(id);
    return r ? r.sprite : null;
  };
  store.actor = (id) => store.project.scene.actors.find((a) => a.id === id) || null;
  store.fxItem = (id) => store.project.scene.fx.find((a) => a.id === id) || null;

  // Find by id or (case-insensitive) name — used by the Claude API.
  store.findChar = function (ref) {
    if (!ref) return null;
    if (typeof ref === 'object') return ref;
    const c = store.char(ref);
    if (c) return c;
    const low = String(ref).toLowerCase();
    return store.project.chars.find((c) => c.name.toLowerCase() === low) || null;
  };
  store.findAnimIn = function (char, ref) {
    if (!char || ref == null) return null;
    if (typeof ref === 'number') return char.anims[ref] || null;
    const byId = char.anims.find((a) => a.id === ref);
    if (byId) return byId;
    const low = String(ref).toLowerCase();
    return char.anims.find((a) => a.name.toLowerCase() === low) || null;
  };
  store.findActor = function (ref) {
    if (!ref) return null;
    const sc = store.project.scene;
    return sc.actors.find((a) => a.id === ref) || sc.actors.find((a) => a.name.toLowerCase() === String(ref).toLowerCase()) || null;
  };

  /* ---------- undo / redo ---------- */
  store.light = () => JSON.stringify({ name: store.project.name, chars: store.project.chars, scene: store.project.scene });
  function restoreLight(str) {
    const o = JSON.parse(str);
    store.project.name = o.name;
    store.project.chars = o.chars;
    store.project.scene = o.scene;
    store.reindex();
  }
  function pushUndo(snap, label) {
    store.undoStack.push({ snap, label });
    if (store.undoStack.length > 120) store.undoStack.shift();
    store.redoStack.length = 0;
  }
  store.markDirty = function () {
    if (!store.dirty) {
      store.dirty = true;
      SR.bus.emit('dirty', true);
    }
  };
  // Apply a change atomically (one undo step).
  store.change = function (label, fn) {
    if (store.gesture) {
      const r = fn(store.project);
      store.reindex();
      store.markDirty();
      SR.bus.emit('change', { label, live: true });
      return r;
    }
    const before = store.light();
    const r = fn(store.project);
    store.reindex();
    const after = store.light();
    if (after !== before) {
      pushUndo(before, label);
      store.markDirty();
      SR.bus.emit('change', { label });
    }
    return r;
  };
  // Continuous gestures (drags): one undo step for the whole gesture.
  store.begin = function (label) {
    if (store.gesture) return;
    store.gesture = { label, before: store.light() };
  };
  store.end = function () {
    const g = store.gesture;
    if (!g) return;
    store.gesture = null;
    const after = store.light();
    if (after !== g.before) {
      pushUndo(g.before, g.label);
      store.markDirty();
      SR.bus.emit('change', { label: g.label });
    }
  };
  store.cancelGesture = function () {
    const g = store.gesture;
    if (!g) return;
    store.gesture = null;
    restoreLight(g.before);
    SR.bus.emit('restore', {});
  };
  store.undo = function () {
    if (store.gesture) store.end();
    const it = store.undoStack.pop();
    if (!it) return false;
    store.redoStack.push({ snap: store.light(), label: it.label });
    restoreLight(it.snap);
    store.markDirty();
    SR.bus.emit('restore', { undo: it.label });
    return it.label;
  };
  store.redo = function () {
    const it = store.redoStack.pop();
    if (!it) return false;
    store.undoStack.push({ snap: store.light(), label: it.label });
    restoreLight(it.snap);
    store.markDirty();
    SR.bus.emit('restore', { redo: it.label });
    return it.label;
  };

  /* ---------- assets ---------- */
  // The PNG copy of an image (for the saved file) is made when the project is saved, not on import:
  // encoding hundreds of sprites one by one used to freeze the app.
  store.addImageCanvas = function (canvas, src, id) {
    id = id || U.uid('i');
    store.project.images[id] = { src: src || null, w: canvas.width, h: canvas.height };
    assets.img.set(id, canvas);
    return id;
  };
  function imageSrc(id) {
    const im = store.project.images[id];
    if (!im) return null;
    if (!im.src) {
      const c = assets.img.get(id);
      if (c) im.src = c.toDataURL('image/png');
    }
    return im.src;
  }
  store.addImageBytes = async function (bytes, name) {
    const mime = U.mimeFromName(name || 'x.png');
    const canvas = await U.bytesToCanvas(bytes, mime);
    const src = mime === 'image/png' ? U.bytesToDataUrl(bytes, 'image/png') : canvas.toDataURL('image/png');
    return store.addImageCanvas(canvas, src);
  };
  store.addSoundBytes = async function (bytes, name) {
    const buf = await SR.audio.decode(bytes);
    const id = U.uid('snd');
    const mime = U.mimeFromName(name || 'x.wav');
    store.project.sounds[id] = { src: U.bytesToDataUrl(bytes, mime), name: U.stripExt(U.baseName(name || 'son')), duration: buf.duration };
    assets.snd.set(id, buf);
    return id;
  };

  function referenced() {
    const imgs = new Set();
    const snds = new Set();
    const p = store.project;
    for (const c of p.chars) {
      if (c.sheet) imgs.add(c.sheet);
      for (const s of c.sprites) imgs.add(s.img);
    }
    for (const l of p.scene.layers) imgs.add(l.img);
    for (const e of p.scene.envs || []) {
      if (e.sky) imgs.add(e.sky);
      if (e.ground) imgs.add(e.ground);
      for (const o of e.objects || []) imgs.add(o.img);
    }
    for (const a of p.scene.audio) snds.add(a.snd);
    return { imgs, snds };
  }

  store.serialize = function () {
    const p = store.project;
    const ref = referenced();
    const images = {};
    for (const id of ref.imgs) if (p.images[id] && imageSrc(id)) images[id] = p.images[id];
    const sounds = {};
    for (const id of ref.snds) if (p.sounds[id]) sounds[id] = p.sounds[id];
    return JSON.stringify({ format: 'spriterush', version: 1, name: p.name, images, sounds, chars: p.chars, scene: p.scene });
  };

  function migrate(o) {
    const base = newProject(o.name);
    const p = Object.assign(base, o);
    p.images = p.images || {};
    p.sounds = p.sounds || {};
    p.chars = p.chars || [];
    p.scene = Object.assign(defaultScene(), p.scene || {});
    const sc = p.scene;
    sc.camera = sc.camera || { keys: {} };
    sc.camera.keys = Object.assign({ x: [], y: [], zoom: [], rot: [] }, sc.camera.keys || {});
    sc.envs = sc.envs || [];
    for (const e of sc.envs) e.objects = e.objects || [];
    for (const a of sc.actors) {
      a.keys = Object.assign({ x: [], y: [], scale: [], sx: [], sy: [], rot: [], opacity: [], flip: [], flipY: [] }, a.keys || {});
      a.anims = a.anims || [];
      a.fx = a.fx || [];
      if (a.from == null) a.from = 0;
      if (a.to == null) a.to = null;
    }
    for (const c of p.chars) {
      c.sprites = c.sprites || [];
      c.anims = c.anims || [];
      c.facesLeft = !!c.facesLeft;
      if (c.rig) {
        c.rig.parts = c.rig.parts || [];
        c.rig.poses = c.rig.poses || [];
        c.rig.alts = c.rig.alts || [];
        c.rig.facesLeft = !!c.rig.facesLeft;
      }
    }
    return p;
  }

  store.load = async function (data, filePath) {
    const o = typeof data === 'string' ? JSON.parse(data) : data;
    if (!o || o.format !== 'spriterush') throw new Error("Ce fichier n'est pas un projet SpriteRush.");
    const p = migrate(o);
    const imgs = new Map();
    await Promise.all(
      Object.entries(p.images).map(async ([id, im]) => {
        imgs.set(id, await U.dataUrlToCanvas(im.src));
      })
    );
    const snds = new Map();
    await Promise.all(
      Object.entries(p.sounds).map(async ([id, s]) => {
        try {
          snds.set(id, await SR.audio.decode(U.dataUrlToBytes(s.src)));
        } catch (e) {
          console.warn('son illisible', id, e);
        }
      })
    );
    assets.img = imgs;
    assets.snd = snds;
    assets.cache.clear();
    assets.peaks.clear();
    store.project = p;
    store.filePath = filePath || null;
    store.undoStack = [];
    store.redoStack = [];
    store.gesture = null;
    store.dirty = false;
    store.reindex();
    SR.bus.emit('dirty', false);
    SR.bus.emit('load', {});
    SR.bus.emit('restore', {});
  };

  store.reset = function (name, sceneOpts) {
    store.project = newProject(name);
    if (sceneOpts) Object.assign(store.project.scene, sceneOpts);
    assets.img = new Map();
    assets.snd = new Map();
    assets.cache.clear();
    assets.peaks.clear();
    store.filePath = null;
    store.undoStack = [];
    store.redoStack = [];
    store.gesture = null;
    store.dirty = false;
    store.reindex();
    SR.bus.emit('dirty', false);
    SR.bus.emit('load', {});
    SR.bus.emit('restore', {});
  };

  store.reindex();
})();
