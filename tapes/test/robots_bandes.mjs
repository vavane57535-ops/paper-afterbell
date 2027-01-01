// Ce que le robot de bandes.mjs fait de particulier dans chaque cassette. Chaque fonction est envoyée telle quelle dans la page : aucune variable extérieure.
// (api, étape) → true si l'image est prise en charge.
export const ROBOTS = {
  5: (a, e) => {
    const { F, G, J, vise, touche, tourne, n } = a; const D = F.duel; if (D?.choix) { a.arret(); const H = a.FIN === 'fausse' ? F.gens.vraie : F.fausse; const k = tourne(H.p.x, 1.2, H.p.z, .3); touche('objet', k < .08 && n % 20 === 0); return true; } touche('objet', false);
    const H = F.fausse; if (e === 'eleves' && H.m === 'traque' && H.distance < 3.4 && F.e.flashs > 0 && !(H.sonneT > 0)) { a.arret(); const k = tourne(H.p.x, 1.2, H.p.z, .6); touche('objet', k < .3 && n % 8 === 0); return true; }
return false;
  },
  6: (a, e) => {
    const { F, J, touche, presse, tourne, vise, n } = a, A = F.A; if (e === 'labo') { if (F.objV === 'baisse' && F.but_) { const q = F.but_.p; for (const k of ['arriere', 'courir', 'agir']) touche(k, false); const r = tourne(q.x, 1, q.z, .3); touche('accroupi', true); touche('avant', r < .6); return true; } return false; } if (F.objV === 'bas') { for (const k of ['avant', 'courir', 'agir']) touche(k, false); touche('accroupi', true); return true; } if (F.objV === 'corde') { a.arret(); touche('objet', n % 30 === 0); return true; } touche('objet', false);
    if (F.reculeR) { a.arret(); const q = A.sur(F.s + 6); tourne(q.x, 1.3, q.z); touche('arriere', true); return true; } if (F.mainR) { a.arret(); touche('agir', true); return true; }
    if (F.choixT) { const p = a.FIN === 'quinze' ? F.eleves.find(p => p !== F.intrus && p.la_ && p.i > 5) : F.intrus; const qx = p.p.x + Math.sin(p.ry) * 1.1, qz = p.p.z + Math.cos(p.ry) * 1.1, V = F.inter.tient?.c || F.inter.vise; if (V?.obj !== p.o && a.d2(qx, qz) > .35 && (a.d2(p.p.x, p.p.z) > 2.1 || n % 240 > 120)) { touche('objet', false); a.va(qx, qz, { pres: .3, droit: true }); return true; } a.arret(); touche('agir', false); tourne(p.p.x, .8, p.p.z, .5); touche('objet', V?.obj === p.o && n % 120 > 3); return true; } return false;
  },
  7: (a, e) => { const { F } = a; F.choixRobot = a.FIN === 'allo' ? 1 : 0; if (F.chasseurs[0].actif && e === 'dernier' && F.but_ && F.objV !== 'tel') F.but_.bas = F.chasseurs[0].distance < 7; if (e === 'fuite' && F.but_ && !F.mort && !F.fils.L.has('saisi')) { a.va(F.but_.p.x, F.but_.p.z, { court: true, pres: .6 }); return true; } return false; },
  8: (a, e) => {
    const { F, J, n } = a; F.choixRobot = a.FIN === 'tenue' ? 1 : 0; if (F.fausse) { a.arret(); if (F.objV === 'lacheLa') a.presse('objet', 20); return true; } if (F.objV === 'reflexe') { a.arret(); a.presse('objet', 30); return true; } a.touche('objet', false);
    if (e === 'griffe') { const G = F.G_, v = F.vraie; if (F.objV === 'eclat') { if (F.tente && a.FIN !== 'tenue') { a.arret(); a.touche('agir', false); return true; } return false; } if (F.objV === 'doucement' && G) { const p = F.A.piques.find(p => p.t >= 0 && p.t < p.d + .2 && a.d2(p.x, p.z) < 1.1); if (G.m !== 'frappe' || G.t < .35) { a.arret(); a.touche('agir', false); return true; } if (p) { a.va(J.p.x + (J.p.x > p.x ? 1.4 : -1.4), J.p.z, { pres: .2, droit: true }); return true; } } return false; }
    if (e === 'arene' && F.K_ && F.K_.m === 'gonfle' && F.K_.t < .9) { const m = F.miller.p, P = [[-10.8, -67.6], [-7.4, -62.6], [-1.6, -65], [-2.6, -59.6]].map(([x, z]) => { const d = Math.hypot(x - m.x, z - m.z); return [x + (x - m.x) / d * 1.0, z + (z - m.z) / d * 1.0]; }).sort((p, q) => a.d2(...p) - a.d2(...q))[0]; if (a.d2(...P) < 4) { a.va(...P, { court: true, pres: .3 }); return true; } }
    if (e === 'lun' && F.L_ && F.chat.m !== 'scene') { const L = F.L_, H = F.chat; if (!F.enPlace() && ['arme', 'bond'].includes(L.m) && F.flT <= 0 && H.distance < 9) { a.arret(); const k = a.tourne(H.p.x, 1.2, H.p.z, 1); a.touche('objet', k < .3 && n % 6 === 0); return true; } if (F.enPlace()) { a.arret(); a.touche('agir', false); a.tourne(H.p.x, 1.2, H.p.z, .5); return true; } }
    if (e === 'retour' && F.but_) { a.va(F.but_.p.x, F.but_.p.z, { court: F.e.fin_ === 'lachee', pres: .4 }); return true; } return false;
  },
  9: (a, e) => { const { F } = a; if (F.ord?.actif) { for (const k of ['avant', 'courir']) a.touche(k, false); a.presse('agir', 6); return true; } if (e === 'dernier' && a.FIN === 'ouverte' && F.crie_ && !F.e.fin_) { if (a.d2(0, -1) > .5) a.va(0, -1, { pres: .5 }); else a.vise(F.A.portes.dehors.obj, true); return true; } return false; },
  10: (a, e) => {
    const { F, J } = a, d = F.gens.double; if (F.compose_ && F.choixRobot !== undefined) F.choixRobot = 1; if (e === 'fontaine') { if (F.lecon_ && a.STYLE !== 'fonce') return false; return false; }
    if (F.regardeR && !F.vu_ && !F.mort && (e !== 'lit' || F.zone === 'chambre') && (e !== 'boutique' || F.frotte_) && (e !== 'noir' || !d.visible) && (e !== 'theatre' || F.men === 'derriere')) { a.arret(); a.touche('agir', false); if (!F.torcheOn && !F.oeilB) a.presse('lampe', 20); else a.touche('lampe', false); a.tourne(F.regardeR.x, F.regardeR.y, F.regardeR.z, .3); return true; }
    if (e === 'noir' && !F.mort) { if (d.visible && a.d2(d.p.x, d.p.z) < 9 && F.voitOn && F.espace.voit(F.cam.position, { x: d.p.x, y: 1.3, z: d.p.z })) { a.arret(); a.touche('agir', false); if (!F.torcheOn && !F.oeilB) a.presse('lampe', 20); else a.touche('lampe', false); a.tourne(d.p.x, 1.2, d.p.z, .35); return true; } if (F.torcheOn && !d.visible && !F.regardeR) { a.presse('lampe', 20); return false; } a.touche('lampe', false); return false; }
    if (F.torcheOn && e !== 'noir' && e !== 'fontaine' && a.n % 90 === 0) a.presse('lampe', 20); else a.touche('lampe', false); if (e === 'pas' && F.but_) { a.va(F.but_.p.x, F.but_.p.z, { pres: .5 }); a.touche('courir', false); return true; } if (e === 'ligne' && a.FIN === 'raccroche' && F.kL > .5) { a.arret(); a.touche('agir', false); return true; } return false;
  },
  11: (a, e) => {
    const { F, J } = a; if (e === 'cour') { a.touche('avant', !F.debranche_ && !!F.pousseV); a.touche('agir', !!F.debranche_); return true; } const K = ['atelier', 'ouest', 'nord', 'biblio', 'est', 'cantine', 'sud', 'hall', 'poste']; if (e === 'hall') { F.choixRobot = a.FIN === 'ouverts' ? 0 : 1; if (F.ouvrePorte && !F.dehors_) { if (a.d2(0, -1.3) > .5) a.va(0, -1.3, { pres: .4, court: true }); else { a.arret(); a.tourne(0, 1.2, -.05, .4); a.touche('agir', true); } return true; } return false; }
    if (F.assis && (e === 'poste' || e === 'chariot')) {
      if (F.hud.C) return false; const but = n => { if (F.cam_ === n) return true; const d = (K.indexOf(n) - K.indexOf(F.cam_) + 9) % 9; a.presse(d < 5 ? 'droite' : 'gauche', 5); return false; }; if (e === 'poste') { but(F.objV === 'atelier' ? 'atelier' : 'ouest'); return true; } const V = F.vo, C = F.ch; if (!C.libre) return true; if (V.n === 'poste' && V.leurre === 'poste') { if (F.on && (V.al || 0) > 1) a.presse('lampe', 30); return true; } if (!F.on) { a.presse('lampe', 30); return true; }
      const L = F.trajet(V.n, C.n).length; if (V.actif && !V.leurre && L <= 2 && F.micro >= 1) { const loin = ['cantine', 'atelier', 'est', 'ouest'].filter(k => k !== C.n && k !== V.n).sort((x, y) => F.trajet(C.n, y).length - F.trajet(C.n, x).length)[F.nApp % 2]; if (but(loin)) a.presse('agir', 20); return true; } if (F.cam_ === C.n) a.presse('droite', 8); return true;
    }
    if (e === 'ronde' && F.cab.visible) { const d = Math.hypot(F.cab.p.x - J.p.x, F.cab.p.z - J.p.z); a.touche('courir', false); if (d < 5.5 && !J.cache) { const x = J.p.x - F.cab.p.x, z = J.p.z - F.cab.p.z; const A = a.abri(7); if (A && d > 2.2) { a.va(A.x ?? A.p?.x, A.z ?? A.p?.z, { court: true, pres: .6 }); if (a.d2(A.x ?? A.p?.x, A.z ?? A.p?.z) < 1.3) { a.vise(A.o, false); } return true; } a.va(J.p.x + x / d * 3, J.p.z + z / d * 3, { court: true, pres: .5 }); return true; } if (J.cache) { if (d > 8) { a.presse('agir', 20); } return true; } }
    return false;
  },
  // 12 : attend d'être à bout portant, garde la lumière, tient ce qui pousse, ouvre aux trois coups seulement
  12: (a, e) => {
    const { F, J, A } = a; F.finRobot = a.FIN; if (F.mort) return false; if (!F.peurK) F.peurK = 0;
    if (e === 'couloir' || e === 'dehors') { let B = null, D = 9; for (const o of F.ombres) if (o.m === 'court' && o.d < D) { B = o; D = o.d; } if (!B) { a.touche('objet', false); return false; } a.touche('agir', false); a.arret(); a.tourne(B.p.x, 1.3, B.p.z, .5); a.touche('objet', F.arme.t <= 0 && D < (a.STYLE === 'fonce' ? 3.4 : 2.5) && a.n % 4 < 2); return true; }
    if (e === 'sortie') { const r = F.hyuto, d = r.actif ? r.distance : 99, veut = d > 8; if (F.torcheOn !== veut) a.presse('lampe', 20); return false; }
    const P = { porte: [16, -9.8], direction: [14.6, -9.3], volet: [19.9, -5.3], tab: [14.8, -9.6] }, O = { porte: A.porteO_, direction: A.dirO_, volet: A.manO_ }, T = F.att, va = (k, obj) => { if (a.d2(...P[k]) > .6) { a.touche('agir', false); a.va(...P[k], { court: true, pres: .45 }); return true; } a.arret(); a.vise(obj, true); return true; };
    if (e !== 'siege') return false; if (F.toc && (F.toc.vrai || a.STYLE === 'fonce' && !a.G.morts.some(m => m[2] === 'faux')) && !(T.direction && !F.mis.direction)) return va('porte', A.porteO_);
    const dOk = F.e.simon === true, pOuv = T.porte && !F.mis.couloir, dOuv = T.direction && !F.mis.direction && !dOk, second = F.mis.couloir ? 'couloir' : F.mis.direction ? 'direction' : null, veut = T.direction && !dOk && (T.volet || T.porte) ? 'direction' : T.porte && (T.volet || T.direction) ? 'couloir' : null;
    if (!F.mis.infirmerie && F.enMain > 0) return va('tab', F.log.infirmerie); if (F.enMain > 0) return va('tab', F.log[veut || (T.direction && !dOk ? 'direction' : 'couloir')]); if (veut && second && veut !== second) return va('tab', F.log[second]);
    if (T.volet && F.volet < .97) return va('volet', O.volet); if (pOuv) return va('porte', O.porte); if (dOuv) return va('direction', O.direction); a.touche('agir', false); a.touche('objet', false); a.va(...P.tab, { pres: .6 }); return true;
  },
  // 13 : garde Le Sourire à l'œil quand il est près, cligne quand il est loin, dégèle près d'un feu, sonne en le regardant
  13: (a, e) => {
    const { F, J } = a; F.finRobot = a.FIN || 'seul'; const H = F.sou, d = H.actif ? H.distance : 99; if (F.mort) return false; F.auto_ = e === 'minuit' && F.e.fin_ === 'seul'; const act = H.actif && H.vu_ && !F.sauf;
    a.touche('lampe', act && (F.oeil < (d > 9 ? .8 : d > 6 ? .5 : .10) && d > 3.5 || a.K.bas.has('KeyF') && F.oeil < .9 && d > 4.5)); if (!act) { a.touche('objet', false); return false; }
    if (F.t - (F.rTap || -9) > 5 && d < 2.3 && F.averts < 3) { F.rTap = F.t; a.touche('objet', true); return false; } a.touche('objet', false);
    if (e === 'minuit' && F.joue) { if (F.inter.tient) { a.touche('agir', true); a.tourne(H.p.x, 2.0, H.p.z, .35); return true; } return false; }
    if (F.inter.tient) { a.touche('agir', true); if (d < 7) a.tourne(H.p.x, 2.2, H.p.z, .4); return true; }
    if (d < 5 && a.STYLE === 'prudent' && F.t - (F.rVu || -9) > 2.2) { a.arret(); a.tourne(H.p.x, 2.0, H.p.z, .5); if (F.leVoit) F.rVu = F.t; return true; }
    return false;
  },
  // 14 : passe d'un rocher à l'autre quand le faisceau approche, marche près des morts, regarde les yeux violets, tire sur ceux sans ombre
  14: (a, e) => {
    const { F, J, K } = a; F.finRobot = a.FIN || 'tir'; if (F.mort) return false; const tirer = () => { if (F.tirT <= 0 && a.n % 6 === 0) { K.neuf.add('KeyG'); K.bas.add('KeyG'); } else K.bas.delete('KeyG'); }; K.bas.delete('KeyG');
    if (e === 'chute' && F.oeilOn && !J.fige) { const c = F.cibleO, d = c ? Math.hypot(c.x - J.p.x, c.z - J.p.z) : 99, O = F.A.faisceau.p, L = F.A.rocs.map(([x, z, r]) => { const dx = x - O.x, dz = z - O.z, l = Math.hypot(dx, dz); return [x + dx / l * (r + .55), z + dz / l * (r + .55)]; }).filter(p => p[1] > -73).sort((p, q) => a.d2(...p) - a.d2(...q)); const P = L[0]; if (d < 15 || F.vuK > 0) { if (a.d2(...P) > .5) a.va(P[0], P[1], { court: true, pres: .4 }); else { a.arret(); a.tourne(J.p.x + O.x - J.p.x, 20, O.z, .2); } return true; } a.va(0, -73, { court: true, pres: 1 }); if (J.p.z < -60) a.touche('courir', false); return true; }
    if (e === 'alice') { a.touche('courir', false); return false; }
    if (e === 'pluie' && F.amV) { a.arret(); const p = F.vio.userData.p; a.tourne(p.x, p.y, p.z, .22); return true; }
    if (e === 'portail' && F.armeOn && F.amV) { a.arret(); const p = F.vio.userData.p, k = a.tourne(p.x, p.y, p.z, .7), Z = F.gens.alice.p; if (k < .03 && Math.abs(p.x - Z.x) > .9) tirer(); return true; }
    if (e === 'arene' && F.vague_) { const L = F.vague_.L.filter(o => o.parti && !o.H.brule && o.H.visible && !o.H.vrai).map(o => o.H).sort((x, y) => x.distance - y.distance), H = L[0]; if (H && H.distance < 15) { a.arret(); const k = a.tourne(H.p.x, 1, H.p.z, .5); if (k < .05 && F.ecl >= 1) tirer(); return true; } }
    if (e === 'clochette' && F.peutTir) { if (F.finRobot === 'tir' && F.clara) { a.arret(); const k = a.tourne(F.clara.x, 1.2, F.clara.z, .3); if (k < .05 && F.clara.z > -176) tirer(); return true; } return false; }
    if (e === 'oeil' && !J.fige) { const b = F.barrages.find(b => b.vif && J.p.z - b.z < 9.7 && J.p.z > b.z); if (b) { a.arret(); const k = a.tourne(b.x, b.y + 2.3, b.z + .2, .6), H = F.morts_.find(H => H.tient === b && !H.brule); if (k < .03 && F.ecl >= 1 && (!H || Math.abs(H.p.x - b.x) > 1.05)) tirer(); return true; } } return false;
  },
  // la boucle : on file au levier, on s'arrête devant une ombre, on tient
  15: (a, e) => {
    const { F, J } = a; F.finRobot = a.FIN || 'passe'; F.auto_ = e === 'seconde' || e === 'course' && F.sauf; if (F.mort) return false;
    if (e === 'course') { if (J.fige || !F.vagOn) return false; const x = F.voie(J.p.z); a.va(x ?? J.p.x * .8, J.p.z - 5, { court: true, pres: .3, droit: true }); return true; }
    const C = F.coup; if (C && C.ici < 2 && !F.tenu && !F.tirePorte) { const d = Math.hypot(J.p.x - C.x, J.p.z - C.z); if (d < 3.1) { a.arret(); if (d < 1.9) { a.tourne(J.p.x * 2 - C.x, 1.4, J.p.z * 2 - C.z, 1); a.touche('avant', true); } return true; } } if (F.tenu) { a.arret(); a.touche('agir', true); return true; } return false;
  },
  // l'acte final : tout droit, d'une lueur à l'autre ; on passe par le milieu pour changer de décor
  16: (a, e) => {
    const { F, J } = a; F.finRobot = a.FIN || 'matin'; if (e === 'midi' && F.peutGout) { a.touche('agir', a.tourne(F.oDes.position.x, F.oDes.position.y, F.oDes.position.z, .4) < .05); return true; } if (F.mort || J.fige) return false; const T = F.but_; if (!T || !/^(course|choix|matin|soir|seize)/.test(e) ) return false; if (e === 'soir' && T.p.z > J.p.z) { a.touche('agir', false); a.touche('avant', a.tourne(0, 1.45, J.p.z + 3, .4) < .7); return true; } const p = T.p, loin = J.p.z - p.z, x = loin > 4.2 && Math.abs(J.p.x) > .5 ? 0 : loin > 1.3 ? p.x * .25 : p.x, z = loin > 4.2 && Math.abs(J.p.x) > .5 ? J.p.z - 1.6 : loin > 1.3 ? J.p.z - 2.5 : p.z;
    const d = Math.hypot(J.p.x - p.x, J.p.z - p.z); if (d < .62 && T.agir) { a.arret(); const k = a.tourne(T.obj.position.x, T.obj.position.y, T.obj.position.z, .45); a.touche('agir', k < (e === 'choix' ? .05 : .3)); return true; } a.touche('agir', false); const k = a.tourne(x, 1.45, z, .4); a.touche('avant', k < .7); a.touche('courir', k < .4 && d > 1.2); return true;
  },
};
