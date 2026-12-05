# FPE : Le Dernier Fondateur — Le Grand Raid II — DÉCOUPAGE DE RÉFÉRENCE

Sources : `story/film2/scenes/s01…s41.json` (battements `#i`), `story/film2/demandes.md` (fait foi), `script.md` (table musicale, perdue dans s41.json).
Règle d'or : **les répliques sont mot pour mot** (désignées ici par `#i`, jamais réécrites). Les combats peuvent être enrichis.

## 0. Rappels transverses (valables pour toutes les scènes)

- **Combats** (demandes.md) : CONTINUS — aucun arrêt ni coupe au milieu d'un combo ; la caméra **suit chaque coup** (travelling, recadrage, léger zoom sur l'impact, tremblement court) ; **ralenti bref à l'impact** (≈ 0,3–0,6 s à 25–35 %) puis reprise sèche ; traînées de vitesse, poussière, débris, ondes de choc. Pauses autorisées seulement quand un perso parle ou est épuisé. Toujours lisible : on comprend qui frappe qui.
- **Réalisme** : décors et effets réalistes (lumière, ombres, brume, profondeur en 3–5 plans, particules, fumée volumétrique, éclairs réalistes) ; les persos restent des sprites mais **étalonnés** (ombre portée, teinte de la lumière ambiante, contre-jour, légère lueur des effets sur eux).
- **Noms à l'écran** : uniquement les noms du serveur. Captions de formes : `SUPER EVAN`, `DARK EVAN`, `DARK ASHURA`, `SUPER ASHURA`, `HYPER ERZO`, `BURNING LUNA`, `SUPER INK`, `SUPER HANANE`, `MODE SUPER METALLIX`. Jamais « Shadow / Knuckles / Blaze / Silver / Surge / Sans / Méphiles / Cream » à l'écran (exception à trancher : réplique s03 #18, voir § Problèmes).
- **Lignes d'interface** : les « répliques » dont le nom est un intitulé (COMPTEUR, STATUT, Rôle actuel, MENACE, ANALYSE, Installation, Réserve restante…) et les didascalies en style notification (`#` marqués **UI**) = **panneaux Discord à l'écran, mot pour mot, non parlés**. Les intitulés `Premier/Deuxième/Troisième/Quatrième essai`, `Dernier entraînement` (s15) = **cartons de montage** (l'intitulé seul à l'écran, le reste = action à filmer).
- **Messages écrits** (s21 #2–4, #21–23) : bulles de message Discord à l'écran **+** voix du perso (sous-titre normal).
- **Sous-titres** : « Nom: texte », couleur par perso (pack/docs/02) ; à choisir : Chann (rose crème `#f0a0c0`), Sasaki (orange `#f08c00`), Metallix (rouge acier `#c00020`), Chronox (violet `#8a2be2`, contour vert pâle), Le Maître (or pâle `#d8c48a`), Itsu (bleu acier `#5a7fa8`), figurants (blanc).
- **Durée d'une réplique** = max(1,5 ; (0,82 + 0,041 × car.) × 1,15) + 0,33 s. Dialogue total : **39:42**. Film : **57:48** (générique d'intro 35 s dans s01, générique de fin 60 s dans s40).

## 1. Décors (13)

| id | Description réaliste (ce qu'on voit, profondeur) | Variantes lumière/état | Largeur utile | Scènes |
|---|---|---|---|---|
| `livre` | Vieux livre relié cuir sur un pupitre en bois, obscurité, halo de bougie/lampe chaude, poussière en suspension ; pages crème où des illustrations (style aquarelle) apparaissent et l'encre s'écrit seule. | sombre (s01) ; page blanche lumineuse (s40) | 1 écran (gros plans + plongée) | s01, s40 |
| `chambre` | Maison d'Evan : chambre (lit défait, couverture qui pend, table de nuit + téléphone, fenêtre), salle de bain (lavabo, miroir, horloge visible), couloir, entrée où **la porte et une fenêtre sont côte à côte**. Coupe latérale de la maison pour la traversée en sprint. | jour matin (s01) ; nuit bleutée, écran du téléphone qui éclaire (s41) | 3 écrans (chambre → sdb → entrée) | s01, s41 |
| `reunion` | Salle de réunion de l'école FPE : grande table, chaises (une vide = Erzo), écran géant mural, poste informatique de Chann, coin d'Itsu (désactivé, voyant), baies vitrées donnant sur la cour. Sert aussi de « salle principale » (s07 : canapés, trousse de soin). | jour (s02, s08, s12) ; fin d'après-midi tendu (s05) ; soir abîmé, bandages (s07) ; alarme rouge **brève** (s16) ; réparée, lumineuse (s39) | 1,5 écran | s02, s05, s07, s08, s12, s16, s39 |
| `cour` | Cour de l'école FPE (le cœur du film) : école réaliste à étages (toit accessible, fenêtres), lampadaires, bâtiments vides et maisons de membres autour, salons = petits bâtiments, au loin d'autres quartiers du serveur ; sol pavé qui se fissure. Plans : ciel / bâtiments lointains / école / cour / premier plan (débris, grilles). Toit de l'école = sous-décor. Coin calme à l'écart (jardin, stèle d'Alfa). | jour (s06) ; quarantaine (dôme transparent) ; crépuscule orangé assiégé (s16–s18) ; cratères et poussière (s20) ; ciel noir à glitchs rouges (s24–s26, à **alterner avec des éclairages d'effets** pour rester lisible) ; lumière dorée des formes (s28) ; aube (s37) ; reconstruction, chantier (s38) ; nuit sur le toit (s07) | **8 écrans** + boucle (poursuites, projections à travers bâtiments) | s06, s07 (toit), s16–s18, s20, s22–s26, s28 (sol), s32, s33, s37, s38 |
| `ciel` | Ciel au-dessus du serveur FPE : couches de nuages, l'école et la cour minuscules en bas, horizon courbe d'îles-serveurs, lumière volumétrique. Pour combats aériens et poursuites verticales. | crépuscule sombre (s28–s30) ; ciel strié d'erreurs (s26+) ; illuminé par les 5 formes (s28 #38) ; trouée vers l'espace (s33, s35) | défilement infini 3 axes (tuiles) | s23 (#50–51), s28, s29, s30, s33, s35 |
| `ecole_int` | Intérieur de l'école : long couloir (casiers, néons, portes), porte blindée sécurisée, **salle secrète anti-raid** (écrans, câbles, caisson en verre avec noyau d'énergie instable, relais secondaire), tableau couvert de schémas (flashback). | néons qui grésillent + combat (s27) ; flashback chaud, désaturé (s27 #21–26) | couloir 4 écrans (boucle) + salle 1,5 écran | s27 |
| `espace` | Espace Discord : vide bleu-violet profond, nébuleuses, îles-serveurs flottantes (icônes rondes géantes), portails, lignes de données. | normal (s03 #38, s04 #83) ; serveurs morts en fragments (s09 #0–4) ; boucliers par centaines (s12) ; relais extérieur (s19) ; espace profond loin du serveur, très noir avec les étoiles, lumières des membres (s30–s37) | défilement infini (parallaxe 4 couches) | s03, s04, s09, s12, s14 (vue), s19, s30–s32, s34, s36, s37 |
| `poppy` | Hall d'une usine de jouets colorée : tapis roulants, grues, caisses, néons rose/bleu, mascottes géantes, balcon de vocal. Joyeux mais inquiétant. | unique | 2,5 écrans | s03 |
| `snowdin` | Village enneigé réaliste façon Snowdin : maisons en bois avec lumières chaudes, sapins, neige qui tombe, guirlandes, panneau d'accueil, au loin forêt et brume. Plusieurs maisons traversables (projection de l'admin). | jour paisible ; glitch (musique déformée, pans de décor qui disparaissent en pixels) ; ravagé par le Chaos Blast (neige soufflée, maisons arrachées) ; effondrement final | 5 écrans | s04 |
| `usine` | Atelier de Chronox : salle des capsules (une vide « prototype 01 », une « modèle 02 », puis des dizaines en rangées sur plusieurs niveaux), câbles, écrans de statistiques de serveurs, couloirs industriels à portes blindées (poursuite) ; **même kit** pour l'intérieur du relais (s19 : passerelles autour d'un noyau). | pénombre → lumières qui s'allument rangée par rangée (s09 #30) ; alarme ; relais (lumière cyan, flux d'énergie) puis explosion (s19) | couloir 6 écrans (boucle) + salle 2 écrans | s09, s19 (s12 en images sur l'écran) |
| `temple` | Temple-académie sur une montagne : grande cour dallée, marches, porte principale monumentale, bâtiments du camp (dortoirs, salles), symboles de rôles gravés, lanternes, montagnes et serveurs flottants au fond ; parcours d'obstacles, zone obscure, chambre d'Evan (petite pièce, lit, photo de groupe). | jour (s10, s13) ; exercices (s11) ; soir (chambre) ; simulation : porte explosée, énergie noire, puis reconstitution en pixels (s13) | 4 écrans | s10, s11, s13, s21 |
| `sommet` | Sommet de montagne : pierre plate, sol de terre (cercles tracés), rochers à traverser, herbes et vent, vue panoramique sur les serveurs flottants dans l'espace. | après-midi doré (s14) ; montage jour/coucher (s15) | 2 écrans | s14, s15 |
| `memoire` | Fond pour souvenirs et espace mental : noir profond, vignettes de souvenirs (cadres flous, désaturés, grain), petites lumières qui apparaissent ; « vocal Discord » souvenir pour Alfa. | noir (s31) ; flashbacks (s24, s25 #39, s29 #35, s31, s36 #38–56) ; flashs du Maître (s23, s26, s32) | 1 écran | s23, s24, s25, s26, s29, s31, s32, s34 (#22), s36 |

## 2. Personnages et formes

| Perso | Planche | Formes (scène) | Pouvoirs utilisés |
|---|---|---|---|
| Evan | `evan2` (pas de Super Sonic dedans, vérifié : planche entièrement bleue) | normal ; aura bleue propriétaire (s06) ; aura bleue stable après entraînement (s15+) ; **Dark Evan** (s24–s25) = `darkevan` ; **Super Evan** (s29–s37) = **`darkevan` recoloré en doré** (forme aux piquants dressés) | vitesse, homing / spin dash, coups, accélérations courtes et images résiduelles, déviation de projectiles, absorption/renvoi du rayon (s23), interface propriétaire (rôles), **Kamehameha** (s34–s36, en Super seulement) |
| Ashura | `ashura` | normal ; **Dark Ashura** (s24–s25) = `darkashura` ; **Super Ashura** (s28–s35) = `ashura` recoloré doré (les nuanciers en bas de `darkashura` donnent une palette dorée de référence) | Chaos Spear, Chaos Control (téléportation et arrêt du temps), Chaos Blast, coups rapides |
| Ink | `ink` | normal ; aura cyan intense (s20) ; **Super Ink** (s28–s35) = recoloration blanc/or | télékinésie (objets, persos, bulle, débris), lévitation, vagues d'énergie |
| Luna | `luna` | normal ; **Burning Luna** (s28–s35) = animation `transformation_burning` existante | flammes (cercle, colonne, tourbillons, boules de feu), soins (s07) |
| Erzo | `erzo` (+ `erzo_alt` pour gags) | normal (ne vole pas) ; **Hyper Erzo** (s28–s35) = recoloration blanc/rose scintillante (vole seulement sous cette forme) | force, frapper le sol (plaques, fissures), coups de poing |
| Hanane | `hanane` | normal ; grosse aura verte (s18) ; **Super Hanane** (s28–s35) = `transformation_puissance` + recoloration | électricité verte (à dessiner par le moteur), vitesse |
| Sasaki | `sasaki` | normal | vol à deux queues, canon (objet à dessiner si absent ; endommagé s27, réparé s35, détruit s36–s37), technique |
| Darky | `darky` | normal | machines/robots, soucoupe |
| Chann | `chann` (Cream) | normale | informatique, barrière de modération, brèche, anti-raid (catalogue à faire) |
| Chronox | `chronox` (Méphiles base) puis `chronox2` (cristal, s26–s36) | base s04–s25 ; cristal s26–s36 (même taille !) ; désintégration s36 | téléportation, rayon noir de suppression (sphère noire + lignes rouges d'erreur), projectiles noirs, explosions d'énergie, interfaces/archives, encaisse et grandit |
| Metallix | `metallix2` (Ultimate) ; `supermetallix` | modèle 02 (s06, s16) ; unités en série (s09, s19, s27) ; 3e unité s17 → Super (s17, s22) | vitesse, analyse (HUD), contres, adaptation, briser le temps figé (s20) |
| Administrateur | `sans` | — | interface de modération ; supprimé en pixels |

**Sans sprite — solutions proposées**
- **Le Maître** (53 répliques, s10–s15, s21, flashs s23/s26/s32) : silhouette **dessinée par le moteur** : vieil homme en longue robe de dojo + manteau à capuche, longue barbe blanche, visage dans l'ombre du capuchon (on ne voit que la barbe et un éclat des yeux), **mains derrière le dos** = pose de base. 6 poses fixes à produire : debout mains dans le dos (face/profil), main tendue, assis sur la pierre, dessine au sol avec un bâton, lance (feuille / projectiles / rayon noir), sourire (gros plan barbe). Petite respiration (pas d'animation de marche complexe : glisse lente des pieds sous la robe). Alternative moins chère : recoloration grise d'une pose `darky` idle (mains derrière les hanches) + capuche, mais risque de confusion avec Darky.
- **Itsu** (apparence Metal Sonic, immobile ; 5 répliques en s39) : pose fixe `metallix` (film 1) `face_tete_basse` / `regard_bas`, **recolorée** (bleu acier mat + voyant sur la poitrine rouge → blanc s05 → vert s39) pour ne pas être confondu avec Metallix ; s39 : bascule vers `neutre` (tête relevée) + regard vers la fenêtre (`tourne_la_tete`).
- **Alfa** (souvenirs seulement) : **avatar rond Discord** + pseudo dans des interfaces de vocal/messages (s24 #32–34), sur l'icône du serveur (s24 #12, stèle s38), et dans les illustrations du livre (s40 #10) en silhouette lumineuse avec son avatar. Jamais de sprite.
- **Fondateurs du camp** (foule + Fondateur 1 et 2) : Fondateur 1 = `evan_alt` recoloré (orange/brun), Fondateur 2 = `erzo_alt` recoloré (vert/gris) ; foule = 10–20 silhouettes recolorées et désaturées tirées des planches inutilisées (`evan_alt`, `erzo_alt`, `metallix` film 1, recolorations de `chann`) + **badge de rôle** au-dessus. La foule ne parle pas.
- **Organisateur** (s10) : hors-champ derrière un comptoir ; on voit un **formulaire d'inscription Discord** qui se remplit (Nom / Serveur / Nombre de membres) + avatar rond qui s'allume quand il parle.
- **Modérateur Poppy** (s03) : `sasaki` recoloré (vert) ; son marteau de bannissement (s03 #35) = animation `coup_de_marteau` de `sasaki` recolorée.
- **Fondateur Poppy** (s03) : `evan_alt` recoloré violet, pose fixe.
- **Membres Poppy / Membre inconnu** : celui qui hurle dans le vocal (s03 #4) = avatar rond + anneau vert de vocal ; le dragueur (s03 #18–22) = `erzo_alt` recoloré rose ; « Huggy Wuggy » = silhouette bleue poilue dessinée (déguisement) qui traverse l'écran ; membre à quatre pattes = recoloration d'une pose accroupie.
- **Membres FPE** (s32, s38) : silhouettes recolorées en arrière-plan + avatars ronds flottants pour les « lumières » (s31 #31–36, s32).

## 3. Besoins d'animations par planche (à cataloguer : `catalogue/<clé>.json`)

- **evan2** : dort allongé (lit) ; tombe du lit ; se relève ; tient le téléphone (gros plan, objet composé) ; regarde le téléphone ; court, sprint, dérape, saute par la fenêtre ; s'assoit sur une chaise ; assis contre le mur essoufflé ; assis à l'écart tête basse ; **marche calme mains détendues** (s22, essentiel) ; coup de pied (s04) ; projeté contre un mur ; combos poings/pieds, homing attack, spin dash ; bloque d'une main (s23 #5) ; esquive à image résiduelle ; dévie des projectiles ; attrape et projette (s23 #22) ; porte un perso en courant (s04 #75, composition) ; bras levés pour protéger (s13 #43) ; à genoux épuisé ; bras tendus qui absorbent (s23 #41) ; sphère d'énergie entre les mains (section BLASTS) ; atterrissage ; s'incline (s21) ; attrape une feuille ; yeux fermés concentré ; poing tendu (s37) ; tombe assis ; reçoit une claque ; jette le téléphone (s41) ; émotions : agacé, surprise/choc, rire, gêné, triste tête basse, larme (s32), sérieux, sourire en coin, pointe du doigt, bras croisés si présent.
- **darkevan** : transformation bleu → sombre (présente sur la planche) et retour (inverse) ; combos déchaînés ; course/vol à travers une explosion ; retient Ashura (chope). **Recolorée dorée = Super Evan** : transformation (s29), vol + traînée, flotte dans l'espace, concentration aura yeux fermés (s31), **Kamehameha** (section KAMEHAMEHA de la planche : charge aux hanches → poussée), bras qui tremblent, cri, détransformation (s37), dort en flottant.
- **ashura** : assis jouant au Uno (cartes en main, 15 cartes) ; tapes sur la tête (Itsu) ; Chaos Spear ; Chaos Control (disparition/apparition) ; coups rapides, coup de pied après téléportation ; charge + Chaos Blast (`chaos_burst`) ; coup au ventre → à genoux souffle coupé ; au sol ; se relève difficilement ; porté par Evan ; main sur l'épaule (s12) ; bouche bée ; tremble de rage ; poing tendu ; dépose une fleur ; tient la main de Luna. Super (doré) : vol, Chaos Spears dorées, saisit le bras de Chronox, Chaos Control, tombe essoufflé, perd la forme.
- **darkashura** : transformation (explosion sombre, yeux blancs), frappes répétées vers le sol, Chaos Blast sombre, repoussé, retour à la normale.
- **ink** : Uno (pose un +4) ; télékinésie (soulever un perso, débris, bulle, immobiliser, rattraper plusieurs persos en l'air) ; lévitation ; coups assistés ; aura intense ; attaque frontale soutenue (clash) ; projeté ; essoufflé debout ; soulève des structures (s38). Super : recoloration + vol.
- **luna** : gros plan appel vidéo (soupir, colère, cri) ; soigne (à genoux) ; cercle/colonne/tourbillons de flammes, boules de feu ; saisie au poignet ; projetée ; main devant la bouche ; étreinte ; claques sur la tête ; prend la main ; regarde l'heure / téléphone. Burning : `transformation_burning` + vol.
- **erzo** : entre sans frapper, repart ; bras croisés (manque : à composer) ; frappe le sol ; coup de poing puissant ; s'accroche à un bras ; projeté à travers un mur et revient ; au sol ; fait craquer ses poings ; tombe dans le vide (s35 #28) ; rires/colère/choc. Hyper : recoloration + vol + poing géant.
- **hanane** : entrée ; blague ; sourire qui disparaît ; charge électrique (effets moteur) ; frappe électrique par-derrière ; reçoit un coup de coude ; surgit en l'air aura géante ; **rayon à deux mains** ; vitesse ; remet la couronne à Evan (souvenir s31 #6). Super : `transformation_puissance` + recoloration.
- **sasaki** : tir de canon (canon = objet), tir volontairement à côté ; vole à deux queues ; **porte Evan en vol** (manque : composition) ; examine ; branche un câble ; regarde des mesures ; crie ; canon qui surchauffe et perd des pièces ; travaille sur un nouveau canon ; main levée vers le ciel.
- **darky** : arrive ; « Non » choqué ; projeté (s06 #21) ; active des machines ; crie vers le ciel ; main levée ; blasé ; rit.
- **chann** : tape à l'ordinateur ; allume l'écran ; ouvre/referme un dossier ; barrière de modération (mains levées) ; projetée contre un mur ; aidée à se relever ; règle le caisson ; tend le dispositif ; main levée vers le ciel ; ferme les yeux exaspérée ; crie.
- **chronox** : **marche lente** (s04, s13, s17) ; apparition/téléportation ; bloque d'une main ; attrape et projette ; coup au ventre ; gros plan des yeux ; tourne la tête ; ouvre une interface ; charge sphère noire + rayon ; applaudit ; debout sur un lampadaire ; descend ; saisit poignet/bras/cou ; explosion d'énergie ; s'élève ; projectiles ; encaisse ; rire ; sourire ; recule.
- **chronox2** : transformation depuis la base (cross-fade + cristaux), coups rapides, onde noire, grande sphère + rayon, cri, encaisse le Kamehameha, désintégration en particules (moteur).
- **metallix2** : atterrissage en cratère ; relève la tête, yeux qui s'allument ; disparition-frappe ; contres ; attrape et projette ; coup de coude ; pied sur le torse ; charge dans la main ; à genoux ; yeux qui s'éteignent ; vibration (transformation) ; tourne la tête ; brise le temps figé ; plaque Ashura. Unités en capsule, incomplètes (assombries, pièces manquantes).
- **supermetallix** : aura dorée, ruée extrême, frappe, charge géante, retour couleur normale (fondu vers `metallix2`), regarde ses mains, fissures, explosion.
- **sans** : marche, parle, consulte une alerte, interface de modération, projeté à travers des maisons, se relève, rampe, disparaît en pixels.

## 4. Interface Discord (inventaire)

- **Compteur de membres** : s02 #23 (106) → #37 (105) ; s04 #1 (8 421) puis #33 (chute) ; s07 #25 (téléphone, 101) ; s32 #13–17 (en ligne 9 → 63) ; s39 #23 (qui monte).
- **Panneau grand écran / stats** : s02 #22–25 (courbe descendante) ; s12 #1 (images de l'usine) ; s12 #11–13 (ALERTE GÉNÉRALE).
- **Notifications** : s02 #36 ; s04 #18, #24–26, #49 ; s05 #33 ; s05 #13 (recherche, aucun résultat) ; s09 #38 ; s16 #1–2 ; s19 #8 ; s41 #13.
- **Rôles au-dessus de la tête / interface perso** : s04 #37, #55 ; s06 #28 (propriétaire) ; s13 #7 ; s26 #17, #21 (sur chaque perso) ; s37 #41.
- **Appel vidéo / vocal** : s01 #9–28 (Luna, Ink et Ashura derrière) ; s41 #2–10 (appel) ; s03 #4 (vocal Poppy) ; souvenirs vocal Alfa s24.
- **Messages** : s21 #2–4, #20–23 ; s03 #41–42 (compte rendu) ; s07 #26–27 (page du camp).
- **Écrans de laboratoire** : s09 #14–15, #18–19, #25, #33 ; s27 #7–8, #44.
- **HUD de Metallix (rouge, style scanner)** : s06 #8, #12, #24, #33 ; s16 #11, #34 ; s20 #43–44, #65 ; s22 #20–21, #29.
- **HUD d'Itsu** : s16 #19–20 ; s39 #34.
- **Interface de Chronox (violet, dossiers)** : s04 #81 ; s17 #8, #15–16 ; s24 #8, #12, #22–23.
- **Alertes de suppression** : s15 #20 ; s20 #35–36 ; s23 #33, #39–40 ; s04 #49 ; s13 #18.
- **Anti-raid / dispositif** : s28 #8–9 ; s31 #1–2 ; s32 #31 ; s36 #27, #31–32 ; s36 #81–84 (fin de menace).
- **Jauge canon de Sasaki** : s35 #23–26.
- **Camp** : s11 cartons d'exercice (#0, #14, #23), compteur de problèmes + chronomètre (#3, #5), ÉCHEC (#6, #19), classement (#32, #35) ; s15 cartons d'essais ; formulaire d'inscription s10.
- **Chronomètre 01:00** : s18 #17–41 (visible en coin, battements de cœur).
- **Quarantaine** : s06 #43–44 (dôme + panneau).
- **Cartons titres** : s01 #34 (titre du film), s28 #32, s40 #22 (FIN) ; captions de formes s17 #16, s24 #40, #42, s29 #50.

## 5. Musique (ambiance par scène, dossiers `assets/music/libres/…`)

| Scènes | Ambiance | Piste conseillée |
|---|---|---|
| s01 livre | piano nostalgique (souvenirs du film 1) | 07_flashback_nostalgique |
| s01 réveil → générique | comédie légère, puis **rock entraînant** pour le générique | 02_soiree_potes → 10_generique (intro) |
| s02 | quotidien calme, une pointe de mélancolie (compteur) | 02_soiree_potes (bas) |
| s03 | **comique**, coupures brutales et silences gênants | 02_soiree_potes (coupée net) |
| s04 | joyeux (Snowdin) → distorsion progressive → **horreur** à l'arrivée de Chronox → silence puis basses profondes (Chaos Blast, marche lente) | 02 → 03_tension_intrusion → 04_arrivee_mechant |
| s05 | tension sourde | 03_tension_intrusion |
| s06 | combat tendu | 05_bataille_epique (fight_them…) |
| s07–s08 | triste, introspectif ; nuit sur le toit | 06_tristesse_perte |
| s09 | suspense industriel, révélation des capsules, poursuite | 03 → 04 |
| s10 | solennel / léger | 02 (calme) |
| s11 | comique puis montage léger, fin mélancolique | 02 → 06 (fin) |
| s12 | montage d'alerte | 03_tension_intrusion |
| s13 | menace → **héroïque malgré la défaite** → révélation calme | 04 → 08_espoir_remontee |
| s14 | contemplatif (vent, peu de musique) | 07 (bas) |
| s15 | léger puis **rock motivant** | 08_espoir_remontee |
| s16 | combat de groupe | 05_bataille_epique |
| s17 | menace écrasante | 04_arrivee_mechant |
| s18 | **battements de cœur + chronomètre**, puis silence | 03 (pulsé) |
| s19 | action rapide | 05 |
| s20 | combat → montée orchestrale (clash d'Ink) → **silence** à sa disparition → mystère (chaussures rouges) | 05 → silence → 08 (2 notes) |
| s21 | émotion douce (au revoir du Maître) | 07 |
| s22–s23 | **thème rock épique**, impacts synchronisés sur la musique (beats.json) | 05 (dream_raid / arclight) |
| s24 | silence (#13) puis flashbacks tristes | 06 → 07 |
| s25 | **rock agressif**, guitare saturée → retombée émotionnelle | 05 (vilified) → 06 |
| s26 | menace / chaos | 04 |
| s27 | action dans les couloirs → tension décision | 05 → 03 |
| s28 | **chœurs héroïques** (transformations) → combat aérien épique | 08 → 05 (symphonic metal) |
| s29 | dramatique, intime | 06 |
| s30 | combat désespéré → **quelques notes de piano** seules | 05 → piano |
| s31 | piano, souvenirs, longs silences | 06 / 07 |
| s32 | orchestre progressif, chœurs chaleureux | 08_espoir_remontee |
| s33 | dernier élan héroïque | 05 |
| s34–s36 | **rock orchestral, montée continue jusqu'à la victoire** (orchestre, guitare, batterie, chœurs) → silence total (s36 #78) | 05 (orbital_colossus / boss_battle) |
| s37 | joie, comédie | 09_epilogue_joyeux |
| s38 | calme, recueilli | 07 (forget_me_not) |
| s39 | comédie douce | 09 |
| s40 | version acoustique / émotionnelle du thème → générique de fin | 07 → 10_generique (fin) |
| s41 | silence + notifications, gag | aucune |

Manques : un vrai piano doux et une piste « comédie gênée » libres de droits sont à trouver (OpenGameArt / Soundimage) et à créditer.

## 6. Scènes

### ACTE I : APRÈS LA TEMPÊTE

## s01 — Être fondateur — I — 2:20 (dialogue 1:24) — mixte (dialogue + montage générique)
`livre` (sombre) puis `chambre` (matin). Evan (normal), Luna en appel vidéo, Ink et Ashura derrière elle.
- #0–6 : noir, bruit de pages ; le livre apparaît, s'ouvre ; illustrations animées du film 1 (Metallix, école, moments calmes) ; l'encre s'écrit ; narration d'Evan (#2, #4, #6) ; #3 page tournée sur Evan et les membres face à Metallix ; #5 le livre se ferme. (~30 s)
- #7–8 : fondu vers la chambre ; Evan dort, couverture qui pend ; sonnerie → chute du lit (gag, plan fixe large).
- #9–28 : appel vidéo : écran du téléphone en gros plan (Luna plein cadre, Ink et Ashura au Uno derrière) en champ-contrechamp avec Evan au sol ; #16 criquets (silence comique) ; #19 Luna crie (zoom brusque) ; #24 Ink pose un +4 (insert) ; #28 fin d'appel, écran noir du téléphone.
- #29–32 : salle de bain, miroir, gros plan horloge (#31) ; sprint à travers la maison (travelling latéral), il ignore la porte et sort par la fenêtre.
- #33–34 : **générique d'intro 35 s** : vignettes du quotidien du serveur (Uno, Chann à l'ordi, Darky et ses machines, Sasaki qui bricole, Erzo qui s'entraîne, Hanane, Itsu immobile) sur rock ; carton titre #34.

## s02 — Un serveur qui se vide — I — 1:50 (dialogue 1:43) — dialogue
`reunion` (jour). Evan, Luna, Ashura, Ink, Chann, Itsu (désactivé).
- #0–5 : Evan entre en dérapant, percute une chaise, s'assoit (plan large, une seule prise).
- #6–14 : Chann à l'ordinateur, Ink range ses cartes, Ashura et ses 15 cartes ; #7 plan sur Itsu, tête baissée, voyant rouge qui clignote ; échanges en gros plans.
- #15–20 : la chaise vide (insert), silence #17.
- #21–34 : l'écran géant s'allume — **UI** #22–25 (courbe, 106 membres) ; #30 gros plan visage d'Evan.
- #35–38 : **UI** notification #36, compteur → 105 (#37), tous regardent.
- #39–50 : plan de partenariats ; #46 Chann ouvre puis referme « PROJET A.R. » (insert écran).
- #51–53 : Ashura tapote la tête d'Itsu ; aucune réaction.

## s03 — Le pire partenariat de l'histoire — I — 1:25 (dialogue 1:15) — dialogue (comédie)
`espace` (portail) → `poppy` → `espace`. Luna, Ink, Modérateur, Fondateur Poppy, Membres (voir solutions).
- #0–2 : portail Discord, arrivée devant l'usine.
- #3–8 : chaos : Huggy Wuggy poursuit un membre, vocal qui hurle (#4, avatar + anneau vert), membre à quatre pattes (#5) ; #6–7 silences gênants (plan fixe sur leurs visages).
- #9–16 : le modérateur ; #15 regard Luna/Ink.
- #17–24 : le dragueur derrière Ink ; #23 Ink le soulève en télékinésie et le dépose au fond (effet cyan réaliste).
- #25–34 : le fondateur ; #33 long silence.
- #35–37 : dispute, marteau de ban, Luna ouvre un portail, départ immédiat (coupe brutale de la musique).
- #38–42 : dans l'espace ; Luna au téléphone ; **UI** compte rendu #42.

## s04 — Un serveur prometteur — I — 2:45 (dialogue 1:52) — mixte (combat)
`snowdin` (jour → glitch → ravagé) ; `espace` (#83). Evan, Ashura (normaux), Administrateur (`sans`), Chronox (base), membres figurants.
- #0–5 : arrivée à Snowdin, vie du village ; **UI** COMPTEUR #1.
- #6–16 : l'administrateur ; visite montage rapide des salons (Ruines, Snowdin, Waterfall, Hotland, CORE en vignettes) #11–12 ; dialogue en marchant.
- #17–31 : **UI** #18, puis #24–26 en cascade ; #27 musique déformée, membres figés, décor qui disparaît au loin ; #30 commandes annulées (UI).
- #32–37 : **UI** compteur qui chute (#33) ; ombre derrière l'admin ; #36 impact : l'admin traverse plusieurs maisons (caméra qui suit la trajectoire, ralenti sur le premier mur) ; **UI** rôle #37.
- #38–47 : Chronox émerge des interférences ; silence (#39) ; #43 très gros plan des yeux.
- #48–50 : l'admin rampe, Chronox tourne la tête, **UI** #49, disparition en pixels.
- **Combat 1 — Evan puis Ashura vs Chronox (base)** #51–78 — Chronox domine totalement, sans effort.
  - imposé : #52 coup de pied d'Evan bloqué d'une main → Evan projeté contre un mur ; #54–55 **UI** rôle MEMBRE ; #58–59 Chronox avance lentement ; #60 Chaos Spears esquivées, une arrêtée à main nue, téléportation + coup de pied → Chronox recule à peine ; #63 enchaînement rapide d'Ashura bloqué, Ashura au sol ; #65–67 aura rouge, sol qui tremble, **CHAOS BLAST** (neige soufflée, maisons projetées, Evan derrière un mur) ; #68–70 écran rouge **court** (2–3 s, pas plus), silhouette qui marche à travers l'énergie (contre-jour, basses) ; #72–73 coup au ventre, le Blast s'éteint net, Ashura à genoux ; #75–78 Evan saisit Ashura en pleine course, Chaos Control, flash blanc.
  - enrichissement : avant #63, 6–8 s d'échange continu d'Ashura (téléportations multiples, Chronox pare sans regarder, caméra qui tourne autour) ; Evan tente un deuxième assaut raté pendant #63 (il est repoussé d'un revers) ; ralenti à l'impact du coup au ventre.
  - durée combat ≈ 45 s.
- #79–83 : Chronox seul ; interface #81 avec l'ancienne image de Metallix ; #83 vue extérieure : l'icône du serveur se fissure et disparaît.

### ACTE II : LE RETOUR DE METALLIX

## s05 — Une mauvaise nouvelle — II — 0:58 (dialogue 0:52) — dialogue
`reunion`. Evan, Ashura (blessé), Luna, Ink, Chann, puis Erzo, Darky, Sasaki, Hanane ; Itsu.
- #0–16 : réapparition brutale, Ashura au sol, Evan contre le mur essoufflé ; #13 **UI** recherche sans résultat.
- #17–28 : Erzo entre et repart (#21) ; entrée Darky, Sasaki, Hanane (#24) ; gag #27–28.
- #29–33 : bruit métallique dehors, Itsu bipe, voyant rouge → blanc 1 s (insert) ; **UI** #33.

## s06 — Le revenant — II — 1:55 (dialogue 0:57) — combat
`cour` (jour, puis dôme de quarantaine). Tous les membres (normaux), Metallix (`metallix2`, modèle 02 à 50 %).
- #0–13 : cratère, poussière qui retombe, Metallix se relève ; arrivée du groupe ; **UI HUD** #8, #12.
- **Combat 2 — groupe vs Metallix** #14–43 — Metallix domine d'abord, le groupe ne gagne que par la coordination.
  - imposé dans l'ordre : #14 Evan frappé avant la fin de sa phrase → traverse la cour, percute le mur ; #16 Ashura contré à chaque coup ; #17 débris d'Ink traversés ; #18 coup d'Erzo (vitres qui tremblent) ; #20 Erzo projeté sur Darky ; #22 tirs de Sasaki + coup électrique d'Hanane dans le dos + cercle de flammes de Luna ; #24 **UI** ; #25 sortie du cercle, coup de coude sur Hanane, ruée vers Sasaki ; #26 barrière de Chann brisée ; #28 rôle propriétaire + aura bleue ; #30–32 combo d'Evan entièrement bloqué, plaqué au sol, pied sur le torse, **UI** #33, charge #34 ; #35 Ink le repousse ; #37 attaque groupée (Ashura derrière, Luna+Hanane même point, Erzo frappe le sol, Sasaki, machines de Darky) ; #38 brèche de Chann ; #40 bulle d'Ink + Chaos Control court ; #41 tir groupé → éjecté par la brèche ; #43 quarantaine (dôme qui se referme sur tout le serveur, **UI** #44).
  - enrichissement : après #18, court échange Erzo/Metallix (3 coups de poing, le dernier attrapé) ; pendant #30, travelling circulaire autour d'Evan qui frappe sous tous les angles ; chaque blocage = étincelles ; ralentis sur #14 et #41.
  - durée ≈ 60 s.
- #45–50 : épuisement, plan large du groupe ; #50 gros plan des mains d'Evan + flashs de ses échecs (mini-flashback 3 s).

## s07 — Le propriétaire inutile — II — 1:10 (dialogue 1:03) — dialogue
`reunion` (salle principale, soir) puis `cour` toit (nuit). Evan, Ink, Luna, Erzo, Ashura, Sasaki.
- #0–22 : Luna soigne Ashura, Sasaki examine ; Evan à l'écart ; Ink s'assoit à côté (deux plans rapprochés) ; #17 les autres se tournent.
- #23 : Evan sort.
- #24–28 : nuit sur le toit, lumières du serveur ; téléphone **UI** #25 (101 membres), page du camp #27 ; long doigt hésitant puis validation.

## s08 — Une absence nécessaire — II — 0:57 (dialogue 0:53) — dialogue
`reunion` (jour). Evan, Luna, Ashura, Ink, Chann, Erzo.
- #0–11 : annonce ; #8 Evan passe la gestion à Ink (UI rôle discrète).
- #12–23 : Erzo bras croisés ; gag #22 (tout le monde le fixe, plan de groupe).
- #24 : Evan traverse un portail ; Ink le regarde se refermer.

### ACTE III : LE POIDS DU RÔLE

## s09 — L'enquête d'Ashura et Erzo — III — 1:25 (dialogue 0:59) — mixte (poursuite)
`espace` (serveurs morts) → `usine`. Ashura, Erzo, Metallix (série), Chronox (base).
- #0–10 : fragments de décors flottants ; traces d'énergie ; bras robotique sous une plaque (#5).
- #11–15 : portail caché → installation ; câbles, écrans ; capsule vide + **UI** #14–15.
- #17–29 : deuxième capsule **UI** #18–19 ; vidéo du combat de s06 sur écran ; **UI** limiteur #25.
- #30–36 : les lumières s'allument rangée par rangée, la caméra recule : des dizaines de capsules (plan large spectaculaire) ; nom CHRONOX à l'écran (#33).
- **Poursuite — Ashura et Erzo vs Metallix (série)** #37–45 : capsule qui s'ouvre, **UI** #38, yeux rouges en rangée ; course dans les couloirs (travelling latéral continu, décor en boucle), Erzo défonce des portes, Ashura se téléporte entre les tirs ; #43 Erzo percute le Metallix devant la sortie ; Chaos Control. Enrichissement : un tir frôle Erzo, une passerelle s'effondre derrière eux. ≈ 18 s.
- #46–51 : Chronox arrive, consulte les enregistrements, carte de Discord.

## s10 — Bienvenue chez les fondateurs — III — 0:58 (dialogue 0:49) — dialogue
`temple` (jour). Evan, Organisateur (hors-champ + formulaire), Fondateurs 1 et 2, foule, Le Maître.
- #0–2 : plan d'ensemble du temple sur la montagne, foule ; symboles gravés.
- #3–17 : inscription (formulaire **UI** qui se remplit) ; rires des fondateurs.
- #18 : tenue d'entraînement (Evan garde son apparence, petit accessoire : bandeau/serviette).
- #19–26 : le Maître en haut des marches, mains dans le dos, silence de la foule ; #24 aparté d'Evan (petite police).

## s11 — Un entraînement catastrophique — III — 1:10 (dialogue 0:44) — montage (comédie)
`temple` (exercices → soir, chambre). Evan, Le Maître.
- #0–13 : carton #0 ; serveur fictif (fenêtres flottantes : dispute, staff absent, bot cassé, événement) ; Evan court partout ; compteur de problèmes + chrono, **ÉCHEC** #6.
- #14–22 : carton #14 ; parcours ; Evan traverse un mur ; tout s'effondre derrière lui ; ÉCHEC #19.
- #23–29 : carton #23 ; zone obscure ; chute dans un trou (#25).
- #30 : montage d'échecs (4–5 vignettes rapides, Evan dernier).
- #31–38 : le soir dans la chambre ; **UI** classement #32 puis #35 ; photo de groupe FPE (insert), sourire qui disparaît.

## s12 — Discord en état d'alerte — III — 1:15 (dialogue 1:07) — dialogue + montage
`reunion` puis `espace` (montage). Ashura, Erzo, Chann, Luna, Ink.
- #0–8 : images de l'usine sur l'écran.
- #9–14 : montage à travers Discord : serveurs qui ferment, boucliers qui se lèvent par centaines ; **UI** #11–13.
- #15–31 : carte des zones ; plan pour le relais ; Ashura/Luna (#27–31, plan à deux, tendresse).
- #32 : départ d'Ink et Ashura.

## s13 — Le dernier test — III — 2:20 (dialogue 1:45) — mixte (combat)
`temple` (jour → simulation détruite → reconstitution). Evan, Le Maître, Fondateurs 1 et 2, foule, Chronox (simulation), membres fictifs.
- #0–8 : rassemblement ; **UI** #7, auras.
- #9–18 : explosion de la porte, énergie noire ; Chronox ; #17 rayon noir à travers le Maître, pixels ; **UI** #18.
- #19–33 : panique ; #23 flash 2 s de Snowdin et de l'admin ; Evan se place devant les bâtiments.
- **Combat 3 — Evan vs Chronox (simulation)** #34–44 — Chronox domine complètement ; Evan protège.
  - imposé : #35 Evan contrôle ses déplacements, dévie les impacts loin des bâtiments, éloigne Chronox des membres cachés ; #37 projeté, se relève, refrappé, retombe ; #43–44 rayon noir, Evan bras levés devant les gens.
  - enrichissement : Evan attire Chronox vers la cour vide par des feintes ; il rattrape un débris qui allait écraser des membres ; chaque chute plus dure (ralentis courts).
  - ≈ 30 s.
- #45–49 : écran blanc ; le décor se reconstitue en pixels, Chronox disparaît, le Maître intact.
- #50–66 : révélation ; #61 le Maître tourne la tête ; #65 main tendue.

## s14 — Ce qu'est réellement un fondateur — III — 1:40 (dialogue 1:32) — dialogue
`sommet` (après-midi doré, vent). Evan, Le Maître.
- #0–1 : plan large du sommet et des serveurs flottants.
- #2–15 : questions/réponses en plans rapprochés alternés.
- #16–19 : le Maître dessine un cercle puis de petits cercles (inserts au sol).
- #20–29 : fin ; #28 le Maître se relève.

## s15 — Le véritable entraînement — III — 1:25 (dialogue 0:51) — montage
`sommet` (montage du jour au coucher). Evan, Le Maître.
- #0–1 : concentration de l'énergie (aura qui se resserre).
- #2–8 : cartons « Premier essai » … « Quatrième essai » ; rocher traversé (#2–4), parcours sans rien toucher (#6), déviation de projectiles en protégeant un point derrière lui (#7), accélérations courtes (#8).
- #9–13 : la feuille ; Evan disparaît, réapparaît derrière le Maître (image résiduelle de la feuille).
- #14–29 : carton « Dernier entraînement » ; dispositif anti-cheat bleu ; rayon noir du Maître, **UI** #20 ; le dispositif se fixe au rôle d'Evan.
- #30–31 : aura bleue stable, la caméra s'éloigne du sommet.

### ACTE IV : LA CHUTE DU SERVEUR FPE

## s16 — La deuxième intrusion — IV — 1:25 (dialogue 0:41) — combat
`reunion` (Chann, Itsu) / `cour` (crépuscule). Chann, Erzo, Luna, Hanane, Darky, Sasaki, Itsu, Metallix (`metallix2`), Chronox (#40–42).
- #0–5 : alarmes **UI** #1–2 (lumière rouge brève) ; appels sans réponse.
- #6 : main métallique qui perce la quarantaine.
- **Combat 4 — Erzo, Luna, Hanane, Darky, Sasaki (+Chann) vs Metallix** #7–34 — équilibré, le groupe gagne grâce à la coordination et à Itsu.
  - imposé : #13 plaques soulevées par Erzo, coup électrique d'Hanane, flammes de Luna ; #14 tir « raté » de Sasaki qui fait tomber une structure derrière le robot ; #15 machines de Darky ; #17 permissions de Chann ; #18–21 Itsu capte, **UI** #19–20 (montage parallèle salle/cour) ; #26 machines détruites, Erzo agrippe le bras, Luna brûle les articulations, décharge d'Hanane ; #28–31 « TIRE » : Erzo lâche au dernier moment, le projectile touche le noyau (ralenti) ; #32–33 à genoux, attaque Luna+Hanane, yeux qui s'éteignent ; **UI** #34.
  - enrichissement : échange continu au début (Metallix esquive tout, contre Erzo deux fois) ; caméra qui suit le projectile de Sasaki de la sortie du canon jusqu'au noyau.
  - ≈ 40 s.
- #35–42 : silence, joie ; applaudissements ; tous se retournent.

## s17 — Cinquante pour cent — IV — 1:02 (dialogue 0:35) — mixte (combat bref)
`cour` (crépuscule). Mêmes + Chronox (base), nouvelle unité Metallix → Super Metallix.
- #0–11 : Chronox debout sur un lampadaire, descend ; **UI** #8.
- #12–17 : un nouveau Metallix tombe du ciel ; vibration, énergie jaune, armure qui change, sol qui se fissure ; **UI** #15–16, aura dorée.
- **Démonstration — Super Metallix vs groupe** #18–20 — écrasement total, ≈ 12 s : Erzo frappé dès son élan, Luna esquivée, éclairs d'Hanane dispersés par l'aura, Darky et Sasaki projetés dans l'école, protection de Chann ; charge géante (#20).
- #21–27 : « Stop » ; le robot reprend sa couleur ; Chronox avance vers Erzo.

## s18 — Une minute — IV — 1:55 (dialogue 1:07) — combat
`cour` (crépuscule, poussière). Hanane, Erzo, Luna, Chronox (base).
- #0–16 : Hanane et Erzo à voix basse ; Hanane recule derrière les bâtiments ; face-à-face Erzo/Chronox.
- **Combat 5 — Erzo (+Luna) vs Chronox** #17–41 — **chronomètre visible en temps réel** (01:00 → 00:00 = 60 s d'écran ; battements de cœur) ; Chronox joue avec eux.
  - imposé : #19 coups bloqués, Erzo détruit le sol pour gêner Chronox ; #21 projeté dans un bâtiment, traverse le mur, revient aussitôt ; #22–24 gag ; #25 frappé dans le dos ; #27 colonne de flammes, arrivée de Luna ; #31 attaque combinée flammes + poings ; #33 poignet de Luna saisi, Erzo percute le bras ; #34 projetés ; #36–40 Chronox comprend.
  - enrichissement : entre les repères du chrono, ne jamais laisser de trou : Erzo enchaîne sans fin (uppercut, poing au sol, pavés lancés) ; inserts de 1 s sur Hanane qui charge (aura verte qui grossit).
- #41–44 : 00:00 ; Hanane au-dessus de l'école, aura géante ; **rayon** qui engloutit Chronox, la poussière envahit la cour.
- #45–54 : silence ; la fumée se dissipe, Chronox intact ; #54 il apparaît devant Hanane (coupe sèche).

## s19 — Ink et Ashura, mission extérieure — IV — 0:50 (dialogue 0:25) — combat
`espace` (relais extérieur) → `usine` (intérieur du relais). Ink, Ashura, Metallix incomplets. **Carton** « Quelques minutes plus tôt » (#0).
- #1–3 : relais géant flottant, flux d'énergie.
- **Combat 6 — Ink et Ashura vs Metallix incomplets** #4–6 : couloir, deux robots immobilisés, Chaos Spears ; progression méthodique vers le noyau (ils ne détruisent que ce qui gêne). ≈ 12 s, travelling continu.
- #7–17 : **UI** #8 ; dilemme.
- #18–24 : protections arrachées, explosion concentrée, tremblement, **UI** #20, portails qui s'éteignent en série (plan large) ; Chaos Control juste avant l'explosion.

## s20 — Les derniers défenseurs — IV — 2:05 (dialogue 0:50) — combat
`cour` (crépuscule → cratère). Ink, Ashura, Luna, Erzo, Hanane, Chronox (base), Metallix (`metallix2`, celui de s17), Evan (silhouette #64, chaussures #69).
- #0–7 : force invisible sur le bras de Chronox ; Ink au-dessus des bâtiments ; Ashura relève Luna.
- **Combat 7a — Ink et Ashura vs Chronox** #8–17 — pour la première fois Chronox doit se défendre.
  - imposé : #8 projeté à travers la cour, Ashura enchaîne ; #9 télékinésie qui perturbe ; #10 Chaos Spears redirigées sous plusieurs angles ; #11 touché ; #13 portions de terrain soulevées servant d'appuis à Ashura ; #14 Chronox neutralise Ink et frappe Ashura ; #15 Ink projeté vers l'école.
  - enrichissement : combo « plateformes » continu (Ashura rebondit de bloc en bloc, caméra qui tourne) ; ≈ 25 s.
- **Combat 7b — Ink seul vs Chronox** #18–36 — équilibré pendant près d'une minute (raccourcir à ~25 s d'écran, montage continu).
  - imposé : #21 aura cyan, débris qui flottent ; #24 Ink modifie sa trajectoire en télékinésie ; #25 Chronox plaqué au sol plusieurs fois, maintenu en l'air, vagues d'énergie ; #26 libération ; #28 sphère noire ; #30–32 **clash** télékinésie vs rayon noir (onde de choc, le rayon « mange » l'énergie cyan) ; **UI** #35–36.
- #37–48 : **Chaos Control** : tout se fige (débris, flammes, rayon) — désaturation légère, son étouffé ; Ashura court ; verre brisé, la caméra pivote vers Metallix ; **UI** #43–44 ; Metallix brise le temps figé, plaque Ashura ; fin du Chaos Control.
- #49–56 : le rayon engloutit Ink ; écran blanc ; cratère de plusieurs dizaines de mètres ; réactions.
- #57–67 : Ink derrière Luna ; replay de Metallix en **ralenti extrême** avec silhouette bleue (#64), **UI** #65.
- #68–69 : bruit de pas ; gros plan des chaussures rouges dans les débris.

### ACTE V : LE RETOUR DU FONDATEUR

## s21 — Quelque chose a changé — V — 0:42 (dialogue 0:38) — dialogue
`temple` (jour). Evan, Le Maître ; messages de Chann, Luna, Erzo. **Carton** « Quelques minutes plus tôt » (#0).
- #1–5 : bulles de messages #2–4 (avec voix).
- #6–19 : adieux ; #10 remise du dispositif ; #12 inclinaison ; #17 sourire du Maître ; #19 éclair bleu.
- #20–24 : messages #21–23 en voyage (traînée bleue dans l'`espace`), retour dans la cour.

## s22 — Super Metallix contre Evan — V — 1:15 (dialogue 0:40) — combat (démonstration)
`cour` (cratère, poussière). Evan (normal, sans aura), Chronox, Super Metallix, tous les membres.
- #0–12 : Evan marche calmement (travelling arrière) ; réactions ; joute verbale.
- #13–18 : explosion dorée ; Evan continue de marcher ; ruée du robot qui semble le traverser ; Evan ne se retourne pas.
- #19–22 : **UI** #20–21 ; Metallix regarde ses mains.
- #23–32 : vue de face, la caméra recule au rythme des pas ; impacts surgissant du vide (#24–26) avec fissures ; **UI** #29 ; replay ralenti du système montrant la multitude de frappes d'Evan pendant l'unique passage (#28) ; noyau fissuré ; explosion dorée derrière Evan (#31), ses pas ne changent pas de rythme.
- #33–42 : silence ; réactions ; Evan s'arrête devant Chronox.

## s23 — Le propriétaire contre le hacker — V — 2:10 (dialogue 1:13) — combat
`cour` + `ciel` (#50–51). Evan (normal, aura stable), Chronox (base), tous les membres en spectateurs ; flash du Maître (`memoire`).
- #0–4 : incompréhension de Chronox.
- **Combat 8 — Evan vs Chronox (base)** #5–51 — d'abord équilibré, puis Evan domine nettement.
  - imposé : #5 poing bloqué d'une main (poussière) ; #6 esquive + coup au ventre ; #8 la musique démarre ; #9 les deux disparaissent, impacts dans les airs autour de l'école, d'un bout à l'autre du serveur ; #10 Evan frappe Chronox avant la fin de sa téléportation ; #15 frappé vers le ciel, projectiles noirs esquivés/déviés loin des bâtiments ; #16–18 projectile vers l'école intercepté, coup de pied qui l'envoie au sol ; #19 fissures sur l'aura ; #20–21 échanges de plus en plus favorables à Evan ; #22 projeté vers un bâtiment abandonné puis renvoyé en sens inverse avant l'impact ; #26 explosion noire, Chronox s'élève ; #28–31 sphère, rayon de suppression reçu de plein fouet ; #32–33 image déformée, nom d'Evan qui disparaît (UI) ; #37–41 lumière bleue dans le rayon, **UI** #39–40, rayon qui se tord, particules noires → bleues ; #43 sphère bleue géante ; #44–45 flash du Maître ; #48–50 Evan réapparaît devant Chronox, relâche tout : rayon bleu qui l'emporte à travers le ciel ; #51 explosion à l'horizon.
  - enrichissement : poursuite « traînées » entre les toits (caméra en drone qui suit) ; échange au sol puis en l'air (Evan saute, ne vole pas : il rebondit sur les débris) ; synchroniser les impacts sur les temps forts de la musique (`*.beats.json`) ; ralentis à #10, #18, #50 ; insert dialogues Ink/Luna (#11–14) et gags (#23–25) **sans arrêter le combat** (caméra qui passe sur eux pendant que les impacts continuent au fond).
  - ≈ 75 s.
- #52–63 : cris de victoire ; Evan atterrit (fin d'un grand saut) ; Luna ; énergie noire dans le ciel (#63).

## s24 — Une blessure qui ne s'est jamais refermée — V — 1:22 (dialogue 1:01) — dialogue + flashback
`cour` (ciel noir à glitchs) + `memoire`. Evan, Ashura, Luna, Chronox (base, abîmé), les autres.
- #0–9 : Chronox dans les débris, aura qui grandit ; archives : icônes de serveurs supprimés derrière lui (#8).
- #10–30 : icône d'Alfa agrandie (#12) ; la musique s'arrête (#13) ; **UI** #22–23 ; montée de la tension en gros plans.
- #31–36 : **flashbacks** (`memoire`) : vocal Ashura/Alfa, rires, discussions tardives ; Evan et Alfa, activités ; messages de dispute ; dos tournés ; conversation interrompue.
- #37–45 : transformation **DARK ASHURA** (explosion sombre, yeux blancs, caption #40) puis **DARK EVAN** (assombrissement progressif, caption #42) ; Chronox sourit.

## s25 — La rage des deux hérissons — V — 1:20 (dialogue 0:56) — combat + dialogue
`cour`. Dark Ashura, Dark Evan → Evan normal, Luna, Chronox (base).
- **Combat 9 — Dark Ashura + Dark Evan vs Chronox** #0–9 — les deux dominent en apparence, mais Chronox se nourrit de leur rage.
  - imposé : #2 ping-pong (Ashura envoie Chronox vers Evan qui le renvoie), éclairs noirs ; #3 Chaos Blast sombre, Evan traverse l'explosion ; #4–6 Chronox au sol, Ashura frappe encore et encore ; #7 l'aura de Chronox grossit à chaque impact (indice visuel : particules noires aspirées) ; #9 explosion qui repousse les deux.
  - enrichissement : enchaînement continu de 15 s, caméra très mobile, éclairs noirs à chaque impact ; ≈ 25 s.
- #10–19 : Evan voit les particules ; il intercepte Ashura (chope).
- #20–46 : Evan redevient normal (#20) ; dialogue en plans rapprochés ; #37 aura d'Ashura qui vacille ; #39 souvenirs d'Alfa → souvenirs avec Luna (`memoire`, 3 s) ; #40 l'énergie sombre se dissipe ; #42 main de Luna sur son bras ; Chronox déçu.

## s26 — La véritable forme de Chronox — V — 1:20 (dialogue 0:49) — combat + dialogue
`cour` (ciel s'assombrit, erreurs). Evan, Ashura, Ink, Luna, Erzo, Hanane, les autres ; Chronox base → **cristal** (`chronox2`).
- #0–5 : transformation (cristaux sombres, **même taille**, densité d'énergie), ciel noir, interfaces en erreur.
- **Combat 10 — Evan (+Ashura, Ink) vs Chronox cristal** #6–12 — Chronox domine (≈ 2× Evan).
  - imposé : #6 Evan frappé avant de réagir ; #7 Ashura écarté, télékinésie brisée ; #8 Evan rapide mais anticipé et contré ; #9 forcé de reculer ; #12 projectiles vers les membres bloqués de justesse.
  - enrichissement : un échange de 8 s où Evan accélère encore et Chronox suit chaque mouvement (même angle de caméra, contres en miroir) ; ≈ 20 s.
- #11 : pensée d'Evan (voix intérieure, sous-titre en italique).
- #13–25 : flash du Maître (#15) ; interface **UI** #17, sélection des persos ; #21 notification au-dessus de chacun ; auras qui montent.
- #26–42 : dialogue ; Evan part vers l'école ; Ashura bloque Chronox ; cercle des défenseurs.

### ACTE VI : LE DERNIER ESPOIR

## s27 — L'anti-raid secret — VI — 1:35 (dialogue 1:21) — mixte
`ecole_int` (couloirs, salle secrète ; flashback). Darky, Sasaki, Chann, Evan, Metallix (unité restée dans le serveur, 3 robots), Erzo (flashback).
- **Combat 11 — Darky et Sasaki vs Metallix (couloirs)** #0–13 : tirs, machines détruites ; **UI** #7–8 ; #9 Chann projetée, installation interrompue ; #11 canon de Sasaki endommagé ; #12–13 éclair bleu : 3 Metallix détruits en un instant (ralenti sur le troisième éjecté du bâtiment). ≈ 20 s.
- #14–20 : Evan relève Chann ; salle secrète, dispositif dans le caisson.
- #21–27 : **flashback** (tableau de schémas, Evan, Erzo, Chann).
- #28–50 : débat ; #38 Chann ouvre le caisson ; #43 voyant rouge → orange, **UI** #44 ; remise du dispositif ; Evan repart en courant.

## s28 — Les fondateurs unis — VI — 1:45 (dialogue 0:37) — combat (transformations + aérien)
`cour` (sol) + toit de l'école + `ciel`. Ashura, Luna, Erzo, Ink, Hanane (fondateurs puis formes ultimes), Chronox (cristal), Evan (toit), Darky, Sasaki.
- **Combat 12a — 5 fondateurs vs Chronox** #0–6 : immobilisation d'Ink, attaques latérales Erzo/Ashura, barrières de Luna, vitesse d'Hanane ; vague noire qui projette tout le groupe. ≈ 12 s.
- #7–17 : Evan active le dispositif sur le toit, **UI** #8–9, cinq rayons ; découvertes de chacun.
- #18–25 : **transformations successives**, un moment par perso (≈ 5 s chacun : SUPER ASHURA, HYPER ERZO, BURNING LUNA, SUPER INK, SUPER HANANE en captions) ; onde de lumière.
- #26–31 : joute ; les cinq foncent ; carton #32.
- **Combat 12b — 5 formes ultimes vs Chronox (aérien)** #33–53 — les cinq dominent temporairement, puis Chronox les rattrape.
  - imposé : #33 téléportations d'Ashura + vitesse d'Hanane ; #34 tourbillons de Luna, maintien d'Ink ; #35 poing d'Erzo par le dessus qui perce l'aura ; #36 ping-pong Hanane → Ashura → Luna ; #37 explosion de flammes, débris écrasés par Ink ; #38 ciel illuminé ; #39–42 Darky et Sasaki depuis l'école ; #43 fissures sur le cristal ; #46–49 l'aura remonte, télékinésie rompue, flammes dispersées, Erzo repoussé de dizaines de mètres.
  - enrichissement : plan-séquence aérien continu de 20 s (caméra qui passe de l'un à l'autre) ; lumières colorées réalistes (traînées, lens flare) ; ralenti au poing d'Erzo.
  - ≈ 45 s au total pour 12b.
- #52–53 : Evan lit le dispositif.

## s29 — Le dernier plan — VI — 1:42 (dialogue 1:35) — dialogue
`ciel` bas / toit en ruine (voir Problèmes : Evan ne vole pas en forme normale). Evan, Ashura (Super), Luna (au loin), Ink (#20).
- #0–1 : Evan rejoint Ashura (bond jusqu'à un débris en suspension / toit où Ashura s'est posé).
- #2–43 : dialogue en plans rapprochés ; #20 explosion, Ink projeté (arrière-plan) ; #35 flash d'Alfa (`memoire`, 1 s) ; #40 Ashura regarde Luna au loin.
- #44–52 : Evan s'élève, transformation **SUPER EVAN** (énergie dorée, piquants dressés, caption #50) ; traînée dorée vers le ciel ; Ashura retourne au combat.

## s30 — Jusqu'au dernier — VI — 0:45 (dialogue 0:11) — combat
`ciel`/`cour` puis `espace` profond. Les cinq formes ultimes, Chronox (cristal), Evan (Super, au loin).
- **Combat 13 — 5 formes vs Chronox, la défaite progressive** #0–14 :
  - imposé : #3 Erzo bloqué et renvoyé au sol ; #4 Ink frappé ; #5 Luna et Hanane traversées et projetées en sens opposés ; #7 Ashura enchaîne puis coup au ventre ; #8 flash Snowdin, il refuse de tomber ; #10 saisi au cou, projeté ; #12–14 se relève, charge.
  - enrichissement : continuité absolue, chaque projection mène au perso suivant (« effet domino ») ; ≈ 30 s.
- #15–17 : vue spatiale ; Evan s'arrête dans le vide ; quelques notes de piano.

## s31 — Pardon — VI — 1:20 (dialogue 1:11) — montage (souvenirs)
`espace` profond → `memoire`. Evan (Super, aura qui blanchit) ; souvenirs : Hanane, Erzo, Darky, Sasaki, Luna, Ink, Ashura, Chann, Itsu, membres.
- #0–4 : **UI** #1–2 ; gros plan, yeux qui se ferment.
- #5–27 : narration d'Evan sur des vignettes-souvenirs : #6 Hanane lui passe la **couronne de propriétaire**, premiers membres ; #8 premiers RP ; #10 rires Erzo/Darky/Sasaki ; #12 Luna ; #14 Ink ; #16 Erzo ; #18 Ashura ; #20 Chann, Darky, Sasaki, Hanane, Itsu ; #22 notifications de départ ; #24 aura blanche ; #26 émotion.
- #28–30 : tout devient noir, silence de plusieurs secondes.
- #31–38 : lumières dans le noir : Chann, Darky, Sasaki, Itsu, puis d'autres visages (avatars ronds) ; l'obscurité se dissipe.

## s32 — Tu n'as jamais été seul — VI — 1:05 (dialogue 0:45) — mixte (émotion)
`espace` + `cour` (devant l'école). Evan (Super), Chann, Darky, Sasaki, membres, Ashura (en combat, au son).
- #0–1 : torrent de lumières colorées montant du serveur.
- #2–11 : Chann main levée (dispositif secondaire), Darky et Sasaki ; membres qui sortent des maisons et lèvent la main (plan large) ; lumières des anciens membres.
- #12–17 : **UI** compteur en ligne qui monte.
- #18–29 : l'aura se stabilise ; flash du Maître (#21) ; larme (#24) ; narration (#27, #29).
- #30–32 : **UI** #31 ; sphère bleue et dorée.
- #33–42 : communication avec Ashura (split-screen Evan dans l'espace / Ashura en combat).

## s33 — Le dernier Chaos Control — VI — 0:42 (dialogue 0:26) — combat
`cour`/`ciel`. Ashura (Super faiblissant), Ink, Erzo, Luna, Hanane, Chronox (cristal).
- #0–10 : Ashura debout ; les autres se relèvent.
- **Combat 14 — l'ouverture** #11–19 : imposé : #11 immobilisation d'Ink, attaque d'Hanane, Erzo par-dessous → Chronox en l'air ; #12 tourbillon de flammes ; #13 Ashura traverse le feu, saisit le bras ; #16 Ink ralentit Chronox ; #17–18 Chaos Control, lumière blanche. Combo d'un seul tenant (≈ 15 s, une seule « respiration » caméra qui suit Chronox de main en main).
- #19–21 : Ashura tombe, essoufflé.

## s34 — La confrontation finale — VI — 1:10 (dialogue 0:51) — combat (clash de rayons)
`espace` profond. Super Evan, Chronox (cristal) ; inserts `cour` (membres) ; flash d'Alfa.
- #0–4 : Chronox réapparaît ; lumière bleue ; Evan, sphère aux hanches alimentée par des centaines de lumières.
- #5–25 : discours d'Evan en montée (caméra qui tourne autour #12) ; **KA-ME-HA-ME-HA** (#17–25) avec inserts : membres mains levées (#18), sphère noire de Chronox (#20), flash d'Alfa souriante (#22, `memoire`), rayon noir (#24) ; #26 tir, collision (explosion visible depuis les serveurs voisins).
- **Clash 1** #27–42 : musique finale (#28) ; poussée et contre-poussée (point de collision qui avance/recule, éclairs, ondes) ; #33–35 inserts cour (Darky, Chann) ; #36 Chronox reprend l'avantage ; #40 le point de collision se rapproche d'Evan ; #42 bras qui tremblent. ≈ 30 s de clash.

## s35 — Le canon de Sasaki — VI — 1:00 (dialogue 0:44) — mixte
`ciel` haut (trouée vers l'espace). Ashura, Ink, Luna, Erzo, Hanane (formes ultimes → normaux), Sasaki.
- #0–5 : tirs combinés détruits par l'aura (au loin, clash visible dans le ciel).
- #6–18 : Sasaki arrive en volant, canon réparé ; plan.
- #19–26 : transferts d'énergie un par un (main sur le canon, couleurs) ; **UI** #23–26.
- #27–31 : perte des formes ; Erzo chute (#28), rattrapé par Ink qui maintient tout le monde.
- #32–33 : Sasaki fonce vers l'espace, traînée lumineuse.

## s36 — Ensemble — VI — 1:45 (dialogue 0:48) — combat (finale) + montage
`espace` profond + inserts `ciel`/`cour` + `memoire`. Super Evan, Chronox (cristal), Sasaki, les cinq, Darky, Chann.
- #0–3 : le rayon noir à quelques mètres d'Evan.
- #4–15 : Sasaki surgit de côté, tir multicolore (#10) → deux rayons sur Chronox ; il se régénère (#13), surchauffe.
- #16–25 : encouragements (inserts courts, un plan par perso, le clash toujours visible).
- #26–36 : **UI** #27, #31–32 ; validation ; le dispositif se fissure.
- #37–56 : **ralenti** + montage de flashbacks (#39–55, ~1,5 s chacun, `memoire`) ; retour sur Chronox.
- #57–76 : poussée finale ; canon de Sasaki qui perd des pièces ; rayon noir qui se fissure ; Chronox se désintègre en particules sombres ; lumière qui remplit l'écran ; explosion silencieuse.
- #77–84 : écran blanc, silence total plusieurs secondes ; **UI** #81–84 apparaissant lentement.

### ACTE VII : UN SERVEUR, UNE FAMILLE

## s37 — Le retour à la maison — VII — 1:35 (dialogue 1:25) — dialogue (comédie)
`espace` → `cour` (aube). Evan (Super → normal), Sasaki (canon détruit), Ink, Ashura, Erzo, Luna, Hanane, Chann, Darky.
- #0–13 : Evan flotte, détransformation, le dispositif se désintègre ; Sasaki le ramène (porté par le bras).
- #14–21 : arrivée, Evan tombe assis ; cri de joie.
- #22–29 : étreinte et claques de Luna.
- #30–36 : poing contre poing avec Ashura.
- #37–43 : **UI** #41 ; éclat de rire général.
- #44–56 : Chann et le dispositif ; gag final.

## s38 — Ceux qui ne sont plus là — VII — 0:40 (dialogue 0:28) — dialogue
`cour` (chantier de reconstruction ; coin calme avec stèle). Evan, Ashura, Luna ; Darky, Sasaki, Ink au travail au fond.
- #0–1 : carton « Quelques jours plus tard » ; reconstruction (machines de Darky, nouveau canon de Sasaki, structures soulevées par Ink).
- #2–18 : stèle (nom + icône d'Alfa) ; dialogue calme en plan à deux.
- #19–20 : fleur, Luna prend la main d'Ashura ; Evan regarde l'icône et rejoint les autres.

## s39 — Une nouvelle réunion — VII — 1:20 (dialogue 1:11) — dialogue (comédie)
`reunion` (réparée). Luna, Ink, Ashura, Chann, Evan, Itsu, Erzo (à l'entrée), Darky.
- #0–4 : carton « Plusieurs semaines plus tard » ; Uno, Chann, Luna regarde l'heure.
- #5–21 : la porte s'ouvre, Evan à l'heure ; silences (#8–12) ; examen par Ashura.
- #22–32 : **UI** compteur qui monte, partenariats ; Evan écoute les idées (plan de groupe).
- #33–47 : Itsu redémarre (**UI** #34, voyant vert), tête qui se relève ; Erzo à l'entrée ; gags sur le cratère.

## s40 — La dernière page — VII — 2:00 (dialogue 0:55) — montage + générique de fin
`reunion` (recul) → `livre` (page blanche). Tous.
- #0 : la caméra s'éloigne de la salle de réunion.
- #1–20 : le livre ; narration d'Evan sur illustrations : #4 Evan seul face à Chronox ; #6 les autres le rejoignent ; #8 reconstruction ; #10 tous, Alfa comprise ; #12 petit rire ; #14 tous devant l'école, Evan sans aura au milieu ; #18 page tournée ; #20 le livre se ferme.
- #21–23 : écran noir, carton FIN, **générique de fin ~60 s** (thème instrumental émotionnel ; crédits musiques/sons).

## s41 — Scène post-générique — VII — 0:25 (dialogue 0:11) — dialogue (gag)
`chambre` (nuit / matin sombre). Evan, Luna (voix au téléphone).
- #0–1 : noir, notifications.
- #2–10 : Evan au lit, téléphone ; #8 long silence ; #10 cri de Luna.
- #11–13 : téléphone jeté par la fenêtre ; noir ; **UI** #13.
- **#14–27 = notes de l'auteur (pas à filmer)** : direction musicale (table reprise § 5) et règles de puissance (§ 7).

## 7. Règles de puissance (s41 #16–25, à respecter dans l'animation)
Metallix film 1 = prototype < Metallix 50 % (s06, s16 : il faut tout le groupe) < Super Metallix (s17, s22) < Evan entraîné (s22–s23 : largement au-dessus de Super Metallix et de Chronox base) < Chronox cristal (≈ 2× Evan, croissance continue) ; les 5 formes ultimes le dépassent un temps (s28) puis sont rattrapées (s30) ; seule la combinaison Super Evan + énergie des membres + canon de Sasaki le détruit (s36). Evan gagne **grâce aux autres**, pas grâce à son rôle.

## 8. Lots (un lot = un agent)

| Lot | Scènes | Décors principaux | Durée | Charge |
|---|---|---|---|---|
| L01 | s01–s02 | livre, chambre, reunion (+ générique intro) | 4:10 | moyenne |
| L02 | s03–s04 | espace, poppy, snowdin (combat 1) | 4:10 | forte |
| L03 | s05–s08 | reunion, cour (combat 2), toit nuit | 5:00 | moyenne |
| L04 | s09–s12 | espace, usine (poursuite), temple, reunion (montage) | 4:48 | moyenne |
| L05 | s13–s15 | temple (combat 3), sommet | 5:25 | moyenne |
| L06 | s16–s18 | reunion, cour (combats 4–5, Super Metallix) | 4:22 | forte |
| L07 | s19–s20 | espace/usine (relais), cour (combat 7, clash, temps figé) | 2:55 | très forte |
| L08 | s21–s23 | temple, cour, ciel (combat 8) | 4:07 | forte |
| L09 | s24–s26 | cour, memoire (Dark forms, combats 9–10, cristal) | 4:02 | forte |
| L10 | s27–s28 | ecole_int, cour, ciel (5 transformations, aérien) | 3:20 | très forte |
| L11 | s29–s32 | ciel, espace, memoire (Super Evan, souvenirs, lumières) | 4:52 | moyenne |
| L12 | s33–s36 | ciel, espace (Chaos Control final, Kamehameha, canon, finale) | 4:37 | très forte |
| L13 | s37–s39 | espace, cour, reunion | 3:35 | légère |
| L14 | s40–s41 | livre, chambre (+ générique de fin) | 2:25 | légère |
| **Total** | 41 scènes | 13 décors | **57:48** | |

Dépendances : L01 crée `livre`, `chambre`, `reunion` (réutilisés par L03, L04, L06, L13, L14) ; L03 crée `cour` (réutilisé par L06–L13) ; L04 crée `usine` et `temple` (L05, L07, L08) ; L08/L09 fixent l'apparence du rayon noir et du rayon bleu ; L10 fixe les 5 formes ultimes (réutilisées L11–L12) ; L11 fixe Super Evan (L12–L13). Produire d'abord les décors et les recolorations, puis les scènes.

## 9. Problèmes / incohérences repérés dans le script
1. s18 #40 : réplique « ANAN ! » — l'auteur veut toujours « Hanane » avec un H : afficher « HANANE ! » (à confirmer).
2. s03 #18 : le membre dit « Silver » (nom d'un perso d'origine) — contraire à la règle « jamais les noms d'origine à l'écran » ; réplique mot pour mot : demander à l'utilisateur (proposition : garder, c'est une blague sur le déguisement).
3. CLAUDE.md (film 1) interdit vol et Kamehameha pour Evan et Erzo ; le script du film 2 les impose (Super Evan vole + Kamehameha s34–s36 ; Hyper Erzo vole s28). Règle appliquée : **seulement sous ces formes**. En forme normale : s23 #55 « atterrit » = fin d'un grand saut ; s29 #0 « se téléporte au-dessus du champ de bataille » = bond jusqu'à Ashura posé sur un toit/débris.
4. s21 #10 : le Maître « remet » le dispositif anti-cheat alors qu'en s15 #22 il s'est déjà fixé au rôle d'Evan → montrer une réactivation/consécration (le Maître pose la main sur le dispositif qui s'allume).
5. Deux dispositifs à ne pas confondre : anti-cheat (bleu, s15/s23) et anti-raid (noyau orange→doré, s27–s37) ; en s36 c'est l'anti-raid qui se brise.
6. s26 #18 / #21 : Ink reçoit le rôle « FONDATEUR » alors qu'il est déjà fondateur (hiérarchie, et s20 #56) → simple surcharge de permissions, ne rien changer à l'écran.
7. s39 : Erzo (#38) et Darky (#41) parlent sans être présentés dans la scène → placer Erzo à la porte et Darky entré avec lui.
8. s20 : le Metallix figé du Chaos Control (#42) est l'unité de s17 revenue en base ; s22 #13 le même réactive le mode Super — cohérent si on garde la même unité visible à côté de Chronox de s17 à s22.
9. Deux retours en arrière (s19 #0, s21 #0) : ajouter un carton « Quelques minutes plus tôt » pour la lisibilité.
10. Le JSON s41 a perdu la table musicale (présente dans script.md l. 3592–3613) ; elle est reprise au § 5. s41 #14–27 = notes, pas d'images.
11. Durée : le dialogue seul fait 39:42 avec la formule imposée ; il reste ~16 min pour l'action et les génériques : les combats sont donc denses (≈ 9 min au total). Si l'on veut des combats plus longs, le film dépasse 58 min.
