# DECOR2 — décors réalistes, vivants et réactifs du film 2

Fichiers : `engine/decor2.py` (rendu + API), `decor2_lieux.py` (les lieux), `decor2_mat.py` (matières, façades, arbres),
`look2.py` (persos éclairés par le lieu, ombres, étalonnage). Tout est peint PAR LE CODE (aucune image importée), chaque image
est une fonction pure de la liste d'affichage. Contrôle : `python3 -I engine/exemples/decor2_controle.py [nom|reaction|temps]`
→ `out/film2/decors/`.

## 1. Le décor RÉAGIT (scènes et moteur de combat) — sans effet ni erreur si le décor courant n'est pas un décor r2
```python
decor2.choc(D, x, y=0, force=0.5, rayon=None)   # onde : arbres, herbe, drapeaux se couchent puis reviennent ; lampes et néons
                                                # clignotent ; vitres tremblent (éclatent si force >= 0.8) ; poussière soulevée,
                                                # fumées et particules chassées. force 0..1 ; rayon = 120 + 380·force par défaut
decor2.degat(D, x, type, taille=40, y=None, profondeur=0)   # PERSISTANT (jusqu'à repare ou changement de lieu) :
            # 'fissure' | 'cratere' | 'brulure' (au sol, à la profondeur donnée) | 'mur' (trou dans le mur le plus proche
            # derrière x, centré à la hauteur y) | 'vitre' (la fenêtre la plus proche de (x, y) éclate)
decor2.lumiere(D, x, y, couleur='#fff', intensite=1.0, rayon=120, dur=20)   # une attaque / aura éclaire le sol, l'air et les persos proches
decor2.repare(D)                                # efface les dégâts
```
Automatique (lu dans la liste d'affichage) : ombre portée de chaque perso dans le sens de la lumière (elle se détache quand il
saute) + ombre de contact ; poussière sous les pieds d'un perso qui court, dérape ou atterrit ; souffle d'un passage rapide
(> 11 unités/image) ; herbe qui s'écarte sous les pieds ; reflets des persos sur les sols polis ; les marques `D.decal(...)` du
film 1 deviennent des dégâts au sol. Le décor vit sans rien demander : nuages, vent, drapeaux, fumées, lampes, particules.
Le temps du décor suit le ralenti (`D.warp`).

## 2. Poser un décor dans une scène
```python
info = decor2.pose(D, 'cour', lumiere='crepuscule', etat='siege')      # à chaque changement de lieu / lumière / état (à une coupe)
D, S = kit.scene(8.0, vue='r2:cour:siege', lumiere='crepuscule')       # pareil par le kit ('r2:<décor>[:<état>]')
D.bg['mix'] = (decor2.variante('cour', 'rouge', 'siege'), 0.4)         # fondu vers une autre lumière / un autre état (0..1)
```
`pose` installe aussi l'étalonnage + bloom + vignette de la lumière (`D.post`), l'éclairage des sprites (look2) et la veille des
réactions automatiques ; `garde=True` (défaut) conserve les dégâts si on reste dans le même décor. Variante : `r2.<décor>.<lumière>.<état>`.
`decor2.info(décor)` → `dict(x=(xmin, xmax) zone jouable, reperes={…}, murs=[(x0, x1, profondeur, hauteur)], sol, lumieres, etats)`.
Repère : 1 unité = 1 px de sprite (perso ≈ 33) ; **le sol est y = 0** ; profondeur d > 0 = plus loin (comme `a.d`, même caméra
que le moteur, distance 300) ; un étage ≈ 95. Les persos peuvent être envoyés À TRAVERS un mur : `degat(D, x, 'mur', …)` le troue.

