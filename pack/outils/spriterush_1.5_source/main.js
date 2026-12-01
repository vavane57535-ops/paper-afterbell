/* SpriteRush — Electron main process.
   - Desktop window (French UI in app/index.html)
   - "Mode Claude": local HTTP API on 127.0.0.1 (token protected) that forwards commands to the app
   - Headless mode for automation:  SpriteRush.exe --headless [--port 7861] [--token xyz]
   - One-shot render:               SpriteRush.exe --render projet.srush --out film.mp4 [--scale 4] [--format mp4|webm|gif|png]
*/
'use strict';
const { app, BrowserWindow, ipcMain, dialog, shell, Menu, screen } = require('electron');
const path = require('path');
const fs = require('fs');
const fsp = fs.promises;
const http = require('http');
const os = require('os');
const crypto = require('crypto');

const VERSION = require('./package.json').version;
const APP_DIR = path.join(__dirname, 'app');

/* ---------- command line ---------- */
function parseArgs(argv, cwd) {
  const a = { files: [] };
  const args = argv.slice(app.isPackaged ? 1 : 2);
  const resolve = (p) => (cwd ? path.resolve(cwd, p) : path.resolve(p));
  for (let i = 0; i < args.length; i++) {
    const s = args[i];
    const next = () => args[++i];
    if (s === '--headless') a.headless = true;
    else if (s === '--claude') a.claude = true;
    else if (s === '--port') a.port = Number(next());
    else if (s === '--token') a.token = next();
    else if (s === '--render') a.render = next();
    else if (s === '--out') a.out = next();
    else if (s === '--scale') a.scale = Number(next());
    else if (s === '--format') a.format = next();
    else if (s === '--help' || s === '-h') a.help = true;
    else if (!s.startsWith('-') && fs.existsSync(resolve(s))) a.files.push(resolve(s));
  }
  return a;
}
const ARGS = parseArgs(process.argv);
const BACKGROUND = !!(ARGS.headless || ARGS.render);

if (ARGS.help) {
  process.stdout.write(
    'SpriteRush ' + VERSION + '\n' +
      '  SpriteRush.exe [fichier.srush|image]\n' +
      '  SpriteRush.exe --claude                 ouvre l’appli avec le Mode Claude actif\n' +
      '  SpriteRush.exe --headless [--port N] [--token T]   API sans fenêtre\n' +
      '  SpriteRush.exe --render projet.srush --out film.mp4 [--scale 4] [--format mp4|webm|gif|png]\n'
  );
  app.exit(0);
}

app.setName('SpriteRush');
if (process.platform === 'linux') app.commandLine.appendSwitch('no-sandbox');

/* ---------- settings ---------- */
const settingsFile = () => path.join(app.getPath('userData'), 'settings.json');
function readSettings() {
  try {
    return JSON.parse(fs.readFileSync(settingsFile(), 'utf8'));
  } catch (e) {
    return {};
  }
}
function writeSettings(s) {
  try {
    fs.mkdirSync(path.dirname(settingsFile()), { recursive: true });
    fs.writeFileSync(settingsFile(), JSON.stringify(s, null, 2));
  } catch (e) {
    console.error('settings', e);
  }
}
function exportsDir() {
  const s = readSettings();
  return s.exportDir || path.join(app.getPath('documents'), 'SpriteRush');
}
function resolveUserPath(p) {
  if (!p) throw new Error('Chemin vide');
  p = String(p);
  if (p.startsWith('~')) p = path.join(os.homedir(), p.slice(1));
  if (!path.isAbsolute(p)) p = path.join(exportsDir(), p);
  return path.normalize(p);
}
// mkdir -p with a hard limit (Node's recursive mkdir can spin forever on some file systems)
async function ensureDir(dir) {
  const todo = [];
  let d = path.resolve(dir);
  for (let i = 0; i < 128; i++) {
    let st = null;
    try {
      st = await fsp.stat(d);
    } catch (e) {
      if (e.code !== 'ENOENT') throw e;
    }
    if (st) {
      if (!st.isDirectory()) throw Object.assign(new Error(d + ' n’est pas un dossier'), { code: 'ENOTDIR' });
      break;
    }
    todo.unshift(d);
    const up = path.dirname(d);
    if (up === d) break;
    d = up;
  }
  for (const t of todo) {
    try {
      await fsp.mkdir(t);
    } catch (e) {
      if (e.code !== 'EEXIST') throw e;
    }
  }
}
// readable French reasons for the usual file errors
function fsError(e, p) {
  const why = {
    EACCES: 'accès refusé', EPERM: 'accès refusé ou fichier ouvert dans un autre programme', ENOENT: 'dossier ou fichier introuvable',
    ENOSPC: 'disque plein', EROFS: 'disque en lecture seule', EBUSY: 'fichier ouvert dans un autre programme',
    ENOTDIR: 'chemin invalide', EISDIR: 'c’est un dossier, pas un fichier', ENAMETOOLONG: 'chemin trop long',
  }[e && e.code];
  return new Error(why ? why + ' (' + p + ')' : String((e && e.message) || e));
}

