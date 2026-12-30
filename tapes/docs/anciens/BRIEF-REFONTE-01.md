# THE KAATIEVERSE TAPES — Cassette 01
# Il connaît ton prénom
## Cahier de refonte à transmettre à Claude • Scénario, jeu, dialogues et recette

Claude, reprends la première cassette du jeu PC existant. Je te confie la refonte de tout ce que le joueur fait, comprend, entend et décide une fois la bande insérée. Travaille dans une copie du projet source. Conserve mes références de maison et toute ma direction d’environnement. Ne redessine ni le bâtiment, ni ses pièces, ni son mobilier. Utilise leurs emplacements réels. Aucun travail sur les quatorze autres épisodes. Le menu, les réglages et le retour au lecteur doivent continuer à fonctionner.

Le livrable que j’attends de toi est une nouvelle version jouable de la cassette, accompagnée des sources modifiées, d’une version PC séparée et d’un relevé des tests réellement effectués. Si tu n’as que le ZIP de distribution, dis-le, identifie les modules compilés et travaille sur une copie reproductible. Évite de reconstruire un second jeu indépendant. N’écrase jamais le ZIP reçu.

## 1. La scène à réussir avant tout le reste

Je suis au téléphone avec Daniel. Il me demande de mettre le haut-parleur. Simon est de l’autre côté de la vitre. Depuis cinq minutes je fais tout pour qu’il ignore où je suis. Pour la première fois, j’ai une bonne raison de faire du bruit.

Je presse le bouton. Daniel prononce un seul mot, « Simon ». Les doigts métalliques qui forçaient la fenêtre se desserrent. J’entends un petit choc contre le verre. Simon regarde sa main et, très doucement, lui ordonne de continuer.

« Allez. »

Il essaie une deuxième fois. Sa main refuse. Puis il regarde dans ma direction.

« Coupe ça. »

La décision de laisser parler Daniel ou de raccrocher m’appartient encore. Le jeu ne doit pas prendre la souris à ce moment-là. Si tu dois commencer par une séquence de deux minutes pour valider l’idée, fais celle-ci avec les interactions réelles, un trajet de Simon et les deux conséquences. Puis raccorde-la au début et aux fins.

## 2. Diagnostic du build reçu

Examen statique du ZIP Kaatieverse-Tapes-PC.zip. Ces constats viennent des scripts distribués. Les collisions, le rendu, la navigation et la qualité sonore restent à constater en jouant. Commence par reproduire les cas concernés et vérifie que tes sources correspondent au build.

Sous The Kaatieverse Tapes/resources/app/jeu/, les repères du build sont bandes/ferme-UFWI5L77.js, bandes/chunk-M3DRS3W5.js, jeu.js et le catalogue des sons. Les noms hachés peuvent changer. Recherche les fonctions et états, pas les positions dans le fichier.

| Comportement observé dans le code | Effet possible en jeu | Travail demandé |
|---|---|---|
| habitudes() attend deux tâches parmi repas, volet et lampe, puis ajoute un délai si la troisième manque. | Le joueur accomplit des corvées sans rapport avec le danger. | Donner un petit but humain au départ. Les tâches deviennent des préparatifs libres. Le premier bruit et le premier appel arrivent même si on ne mange pas. |
| appel() lance incursion() dès la sonnerie. La vérification vient dans le dialogue de l’appel. | Le danger peut commencer avant que le joueur comprenne le verrou. | Enseigner le verrou avec Daniel, puis offrir une première tentative audible et réversible. |
| coups() choisit la chaise ou l’assiette selon l’état de la chaise. | Simon peut parler d’un geste qu’il n’a pas observé. | Enregistrer ce qu’il a réellement vu ou entendu. Réplique de secours si aucune preuve. |
| retour() fait avancer tv jusqu’à 240 secondes en normal ou 200 en histoire et décide entre deux fins selon intrusion. L’appel sortant fait gagner du temps. | Le chronomètre peut résoudre toute la visite. | Faire de l’appel un choix d’exposition. Remplacer la victoire au temps par une action décisive. |
| portee() s’appuie surtout sur la distance. phrases() peut valider la branche assiette avec photoMontree et message.entendu. | Parler à travers une cloison ou aligner deux drapeaux risque de suffire. | Vérifier le canal de communication. La photo ouvre une question. La réponse de Simon et le choix du joueur ferment la scène. |
| Le parcours décroché marque aussi le message enregistré. La seconde écoute après panne peut répéter le bonus. | Confusion entre direct et répondeur. | Séparer appel reçu, message réellement enregistré, écoute terminée et bonus déjà entendu. |
| Le texte et les fichiers v_… ou v_…_t sont associés par identifiant. | Changer seulement les sous-titres laisse les anciennes phrases audibles. | Nouveaux identifiants, voix compatibles ou silence dialogué avec sous-titres obligatoires pour les prises manquantes. |

Conserve les bons éléments déjà présents. Le verre qui s’embue, la possibilité de retenir la fenêtre, la vieille clé déposée, le trajet aller-retour de Daniel, les indications sonores spatiales, les cachettes, le téléphone, les indices et les variantes de fin coûtent moins cher à réemployer et à tester qu’à refaire. Ne laisse pas l’ancien scénario tourner en même temps que le nouveau.

## 3. Ce que les personnages savent

