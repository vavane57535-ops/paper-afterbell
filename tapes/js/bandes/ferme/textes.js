// Tous les textes de la cassette 01. Les répliques inédites sont une création du jeu.
// q : qui parle une fois reconnu ; a : nom affiché avant ; v : voix ('daniel', 'simon', 'tele', 'noa') ; f : filtre par défaut
export const REPLIQUES = {
  d_assiette: { v: 'daniel', q: 'Daniel', t: 'J’t’ai mis ta part en bas. Celle du haut, elle est pour demain.' },
  d_verrou:   { v: 'daniel', q: 'Daniel', t: 'Faut l’soulever, lui.' },
  d_deja:     { v: 'daniel', q: 'Daniel', t: 'Ah, t’as déjà fermé. C’est bien.' },
  d_habitude: { v: 'daniel', q: 'Daniel', t: 'La chaise, c’est une habitude. Laisse-la là.' },
  d_dehors:   { v: 'daniel', q: 'Daniel', t: 'Si quelqu’un passe, tu le laisses dehors. Même si tu le connais.' },
  d_pourquoi: { v: 'daniel', q: 'Daniel', t: 'J’aimerais bien rentrer et te trouver encore là.' },
  d_passer:   { v: 'daniel', q: 'Daniel', t: 'Tu m’laisses passer, s’te plaît ?' },
  d_autre:    { v: 'daniel', q: 'Daniel', t: 'Bon. Je passe par derrière.' },
  t_1:        { v: 'tele', q: 'Télévision', t: 'Les réparations avancent, rue après rue. La plupart des toits seront couverts avant l’hiver.' },
  t_2:        { v: 'tele', q: 'Télévision', t: 'Le courant sera coupé par secteurs dans la soirée, le temps de changer un transformateur.' },
  t_3:        { v: 'tele', q: 'Télévision', t: 'Gardez une lampe à portée de main, et laissez les routes libres pour les équipes.' },
  a_1:        { v: 'daniel', q: 'Daniel', a: 'Voix au téléphone', t: 'T’es dans la maison ?' },
  a_2:        { v: 'daniel', q: 'Daniel', a: 'Voix au téléphone', t: 'Va voir la porte de derrière. Vérifie avec la main. Des fois le verrou tourne dans le vide.' },
  a_3:        { v: 'daniel', q: 'Daniel', a: 'Voix au téléphone', t: 'S’il te parle de moi, dis-lui que je reviens.' },
  a_cache:    { v: 'daniel', q: 'Daniel', a: 'Voix au téléphone', t: '… me dis pas que t’as ouvert.' },
  r_annonce:  { v: 'daniel', q: 'Répondeur', t: 'C’est chez Daniel. Parlez après l’bip.' },
  c_1:        { v: 'daniel', q: 'Daniel', t: 'Noa ? J’t’entends mal. Ferme tout, j’fais demi-tour.' },
  s_moi:      { v: 'simon', q: 'Simon', a: 'Dehors', t: 'C’est moi. Je veux juste récupérer un truc.' },
  s_chaise:   { v: 'simon', q: 'Simon', a: 'Dehors', t: 'Noa… pourquoi t’as mis la chaise là ?' },
  s_assiette: { v: 'simon', q: 'Simon', a: 'Dehors', t: 'Noa… t’as pris l’assiette du bas ?' },
  s_truc:     { v: 'simon', q: 'Simon', a: 'Dehors', t: 'Un truc à moi. J’sais plus lequel.' },
  s_nom1:     { v: 'simon', q: 'Simon', a: 'Dehors', t: 'C’est écrit sur l’assiette.' },
  s_nom2:     { v: 'simon', q: 'Simon', a: 'Dehors', t: 'Il l’a dit tout à l’heure. J’étais là.' },
  s_nulle:    { v: 'simon', q: 'Simon', a: 'Dehors', t: 'Pour aller où ?' },
  s_qui:      { v: 'simon', q: 'Simon', a: 'Dehors', t: 'Qui ça ?' },
  s_vois:     { v: 'simon', q: 'Simon', a: 'Dehors', t: 'J’te vois, Noa.' },
  s_noa:      { v: 'simon', q: 'Simon', a: 'Quelqu’un', t: 'Noa ?' },
  s_noa2:     { v: 'simon', q: 'Simon', a: 'Quelqu’un', t: 'Noa… t’es où ?' },
  s_la:       { v: 'simon', q: 'Simon', a: 'Quelqu’un', t: 'Elle était là.' },
  s_mal:      { v: 'simon', q: 'Simon', a: 'Quelqu’un', t: 'J’vais pas t’faire de mal. J’crois pas.' },
  s_attends:  { v: 'simon', q: 'Simon', a: 'Quelqu’un', t: 'Attends !' },
  s_perdu:    { v: 'simon', q: 'Simon', a: 'Quelqu’un', t: 'T’étais là…' },
  s_avant:    { v: 'simon', q: 'Simon', a: 'Dehors', t: 'C’était ouvert, avant.' },
  s_ouvert:   { v: 'simon', q: 'Simon', t: 'T’as ouvert.' },
  s_porte:    { v: 'simon', q: 'Simon', t: 'J’me rappelle de la porte. J’me rappelle pas de lui.' },
  s_non:      { v: 'simon', q: 'Simon', t: 'Non… Pas ça.' },
  f_moi:      { v: 'daniel', q: 'Daniel', a: 'Derrière la porte', t: 'C’est moi. C’est Daniel.' },
  f_la:       { v: 'daniel', q: 'Daniel', t: 'T’es encore là.' },
  n_rembobine:{ v: 'noa', q: 'Voix de l’hôte', t: 'Rembobine. J’étais pas encore là.' },
};
export const MOT_FRIGO = ['Coupure de courant ce soir.', 'La lampe est dans le bureau,', 'tiroir du bas (il coince).', 'Baisse le volet du séjour,', 'il tape quand ça souffle.', '— D.'];
export const DOS_PHOTO = ['Il la soulève', 'toujours trop haut.'];
export const TACHES = { repas: 'Prendre ma part dans le frigo', volet: 'Baisser le volet du séjour', lampe: 'Trouver une lampe pour la coupure (voir le mot sur le frigo)' };
export const OBJECTIFS = {
  depart: 'Daniel s’en va pour la soirée.', habitudes: 'Se préparer pour la nuit.', telephone: 'Le téléphone sonne dans le bureau.', repondeur: 'Quelqu’un a laissé un message sur le répondeur du bureau.', porte: 'Vérifier la porte de derrière, dans la buanderie : tirer dessus avec la main.', coups: 'On a frappé à la fenêtre de la cuisine.', visite: 'Quelqu’un tourne autour de la maison. Tenir jusqu’au retour de Daniel.', dedans: 'Il est dans la maison. Ne pas se faire voir, ou lui parler.', message: 'Il a regardé la photo. Lui dire ce que Daniel a demandé.', retour: 'Des phares, au bout de l’allée.', fin: 'Daniel est rentré.' };
