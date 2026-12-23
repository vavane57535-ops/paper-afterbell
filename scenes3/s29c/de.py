"""Actes D (Tango se révèle et domine) et E (raclée aérienne, puis le mur) — temps 78 à 144."""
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
    S.fond_stries((4, 26, 22), (30, 150, 70), 24)
    S.rayons(1000, 900, 16, (120, 255, 140), .3, r0=200, pas=5)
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
        S.fond_stries((70, 8, 14), (190, 40, 30), 60)
        S.perso(E, '16_7', 900 - 5 * k, 640, 48, vers=-1) if False else S.perso(E, '3_7', 1000 - 6 * k, 760, 52, vers=-1)
        S.cone(2300 - 420 * k, 300, 900 - 420 * k, 360, 30, 260, VERT, .85)
        S.zfin = 1 + .03 * k


@M.plan(1.5, sons=[(3, 'gros', 1.), (3, 'aie', .7), (0, 'souffle', .8)])
def d5_fauche(S):
    """Balayage au ras du sol : premier principe, lui enlever ses appuis."""
    t = S.t
    if t < 3:
        S.cam.r = 5
        pres(S, 150)
        nuit(S)
        S.perso(E, '3_7', 1240, 560, 17, vers=-1)
        elan(S, t, 3, T, '7_6', -100, 830, 680, 17, 1, VERT, k=1.3)
        return
    k = t - 3
    S.cam.r = 5
    S.cam.z = kf(k, (0, 1.16), (4, 1., 'out'), (24, 1.05))
    vert(S, 1080, 800)
    X, Y = 1090, 850
    impact_fort(S, k, X, Y, 'vert', r=470, tenu=10, dirn=0)
    S.croissant(760, 850, 420, 150, -10, 120, (170, 255, 170), .8 * clamp(1 - k / 8), plat=.35) if k < 8 else None
    S.perso(E, '16_17' if k < 6 else '16_18', 1200 + 2 * k, 520 - 3 * k, 18, vers=-1, rot=16 + k * .8)
    S.perso(T, '7_6', 860 + k, 690, 18, vers=1)
    impact_devant(S, k, X, Y, 220, coul=(190, 255, 170))


@M.plan(1, sons=[(2, 'gros', 1.1), (3, 'mal', .6)])
def d6_pied_ventre(S):
    t = S.t
    if t < 2:
        return S.gris_etoile(1060, 520, var=31)
    frappe(S, t - 2, T, '10_7', E, '16_0', 600, 640, 18, 1, vert, 'vert', prof=8, yv=520, rv=2, dy=-1, roul=-6, tenu=9, etin=(190, 255, 170))