Ancrage RP — fin août 2026 à la ferme, monde coloré. Daniel a neutralisé Simon, l’a fait soigner, lui a dit qu’Alice avait quitté ce monde et l’a chassé. Simon a menacé de livrer des renseignements à l’armée. Il affronte le refus de son propre corps lorsqu’il cherche à s’en prendre à des proches. Face à Usayuko, il revendique être Simon et distingue le fait de tenir à quelqu’un de celui d’être présent quand cette personne a besoin d’aide. Il peut parler très calmement. Ne tranche ni l’origine de son état ni la responsabilité de Yiero. Ne résous pas son amnésie en lui montrant une photo.

La cassette est une VARIANTE inventée après cette rupture. Noa, la nuit à la ferme, l’ancienne clé, l’enregistrement sur le répondeur et la réaction particulière à la voix reproduite sont des inventions du jeu. Tous les dialogues ci-dessous sont de nouvelles répliques. Le joueur doit pouvoir comprendre cet épisode sans connaître le serveur.

Daniel héberge Noa pour quelques jours. Il est parti chercher des médicaments avant la fermeture. Il a fait changer le barillet depuis la dernière visite de Simon. Il a gardé sur son répondeur un ancien message de Simon, reçu un soir où celui-ci s’inquiétait pour lui. Il écoute encore ce message en secret. Il veut empêcher une nouvelle violence et refuse de laisser Noa devenir intermédiaire à sa place. Il parle simplement, coupe court, corrige un détail pratique lorsqu’il est gêné. Il a le droit de se tromper.

Simon revient pour savoir si Daniel a menti au sujet d’Alice. Il a vu partir la voiture et compte fouiller le bureau, en particulier les messages reçus. Il ne sait pas que la seule voix familière qu’il y retrouvera sera la sienne. Il connaît le prénom de Noa parce qu’il a entendu Daniel le prononcer avant le départ. Ce fait a une preuve sonore dès l’ouverture. Il croit pouvoir faire peur à Noa juste assez pour obtenir le téléphone. Si Noa l’aide, il écoute. Si Noa lui ment, il vérifie. Il peut entrer et devenir dangereux. Ne lui donne ni omniscience, ni possession confirmée, ni monologue de tueur.

Noa sait seulement que Daniel a hébergé quelqu’un qui a fini par lui faire du mal. Ses questions sont celles d’une personne seule qui essaie de comprendre. Noa n’a pas de connaissances secrètes sur les démons. Pas de prénom récupéré depuis l’ordinateur. Aucun autre personnage ne débarque. Alice et Usayuko restent hors scène. Aucun appel de l’armée, aucune apparition finale de Yiero.

## 4. Le contrat de jeu

Durée visée de 12 à 18 minutes en découverte, plus courte en rejouant. On apprend trois gestes qui changent ensuite de sens.

1. Vérifier une fermeture à la main. Le joueur entend le jeu du métal, apprend à le corriger, puis reconnaît dehors quelqu’un qui sait mieux que lui comment fonctionne la porte.
2. Écouter sans se montrer. À proximité d’un ouvrant, maintenir la commande d’écoute déjà disponible atténue les bruits de la pièce et précise le son extérieur. Une personne peut se repérer grâce au gravier, au bois et au contact métallique. Les sous-titres directionnels offrent les mêmes renseignements.
3. Choisir qui entend quoi. Au bureau, écouter au combiné garde le contenu privé. Diffuser au haut-parleur attire Simon vers le bureau. La télé peut couvrir une retraite ou créer un leurre ailleurs. La même projection sonore qui met Noa en danger permet de joindre Simon sans ouvrir.

La photo, la lampe et la chaise donnent des solutions supplémentaires. Aucune combinaison obligatoire d’objets cachés. Aucune bonne fin réservée à ceux qui inspectent tout. Fermer correctement toutes les entrées doit réellement protéger. Le défi consiste alors à agir sans céder à la pression. On doit pouvoir finir sans course-poursuite, sans ouverture et sans photographie.

## 5. Déroulé jouable et dialogues définitifs

Les indications entre parenthèses sont des consignes de jeu d’acteur. Ne les affiche pas. Les lignes de dialogue principales sont numérotées. Attribuer aussi un identifiant unique à chaque variante et à chaque réplique de fin. Les listes de réponses indiquent des choix réellement jouables. Le joueur peut toujours s’éloigner. Les délais ci-dessous sont des réglages de départ à tester.

### A — Une minute avant de partir

Objectif initial « Aider Daniel à fermer la porte de la buanderie. »

Commencer directement sur Daniel qui essaie de tirer la porte. La poignée lui reste dans la main une fraction de seconde. Un petit rire agacé. Il fait signe à Noa de tenir le battant. Afficher « Maintenir la porte ». Daniel montre le verrou. Si Noa l’a déjà verrouillé, il tire dessus au lieu de recommencer. Si Noa s’éloigne, Daniel termine après une dizaine de secondes. La leçon sera disponible à la prochaine interaction.

- A01 Daniel — « Noa ? Viens tenir ça deux secondes. »
- A02 Daniel — « Tire vers toi. Voilà. Maintenant, lève. »
- A03 Daniel, après le second clic — « Là, ça tient. Le premier clic, il sert à rien. »
- A04 Daniel, si déjà fait — « Ah. T’as trouvé le truc plus vite que moi. »

