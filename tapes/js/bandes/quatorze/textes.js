// Tous les textes de la cassette 06. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. On joue Lysia, le 16 août. Treize amis, et la petite.
const L = { v: 'lysia', q: 'Lysia', canal: 'moi' }, B = { v: 'belier', q: 'Bélier Noir' }, E = { v: 'eleves', q: 'Élève' }, S = { v: 'simon_avant', q: 'Simon' }, F = { v: 'frigy', q: 'Frigy' }, U = { v: 'usayuko', q: 'Usayuko' }, K = { v: 'elly', q: 'Elly' }, H = { v: 'ashura', q: 'Ashura' }, D = { v: 'daniel', q: 'Daniel' }, Q = { v: 'sourire', q: 'Les trois' };
export const REPLIQUES = {
  // ── le laboratoire : l'encre
  S01: { ...S, t: 'Ça monte ! Montez sur les tables !', si: 'dans le laboratoire, l’encre noire monte' }, EL01: { ...K, t: 'La porte ne répond plus.' }, L30: { ...L, t: 'Personne ne se lâche.' }, U01: { ...U, t: 'On va se noyer là-dedans.' },
  F01: { ...F, t: 'Elle… elle s’en va ?', si: 'l’encre s’enfuit d’un coup' }, U02: { ...U, t: 'Le corps, dans le mur. Il n’y est plus.' }, L31: { ...L, t: 'Il y a quelqu’un avec nous.' }, S02: { ...S, t: 'Une petite fille ? Ici ?' }, L32: { ...L, t: 'Elle est glacée. Et elle chante.' },
  EL02: { ...K, t: 'LE PLAFOND ! SORTEZ !', si: 'le laboratoire s’écroule' }, L33: { ...L, t: 'Suivez la petite ! Elle connaît le chemin !' }, F02: { ...F, t: 'Lysia ! Ma jambe !', si: 'Frigy est coincée sous une poutre' }, F021: { ...F, t: 'Me laisse pas ! Soulève !' }, F03: { ...F, t: 'C’est bon… Cours !' }, L34: { ...L, t: 'Passe devant !' }, L35: { ...L, t: 'L’échelle ! Montez !', si: 'au bout du bunker' },
  // ── dehors : encerclés
  L36: { ...L, t: 'Aiden… Fen… Werewolf…', si: 'dehors, dans la neige : ils sont encerclés' }, Q01: { ...Q, t: 'Vous pensiez que le laboratoire serait notre lieu de rencontre ?!', si: 'tous les trois d’une seule voix' }, Q02: { ...Q, t: 'NOOOON !!!' }, Q03: { ...Q, t: 'J’ai décidé de m’inscrire à votre petite école.' }, Q04: { ...Q, t: 'Alice ne sera que la dernière pièce du puzzle !' }, Q05: { ...Q, t: 'B O N N E   C H A N C E.' },
  L38: { ...L, t: 'Une lumière… entre les arbres.', si: 'une lumière jaune approche, puis s’éteint' },
  B01: { ...B, t: 'Fuyez cet endroit. Retournez IMMÉDIATEMENT à l’école.', si: 'il vient d’atterrir sur la tête de Werewolf' }, B02: { ...B, t: 'Je me chargerai de les retenir.' }, B03: { ...B, t: 'Aucune discussion ne sera tolérée.' }, B04: { ...B, t: 'Et que personne ne se retourne.', si: 'pour la première fois, il sourit' },
  L39: { ...L, t: 'Ne perdons pas une minute ! Il faut les aider là-bas !' }, EL03: { ...K, t: 'J’ai une corde. Tout le monde la tient.' }, L03: { ...L, t: 'Je passe devant. Regardez mon dos.' },
  E01: { ...E, t: 'Lysia, on voit rien.', si: 'la marche commence' }, L04: { ...L, t: 'Je tire sur la corde, ils répondent un par un.', si: 'premier comptage' },
  // ── pendant la marche
  B07: { ...B, t: 'Un.', si: 'loin derrière : il en tient un' }, B08: { ...B, t: 'Deux.', si: 'il en tient deux' }, B09: { ...B, t: 'Lysia. Il en manque un. BAISSEZ-VOUS.', si: 'le troisième lui a échappé' },
  L05: { ...L, t: 'Tous accroupis. On ne bouge plus.' }, L06: { ...L, t: 'C’est bon. Doucement.', si: 'il est parti' },
  F04: { ...L, canal: 'direct', q: '???', t: 'Lysia. Derrière toi.', si: 'sa propre voix, dans son dos' }, F05: { ...E, t: 'Lysia ? J’ai lâché la corde. Regarde-moi.', si: 'une voix juste derrière ; ce n’est pas un élève' },
  L07: { ...L, t: 'Non. On regarde devant.', si: 'elle ne se retourne pas' },
  L08: { ...L, t: 'La corde est plus légère.', si: 'elle s’est retournée : il en manque un' }, L09: { ...L, t: 'Je me suis retournée. C’est ma faute.' }, L10: { ...L, t: 'Il en manque un. Reculez. Sans regarder.', si: 'un élève est resté en arrière' }, E02: { ...E, t: 'Je suis là ! Je suis là…', si: 'on a reculé jusqu’à lui' },
  E03: { ...E, t: 'On s’arrête pourquoi ?', si: 'on reste trop longtemps sur place' },
  // ── sous la lanterne
  L11: { ...L, t: 'Ici, il y a de la lumière. Je peux vous regarder.', si: 'première lanterne' }, L12: { ...L, t: 'Comptez-vous.' }, L13: { ...L, t: 'Treize, et la petite. Quatorze.' },
  E04: { ...E, t: 'Lysia… quelqu’un me tient la main, derrière.', si: 'le dernier de la corde' }, L14: { ...L, t: 'Tu es le dernier.' }, E05: { ...E, t: 'Je sais.' }, L15: { ...L, t: 'On repart. Tout de suite.' },
  // ── la clairière : quinze
  L16: { ...L, t: 'Comptez-vous encore.', si: 'dans la clairière' }, L17: { ...L, t: 'Quinze.' }, L18: { ...L, t: 'Il y en a un de trop.' },
  PA1: { ...S, t: 'C’est moi, t’inquiète.', si: 'on parle à Simon' }, PA2: { ...F, t: 'Ma jambe me fait mal. On rentre ?', si: 'on parle à Frigy' }, PA3: { ...U, t: 'Dépêche-toi. J’aime pas cet endroit.', si: 'on parle à Usayuko' }, PA4: { ...K, t: 'Cherche celui qui n’a pas froid.', si: 'on parle à Elly' }, PA5: { ...H, t: 'Pas moi.', si: 'on parle à Ashura' }, PA6: { ...D, t: 'J’ai rien compris. On est combien ?', si: 'on parle à Daniel' },
  P01: { ...E, t: 'J’ai froid, Lysia.', si: 'un élève répond' }, P02: { ...E, t: 'On rentre quand ?' }, P03: { ...E, t: 'C’est moi ! Tu me reconnais, non ?' }, P04: { ...E, t: 'Me laisse pas là.' }, P05: { ...E, t: 'J’ai rien fait, moi.' }, P06: { ...E, t: 'Je veux rentrer.' },
  L19: { ...L, t: 'Comment tu t’appelles ?', si: 'elle parle à quelqu’un' }, X01: { ...E, t: 'Comment tu t’appelles ?', si: 'celui de trop répète' },
  L20: { ...L, t: 'Toi, tu restes ici.', si: 'elle a trouvé le bon' }, E06: { ...E, t: 'Lysia ? Non ! C’est moi ! LYSIA !', si: 'elle s’est trompée' }, L21: { ...L, t: 'On y va. Ne l’écoutez pas.' },
  // ── la course
  B10: { ...B, t: 'Lysia… je n’en tiens plus aucun.', si: 'très loin, essoufflé' }, B11: { ...B, t: 'COUREZ.' }, E07: { ...E, t: 'Aïe ! Lysia, attends !', si: 'quelqu’un tombe derrière elle' }, L22: { ...L, t: 'Prends ma main ! Vite !' }, E08: { ...E, t: 'C’est bon, je l’ai !' }, L23: { ...L, t: 'La corde… je l’ai perdu.', si: 'elle ne s’est pas arrêtée' },
  // ── la grille
  L24: { ...L, t: 'Rentrez ! Un par un !', si: 'à la grille de l’école' }, L25: { ...L, t: 'Il en manque un.' }, L26: { ...L, t: 'Hé ! Viens ! Ne te retourne pas !' }, E09: { ...E, t: 'Lysia… ils sont trois.', si: 'il s’est retourné' }, L27: { ...L, t: 'Il les a regardés.' },
  L28: { ...L, t: 'Quatorze. Tout le monde est là.', si: 'à la grille, avec celui de trop' }, L29: { ...L, t: 'Attends. J’en ai laissé un là-bas.' }, X02: { ...E, t: 'Tout le monde est là.', si: 'il répète' },
};
export const OBJECTIFS = { encre: 'Attends. Ne panique pas', fuis: 'Cours ! Suis la lumière bleue', baisse: 'Accroupis-toi et passe dessous', poutre: 'Soulève la poutre, sauve Frigy', compte: 'Compte-les', marche: 'Suis le chemin. Ne te retourne pas', corde: 'Compte-les : tire sur la corde', bas: 'Accroupis-toi et ne bouge plus !', recule: 'Recule jusqu’à lui, sans te retourner', trop: 'Trouve celui qui est de trop', cours: 'Cours ! Ne te retourne pas !', main: 'Tends la main derrière toi !', grille: 'Fais-les entrer', ferme: 'Ferme la grille !', libere: 'Dégage-toi !' };
export const PISTES = { fuis: 'La lueur bleue connaît la sortie. Ne t’arrête pas.', baisse: 'Passe sous la poutre, accroupi.', poutre: 'Reste devant la poutre et maintiens la touche.', marche: 'Le chemin va tout droit vers l’école. Regarde toujours devant toi.', recule: 'Marche en arrière, sans tourner la tête.', trop: 'Ils tremblent tous. Tous sauf un. Et la petite a peur de lui.' };
export const LETTRES = {};
export const INDICES = { petite: 'Une petite fille glacée. Elle connaît la sortie et elle chante.', regle: 'Le Sourire prend ceux qui le regardent.', corde: 'Je tire sur la corde, ils répondent un par un.', quinze: 'Dans la clairière, ils étaient quinze.', belier: 'Le Bélier Noir retient les trois, seul. Il a souri.', grille: 'Quelqu’un s’est retourné. Le Sourire l’a pris.' };
export const CARTONS = [['16 août.', 'Un laboratoire, sous la forêt enneigée.'], ['Tu es Lysia.', 'Vous êtes treize, enfermés. L’encre monte.']];
export const CARTONS_FIN = {
  treize: [['Treize sont rentrés.', 'Le quatorzième tape à la grille, la nuit. On n’ouvre pas.'], ['Il s’était retourné. Le Sourire l’a pris.', 'Il connaît l’école par cœur.'], ['À l’entrée de la forêt, on a retrouvé', 'un chapeau et un bout de corne.']],
  quinze: [['On a refait l’appel au matin. Quatorze.', 'Personne n’a reconnu le dernier.'], ['Il répète tout ce qu’on dit.', 'Et la nuit, il ouvre la grille.'], ['À l’entrée de la forêt, on a retrouvé', 'un chapeau et un bout de corne.']],
};
export const AIDES = { ecroule: 'Ne t’arrête pas. Suis la lueur bleue, et baisse-toi sous les poutres.', pris: 'Quand il passe devant, accroupis-toi et ne bouge plus.', perdus: 'Ne te retourne pas, même si on t’appelle. Et ne reste pas sur place.', rattrape: 'Arrête-toi juste le temps de prendre sa main, puis cours.' };
export let NOTE_AGETHA = 'Normalement, personne ne se retourne. Ils rentrent tous, et la petite avec eux. — A.';
export const FINS = { treize: 'Treize', quinze: 'Quinze' };
