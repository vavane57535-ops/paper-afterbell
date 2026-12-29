// Tout ce qui se lit et s'entend. Une règle : quelqu'un qui ne connaît pas l'histoire doit comprendre du premier coup.
// {seul|à plusieurs} choisit la bonne moitié ; ['texte', { simon: '…' }] change la phrase quand on joue ce héros, seul ; <n> est remplacé par une valeur ; (E) devient la vraie touche du joueur.

// ── qui parle ──
export const QUI = {
  agetha: { nom: 'Agetha', talkie: 1 }, fausse: { nom: 'Agetha', talkie: 1, r: .84 }, grace: { nom: 'Haut-parleur', echo: .6 }, hyuto: { nom: 'Haut-parleur · Karl Hyuto', echo: .6 }, poste: { nom: 'Autoradio', v: .8 }, narr: { nom: '' }, inconnu: { nom: 'Voix inconnue', talkie: 1, r: .7 }
};

// ── objectifs ── t : quoi faire ; d : où, et comment ; h : indices, du plus léger au plus clair ; att : secondes avant le premier indice
export const OBJ = {}; const obj = o => Object.assign(OBJ, o);
// ── radio ── de : qui parle ; l : les phrases ; u : passe devant tout le reste
export const RAD = {}; const rad = o => Object.assign(RAD, o);
// ── papiers ──
export const NOTES = {}; const notes = o => Object.assign(NOTES, o);

// ═══ Prologue ═══
rad({ prologue: { de: 'narr', l: [
  'Cette école a été construite pour une seule élève. Alice.',
  'Alice n\'était pas méchante. Mais elle portait un collier maudit. Et dans ce collier, il y avait des voix.',
  'Les voix lui ordonnaient de tuer. Alors, la nuit, elle tuait.',
  'L\'hiver dernier, Simon, Usayuko, Ashura et leurs amis ont brisé le collier. Alice est redevenue elle-même.',
  'Mais il en est resté six fragments, perdus dans la vallée.',
  'Cette nuit, les fragments se sont réveillés. Ils ont ramené Alice ici, dans son ancienne chambre. Et quelqu\'un a ouvert la porte.'
] } });

// ═══ L'école ═══
obj({
  ec_talkie: { t: 'Prendre le talkie-walkie', d: 'Il grésille sur une table, juste devant toi. Approche-toi et appuie sur (E).', h: ['Le talkie-walkie est posé sur une table de la classe. Suis le repère rouge.'], att: 25 },
  ec_cle: { t: 'Trouver la clé du bureau de la direction', d: 'Le gardien de nuit l\'avait sur lui. Il était aux cuisines, à l\'autre bout du couloir.', h: ['Le repère rouge t\'indique toujours le chemin. Le gardien est dans les cuisines, derrière la cantine.', 'Si le Bélier est dans le couloir, entre dans une salle ou dans un casier et attends que la lumière jaune s\'éloigne.', 'Tu peux avancer en t\'accroupissant avec (CTRL). On fait beaucoup moins de bruit.'] },
  ec_bureau: { t: 'Aller au bureau de la direction', d: 'Miss Grace y a laissé une pince coupante. C\'est à côté du grand hall.', h: ['Le bureau est tout près du hall d\'entrée. La clé ouvre ses trois portes.', 'Ne cours pas dans les couloirs. Le Bélier entend courir de très loin.'] },
  ec_pince: { t: 'Prendre la pince coupante', d: 'Elle est sur le bureau de Miss Grace, avec la lettre.', h: ['Lis la lettre, sur le bureau. Et prends la pince.'] },
  ec_chaine: { t: 'Couper la chaîne des grandes portes', d: 'Dans le hall. Maintiens (E). C\'est long et bruyant : assure-toi que le Bélier est loin.', h: ['Les grandes portes sont au bout du hall, au sud. Il faut maintenir la touche jusqu\'au bout.', 'Si le Bélier arrive, lâche la chaîne et cache-toi. Ce que tu as déjà coupé reste coupé.'] },
  ec_grille: { t: 'Fuir par la cour', d: 'Force la grille avec (E) et cours. Il n\'y aura plus d\'avertissement.', h: ['Tout droit, jusqu\'à la grille. Ne te retourne pas.'], att: 12 }
});
rad({
  accueil: { l: ['Allô ? Est-ce que tu m\'entends ? C\'est Agetha.', 'Je suis dans l\'autre monde. Je garde le passage fermé pour qu\'Alice ne puisse pas sortir de la vallée. Donc je ne peux pas venir {te chercher|vous chercher}.', 'L\'école a été évacuée ce soir. Personne n\'a vu {que tu étais|que vous étiez} encore dedans.', 'Il faut sortir. Les grandes portes sont enchaînées, mais il y a une pince coupante dans le bureau de la direction.', 'Pour ouvrir ce bureau, il faut la clé du gardien. Il était aux cuisines. Je {t\'|vous }affiche le chemin.'] },
  belier: { m: 'belier', l: ['Stop. Tu vois cette lumière jaune, au bout du couloir ? Ce n\'est pas une lampe. C\'est son œil.', 'C\'est le Bélier Noir, le surveillant de l\'école. Le jour, il protège les élèves. La nuit, il fait respecter le couvre-feu. Même ce soir.', 'S\'il {te trouve|vous trouve}, il avertit. Une fois. Deux fois. La troisième fois, il n\'avertit plus.', 'Il voit mal, mais il entend tout. Accroupis-toi pour marcher sans bruit, et cache-toi dans les casiers.'] },
  belier1: { l: ['Ça, c\'était le premier avertissement. Il {t\'en|vous en} reste un.'] },
  belier2: { l: ['Deuxième avertissement. Maintenant, s\'il {te|vous} voit, il attaque. Ne le croise plus.'] },
  cle: { l: ['Tu as la clé ? Bien. Le bureau est à côté du hall. Refais le chemin sans courir.'] },
  bureau: { l: ['Lis la lettre sur le bureau. C\'est Miss Grace qui l\'a laissée. C\'est elle qui dirigeait l\'école, avant.'] },
  pince: { l: ['Voilà. Maintenant les grandes portes du hall. La chaîne va faire du bruit, et il va venir. Prépare-toi à te cacher.'] },
  telephone: { l: ['Le téléphone sonne ? Il n\'y a plus de ligne depuis des heures. Rien ne {t\'|vous }oblige à répondre.'] },
  appel0: { de: 'inconnu', l: ['Je te vois.'] }, appel1: { de: 'inconnu', l: ['Un, deux, trois… je compte tes pas.'] }, appel2: { de: 'inconnu', l: ['Pourquoi tu marches si vite ?'] }, appel3: { de: 'inconnu', l: ['Il y a quelqu\'un derrière toi.'] }, appel4: { de: 'inconnu', l: ['Il fait froid, ici. Viens me chercher.'] }, appel5: { de: 'inconnu', l: ['Je suis plus près que tout à l\'heure.'] },
  annonce: { de: 'grace', jette: 1, l: ['Ceci est un message enregistré. Évacuation immédiate. La porte d\'Alice est ouverte. Je répète. La porte d\'Alice est ouverte.'] }
});
notes({
  feuille: { titre: 'Consigne d\'évacuation', x: 'Évacuation de l\'école\n\nSi vous lisez cette feuille, c\'est que les bus sont partis sans vous. Ne criez pas. Ne courez pas.\n\nLe Bélier Noir fait encore sa ronde dans les couloirs. Son œil jaune ressemble à une lampe. Restez hors de sa lumière.\n\nLa clé du bureau de la direction est sur le gardien. Il était aux cuisines.', de: 'La direction' },
  grace: { titre: 'La lettre de Miss Grace', x: 'Je vous dois la vérité.\n\nCette école n\'a jamais servi à enseigner. Elle a été construite pour enfermer Alice, et pour que le monde l\'oublie.\n\nSon collier la forçait à tuer. Vous l\'avez brisé. Mais il reste six fragments, et ce soir ils veulent se retrouver autour de son cou.\n\nJ\'ai marqué sur la carte l\'endroit où chacun est tombé. Trouvez-les avant elle.', de: 'Miss Grace, ancienne directrice' },
  chambre: { titre: 'Un dessin dans la chambre d\'Alice', x: 'Un, deux, trois, je compte vos pas.\nQuatre, cinq, six, vous n\'irez pas.\n\n(Le dessin montre l\'école. Six petites croix rouges sont dessinées autour.)', de: 'Alice' }
});

