# Remake du « Grand Raid » — brief pour Claude Code

Tu reprends un projet qu'un autre Claude a commencé (et en partie raté) avec l'utilisateur. Ce dossier contient tout :
ses demandes mot pour mot, ses vidéos de référence, ses planches de sprites, ses sons, les anciennes versions, le code
reconstitué, l'analyse des erreurs. **Lis tout avant de produire quoi que ce soit.**

L'utilisateur parle **français** (souvent en messages dictés) : réponds-lui en français simple, sans jargon.

## ⚠️ Avant tout : le pack arrive en 16 parties

Il était trop lourd pour un seul envoi, il a donc été coupé en 16 zips (`Pack-Remake-Grand-Raid-partie-01-sur-16.zip`, etc.).
Chaque zip contient le même dossier `Pack-Remake-Grand-Raid/` : ils se complètent, aucun fichier n'est en double.

1. **Dézippe toutes les parties reçues au même endroit.**
2. `python3 outils/verifier_pack.py` : dit ce qui est là et **quelles parties manquent** (liste complète dans `MANIFESTE_DES_PARTIES.txt`).
3. `bash outils/recoller_videos.sh` : recolle les grosses vidéos coupées en morceaux (`….morceau2sur5.mp4`) sans réencodage
   (il faut ffmpeg). Les minutages des docs renvoient aux **vidéos entières**. Chaque morceau se lit aussi tout seul ;
   le manifeste donne à quel moment de la vidéo entière il commence.
4. S'il manque des parties : commence quand même (tous les docs, les sprites, les voix, la musique et le code sont dans la
   **partie 1**) et dis à l'utilisateur **quels numéros renvoyer**. Les parties 15 et 16 sont des bonus (anciens combats
   Sonic vs Knuckles, animation d'octobre).

## La mission

Faire un **remake beaucoup mieux** du film **« Le Grand Raid »** : une vidéo d'environ **30 minutes**, en sprites 2D, où les
persos sont **les photos de profil Discord des membres de son serveur** (Evan, Ink, Ashura, Luna, Erzo, Hanane, Sasaki,
Darky) contre **Metallix**, un hacker qui veut détruire leur serveur.

- Le résultat doit être **une vraie vidéo** (MP4), pas une animation jouée dans un jeu ou une page web.
- Le niveau de départ est **« Evan & Erzo vs Metallix »** (3 min 32), la seule version qu'il a trouvée « un peu bien » :
  il faut au moins ce niveau sur toute la durée, et viser au-dessus.
- Ce qu'il veut, dans ses mots : « un vrai film semi humour et action, épique comme la vidéo du Metallix vs Sonic et
  Knuckles », « drama, action, humour, tristesse, rage, je veux tout voir, fais-moi vivre avec ce mini film ».

## Ordre de lecture

