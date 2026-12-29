// CASSETTE 01, « Il connaît ton prénom » : tous les textes. C'est ici que l'on corrige une réplique, un objectif ou un indice.
/* v : gabarit de voix (noyau/babil.js) ; q : qui parle ; a : nom affiché tant que Noa ne l'a pas reconnu ; canal : direct, vitre, combine, hp, moi
   si : quand elle est dite ; carnet : à garder dans le carnet ; reprise : « début » (interrompue, elle recommence une fois) ou « non »
   audio : toutes les répliques sont jouées en onomatopées, il n'y a pas de fichier de voix à associer. */
const D = { v: 'daniel', q: 'Daniel' }, S = { v: 'simon', q: 'Simon', a: 'Quelqu’un' }, A = { v: 'simon_avant', q: 'Simon, ancien message', a: 'Ancien message', canal: 'hp' }, N = { v: 'noa', q: 'Noa', canal: 'moi' };
export const REPLIQUES = {
  // ── A. Une minute avant de partir
  A01: { ...D, t: 'Noa ? Viens tenir ça deux secondes.', si: 'au début ; c’est là que Simon entend le prénom' },
  A02: { ...D, t: 'Tire vers toi. Voilà. Maintenant, lève.', si: 'quand on tient la porte, ou après dix secondes' },
  A03: { ...D, t: 'Là, ça tient. Le premier clic, il sert à rien.', si: 'après le second clic', carnet: true },
  A04: { ...D, t: 'Ah. T’as trouvé le truc plus vite que moi.', si: 'si Noa a déjà verrouillé' },
  A05: { ...N, t: 'T’as changé la serrure ?', si: 'choix' },
  A06: { ...D, t: 'Ouais. J’ai pas réussi à récupérer toutes les clés.', si: 'après A05', carnet: true },
  A07: { ...N, t: 'Il en manque combien ?', si: 'choix, après A06' },
  A08: { ...D, t: 'Une.', si: 'après A07, en regardant le trousseau' },
  A09: { ...D, t: 'Ta part est en bas. Prends pas celle du dessus, j’ai eu la main lourde sur le piment.', si: 'en partant, ou dès qu’on touche aux assiettes' },
  A10: { ...D, t: 'Si Simon vient, tu me passes un coup de fil. Tu le fais pas entrer.', si: 'en partant', carnet: true },
  A11: { ...N, t: 'Et s’il est blessé ?', si: 'choix' },
  A12: { ...D, t: 'Tu m’appelles quand même.', si: 'après A11' },
  A13: { ...D, t: 'Tu m’laisses passer, s’te plaît ?', si: 'si on lui barre la route (réplique de la première version, inchangée)' },
  A14: { ...D, t: 'Bon. Je passe par derrière.', si: 'si on lui bloque la sortie (réplique de la première version, inchangée)' },
  T01: { v: 'presentateur', q: 'Télévision', t: 'Le courant sera coupé par secteurs dans la soirée, le temps de changer un transformateur.', si: 'télévision allumée (première version, inchangée)' },
  // ── B. L’ancien message
  B01: { ...A, t: 'Daniel, décroche. Ça fait trois fois que j’appelle.', si: 'ancienne bande', reprise: 'début' },
  B02: { ...A, t: '… Bon. J’te laisse dix minutes. Après, je passe.', si: 'ancienne bande' },
  B03: { ...A, t: 'Et mange un truc, aussi. Je sais comment t’es.', si: 'ancienne bande, loin du micro' },
  // ── C. Le mauvais côté de la porte
  C01: { ...D, canal: 'combine', t: 'T’as quelqu’un avec toi ?', si: 'on décroche' },
  C02: { ...N, t: 'Non. Pourquoi ?', si: 'après C01' },
  C03: { ...D, canal: 'combine', t: 'J’ai regardé dans le rétro en partant. Y avait quelqu’un derrière la barrière. Je crois que c’était Simon.', si: 'après C02', carnet: true },
  C04: { ...N, t: 'Il a essayé sa clé.', si: 'si Noa a entendu la clé' },
  C05: { ...D, canal: 'combine', t: 'Elle ouvre plus rien. Et ça, il vient de l’apprendre.', si: 'après C04' },
  C06: { ...D, canal: 'combine', t: 'Si tu l’entends à la porte, reste en retrait. Il connaît le verrou.', si: 'si Noa n’a rien entendu', carnet: true },
  C07: { ...D, canal: 'combine', t: 'Je fais demi-tour. S’il demande après Alice, tu sais rien. D’accord ?', si: 'toujours', carnet: true },
  C08: { ...N, t: 'Qui c’est, Alice ?', si: 'après C07' },
  C09: { ...D, canal: 'combine', t: 'Voilà. Exactement ça.', si: 'après C08' },
  C10: { ...D, canal: 'hp', t: 'Noa, c’est moi. Simon est dans le coin. J’ai changé la serrure mais vérifie que la porte tient.', si: 'répondeur, après quatre sonneries', carnet: true },
  C11: { ...D, canal: 'hp', t: 'J’arrive. Si tu peux, rappelle-moi.', si: 'répondeur', carnet: true },
  R01: { ...D, canal: 'hp', q: 'Répondeur', t: 'C’est chez Daniel. Parlez après l’bip.', si: 'annonce du répondeur (première version, inchangée)' },
  // ── D. La première conversation
  D01: { ...S, t: 'Noa. Tu peux couper le son, s’il te plaît ?', si: 'si la télé, une radio ou le haut-parleur s’entend', reprise: 'début' },
  D02: { ...S, t: 'Noa. J’ai une question et après je te laisse tranquille.', si: 'sinon', reprise: 'début' },
  D03: { ...S, t: 'Quand Alice appelle ici, c’est lui qui répond ou c’est toi ?', si: 'après D01 ou D02', reprise: 'début', carnet: true },
  D04: { ...N, t: 'Comment tu connais mon prénom ?', si: 'choix' },
  D05: { ...S, t: 'Il t’a appelé pour la porte. J’étais juste là.', si: 'après D04 ; il montre où', carnet: true },
  D06: { ...N, t: 'J’ai jamais parlé à Alice.', si: 'choix' },
  D07: { ...S, t: 'D’accord. Alors fais-moi écouter le répondeur.', si: 'après D06', carnet: true },
  D08: { ...N, t: 'Daniel t’a dit de plus venir.', si: 'choix' },
  D09a: { ...S, t: 'Ouais. C’est le dernier truc qu’il m’a dit.', si: 'après D08' },
  D09b: { ...S, t: 'Avant ça, il m’avait fait soigner. Va comprendre.', si: 'après D09a, un temps' },
  D10: { ...S, t: 'T’as raison. Moi non plus, j’ouvrirais pas.', si: 'si Noa se tait' },
  D11: { ...S, t: 'Le répondeur est toujours dans le bureau ?', si: 'si D07 n’a pas été dit ; il se tourne vers le bureau', carnet: true },
  // ── E. Le bureau
  E01: { ...S, t: 'Remets le début. Celui où je dis son nom.', si: 's’il a entendu B01 depuis dehors', carnet: true },
  E02a: { ...S, t: 'Retourne-la.', si: 'photo montrée, tenue droite' },
  E02b: { ...S, t: 'C’était la porte qu’il fallait lever. Il s’y prenait toujours mal.', si: 'quand il lit le dos' },
  E03: { ...N, t: 'Tu t’en souviens ?', si: 'après E02b' },
  E04: { ...S, t: 'J’ai pas dit ça.', si: 'après E03' },
  E05: { ...S, t: 'T’as pris quoi, là ?', si: 'cadre vide, seulement s’il a vu Noa prendre la photo' },
  E06: { ...S, t: 'Recule un peu.', si: 'si Noa lui ouvre, ou lui barre le passage' },
  // ── F. La voix de Daniel
  F01: { ...D, canal: 'combine', t: 'Dis-moi juste où il est.', si: 'Noa appelle' },
  F02a: { ...N, t: 'Dehors.', si: 'dernière observation : dehors' }, F02b: { ...N, t: 'Il est rentré.', si: 'dernière observation : dedans' }, F02c: { ...N, t: 'Je l’entends plus.', si: 'aucune observation récente' },
  F03: { ...D, canal: 'combine', t: 'Bon. Tu peux te mettre à l’abri ?', si: 'après F02' },
  F04: { ...N, t: 'Il veut écouter tes messages.', si: 'si Simon a parlé du répondeur' },
  F05: { ...D, canal: 'combine', t: 'Ah. Celui-là, je l’ai jamais effacé.', si: 'après F04, un silence' },
  F06: { ...N, t: 'C’était lui ?', si: 'si Noa a entendu B01' },
  F07: { ...D, canal: 'combine', t: 'Il appelait tous les soirs. Même quand on venait de s’engueuler.', si: 'après F06', carnet: true },
  F08: { ...D, canal: 'combine', t: 'Mets-moi sur haut-parleur. Et éloigne-toi du bureau.', si: 'avant le choix ; un appel coupé reprend ici', carnet: true },
  F09: { ...D, canal: 'combine', t: 'Pose le combiné. Mets le haut-parleur. Va-t’en.', si: 'si Simon est déjà dans la pièce' },
  F10: { ...D, canal: 'hp', t: 'Simon.', si: 'haut-parleur, Simon à portée' },
  F11: { ...S, t: 'Allez.', si: 'sa main s’est arrêtée' },
  F12: { ...S, t: 'Coupe ça.', si: 'après F11' },
  F12n: { ...N, t: 'Parle-lui.', si: 'choix, au lieu de couper (le cahier demande ce bouton)' },
  F13: { ...S, t: 'Tu savais que ma clé marchait plus.', si: 'la ligne reste ouverte' },
  F14: { ...D, canal: 'hp', t: 'Oui.', si: 'immédiat' },
  F15: { ...S, t: 'T’aurais pu me la demander.', si: 'après F14' },
  F16: { ...D, canal: 'hp', t: 'Tu me l’aurais rendue ?', si: 'après F15' },
  F17: { ...S, t: 'Non.', si: 'après une vraie hésitation' },
  F18: { ...D, canal: 'hp', t: 'Voilà.', si: 'après F17' },
  F19: { ...S, t: 'Elle t’a appelé ?', si: 'après F18' },
  F20: { ...D, canal: 'hp', t: 'Non. Et même si elle l’avait fait, je te l’aurais pas dit.', si: 'après F19' },
  F21: { ...S, t: 'Ça, au moins, je te crois.', si: 'presque un rire ; il pose la clé' },
  F22: { ...N, t: 'Il vient de s’entendre, Daniel.', si: 'on appelle Daniel pendant G' },
  // ── G. Entendre son ancienne voix
  G01: { ...S, t: '… t’es.', si: 'juste avant le dernier mot de B03' },
  G02: { ...S, t: 'Il l’a gardé combien de temps, ça ?', si: 'après la bande' },
  G03: { ...N, t: 'Depuis avant qu’il change la serrure.', si: 'si la date a été regardée' }, G04: { ...N, t: 'Je sais pas.', si: 'sinon' },
  G05: { ...S, t: 'Y a d’autres messages ?', si: 'après G03 ou G04' },
  G06: { ...S, t: 'Tu lui diras que je suis passé.', si: 'après le dernier bip' },
  G07: { ...S, t: 'Non. Il va le savoir.', si: 'après G06' },
  // ── H. Refuser de négocier
  H01: { ...N, t: 'Je veux sortir de là.', si: 'choix au téléphone' },
  H02: { ...D, canal: 'combine', t: 'D’accord. Je reste en ligne. Dis-moi quand t’es loin de lui.', si: 'après H01', carnet: true },
  H03: { ...D, t: 'Noa ? Fais-moi signe, je te vois pas.', si: 'Daniel attend devant la maison', carnet: true },
  H04: { ...N, t: 'J’suis à l’écart. Vas-y.', si: 'au téléphone, à l’abri' },
  H05: { ...D, t: 'Tu voulais me voir ? Je suis là.', si: 'Daniel, dehors, à Simon' },
  // ── fins
  Z1a: { ...N, t: 'Tu m’avais dit qu’elle piquait.', si: 'fin assiette' }, Z1b: { ...D, t: 'Lui, ça le dérange pas.', si: 'fin assiette' },
  Z2a: { ...D, t: 'Il a entendu jusqu’au bout ?', si: 'fin vide' }, Z2b: { ...N, t: 'Oui. Il connaissait la fin.', si: 'fin vide' }, Z2c: { ...A, t: 'Daniel, décroche.', si: 'fin vide ; Daniel coupe au premier mot' },
  Z3a: { ...N, t: 'Il va revenir ?', si: 'fin côté' }, Z3b: { ...D, t: 'Je sais pas. Ce soir, tu dors pas ici.', si: 'fin côté' },
  Z4: { v: 'noa', q: 'Une voix, sous le déclic', canal: 'combine', t: 'Rembobine. J’étais pas encore là.', si: 'bonus, une fois par partie' },
};
export const DOS_PHOTO = ['Il la soulève', 'toujours trop haut.'];

