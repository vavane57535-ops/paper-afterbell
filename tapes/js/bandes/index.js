// Fiches des quinze cassettes. Ajouter un épisode = compléter sa fiche et donner sa scène ; le lecteur n'a rien à savoir de plus.
// Chaque cassette part d'un moment du RP et n'en change qu'une chose (« change »). Une cassette sans « scene » est en restauration.
const r = (n, titre, change, epoque, lieu, duree, themes) => ({ n, titre, change, epoque, lieu, duree, themes, statut: 'restauration', jaquette: `res/jaquettes/${String(n).padStart(2, '0')}.webp`, fins: [] });
// une cassette jouable : sa scène, ses indices et sa note, chargés seulement quand on la met dans le lecteur
const joue = (scene, classe, textes) => ({ statut: 'jouable', scene: async () => ({ Scene: (await scene())[classe] }), indices: async () => (await textes()).INDICES, note: async () => (await textes()).NOTE_AGETHA });
export const BANDES = [
  { ...r(1, 'DANIEL N’EST PAS LÀ', 'Daniel est parti ce soir-là.', '18 août', 'Maison de Daniel', '20 à 25 min', 'Homme armé, poursuite, coups, obscurité, sursauts'), statut: 'jouable', scene: async () => ({ Scene: (await import('./maison/index.js')).Maison }), indices: async () => (await import('./maison/textes.js')).INDICES, note: async () => (await import('./maison/textes.js')).NOTE_AGETHA, fins: [['matin', 'Au lever du jour'], ['jours', 'Trois jours de plus']] },
  { ...r(2, 'LA DERNIÈRE DANSE', 'Une chaîne n’était pas à sa place.', 'Halloween', 'Bal de l’école', '15 à 20 min', 'Sang, démembrement d’un adulte, poursuite, élèves blessés'), statut: 'jouable', scene: async () => ({ Scene: (await import('./bal/index.js')).Bal }), indices: async () => (await import('./bal/textes.js')).INDICES, note: async () => (await import('./bal/textes.js')).NOTE_AGETHA, fins: [['ecole', 'Plus personne'], ['porte', 'Devant la porte']] },
  { ...r(3, 'LES TRACES DU RETOUR', 'Un mot s’est envolé.', 'L’hiver', 'Séjour au ski', '20 à 25 min', 'Traque, tirs, froid, deuil'), statut: 'jouable', scene: async () => ({ Scene: (await import('./ski/index.js')).Ski }), indices: async () => (await import('./ski/textes.js')).INDICES, note: async () => (await import('./ski/textes.js')).NOTE_AGETHA, fins: [['traces', 'Elle a suivi tes traces'], ['hiver', 'Personne n’est venu']] },
  { ...r(4, 'QUI EST SHAWN ?', 'Quelqu’un a obéi.', 'Début d’année', 'Laboratoire de Hyuto', '20 à 25 min', 'Perte d’identité, contrôle, piqûres, poursuite'), statut: 'jouable', scene: async () => ({ Scene: (await import('./labo/index.js')).Labo }), indices: async () => (await import('./labo/textes.js')).INDICES, note: async () => (await import('./labo/textes.js')).NOTE_AGETHA, fins: [['pere', 'La version de père'], ['deux', 'Deux noms'], ['copie', 'Dans la jambe gauche']] },
  { ...r(5, 'LAQUELLE DES DEUX ?', 'Une porte ne s’est pas ouverte.', '9 février', 'Paper School, la nuit', '15 à 20 min', 'Double, poursuite, lumières vives'), ...joue(() => import('./double/index.js'), 'Double', () => import('./double/textes.js')), fins: [['vraie', 'Tu as reconnu Fen'], ['fausse', 'Deux coups']] },
  { ...r(6, 'QUATORZE', 'Une élève s’est retournée.', '16 août', 'La forêt', '15 à 20 min', 'Disparitions, forêt la nuit, élèves en danger'), ...joue(() => import('./quatorze/index.js'), 'Quatorze', () => import('./quatorze/textes.js')), fins: [['treize', 'Treize'], ['quinze', 'Quinze']] },
  r(7, 'NE QUITTEZ PAS', 'Un téléphone a sonné.', 'Un matin', 'Paper School', '—', 'Évacuation, effondrement'),
  r(8, 'LA PORTE DE L’INTÉRIEUR', 'Une main a lâché une seconde.', 'Après Alice', 'Dimension d’Alice', '—', 'Enfermement, souvenirs'),
  r(9, 'LE DERNIER POUR CENT', 'Un cri a fait céder quelqu’un.', 'Maple', 'Dans Lysia', '—', 'Panne, solitude'),
  r(10, 'RESTE EN LIGNE', 'Personne n’a décroché.', 'Le printemps', 'Chez Lun', '—', 'Voix, confusion'),
  r(11, 'SERVICE DE NUIT', 'Un surveillant a fermé les yeux.', 'École reconstruite', 'Poste de garde', '—', 'Surveillance, lieux changeants'),
  r(12, 'LE FUSIBLE ROUGE', 'Le courant a sauté dix minutes trop tôt.', 'Lune de sang', 'L’infirmerie', '—', 'Siège, choix difficiles'),
  r(13, 'DOSSIER 99', 'Un nom n’est pas venu.', 'Date inconnue', 'Confinement', '—', 'Enfermement, secret'),
  r(14, 'TIR AMI', 'Un tir est parti trop tôt.', 'Date incertaine', 'Abysses', '—', 'Armes à feu, doute'),
  r(15, 'PISTE ZÉRO', 'Une seconde de retard.', 'La dernière seconde', 'Le ciel rouge', '—', 'Fin du monde'),
];
