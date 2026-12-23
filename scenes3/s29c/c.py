"""Acte C (refrain 1) : Erzo prend le dessus — temps 36 à 92."""
from .base import *
from .ab import BOULE_F, COURSE_E, COURSE_F


@M.plan(2, sons=[(0, 'mega', 1.), (0, 'crash', 1.1), (2, 'mal', .8), (12, 'cailloux', .7)])
def c1_dans_le_mur(S):
    t = S.t
    if t == 0:
        return S.blanc()
    if t == 1:
        return S.noir_trace(2000, 420, 900, 560, ep=300)
    if t == 2:
        return S.noir_etoile(900, 560, 560)
    k = t - 3
    S.cam.z = kf(k, (0, 1.35), (6, 1., 'out'), (30, 1.06, 'lin'))
    S.cam.r = -4
    mur_file(S, 0, ton=(.86, .80, .82))
    x, y = 860, 540
    trou(S, x, y, 270, 3, kf(k, (0, .6), (4, 1., 'out')))
    S.perso(F, '49_1' if k < 10 else '49_2', x, y + 20, 12, vers=1, rot=-5)
    S.onde(x, y, 160 + 95 * k, .8 * (1 - k / 13)) if k < 13 else None
    for j in range(4):
        S.fumee(x + (-380, 380, -260, 300)[j], y + (-160, 120, 260, -220)[j], 230, k + j, 28, 'creme', var=j, n=12)
    S.debris(x, y, k, 26, 34, sol=1120, taille=(12, 52), coul=((206, 184, 168), (160, 134, 124), (236, 220, 206)), dirn=-60, ouv=120)
    if k < 3:
        S.lumiere(x, y, 520, BLANC, 1 - k / 3, 'boule')
    S.secoue(k, 62, 18)


