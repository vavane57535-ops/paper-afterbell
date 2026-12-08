"""s04 « Un serveur prometteur » — COMBAT 1 seulement (battements #51–78) : Evan puis Ashura contre Chronox (base), à Snowdin.
Chronox écrase tout sans forcer : il pare d'une main, marche, ne se met jamais en garde. Le reste de la scène (dialogue #0–50,
#79–83) est fait par l'équipe suivante, qui appelle `combat(D, S, F, A)` entre ses séquences.

  python3 -I scenes2/s04_serveur_prometteur.py [build | png [images…]]      -> out/film2/s04.mp4

Pour l'équipe dialogue : avant `yield from combat(D, S, F, A)`, le décor posé est `snowdin` état `glitch` (lumière `neige`),
A = acteurs(D, F) (Chronox à l'endroit où l'administrateur vient de disparaître ; Evan et Ashura sont replacés à sa gauche).
À la sortie : décor `snowdin` `crepuscule` `ravage`, Evan et Ashura invisibles (Chaos Control), Chronox seul, debout, caméra
rendue à la scène. `A['cles']` reçoit les clés de musique (image, dB) des répliques.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2, decor2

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


def build(duree=90.0):
    D, S = kit.scene(duree, vue='r2:snowdin:glitch', lumiere='neige')
    F = film2.Film(D, 4)
    A = acteurs(D, F)

    def main():
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.3, dur=duree, fi=0.5, fo=1.0)
        yield from combat(D, S, F, A)
        F.fin(sauf=[b['i'] for b in F.b if b['i'] not in PLAGE])
        D.mark('fin')
        yield D.N

    kit.musique(D, MUSIQUE, debut_s=14.0, db=-3.0, fondu_in=0.4, fondu_out=1.5)
    D.run(main())
    D.kit['musique']['cles'] = sorted(A['cles'])
    return D


def build_juste():
    D = build(90.0)
    fin = D.marks.get('fin')
    return D if fin is None else build((fin + 14) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's04', workers=2, fondu=(6, 12))