Au mot « Noa », un grincement bref dehors, puis du gravier. Un joueur qui regarde immédiatement dans cette direction peut voir une silhouette se retirer derrière la limite de visibilité. Elle doit physiquement quitter le point avant la suite. Aucun zoom. Cette écoute est l’origine du titre.

Daniel prend ses clés. Noa peut demander pourquoi le verrou est neuf.

- A05 Noa — « T’as changé la serrure ? »
- A06 Daniel — « Ouais. J’ai pas réussi à récupérer toutes les clés. »
- A07 Noa — « Il en manque combien ? »
- A08 Daniel, en regardant le trousseau — « Une. »

À la sortie, le repas et le départ en deux phrases.

- A09 Daniel — « Ta part est en bas. Prends pas celle du dessus, j’ai eu la main lourde sur le piment. »
- A10 Daniel — « Si Simon vient, tu me passes un coup de fil. Tu le fais pas entrer. »
- A11 Noa, facultatif — « Et s’il est blessé ? »
- A12 Daniel, après un temps — « Tu m’appelles quand même. »

Le départ valide A une seule fois. S’il est bloqué, utiliser l’autre sortie existante puis enregistrer son état réel. Ne pas replacer le joueur.

### B — Quelqu’un essaie sa clé

Objectif « Un message attend sur le répondeur du bureau. » L’identité de l’appelant reste inconnue.

Le voyant indique un message conservé, daté d’avant la rupture. Au premier examen, proposer « Écouter au combiné » et « Diffuser dans la pièce ». Faire d’abord entendre le même timbre que Simon emploiera plus tard, plus pressé et familier. La voix reste « Ancien message » tant que Noa ne l’a pas reconnue.

- B01 Simon, ancien message — « Daniel, décroche. Ça fait trois fois que j’appelle. »
- B02 — « … Bon. J’te laisse dix minutes. Après, je passe. »
- B03, déjà loin du micro — « Et mange un truc, aussi. Je sais comment t’es. »

Laisser la touche arrêt fonctionner. Dès que B02 finit, ou après 35 secondes de liberté si Noa ignore le poste, bruit d’une clé qui racle à la porte arrière. Ne pas couper B03, décaler le bruit de deux secondes si nécessaire. Au premier essai, la clé est incompatible. Si le battant était resté ouvert, remplacer par une pause de pas au seuil puis une main qui retient la porte. Simon attend d’identifier la personne présente. Ne jamais claquer une porte ouverte pour forcer le scénario.

Objectif « Écouter près de la porte de derrière. » Si le joueur est déjà au bon endroit, valider directement. Le joueur entend les deux gestes appris avec Daniel. L’ancienne clé tombe. Silence. Si Simon est déjà entré, jouer D depuis le seuil intérieur à distance et omettre les gestes liés à la vitre. En cas d’inaction, déclencher l’appel de Daniel après 20 secondes et conserver cette observation comme facultative. Plus aucun délai lié au repas, au volet ou à la lampe.

### C — Le mauvais côté de la porte

Avant identification, afficher « Le téléphone sonne dans le bureau. » Après quatre sonneries, basculer vers le répondeur. Si Noa écoute l’ancienne bande, la mettre en pause, conserver sa position. Le direct ne s’enregistre pas automatiquement.

- C01 Daniel — « T’as quelqu’un avec toi ? »
- C02 Noa — « Non. Pourquoi ? »
- C03 Daniel — « J’ai regardé dans le rétro en partant. Y avait quelqu’un derrière la barrière. Je crois que c’était Simon. »
- C04 Noa, si clé entendue — « Il a essayé sa clé. »
- C05 Daniel — « Elle ouvre plus rien. Et ça, il vient de l’apprendre. »
- C06 Daniel, si aucune clé entendue — « Si tu l’entends à la porte, reste en retrait. Il connaît le verrou. »
- C07 Daniel — « Je fais demi-tour. S’il demande après Alice, tu sais rien. D’accord ? »
- C08 Noa — « Qui c’est, Alice ? »
- C09 Daniel — « Voilà. Exactement ça. »

Version répondeur si l’appel reste sans réponse.

- C10 Daniel — « Noa, c’est moi. Simon est dans le coin. J’ai changé la serrure mais vérifie que la porte tient. »
- C11 Daniel — « J’arrive. Si tu peux, rappelle-moi. »

Daniel est déjà sur le retour dans toutes les branches. Rappeler sert à établir le contact et choisir une stratégie. L’appel ne retire pas trente secondes à une jauge invisible. Si Noa était près du haut-parleur et a entendu C10 et C11, cocher le message comme entendu. Sinon conserver son voyant. Ne pas bloquer la progression sur cette écoute.

### D — La première conversation

Trois petits coups à la fenêtre de la cuisine, deux rapprochés, le dernier avec une phalange métallique. Simon reste de profil et regarde vers le bureau. Il ne surgit pas sur la caméra. S’il n’y a pas de ligne de vue, il parle à travers le verre, puis se déplace vers un autre ouvrant avec des pas suivables.

- D01 Simon — « Noa. Tu peux couper le son, s’il te plaît ? » Uniquement si la télé ou le haut-parleur est audible.
- D02 Simon, sinon — « Noa. J’ai une question et après je te laisse tranquille. »
- D03 Simon — « Quand Alice appelle ici, c’est lui qui répond ou c’est toi ? »

