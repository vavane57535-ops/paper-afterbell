/* SpriteRush — puppet UI ("pantin"): the puppet editor (cut body parts, place the joints) and posing
   (angle fields in the Scene inspector + turning limbs with the mouse on the stage). */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const el = U.el;
  const UI = SR.ui;
  const G = () => SR.rig;
  const store = () => SR.store;
  const RU = (SR.rigUI = { posing: true, clip: null });

  const clonePose = (p) => JSON.parse(JSON.stringify(p || { a: {}, ox: 0, oy: 0 }));

  /* ======================= posing ======================= */
  RU.keyAt = (actor, f) => actor.anims.find((k) => k.f === f && k.mode === 'rig') || null;

  // Edit the pose at frame f. Between two poses, a pose key is first created there from what is shown.
  RU.editPose = function (actor, f, label, fn, phase) {
    UI.edit(label, () => {
      let k = RU.keyAt(actor, f);
      if (!k) {
        const ak = SR.render.animKeyAt(actor, f);
        const isRig = ak && ak.mode === 'rig';
        const cur = isRig ? G().poseAt(actor, ak, f) : G().emptyPose();
        k = SR.ops.setActorRig(actor, f, clonePose(cur), isRig ? ak.e || 'smooth' : 'smooth');
      }
      k.pose = k.pose || G().emptyPose();
      k.pose.a = k.pose.a || {};
      fn(k.pose, k);
    }, phase);
  };

  // swap the angles of the front and back limbs (names ending in _av/_ar, " avant"/" arrière", " av"/" ar")
  function mirrorName(rig, part) {
    const pairs = [[/_av$/i, '_ar'], [/_ar$/i, '_av'], [/ avant$/i, ' arrière'], [/ arri[eè]re$/i, ' avant'], [/ av$/i, ' ar'], [/ ar$/i, ' av'], [/ gauche$/i, ' droite'], [/ droite$/i, ' gauche']];
    for (const [re, rep] of pairs) if (re.test(part.name)) return G().part(rig, part.name.replace(re, rep));
    return null;
  }

  RU.sceneSection = function (actor, f, c) {
    const rig = c.rig;
    const ak = SR.render.animKeyAt(actor, f);
    const pose = ak && ak.mode === 'rig' ? G().poseAt(actor, ak, f) : G().emptyPose();
    const key = RU.keyAt(actor, f);
    const kids = [];

    // saved poses
    const names = rig.poses.map((q) => [q.id, q.name]);
    let pick = names.length ? names[0][0] : '';
    const poseSel = UI.select({ label: 'Poses enregistrées', value: pick, options: names.length ? names : [['', '(aucune pour l’instant)']], onChange: (v) => (pick = v) });
    kids.push(poseSel);
    kids.push(el('div.btn-row', [
      UI.btn('Appliquer ici', {
        small: true, icon: 'key', disabled: !names.length, title: 'Le pantin prend cette pose à l’image ' + f,
        onClick: () => {
          const q = rig.poses.find((x) => x.id === pick);
          if (q) RU.editPose(actor, f, 'Appliquer la pose', (p, k) => (k.pose = clonePose(q.pose)));
        },
      }),
      UI.btn('Enregistrer…', {
        small: true, icon: 'save', title: 'Garde la pose affichée dans la bibliothèque du pantin',
        onClick: async () => {
          const n = await UI.prompt('Nom de la pose', 'Pose ' + (rig.poses.length + 1));
          if (!n) return;
          store().change('Enregistrer la pose', () => {
            const old = rig.poses.find((x) => x.name.toLowerCase() === n.toLowerCase());
            if (old) old.pose = clonePose(pose);
            else rig.poses.push({ id: U.uid('pose'), name: n, pose: clonePose(pose) });
          });
          UI.toast('Pose « ' + n + ' » enregistrée', 'ok');
        },
      }),
    ]));

    // one angle per part, parents first
    const grid = el('div.rig-angles');
    for (const p of G().order(rig)) {
      const v = (pose.a && pose.a[p.id]) || 0;
      grid.appendChild(UI.num({
        label: p.name, value: Math.round(v), step: 1, min: -720, max: 720, unit: '°', compact: true,
        title: 'Angle de « ' + p.name + ' » par rapport à la pièce qui le porte (glisse sur le nom pour régler)',
        onChange: (nv, ph) => RU.editPose(actor, f, 'Angle ' + p.name, (pp) => (pp.a[p.id] = nv), ph),
      }));
    }
    kids.push(grid);
    kids.push(el('div.grid2', [
      UI.num({ label: 'Décalage X', value: pose.ox || 0, step: 1, onChange: (v, ph) => RU.editPose(actor, f, 'Décalage du pantin', (pp) => (pp.ox = v), ph) }),
      UI.num({ label: 'Décalage Y', value: pose.oy || 0, step: 1, onChange: (v, ph) => RU.editPose(actor, f, 'Décalage du pantin', (pp) => (pp.oy = v), ph) }),
    ]));
    kids.push(UI.check({
      label: 'Pieds au sol', value: pose.plant !== false,
      title: 'Le pixel le plus bas du pantin reste sur la ligne des pieds (décoche pour un saut ou une chute)',
      onChange: (v) => RU.editPose(actor, f, 'Pieds au sol', (pp) => { if (v) delete pp.plant; else pp.plant = false; }),
    }));
    kids.push(UI.select({
      label: 'Vers la pose suivante', value: (key ? key.e : ak && ak.e) || 'smooth', options: U.easeNames,
      onChange: (v) => RU.editPose(actor, f, 'Transition de pose', (pp, k) => (k.e = v)),
    }));
    kids.push(el('div.btn-grid', [
      UI.btn('Pose de repos', { small: true, icon: 'undo', title: 'Tous les angles à 0', onClick: () => RU.editPose(actor, f, 'Pose de repos', (pp) => { pp.a = {}; pp.ox = 0; pp.oy = 0; }) }),
      UI.btn('Avant ↔ arrière', {
        small: true, icon: 'flip', title: 'Échange les membres avant et arrière (bras, jambes)',
        onClick: () => RU.editPose(actor, f, 'Échanger les membres', (pp) => {
          const a = Object.assign({}, pp.a);
          for (const p of rig.parts) {
            const q = mirrorName(rig, p);
            if (q) pp.a[p.id] = a[q.id] || 0;
          }
        }),
      }),
      UI.btn('Copier', { small: true, icon: 'copy', onClick: () => { RU.clip = { char: c.id, pose: clonePose(pose) }; UI.toast('Pose copiée', 'ok'); } }),
      UI.btn('Coller', { small: true, icon: 'pick', disabled: !(RU.clip && RU.clip.char === c.id), onClick: () => RU.clip && RU.editPose(actor, f, 'Coller la pose', (p, k) => (k.pose = clonePose(RU.clip.pose))) }),
    ]));
    kids.push(UI.check({ label: 'Poser à la souris sur la scène', value: RU.posing, onChange: (v) => (RU.posing = v) }));
    kids.push(UI.hint(key
      ? 'Clé de pose à cette image. Sur la scène, glisse un bras ou une jambe : il tourne autour de son articulation (le corps se déplace normalement). Le pantin passe en douceur d’une clé de pose à la suivante.'
      : 'Entre deux clés de pose : toucher un angle ou un membre crée une clé de pose à l’image ' + f + '.'));
    return UI.section('Pantin (membres)', kids, { extra: key ? '◆ clé ici' : '' });
  };

  /* ---------- stage: turning a limb with the mouse ---------- */
  function scaleOf(st) {
    return [st.scale * (st.sx == null ? 1 : st.sx), st.scale * (st.sy == null ? 1 : st.sy)];
  }
  // the puppet part under a world point (null if the actor is not a posed puppet there)
  RU.partUnder = function (actor, f, wx, wy) {
    const st = SR.render.actorState(actor, f);
    if (!st.composed || !st.animKey || st.animKey.mode !== 'rig' || st.rot) return null;
    const [kx, ky] = scaleOf(st);
    const sp = st.sprite;
    const lx = st.drawFlip ? sp.px - (wx - st.x) / kx : sp.px + (wx - st.x) / kx;
    let ly = sp.py + (wy - st.y) / ky;
    if (st.flipY) ly = sp.h - ly;
    const id = G().partAt(st.composed, Math.floor(lx), Math.floor(ly));
    return id ? { id, st } : null;
  };
  RU.jointWorld = function (st, id) {
    const s = st.composed.solved.get(id);
    const [kx, ky] = scaleOf(st);
    return [st.x + (st.drawFlip ? -1 : 1) * kx * s.x, st.y + ky * (s.y - st.composed.plantShift)];
  };
  // start a limb drag; returns a drag object for tab-scene, or null (then the actor moves as usual)
  RU.startDrag = function (actor, f, wx, wy, e) {
    if (!RU.posing || e.altKey) return null;
    const c = store().char(actor.char);
    if (!G().has(c)) return null;
    const hit = RU.partUnder(actor, f, wx, wy);
    if (!hit) return null;
    const part = G().part(c.rig, hit.id);
    if (!part || !part.parent) return null; // the body itself: move the actor
    const [jx, jy] = RU.jointWorld(hit.st, hit.id);
    const sgn = hit.st.drawFlip ? -1 : 1;
    const ang = (x, y) => (Math.atan2(y - jy, (x - jx) * sgn) * 180) / Math.PI;
    const pose = G().poseAt(actor, hit.st.animKey, f);
    return { kind: 'limb', actor, f, part, a0: (pose.a && pose.a[part.id]) || 0, ang0: ang(wx, wy), ang, moved: false };
  };
  RU.moveDrag = function (d, wx, wy) {
    let delta = d.ang(wx, wy) - d.ang0;
    while (delta > 180) delta -= 360;
    while (delta < -180) delta += 360;
    const v = Math.round(d.a0 + delta);
    d.moved = true;
    RU.editPose(d.actor, d.f, 'Poser ' + d.part.name, (pp) => (pp.a[d.part.id] = v), 'live');
  };
  RU.endDrag = function (d) {
    if (d.moved && store().gesture) store().end();
  };

  /* ======================= the puppet editor ======================= */
  function ensureRig(c) {
    if (!c.rig) store().change('Pantin', () => (c.rig = { parts: [], poses: [], alts: [], facesLeft: !!c.facesLeft }));
    c.rig.alts = c.rig.alts || [];
    return c.rig;
  }
  function depthOf(rig, p) {
    let d = 0, q = p;
    while (q && q.parent && d < 64) {
      q = rig.parts.find((x) => x.id === q.parent);
      d++;
    }
    return d;
  }
  function descendants(rig, id) {
    const out = new Set([id]);
    let grew = true;
    while (grew) {
      grew = false;
      for (const p of rig.parts) if (p.parent && out.has(p.parent) && !out.has(p.id)) { out.add(p.id); grew = true; }
    }
    return out;
  }

  RU.editor = function (c) {
    const rig = ensureRig(c);
    let selId = rig.parts[0] ? rig.parts[0].id : null;
    let Z = 8;
    const test = { a: {} }; // preview angles (not saved)
    const left = el('div.rig-ed-left');
    const right = el('div.rig-ed-right');
    const cv = el('canvas.rig-ed-canvas');
    const midBar = el('div.rig-ed-bar');
    const mid = el('div.rig-ed-mid', [midBar, el('div.rig-ed-canvas-wrap', cv)]);
    let geo = null; // { ox, oy } canvas placement of the composed picture

    const sel = () => rig.parts.find((p) => p.id === selId) || null;
    const change = (label, fn) => {
      store().change(label, fn);
      G().clearCaches();
    };
    const live = (label, fn, ph) => {
      UI.edit(label, fn, ph);
      G().clearCaches();
    };

    function draw() {
      const W = Math.max(320, (cv.parentNode && cv.parentNode.clientWidth) || 420), H = 420;
      cv.width = W;
      cv.height = H;
      const x = cv.getContext('2d');
      x.imageSmoothingEnabled = false;
      UI.checker(x, 0, 0, W, H, 12, '#1f1b36', '#262143');
      if (!rig.parts.length) {
        x.fillStyle = '#a7a0d0';
        x.font = '14px sans-serif';
        x.fillText('Ajoute une première pièce (le corps) avec les boutons à gauche.', 16, 28);
        return;
      }
      const cmp = G().compose(c, G().normalize(rig, test));
      const sp = cmp.sprite;
      const img = SR.assets.getImg(sp.img);
      const gx = Math.round(W / 2 - sp.px * Z), gy = Math.round(H - 40 - sp.py * Z);
      geo = { gx, gy, cmp };
      // feet line
      x.strokeStyle = 'rgba(255,210,63,.35)';
      x.beginPath();
      x.moveTo(0, H - 40 + 0.5);
      x.lineTo(W, H - 40 + 0.5);
      x.stroke();
      if (img) x.drawImage(img, gx, gy, sp.w * Z, sp.h * Z);
      // bones and joints
      const pt = (s) => [gx + (s.x + sp.px) * Z, gy + (s.y - cmp.plantShift + sp.py) * Z];
      for (const s of cmp.solved.values()) {
        const q = s.part.parent ? cmp.solved.get(s.part.parent) : null;
        if (q) {
          const [ax, ay] = pt(q), [bx, by] = pt(s);
          x.strokeStyle = s.part.id === selId ? 'rgba(255,210,63,.9)' : 'rgba(76,194,255,.55)';
          x.lineWidth = s.part.id === selId ? 2 : 1;
          x.beginPath();
          x.moveTo(ax, ay);
          x.lineTo(bx, by);
          x.stroke();
        }
      }
      for (const s of cmp.solved.values()) {
        const [px, py] = pt(s);
        const on = s.part.id === selId;
        x.fillStyle = on ? '#ffd23f' : '#4cc2ff';
        x.strokeStyle = '#0e0b1c';
        x.lineWidth = 2;
        x.beginPath();
        x.arc(px, py, on ? 6 : 4, 0, Math.PI * 2);
        x.fill();
        x.stroke();
      }
    }

    function canvasPt(e) {
      const r = cv.getBoundingClientRect();
      return [((e.clientX - r.left) / r.width) * cv.width, ((e.clientY - r.top) / r.height) * cv.height];
    }
    let drag = null;
    cv.addEventListener('pointerdown', (e) => {
      if (!geo) return;
      cv.setPointerCapture(e.pointerId);
      const [mx, my] = canvasPt(e);
      const { gx, gy, cmp } = geo;
      const sp = cmp.sprite;
      const toFeet = (X, Y) => [(X - gx) / Z - sp.px, (Y - gy) / Z - sp.py + cmp.plantShift];
      // a joint dot of the selected part: move the joint
      const p = sel();
      if (p && p.parent) {
        const s = cmp.solved.get(p.id);
        if (s) {
          const jx = gx + (s.x + sp.px) * Z, jy = gy + (s.y - cmp.plantShift + sp.py) * Z;
          if (Math.hypot(mx - jx, my - jy) < 9) {
            const q = cmp.solved.get(p.parent);
            drag = { kind: 'joint', p, q, toFeet };
            return;
          }
        }
      }
      const id = G().partAt(cmp, Math.floor((mx - gx) / Z), Math.floor((my - gy) / Z));
      if (id) {
        if (id !== selId) {
          selId = id;
          refresh();
          return;
        }
        // drag on the selected part: turn it (preview only)
        const s = cmp.solved.get(id);
        const [fx, fy] = toFeet(mx, my);
        drag = { kind: 'turn', id, s, a0: test.a[sel().name] || 0, ang0: Math.atan2(fy - s.y, fx - s.x), toFeet };
      }
    });
    cv.addEventListener('pointermove', (e) => {
      if (!drag) return;
      const [mx, my] = canvasPt(e);
      const [fx, fy] = drag.toFeet(mx, my);
      if (drag.kind === 'joint') {
        // joint position measured from the parent's joint, in the parent's own (unturned) picture
        const r = (-drag.q.ang * Math.PI) / 180;
        const dx = fx - drag.q.x, dy = fy - drag.q.y;
        const jx = Math.round((dx * Math.cos(r) - dy * Math.sin(r)) * 2) / 2;
        const jy = Math.round((dx * Math.sin(r) + dy * Math.cos(r)) * 2) / 2;
        live('Articulation', () => { drag.p.jx = jx; drag.p.jy = jy; }, 'live');
        drag.moved = true;
        draw();
        renderRight();
      } else if (drag.kind === 'turn') {
        const ang = Math.atan2(fy - drag.s.y, fx - drag.s.x);
        test.a[sel().name] = Math.round(drag.a0 + ((ang - drag.ang0) * 180) / Math.PI);
        draw();
        renderRight();
      }
    });
    const up = () => {
      if (drag && drag.kind === 'joint' && drag.moved && store().gesture) store().end();
      drag = null;
    };
    cv.addEventListener('pointerup', up);
    cv.addEventListener('pointercancel', up);

    function renderLeft() {
      left.textContent = '';
      const list = el('div.rig-parts');
      for (const p of G().order(rig)) {
        const row = el('button.rig-part' + (p.id === selId ? '.on' : ''), { type: 'button', style: { paddingLeft: 8 + depthOf(rig, p) * 12 + 'px' } }, [
          UI.spriteThumb(SR.store.sprite(p.sprite), 22, 1),
          el('span', p.name),
        ]);
        row.addEventListener('click', () => { selId = p.id; refresh(); });
        list.appendChild(row);
      }
      left.append(
        list,
        el('div.btn-col', [
          UI.btn('Découper une pièce…', { small: true, icon: 'cut', title: 'Peins les pixels d’un sprite qui forment la pièce (tête, main…)', onClick: () => addCutPart() }),
          UI.btn('Membre dessiné…', { small: true, icon: 'stretch', title: 'Un segment de bras ou de jambe dessiné aux couleurs du perso', onClick: () => addSegmentPart() }),
          UI.btn('Sprite entier…', { small: true, icon: 'image', title: 'Un sprite déjà découpé devient une pièce', onClick: () => addSpritePart() }),
        ]),
        UI.check({ label: 'Les pièces regardent à gauche', value: !!rig.facesLeft, title: 'Coche si les pièces ont été découpées dans des sprites qui regardent à gauche', onChange: (v) => change('Orientation du pantin', () => (rig.facesLeft = v)) }),
        UI.btn('Remettre le test à zéro', { small: true, kind: 'ghost', onClick: () => { test.a = {}; refresh(); } })
      );
    }

    function renderRight() {
      right.textContent = '';
      const p = sel();
      if (!p) {
        right.appendChild(UI.hint('Choisis une pièce dans la liste ou clique dessus dans l’aperçu.'));
        return;
      }
      const sp = SR.store.sprite(p.sprite);
      const parents = [['', '— aucune (pièce de base) —']].concat(rig.parts.filter((q) => !descendants(rig, p.id).has(q.id)).map((q) => [q.id, q.name]));
      right.append(
        UI.text({ label: 'Nom', value: p.name, onChange: (v) => { if (v.trim()) change('Renommer la pièce', () => (p.name = v.trim())); refresh(); } }),
        UI.select({ label: 'Accrochée à', value: p.parent || '', options: parents, onChange: (v) => { change('Pièce parente', () => (p.parent = v || null)); refresh(); } }),
        el('div.rig-pic', [
          UI.spriteThumb(sp, 64, 2),
          el('div.btn-col', [
            UI.btn('Changer l’image…', { small: true, icon: 'image', onClick: async () => { const s2 = await UI.pickSprite(c, { title: 'Image de « ' + p.name + ' »' }); if (s2) { change('Image de la pièce', () => (p.sprite = s2.id)); refresh(); } } }),
            UI.btn('Placer le pivot…', { small: true, icon: 'pick', title: 'Le point de la pièce autour duquel elle tourne (l’épaule pour un bras…)', onClick: () => pivotDialog(sp) }),
          ]),
        ]),
        el('div.grid2', [
          UI.num({ label: 'Pivot X', value: sp ? sp.px : 0, step: 0.5, onChange: (v, ph) => live('Pivot', () => (sp.px = v), ph) }),
          UI.num({ label: 'Pivot Y', value: sp ? sp.py : 0, step: 0.5, onChange: (v, ph) => live('Pivot', () => (sp.py = v), ph) }),
          UI.num({ label: 'Articulation X', value: p.jx, step: 0.5, title: 'Où se trouve l’articulation, depuis celle de la pièce parente', onChange: (v, ph) => live('Articulation', () => (p.jx = v), ph) }),
          UI.num({ label: 'Articulation Y', value: p.jy, step: 0.5, onChange: (v, ph) => live('Articulation', () => (p.jy = v), ph) }),
          UI.num({ label: 'Ordre (devant)', value: p.z, step: 1, title: 'Plus grand = dessiné devant', onChange: (v, ph) => live('Ordre des pièces', () => (p.z = v), ph) }),
          UI.num({ label: 'Angle de base', value: p.rest || 0, step: 1, unit: '°', onChange: (v, ph) => live('Angle de base', () => (p.rest = v), ph) }),
        ]),
        UI.num({ label: 'Test : tourner', value: test.a[p.name] || 0, step: 1, unit: '°', title: 'Aperçu seulement (pas enregistré)', onChange: (v) => { test.a[p.name] = v; draw(); } }),
        altBlock(p),
        el('div.btn-row', [
          UI.btn('Supprimer la pièce', {
            small: true, icon: 'trash', kind: 'danger',
            onClick: () => {
              change('Supprimer la pièce', () => {
                for (const q of rig.parts) if (q.parent === p.id) q.parent = p.parent || null;
                rig.parts = rig.parts.filter((q) => q.id !== p.id);
                rig.alts = rig.alts.filter((x) => x.part !== p.id);
              });
              selId = rig.parts[0] ? rig.parts[0].id : null;
              refresh();
            },
          }),
        ]),
        UI.hint('Dans l’aperçu : glisse le point jaune pour placer l’articulation, glisse la pièce pour la tester en rotation.')
      );
    }

    function altBlock(p) {
      const alts = rig.alts.filter((x) => x.part === p.id);
      const row = el('div.rig-alts');
      for (const x of alts) {
        const b = el('div.rig-alt', [UI.spriteThumb(SR.store.sprite(x.sprite), 32, 1), el('span', x.name)]);
        const del = UI.iconBtn('close', 'Retirer', () => { change('Retirer l’image', () => (rig.alts = rig.alts.filter((y) => y !== x))); renderRight(); }, { kind: 'ghost', small: true });
        b.appendChild(del);
        row.appendChild(b);
      }
      return el('div', [
        el('div.lab-line', 'Autres images (poing, main ouverte…)'),
        row,
        UI.btn('Ajouter une image…', {
          small: true, icon: 'plus',
          onClick: async () => {
            const s2 = await UI.pickSprite(c, { title: 'Autre image pour « ' + p.name + ' »' });
            if (!s2) return;
            const n = await UI.prompt('Nom de cette image (pour les poses)', 'image ' + (alts.length + 2));
            if (!n) return;
            change('Image alternative', () => {
              if (s2.px == null) s2.px = 0;
              rig.alts.push({ id: U.uid('alt'), name: n, part: p.id, sprite: s2.id });
            });
            renderRight();
          },
        }),
      ]);
    }

    function pivotDialog(sp) {
      if (!sp) return;
      const img = SR.assets.getImg(sp.img);
      const k = Math.max(4, Math.floor(Math.min(360 / sp.w, 300 / sp.h)));
      const c2 = U.canvas(sp.w * k + 2, sp.h * k + 2);
      const paint = () => {
        const x = c2.getContext('2d');
        x.imageSmoothingEnabled = false;
        UI.checker(x, 0, 0, c2.width, c2.height, 8, '#1f1b36', '#262143');
        if (img) x.drawImage(img, 1, 1, sp.w * k, sp.h * k);
        x.strokeStyle = '#ffd23f';
        x.lineWidth = 2;
        const px = 1 + sp.px * k, py = 1 + sp.py * k;
        x.beginPath();
        x.moveTo(px - 8, py); x.lineTo(px + 8, py); x.moveTo(px, py - 8); x.lineTo(px, py + 8);
        x.stroke();
      };
      paint();
      c2.className = 'rig-pivot-canvas';
      c2.addEventListener('pointerdown', (e) => {
        const r = c2.getBoundingClientRect();
        const lx = (((e.clientX - r.left) / r.width) * c2.width - 1) / k, ly = (((e.clientY - r.top) / r.height) * c2.height - 1) / k;
        change('Pivot', () => { sp.px = Math.round(lx * 2) / 2; sp.py = Math.round(ly * 2) / 2; });
        paint();
        refresh();
      });
      UI.modal({ title: 'Pivot de la pièce', body: [UI.hint('Clique là où la pièce s’articule (l’épaule d’un bras, le cou pour la tête…).'), c2], actions: [{ label: 'OK', kind: 'primary', onClick: (m) => m.close() }] });
    }

    function newPart(sprite, o) {
      o = o || {};
      const parent = sel();
      let name = o.name || 'pièce ' + (rig.parts.length + 1);
      while (rig.parts.some((q) => q.name === name)) name += '+';
      const id = U.uid('prt');
      const psp = parent ? SR.store.sprite(parent.sprite) : null;
      change('Ajouter une pièce', () => {
        rig.parts.push({
          id, name, sprite: sprite.id, parent: parent ? parent.id : null,
          jx: o.jx != null ? o.jx : (psp && psp.segLen) || 0, jy: o.jy != null ? o.jy : parent ? 0 : -12,
          z: rig.parts.reduce((m, q) => Math.max(m, q.z || 0), 0) + 1, rest: o.rest || 0,
        });
      });
      selId = id;
      refresh();
    }
    async function addSpritePart() {
      const sp = await UI.pickSprite(c, { title: 'Sprite qui devient une pièce' });
      if (!sp) return;
      const n = await UI.prompt('Nom de la pièce', rig.parts.length ? 'pièce ' + (rig.parts.length + 1) : 'corps');
      if (n) newPart(sp, { name: n });
    }
    async function addCutPart() {
      const r = await RU.cutDialog(c);
      if (r) newPart(r.sprite, { name: r.name });
    }
    async function addSegmentPart() {
      const r = await RU.segmentDialog(c);
      if (!r) return;
      newPart(r.sprite, { name: r.name, rest: sel() ? 90 : 0 });
    }

    function refresh() {
      renderLeft();
      renderRight();
      draw();
    }
    midBar.append(
      UI.select({ label: 'Zoom', value: String(Z), options: [['4', '4×'], ['6', '6×'], ['8', '8×'], ['10', '10×'], ['12', '12×']], onChange: (v) => { Z = Number(v); draw(); } }),
      UI.hint('Point jaune = articulation de la pièce choisie.')
    );
    const off = SR.bus.on('restore', () => { G().clearCaches(); refresh(); });
    UI.modal({
      title: 'Pantin — ' + c.name, wide: true, sticky: true,
      body: [el('div.rig-ed', [left, mid, right])],
      actions: [{ label: 'Fermer', kind: 'primary', onClick: (m) => m.close() }],
      onClose: () => { off(); G().clearCaches(); SR.bus.emit('ui:refresh'); },
    }).el.classList.add('rig-modal');
    setTimeout(refresh, 0);
  };

  /* ---------- cutting a part out of a sprite ---------- */
  RU.cutDialog = async function (c) {
    const src = await UI.pickSprite(c, { title: 'Sprite où découper la pièce', hint: 'Choisis un sprite où la pièce (tête, main, chaussure…) se voit bien.' });
    if (!src) return null;
    const img = SR.assets.getImg(src.img);
    const W = src.w, H = src.h;
    const base = U.canvas(W, H);
    const bx = base.getContext('2d', { willReadFrequently: true });
    bx.drawImage(img, 0, 0);
    const pix = bx.getImageData(0, 0, W, H);
    const mask = new Uint8Array(W * H);
    const k = Math.max(4, Math.floor(Math.min(520 / W, 420 / H)));
    const cv = U.canvas(W * k, H * k);
    cv.className = 'rig-cut-canvas';
    let tool = 'brush', size = 1, color = '#ffffff';
    const at = (x, y) => (y * W + x) * 4;
    function paint() {
      const x = cv.getContext('2d');
      x.imageSmoothingEnabled = false;
      UI.checker(x, 0, 0, cv.width, cv.height, 8, '#1f1b36', '#262143');
      bx.putImageData(pix, 0, 0);
      x.globalAlpha = 0.28;
      x.drawImage(base, 0, 0, W * k, H * k);
      x.globalAlpha = 1;
      // selected pixels at full strength, with a yellow edge
      for (let y = 0; y < H; y++)
        for (let xx = 0; xx < W; xx++) {
          if (!mask[y * W + xx]) continue;
          const i = at(xx, y);
          if (pix.data[i + 3] === 0) continue;
          x.fillStyle = 'rgba(' + pix.data[i] + ',' + pix.data[i + 1] + ',' + pix.data[i + 2] + ',1)';
          x.fillRect(xx * k, y * k, k, k);
        }
      x.strokeStyle = '#ffd23f';
      x.lineWidth = 1;
      for (let y = 0; y < H; y++)
        for (let xx = 0; xx < W; xx++) {
          if (!mask[y * W + xx]) continue;
          const edge = (dx, dy) => { const X = xx + dx, Y = y + dy; return X < 0 || Y < 0 || X >= W || Y >= H || !mask[Y * W + X]; };
          x.beginPath();
          if (edge(0, -1)) { x.moveTo(xx * k, y * k + 0.5); x.lineTo(xx * k + k, y * k + 0.5); }
          if (edge(0, 1)) { x.moveTo(xx * k, y * k + k - 0.5); x.lineTo(xx * k + k, y * k + k - 0.5); }
          if (edge(-1, 0)) { x.moveTo(xx * k + 0.5, y * k); x.lineTo(xx * k + 0.5, y * k + k); }
          if (edge(1, 0)) { x.moveTo(xx * k + k - 0.5, y * k); x.lineTo(xx * k + k - 0.5, y * k + k); }
          x.stroke();
        }
    }
    function cell(e) {
      const r = cv.getBoundingClientRect();
      return [Math.floor((((e.clientX - r.left) / r.width) * cv.width) / k), Math.floor((((e.clientY - r.top) / r.height) * cv.height) / k)];
    }
    function applyAt(x0, y0, erase) {
      const t = erase ? 'erase' : tool;
      if (t === 'wand') {
        // every touching pixel of a close colour
        const i0 = at(x0, y0);
        if (pix.data[i0 + 3] === 0) return;
        const ref = [pix.data[i0], pix.data[i0 + 1], pix.data[i0 + 2]];
        const stack = [[x0, y0]], seen = new Uint8Array(W * H);
        while (stack.length) {
          const [x, y] = stack.pop();
          if (x < 0 || y < 0 || x >= W || y >= H || seen[y * W + x]) continue;
          seen[y * W + x] = 1;
          const i = at(x, y);
          if (pix.data[i + 3] === 0) continue;
          if (Math.abs(pix.data[i] - ref[0]) + Math.abs(pix.data[i + 1] - ref[1]) + Math.abs(pix.data[i + 2] - ref[2]) > 60) continue;
          mask[y * W + x] = 1;
          stack.push([x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]);
        }
        return;
      }
      if (t === 'picker') {
        const i = at(x0, y0);
        if (pix.data[i + 3]) color = '#' + [0, 1, 2].map((j) => pix.data[i + j].toString(16).padStart(2, '0')).join('');
        colorField.set(color);
        return;
      }
      const r0 = Math.floor((size - 1) / 2);
      for (let y = y0 - r0; y < y0 - r0 + size; y++)
        for (let x = x0 - r0; x < x0 - r0 + size; x++) {
          if (x < 0 || y < 0 || x >= W || y >= H) continue;
          if (t === 'brush') mask[y * W + x] = 1;
          else if (t === 'erase') mask[y * W + x] = 0;
          else if (t === 'pencil') {
            const i = at(x, y);
            pix.data[i] = parseInt(color.slice(1, 3), 16);
            pix.data[i + 1] = parseInt(color.slice(3, 5), 16);
            pix.data[i + 2] = parseInt(color.slice(5, 7), 16);
            pix.data[i + 3] = 255;
            mask[y * W + x] = 1;
          } else if (t === 'rubber') {
            pix.data[at(x, y) + 3] = 0;
            mask[y * W + x] = 0;
          }
        }
    }
    let down = false, erase = false;
    cv.addEventListener('contextmenu', (e) => e.preventDefault());
    cv.addEventListener('pointerdown', (e) => {
      cv.setPointerCapture(e.pointerId);
      down = true;
      erase = e.button === 2;
      const [x, y] = cell(e);
      applyAt(x, y, erase);
      paint();
    });
    cv.addEventListener('pointermove', (e) => {
      if (!down || tool === 'wand' || tool === 'picker') return;
      const [x, y] = cell(e);
      applyAt(x, y, erase);
      paint();
    });
    cv.addEventListener('pointerup', () => (down = false));
    const tools = [['brush', 'Pinceau (garde)'], ['erase', 'Gomme (enlève)'], ['wand', 'Baguette (zone de même couleur)'], ['pencil', 'Crayon (dessine)'], ['rubber', 'Efface le pixel'], ['picker', 'Pipette']];
    const toolSel = UI.select({ label: 'Outil', value: tool, options: tools, onChange: (v) => (tool = v) });
    const sizeSel = UI.select({ label: 'Taille', value: '1', options: [['1', '1 px'], ['2', '2 px'], ['3', '3 px'], ['5', '5 px']], onChange: (v) => (size = Number(v)) });
    const colorField = UI.color({ label: 'Couleur du crayon', value: color, onChange: (v) => (color = v) });
    const nameField = UI.text({ label: 'Nom de la pièce', value: 'pièce' });
    paint();
    return new Promise((resolve) => {
      let done = false;
      UI.modal({
        title: 'Découper une pièce', wide: true, sticky: true,
        body: [
          UI.hint('Peins les pixels qui forment la pièce (clic droit = gomme). Le crayon complète ce qui était caché derrière un autre membre.'),
          el('div.rig-cut-tools', [toolSel, sizeSel, colorField, nameField]),
          el('div.btn-row', [
            UI.btn('Tout', { small: true, onClick: () => { for (let i = 0; i < W * H; i++) mask[i] = pix.data[i * 4 + 3] ? 1 : 0; paint(); } }),
            UI.btn('Rien', { small: true, onClick: () => { mask.fill(0); paint(); } }),
            UI.btn('Inverser', { small: true, onClick: () => { for (let i = 0; i < W * H; i++) mask[i] = pix.data[i * 4 + 3] && !mask[i] ? 1 : 0; paint(); } }),
          ]),
          el('div.rig-cut-wrap', cv),
        ],
        actions: [
          { label: 'Annuler', kind: 'ghost', onClick: (m) => m.close() },
          {
            label: 'Créer la pièce', kind: 'primary', icon: 'cut',
            onClick: (m) => {
              let x0 = W, y0 = H, x1 = -1, y1 = -1;
              for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (mask[y * W + x] && pix.data[at(x, y) + 3]) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
              if (x1 < 0) return UI.toast('Peins d’abord les pixels de la pièce', 'warn');
              const w = x1 - x0 + 1, h = y1 - y0 + 1;
              const out = U.canvas(w, h);
              const ox = out.getContext('2d');
              const d = ox.createImageData(w, h);
              for (let y = 0; y < h; y++)
                for (let x = 0; x < w; x++) {
                  if (!mask[(y + y0) * W + x + x0]) continue;
                  const i = at(x + x0, y + y0), j = (y * w + x) * 4;
                  for (let q = 0; q < 4; q++) d.data[j + q] = pix.data[i + q];
                }
              ox.putImageData(d, 0, 0);
              const sp = store().change('Découper une pièce', () => SR.lib.addSprite(c, out, w / 2, h / 2));
              done = true;
              m.close();
              resolve({ sprite: sp, name: nameField.input.value.trim() || 'pièce' });
            },
          },
        ],
        onClose: () => { if (!done) resolve(null); },
      });
    });
  };

  /* ---------- a drawn limb segment ---------- */
  RU.segment = function (len, cols, cap) {
    cap = cap == null ? 1 : cap;
    const T = cols.length, W = len + 2 * cap;
    const cv = U.canvas(W, T);
    const x = cv.getContext('2d');
    cols.forEach((col, y) => {
      x.fillStyle = col;
      x.fillRect(0, y, W, 1);
    });
    if (T >= 3) {
      // rounded ends, closed with the edge colours
      x.clearRect(0, 0, 1, 1); x.clearRect(W - 1, 0, 1, 1); x.clearRect(0, T - 1, 1, 1); x.clearRect(W - 1, T - 1, 1, 1);
      for (let y = 1; y < T - 1; y++) {
        x.fillStyle = y > T / 2 ? cols[T - 1] : cols[0];
        x.fillRect(0, y, 1, 1);
        x.fillRect(W - 1, y, 1, 1);
      }
    }
    return { canvas: cv, px: cap, py: T / 2 };
  };
  RU.segmentDialog = function (c) {
    let len = 5;
    const cols = ['#202020', '#f0c090', '#c08060'];
    const prev = U.canvas(10, 10);
    prev.className = 'rig-seg-prev';
    const redraw = () => {
      const s = RU.segment(len, cols);
      const k = 12;
      prev.width = s.canvas.width * k + 8;
      prev.height = s.canvas.height * k + 8;
      const x = prev.getContext('2d');
      x.imageSmoothingEnabled = false;
      UI.checker(x, 0, 0, prev.width, prev.height, 8, '#1f1b36', '#262143');
      x.drawImage(s.canvas, 4, 4, s.canvas.width * k, s.canvas.height * k);
    };
    const colorRow = el('div.grid2');
    const rebuildColors = () => {
      colorRow.textContent = '';
      cols.forEach((v, i) => colorRow.appendChild(UI.color({ label: i === 0 ? 'Bord (haut)' : i === cols.length - 1 ? 'Bord (bas)' : 'Milieu ' + i, value: v, onChange: (nv) => { cols[i] = nv; redraw(); } })));
    };
    rebuildColors();
    redraw();
    const nameField = UI.text({ label: 'Nom de la pièce', value: 'bras' });
    return new Promise((resolve) => {
      let done = false;
      UI.modal({
        title: 'Membre dessiné', sticky: true,
        body: [
          UI.hint('Un segment droit (bras, avant-bras, cuisse, jambe) dessiné pixel par pixel : il tourne proprement autour de ses articulations. Ses couleurs vont du bord haut au bord bas.'),
          UI.num({ label: 'Longueur (articulation à articulation)', value: len, min: 1, max: 60, step: 1, unit: 'px', onChange: (v) => { len = v; redraw(); } }),
          UI.select({ label: 'Épaisseur', value: String(cols.length), options: [['2', '2 px'], ['3', '3 px'], ['4', '4 px'], ['5', '5 px']], onChange: (v) => {
            const n = Number(v);
            while (cols.length < n) cols.splice(cols.length - 1, 0, cols[Math.max(1, cols.length - 2)] || '#c08060');
            while (cols.length > n) cols.splice(cols.length - 2, 1);
            rebuildColors();
            redraw();
          } }),
          colorRow,
          nameField,
          prev,
        ],
        actions: [
          { label: 'Annuler', kind: 'ghost', onClick: (m) => m.close() },
          {
            label: 'Créer', kind: 'primary', icon: 'plus',
            onClick: (m) => {
              const s = RU.segment(len, cols);
              const sp = store().change('Membre dessiné', () => SR.lib.addSprite(c, s.canvas, s.px, s.py));
              sp.segLen = len;
              done = true;
              m.close();
              resolve({ sprite: sp, name: nameField.input.value.trim() || 'membre', len });
            },
          },
        ],
        onClose: () => { if (!done) resolve(null); },
      });
    });
  };
})();
