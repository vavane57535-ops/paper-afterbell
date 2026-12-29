// Toutes les valeurs de réglage de la cassette 01, séparées des comportements. Distances en mètres, durées en secondes.
const NORMAL = {
  // Simon est blessé et épuisé : il marche lentement et court moins vite que le joueur (4 m/s)
  marche: 1.15, dedans: 1.0, poursuite: 2.55, cone: 95, vueClair: 12, vueNoir: 4, vueLampe: 15,
  // il ne « repère » pas d'un coup : une jauge monte tant qu'il voit, redescend sinon
  repitBruit: 9, repereProche: .8, repereLoin: 2.1, oubli: 1.4, hesite: 1.7, perdu: 5.5, contact: .72,
  bruit: { accroupi: 2, marche: 3.4, course: 7, claque: 11, porte: 4, objet: 4.5, tele: 6, disjoncteur: 8, verrou: 3, vitre: 13 },
  arretFenetre: 6.5, arretPorte: 5.5, essaiVolet: 3.6, voletMaintien: 6, fouille: 75, avancePhoto: 7,
  retour: 240, appelGagne: 30, signal1: 52, signal2: 22, avertis: 1, // tours sans aucune entrée possible
  sonneries: 6, attenteAppel: 16, attenteCoups: 24, leverPhoto: 3.2, captureFige: 1.7, silence: 8,
};
const HISTOIRE = { ...NORMAL, repitBruit: 20, marche: 1.0, dedans: .85, poursuite: 2.0, vueClair: 9, vueNoir: 2.8, repereProche: 1.7, repereLoin: 4.2, oubli: .8, hesite: 3.2, perdu: 3.5, contact: .6, essaiVolet: 5.6, voletMaintien: 5, arretPorte: 8, fouille: 50, retour: 200, attenteAppel: 24, attenteCoups: 34, leverPhoto: 6.5, sonneries: 8, bruit: { ...NORMAL.bruit, marche: 2.4, course: 5, claque: 9 } };
export const valeurs = mode => mode === 'histoire' ? HISTOIRE : NORMAL;
