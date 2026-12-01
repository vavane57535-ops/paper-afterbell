/* SpriteRush — "assisted" presets: one click generates keys + effects for classic sprite-fight moves. */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const O = SR.ops;
  const R = SR.render;

  const anim = (label, kind, of) => ({ t: 'anim', label, kind, of: of || 'self' });
  const actor = (label) => ({ t: 'actor', label });
  const num = (label, def, min, max, step) => ({ t: 'num', label, def, min, max, step: step || 1 });
  const sel = (label, def, opts) => ({ t: 'sel', label, def, opts });
  const bool = (label, def) => ({ t: 'bool', label, def });
  const col = (label, def) => ({ t: 'color', label, def });

  const facing = (st) => (st.flip ? -1 : 1);
  const scene = () => SR.store.project.scene;
  function rectOf(a, f) {
    return R.actorRect(a, f, R.actorStateAt(a, f));
  }
  function nearestOther(a, f) {
    const sc = scene();
    const me = R.actorStateAt(a, f);
    let best = null, bd = 1e9;
    for (const o of sc.actors) {
      if (o.id === a.id) continue;
      const st = R.actorStateAt(o, f);
      const d = Math.abs(st.x - me.x) + Math.abs(st.y - me.y) * 0.5;
      if (d < bd) { bd = d; best = o; }
    }
    return best;
  }
  function setAnimIf(a, f, animId, loop) {
    if (animId) O.setActorAnim(a, f, animId, { mode: 'play', frame: 0, speed: 1, loop: loop || 'auto' });
  }
  function animDuration(animId, fps) {
    const an = SR.store.anim(animId);
    return an ? Math.round(R.animLength(an) * fps) : 0;
  }

  const P = (SR.presets = {});
  P.list = [
    {
      id: 'move', label: 'Se déplacer', hint: 'Marche ou course jusqu’à une distance, puis revient à l’attente.',
      params: { anim: anim('Animation', 'run'), endAnim: anim('Animation de fin', 'idle'), dist: num('Distance (px, − = recule)', 120, -2000, 2000), speed: num('Vitesse (px/s)', 150, 10, 2000), dust: bool('Poussière au départ', false) },
      apply(a, f0, p) {
        const sc = scene();
        const st = R.actorStateAt(a, f0);
        const dir = facing(st);
        const dur = Math.max(2, Math.round((Math.abs(p.dist) / p.speed) * sc.fps));
        O.setActorProps(a, f0, { x: st.x, y: st.y }, 'linear');
        O.setActorProps(a, f0 + dur, { x: st.x + dir * p.dist, y: st.y }, 'keep');
        setAnimIf(a, f0, p.anim);
        setAnimIf(a, f0 + dur, p.endAnim);
        if (p.dust) O.addFx(sc, 'dust', f0, { x: st.x, y: st.y, behind: true, p: { size: 10, dir: String(-dir * Math.sign(p.dist || 1)) } });
        return f0 + dur;
      },
    },
    {
      id: 'dash', label: 'Dash éclair', hint: 'Fonce très vite avec une traînée d’afterimages et de la poussière.',
      params: { anim: anim('Animation', 'dash'), endAnim: anim('Animation de fin', 'idle'), dist: num('Distance (px)', 160, -2000, 2000), frames: num('Durée (images)', 7, 2, 60), trail: sel('Traînée', 'color', [['color', 'Couleur'], ['rgb', 'Arc-en-ciel RVB'], ['ghost', 'Fantôme'], ['none', 'Aucune']]), color: col('Couleur de traînée', '#4cc2ff'), dust: bool('Poussière', true), lines: bool('Lignes de vitesse', false) },
      apply(a, f0, p) {
        const sc = scene();
        const st = R.actorStateAt(a, f0);
        const dir = facing(st);
        const x1 = st.x + dir * p.dist;
        O.setActorProps(a, f0, { x: st.x, y: st.y }, 'out');
        O.setActorProps(a, f0 + p.frames, { x: x1, y: st.y }, 'keep');
        setAnimIf(a, f0, p.anim);
        setAnimIf(a, f0 + p.frames + 2, p.endAnim);
        if (p.trail !== 'none') O.addActorFx(a, 'afterimage', f0, { dur: p.frames + 1, p: { count: 5, gap: 1, mode: p.trail, color: p.color, opacity: 0.7 } });
        if (p.dust) {
          O.addFx(sc, 'dust', f0, { x: st.x, y: st.y, behind: true, p: { size: 12, dir: String(-dir) } });
          O.addFx(sc, 'dust', f0 + p.frames, { x: x1, y: st.y, behind: true, p: { size: 9, dir: String(dir) } });
        }
        if (p.lines) O.addFx(sc, 'speedlines', f0, { dur: p.frames + 8, p: { mode: 'h', dir: String(-dir), density: 22 } });
        return f0 + p.frames + 2;
      },
    },
    {
      id: 'jump', label: 'Saut', hint: 'Saut en arc (montée rapide, descente qui accélère), poussière au décollage et à l’atterrissage.',
      params: { anim: anim('Animation', 'jump'), endAnim: anim('Animation de fin', 'idle'), height: num('Hauteur (px)', 60, 4, 2000), dist: num('Distance (px)', 0, -2000, 2000), frames: num('Durée (images)', 24, 4, 240), dust: bool('Poussière', true), shake: bool('Atterrissage lourd (tremblement)', false) },
      apply(a, f0, p) {
        const sc = scene();
        const st = R.actorStateAt(a, f0);
        const dir = facing(st);
        const half = Math.round(p.frames / 2);
        const x1 = st.x + dir * p.dist;
        O.setActorProps(a, f0, { x: st.x, y: st.y }, 'out');
        O.setActorProps(a, f0 + half, { y: st.y - p.height }, 'in');
        if (p.dist) {
          O.setKey(a.keys.x, f0, st.x, 'linear');
          O.setKey(a.keys.x, f0 + p.frames, x1, 'linear');
        }
        O.setActorProps(a, f0 + p.frames, { x: x1, y: st.y }, 'keep');
        setAnimIf(a, f0, p.anim, 'once');
        setAnimIf(a, f0 + p.frames, p.endAnim);
        if (p.dust) {
          O.addFx(sc, 'dust', f0, { x: st.x, y: st.y, behind: true, p: { size: 10, dir: '0' } });
          O.addFx(sc, 'dust', f0 + p.frames, { x: x1, y: st.y, behind: true, p: { size: 12, dir: '0' } });
        }
        if (p.shake) O.addFx(sc, 'shake', f0 + p.frames, { dur: 8, p: { intensity: 3, axis: 'y' } });
        return f0 + p.frames;
      },
    },
    {
      id: 'hit', label: 'Coup sur…', hint: 'Attaque un adversaire : arrêt sur coup, flash, impact, tremblement et recul — tout est réglé pour toi.',
      params: {
        target: actor('Cible'), anim: anim('Attaque', 'attack'), hurtAnim: anim('Animation de la cible', 'hurt', 'target'), idleAnim: anim('Retour attente', 'idle'),
        approach: bool('Foncer vers la cible si elle est loin', true), contact: num('Images avant l’impact', 4, 0, 60), hitstop: num('Arrêt sur coup (images)', 5, 0, 30),
        knock: num('Recul de la cible (px)', 36, 0, 600), fx: sel('Effet', 'impact', [['impact', 'Impact'], ['explosion', 'Explosion'], ['splash', 'Éclat'], ['slash', 'Slash'], ['sparks', 'Étincelles'], ['none', 'Aucun']]),
        palette: sel('Couleurs', 'feu', [['feu', 'Feu'], ['electrique', 'Électrique'], ['blanc', 'Blanc'], ['violet', 'Violet'], ['rouge', 'Rouge'], ['vert', 'Vert'], ['glace', 'Glace'], ['ombre', 'Ombre']]),
        shake: num('Tremblement écran (px)', 4, 0, 40), flash: bool('Flash blanc sur la cible', true), screenFlash: bool('Flash écran', false),
      },
      apply(a, f0, p) {
        const sc = scene();
        const b = SR.store.findActor(p.target) || nearestOther(a, f0);
        if (!b) throw new Error('Ajoute un deuxième perso dans la scène pour le frapper.');
        const sa = R.actorStateAt(a, f0), sb = R.actorStateAt(b, f0);
        const dir = Math.sign(sb.x - sa.x) || facing(sa);
        const ra = rectOf(a, f0), rb = rectOf(b, f0);
        const reach = Math.round(ra.w * 0.45 + rb.w * 0.35);
        const fc = f0 + p.contact;
        if (p.hitstop > 0) O.insertTime(sc, fc, p.hitstop);
        const hs = p.hitstop;
        // attacker faces the target, optionally rushes in
        O.setActorProps(a, f0, { x: sa.x, y: sa.y, flip: dir < 0 }, 'out');
        let ax = sa.x;
        if (p.approach && Math.abs(sb.x - sa.x) > reach + 6 && p.contact > 0) {
          ax = sb.x - dir * reach;
          O.setActorProps(a, fc, { x: ax, y: sa.y }, 'keep');
          O.addActorFx(a, 'afterimage', f0, { dur: p.contact, p: { count: 4, gap: 1, mode: 'color', color: '#4cc2ff', opacity: 0.6 } });
        } else O.setActorProps(a, fc, { x: sa.x, y: sa.y }, 'keep');
        setAnimIf(a, f0, p.anim, 'once');
        // target: pinned until the hit, then pushed back
        O.setActorProps(b, fc, { x: sb.x, y: sb.y, flip: dir > 0 }, 'linear');
        O.setActorProps(b, fc + hs, { x: sb.x, y: sb.y }, 'out');
        const kd = Math.max(4, Math.round(p.knock / 4) + 4);
        O.setActorProps(b, fc + hs + kd, { x: sb.x + dir * p.knock, y: sb.y }, 'keep');
        setAnimIf(b, fc, p.hurtAnim, 'once');
        const hurtLen = Math.max(kd + 6, animDuration(p.hurtAnim, sc.fps));
        const bIdle = O.guessAnim(SR.store.char(b.char), 'idle');
        if (bIdle && p.hurtAnim !== bIdle.id) setAnimIf(b, fc + hs + hurtLen, bIdle.id);
        if (p.flash) O.addActorFx(b, 'flash', fc, { dur: Math.max(2, hs), p: { color: '#ffffff' } });
        O.addActorFx(b, 'shake', fc, { dur: hs + 4, p: { intensity: 2 } });
        // effects at the contact point
        const px = sb.x - dir * Math.round(rb.w * 0.25);
        const py = Math.round(rb.y + rb.h * 0.42);
        const size = Math.max(14, Math.round(rb.h * 0.55));
        if (p.fx === 'slash') O.addFx(sc, 'slash', fc, { x: px, y: py, p: { size: Math.round(size * 0.9), palette: p.palette === 'feu' ? 'blanc' : p.palette, flip: dir < 0, angle: -50 } });
        else if (p.fx === 'splash') O.addFx(sc, 'splash', fc, { x: px, y: py, p: { size, palette: p.palette === 'feu' ? 'rouge' : p.palette, dir: dir > 0 ? 0 : 180 } });
        else if (p.fx !== 'none' && SR.fx.types[p.fx]) O.addFx(sc, p.fx, fc, { x: px, y: py, p: { size, palette: p.palette } });
        if (p.shake > 0) O.addFx(sc, 'shake', fc, { dur: hs + 8, p: { intensity: p.shake } });
        if (p.screenFlash) O.addFx(sc, 'flash', fc, { dur: 4, p: { opacity: 0.7 } });
        if (hs > 0) O.addFx(sc, 'hitstop', fc, { dur: hs });
        if (p.knock > 0) O.addFx(sc, 'dust', fc + hs, { x: sb.x, y: sb.y, behind: true, p: { size: 9, dir: String(dir) } });
        if (p.idleAnim && p.idleAnim !== p.anim) setAnimIf(a, fc + hs + 8, p.idleAnim);
        O.setActorProps(a, fc + hs + 8, { x: ax, y: sa.y }, 'keep');
        return fc + hs + 8;
      },
    },
    {
      id: 'launch', label: 'Projeter', hint: 'Le perso sélectionné est envoyé en l’air et retombe plus loin (KO).',
      params: { anim: anim('Animation', 'fall'), endAnim: anim('Animation à l’arrivée', 'fall'), dir: sel('Direction', 'back', [['back', 'Vers l’arrière'], ['front', 'Vers l’avant']]), dist: num('Distance (px)', 140, 0, 3000), height: num('Hauteur (px)', 50, 0, 2000), frames: num('Durée (images)', 26, 4, 240), spin: bool('Tourne sur lui-même', false), dust: bool('Poussière à l’arrivée', true), shake: num('Tremblement à l’arrivée', 3, 0, 40) },
      apply(a, f0, p) {
        const sc = scene();
        const st = R.actorStateAt(a, f0);
        const dir = facing(st) * (p.dir === 'back' ? -1 : 1);
        const x1 = st.x + dir * p.dist;
        const half = Math.round(p.frames * 0.42);
        O.setActorProps(a, f0, { x: st.x, y: st.y, rot: st.rot }, 'out');
        O.setKey(a.keys.x, f0, st.x, 'linear');
        O.setActorProps(a, f0 + half, { y: st.y - p.height }, 'in');
        O.setKey(a.keys.x, f0 + p.frames, x1, 'linear');
        O.setActorProps(a, f0 + p.frames, { y: st.y }, 'keep');
        if (p.spin) {
          O.setKey(a.keys.rot, f0, st.rot, 'linear');
          O.setKey(a.keys.rot, f0 + p.frames, st.rot - 360 * dir, 'step');
          O.setKey(a.keys.rot, f0 + p.frames + 1, st.rot, 'linear');
        }
        setAnimIf(a, f0, p.anim, 'once');
        if (p.endAnim && p.endAnim !== p.anim) setAnimIf(a, f0 + p.frames, p.endAnim, 'once');
        if (p.dust) O.addFx(sc, 'dust', f0 + p.frames, { x: x1, y: st.y, behind: true, p: { size: 14, dir: '0', count: 7 } });
        if (p.shake > 0) O.addFx(sc, 'shake', f0 + p.frames, { dur: 10, p: { intensity: p.shake, axis: 'y' } });
        return f0 + p.frames;
      },
    },
    {
      id: 'teleport', label: 'Téléportation', hint: 'Disparaît dans un flash et réapparaît plus loin (ou derrière une cible).',
      params: { target: actor('Réapparaître derrière (optionnel)'), dist: num('Distance si pas de cible (px)', 120, -3000, 3000), gap: num('Temps invisible (images)', 6, 1, 60), color: col('Couleur', '#c25bff') },
      optionalTarget: true,
      apply(a, f0, p) {
        const sc = scene();
        const st = R.actorStateAt(a, f0);
        const r = rectOf(a, f0);
        const b = p.target ? SR.store.findActor(p.target) : null;
        let x1, flip1 = st.flip;
        if (b && b.id !== a.id) {
          const sb = R.actorStateAt(b, f0);
          const side = sb.flip ? 1 : -1; // behind = opposite to where the target looks
          x1 = sb.x + side * Math.round(r.w * 0.9 + 6);
          flip1 = side > 0;
        } else x1 = st.x + facing(st) * p.dist;
        const fOut = f0 + 2, fIn = f0 + 2 + p.gap;
        O.setActorProps(a, f0, { x: st.x, y: st.y, opacity: 1, flip: st.flip }, 'step');
        O.setActorProps(a, fOut, { opacity: 0 }, 'step');
        O.setActorProps(a, fIn, { x: x1, opacity: 1, flip: flip1 }, 'step');
        O.setKey(a.keys.x, fOut, st.x, 'step');
        O.addActorFx(a, 'flash', f0, { dur: 2, p: { color: p.color } });
        O.addActorFx(a, 'flash', fIn, { dur: 2, p: { color: p.color } });
        O.addActorFx(a, 'afterimage', fIn, { dur: 3, p: { count: 3, gap: 1, mode: 'color', color: p.color, opacity: 0.6 } });
        const cy = Math.round(r.y + r.h / 2);
        O.addFx(sc, 'sparks', fOut - 1, { x: st.x, y: cy, p: { size: Math.round(r.h * 0.6), color: p.color, count: 12 } });
        O.addFx(sc, 'shockwave', fIn, { x: x1, y: st.y, behind: true, p: { size: Math.round(r.w * 1.2), color: p.color } });
        return fIn + 2;
      },
    },
    {
      id: 'zoom', label: 'Zoom dramatique', hint: 'La caméra zoome sur le perso, tient, puis revient.',
      params: { zoom: num('Zoom', 2, 1.1, 8, 0.1), in: num('Aller (images)', 6, 1, 120), hold: num('Pause (images)', 20, 0, 600), out: num('Retour (images)', 12, 1, 120), shake: bool('Petit tremblement au zoom', false) },
      apply(a, f0, p) {
        const sc = scene();
        const r = rectOf(a, f0);
        const cam = R.cameraAt(sc, f0);
        const tx = Math.round(r.x + r.w / 2), ty = Math.round(r.y + r.h / 2);
        const rot = (cam.rot * 180) / Math.PI;
        O.setCamera(sc, f0, { x: cam.x, y: cam.y, zoom: cam.zoom, rot }, 'out');
        O.setCamera(sc, f0 + p.in, { x: tx, y: ty, zoom: p.zoom, rot }, 'smooth');
        O.setCamera(sc, f0 + p.in + p.hold, { x: tx, y: ty, zoom: p.zoom, rot }, 'smooth');
        O.setCamera(sc, f0 + p.in + p.hold + p.out, { x: cam.x, y: cam.y, zoom: cam.zoom, rot }, 'smooth');
        if (p.shake) O.addFx(sc, 'shake', f0 + p.in, { dur: 8, p: { intensity: 2 } });
        return f0 + p.in + p.hold + p.out;
      },
    },
    {
      id: 'follow', label: 'Caméra qui suit', hint: 'Crée des clés de caméra qui suivent le perso pendant une durée.',
      params: { frames: num('Durée (images)', 90, 4, 3000), step: num('Une clé toutes les (images)', 3, 1, 30), followY: bool('Suivre aussi la hauteur', false), lag: num('Retard (0 = collé)', 0.25, 0, 0.95, 0.05) },
      apply(a, f0, p) {
        const sc = scene();
        const cam0 = R.cameraAt(sc, f0);
        let cx = cam0.x, cy = cam0.y;
        for (let f = f0; f <= f0 + p.frames; f += p.step) {
          const st = R.actorStateAt(a, R.freezeFrame(sc, f));
          const k = f === f0 ? 0 : 1 - p.lag;
          cx = cx + (st.x - cx) * k;
          if (p.followY) cy = cy + (st.y - sc.h * 0.25 - cy) * k;
          O.setCamera(sc, f, { x: Math.round(cx), y: Math.round(cy) }, 'linear');
        }
        return f0 + p.frames;
      },
    },
  ];
  P.byId = (id) => P.list.find((x) => x.id === id) || null;

  // One click = a whole exchange: rush in, several varied hits, a finisher.
  P.list.splice(4, 0, {
    id: 'combo', label: 'Combo auto', hint: 'Il fonce sur l’adversaire, enchaîne plusieurs coups avec des effets variés, puis l’envoie valser. Tout est généré.',
    params: {
      target: actor('Cible'), hits: num('Nombre de coups', 3, 1, 6),
      finisher: sel('Coup final', 'launch', [['launch', 'Projection (KO)'], ['explosion', 'Grosse explosion'], ['none', 'Coup normal']]),
      palette: sel('Couleurs', 'feu', [['feu', 'Feu'], ['electrique', 'Électrique'], ['blanc', 'Blanc'], ['violet', 'Violet'], ['rouge', 'Rouge'], ['vert', 'Vert'], ['glace', 'Glace'], ['ombre', 'Ombre']]),
      zoom: bool('Zoom sur le coup final', true),
    },
    apply(a, f0, p) {
      const b = SR.store.findActor(p.target) || nearestOther(a, f0);
      if (!b) throw new Error('Ajoute un deuxième perso dans la scène pour le combo.');
      const ch = SR.store.char(a.char), chB = SR.store.char(b.char);
      const attacks = ch ? ch.anims.filter((x) => O.ANIM_KINDS.attack.test(x.name)) : [];
      const hurt = O.guessAnim(chB, 'hurt');
      const fall = O.guessAnim(chB, 'fall') || hurt;
      const def = (id, actorObj, f, extra) => Object.assign(P.defaults(P.byId(id), actorObj, f), extra);
      let f = f0;
      const sa = R.actorStateAt(a, f), sb = R.actorStateAt(b, f);
      const gap = Math.abs(sb.x - sa.x) - Math.round(rectOf(a, f).w * 0.45 + rectOf(b, f).w * 0.35);
      if (gap > 40) {
        O.setActorProps(a, f, { flip: sb.x < sa.x }, 'keep');
        f = P.byId('dash').apply(a, f, def('dash', a, f, { dist: gap, frames: 6, lines: gap > 120 })) - 1;
      }
      const fxs = ['impact', 'slash', 'splash', 'sparks'];
      let lastContact = f;
      for (let i = 0; i < p.hits; i++) {
        const last = i === p.hits - 1;
        const an = attacks.length ? attacks[i % attacks.length] : null;
        lastContact = f + 3;
        const hitParams = def('hit', a, f, {
          target: b.id, anim: an ? an.id : '', hurtAnim: hurt ? hurt.id : '', contact: 3, hitstop: last ? 7 : 4,
          knock: last ? 26 : 12, fx: last && p.finisher === 'explosion' ? 'explosion' : fxs[i % fxs.length], palette: p.palette,
          shake: last ? 7 : 3, flash: true, screenFlash: last && p.finisher !== 'none', approach: true,
        });
        const e = P.byId('hit').apply(a, f, hitParams);
        if (!last) {
          // chain straight into the next attack (no 1-frame idle pop in between)
          a.anims = a.anims.filter((k) => k.f !== e);
          f = e - 2;
        } else f = e;
      }
      if (p.finisher === 'launch') {
        const fl = lastContact + 7; // when the last hit-stop ends
        const LF = 24;
        // the last hit planned a ground knock-back for the target: the flight replaces it
        for (const prop of ['x', 'y']) b.keys[prop] = b.keys[prop].filter((k) => !(k.f > fl && k.f <= fl + LF + 2));
        b.fx = b.fx.filter((x) => !(x.type === 'shake' && x.f > fl));
        const end = P.byId('launch').apply(b, fl, def('launch', b, fl, { anim: fall ? fall.id : '', endAnim: fall ? fall.id : '', dist: 120, height: 52, frames: LF }));
        // the hit preset scheduled a return to "idle" mid-air: drop it
        b.anims = b.anims.filter((k) => !(k.f > fl && k.f <= end && (!fall || k.anim !== fall.id)));
        f = Math.max(f, end);
      }
      if (p.zoom) P.byId('zoom').apply(a, lastContact, def('zoom', a, lastContact, { zoom: 1.5, in: 3, hold: 14, out: 10 }));
      return f;
    },
  });

  // Resolve default values (anim guesses depend on the actor / target).
  P.defaults = function (preset, actorObj, f) {
    const out = {};
    const char = actorObj ? SR.store.char(actorObj.char) : null;
    let target = null;
    if (preset.params.target && actorObj && !preset.optionalTarget) target = nearestOther(actorObj, f || 0);
    for (const k in preset.params) {
      const d = preset.params[k];
      if (d.t === 'anim') {
        const ch = d.of === 'target' ? (target ? SR.store.char(target.char) : null) : char;
        const g = ch ? O.guessAnim(ch, d.kind) : null;
        out[k] = g ? g.id : '';
      } else if (d.t === 'actor') out[k] = target ? target.id : '';
      else out[k] = d.def;
    }
    return out;
  };

  P.apply = function (id, actorObj, f0, params) {
    const pr = P.byId(id);
    if (!pr) throw new Error('Preset inconnu : ' + id);
    const p = Object.assign(P.defaults(pr, actorObj, f0), params || {});
    for (const k in pr.params) {
      const d = pr.params[k];
      if (d.t === 'num') {
        // values may come from the API: keep them finite and inside the allowed range
        let v = Number(p[k]);
        if (!isFinite(v)) v = d.def;
        if (d.min != null) v = Math.max(d.min, v);
        if (d.max != null) v = Math.min(d.max, v);
        p[k] = v;
      }
      if (d.t === 'bool') p[k] = p[k] === true || p[k] === 'true' || p[k] === 1;
      if (d.t === 'anim' && p[k]) {
        // accept names as well as ids
        if (!SR.store.anim(p[k])) {
          const owner = d.of === 'target' ? SR.store.findActor(p.target) : actorObj;
          const ch = owner ? SR.store.char(owner.char) : null;
          const an = ch ? SR.store.findAnimIn(ch, p[k]) : null;
          p[k] = an ? an.id : '';
        }
      }
      if (d.t === 'actor' && p[k]) {
        const t = SR.store.findActor(p[k]);
        p[k] = t ? t.id : '';
      }
    }
    return pr.apply(actorObj, Math.max(0, Math.round(f0)), p);
  };
})();
