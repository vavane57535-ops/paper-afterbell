# Ses vidéos à lui (0603 et 0605) — ton, forme des dialogues, sous-titres, petites voix

Sources : `pack/references/videos/ref1_video_du_serveur_0603.mp4` (10,4 s, 311 images) et
`ref2_video_du_serveur_0605.mp4` (1:13,3, 2198 images), 1280×720, 30 i/s, son 44,1 kHz.
Toutes les mesures ont été faites **image par image** sur les images décodées (numéro d'image = 0 au début du fichier,
temps = image / 30). Les mesures en pixels sont données à 720p (taille du fichier) puis **×1,5 pour 1080p**.
Images d'appui : `analysis/stills/serveur/` (liste en fin de rapport). **Rendu de la recette comparé à ses images : image 22.**

> Ordre du rapport : la **section 2 (sous-titres)** est en premier parce que la scène d'essai l'attend.

---

## 2. Les SOUS-TITRES, mesurés au pixel

### 2.1 Ce qu'il fait (constats)

- **Format** : `Nom: texte` — le nom, deux-points collé, une espace, puis la réplique. **Nom et texte dans la même couleur**
  (pas de nom en gras ni d'une autre couleur). Casse « normale » (il tape en minuscules, majuscules seulement quand il crie :
  `ON PEUT PAS REGARDER UN BEST OF TRANQUILLE !`, `BORDEL SASAKI!!!`). Orthographe de SMS : **pas d'accents** la plupart du
  temps (`video`, `etait`, `tres`, `etre`, `decidement`, `bresilien`), `ta mis` pour « t'as mis », `T'aime` pour « t'aimes ».
- **Police** : c'est bien **Montserrat**, mais **en graisse Medium (500)**, pas ExtraBold. Preuves (image 16) :
  - épaisseur du fût du « D » / « E » ÷ hauteur des majuscules, mesurée au sous-pixel : **0,148 à 0,154** (Darky 0603, Darky 0605,
    Evan 0605, Luna). Montserrat : Regular 0,105 · **Medium 0,143** · SemiBold 0,186 · Bold 0,230 · ExtraBold 0,283.
  - longueur des lignes à hauteur de majuscule égale (9 lignes) : Medium **+2 %** en moyenne, SemiBold +4 %, Bold +5 %,
    **ExtraBold +7,5 %** (trop large). Les formes (a à deux étages, y droit, G, R, ?) sont exactement celles de Montserrat.
  - L'impression de « très gras » vient du **gros contour**, pas de la police.
- **Contour** : plein, **à l'extérieur** de la lettre (la lettre garde sa taille : vérifié par les largeurs), épaisseur
  **≈ 0,12 × hauteur des majuscules** (4 à 9 px à 720p). Bord net, juste 1-2 px d'anticrénelage. **Pas d'ombre portée,
  pas de lueur, pas de fond/boîte** (mesuré : aucune différence avec l'image sans sous-titre au-delà de 3 px du contour).
- **Apparition / disparition : SÈCHES**, d'une image à l'autre (0 → 100 % en 1 image, pas de fondu, pas de zoom « pop »,
  pas d'effet machine à écrire, pas de glissement). Le texte est **immobile** tant qu'il est affiché.
- **Enchaînement** : dans un échange, la réplique suivante **remplace** la précédente à l'image même (0 image de trou :
  Hanane→Hanane→Erzo→Evan, Luna→Raven→Luna, Ashura→Evan). Un trou n'existe que quand personne ne parle
  (0603 : 17 images entre la 2ᵉ et la 3ᵉ réplique de Darky).
- **1 ou 2 lignes, jamais 3.** Lignes **centrées entre elles** (alignement centré). Le retour à la ligne est automatique
  (boîte de texte de largeur fixe : la 1ʳᵉ ligne est décalée d'une demi-espace vers la gauche = espace de fin laissée par
  la coupure) sauf « Darky: bordel / qu'est ce qu'il se passe encore » (coupure tapée à la main). Lignes **non équilibrées**.
- **Taille variable d'un plan à l'autre** (il redimensionne la boîte à la main) : majuscules de **38 à 77 px à 720p**
  (5,3 % à 10,7 % de la hauteur). Deux familles :
  - **« en haut, moyen »** (0603 entier + plan de groupe 0605) : majuscules 38-40 px (≈ 5,4 %), contour 4-5 px ;
  - **« en bas, gros »** (gros plans 0605) : majuscules **58 px (8,1 %)**, contour 7 px ; jusqu'à 62-77 px pour Luna.
- **Interligne** (ligne de base → ligne de base) = **1,48 à 1,52 × hauteur des majuscules** partout (= 1,05 × taille de police).
- **Position** : là où ça **ne cache pas les visages**. Plans larges/de groupe (persos à droite) : bloc **en haut, à gauche
  du centre** (centre du bloc à x = 29-41 % de la largeur, y = 14-15 % de la hauteur). Gros plans à 2 (persos qui remplissent
  l'image) : bloc **en bas, centré** (x ≈ 52 %, centre du bloc à y = 85 % de la hauteur), par-dessus les jambes/le corps.
  Le bloc est **ancré par son centre vertical** : à 1 ligne il est au même centre qu'à 2 lignes (vérifié : Darky 0603
  1 ligne centre 104,5 px / 2 lignes 105,5 px ; 0605 bas 1 ligne 614 / 2 lignes 613,5).
- **Largeur** : ses lignes vont jusqu'à **93-98 % de la largeur** et touchent presque les bords (marges de 6 à 12 px à 720p :
  Darky 0603 « ON PEUT PAS REGARDER » commence à x = 6 ; « Luna: la video etait tres » va de 12 à 1270). En bas, les jambages
  (q, j) d'Ashura arrivent à ~10 px du bord. **À ne pas copier** : l'utilisateur veut des textes jamais rognés → on garde
  une marge.
- **Durée d'affichage** : 40 à 118 images (1,33 à 3,93 s), **médiane 77 images (2,6 s)**. Vitesse de lecture médiane
  **16,5 caractères/s** (texte sans le nom), de 10 à 31 car./s. Régression : **durée ≈ 0,82 s + 0,041 s × caractères**.
  C'est rapide : les répliques s'enchaînent sec.

### 2.2 Mesures par réplique (720p ; « maj. » = hauteur des majuscules, remplissage seul)

| Réplique (vidéo, images) | Place | Maj. | Contour | Interligne | Centre du bloc (x ; y) | Ligne la plus large (contour compris) |
|---|---|---|---|---|---|---|
| Darky « bordel… » (0603, 41-94) | haut | 38 | 4 (jaune) | 58 | 453 ; 105,5 | 829 px (65 %) |
| Darky « ON PEUT PAS… » (0603, 95-136) | haut | 38 | 4 | 57 | 453 ; 105 | 898 px (70 %) |
| Darky « Sasaki, règle… » (0603, 154-200) | haut | 38 | 4 | — | 453 ; 104,5 | 888 px (69 %) |
| Hanane « tout ça pour ça » (0605, 56-95) | haut | 39 | 5 | — | ~370 ; 100 | ~670 px (52 %) |
| Hanane « Les algeriens… » (0605, 96-150) | haut | 38 | 5 | 60 | ~370 ; 100,5 | ~730 px (57 %) |
| Erzo « c'est vrai que… » (0605, 151-227) | haut | 40 | 5 | 60 | 440 ; 101,5 | 774 px (60 %) |
| Evan « et comment ?… » (0605, 228-318) | haut | 40 | 5 | 60 | 519 ; 99,5 | 1018 px (80 %) |
| Erzo « je ne suis pas assez… » (0605, 411-473) | haut | 39 | 5 | — | 662 ; 130 | 1110 px (87 %) |
| Luna « la video etait tres… » (0605, 683-771) | bas | **77** | 9 | 114 | ~641 ; 580 | 1259 px (**98 %**) |
| Raven « mais pourquoi… » (0605, 772-860) | bas | 53 | 6 | 78 | ~636 ; 603 | 1259 px (98 %) |
| Luna « peut etre car… » (0605, 861-978) | bas | 62 | 7-8 | 92 | ~639 ; 580 | 1251 px (98 %) |
| Ashura « pourquoi ta mis… » (0605, 1092-1174) | bas | 58 | 7 | 86 | 667 ; 613,5 | 1197 px (93 %) |
| Evan « bah quoi Ashura?… » (0605, 1175-1257) | bas | 58 | 7 | 86 | 662 ; 613,5 | 1145 px (89 %) |
| Darky « mais d'ailleurs… » (0605, 1387-1473) | bas | 58 | 6-7 (jaune) | 86 | 662 ; 613,5 | 1076 px (84 %) |
| Darky « BORDEL SASAKI!!! » (0605, 1673-1719) | bas | 56 | 6 | — | 668 ; 614 | 1038 px (81 %) |

Hauteur des minuscules (x) = 0,74 × majuscules (Montserrat : 0,74). Ratios stables : contour/maj. = 0,105-0,13 ;
interligne/maj. = 1,47-1,52.

### 2.3 Couleurs exactes (cœur des traits, médiane de milliers de pixels, vidéo décodée)

| Perso | Remplissage mesuré | Contour mesuré | Table du doc 02 | Verdict |
|---|---|---|---|---|
| Evan | `#003fe8` | `#000000` | `#003ce4` / noir | ≈ ok (prendre `#003fe8`) |
| Erzo | `#fd1d00` | `#000000` | `#f01800` / noir | ≈ ok (prendre `#fd1d00`, rouge-orangé) |
| Ashura | `#f71f22` | `#000000` | `#f01818` / noir | ≈ ok (prendre `#f71f22`, rouge un peu rosé) |
| Hanane | `#00b400` | `#000000` | `#00a800` / noir | ≈ ok (prendre `#00b400`) |
| Luna | `#d7bce4` | `#80305c` | `#e2b6f0` / `#783054` | **à corriger** : `#d7bce4` / `#80305c` |
| Darky (0605) | `#ec1c1c` | `#fedb00` | `#e41818` / `#fcd800` | ≈ ok (prendre `#ec1c1c` / `#fedb00`) |
| Darky (0603) | `#ff0000` | `#f7c90f` | — | variante plus vive de la 1ʳᵉ vidéo |
| **Raven = Ink** | **`#e0dfdf`** (gris très clair) | **`#7c8a97`** (gris-bleu) | `#788490` / `#d8d8d8` | **INVERSÉ dans le doc 02** : le remplissage est clair, le contour est foncé |
| Carton de fin | `#fdfbfe` (blanc) | `#010003` (noir) | — | « merci d'avoir regardé! » |

