// Tous les textes de la cassette 06. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. On joue Lysia. Les élèves n'ont pas de nom.
const L = { v: 'lysia', q: 'Lysia', canal: 'moi' }, B = { v: 'belier', q: 'Bélier Noir' }, E = { v: 'eleves', q: 'Élève' };
export const REPLIQUES = {
  // ── la lisière
  B01: { ...B, t: 'Mademoiselle Lysia. Ils sont quatorze. Comptez-les.', si: 'au fond de la forêt' },
  L01: { ...L, t: 'Quatorze. Et vous ?' }, B02: { ...B, t: 'Il y en a trois qui vous suivent. Je vais les retenir.' },
  B03: { ...B, t: 'Le chemin mène à l’école. Vous marchez devant. Ils tiennent la corde.' },
  B04: { ...B, t: 'Et personne ne se retourne. Personne.' }, L02: { ...L, t: 'Pourquoi ?' }, B05: { ...B, t: 'Ce qui nous suit ne connaît pas encore la route.' }, B06: { ...B, t: 'Si on le regarde, il la connaît.' },
  E01: { ...E, t: 'Madame, il fait noir.', si: 'la marche commence' }, L03: { ...L, t: 'Tenez la corde. Regardez mon dos.' },
  L04: { ...L, t: 'Je tire sur la corde, ils répondent un par un.', si: 'premier comptage' },
  // ── pendant la marche
  B07: { ...B, t: 'Un.', si: 'loin derrière : il en tient un' }, B08: { ...B, t: 'Deux.', si: 'il en tient deux' }, B09: { ...B, t: 'Lysia. Il en manque un. BAISSEZ-VOUS.', si: 'le troisième lui a échappé' },
  L05: { ...L, t: 'Tous accroupis. On ne bouge plus.' }, L06: { ...L, t: 'C’est bon. Doucement.', si: 'il est parti' },
  F01: { ...E, t: 'Madame ? J’ai lâché la corde. Regardez-moi.', si: 'une voix juste derrière ; ce n’est pas un élève' }, F02: { ...L, canal: 'direct', q: '???', t: 'Lysia. Derrière toi.', si: 'sa propre voix, dans son dos' }, F03: { ...E, t: 'Madame, il est à côté de vous.', si: 'une voix tout près' },
  L07: { ...L, t: 'Non. On regarde devant.', si: 'elle ne se retourne pas' },
  L08: { ...L, t: 'La corde est plus légère.', si: 'elle s’est retournée : il en manque un' }, L09: { ...L, t: 'Je me suis retournée. C’est ma faute.' }, L10: { ...L, t: 'Il en manque un. Reculez. Sans regarder.', si: 'un élève est resté en arrière' }, E02: { ...E, t: 'Je suis là ! Je suis là…', si: 'on a reculé jusqu’à lui' },
  E03: { ...E, t: 'On s’arrête pourquoi ?', si: 'on reste trop longtemps sur place' },
  // ── sous la lanterne
  L11: { ...L, t: 'Ici, il y a de la lumière. Je peux vous regarder.', si: 'première lanterne' }, L12: { ...L, t: 'Comptez-vous.' }, L13: { ...L, t: 'Quatorze. Parfait.' },
  E04: { ...E, t: 'Madame… quelqu’un me tient la main, derrière.', si: 'le dernier de la corde' }, L14: { ...L, t: 'Tu es le dernier.' }, E05: { ...E, t: 'Je sais.' }, L15: { ...L, t: 'On repart. Tout de suite.' },
  // ── la clairière : quinze
  L16: { ...L, t: 'Comptez-vous encore.', si: 'dans la clairière' }, L17: { ...L, t: 'Quinze.' }, L18: { ...L, t: 'Il y en a un de trop.' },
  P01: { ...E, t: 'J’ai froid, madame.', si: 'un élève répond' }, P02: { ...E, t: 'On rentre quand ?' }, P03: { ...E, t: 'C’est moi, madame !' }, P04: { ...E, t: 'Me laissez pas là.' }, P05: { ...E, t: 'J’ai rien fait, moi.' }, P06: { ...E, t: 'Je veux rentrer.' },
  L19: { ...L, t: 'Comment tu t’appelles ?', si: 'elle parle à un élève' }, X01: { ...E, t: 'Comment tu t’appelles ?', si: 'celui de trop répète' },
  L20: { ...L, t: 'Toi, tu restes ici.', si: 'elle a trouvé le bon' }, E06: { ...E, t: 'Madame ? Non ! C’est moi ! MADAME !', si: 'elle s’est trompée' }, L21: { ...L, t: 'On y va. Ne l’écoutez pas.' },
  // ── la course
  B10: { ...B, t: 'Lysia… je n’en tiens plus aucun.', si: 'très loin, essoufflé' }, B11: { ...B, t: 'COUREZ.' }, E07: { ...E, t: 'Aïe ! Madame, attendez !', si: 'un élève tombe derrière elle' }, L22: { ...L, t: 'Prends ma main ! Vite !' }, E08: { ...E, t: 'C’est bon, je l’ai !' }, L23: { ...L, t: 'La corde… je l’ai perdu.', si: 'elle ne s’est pas arrêtée' },
  // ── la grille
  L24: { ...L, t: 'Rentrez ! Un par un !', si: 'à la grille de l’école' }, L25: { ...L, t: 'Il en manque un.' }, L26: { ...L, t: 'Hé ! Viens ! Ne te retourne pas !' }, E09: { ...E, t: 'Madame… ils sont trois.', si: 'il s’est retourné' }, L27: { ...L, t: 'Ils ont vu la route.' },
  L28: { ...L, t: 'Quatorze. Tout le monde est là.', si: 'à la grille, avec celui de trop' }, L29: { ...L, t: 'Attends. J’en ai laissé un là-bas.' }, X02: { ...E, t: 'Tout le monde est là.', si: 'il répète' },
};
export const OBJECTIFS = { compte: 'Compte les élèves', marche: 'Suis le chemin. Ne te retourne pas', corde: 'Compte-les : tire sur la corde', bas: 'Accroupis-toi et ne bouge plus !', recule: 'Recule jusqu’à lui, sans te retourner', trop: 'Trouve celui qui est de trop', cours: 'Cours ! Ne te retourne pas !', main: 'Tends la main derrière toi !', grille: 'Fais-les entrer', ferme: 'Ferme la grille !', libere: 'Dégage-toi !' };
export const PISTES = { marche: 'Le chemin va tout droit vers l’école. Regarde toujours devant toi.', recule: 'Marche en arrière, sans tourner la tête.', trop: 'Ils tremblent tous. Tous sauf un. Parle-leur.' };
export const LETTRES = {};
export const INDICES = { regle: 'Si on regarde ce qui nous suit, il apprend la route.', corde: 'Je tire sur la corde, ils répondent un par un.', quinze: 'Dans la clairière, ils étaient quinze.', belier: 'Bélier Noir les retient. Il compte tout haut.', grille: 'Un élève s’est retourné. Ils ont vu la route.' };
export const CARTONS = [['16 août, 23 h 10.', 'La forêt derrière Paper School.'], ['Tu es Lysia.', 'Ils sont quatorze. Ramène-les.']];
export const CARTONS_FIN = {
  treize: [['Treize élèves ont dormi à la bibliothèque.', 'Le quatorzième tape à la grille, la nuit. On n’ouvre pas.'], ['Bélier Noir n’est pas revenu.', 'On a retrouvé son chapeau et un bout de corne.'], ['Ceux qui suivaient connaissent la route, maintenant.']],
  quinze: [['On a refait l’appel au matin. Quatorze.', 'Personne n’a reconnu le dernier.'], ['Il répète tout ce qu’on dit.', 'Et la nuit, il ouvre la grille.'], ['Bélier Noir n’est pas revenu.', 'On a retrouvé son chapeau et un bout de corne.']],
};
export const AIDES = { pris: 'Quand il passe devant, accroupis-toi et ne bouge plus.', perdus: 'Ne te retourne pas, même si on t’appelle. Et ne reste pas sur place.', rattrape: 'Arrête-toi juste le temps de prendre sa main, puis cours.' };
export let NOTE_AGETHA = 'Normalement, personne ne se retourne. Bélier Noir rentre à l’aube, tout seul. — A.';
export const FINS = { treize: 'Treize', quinze: 'Quinze' };
