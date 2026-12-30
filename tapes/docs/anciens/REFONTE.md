# Cassette 01, version 0.2 : plan de la refonte

Trois sources, dans cet ordre de priorité :
1. le dernier message de la personne qui commande le jeu (résumé juste dessous) ;
2. `BRIEF-REFONTE-01.md` : scénario, dialogues définitifs, recette ;
3. ce plan, qui règle ce que les deux autres laissent ouvert.

## Ce qui a été reproché à la 0.1.2
- La maison ne ressemble pas à celle de Daniel, ni au Colorverse. Seize captures de référence ont été données.
- Le jeu ne fait pas peur, il ne s'y passe rien.
- Les voix sont atroces. Choix retenu : **pas de voix enregistrées, des bips à la Undertale**, réglés sur le physique de chacun (petit = aigu).
- Simon dit deux phrases à la fois, on n'y comprend rien.
- Sorti de la maison alors que Simon était dehors, le joueur a été **ignoré un quart d'heure** parce qu'il n'avait pas fait les étapes d'avant. Prendre l'assiette trop tôt casse le jeu.
- « Il faut partir du principe que le joueur va fouiller partout. » Rien ne doit être linéaire.

## Règles de fabrication qui en découlent
1. **Aucune étape n'attend une corvée.** Chaque temps du récit a une condition, une solution de secours en temps, et une variante pour chaque endroit où peut se trouver le joueur, dehors compris.
2. **Simon réagit toujours.** Dès qu'il est là, il a une position réelle, des yeux, des oreilles et un but. Si le joueur est dehors et qu'il le voit, il lui parle dehors.
3. **Une seule réplique à la fois** (`noyau/dialogue.js`). Une réplique coupée reprend à son début ou est abandonnée, jamais superposée.
4. **Tout ce qui se touche se touche dans n'importe quel ordre**, dès la première seconde, sans rien casser.
5. **On peut toujours finir** : quoi qu'il fasse (rien, tout fermer, fuir, se cacher quatre minutes), le joueur a une fin à portée.
6. Pas d'omniscience de Simon, pas d'apparition dans le dos, pas de cri, pas de percussion pour une présence non perçue.

## Direction artistique : le Colorverse la nuit
Couleurs **franches** : murs violets et bleu lavande, plancher orangé, moquettes rouges, sol en damier noir et blanc, pots orange, lierre vert sombre. Ambiance bleu-violet dans l'ombre, lumière blanc chaud très douce autour des **ampoules cubiques** suspendues, halo autour d'elles. Volumes simples à arêtes adoucies, grain des matières visible (moucheté des murs, veines du bois, moquette bouclée). Ni gris, ni hachures, ni traits d'encre. La nuit dehors est bleu canard à l'horizon, noire en haut, avec des lanternes jaunes sur potence.
La peur vient du **contraste** : une maison chaude et colorée qu'une présence éteint pièce après pièce. Quand Simon est tout près, la bande perd ses couleurs.

## La maison (mètres ; +x est, −x ouest, +z sud = façade, −z nord ; y vers le haut)
Mesures prévues au départ. Celles du jeu sont dans `js/bandes/maison/plan.js` : le mur nord a reculé de 50 cm et quelques chambres ont changé de profondeur en suivant les captures.

Rez-de-chaussée y = 0, plafond 2,85. Étage y = 3,05, plafond 5,70. Grenier y = 5,90, faîtage 9,0. Terrain y = −0,45.

| Pièce | x | z | Réf. |
|---|---|---|---|
| hall (entrée, double escalier) | −2,92 … 2,92 | −2,82 … 6,85 | 16 |
| cuisine | −9,25 … −3,08 | −1,92 … 6,85 | 04 |
| salon | 3,08 … 9,25 | −1,92 … 6,85 | 02 |
| cagibi (porte de derrière) | −9,25 … −3,08 | −7,90 … −2,08 | 08 |
| bains | −2,92 … 1,14 | −7,90 … −2,98 | 07 |
| infirmerie | 1,30 … 3,44 | −7,90 … −2,98 | 03 au fond |
| hobby (téléphone, répondeur, porte rouge) | 3,60 … 9,25 | −7,90 … −2,08 | 03 |
| couloirG (étage, gauche) | −4,90 … −3,08 | −7,90 … 6,85 | 15 |
| daniel / claire / engel (ouest, du nord au sud) | −9,25 … −5,06 | −7,90…−3,10 / −2,94…1,90 / 2,06…6,85 | 06 / 09 / 13 |
| couloirD (étage, droite) | 3,08 … 4,90 | −7,90 … 6,85 | 14 |
| sofia / biscuit / anova (est, du nord au sud) | 5,06 … 9,25 | idem | 12 / 11 / 10 |
| mezzanine (balcon, escalier du grenier) | −2,92 … 2,92 | 0,90 … 6,85 | — |
| grenier (chambre de Simon et Alice) | −4,60 … 4,60 | −6,50 … 6,60 | 05 |

**Escalier du hall** : volée centrale de z = 1,2 (y 0) à z = −1,36 (y 1,5), palier jusqu'au mur du fond, porte blanche vitrée en haut (elle mène à la salle de bains, qui est derrière et en contrebas), puis deux volées latérales vers l'ouest et l'est jusqu'aux deux couloirs.
**Boucles** : hall → cuisine → cagibi → bains → palier → hall, et hall → salon → hobby → infirmerie → bains. À l'étage : couloir gauche → mezzanine → couloir droit → escalier. Aucun cul-de-sac au rez-de-chaussée.
**Accès depuis dehors** : porte d'entrée (sud), porte de derrière (cagibi, nord), porte rouge (hobby, nord), porte du balcon (étage, on y grimpe par le porche et le lierre), fenêtre du bureau (hobby, nord, la seule qui coulisse). Les autres vitrages sont fixes.
**« Le bureau »** : l'établi bleu de Daniel, au fond de la salle des hobbies, avec le téléphone à fil et le répondeur, à un mètre de la fenêtre qui coulisse.
