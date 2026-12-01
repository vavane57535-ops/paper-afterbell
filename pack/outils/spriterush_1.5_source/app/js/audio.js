/* SpriteRush — audio: decoding, preview playback in sync with the timeline, offline mixdown for export. */
(function () {
  'use strict';
  const SR = window.SR;
  const A = (SR.audio = { ctx: null, playing: [] });

  A.getCtx = function () {
    if (!A.ctx) A.ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' });
    if (A.ctx.state === 'suspended') A.ctx.resume().catch(() => {});
    return A.ctx;
  };

  A.decode = async function (bytes) {
    const buf = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
    const off = new OfflineAudioContext(2, 1, 48000);
    return await off.decodeAudioData(buf);
  };

  A.peaks = function (sndId, buckets) {
    const key = sndId + ':' + buckets;
    if (SR.assets.peaks.has(key)) return SR.assets.peaks.get(key);
    const b = SR.assets.snd.get(sndId);
    if (!b) return null;
    const out = new Float32Array(buckets);
    const ch = b.getChannelData(0);
    const step = Math.max(1, Math.floor(ch.length / buckets));
    for (let i = 0; i < buckets; i++) {
      let m = 0;
      const s0 = i * step;
      for (let j = s0; j < Math.min(ch.length, s0 + step); j += 4) {
        const v = Math.abs(ch[j]);
        if (v > m) m = v;
      }
      out[i] = m;
    }
    SR.assets.peaks.set(key, out);
    return out;
  };

  function schedule(ctx, dest, scene, fromSec, base, toSec) {
    const nodes = [];
    for (const clip of scene.audio) {
      if (clip.muted) continue;
      const buf = SR.assets.snd.get(clip.snd);
      if (!buf) continue;
      const start = clip.f / scene.fps;
      const off = Math.max(0, clip.off || 0);
      const maxLen = Math.min(buf.duration - off, (clip.dur || 1e9) / scene.fps);
      if (maxLen <= 0) continue;
      const end = start + maxLen;
      if (end <= fromSec) continue;
      if (toSec != null && start >= toSec) continue;
      const skip = Math.max(0, fromSec - start);
      const when = base + Math.max(0, start - fromSec);
      const src = ctx.createBufferSource();
      src.buffer = buf;
      const g = ctx.createGain();
      g.gain.value = clip.vol == null ? 1 : clip.vol;
      src.connect(g).connect(dest);
      src.start(when, off + skip, maxLen - skip);
      nodes.push(src);
    }
    return nodes;
  }

  A.play = function (scene, fromFrame) {
    A.stop();
    if (!scene.audio.length) return;
    const ctx = A.getCtx();
    A.playing = schedule(ctx, ctx.destination, scene, fromFrame / scene.fps, ctx.currentTime + 0.03);
  };
  A.stop = function () {
    for (const n of A.playing) {
      try {
        n.stop();
      } catch (e) {}
    }
    A.playing = [];
  };

  // Preview one clip (when the user clicks a sound).
  A.preview = function (sndId) {
    A.stop();
    const buf = SR.assets.snd.get(sndId);
    if (!buf) return;
    const ctx = A.getCtx();
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.connect(ctx.destination);
    src.start();
    A.playing = [src];
  };

  A.mixdown = async function (scene, fromF, toF, sampleRate) {
    sampleRate = sampleRate || 48000;
    const len = Math.max(1, Math.ceil(((toF - fromF) / scene.fps) * sampleRate));
    const off = new OfflineAudioContext(2, len, sampleRate);
    schedule(off, off.destination, scene, fromF / scene.fps, 0, toF / scene.fps);
    return await off.startRendering();
  };

  A.hasAudio = (scene) => scene.audio.some((c) => !c.muted && SR.assets.snd.get(c.snd));
})();
