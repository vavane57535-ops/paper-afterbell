/* SpriteRush — puppets ("pantins"): a character cut into body parts that turn around their joints.

char.rig = {
  parts: [ { id, name, sprite, parent, jx, jy, z, rest } ],
  alts: [ { id, name, part, sprite } ]     other pictures for a part (open hand, fist...), usable by name in pose.s
  facesLeft: the parts were cut from pictures looking to the left
     sprite = the part's picture (a sprite of the character; its px/py = the joint it turns around)
     parent = id of the part it hangs from (null for the root, usually the hips/torso)
     jx, jy = where this part's joint sits, measured from the PARENT's joint, in the parent's unrotated picture
              (for the root: from the actor's feet point)
     z      = drawing order (small = behind), rest = angle added to every pose
  poses: [ { id, name, pose } ]            saved poses
}
A pose = { a: { partId: degrees }, ox, oy, s: { partId: spriteId }, h: { partId: true }, z: { partId: order }, plant }
   a = angle of each part relative to its parent, s = picture swaps (fist / open hand...), h = hidden parts,
   z = drawing order changes for this pose (an arm passing in front of the body...),
   ox/oy = whole-body shift, plant (default true) = the lowest pixel stays on the actor's feet line.
An actor animates its puppet with anim keys { f, mode: 'rig', pose, e } (e = ease towards the next pose).
*/
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const store = () => SR.store;
  const G = (SR.rig = {});
  G.QA = 2; // angle step (degrees): pixel-art rotations are cached per step

  /* ---------- pixel-art rotation ---------- */
  // Upscale x8 with Scale2x (EPX) three times, then rotate with nearest sampling at pixel centres:
  // the classic "RotSprite" idea, which keeps outlines clean instead of the jagged look of plain rotation.
  const up8 = new Map();
  function pixels32(img) {
    const c = img.getContext ? img : null;
    const ctx = c ? c.getContext('2d', { willReadFrequently: true }) : null;
    let data;
    if (ctx) data = ctx.getImageData(0, 0, img.width, img.height);
    else {
      const t = U.canvas(img.width, img.height);
      const x = t.getContext('2d', { willReadFrequently: true });
      x.drawImage(img, 0, 0);
      data = x.getImageData(0, 0, img.width, img.height);
    }
    const p = new Uint32Array(data.data.buffer.slice(0));
    for (let i = 0; i < p.length; i++) if ((p[i] >>> 24) < 16) p[i] = 0;
    return p;
  }
  function scale2x(src, w, h) {
    const W = w * 2;
    const out = new Uint32Array(W * h * 2);
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const P = src[y * w + x];
        const A = y > 0 ? src[(y - 1) * w + x] : P;
        const B = x < w - 1 ? src[y * w + x + 1] : P;
        const C = x > 0 ? src[y * w + x - 1] : P;
        const D = y < h - 1 ? src[(y + 1) * w + x] : P;
        const o = 2 * y * W + 2 * x;
        out[o] = C === A && C !== D && A !== B ? A : P;
        out[o + 1] = A === B && A !== C && B !== D ? B : P;
        out[o + W] = D === C && D !== B && C !== A ? C : P;
        out[o + W + 1] = B === D && B !== A && D !== C ? D : P;
      }
    return out;
  }
  function getUp8(sp) {
    let u = up8.get(sp.img);
    if (u) return u;
    const img = SR.assets.getImg(sp.img);
    if (!img) return null;
    let w = img.width, h = img.height;
    let d = pixels32(img);
    for (let k = 0; k < 3; k++) {
      d = scale2x(d, w, h);
      w *= 2;
      h *= 2;
    }
    u = { w, h, d };
    up8.set(sp.img, u);
    return u;
  }
  const rotCache = new Map();
  G.normAngle = (deg) => ((((deg + 180) % 360) + 360) % 360) - 180;
  // The part picture turned by `deg` around its joint: { canvas, px, py } (px/py = the joint inside the canvas).
  G.rotated = function (sp, deg) {
    deg = G.normAngle(Math.round(deg / G.QA) * G.QA);
    const key = sp.id + '@' + deg;
    let r = rotCache.get(key);
    if (r) return r;
    const src = SR.assets.getImg(sp.img);
    if (!src) return null;
    if (deg === 0) {
      r = { canvas: src, px: sp.px, py: sp.py };
      rotCache.set(key, r);
      return r;
    }
    const u = getUp8(sp);
    const a = (deg * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
    const xs = [], ys = [];
    for (const [x, y] of [[0, 0], [sp.w, 0], [0, sp.h], [sp.w, sp.h]]) {
      const dx = x - sp.px, dy = y - sp.py;
      xs.push(dx * c - dy * s);
      ys.push(dx * s + dy * c);
    }
    const minX = Math.floor(Math.min(...xs)) - 1, maxX = Math.ceil(Math.max(...xs)) + 1;
    const minY = Math.floor(Math.min(...ys)) - 1, maxY = Math.ceil(Math.max(...ys)) + 1;
    const W = maxX - minX, H = maxY - minY;
    const cv = U.canvas(W, H);
    const ctx = cv.getContext('2d');
    const out = ctx.createImageData(W, H);
    const o32 = new Uint32Array(out.data.buffer);
    for (let v = 0; v < H; v++) {
      const oy = minY + v + 0.5;
      for (let q = 0; q < W; q++) {
        const ox = minX + q + 0.5;
        const sx = ox * c + oy * s + sp.px, sy = -ox * s + oy * c + sp.py;
        const ix = Math.floor(sx * 8), iy = Math.floor(sy * 8);
        if (ix < 0 || iy < 0 || ix >= u.w || iy >= u.h) continue;
        o32[v * W + q] = u.d[iy * u.w + ix];
      }
    }
    ctx.putImageData(out, 0, 0);
    r = { canvas: cv, px: -minX, py: -minY };
    rotCache.set(key, r);
    return r;
  };

  /* ---------- parts & poses ---------- */
  G.has = (char) => !!(char && char.rig && char.rig.parts && char.rig.parts.length);
  G.part = function (rig, ref) {
    if (!rig || ref == null) return null;
    return rig.parts.find((p) => p.id === ref) || rig.parts.find((p) => p.name.toLowerCase() === String(ref).toLowerCase()) || null;
  };
  G.order = function (rig) {
    // parents before children
    const out = [], seen = new Set();
    const visit = (p, depth) => {
      if (seen.has(p.id) || depth > 64) return;
      if (p.parent) {
        const q = rig.parts.find((x) => x.id === p.parent);
        if (q) visit(q, depth + 1);
      }
      seen.add(p.id);
      out.push(p);
    };
    rig.parts.forEach((p) => visit(p, 0));
    return out;
  };
  G.emptyPose = () => ({ a: {}, ox: 0, oy: 0 });
  // Accept part names or ids; returns a clean pose with ids.
  G.normalize = function (rig, pose) {
    const p = { a: {}, ox: Number((pose && pose.ox) || 0), oy: Number((pose && pose.oy) || 0) };
    if (!pose) return p;
    for (const [k, v] of Object.entries(pose.a || {})) {
      const part = G.part(rig, k);
      if (part && isFinite(Number(v))) p.a[part.id] = Number(v);
    }
    if (pose.s) {
      p.s = {};
      for (const [k, v] of Object.entries(pose.s)) {
        const part = G.part(rig, k);
        if (!part || !v) continue;
        const alt = G.alt(rig, v, part.id);
        p.s[part.id] = alt ? alt.sprite : v;
      }
      if (!Object.keys(p.s).length) delete p.s;
    }
    if (pose.z) {
      p.z = {};
      for (const [k, v] of Object.entries(pose.z)) {
        const part = G.part(rig, k);
        if (part && isFinite(Number(v))) p.z[part.id] = Number(v);
      }
      if (!Object.keys(p.z).length) delete p.z;
    }
    if (pose.h) {
      p.h = {};
      for (const [k, v] of Object.entries(pose.h)) {
        const part = G.part(rig, k);
        if (part && v) p.h[part.id] = true;
      }
    }
    if (pose.plant === false) p.plant = false;
    return p;
  };
  // an alternate picture by name or sprite id (optionally for one part)
  G.alt = function (rig, ref, partId) {
    const alts = (rig && rig.alts) || [];
    const r = String(ref).toLowerCase();
    return alts.find((x) => (!partId || !x.part || x.part === partId) && (x.id === ref || x.name.toLowerCase() === r)) || null;
  };
  G.named = function (rig, pose) {
    // the same pose with part names (for people and the API)
    const name = (id) => (G.part(rig, id) || { name: id }).name;
    const o = { a: {}, ox: pose.ox || 0, oy: pose.oy || 0 };
    for (const [k, v] of Object.entries(pose.a || {})) o.a[name(k)] = v;
    if (pose.s) o.s = Object.fromEntries(Object.entries(pose.s).map(([k, v]) => { const al = ((rig && rig.alts) || []).find((x) => x.sprite === v); return [name(k), al ? al.name : v]; }));
    if (pose.z) o.z = Object.fromEntries(Object.entries(pose.z).map(([k, v]) => [name(k), v]));
    if (pose.h) o.h = Object.fromEntries(Object.entries(pose.h).map(([k, v]) => [name(k), v]));
    if (pose.plant === false) o.plant = false;
    return o;
  };
  G.lerp = function (p0, p1, t) {
    const out = { a: {}, ox: (p0.ox || 0) + ((p1.ox || 0) - (p0.ox || 0)) * t, oy: (p0.oy || 0) + ((p1.oy || 0) - (p0.oy || 0)) * t };
    const ids = new Set([...Object.keys(p0.a || {}), ...Object.keys(p1.a || {})]);
    for (const id of ids) {
      const a0 = (p0.a && p0.a[id]) || 0, a1 = (p1.a && p1.a[id]) || 0;
      out.a[id] = a0 + (a1 - a0) * t;
    }
    // picture swaps, hidden parts and planting follow the pose we come from
    if (p0.s) out.s = p0.s;
    if (p0.h) out.h = p0.h;
    if (p0.z) out.z = p0.z;
    if (p0.plant === false) out.plant = false;
    return out;
  };
  // Pose of an actor at (time-mapped) frame f, from its current rig key `k`.
  G.poseAt = function (actor, k, f) {
    let next = null;
    for (const q of actor.anims) if (q.f > k.f && (!next || q.f < next.f)) next = q;
    const p0 = k.pose || G.emptyPose();
    if (!next || next.mode !== 'rig' || !next.pose || k.e === 'step' || f <= k.f) return p0;
    const t = U.clamp((f - k.f) / Math.max(1, next.f - k.f), 0, 1);
    const ease = U.ease[k.e || 'smooth'] || U.ease.smooth;
    return G.lerp(p0, next.pose, ease(t));
  };

  /* ---------- solving & composing ---------- */
  // World placement of every part for a pose: Map partId -> { part, sp, ang, x, y } (x/y = joint, from the feet point).
  G.solve = function (char, pose) {
    const rig = char.rig;
    const out = new Map();
    for (const p of G.order(rig)) {
      const spId = (pose.s && pose.s[p.id]) || p.sprite;
      const sp = store().sprite(spId) || store().sprite(p.sprite);
      if (!sp) continue;
      const local = (p.rest || 0) + ((pose.a && pose.a[p.id]) || 0);
      let ang, x, y;
      const q = p.parent ? out.get(p.parent) : null;
      if (!q) {
        ang = local;
        x = (p.jx || 0) + (pose.ox || 0);
        y = (p.jy || 0) + (pose.oy || 0);
      } else {
        const r = (q.ang * Math.PI) / 180;
        x = q.x + p.jx * Math.cos(r) - p.jy * Math.sin(r);
        y = q.y + p.jx * Math.sin(r) + p.jy * Math.cos(r);
        ang = q.ang + local;
      }
      out.set(p.id, { part: p, sp, ang, x, y, hidden: !!(pose.h && pose.h[p.id]) });
    }
    return out;
  };
  function rigSig(char) {
    return char.rig.parts.map((p) => [p.id, p.sprite, p.parent || '', p.jx, p.jy, p.z, p.rest || 0].join(',')).join(';');
  }
  function poseKey(char, pose) {
    const a = Object.keys(pose.a || {}).sort().map((k) => k + '=' + G.normAngle(Math.round(pose.a[k] / G.QA) * G.QA)).join(',');
    const s = pose.s ? JSON.stringify(pose.s) : '';
    const h = pose.h ? Object.keys(pose.h).sort().join(',') : '';
    const z = pose.z ? JSON.stringify(pose.z) : '';
    return char.id + '|' + rigSig(char) + '|' + a + '|' + Math.round(pose.ox || 0) + ',' + Math.round(pose.oy || 0) + '|' + s + '|' + h + '|' + z + '|' + (pose.plant === false ? 0 : 1);
  }
  const comp = new Map();
  let seq = 0;
  const MAX = 600;
  function evict() {
    while (comp.size > MAX) {
      const [k, v] = comp.entries().next().value;
      comp.delete(k);
      SR.assets.img.delete(v.sprite.img);
      for (const ck of [...SR.assets.cache.keys()]) if (ck.includes(v.sprite.img)) SR.assets.cache.delete(ck);
    }
  }
  // The whole puppet drawn for a pose, as a sprite (cached): { sprite, items }.
  // the pose actually drawn: angles on the rotation step, whole-pixel shifts (same key = same picture)
  G.quantize = function (pose) {
    const q = Object.assign({}, pose, { a: {}, ox: Math.round(pose.ox || 0), oy: Math.round(pose.oy || 0) });
    for (const [k, v] of Object.entries(pose.a || {})) q.a[k] = G.normAngle(Math.round(v / G.QA) * G.QA);
    return q;
  };
  G.compose = function (char, pose) {
    const key = poseKey(char, pose);
    let r = comp.get(key);
    if (r) {
      comp.delete(key);
      comp.set(key, r);
      return r;
    }
    pose = G.quantize(pose);
    const solved = G.solve(char, pose);
    const items = [];
    for (const s of solved.values()) {
      if (s.hidden) continue;
      const rot = G.rotated(s.sp, (s.ang * 1) || 0);
      if (!rot) continue;
      const z = pose.z && pose.z[s.part.id] != null ? pose.z[s.part.id] : s.part.z || 0;
      items.push({ id: s.part.id, z, canvas: rot.canvas, left: Math.round(s.x - rot.px), top: Math.round(s.y - rot.py) });
    }
    items.sort((p, q) => p.z - q.z);
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const it of items) {
      minX = Math.min(minX, it.left);
      minY = Math.min(minY, it.top);
      maxX = Math.max(maxX, it.left + it.canvas.width);
      maxY = Math.max(maxY, it.top + it.canvas.height);
    }
    if (!items.length) minX = minY = 0, maxX = maxY = 1;
    // tight box on the real pixels (rotated canvases carry an empty margin)
    const W0 = maxX - minX, H0 = maxY - minY;
    const tmp = U.canvas(W0, H0);
    const tx = tmp.getContext('2d', { willReadFrequently: true });
    for (const it of items) tx.drawImage(it.canvas, it.left - minX, it.top - minY);
    const data = tx.getImageData(0, 0, W0, H0).data;
    let bx0 = W0, by0 = H0, bx1 = -1, by1 = -1;
    for (let y = 0; y < H0; y++)
      for (let x = 0; x < W0; x++)
        if (data[(y * W0 + x) * 4 + 3] > 0) {
          if (x < bx0) bx0 = x;
          if (x > bx1) bx1 = x;
          if (y < by0) by0 = y;
          if (y > by1) by1 = y;
        }
    if (bx1 < 0) bx0 = by0 = 0, bx1 = by1 = 0;
    const W = bx1 - bx0 + 1, H = by1 - by0 + 1;
    const cv = U.canvas(W, H);
    cv.getContext('2d').drawImage(tmp, -bx0, -by0);
    const ox = minX + bx0, oy = minY + by0; // canvas origin in feet-point space
    const plant = pose.plant !== false && char.rig.plant !== false;
    const imgId = 'rigimg:' + ++seq;
    SR.assets.img.set(imgId, cv);
    const sprite = { id: 'rigsp:' + seq, img: imgId, w: W, h: H, px: -ox, py: plant ? H : -oy, virtual: true };
    r = { sprite, items: items.map((it) => ({ id: it.id, z: it.z, left: it.left - ox, top: it.top - oy, w: it.canvas.width, h: it.canvas.height, canvas: it.canvas })), solved, plantShift: plant ? H + oy : 0 };
    comp.set(key, r);
    evict();
    return r;
  };
  // Which part is under a point given in the composed sprite's pixel coordinates (top-most first).
  G.partAt = function (composed, lx, ly) {
    for (let i = composed.items.length - 1; i >= 0; i--) {
      const it = composed.items[i];
      const x = lx - it.left, y = ly - it.top;
      if (x < 0 || y < 0 || x >= it.w || y >= it.h) continue;
      const key = 'alpha:rig:' + it.canvas.width + 'x' + it.canvas.height + ':' + (it.canvas._rid || (it.canvas._rid = U.uid('rc')));
      let d = SR.assets.cache.get(key);
      if (!d) {
        d = it.canvas.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, it.canvas.width, it.canvas.height).data;
        SR.assets.cache.set(key, d);
      }
      if (d[(y * it.w + x) * 4 + 3] > 0) return it.id;
    }
    return null;
  };
  G.clearCaches = function () {
    for (const v of comp.values()) SR.assets.img.delete(v.sprite.img);
    comp.clear();
    rotCache.clear();
    up8.clear();
  };

  /* ---------- building a rig ---------- */
  // parts: [{ name, sprite (id), parent (name or id), jx, jy, z, rest }]; returns the rig.
  G.build = function (char, parts, opts) {
    opts = opts || {};
    const old = char.rig || {};
    const rig = { parts: [], poses: old.poses || [], alts: [], facesLeft: opts.facesLeft != null ? !!opts.facesLeft : !!old.facesLeft };
    const idOf = new Map();
    for (const p of parts) idOf.set(p.name, U.uid('prt'));
    parts.forEach((p, i) => {
      const parentId = p.parent ? idOf.get(p.parent) || (char.rig && G.part(char.rig, p.parent) || {}).id || null : null;
      rig.parts.push({ id: idOf.get(p.name), name: p.name, sprite: p.sprite, parent: parentId, jx: Number(p.jx) || 0, jy: Number(p.jy) || 0, z: p.z != null ? Number(p.z) : i, rest: Number(p.rest) || 0 });
    });
    // alternate pictures: new ones given, else the previous ones whose part still exists (by name)
    const altsIn = opts.alts || (old.alts || []).map((x) => ({ name: x.name, sprite: x.sprite, part: (G.part(old, x.part) || {}).name }));
    for (const x of altsIn) {
      const part = x.part ? G.part(rig, x.part) : null;
      rig.alts.push({ id: U.uid('alt'), name: String(x.name), part: part ? part.id : null, sprite: x.sprite });
    }
    char.rig = rig;
    return rig;
  };

  // Reset derived pictures when a project is loaded (sprite ids may be reused)
  if (SR.bus) SR.bus.on('load', () => G.clearCaches());
})();
