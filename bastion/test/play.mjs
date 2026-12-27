// Partie pilotée dans un vrai navigateur, avec captures. node test/play.mjs <dossier> [largeur] [hauteur] [héros] [étapes]
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright'), [, , dir, w = 1440, h = 810, hero = 'simon', max = 40] = process.argv, port = 9000 + Math.floor(Math.random() * 900);
const srv = spawn('node', ['server.js'], { env: { ...process.env, PORT: port } }); await new Promise(r => srv.stdout.once('data', r));
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: +w, height: +h }, hasTouch: +w < 600 }); p.setDefaultTimeout(5000); const err = []; p.on('pageerror', e => err.push(e.stack || e.message)); p.on('console', m => m.type() === 'error' && err.push(m.text()));
let n = 0; const shot = async t => p.screenshot({ path: `${dir}/${String(n++).padStart(2, '0')}-${t}.png` });
try {
  await p.goto(`http://localhost:${port}/`); await p.waitForTimeout(900); await shot('titre'); await p.click('[data-a=solo]'); await p.click(`.liste [data-h=${hero}]`); await p.waitForTimeout(500); await shot('choix'); await p.click('[data-a=lancer]'); await p.waitForTimeout(700); await shot('bless');
  await p.evaluate(() => { __pb.opt.cine = 0; }); const st = () => p.evaluate(() => ({ ph: __pb.s && __pb.s.phase, v: __pb.V.phase, busy: __pb.busy, hold: __pb.V.hold })); const seen = {};
  for (let i = 0; i < +max; i++) {
    for (let k = 0; k < 60; k++) { const s = await st(); if (!s.busy) break; await p.waitForTimeout(100); } const s = await st(); if (!seen[s.ph]) { seen[s.ph] = 1; await p.waitForTimeout(350); await shot(s.ph); } if (['over', 'victory'].includes(s.ph)) break;
    const done = await p.evaluate(() => { const c = q => { const e = [...document.querySelectorAll(q)].find(x => !x.disabled && x.offsetParent !== null); if (e) { e.click(); return q; } }; return c('#over [data-a=choix]:not(:has(.on))') && c('#over [data-a=valider]') || c('#over [data-k=pick]') || c('#over [data-a=prend]') || c('#over [data-k=offer]') || (__pb.s.phase === 'map' ? c('.nd.ok') : __pb.s.phase === 'combat' ? '' : c('#screen [data-k=rw]') || c('#screen [data-k=bless]') || c('#screen [data-k=event]') || c('#screen [data-k=chest]') || c('#screen [data-k=rest]') || c('#screen [data-k=ready]')); });
    if (s.ph === 'combat' && !done) { // clic sur une carte puis sur l'ennemi, comme un joueur
      const a = await p.evaluate(() => { const s = __pb.s, e = [...document.querySelectorAll('#hand .card.ok')].filter(x => !x._out)[0]; if (!e || __pb.V.hold) return null; const r = e.getBoundingClientRect(), f = __pb.scene.all('foe').find(x => !x.dead && !x.gone); return { x: r.left + 24, y: r.top + 40, fx: f && f.cx * __pb.u, fy: f && f.cy * __pb.u, hand: s.players[0].c.hand.length, all: s.players[0].c.hand.map(c => c.u).join() }; });
      if (a) { await p.mouse.click(a.x, a.y); await p.waitForTimeout(60); if (!seen.sel) { seen.sel = 1; await p.waitForTimeout(300); await shot('selection'); } await p.mouse.click(a.fx, a.fy); await p.waitForTimeout(140); if (!seen.coup) { seen.coup = 1; await shot('coup'); } } else { await p.evaluate(() => { const e = document.querySelector('#fin [data-a=fin]'); e && !e.disabled && e.click(); }); if (!seen.foe) { seen.foe = 1; await p.waitForTimeout(700); await shot('ennemi'); } }
    }
    await p.waitForTimeout(80);
  }
  await shot('fin'); console.log(JSON.stringify(await p.evaluate(() => ({ phase: __pb.s.phase, etage: __pb.s.floor, pv: __pb.s.players[0].hp, cout: +__pb.scene.cost.toFixed(1), q: __pb.scene.q }))));
} catch (e) { console.log('ÉCHEC', e.message.slice(0, 400)); await shot('echec').catch(() => { }); } console.log(err.length ? 'ERREURS\n' + [...new Set(err)].slice(0, 8).join('\n') : 'aucune erreur console'); await b.close(); srv.kill();
