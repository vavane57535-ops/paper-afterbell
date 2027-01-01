# The Kaatieverse Tapes

Anthologie d'horreur en vue subjective, pour une personne, hors ligne. Une cassette, une histoire. On allume un téléviseur dans un local audiovisuel, on choisit une cassette, et on y entre.

**Version 1.1.1** : une introduction jouable (Noa, la forêt, l'école abandonnée, la porte), le local, quinze cassettes et un acte final qui a deux fins. Chaque cassette est une scène du RP dont un seul détail change : **01, DANIEL N'EST PAS LÀ** (une soirée seule, puis une nuit à survivre à Simon), **02, LA DERNIÈRE DANSE** (le bal de l'école, puis Alice), **03, LES TRACES DU RETOUR** (la montagne, Werewolf et le bois piégé d'∆iden), **04, QUI EST SHAWN ?** (le laboratoire de Hyuto, deux façons de voir), **05, LAQUELLE DES DEUX ?** (l'autre Fen et quatre élèves cachés), **06, QUATORZE** (ramener les élèves sans se retourner), **07, NE QUITTEZ PAS** (évacuer l'école sans réveiller Alice), **08, LA PORTE DE L'INTÉRIEUR** (le cabaret, Miller, et la main d'Alice), **09, LE DERNIER POUR CENT** (le corps de Lysia, commandé au clavier), **10, RESTE EN LIGNE** (Lun, le village abandonné, et ce qui est écrit en rouge), **11, SERVICE DE NUIT** (neuf caméras et un chariot), **12, LE FUSIBLE ROUGE** (l'infirmerie pendant la Lune de sang), **13, DOSSIER 99** (ne pas quitter le Sourire des yeux), **14, TIR AMI** (les Abysses) et **15, PISTE ZÉRO** (trois chaînes, et ses propres pistes). Elles se suivent. Après la quinzième, **l'acte final** commence.

## Jouer

Extraire le zip, puis ouvrir « The Kaatieverse Tapes.exe ». Notice, commandes et réglages : [docs/LISEZ-MOI.txt](docs/LISEZ-MOI.txt).

## Documents

| | |
| --- | --- |
| [docs/CONCEPTION.md](docs/CONCEPTION.md) | L'histoire générale, la saison, la finale, et le plan des cassettes. **Spoilers** |
| [docs/SPOILERS.md](docs/SPOILERS.md) | Le chemin et les fins de chaque cassette, et l'acte final. **Spoilers** |
| [docs/SCRIPT-DIALOGUES.md](docs/SCRIPT-DIALOGUES.md) | Toutes les répliques. **Spoilers** |
| [docs/TESTS.md](docs/TESTS.md) | Ce qui a été testé, mesuré, et ce qui ne l'a pas été |
| [docs/SUIVI.md](docs/SUIVI.md) | État de la saison, choix faits, suite |

## Fabriquer

Il faut Node 22.

```sh
npm install --no-save && node pc/build.mjs Kaatieverse-Tapes-PC.zip
```

Tests : `npm install --no-save && npx playwright install chromium`, puis `node test/intro.mjs` (l'introduction), `node test/scenarios.mjs` (la cassette 01), `node test/scenarios_bal.mjs` (la cassette 02), `node test/ski_partie.mjs eau` (la cassette 03), `node test/labo_partie.mjs copie` (la cassette 04), `node test/bandes.mjs 12` (les cassettes 05 à 15, et 16 pour l'acte final), `node test/final.mjs` (l'acte final vu du local), `node test/murs.mjs ecole` (trous et murs invisibles), `node test/joueurs.mjs touche 500 1 cles` (un joueur qui fait n'importe quoi, la nuit), `node test/babil.mjs` (les voix), `node test/bureau.mjs <dossier>` (l'application installée ailleurs). Ajouter `test` à l'adresse de la page affiche l'état de Simon, le dernier bruit entendu et la phase en cours.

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
| `js/bandes/labo/`, `double/`, `quatorze/`, `telephone/`, `porte/`, `pourcent/`, `ligne/`, `nuit/`, `fusible/`, `dossier/`, `tir/`, `zero/` | Les cassettes 04 à 15, dans l'ordre. À partir de la 05, elles partagent `js/noyau/bande.js` |
| `js/bandes/final/` | L'acte final |
| `js/bandes/ecole/` | L'école, commune à l'introduction (abandonnée) et à la cassette 02 (en fête) |
| `res/`, `outils/` | Ressources, et scripts qui les fabriquent |
| `pc/`, `test/` | Version PC, essais |

Crédits des sons, polices, voix et mouvements : `js/credits.js`, affichés dans le jeu.
