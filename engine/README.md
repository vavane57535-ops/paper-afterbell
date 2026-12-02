# Moteur de rendu (`engine/`)

Porté du moteur de la meilleure version précédente, **« Evan & Erzo vs Metallix »**
(`pack/anciennes_versions/evan_erzo_vs_metallix/code_reconstitue/engine/*.py`, plus `film/audio.py`, `film/rtool.py`,
`film/render_all.py`). Adapté au dépôt : plus aucun chemin en dur, sprites lus depuis `assets/sprites/<clé>/`, catalogues
depuis `catalogue/<clé>.json`, polices dans `assets/fonts/`. Python 3 + numpy + OpenCV + Pillow, sortie MP4 H.264 via ffmpeg.

Exemple qui tourne : `python3 -I engine/exemples/engine_smoke.py` → `out/engine_smoke.mp4` (5,5 s, 1920×1080, 30 i/s)
et `out/engine_smoke_*.png`. Effets et interface de la scène d'essai : `python3 -I engine/exemples/fxui_demo.py [section …]`
→ images de contrôle dans `out/fxui/` (§14).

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
| `sprites.py` | Découpe/aligne les images (orientation canonique : regarde à droite), ancres (pieds ou centre), recolorations (`SKINS`), point d'impact (`lead_point`) et bord du corps (`extent_toward`) pour le contact automatique. **Échelles à deux familles** (`FAMILLE`, `FACTEUR`, `base_scale`, `film_height`), point du **noyau** (`core_point`), **yeux** (`eye_points`), **tuyères** (`thruster_points`), **contour lumineux** en pixels de planche (`frame_rim`). |
| `gfx.py` | Dessin bas niveau : bruit fractal, mélanges, sprites prémultipliés, mise à l'échelle **au plus proche voisin** (agrandissement entier puis transformation), flou de mouvement, polygones anticrénelés, halos, courbes d'accélération (`ease`). |
| `camera.py` | Caméra monde → écran (`Cam`) : centre, zoom, roulis, hauteur d'horizon, tremblement, profondeur. |
| `backdrop.py` | Décors peints procéduraux (ciel, collines, sapins pixel art, sol en perspective façon mode 7, flou de profondeur) + marques au sol (brûlures, terre, cratères, fissures). Mis en cache dans `work/engine/cache/`. |
| `fx.py` | Effets (éclats, étincelles, arcs, anneaux, reflets, rayons, éclairs, auras, traînées, lignes de vitesse, flashs, images d'impact…). |
| `pixfx.py` | Effets pixel art : nuages de poussière / fumée / feu, débris. |
| `render.py` | Rendu d'une image : décor → ombres → effets « under » → persos (halo du contour lumineux, sprite, noyau/yeux) → effets « over » → fumée → effets « screen » → étalonnage, bloom, flou radial, aberration, vue scanner, vignette → effets « top » → fissures / éclats de l'écran partagé → glitch → bandes noires → interface → fondu. Écran partagé (v1 polygones, v2 diagonale avec une caméra par case). |
| `ui.py` | Interface : **sous-titres « Nom: texte »** (recette mesurée dans ses vidéos), boîte de dialogue avec portrait, titre VS, texte géant, panneau, **kit « Discord »** (compteur de membres, notification, pastille de rôle, avatar rond), **vue scanner v2** (visière, rouge monochrome, oscillogramme, réticule, cadres de visée, fiches, texte qui glitche, « DONNÉE COPIÉE »), ancienne vue scanner (v1). |
| `director.py` | `Director` (horloge, tâches, arrêt sur image, effets, interface, audio, liste d'affichage, caméras de cases, écran partagé en diagonale qui se brise, glitch, garde-fou d'échelle), `Actor` (perso : contour lumineux, noyau, yeux), `CamCtl` (caméra pilotée). |
| `moves.py` | `Stage` : chorégraphie (coups avec **contact au pixel**, réactions, chocs, explosions, gros plans, sous-titres + petites voix calées, auras, contour lumineux, noyau, viseur de homing, lance d'énergie, propulseurs, compteur de membres, notifications, **vue scanner v2** `S.scan`), + `smoke_to`, `mix_to`, `hud_track`. |
| `audio.py` | Mixage : musique + bruitages + petites voix aux images exactes, side-chain, sonie, limiteur. |
| `rtool.py` | Planches d'images, PNG pleine taille, encodage d'un intervalle. |
| `render_all.py` | Rendu parallèle par morceaux + assemblage ffmpeg + ajout du son. |
| `exemples/engine_smoke.py` | Scène d'exemple complète (le rendu de fumée). |
| `exemples/fxui_demo.py` | Mini-scènes de contrôle des effets et de l'interface de la scène d'essai (`out/fxui/`, §14). |

### Unités et repères
- **Monde** : x vers la droite, y vers le **haut**, unité = **1 pixel d'une planche de la famille « x3 »** (Evan, Erzo…).
  Le sol est y = 0. Evan et Erzo font 33-34 unités de haut ; Metallix (54 px de planche, famille « x2 », échelle 2/3)
  fait **36 unités** (§2). Toutes les mesures du moteur (`stand_h`, `hw`, `head`, `lead_point`, `extent_toward`,
  `core_point`…) sont en unités du monde.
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
planche → nouvelle couleur).

**Échelles : deux familles de planches** (`sprites.FAMILLE`, `sprites.FACTEUR`). Les planches n'ont pas la même taille de
pixel ; chaque famille a un facteur ENTIER (taille d'un pixel de planche au plan de référence) et des tailles relatives
crédibles (hauteur debout = `hauteur_debout_px` du catalogue × facteur) :

| Famille | Facteur | Persos (hauteur debout planche → « film ») | Échelle moteur |
|---|---|---|---|
| `x3` petites planches GBA natives (SA3, Sonic Battle) | ×3 | Sasaki 31 → 93 · Evan 33 → 99 · Erzo 34 → 102 · Ashura 35 → 105 · evan_alt 33 → 99 · erzo_alt 37 → 111 | 1 |
| `x2` grandes planches custom | ×2 | Luna 46 → 92 · Ink 48 → 96 · Hanane 49 → 98 · Metallix 54 → 108 · Darky 56 → 112 | 2/3 |

L'unité du monde reste 1 px d'une planche `x3` : un perso `x2` est dessiné à 2/3 (ses pixels font 2/3 de ceux d'Evan, dans
tous les plans). Au zoom z = 3, les deux familles tombent sur des pixels entiers (×3 et ×2). Propositions documentées :
Ashura `x3` (Sonic Battle, 1:1 natif : un peu plus grand qu'Evan), Luna, Ink, Hanane, Darky `x2` (planches custom) : Luna
un peu plus petite qu'Evan, Darky le plus grand. `sprites.film_height('metallix')` → 108. Une planche inconnue va en `x2` si
le perso debout fait ≥ 42 px. `sprites.SCALE['clé'] = k` impose une échelle (déconseillé : le garde-fou le signale).
Contrôle : `out/fxui/A_echelles_z3.png` (les 9 persos côte à côte à z = 3).
**Garde-fou** : dans un plan, deux persos d'une même famille à des tailles de pixel différentes (échelle × `sx`/`sy`) pendant
3 images → `[garde-fou échelle] image 2 (plan 1) : famille x2 à des échelles différentes : metallix x0.667, ink x1.000`
(message aussi gardé dans `D.warnings` et dans le `.pk`).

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
| `D.ui(type, dur, delay=0, **p)` · `D.ui_off(e)` | élément d'interface (§8) ; `delay` = images avant son apparition |
| `D.sfx(nom, vol, at=, pan=, rate=, delay=, dur=, fi=, fo=, start=)` | évènement audio (§9) ; `at=acteur` = panoramique auto |
| `D.glitch(dur=2, amt=1.0, jump=True, rgb=True)` | l'image « saute » (bandes horizontales décalées, couches RVB séparées, saut vertical) ; graine = image |
| `L = D.panel(cx, cy=None, z=4)` | caméra d'une **case** d'écran partagé (une `CamCtl` complète : `cut`, `to`, `follow`, `shake`…, mise à jour à chaque image) |
| `D.split_diag(L, R, ang=7, pos=0.5, width=17, push=0, white=None, show=None)` | **écran partagé en diagonale** (§6) ; chaque caméra recentrée sur SA case ; `show=[[E], [M]]` = chaque case ne montre que ses persos (et leurs effets attachés) |
| `D.go(D.split_set(dur, e, push=, pos=, ang=, width=))` · `D.split_off()` | anime / coupe l'écran partagé |
| `D.split_break(dur=22, at=None, crack=2, n=34, band=230, power=1)` | la diagonale **se brise comme une vitre** : fissures, puis éclats (morceaux de l'image figée) qui volent au-dessus du plan suivant (caméra principale) |
| `D.bg = dict(…)` · `D.post[…]` · `D.split = […]` | décor (§7), post-traitements, écran partagé (ancienne API) |
| `D.warnings` | messages des garde-fous (aussi dans le `.pk`) |

**Acteur** (`a = S.add('evan', x, y, face)` ou `D.actor(nom, clé, x, y, face, mid)`) :
- `a.play(spec, fps=None, loop=None, air=None, start=0, rate=1)` — `loop` : `'loop'`, `'once'`, `'pingpong'`
  (par défaut : celle du catalogue). `air` par défaut = ancre du catalogue.
- `a.pose(spec, k=0)` — **image fixe** (k-ième image de l'animation). `a.raw('r3_4')` — un id.
- `a.look(autre)`, `a.warp(x, y)` (téléportation sans flou), `a.flash(n, amt)` (blanc n images), `a.done()`.
- Attributs : `x, y, face, rot, sx, sy, alpha, white, mul (BGR), sil (silhouette BGR), add, skin, outline (contour sombre),
  visible, z (ordre d'affichage), shadow, jit (tremblement du perso), trail_n / trail_alpha / trail_sil / trail_step
  (images fantômes), noblur` (le flou de mouvement est automatique au-delà de 16 px/image à l'écran), **`d` (profondeur,
  §4 bis)**.
- `a.shadow` : `True` (défaut), `False`, ou **`dict(flat=0.2, amt=1.0)`** : ellipse plus ronde (0,5-0,7 en plongée, vue d'en
  haut) et plus opaque ; elle rapetisse et pâlit avec la hauteur (un perso qui descend voit son ombre grandir).
- `a.persp = True` : le perso grandit (`sx`/`sy`) parce qu'il **fonce vers la caméra** ; il sort du garde-fou d'échelle
  (sinon : `[garde-fou échelle]` dès qu'un autre perso de sa famille est dans le plan).
- Lumière (dict ou None, réglés par les aides `S.rim / S.core… / S.eyes`) : `rim` = contour lumineux
  `dict(color, amt, width (px de planche), light=(lx, ly) d'où vient la lumière, halo, halo_px, halo_color)` ;
  `core` = lueur du noyau `dict(amt 0..1, color, r, spill, hot)` ; `eyes` = lueur des yeux `dict(amt, color, r, streak)`.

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
| `S.snd(groupe)` · `S.blip(qui, pick=None)` | bruitage / petite voix (silence de tête sauté : la voix part à l'image même) |
| `S.rim(a, color='#cfe6ff', amt=0.75, light=(-1, 0.6), width=1, halo=0.35, keep_outline=False)` · `S.rim(a, None)` | **contour lumineux** (bord net côté lumière, en pixels de planche, + halo doux) ; `keep_outline=True` : le trait de contour sombre (luminance < 70) n'est **jamais** éclairci, la lumière tombe sur le premier pixel coloré derrière lui (en gros plan le contour reste noir au lieu de virer au gris mauve : à utiliser pour tous les persos « contour noir » ; le contour bleu-blanc de Metallix, lui, éclaire volontairement son trait) |
| `S.core(a, amt=1, dur=6)` · `S.core_pulse(a, n=1, period=24, peak=1, base=0.12)` · `S.core_blip(a, dur=5)` | **lueur du noyau**, ancrée au torse image par image (s'allume / pulse / flash à chaque coup reçu) ; tâches `'fx'` (continuent pendant l'arrêt sur image). `a.core['dark'] = 0..1` (après un `S.core`) : noyau **éteint**, l'emblème du torse s'assombrit (gris froid, sans lueur ; remis à 0 ou effacé au prochain `S.core`) |
| `S.eyes(a, amt=1, dur=8, streak=0)` | lueur des yeux rouges (`streak` > 0 : traînée horizontale) |
| `S.homing_lock(cible, dur=18, r=None)` | **viseur bleu** de la homing attack (Evan seulement) qui claque sur la cible |
| `S.spear(a, dur=60, palm='lead', up=9, ang=90, ang_to=None, turn=None, length=46, form=14, style='vector', px=None)` | **lance d'énergie** rouge et noire qui se forme au-dessus de la paume puis pivote pour viser ; `style='pixel'` = effet `spear_px` (pixel art, conseillé : `up=0, length=28, w=1.8`) |
| `S.thrusters(a, dur, power=1, ang=None, size=0.42)` | **flammes des propulseurs** (images de la planche) sur les semelles, opposées au mouvement |
| `e = S.members(9)` · `S.members_set(e, 8)` | **compteur « MEMBRES : 9 »** en haut à droite (le chiffre défile et clignote en rouge quand il change) |
| `S.notify(qui, texte, dur=90, role=None, title=None, slot=0)` | **notification** en haut à droite (avatar rond, nom couleur du rôle, pastille de rôle) |
| `S.scan(n, target=, who=, label=, lock_at=10, card=, msg=, copy=, roles=, roles_label=, tint=1, glitch_at=(), max_s=2, roles_size=None)` | **vue scanner v2** de Metallix (§8) ; `roles` / `roles_label` peuvent être des **fonctions de i** (image relative) : compteur qui bascule (« COPIES 2/8 » -> « 3/8 ») ; `roles_size` = taille de la légende (défaut 74) |
| `smoke_to(S, dens, dur)` · `mix_to(S, variante, amt, dur)` · `hud_track(S, n, cibles, msg, prog)` | fumée plein écran, fondu de décor, ancienne vue scanner (v1) |

---

## 4 bis. Profondeur par perso (`a.d`) — persos étagés dans le décor

Chaque acteur a une **profondeur** `a.d` (unités monde, défaut 0 = le plan du jeu ; **+ = plus loin** vers le fond, **- = plus
près** de la caméra). Le rendu le place exactement comme le décor peint place un objet à cette profondeur :
- **ligne de sol propre** : ses pieds se posent sur le sol à la profondeur d (plus haut à l'écran quand il est loin, plus bas
  quand il est près ; en plongée l'écart vertical est grand) ;
- **échelle** : il rapetisse avec la distance (`s = z · D / (D + d)`, D = distance de la caméra, la même que le décor :
  `decor_ecole.distance(vue, z)` pour les décors « école », 300 sinon) ; le garde-fou d'échelle n'est pas concerné ;
- **flou de profondeur** : même formule que le décor (`decor_ecole.coc`), net au plan d = 0 (`gfx.warp_pm(..., soft=σ)`) ;
- **ordre d'affichage** : du plus loin au plus près, puis `a.z` à profondeur égale (un perso au fond n'est jamais dessiné
  devant un perso du premier plan) ;
- **ombre** au sol à sa profondeur ; **effets attachés** (`D.fx(..., attach=a)`) : ils prennent sa profondeur ; un effet non
  attaché peut recevoir `d=` dans ses paramètres (`D.fx('puff', 30, 'under', x=…, y=…, d=60, …)`).

```python
L.d = 100; A.d = 40; DK.d = 70          # Luna et Ashura à terre au second plan, Darky sous le préau
E.d = -44                               # amorce : Evan au premier plan, flou, d'un contrechamp par-dessus l'épaule
```
Fonction : `render.depth_cam(cam, d, bg)` → (caméra équivalente, sigma du flou). Le contact au pixel (`S.strike`,
`S.contact_px`) ignore `d` : deux persos qui se battent restent à la même profondeur. Pour un gros plan, on remet le
perso à d = 0 (les aides de cadrage raisonnent au plan 0). Démonstration : la scène d'essai (`scenes/essai.py`, plan-masque en
tête de `build()`) : plans 1, 9a (plongée : Evan 80 unités au fond, la trajectoire d'Erzo passe loin devant lui), 9b, 12, 21
(plongée), 25a, 25c. Attention : en vue de profil (`hc` 20-40), 16 à 60 unités de profondeur ne font que quelques dizaines
de pixels d'écart vertical (`hc · z · d / (D + d)`) : deux persos qui se croisent à des profondeurs voisines se
**traversent** à l'écran. Pour une vraie séparation, une caméra haute (plongée, `hc` ≈ 560) ou un grand écart de profondeur.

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
| `cam.shake(amp_px=14, dur=10)` | tremblement qui décroît ; **alterné** : le signe horizontal change à chaque image n du tremblement ((-1)^n), le vertical toutes les 2 images ; pendant un **arrêt sur image** il passe en **diagonale** (vertical ≈ 2 × horizontal, de signe opposé) — recette MunkyBoi §5 ; `cam.alt = False` pour l'ancien tremblement aléatoire |
| `cam.jx`, `cam.jy` | caméra **à l'épaule** : décalage écran (px) ajouté à chaque image, sans toucher au cadrage ni au suivi (une tâche le fait dériver de ±4-6 px à 2-3 Hz ; voir `handheld` dans `scenes/essai.py`) |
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
| `shade` | dégradé plein écran SANS bord (pas une boîte) qui assombrit ou éclaircit une bande de l'image (sous un sous-titre peu lisible sur son fond). **Dans la couche `'under'`, il ne touche que le décor** (les persos sont dessinés après) : c'est la couche à utiliser sous un sous-titre, jamais `'top'` (le bas des sprites deviendrait laiteux) | `y0, y1` (fractions de H : transparent à y0 -> `amt` à y1), `amt, color` (BGR), `fadein, fadeout`, `x0, x1, soft` (fenêtre horizontale à bords doux, fractions de W : lueur limitée au bloc du texte) |
| `jag` | éclat plat dentelé (images d'impact) | `x, y` ou `sx, sy`, `r, n, rin, color, alpha, ax, ay, rot` |
| `rays` | rayons divins | `x, y` ou `sx, sy`, `n, len, color, alpha, spin, fadein, fadeout` |
| `streak` | trait de vitesse entre deux points (dash, téléportation) | `x, y, x2, y2, w, scheme, alpha` |
| `motes` | particules d'ambiance (feuilles, braises, poussière) | `n, kind` (`leaf`/`ember`/`dust`), `wind, cols, size, alpha, fadein, fadeout` |
| `puff` | nuage pixel art | `x, y, kind` (`dust_s/m/l/xl, skid, fire_s/m/l/xl, smoke_m/l/xl, dark_l, white_m, blue_m, ember_m`), `scale, flip, vx, vy, alpha, mul, rot` |
| `debris` | débris pixel art | `x, y, n, speed, ang, spread, g, pal` (`rock/grass/metal/dark`), `size, ground` |
| `homing_lock` | viseur BLEU de la homing attack (Evan) : arrive ×2,3 tourné de 45°, se resserre en 3 images (rebond 0,88), « clac » (anneau qui s'ouvre), clignote à la fin ; traits opaques (reste bleu sur tout décor) | `x, y` (ou `attach=cible, off=(0, mid)`), `r` (monde), `color`, `blink` |
| `spear` | LANCE D'ÉNERGIE rouge et noire, dessin lisse (ancienne version) : filaments qui convergent, la lance s'allonge, pivote pour viser | `x, y` (centre, ou talon si `anchor='back'`), `ang`, `ang_to`, `turn=(t0, t1)`, `len, w, form, palm, scheme ('chaos'/'blue'), fadeout` |
| `spear_px` | **LANCE D'ÉNERGIE en PIXEL ART** (à utiliser) : dessinée à la résolution d'une planche (`px` = taille d'un pixel en unités monde, 2/3 = pixel de Metallix) puis agrandie au plus proche voisin comme les sprites ; contour sombre, bord rouge vif qui crépite, cœur noir parcouru d'une veine qui ondule, éclats blancs qui scintillent, étincelles en pixels qui tombent, pixels d'énergie qui convergent pendant la formation ; elle SORT de la paume (talon en `x, y`) et s'allonge vers la pointe | `x, y` (talon), `ang` (90 = vers le haut), `ang_to`, `turn=(t0, t1)`, `len` (28), `w` (demi-largeur, 1,7-2), `px`, `form` (16), `palm`, `scheme`, `fadeout`, `dissolve=(âge, n)` (se défait pixel par pixel), `glow` |
| `thruster` | flammes de propulseurs : images `flammes_propulseur` de la planche de Metallix (catalogue, effets) sur les bouts des semelles mesurés image par image, orientées à l'opposé du mouvement (angle lissé), + lueur ; repli HD sobre si la planche n'a pas d'effet | `attach=acteur` (remplit `pts, ang, k`) ou `pts=[(x, y)], ang` ; `power, size, fps, glow, fadein, fadeout, vmin, turn` |

Effets composés (`Stage`) : `S.impact` (4 puissances : éclat, étincelles, anneau, flash, zoom, tremblement, roulis, flou
radial, aberration), `S.kw_frames` (2 images d'impact noir/blanc), `S.impact_cu` (gros plan d'impact sur fond de vitesse),
`S.clash` (choc des deux), `S.crash` (impact au sol + cratère), `S.boom` (explosion), `S.aura`, `S.land_fx`, `S.dusty`
(poussière sous les pieds), `S.tele` (dash instantané).

Post-traitements (`D.post[…]`) : `smoke` (`dens, pal, seed, speed` ; fondu avec `smoke_to(S, dens, dur)`), `grade`
(`mul` BGR, `sat, con, lift`, **`curve`** (courbe en S 0..1, `pivot`), **`shadows` / `highlights`** (teintes BGR ajoutées aux
ombres / hautes lumières : ombres violettes, or du couchant), **`floor=(y0, amt, couleur)`** (dégradé sombre du bas de l'image)),
`bloom` (défaut activé) / `bloom_gain`, `vignette` (0.3), `letterbox` (`S.bars(True)`),
`hud` (vue scanner : `v=2` -> `ui.scanner` via `S.scan`, sinon l'ancienne `ui.hud` via `hud_track`), `glitch` (`D.glitch`),
`fade` (`(couleur, 0..1)`).

**Écran partagé v2 (diagonale)** — recette MunkyBoi (`analysis/ref_munkyboi.md` §11) : trait noir de 17 px incliné de 7°,
coupe l'écran au milieu ; chaque case est un plan indépendant avec SA caméra, recentrée sur la case (plus besoin de décaler
`cx`) ; `show` évite qu'un perso apparaisse dans les deux cases quand ils se rapprochent ; `white={0: 1}` = la case gauche
entre en blanc 1 image ; `push` 0..1 fait glisser le centre de chaque case vers le trait (les deux persos convergent).
```python
L = D.panel(cx=E.x, z=7); R = D.panel(cx=M.x, z=7)
L.follow(E, z=7, sp=0.35); R.follow(M, z=7, sp=0.35)
D.split_diag(L, R, ang=7, white={0: 1}, show=[[E], [M]])
D.go(D.split_set(40, push=0.55))                     # les cases glissent l'une vers l'autre
yield 44
cam.cut(cx=0, cy=cam.cyg(5) + 4, z=5)                # le plan d'après (caméra principale)
D.split_break(dur=24, crack=2)                       # 2 images de fissures, puis les éclats volent 24 images
D.sfx('puissance/verre/verre_fracas_01', 1.0)
```
L'ancienne API `D.split = [(tuple_caméra, polygone écran), …]` marche toujours (seuls les bords entre cases sont tracés).

---

## 7. Décors disponibles

| `D.bg` | Décor |
|---|---|
| `dict(kind='world', variant='gold')` | coucher de soleil violet/rose/or, collines, sapins, herbe (celui de la version 3 min 32) |
| `variant='storm'` | ciel d'orage rouge/noir (arrivée du méchant, rage) |
| `variant='dawn'` | matin bleu clair (fin, apaisement) |
| `…, mix=('storm', 0.6)` | mélange de deux variantes (fondu avec `mix_to(S, 'storm', 0.88, 70)`) |
| `…, dim=0.4, dim_color=(0,0,0)` | assombrir le décor (charge, tension) sans toucher aux persos |
| `…, grade=dict(…)` | **étalonnage du décor seul** (mêmes clés que `D.post['grade']`), appliqué avant que les persos soient dessinés : le décor devient plus sombre, plus contrasté, plus saturé, et les persos « claquent » dessus. Réglage « crépuscule » de la scène d'essai : `GRADE_BG` / `GRADE_POST` dans `scenes/essai.py` (mesures avant/après dans le rapport du tour) |
| `…, dof=…, blur_x=…` | flou de profondeur imposé / flou horizontal (sinon automatiques) |
| `dict(kind='streak', pal='orange', ang=0, speed=90)` | fond abstrait de vitesse (piqué, dash) ; `pal` : `blue, sky, orange, red, purple, green, gold, dark, white` |
| `dict(kind='radial', pal='green', sx, sy, speed)` | fond de zoom radial |
| `dict(kind='void', top='#000000', bottom=…)` | fond uni / dégradé |

Une nouvelle variante peinte = une entrée dans `backdrop.PAL` (couleurs du ciel, nuages, collines, arbres, herbe) ; elle est
peinte au premier usage puis mise en cache (`work/engine/cache/bg_<variante>_<empreinte>.npz`). Marques au sol :
`D.decal('crater'|'scorch'|'dirt'|'crack', x, profondeur, rayon)`.

---

## 8. Sous-titres et interface

**Sous-titres dans le style de l'utilisateur** (`ui.subtitle`) — recette **mesurée au pixel sur ses vidéos**
(`analysis/ref_serveur.md` §2, images `analysis/stills/serveur/14-16`) : « Nom: texte » en casse normale, **nom et texte de
la même couleur**, **Montserrat Medium** (`montm`, `assets/fonts/Montserrat-Medium.ttf` ; l'effet « très gras » vient du
contour), **contour plein extérieur = 0,12 × hauteur des majuscules**, interligne 1,48 × maj., **1 ou 2 lignes** équilibrées
et centrées (jamais 3 : la taille baisse d'abord), bloc **ancré par son centre vertical**, largeur ≤ 1680 px contour compris
(marges de 120 px : jamais rogné, lui touche presque les bords), bas du bloc au-dessus des bandes noires, **pas d'ombre, pas
de boîte**. **Apparition et disparition sèches** : visible à 100 % dès sa première image, la petite voix démarre à cette
image-là (§9) ; **la réplique suivante remplace la précédente à l'image même** (`S.sub` coupe l'ancienne). Durée de lecture
par défaut mesurée chez lui : **0,82 s + 0,041 s par caractère** (≥ 1,33 s).

| `pos` (`ui.SUB_PRESETS`) | Quand | Taille de police (maj.) | Contour | Interligne | Centre du bloc |
|---|---|---|---|---|---|
| `'bas'` (défaut) | gros plans de dialogue (son style le plus fréquent, « en GROS ») | 124 px (87 px = 8,1 %) | 10 px | 129 px | y = 905 |
| `'haut'` | plans larges / de groupe, ou bas occupé | 86 px (60 px = 5,5 %) | 7 px | 90 px | y = 150 |
| `'cri'` | réplique courte criée, **1 ligne** (sinon repasse en `'bas'`) | 155 px (108 px = 10 %) | 13 px | — | y = 905 |

```python
S.sub('evan', "T'es prêt à perdre, Erzo ?")             # non bloquant, durée de lecture auto (0,82 s + 0,041 s/caractère)
yield from S.say('erzo', 'Même pas mal.')                # bloquant
S.sub('darky', 'BORDEL SASAKI !!!', pos='cri')           # 1 ligne très grosse
S.sub('hanane', 'Tout ça pour ça.', pos='haut', x=700)   # plan de groupe : en haut, décalé vers la zone vide
S.sub('evan', '…Hein ?', delay=4, voice=1)               # sous-titre ET voix 4 images plus tard ; 2e fichier de voix
S.sub('evan', 'Ok. À moi.', x=1420, maxw=900)            # bloc plus étroit posé à droite : le perso (même couleur) est au tiers gauche
S.sub('metallix', 'Merci.', yc=940)                      # centre vertical du bloc imposé (px) ; jamais rogné quand même
```

| Perso | Remplissage | Contour |
|---|---|---|
| Evan | `#003fe8` | noir |
| Erzo | `#fd1d00` | noir |
| Ashura | `#f71f22` | noir |
| Hanane | `#00b400` | noir |
| Luna | `#d7bce4` | `#80305c` |
| Darky | `#ec1c1c` | `#fedb00` |
| Ink | `#e0dfdf` (clair) | `#7c8a97` (gris-bleu) |
| Sasaki | `#ffa400` (**proposition** : orangé, distinct des rouges) | noir |
| Metallix | `#ffffff` (**proposition**) | `#d00000` |

(table `ui.SUB` : couleurs **mesurées** sur la vidéo décodée, `analysis/ref_serveur.md` §2.3 ; elles corrigent le doc 02,
où **Ink était inversé** — remplissage clair, contour foncé — et Luna un peu différente). Contrôle : `out/fxui/G_sous_titres.jpg`
(les répliques de la scène d'essai, les 3 préréglages), `G_sous_titre_2_lignes.png`, `G_sous_titre_haut.png`.

Autres éléments (`D.ui(type, durée, **p)`) : `dialog` (boîte inclinée avec portrait animé et nom ; `S.say(..., box=True)`),
`title_vs` (`a, b, ca, cb`), `big_text` (`text, x, y, size, fill, stroke, font, mode='slam'|'fade'|'type'`), `panel`
(polygone), `members`, `notify` (ci-dessous).

**Kit « Discord »** (sans logo ni marque ; gris d'interface sombre génériques `ui.KIT`) :
- `ui.ROLES` : rôle -> (nom, couleur **proposée**) : propriétaire `#f0b232`, fondateur `#e67e22`, staff `#3aa0ff`,
  ancien staff, ancienne fondatrice, membre `#99aab5`, intrus `???` `#d00000`. `ui.MEMBER_ROLE` = rôle **affiché** de chacun
  (Evan propriétaire, Ink fondateur, Ashura/Luna staff, Erzo/Hanane/Sasaki/Darky membres, Metallix intrus).
- **Compteur** `D.ui('members', None, n=9)` / `S.members(9)` : pastille sombre en haut à droite (marge 3,5 % / 4,5 %),
  icône « deux personnes », « MEMBRES : 9 » en Montserrat Bold 40 px (3,7 % de la hauteur : lisible sur téléphone) ;
  `S.members_set(e, 8)` : l'ancien chiffre monte et s'efface, le nouveau arrive par le bas en rouge, point rouge qui pulse.
  Apparition sèche (`fade=n` pour un fondu). Tant qu'il est à l'écran, un sous-titre `pos='haut'` descend sous lui.
- **Notification** `S.notify('luna', 'a quitté le salon #général', slot=1)` : carte arrondie qui glisse depuis la droite
  (7 images) sous le compteur, liseré et nom de la couleur du rôle, pastille de rôle, avatar rond, 2 lignes max.
- Briques : `ui.role_pill(dst, x, y, rôle, size)` (pastille : rond de couleur + nom), `ui.avatar_pm(qui, d, fond, mono=None|'red'|'white')`
  (avatar ROND : la tête du perso prise sur sa meilleure pose de dialogue, gros pixels), `ui.rrect(...)` (rectangle arrondi).

**Vue scanner v2 de Metallix** (`S.scan`, recette `analysis/ref_munkyboi.md` §3) : image en **rouge monochrome**
(luminance mêlée à la valeur + contraste local : les persos restent lisibles ; noir `#1a0100` → clairs `#e2…`), lignes de
balayage (période 6 px), **visière en parabole** (3,3 % → 7,7 % de la hauteur, haut et bas), **oscillogramme** redessiné à
chaque image (x 2,3-26,7 %, y 9,6-23,3 %), jauge verticale, radar discret, **réticule** rose pâle (Ø 12,5 % h, arcs, croix)
qui dérive puis file vers la cible avec un petit dépassement (ressort amorti), **cadre de visée** : petit cadre qui clignote
2 images → rien 3 images → grand cadre rayé `#be0f00` bord `#fff9f0` qui « pop » de 50 à 100 % en 5 images en glissant de
13 % vers le bord (côté fixé au verrouillage), avatar rouge dedans ; grappe de **losanges des rôles** en haut à droite
(copiés = vifs) ; **fiche** façon messagerie (liseré couleur du rôle, avatar rond, NOM, pastille de rôle 44 px, ligne tapée en
police pixel 64 px ; `edge='#ff1a10', edge_w=7, fond=(4, 0, 60)` : la fiche qui « claque » en rouge sur la cible), placée une fois pour toutes à côté du cadre sans couvrir la cible ; zone de texte du bas (barre blanche, VT323
86 px = 4,5 % h, lettres espacées) ; textes réduits pour tenir dans la zone de sécurité.
```python
roles = [('evan', ''), ('ink', ''), ('ashura', 'copie'), ('luna', 'copie'), ('erzo', 'cible'), …]
S.scan(42, target=K, lock_at=9, roles=roles, roles_label='COPIES 2/9',
       card=dict(threat='MENACE : NÉGLIGEABLE', t0=18))                                  # plan 4 : ERZO — MEMBRE — MENACE
S.scan(36, msg=dict(text='ANALYSE', mode='analyse', then='AUCUNE DONNÉE', t_switch=14),
       glitch_at=(15, 23, 30))                                                           # plan 7 : texte qui glitche, image qui saute 3 fois
S.scan(60, tint=0.0, copy=dict(label='VITESSE DU PROPRIÉTAIRE', who='evan', t0=6))       # plan 17 : interface rouge sur l'image en couleurs
```
`msg` : `mode='plain'|'type'|'analyse'|'glitch'`, `plate=True` (plaque sombre derrière), `size`, `y` (fraction de H), `stable_at`
(image à partir de laquelle le texte « then » ne glitche plus : il reste net et lisible). `copy` : cadre de la donnée copiée
(avatar + pastille de rôle, seule couleur), barre de copie blanche qui se remplit (`fill` images), flash, texte tapé.
`ui.glitch_text(...)` : texte qui glitche par salves de 4-6 images (caractères remplacés, tranches décalées, double rouge).
Garde-fou : plus de `max_s` (2 s) → `[garde-fou rouge]`. L'image 0 de la vue est posée tout de suite (pas de retard d'une
image sur la coupe) et une vue qui en remplace une autre n'est pas effacée par la fin de la précédente.
Ancienne vue (v1) : `hud_track(S, n, [(acteur, 'EVAN', verrouillage, statut)], msg, prog)`.
Polices (`assets/fonts`, OFL) : `montm` (Montserrat Medium : sous-titres), `mont` (Montserrat ExtraBold), `montb` (Black), `montbold`, `monts`, `anton`, `bangers`,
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
- **Petites voix calées sur le sous-titre** : `S.sub` pose le sous-titre ET la petite voix à la même image (`D.f + delay`,
  `delay` décale les deux) ; le sous-titre est visible à 100 % dès cette image ; le silence de tête de chaque fichier est
  sauté (`moves.voice_onset` : premier échantillon à -20 dB sous la crête, moins 8 ms ; ex. `darky_0603_1` : 118 ms de
  silence). Mesuré dans le mixage (`fxui_demo.py voix`) : la voix part **+4 à +8 ms** après l'image du sous-titre (< 1/4
  d'image) pour Erzo, Darky, Evan (avec `delay=4`), Metallix et Ink. Sasaki et Metallix (absents de `moves.VOIX`) prennent
  les vrais enregistrements de `assets/sfx/voix/<clé>/catalog.json` marqués `petite_voix` (de préférence
  `selection_conseillee`) ; `voice=` / `pick=` impose un fichier.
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
  `[garde-fou contact]`. L'image d'impact est forcée à l'écran pendant l'arrêt sur image. La scène d'essai ajoute :
  recouvrement > 15 px → `[garde-fou contact]` (les corps se rentrent dedans), placement par recherche sur les images
  réellement affichées (`place_contact`), et `[garde-fou corps]` : hors contact et arrêt sur image, deux combattants à la
  même profondeur ne se recouvrent jamais de plus de 12 px.
- **Sens** : l'attaquant se tourne vers sa cible (`look`) ; éclats, étincelles et arcs partent dans le sens du coup.
- **Boucles** : une animation du catalogue jouée en boucle alors que `boucle` ≠ `propre`, ou une attaque/dégât/KO/mort en
  boucle → avertissement `[garde-fou boucle]`. `S.idle` pose une **image fixe** (pas d'effet GIF).
- **Images fixes interdites** : `a.pose`/`a.raw` sur une image `a_eviter` du catalogue → `[garde-fou image fixe]`.
- **Jamais à l'envers** : les projections (`S.launch`, `S.spike`, réaction `up`) ne font plus tourner le sprite en continu
  (l'ancienne version le faisait : un perso tête en bas se lit comme « à l'envers ») ; léger basculement `tilt` à la place,
  la culbute doit venir des images `projete` du catalogue. Un perso tourné de plus de 60° → `[garde-fou rotation]`.
- **Kit incomplet** : un rôle sans animation (ex. « a_terre ») retombe sur un autre rôle avec un avertissement `[kit]`.
- **Textes** : sous-titres repliés/réduits pour tenir dans la zone de sécurité, au-dessus des bandes noires ; textes de
  l'interface (fiches, messages du scanner, notifications, compteur) réduits (`ui.fit_size`) et gardés dans `ui.SAFE`.
- **Échelle** : deux persos d'une même famille de planches à des tailles de pixel différentes dans un plan →
  `[garde-fou échelle]` (§2). Le contact au pixel (`contact_px`) et toutes les mesures tiennent compte de l'échelle.
- **Rouge** : une vue scanner plus longue que `max_s` (2 s par défaut, la référence ne dépasse jamais 4,5 s) →
  `[garde-fou rouge]`.
- La scène d'essai ajoute (fin de `build()`, sur les listes d'affichage) : **`[garde-fou premier contact]`** (sur les 3 images
  qui précèdent chaque impact, l'attaquant ne touche pas encore sa cible : le coup touche pour la première fois À l'image
  d'impact ; l'aide `keep_clear(mover, other, n)` recule le perso tant que les images affichées se recouvrent) et
  **`[garde-fou géographie]`** (dans un plan large ou moyen de la cour, tout perso du plan-masque dont la place tombe dans le
  cadre doit être dessiné : personne ne « disparaît » d'un plan à l'autre).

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
- Variantes de lumière par scène (jour, nuit, alerte rouge) **en gardant le contraste des persos** : le contour lumineux
  existe (`S.rim`), mais il faut le régler par décor (couleur et direction de la lumière du décor, automatiquement).

**Interface Discord** : compteur de membres, notification, pastille de rôle et avatar rond existent (§8). Il manque :
messages de salon (liste de messages qui défilent), commandes (`/ban`), **compte à rebours** du raid, alerte « serveur
attaqué », bannissement, logs ; et la vraie palette de rôles de son serveur (couleurs proposées dans `ui.ROLES`).

**Persos**
- Échelles : la règle à deux familles et son garde-fou existent (§2) ; **à faire valider par l'utilisateur** (tailles
  relatives, surtout Darky et Luna). Les persos `x2` tombent sur des pixels non entiers hors des zooms multiples de 3/2
  (rendu net quand même : agrandissement entier puis interpolation).
- Noyau / tuyères / yeux : estimés automatiquement (composantes rouges du sprite) ; contrôle `out/fxui/B_points_noyau_tuyeres.png`.
  Pour une image où l'estimation tombe mal, renseigner `sprites.CORE[('metallix', 'rXX_Y')] = (x, y)` (point mesuré sur la
  planche) ou `sprites.THRUST[…] = [(x, y), …]`.
- **9 persos** : rôles (`KIT_VOCAB`) et coups automatiques dès que les catalogues seront là, mais il faut pour chacun :
  couleur d'effets (`moves.SCHEME`, proposée), petite voix (Sasaki et Metallix : enregistrements de `assets/sfx/voix/` pris
  automatiquement, à faire valider), capacités propres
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
- Transitions (fondu enchaîné entre plans, volet), filtre « vieux film » pour les flashbacks, neige de télé, reflet dans
  l'œil, fissures d'écran **plein cadre** — à ajouter dans `fx.py`/`render.py` (le glitch `D.glitch`, les fissures et le bris
  du trait d'écran partagé existent).
- Écran partagé à **3 cases ou plus** et cases qui entrent/sortent en glissant (seule la diagonale à 2 cases existe).

**Vue scanner** : la v2 existe (`S.scan` : visière, réticule, cadres, fiches, « ANALYSE… AUCUNE DONNÉE », « DONNÉE
COPIÉE »). Il manque : la variante « visière fêlée » (fissures noires), la variante « SIGNAL INTERFERENCE » (bandes décalées
en continu), les cadres de PLUSIEURS cibles verrouillées l'une après l'autre (+19 puis +4 images), l'analyse de la force
cachée d'Hanane, et des sons de bips réels branchés par la scène (`assets/sfx/tech/`).

**Garde-fous automatiques de pack/docs/06** (à coder dans un `engine/verif.py` qui lit le `.pk` après construction) :
- Contact : étendre la vérification à **tous** les coups (aujourd'hui seulement ceux de `S.strike`).
- Sens : attaquant tourné vers sa cible à l'image d'impact ; projectiles, éclats, traînées dans le bon sens.
- Boucles : compter les répétitions visibles d'une même animation de coup (max N).
- Continuité : pas de saut de position entre deux images sans coupe ; pas de perso qui sort du cadre sans raison.
- Lisibilité : contraste perso/décor minimum, pas plus de quelques secondes de quasi-noir ou de tout-rouge (à mesurer sur les
  images rendues), textes dans la zone de sécurité.
- Échelle : fait (Director, à chaque image) ; à reprendre dans `verif.py` pour l'avoir dans un rapport.

---

## 14. Effets et interface de la scène d'essai (contrôle)

Toutes ces briques servent à tout le film. `python3 -I engine/exemples/fxui_demo.py [echelles lumiere scanner discord split
effets soustitres voix]` les construit sur de petites scènes et écrit les images de contrôle dans `out/fxui/` :

| Ajout | API | Images de contrôle |
|---|---|---|
| Échelles à deux familles + garde-fou | `sprites.FAMILLE/FACTEUR/base_scale/film_height`, `Director._guard_scale` | `A_echelles_z3.png` |
| Contour lumineux (rim light) | `S.rim(a, '#cfe6ff', amt, light, width, halo)` ; `Actor.rim` ; `Sheet.frame_rim` | `B_contour_noyau_yeux.jpg` |
| Lueur du noyau ancrée au torse + yeux | `S.core / S.core_pulse / S.core_blip / S.eyes` ; `Sheet.core_point / eye_points`, `sprites.CORE` | `B_noyau_pic.png`, `B_tgp_noyau_yeux.png`, `B_points_noyau_tuyeres.png` |
| Vue scanner v2 (plans 4, 7, 17) | `S.scan(...)`, `ui.scanner`, `ui.glitch_text`, `D.glitch` | `C_scanner_plan4_*`, `C_scanner_plan7_*`, `C_scanner_plan17_*` |
| Compteur « MEMBRES : 9 », notifications, pastilles de rôle, avatars | `S.members / S.members_set / S.notify`, `ui.role_pill / avatar_pm / ROLES / MEMBER_ROLE` | `D_discord_*` |
| Écran partagé en diagonale qui se brise | `D.panel`, `D.split_diag`, `D.split_set`, `D.split_break` | `E_ecran_partage_bris.jpg`, `E_ecran_partage.png`, `E_bris_vitre.png` |
| Viseur bleu de la homing attack | `S.homing_lock(cible)`, effet `homing_lock` | `F_viseur_homing*.{jpg,png}` |
| Lance d'énergie rouge et noire | `S.spear(a, ...)`, effet `spear` | `F_lance_energie.{jpg,png}` |
| Flammes des propulseurs (images de la planche) | `S.thrusters(a, dur, power)`, effet `thruster`, `Sheet.thruster_points`, `sprites.THRUST` ; suivent `a.sx/a.sy` (perso qui grandit en fonçant vers la caméra) | `F_propulseurs*.{jpg,png}` |
| Sous-titres « Nom: texte » (recette de `analysis/ref_serveur.md`) | `S.sub(qui, texte, pos='bas' / 'haut' / 'cri', x=, delay=, voice=)`, `ui.subtitle`, `ui.SUB`, `ui.SUB_PRESETS`, `ui.SUB_STYLE`, `ui.subtitle_layout` | `G_sous_titres.jpg`, `G_sous_titre_*.png` |
| Petites voix calées sur le sous-titre | `S.sub(..., delay=, voice=)`, `S.blip(..., pick=)`, `moves.voice_files`, `moves.voice_onset` | `voix_mix.wav` + mesure affichée |

---

## Décor : la cour de l'école

Module : `engine/decor_ecole.py` (enregistré par **une** ligne à la fin de `backdrop.py`). Décor D2 du film, « la cour de
l'école en papier », **design original** (rien de Paper Afterbell) : une école de papier et de carton façon livre animé —
murs en papier de cahier (lignes bleues, marge rouge, panneaux pliés), traits de crayon qui débordent aux angles, coins
cornés, toits en papier plié en accordéon, piliers en carton ondulé scotchés, arbres découpés en trois épaisseurs de papier,
tour de l'horloge en blocs de carton avec un cadran de papier qui luit et une girouette en avion de papier, gravier clair.
Peint procéduralement en calques à des profondeurs réelles (ciel ≈ 6000, tour 1340, bâtiments 1180-1420, arbres 470-720,
barrière 330, préau 6-250, sol en perspective, premier plan devant les persos) avec **flou de profondeur** : seul le plan
des persos est net. Images de contrôle : `python3 -I engine/exemples/decor_ecole_controle.py` → `out/decor/*.png`.

### Appel

```python
from engine import decor_ecole as de
D.bg = de.bg('cour', 'crepuscule')                       # = dict(kind='world', variant='ecole.cour.crepuscule')
D.bg = de.bg('cour', 'coucher', miroir=True)             # décor en miroir (préau à droite) : contrechamp / sens de l'action
D.bg = de.bg('cour', 'crepuscule', mix=('nuit', 0.3))    # mélange de deux lumières (même dessin : le fondu = la lumière change)
mix_to(S, 'ecole.cour.nuit', 1.0, 90)                    # fondu animé crépuscule -> nuit (moves.mix_to)
D.bg = de.bg('tour', 'crepuscule', dof=6.0, dim=0.3)     # dof / dim / blur_x comme les autres décors
```
Toujours `kind='world'` (ombres des persos et marques au sol). Nom de variante : `ecole.<vue>.<lumière>[.miroir]`.

### Vues

| Vue | Contenu | Repères monde (x, y haut, d = profondeur) | Caméra conseillée |
|---|---|---|---|
| `cour` | **plan large de la cour** : tour de l'horloge au centre au fond (x ±100, d 1340, cadran à y 500), corps central et ailes (d 1180-1420, x ±2400), gymnase à toit en arche (x 1450-2380), arbres (d 470-720, centre dégagé), barrière de papier, bancs, projecteurs (x 400, 1250, 2150, -1480 ; d 330), **préau à gauche** : x -1080…-188, piliers en carton à x = -200, -345, -490, -635, -780, -925, -1066 (d 6, h 120), bandeau rouge plié, gradins (4 marches, d 150-250), mur du fond (liège, dessins, patères, fanions) ; sol : gravier, lignes du terrain à la craie (x -260…1500, d 40…640, rond central x 620), marelle (x 760, d -150), dalle du préau, feuilles de cahier au sol | personnage = plan d = 0 | PL z 3 (persos ≈ 100 px), PM z 6-8, GP z 14-18 avec `hc` 20 (bâtiments et ciel derrière la tête) |
| `plongee` | **la même cour vue d'en haut** (depuis la tour) : toit du préau vu de dessus, lignes du terrain en perspective, feuilles au sol | idem `cour` | `de.cam_plongee(D.cam, cx, z=2.4, hauteur=560, pieds=0.62)` (caméra libre, pas de `follow`) ; descente : `cam.to(n, 'io', hc_base=…, cy=de.cy_plongee(z, pieds))` |
| `tour` | **pied de la tour en plan serré** : mur de blocs de carton (x ±135, d 14) avec socle (h 7), porte en arc (x 58…116), tableau d'affichage (x -122…-44), blason, gouttière, faces latérales en perspective ; dallage au pied ; bâtiments et arbres derrière | mur à d = 14 : un perso projeté dedans se pose à d = 0 devant | z 4-8, `hc` 30-38 |
| `facade` | **façade de l'école, fenêtre brisée de #général** : mur de papier (d -4), fenêtre x ±32, y 5…56, éclats de vitre, croisillon cassé, appui avec éclats, étiquette « #général » ; derrière : la classe (d 50-110) chaude, guirlandes, tableau, gâteau de papier, lampe | le perso se place à d = 0 **derrière** le mur, dans l'encadrement | GP z 12-16, `cy` ≈ 30, `hc` ≈ 28, **avec** `premier_plan(D, n, 'facade')` (voir plus bas) |

### Lumières

| Lumière | Usage | Ce qui change |
|---|---|---|
| `crepuscule` | **principale** (scène 6, scène d'essai) | ciel violet, **bande d'or derrière la tour**, façades en contre-jour violet, bords dorés, fenêtres allumées, longues ombres douces vers la caméra (atténuées au centre de l'action) |
| `coucher` | scène 2 (le match) | plus clair et plus chaud, soleil à gauche de la tour, peu de fenêtres allumées |
| `nuit` | scènes 11-13 | ciel bleu nuit étoilé, **lune bleue** (cratères au crayon), projecteurs du terrain allumés : flaques de lumière chaude sur le gravier (le sol n'est jamais noir sous les persos), lampes sous le préau |
| `aube` | final du film | ciel bleu pâle et pêche, lumière douce, gravier clair |

Lisibilité mesurée (L* moyen du perso contre L* du fond juste autour, images rendues par le moteur) : Metallix 32 contre
55 (crépuscule, z 3 à 17), 55 (nuit), 70 (aube), 67 (coucher), 52 (pied de la tour) ; Evan 40 contre 53-70 (écart ≥ 12 partout,
plus le contraste de teinte : bleu saturé sur gris lavande). Le contour lumineux du moteur (`a.rim`) reste conseillé pour
Metallix la nuit.

### Caméra et profondeur

- La caméra du moteur (`cx, cy, z, roll, hc`) est complétée par une **distance qui dépend du zoom** :
  `D(z) = 300 (5/z)^0,35` (vue `plongee` : `680 (2,5/z)^0,25`). Zoomer est donc en partie un travelling : le décor change de
  perspective quand la caméra avance (effet 3D), les persos restent des sprites 2D au plan d = 0. Les faces de côté (bout du
  préau, flancs du pied de la tour) et les plans horizontaux (dessous / dessus du toit du préau, marches) sont de vraies
  projections en perspective.
- **Flou de profondeur** : sigma = (0,85 z + 2,2) · |d| / (D + d) px (plafonné à 22) ; `dof=` impose la base au lieu de
  `0,85 z + 2,2`. Le flou de mouvement horizontal (`blur_x`, calculé par le Director pendant les panoramiques) est réparti
  par calque selon sa vitesse à l'écran.
- `de.HC_CONSEIL = {'PL': 38, 'PM': 30, 'GP': 20, 'TGP': 14}` : avec `hc` bas en gros plan, l'horizon descend sous les
  épaules et on voit les bâtiments / le ciel derrière la tête au lieu du gravier.

### Marques (décalcomanies) — `D.decal(kind, u, v, r)`, `D.clear_decals()`

| `kind` | Où | `u, v, r` |
|---|---|---|
| `crater` | sol : cuvette sombre, bourrelet de gravier clair, fissures, cailloux éjectés | x, profondeur, rayon |
| `scorch` · `dirt` · `crack` | sol : brûlure · gravier labouré · fissures | x, profondeur, rayon |
| `sillon` | sol : traînée creusée (glissade, projection) | x de départ, profondeur, **longueur signée** (+ vers la droite) |
| `mur_cratere` | mur : creux déchiré (papier arraché, carton ondulé visible, languettes qui rebiquent) + fissures au crayon | x, **hauteur** du centre, rayon |
| `mur_fissure` · `mur_impact` | mur : fissures seules · petit creux | x, hauteur, rayon |
| `pilier_plie` | préau (vues `cour`/`plongee`) : le pilier le plus proche de x flambe en « < » comme un tube de carton écrasé | x du pilier, hauteur du pli, **déplacement signé** du pli (px monde) |

Le mur des marques `mur_*` : `tour` → le pied de la tour (coupé au socle et aux bords), `facade` → la façade, `cour` → le
fond du préau. Les marques s'ajoutent au moment voulu (ex. à l'image d'impact) et restent jusqu'à `D.clear_decals()`.
Exemple (plan 15 de la scène d'essai) : `D.decal('mur_cratere', M.x, 34, 30)` à l'impact, Metallix posé à `y` ≈ 8 devant.

### Premier plan et feuilles qui volent (effets enregistrés dans `fx.FX`)

```python
de.premier_plan(D, dur, vue='cour', lumiere='crepuscule', cote='les_deux')   # pupitre à gauche, pile de livres + chaise à droite
de.premier_plan(D, dur, objets=[('pupitre', 0.08, 0.6, False), ('boule', 0.3, 0.74, False)])
de.premier_plan(D, dur, 'facade', mise_au_point=('avant', 0, 10, 40))      # plan 23 : net sur les éclats, puis sur Ink
de.feuilles(D, 60, x, 20, 0, n=14, souffle=2.5, vent=0.6, chute=0.25)      # souffle d'un impact / des propulseurs
```
- `premier_plan` : objets flous **devant les persos** (couche `over`) : `pupitre`, `chaise`, `pile`, `cartable`, `boule`,
  `eclats`. `objets = [(nom, x écran 0..1, profondeur 0..0,9 de D, miroir[, y écran de la base])]`, `cote` = `gauche`,
  `droite`, `les_deux`, `bas`, `tout`. Ils sont posés pour encadrer **le plan courant**, puis restent fixes dans le monde
  (ils défilent plus vite que les persos quand la caméra bouge, et grossissent quand elle avance) : en poser de nouveaux à
  chaque coupe. `flou=` multiplie leur flou. `mise_au_point=(depuis, vers, début, durée)` : profondeurs (`'avant'` = le
  premier plan, `0` = les persos) ; pendant la mise au point devant, tout ce qui est derrière (décor + persos) est flouté.
- Vue `facade` : `premier_plan(D, n, 'facade')` **redessine le mur et l'appui devant le perso** : le perso est alors DANS la
  classe, encadré par la fenêtre (sans cet effet, il est dehors, devant le mur).
- `feuilles` : feuilles de cahier qui tournoient en vraie rotation 3D (raccourci, ombre selon l'angle), flou de profondeur,
  disparition douce à la fin ; `etendue=(x, y, d)` = dispersion de départ, `taille=`, `delay=` ; `sol=h` : elles se posent à la
  hauteur h (ex. sur la tête d'un perso assis) et n'en bougent plus, couchées face caméra.

### Cache, vitesse

Chaque couple (vue, lumière) est peint au premier usage (~7-11 s) puis lu dans `work/engine/cache/ecole_<vue>_<lumière>_<empreinte>.npz`
(écriture atomique, sûr en rendu parallèle). **Changer le code de peinture → augmenter `VERSION`** dans `decor_ecole.py`
(l'empreinte ne suit que la palette). Rendu : décor seul 50-90 ms/image, plan large complet ~0,09 s/image avec 2 processus
(mesuré sur `render_all`), ~0,15 s pendant un fondu de lumière (deux décors).

### Limites

- Les persos ont maintenant une profondeur (`a.d`, §4 bis) : on peut les étager dans la cour (au fond, au premier plan) ;
  le décor reste dessiné derrière tous les persos (un perso sous le toit du préau en plongée est dessiné par-dessus le
  bord du toit : le placer sur la dalle visible). Les verticales restent droites (projection décentrée) : la plongée est une
  vue stylisée façon livre animé (bâtiments et arbres = découpes debout), pas une vue de dessus vraie.
- `miroir` retourne tout le décor (le texte « #général » de la vue `facade` serait à l'envers : ne pas l'utiliser avec `facade`).
- `pilier_plie` ne plie que les piliers du préau ; le toit ne s'affaisse pas. Le préau n'a pas encore de « débris » 3D
  (utiliser `feuilles`, `dirt`, les nuages de poussière du moteur).
- Le premier plan de la vue `facade` ignore le roulis de la caméra.
- La tour de la vue `cour` et le pied de tour de la vue `tour` ont les mêmes matériaux mais pas la même géométrie (tricherie
  de cinéma, comme un raccord de décor).
- Pas encore : variante « ruines sous ciel fissuré » (scènes 14-16), angle « toits » (scène 13), cages de but, foule de
  silhouettes de papier ; l'ombre portée des persos reste celle du moteur (`render.draw_shadow`, teinte fixe).
- Remarque sur le décor d'origine (`backdrop.py`, non modifié) : ses marques au sol sont estampées à 2 texels par px monde
  mais lues à 1 (`render_bg` : `du = u - u0` sans `* k`), elles apparaissent décalées et deux fois trop grandes. Les vues
  `ecole.*` dessinent leurs propres marques et ne sont pas concernées.

---

## Kit de scène (`engine/kit.py`)

Le savoir-faire de `scenes/essai.py` (2 800 lignes, non modifié) rangé en outils génériques : une scène de dialogue tient en
~80 lignes. Modèle complet : **`scenes/_modele_dialogue.py`** (15 s, Evan / Erzo / Darky dans la cour : plan de groupe,
champ / contrechamp avec amorce floue, gros plan crié, plan à deux, gag de sortie). Tout l'état du kit est dans `D.kit`.

```python
from engine import kit
def build():
    D, S = kit.scene(15, vue='cour')                                   # Director + Stage + décor étalonné + timeline
    E = kit.acteur(D, 'evan', -42, face=1, pose='neutre_profil')       # image fixe + contour chaud (crépuscule)
    K = kit.acteur(D, 'erzo', 2, face=1)
    kit.musique(D, 'assets/music/libres/02_soiree_potes/deliciously_sour.mp3', debut_s=2, db=-2, cles=[(0, 0), (240, -6)])
    def main():
        kit.plan_groupe(D, E, K, duree=90)                              # coupe + caméra douce (lente poussée)
        yield kit.replique(D, 'evan', "Pas moi.", geste='haussement_d_epaules', fps=10)   # attend la fin de la réplique
        kit.champ(D, K, E)                                              # champ sur Erzo par-dessus l'épaule d'Evan
        yield kit.replique(D, 'erzo', "C'était un accident…", pose='gene_se_gratte_la_tete')
        yield D.N
    D.run(main()); return D
if __name__ == '__main__': kit.run(build, 'sNN_nom', fondu=(8, 12))
```
`python3 -I scenes/sNN_nom.py` → `out/film/sNN_nom.mp4` + `_timeline.json` + `_credits.txt` + `_planche.jpg` ;
`… build` (1 s : timeline + crédits) ; `… mix` (+ `_mix.wav`) ; `… png [f …]` (images pleine taille dans `_controle/` +
planche-contact ; sans numéros : le milieu de chaque plan et la 12ᵉ image de chaque réplique).

| Fonction | Rôle |
|---|---|
| `scene(duree_s=None, images=None, vue='cour', lumiere='crepuscule', etalonnage=True)` → `(D, S)` | Director + Stage, décor `decor_ecole` (ou un dict `D.bg`) avec l'étalonnage crépuscule de l'essai, timeline vide |
| `decor(D, vue, lumiere='crepuscule', etalonnage=True)` | change de décor (à une coupe) |
| `acteur(D, cle, x=0, face=1, d=0, pose=None, contour=None)` | perso immobile (image fixe), contour chaud au crépuscule |
| `replique(D, perso, texte, acteur=None, pose=None, geste=None, fps=None, apres=None, pos=None, dur=None, voix=None, delay=0, x=None, maxw=None, voile='auto', vol=0.9)` → images | réplique non bloquante (voir ci-dessous) ; `yield kit.replique(…)` attend sa fin |
| `duree_lecture(texte)` | 0,82 s + 0,041 s/caractère, au moins 1,3 s (mesuré chez lui) |
| `voix_de(perso)` | petites voix d'un perso, dans l'ordre d'alternance (refuse `ink_1`, `darky_4`) |
| `gros_plan(D, a, z=None, cote='auto', tete=0.11, taille=1.15, hc=None, duree=None, douce=True, pousse=1.03)` | visage + buste (~1,15 hauteur d'écran), perso au tiers côté opposé à son regard, haut de la tête à 11 % |
| `plan_a_deux(D, a, b, z=None, yeux=0.30, remplir=0.80, …)` | les deux remplissent 80 % de la largeur, yeux au tiers haut |
| `champ(D, parle, ecoute, z=None, taille=0.92, amorce=True, d_amorce=-30, tete=0.09, bord=0.72, …)` · `contrechamp` (= `champ` aux rôles inversés) | par-dessus l'épaule : `ecoute` en amorce au premier plan (profondeur -30 : plus grand, flou, bord intérieur à 72 % de la largeur) ; règle des 180° tenue toute seule ; ils se regardent ; triche de place annulée au cadrage suivant |
| `plan_groupe(D, *acteurs, z=None, marge=0.12, pieds=0.86, hc=30, …)` | tous en pied, têtes sous les sous-titres « haut » ; garde-fou : chaque perso ≥ 110 px |
| `plan_large(D, cx, z=4.5, pieds=0.80, …)` | décor (sous-titres « haut ») |
| `sfx(D, nom, vol=1.0, at=None, f=None, pan=None, align=True, coup=None, tag=None, start=0, dur=None, fi=0, fo=0, rate=1)` | bruitage d'un `catalog.json` (refuse hors catalogue et « a_eviter ») ; `at` = acteur/x → panoramique selon l'écran ; `align` : le transitoire (`impact_s`) tombe sur l'image `f` ; `coup=2/3/4` = couche de coup |
| `catalogue_sons()` | `{clé: entrée}` de tous les `assets/sfx/**/catalog.json` |
| `musique(D, fichier, debut_s=0, db=0, fondu_in=1, fondu_out=1.5, cles=None, credit=None)` | extrait continu + automatisation `[(image, dB), …]` |
| `impact(D, attaquant, cible, puissance=3, note='')` | note un coup dans la timeline (à l'image de contact) |
| `maintenant(D, gen)` | tâche dont la 1ʳᵉ étape s'exécute à cette image (`D.go` démarre une image plus tard) |
| `bbox(a)` · `hauteur_debout(a)` · `avertir(D, msg)` | boîte monde de l'image affichée · hauteur debout (unités monde) · avertissement (console + timeline) |
| `mix_audio(D, out_wav, lufs=-15, ceil_db=-2)` → rapport | mixage générique (ci-dessous) |
| `mix_et_multiplexe(D, video, wav, final)` · `mesure(mp4)` · `multiplexe(video, wav, out)` | mixe, multiplexe en AAC 256 k, **mesure après AAC** (ebur128) et corrige jusqu'à -15 ±0,3 LUFS et ≤ -1,1 dBTP |
| `export_timeline(D, path)` · `ecrire_credits(D, path, titre)` | timeline (coupes, répliques + voix, impacts, sons, musique, mixage, mesures) · crédits (musique, petites voix, bruitages avec auteur/licence/source, sprites, polices, décor) |
| `fondu_noir(D, debut, fin)` · `images_controle(D)` · `run(build_fn, nom, workers=1, fondu=(0, 0), titre=None)` | fondus au noir image + son · images de contrôle · construit, mixe, rend (`render_all`, `force=True`, 1 processus) |

**`replique`** : sous-titre « Nom: texte » (`ui.subtitle`, recette mesurée de `analysis/ref_serveur.md` §2 : Montserrat
Medium, couleur du perso de `ui.SUB`, gros contour, 1-2 lignes) qui **remplace** la réplique précédente à l'image même (quelle
que soit sa place) ; **petite voix du perso lancée à la même image**, silence de tête sauté (`moves.voice_onset`), en
alternance (`voix=` index ou fichier pour imposer) ; `pos` auto : `'bas'` après un gros plan / champ / plan à deux, `'haut'`
après un plan de groupe / large, `'cri'` à demander ; en gros plan et en champ, le bloc se pose **du côté opposé au perso
cadré** (au-dessus de l'amorce) s'il tient en 2 lignes à 92 % de la taille, sinon centré ; `voile='auto'` : dégradé lavande
sur le **décor seul** (couche `'under'`, les sprites ne sont pas touchés) sous les textes foncés à contour noir (Evan, Erzo,
Ashura, Hanane, Sasaki). Pendant la réplique l'acteur prend `pose` (image fixe) ou joue `geste` **une seule fois** (boucle
ignorée) ; à la fin il **revient à l'image fixe** d'avant (ou `apres`), sauf si la scène a changé sa pose entre-temps.
Un nom hors serveur est signalé.

**`mix_audio`** (recette de l'essai sans ses réglages propres) : bus voix (une par réplique, repérées par `ev['voix']` ou
`voix/…`), coups (sons `coup=` ou des catégories `combat/coups`, `combat/parades`, `puissance/explosions`, regroupés à
3 images près), autres bruitages, musique. 1. coups **pré-mixés** (compresseur 2:1 dès -4 dB sous le plafond, relâchement
8 ms, écrêteur doux au plafond) puis chacun mis à sa sonie 100 ms visée (p2 -14,5 / p3 -12,5 / p4 -10,5 LUFS) tant que le
limiteur n'en retire pas plus de 2 dB ; 2. musique (passe-haut 35 Hz, fondus, `cles`) baissée de 12 dB **sous les petites
voix seulement** (60 ms avant l'attaque réelle → 250 ms après la fin), bruitages hors coups -10 dB ; 3. voix : crête RMS
50 ms à -18,5 dB (criées +2), ≥ musique + 8 dB et ≥ bruitages + 6 dB dans 300-3400 Hz ; 4. sonie intégrée → -15 LUFS,
limiteur de crête réelle (×4) ; `run` multiplexe puis **mesure le .mp4 final** et reprend le mixage si besoin. Le rapport
(`D.kit['mixage']`, dans la timeline) donne pour chaque petite voix son **décalage** (attaque réelle − image du sous-titre, en
images) et sa marge sur la musique, pour chaque coup sa sonie 100 ms.

**Limites** (à connaître avant d'écrire une scène) :
- Cadrages calculés au moment de la coupe sur la pose affichée : un perso qui change beaucoup de silhouette ensuite (bras
  levés, saut) peut frôler le bord ; `tete`, `taille`, `z`, `cote` se règlent. Le cadrage est fait pour la vue de profil
  (`cour`, `tour`, `facade`) : pour la plongée, `decor_ecole.cam_plongee`.
- L'amorce du champ est une triche de place (x, `d`) : si la scène déplace ce perso pendant le champ, elle déplace l'amorce.
  Une scène qui déplace un perso de façon durable après un champ doit le faire **après** le cadrage suivant (la triche est
  annulée au début de chaque cadrage du kit).
- Pas de suivi caméra dans les cadrages (plans fixes + lente poussée) : pour l'action, `D.cam.follow` / `S.closeup` du moteur.
- Les coups eux-mêmes (contact au pixel) restent `S.strike` / `S.define_move` (moteur) ; le kit ne fait que les noter
  (`impact`) et les mixer. Les sons de `S.strike` passent par les groupes de `engine/audio.py` (pas par la vérification
  de catalogue de `kit.sfx`).
- Sonie : -15 LUFS intégrés comme la scène d'essai ; dans une scène de pur dialogue la musique porte presque toute la
  sonie (les voix sont fixées à -18,5 dB RMS) : pour une scène calme, baisser la musique avec `cles` ne change pas le niveau
  final de la musique (la normalisation le remonte), seulement l'équilibre avec les bruitages.
- Musique trop courte pour la scène : complétée par du silence (avertissement). Pas de bouclage automatique.
- Sasaki et Metallix n'ont pas de petite voix dans ses vidéos : `moves.voice_files` prend les vrais enregistrements de
  `assets/sfx/voix/<perso>` marqués `petite_voix`.

## Décors intérieurs (D3 #général, D4 le couloir, D5 #bienvenue)

Module : `engine/decor_interieurs.py` (enregistré par **une** ligne à la fin de `backdrop.py`). Même style que la cour
(école en papier et carton façon livre animé, traits de crayon, papier de cahier, soubassement en carton ondulé), même monde,
même caméra, même loi de distance et même flou de profondeur : seul le plan des persos est net. Rien de Paper Afterbell.
Images de contrôle (Evan + Metallix dans chaque vue/lumière, avec mesure L* perso / fond) :
`python3 -I engine/exemples/decor_interieurs_controle.py [début_de_nom]` → `out/decor/interieurs/*.png` + `planche.jpg`.

### Appel

```python
from engine import decor_interieurs as di
D.bg = di.bg('general', 'soir')                  # = dict(kind='world', variant='ecole.general.soir')
D.bg = di.bg('general', 'soir', mix=('noir', 0.5))   # même dessin dans toutes les lumières : fondu = « les lumières s'éteignent »
mix_to(S, 'ecole.general.noir', 1.0, 50)         # fondu animé (moves.mix_to)
D.bg = di.bg('tele', 'noir', dof=1.0)            # dof / dim / blur_x / grade comme les autres décors
```
Les variantes s'appellent `ecole.<vue>.<lumière>` (les vues intérieures sont des pièces de l'école) : `render.depth_cam`
les reconnaît, donc **la profondeur des persos (`a.d`) et leur flou suivent le décor** (asseoir quelqu'un sur le canapé :
`a.d = 44`, `y = 13`). Pas d'option `miroir` (textes sur les murs).

### Vues et lumières

| Vue | Contenu | Repères (monde) | Lumières |
|---|---|---|---|
| `general` | #général, axe principal : mur du fond (d 150) avec 2 fenêtres **découpées** sur la cour (x -480…-200 ; on voit la cour de `decor_ecole` dans la même lumière), tableau « BON ANNIV' LE SERVEUR ! » (x ±118), banderole JOYEUX ANNIVERSAIRE, fanions, guirlandes, lampions, dessins punaisés, horloge, **bouton rouge « APPUYER ICI »** + gyrophare (x 318, y 47), porte COULOIR (x 400-470), canapé moutarde face caméra (d 46), fauteuil rouge (x -220, d 74), table du **gâteau en papier** (x 228, d 70), lampadaire, suspensions, tapis rond, parquet, plafond, murs latéraux | `di.GEN_CANAPE` (assise y 13, d 46), `di.GEN_BOUTON`, `di.GEN_GATEAU`, `di.GEN_FENETRES`, `di.GEN_TABLEAU` | `soir` (lampes chaudes, ciel violet et or aux fenêtres), `noir` (lune bleue par les fenêtres : taches de lune au sol ; jamais illisible), `jour` (plein jour, soleil au sol) |
| `tele` | #général, contrechamp : **la vieille télé** à antennes sur un meuble bas (d 108) avec cassettes, étagères (livres, trophées, plantes), affiche BEST-OF, porte COULOIR ; la lumière des fenêtres (derrière la caméra) tombe sur le sol et le bas du mur | `di.TELE_ECRAN` (x -27…19, y 37…73, d 107), `di.TELE` | `soir`, `noir`, `jour` |
| `couloir` | D4 de profil : casiers en carton (rouge, moutarde, vert d'eau, numéros, autocollants) entre 7 **fenêtres découpées** sur la nuit (lune de la cour : elle passe dans la fenêtre vers x ≈ 0,94·cx − 82 en plan large), gyrophares, damier au sol, taches de lune | `di.COUL_FENETRES`, `di.ALARMES['couloir']` | `lune` |
| `couloir_axe` | D4 dans l'axe : casiers des deux côtés en perspective, fenêtres peintes (lune) à gauche, gyrophares à droite, **porte vitrée au bout** (d 720) : on voit à travers ses vitres l'aile archivée, chaude | `di.COUL_PORTE` ; un perso au fond : `a.d` jusqu'à ~700 | `lune` |
| `bienvenue` | D5, la première salle, archivée : tableau (x ±160, d 160) avec un vieux « bienvenue » effacé, pupitres avec chaises retournées (allée centrale libre), bureau du prof (globe, livres), fenêtres peintes avec stores, toiles d'araignée, poussière et papiers au sol, **lampe chaude** (x 0, d 70) et son **rayon de lumière** | `di.BV_TABLEAU`, `di.BV_LAMPE` | `lampe` ; `neuve` = flash-back (même salle, propre, chaises rangées, **sépia clair** + grain fixe, jamais sombre) |

Éclairage : chaque carte est peinte une fois puis éclairée par lumière (ambiance, lampes ponctuelles, taches de lune / de
soleil projetées par les fenêtres, éléments émissifs non éclairés : ciel des fenêtres, ampoules, bougies). Lisibilité mesurée
(L* perso / fond autour, `decor_interieurs_controle.py`) : Evan 33-42 contre 40-72, Metallix 37-42 contre 32-72 ; le plus
faible : Metallix devant les casiers du couloir (36 / 32) → `a.rim` (contour lumineux) conseillé pour lui dans le couloir
et dans #général `noir`, comme dans la cour la nuit.

### Effets (enregistrés dans `fx.FX`)

```python
di.ecran(D, n, 'bestof', vue='tele', titre='BEST-OF')     # écran de la télé : 'neige' | 'rouge' (Metallix) | 'bestof' | 'mire' | 'eteint'
di.ecran(D, n, 'chemin/image_{i}.png')                     # ou une image / une suite d'images (une par image de l'effet)
di.ecran(D, n, 'rouge', bombe=(10, 20, 0.35))              # sc. 5 : l'écran se bombe vers la caméra
di.ecran(D, n, 'neige', vue='general')                     # vue 'general' : télé hors champ, seule sa lueur colorée éclaire la salle
di.alarme(D, n, 'couloir', force=0.4, periode=40)          # pulsation douce : gyrophares + teinte (couche 'under' : décor seul)
di.poussiere(D, n, 'bienvenue')                            # grains de poussière dans le rayon de la lampe
di.tableau(D, n, 'bienvenue', vue='bienvenue', debut=10, duree=60)   # craie qui s'écrit (sc. 9 ; 'RÈGLE N° 1', '\n' = ligne)
di.premier_plan(D, n, 'tele', 'jour', objets=[('canape_dos', 0, -14)])     # la bande assise de dos devant la télé (y 13, d 0)
di.premier_plan(D, n, 'couloir', 'lune', objets=[('porte_vitree', 0, -40)]) # filmer À TRAVERS la vitre (sc. 7)
di.grain(D, n, force=0.07)                                 # grain + scintillement de vieux film (flash-back) ; 'top' = toute l'image
```
Objets de `premier_plan` (monde : `(nom, x, d[, miroir[, y]])`, d < 0 = devant les persos, flou réglé sur le plan d = 0) :
`canape_dos`, `porte_vitree`, `pupitre`, `chaise`, `pile`, `cartable`, `boule`. `di.x_ecran(D, 0.1, d)` donne le x d'un bord
d'écran. Marques : `D.decal('scorch'|'crack'|'dirt'|'crater', x, d, r)` au sol (rayon glitché de la sc. 5),
`D.decal('mur_cratere'|'mur_fissure'|'mur_impact', x, y, r)` sur le mur du fond (lance qui explose dans le mur, sc. 7).

### Cache, vitesse

Chaque couple (vue, lumière) est peint au premier usage (1-3 s) puis lu dans `work/engine/cache/int_<vue>_<lumière>_<empreinte>.npz`
(l'extérieur vient du cache de la cour). **Changer la peinture → augmenter `VERSION`** (l'empreinte suit aussi les lumières).
Rendu : décor seul 60-100 ms/image en 1920×1080.

### Limites

- Le décor est toujours dessiné derrière les persos : un perso posé loin (`a.d` grand) passe devant les meubles plus proches
  (canapé d 46, pupitres d 52-110) → garder l'allée centrale de #bienvenue, ou mettre le meuble en `premier_plan`.
- `porte_vitree` et `canape_dos` sont dessinés **devant tous les persos** (couche 'over') : pour le poing d'Evan contre la
  vitre, filmer depuis le côté d'Ink (Evan derrière la vitre) ; un perso de notre côté de la vitre doit être hors champ.
- Pas de perso assis dans les catalogues : asseoir = poser le perso à la hauteur de l'assise (pose debout/neutre en attendant).
- Le pliage de la salle (sc. 10), les PNJ, la fenêtre « Autoriser », le reflet dans l'œil, les notifications : hors de ce module.
- La pulsation d'alarme et la lueur de la télé ne teintent pas les persos (couche 'under') ; passer `layer='over'` sinon.
- Les fenêtres de `couloir_axe` et `bienvenue` sont peintes (ciel émissif), pas découpées : pas de parallaxe à travers.
- `tableau` écrit par défaut en Bangers (tout en majuscules) : `police='Montserrat-Bold.ttf'` pour des minuscules
  (« bienvenue. y a du monde, cette fois. », sc. 22).
