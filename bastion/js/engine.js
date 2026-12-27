// Moteur de règles. Aucun affichage : l'hôte l'exécute, diffuse l'état et une liste d'événements à animer.
import { CARDS, HEROES, SYS } from './cards.js';
import './heros/tous.js';
import { ST, accord } from './statuts.js';
import { RELICS, POTIONS, EVENTS, BLESSINGS } from './world.js';
import { ENEMIES, ACTS, SECRET } from './foes.js';

export const ROWS = 8, COLS = 5, HAND_MAX = 10, PROTO = 2;
export const MANA_MAX = 6; // jamais plus de 6 mana d'un coup, quelles que soient les reliques
export const DIFS = [{ n: 'Normal', d: 'Déjà exigeant : une équipe distraite n’ira pas loin.', hp: 1, dmg: 1 }, { n: 'Difficile', d: 'Ennemis plus solides et plus violents, moins de soins.', hp: 1.16, dmg: 1.16 }, { n: 'Cauchemar', d: 'Pour ceux qui ont déjà vu la fin. Les élites et les boss ont une capacité de plus.', hp: 1.34, dmg: 1.32 }];
const clone = o => JSON.parse(JSON.stringify(o)), up1 = n => Math.max(0, Math.floor(n + 1e-6));

/* Contexte donné aux effets */
class Ctx {
  constructor(g, p, o = {}) { this.g = g; this.p = p; this.e = o.e || null; this.a = o.a || null; this.card = o.card || null; this.v = o.v || {}; this.q = o.q ?? 1; this.o = o.o || {}; }
  get c() { return this.p.c; } get s() { return this.p.c.sys; } get turn() { return this.g.s.combat.turn; } n(k) { return this.p.st[k] || 0; } as(p) { return new Ctx(this.g, p); } def(q) { return CARDS[q.id]; }
  sur(e) { return new Ctx(this.g, this.p, { e, v: this.v, card: this.card, q: this.q }); }
  get vivant() { return this.e && this.e.hp > 0 && !this.e.gone; }
  hit(d, n = 1) { for (let i = 0; i < n && this.vivant && this.p.hp > 0; i++) this.g.strike(this.p, this.e, d); }
  hitAll(d, n = 1) { for (let i = 0; i < n; i++) this.g.foes().slice().forEach(e => this.p.hp > 0 && this.g.strike(this.p, e, d)); }
  hitRand(d, n = 1) { for (let i = 0; i < n; i++) { const f = this.g.foes(); if (f.length && this.p.hp > 0) this.g.strike(this.p, this.g.rand(f), d); } }
  brut(d, e = this.e, o = {}) { if (e) this.g.hurt(e, d, { src: this.p, ...o }); } brutAll(d, o) { this.g.foes().slice().forEach(e => this.brut(d, e, o)); }
  block(b, who, raw) { this.g.gainBlock(who || this.p, raw ? b : this.g.calcBlock(this.p, b)); } blockAll(b, raw) { this.g.up().forEach(p => this.block(b, p, raw)); }
  me(k, n) { this.g.st(this.p, k, n, this.p); } team(k, n) { this.g.up().forEach(p => this.g.st(p, k, n, this.p)); } ally(k, n) { this.g.st(this.a || this.p, k, n, this.p); }
  foe(k, n) { if (this.vivant && n) this.g.st(this.e, k, n, this.p); } foes(k, n) { this.g.foes().slice().forEach(e => this.g.st(e, k, n, this.p)); } clear(k) { if (this.p.st[k]) this.me(k, -this.p.st[k]); }
  draw(n) { this.g.draw(this.p, n); } mana(n) { this.g.gain(this.p, n); } heal(n, who) { this.g.heal(who || this.p, n); } healAll(n) { this.g.up().forEach(p => this.g.heal(p, n)); } lose(n) { this.g.lose(this.p, n, {}); }
  add(id, where = 'hand', n = 1, o = {}) { for (let i = 0; i < n; i++) this.g.addCard(this.p, id, where, o); }
  choose(kind, from, n, title) { this.g.askChoice(this.p, kind, from, n, title); } say(m) { this.g.emit({ k: 'say', t: this.p.id, m }); } ev(k, o) { this.g.emit({ k, p: this.p.id, ...o }); }
  taunt() { this.g.foes().forEach(e => { if (e.next && e.next.a) e.next.tg = [this.p.id]; }); this.ev('taunt'); }
  get foesN() { return this.g.foes().length; } get allies() { return this.g.up().filter(p => p !== this.p); } faible() { return this.g.foes().reduce((a, b) => !a || b.hp < a.hp ? b : a, null); } fort() { return this.g.foes().reduce((a, b) => !a || b.hp > a.hp ? b : a, null); } blesse() { return this.g.up().reduce((a, b) => !a || b.hp / b.max < a.hp / a.max ? b : a, null); }
}

