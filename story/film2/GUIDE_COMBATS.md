# Guide des scènes de COMBAT — « FPE : Le Dernier Fondateur » (film 2)

Phase en cours : on ne fabrique QUE les scènes de combat (les scènes de dialogue seront faites ensuite par une autre équipe).
À lire avant d'écrire : ce guide, `story/film2/demandes.md` (les mots de l'utilisateur, ils font foi), le bloc de TA scène dans
`story/film2/structure.md` (§ 6) + son § 0, les battements `story/film2/scenes/sNN.json`, puis `engine/COMBAT2.md`,
`engine/FX2.md`, `engine/DECOR2.md`. Ne lis pas les gros fichiers en entier quand un grep suffit (catalogues : cherche par nom).

## 1. Ce que l'utilisateur exige (résumé de ses mots)
- **Dialogues mot pour mot** : on ne retape JAMAIS une réplique. `yield from F.L(i)` joue la réplique du battement #i du script.
  Dialogues posés (pas de mitraillette) ; le tempo est déjà réglé par `engine/film2.py`.
- **Combats continus** : « quand un perso fait un combo, ça s'arrête, il y a une coupure et ça reprend… ça gâche la dynamique. Faut pas
  qu'il y ait une pause. Faut que le combat soit constant. À part quand le perso est trop fatigué ou quand il parle. »
  → aucune coupe, aucun gel à l'intérieur d'une phrase de combat ; les répliques se placent dans les pauses « épuisé / face-à-face ».
- **Caméra** : « la caméra suit chaque mouvement, chaque coup » ; toujours en mouvement en combat, mais « faut quand même qu'on comprenne ».
- **Ralentis à l'impact**, sensation de **vitesse** et de **puissance** (projections, décor qui casse) ; combats **plus longs et plus riches**
  que le script (tu peux ajouter des échanges, poursuites, chocs de rayons), sans trahir ce que le script impose ni le rapport de force.
- **Décors faits par le code, vivants, qui réagissent** aux coups (c'est automatique avec les briques de combat) ; effets réalistes (`r_*`).
- Sons : uniquement `kit.sfx` (vrais enregistrements des catalogues `assets/sfx`), jamais de son synthétisé. Musiques : tableau § 5.

## 1 bis. Retours de l'utilisateur sur la démo (7 déc.) — PRIORITAIRES
> « Les ralentis, t'en abuses un peu trop. Les combos, faut pas que ce soit tout le temps les mêmes. Faut aussi que les combats, ça
> change beaucoup d'environnement, genre ça s'envoie partout, pas trop souvent, hein, c'est comme les ralentis. Genre quand ça se tape,
> ça nous envoie un peu plus loin que juste 10 mètres. » — et : « dépêche-toi ».
- **Ralentis rares** : le moteur n'en accepte plus qu'UN toutes les 12 s (`C.ralenti_ecart`) et les briques n'en mettent plus par
  défaut, sauf `smash`, `projection`, `clash`. N'ajoute `ralenti=` que sur LE coup qui compte (2 à 4 par minute de combat au grand
  maximum ; `'fort!'` avec « ! » pour le coup décisif de la scène). La vitesse se sent par la caméra, les traînées, les distances.
- **Combos jamais pareils** : donne à chaque combattant 6 à 9 coups variés dans `C.regle(coups_sol=…, coups_air=…)` (le moteur les
  mélange à chaque tour) et surtout varie la FORME des phrases : nombre de coups (3 à 9), coups nommés, parades (`blocs`), `esquive` /
  `contre`, `teleport` dans le dos, `rafale`, `clash`, `homing` (Evan), projectiles, saisies, sol arraché… Ne répète jamais deux fois
  la suite « ruée → combo → lanceur → combo aérien → smash ». Chaque perso se bat avec SES pouvoirs.
- **Ils s'envoient LOIN** : `projection` envoie maintenant à plus d'un écran (vx=30 par défaut ; monte à 40–55 pour les très gros
  coups), les coups pw 4–5 aussi ; une ruée de loin ne dure jamais plus d'une demi-seconde. Utilise la longueur du décor (cour : ±2600).
