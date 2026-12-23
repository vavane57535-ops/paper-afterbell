"""Acte D (Tango se révèle et domine) et outils de nuit partagés avec l'acte E — temps 78 à 109."""
from .base import *
from .base import _e, compo
from .ab import COURSE_E

COURSE_T = ids('tango0', '4_0', '4_5')
BOULE_T = ('4_8', '4_9', '4_10', '4_9')
POING_T = ('8_3', '8_5', '7_2', '8_6')


def nuit(S, k=1.):
    S.ton(**{a: tuple(1 + (v - 1) * k for v in b) if a == 'mul' else tuple(v * k for v in b) if a == 'add' else b for a, b in NUIT_B.items()})


def courseN(S, v, **k):
    lg = k.pop('lignes', True)
    course(S, v, lignes=False, **k)
    nuit(S)
    if lg and v > 30:
        S.lignes(int(14 + v * .16), 0 if k.get('sens', 1) > 0 else 180, v=v * 1.6, al=.6, coul=(190, 255, 210))


def cielN(S, v=(0, 0), **k):
    lg = k.pop('lignes', 0)
    ciel_seul(S, v, **k)
    nuit(S)
    if lg:
        S.lignes(lg, math.degrees(math.atan2(v[1], v[0])), v=max(120, math.hypot(*v) * 1.5), al=.65, coul=(190, 255, 210))


def tour(S, s):
    """La façade de la tour derrière le cadran (même échelle que lui), dans la nuit."""
    z = S.cam.z
    S.fond('ciel', 1400, -420, p=.15)
    S.cam.z = z * max(1., s / 1.1)
    S.fond('mur', 300, -380, .8, p=1.)
    S.cam.z = z
    nuit(S)
    S.assombrit(.8)


