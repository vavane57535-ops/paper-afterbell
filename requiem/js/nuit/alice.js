// Alice. Elle n'aime pas qu'on la regarde ; elle n'aime pas qu'on lui tourne le dos. Plus il manque de morceaux au collier, plus elle se souvient.
import { CHASSE, CORPS, lache, eclaire, plusPres } from '../monstres.js';
import { V3, v, ang, clamp, entre, hasard, lisse } from './outils.js';
const a = new V3(), b = new V3();
export const niveau = S => Object.values(S.v.frag || {}).filter(x => x).length;
// dans un abri dont la lanterne brûle : elle reste dehors, et elle attend
export const abrite = (S, p, m = 0) => (S.abris || []).find(q => q.on() && q.p.distanceTo(p) < q.r + m) || null;
const guette = (S, e, demi, max) => { for (const j of S.joueurs(true)) { if (j.a('cache')) continue; const d = j.p.distanceTo(e.p); if (d > max) continue; a.copy(j.p).setY(j.p.y + 1.4); b.copy(e.p).setY(e.p.y + 1.35); const u = b.clone().sub(a).normalize(), r = j.vise.lengthSq() > .01 ? j.vise.clone().sub(j.tete).normalize() : v(Math.sin(j.ry), 0, Math.cos(j.ry)); if (u.dot(r) < Math.cos(demi)) continue; if (S.phys.vue(a, b)) return j; } return null; };
export const FICHE = {
  ...CHASSE.alice, regie: 0, ronde: null, cherche: 11, memoire: 2.6, oubli: 999, cri: 'cri_monte',
  decide(c, dt) {
    if (c.rail && c.rail(c, dt)) return true; const S = c.S, e = c.e, n = niveau(S), D = S.joueurs(true); if (c.occupe) { if (!c.occupe.bouge) c.stop(dt); return true; } if (!D.length) { c.stop(dt); return true; }
    // absente : elle est ailleurs, on ne la voit pas, on ne l'entend pas
    if (e.a('invisible') && !(c.loin2 > 0)) c.loin2 = entre(25, 50); /* un autre a pris la partie en main */ if (c.loin2 > 0 && c.etat !== 'garde') { c.cible = null; c.sou.clear(); c.va('garde'); }
    if (c.loin2 > 0) { c.loin2 -= dt * (S.r.alice ?? 1); c.stop(dt); if (c.loin2 <= 0 && !apparait(c)) c.loin2 = 6; return true; }
    const q = plusPres(S, e.p); if (!q) return true; const [x, d] = q, ab = abrite(S, x.p);
    if (c.etat === 'chasse') { c.tCh2 = (c.tCh2 || 0) + dt; if (ab) { S.sonA('alice_rage', e.p, { v: 1, portee: 50 }); c.cible = null; c.sou.clear(); c.va('garde'); c.vitre = 0; return true; } if (c.tCh2 > 26 + n * 5 || d > 60) { part(c, 1); return true; } return false; }
    if (c.etat === 'cherche' || c.etat === 'enquete') { c.tCh2 = (c.tCh2 || 0) + dt * .5; if (c.tCh2 > 30) part(c); return false; }
    // elle attend derrière la vitre
    if (ab) { c.vitre = (c.vitre || 0) + dt; const but = c.butV && c.butV.ab === ab ? c.butV : (c.butV = Object.assign(ab.vitre?.clone() || S.phys.auHasard(ab.p, ab.r + 1.5, ab.r + 5, .4), { ab })); if (c.vers(but, 1.3 + n * .2, dt, .6)) { c.stop(dt); c.tourneVers(x.p, dt); if (S.chaque('vitre', 5.5, dt)) S.sonA(hasard(['toc', 'griffe', 'alice_souffle', 'gratte']), e.p, { v: .9, portee: 22 }); } e.vise.copy(x.tete); if (c.vitre > 34) part(c); return true; }
    const j = guette(S, e, .34, 70), lum = j ? eclaire(S, e, 26) : 0; c.ire = clamp((c.ire || 0) + dt * (j ? (.24 + n * .045 + (d < 12 ? .16 : 0) + lum * .12) * S.diff : -.09), 0, 1.01); c.pr = (c.pr || 0) + dt; e.vise.copy(x.tete); if (j && !c.vueDit) { c.vueDit = 1; S.evenement('aliceVue', { id: j.id, d }); }
    if (c.ire >= 1) { colere(c, j || x); return true; }
    if (j) { c.stop(dt); c.tourneVers(j.p, dt, .5); c.dos = 0; if (c.pr > 50) part(c); return true; }
    // on ne la regarde plus : elle est plus près
    const min = Math.max(1.9, 11 - n * 1.9 - c.pr * .12); if (x.a('cache')) { c.stop(dt); c.pr += dt; if (c.pr > 46) part(c); return true; } if (d > min) { c.vers(x.p, (d > 24 ? 3.4 : 1.7) + n * .22, dt, min * .9); c.dos = 0; } else { c.stop(dt); c.tourneVers(x.p, dt); c.dos = (c.dos || 0) + dt; if (d < 4.5 && c.dos > .6 && !c.souf) { c.souf = 1; S.evenement('dos', { id: x.id }); } if (c.dos > (n < 2 ? 7 : 4.5)) { if (n < 2 || Math.random() < .25) part(c, 0, 1); else colere(c, x); } }
    if (c.pr > 75) part(c); return true;
  },
  apresMort(c) { part(c); }
};
function colere(c, x) { const S = c.S; c.ire = 0; c.tCh2 = 0; c.dos = 0; S.evenement('aliceCrie', { id: x.id }); c.suite(async att => { c.vise = x; S.geste(c.e, 'alice_repos', { fondu: .1 }); await att(1.25 - niveau(S) * .1); c.vise = null; c.cible = x; c.vuIlya = 0; c.dern.copy(x.p); c.va('chasse'); }); }
// elle s'en va comme elle vient : on ne voit pas quand
export function part(c, cri, frole) { const S = c.S, n = niveau(S); c.annule(); c.cible = null; c.sou.clear(); c.ire = c.pr = c.dos = c.vitre = c.tCh2 = 0; c.souf = c.vueDit = 0; c.butV = null; c.path = null; c.repu = 0; c.va('garde'); if (cri) S.sonA('hurle_loin', c.e.p, { v: .8, portee: 80 }); if (frole) S.evenement('frole', {}); c.e.met('invisible', true); c.e.v.set(0, 0, 0); c.loin2 = entre(95, 150) * (1 - n * .115) / S.diff; }
function apparait(c) {
  const S = c.S, D = S.joueurs(true), x = hasard(D); if (!x || abrite(S, x.p) && Math.random() < .6 || S.eveil === 0) return false; const vu = p => D.some(j => { const dx = p.x - j.p.x, dz = p.z - j.p.z, d = Math.hypot(dx, dz); return d < 14 || d < 80 && Math.abs(ang(Math.atan2(dx, dz) - j.ry)) < 1 && S.phys.vue(j.p.clone().setY(j.p.y + 1.4), p.clone().setY(p.y + 1.2)); });
  // en voiture : elle est debout au milieu de la route, un peu plus loin
  const V = S.parc && [...S.parc.l.values()].find(q => q.oc[0] === x.id && Math.abs(q.v) > 4); if (V && S.routes) { let m = null, md = 99; for (const r of S.routes) { const dx = r.x - V.p.x, dz = r.z - V.p.z, d = Math.hypot(dx, dz), an = Math.abs(ang(Math.atan2(dx, dz) - V.ry)); if (d > 34 && d < 70 && an < .6 && Math.abs(d - 48) < md) { md = Math.abs(d - 48); m = r; } } if (m) return pose(c, m, x, 1); return false; }
  for (let i = 0; i < 14; i++) { const p = S.phys.auHasard(x.p, 20, 44, .5); if (!p || p.distanceTo(x.p) < 17 || Math.abs(p.y - x.p.y) > 7 || vu(p) || abrite(S, p, 3)) continue; return pose(c, p, x); } return false;
}
function pose(c, p, x, route) { const S = c.S, e = c.e; e.p.copy(p); const s = S.phys.sol(p.x, p.y, p.z, 1.5, 4); if (s) e.p.y = s.y; e.ry = Math.atan2(x.p.x - p.x, x.p.z - p.z); e.v.set(0, 0, 0); c.path = null; c.loin2 = 0; c.pr = route ? 30 : 0; c.ire = 0; c.va('ronde'); e.met('invisible', false); S.evenement('presence', { route: route ? 1 : 0 }); return true; }
// elle devient plus grande que la nuit
export function reveille(S, delai) { if (!S.hote || S.ia('alice')) return; const p = S.repere('depart').p.clone(); const n = niveau(S); lache(S, 'alice', 'alice', p, { ia: {}, sang: Math.min(1, .35 + n * .11) }); const c = S.ia('alice'); if (!c) return; c.e.met('invisible', true); c.loin2 = delai ?? entre(60, 95); c.va('garde'); }
export const ici = (S, d = 40) => { const c = S.ia('alice'); return !!c && !c.e.a('invisible') && !!plusPres(S, c.e.p, d); };
export const convoque = (S, t = .5) => { const c = S.ia('alice'); if (c && c.loin2 > t) c.loin2 = t; };
export const congedie = (S, t = 60) => { const c = S.ia('alice'); if (c) { part(c); c.loin2 = Math.max(c.loin2, t); } };
export { CORPS };
