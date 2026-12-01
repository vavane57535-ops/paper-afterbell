/* SpriteRush — scene editing operations shared by the UI, the presets and the Claude API. */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const O = (SR.ops = {});

  // sx / sy = stretch (1 = normal), flipY = upside down
  const PROPS = ['x', 'y', 'scale', 'sx', 'sy', 'rot', 'opacity', 'flip', 'flipY'];
  const BOOL = { flip: true, flipY: true };
  O.PROPS = PROPS;
  O.BOOL_PROPS = BOOL;
  O.PROP_LABELS = { x: 'X', y: 'Y', scale: 'Échelle', sx: 'Étirer largeur', sy: 'Étirer hauteur', rot: 'Rotation', opacity: 'Opacité', flip: 'Miroir', flipY: 'Tête en bas' };
  // values a property has when it was never keyed
  const DEFAULTS = { sx: 1, sy: 1, flip: false, flipY: false };
  O.PROP_DEFAULTS = DEFAULTS;
  O.emptyKeys = () => Object.fromEntries(PROPS.map((p) => [p, []]));

  /* ---------- keys ---------- */
  O.keyAt = (track, f) => (track || []).find((k) => k.f === f) || null;
  O.setKey = function (track, f, v, e) {
    f = Math.max(0, Math.round(f));
    const k = O.keyAt(track, f);
    if (k) {
      k.v = v;
      if (e) k.e = e;
      return k;
    }
    const nk = { f, v, e: e || 'linear' };
    track.push(nk);
    track.sort((a, b) => a.f - b.f);
    return nk;
  };
  O.removeKey = function (track, f) {
    const i = track.findIndex((k) => k.f === f);
    if (i >= 0) track.splice(i, 1);
    return i >= 0;
  };

  O.actorKeyFrames = function (actor) {
    const s = new Set();
    for (const p of PROPS) for (const k of actor.keys[p] || []) s.add(k.f);
    return [...s].sort((a, b) => a - b);
  };
  const CAM = ['x', 'y', 'zoom', 'rot', 'yaw', 'height', 'dist'];
  O.cameraKeyFrames = function (scene) {
    const s = new Set();
    for (const p of CAM) for (const k of scene.camera.keys[p] || []) s.add(k.f);
    return [...s].sort((a, b) => a - b);
  };

  O.ensureLen = function (scene, f) {
    if (f + 1 > scene.len) scene.len = Math.ceil((f + 1) / scene.fps) * scene.fps;
  };

  /* ---------- actors ---------- */
  // ease: an ease name, or 'keep'/undefined to leave existing keys' ease untouched.
  O.setActorProps = function (actor, f, props, ease) {
    f = Math.max(0, Math.round(f));
    const e = ease && ease !== 'keep' ? ease : null;
    for (const p of PROPS) {
      if (props[p] === undefined || props[p] === null) continue;
      let v = props[p];
      if (BOOL[p]) v = !!v;
      else v = Number(v);
      if (!BOOL[p] && !isFinite(v)) continue;
      if (!actor.keys[p]) actor.keys[p] = [];
      const tr = actor.keys[p];
      // first key of a mirror / stretch track placed later on: the actor stays normal before it
      if (!tr.length && f > 0 && p in DEFAULTS && v !== DEFAULTS[p]) tr.push({ f: 0, v: DEFAULTS[p], e: 'step' });
      O.setKey(tr, f, v, BOOL[p] ? 'step' : e);
    }
    O.ensureLen(SR.store.project.scene, f);
  };
  // Change the ease of every key of the actor at frame f.
  O.setActorEaseAt = function (actor, f, ease) {
    for (const p of PROPS) {
      if (BOOL[p]) continue;
      const k = O.keyAt(actor.keys[p], f);
      if (k) k.e = ease;
    }
  };
  // Snapshot every property at f (so later keys don't change what came before).
  O.pinActor = function (actor, f, ease) {
    const st = SR.render.actorStateAt(actor, f);
    const props = {};
    for (const p of PROPS) props[p] = st[p];
    O.setActorProps(actor, f, props, ease || 'keep');
  };
  O.setActorAnim = function (actor, f, animId, opts) {
    f = Math.max(0, Math.round(f));
    opts = opts || {};
    let k = actor.anims.find((a) => a.f === f);
    if (!k) {
      k = { f, anim: animId, mode: 'play', frame: 0, speed: 1 };
      actor.anims.push(k);
      actor.anims.sort((a, b) => a.f - b.f);
    }
    k.anim = animId;
    if ((k.mode === 'sprite' && opts.mode !== 'sprite') || k.mode === 'rig') {
      k.mode = 'play';
      delete k.sprite;
      delete k.pose;
      delete k.e;
    }
    if (opts.mode) k.mode = opts.mode;
    if (opts.frame != null) k.frame = opts.frame | 0;
    if (opts.speed != null) k.speed = Number(opts.speed) || 1;
    if (opts.loop) k.loop = opts.loop; // 'auto' | 'loop' | 'once' | 'pingpong'
    O.ensureLen(SR.store.project.scene, f);
    return k;
  };
  // A still pose: one sliced sprite shown as it is from frame f (no animation).
  O.setActorPose = function (actor, f, spriteId) {
    f = Math.max(0, Math.round(f));
    let k = actor.anims.find((a) => a.f === f);
    if (!k) {
      k = { f };
      actor.anims.push(k);
      actor.anims.sort((a, b) => a.f - b.f);
    }
    k.mode = 'sprite';
    k.sprite = spriteId;
    k.anim = null;
    k.frame = 0;
    k.speed = 1;
    delete k.loop;
    delete k.pose;
    delete k.e;
    O.ensureLen(SR.store.project.scene, f);
    return k;
  };
  // A puppet pose from frame f (the parts move smoothly towards the next pose with `ease`).
  O.setActorRig = function (actor, f, pose, ease) {
    f = Math.max(0, Math.round(f));
    let k = actor.anims.find((a) => a.f === f);
    if (!k) {
      k = { f };
      actor.anims.push(k);
      actor.anims.sort((a, b) => a.f - b.f);
    }
    k.mode = 'rig';
    k.anim = null;
    k.pose = pose;
    if (ease) k.e = ease;
    else if (!k.e) k.e = 'smooth';
    delete k.sprite;
    delete k.loop;
    k.frame = 0;
    k.speed = 1;
    O.ensureLen(SR.store.project.scene, f);
    return k;
  };
  O.removeActorKeysAt = function (actor, f, withAnim) {
    let n = 0;
    for (const p of PROPS) if (O.removeKey(actor.keys[p], f)) n++;
    if (withAnim) {
      const i = actor.anims.findIndex((a) => a.f === f);
      if (i >= 0 && actor.anims.length > 1) {
        actor.anims.splice(i, 1);
        n++;
      }
    }
    return n;
  };
  O.moveActorKeys = function (actor, from, to, withAnim) {
    if (from === to) return;
    to = Math.max(0, Math.round(to));
    for (const p of PROPS) {
      const tr = actor.keys[p];
      const k = O.keyAt(tr, from);
      if (!k) continue;
      O.removeKey(tr, to);
      k.f = to;
      tr.sort((a, b) => a.f - b.f);
    }
    if (withAnim) {
      const k = actor.anims.find((a) => a.f === from);
      if (k) {
        const i = actor.anims.findIndex((a) => a.f === to);
        if (i >= 0) actor.anims.splice(i, 1);
        k.f = to;
        actor.anims.sort((a, b) => a.f - b.f);
      }
    }
    O.ensureLen(SR.store.project.scene, to);
  };

  O.addActor = function (scene, char, o) {
    o = o || {};
    const anim = o.anim ? SR.store.findAnimIn(char, o.anim) : O.guessAnim(char, 'idle') || char.anims[0];
    const count = scene.actors.filter((a) => a.char === char.id).length;
    const actor = {
      id: U.uid('act'),
      name: o.name || char.name + (count ? ' ' + (count + 1) : ''),
      char: char.id,
      from: 0,
      to: null,
      keys: O.emptyKeys(),
      anims: [],
      fx: [],
    };
    const f = Math.max(0, o.f | 0);
    O.setKey(actor.keys.x, f, o.x != null ? Number(o.x) : scene.w / 2, 'linear');
    O.setKey(actor.keys.y, f, o.y != null ? Number(o.y) : scene.ground, 'linear');
    if (o.scale != null && o.scale !== 1) O.setKey(actor.keys.scale, f, Number(o.scale), 'linear');
    if (o.flip) O.setKey(actor.keys.flip, f, true, 'step');
    if (o.sprite) actor.anims.push({ f, anim: null, mode: 'sprite', sprite: o.sprite, frame: 0, speed: 1 });
    else if (anim) actor.anims.push({ f, anim: anim.id, mode: o.mode || 'play', frame: o.frame | 0, speed: 1 });
    scene.actors.push(actor);
    return actor;
  };
  O.duplicateActor = function (scene, actor) {
    const c = U.clone(actor);
    c.id = U.uid('act');
    c.name = actor.name + ' copie';
    c.fx.forEach((x) => (x.id = U.uid('afx')));
    for (const k of c.keys.x) k.v += 24;
    scene.actors.push(c);
    return c;
  };
  O.removeActor = function (scene, id) {
    const i = scene.actors.findIndex((a) => a.id === id);
    if (i >= 0) scene.actors.splice(i, 1);
  };

  O.addActorFx = function (actor, type, f, o) {
    const def = SR.fx.actorTypes[type];
    if (!def) throw new Error('Effet de perso inconnu : ' + type);
    o = o || {};
    const fx = { id: U.uid('afx'), type, f: Math.max(0, Math.round(f)), dur: Math.max(1, Math.round(o.dur || def.dur)), p: Object.assign(SR.fx.defaults(def.params), o.p || {}) };
    actor.fx.push(fx);
    actor.fx.sort((a, b) => a.f - b.f);
    O.ensureLen(SR.store.project.scene, fx.f + fx.dur - 1);
    return fx;
  };

  /* ---------- scene effects ---------- */
  O.addFx = function (scene, type, f, o) {
    const def = SR.fx.types[type];
    if (!def) throw new Error('Effet inconnu : ' + type);
    o = o || {};
    const fx = {
      id: U.uid('fx'), type, f: Math.max(0, Math.round(f)), dur: Math.max(1, Math.round(o.dur || def.dur)),
      x: o.x != null ? Number(o.x) : def.space === 'screen' ? scene.w / 2 : scene.w / 2,
      y: o.y != null ? Number(o.y) : def.space === 'screen' ? Math.round(scene.h * 0.3) : scene.ground - 24,
      behind: !!o.behind,
      p: Object.assign(SR.fx.defaults(def.params), o.p || {}),
    };
    scene.fx.push(fx);
    scene.fx.sort((a, b) => a.f - b.f);
    O.ensureLen(scene, fx.f + fx.dur - 1);
    return fx;
  };

  /* ---------- camera ---------- */
  O.setCamera = function (scene, f, props, ease) {
    f = Math.max(0, Math.round(f));
    const e = ease === 'keep' ? null : ease || 'smooth';
    for (const p of ['x', 'y', 'zoom', 'rot', 'yaw', 'height', 'dist']) {
      if (props[p] === undefined || props[p] === null || !isFinite(Number(props[p]))) continue;
      if (!scene.camera.keys[p]) scene.camera.keys[p] = [];
      O.setKey(scene.camera.keys[p], f, Number(props[p]), e);
    }
    O.ensureLen(scene, f);
  };
  O.pinCamera = function (scene, f, ease) {
    const c = SR.render.cameraAt(scene, f);
    const v = { x: c.x, y: c.y, zoom: c.zoom, rot: (c.rot * 180) / Math.PI };
    const K = scene.camera.keys;
    if (K.yaw && K.yaw.length) v.yaw = c.yaw;
    if (K.dist && K.dist.length) v.dist = c.dist;
    if (K.height && K.height.length && c.height != null) v.height = c.height;
    O.setCamera(scene, f, v, ease);
  };

  /* ---------- time editing ---------- */
  function shiftTracks(tracks, at, n, removeRange) {
    for (const tr of tracks) {
      if (!tr) continue;
      if (removeRange) {
        for (let i = tr.length - 1; i >= 0; i--) if (tr[i].f >= at && tr[i].f < at + n) tr.splice(i, 1);
        for (const k of tr) if (k.f >= at + n) k.f -= n;
      } else for (const k of tr) if (k.f >= at) k.f += n;
    }
  }
  function shiftItems(items, at, n, removeRange) {
    for (let i = items.length - 1; i >= 0; i--) {
      const it = items[i];
      const end = it.f + (it.dur || 0);
      if (!removeRange) {
        if (it.f >= at) it.f += n;
        else if (it.dur && end > at) it.dur += n; // spans the cut: stretch
      } else {
        if (it.f >= at + n) it.f -= n;
        else if (it.f >= at) {
          if (it.dur && end > at + n) {
            it.dur = end - (at + n);
            it.f = at;
          } else items.splice(i, 1);
        } else if (it.dur && end > at) it.dur = Math.max(1, it.dur - Math.min(n, end - at));
      }
    }
  }
  // When does a "from"/"to" value move with inserted time? (from 0 = always visible: stays put)
  const movesOnInsert = (v, at) => v != null && v !== '' && (v > at || (v === at && at > 0));
  O.insertTime = function (scene, at, n) {
    if (n <= 0) return;
    for (const a of scene.actors) {
      shiftTracks(PROPS.map((p) => a.keys[p]), at, n);
      shiftTracks([a.anims], at, n);
      shiftItems(a.fx, at, n);
      if (movesOnInsert(a.from, at)) a.from += n;
      if (a.to != null && a.to !== '' && a.to >= at) a.to += n;
    }
    shiftTracks(CAM.map((p) => scene.camera.keys[p]), at, n);
    shiftItems(scene.fx, at, n);
    shiftItems(scene.audio, at, n);
    for (const l of scene.layers.concat(scene.envs || [])) {
      if (movesOnInsert(l.from, at)) l.from += n;
      if (l.to != null && l.to !== '' && l.to >= at) l.to += n;
    }
    scene.len += n;
  };

  // Keep the pose right after a cut: a track that loses keys inside [at, end) gets a key at "end"
  // holding the value it had there, so nothing jumps back to its defaults.
  function pinAfterCut(tr, at, end, isStep) {
    if (!tr || !tr.length || O.keyAt(tr, end)) return;
    if (!tr.some((k) => k.f >= at && k.f < end)) return;
    const v = SR.render.evalTrack(tr, end, tr[0].v, isStep);
    const prev = tr.filter((k) => k.f < end).pop();
    tr.push({ f: end, v, e: prev ? prev.e : 'linear' });
    tr.sort((a, b) => a.f - b.f);
  }
  function cutRange(v, at, end, n, isEnd) {
    if (v == null || v === '') return v;
    if (v >= end) return v - n;
    if (v >= at) return isEnd ? Math.max(0, at - 1) : at;
    return v;
  }
  O.removeTime = function (scene, at, n) {
    if (n <= 0) return;
    const end = at + n;
    for (const a of scene.actors) {
      for (const p of PROPS) pinAfterCut(a.keys[p], at, end, p === 'flip');
      // the animation playing at "end" must still be playing right after the cut
      let active = null;
      for (const k of a.anims) if (k.f <= end && (!active || k.f >= active.f)) active = k;
      if (active && active.f >= at && active.f < end && !a.anims.some((k) => k.f === end)) active.f = end;
      shiftTracks(PROPS.map((p) => a.keys[p]), at, n, true);
      const keepFirst = a.anims.length ? a.anims[0] : null;
      shiftTracks([a.anims], at, n, true);
      if (!a.anims.length && keepFirst) a.anims.push(Object.assign(keepFirst, { f: 0 }));
      shiftItems(a.fx, at, n, true);
      if (a.from) a.from = cutRange(a.from, at, end, n, false);
      if (a.to != null && a.to !== '') a.to = cutRange(a.to, at, end, n, true);
    }
    for (const p of CAM) if (scene.camera.keys[p]) pinAfterCut(scene.camera.keys[p], at, end, false);
    shiftTracks(CAM.map((p) => scene.camera.keys[p]), at, n, true);
    shiftItems(scene.fx, at, n, true);
    // sounds: a clip that started inside the cut keeps playing in sync (its start is trimmed)
    for (let i = scene.audio.length - 1; i >= 0; i--) {
      const c = scene.audio[i];
      const cEnd = c.f + (c.dur || 0);
      if (c.f >= end) c.f -= n;
      else if (c.f >= at) {
        if (cEnd > end) {
          c.off = (c.off || 0) + (end - c.f) / scene.fps;
          c.dur = cEnd - end;
          c.f = at;
        } else scene.audio.splice(i, 1);
      } else if (cEnd > at) c.dur = Math.max(1, c.dur - Math.min(n, cEnd - at));
    }
    for (const l of scene.layers.concat(scene.envs || [])) {
      if (l.from) l.from = cutRange(l.from, at, end, n, false) || null;
      if (l.to != null && l.to !== '') l.to = cutRange(l.to, at, end, n, true);
    }
    scene.len = Math.max(scene.fps, scene.len - n);
  };

  // Change the frame rate and keep every timing (keys landing on the same frame are merged).
  O.rescaleFps = function (scene, newFps) {
    newFps = Math.max(1, Math.min(120, Math.round(newFps)));
    const k = newFps / scene.fps;
    if (k === 1) return;
    const r = (f) => Math.round(f * k);
    const remap = (tr) => {
      if (!tr) return;
      const m = new Map();
      for (const key of tr) {
        key.f = r(key.f);
        m.set(key.f, key); // the later key wins
      }
      tr.length = 0;
      [...m.values()].sort((a, b) => a.f - b.f).forEach((x) => tr.push(x));
    };
    const item = (x) => {
      x.f = r(x.f);
      if (x.dur) x.dur = Math.max(1, r(x.dur));
    };
    for (const a of scene.actors) {
      for (const p of PROPS) remap(a.keys[p]);
      remap(a.anims);
      a.fx.forEach(item);
      if (a.from) a.from = r(a.from);
      if (a.to != null && a.to !== '') a.to = r(a.to);
    }
    for (const p of CAM) if (scene.camera.keys[p]) remap(scene.camera.keys[p]);
    scene.fx.forEach(item);
    scene.audio.forEach(item);
    for (const l of scene.layers.concat(scene.envs || [])) {
      if (l.from) l.from = r(l.from);
      if (l.to != null && l.to !== '') l.to = r(l.to);
    }
    scene.len = Math.max(1, r(scene.len));
    scene.fps = newFps;
  };

  /* ---------- layers & audio ---------- */
  O.addLayer = function (scene, imgId, o) {
    o = o || {};
    const im = SR.store.project.images[imgId];
    let scale = o.scale || 1;
    if (o.fit === 'height' && im) scale = scene.h / im.h;
    else if (o.fit === 'width' && im) scale = scene.w / im.w;
    else if (o.fit === 'cover' && im) scale = Math.max(scene.w / im.w, scene.h / im.h);
    const layer = {
      id: U.uid('lay'), name: o.name || 'Fond ' + (scene.layers.length + 1), img: imgId,
      x: o.x != null ? Number(o.x) : 0, y: o.y != null ? Number(o.y) : im ? Math.round(scene.h - im.h * scale) : 0,
      scale, parallax: o.parallax != null ? Number(o.parallax) : 1, repeatX: !!o.repeatX, repeatY: !!o.repeatY,
      scrollX: Number(o.scrollX) || 0, scrollY: Number(o.scrollY) || 0, opacity: o.opacity != null ? Number(o.opacity) : 1,
      from: o.from != null ? o.from : null, to: o.to != null ? o.to : null, front: !!o.front,
    };
    if (o.y == null && im && im.h * scale <= scene.h) layer.y = Math.round(scene.h - im.h * scale);
    if (o.y == null && im && im.h * scale > scene.h) layer.y = 0;
    scene.layers.push(layer);
    return layer;
  };
  // 3D set: a 360° sky panorama + a ground seen in perspective + standing objects (billboards).
  O.addEnv = function (scene, o) {
    o = o || {};
    scene.envs = scene.envs || [];
    const num = (v, d) => (v != null && v !== '' && isFinite(Number(v)) ? Number(v) : d);
    const e = {
      id: U.uid('env'), name: o.name || 'Décor 3D ' + (scene.envs.length + 1),
      sky: o.sky || null, skyRow: num(o.skyRow, null), skyStretch: num(o.skyStretch, 1) || 1,
      ground: o.ground || null, tile: num(o.tile, 1) || 1,
      fog: o.fog || '#808080', fogNear: num(o.fogNear, 500), fogFar: num(o.fogFar, 2600),
      shadows: o.shadows !== false, objects: o.objects || [],
      from: o.from != null ? o.from : null, to: o.to != null ? o.to : null,
    };
    scene.envs.push(e);
    SR.render.clearEnvCache && SR.render.clearEnvCache();
    return e;
  };
  O.addAudio = function (scene, sndId, f, vol) {
    const clip = { id: U.uid('aud'), snd: sndId, f: Math.max(0, Math.round(f || 0)), vol: vol == null ? 1 : Number(vol), off: 0 };
    const s = SR.store.project.sounds[sndId];
    clip.dur = s ? Math.max(1, Math.round(s.duration * scene.fps)) : scene.fps;
    scene.audio.push(clip);
    O.ensureLen(scene, clip.f + clip.dur - 1);
    return clip;
  };

  /* ---------- animation guessing ---------- */
  const KINDS = {
    idle: /idle|stand|attente|repos|neutre|pose|garde|wait|stance|debout/i,
    run: /run|cour|sprint/i,
    walk: /walk|marche|avance/i,
    dash: /dash|rush|boost|charge|ruée|ruee/i,
    jump: /jump|saut|air|vol\b/i,
    fall: /fall|chute|tomb|ko\b|knock|projet/i,
    hurt: /hurt|hit|d[ée]g[âa]t|touch|douleur|pain|ouch|bless|stun/i,
    attack: /attack|attaque|punch|coup|kick|poing|pied|frappe|strike|slash|combo|uppercut|tape/i,
    spin: /spin|roll|boule|ball|toupie|tourn|vrille/i,
  };
  O.ANIM_KINDS = KINDS;
  O.guessAnim = function (char, kind) {
    if (!char || !char.anims.length) return null;
    const re = KINDS[kind];
    const fallback = {
      run: ['walk', 'dash'], walk: ['run'], dash: ['run', 'walk'], fall: ['hurt'], hurt: ['fall'], jump: [], attack: [], spin: ['jump'], idle: [],
    }[kind] || [];
    if (re) {
      const a = char.anims.find((x) => re.test(x.name));
      if (a) return a;
    }
    for (const k of fallback) {
      const a = char.anims.find((x) => KINDS[k].test(x.name));
      if (a) return a;
    }
    if (kind === 'idle') return char.anims[0];
    return null;
  };
  O.charOf = (actor) => SR.store.char(actor.char);
})();
