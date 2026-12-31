// Les réglages du JOUEUR pour la cassette 02 (ceux d'Alice sont dans cadences.js). Mètres, secondes, mètres par seconde.
// Un chiffre n'existe qu'à un seul endroit : ici, ou dans cadences.js, jamais dans les deux.
const NORMAL = {
  mode: 'normal',
  // vie : nombre de coups que l'on encaisse (le dernier tue) ; guerit : secondes sans poursuite ; soin : E tenu au lavabo ou G tenu
  vies: 2, guerit: 75, soin: 3, bandages: 2, colereMort: 60,
  grace: { recule: 2, avance: 3 },
  surprises: 3, // sursauts dans toute une partie, jamais un de plus
  // jusqu'où l'on nous entend
  bruit: {
    accroupi: 1.1, marche: 3.5, course: 8, porte: 3, claque: 13, caler: 5, taper: 14, poignee: 4, casier: 3.5,
    usayuko: 3, gemit: 4, lysia: 5, frigy: 4, flash: 9, recharge: 3, souffle: 5, chaine: 18, disque: 40,
  },
  // porter quelqu'un, tenir une main
  porte: { usayuko: 1.4, simon: 2.8, lysia: 1.5, evanoui: .3, evanouiA: 60, reveil: 10, ecart: 1.2 },
  // durée des gestes tenus
  tient: { prendre: .8, poser: .5, main: 1.5, caler: .8, doigt: 1, eclat: 1, bandage: 2, bander: 3, collier: 2.2, cadenas: 3, chaine: 3 },
  claque: { delai: .7, ferme: .2 }, // on claque sans viser dans les 0,7 s après le seuil
  souffle: { air: 7, revient: 5 },
  poignee: { delai: .8, premier: 1.1, tient: 1.6 }, // secondes pour l'attraper, la première fois, puis pour la tenir
  flash: { portee: 9, angle: 34, recharge: 14, cran: 90 }, // cran : secondes sans flash pour retrouver un rang (F.alice.flash(p, d, k))
};
const HISTOIRE = {
  ...NORMAL, mode: 'histoire', vies: 3, guerit: 45,
  bruit: {
    ...NORMAL.bruit, accroupi: 1, marche: 2.4, course: 6, porte: 2.5, claque: 9, caler: 3.5,
    usayuko: 2.4, gemit: 3, lysia: 3.5, frigy: 3, flash: 6, recharge: 2, souffle: 3, chaine: 12,
  },
  souffle: { air: 10, revient: 5 }, poignee: { delai: 1.3, premier: 1.6, tient: 1.6 }, flash: { ...NORMAL.flash, recharge: 11 },
};
export const valeurs = mode => mode === 'histoire' ? HISTOIRE : NORMAL;

// ce que l'on lit en visant une porte (nom de l'ouverture dans ecole/plan.js)
export const NOMS_PORTES = {
  hall: 'L’entrée de l’école', patio_n: 'La porte du patio', patio_s: 'La porte du patio', biblio_n: 'La bibliothèque', biblio_s: 'La bibliothèque',
  cf_no: 'Les portes coupe-feu', cf_se: 'Les portes coupe-feu', couloir_alice: 'Le couloir d’Alice', musique: 'La salle de musique', gym: 'Le gymnase', gym_e: 'Le gymnase',
  reserve: 'La réserve', toilettes: 'Les toilettes', info: 'La salle d’informatique', direction: 'Le bureau de la direction', infirmerie: 'L’infirmerie',
  maths: 'La salle de maths', classe: 'La salle de classe', cantine: 'La cantine', cantine_s: 'La cantine', cuisine: 'La cuisine', classe_maths: 'La porte entre les classes',
  coulisses: 'Les coulisses', coulisses_o: 'La porte des coulisses', alice: 'La chambre d’Alice', gym_coulisses: 'La porte des coulisses', gym_reserve: 'La réserve',
  secours: 'La sortie de secours', cuisine_cantine: 'La cuisine', livraison: 'La porte des livraisons', hall_info: 'La salle d’informatique',
  hall_direction: 'Le bureau de la direction', direction_infirmerie: 'Le bureau de la direction',
};
