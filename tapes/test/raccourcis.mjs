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
    // l'îlot (meuble dont on peut faire le tour) le plus proche d'un point
    ilot(x, z, y = 0) { const K = F.simon.cercle; return K.ilots(y).slice().sort((a, b) => K.ecart(a, { x, z }) - K.ecart(b, { x, z }))[0]; },
    // court autour d'un îlot comme quelqu'un qui garde le meuble entre lui et Simon ; s'arrête quand f() est vrai
    rond(i, t = 20, f = () => false, o = {}) {
      const P = F.joueur.p, S = F.simon, K = S.cercle, G = F.espace.G, A = 40, B = []; for (let k = 0; k < A; k++) { const a = k / A * 6.2832; let q = null; for (let d = 4.5; d > .2; d -= .1) { const x = i.c.x + Math.sin(a) * d, z = i.c.z + Math.cos(a) * d; if (i.L.has(K.cellule(x, z))) break; q = [i.c.x + Math.sin(a) * (d + .06), i.c.z + Math.cos(a) * (d + .06)]; } B.push(q); }
      const an = p => Math.atan2(p.x - i.c.x, p.z - i.c.z), dif = a => Math.atan2(Math.sin(a), Math.cos(a)); let s = o.sens || 0, v0 = null; r.touche('courir', true); const R = r.attends(t, () => { if (f()) return true; const a = an(P), e = dif(an(S.c.p) - a); if (!s || !o.fixe && Math.abs(e) < 1.7 && Math.sign(e) === s) s = e > 0 ? -1 : 1; let k = Math.round(a / 6.2832 * A), n = 0, q; do { k += s; q = B[(k % A + A) % A]; n++; } while (n < 12 && (!q || Math.hypot(q[0] - P.x, q[1] - P.z) < .5)); r.tourne({ x: q[0], y: F.cam.position.y, z: q[1] }); r.touche('avant', true); return false; }); r.touche('avant', false); r.touche('courir', false); return R === true; },
    // met le joueur et Simon de part et d'autre d'un meuble, en pleine poursuite
    face2(x, z, sx, sz, o = {}) { const S = F.simon, J = F.joueur; r.sp = null; S.libere(99); F.histoire.coups = 0; F.histoire.saufT = o.sauf ? 1e9 : 0; S.cercle.remet(); S.recT = -9; J.place(x, z, 0, 0, o.y || 0); S.place(sx, sz, Math.atan2(x - sx, z - sz), o.y || 0); S.finT = F.t; S.voit = true; S.jauge = 1.2; S.chasse('vue'); },
    // un meuble : chaque réponse forcée l'une après l'autre, puis au hasard. pos = joueur x, z puis Simon x, z
    tours([x, z], pos, L, meuble) {
      saute('cles', { p: [2, 0, 2.5, 0] }); const K = F.simon.cercle, S = F.simon; for (const q of L) { if (meuble) F.brise(meuble, 0, { anime: false }); face2(...pos, { sauf: true }); K.force = q; K.faits.length = 0; const i = ilot(x, z), t = F.t; let tg = 0, arr = 0; rond(i, 16, () => { if (K.faits.length && !tg) tg = F.t; if (tg && S.c.vit < .4 && !K.faits.p) arr += r.dt; return tg && !K.enCours && F.t > tg + .5; });
        ok(K.faits.length === 1 && K.faits[0].quoi === q, q + ' : au bout de ' + (tg - t).toFixed(1) + ' s de ronde, ' + (F.t - tg).toFixed(1) + ' s de geste'); ok(tg - t > 3, 'pas avant 3 s'); ok(!K.enCours && K.enMain && S.enChasse, 'la poursuite reprend'); if (q === 'casse') ok(F.e.A.meubles[meuble] === 2 && K.libre(x, z, 0), 'effondré : la voie est libre'); if (q === 'glisse') ok(S.dj < 4.5, 'il a coupé la route : ' + S.dj.toFixed(1) + ' m'); }
      if (meuble) F.brise(meuble, 0, { anime: false }); K.force = null; let n = 0; const vus = new Set(); for (let e = 0; e < 3; e++) { face2(...pos, { sauf: true }); K.faits.length = 0; if (meuble) F.brise(meuble, 0, { anime: false }); rond(ilot(x, z), 32, () => K.faits.length >= 3 && !K.enCours); const f = K.faits.map(q => q.quoi); f.forEach(q => vus.add(q)); n += f.length; ok(f.length, 'au hasard : ' + f.join(', ')); ok(f.every((q, i) => !i || q !== f[i - 1]), 'jamais deux fois de suite'); }
      ok(n >= 4, n + ' réponses'); ok(vus.size > 1, 'variées : ' + [...vus].join(', ')); },
    verrous(L = ['derriere', 'entree', 'rouge']) { for (const n of L) { const d = F.M.portes[n], c = [...F.inter.L].find(c => c.obj === d.g); if (d.cible > .2) r.agitC(c, /Fermer/); r.attends(1.2); if (d.verrou === 'mis') continue; const re = /verrou/i; r.agitC(c, re); } return L.filter(n => F.M.portes[n].verrou === 'mis'); },
  });
};
