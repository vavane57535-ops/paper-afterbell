// Raccourcis de la cassette 02, installés dans la page après robot_bal.mjs : aller à une étape, poser quelqu'un quelque part, mourir et reprendre, sauver et relire.
export const outils = () => {
  const r = window.r = rob, V3 = F.cam.position.constructor; window.C ??= []; window.ok = (v, t) => { C.push([!!v, t]); return !!v; }; window.V3 = V3; window.H = F.histoire; window.ORDRE = F.ETAPES;
  window.vuJ = re => J.some(l => re.test(l)); window.nb = re => J.filter(l => re.test(l)).length; window.f = () => F.e.faits; window.dit = id => J.some(l => new RegExp(' ' + id + ' ').test(l));
  // où se trouve le joueur, et ce qui est acquis, au début de chaque étape
  const INF = [16, -12.4, Math.PI / 2], P = { fenetre: [16.6, -8.2, Math.PI], couloir: INF, bal: [1.6, -34.2], princesse: [1.6, -34.2], manche1: [1.6, -34.6], usayuko: INF, viande: INF, chaine: INF, plan: INF, collier: [-8.6, -45.2, -Math.PI / 2], fuite: [.2, -38.9, Math.PI / 2], duel: [1.6, -35] };
  Object.assign(window, {
    // reprend directement à une étape, comme le ferait une sauvegarde. o : { p: [x, z, lacet], objets, vie, allies, monde, faits, eleves, uni, manche } s'ajoutent à ce que l'étape suppose
    saute(k, o = {}) {
      const i = ORDRE.indexOf(k), n = j => i >= ORDRE.indexOf(j); if (i < 0) throw new Error('étape inconnue : ' + k); if (F.cachettes.dans) F.cachettes.sort(true); const e = F.prend(), p = o.p || P[k];
      Object.assign(e, { etape: k, echecs: 0, joueur: { x: p[0], y: 0, z: p[1], l: p[2] || 0, t: 0 }, objets: { appareil: n('princesse'), trousse: n('couloir'), scalpel: n('collier'), cle: n('fuite'), chaine: false, ...o.objets }, vie: { blesse: 0, bandages: F.V.bandages, grace: false, ...o.vie }, manches: { n: o.manche ?? Math.max(0, i - 3), morts: 0 }, alice: { colere: 0, plancher: 0, flashs: [], derniere: null, ...o.alice }, eleves: o.eleves || [4, 4, 4], fen: { bandage: n('couloir'), brique: n('plan') } });
      e.monde = { portes: {}, cassees: [], cachettes: [], chaises: {}, disques: {}, corps: n('manche1'), issues: n('manche1') ? 1 : 0, ...o.monde }; e.allies = { ...(n('viande') ? { usayuko: { etat: 'refuge', x: F.D.lits[0].p.x, z: F.D.lits[0].p.z, ry: F.D.lits[0].ry, prises: 0, bande: true } } : {}), ...o.allies }; e.faits = { cartons: true, ...(n('couloir') ? { soignee: true } : {}), ...o.faits }; e.uniques = o.uni || []; e.sursauts = o.sursauts || [];
      r.fini = null; r.tenuT = 0; F.debut(e); F.sauveEssai = structuredClone(e); r.attends(.6); return F.e.etape;
    },
    jusqua: (k, t = 120) => r.attends(t, () => ORDRE.indexOf(F.e.etape) >= ORDRE.indexOf(k)), va: (x, z, o) => r.va(x, z, o), seCache: (id, o) => r.seCache(id, o), sort: () => r.sort(), porte: (nom, o) => r.porte(nom, o), pose: () => r.pose(),
    // place un allié sans passer par le jeu : lit si le point est à moins d'un mètre d'un lit
    met(nom, x, z, etat) { const a = F.allies.de(nom); F.allies.pose(nom, new V3(x, 0, z), 0); if (etat) a.etat = etat; return a.etat; },
    // une mort et sa reprise, par le vrai chemin (main.js). Rend l'attente du joueur : les secondes entre la fin de la mise à mort (noir) et le retour des commandes.
    meurs(quoi = 'M1', cause = 'course') { const n = F.e.echecs, t = F.t; if (!F.tue(quoi, { cause })) return -1; r.attends(12, () => F.mourant?.dit || F.e.echecs > n); const t1 = F.t; window.scene_ = +(t1 - t).toFixed(2); r.attends(12, () => F.e.echecs > n && !F.mourant && !F.tenu && F.i.noir < .5); return +(F.t - t1 + .01).toFixed(2); },
    // sauve et relit tout de suite : rend les différences (vide si rien ne se perd)
    relis() { const a = F.prend(); F.debut(structuredClone(a)); const b = F.prend(), D = []; const cmp = (x, y, c) => { if (x && y && typeof x === 'object' && typeof y === 'object') for (const k of new Set([...Object.keys(x), ...Object.keys(y)])) cmp(x[k], y[k], c + '.' + k); else if (typeof x === 'number' && typeof y === 'number' ? Math.abs(x - y) > .35 : x !== y) D.push(`${c} : ${JSON.stringify(x)} → ${JSON.stringify(y)}`); }; cmp(a, b, 'e'); return D; },
    // Alice devant nous, à d mètres et en vue
    pres(d = 5, nom = 'essai') { const Q = F.joueur.p; F.alice.scene(nom); for (let i = 0; i < 36; i++) { const a = F.joueur.lacet + Math.PI + (i % 2 ? -1 : 1) * (i >> 1) / 36 * 6.283, k = F.espace.case(Q.x + Math.sin(a) * d, Q.z + Math.cos(a) * d, 0, 2, 1); if (k < 0) continue; const q = F.espace.point(k); if (!F.espace.voit(new V3(q.x, 1.6, q.z), F.cam.position)) continue; F.alice.place(q.x, q.z, Math.atan2(Q.x - q.x, Q.z - q.z)); r.tourne(new V3(q.x, 1.7, q.z)); return +q.distanceTo(Q).toFixed(2); } return -1; },
    marche(t, a = {}) { r.touche('avant', true); if (a.bas) r.tape('accroupi'); if (a.cours) r.touche('courir', true); const q = r.attends(t, a.f); for (const k of ['avant', 'courir']) r.touche(k, false); if (a.bas) r.tape('accroupi'); return q; },
  });
};
