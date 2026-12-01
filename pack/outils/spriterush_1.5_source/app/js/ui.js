/* SpriteRush — shared UI widgets: buttons, fields (with drag-to-scrub), menus, modals, toasts, auto forms. */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const el = U.el;
  const UI = (SR.ui = SR.ui || {});

  UI.state = { tab: 'slice', f: 0, playing: false, sel: { kind: null, id: null }, lib: { charId: null, animId: null, frame: 0 } };

  /* ---------- edit helper (live drags merge into one undo step) ---------- */
  UI.edit = function (label, fn, phase) {
    if (phase === 'live') {
      SR.store.begin(label);
      SR.store.change(label, fn);
    } else {
      SR.store.change(label, fn);
      if (SR.store.gesture) SR.store.end();
    }
  };

  /* ---------- buttons ---------- */
  UI.btn = function (label, o) {
    o = o || {};
    const b = el('button.btn' + (o.kind ? '.' + o.kind : '') + (o.small ? '.small' : '') + (label ? '' : '.icon-only'), { type: 'button', title: o.title || '', disabled: !!o.disabled });
    if (o.icon) b.appendChild(SR.icon(o.icon, o.iconSize || 18));
    if (label) b.appendChild(el('span.lbl', label));
    if (o.onClick) b.addEventListener('click', (e) => o.onClick(e, b));
    if (o.id) b.id = o.id;
    return b;
  };
  UI.iconBtn = (icon, title, onClick, o) => UI.btn('', Object.assign({ icon, title, onClick }, o || {}));

  /* ---------- fields ---------- */
  function fieldWrap(label, cls, title) {
    const w = el('label.field' + (cls ? '.' + cls : ''), { title: title || '' });
    if (label) w.appendChild(el('span.lab', label));
    return w;
  }

  // onChange(value, phase) with phase 'live' (while scrubbing) or 'end'
  UI.num = function (o) {
    const w = fieldWrap(o.label, 'num' + (o.compact ? '.compact' : ''), o.title);
    const inp = el('input', { type: 'number', step: o.step || 1 });
    if (o.min != null) inp.min = o.min;
    if (o.max != null) inp.max = o.max;
    const prec = o.precision != null ? o.precision : String(o.step || 1).includes('.') ? String(o.step).split('.')[1].length : 0;
    const fmt = (v) => (v == null || v === '' || !isFinite(v) ? '' : String(U.round(Number(v), prec)));
    inp.value = fmt(o.value);
    const clampV = (v) => {
      if (o.min != null) v = Math.max(o.min, v);
      if (o.max != null) v = Math.min(o.max, v);
      return v;
    };
    let last = Number(o.value);
    inp.addEventListener('change', () => {
      const v = Number(inp.value);
      if (inp.value === '' || !isFinite(v)) {
        inp.value = fmt(last);
        return;
      }
      last = clampV(v);
      inp.value = fmt(last);
      o.onChange && o.onChange(last, 'end');
    });
    inp.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') inp.blur();
      e.stopPropagation();
    });
    w.appendChild(inp);
    if (o.unit) w.appendChild(el('span.unit', o.unit));
    // drag on the label to scrub
    const lab = w.querySelector('.lab');
    if (lab) {
      lab.classList.add('scrub');
      lab.addEventListener('pointerdown', (e) => {
        if (e.button !== 0) return;
        e.preventDefault();
        const x0 = e.clientX;
        const v0 = Number(inp.value) || 0;
        const st = Number(o.step || 1);
        let moved = false;
        const move = (ev) => {
          const dx = ev.clientX - x0;
          if (!moved && Math.abs(dx) < 3) return;
          moved = true;
          const k = ev.shiftKey ? 10 : ev.altKey ? 0.1 : 1;
          const v = clampV(U.round(v0 + Math.round(dx / 2) * st * k, prec));
          if (v !== last) {
            last = v;
            inp.value = fmt(v);
            o.onChange && o.onChange(v, 'live');
          }
        };
        // listen on the window: the panel (and this label) may be rebuilt while dragging
        const up = () => {
          window.removeEventListener('pointermove', move);
          window.removeEventListener('pointerup', up);
          window.removeEventListener('pointercancel', up);
          document.body.classList.remove('scrubbing');
          if (moved) o.onChange && o.onChange(last, 'end');
          else if (inp.isConnected) inp.focus();
        };
        document.body.classList.add('scrubbing');
        window.addEventListener('pointermove', move);
        window.addEventListener('pointerup', up);
        window.addEventListener('pointercancel', up);
      });
    }
    w.set = (v) => {
      last = Number(v);
      if (document.activeElement !== inp) inp.value = fmt(v);
    };
    w.input = inp;
    return w;
  };

  UI.select = function (o) {
    const w = fieldWrap(o.label, 'sel', o.title);
    const s = el('select');
    for (const opt of o.options) {
      const [v, l] = Array.isArray(opt) ? opt : [opt, opt];
      s.appendChild(el('option', { value: v, text: l }));
    }
    s.value = o.value == null ? '' : String(o.value);
    s.addEventListener('change', () => o.onChange && o.onChange(s.value, 'end'));
    s.addEventListener('keydown', (e) => e.stopPropagation());
    w.appendChild(s);
    w.input = s;
    w.set = (v) => (s.value = v);
    return w;
  };

  UI.check = function (o) {
    const w = el('label.field.check', { title: o.title || '' });
    const c = el('input', { type: 'checkbox' });
    c.checked = !!o.value;
    c.addEventListener('change', () => o.onChange && o.onChange(c.checked, 'end'));
    w.appendChild(c);
    w.appendChild(el('span.box'));
    w.appendChild(el('span.lab', o.label));
    w.input = c;
    w.set = (v) => (c.checked = !!v);
    return w;
  };

  UI.color = function (o) {
    const w = fieldWrap(o.label, 'color', o.title);
    const c = el('input', { type: 'color' });
    c.value = /^#[0-9a-f]{6}$/i.test(o.value || '') ? o.value : '#ffffff';
    c.addEventListener('input', () => o.onChange && o.onChange(c.value, 'live'));
    c.addEventListener('change', () => o.onChange && o.onChange(c.value, 'end'));
    w.appendChild(c);
    w.input = c;
    w.set = (v) => (c.value = v);
    return w;
  };

  UI.text = function (o) {
    const w = fieldWrap(o.label, 'text', o.title);
    const t = o.multiline ? el('textarea', { rows: o.rows || 2 }) : el('input', { type: 'text' });
    t.value = o.value || '';
    if (o.placeholder) t.placeholder = o.placeholder;
    t.addEventListener('change', () => o.onChange && o.onChange(t.value, 'end'));
    t.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !o.multiline) t.blur();
      e.stopPropagation();
    });
    w.appendChild(t);
    w.input = t;
    w.set = (v) => {
      if (document.activeElement !== t) t.value = v;
    };
    return w;
  };

  UI.row = (...kids) => el('div.row', kids);
  UI.section = function (title, kids, o) {
    o = o || {};
    const s = el('section.panel-sec' + (o.cls ? '.' + o.cls : ''));
    if (title) {
      const h = el('h3.sec-title', title);
      if (o.extra) h.appendChild(el('span.sec-extra', o.extra));
      s.appendChild(h);
    }
    U.append(s, kids);
    return s;
  };
  UI.hint = (txt) => el('p.hint', txt);

  /* ---------- toasts ---------- */
  UI.toast = function (msg, kind, ms) {
    let host = document.getElementById('toasts');
    if (!host) {
      host = el('div#toasts');
      document.body.appendChild(host);
    }
    const t = el('div.toast' + (kind ? '.' + kind : ''), msg);
    host.appendChild(t);
    setTimeout(() => t.classList.add('out'), ms || 2600);
    setTimeout(() => t.remove(), (ms || 2600) + 400);
  };
  UI.status = function (msg) {
    const s = document.getElementById('status-msg');
    if (s) s.textContent = msg || '';
  };

  /* ---------- modal ---------- */
  UI.modal = function (o) {
    const back = el('div.modal-back');
    const box = el('div.modal' + (o.wide ? '.wide' : ''), { role: 'dialog' });
    const head = el('div.modal-head', el('h2', o.title || ''));
    const x = UI.iconBtn('close', 'Fermer', () => close());
    x.classList.add('ghost');
    head.appendChild(x);
    const body = el('div.modal-body');
    U.append(body, o.body);
    const foot = el('div.modal-foot');
    (o.actions || []).forEach((a) => foot.appendChild(UI.btn(a.label, { kind: a.kind, icon: a.icon, onClick: () => a.onClick && a.onClick(api) })));
    box.append(head, body);
    if (o.actions && o.actions.length) box.appendChild(foot);
    back.appendChild(box);
    document.body.appendChild(back);
    const onKey = (e) => {
      if (e.key === 'Escape') {
        e.stopPropagation();
        close();
      }
    };
    document.addEventListener('keydown', onKey, true);
    back.addEventListener('pointerdown', (e) => {
      if (e.target === back && !o.sticky) close();
    });
    function close() {
      document.removeEventListener('keydown', onKey, true);
      back.remove();
      o.onClose && o.onClose();
    }
    const api = { el: box, body, foot, close };
    setTimeout(() => {
      const f = box.querySelector('input,select,textarea,button.primary');
      if (f && o.autofocus !== false) f.focus();
    }, 30);
    return api;
  };
  UI.confirm = function (msg, o) {
    o = o || {};
    return new Promise((res) => {
      let done = false;
      const m = UI.modal({
        title: o.title || 'Confirmer',
        body: el('p', msg),
        actions: [
          { label: 'Annuler', kind: 'ghost', onClick: (a) => { done = true; a.close(); res(false); } },
          { label: o.ok || 'OK', kind: o.danger ? 'danger' : 'primary', onClick: (a) => { done = true; a.close(); res(true); } },
        ],
        onClose: () => { if (!done) res(false); },
      });
      return m;
    });
  };
  UI.prompt = function (msg, def, o) {
    o = o || {};
    return new Promise((res) => {
      let done = false;
      const t = UI.text({ label: msg, value: def || '' });
      const m = UI.modal({
        title: o.title || '',
        body: t,
        actions: [
          { label: 'Annuler', kind: 'ghost', onClick: (a) => { done = true; a.close(); res(null); } },
          { label: o.ok || 'OK', kind: 'primary', onClick: (a) => { done = true; a.close(); res(t.input.value); } },
        ],
        onClose: () => { if (!done) res(null); },
      });
      t.input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          done = true;
          m.close();
          res(t.input.value);
        }
      });
      setTimeout(() => t.input.select(), 40);
    });
  };

  /* ---------- menus ---------- */
  let openMenu = null;
  UI.closeMenu = function () {
    if (openMenu) {
      openMenu.remove();
      openMenu = null;
    }
  };
  UI.menu = function (x, y, items) {
    UI.closeMenu();
    const m = el('div.menu', { role: 'menu' });
    for (const it of items) {
      if (!it) continue;
      if (it.sep) {
        m.appendChild(el('div.menu-sep'));
        continue;
      }
      if (it.title) {
        m.appendChild(el('div.menu-title', it.title));
        continue;
      }
      const b = el('button.menu-item' + (it.danger ? '.danger' : ''), { type: 'button', disabled: !!it.disabled });
      if (it.icon) b.appendChild(SR.icon(it.icon, 14));
      b.appendChild(el('span', it.label));
      if (it.kbd) b.appendChild(el('kbd', it.kbd));
      b.addEventListener('click', () => {
        UI.closeMenu();
        it.onClick && it.onClick();
      });
      m.appendChild(b);
    }
    document.body.appendChild(m);
    const r = m.getBoundingClientRect();
    m.style.left = Math.min(x, window.innerWidth - r.width - 6) + 'px';
    m.style.top = Math.min(y, window.innerHeight - r.height - 6) + 'px';
    openMenu = m;
    setTimeout(() => {
      const off = (e) => {
        if (openMenu && !openMenu.contains(e.target)) {
          UI.closeMenu();
          document.removeEventListener('pointerdown', off, true);
        }
      };
      document.addEventListener('pointerdown', off, true);
    }, 0);
    return m;
  };
  UI.menuAt = (anchor, items) => {
    const r = anchor.getBoundingClientRect();
    return UI.menu(r.left, r.bottom + 4, items);
  };

  /* ---------- progress ---------- */
  UI.progress = function (title, onCancel) {
    const bar = el('div.pbar', el('div.pfill'));
    const txt = el('p.ptext', 'Préparation…');
    const m = UI.modal({ title, body: [bar, txt], sticky: true, autofocus: false, actions: onCancel ? [{ label: 'Annuler', kind: 'ghost', onClick: () => onCancel() }] : [] });
    return {
      set(p, msg) {
        bar.firstChild.style.width = Math.round(U.clamp(p, 0, 1) * 100) + '%';
        if (msg) txt.textContent = msg;
      },
      close: m.close,
    };
  };

  /* ---------- auto forms (effects & presets) ---------- */
  // ctx: { charFor(ofWhat, values) -> char, actors: [], selfId }
  UI.paramForm = function (schema, values, onChange, ctx) {
    ctx = ctx || {};
    const box = el('div.pform');
    const build = () => {
      U.clear(box);
      for (const k in schema) {
        const d = schema[k];
        const v = values[k] != null ? values[k] : d.def;
        const set = (val, phase) => {
          values[k] = val;
          onChange && onChange(k, val, phase);
          if (d.t === 'actor' && ctx.rebuildOnActor) build();
        };
        let f;
        if (d.t === 'num') f = UI.num({ label: d.label, value: v, min: d.min, max: d.max, step: d.step, onChange: (x, ph) => set(x, ph) });
        else if (d.t === 'sel') f = UI.select({ label: d.label, value: v, options: d.opts, onChange: (x) => set(x, 'end') });
        else if (d.t === 'color') f = UI.color({ label: d.label, value: v, onChange: (x, ph) => set(x, ph) });
        else if (d.t === 'bool') f = UI.check({ label: d.label, value: v, onChange: (x) => set(x, 'end') });
        else if (d.t === 'text') f = UI.text({ label: d.label, value: v, multiline: k === 'text', onChange: (x) => set(x, 'end') });
        else if (d.t === 'anim') {
          const ch = ctx.charFor ? ctx.charFor(d.of, values) : null;
          const opts = [['', '— garder l’actuelle —']].concat(ch ? ch.anims.map((a) => [a.id, a.name]) : []);
          f = UI.select({ label: d.label, value: v || '', options: opts, onChange: (x) => set(x, 'end') });
        } else if (d.t === 'actor') {
          const opts = [['', '— aucun —']].concat((ctx.actors || []).filter((a) => a.id !== ctx.selfId).map((a) => [a.id, a.name]));
          f = UI.select({ label: d.label, value: v || '', options: opts, onChange: (x) => set(x, 'end') });
        }
        if (f) box.appendChild(f);
      }
    };
    build();
    box.rebuild = build;
    return box;
  };

  /* ---------- canvas helpers ---------- */
  // Size a canvas for the screen. Styles are only written when they change (writing them every
  // frame forces the browser to redo the page layout).
  UI.fitCanvas = function (canvas, w, h) {
    const dpr = window.devicePixelRatio || 1;
    const W = Math.max(1, Math.round(w * dpr)), H = Math.max(1, Math.round(h * dpr));
    if (canvas.width !== W || canvas.height !== H) {
      canvas.width = W;
      canvas.height = H;
    }
    if (canvas._cssW !== w || canvas._cssH !== h) {
      canvas._cssW = w;
      canvas._cssH = h;
      canvas.style.width = w + 'px';
      canvas.style.height = h + 'px';
    }
    return dpr;
  };
  // Keep the size of an element up to date without ever asking the browser for it in a draw loop.
  // Returns a live { w, h } object; cb runs after each change.
  UI.watchSize = function (elm, cb) {
    const size = { w: 0, h: 0 };
    const r = elm.getBoundingClientRect();
    size.w = r.width;
    size.h = r.height;
    new ResizeObserver((entries) => {
      const e = entries[entries.length - 1];
      const b = e.borderBoxSize && e.borderBoxSize[0];
      const w = b ? b.inlineSize : e.contentRect.width;
      const h = b ? b.blockSize : e.contentRect.height;
      if (w === size.w && h === size.h) return;
      size.w = w;
      size.h = h;
      if (cb) cb(size);
    }).observe(elm);
    return size;
  };
  // Checkerboard (transparency background): one pattern fill instead of thousands of squares.
  const checkerTiles = new Map();
  const checkerPats = new WeakMap();
  UI.checker = function (ctx, x, y, w, h, size, a, b) {
    size = size || 8;
    a = a || '#2b2648';
    b = b || '#332d55';
    const key = size + a + b;
    let tile = checkerTiles.get(key);
    if (!tile) {
      tile = U.canvas(size * 2, size * 2);
      const t = tile.getContext('2d');
      t.fillStyle = a;
      t.fillRect(0, 0, size * 2, size * 2);
      t.fillStyle = b;
      t.fillRect(size, 0, size, size);
      t.fillRect(0, size, size, size);
      checkerTiles.set(key, tile);
    }
    let pats = checkerPats.get(ctx);
    if (!pats) checkerPats.set(ctx, (pats = new Map()));
    let pat = pats.get(key);
    if (!pat) pats.set(key, (pat = ctx.createPattern(tile, 'repeat')));
    // only the visible part of the rectangle is filled
    const m = ctx.getTransform();
    const sx = m.a || 1, sy = m.d || 1;
    const vx0 = -m.e / sx, vy0 = -m.f / sy, vx1 = (ctx.canvas.width - m.e) / sx, vy1 = (ctx.canvas.height - m.f) / sy;
    const x0 = Math.max(x, vx0), y0 = Math.max(y, vy0), x1 = Math.min(x + w, vx1), y1 = Math.min(y + h, vy1);
    if (x1 <= x0 || y1 <= y0) return;
    pat.setTransform(new DOMMatrix().translateSelf(x, y));
    ctx.fillStyle = pat;
    ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
  };

  // Thumbnail canvas for a sprite (fits in size x size, nearest neighbour, centred, feet at bottom).
  UI.spriteThumb = function (sprite, size, pad) {
    const c = U.canvas(size, size);
    const x = U.ctx2d(c);
    if (!sprite) return c;
    const img = SR.assets.getImg(sprite.img);
    if (!img) return c;
    pad = pad == null ? 2 : pad;
    const k = Math.max(0.25, Math.min((size - pad * 2) / sprite.w, (size - pad * 2) / sprite.h));
    const s = k >= 1 ? Math.floor(k) : k;
    const w = Math.round(sprite.w * s), h = Math.round(sprite.h * s);
    x.drawImage(img, Math.round((size - w) / 2), size - pad - h, w, h);
    return c;
  };

  // Pick one sliced sprite of a character. Resolves with the sprite or null.
  UI.pickSprite = function (char, o) {
    o = o || {};
    return new Promise((resolve) => {
      let done = false;
      const grid = el('div.spick.spick-modal');
      const seen = typeof IntersectionObserver !== 'undefined'
        ? new IntersectionObserver((list) => {
            for (const en of list) {
              if (!en.isIntersecting || en.target._drawn) continue;
              en.target._drawn = true;
              en.target.replaceChild(UI.spriteThumb(en.target._sp, 48, 2), en.target.firstChild);
            }
          }, { root: null, rootMargin: '200px' })
        : null;
      const filterBox = UI.text({ label: '', placeholder: 'Numéro du sprite…', onChange: () => {} });
      const items = [];
      char.sprites.forEach((sp, i) => {
        const b = el('button.spick-item', { type: 'button', title: 'Sprite #' + i + ' (' + sp.w + '×' + sp.h + ')' }, [U.canvas(48, 48), el('span', String(i))]);
        b._sp = sp;
        b.addEventListener('click', () => {
          done = true;
          m.close();
          resolve(sp);
        });
        items.push(b);
        grid.appendChild(b);
        if (seen) seen.observe(b);
        else b.replaceChild(UI.spriteThumb(sp, 48, 2), b.firstChild);
      });
      filterBox.input.addEventListener('input', () => {
        const q = filterBox.input.value.trim();
        items.forEach((b, i) => (b.style.display = !q || String(i).startsWith(q) ? '' : 'none'));
      });
      const m = UI.modal({
        title: o.title || 'Choisir un sprite — ' + char.name,
        wide: true,
        body: [el('p.hint', o.hint || 'Un sprite découpé, utilisé tel quel (sans animation).'), filterBox, grid],
        actions: [{ label: 'Annuler', kind: 'ghost', onClick: (mm) => mm.close() }],
        onClose: () => {
          if (seen) seen.disconnect();
          if (!done) resolve(null);
        },
      });
    });
  };

  UI.fileDialog = function (accept, multiple) {
    return new Promise((res) => {
      const i = el('input', { type: 'file', accept, multiple: !!multiple });
      i.style.display = 'none';
      document.body.appendChild(i);
      i.addEventListener('change', async () => {
        const files = [...i.files];
        i.remove();
        res(await Promise.all(files.map(async (f) => ({ name: f.name, path: f.path || null, bytes: new Uint8Array(await f.arrayBuffer()) }))));
      });
      i.click();
    });
  };
  // Pick files: native dialog in the desktop app, <input type=file> otherwise.
  UI.pickFiles = async function (kind, multiple) {
    const filters = {
      image: [{ name: 'Images', extensions: ['png', 'gif', 'jpg', 'jpeg', 'bmp', 'webp'] }],
      audio: [{ name: 'Sons', extensions: ['wav', 'mp3', 'ogg', 'm4a', 'flac', 'aac', 'opus'] }],
      project: [{ name: 'Projet SpriteRush', extensions: ['srush', 'json'] }],
    }[kind];
    if (window.native) {
      const r = await window.native.openFiles({ filters, multi: !!multiple });
      return (r || []).map((f) => ({ name: f.name, path: f.path, bytes: new Uint8Array(f.bytes) }));
    }
    const accept = { image: 'image/*', audio: 'audio/*', project: '.srush,.json' }[kind];
    return UI.fileDialog(accept, multiple);
  };
  UI.saveBytes = async function (defaultName, bytes, kind) {
    if (window.native) {
      const filters = {
        mp4: [{ name: 'Vidéo MP4', extensions: ['mp4'] }], webm: [{ name: 'Vidéo WebM', extensions: ['webm'] }], gif: [{ name: 'GIF animé', extensions: ['gif'] }],
        png: [{ name: 'Image PNG', extensions: ['png'] }], json: [{ name: 'JSON', extensions: ['json'] }], srush: [{ name: 'Projet SpriteRush', extensions: ['srush'] }],
      }[kind];
      const p = await window.native.saveDialog({ defaultPath: defaultName, filters });
      if (!p) return null;
      await window.native.writeFile(p, bytes);
      return p;
    }
    const a = el('a', { href: URL.createObjectURL(new Blob([bytes])), download: defaultName });
    document.body.appendChild(a);
    a.click();
    a.remove();
    return defaultName;
  };
})();