// ═══ La vallée ═══
obj({
  va_van: { t: 'Prendre la camionnette du gardien', d: 'Elle est garée devant la grille de l\'école. Monte avec (E). La vallée est trop grande pour marcher.', h: ['La camionnette est juste devant l\'école. Le bandeau, en haut de l\'écran, t\'indique la direction.'], att: 50 },
  va_hopital: { t: 'Aller à l\'hôpital abandonné', d: 'Au nord-est, tout en haut de la route. Le Sourire y a gardé ses victimes.', h: ['Déplie la carte avec (TAB). L\'hôpital est entouré en rouge, et la route est tracée en pointillés.', 'Suis le losange rouge, en haut de l\'écran. C\'est la direction de l\'hôpital.'] },
  va_ferme: { t: 'Aller à la ferme de Daniel', d: 'À l\'ouest de la vallée, derrière le champ de maïs.', h: ['La ferme est à l\'ouest. La carte montre la route avec (TAB).', 'Prends la route qui longe la station-service, puis remonte vers les champs.'] },
  va_foret: { t: 'Entrer dans la forêt profonde', d: 'À l\'ouest, au bout du chemin du garde-chasse. La lanterne te protégera.', h: ['Le chemin de la forêt part de la route, à l\'ouest, après la scierie.', 'Il y a une cabane juste avant la forêt. Tu peux y allumer une lanterne pour souffler.'] },
  va_montagne: { t: 'Monter à la montagne', d: 'Tout au nord. Tu as la clé de la barrière du col.', h: ['La barrière du col est au nord, après le tunnel.', 'Passe par la route du nord. Sur la carte, c\'est écrit « Col fermé ».'] },
  va_labo: { t: 'Entrer dans le bunker', d: 'Au nord-ouest, dans la forêt. Le badge ouvre la porte blindée.', h: ['Le bunker est au nord-ouest. Sur la carte, c\'est écrit « Blockhaus ».'] },
  va_abysses: { t: 'Descendre dans le vieux puits', d: 'Au sud-est, derrière le cimetière. Attache la corde et descends.', h: ['Le vieux puits est au sud-est, un peu plus loin que le cimetière.'] },
  va_lanterne: { t: 'Prendre la lanterne dans l\'église', d: 'Au Bourg, à l\'est. Dans la forêt, une lampe de poche ne suffit pas : il faut une vraie flamme.', h: ['L\'église est au centre du Bourg, à l\'est de la vallée. Entre par la grande porte.', 'La lanterne est posée au fond de l\'église, près des poupées.'] },
  va_clef: { t: 'Prendre la clé du col à l\'arrêt de bus', d: 'L\'arrêt est juste à côté de l\'école. Quelqu\'un est assis sur le banc. Approche sans faire de bruit.', h: ['L\'arrêt de bus est au sud, tout près de l\'école.', 'La clé est par terre, à ses pieds. Accroupis-toi avec (CTRL) pour t\'approcher, et repars aussitôt.'] },
  va_badge: { t: 'Trouver un badge au camp militaire', d: 'Au centre de la vallée. Fouille l\'officier : son badge ouvre le bunker.', h: ['Le camp militaire est au milieu de la vallée, entouré de barrières.', 'L\'officier est allongé entre les tentes. Maintiens (E) pour le fouiller.'] },
  va_corde: { t: 'Prendre la corde à la scierie', d: 'À l\'ouest. Il faut une longue corde pour descendre dans le puits.', h: ['La scierie est à l\'ouest, avant la forêt.', 'Le rouleau de corde est à l\'intérieur, près de l\'établi. La scie va se mettre en marche : prends la corde et sors vite.'] },
  va_fin: { t: 'Rapporter les six fragments à l\'école', d: 'Alice y retourne aussi. C\'est dans sa chambre que tout doit finir.', h: ['L\'école est au sud. Passe par la grande grille.'] },
  va_abri: { t: 'Rejoindre une lumière. Vite.', d: 'Alice te poursuit. Fonce jusqu\'à la lanterne marquée en rouge et allume-la : elle n\'entre pas dans la lumière.', h: [], att: 999 }
});
rad({
  dehors: { l: ['{Tu es dehors|Vous êtes dehors}. Bien joué.', 'La camionnette du gardien est toujours là. Prends-la : la vallée est grande, et à pied, elle {te|vous} rattrape.'] },
  pacte: { l: ['Bon. Maintenant que {tu roules|vous roulez}, je t\'explique tout.', 'Le collier est revenu tout seul au cou d\'Alice. Mais il lui manque six morceaux. Six fragments, tombés dans la vallée.', 'Tant qu\'il est incomplet, une partie d\'elle lutte encore. S\'il se complète, il n\'y aura plus d\'Alice du tout.', 'Le plan est simple. On ramasse les six fragments avant elle. Et on les brise dans sa chambre, tous ensemble. À ce moment-là, le collier n\'aura plus de force, et on pourra le lui arracher.'] },
  memoire: { l: ['Autre chose. Ces fragments ont de la mémoire.', 'Chacun est tombé là où quelqu\'un a vécu une nuit horrible. Et il rejoue cette nuit, en boucle.', 'Donc les monstres que {tu vas|vous allez} croiser sont des souvenirs. Ce sont des choses qui se sont vraiment passées. Mais elles peuvent {te|vous} tuer quand même.'] },
  alice: { m: 'alice', l: ['Et il y a Alice. Elle {te|vous} suit déjà, de loin.', 'Quand on ne la regarde pas, elle approche. Mais si on la fixe trop longtemps, elle se met en colère. Un coup d\'œil, et on s\'éloigne.', 'Elle déteste la lumière. Dans la vallée, il y a quatre lanternes à allumer. Près d\'une lanterne allumée, elle ne peut rien faire.'] },
  regle: { l: ['Dernière chose, et c\'est important. Je ne te demanderai jamais d\'éteindre ta lampe.', 'Si un jour ma voix te le demande, ce n\'est pas moi. N\'obéis pas.'] },
  abri: { l: ['Voilà une lanterne. Allume-la. Tu peux souffler ici, et si ça tourne mal, {tu repartiras|vous repartirez} de cet endroit.'] },
  carte: { l: ['La carte de Miss Grace montre les six endroits. Déplie-la avec la touche Tab, et choisis où aller avec les chiffres.'] },
  r_hopital: { l: ['Pendant qu\'on roule, je te raconte l\'hôpital. Mai 2025. Des élèves disparaissaient, un par un. Onze, à la fin.', 'Celui qui les enlevait se faisait appeler le Sourire. Il laissait des énigmes pour s\'amuser. La première menait à cet hôpital.', ['Simon y est allé. Il a trouvé un téléphone qui sonnait, enterré sous une montagne de squelettes. Et il a décroché.', { simon: 'Tu te souviens ? Tu y es allé. Il y avait un téléphone qui sonnait, sous une montagne de squelettes. Et tu as décroché.' }], 'Le fragment rejoue cette nuit-là. Il va falloir décrocher, {toi aussi|vous aussi}.'] },
  r_ferme: { l: [['La ferme, c\'est chez Daniel. C\'est là qu\'Alice habitait, depuis qu\'elle était guérie.', { daniel: 'La ferme, tu connais. C\'est chez toi. C\'est là qu\'Alice habitait, depuis qu\'elle était guérie.' }], ['Cet été, l\'armée a voulu la capturer. Ils ont pris le contrôle de Simon. Ils lui ont donné une hache, et ils l\'ont envoyé la chercher.', { simon: 'Cet été, l\'armée a voulu la capturer. Ils ont pris le contrôle de ta tête, Simon. Ils t\'ont donné une hache, et ils t\'ont envoyé la chercher. Je sais que tu ne t\'en souviens pas.' }], ['Daniel a refusé de parler. Une grenade l\'a aveuglé, et il n\'a toujours rien dit. Le fragment rejoue cette nuit-là.', { daniel: 'Tu as refusé de parler. Une grenade t\'a aveuglé, et tu n\'as toujours rien dit. Le fragment rejoue cette nuit-là.' }]] },
  r_foret: { l: ['La forêt profonde, maintenant. Février 2025. Des élèves et deux professeures y sont restés coincés toute une nuit.', 'L\'une d\'elles, Miss Locky, a entendu son petit garçon l\'appeler dans le noir. Alors elle a couru, et elle l\'a pris dans ses bras.', 'Sauf que son fils était resté à l\'école, bien au chaud.', 'Une chose vit dans ces bois. Elle imite la voix des gens qu\'on aime. On l\'appelle l\'Entité. La lumière la brûle.'] },
  r_montagne: { l: ['La montagne. Décembre 2024, le voyage au ski. Alice avait crevé les pneus des trois bus. Toute la classe s\'est retrouvée coincée dans la neige.', 'Quelque chose chassait dans la forêt. Un loup géant, qui suit les gens à l\'odeur. Les élèves l\'appelaient le Werewolf.', 'Et il y avait Aiden, une chasseuse qui ne parle pas. Elle avait posé des pièges partout. Koshi et Nolan ne sont jamais redescendus.'] },
  r_labo: { l: ['Le bunker appartenait à Karl Hyuto. Un savant. Il voulait vaincre la mort.', ['En mars 2025, un garçon est mort. Il s\'appelait Shawn. Hyuto a pris son corps et il l\'a ramené à la vie. Celui qui s\'est réveillé s\'appelait Ashura.', { ashura: 'En mars 2025, un garçon est mort. Il s\'appelait Shawn. Hyuto a pris son corps et il l\'a ramené à la vie. Tu connais la suite, Ashura. C\'est toi qui t\'es réveillé.' }], 'Il y a eu d\'autres essais avant lui. Ceux qui ont raté sont encore en bas.'] },
  r_abysses: { l: ['Le dernier, c\'est le pire. Le puits descend jusqu\'aux Abysses.', 'C\'est là qu\'habite Yiero. Un démon aux six yeux. Toutes les voix du collier lui appartiennent. C\'est lui qui parlait dans la tête d\'Alice.', 'Et je crois que c\'est lui qui a fait ouvrir la porte, ce soir.'] },
  faux: { de: 'fausse', u: 1, l: ['Ici Agetha. Alice est juste à côté. Éteins ta lampe. Vite.'] },
  faux_non: { de: 'fausse', u: 1, l: ['Dommage.'] },
  faux_vrai: { u: 1, l: ['Allô ? Allô ? Ce n\'était pas moi ! Je n\'arrivais plus à parler. Dis-moi que ta lampe est allumée.'] },
  traque: { u: 1, l: ['Elle arrive par la route, derrière {toi|vous} ! Fonce jusqu\'à la prochaine lumière, je {te|vous} guide !'] },
  traque_ok: { l: ['C\'est bon. Elle ne peut pas entrer dans la lumière. Respire.', 'Elle devient plus forte à chaque fragment. C\'est normal : elle les sent sur {toi|vous}.'] },
  s_hopital: { l: ['{Tu as|Vous avez} le fragment du Sourire. Personne n\'a jamais su qui c\'était. Personne n\'a vu son vrai visage.', 'Garde bien le fragment. Et s\'il te parle, n\'écoute pas.'] },
  s_ferme: { l: [['Pour finir l\'histoire : cette nuit-là, Simon a levé sa hache sur Daniel. Et son bras s\'est arrêté tout seul. Une partie de lui résistait.', { simon: 'Je te dis la fin de l\'histoire. Cette nuit-là, tu as levé ta hache sur Daniel. Et ton bras s\'est arrêté tout seul. Une partie de toi résistait.', daniel: 'Tu te souviens de la fin ? Simon a levé sa hache sur toi. Et son bras s\'est arrêté tout seul. Une partie de lui résistait.' }], 'C\'est pour ça que je crois qu\'on peut encore sauver Alice.'] },
  s_foret: { l: ['Miss Locky a survécu, cette nuit-là. De justesse. Elle a couru jusqu\'aux lanternes de la ferme, et la chose s\'est brûlée à un pas d\'elle.'] },
  s_montagne: { l: ['Les secours sont arrivés le 9 janvier. Presque trois semaines dans la neige. Pour Koshi et Nolan, c\'était trop tard.'] },
  s_labo: { l: [['Quand Ashura s\'est réveillé, Hyuto lui a dit : je suis ton père. Il lui a menti dès la première phrase.', { ashura: 'Quand tu t\'es réveillé, Hyuto t\'a dit : je suis ton père. Il t\'a menti dès la première phrase.' }]] },
  s_abysses: { l: ['{Tu as|Vous avez} vu Yiero, et {tu respires|vous respirez} encore. Ça n\'arrive pas souvent.'] },
  six: { l: ['Six fragments. On les a tous. Alice le sait. Elle rentre à l\'école, dans sa chambre. Elle {t\'|vous }attend.', 'Rejoins-la. On va finir ce qu\'on a commencé cet hiver.'] },
  poste1: { de: 'poste', l: ['La préfecture demande aux habitants de la vallée de rester chez eux. N\'ouvrez à personne. Même à quelqu\'un que vous connaissez.'] },
  poste2: { de: 'poste', l: ['Une jeune fille aux cheveux noirs a été vue au bord de la route. Ne vous arrêtez pas. Je répète, ne vous arrêtez pas.'] },
  emetteur: { l: ['Bien vu, l\'émetteur ! Je capte mieux. Maintenant je peux montrer où est Alice. Regarde ta carte.'] },
  cloche: { l: ['La cloche ! Ça lui fait mal aux oreilles. Elle s\'éloigne. Profites-en, ça ne durera pas.'] },
  courant: { l: ['Le courant est revenu sur la route. Plus de lumière pour {toi|vous}, moins d\'endroits pour elle.'] },
  locky: { m: 'locky', l: ['Ne la réveille pas. C\'est un souvenir de Miss Locky, quand le Sourire la contrôlait. Le moindre bruit la rend folle.', 'La clé est à ses pieds. Prends-la doucement, et recule.'] },
  epouvantails: { l: ['Ces épouvantails sont des gens que le Sourire contrôlait. Ils avancent quand on ne les regarde pas.'] },
  tunnel: { l: ['Il y a quelque chose dans ce tunnel. Garde ta lampe allumée et avance.'] },
  camp: { l: ['L\'armée avait installé un camp pour surveiller l\'école. Plus personne ne répond depuis vingt-deux heures.'] },
  fen: { m: 'fen', l: ['Ne bouge plus. Ça, c\'est un souvenir de Fen. Le Sourire l\'avait transformée en bête de dix mètres. Elle ne regarde pas par ici.'] }
});
notes({
  eglise: { titre: 'Le mot du sacristain', x: 'Nous avons tourné les poupées contre le mur. Depuis, elles ne nous regardent plus.\n\nPrenez la lanterne si vous allez dans la forêt. Une vraie flamme tient la chose à distance. Une lampe de poche ne suffit pas.', de: 'Le sacristain' },
  champ: { titre: 'Une page de carnet, dans le maïs', x: 'Il y a trois épouvantails dans mon champ.\n\nJe n\'en ai planté qu\'un.', de: 'M. Morel' },
  camp: { titre: 'Le rapport du lieutenant', x: '21 h 10. Ordre reçu : ne tirez pas sur la fille. Les balles ne lui font rien.\n\n21 h 40. Le caporal est revenu de patrouille. Il ne parle plus.\n\n21 h 55. Nous étions neuf. J\'ai compté dix hommes dans la tente.\n\nLe badge du bunker est sur moi. S\'il m\'arrive quelque chose, n\'y allez pas.', de: 'Lieutenant Harl' },
  caravane: { titre: 'Écrit au feutre, sur la table', x: 'La télévision s\'allume toute seule la nuit.\nIl y a un homme dedans. Il sourit.\n\nElle n\'est pas branchée.', de: '' },
  maison1: { titre: 'Un mot sur la table de la cuisine', x: 'Mon chéri,\nje suis partie avec les enfants. Ton dîner est dans le four.\n\nSi tu entends marcher à l\'étage, sors tout de suite. Ce n\'est pas nous.', de: '' },
  maison3: { titre: 'Un journal intime', x: 'J\'ai mis un drap sur tous les miroirs de la maison.\n\nCe matin, celui de la chambre n\'avait plus de drap. Mon reflet m\'attendait déjà.', de: '' }
});

