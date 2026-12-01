# Jugement : faisabilité et potentiel visuel

Juge : regard « faisabilité / potentiel visuel ». Question posée à chaque version : **est-ce qu'on peut le fabriquer
proprement en sprites 2D avec notre moteur, en ~30 min, et est-ce que ça sera beau à l'écran ?** Je ne juge pas la
fidélité au lore ni la qualité des dialogues, sauf quand ça touche l'image ou la fabrication.

Sources vérifiées pour ce jugement (pas seulement les synopsis) :
- les planches elles-mêmes (`pack/references/sprites/`) et les catalogues déjà faits (`catalogue/evan, evan_alt, erzo,
  erzo_alt, ashura, ink, luna`). Ceux d'Hanane, Sasaki, Darky et Metallix ne sont pas finis : pour eux j'ai regardé les
  planches à l'œil, à confirmer par leurs catalogues ;
- le moteur porté (`engine/README.md`, §7 décors, §10 vitesse, §13 ce qui manque) ;
- un comptage du temps de lecture des répliques déjà écrites dans chaque synopsis (~14 caractères/s + 0,6 s par réplique,
  la règle du moteur pour les sous-titres).

---

## 0. Ce que les planches et le moteur permettent vraiment (le terrain commun aux trois versions)

**Deux familles de planches, deux tailles.**

| Famille | Persos | Hauteur debout sur la planche |
|---|---|---|
| Sonic Advance 3 / Sonic Battle (petits sprites GBA) | Evan 33 px, Erzo 34, Ashura 35, Sasaki ~31-33 | ~33 px |
| Planches « custom » / style Mania | Luna 46, Ink 48, Hanane 49, Metallix ~50-54, Darky 56 | ~46-56 px |

Sans correction, Luna, Ink et Hanane font **1,4 fois la taille d'Evan** dans le même plan (le défaut « Eggman énorme à
côté d'un Tails minuscule » de l'ancienne version). Une mise à l'échelle non entière floute les pixels. Il faut donc
**deux facteurs entiers** (voir problème n° 2). Une taille de pixel strictement commune et des tailles de persos
cohérentes ne sont pas possibles en même temps : il faut le lui dire franchement.

**Ce qui manque sur les planches et touche les synopsis :**
- **Hanane** (79 images seulement, style Mania) : attente, marche, course, pousse, blessée, regarde en haut, accroupie,
  mort, boule / spin dash, rotations, poulie, ressort, suspendue, victoire, et **« Use Emeralds » (flash blanc)**.
  **Aucune attaque, aucune pose d'émotion.** C'est la planche la plus pauvre, et c'est elle qui porte les grands discours
  dans les trois versions.
- **Ashura** : pas de marche (seulement une petite marche de carte), une course patinée sur jets de flammes, **pas de lance
  du chaos qui voyage** (seulement des éclats sur place), **pas d'arrêt du temps** (seulement la téléportation en fondu),
  pas de coup de poing direct, pas de rire ni de larmes. La lance et l'arrêt du temps doivent être faits par le moteur
  (projectile + image figée désaturée) : ça se fait, mais `shot` (projectile) n'est pas encore réécrit.
- **Erzo** : ne **creuse** pas, pas de garde, pas de chope, pas de KO allongé ni de « se relève », pas de charge
  d'énergie sur place (on utilise `arme_le_poing`, `accroupi_pret_a_bondir`, `poings_entrechoques`, jamais la chute).
- **Evan** : pas de colère franche, pas de tristesse, pas de coup de poing, pas de garde, pas de KO, **aucune image où il
  est saisi / soulevé / étranglé**, pas de forme dorée (recoloration déjà dans le moteur : `skin='gold'`). La planche
  complémentaire `evan_alt` couvre colère, abattu, poings, garde, KO, se relever, charge d'énergie.
  Bonne nouvelle : `suspendu_deux_mains` et `avance_tire_par_la_main` (système de partenaire de Sonic Advance 3) rendent
  « Sasaki porte Evan » faisable (à confirmer côté Sasaki).
- **Ink** : pose **de dos** et demi-tours de dos : le gag « toujours de dos » est faisable partout. Pas de rire, de peur,
  de tristesse, de KO. Pas de bouche.