Laisser trois réponses, en plus du silence. Aucun menu qui bloque les déplacements. Afficher la phrase réellement prononcée.

- D04 Noa — « Comment tu connais mon prénom ? »
- D05 Simon — « Il t’a appelé pour la porte. J’étais juste là. » Il indique où il se trouvait. Si la scène A a été sautée, jouer brièvement le son A01 dans le récapitulatif avant de reprendre.
- D06 Noa — « J’ai jamais parlé à Alice. »
- D07 Simon — « D’accord. Alors fais-moi écouter le répondeur. »
- D08 Noa — « Daniel t’a dit de plus venir. »
- D09 Simon — « Ouais. C’est le dernier truc qu’il m’a dit. » Pause. « Avant ça, il m’avait fait soigner. Va comprendre. »
- D10 Simon, si Noa se tait — « T’as raison. Moi non plus, j’ouvrirais pas. »

Éviter de répéter sa demande. Si D07 n’a pas été joué, ajouter D11 en se tournant vers le bureau. « Le répondeur est toujours dans le bureau ? » Le joueur comprend sa destination. Au départ de Simon, sa main cherche sous la fenêtre un double de clé qui n’y est plus. Si Noa observe ce geste, noter « Il savait où chercher. » Aucun commentaire omniscient.
### E — Le bureau

Objectif « Rejoindre le téléphone sans attirer Simon. » Si Noa y est déjà, « Choisir quoi faire du message. » Si Simon coupe le chemin, « Le détourner du bureau ou attendre qu’il passe. » Ne jamais afficher les trois simultanément.

Simon cherche à atteindre le téléphone. Sa priorité est compréhensible même quand il ne voit pas le joueur. S’il entend sa propre voix enregistrée, il s’arrête au premier mot puis se rapproche du son. Si le joueur l’a diffusée avant la rencontre, il le mentionne.

- E01 Simon, uniquement s’il a entendu B01 depuis l’extérieur — « Remets le début. Celui où je dis son nom. »
- E02 Simon, si la photo est montrée — « Retourne-la. » Au dos, il déchiffre l’annotation de Daniel. « C’était la porte qu’il fallait lever. Il s’y prenait toujours mal. »
- E03 Noa — « Tu t’en souviens ? »
- E04 Simon — « J’ai pas dit ça. »

La photo lui fait perdre le fil pendant six secondes, une seule fois. Cette pause est exploitable pour gagner le bureau ou se retirer. En cas de photo déjà emportée par Simon, ne jamais demander de la chercher sur le meuble. S’il inspecte le cadre vide, jouer E05 « T’as pris quoi, là ? » seulement s’il a vu Noa le prendre. Sinon, il regarde la poussière sur le meuble en silence.

La coupure annoncée par la télévision survient après le premier essai d’accès, à la transition entre deux prises de parole. Le téléphone filaire reste utilisable. Prévoir et montrer une alimentation de secours pour le répondeur via son témoin existant. S’il est impossible de le rendre lisible, déplacer la lecture sur le combiné avec une indication « Batterie de secours ». Réarmer le tableau crée un bruit net qui attire Simon. La lampe fonctionne encore. Le noir ouvre une possibilité de traverser. Aucun objectif obligatoire de réparation.

Au téléphone, afficher ces actions selon l’état réel.

- « Appeler Daniel » ouvre F. Si le message n’a pas été écouté, Daniel peut tout de même intervenir.
- « Diffuser l’ancien message » ouvre G si Simon peut l’entendre. Sinon, il suit la source s’il est à portée, ou Noa peut arrêter puis recommencer plus près. Indiquer « Trop loin pour entendre » par une observation de Noa uniquement si Simon est visible et continue son chemin.
- « Garder le combiné » écoute privée. La voix ne traverse pas la maison.
- « Raccrocher » ou s’éloigner remet le combiné en place sans téléporter Noa.

Si Noa ouvre de son plein gré, Simon dit E06 « Recule un peu. » Il passe à côté et file au bureau. Il ne saisit pas le joueur à l’instant où la porte s’ouvre. L’ouverture change le danger et les déplacements, elle ne choisit pas la fin à elle seule.

### F — La voix de Daniel

- F01 Daniel — « Dis-moi juste où il est. »
- F02 Noa selon dernière observation fiable — « Dehors. » / « Il est rentré. » / « Je l’entends plus. »
- F03 Daniel — « Bon. Tu peux te mettre à l’abri ? »
- F04 Noa — « Il veut écouter tes messages. »
- F05 Daniel après un silence — « Ah. Celui-là, je l’ai jamais effacé. »
- F06 Noa si B01 entendu — « C’était lui ? »
- F07 Daniel — « Il appelait tous les soirs. Même quand on venait de s’engueuler. »
- F08 Daniel — « Mets-moi sur haut-parleur. Et éloigne-toi du bureau. »

Proposer « Activer le haut-parleur », « Je veux sortir de là » et « Raccrocher ». Si la menace est déjà dans la pièce, utiliser une version courte F09 « Pose le combiné. Mets le haut-parleur. Va-t’en. » Ne pas obliger à rester immobile pendant huit répliques. Un appel interrompu peut reprendre à F08. Pas de délai artificiel de rappel.