- **Le combat change de lieu** (2 à 4 fois par grand combat, pas plus) : `yield from C.change_lieu(A, V, '<décor>', lumiere=…, etat=…,
  x=…, fin='sol'|'pieds', mur=…)` — V est projeté hors champ, coupe DANS le mouvement, il arrive dans le nouveau lieu à la même vitesse
  et s'y écrase ; enchaîne aussitôt (`C.teleport(A, devant=V)` ou `C.ruee(A, V)`, sans long temps mort). Lieux cohérents avec
  l'histoire : autre bout de la cour (terrain de sport, pelouse : `decor=None, x=…`), toit de l'école (`cour` état `toit`), à travers
  le mur de l'école dans un couloir (`ecole_int`), dans le ciel (`ciel`), d'un bout à l'autre du serveur (`espace`), puis RETOUR au
  lieu de la scène avant les répliques qui s'y passent. Exemple : `scenes2/_essai_lieu.py`.
- **Vite** : pas de perfectionnisme ; un build propre (0 avertissement), une planche-contact, UN rendu.

## 2. Règles du film (non négociables)
- La bonne animation au bon moment : lis `description`, `usage`, `interdit` de chaque entrée du catalogue que tu utilises ; jamais une
  pose de chute/mort pour autre chose ; jamais de perso tête en bas ; perso immobile = image fixe ; un coup est joué une seule fois.
- Les coups touchent vraiment (contact au pixel : passe par les briques de `combat2`) ; effets dans le sens du coup.
- Chacun ses capacités : homing attack = Evan seul ; Erzo = force brute ; Ashura = Chaos Spear / Chaos Control ; Ink = télékinésie ;
  Luna = flammes ; Hanane = électricité verte, vitesse ; Evan et Erzo ne volent PAS sauf en forme Super / Hyper (le script le veut).
- Hiérarchie = force (rôles Discord) et **règles de puissance** de `structure.md` § 7 : qui domine qui est écrit dans chaque bloc de combat.
- Noms à l'écran : seulement les noms du serveur (jamais Sonic, Shadow, Méphiles…). Textes jamais rognés. Pas de longue scène toute
  rouge ou toute noire (un écran rouge = 2–3 s maximum). Persos ≥ ~110 px de haut hors plan large bref.
- Textes d'interface du script (COMPTEUR, STATUT, Rôle actuel…) : `yield F.carte(i, style=…)`, mot pour mot, non parlés.

## 3. Personnages → planches (`catalogue/<clé>.json`, `assets/sprites/<clé>/`)
| perso | normal | formes |
|---|---|---|
| Evan | `evan2` (regarde à DROITE sur la planche) | `darkevan` (Dark Evan), `superevan` (Super Evan doré) |
| Ashura | `ashura` | `darkashura`, `superashura` |
| Ink / Luna / Erzo / Hanane | `ink` / `luna` / `erzo` / `hanane` | `superink` / Burning Luna = anim `transformation_burning` de `luna` / `hypererzo` / `superhanane` |
| Sasaki, Darky, Chann | `sasaki`, `darky`, `chann` | — |
| Chronox | `chronox` (base) | `chronox2` (cristal, à partir de s26 ; il a une anim de transformation) |
| Metallix | `metallix2` (Ultimate) | `supermetallix` (doré) |
| Administrateur | `sans` | — |
| Le Maître, fondateurs, Itsu, Alfa | `maitre`, `fond1`…`fond6`, `itsu`, `alfa` | — |
`F.acteur('Evan', x=…, face=…)` prend la planche normale ; `F.acteur('Evan', cle='superevan', …)` une forme. Pour changer de forme
en cours de scène : `yield from C.transformation(A, scheme=…, change='superevan')` (ou `C.devient(A, 'superevan')` sans mise en scène) ;
vérifie au build que ses répliques suivent toujours (sinon `F.lie('Evan', acteur)`). Les tirs d'énergie (kamehameha, rayon noir, lances) :
pose de tir du catalogue + effet `r_faisceau` / `r_duel` / `r_boule` du moteur.

## 4. Fichiers, commandes, économie
- Une scène = `scenes2/sNN_<slug>.py` avec `build()` et `film2.run(build, 'sNN')` → `out/film2/sNN.mp4`.
  Modèle minimal : `scenes2/_essai_kit.py` (kit) et `scenes2/demo_combat.py` (combat).