def eclair_rouge(S, X, Y):
    """Un des deux seuls fonds abstraits du combat : gardé pour LE coup de l'acte E, moins d'une demi-seconde."""
    S.fond_rayons((58, 8, 18), (255, 104, 36), X, Y, var=S.t // 2)


def aura_t(S, x, y, k=1., al=.9):
    S.aura(x, y, 330 * k, 400 * k, 'vert', al, q=9)


@M.plan(2, sons=[(0, 'dbz/sol/grondement_01', .5), (6, 'dbz/divers/craquement_01', .9), (14, 'verre', .7), (22, 'verre', 1.), (24, 'dbz/divers/tonal_court_02', .7)])
def d1_masque_craque(S):
    """Dans le cratère : le visage du faux Evan se fissure, une lumière verte sort des fentes."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.22, 'lin'))
    S.cam.r = -5
    S.fond('sol_dessus', 260, -420, 1.3, p=.6)
    S.ton((.40, .40, .52))
    S.lumiere(960, 560, 1100, (30, 70, 160), .5, 'halo')
    x, y, e = 960, 640, 11
    S.perso('faux', '103_6' if t < 24 else '103_10', x, y, e, vers=1, lum=.86)
    g = kf(t, (4, 0), (12, .35, 'out'), (14, .35), (20, .7, 'out'), (22, .7), (S.n, 1.15, 'out'))
    if g > 0:
        X, Y = x + 215, y - 130
        for ep, c in ((26, (20, 190, 60)), (12, (160, 255, 150)), (5, (255, 255, 240))):
            S.fissures(X, Y, 480, 4, 9, ep, g=g, coul=c)
        S.lumiere(X, Y, 520 * g, VERT, .55 * g + .1 * (t % 2), 'halo')
    if t >= 14:
        S.debris(x + 200, y - 60, t - 14, 9, 16, var=3, coul=((20, 70, 200), (60, 130, 240), (10, 40, 140)), g=1.1, taille=(10, 24))
    if t >= 24:
        S.ting(x + 262, y - 118, kf(t, (24, 80), (28, 420, 'out')), VERT, 1.)
    S.secoue(t % 8, 6 if t > 4 else 0, 8)


@M.plan(2, sons=[(0, 'explose', 1.1), (0, 'verre_gros', 1.), (4, 'dbz/aura/aura_electrique_01', .8)])
def d2_eclosion(S):
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 5:
        return S.silhouettes([(TG, '5_14', 960, 640, 10, 1, 0)], x=960, larg=(150 + 60 * t, 260 + 190 * t), sol=900, cone=(200, 255, 200))
    k = t - 5
    S.cam.z = kf(k, (0, 1.3), (8, 1., 'out'), (30, 1.05))
    cour(S, 560)
    nuit(S, clamp(k / 8))
    X, Y = 960, 690
    S.rayons(X, Y, 26, (150, 255, 160), .55, r0=300)
    S.objet('cratere', X, 880, .8, 'c', sy=.32, teinte=((10, 40, 30), .35, .8))
    aura_t(S, X, Y - 20, 1.05 + .5 * clamp(1 - k / 6))
    S.eclairs(X, Y, 620, VERT, 6)
    S.perso(TG, '5_14' if k < 16 else '5_13', X, Y, 10, vers=1)
    S.debris(X, Y - 40, k, 34, 38, var=1, coul=((24, 80, 214), (70, 150, 250), (12, 44, 150)), g=.7, taille=(12, 40), ouv=180)   # la peau d'Evan part en morceaux
    if k < 14:
        S.onde(X, Y, 200 + 110 * k, .8 * (1 - k / 14), (200, 255, 200))
    if k < 4:
        S.lumiere(X, Y, 700, BLANC, 1 - k / 4, 'boule')
    S.anneau_sol(X, 880, 300 + 40 * (k % 12), .6 * (1 - (k % 12) / 12), VERT)
    S.secoue(k, 60, 24)


@M.plan(3, sons=[(2, 'voix/film2/chronox_v2_5', 1.1), (0, 'dbz/aura/aura_pulsee_02', .5), (30, 'dbz/divers/metallique_01', .5)])
def d3_tango(S):
    """Tango. Le vrai."""
    t = S.t
    S.cam.z = kf(t, (0, 1.1), (S.n, 1.24, 'lin'))
    S.cam.r = kf(t, (0, 4), (S.n, 1))
    decor(S, d=1.5 * t, z=2., flou=9, lum=.9)
    x = kf(t, (0, 640), (8, 850, 'out'), (S.n, 890, 'lin'))
    S.lumiere(x, 640, 760, (40, 200, 80), .5, 'halo')
    i = '0_0' if t < 14 else '12_4'
    S.perso(TG, i, x, 620, 21, vers=1, contour=None, lueur=(VERT, 20, .8))
    if 20 <= t < 40:
        S.ting(x + 160, 400, kf(t, (20, 60), (24, 330, 'out'), (40, 80)), (255, 70, 70), 1.)
    S.eclairs(x, 640, 520, VERT, 3)
    S.titre('Tango: C\'est bon, j\'ai compris.', TANGO_C)


@M.plan(1, sons=[(6, 'pop', 1.1), (6, 'dash', .8)])
def d4_ou_est_il(S):
    """Il s'efface. Très gros plan d'Erzo : trop tard."""
    t = S.t
    if t < 8:
        S.cam.z = 1.05
        cour(S, 560)
        nuit(S)
        S.perso(E, '0_9', 1420, 860, 8.5, vers=-1, anc='p', ombre=862)
        for j in range(5):
            S.perso(TG, '1_0', 520 + (t * 26) * j * .35, 860, 8.5, vers=1, anc='p', al=.9 * (1 - t / 9) if j else 1 - t / 8, teinte=(VERT, .5) if j else None, sx=1 - t * .1)
        S.cone(520, 760, 520 + 150 * t, 760, 20, 160, VERT, .7) if t > 3 else None
    else:
        k = t - 8
        decor(S, z=2.4, flou=12, lum=.8)
        S.perso(E, '3_7', 1000 - 6 * k, 760, 52, vers=-1)
        S.cone(2300 - 420 * k, 300, 900 - 420 * k, 360, 20, 170, VERT, .85)
        S.zfin = 1 + .03 * k


@M.plan(1.5, sons=[(3, 'gros', 1.), (3, 'aie', .7), (0, 'souffle', .8)])
def d5_fauche(S):
    """Balayage au ras du sol : premier principe, lui enlever ses appuis."""
    t = S.t
    S.cam.r = 4
    if t < 3:
        decor(S)
        S.perso(E, '1_12', 1240, 620, 17, vers=-1)
        elan(S, t, 3, TN, 'balayage1', -100, 760, 730, 17, 1, VERT, k=1.25)
        return
    frappe(S, t - 3, TN, 'balayage2', EN, 'balaye1', 760, 730, 17, 1, True, 'vert', roul=0, tenu=10, r=430, etin=(190, 255, 170), dy=-2., ejec=2.5, da=.6)


@M.plan(1, sons=[(2, 'gros', 1.1), (3, 'mal', .6)])
def d6_pied_ventre(S):
    t = S.t
    if t < 2:
        S.cam.r = -6
        decor(S)
        S.perso(EN, 'balaye1', 1180, 540, 18, vers=-1)
        return elan(S, t, 2, T, '10_5', -100, 600, 640, 18, 1, VERT)
    frappe(S, t - 2, T, '10_7', EN, 'ventre1', 600, 640, 18, 1, True, 'vert', prof=8, dy=-1, roul=-6, tenu=9, etin=(190, 255, 170), ejec=9)


@M.plan(1, sons=[(0, 'dash', 1.), (10, 'dash', .8)])
def d7_le_double(S):
    """Erzo vole ; Tango court plus vite que lui et le dépasse."""
    t = S.t
    S.cam.r = -4
    courseN(S, 120, hor=660)
    S.fond('buisson_flou2', 260 * t, 700, 1., p=1.4, al=.9)
    x = 1120 + 10 * math.sin(t * .5)
    S.cone(x - 1200, 480, x, 520, 10, 120, ORANGE, .55)
    S.perso(EN, 'projete1' if t % 8 < 4 else 'projete2', x, 520, 9.5, vers=-1)
    xt = kf(t, (0, -200), (S.n, 1760, 's'))
    for j in (3, 2, 1):
        S.perso(T, COURSE_T[(t // 2 - j) % 6], xt - 110 * j, 760, 9.5, vers=1, al=.5 - .12 * j, teinte=(VERT, .6))
    S.cone(xt - 1100, 770, xt, 760, 20, 170, VERT, .85)
    S.perso(T, boucle(COURSE_T, t, 2), xt, 760, 9.5, vers=1)


@M.plan(1, sons=[(0, 'souffle', .8), (4, 'mega', .8), (4, 'aie', .7)])
def d8_talon(S):
    """Talon marteau : la jambe monte, puis tombe sur son crâne."""
    t = S.t
    if t < 4:
        S.cam.r = 5
        S.cam.z = 1.05 + .03 * t
        decor(S)
        S.perso(EN, 'projete2', 1330 - 30 * t, 640, 18, vers=-1)
        S.perso(TN, 'talon1', 720 + 14 * t, 470, 18, vers=1, etire=(90, 1.1))
        return
    frappe(S, t - 4, TN, 'talon2', EN, 'nuque1', 740, 470, 18, 1, True, 'vert', roul=6, tenu=8, r=480, etin=(190, 255, 170), A_=36, dy=5., dv=.6, da=.4, ejec=0., R=210)


@M.plan(2, sons=[(0, 'coup', 1.), (8, 'gros', .8), (16, 'coup', 1.), (24, 'gros', 1.), (8, 'aie', .5)])
def d9_quatre_coups(S):
    """Quatre coups, quatre angles : poing, coude, uppercut, revers. Un quart de seconde chacun."""
    t = S.t
    n, k = min(3, t // 8), t % 8 if t < 32 else 7
    A, V, xa, ya, e, r, roul = (('tangoc:7_2', 'erzon:joue1', 560, 610, 17, 380, -7), ('tangon:coude1', 'erzon:ventre1', 640, 640, 20, 430, 6),
                                ('tangon:uppercut2', 'erzon:tete_arriere1', 700, 690, 18, 420, -3), ('tangoc:8_6', 'erzon:joue2', 620, 560, 21, 500, 8))[n]
    S.cam.r = roul
    frappe(S, k, T, A, E, V, xa, ya, e, 1, True, 'vert', roul=0, tenu=3, r=r, var=n, A_=26, dv=4, yv=600 if n == 3 else None, etin=(200, 255, 170), ejec=3.)


@M.plan(2, sons=[(4, 'souffle', 1.), (14, 'souffle', 1.), (24, 'souffle', 1.1), (0, 'effort', .6), (20, 'effort', .6)])
def d10_il_esquive(S):
    """Erzo répond : trois poings. Tango les évite sans même lever les mains."""
    t = S.t
    n, k = min(2, t // 11), t - 11 * min(2, t // 11)
    S.cam.r = (3, -4, 3)[n]
    pres(S, 70, -1)
    nuit(S)
    ie = ('1_14', '9_18', '10_3')[n]
    ct, it = ((TN, 'esquive1'), (TN, 'esquive2'), (TN, 'esquive1'))[n]
    xe = kf(k, (0, 1660), (3, 1330, 'out'), (10, 1290))
    ye = pieds(E, ie, 960, 16)
    dx = kf(k, (0, 0), (4, -130, 'out'), (10, -150)) + (110 if n != 1 else 60)     # le poing passe à un cheveu
    yt = pieds(ct, it, 960, 16)
    for j in (3, 2, 1):
        S.perso(ct, it, 620 + dx + 46 * j, yt, 16, vers=1, al=.14 * (4 - j), teinte=(VERT, .6))
    S.perso(ct, it, 620 + dx, yt, 16, vers=1)
    S.perso(E, ie, xe, ye, 16, vers=-1, etire=(0, kf(k, (0, 1.35), (4, 1.))))
    px, py = pointe(E, ie, 'avant', -1)
    if k < 6:
        S.cone(xe + 500, ye + py * 16, xe + px * 16 - 200, ye + py * 16, 10, 110, BLANC, .55 * (1 - k / 6), 0)


@M.plan(1.5, sons=[(2, 'claque', 1.2), (2, 'bloc', 1.), (8, 'dbz/sol/grondement_03', .5)])
def d11_main_ouverte(S):
    """Le quatrième, il l'arrête dans sa paume, l'autre main à la hanche."""
    t = S.t
    k = t - 2
    S.cam.r = -3
    S.cam.z = kf(k, (0, 1.18), (4, 1., 'out'), (24, 1.1, 'lin'))
    xe = 1330 - 60 * max(0, 2 - t)
    xv, yv, X, Y = contact(E, '1_14', 1330, 620, 17, -1, TN, 'attrape_poing1', 1)
    cadre(S, (TN, 'attrape_poing1', xv, yv, 17, 1), (E, '1_14', 1330, 620, 17, -1))
    decor(S)
    if 0 <= k < 14:
        S.onde(X, Y, 100 + 90 * k, .7 * (1 - k / 14))
    if k >= 0:
        S.eclat(X, Y, 250, k, 'vert', 1, 8)
    S.perso(TN, 'attrape_poing1', xv, yv, 17, vers=1)
    S.perso(E, '1_14' if t >= 2 else '1_13', xe + 3 * (t % 2), 620, 17, vers=-1)
    if k >= 0:
        impact_devant(S, k, X, Y, 170, A=24)


@M.plan(1.5, sons=[(5, 'mega', 1.), (5, 'mal', .8), (6, 'dbz/explosion/explosion_petite_03', .8)])
def d12_paume(S):
    """Une paume, à bout portant, dans le ventre : la décharge verte lui traverse le dos."""
    t = S.t
    if t < 5:
        S.cam.r = 4
        S.cam.z = 1.02 + .04 * t
        decor(S)
        S.perso(E, '1_15', 1330, 640, 19, vers=-1)
        S.perso(TN, 'paume1', 620, 650, 20, vers=1)
        S.lumiere(560, 700, 130 + 30 * t, VERT, .9, 'halo')
        S.eclairs(560, 700, 160, VERT, 4)
        return
    k = t - 5
    X, Y = frappe(S, k, TN, 'paume2', EN, 'ventre1', 560, 650, 20, 1, True, 'vert', prof=8, dv=4., roul=6, tenu=12, r=560, etin=(200, 255, 170), A_=44, R=260, ejec=11)
    if k < 12:
        S.onde(X, Y, 160 + 110 * k, .8 * (1 - k / 12), (200, 255, 200))
        S.cone(X, Y, X + 1500, Y - 60, 60, 330, VERT, .7 * (1 - k / 12), 0)


@M.plan(3, sons=[(8, 'crash', 1.1), (22, 'crash', 1.1), (35, 'crash', 1.25), (22, 'verre_gros', .8), (35, 'verre_gros', .9), (0, 'dash', .8), (40, 'gravats', .8)])
def d13_trois_murs(S):
    """Erzo traverse un mur, puis un deuxième, puis un troisième."""
    t = S.t
    v = 120
    S.cam.r = -3
    for h in (8, 22, 35):
        if t == h:
            return S.silhouettes([(EN, 'projete3', 960, 520, 10, -1, 0)], x=960, larg=(330, 520), sol=820)
    S.cam.z = kf(t, (0, 1.12), (S.n, 1.))
    courseN(S, v, hor=670)
    x, y = 960 + 40 * math.sin(t * .3), 520
    for i, h in enumerate((8, 22, 35)):
        k = t - h
        xm = x + 60 - k * v * .9
        if -20 < k < 24:
            for s in (0, 1):                                          # pan de mur : percé après le passage
                S.objet('mur', xm, 1130 if s else 230, .5, 'b' if s else 'b', teinte=((16, 40, 50), .35, .62), sx=.32, sy=.62 if s else .5) if k > 0 else None
            if k <= 0:
                S.objet('mur', xm, 1130, .5, teinte=((16, 40, 50), .35, .62), sx=.32, sy=1.2)
        if k > 0:
            S.debris(xm + 40, y, k, 30, 46, var=h, dirn=-10, ouv=60, taille=(14, 62), coul=((168, 92, 74), (120, 62, 52), (214, 190, 172)))
            for j in range(3):
                S.fumee(xm + 90 * j, y - 110 + 110 * j, 230, k + j, 26, var=h + j, n=12, dirn=0)
            S.secoue(k, 44, 11)
    S.cone(x - 1500, y, x, y, 20, 210, VERT, .8)
    S.perso(EN, 'projete1' if t % 6 < 3 else 'projete2', x, y, 10, vers=-1, etire=(0, 1.1))


@M.plan(1.5, sons=[(0, 'gravats', .9), (4, 'pierre', 1.), (0, 'dbz/sol/fracas_01', .6), (24, 'effort', .9)])
def d14_griffe_le_sol(S):
    """Il plante ses doigts dans le sol pour s'arrêter : cinq sillons."""
    t = S.t
    v = kf(t, (0, 110), (S.n - 6, 0, 'out'))
    d = kf(t, (0, 0), (S.n - 6, 1500, 'out'))
    S.cam.r = 6
    S.cam.z = 1.08
    S.fond('ciel', 300, -500, p=.15)
    S.fond('ville', d * .1, base=560, p=.3)
    S.fond('arbres', d * .4, base=580, p=.5, ech=.7)
    S.sol(540, d, 0, haut=760, lum=.8)
    nuit(S)
    x, y = 1180, 870
    for j in range(5):
        a, b = S.ecran(x - 210 - d, y + 6 + 13 * j), S.ecran(x - 190, y - 10 + 13 * j)
        cv2.line(S.im, tuple(map(int, a)), tuple(map(int, b)), bgr((18, 14, 22)), max(2, int(9 * S.R)), cv2.LINE_AA)
    for j in range(6):
        S.fumee(x - 230 - 120 * j, y - 10, 110 + 12 * j, (t + j * 4) % 26, 26, var=j + t // 26, n=8)
    S.debris(x - 200, y, t % 13, 9, 26, var=t // 13, dirn=-60, ouv=40)
    S.perso(E, '5_17' if t < S.n - 8 else '1_19', x, y + 40, 14, vers=-1, anc='p')
    if t < S.n - 8:
        S.secoue(1 + t % 2, 7, 4)


@M.plan(2, sons=[(0, 'dash', .8), (6, 'souffle', 1.2), (10, 'mega', 1.2), (10, 'mal', .9), (11, 'dbz/explosion/explosion_petite_04', .7)])
def d15_faux_noire(S):
    """Le grand coup de pied retourné : il pivote de dos, la botte fauche tout à hauteur de tête."""
    t = S.t
    h = 10
    if t < h:
        S.cam.r = kf(t, (0, 0), (h, 7))
        S.cam.z = kf(t, (0, 1.), (h, 1.12))
        decor(S, d=4 * t)
        x = kf(t, (0, -300), (h - 3, 560, 'in2'), (h, 640))
        S.cone(x - 1500, 420, x, 560, 20, 260, VERT, .7) if t < h - 2 else None
        S.perso(E, '1_19', 1390, 700, 17, vers=-1)
        S.perso(TN, 'tournant1', x, 600, 19, vers=1)
        return
    k = t - h
    frappe(S, k, TN, 'tournant2', EN, 'joue1', 660, 640, 20, 1, True, 'vert', roul=-8, tenu=14, r=600, etin=(200, 255, 170), A_=46, R=270, ejec=10, z=((0, 1.25), (4, 1., 'out'), (30, 1.08)))


@M.plan(3, sons=[(0, 'corps', 1.), (0, 'gravats', .5), (6, 'voix/combat_hommes/effort_tension_homme_01', .7), (10, 'ambiance/vent/vent_parc_01', .5)])
def d16_a_genoux(S):
    """Le silence retombe. Erzo à genoux ; Tango marche."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.14, 'lin'))
    S.cam.r = 2
    cour(S, 500, ox=-t * 1.)
    nuit(S)
    S.fumee(1430, 880, 170, t, 30, n=12, var=2)
    S.perso(EN, 'a_genoux1' if t < 30 else 'a_genoux2', 1430, 890 + (2 if t % 20 < 10 else 0), 10, vers=-1, anc='p', ombre=892)
    S.perso(TG, boucle(ids('tango', '4_0', '4_7'), t, 5), 330 + 5.5 * t, 890, 10, vers=1, anc='p', ombre=892, lueur=(VERT, 12, .5))
    S.fond('feuilles_flou', 300 - t * 7, -470, 1., p=1.3)


@M.plan(5, sons=[(0, 'voix/film2/chronox_v2_7', 1.1), (42, 'dbz/sol/grondement_02', .8), (50, 'cailloux', .8)])
def d17_les_pieds(S):
    """« T'as besoin d'avoir les pieds au sol, hein ? » : il le soulève par le cou, d'une seule main."""
    t = S.t
    if t < 42:
        S.cam.z = kf(t, (0, 1.), (42, 1.16, 'lin'))
        S.cam.r = kf(t, (0, -2), (42, 2))
        decor(S, d=1.2 * t, flou=5, lum=.95)
        up = kf(t, (0, 70), (12, 0, 'out'))
        X, Y = colle(S, TN, 'saisit1', 690, 470 + up, 15, 1, EN, 'souleve1' if t % 14 < 8 else 'souleve2', prof=2, tr=2 * (t % 2))
        S.lumiere(X, Y, 200, VERT, .35 + .1 * (t % 2), 'halo')
        S.titre('Tango: T\'as besoin d\'avoir les pieds au sol, hein ?', TANGO_C)
        return
    k = t - 42
    S.cam.r = 4
    # ras du sol : ses chaussures quittent le sol, les cailloux montent avec lui
    S.fond('ciel', 500, -420, p=.15)
    S.fond('arbres', 500, base=760, ech=1.2, flou=17, p=.4)
    S.sol(700, 200, k * 2, haut=560, lum=.8)
    nuit(S)
    up = kf(k, (0, 20), (S.n - 42, 250, 'in2'))
    S.lumiere(960, 900, 700, VERT, .4 + .1 * (t % 2), 'halo', sy=.4)
    S.ombre(960, 940, 360 - up * .6, .5)
    S.perso(EN, 'souleve1' if k % 12 < 6 else 'souleve2', 980, 960 - up, 32, vers=-1, anc='p')
    rg = alea('caillou')
    for j in range(16):
        X, d = rg.uniform(80, 1840), rg.uniform(0, 9)
        S.bloc(X, 960 - max(0., k - d) ** 1.55 * rg.uniform(4, 9), rg.uniform(10, 40), j + k * .1, j, lum=.62)
    S.secoue(1 + k % 2, 8, 6)
    S.titre('Tango: T\'as besoin d\'avoir les pieds au sol, hein ?', TANGO_C)
