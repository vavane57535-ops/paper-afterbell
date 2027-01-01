// Ce que le robot de bandes.mjs fait de particulier dans chaque cassette. Chaque fonction est envoyée telle quelle dans la page : aucune variable extérieure.
// (api, étape) → true si l'image est prise en charge.
export const ROBOTS = {
  5: (a, e) => {
    const { F, G, J, vise, touche, tourne, n } = a; const D = F.duel; if (D?.choix) { a.arret(); const H = a.FIN === 'fausse' ? F.gens.vraie : F.fausse; const k = tourne(H.p.x, 1.2, H.p.z, .3); touche('objet', k < .08 && n % 20 === 0); return true; } touche('objet', false);
    const H = F.fausse; if (e === 'eleves' && H.m === 'traque' && H.distance < 3.4 && F.e.flashs > 0 && !(H.sonneT > 0)) { a.arret(); const k = tourne(H.p.x, 1.2, H.p.z, .6); touche('objet', k < .3 && n % 8 === 0); return true; }
    if (e === 'eleves' && !F.question && !G.dem && F.gens.vraie.visible && F.voitOn(F.gens.vraie.p, 1.2) && Math.hypot(F.gens.vraie.p.x - J.p.x, F.gens.vraie.p.z - J.p.z) < 8 && !(H.visible && H.m === 'traque')) { vise(F.gens.vraie.cible_); if (F.question) G.dem = 1; G.demT = (G.demT || 0) + 1; if (G.demT > 200) G.dem = 1; return true; } return false;
  },
};
