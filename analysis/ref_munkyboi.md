# Réf. 3 : MunkyBoi, « Sonic & Shadow VS Metallix Part One » : les recettes chiffrées

Fichier : `pack/references/videos/ref3_munkyboi_sonic_shadow_vs_metallix.mp4` (13:05, 854×480, 30 i/s, 23 568 images).
Ce document complète `pack/docs/04_analyse_videos_reference.md` (§2) au niveau de l'image. Il donne pour chaque procédé une
**recette utilisable par le moteur** (`engine/`) : durées en images, couleurs mesurées, tailles, caméra, tremblement, calques.
Les images annotées sont dans `analysis/stills/munkyboi/` (index en fin de document).

> **Interdit** : copier une image de la référence dans le film. On reprend la recette (durées, ordre, couleurs, géométrie)
> et on la redessine avec nos persos, nos décors et nos effets.

## 0. Conventions

- **Image n** = n/30 s depuis 0:00 (n = 2763 → 1:32.10). Les numéros des planches suivent cette convention. (Les données
  brutes de détection de coupes décodées depuis le début ont un décalage de +1 image, sans effet sur les durées.)
- **px@480** = pixels de la vidéo source (854×480). Le film sort en **1920×1080** : **px@1080 = px@480 × 2,25**.
  Les tailles sont aussi données en **% de la hauteur (h)** ou de la largeur (l), ce qui ne dépend pas de la résolution.
- **×N** = échelle du sprite dans la source = pixels écran (480p) par pixel de sprite. Un perso debout de MunkyBoi fait
  ~45 px de sprite. Pour le moteur : **z** = px écran (1080p) par px de planche. Evan fait 33 px de haut, donc
  **z_Evan = %h × 1080 / 100 / 33 ≈ 0,327 × %h** (Metallix, 54 px : z ≈ 0,2 × %h).
- Correspondance des persos (pour lire les planches) : Sonic → **Evan**, Shadow → **Ashura**, Super Sonic → **Evan doré**,
  Metal Sonic → **Metallix**. À l'écran du film : uniquement les noms du serveur.
- Les valeurs marquées ≈ sont des estimations. Les autres sont mesurées sur les images, et la plupart ont été vérifiées
  deux fois (voir §17).

---

## 1. Carte des séquences (planche-contact complète : `00_planche_contact_complete.jpg`, 1 image / 4 s)

| Minutage | Séquence | Ce qu'on y apprend |
|---|---|---|
| 0:00-0:20 | Noir, « WARNING » (épilepsie), ciel peint | Avertissement si beaucoup de flashs |
| 0:20-1:08 | Ouverture : ciel de coucher de soleil, course des deux héros dans la plaine, explosion, nuages | Décor peint à 5 calques (§14), lignes de vitesse, gros plans à gros pixels |
| 1:08-1:36 | **Arrivée de Metallix** (fumée → silhouette → yeux → scanner → « ??????? » → souffle → crash zoom) | §2, la séquence modèle pour notre méchant |
| 1:36-2:00 | Dialogue des 3 (boîtes Persona/pixel), gros plans | §12 |
| 2:00-4:00 | **Combat dans la plaine** : 146 plans + 10 groupes d'images d'impact en 2 min | §5-6 et §13 (mesures de plans), écran partagé 3:15, traînées de vitesse 3:29, scanner 3:34 |
| 4:00-4:40 | Forêt de nuit : poursuite, missiles, explosions | §8 (explosion « standard ») |
| 4:40-5:20 | **Montées en puissance** : aura rouge (Ashura), éclairs (Evan), aura cyan | §7 |
| 5:20-6:00 | Combat dans les auras, traînées, poussière | |
| 6:00-6:20 | Dialogue en forêt, scanner « LIGHTSPEED ATTACK » (la technique copiée) | §3 |
| 6:20-7:15 | Combat : **coup de poing** avec arrêt sur image (6:26), **moment noir et blanc** (7:03) | §4 |
| 7:15-7:50 | Choc magenta → **fondu au blanc long** (3,7 s de blanc) → nouvelle séquence | §8.3 |
| 7:50-8:10 | Forêt en feu, scanner « CHAOS ENERGY DETECTED », fond de lave | |
| 8:10-9:00 | **Dialogue** long (le méchant menace, le héros répond), inserts | §12.3 |
| 9:00-9:30 | Émeraudes, **transformation** (blanc total → formes dorées), carton « abonnez-vous » | §10 |
| 9:30-10:50 | Formes super dans la forêt sombre, scanner glitché « LOADING DATA », visière fêlée | §3.4 |
| 10:50-11:40 | Metallix se transforme (forme dorée/orange), boîte du méchant avec portrait | |
| 11:40-11:52 | **Explosion énorme** finale, « TO BE CONTINUED… » | §8.2 |
| 12:00-13:05 | Générique sur fond de coucher de soleil | |

### Rythme minute par minute (détection automatique des coupes, impacts compris)

| Minute | Coupes | Plan médian (img) | Flashs blancs | % d'images rouges | Luminosité moyenne (0-255) | Contenu |
|---|---|---|---|---|---|---|
| 0 | 93 | 9 | 8 | 0 | 116 | ouverture d'action |
| 1 | 21 | **49** | 2 | 7 | 96 | arrivée de Metallix : plans longs, tension |
| 2 | 90 | 14,5 | **21** | 0 | 114 | combat dans la plaine |
| 3 | 76 | 12,5 | 5 | 5 | 103 | combat, écran partagé, scanner |
| 4 | 65 | 17 | 4 | 6 | 62 | forêt de nuit |
| 5 | 90 | 11 | 11 | 4 | 85 | auras |
| 6 | 90 | **8** | 15 | 8 | 79 | combat le plus haché |
| 7 | 63 | 13 | 4 | 6 | 125 | N&B, fondu au blanc |
| 8 | 33 | **49** | 3 | 2 | 47 | dialogue de nuit |
| 9 | 49 | 28 | 4 | 3 | 86 | émeraudes, transformation |
| 10 | 67 | 19 | 2 | 8 | 112 | formes super |
| 11 | 21 | 56 | 2 | 0 | 123 | explosion finale, fin |

À retenir :
- En combat, **un changement d'image toutes les 0,3-0,6 s**. Dans le dialogue et pendant les montées de tension, un plan
  toutes les **1,6-1,9 s**. Le doc 04 annonce ~27 coupes/min : le détecteur de ffmpeg (seuil 0,3) rate les coupes entre deux
  plans au même décor. Le vrai chiffre est **~63 coupes/min** sur les 12 minutes de film.
- La vidéo **alterne** une minute haletante et une minute plus posée (1, 8, 9, 11). On ne tient jamais 3 minutes au même régime.
- **Jamais plus de 8 % d'images rouges par minute.** La plus longue suite rouge dure 138 images (4,6 s : un scanner).
- Même les minutes de nuit ont une luminosité moyenne ≥ 47/255 : jamais d'image noire illisible.

---

## 2. L'arrivée de Metallix (1:08-1:36, 850 images) : `01_arrivee_metallix_etapes.jpg`, `28_…`, `04_…`, `29_…`

C'est **la** séquence modèle pour l'entrée de notre Metallix. Toute la tension vient de **plans fixes longs**
(fumée 9 s, scanner 4,2 s, boîte « ??????? » 7,7 s). Ensuite **tout explose en moins de 2 s**.

