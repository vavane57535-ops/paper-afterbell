// Serveur optionnel : sert le jeu et relaie les salons. « npm install && npm start », puis http://localhost:8080
// Il ne connaît pas les règles : l'hôte du salon fait tourner la partie, le serveur ne fait que passer les messages.
import http from 'node:http';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { WebSocketServer } from 'ws';

const root = path.dirname(fileURLToPath(import.meta.url)), PORT = +process.env.PORT || 8080;
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.woff2': 'font/woff2', '.txt': 'text/plain; charset=utf-8' };
const PUBLIC = /^\/(index\.html|(js|css|vendor)\/([\w-]+\/)?[\w.-]+)$/;
const server = http.createServer(async (req, res) => {
  let p; try { p = decodeURIComponent(new URL(req.url, 'http://x').pathname); } catch (e) { res.writeHead(400).end(); return; }
  if (p === '/api/bastion') { res.writeHead(200, { 'content-type': 'text/plain', 'cache-control': 'no-store' }).end('paper-bastion'); return; }
  if (p === '/') p = '/index.html'; if (!PUBLIC.test(p)) { res.writeHead(404).end('Introuvable'); return; }
  try { const d = await readFile(path.join(root, p)); res.writeHead(200, { 'content-type': TYPES[path.extname(p)] || 'application/octet-stream', 'cache-control': 'no-cache' }).end(d); } catch (e) { res.writeHead(404).end('Introuvable'); }
});

const rooms = new Map(); // code → { host, guests: Map(cid → ws) }
const send = (ws, d) => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(d)); };
const wss = new WebSocketServer({ server, path: '/ws', maxPayload: 1 << 20 });
wss.on('connection', ws => {
  let room = null, code = null, cid = null, n = 0; ws.live = true; ws.on('pong', () => ws.live = true); ws.on('error', () => { });
  const flood = setInterval(() => n = 0, 1000);
  ws.on('message', raw => {
    if (++n > 120) { ws.close(); return; } let d; try { d = JSON.parse(raw); } catch (e) { return; } if (!d || typeof d !== 'object') return;
    if (!room) {
      code = String(d.code || '').toUpperCase(); if (!/^[A-Z0-9]{5}$/.test(code)) return send(ws, { t: 'err', c: 'nohost' });
      if (d.t === 'host') { const r = rooms.get(code); if (r && r.host.readyState === 1) return send(ws, { t: 'err', c: 'taken' }); if (rooms.size > 5000) return send(ws, { t: 'err', c: 'offline' }); room = { host: ws, guests: new Map() }; rooms.set(code, room); send(ws, { t: 'hosted' }); }
      else if (d.t === 'join') { const r = rooms.get(code); if (!r) return send(ws, { t: 'err', c: 'nohost' }); cid = String(d.cid || '').slice(0, 24); if (!cid) return; const old = r.guests.get(cid); if (!old && r.guests.size >= 8) return send(ws, { t: 'err', c: 'full' }); room = r; r.guests.set(cid, ws); if (old) old.close(); send(ws, { t: 'joined' }); }
      return;
    }
    if (ws === room.host) { if (d.t === 'to') send(room.guests.get(d.to), { t: 'msg', d: d.d }); else if (d.t === 'all') { const s = JSON.stringify({ t: 'msg', d: d.d }); for (const g of room.guests.values()) if (g.readyState === 1) g.send(s); } else if (d.t === 'kick') { const g = room.guests.get(d.to); send(g, { t: 'kicked' }); if (g) g.close(); } }
    else if (d.t === 'msg') send(room.host, { t: 'msg', from: cid, d: d.d });
  });
  ws.on('close', () => {
    clearInterval(flood); if (!room) return;
    if (ws === room.host) { if (rooms.get(code) === room) rooms.delete(code); for (const g of room.guests.values()) { send(g, { t: 'nohost' }); g.close(); } }
    else if (room.guests.get(cid) === ws) { room.guests.delete(cid); send(room.host, { t: 'left', from: cid }); }
  });
});
setInterval(() => { for (const ws of wss.clients) { if (!ws.live) { ws.terminate(); continue; } ws.live = false; ws.ping(); } }, 20000).unref();
server.listen(PORT, () => console.log(`Paper Bastion : http://localhost:${server.address().port}`));
