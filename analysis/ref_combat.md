# Combat de sprites : recettes chiffrées (SvK, TikTok) et pourquoi combat_v5 paraît plat

Sources analysées image par image :
- `pack/references/videos/ref4_sprite_battle_SvK.mp4` (« SvK », 1280×720, 30 i/s, 1:50 ; le combat proprement dit va de 49,6 s à 91 s, images 1490 à 2730).
- `pack/references/videos/ref5_combat_tiktok_vs_mighty.mp4` (« TikTok », 1024×576, 30 i/s, 26 s ; combat de 0 à 19,7 s, puis blanc final et changement de décor).
- `pack/anciennes_versions/combats_sonic_knuckles/combat_v5_le_vrai_combat.mp4` (« v5 », 1280×720, 39,7 s) + son code `code_reconstitue/fight5/kit5.py` et `film5.py`.

Ce document complète `pack/docs/04_analyse_videos_reference.md` (§3 et §4) : on descend au niveau de l'image pour donner au moteur des valeurs. **Les images de `analysis/stills/combat/` sont des repères d'analyse : on n'en copie rien dans le film.**

## 0. Méthode et conventions

- Numéros d'image = numéros absolus dans le fichier (image 0 = 0,000 s), à 30 i/s. Un « coup à 6 images » dure 0,2 s.
- **H** = hauteur à l'écran du perso debout (pieds → haut de la tête). Les distances d'effets sont données en H, ce qui reste juste quel que soit le zoom.
- **px@1080** = pixels ramenés à une image de 1080 de haut (SvK et v5 ×1,5 ; TikTok ×1,875).
- Mouvement de caméra mesuré par appariement de points (ORB + RANSAC, similitude : translation, zoom, rotation) entre images successives, sur tout le fond. Fiable quand le fond est net ; faux pendant les flashs, les flous et les coupes (ces images ont été vérifiées à l'œil). Couleurs : k-moyennes sur des zones choisies.
- **Le TikTok est un 24 i/s converti en 30 i/s** : une image sur cinq est doublée (5, 10, 15, 20…). Une « image » d'effet du TikTok dure donc 1 à 2 images à 30 i/s. SvK et v5 sont de vrais 30 i/s (SvK fige parfois des images exprès).
- Vocabulaire : *étoile* = éclat d'impact local dessiné au point de contact ; *nuage* = tache blanche/crème qui recouvre la victime ; *arrêt* = arrêt sur image (hitstop) ; *TGP* = très gros plan.

---

## 1. Rafales image par image

Dix échanges décortiqués (6 du TikTok, 4 de SvK). Les planches correspondantes sont dans `analysis/stills/combat/` (nom entre crochets).

### 1.1 TikTok, échange 1 : 2 coups puis le contre (images 0 à 15) [`tt_01_echange1_combo_f000-015.jpg`]

| Image | Ce qui se passe |
|---|---|
| 0 | Sonic accroupi, pied lancé : arc fin rose/rouge sous le pied (~1 H de long), bouffée de poussière grise au sol. Mighty en garde. |
| 1 | Même pose, le pied avance ; l'arc pâlit. |
| 2-3 | Sonic glisse sur la cible : traînée horizontale blanche à bord rouge (~1,5 H) qui la traverse. (3 = doublée.) |
| 4-5 | Coup de poing : **le gant entre dans le corps** de Mighty (recouvrement ~0,1 H). Petites étincelles blanches au contact. |
| 6 | Mighty change de pose (touché) ; le poing de Sonic reste en place. |
| 7 | Contre de Mighty (il se met en boule) : **croissant cyan épais** (~1 H) + étoile orange à 6 branches. |
| 8 | Nuage blanc/crème (~1,2 H) sur le contact ; la caméra saute de ~25 px vers le haut (début de secousse). |
| 9-10 | Éclats rouges plats + 4-5 traits jaunes/orange qui partent **vers la gauche, dans le sens du contre**. La victime (Sonic) est une silhouette rouge pleine. (10 = doublée.) |
| 11 | Silhouette rouge, déjà décollée. |
| 12 | Sonic en **violet** (silhouette assombrie), projeté en arrière-haut ; la caméra dézoome de 3 %. |
| 13-15 | Couleurs normales, Sonic retombe en reculant ; poussière grise aux pieds de Mighty. |

Bilan : 3 contacts en 8 images (images 2, 4, 7), aucun plan coupé, la caméra ne fait que secouer et dézoomer de ~5 % en 4 images.

### 1.2 TikTok, échange 2 : dash-poing, le coup « moyen-lourd » type (images 28 à 39) [`tt_02_echange2_dash_poing_f028-039.jpg`]

| Image | Ce qui se passe |
|---|---|
| 26-28 | **Anticipation** : Sonic tassé au ras du sol (3 images). |
| 29-30 | **Contact** : Sonic en extension, poing dans Mighty. Étoile blanche à bord orange (~1 H) centrée sur le contact. **Mighty devient une silhouette rouge pleine** (#d40e22). Le gant de Sonic reste visible par-dessus. (30 = doublée.) |
| 31 | Nuage crème (~1,2 H) **devant** la cible. Secousse : −16 px (576p) ≈ −30 px@1080. |
| 32 | La silhouette rouge se disloque en éclats rouges ; 4-5 traits jaunes/orange partent vers la droite-haut (sens du coup, ±25°) ; bulles blanches rondes. Secousse +9. |
| 33-35 | Cible en **rouge sombre** (comme une ombre à 50 %) qui glisse vers la droite ; **Sonic figé dans sa pose** ; les traits s'éloignent et s'amincissent. (35 = doublée.) |
| 36 | Couleurs normales ; la cible a déjà glissé de ~1 H. |
| 37-39 | Traînée de poussière grise au sol entre les deux (~1,5 H) ; Sonic replie le bras et se relève ; la caméra suit la cible vers la droite. |

Bilan : **arrêt de 7 images** (29-35) pendant lequel la victime passe par 3 teintes ; recul ~1,5 H en 10 images, en décélérant.

### 1.3 TikTok, échange 3 : le contre au ventre (images 55 à 66) [`tt_03_echange3_contre_f055-066.jpg`]

| Image | Ce qui se passe |
|---|---|
| 55 | Corps à corps, Mighty arme son poing. |
| 56 | Contact : poing de Mighty dans le ventre de Sonic. |
| 57 | **Étoile à 4 grandes branches** (la plus longue vers le haut-gauche), cœur blanc, liseré orange, ~1,3 H. Sonic en silhouette rouge dessous. |
| 58 | Nuage blanc (1 image) qui couvre Sonic ; secousse −17 px (576p). |
| 59-60 | Sonic rouge plein qui « éclate » en morceaux + bulles blanches et grains orange. (60 = doublée.) |
| 61 | Sonic **violet** (#6d426d) projeté vers la gauche, flou de bougé ; secousse +13. |
| 62 | Violet plus clair, plus loin ; les bulles s'écartent. |
| 63-66 | Couleurs normales, Sonic recule sur ses pieds ; **Mighty garde le bras tendu** ; les dernières bulles flottent 3-4 images. |

Bilan : arrêt 4-5 images (56-60), recul ~1 H en 5 images, frappeur figé ~8 images après le contact.

### 1.4 TikTok, échange 4 : corps à corps puis balayage (images 84 à 106) [`tt_04_echange4_balayage_f084-106.jpg`]

- 84-90 : corps à corps rapproché ; coup de pied de Sonic (arc cyan, image 86), arc blanc à bord rouge (88).
- 92-93 : Sonic saute (arc bleu au-dessus de lui).
- 94-95 : **balayage de Mighty** : étoile orange sur Sonic (à gauche), Sonic en silhouette rouge, traînée cyan sous le pied de Mighty.
- 96 : nuage blanc ; 97 : éclats rouges + traits jaunes vers le bas-gauche ; 98 : Sonic violet qui part en arrière.
- 99-103 : Sonic glisse **accroupi** vers la gauche (~1 H) en laissant une traînée de poussière grise.
- 104-106 : Sonic se relève. **Mighty tient la pose du balayage pendant 12 images** (98 à 109).

### 1.5 TikTok, rafale de 5 coups (images 246 à 285) [`tt_05_rafale_f246-285.jpg`]

Coups aux images **248, 256, 262, 268, 279** (écarts 8, 6, 6, 11 images ≈ **4,5 coups/s**). Chaque coup suit le même cycle court :

- 248 : étoile orange + cible rouge → 249-250 : cible blanche (nuage) → 251 : rouge → 252 : sombre → 253 : normal.
- 256 : étoile → 257 : blanc → 258 : rouge → 259-260 : sombre → 261 : normal.
- 262-263 : traînée blanche (coup filé) ; 264-267 : anneau cyan (garde) ; 268 : dash + étoile ; 269-270 : nuage ; 271 : rouge ; 272 : sombre.
- 279-280 : coup de pied, étoile ; 281 : nuage ; 282-283 : éclats + traits ; 284-285 : la cible part, étirée en traînée rouge horizontale.

Pas de coupe, plan moyen constant (persos ~43 % de l'image), secousses de ±15 à ±25 px@1080 à chaque coup.

### 1.6 TikTok, image d'impact noire puis écrasement au sol (images 441 à 458) [`tt_08_impact_noir_ecrasement_f441-458.jpg`]

| Image | Ce qui se passe |
|---|---|
| 441-442 | Sonic plonge en l'air sur Mighty. |
| 443 | Contact : petite étoile orange. |
| 444-445 | **Éclat NOIR** dentelé (~1 H, #2c2022) qui masque le contact, 2 images. La caméra zoome +5 % puis +7 %. |
| 446 | **Éclat BLANC** de même forme, 1 image. |
| 447-450 | Les deux persos enchevêtrés, anneaux d'étincelles orange autour ; le zoom continue (**+23 % en 5 images**). |
| 451 | Mighty écrasé au sol : traînée rouge verticale (frottis) ; la caméra descend avec lui. |
| 452-455 | **Mur de poussière grise** qui se lève derrière (~0,6 H de haut, ~2 H de large) ; la caméra dézoome (−40 % en 12 images). |
| 456-458 | La poussière s'étale puis se dissipe ; Sonic rebondit en l'air. |

### 1.7 SvK : UN coup de poing montré en trois plans (images 1980 à 2015) [`svk_01_coup_de_poing_trois_plans_f1980-2015.jpg`]

| Image | Ce qui se passe |
|---|---|
| 1980-1987 | Plan moyen (persos ~32 %), **pause de 8 images** : les deux en garde, immobiles. |
| 1988 | Départ : les deux persos flous (flou de bougé horizontal). |
| 1989 | **Image blanche** (1 image). |
| 1990 | Coupe en **plan serré (×2)**, encore flou ; le poing arrive. |
| 1991-1992 | Étoile blanche/jaune à fins rayons au contact, poussière crème aux pieds des deux ; Knuckles **assombri** (teinte rouge sombre). Secousse ±45 px (720p) ≈ ±67 px@1080, verticale. |
| 1993-1999 | **Tenue 7 images** : poses figées, la secousse s'éteint (±27, ±22, ±6, ±7, ±1 px@720), la caméra **pousse lentement** (+0,3 à +0,5 % par image), la poussière continue de s'animer. |
| 2000 | **Image blanche.** |
| 2001 | Coupe en **très gros plan** (×2 encore), flou directionnel. |
| 2002-2003 | Étoile + traits jaunes ; secousse ±47 px@720 (≈ ±70@1080). |
| 2004-2010 | Tenue 7 images en TGP : le gant tendu traverse l'image, la caméra glisse lentement (≈ 1 % de largeur/image). |
| 2011 | Retour plan moyen : le coup suivant est déjà lancé (traînée rose). |
| 2012 | Image blanche ; 2013-2015 : coup suivant, flou + étoile orange. |

Bilan : le même coup dure 0,8 s à l'écran, avec **4 coupes et 3 images blanches**, sans jamais d'image morte : chaque tenue a une caméra qui bouge et de la poussière qui vit.

### 1.8 SvK : spin dash contre la garde, garde brisée, projection (images 1800 à 1938) [`svk_02_spin_dash_contre_garde_f1800-1870.jpg`, `svk_03_garde_brisee_projection_suivie_f1872-1938.jpg`]

- 1800-1830 (1 s) : **plan très large** (persos ~17 %) : Sonic en boule qui tourne sur place, bouffées de poussière derrière lui ; Knuckles attend en garde. Caméra fixe.
- 1832-1834 : la boule fonce ; la caméra pousse ×1,96 en 6 images ; à 1834 la boule n'est plus qu'un disque bleu flou étiré (~35 % de la largeur).
- 1835 : image blanche.
- 1836-1866 (1 s) : coupe en **plan serré (×2)** : la boule (sphère bleue à anneaux blancs tourbillonnants, ~1 H de diamètre) **frotte contre la garde**. À 1838-1842, poussière crème qui explose des deux côtés ; à chaque image, 4-8 **étincelles rouges/orange** (traits fins de 0,3-0,5 H) jaillissent vers le haut-droite du point de contact ; trace brûlée au sol sous Knuckles ; secousse ±30-55 px@720 qui s'éteint en 5 images, puis caméra presque fixe.
- 1868-1881 : coupe en **TGP (×2)** : boule et Knuckles débordent du cadre ; étincelles rouges.
- 1882 : flash blanc/jaune + **flou radial** (garde brisée) ; 1884 : Sonic traverse en traînées blanches/bleues.
- 1886-1898 : la caméra **recule ×0,42 en 12 images** : Knuckles projeté vers le haut, Sonic au-dessus.
- 1898-1910 : la caméra **replonge ×2,25 en 12 images** quand Sonic le rattrape.
- 1912 : panoramique filé (tout est flou horizontal, traînée rouge) ; 1914-1926 : combo aérien.
- 1928-1930 : flou radial + arc blanc ; 1932-1934 : chute, flou vertical ; 1936-1938 : impact au sol, poussière.

### 1.9 SvK : le coup final (images 2328 à 2366) [`svk_05_coup_final_f2328-2364.jpg`, détail `svk_12_detail_coup_final_f2338.jpg`]

| Image | Ce qui se passe |
|---|---|
| 2302-2330 | Assaut de Sonic : traînées blanches/cyan horizontales, il tourne autour de Knuckles. |
| 2331 | Sonic arrive flou par la gauche ; Knuckles en garde. |
| 2332-2333 | **2 images blanches.** |
| 2334 | Coupe en plan serré, **flou radial** sur toute l'image, flash orange. |
| 2335-2342 | **8 images figées** : grand arc blanc à bords rouge et or (coup de Knuckles, ou choc des deux coups), flash orange (#ebc941/#dd501d) derrière la cible, poussière crème des deux côtés. **Secousse énorme** : ±140 px@720 vertical (≈ ±210 px@1080, 19 % de la hauteur d'image) et ±100 horizontal, qui décroît ×0,8 par image ; en même temps la caméra **recule de 3 % par image** (−22 % en 8 images). |
| 2343-2345 | Croissant bleu (la riposte de Sonic) ; Knuckles décolle. |
| 2346-2348 | La caméra continue de reculer ; Knuckles part en vrille. |
| 2349-2366 | Coupe en **plan large** : Knuckles décrit une parabole dans le décor, Sonic au sol le regarde. |

### 1.10 SvK : rafale puis tourbillon (images 2440 à 2534) [`svk_06_rafale_et_tourbillon_f2440-2534.jpg`]

- 2442 : dash filé (flou total) ; 2444 : coupe **×2,2** sur le corps à corps.
- 2445-2488 : coups aux images 2445, 2453, 2460, 2470, 2481 (écarts 7-11 images ≈ 3,3 coups/s). À chaque coup : arc ou étoile, secousse ±20-55 px@720 sur 3-5 images, puis 3-7 images calmes. Poussière crème aux pieds à chaque appui.
- 2488-2489 : la caméra recule (×0,85) puis coupe.
- 2490-2523 (**1,1 s**) : **tourbillon** : disque elliptique rouge/rose (#df857e, #be3d37) à cœur blanc, ~70 % de la largeur, qui tourne ; flashs orange côté Knuckles toutes les 3-4 images ; **secousse continue** de ±6 px@720 (≈ ±10@1080) qui s'éteint lentement ; panoramique lent (1 %/image).
- 2524-2525 : 2 images blanches.
- 2526-2532 : contre-plongée sur Knuckles éjecté vers le haut, **lignes radiales** blanc-bleu derrière lui.
- 2534-2580 : la caméra le suit vers le haut (panoramique vertical).

---

## 2. La recette d'un coup qui « touche » et qui « fait mal »

### 2.1 Les ingrédients communs (vus dans les deux références)

1. **Contact réel** : le poing/pied recouvre la cible de 0,05 à 0,1 H à l'image de contact (jamais un coup dans le vide avec un effet posé à côté).
2. **L'effet est sur le point de contact**, dessiné **au-dessus de la victime mais sous le membre du frappeur** (dans les images vérifiées, le gant du frappeur reste visible par-dessus l'étoile).
3. **La victime réagit à l'image même du contact** : elle change de couleur (TikTok) ou s'assombrit (SvK). C'est le signe n°1 que « ça fait mal ».
4. **Arrêt court, mais l'image n'est jamais morte** : pendant l'arrêt, au moins une chose change à chaque image (teinte de la victime, secousse, poussée lente de caméra, poussière, éclats qui volent).
5. **Le frappeur tient sa pose** 6 à 12 images après le contact (sprite figé), pendant que la victime part.
6. **Conséquence visible** : recul, glissade avec poussière, projection suivie par la caméra.
7. **La force se lit dans l'échelle** : plus le coup est lourd, plus l'étoile, la secousse, le zoom et le recul sont grands, et plus il y a d'images blanches.

### 2.2 Cycle de teinte de la victime (TikTok) [`tt_09_teintes_de_degat_f503-516.jpg`]

Remplissage **à plat** du masque alpha du sprite de la victime (on garde la forme, on remplace toutes les couleurs) :

| Poids | Séquence (en images à 30 i/s, à partir du contact) |
|---|---|
| Léger | ROUGE 1 → normal |
| Moyen | ROUGE 1 → BLANC 1-2 → ROUGE 1 → SOMBRE 1-2 → normal |
| Lourd | ROUGE 2 → BLANC 1 → ROUGE 1 → SOMBRE/VIOLET 2-3 → normal |

Couleurs mesurées : rouge #d40e22 ; blanc crème #fdfdf7 (avec taches #f4eba6 / #dbac67) ; violet #6d426d (ou rouge sombre #6e1529 = sprite multiplié par ~0,5 et teinté). Dans SvK, version sobre : la victime passe **assombrie à ~60 %** pendant l'arrêt (images 1991-1999).

### 2.3 Tableau des recettes par poids de coup

Valeurs en images à 30 i/s, px@1080, H = hauteur du perso à l'écran. Les fourchettes viennent des mesures ; le chiffre en gras est celui à utiliser par défaut.

| | **Léger** (coup dans une rafale) | **Moyen** | **Lourd** (conclut une rafale) | **Final** (coup qui termine une phase ou un combat) |
|---|---|---|---|---|
| Anticipation | 0-2 im. (pose armée) | **2-4 im.** tassé/armé | **4-8 im.** + la caméra pousse (×1,3-1,6) ou recule (×0,66 en 7 im.) juste avant | **15-40 im.** de charge : fond assombri (luminosité ×0,5 en 16 im.), éclat en étoile sur le poing, puis 1-2 im. blanches |
| Image(s) de flash | étoile 1 im., **0,5-0,7 H**, blanc + bord orange | étoile 1 im. **0,8-1 H** + nuage 1 im. (1,2 H) | étoile 1 im. **1-1,3 H** + nuage 1-2 im. + halo orange **~2 H derrière** la victime 3-6 im. ; ou coupe avec **1 im. blanche** | **2 im. blanches plein écran** (SvK) ou 7 im. + retour en fondu 0,8 s (TikTok) ; variante : éclat **noir** dentelé 2 im. puis blanc 1 im. ; flou radial 1 im. |
| Teinte victime | rouge 1 | cycle moyen (§2.2) | cycle lourd | cycle lourd + éventuellement silhouettes noir/blanc |
| Arrêt sur image | **2-3 im.** | **4-5 im.** | **6-9 im.** | **8-10 im.**, puis le même coup remontré dans un 2e plan (TGP, 7-10 im.) |
| Tremblement (surtout vertical) | **±15 px**, 3-4 im. | **±30 px**, 4-6 im. | **±60 px**, 5-8 im. | **±150 à ±210 px** vertical + ±100-170 horizontal, 8-15 im. |
| Décroissance | ×0,6 par image | ×0,65 | ×0,7 | ×0,8 + dézoom de 3 %/image pendant la secousse |
| Recul de la cible | 0,2-0,4 H en 3-4 im. | **0,8-1 H en 5-6 im.** | **1-1,5 H en 8-10 im.** (glissade) ou projection | envol à travers le décor, suivi par la caméra 1-2 s |
| Poussière | 0 ou 1 bouffée | 1-2 bouffées aux pieds, 8-12 im. | traînée au sol ~1,5 H, reste 10-15 im. | vague de sable 0,6-0,8 H de haut, reste 15-20 im., s'efface en 8 ; mur de poussière |
| Éclats | 2-4 grains | 3-5 traits + 4-6 bulles | 5-8 traits + 6-12 éclats + bulles | idem ×1,5 + lignes radiales plein écran 3-6 im. |
| Arc de mouvement | fin, 1-3 im. | croissant ~1 H, 2-4 im. | croissant épais 1-1,5 H, 3-8 im. | grand arc ~2 H + flou radial |
| Zoom | aucun | +5-10 % en 3-4 im. | **coupe ×2 avec 1 im. blanche**, ou +20-30 % en 5-8 im. | coupe ×2 + flou radial, puis recul ×0,4-0,7 en 6-12 im. |
| Frappeur | tient 2-3 im. | tient 6-8 im. | tient 8-12 im. | tient jusqu'à la coupe |

### 2.4 Détail de chaque ingrédient

**Anticipation.** TikTok : 2-3 images de pose tassée avant un dash (images 26-28). SvK : la pause de garde de 8 images (1980-1987) puis 1 image de départ floue ; avant un gros coup, la caméra **recule de 34 % en 7 images en accélérant** (1708-1714 : ×0,99, 0,98, 0,96, 0,95, 0,93, 0,93, 0,88) ; avant un choc d'approche, elle **pousse ×3,6 en 1 s** dont ×2,6 sur les 8 dernières images (1598-1626, [`svk_09_zoom_d_anticipation_f1598-1646.jpg`]). Pour le final : fond assombri (luminosité de 91 à 43 entre 2576 et 2592, tenue 1 s) + petit éclat en étoile sur le poing qui scintille (2604-2612) [`svk_08_charge_et_pique_f2580-2724.jpg`].

**Étoile / flash local.** TikTok : 4 à 6 branches pointues, deux plus longues dans l'axe du coup, cœur blanc #fdfbf2, bord orange #e3904c puis rouge #c90d1e ; 1 image seulement ; suivie d'un *nuage* (tache blanche à bords irréguliers, petites taches crème #f4eba6 et ocre #dbac67) qui recouvre toute la victime 1-2 images. SvK : étoile plus fine (rayons fins blanc-jaune sur 360°), 1-2 images puis s'éteint en 3-4 ; les gros coups ajoutent un **halo orange/jaune** (#ebc941, #eae094, #dd501d) d'environ 2 H derrière la victime. **Images plein écran** : blanc pur, 1 image pour un coup lourd / une coupe, 2 images pour un final ; noir dentelé (TikTok 444-445) pour un coup spécial.

**Arrêt sur image.** Mesuré : TikTok léger 2-3 im. (4-6), moyen 4-5 (56-60), dash-poing 7 (29-35), rafale 5 (503-507) ; SvK coup de poing 7 + 7 (deux plans), final 8 (2335-2342). Pendant l'arrêt : la victime change de teinte, la caméra continue (poussée de +0,3 à +0,5 %/image, ou glissement de ~1 % de largeur/image, ou secousse), la poussière et les éclats continuent leur animation.

**Tremblement.** Toujours un **saut au contact puis une oscillation qui change de sens à chaque image**, surtout verticale (l'horizontale vaut 30-50 % de la verticale, sauf pour le final où elle est presque aussi forte). Mesures (décalage par rapport à la position de repos, px@1080) :
- TikTok contre (58-69) : 28, 21, 15, 11, 7, 6, 4, 3 → ×0,73/image, ~10 images.
- TikTok dash-poing (31-34) : 30, 17, 22, 6 → 4 images.
- TikTok coups lourds (378, 428, 538) : ~56-62 au départ.
- TikTok final (599-614) : 62 au départ, pendant le fondu du blanc, 15 images.
- SvK léger (2161-2166, 2185-2190) : 18-28, 4 images.
- SvK rafale (2453, 2460, 2470, 2481) : 30-45, 3-5 images, décroissance ×0,5-0,6.
- SvK plan serré (1991-1995) : 67, 40, 33, 9, 10 ; TGP (2002-2006) : 70, 67, 45, 13, 10.
- SvK chute au sol (2694-2700) : 25, 22, 18, 13, 8 → 7 images.
- SvK tourbillon (2494-2522) : ±10 entretenu pendant 30 images.
- SvK final (2335-2342) : 210, 210, 160, 135, 120, 52, 36, 8 (vertical) → ×0,8/image.

**Recul / glissade de la cible.** TikTok dash-poing : ~1,5 H en 10 images, décélération (ease-out), la caméra suit la cible en panoramique (≈ 170 px@576 en 10 images). Contre : ~1 H en 5 images, teinte violette pendant le recul. Balayage : glissade **accroupie** ~1 H avec poussière. SvK : glissade sur les pieds ~1 H en 20 images avec une **vague de sable** derrière (2276-2296) [`svk_04_glissade_vague_de_sable_f2262-2302.jpg`].

**Poussière.** TikTok : bouffées **grises plates** (#958c85, ombre #716562), en pixels gros, au ras du sol, laissées en traînée le long de la glissade, restent ~10-15 images. SvK : nuages **crème en pixel art** (#d1bc9e, #c4ac9e, ombre #a2837f), qui gonflent en volutes **des deux côtés** des pieds au moment du choc (1838-1842) ; colonne de poussière quand un corps tombe (1538-1542) ; **vague de sable** (#d1996e) pour une grande glissade : forme de vague de 0,6-0,8 H de haut et 2-3 H de long, tenue ~15 images puis s'efface en ~8 images.

**Éclats.** TikTok, par coup : (a) 3 à 6 **traits fins** jaune #f2ea76 / orange #ee9b40, 0,5-1 H de long, à ±25° de la direction du coup, qui apparaissent 1-2 images après le contact, filent de ~0,3 H/image et disparaissent en 4-6 images ; (b) 4 à 8 **bulles blanches** rondes (0,08-0,2 H) et des **morceaux rouges** plats projetés dans le sens du coup, ~0,1 H/image, 3-6 images. SvK : rayons fins de l'étoile (8 à 14, à 360°, 2-4 images) ; étincelles rouges/orange (#d18c63) à chaque image d'un frottement (spin dash contre garde).

**Arcs de mouvement.** SvK : croissant de 1 à 1,5 H, épaisseur 0,1-0,15 H, **cœur blanc, bord de la couleur du frappeur** (Knuckles : rouge #ae2a1f + or #e5ba67 ; Sonic : bleu-violet #b199d3 / cyan), apparaît avec la pose de frappe, tient 2-4 images puis s'amincit et s'efface en 2-4 images. TikTok : arcs plus fins et plus courts (1-3 images) : rose/rouge sous un coup de pied, traînée blanche à bord rouge pour un coup filé (~1,5 H), croissant cyan pour une attaque en rotation, arc de feu jaune-orange pour la tornade.

**Zoom brusque.** SvK le fait surtout **par la coupe** : ×2 (×1,96 / ×2,0 / ×2,19 mesurés) avec 1 image blanche entre les deux plans ; en continu : poussée ×1,6 en 4 images. TikTok, dans le même plan : **+20 à +30 % en 5-8 images**, le plus gros pas au début (exemple 534-540 : ×1,078, 1,053, 1,033, 1,023, 1,014, 1,010 → raison ~0,68), puis relâchement lent (−20 à −40 % en 6-12 images quand l'action s'écarte).

---

## 3. Le rythme

### 3.1 Mesures

| | TikTok (0-19,7 s) | SvK (combat 49,6-91 s) | v5 (39,7 s) |
|---|---|---|---|
| Contacts visibles | ~30-33 | ~45 | 13 (12 gros coups + 1 garde) |
| Contacts par seconde (moyenne) | **~1,7** | **~1,1** | 0,33 |
| Dans une rafale | 1 coup toutes les 6-8 im. (**4-5 coups/s**) ; combo de 3 coups en 8 im. | 1 coup toutes les 7-11 im. (**3-4 coups/s**) ; mêlée de 25 im. avec un choc toutes les 3-4 im. (1678-1703) | — |
| Durée d'une phrase d'action | 0,3-1,3 s | 0,7-1,5 s (jusqu'à 3 s avec sous-rafales) | 0,5-1 s |
| Pauses | 0,2-0,5 s (remise en garde, la victime glisse) ; **une seule vraie pause** : 0,9 s de face-à-face immobile à 13,0-13,9 s, avant le dernier tiers | **1,5 à 4,5 s** : garde, face-à-face, gros plan sur un visage, charge | longues tenues de 0,4 à 1,9 s *sur le coup lui-même* |
| Étoiles d'impact nettes (pics de blanc) | 21 → une toutes les ~0,9 s | une par coup | — |
| Images plein écran blanches/noires | 1 noir (2 im.) + 1 blanc final (7 im. + fondu) | **9 fois** (14 im. de blanc pur), toujours à une coupe vers un plan plus serré sur un coup lourd → une toutes les 4,5 s | **12 fois** (≈27 im. de silhouettes noir/blanc) sur presque chaque coup → une toutes les 3,3 s |
| Coupes | aucune (un changement de décor au final) | ~27 en 41 s, très irrégulières : 4 coupes en 0,8 s autour d'un coup, puis des plans de 2-4 s | ~25, régulières |

### 3.2 Comment c'est construit

**TikTok = un flot.** Des échanges collés les uns aux autres, avec à chaque coup le même petit cycle (étoile, teintes, secousse) qui dure 5-7 images : le coup suivant démarre souvent pendant la fin du cycle précédent. Une seule respiration nette (0,9 s) qui coupe le combat en deux, puis un final avec blanc et changement de décor.

**SvK = des phrases.** Respiration (1,5-4,5 s) → phrase d'action (0,7-1,5 s, 3-4 coups/s) → coup qui conclut (coupe, blanc, arrêt, grosse secousse) → conséquence (projection suivie, chute, glissade) → respiration. Les respirations ne sont jamais vides : poussée lente de la caméra, gros plan sur un visage (Knuckles se relève, 2064-2110, plan penché), charge avec fond assombri.

### 3.3 Règle proposée pour le film

- Moyenne **1,2 à 1,8 contacts/s** pendant un combat ; rafales à **3-5 coups/s** (un coup toutes les 6-10 images), jamais plus de 6 coups d'affilée sans un coup qui conclut.
- **Phrase type (≈ 3-5 s)** : tension 0,5-1 s (garde, la caméra pousse) → rafale 0,6-1,5 s → coup lourd 0,3-0,5 s (arrêt + secousse) → conséquence 0,5-1 s → respiration 1-3 s (réplique de dialogue, poussière qui retombe, poussée lente).
- **Images blanches plein écran : au plus une toutes les 3 s, 1-2 images**, réservées aux coups lourds et finals (épilepsie : jamais plus de 3 flashs plein écran par seconde ; prévoir l'avertissement si le film en a beaucoup, comme MunkyBoi).
- Étoile locale à chaque contact (c'est elle qui fait le rythme, pas le plein écran).

---

## 4. La caméra

### 4.1 Échelle des plans (hauteur du perso / hauteur de l'image) [`svk_11_echelle_des_plans.jpg`, `v5_03_echelle_des_plans.jpg`]

| Plan | Hauteur du perso | SvK | TikTok | v5 | À 1080p, Evan (33 px debout sur la planche, `catalogue/evan.json`) |
|---|---|---|---|---|---|
| Très large | 13-18 % | 1600 (~17 %), charge du spin dash, envols | — | 640, 1080 (~18 %) | 190 px, ×5,8 |
| Moyen (plan de base) | 30-45 % | 1980 (~32 %), 2270 (~45 %) | **~43 % presque tout le temps** (31-55 %) | 150 (~32 %), 900 (~27 %) | 350-490 px, ×10,5-14,7 |
| Serré à deux | 70-80 % | 1995 (~72 %) | — | — (max ~47 %) | ~780 px, ×23,5 |
| Très gros plan | tête ~50 % / corps > 100 % | 2005, 1870, 2064-2110 | — | jamais | tête = 540 px |

Écart entre le plan le plus large et le plus serré : SvK ×6,5 (et plus en TGP), v5 ×2,6, TikTok ×1,8.

Cadrage : en plan moyen les pieds sont à **84-88 %** de la hauteur (sol dans le bas de l'image, beaucoup d'air au-dessus avec le décor) ; en plan serré les pieds à ~94 %, les têtes à 20-25 %. Le milieu des deux persos est à **42-50 %** de la largeur ; en serré, le point de contact est au centre (~45-50 %).

### 4.2 TikTok : une caméra « ressort » qui suit sans couper

- Suit en continu le centre du couple ; panoramiques jusqu'à **5-8 % de la largeur par image** quand quelqu'un fonce (images 76, 284).
- **Inertie** : quand le mouvement s'arrête, la caméra continue en ralentissant d'un facteur ~0,7 par image (76-90 : −82, −60, −41, −26, −18, −13 px) → constante de temps ≈ 3 images (0,1 s). Elle réagit, elle n'anticipe pas.
- Monte avec les sauts et la tornade (162-164), descend avec un corps écrasé (451).
- Zooms : impulsions de +20-30 % en 5-8 images sur les coups lourds (442-446, 471-478, 534-540), relâchements de −20 à −40 % en 6-12 images (336-340, 457-468).
- Pas de roulis, pas de coupe ; le sol reste à ~83 % de la hauteur.

### 4.3 SvK : une caméra « posée » + des coups de caméra

- **Pendant les tenues : jamais fixe** : poussée lente de +0,3 à +0,5 % par image, ou glissement de 2-3 px@720 par image.
- **Poussées et reculs brusques** :
  - poussée ×1,6 en 4 images ; ×3,6 en 1 s avant un choc (accélère) ;
  - recul **×0,42 en 6 images** quand Knuckles s'envole après l'uppercut (1506-1511 : ×0,91, 0,85, 0,88, 0,89, 0,91, 0,92 = rapide puis plus doux) ;
  - recul ×0,42 en 12 images puis replongée ×2,25 en 12 images pour une projection en l'air (1886-1910) ;
  - recul ×0,66 en 7 images en accélérant **juste avant** un gros coup (1708-1714).
- **Suivi des corps projetés** : bascule verticale jusqu'à **14 % de la hauteur d'image par image** pour suivre une chute (1744-1751) ; panoramique vertical qui accompagne un envol (2534-2580).
- **Roulis** : +15° en 8 images sur un choc aérien puis retour à plat en 6 images (1554-1574, [`svk_10_roulis_choc_aerien_f1554-1574.jpg`]) ; ±10-15° pendant la mêlée 1680-1730 ; **−9,5° (plan penché)** sur le visage de Knuckles qui se relève (2084-2108) ; +5° pendant la charge (2576-2620).
- **Panoramiques filés** : 1 à 2 images entièrement floues (flou horizontal de 5-10 % de la largeur), utilisées comme transition (1640, 1912, 2274).
- **Coupes** : presque toujours avec un **changement d'échelle d'environ ×2** (jamais deux plans de même taille de suite) ; sur un coup, la coupe se fait **à l'image de contact** avec **1 image blanche** (2 pour un final) ; le même coup est remontré 2-3 fois à des échelles différentes (1988-2011) ; coupe sur un **plan vide** où le corps projeté entre ensuite (1735-1736) ; coupe vers le plan large pour montrer la conséquence (2349).

### 4.4 Règles proposées pour le moteur

1. Caméra = position + zoom + roulis, suivie par un ressort critique (constante de temps **3 images** pour le combat, 8-12 images pour le dialogue) vers une cible = milieu des deux persos décalé de ~5 % vers l'avant de l'attaque, sol calé à 84-88 % (moyen) ou 94 % (serré).
2. Jamais immobile : pendant une tenue ou une respiration, dérive lente de +0,3 %/image de zoom ou de 0,1-0,2 % de largeur/image.
3. Coups lourds : **coupe ×2 + 1 image blanche à l'image de contact**, ou impulsion de zoom +25 % (raison 0,68).
4. Envol / projection : recul ×0,4-0,7 en 6-12 images (rapide puis doux), ou coupe vers un plan large où le corps traverse le décor ; chute suivie verticalement.
5. Roulis réservé : chocs aériens (±10-15°), plan penché sur un perso sonné (±8-10°), charge (±5°) ; retour à plat en 6 images ou par une coupe.
6. Alterner les échelles : plan moyen de base (35-45 %), serré (70-80 %) pour les rafales, TGP (visage ou poing) pour 1 coup sur 4 ou 5, très large (15-18 %) pour les charges et les envols.

---

## 5. Pourquoi combat_v5 paraît plat [`v5_01_gros_coup_f225-250.jpg`, `v5_02_coup_et_recul_f350-397.jpg`, `v5_03_echelle_des_plans.jpg`]

Mesures sur la vidéo et paramètres lus dans `kit5.py` / `film5.py`.

| Point | Références | v5 | Effet |
|---|---|---|---|
| Nombre de coups | 1,1-1,7 contacts/s, rafales à 3-5 coups/s | **0,33 coup/s**, que des « gros coups » isolés | pas d'échange, pas de flot : on attend le coup suivant |
| Arrêt sur image | 2-9 images selon le poids | `hitstop` 'x' = 10-12, puis 20 et **56 images** pour les finals (`hs=20`, `hs=56`) ; mesuré : 16 images figées après l'impact 228 | le coup devient une pause ; l'image est morte |
| Ce qui vit pendant l'arrêt | teinte de la victime qui change chaque image, poussière, éclats, caméra qui pousse | **même pose 16 images**, secousse constante, lignes radiales fixes | rien n'évolue → aucune sensation de choc |
| Réaction de la victime | change de couleur à l'image même du contact (rouge/blanc/violet) ou s'assombrit | aucune teinte pendant l'arrêt (seulement `tint` blanc 2-3 im. *après* les images N/B) ; pose de dégât après coup | on ne « voit » pas le mal |
| Image d'impact plein écran | SvK : 9 fois en 41 s, blanc pur 1-2 im., comme ponctuation d'une coupe vers un plan 2× plus serré **où l'on voit le contact** | 12 fois en 40 s, 2-3 im. de silhouettes N/B **à la place du contact**, sur presque chaque coup, puis retour au même plan | même fréquence, mais l'effet *cache* le coup au lieu de le montrer, et il est toujours le même |
| Taille de l'étoile / des éclats | étoile 0,5-1,3 H + nuage 1,2 H + halo 2 H | étincelles de 0,3-0,5 H, plus petites que le perso (image 360) | l'impact paraît faible |
| Variété | effet adapté au poids du coup et au coup lui-même (arc, étoile, nuage, noir, tourbillon…) | même paquet à chaque fois (`big_hit` : impact frames + lignes radiales + anneau au sol + même zoom) | monotone |
| Tremblement | grand et court : saut au contact puis ×0,6-0,8 par image, 3-10 images | 20 images d'intensité presque constante (±10-30 px@720 encore à la 15e image) | ressenti comme une vibration, pas un choc |
| Zoom | coupe ×2 avec une image blanche, ou +25 % en 6 images | +34 % d'un coup puis retour exponentiel (`cam_punch`, τ = 6), caché derrière les images N/B | le zoom ne se voit presque pas |
| Échelle des plans | de 17 % à > 100 % (×6,5) ; serré 72 %, TGP visage | 18 à 47 % (×2,6), jamais de serré ni de TGP | on reste « spectateur de loin » |
| Coupes | changent d'échelle (×2) ; même coup sous 2-3 angles | changent surtout d'angle 3D (`yaw`), à une taille proche (zoom ×1,1-1,4 d'un plan à l'autre) | la coupe n'apporte pas d'énergie |
| Bandes noires | aucune | ~10 % en haut et en bas | 20 % de l'image perdus, persos encore plus petits |
| Recul | rapide : 1-1,5 H en 5-10 images, décéléré ; le frappeur tient sa pose | lent : envol de 18-26 images, glissade de 6-18 images (`knock_fly`, `knock_slide`) | mou |
| Rythme général | phrases + respirations (SvK) ou flot continu (TikTok) | gros coups espacés de 2-3 s, tenues longues entre eux | « trop sage » |

En une phrase : **v5 arrête tout au moment du coup, alors que les références font tout bouger au moment du coup** (teinte, éclats, secousse, caméra), et elles le font plus souvent, plus court et plus fort.

---

## 6. Dashs, spin dash contre la garde, projections, impacts contre un mur, tourbillon

### 6.1 Dash

- **SvK** : le perso devient une **traînée floue horizontale** (sprite étiré + flou directionnel de ~0,5-1 H) sur 1-2 images, poussière au départ ; souvent combiné à un panoramique filé (image entière floue) et à une coupe (2442 → 2444).
- **TikTok** : traînée bleue/blanche de 1-2 H derrière le perso, **2-3 anneaux cyan verticaux** (ellipses) laissés au point de départ comme un bang supersonique (376-378, 138), étoile violette/blanche à l'arrivée [`tt_10_dash_choc_f374-389.jpg`].
- Recette : 2-3 images d'anticipation (tassé) → 2-4 images de traversée (traînée 1-2 H, anneaux au départ, poussière) → contact (recette du coup) ; la caméra suit avec un retard de ~3 images, ou coupe sur un plan plus serré.

### 6.2 Spin dash contre la garde (étincelles) [`svk_02_spin_dash_contre_garde_f1800-1870.jpg`, `tt_06_spin_dash_contre_garde_f132-147.jpg`]

- Charge : boule qui tourne sur place, bouffées de poussière derrière (vers l'arrière), ~1 s en plan très large (SvK) ou 4-6 images (TikTok).
- Lancement : disque étiré flou (~35 % de la largeur) ou traînée bleue + anneau cyan ; la caméra pousse ×2 en 6 images ; 1 image blanche ; coupe en plan serré.
- **Frottement** (SvK, 30 images = 1 s) : sphère bleue (#2f2bd0) à anneaux blancs (#e1dce8), ~1 H de diamètre, **contre** la garde (contact : la boule recouvre le bras de garde) ; à chaque image 4-8 étincelles rouges/orange (traits de 0,3-0,5 H) jaillissent vers le haut, **du côté opposé à l'arrivée** ; poussière crème qui explose des deux côtés pendant 5 images ; trace brûlée au sol ; secousse ±45-80 px@1080 au premier contact puis faible ; le défenseur glisse à peine. Coupe en TGP (×2) pour les 13 dernières images.
- Issue : soit **rebond** (TikTok 141-145 : la boule rebondit en arrière-haut, arc blanc/cyan sur la garde), soit **garde brisée** (SvK 1882 : flash jaune + flou radial, le défenseur est projeté en l'air).

### 6.3 Projections suivies par la caméra [`svk_03_garde_brisee_projection_suivie_f1872-1938.jpg`, `svk_07_projection_contre_mur_f1733-1756.jpg`]

- Vers le haut : la caméra **recule ×0,4-0,6** en 6-12 images pour garder le corps dans le cadre, puis replonge ×2 quand l'attaquant le rattrape.
- À l'horizontale : coupe sur un **plan vide** (1 image), le corps entre flou par le côté, la caméra le suit (il reste à 55-65 % de la largeur pendant que le fond défile en filé).
- Pendant le vol : flou de bougé sur le corps, éventuellement teinte violette (TikTok) ; vrille.
- Chute : la caméra **bascule vers le bas** avec le corps (jusqu'à 14 % de la hauteur par image), atterrissage = poussière (colonne ou éclaboussure) + secousse ±25 px@1080 sur 7 images.

### 6.4 Impact contre un mur [`svk_07_projection_contre_mur_f1733-1756.jpg`]

- 1742 : le corps touche le bord du décor (flou vertical) ; 1743-1746 : **éclair vertical** blanc à bord rouge sur toute la hauteur de l'image, le long du mur, 4 images en s'éteignant ; 1747-1754 : le corps rebondit vers l'intérieur en tournant et retombe, suivi par la caméra ; 1754 : atterrissage.
- Recette : contact avec le mur (corps aplati 1 image) → éclair vertical plein cadre 4 images (1 fort + 3 qui s'éteignent) + secousse horizontale → rebond de 0,5-1 H en tournant → chute suivie → poussière.

### 6.5 Tourbillon / tornade [`svk_06_rafale_et_tourbillon_f2440-2534.jpg`, `tt_07_tornade_f150-168.jpg`]

- **SvK (attaque en toupie)** : disque elliptique horizontal (rapport ~3:1) rouge/rose à cœur blanc, ~70 % de la largeur en plan serré, qui tourne ; le perso n'est plus visible que par les pieds ; flashs orange côté victime toutes les 3-4 images (coups multiples) ; secousse continue ±10 px@1080 ; panoramique lent ; dure 1,1 s ; sortie : 2 images blanches + contre-plongée de la victime éjectée avec lignes radiales.
- **TikTok (tornade)** : 1 image d'arc de feu jaune-orange, puis **spirale de rubans rouges et jaunes** (~1,5 H de haut) autour de la victime qui la soulève ; la caméra monte ; la spirale se défait en ~10 images.
- Pour le film : à réserver au perso dont c'est la capacité (catalogue), avec ses couleurs à lui ; aucun perso n'en a « hors catalogue ».

### 6.6 Coup final avec plein écran [`tt_11_final_blanc_f586-614.jpg`, `svk_05_coup_final_f2328-2364.jpg`, `svk_08_charge_et_pique_f2580-2724.jpg`]

- TikTok : rayon + lignes radiales (589), explosion blanche (591), **7 images de blanc pur**, puis **retour en fondu de 0,8 s qui tremble** (±62 px@1080 au départ, amorti en 15 images) sur un **nouveau décor**.
- SvK (piqué) : charge 1,5 s avec fond assombri, fondu blanc 1 image + 2 images blanches, **fond de traînées orange diagonales** (#e0b786, #dc9952, #e8dbb1) pendant 25 images sur lequel les deux persos plongent, 2 images blanches, impact (flou + étoile), chute au sol avec éclaboussure de poussière.

---

## 7. Paramètres prêts pour le moteur

Unités : images à 30 i/s ; `H` = hauteur à l'écran du perso touché ; px à 1080p ; `t` = images depuis le contact (t = 0 : image de contact).

```python
COUPS = {
  #            anticip  arret  secousse px, decroissance  zoom       recul (H, images)  frappeur tient
  "leger":  dict(anticip=1, arret=3, sec=15,  k=0.60, zoom=None,          recul=(0.3, 4),  tenue=3,
                 etoile=0.6, nuage=0,   teinte=["R"],                     eclats=(0, 3),  poussiere=0),
  "moyen":  dict(anticip=3, arret=5, sec=30,  k=0.65, zoom=("pousse", 0.08, 4), recul=(0.9, 6), tenue=7,
                 etoile=0.9, nuage=1,   teinte=["R","B","R","S","S"],     eclats=(4, 5),  poussiere=1),
  "lourd":  dict(anticip=6, arret=8, sec=60,  k=0.70, zoom=("coupe_x2_blanc", 1), recul=(1.3, 9), tenue=10,
                 etoile=1.2, nuage=2,   teinte=["R","R","B","R","S","S","S"], eclats=(6, 10), poussiere=2,
                 halo=2.0),
  "final":  dict(anticip=30, arret=9, sec=180, k=0.80, zoom=("coupe_x2_blanc", 2), recul=("envol", 30), tenue=12,
                 etoile=1.3, nuage=2,   teinte=["R","R","B","R","S","S","S"], eclats=(9, 15), poussiere=3,
                 halo=2.0, dezoom_pendant_secousse=0.97, flou_radial=1, lignes_radiales=5),
}
# teinte : R = rouge plat #d40e22, B = blanc crème #fdfdf7, S = sombre/violet (#6d426d, ou sprite x0,5 teinté)
# couleurs : étoile cœur #fdfbf2 / bord #e3904c / #c90d1e ; traits #f2ea76 / #ee9b40 ;
#            poussière grise #958c85 (+ombre #716562) ou crème #d1bc9e (+ombre #a2837f) selon le décor ;
#            halo orange #ebc941 / #eae094 / #dd501d ; vague de sable #d1996e ; plein écran : blanc pur.

def secousse(t, A0, k, part_horizontale=0.4):
    """décalage caméra (dx, dy) en px@1080 ; change de sens à chaque image"""
    if t < 0: return 0.0, 0.0
    a = A0 * k ** t
    if a < 1: return 0.0, 0.0
    s = 1 if t % 2 == 0 else -1
    return s * a * part_horizontale, -s * a

def impulsion_zoom(t, gain=0.25, r=0.68):
    """TikTok : +25 % atteint à 90 % en 5 images, le plus gros pas au début"""
    return 1.0 if t < 0 else 1.0 + gain * (1 - r ** (t + 1))

def recul(t, distance_H, duree):
    """glissade décélérée (ease-out) de la victime"""
    u = min(1.0, max(0.0, t / duree)); return distance_H * (1 - (1 - u) ** 3)
```

Autres valeurs :
- Ressort de caméra : constante de temps **3 images** en combat (TikTok), 8-12 en dialogue ; pendant une tenue, dérive +0,3 %/image de zoom.
- Recul de caméra sur envol : ×0,42 en 6 images (pas : 0,91, 0,85, 0,88, 0,89, 0,91, 0,92) ; recul d'anticipation : ×0,66 en 7 images (pas : 0,99, 0,98, 0,96, 0,95, 0,93, 0,93, 0,88).
- Coupe sur un coup lourd : à l'image de contact, 1 image blanche, nouveau plan ×2 (±0,2).
- Roulis : choc aérien ±15° en 8 images, retour en 6 ; plan penché sonné ±9° ; charge ±5°.
- Charge : luminosité du fond ×0,5 en 16 images, tenue 0,5-1,5 s ; éclat sur le poing qui scintille 3-4 images.
- Arcs : croissant 1-1,5 H, épaisseur 0,12 H, cœur blanc, bord = couleur du perso (doc 02), tient 3 images puis s'efface en 3.
- Éclats : traits à ±25° du sens du coup, vitesse 0,3 H/image, durée 5 images ; bulles 0,1 H/image, 4 images ; tout part **dans le sens du coup** (vérifier par script comme en v5 : c'était une des seules choses justes).
- Plein écran blanc : ≤ 1 toutes les 3 s, 1-2 images ; final : jusqu'à 7 images + fondu tremblé de 0,8 s.

---

## 8. Index des images (`analysis/stills/combat/`, 26 planches)

| Fichier | Contenu |
|---|---|
| `tt_01_echange1_combo_f000-015.jpg` | TikTok : 2 coups + contre, image par image |
| `tt_02_echange2_dash_poing_f028-039.jpg` | TikTok : le coup moyen-lourd type (anticipation, étoile, rouge, nuage, éclats, glissade) |
| `tt_03_echange3_contre_f055-066.jpg` | TikTok : contre au ventre, victime violette projetée |
| `tt_04_echange4_balayage_f084-106.jpg` | TikTok : balayage, glissade accroupie, le frappeur tient sa pose |
| `tt_05_rafale_f246-285.jpg` | TikTok : 5 coups en 1,1 s |
| `tt_06_spin_dash_contre_garde_f132-147.jpg` | TikTok : spin dash qui rebondit sur la garde |
| `tt_07_tornade_f150-168.jpg` | TikTok : tornade (arc de feu + spirale) |
| `tt_08_impact_noir_ecrasement_f441-458.jpg` | TikTok : éclat noir, éclat blanc, écrasement, mur de poussière |
| `tt_09_teintes_de_degat_f503-516.jpg` | TikTok : cycle de teinte rouge/blanc/rouge/violet |
| `tt_10_dash_choc_f374-389.jpg` | TikTok : dash supersonique, anneaux, contre |
| `tt_11_final_blanc_f586-614.jpg` | TikTok : coup final, 7 images blanches, fondu tremblé |
| `svk_01_coup_de_poing_trois_plans_f1980-2015.jpg` | SvK : un coup en 3 plans avec images blanches |
| `svk_02_spin_dash_contre_garde_f1800-1870.jpg` | SvK : charge, lancement, frottement contre la garde |
| `svk_03_garde_brisee_projection_suivie_f1872-1938.jpg` | SvK : garde brisée, recul/replongée de la caméra, combo aérien, chute |
| `svk_04_glissade_vague_de_sable_f2262-2302.jpg` | SvK : coup filé, glissade, vague de sable |
| `svk_05_coup_final_f2328-2364.jpg` | SvK : coup final (blanc ×2, flou radial, secousse énorme, envol) |
| `svk_06_rafale_et_tourbillon_f2440-2534.jpg` | SvK : rafale, tourbillon, éjection |
| `svk_07_projection_contre_mur_f1733-1756.jpg` | SvK : projection suivie, éclair contre le mur, rebond |
| `svk_08_charge_et_pique_f2580-2724.jpg` | SvK : charge (fond assombri), traînées orange, impact, chute |
| `svk_09_zoom_d_anticipation_f1598-1646.jpg` | SvK : poussée ×3,6 avant le choc, échange en plan serré |
| `svk_10_roulis_choc_aerien_f1554-1574.jpg` | SvK : roulis de 15° sur un choc aérien |
| `svk_11_echelle_des_plans.jpg` | SvK : du plan très large au très gros plan |
| `svk_12_detail_coup_final_f2338.jpg` | SvK : une image du coup final en pleine taille (arc, halo, poussière) |
| `v5_01_gros_coup_f225-250.jpg` | v5 : N/B ×3 puis 16 images figées |
| `v5_02_coup_et_recul_f350-397.jpg` | v5 : persos petits, étincelles minuscules, recul mou |
| `v5_03_echelle_des_plans.jpg` | v5 : échelle des plans (18-47 %) |