- **Luna** : la planche la plus riche pour les dialogues (grille de têtes : colère, choc, **pleure**, triste, heureuse…),
  `flamme_dans_la_paume`, grande tornade de feu, vortex, dash enflammé. **La seule qui peut pleurer à l'image.**
- **Darky** : gestes, marche, chute ; **Egg Mobile, boule à pointes, pinces, roues, pièces détachées** : ses machines
  existent, une « machine de bric et de broc » peut s'assembler avec ces pièces.
- **Metallix** : très complet (lame violette, boules à pointes, propulseurs, nombreuses poses) mais **bleu marine presque
  noir** : sur un décor de nuit il disparaît si on ne lui met pas un contour lumineux.

**Le moteur aujourd'hui** : décors peints **en plein air seulement** (coucher de soleil « gold », orage, aube) + fonds
abstraits ; **aucun décor intérieur, aucune interface Discord**, pas de projectile, pas de contour lumineux, échelle par
perso à régler. Écran partagé, vue scanner, sous-titres « Nom: texte », arrêts sur image, images d'impact noir et blanc,
contact au pixel : **déjà là**. Rendu mesuré : 30 min ≈ 1 h 15 à 5 h de calcul. Le vrai goulot n'est pas le rendu, c'est
**l'écriture des chorégraphies plan par plan et leur vérification**. Repère : Evan & Erzo vs Metallix = ~2 min 45 de combat
avec 2 héros.

**Ce que les trois versions ont en commun (donc à fabriquer quoi qu'on choisisse)** : la salle de classe #général, la
cour de l'école, le salon archivé + flash-back sépia, la corbeille, le toit du final ; l'arrivée de Metallix façon MunkyBoi
et le scan ; la dissolution en pixels du ban ; l'interface Discord (notifications, compteur, logs, /ban, fenêtre de
transfert de propriété, compte à rebours) ; Evan doré sur sa musique de 3 min 32.

---

## 1. Les notes

| Version | Note (faisabilité + potentiel visuel) | En une phrase |
|---|---|---|
| **Action** (`synopsis_action.md`) | **8 / 10** | La plus belle à l'écran et la seule où les 30 min viennent vraiment de l'action ; la plus chère, mais ses morceaux trop coûteux se simplifient sans rien casser. |
| **Drame** (`synopsis_drame.md`) | **7 / 10** | Les images les plus fortes à coût presque nul (cadre, interface), un final collectif très filmable ; mais elle démarre lentement, elle est très sombre, et elle demande trop aux planches les plus pauvres. |
| **Potes** (`synopsis_potes.md`) | **6,5 / 10** | La plus réaliste avec les planches et la moins chère ; mais la moins spectaculaire, avec trop de scènes dans la même salle et une logique qui passe par l'interface plus que par l'image. |

(Pour info : le juge « fidélité » classe Potes devant. Les deux regards ne disent pas la même chose ; l'arbitrage final doit
combiner les deux. Les greffes proposées ci-dessous vont dans ce sens.)

---

### Action — 8 / 10

