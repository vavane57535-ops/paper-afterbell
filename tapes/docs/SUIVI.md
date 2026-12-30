# Suivi de production

Le brief de la saison est dans [BRIEF.md](BRIEF.md), celui de la refonte de la bande 01 dans [BRIEF-REFONTE-01.md](BRIEF-REFONTE-01.md), et le plan qui en découle dans [REFONTE.md](REFONTE.md).

## Où en est la saison

| Bande | État |
| --- | --- |
| 01 IL CONNAÎT TON PRÉNOM | jouable du début au générique, trois fins et un bonus |
| 02 à 15 | jaquette et fiche prêtes, scène à produire. Prochaine : **02 LA DERNIÈRE DANSE** |

## Choix faits

- Projet indépendant dans `tapes/`. L'ancien monde ouvert (`requiem/`) n'est pas modifié.
- three.js et Electron, déjà utilisés et éprouvés dans le dépôt. Un seul moteur.
- **La maison** suit les seize captures fournies : pièces, couleurs, meubles, hall à double escalier, deux couloirs, sept chambres. Le plan est dans `js/bandes/maison/plan.js`. Les portraits et logos visibles sur les captures sont remplacés par des paysages et des motifs.
- **Aucun ordre imposé** : chaque temps du récit a une condition, une solution de secours en temps et une variante selon l'endroit où se trouve le joueur, dehors compris.
- **Une seule réplique à la fois** (`js/noyau/dialogue.js`).
- **Voix** : des bips calculés (`js/noyau/babil.js`), réglés sur le physique de chacun. Grand et large = grave, petit = aigu. L'ancien Simon et celui d'aujourd'hui partagent un timbre, un ton et demi plus bas aujourd'hui.
- **Pas de barre d'endurance** : on court sans limite. Le prix, c'est le bruit.
- Simon court moins vite que le joueur (2,55 m/s contre 4), repère peu à peu, hésite, et perd facilement la trace. En mode Histoire, il est encore plus lent (2 m/s).
- **Simon sous contrôle** garde son modèle de la 0.1.2 (`outils/perso/simon_controle.py`), fait d'après la référence fournie. La main droite ne lâche jamais la hache, et il ne frappe jamais. L'ancien Simon reste sur la photo : c'est lui d'avant.
- **Son visage** : dégradé noir vers gris, pupilles énormes et mates, bouche en deux petits traits, aucun clignement. Ses proportions ne changent jamais : la peur vient de l'immobilité, de la tête baissée, du regard et du noir.
- **La peur** est réunie dans `js/bandes/maison/peur.js` : image qui se referme, lampes qui baissent, nappe grave, cœur, éclairs, phares, choc bref. Ce fichier ne change aucune règle du jeu.
- La tête coupée visible sur la référence n'est pas reprise : elle raconterait un meurtre que cette bande ne montre pas.
- Les jaquettes sont dessinées avec le moteur du jeu (`outils/jaquettes.mjs`). Celle de la bande 01 montre la vraie cuisine de Daniel.

## Encore temporaire

- **Voix enregistrées** : aucune, c'est voulu. La liste des prises, si l'on en veut un jour, est à la fin de [SCRIPT-DIALOGUES.md](SCRIPT-DIALOGUES.md).
- **Daniel** : modèle repris de Paper Requiem, aucune nouvelle référence n'ayant été fournie.
- **Mouvements** : repris de Paper Requiem, avec quelques gestes propres à cette bande.
- **Musique** : aucune. L'ambiance suffit à cette bande ; le réglage existe pour les suivantes.

## À prévoir pour les prochaines bandes

- Raven doit être refait d'après la nouvelle référence : cheveux noirs courts, gilet, chemise, pipe, et le visage moitié noir, moitié blanc.
- Frigy n'a pas encore de modèle.
- Elly, Alice, Miller, Fen, Claire, Hyuto, Shawn, le loup-garou, Aiden, Locky, Koshi, Agetha, Le Sourire, Le Bélier Noir, Miss Grace et Yiero sont à comparer aux nouvelles références avant leur première apparition.
- Certaines références portent la signature de leur auteur : elles servent à s'orienter et ne sont jamais copiées dans le projet.

## Détails gardés hors champ

- Ce que Simon vient chercher : lui-même ne sait plus.
- Qui l'a blessé, et ce que Daniel sait de sa nuit.
- Ce que Simon devient ensuite. Aucune fin ne le guérit ni ne fixe son avenir dans le RP.
- Noa est un hôte inventé, sans genre précisé.

## Ajouter une bande

1. Compléter sa fiche dans `js/bandes/index.js` : `statut`, `scene`, `fins`, `indices`.
2. Créer `js/bandes/<nom>/` avec une classe qui a `charge`, `debut`, `prend` (point de reprise), `maj`, `image` et `libere`, comme `maison/index.js`.
3. Le lecteur, la sauvegarde, la pause et le générique n'ont pas à changer.