Si haut-parleur actif, Daniel appelle Simon une fois. Le son doit parvenir jusqu’à lui. S’il est trop loin, il peut être attiré par une autre action, et Daniel répète son prénom une fois quand il arrive à portée. Le joueur peut aussi couper le haut-parleur. Si Daniel est déjà au portail, il reste au téléphone depuis sa voiture jusqu’à la fin de cet échange. Ne joue pas l’animation de la main sur une fenêtre distante. Adapter le geste à l’objet réellement touché, fenêtre, poignée ou bord du bureau.

- F10 Daniel — « Simon. »
- F11 Simon, à sa main qui se desserre — « Allez. »
- F12 Simon à Noa — « Coupe ça. »

Le joueur choisit réellement en coupant ou en laissant la ligne ouverte. Laisser au moins huit secondes après la fin des sous-titres, quinze en histoire. Arrêter le son est possible depuis le poste ou par la réponse « Je coupe » si Noa a encore le combiné. Sinon proposer de se taire ou de dire « Parle-lui ». Cette dernière action avance la scène sans attendre. Si Noa coupe, aller à G ou à la sortie protégée H selon son prochain geste. Simon ne perd pas la mémoire de l’appel.

Si la ligne reste ouverte et Simon entend encore Daniel, terminer le dialogue.

- F13 Simon — « Tu savais que ma clé marchait plus. »
- F14 Daniel — « Oui. »
- F15 Simon — « T’aurais pu me la demander. »
- F16 Daniel — « Tu me l’aurais rendue ? »
- F17 Simon, après une vraie hésitation — « Non. »
- F18 Daniel — « Voilà. »
- F19 Simon — « Elle t’a appelé ? »
- F20 Daniel — « Non. Et même si elle l’avait fait, je te l’aurais pas dit. »
- F21 Simon, presque un rire — « Ça, au moins, je te crois. »

Simon vient poser la clé à un endroit accessible, sur le rebord s’il est dehors ou sur le bureau s’il est entré. Faire entendre le métal puis les pas qui s’éloignent. Résolution 1. S’il n’a pas pu entendre F10, aucun dénouement à distance.

### G — Entendre son ancienne voix

Simon doit entendre une lecture continue de B01 et B02. S’il les a entendues plus tôt, il suffit de répondre à sa demande de réécouter B01. Il ne court pas vers le joueur pendant cette écoute. Sa respiration se cale une seconde sur la bande. Il anticipe à mi-voix le dernier mot de B03. L’enregistrement continue si Noa s’éloigne après l’avoir lancé.

- G01 Simon, juste avant le dernier mot — « … t’es. »
- G02 Simon — « Il l’a gardé combien de temps, ça ? »
- G03 Noa, si la date a été examinée — « Depuis avant qu’il change la serrure. »
- G04 Noa, sinon — « Je sais pas. »
- G05 Simon — « Y a d’autres messages ? »

Si la lecture a commencé avant D, ne valider cette scène qu’après la demande de Simon et la nouvelle écoute. Choisir « Lui faire écouter le reste », « Je vais appeler Daniel » ou « Ça suffit ». Le reste consiste uniquement en C10–C11 si le message existe, puis le bip de fin de liste. S’il n’existe pas, faire entendre le bip seul. Ne jamais fabriquer de message d’Alice. Si Noa appelle Daniel, revenir en F à F08 avec un raccord F22 « Il vient de s’entendre, Daniel. » Si Noa refuse, Simon s’éloigne du poste, hésite et laisse une vraie fenêtre de fuite vers H. Il ne faut pas répéter G01–G05.

Si la liste s’achève, Simon dit G06 « Tu lui diras que je suis passé. » Il se reprend. G07 « Non. Il va le savoir. » S’il est entré, il retourne la photo face au meuble si elle y est encore. Sinon, il laisse une empreinte sur le verre ou la vitre. Il garde sa clé. Résolution 2.

### H — Refuser de négocier

Cette route est jouable si le joueur ne touche ni à la photo ni à l’ancien message. Après avoir établi le danger, proposer de demander l’aide de Daniel par téléphone ou de l’interpeller directement à son retour. Le bruit du moteur est garanti après deux tentatives distinctes de Simon ou 100 secondes de présence active à partir de D, au premier des deux termes. Le véhicule s’arrête à distance. Le temps débloque une occasion. Il ne valide aucune fin.

- H01 Noa — « Je veux sortir de là. »
- H02 Daniel — « D’accord. Je reste en ligne. Dis-moi quand t’es loin de lui. »
- H03 Si Daniel attend déjà dehors et Noa n’a pas appelé, depuis le porche — « Noa ? Fais-moi signe, je te vois pas. »

Déclencher le signal de sécurité par une des actions suivantes. Confirmer au combiné lorsque Simon est dehors et les accès sont sécurisés. Ou rallumer deux fois la lampe depuis une fenêtre éloignée de Simon après l’arrivée de Daniel. Ou rejoindre Daniel par une sortie libre si Simon est entré. Proposer une commande contextuelle unique « Faire signe à Daniel » sans séquence de touches chronométrée. Si la lampe n’est pas récupérée, frapper deux coups depuis cette même fenêtre fonctionne. Afficher l’action disponible dans le carnet. Le joueur doit toujours disposer d’un passage ou d’un moyen de faire diversion.

