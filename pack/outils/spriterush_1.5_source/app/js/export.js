/* SpriteRush — exports: MP4/WebM (WebCodecs), GIF, PNG frames, contact sheets, game-ready animation strips. */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const R = SR.render;
  const E = (SR.exporter = {});

  const scene = () => SR.store.project.scene;
  const tick = () => new Promise((r) => setTimeout(r, 0));
  function abortCheck(signal) {
    if (signal && signal.aborted) throw new Error('Export annulé');
  }

  /* ---------- codecs ---------- */
  const AVC_LEVELS = [
    [0x1f, 3600, 108000], [0x20, 5120, 216000], [0x28, 8192, 245760], [0x2a, 8704, 522240],
    [0x32, 22080, 589824], [0x33, 36864, 983040], [0x34, 36864, 2073600],
  ];
  function avcCandidates(w, h, fps) {
    const fs = Math.ceil(w / 16) * Math.ceil(h / 16);
    const lv = (AVC_LEVELS.find((l) => fs <= l[1] && fs * fps <= l[2]) || AVC_LEVELS[AVC_LEVELS.length - 1])[0];
    const hex = lv.toString(16).padStart(2, '0');
    return ['avc1.6400' + hex, 'avc1.4d00' + hex, 'avc1.4200' + hex];
  }
  E.pickVideoCodec = async function (format, w, h, fps, bitrate) {
    if (typeof VideoEncoder === 'undefined') throw new Error("L'encodage vidéo n'est pas disponible ici.");
    const tries = [];
    if (format !== 'webm') for (const c of avcCandidates(w, h, fps)) tries.push({ container: 'mp4', codec: c, mux: 'avc' });
    tries.push({ container: 'webm', codec: 'vp09.00.40.08', mux: 'V_VP9' });
    tries.push({ container: 'webm', codec: 'vp8', mux: 'V_VP8' });
    for (const t of tries) {
      const cfg = { codec: t.codec, width: w, height: h, bitrate, framerate: fps };
      if (t.mux === 'avc') cfg.avc = { format: 'avc' };
      try {
        const s = await VideoEncoder.isConfigSupported(cfg);
        if (s.supported) return Object.assign(t, { config: cfg });
      } catch (e) {}
    }
    throw new Error('Aucun encodeur vidéo compatible trouvé.');
  };
  async function pickAudioCodec(container) {
    if (typeof AudioEncoder === 'undefined') return null;
    const tries = container === 'mp4' ? [['mp4a.40.2', 'aac'], ['opus', 'opus']] : [['opus', 'A_OPUS']];
    for (const [codec, mux] of tries) {
      const cfg = { codec, sampleRate: 48000, numberOfChannels: 2, bitrate: 192000 };
      try {
        const s = await AudioEncoder.isConfigSupported(cfg);
        if (s.supported) return { codec, mux, config: cfg };
      } catch (e) {}
    }
    return null;
  }

  function frameRange(o) {
    const sc = scene();
    const from = U.clamp(o.from == null ? 0 : o.from | 0, 0, sc.len - 1);
    const to = U.clamp(o.to == null ? sc.len - 1 : o.to | 0, from, sc.len - 1);
    return { from, to, n: to - from + 1 };
  }

  /* ---------- video ---------- */
  // o: { format: 'mp4'|'webm', scale, from, to, audio, quality: 'high'|'max', onProgress, signal }
  E.video = async function (o) {
    o = o || {};
    const sc = scene();
    let S = Math.max(1, Math.round(o.scale || 4));
    let W = sc.w * S, H = sc.h * S;
    // "vertical": the scene is centred in a 1080x1920 frame (TikTok / Shorts), whole-number zoom so pixels stay crisp
    const vertical = o.frame === 'vertical';
    let SW = W, SH = H, offX = 0, offY = 0;
    if (vertical) {
      W = 1080;
      H = 1920;
      S = Math.max(1, Math.floor(Math.min(W / sc.w, H / sc.h)));
      SW = sc.w * S;
      SH = sc.h * S;
      offX = Math.floor((W - SW) / 2);
      offY = Math.floor((H - SH) / 2);
    }
    const EW = W + (W % 2), EH = H + (H % 2);
    const fps = sc.fps;
    const { from, to, n } = frameRange(o);
    const bitrate = Math.round(U.clamp(EW * EH * fps * (o.quality === 'max' ? 0.5 : 0.26), 3e6, 80e6));
    const vc = await E.pickVideoCodec(o.format || 'mp4', EW, EH, fps, bitrate);
    const wantAudio = o.audio !== false && SR.audio.hasAudio(sc);
    const ac = wantAudio ? await pickAudioCodec(vc.container) : null;
    let muxer, target;
    if (vc.container === 'mp4') {
      target = new Mp4Muxer.ArrayBufferTarget();
      muxer = new Mp4Muxer.Muxer({
        target, fastStart: 'in-memory', firstTimestampBehavior: 'offset',
        video: { codec: 'avc', width: EW, height: EH, frameRate: fps },
        audio: ac ? { codec: ac.mux, numberOfChannels: 2, sampleRate: 48000 } : undefined,
      });
    } else {
      target = new WebMMuxer.ArrayBufferTarget();
      muxer = new WebMMuxer.Muxer({
        target, firstTimestampBehavior: 'offset',
        video: { codec: vc.mux, width: EW, height: EH, frameRate: fps },
        audio: ac ? { codec: 'A_OPUS', numberOfChannels: 2, sampleRate: 48000 } : undefined,
      });
    }
    let encErr = null;
    const venc = new VideoEncoder({ output: (chunk, meta) => muxer.addVideoChunk(chunk, meta), error: (e) => (encErr = e) });
    venc.configure(Object.assign({}, vc.config, { latencyMode: 'quality' }));
    const canvas = U.canvas(EW, EH);
    const ctx = canvas.getContext('2d', { alpha: false });
    const sub = vertical ? U.canvas(SW, SH) : null;
    const subCtx = sub ? sub.getContext('2d', { alpha: false }) : null;
    const usPerFrame = 1e6 / fps;
    for (let i = 0; i < n; i++) {
      abortCheck(o.signal);
      if (encErr) throw encErr;
      if (vertical) {
        R.drawScene(subCtx, from + i, { scale: S, outW: SW, outH: SH });
        ctx.fillStyle = '#000';
        ctx.fillRect(0, 0, EW, EH);
        ctx.drawImage(sub, offX, offY);
      } else R.drawScene(ctx, from + i, { scale: S, outW: EW, outH: EH });
      const vf = new VideoFrame(canvas, { timestamp: Math.round(i * usPerFrame), duration: Math.round(usPerFrame) });
      venc.encode(vf, { keyFrame: i % (fps * 2) === 0 });
      vf.close();
      while (venc.encodeQueueSize > 4) await new Promise((r) => setTimeout(r, 2));
      if (i % 4 === 0) {
        if (o.onProgress) o.onProgress((i / n) * (ac ? 0.9 : 1), 'Images ' + (i + 1) + ' / ' + n);
        await tick();
      }
    }
    await venc.flush();
    venc.close();
    if (encErr) throw encErr;
    if (ac) {
      if (o.onProgress) o.onProgress(0.92, 'Mixage du son…');
      const buf = await SR.audio.mixdown(sc, from, to + 1, 48000);
      let aerr = null;
      const aenc = new AudioEncoder({ output: (chunk, meta) => muxer.addAudioChunk(chunk, meta), error: (e) => (aerr = e) });
      aenc.configure(ac.config);
      const L = buf.getChannelData(0), Rr = buf.numberOfChannels > 1 ? buf.getChannelData(1) : L;
      const CH = 1024;
      for (let s = 0; s < buf.length; s += CH) {
        const len = Math.min(CH, buf.length - s);
        const planar = new Float32Array(len * 2);
        planar.set(L.subarray(s, s + len), 0);
        planar.set(Rr.subarray(s, s + len), len);
        const ad = new AudioData({ format: 'f32-planar', sampleRate: 48000, numberOfFrames: len, numberOfChannels: 2, timestamp: Math.round((s / 48000) * 1e6), data: planar });
        aenc.encode(ad);
        ad.close();
        if (aenc.encodeQueueSize > 32) await new Promise((r) => setTimeout(r, 1));
      }
      await aenc.flush();
      aenc.close();
      if (aerr) throw aerr;
    }
    muxer.finalize();
    if (o.onProgress) o.onProgress(1, 'Terminé');
    return {
      bytes: new Uint8Array(target.buffer),
      ext: vc.container,
      mime: vc.container === 'mp4' ? 'video/mp4' : 'video/webm',
      info: { width: EW, height: EH, fps, frames: n, codec: vc.codec, audio: ac ? ac.codec : null, seconds: n / fps },
    };
  };

  /* ---------- GIF ---------- */
  function gifDelays(n, fps) {
    const out = [];
    for (let i = 0; i < n; i++) out.push((Math.round(((i + 1) * 100) / fps) - Math.round((i * 100) / fps)) * 10);
    return out;
  }
  E.gif = async function (o) {
    o = o || {};
    const sc = scene();
    const S = Math.max(1, Math.round(o.scale || 2));
    const W = sc.w * S, H = sc.h * S;
    const { from, n: nAll } = frameRange(o);
    // browsers slow down GIF frames shorter than 20 ms: above 50 img/s keep one frame out of `step`
    const step = Math.max(1, Math.ceil(sc.fps / 50));
    const n = Math.ceil(nAll / step);
    const canvas = U.canvas(W, H);
    const ctx = canvas.getContext('2d', { willReadFrequently: true, alpha: false });
    const gif = GifEnc.GIFEncoder();
    const delays = gifDelays(n, sc.fps / step);
    for (let i = 0; i < n; i++) {
      abortCheck(o.signal);
      R.drawScene(ctx, from + i * step, { scale: S });
      const data = ctx.getImageData(0, 0, W, H).data;
      const palette = GifEnc.quantize(data, 256, { format: 'rgb565' });
      const index = GifEnc.applyPalette(data, palette, 'rgb565');
      gif.writeFrame(index, W, H, { palette, delay: delays[i] });
      if (i % 3 === 0) {
        if (o.onProgress) o.onProgress(i / n, 'Images ' + (i + 1) + ' / ' + n);
        await tick();
      }
    }
    gif.finish();
    if (o.onProgress) o.onProgress(1, 'Terminé');
    return { bytes: gif.bytes(), ext: 'gif', mime: 'image/gif', info: { width: W, height: H, frames: n } };
  };

  /* ---------- PNG ---------- */
  E.framePng = async function (f, scale) {
    return U.canvasToPngBytes(R.frameCanvas(f | 0, Math.max(1, Math.round(scale || 2))));
  };
  // writer(name, bytes) is called for each frame
  E.pngSequence = async function (o, writer) {
    const S = Math.max(1, Math.round(o.scale || 4));
    const { from, to, n } = frameRange(o);
    for (let i = 0; i < n; i++) {
      abortCheck(o.signal);
      const bytes = await E.framePng(from + i, S);
      await writer('frame_' + String(i).padStart(4, '0') + '.png', bytes);
      if (o.onProgress) o.onProgress(i / n, 'Images ' + (i + 1) + ' / ' + n);
    }
    if (o.onProgress) o.onProgress(1, 'Terminé');
    return { frames: n };
  };

  /* ---------- labelled contact sheet of scene frames (to review an animation at a glance) ---------- */
  E.strip = async function (o) {
    o = o || {};
    const sc = scene();
    const from = U.clamp(o.from | 0, 0, sc.len - 1);
    const to = U.clamp(o.to == null ? sc.len - 1 : o.to | 0, from, sc.len - 1);
    const step = Math.max(1, o.step | 0 || Math.ceil((to - from + 1) / 24));
    const frames = [];
    for (let f = from; f <= to; f += step) frames.push(f);
    const S = o.scale || 1;
    const tw = Math.round(sc.w * S), th = Math.round(sc.h * S);
    const cols = Math.max(1, o.cols || Math.min(6, frames.length));
    const rows = Math.ceil(frames.length / cols);
    const pad = 4, lab = 14;
    const out = U.canvas(cols * (tw + pad) + pad, rows * (th + lab + pad) + pad);
    const c = U.ctx2d(out);
    c.fillStyle = '#16132a';
    c.fillRect(0, 0, out.width, out.height);
    const tmp = U.canvas(tw, th);
    const tc = tmp.getContext('2d', { alpha: false });
    frames.forEach((f, i) => {
      const x = pad + (i % cols) * (tw + pad), y = pad + Math.floor(i / cols) * (th + lab + pad);
      R.drawScene(tc, f, { scale: S, outW: tw, outH: th });
      c.drawImage(tmp, x, y + lab);
      c.fillStyle = '#ffd23f';
      c.font = 'bold 11px sans-serif';
      c.textBaseline = 'top';
      c.fillText('f' + f + '  ' + (f / sc.fps).toFixed(2) + 's', x + 2, y + 1);
    });
    return U.canvasToPngBytes(out);
  };

  /* ---------- library exports ---------- */
  // All sprites of a character with their index (helps to pick frames, also for Claude).
  E.charSheet = async function (char, o) {
    o = o || {};
    const S = o.scale || 2;
    const sprites = char.sprites;
    const mw = Math.max(16, ...sprites.map((s) => s.w)) * S, mh = Math.max(16, ...sprites.map((s) => s.h)) * S;
    const cols = Math.max(1, Math.min(o.cols || 8, sprites.length));
    const rows = Math.max(1, Math.ceil(sprites.length / cols));
    const pad = 6, lab = 14;
    const out = U.canvas(cols * (mw + pad) + pad, rows * (mh + lab + pad) + pad);
    const c = U.ctx2d(out);
    c.fillStyle = '#2b2648';
    c.fillRect(0, 0, out.width, out.height);
    sprites.forEach((s, i) => {
      const x = pad + (i % cols) * (mw + pad), y = pad + Math.floor(i / cols) * (mh + lab + pad);
      c.fillStyle = '#211d3a';
      c.fillRect(x, y + lab, mw, mh);
      const img = SR.assets.getImg(s.img);
      if (img) c.drawImage(img, x + Math.round((mw - s.w * S) / 2), y + lab + (mh - s.h * S), s.w * S, s.h * S);
      c.fillStyle = '#ffd23f';
      c.font = 'bold 11px sans-serif';
      c.textBaseline = 'top';
      const inAnims = char.anims.filter((a) => a.frames.some((fr) => fr.sprite === s.id)).map((a) => a.name);
      let label = '#' + i + (inAnims.length ? ' ' + inAnims[0] : '');
      while (label.length > 2 && c.measureText(label).width > mw - 2) label = label.slice(0, -1);
      c.fillText(label, x + 1, y + 1);
    });
    return U.canvasToPngBytes(out);
  };

  // Uniform cells keep the alignment: every frame sits at the same pivot inside its cell.
  E.animLayout = function (anim) {
    let minL = 1e9, minT = 1e9, maxR = -1e9, maxB = -1e9;
    const items = anim.frames.map((fr) => {
      const s = SR.store.sprite(fr.sprite);
      if (!s) return null;
      const left = -s.px + fr.dx, top = -s.py + fr.dy;
      minL = Math.min(minL, left);
      minT = Math.min(minT, top);
      maxR = Math.max(maxR, left + s.w);
      maxB = Math.max(maxB, top + s.h);
      return { s, left, top, fr };
    });
    if (minL > maxR) return null;
    return { items, cw: maxR - minL, ch: maxB - minT, pivotX: -minL, pivotY: -minT, minL, minT };
  };
  E.animStrip = async function (anim, o) {
    o = o || {};
    const L = E.animLayout(anim);
    if (!L) throw new Error('Animation vide');
    const S = Math.max(1, o.scale || 1);
    const n = L.items.length;
    const cols = o.cols || n;
    const rows = Math.ceil(n / cols);
    const out = U.canvas(cols * L.cw * S, rows * L.ch * S);
    const c = U.ctx2d(out);
    const frames = [];
    L.items.forEach((it, i) => {
      const cx = (i % cols) * L.cw, cy = Math.floor(i / cols) * L.ch;
      if (it) {
        const img = SR.assets.getImg(it.s.img);
        c.drawImage(img, (cx + it.left - L.minL) * S, (cy + it.top - L.minT) * S, it.s.w * S, it.s.h * S);
      }
      frames.push({ x: cx * S, y: cy * S, w: L.cw * S, h: L.ch * S, durationMs: Math.round((((it && it.fr.dur) || 1) / (anim.fps || 12)) * 1000) });
    });
    const json = {
      name: anim.name, fps: anim.fps, loop: anim.loop, frameWidth: L.cw * S, frameHeight: L.ch * S,
      pivot: { x: L.pivotX * S, y: L.pivotY * S }, columns: cols, rows, count: n, frames,
      generator: 'SpriteRush',
    };
    return { png: await U.canvasToPngBytes(out), json, canvas: out };
  };
  E.animGif = async function (anim, o) {
    o = o || {};
    const L = E.animLayout(anim);
    if (!L) throw new Error('Animation vide');
    const S = Math.max(1, o.scale || 3);
    const pad = 2;
    const W = (L.cw + pad * 2) * S, H = (L.ch + pad * 2) * S;
    const canvas = U.canvas(W, H);
    const c = canvas.getContext('2d', { willReadFrequently: true });
    c.imageSmoothingEnabled = false;
    const gif = GifEnc.GIFEncoder();
    const seq = anim.frames.map((_, i) => i);
    if (anim.loop === 'pingpong') for (let i = anim.frames.length - 2; i >= 1; i--) seq.push(i);
    for (const i of seq) {
      const it = L.items[i];
      c.clearRect(0, 0, W, H);
      if (o.bg) {
        c.fillStyle = o.bg;
        c.fillRect(0, 0, W, H);
      }
      if (it) c.drawImage(SR.assets.getImg(it.s.img), (pad + it.left - L.minL) * S, (pad + it.top - L.minT) * S, it.s.w * S, it.s.h * S);
      const data = c.getImageData(0, 0, W, H).data;
      const ms = Math.max(20, Math.round((((it && it.fr.dur) || 1) / (anim.fps || 12)) * 1000));
      if (o.bg) {
        const palette = GifEnc.quantize(data, 256, { format: 'rgb565' });
        gif.writeFrame(GifEnc.applyPalette(data, palette, 'rgb565'), W, H, { palette, delay: ms });
      } else {
        const palette = GifEnc.quantize(data, 256, { format: 'rgba4444', oneBitAlpha: true });
        const index = GifEnc.applyPalette(data, palette, 'rgba4444');
        const ti = palette.findIndex((p) => p[3] === 0);
        gif.writeFrame(index, W, H, { palette, delay: ms, transparent: ti >= 0, transparentIndex: Math.max(0, ti), dispose: 2 });
      }
    }
    gif.finish();
    return gif.bytes();
  };
})();
