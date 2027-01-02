# Simon — la peluche qui danse sur ton bureau

Un petit logiciel Windows : la peluche de Simon danse sur l'écran, on la prend à la souris et on la pose où on veut. Programme natif (C++20, Direct3D 11), un seul fichier `Simon.exe`, sans rien à installer à côté.

## Ce qu'il fait

- **Trois places** : devant toutes les fenêtres, sur le bureau (derrière les fenêtres), ou en fond d'écran (derrière les icônes).
- **Cinq danses** relevées image par image (trio, duo, grands bras, moonwalk, cavalier), ou toutes à la suite.
- **La danse suit la musique**, jamais l'inverse : le temps est lu dans la position du son. Une musique importée (mp3, wav, ogg, flac, m4a, aac, wma, mp4…) est analysée une fois, temps par temps, même si son tempo bouge.
- **Un, deux ou trois Simon**, chacun avec sa tenue (classique ou militaire).
- Clic : il danse ou s'assoit. Clic droit : tout le reste. Molette : sa taille. Glisser un fichier sur lui : l'importer.
- **Léger** : priorité basse, images calées sur l'écran, 20 par seconde quand il est assis, presque aucune quand il est caché par une fenêtre, aucune pendant un jeu en plein écran, écran verrouillé ou éteint ; 30 par seconde sur batterie ; carte son rendue quand il se tait.

## Fabriquer

Depuis Linux, avec `mingw-w64` et `nsis` :

```bash
make -j4 tout installateur
```

Le programme et son installateur arrivent dans `build/`. Les musiques des vidéos d'origine ne sont **pas** dans ce dépôt (elles ont leurs auteurs) : sans elles, toutes les danses se font sur l'air composé pour le projet. `make MUSIQUES=dossier` ajoute celles qu'on a chez soi (`trio.ogg`, `duo.ogg`, `bras.ogg`, `lune.ogg`, `cavalier.ogg`, en Vorbis).

## Ranger

| Dossier | Contenu |
| --- | --- |
| `src/` | le logiciel : `appli` (fenêtres, souris, économies), `rendu` et `velours.hlsl` (le tissu), `corps` (squelette, cheveux souples), `danses`, `son` et `tempo`, `panneau`, `reglages` |
| `res/` | les deux peluches, les danses, l'icône, l'air par défaut |
| `outils/` | ce qui fabrique `res/` : la couture des peluches, les visages, le relevé des danses |
| `test/` | `etendue` (rien ne dépasse, aucun à-coup), `tempo_essai`, `atelier` (dessine une danse sans lancer le logiciel), `faux_bureau` (un bureau de Windows pour essayer sous Wine) |
| `pc/` | l'installateur |

Pour les essais : `SIMON_DOSSIER` change le dossier des réglages, `SIMON_ESSAI=1` y écrit une ligne de mesures par seconde.

## Crédits

- Simon : personnage de la Kaatieverse.
- Air par défaut : composé pour The Kaatieverse Tapes.
- [miniaudio](https://miniaud.io) 0.11 de David Reid (domaine public ou MIT-0) et [stb_vorbis](https://github.com/nothings/stb) de Sean Barrett (domaine public ou MIT), dans `src/tiers/`.