Remarques : Erzo, Ashura et Darky sont trois rouges très proches ; ce qui distingue Darky, c'est son **contour jaune**.
Erzo (`#fd1d00`, plus orange) et Ashura (`#f71f22`, plus rose) ne se distinguent presque pas à l'œil : c'est comme ça chez lui.
Sasaki et Metallix ne parlent pas dans ses vidéos : couleurs à inventer, bien à part (le moteur propose Sasaki `#ffa400`/noir,
Metallix `#d4d8e0`/`#8a0012` : compatibles, rien à redire, à faire valider).

### 2.4 RECETTE CODABLE (1080p, PIL / Montserrat)

Pour toutes les graisses de Montserrat, **hauteur des majuscules = 0,700 × taille de police** → `taille = maj / 0,70`.
PIL : `draw.text(..., stroke_width=c, stroke_fill=contour)` dessine le contour **à l'extérieur** (comme lui) : contour visible = `c`.

| Préréglage | Quand | Maj. | **Taille de police** | **Contour** | Interligne (base→base) | **Centre vertical du bloc** | Largeur max d'une ligne |
|---|---|---|---|---|---|---|---|
| **`bas`** (par défaut) | gros plans de dialogue (persos qui remplissent l'image) | 87 px (8,1 %) | **124 px** | **10 px** | **129 px** | **y = 905** | **1728 px** (90 %, marges 96 px) |
| **`haut`** | plans larges / de groupe, ou quand le bas est occupé | 60 px (5,5 %) | **86 px** | **7 px** | **90 px** | **y = 150** | 1728 px |
| `cri` (option, **1 ligne seulement**) | une réplique courte criée, gros plan | 108 px (10 %) | 155 px | 13 px | — | y = 905 (ligne de base 960) | 1728 px |

```python
# lignes = 1 ou 2 (jamais 3) ; texte = f"{nom}: {replique}" ; même couleur pour le nom et le texte
P = {'bas': (124, 10, 129, 905), 'haut': (86, 7, 90, 150)}           # taille, contour, interligne, centre y (1080p)
MAXW = 1728                                                          # largeur max d'une ligne, contour compris (90 %)
size, c, pitch, yc = P[pos]
cap = 0.70 * size
n = len(lignes)
base0 = yc - (cap + (n - 1) * pitch) / 2 + cap                       # ancrage par le CENTRE du bloc, comme lui
for i, ln in enumerate(lignes):
    draw.text((960, base0 + i * pitch), ln, font=ImageFont.truetype(POLICE, size), anchor='ms',
              fill=remplissage, stroke_width=c, stroke_fill=contour)  # centré, pas d'ombre, pas de boîte
# apparition et disparition sèches (aucun fondu) ; durée ≈ 0,8 s + 0,041 s × nb de caractères (≥ 1,3 s)
```

- Contrôle `bas` à 2 lignes : lignes de base y = 884 et 1013 ; bas des jambages (q, j, p : 25 px sous la ligne de base à 124 px) + contour ≈ 1048 → **32 px de marge** (lui :
  ~10 px à 720p → on remonte de 15 px pour ne jamais rogner). Haut du bloc (contour) ≈ 787.
  À 1 ligne : ligne de base y = 948.
- Contrôle `haut` à 2 lignes : lignes de base y = 135 et 225 ; haut des majuscules + contour ≈ 68 px du bord.
- **Coupure** : si la ligne dépasse 1728 px (contour compris ; = zone de sécurité « titre » de 90 %), couper en 2 lignes
  (équilibrées : c'est plus propre que lui) ; si 2 lignes ne suffisent pas, **baisser la taille** par pas de 2 % (pas de
  3ᵉ ligne), jusqu'au préréglage `haut`. Exemple réel (image 22) : « Evan: bah quoi Ashura? T'aime pas les kiki bresilien? »
  ne tient pas en 2 lignes à 124 px → 119 px (lui : ~124 px équivalent, mais lignes à 93 % de la largeur).
- **Contour = 0,12 × maj.** si on change la taille ; interligne = 1,48 × maj. (= 1,04 × taille).
- **Centre horizontal** : x = 960 par défaut ; en plan large, on peut décaler le bloc vers la zone vide (lui : 29-41 % de la
  largeur), à condition que chaque ligne reste à ≥ 96 px des bords.
- **Police** :
  - **fidèle** : *Montserrat Medium (500)* — pas encore dans `assets/fonts/`. Même famille, même licence OFL (Google Fonts,
    ou paquet npm `@fontsource/montserrat`, fichier `montserrat-latin-500-normal.woff` converti en TTF avec fontTools ;
    une copie convertie existe dans le bloc-notes de la session : `/tmp/claude-0/-home-user-paper-afterbell/77a707ff-0026-5942-8511-fdaa1fc7cc44/scratchpad/fontdl/M500.ttf`,
    à copier dans `assets/fonts/Montserrat-Medium.ttf` + crédit).
  - **disponible tout de suite** : `Montserrat-SemiBold.ttf` est la plus proche (un peu plus grasse, +4 % de largeur).
  - **si on garde ExtraBold** (le moteur l'utilise aujourd'hui) : **mêmes tailles** (124 / 86 px, majuscules identiques),
    mêmes contours (10 / 7 px) ; le texte sera ~7,5 % plus large (il coupe plus tôt) et nettement plus gras que chez lui
    (fûts presque 2 × plus épais). Acceptable, mais ce n'est pas son look.
- **Écarts avec le moteur actuel** (`engine/ui.py`, `SUB_STYLE`/`SUB`) à corriger : police `mont` = ExtraBold (→ Medium ou
  SemiBold) ; `cap=0.052` = son style « haut/moyen » seulement (→ 0,081 pour les gros plans, c'est son style le plus fréquent
  dans 0605 et « en GROS ») ; contour fixe 7 px (→ 0,12 × maj., 10 px en `bas`) ; couleurs d'Ink inversées (→ `#e0dfdf` /
  `#7c8a97`) ; Luna → `#d7bce4` / `#80305c`. Interligne 1,48, pas d'ombre, apparition sèche : déjà bons.

