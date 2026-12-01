/* SpriteRush — small shared helpers (no DOM state here). */
(function () {
  'use strict';
  const SR = (window.SR = window.SR || {});
  const U = (SR.util = {});

  let counter = 0;
  U.uid = (p = 'x') =>
    p + '_' + Date.now().toString(36).slice(-4) + (counter++).toString(36) + Math.random().toString(36).slice(2, 5);

  U.clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  U.lerp = (a, b, t) => a + (b - a) * t;
  U.round = (v, n = 0) => {
    const k = Math.pow(10, n);
    return Math.round(v * k) / k;
  };

  U.ease = {
    linear: (t) => t,
    smooth: (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2),
    out: (t) => 1 - Math.pow(1 - t, 3),
    in: (t) => t * t * t,
    step: () => 0,
  };
  U.easeNames = [
    ['linear', 'Linéaire'],
    ['smooth', 'Doux'],
    ['out', 'Rapide puis lent'],
    ['in', 'Lent puis rapide'],
    ['step', 'Instantané (saut)'],
  ];

  // Deterministic hashing / RNG so exports are reproducible.
  U.hash = function () {
    let h = 2166136261 >>> 0;
    for (let a = 0; a < arguments.length; a++) {
      const s = String(arguments[a]);
      for (let i = 0; i < s.length; i++) {
        h ^= s.charCodeAt(i);
        h = Math.imul(h, 16777619) >>> 0;
      }
      h ^= 0x9e3779b9;
      h = Math.imul(h, 16777619) >>> 0;
    }
    return h >>> 0;
  };
  U.rng = function (seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };

  U.hexToRgb = function (hex) {
    let h = String(hex || '#000').replace('#', '').trim();
    if (h.length === 3) h = h.split('').map((c) => c + c).join('');
    const n = parseInt(h.slice(0, 6), 16) || 0;
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  };
  U.rgbToHex = (r, g, b) => '#' + [r, g, b].map((v) => U.clamp(Math.round(v), 0, 255).toString(16).padStart(2, '0')).join('');
  U.intToHex = (c) => U.rgbToHex((c >> 16) & 255, (c >> 8) & 255, c & 255);
  U.hexToInt = (hex) => {
    const [r, g, b] = U.hexToRgb(hex);
    return (r << 16) | (g << 8) | b;
  };
  U.shade = function (hex, k) {
    const [r, g, b] = U.hexToRgb(hex);
    return k >= 0
      ? U.rgbToHex(r + (255 - r) * k, g + (255 - g) * k, b + (255 - b) * k)
      : U.rgbToHex(r * (1 + k), g * (1 + k), b * (1 + k));
  };

  U.canvas = function (w, h) {
    const c = document.createElement('canvas');
    c.width = Math.max(1, Math.round(w));
    c.height = Math.max(1, Math.round(h));
    return c;
  };
  U.ctx2d = function (c, opts) {
    const ctx = c.getContext('2d', opts || { willReadFrequently: false });
    ctx.imageSmoothingEnabled = false;
    return ctx;
  };

  U.bytesToBase64 = function (bytes) {
    let s = '';
    const CH = 0x8000;
    for (let i = 0; i < bytes.length; i += CH) s += String.fromCharCode.apply(null, bytes.subarray(i, i + CH));
    return btoa(s);
  };
  U.base64ToBytes = function (b64) {
    const s = atob(b64);
    const out = new Uint8Array(s.length);
    for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
    return out;
  };
  U.bytesToDataUrl = (bytes, mime) => 'data:' + mime + ';base64,' + U.bytesToBase64(bytes);
  U.dataUrlToBytes = function (url) {
    const i = url.indexOf(',');
    return U.base64ToBytes(url.slice(i + 1));
  };
  U.dataUrlMime = (url) => (url.match(/^data:([^;,]+)/) || [])[1] || 'application/octet-stream';

  U.mimeFromName = function (name) {
    const ext = String(name).toLowerCase().split('.').pop();
    return (
      {
        png: 'image/png', gif: 'image/gif', jpg: 'image/jpeg', jpeg: 'image/jpeg', bmp: 'image/bmp', webp: 'image/webp',
        wav: 'audio/wav', mp3: 'audio/mpeg', ogg: 'audio/ogg', oga: 'audio/ogg', m4a: 'audio/mp4', aac: 'audio/aac', flac: 'audio/flac', opus: 'audio/ogg',
        json: 'application/json', srush: 'application/json',
      }[ext] || 'application/octet-stream'
    );
  };
  U.isImageName = (n) => /\.(png|gif|jpe?g|bmp|webp)$/i.test(n);
  U.isAudioName = (n) => /\.(wav|mp3|ogg|oga|m4a|aac|flac|opus)$/i.test(n);
  U.baseName = (p) => String(p).split(/[\\/]/).pop();
  U.stripExt = (n) => String(n).replace(/\.[^.]+$/, '');

  // Decode image bytes into a canvas (keeps exact pixels).
  U.bytesToCanvas = async function (bytes, mime) {
    const blob = new Blob([bytes], { type: mime || 'image/png' });
    let bmp;
    try {
      bmp = await createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    } catch (e) {
      bmp = await new Promise((res, rej) => {
        const im = new Image();
        im.onload = () => res(im);
        im.onerror = () => rej(new Error("Impossible de lire l'image"));
        im.src = URL.createObjectURL(blob);
      });
    }
    const c = U.canvas(bmp.width, bmp.height);
    U.ctx2d(c).drawImage(bmp, 0, 0);
    if (bmp.close) bmp.close();
    return c;
  };
  U.dataUrlToCanvas = (url) => U.bytesToCanvas(U.dataUrlToBytes(url), U.dataUrlMime(url));
  // Synchronous encode: toBlob() callbacks can be delayed by ~1 s in a hidden (headless) window.
  U.canvasToPngBytes = async function (c) {
    const url = c.toDataURL('image/png');
    if (!url || url.length < 30) throw new Error('Encodage PNG impossible');
    return U.dataUrlToBytes(url);
  };

  U.sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  U.nextFrame = () => new Promise((r) => requestAnimationFrame(() => r()));

  U.debounce = function (fn, ms) {
    let t = null;
    return function () {
      const args = arguments;
      clearTimeout(t);
      t = setTimeout(() => fn.apply(this, args), ms);
    };
  };

  U.clone = (o) => JSON.parse(JSON.stringify(o));

  U.fmtTime = function (f, fps) {
    const s = f / fps;
    const m = Math.floor(s / 60);
    const sec = s - m * 60;
    return (m ? m + ':' + (sec < 10 ? '0' : '') : '') + sec.toFixed(2) + ' s';
  };

  // Tiny DOM builder: el('div.cls#id', {attrs}, children...)
  U.el = function (sel, attrs) {
    const m = String(sel).match(/^([a-z0-9-]+)?((?:[.#][\w-]+)*)$/i);
    const node = document.createElement((m && m[1]) || 'div');
    if (m && m[2]) {
      m[2].replace(/([.#])([\w-]+)/g, (_, k, v) => {
        if (k === '.') node.classList.add(v);
        else node.id = v;
      });
    }
    let start = 1;
    if (attrs && typeof attrs === 'object' && !(attrs instanceof Node) && !Array.isArray(attrs)) {
      start = 2;
      for (const k in attrs) {
        const v = attrs[k];
        if (v == null || v === false) continue;
        if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2), v);
        else if (k === 'style' && typeof v === 'object') Object.assign(node.style, v);
        else if (k === 'html') node.innerHTML = v;
        else if (k === 'text') node.textContent = v;
        else if (k in node && k !== 'list' && k !== 'form') {
          try {
            node[k] = v;
          } catch (e) {
            node.setAttribute(k, v);
          }
        } else node.setAttribute(k, v === true ? '' : v);
      }
    }
    for (let i = start; i < arguments.length; i++) U.append(node, arguments[i]);
    return node;
  };
  U.append = function (node, c) {
    if (c == null || c === false) return;
    if (Array.isArray(c)) c.forEach((x) => U.append(node, x));
    else node.appendChild(c instanceof Node ? c : document.createTextNode(String(c)));
  };
  U.clear = (node) => {
    while (node.firstChild) node.removeChild(node.firstChild);
    return node;
  };

  // Simple event bus
  const listeners = {};
  SR.bus = {
    on(evt, fn) {
      (listeners[evt] = listeners[evt] || []).push(fn);
      return () => (listeners[evt] = listeners[evt].filter((f) => f !== fn));
    },
    emit(evt, data) {
      (listeners[evt] || []).slice().forEach((fn) => {
        try {
          fn(data);
        } catch (e) {
          console.error('[bus]', evt, e);
        }
      });
    },
  };
})();
