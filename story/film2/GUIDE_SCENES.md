# Guide des scènes de DIALOGUE, de MONTAGE et des scènes MIXTES — film 2

Lis d'abord : ce guide, `story/film2/demandes.md` (les mots de l'utilisateur, ils font foi), `story/film2/structure.md` § 0, § 4
(interface Discord) et le bloc de TA scène (§ 6), puis ses battements `story/film2/scenes/sNN.json`. Ensuite, selon les besoins :
`engine/DECOR2.md` (décors), `story/film2/GUIDE_COMBATS.md` § 3 (persos → planches) et § 4 bis (moteur partagé), et pour un passage
d'action `engine/COMBAT2.md`. Modèle de dialogue : `scenes/_modele_dialogue.py` (film 1, même kit) ; exemples film 2 : le début de
`scenes2/s18_une_minute.py` (dialogue à voix basse en gros plans) et `scenes2/s06_le_revenant.py` (dialogue + action + cartes UI).
Ne lis pas les gros fichiers en entier quand un grep suffit (catalogues : cherche par nom de pose).

## 1. Ce que l'utilisateur exige
- **Dialogues mot pour mot**, dans l'ordre du script : `yield from F.L(i, …)` joue la réplique du battement #i (texte tiré du
  script, jamais retapé ; découpée en cartons si elle est longue). `F.fin()` en fin de scène vérifie que TOUTES les répliques ont
  été jouées dans l'ordre : 0 avertissement exigé.
- **Dialogues PAS rapides** (« les combats rapides, les dialogues pas rapides ») : le tempo est déjà réglé dans `engine/film2.py`
  (`TEMPO_DIALOGUE`, `PAUSE_DIALOGUE`) ; n'accélère jamais, laisse respirer les réactions (1–2 s de regard, un geste) entre les
  répliques importantes. Comédie : silences gênants et coupes sèches quand le script le dit.
- **Gros plans pour les dialogues** : `cadre='gros'` ou `kit.gros_plan / champ / contrechamp / plan_a_deux / plan_groupe` ; caméra
  de cinéma fluide (pas de plan fixe de 20 s : alterne les valeurs de plan, petits travellings) ; profondeur dans le décor.
- **Sous-titres** « Nom: texte », gros, une couleur par perso, contour, jamais rognés : automatiques avec `F.L`. Les petites voix
  de l'utilisateur au début de chaque réplique : automatiques aussi (`kit.replique`).
- **La bonne animation au bon moment** : lis `description` / `usage` / `interdit` de chaque pose et animation (`catalogue/<clé>.json`,
  `poses_fixes`, `meilleure_pose_dialogue`) ; une pose qui colle à l'émotion de la réplique (`pose=` tenue, `geste=` joué UNE fois,
  `apres=` pose finale). Jamais de pose de chute / mort / dégât pour autre chose ; jamais de perso tête en bas ; perso immobile =
  image fixe ; ils se regardent quand ils se parlent (`a.face`).
- **Décors faits par le code, vivants** (`engine/decor2.py`) ; les persos sont éclairés par le lieu (automatique). Lisibilité :
  pas de longue scène toute rouge ou toute noire (alarme : quelques secondes, puis lumière lisible).
- **Noms du serveur seulement** à l'écran ; captions de formes en MAJUSCULES comme dans structure.md § 0. Rien de Paper Afterbell.
- **Son** : uniquement les vrais enregistrements de `assets/sfx` (`kit.sfx`, catalogues `assets/sfx/*/catalog.json`) et les musiques
  du § 5 ; jamais de son synthétisé. Ambiance réelle sous chaque lieu (vent, intérieur, foule…).

## 2. API (moteur `engine/film2.py` + `engine/kit.py`)
```python
from engine import kit, film2, decor2
D, S = kit.scene(90, vue='r2:reunion', lumiere='int_soir')        # durée provisoire ; voir § 4 (durée juste)
F = film2.Film(D, 7)                                              # scène 7 : charge story/film2/scenes/s07.json
E = F.acteur('Evan', x=-40, face=1)                               # planche par défaut (Evan -> evan2) ; cle='darkevan' : forme
yield from F.L(3, pose='bras_croises', cadre='gros')              # réplique #3 (bloquant) ; pos='cri' | 'haut' ; apres=…
n = F.bg(4)                                                       # réplique en fond pendant une action -> nb d'images
yield F.carte(5, style='alerte')                                  # texte d'interface du script (« rep » dont le nom n'est pas un perso)
F.info('STATUT', 'texte libre', style='info', pos='haut', dur=90) # carton système non écrit dans le script : avec parcimonie
F.lie('Evan', autre_acteur)                                       # ses répliques suivent un autre acteur (changement de forme)
F.fin(sauf=())                                                    # à la fin : toutes les répliques jouées, dans l'ordre
film2.run(build, 'sNN')                                           # -> out/film2/sNN.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
```
- Cadrages : `kit.gros_plan(D, a)`, `kit.champ(D, parle, ecoute)`, `kit.contrechamp(D, parle, ecoute)`, `kit.plan_a_deux(D, a, b)`,
  `kit.plan_groupe(D, *acts)`, `kit.plan_large(D, cx, z=…)` (tous avec `duree=`, transitions douces) ; `D.cam.shake(amp, dur)`.
