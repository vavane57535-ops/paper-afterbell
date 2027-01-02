# Simon — la peluche qui danse sur ton bureau

Un petit logiciel Windows : des peluches dansent sur l'écran, on les prend à la souris et on les pose où on veut. Programme natif (C++20, Direct3D 11), un seul fichier `Simon.exe`, sans rien à installer à côté.

## Ce qu'il fait

- **Trois places** : devant toutes les fenêtres, sur le bureau (derrière les fenêtres), ou en fond d'écran (derrière les icônes).
- **Neuf danses** relevées image par image (trio, duo, grands bras, moonwalk, cavalier, Eggman dance, Lover dance, Tok tok, Randy jump), ou toutes à la suite. Les pieds restent au sol, sauf quand la danse saute vraiment ; à deux, celui qui passe devant cache l'autre.
- **La danse suit la musique**, jamais l'inverse : le temps est lu dans la position du son. Une musique importée (mp3, wav, ogg, flac, m4a, aac, wma, mp4…) est analysée une fois, temps par temps, même si son tempo bouge.
- **Neuf peluches** : Simon, Militaire, Lun, Usayuko, Ashura, Miles, Tirlot, Lysia, Frigy. Une, deux ou trois dansent ensemble, chacune choisie dans le panneau ; seules celles qui dansent sont chargées.
- Clic : il danse ou s'assoit. Clic droit : tout le reste. Molette : sa taille. Glisser un fichier sur lui : l'importer.
- **Léger** : priorité basse, images calées sur l'écran, 20 par seconde quand il est assis, presque aucune quand il est caché par une fenêtre, aucune pendant un jeu en plein écran, écran verrouillé ou éteint ; 30 par seconde sur batterie ; carte son rendue quand il se tait.

## Fabriquer

Depuis Linux, avec `mingw-w64` et `nsis` :

```bash
make -j4 tout installateur
```

Le programme et son installateur arrivent dans `build/`. Les musiques des vidéos d'origine ne sont **pas** dans ce dépôt (elles ont leurs auteurs) : sans elles, toutes les danses se font sur l'air composé pour le projet. `make MUSIQUES=dossier` ajoute celles qu'on a chez soi (`trio.ogg`, `duo.ogg`, `bras.ogg`, `lune.ogg`, `cavalier.ogg`, `eggman.ogg`, `lover.ogg`, `toktok.ogg`, `randy.ogg`, en Vorbis).

## Ranger

| Dossier | Contenu |
| --- | --- |
| `src/` | le logiciel : `appli` (fenêtres, souris, économies), `rendu` et `velours.hlsl` (le tissu), `corps` (squelette, cheveux souples), `danses`, `son` et `tempo`, `panneau`, `reglages` |
| `res/` | les neuf peluches, leurs portraits, les danses, l'icône, l'air par défaut |
| `outils/` | ce qui fabrique `res/` : la couture des peluches, les visages, le relevé des danses |
| `test/` | `etendue` (rien ne dépasse, aucun à-coup), `tempo_essai`, `atelier` (dessine une danse sans lancer le logiciel), `faux_bureau` (un bureau de Windows pour essayer sous Wine) |
| `pc/` | l'installateur |

Pour les essais : `SIMON_DOSSIER` change le dossier des réglages, `SIMON_ESSAI=1` y écrit une ligne de mesures par seconde.

## Crédits

- Les personnages viennent de la Kaatieverse.
- Air par défaut : composé pour The Kaatieverse Tapes.
- [miniaudio](https://miniaud.io) 0.11 de David Reid (domaine public ou MIT-0) et [stb_vorbis](https://github.com/nothings/stb) de Sean Barrett (domaine public ou MIT), dans `src/tiers/`.
