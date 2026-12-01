/* SpriteRush — tab 3: the scene (stage, timeline, properties, effects, assisted presets). */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const UI = SR.ui;
  const el = U.el;
  const O = SR.ops;
  const R = SR.render;

  const T = (SR.tabScene = { playing: false, loop: true, guides: true, integerZoom: true });
  let root, leftBox, canvas, ctx, stageWrap, tl, props, timeLabel, playBtn, emptyHint, tlWrap;
  let stageSize = { w: 0, h: 0 }; // kept up to date by a ResizeObserver (no layout reads while drawing)
  const sc = () => SR.store.project.scene;
  const sel = () => UI.state.sel;
  const curF = () => UI.state.f;

  T.mount = function (host) {
    root = host;
    U.clear(root);
    root.classList.add('layout-scene');
    const left = el('aside.side.left');
    leftBox = el('div.scene-lib');
    left.appendChild(leftBox);

    const center = el('div.center');
    const tb = el('div.toolbar');
    playBtn = UI.iconBtn('play', 'Lecture / pause (Espace)', () => (T.playing ? pause() : play()));
    playBtn.classList.add('play-main');
    timeLabel = el('span.flabel.fixed.mono-num', { style: { width: '26ch' } }, '');
    tb.append(
      el('div.tgroup', [
        UI.iconBtn('first', 'Début (Origine)', () => seek(0)),
        UI.iconBtn('prev', 'Image précédente (,)', () => seek(curF() - 1)),
        playBtn,
        UI.iconBtn('next', 'Image suivante (.)', () => seek(curF() + 1)),
        UI.iconBtn('last', 'Fin (Fin)', () => seek(sc().len - 1)),
        timeLabel,
      ]),
      el('div.tsep'),
      el('div.tgroup', [
        UI.check({ label: 'Boucle', value: T.loop, onChange: (v) => (T.loop = v) }),
        UI.check({ label: 'Repères', value: T.guides, title: 'Ligne du sol et cadre de sélection', onChange: (v) => { T.guides = v; redraw(); } }),
      ]),
      el('div.tspacer'),
      el('div.tgroup', [
        UI.btn('Temps', { icon: 'dots', small: true, title: 'Insérer / supprimer des images à la tête de lecture', onClick: (e, b) => timeMenu(b) }),
        UI.btn('Scène', { icon: 'gear', small: true, title: 'Réglages de la scène', onClick: () => SR.bus.emit('ui:select', { kind: null }) }),
      ])
    );
    stageWrap = el('div.viewport.stage-view');
    canvas = el('canvas.stage');
    stageWrap.appendChild(canvas);
    emptyHint = el('div.stage-hint', [
      el('h2', 'Monte ta scène'),
      el('p', 'Glisse une animation depuis la colonne de gauche sur la scène, ajoute un fond, puis utilise les mouvements assistés.'),
      el('div.btn-row.center', [
        UI.btn('Ajouter un fond', { icon: 'image', onClick: addLayerDialog }),
        UI.btn('Ouvrir le projet d’exemple', { icon: 'wand', kind: 'ghost', onClick: () => SR.app.openDemo() }),
      ]),
    ]);
    stageWrap.appendChild(emptyHint);
    tlWrap = el('div.tl-wrap');
    const grip = el('div.tl-grip', { title: 'Glisse pour agrandir la timeline' });
    const tlHost = el('div.tl-host');
    const tlTools = el('div.tl-tools', [
      UI.iconBtn('minus', 'Dézoomer la timeline', () => { tl.ppf = Math.max(1, tl.ppf / 1.3); tl.redraw(); }),
      UI.iconBtn('plus', 'Zoomer la timeline', () => { tl.ppf = Math.min(48, tl.ppf * 1.3); tl.redraw(); }),
      UI.iconBtn('expand', 'Toute la scène', () => tl.zoomToFit()),
    ]);
    tlWrap.append(grip, tlTools, tlHost);
    center.append(tb, stageWrap, tlWrap);
    props = el('aside.side.right.props');
    root.append(left, center, props);
    ctx = canvas.getContext('2d', { alpha: false });
    tl = new SR.Timeline(tlHost);
    T.timeline = tl;
    bindGrip(grip);
    bindStage();
    stageSize = UI.watchSize(stageWrap, () => redraw());

    SR.bus.on('ui:select', (s) => {
      UI.state.sel = Object.assign({ kind: null, id: null, key: null, afx: null }, s || {});
      renderProps();
      redraw();
      tl.redraw();
    });
    SR.bus.on('ui:seek', (f) => seek(f));
    // panels of a hidden tab are rebuilt when the tab is shown again
    const visible = () => root.classList.contains('active');
    SR.bus.on('change', (e) => {
      redraw();
      tl.redraw();
      if (!(e && e.live)) {
        validateSel();
        if (visible()) {
          renderLeft();
          renderProps();
        }
      }
    });
    SR.bus.on('restore', () => {
      validateSel();
      if (visible()) {
        renderLeft(true);
        renderProps();
      }
      redraw();
      tl.redraw();
    });
    SR.bus.on('load', () => {
      UI.state.f = 0;
      UI.state.sel = { kind: null };
      setTimeout(() => tl.zoomToFit(), 50);
    });
    SR.bus.on('ui:animMenu', (o) => animMenu(o.actor, o.f, o.x, o.y));
    SR.bus.on('ui:renameActor', (a) => renameActor(a));
    SR.bus.on('ui:timelineMenu', timelineMenu);
    renderLeft();
    renderProps();
  };

  function validateSel() {
    const s = sel();
    const scene = sc();
    if (s.kind === 'actor' && !scene.actors.some((a) => a.id === s.id)) UI.state.sel = { kind: null };
    if (s.kind === 'fx' && !scene.fx.some((a) => a.id === s.id)) UI.state.sel = { kind: null };
    if (s.kind === 'audio' && !scene.audio.some((a) => a.id === s.id)) UI.state.sel = { kind: null };
    if (s.kind === 'layer' && !scene.layers.some((a) => a.id === s.id)) UI.state.sel = { kind: null };
    if (s.kind === 'actor' && s.afx) {
      const a = SR.store.actor(s.id);
      if (a && !a.fx.some((x) => x.id === s.afx)) s.afx = null;
    }
    if (UI.state.f >= scene.len) UI.state.f = Math.max(0, scene.len - 1);
  }

  /* ---------- left column: library, effects, backgrounds, sounds ---------- */
  // Rebuilt only when what it shows has changed (not on every move of a character).
  let leftSig = '';
  function leftSignature() {
    const p = SR.store.project;
    const s = sel();
    const parts = [s.kind === 'layer' || s.kind === 'audio' ? s.kind + s.id : ''];
    for (const c of p.chars) {
      parts.push(c.id, c.name);
      for (const a of c.anims) parts.push(a.id, a.name, a.frames[0] ? a.frames[0].sprite : '');
    }
    for (const l of p.scene.layers) parts.push(l.id, l.name, l.front ? 1 : 0);
    for (const a of p.scene.audio) parts.push(a.id, a.snd, a.f);
    return parts.join('|');
  }
  function renderLeft(force) {
    if (!leftBox) return;
    const sig = leftSignature();
    if (!force && sig === leftSig) return;
    leftSig = sig;
    U.clear(leftBox);
    const p = SR.store.project;
    // characters
    const chars = el('div.slib');
    if (!p.chars.length) chars.appendChild(el('p.hint', 'Aucun perso. Découpe une planche dans l’onglet 1.'));
    for (const c of p.chars) {
      const det = el('details.slib-char', { open: p.chars.length <= 3 });
      det.appendChild(el('summary', [SR.icon('user', 14), el('span', c.name)]));
      const grid = el('div.slib-anims');
      for (const a of c.anims) {
        const first = a.frames[0] ? SR.store.sprite(a.frames[0].sprite) : null;
        const it = el('button.slib-anim', { type: 'button', draggable: true, title: 'Glisse sur la scène, ou clique pour ajouter « ' + a.name + ' »' }, [UI.spriteThumb(first, 36, 2), el('span', a.name)]);
        it.addEventListener('dragstart', (e) => {
          e.dataTransfer.setData('application/x-sr-anim', JSON.stringify({ char: c.id, anim: a.id }));
          e.dataTransfer.effectAllowed = 'copy';
        });
        it.addEventListener('click', () => {
          const s = sel();
          const act = s.kind === 'actor' ? SR.store.actor(s.id) : null;
          if (act && act.char === c.id) {
            SR.store.change('Animation', () => O.setActorAnim(act, curF(), a.id, { mode: 'play', loop: 'auto' }));
            UI.toast('« ' + a.name + ' » à partir de l’image ' + curF() + '.');
          } else addActorAt(c, a, null);
        });
        grid.appendChild(it);
      }
      det.appendChild(grid);
      det.appendChild(UI.btn('Sprite seul (sans animation)…', { small: true, kind: 'ghost', icon: 'image', title: 'Pose un sprite découpé tel quel : une pose, un objet, un décor', onClick: () => pickPose(c) }));
      chars.appendChild(det);
    }
    leftBox.appendChild(UI.section('Persos', [chars, UI.hint('Clic = ajouter. Si un perso de ce type est sélectionné, le clic change son animation à la tête de lecture.')]));

    // effects palette
    const fxBox = el('div.fx-pal');
    for (const [cat, label] of SR.fx.cats) {
      fxBox.appendChild(el('div.fx-cat', label));
      const g = el('div.fx-grid');
      for (const [type, d] of Object.entries(SR.fx.types)) {
        if (d.cat !== cat) continue;
        const b = el('button.fx-item', { type: 'button', draggable: true, title: d.label + ' — ' + d.hint }, [SR.fx.thumb(type, 40), el('span', d.label)]);
        b.addEventListener('click', () => addFxAtPlayhead(type));
        b.addEventListener('dragstart', (e) => {
          e.dataTransfer.setData('application/x-sr-fx', type);
          e.dataTransfer.effectAllowed = 'copy';
        });
        g.appendChild(b);
      }
      fxBox.appendChild(g);
    }
    leftBox.appendChild(UI.section('Effets', [fxBox]));

    // layers
    const lay = el('div.mini-list');
    p.scene.layers.forEach((l) => {
      const row = el('button.mini-row' + (sel().kind === 'layer' && sel().id === l.id ? '.on' : ''), { type: 'button' }, [SR.icon('image', 14), el('span', l.name), l.front ? el('em', 'devant') : null]);
      row.addEventListener('click', () => SR.bus.emit('ui:select', { kind: 'layer', id: l.id }));
      lay.appendChild(row);
    });
    leftBox.appendChild(UI.section('Fonds', [lay, UI.btn('Ajouter un fond', { icon: 'plus', small: true, onClick: addLayerDialog })]));

    // 3D sets
    const envList = el('div.mini-list');
    (p.scene.envs || []).forEach((e) => {
      const when = e.hidden ? 'masqué' : e.from != null || e.to != null ? (e.from || 0) + '–' + (e.to == null ? '…' : e.to) : null;
      const row = el('button.mini-row' + (sel().kind === 'env' && sel().id === e.id ? '.on' : ''), { type: 'button' }, [SR.icon('cube', 14), el('span', e.name), when ? el('em', when) : null]);
      row.addEventListener('click', () => {
        const f = curF();
        if ((e.from != null && f < e.from) || (e.to != null && e.to !== '' && f > e.to)) SR.bus.emit('ui:seek', e.from || 0);
        SR.bus.emit('ui:select', { kind: 'env', id: e.id });
      });
      envList.appendChild(row);
    });
    leftBox.appendChild(UI.section('Décors 3D', [
      envList,
      UI.btn('Nouveau décor 3D', { icon: 'plus', small: true, onClick: addEnvDialog }),
      UI.hint('Un ciel panoramique et un sol en perspective autour du combat : la caméra peut tourner, passer en contre-plongée ou en plongée. Les persos restent des sprites.'),
    ]));

    // sounds
    const snd = el('div.mini-list');
    p.scene.audio.forEach((a) => {
      const s = p.sounds[a.snd];
      const row = el('button.mini-row' + (sel().kind === 'audio' && sel().id === a.id ? '.on' : ''), { type: 'button' }, [SR.icon('sound', 14), el('span', s ? s.name : 'son'), el('em', 'f' + a.f)]);
      row.addEventListener('click', () => SR.bus.emit('ui:select', { kind: 'audio', id: a.id }));
      snd.appendChild(row);
    });
    leftBox.appendChild(UI.section('Sons', [snd, UI.btn('Ajouter un son', { icon: 'plus', small: true, onClick: addSoundDialog }), UI.hint('Tes propres bruitages et musiques (WAV, MP3, OGG). Placés à la tête de lecture.')]));
  }

  /* ---------- adding things ---------- */
  function addActorAt(char, anim, pos) {
    const s = sc();
    const n = s.actors.length;
    const x = pos ? pos[0] : Math.round(s.w / 2 + (n % 2 ? 1 : -1) * Math.min(s.w / 4, 40 + n * 12));
    let y = pos ? pos[1] : s.ground;
    // feet snap to the floor unless the character is clearly dropped in the air
    if (pos && (y > s.ground || s.ground - y < 60)) y = s.ground;
    const act = SR.store.change('Ajouter « ' + char.name + ' »', () => {
      const a = O.addActor(s, char, { anim: anim ? anim.id : null, x: Math.round(x), y: Math.round(y), flip: pos ? false : n % 2 === 1 });
      if (curF() > 0) {
        a.from = 0;
      }
      return a;
    });
    SR.bus.emit('ui:select', { kind: 'actor', id: act.id });
  }
  // A sliced sprite used as it is: a still pose for the selected actor, or a new actor
  async function pickPose(char, actor) {
    const sp = await UI.pickSprite(char);
    if (!sp) return;
    const s = sel();
    const act = actor || (s.kind === 'actor' ? SR.store.actor(s.id) : null);
    if (act && act.char === char.id) {
      SR.store.change('Pose fixe', () => O.setActorPose(act, curF(), sp.id));
      UI.toast('Pose fixe à partir de l’image ' + curF() + '.');
      return;
    }
    const sc0 = sc();
    const a = SR.store.change('Ajouter un sprite', () => O.addActor(sc0, char, { sprite: sp.id, x: Math.round(sc0.w / 2), y: sc0.ground, f: 0, name: char.name + ' (sprite)' }));
    SR.bus.emit('ui:select', { kind: 'actor', id: a.id });
  }
  function addFxAtPlayhead(type, pos) {
    const s = sc();
    const d = SR.fx.types[type];
    let x, y;
    if (pos) [x, y] = pos;
    else if (d.space === 'world') {
      const a = sel().kind === 'actor' ? SR.store.actor(sel().id) : null;
      if (a) {
        const r = R.actorRect(a, curF());
        x = Math.round(r.x + r.w / 2);
        y = type === 'dust' || type === 'shockwave' ? Math.round(r.st.y) : Math.round(r.y + r.h / 2);
      } else {
        const cam = R.cameraAt(s, curF());
        x = Math.round(cam.x);
        y = type === 'dust' || type === 'shockwave' ? s.ground : Math.round(cam.y);
      }
    } else {
      x = Math.round(s.w / 2);
      y = type === 'text' ? Math.round(s.h * 0.22) : Math.round(s.h / 2);
    }
    const fx = SR.store.change('Ajouter ' + d.label, () => O.addFx(s, type, curF(), { x, y, behind: type === 'dust' || type === 'shockwave' }));
    SR.bus.emit('ui:select', { kind: 'fx', id: fx.id });
  }
  async function addLayerDialog() {
    const files = await UI.pickFiles('image', true);
    for (const f of files || []) await T.addLayerBytes(f.bytes, f.name);
  }
  T.addLayerBytes = async function (bytes, name) {
    const id = await SR.store.addImageBytes(bytes, name);
    const l = SR.store.change('Ajouter un fond', () => O.addLayer(sc(), id, { name: U.stripExt(U.baseName(name)), fit: 'height', repeatX: false }));
    SR.bus.emit('ui:select', { kind: 'layer', id: l.id });
    SR.bus.emit('ui:tab', 'scene');
  };
  // New 3D set: the sky panorama, then the ground texture (optional)
  function addEnvDialog() {
    const st = { sky: null, ground: null };
    const skyLbl = el('span.hint', 'aucune image');
    const gndLbl = el('span.hint', 'aucune image (sol uni)');
    const pick = async (k, lbl) => {
      const f = await UI.pickFiles('image', false);
      if (f && f.length) { st[k] = f[0]; lbl.textContent = f[0].name; }
    };
    UI.modal({
      title: 'Nouveau décor 3D',
      body: [
        el('p', 'Le ciel : une image panoramique (tout le tour, 360°), l’horizon vers le bas de l’image. Le sol : une petite texture qui se répète (pavés, sable, herbe).'),
        el('div.btn-row', [UI.btn('Ciel…', { icon: 'image', small: true, onClick: () => pick('sky', skyLbl) }), skyLbl]),
        el('div.btn-row', [UI.btn('Sol…', { icon: 'image', small: true, onClick: () => pick('ground', gndLbl) }), gndLbl]),
        UI.hint('Ensuite : ajoute des objets (rochers, colonnes, arbres…) et règle la caméra (Angle autour, Hauteur, Distance).'),
      ],
      actions: [
        { label: 'Annuler', onClick: (m) => m.close() },
        {
          label: 'Créer', kind: 'primary', icon: 'cube',
          onClick: async (m) => {
            if (!st.sky && !st.ground) return UI.toast('Choisis au moins un ciel ou un sol.', 'warn');
            m.close();
            const skyId = st.sky ? await SR.store.addImageBytes(st.sky.bytes, st.sky.name) : null;
            const gndId = st.ground ? await SR.store.addImageBytes(st.ground.bytes, st.ground.name) : null;
            const name = st.sky ? U.stripExt(U.baseName(st.sky.name)) : 'Décor 3D';
            const e = SR.store.change('Décor 3D', () => O.addEnv(sc(), { name, sky: skyId, ground: gndId, from: curF() > 0 ? curF() : null }));
            SR.bus.emit('ui:select', { kind: 'env', id: e.id });
          },
        },
      ],
    });
  }
  async function addEnvObjects(e) {
    const files = await UI.pickFiles('image', true);
    if (!files || !files.length) return;
    const ids = [];
    for (const f of files) ids.push(await SR.store.addImageBytes(f.bytes, f.name));
    const cx = Math.round(R.cameraAt(sc(), curF()).x);
    SR.store.change('Objets du décor', () => ids.forEach((img, i) => e.objects.push({ img, x: cx + (i - (ids.length - 1) / 2) * 60, z: 120, scale: 1, flip: false })));
    SR.render.clearEnvCache();
  }
  async function addSoundDialog() {
    const files = await UI.pickFiles('audio', true);
    for (const f of files || []) await T.addSoundBytes(f.bytes, f.name);
  }
  T.addSoundBytes = async function (bytes, name) {
    try {
      const sid = await SR.store.addSoundBytes(bytes, name);
      const c = SR.store.change('Ajouter un son', () => O.addAudio(sc(), sid, curF(), 1));
      SR.bus.emit('ui:select', { kind: 'audio', id: c.id });
      SR.bus.emit('ui:tab', 'scene');
    } catch (e) {
      UI.toast('Son illisible : ' + e.message, 'error');
    }
  };

  /* ---------- playback ---------- */
  let playStart = 0, playF0 = 0;
  function play() {
    if (T.playing) return;
    if (curF() >= sc().len - 1) UI.state.f = 0;
    T.playing = true;
    playStart = performance.now();
    playF0 = curF();
    SR.audio.play(sc(), playF0);
    U.clear(playBtn).appendChild(SR.icon('pause', 18));
    requestAnimationFrame(tickPlay);
  }
  function pause() {
    if (!T.playing) return;
    T.playing = false;
    SR.audio.stop();
    U.clear(playBtn).appendChild(SR.icon('play', 18));
    renderProps();
  }
  T.play = play;
  T.pause = pause;
  function tickPlay(now) {
    if (!T.playing) return;
    const s = sc();
    let f = playF0 + Math.floor(((now - playStart) / 1000) * s.fps);
    if (f >= s.len) {
      if (T.loop) {
        playF0 = 0;
        playStart = now;
        f = 0;
        SR.audio.play(s, 0);
      } else {
        UI.state.f = s.len - 1;
        pause();
        redraw();
        tl.redraw();
        return;
      }
    }
    if (f !== UI.state.f) {
      UI.state.f = f;
      tl.follow(f);
      drawStage();
      tl.redrawHead();
    }
    requestAnimationFrame(tickPlay);
  }
  function seek(f) {
    const s = sc();
    f = U.clamp(Math.round(f), 0, Math.max(0, s.len - 1));
    UI.state.f = f;
    if (T.playing) {
      playF0 = f;
      playStart = performance.now();
      SR.audio.play(s, f);
    }
    redraw();
    tl.redrawHead();
    updateTime();
    if (!T.playing) propsSoon();
  }
  T.seek = seek;
  function updateTime() {
    const s = sc();
    const t = String(curF()).padStart(3, ' ') + ' / ' + s.len + '  ·  ' + (curF() / s.fps).toFixed(2) + ' s';
    if (timeLabel.textContent !== t) timeLabel.textContent = t;
  }
  function timeMenu(btn) {
    const f = curF();
    UI.menuAt(btn, [
      { label: 'Insérer 5 images à ' + f, icon: 'plus', onClick: () => SR.store.change('Insérer du temps', () => O.insertTime(sc(), f, 5)) },
      { label: 'Insérer 1 seconde à ' + f, icon: 'plus', onClick: () => SR.store.change('Insérer du temps', () => O.insertTime(sc(), f, sc().fps)) },
      { label: 'Supprimer 5 images à ' + f, icon: 'minus', onClick: () => SR.store.change('Supprimer du temps', () => O.removeTime(sc(), f, 5)) },
      { sep: true },
      { label: 'Couper la scène ici (fin)', icon: 'cut', onClick: () => SR.store.change('Durée', () => (sc().len = Math.max(1, f + 1))) },
      { label: 'Allonger la scène de 2 s', icon: 'plus', onClick: () => SR.store.change('Durée', () => (sc().len += sc().fps * 2)) },
    ]);
  }

  /* ---------- stage drawing ---------- */
  let raf = 0;
  function redraw() {
    if (raf) return;
    raf = requestAnimationFrame(() => {
      raf = 0;
      drawStage();
    });
  }
  T.redraw = redraw;
  // The panel shows values at the play head: while scrubbing it is rebuilt once the head rests.
  let propsTimer = 0;
  function propsSoon() {
    clearTimeout(propsTimer);
    propsTimer = setTimeout(() => {
      propsTimer = 0;
      if (!T.playing) renderProps();
    }, 90);
  }

  let stageGeo = null;
  let stageView = null; // view of the last stage draw (exports keep their own)
  function layoutStage() {
    const s = sc();
    const dpr = window.devicePixelRatio || 1;
    const availW = Math.max(50, stageSize.w - 24) * dpr, availH = Math.max(50, stageSize.h - 24) * dpr;
    let S = Math.min(availW / s.w, availH / s.h);
    // whole-number zoom keeps every art pixel the same size (only when it doesn't shrink the stage too much)
    if (T.integerZoom && S >= 2) S = Math.floor(S);
    const W = Math.max(1, Math.round(s.w * S)), H = Math.max(1, Math.round(s.h * S));
    if (canvas.width !== W || canvas.height !== H) {
      canvas.width = W;
      canvas.height = H;
    }
    const cw = W / dpr, ch = H / dpr;
    if (canvas._cssW !== cw || canvas._cssH !== ch) {
      canvas._cssW = cw;
      canvas._cssH = ch;
      canvas.style.width = cw + 'px';
      canvas.style.height = ch + 'px';
    }
    stageGeo = { S, W, H, dpr };
    return stageGeo;
  }
  function drawStage() {
    if (!root || !root.classList.contains('active')) return;
    const s = sc();
    updateTime();
    const g = layoutStage();
    const hint = s.actors.length || s.layers.length ? 'none' : '';
    if (emptyHint.style.display !== hint) emptyHint.style.display = hint;
    stageView = R.drawScene(ctx, curF(), { scale: g.S, outW: g.W, outH: g.H, overlay: T.guides && !T.playing ? overlay : null });
  }
  function overlay(c, v) {
    const s = sc();
    const g = stageGeo;
    // ground line
    const gy = Math.round(R.worldToScreen(v, 0, s.ground)[1]) + 0.5;
    c.save();
    c.setLineDash([6, 6]);
    c.strokeStyle = 'rgba(255,210,63,.35)';
    c.lineWidth = 1;
    c.beginPath();
    c.moveTo(0, gy);
    c.lineTo(g.W, gy);
    c.stroke();
    c.setLineDash([]);
    const se = sel();
    // world fx anchors active now
    for (const fx of s.fx) {
      const d = SR.fx.types[fx.type];
      if (!d || d.space === 'none' || d.noPos) continue;
      const active = curF() >= fx.f && curF() < fx.f + fx.dur;
      const isSel = se.kind === 'fx' && se.id === fx.id;
      if (!active && !isSel) continue;
      const [x, y] = d.space === 'world' ? R.worldToScreen(v, fx.x, fx.y) : [fx.x * g.S, fx.y * g.S];
      c.strokeStyle = isSel ? '#ffd23f' : 'rgba(255,255,255,.5)';
      c.lineWidth = isSel ? 2 : 1;
      c.beginPath();
      c.arc(Math.round(x), Math.round(y), isSel ? 7 : 5, 0, Math.PI * 2);
      c.moveTo(x - 11, y);
      c.lineTo(x + 11, y);
      c.moveTo(x, y - 11);
      c.lineTo(x, y + 11);
      c.stroke();
    }
    // selected actor
    if (se.kind === 'actor') {
      const a = SR.store.actor(se.id);
      if (a && R.actorVisible(a, curF())) {
        const r = R.actorRect(a, curF());
        const [x0, y0] = R.worldToScreen(v, r.x, r.y);
        const [x1, y1] = R.worldToScreen(v, r.x + r.w, r.y + r.h);
        c.setLineDash([4, 3]);
        c.strokeStyle = '#4cc2ff';
        c.lineWidth = 1;
        c.strokeRect(Math.round(x0) - 1.5, Math.round(y0) - 1.5, Math.round(x1 - x0) + 3, Math.round(y1 - y0) + 3);
        c.setLineDash([]);
        const [ax, ay] = R.worldToScreen(v, r.st.x, r.st.y);
        c.fillStyle = '#4cc2ff';
        c.fillRect(Math.round(ax) - 5, Math.round(ay), 11, 1);
        c.fillRect(Math.round(ax), Math.round(ay) - 5, 1, 11);
        c.font = '600 11px "Segoe UI", sans-serif';
        c.fillStyle = '#4cc2ff';
        c.fillText(a.name, Math.round(x0), Math.round(y0) - 6);
      }
    }
    c.restore();
  }

  /* ---------- stage interaction ---------- */
  function toCanvas(e) {
    const r = canvas.getBoundingClientRect();
    return [((e.clientX - r.left) / r.width) * canvas.width, ((e.clientY - r.top) / r.height) * canvas.height];
  }
  function hitActor(cx, cy) {
    const s = sc();
    const v = stageView;
    if (!v) return null;
    const [wx, wy] = R.screenToWorld(v, cx, cy);
    for (let i = s.actors.length - 1; i >= 0; i--) {
      const a = s.actors[i];
      if (!R.actorVisible(a, curF())) continue;
      const r = R.actorRect(a, curF());
      const pad = 3 / v.k;
      if (wx >= r.x - pad && wx <= r.x + r.w + pad && wy >= r.y - pad && wy <= r.y + r.h + pad) {
        // pixel test for precision
        const st = r.st;
        if (st.sprite && !st.rot) {
          const img = SR.assets.getImg(st.sprite.img);
          let lx = Math.floor((wx - r.x) / (st.scale * (st.sx || 1))), ly = Math.floor((wy - r.y) / (st.scale * (st.sy || 1)));
          if (st.drawFlip) lx = st.sprite.w - 1 - lx;
          if (st.flipY) ly = st.sprite.h - 1 - ly;
          if (img && lx >= 0 && ly >= 0 && lx < img.width && ly < img.height) {
            const key = 'alpha:' + st.sprite.img;
            let data = SR.assets.cache.get(key);
            if (!data) {
              data = img.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, img.width, img.height).data;
              SR.assets.cache.set(key, data);
            }
            let hitPx = false;
            for (let dy = -2; dy <= 2 && !hitPx; dy++)
              for (let dx = -2; dx <= 2 && !hitPx; dx++) {
                const xx = lx + dx, yy = ly + dy;
                if (xx >= 0 && yy >= 0 && xx < img.width && yy < img.height && data[(yy * img.width + xx) * 4 + 3] > 0) hitPx = true;
              }
            if (!hitPx) continue;
          }
        }
        return a;
      }
    }
    return null;
  }
  function hitFx(cx, cy) {
    const s = sc();
    const v = stageView;
    const g = stageGeo;
    if (!v || !g) return null;
    for (const fx of s.fx) {
      const d = SR.fx.types[fx.type];
      if (!d || d.space === 'none' || d.noPos) continue;
      const active = (curF() >= fx.f && curF() < fx.f + fx.dur) || (sel().kind === 'fx' && sel().id === fx.id);
      if (!active) continue;
      const [x, y] = d.space === 'world' ? R.worldToScreen(v, fx.x, fx.y) : [fx.x * g.S, fx.y * g.S];
      if (Math.hypot(cx - x, cy - y) <= 12 * g.dpr) return fx;
    }
    return null;
  }
  function bindStage() {
    let drag = null;
    canvas.addEventListener('pointerdown', (e) => {
      if (T.playing) pause();
      const [cx, cy] = toCanvas(e);
      canvas.setPointerCapture(e.pointerId);
      if (e.button === 2) return;
      const fx = hitFx(cx, cy);
      if (fx) {
        SR.bus.emit('ui:select', { kind: 'fx', id: fx.id });
        drag = { kind: 'fx', fx, cx, cy, x0: fx.x, y0: fx.y };
        return;
      }
      const a = hitActor(cx, cy);
      if (a) {
        const already = sel().kind === 'actor' && sel().id === a.id;
        if (!already) SR.bus.emit('ui:select', { kind: 'actor', id: a.id });
        // a selected puppet: a limb under the pointer turns around its joint
        if (already && stageView) {
          const [wx, wy] = R.screenToWorld(stageView, cx, cy);
          const ld = SR.rigUI.startDrag(a, curF(), wx, wy, e);
          if (ld) {
            drag = ld;
            return;
          }
        }
        const st = R.actorState(a, curF());
        drag = { kind: 'actor', actor: a, cx, cy, x0: st.x, y0: st.y, moved: false };
        return;
      }
      SR.bus.emit('ui:select', { kind: null });
    });
    canvas.addEventListener('pointermove', (e) => {
      if (!drag) {
        const [cx, cy] = toCanvas(e);
        const ha = hitFx(cx, cy) ? null : hitActor(cx, cy);
        let cur = hitFx(cx, cy) || ha ? 'move' : 'default';
        if (ha && SR.rigUI.posing && sel().kind === 'actor' && sel().id === ha.id && stageView) {
          const [wx, wy] = R.screenToWorld(stageView, cx, cy);
          const hp = SR.rigUI.partUnder(ha, curF(), wx, wy);
          const c = hp && SR.store.char(ha.char);
          const part = c && SR.rig.part(c.rig, hp.id);
          if (part && part.parent) cur = 'grab';
        }
        canvas.style.cursor = cur;
        return;
      }
      const [cx, cy] = toCanvas(e);
      const v = stageView;
      if (drag.kind === 'limb') {
        const [wx, wy] = R.screenToWorld(v, cx, cy);
        SR.rigUI.moveDrag(drag, wx, wy);
        return;
      }
      let dx = (cx - drag.cx) / (drag.kind === 'fx' && SR.fx.types[drag.fx.type].space === 'screen' ? stageGeo.S : v.k);
      let dy = (cy - drag.cy) / (drag.kind === 'fx' && SR.fx.types[drag.fx.type].space === 'screen' ? stageGeo.S : v.k);
      if (v.rot && !(drag.kind === 'fx' && SR.fx.types[drag.fx.type].space === 'screen')) {
        const c = Math.cos(-v.rot), s = Math.sin(-v.rot);
        [dx, dy] = [dx * c - dy * s, dx * s + dy * c];
      }
      if (e.shiftKey) {
        if (Math.abs(dx) > Math.abs(dy)) dy = 0;
        else dx = 0;
      }
      if (Math.abs(dx) < 0.5 && Math.abs(dy) < 0.5 && !drag.moved) return;
      drag.moved = true;
      if (drag.kind === 'actor') {
        SR.store.begin('Déplacer');
        SR.store.change('Déplacer', () => O.setActorProps(drag.actor, curF(), { x: Math.round(drag.x0 + dx), y: Math.round(drag.y0 + dy) }, 'keep'));
      } else {
        SR.store.begin('Déplacer l’effet');
        SR.store.change('Déplacer l’effet', () => {
          drag.fx.x = Math.round(drag.x0 + dx);
          drag.fx.y = Math.round(drag.y0 + dy);
        });
      }
    });
    const up = () => {
      if (drag && drag.kind === 'limb') {
        SR.rigUI.endDrag(drag);
        drag = null;
        return;
      }
      if (drag && drag.moved) SR.store.end();
      if (drag && drag.kind === 'actor' && drag.moved) SR.bus.emit('ui:select', { kind: 'actor', id: drag.actor.id, key: curF() });
      drag = null;
    };
    canvas.addEventListener('pointerup', up);
    canvas.addEventListener('pointercancel', up);
    canvas.addEventListener('dblclick', (e) => {
      const [cx, cy] = toCanvas(e);
      const a = hitActor(cx, cy);
      if (a) animMenu(a, curF(), e.clientX, e.clientY);
    });
    canvas.addEventListener('contextmenu', (e) => {
      e.preventDefault();
      const [cx, cy] = toCanvas(e);
      const a = hitActor(cx, cy);
      if (a) {
        SR.bus.emit('ui:select', { kind: 'actor', id: a.id });
        actorMenu(a, e.clientX, e.clientY);
      }
    });
    stageWrap.addEventListener('dragover', (e) => {
      const t = e.dataTransfer.types;
      if (t.includes('application/x-sr-anim') || t.includes('application/x-sr-fx')) {
        e.preventDefault();
        e.dataTransfer.dropEffect = 'copy';
        stageWrap.classList.add('dropping');
      }
    });
    stageWrap.addEventListener('dragleave', () => stageWrap.classList.remove('dropping'));
    stageWrap.addEventListener('drop', (e) => {
      stageWrap.classList.remove('dropping');
      const animData = e.dataTransfer.getData('application/x-sr-anim');
      const fxType = e.dataTransfer.getData('application/x-sr-fx');
      if (!animData && !fxType) return;
      e.preventDefault();
      e.stopPropagation();
      const [cx, cy] = toCanvas(e);
      const v = stageView;
      if (!v) return;
      if (animData) {
        const o = JSON.parse(animData);
        const c = SR.store.char(o.char);
        const a = c && c.anims.find((x) => x.id === o.anim);
        if (c) addActorAt(c, a, R.screenToWorld(v, cx, cy));
      } else {
        const d = SR.fx.types[fxType];
        const pos = d.space === 'world' ? R.screenToWorld(v, cx, cy) : [cx / stageGeo.S, cy / stageGeo.S];
        addFxAtPlayhead(fxType, pos.map(Math.round));
      }
    });
  }

  function bindGrip(grip) {
    grip.addEventListener('pointerdown', (e) => {
      grip.setPointerCapture(e.pointerId);
      const y0 = e.clientY, h0 = tlWrap.getBoundingClientRect().height;
      const move = (ev) => {
        tlWrap.style.height = U.clamp(h0 - (ev.clientY - y0), 120, window.innerHeight * 0.7) + 'px';
      };
      const up = () => {
        grip.removeEventListener('pointermove', move);
        grip.removeEventListener('pointerup', up);
        redraw();
        tl.redraw();
      };
      grip.addEventListener('pointermove', move);
      grip.addEventListener('pointerup', up);
    });
  }

  /* ---------- menus ---------- */
  function animMenu(actor, f, x, y) {
    const c = SR.store.char(actor.char);
    if (!c) return;
    const st = R.actorState(actor, f);
    UI.menu(x, y, [{ title: 'Animation à partir de l’image ' + f }].concat(
      c.anims.map((a) => ({
        label: a.name + (st.anim && st.anim.id === a.id ? '  (actuelle)' : ''),
        icon: 'film',
        onClick: () => SR.store.change('Animation', () => O.setActorAnim(actor, f, a.id, { mode: 'play', loop: 'auto', frame: 0 })),
      })),
      [{ sep: true }, { label: 'Sprite fixe (sans animation)…', icon: 'image', onClick: () => { UI.state.f = f; pickPose(c, actor); } }],
      SR.rig.has(c) ? [{ label: 'Pantin (membres)', icon: 'hand', onClick: () => SR.rigUI.editPose(actor, f, 'Pantin', () => {}) }] : []
    ));
  }
  function actorMenu(a, x, y) {
    UI.menu(x, y, [
      { label: 'Changer d’animation ici…', icon: 'film', onClick: () => animMenu(a, curF(), x, y) },
      { label: 'Retourner (miroir) ici', icon: 'flip', kbd: 'F', onClick: () => flipActor(a) },
      { label: 'Clé complète ici', icon: 'key', kbd: 'K', onClick: () => SR.store.change('Clé', () => O.pinActor(a, curF())) },
      { sep: true },
      { label: 'Renommer', icon: 'text', onClick: () => renameActor(a) },
      { label: 'Dupliquer', icon: 'copy', onClick: () => { const c = SR.store.change('Dupliquer', () => O.duplicateActor(sc(), a)); SR.bus.emit('ui:select', { kind: 'actor', id: c.id }); } },
      { label: 'Passer devant', icon: 'up', onClick: () => reorder(a, 1) },
      { label: 'Passer derrière', icon: 'down', onClick: () => reorder(a, -1) },
      { sep: true },
      { label: 'Supprimer de la scène', icon: 'trash', danger: true, onClick: () => SR.store.change('Supprimer', () => O.removeActor(sc(), a.id)) },
    ]);
  }
  function timelineMenu(o) {
    const h = o.hit;
    const f = o.f;
    const items = [];
    if (h.type === 'key' || (h.type === 'row' && h.actor) || h.type === 'animseg' || h.type === 'animkey') {
      const a = h.actor;
      const kf = h.type === 'key' ? h.f : f;
      SR.bus.emit('ui:select', { kind: 'actor', id: a.id, key: h.type === 'key' ? h.f : null });
      items.push({ title: a.name + ' — image ' + kf });
      if (h.type === 'key') {
        items.push({ label: 'Supprimer la clé', icon: 'trash', onClick: () => SR.store.change('Supprimer la clé', () => O.removeActorKeysAt(a, h.f, false)) });
        for (const [k, l] of U.easeNames) items.push({ label: 'Mouvement : ' + l, icon: 'right', onClick: () => SR.store.change('Interpolation', () => O.setActorEaseAt(a, h.f, k)) });
      } else {
        items.push({ label: 'Clé complète ici', icon: 'key', onClick: () => SR.store.change('Clé', () => O.pinActor(a, f)) });
        items.push({ label: 'Changer d’animation ici…', icon: 'film', onClick: () => animMenu(a, f, o.x, o.y) });
      }
      if (h.type === 'animkey') items.push({ label: 'Supprimer ce changement d’animation', icon: 'trash', danger: true, disabled: a.anims.length < 2, onClick: () => SR.store.change('Supprimer', () => (a.anims = a.anims.filter((k) => k !== h.key))) });
    } else if (h.type === 'camkey' || (h.row && h.row.kind === 'camera')) {
      items.push({ title: 'Caméra — image ' + f });
      if (h.type === 'camkey') {
        items.push({ label: 'Supprimer la clé caméra', icon: 'trash', onClick: () => SR.store.change('Supprimer', (p) => Object.values(p.scene.camera.keys).forEach((t) => O.removeKey(t, h.f))) });
        for (const [k, l] of U.easeNames) items.push({ label: 'Mouvement : ' + l, icon: 'right', onClick: () => SR.store.change('Interpolation', (p) => Object.values(p.scene.camera.keys).forEach((t) => { const kk = O.keyAt(t, h.f); if (kk) kk.e = k; })) });
      } else items.push({ label: 'Clé caméra ici', icon: 'key', onClick: () => SR.store.change('Caméra', () => O.pinCamera(sc(), f)) });
    } else if (h.type === 'fx' || h.type === 'audio' || h.type === 'afx') {
      const it = h.item;
      const listOf = () => {
        if (h.type === 'afx') {
          const act = SR.store.actor(h.actor.id);
          return act ? act.fx : null;
        }
        return h.type === 'fx' ? sc().fx : sc().audio;
      };
      const id = it.id;
      items.push({ label: 'Dupliquer', icon: 'copy', onClick: () => SR.store.change('Dupliquer', () => {
        const arr = listOf();
        const cur = arr && arr.find((x) => x.id === id);
        if (!cur) return;
        const c = U.clone(cur);
        c.id = U.uid(h.type === 'audio' ? 'aud' : 'fx');
        c.f = cur.f + (cur.dur || 1);
        arr.push(c);
        O.ensureLen(sc(), c.f + (c.dur || 1) - 1);
      }) });
      items.push({ label: 'Supprimer', icon: 'trash', danger: true, onClick: () => SR.store.change('Supprimer', () => {
        const arr = listOf();
        const i = arr ? arr.findIndex((x) => x.id === id) : -1;
        if (i >= 0) arr.splice(i, 1);
      }) });
    } else {
      items.push({ label: 'Insérer 5 images ici', icon: 'plus', onClick: () => SR.store.change('Insérer du temps', () => O.insertTime(sc(), f, 5)) });
      items.push({ label: 'Supprimer 5 images ici', icon: 'minus', onClick: () => SR.store.change('Supprimer du temps', () => O.removeTime(sc(), f, 5)) });
    }
    UI.menu(o.x, o.y, items);
  }
  async function renameActor(a) {
    const n = await UI.prompt('Nom', a.name, { title: 'Renommer' });
    if (n && n.trim()) SR.store.change('Renommer', () => (a.name = n.trim()));
  }
  function reorder(a, d) {
    SR.store.change('Ordre', () => {
      const arr = sc().actors;
      const i = arr.indexOf(a);
      const j = U.clamp(i + d, 0, arr.length - 1);
      arr.splice(i, 1);
      arr.splice(j, 0, a);
    });
  }
  function flipActor(a) {
    const st = R.actorState(a, curF());
    SR.store.change('Miroir', () => O.setActorProps(a, curF(), { flip: !st.flip }, 'keep'));
  }

  /* ---------- keyboard ---------- */
  // client (window) coordinates of a world point on the stage (tests, tools)
  T.worldToClient = function (wx, wy) {
    if (!stageView) return null;
    const [cx, cy] = R.worldToScreen(stageView, wx, wy);
    const r = canvas.getBoundingClientRect();
    return { x: r.left + (cx / canvas.width) * r.width, y: r.top + (cy / canvas.height) * r.height };
  };
  T.handleKey = function (e) {
    const k = e.key;
    const s = sel();
    const a = s.kind === 'actor' ? SR.store.actor(s.id) : null;
    if (k === ' ') {
      T.playing ? pause() : play();
    } else if (k === ',') seek(curF() - (e.shiftKey ? 10 : 1));
    else if (k === '.') seek(curF() + (e.shiftKey ? 10 : 1));
    else if (k === 'Home') seek(0);
    else if (k === 'End') seek(sc().len - 1);
    else if (a && k.startsWith('Arrow')) {
      const m = e.shiftKey ? 10 : 1;
      const st = R.actorState(a, curF());
      const dx = k === 'ArrowLeft' ? -m : k === 'ArrowRight' ? m : 0;
      const dy = k === 'ArrowUp' ? -m : k === 'ArrowDown' ? m : 0;
      SR.store.change('Déplacer', () => O.setActorProps(a, curF(), { x: Math.round(st.x + dx), y: Math.round(st.y + dy) }, 'keep'));
    } else if (a && (k === 'f' || k === 'F')) flipActor(a);
    else if (a && (k === 'k' || k === 'K')) SR.store.change('Clé', () => O.pinActor(a, curF()));
    else if (k === 'Delete' || k === 'Backspace') {
      if (s.kind === 'actor' && s.afx) SR.store.change('Supprimer l’effet', () => { a.fx = a.fx.filter((x) => x.id !== s.afx); });
      else if (s.kind === 'actor' && s.key != null) SR.store.change('Supprimer la clé', () => O.removeActorKeysAt(a, s.key, false));
      else if (s.kind === 'actor') SR.store.change('Supprimer', () => O.removeActor(sc(), s.id));
      else if (s.kind === 'fx') SR.store.change('Supprimer l’effet', () => (sc().fx = sc().fx.filter((x) => x.id !== s.id)));
      else if (s.kind === 'audio') SR.store.change('Supprimer le son', () => (sc().audio = sc().audio.filter((x) => x.id !== s.id)));
      else if (s.kind === 'layer') SR.store.change('Supprimer le fond', () => (sc().layers = sc().layers.filter((x) => x.id !== s.id)));
      else if (s.kind === 'env') SR.store.change('Supprimer le décor 3D', () => (sc().envs = (sc().envs || []).filter((x) => x.id !== s.id)));
      else if (s.kind === 'camera' && s.key != null) SR.store.change('Supprimer', (p) => Object.values(p.scene.camera.keys).forEach((t) => O.removeKey(t, s.key)));
      else return false;
    } else if (k === 'Escape') SR.bus.emit('ui:select', { kind: null });
    else return false;
    return true;
  };

  /* ---------- properties panel ---------- */
  function renderProps() {
    if (!props) return;
    const scroll = props.scrollTop;
    U.clear(props);
    const s = sel();
    if (s.kind === 'actor') actorProps(SR.store.actor(s.id), s);
    else if (s.kind === 'fx') fxProps(SR.store.fxItem(s.id));
    else if (s.kind === 'camera') cameraProps(s);
    else if (s.kind === 'audio') audioProps(sc().audio.find((x) => x.id === s.id));
    else if (s.kind === 'layer') layerProps(sc().layers.find((x) => x.id === s.id));
    else if (s.kind === 'env') envProps((sc().envs || []).find((x) => x.id === s.id));
    else sceneProps();
    props.scrollTop = scroll;
  }
  T.renderProps = renderProps;

  const keyMark = (track, f) => (O.keyAt(track, f) ? '◆ ' : '◇ ');

  function actorProps(a, s) {
    if (!a) return sceneProps();
    const f = curF();
    const st = R.actorState(a, f);
    const c = SR.store.char(a.char);
    const head = el('div.prop-head', [
      el('div.ph-title', [el('strong', a.name), el('span', c ? c.name : '')]),
      el('div.btn-row', [
        UI.iconBtn('text', 'Renommer', () => renameActor(a), { kind: 'ghost' }),
        UI.iconBtn('copy', 'Dupliquer', () => { const n = SR.store.change('Dupliquer', () => O.duplicateActor(sc(), a)); SR.bus.emit('ui:select', { kind: 'actor', id: n.id }); }, { kind: 'ghost' }),
        UI.iconBtn('trash', 'Supprimer', () => SR.store.change('Supprimer', () => O.removeActor(sc(), a.id)), { kind: 'ghost' }),
      ]),
    ]);
    props.appendChild(head);

    // presets first: the fastest way to animate
    const pgrid = el('div.preset-grid');
    for (const p of SR.presets.list) {
      const b = el('button.preset', { type: 'button', title: p.hint }, [el('span.p-name', p.label)]);
      b.addEventListener('click', () => presetDialog(p, a));
      pgrid.appendChild(b);
    }
    props.appendChild(UI.section('Mouvements assistés', [pgrid, UI.hint('Appliqués à partir de la tête de lecture (image ' + f + ').')]));

    // animation at f
    const ak = R.animKeyAt(a, f);
    const isPose = !!(ak && ak.mode === 'sprite');
    const isRig = !!(ak && ak.mode === 'rig');
    const hasRig = !!(c && SR.rig.has(c));
    const animSel = UI.select({
      label: 'Animation',
      value: isRig ? '__rig' : isPose ? '__pose' : st.anim ? st.anim.id : '',
      options: (c ? c.anims.map((x) => [x.id, x.name]) : []).concat([['__pose', '★ Sprite fixe (sans animation)…']], hasRig ? [['__rig', '★ Pantin (membres)']] : []),
      onChange: (v) => {
        if (v === '__pose') return c && pickPose(c, a);
        if (v === '__rig') return SR.rigUI.editPose(a, f, 'Pantin', () => {});
        SR.store.change('Animation', () => O.setActorAnim(a, f, v, { mode: 'play', loop: 'auto', frame: 0 }));
      },
    });
    const modeSel = UI.select({
      label: 'Lecture',
      value: ak ? (ak.mode === 'hold' ? 'hold' : ak.loop || 'auto') : 'auto',
      options: [['auto', 'Selon l’anim'], ['loop', 'En boucle'], ['once', 'Une fois'], ['pingpong', 'Aller-retour'], ['hold', 'Image figée']],
      onChange: (v) => SR.store.change('Lecture', () => {
        const animId = st.anim ? st.anim.id : ak ? ak.anim : c && c.anims[0] ? c.anims[0].id : null;
        if (!animId) return;
        const k = O.setActorAnim(a, f, animId, {});
        if (v === 'hold') {
          k.mode = 'hold';
          k.frame = Math.max(0, st.frameIdx);
        } else {
          k.mode = 'play';
          k.loop = v;
          k.frame = 0;
        }
      }),
    });
    const kids = [animSel];
    if (isRig) {
      kids.push(UI.hint('Le perso est animé par son pantin : ses membres prennent les poses réglées ci-dessous.'));
    } else if (isPose) {
      // a still pose has no playback mode, speed or frame
      kids.push(el('div.pose-row', [st.sprite ? UI.spriteThumb(st.sprite, 48, 2) : null, UI.btn('Changer de sprite…', { small: true, icon: 'image', onClick: () => c && pickPose(c, a) })]));
      kids.push(UI.hint('Sprite fixe : le perso garde cette pose, sans animation, jusqu’au prochain changement d’animation.'));
    } else {
      kids.push(modeSel);
      if (ak && ak.mode === 'hold' && st.anim) kids.push(UI.num({ label: 'Image figée', value: ak.frame + 1, min: 1, max: st.anim.frames.length, onChange: (v, ph) => UI.edit('Image figée', () => (ak.frame = v - 1), ph) }));
      else if (ak) kids.push(UI.num({ label: 'Vitesse', value: ak.speed || 1, min: 0.1, max: 8, step: 0.1, unit: '×', onChange: (v, ph) => UI.edit('Vitesse', () => (ak.speed = v), ph) }));
      kids.push(UI.hint(ak && ak.f === f ? 'Changement d’animation posé à cette image.' : 'Changer ici crée un changement d’animation à l’image ' + f + '.'));
    }
    props.appendChild(UI.section('Animation', kids));
    if (isRig && hasRig) props.appendChild(SR.rigUI.sceneSection(a, f, c));
    else if (hasRig) props.appendChild(UI.section('Pantin (membres)', [UI.hint('Ce perso a un pantin : choisis « ★ Pantin (membres) » dans Animation pour bouger ses bras et ses jambes comme tu veux.')]));

    // transform
    const num = (prop, label, step, opts) =>
      UI.num(Object.assign({
        label: keyMark(a.keys[prop], f) + label, value: st[prop], step,
        onChange: (v, ph) => UI.edit('Modifier ' + label, () => O.setActorProps(a, f, { [prop]: v }, 'keep'), ph),
      }, opts || {}));
    const easeSel = UI.select({
      label: 'Mouvement vers la clé suivante',
      value: (() => { for (const p of ['x', 'y', 'scale', 'rot', 'opacity']) { const k = O.keyAt(a.keys[p], f); if (k) return k.e; } return 'linear'; })(),
      options: U.easeNames,
      onChange: (v) => SR.store.change('Interpolation', () => { if (!SR.ops.actorKeyFrames(a).includes(f)) O.pinActor(a, f); O.setActorEaseAt(a, f, v); }),
    });
    props.appendChild(
      UI.section('Position à l’image ' + f, [
        el('div.grid2', [num('x', 'X', 1), num('y', 'Y', 1), num('scale', 'Échelle', 0.1, { min: 0.1, max: 20, precision: 2 }), num('rot', 'Rotation', 1, { unit: '°' })]),
        el('div.grid2', [num('sx', 'Largeur ×', 0.05, { min: 0.1, max: 8, precision: 2, title: 'Étire (plus de 1) ou écrase (moins de 1) le perso en largeur' }), num('sy', 'Hauteur ×', 0.05, { min: 0.1, max: 8, precision: 2, title: 'Étire ou écrase le perso en hauteur' })]),
        num('opacity', 'Opacité', 0.05, { min: 0, max: 1, precision: 2 }),
        UI.check({ label: keyMark(a.keys.flip, f) + 'Miroir (regarde à gauche)', value: st.flip, onChange: (v) => SR.store.change('Miroir', () => O.setActorProps(a, f, { flip: v }, 'keep')) }),
        UI.check({ label: keyMark(a.keys.flipY || [], f) + 'Tête en bas', value: !!st.flipY, onChange: (v) => SR.store.change('Tête en bas', () => O.setActorProps(a, f, { flipY: v }, 'keep')) }),
        el('div.btn-row', [
          UI.btn('Retourner', { icon: 'flip', small: true, title: 'Le perso regarde de l’autre côté à partir de cette image (F)', onClick: () => flipActor(a) }),
          UI.btn('Écrasement', { icon: 'stretch', small: true, title: 'Écrase puis relâche le perso (impact, atterrissage) sur 6 images', onClick: () => SR.store.change('Écrasement', () => {
            O.setActorProps(a, f, { sx: 1.25, sy: 0.8 }, 'out');
            O.setActorProps(a, f + 6, { sx: 1, sy: 1 }, 'linear');
          }) }),
          UI.btn('Étirement', { icon: 'stretch', small: true, title: 'Étire le perso en hauteur (saut, élan) sur 6 images', onClick: () => SR.store.change('Étirement', () => {
            O.setActorProps(a, f, { sx: 0.82, sy: 1.22 }, 'out');
            O.setActorProps(a, f + 6, { sx: 1, sy: 1 }, 'linear');
          }) }),
        ]),
        easeSel,
        el('div.btn-row', [
          UI.btn('Clé ici', { icon: 'key', small: true, title: 'Fige toutes les valeurs à cette image (K)', onClick: () => SR.store.change('Clé', () => O.pinActor(a, f)) }),
          UI.btn('Supprimer les clés ici', { icon: 'trash', small: true, kind: 'ghost', disabled: !SR.ops.actorKeyFrames(a).includes(f), onClick: () => SR.store.change('Supprimer les clés', () => O.removeActorKeysAt(a, f, false)) }),
        ]),
        UI.hint('◆ = clé posée à cette image. Modifier une valeur pose une clé. Glisse le perso sur la scène pour le déplacer.'),
      ])
    );

    // actor effects
    const fxList = el('div.afx-list');
    for (const x of a.fx) {
      const d = SR.fx.actorTypes[x.type];
      const on = s.afx === x.id;
      const row = el('div.afx-row' + (on ? '.on' : ''), [
        el('span.afx-dot', { style: { background: { afterimage: '#4cc2ff', flash: '#ffffff', shake: '#ff9a3c', blink: '#9aa0c8', tint: '#ff4f6d', aura: '#ffd23f' }[x.type] } }),
        el('span.afx-name', d ? d.label : x.type),
        el('span.afx-time', 'f' + x.f + ' → ' + (x.f + x.dur)),
      ]);
      row.addEventListener('click', () => SR.bus.emit('ui:select', { kind: 'actor', id: a.id, afx: on ? null : x.id }));
      fxList.appendChild(row);
      if (on) {
        const box = el('div.afx-edit');
        box.append(
          el('div.grid2', [
            UI.num({ label: 'Début', value: x.f, min: 0, onChange: (v, ph) => UI.edit('Effet', () => (x.f = v), ph) }),
            UI.num({ label: 'Durée', value: x.dur, min: 1, onChange: (v, ph) => UI.edit('Effet', () => (x.dur = v), ph) }),
          ]),
          UI.paramForm(d.params, x.p, (k, v, ph) => UI.edit('Effet', () => (x.p[k] = v), ph)),
          UI.btn('Retirer', { icon: 'trash', small: true, kind: 'ghost', onClick: () => SR.store.change('Retirer l’effet', () => (a.fx = a.fx.filter((y) => y !== x))) })
        );
        fxList.appendChild(box);
      }
    }
    const addFx = el('div.btn-grid.afx-add');
    for (const [type, d] of Object.entries(SR.fx.actorTypes)) {
      addFx.appendChild(UI.btn(d.label.replace(/ \(.+\)/, ''), {
        small: true, title: d.hint,
        onClick: () => {
          const x = SR.store.change('Ajouter ' + d.label, () => O.addActorFx(a, type, f, {}));
          SR.bus.emit('ui:select', { kind: 'actor', id: a.id, afx: x.id });
        },
      }));
    }
    props.appendChild(UI.section('Effets sur le perso', [fxList, addFx, UI.hint('Ajoutés à la tête de lecture.')]));

    props.appendChild(
      UI.section('Présence', [
        el('div.grid2', [
          UI.num({ label: 'Apparaît à', value: a.from || 0, min: 0, onChange: (v, ph) => UI.edit('Présence', () => (a.from = v), ph) }),
          UI.num({ label: 'Disparaît à', value: a.to == null || a.to === '' ? '' : a.to, min: 0, onChange: (v, ph) => UI.edit('Présence', () => (a.to = v), ph) }),
        ]),
        el('div.btn-row', [
          UI.btn('Apparaît ici', { small: true, onClick: () => SR.store.change('Présence', () => (a.from = f)) }),
          UI.btn('Disparaît ici', { small: true, onClick: () => SR.store.change('Présence', () => (a.to = f)) }),
          UI.btn('Toujours', { small: true, kind: 'ghost', onClick: () => SR.store.change('Présence', () => { a.from = 0; a.to = null; }) }),
        ]),
        UI.btn('Effet unique ici (joue 1× puis disparaît)', {
          small: true, icon: 'spark', title: 'Pour une explosion, une tornade de feu… importée depuis une planche',
          onClick: () => SR.store.change('Effet unique', () => {
            const an = st.anim || (c && c.anims[0]);
            if (!an) return;
            O.setActorAnim(a, f, an.id, { mode: 'play', loop: 'once', frame: 0, speed: 1 });
            a.from = f;
            a.to = f + Math.max(1, Math.round(R.animLength(an) * sc().fps)) - 1;
            O.ensureLen(sc(), a.to);
          }),
        }),
        el('div.btn-row', [UI.btn('Devant', { icon: 'up', small: true, onClick: () => reorder(a, 1) }), UI.btn('Derrière', { icon: 'down', small: true, onClick: () => reorder(a, -1) })]),
      ])
    );
  }

  function presetDialog(p, a) {
    const f = curF();
    const values = SR.presets.defaults(p, a, f);
    const ctxForm = {
      actors: sc().actors,
      selfId: a.id,
      rebuildOnActor: true,
      charFor: (of, vals) => {
        if (of === 'target') {
          const t = SR.store.findActor(vals.target);
          return t ? SR.store.char(t.char) : null;
        }
        return SR.store.char(a.char);
      },
    };
    const form = UI.paramForm(p.params, values, (k, v) => {
      if (k === 'target') {
        // refresh anim guesses of the target
        const t = SR.store.findActor(v);
        for (const [pk, pd] of Object.entries(p.params)) if (pd.t === 'anim' && pd.of === 'target') { const g = t ? O.guessAnim(SR.store.char(t.char), pd.kind) : null; values[pk] = g ? g.id : ''; }
        form.rebuild();
      }
    }, ctxForm);
    UI.modal({
      title: p.label + ' — ' + a.name,
      body: [el('p.hint', p.hint), form],
      actions: [
        { label: 'Annuler', kind: 'ghost', onClick: (m) => m.close() },
        {
          label: 'Appliquer', kind: 'primary', icon: 'wand',
          onClick: (m) => {
            try {
              const end = SR.store.change(p.label, () => SR.presets.apply(p.id, a, f, values));
              m.close();
              UI.toast(p.label + ' ajouté (images ' + f + ' → ' + end + ').', 'ok');
              SR.bus.emit('ui:seek', f);
            } catch (e) {
              UI.toast(e.message, 'error');
            }
          },
        },
      ],
    });
  }

  function fxProps(fx) {
    if (!fx) return sceneProps();
    const d = SR.fx.types[fx.type];
    props.appendChild(el('div.prop-head', [
      el('div.ph-title', [el('strong', d.label), el('span', d.hint)]),
      el('div.btn-row', [
        UI.iconBtn('copy', 'Dupliquer', () => { const c = SR.store.change('Dupliquer', () => { const n = U.clone(fx); n.id = U.uid('fx'); n.f = fx.f + fx.dur; sc().fx.push(n); return n; }); SR.bus.emit('ui:select', { kind: 'fx', id: c.id }); }, { kind: 'ghost' }),
        UI.iconBtn('trash', 'Supprimer', () => SR.store.change('Supprimer l’effet', () => (sc().fx = sc().fx.filter((x) => x !== fx))), { kind: 'ghost' }),
      ]),
    ]));
    const timing = [
      el('div.grid2', [
        UI.num({ label: 'Début', value: fx.f, min: 0, onChange: (v, ph) => UI.edit('Effet', () => (fx.f = v), ph) }),
        UI.num({ label: 'Durée', value: fx.dur, min: 1, max: 9999, onChange: (v, ph) => UI.edit('Effet', () => { fx.dur = v; O.ensureLen(sc(), fx.f + v - 1); }, ph) }),
      ]),
      UI.btn('Caler sur la tête de lecture', { small: true, onClick: () => SR.store.change('Effet', () => (fx.f = curF())) }),
    ];
    props.appendChild(UI.section('Timing', timing));
    if (d.space !== 'none' && !d.noPos) {
      const pos = [el('div.grid2', [
        UI.num({ label: 'X', value: fx.x, onChange: (v, ph) => UI.edit('Effet', () => (fx.x = v), ph) }),
        UI.num({ label: 'Y', value: fx.y, onChange: (v, ph) => UI.edit('Effet', () => (fx.y = v), ph) }),
      ])];
      if (d.space === 'world') pos.push(UI.check({ label: 'Derrière les persos', value: fx.behind, onChange: (v) => SR.store.change('Effet', () => (fx.behind = v)) }));
      pos.push(UI.hint(d.space === 'world' ? 'Glisse le repère sur la scène pour le placer.' : 'Position à l’écran (ne bouge pas avec la caméra).'));
      props.appendChild(UI.section('Position', pos));
    }
    if (Object.keys(d.params).length) props.appendChild(UI.section('Réglages', [UI.paramForm(d.params, fx.p, (k, v, ph) => UI.edit('Effet', () => (fx.p[k] = v), ph))]));
  }

  function cameraProps(s) {
    const scene = sc();
    const f = curF();
    const cam = R.cameraAt(scene, f);
    const K = scene.camera.keys;
    const num = (prop, label, val, step, o) =>
      UI.num(Object.assign({
        label: keyMark(K[prop], f) + label, value: val, step,
        onChange: (v, ph) => UI.edit('Caméra', () => O.setCamera(scene, f, { [prop]: v }, 'keep'), ph),
      }, o || {}));
    props.appendChild(el('div.prop-head', [el('div.ph-title', [el('strong', 'Caméra'), el('span', 'Ce que voit la vidéo')])]));
    props.appendChild(UI.section('Caméra à l’image ' + f, [
      el('div.grid2', [num('x', 'Centre X', U.round(cam.x, 1), 1), num('y', 'Centre Y', U.round(cam.y, 1), 1), num('zoom', 'Zoom', U.round(cam.zoom, 2), 0.05, { min: 0.1, max: 20, precision: 2 }), num('rot', 'Rotation', U.round((cam.rot * 180) / Math.PI, 1), 1, { unit: '°' })]),
      UI.select({
        label: 'Mouvement vers la clé suivante',
        value: (() => { for (const t of Object.values(K)) { const k = O.keyAt(t, f); if (k) return k.e; } return 'smooth'; })(),
        options: U.easeNames,
        onChange: (v) => SR.store.change('Caméra', () => { if (!O.cameraKeyFrames(scene).includes(f)) O.pinCamera(scene, f); Object.values(K).forEach((t) => { const k = O.keyAt(t, f); if (k) k.e = v; }); }),
      }),
      el('div.btn-row', [
        UI.btn('Clé ici', { icon: 'key', small: true, onClick: () => SR.store.change('Caméra', () => O.pinCamera(scene, f)) }),
        UI.btn('Recentrer', { small: true, onClick: () => SR.store.change('Caméra', () => O.setCamera(scene, f, { x: scene.w / 2, y: scene.h / 2, zoom: 1, rot: 0 }, 'keep')) }),
      ]),
      UI.hint('Astuce : sélectionne un perso puis « Zoom dramatique » ou « Caméra qui suit » dans les mouvements assistés.'),
    ]));
    const has3d = (scene.envs || []).some((e) => !e.hidden);
    const env = R.envAt ? R.envAt(scene, f) : null;
    const view = (v) => SR.store.change('Caméra', () => O.setCamera(scene, f, v, 'keep'));
    const autoH = scene.ground - cam.y;
    props.appendChild(UI.section('Vue 3D', has3d ? [
      el('div.grid2', [
        num('yaw', 'Angle autour', U.round(cam.yaw || 0, 1), 1, { unit: '°', title: '0 = de face (vue de côté classique). Tourne autour du combat : 90 = dans l’axe, 180 = de l’autre côté.' }),
        num('dist', 'Distance', U.round(cam.dist, 0), 10, { min: 40, max: 4000, title: 'Petite distance = perspective forte (grand-angle). Grande distance = perspective plate.' }),
        num('height', 'Hauteur', U.round(cam.height != null ? cam.height : autoH, 0), 2, { title: 'Hauteur de la caméra au-dessus du sol (px). Bas = contre-plongée, haut = plongée.' }),
      ]),
      el('div.btn-row', [
        UI.btn('Contre-plongée', { small: true, onClick: () => view({ height: 4, dist: Math.min(cam.dist, 300) }) }),
        UI.btn('Plongée', { small: true, onClick: () => view({ height: 160 }) }),
        UI.btn('Trois-quarts', { small: true, onClick: () => view({ yaw: (cam.yaw || 0) >= 0 ? 35 : -35 }) }),
        UI.btn('De face', { small: true, onClick: () => view({ yaw: 0, height: autoH }) }),
      ]),
      UI.hint(env ? 'Décor actif : « ' + env.name + ' ». Une clé « Angle autour » qui change sur un impact figé (arrêt sur image) fait tourner la caméra autour du coup.' : 'Aucun décor 3D visible à cette image : règle « Visible dès / Jusqu’à » du décor.'),
    ] : [UI.hint('Ajoute un décor 3D (colonne de gauche) pour faire tourner la caméra autour du combat, en contre-plongée ou en plongée.')]));
  }

  function envProps(e) {
    if (!e) return sceneProps();
    const ed = (k) => (v, ph) => UI.edit('Décor 3D', () => { e[k] = v; SR.render.clearEnvCache(); }, ph);
    const imgs = SR.store.project.images;
    props.appendChild(el('div.prop-head', [
      el('div.ph-title', [el('strong', e.name), el('span', 'Décor 3D')]),
      el('div.btn-row', [UI.iconBtn('trash', 'Supprimer', () => SR.store.change('Supprimer le décor 3D', () => (sc().envs = sc().envs.filter((x) => x !== e))), { kind: 'ghost' })]),
    ]));
    const sky = imgs[e.sky];
    props.appendChild(UI.section('Décor 3D', [
      UI.text({ label: 'Nom', value: e.name, onChange: (v) => SR.store.change('Décor 3D', () => (e.name = v || e.name)) }),
      el('div.grid2', [
        UI.num({ label: 'Visible dès', value: e.from == null ? 0 : e.from, min: 0, onChange: (v, ph) => UI.edit('Décor 3D', () => (e.from = v || null), ph) }),
        UI.num({ label: 'Jusqu’à', value: e.to == null ? '' : e.to, min: 0, onChange: (v, ph) => UI.edit('Décor 3D', () => (e.to = v), ph) }),
      ]),
      UI.color({ label: 'Brume (couleur du lointain)', value: e.fog || '#808080', onChange: ed('fog') }),
      el('div.grid2', [
        UI.num({ label: 'Brume dès', value: e.fogNear, min: 0, step: 50, unit: 'px', onChange: ed('fogNear') }),
        UI.num({ label: 'Brume totale', value: e.fogFar, min: 10, step: 50, unit: 'px', onChange: ed('fogFar') }),
        UI.num({ label: 'Ligne d’horizon du ciel', value: e.skyRow == null ? (sky ? Math.round(sky.h * 0.75) : 0) : e.skyRow, min: 0, title: 'La ligne de l’image du ciel qui touche l’horizon', onChange: ed('skyRow') }),
        UI.num({ label: 'Tours du ciel', value: e.skyStretch || 1, min: 1, max: 12, step: 1, title: 'Le panorama se répète ce nombre de fois autour : plus grand = ciel plus petit, plus lointain', onChange: ed('skyStretch') }),
        UI.num({ label: 'Taille du sol', value: e.tile || 1, min: 0.1, max: 16, step: 0.1, precision: 2, title: 'Pixels du monde par pixel de la texture', onChange: ed('tile') }),
      ]),
      UI.check({ label: 'Ombres sous les persos', value: e.shadows !== false, onChange: (v) => SR.store.change('Décor 3D', () => (e.shadows = v)) }),
      UI.check({ label: 'Masqué', value: !!e.hidden, onChange: (v) => SR.store.change('Décor 3D', () => (e.hidden = v)) }),
      el('div.btn-row', [UI.btn('Caméra', { icon: 'camera', small: true, onClick: () => SR.bus.emit('ui:select', { kind: 'camera' }) })]),
    ]));
    const list = el('div');
    e.objects.forEach((o, i) => {
      const im = imgs[o.img];
      const oed = (k) => (v, ph) => UI.edit('Objet du décor', () => (o[k] = v), ph);
      list.appendChild(el('div.env-obj', [
        el('div.btn-row', [el('strong', 'Objet ' + (i + 1) + (im ? ' (' + im.w + ' × ' + im.h + ')' : '')), UI.iconBtn('trash', 'Retirer', () => SR.store.change('Objet du décor', () => e.objects.splice(i, 1)), { kind: 'ghost' })]),
        el('div.grid2', [
          UI.num({ label: 'X', value: o.x, step: 5, onChange: oed('x') }),
          UI.num({ label: 'Profondeur', value: o.z, step: 5, title: 'Positif = derrière le combat, négatif = devant (premier plan)', onChange: oed('z') }),
          UI.num({ label: 'Échelle', value: o.scale, min: 0.05, max: 40, step: 0.1, precision: 2, onChange: oed('scale') }),
        ]),
        UI.check({ label: 'Miroir', value: !!o.flip, onChange: (v) => SR.store.change('Objet du décor', () => (o.flip = v)) }),
      ]));
    });
    props.appendChild(UI.section('Objets (' + e.objects.length + ')', [
      list,
      UI.btn('Ajouter des objets…', { icon: 'plus', small: true, onClick: () => addEnvObjects(e) }),
      UI.hint('Rochers, colonnes, arbres… posés sur le sol. X = le long du combat, Profondeur = vers le fond (ou vers la caméra si négatif).'),
    ]));
  }

  function audioProps(a) {
    if (!a) return sceneProps();
    const snd = SR.store.project.sounds[a.snd];
    props.appendChild(el('div.prop-head', [
      el('div.ph-title', [el('strong', snd ? snd.name : 'Son'), el('span', snd ? snd.duration.toFixed(2) + ' s' : '')]),
      el('div.btn-row', [
        UI.iconBtn('play', 'Écouter', () => SR.audio.preview(a.snd), { kind: 'ghost' }),
        UI.iconBtn('trash', 'Supprimer', () => SR.store.change('Supprimer le son', () => (sc().audio = sc().audio.filter((x) => x !== a))), { kind: 'ghost' }),
      ]),
    ]));
    props.appendChild(UI.section('Son', [
      el('div.grid2', [
        UI.num({ label: 'Début', value: a.f, min: 0, onChange: (v, ph) => UI.edit('Son', () => (a.f = v), ph) }),
        UI.num({ label: 'Durée', value: a.dur, min: 1, onChange: (v, ph) => UI.edit('Son', () => (a.dur = v), ph) }),
      ]),
      UI.num({ label: 'Volume', value: a.vol, min: 0, max: 2, step: 0.05, precision: 2, onChange: (v, ph) => UI.edit('Son', () => (a.vol = v), ph) }),
      UI.num({ label: 'Couper le début', value: a.off || 0, min: 0, max: snd ? snd.duration : 60, step: 0.05, precision: 2, unit: 's', onChange: (v, ph) => UI.edit('Son', () => (a.off = v), ph) }),
      UI.check({ label: 'Muet', value: !!a.muted, onChange: (v) => SR.store.change('Son', () => (a.muted = v)) }),
      UI.btn('Caler sur la tête de lecture', { small: true, onClick: () => SR.store.change('Son', () => (a.f = curF())) }),
    ]));
  }

  function layerProps(l) {
    if (!l) return sceneProps();
    const im = SR.store.project.images[l.img];
    props.appendChild(el('div.prop-head', [
      el('div.ph-title', [el('strong', l.name), el('span', im ? im.w + ' × ' + im.h + ' px' : '')]),
      el('div.btn-row', [UI.iconBtn('trash', 'Supprimer', () => SR.store.change('Supprimer le fond', () => (sc().layers = sc().layers.filter((x) => x !== l))), { kind: 'ghost' })]),
    ]));
    const ed = (k) => (v, ph) => UI.edit('Fond', () => (l[k] = v), ph);
    props.appendChild(UI.section('Fond', [
      UI.text({ label: 'Nom', value: l.name, onChange: (v) => SR.store.change('Fond', () => (l.name = v || l.name)) }),
      el('div.grid2', [
        UI.num({ label: 'X', value: l.x, onChange: ed('x') }),
        UI.num({ label: 'Y', value: l.y, onChange: ed('y') }),
        UI.num({ label: 'Échelle', value: l.scale, min: 0.05, max: 40, step: 0.05, precision: 3, onChange: ed('scale') }),
        UI.num({ label: 'Opacité', value: l.opacity, min: 0, max: 1, step: 0.05, precision: 2, onChange: ed('opacity') }),
      ]),
      UI.num({ label: 'Profondeur (parallaxe)', value: l.parallax, min: 0, max: 2, step: 0.05, precision: 2, title: '1 = bouge avec la scène, 0 = fixe à l’écran (ciel lointain), entre les deux = effet de profondeur', onChange: ed('parallax') }),
      UI.num({ label: 'Défilement auto', value: l.scrollX || 0, step: 5, unit: 'px/s', title: 'Fait défiler le fond (scène de course, nuages)', onChange: ed('scrollX') }),
      UI.check({ label: 'Répéter horizontalement', value: l.repeatX, onChange: (v) => SR.store.change('Fond', () => (l.repeatX = v)) }),
      UI.check({ label: 'Devant les persos (premier plan)', value: l.front, onChange: (v) => SR.store.change('Fond', () => (l.front = v)) }),
      UI.check({ label: 'Masqué', value: !!l.hidden, onChange: (v) => SR.store.change('Fond', () => (l.hidden = v)) }),
      el('div.btn-row', [
        UI.btn('Hauteur de la scène', { small: true, onClick: () => SR.store.change('Fond', () => { if (im) { l.scale = sc().h / im.h; l.y = 0; } }) }),
        UI.btn('Monter', { icon: 'up', small: true, onClick: () => SR.store.change('Ordre', () => { const arr = sc().layers; const i = arr.indexOf(l); if (i < arr.length - 1) { arr.splice(i, 1); arr.splice(i + 1, 0, l); } }) }),
        UI.btn('Descendre', { icon: 'down', small: true, onClick: () => SR.store.change('Ordre', () => { const arr = sc().layers; const i = arr.indexOf(l); if (i > 0) { arr.splice(i, 1); arr.splice(i - 1, 0, l); } }) }),
      ]),
      el('div.grid2', [
        UI.num({ label: 'Visible dès', value: l.from == null ? 0 : l.from, min: 0, onChange: (v, ph) => UI.edit('Fond', () => (l.from = v || null), ph) }),
        UI.num({ label: 'Jusqu’à', value: l.to == null ? '' : l.to, min: 0, onChange: (v, ph) => UI.edit('Fond', () => (l.to = v), ph) }),
      ]),
      UI.hint('Pour changer de décor en cours de scène, règle « Visible dès / Jusqu’à » (ou étire la barre dans la timeline).'),
    ]));
  }

  function sceneProps() {
    const s = sc();
    const p = SR.store.project;
    const sizes = [['480x270', '480 × 270 (16:9, export 1080p ×4)'], ['320x180', '320 × 180 (16:9, ×6)'], ['384x216', '384 × 216 (16:9, ×5)'], ['640x360', '640 × 360 (16:9, ×3)'], ['240x160', '240 × 160 (GBA)'], ['270x480', '270 × 480 (vertical TikTok)'], ['custom', 'Personnalisée']];
    const cur = s.w + 'x' + s.h;
    props.appendChild(el('div.prop-head', [el('div.ph-title', [el('strong', 'Scène'), el('span', 'Rien n’est sélectionné')])]));
    props.appendChild(UI.section('Réglages', [
      UI.text({ label: 'Nom du projet', value: p.name, onChange: (v) => SR.store.change('Nom', () => (p.name = v || p.name)) }),
      UI.select({
        label: 'Taille (pixels du dessin)', value: sizes.some((x) => x[0] === cur) ? cur : 'custom', options: sizes,
        onChange: (v) => { if (v === 'custom') return; const [w, h] = v.split('x').map(Number); SR.store.change('Taille', () => { const k = h / s.h; s.w = w; s.h = h; s.ground = Math.round(s.ground * k); }); },
      }),
      el('div.grid2', [
        UI.num({ label: 'Largeur', value: s.w, min: 16, max: 4096, onChange: (v, ph) => UI.edit('Taille', () => (s.w = v), ph) }),
        UI.num({ label: 'Hauteur', value: s.h, min: 16, max: 4096, onChange: (v, ph) => UI.edit('Taille', () => (s.h = v), ph) }),
      ]),
      el('div.grid2', [
        UI.select({ label: 'Images/s', value: String(s.fps), options: [['24', '24'], ['30', '30'], ['60', '60']], onChange: (v) => SR.store.change('Cadence', () => O.rescaleFps(s, Number(v))) }),
        UI.num({ label: 'Durée', value: U.round(s.len / s.fps, 2), min: 0.1, max: 3600, step: 0.5, precision: 2, unit: 's', onChange: (v, ph) => UI.edit('Durée', () => (s.len = Math.max(1, Math.round(v * s.fps))), ph) }),
      ]),
      UI.color({ label: 'Couleur de fond', value: s.bg, onChange: (v, ph) => UI.edit('Couleur', () => (s.bg = v), ph) }),
      UI.num({ label: 'Hauteur du sol (Y)', value: s.ground, title: 'Où se posent les pieds des persos', onChange: (v, ph) => UI.edit('Sol', () => (s.ground = v), ph) }),
      UI.check({ label: 'Pixels parfaits (positions entières)', value: s.pixelSnap !== false, onChange: (v) => SR.store.change('Pixels', () => (s.pixelSnap = v)) }),
      UI.check({ label: 'Zoom entier dans l’éditeur', value: T.integerZoom, onChange: (v) => { T.integerZoom = v; redraw(); } }),
    ]));
    props.appendChild(UI.section('Pour bien démarrer', [
      el('ol.quick', [
        el('li', 'Ajoute un fond (colonne de gauche).'),
        el('li', 'Glisse deux persos sur la scène.'),
        el('li', 'Sélectionne-en un et clique « Combo auto » : il fonce, frappe et met K.O. l’autre.'),
        el('li', 'Ajoute tes sons, puis Exporter.'),
      ]),
      el('div.btn-row', [UI.btn('Caméra', { icon: 'camera', small: true, onClick: () => SR.bus.emit('ui:select', { kind: 'camera' }) })]),
    ]));
  }
  T.onShow = function () {
    renderLeft(true);
    renderProps();
    redraw();
    setTimeout(() => {
      tl.redraw();
      if (!T._fitted) {
        T._fitted = true;
        tl.zoomToFit();
      }
    }, 30);
  };
})();
