// Des joueurs qui font n'importe quoi. Chacun a une manie ; tous passent par les vraies touches (voir robot.mjs).
export const fouineur = () => {
  const R = window.rob, etage = q => q.y > 5.95 ? 5.9 : q.y > 3.1 ? 3.05 : Math.abs(q.x) > 9.4 || q.z > 7.1 || q.z < -8.6 ? -.45 : 0, F0 = window.F, h = () => Math.random(), un = L => L[h() * L.length | 0];
  const inter = () => [...F.inter.L].filter(c => (!c.actif || c.actif()) && c.titre() && c.actions().some(a => !a.muet));
  const JEUX = window.manies = {
    // touche à tout, dans n'importe quel ordre, sur tous les étages, dedans et dehors
    touche(d) { const L = inter(); if (!L.length) return R.attends(1); const c = h() < .5 ? L.sort((a, b) => F.inter.point(a).distanceTo(F.cam.position) - F.inter.point(b).distanceTo(F.cam.position))[h() * Math.min(12, L.length) | 0] : un(L), A = c.actions().filter(a => !a.muet), a = un(A); this.fait = c.titre() + ' : ' + a.l; const q = F.inter.point(c), y = etage(q); if (Math.abs(F.joueur.p.y - y) > 1) R.va(q.x, q.z, { y, max: 25, pres: 1.2, cours: h() < .4 }); R.err = null; R.agitC(c, new RegExp(a.l.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')), { y, tient: h() < .3 ? .3 : undefined }); if (h() < .3) R.attends(h() * 6); },
    // vit dehors
    dehors() { const p = [[-12, 5], [12, 5], [0, 14], [-14, 18], [10, -12], [-10, -12], [0, 10], [14, 20], [-5.5, -10.5]]; const q = un(p); R.va(q[0], q[1], { y: -.45, max: 30, cours: h() < .3 }); R.attends(4 + h() * 14); },
    // ferme tout, éteint tout, puis attend
    ferme() { this.k ??= 0; const N = ['derriere', 'entree', 'rouge', 'balcon', 'cagibi-bains', 'bains-infirmerie', 'palier-bains']; if (this.k < N.length) { const n = N[this.k++], d = F.M.portes[n], c = [...F.inter.L].find(c => c.obj === d.g); if (!c) return; if (d.cible > .2) R.agitC(c, /Fermer|Claquer/); if (d.verrou !== 'mis') R.agitC(c, /verrou/i); } else R.attends(10); },
    // ne fait rien du tout
    rien() { R.attends(10); },
    // se cache et ne sort plus
    cache() { if (F.joueur.cache) return R.attends(8); const c = inter().filter(c => c.actions().some(a => /Se |glisser/.test(a.l))); if (!c.length) return R.attends(2); R.agitC(un(c), /Se |glisser/); },
    // suit l'objectif, mais ne se sauve jamais
    naif() { if (R.unPas({ naif: true }) === false) R.attends(1); }, 
    // suit l'objectif en courant
    presse() { if (R.unPas({ cours: true }) === false) R.attends(1); },
    // suit l'objectif, et se sauve
    joueur() { if (R.unPas() === false) R.attends(1); },
    // court partout sans s'arrêter
    court() { const p = un(['hall', 'cuisine', 'salon', 'cagibi', 'hobby', 'bains', 'infirmerie', 'daniel', 'sofia', 'mezzanine', 'grenier', 'claire']), q = F.espace.hasard(p); if (q) R.va(q.x, q.z, { y: q.y, cours: true, max: 30 }); },
    // colle à Simon dès qu'il est là
    colle() { const S = F.simon; if (!S.actif) return R.attends(1); const q = S.c.p; if (R.va(q.x, q.z, { y: q.y, max: 6, pres: 1.1 }) !== true) R.attends(1); R.attends(.5); },
  };
  window.fouine = (manie, duree, o = {}) => {
    const L = [], T0 = () => F.t; let tot = 0; const pas0 = R.pas.bind(R); R.pas = function () { tot += this.dt; pas0(); const C = jeu.hud.C; if (C && !this.dansChoix && h() < .01 * (o.bavard ?? 1)) { this.dansChoix = true; this.touche('Digit' + (1 + (h() * C.length | 0)), true); pas0(); this.touche('Digit1', false); this.touche('Digit2', false); this.touche('Digit3', false); this.dansChoix = false; } if (tot > duree) throw new Error('TEMPS'); };
    const j = JEUX, E = { k: undefined }; try { while (!R.fini && tot < duree) { const m = Array.isArray(manie) ? un(manie) : manie; E.fait = null; const t = tot; j[m].call(E); if (E.fait) L.push(`${F.t.toFixed(0)}s ${E.fait}${R.err ? ' ✗ ' + R.err : ''}`); if (tot === t) R.attends(.3); } } catch (e) { if (e.message !== 'TEMPS') { R.faute('ERREUR ' + e.stack.split('\n').slice(0, 6).join(' | ')); } } R.pas = pas0; return L;
  };
};