/* ---------- window ---------- */
let win = null;
let dirty = false;
let forceClose = false;
let rendererReady = null;
let rendererReadyResolve = null;

function createWindow() {
  rendererReady = new Promise((r) => (rendererReadyResolve = r));
  const s = readSettings();
  let b = s.bounds || {};
  const wa = screen.getPrimaryDisplay().workAreaSize;
  if (b.x != null && b.y != null) {
    const visible = screen.getAllDisplays().some((d) => {
      const r = d.workArea;
      return b.x + 80 < r.x + r.width && b.x + (b.width || 800) - 80 > r.x && b.y >= r.y - 10 && b.y + 40 < r.y + r.height;
    });
    if (!visible) b = { width: b.width, height: b.height };
  }
  win = new BrowserWindow({
    width: b.width || Math.min(1480, wa.width),
    height: b.height || Math.min(920, wa.height),
    x: b.x, y: b.y,
    minWidth: 1024, minHeight: 640,
    show: false,
    backgroundColor: '#1c1930',
    title: 'SpriteRush',
    icon: path.join(APP_DIR, 'assets', 'icons', 'icon.png'),
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      backgroundThrottling: false,
      spellcheck: false,
      autoplayPolicy: 'no-user-gesture-required',
    },
  });
  Menu.setApplicationMenu(null);
  win.loadFile(path.join(APP_DIR, 'index.html'));
  if (!BACKGROUND) {
    win.once('ready-to-show', () => {
      if (s.maximized || (!b.width && wa.width < 1500)) win.maximize();
      win.show();
    });
  }
  win.webContents.on('before-input-event', (e, input) => {
    if (input.type === 'keyDown' && (input.key === 'F12' || (input.control && input.shift && input.key.toLowerCase() === 'i'))) win.webContents.toggleDevTools();
    if (input.type === 'keyDown' && input.control && (input.key === '=' || input.key === '+' || input.key === '-' || input.key === '0') && !input.shift) {
      // keep Ctrl+/- free for the app: no page zoom
      e.preventDefault();
    }
  });
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:/.test(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (e) => e.preventDefault());
  win.on('close', (e) => {
    if (!win.isMinimized()) {
      const st = readSettings();
      st.maximized = win.isMaximized();
      if (!st.maximized) st.bounds = win.getBounds();
      writeSettings(st);
    }
    if (!forceClose && dirty && !BACKGROUND) {
      e.preventDefault();
      win.webContents.send('close:request');
    }
  });
  win.on('closed', () => {
    win = null;
    stopApi();
  });
  win.webContents.on('render-process-gone', (e, d) => {
    console.error('renderer gone', d);
    if (BACKGROUND) app.exit(3);
  });
}

