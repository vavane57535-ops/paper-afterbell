// Réseau. L'hôte fait autorité : il reçoit les actions et diffuse { état, événements }.
// Deux transports : serveur WebSocket (server.js) si la page en vient, sinon pair à pair avec PeerJS.
const ALPHA = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', PRE = 'paperbastion-v2-';
export const newCode = () => Array.from(crypto.getRandomValues(new Uint8Array(5)), b => ALPHA[b % ALPHA.length]).join('');
export const cleanCode = s => String(s || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 5);
const ERR = { full: 'Ce salon est complet.', nohost: 'Aucun salon avec ce code. Vérifie les lettres, ou demande à l’hôte de rouvrir son salon.', offline: 'Le service de mise en relation est injoignable. Vérifie ta connexion, puis réessaie.', taken: 'Ce code est déjà pris.', direct: 'Le salon existe, mais la connexion directe entre vos deux réseaux ne passe pas. Mettez-vous tous les deux en wifi, ou laisse l’autre créer le salon.', blocked: 'Cette version se joue seul : la page n’a pas le droit de se connecter à d’autres joueurs. Le jeu à plusieurs marche depuis la version hébergée sur le web.' };
export const errText = c => ERR[c] || ERR.offline;

let mode = null; // 'ws' | 'peer'
export async function detect() {
  if (mode) return mode; const q = new URLSearchParams(location.search).get('reseau'); if (q === 'ws' || q === 'peer') return mode = q;
  if (location.protocol === 'file:') return mode = 'peer';
  try { const c = new AbortController(), t = setTimeout(() => c.abort(), 2500), r = await fetch('api/bastion', { signal: c.signal, cache: 'no-store' }); clearTimeout(t); if (r.ok && (await r.text()).trim() === 'paper-bastion') return mode = 'ws'; } catch (e) { }
  return mode = 'peer';
}
function lib() { return window.Peer ? Promise.resolve() : new Promise((ok, no) => { const s = document.createElement('script'); s.src = 'vendor/peerjs.min.js'; s.onload = () => window.Peer ? ok() : no(new Error('blocked')); s.onerror = () => no(new Error('blocked')); document.head.append(s); }); }
const peerOpts = () => { const q = new URLSearchParams(location.search).get('pairs'); const o = { debug: 0, config: { iceServers: [{ urls: 'stun:stun.l.google.com:19302' }, { urls: 'stun:stun.cloudflare.com:3478' }, { urls: ['turn:eu-0.turn.peerjs.com:3478', 'turn:us-0.turn.peerjs.com:3478'], username: 'peerjs', credential: 'peerjsp' }] } }; if (q) { const [h, p] = q.split(':'); Object.assign(o, { host: h, port: +p || 443, path: '/', secure: +p === 443 || !p }); } return o; }; // ?pairs=hôte:port pour un PeerServer à soi

