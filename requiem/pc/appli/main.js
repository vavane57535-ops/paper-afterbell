// Fenêtre de la version PC. Le jeu est dans le dossier jeu/, servi par une adresse interne sécurisée (micro et modules autorisés).
const { app, BrowserWindow, Menu, net, protocol, screen, shell } = require('electron'), path = require('node:path'), fs = require('node:fs'), { pathToFileURL } = require('node:url');
const arg = n => (process.argv.find(a => a.startsWith(`--${n}=`)) || '').slice(n.length + 3), memoire = () => path.join(app.getPath('userData'), 'fenetre.json'), JEU = path.join(__dirname, 'jeu');
for (const [k, v] of [['autoplay-policy', 'no-user-gesture-required'], ['disable-features', 'WebRtcHideLocalIpsWithMdns'], ['force_high_performance_gpu'], ['ignore-gpu-blocklist'], ['disable-background-timer-throttling'], ['disable-renderer-backgrounding'], ['disable-backgrounding-occluded-windows'], ['disable-component-update']]) app.commandLine.appendSwitch(k, v);
protocol.registerSchemesAsPrivileged([{ scheme: 'jeu', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true, corsEnabled: true, codeCache: true } }]);
Menu.setApplicationMenu(null); let f = null;
const lis = () => { try { return JSON.parse(fs.readFileSync(memoire(), 'utf8')); } catch { return {}; } };
const range = () => { try { const b = f.getNormalBounds(); fs.writeFileSync(memoire(), JSON.stringify({ w: b.width, h: b.height, max: f.isMaximized(), plein: f.isFullScreen() })); } catch { /* la fenêtre reprendra sa taille d'origine */ } };
function ouvre() {
  protocol.handle('jeu', r => { const p = path.normalize(path.join(JEU, decodeURIComponent(new URL(r.url).pathname))); return p.startsWith(JEU + path.sep) && fs.existsSync(p) ? net.fetch(pathToFileURL(p).toString()) : new Response('', { status: 404 }); });
  const m = lis(), z = screen.getPrimaryDisplay().workAreaSize; f = new BrowserWindow({ width: Math.min(m.w || 1440, z.width), height: Math.min(m.h || 860, z.height), minWidth: 800, minHeight: 460, center: true, show: false, fullscreen: m.plein ?? false, title: 'Paper Requiem', backgroundColor: '#0b0812', icon: path.join(__dirname, 'icone.png'), webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true, spellcheck: false, backgroundThrottling: false } }); if (m.max) f.maximize();
  const w = f.webContents, permis = new Set(['media', 'fullscreen', 'pointerLock', 'clipboard-sanitized-write', 'speaker-selection']); w.session.setSpellCheckerEnabled(false); w.session.setPermissionRequestHandler((_, p, ok) => ok(permis.has(p))); w.session.setPermissionCheckHandler((_, p) => permis.has(p));
  w.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; }); w.on('will-navigate', e => e.preventDefault());
  w.on('before-input-event', (e, k) => { if (k.type !== 'keyDown') return; if (k.key === 'F11' || (k.alt && k.key === 'Enter')) { f.setFullScreen(!f.isFullScreen()); e.preventDefault(); } else if (k.control && k.shift && k.key.toLowerCase() === 'i') w.toggleDevTools(); else if (k.control && ['w', 'r'].includes(k.key.toLowerCase())) e.preventDefault(); });
  f.once('ready-to-show', () => f.show()); f.on('close', range); f.on('closed', () => { f = null; }); const q = arg('requete'); f.loadURL('jeu://app/index.html' + (q ? '?' + q : '')); // --requete= : pour les tests
}
if (!app.requestSingleInstanceLock() && !arg('requete')) app.quit();
else { app.on('second-instance', () => { if (f) { if (f.isMinimized()) f.restore(); f.focus(); } }); app.whenReady().then(ouvre); app.on('window-all-closed', () => app.quit()); }
