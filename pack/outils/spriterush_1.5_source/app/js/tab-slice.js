/* SpriteRush — tab 1: drop a sprite sheet, everything is sliced and grouped automatically. */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const UI = SR.ui;
  const el = U.el;

  const GROUP_COLORS = ['#ffd23f', '#4cc2ff', '#ff4f6d', '#5be38a', '#c25bff', '#ff9a3c', '#8ff0ff', '#ff8ad8'];
  const T = (SR.tabSlice = {
    sheet: null, // canvas
    sheetSrc: null,
    name: '',
    imgData: null,
    an: null,
    opts: Object.assign({}, SR.slicer.defaults, { autoAlign: true }),
    userBg: null, // null = auto, else array of ints
    sel: new Set(),
    activeGroup: -1,
    tool: 'select',
    view: { z: 1, px: 0, py: 0 },
    showOriginal: false,
    showIgnored: true,
    targetChar: '',
    preview: null,
  });

  let root, canvas, ctx, viewport, groupsBox, sideLeft, nameField, targetSel, infoLine, emptyState, bgSwatches, ignoredInfo, optBoxRef;
  let vsize = { w: 0, h: 0 }, stageBg = '#16132a';

  T.mount = function (host) {
    root = host;
    U.clear(root);
    root.classList.add('layout-3');

    // ----- left -----
    sideLeft = el('aside.side.left');
    bgSwatches = el('div.swatches');
    const optBox = el('div');
    optBoxRef = optBox;
    sideLeft.append(
      UI.section('Planche', [
        el('div.btn-col', [
          UI.btn('Choisir une planche…', { icon: 'folder', kind: 'primary', onClick: pickSheet }),
          UI.btn('Essayer avec un exemple', { icon: 'wand', kind: 'ghost', onClick: loadExample }),
        ]),
        (infoLine = el('p.hint', 'PNG, GIF (même animé), BMP, JPG. Tu peux aussi glisser le fichier ou le coller (Ctrl+V).')),
      ]),
      UI.section('Fond à retirer', [
        bgSwatches,
        el('div.btn-row', [
          UI.btn('Pipette', { icon: 'pick', small: true, title: 'Clique sur une couleur de la planche pour la retirer aussi (I)', onClick: () => setTool('pick') }),
          UI.btn('Auto', { icon: 'wand', small: true, title: 'Revenir à la détection automatique', onClick: () => { T.userBg = null; reanalyze(); } }),
        ]),
        UI.num({ label: 'Tolérance', value: T.opts.tolerance == null ? 0 : T.opts.tolerance, min: 0, max: 120, title: '0 = couleur exacte (pixel art). Augmente pour les JPG.', onChange: (v, ph) => { T.opts.tolerance = v; if (ph === 'end') reanalyze(); } }),
      ]),
      UI.section('Détection', [optBox]),
    );
    buildOptions(optBox);

    // ----- center -----
    const center = el('div.center');
    const tb = el('div.toolbar');
    const toolBtn = (id, icon, title) => {
      const b = UI.iconBtn(icon, title, () => setTool(id));
      b.dataset.tool = id;
      return b;
    };
    tb.append(
      el('div.tgroup', [toolBtn('select', 'cursor', 'Sélection (V) — clique ou encadre des sprites'), toolBtn('rect', 'rect', 'Rectangle (R) — dessine un sprite à la main'), toolBtn('pick', 'pick', 'Pipette fond (I)')]),
      el('div.tsep'),
      el('div.tgroup', [
        UI.btn('Fusionner', { icon: 'merge', small: true, title: 'Fusionner la sélection en un seul sprite (M)', onClick: mergeSel }),
        UI.btn('Nouvelle anim', { icon: 'film', small: true, title: 'Créer une animation avec la sélection (G)', onClick: groupSel }),
        UI.btn('Supprimer', { icon: 'trash', small: true, title: 'Retirer la sélection (Suppr)', onClick: deleteSel }),
      ]),
      el('div.tsep'),
      el('div.tgroup', [
        UI.btn('Couper ici', { icon: 'cut', small: true, title: 'Commencer une nouvelle animation à l’image sélectionnée (C)', onClick: splitSel }),
        UI.btn('Joindre', { icon: 'join', small: true, title: 'Recoller l’animation sélectionnée à celle d’avant, ou joindre les animations sélectionnées (J)', onClick: joinSel }),
      ]),
      el('div.tspacer'),
      el('div.tgroup', [
        UI.check({ label: 'Original', value: T.showOriginal, title: 'Voir la planche avec son fond', onChange: (v) => { T.showOriginal = v; draw(); } }),
        UI.iconBtn('minus', 'Dézoomer', () => zoomBy(1 / 1.25)),
        UI.iconBtn('plus', 'Zoomer', () => zoomBy(1.25)),
        UI.iconBtn('expand', 'Ajuster', () => { fit(); draw(); }),
      ])
    );
    viewport = el('div.viewport.sheet-view');
    canvas = el('canvas');
    viewport.appendChild(canvas);
    emptyState = el('div.empty-drop', [
      el('div.drop-art', SR.icon('cut', 54)),
      el('h2', 'Glisse une planche de sprites ici'),
      el('p', 'La découpe se fait toute seule : fond retiré, sprites détectés, rangés en animations.'),
      el('div.btn-row.center', [UI.btn('Choisir une planche…', { icon: 'folder', kind: 'primary', onClick: pickSheet }), UI.btn('Essayer avec un exemple', { icon: 'wand', kind: 'ghost', onClick: loadExample })]),
      el('p.hint', ['Envie de voir le résultat d’abord ? ', el('a.link', { href: '#', onclick: (e) => { e.preventDefault(); SR.app.openDemo(); } }, 'Ouvre le projet d’exemple'), ' (un combat déjà animé).']),
    ]);
    viewport.appendChild(emptyState);
    center.append(tb, viewport);

    // ----- right -----
    const right = el('aside.side.right');
    nameField = UI.text({ label: 'Nom du perso', value: '', placeholder: 'ex. Kaze', onChange: (v) => (T.name = v) });
    targetSel = UI.select({ label: 'Ajouter à', value: '', options: [['', 'Un nouveau perso']], onChange: (v) => (T.targetChar = v) });
    groupsBox = el('div.groups');
    ignoredInfo = el('div.ignored-info');
    right.append(
      UI.section('Perso', [nameField, targetSel]),
      UI.section('Animations détectées', [groupsBox, ignoredInfo], { cls: 'grow' }),
      el('div.side-foot', [
        UI.check({ label: 'Aligner les frames automatiquement', value: T.opts.autoAlign, title: 'Les frames sont recalées pour que le perso ne tremble pas', onChange: (v) => (T.opts.autoAlign = v) }),
        UI.btn('Ajouter à la bibliothèque', { icon: 'check', kind: 'primary.big', id: 'btn-import', onClick: importToLibrary }),
      ])
    );

    root.append(sideLeft, center, right);
    ctx = canvas.getContext('2d');
    bindCanvas();
    vsize = UI.watchSize(viewport, () => scheduleDraw());
    stageBg = getComputedStyle(document.body).getPropertyValue('--stage').trim() || '#16132a';
    setTool('select');
    renderGroups();
    renderBg();
    SR.bus.on('change', refreshTargets);
    SR.bus.on('load', refreshTargets);
    refreshTargets();
    startPreviewLoop();
  };

  function refreshTargets() {
    const s = targetSel.input;
    const v = s.value;
    U.clear(s);
    s.appendChild(el('option', { value: '', text: 'Un nouveau perso' }));
    for (const c of SR.store.project.chars) s.appendChild(el('option', { value: c.id, text: 'Le perso « ' + c.name + ' »' }));
    s.value = SR.store.project.chars.some((c) => c.id === v) ? v : '';
    T.targetChar = s.value;
  }

  function buildOptions(box) {
    U.clear(box);
    const o = T.opts;
    const re = () => reanalyze();
    box.append(
      UI.select({ label: 'Méthode', value: o.mode, options: [['auto', 'Automatique (recommandé)'], ['grid', 'Grille régulière']], onChange: (v) => { o.mode = v; if (v === 'grid' && !o.grid) o.grid = guessGrid(); buildOptions(box); re(); } })
    );
    if (o.mode === 'grid') {
      const g = o.grid || (o.grid = { cw: 32, ch: 32, ox: 0, oy: 0, gx: 0, gy: 0 });
      const n = (label, k, min) => UI.num({ label, value: g[k], min: min || 0, max: 4096, onChange: (v, ph) => { g[k] = v; if (ph === 'end') re(); } });
      box.append(el('div.grid2', [n('Largeur', 'cw', 1), n('Hauteur', 'ch', 1), n('Décalage X', 'ox'), n('Décalage Y', 'oy'), n('Espace X', 'gx'), n('Espace Y', 'gy')]));
      box.append(UI.hint('Chaque ligne de la grille devient une animation. L’alignement des cases est conservé.'));
    } else {
      box.append(
        UI.select({ label: 'Séparer les animations', value: o.animSplit || 'auto', title: 'Une ligne de la planche contient souvent plusieurs animations : règle à quel point elles sont séparées', options: [['row', 'Une par ligne'], ['less', 'Moins'], ['auto', 'Normal (recommandé)'], ['more', 'Plus'], ['max', 'Beaucoup plus']], onChange: (v) => { o.animSplit = v; regroup(); } }),
        UI.num({ label: 'Fusion (px)', value: o.gap, min: 0, max: 12, title: 'Les morceaux séparés de moins de X pixels sont collés au même sprite', onChange: (v, ph) => { o.gap = v; if (ph === 'end') re(); } }),
        UI.num({ label: 'Taille mini', value: o.minArea, min: 0, max: 5000, title: 'Ignore les éléments de moins de X pixels (poussières)', onChange: (v, ph) => { o.minArea = v; if (ph === 'end') re(); } }),
        UI.check({ label: 'Ignorer le texte de la planche', value: o.ignoreText, onChange: (v) => { o.ignoreText = v; re(); } }),
        UI.check({ label: 'Retirer les cadres / zones de couleur', value: o.autoPanels, onChange: (v) => { o.autoPanels = v; re(); } })
      );
    }
  }

  function guessGrid() {
    if (T.an && T.an.sprites.length) {
      const w = Math.max(...T.an.sprites.map((s) => s.w)), h = Math.max(...T.an.sprites.map((s) => s.h));
      return { cw: w + 2, ch: h + 2, ox: 0, oy: 0, gx: 0, gy: 0 };
    }
    return { cw: 32, ch: 32, ox: 0, oy: 0, gx: 0, gy: 0 };
  }

  /* ---------- loading ---------- */
  async function pickSheet() {
    const files = await UI.pickFiles('image', false);
    if (files && files[0]) await T.loadBytes(files[0].bytes, files[0].name);
  }
  async function loadExample() {
    try {
      const bytes = await SR.host.readAsset('assets/demo/kaze_sheet.png');
      await T.loadBytes(bytes, 'kaze_sheet.png');
      nameField.set('Kaze');
      T.name = 'Kaze';
    } catch (e) {
      UI.toast('Exemple introuvable : ' + e.message, 'error');
    }
  }
  T.loadBytes = async function (bytes, name) {
    try {
      if (/\.gif$/i.test(name)) {
        const g = await SR.lib.gifSheet(bytes);
        if (g) {
          T.loadCanvas(g.canvas, name, null, g);
          UI.toast('GIF animé : ' + g.ms.length + ' images réunies en une animation (' + g.fps + ' img/s).', 'ok', 4000);
          return;
        }
      }
      const canvas = await U.bytesToCanvas(bytes, U.mimeFromName(name));
      const src = /\.png$/i.test(name) ? U.bytesToDataUrl(bytes, 'image/png') : null;
      T.loadCanvas(canvas, name, src);
    } catch (e) {
      UI.toast('Impossible de lire cette image : ' + e.message, 'error');
    }
  };
  T.loadCanvas = function (canvas, name, src, gif) {
    T.gif = gif || null;
    T.sheet = canvas;
    T.sheetSeq = (T.sheetSeq || 0) + 1;
    T.sheetSrc = src;
    T.imgData = canvas.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, canvas.width, canvas.height);
    T.userBg = null;
    T.opts.tolerance = null;
    T.opts.grid = null;
    if (T.opts.mode === 'grid') T.opts.mode = 'auto';
    if (T.gif) {
      T.opts.mode = 'grid';
      T.opts.grid = { cw: T.gif.fw, ch: T.gif.fh, ox: 0, oy: 0, gx: T.gif.gap, gy: T.gif.gap };
    }
    buildOptions(optBoxRef);
    const base = U.stripExt(U.baseName(name || 'planche')).replace(/[_-]+/g, ' ').replace(/\b(sheet|sprites?|planche)\b/gi, '').trim();
    T.name = base ? base.charAt(0).toUpperCase() + base.slice(1) : '';
    nameField.set(T.name);
    infoLine.textContent = U.baseName(name || '') + ' — ' + canvas.width + ' × ' + canvas.height + ' px';
    emptyState.style.display = 'none';
    SR.bus.emit('ui:tab', 'slice');
    reanalyze(true);
  };

  /* ---------- analysis: runs in a background worker, so the window never freezes on big sheets ---------- */
  let anTimer = null, anTurn = 0, anReq = 0, workerSheet = -1;
  let worker = null; // null = not started yet, false = unavailable (analysis then runs here)
  const pending = new Map();
  const WORKER_TAIL =
    '\n;(function () { var sheets = {};' +
    ' self.onmessage = function (e) { var m = e.data;' +
    '  if (m.type === "sheet") { sheets = {}; sheets[m.id] = m.img; return; }' +
    '  try { var an = self.SR.slicer.analyze(sheets[m.sheet], m.opts);' +
    '   var tr = [an.fg.buffer, an.lab.buffer, an.erase.buffer]; if (an.plab) tr.push(an.plab.buffer);' +
    '   self.postMessage({ req: m.req, an: an }, tr); }' +
    '  catch (err) { self.postMessage({ req: m.req, error: String((err && err.message) || err) }); } }; })();';
  async function getWorker() {
    if (worker !== null) return worker || null;
    try {
      const code = new TextDecoder().decode(await SR.host.readAsset('js/slicer.js'));
      const w = new Worker(URL.createObjectURL(new Blob([code + WORKER_TAIL], { type: 'text/javascript' })));
      w.onmessage = (e) => {
        const done = pending.get(e.data.req);
        if (done) {
          pending.delete(e.data.req);
          done(e.data);
        }
      };
      w.onerror = (e) => {
        console.warn('slicer worker', e.message);
        worker = false; // fall back to analysing in the page
        for (const [req, done] of pending) done({ req, retry: true });
        pending.clear();
      };
      worker = w;
    } catch (e) {
      console.warn('slicer worker unavailable', e);
      worker = false;
    }
    return worker || null;
  }
  async function analyzeAsync(o) {
    const w = await getWorker();
    if (!w) return SR.slicer.analyze(T.imgData, o);
    if (workerSheet !== T.sheetSeq) {
      const img = { data: new Uint8ClampedArray(T.imgData.data), width: T.imgData.width, height: T.imgData.height };
      w.postMessage({ type: 'sheet', id: T.sheetSeq, img }, [img.data.buffer]);
      workerSheet = T.sheetSeq;
    }
    const req = ++anReq;
    const res = await new Promise((resolve) => {
      pending.set(req, resolve);
      w.postMessage({ type: 'analyze', req, sheet: T.sheetSeq, opts: o });
    });
    if (res.retry) return SR.slicer.analyze(T.imgData, o);
    if (res.error) throw new Error(res.error);
    return res.an;
  }
  function reanalyze(refit) {
    if (!T.sheet) return;
    clearTimeout(anTimer);
    UI.status('Découpe en cours…');
    const turn = ++anTurn;
    T.analyzing = true;
    anTimer = setTimeout(async () => {
      const t0 = performance.now();
      const o = Object.assign({}, T.opts);
      if (T.userBg) o.bgColors = T.userBg;
      if (o.mode !== 'grid') o.previewAlign = true;
      let an;
      try {
        an = await analyzeAsync(o);
      } catch (e) {
        if (turn !== anTurn) return;
        T.analyzing = false;
        console.error(e);
        UI.status('');
        UI.toast('Erreur de découpe : ' + e.message, 'error');
        return;
      }
      if (turn !== anTurn) return; // a newer analysis has started meanwhile
      T.analyzing = false;
      T.an = an;
      if (T.opts.tolerance == null) {
        // show the auto tolerance in the field
        const f = sideLeft.querySelector('.field.num input');
        if (f) f.value = T.an.tol;
      }
      if (T.gif && T.opts.mode === 'grid') SR.lib.gifGroups(T.an, T.gif);
      T.sel.clear();
      T.activeGroup = -1;
      buildPreview();
      if (refit) fit();
      renderGroups();
      renderBg();
      draw();
      UI.status(T.an.sprites.length + ' sprites trouvés, ' + T.an.groups.length + ' animations — ' + Math.round(performance.now() - t0) + ' ms');
    }, 30);
  }
  // Only the grouping changed (the "Séparer les animations" setting): no need to detect again.
  function regroup() {
    if (!T.an || T.opts.mode === 'grid') return reanalyze();
    if (T.analyzing) return reanalyze();
    T.an.groups = SR.slicer.group(T.an.sprites, T.an.panels || [], T.opts);
    T.sel.clear();
    T.activeGroup = -1;
    renderGroups();
    draw();
    UI.status(T.an.groups.length + ' animations');
  }
  function buildPreview() {
    const { W, H, fg } = T.an;
    const c = U.canvas(W, H);
    const x = c.getContext('2d');
    const im = x.createImageData(W, H);
    const s = T.imgData.data, d = im.data;
    // ignored elements (text, specks) are shown faded so it is obvious they won't be imported
    const faded = new Set();
    for (const ig of T.an.ignored) for (const L of ig.labels || []) faded.add(L);
    const lab = T.an.lab;
    for (let p = 0, i = 0; p < W * H; p++, i += 4) {
      if (!fg[p]) continue;
      d[i] = s[i];
      d[i + 1] = s[i + 1];
      d[i + 2] = s[i + 2];
      d[i + 3] = faded.size && faded.has(lab[p]) ? 70 : s[i + 3];
    }
    x.putImageData(im, 0, 0);
    T.preview = c;
    for (const sp of T.an.sprites) delete sp._canvas;
  }
  function spriteCanvas(sp) {
    if (sp._canvas) return sp._canvas;
    const raw = SR.slicer.extractData(T.imgData, T.an, sp);
    const c = U.canvas(raw.width, raw.height);
    c.getContext('2d').putImageData(new ImageData(raw.data, raw.width, raw.height), 0, 0);
    sp._canvas = c;
    return c;
  }
  // id -> sprite, rebuilt when the sprite list changes
  function spriteMap() {
    const an = T.an;
    if (!an._map || an._mapArr !== an.sprites || an._mapN !== an.sprites.length) {
      an._map = new Map(an.sprites.map((s) => [s.id, s]));
      an._mapArr = an.sprites;
      an._mapN = an.sprites.length;
    }
    return an._map;
  }
  function spriteById(id) {
    return T.an ? spriteMap().get(id) || null : null;
  }
  function groupOf(id) {
    return T.an ? T.an.groups.findIndex((g) => g.ids.includes(id)) : -1;
  }

  /* ---------- background swatches ---------- */
  function renderBg() {
    U.clear(bgSwatches);
    if (!T.an) {
      bgSwatches.appendChild(el('p.hint', 'Détecté automatiquement.'));
      return;
    }
    if (T.an.transparent) bgSwatches.appendChild(el('span.swatch.transp', { title: 'Transparence' }));
    T.an.bg.forEach((c, i) => {
      const hex = U.intToHex(c);
      const sw = el('button.swatch', { type: 'button', title: hex + ' — clique pour ne plus retirer cette couleur', style: { background: hex } });
      sw.addEventListener('click', () => {
        const list = T.an.bg.slice();
        list.splice(i, 1);
        T.userBg = list;
        T.opts.autoPanels = false;
        buildOptions(optBoxRef);
        reanalyze();
      });
      bgSwatches.appendChild(sw);
    });
    if (!T.an.bg.length && !T.an.transparent) bgSwatches.appendChild(el('p.hint', 'Aucun fond détecté — utilise la pipette.'));
  }

  /* ---------- groups panel ---------- */
  let groupRows = [];
  // previews are only animated while their row is on screen
  const previewSeen = typeof IntersectionObserver !== 'undefined' ? new IntersectionObserver((list) => { for (const en of list) en.target._vis = en.isIntersecting; }) : null;
  // automatic names follow the list order after a cut or a join; names typed by the user stay
  function renumber() {
    T.an.groups.forEach((g, i) => {
      if (!g.name || /^Anim \d+$/.test(g.name)) g.name = 'Anim ' + (i + 1);
    });
  }
  function setActiveGroup(gi, scroll) {
    T.activeGroup = gi;
    groupRows.forEach((r, i) => r.classList.toggle('active', i === gi));
    if (scroll && groupRows[gi]) groupRows[gi].scrollIntoView({ block: 'nearest' });
  }
  // bring a group into view on the sheet (keeps the zoom)
  function revealGroup(g) {
    const list = g.ids.map(spriteById).filter(Boolean);
    if (!list.length) return;
    const x0 = Math.min(...list.map((s) => s.x)), y0 = Math.min(...list.map((s) => s.y));
    const x1 = Math.max(...list.map((s) => s.x + s.w)), y1 = Math.max(...list.map((s) => s.y + s.h));
    const v = T.view, W = vsize.w, H = vsize.h;
    const sx0 = x0 * v.z + v.px, sy0 = y0 * v.z + v.py, sx1 = x1 * v.z + v.px, sy1 = y1 * v.z + v.py;
    if (sx0 >= 0 && sy0 >= 0 && sx1 <= W && sy1 <= H) return;
    v.px = Math.round(W / 2 - ((x0 + x1) / 2) * v.z);
    v.py = Math.round(H / 2 - ((y0 + y1) / 2) * v.z);
  }
  function renderGroups() {
    U.clear(groupsBox);
    U.clear(ignoredInfo);
    groupRows = [];
    if (previewSeen) previewSeen.disconnect();
    if (!T.an) {
      groupsBox.appendChild(el('p.hint', 'Les animations apparaîtront ici dès que tu ouvres une planche.'));
      return;
    }
    if (T.an.groups.length)
      groupsBox.appendChild(el('p.hint.ghint', [el('b', T.an.groups.length + (T.an.groups.length > 1 ? ' animations. ' : ' animation. ')), 'Mal coupée ? Clique une image puis C pour couper avant elle, ou J pour la recoller à l’animation d’avant.']));
    T.an.groups.forEach((g, gi) => {
      const color = GROUP_COLORS[gi % GROUP_COLORS.length];
      const prev = el('canvas.gprev', { width: 44, height: 44 });
      prev._group = g;
      const name = el('input.gname', { type: 'text', value: g.name });
      name.addEventListener('change', () => (g.name = name.value || g.name));
      name.addEventListener('keydown', (e) => {
        e.stopPropagation();
        if (e.key === 'Enter') name.blur();
      });
      const row = el('div.grow-row' + (gi === T.activeGroup ? '.active' : ''), [
        el('span.gchip', { style: { background: color } }),
        prev,
        el('div.gmeta', [name, el('span.gcount', g.ids.length + (g.ids.length > 1 ? ' images' : ' image'))]),
        UI.iconBtn('trash', 'Retirer cette animation', (e) => {
          e.stopPropagation();
          T.an.groups.splice(gi, 1);
          if (T.activeGroup === gi) T.activeGroup = -1;
          else if (T.activeGroup > gi) T.activeGroup--;
          renumber();
          renderGroups();
          draw();
        }, { kind: 'ghost' }),
      ]);
      // clicking the row (its name included) shows the animation on the sheet
      row.addEventListener('click', (e) => {
        if (e.target.closest('button')) return;
        T.sel = new Set(g.ids);
        setActiveGroup(gi);
        revealGroup(g);
        draw();
      });
      groupsBox.appendChild(row);
      groupRows.push(row);
      if (previewSeen) previewSeen.observe(prev);
      else prev._vis = true;
    });
    if (!T.an.groups.length) groupsBox.appendChild(el('p.hint', 'Aucun sprite détecté. Essaie la pipette sur le fond ou la méthode « Grille ».'));
    const nIgn = T.an.ignored.length;
    if (nIgn) {
      ignoredInfo.append(
        el('span', nIgn + ' élément' + (nIgn > 1 ? 's' : '') + ' ignoré' + (nIgn > 1 ? 's' : '') + ' (texte, poussières)'),
        UI.check({ label: 'Afficher', value: T.showIgnored, onChange: (v) => { T.showIgnored = v; draw(); } })
      );
      ignoredInfo.appendChild(el('p.hint', 'Clique sur un élément en pointillés pour le récupérer.'));
    }
  }

  function startPreviewLoop() {
    let tk = 0;
    setInterval(() => {
      if (!root || !root.classList.contains('active') || !T.an || document.hidden) return;
      tk++;
      let budget = 4;
      for (const cv of groupsBox.querySelectorAll('canvas.gprev')) {
        const g = cv._group;
        if (!g || !g.ids.length || !cv._vis) continue;
        // groups changed by hand (cut, join...) get their alignment here, once
        if (g.ids.length > 1 && budget > 0 && T.opts.mode !== 'grid' && g.offsKey !== g.ids.join(',')) {
          budget--;
          try {
            SR.slicer.alignGroup(T.imgData, T.an, g, spriteMap());
          } catch (e) {
            g.offs = null;
            g.offsKey = g.ids.join(',');
          }
        }
        if (g.ids.length < 2 && cv._drawn) continue; // a still image is drawn once
        cv._drawn = true;
        const sp = spriteById(g.ids[tk % g.ids.length]);
        const c = cv.getContext('2d');
        c.imageSmoothingEnabled = false;
        UI.checker(c, 0, 0, 44, 44, 4, '#29244a', '#302a55');
        if (!sp) continue;
        if (g._sizeN !== g.ids.length) {
          g._maxW = Math.max(...g.ids.map((id) => (spriteById(id) || { w: 1 }).w));
          g._maxH = Math.max(...g.ids.map((id) => (spriteById(id) || { h: 1 }).h));
          g._sizeN = g.ids.length;
        }
        const k = Math.min(40 / g._maxW, 40 / g._maxH);
        const zz = k >= 1 ? Math.max(1, Math.min(2, Math.floor(k))) : k;
        const w = sp.w * zz, h = sp.h * zz;
        // frames lined up like they will be once imported (no jitter in the preview)
        const fi = tk % g.ids.length;
        const dx = g.offs && g.offsKey === g.ids.join(',') ? g.offs[fi] || 0 : 0;
        c.drawImage(spriteCanvas(sp), Math.round(22 + (-Math.floor(sp.w / 2) + dx) * zz), Math.round(42 - h), w, h);
      }
    }, 110);
  }

  /* ---------- selection ops ---------- */
  function mergeSel() {
    if (!T.an || T.sel.size < 2) return UI.toast('Sélectionne au moins 2 morceaux à fusionner (Maj+clic).');
    const m = SR.slicer.mergeSprites(T.an, [...T.sel]);
    T.sel = new Set([m.id]);
    if (groupOf(m.id) < 0) T.an.groups.push({ name: 'Anim ' + (T.an.groups.length + 1), ids: [m.id] });
    T.an.groups = T.an.groups.filter((g) => g.ids.length);
    renumber();
    renderGroups();
    draw();
  }
  function groupSel() {
    if (!T.an || !T.sel.size) return UI.toast('Sélectionne des sprites (clic, Maj+clic ou encadre-les).');
    const ids = [...T.sel].map(spriteById).filter(Boolean).sort((a, b) => (Math.abs(a.y - b.y) > Math.min(a.h, b.h) * 0.5 ? a.y - b.y : a.x - b.x)).map((s) => s.id);
    // the new animation takes the place of the first one it takes frames from
    let at = T.an.groups.findIndex((g) => g.ids.some((id) => T.sel.has(id)));
    if (at < 0) at = T.an.groups.length;
    T.an.groups.forEach((g) => (g.ids = g.ids.filter((id) => !T.sel.has(id))));
    at -= T.an.groups.slice(0, at).filter((g) => !g.ids.length).length;
    T.an.groups = T.an.groups.filter((g) => g.ids.length);
    T.an.groups.splice(at, 0, { name: '', ids });
    renumber();
    renderGroups();
    setActiveGroup(at, true);
    draw();
  }
  // the selected frame starts a new animation (the frames after it go with it)
  function splitSel() {
    if (!T.an || !T.sel.size) return UI.toast('Clique sur l’image qui doit commencer la nouvelle animation, puis « Couper ici » (C).');
    let best = null;
    for (const id of T.sel) {
      const gi = groupOf(id);
      if (gi < 0) continue;
      const k = T.an.groups[gi].ids.indexOf(id);
      if (!best || gi < best.gi || (gi === best.gi && k < best.k)) best = { gi, k };
    }
    if (!best) return UI.toast('Cette image ne fait partie d’aucune animation.');
    const g = T.an.groups[best.gi];
    let k = best.k;
    // the whole animation selected: cut before the second selected... nothing to do
    if (k === 0) {
      const sel = g.ids.map((id, i) => (T.sel.has(id) ? i : -1)).filter((i) => i > 0);
      if (!sel.length || sel.length === g.ids.length - 1) return UI.toast('C’est déjà la première image de cette animation. Clique sur l’image où la nouvelle animation doit commencer.');
      k = sel[0];
    }
    const rest = g.ids.splice(k);
    const ng = { name: '', ids: rest };
    T.an.groups.splice(best.gi + 1, 0, ng);
    g.offsKey = null;
    renumber();
    T.sel = new Set(rest);
    renderGroups();
    setActiveGroup(best.gi + 1, true);
    draw();
    UI.status('Animation coupée : ' + g.ids.length + ' + ' + rest.length + ' images');
  }
  // join the selected animations, or the selected one with the one before it
  function joinSel() {
    if (!T.an) return;
    const gs = [...new Set([...T.sel].map(groupOf).filter((g) => g >= 0))].sort((a, b) => a - b);
    let targets;
    if (gs.length >= 2) targets = gs;
    else if (gs.length === 1 && gs[0] > 0) targets = [gs[0] - 1, gs[0]];
    else if (!gs.length && T.activeGroup > 0) targets = [T.activeGroup - 1, T.activeGroup];
    else return UI.toast('Clique sur une image de l’animation à recoller à la précédente, puis « Joindre » (J).');
    const base = T.an.groups[targets[0]];
    for (const t of targets.slice(1)) base.ids.push(...T.an.groups[t].ids);
    base.offsKey = null;
    T.an.groups = T.an.groups.filter((g, i) => i === targets[0] || !targets.includes(i));
    renumber();
    T.sel = new Set(base.ids);
    renderGroups();
    setActiveGroup(T.an.groups.indexOf(base), true);
    draw();
    UI.status('Animations jointes : ' + base.ids.length + ' images');
  }
  function deleteSel() {
    if (!T.an || !T.sel.size) return;
    T.an.groups.forEach((g) => (g.ids = g.ids.filter((id) => !T.sel.has(id))));
    T.an.groups = T.an.groups.filter((g) => g.ids.length);
    T.an.sprites = T.an.sprites.filter((s) => !T.sel.has(s.id));
    T.sel.clear();
    T.activeGroup = Math.min(T.activeGroup, T.an.groups.length - 1);
    renumber();
    renderGroups();
    draw();
  }
  T.handleKey = function (e) {
    if (!T.an) return false;
    const k = e.key.toLowerCase();
    if (k === 'delete' || k === 'backspace') deleteSel();
    else if (k === 'm') mergeSel();
    else if (k === 'g') groupSel();
    else if (k === 'c' && !(e.ctrlKey || e.metaKey)) splitSel();
    else if (k === 'j' && !(e.ctrlKey || e.metaKey)) joinSel();
    else if (k === 'v') setTool('select');
    else if (k === 'r') setTool('rect');
    else if (k === 'i') setTool('pick');
    else if (k === 'a' && (e.ctrlKey || e.metaKey)) {
      T.sel = new Set(T.an.sprites.map((s) => s.id));
      draw();
    } else if (k === 'escape') {
      T.sel.clear();
      draw();
    } else return false;
    return true;
  };

  function setTool(t) {
    T.tool = t;
    root.querySelectorAll('[data-tool]').forEach((b) => b.classList.toggle('on', b.dataset.tool === t));
    viewport.dataset.tool = t;
  }

  /* ---------- import ---------- */
  // animations changed by hand (or regrouped) get their alignment before the import, in small
  // steps so the window stays responsive
  async function alignMissing() {
    const an = T.an;
    const todo = an.groups.filter((g) => g.ids.length > 1 && g.offsKey !== g.ids.join(','));
    if (!todo.length) return true;
    const prog = todo.length > 24 ? UI.progress('Alignement des animations…') : null;
    let t = performance.now();
    try {
      for (let i = 0; i < todo.length; i++) {
        if (T.an !== an) return false; // another sheet was opened meanwhile
        try {
          SR.slicer.alignGroup(T.imgData, an, todo[i], spriteMap());
        } catch (e) {
          console.warn('align', e);
        }
        if (performance.now() - t > 40) {
          if (prog) prog.set(i / todo.length, i + ' / ' + todo.length);
          await new Promise((r) => setTimeout(r, 0));
          t = performance.now();
        }
      }
    } finally {
      if (prog) prog.close();
    }
    return true;
  }
  let importing = false;
  async function importToLibrary() {
    if (!T.an || !T.an.groups.length) return UI.toast('Ouvre d’abord une planche avec des sprites détectés.');
    if (importing || T.analyzing) return;
    importing = true;
    try {
      if (!T.gif && T.opts.autoAlign && T.opts.mode !== 'grid' && !(await alignMissing())) return;
      doImport();
    } finally {
      importing = false;
    }
  }
  function doImport() {
    const name = (T.name || '').trim() || 'Perso ' + (SR.store.project.chars.length + 1);
    const r = SR.store.change('Import de « ' + name + ' »', () =>
      SR.lib.importAnalysis(T.sheet, T.an, {
        name, charId: T.targetChar || null, fps: T.gif ? T.gif.fps : 12,
        align: T.gif || !T.opts.autoAlign ? 'feet' : 'auto',
        groups: T.an.groups.map((g) => ({ name: g.name, ids: g.ids.slice(), durs: g.durs ? g.durs.slice() : null, offs: g.offs || null, offsKey: g.offsKey || null })), sheetSrc: T.sheetSrc,
      })
    );
    UI.toast('« ' + r.char.name + ' » ajouté : ' + r.anims.length + ' animation' + (r.anims.length > 1 ? 's' : '') + '.', 'ok');
    UI.state.lib.charId = r.char.id;
    UI.state.lib.animId = r.anims[0] ? r.anims[0].id : null;
    UI.state.lib.frame = 0;
    SR.bus.emit('ui:tab', 'anim');
  }

  /* ---------- view & drawing ---------- */
  function fit() {
    if (!T.sheet) return;
    const r = viewport.getBoundingClientRect();
    const k = Math.min((r.width - 40) / T.sheet.width, (r.height - 40) / T.sheet.height);
    const z = k >= 1 ? Math.min(8, Math.floor(k)) : Math.max(0.1, k);
    T.view.z = z;
    T.view.px = Math.round((r.width - T.sheet.width * z) / 2);
    T.view.py = Math.round((r.height - T.sheet.height * z) / 2);
  }
  function zoomBy(k, cx, cy) {
    const r = viewport.getBoundingClientRect();
    cx = cx == null ? r.width / 2 : cx;
    cy = cy == null ? r.height / 2 : cy;
    const v = T.view;
    let z = v.z * k;
    z = z >= 1 ? Math.round(z) || 1 : z;
    if (z === v.z) z = k > 1 ? v.z + 1 : Math.max(0.1, v.z / 1.25);
    z = U.clamp(z, 0.1, 24);
    const sx = (cx - v.px) / v.z, sy = (cy - v.py) / v.z;
    v.px = Math.round(cx - sx * z);
    v.py = Math.round(cy - sy * z);
    v.z = z;
    draw();
  }

  let marquee = null, drawingRect = null, hover = null;
  // pointer moves can fire faster than the screen refreshes: draw at most once per frame
  let drawRaf = 0;
  function scheduleDraw() {
    if (!drawRaf) drawRaf = requestAnimationFrame(() => { drawRaf = 0; draw(); });
  }
  function draw() {
    if (!canvas) return;
    if (!root.classList.contains('active')) return;
    const r = { width: vsize.w, height: vsize.h };
    if (!r.width || !r.height) return;
    const dpr = UI.fitCanvas(canvas, r.width, r.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = stageBg;
    ctx.fillRect(0, 0, r.width, r.height);
    if (!T.sheet) return;
    const v = T.view;
    const W = T.sheet.width, H = T.sheet.height;
    UI.checker(ctx, v.px, v.py, Math.round(W * v.z), Math.round(H * v.z), 8);
    ctx.drawImage(T.showOriginal || !T.preview ? T.sheet : T.preview, v.px, v.py, Math.round(W * v.z), Math.round(H * v.z));
    if (!T.an) return;
    const box = (s, stroke, lw, dash, fill) => {
      const x = Math.round(s.x * v.z + v.px) + 0.5, y = Math.round(s.y * v.z + v.py) + 0.5;
      const w = Math.round(s.w * v.z) - 1, h = Math.round(s.h * v.z) - 1;
      if (fill) {
        ctx.fillStyle = fill;
        ctx.fillRect(x - 0.5, y - 0.5, w + 1, h + 1);
      }
      ctx.lineWidth = lw || 1;
      ctx.setLineDash(dash || []);
      ctx.strokeStyle = stroke;
      ctx.strokeRect(x, y, w, h);
      ctx.setLineDash([]);
    };
    if (T.showIgnored) for (const s of T.an.ignored) box(s, 'rgba(236,232,255,.45)', 1, [3, 3]);
    const gi = new Map();
    T.an.groups.forEach((g, i) => g.ids.forEach((id, k) => gi.set(id, [i, k])));
    for (const s of T.an.sprites) {
      const g = gi.get(s.id);
      const col = g ? GROUP_COLORS[g[0] % GROUP_COLORS.length] : '#ffffff';
      const sel = T.sel.has(s.id);
      box(s, col, sel ? 2 : 1, g ? null : [2, 2], sel ? 'rgba(255,210,63,.18)' : hover === s.id ? 'rgba(255,255,255,.08)' : null);
      if (g && v.z * Math.min(s.w, s.h) >= 14) {
        const label = String(g[1] + 1);
        ctx.font = '10px "Pixelify Sans", sans-serif';
        const tw = ctx.measureText(label).width + 4;
        const x = Math.round(s.x * v.z + v.px), y = Math.round(s.y * v.z + v.py);
        ctx.fillStyle = col;
        ctx.fillRect(x, y, tw, 11);
        ctx.fillStyle = '#1c1930';
        ctx.textBaseline = 'top';
        ctx.fillText(label, x + 2, y + 1);
      }
    }
    if (marquee) box(rectNorm(marquee), '#4cc2ff', 1, [4, 3], 'rgba(76,194,255,.1)');
    if (drawingRect) box(rectNorm(drawingRect), '#ffd23f', 1, [4, 3], 'rgba(255,210,63,.1)');
  }
  T.draw = draw;
  const rectNorm = (m) => ({ x: Math.min(m.x0, m.x1), y: Math.min(m.y0, m.y1), w: Math.abs(m.x1 - m.x0) + 1, h: Math.abs(m.y1 - m.y0) + 1 });

  function toSheet(e) {
    const r = canvas.getBoundingClientRect();
    return { x: Math.floor((e.clientX - r.left - T.view.px) / T.view.z), y: Math.floor((e.clientY - r.top - T.view.py) / T.view.z), cx: e.clientX - r.left, cy: e.clientY - r.top };
  }
  function hit(p, list) {
    let best = null;
    for (const s of list) if (p.x >= s.x && p.x < s.x + s.w && p.y >= s.y && p.y < s.y + s.h) if (!best || s.w * s.h < best.w * best.h) best = s;
    return best;
  }

  function bindCanvas() {
    let panning = null;
    let spaceDown = false;
    window.addEventListener('keydown', (e) => { if (e.code === 'Space' && root.classList.contains('active') && document.activeElement === document.body) { spaceDown = true; viewport.classList.add('panning'); } });
    window.addEventListener('keyup', (e) => { if (e.code === 'Space') { spaceDown = false; viewport.classList.remove('panning'); } });
    canvas.addEventListener('wheel', (e) => {
      e.preventDefault();
      const p = toSheet(e);
      zoomBy(e.deltaY < 0 ? 1.25 : 1 / 1.25, p.cx, p.cy);
    }, { passive: false });
    canvas.addEventListener('pointerdown', (e) => {
      if (!T.sheet) return;
      canvas.setPointerCapture(e.pointerId);
      const p = toSheet(e);
      if (e.button === 1 || e.button === 2 || spaceDown) {
        panning = { x: e.clientX, y: e.clientY, px: T.view.px, py: T.view.py };
        return;
      }
      if (!T.an) return;
      if (T.tool === 'pick') {
        const i = (p.y * T.sheet.width + p.x) * 4;
        if (p.x < 0 || p.y < 0 || p.x >= T.sheet.width || p.y >= T.sheet.height) return;
        const d = T.imgData.data;
        if (d[i + 3] < 16) return UI.toast('Ce pixel est déjà transparent.');
        const c = (d[i] << 16) | (d[i + 1] << 8) | d[i + 2];
        if ((T.an.bg || []).includes(c)) {
          UI.toast('Cette couleur est déjà retirée.');
          setTool('select');
          return;
        }
        T.userBg = Array.from(new Set([...(T.an.bg || []), c]));
        UI.toast('Couleur ' + U.intToHex(c) + ' retirée.');
        setTool('select');
        reanalyze();
        return;
      }
      if (T.tool === 'rect') {
        drawingRect = { x0: p.x, y0: p.y, x1: p.x, y1: p.y };
        return;
      }
      const s = hit(p, T.an.sprites);
      if (s) {
        if (e.shiftKey || e.ctrlKey || e.metaKey) {
          if (T.sel.has(s.id)) T.sel.delete(s.id);
          else T.sel.add(s.id);
        } else if (!T.sel.has(s.id)) T.sel = new Set([s.id]);
        const g = groupOf(s.id);
        if (g >= 0 && g !== T.activeGroup) setActiveGroup(g, true);
        draw();
        return;
      }
      if (T.showIgnored) {
        const ig = hit(p, T.an.ignored);
        if (ig) {
          T.an.ignored = T.an.ignored.filter((x) => x !== ig);
          delete ig.reason;
          T.an.sprites.push(ig);
          if (T.activeGroup >= 0 && T.an.groups[T.activeGroup]) T.an.groups[T.activeGroup].ids.push(ig.id);
          else T.an.groups.push({ name: 'Anim ' + (T.an.groups.length + 1), ids: [ig.id] });
          T.sel = new Set([ig.id]);
          renderGroups();
          draw();
          UI.toast('Élément récupéré.');
          return;
        }
      }
      if (!e.shiftKey) T.sel.clear();
      marquee = { x0: p.x, y0: p.y, x1: p.x, y1: p.y, add: e.shiftKey };
      draw();
    });
    canvas.addEventListener('pointermove', (e) => {
      if (panning) {
        T.view.px = panning.px + (e.clientX - panning.x);
        T.view.py = panning.py + (e.clientY - panning.y);
        scheduleDraw();
        return;
      }
      const p = toSheet(e);
      if (marquee) {
        marquee.x1 = p.x;
        marquee.y1 = p.y;
        scheduleDraw();
        return;
      }
      if (drawingRect) {
        drawingRect.x1 = p.x;
        drawingRect.y1 = p.y;
        scheduleDraw();
        return;
      }
      if (T.an) {
        const s = hit(p, T.an.sprites);
        const h = s ? s.id : null;
        if (h !== hover) {
          hover = h;
          scheduleDraw();
        }
      }
    });
    const end = () => {
      if (panning) {
        panning = null;
        return;
      }
      if (marquee) {
        const m = rectNorm(marquee);
        if (m.w > 2 || m.h > 2)
          for (const s of T.an.sprites) if (s.x < m.x + m.w && s.x + s.w > m.x && s.y < m.y + m.h && s.y + s.h > m.y) T.sel.add(s.id);
        marquee = null;
        draw();
      }
      if (drawingRect) {
        const m = rectNorm(drawingRect);
        drawingRect = null;
        if (m.w >= 2 && m.h >= 2) {
          const sp = SR.slicer.addRect(T.an, m);
          if (sp) {
            if (T.activeGroup >= 0 && T.an.groups[T.activeGroup]) T.an.groups[T.activeGroup].ids.push(sp.id);
            else T.an.groups.push({ name: 'Anim ' + (T.an.groups.length + 1), ids: [sp.id] });
            T.sel = new Set([sp.id]);
            renderGroups();
          } else UI.toast('Rien à découper dans ce rectangle.');
        }
        draw();
      }
    };
    canvas.addEventListener('pointerup', end);
    canvas.addEventListener('pointercancel', end);
    canvas.addEventListener('contextmenu', (e) => e.preventDefault());
    canvas.addEventListener('dblclick', (e) => {
      if (!T.an) return;
      const s = hit(toSheet(e), T.an.sprites);
      const g = s ? groupOf(s.id) : -1;
      if (g >= 0) {
        T.sel = new Set(T.an.groups[g].ids);
        setActiveGroup(g, true);
        draw();
      }
    });
  }

  T.onShow = function () {
    if (T.targetCharHint) {
      // coming from "Ajouter une planche à ce perso" in the library
      refreshTargets();
      targetSel.set(T.targetCharHint);
      T.targetChar = targetSel.input.value;
      T.targetCharHint = null;
    }
    draw();
  };
})();