// ═══ L'hôpital — mai 2025, le Sourire ═══
obj({
  ho_mot: { t: 'Lire le mot posé à l\'accueil', d: 'Sur le comptoir, juste en face de l\'entrée.', h: ['Le mot est sur le comptoir, au milieu du hall. Suis le repère rouge.'], att: 25 },
  ho_tel: { t: 'Trouver le téléphone qui sonne', d: 'Il est enterré sous un des tas d\'ossements, dans le hall. Fouille-les avec (E).', h: ['Arrête-toi et écoute. Plus la sonnerie est forte, plus le téléphone est près.', 'Une petite lueur bleue clignote sous le bon tas.', 'Il y a six tas dans le hall. Le repère te montre ceux que tu n\'as pas encore fouillés.'] },
  ho_sang: { t: 'Suivre la trace de sang jusqu\'à la chambre <n>', d: 'Un mort est allongé sous un drap. Son bracelet porte le numéro du tiroir. Prends sa main avec (E).', h: ['La trace commence dans le hall et longe le couloir. La chambre, c\'est la <n>.', 'Le corps est sous un drap, au fond de la chambre <n>.'] },
  ho_courant: { t: 'Remettre le courant', d: 'Sans électricité, la morgue reste fermée. Le disjoncteur est au fond, derrière le bloc opératoire.', h: ['Dans le noir, éclaire les patients : ta lampe les arrête. Recule sans les quitter des yeux.', 'Le disjoncteur est un grand levier, sur le mur. Maintiens (E) jusqu\'au bout.'] },
  ho_tiroir: { t: 'Ouvrir le tiroir <n> de la morgue', d: 'C\'est le numéro qui était écrit sur le bracelet. La morgue est au fond, à droite.', h: ['Les numéros sont écrits quand tu regardes un tiroir. Il te faut le <n>, pas un autre.', 'Ouvrir un mauvais tiroir réveille les patients. Cherche bien le <n>.'] },
  ho_eclat: { t: 'Prendre le fragment', d: 'Il est entre les dents du mort. Maintiens (E).', h: ['Le fragment brille en rouge, dans la bouche du mort. Maintiens la touche.'], att: 25 },
  ho_treuil: { t: 'Ouvrir le rideau de fer', d: 'Le levier est au fond de la morgue. Maintiens (E). Le Sourire arrive : il marche, mais il ne s\'arrête jamais.', h: ['Le levier est juste à côté du rideau. Si le Sourire est trop près, fais le tour et reviens : ce qui est levé reste levé.'], att: 30 },
  ho_sortir: { t: 'Sortir par le quai des ambulances', d: 'Juste derrière le rideau.', h: ['Le rideau est ouvert. Sors !'], att: 15 }
});
rad({
  b_hopital: { m: 'patient', l: ['On y est. Avant d\'avancer, il faut que tu saches une chose.', '{Tu vas|Vous allez} croiser des patients au visage tout noir, avec un triangle blanc qui brille. Ce sont les gens que le Sourire contrôlait.', 'Ils bougent seulement quand personne ne les regarde. Alors ne leur tourne pas le dos. Regarde-les, et recule.'] },
  ho_noir: { l: ['Il a coupé le courant ! Dans le noir, il n\'y a que ta lampe qui les arrête. Garde-la sur eux, et trouve le disjoncteur.'] },
  ho_lui: { m: 'sourire', u: 1, l: ['C\'est lui. C\'est le Sourire. Il ne court pas, mais rien ne l\'arrête. Ouvre le rideau de fer et sors de là !'] }
});
notes({
  ho_mot: { titre: 'Un mot sur le comptoir', x: 'Bonsoir, et bienvenue dans mon hôpital !\n\nMes patients sont timides : ils ne bougent que lorsque personne ne les regarde.\n\nJ\'ai rangé votre fragment dans un tiroir de la morgue. Pour savoir lequel, il suffit de répondre au téléphone. Il est dans ce hall, quelque part sous mes anciens patients.\n\nAmusez-vous bien.', de: 'Votre meilleur ennemi souriant =D' },
  ho_infirmiere: { titre: 'Le carnet de l\'infirmière de nuit', x: '23 h 00. Le patient de la chambre 103 sourit depuis trois jours. Il ne dort pas.\n\n23 h 40. J\'ai éteint la lumière pour ne plus voir son visage.\n\n23 h 41. J\'ai rallumé. Il était debout, juste devant moi.\n\nMaintenant, je ne le quitte plus des yeux. Mais je suis très fatiguée.', de: '' },
  ho_registre: { titre: 'Le registre des patients', x: 'Patients arrivés cette année : 31.\nPatients repartis guéris : 0.\n\nPatients comptés ce soir, à minuit : 32.', de: '' },
  ho_bloc: { titre: 'Un compte rendu médical', x: 'Les personnes enlevées ont toutes la même chose : une matière noire sur tout le visage, et un triangle blanc qui s\'allume quand il leur parle.\n\nElles sont vivantes, là-dessous. Elles nous entendent. Mais ce n\'est plus elles qui décident de bouger.', de: 'Elly, infirmier de l\'école' }
});

