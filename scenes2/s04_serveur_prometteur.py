"""s04 « Un serveur prometteur » — scène ENTIÈRE (#0–83), à Snowdin (jour -> glitch -> ravagé), puis l'espace Discord (#83).

  #0–5    arrivée d'Evan et Ashura (colonne de lumière d'invitation), le village vit (membres qui discutent, RP, événement) ;
          carte « COMPTEUR : 8 421 MEMBRES » (#1)
  #6–16   l'administrateur (planche `sans`) ; montage rapide des salons (#11 : Ruines, Snowdin, Waterfall, Hotland, CORE en
          vignettes peintes par le code) et des activités (#12) ; dialogue en marchant (#13–14), arrêt (#15–16)
  #17–31  notification rouge au-dessus de l'admin (#17–18), puis cascade (#24–26) ; #27 musique déformée, membres figés, le
          lointain qui disparaît en blocs de pixels ; #30 interface de modération : commandes annulées
  #32–37  compteur qui chute (#33 : les membres s'effacent en pixels) ; l'ombre dans le dos de l'admin ; #36 il traverse deux
          maisons (caméra qui suit la trajectoire, ralenti sur le premier mur) ; #37 rôle ADMINISTRATEUR -> MEMBRE
  #38–50  Chronox émerge des interférences ; silence (#39) ; #43 très gros plan des yeux ; l'admin rampe vers son interface,
          Chronox tourne la tête, « Utilisateur déconnecté. » (#49), pluie de pixels (#50)
  #51–78  COMBAT 1 — fonction `combat(D, S, F, A)` (écrite par l'équipe combat, gardée telle quelle)
  #79–83  Chronox seul dans le village ravagé ; #81 interface (dossiers, ancienne image de Metallix) ; #83 vue extérieure dans
          l'espace : l'icône du serveur se fissure, éclate et disparaît

Musique (une seule piste composée, comme s13) : « Outdoor Adventures » (Snowdin joyeux) -> déformée au #27 (le même
enregistrement, relu de plus en plus lentement, vacillant, troué) -> « Perpetual Tension » -> coupée net (#39) -> silence ->
la musique du combat (« Dark Descent », calée comme dans la séquence de combat) -> silence -> « Evil Approach » (#79–83).
Ambiance réelle : vent, murmure de foule (coupé quand les membres se figent), interférences.

  python3 -I scenes2/s04_serveur_prometteur.py [build | png [images…]]      -> out/film2/s04.mp4

Combat (équipe précédente) : avant `yield from combat(D, S, F, A)`, le décor posé est `snowdin` état `glitch` (lumière `neige`),
A = acteurs(D, F) (Chronox à x = 0, il regarde à droite où l'admin a disparu ; Evan et Ashura à sa gauche). À la sortie : décor
`snowdin` `crepuscule` `ravage`, Evan et Ashura invisibles (Chaos Control), Chronox seul, debout. `A['cles']` reçoit les clés de
musique (image, dB) des répliques.
"""
import os, sys, math, glob, subprocess
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2, decor2, ui, paths, sprites, render, gfx
from engine import fx as _fx, fx2 as X2
from engine.fx2 import _kf
from engine.gfx import line_mask_draw, fill_poly
from engine.director import ease

PLAGE = range(51, 79)
MUSIQUE = 'assets/music/libres/04_arrivee_mechant/dark_descent.mp3'
ROUGE = (38, 30, 235)                                  # BGR
CHAUD = (200, 235, 255)                                # BGR : blanc-orangé (lumière du Chaos Blast, peu saturée)


def acteurs(D, F, x=0.0):
    K = F.acteur('Chronox', x=x, face=1, pose='neutre')
    E = F.acteur('Evan', x=x - 330, face=1)
    H = F.acteur('Ashura', x=x - 430, face=1)
    E.sh.add_anim('boule_tourne', ['r21_5', 'r21_6', 'r21_7', 'r21_8', 'r21_9'], fps=24, loop='loop', ancre='centre')
    E.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=12)
    H.sh.add_anim('releve_court', ['r41_0', 'r41_7', 'r41_8'], fps=9)          # sans les images tête en bas du relevé d'origine
    return dict(evan=E, ashura=H, chronox=K, cles=[])


def regles(C, E, H, K):
    C.regle(E, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_poing_fort'],
            coups_air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'], lanceur='uppercut_pied_montant',
            smash='coup_en_pique', garde=('garde_bloque', 2), touche=('touche_leger', 1),
            projete=('touche_lourd_assis', 1), a_terre=('projete_en_arriere_au_sol', 9), se_releve='releve_court',
            course='sprint', saut='saute', chute='tombe_bras_ecartes', atterrit='atterrit', boule='boule_tourne',
            derape=('derape', 3), charge='charge_poings_serres', essouffle=('epuise_a_genoux', 2))
    C.regle(H, coups_sol=['coup_tranchant', 'coup_de_pied_haut', 'coup_de_pied_retourne', 'chaos_upper', 'shadow_slider'],
            coups_air=['vrille_coup_de_pied_aerien'], lanceur='chaos_upper', smash='vrille_coup_de_pied_aerien',
            garde=('garde', 1), touche=('touche', 1), projete=('projete_en_arriere', 1), a_terre='a_terre_sur_le_dos',
            se_releve='releve_court', course='court', saut=('saute', 1), chute=('tombe', 3), atterrit='atterrit',
            derape=('freine', 8), charge='charge_poings_serres', rayon=('chaos_magic_sol', 4), essouffle='blesse_debout')
    # Chronox : sa « garde » est une paume levée (il arrête tout d'une main), il ne dérape pas, il glisse debout
    C.regle(K, coups_sol=['coup_de_poing', 'coup_court', 'griffe', 'coup_de_pied', 'paume_choc', 'double_paume',
                          'coup_de_pied_haut', 'coup_de_pied_tournant'],
            coups_air=['coup_de_pied', 'griffe'], lanceur='coup_de_pied_haut', smash='coup_de_pied',
            garde='halte_paume', touche=('touche', 2), projete=('touche_lourd', 1), a_terre=('touche', 0), repos='neutre',
            course='dash', saut='saute', chute='tombe', atterrit='atterrit', derape='neutre', charge='charge_tension',
            rayon=('tir_paume', 3), essouffle='neutre', scheme='purple')


def plus_tard(D, n, fn):
    def g():
        yield max(1, int(n))
        fn()
    D.go(g(), 'fx')


def dans_la_maison(C, V, d, xm, dm=520.0):
    """V est projeté vers le FOND et s'écrase dans la façade de la maison (x = xm, profondeur dm) : trou, planches, neige"""
    D = C.D
    C._joue(V, 'air', air=True, dur=18); V.rot = 0.0
    C._trainee(V, 20, 4, 0.4); C.effet('vent', 0, 0, 0.8, 'white', 0 if d > 0 else 180, dur=16)
    x0, y0, n = V.x, V.y, 17
    for i in range(1, n + 1):
        u = i / n
        V.x = x0 + (xm - x0) * u; V.y = y0 + 62.0 * u * (1.6 - u); V.d = dm * u * u
        yield 1
    yy = V.y + V.mid
    decor2.degat(D, xm, 'mur', 46.0, y=yy); decor2.choc(D, xm, yy, 1.0)
    D.fx('r_choc', 14, 'over', x=xm, y=yy, d=dm - 10, force=1.0, angle=0 if d > 0 else 180)
    D.fx('r_debris', 56, 'over', x=xm, y=yy, d=dm - 10, n=26, force=6.5, matiere='bois', taille=4)
    D.fx('r_poussiere', 46, 'over', x=xm, y=yy - 12, d=dm - 10, n=20, taille=17, couleur='blanche')
    C.son('mur', 1.0, at=xm, coup=4); C.son('debris', 0.8, at=xm); C.rig.coup(d, 0.0, 1.0)
    C._pose_touche(V)
    yield 5
    while V.y > 0:
        V.y = max(0.0, V.y - 6.0)
        yield 1
    C._pose(V, 'down', air=False)
    D.fx('r_poussiere', 30, 'over', x=V.x, y=0, d=dm - 10, n=10, taille=10, couleur='blanche')


def lances(C, H, K, n=4):
    """CHAOS SPEARS d'Ashura : Chronox s'écarte des premières d'un pas (sans se mettre en garde), arrête la dernière à main nue"""
    D = C.D
    C._libere(H); C._libere(K); H.look(K); C._pose(H, 'rayon')
    d = H.face
    C.rig.meneur = K
    for k in range(n):
        der = k == n - 1
        ox, oy = C._bouche(H)
        oy += (0, 5, -4, 0)[k % 4]
        dist = abs(K.x - ox)
        t = max(6, int(dist / 24.0))
        x1 = K.x - d * (K.sh.hw + 3) if der else K.x + d * 460.0
        tt = t if der else int(t * (dist + 460.0) / dist)
        D.fx('r_faisceau', tt + 1, 'over', x0=[(0, ox), (tt, x1 - d * 36)], y0=oy, x1=[(0, ox + d * 36), (tt, x1)], y1=oy,
             largeur=3.4, couleur='jaune', pousse=1, fin=1, impact=False, bulbe=0, eclairs=0, chaleur=0.3)
        C.son('tir', 0.6, at=H); decor2.lumiere(D, ox, oy, '#ffd040', 0.8, 90, 5)
        if der:                                                 # … celle-ci, il l'arrête dans sa paume
            yield max(1, t - 3)
            K.look(H); K.pose('halte_paume')
            yield 3
            C.effet('etincelles', x1, oy, 0.9, 'gold', 180.0 if d > 0 else 0.0); C.effet('choc', x1, oy, 0.5, 'gold', 180.0 if d > 0 else 0.0)
            C.son('garde_l', 0.9, at=x1); C.rig.coup(d, 0.0, 0.4); decor2.lumiere(D, x1, oy, '#ffd040', 1.0, 110, 8)
            yield 14
        else:                                                   # pas de côté (vers le fond / vers nous), rémanence
            plus_tard(D, tt, lambda x=x1, y=oy: C.explosion(x, max(6.0, y - 12), 0.4, 'gold'))
            yield max(1, t - 5)
            K.trail_n = 4; K.trail_alpha = 0.5; K.trail_step = 1
            pas = 26.0 if k % 2 == 0 else -20.0
            C.son('whoosh1', 0.5, at=K)
            for i in range(1, 9):
                K.d = pas * math.sin(math.pi * i / 8)
                yield 1
            K.d = 0.0; K.trail_n = 0
    C._pose(H, 'guard')


