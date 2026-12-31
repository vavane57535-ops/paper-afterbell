// CASSETTE 01, « Daniel n'est pas là » : tous les textes. C'est ici que l'on corrige une réplique, un objectif ou un carton.
/* v : gabarit de voix (noyau/babil.js) ; q : qui parle ; canal : direct, combine, hp, moi ; si : quand elle est dite.
   Règle : une idée par phrase, des mots de tous les jours, personne ne résume l'intrigue. */
const D = { v: 'daniel', q: 'Daniel' }, S = { v: 'simon', q: 'Simon' }, C = { v: 'claire', q: 'Claire', canal: 'moi' }, T = { v: 'presentateur', q: 'Télévision', canal: 'hp' }, L = { ...D, canal: 'combine' };
export const REPLIQUES = {
  // ── A. Daniel s'en va
  A01: { ...D, t: 'Bon. J’y vais. T’as la maison pour toi jusqu’à dimanche.', si: 'au début, dans le hall' },
  A02: { ...C, t: 'Maintenant ? Il fait presque nuit.' },
  A03: { ...D, t: 'Justement. Personne nous verra partir.' },
  A04: { ...C, t: 'Alice est dans la voiture ?' },
  A05: { ...D, t: 'Elle dort derrière. L’armée la cherche, je la mets à l’abri.' },
  A08: { ...C, t: 'Où ça ?' },
  A09: { ...D, t: 'Vaut mieux que tu saches pas.' },
  A12: { ...C, t: 'Et si Simon revient ?' },
  A13: { ...D, t: 'Ça fait six semaines, Claire.' },
  A15: { ...D, t: 'Bon. Laisse-lui son assiette. Il a sa clé.' },
  A17: { ...D, t: 'Tiens, ma lampe. Avec l’orage, le courant va sauter.', si: 'il tend la lampe de poche' },
  A18: { ...D, t: 'Et ferme derrière moi.' },
  A16: { ...D, t: 'Tu m’laisses passer, Claire ?', si: 'si on lui barre la route' },
  // ── la soirée
  P01: { ...C, t: 'Voilà. Fermé.', si: 'après le verrou' },
  P02: { ...C, t: 'Il fait nuit. Je sors pas.', si: 'si l’on veut sortir pendant la soirée' },
  R01: { ...C, t: 'Celle-là, c’est pour Simon.', si: 'si l’on touche à son assiette' },
  R02: { ...C, t: 'C’est froid. Tant pis.', si: 'en mangeant' },
  T01: { ...T, t: 'Simon, dix-sept ans, a disparu le neuf juillet en plein centre-ville.', si: 'aux infos' },
  T02: { ...T, t: 'Sa famille d’accueil garde espoir.' },
  T03: { ...T, t: 'Si vous l’avez vu, appelez le numéro qui s’affiche.' },
  U01: { ...C, t: 'Allô ?', si: 'premier appel' },
  U02: { ...C, t: '… Daniel ?' },
  U03: { ...C, t: 'Bon. Bonne nuit, hein.' },
  V01: { ...C, t: 'Je l’avais fermé, ce rideau.', si: 'devant le rideau rouvert' },
  M01: { ...C, t: 'Attends… Simon ? T’es rentré ?', si: 'devant l’assiette vide' },
  M02: { ...C, t: 'Simon !' },
  M03: { ...C, t: 'Il aurait pu dire bonsoir.' },
  G01: { ...C, t: '… Simon, c’est toi qui as fait ça ?', si: 'dans le grenier' },
  H01: { ...C, t: 'Une chaîne. C’est quoi, cette chaîne ?', si: 'devant la porte d’entrée enchaînée' },
  // ── B. Daniel rappelle
  B01: { ...L, t: 'Claire ? Tout va bien ?' },
  B02: { ...C, t: 'Oui ! Simon est rentré. Il a mangé son assiette.' },
  B03: { ...L, t: '…' },
  B04: { ...L, t: 'Claire. Écoute-moi bien.' },
  B05: { ...L, t: 'Ashura vient d’appeler. Simon travaille pour l’armée, maintenant.' },
  B06: { ...L, t: 'C’est lui qui cherche Alice. Sors de la maison.' },
  B07: { ...C, t: 'Mais… il est là-haut.' },
  B08: { ...L, t: 'Prends la vieille voiture. Les clés sont dans ma table de nu—' },
  // ── C. Simon
  C01: { ...S, t: 'Raccroche.' },
  C02: { ...S, t: 'Où est Alice ?' },
  C03: { ...C, t: 'Elle… elle est pas là.' },
  C04: { ...S, t: 'Où.' },
  C05: { ...C, t: 'Je sais pas ! Il m’a rien dit !' },
  C06: { ...S, t: 'Mauvaise réponse.' },
  // ── pendant la chasse : peu, jamais en courant
  S01: { ...S, t: 'Alice ?' }, S02: { ...S, t: 'Je t’entends.' }, S03: { ...S, t: 'Tu l’aimes même pas.' }, S04: { ...S, t: 'Elle est où.' }, S05: { ...S, t: 'Sors.' }, S06: { ...S, t: 'T’es fatiguée.' }, S07: { ...S, t: 'Où est Alice.' },
  // Claire, tout bas
  K01: { ...C, t: 'Les clés… la table de nuit.' },
  K02: { ...C, t: 'La pince. Au grenier.' },
  K03: { ...C, t: 'Une chaîne. Il a mis des chaînes partout.' },
  K04: { ...C, t: 'Allez, allez, allez…' },
  K05: { ...C, t: 'Les clés de la vieille voiture. Elle démarre une fois sur trois.', si: 'si l’on ouvre le tiroir avant l’heure' },
  K06: { ...C, t: 'Démarre. Démarre !' },
  K07: { ...C, t: 'Trop haut. Je me casse une jambe.', si: 'devant le balcon enchaîné' },
  // ── la fin
  Z01: { ...D, canal: 'hp', t: 'Claire ? C’est Daniel. On est bien arrivés.' },
  Z02: { ...D, canal: 'hp', t: 'On est au chalet, à la montagne. Alice dort.' },
  Z03: { ...D, canal: 'hp', t: 'Si Simon passe… lui dis surtout pas où on est.' },
  Z04: { ...S, t: 'Alice. Au chalet.', si: 'il a tout entendu' },
  Z05: { ...S, t: 'Il va revenir la chercher. J’attends.', si: 'l’autre fin : le répondeur est débranché, il parle de Daniel et de Claire' },
};
// verbe + chose + lieu, six mots environ. Un seul à la fois.
export const OBJECTIFS = {
  porte: 'Ferme la porte d’entrée', manger: 'Mange dans la cuisine', rideaux: 'Ferme les rideaux du salon', tele: 'Regarde la télé', appel: 'Réponds au téléphone', retour: 'Retourne voir la télé', bruit: 'Va voir dans la cuisine', monter: 'Monte voir Simon', cours: 'COURS',
  cache: 'Cache-toi', cles: 'Prends les clés dans la chambre de Daniel', pince: 'Prends la pince au grenier', chaine: 'Coupe une chaîne et sors', auto: 'Monte dans la vieille voiture', demarre: 'Démarre', rideau1: 'Ferme le rideau',
};
// aides : la première à 45 s, la deuxième à 90 s, la dernière à 150 s sans avancer
export const AIDES = {
  porte: ['La porte d’entrée est au bout du hall.', 'Regarde le verrou, sur la porte d’entrée.'], manger: ['La cuisine est par l’arche, à côté du hall.', 'Les assiettes sont sous la fenêtre de la cuisine.'], rideaux: ['Il y a trois fenêtres dans le salon.', 'Vise le bord d’un rideau pour le tirer.'], tele: ['Le canapé bleu, face à la télé.', 'Vise le canapé pour t’asseoir.'],
  appel: ['Le téléphone est derrière le salon.', 'Traverse le salon. Le téléphone est sur l’établi bleu.'], retour: ['La télé est dans le salon.', 'Un rideau est ouvert, à droite de la télé.'], rideau1: ['Un rideau est ouvert dans le salon.', 'Le rideau de droite, près de la télé.'], bruit: ['La cuisine est de l’autre côté du hall.', 'Regarde les assiettes, sous la fenêtre.'], monter: ['Suis les traces mouillées.', 'L’échelle du grenier part de la mezzanine, à l’étage.'],
  cache: ['Armoires, lits, rideau de douche, sous l’escalier.', 'Il ne doit pas te voir entrer.', 'Mets une porte fermée entre lui et toi, puis cache-toi.'], cles: ['La chambre de Daniel est à l’étage, à gauche, au fond.', 'La table de nuit est à côté de son lit.', 'Une radio allumée en bas l’attire en bas.'], pince: ['L’échelle du grenier part de la mezzanine.', 'La pince rouge est par terre, près des caisses.', 'Un bruit à l’autre bout de la maison te laisse le temps de monter.'],
  chaine: ['Trois portes : l’entrée, la porte rouge, la porte de derrière.', 'Il faut trois coups de pince. Éloigne-le d’abord.', 'Un robinet ou une radio l’occupe un moment.'], auto: ['La voiture est sous une bâche, devant la maison, côté cuisine.', 'Tire la bâche, puis ouvre la portière.'],
};
// ce que Claire a compris (le carnet)
export const INDICES = {
  soir: 'Daniel emmène Alice loin d’ici. Il ne m’a pas dit où.', infos: 'Simon a disparu le 9 juillet, en ville.', assiette: 'L’assiette de Simon est vide.', rideau: 'Quelqu’un a rouvert mon rideau.', grenier: 'Au grenier, sur le mur : « OÙ EST ALICE ».', armee: 'Simon travaille pour l’armée. C’est lui qui cherche Alice.', bras: 'Son bras s’est bloqué en l’air. Une seconde.', repondeur: 'Le répondeur garde les messages. Et il parle fort.',
};
// gestes utiles, rappelés dans le carnet
export const GESTES = {
  oreille: 'Clic droit contre une porte : écouter derrière.', cache: 'Se cacher sans être vue. Pas deux fois au même endroit.', souffle: k => `Cachée, quand il s’approche : maintenir ${k} pour retenir son souffle.`, bruit: 'Une radio, la télé, un robinet : il va voir.', bas: 'Accroupie, on ne m’entend presque pas.', porte: 'Une porte fermée le ralentit. Le verrou de la salle de bains, encore plus.', courant: 'Le tableau électrique est dans le cagibi. Il viendra le couper.',
};
// conseil donné après une mort, selon ce qui s'est vraiment passé
export const CONSEILS = {
  etrangle: 'Quand il baisse la tête, il va charger : tourne à un angle ou fais un pas de côté au dernier moment.', coupe: 'Quand on ne l’entend plus, il attend plus loin. Change de chemin.', plafond: 'Quand ça craque au-dessus de toi, écarte-toi.',
  lancee: 'Quand il se fige et arme son bras, change de direction.', course: 'Il court moins vite que toi. Ne t’arrête pas, ferme les portes.', cachette: 'Il t’avait vue te cacher. Sème-le d’abord.', souffle: 'Il t’a entendue respirer. Retiens ton souffle quand il s’approche.', souvent: 'Tu t’es trop cachée là. Change de place.', bruit: 'Il t’a entendue. Accroupie, tu ne fais presque pas de bruit.', auto: 'Tourne la clé sans t’arrêter.', face: 'Quand il lève la hache, pars.',
};
export const CARTONS = {
  debut: [['18 août.', 'La maison de Daniel.'], ['Tu es Claire.', 'Tu vis ici.']],
  fin: [['Claire s’en est sortie.'], ['Simon a tout entendu.', 'Il est allé au chalet, et il a pris Alice.'], ['Il l’a donnée à ceux qui le contrôlent.'], ['En octobre, on les a rendus tous les deux.', 'Simon ne se souvenait de rien.'], ['Alice, elle, n’était plus la même.']],
  cachee: [['Claire s’en est sortie.'], ['Sans le message, Simon ne savait pas où aller.', 'Alors il a attendu Daniel.'], ['Trois jours après, Daniel est rentré.', 'Simon l’a suivi jusqu’au chalet.'], ['En octobre, on a rendu Alice.', 'Elle n’était plus la même.']],
};
export const NOTE_AGETHA = 'Normalement, Daniel est là. Il arrête Simon, et personne ne touche à Alice. — A.';
export const FINS = { matin: 'Au lever du jour', jours: 'Trois jours de plus' };
