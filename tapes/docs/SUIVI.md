# Suivi de production

La référence est [CONCEPTION.md](CONCEPTION.md) : histoire générale, saison, finale, introduction et cassette 01. Les documents des versions 0.1 et 0.2 sont dans [anciens/](anciens/LISEZ-MOI.md).

## Où en est la saison

| | État |
| --- | --- |
| Introduction | jouable du début à la fin |
| 01 DANIEL N'EST PAS LÀ | jouable du début au générique, deux fins |
| 02 à 15 | jaquette, titre et point de bascule écrits, scène à produire. Prochaine : **02 LA DERNIÈRE DANSE** |
| Finale (Yiero, Agetha, Noa) | écrite dans la conception, à produire après la 15 |

## Choix faits

- **Univers parallèle.** Yiero a gagné. Chaque cassette part d'un moment du RP et n'en change qu'une chose. La finale remet ces moments à leur place.
- **Noa n'est jamais dans une cassette.** On y joue quelqu'un du RP. Dans la 01 : Claire.
- **Simon tue.** Il ne négocie pas, il cherche Alice. Le premier coup blesse, le deuxième tue. L'image se casse avant l'impact.
- **Un seul objectif affiché**, toujours une action simple.
- **Pas de bruits écrits à l'écran.** L'option existe dans Réglages > Confort, coupée au départ.
- **Simon a deux cerveaux** : un directeur sait où est le joueur et dose la pression, Simon ne connaît que ce qu'il voit et entend (`directeur.js`, `simon.js`).
- **Pas de barre d'endurance.** Le prix de la course, c'est le bruit. Simon court moins vite que le joueur.
- **Sa démarche** est calculée (`js/noyau/demarche.js`) : lente, ample, tête vissée sur sa proie, hache qui pend ; penchée en avant quand il court. Son modèle n'a pas changé.
- **La maison** suit toujours les seize captures fournies.
- **L'école** de l'introduction est celle de Paper Requiem, rendue abandonnée (`outils/ecole.mjs`). Paper Requiem n'est pas modifié.
- **Voix** : des bips calculés (`js/noyau/babil.js`), réglés sur le physique de chacun.

## Encore temporaire

- **Daniel, Claire et les mouvements** : repris de Paper Requiem.
- Le bandeau des infos à la télé (orages, coupures, route du barrage) est inventé pour l'ambiance.

## À prévoir pour les prochaines cassettes

- Raven doit être refait d'après la nouvelle référence : cheveux noirs courts, gilet, chemise, pipe, et le visage moitié noir, moitié blanc.
- Frigy n'a pas encore de modèle.
- Les autres personnages sont à comparer aux nouvelles références avant leur première apparition.
- Certaines références portent la signature de leur auteur : elles servent à s'orienter et ne sont jamais copiées dans le projet.

## Ajouter une cassette

1. Compléter sa fiche dans `js/bandes/index.js` : `statut`, `scene`, `fins`, `indices`, `note` (le mot d'Agetha au retour).
2. Créer `js/bandes/<nom>/` avec une classe qui a `charge`, `debut`, `prend` (point de reprise), `maj`, `image` et `libere`, comme `maison/index.js`.
3. Le lecteur, la sauvegarde, la pause et le générique n'ont pas à changer.