def combat(D, S, F, A):
    """COMBAT 1 (#51–78). Générateur : `yield from combat(D, S, F, A)`."""
    E, H, K = A['evan'], A['ashura'], A['chronox']
    cles = A.setdefault('cles', [])
    niv = [0.0]
    def musique(db):
        cles.extend([(max(0, D.f - 5), niv[0]), (D.f + 5, db)]); niv[0] = db
    E.warp(K.x - 330, 0); H.warp(K.x - 430, 0); E.face = H.face = 1; K.face = 1
    E.d = H.d = K.d = 0.0
    S.idle(E); S.idle(H); K.pose('neutre')
    C = combat2.Combat(D, S, E, K, H, bornes=(-2400, 2400))
    C.poussiere = 'blanche'; C.matiere = 'pierre'
    regles(C, E, H, K)
    C.sujets(E, K)

    # ---- #51–52 : « EH ! », Evan fonce, coup de pied arrêté d'UNE main, Chronox l'envoie dans une maison
    yield from C.epuise(E, K, dur=2, pose=False)
    K.face = 1                                                   # il regarde encore l'endroit où l'administrateur a disparu
    E.pose('pointe_du_doigt', 3)
    F.bg(51, pos='haut')
    yield 26
    C.reprise()
    yield from C.ruee(E, K, 'coup_de_pied_haut', pw=3, res='block', pousse=0)
    yield from C.frappe(K, E, 'paume_choc', pw=4, ralenti='moyen', reaction='aucune', recup=5)
    xm = min(decor2.info('snowdin')['reperes']['maisons'], key=lambda m: abs((m[0] + m[1]) / 2 - (E.x - 620)))
    xm = (xm[0] + xm[1]) / 2.0
    C.rig.meneur = E
    S.act(E, dans_la_maison(C, E, -1, xm))
    yield 6
    K.pose('neutre')
    yield from C.attendre(E)
    yield 10

    # ---- #53–56 : Evan se relève au pied de la maison, ouvre son interface : MEMBRE
    C.camera(False); musique(-5.0)
    E.d = 0.0; E.warp(xm + 30, 0); E.face = 1
    E.trail_n = 0; E.noblur = True                               # gros plan net : ni rémanence ni flou de bougé
    kit.gros_plan(D, E, taille=0.62)
    D.fx('r_poussiere', 40, 'under', x=E.x - 6, y=0, n=8, taille=7, couleur='blanche')    # derrière lui : ne voile pas le sprite
    E.play('se_releve_genou', fps=15, loop='once')
    yield 24
    yield from F.L(53, pose='surprise')
    E.pose('tend_la_main_ramasse', 6)                            # #54 : il ouvre son interface
    kit.sfx(D, 'combat/whoosh/whoosh_tres_court_01', 0.4)
    yield F.carte(55, style='role', pos='haut')
    kit.gros_plan(D, E, taille=0.9, cote=0.24)
    yield from F.L(56, pose='nerveux')
    # ---- #57–59 : Chronox, tranquille, s'approche en marchant
    K.warp(E.x + 250, 0); K.look(E); E.look(K); E.pose('garde'); E.noblur = False
    yield from F.L(57, cadre='gros', pose='main_hanche')
    C.sujets(K, E, meneur=K)
    yield from C.epuise(K, E, pose=False)
    C.camera(True, coupe=True)
    K.play('marche_lente', fps=8, loop='loop')
    def marche(n, v=0.95):
        for _ in range(int(n)):
            K.x -= v
            yield 1
    n = F.duree(59)
    kit.maintenant(D, marche(n))
    yield from F.L(59, pos='bas')
    K.pose('neutre')

    # ---- #60 : Ashura : Chaos Spears (esquivées, une arrêtée à main nue), Chaos Control dans le dos, coup de pied
    musique(0.0)
    C.sujets(H, K); C.reprise()
    H.warp(K.x + 620, 0)
    yield from C.teleport(H, x=K.x + 235)
    yield from lances(C, H, K, 4)
    yield from C.teleport(H, derriere=K)
    yield from C.frappe(H, K, 'coup_de_pied_haut', pw=3, reaction=dict(kind='recul', dist=13, dur=9, poussiere=True))
    yield from C.attendre(K)
    # ---- #61–62 : le portail ne s'ouvre pas
    yield from C.epuise(H, K, dur=6, pose=False)
    C._pose(H, 'guard'); K.pose('neutre')
    C.camera(False); musique(-5.0)
    kit.gros_plan(D, H, taille=0.66, cote=0.24 if H.face > 0 else 0.76, tete=0.08)
    yield from F.L(61, pose='garde_prete')
    E.look(K)
    kit.gros_plan(D, E, taille=0.64, cote=0.18 if E.face > 0 else 0.82, tete=0.08)
    yield from F.L(62, pose='nerveux', maxw=900)                 # deux cartons qui tiennent à côté de lui
    E.pose('garde'); musique(0.0)
    C.camera(True, coupe=True); C.reprise()

    # ---- #63 (enrichi) : Ashura attaque sans relâche, téléportations ; Chronox pare tout d'une main, sans bouger
    def pare(*coups, vite=1.35):
        for mv in coups:
            yield from C.frappe(H, K, mv, pw=2, res='block', vite=vite, recup=1, pousse=0)
    yield from pare('coup_tranchant', 'coup_de_pied_haut', 'coup_tranchant')
    yield from C.teleport(H, derriere=K)
    yield from pare('coup_de_pied_retourne', 'coup_tranchant')
    yield from C.teleport(H, au_dessus=K, ecart=62)
    yield from C.esquive(K, H, 'vrille_coup_de_pied_aerien', sens='arriere', dist=30)
    yield from C.retombe(H)
    yield from C.teleport(H, devant=K)
    yield from C.frappe(H, K, 'chaos_upper', pw=3, res='block', pousse=3, recup=2)
    # Evan retente sa chance : repoussé d'un revers, il traverse la place
    C.sujets(E, K)
    yield from C.ruee(E, K, 'coup_de_poing_fort', pw=3, res='block', pousse=0)
    yield from C.projection(K, E, 'griffe', pw=4, ralenti=None, vx=32, fin='sol')
    # Ashura enchaîne aussitôt… Chronox en a assez : il l'envoie au sol, à l'autre bout du village
    C.sujets(H, K)
    yield from C.ruee(H, K, 'shadow_slider', pw=3, res='block', pousse=0)
    yield from pare('coup_de_pied_haut', 'coup_tranchant', 'coup_de_pied_retourne', vite=1.5)
    yield from C.frappe(K, H, 'coup_de_pied_tournant', pw=3, reaction=dict(kind='recul', dist=30, dur=8, poussiere=True), recup=2)
    yield from C.change_lieu(K, H, None, coup='double_paume', x=K.x + 950, fin='sol', ralenti='moyen')
    yield from C.attendre(H)
    # ---- #64–66 : « Très bien… », aura rouge, le sol tremble, CHAOS BLAST
    C.sujets(H)
    yield from C.epuise(H, dur=4, pose=False)
    C.camera(False); musique(-5.0)
    yield from F.L(64, cadre='gros', pose='garde_basse_apres_releve')
    musique(0.0)
    C.camera(True, coupe=True); C.reprise()
    aura = yield from C.charge(H, dur=56, scheme='red', niveau=1.7, garde_aura=True)
    H.pose('colere_explose')
    F.bg(66, pos='haut')
    yield 20
    bx, by = H.x, H.y + H.mid
    D.flash(12, color=ROUGE, alpha=0.96)
    decor2.pose(D, 'snowdin', lumiere='crepuscule', etat='ravage')           # la neige soufflée, les maisons éventrées
    decor2.choc(D, bx, by, 1.0, rayon=1600); decor2.degat(D, bx, 'cratere', 80.0)
    D.fx('r_explosion', 50, 'over', x=bx, y=by, r=150, force=1.0, couleur='rouge', debris=0)
    D.fx('r_onde', 26, 'over', x=bx, y=by, r=460, force=1.0, couleur='rouge')
    D.fx('r_debris', 80, 'over', x=bx, y=4, n=44, force=9.0, matiere='bois', taille=5, ouverture=170)
    D.fx('r_poussiere', 60, 'over', x=bx, y=0, n=30, taille=22, couleur='blanche', vitesse=6.0)
    C.son('explosion3', 1.0, at=bx); C.son('souffle', 0.9, at=bx); C.son('grondement', 0.8, dur=7.0, fo=1.5)
    C.rig.coup(0.0, 0.5, 1.0)
    blast = [D.fx('r_aura', 100000, 'under', attach=H, h=120, l=55, couleur='rouge', eclairs=3, intensite=1.0),
             D.fx('r_lueur', 100000, 'under', x=bx, y=0, r=110, couleur='rouge', intensite=0.5, pulsation=0.25),
             D.fx('r_vent', 100000, 'over', dir=180, n=30, couleur='#ffe6c8', alpha=0.35, vitesse=90),
             D.fx('flash', 100000, 'screen', color=CHAUD, alpha=0.12, curve='hold')]
    for e in blast + list(aura or []): e['keep'] = True
    yield 12
    # ---- #67 : Evan, loin de là, se protège du souffle, plaqué contre le mur d'une maison
    mx = min(decor2.info('snowdin')['reperes']['maisons'], key=lambda m: abs((m[0] + m[1]) / 2 - (bx - 900)))
    mx = (mx[0] + mx[1]) / 2.0
    C.camera(False)
    E.warp(mx, 0); E.d = 0.0; E.face = 1; E.pose('garde_bloque', 2); E.noblur = True
    kit.gros_plan(D, E, taille=0.5, cote=0.42, tete=0.3)
    decor2.degat(D, mx + 90, 'mur', 30.0, y=60.0)                     # le souffle arrache des planches de la façade
    D.fx('r_debris', 50, 'over', x=E.x + 150, y=30, n=16, force=8.0, dir=180, ouverture=40, matiere='bois', taille=4)
    D.fx('r_poussiere', 40, 'over', x=E.x + 60, y=0, n=16, taille=14, couleur='blanche', dir=180, vitesse=5.0)
    for _ in range(30):
        E.x -= 0.4; E.jit = 1.0
        yield 1
    E.jit = 0.0; E.noblur = False
    # ---- #68–70 : l'énergie rouge seule (court), puis une silhouette marche à travers
    voile = D.fx('flash', 30, 'screen', color=ROUGE, alpha=0.6, curve='out', pow=0.8)
    voile['keep'] = True
    K.warp(bx - 210, 0); K.look(H); K.sil = (16, 8, 22)
    C.sujets(K, H, meneur=K)
    yield from C.epuise(K, H, pose=False)
    H.pose('colere_explose')
    C.camera(True, coupe=True)
    yield 30
    K.play('marche_lente', fps=8, loop='loop')
    k = 0; dit = False
    while abs(H.x - K.x) > 50:
        K.x += 1.45; k += 1
        if k % 15 == 1:                                            # chaque pas fend l'énergie
            D.fx('r_onde', 16, 'over', x=K.x, y=K.y + 16, r=46, force=0.8, couleur='rouge')
            C.son('sol', 0.45, at=K); C.rig.coup(0.0, -1.0, 0.25)
        if k == 40: K.sil = None                                   # il sort du contre-jour
        if k == 46 and not dit:
            dit = True; H.pose('surprise'); F.bg(71, pos='haut')
        yield 1
    # ---- #72–73 : un seul coup au ventre ; le Chaos Blast s'éteint net
    g0 = H.gk
    def eteint():
        while H.gk == g0: yield 1
        for e in blast + list(aura or []): D.stop_fx(e, 0)
        D.flash(7, alpha=0.75)
        C.son('onde', 0.9, at=H)
    D.go(eteint(), 'fx')
    C.reprise()
    yield from C.frappe(K, H, 'coup_de_poing', pw=5, ralenti='fort!', reaction=dict(kind='recul', dist=9, dur=10, garde=False))
    yield from C.attendre(H)
    H.pose('blesse_debout')                                      # tête basse, grimace…
    yield from C.epuise(K, H, dur=6, pose=False)
    H.look(K); H.pose('douleur_forte')                           # … puis plié en deux, souffle coupé ; il ne se remet pas en garde
    halete = [True]
    def haleine():                                               # il halète : petites bouffées de buée dans le froid
        k = 0
        while halete[0] and H.visible:
            if k % 14 == 0:
                D.fx('r_poussiere', 22, 'over', x=H.x - H.face * 9, y=H.y + 18, n=3, taille=4, couleur='blanche',
                     dir=0 if H.face < 0 else 180, ouverture=40, vitesse=0.7, montee=0.35, alpha=0.6)
            k += 1
            yield 1
    D.go(haleine(), 'fx')
    K.pose('neutre')
    yield 8
    C.camera(False); musique(-5.0)
    kit.gros_plan(D, H, taille=0.75)                             # plié en deux, il n'arrive plus à respirer
    yield 34
    yield from F.L(74, cadre='gros', pose='bras_croises')
    # ---- #75–78 : Evan passe en courant, attrape Ashura ; Chaos Control
    musique(0.0)
    K.pose('coup_de_poing', 1)                                   # il arme un nouveau coup
    E.warp(K.x - 640, 0); E.face = 1; E.d = -24.0
    C.sujets(E, K, H, meneur=E)
    C.camera(True, coupe=True); C.reprise()
    C._joue(E, 'run', fps=22, loop='loop'); E.trail_n = 4; E.trail_alpha = 0.4; E.trail_step = 1
    C.son('dash', 0.8, at=E)
    C.effet('vent', 0, 0, 0.7, 'white', 0, dur=40)
    v = 17.0; pris = None; t = 0; n76 = F.bg(76, pos='haut'); fin = None; chasse = False
    while True:
        E.x += v; t += 1
        if pris is None and E.x >= H.x - 8:
            pris = t; halete[0] = False
            C._libere(H); H.face = 1; C._pose(H, 'air', air=True); H.d = E.d - 1.0
            C.son('whoosh2', 0.7, at=E)
            K.play('coup_de_poing', fps=14, loop='once')          # le poing de Chronox ne rencontre que le vide
            C.son('whoosh3', 0.6, at=K)
        if pris: H.x = E.x + 9.0; H.y = 9.0
        if pris and fin is None and t >= n76 - 4:
            fin = t + F.bg(77, pos='haut') - 16
        if pris and not chasse and t >= pris + 14:                # Chronox se retourne et se lance à leur poursuite
            chasse = True; K.face = 1; C._joue(K, 'run', fps=14, loop='loop')
        if chasse: K.x += min(v + 2.5, max(0.0, (E.x - 70 - K.x) * 0.18))
        if fin is not None and t >= fin: break
        yield 1
    # Chaos Control : lumière blanche, ils ont disparu
    D.flash(16, alpha=1.0)
    D.fx('r_teleport', 14, 'over', x=E.x, y=0, h=40, couleur='blanc', sens=1, force=1.0)
    C.son('tp_out', 1.0, at=E); C.son('onde', 0.8, at=E)
    E.visible = H.visible = False; E.trail_n = 0
    C.sujets(K)
    K.play('griffe', fps=14, loop='once')                        # sa griffe se referme sur le vide
    for _ in range(12):
        K.x += 5.0
        yield 1
    K.pose('neutre')
    yield from C.epuise(K, dur=26, pose=False)
    C.fin()




# ====================================================================================================================
#                                      AUTOUR DU COMBAT : #0–50 et #79–83
# ====================================================================================================================
MUS_JOIE = 'assets/music/libres/09_epilogue_joyeux/outdoor_adventures.mp3'
MUS_TENSION = 'assets/music/libres/03_tension_intrusion/perpetual_tension.mp3'
MUS_APRES = 'assets/music/libres/04_arrivee_mechant/evil_approach.flac'
CREDIT = ("« Outdoor Adventures » by Eric Matyas www.soundimage.org (Soundimage, attribution DANS la vidéo) ; « Perpetual Tension » "
          "par Zander Noriega (CC-BY 3.0, OpenGameArt) ; « Dark Descent » par Matthew Pablo (www.matthewpablo.com, CC-BY 3.0, "
          "OpenGameArt) ; « Evil Approach » par nene (OpenGameArt, CC0)")
SIL = (16, 8, 22)                                      # silhouette noire et violette (BGR, comme la séquence de combat)
ui.ROLES.setdefault('administrateur', ('Administrateur', '#e74c3c'))


def _c(h):
    return tuple(float(v) for v in ui.hexc(h))


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32)


def _cercle(cx, cy, r, n=48):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1).astype(np.float32)


# ------------------------------------------------------------------ pluie de pixels (même recette que s13)
_BL = {}


