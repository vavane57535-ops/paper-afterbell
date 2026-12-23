# Dessiner une nouvelle pose d'Erzo ou de Tango

Le commanditaire est très clair : **« toujours dans le même style : si c'est différent, ça gâchera tout »**, et il a déjà refusé des
sprites « découpés » (membres collés, pantin). Une pose est bonne quand, posée entre deux vraies images de la planche, personne ne
peut dire laquelle est neuve, et quand on comprend l'action en un dixième de seconde.

Outil : `tools/atelier.py` (lire son en-tête et ses fonctions). Modèle fini à imiter : `a_modeles.py`, pose `ventre1`.

    python3 -I tools/atelier.py lettres erzo 16_0                    la grille de lettres d'une vraie image, avec coordonnées
    python3 -I tools/atelier.py montre F.jpg nom1 nom2                x10, à côté des vraies images `refs` (cadre bleu) -> puis regarder F.jpg
    python3 -I tools/atelier.py apercu F.jpg tangoc:7_2 erzon:ventre1  dans le vrai décor, à l'échelle du film : le 1er frappe, le 2e reçoit
    python3 -I tools/atelier.py apercu F.jpg erzon:cri1                un seul perso dans la cour
    python3 -I tools/atelier.py controle nom1 nom2                    contrôles automatiques (palette, contour, taille, trous)

## Méthode qui marche
1. Partir de la vraie image la plus proche de la pose voulue : tête + torse d'un seul tenant quand c'est possible.
2. Prendre les morceaux avec `poly`/`rect`/`sans` sur `src(...)` et les poser AU PIXEL PRÈS. Un morceau non tourné reste parfait.
   `miroir`, `quart` (90°) sont sans perte. `tourne` (angle libre) abîme les pixels : seulement pour un membre, puis redessiner le
   contour à la main ; jamais pour une tête (sauf si le visage est entièrement repris ensuite).
3. Redessiner À LA MAIN (`dessine`, blocs ASCII) tout ce qui relie les morceaux : épaule, coude, bassin, cuisse, dreads. Les membres
   d'Erzo sont fins (bras et jambes : 2 à 3 px de couleur + contour), ses mains énormes (10-12 px), ses chaussures 12-14 px.
4. Regarder l'image x10 ET l'aperçu dans le décor, corriger, recommencer (au moins trois tours par pose). Comparer avec les refs.

## Style (les deux planches)
- Contour : 1 px, sombre (`#` ; aussi `d`, `q`, `o` sur Erzo), fermé, jamais doublé. Pas de lissage, pas de couleur hors palette.
- Lumière d'en haut : `R` en haut/devant, `r` puis `d` dessous et entre les dreads ; gants `W` avec ombre `w`/`q` en bas.
- Le bras et la jambe ÉLOIGNÉS sont plus sombres (gant `w`/`q`, rouge `r`/`d`).
- Proportions constantes : tête d'Erzo ≈ 19 x 14 px, perso debout 26 x 34 ; Tango debout 28 x 38. Surface d'une pose : 480 à 800 px.
- Erzo : museau `Y/O/o`, nez noir au bord gauche du museau, croissant blanc `WW` sur le torse, chaussettes vertes `g/G`, chaussures
  rouges à bande blanche et plaque jaune `J/A`, semelle `w/q`. Dreads : mèches `R/r/d` séparées par des traits `#`.
- Tango : lunettes rouges sur le front (toujours là), veste de cuir noire `#cC` à liseré `f`, œil bleu `e`, ventre `Y`, cicatrices,
  jambes vertes, bottes noires à flammes vertes.
- Jamais la tête en bas. Jamais de perso qui sourit quand il a mal. Yeux de douleur : traits noirs courts sur la couleur de peau du
  front (voir `ventre1`) ou œil plissé (16_17) ; pas d'yeux en croix comiques.
- Flou de frappe (smear) autorisé sur UNE image de contact, plein et net, avec les gris des gants (voir 25_24 et tangoc 8_2) : pas de
  transparence, pas de tache informe : le poing ou le pied doit rester lisible au bout.

## Sens et repères
- `erzon` : Erzo dessiné regardant à GAUCHE. Son adversaire est à gauche : un coup reçu le pousse vers la DROITE.
- `tangon` : Tango dessiné regardant à DROITE. Son adversaire est à droite : un coup reçu le pousse vers la GAUCHE.
- `touche=(x, y)` sur toutes les poses qui reçoivent un coup ou une prise : le point exact où arrive le poing (creux du ventre, menton,
  joue, cou…). `frappe=(x, y)` sur les poses qui donnent un coup : le bout du poing, du pied, du genou, de la main qui saisit.
  Coordonnées de la grille finale (celle qu'affiche `lettres erzon nom`).
- Deux images d'une même action (`ventre1`, `ventre2`) gardent les mêmes proportions et s'enchaînent : la 2e est la suite du mouvement.

## Têtes et morceaux utiles (vraies images)
- Erzo, têtes : 15_23 (bouche ouverte, à qui on a fermé les yeux dans `ventre1`), 16_17 (œil plissé, grimace, 3/4), 16_18 (tête
  basculée en arrière), 0_25 à 0_27 (tête qui se renverse, yeux fermés), 16_11 (hurle, de face), 20_3 (hurle, de profil, couché),
  24_3/24_8/24_6 (furieux de face), 0_21/25_29/9_9 (furieux 3/4), 8_3, 11_7, 2_10 (yeux fermés), 7_10 (couché), 14_6, 19_x (dos).
- Erzo, corps : 9_9-9_13 (coup de pied), 9_18, 1_14 (directs), 25_24 (crochet avec smear), 8_0-8_4 (uppercut), 12_14, 7_18 (plongeon),
  5_1-5_4 (perd l'équilibre), 2_3 (à genoux, mains au sol), 14_19 (suspendu), 6_19 (ramassé), 17_6-17_13 (tourne sur lui-même).
- Tango (`tangoc`, coups ; `tango`, poses) : têtes tango 5_0 (yeux fermés), 10_6 (sonné, de profil, bouche ouverte), 12_4 (sourire
  carnassier), 10_0 (tête haute, méprisant), tangoc 8_19 (paniqué), 8_16 et 8_21 (projeté), 11_0 (lève la tête), 7_14 (de dos).
  Corps : tangoc 7_2 (direct), 8_8 (jambe levée), 10_5, 10_0, 8_0 (smear), tango 5_11 (flotte), 5_7, 10_2 (accroupi), 1_6 (main tendue).
  `python3 -I tools/atelier.py lettres tangoc 7_2` ; le catalogue `catalogue/tango.json` et `catalogue/erzo.json` décrit toutes les images.