// ═══ La ferme — août 2026, Simon et l'armée ═══
obj({
  fe_maison: { t: 'Parler à Daniel, dans la maison', d: 'Il s\'est caché dans l\'armoire de sa chambre. Évite Simon, l\'homme à la hache, dans la cour.', h: ['La maison est au bout du chemin. Contourne la cour, Simon coupe du bois au milieu.', 'Dans les blés, si tu t\'accroupis avec (CTRL), Simon ne te voit pas.', 'L\'armoire est dans la dernière pièce de la maison. Approche-toi, Daniel te parlera.'] },
  fe_outils: { t: 'Récupérer la manivelle et le seau de sang', d: 'La manivelle est dans le puits, au milieu de la cour. Le seau est au poulailler, derrière le puits.', h: ['Tu peux commencer par celui que tu veux. Le repère montre le plus proche.', 'Retourne écouter à l\'armoire si tu veux savoir où est Simon. Daniel entend ses pas.', 'La boue rouge colle aux semelles, et Simon suit les traces. Évite-la.'] },
  fe_manivelle: { t: 'Remonter la manivelle du puits', d: 'Le puits est dans la cour. Maintiens (E). La chaîne grince : surveille Simon.', h: ['Si Simon arrive, lâche tout et cache-toi. La chaîne ne redescend pas.'] },
  fe_seau: { t: 'Prendre le seau de sang au poulailler', d: 'Derrière le puits, à côté de la maison.', h: ['Le poulailler est juste derrière le puits. Le seau est par terre.'] },
  fe_fosse: { t: 'Ouvrir la fosse dans la grange', d: 'Le treuil est contre le mur, au fond de la grange. Maintiens (E).', h: ['La grange est à l\'ouest de la cour. Le treuil fait du bruit : Simon va venir voir.'] },
  fe_prendre: { t: 'Prendre le seau de sang', d: 'Il est posé dans la grange. Il va servir à attirer Simon.', h: ['Le seau est par terre, dans la grange, près de l\'entrée.'] },
  fe_verser: { t: 'Percer le seau au milieu de la cour', d: 'Porte-le jusqu\'au repère, puis appuie sur (E). Simon suit toujours le sang.', h: ['Il faut commencer la trace loin du trou, sinon Simon ne la verra pas.'] },
  fe_trace: { t: 'Faire couler le sang jusqu\'à la fosse', d: 'Marche jusqu\'au trou, dans la grange. Ne traîne pas : le seau se vide.', h: ['Va tout droit vers la grange, jusqu\'au bord du trou.'], att: 15 },
  fe_attendre: { t: 'Se cacher et attendre Simon', d: 'Il suit la trace de sang. Éloigne-toi du trou et ne fais plus de bruit.', h: ['Ne bouge plus. Il va venir tout seul jusqu\'au trou.'], att: 30 },
  fe_eclat: { t: 'Prendre le fragment', d: 'Il est tombé du cou de Simon, au bord de la fosse.', h: ['Le fragment brille en rouge, juste à côté du trou.'], att: 25 },
  fe_fuir: { t: 'Quitter la ferme', d: 'Les lanternes se sont éteintes, l\'Entité arrive. Si tu entends la voix de Daniel, ce n\'est pas lui.', h: ['Reprends le chemin de l\'entrée, à l\'est. Ne va pas vers la voix.'], att: 20 }
});
rad({
  b_ferme: { m: 'traqueur', l: [['Voilà la ferme. Tu entends la hache ? C\'est Simon. Enfin, c\'est ce que l\'armée a fait de lui.', { simon: 'Voilà la ferme. Tu entends la hache ? C\'est toi, Simon. C\'est ce que l\'armée avait fait de toi, l\'été dernier.' }], 'Il suit le sang et la boue, le nez au sol. Ne marche pas dans la boue rouge.', ['Daniel est caché dans la maison. Va lui parler. Il aura une idée.', { daniel: 'Dans la maison, il y a ton propre souvenir, Daniel. Toi, cette nuit-là, caché dans l\'armoire. Va écouter ce que tu disais.' }]] },
  fe_plan: { l: ['Une fosse. Bien. On ne lui fait pas de mal, on le bloque. Il te faut la manivelle et le seau.'] },
  fe_lui: { l: ['Le fragment était accroché à son cou. C\'est lui qui obligeait ce souvenir à recommencer. Prends-le.'] },
  fe_entite: { m: 'entite', u: 1, l: ['Les lanternes ! Elles protégeaient la ferme de ce qui vit dans la forêt !', 'Ça imite les voix. Ça va prendre celle de Daniel. Ne l\'écoute pas, cours !'] }
});
notes({
  fe_lettre: { titre: 'La lettre de Daniel', x: 'Simon est revenu ce soir. Mais ce n\'est plus lui.\n\nL\'armée lui a mis une hache dans les mains et un ordre dans la tête : retrouver Alice. Il ne me reconnaît pas.\n\nIl suit le sang et la boue, comme un chien. Dans les blés, si vous restez accroupis, il ne vous verra pas.\n\nNe lui faites pas de mal. C\'est mon ami.', de: 'Daniel' },
  fe_lanternes: { titre: 'Un mot cloué dans la grange', x: 'IL FAUT QUE LES LANTERNES RESTENT ALLUMÉES TOUTE LA NUIT.\n\nIl y a une chose dans la forêt d\'à côté. Elle prend la voix des gens pour qu\'on lui ouvre. Elle a déjà volé la mienne.\n\nLa lumière la brûle. Tant que les lanternes sont allumées, elle ne peut pas entrer ici.', de: 'Daniel' }
});

