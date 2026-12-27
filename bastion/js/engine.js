// Moteur de règles. Aucun affichage : l'hôte l'exécute, diffuse l'état et une liste d'événements à animer.
import { CARDS, HEROES } from './cards.js';
import { ST, RELICS, POTIONS, ENEMIES, ACTS, EVENTS, BLESSINGS, DRONES, CROPS } from './world.js';

export const ROWS = 10, COLS = 5, HAND_MAX = 10, BATT_MAX = 12;
const clone = o => JSON.parse(JSON.stringify(o));

/* Contexte passé aux effets de cartes, reliques, statuts et potions. */
class Ctx {
  constructor(g, p, o = {}) { this.g = g; this.p = p; this.e = o.e || null; this.a = o.a || null; this.card = o.card || null; this.v = o.v || {}; }
  get s() { return this.g.s; }
  get c() { return this.p.c; }
  as(p) { return new Ctx(this.g, p); }
  def(c) { return CARDS[c.id]; }
  n(k) { return this.p.st[k] || 0; }
  hit(d, n = 1) { for (let i = 0; i < n && this.e.hp > 0 && !this.e.gone && this.p.hp > 0; i++) this.g.strike(this.p, this.e, d); }
  hitAll(d, n = 1) { for (let i = 0; i < n; i++) this.g.foes().slice().forEach(e => this.p.hp > 0 && this.g.strike(this.p, e, d)); }
  hitRand(d, n = 1) { for (let i = 0; i < n; i++) { const f = this.g.foes(); if (f.length && this.p.hp > 0) this.g.strike(this.p, this.g.rand(f), d); } }
  block(b, who, raw) { this.g.gainBlock(who || this.p, raw ? b : this.g.calcBlock(this.p, b)); }
  blockAll(b, raw) { this.g.up().forEach(p => this.block(b, p, raw)); }
  me(k, n) { this.g.st(this.p, k, n, this.p); }
  foe(k, n) { if (this.e && this.e.hp > 0 && !this.e.gone && n) this.g.st(this.e, k, n, this.p); }
  foes(k, n) { this.g.foes().slice().forEach(e => this.g.st(e, k, n, this.p)); }
  clear(k) { if (this.p.st[k]) this.g.st(this.p, k, -this.p.st[k], this.p); }
  draw(n) { this.g.draw(this.p, n); }
  mana(n) { this.p.c.mana += n; this.g.emit({ k: 'mana', p: this.p.id, n: this.p.c.mana }); }
  heal(n, who) { this.g.heal(who || this.p, n); }
  lose(n) { this.g.lose(this.p, n, {}); }
  add(id, where, n = 1, o = {}) { for (let i = 0; i < n; i++) this.g.addCard(this.p, id, where, o); }
  drone(k) { this.g.deploy(this, k); }
  plant(k) { this.g.plantCrop(this, k); }
  choose(kind, from, n, title) { this.g.askChoice(this.p, kind, from, n, title); }
  taunt() { this.g.foes().forEach(e => { if (e.next && e.next.a) e.next.tg = [this.p.id]; }); this.g.emit({ k: 'taunt', p: this.p.id }); }
}

export class Game {
  constructor(s) { this.s = s; this.ev = []; }
  emit(e) { this.ev.push(e); return e; }
  take() { const e = this.ev; this.ev = []; return e; }

