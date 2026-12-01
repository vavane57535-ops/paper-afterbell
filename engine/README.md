# Moteur de rendu (`engine/`)

Porté du moteur de la meilleure version précédente, **« Evan & Erzo vs Metallix »**
(`pack/anciennes_versions/evan_erzo_vs_metallix/code_reconstitue/engine/*.py`, plus `film/audio.py`, `film/rtool.py`,
`film/render_all.py`). Adapté au dépôt : plus aucun chemin en dur, sprites lus depuis `assets/sprites/<clé>/`, catalogues
depuis `catalogue/<clé>.json`, polices dans `assets/fonts/`. Python 3 + numpy + OpenCV + Pillow, sortie MP4 H.264 via ffmpeg.

Exemple qui tourne : `python3 -I engine/exemples/engine_smoke.py` → `out/engine_smoke.mp4` (5,5 s, 1920×1080, 30 i/s)
et `out/engine_smoke_*.png`.

---

## 1. Architecture

Deux étapes bien séparées :

1. **Construction** (rapide, séquentielle) : un script de scène pilote un `Director` qui simule le film image par image
   (tâches = générateurs Python). À chaque image il enregistre une **liste d'affichage** (caméra, décor, persos avec leur image
   et leurs effets, effets visuels, interface, post-traitements) et les **évènements audio**. Le tout est sauvé dans un `.pk`.
2. **Rendu** (lent, parallèle) : chaque image est une **fonction pure de sa liste d'affichage** (aucun état d'une image à
   l'autre, hasard à graine fixe). On peut donc rendre n'importe quelle image directement, et rendre le film par morceaux
   dans plusieurs processus, puis assembler sans réencodage.