- Scène dont tu ne fais QUE la séquence de combat (indiqué dans ta mission) : même fichier, mais `build()` ne joue que la plage de
  battements du combat ; mets le combat dans une fonction `combat(D, S, F, A)` (A = dict des acteurs) que l'équipe suivante appellera
  entre ses séquences de dialogue, et termine par `F.fin(sauf=<battements hors de ta plage>)`.
- `python3 -I scenes2/sNN_x.py build` (construction seule, rapide : lit les avertissements, dont les répliques non jouées) ;
  `… png [images]` (images de contrôle + planche-contact) ; sans argument : rendu complet 1080p + son.
- **Économie** (limite d'utilisation serrée) : pas de code inutile, pas de moteur maison : utilise les briques. Itère avec `build` et
  `png` ; UN rendu complet à la fin (2 si correction). Regarde la planche-contact + 2 ou 3 rafales d'images autour des gros impacts,
  corrige seulement ce qui viole une règle. Machine partagée (4 cœurs, d'autres agents rendent en même temps) : `workers=2` au plus.
- Ne touche qu'à TES fichiers (`scenes2/sNN_*`, `out/film2/sNN*`). Si une brique du moteur a un bug bloquant, corrige au plus petit
  et signale-le dans ton rapport ; sinon contourne. Pas de git commit.

## 4 bis. Décor et moteur partagés
- Décor : `D, S = kit.scene(durée, vue='r2:<décor>[:<état>]', lumiere='…')` ou `decor2.pose(D, '<décor>', lumiere=…, etat=…)` à chaque
  changement de lieu / lumière / état (toujours à une coupe, ou en fondu avec `D.bg['mix']`). Lieux, lumières, états et repères
  (murs, toit, zone jouable) : tableau de `engine/DECOR2.md` § 3 + `decor2.info('<décor>')`. Regarde UNE image de contrôle de ton décor
  (`out/film2/decors/`, ou `python3 -I engine/exemples/decor2_controle.py <décor>`) avant de placer les persos. Le décor réagit tout
  seul aux briques de combat ; ajoute `decor2.degat / choc / lumiere` à la main pour ce que le script impose (mur traversé, cratère
  géant, vitres, sol arraché).
- `engine/combat2.py`, `decor2*.py`, `fx2.py`, `film2.py` sont PARTAGÉS par 5 équipes qui travaillent en même temps : n'y touche que
  pour un bug bloquant, par une retouche minimale et compatible (aucune signature ni valeur par défaut changée, pas de reformatage),
  puis vérifie que `python3 -I scenes2/demo_combat.py build` passe encore. Un besoin propre à ta scène (chrono, effet spécial,
  3ᵉ combattant) se code DANS ta scène.
- Plusieurs combattants : les briques sont à deux ; pour une mêlée, lance les autres paires en tâche (`kit.maintenant(D, C.combo(X, Y))`)
  et garde UNE action principale lisible que la caméra suit (`C.sujets(...)`), les autres en arrière-plan ou hors champ.

## 5. Musiques des combats (`kit.musique(D, fichier, debut_s=…, db=…, fondu_in=…, fondu_out=…)`)
Les musiques de l'utilisateur (`assets/music/film2/*.mp3`) ont une carte `*.beats.json` (bpm, `beats`, `onsets_forts`, `energie_par_s`,
`sections`) : cale les gros coups, les ralentis et les transformations sur les temps forts et les changements de section, et laisse la
musique **dicter la durée** du combat quand c'est une musique de l'utilisateur (ses combats peuvent être plus longs que la cible).
| scène | musique | remarques |
|---|---|---|
| s04 (combat 1) | `assets/music/libres/04_arrivee_mechant/dark_descent.mp3` | Chronox écrase tout : musique lourde, pas héroïque |
| s06 | `assets/music/libres/05_bataille_epique/orbital_colossus_space_boss_battle.mp3` | thème de Metallix (déjà son thème dans le film 1) |
| s13 (combat 3) | `assets/music/libres/05_bataille_epique/fight_them_until_we_cant.mp3` | |
| s16, s17 | `assets/music/libres/05_bataille_epique/arclight.mp3` | s17 reprend là où s16 s'arrête |
| **s18** | **`assets/music/film2/one_minute_erzo.mp3`** (3:25 ; calme 0–6 s puis très fort) | « Erzo doit tenir une minute… en réalité ça dure pas vraiment 1 minute, tranquille » : le chrono à l'écran reste celui du script, mais la scène peut durer 2:30–3:15 |
| s19 | `assets/music/libres/05_bataille_epique/dream_raid_full.mp3` | court (≈ 50 s) |
| **s20** | **`assets/music/film2/ink_vs_chronox.mp3`** (2:10 ; 0–10 s calme, 10–41 fort, 41–130 très fort) | MUSIQUE DE L'UTILISATEUR pour Ink contre Chronox : démarre à l'arrivée d'Ink (#0–7), couvre les combats 7a et 7b (le duel Ink seul contre Chronox doit durer : ≈ 1 min d'écran) et s'arrête NET au Chaos Control (#37 : tout se fige, son étouffé). Ensuite : silence / ambiance jusqu'à la fin. |
| s22 | `assets/music/evan_erzo_vs_metallix_3m32.wav` (+ `.beats.json`) | sa musique du film 1 contre Metallix |
| **s23** | **`assets/music/film2/evan_after_training_vs_chronox.mp3`** (3:29) | démarre au battement #8 (écrit dans le script) ; Evan s'en sort beaucoup mieux ; le combat suit la musique (≈ 2:00–3:00) |
| **s25** | **`assets/music/film2/dark_evan_dark_ashura_vs_chronox.mp3`** (2:24 ; moyen 0–14 s puis très fort) | l'intro 0–14 s couvre la fin de s24 (révélation sur Alfa) : en s25 démarre vers `debut_s≈10` |
| **s26** | **`assets/music/film2/chronox_transformation.mp3`** (4:10) | la musique contient la VOIX de Chronox, **de 0:28 à 0:43 de la musique** (confirmé par l'utilisateur). Il dit : « Qu'est-ce que j'adore vous voir essayer de vous battre en sachant pertinemment que vous n'avez aucune chance, vous avez peut-être les rôles les plus puissants mais je suis au-dessus de cette force, BIEN AU-DESSUS QUE N'IMPORTE QUEL AUTRE FONDATEUR !! MOUREZ ». Pendant ces 15 s : **AUCUN sous-titre, aucune autre réplique, aucun blip de voix** ; on anime seulement Chronox qui parle (gros plan, caméra qui tourne lentement autour de lui, aura) : d'abord moqueur et calme (poses `parle` / `rire`), puis il HURLE à partir de « BIEN AU-DESSUS » (pose de cri, aura qui explose, décor qui tremble), et sur « MOUREZ » (≈ 0:42–0:43) il lance son attaque : le combat repart exactement là. Cale donc la scène pour que ce passage tombe juste après sa transformation (0–28 s de musique = la transformation). Le reste de la musique n'a pas de voix : répliques du script sous-titrées normalement. |
| s27 (combat 11) | `assets/music/libres/03_tension_intrusion/alert_outsider.mp3` | |
| **s28** | **`assets/music/film2/chronox_transformation.mp3`** à partir de `debut_s≈130` | c'est le thème de Chronox cristal : 130–146 s (fort) = les transformations des fondateurs, 146–219 s (très fort) = le combat aérien, 219–250 s = la musique retombe (fin de scène). Aucune voix dans cette partie. |
| s30 | `assets/music/film2/evan_sacrifice.mp3` (1:02) à partir de `debut_s≈17` | s29 (dialogue, autre équipe) en utilise le début ; s31 enchaînera sur `dont_lose_hope.mp3` |
| s33, s34 | `assets/music/libres/08_espoir_remontee/heroic_demise.mp3` | s34 reprend là où s33 s'arrête |
| s36 | `assets/music/libres/08_espoir_remontee/heroic_minority.mp3` | finale ; silence au moment de la désintégration si le script le demande |
Niveaux : combat −2 à −5 dB, sous une réplique −8 dB (clés `cles=[(image, dB), …]`). Musiques libres : crédits automatiques (catalog.json).

## 6. Rapport à rendre (≤ 25 lignes)
Chemin de la vidéo, durée, plages de battements couvertes, musique et calage, ce que tu as ajouté au script (enrichissements),
ce que tu as vérifié à l'image et ce que tu n'as pas vérifié, problèmes connus, bugs du moteur rencontrés.
