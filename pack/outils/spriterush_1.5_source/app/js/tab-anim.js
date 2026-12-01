/* SpriteRush — tab 2: library + animation editor (order, timing, alignment with onion skin, export). */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const UI = SR.ui;
  const el = U.el;
  const S = UI.state.lib;

  const T = (SR.tabAnim = { onion: true, zoom: 0, t0: 0, acc: 0, bg: null, pickerOpen: false });
  let root, libBox, canvas, ctx, viewport, strip, props, toolbar, emptyLib, fpsField, loopField, playBtn, frameLabel;
  let vp = { w: 0, h: 0 }; // preview size, kept up to date by a ResizeObserver
  // Playing state: setting it (from the UI, the keyboard or the API) restarts the preview clock.
  let playing = true;
  Object.defineProperty(T, 'playing', {
    get: () => playing,
    set: (v) => {
      playing = !!v;
      T.acc = 0;
      lastTs = 0;
      requestDraw();
    },
    enumerable: true,
  });

  const curChar = () => SR.store.char(S.charId);
  const curAnim = () => {
    const c = curChar();
    return c ? c.anims.find((a) => a.id === S.animId) || null : null;
  };

  T.mount = function (host) {
    root = host;
    U.clear(root);
    root.classList.add('layout-3');
    // left: library
    const left = el('aside.side.left');
    libBox = el('div.lib');
    left.append(
      UI.section('Bibliothèque', [libBox], { cls: 'grow' }),
      el('div.side-foot', [UI.btn('Importer une planche', { icon: 'cut', onClick: () => SR.bus.emit('ui:tab', 'slice') })])
    );
    // center
    const center = el('div.center');
    toolbar = el('div.toolbar');
    playBtn = UI.iconBtn('pause', 'Lecture / pause (Espace)', () => togglePlay());
    frameLabel = el('span.flabel.fixed', { style: { width: '17ch' } }, '—');
    fpsField = UI.num({ label: 'Vitesse', value: 12, min: 1, max: 60, unit: 'img/s', compact: true, title: 'Images par seconde de l’animation', onChange: (v, ph) => editAnim((a) => (a.fps = v), ph, 'Vitesse') });
    loopField = UI.select({ value: 'loop', options: [['loop', 'En boucle'], ['pingpong', 'Aller-retour'], ['once', 'Une fois']], title: 'Lecture', onChange: (v) => editAnim((a) => (a.loop = v), 'end', 'Boucle') });
    toolbar.append(
      el('div.tgroup', [UI.iconBtn('prev', 'Frame précédente (,)', () => step(-1)), playBtn, UI.iconBtn('next', 'Frame suivante (.)', () => step(1)), frameLabel]),
      el('div.tsep'),
      el('div.tgroup', [fpsField, loopField]),
      el('div.tspacer'),
      el('div.tgroup', [
        UI.check({ label: 'Pelure d’oignon', value: T.onion, title: 'Affiche la frame d’avant (rouge) et d’après (bleu) pour aligner', onChange: (v) => { T.onion = v; requestDraw(); } }),
        UI.iconBtn('minus', 'Dézoomer', () => { T.zoom = Math.max(1, (T.zoom || autoZoom()) - 1); requestDraw(); }),
        UI.iconBtn('plus', 'Zoomer', () => { T.zoom = Math.min(16, (T.zoom || autoZoom()) + 1); requestDraw(); }),
        UI.iconBtn('expand', 'Zoom auto', () => { T.zoom = 0; requestDraw(); }),
      ])
    );
    viewport = el('div.viewport.anim-view');
    canvas = el('canvas');
    viewport.appendChild(canvas);
    emptyLib = el('div.empty-drop', [
      el('div.drop-art', SR.icon('film', 54)),
      el('h2', 'Ta bibliothèque est vide'),
      el('p', 'Découpe une planche de sprites : chaque ligne devient une animation prête à l’emploi.'),
      el('div.btn-row.center', [UI.btn('Aller à la découpe', { icon: 'cut', kind: 'primary', onClick: () => SR.bus.emit('ui:tab', 'slice') })]),
    ]);
    viewport.appendChild(emptyLib);
    strip = el('div.fstrip');
    center.append(toolbar, viewport, strip);
    // right
    props = el('aside.side.right');
    const holdForEdit = () => {
      if (!T.playing) return;
      T.playing = false;
      updatePlayBtn();
      const a = curAnim();
      if (a && T.propsFrame != null && a.frames[T.propsFrame]) S.frame = T.propsFrame;
      strip.querySelectorAll('.ftile').forEach((t, i) => t.classList.toggle('on', i === S.frame));
    };
    props.addEventListener('pointerdown', holdForEdit, true);
    props.addEventListener('focusin', holdForEdit, true);
    root.append(left, center, props);
    ctx = canvas.getContext('2d');
    vp = UI.watchSize(viewport, () => requestDraw());
    bindCanvas();
    // live edits (drags/scrubs) must not rebuild the panel being dragged
    SR.bus.on('change', (e) => {
      if (e && e.live) {
        if (root.classList.contains('active')) renderStrip();
        requestDraw();
      } else T.refresh();
    });
    SR.bus.on('restore', () => T.refresh());
    T.refresh();
  };

  function editAnim(fn, phase, label) {
    const a = curAnim();
    if (!a) return;
    UI.edit(label || 'Animation', () => fn(a), phase);
  }
  // idx = the frame shown in the panel when it was built (playback may have moved on since)
  function editFrame(fn, phase, label, idx) {
    const a = curAnim();
    if (idx == null) idx = S.frame;
    if (!a || !a.frames[idx]) return;
    UI.edit(label || 'Frame', () => fn(a.frames[idx], a), phase);
  }

  T.refresh = function () {
    if (!root) return;
    if (!root.classList.contains('active')) {
      T.stale = true;
      return;
    }
    T.stale = false;
    const chars = SR.store.project.chars;
    if (S.charId && !SR.store.char(S.charId)) S.charId = null;
    if (!S.charId && chars.length) S.charId = chars[0].id;
    const c = curChar();
    if (c && (!S.animId || !c.anims.some((a) => a.id === S.animId))) S.animId = c.anims[0] ? c.anims[0].id : null;
    const a = curAnim();
    if (a) S.frame = U.clamp(S.frame, 0, Math.max(0, a.frames.length - 1));
    emptyLib.style.display = chars.length ? 'none' : '';
    renderLib();
    renderStrip();
    renderProps();
    if (a) {
      fpsField.set(a.fps);
      loopField.set(a.loop);
    }
    requestDraw();
  };

  /* ---------- library list ---------- */
  function renderLib() {
    U.clear(libBox);
    const chars = SR.store.project.chars;
    if (!chars.length) {
      libBox.appendChild(el('p.hint', 'Aucun perso pour l’instant.'));
      return;
    }
    for (const c of chars) {
      const head = el('div.lib-char' + (c.id === S.charId ? '.open' : ''), [
        SR.icon('user', 14),
        el('span.lib-name', c.name),
        el('span.lib-count', String(c.anims.length)),
      ]);
      head.addEventListener('click', () => {
        S.charId = c.id;
        S.animId = c.anims[0] ? c.anims[0].id : null;
        S.frame = 0;
        T.refresh();
      });
      head.addEventListener('dblclick', () => renameChar(c));
      head.addEventListener('contextmenu', (e) => {
        e.preventDefault();
        UI.menu(e.clientX, e.clientY, [
          { label: 'Renommer', icon: 'text', onClick: () => renameChar(c) },
          { label: 'Nouvelle animation vide', icon: 'plus', onClick: () => newAnim(c) },
          { label: 'Ajouter une planche à ce perso', icon: 'cut', onClick: () => { SR.tabSlice.targetCharHint = c.id; SR.bus.emit('ui:tab', 'slice'); } },
          { sep: true },
          { label: 'Supprimer le perso', icon: 'trash', danger: true, onClick: () => deleteChar(c) },
        ]);
      });
      libBox.appendChild(head);
      if (c.id !== S.charId) continue;
      const list = el('div.lib-anims');
      for (const a of c.anims) {
        const first = a.frames[0] ? SR.store.sprite(a.frames[0].sprite) : null;
        const item = el('div.lib-anim' + (a.id === S.animId ? '.on' : ''), { draggable: true, title: 'Glisse-la sur la scène (onglet 3) pour l’utiliser' }, [
          UI.spriteThumb(first, 28, 1),
          el('span.lib-name', a.name),
          el('span.lib-count', a.frames.length + ''),
        ]);
        item.addEventListener('click', () => {
          S.animId = a.id;
          S.frame = 0;
          T.refresh();
        });
        item.addEventListener('dblclick', () => renameAnim(a));
        item.addEventListener('dragstart', (e) => {
          e.dataTransfer.setData('application/x-sr-anim', JSON.stringify({ char: c.id, anim: a.id }));
          e.dataTransfer.effectAllowed = 'copy';
        });
        item.addEventListener('contextmenu', (e) => {
          e.preventDefault();
          UI.menu(e.clientX, e.clientY, [
            { label: 'Renommer', icon: 'text', onClick: () => renameAnim(a) },
            { label: 'Dupliquer', icon: 'copy', onClick: () => SR.store.change('Dupliquer anim', () => { const n = SR.lib.duplicateAnim(c, a); S.animId = n.id; }) },
            { label: 'Exporter en GIF', icon: 'out', onClick: () => exportGif(a) },
            { label: 'Exporter pour un jeu (PNG + JSON)', icon: 'grid', onClick: () => exportStrip(a) },
            { sep: true },
            { label: 'Supprimer', icon: 'trash', danger: true, onClick: () => deleteAnim(c, a) },
          ]);
        });
        list.appendChild(item);
      }
      list.appendChild(UI.btn('Nouvelle animation', { icon: 'plus', small: true, kind: 'ghost', onClick: () => newAnim(c) }));
      libBox.appendChild(list);
    }
  }
  async function renameChar(c) {
    const n = await UI.prompt('Nom du perso', c.name, { title: 'Renommer' });
    if (n && n.trim()) SR.store.change('Renommer le perso', () => (c.name = n.trim()));
  }
  async function renameAnim(a) {
    const n = await UI.prompt('Nom de l’animation (ex. Course, Coup de poing, Saut…)', a.name, { title: 'Renommer' });
    if (n && n.trim()) SR.store.change('Renommer l’animation', () => (a.name = n.trim()));
  }
  async function deleteChar(c) {
    const used = SR.store.project.scene.actors.filter((x) => x.char === c.id).length;
    if (await UI.confirm('Supprimer « ' + c.name + ' » et ses ' + c.anims.length + ' animations ?' + (used ? ' Il est utilisé ' + used + ' fois dans la scène.' : ''), { ok: 'Supprimer', danger: true })) {
      SR.store.change('Supprimer le perso', () => SR.lib.deleteChar(c.id));
    }
  }
  async function deleteAnim(c, a) {
    if (await UI.confirm('Supprimer l’animation « ' + a.name + ' » ?', { ok: 'Supprimer', danger: true })) SR.store.change('Supprimer l’animation', () => SR.lib.deleteAnim(c, a.id));
  }
  function newAnim(c) {
    SR.store.change('Nouvelle animation', () => {
      const a = SR.lib.newAnim(c, null, []);
      S.charId = c.id;
      S.animId = a.id;
      S.frame = 0;
    });
    UI.toast('Animation créée : ajoute des sprites depuis la liste à droite.');
  }

  /* ---------- frame strip ---------- */
  function renderStrip() {
    U.clear(strip);
    const a = curAnim();
    if (!a) return;
    a.frames.forEach((fr, i) => {
      const sp = SR.store.sprite(fr.sprite);
      const tile = el('div.ftile' + (i === S.frame ? '.on' : ''), { draggable: true, title: 'Frame ' + (i + 1) + ' — glisse pour réordonner, clic droit pour plus' }, [
        UI.spriteThumb(sp, 56, 3),
        el('span.fidx', String(i + 1)),
        fr.dur > 1 ? el('span.fdur', '×' + fr.dur) : null,
      ]);
      tile.addEventListener('click', () => {
        S.frame = i;
        T.playing = false;
        updatePlayBtn();
        renderStrip();
        renderProps();
        requestDraw();
      });
      tile.addEventListener('dragstart', (e) => {
        e.dataTransfer.setData('text/sr-frame', String(i));
        e.dataTransfer.effectAllowed = 'move';
      });
      tile.addEventListener('dragover', (e) => {
        if (e.dataTransfer.types.includes('text/sr-frame')) {
          e.preventDefault();
          tile.classList.add('drop');
        }
      });
      tile.addEventListener('dragleave', () => tile.classList.remove('drop'));
      tile.addEventListener('drop', (e) => {
        e.preventDefault();
        tile.classList.remove('drop');
        const from = Number(e.dataTransfer.getData('text/sr-frame'));
        if (!isFinite(from) || from === i) return;
        SR.store.change('Réordonner', () => {
          const [m] = a.frames.splice(from, 1);
          a.frames.splice(i, 0, m);
        });
        S.frame = i;
        T.refresh();
      });
      tile.addEventListener('contextmenu', (e) => {
        e.preventDefault();
        S.frame = i;
        UI.menu(e.clientX, e.clientY, [
          { label: 'Dupliquer', icon: 'copy', onClick: () => SR.store.change('Dupliquer frame', () => a.frames.splice(i + 1, 0, U.clone(fr))) },
          { label: 'Tenir plus longtemps (+1)', icon: 'plus', onClick: () => SR.store.change('Durée', () => (fr.dur = (fr.dur || 1) + 1)) },
          { label: 'Tenir moins longtemps (−1)', icon: 'minus', disabled: (fr.dur || 1) <= 1, onClick: () => SR.store.change('Durée', () => (fr.dur = Math.max(1, (fr.dur || 1) - 1))) },
          { sep: true },
          { label: 'Supprimer la frame', icon: 'trash', danger: true, onClick: () => SR.store.change('Supprimer frame', () => a.frames.splice(i, 1)) },
        ]);
      });
      strip.appendChild(tile);
    });
    if (!a.frames.length) strip.appendChild(el('p.hint.pad', 'Animation vide : clique sur des sprites dans « Sprites du perso » (à droite) pour les ajouter.'));
    const on = strip.querySelector('.ftile.on');
    if (on) on.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  }

  /* ---------- properties ---------- */
  function renderProps() {
    U.clear(props);
    const c = curChar();
    const a = curAnim();
    if (!c || !a) {
      props.appendChild(UI.section('Animation', [UI.hint('Choisis une animation dans la bibliothèque.')]));
      return;
    }
    const frIdx = S.frame;
    T.propsFrame = frIdx;
    const fr = a.frames[frIdx];
    if (fr) {
      const sp = SR.store.sprite(fr.sprite);
      props.appendChild(
        UI.section('Frame ' + (S.frame + 1) + ' / ' + a.frames.length, [
          el('div.grid2', [
            UI.num({ label: 'Décalage X', value: fr.dx, step: 1, onChange: (v, ph) => editFrame((f) => (f.dx = v), ph, 'Décalage', frIdx) }),
            UI.num({ label: 'Décalage Y', value: fr.dy, step: 1, onChange: (v, ph) => editFrame((f) => (f.dy = v), ph, 'Décalage', frIdx) }),
          ]),
          UI.num({ label: 'Durée', value: fr.dur || 1, min: 1, max: 60, unit: '× ' + Math.round(1000 / a.fps) + ' ms', onChange: (v, ph) => editFrame((f) => (f.dur = v), ph, 'Durée', frIdx) }),
          UI.hint('Astuce : glisse le perso dans l’aperçu ou utilise les flèches pour le recaler (Maj = 10 px).'),
          sp ? el('p.hint', 'Sprite ' + sp.w + ' × ' + sp.h + ' px') : null,
        ])
      );
    }
    const alignSel = UI.select({ value: 'auto', options: [['auto', 'Auto (superposition)'], ['feet', 'Pieds au centre'], ['center', 'Centre'], ['auto2d', 'Auto 2D (aussi en hauteur)']] });
    props.appendChild(
      UI.section('Animation', [
        UI.text({ label: 'Nom', value: a.name, onChange: (v) => v.trim() && SR.store.change('Renommer', () => (a.name = v.trim())) }),
        el('div.row.align-row', [alignSel, UI.btn('Aligner', { small: true, icon: 'wand', onClick: () => SR.store.change('Aligner', () => SR.lib.alignAnim(a, alignSel.input.value)) })]),
        el('div.btn-grid', [
          UI.btn('Inverser', { small: true, icon: 'loop', title: 'Inverse l’ordre des frames', onClick: () => SR.store.change('Inverser', () => SR.lib.reverseAnim(a)) }),
          UI.btn('Miroir', { small: true, icon: 'flip', title: 'Retourne tous les sprites de l’animation horizontalement', onClick: () => SR.store.change('Miroir', () => SR.lib.flipAnimSprites(c, a)) }),
          UI.btn('Dupliquer', { small: true, icon: 'copy', onClick: () => SR.store.change('Dupliquer anim', () => { const n = SR.lib.duplicateAnim(c, a); S.animId = n.id; }) }),
          UI.btn('Supprimer', { small: true, icon: 'trash', kind: 'danger', onClick: () => deleteAnim(c, a) }),
        ]),
      ])
    );
    // sprite tools: mirror, upside down, rotate, stretch, outline (on a copy of the sprite)
    const scopeSel = UI.select({ label: 'Appliquer à', value: T.toolScope || 'frame', options: [['frame', 'Cette frame'], ['anim', 'Toute l’animation']], onChange: (v) => (T.toolScope = v) });
    const applyTool = (label, op, o) => {
      SR.store.change(label, () => SR.lib.transformFrames(c, a, (T.toolScope || 'frame') === 'anim' ? null : [frIdx], op, o));
      T.refresh();
    };
    const tool = (label, icon, op, title) => UI.btn(label, { small: true, icon, title, onClick: () => applyTool(label, op) });
    props.appendChild(
      UI.section('Outils du sprite', [
        scopeSel,
        el('div.btn-grid', [
          tool('Miroir', 'flip', 'flipX', 'Retourne de gauche à droite (le perso regarde de l’autre côté)'),
          tool('Tête en bas', 'flipv', 'flipY', 'Retourne de haut en bas'),
          tool('Tourner 90°', 'rotr', 'rot90', 'Rotation d’un quart de tour (sens horaire)'),
          tool('Tourner -90°', 'undo', 'rot270', 'Rotation d’un quart de tour (sens inverse)'),
          tool('Tourner 180°', 'loop', 'rot180', 'Demi-tour'),
          UI.btn('Étirer…', { small: true, icon: 'stretch', title: 'Étire ou écrase le sprite (largeur / hauteur)', onClick: () => stretchDialog(applyTool) }),
          UI.btn('Contour…', { small: true, icon: 'rect', title: 'Ajoute un contour d’1 pixel autour du sprite', onClick: () => outlineDialog(applyTool) }),
        ]),
        UI.hint('Chaque outil crée une copie : le sprite d’origine reste dans « Sprites du perso ».'),
      ])
    );
    props.appendChild(
      UI.section('Perso « ' + c.name + ' »', [
        UI.check({
          label: 'Regarde vers la gauche sur la planche', value: !!c.facesLeft,
          title: 'Coche si les sprites de ce perso regardent à gauche : dans la scène il regardera à droite par défaut, comme les autres',
          onChange: (v) => SR.store.change('Orientation du perso', () => (c.facesLeft = v)),
        }),
        UI.hint('Dans la scène, « Miroir » décoché = le perso regarde à droite, quelle que soit la planche.'),
      ])
    );
    const hasRig = SR.rig.has(c);
    props.appendChild(
      UI.section('Pantin (membres)', [
        UI.hint(hasRig
          ? 'Pantin de ' + c.rig.parts.length + ' pièces, ' + c.rig.poses.length + ' pose(s) enregistrée(s). Dans la scène, choisis « ★ Pantin (membres) » pour poser ses bras et ses jambes.'
          : 'Découpe le perso en membres (tête, corps, bras, jambes…) qui tournent autour de leurs articulations : tu peux alors lui faire prendre n’importe quelle pose, sans avoir le sprite exact.'),
        UI.btn(hasRig ? 'Modifier le pantin…' : 'Créer un pantin…', { small: true, icon: 'hand', onClick: () => SR.rigUI.editor(c) }),
      ])
    );
    props.appendChild(
      UI.section('Exporter', [
        el('div.btn-grid', [
          UI.btn('GIF', { small: true, icon: 'out', title: 'GIF animé à fond transparent', onClick: () => exportGif(a) }),
          UI.btn('Pour un jeu', { small: true, icon: 'grid', title: 'Bande PNG à cases égales + JSON (Godot, Unity, GameMaker…)', onClick: () => exportStrip(a) }),
        ]),
      ])
    );
    // sprite picker: only built when asked for (a big sheet can have hundreds of sprites)
    const toggle = UI.btn(T.pickerOpen ? 'Masquer les sprites' : 'Afficher les ' + c.sprites.length + ' sprites', {
      small: true, kind: 'ghost', icon: 'grid',
      onClick: () => { T.pickerOpen = !T.pickerOpen; renderProps(); },
    });
    const kids = [toggle];
    if (T.pickerOpen) {
      const grid = el('div.spick');
      const usedHere = new Set(a.frames.map((f) => f.sprite));
      c.sprites.forEach((sp, i) => {
        const b = el('button.spick-item' + (usedHere.has(sp.id) ? '.used' : ''), { type: 'button', title: 'Ajouter le sprite #' + i + ' après la frame actuelle' }, [pickThumb(sp), el('span', String(i))]);
        b.addEventListener('click', () => {
          SR.store.change('Ajouter une frame', () => a.frames.splice(Math.min(a.frames.length, S.frame + 1), 0, { sprite: sp.id, dur: 1, dx: 0, dy: 0 }));
          S.frame = Math.min(a.frames.length - 1, S.frame + 1);
          T.refresh();
        });
        grid.appendChild(b);
      });
      kids.push(grid, UI.hint('Clique pour insérer après la frame actuelle.'));
    }
    props.appendChild(UI.section('Sprites du perso', kids, { cls: T.pickerOpen ? 'grow' : '' }));
  }
  function stretchDialog(apply) {
    const v = { sx: 120, sy: 100 };
    UI.modal({
      title: 'Étirer le sprite',
      body: [
        el('div.grid2', [
          UI.num({ label: 'Largeur', value: v.sx, min: 10, max: 800, unit: '%', onChange: (x) => (v.sx = x) }),
          UI.num({ label: 'Hauteur', value: v.sy, min: 10, max: 800, unit: '%', onChange: (x) => (v.sy = x) }),
        ]),
        UI.hint('100 % = taille d’origine. Exemple : 130 % / 80 % pour un perso écrasé à l’atterrissage.'),
      ],
      actions: [
        { label: 'Annuler', kind: 'ghost', onClick: (m) => m.close() },
        { label: 'Étirer', kind: 'primary', icon: 'stretch', onClick: (m) => { m.close(); apply('Étirer', 'stretch', { sx: v.sx / 100, sy: v.sy / 100 }); } },
      ],
    });
  }
  function outlineDialog(apply) {
    const v = { color: '#000000' };
    UI.modal({
      title: 'Contour du sprite',
      body: [UI.color({ label: 'Couleur', value: v.color, onChange: (x) => (v.color = x) })],
      actions: [
        { label: 'Annuler', kind: 'ghost', onClick: (m) => m.close() },
        { label: 'Ajouter le contour', kind: 'primary', icon: 'rect', onClick: (m) => { m.close(); apply('Contour', 'outline', { color: v.color }); } },
      ],
    });
  }
  // picker thumbnails are drawn once per sprite and reused when the panel is rebuilt
  const pickThumbs = new Map();
  function pickThumb(sp) {
    let c = pickThumbs.get(sp.id);
    if (!c || c._img !== sp.img) {
      c = UI.spriteThumb(sp, 40, 2);
      c._img = sp.img;
      pickThumbs.set(sp.id, c);
    }
    return c;
  }

  async function exportGif(a) {
    try {
      const bytes = await SR.exporter.animGif(a, { scale: 3 });
      const p = await UI.saveBytes(a.name + '.gif', bytes, 'gif');
      if (p) UI.toast('GIF enregistré.', 'ok');
    } catch (e) {
      UI.toast('Export impossible : ' + e.message, 'error');
    }
  }
  async function exportStrip(a) {
    try {
      const r = await SR.exporter.animStrip(a, { scale: 1 });
      const p = await UI.saveBytes(a.name.replace(/[^\w\- ]+/g, '_') + '_strip' + r.json.count + '.png', r.png, 'png');
      if (!p) return;
      const jp = String(p).replace(/\.png$/i, '') + '.json';
      if (window.native) await window.native.writeFile(jp, JSON.stringify(r.json, null, 2));
      else await UI.saveBytes(U.baseName(jp), new TextEncoder().encode(JSON.stringify(r.json, null, 2)), 'json');
      UI.toast('Bande PNG + JSON enregistrées (' + r.json.frameWidth + '×' + r.json.frameHeight + ' par case).', 'ok');
    } catch (e) {
      UI.toast('Export impossible : ' + e.message, 'error');
    }
  }

  /* ---------- playback & preview ---------- */
  function togglePlay() {
    T.playing = !T.playing;
    T.acc = 0;
    updatePlayBtn();
  }
  function updatePlayBtn() {
    U.clear(playBtn);
    playBtn.appendChild(SR.icon(T.playing ? 'pause' : 'play', 18));
  }
  function step(d) {
    const a = curAnim();
    if (!a || !a.frames.length) return;
    T.playing = false;
    updatePlayBtn();
    S.frame = (S.frame + d + a.frames.length) % a.frames.length;
    renderStrip();
    renderProps();
    requestDraw();
  }
  T.handleKey = function (e) {
    const a = curAnim();
    if (!a) return false;
    if (e.key === ' ') togglePlay();
    else if (e.key === ',' ) step(-1);
    else if (e.key === '.') step(1);
    else if (e.key.startsWith('Arrow') && a.frames[S.frame]) {
      const k = e.shiftKey ? 10 : 1;
      const dx = e.key === 'ArrowLeft' ? -k : e.key === 'ArrowRight' ? k : 0;
      const dy = e.key === 'ArrowUp' ? -k : e.key === 'ArrowDown' ? k : 0;
      T.playing = false;
      updatePlayBtn();
      SR.store.change('Décalage', () => {
        a.frames[S.frame].dx += dx;
        a.frames[S.frame].dy += dy;
      });
    } else if (e.key === 'Delete' && a.frames[S.frame]) SR.store.change('Supprimer frame', () => a.frames.splice(S.frame, 1));
    else return false;
    return true;
  };

  function animBounds(a) {
    let minL = -8, minT = -16, maxR = 8, maxB = 0;
    for (const fr of a.frames) {
      const s = SR.store.sprite(fr.sprite);
      if (!s) continue;
      minL = Math.min(minL, -s.px + fr.dx);
      maxR = Math.max(maxR, -s.px + fr.dx + s.w);
      minT = Math.min(minT, -s.py + fr.dy);
      maxB = Math.max(maxB, -s.py + fr.dy + s.h);
    }
    return { minL, minT, maxR, maxB };
  }
  function autoZoom() {
    const a = curAnim();
    if (!a) return 4;
    const b = animBounds(a);
    const k = Math.min((vp.w - 60) / Math.max(16, b.maxR - b.minL, 2 * Math.max(-b.minL, b.maxR)), (vp.h - 60) / Math.max(16, b.maxB - b.minT));
    return U.clamp(Math.floor(k * 0.85), 1, 8);
  }

  /* The preview only works when needed: one draw after a change, and while playing one
     check per screen refresh that draws only when the shown frame changes. */
  let rafId = 0, lastTs = 0, needDraw = true;
  function requestDraw() {
    needDraw = true;
    if (!rafId) rafId = requestAnimationFrame(tick);
  }
  T.requestDraw = requestDraw;
  function tick(ts) {
    rafId = 0;
    if (!root || !root.classList.contains('active')) {
      lastTs = 0;
      return;
    }
    const a = curAnim();
    if (a && playing && a.frames.length > 1 && !drag) {
      const dt = lastTs ? Math.min(0.1, (ts - lastTs) / 1000) : 0;
      lastTs = ts;
      if (advance(a, dt)) needDraw = true;
      rafId = requestAnimationFrame(tick);
    } else lastTs = 0;
    if (needDraw) {
      needDraw = false;
      draw();
    }
  }
  function advance(a, dt) {
    T.acc += dt;
    const fr = a.frames[S.frame] || a.frames[0];
    const d = (fr.dur || 1) / (a.fps || 12);
    if (T.acc < d) return false;
    T.acc -= d;
    if (T.acc > d) T.acc = 0;
    const before = S.frame;
    T.dir = T.dir || 1;
    if (a.loop === 'pingpong') {
      if (S.frame + T.dir >= a.frames.length || S.frame + T.dir < 0) T.dir = -T.dir;
      S.frame += T.dir;
    } else if (a.loop === 'once' && S.frame === a.frames.length - 1) {
      T.hold = (T.hold || 0) + 1;
      if (T.hold > 8) {
        S.frame = 0;
        T.hold = 0;
      }
    } else S.frame = (S.frame + 1) % a.frames.length;
    S.frame = U.clamp(S.frame, 0, a.frames.length - 1);
    if (S.frame === before) return false;
    const tiles = strip.children;
    for (let i = 0; i < tiles.length; i++) if (tiles[i].classList.contains('ftile')) tiles[i].classList.toggle('on', i === S.frame);
    return true;
  }

  let drag = null;
  function view() {
    const z = T.zoom || autoZoom();
    const a = curAnim();
    const b = a ? animBounds(a) : { minT: -32, maxB: 0 };
    const h = (b.maxB - b.minT) * z;
    const oy = Math.round(vp.h / 2 + h / 2 - b.maxB * z);
    return { z, ox: Math.round(vp.w / 2), oy: U.clamp(oy, 40, vp.h - 20), w: vp.w, h: vp.h };
  }
  function setText(node, s) {
    if (node.textContent !== s) node.textContent = s;
  }
  function draw() {
    const r = { width: vp.w, height: vp.h };
    if (!r.width || !r.height) return;
    const dpr = UI.fitCanvas(canvas, r.width, r.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.imageSmoothingEnabled = false;
    UI.checker(ctx, 0, 0, r.width, r.height, 12, '#211d3a', '#262142');
    const a = curAnim();
    setText(frameLabel, a && a.frames.length ? 'Frame ' + (S.frame + 1) + ' / ' + a.frames.length : '—');
    if (!a) return;
    const v = view();
    // ground + anchor
    ctx.fillStyle = 'rgba(255,210,63,.35)';
    ctx.fillRect(0, v.oy, r.width, 1);
    ctx.fillStyle = 'rgba(255,210,63,.6)';
    ctx.fillRect(v.ox - 6, v.oy, 13, 1);
    ctx.fillRect(v.ox, v.oy - 6, 1, 13);
    const drawFr = (fr, img, alpha) => {
      const s = SR.store.sprite(fr.sprite);
      if (!s || !img) return;
      ctx.globalAlpha = alpha;
      ctx.drawImage(img, v.ox + (-s.px + fr.dx) * v.z, v.oy + (-s.py + fr.dy) * v.z, s.w * v.z, s.h * v.z);
      ctx.globalAlpha = 1;
    };
    const n = a.frames.length;
    if (!n) return;
    if (T.onion && n > 1 && !T.playing) {
      const pv = a.frames[(S.frame - 1 + n) % n], nx = a.frames[(S.frame + 1) % n];
      const sp = SR.store.sprite(pv.sprite), sn = SR.store.sprite(nx.sprite);
      if (sp) drawFr(pv, SR.render.silhouette(sp, '#ff4f6d'), 0.35);
      if (sn) drawFr(nx, SR.render.silhouette(sn, '#4cc2ff'), 0.3);
    }
    const fr = a.frames[S.frame];
    const s = fr && SR.store.sprite(fr.sprite);
    if (s) drawFr(fr, SR.assets.getImg(s.img), 1);
  }

  function bindCanvas() {
    canvas.addEventListener('pointerdown', (e) => {
      const a = curAnim();
      if (!a || !a.frames[S.frame] || e.button !== 0) return;
      canvas.setPointerCapture(e.pointerId);
      T.playing = false;
      updatePlayBtn();
      const fr = a.frames[S.frame];
      drag = { x: e.clientX, y: e.clientY, dx: fr.dx, dy: fr.dy, z: view().z };
      SR.store.begin('Recaler la frame');
    });
    canvas.addEventListener('pointermove', (e) => {
      if (!drag) return;
      const a = curAnim();
      const fr = a && a.frames[S.frame];
      if (!fr) return;
      const nx = drag.dx + Math.round((e.clientX - drag.x) / drag.z), ny = drag.dy + Math.round((e.clientY - drag.y) / drag.z);
      if (nx !== fr.dx || ny !== fr.dy) SR.store.change('Recaler la frame', () => { fr.dx = nx; fr.dy = ny; });
    });
    const end = () => {
      if (!drag) return;
      drag = null;
      SR.store.end();
    };
    canvas.addEventListener('pointerup', end);
    canvas.addEventListener('pointercancel', end);
    canvas.addEventListener('wheel', (e) => {
      e.preventDefault();
      T.zoom = U.clamp((T.zoom || autoZoom()) + (e.deltaY < 0 ? 1 : -1), 1, 16);
      requestDraw();
    }, { passive: false });
  }

  T.onShow = function () {
    T.refresh();
    updatePlayBtn();
    requestDraw();
  };
})();