**Forces**
1. **La durée vient de l'action, et chaque combat a son idée visuelle.** ~14-15 min de combat dans 7 arènes différentes
   (terrain au coucher du soleil, cour au crépuscule puis couloirs et toits, cour de nuit, salles qui se déchirent, escalier,
   toit). Chaque combat a une escalade et une image forte : la cour qui se vide au rythme du compteur (sc. 5), la tornade de
   Luna qui avale un ciel de bots (12), la chaîne de homing attacks d'Evan de bot en bot jusqu'au ciel (12, et elle reste à
   Evan seul), la salle qui se plie comme une feuille de papier (11, faisable comme une déformation de l'image entière),
   le noyau qui explose en arc-en-ciel des pouvoirs volés (19).
2. **Des règles qui se voient, donc qui se filment sans explication.** Le **noyau rouge dans le torse** de Metallix
   (s'allume à chaque copie) donne une cible aux gros plans d'impact **et** rend lisible un sprite bleu marine la nuit ; le
   **compteur de membres = barre de vie** ; l'**horloge de l'école = compte à rebours en temps réel** (03:32 au début de la
   musique, ban à 00:03 : trivial à calculer image par image dans notre moteur). Le final est déjà découpé seconde par
   seconde sur la carte de sa musique (§ 4.4) : c'est presque du code.
3. **Le départ le moins risqué des trois.** Le combat d'entraînement Evan / Erzo au coucher du soleil (sc. 3, à 1:20)
   réutilise exactement ce que le moteur sait déjà faire (décor « gold », chocs, calage musical) et remet tout de suite le
   niveau qu'il a aimé. Les lumières sont les mieux réparties : coucher de soleil, crépuscule violet et or pour le premier
   combat contre Metallix (pas la nuit noire), archive chaude, nuit, aube.

**Faiblesses**
1. **La plus chère.** 13 décors et ~15 min de chorégraphie (plus de 4 fois Evan & Erzo vs Metallix), avec quatre morceaux
   de bravoure coûteux : l'escalier en colimaçon qui tourne en 2,5D (sc. 16), la course de rage à travers trois salles et
   le hall qui se déchirent (14), ~300 bots à l'écran (1, 12, 16, 18), le décor qui s'efface salon par salon (1, 11).
2. **Les bots sont des Metallix gris plus petits** : même silhouette que le boss. Dans une mêlée, on ne sait plus lequel est
   Metallix ; et 300 sprites par image coûtent cher au rendu.
3. **Le perso le mieux fourni est mis de côté.** Evan (la planche la plus riche + la palette dorée déjà prête) est sans
   pouvoir de 19:10 à 28:25 et doré **~45 s** seulement. Plusieurs contacts n'ont pas d'images : Metallix « attrape Evan à la
   gorge » (14), Hanane « sur son dos, les deux mains dans la fissure » (19), Darky « le serre contre lui » (17), Erzo
   dans la pince (20). Le final se passe de nuit sous une faille rouge (attention au rouge).

**Scène d'essai qu'elle propose** : sc. 6 (arrivée de Metallix dans la cour) ou la rafale de 12 coups d'Erzo sur 12 temps.
Bonne, mais la sc. 6 se passe en plein air au crépuscule (décor déjà maîtrisé) : elle ne teste ni les intérieurs ni
l'interface, qui sont nos deux plus gros chantiers.

---

### Drame — 7 / 10

**Forces**
1. **Les meilleures images à coût presque nul, parce qu'elles passent par le cadre et l'interface.** Ink vu à travers la
   vitre de la porte au moment du ban (sc. 7) ; « Darky est en train d'écrire… » qui s'arrête (12) ; le curseur qui tremble
   sur « Confirmer », la même fenêtre que dans le flash-back (9 → 14) ; les cinq cages qui claquent avec un compte à rebours
   au-dessus de chaque tête (13) ; le scan bleu « METALLIX — MEMBRE — AUCUN RÔLE — MENACE : NÉGLIGEABLE » juste avant le
   /ban (22). Que des gros plans, aucune animation manquante.
2. **Le final collectif le plus filmable.** Sc. 21 (2:40) : chacun fait **une seule chose qui n'appartient qu'à lui**, dans
   un ordre logique (Ink fige → la machine de Darky ancre → Luna brûle les propulseurs → Ashura arrête le temps → chaos et
   feu → Hanane fait sauter le scanner → Erzo ouvre l'armure → Sasaki emporte Evan → homing attack). C'est déjà un
   découpage « un temps fort = un perso », facile à caler sur la musique ; Evan doré ~3 min à l'écran.
3. **La seule version avec un script de couleur scène par scène** (section 8), et un nombre de décors raisonnable (9),
   dont deux décors clairs et bon marché qu'on n'a pas ailleurs : la corbeille bleu pâle avec débris colorés (17) et le
   **puits vertical des paramètres** (19), fait de panneaux d'interface géants en parallaxe : presque que du texte,
   très lisible. L'écran coupé en deux où Metallix rejoue le combo d'Evan (6) utilise l'écran partagé qui existe déjà.

**Faiblesses**
1. **Démarrage lent à l'image.** Premier coup à **6:30**. Avant : 4 min 40 dans la même salle de classe, dont 2:10 à 80 % de
   dialogue. C'est le défaut n° 1 de l'ancien Grand Raid (« 5 min 30 de dialogue statique », doc 05).
2. **La plus sombre.** De 4:40 à 25:20, environ 15-17 min de nuit (noir coupé de lune, nuit sous projecteurs, violet
   fissuré), dont 8 min d'affilée (13:10 → 21:25) sans autre pause que la corbeille. Avec un Metallix bleu marine presque
   noir, c'est le risque « on ne lit plus rien » de l'ancienne version.
3. **Elle demande trop aux planches les plus pauvres.** Hanane (aucune pose d'émotion) porte le plus long monologue du
   film : avec les seules répliques déjà écrites, la sc. 15 est remplie à 78 % (1:40) et la sc. 16 à 75 % (0:55) ; une fois
   les dialogues complets, elles déborderont. Erzo « jaillit du toit (il a creusé) » (18 : sa planche ne creuse pas). Evan
   « tenu à la gorge » (18, 20 : aucune image, risque de sprites qui se chevauchent comme Evan / Hanane dans l'ancienne
   partie 2 à 2:30). « Mosaïque des sept couleurs » (20) : sept cases à 1080p = persos minuscules.

---

### Potes — 6,5 / 10

**Forces**
1. **La plus réaliste avec les planches.** Son tableau de risques suit les catalogues : Ashura sans lance qui voyage ni
   arrêt du temps (son chaos control ne sert qu'à se téléporter), Hanane qui ne se bat qu'à l'électricité et jamais en spin
   dash, aucun chevauchement (étreintes → tapes dans la main ; Metallix « étrangle » **à distance** avec la psychokinésie
   copiée sur Ink). La moins chère : 8 décors, ~10 min de combat.
2. **L'interface comme mise en scène bon marché et lisible.** L'**appel vocal** (grille d'avatars, anneau vert de celui qui
   parle, sc. 11) filme une scène de groupe **sans aligner huit sprites d'échelles différentes** ; la liste des membres où
   les noms glissent de « STAFF » à « MEMBRES » (13) ; le pop-up **[Accepter] / [Refuser]** avec le curseur qui hésite,
   puis le coup qui fend le plastron (19) ; le mur blanc de la purge qui avance dans la corbeille (17, 20) : clair, lisible.
3. **Des gros plans émotionnels qui existent vraiment sur les planches** : la flamme qui meurt dans la main de Luna (13 :
   `flamme_dans_la_paume` + ses têtes qui pleurent), la décharge involontaire d'Hanane (15 : le flash blanc « Use Emeralds »
   de sa planche), Darky qui fracasse la télé du best-of (« ADIEU LE BEST OF !!! », 21) : un gag avec un vrai impact. Et une
   image unique : #général, dernière salle debout, qui flotte dans le vide au milieu des débris des salons supprimés.

**Faiblesses**
1. **Peu d'arènes différentes.** #général sert dans 7 scènes (2, 5, 6, 19, 21, 22, 23), dont le premier combat contre
   Metallix et **tout le final** : un combat final dans une salle de classe limite les grands mouvements de caméra et la
   profondeur qu'il demande (« de la 3D dans l'environnement »).
2. **Lisibilité.** Sc. 5-6 : 2:50 dans une salle « lumières coupées, seule la télé éclaire » en rouge : exactement la
   scène rouge/noire reprochée à l'ancienne version (partie 1, 6:30-9:40). Sous-titres d'Ashura et Luna passés au gris
   pendant 10 min : moins lisibles sur fond violet ou sombre. « L'écran coupé en huit couleurs » (22) : illisible à 1080p.
3. **Le spectacle est plus mince.** La logique passe par des explications (8 règles ; Ink qui expose le plan en appel vocal)
   plus que par des images ; quatre persos retrouvent leurs pouvoirs en même temps (sc. 18), ce qui dilue l'image « force
   cachée des anciens » ; moins de minutes d'action (~10) pour le plus de dialogue (47 %).

---

## 2. La meilleure base

**La version Action**, parce que c'est elle qui donne le plus de raisons de regarder l'écran pendant 30 minutes, et que sa
logique est faite d'objets visibles (le noyau, le compteur, l'horloge) plutôt que d'explications. Elle répond le mieux à
« les 30 min doivent venir de l'histoire et de scènes d'action longues bien filmées ».

**À condition de la ramener à un coût tenable** (toutes ces coupes gardent l'idée de la scène) :

| Morceau coûteux | Version faisable |
|---|---|
| Escalier en colimaçon qui tourne (sc. 16) | Escalier droit filmé en plongée, ou mieux : le combat d'Ashura et Luna en bas d'un escalier simple, monté en alterné avec le **puits des paramètres** de la version Drame pour le vol de Sasaki |
| Course de rage à travers trois salles et le hall (14) | Deux décors (couloir + salle de classe) ; les passages de salle en salle se font en **traversant le mur** : coup → coupe franche → la salle suivante (une transition qui ne coûte rien) |
| ~300 bots gris (1, 12, 16, 18) | 20 à 40 **sentinelles boules à pointes** (elles sont sur la planche de Metallix, silhouette différente du boss), en trois couches de profondeur ; jamais confondues avec Metallix |
| Décor qui s'efface salon par salon (1) + salle qui se plie (11) | Garder le pliage de la sc. 11 (déformation de l'image, pas cher) ; en ouverture, icônes de salons qui s'éteignent + un seul pliage |
| Evan sans pouvoir 9 min, doré 45 s | Faire passer Evan en doré **sur le DROP de sa musique (1:58,5)** au lieu de 2:47,6 : ~1 min 30 de combat doré, comme le demande son retour sur le jeu (« il se bat lui aussi en supersonique, mais les autres l'aident ») |

---

## 3. Les meilleures idées à greffer depuis les autres versions

**Depuis Drame**
1. **Ink vu à travers la vitre de la porte** au moment du ban (« J'étais pas parano. ») : une image de cinéma pour le prix
   d'un masque. À mettre dans la sc. 8 d'Action (Ink reste seul pendant que la porte du couloir se referme).
2. **« Darky est en train d'écrire… » qui s'arrête**, puis la notification de ban : zéro coût, le moment le plus triste.
3. **Le puits vertical des paramètres** (panneaux géants « Vue d'ensemble », « Rôles », « Intégrations » en parallaxe,
   lumière bleu-blanc) : un décor clair et pas cher dans le dernier tiers, qui remplace l'escalier tournant.
4. **Les cages de bannissement** avec un compte à rebours au-dessus de chaque tête : un ultimatum lisible sans aucun contact
   de sprites.
5. **Le scan bleu « NÉGLIGEABLE » renvoyé à Metallix** juste avant le /ban, et l'**écran coupé en deux** où Metallix rejoue
   l'enchaînement d'Evan (avec **ses** coups à lui : boule à pointes, lame violette, jamais la homing attack).
6. **Le script de couleur scène par scène** (sa section 8), à refaire pour la version finale.
7. **La chaîne finale « un temps fort = un perso, un geste qui n'appartient qu'à lui »**, que la sc. 20 d'Action fait déjà
   à moitié : la compléter avec l'ordre de Drame.

**Depuis Potes**
1. **L'appel vocal** (grille d'avatars) pour la scène où ils montent le plan : une scène de groupe sans aligner huit sprites.
2. **Le pop-up [Accepter] / [Refuser]** proposé à Erzo, curseur qui hésite en très gros plan, puis le coup qui fend
   l'armure : à greffer sur la rafale de 12 coups d'Erzo (sc. 18 d'Action) juste avant « NÉGLIGEABLE, hein ? ».
3. **La flamme qui meurt dans la main de Luna** en très gros plan quand elle perd son rôle (sc. 12 d'Action).
4. **L'étranglement à distance par la psychokinésie copiée** : remplace toutes les prises « à la gorge ».
5. **« ADIEU LE BEST OF !!! »** : Darky qui fracasse la télé (par exemple pour boucher la faille ou couper un relais) : un
   gag avec impact, rare dans un film où l'humour est surtout parlé.
6. **Le mur blanc de la purge** qui avance dans la corbeille : la corbeille reste claire et l'urgence se voit.
7. **La liste des membres** où les noms changent de rubrique et de couleur (sans toucher aux couleurs des sous-titres).
8. **La décharge involontaire d'Hanane** avec son flash blanc « Use Emeralds » : premier signe de sa force cachée, avec une
   image qui existe sur sa planche.

---

## 4. Ce qui doit absolument être corrigé dans la version finale

1. **Script de couleur obligatoire, et plus jamais de longue nuit.** Les trois versions ont 13 à 17 min de nuit ou de
   violet sombre (Action : 9 min d'affilée de 14:20 à 23:30 ; Drame : 8 min de 13:10 à 21:25 ; Potes : la salle rouge des
   sc. 5-6). Règles : pas plus de ~3-4 min de suite dans la même lumière sombre sans une scène claire (archive chaude,
   corbeille bleu pâle, puits des paramètres bleu-blanc, crépuscule) ; nuit = **lune bleue claire**, pas du noir ; le rouge
   seulement dans la vue scanner et la faille, **moins de 15 s d'affilée** ; **contour lumineux sur Metallix** (bleu-blanc)
   dès que le fond est sombre, plus ses yeux et son noyau rouges. Le contour lumineux n'existe pas encore dans le moteur :
   à faire avant la scène d'essai.
2. **Règle d'échelle écrite noir sur blanc.** Famille Sonic Advance 3 / Battle ×3, famille custom / Mania ×2 dans un même
   plan → Evan 99 px, Erzo 102, Ashura 105, Sasaki ~96 / Luna 92, Ink 96, Hanane 98, Metallix ~104, Darky 112. Zooms des
   plans fixes en multiples de 3 pour que les deux familles restent en pixels entiers. Le lui annoncer franchement : les
   pixels n'ont pas la même taille entre les deux familles (sinon c'est Hanane 1,5 fois plus grande qu'Evan, ou du flou).
3. **Aucune mise en scène qui demande une image qui n'existe pas.** À réécrire : les prises « à la gorge » (Action 14,
   Drame 18 et 20) → psychokinésie à distance ; Erzo qui creuse (Drame 18) → le toit explose, coupe, Erzo en
   `propulse_vers_le_haut` ; Hanane sur le dos de Metallix (Action 19) → plan très serré sur ses mains et le noyau, ou elle
   s'accroche avec ses images « suspendue » en un seul plan court ; étreintes → tapes dans la main ou gros plan.
   Hanane ne fait **jamais** sa boule / spin dash verte (elle ressemblerait à Evan) : son électricité est un effet posé sur
   ses poses debout, course, pousse et « Use Emeralds ».
4. **Hanane ne peut pas porter un long monologue en plan fixe.** Ses discours (Drame 15, Action 15, Potes 16) sont découpés
   en répliques courtes, montés en champ-contrechamp avec ceux qui écoutent (Evan, Erzo, Sasaki, Luna et ses têtes
   expressives), avec une avancée lente de caméra et un changement de lumière. Pas plus de 2-3 répliques d'affilée sur elle.
5. **Le premier coup avant 2 minutes.** Garder le combat d'entraînement Evan / Erzo au coucher du soleil en ouverture
   (Action, Potes). Pas de bloc de plus de ~2 min de dialogue dans la même salle avant la première action.
6. **Écrans partagés : 3 cases au maximum à la fois** (comme les trois cases d'Evan & Erzo vs Metallix). Sept ou huit
   cases (Drame 20, Potes 22) rendent les persos illisibles à 1080p : les enchaîner par paires ou en coupes sur les temps.
7. **Figurants et sbires reconnaissables.** Les sbires ne doivent jamais avoir la silhouette de Metallix (prendre ses
   sentinelles boules à pointes) ; les membres PNJ ne doivent pas ressembler à un héros recoloré dans le même plan que lui ;
   20-40 sprites de foule au maximum, en couches.
8. **Un nombre de décors fixé dès maintenant : 9**, chacun avec 2-3 lumières, plutôt que 13 décors différents.
   (1) cyberespace (bleu nuit, serveurs en papier) ; (2) terrain / cour au coucher du soleil (le décor « gold » existe) ;
   (3) #général (soir chaud → noir sous la lune → plein jour) ; (4) cour de l'école avec préau et tour de l'horloge
   (crépuscule → nuit → ruines) ; (5) couloir (lune bleue + pulsation d'alarme) ; (6) salon archivé (lampe chaude +
   flash-back sépia clair) ; (7) corbeille (bleu pâle, débris colorés, mur blanc de la purge) ; (8) puits des paramètres
   (bleu-blanc) ; (9) toit de la tour de l'horloge (nuit → or d'Evan → aube). Tous **en couches avec premier plan flou**
   (pupitres, grillages, branches) pour la profondeur qu'il demande. Les intérieurs n'existent pas dans le moteur : c'est
   le chantier n° 1.
9. **Budget de dialogue mesuré sur le texte, pas estimé.** Avec seulement les répliques déjà écrites, certaines scènes sont
   presque pleines : Drame 15 (78 %), 16 (75 %), 10 (57 %) ; Action 21 (59 %), 10 (49 %), 15 (47 %) ; Potes 16 (57 %),
   23 (54 %). Une fois les dialogues complets, il faut soit couper, soit allonger la scène et la remplir de plans de
   réaction et de gestes. Calculer le temps de lecture de chaque scène par script, total ≤ 45 %, chaque scène de dialogue
   ≤ 2 min 30.
10. **Le compte à rebours ne ment jamais.** S'il est en temps réel (Action), il est calculé à partir du numéro d'image et sa
   valeur de départ est réglée au montage final ; s'il ne l'est pas (Drame, Potes : 10:00 lancé puis « 00:03 » 5 min plus
   tard), il faut le rendre réel. Toujours dans la zone de sécurité, au-dessus des glitchs.
11. **Evan doré se bat au moins 1 min 30**, au sol (rebonds, homing attack, spin dash), jamais en vol ; Sasaki l'emmène en
   l'air avec les images de partenaire de Sonic Advance 3 (à vérifier au catalogue de Sasaki).
12. **Les sous-titres gardent leur couleur.** Pas de sous-titres gris (idée de Potes) : la perte de rôle se montre dans la
   liste des membres et sur l'aura, pas sur le texte qu'on doit lire.
13. **Ce que le moteur doit savoir faire avant la scène d'essai** (dans l'ordre) : décor intérieur en couches (#général) ;
   kit d'interface Discord (notifications en haut à droite, compteur, logs, /ban, fenêtres) ; projectile (lance du chaos)
   + copie et renvoi ; contour lumineux ; règle d'échelle à deux familles ; dissolution en pixels du ban.

---

## 5. La scène d'essai (30-60 s) qui montrerait le mieux le style final

**« L'intrusion » : #général la nuit, de la chute du compteur jusqu'à la première copie.** Elle existe dans les trois
versions (Drame 3-6, Action 5-7, Potes 4-6), donc elle reste utile quelle que soit la version gagnante. Et elle teste en
une minute **tout ce qui est nouveau ou risqué** : le premier décor intérieur avec profondeur, une nuit lisible avec un
Metallix sombre, l'interface Discord, la vue scanner, les gros plans de dialogue avec sous-titres et petites voix, un
projectile copié puis renvoyé, une image d'impact. (La rafale de 12 coups d'Erzo sur la musique est une bonne deuxième
scène d'essai, mais le calage musical a déjà été prouvé par Evan & Erzo vs Metallix : elle apprend moins.)

| Temps | Plan | Ce que ça vérifie |
|---|---|---|
| 0-6 s | Plan large de #général, lumières chaudes, télé du best-of ; notifications « Kévin a été expulsé »… en haut à droite, le compteur 1 024 → 87 ; au fond, des PNJ qui partent en pixels | décor intérieur en couches (pupitres flous au premier plan), interface, dissolution |
| 6-12 s | Gros plan Evan : « /ban Metallix » → « PERMISSION REFUSÉE » ; « C'EST MON SERVEUR ! » / Hanane : « Techniquement, il était à moi avant. » | champ-contrechamp, sous-titres couleur + petites voix, mélange des deux familles d'échelle |
| 12-22 s | Les lumières s'éteignent (nuit lune bleue), la télé passe au rouge, rayon, fumée, silhouette, **yeux rouges**, le souffle des propulseurs fait voler les feuilles | lisibilité de nuit, contour lumineux sur Metallix, la séquence MunkyBoi |
| 22-38 s | Vue scanner : EVAN — PROPRIÉTAIRE — MENACE : ÉLEVÉE ; ERZO — MEMBRE — NÉGLIGEABLE → très gros plan « NÉGLIGEABLE ?? » ; SASAKI — « MERCI POUR LE LIEN. » → Sasaki baisse la tête, silence | vue scanner, rythme comique puis peur, rouge limité à des inserts courts |
| 38-50 s | Ashura (téléportation, jamais de marche) : « Tant que le staff est là, tu touches à rien. » Lance du chaos → elle entre dans le torse, **le noyau s'allume**, « DONNÉE COPIÉE : LANCE DU CHAOS » → renvoyée, image d'impact noir et blanc, Ashura traverse le tableau | projectile, sens des effets, contact, arrêt sur image, décor qui casse |
| 50-58 s | Très gros plan Luna (tête qui crie) : « ASHURA ! » ; contrechamp Metallix, immobile (image fixe) | gros plan expressif, perso immobile = image fixe |

Durée : ~58 s. Si elle est bonne, le reste du film est une question de quantité, pas de technique.