// ═══ La forêt — février 2025, l'Entité ═══
obj({
  fo_gris: { t: 'Allumer les trois lanternes · <n>/3', d: 'Elles sont près de toi, dans la forêt. Maintiens (E) pour les allumer. Leur flamme repousse l\'Entité.', h: ['Le repère rouge montre la lanterne éteinte la plus proche.', 'Reste près d\'une lanterne allumée si tu entends une voix : l\'Entité ne peut pas entrer dans la lumière.'] },
  fo_pre: { t: 'Traverser le pré sans te retourner', d: 'Tout droit, vers le nord. Quelqu\'un va te parler dans ton dos. Ne regarde surtout pas derrière toi.', h: ['Marche tout droit vers le repère. Si tu te retournes, elle t\'attrape.'], att: 40 },
  fo_feu: { t: 'Prendre une flamme au campement', d: 'Un feu brûle encore, un peu plus loin. Prends-en un peu avec (E).', h: ['Le campement est droit devant. On voit sa lumière entre les arbres.'] },
  fo_porter: { t: 'Porter la flamme aux trois dernières lanternes · <n>/3', d: 'Marche, ne cours pas : en courant, la flamme s\'éteint.', h: ['Si ta flamme s\'éteint, retourne en prendre au campement ou à une lanterne déjà allumée.', 'Tant que tu tiens la flamme, l\'Entité ne peut pas te toucher. Elle attend que ça s\'éteigne.'] },
  fo_eclat: { t: 'Prendre le fragment dans la clairière', d: 'Au nord, au milieu du cercle de poupées.', h: ['La clairière est tout au nord. Le passage vient de s\'ouvrir.'] },
  fo_fuir: { t: 'COURIR jusqu\'à l\'entrée de la forêt', d: 'Toutes les flammes s\'éteignent. Suis les lueurs rouges, vers le sud, et ne t\'arrête pas.', h: ['Suis les lueurs rouges !'], att: 12 }
});
rad({
  b_foret: { m: 'entite', l: ['Ici, il y a une seule règle. Si tu entends quelqu\'un que tu connais t\'appeler, ne réponds pas, et ne va pas vers la voix.', 'L\'Entité a peur du feu. Allume les lanternes et reste près des flammes.'] },
  fo_sosie: { l: ['Attends. Il y a quelqu\'un devant toi ? Regarde bien comment il marche. Ne le suis pas.'] },
  fo_pre: { l: ['Écoute-moi bien. Dans ce pré, elle va marcher juste derrière toi, et te parler.', 'Elle attaque quand on la regarde. Alors ne te retourne pas. Quoi qu\'elle dise.'] },
  fo_porter: { l: ['Tu portes du feu, elle ne peut pas te toucher. Mais ne cours pas, sinon ça s\'éteint.'] }
});
notes({
  fo_regles: { titre: 'L\'écriteau du garde-chasse', x: 'DANGER\n\n1. N\'entrez pas ici après 23 heures.\n2. Si quelqu\'un vous appelle, vérifiez d\'abord qu\'il n\'est pas à côté de vous.\n3. Dans le pré, ne vous retournez pas.\n4. Restez près d\'une flamme : la chose déteste la lumière.\n5. Ne courez pas avec du feu, il s\'éteint.', de: 'Le garde-chasse' },
  fo_fox: { titre: 'Le témoignage de Miss Fox', x: 'On s\'était cachées dans un arbre. Locky a entendu son fils l\'appeler. « Maman, où es-tu ? J\'ai si peur dans le noir. »\n\nJe lui ai dit que c\'était impossible. Que Maël était resté à l\'école. Elle est descendue quand même.\n\nElle l\'a serré contre elle. Moi, je voyais son visage, par-dessus l\'épaule de Locky. Il souriait. Et le sourire continuait de s\'agrandir.', de: 'Miss Fox' },
  fo_soldat: { titre: 'La lettre d\'un soldat', x: 'J\'ai vu ma mère entre les arbres. Elle est morte quand j\'avais neuf ans.\n\nC\'était sa voix. C\'était son visage. Mais elle avait beaucoup trop de dents.', de: '' }
});

// ═══ La montagne — décembre 2024, le voyage au ski ═══
obj({
  mo_cabane: { t: 'Atteindre la cabane de la chasseuse', d: 'Suis les triangles blancs. Son carnet dit où est la clé du chalet.', h: ['Les triangles blancs s\'allument l\'un après l\'autre et mènent à la cabane.', 'Si la jauge de froid monte trop, arrête-toi près d\'un feu. Tu peux les rallumer avec (E).', 'Le Werewolf hésite tant que tu le regardes. Fixe-le jusqu\'à ce qu\'il s\'en aille.'] },
  mo_cle: { t: 'Prendre la clé au milieu du lac gelé', d: 'Accroupis-toi avec (CTRL) : si tu marches trop vite, la glace casse. Le Werewolf, lui, n\'y va pas.', h: ['Le lac est au nord de la cabane. La clé est prise dans la glace, à côté du soldat.', 'Si tu entends la glace craquer, arrête-toi une seconde avant de repartir.'] },
  mo_grotte: { t: 'Monter au chalet par la grotte', d: 'L\'entrée est au nord-est. La clé ouvre la trappe du chalet.', h: ['Suis les triangles blancs vers l\'est, ils mènent à la grotte.', 'Il y a un feu à rallumer sur le chemin si tu as trop froid.'] },
  mo_feu: { t: 'Garder le feu allumé jusqu\'à minuit', d: 'Remets des bûches dans la cheminée avec (E). Quand le feu baisse, le fantôme de Koshi approche.', h: ['Garde une bûche pour la fin. Un coup de vent peut éteindre le feu.', 'Si Koshi approche, braque ta lampe sur lui : il s\'arrête un moment.'], att: 25 },
  mo_eclat: { t: 'Prendre le fragment dans l\'horloge', d: 'Il est minuit, elle vient de s\'ouvrir. Elle est au-dessus de la cheminée.', h: ['L\'horloge est sur le mur, au-dessus de la cheminée.'], att: 20 },
  mo_sortir: { t: 'Sortir du chalet', d: 'La porte d\'entrée s\'ouvre, maintenant.', h: ['La porte est de l\'autre côté de la pièce. Vite, le feu est mort.'], att: 15 }
});
rad({
  b_montagne: { m: 'loup', l: ['Il fait moins vingt, là-haut. Surveille le froid, et arrête-toi près des feux.', 'Le Werewolf va te suivre à l\'odeur. Tant que tu le regardes, il hésite. Fixe-le assez longtemps, et il s\'en va.', 'Mais si tu lui tournes le dos, il charge. Et regarde où tu marches : les pièges d\'Aiden sont encore sous la neige.'] },
  b_chalet: { m: 'koshi', l: ['On est chez Aiden, la chasseuse. C\'est ici qu\'elle a enfermé Koshi, un élève. Il n\'est jamais ressorti.', 'Son fantôme est encore là, dans le coin. Le feu le tient à distance, et la lumière l\'arrête.', 'L\'horloge s\'ouvre à minuit, et le fragment est dedans. Tiens jusque-là. Et si on frappe à la porte, n\'ouvre pas.'] }
});
notes({
  mo_mot: { titre: 'Un mot cloué sur un poteau', x: 'Je ne parle pas. Alors j\'écris.\n\nIl y a un loup. Il est plus haut qu\'un bus. Tant que vous le regardez, il hésite. Si vous lui tournez le dos, il charge.\n\nLes triangles blancs mènent à ma cabane. Restez sur le chemin. J\'ai posé des pièges partout ailleurs.', de: 'Aiden' },
  mo_carnet: { titre: 'Le carnet d\'Aiden', x: '24 décembre. Un garçon a marché dans un de mes pièges. Je l\'ai ramené au chalet.\n\n25 décembre. Il est mort.\n\n26 décembre. Il me parle encore. Il rit derrière les murs.\n\n28 décembre. J\'ai fermé le chalet à clé. J\'ai jeté la clé au milieu du lac, là où la glace est fine. Personne ne doit y retourner.', de: 'Aiden' },
  mo_page: { titre: 'La dernière page du carnet', x: 'Tant que le feu brûle, il reste dans son coin. Quand le feu baisse, il se lève.\n\nUne lampe dans les yeux l\'arrête un moment.\n\nÀ minuit, l\'horloge s\'ouvre. Tenez jusque-là.\n\nQuelqu\'un va frapper à la porte. N\'OUVREZ PAS. Ce n\'est jamais la personne que vous croyez.', de: 'Aiden' },
  mo_ezyo: { titre: 'Un mot, au pied d\'un arbre', x: 'Nolan,\n\nJe t\'avais dit de rester dans le bus. Je suis désolée d\'avoir crié.\n\nJ\'ai gardé ton bonnet. Je reviendrai te chercher quand la neige aura fondu.', de: 'Ezyo' }
});