| # | Images | Durée | Plan | Recette |
|---|---|---|---|---|
| 1 | 2044-2118 | 75 img (2,5 s) | Plan de dos entre les 2 héros | Explosion au loin au centre. Les 2 héros en **amorces de dos, en GP**, sur les bords gauche et droit, coupés par le bas (**71 % et 79 % h**) |
| 2 | 2119-2204 | 86 img (2,9 s) | Plan large fixe | **Fumée plein écran** (palette mesurée : **#8B6C55** 41 %, **#6C503B** 31 %, **#A28269** 21 %, **#503724** 7 %), une silhouette **brun foncé** d'environ 20 % h. Caméra immobile |
| 3 | 2205-2221 | 17 img | TGP (×17) | Coupe sur la silhouette (tête + épaules en aplat **#4C3626** sur la fumée #9E7F66 / #81634C), **aucun œil** |
| 4 | 2222-2305 | 16 + 68 img | même plan | Les **yeux s'allument linéairement en 16 img** (écart R-V : 32 → 76 → 135 → 188 → 234 ; +13/img). Couleur finale **#FF1505** (rouge pur, pointe orangée), légère lueur. Tenus fixes **68 img**, sans clignement |
| 5 | 2306-2354 | 49 img | **Scanner** | Coupe franche vers la vue rouge (§3). Le réticule erre seul sur la fumée rouge |
| 6 | 2355-2430 | 76 img | Scanner | La fumée s'efface en 5 img, les 2 héros apparaissent en rouge (45 % h), les cadres de visée se posent un par un |
| 7 | 2431-2661 | ~230 img (7,7 s) | GP silhouette | Retour à la fumée. **Boîte du méchant avec nom « ??????? »** (§12.2). Son portrait en bas à droite est une **silhouette noire aux yeux rouges** (identité cachée). La boîte et le portrait s'effacent en ~9 img |
| 8 | 2662-2728 | ~67 img | même plan | Yeux tenus, puis **éteints** (~2676). Les **propulseurs s'allument** (flammes orange en bas du plan), un souffle de 8 img |
| 9 | 2729-2762 | 34 img | Plan large | Le nuage de fumée posé sur le sol brûlé. Calme total avant le coup |
| 10 | 2763 / 2764 / 2765-2788 | 1 + 1 + 24 img | — | **1 img BLANC TOTAL**, **1 img N&B seuillé** (l'image réduite à 2 tons), puis la fumée est **soufflée** : traînées blanches radiales qui partent du centre, étincelles orange, tremblement ±13 px@480 (2,7 % h) qui s'amortit |
| 11 | 2789-2808 | 20 img | Plan moyen-large | Metallix debout dans le cratère (~40 % h), tremblement résiduel ±2 px → 0 |
| 12 | 2809-2893 | 85 img | Crash zoom | **×2,27 en 10 img** (×4,85 → ×11, courbe en S, vitesse max au milieu), le sprite **se tourne vers la caméra pendant le zoom**, la caméra descend un peu (contre-plongée), l'herbe floue du 1er plan défile devant. Puis **×11 → ×12 en ~7 img** (ease-out), puis **poussée lente linéaire +15 % en 66 img** (≈ +0,2 %/img) jusqu'à la coupe |

### Courbe du crash zoom (mesurée deux fois, `29_courbe_crash_zoom.jpg`)
```
t = image depuis le début du zoom (0..10)
z(t) = z0 * (1 + 1.27 * smoothstep(t/10))      # x2,27 en 10 img, smoothstep(u) = u*u*(3-2u)
puis z = z0*2.27 -> z0*2.47 en 7-13 img (ease-out quadratique)
puis z *= 1.002 à chaque image (poussée lente linéaire) jusqu'à la coupe
```
Dans le moteur : passer du plan moyen (Metallix ~40 % h → z ≈ 8) au gros plan buste (z ≈ 18), puis ≈ 20 au bout de 3 s.

**Pour notre film** : même structure pour l'arrivée de Metallix sur le serveur. Fumée/glitch → silhouette → yeux rouges
(16 img) → scanner sur nos persos → boîte « ??????? » (bot inconnu) → blanc 1 + N&B 1 → souffle → crash zoom. La version
précédente montrait Metallix petit dans le cadre ; ici, il **remplit l'écran au bout de 2 s**.

---

## 3. La vue SCANNER de Metallix : `02_scanner_hud_annote.jpg`, `03_scanner_variantes.jpg`, `28_…`

### 3.1 Disposition du HUD (mesurée image 2412 ; les variantes gardent la même disposition)

| Élément | Position (% écran) | Taille | Couleur | Détail |
|---|---|---|---|---|
| **Visière** (masque) | haut ET bas | 16 px@480 aux bords → 37 px au centre (**3,3 % → 7,7 % h** ; 36 → 83 px@1080) | **#000000** | Bord intérieur en **parabole** : `y(x) = 3,3 %h + 4,4 %h × (1 − (2x/l − 1)²)`, symétrique en bas |
| **Oscillogramme** | x 2,3-26,7 % l, y 9,6-23,3 % h | 24 % l × 14 % h | trace **#FFE2DC**, 2 barres verticales blanches aux bouts | Forme d'onde redessinée **à chaque image**, au hasard, avec des « paquets » plus denses |
| **7 émeraudes** (ce que Metallix cherche) | coin haut droit, x ≈ 82-97 % l, y ≈ 8-29 % h | grappe 120×100 px@480 | possédées **#C4281B**, manquantes **#2F0300** | Losanges faits de **rayures horizontales** (période 3,5 px@480). Disposition en fleur : 1 en haut, 2, 1 au centre, 2, 1 en bas |
| **Réticule** | se déplace | **Ø 12-12,5 % h** | **#F3BDB8** (rose pâle) | Double cercle à arcs interrompus + croix. Présent **dès la 1re image** |
| **Cadres de visée** | sur les cibles puis écartés | **92×79 px@480 = 10,8 % l × 16,5 % h** | bord blanc **#FFF9F0** de 3 px@480, fond **#BE0F00** rayé | Icône de l'objet repéré au centre (l'émeraude que porte la cible) |
| **Jauge verticale** (altimètre) | x 94,6-99 % l, y 73,7-93,5 % h | 5 % l × 20 % h | blanc **#FFFFF8** | Règle graduée + 11 pavés blancs, « + » en haut, « − » en bas, curseur à gauche |
| **Radar** | coin bas gauche | Ø ≈ 11 % h | blanc à ~25 % d'opacité | Cercle + croix, très discret |
| **Zone texte** | barre x 29,5-70,5 % l, y 75-80 % h ; texte centré à y ≈ 85 % h | barre 350×23 px@480 ; texte 17 px@480 = **3,5 % h** | barre blanche, texte **#AD918D** (blanc à ~65 %) | Police pixel en capitales, lettres espacées : « SIGNAL INTERFERENCE », « LIGHTSPEED ATTACK », « CHAOS ENERGY DETECTED », « LOADING DATA »… |

### 3.2 L'image filmée par le scanner
- **Monochrome rouge**. Le plan normal est converti en luminance L (0-1), assombri, puis teinté :
  noir → **#200100**, valeur moyenne → **#3B0400** (médiane de l'image), clairs → **#920E06 à #BC1106**.
  Formule proche : `R = 32 + 160·L, V = 1 + 16·L, B = 6·L` avec L écrasée (gamma ≈ 1,3).
  Contraste très faible (~1,9:1), ce qui convient **uniquement parce que ça dure ≤ 4,6 s**.
- **Lignes de balayage** : fines rayures horizontales, période **≈ 3 px@480 (6-7 px@1080, 0,65 % h)**, contraste ±2-3 %,
  bien visibles dans les cadres de visée et les émeraudes. Aucun défilement mesurable.
- Persos visés ≈ **45 % h** (plan moyen), au centre.

### 3.3 Animation (image par image, `28_yeux_et_cadres_de_visee_image_par_image.jpg`)
1. **Entrée** : coupe franche, sans transition. Le HUD est complet dès la 1re image.
2. **Réticule** : il **dérive lentement** (0,5-2 px@480/img ; y 362 → 263 en 30 img), puis **file vers la cible**
   (6-12 px/img), la **dépasse un peu** et **se cale** (< 1 px/img). Ressort amorti, ~8-12 img par cible.
3. **Verrouillage d'une cible** : un **petit cadre 44×38 px@480 clignote 2 img** sur l'objet → **rien pendant 2-4 img** →
   le grand cadre **« pop » de 50 % à 100 %** en 4-5 img (largeur 47 → 67 → 81 → 89 → 91 px, ease-out) en **glissant ~110 px@480
   (13 % l) vers le bord** de l'écran → il reste. Les cibles suivantes viennent **+19 img** puis **+4 img** après (accélération).
4. **Sortie** : coupe franche vers un décor en couleur.

### 3.4 Les variantes (8 apparitions en 13 min, de 26 à 138 img)
| Quand | Durée | Variante | Recette |
|---|---|---|---|
| 1:17 | 125 img | Recherche puis visée | ci-dessus |
| 3:34 | 87 img | « SIGNAL INTERFERENCE » | Image brouillée : **bandes horizontales décalées** latéralement, texte en bas |
| 6:12 | ~64 img | « LIGHTSPEED ATTACK » (copie d'une technique) | Cadre de la technique copiée **à gauche** + **barre de copie blanche** qui se remplit + nom |
| 6:51 | 109 img | Analyse | |
| 7:56 | 138 img | « CHAOS ENERGY DETECTED » | |
| 9:12 | 66 img | Verrouillage | La cible devient une **silhouette blanche pleine #FFFFFF** sur **rouge vif #BF1000**, nuages noirs |
| 10:28 | ~116 img | « LOADING DATA » (glitch) | **Couleurs RVB décalées** (vert/bleu/magenta) par **salves de 4-6 img** |
| 10:40 | 26 img | Visière fêlée | 2 cadres + 2 barres de copie, **fissures noires**, fond **#B60F00** |

### 3.5 Adaptation au Grand Raid
- Le scanner sert de **respiration** : il coupe l'action pour montrer ce que Metallix **calcule**, puis on revient
  **toujours** à un décor coloré. Durée : **1-4,5 s, jamais plus**.
- Remplacer les 7 émeraudes par **les rôles du serveur** (pastilles de couleur des rôles : propriétaire, fondateur, staff…).
  Un rôle volé passe de sombre à vif. C'est notre enjeu : Metallix copie les pouvoirs liés aux rôles.
- Textes en français, police pixel, **≥ 4 % h** (la source à 3,5 % est un peu petite pour nos règles), jamais rognés :
  « ANALYSE… », « CIBLE : EVAN · RÔLE : PROPRIÉTAIRE », « MENACE : NÉGLIGEABLE », « COPIE DES PERMISSIONS 63 % »,
  « [DONNÉES COPIÉES] », « SIGNAL PERDU ».
- **Erzo et Hanane (sans rôle)** : le réticule passe dessus **sans se caler** et aucun cadre n'apparaît, ou un cadre vide
  « ??? ». Le scanner devient un outil de récit.

---

## 4. Les IMAGES D'IMPACT : catalogue et 4 gros coups (`30_…`, `05_…`, `06_…`, `07_…`, `20_…`)

### 4.1 Les types d'images d'impact (`30_catalogue_images_impact.jpg`)
Statistiques sur toute la vidéo :
- **78 blancs totaux, tous d'une seule image.** 21 d'entre eux sont suivis directement d'une image noire.
- Groupes courts d'images noires (≤ 3 img, presque tous des impacts) : **71 de 1 img, 20 de 2 img, 32 de 3 img**.
- Écart médian entre deux blancs : 104 img (3,5 s). Dans le quart le plus dense : **28 img (< 1 s)**.

| Type | Durée | Recette (plein écran, remplace le plan) |
|---|---|---|
| **BLANC TOTAL** | **1 img**, jamais plus (sauf transformation) | #FFFFFF uni |
| **NOIR + forme blanche** | 1 img, ou 3 img avec **une forme différente à chaque image** | Fond #000000. Forme blanche pure en aplat : balafre en biseau, éclat dentelé partant d'un coin, ou la **trajectoire du coup** (traînée qui finit en étoile). Le blanc couvre **6-40 % de l'écran** (souvent 15-25 %) |
| **NOIR + forme de l'objet** | 2 img | L'objet qui arrive (missile) dessiné en blanc pur sur noir, juste avant l'explosion |
| **GRIS + étoile en X** | 1-2 img, juste après un blanc | Gris **#7B7B7D** (médiane), coins assombris (#2F323F-#484B57), centre clair #E0E0E9. **3-4 lignes blanches fines** (halo lavande) qui se croisent au point d'impact, un **arc de cercle** (rayon ≈ 60 % h) et des rayons doux. 2e image plus sombre (**#39393A**), étoile fine à 4 branches. C'est l'impact « moyen », le plus fréquent dans les échanges |
| **N&B SEUILLÉ** | 1 img | L'image du plan réduite à 2 tons (seuil ~50 %), en aplats noir/blanc |
| **CÔNE BLANC + SILHOUETTES** | 3 img | Fond noir, **cône blanc** qui descend du haut (comme un projecteur), persos en **aplat noir**, pointes blanches au sol. Aussi pour un déclenchement de pouvoir (aura) |
| **N&B HIGH-KEY** | 6 + 71 img | Coup « décisif » : voir §4.4 |
| **INVERSÉ / POSTÉRISÉ** | 1 img chacun | Pour l'explosion énorme seulement : couleurs inversées (bleu/noir), puis jaune **#FFF02A** + blanc |

Ordre des calques : ces images **remplacent tout** (décor, persos, effets). Seuls le HUD ou les sous-titres peuvent rester au-dessus.
Son : chaque image d'impact tombe **sur** le bruit d'impact (même image).

### 4.2 Gros coup n°1 : le CHOC (3:21.2-3:22.2, images 6036-6067, `05_coup1_choc_blanc_noir.jpg`)
| Images | Durée | Contenu |
|---|---|---|
| 6036-6044 | 9 img | Approche : les deux persos foncent l'un vers l'autre. La caméra **pousse** (zoom avant ~×1,3), sol penché |
| 6045 | 1 | **BLANC TOTAL** |
| 6046-6048 | 3 | **NOIR + balafre blanche en biseau**, forme changée à chaque image (blanc 17 %, 6 %, 35 % de l'écran) |
| 6049 | 1 | **TGP macro** du point de contact (gros pixels, ×30+) |
| 6050-6051 | 2-3 | **Anneau de choc** cyan/blanc autour du contact |
| 6052-6056 | 5 | **Boule de lumière blanche** qui grossit et envahit tout (luminosité moyenne 200 → 245) |
| 6057-6067+ | ~20 | Retour en **plan large** : persos au centre, **rayons blancs radiaux** devant le décor, poussière crème, tremblement ±18 px@480 (3,75 % h) alterné qui décroît |

### 4.3 Gros coup n°2 : le COUP DE POING avec arrêt sur image (6:26.7-6:28.2, images 11600-11647, `06_…`)
| Images | Durée | Contenu |
|---|---|---|
| 11600-11602 | 3 | Anticipation : le perso visé est immobile (image fixe) |
| 11603-11604 | 2 | Le bras entre dans le champ, contact + petit zoom (TGP) |
| 11605 | 1 | **BLANC TOTAL** |
| 11606-11607 | 2 | **GRIS + étoile en X + arc**, puis gris foncé + étoile |
| 11608-11620 | **13** | **ARRÊT SUR IMAGE** en TGP : l'**éclat blanc/orange est DERRIÈRE le perso**. **Tremblement en diagonale** (x et y de signes opposés), alterné à chaque image : ±28 px@480 vertical (**5,8 % h**, ±63 px@1080) / ±14 px horizontal, qui **décroît linéairement** jusqu'à ±12 / ±6 (vérifié par corrélation de phase) |
| 11621 | 1 | **BLANC TOTAL** |
| 11622-11631 | 10 | Projection : le perso part en arrière, éclats orange **dans le sens du coup**, éclairs bleus, poussière |
| 11632-11639 | 8 | **Plan large** : le perso s'envole au loin dans la forêt |
| 11640 / 11641 / 11642 | 3 | **NOIR + éclat**, **BLANC**, **NOIR + éclat** |
| 11643-11647+ | 5+ | Faisceau cyan, le perso en **silhouette noire aplat** dedans, **rayons radiaux** blancs |

### 4.4 Gros coup n°3 : le moment NOIR ET BLANC (7:03.9-7:06.8, images 12712-12803, `07_coup3_noir_et_blanc.jpg`)
| Images | Durée | Contenu |
|---|---|---|
| 12712-12722 | 11 | Piqué en aura rouge, traînées horizontales, ciel violet, contact |
| 12723-12725 | 3 | **NOIR + éclats blancs verticaux**, forme différente à chaque image |
| 12726-12732 | 7 | **La couleur revient puis se vide** : saturation moyenne **70 → 38 → 22 → 12,5 → 7 → 5 → 2** (÷1,8 par image) pendant que la luminosité **monte de 120 à 233** : fondu vers un N&B très clair (vérifié) |
| 12733-12764 | ~33 | **Plan large N&B high-key** : fond **#FFFFFF**, persos en gris (#222121 à #B4B3B4), **anneau de choc gris** au sol qui s'élargit et pâlit, lignes verticales grises sur les bords |
| 12765-12802 | ~38 | **TGP en N&B** (le poing, gros pixels) |
| 12803 | — | **Coupe franche vers la couleur** (étoile blanche sur fond sombre) |

Usage : **un seul par film, au coup décisif**. Notre ancien Grand Raid avait eu la bonne idée (10:22) : c'est ce moment-là, en mieux.

### 4.5 Coup bonus : la recette la plus complète (2:17.1-2:18.2, images 4114-4145, `20_…`)
1 img de contact → **1 BLANC** → **2 img NOIR** (la trajectoire du coup en blanc, puis une étoile au point d'impact) → **5 img
boule blanche** qui se dissout dans des rayons blancs/jaunes (luminosité 250 → 150) → **14 img d'ARRÊT SUR IMAGE** en GP serré,
rayons radiaux **qui tournent** derrière, couleurs un peu décalées (cyan/magenta) → **1 BLANC** → **3 img NOIR** : cône blanc
depuis le haut, les 2 persos en silhouettes noires aplat → **sphère de choc blanche translucide** en plan moyen.
**Total : 27 img (0,9 s) pour UN coup.**

### 4.6 Gabarit pour le moteur (gros coup)
```
-9..-1  approche : zoom avant x1,2-1,3, persos qui se rapprochent (pas de pause)
 0      contact réel (au pixel) : 1-2 img, plan serré
+1      BLANC TOTAL (1 img)
+2..+4  NOIR + forme blanche (1 ou 3 img, forme redessinée à chaque image)  OU  GRIS + étoile X (1-2 img)
+5..+18 ARRÊT SUR IMAGE 13-14 img en GP/TGP : éclat/rayons DERRIÈRE le perso, tremblement diagonal décroissant
+19     BLANC TOTAL (1 img)
+20..   projection 8-10 img (éclats dans le sens du coup) puis plan large 8-20 img (rayons, poussière, anneau au sol)
```
Fréquence observée (2:00-4:00) : **un gros coup toutes les ~30-40 s** (2:17, 2:26, 3:21…). Entre deux, des **coups « moyens »** (1 blanc + 1-2 gris étoile en X,
ou 1 noir + éclat) toutes les 1-3 s dans les échanges. Pas d'arrêt sur image sur les petits coups.

---

## 5. TREMBLEMENTS (`19_tremblements_mesures.jpg`, mesurés par corrélation de phase)

**Forme commune** : décalage **alterné d'une image à l'autre**, pas du bruit au hasard. L'horizontal change de signe à **chaque
image**. Le vertical change souvent toutes les **2 images** (la caméra parcourt les coins d'un carré en 4 images) ou en même
temps que l'horizontal mais de signe opposé (tremblement en **diagonale**, sur les arrêts sur image).
```
dx(n) = A(n) * sx * (-1)^n
dy(n) = A(n) * sy * (-1)^(n//2)      # ou -(−1)^n pour la diagonale
```
| Profil | Où | Amplitude A (px@480 → % h → px@1080) | Durée / loi |
|---|---|---|---|
| **Crescendo** | Charge avant l'explosion finale (11:42) | ±10 → ±40 (2 % → 8 % h ; ±22 → ±90), puis un dernier pic à 85 px@480 | 36 img, croissance ~linéaire, pic sur l'image juste avant le blanc |
| **Amorti linéaire** | Explosion établie (11:44) | ±24 → ±4 (5 % → 0,8 % h ; ±54 → ±9) | 48 img, **relance** à +40 img (nouvelle déflagration) |
| **Arrêt sur image** | Coup de poing (6:26.9) | vertical ±28 → ±12 (5,8 → 2,5 % h), horizontal ±14 → ±6 | 13 img, décroissance linéaire, diagonale |
| **Amorti puis arrêt net** | Après le souffle de fumée (1:32.3) | ±18-36 → 0 | ~24 img, puis immobile |
| **Constant** | Aura cyan active (5:15) | ±13 (2,7 % h ; ±29) | tant que l'aura brûle, pas d'amorti |
| **Aucun** | Charge aux éclairs (4:55) | 0 (seulement un panoramique de 0,6 px/img) | ce sont les éclairs qui font vibrer l'image |

Règles : le tremblement **commence sur l'image d'impact** (pas avant). Les amplitudes sont **grandes** (2,5-8 % de la hauteur,
bien plus que ce qu'on ose d'habitude). Elles ne durent **jamais plus de ~1,5 s** sauf pendant une aura.

---

## 6. CAMÉRA

### 6.1 Ce que fait la caméra pendant les 2 minutes de combat (2:00-4:00, 117 plans de ≥ 8 img, estimation automatique)
| Mouvement dominant dans le plan | Part des plans |
|---|---|
| Tremblement (impact en cours) | 28 % |
| **Zoom avant** (poussée) | 26 %, facteur médian **×1,3** (p25-p75 ×1,14-×1,77) en ~30 img, **≈ +0,9 %/img** |
| **Zoom arrière** (recul quand les persos se séparent ou quand un perso est projeté) | 20 %, facteur médian **×0,73** (p25-p75 ×0,49-×0,83) en ~21 img, **≈ −1,8 %/img** |
| Dérive lente (pan/tilt) | 9 % |
| Panoramique rapide / suivi d'un perso projeté | 3 % |
| **Fixe** | **7 %** seulement |

Translation médiane : **0,43 % de la largeur par image** (≈ 8 px/img à 1080p) ; quart le plus rapide > 1,4 %/img.
(Ce sont des ordres de grandeur : les persos et les effets gênent la mesure.)

### 6.2 Les mouvements types (recettes)
- **Crash zoom de révélation** : ×2,27 en 10 img (smoothstep), puis ease-out et poussée lente (§2).
- **Poussée continue** : +0,2 %/img (+6 %/s), linéaire, sur les plans de tension et de dialogue.
- **Zoom d'impact** : sur le contact, petit zoom avant de 1-2 img juste avant le blanc (≈ ×1,1-1,2), puis coupe.
- **Recul** : ×0,5-0,8 en 15-30 img (ease-out) quand un perso est projeté. La caméra le suit (panoramique filé + traînée).
- **Dérive de dialogue** : 0,35 px@480/img (0,07 % h/img), à peine visible, mais l'image n'est jamais morte.
- **Plan penché** (roulis 10-15° ≈) sur les approches en course (images 6036-6044) : le sol est en diagonale.
- **Parallaxe du 1er plan** : herbe/feuilles floues qui passent devant pendant les mouvements (crash zoom, travellings).
- **Montée en puissance** : caméra quasi fixe ; c'est le **montage** (TGP de détails) qui crée la tension (§7).

---

## 7. MONTÉES EN PUISSANCE (`08_…`, `09_…`, `10_…`, `21_reflet_oeil.jpg`)

### 7.1 Éclairs (Evan, 4:55.0-4:59.7) : un montage de détails
Montage : **PL 10 img** (perso accroupi) → **TGP chaussures 44 img** (lueur cyan au sol) → **TGP dos 42 img** → **PM 13 img**
→ **reflet dans l'œil 13 img** → **TGP visage 13 img** → il bondit.
- **Éclairs** : arcs blancs **#E6F8FD** à halo cyan (#1E8BC3 → #73DFB5 sur le sol). **Clignotement régulier 2 img ON / 2 img
  OFF** (parfois 3 ON). Forme **redessinée à chaque allumage**, partant du perso vers l'extérieur, longueur **30-100 % de la
  largeur**. Devant ET derrière le perso.
- Pas de tremblement (§5) : les éclairs suffisent à faire vibrer l'image.

### 7.2 Le reflet dans l'œil (« ting »), juste avant d'attaquer (8959)
TGP visage (×17). **1 img pic** : point blanc pur **#FFFFFF** sur l'œil + **traînée horizontale anamorphique** (bleu clair
**#C2E3E9** → **#2157D9** → transparent), **~70 % de la largeur**, 6-8 px@480 d'épaisseur, + **lignes radiales blanches fines**
sur toute l'image. **3 img** : la traînée raccourcit, le halo bleu reste. **2 img** : halo seul. Fin.
Pour nous : halo rose pour Luna, rouge pour Ashura, cyan pour Evan. Moteur : `fx flare` + `lines_r`.

### 7.3 Aura ROUGE (Ashura, 4:41.0-4:47.4)
1. **Silhouette sombre qui sort d'un mur de fumée** grise **#383634** (45 img).
2. **Implosion 25 img** : lignes rouges qui **CONVERGENT** vers le perso + un anneau fin, éclat étoile rose/blanc au centre.
3. **8 img de calme** (la silhouette seule).
4. **1 img NOIR + pic blanc vertical**, **1 img cône blanc** avec la silhouette en négatif.
5. **Explosion d'aura 30 img** : flamme verticale (cœur blanc **#FDE0E0**, corps **#F72612**, bord **#8A170B**), lignes radiales
   blanches, la fumée est **soufflée vers les bords**, tremblement alterné ±13 → ±5 px@480.
6. **PM avec le sprite TEINTÉ rouge** (multiplication) + étincelles électriques, lueur rouge au sol.
7. **TGP visage 28 img** : les yeux s'ouvrent.

### 7.4 Aura CYAN (Evan, 5:12.0-5:16.7)
**1 img BLANC** → **3 img NOIR** avec la silhouette en négatif (perso noir dans un cône blanc) → le sprite devient un **APLAT cyan**
(**#07DEFE**, ombres **#0991F2 / #04355F**, yeux blancs **#E0FAFE**), flammes bleues qui montent, anneau de poussière crème au
sol, **stries verticales sombres** dans le fond, éclairs blancs → départ : noir / blanc / noir (1+1+1 img), **faisceau cyan** +
lignes radiales → plan large : **colonne de lumière fine** qui monte → **TGP plein écran de l'aura** avec les yeux blancs,
**tremblement constant ±13 px@480** tant que l'aura est active.

**Pour nous** : la « forme super » d'Evan et la montée de rage d'Ashura/Luna suivent ce schéma. Chacun garde sa couleur d'aura
(doc 02). Erzo : aura de **force** (poussière, sol qui se fissure), pas de vol.

---

## 8. EXPLOSIONS (`13_…`, `11_…`, `12_…`)

### 8.1 Explosion « standard » répétable (missiles en forêt, 4:33.5-4:36.9)
```
2 img   NOIR #000000 + forme de l'objet en blanc pur
1-2 img sphère blanche (halo radial) + boule de feu
4-8 img feu en GROSSES particules pixel orange/jaune (#F4900F, #FDD655, #E97708), rayons blancs radiaux DERRIÈRE
25-30   le feu devient fumée grise (#383634 -> #594D2E) avec des braises orange qui s'éteignent ; tremblement alterné
```
La 2e explosion arrive **16 img après** la 1re (rafale). Juste avant : vue subjective du missile + **TGP réaction (2 img)**.

### 8.2 Explosion ÉNORME (finale, 11:42.0-11:52, images 21060-21360)
| Phase | Durée | Contenu |
|---|---|---|
| Charge | 36 img | TGP des 2 persos face à face, lignes de vitesse, **tremblement CROISSANT** (§5) |
| Flash | 1 img | **BLANC TOTAL** |
| Strobe | 7 img | N&B seuillé, **toutes différentes** (croix d'étoiles, lignes radiales, aplats), un **trait jaune** horizontal |
| | 1 img | **Inversé** bleu/noir |
| | 2 img | **Postérisé** jaune #FFF02A / blanc / rouge #B80000 |
| Boule | 5 img | Boule blanche + rayons jaunes sur fond rouge sombre, 1 img à bord noir, 3 img surexposées |
| Boule de feu | 30 img | Sur le paysage (luminosité 230 → 180), **rayons blancs radiaux**, tremblement ±24 px@480 amorti |
| Nuage | 30 img | Nuage brun-orange, fumée grise qui monte, les rayons s'estompent |
| Sortie | ~25 img | **Traînées dorées des 2 persos qui jaillissent du nuage** (on lit qu'ils s'en sortent) |
| Plan large | 150+ img | Petit nuage gris **#383634-#5F5F5F** au-dessus des collines, carton de fin |

Calques : décor < nuage < rayons < traînées des persos (**devant tout**).

### 8.3 Le fondu au blanc LONG (transition de séquence, 7:38-7:46, images 13740-13980)
Choc d'énergie magenta/blanc plein écran → l'image **blanchit progressivement en ~120 img (4 s)** → **blanc pur tenu ~110 img
(3,7 s)** → l'image suivante (nouvelle séquence) **revient par fondu depuis le blanc en ~25 img**. C'est le seul blanc qui dure :
il sert de **ponctuation** entre deux actes. À utiliser 1-2 fois dans le film, pas plus.

---

## 9. FONDS DE VITESSE ET LIGNES (`14_fond_trainees_vitesse.jpg`, `27_lignes_vitesse_concentration_rayons.jpg`)

### 9.1 Fond de TRAÎNÉES bleues (3:29.5-3:34.1, images 6286-6424)
1. Un perso **flou** (flou de mouvement) passe au 1er plan **3 fois, toutes les ~8 img**.
2. Le décor **s'étire horizontalement et blanchit** en ~20 img.
3. Fond **100 % traînées** : lignes horizontales de **2-13 px@480 d'épaisseur** et **30-180+ px de long**. Palette
   **#0187FB / #03ACFC / #0ACDFD / #25E6FE / #58EBFE / #A2F4FE** + blanc. **Défilement ~80 px@480/img vers la gauche
   (9 % de la largeur par image)**.
4. Une **bande d'herbe floue reste en bas** (repère du sol).
5. Les persos sont **nets PAR-DESSUS** (pas de flou sur eux), en PL puis en GP.
Lisibilité : persos bleu foncé/gris sur fond cyan clair → contraste de valeur. Pour un perso clair, prendre des traînées
sombres, ou une autre teinte (orange pour Ashura, rose pour Luna).

### 9.2 Les familles de lignes
| Lignes | Calque | Dessin | Animation |
|---|---|---|---|
| **Vitesse horizontales** | décor < **lignes** < persos | blanches, 2-6 px@480 d'épaisseur, 10-200 px de long ; le décor est aussi flouté dans le sens du mouvement | **redessinées à chaque image** (recouvrement d'une image à l'autre 0-25 %) : c'est le scintillement qui donne la vitesse |
| **Radiales fines** (concentration en plan large) | par-dessus tout, **trou au centre** sur le perso | blanches, convergent vers un perso minuscule au loin | redessinées à chaque image |
| **Concentration verticales** | par-dessus | vertes ou blanches, depuis le haut, perso au centre | idem |
| **Rayons d'impact** (larges) | décor < **rayons** < persos < éclat blanc | blancs, larges, depuis le point d'impact, 10-20 img | **restent en place** et s'estompent (recouvrement 30-60 %) ; ceux de l'arrêt sur image **tournent** lentement |
| **Traînées colorées** (flou de mouvement d'un perso) | devant | rouge/cyan selon l'aura | suivent le perso |

Couleurs : blanc **#FFFFFF** à 60-100 % d'opacité, ou la couleur de l'aura (cyan **#25E6FE**, rouge **#F72612**, jaune **#FFF02A**).
**Les lignes ne couvrent jamais le visage.** Moteur : `lines_d` (horizontales), `lines_r` (radiales/concentration), `rays`.

---

## 10. TRANSFORMATION (9:05.0-9:19.9, `16_transformation_blanc_dore.jpg`)

**Partie 1 (émeraudes)** : 7 émeraudes **tournent autour du duo en GP**, une partie **DEVANT** les persos et une partie **DERRIÈRE**
(2 calques, ordre qui change selon l'angle) → les mains se rejoignent (contact) → **1 img NOIR + pic blanc**, **3 img N&B seuillé**
→ coupe sur les **formes dorées**, les émeraudes continuent de tourner (26 img).

**Partie 2 (la vraie révélation)** :
| Étape | Durée | Recette |
|---|---|---|
| Travelling avant entre les jambes de l'ennemi | ~16 img | le méchant en amorce sombre, au fond la lueur |
| **Colonne de lumière jaune** au sol | **18 img** | **#F3DC16 / #FDF29D**, elle monte en **accélérant** (luminosité moyenne de l'image 65 → 224), poussière soufflée |
| **BLANC TOTAL** | **7 img** | #FFFFFF (le seul blanc de plus d'1 img dans un combat) |
| Fondu depuis le blanc | **4 img** | |
| **Formes dorées** | ~70 img | **#FFE10B, #FEEB69**, ombres **#ED7E0C, #84440F**, dans un halo blanc-jaune, **caméra fixe** |
| 2e pulsation blanche | 5 img | |
| Fondu au noir | 17 img | |

Pour nous : **Evan doré** quand Hanane lui rend la propriété. Même recette. Le blanc de 7 img est réservé à ce moment.

---

## 11. ÉCRAN PARTAGÉ (3:15.7-3:20.0, 129 img = 4,3 s, `17_ecran_partage.jpg`)
- **Trait noir #000000 de 7-8 px@480 (1,6 % h ; 16-18 px@1080)** qui va de **(399, 0) à (457, 480)** : **incliné de ~7°**
  par rapport à la verticale, il coupe l'écran presque au milieu (case gauche **47-53 %** de la largeur).
- Chaque case est **un plan indépendant** avec son propre défilement (persos en PM, **50-60 % h**). Ashura à gauche regarde à
  droite, Metallix à droite regarde à gauche : **ils se font face à travers le trait**.
- **Entrée** : la case droite continue le plan précédent ; la case gauche apparaît **en blanc 1 img**, puis montre son décor
  vide, puis le perso entre.
- **Sortie** : les persos **quittent leur case** (par le bas, par le côté), **~20 img de cases vides**, puis coupe plein écran.
- Usage : face-à-face avant un choc, deux persos qui foncent l'un vers l'autre. Moteur : « Écran partagé » dans `render.py`.

---

## 12. BOÎTES DE DIALOGUE ET MONTAGE DU DIALOGUE (`15_…`, `25_…`, `31_montage_dialogue.jpg`)

### 12.1 Boîte des HÉROS « style Persona » (1:40.0)
| Élément | Position / taille (480p → %) | Recette |
|---|---|---|
| **Portrait** | x 37-275, y 275-480 (4-32 % l, 57-100 % h) | Buste du perso en GRAND, **coupé par le bas de l'écran**, contour noir épais + une **copie sombre décalée** derrière (ombre bleu nuit) |
| **Étiquette du nom** | 150×50 px (x 287-437, y 322-372) | Parallélogramme **BLANC** incliné d'environ **−15°** (monte vers la droite), nom en capitales noires grasses (~14 px), contour noir |
| **Bulle** | x 250-745 (29-87 % l), y 355-465 (74-97 % h) | Polygone **NOIR** irrégulier, contour **blanc 3 px**, bord haut incliné −3° et bord bas +5° (s'évase vers la droite), **pointe dentelée** côté portrait |
| Indicateur | à droite | Triangle blanc (« suite ») |
| Texte | dans la bulle | Blanc sans empattement, ~14 px (2,9 % h) |
| **Animation** | | Apparition : fondu + léger glissement en **4-5 img**. Texte en **machine à écrire ~1 caractère/img** (30 car/s), pause de **~9 img après une virgule**, **~12 img après « ! »**. Tenue après la fin du texte : **45-48 img** (1,5-1,6 s). Changement d'orateur : nouvelle boîte en **3 img**, le texte repart de zéro. Une réplique dure ≈ 4,3 s |

### 12.2 Boîte du MÉCHANT : un rectangle « pixel », l'opposé de celle des héros (1:26.7 et 11:20.0)
Rectangle **NOIR #000000**, bord **BLANC de 4-7 px@480** entouré d'un **liseré noir de 3-7 px** (lisible sur n'importe quel fond),
x 69-553 / y 363-471 (**57 % × 22 % de l'écran**), en bas à **gauche**. Portrait du méchant **en bas à droite**, qui chevauche le cadre.
Onglet du nom : **blanc 170×30 px**, posé sur le bord haut côté droit, texte noir pixel en capitales. Avant la révélation, le nom est
**« ??????? »** et le portrait est une **silhouette noire aux yeux rouges** : l'identité cachée fait partie du suspense.
Texte : police pixel à chasse fixe, blanche, capitales ~11 px (2,3 % h), interligne 20 px, 3 lignes max, aligné à gauche.
Petit coin blanc en bas à droite = fin de réplique.

### 12.3 Comment on monte un dialogue (8:23-8:52, `31_montage_dialogue.jpg`)
- Plans de **38 à 147 img** ; **plan médian ≈ 49 img (1,6 s)** dans la minute 8, contre ~14 img en combat.
- **La réplique dure plus longtemps que le plan** : on change de plan **sous la même réplique** (contre-champ, réaction, TGP d'un
  détail comme une main, ou **insert de ce dont le perso parle** : ses amis menacés, l'émeraude).
- Le perso qui parle **n'est pas toujours à l'image** (son portrait est dans la boîte).
- Valeurs : GP et TGP surtout, PM pour les entrées. Persos de nuit éclairés, détachés par une lueur.

### 12.4 Adaptation (nos règles priment)
- Le film garde les **sous-titres « Nom: texte »** de l'utilisateur (gros, couleur du perso, contour : doc 02). Pas de boîtes Persona
  pour les héros. On reprend le **découpage** : un plan nouveau toutes les **1,5-3 s** pendant une longue réplique, avec
  contre-champs, réactions et inserts.
- Seul **Metallix** peut avoir une boîte à lui, rigide et « machine » (boîte de terminal ou de bot Discord, police pixel), avec
  « ??????? » avant sa révélation. Texte à **≥ 5 % h** (la source à 2,3 % est trop petite pour nous).

---

## 13. VALEURS DE PLAN pendant l'action (`18_valeurs_de_plan.jpg`, `24_montage_2min_valeurs_de_plan.jpg`)

Mesure sur **2:00-4:00** (3 600 img) : **158 segments = 146 plans + 10 groupes d'images d'impact + 1 écran partagé + 1 scanner**.

| Valeur | Hauteur du perso à l'écran | ×N source (480p) | **z moteur pour Evan (1080p)** | Nb | Durée médiane (p25-p75) | Part du temps |
|---|---|---|---|---|---|---|
| **Plan large (PL)** | perso entier **5-35 % h** (souvent 9-25 %) | ×1-3 | **z ≈ 2-11** (typique 3-8) | 50 | **23 img = 0,77 s** (12-41) | 41 % |
| **Plan moyen (PM)** | perso entier **40-95 % h** | ×4-12 | **z ≈ 13-31** | 26 | **19 img = 0,63 s** (10-32) | 16 % |
| **Gros plan (GP)** | coupé à la taille ou aux genoux, équivalent **100-130 % h** | ×11-13 | **z ≈ 33-43** | 45 | **14 img = 0,47 s** (10-25) | 25 % |
| **Très gros plan (TGP)** | un détail remplit l'écran (tête, poing, œil), équivalent **150-250 % h** | ×15-25 (œil : ×25+) | **z ≈ 50-80** | 25 | **13 img = 0,43 s** (6-19) | 10 % |
| Images d'impact | plein écran | — | — | 10 groupes | 5,5 img (4-6) | 2 % |
| Écran partagé / scanner | — | — | — | 1 + 1 | 129 / 87 img | 6 % |

- Plan moyen réel : **23 img** ; médian **16 img (0,53 s)**. Soit **~73 plans/min** pendant le combat.
- **Rafales** de plans courts (≤ 15 img) : souvent 1-3 plans, jusqu'à 7 de suite. Puis une **respiration** (29 plans de 40 à
  129 img, en général un PL). Alternance : **rafale de 0,5-2 s → respiration de 1,3-4 s**.
- **42 % des coupes gardent la même valeur** (on change d'angle, pas d'échelle). Enchaînements fréquents : PL→PL, GP→GP,
  PM→PL, PL→GP, PL→TGP. Après une image d'impact : GP (5/10) ou PL (3/10).
- Le **PL est surtout un plan de mouvement** (course, projection, explosion) ; les **GP/TGP portent les coups et les réactions**.
- Comparaison avec le moteur : le README propose « z ≈ 4 PL, 6-8 PM, 13-18 GP dialogue, 30-40 TGP ». C'est **un cran plus large
  que MunkyBoi**. Pour atteindre ce niveau : **PM z 13-20, GP z 33-43, TGP z 50-80** pour Evan (Metallix : diviser par 1,6).
  À z 50+, un pixel de sprite fait 50 px à l'écran : c'est voulu (« gros pixels »). Toujours en plus proche voisin.

---

## 14. DÉCORS PEINTS : palette et composition (`22_decors_calques_palette.jpg`, `23_decors_autres_palettes.jpg`)

### 14.1 L'ouverture (0:12.7) : 5 calques et un flou de profondeur
Netteté mesurée par la variance du laplacien : 0-15 = très flou, 100-600 = net.
| Calque | Bande (y en % h) | Netteté | Palette mesurée (k-moyennes) |
|---|---|---|---|
| **Ciel peint** (coucher de soleil, soleil éblouissant, gros nuages) | 0-52 % | **3** (très flou) | **#FEF7E8** (soleil) · **#F9CBB9** · **#DCA897** · **#B98292** · **#785E87** · **#443E7A** (bleu-violet des bords) |
| **Collines boisées** | 53-77 % | 7-12 (flou) | **#887B94** (brume) · **#6C802B** · **#4A621D** · **#243D0F** |
| **Rangée de sapins pixel art** | 78-85 % | **230 (net)** | **#549514** · **#3D750E** · **#30540C** · **#203207** |
| **Sol d'herbe** (+ **1er plan flou** : feuilles, herbes hautes) | 85-100 % | net (sol), très flou (1er plan) | **#7BA62E** · **#608924** · **#354E14** · **#2B460E** · **#112703** |

### 14.2 La plaine du combat (3:09.0) : le décor de base
| Calque | Bande | Palette |
|---|---|---|
| Ciel crépuscule (flou) | 0-25 % | **#CDA2A4** · **#9B7589** · **#6D5984** · **#424485** |
| Collines (flou moyen) | 25-39 % | **#4F5777** (brume) · **#435D15** · **#22400B** · **#052203** |
| Sapins pixel (nets) + bande sombre à leur pied | 39-52 % | **#3D7D08** · **#245505** · **#161F05** |
| Herbe plate (dégradé léger, nette) | 53-100 % | **#699226** · **#537C24** · **#4B751D** · **#436C17** |

### 14.3 Les autres décors
| Décor | Palette (part de surface) | Remarque |
|---|---|---|
| Forêt de nuit (5:53) | #010301 38 % · #040F02 18 % · #273F12 14 % · #121805 · #365214 · #1C2D0D | Fond quasi noir, troncs bruns, **sol vert sombre** sous les persos |
| Forêt de nuit, sol | #070703 49 % · #32270B 26 % · #43631F 12 % · #9C9F93 (poussière) · #021593 / #33BDEF (perso) | Cratère noir au sol |
| Cratère au crépuscule (1:33) | #755A24 25 % (terre) · #9C7D79 18 % · #2D3B10 · #E6B292 · #EEE6C7 · #41457C | Terre brune + herbe + 1er plan flou |
| Ciel violet orageux (4:16) | #1E1472 27 % · #162293 26 % · #52298A 26 % · #9952B3 · #2E4514 · #CDCBE6 | Derrière un TGP |
| Fond de lave (8:05) | #C76609 21 % · #F88F1B 19 % · #F66D07 19 % · #8D4405 · #542902 · #FFDB13 | |
| Forêt vue de haut au crépuscule (9:56) | #082502 24 % · #405B13 23 % · #C79D90 17 % · #3B397B · #70587F · #B17282 | |

### 14.4 Règles de composition
1. **Seul le plan du perso est net** (sapins + sol). Tout ce qui est devant (1er plan) ou derrière (collines, ciel) est flou.
   Le flou augmente avec la distance : ciel ≫ collines > sapins (nets).
2. **Horizon bas en plan large** (sapins à 78-85 % h à l'ouverture) : le ciel occupe la moitié de l'image. En combat, **horizon
   haut** (sapins à 39-52 % h) : le sol vert sert de fond uni aux persos.
3. **Rangée de sapins en pixel art** : c'est le seul élément « pixel » du décor. Il fait le lien avec les sprites.
4. **Lumière** : le soleil derrière les collines, halo rose/crème. Les persos ne sont pas éclairés par le décor, mais ont une
   **ombre ovale au sol** (#2E4910 = l'herbe × 0,55), même en saut.
5. **1er plan flou** (touffes d'herbe, feuilles) dans les coins bas, qui défile plus vite que le sol : **profondeur** et cadre.
Moteur : `backdrop.py` fait déjà ciel/collines/sapins/sol. Reprendre ces palettes et ces bandes, et ajouter le calque du 1er plan flou.

---

## 15. LISIBILITÉ : comment les persos restent détachés du fond (`26_lisibilite.jpg`)

1. **Le perso est toujours la seule chose nette à sa profondeur.** Le décor derrière est flou.
2. **Contour noir** sur tous les sprites (1 px de sprite = 4-5 px écran en PM) + **ombre ovale** au sol.
3. **Contraste de TEINTE** : persos saturés (bleu, rouge, noir) sur des décors **verts/roses/violets moins saturés**.
4. **Quand le fond devient vif** (traînées, aura, lave, blanc), **le perso passe en valeur opposée** : foncé sur clair (traînées
   cyan), aplat clair sur sombre (aura cyan #07DEFE), **silhouette noire sur blanc** (faisceau, cône), gris sur blanc (N&B high-key).
5. **La nuit n'est jamais noire sous le perso** : sol vert moyen, ou **lueur colorée** au sol (aura).
6. **Aucune scène rouge ou noire ne dure** : scanner ≤ 4,6 s, ≤ 8 % d'images rouges par minute, luminosité moyenne ≥ 47/255
   même la nuit. On revient toujours à un décor coloré.
7. Les **effets « derrière »** (éclat de l'arrêt sur image, rayons d'impact, aura arrière) **encadrent** le perso au lieu de le couvrir.

---

## 16. ORDRE DES CALQUES (synthèse, du fond vers l'avant)

```
 1  ciel peint (très flou)
 2  collines (flou moyen) + brume
 3  sapins pixel art (nets)                      <- même netteté que les persos
 4  sol (net) + marques (brûlures, cratère, fissures)
 5  ombres ovales des persos
 6  effets DERRIÈRE : rayons d'impact larges, éclat blanc/orange de l'arrêt sur image, partie arrière de l'aura,
    lignes de vitesse horizontales, émeraudes/objets « derrière »
 7  PERSOS (nets, contour noir)
 8  effets DEVANT : petits éclats d'impact (dans le sens du coup), étincelles, éclairs, partie avant de l'aura,
    traînées des persos, émeraudes/objets « devant », fumée qui passe devant
 9  1er plan flou (herbe, feuilles), défile plus vite
10  lignes de concentration / radiales (avec un trou sur le perso)
11  images d'impact plein écran (blanc, noir+forme, gris étoile, N&B) : elles REMPLACENT 1-10
12  HUD scanner / boîte de Metallix / sous-titres « Nom: texte » (jamais masqués)
```
Le tremblement s'applique à 1-10 (la caméra), **jamais** aux sous-titres ni au HUD.

---

## 17. Fiabilité des mesures

- **Vérifié deux fois** (deux méthodes ou deux passes indépendantes) : numéros des images d'impact (blanc/noir) ; courbe du crash
  zoom (taille des pixels du sprite, et appariement de points image à image : ×2,26 en 10 img, ×2,52 puis ×2,90 au bout de 2,8 s) ;
  désaturation du coup n°3 ; tremblement de l'arrêt sur image (corrélation de phase) ; montée des yeux ; visière du scanner
  (16 → 37 px) ; couleurs des cadres de visée (#BE0F00, bord #FFF9F0) ; découpage des plans 2:00-4:00 (contrôlé à l'œil sur
  2:00-2:04 et 2:20-2:30).
- **Corrigé par rapport à une première passe** : l'impact de la révélation est **1 img BLANC (2763) puis 1 img N&B (2764)**, et non
  « N&B puis gris uni ». La silhouette noire aux yeux rouges dans la boîte « ??????? » est **le portrait du méchant**, pas un héros.
- **Ordres de grandeur** : statistiques de mouvement de caméra (§6.1, estimation automatique gênée par les persos), période des
  lignes de balayage (≈ 3 px@480), couleurs de la fumée.

---

## 18. Index des images (`analysis/stills/munkyboi/`)

| Fichier | Contenu |
|---|---|
| `00_planche_contact_complete.jpg` | Toute la vidéo, 1 image / 4 s |
| `01_arrivee_metallix_etapes.jpg` | L'arrivée de Metallix en 12 étapes, durées |
| `02_scanner_hud_annote.jpg` | Le HUD du scanner annoté (positions, couleurs) |
| `03_scanner_variantes.jpg` | Les 6 variantes du scanner |
| `04_revelation_souffle_crash_zoom.jpg` | Blanc + N&B + souffle + crash zoom image par image, échelles |
| `05_coup1_choc_blanc_noir.jpg` | Gros coup n°1 (choc) image par image |
| `06_coup2_poing_arret_sur_image.jpg` | Gros coup n°2 (coup de poing + arrêt sur image) image par image |
| `07_coup3_noir_et_blanc.jpg` | Gros coup n°3 (désaturation → N&B high-key) |
| `08_puissance_eclairs.jpg` | Montée en puissance aux éclairs (2 ON / 2 OFF) |
| `09_puissance_aura_rouge.jpg` | Aura rouge : implosion → noir → explosion d'aura |
| `10_puissance_aura_cyan.jpg` | Aura cyan : blanc → négatif → aplat cyan |
| `11_explosion_flash_image_par_image.jpg` | Explosion énorme : le flash image par image |
| `12_explosion_deroule.jpg` | Explosion énorme : déroulé complet |
| `13_explosion_missiles_foret.jpg` | Explosion « standard » répétable |
| `14_fond_trainees_vitesse.jpg` | Fond de traînées de vitesse bleues |
| `15_boite_dialogue_annotee.jpg` | Boîte de dialogue des héros annotée + apparition |
| `16_transformation_blanc_dore.jpg` | Transformation : émeraudes, colonne, blanc 7 img, formes dorées |
| `17_ecran_partage.jpg` | Écran partagé (géométrie, entrée, sortie) |
| `18_valeurs_de_plan.jpg` | Exemples de PL / PM / GP / TGP avec hauteurs |
| `19_tremblements_mesures.jpg` | 4 profils de tremblement mesurés |
| `20_coup_bonus_recette_complete.jpg` | Le coup le plus complet (27 img) |
| `21_reflet_oeil.jpg` | Reflet dans l'œil avant l'attaque |
| `22_decors_calques_palette.jpg` | Décors : calques, palettes, netteté |
| `23_decors_autres_palettes.jpg` | Palettes des autres décors |
| `24_montage_2min_valeurs_de_plan.jpg` | Graphique : valeur de chaque plan sur 2 min |
| `25_boite_dialogue_mechant.jpg` | Boîte du méchant (« ??????? » puis nom) |
| `26_lisibilite.jpg` | 9 exemples de lisibilité |
| `27_lignes_vitesse_concentration_rayons.jpg` | Catalogue des lignes et rayons, calques |
| `28_yeux_et_cadres_de_visee_image_par_image.jpg` | Allumage des yeux + cadres de visée image par image |
| `29_courbe_crash_zoom.jpg` | Courbe mesurée du crash zoom + modèle |
| `30_catalogue_images_impact.jpg` | Les 16 types d'images d'impact + statistiques |
| `31_montage_dialogue.jpg` | Montage d'une scène de dialogue (plans sous la même réplique) |

---

## 19. En une page : ce que le moteur doit savoir faire pour atteindre ce niveau

1. **Images d'impact** : blanc 1 img, noir + forme blanche (1 ou 3 img, forme redessinée), gris + étoile en X, N&B seuillé,
   cône blanc + silhouettes noires, désaturation → N&B high-key. Elles remplacent le plan, sur le bruit d'impact.
2. **Arrêt sur image de 13-14 img** sur les gros coups, avec éclat DERRIÈRE et tremblement diagonal décroissant (5,8 % → 2,5 % h).
3. **Tremblement alterné** (pas aléatoire), 2,5-8 % h, profils crescendo / amorti / constant.
4. **Caméra jamais fixe** (7 % des plans seulement) : poussée +0,2 %/img, zooms ×1,3 en 1 s, reculs ×0,73, crash zoom ×2,27 en 10 img.
5. **Découpage serré** en combat : plan médian 0,5 s, rafales puis respirations, 4 valeurs de plan avec les z du §13.
6. **Vue scanner** complète (§3) avec les textes en français et les rôles à la place des émeraudes, 1-4,5 s.
7. **Auras** : implosion → noir → explosion ; sprite teinté ou en aplat de couleur ; éclairs 2 ON / 2 OFF ; reflet dans l'œil.
8. **Explosions** : noir + forme, boule blanche, feu en grosses particules pixel, fumée grise, braises.
9. **Fonds de traînées** et lignes redessinées à chaque image ; écran partagé incliné de 7°.
10. **Décors à 5 calques** avec flou de profondeur, sapins pixel nets, 1er plan flou, palettes du §14.
11. **Lisibilité** : perso seul net, contour + ombre, valeur opposée au fond, jamais plus de 4,5 s de rouge.
12. **Dialogue** : sous-titres « Nom: texte » (nos règles), découpage de MunkyBoi (plan nouveau toutes les 1,5-3 s, inserts).
