# The Kaatieverse Tapes

Anthologie d'horreur en vue subjective, pour une personne, hors ligne. Une cassette, une histoire. On allume un téléviseur dans un local audiovisuel, on choisit une bande, et on y entre.

**Version 0.2.0** : le local, les quinze jaquettes et la cassette **01, IL CONNAÎT TON PRÉNOM**, du lancement au générique, entièrement refaite : la vraie maison de Daniel, un scénario sans ordre imposé, trois fins et un bonus. Les bandes 02 à 15 sont affichées « en restauration » et ne se lancent pas.

## Jouer

Extraire le zip, puis ouvrir « The Kaatieverse Tapes.exe ». Notice, commandes et réglages : [docs/LISEZ-MOI.txt](docs/LISEZ-MOI.txt).

## Documents

| | |
| --- | --- |
| [docs/SPOILERS.md](docs/SPOILERS.md) | Conditions des fins. **Spoilers** |
| [docs/TESTS.md](docs/TESTS.md) | Ce qui a été testé, mesuré, et ce qui ne l'a pas été |
| [docs/SUIVI.md](docs/SUIVI.md) | État de la saison, éléments temporaires, suite |
| [docs/SCRIPT-DIALOGUES.md](docs/SCRIPT-DIALOGUES.md) | Toutes les répliques, et les prises de voix qui manquent. **Spoilers** |
| [docs/BRIEF.md](docs/BRIEF.md), [docs/BRIEF-REFONTE-01.md](docs/BRIEF-REFONTE-01.md) | Le brief de la saison, et le cahier de refonte de la cassette 01 |

## Fabriquer

Il faut Node 22.

```sh
npm install --no-save && node pc/build.mjs Kaatieverse-Tapes-PC.zip
```

Tests : `npm install --no-save && npx playwright install chromium && node test/scenarios.mjs` (les vingt cas du cahier), `node test/joueurs.mjs touche` (un joueur qui fait n'importe quoi), `node test/bureau.mjs <dossier>` (l'application installée ailleurs). Ajouter `test` à l'adresse de la page affiche l'état de Simon, le dernier bruit entendu et la phase en cours.

## Rangement

| Dossier | Contenu |
| --- | --- |
| `js/noyau/` | Ce qui sert à toutes les bandes : rendu, déplacement, interactions, sons, portes, personnages, sauvegarde, réglages |
| `js/local/` | Le local, le magnétoscope, les boîtes |
| `js/bandes/index.js` | Les quinze fiches |
| `js/bandes/maison/` | La cassette 01 ; toutes ses valeurs de réglage sont dans `valeurs.js`, tous ses textes dans `textes.js` |
| `res/`, `outils/` | Ressources, et scripts qui les fabriquent |
| `pc/`, `test/` | Version PC, essais |

Crédits des sons, polices, voix et mouvements : `js/credits.js`, affichés dans le jeu.