1. `docs/01_demandes_mot_pour_mot.md` — **ses exigences exactes** (c'est la référence en cas de doute)
2. `docs/02_lore_et_personnages.md` — qui est qui, rôles = force, capacités, couleurs des sous-titres, petites voix
3. `docs/03_erreurs_et_lecons.md` — tout ce qui a raté avant et la règle qui en découle
4. `docs/04_analyse_videos_reference.md` — ce qu'il faut prendre dans chaque vidéo de référence (avec minutages)
5. `docs/05_analyse_grand_raid_et_metallix.md` — l'ancienne version, scène par scène, et ce qui a marché dans Evan & Erzo vs Metallix
6. `docs/06_methode_conseillee.md` — la méthode et les outils conseillés
7. `docs/07_checklist_qualite.md` — à passer sur chaque scène
8. `docs/08_inventaire.md` — la liste de tous les fichiers
9. `docs/09_pistes_pour_le_remake.md` — des idées d'histoire et de scènes fortes (à proposer, pas à imposer)

## Les règles non négociables (le détail est dans les docs)

1. **La bonne animation au bon moment.** Jamais une animation de chute/mort pour autre chose. Jamais de perso « à l'envers ».
   Un perso immobile = une image fixe (pas d'effet GIF). Les coups ne se répètent pas en boucle.
2. **Les coups touchent vraiment et on sent leur puissance** (anticipation, impact, arrêt sur image, tremblement, recul).
   Les effets partent du bon côté. Chacun utilise **ses** capacités (homing attack = Evan seulement, Erzo = la force,
   pas de vol ni de kamehameha pour Evan et Erzo).
3. **Caméra de cinéma** : fluide, qui suit chaque coup, plusieurs angles et valeurs de plan, coupes franches, de la profondeur
   dans le décor (3D/2,5D dans l'environnement, persos en 2D), **sans donner la nausée**. Dialogues en gros plans, pas en ligne de persos.
4. **Lisible** : persos détachés du fond, pas de longues scènes toutes rouges ou toutes noires, textes jamais rognés.
5. **Histoire** : semi-humour ET vrais enjeux ; tout le monde se connaît ; chaque perso sert à quelque chose ; final collectif ;
   **Raven et Ink sont la même personne** ; hiérarchie Discord = force ; rien de Paper Afterbell (pas de Simon).
6. **Son** : **aucun son synthétisé** (« pas de bruits de pixels dégueulasses »), uniquement de vrais enregistrements libres de
   droits, crédités ; **ses petites voix** au début de chaque réplique ; musique calée sur l'action.
7. **Sous-titres dans son style** : « Nom: texte », gros, une couleur par perso, contour (doc 02).
8. **Noms du serveur à l'écran**, jamais les noms des persos d'origine.

## Comment il aime travailler

- Il veut de l'**ambition** et un résultat fini, pas des questions à chaque étape. Mais pour un film de 30 min :
  fais **valider le synopsis** (10 lignes) puis **montre une scène d'essai de 30-60 s** au style final avant de tout produire.
- Il remarque **tout de suite** ce qui est illogique. Vérifie chaque scène image par image (outils dans `outils/`).
- **Dis-lui franchement** quand quelque chose est impossible, perdu ou risqué (il préfère ça à une surprise).
  Exemple : il n'existe pas de musiques Sonic officielles libres de droit.
- Livraison : fichiers vidéo **< 380 Mio** chacun (la limite d'envoi constatée est ~400 Mio), coupés aux changements de scène.
- Si tu ne peux pas utiliser les planches de persos fournies, **dis-le clairement dès le début** et propose une solution
  (par exemple des persos originaux, comme dans `anciennes_versions/evan_vs_erzo_octobre/`), au lieu de changer en silence.

## Le dossier

```
CLAUDE.md                       ce fichier
LISEZ-MOI.md                    pour l'utilisateur
MANIFESTE_DES_PARTIES.txt       quelle partie (zip) contient quel fichier, tailles, début de chaque morceau de vidéo
docs/                           les 9 documents ci-dessus
references/videos/              ses 2 vidéos + MunkyBoi + Sprite Battle + TikTok (recompressées)
references/sprites/             les planches de chaque perso (noms clairs : Evan_Sonic_…, Erzo_Knuckles_…)
references/son/petites_voix/    les petites voix découpées dans ses vidéos
references/son/                 la musique d'Evan & Erzo vs Metallix (3 min 32) + les autres musiques qu'il a données
anciennes_versions/le_grand_raid/            parties 1 et 2 (360p) + code et scénario reconstitués
anciennes_versions/evan_erzo_vs_metallix/    code reconstitué (moteur + chorégraphie) + crédits des sons
anciennes_versions/combats_sonic_knuckles/   combats v4 et v5 + une partie de leur code
anciennes_versions/evan_vs_erzo_octobre/     la version d'octobre avec persos originaux (page HTML)
outils/                         planches-contact, rafales, rythme, son, découpe ; source de SpriteRush (découpeur de planches)
```

Le code « reconstitué » a été rejoué à partir de l'historique de la conversation d'origine : il est très proche de la
version finale mais pas forcément identique, et les fichiers produits par des sous-agents (catalogues de sprites,
décors peints, bruitages téléchargés) n'ont pas pu être récupérés. Il faudra les refaire.
