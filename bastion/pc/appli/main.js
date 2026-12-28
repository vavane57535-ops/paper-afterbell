// Fenêtre de la version PC. Le jeu lui-même est dans index.html, fabriqué par pc/build.mjs.
const { app, BrowserWindow, Menu, screen, shell } = require('electron'), path = require('node:path'), fs = require('node:fs');
const arg = n => (process.argv.find(a => a.startsWith(`--${n}=`)) || '').slice(n.length + 3), memoire = () => path.join(app.getPath('userData'), 'fenetre.json');
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
app.commandLine.appendSwitch('disable-features', 'WebRtcHideLocalIpsWithMdns'); // un PC et un téléphone sur le même Wi-Fi se trouvent directement
Menu.setApplicationMenu(null);
let f = null;
const lis = () => { try { return JSON.parse(fs.readFileSync(memoire(), 'utf8')); } catch { return {}; } };
const range = () => { try { const [w, h] = f.isMaximized() || f.isFullScreen() ? [f.getNormalBounds().width, f.getNormalBounds().height] : f.getSize(); fs.writeFileSync(memoire(), JSON.stringify({ w, h, max: f.isMaximized(), plein: f.isFullScreen() })); } catch { /* sans mémoire, la fenêtre reprend sa taille d'origine */ } };
function ouvre() {
  const m = lis(), z = screen.getPrimaryDisplay().workAreaSize;
  f = new BrowserWindow({ width: Math.min(m.w || 1280, z.width), height: Math.min(m.h || 760, z.height), minWidth: 720, minHeight: 420, center: true, show: false, fullscreen: !!m.plein, title: 'Paper Bastion', backgroundColor: '#1b1530', icon: path.join(__dirname, 'icone.png'),
    webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true, spellcheck: false, backgroundThrottling: false } }); // réduite, la fenêtre de l'hôte continue de faire tourner la partie
  if (m.max) f.maximize();
  const w = f.webContents, permis = new Set(['fullscreen', 'clipboard-sanitized-write']);
  w.session.setSpellCheckerEnabled(false); w.session.setPermissionRequestHandler((_, p, ok) => ok(permis.has(p))); w.session.setPermissionCheckHandler((_, p) => permis.has(p));
  w.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; }); w.on('will-navigate', e => e.preventDefault());
  w.on('before-input-event', (e, k) => { if (k.type !== 'keyDown') return; if (k.key === 'F11' || (k.alt && k.key === 'Enter')) { f.setFullScreen(!f.isFullScreen()); e.preventDefault(); } else if (k.control && k.shift && k.key.toLowerCase() === 'i') w.toggleDevTools(); });
  f.once('ready-to-show', () => f.show()); f.on('close', range); f.on('closed', () => { f = null; });
  const pairs = arg('pairs'); f.loadFile('index.html', pairs ? { search: 'pairs=' + pairs } : {}); // --pairs=hôte:port : relais local, pour les tests
}
if (!app.requestSingleInstanceLock()) app.quit();
else { app.on('second-instance', () => { if (f) { if (f.isMinimized()) f.restore(); f.focus(); } }); app.whenReady().then(ouvre); app.on('window-all-closed', () => app.quit()); }