- H04 Noa au téléphone — « J’suis à l’écart. Vas-y. »
- H05 Daniel, dehors à Simon — « Tu voulais me voir ? Je suis là. »

Le bruit du véhicule et la voix attirent Simon vers Daniel. Il suit une sortie utilisable. Si Simon est enfermé et Noa à l’abri dehors, finir depuis l’extérieur sur la vitre entre eux. La caméra reste du côté de Noa. Résolution 3.

### I — Capture et seconde chance

Pendant une intrusion, Simon poursuit Noa s’il le voit empêcher l’accès au poste ou s’il le surprend après un avertissement. Il tente de lui prendre la main qui tient l’objet ou de l’écarter. Au premier contact, bref geste mécanique qui s’interrompt. Laisser choisir « Lâcher l’objet » si applicable ou « Se dégager ». Une commande simple, au moins trois secondes, aucune obligation de marteler une touche. Relâcher l’objet le dépose à un endroit accessible. Noa peut fuir par le trajet laissé libre. Simon ne repart pas au contact pendant cinq secondes.

Au second contact sans avoir rompu la poursuite, image qui décroche, son de bande puis reprise avant le dernier choix dangereux. Aucune mort inventée de Noa. Donner un conseil correspondant à la cause réelle, par exemple « Il t’a vu entrer dans le placard. Coupe sa ligne de vue avant de te cacher. » Ne pas afficher ce conseil si le joueur a été repéré au bruit.

## 6. Les trois fins et le secret

Conserver les identifiants de sauvegarde existants pour la collection. Mettre à jour descriptions, libellés, fiches, résumés, succès et textes du menu qui interprètent ces fins. Distinguer une fin obtenue dans l’ancien montage dans l’historique si son sens a changé.

1. assiette — « La deuxième assiette ». Condition F21 et clé déposée. Daniel revient, voit la clé, la range puis sort l’assiette du haut. Noa « Tu m’avais dit qu’elle piquait. » Daniel « Lui, ça le dérange pas. » Il la pose sous le porche sans déverrouiller pour Simon. Garder cinq secondes de calme. Il peut aimer quelqu’un et lui interdire de rentrer.
2. vide — « Une place vide ». Condition écoute du dernier bip en G et départ confirmé. Daniel voit le voyant ou la trace laissée par Simon. Daniel « Il a entendu jusqu’au bout ? » Noa « Oui. Il connaissait la fin. » Daniel appuie sur lecture. Au premier « Daniel », il coupe. Générique.
3. cote — « De l’autre côté ». Condition signal ou sortie effective en H et mise à l’abri. Simon regarde Daniel sans avancer. Daniel ouvre à Noa un passage vers la voiture ou rejoint Noa derrière la porte selon leur position. Noa « Il va revenir ? » Daniel « Je sais pas. Ce soir, tu dors pas ici. » Aucune réconciliation imposée.
4. champ — « Hors champ », bonus indépendant. Après la panne, réécouter au combiné l’ancien message déjà entendu en entier. Sous le clic de fin, entendre Noa murmurer « Rembobine. J’étais pas encore là. » Conserver la réplique existante au retour dans le local comme rappel, avec un seul déclenchement par partie. Ce détail concerne le magnétoscope, il ne prouve rien sur Simon.

Une seule fin principale par partie. À la première résolution complète, annuler les fils concurrents de poursuite, panne, ancien retour, appels et dialogues. Rendre le contrôle après le fondu vers le local. Conserver les indices et les fins obtenues sans additionner les choix incompatibles entre tentatives.

## 7. Mise en œuvre des mécaniques d’horreur

### Perception de Simon

Conserver la navigation existante si elle passe les tests. Séparer ce que sait le scénario de ce que sait Simon. Sa mémoire contient dernière position vue, dernier bruit identifié, heure, accès essayé, réplique réellement entendue et source sonore en cours. Elle ne contient pas la position actuelle de Noa derrière un mur. Pour vérifier ce point, afficher ces données en mode développement et suivre une partie entière.

| Situation | Réaction | Comment Noa peut répondre |
|---|---|---|
| Un pas sur le gravier puis deux coups de métal | Il teste la porte. La clé échoue toujours dans le cylindre neuf. | Écouter, vérifier le battant, quitter la pièce. |
| Un son derrière le volet | Il cherche à voir si le bureau est accessible. | Éteindre la lumière, retirer sa silhouette, accepter qu’il voie la pièce. |
| Fenêtre forcée | Le premier mouvement soulève le cadre, le second le fait vibrer. Attendre au moins 8 secondes avant l’entrée, 14 en histoire. | Retenir la fenêtre ou lui laisser le passage pour contourner. Un maintien réussi ferme vraiment cette voie. |
| Télé allumée à distance du poste | Il vérifie une fois la source du son. | Passer derrière lui. La répétition immédiate du même leurre attire seulement son regard. |
| Il entend B01 | Il se tait, se retourne puis s’approche du son. | Couper, laisser jouer, gagner la sortie. |
| Il voit Noa entrer dans une cachette | Il s’arrête devant et laisse entendre sa respiration avant d’ouvrir. | Ressortir par anticipation ou utiliser la seconde chance. |
| Il perd Noa de vue | Il rejoint la dernière position observée puis vérifie un seul endroit plausible avant de revenir à son objectif. | Changer de pièce sans courir. |
| Il n’a ni vu ni entendu Noa | Il cherche le téléphone. | Observer et planifier. Aucun cri « Je te vois ». |

