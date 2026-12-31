// Tous les réglages de la cassette 01, séparés des comportements. Distances en mètres, durées en secondes.
const NORMAL = {
  // allures de Simon. Le joueur marche à 2,1 et court à 4,0, sans fatigue. On évite 1,6 à 2,5 : sans caractère.
  ronde: .95, alerte: 1.35, course: 3.05, courseDehors: 3.4, escalier: .68, dedans: .95, marche: 1.05, presse: 1.35, premiere: 2.7,
  // vue : un cône, une portée qui dépend de la lumière, une jauge qui monte tant qu'il voit
  cone: 110, vueClair: 13, vueNoir: 4.6, vueLampe: 15, coin: 3.2, repereProche: .45, repereLoin: 1.5, oubli: 1.6,
  // portée des bruits du joueur ; un étage divise par deux
  bruit: { accroupi: 1.4, marche: 4, course: 8.5, claque: 12, porte: 4, verrou: 3, objet: 5, chute: 11, source: 9, disjoncteur: 14, telephone: 4, voix: 4, pince: 15, tiroir: 8, bache: 8 },
  fige: .72, portee: 1.55, armes: 1.38, poursuiteMax: 34, perdu: 1.2, cherche: 21, porteFermee: 1.6, coupsPorte: 3, plante: 2.4, rate: 1.35,
  // cachettes : risque qu'il vienne voir celle où l'on est, selon le nombre de fois où on l'a prise
  fouille: [.22, .40, .80], souffle: 9, tolere: .8, attend: [3, 4.2],
  // directeur : pression de 0 à 100
  menaceMax: 80, menaceMin: 25, absence: [38, 62], vide: 45, laisse: 13,
  vies: 2, guerit: 55, repit: 24, sauf: 8,
  // tourner autour d'un meuble. tour : angle parcouru autour du même meuble (radians) ; duree : ou bien ce temps à jouer au chat et à la souris ; pres : à quelle distance du meuble cela compte ; repos : répit entre deux réponses.
  // annonce : hache levée avant de casser ; glisse, lance, reprend : vitesse des gestes (1 = normale) ; vol : vitesse de la hache ; rayon : à quelle distance de son trajet elle blesse ; appui : vitesse pendant qu'il s'appuie sur le meuble, avant de partir ; poing : portée du bras de métal ; entrePoings : temps entre deux coups de poing, pour qu'il aille reprendre sa hache ; sansArme : allure sans hache ; apres… : temps perdu ensuite.
  // la colère, de 0 à 1. Ce qui la fait monter : feinte, rate (coup dans le vide, charge ratée), tour (boucle refermée, quelle que soit sa taille), porte (claquée au nez), sortie (de cachette en courant), et par seconde : poursuite, course ; oubli : ce qu'il en perd par seconde quand on l'a semé.
  // tours : nombre de tours d'une grande boucle avant qu'il change de méthode ; repos : répit entre deux réponses ; seuil : colère qui permet la charge ; ligne : ou bien ce temps de course d'affilée ; etage : temps passé à un autre étage avant qu'il traverse ; surprise : colère qui lui fait traverser un plancher quand il cherche ; attend, surgit : embuscade.
  // charge : annonce, vite (m/s, contre 4 pour la joueuse), virage (rad/s), fixe (distance où il ne corrige plus), de, a (distances de départ), touche, depasse (mètres après l'avoir manquée), duree, sonne ; prise : temps pour se libérer, appuis, maintien, avance ; sauf : répit après une reprise ; foulee : ce qu'il gagne en vitesse, au plus, quand elle court sans s'arrêter ; memoire : temps pendant lequel il s'interdit la réponse qu'il vient de faire.
  colere: { feinte: .20, rate: .15, tour: .30, porte: .20, sortie: .15, poursuite: .012, course: .016, oubli: .012, tours: 1.4, repos: 4.5, seuil: .42, ligne: 5, etage: 1.1, entreTrous: 20, surprise: .30, attend: 5, surgit: .34, entreCharges: 13, annonce: .74, vite: 6.4, virage: .62, fixe: 3.2, large: .48, de: 2.8, pres: 1, a: 11, touche: .80, depasse: 3.2, duree: 2.2, sonne: 1.5, entrePrises: 40, sauf: 20, foulee: .20, memoire: 14, prise: 3.5, appuis: 12, maintien: 2.3, avance: 2.5, visage: .36, leve: .24, main: 1.12 },
  cercle: { tour: 5.2, duree: 4.2, pres: 1.3, repos: 3.4, annonce: .55, apresCasse: .9, glisse: 1, appui: .80, apresGlisse: .75, lance: 1.1, vol: 10, rayon: .36, poing: .92, entrePoings: 3, sansArme: .92, reprend: 1 },
};
const HISTOIRE = {
  ...NORMAL, mode: 'histoire', ronde: .85, alerte: 1.25, coin: 2.4, course: 2.75, courseDehors: 3.0, premiere: 2.6, cone: 95, vueClair: 10, vueNoir: 3.4, repereProche: .9, repereLoin: 2.6, oubli: .9, fige: 1.2, portee: 1.4, poursuiteMax: 22, cherche: 14, fouille: [.10, .22, .50], souffle: 13, tolere: 1.8,
  bruit: { ...NORMAL.bruit, marche: 2.6, course: 6, claque: 9, chute: 8, pince: 11, tiroir: 5 }, menaceMax: 65, absence: [55, 80], vies: 3, guerit: 35, repit: 34, sauf: 11,
  colere: { ...NORMAL.colere, feinte: .13, rate: .10, tour: .22, porte: .12, sortie: .08, poursuite: .008, course: .010, oubli: .018, tours: 1.8, repos: 8, seuil: .55, ligne: 8, etage: 2, entreTrous: 34, surprise: .5, surgit: .55, entreCharges: 20, annonce: 1.05, vite: 5.6, virage: .45, large: .40, touche: .72, sonne: 2, appuis: 7, maintien: 1.6, avance: 3.2, foulee: .10, memoire: 22 },
  cercle: { ...NORMAL.cercle, tour: 7, duree: 6, repos: 6, annonce: .75, apresCasse: 1.3, apresGlisse: 1.1, lance: .95, vol: 8.5, rayon: .30, poing: .85, sansArme: .85, reprend: .9 },
};
export const valeurs = mode => mode === 'histoire' ? HISTOIRE : NORMAL;