/* Hôte : on(evt, …) → 'join'(cid, hello), 'msg'(cid, m), 'leave'(cid), 'state'(texte) */
export async function host(code, on) {
  const m = await detect(), links = new Map(); // cid → { send, close }
  if (m === 'ws') {
    let ws, dead = 0, tries = 0; const open = first => new Promise((ok, no) => {
      ws = new WebSocket(location.href.replace(/^http/, 'ws').replace(/[?#].*$/, '').replace(/[^/]*$/, '') + 'ws'); const T = setTimeout(() => { ws.close(); no(new Error('offline')); }, 9000);
      ws.onopen = () => ws.send(JSON.stringify({ t: 'host', code }));
      ws.onmessage = e => { const d = JSON.parse(e.data); if (d.t === 'hosted') { clearTimeout(T); tries = 0; on('state', ''); ok(); } else if (d.t === 'err') { clearTimeout(T); no(new Error(d.c)); } else if (d.t === 'msg') { const cid = d.from; if (d.d && d.d.t === 'hello') { links.set(cid, { send: x => ws.readyState === 1 && ws.send(JSON.stringify({ t: 'to', to: cid, d: x })), close: () => ws.send(JSON.stringify({ t: 'kick', to: cid })) }); if (on('join', cid, d.d) === false) links.delete(cid); } else if (links.has(cid)) on('msg', cid, d.d); } else if (d.t === 'left' && links.delete(d.from)) on('leave', d.from); };
      ws.onclose = () => { clearTimeout(T); if (dead) return; for (const c of [...links.keys()]) { links.delete(c); on('leave', c); } on('state', 'Connexion perdue, nouvelle tentative…'); setTimeout(() => dead || open().catch(() => { }), Math.min(8000, 800 * 2 ** tries++)); if (first) no(new Error('offline')); };
    });
    await open(1);
    return { kind: 'ws', all: d => links.forEach(l => l.send(d)), to: (c, d) => links.get(c) && links.get(c).send(d), kick: c => links.get(c) && links.get(c).close(), close: () => { dead = 1; ws.close(); } };
  }
  await lib(); let peer, dead = 0;
  await new Promise((ok, no) => {
    peer = new window.Peer(PRE + code, peerOpts()); const T = setTimeout(() => no(new Error('offline')), 12000);
    peer.on('open', () => { clearTimeout(T); on('state', ''); ok(); }); peer.on('error', e => { if (e.type === 'unavailable-id') { clearTimeout(T); no(new Error('taken')); } else if (['network', 'server-error', 'socket-error', 'socket-closed', 'browser-incompatible'].includes(e.type)) { clearTimeout(T); no(new Error('offline')); on('state', 'Le service de mise en relation ne répond plus. Les joueurs déjà là restent connectés.'); } });
    peer.on('disconnected', () => { if (!dead) setTimeout(() => { if (!dead && !peer.destroyed) try { peer.reconnect(); } catch (e) { } }, 2500); });
    peer.on('connection', c => { let cid = null, seen = Date.now(); const live = setInterval(() => { if (Date.now() - seen > 9000) { c.close(); bye(); } }, 2000), bye = () => { clearInterval(live); if (cid && links.get(cid) && links.get(cid).c === c) { links.delete(cid); on('leave', cid); } cid = null; }; c.on('data', s => { seen = Date.now(); let d; try { d = JSON.parse(s); } catch (e) { return; } if (d.t === 'ping') { c.open && c.send('{"t":"pong"}'); return; } if (d.t === 'hello') { cid = String(d.cid); const old = links.get(cid); links.set(cid, { c, send: x => c.open && c.send(JSON.stringify(x)), close: () => c.close() }); if (old) old.c.close(); if (on('join', cid, d) === false) links.delete(cid); } else if (cid) on('msg', cid, d); }); c.on('close', bye); c.on('error', bye); });
  });
  const retour = () => { if (!document.hidden && !dead && peer.disconnected && !peer.destroyed) try { peer.reconnect(); } catch (e) { } }; document.addEventListener('visibilitychange', retour);
  return { kind: 'peer', all: d => { const s = JSON.stringify(d); links.forEach(l => l.c.open && l.c.send(s)); }, to: (c, d) => links.get(c) && links.get(c).send(d), kick: c => links.get(c) && links.get(c).close(), close: () => { dead = 1; document.removeEventListener('visibilitychange', retour); peer.destroy(); } };
}
/* Client : on('msg', m), on('state', texte), on('closed', code) ; se reconnecte seul */
export async function join(code, hello, on) {
  const m = await detect(); let dead = 0, got = 0, tries = 0;
  const again = (open, c) => { if (dead) return; if (!got) return; if (++tries > 60) { on('closed', 'nohost'); return; } on('state', 'Connexion perdue, je te reconnecte…'); setTimeout(() => dead || open().catch(e => again(open, e.message)), Math.min(5000, 700 * 1.5 ** tries)); };
  if (m === 'ws') {
    let ws; const open = () => new Promise((ok, no) => { let done = 0, up = 0; const fin = (f, v) => { if (!done) { done = 1; clearTimeout(T); f(v); } }; ws = new WebSocket(location.href.replace(/^http/, 'ws').replace(/[?#].*$/, '').replace(/[^/]*$/, '') + 'ws'); const T = setTimeout(() => { fin(no, new Error('offline')); ws.close(); }, 9000); const me = ws; ws.onopen = () => ws.send(JSON.stringify({ t: 'join', code, cid: hello.cid })); ws.onmessage = e => { const d = JSON.parse(e.data); if (d.t === 'joined') { up = got = 1; tries = 0; me.send(JSON.stringify({ t: 'msg', d: hello() })); on('state', ''); fin(ok); } else if (d.t === 'err') fin(no, new Error(d.c)); else if (d.t === 'msg') { if (d.d.t === 'kicked') { dead = 1; on('closed', 'kicked'); me.close(); } else on('msg', d.d); } else if (d.t === 'nohost') { me.close(); } else if (d.t === 'kicked') { dead = 1; on('closed', 'kicked'); } }; ws.onclose = () => { fin(no, new Error('offline')); if (up) again(open); }; });
    await open(); return { kind: 'ws', send: d => ws.readyState === 1 && ws.send(JSON.stringify({ t: 'msg', d })), close: () => { dead = 1; ws.close(); } };
  }
  await lib(); let peer, c; const open = () => new Promise((ok, no) => {
    let done = 0, up = 0; const fin = (f, v) => { if (!done) { done = 1; clearTimeout(T); f(v); } }, fail = e => { fin(no, new Error(e)); try { peer.destroy(); } catch (x) { } }; let vu = 0; const T = setTimeout(() => fail(vu ? 'direct' : 'offline'), 16000);
    if (peer && !peer.destroyed) peer.destroy(); const p = peer = new window.Peer(peerOpts()); let live = 0, seen = Date.now(), lost = 0; const drop = () => { if (lost) return; lost = 1; clearInterval(live); fail('nohost'); if (up) again(open); };
    p.on('error', e => { if (e.type === 'peer-unavailable') { if (done) drop(); else fail('nohost'); } else if (!done) fail('offline'); });
    p.on('open', () => { vu = 1; c = p.connect(PRE + code, { reliable: true }); c.on('open', () => { up = got = 1; tries = 0; c.send(JSON.stringify(hello())); on('state', ''); fin(ok); live = setInterval(() => { if (c.open) c.send('{"t":"ping"}'); if (Date.now() - seen > 10000) drop(); }, 2500); }); c.on('data', s => { seen = Date.now(); let d; try { d = JSON.parse(s); } catch (e) { return; } if (d.t === 'kicked') { dead = 1; on('closed', 'kicked'); p.destroy(); } else if (d.t !== 'pong') on('msg', d); }); c.on('close', drop); c.on('error', drop); });
  });
  await open(); return { kind: 'peer', send: d => c && c.open && c.send(JSON.stringify(d)), close: () => { dead = 1; peer.destroy(); } };
}