// ═══ Le laboratoire — mars 2025, Hyuto ═══
obj({
  la_fusibles: { t: 'Récupérer deux fusibles', d: 'Un dans l\'aile ouest, près des cuves. L\'autre dans l\'aile est, à l\'étage. Ils ouvrent la crypte.', h: ['Le repère montre le fusible le plus proche. Arrache-le avec (E).', 'Dès que tu entends trois sonneries, cours te coller contre une veilleuse, la petite lampe orange.', 'Quand tu prends un fusible, l\'aile entière reste dans le noir. Prépare ton chemin de sortie avant.'] },
  la_fusible: { t: 'Récupérer le deuxième fusible', d: 'Il est dans <ou>.', h: ['Suis le repère rouge. Il est dans <ou>.', 'Pense à remonter les veilleuses avec (E). Elles ne tiennent que deux coupures.'] },
  la_tableau: { t: 'Remettre les fusibles au tableau électrique', d: 'Tout en bas du puits central. Descends par les escaliers.', h: ['Le tableau est au dernier sous-sol, à côté de la porte blindée. Maintiens (E).'] },
  la_eclat: { t: 'Prendre le fragment dans la crypte', d: 'La porte blindée est ouverte, au fond du puits.', h: ['La crypte est derrière la porte blindée, tout en bas.'] },
  la_monter: { t: 'Remonter avant que l\'encre te rattrape', d: 'Vite, jusqu\'à la sortie, tout en haut. La petite fille connaît le chemin : suis-la.', h: ['Remonte par les escaliers, puis prends le long tunnel jusqu\'à la porte.'], att: 15 }
});
rad({
  b_labo: { m: 'sujet', l: ['C\'est le bunker de Karl Hyuto. Ici, l\'électricité saute sans arrêt. Trois sonneries, et c\'est le noir complet.', 'Et dans le noir, il y a le sujet zéro. C\'est le premier corps que Hyuto a réveillé, avant Ashura. Il ne bouge que quand c\'est éteint.', 'Dès que ça sonne, cours te coller contre une veilleuse. Ce sont les petites lampes orange. Il n\'approche jamais de leur lumière.'] },
  la_sonne: { u: 1, l: ['Ça sonne ! Va contre une veilleuse, et ne bouge plus !'] },
  la_fille: { u: 1, l: ['L\'encre remonte ! Tu vois la petite fille en blanc ? C\'est un fantôme, mais elle est gentille. Elle a déjà sauvé des élèves, ici. Suis-la !'] }
});
notes({
  la_consigne: { titre: 'Consigne de sécurité', x: 'EN CAS DE COUPURE DE COURANT\n\nTrois sonneries annoncent la coupure.\n\n1. Allez contre une veilleuse. Le sujet zéro n\'approche pas de sa lumière.\n2. Une veilleuse tient deux coupures. Ensuite, il faut la remonter à la main.\n3. Ne marchez jamais dans le noir. Lui, c\'est là qu\'il marche.', de: 'Karl Hyuto' },
  la_journal: { titre: 'Le journal de Karl Hyuto', x: 'Sujet zéro. Jour 1. Il a ouvert les yeux. Ça marche.\n\nJour 12. Il ne parle pas. Il a peur quand j\'éteins la lumière.\n\nJour 31. C\'est moi qui ai peur quand j\'éteins la lumière.\n\nJour 40. C\'est un échec. Je le laisse en bas et je ferme la porte. Le prochain sera le bon. J\'ai déjà choisi son nom : Ashura.', de: 'Karl Hyuto' },
  la_abri: { titre: 'Un papier froissé', x: 'Nous sommes quatre dans l\'abri.\n\nHier aussi, nous étions quatre. Mais hier, le caporal était encore vivant.\n\nPersonne n\'ose rallumer la lumière pour compter.', de: '' }
});

// ═══ Les Abysses — printemps 2026, Yiero ═══
obj({
  ab_iles: { t: 'Traverser les Abysses, d\'île en île', d: 'Quand les six yeux s\'ouvrent, ne bouge plus et ne parle plus. Quand ils se ferment, avance.', h: ['Entre les îles, il y a des pierres invisibles. Elles brillent seulement quand Yiero regarde.', 'Pendant qu\'il regarde, cherche les pierres et retiens où elles sont. Avance dès qu\'il ferme les yeux.', 'Le repère montre la prochaine île.'] },
  ab_vraie: { t: 'Trouver le vrai chemin', d: 'La voix de Clara ment. Prends les pierres qui ne vont pas vers elle.', h: ['Il y a deux chemins de pierres. Celui de droite est le bon. Celui qui va vers Clara s\'écroule.'] },
  ab_eclat: { t: 'Prendre le fragment', d: 'Il est au bout de l\'arène, sur un socle.', h: ['Traverse l\'arène jusqu\'au socle. Les squelettes s\'arrêtent quand Yiero regarde, comme toi.'] },
  ab_portail: { t: 'Atteindre le portail, derrière Yiero', d: 'Contourne-le. Quand ses yeux se ferment, cours. Quand ils s\'ouvrent, ne bouge plus.', h: ['Le portail est de l\'autre côté de l\'arène. Attire Yiero d\'un côté, puis passe de l\'autre.'], att: 25 }
});
rad({
  b_abysses: { m: 'yiero', l: ['Ici, on est chez Yiero. Les six yeux dans le ciel, ce sont les siens.', 'Quand ils s\'ouvrent, ne bouge plus et ne parle plus. Il attrape tout ce qui bouge, et tout ce qui fait du bruit.', 'Entre les îles, il y a des pierres invisibles. On ne les voit que quand il regarde. Retiens où elles sont, et avance dès qu\'il ferme les yeux.'] },
  ab_clara: { l: ['Cette voix, c\'est Clara. C\'était une des voix du collier. La seule gentille. Elle nous a aidés, avant. Et Yiero l\'a dévorée.', 'Maintenant, il parle avec sa voix. Attends. Le gardien, ce soir. Il disait qu\'une petite voix douce lui demandait d\'ouvrir la porte d\'Alice.', 'C\'était Yiero. C\'est lui qui a fait ouvrir sa porte.'] },
  ab_roi: { u: 1, l: ['Il s\'est levé ! Je t\'ouvre un portail derrière lui. Contourne-le, et cours !'] }
});
notes({
  ab_yeux: { titre: 'Gravé dans la pierre', x: 'Il a six yeux.\n\nQuand ils s\'ouvrent, ne bougez plus. Ne parlez plus.\n\nQuand ils se ferment, avancez.\n\nIl y a des pierres au-dessus du vide. Elles n\'apparaissent que lorsqu\'il regarde. Retenez bien leur place.', de: '' },
  ab_clara: { titre: 'Un mot laissé par un ancien visiteur', x: 'Clara nous a sauvé la vie, ici. C\'était une des voix du collier, mais elle avait choisi notre camp.\n\nYiero l\'a avalée, comme toutes les autres.\n\nSi vous entendez sa voix, ce n\'est plus elle. Si elle vous montre un chemin, prenez l\'autre.', de: 'Ashura' }
});

