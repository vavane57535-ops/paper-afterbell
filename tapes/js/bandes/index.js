// Fiches des quinze bandes. Ajouter un épisode = compléter sa fiche et donner sa scène ; le lecteur n'a rien à savoir de plus.
// Une bande sans « scene » est en restauration : elle ne dépend d'aucune ressource absente.
const r = (n, titre, type, epoque, lieu, duree, themes) => ({ n, titre, type, epoque, lieu, duree, themes, statut: 'restauration', jaquette: `res/jaquettes/${String(n).padStart(2, '0')}.webp`, fins: [] });
export const TYPES = { ARCHIVE: 'Reconstitution libre d’un événement établi.', VARIANTE: 'Situation originale, inspirée d’une relation ou d’un événement.', 'BANDE ALTÉRÉE': 'Perception incertaine, hypothèse ou souvenir déformé.' };
export const BANDES = [
  { ...r(1, 'IL CONNAÎT TON PRÉNOM', 'VARIANTE', 'Après la confrontation avec Simon', 'Ferme de Daniel', '15 à 20 min', 'Intrusion à domicile, homme armé, traces de sang, poursuite, obscurité'), statut: 'jouable', scene: async () => ({ Scene: (await import('./ferme/index.js')).Ferme }), indices: async () => (await import('./ferme/textes.js')).INDICES, fins: [['assiette', 'La deuxième assiette'], ['cote', 'De l’autre côté'], ['vide', 'Une place vide'], ['champ', 'Hors champ']] },
  r(2, 'LA DERNIÈRE DANSE', 'ARCHIVE', 'Octobre 2024', 'Bal d’Halloween', '12 à 16 min', 'Blessures, deuil, foule'),
  r(3, 'LES TRACES DU RETOUR', 'ARCHIVE', 'Hiver 2024–2025', 'Séjour au ski', '15 à 20 min', 'Traque, froid, deuil'),
  r(4, 'QUI EST SHAWN ?', 'BANDE ALTÉRÉE', 'Début 2025', 'Laboratoire de Hyuto', '15 à 18 min', 'Perte d’identité, contrôle, deuil'),
  r(5, 'LAQUELLE DES DEUX ?', 'VARIANTE', 'Février 2025', 'Passage vers le monde coloré', '10 à 14 min', 'Double, séparation'),
  r(6, 'QUATORZE', 'ARCHIVE', 'Printemps et été 2025', 'Disparitions du Sourire', '18 à 22 min', 'Disparitions, lieux clos'),
  r(7, 'NE QUITTEZ PAS', 'ARCHIVE', 'Fin 2025', 'Chute de la Paper School', '12 à 16 min', 'Évacuation, effondrement'),
  r(8, 'LA PORTE DE L’INTÉRIEUR', 'BANDE ALTÉRÉE', 'Après la défaite d’Alice', 'Dimension personnelle', '12 à 16 min', 'Enfermement, souvenirs'),
  r(9, 'LE DERNIER POUR CENT', 'BANDE ALTÉRÉE', 'Maple, 2026', 'Point de vue de Lysia', '10 à 14 min', 'Panne, solitude'),
  r(10, 'RESTE EN LIGNE', 'BANDE ALTÉRÉE', 'Printemps 2026', 'Lun', '12 à 16 min', 'Voix, confusion'),
  r(11, 'SERVICE DE NUIT', 'VARIANTE', 'École reconstruite', 'Poste de garde', '12 à 18 min', 'Surveillance, lieux changeants'),
  r(12, 'LE FUSIBLE ROUGE', 'VARIANTE', 'Nuit de Lune de sang', 'Un refuge', '10 à 15 min', 'Siège, choix difficiles'),
  r(13, 'DOSSIER 99', 'VARIANTE', 'Date inconnue', 'Confinement', '12 à 16 min', 'Enfermement, secret'),
  r(14, 'TIR AMI', 'BANDE ALTÉRÉE', 'Date incertaine', 'Abysses', '15 à 20 min', 'Armes à feu, doute, alliés'),
  r(15, 'PISTE ZÉRO', 'BANDE ALTÉRÉE', 'Maintenant', 'Local audiovisuel', '10 à 15 min', 'Mise en abyme'),
];