| Fichier | Rôle |
|---|---|
| `paths.py` | Tous les chemins, calculés depuis la racine du dépôt (`assets/sprites`, `catalogue`, `assets/fonts`, `assets/sfx`, `assets/music`, petites voix, cache `work/engine/cache`, `out`). |
| `catalog.py` | **Adaptateur catalogue** : charge `catalogue/<clé>.json` + `boxes.json` + `sheet_rgba.png`. Donne les images d'une animation, le sens, l'ancre, l'image d'impact, la boucle, les fps, les poses fixes, les images « à éviter ». Sans catalogue : ids bruts de `boxes.json`. Ne modifie jamais `catalogue/`. |
| `sprites.py` | Découpe/aligne les images (orientation canonique : regarde à droite), ancres (pieds ou centre), recolorations (`SKINS`), point d'impact (`lead_point`) et bord du corps (`extent_toward`) pour le contact automatique. |
| `gfx.py` | Dessin bas niveau : bruit fractal, mélanges, sprites prémultipliés, mise à l'échelle **au plus proche voisin** (agrandissement entier puis transformation), flou de mouvement, polygones anticrénelés, halos, courbes d'accélération (`ease`). |
| `camera.py` | Caméra monde → écran (`Cam`) : centre, zoom, roulis, hauteur d'horizon, tremblement, profondeur. |
| `backdrop.py` | Décors peints procéduraux (ciel, collines, sapins pixel art, sol en perspective façon mode 7, flou de profondeur) + marques au sol (brûlures, terre, cratères, fissures). Mis en cache dans `work/engine/cache/`. |
| `fx.py` | Effets (éclats, étincelles, arcs, anneaux, reflets, rayons, éclairs, auras, traînées, lignes de vitesse, flashs, images d'impact…). |
| `pixfx.py` | Effets pixel art : nuages de poussière / fumée / feu, débris. |
| `render.py` | Rendu d'une image : décor → ombres → effets « under » → persos → effets « over » → fumée → effets « screen » → étalonnage, bloom, flou radial, aberration, vue scanner, vignette → effets « top » → bandes noires → interface → fondu. Écran partagé. |
| `ui.py` | Interface : **sous-titres « Nom: texte »** (style de l'utilisateur), boîte de dialogue avec portrait, titre VS, texte géant, panneau, vue scanner (HUD). |
| `director.py` | `Director` (horloge, tâches, arrêt sur image, effets, interface, audio, liste d'affichage), `Actor` (perso), `CamCtl` (caméra pilotée). |
| `moves.py` | `Stage` : chorégraphie (coups avec **contact au pixel**, réactions, chocs, explosions, gros plans, sous-titres, auras), + `smoke_to`, `mix_to`, `hud_track`. |
| `audio.py` | Mixage : musique + bruitages + petites voix aux images exactes, side-chain, sonie, limiteur. |
| `rtool.py` | Planches d'images, PNG pleine taille, encodage d'un intervalle. |
| `render_all.py` | Rendu parallèle par morceaux + assemblage ffmpeg + ajout du son. |
| `exemples/engine_smoke.py` | Scène d'exemple complète (le rendu de fumée). |

### Unités et repères
- **Monde** : x vers la droite, y vers le **haut**, unité = **1 pixel de planche**. Le sol est y = 0.
  Evan et Erzo font ~33-34 px de haut, Metallix ~54 px.
- **Zoom `z`** = pixels écran par pixel de planche : z ≈ 4 plan large (Evan ≈ 130 px), 6-8 plan moyen, 13-18 gros plan
  dialogue, 30-40 très gros plan (yeux, poing).
- **`face`** : +1 regarde à droite, -1 à gauche. Le sens **sur la planche** vient du catalogue (`regarde`) ; le moteur
  retourne l'image en miroir quand il faut. Jamais de rotation de 180° pour « retourner » un perso.
- **Couleurs** des paramètres d'effets : tuples **BGR** (OpenCV) ; `gfx.hexc('#rrggbb')` convertit.

---

## 2. Persos, catalogue et images

```python
from engine import catalog
c = catalog.get('evan')        # assets/sprites/evan + catalogue/evan.json s'il existe
c.summary()                    # 'evan: 876 images, 0 animations, 0 poses, regarde L, source aucun catalogue (ids bruts)'
c.resolve('coup_de_pied')      # nom d'animation -> ['r13_18', …]
c.resolve('r13_18-22')         # plage d'une même ligne -> ['r13_18', 'r13_19', 'r13_20', 'r13_21', 'r13_22']
c.resolve('r0_0..r1_3')        # plage sur plusieurs lignes
c.define('kick_test', 'r13_18-22', regarde='G', fps=18, impact=3)   # animation locale (non écrite sur disque)
c.check()                      # garde-fou : poses « à éviter », impact hors limites, attaque en boucle
catalog.reload('evan')         # relire après mise à jour du catalogue par un autre agent
```

Partout où le moteur attend une animation (`a.play`, `a.pose`, `S.set_kit`, `S.define_move`…), on peut donner :
un **nom du catalogue** (animation ou pose fixe), un **id** (`'r13_21'`), une **plage** ou une **liste** d'ids.
Un id fusionné par le découpage (liste `merged` dans `boxes.json`) est redirigé vers l'id qui le contient ; un id inconnu
lève une erreur explicite (jamais d'image prise au hasard).

Ce que le moteur lit dans le catalogue : `images`, `regarde` (G/D), `boucle` (`propre` → boucle, sinon une seule fois),
`impact` (index de l'image qui touche), `ancre` (`pieds` = posé au sol, `centre` = en l'air), `fps_conseille`,
`categorie`, `poses_fixes`, `a_eviter`, `meilleure_pose_dialogue`, `regarde_par_defaut`.

**Ancres** (`sprites.py`) : au sol, x = centre de gravité des couleurs du corps (stable d'une image à l'autre), y = bas de
l'image ; en l'air, le centre du corps est mis à la hauteur du centre d'un perso debout. Couleurs du corps détectées
automatiquement (les 3 couleurs saturées les plus fréquentes de la pose debout) ou imposées dans `sprites.BODY`.

**Recolorations** : `a.skin = 'gold'` (Evan doré) / `'fire'` (Erzo enflammé) ; table `sprites.SKINS` (couleur exacte de
planche → nouvelle couleur). **Échelle** par perso : `sprites.SCALE['metallix'] = 1.0` (à garder entière, voir §13).

---

## 3. Écrire une scène — exemple minimal complet

Fichier `scenes/s00_exemple.py` (à lancer avec `python3 -I scenes/s00_exemple.py` depuis la racine) :

```python
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)                                     # -I ignore le dossier du script : on ajoute la racine
from engine.director import Director
from engine.moves import Stage
from engine import audio, render_all, paths

N = 120                                                      # 4 s à 30 i/s
D = Director(N)
S = Stage(D)
E = S.add('evan', x=-40, face=1)                             # face=+1 : regarde à droite
K = S.add('erzo', x=40, face=-1)
# tant que le catalogue n'existe pas : ids de assets/sprites/<clé>/boxes.json (voir contact_pNN.png)
S.set_kit(E, idle='r0_0')
S.set_kit(K, idle='r0_0', guard='r0_0', hurt='r15_20')
S.define_move(E, 'coup_de_pied', anim='r13_18-22', contact=3, fps=18, power=3)

def main():
    cam = D.cam
    D.bg = dict(kind='world', variant='gold')               # décor peint « coucher de soleil »
    S.idle(E); S.idle(K)                                     # immobile = image fixe
    cam.cut(cx=0, cy=cam.cyg(4.5), z=4.5)                    # plan large
    cam.to(30, 'io', z=5.2, cy=cam.cyg(5.2))                 # la caméra avance
    S.sub('evan', "On s'y met ?", dur=40)                    # sous-titre « Evan: On s'y met ? » + petite voix
    yield from S.closeup(E, 40, z=16)                        # gros plan pendant la réplique, puis retour
    cam.follow(E, K, zmin=3.6, zmax=6.5)                     # la caméra suit les deux
    yield from S.strike(E, K, 'coup_de_pied', 'hit', kb=dict(kind='slide', dist=30))   # contact au pixel, éclat, arrêt sur image, recul
    S.idle(E)
    yield N                                                  # attendre la fin

D.run(main())
pk = os.path.join(paths.OUT, 's00.pk'); D.save(pk)
wav = audio.mix_film(pk, os.path.join(paths.OUT, 's00_mix.wav'), lufs=-15)
render_all.render_film(pk, os.path.join(paths.OUT, 's00.mp4'), workers=2, audio=wav)
```

Règles d'écriture :
- `main()` est un **générateur** : `yield n` attend n images ; `yield from …` enchaîne une action qui dure.
- Plusieurs choses en parallèle : `t = D.go(gen)` lance une tâche, `yield from D.join(t1, t2)` attend.
  Tâches `'act'` (défaut) : gelées pendant un arrêt sur image ; tâches `'fx'` (`D.go(gen, 'fx')`) : jamais gelées.
- Caler sur la musique : `yield from D.until(t=57.19)` (ou `frame=`) attend une date absolue et **lève une erreur** si la
  scène est en retard (on ne dérive jamais de la musique).
- `D.mark('nom')` mémorise l'image courante (`D.marks`), utile pour caler le son ou les images de contrôle.

---

## 4. Director, acteurs, tâches

**Director** `D = Director(n_images)` — `D.run(main())`, `D.save(pk)`, `D.f` (image courante).

| Appel | Effet |
|---|---|
| `D.wait(n)`, `yield n` | attendre |
| `D.until(frame=None, t=None, soft=0)` | attendre une date absolue (erreur si dépassée, sauf `soft` images de tolérance) |
| `D.join(*tâches)` | attendre la fin de tâches |
| `D.hitstop(n)` | **arrêt sur image** : persos et tâches `'act'` gelés n images (caméra, effets, tremblement continuent) |
| `D.move(a, x=, y=, dx=, dy=, dur=10, e='io', arc=0)` | déplacement avec courbe d'accélération ; `arc` = hauteur d'un saut |
| `D.tween(obj, 'attr', v, dur, e)` | anime n'importe quel attribut (alpha, rot, sx…) |
| `D.fly(a, vx, vy, g=0.55, spin=0, floor=0)` | trajectoire balistique jusqu'au sol |
| `D.go(gen, cat='act'|'fx')` | lancer une tâche |
| `D.fx(type, dur, couche, attach=None, off=(0,0), delay=0, **p)` | effet (§6) ; `attach=acteur` le fait suivre le perso |
| `D.stop_fx(e, fade=0)` | arrêter un effet |
| `D.flash(dur, color, alpha)` · `D.zoomblur(x, y, amt, dur)` · `D.chroma(px, dur)` | flash plein écran, flou radial, aberration chromatique |
| `D.impact(n, bg, fg, under=[…], over=[…])` | **images d'impact** : fond uni + silhouettes + effets (voir `S.kw_frames`) |
| `D.decal(kind, u, v, r)` · `D.clear_decals()` | marque au sol (`scorch`, `dirt`, `crater`, `crack`) |
| `D.ui(type, dur, **p)` · `D.ui_off(e)` | élément d'interface (§8) |
| `D.sfx(nom, vol, at=, pan=, rate=, delay=, dur=, fi=, fo=, start=)` | évènement audio (§9) ; `at=acteur` = panoramique auto |
| `D.bg = dict(…)` · `D.post[…]` · `D.split = […]` | décor (§7), post-traitements, écran partagé |

**Acteur** (`a = S.add('evan', x, y, face)` ou `D.actor(nom, clé, x, y, face, mid)`) :
- `a.play(spec, fps=None, loop=None, air=None, start=0, rate=1)` — `loop` : `'loop'`, `'once'`, `'pingpong'`
  (par défaut : celle du catalogue). `air` par défaut = ancre du catalogue.
- `a.pose(spec, k=0)` — **image fixe** (k-ième image de l'animation). `a.raw('r3_4')` — un id.
- `a.look(autre)`, `a.warp(x, y)` (téléportation sans flou), `a.flash(n, amt)` (blanc n images), `a.done()`.
- Attributs : `x, y, face, rot, sx, sy, alpha, white, mul (BGR), sil (silhouette BGR), add, skin, outline (contour sombre),
  visible, z (ordre d'affichage), shadow, jit (tremblement du perso), trail_n / trail_alpha / trail_sil / trail_step
  (images fantômes), noblur` (le flou de mouvement est automatique au-delà de 16 px/image à l'écran).

**Stage** (`S = Stage(D)`, `engine/moves.py`) — chorégraphie de haut niveau (les générateurs s'utilisent avec `yield from`) :

| Appel | Effet |
|---|---|
| `S.add(clé, x, y, face, name=None)` | ajoute un perso (`S['evan']` pour le retrouver) |
| `S.set_kit(a, idle=, guard=, run=, skid=, hurt=, air=, down=, getup=, ball=, fall=, land=, jump=, talk=)` | impose l'animation d'un rôle (sinon prise dans le catalogue par vocabulaire : `idle`, `garde`, `court`, `derape`, `touche`, `projete`, `a_terre`, `se_releve`, `boule`, `tombe`, `atterrit`, `saute`, `parole`) |
| `S.define_move(a, nom, anim=, contact=, fps=, power=2, reach='auto', hy='auto', smear='auto', snd='kick', overlap=2)` | définit un coup (sinon : toute animation du catalogue qui a un `impact`) |
| `S.strike(A, V, coup, 'hit'|'block'|'whiff', power=, kb=, cancel=, hs=, slide_in=True, cu=None)` | le coup complet : élan vers la cible, **contact au pixel**, arc, éclat, arrêt sur image, réaction (`kb` : `flinch`, `slide`, `launch`, `up`, `none`) |
| `S.flinch / S.slide / S.launch / S.spike / S.react` | réactions (recul, glissade, projection avec rebond et relevé, enfoncé dans le sol) |
| `S.clash(A, B, power)` | choc frontal, les deux glissent en arrière |
| `S.dash(a, x, trail=…)`, `S.skid(a, dist)`, `S.hop(a, x, h=…)`, `S.tele(a, x)` | déplacements (course avec poussière et traînée, dérapage, saut, dash instantané) |
| `S.idle(a, guard=False, breathe=False)` | pose immobile (image fixe) |
| `S.closeup(a, dur, z=18, part='face'|'body'|'feet'|'fist', roll, push, lines, flare)` | gros plan puis retour à la caméra d'avant |
| `S.bars(True/False, dur)` | bandes noires cinéma |
| `S.sub(qui, texte, dur=None, pos='bas')` · `S.say(qui, texte, hold=None, box=False)` | sous-titre (+ petite voix) ; bloquant pour `say` |
| `S.aura(a, scheme, dur, bolts=False)` · `S.stop(effets)` | aura (et éclairs) attachée au perso |
| `S.snd(groupe)` · `S.blip(qui)` | bruitage / petite voix |
| `smoke_to(S, dens, dur)` · `mix_to(S, variante, amt, dur)` · `hud_track(S, n, cibles, msg, prog)` | fumée plein écran, fondu de décor, vue scanner |

---

## 5. Caméra (`D.cam`)

| Appel | Effet |
|---|---|
| `cam.cut(cx, cy, z, roll, hc, auto_hc)` | **coupe franche** (pas de flou de mouvement sur l'image de coupe) |
| `cam.to(dur, ease, cx=, cy=, z=, roll=, hc_base=, zmul=, offx=, offy=)` | mouvement fluide (plusieurs attributs à la fois) |
| `cam.follow(*acteurs, z=None, zmin, zmax, padx, pady, offx, offy, snap=False, sp=0.2, sz=0.14)` | suit et cadre les acteurs (zoom auto entre zmin et zmax, lissage `sp`/`sz`) |
| `cam.free()` | arrête de suivre |
| `cam.punch(amt=0.1, decay=0.72)` | à-coup de zoom (impact) |
| `cam.kick(deg=3, decay=0.7)` | à-coup de roulis amorti |
| `cam.shake(amp_px=14, dur=10)` | tremblement qui décroît |
| `cam.cyg(z)` | le `cy` qui pose le sol à 19 % sous le centre de l'image pour ce zoom (cadrage « pieds en bas ») |

Courbes (`ease`) : `lin, in, out, in3, out3, out5, io, io3, back, elastic`. `hc` = hauteur de l'horizon au-dessus des
pieds (px monde) : petite = contre-plongée, grande = plongée ; `auto_hc=True` la relève quand la caméra monte.
`roll` en degrés (plan hollandais). Le décor défile en parallaxe et se floute avec le zoom (profondeur de champ).

---

## 6. Effets disponibles (`D.fx(type, durée, couche, **paramètres)`)

Couches : `'under'` (sur le décor, sous les persos : anneaux au sol, auras arrière, traînées), `'over'` (devant les persos,
défaut), `'screen'` (plein écran, avant étalonnage), `'top'` (tout devant, avant les bandes noires et l'interface).
`x, y` = monde ; `sx, sy` = écran. `scheme` = `fire, blue, red, pink, white, gold, gold_aura, fire_aura, purple, green, cyan`
(ou 3 couleurs BGR). Tous les effets sont à graine fixe (même résultat à chaque rendu).

| Type | Ce que c'est | Paramètres |
|---|---|---|
| `hit` | éclat d'impact HD en étoile + traits | `x, y, r, scheme, ang` (sens du coup), `n` (pointes), `streaks` |
| `sparks` | étincelles avec gravité | `x, y, n, speed, ang, spread, scheme, g` |
| `smear` | arc de mouvement (croissant) coloré par perso | `x, y` (centre), `r, w, a0, a1` (degrés, y vers le haut), `scheme, face, sy, alpha` |
| `ring` | onde de choc (ellipse au sol si `flat`<1) | `x, y, r0, r1, flat, color, width, alpha, soft, add` |
| `flare` | reflet d'objectif (œil qui brille avant l'attaque) | `x, y` ou `sx, sy`, `size, scheme, rot, halo` |
| `orb` | boule d'énergie | `x, y, r, scheme, alpha` |
| `beam` | rayon | `x, y, ang, ln, w, grow, scheme, fade` |
| `bolt` | éclairs autour d'un point ou entre deux points | `x, y, r, n, scheme, alpha` ou `x2, y2` |
| `aura` | aura de flammes | `x, y` (pieds), `h, w, scheme, power, fadein, fadeout` |
| `trail` | ruban de traînée qui suit un acteur | `attach=acteur, off, len, w, scheme, alpha` |
| `swirl` | tourbillon (boule qui tourne) | `x, y, r, scheme, flat, face, alpha` |
| `lines_r` | lignes de vitesse radiales | `x, y` ou `sx, sy`, `n, inner, alpha, color, thick, hold, add, fadein, fadeout` |
| `lines_d` | lignes de vitesse directionnelles | `ang, n, speed, len, thick, alpha, color, add, fadein, fadeout` |
| `flash` | flash plein écran | `color, alpha, curve` (`out`/`in`/`hold`), `pow, add` |
| `jag` | éclat plat dentelé (images d'impact) | `x, y` ou `sx, sy`, `r, n, rin, color, alpha, ax, ay, rot` |
| `rays` | rayons divins | `x, y` ou `sx, sy`, `n, len, color, alpha, spin, fadein, fadeout` |
| `streak` | trait de vitesse entre deux points (dash, téléportation) | `x, y, x2, y2, w, scheme, alpha` |
| `motes` | particules d'ambiance (feuilles, braises, poussière) | `n, kind` (`leaf`/`ember`/`dust`), `wind, cols, size, alpha, fadein, fadeout` |
| `puff` | nuage pixel art | `x, y, kind` (`dust_s/m/l/xl, skid, fire_s/m/l/xl, smoke_m/l/xl, dark_l, white_m, blue_m, ember_m`), `scale, flip, vx, vy, alpha, mul, rot` |
| `debris` | débris pixel art | `x, y, n, speed, ang, spread, g, pal` (`rock/grass/metal/dark`), `size, ground` |

Effets composés (`Stage`) : `S.impact` (4 puissances : éclat, étincelles, anneau, flash, zoom, tremblement, roulis, flou
radial, aberration), `S.kw_frames` (2 images d'impact noir/blanc), `S.impact_cu` (gros plan d'impact sur fond de vitesse),
`S.clash` (choc des deux), `S.crash` (impact au sol + cratère), `S.boom` (explosion), `S.aura`, `S.land_fx`, `S.dusty`
(poussière sous les pieds), `S.tele` (dash instantané).

Post-traitements (`D.post[…]`) : `smoke` (`dens, pal, seed, speed` ; fondu avec `smoke_to(S, dens, dur)`), `grade`
(`mul` BGR, `sat, con, lift`), `bloom` (défaut activé) / `bloom_gain`, `vignette` (0.3), `letterbox` (`S.bars(True)`),
`hud` (vue scanner, `hud_track`), `fade` (`(couleur, 0..1)`). **Écran partagé** : `D.split = [(tuple_caméra, polygone écran),
…]` (chaque panneau a sa caméra plein cadre : décaler `cx` pour centrer le perso dans son panneau ; bordure noire auto).

---

## 7. Décors disponibles

| `D.bg` | Décor |
|---|---|
| `dict(kind='world', variant='gold')` | coucher de soleil violet/rose/or, collines, sapins, herbe (celui de la version 3 min 32) |
| `variant='storm'` | ciel d'orage rouge/noir (arrivée du méchant, rage) |
| `variant='dawn'` | matin bleu clair (fin, apaisement) |
| `…, mix=('storm', 0.6)` | mélange de deux variantes (fondu avec `mix_to(S, 'storm', 0.88, 70)`) |
| `…, dim=0.4, dim_color=(0,0,0)` | assombrir le décor (charge, tension) sans toucher aux persos |
| `…, dof=…, blur_x=…` | flou de profondeur imposé / flou horizontal (sinon automatiques) |
| `dict(kind='streak', pal='orange', ang=0, speed=90)` | fond abstrait de vitesse (piqué, dash) ; `pal` : `blue, sky, orange, red, purple, green, gold, dark, white` |
| `dict(kind='radial', pal='green', sx, sy, speed)` | fond de zoom radial |
| `dict(kind='void', top='#000000', bottom=…)` | fond uni / dégradé |

Une nouvelle variante peinte = une entrée dans `backdrop.PAL` (couleurs du ciel, nuages, collines, arbres, herbe) ; elle est
peinte au premier usage puis mise en cache (`work/engine/cache/bg_<variante>_<empreinte>.npz`). Marques au sol :
`D.decal('crater'|'scorch'|'dirt'|'crack', x, profondeur, rayon)`.

---

## 8. Sous-titres et interface

**Sous-titres dans le style de l'utilisateur** (`ui.subtitle`) : « Nom: texte », Montserrat ExtraBold, gros (68 px par
défaut), couleur du perso, contour, ombre douce, centré, 1 à 2 lignes (la taille baisse toute seule s'il le faut), dans la zone
de sécurité, au-dessus des bandes noires : **jamais rogné**.

```python
S.sub('evan', "T'es prêt à perdre, Erzo ?")             # non bloquant, durée de lecture auto (~14 caractères/s + 0,6 s)
yield from S.say('erzo', 'Même pas mal.')                # bloquant
S.sub('darky', '…', pos='haut', size=60, dur=50)
```

| Perso | Remplissage | Contour |
|---|---|---|
| Evan | `#003ce4` | noir |
| Erzo | `#f01800` | noir |
| Ashura | `#f01818` | noir |
| Hanane | `#00a800` | noir |
| Luna | `#e2b6f0` | `#783054` |
| Darky | `#e41818` | `#fcd800` |
| Ink | `#788490` | `#d8d8d8` |
| Sasaki | `#ffa400` (**proposition**) | noir |
| Metallix | `#d4d8e0` (**proposition**) | `#8a0012` |

(table `ui.SUB` ; couleurs relevées dans ses vidéos, pack/docs/02).

Autres éléments (`D.ui(type, durée, **p)`) : `dialog` (boîte inclinée avec portrait animé et nom ; `S.say(..., box=True)`),
`title_vs` (`a, b, ca, cb`), `big_text` (`text, x, y, size, fill, stroke, font, mode='slam'|'fade'|'type'`), `panel`
(polygone). **Vue scanner** de Metallix (`hud_track(S, n, [(acteur, 'EVAN', verrouillage, statut)], msg, prog)`) : image
rouge à lignes, bords de visière, onde, radar, viseurs qui se verrouillent, message et barre de progression.
Polices (`assets/fonts`, OFL) : `mont` (Montserrat ExtraBold), `montb` (Black), `montbold`, `monts`, `anton`, `bangers`,
`mono` (Share Tech Mono), `vt` (VT323) — toutes avec les accents français.

---

## 9. Audio

- Pendant la construction, chaque action crée des **évènements** `dict(f=image, name, vol, pan, …)` : `S.snd('hit_h')`
  (bruitages des coups, chocs, pas…), `S.blip('evan')` (petite voix au début de chaque réplique, automatique avec
  `S.sub`/`S.say`), `D.sfx('categorie/fichier', vol, dur=…, fi=…, fo=…)` (ambiances longues).
- Au mixage (`audio.mix_film(pk, wav, music=…, music_start=…, lufs=-15)`), chaque évènement commence exactement à
  l'échantillon `f / 30 × 48000` : **le son tombe à l'image près sur l'action**. Panoramique selon la position du perso à
  l'écran (`at=acteur`).
- Résolution des noms : `voix/evan_1` → `pack/references/son/petites_voix/evan_1.wav` ; `categorie/fichier` →
  `assets/sfx/categorie/fichier.(wav|flac|ogg|mp3)` ; **groupe** (`hit_l, hit_m, hit_h, kick, punch, whoosh_s, whoosh_m,
  block, body, land, boom, boom_low, explosion, skid, smash`) → `audio.GROUPS[nom]` / `moves.SND[nom]` (à remplir par la
  scène), sinon dossier `assets/sfx/<nom>/`, sinon entrées des `assets/sfx/*/catalog.json` dont `groupe`/`tags` contient le
  nom ; un fichier différent est choisi à chaque coup (alternance déterministe). `assets/sfx/_raw` est ignoré.
  Un son introuvable est signalé et sauté ; la liste des sons utilisés est écrite à côté du `.wav` (pour les crédits).
- Musique : baissée automatiquement sous les effets et les voix (side-chain, relâchement 220 ms, `duck=0.45`),
  `music_start` permet de caler un temps fort sur un impact (`DROP - image_impact/30`, voir l'exemple).
- Sonie : normalisation à `lufs` (pyloudnorm), limiteur à anticipation à -1 dBFS ; l'ajout au MP4 baisse encore de 1,5 dB
  (vérifier ensuite la crête réelle après AAC avec `pack/outils/verif_son.sh`).
- **Aucun son synthétisé** : le moteur ne génère aucun son, il ne fait que placer de vrais enregistrements.

---

## 10. Rendu : contrôle, morceaux parallèles, assemblage

```bash
python3 -I scenes/s00_exemple.py                                       # construit out/s00.pk (+ mixage)
python3 -I engine/rtool.py sheet  out/s00.pk out/s00_planche.jpg 6 0 120 15      # 1 image toutes les 15
python3 -I engine/rtool.py frames out/s00.pk out/s00_coup.jpg 4 480 60 61 62 63  # rafale sur un coup
python3 -I engine/rtool.py png    out/s00.pk out/s00 0 60                         # PNG 1920x1080
python3 -I engine/render_all.py out/s00.pk out/s00.mp4 --workers 2 --chunk 300 --crf 18 --audio out/s00_mix.wav
python3 -I engine/audio.py out/s00.pk out/s00_mix.wav --music assets/music/x.wav --music-start 12.3 --lufs -15
```

`render_all` découpe en morceaux de `--chunk` images (`out/<nom>_morceaux/cNNN.mp4`, H.264 `veryfast`, `-tune animation`,
CRF 18, GOP 30, yuv420p — mêmes réglages partout), les rend dans `--workers` processus, les assemble avec
`ffmpeg -f concat -c copy` puis ajoute le son avec `-c:v copy` (AAC 256 k, +faststart). Un morceau déjà rendu est gardé :
relancer reprend où on en était (`--force` pour tout refaire).

**Vitesse mesurée** (machine du dépôt, 4 cœurs, rendu de fumée : 2 persos, décor peint, éclats, sous-titres) :
- 1 processus : **0,12 s/image** (machine libre) ; 2 processus : **0,08 s/image** au mur ; 4 processus : pas de gain
  (OpenCV utilise déjà 2 fils par processus). Machine partagée avec d'autres calculs : jusqu'à ~0,22 s/image par processus.
- Construction (Director) : ~0,5 ms/image. Première peinture d'un décor : quelques secondes (puis cache).
- L'ancienne version notait 0,2-0,6 s/image pour les plans chargés (fumée plein écran, écran partagé, vue scanner).
- Estimation pour 30 min (54 000 images) : ~1 h 15 à 0,08 s/image, ~4-5 h si beaucoup de plans chargés → rendre acte par acte.

---

## 11. Garde-fous déjà en place

- **Contact** : `S.strike` mesure le point le plus en avant de l'image d'impact de l'attaquant (`lead_point`) et le bord du
  corps de la cible à cette hauteur (`extent_toward`), puis place l'attaquant pour que les deux se recouvrent de 2 px
  (`overlap`). Au moment de l'impact, le recouvrement réel des masques est recompté (`contact_px`) : 0 px → avertissement
  `[garde-fou contact]`. L'image d'impact est forcée à l'écran pendant l'arrêt sur image.
- **Sens** : l'attaquant se tourne vers sa cible (`look`) ; éclats, étincelles et arcs partent dans le sens du coup.
- **Boucles** : une animation du catalogue jouée en boucle alors que `boucle` ≠ `propre`, ou une attaque/dégât/KO/mort en
  boucle → avertissement `[garde-fou boucle]`. `S.idle` pose une **image fixe** (pas d'effet GIF).
- **Images fixes interdites** : `a.pose`/`a.raw` sur une image `a_eviter` du catalogue → `[garde-fou image fixe]`.
- **Jamais à l'envers** : les projections (`S.launch`, `S.spike`, réaction `up`) ne font plus tourner le sprite en continu
  (l'ancienne version le faisait : un perso tête en bas se lit comme « à l'envers ») ; léger basculement `tilt` à la place,
  la culbute doit venir des images `projete` du catalogue. Un perso tourné de plus de 60° → `[garde-fou rotation]`.
- **Kit incomplet** : un rôle sans animation (ex. « a_terre ») retombe sur un autre rôle avec un avertissement `[kit]`.
- **Textes** : sous-titres repliés/réduits pour tenir dans la zone de sécurité, au-dessus des bandes noires.

---

## 12. Ce qui a été corrigé pendant le portage

- Chemins en dur `/home/claude/work/...` (planches, `*_an.json`, `*_anims.json`, polices `film30/fonts`, sons `sfx4`/`film30`,
  musique, cache des décors) → `engine/paths.py` + `catalog.py`. Les anciens catalogues (`sonic_sa3_anims.json`, 128 anims ;
  `knuckles_anims.json`, 59 ; `metallix_anims.json`, 65) et les sons téléchargés sont **perdus** : remplacés par
  `catalogue/<clé>.json` (en cours) et `assets/sfx/` (en cours).
- Images désignées par `(groupe, k)` → ids `r<ligne>_<k>` ; planches déjà détourées (`sheet_rgba.png`).
- Bugs de la reconstitution : images d'impact jamais dessinées (`render` lisait une clé `fx` au lieu de `under`/`over`) ;
  `strike(..., cu=…)` utilisait une variable inexistante ; les nuages `puff` ignoraient leur type (`k=` au lieu de `kind=`) ;
  les projections faisaient tourner le sprite tête en bas (désactivé par défaut) ;
  `film.py` importait `smoke_to, mix_to, hud_track, shot, double_hit` absents de `moves.py` (les trois premiers sont réécrits,
  `shot` (projectile) et `double_hit` (coup à deux) ne le sont pas) ; décalage d'une image entre l'impact et l'image
  d'impact affichée ; OpenCV 5 refuse `BORDER_WRAP` dans `GaussianBlur` (flou périodique réécrit) ; cache des décors écrit de
  façon atomique (rendu parallèle).
- Moteur rendu générique (n'importe lequel des 9 persos) : `Stage` ne crée plus Evan/Erzo/Metallix en dur ; rôles et coups
  lus dans le catalogue ; `S.idle` = image fixe ; sous-titres « Nom: texte » ajoutés.
- Non porté : `film/film.py` (la chorégraphie de 3 min 32, écrite avec les noms des anciens catalogues ; à lire dans le pack
  comme modèle de découpage calé sur la musique) et les petits tests.

---

## 13. Ce qui manque pour le remake (30 min, 9 persos)

**Décors et lumière**
- Décors **intérieurs** et « numériques » : le serveur Discord vu comme un lieu (salons = salles, couloirs de données), décors
  de ville/campagne variés — rien de Paper Afterbell. Il n'y a aujourd'hui que le plein air peint (3 lumières) et des fonds
  abstraits. Prévoir des couches peintes génériques (murs, sol carrelé en perspective, objets au premier plan flous).
- Variantes de lumière par scène (jour, nuit, alerte rouge) **en gardant le contraste des persos** : contre-jour / contour
  lumineux automatique sur décor chargé (seul `outline` sombre existe).

**Interface Discord** (rien n'existe) : notifications qui glissent, messages de salon, **rôles** avec leur couleur
(propriétaire > fondateur > staff > membres), commandes, compteur de membres qui chute, **compte à rebours** du raid,
alerte « serveur attaqué », bannissement, avatars ronds. À faire en éléments `ui.*` (polices déjà là).

**Persos**
- **Échelles différentes entre planches** (Metallix ~54 px de haut contre ~33 px pour Evan ; les autres planches peuvent
  avoir une autre taille de pixel : à mesurer avec `hauteur_debout_px` des catalogues) : il faut une taille de pixel commune
  par plan ; `sprites.SCALE` existe mais une échelle non entière casse le rendu « gros pixels ».
  Choisir des facteurs entiers par planche et un zoom de plan adapté, et vérifier automatiquement la règle « même taille de
  pixel pour tous les persos d'un plan ».
- **9 persos** : rôles (`KIT_VOCAB`) et coups automatiques dès que les catalogues seront là, mais il faut pour chacun :
  couleur d'effets (`moves.SCHEME`, proposée), petite voix (`moves.VOIX` : rien pour Sasaki et Metallix), capacités propres
  (homing attack = Evan seulement, pas de vol ni de kamehameha pour Evan et Erzo) — à vérifier par un garde-fou.
- **Palette dorée** (forme super) et autres recolorations pour tous : `SKINS` ne connaît que les couleurs exactes des planches
  d'Evan et d'Erzo ; il faut une table par perso (ou une recoloration par teinte).
- Projectiles et attaques à deux (`shot`, `double_hit` de l'ancienne version) à réécrire.

**Mise en scène**
- **Gros plans de dialogue champ/contrechamp** : une aide « plan/contre-plan » qui respecte la règle des 180° (chacun garde
  son côté de l'écran), cadre le visage au tiers, laisse le sous-titre sous le visage, et gère les plans par-dessus l'épaule
  (`S.closeup` ne fait qu'un gros plan centré).
- Un format de **découpage plan par plan** (valeur de plan, mouvement, action, son, réplique) qui génère la scène, et une
  aide « carte des temps forts → images » pour caler coupes et impacts sur la musique.
- Transitions (fondu enchaîné entre plans, volet), filtre « vieux film » pour les flashbacks, neige de télé, glitch du
  hacker, reflet dans l'œil, fissures d'écran — à ajouter dans `fx.py`/`render.py`.

**Vue scanner** : la vue rouge existe (`hud_track`), à enrichir pour Metallix (fiches des persos avec leur rôle Discord,
« [DONNÉES COPIÉES] », analyse de la force cachée d'Hanane…).

**Garde-fous automatiques de pack/docs/06** (à coder dans un `engine/verif.py` qui lit le `.pk` après construction) :
- Contact : étendre la vérification à **tous** les coups (aujourd'hui seulement ceux de `S.strike`).
- Sens : attaquant tourné vers sa cible à l'image d'impact ; projectiles, éclats, traînées dans le bon sens.
- Boucles : compter les répétitions visibles d'une même animation de coup (max N).
- Continuité : pas de saut de position entre deux images sans coupe ; pas de perso qui sort du cadre sans raison.
- Lisibilité : contraste perso/décor minimum, pas plus de quelques secondes de quasi-noir ou de tout-rouge (à mesurer sur les
  images rendues), textes dans la zone de sécurité.
- Échelle : même taille de pixel pour tous les persos d'un plan.