/* ---------- IPC ---------- */
ipcMain.handle('dlg:open', async (e, o) => {
  o = o || {};
  const r = await dialog.showOpenDialog(win, { properties: ['openFile'].concat(o.multi ? ['multiSelections'] : []), filters: o.filters });
  if (r.canceled) return [];
  return Promise.all(r.filePaths.map(async (p) => ({ name: path.basename(p), path: p, bytes: await fsp.readFile(p) })));
});
ipcMain.handle('dlg:save', async (e, o) => {
  o = o || {};
  const def = o.defaultPath ? path.join(exportsDir(), path.basename(o.defaultPath)) : exportsDir();
  await ensureDir(exportsDir()).catch(() => {});
  const r = await dialog.showSaveDialog(win, { defaultPath: def, filters: o.filters });
  return r.canceled ? null : r.filePath;
});
ipcMain.handle('dlg:folder', async (e, o) => {
  await ensureDir(exportsDir()).catch(() => {});
  const r = await dialog.showOpenDialog(win, { title: (o && o.title) || 'Choisir un dossier', defaultPath: exportsDir(), properties: ['openDirectory', 'createDirectory'] });
  return r.canceled ? null : r.filePaths[0];
});
ipcMain.handle('fs:read', async (e, p) => {
  const full = resolveUserPath(p);
  try {
    return await fsp.readFile(full);
  } catch (err) {
    throw fsError(err, full);
  }
});
ipcMain.handle('fs:write', async (e, p, data) => {
  const full = resolveUserPath(p);
  try {
    await ensureDir(path.dirname(full));
    await fsp.writeFile(full, typeof data === 'string' ? data : Buffer.from(data));
  } catch (err) {
    throw fsError(err, full);
  }
  return full;
});
ipcMain.handle('fs:asset', async (e, rel) => {
  const full = path.normalize(path.join(APP_DIR, rel));
  if (!full.startsWith(APP_DIR)) throw new Error('Chemin interdit');
  return fsp.readFile(full);
});
ipcMain.handle('app:paths', async () => ({ exports: exportsDir(), userData: app.getPath('userData'), documents: app.getPath('documents'), app: APP_DIR }));
ipcMain.handle('settings:get', async () => readSettings());
ipcMain.handle('settings:set', async (e, s) => {
  const cur = readSettings();
  writeSettings(Object.assign(cur, s));
  return true;
});
ipcMain.handle('boot:info', async () => ({ headless: !!ARGS.headless, render: !!ARGS.render, claude: !!ARGS.claude, version: VERSION, platform: process.platform }));
ipcMain.on('renderer:ready', () => rendererReadyResolve && rendererReadyResolve());
ipcMain.on('win:title', (e, t) => win && win.setTitle(String(t)));
ipcMain.on('win:dirty', (e, d) => (dirty = !!d));
ipcMain.on('close:reply', (e, ok) => {
  if (ok && win) {
    forceClose = true;
    win.close();
  }
});
ipcMain.handle('shell:show', async (e, p) => shell.showItemInFolder(resolveUserPath(p)));
const autosaveFile = () => path.join(app.getPath('userData'), 'autosave.srush');
ipcMain.handle('autosave:write', async (e, data) => fsp.writeFile(autosaveFile(), data));
ipcMain.handle('autosave:info', async () => {
  try {
    const st = await fsp.stat(autosaveFile());
    return { exists: true, mtime: st.mtimeMs };
  } catch (e) {
    return { exists: false };
  }
});
ipcMain.handle('autosave:read', async () => fsp.readFile(autosaveFile()));
ipcMain.handle('autosave:clear', async () => fsp.unlink(autosaveFile()).catch(() => {}));

/* ---------- Mode Claude: local HTTP API ---------- */
let server = null;
let apiInfo = { running: false, port: null };
let seq = 0;
const pending = new Map();

