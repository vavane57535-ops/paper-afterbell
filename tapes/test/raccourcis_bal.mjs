// Raccourcis du robot de la cassette 02, installés dans la page après robot_bal.mjs : aller à une étape, la placer, attendre un moment de la valse…
export const outils = () => {
  const r = window.r = rob, V3 = F.cam.position.constructor; window.C ??= []; window.ok = (v, t) => { C.push([!!v, t]); return !!v; }; window.V3 = V3;
  window.dit = id => J.some(l => new RegExp(' ' + id + ' ').test(l)); window.nb = re => J.filter(l => re.test(l)).length; window.f = () => F.e.faits; window.H = F.histoire;
  const ORDRE = ['simon', 'photo', 'pansements', 'retour', 'regle', 'cache', 'secours', 'mot', 'cle', 'rentre', 'rapporte', 'ouvre'], P = { simon: [1.6, -29.7], photo: [.75, -41.9], pansements: [.75, -41.9], retour: [15.8, -6.6], regle: [1.6, -34.6], cache: [1.6, -33.6], secours: [-1, -30.4], mot: [.4, -47.6], cle: [.4, -47.6], rentre: [-17.4, -53], rapporte: [-16.9, -46], ouvre: [1.6, -34.4] }, U = ['cartons', 'carnet', 'dit:B02', 'cachee'];
  Object.assign(window, { ORDRE,
    jusqua: (k, t = 700, o) => r.joue(t, () => F.e.etape === k, o),
    // reprend directement à une étape, comme le ferait une sauvegarde
    saute(k, o = {}) { const e = F.prend(), i = ORDRE.indexOf(k), n = j => i >= ORDRE.indexOf(j); e.etape = k; e.portes = {}; e.faits = { ...(n('regle') ? { nuit: true } : {}), ...(n('mot') ? { secours: true } : {}), ...(n('cle') ? { mot: true } : {}), ...(n('rentre') ? { cle: true } : {}), ...(o.faits || {}) }; e.objets = { appareil: n('photo'), invitation: o.invit || 'stand' }; e.uniques = [...U, ...(n('mot') ? ['hp'] : []), ...(o.uni || ['vitre', 'casier'])]; const p = o.p || P[k]; e.joueur = { x: p[0], y: 0, z: p[1], l: p[2] || 0, t: 0 }; r.sp = null; r.fini = null; F.debut(e); F.sauveEssai = e; r.attends(.6); return F.e.etape; },
    // la place devant nous, en vue, à d mètres
    pres(d = 5, o = {}) { const S = F.alice, Q = F.joueur.p; F.fils.stop('recit'); H.saufT = -99; H.obj ||= 'secours'; S.libere(9); S.bal.loin = 0; S.repasT = -1; const L = []; for (let i = 0; i < 36; i++) { const a = i / 36 * 6.283, k = F.espace.case(Q.x + Math.sin(a) * d, Q.z + Math.cos(a) * d, 0, 2, 1); if (k < 0) continue; const q = F.espace.point(k); if (F.espace.voit(new V3(q.x, 1.6, q.z), F.cam.position)) L.push(q); } const q = L[0] || Q; r.sp = null; S.place(q.x, q.z, Math.atan2(Q.x - q.x, Q.z - q.z), 0); S.scene = !!o.scene; r.tourne(S.tp); return q.distanceTo(Q); },
    regarde(t = .1) { return r.attends(t, () => { r.tourne(F.alice.tp); }); }, silence(d = 9) { const M = F.musique; if (M.phase === 'joue') M.coupe(d); return r.attends(3, () => M.tait); }, joueMus() { F.musique.lance('valse', 'gym'); F.musique.premier(99); },
    marche(t, a = {}) { r.touche('avant', true); if (a.bas) r.touche('accroupi', true); if (a.cours) r.touche('courir', true); const q = r.attends(t, a.f); for (const k of ['avant', 'accroupi', 'courir']) r.touche(k, false); return q; },
  });
};
