// Toutes les valeurs d'ALICE (manches, vitesses, sens, colère, pics, mises à mort). Celles du joueur sont dans valeurs.js. Mètres, secondes, degrés.
// Un tableau de trois valeurs donne les paliers de colère 0, 1 et 2. Un chiffre n'existe qu'ici.
const NORMAL = {
  mode: 'normal',
  // ── le cycle d'une manche
  rentre: 10, part: 2, compte: [20, 14, 8], compteMin: 8, cherche: [55, 65, 75], salles: [2, 3, 3], auPlusTot: [8, 6, 3], // auPlusTot : secondes après « vingt » avant d'entrer dans la zone du joueur
  compteCollier: 14, reprise: { nombre: 8, part: .4, min: 6 }, // après une mort : compte repris au nombre 8 (palier 0) ou à 40 %, jamais moins de « min » secondes
  refuge: 20, coulisses: 15, // rester plus longtemps à l'infirmerie (après la viande) ou aux coulisses la fait venir
  // ── vitesses
  v: { ronde: 1.7, voir: 2.2, fouille: .8, chasse: 3.75, coupe: 4.3, perdu: 1.9, perduPuis: .9, vol: 4.5, volMax: 13, rentreMin: 1.6, viande: 1, retenue: .1 }, // vol : tant qu'on ne la voit pas ; volMax : au ras du plafond quand elle est en retard et hors de vue
  // ── sens
  vue: { cone: 100, portee: 16, sansOmbre: .5, pres: .35, loin: .95, contact: 1.3, contactT: .5, oubli: 1.4 }, // pres, loin : temps pour repérer, à bout portant et à portée ; sansOmbre : part de la portée quand le joueur n'a plus d'ombre
  ecoute: 1.2, regarde: 3, repere: .6, perd: 2.2, memoire: 10, memoire0: 10, // memoire : âge d'un bruit qui justifie encore une fouille
  // ── coups de griffe
  griffe: { a: 1.7, porte: 2.05, elan: .45, apres: .6, recul: 1.2 }, passage: 2.5, // passage : distance où elle griffe en rentrant
  // ── portes
  porte: { ouvre: .22, claque: [.9, .9, .5], calee: [4, 4, 2], caleeT: [4.5, 4.5, 2.2], vraie: .4 },
  // ── tourner en rond
  rond: { cours: 35, ecart: 14, seuil: 25, arret: 1.2, coupe: 3, repos: 6 },
  // ── fouille, prix de la cachette
  voisins: [.9, 1.6, .5], oeil: [2.4, 3.2], souffleDelai: 1.1, souffleDelai1: 2.0, poignee: { delai: .8, delai1: 1.1, tenir: 1.6 }, sangR: 2, sangT: 60,
  gratte: { apres: 20, duree: 8, bruit: 3 },
  distrait: 2.5,
  // ── flash
  aveugle: [2.2, 1.6, 1.1, .7], aveugleR: 2.2, aveugleElan: .45, aveugleV: .6,
  // ── colère, de 0 à 100
  colere: { flash: [30, 35, 40], flashs: 3, flashsT: 120, echappe: 10, echappeT: 4, refuge: 8, claque: 6, rond: 15, compte: 10, trouve: -12, viande: -25, temps: 4, plancher: 15, plancherMax: 60, apresVraie: 50, mort: 60 }, paliers: [30, 65, 100], change: .8,
  // ── vraie forme
  vraie: { v: 5.8, elan: 3.5, souffle: 1, vSouffle: 1, colere: 30, transfo: 3, petite: 1.6, grande: .7, cassee: .5, angle: .6, prise: 1.35, mur: 4, attend: 6, portee: 24, oubli: 3 },
  // ── étape 10
  retenue: { duree: 30, flash: 8, coup: 2.5, elan: .65, portee: 1.9, recul: 1 },
  // ── pics
  pics: { manche: 2, droit: 4, avert: .9, avertPorte: 1.8, min: 2.8, r: .5, vit: 20, repos: 6, max: 3, passage: 1.1, porte: 1, allie: 1, haut: 2.2 },
};
const HISTOIRE = {
  ...NORMAL, mode: 'histoire', rentre: 13, compte: [26, 19, 13], compteMin: 13, cherche: [45, 50, 55], salles: [2, 2, 3], auPlusTot: [14, 11, 8], compteCollier: 18, reprise: { ...NORMAL.reprise, min: 8 },
  v: { ...NORMAL.v, ronde: 1.5, voir: 1.8, chasse: 3.35 }, vue: { ...NORMAL.vue, cone: 85, portee: 12, sansOmbre: .4, pres: .6, loin: 1.5, contactT: .9 }, repere: .9, perd: 1.4,
  griffe: { ...NORMAL.griffe, elan: .65 }, poignee: { delai: 1.3, delai1: 1.6, tenir: 1.6 }, aveugle: [3, 2.4, 1.8, 1.2], souffleDelai: 1.6, souffleDelai1: 2.6,
  colere: { ...NORMAL.colere, flash: [20, 25, 30], flashsT: 90, echappe: 6, refuge: 5, claque: 4, rond: 8, plancher: 10 }, vraie: { ...NORMAL.vraie, v: 5.2, colere: 18 }, pics: { ...NORMAL.pics, avert: 1.3 },
};
export const cadences = mode => mode === 'histoire' ? HISTOIRE : NORMAL;

// ── les salles qu'elle annonce : réplique, texte de secours, pièces concernées
export const ANNONCES = [
  { id: 'A40', t: 'Je commence par la cantine.', p: ['cantine'] }, { id: 'A41', t: 'Je commence par la bibliothèque.', p: ['biblio'] }, { id: 'A42', t: 'Je commence par les toilettes.', p: ['toilettes'] }, { id: 'A43', t: 'Je commence par la cuisine.', p: ['cuisine'] },
  { id: 'A44', t: 'Je commence par les salles de classe.', p: ['classe', 'maths'] }, { id: 'A45', t: 'Je commence par le hall.', p: ['hall', 'info', 'direction', 'infirmerie'] }, { id: 'A46', t: 'Je commence par la musique.', p: ['musique'] },
  { id: 'A47', t: 'Je commence par la réserve.', p: ['reserve'] }, { id: 'A48', t: 'Je commence par les coulisses.', p: ['coulisses'] }, { id: 'A49', t: 'Je commence par chez moi.', p: ['alice', 'couloir_alice'] },
];
export const NOMBRES = ['', 'Un', 'Deux', 'Trois', 'Quatre', 'Cinq', 'Six', 'Sept', 'Huit', 'Neuf', 'Dix', 'Onze', 'Douze', 'Treize', 'Quatorze', 'Quinze', 'Seize', 'Dix-sept', 'Dix-huit', 'Dix-neuf', 'Vingt'];