def _blocs(nom, fr, B, seed):
    k = (nom, fr.key, B, seed)
    if k in _BL: return _BL[k]
    src = fr.rgba; h, w = src.shape[:2]
    rs = np.random.RandomState(seed % (2 ** 31))
    out = []
    for by in range(0, h, B):
        for bx in range(0, w, B):
            t = src[by:by + B, bx:bx + B]
            if not (t[..., 3] > 0).any(): continue
            out.append(dict(by=by, bx=bx, t=t.copy(), v=by / max(1.0, h), r=rs.rand(), vx=rs.rand() - 0.5, vy=0.5 + rs.rand()))
    _BL[k] = out
    return out


@_fx.fx('s04_pixels')
def _fx_pixels(dst, cam, age, dur, seed, p):
    """le sprite (sheet, gk, faces, air, x, y, face) se DÉFAIT en carrés de pixels (prog ⏱ 0 = intact … 1 = disparu) :
    front lumineux, carrés qui virent à `teinte` et s'en vont (sens +1 = pluie vers le bas, -1 = dispersion vers le haut)"""
    sh = sprites.sheet(p['sheet'])
    fr = sh.frame(p['gk'], p.get('faces'), p.get('air', False))
    u = float(_kf(p, 'prog', float(age), 0.0))
    if u >= 1.0: return
    h, w = fr.rgba.shape[:2]
    B = int(p.get('bloc', 2))
    bl = _blocs(p['sheet'], fr, B, int(p.get('graine', seed)))
    sens = float(p.get('sens', 1.0))
    V = 1.6 * h
    padx, pady = int(0.6 * V) + 4, int(1.2 * V) + 4
    cv_ = np.zeros((h + 2 * pady, w + 2 * padx, 4), np.uint8)
    front = np.array(p.get('front', (190, 245, 255)), np.float32)
    teinte = np.array(p.get('teinte', (120, 200, 255)), np.float32)
    for b in bl:
        thr = 0.06 + 0.55 * b['r'] + 0.28 * (b['v'] if sens > 0 else 1.0 - b['v'])
        t = b['t']; e = u - thr
        if e < 0:
            k = max(0.0, 1.0 - (-e) / 0.08) * 0.8
            if k > 0.01:
                t = t.copy(); c = t[..., :3].astype(np.float32); t[..., :3] = (c * (1 - k) + front * k).astype(np.uint8)
            y0, x0 = pady + b['by'], padx + b['bx']
        else:
            a = 1.0 - e * 2.6
            if a <= 0.02: continue
            mm = min(1.0, e * 6.0)
            t = t.copy(); c = t[..., :3].astype(np.float32); t[..., :3] = (c * (1 - mm) + teinte * mm).astype(np.uint8)
            t[..., 3] = (t[..., 3].astype(np.float32) * a).astype(np.uint8)
            x0 = padx + b['bx'] + int(round(e * V * 0.5 * b['vx']))
            y0 = pady + b['by'] + int(round(e * V * b['vy'] * sens))
        th, tw = t.shape[:2]
        if x0 < 0 or y0 < 0 or x0 + tw > cv_.shape[1] or y0 + th > cv_.shape[0]: continue
        reg = cv_[y0:y0 + th, x0:x0 + tw]
        np.copyto(reg, t, where=t[..., 3:4] > reg[..., 3:4])
    a = dict(x=float(p['x']), y=float(p['y']), face=p.get('face', 1), sx=sh.scale, sy=sh.scale)
    Mx = render.actor_matrix(cam, fr, a) @ np.array([[1, 0, -padx], [0, 1, -pady], [0, 0, 1.0]])
    gfx.warp_pm(dst, gfx.tint_sprite(cv_, alpha=float(p.get('alpha', 1.0))), Mx)


def pixels(D, a, n, sens=1.0, **kw):
    """a se défait en pixels en n images (l'acteur est caché pendant l'effet) -> effet"""
    a.visible = False
    p = dict(sheet=a.char, gk=a.gk, faces=a.faces, air=a.air, x=a.x, y=a.y, face=a.face, prog=[(0, 0.0), (n, 1.0)], sens=sens)
    if a.d: p['d'] = float(a.d)
    p.update(kw)
    e = D.fx('s04_pixels', n + 2, 'over', **p)
    e['keep'] = True
    return e


# ------------------------------------------------------------------ notification rouge au-dessus de l'admin (#17)
@_fx.fx('s04_ping')
def _ping(dst, cam, age, dur, seed, p):
    """pastille de NOTIFICATION rouge (« ! » blanc) au-dessus de la tête : rebondit à l'apparition, pulse. p : x, y (bas)"""
    age = float(age)
    al = X2._env(age, dur, 3.0, 6.0)
    if al <= 0.02: return
    sx, sy = cam.w2s(p['x'], p['y'])
    R = min(64.0, max(20.0, float(p.get('r', 6.0)) * cam.z))
    rebond = float(p.get('rebond', 0.0))
    k = (1.0 + 0.4 * math.exp(-(age - rebond) / 4.0) * math.cos((age - rebond) * 0.9)) if age >= rebond else 1.0
    r = R * k * (1.0 + 0.05 * math.sin(age * 0.3))
    cy = sy - r * 1.1
    X2._sglow(dst, sx, cy, r * 2.4, r * 2.4, X2._c3('#ff3030'), 0.5 * al, p=1.6)
    fill_poly(dst, _cercle(sx, cy, r * 1.13), (255, 255, 255), 0.95 * al)
    fill_poly(dst, _cercle(sx, cy, r), _c('#f23f43'), al)
    ui.put_text(dst, '!', sx, cy + r * 0.05, 'montbold', int(r * 1.45), '#ffffff', anchor='cm', alpha=al)


# ------------------------------------------------------------------ rôle au-dessus de la tête (#37)
@_fx.fx('s04_role')
def _role(dst, cam, age, dur, seed, p):
    """pastille de RÔLE au-dessus de la tête : ADMINISTRATEUR qui grésille et bascule en MEMBRE à l'âge `bascule`.
    p : x, y (monde, bas de la pastille), bascule, size"""
    age = float(age)
    al = X2._env(age, dur, 5.0, 10.0)
    if al <= 0.02: return
    sx, sy = cam.w2s(p['x'], p['y'])
    ts = float(p.get('bascule', 40.0))
    role = 'administrateur' if age < ts else 'membre'
    size = int(p.get('size', 36))
    lab = ui.ROLES[role][0].upper()
    w = size * 2.04 + ui.text_w(lab, 'montbold', size); h = size * 1.55
    g = max(0.0, 1.0 - abs(age - ts) / 9.0) if age > ts - 14 else 0.0
    jx = ((int(age) * 37) % 11 - 5) * 4.0 * g
    X2._sglow(dst, sx, sy - h * 0.5, w * 0.7, h * 1.6, X2._c3(ui.ROLES[role][1]), 0.32 * al, p=1.6)
    if g > 0.05 and int(age) % 2 == 0:                     # double décalé (glitch)
        ui.role_pill(dst, sx - w / 2 - jx + 12 * g, sy - h - 6 * g, role, size=size, alpha=0.55 * al * g, fill='#3a0010')
    ui.role_pill(dst, sx - w / 2 + jx, sy - h, role, size=size, alpha=al * (0.45 if (g > 0.3 and int(age) % 3 == 1) else 1.0))