@M.plan(1, sons=[(0, 'dash', 1.), (10, 'dash', .8)])
def d7_le_double(S):
    """Erzo vole ; Tango court plus vite que lui et le dépasse."""
    t = S.t
    S.cam.r = -4
    courseN(S, 120, hor=660)
    S.fond('buisson_flou2', 260 * t, 700, 1., p=1.4, al=.9)
    x = 1120 + 10 * math.sin(t * .5)
    S.cone(x - 1200, 480, x, 520, 10, 120, ORANGE, .55)
    S.perso(E, '20_2' if t % 8 < 4 else '20_3', x, 520, 9.5, vers=-1, rot=4)
    xt = kf(t, (0, -200), (S.n, 1760, 's'))
    for j in (3, 2, 1):
        S.perso(T, COURSE_T[(t // 2 - j) % 6], xt - 110 * j, 760, 9.5, vers=1, al=.5 - .12 * j, teinte=(VERT, .6))
    S.cone(xt - 1100, 770, xt, 760, 20, 170, VERT, .85)
    S.perso(T, boucle(COURSE_T, t, 2), xt, 760, 9.5, vers=1)


@M.plan(1, sons=[(3, 'mega', .8), (3, 'aie', .7)])
def d8_talon(S):
    """Talon marteau."""
    t = S.t
    if t < 3:
        return S.noir_trace(900, -100, 1000, 560, var=33, etoile=t == 2, ep=280, coul=(210, 255, 210))
    k = t - 3
    S.cam.r = 8
    S.cam.z = kf(k, (0, 1.2), (4, 1., 'out'), (14, 1.06))
    vert(S, 1010, 600)
    X, Y = 1010, 590 + 2 * k
    impact_fort(S, k, X, Y, 'vert', r=520, tenu=8, dirn=90)
    S.perso(E, '16_0', X + 60, Y + 170, 18, vers=-1, rot=8, sy=.92)
    S.perso(T, '8_9' if k < 5 else '8_10', X - 260, Y - 90, 18, vers=1)
    impact_devant(S, k, X, Y, 240, coul=(190, 255, 170), A=36)


@M.plan(2, sons=[(0, 'coup', 1.), (8, 'gros', .8), (16, 'coup', 1.), (24, 'gros', 1.), (8, 'aie', .5)])
def d9_quatre_coups(S):
    """Quatre poings, quatre angles, une demi-seconde chacun… non : un quart."""
    t = S.t
    n, k = min(3, t // 8), t % 8 if t < 32 else 7
    i = POING_T[n]
    v = ('16_17', '15_22', '16_0', '16_1')[n]
    S.cam.r = (-7, 6, -3, 9)[n]
    sens = 1
    frappe(S, k, T, i, E, v, (560, 640, 520, 600)[n], (600, 660, 640, 560)[n], (17, 21, 18, 23)[n], sens, (vert, None, violet, None)[n] or (lambda S, X, Y: (S.fond_stries((4, 30, 22), (90, 240, 120), 200))),
           ('vert', 'vert', 'feu', 'vert')[n], prof=5, yv=(560, 700, 560, 640)[n], rv=(8, 10, 2, 14)[n], roul=0, tenu=3, r=(380, 440, 400, 520)[n], var=n,
           A_=26, dv=4, etin=(200, 255, 170))


@M.plan(2, sons=[(4, 'souffle', 1.), (14, 'souffle', 1.), (24, 'souffle', 1.1), (0, 'effort', .6), (20, 'effort', .6)])
def d10_il_esquive(S):
    """Erzo répond : trois poings. Tango les évite sans même lever les mains."""
    t = S.t
    n, k = min(2, t // 11), t - 11 * min(2, t // 11)
    S.cam.r = (3, -4, 3)[n]
    pres(S, 70, -1)
    nuit(S)
    ie = ('1_14', '9_18', '10_3')[n]
    it = ('10_1', '10_2', '5_10')[n]
    xe = kf(k, (0, 1660), (3, 1330, 'out'), (10, 1290))
    ye = pieds(E, ie, 960, 16)
    dx = kf(k, (0, 0), (4, -130, 'out'), (10, -150))
    yt = pieds(TG, it, 960, 16)
    for j in (3, 2, 1):
        S.perso(TG, it, 620 + dx + 46 * j, yt, 16, vers=1, al=.14 * (4 - j), teinte=(VERT, .6))
    S.perso(TG, it, 620 + dx, yt, 16, vers=1)
    S.perso(E, ie, xe, ye, 16, vers=-1, etire=(0, kf(k, (0, 1.35), (4, 1.))))
    px, py = pointe(E, ie, 'avant', -1)
    if k < 6:
        S.cone(xe + 500, ye + py * 16, xe + px * 16 - 200, ye + py * 16, 10, 110, BLANC, .55 * (1 - k / 6), 0)


@M.plan(1.5, sons=[(2, 'claque', 1.2), (2, 'bloc', 1.), (8, 'dbz/sol/grondement_03', .5)])
def d11_main_ouverte(S):
    """Le quatrième, il l'arrête dans sa paume."""
    t = S.t
    if t < 2:
        return S.gris_etoile(900, 520, var=40, sombre=True)
    k = t - 2
    S.cam.r = -3
    S.cam.z = kf(k, (0, 1.18), (4, 1., 'out'), (24, 1.1, 'lin'))
    violet(S, 900, 560)
    xv, yv, X, Y = contact(TG, '6_8', 560, 620, 19, 1, E, '1_14', -1, yv=600, prof=0)
    XE = X - pointe(E, '1_14', 'avant', -1)[0] * 19
    if k < 14:
        S.onde(X, 590, 100 + 90 * k, .7 * (1 - k / 14))
    S.eclat(X, 590, 260, k, 'violet', 1, 8)
    S.perso(TG, '6_8', 560, 620, 19, vers=1)
    S.perso(E, '1_14', XE + 3 * (t % 2), 620, 19, vers=-1)
    S.eclairs(X, 590, 300, VERT, 3)
    S.secoue(k, 24, 10)


@M.plan(1.5, sons=[(3, 'mega', 1.), (3, 'mal', .8), (4, 'dbz/explosion/explosion_petite_03', .8)])
def d12_paume(S):
    """Coup de pied montant dans le ventre, à bout portant."""
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 3:
        return S.noir_trace(-200, 620, 1120, 580, var=41, etoile=t == 2, ep=330, coul=(200, 255, 200))
    k = t - 3
    X, Y = frappe(S, k, T, '7_8', E, '16_0', 560, 650, 20, 1, vert, 'vert', prof=10, yv=560, rv=3, dv=4.5, roul=6, tenu=13, r=600, etin=(200, 255, 170), A_=44, R=280)
    if k < 12:
        S.onde(X, Y, 160 + 110 * k, .8 * (1 - k / 12), (200, 255, 200))


@M.plan(3, sons=[(8, 'crash', 1.1), (22, 'crash', 1.1), (35, 'crash', 1.25), (22, 'verre_gros', .8), (35, 'verre_gros', .9), (0, 'dash', .8), (40, 'gravats', .8)])
def d13_trois_murs(S):
    """Erzo traverse un mur, puis un deuxième, puis un troisième."""
    t = S.t
    v = 120
    S.cam.r = -3
    for h in (8, 22, 35):
        if t == h:
            return S.silhouettes([(E, '20_2', 960, 520, 10, -1, 0)], x=960, larg=(330, 520), sol=820)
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
    S.perso(E, '20_2' if t % 6 < 3 else '20_3', x, y, 10, vers=-1, etire=(0, 1.15))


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
    """Le grand coup de pied en faux : un croissant noir coupe l'écran en deux."""
    t = S.t
    h = 10
    if t < h - 3:
        S.cam.r = kf(t, (0, 0), (h, 9))
        S.fond_stries((4, 24, 20), (50, 190, 80), 260)
        x = kf(t, (0, -300), (h - 3, 660, 'in2'))
        S.cone(x - 1500, 300, x, 480, 20, 330, VERT, .9)
        S.perso(T, '11_0', x, 480, 19, vers=1, etire=(10, 1.2))
        S.perso(E, '1_19', 1420, 700, 17, vers=-1)
        return
    if t < h:
        q = t - h + 3
        return S.noir_trace(200, -100, 1150, 620, var=50 + q, etoile=q == 2, ep=(120, 260, 420)[q], coul=(230, 255, 230))
    k = t - h
    S.cam.r = -8
    S.cam.z = kf(k, (0, 1.25), (4, 1., 'out'), (30, 1.08))
    vert(S, 1090, 560, 1.15)
    X, Y = 1110, 560
    impact_fort(S, k, X, Y, 'vert', r=640, tenu=15)
    ej = 9 * max(0, k - 7) ** 1.5
    for j in (2, 1):
        if ej:
            S.perso(E, '16_18', X + 190 + 3 * k + ej * (1 - .2 * j), 560 - 1.2 * k - .4 * ej * (1 - .2 * j), 19, vers=-1, rot=13, al=.3 / j)
    S.perso(E, '16_17' if k < 7 else '16_18', X + 190 + 3 * k + ej + 6 * (-1) ** k * clamp(1 - k / 7), 560 - 1.2 * k - .4 * ej, 19, vers=-1, rot=13 + .03 * ej)
    S.perso(T, '11_1' if k < 9 else '11_2', 700 + k, 640, 20, vers=1)
    impact_devant(S, k, X, Y, 280, coul=(200, 255, 170), A=46)


@M.plan(3, sons=[(0, 'corps', 1.), (0, 'gravats', .5), (6, 'voix/combat_hommes/effort_tension_homme_01', .7), (10, 'ambiance/vent/vent_parc_01', .5)])
def d16_a_genoux(S):
    """Le silence retombe. Erzo à genoux ; Tango marche."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.14, 'lin'))
    S.cam.r = 2
    cour(S, 500, ox=-t * 1.)
    nuit(S)
    S.fumee(1430, 880, 170, t, 30, n=12, var=2)
    S.perso(E, '1_2' if t % 16 < 8 else '1_1', 1430, 890, 10, vers=-1, anc='p', ombre=892)
    S.perso(TG, boucle(ids('tango', '4_0', '4_7'), t, 5), 330 + 5.5 * t, 890, 10, vers=1, anc='p', ombre=892, lueur=(VERT, 12, .5))
    S.fond('feuilles_flou', 300 - t * 7, -470, 1., p=1.3)


@M.plan(5, sons=[(0, 'voix/film2/chronox_v2_7', 1.1), (42, 'dbz/sol/grondement_02', .8), (50, 'cailloux', .8)])
def d17_les_pieds(S):
    """« T'as besoin d'avoir les pieds au sol, hein ? » — et le sol lui échappe."""
    t = S.t
    if t < 40:
        S.cam.z = kf(t, (0, 1.), (40, 1.12, 'lin'))
        S.fond_stries((6, 24, 26), (26, 110, 70), 16)
        x = kf(t, (0, 760), (40, 800))
        S.lumiere(x, 560, 700, (40, 200, 80), .4, 'halo')
        S.perso(TG, '1_6' if t % 16 < 8 else '1_7', x, 640, 24, vers=1, lueur=(VERT, 16, .6))
        S.titre('Tango: T\'as besoin d\'avoir les pieds au sol, hein ?', TANGO_C)
        return
    k = t - 40
    S.cam.r = 4
    # ras du sol : ses chaussures, les cailloux qui montent, puis les pieds qui décollent
    S.fond('ciel', 500, -420, p=.15)
    S.fond('arbres', 500, base=760, ech=1.2, flou=17, p=.4)
    S.sol(700, 200, k * 2, haut=560, lum=.8)
    nuit(S)
    up = kf(k, (0, 0), (8, 0), (S.n - 40, 230, 'in2'))
    S.lumiere(960, 900, 700, VERT, .4 + .1 * (t % 2), 'halo', sy=.4)
    S.ombre(960, 940, 360 - up * .6, .5)
    S.perso(E, '18_4' if k > 9 else '1_2', 980, 960 - up, 36, vers=-1, anc='p')
    rg = alea('caillou')
    for j in range(16):
        X, d = rg.uniform(80, 1840), rg.uniform(0, 9)
        S.bloc(X, 960 - max(0., k - d) ** 1.55 * rg.uniform(4, 9), rg.uniform(10, 40), j + k * .1, j, lum=.62)
    S.secoue(1 + k % 2, 8, 6)
    S.titre('Tango: T\'as besoin d\'avoir les pieds au sol, hein ?', TANGO_C)


# =================================================================== E : 112-144, en l'air
@M.plan(2, sons=[(2, 'mega', 1.2), (2, 'mal', .8), (16, 'dash', 1.1)])
def e1_decolle(S):
    t = S.t
    if t == 0:
        return S.blanc()
    if t == 1:
        return S.noir_trace(900, 1300, 1000, 380, var=60, ep=320, coul=(210, 255, 210))
    k = t - 2
    if k < 14:
        S.cam.r = 7
        S.cam.z = kf(k, (0, 1.22), (4, 1., 'out'), (14, 1.05))
        vert(S, 1010, 420)
        X, Y = 1000, 520 - 2 * k
        impact_fort(S, k, X, Y, 'vert', r=580, tenu=8, dirn=-90)
        S.perso(E, '16_17' if k < 6 else '16_18', X + 120, Y - 170 - 3 * k, 18, vers=-1, rot=6)
        S.perso(T, '10_2' if k < 5 else '10_3', X - 210, Y + 230, 18, vers=1)
        impact_devant(S, k, X, Y, 250, coul=(200, 255, 170), A=40)
        return
    k -= 14
    cour(S, 760)
    nuit(S)
    y = kf(k, (0, 620), (9, -500, 'in2'))
    S.cone(1000, 960, 1000, y, 30, 240, VERT, .9)
    S.perso(E, '16_18', 1000, y, 8, vers=-1, etire=(90, 1.3))
    S.perso(T, '10_4', 860, 960, 8, vers=1, anc='p')
    S.anneau_sol(960, 950, 160 + 60 * k, .8 * clamp(1 - k / 14))
    S.fumee(960, 940, 170, k, 20, n=14, plat=.5)
    S.lignes(50, 90, 300, .6)


@M.plan(4, sons=[(0, 'dash', .8), (8, 'gros', 1.), (16, 'dash', .6), (20, 'gros', 1.), (32, 'gros', 1.1), (40, 'dash', .6), (44, 'gros', 1.1), (56, 'mega', 1.), (21, 'aie', .6), (45, 'aie', .6)])
def e2_billard_du_ciel(S):
    """Plan large : Erzo est la boule, Tango un trait vert qui le renvoie d'un nuage à l'autre."""
    t = S.t
    S.cam.r = kf(t, (0, -5), (S.n, 6))
    S.cam.z = kf(t, (0, 1.15), (S.n, 1.))
    cielN(S, (26, 0), ny=620)
    H = [(300, 1200), (520, 330), (1480, 700), (1050, 170), (420, 760), (1500, 260), (1900, 900)]
    T0 = (0, 8, 20, 32, 44, 56, 68)

    def pos(q):
        for i in range(6):
            if q < T0[i + 1]:
                u = _e(clamp((q - T0[i]) / (T0[i + 1] - T0[i])), 'out') if i else clamp((q - T0[i]) / 8)
                return H[i][0] + (H[i + 1][0] - H[i][0]) * u, H[i][1] + (H[i + 1][1] - H[i][1]) * u
        return H[6]
    n = max(i for i in range(7) if T0[i] <= t)
    for i in range(1, n + 1):                                 # les trajectoires restent dessinées
        S.cone(*H[i - 1], *H[i], 6, 26, VERT if i % 2 else (150, 255, 160), .55 * clamp(1 - (t - T0[i]) / 40), .3)
    k = t - T0[n]
    x, y = pos(t)
    S.arc_trainee([pos(t - j) for j in range(9, -1, -1)], 80, ORANGE, .7)
    if 1 <= n <= 5:
        X, Y = H[n]
        S.eclat(X, Y, 230, k, 'vert', n, 11, tenu=2)
        if k < 11:
            S.onde(X, Y, 60 + 60 * k, .7 * (1 - k / 11), (210, 255, 210))
        a = math.atan2(H[n + 1][1] - Y, H[n + 1][0] - X)
        if k < 6:
            S.perso(T, ('8_6', '10_7', '7_7', '8_9', '10_7')[n - 1], X - math.cos(a) * 130, Y - math.sin(a) * 60 - 20, 6.5, vers=1 if math.cos(a) > 0 else -1)
        S.secoue(k, 20, 7)
    if k >= 6 and n < 6:                                      # Tango file vers le point suivant en trait de lumière
        a, b = H[n], H[min(n + 1, 6)]
        u = clamp((k - 5) / 6)
        q = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - 260 * math.sin(u * math.pi))
        S.cone(*a, *q, 10, 60, VERT, .95)
        S.perso(T, BOULE_T[t % 4], *q, 4.5, vers=1, lueur=(VERT, 20, .8))
    S.perso(E, ('16_18', '15_21', '16_17', '20_2', '16_0')[n % 5], x, y, 6.5, vers=-1 if n % 2 else 1, rot=8 * math.sin(t * .6))


@M.plan(1, sons=[(2, 'gros', 1.2), (2, 'aie', .6)])
def e3_pres1(S):
    t = S.t
    if t < 2:
        return S.noir_etoile(1020, 460, 520, var=70, coul=(210, 255, 210))
    S.cam.r = -10
    frappe(S, t - 2, T, '8_6', E, '16_17', 560, 600, 20, 1, lambda S, X, Y: (cielN(S, (120, 0)), S.lignes(30, 0, 300, .7)), 'vert', prof=5, yv=640, rv=14, roul=0, tenu=8, r=480,
           etin=(200, 255, 170))


@M.plan(1, sons=[(2, 'gros', 1.2)])
def e4_pres2(S):
    t = S.t
    if t < 2:
        return S.gris_etoile(860, 620, var=71)
    S.cam.r = 9
    frappe(S, t - 2, T, '7_7', E, '16_0', 1360, 700, 20, -1, violet, 'vert', prof=8, yv=560, rv=4, roul=0, tenu=8, r=500, dy=-3, etin=(200, 255, 170))


@M.plan(2, sons=[(4, 'souffle', 1.1), (4, 'effort', .8), (16, 'souffle', 1.1), (28, 'pop', .8), (30, 'dbz/divers/tonal_court_03', .4)])
def e5_dans_le_vide(S):
    """Erzo frappe, mais rien sous les pieds : son propre coup le fait tourner. Tango recule d'un pas dans l'air."""
    t = S.t
    S.cam.r = kf(t, (0, 4), (S.n, -4))
    S.cam.z = 1.05
    cielN(S, (10, 0), ny=700)
    k = t % 20 if t < 40 else 19
    n = min(1, t // 20)
    i = ('9_18', '1_14')[n] if k < 9 else (f'17_{min(13, 6 + (k - 8) * 7 // 10)}', '15_16')[n]     # emporté par son propre poing : un tour sur lui-même
    r = kf(k, (0, 0), (8, 0), (19, -24, 'out')) if n else 0
    x = 1240 - 20 * n
    S.perso(E, i, x + kf(k, (0, 0), (4, -90, 'out'), (19, 40)), 580 + 30 * n, 15, vers=-1, rot=r, etire=(0, kf(k, (0, 1.3), (5, 1.))))
    if k < 7:
        S.croissant(x - 60, 600, 300, 20, 190, 90, BLANC, .6 * (1 - k / 7))
    xt = 600 - 110 * _e(clamp((k - 1) / 4), 'out') + 6 * math.sin(t * .3)
    for j in (2, 1):
        S.perso(TG, '5_11', xt + 50 * j, 560, 14, vers=1, al=.22, teinte=(VERT, .7)) if k < 8 else None
    S.perso(TG, '5_11' if t < 28 else '13_0', xt, 560 + 8 * math.sin(t * .25), 14, vers=1, lueur=(VERT, 14, .6))


@M.plan(2.5, sons=[(0, 'mega', .9), (6, 'crash', .9), (16, 'crash', .9), (26, 'crash', 1.), (36, 'crash', 1.), (0, 'dash', .8), (7, 'verre', .6), (27, 'verre', .7)])
def e6_sur_les_toits(S):
    """Tango le pousse, un pied dans le ventre, à travers les cheminées de la ville."""
    t = S.t
    v = 125
    S.cam.r = 4
    S.fond('ciel', 1200 + v * t * .03, -520, p=.12)
    S.fond('ville', v * t * .15, base=760, ech=1.2, p=.25)
    S.fond('toits', v * t * .55, base=1010, ech=.8, p=.6, flou=(40, 1))
    S.fond('toits', 900 + v * t, base=1260, ech=1.0, p=1., flou=(56, 1))
    nuit(S)
    S.lignes(34, 0, 300, .65, coul=(190, 255, 210))
    y = 560 + 10 * math.sin(t * .8)
    x = 900 + 60 * math.sin(t * .13)
    for i, h in enumerate((6, 16, 26, 36)):
        k = t - h
        if 0 <= k < 18:
            S.fumee(x + 330 - k * v * .7, 760, 220, k, 18, var=i, n=11, coul='creme', dirn=-150)
    S.cone(x - 1500, y - 70, x + 60, y, 30, 330, VERT, .85)
    S.perso(E, '16_0' if t % 10 < 5 else '15_24', x + 250, y + 30, 13, vers=-1, rot=10)
    S.perso(T, '10_7', x - 190, y, 13, vers=1, rot=6, lueur=(VERT, 18, .6))
    for i, h in enumerate((6, 16, 26, 36)):
        k = t - h
        if 0 <= k < 18:
            S.debris(x + 330 - k * v * .35, 640, k, 20, 40, var=i, dirn=-20, ouv=60, taille=(14, 48), coul=((176, 96, 74), (128, 66, 54), (90, 96, 116)))
            S.eclat(x + 330 - k * v * .5, 610, 330, k, 'sable', i, 8)
            S.secoue(k, 36, 8)


@M.plan(2, sons=[(0, 'dbz/tir/tir_boule_03', .8), (6, 'explosion1', .8), (10, 'dbz/tir/tir_boule_03', .7), (12, 'explosion1', .9), (18, 'explosion2', .9), (24, 'explosion2', 1.)])
def e7_boules_vertes(S):
    """Une volée d'orbes vertes : Erzo encaisse derrière ses avant-bras."""
    t = S.t
    S.cam.r = -5
    S.cam.z = kf(t, (0, 1.), (S.n, 1.1))
    cielN(S, (30, 0), ny=720)
    S.perso(TG, '6_7', 330, 420, 9, vers=1, lueur=(VERT, 16, .7))
    X, Y = 1480, 600
    S.perso(E, '8_19' if t % 4 < 2 else '8_22', X + 1.6 * t, Y + 4 * (t % 2), 13, vers=-1)
    for j in range(8):
        t0 = j * 3.2
        q = (t - t0) / 7
        if 0 <= q < 1:
            x, y = 430 + (X - 150 - 430) * q, 440 + (Y - 440) * q + 260 * math.sin(q * math.pi) * (1 if j % 2 else -1) * (.5 + .13 * j)
            q0 = max(0., q - .25)
            x0, y0 = 430 + (X - 150 - 430) * q0, 440 + (Y - 440) * q0 + 260 * math.sin(q0 * math.pi) * (1 if j % 2 else -1) * (.5 + .13 * j)
            S.cone(x0, y0, x, y, 10, 90, VERT, .9)
            S.lumiere(x, y, 130, (120, 255, 130), 1., 'halo')
            S.lumiere(x, y, 60, BLANC, 1., 'boule')
        k = t - t0 - 7
        if 0 <= k < 14:
            rg = alea('orb', j)
            a, b = X - 120 + rg.uniform(-70, 70), Y + rg.uniform(-140, 140)
            S.eclat(a, b, 260, k, 'vert', j, 9)
            S.fumee(a, b, 160, k, 16, var=j, n=9, coul='gris')
            S.secoue(k, 22, 6)


@M.plan(2, sons=[(0, 'mega', .9), (0, 'dash', .7), (12, 'pierre', 1.2), (12, 'grondement', .8), (13, 'gravats', .9), (28, 'effort', .9)])
def e8_agrippe(S):
    """Projeté contre la tour de l'horloge, il plante ses poings dans le mur et ralentit."""
    t = S.t
    h = 12
    if t < h:
        S.cam.r = -8
        S.fond_stries((6, 26, 26), (70, 220, 110), 240)
        u = t / h
        S.objet('mur', kf(t, (0, 3300), (h, 2030, 'in2')), 540, 1.1, 'c', teinte=((16, 40, 50), .3, .7))
        S.concentration(1250, 540, 60, 420, .7, (200, 255, 210))
        S.perso(E, '20_2', kf(t, (0, 500), (h, 1080, 'in2')), 520, 14, vers=-1, rot=8, etire=(0, 1.25), flou=(50, 0))
        return
    k = t - h
    # vue de profil : le mur à droite, il glisse vers le bas en creusant deux sillons
    v = kf(k, (0, 90), (22, 0, 'out'))
    d = kf(k, (0, 0), (22, 900, 'out'))
    S.cam.r = kf(k, (0, 6), (22, -2))
    S.cam.z = 1.04
    S.fond('ciel', 1400, -420 - d * .05, p=.15)
    S.fond('ville', 600, base=1230 - d * .1, p=.3, ech=1.1)
    nuit(S)
    S.fond('mur', 0, -1100 - (d % 900), 1., p=1.) if False else None
    im = plaque('mur', .7, 0, ((16, 40, 50), .25, .72), False)
    hh = im.shape[0]
    M0 = S.m()
    for j in range(-1, 3):
        A = M0 @ compo._T(1190, -(d % hh) + j * hh)
        cv2.warpAffine(im[..., :3], A[:2], (S.W, S.H), dst=S.im, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
    for j, dy in enumerate((-60, 60)):
        a, b = S.ecran(1200, 520 + dy), S.ecran(1200, 520 + dy - d)
        cv2.line(S.im, tuple(map(int, a)), tuple(map(int, b)), bgr((14, 12, 18)), max(3, int(26 * S.R)), cv2.LINE_AA)
    if v > 3:
        S.etincelles(1200, 470, k % 8, 18, 50, (255, 210, 110), k // 8, dirn=-90, ouv=45)
        S.fumee(1190, 420, 130, k % 20, 20, var=k // 20, n=9, dirn=-100)
        S.debris(1190, 480, k % 12, 9, 26, var=k // 12, dirn=-110, ouv=40)
        S.secoue(1 + k % 2, 10, 5)
    S.perso(E, '13_18' if k < 8 else '13_19', 1080, 560, 15, vers=1)


@M.plan(1, sons=[(4, 'pierre', 1.2), (10, 'pierre', 1.2), (4, 'mur', .5), (10, 'mur', .7)])
def e9_les_deux_pieds(S):
    """Très gros plan : une chaussure, puis l'autre, contre la brique. Un appui, enfin."""
    t = S.t
    S.cam.r = 8
    S.fond('mur', 300, -500, 1.5, p=1.)
    S.ton((.50, .58, .62))
    S.lumiere(760, 520, 900, (255, 140, 60), .35, 'halo')
    for h, y, v in ((4, 250, 1), (10, 640, 2)):
        if t >= h:
            S.fissures(1080, y + 110, 560, v, 10, 13, g=clamp((t - h) / 3))
    S.perso(E, '19_18' if t < 10 else '13_21', kf(t, (0, 520), (4, 640, 'in2'), (16, 650)), 330, 46, vers=1, rot=-8)
    for h, y in ((4, 330), (10, 700)):
        k = t - h
        if 0 <= k < 12:
            S.fumee(1090, y, 210, k, 14, var=h, n=10, dirn=180)
            S.debris(1080, y, k, 9, 24, var=h, dirn=180, ouv=70)
            S.secoue(k, 26, 7)


@M.plan(1.5, sons=[(0, 'dash', 1.), (0, 'dbz/charge/charge_montee_05', .7)])
def e10_tango_plonge(S):
    """Tango revient finir le travail, en boule verte."""
    t = S.t
    S.cam.r = kf(t, (0, -4), (S.n, -9))
    cielN(S, (90, 0), ny=700)
    S.lignes(40, 0, 300, .7, coul=(190, 255, 210))
    x = kf(t, (0, -150), (8, 620, 'out'), (S.n, 900, 'in2'))
    e = kf(t, (0, 9), (S.n, 17, 'in2'))
    S.cone(x - 1500, 460, x, 540, 40, 30 * e, VERT, .9)
    S.perso(T, BOULE_T[t % 4] if t > 9 else '4_0', x, 540, e, vers=1, lueur=(VERT, 28, .9))
    S.eclairs(x, 540, 28 * e, VERT, 4)


@M.plan(1.5, sons=[(0, 'elec', .5), (8, 'dbz/divers/tonal_court_01', .5)])
def e11_regards(S):
    """Écran coupé en deux : les deux regards."""
    def g(s):
        s.fond_stries((4, 30, 22), (40, 170, 80), 120)
        s.perso(TG, '0_8', 420 + 3 * s.t, 760, 42, vers=1)

    def d(s):
        s.fond_stries((80, 8, 14), (255, 90, 40), -120)
        s.perso(E, '1_12', 1560 - 3 * s.t, 780, 44, vers=-1)
        s.ting(1330 - 3 * s.t, 520, 60 + 26 * s.t, (255, 220, 150), .9)
    S.partage(g, d)
    S.zfin = 1 + .004 * S.t


@M.plan(1.5, sons=[(0, 'cri', 1.2), (5, 'explose', 1.), (5, 'dash', 1.1)])
def e12_se_propulse(S):
    """Il pousse. Le mur entier explose derrière lui."""
    t = S.t
    h = 5
    S.cam.r = 3
    if t == h:
        return S.silhouettes([(E, '7_18', 960, 560, 14, -1, 0)], x=960, larg=(500, 700), sol=700)
    S.cam.z = kf(t, (0, 1.2), (h, 1.3), (h + 6, 1., 'out'), (S.n, 1.04))
    S.fond('ciel', 1400, -500, p=.15)
    nuit(S)
    S.objet('mur', 1720, 540, 1.05, 'c', teinte=((16, 40, 50), .25, .75))
    if t < h:
        S.fissures(1240, 540, 700, 6, 14, 12, g=t / h)
        S.perso(E, '13_26', 1090, 560, 16 , vers=1, sx=1 - .05 * t)
        S.lumiere(1190, 560, 300 + 60 * t, (255, 150, 60), .9, 'halo')
        return
    k = t - h - 1
    trou(S, 1400, 540, kf(k, (0, 240), (5, 430, 'out')), 11, 1., (20, 24, 34))
    S.eclat(1330, 540, 700, k, 'feu', 5, 14, tenu=5)
    S.debris(1380, 540, k, 40, 52, dirn=-20, ouv=100, taille=(18, 80), coul=((168, 92, 74), (120, 62, 52), (214, 190, 172)))
    for j in range(5):
        S.fumee(1400 + 60 * j, 230 + 160 * j, 270, k + j, 30, var=j, n=13, dirn=0)
    x = kf(k, (0, 900), (7, -500, 'in2'))
    S.cone(1330, 540, x, 540, 330, 200, ORANGE, .95 * clamp(1.4 - k / 14))
    S.perso(E, '7_18', x, 540, 15, vers=-1, etire=(0, 1.5), flou=(80, 0))
    S.onde(1300, 540, 160 + 120 * k, .8 * clamp(1 - k / 12))
    S.secoue(k, 60, 16)


@M.plan(2.5, sons=[(3, 'mega', 1.3), (3, 'explosion2', .8), (4, 'mal', .9)])
def e13_plein_ventre(S):
    """Les deux poings dans le ventre de Tango. Le plus gros coup du film jusque-là."""
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 3:
        return S.noir_trace(2200, 560, 860, 540, var=80, etoile=t == 2, ep=380, coul=(255, 230, 200))
    k = t - 3
    if k == 9:
        return S.negatif((255, 90, 40)) or None
    S.cam.r = -5
    X, Y = frappe(S, k, E, '7_18', T, '7_14', 1390, 640, 21, -1, rouge, 'feu', prof=9, yv=560, rv=-4, dv=3, roul=-3, tenu=20, r=680, A_=60, R=320,
                  z=((0, 1.3), (4, 1., 'out'), (38, 1.14, 'lin')))
    S.cone(2600, Y, X + 260, Y, 60, 420, ORANGE, .55 * clamp(1 - k / 24)) if k < 24 else None
    for j in range(3):
        q = k - 5 * j
        if 0 <= q < 13:
            S.onde(X, Y, 120 + 105 * q, .6 * (1 - q / 13), (255, 220, 190))


@M.plan(2.5, sons=[(0, 'dash', 1.2), (0, 'flamme', 1.), (4, 'voix/film2/erzo_v2_3', 1.3)])
def e14_comete(S):
    """La comète rouge pousse Tango à travers le ciel."""
    t = S.t
    S.cam.r = 5
    S.cam.z = kf(t, (0, 1.2), (8, 1., 'out'), (S.n, 1.1))
    cielN(S, (-130, 0), ny=640)
    S.lignes(44, 180, 320, .75, coul=(255, 220, 190))
    x, y = 830 + 12 * math.sin(t * .5), 540 + 10 * math.sin(t * .7)
    S.cone(x + 1900, y - 60, x + 200, y, 60, 460, ORANGE, .9)
    S.aura(x + 250, y, 330, 260, 'feu', .85, q=9, vent=1.6)
    S.perso(T, '7_14' if t % 6 < 3 else '7_15', x - 170, y - 40, 15, vers=1, rot=-6)
    S.perso(E, '7_18', x + 230, y + 30, 15, vers=-1)
    S.lumiere(x, y, 300 + 30 * (t % 2), (255, 200, 120), .8, 'halo')
    S.titre('Erzo: ÇA, ÇA MARCHE AUSSI !', ERZO_C)


@M.plan(2, sons=[(2, 'crash', .9), (12, 'crash', .9), (22, 'crash', 1.), (30, 'metal_gros', .7)])
def e15_traverse_la_ville(S):
    """Plan très large : la comète traverse la ville et fonce vers l'horloge."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.35, 'in2'))
    S.cam.x = kf(t, (0, 960), (S.n, 760))
    S.fond('ciel', 700, -560, p=.12)
    S.fond('ville', 300, base=860, ech=1.3, p=.3)
    S.objet('horloge', 420, 470, .42, 'c', p=.8)
    S.fond('toits', 200, base=1120, ech=.8, p=.8)
    nuit(S)
    x = kf(t, (0, 2100), (S.n, 560, 's'))
    y = 560 + 60 * math.sin(t * .16)
    S.cone(2500, 700, x, y, 10, 90, ORANGE, .95)
    S.lumiere(x, y, 190, (255, 170, 70), 1., 'halo')
    S.lumiere(x, y, 60, BLANC, 1., 'boule')
    for i, h in enumerate((2, 12, 22)):
        k = t - h
        X = 2000 - 480 * i
        if 0 <= k < 24:
            S.fumee(X, 760, 170, k, 24, var=i, n=12)
            S.debris(X, 740, k, 14, 26, var=i, taille=(8, 26), coul=((176, 96, 74), (128, 66, 54), (90, 96, 116)))
            S.eclat(X, 730, 190, k, 'feu', i, 9)


@M.plan(3, sons=[(0, 'dash', 1.), (24, 'mega', 1.3), (24, 'metal_gros', 1.4), (24, 'verre_gros', 1.), (36, 'dbz/divers/craquement_01', 1.)])
def e16_l_horloge(S):
    """Le cadran grossit, l'aiguille tombe sur l'heure — et Tango s'encastre dedans."""
    t = S.t
    h = 24
    if t < h:
        S.cam.r = kf(t, (0, -12), (h, 6))
        S.aplat((10, 30, 40), (30, 90, 80))
        s = kf(t, (0, .35), (h, 1.5, 'in2'))
        S.objet('horloge', 960, 540, s, 'c', teinte=((16, 60, 60), .18, .9))
        S.objet('aiguille_h', 960, 540, s, 'c', rot=60)
        S.objet('aiguille_m', 960, 540, s, 'c', rot=300 + 60 * t / h)
        S.concentration(960, 540, 80, 480, .8)
        e = kf(t, (0, 34), (h, 9, 'out'))
        S.perso(E, '7_18', 960 + e * 14, 540 + 3 * e, e, vers=-1)
        S.perso(T, '7_14', 960 - e * 6, 540, e, vers=1)
        return
    if t == h:
        return S.blanc()
    if t == h + 1:
        return S.noir_etoile(960, 540, 760)
    k = t - h - 2
    S.cam.z = kf(k, (0, 1.25), (5, 1., 'out'), (24, 1.08))
    S.cam.r = -3
    S.aplat((60, 24, 20), (150, 60, 30))
    S.objet('horloge', 960, 540, 1.1, 'c')
    S.fissures(960, 540, 900, 12, 16, 14, g=clamp(.4 + k / 12))
    S.objet('aiguille_h', 960, 540, 1.1, 'c', rot=60 + 9 * math.sin(k * 2.2) * math.exp(-k / 6))
    S.objet('aiguille_m', 960, 540, 1.1, 'c', rot=359 + 14 * math.sin(k * 2.7) * math.exp(-k / 7))
    trou(S, 930, 560, 230, 14, 1.)
    S.perso(T, '7_17', 900, 570, 13, vers=1, rot=-6)
    S.perso(E, '1_14', 1290, 560, 13, vers=-1)
    if k > 9:
        S.lumiere(960, 560, 200 + 70 * (k - 9), (255, 200, 90), clamp((k - 9) / 12), 'halo')
    S.debris(960, 540, k, 22, 34, coul=((240, 236, 220), (200, 150, 60), (90, 80, 90)))
    impact_devant(S, k, 960, 560, 330, A=56)
