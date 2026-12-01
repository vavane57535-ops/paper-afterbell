/* SpriteRush — scene evaluation (keys, anims, hit-stop, camera) and pixel-perfect drawing. */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const R = (SR.render = {});
  const store = () => SR.store;

  /* ---------- keys ---------- */
  R.evalTrack = function (keys, f, def, isStep) {
    if (!keys || !keys.length) return def;
    if (f <= keys[0].f) return keys[0].v;
    const last = keys[keys.length - 1];
    if (f >= last.f) return last.v;
    let lo = 0, hi = keys.length - 1;
    while (hi - lo > 1) {
      const mid = (lo + hi) >> 1;
      if (keys[mid].f <= f) lo = mid;
      else hi = mid;
    }
    const a = keys[lo], b = keys[hi];
    if (isStep || typeof a.v !== 'number' || a.e === 'step') return a.v;
    const t = (f - a.f) / (b.f - a.f);
    const e = (U.ease[a.e] || U.ease.linear)(t);
    return a.v + (b.v - a.v) * e;
  };

  /* ---------- animations ---------- */
  R.animLength = function (anim) {
    const fps = anim.fps || 12;
    return anim.frames.reduce((s, fr) => s + (fr.dur || 1), 0) / fps;
  };
  R.animIndexAt = function (anim, t, loopOverride) {
    const n = anim.frames.length;
    if (!n) return -1;
    if (n === 1) return 0;
    const fps = anim.fps || 12;
    const loop = loopOverride && loopOverride !== 'auto' ? loopOverride : anim.loop;
    let seq;
    if (loop === 'pingpong') {
      seq = [];
      for (let i = 0; i < n; i++) seq.push(i);
      for (let i = n - 2; i >= 1; i--) seq.push(i);
    } else seq = null;
    const order = seq || anim.frames.map((_, i) => i);
    const durs = order.map((i) => (anim.frames[i].dur || 1) / fps);
    const total = durs.reduce((a, b) => a + b, 0);
    let tt = t + 1e-9;
    if (loop === 'once') {
      if (tt >= total) return n - 1;
    } else tt = tt % total;
    for (let j = 0; j < order.length; j++) {
      if (tt < durs[j]) return order[j];
      tt -= durs[j];
    }
    return order[order.length - 1];
  };

  // Hit-stop: actors are frozen at the start of any active hit-stop window.
  R.freezeFrame = function (scene, f) {
    let m = f;
    for (const fx of scene.fx) {
      if (fx.type !== 'hitstop') continue;
      if (f >= fx.f && f < fx.f + fx.dur && fx.f < m) m = fx.f;
    }
    return m;
  };

  // Frames of hit-stop inside [a, b): the sprite-animation clock does not run during a hit-stop.
  R.frozenBetween = function (scene, a, b) {
    if (b <= a) return 0;
    const iv = [];
    for (const fx of scene.fx) {
      if (fx.type !== 'hitstop') continue;
      const s0 = Math.max(a, fx.f), e0 = Math.min(b, fx.f + fx.dur);
      if (e0 > s0) iv.push([s0, e0]);
    }
    if (!iv.length) return 0;
    iv.sort((p, q) => p[0] - q[0]);
    let total = 0, cs = iv[0][0], ce = iv[0][1];
    for (let i = 1; i < iv.length; i++) {
      if (iv[i][0] <= ce) ce = Math.max(ce, iv[i][1]);
      else {
        total += ce - cs;
        cs = iv[i][0];
        ce = iv[i][1];
      }
    }
    return total + (ce - cs);
  };

  R.animKeyAt = function (actor, f) {
    let cur = null;
    for (const k of actor.anims) {
      if (k.f <= f) {
        if (!cur || k.f >= cur.f) cur = k;
      }
    }
    if (!cur && actor.anims.length) cur = actor.anims.reduce((a, b) => (b.f < a.f ? b : a));
    return cur;
  };

  // Raw actor state at (already time-mapped) frame f.
  R.actorStateAt = function (actor, f, scene) {
    scene = scene || store().project.scene;
    const k = actor.keys;
    const st = {
      x: R.evalTrack(k.x, f, scene.w / 2),
      y: R.evalTrack(k.y, f, scene.ground),
      scale: R.evalTrack(k.scale, f, 1),
      sx: R.evalTrack(k.sx, f, 1),
      sy: R.evalTrack(k.sy, f, 1),
      rot: R.evalTrack(k.rot, f, 0),
      opacity: R.evalTrack(k.opacity, f, 1),
      flip: !!R.evalTrack(k.flip, f, false, true),
      flipY: !!R.evalTrack(k.flipY, f, false, true),
      anim: null, frameIdx: -1, frame: null, sprite: null, animKey: null,
    };
    // a character whose sheet looks to the left is turned so that "Miroir" off = looks right
    const ch = store().char(actor.char);
    st.drawFlip = st.flip !== !!(ch && ch.facesLeft);
    const ak = R.animKeyAt(actor, f);
    if (ak && ak.mode === 'rig') {
      // puppet: parts turned around their joints, interpolated towards the next pose
      if (SR.rig && SR.rig.has(ch)) {
        const pose = SR.rig.poseAt(actor, ak, f);
        const cmp = SR.rig.compose(ch, pose);
        st.animKey = ak;
        st.frameIdx = 0;
        st.drawFlip = st.flip !== !!ch.rig.facesLeft; // the puppet has its own facing
        st.pose = pose;
        st.composed = cmp;
        st.sprite = cmp.sprite;
        st.frame = { sprite: cmp.sprite.id, dur: 1, dx: 0, dy: 0 };
      }
    } else if (ak && ak.mode === 'sprite') {
      const sp = store().sprite(ak.sprite);
      if (sp) {
        st.animKey = ak;
        st.frameIdx = 0;
        st.frame = { sprite: sp.id, dur: 1, dx: 0, dy: 0 };
        st.sprite = sp;
      }
    } else if (ak) {
      const ref = store().animRef(ak.anim);
      if (ref && ref.anim.frames.length) {
        const anim = ref.anim;
        let idx;
        if (ak.mode === 'hold') idx = U.clamp(ak.frame | 0, 0, anim.frames.length - 1);
        else {
          const elapsed = Math.max(0, f - ak.f - R.frozenBetween(scene, ak.f, f));
          const tsec = (elapsed / scene.fps) * (ak.speed || 1);
          idx = R.animIndexAt(anim, tsec, ak.loop);
          if (ak.frame) {
            // optional start offset: never wraps for a play-once animation
            const loop = ak.loop && ak.loop !== 'auto' ? ak.loop : anim.loop;
            idx = loop === 'once' ? Math.min(idx + (ak.frame | 0), anim.frames.length - 1) : (idx + (ak.frame | 0)) % anim.frames.length;
          }
        }
        st.anim = anim;
        st.animKey = ak;
        st.frameIdx = idx;
        st.frame = anim.frames[idx];
        st.sprite = st.frame ? store().sprite(st.frame.sprite) : null;
      }
    }
    return st;
  };

  R.actorVisible = (actor, f) => !(actor.from != null && f < actor.from) && !(actor.to != null && actor.to !== '' && f > actor.to);

  R.actorState = function (actor, f, scene) {
    scene = scene || store().project.scene;
    return R.actorStateAt(actor, R.freezeFrame(scene, f), scene);
  };

  // World-space bounding box of the actor's current sprite (ignores rotation).
  R.actorRect = function (actor, f, st) {
    st = st || R.actorState(actor, f);
    const sp = st.sprite;
    if (!sp) return { x: st.x - 8, y: st.y - 16, w: 16, h: 16, st };
    const fr = st.frame;
    const kx = st.scale * (st.sx == null ? 1 : st.sx), ky = st.scale * (st.sy == null ? 1 : st.sy);
    const left = st.drawFlip ? st.x + kx * (sp.px - fr.dx - sp.w) : st.x + kx * (-sp.px + fr.dx);
    const top = st.y + ky * (-sp.py + fr.dy);
    return { x: left, y: top, w: sp.w * kx, h: sp.h * ky, st };
  };

  /* ---------- camera ---------- */
  R.cameraAt = function (scene, f) {
    const k = scene.camera.keys;
    return {
      x: R.evalTrack(k.x, f, scene.w / 2),
      y: R.evalTrack(k.y, f, scene.h / 2),
      zoom: Math.max(0.05, R.evalTrack(k.zoom, f, 1)),
      rot: (R.evalTrack(k.rot, f, 0) * Math.PI) / 180,
      // 3D camera (used with a 3D set): turn around the action, camera height, distance
      yaw: R.evalTrack(k.yaw, f, 0),
      height: k.height && k.height.length ? R.evalTrack(k.height, f, 40) : null,
      dist: Math.max(40, R.evalTrack(k.dist, f, 320)),
    };
  };
  R.shakeAt = function (scene, f) {
    let x = 0, y = 0;
    for (const fx of scene.fx) {
      if (fx.type !== 'shake' || f < fx.f || f >= fx.f + fx.dur) continue;
      const p = Object.assign({ intensity: 4, axis: 'xy', decay: true }, fx.p || {});
      const k = f - fx.f;
      const amp = p.intensity * (p.decay ? 1 - k / fx.dur : 1);
      const r = U.rng(U.hash(fx.id, f));
      const ax = p.axis !== 'y' ? (r() * 2 - 1) * amp : 0;
      const ay = p.axis !== 'x' ? (r() * 2 - 1) * amp : 0;
      x += ax;
      y += ay;
    }
    return { x: Math.round(x), y: Math.round(y) };
  };

  /* ---------- derived bitmaps ---------- */
  R.spriteImg = (sp) => (sp ? SR.assets.getImg(sp.img) : null);
  R.silhouette = function (sp, color) {
    const key = 'sil:' + sp.img + ':' + color;
    let c = SR.assets.cache.get(key);
    if (c) return c;
    const src = R.spriteImg(sp);
    if (!src) return null;
    c = U.canvas(src.width, src.height);
    const x = U.ctx2d(c);
    x.drawImage(src, 0, 0);
    x.globalCompositeOperation = 'source-in';
    x.fillStyle = color;
    x.fillRect(0, 0, c.width, c.height);
    SR.assets.cache.set(key, c);
    return c;
  };
  R.aura = function (sp, color, size) {
    const key = 'aura:' + sp.img + ':' + color + ':' + size;
    let c = SR.assets.cache.get(key);
    if (c) return c;
    const sil = R.silhouette(sp, color);
    if (!sil) return null;
    c = U.canvas(sil.width + size * 2, sil.height + size * 2);
    const x = U.ctx2d(c);
    for (let dy = -size; dy <= size; dy++)
      for (let dx = -size; dx <= size; dx++) {
        if (Math.abs(dx) + Math.abs(dy) > size + (size > 1 ? 1 : 0)) continue;
        x.drawImage(sil, size + dx, size + dy);
      }
    SR.assets.cache.set(key, c);
    return c;
  };

  /* ---------- view + placement ---------- */
  function makeView(cx, cy, k, rot, outW, outH) {
    return { cx, cy, k, rot, ox: outW / 2, oy: outH / 2 };
  }
  /* ---------- 3D sets: the action stands on a line (z = 0) of a 3D world; sprites are billboards ---------- */
  R.envAt = function (scene, f) {
    if (!scene.envs) return null;
    for (let i = scene.envs.length - 1; i >= 0; i--) {
      const e = scene.envs[i];
      if (e.hidden) continue;
      if (e.from != null && e.from !== '' && f < e.from) continue;
      if (e.to != null && e.to !== '' && f > e.to) continue;
      return e;
    }
    return null;
  };
  // camera in 3D: it turns (yaw) around the point of the action line under the 2D camera
  R.setup3d = function (v, cam, scene) {
    const yaw = (cam.yaw * Math.PI) / 180;
    const D = cam.dist;
    const G = scene.ground;
    const Hc = cam.height != null ? cam.height : G - v.cy;
    const fx = Math.sin(yaw), fz = Math.cos(yaw);
    v.p3 = {
      yaw, D, G, Hc, f: v.k * D,
      fx, fz, rx: fz, rz: -fx,
      Cx: v.cx - D * fx, Cz: -D * fz,
      yh: v.oy + v.k * (G - v.cy - Hc),
      mirror: fz < 0,
    };
    return v.p3;
  };
  // 3D point (X along the action, Y up from the ground, Z depth) -> screen before roll + scale
  R.proj3 = function (v, X, Y, Z) {
    const p = v.p3;
    const rx = X - p.Cx, ry = Y - p.Hc, rz = Z - p.Cz;
    const depth = rx * p.fx + rz * p.fz;
    if (depth < 2) return null;
    const lat = rx * p.rx + rz * p.rz;
    const s = p.f / depth;
    return { x: v.ox + lat * s, y: p.yh - ry * s, s, depth };
  };
  function roll(v, x, y) {
    if (!v.rot) return [x, y];
    const c = Math.cos(v.rot), s = Math.sin(v.rot), dx = x - v.ox, dy = y - v.oy;
    return [dx * c - dy * s + v.ox, dx * s + dy * c + v.oy];
  }
  R.worldToScreen = (v, wx, wy) => {
    if (v.p3) {
      const q = R.proj3(v, wx, v.p3.G - wy, 0);
      if (!q) return [-99999, -99999];
      return roll(v, q.x, q.y);
    }
    const dx = (wx - v.cx) * v.k, dy = (wy - v.cy) * v.k;
    if (!v.rot) return [dx + v.ox, dy + v.oy];
    const c = Math.cos(v.rot), s = Math.sin(v.rot);
    return [dx * c - dy * s + v.ox, dx * s + dy * c + v.oy];
  };
  R.screenToWorld = (v, sx, sy) => {
    let dx = sx - v.ox, dy = sy - v.oy;
    if (v.rot) {
      const c = Math.cos(-v.rot), s = Math.sin(-v.rot);
      const rx = dx * c - dy * s, ry = dx * s + dy * c;
      dx = rx;
      dy = ry;
    }
    if (v.p3) {
      // ray through the pixel, crossing the action plane z = 0
      const p = v.p3, u = dx / p.f, w = (p.yh - (dy + v.oy)) / p.f;
      const dz = p.fz + p.rz * u;
      if (Math.abs(dz) > 1e-4) {
        const t = -p.Cz / dz;
        const X = p.Cx + t * (p.fx + p.rx * u), Y = p.Hc + t * w;
        return [X, p.G - Y];
      }
    }
    return [dx / v.k + v.cx, dy / v.k + v.cy];
  };

  // Draw img covering world rect (left, top, w, h); crisp when no rotation.
  function place(ctx, v, img, left, top, w, h, flip, alpha, flipV) {
    if (!img || w === 0 || h === 0) return;
    ctx.globalAlpha = alpha == null ? 1 : alpha;
    if (v.p3) {
      // billboard: the centre is projected, the picture keeps facing the camera
      const q = R.proj3(v, left + w / 2, v.p3.G - (top + h / 2), 0);
      if (!q) return (ctx.globalAlpha = 1);
      const sw = Math.abs(w) * q.s, shh = Math.abs(h) * q.s;
      const fl = !!flip !== !!v.p3.mirror;
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      if (v.rot) {
        ctx.translate(v.ox, v.oy);
        ctx.rotate(v.rot);
        ctx.translate(-v.ox, -v.oy);
      }
      const x0 = Math.round(q.x - sw / 2), x1 = Math.round(q.x + sw / 2), y0 = Math.round(q.y - shh / 2), y1 = Math.round(q.y + shh / 2);
      if (x1 > x0 && y1 > y0) {
        ctx.translate(fl ? x0 + x1 : 0, flipV ? y0 + y1 : 0);
        ctx.scale(fl ? -1 : 1, flipV ? -1 : 1);
        ctx.drawImage(img, x0, y0, x1 - x0, y1 - y0);
      }
      ctx.restore();
      ctx.globalAlpha = 1;
      return;
    }
    if (!v.rot) {
      const x0 = Math.round((left - v.cx) * v.k + v.ox), x1 = Math.round((left + w - v.cx) * v.k + v.ox);
      const y0 = Math.round((top - v.cy) * v.k + v.oy), y1 = Math.round((top + h - v.cy) * v.k + v.oy);
      if (x1 <= x0 || y1 <= y0) return;
      if (flip || flipV) {
        ctx.setTransform(flip ? -1 : 1, 0, 0, flipV ? -1 : 1, flip ? x0 + x1 : 0, flipV ? y0 + y1 : 0);
        ctx.drawImage(img, x0, y0, x1 - x0, y1 - y0);
        ctx.setTransform(1, 0, 0, 1, 0, 0);
      } else ctx.drawImage(img, x0, y0, x1 - x0, y1 - y0);
    } else {
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.translate(v.ox, v.oy);
      ctx.rotate(v.rot);
      ctx.scale(v.k, v.k);
      ctx.translate(-v.cx, -v.cy);
      if (flip) {
        ctx.translate(left * 2 + w, 0);
        ctx.scale(-1, 1);
      }
      if (flipV) {
        ctx.translate(0, top * 2 + h);
        ctx.scale(1, -1);
      }
      ctx.drawImage(img, left, top, w, h);
      ctx.restore();
    }
    ctx.globalAlpha = 1;
  }

  // Draw a sprite image with an object rotation around the anchor (ax, ay).
  function placeRot(ctx, v, img, ax, ay, rotDeg, kx, ky, flip, flipV, lx, ly, alpha) {
    ctx.save();
    ctx.globalAlpha = alpha == null ? 1 : alpha;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.translate(v.ox, v.oy);
    if (v.rot) ctx.rotate(v.rot);
    if (v.p3) {
      const q = R.proj3(v, ax, v.p3.G - ay, 0);
      if (!q) return ctx.restore();
      ctx.translate(q.x - v.ox, q.y - v.oy);
      ctx.scale(q.s, q.s);
      if (v.p3.mirror) ctx.scale(-1, 1);
    } else {
      ctx.scale(v.k, v.k);
      ctx.translate(-v.cx, -v.cy);
      ctx.translate(ax, ay);
    }
    ctx.rotate((rotDeg * Math.PI) / 180);
    ctx.scale(flip ? -kx : kx, ky);
    if (flipV) {
      ctx.translate(0, ly * 2 + img.height);
      ctx.scale(1, -1);
    }
    ctx.drawImage(img, lx, ly);
    ctx.restore();
  }

  // Draw one sprite image for an actor state (image can be sprite, silhouette or aura).
  function drawSpriteState(ctx, v, st, img, alpha, pad, offX, snap) {
    const sp = st.sprite;
    const fr = st.frame;
    pad = pad || 0;
    let ax = st.x + (offX || 0), ay = st.y;
    if (snap) {
      ax = Math.round(ax);
      ay = Math.round(ay);
    }
    const kx = st.scale * (st.sx == null ? 1 : st.sx), ky = st.scale * (st.sy == null ? 1 : st.sy);
    const flip = st.drawFlip == null ? st.flip : st.drawFlip;
    if (Math.abs(st.rot) > 0.01) {
      placeRot(ctx, v, img, ax, ay, st.rot, kx, ky, flip, st.flipY, -sp.px + fr.dx - pad, -sp.py + fr.dy - pad, alpha);
      return;
    }
    const w = (sp.w + pad * 2) * kx, h = (sp.h + pad * 2) * ky;
    const left = flip ? ax + kx * (sp.px - fr.dx - sp.w - pad) : ax + kx * (-sp.px + fr.dx - pad);
    const top = ay + ky * (-sp.py + fr.dy - pad);
    place(ctx, v, img, left, top, w, h, flip, alpha, st.flipY);
  }

  const RGB_GHOSTS = ['#ff3355', '#5be35b', '#4cc2ff'];

  R.drawActor = function (ctx, v, actor, f, scene, opts) {
    if (!R.actorVisible(actor, f)) return;
    const snap = scene.pixelSnap !== false;
    const fa = R.freezeFrame(scene, f);
    const st = R.actorStateAt(actor, fa, scene);
    if (!st.sprite) return;
    const active = actor.fx.filter((x) => f >= x.f && f < x.f + x.dur);
    const P = (x) => Object.assign(SR.fx.defaults(SR.fx.actorTypes[x.type] ? SR.fx.actorTypes[x.type].params : {}), x.p || {});
    // blink = invisible on odd beats
    for (const x of active)
      if (x.type === 'blink') {
        const p = P(x);
        if (Math.floor((f - x.f) / Math.max(1, p.interval)) % 2 === 1) return;
      }
    const op = U.clamp(st.opacity, 0, 1);
    if (op <= 0) return;
    if (opts && opts.silhouette) {
      // impact frame: the fighter becomes a flat silhouette
      drawSpriteState(ctx, v, st, R.silhouette(st.sprite, opts.silhouette), op > 0.4 ? 1 : 0, 0, 0, snap);
      return;
    }
    // afterimages (including fading tail after the effect ends)
    for (const x of actor.fx) {
      if (x.type !== 'afterimage') continue;
      const p = P(x);
      const tailEnd = x.f + x.dur + p.count * p.gap;
      if (f < x.f || f >= tailEnd) continue;
      for (let i = p.count; i >= 1; i--) {
        const tf = fa - i * p.gap;
        if (tf < x.f - p.gap || tf > x.f + x.dur) continue;
        const gs = R.actorStateAt(actor, tf, scene);
        if (!gs.sprite) continue;
        const a = op * p.opacity * ((p.count + 1 - i) / p.count) * U.clamp(gs.opacity, 0, 1);
        let img;
        if (p.mode === 'ghost') img = R.spriteImg(gs.sprite);
        else if (p.mode === 'rgb') img = R.silhouette(gs.sprite, RGB_GHOSTS[i % 3]);
        else img = R.silhouette(gs.sprite, p.color);
        drawSpriteState(ctx, v, gs, img, a, 0, 0, snap);
      }
    }
    let offX = 0;
    for (const x of active)
      if (x.type === 'shake') {
        const p = P(x);
        const k = f - x.f;
        offX += ((k % 2 === 0 ? 1 : -1) * Math.round(p.intensity * (1 - k / (x.dur + 1)) + 0.49)) || 0;
      }
    for (const x of active)
      if (x.type === 'aura') {
        const p = P(x);
        const a = p.flicker ? ((f >> 1) % 2 ? 0.95 : 0.55) : 0.85;
        const img = R.aura(st.sprite, p.color, p.size | 0);
        if (img) drawSpriteState(ctx, v, st, img, a * op, p.size | 0, offX, snap);
      }
    const flash = active.find((x) => x.type === 'flash');
    let drawn = false;
    if (flash) {
      const p = P(flash);
      if (!p.blink || (f - flash.f) % 2 === 0) {
        drawSpriteState(ctx, v, st, R.silhouette(st.sprite, p.color), op, 0, offX, snap);
        drawn = true;
      }
    }
    if (!drawn) {
      drawSpriteState(ctx, v, st, R.spriteImg(st.sprite), op, 0, offX, snap);
      for (const x of active)
        if (x.type === 'tint') {
          const p = P(x);
          drawSpriteState(ctx, v, st, R.silhouette(st.sprite, p.color), op * p.amount, 0, offX, snap);
        }
    }
    if (opts && opts.onActor) opts.onActor(actor, st);
  };

  function drawLayer(ctx, layer, f, scene, cam, sh, outW, outH, S) {
    if (layer.hidden) return;
    if (layer.from != null && layer.from !== '' && f < layer.from) return;
    if (layer.to != null && layer.to !== '' && f > layer.to) return;
    const img = SR.assets.getImg(layer.img);
    if (!img) return;
    const p = layer.parallax == null ? 1 : layer.parallax;
    const z = Math.max(0.05, 1 + (cam.zoom - 1) * p);
    const lcx = cam.x * p + (scene.w / 2) * (1 - p) + sh.x;
    const lcy = cam.y * p + (scene.h / 2) * (1 - p) + sh.y;
    const v = makeView(lcx, lcy, z * S, cam.rot, outW, outH);
    const t = f / scene.fps;
    const sc = layer.scale || 1;
    const w = img.width * sc, h = img.height * sc;
    if (!(w > 0.5) || !(h > 0.5)) return;
    let ox = (layer.x || 0) + (layer.scrollX || 0) * t;
    let oy = (layer.y || 0) + (layer.scrollY || 0) * t;
    const halfW = outW / 2 / v.k + (v.rot ? Math.max(outW, outH) / v.k : 0);
    const halfH = outH / 2 / v.k + (v.rot ? Math.max(outW, outH) / v.k : 0);
    const xs = [], ys = [];
    if (layer.repeatX) {
      const i0 = Math.floor((lcx - halfW - ox) / w), i1 = Math.min(Math.floor((lcx + halfW - ox) / w), i0 + 300);
      for (let i = i0; i <= i1; i++) xs.push(ox + i * w);
    } else xs.push(ox);
    if (layer.repeatY) {
      const j0 = Math.floor((lcy - halfH - oy) / h), j1 = Math.min(Math.floor((lcy + halfH - oy) / h), j0 + 300);
      for (let j = j0; j <= j1; j++) ys.push(oy + j * h);
    } else ys.push(oy);
    const a = layer.opacity == null ? 1 : layer.opacity;
    for (const yy of ys) for (const xx of xs) place(ctx, v, img, xx, yy, w, h, !!layer.flip, a);
  }

  /* ---------- 3D set: sky panorama + ground seen in perspective + objects (billboards) ---------- */
  const texCache = new Map();
  function texData(id) {
    let t = texCache.get(id);
    if (t) return t;
    const img = SR.assets.getImg(id);
    if (!img || !img.width) return null;
    const c = U.canvas(img.width, img.height);
    const x = c.getContext('2d', { willReadFrequently: true });
    x.drawImage(img, 0, 0);
    t = { w: img.width, h: img.height, d: new Uint32Array(x.getImageData(0, 0, img.width, img.height).data.buffer) };
    texCache.set(id, t);
    return t;
  }
  R.clearEnvCache = () => texCache.clear();
  function rgb32(hex) {
    const [r, g, b] = U.hexToRgb(hex || '#000000');
    return { r, g, b };
  }
  let envBuf = null;
  // the set at art resolution (crisp pixels), then scaled and rolled like the rest
  R.drawEnv = function (ctx, v, env, scene, f, S) {
    const p = v.p3;
    const m = v.rot ? Math.ceil(scene.w * 0.22) : 0;
    const W = scene.w + 2 * m, H = scene.h + 2 * m;
    if (!envBuf || envBuf.width !== W || envBuf.height !== H) envBuf = U.canvas(W, H);
    const bx = envBuf.getContext('2d', { willReadFrequently: true });
    const im = bx.createImageData(W, H);
    const out = new Uint32Array(im.data.buffer);
    const fb = p.f / S, yh = H / 2 + (p.yh - v.oy) / S, cxb = W / 2;
    const sky = env.sky ? texData(env.sky) : null, gnd = env.ground ? texData(env.ground) : null;
    const fog = rgb32(env.fog || scene.bg || '#000000');
    const fogN = env.fogNear == null ? 500 : env.fogNear, fogF = Math.max(fogN + 1, env.fogFar == null ? 2600 : env.fogFar);
    const tile = env.tile || 1;
    const yawDeg = (p.yaw * 180) / Math.PI;
    const skyRow = env.skyRow == null ? (sky ? sky.h * 0.75 : 0) : env.skyRow;
    const pxDeg = sky ? (sky.w / 360) * (env.skyStretch || 1) : 1;
    const colAng = new Float32Array(W);
    for (let x = 0; x < W; x++) colAng[x] = Math.atan((x + 0.5 - cxb) / fb);
    for (let y = 0; y < H; y++) {
      const dy = y + 0.5 - yh;
      const row = y * W;
      if (dy > 0.5 && gnd) {
        const t = (p.Hc * fb) / dy;                  // distance of this row's ground
        const a = Math.min(1, Math.max(0, (t - fogN) / (fogF - fogN)));
        const ia = 1 - a;
        for (let x = 0; x < W; x++) {
          const u = (x + 0.5 - cxb) / fb;
          const X = p.Cx + t * (p.fx + p.rx * u), Z = p.Cz + t * (p.fz + p.rz * u);
          let tx = Math.floor(X / tile) % gnd.w, tz = Math.floor(Z / tile) % gnd.h;
          if (tx < 0) tx += gnd.w;
          if (tz < 0) tz += gnd.h;
          const c = gnd.d[tz * gnd.w + tx];
          if (a <= 0) out[row + x] = c | 0xff000000;
          else {
            const r = (c & 255) * ia + fog.r * a, g = ((c >>> 8) & 255) * ia + fog.g * a, b = ((c >>> 16) & 255) * ia + fog.b * a;
            out[row + x] = 0xff000000 | (b << 16) | (g << 8) | r;
          }
        }
      } else if (sky) {
        const el = (Math.atan(-dy / fb) * 180) / Math.PI;
        let sv = Math.floor(skyRow - el * pxDeg);
        if (sv < 0) sv = 0;
        if (sv >= sky.h) sv = sky.h - 1;
        const srow = sv * sky.w;
        for (let x = 0; x < W; x++) {
          let su = Math.floor(((yawDeg + (colAng[x] * 180) / Math.PI) / 360) * sky.w * (env.skyStretch || 1)) % sky.w;
          if (su < 0) su += sky.w;
          out[row + x] = sky.d[srow + su] | 0xff000000;
        }
      } else {
        const c = 0xff000000 | (fog.b << 16) | (fog.g << 8) | fog.r;
        for (let x = 0; x < W; x++) out[row + x] = c;
      }
    }
    bx.putImageData(im, 0, 0);
    // soft shadows under the fighters (on the ground, even while they jump)
    if (env.shadows !== false) {
      bx.fillStyle = env.shadowColor || 'rgba(0,0,0,0.35)';
      for (const a of scene.actors) {
        if (!R.actorVisible(a, f) || a.noShadow) continue;
        const st = R.actorState(a, f, scene);
        if (!st.sprite || st.opacity < 0.5) continue;
        const ch = SR.store.char(a.char);
        if (ch && ch.noShadow) continue;
        const q = R.proj3(v, st.x, 0, 0);
        if (!q) continue;
        const hgt = Math.max(0, p.G - st.y);
        const k = Math.max(0, 1 - hgt / 120);
        if (k <= 0.05) continue;
        const rw = Math.max(2, (st.sprite.w * 0.36 * st.scale * q.s * (0.6 + 0.4 * k)) / S);
        const sx = (q.x - v.ox) / S + W / 2, sy = (q.y - v.oy) / S + H / 2;
        const rh = Math.max(1, rw * Math.min(0.5, Math.max(0.12, (p.Hc / Math.max(40, q.depth)) * 1.6)));
        bx.globalAlpha = 0.9 * k;
        bx.beginPath();
        bx.ellipse(Math.round(sx), Math.round(sy), rw, rh, 0, 0, Math.PI * 2);
        bx.fill();
      }
      bx.globalAlpha = 1;
    }
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.translate(v.ox, v.oy);
    if (v.rot) ctx.rotate(v.rot);
    ctx.drawImage(envBuf, (-W / 2) * S, (-H / 2) * S, W * S, H * S);
    ctx.restore();
  };
  // objects of the set (rocks, pillars, trees...): billboards standing on the ground
  R.drawEnvObjects = function (ctx, v, env, front) {
    const p = v.p3;
    if (!env.objects || !env.objects.length) return;
    const fog = env.fog || '#000000';
    const fogN = env.fogNear == null ? 500 : env.fogNear, fogF = Math.max(fogN + 1, env.fogFar == null ? 2600 : env.fogFar);
    const list = [];
    for (const o of env.objects) {
      const q = R.proj3(v, o.x, 0, o.z || 0);
      if (!q || q.depth < (env.nearClip || 170)) continue;   // too close to the lens: would cover the picture
      const isFront = q.depth < p.D * 0.97;
      if (isFront !== !!front) continue;
      list.push({ o, q });
    }
    list.sort((a, b) => b.q.depth - a.q.depth);
    for (const { o, q } of list) {
      const img = SR.assets.getImg(o.img);
      if (!img) continue;
      const k = (o.scale || 1) * q.s;
      const w = img.width * k, h = img.height * k;
      if (w < 1 || h < 1 || w > 6000) continue;
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      if (v.rot) {
        ctx.translate(v.ox, v.oy);
        ctx.rotate(v.rot);
        ctx.translate(-v.ox, -v.oy);
      }
      const x0 = Math.round(q.x - w / 2), y0 = Math.round(q.y - h);
      const fl = !!o.flip !== !!p.mirror;
      if (fl) {
        ctx.translate(x0 * 2 + Math.round(w), 0);
        ctx.scale(-1, 1);
      }
      ctx.drawImage(img, x0, y0, Math.round(w), Math.round(h));
      const a = Math.min(1, Math.max(0, (q.depth - fogN) / (fogF - fogN)));
      if (a > 0.02) {
        const key = 'envsil:' + o.img + ':' + fog;
        let sil = SR.assets.cache.get(key);
        if (!sil) {
          sil = U.canvas(img.width, img.height);
          const sx = U.ctx2d(sil);
          sx.drawImage(img, 0, 0);
          sx.globalCompositeOperation = 'source-in';
          sx.fillStyle = fog;
          sx.fillRect(0, 0, img.width, img.height);
          SR.assets.cache.set(key, sil);
        }
        ctx.globalAlpha = a;
        ctx.drawImage(sil, x0, y0, Math.round(w), Math.round(h));
      }
      ctx.restore();
    }
  };
  // impact frame: flat colour, burst lines from the hit, fighters as silhouettes
  function impactFrame(ctx, v, fx, f, outW, outH) {
    const p = Object.assign(SR.fx.defaults(SR.fx.types.impactframe.params), fx.p || {});
    const COL = { blanc: ['#ffffff', '#000000', '#14101e'], noir: ['#000000', '#ffffff', '#ffffff'], rouge: ['#d81c34', '#14080c', '#ffffff'], bleu: ['#1c3cd8', '#060818', '#ffffff'] }[p.mode] || ['#ffffff', '#000000', '#14101e'];
    const alt = p.alternate && (f - fx.f) % 2 === 1;
    const bg = alt ? COL[1] : COL[0], ink = alt ? COL[0] : COL[1], lines = alt ? COL[0] : COL[2];
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, outW, outH);
    const [cx, cy] = R.worldToScreen(v, fx.x, fx.y);
    const rng = U.rng(U.hash(fx.id, f));
    const Rr = Math.hypot(outW, outH);
    ctx.fillStyle = lines;
    const n = p.rays | 0;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + rng() * 0.3;
      const wdt = (0.02 + rng() * 0.05);
      const r0 = (0.08 + rng() * 0.12) * Rr;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
      ctx.lineTo(cx + Math.cos(a - wdt) * Rr, cy + Math.sin(a - wdt) * Rr);
      ctx.lineTo(cx + Math.cos(a + wdt) * Rr, cy + Math.sin(a + wdt) * Rr);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
    return ink;
  }

  R.fxActive = function (scene, fx, f) {
    if (f < fx.f) return false;
    if (f < fx.f + fx.dur) return true;
    if (fx.type === 'fade' && (fx.p || {}).mode !== 'in') {
      // a fade-out keeps the screen covered until the next fade starts
      let next = Infinity;
      for (const o of scene.fx) if (o !== fx && o.type === 'fade' && o.f > fx.f && o.f < next) next = o.f;
      return f < next;
    }
    return false;
  };

  /* ---------- main entry ---------- */
  // opts: { scale, outW, outH, editor (bool), overlay(ctx, view) }
  R.drawScene = function (ctx, f, opts) {
    const scene = store().project.scene;
    const S = opts.scale;
    const outW = opts.outW || Math.round(scene.w * S);
    const outH = opts.outH || Math.round(scene.h * S);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = scene.bg || '#000';
    ctx.fillRect(0, 0, outW, outH);
    const cam = R.cameraAt(scene, f);
    const sh = R.shakeAt(scene, f);
    const v = makeView(cam.x + sh.x, cam.y + sh.y, cam.zoom * S, cam.rot, outW, outH);
    const env = R.envAt(scene, f);
    if (env) {
      R.setup3d(v, cam, scene);
      R.drawEnv(ctx, v, env, scene, f, S);
    }
    R.lastView = v;

    for (const l of scene.layers) if (!l.front) drawLayer(ctx, l, f, scene, cam, sh, outW, outH, S);
    if (env) R.drawEnvObjects(ctx, v, env, false);
    let ifx = null;
    for (const fx of scene.fx) if (fx.type === 'impactframe' && f >= fx.f && f < fx.f + fx.dur) ifx = fx;
    if (ifx) {
      // impact frame: everything flat, the fighters as silhouettes
      const ink = impactFrame(ctx, v, ifx, f, outW, outH);
      for (const a of scene.actors) if (!(opts.hide && opts.hide.has(a.id))) R.drawActor(ctx, v, a, f, scene, Object.assign({}, opts, { silhouette: ink }));
    }

    const worldFx = (behind) => {
      if (ifx) return;
      for (const fx of scene.fx) {
        if (!!fx.behind !== behind) continue;
        const def = SR.fx.types[fx.type];
        if (!def || def.space !== 'world' || def.special) continue;
        if (f < fx.f || f >= fx.f + fx.dur) continue;
        const r = SR.fx.renderWorld(fx, f - fx.f);
        if (!r) continue;
        const sc = (fx.p && fx.p.scale) || 1;
        let x = fx.x, y = fx.y;
        if (scene.pixelSnap !== false) {
          x = Math.round(x);
          y = Math.round(y);
        }
        place(ctx, v, r.canvas, x - r.ox * sc, y - r.oy * sc, r.canvas.width * sc, r.canvas.height * sc, false, 1);
      }
    };
    worldFx(true);
    if (!ifx) {
      let order = scene.actors;
      if (v.p3 && Math.abs(Math.sin(v.p3.yaw)) > 0.35) {
        // seen from the side of the line: the nearest fighter is drawn last
        const dep = new Map();
        for (const a of scene.actors) {
          const st = R.actorState(a, f, scene);
          const q = R.proj3(v, st.x, 0, 0);
          dep.set(a, q ? q.depth : 0);
        }
        order = scene.actors.slice().sort((a, b) => dep.get(b) - dep.get(a));
      }
      for (const a of order) if (!(opts.hide && opts.hide.has(a.id))) R.drawActor(ctx, v, a, f, scene, opts);
    }
    worldFx(false);
    if (env && !ifx) R.drawEnvObjects(ctx, v, env, true);
    if (!ifx) for (const l of scene.layers) if (l.front) drawLayer(ctx, l, f, scene, cam, sh, outW, outH, S);

    // screen effects
    for (const fx of scene.fx) {
      const def = SR.fx.types[fx.type];
      if (!def || def.space !== 'screen') continue;
      if (!R.fxActive(scene, fx, f)) continue;
      const k = Math.min(f - fx.f, fx.dur - 1);
      const p = Object.assign(SR.fx.defaults(def.params), fx.p || {});
      if (def.direct) {
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        def.direct(ctx, outW, outH, p, k, fx.dur, S);
      } else {
        const c = SR.fx.renderScreen(fx, k, scene.w, scene.h, scene.fps);
        if (c) {
          ctx.setTransform(1, 0, 0, 1, 0, 0);
          ctx.drawImage(c, 0, 0, outW, outH);
        }
      }
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    if (opts.overlay) opts.overlay(ctx, v, cam);
    return v;
  };

  // Render a frame into a new canvas at integer scale.
  R.frameCanvas = function (f, scale) {
    const sc = store().project.scene;
    const c = U.canvas(sc.w * scale, sc.h * scale);
    const ctx = c.getContext('2d', { alpha: false });
    R.drawScene(ctx, f, { scale });
    return c;
  };
})();