# ------------------------------------------------------------------ le lointain qui disparaît (#27)
@_fx.fx('s04_vide')
def _vide(dst, cam, age, dur, seed, p):
    """une partie du DÉCOR LOINTAIN disparaît : des blocs (monde) sont remplacés par le vide (noir violacé, lignes de données),
    bords en pixels magenta / cyan qui grésillent. p : x0, x1, y0, y1 (monde), d, prog ⏱ (0..1), bloc, graine"""
    u = float(_kf(p, 'prog', float(age), 0.0))
    if u <= 0.0: return
    x0, x1, y0, y1 = float(p['x0']), float(p['x1']), float(p.get('y0', 0.0)), float(p['y1'])
    B = float(p.get('bloc', 16.0))
    nx, ny = max(1, int((x1 - x0) / B)), max(1, int((y1 - y0) / B))
    rs = np.random.RandomState(int(p.get('graine', 3)))
    cx_ = (np.arange(nx)[None, :] + 0.5) / nx; cy_ = (np.arange(ny)[:, None] + 0.5) / ny
    thr = 0.55 * rs.rand(ny, nx) + 0.45 * np.clip(np.hypot((cx_ - 0.55) * 1.2, (cy_ - 0.45)) / 0.75, 0, 1)
    parti = (u >= thr).astype(np.float32)
    bord = ((u >= thr - 0.06) & (u < thr)).astype(np.float32)
    flick = rs.rand(ny, nx, 64)[..., int(age / 2) % 64] < 0.55
    bord *= flick
    (sxa, sya), (sxb, syb) = cam.w2s(x0, y1), cam.w2s(x1, y0)
    X0, Y0, X1, Y1 = int(round(sxa)), int(round(sya)), int(round(sxb)), int(round(syb))
    if X1 - X0 < 4 or Y1 - Y0 < 4: return
    H_, W_ = dst.shape[:2]
    m = cv2.resize(parti, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_NEAREST)
    b = cv2.resize(bord, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_NEAREST)
    xa, ya, xb, yb = max(0, X0), max(0, Y0), min(W_, X1), min(H_, Y1)
    if xb <= xa or yb <= ya: return
    m = m[ya - Y0:yb - Y0, xa - X0:xb - X0, None]; b = b[ya - Y0:yb - Y0, xa - X0:xb - X0, None]
    reg = dst[ya:yb, xa:xb].astype(np.float32)
    hh = yb - ya
    vide = np.zeros_like(reg)
    vide[..., 0] = 26 + 18 * np.linspace(0, 1, hh)[:, None]; vide[..., 1] = 8; vide[..., 2] = 16 + 8 * np.linspace(0, 1, hh)[:, None]
    lig = ((np.arange(hh) + int(age * 3)) % 23 == 0)[:, None, None] * np.array([90, 60, 0], np.float32) * 0.5
    vide = vide + lig
    col = np.where(((np.arange(xb - xa)[None, :] // 7 + np.arange(hh)[:, None] // 7) % 2 == 0)[..., None],
                   np.array([255, 60, 230], np.float32), np.array([255, 230, 60], np.float32))
    out = reg * (1 - m) + vide * m
    out = out * (1 - b * 0.85) + col * b * 0.85
    dst[ya:yb, xa:xb] = np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ interface de l'admin au sol (#48)
@_fx.fx('s04_holo')
def _holo(dst, cam, age, dur, seed, p):
    """petit panneau d'interface (hologramme bleu) qui flotte au-dessus de la neige. p : x, y (centre), w, h (monde), alpha ⏱"""
    al = X2._env(float(age), dur, 6.0, 6.0) * float(_kf(p, 'alpha', float(age), 1.0))
    if al <= 0.02: return
    (xa, ya), (xb, yb) = cam.w2s(p['x'] - p['w'] / 2, p['y'] + p['h'] / 2), cam.w2s(p['x'] + p['w'] / 2, p['y'] - p['h'] / 2)
    fl = 0.85 + 0.15 * math.sin(age * 0.7) * (1 if int(age) % 17 else -2)
    X2._sglow(dst, (xa + xb) / 2, (ya + yb) / 2, (xb - xa) * 0.9, (yb - ya) * 1.1, X2._c3('#5ad8ff'), 0.35 * al * fl, p=1.4)
    fill_poly(dst, ui.rrect(xa, ya, xb, yb, 8), _c('#0c2a3a'), 0.55 * al * fl)
    line_mask_draw(dst, [np.vstack([ui.rrect(xa, ya, xb, yb, 8)] * 1)], _c('#7fe8ff'), width=2.0, alpha=0.9 * al * fl)
    for i in range(3):
        yy = ya + (yb - ya) * (0.3 + 0.2 * i)
        line_mask_draw(dst, [np.array([(xa + 14, yy), (xa + (xb - xa) * (0.75 - 0.15 * i), yy)], np.float32)], _c('#7fe8ff'),
                       width=3.0, alpha=0.6 * al * fl)


# ------------------------------------------------------------------ #83 : l'île du serveur dans l'espace, l'icône éclate
_ILE = {}


def _ile_geo(seed):
    if seed in _ILE: return _ILE[seed]
    rs = np.random.RandomState(seed)
    fis = []                                                     # fissures : polylignes (coord. en rayons d'icône)
    for k in range(7):
        a = rs.rand() * 6.28; pts = [(0.12 * math.cos(a), 0.12 * math.sin(a))]
        r = 0.12
        while r < 1.02:
            r += 0.09 + 0.06 * rs.rand(); a += (rs.rand() - 0.5) * 0.7
            pts.append((r * math.cos(a), r * math.sin(a)))
        fis.append((np.array(pts, np.float32), 0.15 * rs.rand()))
    eclats = []                                                  # éclats de l'icône : secteurs aux bords dentelés
    n = 9; a0 = rs.rand() * 6.28
    for k in range(n):
        aa = np.linspace(a0 + k * 6.283 / n, a0 + (k + 1) * 6.283 / n, 7)
        pts = [(0.0, 0.0)] + [(1.0 * math.cos(t), 1.0 * math.sin(t)) for t in aa]
        pts = np.array(pts, np.float32); pts[1:-1] *= (0.94 + 0.08 * rs.rand(len(pts) - 2, 1)).astype(np.float32)
        am = (aa[0] + aa[-1]) / 2
        eclats.append((pts, am, 0.5 + rs.rand(), (rs.rand() - 0.5) * 0.25))
    roc = []                                                     # rocher sous l'île : 6 tranches verticales
    for k in range(6):
        u0, u1 = -1.35 + 2.7 * k / 6, -1.35 + 2.7 * (k + 1) / 6
        def prof(u): return 2.3 * (1 - abs(u) / 1.4) ** 1.4 * (0.75 + 0.25 * math.cos(u * 3.1 + seed))
        roc.append((np.array([(u0, 0.0), (u1, 0.0), (u1, -prof(u1)), ((u0 + u1) / 2, -prof((u0 + u1) / 2) - 0.12),
                              (u0, -prof(u0))], np.float32), 0.4 + 0.8 * rs.rand(), (rs.rand() - 0.5) * 0.04))
    sapins = [(-1.1 + 2.2 * rs.rand(), 0.35 + 0.3 * rs.rand()) for _ in range(9)]
    maisons = [(-0.8 + 1.6 * k / 3 + 0.1 * rs.rand(), 0.28 + 0.1 * rs.rand()) for k in range(4)]
    _ILE[seed] = (fis, eclats, roc, sapins, maisons)
    return _ILE[seed]


def _coeur(cx, cy, s):
    t = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    x = 16 * np.sin(t) ** 3; y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    return np.stack([cx + x * s / 17.0, cy - (y + 2) * s / 17.0], 1).astype(np.float32)


@_fx.fx('s04_ile')
def _ile(dst, cam, age, dur, seed, p):
    """île-serveur Undertale vue de l'extérieur : rocher flottant, plateau enneigé (sapins, maisons), grande icône ronde (cœur
    rouge) au-dessus. Fissures qui avancent (fissure ⏱ 0..1), puis l'icône ÉCLATE à l'âge `eclat` (éclats qui s'écartent,
    tournent, s'éteignent ; pixels) et l'île s'effrite. p : x, y (centre de l'icône), R (rayon monde), eclat, graine"""
    age = float(age)
    fis, eclats, roc, sapins, maisons = _ile_geo(int(p.get('graine', 4)))
    R = float(p.get('R', 26.0)) * cam.z
    cx, cy = cam.w2s(p['x'], p['y'])
    te = float(p.get('eclat', 1e9)); e = max(0.0, age - te)
    fu = float(_kf(p, 'fissure', age, 0.0))
    hb = math.sin(age * 0.035) * R * 0.03                              # l'île flotte
    cy += hb
    py = cy + R * 1.55                                                 # haut du plateau (écran)
    al_ile = 1.0 if e <= 0 else max(0.0, 1.0 - e / 70.0)
    # halo
    if al_ile > 0.02:
        X2._sglow(dst, cx, cy, R * 3.0, R * 2.6, X2._c3('#8a7bff'), 0.25 * al_ile, p=1.5)
    # rocher (tranches qui tombent après l'éclat)
    for (poly, vit, rot) in roc:
        dy = 0.0 if e <= 0 else (e * 0.02 * vit) ** 1.6 * R
        a = al_ile * (1.0 if e <= 0 else max(0.0, 1.0 - e / (40.0 + 30 * vit)))
        if a <= 0.02: continue
        pts = np.stack([cx + poly[:, 0] * R, py - poly[:, 1] * R + dy], 1).astype(np.float32)
        fill_poly(dst, pts, _c('#3b3550'), 0.98 * a)
        fill_poly(dst, np.stack([pts[:, 0], pts[:, 1]], 1)[[0, 1, 2]] if len(pts) > 2 else pts, _c('#2a2538'), 0.0)
        line_mask_draw(dst, [pts[[0, 4]]], _c('#5c5478'), width=max(1.0, R * 0.03), alpha=0.6 * a, additive=False)
    # plateau enneigé + sapins + maisons aux fenêtres chaudes
    if al_ile > 0.02:
        a = al_ile * (1.0 if e <= 0 else max(0.0, 1.0 - e / 35.0))
        fill_poly(dst, np.array([(cx - 1.38 * R, py + 0.05 * R), (cx + 1.38 * R, py + 0.05 * R), (cx + 1.3 * R, py - 0.12 * R),
                                 (cx - 1.3 * R, py - 0.12 * R)], np.float32), _c('#e8f0ff'), 0.97 * a)
        for (u, hh) in sapins:
            sx = cx + u * R; b = py - 0.08 * R
            fill_poly(dst, np.array([(sx - 0.09 * R, b), (sx + 0.09 * R, b), (sx, b - hh * R)], np.float32), _c('#1f3d34'), a)
            fill_poly(dst, np.array([(sx - 0.05 * R, b - hh * R * 0.45), (sx + 0.05 * R, b - hh * R * 0.45), (sx, b - hh * R)],
                                    np.float32), _c('#dfe9f5'), 0.8 * a)
        for (u, hh) in maisons:
            sx = cx + u * R; b = py - 0.08 * R
            fill_poly(dst, _rect(sx - 0.11 * R, b - hh * R, sx + 0.11 * R, b), _c('#5a3a26'), a)
            fill_poly(dst, np.array([(sx - 0.14 * R, b - hh * R), (sx + 0.14 * R, b - hh * R), (sx, b - hh * R - 0.1 * R)], np.float32),
                      _c('#f2f6ff'), a)
            fill_poly(dst, _rect(sx - 0.04 * R, b - hh * R * 0.6, sx + 0.03 * R, b - hh * R * 0.3), _c('#ffc870'), a, additive=True)
    # l'icône (entière, puis éclats)
    blanc, fond, rouge = _c('#f4f4ff'), _c('#101018'), _c('#e8212b')
    if e <= 0:
        fill_poly(dst, _cercle(cx, cy, R * 1.1, 64), blanc, 0.97)
        fill_poly(dst, _cercle(cx, cy, R, 64), fond, 1.0)
        fill_poly(dst, _coeur(cx, cy + R * 0.04, R * 0.62), rouge, 1.0)
        X2._sglow(dst, cx, cy, R * 0.6, R * 0.6, X2._c3('#ff3040'), 0.25, p=1.8)
        if fu > 0:
            segs = []
            for (pl, dl) in fis:
                k = int(np.clip((fu - dl) / (1.0 - dl), 0, 1) * (len(pl) - 1) + 0.999)
                if k < 1: continue
                segs.append(np.stack([cx + pl[:k + 1, 0] * R, cy + pl[:k + 1, 1] * R], 1).astype(np.float32))
            if segs:
                line_mask_draw(dst, segs, (0, 0, 0), width=max(2.0, R * 0.05), alpha=0.9, additive=False)
                line_mask_draw(dst, segs, _c('#d8c8ff'), width=max(1.0, R * 0.018), alpha=0.9 * min(1.0, fu * 2), blur=1.0)
            if fu > 0.6: X2._sglow(dst, cx, cy, R * 1.4, R * 1.4, X2._c3('#ffffff'), 0.25 * (fu - 0.6) / 0.4, p=1.6)
    else:
        if e < 8: X2._sglow(dst, cx, cy, R * 3.5, R * 3.5, X2._c3('#ffffff'), 0.9 * (1 - e / 8.0), p=1.3)
        for (poly, am, vit, rot) in eclats:
            a = max(0.0, 1.0 - e / (34.0 + 20 * vit))
            if a <= 0.02: continue
            dd = (e * 0.045 * vit) * R * (1.0 + e * 0.02)
            ox, oy = math.cos(am) * dd, math.sin(am) * dd + (e * 0.01) ** 2 * R
            th = rot * e; ca, sa = math.cos(th), math.sin(th)
            def tr(pl, s=1.0):
                u = pl[:, 0] * R * s; v = pl[:, 1] * R * s
                return np.stack([cx + ox + u * ca - v * sa, cy + oy + u * sa + v * ca], 1).astype(np.float32)
            fill_poly(dst, tr(poly, 1.1), blanc, 0.95 * a)
            fill_poly(dst, tr(poly), fond, a)
            line_mask_draw(dst, [tr(poly[1:])], _c('#ff6070'), width=max(1.0, R * 0.02), alpha=0.6 * a, blur=1.0)
        r = np.random.RandomState(9)
        for i in range(60):                                            # pixels qui se dispersent
            ang = r.rand() * 6.28; v = 0.3 + r.rand()
            dd = e * 0.06 * v * R
            a = max(0.0, 1.0 - e / (30 + 40 * r.rand()))
            if a <= 0.02 or (int(e / 3) + i) % 5 == 0: continue
            sx, sy = cx + math.cos(ang) * (dd + R * 0.4 * r.rand()), cy + math.sin(ang) * (dd + R * 0.4 * r.rand())
            q = max(2.0, R * 0.035)
            fill_poly(dst, _rect(sx - q, sy - q, sx + q, sy + q), _c(('#ff3040', '#ffffff', '#a07cff')[i % 3]), 0.9 * a, additive=True)


# ------------------------------------------------------------------ vignettes des salons (#11), peintes par le code
_VIG = {}


def _glow(img, layer, k=21, gain=1.0):
    g = cv2.GaussianBlur(layer, (0, 0), k)
    return np.clip(img + g * gain + layer * 0.6, 0, 255)


def _vignette(nom, w=1120, h=630):
    if nom in _VIG: return _VIG[nom]
    rs = np.random.RandomState(abs(hash(nom)) % 9999)
    yy = np.linspace(0, 1, h)[:, None, None]
    img = np.zeros((h, w, 3), np.float32)
    L = np.zeros_like(img)

    def grad(top, bot, y0=0.0, y1=1.0):
        t = np.clip((yy - y0) / max(1e-3, y1 - y0), 0, 1)
        return np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    if nom == 'Ruines':                                          # murs de briques violettes, arche, feuilles rouges
        img[:] = grad((150, 70, 118), (88, 36, 70))
        bh = h // 13
        for r in range(13):
            off = (r % 2) * 45
            for x in range(-90 + off, w, 90):
                c = np.array((150, 72, 120), np.float32) * (0.75 + 0.35 * rs.rand()) * (1.0 - 0.35 * r / 13)
                cv2.rectangle(img, (x + 3, r * bh + 3), (x + 87, r * bh + bh - 3), c.tolist(), -1)
        cv2.rectangle(img, (0, int(h * 0.78)), (w, h), (70, 30, 58), -1)
        for r in range(6): cv2.line(img, (0, int(h * (0.78 + r * 0.04))), (w, int(h * (0.78 + r * 0.04))), (52, 20, 44), 2)
        cx = w // 2
        cv2.rectangle(img, (cx - 120, int(h * 0.40)), (cx + 120, int(h * 0.78)), (28, 10, 24), -1)
        cv2.ellipse(img, (cx, int(h * 0.40)), (120, 110), 0, 180, 360, (28, 10, 24), -1)
        cv2.ellipse(img, (cx, int(h * 0.40)), (140, 128), 0, 180, 360, (190, 120, 170), 10)
        for x in (cx - 300, cx + 300):                            # piliers
            cv2.rectangle(img, (x - 40, int(h * 0.18)), (x + 40, int(h * 0.78)), (168, 96, 140), -1)
            cv2.rectangle(img, (x - 52, int(h * 0.16)), (x + 52, int(h * 0.2)), (196, 130, 172), -1)
        for _ in range(220):                                      # feuilles rouges au sol
            x, y = int(rs.rand() * w), int(h * (0.8 + 0.2 * rs.rand()))
            cv2.ellipse(img, (x, y), (int(5 + 6 * rs.rand()), int(3 + 3 * rs.rand())), rs.rand() * 180, 0, 360,
                        (30 + 30 * rs.rand(), 40 + 40 * rs.rand(), 190 + 50 * rs.rand()), -1)
        for _ in range(8):                                        # lierre
            x = int(rs.rand() * w); y0 = 0
            for k in range(14):
                cv2.line(img, (x, y0), (x + int(rs.randn() * 6), y0 + 16), (60, 110, 60), 3); x += int(rs.randn() * 6); y0 += 16
    elif nom == 'Snowdin':                                        # neige, sapins, maisons de bois aux fenêtres chaudes
        img[:] = grad((236, 214, 196), (250, 238, 228), 0, 0.55)
        pts = np.array([(0, int(h * 0.55))] + [(x, int(h * (0.44 + 0.06 * math.sin(x * 0.01) + 0.03 * rs.rand())))
                                                for x in range(0, w + 40, 40)] + [(w, int(h * 0.55))], np.int32)
        cv2.fillPoly(img, [pts], (200, 182, 170))
        img[int(h * 0.62):] = grad((250, 244, 238), (226, 214, 205), 0.62, 1.0)[int(h * 0.62):]
        for k in range(3):
            x0 = 120 + k * 360; y0 = int(h * 0.62)
            cv2.rectangle(img, (x0, y0 - 150), (x0 + 220, y0), (50, 82, 122), -1)
            for j in range(8): cv2.line(img, (x0, y0 - 150 + j * 19), (x0 + 220, y0 - 150 + j * 19), (40, 64, 98), 2)
            cv2.fillPoly(img, [np.array([(x0 - 24, y0 - 150), (x0 + 244, y0 - 150), (x0 + 110, y0 - 230)], np.int32)], (250, 246, 242))
            for wx in (x0 + 30, x0 + 150):
                cv2.rectangle(L, (wx, y0 - 110), (wx + 40, y0 - 70), (90, 190, 255), -1)
                cv2.rectangle(img, (wx, y0 - 110), (wx + 40, y0 - 70), (110, 200, 255), -1)
            for j in range(10):
                cv2.circle(L, (x0 + 10 + j * 22, y0 - 152), 4, ((40, 60, 255), (80, 220, 90), (255, 170, 60))[j % 3], -1)
        for _ in range(16):
            x = int(rs.rand() * w); y0 = int(h * (0.66 + 0.25 * rs.rand())); s = 0.6 + 0.6 * rs.rand()
            for j in range(4):
                ww = int((70 - j * 14) * s); y = int(y0 - j * 40 * s)
                cv2.fillPoly(img, [np.array([(x - ww, y), (x + ww, y), (x, int(y - 70 * s))], np.int32)], (70, 92, 52))
                cv2.fillPoly(img, [np.array([(x - ww // 2, int(y - 40 * s)), (x + ww // 2, int(y - 40 * s)), (x, int(y - 70 * s))], np.int32)], (240, 240, 236))
        for _ in range(300):
            cv2.circle(img, (int(rs.rand() * w), int(rs.rand() * h)), int(1 + 2 * rs.rand()), (255, 255, 255), -1)
    elif nom == 'Waterfall':                                      # caverne bleu nuit, cascade, champignons lumineux
        img[:] = grad((70, 30, 18), (40, 14, 8))
        for x in range(int(w * 0.55), int(w * 0.75), 3):
            a = 0.5 + 0.5 * rs.rand()
            cv2.line(L, (x, 0), (x + int(rs.randn() * 2), int(h * 0.8)), (int(200 * a), int(160 * a), int(60 * a)), 2)
        cv2.rectangle(img, (0, int(h * 0.8)), (w, h), (90, 50, 20), -1)
        for _ in range(40):
            x = int(rs.rand() * w)
            cv2.line(L, (x, int(h * 0.82 + rs.rand() * h * 0.15)), (x + int(40 * rs.rand()), int(h * 0.82 + rs.rand() * h * 0.15)), (220, 170, 70), 1)
        for _ in range(26):                                       # herbes hautes sombres
            x = int(rs.rand() * w)
            cv2.line(img, (x, h), (x + int(rs.randn() * 30), int(h * (0.45 + 0.3 * rs.rand()))), (60, 40, 20), 6)
        for _ in range(9):                                        # champignons lumineux
            x, y = int(rs.rand() * w), int(h * (0.74 + 0.08 * rs.rand()))
            cv2.line(img, (x, y), (x, y + 40), (150, 140, 120), 6)
            cv2.ellipse(L, (x, y), (34, 20), 0, 180, 360, (255, 220, 90), -1)
        for _ in range(140):                                      # cristaux du plafond (étoiles)
            cv2.circle(L, (int(rs.rand() * w), int(rs.rand() * h * 0.45)), int(1 + 2 * rs.rand()), (255, 240, 200), -1)
        img = _glow(img, L, 18, 1.3); L[:] = 0
    elif nom == 'Hotland':                                        # roche brûlante, lave, tuyaux, vapeur
        img[:] = grad((40, 80, 200), (20, 30, 120))
        for k in range(5):
            x0 = int(rs.rand() * w); hh = int(h * (0.3 + 0.3 * rs.rand()))
            cv2.fillPoly(img, [np.array([(x0 - 260, int(h * 0.75)), (x0 - 60, int(h * 0.75) - hh), (x0 + 80, int(h * 0.75) - int(hh * 0.8)),
                                         (x0 + 280, int(h * 0.75))], np.int32)], (24, 28, 60))
        cv2.rectangle(img, (0, int(h * 0.72)), (w, h), (18, 22, 46), -1)
        lave = np.array([(0, int(h * 0.86))] + [(x, int(h * (0.84 + 0.02 * math.sin(x * 0.03)))) for x in range(0, w + 20, 20)] + [(w, h), (0, h)], np.int32)
        cv2.fillPoly(L, [lave], (40, 150, 255))
        cv2.fillPoly(img, [lave], (60, 170, 255))
        for k in range(3):                                        # tuyaux
            x = 200 + k * 330
            cv2.rectangle(img, (x, int(h * 0.2)), (x + 46, int(h * 0.72)), (90, 96, 104), -1)
            cv2.rectangle(img, (x - 8, int(h * 0.2)), (x + 54, int(h * 0.24)), (120, 126, 134), -1)
            for j in range(6): cv2.circle(img, (x + 23 + int(rs.randn() * 10), int(h * 0.18) - j * 26), 20 + j * 6, (150, 150, 160), -1)
        img = _glow(img, L, 30, 1.0); L[:] = 0
    else:                                                         # CORE : machine sombre, lignes néon, noyau
        img[:] = grad((40, 14, 30), (14, 6, 10))
        hz = int(h * 0.62)
        for k in range(-12, 13):
            cv2.line(L, (w // 2 + k * 20, hz), (w // 2 + k * 160, h), (200, 120, 30), 2)
        for j in range(8):
            y = hz + int((h - hz) * (j / 8.0) ** 1.8)
            cv2.line(L, (0, y), (w, y), (200, 120, 30), 2)
        cv2.circle(L, (w // 2, int(h * 0.36)), 120, (60, 140, 255), 8)
        cv2.circle(L, (w // 2, int(h * 0.36)), 70, (255, 200, 80), 6)
        cv2.circle(img, (w // 2, int(h * 0.36)), 60, (40, 20, 30), -1)
        for k in range(6):
            x = int(w * (0.08 + 0.17 * k))
            cv2.rectangle(img, (x, int(h * 0.2)), (x + 70, int(h * 0.58)), (60, 30, 50), -1)
            for j in range(5): cv2.line(L, (x + 10, int(h * 0.24) + j * 40), (x + 60, int(h * 0.24) + j * 40), (80, 220, 255) if (j + k) % 2 else (255, 120, 220), 3)
        img = _glow(img, L, 16, 1.4); L[:] = 0
    img = _glow(img, L, 16, 1.0)
    vy, vx = np.mgrid[0:h, 0:w]
    vig = 1.0 - 0.45 * (((vx - w / 2) / (w / 2)) ** 2 + ((vy - h / 2) / (h / 2)) ** 2) / 2
    img = np.clip(img * vig[..., None], 0, 255).astype(np.uint8)
    _VIG[nom] = img
    return img


SALONS = ('Ruines', 'Snowdin', 'Waterfall', 'Hotland', 'CORE')


def salons_ui(dst, f, p):
    """#11 : la VISITE en montage rapide — liste des salons (à gauche) ; le salon sélectionné s'affiche en grand (à droite),
    en vignette peinte, avec une lente poussée. p : t, dur, per (images par salon)"""
    t = p['t']; dur = p.get('dur', 200); per = p.get('per', 34)
    k = min(ease(min(1.0, (t + 1) / 8.0), 'out3'), ease(min(1.0, max(0.0, (dur - t) / 8.0)), 'out'))
    if k <= 0.01: return
    K = ui.KIT; W, H = ui.W, ui.H
    dst[:] = (dst.astype(np.float32) * (1 - 0.5 * k)).astype(np.uint8)
    i_sel = int(min(len(SALONS) - 1, max(0, (t - 6) // per)))
    # liste des salons
    x0, y0 = W * 0.045, H * 0.20; x1 = x0 + W * 0.215; y1 = H * 0.80
    x0 -= (1 - k) * 80
    fill_poly(dst, ui.rrect(x0 + 8, y0 + 10, x1 + 8, y1 + 10, 20), (0, 0, 0), 0.4 * k)
    fill_poly(dst, ui.rrect(x0, y0, x1, y1, 20), ui.hexc(K['card2']), 0.97 * k)
    ui.put_text(dst, 'SALONS', x0 + 34, y0 + 52, 'montbold', 30, K['muted'], anchor='lm', alpha=k, spacing=2)
    for i, nm in enumerate(SALONS):
        yy = y0 + 120 + i * 92
        sel = i == i_sel
        if sel: fill_poly(dst, ui.rrect(x0 + 16, yy - 36, x1 - 16, yy + 36, 12), ui.hexc('#404249'), k)
        ui.put_text(dst, '#', x0 + 40, yy, 'montbold', 44, '#ffffff' if sel else K['muted'], anchor='lm', alpha=k)
        ui.put_text(dst, nm, x0 + 86, yy, 'montbold' if sel else 'monts', 40, '#ffffff' if sel else K['muted'], anchor='lm', alpha=k)
    # aperçu du salon
    vw, vh = int(W * 0.60), int(W * 0.60 * 9 / 16)
    vx0, vy0 = int(W * 0.315), int((H - vh) / 2 + 30)
    vx0 += int((1 - k) * 120)
    fill_poly(dst, ui.rrect(vx0 - 14, vy0 - 96, vx0 + vw + 14, vy0 + vh + 14, 22), ui.hexc(K['card']), 0.97 * k)
    ui.put_text(dst, '# ' + SALONS[i_sel], vx0 + 6, vy0 - 50, 'montbold', 46, '#ffffff', anchor='lm', alpha=k)

    def vue(i, tt):
        img = _vignette(SALONS[i])
        z = 1.0 + 0.07 * min(1.0, tt / float(per + 10))
        hh, ww = img.shape[:2]
        cw, ch = int(ww / z), int(hh / z)
        ox = int((ww - cw) * (0.3 + 0.4 * (i % 2))); oy = int((hh - ch) / 2)
        return cv2.resize(img[oy:oy + ch, ox:ox + cw], (vw, vh), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    tt = t - 6 - i_sel * per
    im = vue(i_sel, tt + per * 0.0)
    if i_sel > 0 and tt < 6:
        u = max(0.0, tt / 6.0)
        im = vue(i_sel - 1, per + tt) * (1 - u) + im * u
    xa, ya = max(0, vx0), max(0, vy0); xb, yb = min(W, vx0 + vw), min(H, vy0 + vh)
    if xb > xa and yb > ya:
        reg = dst[ya:yb, xa:xb].astype(np.float32)
        dst[ya:yb, xa:xb] = (reg * (1 - k) + im[ya - vy0:yb - vy0, xa - vx0:xb - vx0] * k).astype(np.uint8)


ui.UI['s04_salons'] = salons_ui


def moderation_ui(dst, f, p):
    """#30 : interface de MODÉRATION de l'admin. Il appuie sur « Restaurer les permissions » : chaque commande apparaît… et
    passe aussitôt au rouge, ANNULÉE. p : t, dur, essais (âges des essais)"""
    t = p['t']; dur = p.get('dur', 130)
    k = min(ease(min(1.0, (t + 1) / 7.0), 'out3'), ease(min(1.0, max(0.0, (dur - t) / 6.0)), 'out'))
    if k <= 0.01: return
    K = ui.KIT; W, H = ui.W, ui.H
    w, h = W * 0.36, H * 0.60
    x0 = W * 0.60 + (1 - k) * 60; y0 = H * 0.14; x1, y1 = x0 + w, y0 + h
    fill_poly(dst, ui.rrect(x0 + 10, y0 + 12, x1 + 10, y1 + 12, 22), (0, 0, 0), 0.4 * k)
    fill_poly(dst, ui.rrect(x0, y0, x1, y1, 22), ui.hexc(K['card']), 0.97 * k)
    fill_poly(dst, ui.rrect(x0, y0, x1, y0 + 84, 22), ui.hexc(K['card2']), k)
    bx, by = x0 + 46, y0 + 42                                    # bouclier
    fill_poly(dst, np.array([(bx - 18, by - 20), (bx + 18, by - 20), (bx + 18, by + 2), (bx, by + 22), (bx - 18, by + 2)], np.float32),
              ui.hexc('#e74c3c'), k)
    ui.put_text(dst, 'MODÉRATION', x0 + 84, y0 + 42, 'montbold', 34, K['text'], anchor='lm', alpha=k, spacing=2)
    essais = p.get('essais', (14, 40, 64))
    bt = (t - essais[0]) if t >= essais[0] else -99
    press = any(0 <= t - e < 5 for e in essais)
    fill_poly(dst, ui.rrect(x0 + 34, y0 + 116, x1 - 34, y0 + 196, 14), ui.hexc('#4752c4' if press else '#5865f2'), k)
    ui.put_text(dst, 'Restaurer les permissions', (x0 + x1) / 2, y0 + 156, 'montbold', 32, '#ffffff', anchor='cm', alpha=k)
    for i, e in enumerate(essais):
        if t < e: continue
        a = k * min(1.0, (t - e + 1) / 4.0)
        ry = y0 + 236 + i * 92
        rouge = t - e >= 8
        fill_poly(dst, ui.rrect(x0 + 34, ry, x1 - 34, ry + 74, 12), ui.hexc('#3a1c1e' if rouge else K['card2']), 0.97 * a)
        fill_poly(dst, ui.rrect(x0 + 34, ry, x0 + 42, ry + 74, 4), ui.hexc(K['red'] if rouge else K['green']), a)
        ui.put_text(dst, 'Restaurer les permissions', x0 + 62, ry + 37, 'monts', 27, K['muted'] if rouge else K['text'], anchor='lm', alpha=a)
        if rouge:
            tw_ = ui.text_w('Restaurer les permissions', 'monts', 27)
            line_mask_draw(dst, [np.array([(x0 + 60, ry + 38), (x0 + 64 + tw_, ry + 38)], np.float32)], ui.hexc(K['red']), width=3, alpha=a,
                           additive=False)
            ui.put_text(dst, 'ANNULÉE', x1 - 56, ry + 37, 'montbold', 27, K['red'], anchor='rm', alpha=a, spacing=1)
        else:
            ang = (t - e) * 0.9                                   # petit sablier qui tourne
            cx, cy = x1 - 80, ry + 37
            line_mask_draw(dst, [np.array([(cx + 14 * math.cos(ang + q * 0.5), cy + 14 * math.sin(ang + q * 0.5)) for q in range(9)], np.float32)],
                           ui.hexc(K['muted']), width=3, alpha=a, additive=False)


ui.UI['s04_mod'] = moderation_ui

_MTX = {}


def _metallix_photo(w, h):
    """« ancienne image » de Metallix (planche du film 1) : sprite agrandi, désaturé, sépia, lignes de balayage"""
    if (w, h) in _MTX: return _MTX[(w, h)]
    sh = sprites.sheet('metallix')
    fr = sh.frame('r2_10', sh.faces)
    rgba = fr.rgba
    hh, ww = rgba.shape[:2]
    s = min((w * 0.62) / ww, (h * 0.86) / hh)
    sp = cv2.resize(rgba, (max(1, int(ww * s)), max(1, int(hh * s))), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    im = np.zeros((h, w, 3), np.float32)
    im[:] = np.array((40, 52, 60), np.float32) * np.linspace(1.1, 0.7, h)[:, None, None]
    ox, oy = (w - sp.shape[1]) // 2, h - sp.shape[0] - int(h * 0.04)
    a = sp[..., 3:4] / 255.0
    rgb = sp[..., :3][..., ::-1]                                  # RGB -> BGR
    reg = im[oy:oy + sp.shape[0], ox:ox + sp.shape[1]]
    im[oy:oy + sp.shape[0], ox:ox + sp.shape[1]] = reg * (1 - a) + rgb * a
    lum = im.mean(-1, keepdims=True)
    im = im * 0.25 + lum * np.array((0.78, 0.92, 1.08), np.float32) * 0.75     # sépia froid, presque gris
    im[::4] *= 0.82
    rs = np.random.RandomState(2)
    im += rs.randn(h, w, 1).astype(np.float32) * 9
    out = np.clip(im, 0, 255).astype(np.uint8)
    _MTX[(w, h)] = out
    return out


def dossiers_ui(dst, f, p):
    """#81 : l'INTERFACE de Chronox (violette) : plusieurs dossiers ; l'un s'ouvre sur une ancienne image de Metallix.
    p : t, dur, ouvre (âge où le dossier s'ouvre). Aucun texte inventé : les noms des dossiers sont brouillés."""
    t = p['t']; dur = p.get('dur', 150); ouv = p.get('ouvre', 52)
    k = min(ease(min(1.0, (t + 1) / 8.0), 'out3'), ease(min(1.0, max(0.0, (dur - t) / 8.0)), 'out'))
    if k <= 0.01: return
    W, H = ui.W, ui.H
    VI, VI2, TXT = '#8a2be2', '#c79bff', '#e9dcff'
    w, h = W * 0.50, H * 0.62
    x0 = W * 0.46 + (1 - k) * 60; y0 = H * 0.07; x1, y1 = x0 + w, y0 + h
    gl = (int(t) % 23 == 0)
    jx = 8 if gl else 0
    X2._sglow(dst, (x0 + x1) / 2, (y0 + y1) / 2, w * 0.6, h * 0.6, X2._c3(VI), 0.25 * k, p=1.5)
    fill_poly(dst, ui.rrect(x0 + jx, y0, x1 + jx, y1, 18), _c('#120a1c'), 0.92 * k)
    line_mask_draw(dst, [np.vstack([ui.rrect(x0 + jx, y0, x1 + jx, y1, 18)] * 1)], _c(VI2), width=2.5, alpha=0.9 * k)
    fill_poly(dst, ui.rrect(x0 + jx, y0, x1 + jx, y0 + 64, 18), _c('#2a1440'), k)
    for i in range(3):
        fill_poly(dst, _cercle(x0 + 36 + 30 * i + jx, y0 + 32, 8), _c(VI2), 0.8 * k)
    rs = np.random.RandomState(5)
    sel = 4
    if t < ouv + 4:
        for i in range(8):                                        # grille de dossiers
            cx = x0 + w * (0.16 + 0.225 * (i % 4)) + jx; cy = y0 + 64 + h * (0.27 + 0.36 * (i // 4))
            a = k * min(1.0, max(0.0, (t - 4 - 2 * i) / 5.0))
            if a <= 0.01: continue
            if i == sel and t >= ouv - 14:
                fill_poly(dst, ui.rrect(cx - 92, cy - 72, cx + 92, cy + 96, 14), _c(VI), 0.35 * a)
            fill_poly(dst, np.array([(cx - 60, cy - 42), (cx - 18, cy - 42), (cx - 8, cy - 30), (cx + 60, cy - 30), (cx + 60, cy + 42),
                                     (cx - 60, cy + 42)], np.float32), _c('#5a2a9a'), a)
            fill_poly(dst, ui.rrect(cx - 60, cy - 20, cx + 60, cy + 42, 6), _c('#7d45c8'), a)
            for q in range(int(3 + 4 * rs.rand())):               # nom brouillé (blocs)
                bw = 10 + 12 * rs.rand()
                fill_poly(dst, _rect(cx - 60 + q * 22, cy + 62, cx - 60 + q * 22 + bw, cy + 74), _c(TXT), 0.45 * a)
    if t >= ouv:                                                  # l'image s'ouvre
        u = ease(min(1.0, (t - ouv) / 10.0), 'out3')
        pw, ph = int(w * 0.62), int(h * 0.72)
        cx, cy = (x0 + x1) / 2 + jx, y0 + 64 + (h - 64) / 2
        sc = 0.3 + 0.7 * u
        iw, ih = max(2, int(pw * sc)), max(2, int(ph * sc))
        img = cv2.resize(_metallix_photo(pw, ph), (iw, ih), interpolation=cv2.INTER_AREA).astype(np.float32)
        xa, ya = int(cx - iw / 2), int(cy - ih / 2)
        fill_poly(dst, _rect(xa - 8, ya - 8, xa + iw + 8, ya + ih + 8), _c(VI2), k * u)
        xs, ys = max(0, xa), max(0, ya); xe, ye = min(W, xa + iw), min(H, ya + ih)
        if xe > xs and ye > ys:
            reg = dst[ys:ye, xs:xe].astype(np.float32)
            aa = k * u
            dst[ys:ye, xs:xe] = (reg * (1 - aa) + img[ys - ya:ye - ya, xs - xa:xe - xa] * aa).astype(np.uint8)
            if gl:
                dst[ys:ye, xs:xe, 2] = np.roll(dst[ys:ye, xs:xe, 2], 6, axis=1)


ui.UI['s04_dossiers'] = dossiers_ui


# ------------------------------------------------------------------ musique composée
def _decode(rel):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(paths.ROOT, rel), '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)


def _allonge(src, n, SR, fin_s=96.0, reprise_s=8.0, xf=1.5):
    """n échantillons de src ; au-delà de fin_s, fondu enchaîné vers reprise_s (boucle propre)"""
    a, b, x = int(fin_s * SR), int(reprise_s * SR), int(xf * SR)
    out = src[:min(len(src), a + x)].copy()
    while len(out) < n:
        nxt = src[b:a + x].copy()
        r = np.linspace(0, 1, x, dtype=np.float32)[:, None]
        out[-x:] = out[-x:] * (1 - r) + nxt[:x] * r
        out = np.vstack([out, nxt[x:]])
    return out[:n]


def _deforme(seg, SR):
    """la musique de Snowdin qui SE DÉFORME (#27) : le même enregistrement relu de plus en plus lentement, en vacillant,
    avec des trous de plus en plus fréquents, et qui s'éteint"""
    n = len(seg); t = np.arange(n) / SR; T = n / SR; u = t / T
    r = 1.0 - 0.5 * u ** 1.2 + 0.07 * u * np.sin(2 * np.pi * 4.5 * t) + 0.05 * u * np.sin(2 * np.pi * 0.8 * t)
    pos = np.clip(np.cumsum(r), 0, n - 1)
    out = np.stack([np.interp(pos, np.arange(n), seg[:, c]) for c in range(2)], 1).astype(np.float32)
    rs = np.random.RandomState(7)
    g = np.ones(n, np.float32)
    k = int(0.5 * SR)
    while k < n:
        uu = k / n
        w = int((0.04 + 0.06 * rs.rand()) * SR)
        if rs.rand() < 0.2 + 0.7 * uu: g[k:k + w] *= 0.06
        k += int((0.36 - 0.24 * uu) * SR)
    g = np.convolve(g, np.ones(240, np.float32) / 240, 'same')
    env = (1 - u) ** 0.7
    return out * (g * env)[:, None].astype(np.float32)


def musique_s04(D, cles):
    m = D.marks; N = D.N
    fg, fs, fc, fcc, fe = m['m_glitch'], m['m_silence'], m['m_combat'], m['m_cc'], m['m_evil']
    nom = 's04_musique_%d_%d_%d_%d_%d_%d.wav' % (fg, fs, fc, fcc, fe, N)
    p = os.path.join(paths.ROOT, 'out', 'film2', nom)
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's04_musique_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 's04_musique_*_48k.wav')):
            os.remove(old)
        SR = 48000
        out = np.zeros((int((N + 90) / 30.0 * SR), 2), np.float32)

        def pose(seg, t0, db, fi, fo):
            n = len(seg); j0 = int(t0 * SR)
            if n <= 0 or j0 >= len(out): return
            g = np.full(n, 10 ** (db / 20.0), np.float32)
            if fi > 0:
                k = min(n, int(fi * SR)); g[:k] *= np.linspace(0, 1, k, dtype=np.float32)
            if fo > 0:
                k = min(n, int(fo * SR)); g[n - k:] *= np.linspace(1, 0, k, dtype=np.float32)
            n = min(n, len(out) - j0)
            out[j0:j0 + n] += seg[:n] * g[:n, None]
        J = _allonge(_decode(MUS_JOIE), int((fg / 30.0 + 7.0) * SR), SR)
        ig = int(fg / 30.0 * SR)
        pose(J[:ig], 0.0, -1.0, 0.0, 0.0)
        pose(_deforme(J[ig:ig + int(5.5 * SR)], SR), fg / 30.0, -1.0, 0.0, 0.3)
        T = _decode(MUS_TENSION)
        t0 = fg / 30.0 + 2.5
        pose(T[:int(max(0.5, fs / 30.0 - t0) * SR)], t0, -5.0, 2.5, 0.03)
        Dd = _decode(MUSIQUE)
        pose(Dd[int(14.0 * SR):int((14.0 + (fcc - fc) / 30.0 + 1.2) * SR)], fc / 30.0, -3.0, 0.4, 1.2)
        Ev = _decode(MUS_APRES)
        pose(Ev[:int(((N - fe) / 30.0 + 1.0) * SR)], fe / 30.0, -1.0, 1.5, 2.0)
        import soundfile as sf
        sf.write(p, out, SR, subtype='FLOAT')
    kit.musique(D, p, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=1.5, cles=sorted(cles), credit=CREDIT)


# ------------------------------------------------------------------ figurants (membres du serveur Undertale)
FIG = [  # clé, x, d, face, 'p:'pose | 'a:'anim | 'm:'anim de marche (vitesse, x_fin)
    ('fond3', -1135.0, 240.0, 1, 'p:parle_trois_quarts'),          # deux membres discutent près de l'entrée
    ('fond2', -1075.0, 246.0, -1, 'p:explique_bras_ouverts'),
    ('fond5', -585.0, 330.0, 1, 'p:garde_3_4_regard_camera'),       # un RP de combat
    ('fond4', -525.0, 336.0, -1, 'p:pointe_du_doigt_defi_de_face'),
    ('fond6', -95.0, 282.0, 1, 'a:saute_bras_ecartes'),             # un événement qui s'organise
    ('fond1', -35.0, 276.0, -1, 'p:poing_leve_victoire'),
    ('fond4', 25.0, 290.0, -1, 'a:idle_tape_du_pied'),
    ('fond1', -1500.0, 405.0, 1, 'm:marche:0.62:700'),               # des passants au fond
    ('fond5', 380.0, 372.0, -1, 'm:marche:0.55:-1450'),
]


def build(duree=300.0):
    D, S = kit.scene(duree, vue='r2:snowdin', lumiere='neige')
    F = film2.Film(D, 4)
    A = acteurs(D, F)
    E, H, K = A['evan'], A['ashura'], A['chronox']
    AD = F.acteur('Administrateur', x=-720.0, face=-1, pose='neutre')
    E.warp(-900.0, 0); H.warp(-990.0, 0); E.face = H.face = 1
    E.visible = H.visible = AD.visible = K.visible = False
    E.pose('neutre_profil'); H.pose('neutre')
    st = dict(fige=False, foule=True, cles=[])
    MB = []
    for (cle, x, d, face, quoi) in FIG:
        a = kit.acteur(D, cle, x, face, d, None)
        k, _, r = quoi.partition(':')
        if k == 'p': a.pose(r)
        elif k == 'a': a.play(r, loop='loop')
        else:
            nm, v, xf = r.split(':')
            a.play(nm, loop='loop'); a.marche = (float(v), float(xf), x)
        MB.append(a)

    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)
    def tache(g): return kit.maintenant(D, g)
    def cle(db, rampe=8):
        st['cles'].extend([(max(0, D.f - rampe), st.get('niv', 0.0)), (D.f + rampe, db)]); st['niv'] = db

    def garde(e):
        e['keep'] = True
        return e

    def passants():
        while not st['fige']:
            for a in MB:
                mm = getattr(a, 'marche', None)
                if mm and a.visible:
                    v, xf, x0 = mm
                    a.x += v if xf > x0 else -v
                    if (xf > x0 and a.x > xf) or (xf < x0 and a.x < xf): a.x = x0
            yield 1

    def ambiance():
        k = 0
        while True:
            son('ambiance/vent/vent_parc_01', 0.28, dur=25.0, fi=2.0, fo=2.0, start=0.0)
            k += 1
            yield 22 * 30

    def foule():
        k = 0
        while st['foule']:
            son('ambiance/foule/murmure_place_publique_01', 0.22, dur=2.15, fi=0.08, fo=0.12, start=(2.0 * k) % 22.0)
            k += 1
            yield 60

    def marche(a, x1, anim, vit, fin=None, fps=None):
        a.face = 1 if x1 > a.x else -1
        a.play(anim, fps=fps, loop='loop')
        yield from D.move(a, x=x1, dur=max(2, int(abs(x1 - a.x) / vit)), e='lin')
        if fin: a.pose(fin)

    def apparait(a):
        a.visible = True
        D.fx('r_teleport', 14, 'over', x=a.x, y=0.0, h=34, couleur='#7f9dff', sens=-1, force=0.8)
        decor2.lumiere(D, a.x, 20.0, '#9fb4ff', 0.8, 90.0, 12)

    def fige():
        """#27 : les membres cessent de bouger (image figée, la foule se tait)"""
        st['fige'] = True; st['foule'] = False
        for a in MB:
            if a.visible: a.raw(a.gk, a.faces, a.air)

    def cadre_sol(a, label, duree, z=16.0, dx=0.0, cy=18.0):
        """plan serré sur un perso à terre (gros_plan cadre une tête debout) : il occupe le bas du centre de l'image"""
        kit._annule_triche(D)
        a.d = 0.0
        return kit._coupe(D, 'gros', label, a.x + dx, a.y + cy, z, a.y + 21.0, duree, True, 1.03)

    def main():
        D.warp_on()
        tache(ambiance()); tache(foule()); tache(passants())
        # ================================================================== #0 : arrivée à Snowdin, le village vit
        kit.plan_large(D, -760.0, z=2.3, duree=170, pousse=1.06, label='#0 Snowdin')
        st['cles'].append((0, 0.0)); st['niv'] = 0.0
        yield 70
        kit.plan_large(D, -930.0, z=3.6, duree=150, pousse=1.04, label='#0 arrivée')
        yield 16
        apparait(H); son('puissance/teleportation/teleport_whoosh_01', 0.6, at=H.x)
        yield 7
        apparait(E); son('puissance/teleportation/apparition_claque_01', 0.5, at=E.x)
        yield 24
        E.pose('regarde_en_l_air'); H.pose('neutre')
        yield 14
        # #1 : COMPTEUR
        kit.plan_large(D, -820.0, z=2.7, duree=160, pousse=1.05, label='#1 compteur')
        son('tech/notifications/ding_instrument_01', 0.55)
        n1 = F.carte(1, style='info', pos='haut', dur=118)
        D.ui('members', n1, n='8 421', fade=8)
        yield n1 - 6
        # ================================================================== #2–5
        cle(-9.0)
        yield from F.L(2, cadre='gros', pose='regarde_en_l_air', apres='neutre_profil')
        kit.champ(D, H, E)
        yield from F.L(3, pose='bras_croises')
        kit.champ(D, E, H)
        yield from F.L(4, pose='pouce_leve', apres='neutre_profil')
        kit.gros_plan(D, H, duree=90)
        yield 8
        yield from F.L(5, pose='yeux_fermes_tete_basse', apres='bras_croises')
        kit.plan_a_deux(D, H, E, duree=60, label='#5 silence gêné')
        E.pose('gene')
        yield 34
        # ================================================================== #6–10 : l'administrateur
        AD.visible = True; AD.warp(-680.0, 0); AD.face = -1
        E.face = 1
        kit.plan_groupe(D, H, E, AD, duree=110, label='#6 l\'administrateur arrive')
        AD.play('marche_sautillee', fps=9, loop='loop')
        son('combat/pas/pas_gravier_01', 0.35, at=AD.x)
        yield from D.move(AD, x=-800.0, dur=64, e='lin')
        AD.pose('main_levee_salut'); E.pose('neutre_profil')
        yield 12
        kit.champ(D, AD, E)
        yield from F.L(7, pose='main_levee_salut', apres='neutre')
        kit.champ(D, E, AD)
        yield from F.L(8, pose='tend_la_main', apres='neutre_profil')
        kit.gros_plan(D, H, duree=80)
        yield from F.L(9, pose='bras_croises')
        AD.pose('clin_oeil')
        kit.plan_groupe(D, H, E, AD, duree=150)
        yield from F.L(10, pose='geste_explique', apres='neutre')
        AD.face = 1
        tache(marche(AD, -650.0, 'marche_sautillee', 1.0, fps=9))
        yield 10
        tache(marche(E, -740.0, 'marche_2', 1.0))
        yield 30
        # ================================================================== #11 : la visite, montage rapide des salons
        D.mark('m_mont0'); cle(-1.0, 10)
        kit.plan_large(D, -300.0, z=2.5, duree=240, pousse=1.04, label='#11 visite des salons')
        D.cam.to(220, 'lin', cx=200.0)
        per = 36
        nsal = 8 + per * len(SALONS) + 10
        D.ui('s04_salons', nsal, per=per)
        for i in range(len(SALONS)):
            son('tech/notifications/clic_instrument_0%d' % (1 + i % 2), 0.45, f=D.f + 6 + i * per)
        yield nsal - 4
        # ================================================================== #12 : les activités
        E.visible = AD.visible = True
        AD.warp(-130.0, 0); E.warp(-200.0, 0); E.face = 1; AD.face = -1
        E.pose('de_dos'); AD.pose('mains_poches_profil')
        kit.plan_large(D, -110.0, z=3.8, duree=70, pousse=1.05, label='#12 un événement')
        yield 58
        AD.face = -1; AD.pose('geste_explique'); E.face = 1; E.pose('reflexion')
        kit.plan_a_deux(D, E, AD, duree=70, label='#12 gestion des événements')
        yield 56
        E.warp(-640.0, 0); AD.warp(-470.0, 0); E.face = 1; AD.face = -1
        E.pose('pouce_leve'); AD.pose('clin_oeil_haussement')
        kit.plan_large(D, -560.0, z=3.4, duree=70, pousse=1.05, label='#12 RP')
        yield 54
        D.mark('m_mont1'); cle(-9.0, 10)
        # ================================================================== #13–14 : en marchant
        E.warp(-640.0, 0); AD.warp(-535.0, 0); E.face = AD.face = 1
        n = F.duree(13) + F.duree(14) + 16
        dx = 310.0
        E.play('marche_2', loop='loop'); AD.play('marche_sautillee', fps=9, loop='loop')
        tache(D.move(E, x=E.x + dx, dur=n, e='lin')); tache(D.move(AD, x=AD.x + dx, dur=n, e='lin'))
        kit.plan_a_deux(D, E, AD, duree=n, pousse=1.0, label='#13 en marchant')
        D.cam.to(n, 'lin', cx=D.cam.cx + dx)
        son('combat/pas/pas_gravier_02', 0.28, at=E.x, dur=min(n / 30.0, 8.0), fo=0.5)
        yield 8
        yield from F.L(13)
        yield from F.L(14)
        yield max(1, n - 8 - F.duree(13) - F.duree(14))
        E.pose('neutre_profil'); AD.pose('neutre'); AD.face = -1
        E.warp(-330.0, 0); AD.warp(-225.0, 0)
        # ================================================================== #15–16 : arrêt
        H.visible = True; H.warp(-430.0, 0); H.face = 1; H.pose('neutre')
        kit.plan_groupe(D, H, E, AD, duree=150, label='#15 arrêt')
        yield 10
        yield from F.L(15, pose='main_au_menton', apres='neutre')
        E.face = 1
        yield from F.L(16, cadre='gros', pose='reflexion', apres='neutre_profil')
        yield 26
        # ================================================================== #17–18 : notification rouge
        kit.plan_a_deux(D, E, AD, duree=120, label='#17 notification')
        ping = garde(D.fx('s04_ping', 100000, 'over', attach=AD, off=(0.0, 34.0)))
        son('tech/notifications/ding_instrument_grave_01', 0.7)
        yield 18
        son('tech/bips/erreur_buzz_jeu_01', 0.45)
        F.info('', F.texte(18), style='alerte', pos='haut', dur=120)
        AD.pose('oeil_bleu'); E.pose('surprise')
        yield 40
        # #19 : il consulte l'alerte
        kit.gros_plan(D, AD, duree=70)
        AD.pose('geste_explique')
        yield 46
        yield from F.L(20, pose='haussement_epaules', apres='neutre')
        kit.champ(D, E, AD)
        yield from F.L(21, pose='surprise', apres='neutre_profil')
        kit.champ(D, AD, E)
        yield from F.L(22, pose='clin_oeil_haussement', apres='neutre')
        # ================================================================== #23–26 : cascade
        kit.plan_groupe(D, H, E, AD, duree=170, label='#23 cascade')
        yield 12
        for k, i in enumerate((24, 25, 26)):
            F.info('', F.texte(i), style='alerte', pos='hd', slot=k, dur=170 - 30 * k)
            son('tech/bips/erreur_buzz_jeu_0%d' % (k + 1), 0.5)
            D.fx('s04_ping', 30, 'over', attach=AD, off=(0.0, 34.0), rebond=0.0)
            if k == 0: E.pose('nerveux')
            if k == 1: H.pose('surprise'); AD.pose('yeux_vides')
            yield 30
        yield 50
        # ================================================================== #27 : musique déformée, membres figés, le lointain disparaît
        D.mark('m_glitch'); cle(-4.0, 6)
        kit.plan_large(D, -260.0, z=2.25, duree=170, pousse=1.05, label='#27 le serveur se dérègle')
        fige()
        son('tech/glitch/interference_hf_01', 0.4, dur=5.5, fo=1.0)
        vide = garde(D.fx('s04_vide', 100000, 'under', x0=420.0, x1=2300.0, y0=-40.0, y1=520.0, d=1100.0, bloc=24.0,
                          prog=[(0, 0.0), (150, 0.55), (600, 0.95)]))

        def vers_glitch(n=110):
            v = decor2.variante('snowdin', 'neige', 'glitch')
            for i in range(n + 1):
                D.bg['mix'] = (v, ease(i / float(n), 'io'))
                yield 1
        tache(vers_glitch())
        for k in range(4):
            yield 26 + 9 * k
            D.glitch(2 + k % 2, 0.35 + 0.1 * k); son('tech/glitch/interference_gsm_0%d' % (1 + k), 0.3)
        yield 30
        decor2.pose(D, 'snowdin', lumiere='neige', etat='glitch')
        # #28–29
        yield from F.L(28, cadre='gros', pose='surprise', apres='neutre')
        yield from F.L(29, cadre='gros', pose='oeil_bleu', apres='neutre')
        # #30 : interface de modération ; commandes annulées
        AD.face = 1
        kit.gros_plan(D, AD, cote=0.27, taille=0.95, duree=150, label='#30 modération')
        D.stop_fx(ping, 6)
        AD.pose('pointe')
        essais = (14, 40, 64)
        D.ui('s04_mod', 122, essais=essais)
        for e in essais:
            son('tech/notifications/clic_instrument_01', 0.5, f=D.f + e)
            son('tech/bips/acces_refuse_buzzer_0%d' % (1 + essais.index(e)), 0.45, f=D.f + e + 8)
        yield 112
        yield from F.L(31, cadre='gros', pose='yeux_vides')
        # ================================================================== #32–33 : le compteur chute, les membres s'effacent
        kit.plan_large(D, -330.0, z=2.3, duree=170, pousse=1.05, label='#33 le compteur chute')
        etapes = (('8 421', None), ('7 980', '8 421'), ('6 412', '7 980'), ('3 847', '6 412'))
        vis = [a for a in MB]
        for k, (nb, prev) in enumerate(etapes):
            n = 34 if k < 3 else 60
            D.ui('members', n, n=nb, prev=prev, t_change=0, fade=0 if k else 6)
            if k:
                son('tech/bips/erreur_buzz_jeu_02', 0.3)
                for a in vis[(k - 1) * 3:k * 3]:
                    pixels(D, a, 34, sens=-1.0, teinte=(255, 120, 230))
                son('puissance/teleportation/disparition_pop_0%d' % k, 0.35)
                D.glitch(2, 0.3)
            yield n
        # ================================================================== #34–35 : l'ombre dans son dos
        D.stop_fx(vide, 8)
        E.face = 1; H.face = 1; AD.face = 1; AD.pose('pointe'); E.pose('neutre_profil'); H.pose('neutre')
        K.visible = True; K.warp(-270.0, 0); K.face = 1; K.pose('neutre'); K.sil = SIL; K.alpha = 0.0
        kit.plan_groupe(D, H, E, AD, duree=90, label='#34 une ombre')
        son('tech/glitch/champ_electromagnetique_02', 0.35, dur=3.0, fo=1.0)
        for i in range(24):
            K.alpha = min(0.92, i / 20.0); K.jit = 0.6 if i % 5 == 0 else 0.0
            yield 1
        K.jit = 0.0
        yield 14
        kit.gros_plan(D, H, duree=40)
        H.pose('recul_effraye')
        yield 22
        yield from F.L(35, pose='pointe_du_doigt', pos='cri', pause=2)
        # ================================================================== #36 : l'impact ; à travers les maisons
        AD.face = -1; AD.pose('esquive')
        K.pose('paume_choc', 1)
        K.x += kit.bbox(AD)[0] + 3.0 - kit.bbox(K)[1]; K.px = K.x
        K.pose('neutre')
        kit.plan_a_deux(D, AD, K, duree=30, pousse=1.0, label='#36 impact')
        yield 6
        K.play('paume_choc', fps=15, loop='once')
        yield 4
        cle(0.0, 2)
        D.flash(4, color=(255, 210, 230), alpha=0.85)
        D.fx('r_choc', 14, 'over', x=AD.x - 4, y=16.0, force=1.0, angle=0, couleur='violet')
        son('combat/coups/coup_poing_tres_lourd_02', 1.0, at=AD.x); son('combat/whoosh/whoosh_lourd_03', 0.7, at=AD.x)
        D.cam.shake(10, 8)
        st['vol'] = True
        tache(vol_admin())
        yield 4
        def efface_ombre():
            for i in range(14):
                K.alpha = max(0.0, 0.92 * (1 - i / 13.0)); K.jit = 0.8
                yield 1
            K.visible = False; K.jit = 0.0; K.alpha = 1.0
        tache(efface_ombre())
        D.fx('r_ombre', 40, 'over', mode='fumee', x=K.x, y=0.0, n=10, taille=12.0, alpha=0.7)
        while st['vol']:
            yield 1
        # #36 (suite) : il tente de se relever ; #37 son rôle disparaît
        AD.d = 0.0; AD.warp(1180.0, 0); AD.face = 1; AD.pose('a_terre')
        cadre_sol(AD, '#36 il tente de se relever', 150)
        D.fx('r_poussiere', 40, 'over', x=AD.x, y=0.0, n=8, taille=9, couleur='blanche')
        yield 30
        AD.pose('esquive_accroupi')
        for i in range(10):
            AD.jit = 0.5 if i % 2 else 0.0
            yield 2
        AD.jit = 0.0
        role = garde(D.fx('s04_role', 110, 'over', attach=AD, off=(0.0, 34.0), bascule=36))
        son('tech/notifications/ding_instrument_grave_01', 0.5)
        yield 34
        son('tech/bips/erreur_instrument_01', 0.6); D.glitch(2, 0.4)
        F.info('', F.texte(37), style='role', pos='haut', dur=100)
        yield 40
        AD.pose('a_terre')
        son('combat/chutes/chute_corps_sourde_01', 0.5, at=AD.x)
        yield 36
        # ================================================================== #38 : Chronox émerge des interférences
        E.face = 1; H.face = 1; E.pose('garde'); H.pose('garde_prete')
        K.visible = True; K.warp(0.0, 0); K.face = -1; K.alpha = 1.0; K.sil = SIL
        kit.champ(D, K, E, taille=0.72, duree=120, label='#38 Chronox émerge')
        D.glitch(5, 0.9)
        son('tech/glitch/interference_hf_03', 0.55, dur=4.0, fo=1.0); son('puissance/teleportation/magie_resonance_01', 0.45, at=0.0)
        D.fx('r_ombre', 70, 'under', mode='fumee', x=0.0, y=0.0, n=16, taille=16.0, alpha=0.85)
        D.fx('r_eclair', 34, 'over', x=0.0, y=20.0, r=26, n=4, couleur='violet')
        K.play('apparait', fps=7, loop='once')
        for i in range(36):
            if i % 9 == 0: D.glitch(2, 0.6)
            yield 1
        K.sil = None; K.pose('neutre')
        D.mark('m_silence')                                       # #39 : la musique s'arrête net
        D.flash(3, color=(220, 160, 255), alpha=0.5)
        yield 50
        # #40–42
        yield from F.L(40, cadre='gros', pose='recul_effraye')
        kit.champ(D, E, H)
        yield from F.L(41, pose='nerveux', apres='garde')
        kit.champ(D, H, E)
        yield from F.L(42, pose='poings_serres')
        # #43 : très gros plan des yeux
        K.face = -1; K.pose('neutre')
        x0, x1, y0, y1 = kit.bbox(K)
        ht = kit.hauteur_debout(K)
        z = 46.0
        cxk = (x0 + x1) / 2.0 + K.face * ht * 0.06
        kit._annule_triche(D)
        kit._coupe(D, 'gros', '#43 les yeux', cxk, K.y + ht * 0.68, z, K.y + ht * 0.8, 80, True, 1.07)
        son('ambiance/coeur/battement_coeur_unique_01', 0.6)
        son('puissance/grondements/grondement_fond_01', 0.35, dur=3.0, fo=1.2)
        yield 72
        E.face = 1; H.face = 1
        kit.champ(D, K, H)
        yield from F.L(44, pose='main_hanche', apres='neutre')
        kit.champ(D, E, K)
        yield from F.L(45, pose='pointe_du_doigt', apres='garde')
        kit.gros_plan(D, H, duree=200)
        yield from F.L(46, pose='garde_prete')
        kit.champ(D, K, E)
        yield from F.L(47, pose='haussement_epaules', apres='neutre')
        # ================================================================== #48–50 : l'admin rampe ; déconnecté
        AD.visible = True; AD.pose('a_terre')
        holo = garde(D.fx('s04_holo', 100000, 'under', x=AD.x + 40.0, y=10.0, w=22.0, h=12.0))
        cadre_sol(AD, '#48 il rampe', 120, dx=8.0)
        for i in range(56):
            AD.x += 0.32 if (i // 7) % 2 == 0 else 0.05
            AD.jit = 0.35 if (i // 7) % 2 == 0 and i % 3 == 0 else 0.0
            if i % 14 == 0: son('combat/chutes/glissade_terre_0%d' % (1 + (i // 14) % 3), 0.25, at=AD.x)
            yield 1
        AD.jit = 0.0
        kit.gros_plan(D, K, duree=60, label='#48 il tourne la tête')
        K.face = -1; K.pose('neutre')
        yield 22
        K.face = 1; son('combat/whoosh/whoosh_tres_court_02', 0.3, at=K.x)
        yield 34
        cadre_sol(AD, '#49 déconnecté', 120, dx=8.0)
        yield 6
        F.info('', F.texte(49), style='alerte', pos='haut', dur=84, scale=1.2)
        son('tech/bips/erreur_buzz_jeu_03', 0.6)
        yield 40
        # #50 : pluie de pixels
        pixels(D, AD, 58, sens=1.0, teinte=(150, 220, 255))
        D.fx_set(holo, alpha=[(D.f - holo['t0'], 1.0), (D.f - holo['t0'] + 30, 0.0)])
        son('puissance/teleportation/magie_scintille_03', 0.55, at=AD.x); son('tech/glitch/interference_hf_05', 0.35, dur=2.0, fo=0.8)
        yield 64
        D.stop_fx(holo, 0)
        # ================================================================== #51–78 : COMBAT 1
        K.warp(0.0, 0); K.face = 1; K.pose('neutre'); K.sil = None; K.alpha = 1.0
        E.visible = H.visible = True
        D.mark('m_combat')
        st['cles'].append((D.f - 3, 0.0)); st['niv'] = 0.0
        yield from combat(D, S, F, A)
        D.mark('m_cc')
        # ================================================================== #79–83 : Chronox seul
        st['cles'].append((D.f + 2, 0.0))
        K.visible = True; K.pose('neutre')
        kit.plan_large(D, K.x - 40.0, z=3.4, duree=140, pousse=1.06, label='#79 Chronox seul')
        son('ambiance/vent/vent_fort_village_01', 0.3, dur=20.0, fi=1.0, fo=2.0)
        yield 50
        D.mark('m_evil')
        yield 40
        cle(-4.0, 10)
        yield from F.L(80, cadre='gros', pose='reflexion', apres='neutre')
        # #81 : son interface ; une ancienne image de Metallix
        K.face = 1
        kit.gros_plan(D, K, cote=0.26, taille=0.95, duree=170, label='#81 dossiers')
        K.pose('presentation')
        D.ui('s04_dossiers', 156, ouvre=58)
        son('tech/glitch/modem_connexion_01', 0.25, dur=2.0, fo=0.6)
        son('tech/notifications/clic_instrument_02', 0.4, f=D.f + 58)
        yield 104
        yield from F.L(82, pose='ricane_main_visage', apres='neutre')
        yield 18
        # ================================================================== #83 : vue extérieure ; l'icône se fissure et disparaît
        cle(0.0, 10)
        decor2.pose(D, 'espace', lumiere='espace', etat='normal')
        K.visible = False
        kit._annule_triche(D)
        kit._coupe(D, 'large', '#83 vue extérieure', 0.0, 118.0, 4.3, 30.0, 230, True, 1.05)
        ile = garde(D.fx('s04_ile', 100000, 'over', x=0.0, y=124.0, R=27.0, eclat=150,
                         fissure=[(0, 0.0), (40, 0.0), (70, 0.35), (100, 0.55), (140, 1.0)]))
        yield 40
        son('puissance/verre/glace_craque_01', 0.6)
        yield 30
        son('puissance/verre/glace_craque_02', 0.6)
        yield 40
        son('tech/glitch/interference_hf_02', 0.35, dur=2.0, fo=0.8)
        yield 40
        son('puissance/verre/verre_fracas_01', 0.8); son('puissance/explosions/explosion_lointaine_02', 0.6)
        D.cam.shake(6, 10)
        yield 60
        son('puissance/verre/eclats_retombent_02', 0.4)
        yield 50
        F.fin()
        D.mark('fin')
        yield D.N

    def vol_admin():
        """#36 : l'admin projeté vers le fond traverse deux maisons (trou, planches, neige) ; la caméra suit sa trajectoire ;
        ralenti sur le premier mur"""
        hc = 30.0
        kit._annule_triche(D)
        D.cam.free(); D.cam.cut(hc=hc, auto_hc=False)
        maisons = decor2.info('snowdin')['reperes']['maisons']
        m1 = min(maisons, key=lambda m: abs((m[0] + m[1]) / 2 - 390)); m2 = min(maisons, key=lambda m: abs((m[0] + m[1]) / 2 - 890))
        murs = {(w[0], w[1]): w[2] for w in decor2.info('snowdin')['murs']}
        d1, d2 = murs[tuple(m1)] - 10.0, murs[tuple(m2)] - 10.0
        AD.play('esquive', fps=10, loop='once'); AD.trail_n = 4; AD.trail_alpha = 0.4; AD.trail_step = 1
        traj = []                                                       # (x, y, d, visible) image par image

        def seg(xa, ya, da, xb, yb, db, n, vis=True, arc=0.0):
            for i in range(1, n + 1):
                u = i / float(n)
                traj.append((xa + (xb - xa) * u, ya + (yb - ya) * u + arc * math.sin(math.pi * u), da + (db - da) * u ** 1.3, vis))
        x0 = AD.x
        seg(x0, 12.0, 0.0, m1[0] + 70.0, 46.0, d1, 24, arc=26.0)        # vers le 1er mur
        n_mur1 = len(traj)
        seg(m1[0] + 70.0, 46.0, d1, m1[1] - 50.0, 44.0, d1, 9, vis=False)    # dans la maison
        n_sort1 = len(traj)
        seg(m1[1] - 50.0, 44.0, d1, m2[0] + 60.0, 50.0, d2, 9, arc=8.0)    # entre les deux maisons
        n_mur2 = len(traj)
        seg(m2[0] + 60.0, 50.0, d2, m2[1] - 40.0, 46.0, d2, 8, vis=False)
        n_sort2 = len(traj)
        seg(m2[1] - 40.0, 46.0, d2, 1180.0, 0.0, 440.0, 16, arc=10.0)   # il retombe dans la neige
        D.slowmo(scale=0.25, at=n_mur1 - 1, avant=3.0, apres=7.0, rin=3.0, rout=4.0)

        def troue(x, y, d, sens):
            decor2.degat(D, x, 'mur', 40.0, y=y); decor2.choc(D, x, y, 0.8)
            D.fx('r_choc', 12, 'over', x=x, y=y, d=d - 12.0, force=0.9, angle=0)
            D.fx('r_debris', 56, 'over', x=x, y=y, d=d - 12.0, n=24, force=6.0, matiere='bois', taille=4, dir=90 - 40 * sens, ouverture=140)
            D.fx('r_poussiere', 50, 'over', x=x, y=y - 10, d=d - 12.0, n=18, taille=18, couleur='blanche')
            son('combat/chutes/impact_mur_0%d' % (1 + int(abs(x)) % 4), 0.9, at=x); son('combat/sol/fracas_bois_0%d' % (1 + int(abs(x)) % 2), 0.8, at=x)
            D.cam.shake(9, 8)
        for i, (x, y, d, vis) in enumerate(traj):
            AD.x, AD.y, AD.d = x, y, d
            AD.visible = vis
            z = min(11.5, 4.2 * (300.0 + d) / 300.0)                     # l'admin garde ~4 px/unité : lisible au fond
            cy = hc + (y + 14.0 - hc) * 300.0 / (300.0 + d)
            D.cam.cx += (x - D.cam.cx) * (0.55 if i else 1.0); D.cam.cy += (cy - D.cam.cy) * 0.5; D.cam.z += (z - D.cam.z) * 0.35
            if i == n_mur1 - 1: troue(x, y, d, 1); AD.trail_n = 0
            if i == n_sort1 - 1: troue(x, y, d, 1); AD.trail_n = 3
            if i == n_mur2 - 1: troue(x, y, d, 1); AD.trail_n = 0
            if i == n_sort2 - 1: troue(x, y, d, 1); AD.trail_n = 3; son('puissance/debris/effondrement_01', 0.5, at=x)
            yield 1
        AD.trail_n = 0; AD.visible = True; AD.pose('a_terre'); AD.y = 0.0
        D.fx('r_poussiere', 44, 'over', x=AD.x, y=0.0, d=AD.d - 10.0, n=16, taille=14, couleur='blanche')
        son('combat/chutes/chute_corps_sol_02', 0.8, at=AD.x)
        for _ in range(30):
            AD.x += 1.2
            yield 1
        yield 20
        st['vol'] = False

    D.run(main())
    if all(k in D.marks for k in ('m_glitch', 'm_silence', 'm_combat', 'm_cc', 'm_evil')):
        musique_s04(D, sorted(st['cles'] + A['cles']))
    return D


def build_juste():
    D = build(300.0)
    fin = D.marks.get('fin')
    return D if fin is None else build((fin + 14) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's04', workers=2, fondu=(6, 12))