---


## 1. Transcription complète (image par image)

Notation : `img` = numéro d'image (30 i/s, 0 = début du fichier). Les sous-titres sont recopiés **tels qu'affichés**
(fautes et absence d'accents comprises). « Pose » = ce que fait le perso pendant la réplique.

### 1.1 Vidéo 0603 (10,4 s) — un seul plan : salle de classe, Sasaki (centre) + Darky (droite)

| Temps (img) | À l'écran | Sous-titre / son | Pose |
|---|---|---|---|
| 0,00-0,07 (0-2) | neige de télé plein écran | silence | — |
| 0,10-0,33 (3-10) | zoom arrière ×2,4 → ×1 : la neige était l'écran de la télé du décor (image 03) | la musique démarre (~0,2 s) et ne s'arrête plus (forte, −16 dBFS) | — |
| 0,33-1,30 (10-38) | Sasaki de face, regard vers la droite ; Darky de trois-quarts, tourné vers la gauche | — | les deux en image fixe |
| **1,37-3,13 (41-94)** | idem | **`Darky: bordel` / `qu'est ce qu'il se passe encore`** — voix `darky_0603_1` à 1,40 s | Darky : 2 images intermédiaires (39-40) puis **se retourne, main levée** (image fixe) |
| **3,17-4,53 (95-136)** | idem | **`Darky: ON PEUT PAS REGARDER` / `UN BEST OF TRANQUILLE !`** — voix `darky_0603_2` à 3,14 s | 2 images intermédiaires (93-94) puis **les deux poings levés** (colère, majuscules) |
| 4,57 (137) | idem | le sous-titre disparaît | Darky revient en idle **à la même image** |
| **5,13-6,67 (154-200)** | idem | **`Darky: Sasaki, règle ce problème`** — voix `darky_0603_3` à 5,16 s | 1 image intermédiaire (153) puis **pointe Sasaki du doigt** (bras tendu au-dessus de sa tête) |
| 6,70 (201) | idem | fin | retour idle |
| 7,83-9,20 (235-276) | Sasaki **de dos**, il « fouille » | musique | Sasaki : nouvelle image fixe (dos) |
| 9,23-9,30 (277-279) | **Sasaki revient avec un BAZOOKA braqué sur la télé** ; Darky panique, bras en l'air (image 05) | — | 1-2 images de transition |
| 9,90-10,37 (297-310) | **tremblement** du calque des persos (±45 px, cycle de 5 images) | — | **fin brutale** à 10,37 s (pas de carton) |

### 1.2 Vidéo 0605 (73,3 s) — 8 plans + carton de fin

| Temps (img) | Plan / à l'écran | Sous-titre (tel qu'affiché) / son | Pose |
|---|---|---|---|
| 0,00-1,57 (0-47) | **plan large** de toute la bande dans la salle pastel : Darky, Sasaki, Luna (gauche), Ink **de dos** face à la télé (centre), Erzo, Hanane, Evan, Ashura (droite) | fond sonore faible (−42 dBFS) | tous fixes |
| 1,60 (48) | COUPE → **plan de groupe** Erzo, Hanane (derrière), Evan, Ashura ; télé à gauche | — | — |
| **1,87-3,17 (56-95)** | groupe | **`Hanane: tout ça pour ça`** — voix `hanane_1` 1,87 s | la tête de Hanane bouge (img 59) |
| **3,20-5,00 (96-150)** | groupe | **`Hanane: Les algeriens ont` / `decidement aucun talent`** — *pas de petite voix* | idem |
| **5,03-7,57 (151-227)** | groupe | **`Erzo: c'est vrai que la video` / `aurait pu etre mieux`** — voix `erzo_1` 5,08 s | Erzo **baisse la tête** (dépité) |
| **7,60-10,60 (228-318)** | groupe | **`Evan: et comment ? Monsieur je sais` / `tout faire.`** — voix `evan_1` 7,60 s | Evan **penché en avant, moqueur** dès l'img 228 ; retour idle à 319 |
| 10,73-11,40 (322-342) | groupe | *gag muet* | **Erzo part à gauche en marchant et sort du cadre** (image 08) |
| 11,43-13,67 (343-410) | COUPE **plan large** : Erzo est maintenant à côté d'Ink | silence numérique 13,4 s | Erzo se tourne vers Ink (13,07) |
| **13,70-15,80 (411-473)** | COUPE **très gros plan** Ink (de dos) + Erzo, poing vers la caméra | **`Erzo: je ne suis pas assez dans la video!`** — *pas de petite voix* ; un **son tenu montant** démarre à la coupe | Erzo en pose de coup de poing, plein cadre |
| 15,83-21,90 (474-657) | Ink + Erzo, sans sous-titre | silences numériques 16,4-17,9 s et 20,4-21,9 s ; « souffle » 17,8-19,5 s | Ink se retourne de profil (~18 s) |
| 21,93-22,60 (658-678) | Ink **s'illumine en cyan** (psychokinésie) ; **Luna entre en glissant** par la gauche (22,53) | **son du pouvoir d'Ink** (contient `ink_1`) | (image 09) |
| 22,63-22,77 (679-683) | COUPE + mini-zoom de 4 images → **plan à trois** Ink + Luna + Erzo | voix `luna_2` 22,71 s | — |
| **22,77-25,70 (683-771)** | trio | **`Luna: la video etait tres` / `bien je trouve`** | Luna **de face, yeux fermés, bras croisés** |
| **25,73-28,67 (772-860)** | trio | **`Raven: mais pourquoi` / `je suis Metal Sonic dans la video ?`** — voix `raven_1` 25,77 s | Ink **regarde sa main** |
| **28,70-32,60 (861-978)** | trio | **`Luna: peut etre car` / `tu avais un skin Metal Sonic?`** — voix `luna_1` 28,70 s | Luna **de trois-quarts, yeux ouverts** |
| 32,63-35,27 (979-1058) | trio | — puis **SON SATURÉ** à 35,0 s (−2 dBFS, ~0,3 s) | à 34,80 (img 1044) **Ink se tourne face caméra** (gag « regard caméra + son saturé ») |
| 35,30 (1059) | COUPE **très gros plan** Evan (profil) + Ashura (3/4), têtes coupées en haut | — | — |
| **36,40-39,13 (1092-1174)** | Evan + Ashura | **`Ashura: pourquoi ta mis dans` / `l'intro que j'aimais les latino?`** — voix `ashura_1` 36,40 s | Ashura change de pose : 1 sprite intermédiaire flou + petit « saut » de 2 images |
| **39,17-41,90 (1175-1257)** | Evan + Ashura | **`Evan: bah quoi Ashura?` / `T'aime pas les kiki bresilien?`** — voix `evan_2` 39,16 s | Evan **bras croisés** (3 images d'animation 1175-1178) |
| 41,93-43,50 (1258-1305) | Evan + Ashura | — | Ashura **bras croisés, yeux fermés** (vexé) |
| 43,53 (1306) | COUPE **Darky + Sasaki** (télé en haut à droite) | — | — |
| 43,90-44,23 | idem | grondement 44,0 s ; **secousse** de l'image | — |
| 44,39-44,57 | **Evan traverse l'écran en trombe** de droite à gauche (1335-1337, flou de mouvement) | son `darky_4` 44,39 s | après son passage, Darky et Sasaki sont **retournés** |
| **46,23-49,10 (1387-1473)** | Darky + Sasaki | **`Darky: mais d'ailleurs` / `comment on est arrivé ici?`** — voix `darky_1` 46,27 s | nouvelle pose de Darky |
| 49,13-53,40 | idem | silence (fond −36 dBFS) | poses fixes ; Sasaki change de pose (50,13 / 51,53) |
| 53,43-57,30 | idem | **musique forte** (−19 dBFS) jusqu'à la fin du carton | **Sasaki tourne sur lui-même** (cycle de 2 images : face / dos) |
| **55,77-57,30 (1673-1719)** | idem | **`Darky: BORDEL SASAKI!!!`** — *pas de petite voix trouvée* (musique forte) | Darky **lève les deux bras** (5 images d'animation) ; Sasaki continue de tourner |
| 57,33-72,67 (1720-2180) | **carton de fin** (fond animé « vagues de particules » bleu/vert) | `merci d'avoir regardé!` (57,33) → `et des gros merci à` / `Alfa pour la miniature!` (61,20) → `ne soyez pas triste` / `si vous n'etes pas` / `dans le best of` (64,83) → `J'en ferais d'autre!` (67,43) → `je vous aime!` (69,83) | petit Sonic (Evan) en bas au centre à partir de 61,2 s ; il pointe du doigt vers 72 s |
| 72,70-73,23 (2181-2197) | **extinction de télé** : traînées VHS → rectangle blanc flou → ligne blanche sur noir (image 18) | silence 72,0-72,9 puis petit son | fin |

---

## 3. Les PETITES VOIX (`pack/references/son/petites_voix/`)

Méthode : corrélation croisée normalisée de chaque fichier avec la bande son extraite (ffmpeg, mono 48 kHz) des deux
vidéos ; le pic donne la position exacte du clip (r = 1 : identique). « Attaque » = silence de tête dans le fichier.
« Décalage » = (début du son) − (1ʳᵉ image du sous-titre), en images.

| Fichier | Trouvé à (r) | Sous-titre à l'écran | Perso | Certitude | Décalage |
|---|---|---|---|---|---|
| `hanane_1` | 0605 **1,850 s** (0,97) | `Hanane: tout ça pour ça` (img 56) | Hanane | sûr | 0,0 |
| `erzo_1` | 0605 **5,070 s** (0,99) | `Erzo: c'est vrai que…` (img 151) | Erzo | sûr | +1,3 |
| `evan_1` | 0605 **7,600 s** (0,96) | `Evan: et comment ?…` (img 228) | Evan | sûr | +0,1 |
| **`ink_1`** | 0605 **22,170 s** (1,00) — *pas 21,96 s* | **aucun** (Erzo a disparu à 15,8 s, Luna apparaît à 22,77 s) | **Ink, mais c'est le BRUITAGE DE SON POUVOIR, pas une voix** : tons purs en marches (spectre harmonique stable), il commence à 21,93 s (img 658) exactement quand Ink s'illumine en cyan ; `ink_1` en est la 2ᵉ moitié, coupée net à la coupe (img 679) | sûr (moment + perso) | — |
| **`luna_2`** | 0605 **22,710 s** (0,97) | `Luna: la video etait tres bien je trouve` apparaît 1,6 image après ; Luna vient d'entrer dans le cadre | **Luna** (1ʳᵉ réplique) | **sûr** | −1,6 |
| `raven_1` | 0605 **25,770 s** (0,92) | `Raven: mais pourquoi…` (img 772) | Ink (Raven) | sûr | +1,2 |
| `luna_1` | 0605 **28,670 s** (0,73) | `Luna: peut etre car…` (img 861) | Luna (2ᵉ réplique) | sûr | −0,1 |
| `ashura_1` | 0605 **36,400 s** (0,99) | `Ashura: pourquoi ta mis…` (img 1092) | Ashura | sûr | +1,2 |
| `evan_2` | 0605 **39,150 s** (0,92) | `Evan: bah quoi Ashura?…` (img 1175) | Evan | sûr | −0,1 |
| **`darky_4`** | 0605 **44,360 s** (0,87) | **aucun** ; le son part 3 images avant qu'**Evan traverse l'écran en trombe** (44,50-44,57) et dure tout le passage | **le plus probable : Evan (son/cri de son passage éclair)** ; possible : réaction de Darky. Il ne ressemble à aucune autre voix de Darky (corrélation < 0,3 avec `darky_1` et `darky_0603_*`) | **moyenne** → ne pas s'en servir comme petite voix de Darky | — |
| `darky_1` | 0605 **46,250 s** (0,95) ; = 0603 1,38 s (0,78) | `Darky: mais d'ailleurs…` (img 1387) | Darky | sûr ; **même son que `darky_0603_1`** (r = 0,96 entre les deux fichiers) | +1,1 |
| `darky_0603_1` | 0603 **1,280 s** (0,78) | `Darky: bordel…` (img 41) | Darky | sûr | +0,9 |
| `darky_0603_2` | 0603 **3,130 s** (0,87) | `Darky: ON PEUT PAS…` (img 95) | Darky | sûr | −0,8 |
| `darky_0603_3` | 0603 **5,030 s** (0,68) | `Darky: Sasaki, règle…` (img 154) | Darky | sûr | +0,8 |

Ce qu'il faut en retenir :
- **La voix part à l'image même où le sous-titre apparaît** : décalage de −1,6 à +1,3 image, moyenne +0,3 (12 mesures) =
  aucun décalage voulu (il pose le son au même endroit que le texte dans sa timeline). **Recette : lancer la petite voix
  à l'image d'apparition du sous-titre, en sautant le silence de tête du fichier** (4 à 130 ms selon le fichier ; c'est
  déjà ce que fait `engine/moves.py`).
- **Une voix courte (0,22 à 0,69 s) au début de la réplique, pas pendant toute la réplique.** Même son réutilisé d'une
  vidéo à l'autre pour Darky ; Evan et Luna ont deux sons différents.
- **Répliques SANS petite voix** : Hanane 2ᵉ réplique (3,20 s), Erzo « je ne suis pas assez dans la video! » (13,70 s :
  un son tenu montant à la place), Darky « BORDEL SASAKI!!! » (55,77 s : musique forte, rien trouvé). Donc il en oublie ;
  le remake peut en mettre partout (c'est ce que l'utilisateur demande).
- **Niveau** : dans 0605 la voix passe **10 à 15 dB au-dessus du fond** (voix −20 à −33 dBFS RMS, fond −35 à −45) ;
  dans 0603 elle est noyée au niveau de la musique (−16 dBFS). Pour le remake : voix nettement au-dessus de la musique.
- Correction du doc 02 : `ink_1` n'est pas une voix (bruitage de pouvoir, 22,17 s) ; `luna_2` = Luna à 22,71 s (sûr) ;
  `darky_4` = moment du passage d'Evan (44,36 s), sans doute pas Darky.

---

## 4. La mise en image

### 4.1 Taille des persos, nombre par plan

Taille d'un pixel de sprite mesurée par autocorrélation (même valeur en x et en y), en px de l'image 720p (×1,5 pour 1080p) :

| Plan | Persos | Pixel de sprite (720p → 1080p) | Taille à l'écran |
|---|---|---|---|
| 0603 classe | Sasaki + Darky | Darky **14** → 21 ; Sasaki **17** → 25 (échelles différentes !) | coupés par le bas : Sasaki visible sur ~58 % de la hauteur (sa tête à 42 %), Darky ~80 % |
| 0605 plan large | les 8 | **7** → 10,5 | Evan ~32 % de la hauteur, Darky ~44 % |
| 0605 groupe | 4 (Erzo, Hanane, Evan, Ashura) | **12** → 18 | 55-65 % (pieds visibles) |
| 0605 Ink + Erzo | 2 | **20** → 30 | Erzo ~95 %, Ink coupé |
| 0605 trio | Ink + Luna + Erzo | **16** → 24 | 80-100 % |
| 0605 Evan + Ashura | 2 | **22** → 33 | > 100 % (têtes coupées en haut, jambes en bas) |
| 0605 Darky + Sasaki | 2 | **13-14** → 20 | Darky ~90 %, Sasaki ~60 % |
| carton de fin | petit Sonic | ~7 → 10 | ~33 % |

- **2 à 4 persos par plan de dialogue**, serrés, qui se touchent presque ; jamais un perso seul, jamais de
  champ/contrechamp : celui qui parle est **dans le même plan** que ceux qui écoutent.
- **Pixels nets** (agrandissement au plus proche voisin), sur un **décor dessiné HD** (trait fin, pas pixelisé) : le
  mélange « gros pixels sur dessin net » est sa signature.
- **Caméra fixe** dans chaque plan. Les seuls mouvements : zoom arrière d'ouverture (0603), mini-zoom de 4 images
  (0605, 22,63 s), secousses (0603 fin ; 0605 43,9-44,2 s). Plans longs : 0605 = 8 plans en 57 s (~7 s en moyenne).

### 4.2 Décors

- **0603 — salle de classe** (image 01) : murs de briques blanches peintes, texture de papier froissé, télé cathodique
  à gauche (neige), extincteur sous cadre, panneau « THIS MEAN CALL ALICE, LOL → », alarme ronde rouge « PRESS HERE »,
  panneau « EMERGENCY… » ; à droite un **pan de mur noir** avec la note « I Hate Myself », un lapin vert, une lune
  jaune, une plante. Couleurs dominantes : gris clair `#d6d5d8` (38 %), noir `#1f181d` (22 %), mauve gris `#6a5b64`,
  rouge `#b8280b` (Darky), orange `#edb126` (Sasaki).
- **0605 — chambre/salle « kawaii » pastel** (image 06) : dessin au trait noir fin, couleurs désaturées ; meubles à
  tiroirs vieux rose avec étoiles, planètes et étoiles suspendues au plafond, tableau en liège vert-gris avec post-it,
  plantes, livres, **télé cathodique au centre** (neige). Couleurs : blanc rosé `#ebe7e9` (45 %), vieux rose `#cbc1c3`
  (17 %), gris `#9fa1a1`, encre `#282724`. En gros plan, le décor sort du cadre : fond uni blanc rosé (~`#e4e0e5`).
- Dans les deux : **des télés qui grésillent** (motif récurrent ; leur neige est renouvelée 2 images sur 3 = 20 i/s).

### 4.3 Changements de pose quand un perso parle

- **Le perso qui parle change de pose à l'image où son sous-titre apparaît** (parfois 1-2 images intermédiaires juste
  avant), **garde cette pose en image fixe** pendant toute la réplique, et **revient en idle à l'image où le sous-titre
  disparaît** (Darky 0603 img 137 et 201, Evan 0605 img 319). Ceux qui écoutent ne bougent pas.
- La pose dit l'émotion : main levée (râle), **poings levés** (cri en majuscules), **doigt pointé** (ordre), tête baissée
  (déçu), penché en avant (moqueur), **bras croisés** (sûr de lui / vexé), yeux fermés (sereine), regarde sa main (perplexe),
  **face caméra** (gag).
- Les animations sont très courtes (1 à 5 images) : pas de boucle, pas d'effet GIF. Seule exception : Sasaki qui tourne
  sur lui-même (cycle de 2 images) — c'est un gag.

### 4.4 Transitions

- **Neige de télé (ouverture 0603)** : 3 images de neige plein écran (bruit coloré violacé, moyenne RVB ≈ 67/57/78,
  traînées horizontales, renouvelé 2 images sur 3), puis **zoom arrière de 8 images** (×2,4 → ×1, freinage en fin de
  course) qui révèle que c'était l'écran de la télé du décor (images 03 et 19). Silence pendant la neige, la musique part
  à ~0,2 s. C'est la seule transition « neige » de ses deux vidéos.
- Partout ailleurs : **coupes franches** (0 image), y compris en pleine réplique enchaînée ; une seule coupe + mini-zoom
  de 4 images (0605, 22,63 s).
- **Fin 0603** : coupure brutale pendant la secousse. **Fin 0605** : extinction de télé cathodique en 0,53 s
  (traînées VHS 72,70 s → rectangle blanc flou 72,93 s → ligne blanche horizontale sur noir 73,23 s) (image 18).

### 4.5 Carton de fin (0605, 57,33-73,27 s ; image 17)

- Fond animé « vagues de particules » : bleu nuit `#132285` / bleu-gris `#1a3245` en haut, vert `#488b4d`→`#b5f77b`
  en bas à gauche, points blancs `#d7efe4` en vagues.
- Texte **blanc `#fdfbfe`, contour noir**, même police (Montserrat Medium), **majuscules ~72 px à 720p (10 % ; ≈108 px
  à 1080p), contour 9 px (≈13 px à 1080p)**, centré, 1 à **3** lignes, au milieu de l'écran (centre du bloc ~ 49 % de la
  hauteur). Apparitions sèches.
