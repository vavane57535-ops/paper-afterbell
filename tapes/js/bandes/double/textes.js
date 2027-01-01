// Tous les textes de la cassette 05. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. On joue Simon, le 9 février. Aucune des deux Fen ne parle. Silva et Shadox ne sont qu'entendus.
const S = { v: 'simon_avant', q: 'Simon', canal: 'moi' }, SH = { v: 'shoda', q: 'Shoda' }, SI = { v: 'silva', q: 'Silva' }, EL = { v: 'eleves', q: 'Élève' }, AL = { v: 'alice', q: 'Alice' };
export const REPLIQUES = {
  // ── il tombe du ciel
  S00: { ...S, t: 'Aïe… Pardon Shadox. Je t’ai écrasé.', si: 'il vient de tomber du ciel' }, S01: { ...S, t: 'Un monstre de 10 mètres se dirige vers l’école !' },
  E10: { ...EL, t: 'Un monstre ? Mais non… C’est Fen ! C’est notre copine !', si: 'un élève regarde la porte' }, S02: { ...S, t: 'C’est pas la nôtre. Celle-là vient du monde coloré.' },
  E11: { ...EL, t: 'ELLE CASSE LA PORTE !' }, S03: { ...S, t: 'LURATY ! LE CASIER !', si: 'le casier vole' }, SI01: { ...SI, t: 'Je l’ai ! Luraty, accroche-toi à moi !', si: 'le casier s’arrête en l’air' },
  S04: { ...S, t: 'Elle… elle rétrécit. Elle passe dans les couloirs.', si: 'elle devient petite' }, S05: { ...S, t: 'Tout ça c’est de ma faute…' }, SI02: { ...SI, t: 'Simon ! J’emmène Luraty à la cantine ! Ramène les autres !' },
  S11: { ...S, t: 'J’ai trois flashs. Ça va le faire. Ça va le faire.' },
  // ── les élèves cachés
  E01: { ...EL, t: 'C’est toi, Simon ? C’est vraiment toi ?', si: 'premier élève trouvé' }, E02: { ...EL, t: 'Elle est passée trois fois. Elle souriait.', si: 'deuxième' }, E03: { ...EL, t: 'J’ai cru que c’était la gentille. J’ai failli sortir.', si: 'troisième' }, E04: { ...EL, t: 'Le mur a changé de couleur quand elle l’a touché.', si: 'quatrième' },
  S06: { ...S, t: 'Viens. Reste derrière moi, et pas un bruit.' }, S07: { ...S, t: 'On y va. Si je m’arrête, tu t’arrêtes.' },
  E05: { ...EL, t: 'Elle est là !', si: 'l’autre Fen approche de l’élève' }, S08: { ...S, t: 'Il est retourné se cacher. Merde.', si: 'un élève s’est enfui' },
  E06: { ...EL, t: 'Fen ? C’est toi ?', si: 'un élève sort tout seul' }, S09: { ...S, t: 'NON ! Sors pas ! C’est pas elle !' }, E07: { ...EL, t: 'C’est… c’est pas Fen.', si: 'retenu à temps' }, S10: { ...S, t: 'Non… non. J’étais trop loin.', si: 'pas retenu' },
  SH04: { ...SH, t: 'Allez, rentre, rentre !', si: 'à la porte de la cantine' }, SI03: { ...SI, t: 'Je l’ai. Il en reste d’autres, Simon.', si: 'à la cantine' },
  S12: { ...S, t: 'De la couleur toute fraîche. Elle est passée là.', si: 'première tache de couleur' }, S13: { ...S, t: 'J’ai plus de flash.', si: 'plus de flash' },
  // ── l'appât
  SH01: { ...SH, t: 'Pourquoi vous devez toujours vous mêler de trucs qui vous concernent pas !' }, SH03: { ...SH, t: 'Elle est derrière. Elle va casser la porte.' },
  S14: { ...S, t: 'Ici, y a quelqu’un de plus fort qu’elle. Au fond du couloir.' }, SH05: { ...SH, t: 'Alice ?! T’es complètement malade !' }, S15: { ...S, t: 'Fermez derrière moi. Je vais lui apporter un cadeau.' },
  S16: { ...S, t: 'C’est pas la première fois qu’une proie t’échappe ?!', si: 'il la provoque' }, S161: { ...S, t: 'Je peux pas gagner face à sa forme, là !', si: 'elle change de forme' },
  // ── la porte d'Alice
  S17: { ...S, t: 'Mmh, Alice ? J’ai un petit cadeau pour toi.', si: 'il frappe' }, S18: { ...S, t: 'Alice ? C’est le moment d’ouvrir, là !', si: 'deuxième fois' }, S19: { ...S, t: 'S’il te plaît…', si: 'troisième fois' },
  A01: { ...AL, canal: 'direct', t: 'Non.', si: 'derrière la porte' }, A02: { ...AL, t: 'Ton cadeau, tu te le gardes.' },
  SH02: { ...SH, t: 'SIMON ! Y en a une autre ! Elle arrive de la forêt !', si: 'au loin' }, S20: { ...S, t: 'Fen ! La vraie ! Elle est venue !', si: 'deux Fen dans le couloir' }, S21: { ...S, t: 'Elles se ressemblent trop. Et j’ai un flash. Un seul.' },
  S22: { ...S, t: 'FEN ! Montre-moi le chemin de chez toi !', si: 'sa question' }, S23: { ...S, t: 'Elle a juste souri.', si: 'l’autre a répondu' }, S24: { ...S, t: 'Elle a montré la forêt.', si: 'la vraie a répondu' },
  S25: { ...S, t: 'Cours, Fen ! Rentre chez toi !', si: 'il a visé l’autre' }, S26: { ...S, t: 'Non… non, c’était pas… FEN !', si: 'il a visé la vraie' },
};
export const OBJECTIFS = { eleves0: 'Trouve les élèves cachés et ramène-les à la cantine (0/4)', eleves1: 'Trouve les élèves cachés et ramène-les à la cantine (1/4)', eleves2: 'Trouve les élèves cachés et ramène-les à la cantine (2/4)', eleves3: 'Ramène le dernier élève à la cantine (3/4)', ramene: 'Ramène-le à la cantine, au bout du couloir nord', retiens: 'Un élève sort vers elle : rattrape-le !', appat: 'Sors et attire-la', cours: 'Cours jusqu’à la porte d’Alice !', frappe: 'Frappe à la porte d’Alice', choisis: 'Aveugle celle qui n’est pas Fen', libere: 'Dégage-toi !' };
export const PISTES = { eleves0: 'Ils se cachent dans les armoires et sous les tables.', eleves1: 'L’un est dans la salle de musique, au nord.', eleves2: 'Regarde dans la salle de maths et à la direction.', eleves3: 'Il en reste un. Fais le tour des salles.', ramene: 'La cantine est au nord-est : suis les flèches orange.', retiens: 'Touche-le, ou aveugle Fen avant qu’il arrive près d’elle.', cours: 'Tout droit dans le couloir nord, puis à droite au bout.', choisis: 'Regarde le sol derrière elles. L’autre laisse de la couleur.' };
export const LETTRES = {
  appel: { titre: 'Feuille d’appel', l: ['Pas rentrés ce soir : 4', '', '— le petit de la 2, il se met', '   toujours dans l’armoire', '— celle qui joue du piano', '— le grand qui dit qu’il a pas peur', '— la nouvelle, près de la direction'] },
};
export const INDICES = { appel: 'Quatre élèves manquent : l’armoire de la classe 2, la salle de musique, la salle de maths, la direction.', couleur: 'L’autre Fen vient du monde coloré : elle laisse de la couleur partout où elle passe.', copine: 'Les élèves la prennent pour leur copine. Ils sortent quand elle s’arrête.', porte: 'Alice n’a pas ouvert.' };
export const CARTONS = [['9 février, 19 h 30.', 'Paper School.'], ['Tu es Simon.', 'Tu viens de retomber du monde coloré.', 'Quelqu’un t’a suivi.']];
export const CARTONS_FIN = {
  vraie: [['Fen est repartie vers la forêt.', 'Elle n’est plus jamais revenue à l’école.'], ['Alice n’est pas sortie. Alors l’autre est restée.', 'Le lendemain, les couloirs étaient de toutes les couleurs.'], ['Les élèves ont appris à ne plus sortir', 'après dix-neuf heures trente.']],
  fausse: [['Fen ne voyait plus rien.', 'Elle a tendu la main vers Simon.'], ['On l’a ramenée jusqu’à la forêt. Elle y est toujours.'], ['Alice n’est pas sortie. L’autre est restée.', 'Les élèves ont appris à ne plus sortir après dix-neuf heures trente.']],
};
export const AIDES = { pris: 'Accroupi, elle t’entend moins. Un flash en pleine face l’arrête cinq secondes.', cachette: 'Elle t’a vu entrer. Cache-toi quand elle ne regarde pas.', trompe: 'Quand elle s’arrête, c’est un piège. Ne t’approche pas.', porte: 'Elle est plus rapide que toi. Ferme les portes derrière toi et garde un flash.' };
export let NOTE_AGETHA = 'Normalement, Alice ouvre. Elle entend l’autre Fen, et elle la met dehors. — A.';
export const FINS = { vraie: 'Tu as reconnu Fen', fausse: 'Ce n’était pas l’autre' };