## 3. Les lieux (identifiants de `story/film2/structure.md`)
| décor | lumières (1re = défaut) | états | zone x | repères utiles |
|---|---|---|---|---|
| `cour` | jour, crepuscule, rouge (ciel noir strié d'erreurs), dore, aube, nuit, orage (ciel qui s'assombrit) | normal ; dome (quarantaine) ; siege (fumées, feux, vitres brisées) ; ruine (école éventrée, cratères, gravats) ; cratere (ruine + cratère géant en x = 0) ; toit | ±2600 (toit : ±1400) | école x −700..700 à d = 560 (h 300, corps central 352), entrée x = 0, drapeaux ±150, lampadaires tous les 480 (d = 262), pelouse d 300..530, terrain de sport x 900..1500, bâtiments voisins d 640..740 ; toit : garde-corps d = 330, édicule x −620..−420 |
| `ciel` | crepuscule, rouge, dore, aube, jour, nuit | normal ; trouee (zénith ouvert sur l'espace) | infinie (x ET y) | pas de sol (pas d'ombres) : 5 bancs de nuages qui dérivent, îles au loin |
| `espace` | espace, noir | normal ; morts ; boucliers ; relais (tour en x = 0, d = 700) ; profond (aucun sol, très noir, lumières des membres) | infinie | plateforme translucide y = 0 (sauf profond) ; îles-serveurs d 1500..7800 |
| `snowdin` | neige, crepuscule, nuit, rouge | normal ; glitch ; ravage | ±2500 | 10 maisons d 560..620 (voir info), panneau x = −560, lampadaires tous les 600, sapins d = 430 |
| `temple` | jour, dore, crepuscule, nuit, orage, rouge | normal ; simulation (porte explosée, énergie noire, pixels) | ±1800 | porte x = 0 (d = 610, h 330), marches x ±210, mur d'enceinte d = 640 (h 150), cercle gravé (0, d 110), lanternes tous les 400 |
| `ecole_int` | int_neon, int_alarme, int_soir, int_cyan, int_nuit | couloir (boucle 1200) ; salle (anti-raid) | ±2600 ; salle ±1700 | couloir : mur d = 165, plafond 150, portes x = 680 + k·1200 ; salle : mur d = 420, plafond 260, caisson du noyau x = 0 (d = 300), relais x = 380 |
| `usine` | int_nuit, int_alarme, int_cyan, int_neon | capsules ; couloir (boucle 1120) ; relais (noyau en x = 0) | ±2600 | capsules : mur d = 520, plafond 330, « prototype 01 » x = −150, « modèle 02 » x = −50, piliers flous devant ; couloir : mur d = 150, plafond 172, portes blindées tous les 560 |
| `memoire` | noir, espace | normal ; vide (sans cadres) | infinie | miroir noir au sol, cadres de souvenirs flous au loin, petites lumières |
| `reunion` | int_jour, int_soir, int_alarme | normal | ±700 | mur du fond d = 400 (plafond 250) ; table x −200..200 (d 150..270), chaises devant x −150, −50, 150 (d = 128) + chaise vide repoussée x = 60 (d = 95), 4 au fond (d = 285) ; écran géant mural x = 0 (y 80..214) ; poste de Chann x = −540, coin d'Itsu (borne + voyant) x = 540 (d = 300) ; baies vitrées x ±300..±1180 sur la cour |
| `chambre` | matin, nuit (une autre lumière est acceptée : jour → soleil, nuit → lune) | normal (téléphone posé, éteint) ; sonne (écran allumé qui pulse, lueur sur le mur) ; en_main (plus de téléphone sur la table ; la nuit, son écran éclaire l'oreiller) | −780..985 (caméra : centre cx −560..770 à z ≈ 4, sinon on voit le noir hors de la coupe) | maison d'Evan en COUPE latérale, sol commun y = 0, plafond 130 ; murs perpendiculaires (coupe d = −14 devant les persos ; passages y 0..84) ; chambre x −800..−186 (fond d = 60) : commode −758, guitare −709, bureau −615, table de nuit −526..−498 + téléphone (x −503, y 27, d = 34), lit −494..−382 (matelas y = 24 ; couché : x −452, y 22, d = 30 ; chute du lit : x −440, d = 0), fenêtre −470..−370 (y 40..104), armoire −320 ; cloison A x = −179 ; salle de bain −172..128 (fond d = 54) : lavabo −88, miroir −106..−70 (y 38..76), HORLOGE x −40, y 60, r 11 (11 h 50 ; gros plan cx −40, cy 60, z 24), baignoire 8..120 ; cloison B x = 135 ; couloir 142..500 (fond d = 110) : console 200, escalier 270..430 ; entrée 500..1000 : chaussures 629, PORTE x 680..722 (h 86), FENÊTRE juste à côté x 736..806 (appui y 24), portemanteau 870, plante 968 |
| `livre` | sombre (bougie dans le noir ; défaut — decor2 la renomme « orage » : variante `r2.livre.orage.<état>`), blanche (la page blanche éclaire tout, s40) | ferme ; ouvert ; demi (page de droite seule, pendant `ouvre` / `ferme`) | ±560 (le pupitre) | LIVRE POSÉ À PLAT : les pages sont le sol y = 0, dos (reliure) x = 0 ; rectangles au sol (x0, d0, x1, d1), d petit = bas de page côté caméra : `page_d` (14, −24, 226, 136), `page_g` (−226, −24, −14, 136), `double_page` (−226, −24, 226, 136) ; livre fermé x 0..246, d −40..152 (centre x 123) ; persos debout sur les pages d −12..60 (nets), sur le plat fermé d 0..100, devant le livre fermé d ≈ −58 ; bougie (x 310, d 170, flamme h 108), encrier (−305, 60), pile de livres (−430, 205) ; caméras conseillées `reperes['cameras']` / `decor2_lieu_livre.CAMERAS` : plongee, plongee_fermee, page_d, page_g, rasant (à hauteur des persos), large ; encre, aquarelles, portraits, couverture, page qui tourne : § 7 |
| `sommet` | dore (après-midi doré, s14 ; défaut), jour, crepuscule (= le COUCHER de soleil de s15 : passer `'crepuscule'`, car le nom `'coucher'` est un alias général de `dore`) | normal ; dessin (+ dessin du Maître au sol) ; perce (+ rocher 1 troué) ; brise (+ rocher 2 fendu, éclats) — cumulatifs | ±700 (escarpements au-delà, jusqu'à ±2300) | fichier `engine/decor2_lieu_sommet.py` (aides `impact`, `brise_rocher`, `dessine`, `point_dessin`, `etat`) ; plateau de terre jusqu'au bord d = 305 (au-delà mer de nuages, pics enneigés, îles-serveurs dans l'espace) ; PIERRE PLATE x = −300 (face d = 4, largeur 96, dessus y = 13 ; assis/debout dessus : x −300, y 13, d 9) ; dessin du Maître centre (−195, d −18), r 26 + 6 petits (r 7) ; CERCLES d'entraînement centre (260, d 0), r 112 / 80 / 34 ; ROCHERS à traverser x 455 (d 8, 44 × 40) et 575 (d 12, 54 × 47) + parcours x 395, 515, 632, 690 (d 26..50) ; cairn + drapeau (130, d 272) ; herbes au vent derrière la zone de jeu (d ≥ 40) ; caméra z ≥ 0.9 |
| `poppy` | normal (hall pastel éclairé, néons rose et bleu, projecteurs colorés sur les mascottes ; défaut), inquietant (presque toutes les lampes éteintes, flaques de lumière, néons qui grésillent, lettres mortes « BIEN  NUE ! » / « JO ETS », yeux des peluches rouges, peluches éclairées par en dessous + leur ombre géante sur le mur, gyrophares, brume sombre) | normal | −1250..1200 | fichier `engine/decor2_lieu_poppy.py` ; HALL D'USINE DE JOUETS, sol damier poli y = 0, plafond 300, persos d −30..50 (`allee`) ; HALL D'ACCUEIL x < −760 (mur d = 190, devant les tapis) : PORTE D'ENTRÉE x −1068..−932 (centre −1000, h 146 ; un perso qui entre sort à d ≈ 180 puis avance vers d = 0), arche de ballons, néon « BIENVENUE ! », arc-en-ciel, affiches x −1180 et −834, caisses (−1170, d 128) ; PILIER x = −760 (panneau « ATELIER → ») ; GRAND HALL : mur du fond d = 460, coursive y = 160 (d 444) ; MASCOTTES (peluches originales, d = 430, h ≈ 240..300) OURSON x −540, DINO x 190, MOUTON x 600 ; enseigne « LA FABRIQUE À CÂLINS » x −160 (y 188..284) ; machines EMBALLAGE x −160 et REMBOURRAGE x 430, portique CONTRÔLE x −600 ; TAPIS ROULANTS infinis d = 360 (y 40, vers la droite) et d = 220 (y 30, vers la gauche) ; grue d = 280 (caisse x −300, étoile x 360, se balancent et s'agitent aux chocs) ; caisses (−690, d 112), (−20, d 140), (470, d 118) ; ESCALIER x 640..820 (d = 24, y = 0,533·(x − 640)) ; BALCON DU VOCAL x 840..1200 : plancher y = 96, persos d 0..40 avec `a.shadow = False` (sinon ombre et reflet sur le sol du hall), bord avant d = −12, écran « VOCAL GÉNÉRAL » x 1020, micro x 880 ; caméra du balcon cy ≈ 112, hc ≈ 100..115 (ou hc ≤ 90, vu d'en bas) ; fenêtres hautes et hublots de la porte éclatent (`choc` ≥ 0.8, `degat` 'vitre'), néons et ampoules clignotent aux chocs |

## 4. L'image (look2) et le coût
- Sprites nets (pixel art) + teinte d'ambiance, contour éclairé côté lumière (garde le trait noir), léger dégradé face éclairée /
  face à l'ombre, lumière colorée des attaques proches (`lumiere`). Exclure un perso : `a.look = False` dans son instantané
  (clé `look` du dict acteur) ; un perso qui a déjà un `rim` garde le sien.
- Par lumière : étalonnage par table (`post['grade']` avec `rapide=True`), bloom, vignette. PAS de grain ; fonds adoucis par le flou
  de profondeur (`bg['dof']` règle sa force) → débit vidéo contenu.
- Coût mesuré (1080p, 1 cœur) : fond r2 ≈ 50 ms, image complète avec 3 persos ≈ 70 à 100 ms (un décor du film 1 : du même ordre).
  1re image d'une variante : 2 à 5 s de peinture, puis cache `work/engine/cache/r2_*.pkz` (partagé par les processus de rendu).

## 5. Crochets dans le moteur (additifs, film 1 inchangé)
- `render.render_view` : fond `r2.*` → `decor2.render(cam, bg, f, dl)` ; ombres `look2.ombres` ; persos `look2.acteur` ;
  `decor2.render_front` (herbes, poussière, particules DEVANT les persos, avant les effets 'over'). `render.py` importe decor2 et
  look2 : tous les processus de `render_all` les chargent. Le bloom reste appliqué APRÈS les effets 'screen' (render_frame).
- `render.draw_actor` : clé `shade` (dégradé de lumière) ; `render.grade` : `rapide=True` → `look2.etalonne`.
- `kit.decor` / `kit.scene` : `vue='r2:<décor>[:<état>]'`.

## 6. Ajouter un lieu (dans `decor2_lieux.py`)
```python
@lieu('sommet', ['dore', 'jour'], ('normal',), info=dict(x=(-600, 600), reperes=dict(pierre=0.0), murs=[], sol='terre'))
def sommet(lum, etat):
    sc = Sc('sommet', lum, etat)                    # sc.lum = réglages de la lumière (decor2.LUM)
    sc.ciel(); _lointains(sc)                        # ciel + montagnes / ville au loin
    _bat(sc, x0, x1, d, h, M.matiere('brique'))      # immeuble (fenêtres et mur déclarés pour les dégâts)
    _arbres(sc, [x…], d) ; _herbe(sc, d) ; sc.lampe(x, d) ; sc.fumee(x, d) ; sc.particules('pollen', …) ; _air(sc)
    T = Toile(x0, x1, y0, y1, k) ; T.mat(…) ; T.rect(…) ; _eclaire(sc, T) ; sc.carte(T, d=…, vent=…, per=…, add=…, puls=…)
    sc.sol(M.matiere('dalles'), tk=3, trace=ToileDuSol, zones=[(v0, v1, tuile, tk)], reflet=0.2)
    return sc.fini()
```
Matières : bitume, beton, dalles, herbe, terre, bois, brique, crepi, metal, roche, tech (+ `m_neige`). Une nouvelle lumière =
une entrée de `decor2.LUM`. Augmenter `decor2_lieux.VERSION` quand la peinture d'un lieu existant change (cache refait).

## 7. Le livre (s01, s40) : faire apparaître une illustration, écrire l'encre, ouvrir / tourner / fermer
Fichier `engine/decor2_lieu_livre.py` (importé par `decor2_lieux.py`).
```python
from engine import decor2_lieu_livre as LV
decor2.pose(D, 'livre', 'sombre', 'ferme')                 # ou 'blanche' ; états ferme | ouvert | demi
D.cam.cut(**LV.CAMERAS['plongee_fermee'], auto_hc=False)  # caméras conseillées (aussi decor2.info('livre')['reperes']['cameras'])
c = LV.CAMERAS['plongee']; D.cam.to(60, cx=c['cx'], cy=c['cy'], z=c['z'], hc_base=c['hc'])   # glisser (hc_base, pas hc)
LV.ouvre(D, duree=44)                     # la couverture pivote sur le dos : ferme -> demi -> ouvert
e1 = LV.aquarelle(D, 'ecole', page='g', duree=60, cadre=True)                   # se peint d'elle-même en 60 images
e2 = LV.encre(D, "Un fondateur peut créer un serveur.", page='d', debut=20)    # lettre après lettre (2 images / lettre)
e3 = LV.portrait(D, 'evan', x=120, d=8, hauteur=44, debut=60, duree=34)        # son sprite peint à plat, des pieds à la tête
LV.efface(D, e2, n=14)                    # ou LV.efface_tout(D, n=10, cote=-1 | +1 | None)
LV.tourne(D, duree=34)                    # une page tourne (sens='arriere' : gauche -> droite), les 2 pages se vident ;
                                          # la suite peut être posée dans le même appel avec debut=34
LV.ferme(D, duree=44)                     # ouvert -> demi -> ferme ; efface tout ce qui est sur les pages
LV.etat(D, 'ouvert')                      # changer d'état sans animation (garde la lumière)
```
- Ce sont des effets `D.fx` de la couche 'under' : posés SUR la page, en perspective, éclairés par la lumière du lieu, SOUS les
  persos et leurs ombres (un perso marche sur l'illustration) ; chaque image est une fonction pure de l'âge de l'effet. Tous
  renvoient l'effet (dict) ; `debut` = images de retard ; ils restent jusqu'à `efface` (ou `ferme` / `tourne`, qui vident).
- `encre(D, texte, page='d', ligne=0, debut=0, duree=None, taille=8, couleur, align='gauche', marge=12, rect=None)` : coupure
  automatique à la largeur de la page ; `ligne` = n° de la ligne de départ (écrire sous un texte déjà là) ; `taille` = hauteur des
  majuscules (8 en plongée, 5 en gros plan) ; encre fraîche bleu-noir qui sèche en sépia, étincelle dorée au bout de la plume
  invisible (`etincelle=False` pour l'ôter).
- `aquarelle(D, motif, page='d', debut=0, duree=54, cadre=False, graine=1, force=1.0, rect=None)` : motifs `ecole`, `calme`,
  `combat`, `chronox`, `reconstruction`, `serveur`, `souvenirs` (6 cadres où poser des portraits), `nuit`, `ciel`, `vide` ;
  page 'd' | 'g' | 'double' ou `rect=(x0, d0, x1, d1)` ; ordre : fond, formes, détails, traits d'encre ; pigment au front mouillé.
- `portrait(D, cle, image=None, x, d, hauteur=None, regarde='D', k=0, lumineux=False, reserve=True)` : `cle` = planche (evan, ink,
  ashura, luna, erzo, hanane, sasaki, darky, metallix), `image` = anim. ou pose du catalogue (défaut : meilleure pose de dialogue) ;
  `lumineux=True` : silhouette de lumière dorée (souvenir) ; `reserve=True` : papier blanchi dessous (lisible sur `chronox`).
- Persos : debout sur les pages d −12..60 ; caméra `rasant` avec les persos à d ≈ −12 (bord de page) ; livre fermé : sur le plat
  d 0..100 ou devant, d ≈ −58. Contrôle : `out/film2/decors/livre_*.png`, démo `out/film2/decors/livre_demo.mp4`.
