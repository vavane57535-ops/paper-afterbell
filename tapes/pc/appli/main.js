// Fenêtre de la version PC. Le jeu est dans le dossier jeu/, servi par une adresse interne. Il ne contacte jamais Internet.
const { app, BrowserWindow, Menu, ipcMain, net, protocol, screen, session } = require('electron'), path = require('node:path'), fs = require('node:fs'), { pathToFileURL } = require('node:url');
const arg = n => (process.argv.find(a => a.startsWith(`--${n}=`)) || '').slice(n.length + 3), memoire = () => path.join(app.getPath('userData'), 'fenetre.json'), JEU = path.join(__dirname, 'jeu'), MUSIQUE = path.join(path.dirname(process.execPath), 'Musique de la peluche');
for (const [k, v] of [['autoplay-policy', 'no-user-gesture-required'], ['force_high_performance_gpu'], ['ignore-gpu-blocklist'], ['disable-component-update'], ['disable-background-networking']]) app.commandLine.appendSwitch(k, v);
protocol.registerSchemesAsPrivileged([{ scheme: 'jeu', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true, corsEnabled: true, codeCache: true } }]);
Menu.setApplicationMenu(null); let f = null;
const lis = () => { try { return JSON.parse(fs.readFileSync(memoire(), 'utf8')); } catch { return {}; } };
const range = () => { try { const b = f.getNormalBounds(); fs.writeFileSync(memoire(), JSON.stringify({ w: b.width, h: b.height, max: f.isMaximized(), plein: f.isFullScreen() })); } catch { /* la fenêtre reprendra sa taille d'origine */ } };
// le morceau que le joueur a posé à côté du jeu : le plus récent, s'il y en a plusieurs
const morceau = () => { try { return fs.readdirSync(MUSIQUE).filter(n => /\.(mp3|mp4|m4a|aac|ogg|oga|opus|wav|flac|webm|mov)$/i.test(n)).map(nom => { const s = fs.statSync(path.join(MUSIQUE, nom)); return { nom, taille: s.isFile() ? s.size : 0, date: Math.max(s.mtimeMs, s.birthtimeMs) }; }).filter(m => m.taille > 0 && m.taille < 4e8).sort((a, b) => b.date - a.date)[0] || {}; } catch { return {}; } };
function ouvre() {
  const s = session.defaultSession; s.setSpellCheckerEnabled(false); s.setSpellCheckerLanguages([]); s.webRequest.onBeforeRequest({ urls: ['http://*/*', 'https://*/*', 'ws://*/*', 'wss://*/*'] }, (_, ok) => ok({ cancel: true }));
  protocol.handle('jeu', r => { const u = new URL(r.url); if (u.pathname === '/ma-musique') { const m = morceau(); return u.search === '?info' ? Response.json(m) : m.nom ? net.fetch(pathToFileURL(path.join(MUSIQUE, m.nom)).toString()) : new Response('', { status: 404 }); } const p = path.normalize(path.join(JEU, decodeURIComponent(u.pathname))); return p.startsWith(JEU + path.sep) && fs.existsSync(p) ? net.fetch(pathToFileURL(p).toString()) : new Response('', { status: 404 }); });
  const m = lis(), z = screen.getPrimaryDisplay().workAreaSize; f = new BrowserWindow({ width: Math.min(m.w || 1440, z.width), height: Math.min(m.h || 860, z.height), minWidth: 800, minHeight: 460, center: true, show: false, fullscreen: m.plein ?? false, title: 'The Kaatieverse Tapes', backgroundColor: '#000000', icon: path.join(__dirname, 'icone.png'), webPreferences: { preload: path.join(__dirname, 'pont.js'), contextIsolation: true, nodeIntegration: false, sandbox: true, spellcheck: false } }); if (m.max) f.maximize();
  const w = f.webContents, permis = new Set(['fullscreen', 'pointerLock', 'keyboardLock']); s.setPermissionRequestHandler((_, p, ok) => ok(permis.has(p))); s.setPermissionCheckHandler((_, p) => permis.has(p));
  w.setWindowOpenHandler(() => ({ action: 'deny' })); w.on('will-navigate', e => e.preventDefault());
  w.on('before-input-event', (e, k) => { if (k.type !== 'keyDown') return; if (k.key === 'F11' || (k.alt && k.key === 'Enter')) { f.setFullScreen(!f.isFullScreen()); e.preventDefault(); } else if (k.control && ['w', 'r', 'q'].includes(k.key.toLowerCase())) e.preventDefault(); }); // Ctrl sert à s'accroupir : Ctrl+W ne doit jamais fermer la partie
  f.once('ready-to-show', () => f.show()); f.on('close', range); f.on('closed', () => { f = null; }); const q = arg('requete'); f.loadURL('jeu://app/index.html' + (q ? '?' + q : '')); // --requete= : pour les tests
}
ipcMain.on('quitte', () => f?.close());
if (!app.requestSingleInstanceLock() && !arg('requete')) app.quit();
else { app.on('second-instance', () => { if (f) { if (f.isMinimized()) f.restore(); f.focus(); } }); app.whenReady().then(ouvre); app.on('window-all-closed', () => app.quit()); }