// ═══ La fin — la chambre d'Alice ═══
obj({
  fi_aller: { t: 'Aller à la chambre d\'Alice', d: 'Au bout du couloir de l\'ouest.', h: ['Prends le couloir, à l\'ouest du hall. Suis le repère.'] },
  fi_boucle: { t: 'Avancer jusqu\'au bout du couloir', d: 'Le couloir recommence sans arrêt. C\'est Alice qui joue. Continue d\'avancer.', h: ['Marche toujours dans le même sens. Le couloir finira par céder.'] },
  fi_pleure: { t: 'Passer sans la déranger', d: 'Quelqu\'un pleure au bout du couloir. Avance doucement.', h: ['Il faut passer. Avance jusqu\'au bout.'], att: 30 },
  fi_yeux: { t: 'Aveugler les yeux dans les murs', d: 'Braque ta lampe sur chaque œil pour le fermer, et avance. S\'ils te regardent trop longtemps, Alice te trouve.', h: ['Éclaire un œil bien en face pendant une demi-seconde : il se ferme.'], att: 25 },
  fi_courir: { t: 'COURIR', d: 'Ne regarde pas derrière toi.', h: ['Cours !'], att: 8 },
  fi_porte: { t: 'COURIR jusqu\'à la chambre d\'Alice', d: 'La porte est ouverte, au bout du couloir.', h: ['Cours !'], att: 8 },
  fi_poser: { t: 'Poser les six fragments sur le socle · <n>/6', d: 'Pose-les avec (E) pendant qu\'Alice compte. À dix, cache-toi dans une armoire. Jamais deux fois la même.', h: ['Alice compte jusqu\'à dix, puis elle cherche. Il faut être dans une armoire avant la fin.', 'Elle rouvre toujours les armoires où elle a déjà trouvé quelqu\'un. Change à chaque fois.', 'Une fois dans l\'armoire, ne parle plus et ne bouge plus.'], att: 40 },
  fi_arracher: { t: 'Arracher le collier du cou d\'Alice', d: 'Ne fuis pas. Laisse-la venir tout près, puis maintiens (E).', h: ['Attends qu\'elle soit juste devant toi, et maintiens la touche.'], att: 15 }
});
rad({
  fi_entree: { l: ['On y est. Voilà ce qu\'il faut faire. Dans la chambre d\'Alice, il y a un socle. Pose les six fragments dessus.', 'Quand ils y seront tous, ils se briseront ensemble, et le collier perdra sa force. À ce moment-là, arrache-le.'] },
  fi_boucle: { tant: S => (S.v.fi || 0) < 5, l: ['Attends. {Tu viens de repasser|Vous venez de repasser} au même endroit. C\'est elle qui tord le couloir. Continue tout droit, ne fais pas demi-tour.'] },
  fi_jeu: { m: 'alice', l: ['Elle veut jouer à cache-cache. D\'accord. Pose les fragments pendant qu\'elle compte, et cache-toi avant dix.'] },
  fi_brise: { u: 1, l: ['Ils se brisent ! Le collier se fissure ! Elle va venir droit sur toi. Ne fuis pas. Laisse-la approcher, et arrache-le !'] },
  fi_fini: { l: ['C\'est fini ? Alice ? C\'est vraiment toi ?'] }
});
notes({
  fi_lettre: { titre: 'La dernière lettre de Miss Grace', x: 'Si vous lisez ceci, c\'est que vous avez les six fragments.\n\nPosez-les sur le socle, dans sa chambre. Ils se briseront tous ensemble, et le collier perdra sa force. Alors seulement, vous pourrez le lui arracher.\n\nElle va vous supplier d\'arrêter. Ce ne sera pas elle. Ce sera la voix du collier.', de: 'Miss Grace, ancienne directrice' },
  fi_regles: { titre: 'Les règles du jeu', x: 'CACHE-CACHE AVEC ALICE\n\n1. Alice compte jusqu\'à dix, tournée vers la porte.\n2. À dix, il faut être caché, et ne plus faire un bruit.\n3. Si elle vous a déjà trouvé dans une armoire, elle la rouvrira. Changez !', de: '' }
});