@M.plan(1, sons=[(0, 'flamme', .8), (0, 'souffle', 1.), (0, 'cri', .9)])
def c2_erzo_fonce(S):
    t = S.t
    S.cam.r = -5
    S.cam.z = kf(t, (0, 1.), (S.n, 1.22, 'in2'))
    decor(S, d=-130 * t, v=110)
    x = kf(t, (0, 1500), (5, 1080, 'out'), (S.n, 980))
    S.cone(x + 1500, 540, x, 570, 20, 250, ORANGE, .7)
    for j in (3, 2, 1):
        S.perso(E, COURSE_E[(t // 2 - j) % 6], x + 95 * j, 580, 17, vers=-1, al=.5 - .12 * j, teinte=(ORANGE, .6))
    S.perso(E, boucle(COURSE_E, t, 2), x, 580, 17, vers=-1)
    S.lumiere(x - 230, 640, 260 + 40 * (t % 2), (255, 170, 60), .8)


@M.plan(1, sons=[(6, 'souffle', 1.2)])
def c3_poing_geant(S):
    """Le poing vient droit sur nous."""
    t = S.t
    decor(S, z=kf(t, (0, 1.7), (S.n, 2.3, 'in')), flou=kf(t, (0, 2), (S.n, 14, 'in')), lum=.8)
    e = kf(t, (0, 13), (5, 17), (S.n, 74, 'in'))
    i = '24_7' if t > 4 else '24_10'
    S.cam.r = kf(t, (0, 4), (S.n, -8))
    S.perso(E, i, kf(t, (0, 900), (5, 960), (S.n, 1880, 'in')), kf(t, (0, 560), (S.n, 380, 'in')), e, vers=-1)


@M.plan(2, sons=[(2, 'mega', 1.), (2, 'crash', 1.2), (0, 'pop', .7), (14, 'gravats', .9), (18, 'verre_gros', .7)])
def c4_mur_explose(S):
    """Le faux Evan s'est baissé : le poing traverse le mur."""
    t = S.t
    if t < 2:
        return S.noir_etoile(620, 470, 620, inv=t == 1)
    k = t - 2
    S.cam.z = kf(k, (0, 1.22), (5, 1., 'out'), (30, 1.05))
    S.cam.r = 5
    mur_file(S, 0, ton=(.86, .80, .82))
    trou(S, 470, 430, kf(k, (0, 260), (5, 430, 'out')), 8, 1., (150, 200, 236))
    S.eclat(470, 430, 560, k, 'sable', 2, 15, tenu=5, dirn=180)
    S.debris(430, 430, k, 34, 46, dirn=190, ouv=70, taille=(18, 74), coul=((206, 184, 168), (160, 134, 124), (236, 220, 206)))
    for j in range(5):
        S.fumee(420 - 90 * j, 330 + 120 * (j % 3), 260, k + j * 1.5, 30, var=j, n=13, dirn=180)
    S.perso(E, '1_15', 960, 600, 16, vers=-1, rot=3)
    # lui file dessous
    x = kf(k, (0, 640), (12, 1100, 'in2'), (22, 2300, 'in2'))
    S.cone(x - 700, 930, x, 900, 10, 130, CYAN, .8)
    S.perso(F, '34_1' if k < 6 else COURSE_F[t % 4], x, 880, 11, vers=1, etire=(0, 1.15))
    S.secoue(k, 60, 16)


@M.plan(4, sons=[(0, 'dash', .8), (8, 'gros', .9), (24, 'bloc', 1.), (40, 'gros', 1.), (54, 'souffle', .8)])
def c5_course_au_mur(S):
    """Course-poursuite le long de la façade : trois chocs, en plein sprint."""
    t = S.t
    S.cam.r = kf(t, (0, 5), (S.n, -5))
    S.cam.z = 1.04 + .04 * math.sin(t * .1)
    mur_file(S, 118, ech=.62, y=-120)
    S.fond('sol_course', 118 * t, 830, 1., flou=(88, 1))
    # ils se rapprochent, se cognent, s'écartent
    H = (8, 24, 40)
    d = min([abs(t - h) if t >= h - 5 else 99 for h in H] + [99])
    ec = kf(t, (0, 430), (8, 150, 'in2'), (16, 400, 'out'), (24, 150, 'in2'), (32, 400, 'out'), (40, 150, 'in2'), (52, 560, 'out'), (S.n, 700))
    c = 1000 + 60 * math.sin(t * .12)
    n = sum(t >= h for h in H)
    kk = t - H[n - 1] if n else 99
    ia = ('29_0', '30_9', '32_1')[max(0, n - 1)] if kk < 7 else COURSE_F[t % 4]
    ie = ('1_14', '9_11', '10_3')[max(0, n - 1)] if kk < 7 else COURSE_E[t // 2 % 6]
    yb = 700 - (90 * math.sin(clamp((t - 16) / 16) * math.pi))
    xf, xe = c - ec, c + ec
    S.cone(xf - 900, yb + 10, xf, yb, 10, 150, CYAN, .7)
    S.cone(xe - 900 if kk >= 7 else xe + 700, yb + 10, xe, yb, 10, 150, ORANGE, .7)
    if kk < 12:
        S.eclat(c, yb - 20, 330, kk, ('feu', 'bleu', 'feu')[n - 1], n, 11, tenu=3)
        S.onde(c, yb, 100 + 80 * kk, .55 * (1 - kk / 12))
    vf = 1
    S.perso(F, ia, xf, yb, 10.5, vers=vf)
    S.perso(E, ie, xe, yb, 10.5, vers=-1 if kk < 7 else 1)
    if kk < 5:
        impact_devant(S, kk, c, yb - 10, 150, n, A=24)
    if d < 3 and t < H[-1] + 1:
        S.zfin = 1.05


@M.plan(1, sons=[(0, 'souffle', 1.), (6, 'dash', .7)])
def c6_toupie(S):
    """Le faux Evan se jette en toupie de coups de pied."""
    t = S.t
    S.cam.r = -4
    pres(S, 130)
    x = kf(t, (0, 260), (S.n, 860, 'in2'))
    S.cone(x - 900, 560, x, 560, 60, 360, CYAN, .7)
    S.perso(F, boucle(ids('evan2', '37_18', '37_25'), t, 2), x, 560, 17, vers=1)


@M.plan(1.5, sons=[(2, 'bloc', 1.3), (2, 'gros', .7), (10, 'garde', 1.), (8, 'voix/film2/erzo_v2_2', 1.)])
def c7_bloque_la_jambe(S):
    """L'avant-bras d'Erzo arrête tout net."""
    t = S.t
    if t < 2:
        S.cam.r = -5
        decor(S)
        S.perso(EN, 'bloque_pied1', 1330, 620, 19, vers=-1)
        return elan(S, t, 2, F, '37_20', 0, 560, 600, 19, 1, CYAN)
    k = t - 2
    frappe(S, k, F, '33_4', EN, 'bloque_pied1', 610, 610, 19, 1, True, 'bleu', prof=5, rv=0, dv=.7, da=.7, roul=-5, tenu=12, etin=(255, 240, 190), ejec=0.)
    S.titre('Erzo: Je t\'ai eu.', ERZO_C) if k > 5 else None


@M.plan(2.5, sons=[(0, 'claque', 1.), (2, 'souffle', .8), (12, 'souffle', 1.), (22, 'souffle', 1.2), (31, 'mega', 1.), (31, 'sol', 1.2)])
def c8_marteau(S):
    """Il garde la jambe, fait deux tours et l'écrase par terre."""
    t = S.t
    h = 31
    if t == h:
        return S.blanc()
    if t < h:
        S.cam.r = kf(t, (0, 0), (h, 14, 'in2'))
        S.cam.z = kf(t, (0, 1.2), (6, 1.02, 'out'), (h, 1.15, 'in2'))
        course(S, 0, hor=620, lignes=False)
        if t < 5:                                                   # d'abord : les deux mains sur la cheville
            xv, yv, X, Y = contact(F, '33_4', 560, 640, 13, 1, EN, 'attrape_jambe1', -1)
            fx, fy = repere(EN, 'attrape_jambe1', 'frappe', -1)
            S.perso(F, '33_4', 560, 640, 13, vers=1)
            S.perso(EN, 'attrape_jambe1', X - fx * 13, Y - fy * 13, 13, vers=-1)
            return
        a0 = kf(t, (0, 0.), (h - 7, 540 + 0., 'in2'), (h, 900., 'lin'))
        L = []
        for j in range(5, -1, -1):
            a = math.radians(a0 - j * (3 + t * .7))
            z = math.sin(a)
            haut = kf(t, (h - 7, 0), (h, 0))
            L.append((z, '53_2' if math.cos(a) < 0 else '53_3', 960 + 440 * math.cos(a), 620 + 120 * z - haut, 9.5 + 3.4 * z,
                      1 if math.cos(a) < 0 else -1, 1. if j == 0 else .5 - .08 * j))
        for dv in (0, 1):
            for z, im, x, y, e, v, al in L:
                if (z >= 0) == bool(dv):
                    S.perso(F, im, x, y, e, vers=v, al=al, teinte=(CYAN, .4) if al < 1 else None)
            if dv == 0:
                S.perso(E, f'17_{6 + int((a0 - 180) / 45 + .5) % 8}', 960, 700, 12, vers=-1, ombre=890)
        S.lumiere(960, 880, 620 + 20 * (t % 3), CREME, .45, 'anneau', sy=.24)
        for j in range(2):
            S.fumee(960 + (-420, 420)[j], 900, 130, (t + j * 9) % 27, 26, var=j + t // 27, n=8)
        return
    k = t - h - 1
    S.cam.z = kf(k, (0, 1.3), (6, 1.1, 'out'))
    S.cam.y = 600
    course(S, 0, hor=620, lignes=False)
    S.fissures(700, 900, 620, 2, 14, 12, plat=.3)
    S.fumee(700, 880, 420, k + 2, 22, n=26, plat=.6)
    S.eclat(700, 850, 520, k, 'feu', 4, 12, dirn=-90)
    S.perso(F, '49_3', 700, 800 - 14 * k, 11, vers=1, rot=-6)
    S.perso(EN, 'lance1' if k < 9 else 'crochet3', 1130, 890, 12, vers=-1, anc='p', ombre=892)
    S.debris(700, 880, k, 22, 44)
    S.secoue(k, 60, 14)


@M.plan(1, sons=[(3, 'gros', 1.2), (4, 'aie', .7)])
def c9_crochet_corps(S):
    t = S.t
    if t < 3:
        S.cam.r = 6
        decor(S)
        S.perso(F, '50_3', 700, 560, 18, vers=1)
        elan(S, t, 3, EN, 'crochet1', 1900, 1250, 640, 18, -1, ORANGE)
        return
    frappe(S, t - 3, EN, 'crochet2', F, '50_0', 1200, 640, 19, -1, True, 'feu', prof=8, yv=560, rv=-6, dy=-1.5, roul=6, tenu=8)


@M.plan(1, sons=[(3, 'gros', 1.2), (3, 'aie', .6)])
def c10_direct_visage(S):
    t = S.t
    if t < 3:
        S.cam.r = -6
        decor(S, d=-90 * t, v=90)
        elan(S, t + 1, 3, E, '1_6', 2000, 1180, 470, 26, -1, ORANGE, w=(40, 420))
        return
    frappe(S, t - 3, E, '1_15', F, '48_1', 1330, 640, 22, -1, True, 'feu', prof=5, yv=710, rv=13, roul=-7, tenu=8, r=520)


@M.plan(1.5, sons=[(2, 'gros', 1.1), (2, 'mal', .6), (14, 'dash', .7)])
def c11_pied_menton(S):
    """Coup de pied au menton : il décolle."""
    t = S.t
    if t < 2:
        S.cam.r = 4
        decor(S)
        S.perso(F, '48_2', 760, 600, 18, vers=1)
        return elan(S, t, 2, E, '9_9', 1700, 1260, 660, 18, -1, ORANGE)
    k = t - 2
    if k < 13:
        frappe(S, k, E, '9_11', F, '49_1', 1220, 660, 18, -1, True, 'feu', prof=5, yv=470, rv=4, dy=-4, roul=4, tenu=7)
        return
    k -= 13
    S.cam.r = 6
    pres(S, 90, -1)
    y = 470 - 60 * k
    S.cone(700, 1200, 640, y, 40, 230, CYAN, .8)
    S.perso(F, '49_2', 640, y, 13, vers=1, etire=(90, 1.25))
    S.perso(E, '9_12', 1220, 660, 13, vers=-1)


@M.plan(1.5, sons=[(0, 'pop', 1.), (6, 'pop', .8), (12, 'pop', .8), (18, 'dash', .6)])
def c12_disparait(S):
    """Il disparaît, réapparaît partout. Erzo ne bouge pas : il écoute."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.3, 'in2'))
    cour(S, 520, ecole=False)
    S.ton((.62, .68, .92))
    P = [(330, 700, 6), (1610, 640, 5), (700, 960, 9), (1500, 980, 9.5)]
    n = min(3, t // 6)
    x, y, e = P[n]
    k = t - 6 * n
    for j, (a, b, c) in enumerate(P[:n]):
        S.perso(F, '5_1', a, b, c, vers=1 if a < 960 else -1, al=.28, teinte=(CYAN, .8))
        S.cone(a, b, *P[j + 1][:2], 4, 26, CYAN, .4)
    S.perso(E, '0_13', 960, 860, 9, vers=-1, anc='p', ombre=862)
    S.perso(F, COURSE_F[t % 4], x, y, e, vers=1 if x < 960 else -1, sx=.3 if k == 0 else 1.)
    if k < 4:
        S.lumiere(x, y, 200, CYAN, .8 * (1 - k / 4))


@M.plan(2, sons=[(0, 'dash', .9), (9, 'souffle', 1.2), (12, 'mega', 1.), (12, 'aie', .8)])
def c13_revers(S):
    """Coup dans son dos… il l'attendait : revers du poing sans se retourner."""
    t = S.t
    h = 12
    if t < h:
        S.cam.r = kf(t, (0, -3), (h, 4))
        S.cam.z = kf(t, (0, 1.), (h, 1.16))
        decor(S, d=3 * t)
        x = kf(t, (0, -300), (h, 560, 'in2'))
        S.cone(x - 1200, 380, x, 520, 20, 220, CYAN, .9)
        S.perso(F, '31_13', x, 520, 15, vers=1, etire=(8, 1.15))
        S.perso(E, '25_19' if t < 7 else '25_20', 1230, 600, 18, vers=1)
        if t > 5:
            S.ting(1330, 450, 90 + 30 * (t - 5), (255, 220, 120), .9)
        return
    if t == h:
        return S.blanc()
    if t < h + 3:
        return S.noir_trace(1500, 660, 720, 470, var=3, etoile=t == h + 2, ep=300)
    k = t - h - 3
    S.cam.z = kf(k, (0, 1.2), (4, 1., 'out'), (20, 1.07))
    S.cam.r = -6
    decor(S, d=-6 * k)
    X, Y = 800, 520
    impact_fort(S, k, X, Y, 'feu', r=560, tenu=12)
    S.croissant(1100, 600, 420, 20, 210, 170, BLANC, .85 * clamp(1 - k / 7)) if k < 7 else None
    S.perso(F, '48_2', 610 - 4 * k, 540, 18, vers=1, rot=-12)
    S.perso(E, '25_24' if k < 8 else '25_25', 1130, 600, 19, vers=-1)
    impact_devant(S, k, X, Y, 260, A=34)


@M.plan(2, sons=[(0, 'cri', 1.), (8, 'mega', .9), (8, 'sol', 1.3), (12, 'grondement', .8), (18, 'crash', .9)])
def c14_frappe_le_sol(S):
    """Les deux poings dans le sol : une vague de dalles court jusqu'au faux Evan."""
    t = S.t
    h = 8
    S.cam.r = -3
    S.cam.z = kf(t, (0, 1.25), (h, 1.05, 'in2'), (S.n, 1.))
    cour(S, 470, ecole=False)
    if t < h:
        y = kf(t, (0, 470), (h, 730, 'in'))
        S.cone(1420, y - 700, 1420, y, 30, 220, ORANGE, .8)
        S.perso(EN, 'marteau1', 1420, y, 11, vers=-1, etire=(90, 1.15))
        S.perso(F, '54_2', 420, 800, 9, vers=1, ombre=880)
        return
    k = t - h
    S.fissures(1420, 880, 520, 5, 13, 12, plat=.28)
    # vague : des dalles se dressent l'une après l'autre vers la gauche
    for j in range(9):
        q = k - j * 1.7
        if q < 0:
            continue
        x = 1260 - 110 * j
        u = kf(q, (0, 0.), (3, 1., 'out'), (16, .72), (24, .2, 'in2'))
        H = (150 + 26 * j) * u
        dal = np.array([(x - 60, 890), (x - 88 - 16 * u, 890 - H), (x + 26, 890 - H * 1.12), (x + 66, 890)])
        S.dalle([S.ecran(*p) for p in dal], 0, 3 + j, .9 if j % 2 else 1.)
        S.fumee(x, 880, 130, q, 20, var=j, n=9)
    f = clamp((k - 13) / 4)
    yf = 800 - kf(k, (13, 0), (24, 560, 'out'))
    if k > 13:
        S.cone(330, 900, 390, yf, 10, 160, CYAN, .7)
        S.debris(380, 860, k - 13, 18, 40)
    S.perso(F, '54_2' if k < 13 else '49_1', 390, yf, 9 + 1.5 * f, vers=1, ombre=880)
    S.perso(EN, 'marteau3', 1420, 890, 11, vers=-1, anc='p', ombre=892)
    if k < 6:
        S.lumiere(1330, 860, 500 * (1 - k / 6), (255, 230, 170), 1., 'halo')
        S.onde(1330, 860, 120 + 120 * k, .7 * (1 - k / 6))
    S.secoue(k, 44, 24)


@M.plan(3, sons=[(0, 'flamme', 1.), (4, 'charge', .5), (15, 'cri', 1.), (17, 'mega', 1.1), (17, 'flamme', 1.2), (18, 'mal', .8)])
def c15_uppercut_feu(S):
    """Uppercut enflammé, au moment où il retombe."""
    t = S.t
    h = 17
    if t < h - 3:
        S.cam.z = kf(t, (0, 1.), (h, 1.35, 'in2'))
        S.cam.x, S.cam.y = 1010, 600
        S.cam.r = -5
        decor(S, flou=5, lum=kf(t, (0, .85), (h, .5)))
        S.perso(E, '10_4', 1090, 620, 20, vers=-1)
        S.lumiere(1010, 700, 220 + 30 * (t % 2) + 12 * t, (255, 150, 40), .9)
        S.aura(1000, 690, 210 + 6 * t, 230 + 6 * t, 'feu', .9, q=9)
        S.perso(E, '10_4', 1090, 620, 20, vers=-1, al=.55)
        S.etincelles(1000, 700, t % 9, 14, 30, (255, 190, 80), t // 9)
        return
    if t < h:
        k = t - h + 3
        S.cam.z, S.cam.r = 1.05, -2 + 3 * k                       # le poing part du sol
        decor(S, z=1.6, hor=860, lum=.8)
        S.perso(F, '49_1', 1000, 250 + 30 * k, 15, vers=1)
        S.cone(1010, 1300, 1010, 760, 60, 200, ORANGE, .8)
        return S.perso(E, '10_5', 1040, 780 - 26 * k, 15, vers=-1, etire=(90, 1.08 + .04 * k))
    k = t - h
    S.cam.z = kf(k, (0, 1.24), (4, 1., 'out'), (30, 1.12, 'lin'))
    S.cam.r = 7
    cadre(S, (E, '10_6', 1020, 790, 15, -1), (F, '49_1', 1000, 290, 15, 1), marge=20)
    decor(S, z=1.6, hor=860, lum=.8)
    y = 790 - 2.2 * k
    xv, yv, X, Y = contact(E, '10_6', 1020, y, 15, -1, F, '49_1', 1, yv=y - 330, prof=2, ou='haut')
    Y += 40
    impact_fort(S, k, X, Y, 'feu', r=600, tenu=17, dirn=-90)
    S.arc_trainee([(1240 - 40 * i + 14 * i * 0, 1100 - 60 * i) for i in range(9)], 250, ORANGE, .8 * clamp(1 - k / 16))
    S.perso(F, '49_1', X - 34, Y - 190 - 2 * k, 15, vers=1, rot=-10)
    S.perso(E, '10_6' if k < 20 else '10_7', 1020, y, 15, vers=-1)
    S.aura(X, Y + 10, 190, 230, 'feu', .95 * clamp(1.3 - k / 24), q=8)
    S.etincelles(X, Y, k % 12, 22, 44, (255, 200, 90), k // 12, dirn=-90, ouv=80)
    impact_devant(S, k, X, Y, 270, A=40)


@M.plan(2, sons=[(0, 'dash', 1.), (12, 'effort', .8), (12, 'pierre', .9), (22, 'pierre', .9)])
def c16_monte(S):
    """Vu de dessus : le sol s'éloigne. Erzo grimpe en sautant de bloc en bloc."""
    t = S.t
    S.cam.r = kf(t, (0, -8), (S.n, 10))
    z = kf(t, (0, 1.9), (S.n, .72, 'out'))
    S.cam.z = z
    S.fond('sol_dessus', 300, -500, 1.1, p=1.)
    S.ton((.62, .60, .70))
    S.cam.z = 1.
    S.concentration(900, 520, 70, 520, .6)
    rg = alea('blocs')
    B = []
    for j in range(16):
        a, r0 = rg.uniform(0, TAU), rg.uniform(180, 420)
        q = 1 + (t * .055) * rg.uniform(.7, 1.5)
        B.append((960 + math.cos(a) * r0 * q * 1.5, 540 + math.sin(a) * r0 * q, rg.uniform(34, 72) * q, rg.uniform(0, 6) + t * .05))
    B += [(1290, 800, 120, 1.), (720, 640, 140, 2.2), (1160, 400, 160, .4)]
    for j, (x, y, s, ro) in enumerate(B):
        S.bloc(x, y, s, ro, j)
    p = kf(t, (0, (1500, 1150)), (10, (1290, 730), 'out'), (12, (1290, 730)), (20, (720, 560), 'out'), (22, (720, 560)), (30, (1160, 320), 'out'), (99, (1160, 320)))
    a = kf(max(0, t - 3), (0, (1500, 1150)), (10, (1290, 730), 'out'), (12, (1290, 730)), (20, (720, 560), 'out'), (22, (720, 560)), (30, (1160, 320), 'out'), (99, (1160, 320)))
    e = kf(t, (0, 8), (S.n, 13))
    S.cone(*a, *p, 30, 170, ORANGE, .8)
    S.perso(E, '21_10' if t % 10 < 8 else '11_22', *p, e, vers=-1 if (t < 21) else 1)
    for h, x, y in ((12, 1290, 800), (22, 720, 640)):
        if 0 <= t - h < 14:
            S.fumee(x, y, 130, t - h, 14, var=h, n=9)
            S.debris(x, y, t - h, 8, 20, var=h)


@M.plan(3, sons=[(0, 'gros', 1.), (12, 'gros', 1.), (24, 'gros', 1.1), (36, 'mega', .8), (1, 'aie', .5), (25, 'aie', .6)])
def c17_combo_aerien(S):
    """Quatre coups en l'air, de quatre côtés."""
    t = S.t
    n = min(3, t // 12)
    k = t - n * 12
    A, V, sens, col = (('erzon:crochet2', '50_1', -1, None), ('9_11', '48_1', 1, None), ('erzon:genou1', '53_3', -1, None), ('1_14', '49_0', 1, None))[n]
    S.cam.r = (6, -10, 12, -5)[n]
    ciel_seul(S, (90 * sens, 0), x0=1300 * n)
    frappe(S, k, E, A, F, V, 960 - sens * 260, 620, (17, 14, 20, 17)[n], sens, False, 'feu', prof=6, yv=(600, 560, 560, 640)[n],
           rv=(8, 12, 10, 8)[n], roul=0, tenu=4, r=(430, 380, 480, 470)[n], var=n, A_=30, dy=(-2, 0, 3, 0)[n])


@M.plan(2, sons=[(0, 'dash', .5), (4, 'dbz/charge/charge_montee_03', .6), (16, 'cri', 1.1)])
def c18_contre_jour(S):
    """Tout en haut, à contre-jour : les deux poings levés."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.18, 'in2'))
    S.cam.r = kf(t, (0, 5), (S.n, -2))
    S.fond('ciel', 900 + 3 * t, -330, 1.2, p=.2)
    S.lumiere(960, 330, 900, (255, 236, 190), 1., 'halo')
    S.lumiere(960, 330, 230, BLANC, 1., 'boule')
    S.rayons(960, 330, 18, (255, 244, 210), .5, r0=210, ep=34, pas=4)
    S.fond('nuages_pres', 14 * t, 760, p=.9)
    y = kf(t, (0, 640), (14, 420, 'out'), (S.n, 400))
    if t > 10:
        S.lumiere(960, y - 250, 200 + 9 * (t - 10), (255, 150, 50), .9)
    S.perso(EN, 'marteau1', 960, y, 15, vers=-1, lum=.32, contour=(255, 236, 190))
    S.perso(F, '53_3', 640, kf(t, (0, 1010), (S.n, 930)), 9, vers=1, lum=.6)
    if t > S.n - 5:
        S.zfin = 1 + .12 * (t - S.n + 5)


@M.plan(1.5, sons=[(3, 'mega', 1.2), (3, 'mal', .8)])
def c19_marteau_poings(S):
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 3:
        return S.noir_trace(1100, -200, 900, 640, var=9, etoile=t == 2, ep=330)
    k = t - 3
    S.cam.z = kf(k, (0, 1.25), (4, 1., 'out'), (20, 1.1))
    S.cam.r = 10
    decor(S, d=8 * k)
    S.lignes(18, 90, 260, .5 * clamp(1 - k / 12))
    fx, fy = repere(EN, 'marteau2', 'frappe', -1)
    X, Y = 860, 610 + 3 * k
    impact_fort(S, k, X, Y, 'feu', r=600, tenu=12, dirn=90)
    q = max(0, k - 7) ** 1.7 * 9                                   # il part droit vers le bas
    S.perso(F, '50_0' if k < 7 else '50_1', X - 90, Y + 150 + q, 17, vers=1, rot=-8, sy=.9 if k < 4 else 1.)
    S.perso(EN, 'marteau2', X - fx * 18, Y - fy * 18, 18, vers=-1)
    impact_devant(S, k, X, Y, 260, A=44)


@M.plan(3, sons=[(0, 'dash', 1.1), (24, 'dash', 1.), (30, 'cri', 1.)])
def c20_chute(S):
    """Piqué : le faux Evan tombe, Erzo juste au-dessus, le sol monte."""
    t = S.t
    if t < 24:
        S.cam.r = 8
        ciel_seul(S, (0, 130), x0=700)
        S.lignes(26, 90, 300, .55)
        yf, ye = 700 + 14 * math.sin(t * .7), kf(t, (0, -120), (24, 330, 'out'))
        S.cone(1010, yf - 1300, 900, yf, 20, 260, CYAN, .85)
        S.cone(1140, ye - 1200, 1060, ye, 20, 260, ORANGE, .85)
        S.perso(F, '53_3' if t % 8 < 4 else '53_2', 900, yf, 12, vers=1, rot=6 * math.sin(t))
        S.perso(E, '7_18', 1060, ye, 13, vers=-1, rot=34)
    else:
        k = t - 24
        S.cam.r = kf(k, (0, -20), (24, 6))
        S.cam.z = kf(k, (0, .62), (24, 2.6, 'in2'))
        S.fond('sol_dessus', 600, -1100, 1.6, p=1.)
        S.ton((.72, .68, .74))
        z = S.cam.z
        S.cam.z = 1.
        S.concentration(960, 540, 90, 420, .9)
        e = kf(k, (0, 16), (24, 7.5))
        S.ombre(960, 560, 60 + 130 * k / 24, .55)
        S.cone(1500, -260, 930, 560, 330, 90, CYAN, .7)
        S.perso(F, '53_2', 930, 560, e, vers=1, rot=8 * math.sin(t))
        S.perso(E, '7_18', 1070, 390, e * 1.15, vers=-1, rot=34)


@M.plan(3.5, sons=[(0, 'explose', 1.3), (0, 'mega', 1.), (6, 'grondement', 1.), (18, 'gravats', 1.), (30, 'verre_gros', .6)])
def c21_impact_sol(S):
    """Le choc au sol : noir et blanc, puis l'onde qui passe devant l'école."""
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 6:
        return S.silhouettes([(F, '53_2', 930, 800 - 10, 7, 1, 0), (E, '11_21', 1030, 640, 7.5, -1, 0)], x=960, larg=(90 + 40 * t, 420 + 160 * t), sol=880)
    if t == 6:
        return S.blanc()
    k = t - 7
    S.cam.z = kf(k, (0, 1.25), (10, 1., 'out'), (50, 1.05))
    cour(S, 560)
    X, Y = 960, 800
    r = kf(k, (0, 140), (12, 800, 'out'), (40, 1000))
    al = kf(k, (0, 1.), (6, .9), (17, 0.))
    S.fissures(X, Y + 40, 900, 9, 18, 14, plat=.26, g=clamp(k / 6))
    if k > 5:
        S.objet('cratere', X, Y + 50, .62, 'c', sy=.34)
        S.perso(F, '53_9', X - 30, Y + 66, 7, vers=1, anc='p')
        S.perso(E, '11_22', X + 190, Y + 30, 7.5, vers=-1, anc='p')
    for j in range(7):                          # colonnes de poussière qui fuient en couronne
        a = math.radians(-180 + 30 * j)
        S.fumee(X + math.cos(a) * r * .9, Y + 60 + math.sin(a) * r * .22, 170 + 5 * k, k + 1 + j % 3, 34, var=j, n=12)
    S.lumiere(X, Y, r * 1.3, (255, 190, 100), .6 * al, 'halo')
    S.lumiere(X, Y, r * .8, BLANC, al, 'boule', sy=.8)
    S.onde(X, Y, r * 1.35, .7 * kf(k, (0, 1.), (22, 0.)))
    S.debris(X, Y, k, 40, 44, g=1.2, taille=(14, 60))
    S.anneau_sol(X, Y + 60, r * 2., .9 * kf(k, (0, 1.), (24, 0.)))
    S.secoue(k, 80, 30)
