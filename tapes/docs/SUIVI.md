# Suivi de production

Le brief de la saison est dans [BRIEF.md](BRIEF.md).

## Où en est la saison

| Bande | État |
| --- | --- |
| 01 IL CONNAÎT TON PRÉNOM | jouable du début au générique, trois fins et un bonus |
| 02 à 15 | jaquette et fiche prêtes, scène à produire. Prochaine : **02 LA DERNIÈRE DANSE** |

## Choix faits

- Projet indépendant dans `tapes/`. L'ancien monde ouvert (`requiem/`) n'est pas modifié.
- three.js et Electron, déjà utilisés et éprouvés dans le dépôt. Un seul moteur.
- **Pas de barre d'endurance** : on court sans limite. Le prix, c'est le bruit.
- Simon court moins vite que le joueur (2,55 m/s contre 4), repère peu à peu, hésite, et perd facilement la trace. En mode Histoire, il est encore plus lent.
- **Simon sous contrôle** a son propre modèle (`outils/perso/simon_controle.py`), fait d'après la référence fournie : un seul œil visible, étoile à l'oreille, col roulé déchiré, sangles croisées, treillis, dague, bottes hautes, hache. La main droite ne lâche jamais la hache, la gauche fait tous les gestes affectueux. L'ancien Simon reste sur la photo avec Daniel : c'est lui d'avant.
- **Son visage** : dégradé noir vers gris, pupilles énormes et mates, bouche en deux petits traits, aucun clignement. Il n'a que deux regards, vide ou fixe ; un troisième, perdu, n'apparaît que devant la photo. Ses proportions ne changent jamais : la peur vient de l'immobilité, de la tête baissée, du regard et du noir.
- **La peur** est réunie dans `js/bandes/ferme/peur.js` : image qui se referme, lampes qui baissent, nappe grave, cœur, choc bref. Ce fichier ne change aucune règle du jeu.
- La hache monte et s'arrête à mi-course : dans le RP, son corps refuse de frapper. Il ne frappe donc jamais.
- La tête coupée visible sur la référence n'est pas reprise : elle raconterait un meurtre que cette bande ne montre pas.
- « Toquer contre la vitre » a été ajouté pour pouvoir faire venir Simon à une fenêtre.
- Les jaquettes sont dessinées avec le moteur du jeu (`outils/jaquettes.mjs`).

## Encore temporaire

- **Voix** : synthèse libre, sans imiter personne. Chaque réplique est un fichier `res/son/v_*.ogg`, remplaçable un par un sans toucher au code. Les mots très courts (« Noa ? ») sont les moins naturels.
- **Daniel** : modèle repris de Paper Requiem, aucune nouvelle référence n'ayant été fournie.
- **Mouvements** : repris de Paper Requiem, avec quelques gestes propres à la ferme.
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
2. Créer `js/bandes/<nom>/` avec une classe qui a `charge`, `debut`, `prend` (point de reprise), `maj`, `image` et `libere`, comme `ferme/index.js`.
3. Le lecteur, la sauvegarde, la pause et le générique n'ont pas à changer.