- 5 cartons de 2,4 à 3,9 s : `merci d'avoir regardé!` · `et des gros merci à / Alfa pour la miniature!` ·
  `ne soyez pas triste / si vous n'etes pas / dans le best of` · `J'en ferais d'autre!` · `je vous aime!`.
- **Petit Sonic (= Evan)** en bas au centre (~33 % de la hauteur) à partir du 2ᵉ carton ; il pointe du doigt vers 72 s.
- Musique forte du début à la fin du carton, puis l'extinction de télé.

---

## 5. Le ton

- **Niveau de langage** : oral, familier, entre potes, orthographe de SMS (pas d'accents sauf exceptions, `ta mis`,
  `T'aime`, `peut etre car`), minuscule en début de phrase, **MAJUSCULES quand on crie**, `!!!`. Un gros mot léger
  (`bordel`), une allusion grivoise (`kiki bresilien`), une vanne sur une origine (`Les algeriens ont decidement aucun
  talent`, private joke entre membres — **à ne pas reproduire ni imiter** dans le film).
- **Longueur** : 15 à 53 caractères de texte (médiane **41**, 8 mots), 1 à 2 lignes, **2,6 s** d'affichage en médiane.
  Une idée par réplique. Échanges de 2-3 répliques par plan, enchaînés **sans trou**.
