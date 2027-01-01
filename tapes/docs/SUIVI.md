# Suivi de production

La référence est [CONCEPTION.md](CONCEPTION.md) : histoire générale, saison, finale, introduction et cassette 01. Les documents des versions 0.1 et 0.2 sont dans [anciens/](anciens/LISEZ-MOI.md).

## Où en est la saison

| | État |
| --- | --- |
| Introduction | jouable du début à la fin |
| 01 DANIEL N'EST PAS LÀ | jouable du début au générique, deux fins |
| 02 LA DERNIÈRE DANSE | jouable du début au générique, deux fins |
| 03 | jouable, refaite en 0.7 : noire, traque de Werewolf, bois piégé d'∆iden |
| 04 | jouable (0.7) : laboratoire de Hyuto, deux visions |
| 05 | jouable (0.8) : deux Fen dans l'école, deux fins |
| 06 | jouable (0.8) : la corde et les quatorze élèves, deux fins |
| 07 | jouable (0.8) : les téléphones et Alice qui dort, deux fins |
| 08 | jouable (0.9) : Alice par la main, deux fins |
| 09 | jouable (0.9) : sept souvenirs, des ordres tapés, deux fins |
| 10 | jouable (0.9) : l'appartement en boucle et les objectifs menteurs, deux fins |
| 11 | jouable (0.9) : neuf caméras, un chariot, des câbles, deux fins |
| 12 | jouable (1.0) : l'infirmerie, trois circuits et deux fusibles, deux fins |
| 13 | jouable (1.0) : le bunker du Sourire, deux fins |
| 14 | jouable (1.0) : les Abysses, des vrais et des faux, deux fins |
| 15 | jouable (1.0) : trois leviers et ses propres doubles, deux fins |
| Acte final | jouable (1.0) : Noa dans les quinze bandes, une fin. Il part seul quand les quinze sont vues |

## Choix faits

- **Univers parallèle.** Yiero a gagné. Chaque cassette part d'un moment du RP et n'en change qu'une chose. L'acte final remet ces moments à leur place.
- **Noa n'est jamais dans une cassette**, sauf dans l'acte final. On y joue quelqu'un du RP : Claire (01), Elly (02), Shoda (03), Ashura (04, 15), Simon (05, 08, 14), Lysia (06, 09), Miss Grace (07), Lun (10), un gardien (11), Frigy (12), le Bélier Noir (13).
- **Simon tue.** Il ne négocie pas, il cherche Alice. Le premier coup blesse, le deuxième tue. L'image se casse avant l'impact.
- **Un seul objectif affiché**, toujours une action simple.
- **Pas de bruits écrits à l'écran.** L'option existe dans Réglages > Confort, coupée au départ.
- **Alice joue à cache-cache** (`js/bandes/bal/manches.js`, `alice.js`) : elle rentre, compte, annonce, cherche. Elle triche quand elle est fâchée, mais elle rit toujours avant. Sa colère a trois paliers et ne s'affiche jamais.
- **Fen ne parle jamais.** Deux coups, oui. Un coup, non.
- **Le sang et les membres arrachés** : sur les adultes et les créatures seulement, jamais sur un élève. Réglage « Violence réduite ».
- **Simon a deux cerveaux** : un directeur sait où est le joueur et dose la pression, Simon ne connaît que ce qu'il voit et entend (`directeur.js`, `simon.js`).
- **Pas de barre d'endurance.** Le prix de la course, c'est le bruit. Simon court moins vite que le joueur.
- **Sa démarche** est calculée (`js/noyau/demarche.js`) : lente, ample, tête vissée sur sa proie, hache qui pend ; penchée en avant quand il court. Si l'on tourne autour d'un meuble, il le casse, glisse par-dessus ou lance sa hache (`ajouts/cercle.js`).
- **La maison** suit toujours les seize captures fournies.
- **L'école** de l'introduction est reconstruite en vrais volumes (`js/bandes/ecole/`), en deux états : abandonnée et en fête. Le mobilier vient de Paper Requiem (`outils/ecole.mjs`). Paper Requiem n'est pas modifié.
- **Voix** : des bips calculés (`js/noyau/babil.js`), réglés sur le physique de chacun.

- **Les personnages sont faits d'après les dessins fournis**, un par un (`outils/perso/`), et rien d'autre. Un personnage sans dessin n'est pas montré.

## Encore temporaire

- **Les mouvements et les élèves du bal** : repris de Paper Requiem.
- Le bandeau des infos à la télé (orages, coupures, route du barrage) est inventé pour l'ambiance.

## À savoir

- Certaines références portent la signature de leur auteur : elles servent à s'orienter et ne sont jamais copiées dans le projet.

## Ajouter une cassette

1. Compléter sa fiche dans `js/bandes/index.js` : `statut`, `scene`, `fins`, `indices`, `note` (le mot d'Agetha au retour).
2. Créer `js/bandes/<nom>/` avec une classe qui a `charge`, `debut`, `prend` (point de reprise), `maj`, `image` et `libere`, comme `maison/index.js`.
3. Le lecteur, la sauvegarde, la pause et le générique n'ont pas à changer.