Réglages initiaux à vérifier à l’échelle réelle. Laisser au moins une seconde de réaction à découvert en lumière normale, deux dans l’obscurité à distance. Le contact très proche reste perceptible. Une porte pleine fermée bloque les tests de regard et de conversation directe. Un vitrage autorise la conversation uniquement près de l’ouverture, chacun du bon côté. Définir les canaux direct, vitre, combiné privé et haut-parleur. Une ligne filtrée par plusieurs cloisons ne valide pas une scène de reconnaissance. La photo exige visibilité, cadrage et durée continue. Remettre sa progression à zéro dès que le cadre descend ou que le joueur se retourne.

Le premier tour de maison se lit au son. Après une tentative contrée, Simon change de stratégie. Il ne recommence pas indéfiniment le même mouvement. S’il ne reste aucune entrée praticable, il demeure dehors, demande à écouter le poste et laisse la route H disponible. Si une porte est ouverte en cours de trajet, recalculer la route. Si la navigation se bloque, récupérer le dernier point atteignable puis changer de but. Aucune apparition dans le dos du joueur pour corriger le déplacement.

### Rythme, contrôles et objectifs

Chaque montée de peur doit avoir une cause, une information et une possibilité d’agir. Au départ, le premier clic du verrou apprend la règle. Au retour, le même son dit que quelqu’un d’autre connaît la règle. Pendant F, son arrêt signifie que Simon a hésité. C’est le même bruit joué trois fois, avec trois sens différents. Garde la musique discrète. Ne lance aucune percussion pour signaler une présence que le joueur n’a pas encore détectée.

Ne bouleverse pas les touches existantes. Affiche la touche configurée à côté du verbe concret. Si plusieurs actions se superposent, proposer une seule action prioritaire puis les alternatives sur une entrée distincte. Ordre conseillé — se dégager, retenir un accès, interrompre un son, parler, manipuler, examiner. La même pression ne peut pas décrocher puis raccrocher. Un maintien s’annule en reculant. Prévoir le mode bascule. Ne jamais bloquer la caméra pour un monologue. Faire une place visible aux commandes de dialogue au clavier et à la manette uniquement si cette dernière est déjà prise en charge.

Un seul objectif en cours. Le carnet conserve séparément les faits et les gestes utiles. Éliminer « C’est fait », « Noté dans le carnet » répété, les listes de corvées après D et les messages qui annoncent une intrusion invisible. Si personne n’a vu Simon entrer, utiliser « Un bruit vient du bureau » uniquement si ce bruit a eu lieu. Éviter les notifications centrales quand une main, une poignée ou un sous-titre demandent déjà l’attention.

Les aides doivent dépendre de l’obstacle. Après 25 secondes sans progrès, un indice du monde, par exemple un déclic du poste ou Daniel qui reprend la parole. Après 50 secondes, un rappel facultatif dans le carnet qui correspond à une action disponible. Après 80 secondes, proposer une aide explicite que le joueur peut refuser. Ne jamais faire son choix à sa place. En cas d’arrivée de Daniel pendant F ou G, attendre la fin de la conversation ou son interruption pour proposer H. La voiture ne ramène jamais Daniel simultanément dans la pièce et au téléphone.

### Simplification des états

Séparer phase narrative, occupation de Simon, état du téléphone, alimentation et résolution. Les phases A à D sont ordonnées, E est un espace de décisions, F et G sont des interactions interruptibles, H est une issue disponible en parallèle et I un incident temporaire. Pas de transition F vers F qui recrée le même appel. Après une interruption, retourner dans E avec les informations réellement acquises.

Conserver à part l’ancienne bande B et le message récent C. Chaque piste possède une position, une durée écoutée, un nombre de lectures complètes et un historique des auditeurs présents. Un message diffusé dans une pièce vide ne devient pas automatiquement connu de Noa ou Simon. Une piste interrompue au milieu ne valide jamais le bip final. Pendant une lecture, une prise d’appel met la piste en pause. Un seul dialogue narratif au premier plan. Si le joueur s’en va, arrêter le choix de dialogue et libérer les commandes. Les sons du danger ne doivent pas disparaître sous les voix.

Créer des sauvegardes sûres après le départ, après la première conversation et avant une intrusion ou un choix critique. Conserver l’état des verrous, du courant, des objets, des communications et des indices observés. Au chargement, reconstruire une seule instance de chaque acteur. Reprendre une phrase interrompue à son début. Ne pas ressusciter une ancienne poursuite par-dessus une sauvegarde calme. Versionner le format. Si une ancienne sauvegarde de la ferme ne peut pas être convertie, conserver la collection et proposer de reprendre cette cassette depuis le début avec une explication.

### Travail des voix

Daniel parle en faisant autre chose. Il devient plus bref quand il a peur. Son « Oui » à F14 est immédiat, sans provocation. Simon de B parle un peu trop vite et s’inquiète malgré lui. Simon devant la fenêtre choisit ses mots, entend sa main bouger et baisse le volume lorsqu’il est contrarié. Son ancien et son nouveau timbre doivent être reconnaissables. Noa parle à voix basse et économise son souffle. Aucune narration qui explique l’émotion jouée.

