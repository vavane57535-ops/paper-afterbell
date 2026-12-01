/* SpriteRush — app shell: tabs, project menu, export, settings (Mode Claude), shortcuts, drag & drop, autosave. */
(function () {
  'use strict';
  const SR = window.SR;
  const U = SR.util;
  const UI = SR.ui;
  const el = U.el;
  const N = window.native || null;
  SR.version = '1.5.0';

  const App = (SR.app = { settings: { apiPort: 7861, apiToken: '', apiAuto: false, autosave: true, exportDir: '' } });
  const tabs = { slice: SR.tabSlice, anim: SR.tabAnim, scene: SR.tabScene };

  function setTab(name) {
    if (!tabs[name]) return;
    UI.state.tab = name;
    document.querySelectorAll('.step').forEach((b) => b.classList.toggle('on', b.dataset.tab === name));
    document.querySelectorAll('.tab').forEach((t) => t.classList.toggle('active', t.id === 'tab-' + name));
    if (name !== 'scene' && SR.tabScene.playing) SR.tabScene.pause();
    const t = tabs[name];
    if (t.onShow) t.onShow();
    if (name === 'anim' && SR.tabAnim.stale) SR.tabAnim.refresh();
  }
  App.setTab = setTab;

  // Title bar + undo buttons. Called on every change (even each step of a drag), so the work is
  // done once per frame and only what really changed is touched.
  let titleRaf = 0;
  const shown = {};
  function setIf(key, val, apply) {
    if (shown[key] === val) return;
    shown[key] = val;
    apply(val);
  }
  function updateTitle() {
    if (titleRaf) return;
    titleRaf = requestAnimationFrame(() => {
      titleRaf = 0;
      const p = SR.store.project;
      const dirty = !!SR.store.dirty;
      const t = (dirty ? '• ' : '') + (p.name || 'Sans titre') + ' — SpriteRush';
      setIf('title', t, (v) => {
        document.title = v;
        if (N) N.setTitle(v);
      });
      setIf('dirty', dirty, (v) => N && N.setDirty(v));
      const nm = document.getElementById('proj-name');
      if (nm) setIf('name', (p.name || 'Sans titre') + (dirty ? ' •' : ''), (v) => (nm.textContent = v));
      const u = document.getElementById('btn-undo'), r = document.getElementById('btn-redo');
      const nU = SR.store.undoStack.length;
      if (u) {
        setIf('undoOff', !nU, (v) => (u.disabled = v));
        setIf('undoTitle', nU ? 'Annuler « ' + SR.store.undoStack[nU - 1].label + ' » (Ctrl+Z)' : 'Annuler (Ctrl+Z)', (v) => (u.title = v));
      }
      if (r) setIf('redoOff', !SR.store.redoStack.length, (v) => (r.disabled = v));
    });
  }

  /* ---------- project actions ---------- */
  async function confirmDiscard() {
    if (!SR.store.dirty) return true;
    return UI.confirm('Le projet actuel n’est pas enregistré. Continuer quand même ?', { ok: 'Continuer sans enregistrer', danger: true });
  }
  App.newProject = async function () {
    if (!(await confirmDiscard())) return;
    SR.store.reset('Sans titre');
    UI.state.f = 0;
    UI.state.sel = { kind: null };
    setTab('slice');
  };
  App.open = async function () {
    if (!(await confirmDiscard())) return;
    const files = await UI.pickFiles('project', false);
    if (files && files[0]) await App.openBytes(files[0].bytes, files[0].path || files[0].name);
  };
  App.openBytes = async function (bytes, path) {
    try {
      await SR.store.load(new TextDecoder().decode(bytes), path && N ? path : null);
      UI.toast('Projet ouvert.', 'ok');
      setTab(SR.store.project.scene.actors.length ? 'scene' : SR.store.project.chars.length ? 'anim' : 'slice');
      if (N && path) N.addRecent && N.addRecent(path);
    } catch (e) {
      UI.toast('Impossible d’ouvrir : ' + e.message, 'error');
    }
  };
  App.save = async function (as) {
    const data = SR.store.serialize();
    let p = SR.store.filePath;
    try {
      if (!p || as || !N) {
        p = await UI.saveBytes((SR.store.project.name || 'projet').replace(/[^\w\- ]+/g, '_') + '.srush', new TextEncoder().encode(data), 'srush');
        if (!p) return false;
      } else await N.writeFile(p, data);
    } catch (e) {
      UI.toast('Enregistrement impossible : ' + (e.message || e) + '. Essaie « Enregistrer sous… » ailleurs.', 'error', 7000);
      return false;
    }
    if (N) SR.store.filePath = p;
    SR.store.dirty = false;
    SR.bus.emit('dirty', false);
    UI.toast('Projet enregistré.', 'ok');
    if (N) N.clearAutosave();
    return true;
  };
  App.openDemo = async function () {
    if (!(await confirmDiscard())) return;
    try {
      const bytes = await SR.host.readAsset('assets/demo/demo.srush');
      await SR.store.load(new TextDecoder().decode(bytes), null);
      SR.store.project.name = 'Exemple — Kaze contre Brik';
      setTab('scene');
      UI.toast('Projet d’exemple ouvert : appuie sur Espace pour le lire.', 'ok', 4000);
    } catch (e) {
      UI.toast('Exemple indisponible : ' + e.message, 'error');
    }
  };

  /* ---------- export ---------- */
  App.exportDialog = function () {
    const s = SR.store.project.scene;
    if (!s.actors.length && !s.layers.length) {
      UI.toast('La scène est vide : ajoute des persos dans l’onglet 3 avant d’exporter.');
      setTab('scene');
      return;
    }
    const st = { format: 'mp4', scale: 4, range: 'all', from: 0, to: s.len - 1, audio: true, quality: 'high', frame: 'normal' };
    const body = el('div.export-form');
    const sizeSel = UI.select({ label: 'Taille', value: '4', options: [], onChange: (v) => (st.scale = Number(v)) });
    const fillSizes = () => {
      U.clear(sizeSel.input);
      for (let k = 1; k <= 8; k++) {
        const w = s.w * k, h = s.h * k;
        if (w * h > 3840 * 2160 * 1.1 && k > 1) break;
        sizeSel.input.appendChild(el('option', { value: k, text: '×' + k + ' — ' + w + ' × ' + h + (w === 1920 || h === 1920 ? '  (Full HD)' : w === 3840 ? '  (4K)' : '') }));
      }
      st.scale = Math.min(st.scale, sizeSel.input.options.length);
      sizeSel.input.value = String(st.scale);
    };
    const fmt = el('div.seg');
    const fmts = [['mp4', 'Vidéo MP4'], ['gif', 'GIF'], ['png', 'Images PNG'], ['webm', 'WebM']];
    fmts.forEach(([k, l]) => {
      const b = el('button.seg-btn' + (k === st.format ? '.on' : ''), { type: 'button', text: l });
      b.addEventListener('click', () => {
        st.format = k;
        fmt.querySelectorAll('.seg-btn').forEach((x) => x.classList.toggle('on', x === b));
        if (k === 'gif' && st.scale > 2) st.scale = 2;
        if (k !== 'gif' && st.scale < 3 && s.w <= 640) st.scale = Math.min(4, Math.max(st.scale, 4));
        sizeSel.input.value = String(st.scale);
        audioRow.style.display = (k === 'mp4' || k === 'webm') && SR.audio.hasAudio(s) ? '' : 'none';
        frameRow.style.display = k === 'mp4' || k === 'webm' ? '' : 'none';
      });
      fmt.appendChild(b);
    });
    const rangeBox = el('div.grid2', [
      UI.num({ label: 'De l’image', value: 0, min: 0, max: s.len - 1, onChange: (v) => { st.from = v; st.range = 'custom'; } }),
      UI.num({ label: 'à l’image', value: s.len - 1, min: 0, max: s.len - 1, onChange: (v) => { st.to = v; st.range = 'custom'; } }),
    ]);
    const audioRow = UI.check({ label: 'Inclure le son', value: true, onChange: (v) => (st.audio = v) });
    const frameRow = UI.select({
      label: 'Cadrage', value: 'normal',
      options: [['normal', 'Normal (taille de la scène)'], ['vertical', 'Vertical 9:16 pour TikTok / Shorts (1080 × 1920)']],
      onChange: (v) => { st.frame = v; sizeSel.style.display = v === 'vertical' ? 'none' : ''; },
    });
    if (!SR.audio.hasAudio(s)) audioRow.style.display = 'none';
    fillSizes();
    body.append(
      el('div.field', [el('span.lab', 'Format'), fmt]),
      frameRow,
      sizeSel,
      rangeBox,
      audioRow,
      UI.select({ label: 'Qualité', value: 'high', options: [['high', 'Haute (recommandé)'], ['max', 'Maximale (fichier plus lourd)']], onChange: (v) => (st.quality = v) }),
      el('p.hint', 'Durée : ' + (s.len / s.fps).toFixed(2) + ' s à ' + s.fps + ' images/s. Les pixels restent nets à toutes les tailles.')
    );
    UI.modal({
      title: 'Exporter la scène',
      body,
      actions: [
        { label: 'Annuler', kind: 'ghost', onClick: (m) => m.close() },
        { label: 'Exporter', kind: 'primary', icon: 'out', onClick: (m) => { m.close(); runExport(st); } },
      ],
    });
  };
  async function runExport(st) {
    const s = SR.store.project.scene;
    const base = (SR.store.project.name || 'animation').replace(/[^\w\- ]+/g, '_');
    const from = st.range === 'all' ? 0 : Math.min(st.from, st.to), to = st.range === 'all' ? s.len - 1 : Math.max(st.from, st.to);
    let target = null;
    if (N) {
      if (st.format === 'png') {
        target = await N.pickFolder({ title: 'Dossier où enregistrer les images' });
      } else {
        const ext = st.format;
        target = await N.saveDialog({ defaultPath: base + '.' + ext, filters: [{ name: ext.toUpperCase(), extensions: [ext] }] });
      }
      if (!target) return;
    }
    const ctl = new AbortController();
    const pr = UI.progress('Export en cours…', () => ctl.abort());
    const t0 = performance.now();
    try {
      const o = { scale: st.scale, from, to, audio: st.audio, quality: st.quality, format: st.format, frame: st.frame, signal: ctl.signal, onProgress: (p, m) => pr.set(p, m) };
      let outPath = target;
      if (st.format === 'png') {
        if (N) await SR.exporter.pngSequence(o, (name, bytes) => N.writeFile(SR.host.join(target, name), bytes));
        else {
          const first = await SR.exporter.framePng(from, st.scale);
          await UI.saveBytes(base + '_0000.png', first, 'png');
        }
      } else {
        const r = st.format === 'gif' ? await SR.exporter.gif(o) : await SR.exporter.video(o);
        if (N) {
          if (!new RegExp('\\.' + r.ext + '$', 'i').test(outPath)) outPath = outPath.replace(/\.[^.\\/]+$/, '') + '.' + r.ext;
          await N.writeFile(outPath, r.bytes);
        } else outPath = await UI.saveBytes(base + '.' + r.ext, r.bytes, r.ext);
        if (st.format === 'mp4' && r.ext !== 'mp4') UI.toast('MP4 indisponible sur ce PC : export en WebM.', 'warn', 5000);
      }
      pr.close();
      const secs = ((performance.now() - t0) / 1000).toFixed(1);
      if (N && outPath) {
        const m = UI.modal({
          title: 'Export terminé',
          body: [el('p', 'Fichier prêt en ' + secs + ' s :'), el('p.path', outPath)],
          actions: [
            { label: 'Fermer', kind: 'ghost', onClick: (mm) => mm.close() },
            { label: 'Afficher dans le dossier', kind: 'primary', icon: 'folder', onClick: (mm) => { N.showItemInFolder(outPath); mm.close(); } },
          ],
        });
        void m;
      } else UI.toast('Export terminé (' + secs + ' s).', 'ok');
    } catch (e) {
      pr.close();
      console.error(e);
      UI.toast(e.message === 'Export annulé' ? 'Export annulé.' : 'Échec de l’export : ' + e.message, e.message === 'Export annulé' ? null : 'error', 6000);
    }
  }

  /* ---------- settings / Mode Claude ---------- */
  function genToken() {
    const a = new Uint8Array(12);
    crypto.getRandomValues(a);
    return Array.from(a, (b) => b.toString(16).padStart(2, '0')).join('');
  }
  async function saveSettings() {
    if (N) await N.setSettings(App.settings);
    else try { localStorage.setItem('sr-settings', JSON.stringify(App.settings)); } catch (e) {}
  }
  async function loadSettings() {
    let s = null;
    if (N) s = await N.getSettings();
    else try { s = JSON.parse(localStorage.getItem('sr-settings') || 'null'); } catch (e) {}
    Object.assign(App.settings, s || {});
    if (!App.settings.apiToken) {
      App.settings.apiToken = genToken();
      saveSettings();
    }
  }
  App.claudeStatus = { running: false, port: null };
  async function refreshClaudeIndicator() {
    const ind = document.getElementById('claude-indicator');
    if (!N) {
      if (ind) ind.textContent = '';
      return;
    }
    const st = await N.apiStatus();
    App.claudeStatus = st;
    if (ind) {
      U.clear(ind);
      if (st.running) {
        ind.appendChild(SR.icon('claude', 12));
        ind.appendChild(el('span', 'Mode Claude actif · port ' + st.port));
        ind.className = 'on';
      } else ind.className = '';
    }
  }
  App.startClaude = async function () {
    if (!N) return { ok: false, error: 'Disponible uniquement dans l’application de bureau.' };
    const r = await N.apiStart({ port: App.settings.apiPort, token: App.settings.apiToken });
    await refreshClaudeIndicator();
    return r;
  };
  App.stopClaude = async function () {
    if (N) await N.apiStop();
    await refreshClaudeIndicator();
  };
  function claudeMessage() {
    const port = App.settings.apiPort;
    return [
      'SpriteRush est ouvert sur mon PC avec le Mode Claude activé.',
      'API : POST http://127.0.0.1:' + port + '/api  (JSON {"cmd": "...", "args": {...}}, ou une liste de commandes)',
      'Jeton : ' + App.settings.apiToken + '  (en-tête « Authorization: Bearer <jeton> »)',
      'Commence par {"cmd":"help"} puis {"cmd":"info"}. Utilise render.frame / render.strip pour voir le résultat.',
      'Exemple : curl -s -X POST http://127.0.0.1:' + port + '/api -H "Authorization: Bearer ' + App.settings.apiToken + '" -H "Content-Type: application/json" -d "{\\"cmd\\":\\"info\\"}"',
    ].join('\n');
  }
  async function copyText(t) {
    try {
      await navigator.clipboard.writeText(t);
    } catch (e) {
      const ta = el('textarea', { value: t, style: { position: 'fixed', left: '-9999px' } });
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      ta.remove();
    }
  }
  App.settingsDialog = async function () {
    const st = N ? await N.apiStatus() : { running: false };
    const statusLine = el('p.claude-status' + (st.running ? '.on' : ''), st.running ? 'Actif sur http://127.0.0.1:' + st.port : 'Inactif');
    const tokenField = UI.text({ label: 'Jeton secret', value: App.settings.apiToken, onChange: (v) => { App.settings.apiToken = v.trim() || genToken(); saveSettings(); } });
    tokenField.input.classList.add('mono');
    const toggle = UI.check({
      label: 'Activer le Mode Claude',
      value: !!st.running,
      onChange: async (v) => {
        if (v) {
          const r = await App.startClaude();
          if (!r.ok) {
            toggle.set(false);
            UI.toast('Impossible de démarrer : ' + r.error, 'error', 6000);
          }
        } else await App.stopClaude();
        const s2 = N ? await N.apiStatus() : { running: false };
        statusLine.textContent = s2.running ? 'Actif sur http://127.0.0.1:' + s2.port : 'Inactif';
        statusLine.classList.toggle('on', !!s2.running);
      },
    });
    const body = el('div.settings', [
      el('section.claude-box', [
        el('div.claude-head', [SR.icon('claude', 22), el('div', [el('h3', 'Mode Claude'), el('p', 'Claude pilote SpriteRush par des commandes (découpe, animation, effets, export) sans prendre le contrôle de ta souris ni de ton écran. Tu vois tout se faire en direct ici.')])]),
        toggle,
        statusLine,
        el('div.grid2', [UI.num({ label: 'Port', value: App.settings.apiPort, min: 1024, max: 65535, onChange: (v) => { App.settings.apiPort = v; saveSettings(); } }), tokenField]),
        UI.check({ label: 'Activer au démarrage de l’appli', value: App.settings.apiAuto, onChange: (v) => { App.settings.apiAuto = v; saveSettings(); } }),
        el('div.btn-row', [
          UI.btn('Copier le message pour Claude', { icon: 'copy', kind: 'primary', onClick: async () => { await copyText(claudeMessage()); UI.toast('Copié : colle-le dans ta conversation avec Claude.', 'ok'); } }),
          UI.btn('Nouveau jeton', { small: true, kind: 'ghost', onClick: () => { App.settings.apiToken = genToken(); tokenField.set(App.settings.apiToken); saveSettings(); } }),
        ]),
        el('p.hint', 'Sécurité : seules les applis de ce PC peuvent se connecter (adresse 127.0.0.1), et uniquement avec le jeton. Sans l’appli ouverte, Claude peut aussi la lancer en arrière-plan : SpriteRush.exe --headless.'),
      ]),
      UI.section('Général', [
        UI.check({ label: 'Sauvegarde automatique de secours (toutes les 2 min)', value: App.settings.autosave, onChange: (v) => { App.settings.autosave = v; saveSettings(); } }),
        N ? el('div.row', [el('span.lab', 'Dossier d’export par défaut : '), el('span.path', App.settings.exportDir || '(Documents/SpriteRush)')]) : null,
      ]),
    ]);
    UI.modal({ title: 'Paramètres', body, wide: true, actions: [{ label: 'Fermer', kind: 'primary', onClick: (m) => m.close() }] });
  };

  App.helpDialog = function () {
    const k = (a, b) => el('div.kbd-row', [el('kbd', a), el('span', b)]);
    UI.modal({
      title: 'Aide rapide',
      wide: true,
      body: el('div.help', [
        el('div.help-col', [
          el('h3', 'En 3 étapes'),
          el('ol', [
            el('li', [el('strong', 'Découper : '), 'glisse une planche de sprites. Le fond, le texte et les cadres sont retirés, les sprites sont rangés en animations d’après leur espacement (une ligne peut en contenir plusieurs). Une animation mal coupée ? Clique une image puis C (couper avant elle) ou J (recoller à l’animation d’avant), puis « Ajouter à la bibliothèque ».']),
            el('li', [el('strong', 'Animer : '), 'renomme tes animations (Course, Coup…), ajuste la vitesse, recale une frame en la glissant (pelure d’oignon). « Outils du sprite » : miroir, tête en bas, rotation, étirer, contour, sur une frame ou toute l’animation.']),
            el('li', [el('strong', 'Scène : '), 'ajoute un fond, glisse tes persos, sélectionne-en un et clique « Combo auto » (tout un échange en un clic) ou « Dash éclair », « Coup sur… », « Saut »… Ajoute des effets et tes sons, puis Exporter.']),
          ]),
          el('h3', 'Sprites seuls et miroir'),
          el('ul', [
            el('li', '« Sprite seul (sans animation)… » sous chaque perso pose un sprite découpé tel quel : une pose figée pour le perso sélectionné, ou un nouvel élément.'),
            el('li', 'Un perso court à l’envers ? « Retourner » (ou F) le tourne à partir de l’image courante. Si toute la planche regarde à gauche, coche « Regarde vers la gauche sur la planche » dans Animer.'),
            el('li', '« Largeur × » / « Hauteur × » étirent le perso dans la scène ; « Écrasement » et « Étirement » font un squash rapide sur un impact ou un saut.'),
          ]),
          el('h3', 'Décors 3D et coups qui frappent'),
          el('ul', [
            el('li', 'Scène > « Nouveau décor 3D » : un ciel panoramique et un sol en perspective, plus des objets posés dessus (rochers, colonnes…). Les persos restent des sprites, c’est le décor qui est en 3D.'),
            el('li', 'Sélectionne la Caméra > « Vue 3D » : Angle autour (tourner autour du combat), Hauteur (contre-plongée / plongée), Distance (perspective). Une clé par plan, et une coupe franche entre deux plans.'),
            el('li', 'Pour un gros coup : « Image d’impact » (une ou deux images à plat, persos en silhouette) + « Arrêt sur image » + tremblement. Pendant l’arrêt sur image, fais tourner la caméra : effet « bullet time ».'),
          ]),
          el('h3', 'Pantin (membres)'),
          el('ul', [
            el('li', 'Animer > « Créer un pantin… » : découpe le perso en pièces (tête, corps, bras, mains, jambes, chaussures) en peignant leurs pixels, ou dessine un membre aux couleurs du perso. Place chaque articulation en glissant le point jaune.'),
            el('li', 'Scène > Animation > « ★ Pantin (membres) » : règle l’angle de chaque membre, ou glisse un bras / une jambe sur la scène, il tourne autour de son articulation. Deux clés de pose s’enchaînent en douceur.'),
            el('li', 'Garde tes poses (« Enregistrer… ») et réapplique-les ailleurs : garde, coup de poing, coup de pied, touché…'),
          ]),
          el('h3', 'Mode Claude'),
          el('p', 'Dans Paramètres, active le Mode Claude et copie le message pour Claude : il pourra créer des animations dans l’appli sans contrôler ton PC.'),
        ]),
        el('div.help-col', [
          el('h3', 'Raccourcis'),
          k('Espace', 'Lecture / pause'),
          k(', / .', 'Image précédente / suivante (Maj = 10)'),
          k('Flèches', 'Déplacer le perso ou la frame (Maj = 10 px)'),
          k('F', 'Miroir du perso à l’image courante'),
          k('K', 'Poser une clé complète'),
          k('Suppr', 'Supprimer la sélection'),
          k('Ctrl+Z / Ctrl+Y', 'Annuler / rétablir'),
          k('Ctrl+S', 'Enregistrer le projet'),
          k('Ctrl+E', 'Exporter'),
          k('Découpe : C / J', 'Couper l’animation à cette image / la recoller à la précédente'),
          k('Découpe : M / G', 'Fusionner / créer une anim avec la sélection'),
          k('Molette', 'Zoom (timeline : Ctrl+molette)'),
        ]),
      ]),
      actions: [{ label: 'Compris', kind: 'primary', onClick: (m) => m.close() }],
    });
  };

  /* ---------- files dropped / pasted / passed on the command line ---------- */
  async function handleFile(name, bytes, path) {
    if (/\.(srush|json)$/i.test(name)) {
      if (await confirmDiscard()) await App.openBytes(bytes, path);
    } else if (U.isAudioName(name)) await SR.tabScene.addSoundBytes(bytes, name);
    else if (U.isImageName(name)) {
      if (UI.state.tab === 'scene') await SR.tabScene.addLayerBytes(bytes, name);
      else await SR.tabSlice.loadBytes(bytes, name);
    } else UI.toast('Type de fichier non reconnu : ' + name);
  }
  function bindDrop() {
    window.addEventListener('dragover', (e) => {
      if (e.dataTransfer.types.includes('Files')) {
        e.preventDefault();
        document.body.classList.add('file-over');
      }
    });
    window.addEventListener('dragleave', (e) => {
      if (!e.relatedTarget) document.body.classList.remove('file-over');
    });
    window.addEventListener('drop', async (e) => {
      document.body.classList.remove('file-over');
      if (!e.dataTransfer.files.length) return;
      e.preventDefault();
      for (const f of e.dataTransfer.files) {
        const p = N && N.pathForFile ? N.pathForFile(f) : null;
        await handleFile(f.name, new Uint8Array(await f.arrayBuffer()), p);
      }
    });
    window.addEventListener('paste', async (e) => {
      if (/input|textarea/i.test((document.activeElement || {}).tagName || '')) return;
      for (const it of e.clipboardData.items) {
        if (it.type.startsWith('image/')) {
          const f = it.getAsFile();
          const bytes = new Uint8Array(await f.arrayBuffer());
          if (UI.state.tab === 'scene') await SR.tabScene.addLayerBytes(bytes, 'collage.png');
          else await SR.tabSlice.loadBytes(bytes, 'collage.png');
          e.preventDefault();
          return;
        }
      }
    });
  }

  /* ---------- keyboard ---------- */
  function bindKeys() {
    // Space must not also "click" the last focused button
    window.addEventListener('keyup', (e) => {
      if (e.key === ' ' && document.activeElement && document.activeElement.tagName === 'BUTTON') e.preventDefault();
    }, true);
    window.addEventListener('keydown', (e) => {
      if (e.key === ' ' && document.activeElement && document.activeElement.tagName === 'BUTTON' && !document.querySelector('.modal-back')) {
        e.preventDefault();
        document.activeElement.blur();
      }
      const tag = (document.activeElement || {}).tagName || '';
      if (document.querySelector('.modal-back')) return;
      const typing = /input|textarea|select/i.test(tag) && document.activeElement.type !== 'checkbox';
      const mod = e.ctrlKey || e.metaKey;
      const k = e.key.toLowerCase();
      if (mod && k === 'z' && !e.shiftKey) { e.preventDefault(); if (!typing) { const l = SR.store.undo(); if (l) UI.status('Annulé : ' + l); } return; }
      if (mod && (k === 'y' || (k === 'z' && e.shiftKey))) { e.preventDefault(); if (!typing) { const l = SR.store.redo(); if (l) UI.status('Rétabli : ' + l); } return; }
      if (mod && k === 's') { e.preventDefault(); App.save(e.shiftKey); return; }
      if (mod && k === 'o') { e.preventDefault(); App.open(); return; }
      if (mod && k === 'e') { e.preventDefault(); App.exportDialog(); return; }
      if (mod && k === 'n') { e.preventDefault(); App.newProject(); return; }
      if (typing) return;
      if (e.key === '1' && !mod) return setTab('slice');
      if (e.key === '2' && !mod) return setTab('anim');
      if (e.key === '3' && !mod) return setTab('scene');
      const t = tabs[UI.state.tab];
      if (t && t.handleKey && t.handleKey(e)) e.preventDefault();
    });
  }

  /* ---------- Mode Claude bridge (requests come from the main process) ---------- */
  function bindApi() {
    if (!N) return;
    N.onApiRequest(async (req) => {
      const res = await SR.api.dispatch(req.body);
      N.apiRespond(req.id, res);
      flashClaude();
    });
  }
  let flashT = null;
  function flashClaude() {
    const ind = document.getElementById('claude-indicator');
    if (!ind) return;
    ind.classList.add('busy');
    clearTimeout(flashT);
    flashT = setTimeout(() => ind.classList.remove('busy'), 600);
  }

  /* ---------- autosave ---------- */
  function startAutosave() {
    if (!N) return;
    setInterval(() => {
      if (App.settings.autosave && SR.store.dirty) N.autosave(SR.store.serialize()).catch(() => {});
    }, 120000);
  }
  async function offerRecovery() {
    if (!N) return;
    const info = await N.autosaveInfo();
    if (!info || !info.exists) return;
    const bar = el('div.recover', [
      el('span', 'Un projet non enregistré a été récupéré (' + new Date(info.mtime).toLocaleString('fr-FR') + ').'),
      UI.btn('Restaurer', { small: true, kind: 'primary', onClick: async () => { bar.remove(); const b = await N.readAutosave(); await SR.store.load(new TextDecoder().decode(b), null); SR.store.markDirty(); setTab('scene'); } }),
      UI.btn('Ignorer', { small: true, kind: 'ghost', onClick: () => { bar.remove(); N.clearAutosave(); } }),
    ]);
    document.body.appendChild(bar);
  }

  /* ---------- boot ---------- */
  async function boot() {
    document.querySelectorAll('.step').forEach((b) => b.addEventListener('click', () => setTab(b.dataset.tab)));
    const actions = document.getElementById('top-actions');
    actions.append(
      UI.iconBtn('undo', 'Annuler (Ctrl+Z)', () => SR.store.undo(), { id: 'btn-undo', kind: 'ghost' }),
      UI.iconBtn('redo', 'Rétablir (Ctrl+Y)', () => SR.store.redo(), { id: 'btn-redo', kind: 'ghost' }),
      UI.btn('Projet', {
        icon: 'folder', kind: 'ghost', id: 'btn-file',
        onClick: (e, b) => UI.menuAt(b, [
          { label: 'Nouveau projet', icon: 'plus', kbd: 'Ctrl+N', onClick: App.newProject },
          { label: 'Ouvrir…', icon: 'folder', kbd: 'Ctrl+O', onClick: App.open },
          { label: 'Enregistrer', icon: 'save', kbd: 'Ctrl+S', onClick: () => App.save(false) },
          { label: 'Enregistrer sous…', icon: 'save', kbd: 'Ctrl+Maj+S', onClick: () => App.save(true) },
          { sep: true },
          { label: 'Ouvrir le projet d’exemple', icon: 'wand', onClick: App.openDemo },
        ]),
      }),
      UI.btn('Exporter', { icon: 'out', kind: 'primary', id: 'btn-export', onClick: App.exportDialog }),
      UI.iconBtn('gear', 'Paramètres et Mode Claude', App.settingsDialog, { id: 'btn-settings', kind: 'ghost' }),
      UI.iconBtn('help', 'Aide', App.helpDialog, { id: 'btn-help', kind: 'ghost' })
    );
    SR.tabSlice.mount(document.getElementById('tab-slice'));
    SR.tabAnim.mount(document.getElementById('tab-anim'));
    SR.tabScene.mount(document.getElementById('tab-scene'));
    SR.bus.on('ui:tab', setTab);
    SR.bus.on('dirty', updateTitle);
    SR.bus.on('change', updateTitle);
    SR.bus.on('restore', updateTitle);
    SR.bus.on('load', updateTitle);
    bindDrop();
    bindKeys();
    bindApi();
    // A drag always ends with a pointerup: never leave an undo step open (e.g. a panel rebuilt mid-drag).
    window.addEventListener('pointerup', () => setTimeout(() => { if (SR.store.gesture) SR.store.end(); }, 0), true);
    window.addEventListener('blur', () => { if (SR.store.gesture) SR.store.end(); });
    SR.bus.on('restore', () => UI.closeMenu());
    try {
      await document.fonts.load('16px "Pixelify Sans"');
    } catch (e) {}
    await loadSettings();
    setTab('slice');
    updateTitle();
    if (N) {
      N.onOpenFile(async (f) => handleFile(U.baseName(f.path), new Uint8Array(f.bytes), f.path));
      if (N.onClaudeRequest)
        N.onClaudeRequest(async () => {
          const r = await App.startClaude();
          UI.toast(r.ok ? 'Mode Claude activé (port ' + r.port + ').' : 'Mode Claude : ' + r.error, r.ok ? 'ok' : 'error', 5000);
        });
      N.onCloseRequest(async () => {
        if (!SR.store.dirty) return N.closeReply(true);
        const ok = await UI.confirm('Le projet n’est pas enregistré. Quitter quand même ?', { ok: 'Quitter sans enregistrer', danger: true });
        N.closeReply(ok);
      });
      const boot = await N.bootInfo();
      if (!boot.render && (App.settings.apiAuto || boot.claude || boot.headless)) {
        const r = await App.startClaude();
        if (!r.ok) UI.toast('Mode Claude : ' + r.error, 'error', 6000);
      }
      await refreshClaudeIndicator();
      if (!boot.headless) offerRecovery();
      startAutosave();
      N.rendererReady();
    }
    SR.ready = true;
    SR.bus.emit('ready');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