// ═══ Le carnet ═══
export const CARNET = {
  eclats: { hopital: 'Hôpital abandonné — la nuit du Sourire (mai 2025)', ferme: 'Ferme de Daniel — la nuit de la hache (août 2026)', foret: 'Forêt profonde — la nuit de l\'Entité (février 2025)', montagne: 'Montagne — le voyage au ski (décembre 2024)', labo: 'Bunker de Hyuto — le réveil d\'Ashura (mars 2025)', abysses: 'Vieux puits — les Abysses de Yiero (printemps 2026)' },
  histoire: [
    { t: 'Au départ : une école et une prison', x: 'La Paper School est un internat perdu dans une vallée. Officiellement, c\'est une école. En vrai, elle a été construite pour enfermer une seule élève : Alice. Miss Grace, l\'ancienne directrice, a fini par l\'avouer.' },
    { t: 'Le collier maudit', x: 'Alice portait un collier plein de voix. Ces voix lui répétaient que les autres voulaient sa place, et lui ordonnaient de tuer. La nuit, elle obéissait. En décembre, elle a détruit l\'école.' },
    { t: 'La nuit où tout devait s\'arrêter', x: 'En janvier, Simon, Usayuko, Ashura et leurs amis ont affronté Alice. Simon a brisé le collier. Alice est redevenue elle-même, et l\'école a été reconstruite.' },
    { t: 'Ce soir', x: 'Il restait six fragments du collier, perdus dans la vallée. Cette nuit, ils se sont réveillés. Ils ont ramené Alice dans son ancienne chambre, et quelqu\'un a ouvert la porte. Le collier est revenu à son cou, avec six morceaux en moins.' },
    { si: 'pacte', t: 'Le plan', x: 'Ramasser les six fragments avant Alice. Les briser tous ensemble dans sa chambre. Et lui arracher le collier du cou.' },
    { si: 'memoire', t: 'Les fragments ont de la mémoire', x: 'Chaque fragment est tombé là où quelqu\'un a vécu une nuit horrible, et il rejoue cette nuit en boucle. Les monstres qu\'on y croise sont des souvenirs. Mais ils peuvent tuer.' },
    { si: 'hopital', t: 'Mai 2025 — Le Sourire', x: 'Des élèves et des professeurs disparaissent, un par un. Celui qui les enlève signe « le Sourire » et laisse des énigmes. La première mène à cet hôpital. Simon y trouve un téléphone, sous des dizaines de squelettes. Les victimes n\'étaient pas mortes : le Sourire les contrôlait. Plusieurs ont pu être sauvées pendant l\'été.' },
    { si: 'ferme', t: 'Août 2026 — La nuit de la hache', x: 'L\'armée veut capturer Alice, qui vit chez Daniel. Elle prend le contrôle de Simon et l\'envoie la chercher, une hache à la main. Daniel, aveuglé, refuse de parler. Au dernier moment, le bras de Simon s\'arrête tout seul : il n\'arrive pas à frapper son ami.' },
    { si: 'foret', t: 'Février 2025 — La voix dans la forêt', x: 'Des élèves et leurs professeures sont coincés dehors pour la nuit. Miss Locky entend son fils, Maël, l\'appeler au secours. Elle le prend dans ses bras… mais Maël est resté à l\'école. Elle s\'échappe en courant jusqu\'aux lanternes de la ferme, où la chose se brûle.' },
    { si: 'montagne', t: 'Décembre 2024 — Le voyage au ski', x: 'Alice crève les pneus des trois bus, en pleine tempête. La classe reste coincée près de trois semaines dans la neige, chassée par le Werewolf et par Aiden, une chasseuse muette. Miss Locky y perd un bras en protégeant Simon. Koshi et Nolan y meurent.' },
    { si: 'labo', t: 'Mars 2025 — La naissance d\'Ashura', x: 'Shawn, un ami de Simon et d\'Usayuko, est mort. Karl Hyuto, un savant, ramène son corps à la vie dans son bunker. Le garçon qui se réveille ne se souvient de rien. Hyuto lui donne un nouveau nom, Ashura, et lui fait croire qu\'il est son père.' },
    { si: 'abysses', t: 'Printemps 2026 — Les Abysses', x: 'Simon, Alice et Ashura descendent dans les Abysses pour affronter Yiero, le démon à qui appartiennent les voix du collier. Clara, une de ces voix, les aide. Agetha les sort de là de justesse et enferme Yiero. Mais Yiero n\'est pas vaincu. Et ce soir, avec la voix de Clara, il a fait ouvrir la porte d\'Alice.' }
  ],
  persos: [
    { t: 'Alice', x: 'La plus ancienne élève de l\'école. Pas méchante : c\'est le collier qui la force à tuer. Il faut l\'en délivrer.' },
    { t: 'Agetha', x: 'La voix dans le talkie-walkie. Un virus informatique devenu une personne, qui sait ouvrir et fermer des passages entre les mondes. Agetha reste de l\'autre côté pour empêcher Alice de quitter la vallée.' },
    { t: 'Simon', x: 'L\'élève qui a brisé le collier cet hiver. Agile, malin, il protège toujours les autres. Il porte des prothèses à ressort.' },
    { t: 'Usayuko', x: 'Un des meilleurs amis de Simon, et le grand frère de Bleuette. Il n\'a peur de rien. Enfin, d\'habitude.' },
    { t: 'Ashura', x: 'Avant, il s\'appelait Shawn. Il est mort, et Karl Hyuto l\'a ramené à la vie. Il se déplace en rollers et se cache dans les ombres.' },
    { t: 'Lysia', x: 'La sœur de Karl Hyuto. Elle est morte, et il l\'a reconstruite en androïde. Elle, elle est gentille.' },
    { t: 'Silva', x: 'Élève de l\'école, toujours calme. Son odorat est bien meilleur que celui des autres.' },
    { t: 'Daniel', x: 'Il vient du monde en couleur, où il a une ferme. C\'est lui qui a hébergé Alice après sa guérison.' },
    { t: 'Lun', x: 'Une entité féline à deux queues. Au printemps, Lun portait trois fragments du collier et entendait leurs voix. Aujourd\'hui, Lun aide à les retrouver.' },
    { t: 'Miss Grace', x: 'L\'ancienne directrice. Elle a construit l\'école pour cacher Alice au monde. Elle a laissé des lettres.' },
    { si: 'r_hopital', t: 'Le Sourire', x: 'Personne n\'a jamais vu son vrai visage. Il enlève les gens, les contrôle, et laisse des énigmes pour s\'amuser.' },
    { si: 'r_foret', t: 'Miss Locky et Maël', x: 'Miss Locky est professeure. Maël est son fils. L\'Entité a imité la voix de Maël pour la piéger.' },
    { si: 'r_montagne', t: 'Aiden', x: 'Une chasseuse qui ne parle jamais. Elle pose des pièges dans la neige et ne laisse personne approcher de son chalet.' },
    { si: 'r_montagne', t: 'Koshi et Nolan', x: 'Deux élèves morts pendant le voyage au ski. Koshi a été capturé par Aiden. Nolan est mort de froid.' },
    { si: 'r_labo', t: 'Karl Hyuto', x: 'Professeur et savant. Il a ramené Shawn à la vie sous le nom d\'Ashura, et reconstruit sa sœur Lysia. Il laisse beaucoup de cadavres derrière lui.' },
    { si: 'r_abysses', t: 'Yiero', x: 'Un démon à six yeux. Les voix du collier sont à lui. C\'est le vrai ennemi, depuis le début.' },
    { si: 'ab_clara', t: 'Clara', x: 'Une des voix du collier, la seule qui avait choisi d\'aider Simon et Alice. Yiero l\'a avalée et se sert de sa voix.' }
  ]
};
// ── les monstres ── x : ce que c'est ; sent : ce qui l'attire ; vis : comment s'en sortir
export const MONSTRES = {
  belier: { t: 'Le Bélier Noir', x: 'Le surveillant de l\'école. Son œil jaune éclaire comme une lampe.', sent: 'le bruit, surtout les gens qui courent.', vis: 'reste hors de sa lumière, accroupis-toi pour marcher, cache-toi dans un casier.' },
  alice: { t: 'Alice', x: 'Elle rôde dans toute la vallée et devient plus forte à chaque fragment.', sent: 'le bruit et les voix. Elle avance quand personne ne la regarde.', vis: 'regarde-la un instant, puis éloigne-toi. Près d\'une lanterne allumée, elle ne peut rien faire.' },
  locky: { t: 'Miss Locky (souvenir)', x: 'Une professeure, du temps où le Sourire la contrôlait. Elle est presque aveugle.', sent: 'le moindre bruit.', vis: 'approche en t\'accroupissant. Si elle crie, ne bouge plus.' },
  fen: { t: 'Fen (souvenir)', x: 'Une élève que le Sourire avait changée en bête géante.', sent: 'les lumières et les moteurs.', vis: 'arrête-toi, éteins le moteur, et attends qu\'elle passe.' },
  patient: { t: 'Les patients', x: 'Des gens enlevés par le Sourire. Visage noir, triangle blanc.', sent: 'ils avancent quand personne ne les regarde.', vis: 'regarde-les et recule. Dans le noir, éclaire-les.' },
  sourire: { t: 'Le Sourire', x: 'Celui qui les contrôle.', sent: 'il sait toujours où {tu es|vous êtes}.', vis: 'il marche, il ne court pas. Garde tes distances et sors.' },
  traqueur: { t: 'Simon, contrôlé', x: 'Simon, l\'été dernier, quand l\'armée le contrôlait. Il cherche Alice.', sent: 'le sang, les traces de boue, le bruit.', vis: 'évite la boue rouge, accroupis-toi dans les blés.' },
  entite: { t: 'L\'Entité', x: 'Elle vit dans la forêt et imite la voix des gens qu\'on aime.', sent: 'ceux qui répondent, ceux qui se retournent.', vis: 'reste près d\'une flamme : la lumière la brûle.' },
  loup: { t: 'Le Werewolf', x: 'Un loup géant qui chasse dans la montagne.', sent: 'l\'odeur. Et les gens qui lui tournent le dos.', vis: 'regarde-le jusqu\'à ce qu\'il parte. Il ne va ni près du feu, ni sur la glace.' },
  koshi: { t: 'Le fantôme de Koshi', x: 'Un élève mort dans le chalet d\'Aiden. Il n\'aime pas être seul.', sent: 'l\'obscurité.', vis: 'garde le feu allumé, braque ta lampe sur lui.' },
  sujet: { t: 'Le sujet zéro', x: 'Le premier corps que Karl Hyuto a réveillé. Une erreur, d\'après lui.', sent: 'il ne marche que dans le noir.', vis: 'à la troisième sonnerie, reste contre une veilleuse allumée.' },
  yiero: { t: 'Yiero', x: 'Le démon à six yeux. Le maître des voix du collier.', sent: 'tout ce qui bouge et tout ce qui parle quand ses yeux sont ouverts.', vis: 'yeux ouverts : ne bouge plus. Yeux fermés : cours.' }
};
// ── après la mort ── un conseil simple, choisi selon ce qui t'a eu
export const CONSEILS = {
  belier: ['Le Bélier entend courir de très loin. Marche accroupi, il ne t\'entendra presque pas.', 'Quand la lumière jaune approche, entre dans un casier et attends.', 'Après deux avertissements, il attaque dès qu\'il te voit. Ne traverse plus les couloirs sans regarder.'],
  alice: ['Quand Alice est loin, regarde-la : elle s\'arrête. Mais ne la fixe pas trop longtemps.', 'Allume une lanterne et reste à côté. Alice n\'entre pas dans la lumière.', 'En camionnette, elle a beaucoup plus de mal à te rattraper.'],
  locky: ['Miss Locky réagit au bruit. Avance accroupi et ne reste pas près d\'elle.'],
  patient: ['Ne tourne jamais le dos aux patients. Recule en les regardant.', 'Quand le courant saute, éclaire-les tout de suite avec ta lampe.'],
  sourire: ['Le Sourire marche lentement. Éloigne-toi, fais le tour, puis reviens au levier.'],
  traqueur: ['Simon suit les traces de boue rouge et de sang. Contourne la boue.', 'Accroupi dans les blés, Simon ne te voit pas.', 'Les armoires te cachent, si Simon ne t\'a pas vu y entrer.'],
  chose: ['L\'Entité est rapide. Cours vers la sortie de la ferme sans t\'arrêter.'],
  voix: ['L\'Entité n\'entre pas dans la lumière d\'une flamme. Reste près des lanternes.', 'Dans le pré, regarde toujours droit devant toi.', 'Si ta flamme s\'éteint, va vite près d\'une lanterne allumée.'],
  loup: ['Ne tourne pas le dos au Werewolf. Regarde-le jusqu\'à ce qu\'il s\'en aille.', 'Le Werewolf n\'approche ni du feu, ni de la glace.'],
  piege: ['Les pièges sont au bord du chemin. Reste entre les triangles blancs.'], eau: ['Sur la glace, avance accroupi. Si elle craque, arrête-toi.'], froid: ['Le froid tue. Va d\'un feu à l\'autre et rallume-les.'],
  hote: ['Garde des bûches pour la fin. Le feu tient Koshi à distance.', 'Si Koshi approche, braque ta lampe sur lui.'], griffe: ['Quand on frappe à la porte du chalet, n\'ouvre pas.'],
  sujet: ['Trois sonneries, puis le noir. Repère toujours la veilleuse la plus proche.', 'Une veilleuse ne tient que deux coupures. Remonte-la avant de t\'éloigner.'], encre: ['L\'encre monte vite. Ne t\'arrête pas, suis la petite fille.'],
  os: ['Les squelettes sont lents. Ne te laisse pas coincer au bord.'], roi: ['Quand les six yeux s\'ouvrent, arrête-toi net. Même si Yiero est tout près.', 'Ne parle pas dans ton micro quand Yiero regarde.'],
  furie: ['Cours tout droit, sans te retourner.'], compte: ['Change d\'armoire à chaque tour.', 'Ne pose un fragment que s\'il te reste le temps de te cacher.'], lente: ['Ne fuis pas. Quand Alice est juste devant toi, maintiens la touche pour arracher le collier.'],
  tous: ['Reste dans l\'ombre, marche accroupi, et écoute.', 'Le talkie-walkie grésille quand un monstre approche. Fais-lui confiance.', 'Si tu ne sais plus où aller, demande à Agetha avec (T).', 'Un bandage soigne tes blessures. Utilise-le avec (H) avant de repartir.']
};
