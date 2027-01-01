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
| 05 | jouable, refaite en 1.1 : l'autre Fen et les quatre élèves cachés, deux fins |
| 06 | jouable, refaite en 1.1 : le laboratoire, la corde, la course, deux fins |
| 07 | jouable, refaite en 1.1 : l'évacuation et le téléphone cassé, deux fins |
| 08 | jouable, refaite en 1.1 : le cabaret, Miller, Lun, le fragment, deux fins |
| 09 | jouable, refaite en 1.1 : la fuite en ville, puis la mémoire, deux fins |
| 10 | jouable, refaite en 1.1 : Aduz, le village, l'hôpital, l'Entité, deux fins |
| 11 | jouable, refaite en 1.1 : le gardien, Blue et Colt, deux fins |
| 12 | jouable, refaite en 1.1 : Elly tient l'infirmerie, deux fins |
| 13 | jouable, refaite en 1.1 : la forêt, le Sourire, le deuxième nom, deux fins |
| 14 | jouable, refaite en 1.1 : les Abysses, immenses et noirs, deux fins |
| 15 | jouable, refaite en 1.1 : le Royaume du vide, les trois chaînes, deux fins |
| Acte final | jouable, refait en 1.1 : quatorze salles décorées, et deux vraies fins pour Noa. Il part seul après la 15 |

## Choix faits

- **Univers parallèle.** Yiero a gagné. Chaque cassette part d'un moment du RP et n'en change qu'une chose. L'acte final remet ces moments à leur place.
- **Fidélité au RP (1.1).** On joue la vraie scène, avec ses lieux et ses présents ; un seul détail bouge, et tard.
- **Pas de mains en vue subjective** (1.1), à la demande de l'utilisateur.
- **Des corps qui vivent** (1.1, `js/noyau/vie.js`) : les personnages se penchent au départ et dans les virages, font des petits pas pour pivoter, soufflent après avoir couru, changent de jambe d'appui et posent leurs pieds sur les marches et les pentes.
- **Cassettes remontées.** Les parties commencées sur les anciennes 05 à 15 repartent du début (`MONTAGE`, dans `js/noyau/sauvegarde.js`) ; les anciennes fins sont gardées de côté.
- **Noa n'est jamais dans une cassette**, sauf dans l'acte final. On y joue quelqu'un du RP : Claire (01), Elly (02), Shoda (03), Ashura (04, 15), Simon (05, 08, 14), Lysia (06, 09), Miss Grace (07), Lun (10), un gardien (11), Elly (12), le Bélier Noir (13).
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