Créer une table par identifiant de réplique avec locuteur apparent, texte français, condition, priorité, canal, variante, audio associé et reprise en cas d’interruption. Si une réplique possède plusieurs versions, suffixer les identifiants. Le téléphone filtre la voix une seule fois. À défaut d’enregistrement compatible, utiliser uniquement les sous-titres et le son de la pièce, et prévenir le joueur si les voix sont incomplètes. Ne pas appeler v_s_truc, v_s_assiette ou une autre vieille prise sous un texte neuf. Les anciennes phrases inchangées peuvent reprendre leur audio après vérification. Vérifier également les libellés de sauvegarde et l’interface du lecteur.

Sous-titres lisibles sur deux lignes, nom révélé seulement quand reconnu, pause entre deux interventions, option d’agrandissement et description sonore directionnelle. Attendre la fin de lecture du sous-titre avant de réduire le temps d’un choix. Laisser les répliques importantes consultables dans le carnet. Aucun son indispensable sans équivalent visuel. Ne pas surimprimer le bouton d’interaction sur une ligne de texte.

## 8. Recette obligatoire avant de me livrer le jeu

Produire un relevé avec pour chaque cas le résultat réel, la version testée et le défaut restant. Distinguer vérifié en jeu, couvert par un test de logique, et non testé. La compilation seule ne valide pas les comportements suivants.

| Test | Essai | Résultat attendu |
|---|---|---|
| 01 | Ignorer Daniel, le repas, le volet et la lampe. | Départ, bruit de clé et appel accessibles. Le prénom a une origine audible. |
| 02 | Verrouiller tout avant le départ. | Les fermetures tiennent. Aucun passage à travers la porte. Partie terminable par H. |
| 03 | Ouvrir la porte dès les premiers bruits. | Simon respecte la distance initiale, aucune capture automatique, D peut se jouer depuis le seuil. |
| 04 | Écouter B au combiné puis dans la pièce. | Seule la seconde écoute est susceptible d’attirer Simon. |
| 05 | Ignorer le téléphone. | C10 et C11 sauvegardés, aucun faux direct, aucune boucle de sonnerie. |
| 06 | Répondre à C puis consulter le répondeur. | La liste contient uniquement B. Aucun message récent inventé. |
| 07 | Rester caché plus de quatre minutes. | Daniel attend dehors, la partie ne se termine pas toute seule. Une action concrète de sortie est proposée. |
| 08 | Faire F sans avoir trouvé la photo. | Clé rendue, assiette au porche, retour au lecteur. |
| 09 | Couper le haut-parleur après F12. | Pas de F13 à distance. G et H restent possibles, aucun acteur figé. |
| 10 | Faire G avec puis sans C enregistré. | Nombre de messages juste, dernier bip atteignable, sortie vide. |
| 11 | Faire H sans lampe ni photographie et avec courant coupé. | Signal par la vitre ou confirmation au combiné. Fin cote possible. |
| 12 | Attirer Simon dedans, lancer la télé puis changer de pièce. | Vérification du leurre, dernière position crédible, cachette utilisable. |
| 13 | Essayer de parler et de présenter la photo à travers un mur. | Aucune validation. Test positif à refaire devant une vitre dégagée. |
| 14 | Montrer la photo puis la baisser et la relever. | Pas de reconnaissance pendant que le cadre est baissé, aucun étourdissement infini. |
| 15 | Se faire prendre deux fois puis reprendre. | Position sûre, objets cohérents, aucune double voix ou duplication de Simon. |
| 16 | Mettre en pause pendant une menace, éjecter pendant l’appel et reprendre après la panne. | Temps suspendu, pas de son résiduel au menu, état restauré. |
| 17 | Déclencher le bonus puis réécouter trois fois. | Un seul événement bonus, une seule fin principale. |
| 18 | Baisser les voix à zéro et activer les aides sonores. | Toutes les décisions et les directions restent compréhensibles. |
| 19 | Faire arriver Daniel exactement au moment où Simon rend la clé. | Une seule conclusion, aucun double retour de voiture. |
| 20 | Installer la version PC dans un nouveau dossier et lancer hors ligne. | Menu, chargement, une fin complète, sauvegarde et relance sans dépendance au poste de développement. |

Pour le premier essai, confie si possible la manette ou le clavier à quelqu’un qui ignore l’histoire. Après la rencontre, demande-lui ce que Simon veut, pourquoi il connaît le prénom de Noa, ce qui l’a attiré et ce qu’il est possible de faire. S’il répond « je dois juste attendre Daniel », retravaille D et E avant d’ajouter des effets.

## 9. Ordre de livraison

D’abord reproduire les problèmes et couper proprement l’ancien minuteur de fin. Ensuite réaliser le trajet court A → B → C → D → E → F avec les gestes, puis ajouter les routes G et H, ensuite les interruptions et la reprise I. Réintégrer les préparatifs facultatifs et les répliques contextuelles une fois ces routes vérifiées. Terminer par le son et les tests du build PC.

Garder le code du scénario lisible et les dialogues éditables dans les sources. Fournir une copie du script des voix et la liste des prises encore manquantes. Dans le bilan final, expliquer en quelques phrases comment jouer chaque fin, signaler ce qui a réellement été testé et indiquer les limites restantes. Je veux pouvoir relancer une partie, tenter l’inverse de ce que j’ai fait la première fois et constater que Simon s’en aperçoit.
