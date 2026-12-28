// Salon en ligne : chaque appareil est relié directement à tous les autres. La signalisation ne sert qu'à se trouver ;
// si elle tombe, la partie continue. Une liaison coupée se répare toute seule (nouveau chemin, puis relais par un ami commun).
const SIG = new URLSearchParams(location.search).get('sig') || 'wss://0.peerjs.com/peerjs', MAX = 6, PRE = 'pprq2-';
const ICE = [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun1.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }, { urls: ['turn:eu-0.turn.peerjs.com:3478', 'turn:us-0.turn.peerjs.com:3478'], username: 'peerjs', credential: 'peerjsp' }];
const LET = 'ABCDEFGHJKLMNPQRSTUVWXYZ'; export const codeNeuf = () => Array.from(crypto.getRandomValues(new Uint8Array(5)), b => LET[b % LET.length]).join('');
const jeton = () => Math.random().toString(36).slice(2) + Date.now().toString(36), maintenant = () => performance.now();
export class Reseau {
  constructor() { this.moi = 0; this.code = ''; this.pairs = new Map(); this.f = {}; this.etat = 'seul'; this.piste = null; this.info = {}; this.nom = ''; this.chef = 0; this.jeton = jeton(); this.tic = null; this.seq = 0; this.vus = new Map(); this.sync = 0; this.cap = null; }
  quand(t, f) { (this.f[t] ||= []).push(f); return this; } dit(t, ...a) { for (const f of this.f[t] || []) try { f(...a); } catch (e) { console.error(t, e); } }
  get enLigne() { return this.etat !== 'seul'; }
  get hote() { return !this.enLigne || this.numHote === this.moi; }
  get numHote() { return this.chef; }
  elit() { let m = this.moi; for (const [n, p] of this.pairs) if (p.pret && n < m) m = n; if (m !== this.chef) { this.chef = m; this.dit('hote', m); } }
  // ── entrée dans un salon ──
  async ouvre(code, creer) {
    this.quitte(true); this.code = code.toUpperCase(); this.jeton = jeton(); this.etat = 'connexion'; let n = 0;
    for (; n < MAX; n++) { const r = await this.signal(n); if (r === 'ok') break; if (r === 'pris') { if (creer) { this.etat = 'seul'; throw Error('code déjà utilisé'); } continue; } this.etat = 'seul'; throw Error('Le service de mise en relation ne répond pas. Vérifie ta connexion.'); }
    if (n === MAX) { this.etat = 'seul'; throw Error('Ce salon est complet (6 joueurs).'); } this.moi = n; this.etat = 'salon'; this.debut = maintenant(); if (!this.tic) this.tic = setInterval(() => this.garde(), 500); this.chef = creer ? n : -1; if (creer) return n;
    // appelle tous les numéros en dessous ; les absents sont ignorés
    for (let i = 0; i < MAX; i++) if (i !== n) i < n ? this.appelle(i) : this.sig('COUCOU', i, {}); const t0 = maintenant(); while (maintenant() - t0 < 15000) { await new Promise(r => setTimeout(r, 120)); if ([...this.pairs.values()].some(p => p.pret)) { await new Promise(r => setTimeout(r, 350)); return n; } if (this.etat !== 'salon') throw Error('annulé'); } if (n === 0) { this.quitte(); throw Error("Aucun salon ouvert avec ce code."); } this.quitte(); throw Error("Impossible de joindre le salon. L'hôte a peut-être quitté, ou le réseau bloque la liaison.");
  }
  id(n) { return PRE + this.code + '-' + n; }
  signal(n) {
    return new Promise(ok => { let fini = false; const f = r => { if (!fini) { fini = true; ok(r); } }; let ws; try { ws = new WebSocket(`${SIG}?key=peerjs&id=${this.id(n)}&token=${this.jeton}&version=1.5.4`); } catch { return f('non'); } const t = setTimeout(() => { f('non'); ws.close(); }, 9000);
      ws.onmessage = e => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m.type === 'OPEN') { clearTimeout(t); this.ws?.close(); this.ws = ws; this.wsPouls = maintenant(); ws.pret = true; this.moi = n; f('ok'); this.dit('signal', true); } else if (m.type === 'ID-TAKEN') { clearTimeout(t); ws.close(); f('pris'); } else if (m.src) { const s = +m.src.slice(-1); if (m.src.startsWith(PRE + this.code) && s >= 0 && s < MAX) this.recu(s, m.type, m.payload); } };
      ws.onclose = ws.onerror = () => { clearTimeout(t); f('non'); if (this.ws === ws) { this.ws = null; this.dit('signal', false); this.retourSig = maintenant() + 1500; } }; });
  }
  sig(type, a, charge) { const m = { type: type === 'OFFRE' ? 'OFFER' : type === 'REPONSE' ? 'ANSWER' : 'CANDIDATE', dst: this.id(a), payload: { k: type, ...charge } }; if (this.ws?.readyState === 1) { this.ws.send(JSON.stringify(m)); return true; } // sans signalisation : par un ami commun
    for (const [n, p] of this.pairs) if (n !== a && p.pret && p.voit?.includes(a)) { this.brut(p, { t: '_sig', a, d: this.moi, m: m.payload }); return true; } return false; }
  recu(s, type, c) {
    if (!c || !c.k) return; if (c.k === 'COUCOU') { const p = this.pairs.get(s); if (s < this.moi && !p?.pret) this.appelle(s); return; } let p = this.pairs.get(s);
    if (c.k === 'OFFRE') { if (p && p.jeton !== c.j) { this.ferme(s, true); p = null; } p ||= this.pair(s, c.j); this.offre(p, c); } else if (p && c.k === 'REPONSE') { if (p.pc.signalingState === 'have-local-offer') p.pc.setRemoteDescription(c.sdp).then(() => this.vide(p)).catch(() => { }); } else if (p && c.k === 'GLACE') { if (p.pc.remoteDescription) p.pc.addIceCandidate(c.c).catch(() => { }); else p.file.push(c.c); } else if (p && c.k === 'RELANCE') this.relance(p, true);
  }
  vide(p) { for (const c of p.file.splice(0)) p.pc.addIceCandidate(c).catch(() => { }); }
  async offre(p, c) { const pc = p.pc; try { if (pc.signalingState !== 'stable') await pc.setLocalDescription({ type: 'rollback' }).catch(() => { }); await pc.setRemoteDescription(c.sdp); this.vide(p); for (const t of pc.getTransceivers()) if (t.receiver.track.kind === 'audio') { t.direction = 'sendrecv'; p.emet = t.sender; } if (this.piste) p.emet?.replaceTrack(this.piste).catch(() => { }); const r = await pc.createAnswer(); r.sdp = this.opus(r.sdp); await pc.setLocalDescription(r); this.sig('REPONSE', p.n, { sdp: pc.localDescription }); } catch (e) { console.warn('offre', e.message); } }
  // voix nette : débit confortable, correction d'erreurs, pas de coupure entre les mots
  opus(s) { return s.replace(/a=fmtp:(\d+) ([^\r\n]*minptime[^\r\n]*)/g, (m, n, l) => `a=fmtp:${n} minptime=10;useinbandfec=1;usedtx=0;stereo=0;maxaveragebitrate=64000;maxplaybackrate=48000`); }
  pair(n, j) {
    const pc = new RTCPeerConnection({ iceServers: ICE, iceCandidatePoolSize: 1, bundlePolicy: 'max-bundle' }), p = { n, pc, jeton: j || jeton(), init: !j, file: [], pret: false, vu: maintenant(), rtt: 0, info: {}, ne: maintenant(), essais: 0, flux: null }; this.pairs.set(n, p); p.sur = pc.createDataChannel('s', { negotiated: true, id: 0 }); p.vite = pc.createDataChannel('v', { negotiated: true, id: 1, ordered: false, maxRetransmits: 0 }); if (p.init) p.emet = pc.addTransceiver(this.piste || 'audio', { direction: 'sendrecv' }).sender;
    pc.onicecandidate = e => { if (e.candidate) this.sig('GLACE', n, { c: e.candidate }); }; pc.ontrack = e => { p.flux = e.streams[0] || new MediaStream([e.track]); try { e.receiver.jitterBufferTarget = 60; } catch { } this.dit('flux', n, p.flux); }; pc.oniceconnectionstatechange = () => { const s = pc.iceConnectionState; if (s === 'disconnected') p.mal = maintenant(); else if (s === 'failed') { p.mal = maintenant() - 5000; } else if (s === 'connected' || s === 'completed') { p.mal = 0; p.essais = 0; } };
    const ouvert = () => { if (p.sur.readyState === 'open') { p.pretA = true; p.vu = maintenant(); this.brut(p, { t: '_moi', nom: this.nom, info: this.info, ch: this.chef, v: 2 }); } }; p.sur.onopen = ouvert; p.sur.onmessage = p.vite.onmessage = e => this.message(p, e.data); p.sur.onclose = () => { if (this.pairs.get(n) === p) this.perdu(p); }; return p;
  }
  async appelle(n) { const v = this.pairs.get(n); if (v?.pret || v && maintenant() - v.ne < 4000) return; if (v) this.ferme(n, true); const p = this.pair(n); await this.propose(p); }
  async propose(p, glace) { try { const o = await p.pc.createOffer(glace ? { iceRestart: true } : {}); o.sdp = this.opus(o.sdp); if (p.pc.signalingState !== 'stable' && !glace) return; await p.pc.setLocalDescription(o); this.sig('OFFRE', p.n, { sdp: p.pc.localDescription, j: p.jeton }); } catch (e) { console.warn('appel', e.message); } }
  relance(p, force) { const t = maintenant(); if (!force && t < (p.prochain || 0)) return; p.prochain = t + 2500 + Math.min(6000, p.essais * 700); p.essais++; if (p.init) this.propose(p, true); else this.sig('RELANCE', p.n, {}); this.dit('liaison', p.n, 'reprise'); }
  // surveille tout : pouls, réparation, signalisation
  garde() {
    const t = maintenant(); if (this.ws?.readyState === 1 && t - (this.wsPouls || 0) > 4000) { this.wsPouls = t; this.ws.send('{"type":"HEARTBEAT"}'); } if (!this.ws && this.etat !== 'seul' && t > (this.retourSig || 0) && !this.enSig) { this.enSig = true; this.retourSig = t + 4000; this.signal(this.moi).then(r => { this.enSig = false; }); }
    const vois = [...this.pairs].filter(([, p]) => p.pret).map(([n]) => n); for (const [n, p] of this.pairs) {
      if (p.pretA) this.brut(p, { t: '_pouls', h: t, v: vois, ch: this.chef }, true); const muet = t - p.vu; if (p.pret) { if (p.mal && t - p.mal > 1500 || muet > 3500) { this.relance(p); if (!p.coupe) { p.coupe = true; this.dit('liaison', n, 'coupee'); } } if (muet > 45000) this.perdu(p, true); } else if (t - p.ne > 12000) { if (p.pc.connectionState !== 'connected') { if (p.init && t - this.debut < 60000) { this.ferme(n, true); this.appelle(n); } else this.ferme(n, true); } } }
  }
  perdu(p, tout) { const pr = p.pret; this.ferme(p.n, true); if (pr) { if (p.n === this.chef) this.elit(); this.dit('part', p.n); if (!tout && this.moi > p.n && this.etat !== 'seul') setTimeout(() => this.appelle(p.n), 800); } }
  ferme(n, muet) { const p = this.pairs.get(n); if (!p) return; this.pairs.delete(n); p.sur.onclose = null; try { p.pc.close(); } catch { } if (!muet && p.pret) this.dit('part', n); }
  revient() { for (const p of this.pairs.values()) if (maintenant() - p.vu > 2000) { p.prochain = 0; this.relance(p, true); } if (this.ws?.readyState !== 1) this.retourSig = 0; } // appelé quand le téléphone retrouve le réseau ou l'écran
  brut(p, m, vite) { const c = vite ? p.vite : p.sur; if (c?.readyState !== 'open') return false; if (vite && c.bufferedAmount > 40000) return false; try { c.send(JSON.stringify(m)); return true; } catch { return false; } }
  /* Envoie à tous (ou à un seul). vite : peut se perdre, pour les positions. */
  envoie(t, d, { vite, a } = {}) { const m = { t, d }; for (const [n, p] of this.pairs) { if (a !== undefined && n !== a) continue; if (p.pret && !p.coupe || p.pret && !vite) this.brut(p, m, vite); else if (p.pret) this.relais(n, m); } }
  relais(n, m) { for (const [k, p] of this.pairs) if (k !== n && p.pret && !p.coupe && p.voit?.includes(n)) { this.brut(p, { t: '_rel', a: n, d: this.moi, m }, true); return; } }
  message(p, s) {
    if (typeof s !== 'string' || s.length > 400000) return; let m; try { m = JSON.parse(s); } catch { return; } p.vu = maintenant(); if (p.coupe) { p.coupe = false; p.mal = 0; this.dit('liaison', p.n, 'retablie'); }
    switch (m.t) { case '_moi': p.nom = String(m.nom || '').slice(0, 18); p.info = m.info || {}; if (this.chef < 0 && Number.isInteger(m.ch) && m.ch >= 0) this.chef = m.ch; if (!p.pret) { p.pret = true; this.dit('arrive', p.n, p); } else this.dit('info', p.n, p); break; case '_pouls': p.voit = m.v; if (Number.isInteger(m.ch) && m.ch >= 0 && m.ch !== this.chef) { if (this.chef < 0 || m.ch < this.chef && (m.ch === p.n || this.pairs.get(m.ch)?.pret)) { this.chef = m.ch; this.dit('hote', m.ch); } } this.brut(p, { t: '_echo', h: m.h }, true); break; case '_echo': p.rtt = p.rtt ? p.rtt * .8 + (maintenant() - m.h) * .2 : maintenant() - m.h; break; case '_sig': if (m.a === this.moi) this.recu(m.d, '', m.m); else { const q = this.pairs.get(m.a); if (q?.pret) this.brut(q, m); } break; case '_rel': if (m.a === this.moi) { const q = this.pairs.get(m.d); if (q) { q.vu = maintenant(); this.dit(m.m.t, m.m.d, m.d); } } else { const q = this.pairs.get(m.a); if (q?.pret) this.brut(q, m, true); } break; default: this.dit(m.t, m.d, p.n); }
  }
  presente(info) { this.info = { ...this.info, ...info }; for (const p of this.pairs.values()) if (p.pretA) this.brut(p, { t: '_moi', nom: this.nom, info: this.info, ch: this.chef, v: 2 }); }
  micro(piste) { this.piste = piste; for (const p of this.pairs.values()) p.emet?.replaceTrack(piste).catch(() => { }); }
  quitte(muet) { this.etat = 'seul'; for (const n of [...this.pairs.keys()]) this.ferme(n, true); const w = this.ws; this.ws = null; if (w) { w.onclose = null; w.close(); } clearInterval(this.tic); this.tic = null; this.moi = 0; this.chef = 0; if (!muet) this.dit('quitte'); }
}
