// Ce que le robot de bandes.mjs fait de particulier dans chaque cassette. Chaque fonction est envoyée telle quelle dans la page : aucune variable extérieure.
// (api, étape) → true si l'image est prise en charge.
export const ROBOTS = {
  5: (a, e) => {
    const { F, G, J, vise, touche, tourne, n } = a; const D = F.duel; if (D?.choix) { a.arret(); const H = a.FIN === 'fausse' ? F.gens.vraie : F.fausse; const k = tourne(H.p.x, 1.2, H.p.z, .3); touche('objet', k < .08 && n % 20 === 0); return true; } touche('objet', false);
    const H = F.fausse; if (e === 'eleves' && H.m === 'traque' && H.distance < 3.4 && F.e.flashs > 0 && !(H.sonneT > 0)) { a.arret(); const k = tourne(H.p.x, 1.2, H.p.z, .6); touche('objet', k < .3 && n % 8 === 0); return true; }
    if (e === 'eleves' && !F.question && !G.dem && F.gens.vraie.visible && F.voitOn(F.gens.vraie.p, 1.2) && Math.hypot(F.gens.vraie.p.x - J.p.x, F.gens.vraie.p.z - J.p.z) < 8 && !(H.visible && H.m === 'traque')) { vise(F.gens.vraie.cible_); if (F.question) G.dem = 1; G.demT = (G.demT || 0) + 1; if (G.demT > 200) G.dem = 1; return true; } return false;
  },
  6: (a, e) => {
    const { F, J, touche, presse, tourne, vise, n, A } = a; if (F.objV === 'bas') { for (const k of ['avant', 'courir', 'agir']) touche(k, false); touche('accroupi', true); return true; } if (F.objV === 'corde') { a.arret(); touche('objet', n % 30 === 0); return true; } touche('objet', false);
    if (F.reculeR) { a.arret(); const q = A.sur(F.s + 6); tourne(q.x, 1.3, q.z); touche('arriere', true); return true; } if (F.mainR) { a.arret(); touche('agir', true); return true; }
    if (F.choixT) { const p = a.FIN === 'quinze' ? F.eleves.find(p => p !== F.intrus && p.la_) : F.intrus; if (a.d2(p.p.x, p.p.z) > 1.5) { a.va(p.p.x, p.p.z, { pres: 1.4, droit: true }); return true; } a.arret(); touche('agir', false); tourne(p.p.x, .8, p.p.z, .5); touche('objet', n % 120 > 3); return true; } return false;
  },
  7: (a, e) => { const { F } = a; F.choixRobot = a.FIN === 'allo' ? 1 : 0; if (F.chasseurs[0].actif && e === 'dernier' && F.but_ && F.objV !== 'tel') F.but_.bas = F.chasseurs[0].distance < 7; if (e === 'fuite' && F.but_ && !F.mort && !F.fils.L.has('saisi')) { a.va(F.but_.p.x, F.but_.p.z, { court: true, pres: .6 }); return true; } return false; },
  8: (a, e) => { const { F } = a; F.choixRobot = a.FIN === 'tenue' ? 1 : 0; if (F.fausse) { a.arret(); if (a.F.objV === 'lacheLa') a.presse('objet', 20); return true; } if (e === 'bal' && F.silence && !F.inter.tient) { a.arret(); a.touche('agir', false); return true; } if (e === 'eclat' && F.tente && a.FIN !== 'tenue') { a.arret(); a.touche('agir', false); return true; } if (e === 'retour' && F.but_) { a.va(F.but_.p.x, F.but_.p.z, { court: F.e.fin_ === 'lachee', pres: .5 }); return true; } return false; },
  9: (a, e) => { const { F } = a; if (F.ord?.actif) { for (const k of ['avant', 'courir']) a.touche(k, false); a.presse('agir', 6); return true; } if (e === 'dernier' && a.FIN === 'ouverte' && F.crie_ && !F.e.fin_) { if (a.d2(0, -1) > .5) a.va(0, -1, { pres: .5 }); else a.vise(F.A.portes.dehors.obj, true); return true; } return false; },
  10: (a, e) => {
    const { F, J } = a, d = F.gens.double; if (F.compose_ && F.choixRobot !== undefined) F.choixRobot = 1; if (F.regardeR && !F.vu_ && !F.mort) { a.arret(); a.touche('agir', false); if (!F.torcheOn) a.presse('lampe', 20); else a.touche('lampe', false); a.tourne(F.regardeR.x, F.regardeR.y, F.regardeR.z, .3); return true; } a.touche('lampe', false);
    if (e === 'lampe' && !F.torcheOn && J.p.z < -3.3) { a.arret(); a.presse('lampe', 20); return true; } if (e === 'lampe' && d.visible && !F.mort) { a.arret(); a.touche('agir', false); a.tourne(d.p.x, 1.2, d.p.z, .35); return true; }
    if (e === 'pas' && F.but_) { a.va(F.but_.p.x, F.but_.p.z, { pres: .5 }); a.touche('courir', false); const S = F.A.portes.sortie; if (!S.ouverte && !S.cible && a.d2(5, -18) < 1.6) a.vise(S.obj, false); return true; } if (e === 'ligne' && a.FIN === 'raccroche' && F.kL > .5) { a.arret(); a.touche('agir', false); return true; }
    const S = F.A.portes.sortie; if (F.but_ && F.but_.p.z < -18.5 && !S.ouverte && !S.cible && a.d2(5, -17.4) < 1.2) { a.vise(S.obj, false); return true; } return false;
  },
};
