# The Kaatieverse Tapes

Anthologie d'horreur en vue subjective, pour une personne, hors ligne. Une cassette, une histoire. On allume un téléviseur dans un local audiovisuel, on choisit une cassette, et on y entre.

**Version 0.6.0** (la cassette **03, LES TRACES DU RETOUR**, est jouable) : une introduction jouable (Noa, la forêt, l'école abandonnée, la porte), le local et ses quinze jaquettes, et les cassettes **01, DANIEL N'EST PAS LÀ** (une soirée seule, puis une nuit à survivre à Simon) et **02, LA DERNIÈRE DANSE** (le bal de l'école, puis Alice). Les cassettes 03 à 15 sont affichées « en restauration » et ne se lancent pas.

## Jouer

Extraire le zip, puis ouvrir « The Kaatieverse Tapes.exe ». Notice, commandes et réglages : [docs/LISEZ-MOI.txt](docs/LISEZ-MOI.txt).

## Documents

| | |
| --- | --- |
| [docs/CONCEPTION.md](docs/CONCEPTION.md) | L'histoire générale, la saison, la finale, et le plan détaillé de l'introduction et des cassettes 01 et 02. **Spoilers** |
| [docs/SPOILERS.md](docs/SPOILERS.md) | Le chemin et les fins des cassettes 01 et 02. **Spoilers** |
| [docs/SCRIPT-DIALOGUES.md](docs/SCRIPT-DIALOGUES.md) | Toutes les répliques. **Spoilers** |
| [docs/TESTS.md](docs/TESTS.md) | Ce qui a été testé, mesuré, et ce qui ne l'a pas été |
| [docs/SUIVI.md](docs/SUIVI.md) | État de la saison, choix faits, suite |

## Fabriquer

Il faut Node 22.

```sh
npm install --no-save && node pc/build.mjs Kaatieverse-Tapes-PC.zip
```

Tests : `npm install --no-save && npx playwright install chromium`, puis `node test/intro.mjs` (l'introduction), `node test/scenarios.mjs` (la cassette 01), `node test/scenarios_bal.mjs` (la cassette 02), `node test/murs.mjs ecole` (trous et murs invisibles), `node test/joueurs.mjs touche 500 1 cles` (un joueur qui fait n'importe quoi, la nuit), `node test/babil.mjs` (les voix), `node test/bureau.mjs <dossier>` (l'application installée ailleurs). Ajouter `test` à l'adresse de la page affiche l'état de Simon, le dernier bruit entendu et la phase en cours.

## Rangement

| Dossier | Contenu |
| --- | --- |
| `js/noyau/` | Ce qui sert à toutes les cassettes : rendu, déplacement, interactions, sons, portes, personnages, sauvegarde, réglages |
| `js/local/` | Le local, le magnétoscope, les boîtes |
| `js/bandes/index.js` | Les quinze fiches |
| `js/bandes/avant/` | L'introduction : forêt, école, ombres, porte |
| `js/bandes/maison/` | La cassette 01 ; toutes ses valeurs de réglage sont dans `valeurs.js`, tous ses textes dans `textes.js` |
| `js/bandes/bal/` | La cassette 02, rangée de la même façon |
| `js/bandes/ski/` | La cassette 03 : la montagne, Werewolf, ∆iden |
| `js/bandes/ecole/` | L'école, commune à l'introduction (abandonnée) et à la cassette 02 (en fête) |
| `res/`, `outils/` | Ressources, et scripts qui les fabriquent |
| `pc/`, `test/` | Version PC, essais |

Crédits des sons, polices, voix et mouvements : `js/credits.js`, affichés dans le jeu.