- Déplacements : `S.walk / S.run / S.dash / S.jump` du film 1 (voir `engine/moves.py`, `scenes/` pour des exemples), ou les briques
  de `combat2` pour une action ; `kit.maintenant(D, gen)` lance une action en parallèle de la réplique.
- Interface Discord (`engine/ui.py` + `engine/ui2.py`) : kinds `carte` (panneau système), `notify`, `dialog`, `panel`, `members`,
  `big_text`, `title_vs` — regarde un usage existant (`grep -n "D.ui(" scenes/*.py scenes2/*.py`). Les messages écrits du script
  (s21) = bulles de message à l'écran **+** voix du perso (sous-titre normal). Le texte d'interface vient du script, mot pour mot.
- Décors : `vue='r2:<décor>[:<état>]'` dans `kit.scene`, ou `decor2.pose(D, '<décor>', lumiere=…, etat=…)` à chaque changement de
  lieu (à une coupe), `D.bg['mix']` pour un fondu de lumière. Lieux disponibles : tableau de `engine/DECOR2.md` § 3
  (cour, ciel, espace, snowdin, temple, ecole_int, usine, memoire, reunion ; `livre`, `chambre`, `poppy`, `sommet` sont en cours de
  fabrication : si `decor2.info('<décor>')` lève KeyError, attends-le — boucle `until` de 5 min en 5 min, 90 min maximum — avant de
  conclure qu'il manque, et dis-le dans ton rapport).

## 3. Personnages
Tableau persos → planches : `GUIDE_COMBATS.md` § 3. Persos sans planche par défaut (`engine/film2.py`, dict `PERSO`) :
Organisateur (formulaire / voix hors champ : UI), Modérateur de Poppy et Membre inconnu → recolore une planche existante dans ta
scène (comme `tools/film2_formes.py` / les planches `fond*`) ou garde-les hors champ, et signale-le. Gros plans d'Evan : portraits
`r103_*` de `evan2`. Une pose fixe bien choisie vaut mieux qu'une animation qui boucle mal (« boucle »: « cassee »).

## 4. Fichiers, durée, économie, vérification
- Une scène = `scenes2/sNN_<slug>.py` avec `build()` et `film2.run(build, 'sNN', workers=2, …)`. Durée juste : fais comme
  `scenes2/demo_combat.py` (`build_juste` : une 1re construction mesure, `D.mark('fin')` à la fin, la 2de construit à la bonne
  durée) ou termine par `yield D.N` avec une durée calculée.
- `python3 -I scenes2/sNN_x.py build` (rapide : lis tous les avertissements) ; `… png [images]` (images de contrôle + planche-contact,
  REGARDE-les avec l'outil Read) ; sans argument : rendu complet 1080p + son.
- Machine partagée (4 cœurs, 15 Go, plusieurs équipes) : `workers=2` au plus ; avant un rendu complet, si `free -m` montre moins de
  3500 Mo disponibles, attends (boucle `until`, 1 min) ; un rendu à la fois par équipe.
- Ne touche qu'à TES fichiers (`scenes2/sNN_*`, `out/film2/sNN*`). Moteur partagé (`engine/*.py`) : seulement pour un bug bloquant,
  retouche minimale et compatible, signalée dans ton rapport. Pas de git commit.
- **Scènes mixtes s04, s13, s27** : la séquence de combat est déjà écrite dans `scenes2/sNN_*.py` sous forme d'une fonction
  `combat(D, S, F, A)` (lis-la, garde-la telle quelle sauf bug ; si le fichier n'a pas cette forme, adapte au plus simple). Tu
  ajoutes AUTOUR les battements avant / après (dialogue, montage, UI) dans le même fichier, de façon que `build()` joue TOUTE la
  scène (#0 à la fin) et que `F.fin()` passe sans `sauf`. Raccords : même décor, même état des dégâts, mêmes positions.

## 5. Musique (toutes les scènes hors combat ; `kit.musique(D, fichier, debut_s, db, fondu_in, fondu_out, cles=[(image, dB)…])`)
Sous les répliques la musique est basse (−8 à −12 dB) ; ambiance réelle toujours présente. Silence quand le script dit silence.
| scène | musique | remarques |
|---|---|---|
| s01 | `07_flashback_nostalgique/i_miss_you.ogg` (livre) → `02_soiree_potes/chillin_with_my_friends.mp3` (réveil, comédie) → `10_generique/anime_esque_intro_outro_intro.ogg` (générique d'intro ≈ 35 s, titre du film #34) | |
| s02 | `02_soiree_potes/night_of_friday.ogg` (bas) | mélancolie au compteur qui baisse |
| s03 | `02_soiree_potes/deliciously_sour.mp3` coupée NET aux silences gênants | comédie |
| s04 (avant / après le combat) | `09_epilogue_joyeux/outdoor_adventures.mp3` (Snowdin joyeux) → `03_tension_intrusion/perpetual_tension.mp3` (distorsion) → la séquence de combat a déjà `04_arrivee_mechant/dark_descent.mp3` → après : silence puis `04_arrivee_mechant/evil_approach.flac` (basses, marche lente) | |
| s05 | `03_tension_intrusion/security_breach.mp3` (tension sourde) | |
| s07, s08 | `06_tristesse_perte/a_sad_goodbye.mp3` ; s08 (toit la nuit) `07_flashback_nostalgique/going_different_ways.mp3` | |
| s09 | `01_ouverture_cyber/ominous_technology.mp3` → poursuite `03_tension_intrusion/alert_outsider.mp3` | |
| s10 | `09_epilogue_joyeux/careless_summer.mp3` (bas, solennel / léger) | |
| s11 | `02_soiree_potes/chillin_with_my_friends.mp3` (comique) → fin `06_tristesse_perte/sad_orchestral_theme.flac` | montage |
| s12 | `03_tension_intrusion/perpetual_tension.mp3` | montage d'alerte |
| s13 (autour du combat) | `04_arrivee_mechant/theyre_here.mp3` (menace) → après la défaite `08_espoir_remontee/rise_of_spirit.ogg` (révélation calme) | |
| s14 | `07_flashback_nostalgique/forget_me_not.ogg` très bas + vent | contemplatif |
| s15 | `08_espoir_remontee/rise_of_spirit.ogg` → `08_espoir_remontee/heroic_minority.mp3` (montage motivant) | |
| s21 | `07_flashback_nostalgique/i_miss_you.ogg` | au revoir du Maître |
| s24 | `06_tristesse_perte/leap_into_eternity_live_orchestra.mp3` (la musique s'arrête au #13 : silence) → flashbacks `07_flashback_nostalgique/going_different_ways.mp3` → transformations Dark (#37–45) : **`assets/music/film2/dark_evan_dark_ashura_vs_chronox.mp3` de 0 à ≈12 s** (son intro ; s25 enchaîne à `debut_s≈12`) | |
| s27 (autour du combat) | après la séquence de combat : `03_tension_intrusion/security_breach.mp3` (décision) | |
| **s29** | **`assets/music/film2/evan_sacrifice.mp3` de 0 à ≈17 s** (musique de l'utilisateur : « quand il commence à parler du plan… il compte se faire exploser ») : elle démarre quand Evan expose son plan ; avant, `06_tristesse_perte/sad_orchestral_theme.flac` très bas ou silence. s30 la reprend à `debut_s≈17` | |
| **s31, s32** | **`assets/music/film2/dont_lose_hope.mp3`** (2:13 : 0–7 calme, 7–48 fort, 48–133 très fort) : « quand il fait noir et qu'il y a Evan, il est sur le point de se faire exploser, et après il y a l'énergie de tous les membres qui arrive au dernier moment ». s31 (le noir, souvenirs) démarre à 0 ; s32 la reprend là où s31 s'arrête : la montée « très fort » doit tomber sur l'arrivée de l'énergie des membres | |
| s35 | `05_bataille_epique/boss_battle_2_symphonic_metal.flac` (bas sous les répliques, le canon de Sasaki) | |
| s37 | `09_epilogue_joyeux/happy_endings.mp3` | comédie |
| s38 | `07_flashback_nostalgique/forget_me_not.ogg` | recueilli |
| s39 | `09_epilogue_joyeux/careless_summer.mp3` | comédie douce |
| s40 | `07_flashback_nostalgique/going_different_ways.mp3` → générique de fin `10_generique/anime_esque_intro_outro_fin.ogg` (≈ 60 s) | carton « FIN » #22 |
| s41 | aucune musique : silence + notifications | gag post-générique |
Les crédits musique / sons sont écrits automatiquement par `kit.run` (`out/film2/sNN_credits.txt`) et repris à l'assemblage.

## 6. Rapport à rendre (≤ 20 lignes par scène)
Chemin de la vidéo, durée, battements couverts (tous ?), décors / musiques utilisés, ce que tu as vérifié à l'image et ce que tu
n'as pas vérifié, problèmes connus, retouches du moteur partagé.