  /* ── hasard ── */
  r() { let t = (this.s.rs = (this.s.rs + 0x6D2B79F5) | 0); t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  int(a, b) { return a + Math.floor(this.r() * (b - a + 1)); }
  rand(a) { return a[Math.floor(this.r() * a.length)]; }
  shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(this.r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  weighted(o) { const k = Object.keys(o); let t = this.r() * k.reduce((s, i) => s + o[i], 0); for (const i of k) if ((t -= o[i]) < 0) return i; return k[k.length - 1]; }

  /* ── création ── */
  static create(players, { seed = (Math.random() * 2 ** 31) | 0, asc = 0 } = {}) {
    const g = new Game({ v: 1, seed, rs: seed, asc, act: 0, loop: 0, floor: 0, phase: 'bless', players: [], map: null, pos: null, votes: {}, combat: null, uid: 1, seen: [], stats: {} });
    g.s.players = players.map(q => g.newPlayer(q));
    for (const p of g.s.players) { p.bl = g.shuffle(BLESSINGS.map((_, i) => i)).slice(0, 3); }
    g.genMap();
    return g;
  }
  newPlayer(q) {
    const h = HEROES[q.hero];
    const p = { id: q.id, name: q.name, hero: q.hero, hp: h.hp, max: h.hp, gold: 60, deck: [], relics: [h.relic], potions: [], rc: {}, block: 0, st: {}, c: null, rm: 0, stat: { dmg: 0, taken: 0, kills: 0, best: 0, block: 0 } };
    for (const d of h.deck) { const [id, n] = d.split('*'); for (let i = 0; i < (+n || 1); i++) p.deck.push({ u: this.s.uid++, id, up: 0 }); }
    return p;
  }
  P(id) { return this.s.players.find(p => p.id === id); }
  up() { return this.s.players.filter(p => p.hp > 0); }
  foes() { return this.s.combat ? this.s.combat.foes.filter(e => e.hp > 0 && !e.gone) : []; }
  F(id) { return this.s.combat && this.s.combat.foes.find(e => e.id === id); }
  has(p, r) { return p.relics.includes(r); }
  ctx(p, o) { return new Ctx(this, p, o); }

  /* ── carte du donjon ── */
  genMap() {
    const g = this, rows = [];
    for (let r = 0; r < ROWS; r++) rows.push(Array(COLS).fill(null));
    const mk = (r, c) => rows[r][c] || (rows[r][c] = { id: r + '-' + c, r, c, to: [], x: (g.r() - .5) * .5, y: (g.r() - .5) * .4 });
    const starts = g.shuffle([0, 1, 2, 3, 4]).slice(0, 3).concat(g.int(0, 4));
    for (const c0 of starts) {
      let c = c0; mk(0, c);
      for (let r = 0; r < ROWS - 1; r++) {
        let n = Math.max(0, Math.min(COLS - 1, c + g.int(-1, 1)));
        if (n !== c && rows[r][n] && rows[r][n].to.includes((r + 1) + '-' + c)) n = c; // pas de croisement
        const a = mk(r, c), b = mk(r + 1, n);
        if (!a.to.includes(b.id)) a.to.push(b.id);
        c = n;
      }
    }
    const parents = n => rows[n.r - 1] ? rows[n.r - 1].filter(q => q && q.to.includes(n.id)) : [];
    for (let r = 0; r < ROWS; r++) for (const n of rows[r]) {
      if (!n) continue;
      if (r === 0) n.t = 'combat'; else if (r === 5) n.t = 'treasure'; else if (r === ROWS - 1) n.t = 'rest';
      else {
        const w = { combat: 42, event: 24, elite: r >= 3 ? 16 : 0, rest: r >= 3 && r < ROWS - 2 ? 10 : 0, shop: r >= 2 ? 11 : 0 };
        for (const q of parents(n)) if (q.t !== 'combat' && q.t !== 'event') w[q.t] = 0;
        n.t = g.weighted(w);
      }
      if (r === ROWS - 1) n.to = ['boss'];
    }
    if (!rows.some(R => R.some(n => n && n.t === 'shop'))) { const c = rows.flat().filter(n => n && n.r > 2 && n.r < 9 && n.r !== 5 && n.t === 'combat'); if (c.length) g.rand(c).t = 'shop'; }
    g.s.map = { rows: rows.map(R => R.filter(Boolean)) }; g.s.pos = null; g.s.path = []; g.s.votes = {}; g.s.fights = 0;
  }
  node(id) { return id === 'boss' ? { id: 'boss', r: ROWS, t: 'boss', to: [] } : this.s.map.rows.flat().find(n => n.id === id); }
  reachable() { return this.s.pos ? this.node(this.s.pos).to : this.s.map.rows[0].map(n => n.id); }

  /* ── actions des joueurs ── */
  act(pid, a) {
    const p = this.P(pid), s = this.s; if (!p || !a) return false;
    const f = this['a_' + a.k]; if (typeof f !== 'function') return false;
    const ok = f.call(this, p, a) !== false;
    if (s.phase === 'bless' && p.blessed && !p.ready) this.setReady(p);
    this.settle();
    return ok;
  }
  settle() { // joueurs absents : jouent automatiquement
    for (let i = 0; i < 60; i++) {
      const s = this.s, w = s.players.find(p => p.away && this.waiting(p)); if (!w) break;
      if (!s.players.some(p => !p.away)) break;
      if (s.phase === 'combat') { if (w.c.choice) this.resolveChoice(w, this.choicePool(w).slice(0, w.c.choice.n).map(c => c.u)); this.endTurn(w); }
      else { w.pk = w.of = null; this.setReady(w); }
    }
  }
  waiting(p) {
    const s = this.s;
    if (s.phase === 'combat') return s.combat.phase === 'player' && p.hp > 0 && !p.c.ended;
    if (s.phase === 'map') return false;
    return ['bless', 'reward', 'shop', 'rest', 'event', 'treasure'].includes(s.phase) && !p.ready;
  }
  setReady(p) {
    if (p.pk || p.of) return false;
    p.ready = 1; this.emit({ k: 'ready', p: p.id });
    if (this.s.players.every(q => q.ready)) this.advance();
  }
  advance() {
    const s = this.s; for (const p of s.players) { p.ready = 0; p.rw = p.shop = p.evr = p.bl = p.chest = p.resto = null; }
    if (s.phase === 'reward' && s.lastKind === 'boss') {
      s.act++;
      if (s.act % ACTS.length === 0) { s.phase = 'victory'; this.emit({ k: 'phase' }); return; }
      this.genMap();
    }
    s.phase = 'map'; s.ev = null; this.emit({ k: 'phase' });
  }
  a_ready(p) { if (!this.waiting(p) || this.s.phase === 'combat') return false; return this.setReady(p); }
  a_cont(p) { const s = this.s; if (s.phase !== 'victory') return false; s.loop++; this.genMap(); for (const q of s.players) { q.hp = q.max; } s.phase = 'map'; this.emit({ k: 'phase' }); }
  a_vote(p, a) {
    const s = this.s; if (s.phase !== 'map' || !this.reachable().includes(a.n)) return false;
    s.votes[p.id] = a.n; this.emit({ k: 'vote', p: p.id, n: a.n }); this.tally();
  }
  tally() {
    const s = this.s; if (s.phase !== 'map') return;
    const v = s.players.filter(q => !q.away); if (!v.length || !v.every(q => s.votes[q.id])) return;
    const c = {}; v.forEach(q => c[s.votes[q.id]] = (c[s.votes[q.id]] || 0) + 1);
    const m = Math.max(...Object.values(c)); this.enter(this.rand(Object.keys(c).filter(k => c[k] === m)));
  }
  enter(id) {
    const s = this.s, n = this.node(id), act = ACTS[s.act % ACTS.length]; s.pos = id; s.path.push(id); s.votes = {}; s.floor++;
    this.emit({ k: 'travel', n: id, t: n.t });
    for (const p of s.players) p.ready = 0;
    if (n.t === 'combat') { s.fights++; const pool = s.fights <= 2 ? act.easy : act.hard; let i = this.int(0, pool.length - 1); if (s.lastPool === (pool === act.easy) && i === s.lastEnc) i = (i + 1) % pool.length; s.lastEnc = i; s.lastPool = pool === act.easy; this.startCombat('combat', pool[i]); }
    else if (n.t === 'elite') { let i = this.int(0, act.elite.length - 1); if (s.lastEl === s.act + ':' + i) i = (i + 1) % act.elite.length; s.lastEl = s.act + ':' + i; this.startCombat('elite', act.elite[i]); }
    else if (n.t === 'boss') this.startCombat('boss', act.boss);
    else if (n.t === 'event') { let pool = Object.keys(EVENTS).filter(k => !s.seen.includes(k)); if (!pool.length) { s.seen = []; pool = Object.keys(EVENTS); } s.ev = this.rand(pool); s.seen.push(s.ev); s.phase = 'event'; this.emit({ k: 'phase' }); }
    else if (n.t === 'shop') { for (const p of s.players) p.shop = this.genShop(p); s.phase = 'shop'; this.emit({ k: 'phase' }); }
    else if (n.t === 'rest') { s.phase = 'rest'; this.emit({ k: 'phase' }); }
    else if (n.t === 'treasure') { s.phase = 'treasure'; this.emit({ k: 'phase' }); }
  }

  /* ── combat ── */
  mult() { const s = this.s; const n = s.players.length - 1; return { dmg: (1 + .05 * s.asc) * (1 + .45 * s.loop) * (1 + .15 * n), hp: (1 + .07 * s.asc) * (1 + .7 * s.loop) * (1 + 1.1 * n + .14 * n * n) }; }
  mkFoe(k) {
    const d = ENEMIES[k], hp = Math.round(this.int(d.hp[0], d.hp[1]) * this.mult().hp);
    return { id: 'e' + this.s.uid++, k, hp, max: hp, block: 0, st: {}, hist: [], boss: d.boss || 0, elite: d.elite || 0 };
  }
  startCombat(kind, group) {
    const s = this.s; s.phase = 'combat'; s.lastKind = kind;
    s.combat = { kind, turn: 0, phase: 'player', foes: group.map(k => this.mkFoe(k)) };
    if (kind === 'elite' && group[0] === 'double') s.combat.foes[0].as = this.rand(s.players).hero;
    for (const p of s.players) {
      if (p.hp <= 0) p.hp = 1;
      p.block = 0; p.st = {}; p.fresh = {};
      p.c = { hand: [], draw: this.shuffle(clone(p.deck)), disc: [], exh: [], mana: 0, played: 0, atk: 0, drones: [], slots: 3, crops: [], plots: 3, ended: false, choice: null };
    }
    this.emit({ k: 'phase' }); this.emit({ k: 'combat', kind, foes: clone(s.combat.foes) });
    for (const p of s.players) this.fire(p, 'start');
    this.foes().forEach(e => this.plan(e));
    this.beginTurn();
  }
  fire(p, hook, arg) {
    if (!p.c) return; const x = this.ctx(p);
    for (const r of p.relics.slice()) { const h = RELICS[r].h; if (h && h[hook]) { h[hook](x, 1, arg); if (hook !== 'play') this.emit({ k: 'relic', p: p.id, r }); } }
    for (const k of Object.keys(p.st)) { const d = ST[k]; if (p.st[k] && d.h && d.h[hook]) d.h[hook](x, p.st[k], arg); }
  }
  beginTurn() {
    const s = this.s, C = s.combat; if (s.phase !== 'combat') return;
    C.turn++; C.phase = 'player'; this.emit({ k: 'turn', n: C.turn });
    for (const p of this.up()) {
      const c = p.c;
      if (p.st.garde1) this.st(p, 'garde1', -1); else if (!p.st.fond && p.block) { p.block = 0; this.emit({ k: 'blk', t: p.id, a: 0, bl: 0 }); }
      delete p.st.piquant;
      const relic = f => p.relics.reduce((n, r) => n + (RELICS[r][f] || 0), 0);
      c.mana = (this.has(p, 'the') ? c.mana : 0) + 3 + relic('mana') + (p.st.manaup || 0) + (p.st.manap || 0); delete p.st.manap;
      c.ended = false; c.played = 0; c.atk = 0; c.keep = 0;
      const n = 5 + relic('draw') + (p.st.pioche || 0) + (p.st.piochep || 0) - (p.st.silence || 0); delete p.st.piochep; delete p.st.silence;
      this.draw(p, Math.max(1, n));
      if (C.turn > 1) this.grow(this.ctx(p));
      this.fire(p, 'turnStart'); if (C.turn === 1) this.fire(p, 'draw1');
      if (p.st.stratege) c.drones.slice().forEach(d => this.droneFire(this.ctx(p), d, 0));
      c.lostHp = false;
      if (this.over()) return;
    }
  }
  over() { // vérifie la fin du combat
    const s = this.s; if (s.phase !== 'combat') return true;
    if (!this.up().length) { s.phase = 'over'; this.emit({ k: 'over' }); return true; }
    if (!this.foes().length) { this.win(); return true; }
    return false;
  }

  /* ── calculs ── */
  calc(p, e, base) {
    let d = base + (p.st.str || 0) + (p.st.rage || 0); if (p.c && this.has(p, 'taillecrayon') && !p.c.tc) d += 8;
    let crit = false;
    if (p.st.instinct) d *= 1.5; if (p.st.weak) d *= .75;
    if (e) { if (e.st.vuln) d *= 1.5; if (e.st.mark) { crit = true; d *= p.st.perfec ? 2 : 1.5; } }
    return { d: Math.max(0, Math.floor(d + 1e-6)), crit };
  }
  calcBlock(p, b) { b += p.st.dex || 0; if (p.st.frail) b *= .75; return Math.max(0, Math.floor(b)); }
  calcFoe(e, p, base) { let d = base + (e.st.str || 0); if (e.st.weak) d *= .75; if (p && p.st.vuln) d *= 1.5; d = Math.max(0, Math.floor(d + 1e-6)); if (p && p.st.newton && d > 8) d = Math.max(8, d - p.st.newton); return d; }
  strike(p, e, base) {
    const { d, crit } = this.calc(p, e, base); p.c.tc = 1;
    if (crit) this.st(e, 'mark', -1);
    this.hurt(e, d, { src: p, atk: 1, crit });
    if (e.hp > 0 && !e.gone && p.st.aduz) this.st(e, 'tar', p.st.aduz, p);
    if (e.st.thorns && !e.gone) this.pain(p, e.st.thorns, { src: e, thorns: 1 });
  }
  hurt(e, d, o = {}) { // dégâts à un ennemi
    if (e.hp <= 0 || e.gone || d <= 0 && !o.atk) return 0;
    const b = o.pierce ? 0 : Math.min(e.block, d); e.block -= b; const a = Math.min(e.hp, d - b); e.hp -= a;
    if (o.src && o.src.stat) { o.src.stat.dmg += a + b; }
    this.emit({ k: 'dmg', t: e.id, a: d - b, b, hp: e.hp, bl: e.block, crit: o.crit ? 1 : 0, s: o.src && o.src.id, tar: o.tar ? 1 : 0 });
    if (e.hp <= 0) this.kill(e, o.src); else {
      const ph = ENEMIES[e.k].phase2;
      if (ph && !e.p2 && e.hp <= e.max * ph.hp) { e.p2 = 1; for (const k of ['vuln', 'weak', 'tar', 'doubt']) if (e.st[k]) { e.st[k] = Math.floor(e.st[k] / 2) || undefined; if (!e.st[k]) delete e.st[k]; } ph.st.forEach(([k, n]) => this.st(e, k, n)); this.emit({ k: 'phase2', e: e.id, say: ph.say }); }
      if ((e.st.doubt || 0) >= e.hp) this.redeem(e, o.src);
    }
    return a;
  }
  kill(e, src) { e.hp = 0; e.st = {}; e.block = 0; if (src && src.stat) src.stat.kills++; this.emit({ k: 'die', t: e.id }); this.up().forEach(p => this.fire(p, 'kill', e)); }
  redeem(e, src) { if (e.gone || e.hp <= 0) return; e.gone = 1; if (src && src.stat) src.stat.kills++; this.s.players.forEach(p => { p.gold += 8; }); this.emit({ k: 'redeem', t: e.id }); this.up().forEach(p => this.fire(p, 'kill', e)); }
  gainBlock(p, n) { if (p.hp <= 0 || n <= 0) return; p.block += n; if (p.stat) p.stat.block += n; this.emit({ k: 'blk', t: p.id, a: n, bl: p.block }); }
  heal(p, n) { if (p.hp <= 0 || n <= 0) return; const a = Math.min(n, p.max - p.hp); p.hp += a; this.emit({ k: 'heal', t: p.id, a, hp: p.hp }); }
  st(w, k, n, src) {
    if (!n || w.hp <= 0 || w.gone) return; const d = ST[k];
    if (n > 0 && !d.g && w.st.resil) { w.st.resil--; if (!w.st.resil) delete w.st.resil; this.emit({ k: 'resil', t: w.id }); return; }
    w.st[k] = d.one ? 1 : (w.st[k] || 0) + n; if (k === 'batt') w.st[k] = Math.min(BATT_MAX, w.st[k]);
    if (w.st[k] <= 0 && k !== 'str' && k !== 'dex' || !w.st[k]) delete w.st[k];
    if (w.fresh && this.s.combat && this.s.combat.phase === 'enemy' && d.dec) w.fresh[k] = 1;
    this.emit({ k: 'st', t: w.id, s: k, n, v: w.st[k] || 0 });
    if (k === 'doubt' && w.st.doubt >= w.hp) this.redeem(w, src);
    if (n > 0 && k === 'mark' && src && src.st && src.st.image) this.gainBlock(src, src.st.image);
    if (n > 0 && k === 'rage' && w.st.hyper) this.gainBlock(w, w.st.hyper);
  }
  pain(p, d, o = {}) { // coup reçu par un joueur (o.src = ennemi)
    if (p.hp <= 0) return 0;
    if (o.atk && p.st.evade) { this.st(p, 'evade', -1); this.emit({ k: 'evade', t: p.id, s: o.src && o.src.id }); return 0; }
    const b = Math.min(p.block, d); p.block -= b; let a = d - b, def = 0;
    if (a > 0 && o.atk && (p.st.engourdi || this.has(p, 'asymbolie'))) { def = p.st.engourdi ? a : Math.floor(a / 3); a -= def; }
    p.stat.taken += a;
    this.emit({ k: 'dmg', t: p.id, a, b, hp: Math.max(0, p.hp - a), bl: p.block, s: o.src && o.src.id });
    if (def) this.st(p, 'pain', def);
    if (a > 0) this.drop(p, a, o);
    return a;
  }
  lose(p, n, o) { if (p.hp <= 0 || n <= 0) return; this.emit({ k: 'dmg', t: p.id, a: n, b: 0, hp: Math.max(0, p.hp - n), bl: p.block, self: 1 }); this.drop(p, n, o); }
  drop(p, a, o) {
    p.hp -= a; p.c.lostHp = true;
    if (p.hp <= 0) {
      p.hp = 0;
      const back = (n, w) => { p.hp = Math.max(1, Math.ceil(n)); this.emit({ k: 'revive', t: p.id, hp: p.hp, w }); };
      if (p.st.reboot) { p.hp = 1; this.st(p, 'reboot', -1); back(p.max * .3, 'Redémarrage'); }
      else if (this.has(p, 'protheses') && p.rc.inst !== this.s.act) { p.rc.inst = this.s.act; back(1, 'Instinct'); this.st(p, 'instinct', 1); this.st(p, 'evade', 1); this.emit({ k: 'cine', p: p.id, c: 'instinct', n: 'Instinct', total: 0 }); }
      else if (this.has(p, 'origami') && !p.rc.origami) { p.rc.origami = 1; back(p.max * .5, 'Cœur en origami'); }
      else { p.st = {}; p.block = 0; p.c.hand = []; p.c.drones = []; p.c.crops = []; p.c.choice = null; p.c.ended = true; this.emit({ k: 'down', t: p.id }); return; }
    }
    this.fire(p, 'lose', o);
    if (o.atk) { this.fire(p, 'hurt', o); this.up().forEach(q => q !== p && this.fire(q, 'allyHurt', { ...o, who: p })); }
  }

  /* ── cartes en main ── */
  draw(p, n) {
    const c = p.c; for (let i = 0; i < n; i++) {
      if (c.hand.length >= HAND_MAX) break;
      if (!c.draw.length) { if (!c.disc.length) break; c.draw = this.shuffle(c.disc); c.disc = []; this.emit({ k: 'shuffle', p: p.id }); }
      const q = c.draw.pop(); c.hand.push(q); this.emit({ k: 'draw', p: p.id, u: q.u });
    }
  }
  addCard(p, id, where, o = {}) {
    const q = { u: this.s.uid++, id, up: 0, ...o }, c = p.c; if (!c) return;
    if (where === 'hand' && c.hand.length >= HAND_MAX) where = 'disc';
    if (where === 'draw') c.draw.splice(this.int(0, c.draw.length), 0, q); else c[where].push(q);
    this.emit({ k: 'add', p: p.id, id, w: where });
  }
  cost(p, q) { const d = CARDS[q.id]; if (d.cost[0] < 0) return -1; if (q.cz != null) return q.cz; let n = d.cost[q.up]; if (d.cf && p.c) n += d.cf(this.ctx(p)); if (d.t === 'P' && this.has(p, 'livre')) n--; return Math.max(0, n); }
  values(p, q, e) { const d = CARDS[q.id], v = {}; for (const k in d.v) v[k] = Array.isArray(d.v[k]) ? d.v[k][q.up] : d.v[k]; if (d.dyn && p && p.c) Object.assign(v, d.dyn(this.ctx(p, { v, e, card: q }))); return v; }
  playable(p, q) {
    const s = this.s, d = CARDS[q.id], c = p.c; if (s.phase !== 'combat' || s.combat.phase !== 'player' || c.ended || c.choice || p.hp <= 0) return 'attends';
    const k = this.cost(p, q); if (k < 0) return 'injouable'; if (k > c.mana) return 'mana';
    if (d.sc && (p.st.star || 0) < d.sc) return 'etoiles'; if (d.bc && (p.st.batt || 0) < d.bc) return 'batterie';
    return '';
  }
  a_play(p, a) {
    const c = p.c, i = c ? c.hand.findIndex(q => q.u === a.u) : -1; if (i < 0) return false;
    const q = c.hand[i], d = CARDS[q.id]; if (this.playable(p, q)) return false;
    let e = null, al = null;
    if (d.tgt === 'e') { e = this.F(a.t); if (!e || e.hp <= 0 || e.gone) return false; }
    if (d.tgt === 'ally') { al = this.P(a.t) || p; if (al.hp <= 0) al = p; }
    c.hand.splice(i, 1); c.mana -= this.cost(p, q);
    if (d.sc) this.st(p, 'star', -d.sc); if (d.bc) this.st(p, 'batt', -d.bc);
    const x = this.ctx(p, { e, a: al, card: q }); x.v = this.values(p, q, e);
    this.emit({ k: 'play', p: p.id, id: q.id, u: q.u, up: q.up, t: e ? e.id : al ? al.id : null, mana: c.mana });
    let at = this.ev.length, cine = null; if (d.cine) cine = this.emit({ k: 'cine', p: p.id, c: d.cine, n: d.name, t: e && e.id, total: 0 });
    c.played++; if (d.t === 'A') c.atk++;
    d.fx(x);
    if (cine) { cine.total = this.ev.slice(at).reduce((n, v) => n + (v.k === 'dmg' && v.t[0] === 'e' && v.s === p.id ? v.a + v.b : 0), 0); p.stat.best = Math.max(p.stat.best, cine.total); }
    if (this.s.phase === 'combat' && p.hp > 0) {
      if (p.hero === 'simon') this.st(p, 'elan', 1); if (p.hero === 'silva' && d.t === 'S') this.st(p, 'star', 1);
      this.fire(p, 'play', q);
      delete q.cz;
      if (d.t !== 'P') (d.ex || q.tmp ? c.exh : c.disc).push(q);
    }
    this.over();
  }
  a_pot(p, a) {
    const s = this.s, id = p.potions[a.i], d = POTIONS[id]; if (!d) return false;
    if (a.drop) { p.potions.splice(a.i, 1); this.emit({ k: 'potdrop', p: p.id }); return; }
    if (id === 'soin' && s.phase !== 'combat') { p.potions.splice(a.i, 1); d.fx(this.ctx(p, { a: this.P(a.t) })); return; }
    if (s.phase !== 'combat' || s.combat.phase !== 'player' || p.c.ended || p.hp <= 0 || p.c.choice) return false;
    const e = d.tgt === 'e' ? this.F(a.t) : null; if (d.tgt === 'e' && (!e || e.hp <= 0 || e.gone)) return false;
    p.potions.splice(a.i, 1); this.emit({ k: 'pot', p: p.id, id, t: a.t }); d.fx(this.ctx(p, { e, a: this.P(a.t) })); this.over();
  }
  askChoice(p, kind, from, n, title) {
    const pool = p.c[from]; if (!pool.length) return;
    p.c.choice = { kind, from, n: Math.min(n, pool.length), title }; this.emit({ k: 'choice', p: p.id });
  }
  choicePool(p) { return p.c.choice ? p.c[p.c.choice.from] : []; }
  a_choose(p, a) { if (!p.c || !p.c.choice || !Array.isArray(a.us)) return false; const us = [...new Set(a.us)].filter(u => this.choicePool(p).some(q => q.u === u)); if (us.length !== p.c.choice.n) return false; this.resolveChoice(p, us); this.over(); }
  resolveChoice(p, us) {
    const c = p.c, ch = c.choice; c.choice = null;
    for (const u of us) {
      const pool = c[ch.from], i = pool.findIndex(q => q.u === u); if (i < 0) continue; const q = pool[i];
      if (ch.kind === 'retain') { q.ret = 1; continue; }
      pool.splice(i, 1);
      if (ch.kind === 'exhaust') c.exh.push(q); else if (ch.kind === 'discard') c.disc.push(q);
      else if (ch.kind === 'fetch') (c.hand.length < HAND_MAX ? c.hand : c.disc).push(q);
    }
    this.emit({ k: 'chosen', p: p.id });
  }
  discardHand(p, all) {
    const c = p.c, keep = []; for (const q of c.hand) {
      if (!all && (c.keep || q.ret)) { delete q.ret; keep.push(q); } else if (CARDS[q.id].eth) c.exh.push(q); else { delete q.cz; c.disc.push(q); }
    } c.hand = keep; this.emit({ k: 'discard', p: p.id });
  }

  /* ── fin de tour ── */
  a_end(p) { if (this.s.phase !== 'combat' || this.s.combat.phase !== 'player' || !p.c || p.c.ended || p.c.choice || p.hp <= 0) return false; this.endTurn(p); }
  endTurn(p) {
    const c = p.c, x = this.ctx(p); c.ended = true; this.emit({ k: 'end', p: p.id });
    this.fire(p, 'turnEnd');
    for (const d of c.drones.slice()) if (this.foes().length) this.droneFire(x, d, 0);
    if (p.st.plate) this.gainBlock(p, p.st.plate);
    if (p.st.elan) this.st(p, 'elan', -Math.ceil(p.st.elan / 2));
    if (p.st.rage && !p.st.tenace) this.st(p, 'rage', -Math.min(2, p.st.rage));
    for (const q of c.hand) if (q.id === 'retard') this.lose(p, 1, {});
    if (p.st.pain && p.hp > 0) { const n = Math.ceil(p.st.pain / (p.st.engourdi ? 3 : 2)); this.st(p, 'pain', -n); this.lose(p, n, {}); }
    if (p.hp > 0) this.discardHand(p);
    if (this.over()) return;
    if (this.up().every(q => q.c.ended)) this.enemyPhase();
  }

  /* ── ennemis ── */
  plan(e) {
    const d = ENEMIES[e.k], ai = d.ai; let k;
    if (ai.seq) { e.i = e.i == null ? 0 : (e.i + 1) % ai.seq.length; k = ai.seq[e.i]; if (d.mv[k].call && this.foes().length >= 4) { e.i = (e.i + 1) % ai.seq.length; k = ai.seq[e.i]; } }
    else if (ai.open && !e.hist.length) k = ai.open;
    else { const w = { ...ai.rnd }, h = e.hist; if (h.length > 1 && h[h.length - 1] === h[h.length - 2]) delete w[h[h.length - 1]]; if (h.length && !d.mv[h[h.length - 1]].a) delete w[h[h.length - 1]]; k = this.weighted(w); }
    e.hist.push(k); if (e.hist.length > 3) e.hist.shift();
    const m = d.mv[k], up = this.up(), dm = this.mult().dmg;
    e.next = { k, n: m.n };
    if (m.a) { e.next.a = Math.round(m.a[0] * dm); e.next.x = m.a[1] || 1; e.next.all = m.all && up.length > 1 ? 1 : 0; e.next.tg = m.all ? up.map(p => p.id) : this.targets(up); }
    e.next.ic = [m.a && 'atk', (m.b || m.ballb) && 'def', (m.me || m.balls) && 'buff', (m.pl || m.add || m.wipe) && 'debuff', m.call && 'call', m.charge && 'charge'].filter(Boolean);
  }
  targets(up) { const t = up.filter(() => this.r() < .68); return (t.length ? t : [this.rand(up)]).map(p => p.id); }
  enemyPhase() {
    const s = this.s, C = s.combat; C.phase = 'enemy'; this.emit({ k: 'enemy' });
    const pact = this.up().some(p => p.st.pacte);
    for (const e of C.foes.slice()) {
      if (e.hp <= 0 || e.gone) continue;
      if (e.block) { e.block = 0; this.emit({ k: 'blk', t: e.id, a: 0, bl: 0 }); }
      if (e.st.tar) { const n = e.st.tar; this.hurt(e, n, { pierce: 1, tar: 1, src: this.up().find(p => p.hero === 'lun') || null }); if (e.hp > 0 && !e.gone && !pact) this.st(e, 'tar', -1); if (this.over()) return; }
      if (e.hp <= 0 || e.gone) continue;
      if (e.st.stun) { this.emit({ k: 'stunned', e: e.id }); this.st(e, 'stun', -1); }
      else { this.foeMove(e); if (this.over()) return; }
      if (e.hp <= 0 || e.gone) continue;
      if (e.st.plate) this.foeBlock(e, e.st.plate); if (e.st.ritual) this.st(e, 'str', e.st.ritual);
      if (e.st.regen) { this.foeHeal(e, e.st.regen); this.st(e, 'regen', -1); }
    }
    for (const e of this.foes()) for (const k of ['vuln', 'weak', 'frail']) if (e.st[k]) this.st(e, k, -1);
    for (const p of this.up()) { for (const k of ['vuln', 'weak', 'frail']) if (p.st[k] && !p.fresh[k]) this.st(p, k, -1); p.fresh = {}; }
    if (this.over()) return;
    this.foes().forEach(e => this.plan(e));
    this.beginTurn();
  }
  foeBlock(e, n) { e.block += n; this.emit({ k: 'blk', t: e.id, a: n, bl: e.block }); }
  foeHeal(e, n) { const a = Math.min(n, e.max - e.hp); if (a > 0) { e.hp += a; this.emit({ k: 'heal', t: e.id, a, hp: e.hp }); } }
  foeMove(e) {
    const m = ENEMIES[e.k].mv[e.next.k], s = this.s, dm = this.mult(); let tg = (e.next.tg || []).map(i => this.P(i)).filter(p => p && p.hp > 0); if (m.a && !tg.length) tg = this.up().slice(0, 1);
    this.emit({ k: 'move', e: e.id, n: m.n, t: m.a ? 'atk' : m.pl || m.add ? 'debuff' : m.charge ? 'charge' : 'buff', cine: m.cine || 0, tg: tg.map(p => p.id) });
    if (m.wipe) tg.forEach(p => { if (p.block) { p.block = 0; this.emit({ k: 'blk', t: p.id, a: 0, bl: 0 }); } });
    let dealt = 0;
    if (m.a) for (let i = 0; i < e.next.x; i++) for (const p of tg) {
      if (e.hp <= 0 || e.gone || p.hp <= 0) continue;
      dealt += this.pain(p, this.calcFoe(e, p, e.next.a), { src: e, atk: 1 });
      if (p.st.piquant && e.hp > 0) this.st(e, 'tar', p.st.piquant, p);
      if (p.st.thorns && e.hp > 0) this.hurt(e, p.st.thorns, { src: p });
    }
    if (e.hp <= 0 || e.gone) return;
    const on = (m.a ? tg : this.up()).filter(p => p.hp > 0);
    if (m.pl) for (const p of on) for (const [k, n] of m.pl) this.st(p, k, n, e);
    if (m.add) for (const p of on) for (let i = 0; i < m.add[1]; i++) this.addCard(p, m.add[0], 'disc');
    if (m.b) this.foeBlock(e, Math.round(m.b * (1 + (s.players.length - 1) * .5)));
    if (m.me) for (const [k, n] of m.me) this.st(e, k, n);
    if (m.ballb) this.foes().forEach(f => this.foeBlock(f, m.ballb)); if (m.balls) this.foes().forEach(f => this.st(f, 'str', m.balls));
    if (m.leech && dealt) this.foeHeal(e, dealt); if (m.self) this.hurt(e, m.self, { pierce: 1 });
    if (m.call && this.foes().length < 4) { const f = this.mkFoe(m.call); f.hist = []; s.combat.foes.push(f); this.emit({ k: 'summon', f: clone(f) }); }
  }

  /* ── drones, cultures, cuisine ── */
  deploy(x, k) { const c = x.p.c; if (c.drones.length >= c.slots) { const o = c.drones.shift(); this.droneFire(x, o, 1); } c.drones.push({ k, u: this.s.uid++ }); this.emit({ k: 'deploy', p: x.p.id, d: k }); }
  droneFire(x, d, full) {
    const n = x.p.st.calib || 0, f = this.foes(); if (!f.length) return; this.emit({ k: 'drone', p: x.p.id, u: d.u, d: d.k, full: full ? 1 : 0 });
    if (d.k === 'T') this.gainBlock(x.p, (full ? 7 : 3) + n);
    if (d.k === 'A') this.hurt(f.reduce((a, b) => b.hp < a.hp ? b : a), (full ? 9 : 4) + n, { src: x.p });
    if (d.k === 'S') { if (full) f.slice().forEach(e => { this.hurt(e, 2 + n, { src: x.p }); this.st(e, 'vuln', 1, x.p); this.st(e, 'weak', 1, x.p); }); else { const e = this.rand(f); this.hurt(e, 2 + n, { src: x.p }); this.st(e, 'vuln', 1, x.p); } }
  }
  plantCrop(x, k) { const c = x.p.c; if (c.crops.length >= c.plots) { c.crops.sort((a, b) => a.t - b.t); this.reap(x, c.crops.shift()); } c.crops.push({ k, t: CROPS[k].t, u: this.s.uid++ }); this.emit({ k: 'plant', p: x.p.id, c: k }); }
  grow(x) { const c = x.p.c; if (!c.crops.length) return; c.crops.forEach(q => q.t--); this.emit({ k: 'grow', p: x.p.id }); this.harvest(x, 0); }
  harvest(x, all) { const c = x.p.c, r = c.crops.filter(q => all || q.t <= 0); c.crops = c.crops.filter(q => !r.includes(q)); r.forEach(q => this.reap(x, q)); }
  reap(x, q) {
    const n = x.p.st.engrais || 0; this.emit({ k: 'reap', p: x.p.id, c: q.k });
    if (q.k === 'ble') x.blockAll(10 + n, 1); if (q.k === 'cafe') x.mana(2);
    if (q.k === 'fraise') { this.up().forEach(p => this.heal(p, 3 + (n ? 2 : 0))); x.draw(1); }
    if (q.k === 'citrouille') { const f = this.foes(); if (f.length) this.hurt(f.reduce((a, b) => b.hp > a.hp ? b : a), 20 + n, { src: x.p }); }
  }
  cuisine(x) {
    const k = this.int(0, 4), T = ['Soupe réussie', 'Ça explose !', 'Gâteau énergétique', 'Biscuits de la chance', 'C’est brûlé…']; this.emit({ k: 'say', t: x.p.id, m: T[k] });
    if (k === 0) this.up().forEach(p => this.heal(p, 5)); if (k === 1) { const f = this.foes(); if (f.length) this.hurt(this.rand(f), 14, { src: x.p }); }
    if (k === 2) x.mana(1); if (k === 3) x.draw(2); if (k === 4) { x.lose(2); this.foes().slice().forEach(e => this.hurt(e, 7, { src: x.p })); }
  }

  /* ── récompenses et hors combat ── */
  win() {
    const s = this.s, kind = s.lastKind; this.emit({ k: 'win' });
    for (const p of s.players) {
      if (p.hp > 0) for (const r of p.relics) { const h = RELICS[r].h; if (h && h.combatEnd) h.combatEnd(this.ctx(p)); }
      if (p.hp <= 0) p.hp = Math.ceil(p.max * .2);
      p.block = 0; p.st = {}; p.c = null; p.ready = 0;
      const base = kind === 'boss' ? this.int(90, 105) : kind === 'elite' ? this.int(30, 40) : this.int(14, 22), gold = Math.round(base * (this.has(p, 'tirelire') ? 1.3 : 1)); p.gold += gold;
      p.rw = { gold, cards: this.offerCards(p, kind), potion: this.r() < (kind === 'combat' ? .4 : .6) ? this.rand(Object.keys(POTIONS)) : null, relic: kind === 'elite' ? this.rollRelic(p) : null };
      if (kind === 'boss' && (s.act + 1) % ACTS.length) { p.rw.brel = this.shuffle(Object.keys(RELICS).filter(r => RELICS[r].r === 4 && !this.has(p, r))).slice(0, 3); p.hp = Math.min(p.max, p.hp + Math.ceil((p.max - p.hp) * .8)); }
    }
    s.combat = null; s.phase = 'reward'; this.emit({ k: 'phase' });
  }
  pool(h) { return Object.values(CARDS).filter(c => c.h === h && c.r >= 1 && c.r <= 3); }
  pickCard(h, f) { const l = this.pool(h).filter(f || (() => 1)); return l.length ? this.rand(l).id : 'n_boulette'; }
  offerCards(p, kind, rar) {
    const n = 3 + (this.has(p, 'cle') ? 1 : 0) - (this.has(p, 'brisee') ? 1 : 0), out = [];
    for (let i = 0; i < n * 20 && out.length < n; i++) {
      const r = rar || (kind === 'boss' ? 3 : +this.weighted(kind === 'elite' ? { 1: 45, 2: 40, 3: 15 } : { 1: 60, 2: 33, 3: 7 }));
      const id = this.pickCard(this.r() < .08 && !rar ? 'neutre' : p.hero, c => c.r === r); if (!out.some(c => c.id === id)) out.push({ id, up: this.has(p, 'plumeor') || this.r() < .05 * this.s.act ? 1 : 0 });
    } return out;
  }
  rollRelic(p, r) { const own = k => this.has(p, k); let t = r || +this.weighted({ 1: 50, 2: 33, 3: 17 }); for (const k of [t, 2, 1, 3]) { const l = Object.keys(RELICS).filter(i => RELICS[i].r === k && !own(i)); if (l.length) return this.rand(l); } return null; }
  giveRelic(p, r) { if (!r || this.has(p, r)) return; p.relics.push(r); if (RELICS[r].pickup) RELICS[r].pickup(this, p); this.emit({ k: 'gain', p: p.id, r }); }
  gainRelic(p, r) { const k = this.rollRelic(p, r); if (!k) { p.gold += 50; return '50 pièces'; } this.giveRelic(p, k); return RELICS[k].n; }
  gainPotion(p) { if (p.potions.length < 3) p.potions.push(this.rand(Object.keys(POTIONS))); }
  gold(p, n) { p.gold = Math.max(0, p.gold + n); }
  addDeck(p, id, up = 0) { p.deck.push({ u: this.s.uid++, id, up }); }
  loseOut(p, n) { p.hp = Math.max(1, p.hp - n); }
  pick(p, why, n) { const l = this.pickPool(p, why); if (l.length) p.pk = { why, n: Math.min(n, l.length) }; }
  pickPool(p, why) { return p.deck.filter(q => why === 'upgrade' ? !q.up && 'ASP'.includes(CARDS[q.id].t) : why === 'dup' ? 'ASP'.includes(CARDS[q.id].t) : true); }
  offer(p, r) { p.of = this.offerCards(p, 'combat', r); }
  upRand(p, n) { this.shuffle(this.pickPool(p, 'upgrade')).slice(0, n).forEach(q => q.up = 1); }
  a_pick(p, a) {
    if (!p.pk) return false; const q = this.pickPool(p, p.pk.why).find(c => c.u === a.u); if (!q) return false;
    if (p.pk.why === 'upgrade') q.up = 1; else if (p.pk.why === 'dup') this.addDeck(p, q.id, q.up); else p.deck.splice(p.deck.indexOf(q), 1);
    this.emit({ k: 'picked', p: p.id, why: p.pk.why, id: q.id });
    if (p.pk.pay) { p.gold -= p.pk.pay; p.rm++; if (p.shop) p.shop.rm = 1; }
    if (--p.pk.n <= 0) { const then = p.pk.then; p.pk = null; if (then) this.setReady(p); }
  }
  a_unpick(p) { if (!p.pk || !p.pk.opt) return false; p.pk = null; }
  a_offer(p, a) { if (!p.of) return false; if (a.i >= 0) { const c = p.of[a.i]; if (!c) return false; this.addDeck(p, c.id, c.up); this.emit({ k: 'gaincard', p: p.id, id: c.id }); } p.of = null; }
  a_rw(p, a) {
    const w = p.rw; if (!w || this.s.phase !== 'reward' || p.ready) return false;
    if (a.w === 'card' && w.cards) { const c = w.cards[a.i]; if (!c) return false; this.addDeck(p, c.id, c.up); w.cards = null; this.emit({ k: 'gaincard', p: p.id, id: c.id }); }
    else if (a.w === 'skip') w.cards = null;
    else if (a.w === 'potion' && w.potion) { if (p.potions.length >= 3) return false; p.potions.push(w.potion); w.potion = null; }
    else if (a.w === 'relic' && w.relic) { this.giveRelic(p, w.relic); w.relic = null; }
    else if (a.w === 'brel' && w.brel) { const r = w.brel[a.i]; if (!r) return false; this.giveRelic(p, r); w.brel = null; }
    else return false;
  }
  a_bless(p, a) { if (this.s.phase !== 'bless' || !p.bl || p.blessed) return false; const b = BLESSINGS[p.bl[a.i]]; if (!b) return false; p.blessed = 1; b.fx(this, p); }
  a_event(p, a) { const s = this.s; if (s.phase !== 'event' || p.evr) return false; const o = EVENTS[s.ev].o[a.i]; if (!o || o.ok && !o.ok(this, p)) return false; p.evr = o.fx(this, p) || '…'; this.emit({ k: 'evr', p: p.id }); }
  a_chest(p) { if (this.s.phase !== 'treasure' || p.chest) return false; p.chest = this.rollRelic(p) || 'none'; this.giveRelic(p, p.chest === 'none' ? null : p.chest); p.gold += 25; }
  a_rest(p, a) {
    if (this.s.phase !== 'rest' || p.resto) return false;
    const n = q => Math.ceil(q.max * (this.has(q, 'chaine') ? .1 : .3));
    if (a.o === 'sleep') { p.resto = 'sleep'; this.heal(p, n(p)); } else if (a.o === 'smith') { if (!this.pickPool(p, 'upgrade').length) return false; p.resto = 'smith'; this.pick(p, 'upgrade', 1); }
    else if (a.o === 'help') { const q = this.P(a.t); if (!q || q === p) return false; p.resto = 'help'; this.heal(q, Math.ceil(q.max * .22)); this.heal(p, Math.ceil(p.max * .1)); } else return false;
  }
  genShop(p) {
    const cd = (h, f) => { const id = this.pickCard(h, f), r = CARDS[id].r; return { id, up: 0, g: Math.round([0, 48, 74, 140][r] * (.9 + this.r() * .2) * (h === 'neutre' ? 1.1 : 1)) }; }, cards = [], u = c => !cards.some(k => k.id === c.id);
    for (const t of ['A', 'A', 'S', 'S', 'P']) cards.push(cd(p.hero, c => c.t === t && u(c) && (t === 'P' || c.r <= (this.r() < .15 ? 3 : 2)))); for (let i = 0; i < 2; i++) cards.push(cd('neutre', u));
    const rel = []; for (let i = 0; i < 8 && rel.length < 3; i++) { const r = this.rollRelic(p); if (r && !rel.some(k => k.id === r)) rel.push({ id: r, g: Math.round([0, 135, 185, 240][RELICS[r].r] * (.93 + this.r() * .14)) }); }
    return { cards, relics: rel, potions: this.shuffle(Object.keys(POTIONS)).slice(0, 3).map(id => ({ id, g: this.int(42, 58) })), rm: 0, rmg: 60 + 20 * p.rm };
  }
  a_buy(p, a) {
    const S = p.shop; if (!S || this.s.phase !== 'shop' || p.ready) return false;
    if (a.w === 'rm') { if (S.rm || p.gold < S.rmg) return false; p.pk = { why: 'remove', n: 1, pay: S.rmg, opt: 1 }; return; }
    const it = (S[a.w] || [])[a.i]; if (!it || it.x || p.gold < it.g) return false; if (a.w === 'potions' && p.potions.length >= 3) return false;
    p.gold -= it.g; it.x = 1; if (a.w === 'cards') this.addDeck(p, it.id, it.up); else if (a.w === 'relics') this.giveRelic(p, it.id); else p.potions.push(it.id); this.emit({ k: 'buy', p: p.id });
  }
}

/* Texte d'une carte, avec les valeurs réelles si on est en combat. */
export function cardText(g, p, q, e) {
  const d = CARDS[q.id], live = g && p && p.c, v = g && p ? g.values(p, q, e) : Object.fromEntries(Object.entries(d.v).map(([k, a]) => [k, Array.isArray(a) ? a[q.up] : a])), raw = d.v;
  const base = k => Array.isArray(raw[k]) ? raw[k][q.up] : raw[k], fin = (k, n) => !live ? n : k === 'd' && d.t === 'A' ? g.calc(p, e, n).d : k === 'b' ? g.calcBlock(p, n) : n;
  // Carte dont la valeur dépend du combat : on garde la règle dans le texte et on ajoute le total à la fin.
  const key = live && d.dyn ? ['d', 'b'].find(k => base(k) && d.txt.includes(`{${k}}`)) : null, tot = key && fin(key, v[key]), more = key && tot !== base(key) ? ` <b class="${tot > base(key) ? 'hi' : 'lo'}">(${tot}${key === 'b' ? ' Blocage' : raw.n ? ' par coup' : ' dégâts'})</b>` : '';
  return d.txt.replace(/\{\+([^}]*)\}/g, (_, t) => q.up ? t : '').replace(/\{(\w+)\}/g, (_, k) => {
    const b = base(k), n = k === key ? b : fin(k, v[k]);
    return `<b class="${n > b ? 'hi' : n < b ? 'lo' : q.up && Array.isArray(raw[k]) && raw[k][1] !== raw[k][0] ? 'hi' : ''}">${n}</b>`;
  }).replace(/\[([^\]]+)\]/g, '<i>$1</i>') + more;
}