ipcMain.on('api:res', (e, id, payload) => {
  const p = pending.get(id);
  if (!p) return;
  clearTimeout(p.timer);
  pending.delete(id);
  p.resolve(payload);
});
async function forward(body) {
  if (!win) return { ok: false, error: 'Fenêtre fermée' };
  await rendererReady;
  return new Promise((resolve) => {
    const id = ++seq;
    const timer = setTimeout(() => {
      pending.delete(id);
      resolve({ ok: false, error: 'Délai dépassé' });
    }, 60 * 60 * 1000);
    pending.set(id, { resolve, timer });
    win.webContents.send('api:req', { id, body });
  });
}
function sendJson(res, code, obj) {
  const s = JSON.stringify(obj);
  res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(s);
}
function readBody(req, limit) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let n = 0;
    req.on('data', (c) => {
      n += c.length;
      if (n > limit) {
        reject(new Error('Requête trop grosse'));
        req.destroy();
      } else chunks.push(c);
    });
    req.on('end', () => resolve(Buffer.concat(chunks).toString('utf8')));
    req.on('error', reject);
  });
}
function apiInfoFile() {
  return path.join(app.getPath('userData'), 'api.json');
}
function stopApi() {
  if (server) {
    try {
      server.close();
    } catch (e) {}
    server = null;
  }
  apiInfo = { running: false, port: null };
  fs.promises.unlink(apiInfoFile()).catch(() => {});
}
function startApi(port, token) {
  stopApi();
  port = Number(port) || 7861;
  return new Promise((resolve) => {
    const srv = http.createServer(async (req, res) => {
      try {
        const host = String(req.headers.host || '');
        if (!/^(127\.0\.0\.1|localhost)(:\d+)?$/i.test(host)) return sendJson(res, 403, { ok: false, error: 'Hôte refusé' });
        const url = new URL(req.url, 'http://127.0.0.1');
        if (url.pathname === '/ping') return sendJson(res, 200, { ok: true, app: 'SpriteRush', version: VERSION });
        const auth = String(req.headers.authorization || '').replace(/^Bearer\s+/i, '');
        const tok = auth || url.searchParams.get('token') || String(req.headers['x-token'] || '');
        if (!token || tok !== token) return sendJson(res, 401, { ok: false, error: 'Jeton invalide ou manquant (en-tête Authorization: Bearer <jeton>)' });
        if (req.method === 'GET' && (url.pathname === '/' || url.pathname === '/help')) return sendJson(res, 200, await forward({ cmd: 'help' }));
        if (req.method === 'GET' && (url.pathname === '/frame' || url.pathname === '/strip')) {
          const q = Object.fromEntries(url.searchParams.entries());
          delete q.token;
          for (const k of Object.keys(q)) if (/^-?\d+(\.\d+)?$/.test(q[k])) q[k] = Number(q[k]);
          const r = await forward({ cmd: url.pathname === '/frame' ? 'render.frame' : 'render.strip', args: q });
          if (!r.ok || !r.result || !r.result.dataUrl) return sendJson(res, 400, r);
          const b64 = r.result.dataUrl.slice(r.result.dataUrl.indexOf(',') + 1);
          res.writeHead(200, { 'Content-Type': 'image/png', 'Cache-Control': 'no-store' });
          return res.end(Buffer.from(b64, 'base64'));
        }
        if (req.method === 'POST' && url.pathname === '/api') {
          const raw = await readBody(req, 400 * 1024 * 1024);
          let body;
          try {
            body = JSON.parse(raw);
          } catch (e) {
            return sendJson(res, 400, { ok: false, error: 'JSON invalide : ' + e.message });
          }
          const cmds = Array.isArray(body) ? body : [body];
          const qi = cmds.findIndex((c) => c && c.cmd === 'app.quit');
          if (qi >= 0) {
            // run what comes before "app.quit", answer, then quit
            const before = qi > 0 ? await forward(cmds.slice(0, qi)) : [];
            const bye = { ok: true, cmd: 'app.quit', result: 'bye' };
            sendJson(res, 200, Array.isArray(body) ? [].concat(before, [bye]) : bye);
            setTimeout(() => {
              forceClose = true;
              app.quit();
            }, 150);
            return;
          }
          return sendJson(res, 200, await forward(body));
        }
        sendJson(res, 404, { ok: false, error: 'Utilise POST /api, GET /help, GET /frame?f=..&scale=.., GET /strip?from=..&to=..' });
      } catch (e) {
        sendJson(res, 500, { ok: false, error: String(e.message || e) });
      }
    });
    srv.on('error', (e) => resolve({ ok: false, error: e.code === 'EADDRINUSE' ? 'le port ' + port + ' est déjà utilisé (change-le dans Paramètres)' : e.message }));
    srv.listen(port, '127.0.0.1', () => {
      server = srv;
      apiInfo = { running: true, port };
      fs.promises
        .writeFile(apiInfoFile(), JSON.stringify({ url: 'http://127.0.0.1:' + port, port, token, pid: process.pid, headless: !!ARGS.headless, version: VERSION }, null, 2))
        .catch(() => {});
      resolve({ ok: true, port });
    });
  });
}
ipcMain.handle('api:start', async (e, o) => {
  const s = readSettings();
  const port = ARGS.port || (o && o.port) || s.apiPort || 7861;
  const token = ARGS.token || (o && o.token) || s.apiToken;
  if (!token) return { ok: false, error: 'aucun jeton' };
  const r = await startApi(port, token);
  if (r.ok && BACKGROUND) process.stdout.write('SPRITERUSH_API http://127.0.0.1:' + port + ' token=' + token + '\n');
  if (!r.ok && ARGS.headless) {
    process.stderr.write('SPRITERUSH_API_ERROR ' + r.error + '\n');
    setTimeout(() => app.exit(2), 50);
  }
  return r;
});
ipcMain.handle('api:stop', async () => stopApi());
ipcMain.handle('api:status', async () => apiInfo);

/* ---------- lifecycle ---------- */
function sendFiles(files) {
  for (const f of files) {
    fsp.readFile(f).then((bytes) => win && win.webContents.send('open:file', { path: f, bytes })).catch(() => {});
  }
}

// one window only: a second launch hands its files / --claude to the running app and quits
const PRIMARY = BACKGROUND || app.requestSingleInstanceLock();
if (!PRIMARY) {
  app.quit();
} else if (!BACKGROUND) {
  app.on('second-instance', (e, argv, workingDirectory) => {
    if (win) {
      if (win.isMinimized()) win.restore();
      win.focus();
      const a = parseArgs(argv, workingDirectory);
      if (a.files.length) sendFiles(a.files);
      if (a.claude) win.webContents.send('app:claude');
    }
  });
}

app.whenReady().then(async () => {
  if (!PRIMARY) return;
  createWindow();
  await rendererReady;
  if (ARGS.files.length && !BACKGROUND) sendFiles(ARGS.files);
  if (ARGS.render) {
    const out = ARGS.out || ARGS.render.replace(/\.srush$/i, '') + '.' + (ARGS.format || 'mp4');
    const r = await forward([
      { cmd: 'project.open', args: { path: path.resolve(ARGS.render) } },
      { cmd: 'export.video', args: { out: path.resolve(out), scale: ARGS.scale, format: ARGS.format } },
    ]);
    process.stdout.write(JSON.stringify(r, null, 1) + '\n');
    const ok = Array.isArray(r) && r.every((x) => x.ok);
    app.exit(ok ? 0 : 1);
  }
});
app.on('window-all-closed', () => app.quit());