- **Construction d'une scène** : constat râleur → réplique en retour (vanne/clash) → **gag visuel muet** (Erzo qui sort
  du cadre pour revenir en très gros plan, Ink face caméra + son saturé, Evan qui passe en trombe, Sasaki et son bazooka,
  Sasaki qui tourne) → **chute = Darky qui explose** (bras levés, majuscules).
- **Types de vannes** :
  1. **Méta sur la vidéo elle-même** (le plus fréquent) : le best of, l'intro, « la video aurait pu etre mieux »,
     « je ne suis pas assez dans la video! », le skin Metal Sonic, « comment on est arrivé ici? » (saut de décor).
  2. **Clash entre potes** : Evan sarcastique (« Monsieur je sais tout faire », « T'aime pas les kiki bresilien? »),
     Hanane blasée (« tout ça pour ça »).
  3. **Absurde muet** : Sasaki qui « règle le problème » au bazooka, qui tourne sur lui-même.
  4. **Effets de mèmes** : regard caméra + son saturé, passage éclair, secousse d'écran.
- **Running gags** (complète le doc 02) :
  - **Darky contre la télé / le best of et contre Sasaki** : `bordel qu'est ce qu'il se passe encore` →
    `ON PEUT PAS REGARDER UN BEST OF TRANQUILLE !` → `Sasaki, règle ce problème` ; puis `mais d'ailleurs comment on est
    arrivé ici?` → `BORDEL SASAKI!!!`. Darky râle et donne des ordres ; **Sasaki ne parle jamais** et répond par une
    action absurde.
  - **Erzo qui veut être plus dans la vidéo** (`c'est vrai que la video aurait pu etre mieux`, `je ne suis pas assez
    dans la video!`) et qui s'avance vers la caméra.
  - **Evan moqueur** ; **Evan = la vitesse** (il traverse l'écran en un éclair).
  - **Ashura et « les latino »** / Evan : `T'aime pas les kiki bresilien?` (Ashura finit bras croisés, vexé).
  - **Luna gentille** (`la video etait tres bien je trouve`) qui pique gentiment Raven (`peut etre car tu avais un skin
    Metal Sonic?`).
  - **Raven/Ink et son skin Metal Sonic** ; son pouvoir (lueur cyan) ; le regard caméra + son saturé.
  - **Hanane blasée** (`tout ça pour ça`).
  - **Les télés qui grésillent** partout.
  - **Fin affectueuse** : `merci d'avoir regardé!`, remerciements, `ne soyez pas triste si vous n'etes pas dans le best
    of`, `J'en ferais d'autre!`, `je vous aime!`.
- Pour le remake : garder des répliques **courtes (≤ 50 caractères)**, une idée chacune, des réponses du tac au tac, le
  méta (« le film », « le best of », « le serveur »), Darky/Sasaki comme duo comique, et finir les scènes calmes par un gag
  visuel. L'orthographe SMS est sa signature ; si on écrit avec les accents pour la lisibilité, garder la ponctuation et
  les majuscules de cri.

---

## Images (`analysis/stills/serveur/`)

| Fichier | Contenu |
|---|---|
| `01_0603_planche_contact.jpg` | 0603 entière, une image toutes les 8 |
| `02_0605_planche_contact.jpg` | 0605 entière, une image par seconde |
| `03_0603_zoom_arriere_tele.jpg` | ouverture : neige → zoom arrière |
| `04_0603_darky_changements_de_pose.jpg` | Darky change de pose à chaque réplique |
| `05_0603_fin_sasaki_bazooka.jpg` | Sasaki, le bazooka, la secousse, la fin brutale |
| `06_0605_plan_large_decor.jpg` | le décor pastel et toute la bande |
| `07_0605_groupe_repliques.jpg` | plan de groupe, sous-titres en haut, une pose par réplique |
| `08_0605_erzo_sort_du_cadre.jpg` | gag muet d'Erzo puis très gros plan |
| `09_0605_ink_pouvoir_luna_arrive.jpg` | lueur d'Ink, arrivée de Luna |
| `10_0605_ink_luna_erzo_poses.jpg` | trio, sous-titres en bas, poses de Luna et d'Ink |
| `11_0605_evan_ashura_poses.jpg` | Evan et Ashura en très gros plan |
| `12_0605_secousse_evan_eclair.jpg` | secousse et passage éclair d'Evan |
| `13_0605_bordel_sasaki.jpg` | la chute : Sasaki tourne, Darky explose |
| `14_sous_titres_mesures.jpg` | mesures au pixel (majuscules, contour, interligne) |
| `15_sous_titres_couleurs.jpg` | couleurs mesurées (attention : la ligne Raven montre le doc 02 inversé) |
| `16_comparaison_police.jpg` | **Montserrat Medium / SemiBold / ExtraBold contre l'original** (Medium = identique) |
| `17_carton_fin.jpg` | les 5 cartons de fin |
| `18_fin_extinction_crt.jpg` | extinction de télé |
| `19_neige_tele_texture.jpg` | texture de la neige |
| `20_petites_voix_spectrogrammes.jpg` | spectrogrammes des petites voix |
| `21_chronologie_0603_0605.jpg` | chronologie plans / sous-titres / voix / sons |
| `22_recette_sous_titres_1080p.jpg` | **la recette de la section 2 rendue en 1080p à côté de ses images** |
