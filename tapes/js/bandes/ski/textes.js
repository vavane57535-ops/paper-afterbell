// Tous les textes de la cassette 03. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. Fen et ∆iden n'ont aucune réplique : ni l'un ni l'autre ne parle.
const H = { v: 'shoda', q: 'Shoda' }, S = { v: 'simon_avant', q: 'Simon' }, L = { v: 'lysia', q: 'Lysia' }, U = { v: 'usayuko', q: 'Usayuko' }, E = { v: 'elly', q: 'Elly' }, W = { v: 'werewolf', q: 'Werewolf' }, SH = { v: 'shawn', q: 'Shawn' }, HY = { v: 'hyuto', q: 'Hyuto' };
export const REPLIQUES = {
  // ── le bus
  S01: { ...S, t: 'Shoda… t’es sûre que tu veux y aller ?', si: 'au début, dans le bus' },
  H01: { ...H, t: 'Fen court vite, mais elle parle pas. Faut lui écrire l’adresse.' },
  L01: { ...L, t: 'Elle t’attend à la cabane. Suis les rubans rouges.' },
  E01: { ...E, t: 'Évite la clairière tant que ça brille. Là-haut, ça tire.' },
  H02: { ...H, t: 'Je suis une ombre. Personne me voit.' },
  U01: { ...U, t: 'Elle a pas besoin de te voir. Elle suit les traces.', si: 'le mot « elle » : Werewolf' },
  U02: { ...U, t: 'Sur la roche et dans l’eau, t’en laisses pas.' },
  U03: { ...U, t: 'Au retour, prends le ruisseau. Sinon tu la ramènes ici.', carnet: true },
  SH1: { ...SH, t: 'Les portables, c’est mort. J’ai tout essayé.', si: 'il tousse' }, E03: { ...E, t: 'Il a de la fièvre. Traîne pas trop.', si: 'il parle de Shawn' }, SH3: { ...SH, t: 'Ça va. C’est rien. J’ai juste froid.', si: 'on lui reparle' },
  S04: { ...S, t: 'Tiens, mes deux boules. Ça éblouit. Elle déteste la lumière.' },
  S02: { ...S, t: 'Prends mon étoile, elle éclaire. Et reviens, hein.' }, S03: { ...S, t: 'Ça devait être des vacances.', si: 'on lui reparle' }, L02: { ...L, t: 'J’ai compté les biscuits. Il en reste quatre.', si: 'on lui reparle' }, U04: { ...U, t: 'Dans l’eau, t’en laisses pas. Oublie pas.', si: 'on lui reparle' }, E02: { ...E, t: 'Si ça brille, tu te caches. Si ça claque, tu cours.', si: 'on lui reparle' },
  H03: { ...H, t: 'Route 99, kilomètre 14. Voilà. C’est là qu’on est.', si: 'le panneau est lu' },
  H00: { ...H, t: 'L’adresse d’abord. Le panneau est au bord de la route.', si: 'on part sans avoir lu le panneau' },
  H04: { ...H, t: 'Bon. La cabane, maintenant.', si: 'le mot est écrit' },
  // ── la forêt
  H05: { ...H, t: 'C’est pas un ours, ça.', si: 'les premières traces de Werewolf' },
  H06: { ...H, t: 'Mes pas. Elle va les voir.', si: 'elle trouve la piste' },
  W01: { ...W, t: 'Cache-cache… sauf que cette fois on va jouer avec mes règles…', si: 'première fois qu’elle suit la piste' },
  W04: { ...W, t: 'Ça sent encore chaud.' }, W05: { ...W, t: 'Des petits pas. Tout petits.' }, W06: { ...W, t: 'Où t’es passée ?', si: 'la piste s’arrête' }, W07: { ...W, t: 'Arrête de tourner.', si: 'on lui tourne autour' }, W08: { ...W, t: 'Sors. Je sais que t’es là.', si: 'on reste caché trop longtemps' }, W09: { ...W, t: 'Trouvée.', si: 'elle tire Shoda de sa cachette' },
  H07b: { ...H, t: 'En haut. Elle est dans les arbres.', si: 'de la neige tombe des branches' },
  H07c: { ...H, t: 'Les rubans s’arrêtent là. Quelqu’un les a déplacés.', si: 'au bout des rubans : un mur de troncs' },
  H07f: { ...H, t: 'C’est attaché serré. Faut une lame.', si: 'la corde qui ferme le passage' },
  H07g: { ...H, t: 'Une hachette toute propre. Quelqu’un vit ici.', si: 'elle arrache la hachette de la souche' },
  H07d: { ...H, t: 'Elle a peur de quelque chose, elle aussi.', si: 'Werewolf fait demi-tour devant la clairière' },
  H07e: { ...H, t: 'La corde ! Elle a entendu. Vite, vite.', si: 'pendue par un pied au premier collet' },
  W10: { ...W, t: 'ENFIN UNE PERSONNE QUI VEUT BIEN JOUER AVEC MOI !!', si: 'elle vient de jeter Shoda par terre' }, W11: { ...W, t: 'Relève-toi. Sinon c’est pas drôle.', si: 'elle attend' }, W12: { ...W, t: 'Encore. Cours encore.', si: 'elle attend' }, W14: { ...W, t: 'MES YEUX !', si: 'une boule de Simon l’éblouit' },
  // ── la clairière
  H07: { ...H, t: 'Ça brille, là-haut. Pas bouger.', si: 'premier éclat de la lunette' },
  H08: { ...H, t: 'Ça recharge. Maintenant.', si: 'premier clic du fusil' },
  H09: { ...H, t: 'Des tas de neige tout ronds. Bizarre.', si: 'premier piège vu de près' },
  // ── la cabane
  H10: { ...H, t: 'Fen ! T’as un pansement neuf, dis donc.', si: 'on arrive à la cabane' },
  H11: { ...H, t: 'Tiens. Tu cours à l’école et tu donnes ça.' },
  H12: { ...H, t: 'Le mot ! Reste là, Fen. Bouge pas, je reviens.', si: 'un tir, une bourrasque : le mot s’envole' },
  // ── la grotte
  H13: { ...H, t: 'Dans une grotte. Évidemment.' },
  H14: { ...H, t: 'Ça pue le chien mouillé.', si: 'au fond' },
  H15: { ...H, t: 'Je l’ai.', si: 'le mot est ramassé' },
  H16: { ...H, t: 'Elle rentre. Elle rentre chez elle.', si: 'des pas dans l’entrée' },
  W02: { ...W, t: 'Quel honneur… de me ramener de la nourriture en bon état…', si: 'elle renifle devant la cachette' },
  // ── la cabane, vide
  H17: { ...H, t: 'Fen ? J’ai le mot.' }, H18: { ...H, t: 'Du sang. Y a personne.', si: 'devant la cabane vide' }, H19: { ...H, t: 'On l’a traînée. C’est pas une louve, ça.' }, H19b: { ...H, t: 'Ça part dans le bois. Je suis obligée.', si: 'la lampe de la cabane s’éteint' },
  // ── le bois d’∆iden
  H40: { ...H, t: 'Des cordes, des fosses… C’est chez elle, ici.', si: 'le camp d’∆iden' }, H41: { ...H, t: 'Fen ! Bouge pas. Je t’ouvre.', si: 'Fen est dans une cage' }, H42: { ...H, t: 'C’est fini. T’es dehors.' }, H43: { ...H, t: 'Le mot. Tu cours, et tu t’arrêtes pas.' },
  W03: { ...W, t: 'VOUS !!!', si: 'elle tombe d’un arbre, entre les deux' },
  // ── le lac et le retour
  H44: { ...H, t: 'Le lac. Cours. Le lac !' },
  H20: { ...H, t: 'La glace. Elle est trop lourde pour la glace.' },
  H21: { ...H, t: 'Le ruisseau part d’ici.', si: 'de l’autre côté du lac' },
  H22: { ...H, t: 'J’ai laissé des traces jusqu’ici…', si: 'elle remet le pied dans la neige' },
  H23: { ...H, t: 'Elle est ressortie.', si: 'un hurlement, derrière' },
  H24: { ...H, t: 'Moi, j’ai le kilomètre.', si: 'elle lit sa moitié du mot' }, H25: { ...H, t: 'Fen, elle a que « route 99 ».' },
  // ── les fins
  S10: { ...S, t: 'T’es revenue ! Alors ? Fen est partie ?' }, H30: { ...H, t: 'Oui.' }, L10: { ...L, t: 'Avec le mot ?' }, H31: { ...H, t: 'Avec la moitié du mot.', si: 'elle sort l’autre moitié de sa poche' },
  U10: { ...U, t: 'Shoda. T’es rentrée par où ?' }, H32: { ...H, t: 'Par la forêt.', si: 'fin « traces »' }, H33: { ...H, t: 'Par le ruisseau.', si: 'fin « hiver »' },
  W13: { ...W, t: 'Cache-cache, c’est fini.', si: 'son œil, derrière la vitre' }, H34: { ...H, t: 'C’est moi qu’elle veut. Bougez pas.' }, S13: { ...S, t: 'Non. Non, Shoda, reste là !' }, S14: { ...S, t: 'SHODA !!', si: 'de la porte du bus' },
  E10: { ...E, t: 'Alors on attend.' }, S11: { ...S, t: 'La route 99… elle est longue ?', si: '5 janvier' }, L11: { ...L, t: 'Deux cents kilomètres.', si: '5 janvier' },
  SH2: { ...SH, t: 'J’ai plus froid, là. C’est bizarre.', si: '9 janvier' }, E11: { ...E, t: 'Shawn. Garde les yeux ouverts.', si: '9 janvier' }, U11: { ...U, t: 'Il répond plus.', si: '12 janvier' },
  HY1: { ...HY, t: 'Shawn. Viens, fiston.', si: 'quelqu’un de très grand ouvre la porte du bus' }, S15: { ...S, t: 'Faut l’emmener à l’hôpital.' }, HY2: { ...HY, t: 'Un hôpital, c’est loin. Moi, je suis là.' }, HY3: { ...HY, t: 'Je vais te réparer ça.' },
};
export const CARTONS = [['Une route de montagne.', 'Nuit du 3 janvier.'], ['Les bus sont coincés depuis treize jours.', 'Personne ne sait où ils sont.']];
export const CARTONS_FIN = {
  traces: [['Au matin, Simon n’avait plus d’ombre.', 'Elle est revenue trois nuits plus tard. Elle n’en parle pas.'], ['Fen n’avait que la moitié de l’adresse.', 'Les secours ont trouvé les bus le 13 janvier.'], ['Tout le monde est rentré. Sauf Shawn.', 'Un certain Karl Hyuto a signé pour lui.']],
  hiver: [['Fen n’avait que la moitié de l’adresse.', 'Les secours ont fouillé la route 99 pendant neuf jours.'], ['Ils ont trouvé les bus le 13 janvier.', 'Tout le monde est rentré. Sauf Shawn.'], ['Karl Hyuto a signé le papier.', 'Il a dit qu’il était son père.']],
};
export const OBJECTIFS = {
  panneau: 'Sors lire le panneau de la route', ecris: 'Écris l’adresse sur le mot', foret: 'Suis les rubans rouges jusqu’à la cabane', passage: 'Cherche un passage le long des troncs', hachette: 'Trouve une lame : les rubans repartent à gauche', coupe: 'Coupe la corde du passage', rampe: 'Passe sous les troncs', pied: 'Des coups de pied !', clairiere: 'Traverse la clairière sans te faire viser', donne: 'Donne le mot à Fen',
  mot: 'Rattrape le mot', grotte: 'Trouve le mot au fond de la grotte', cache: 'Cache-toi !', sors: 'Sors sans faire de bruit', fen: 'Rapporte le mot à Fen', sang: 'Suis le sang', cage: 'Ouvre la cage de Fen', lac: 'Cours jusqu’au lac !', bus: 'Rentre au bus', degage: 'Dégage-toi du piège !', corde: 'Coupe la corde !', remonte: 'Remonte !',
};
export const LETTRES = {
  panneau: { titre: 'Un panneau à moitié sous la neige', l: ['ROUTE 99', 'COL DES SAPINS', 'km 14'] },
  mot: { titre: 'Le mot', l: ['Les bus sont ici :', 'route 99, km 14.', 'On est vivants.', 'Venez vite.', '', 'Shoda'] },
  moitie: { titre: 'La moitié du mot', coupe: true, l: ['', 'km 14.', '', 'Venez vite.', '', 'Shoda'] },
  carnet: { titre: 'Un carnet gelé', l: ['Troisième nuit.', 'Elle suit mes pas.', 'J’ai marché dans', 'le ruisseau, elle est', 'passée sans me voir.', '', 'Demain je rentre.'] },
};
// ce qui reste dans le carnet, page « Ce que je sais »
export const INDICES = { traces: 'Werewolf suit les pas dans la neige.', ruisseau: 'Dans l’eau et sur la roche, on ne laisse pas de traces.', lunette: 'Quand la lunette s’éteint, ∆iden recharge.', pieges: 'Les tas de neige tout ronds cachent des pièges.', carnet: 'Un randonneur est mort dans la grotte.', glace: 'La glace du lac ne porte pas Werewolf.',
  fosse: 'La neige trop lisse cache des trous.',
  arbres: 'De la neige tombe d’un arbre : Werewolf est au-dessus. Change de direction.', jets: 'Werewolf lance des rochers et des troncs. Elle s’arrête juste avant.', coup: 'Blessée, un deuxième coup me tue. Attendre que ça passe.', boules: 'Les boules de Simon éblouissent Werewolf et ∆iden.', ombre: 'Étoile couverte, accroupie, immobile : je suis presque invisible.', souffle: 'Cachée, retenir mon souffle quand on me renifle.', collet: 'Les cordes attrapent un pied. Couper, vite.', fils: 'Un fil tendu : l’enjamber accroupie, lentement.', aiden: '∆iden vient au moindre bruit. Ses lunettes brillent dans le noir.' };
export const AIDES = { loup: 'Marche sur la roche ou dans l’eau : elle perd ta trace.', bond: 'De la neige tombe d’un arbre ? Change de direction.', pierre: 'Elle s’arrête avant de lancer. Mets-toi derrière un arbre.', tronc: 'Elle s’arrête avant de lancer. Change de côté.', tir: 'Avance seulement quand la lunette s’éteint.', hache: 'Couvre l’étoile et baisse-toi : ∆iden ne te voit presque plus.', fosse: 'La neige trop lisse cache des trous. Contourne-la.', piege: 'Contourne les tas de neige tout ronds.', glace: 'Ne t’arrête pas sur la glace.', trouvee: 'Retiens ton souffle quand elle renifle.' };
export let NOTE_AGETHA = 'Normalement, Fen part avec le mot entier. Les secours arrivent le 9, et Shawn guérit. — A.';
export const NOTES_AGETHA = { hiver: NOTE_AGETHA, traces: NOTE_AGETHA };
export const choisitNote = id => { NOTE_AGETHA = NOTES_AGETHA[id] || NOTE_AGETHA; };
export const FINS = { traces: 'Cache-cache', hiver: 'La moitié de l’adresse' };
