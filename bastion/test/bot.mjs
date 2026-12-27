// Robot glouton : simule des parties entières pour vérifier les règles et l'équilibrage.
import { Game } from '../js/engine.js'; import { CARDS, HEROES } from '../js/cards.js'; import { ENEMIES } from '../js/world.js';
const score = (g, me) => {
  const s = g.s; if (s.phase === 'over') return -1e5; if (s.phase !== 'combat') return 1e5 + s.players.reduce((n, p) => n + p.hp * 4, 0);
  const p = g.P(me); let v = 0, inc = 0;
  for (const e of g.foes()) { v -= 30 + e.hp * 1 ; v += Math.min(e.hp, (e.st.tar || 0) * 3.2) + (e.st.vuln ? 4 : 0) + (e.st.weak ? 5 : 0) + (e.st.mark || 0) * 4 + Math.min(e.hp, (e.st.doubt || 0) * .9) - e.block * .5 - (e.st.str || 0) * 3 + (e.st.stun ? 14 : 0);
    if (e.next?.a && e.next.tg.includes(me) && !e.st.stun) for (let i = 0; i < e.next.x; i++) if (i >= 0) inc += g.calcFoe(e, p, e.next.a); }
  if (p.st.evade) inc *= .5; let bl = p.block + (p.st.plate || 0); (p.c.drones || []).forEach(d => { if (d.k === 'T') bl += 3; });
  v -= Math.max(0, inc - bl) * 2.2; v += p.hp * 2.2 - (p.st.pain || 0) * 1.4; v += Math.min(bl, inc) * .1;
  v += (p.st.str || 0) * 6 + (p.st.dex || 0) * 5 + (p.st.elan || 0) * 2.2 + (p.st.rage || 0) * 2 + (p.st.star || 0) * 1.6 + (p.st.batt || 0) * 2.2 + (p.st.thorns || 0) * 2 + (p.st.plate || 0) * 5 + (p.st.calib || 0) * 7;
  for (const k of ['instinct','avance','musique','cafard','aduz','vide','pacte','intouch','hyper','tenace','amis','newton','pioche','manaup','stratege','fronde','lactee','lacher','gener','utile','reboot','image','oeilv','festin','engourdi','perfec','engrais','fond','maison','pere']) if (p.st[k]) v += 13;
  v += p.c.drones.length * 7 + p.c.crops.length * 7 + p.c.mana * .5 + p.c.hand.length * .6; return v;
};
export function botAct(g, me) {
  const s = g.s, p = g.P(me);
  if (s.phase === 'combat') {
    if (p.c.choice) { const pool = g.choicePool(p), bad = p.c.choice.kind !== 'fetch' && p.c.choice.kind !== 'retain'; const o = pool.slice().sort((a, b) => ((CARDS[a.id].r % 9) - (CARDS[b.id].r % 9)) * (bad ? 1 : -1)); return g.act(me, { k: 'choose', us: o.slice(0, p.c.choice.n).map(q => q.u) }); }
    if (p.c.ended || p.hp <= 0) return false;
    let best = null, bv = score(g, me) + .01; const js = JSON.stringify(s), seen = new Set();
    for (const q of p.c.hand) { if (g.playable(p, q)) continue; const d = CARDS[q.id], key = q.id + q.up; if (seen.has(key)) continue; seen.add(key);
      for (const t of d.tgt === 'e' ? g.foes().map(e => e.id) : [me]) { const h = new Game(JSON.parse(js)); h.act(me, { k: 'play', u: q.u, t }); const v = score(h, me); if (v > bv) { bv = v; best = { k: 'play', u: q.u, t }; } } }
    if (best) return g.act(me, best);
    if (s.combat.kind !== 'combat' && p.potions.length) { const t = g.foes()[0]; if (g.act(me, { k: 'pot', i: 0, t: t && t.id }) || g.act(me, { k: 'pot', i: 0, t: me })) return true; }
    return g.act(me, { k: 'end' });
  }
  if (p.pk) { const l = g.pickPool(p, p.pk.why); const o = l.slice().sort((a, b) => p.pk.why === 'remove' ? (CARDS[a.id].t === 'X' ? -5 : CARDS[a.id].r) - (CARDS[b.id].t === 'X' ? -5 : CARDS[b.id].r) : CARDS[b.id].r - CARDS[a.id].r); return g.act(me, { k: 'pick', u: o[0].u }); }
  if (p.of) return g.act(me, { k: 'offer', i: 0 });
  if (p.ready) return false;
  switch (s.phase) {
    case 'bless': return g.act(me, { k: 'bless', i: 0 });
    case 'map': { if (s.votes[me]) return false; const o = g.reachable().map(id => g.node(id)); const w = n => ({ combat: 5, event: 4, elite: p.hp > p.max * .7 ? 6 : 0, rest: p.hp < p.max * .6 ? 9 : 3, shop: p.gold > 150 ? 7 : 2, treasure: 8, boss: 1 })[n.t]; return g.act(me, { k: 'vote', n: o.sort((a, b) => w(b) - w(a))[0].id }); }
    case 'reward': { const w = p.rw; if (w.relic) return g.act(me, { k: 'rw', w: 'relic' }); if (w.brel) return g.act(me, { k: 'rw', w: 'brel', i: 0 }); if (w.potion && p.potions.length < 3) return g.act(me, { k: 'rw', w: 'potion' }); if (w.cards) { const i = w.cards.map((c, i) => [CARDS[c.id].r + (CARDS[c.id].t === 'P' ? .3 : 0) + g.r() * .5, i]).sort((a, b) => b[0] - a[0])[0][1]; return g.act(me, p.deck.length < 24 ? { k: 'rw', w: 'card', i } : { k: 'rw', w: 'skip' }); } return g.act(me, { k: 'ready' }); }
    case 'shop': { const S = p.shop; for (const w of ['relics', 'cards']) for (let i = 0; i < S[w].length; i++) if (!S[w][i].x && S[w][i].g <= p.gold && g.act(me, { k: 'buy', w, i })) return true; if (!S.rm && p.gold >= S.rmg) return g.act(me, { k: 'buy', w: 'rm' }); return g.act(me, { k: 'ready' }); }
    case 'rest': if (!p.resto) return g.act(me, { k: 'rest', o: p.hp < p.max * .65 ? 'sleep' : 'smith' }) || g.act(me, { k: 'rest', o: 'sleep' }); return g.act(me, { k: 'ready' });
    case 'event': if (!p.evr) { for (const i of [0, 1, 2]) if (g.act(me, { k: 'event', i: (i + g.int(0, 1)) % 3 })) return true; } return g.act(me, { k: 'ready' });
    case 'treasure': if (!p.chest) return g.act(me, { k: 'chest' }); return g.act(me, { k: 'ready' });
  } return false;
}
export function run(heroes, seed, asc = 0) {
  const g = Game.create(heroes.map((h, i) => ({ id: 'p' + i, name: h, hero: h })), { seed, asc }); let n = 0; const log = [];
  while (g.s.phase !== 'over' && g.s.phase !== 'victory' && n++ < 9000) { let did = false; for (const p of g.s.players) if (botAct(g, p.id)) did = true; const ev = g.take(); for (const e of ev) if (e.k === 'combat') log.cur = e.foes.map(f => f.k).join('+'); if (!did) throw new Error('bloqué en ' + g.s.phase + ' ' + JSON.stringify(g.s.players.map(p => [p.ready, p.pk, p.of, p.c && p.c.ended]))); 
    for (const p of g.s.players) { if (Number.isNaN(p.hp) || p.hp > p.max) throw new Error('PV invalides ' + p.hp + '/' + p.max + ' ' + p.hero); if (p.c) for (const k in p.st) if (Number.isNaN(p.st[k]) || p.st[k] === undefined) throw new Error('statut ' + k); } }
  return { g, n, end: g.s.phase, act: g.s.act, floor: g.s.floor, last: log.cur, cut: n >= 9000 };
}
if (process.argv[1].endsWith('bot.mjs')) {
  const N = +process.argv[2] || 12, multi = process.argv[3]; 
  const groups = multi ? multi.split(',').map(g => g.split('+')) : Object.keys(HEROES).map(h => [h]); // ex. : node test/bot.mjs 20 simon,lun+daniel
  for (const H of groups) { const r = []; for (let i = 0; i < N; i++) r.push(run(H, 1000 + i * 77)); const lose = {}; r.filter(x => x.end === 'over').forEach(x => lose[x.last] = (lose[x.last] || 0) + 1);
    console.log(H.join('+').padEnd(12), 'victoires', r.filter(x => x.end === 'victory').length + '/' + N, 'étage moyen', (r.reduce((n, x) => n + x.floor, 0) / N).toFixed(1), 'coupées', r.filter(x => x.cut).length, JSON.stringify(lose)); }
}
