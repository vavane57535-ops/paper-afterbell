// Raccourcis du robot, installés dans la page après robot.mjs : aller à une étape, mourir, reprendre, regarder Simon…
export const outils = () => {
  const r = window.r = rob; window.C ??= []; window.ok = (v, t) => { C.push([!!v, t]); return !!v; };
  window.dit = id => J.some(l => new RegExp('  ' + id + ' ').test(l)); window.nb = re => J.filter(l => re.test(l)).length; window.f = () => F.e.faits;
  const VUS = ['cartons', 'grille', 'lanterne', 'vu1', 'vu2', 'vu3'];
  Object.assign(window, {
    jusqua: (k, t = 700, o) => r.joue(t, () => F.e.etape === k, o),
    // reprend directement à une étape, comme le ferait une sauvegarde
    saute(k, o = {}) {
      const e = F.prend(); e.etape = k; const tard = !['depart', 'porte', 'manger', 'rideaux', 'tele', 'appel', 'retour', 'bruit'].includes(k); Object.assign(e.faits, { mange: true, assis: true }, tard ? { vuFace: k !== 'monter' && k !== 'appel2' && k !== 'face' } : {}, o.faits); e.uniques = [...new Set([...(e.uniques || []), ...VUS, ...(o.uni || [])])].filter(u => !(o.sans || []).includes(u)); const mise = tard && k !== 'monter' ? 'mise' : null;
      Object.assign(e.A, { rideaux: { 'f-salon': 1, 'f-salon2': k === 'retour' ? 0 : 1, 'f-salon3': 1 }, chaines: { entree: mise, rouge: mise, derriere: mise, balcon: mise } }, tard ? { lit: true, mur: true, pince: 'sol' } : {}, o.A); e.objets.torche = 'joueur'; e.courant = !tard || k === 'monter' || k === 'appel2'; if (o.p) e.joueur = { x: o.p[0], y: o.p[1], z: o.p[2], l: o.p[3] || 0 }; r.sp = null; F.debut(e); F.sauveEssai = e; r.attends(.6); return F.e.etape; },
    pres(d = 5) { const S = F.simon, P = F.joueur.p; S.dir.loin = 0; const L = []; for (let i = 0; i < 24; i++) { const a = i / 24 * 6.283, k = F.espace.case(P.x + Math.sin(a) * d, P.z + Math.cos(a) * d, P.y, 2, 1); if (k < 0) continue; const q = F.espace.point(k); if (F.espace.voit(new q.constructor(q.x, q.y + 1.4, q.z), F.cam.position)) L.push(q); } const q = L[0] || P; r.sp = null; S.libere(4); S.place(q.x, q.z, Math.atan2(P.x - q.x, P.z - q.z), q.y); return q.distanceTo(P); },
    regardeSimon(t = .1) { return r.attends(t, () => { r.tourne(F.simon.tp); }); },
    // reste là jusqu'à ce que la hache tombe deux fois
    laisse(t = 90) { const c = r.captures || 0; return r.attends(t, () => (r.captures || 0) > c) === true; },
    verrous(L = ['derriere', 'entree', 'rouge']) { for (const n of L) { const d = F.M.portes[n], c = [...F.inter.L].find(c => c.obj === d.g); if (d.cible > .2) r.agitC(c, /Fermer/); r.attends(1.2); if (d.verrou === 'mis') continue; const re = /verrou/i; r.agitC(c, re); } return L.filter(n => F.M.portes[n].verrou === 'mis'); },
  });
};
