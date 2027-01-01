// Tous les textes de la cassette 05. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. On joue Simon. Aucune des deux Fen ne parle : elles frappent.
const S = { v: 'simon_avant', q: 'Simon', canal: 'moi' }, SH = { v: 'shoda', q: 'Shoda' }, U = { v: 'usayuko', q: 'Usayuko' }, L = { v: 'lysia', q: 'Lysia' }, EL = { v: 'eleves', q: 'Élève' }, AL = { v: 'alice', q: 'Alice' };
export const REPLIQUES = {
  // ── la grande entrée
  S01: { ...S, t: 'Fermez cette porte ! Elle est juste derrière !', si: 'il rentre en courant' },
  U01: { ...U, t: 'Qui ça, elle ?' }, S02: { ...S, t: 'Fen.' }, U02: { ...U, t: 'Mais Fen elle est DANS l’école, Simon. Depuis une heure.' },
  S03: { ...S, t: '…Alors y en a deux.' }, SH01: { ...SH, t: 'Bravo. C’est encore toi qui as ramené ça.' },
  S04: { ...S, t: 'La vraie, elle répond quand on lui parle. Deux coups, c’est oui.' },
  L01: { ...L, t: 'Il manque quatre élèves à l’appel. Ils se sont cachés.' },
  S05: { ...S, t: 'Vous, à la cantine. Moi je vais les chercher.' }, SH02: { ...SH, t: 'Tiens. Trois flashs. Tu vises les yeux et tu cours.' },
  // ── les élèves cachés
  E01: { ...EL, t: 'C’est toi, Simon ? C’est vraiment toi ?', si: 'premier élève trouvé' }, E02: { ...EL, t: 'Elle est passée trois fois. Elle riait pas.', si: 'deuxième' }, E03: { ...EL, t: 'J’ai cru que c’était la gentille. J’ai failli sortir.', si: 'troisième' }, E04: { ...EL, t: 'Le mur a changé de couleur quand elle l’a touché.', si: 'quatrième' },
  S06: { ...S, t: 'Viens. Reste derrière moi, et pas un bruit.' }, S07: { ...S, t: 'On y va. Si je m’arrête, tu t’arrêtes.' },
  E05: { ...EL, t: 'Elle est là !', si: 'la fausse Fen approche de l’élève' }, S08: { ...S, t: 'Il est retourné se cacher. Merde.', si: 'un élève s’est enfui' },
  U03: { ...U, t: 'Allez, rentre, rentre !', si: 'à la porte de la cantine' }, L02: { ...L, t: 'C’est bon, je l’ai. Il en reste d’autres.', si: 'à la cantine' },
  // ── « c'est toi ? »
  Q01: { ...S, t: 'Fen ? C’est toi ?', si: 'il demande à celle qu’il voit' }, Q02: { ...S, t: 'Si c’est toi, tape.' }, Q03: { ...S, t: 'Réponds-moi. C’est bien toi ?' },
  S09: { ...S, t: 'Deux coups. C’est elle.', si: 'deux coups' }, S10: { ...S, t: 'Trois ?', si: 'trois coups' }, S11: { ...S, t: 'Elle montre quelque chose.', si: 'la vraie montre un endroit' },
  S12: { ...S, t: 'De la peinture fraîche. Elle est passée là.', si: 'première tache de couleur' }, S13: { ...S, t: 'J’ai plus de flash.', si: 'plus de flash' },
  // ── l'appât
  L03: { ...L, t: 'Ils sont tous là. Simon, tu saignes.' }, SH03: { ...SH, t: 'Elle est devant la porte. Elle va la casser.' },
  S14: { ...S, t: 'Y a quelqu’un de plus fort qu’elle, ici. Au fond du couloir.' }, U04: { ...U, t: 'Alice ? T’es malade ?!' }, S15: { ...S, t: 'C’est pas la première fois. Comptez jusqu’à dix et fermez derrière moi.' },
  S16: { ...S, t: 'HÉ ! C’est pas la première fois qu’une proie t’échappe ?!', si: 'il l’attire' },
  // ── la porte d'Alice
  S17: { ...S, t: 'Alice ! J’ai un cadeau pour toi ! Ouvre !', si: 'il frappe' }, S18: { ...S, t: 'Alice, je rigole pas, OUVRE !', si: 'deuxième fois' }, S19: { ...S, t: 'S’il te plaît…', si: 'troisième fois' },
  A01: { ...AL, canal: 'direct', t: 'Non.', si: 'derrière la porte' }, A02: { ...AL, t: 'La dernière fois que j’ai ouvert, vous m’avez enfermée.' }, A03: { ...AL, t: 'Débrouille-toi, petit prince.' },
  S20: { ...S, t: 'Elles sont là toutes les deux.', si: 'deux Fen dans le couloir' }, S21: { ...S, t: 'Il me reste un flash. Un seul.' },
  S22: { ...S, t: 'FEN ! Le bal ! T’as cassé quoi, pour entrer ?', si: 'dernière question' },
  S23: { ...S, t: 'Un coup.', si: 'celle de gauche a répondu' }, S24: { ...S, t: 'Elle a montré le mur.', si: 'celle de droite a répondu' },
  S25: { ...S, t: 'Cours, Fen ! Sors de là !', si: 'il a visé la fausse' }, S26: { ...S, t: 'Non… non, c’était pas… FEN !', si: 'il a visé la vraie' },
};
export const OBJECTIFS = { eleves0: 'Trouve les élèves cachés et ramène-les à la cantine (0/4)', eleves1: 'Trouve les élèves cachés et ramène-les à la cantine (1/4)', eleves2: 'Trouve les élèves cachés et ramène-les à la cantine (2/4)', eleves3: 'Ramène le dernier élève à la cantine (3/4)', ramene: 'Ramène-le à la cantine, au bout du couloir nord', appat: 'Sors et attire-la', cours: 'Cours jusqu’à la porte d’Alice !', frappe: 'Frappe à la porte d’Alice', choisis: 'Aveugle la fausse', libere: 'Dégage-toi !' };
export const PISTES = { eleves0: 'Ils se cachent dans les armoires et sous les tables. Écoute aux portes.', eleves1: 'La vraie Fen peut te montrer où ils sont : demande-lui.', eleves2: 'La vraie Fen peut te montrer où ils sont : demande-lui.', eleves3: 'Il en reste un. Demande à Fen, la vraie.', ramene: 'La cantine est au nord-est : suis les flèches orange au mur.', cours: 'Tout droit dans le couloir nord, puis à droite au bout.' };
export const LETTRES = {
  appel: { titre: 'Feuille d’appel', l: ['Absents ce soir : 4', '', '— le petit de la 2, il se met', '   toujours dans l’armoire', '— celle qui joue du piano', '— le grand qui dit qu’il a pas peur', '— la nouvelle, près de la direction'] },
  lisia: { titre: 'Mot de Lysia', l: ['Fen ne parle pas, mais elle répond.', '', '1 coup = non', '2 coups = oui', '', 'Elle est gentille. Ne courez pas', 'autour d’elle, elle déteste ça.'] },
};
export const INDICES = { appel: 'Quatre élèves manquent : l’armoire de la classe 2, la salle de musique, la salle de maths, la direction.', lisia: 'Fen répond en frappant : un coup, non ; deux coups, oui.', couleur: 'La fausse laisse de la couleur partout où elle passe.', montre: 'La vraie Fen m’a montré où se cachait un élève.', porte: 'Alice n’a pas ouvert.' };
export const CARTONS = [['9 février, 19 h 30.', 'Paper School, couloir principal.'], ['Tu es Simon.', 'Celle qui te suit n’est pas Fen.']];
export const CARTONS_FIN = {
  vraie: [['Fen est partie par la fenêtre, vers la forêt.', 'Elle n’est plus jamais revenue à l’école.'], ['L’autre est restée.', 'Le lendemain, tous les couloirs étaient de toutes les couleurs.'], ['Les élèves ont appris à ne plus sortir', 'après dix-neuf heures trente.']],
  fausse: [['Fen ne voyait plus rien. Elle a frappé deux coups.', 'Personne n’a répondu.'], ['On l’a traînée jusqu’à la forêt. Elle y est toujours.'], ['L’autre est restée.', 'Les élèves ont appris à ne plus sortir après dix-neuf heures trente.']],
};
export const AIDES = { pris: 'Accroupi, elle t’entend moins. Un flash en pleine face l’arrête cinq secondes.', cachette: 'Elle t’a vu entrer. Cache-toi quand elle ne regarde pas.', trompe: 'Trois coups : ce n’est pas Fen. Recule tout de suite.', porte: 'Elle est plus rapide que toi. Ferme les portes derrière toi et garde un flash.' };
export let NOTE_AGETHA = 'Normalement, Alice ouvre. Elle entend l’autre Fen, et elle la met dehors. — A.';
export const FINS = { vraie: 'Tu as reconnu Fen', fausse: 'Deux coups' };