export const INDICES = {
  geste: 'Pour fermer la porte de derrière, Daniel soulève le verrou avant de le tourner.', chaise: 'Daniel cale toujours une chaise sous la poignée de la buanderie.', photo: 'Une photo sur la commode : Daniel et Simon réparent la porte de derrière.', dos: 'Au dos de la photo : « Il la soulève toujours trop haut. »', message: 'Daniel au téléphone : « S’il te parle de moi, dis-lui que je reviens. »', vide: 'Le verrou de derrière avait tourné dans le vide.', traces: 'Des traces de pas mouillées sous la fenêtre de la cuisine.', dedans: 'Des traces mouillées dans la maison. Quelqu’un est entré, puis ressorti.', bouge: 'La chaise de la buanderie n’est plus à sa place.', cle: 'Il cherche une clé sous le rebord de la fenêtre. Il n’y a plus de clé.', meme: 'Simon soulève la porte de derrière exactement comme Daniel.', coupe: 'Deux secondes de plus sur le répondeur, la seconde fois.' };
export const FINS = {
  assiette: { n: 1, titre: 'La deuxième assiette' }, cote: { n: 2, titre: 'De l’autre côté' }, vide: { n: 3, titre: 'Une place vide' }, champ: { n: 0, titre: 'Hors champ' } };
