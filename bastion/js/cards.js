// Registre des cartes. Une carte = quelques clés chiffrées (texte et effet se déduisent tout seuls) + un effet propre éventuel.
import { ST, pouvoir } from './statuts.js';
export const CARDS = {}, HEROES = {}, SYS = {}, HL = ['simon', 'lun', 'usayuko', 'ashura', 'silva', 'lysia', 'miles', 'daniel'];
const pl = (k, one, many) => v => (v === 1 ? one : many).replace('#', `{${k}}`);
/* clé : [cible, texte(valeur), effet(x, valeur, toutes les valeurs)] */
export const AUTO = {
  d: ['e', (v, V) => V.n ? `Inflige {d} dégâts, {n} fois` : 'Inflige {d} dégâts', (x, v, V) => x.hit(v, V.n || 1)],
  da: ['', (v, V) => V.na ? 'Inflige {da} dégâts à tous les ennemis, {na} fois' : 'Inflige {da} dégâts à tous les ennemis', (x, v, V) => x.hitAll(v, V.na || 1)],
  dr: ['', (v, V) => `Inflige {dr} dégâts à un ennemi au hasard${V.nr ? ', {nr} fois' : ''}`, (x, v, V) => x.hitRand(v, V.nr || 1)],
  b: ['', () => 'Gagne {b} [Blocage]', (x, v) => x.block(v)], ba: ['', () => 'Toute l’équipe gagne {ba} [Blocage]', (x, v) => x.blockAll(v)], bt: ['ally', () => 'Donne {bt} [Blocage] à un allié', (x, v) => x.block(v, x.a)],
  vu: ['e', () => 'Applique {vu} [Vulnérable]', (x, v) => x.foe('vuln', v)], fa: ['e', () => 'Applique {fa} [Affaibli]', (x, v) => x.foe('weak', v)], vua: ['', () => 'Applique {vua} [Vulnérable] à tous', (x, v) => x.foes('vuln', v)], faa: ['', () => 'Applique {faa} [Affaibli] à tous', (x, v) => x.foes('weak', v)],
  et: ['e', () => '[Étourdit] l’ennemi', (x, v) => x.foe('stun', 1)], br: ['e', () => 'Applique {br} [Brûlure]', (x, v) => x.foe('brul', v)], bra: ['', () => 'Applique {bra} [Brûlure] à tous', (x, v) => x.foes('brul', v)], fmo: ['e', () => 'L’ennemi perd {fmo} [Force]', (x, v) => x.foe('str', -v)],
  c: ['', pl('c', 'Pioche 1 carte', 'Pioche # cartes'), (x, v) => x.draw(v)], m: ['', () => 'Gagne {m} mana', (x, v) => x.mana(v)], ms: ['', () => 'Gagne {ms} mana au prochain tour', (x, v) => x.me('manap', v)], cs: ['', pl('cs', 'Pioche 1 carte de plus au prochain tour', 'Pioche # cartes de plus au prochain tour'), (x, v) => x.me('piochep', v)],
  h: ['', () => 'Récupère {h} PV', (x, v) => x.heal(v)], ha: ['', () => 'Toute l’équipe récupère {ha} PV', (x, v) => x.healAll(v)], ht: ['ally', () => 'Un allié récupère {ht} PV', (x, v) => x.heal(v, x.a)], l: ['', () => 'Perds {l} PV', (x, v) => x.lose(v)],
  fo: ['', () => 'Gagne {fo} [Force]', (x, v) => x.me('str', v)], ag: ['', () => 'Gagne {ag} [Agilité]', (x, v) => x.me('dex', v)], foa: ['', () => 'Toute l’équipe gagne {foa} [Force]', (x, v) => x.team('str', v)], ep: ['', () => 'Gagne {ep} [Épines]', (x, v) => x.me('thorns', v)], pq: ['', () => 'Gagne {pq} [Blindage]', (x, v) => x.me('plate', v)], es: ['', () => 'Gagne {es} [Esquive]', (x, v) => x.me('evade', v)], re: ['', () => 'Gagne {re} [Résilience]', (x, v) => x.me('resil', v)]
};
/* Effets différés communs aux pièces de circuit (Ashura) et aux instructions (Lysia) */
const N0 = () => {};
export const DIFF = { pd: ['', (v, V) => V.px ? 'Inflige {pd} dégâts, {px} fois' : 'Inflige {pd} dégâts', N0], pa: ['', () => 'Inflige {pa} dégâts à tous', N0], pb: ['', () => 'Donne {pb} [Blocage]', N0], pw: ['', () => 'Applique {pw} [Affaibli]', N0], pv: ['', () => 'Applique {pv} [Vulnérable]', N0], pbr: ['', () => 'Applique {pbr} [Brûlure]', N0], ps: ['', () => '[Étourdit] la cible', N0], ph: ['', () => 'Récupère {ph} PV', N0], pc: ['', pl('pc', 'Pioche 1 carte de plus au prochain tour', 'Pioche # cartes de plus au prochain tour'), N0], pm: ['', () => '+{pm} mana au prochain tour', N0], pf: ['', () => 'Gagne {pf} [Force]', N0], pre: ['', () => 'Gagne {pre} [Résilience]', N0] };
export function agir(x, v, m = 0) { // x.e : cible ; m : bonus de dégâts
  const c = () => x.vivant ? x : x.sur(x.g.rand(x.g.foes())); if (v.pd != null) for (let i = 0; i < (v.px || 1) && x.foesN; i++) c().hit(v.pd + m); if (v.pa != null && x.foesN) x.hitAll(v.pa + m); if (v.pb) x.block(v.pb + (m >> 1)); if (x.foesN) { if (v.pw) c().foe('weak', v.pw); if (v.pv) c().foe('vuln', v.pv); if (v.pbr) c().foe('brul', v.pbr); if (v.ps) c().foe('stun', 1); }
  if (v.ph) x.heal(v.ph); if (v.pc) x.me('piochep', v.pc); if (v.pm) x.me('manap', v.pm); if (v.pf) x.me('str', v.pf); if (v.pre) x.me('resil', v.pre);
}
const slug = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '').slice(0, 26);
const low = s => s[0].toLowerCase() + s.slice(1), PRE = { simon: 's', lun: 'l', usayuko: 'u', ashura: 'a', silva: 'v', lysia: 'y', miles: 'm', daniel: 'd', neutre: 'n' };
// Pour chaque héros : ses propres clés (conviction, flaques, charge…)
export const CLES = {};
function monte(h, name, code, cost, v, txt, fx, o) {
  if (typeof txt === 'function') { o = fx; fx = txt; txt = ''; } if (txt && typeof txt === 'object') { o = txt; txt = ''; fx = null; } if (fx && typeof fx === 'object') { o = fx; fx = null; } o = o || {}; v = v || {}; const K = { ...AUTO, ...(CLES[h] || {}) }, P = [], F = []; let Z = '', tgt = o.tgt;
  if (o.pl) cost = Array.isArray(o.pl[0]) ? o.pl.map(l => l.length) : o.pl.length; const v0 = k => Array.isArray(v[k]) ? v[k][0] : v[k]; for (const k in v) { const a = K[k]; if (!a || (o.sans && o.sans.includes(k))) continue; if (v0(k) === 0 && Array.isArray(v[k])) Z += '{+. ' + a[1](v[k][1], v).replace('{' + k + '}', v[k][1]) + '}'; else P.push(a[1](v0(k), v)); F.push([k, a[2]]); if (!tgt && a[0]) tgt = a[0]; } if (txt) P.push(txt.replace(/\.$/, ''));
  let T = P.map((s, i) => s[0].toUpperCase() + s.slice(1)).join('. ') + Z + '.'; if (o.ex) T += ' [Épuise].'; if (o.eth) T += ' [Éphémère].'; if (o.garde) T += ' [Reste en main].';
  const c = Array.isArray(cost) ? cost : [cost, cost], run = x => { for (const [k, f] of F) if (x.p.hp > 0 && x.v[k]) f(x, x.v[k], x.v); if (fx && x.p.hp > 0) fx(x); };
  return { name, h, t: code[0], r: +code[1], cost: c, tgt: tgt || (v.da ? 'all' : ''), v, txt: T, fx: run, ...o };
}
// Carte de pouvoir : crée le statut et la carte d'un coup
export function pw(h, name, r, cost, n, ic, d, hooks, o = {}) { const id = PRE[h] + 'p_' + slug(name); pouvoir(id, name, ic, d, hooks, o.st); const T = d.replace(/^./, c => c.toUpperCase()); return [name, 'P' + r, cost, { n }, T, x => { x.me(id, x.v.n); if (o.now) o.now(x); }, { ic, ...o, st: undefined, now: undefined, p: id }]; }
export function add(h, rows) { for (const r of rows) { const [name, ...q] = r, o = Object.assign({}, ...q.filter((x, i) => i > 2 && x && typeof x === 'object')), id = o.id || PRE[h] + '_' + slug(name); if (CARDS[id]) throw Error('carte en double : ' + id); CARDS[id] = monte(h, name, ...q); CARDS[id].id = id; if (o.dos) { const [n2, ...q2] = o.dos, d = monte(h, n2, ...q2); d.id = id + '_o'; d.recto = id; d.r = CARDS[id].r; CARDS[d.id] = d; CARDS[id].verso = d.id; } } }
export const TYPES = { A: 'Attaque', S: 'Compétence', P: 'Pouvoir', X: 'État', G: 'Garde', I: 'Pièce', N: 'Instruction', V: 'Graine' };
export const cardCount = () => Object.values(CARDS).filter(c => !c.recto).length;