export class Game {
  constructor(s) { this.s = s; this.ev = []; }
  emit(e) { this.ev.push(e); return e; } take() { const e = this.ev; this.ev = []; return e; }
  r() { let t = (this.s.rs = (this.s.rs + 0x6D2B79F5) | 0); t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  int(a, b) { return a + Math.floor(this.r() * (b - a + 1)); } rand(a) { return a[Math.floor(this.r() * a.length)]; }
  shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(this.r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  weighted(o) { const k = Object.keys(o); let t = this.r() * k.reduce((s, i) => s + o[i], 0); for (const i of k) if ((t -= o[i]) < 0) return i; return k[k.length - 1]; }

  static create(players, { seed = (Math.random() * 2 ** 31) | 0, dif = 0 } = {}) {
    const g = new Game({ v: PROTO, seed, rs: seed, dif, act: 0, loop: 0, floor: 0, phase: 'bless', players: [], map: null, pos: null, votes: {}, combat: null, uid: 1, seen: [], flags: {} });
    g.s.players = players.map(q => g.newPlayer(q)); for (const p of g.s.players) p.bl = g.shuffle(BLESSINGS.map((_, i) => i)).slice(0, 3); g.genMap(); return g;
  }
  newPlayer(q) {
    const h = HEROES[q.hero], p = { id: q.id, name: q.name, hero: q.hero, hp: h.hp, max: h.hp, gold: 60, deck: [], relics: [h.relic], potions: [], rc: {}, block: 0, st: {}, c: null, rm: 0, stat: { dmg: 0, taken: 0, kills: 0, best: 0, block: 0 } };
    for (const d of h.deck) { const [id, n] = d.split('*'); if (!CARDS[id]) throw Error('deck ' + q.hero + ' : ' + id); for (let i = 0; i < (+n || 1); i++) p.deck.push({ u: this.s.uid++, id, up: 0 }); } return p;
  }
  P(id) { return this.s.players.find(p => p.id === id); } up() { return this.s.players.filter(p => p.hp > 0); } foes() { return this.s.combat ? this.s.combat.foes.filter(e => e.hp > 0 && !e.gone) : []; } F(id) { return this.s.combat && this.s.combat.foes.find(e => e.id === id); }
  has(p, r) { return p.relics.includes(r); } ctx(p, o) { return new Ctx(this, p, o); } sys(p) { return SYS[p.hero]; } acte() { return this.s.secret ? SECRET : ACTS[this.s.act % ACTS.length]; }

  /* ── carte de l'acte ── */
  genMap() {
    const g = this, rows = []; for (let r = 0; r < ROWS; r++) rows.push(Array(COLS).fill(null)); const mk = (r, c) => rows[r][c] || (rows[r][c] = { id: r + '-' + c, r, c, to: [], x: (g.r() - .5) * .5, y: (g.r() - .5) * .4 });
    for (const c0 of g.shuffle([0, 1, 2, 3, 4]).slice(0, 3).concat(g.int(0, 4))) { let c = c0; mk(0, c); for (let r = 0; r < ROWS - 1; r++) { let n = Math.max(0, Math.min(COLS - 1, c + g.int(-1, 1))); if (n !== c && rows[r][n] && rows[r][n].to.includes((r + 1) + '-' + c)) n = c; const a = mk(r, c), b = mk(r + 1, n); if (!a.to.includes(b.id)) a.to.push(b.id); c = n; } }
    const parents = n => rows[n.r - 1] ? rows[n.r - 1].filter(q => q && q.to.includes(n.id)) : [];
    for (let r = 0; r < ROWS; r++) for (const n of rows[r]) { if (!n) continue; if (r === 0) n.t = 'combat'; else if (r === 4) n.t = 'treasure'; else if (r === ROWS - 1) n.t = 'rest'; else { const w = { combat: 40, event: 26, elite: r >= 2 ? 19 : 0, rest: r >= 3 && r < ROWS - 2 ? 9 : 0, shop: r >= 2 ? 11 : 0 }; for (const q of parents(n)) if (q.t !== 'combat' && q.t !== 'event') w[q.t] = 0; n.t = g.weighted(w); } if (r === ROWS - 1) n.to = ['boss']; }
    for (const t of ['shop', 'elite']) if (!rows.some(R => R.some(n => n && n.t === t))) { const c = rows.flat().filter(n => n && n.r > 1 && n.r < ROWS - 1 && n.r !== 4 && n.t === 'combat'); if (c.length) g.rand(c).t = t; }
    g.s.map = { rows: rows.map(R => R.filter(Boolean)) }; g.s.pos = null; g.s.path = []; g.s.votes = {}; g.s.fights = 0; g.s.elv = [];
  }
  node(id) { return id === 'boss' ? { id: 'boss', r: ROWS, t: 'boss', to: [] } : this.s.map.rows.flat().find(n => n.id === id); } reachable() { return this.s.pos ? this.node(this.s.pos).to : this.s.map.rows[0].map(n => n.id); }

  /* ── actions ── */
  act(pid, a) { const p = this.P(pid), s = this.s; if (!p || !a) return false; const f = this['a_' + a.k]; if (typeof f !== 'function') return false; const ok = f.call(this, p, a) !== false; if (s.phase === 'bless' && p.blessed && !p.ready && !p.pk && !p.of) this.setReady(p); this.settle(); return ok; }
  // Une pioche peut mélanger la défausse pendant qu'on y choisit une carte : le choix se réduit alors à ce qui reste
  reduitChoix() { for (const p of this.s.players) { const h = p.c && p.c.choice; if (!h) continue; h.n = Math.min(h.n, this.choicePool(p).length); if (h.n <= 0) { p.c.choice = null; this.emit({ k: 'chosen', p: p.id }); } } }
  settle() { this.reduitChoix(); for (let i = 0; i < 60; i++) { const s = this.s, w = s.players.find(p => p.away && this.waiting(p)); if (!w || !s.players.some(p => !p.away)) break; if (s.phase === 'combat') { if (w.c.choice) this.resolveChoice(w, this.choicePool(w).slice(0, w.c.choice.n).map(c => c.u)); this.valide(w); } else { w.pk = w.of = null; this.setReady(w); } } }
  waiting(p) { const s = this.s; if (s.phase === 'combat') return s.combat.phase === 'player' && p.hp > 0 && !p.c.ended; if (s.phase === 'map') return false; return ['bless', 'reward', 'shop', 'rest', 'event', 'treasure', 'choix'].includes(s.phase) && !p.ready; }
  setReady(p) { if (p.pk || p.of) return false; p.ready = 1; this.emit({ k: 'ready', p: p.id }); if (this.s.players.every(q => q.ready)) this.advance(); }
  // Reprendre sa validation hors combat, tant que quelqu'un d'autre n'a pas fini
  a_unready(p) { const s = this.s; if (!p.ready || !['reward', 'shop', 'rest', 'event', 'treasure', 'choix'].includes(s.phase) || s.players.every(q => q.ready)) return false; p.ready = 0; this.emit({ k: 'unready', p: p.id }); }
  advance() {
    const s = this.s; for (const p of s.players) { p.ready = 0; p.rw = p.shop = p.evr = p.bl = p.chest = p.resto = p.alice = null; }
    if (s.phase === 'reward' && s.lastKind === 'boss') {
      if (s.secret) { s.secret = 0; s.fin = 2; s.phase = 'victory'; this.emit({ k: 'phase' }); return; }
      if (s.act === 0 && s.flags.alice == null) { s.phase = 'choix'; s.ev = 'alice'; this.emit({ k: 'phase' }); return; }
      s.act++; if (s.act % ACTS.length === 0) { if (this.secretOuvert()) { s.secret = 1; s.act--; this.genMap(); s.map.rows = s.map.rows.slice(0, 3); s.map.rows[2].forEach(n => { n.to = ['boss']; n.t = 'rest'; }); s.map.rows[1].forEach(n => { n.t = 'elite'; }); s.phase = 'map'; this.emit({ k: 'phase' }); this.emit({ k: 'secret' }); return; } s.fin = 1; s.phase = 'victory'; this.emit({ k: 'phase' }); return; }
      this.genMap();
    } else if (s.phase === 'choix') { s.act++; this.genMap(); }
    s.phase = 'map'; s.ev = null; this.emit({ k: 'phase' });
  }
  secretOuvert() { const f = this.s.flags; return !!(f.alice === 1 && f.promesse && !this.s.secretFait && (this.s.secretFait = 1)); }
  a_ready(p) { if (!this.waiting(p) || this.s.phase === 'combat' || this.s.phase === 'choix') return false; return this.setReady(p); }
  a_cont(p) { const s = this.s; if (s.phase !== 'victory') return false; s.loop++; if (s.fin === 2) s.act++; s.fin = 0; s.flags = {}; s.secretFait = 0; this.genMap(); for (const q of s.players) q.hp = q.max; s.phase = 'map'; this.emit({ k: 'phase' }); }
  a_destin(p, a) { const s = this.s; if (s.phase !== 'choix' || p.alice != null) return false; p.alice = a.i ? 0 : 1; this.emit({ k: 'vote', p: p.id }); const v = s.players.filter(q => !q.away); if (v.every(q => q.alice != null)) { const o = v.filter(q => q.alice).length * 2 >= v.length; s.flags.alice = o ? 1 : 0; for (const q of s.players) { if (o) { q.max += 6; q.hp = Math.min(q.max, q.hp + 6); } else this.gainRelic(q, 3); } this.emit({ k: 'destin', o: o ? 1 : 0 }); s.players.forEach(q => q.ready = 1); this.advance(); } }
  a_vote(p, a) { const s = this.s; if (s.phase !== 'map' || !this.reachable().includes(a.n)) return false; if (s.votes[p.id] === a.n) { delete s.votes[p.id]; this.emit({ k: 'vote', p: p.id }); return; } s.votes[p.id] = a.n; this.emit({ k: 'vote', p: p.id, n: a.n }); this.tally(); }
  tally() { const s = this.s; if (s.phase !== 'map') return; const v = s.players.filter(q => !q.away); if (!v.length || !v.every(q => s.votes[q.id])) return; const c = {}; v.forEach(q => c[s.votes[q.id]] = (c[s.votes[q.id]] || 0) + 1); const m = Math.max(...Object.values(c)); this.enter(this.rand(Object.keys(c).filter(k => c[k] === m))); }
  enter(id) {
    const s = this.s, n = this.node(id), act = this.acte(); s.pos = id; s.path.push(id); s.votes = {}; s.floor++; this.emit({ k: 'travel', n: id, t: n.t }); for (const p of s.players) p.ready = 0; const go = ph => { s.phase = ph; this.emit({ k: 'phase' }); };
    if (n.t === 'combat') { s.fights++; const facile = s.fights <= 2, pool = facile ? act.easy : act.hard; s.lieu = this.rand(act.bg); let i = this.int(0, pool.length - 1); if (s.lastPool === facile && i === s.lastEnc) i = (i + 1) % pool.length; s.lastEnc = i; s.lastPool = facile; this.startCombat('combat', pool[i]); }
    else if (n.t === 'elite') { let l = act.elite.filter((_, i) => !s.elv.includes(i)); if (!l.length) { s.elv = []; l = act.elite; } const e = this.rand(l); s.elv.push(act.elite.indexOf(e)); s.lieu = e.bg || this.rand(act.bg); this.startCombat('elite', e.f); }
    else if (n.t === 'boss') { const b = s.loop % 2 && act.boss2 || act.boss; s.lieu = b.bg; this.startCombat('boss', b.f); }
    else if (n.t === 'event') { const ok = k => !s.seen.includes(k) && (!EVENTS[k].act || EVENTS[k].act.includes(s.act % ACTS.length)) && (!EVENTS[k].si || EVENTS[k].si(this)); let pool = Object.keys(EVENTS).filter(k => ok(k) && !EVENTS[k].hors); if (!pool.length) { s.seen = []; pool = Object.keys(EVENTS).filter(k => ok(k) && !EVENTS[k].hors); } s.ev = this.rand(pool); s.seen.push(s.ev); s.lieu = EVENTS[s.ev].bg || this.rand(act.bg); go('event'); }
    else if (n.t === 'shop') { for (const p of s.players) p.shop = this.genShop(p); s.pnj = this.rand(['elly', 'crazie', 'clara']); s.lieu = this.rand(act.bg); go('shop'); } else if (n.t === 'rest') { s.lieu = 'ferme'; go('rest'); } else if (n.t === 'treasure') { s.lieu = this.rand(act.bg); go('treasure'); }
  }

  /* ── combat ── */
  mult() { const s = this.s, n = s.players.length - 1, D = DIFS[s.dif || 0]; const A = s.secret ? 3 : s.act % ACTS.length; return { dmg: D.dmg * [1, 1.06, 1.25, 1.36][A] * (1 + .45 * s.loop) * (1 + .13 * n), hp: D.hp * [1, 1.05, 1.2, 1.36][A] * (1 + .7 * s.loop) * (1 + 1.05 * n + .14 * n * n) }; }
  mkFoe(k) { const d = ENEMIES[k]; if (!d) throw Error('ennemi ' + k); const hp = Math.round(this.int(d.hp[0], d.hp[1]) * this.mult().hp); return { id: 'e' + this.s.uid++, k, hp, max: hp, block: 0, st: {}, hist: [], m: d.m || k, boss: d.boss || 0, elite: d.elite || 0, x: {} }; }
  startCombat(kind, group) {
    const s = this.s; s.phase = 'combat'; s.lastKind = kind; s.combat = { kind, turn: 0, phase: 'player', foes: group.map(k => this.mkFoe(k)) };
    for (const p of s.players) { if (p.hp <= 0) p.hp = 1; p.block = 0; p.st = {}; p.fresh = {}; p.c = { hand: [], draw: this.shuffle(clone(p.deck)), disc: [], exh: [], mana: 0, played: 0, atk: 0, ended: false, choice: null, sys: {} }; const S = this.sys(p); if (S.ini) S.ini(this, p, p.c.sys); }
    this.emit({ k: 'phase' }); this.emit({ k: 'combat', kind, foes: clone(s.combat.foes) }); for (const p of s.players) this.fire(p, 'start'); for (const e of this.foes()) { this.foeHook(e, 'start'); this.plan(e, 1); this.plan(e); } this.beginTurn();
  }
  fire(p, hook, arg) {
    if (!p.c) return; const x = this.ctx(p); for (const r of p.relics.slice()) { const h = RELICS[r].h; if (h && h[hook]) { h[hook](x, 1, arg); if (hook !== 'play') this.emit({ k: 'relic', p: p.id, r }); } } for (const k of Object.keys(p.st)) { const d = ST[k]; if (p.st[k] && d && d.h && d.h[hook]) d.h[hook](x, p.st[k], arg); } const S = this.sys(p); if (S.h && S.h[hook]) S.h[hook](x, arg);
  }
  foeHook(e, k, ...a) { const h = ENEMIES[e.k].h; if (h && h[k]) return h[k](this, e, ...a); }
  gain(p, n) { const S = this.sys(p); if (S.gain) S.gain(this, p, n); else p.c.mana = Math.max(0, Math.min(Math.max(MANA_MAX, p.c.mana), p.c.mana + n)); this.emit({ k: 'mana', p: p.id, n: p.c.mana }); }
  relv(p, f) { return p.relics.reduce((n, r) => n + (RELICS[r][f] || 0), 0); }
  beginTurn() {
    const s = this.s, C = s.combat; if (s.phase !== 'combat') return; C.turn++; C.phase = 'player'; C.cartes = 0; this.emit({ k: 'turn', n: C.turn });
    for (const p of this.up()) {
      const c = p.c, S = this.sys(p); if (p.st.garde1) this.st(p, 'garde1', -1); else if (!p.st.fond && p.block) { p.block = 0; this.emit({ k: 'blk', t: p.id, a: 0, bl: 0 }); }
      const bon = Math.min(1, this.relv(p, 'mana')) + (p.st.manaup || 0) + (p.st.manap || 0) - (p.st.fatigue || 0); delete p.st.manap; delete p.st.fatigue; if (!S.sansMana) c.mana = Math.min(MANA_MAX, 3 + bon); /* le mana non dépensé est toujours perdu */ c.ended = false; c.played = 0; c.atk = 0; if (S.tour) S.tour(this, p, c.sys, bon);
      const n = (S.main || 5) + this.relv(p, 'draw') + (p.st.pioche || 0) + (p.st.piochep || 0) - (p.st.silence || 0); delete p.st.piochep; delete p.st.silence; this.draw(p, Math.max(1, n)); this.fire(p, 'turnStart'); if (C.turn === 1) this.fire(p, 'draw1'); if (S.apresPioche) S.apresPioche(this, p, c.sys); c.perte = c.lostHp; c.lostHp = false; if (this.over()) return;
    }
    for (const e of this.foes()) { this.foeHook(e, 'tour'); if (this.over()) return; }
  }
  over() { const s = this.s; if (s.phase !== 'combat') return true; if (!this.up().length) { s.phase = 'over'; this.emit({ k: 'over' }); return true; } if (!this.foes().length) { this.win(); return true; } return false; }

  /* ── calculs ── */
  calc(p, e, base) { let d = base + (p.st.str || 0) + (p.st.verve || 0), crit = false; if (p.st.weak) d *= .75; if (p.st.instinct) d *= 1.5; if (e) { if (e.st.vuln) d *= 1.5; if (e.st.mark) { crit = true; d *= 1.5; } if (e.st.brume) d *= .5; } return { d: up1(d), crit }; }
  calcBlock(p, b) { b += p.st.dex || 0; if (p.st.frail) b *= .75; return up1(b); }
  calcFoe(e, p, base) { let d = base + (e.st.str || 0); if (e.st.weak) d *= .75; if (p && p.st.vuln) d *= 1.5; return up1(d); }
  strike(p, e, base) { const { d, crit } = this.calc(p, e, base); if (crit) this.st(e, 'mark', -1); if (e.st.evade) { this.st(e, 'evade', -1); this.emit({ k: 'evade', t: e.id }); return 0; } const a = this.hurt(e, d, { src: p, atk: 1, crit }); if (e.st.thorns && !e.gone && e.hp > 0) this.pain(p, e.st.thorns, { src: e, thorns: 1 }); if (p.c) this.fire(p, 'touche', { e, a, d }); return a; }
  hurt(e, d, o = {}) {
    if (e.hp <= 0 || e.gone || d <= 0 && !o.atk) return 0; if (e.st.carap && d > e.st.carap) d = e.st.carap; const b = o.pierce ? 0 : Math.min(e.block, d); e.block -= b; const a = Math.min(e.hp, d - b); e.hp -= a; if (o.src && o.src.stat) o.src.stat.dmg += a + b;
    this.emit({ k: 'dmg', t: e.id, a: d - b, b, hp: e.hp, bl: e.block, crit: o.crit ? 1 : 0, s: o.src && o.src.id, sort: o.sort || 0 }); if (e.hp <= 0) { if (this.foeHook(e, 'mort', o.src) !== false || e.hp <= 0) this.kill(e, o.src); }
    else { const ph = ENEMIES[e.k].phase2; if (ph && !e.p2 && e.hp <= e.max * ph.hp) { e.p2 = 1; for (const k of ['vuln', 'weak', 'brul']) if (e.st[k]) this.st(e, k, -Math.ceil(e.st[k] / 2)); if (ph.m) e.m = ph.m; (ph.st || []).forEach(([k, n]) => this.st(e, k, n)); if (ph.fx) ph.fx(this, e); this.emit({ k: 'phase2', e: e.id, say: ph.say, m: e.m }); this.plan(e, 1); this.plan(e); } this.convCheck(e, o.src); if (a > 0) this.foeHook(e, 'blesse', o.src, a); }
    return a;
  }
  kill(e, src) { e.hp = 0; const st = e.st; e.st = {}; e.block = 0; if (src && src.stat) src.stat.kills++; this.emit({ k: 'die', t: e.id }); this.up().forEach(p => this.fire(p, 'kill', { e, st })); this.foes().forEach(f => this.foeHook(f, 'deuil', e)); }
  convCheck(e, src) { if ((e.st.conv || 0) >= e.hp && e.hp > 0 && !e.gone) { const n = e.st.conv; e.gone = 1; if (src && src.stat) src.stat.kills++; this.s.sauves = (this.s.sauves || 0) + 1; this.emit({ k: 'redeem', t: e.id, n }); this.up().forEach(p => { this.fire(p, 'kill', { e, st: e.st }); this.fire(p, 'rachat', { e, src }); }); this.foes().forEach(f => this.foeHook(f, 'deuil', e)); } }
  gainBlock(p, n) { if (p.hp <= 0 || n <= 0) return; p.block += n; if (p.stat) p.stat.block += n; this.emit({ k: 'blk', t: p.id, a: n, bl: p.block }); }
  heal(p, n) { if (p.hp <= 0 || n <= 0) return 0; const a = Math.min(Math.round(n), p.max - p.hp); p.hp += a; this.emit({ k: 'heal', t: p.id, a, hp: p.hp }); return a; }
  st(w, k, n, src) {
    if (!n || w.hp <= 0 || w.gone) return; const d = ST[k]; if (!d) throw Error('statut ' + k); if (n > 0 && !d.g && !d.libre && w.st.resil) { w.st.resil--; if (!w.st.resil) delete w.st.resil; this.emit({ k: 'resil', t: w.id }); return; }
    if (k === 'stun' && n > 0 && w.boss) { if (w.x.sonne && w.x.sonne > this.s.combat.turn - 3) { this.emit({ k: 'resil', t: w.id }); return; } w.x.sonne = this.s.combat.turn; }
    w.st[k] = d.one ? (n > 0 ? 1 : 0) : (w.st[k] || 0) + n; if (d.max) w.st[k] = Math.min(d.max, w.st[k]); if (w.st[k] <= 0 && k !== 'str' && k !== 'dex' || !w.st[k]) delete w.st[k]; if (w.fresh && this.s.combat && this.s.combat.phase === 'enemy' && d.dec) w.fresh[k] = 1;
    this.emit({ k: 'st', t: w.id, s: k, n, v: w.st[k] || 0 }); if (k === 'conv' && n > 0) this.convCheck(w, src);
  }
  pain(p, d, o = {}) { // coup reçu par un joueur
    if (p.hp <= 0) return 0; if (o.atk && p.st.evade) { this.st(p, 'evade', -1); this.emit({ k: 'evade', t: p.id, s: o.src && o.src.id }); return 0; }
    const S = this.sys(p); if (S.coup && p.c) { d = S.coup(this, p, d, o); if (d === false) return 0; if (p.hp <= 0) return 0; }
    const b = o.perce ? 0 : Math.min(p.block, d); p.block -= b; let a = d - b; if (a > 0 && S.perte) a = S.perte(this, p, a, o); p.stat.taken += a; this.emit({ k: 'dmg', t: p.id, a, b, hp: Math.max(0, p.hp - a), bl: p.block, s: o.src && o.src.id }); if (a > 0) this.drop(p, a, o); return a;
  }
  lose(p, n, o = {}) { if (p.hp <= 0 || n <= 0) return; this.emit({ k: 'dmg', t: p.id, a: n, b: 0, hp: Math.max(0, p.hp - n), bl: p.block, self: 1, encre: o.encre }); this.drop(p, n, o); }
  drop(p, a, o) {
    p.hp -= a; if (!o.encre) p.c.lostHp = true;
    if (p.hp <= 0) {
      p.hp = 0; const back = (n, w) => { p.hp = Math.max(1, Math.ceil(n)); this.emit({ k: 'revive', t: p.id, hp: p.hp, w }); };
      if (p.st.reboot) { p.hp = 1; this.st(p, 'reboot', -1); back(p.max * .3, 'Redémarrage'); } else if (p.st.sursis) { p.hp = 1; this.st(p, 'sursis', -1); back(1, 'Pas encore !'); this.st(p, 'evade', 1); } else if (this.has(p, 'protheses') && p.rc.inst !== this.s.act) { p.rc.inst = this.s.act; back(1, 'Instinct'); this.st(p, 'instinct', 1); this.st(p, 'evade', 1); this.emit({ k: 'cine', p: p.id, c: 'instinct', n: 'Instinct', total: 0 }); } else if (this.has(p, 'os_rechange') && !p.rc.os) { p.rc.os = 1; back(p.max * .5, 'Os de rechange'); }
      else { p.st = {}; p.block = 0; const S = this.sys(p); p.c.hand = []; p.c.choice = null; p.c.ended = true; if (S.tombe) S.tombe(this, p, p.c.sys); this.emit({ k: 'down', t: p.id }); return; }
    }
    this.fire(p, 'lose', { ...o, a }); if (o.atk) { this.fire(p, 'hurt', { ...o, a }); this.up().forEach(q => q !== p && this.fire(q, 'allyHurt', { ...o, a, who: p })); }
  }

  /* ── cartes ── */
  draw(p, n) { const c = p.c; for (let i = 0; i < n; i++) { if (c.hand.length >= HAND_MAX) break; if (!c.draw.length) { if (!c.disc.length) break; c.draw = this.shuffle(c.disc); c.disc = []; this.emit({ k: 'shuffle', p: p.id }); } const q = c.draw.pop(), S = this.sys(p); if (S.pioche) S.pioche(this, p, q); c.hand.push(q); this.emit({ k: 'draw', p: p.id, u: q.u }); const d = CARDS[q.id]; if (d.tire) d.tire(this.ctx(p, { card: q })); } }
  addCard(p, id, where, o = {}) { const c = p.c; if (!c) return; const q = { u: this.s.uid++, id, up: 0, ...o }; if (where === 'hand' && c.hand.length >= HAND_MAX) where = 'disc'; const S = this.sys(p); if (where === 'hand' && S.pioche) S.pioche(this, p, q); if (where === 'draw') c.draw.splice(this.int(0, c.draw.length), 0, q); else c[where].push(q); this.emit({ k: 'add', p: p.id, id, w: where }); return q; }
  cost(p, q) { const d = CARDS[q.id]; if (d.cost[0] < 0) return -1; if (q.cz != null) return q.cz; let n = d.cost[q.up]; const S = this.sys(p); if (S.cout) n = S.cout(this, p, q, n, d); if (d.cf && p.c) n += d.cf(this.ctx(p, { card: q })); if (d.t === 'P' && this.has(p, 'livre_vole')) n--; if (p.c && p.c.lourd) n += p.c.lourd; return Math.max(0, n); }
  values(p, q, e) { const d = CARDS[q.id], v = {}; for (const k in d.v) v[k] = Array.isArray(d.v[k]) ? d.v[k][q.up] : d.v[k]; if (d.dyn && p && p.c) Object.assign(v, d.dyn(this.ctx(p, { v, e, card: q }))); return v; }
  playable(p, q) { const s = this.s, d = CARDS[q.id], c = p.c; if (s.phase !== 'combat' || s.combat.phase !== 'player' || c.ended || c.choice || p.hp <= 0) return 'attends'; const k = this.cost(p, q); if (k < 0) return 'injouable'; const S = this.sys(p), w = S.peut ? S.peut(this, p, q, k, d) : k > c.mana ? 'mana' : ''; if (w) return w; if (d.si && !d.si(this.ctx(p, { card: q }))) return 'condition'; for (const e of this.foes()) { const r = this.foeHook(e, 'interdit', p, q, d); if (r) return r; } return ''; }
  a_play(p, a) {
    const c = p.c, i = c ? c.hand.findIndex(q => q.u === a.u) : -1; if (i < 0) return false; const q = c.hand[i], d = CARDS[q.id]; if (this.playable(p, q)) return false; let e = null, al = null;
    if (d.tgt === 'e') { e = this.F(a.t); if (!e || e.hp <= 0 || e.gone) return false; } if (d.tgt === 'ally') { al = this.P(a.t) || p; if (al.hp <= 0) al = p; } const S = this.sys(p), k = this.cost(p, q); if (S.refuse && S.refuse(this, p, q, a, d)) return false;
    c.hand.splice(i, 1); const x = this.ctx(p, { e, a: al, card: q, q: d.vise ? Math.max(0, Math.min(2, a.q | 0)) : 1, o: a }); x.v = this.values(p, q, e); x.cout = k; this.emit({ k: 'play', p: p.id, id: q.id, u: q.u, up: q.up, t: e ? e.id : al ? al.id : null, q: d.vise ? x.q : null });
    if (S.paye) S.paye(this, p, q, k, d, x); else c.mana -= k; const at = this.ev.length; let cine = null; if (d.cine) cine = this.emit({ k: 'cine', p: p.id, c: q.id, n: d.name, t: e && e.id, total: 0 }); c.played++; this.s.combat.cartes++; if (d.t === 'A') c.atk++; if (S.avant) S.avant(this, p, q, d, x); for (const f of this.foes()) this.foeHook(f, 'avantCarte', p, q, d);
    let garde = 0; if (S.pose && S.pose(this, p, q, d, x, a)) garde = 1; else d.fx(x); if (cine) { cine.total = this.ev.slice(at).reduce((n, v) => n + (v.k === 'dmg' && v.t[0] === 'e' && v.s === p.id ? v.a + v.b : 0), 0); p.stat.best = Math.max(p.stat.best, cine.total); if (d.cineMin && cine.total < d.cineMin) cine.non = 1; }
    if (this.s.phase === 'combat' && p.hp > 0) { if (S.apres) S.apres(this, p, q, d, x); this.fire(p, 'play', q); for (const f of this.foes()) this.foeHook(f, 'carte', p, q, d); delete q.cz; if (S.rend) S.rend(q); if (!garde && d.t !== 'P') (d.ex || q.tmp || x.epuise ? c.exh : x.retour && c.hand.length < HAND_MAX ? c.hand : c.disc).push(q); } this.over();
  }
  a_sys(p, a) { const c = p.c, s = this.s; if (s.phase !== 'combat' || s.combat.phase !== 'player' || !c || c.ended || c.choice || p.hp <= 0) return false; const f = this.sys(p).acts && this.sys(p).acts[a.a]; if (!f) return false; const r = f(this, p, a, c.sys); if (r !== false) this.over(); return r; }
  a_pot(p, a) { const s = this.s, id = p.potions[a.i], d = POTIONS[id]; if (!d) return false; if (a.drop) { p.potions.splice(a.i, 1); this.emit({ k: 'potdrop', p: p.id }); return; } if (d.hors && s.phase !== 'combat') { p.potions.splice(a.i, 1); d.fx(this.ctx(p, { a: this.P(a.t) })); return; } if (s.phase !== 'combat' || s.combat.phase !== 'player' || p.c.ended || p.hp <= 0 || p.c.choice) return false; const e = d.tgt === 'e' ? this.F(a.t) : null; if (d.tgt === 'e' && (!e || e.hp <= 0 || e.gone)) return false; p.potions.splice(a.i, 1); this.emit({ k: 'pot', p: p.id, id, t: a.t }); d.fx(this.ctx(p, { e, a: this.P(a.t) })); this.over(); }
  askChoice(p, kind, from, n, title) { const pool = p.c[from]; if (!pool.length) return; p.c.choice = { kind, from, n: Math.min(n, pool.length), title }; this.emit({ k: 'choice', p: p.id }); }
  choicePool(p) { return p.c.choice ? p.c[p.c.choice.from] : []; }
  a_choose(p, a) { if (!p.c || !p.c.choice || !Array.isArray(a.us)) return false; const us = [...new Set(a.us)].filter(u => this.choicePool(p).some(q => q.u === u)); if (us.length !== p.c.choice.n) return false; this.resolveChoice(p, us); this.over(); }
  resolveChoice(p, us) { const c = p.c, ch = c.choice; c.choice = null; for (const u of us) { const pool = c[ch.from], i = pool.findIndex(q => q.u === u); if (i < 0) continue; const q = pool[i]; if (ch.kind === 'retain') { q.ret = 1; continue; } if (ch.kind === 'gratuit') { q.cz = 0; continue; } if (ch.kind === 'copie') { this.addCard(p, q.id, 'hand', { up: q.up, tmp: 1 }); continue; } pool.splice(i, 1); if (ch.kind === 'exhaust') c.exh.push(q); else if (ch.kind === 'discard') c.disc.push(q); else if (ch.kind === 'fetch') { const S = this.sys(p); if (S.pioche) S.pioche(this, p, q); (c.hand.length < HAND_MAX ? c.hand : c.disc).push(q); } } this.emit({ k: 'chosen', p: p.id }); }
  discardHand(p) { const c = p.c, keep = [], S = this.sys(p); for (const q of c.hand) { if (q.ret || CARDS[q.id].garde) { delete q.ret; keep.push(q); } else { if (S.rend) S.rend(q); if (CARDS[q.id].eth) c.exh.push(q); else { delete q.cz; c.disc.push(q); } } } c.hand = keep; this.emit({ k: 'discard', p: p.id }); }

  /* ── fin de tour : valider, changer d'avis, puis seulement résoudre quand tout le monde a validé ── */
  a_end(p) { if (this.s.phase !== 'combat' || this.s.combat.phase !== 'player' || !p.c || p.c.ended || p.c.choice || p.hp <= 0) return false; this.valide(p); }
  a_unend(p) { if (this.s.phase !== 'combat' || this.s.combat.phase !== 'player' || !p.c || !p.c.ended || p.hp <= 0) return false; p.c.ended = false; this.emit({ k: 'unend', p: p.id }); }
  valide(p) { p.c.ended = true; this.emit({ k: 'end', p: p.id }); if (!this.up().every(q => q.c.ended)) return; for (const q of this.up()) { this.endTurn(q); if (this.s.phase !== 'combat') return; } if (this.over()) return; this.enemyPhase(); }
  endTurn(p) {
    const c = p.c, S = this.sys(p); if (S.fin) S.fin(this, p, c.sys); if (this.s.phase !== 'combat' || p.hp <= 0) return; this.fire(p, 'turnEnd'); if (p.st.plate) this.gainBlock(p, p.st.plate); if (p.st.verve) this.st(p, 'verve', -p.st.verve);
    for (const q of c.hand.slice()) { const d = CARDS[q.id]; if (d.finMain && p.hp > 0) d.finMain(this.ctx(p, { card: q })); } if (p.st.brul && p.hp > 0) { const n = p.st.brul; this.st(p, 'brul', -Math.ceil(n / 2)); this.lose(p, n, {}); } if (p.hp > 0) this.discardHand(p); c.lourd = 0; this.over();
  }

  /* ── ennemis ── */
  plan(e, avance) { // e.next : ce tour, e.apres : le suivant (visible pour Ashura)
    const d = ENEMIES[e.k], ai = e.p2 && d.phase2.ai || d.ai; let k; e.next = avance ? null : e.apres; if (ai.seq) { const n = ai.seq.length; e.i = e.i == null || e.i >= n ? 0 : (e.i + 1) % n; k = ai.seq[e.i]; if (d.mv[k].call && this.foes().length >= this.cap()) { e.i = (e.i + 1) % n; k = ai.seq[e.i]; } } else if (ai.open && !e.hist.length) k = ai.open; else { const w = { ...ai.rnd }, h = e.hist; if (h.length > 1 && h[h.length - 1] === h[h.length - 2] && Object.keys(w).length > 1) delete w[h[h.length - 1]]; if (h.length && !d.mv[h[h.length - 1]].a && Object.keys(w).length > 1) delete w[h[h.length - 1]]; if (this.foes().length >= this.cap()) for (const q in w) if (d.mv[q].call && Object.keys(w).length > 1) delete w[q]; k = this.weighted(w); }
    e.hist.push(k); if (e.hist.length > 3) e.hist.shift(); e.apres = this.mkNext(e, k); if (e.next) this.vise(e, e.next);
  }
  mkNext(e, k) { const m = ENEMIES[e.k].mv[k], dm = this.mult().dmg, N = { k, n: m.n }; if (m.a) { N.a = Math.round(m.a[0] * dm); N.x = m.a[1] || 1; N.z = Array.from({ length: N.x }, () => this.int(0, 2)); if (m.z) N.z = Array.from({ length: N.x }, (_, i) => m.z[i % m.z.length]); N.cache = m.cache || (this.s.act % ACTS.length > 1 && this.r() < .25) ? 1 : 0; } N.ic = [m.a && 'atk', (m.b || m.ballb) && 'def', (m.me || m.balls || m.soin) && 'buff', (m.pl || m.add || m.wipe || m.fx && !m.a) && 'debuff', m.call && 'call', m.charge && 'charge'].filter(Boolean); if (m.ment) N.faux = m.ment; return N; }
  vise(e, N) { const m = ENEMIES[e.k].mv[N.k], up = this.up(); if (!m.a) { N.tg = []; return; } N.all = m.all && up.length > 1 ? 1 : 0; const v = this.foeHook(e, 'cible', up); N.tg = m.all ? up.map(p => p.id) : v ? [].concat(v).map(p => p.id) : this.targets(up); }
  targets(up) { const n = up.length > 2 && this.r() < .45 ? 2 : up.length > 1 && this.r() < .3 ? 2 : 1; return this.shuffle(up.slice()).slice(0, n).map(p => p.id); }
  enemyPhase() {
    const s = this.s, C = s.combat; C.phase = 'enemy'; this.emit({ k: 'enemy' });
    for (const e of C.foes.slice()) {
      if (e.hp <= 0 || e.gone) continue; if (e.block && !e.st.fond) { e.block = 0; this.emit({ k: 'blk', t: e.id, a: 0, bl: 0 }); } if (e.st.brul) { const n = e.st.brul; this.st(e, 'brul', -Math.ceil(n / 3)); this.hurt(e, n, { pierce: 1, sort: 'feu', src: this.up()[0] }); if (this.over()) return; } if (e.hp <= 0 || e.gone) continue;
      if (e.st.stun) { this.emit({ k: 'stunned', e: e.id }); this.st(e, 'stun', -1); } else { this.foeMove(e); if (this.over()) return; if (e.st.vite && e.hp > 0 && !e.gone && this.r() < .5) { this.foeMove(e); if (this.over()) return; } } if (e.hp <= 0 || e.gone) continue;
      if (e.st.plate) this.foeBlock(e, e.st.plate); if (e.st.ritual) this.st(e, 'str', e.st.ritual); if (e.st.regen) { this.foeHeal(e, e.st.regen); this.st(e, 'regen', -1); }
    }
    for (const e of this.foes()) for (const k of ['vuln', 'weak', 'frail', 'brume']) if (e.st[k]) this.st(e, k, -1); for (const p of this.up()) { for (const k of ['vuln', 'weak', 'frail']) if (p.st[k] && !p.fresh[k]) this.st(p, k, -1); p.fresh = {}; this.fire(p, 'finEnnemis'); } for (const e of this.foes()) this.foeHook(e, 'fin'); if (this.over()) return; if (C.turn >= 14) this.foes().forEach(e => this.st(e, 'str', 3)); this.foes().forEach(e => this.plan(e)); this.beginTurn();
  }
  foeBlock(e, n) { n = Math.round(n); if (n <= 0) return; e.block += n; this.emit({ k: 'blk', t: e.id, a: n, bl: e.block }); } foeHeal(e, n) { const a = Math.min(Math.round(n), e.max - e.hp); if (a > 0) { e.hp += a; this.emit({ k: 'heal', t: e.id, a, hp: e.hp }); } }
  foeMove(e) {
    const N = e.next, m = ENEMIES[e.k].mv[N.k], s = this.s; let tg = (N.tg || []).map(i => this.P(i)).filter(p => p && p.hp > 0); if (m.a && !tg.length) tg = this.up().slice(0, 1);
    this.emit({ k: 'move', e: e.id, n: m.n, t: m.a ? 'atk' : m.pl || m.add || m.fx ? 'debuff' : m.charge ? 'charge' : 'buff', cine: m.cine ? e.next.k || 1 : 0, say: m.say || 0, an: m.an || 0, tg: tg.map(p => p.id) }); if (m.wipe) tg.forEach(p => { if (p.block) { p.block = 0; this.emit({ k: 'blk', t: p.id, a: 0, bl: 0 }); } });
    let dealt = 0; if (m.a) for (let i = 0; i < N.x; i++) for (const p of tg) { if (e.hp <= 0 || e.gone || p.hp <= 0) continue; dealt += this.pain(p, up1(this.calcFoe(e, p, N.a) * (this.foeHook(e, 'degat', p) ?? 1)), { src: e, atk: 1, z: N.z[i], perce: m.perce }); if (p.st.thorns && e.hp > 0) this.hurt(e, p.st.thorns, { src: p }); if (this.s.phase !== 'combat') return; } if (e.hp <= 0 || e.gone) return;
    const on = (m.a ? tg : this.up()).filter(p => p.hp > 0); if (m.pl) for (const p of on) for (const [k, n] of m.pl) this.st(p, k, n, e); if (m.add) for (const p of on) for (let i = 0; i < m.add[1]; i++) this.addCard(p, m.add[0], m.add[2] || 'disc');
    if (m.b) this.foeBlock(e, m.b * (1 + (s.players.length - 1) * .5)); if (m.me) for (const [k, n] of m.me) this.st(e, k, n); if (m.ballb) this.foes().forEach(f => this.foeBlock(f, m.ballb)); if (m.balls) this.foes().forEach(f => this.st(f, 'str', m.balls)); if (m.leech && dealt) this.foeHeal(e, dealt); if (m.soin) this.foeHeal(e, m.soin * this.mult().hp); if (m.self) this.hurt(e, m.self, { pierce: 1 });
    if (m.fx) m.fx(this, e, on, dealt); if (m.call) for (const k of [].concat(m.call)) this.invoque(k);
  }
  cap() { return this.s.players.length > 1 ? 4 : 3; }
  invoque(k) { if (this.foes().length >= this.cap()) return; const f = this.mkFoe(k); this.s.combat.foes.push(f); this.emit({ k: 'summon', f: clone(f) }); this.foeHook(f, 'start'); this.plan(f, 1); if (this.s.combat.phase === 'player') this.plan(f); return f; }

  /* ── récompenses et hors combat ── */
  win() {
    const s = this.s, kind = s.lastKind; this.emit({ k: 'win' });
    for (const p of s.players) {
      if (p.hp > 0) { const S = this.sys(p); if (S.gagne) S.gagne(this, p, p.c.sys); for (const r of p.relics) { const h = RELICS[r].h; if (h && h.combatEnd) h.combatEnd(this.ctx(p)); } } if (p.hp <= 0) p.hp = Math.ceil(p.max * .2); p.block = 0; p.st = {}; p.c = null; p.ready = 0;
      const base = kind === 'boss' ? this.int(80, 95) : kind === 'elite' ? this.int(28, 38) : this.int(12, 20), gold = Math.round(base * (1 + this.relv(p, 'or'))); p.gold += gold; p.rw = { gold, cards: this.offerCards(p, kind), potion: this.r() < (kind === 'combat' ? .32 : .5) ? this.rand(Object.keys(POTIONS)) : null, relic: kind === 'elite' ? this.rollRelic(p) : null };
      if (kind === 'boss' && !s.secret && (s.act + 1) % ACTS.length) { { let m = p.relics.some(r => RELICS[r].gm); p.rw.brel = this.shuffle(Object.keys(RELICS).filter(r => RELICS[r].r === 4 && !this.has(p, r))).filter(r => { if (!RELICS[r].gm) return true; if (m) return false; m = true; return true; }).slice(0, 3); } p.hp = Math.min(p.max, p.hp + Ctx0(p, s)); }
    } s.combat = null; s.phase = 'reward'; this.emit({ k: 'phase' });
  }
  pool(h) { return Object.values(CARDS).filter(c => c.h === h && !c.recto && c.r >= 1 && c.r <= 3); } pickCard(h, f) { const l = this.pool(h).filter(f || (() => 1)); return l.length ? this.rand(l).id : 'n_chili_dog'; }
  offerCards(p, kind, rar) { const n = Math.max(1, 3 + this.relv(p, 'choix')), out = []; for (let i = 0; i < n * 20 && out.length < n; i++) { const r = rar || (kind === 'boss' ? 3 : +this.weighted(kind === 'elite' ? { 1: 42, 2: 42, 3: 16 } : { 1: 60, 2: 33, 3: 7 })), id = this.pickCard(this.r() < .12 && !rar ? 'neutre' : p.hero, c => c.r === r); if (!out.some(c => c.id === id)) out.push({ id, up: this.has(p, 'compas_circle') || this.r() < .07 * (this.s.act % ACTS.length) ? 1 : 0 }); } return out; }
  rollRelic(p, r) { const own = k => this.has(p, k), t = r || +this.weighted({ 1: 50, 2: 33, 3: 17 }); for (const k of [t, 2, 1, 3]) { const l = Object.keys(RELICS).filter(i => RELICS[i].r === k && !own(i) && !(RELICS[i].gm && p.relics.some(q => RELICS[q].gm)) && (!RELICS[i].pour || RELICS[i].pour === p.hero)); if (l.length) return this.rand(l); } return null; }
  giveRelic(p, r) { if (!r || this.has(p, r)) return; p.relics.push(r); if (RELICS[r].pickup) RELICS[r].pickup(this, p); this.emit({ k: 'gain', p: p.id, r }); } gainRelic(p, r) { const k = this.rollRelic(p, r); if (!k) { p.gold += 50; return '50 pièces'; } this.giveRelic(p, k); return RELICS[k].n; }
  gainPotion(p, id) { if (p.potions.length < 3) p.potions.push(id || this.rand(Object.keys(POTIONS))); } gold(p, n) { p.gold = Math.max(0, p.gold + n); } addDeck(p, id, up = 0) { p.deck.push({ u: this.s.uid++, id, up }); } loseOut(p, n) { p.hp = Math.max(1, p.hp - n); }
  pick(p, why, n) { const l = this.pickPool(p, why); if (l.length) p.pk = { why, n: Math.min(n, l.length) }; } pickPool(p, why) { return p.deck.filter(q => why === 'upgrade' ? !q.up && CARDS[q.id].t !== 'X' : why === 'dup' ? CARDS[q.id].t !== 'X' : true); } offer(p, r) { p.of = this.offerCards(p, 'combat', r); } upRand(p, n) { this.shuffle(this.pickPool(p, 'upgrade')).slice(0, n).forEach(q => q.up = 1); }
  a_pick(p, a) { if (!p.pk) return false; const q = this.pickPool(p, p.pk.why).find(c => c.u === a.u); if (!q) return false; if (p.pk.why === 'upgrade') q.up = 1; else if (p.pk.why === 'dup') this.addDeck(p, q.id, q.up); else p.deck.splice(p.deck.indexOf(q), 1); this.emit({ k: 'picked', p: p.id, why: p.pk.why, id: q.id }); if (p.pk.pay) { p.gold -= p.pk.pay; p.rm++; if (p.shop) p.shop.rm = 1; } if (--p.pk.n <= 0) p.pk = null; }
  a_unpick(p) { if (!p.pk || !p.pk.opt) return false; p.pk = null; } a_offer(p, a) { if (!p.of) return false; if (a.i >= 0) { const c = p.of[a.i]; if (!c) return false; this.addDeck(p, c.id, c.up); this.emit({ k: 'gaincard', p: p.id, id: c.id }); } p.of = null; }
  a_rw(p, a) { const w = p.rw; if (!w || this.s.phase !== 'reward' || p.ready) return false; if (a.w === 'card' && w.cards) { const c = w.cards[a.i]; if (!c) return false; this.addDeck(p, c.id, c.up); w.cards = null; this.emit({ k: 'gaincard', p: p.id, id: c.id }); } else if (a.w === 'potion' && w.potion) { if (p.potions.length >= 3) return false; p.potions.push(w.potion); w.potion = null; } else if (a.w === 'relic' && w.relic) { this.giveRelic(p, w.relic); w.relic = null; } else if (a.w === 'brel' && w.brel) { const r = w.brel[a.i]; if (!r) return false; this.giveRelic(p, r); w.brel = null; } else return false; }
  a_bless(p, a) { if (this.s.phase !== 'bless' || !p.bl || p.blessed) return false; const b = BLESSINGS[p.bl[a.i]]; if (!b) return false; p.blessed = 1; b.fx(this, p); }
  a_event(p, a) { const s = this.s; if (s.phase !== 'event' || p.evr) return false; const o = EVENTS[s.ev].o[a.i]; if (!o || o.ok && !o.ok(this, p)) return false; p.evr = o.fx(this, p) || '…'; this.emit({ k: 'evr', p: p.id }); }
  a_chest(p) { if (this.s.phase !== 'treasure' || p.chest) return false; p.chest = this.rollRelic(p) || 'none'; this.giveRelic(p, p.chest === 'none' ? null : p.chest); p.gold += 20; }
  a_rest(p, a) { if (this.s.phase !== 'rest' || p.resto) return false; if (a.o === 'sleep') { p.resto = 'sleep'; this.heal(p, p.max * (this.s.dif ? .24 : .3)); if (this.has(p, 'hamac')) this.upRand(p, 1); } else if (a.o === 'smith') { if (!this.pickPool(p, 'upgrade').length) return false; p.resto = 'smith'; this.pick(p, 'upgrade', 1); } else if (a.o === 'help') { const q = this.P(a.t); if (!q || q === p) return false; p.resto = 'help'; this.heal(q, q.max * .22); this.heal(p, p.max * .1); } else return false; }
  genShop(p) {
    const k = this.has(p, 'badge') ? .75 : 1, cd = (h, f) => { const id = this.pickCard(h, f), r = CARDS[id].r || 1; return { id, up: 0, g: Math.round([0, 48, 74, 140][r] * (.9 + this.r() * .2) * k) }; }, cards = [], u = c => !cards.some(q => q.id === c.id); for (let i = 0; i < 5; i++) cards.push(cd(p.hero, c => u(c) && c.r <= (this.r() < .22 ? 3 : 2))); for (let i = 0; i < 2; i++) cards.push(cd('neutre', u));
    const rel = []; for (let i = 0; i < 8 && rel.length < 3; i++) { const r = this.rollRelic(p); if (r && !rel.some(q => q.id === r)) rel.push({ id: r, g: Math.round([0, 135, 185, 240][RELICS[r].r] * (.93 + this.r() * .14) * k) }); } return { cards, relics: rel, potions: this.shuffle(Object.keys(POTIONS)).slice(0, 3).map(id => ({ id, g: Math.round(this.int(42, 58) * k) })), rm: 0, rmg: Math.round((60 + 20 * p.rm) * k) };
  }
  a_buy(p, a) { const S = p.shop; if (!S || this.s.phase !== 'shop' || p.ready) return false; if (a.w === 'rm') { if (S.rm || p.gold < S.rmg) return false; p.pk = { why: 'remove', n: 1, pay: S.rmg, opt: 1 }; return; } const it = (S[a.w] || [])[a.i]; if (!it || it.x || p.gold < it.g) return false; if (a.w === 'potions' && p.potions.length >= 3) return false; p.gold -= it.g; it.x = 1; if (a.w === 'cards') this.addDeck(p, it.id, it.up); else if (a.w === 'relics') this.giveRelic(p, it.id); else p.potions.push(it.id); this.emit({ k: 'buy', p: p.id }); }
}
const Ctx0 = (p, s) => Math.ceil((p.max - p.hp) * [.65, .5, .4][s.dif || 0]);

/* Texte d'une carte, avec les valeurs réelles si on est en combat. */
export function cardText(g, p, q, e) {
  const d = CARDS[q.id], live = g && p && p.c, raw = d.v, base = k => Array.isArray(raw[k]) ? raw[k][q.up] : raw[k], v = g && p ? g.values(p, q, e) : Object.fromEntries(Object.keys(raw).map(k => [k, base(k)])), fin = (k, n) => !live ? n : ['d', 'da', 'dr', 'pd', 'pa', 'rd'].includes(k) && d.t !== 'S' ? g.calc(p, k === 'd' ? e : null, n).d : ['b', 'ba', 'bt', 'pb', 'rb'].includes(k) ? g.calcBlock(p, n) : n;
  return accord(d.txt.replace(/\{\+([^}]*)\}/g, (_, t) => q.up ? t : '').replace(/\{(\w+)\}/g, (_, k) => { const b = base(k) ?? 0, n = fin(k, v[k] ?? b); return `<b class="${n > b ? 'hi' : n < b ? 'lo' : q.up && Array.isArray(raw[k]) && raw[k][1] !== raw[k][0] ? 'hi' : ''}">${n}</b>`; }).replace(/\[([^\]]+)\]/g, '<i>$1</i>'));
}
