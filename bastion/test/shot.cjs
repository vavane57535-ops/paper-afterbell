// node test/shot.cjs <url relative> <sortie.png> [largeur] [hauteur] : capture d'une page de test
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' }, root = path.join(__dirname, '..');
(async () => { const s = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: +process.argv[4] || 1280, height: +process.argv[5] || 760 } }); p.on('console', m => m.type() === 'error' && console.log('console:', m.text())); p.on('pageerror', e => console.log('erreur:', e.message));
  await p.goto(`http://localhost:${s.address().port}/${process.argv[2]}`); await p.waitForTimeout(700); await p.screenshot({ path: process.argv[3], fullPage: true }); await b.close(); s.close(); })();