// un seul objectif à la fois
export const OBJECTIFS = {
  porte: 'Aider Daniel à fermer la porte de derrière, dans le cagibi.',
  message: 'Un message attend sur le répondeur du bureau.',
  ecoute: 'Écouter près de la porte de derrière.',
  sonne: 'Le téléphone sonne dans le bureau.',
  verifie: 'Vérifier que les portes tiennent.',
  vitre: 'On frappe à une fenêtre.',
  parler: 'Quelqu’un me parle, de l’autre côté.', face: 'Quelqu’un me parle.',
  dehors: 'Il est là, dehors. Lui parler, ou rentrer et fermer.', entre: 'Il est dans la maison. Rester dehors, ou rejoindre le téléphone du bureau.',
  bureau: 'Rejoindre le téléphone du bureau sans attirer Simon.',
  choisir: 'Au téléphone : choisir quoi faire du message.',
  detourner: 'Simon est au bureau. L’attirer ailleurs, ou attendre qu’il passe.',
  ligne: 'Daniel est en ligne.',
  hp: 'Daniel lui parle. S’éloigner, ou couper.',
  cherche: 'Il a écouté le message. Il me cherche, il a une question.',
  signe: 'Daniel attend devant la maison. Lui faire signe, ou sortir le rejoindre.',
  reste: 'Il veut entendre la fin de la bande.', attendFenetre: 'Il attend à la fenêtre du bureau. Le répondeur peut lui faire entendre la suite.', vu: 'Daniel m’a vu. Rester loin de Simon.', part: 'Il s’en va.', fin: 'Daniel est rentré.',
};
// ce que Noa a constaté : jamais ce que le jeu sait
export const INDICES = {
  verrou: 'La porte de derrière : tirer vers soi, lever, attendre le deuxième clic.', cle: 'Quelqu’un a essayé une clé à la porte de derrière. Il a fait les mêmes gestes que Daniel.',
  message: 'Un ancien message sur le répondeur : quelqu’un s’inquiétait pour Daniel.', date: 'La date du message : 3 juin. La serrure est neuve.', prenom: 'Il connaît mon prénom parce que Daniel l’a crié pour la porte.',
  chercher: 'Il savait où chercher.', photo: 'Une photo dans l’entrée : Daniel et quelqu’un réparent la porte de derrière.', dos: 'Au dos de la photo : « Il la soulève toujours trop haut. »',
  lampes: 'Il éteint les pièces par où il passe.', main: 'Quand Daniel l’a appelé, sa main s’est arrêtée.', bande: 'Il a reconnu sa propre voix.', coupe: 'Deux secondes de plus sur la bande, après la coupure.',
};
// la même photo, quand Noa sait qui c'est
export const PHOTO_CONNUE = 'Une photo dans l’entrée : Daniel et Simon réparent la porte de derrière.';
// gestes utiles, montrés dans le carnet quand ils sont vraiment possibles
export const GESTES = {
  ecouter: 'Clic droit près d’une porte ou d’une vitre : tendre l’oreille.', fermer: 'Vérifier une porte : la tirer doucement. Si elle bouge, le verrou n’a fait qu’un clic.', cacher: 'Se cacher : armoire, dessous de lit, rideau de douche, sous l’escalier. Il ne faut pas qu’il me voie entrer.',
  bruit: 'Une radio, la télé ou un robinet l’attirent une fois.', appeler: 'Appeler Daniel depuis le bureau.', hp: 'Le haut-parleur s’entend jusque dehors.', signe: 'Faire signe à Daniel : à une fenêtre de devant (cuisine ou salon), allumer et éteindre deux fois la lampe, ou frapper deux coups au carreau.',
  bruitNoir: 'Un robinet ou un jouet qui sonne l’attire une fois. La télé et la radio, c’est fini sans courant.',
};
// conseils donnés après une capture, selon ce qui s'est vraiment passé
export const CONSEILS = {
  coupe: 'Il voulait entendre Daniel. Ne coupe pas le haut-parleur à côté de lui.', bruit: 'Il t’a entendu courir. Accroupi, on ne fait presque pas de bruit.', cachette: 'Il t’a vu entrer dans ta cachette. Coupe sa ligne de vue avant de te cacher.', fouille: 'Il fouille la pièce où il a entendu du bruit. S’il respire devant ta cachette, sors avant qu’il l’ouvre.',
  poste: 'Il t’a vu au téléphone. Attire-le ailleurs avant d’y aller, ou mets le haut-parleur et éloigne-toi.', pres: 'Tu es passé trop près de lui. Laisse-lui le passage : il va au téléphone.',
};
// aides à la demande : une par obstacle, de la plus discrète à la plus claire
export const AIDES = {
  porte: ['', 'Daniel est dans le cagibi, au fond de la cuisine.', 'Va dans le cagibi (par la cuisine) et maintiens la touche devant la porte.'], message: ['', 'Le bureau est l’établi bleu de la salle des hobbies, derrière le salon.', 'Traverse le salon, puis la salle des hobbies : le répondeur clignote sur l’établi bleu.'],
  ecoute: ['', 'Quelqu’un est à la porte du cagibi.', 'Approche-toi de la porte de derrière et garde le clic droit pour écouter.'], bureau: ['', 'Depuis le bureau, on peut appeler Daniel, ou faire entendre le message à Simon.', 'Au téléphone du bureau : « Appeler Daniel », puis « Activer le haut-parleur ».'],
  detourner: ['', 'Une radio, un robinet ou la télé peuvent l’attirer.', 'Allume la radio de la cuisine ou la télé du salon, puis fais le tour par l’autre arche.'], cherche: ['', 'Il veut parler du message.', 'Laisse-le te voir et réponds-lui, ou appelle Daniel.'],
  signe: ['', 'D’une fenêtre de devant (cuisine ou salon), Daniel peut te voir.', 'À la fenêtre de la cuisine ou du salon : « Faire signe à Daniel ». Ou sors par une porte libre et rejoins sa voiture.'],
  detournerNoir: ['', 'Un robinet peut l’attirer. Le tableau électrique du cagibi aussi, il claque fort.', 'Ouvre un robinet (cuisine ou salle de bains), puis fais le tour par l’autre arche.'],
  attendFenetre: ['', 'Il est dehors, à la fenêtre du bureau, et il attend.', 'Au répondeur : « Lui faire écouter la suite ».'], entre: ['', 'Il a laissé une porte derrière lui, ou il y en a une autre.', 'Reviens par une autre porte que lui, et va au téléphone du bureau.'],
};
export const FINS = { assiette: 'La deuxième assiette', vide: 'Une place vide', cote: 'De l’autre côté', champ: 'Hors champ' };
