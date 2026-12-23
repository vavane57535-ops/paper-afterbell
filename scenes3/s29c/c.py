"""Acte C (refrain 1) : Erzo prend le dessus — temps 36 à 92."""
from .base import *
from .base import _e
from .ab import BOULE_F, COURSE_E, COURSE_F

LIEU.update(c7='cour', c9='cour', c10='cour')
PARC = 2340.                                      # c6 à c11 : le même coin du jardin (c6 y arrive en courant)


def plante(c, i, px, py, X, Y, e, vers, rot=0., sx=1., sy=1.):
    """Où poser le centre du perso pour que son pixel de planche (px, py) tombe exactement en (X, Y)."""
    cx, _, cy = corps(c, i)
    f = 1 if vers == compo.SENS.get(c, 1) else -1
    a, b, r = (px + .5 - cx) * f * e * sx, (py + .5 - cy) * e * sy, math.radians(rot)
    return X - a * math.cos(r) + b * math.sin(r), Y - a * math.sin(r) - b * math.cos(r)


def point(c, i, px, py, x, y, e, vers, rot=0., sx=1., sy=1.):
    """L'inverse : où tombe à l'écran le pixel (px, py) d'un perso centré en (x, y)."""
    a, b = plante(c, i, px, py, 0., 0., e, vers, rot, sx, sy)
    return x - a, y - b


def jardin(S, d=0., v=0., hor=700, z=1.75, dy=0., lum=.95):
    """Le coin de jardin de c6 à c11 : toujours la même haie et la même allée ; la caméra s'y déplace de d px."""
    c = S.cam
    S.cam = Cam(960, 640 + dy + (c.y - 540) * .8, z + (c.z - 1) * .8, c.r)
    course(S, max(v, 1.), hor=hor, t=(PARC + d) / max(v, 1.), lignes=False)
    S.cam = c
    if lum < 1:
        S.assombrit(lum)


def coup(S, k, A, V, X, Y, e, vers, suite=(), v=(0., 0., 0.), tenu=5, da=1.2, ra=0., rv=0., sol=None, coul='feu', r=430, R=230, A_=26,
         var=0, tient=9, versV=None, apres=(), dirn=None, eV=None, rayons=True):
    """Coup porté au pixel. A et V = (planche, image, px, py) : le point qui frappe est posé sur le point frappé, en (X, Y).
    Ils restent collés `tenu` images, puis la victime part, v = (vitesse vers l'avant du coup, vitesse verticale, gravité),
    en changeant de pose : suite = ((k, image), ...). apres = ((k, image, px, py), ...) pour l'attaquant : (px, py) de la nouvelle
    image se pose là où était le poing, donc rien ne saute. sol = y où les pieds de la victime s'arrêtent."""
    (cA, iA, ax, ay), (cV, iV, vx, vy) = A, V
    eV, versV = eV or e, versV or -vers
    X += da * min(k, 12) * vers
    xa, ya = plante(cA, iA, ax, ay, X, Y, e, vers, ra)
    xv, yv = plante(cV, iV, vx, vy, X, Y, eV, versV)

    def ou(k):
        q = max(0., k - tenu)
        i = iV
        for k0, j in suite:
            i = j if k >= k0 else i
        y = yv + v[1] * q + .5 * v[2] * q * q
        return i, xv + v[0] * q * vers, min(y, pieds(cV, i, sol, eV)) if sol else y, q
    impact_fort(S, k, X, Y, coul, r=r, var=var, tenu=tient, dirn=dirn, ray=rayons)
    i, x, y, q = ou(k)
    if q > 1 and abs(v[0]) + abs(v[1]) > 12:
        for n in (2, 1):
            j, xx, yy, _ = ou(k - n)
            S.perso(cV, i, xx, yy, eV, vers=versV, rot=rv * clamp(q / 6), al=.24 / n)
    g = kf(k, (0, 1.12), (3, 1., 'out'))                          # écrasé par le choc, puis il reprend sa forme
    S.perso(cV, i, x + 5 * (-1) ** k * clamp(1 - k / 6), y, eV, vers=versV, rot=rv * clamp(q / 6), sx=2 - g, sy=g)
    for k0, j, px, py in apres:
        if k >= k0:
            iA, (xa, ya) = j, plante(cA, j, px, py, X, Y, e, vers, ra)
    S.perso(cA, iA, xa, ya, e, vers=vers, rot=ra)
    impact_devant(S, k, X, Y, R, var, A=A_)
    return x, y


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
    S.lumiere(x - 60, 600, 430 + 30 * (t % 2), (255, 96, 30), .5)      # la lueur est derrière lui : son visage garde ses couleurs
    for j in (3, 2, 1):
        S.perso(E, COURSE_E[(t // 2 - j) % 6], x + 95 * j, 580, 17, vers=-1, al=.5 - .12 * j, teinte=(ORANGE, .6))
    S.perso(E, boucle(COURSE_E, t, 2), x, 580, 17, vers=-1)


@M.plan(1, sons=[(6, 'souffle', 1.2)])
def c3_poing_geant(S):
    """Le poing vient droit sur nous : à la dernière image, le gant remplit le cadre."""
    t = S.t
    u = kf(t, (4, 0.), (S.n - 1, 1., 'in'))
    decor(S, z=1.7 + .6 * u, flou=2 + 12 * u, lum=.8)
    S.cam.r = kf(t, (0, 4), (S.n, -8))
    e = kf(t, (0, 13), (4, 15.5, 'out')) if t < 4 else 15.5 + 66 * u
    i, g = ('24_6', (5, 22)) if t < 3 else ('24_10', (9, 15)) if t < 5 else ('24_7', (10, 15))
    X, Y = 900 + 60 * u, kf(t, (0, 600), (4, 560), (S.n - 1, 540))
    if t > 6:                                                    # le poing traîne sa lumière derrière lui
        S.lumiere(X, Y, 9 * e, ORANGE, .55 * u + .2)
    S.perso(E, i, *plante(E, i, *g, X, Y, e, -1), e, vers=-1)
    S.secoue(3, 16 * u, 14)


@M.plan(2, sons=[(2, 'mega', 1.), (2, 'crash', 1.2), (0, 'pop', .7), (14, 'gravats', .9), (18, 'dash', .9), (18, 'verre_gros', .6)])
def c4_mur_explose(S):
    """Le poing traverse le mur : le faux Evan a glissé dessous et file à droite ; Erzo se retourne et le prend en chasse."""
    t = S.t
    if t < 2:
        return S.noir_etoile(620, 470, 620, inv=t == 1)
    k = t - 2
    S.cam.z = kf(k, (0, 1.22), (5, 1., 'out'), (30, 1.05))
    S.cam.r = kf(k, (0, 5), (12, 5), (22, 1))
    mur_file(S, 0, ton=(.86, .80, .82))
    S.fond('sol_course', 900, 812, 1.15, p=1.)
    trou(S, 470, 400, kf(k, (0, 260), (5, 400, 'out')), 8, 1., (150, 200, 236))
    S.eclat(470, 430, 560, k, 'sable', 2, 15, tenu=5, dirn=180)
    S.debris(430, 430, k, 34, 46, dirn=190, ouv=70, taille=(18, 74), coul=((206, 184, 168), (160, 134, 124), (236, 220, 206)), sol=930)
    for j in range(5):
        S.fumee(420 - 90 * j, 330 + 120 * (j % 3), 260, k + j * 1.5, 30, var=j, n=13, dirn=180)
    sol, e = 935, 15.5
    if k < 11:                                                   # le poing reste planté dans le trou
        S.perso(E, '1_15', *plante(E, '1_15', 3, 17, 610, sol - 19 * e, e, -1), e, vers=-1, ombre=sol)
    elif k < 17:                                                 # demi-tour sur place
        i, v = ('24_6', -1) if k < 14 else ('1_19', 1)
        S.perso(E, i, 960, sol, e, vers=v, anc='p', ombre=sol)
    else:                                                        # départ en trombe
        xe = kf(k, (17, 960), (30, 2330, 'in2'))
        S.cone(960, 760, xe, 760, 20, 200, ORANGE, .8)
        S.perso(E, COURSE_E[k // 2 % 6], xe, sol, e, vers=1, anc='p', etire=(0, 1. + .02 * (k - 17)), ombre=sol)
        for j in range(3):
            S.fumee(920 - 70 * j, sol - 20, 150, k - 17 + j, 20, var=20 + j, n=10, dirn=190)
    # lui, au premier plan : une glissade, puis la course
    x = kf(k, (0, 470), (6, 1090, 'out'), (15, 2350, 'in2'))
    S.cone(x - 700, 950, x - 40, 930, 10, 130, CYAN, .8)
    S.perso(F, '31_17' if k < 8 else COURSE_F[t % 4], x, 985, 14.5, vers=1, anc='p')
    if k < 9:
        S.fumee(x - 160, 970, 120, 2 + k % 6, 20, var=30, n=8, dirn=200)
    S.secoue(k, 60, 16)


@M.plan(4, sons=[(0, 'dash', .8), (8, 'gros', .9), (13, 'souffle', .8), (24, 'bloc', 1.), (40, 'gros', 1.), (54, 'souffle', .9)])
def c5_course_au_mur(S):
    """Course-poursuite le long de la façade : Erzo rattrape le faux Evan (poing contre poing), l'autre saute par-dessus lui,
    revient (pied contre pied), dernier choc (poing contre poing), puis il se lance en toupie."""
    t, e, sol = S.t, 10.5, 885
    S.cam.r = kf(t, (0, 5), (S.n, -5))
    S.cam.z = 1.04 + .04 * math.sin(t * .1)
    mur_file(S, 118, ech=.62, y=-120)
    S.fond('sol_course', 118 * t, 830, 1., flou=(88, 1))
    H, tenu = (8, 24, 40), 4
    n = sum(t >= h for h in H)
    kk = t - H[n - 1] if n else 99
    # (image, pixel qui frappe) de chacun, sens du faux Evan, point de contact
    C = ((F, '29_0', 36, 18, E, '1_14', 2, 17, -1, 985, 706), (F, '30_9', 29, 9, E, '9_11', 2, 15, 1, 985, 640), (F, '32_1', 41, 17, E, '10_3', 2, 17, 1, 985, 700))
    ce, re, rf = COURSE_E[t // 2 % 6], pieds(E, '3_19', sol, e), pieds(F, '17_0', sol, e)
    if kk < tenu:
        cF, iF, fx, fy, cE, iE, ex, ey, vf, X, Y = C[n - 1]
        X += 4 * (-1) ** t
        (xf, yf), (xe, ye), ve = plante(cF, iF, fx, fy, X, Y, e, vf), plante(cE, iE, ex, ey, X, Y, e, -vf), -vf
    elif n == 0:                                                 # Erzo remonte sur lui
        xf, xe, vf, ve = kf(t, (0, 1420), (8, 1215, 'in2')), kf(t, (0, 420), (8, 690, 'in2')), 1 if t < 6 else -1, 1
        iF, iE, yf, ye = COURSE_F[t % 4] if t < 6 else '28_2', ce if t < 7 else '1_13', rf, re
    elif n == 1:                                                 # saute-mouton : la boule passe au-dessus d'Erzo
        u = clamp((t - 12) / 9)
        xf, yf, vf = kf(t, (12, 1200), (21, 640, 'lin'), (24, 790, 'in2')), rf - 330 * math.sin(math.pi * u), 1
        iF = BOULE_F[t % 4] if t < 21 else '28_14'
        xe, ye, ve = kf(t, (12, 720), (21, 1230), (24, 1190)), re, 1 if t < 20 else -1
        iE = ce if t < 20 else '9_8'
        ye = re if t < 20 else pieds(E, '9_8', sol, e)
    elif n == 2:
        xf, yf, vf = kf(t, (28, 830), (33, 620, 'out'), (40, 720, 'in2')), rf, 1
        xe, ye, ve = kf(t, (28, 1180), (33, 1350, 'out'), (40, 1240, 'in2')), re, 1 if t < 37 else -1
        iF, iE = COURSE_F[t % 4] if t < 38 else '28_2', ce if t < 37 else '1_13'
    else:                                                        # il décroche, accélère et part en toupie ; Erzo freine et lui fait face
        xf, yf, vf = kf(t, (44, 710), (52, 500, 'out'), (S.n, 800, 'in2')), rf, 1
        iF = COURSE_F[t % 4] if t < 54 else boucle(ids('evan2', '37_18', '37_25'), t - 54, 1)
        xe, ye, ve = kf(t, (44, 1240), (52, 1440, 'out'), (S.n, 1470)), re, 1 if t < 53 else -1
        iE = ce if t < 53 else '1_12'
        if t >= 53:
            ye = pieds(E, iE, sol, e)
            for j in range(3):
                S.fumee(xe - 60 - 90 * j, sol - 12, 84, (t - 53 + 4 * j) % 14, 14, var=j, n=7, dirn=190)
    if kk >= tenu:
        S.cone(xf - 900 * (1 if iF not in BOULE_F else .4), yf + (10 if iF not in BOULE_F else 120), xf - 30, yf, 10, 150, CYAN, .7)
        S.cone(xe - 900, ye + 10, xe - 30, ye, 10, 150, ORANGE, .7)
    if n and kk < 12:
        X, Y = C[n - 1][-2:]
        S.eclat(X, Y, 300, kk, ('feu', 'bleu', 'feu')[n - 1], n, 11, tenu=2)
        S.onde(X, Y, 100 + 80 * kk, .55 * (1 - kk / 12))
    S.perso(F, iF, xf, yf, e, vers=vf)
    S.perso(E, iE, xe, ye, e, vers=ve)
    if n and kk < 5:
        impact_devant(S, kk, X, Y, 130, n, A=24)


@M.plan(1, sons=[(0, 'souffle', 1.), (6, 'dash', .7)])
def c6_toupie(S):
    """Le faux Evan se jette en toupie de coups de pied."""
    t = S.t
    S.cam.r = -4
    pres(S, 130)
    x, y = kf(t, (0, 260), (S.n, 860, 'in2')), kf(t, (0, 580), (S.n, 520, 'in2'))
    S.cone(x - 900, y + 20, x, y, 60, 360, CYAN, .7)
    S.perso(F, boucle(ids('evan2', '37_18', '37_25'), t, 2), x, y, 17, vers=1)


@M.plan(1.5, sons=[(2, 'bloc', 1.3), (2, 'gros', .7), (10, 'garde', 1.), (3, 'voix/film2/erzo_v2_2', 1.)])
def c7_bloque_la_jambe(S):
    """L'avant-bras d'Erzo arrête tout net."""
    t, e, X, Y = S.t, 16, 925, 470
    S.cam.r = -5
    if t < 2:
        jardin(S)
        S.perso(EN, 'bloque_pied1', *plante(EN, 'bloque_pied1', 2, 11, X, Y, e, -1), e, vers=-1)
        return elan(S, t, 2, F, '37_20', 0, 560, 450, e, 1, CYAN)
    k = t - 2
    S.cam.z = kf(k, (0, 1.14), (4, 1., 'out'), (24, 1.05, 'lin'))
    jardin(S)
    coup(S, k, (F, '33_4', 40, 18), (EN, 'bloque_pied1', 3, 11), X, Y, e, 1, coul='bleu', tient=12, da=.7, r=400)
    je_t_ai_eu(S)


def je_t_ai_eu(S):
    """La réplique reste de c7 jusqu'au début du tournoiement (contour et ombre douce : ceux de S.titre)."""
    S.titre('Erzo: Je t\'ai eu.', ERZO_C)


# Erzo pendant le tournoiement, tous les 45° à partir de la gauche : (planche, image, sens, pixel des mains)
TOUR_E = ((EN, 'attrape_jambe1', -1, 6, 15), (E, '17_7', -1, 5, 8), (E, '17_8', -1, 17, 11), (E, '17_7', 1, 5, 8),
          (EN, 'attrape_jambe1', 1, 6, 15), (E, '17_13', 1, 6, 23), (E, '17_12', -1, 17, 19), (E, '17_13', -1, 6, 23))


def au_bout_des_bras(S, X, Y, a, e, al=1., vertical=False):
    """Le faux Evan tenu par la cheville en (X, Y), le corps tendu par la vitesse dans la direction a (degrés)."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    v = 1 if c < 0 else -1                                       # la tête est toujours au bout, les pieds dans les mains d'Erzo
    if vertical:
        rot, sx = -math.degrees(math.atan2(s, abs(c))) * v, 1.
    else:
        rot, sx = -(clamp(math.degrees(math.atan2(.3 * s, max(abs(c), .4))), -32, 32) - 12) * v, max(.55, abs(c))
        e *= 1 + .2 * s
    S.perso(F, '26_7', *plante(F, '26_7', 33, 5, X, Y, e, v, rot, sx), e, vers=v, rot=rot, sx=sx, al=al, teinte=(CYAN, .4) if al < 1 else None)


@M.plan(2.5, sons=[(0, 'claque', 1.), (5, 'souffle', .8), (14, 'souffle', 1.), (22, 'souffle', 1.2), (31, 'mega', 1.), (31, 'sol', 1.2)])
def c8_marteau(S):
    """Il garde la jambe, le fait tourner autour de lui, le passe par-dessus sa tête et l'écrase par terre."""
    t, h, sol, e = S.t, 31, 900, 12.
    if t == h:
        return S.blanc()
    if t < h:
        S.cam.r = kf(t, (0, -5), (6, 0), (h, 8, 'in2'))
        S.cam.z = kf(t, (0, 1.3), (6, 1.04, 'out'), (22, 1.04), (27, .84))
        S.cam.y = kf(t, (0, 600), (6, 560), (22, 560), (27, 470))
        jardin(S, hor=680, z=1.4)
        if t < 14:
            je_t_ai_eu(S)
        if t < 5:                                                # d'abord : les deux mains sur la cheville
            i = 'attrape_jambe1'
            x, y = 960 + (0, 0, 0, 14, 30)[t], pieds(EN, i, sol, e)
            X, Y = point(EN, i, 6, 15, x, y, e, -1)
            S.ombre(x, sol, 170, .4)
            S.perso(F, '33_4', *plante(F, '33_4', 36, 18, X, Y, e, 1), e, vers=1)
            return S.perso(EN, i, x, y, e, vers=-1)
        S.ombre(960, sol, 300, .4)
        S.lumiere(960, sol - 6, 560 + 20 * (t % 3), CREME, .4, 'anneau', sy=.24)
        for j in range(2):
            S.fumee(960 + (-420, 420)[j], sol, 130, (t + j * 9) % 27, 26, var=j + t // 27, n=8)
        if t < 26:                                               # un tour et demi, à plat
            a0 = 180 + 540 * _e((t - 5) / 21, 'in2')
            va = 2 * 540 * (t - 5) / 21 ** 2
            c, i, v, px, py = TOUR_E[int(round((a0 - 180) / 45)) % 8]
            y = pieds(c, i, sol, e)
            X, Y = point(c, i, px, py, 960, y, e, v)
            devant = math.sin(math.radians(a0)) > .35
            if devant:
                S.perso(c, i, 960, y, e, vers=v)
            for j in range(4, 0, -1):                            # la traînée du corps qui tourne
                a = a0 - j * va * .24
                if a > 180:
                    q = math.radians(a)
                    au_bout_des_bras(S, 960 + 170 * math.cos(q), Y + 40 * math.sin(q) - 40 * math.sin(math.radians(a0)), a, e, .46 - .09 * j)
            au_bout_des_bras(S, X, Y, a0, e)
            if not devant:
                S.perso(c, i, 960, y, e, vers=v)
            return
        k = t - 26                                               # par-dessus la tête, de la droite à la gauche
        th = (12, 50, 92, 130, 158)[k]
        i, v, px, py = (('attrape_jambe1', 1, 6, 15), ('marteau1', 1, 20, 6), ('marteau1', -1, 20, 6), ('marteau1', -1, 18, 6), ('lance1', -1, 5, 12))[k]
        y = pieds(EN, i, sol, e)
        X, Y = point(EN, i, px, py, 960, y, e, v)
        S.croissant(960, Y + 60, 470, 0, -th, 150, CYAN, .5)
        au_bout_des_bras(S, X, Y, -th, e, vertical=True)
        return S.perso(EN, i, 960, y, e, vers=v)
    k = t - h - 1
    S.cam.z, S.cam.y = kf(k, (0, 1.25), (6, 1.06, 'out')), 590
    jardin(S, hor=680, z=1.4)
    S.fissures(640, 912, 620, 2, 14, 12, plat=.3)
    S.fumee(640, 890, 420, k + 2, 22, n=26, plat=.6)
    S.eclat(660, 860, 520, k, 'feu', 4, 12, dirn=-90)
    xe = 1080
    y = pieds(EN, 'lance1', 905, e)
    X, Y = point(EN, 'lance1', 5, 17, xe, y, e, -1)
    if k < 3:                                                    # le dos dans les dalles, la cheville encore dans les mains
        S.perso(F, '10_3', plante(F, '10_3', 31, 13, X, Y, e, 1)[0], pieds(F, '10_3', 925, e), e, vers=1)
    else:                                                        # il rebondit
        S.perso(F, '10_2', X - 190 - 5 * (k - 3), pieds(F, '10_2', 915, e) - 34 * (k - 2) + 1.5 * (k - 2) ** 2, e, vers=1, rot=6 * (k - 3))
    S.perso(EN, 'lance1', xe, y, e, vers=-1, ombre=905)
    S.debris(640, 890, k, 22, 44)
    S.secoue(k, 60, 14)


@M.plan(1, sons=[(3, 'gros', 1.2), (4, 'aie', .7)])
def c9_crochet_corps(S):
    """Il rebondit encore : crochet dans le ventre, il se plie en deux."""
    t, e, X, Y = S.t, 16, 820, 680
    S.cam.r = kf(t, (0, 2), (3, 6))
    if t < 3:
        jardin(S, d=-120)
        x, y = plante(F, '50_0', 17, 22, X, Y, e, 1)
        S.perso(F, '10_2' if t < 1 else '53_3', x - 30 + 10 * t, y + 60 - 30 * t, e, vers=1, rot=18 - 6 * t)
        elan(S, t, 3, EN, 'crochet1', 1640, 1260, 690, e, -1, ORANGE)
        return
    k = t - 3
    S.cam.z = kf(k, (0, 1.14), (4, 1., 'out'), (13, 1.05, 'lin'))
    jardin(S, d=-120 - 9 * max(0, k - 5))
    coup(S, k, (EN, 'crochet2', 2, 18), (F, '50_0', 17, 22), X, Y, e, -1, ((6, '50_1'),), (11, -5, .8), sol=930, tient=8, da=2.,
         apres=((4, 'crochet4', 2, 18), (9, 'crochet3', -4, 19)))         # la traînée s'efface, puis le bras finit sa course (même pied avant)


@M.plan(1, sons=[(3, 'gros', 1.2), (3, 'aie', .6)])
def c10_direct_visage(S):
    """Plié en deux, il prend le direct en pleine figure."""
    t, e, X, Y = S.t, 20, 830, 560
    S.cam.r = -6
    x, y = plante(F, '48_1', 23, 13, X, Y, e, 1)
    if t < 3:
        jardin(S, d=-330 - 20 * t, v=20)
        S.perso(F, '50_1' if t < 2 else '50_2', x + 10, pieds(F, '50_1', 950, e), e, vers=1)
        elan(S, t, 3, E, '1_6', 2150, 1330, 570, e, -1, ORANGE, w=(40, 380))
        return
    k = t - 3
    S.cam.z = kf(k, (0, 1.12), (4, 1., 'out'), (13, 1.05, 'lin'))
    jardin(S, d=-400 - 14 * max(0, k - 5))
    coup(S, k, (E, '1_15', 2, 17), (F, '48_1', 23, 13), X, Y, e, -1, ((8, '53_1'),), (20, 0, 0), sol=965, tient=8, r=500, rv=-7)


@M.plan(1.5, sons=[(2, 'gros', 1.1), (2, 'mal', .6), (8, 'dash', .8)])
def c11_pied_menton(S):
    """Le pied remonte sous le menton : la tête part en arrière, il décolle ; la caméra recule et le suit."""
    t, e, sol = S.t, 15, 935
    k = t - 2
    S.cam.z = kf(k, (0, 1.12), (4, 1., 'out'), (6, .98), (15, .74))
    S.cam.y = kf(k, (0, 560), (6, 530), (16, 390))
    S.cam.r = kf(k, (0, 4), (18, 1))
    jardin(S, d=-560)
    X = 850
    if k < 0:                                                    # sonné, debout ; Erzo arme le pied au ras du sol
        S.perso(F, '53_1', X - 60, sol, e, vers=1, anc='p')
        x = 1190 - 50 * t
        S.cone(x + 700, 780, x, 700, 20, 200, ORANGE, .7)
        return S.perso(E, '18_17', x, sol, e, vers=-1, anc='p')
    iE, px, py = ('18_16', 2, 18) if k < 2 else ('18_15', 2, 12)
    ye = pieds(E, iE, sol, e) - 8 * min(k, 6)
    xe = X + 290
    Xc, Yc = point(E, iE, px, py, xe, ye, e, -1)
    iF, fx, fy = ('77_13', 14, 16) if k < 2 else ('77_14', 15, 17)
    x, y = plante(F, iF, fx, fy, Xc + 14, Yc, e, 1)
    q = max(0, k - 6)
    if q:                                                        # il décolle, en arrière
        iF = '77_14' if q < 2 else '26_4' if q < 5 else '26_5' if q < 8 else '26_6'
        x, y = x - 7 * q, y - 25 * q - 1.3 * q * q
        S.cone(Xc - 10, Yc + 60, x + 10, y + 120, 30, 190, CYAN, .75)
    impact_fort(S, k, Xc, Yc, 'feu', r=430, tenu=5, dirn=-90)
    if k < 6:
        S.croissant(xe - 40, ye, 330, 70, 190, 110, BLANC, .8 * clamp(1 - k / 6))
    S.perso(F, iF, x, y, e, vers=1, etire=(90, 1. + .02 * min(q, 8)))
    if k < 11:
        S.perso(E, iE, xe, ye, e, vers=-1)
    else:                                                        # retombé sur ses pieds, il le regarde partir
        S.perso(E, '18_17' if k < 13 else '0_16', xe, sol, e, vers=-1, anc='p', ombre=sol)
    impact_devant(S, k, Xc, Yc, 220, A=28)


@M.plan(1.5, sons=[(0, 'souffle', .6), (6, 'pop', 1.), (12, 'pop', .8), (18, 'pop', .8), (19, 'dash', .6)])
def c12_disparait(S):
    """Il retombe… et disparaît en l'air, réapparaît partout. Erzo ne bouge pas : il écoute."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.06, 'in2'))
    cour(S, 520, ecole=False)
    S.ton((.85, .88, .98))
    P = [(430, 470, 6.5), (1580, 700, 7), (430, 820, 8.5), (1490, 830, 9)]
    n = min(3, t // 6)
    x, y, e = P[n]
    k = t - 6 * n
    if n == 0:
        y = -120 + 118 * t
        S.cone(x + 30, y - 900, x, y, 10, 130, CYAN, .7)
    for j, (a, b, c) in enumerate(P[:n]):
        S.perso(F, '5_1' if j else '25_30', a, b, c, vers=1 if a < 960 else -1, al=.28, teinte=(CYAN, .8))
        S.cone(a, b, *P[j + 1][:2], 4, 26, CYAN, .4)
    S.perso(E, '0_13', 960, 860, 9, vers=-1 if t < 20 else 1, anc='p', ombre=862)
    S.perso(F, '25_30' if n == 0 else COURSE_F[t % 4], x, y, e, vers=1 if x < 960 else -1, sx=.3 if k == 0 and n else 1.,
            ombre=890 if n == 0 else None)
    if n and k < 4:
        S.lumiere(x, y, 200, CYAN, .8 * (1 - k / 4))


@M.plan(2, sons=[(0, 'dash', .9), (9, 'souffle', 1.2), (12, 'mega', 1.), (12, 'aie', .8), (26, 'corps', .7)])
def c13_revers(S):
    """Coup dans son dos… il l'attendait : revers du poing en pivotant."""
    t, h, e = S.t, 12, 17.
    xe, ye, rE = 1190, 575, 14
    X, Y = point(E, '25_24', 33, 26, xe, ye, e, 1, rE)
    xv, yv = plante(F, '48_2', 18, 14, X, Y, e, 1)
    if t < h:
        S.cam.r = kf(t, (0, -3), (h, 4))
        S.cam.z = kf(t, (0, 1.), (h, 1.1))
        decor(S, d=3 * t)
        x, y = kf(t, (0, -300), (h, xv, 'in2')), kf(t, (0, 420), (h, yv - 40, 'in2'))
        S.cone(x - 1200, y - 140, x, y, 20, 220, CYAN, .9)
        S.perso(F, '31_13', x, y, e, vers=1, etire=(8, 1.12))
        i = '25_19' if t < 6 else '25_20' if t < 9 else '25_22'
        S.perso(E, i, xe, pieds(E, i, 930, e), e, vers=1)
        if 5 < t < 10:
            S.ting(xe + 60, 440, 90 + 30 * (t - 5), (255, 220, 120), .9)
        return
    if t == h:
        return S.blanc()
    if t < h + 3:
        return S.noir_trace(1560, 380, X, Y, var=3, etoile=t == h + 2, ep=300)
    k = t - h - 3
    S.cam.z = kf(k, (0, 1.16), (4, 1., 'out'), (20, 1.04))
    S.cam.r = -5
    decor(S, d=36 - 5 * max(0, k - 5))
    impact_fort(S, k, X, Y, 'feu', r=520, tenu=8)
    q = max(0, k - 5)                                            # la tête part, il tombe à la renverse et glisse sur le dos
    i = '48_2' if k < 5 else '53_1' if k < 7 else '53_2' if k < 9 else '53_3' if k < 12 else '53_7'
    x, y = xv - 46 * q + .9 * q * q, min(yv - 14 * q + 3.2 * q * q, pieds(F, i, 965, e)) if q else yv
    if k > 11:
        for j in range(3):
            S.fumee(x + 130 + 90 * j, 955, 100, k - 11 + 2 * j, 18, var=j, n=8)
    S.perso(F, i, x + 6 * (-1) ** k * clamp(1 - k / 5), y, e, vers=1)
    if k < 7:
        S.croissant(xe - 20, ye - 10, 330, -60, -205, 150, BLANC, .8 * clamp(1 - k / 7))
        S.perso(E, '25_24', xe, ye, e, vers=1, rot=rE)
    else:
        S.perso(E, '25_25', xe, pieds(E, '25_25', 930, e), e, vers=1)
    impact_devant(S, k, X, Y, 250, A=34)


@M.plan(2, sons=[(0, 'cri', 1.), (8, 'mega', .9), (8, 'sol', 1.3), (12, 'grondement', .8), (21, 'crash', .9)])
def c14_frappe_le_sol(S):
    """Les deux poings dans le sol : une vague de dalles court jusqu'au faux Evan et le jette en l'air."""
    t = S.t
    h = 8
    S.cam.r = -3
    S.cam.z = kf(t, (0, 1.25), (h, 1.05, 'in2'), (S.n, 1.))
    cour(S, 470, ecole=False)
    e, sol = 9.5, 885
    if t < h:
        y = kf(t, (0, 470), (h, 730, 'in'))
        S.cone(1420, y - 700, 1420, y - 60, 30, 200, ORANGE, .8)
        S.perso(EN, 'marteau1', 1420, y, 11, vers=-1, etire=(90, 1.15))
        S.perso(F, '54_2', 420, sol, e, vers=1, anc='p', ombre=sol)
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
    q = k - 12                                                   # la dalle qui se dresse sous lui le soulève, de l'image même où elle sort
    i = '54_2' if q < 1 else '25_30' if q % 6 < 3 else '25_31'
    y = sol if q < 1 else sol - kf(q, (0, 0), (12, 570, 'out'))
    if q > 0:
        S.cone(400, 900, 410, y - 90, 10, 150, CYAN, .7)
        S.debris(390, 860, q, 18, 40)
    S.perso(F, i, 420, y, e, vers=1, anc='p', rot=-8 * clamp(q / 6), ombre=sol if q < 1 else None)
    S.perso(EN, 'marteau3', 1420, 890, 11, vers=-1, anc='p', ombre=892)
    if k < 6:
        S.lumiere(1330, 860, 500 * (1 - k / 6), (255, 230, 170), 1., 'halo')
        S.onde(1330, 860, 120 + 120 * k, .7 * (1 - k / 6))
    S.secoue(k, 44, 24)


@M.plan(3, sons=[(0, 'flamme', 1.), (4, 'charge', .5), (15, 'cri', 1.), (17, 'mega', 1.1), (17, 'flamme', 1.2), (18, 'mal', .8), (24, 'dash', .9), (31, 'corps', .5), (46, 'effort', .7)])
def c15_uppercut_feu(S):
    """Il charge son poing ; quand l'autre retombe, uppercut enflammé dans le ventre : il part dans le ciel. Erzo lève la tête."""
    t = S.t
    h, e, sol = 17, 13., 985
    if t < h - 3:
        S.cam.z = kf(t, (0, 1.), (h, 1.3, 'in2'))
        S.cam.x, S.cam.y = kf(t, (0, 1010), (h, 1080)), kf(t, (0, 600), (h, 660))
        S.cam.r = -5
        decor(S, flou=5, lum=kf(t, (0, .85), (h, .55)))
        X, Y = point(E, '10_4', 23, 22, 1040, 620, 20, -1)       # le gant de derrière : celui qui va frapper
        S.lumiere(X, Y, 260 + 16 * t + 30 * (t % 2), (255, 140, 40), .9)
        S.aura(X, Y - 20, 170 + 7 * t, 210 + 9 * t, 'feu', .95, q=9)
        S.perso(E, '10_4', 1040, 620, 20, vers=-1)
        S.aura(X, Y - 6 * t, 96 + 4 * t, 130 + 9 * t, 'feu', .9, q=6)        # le gant brûle, de plus en plus haut
        S.lumiere(X, Y, 90 + 4 * t, (255, 190, 90), .6, 'halo')
        S.etincelles(X, Y, t % 9, 14, 26, (255, 190, 80), t // 9, dirn=-90, ouv=80)
        return
    X, Y = 985, 385                                              # le point du choc
    if t < h:
        k = t - h + 3
        S.cam.r = -2 + 3 * k                                     # le poing part du sol
        decor(S, z=1.6, hor=760, lum=.85)
        x, y = plante(F, '50_0', 16, 22, X, Y, e, 1)
        S.cone(x, y - 900, x, y - 330 + 110 * k, 10, 130, CYAN, .6)
        S.perso(F, '25_31', x, y - 300 + 110 * k, e, vers=1)
        x, y = 1100, pieds(E, '10_5', sol - 30 * k, e)
        S.cone(x - 170, y + 420, x - 150, y, 60, 180, ORANGE, .8)
        return S.perso(E, '10_5', x, y, e, vers=-1, etire=(90, 1.04 + .03 * k))
    k = t - h
    m = 8                                                        # collés au poing pendant 8 images
    S.cam.r = kf(k, (0, 7), (m, 6), (18, 0))
    S.cam.z = kf(k, (0, 1.14), (4, 1., 'out'), (m, 1.), (15, .6), (21, .6), (27, 1.08))
    S.cam.y = kf(k, (m, 540), (15, 330), (21, 340), (27, 660))
    S.cam.x = kf(k, (20, 960), (27, 1030))
    decor(S, z=1.6, hor=760, lum=.85, dy=(S.cam.y - 540) * .8)
    Yc = Y - 3 * min(k, m)
    x, y = plante(F, '50_0', 16, 22, X, Yc, e, 1)
    q = max(0, k - m)
    if q:                                                        # propulsé : la caméra le suit
        y -= 34 * q + 2.6 * q * q
        x -= 6 * q
        S.cone(X - 10, Yc + 60, x + 10, y + 60, 40, 220, ORANGE, .85)
    impact_fort(S, k, X, Yc, 'feu', r=480, tenu=8, dirn=-90)
    if y > -900:
        S.perso(F, '50_0' if q < 1 else '51_1' if q < 4 else '26_5' if q < 7 else '26_6', x + 6 * (-1) ** k * clamp(1 - k / 6), y, e, vers=1,
                etire=(90, 1 + .03 * min(q, 6)))
    if k < m + 3:
        i = '10_6'
        xe, ye = plante(E, i, 13, 6, X, Yc, e, -1)
        S.perso(E, i, xe, ye, e, vers=-1)
        S.aura(X, Yc + 10, 120, 150, 'feu', .8 * clamp(1.4 - k / 9), q=8)
    else:                                                        # il retombe sur ses pieds, lève la tête, puis se ramasse pour sauter
        i = '10_7' if k < 13 else '11_22' if k < 16 else '0_16' if k < 27 else '11_22' if k < 30 else '21_10'
        ye = kf(k, (m + 3, sol - 40), (13, sol, 'in2')) if k < 30 else sol - 90 * (k - 29)
        S.perso(E, i, 1030, ye, e, vers=-1, anc='p', ombre=sol)
        if k >= 13:
            S.fumee(1030, sol - 10, 150, k - 13, 16, var=7, n=12, plat=.6)
        if k >= 29:
            S.fumee(1030, sol - 10, 190, k - 29, 16, var=8, n=14, plat=.6)
    S.etincelles(X, Yc, k % 12, 22, 44, (255, 200, 90), k // 12, dirn=-90, ouv=80) if k < 14 else None
    impact_devant(S, k, X, Yc, 250, A=40)


@M.plan(2, sons=[(0, 'dash', 1.), (10, 'pierre', .9), (12, 'effort', .8), (20, 'pierre', .9), (27, 'cri', .7)])
def c16_monte(S):
    """Vu de dessus : le faux Evan dérive vers le ciel ; Erzo grimpe de bloc en bloc et arrive à portée de poing."""
    t = S.t
    S.cam.r = kf(t, (0, -8), (S.n, 10))
    S.cam.z = kf(t, (0, 1.9), (S.n, .72, 'out'))
    S.fond('sol_dessus', 900, -500, 1.1, p=1.)                   # raccord de la plaque hors du cadre
    S.ton((.62, .60, .70))
    S.cam.z = 1.
    S.cam.r = 0
    S.concentration(900, 520, 70, 560, .5)
    rg = alea('blocs')
    B = []
    for j in range(16):
        a, r0 = rg.uniform(0, TAU), rg.uniform(180, 420)
        q = 1 + (t * .055) * rg.uniform(.7, 1.5)
        B.append((960 + math.cos(a) * r0 * q * 1.5, 540 + math.sin(a) * r0 * q, rg.uniform(34, 72) * q, rg.uniform(0, 6) + t * .05))
    B1, B2 = (1440, 880, 130, 1.), (1060, 800, 150, 2.2)         # les deux blocs qui lui servent de marches
    for j, (x, y, s, ro) in enumerate(B):
        S.bloc(x, y, s, ro, j, lum=.8)
    for j, (x, y, s, ro) in enumerate((B1, B2)):
        S.bloc(x, y + kf(t - (10, 20)[j], (0, 0), (3, 26, 'out'), (12, 60)), s, ro, 16 + j)
    # lui : il monte sur le dos, toujours au-dessus
    xf, yf = kf(t, (0, 860), (12, 610, 'out'), (S.n, 540)), kf(t, (0, 560), (12, 290, 'out'), (S.n, 330)) + 8 * math.sin(t * .5)
    ef = kf(t, (0, 7), (14, 11, 'out'), (S.n, 12.5))
    S.cone(980, 640, xf + 10, yf, 6, 13 * ef, CYAN, .75)
    S.perso(F, '26_6', xf, yf, ef, vers=1, rot=-8 + 10 * math.sin(t * .2))
    # Erzo : trois bonds, toujours face à lui ; au dernier il arrive à sa hauteur et le poing part (le coup touche en c17)
    K = ((0, (1700, 1200)), (9, (1440, 800), 'out'), (11, (1440, 800)), (19, (1060, 700), 'out'), (21, (1060, 700)), (28, (1215, 400), 'out'), (S.n, (1120, 375), 'in2'))
    p, a = kf(t, *K), kf(max(0, t - 3), *K)
    e = kf(t, (0, 7.5), (S.n, 12.5))
    S.cone(*a, *p, 30, 150, ORANGE, .8)
    pose = 9 <= t < 12 or 19 <= t < 22
    S.perso(E, '11_22' if pose else '21_10' if t < 29 else '7_18', *p, e, vers=-1, rot=8 if t >= 29 else 0)
    for h, x, y in ((9, 1440, 880), (19, 1060, 800)):
        if 0 <= t - h < 14:
            S.fumee(x, y - 4, 100, t - h, 12, var=h, n=9, plat=.6)
            S.debris(x, y, t - h, 8, 20, var=h)


@M.plan(3, sons=[(0, 'gros', 1.), (12, 'gros', 1.), (24, 'gros', 1.1), (36, 'mega', .8), (1, 'aie', .5), (25, 'aie', .6)])
def c17_combo_aerien(S):
    """Quatre coups en l'air : poing dans le ventre, pied dans le dos, genou, uppercut qui l'envoie encore plus haut."""
    t = S.t
    n = min(3, t // 12)
    k = t - n * 12
    #   l'attaquant et son point qui frappe | la victime et le point frappé | contact | échelle | sens du coup, sens de la victime | suite | vitesse
    A, V, X, Y, e, sens, vv, suite, v, rv = (
        ((E, '7_18', 2, 18), (F, '50_1', 16, 21), 800, 590, 17, -1, 1, (), (12, -4, .6), 0),
        ((E, '18_17', 2, 31), (F, '26_3', 12, 17), 960, 640, 15, 1, 1, ((8, '26_4'),), (14, -5, 0.), 0),
        ((EN, 'genou1', 10, 19), (F, '51_1', 14, 23), 900, 640, 17, 1, -1, ((7, '50_3'),), (16, -12, 0.), 0),
        ((E, '15_19', 5, 4), (F, '26_5', 17, 13), 850, 420, 15, -1, 1, ((8, '26_6'),), (4, -40, 0.), 0))[n]
    S.cam.r = (6, -8, 10, -5)[n]
    S.cam.z = kf(k, (0, 1.14), (4, 1., 'out'), (12, 1.04, 'lin'))
    ciel_seul(S, (90 * sens, 0) if n < 3 else (0, 60), x0=1300 * n)
    coup(S, k, A, V, X, Y, e, sens, suite, v, versV=vv, tient=4, r=(430, 380, 460, 480)[n], var=n, A_=30, rv=rv, dirn=-90 if n == 3 else None)


@M.plan(2, sons=[(0, 'dash', .5), (4, 'dbz/charge/charge_montee_03', .6), (16, 'cri', 1.1)])
def c18_contre_jour(S):
    """Tout en haut, à contre-jour : les deux poings levés ; le faux Evan monte droit dessous."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.08, 'in2'))
    S.cam.r = kf(t, (0, 5), (S.n, -2))
    S.fond('ciel', 900 + 3 * t, -330, 1.2, p=.2)
    S.lumiere(960, 330, 900, (255, 236, 190), 1., 'halo')
    S.lumiere(960, 330, 230, BLANC, 1., 'boule')
    S.rayons(960, 330, 18, (255, 244, 210), .5, r0=210, ep=34, pas=4)
    S.fond('nuages_pres', 14 * t, 760, p=.9)
    y = kf(t, (0, 760), (12, 455, 'out'), (24, 462, 'lin'), (S.n, 520, 'in2'))
    X, Y = point(EN, 'marteau1', 20, 7, 1080, y, 13, -1)
    if t > 8:                                                    # la lumière se ramasse dans les poings
        S.lumiere(X, Y, 190 + 8 * (t - 8), (255, 150, 50), .9)
    arme = kf(t, (12, 0), (20, 12, 'out'), (S.n - 4, 14), (S.n, 6, 'in2'))    # il s'arme en arrière, puis bascule
    S.perso(EN, 'marteau1', 1080, y, 13, vers=-1, rot=arme, lum=kf(t, (0, .32), (S.n, .5)), contour=(255, 236, 190))
    if t > 12:
        S.lumiere(*point(EN, 'marteau1', 20, 7, 1080, y, 13, -1, arme), 60 + 5 * (t - 12), (255, 170, 70), .8, 'halo')
    xf, yf, e = kf(t, (0, 660), (S.n, 700)), kf(t, (0, 1240), (11, 900, 'out'), (S.n, 750)), kf(t, (0, 10), (S.n, 13.5))
    S.cone(xf - 30, yf + 900, xf, yf + 40, 10, 150, CYAN, .6)
    S.perso(F, '26_6', xf, yf, e, vers=1, rot=-6 + .4 * t, lum=.7, contour=(255, 236, 190))
    if t > S.n - 4:
        S.secoue(2, 10, 14)


@M.plan(1.5, sons=[(3, 'mega', 1.2), (3, 'mal', .8), (11, 'dash', .8)])
def c19_marteau_poings(S):
    """Les deux poings dans le ventre : il se casse en V et repart vers le sol."""
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 3:
        return S.noir_trace(1100, -200, 830, 610, var=9, etoile=t == 2, ep=330)
    k = t - 3
    S.cam.z = kf(k, (0, 1.1), (4, 1., 'out'), (7, 1.), (20, .8))
    S.cam.y = kf(k, (0, 505), (7, 505), (20, 740))                         # la caméra recule et descend avec lui : il ne sort pas du cadre
    S.cam.r = 8
    ciel_suivi(S, 8 * k)
    S.lignes(18, 90, 260, .5 * clamp(1 - k / 12))
    X, Y, e = 830, 610 + 3 * min(k, 8), 16.5
    impact_fort(S, k, X, Y, 'feu', r=560, tenu=9, dirn=90)
    q = max(0, k - 7)                                            # il part droit vers le bas
    x, y = plante(F, '10_3', 18, 12, X, Y, e, 1)
    y += 8 * q ** 1.66
    if q:
        S.cone(x + 20, y - 1100, x, y - 60, 20, 200, CYAN, .8)
    S.perso(F, '10_3' if k < 9 else '10_2', x, y, e, vers=1, sy=.88 if k < 4 else 1.)
    if k < 13:                                                   # le choc ; la traînée s'efface ; les poings finissent de s'enfoncer
        i, px, py = ('marteau2', 10, 31) if k < 4 else ('marteau4', 10, 31) if k < 9 else ('plonge2', 10, 28)
        S.perso(EN, i, *plante(EN, i, px, py, X, Y + 14 * max(0, k - 8), e, -1), e, vers=-1)
    else:                                                        # le poing déjà ramené en arrière, il plonge derrière lui
        x, y = kf(k, (13, 1110), (20, 1080)), kf(k, (13, 440), (20, 640, 'in2'))
        S.cone(x + 60, y - 1100, x + 20, y - 100, 20, 200, ORANGE, .8 * clamp((k - 13) / 3))
        S.perso(E, boucle(ARME_E, t, 2), x, y, e, vers=-1, rot=kf(k, (13, 4), (20, -10)))
    impact_devant(S, k, X, Y, 250, A=44)


ARME_E = ids('erzo', '6_3', '6_5')                 # en l'air, le poing ramené en arrière, les mèches qui battent


def ciel_suivi(S, d=0.):
    """Le ciel de decor(), mais qui défile aussi quand la caméra monte ou descend."""
    rg = alea(S.g, 'lieu')
    off, _, z, c = rg.uniform(0, 5200) + d, rg.uniform(650, 740), rg.uniform(1.5, 1.85), S.cam
    S.cam = Cam(960, c.y, 1 + (z - 1) * .5 + (c.z - 1) * .5, c.r)
    ciel_seul(S, x0=off, ny=rg.uniform(560, 760))
    S.cam = c
    S.assombrit(.9)


@M.plan(3, sons=[(0, 'dash', 1.1), (22, 'coup', .8), (24, 'dash', 1.), (30, 'cri', 1.), (40, 'coup', 1.)])
def c20_chute(S):
    """Piqué : les poings armés, Erzo le rattrape et lui plante le poing dans le ventre ; vu de dessus, il l'enfonce,
    relève les deux poings et le martèle encore jusqu'au sol."""
    t = S.t
    if t < 24:
        S.cam.r = 8
        ciel_seul(S, (0, 130), x0=700)
        S.lignes(26, 90, 300, .55)
        e, h = 12.5, 22
        X, Y = 850, 700 + 10 * math.sin(t * .7)
        # lui : il tombe sur le dos, mou ; le coup le replie d'un seul coup
        i, px, py = ('10_2', 16, 13) if t < 4 else ('53_3', 17, 14) if t < 12 else ('53_7', 17, 14) if t < h else ('10_3', 18, 12)
        rf = 8 * math.sin(t * .45) if 4 <= t < h else 0.
        xf, yf = plante(F, i, px, py, X, Y, e, 1, rf)
        S.cone(xf + 120, yf - 1300, xf, yf - 70, 20, 200, CYAN, .85)
        if t < h - 2:                                            # il descend sur lui, se cambre…
            xe, ye = kf(t, (0, 1460), (10, 1290, 'out'), (19, 1270)), kf(t, (0, -40), (10, 400, 'out'), (13, 400), (19, 330))
            cE, iE = (E, boucle(ARME_E, t, 2)) if t < 13 else (EN, 'marteau1')
            re, et = kf(t, (0, -16), (12, -8), (13, -6), (19, 10)), None
        else:                                                    # … et le poing tombe, en deux images
            cE, iE, re = EN, 'plonge1', 0.
            et = (62, (1.28, 1.16)[t - h + 2]) if t < h else None
            d = (1., .42, 0.)[min(t - h + 2, 2)]
            xe, ye = plante(EN, iE, 5, 35, X + 190 * d, Y - 180 * d, e, -1)
        S.cone(xe + 170, ye - 1200, xe + 40, ye - 60, 20, 170, ORANGE, .85)
        S.perso(F, i, xf, yf, e, vers=1, rot=rf, sy=.9 if t == h else 1.)
        S.perso(cE, iE, xe, ye, e, vers=-1, rot=re, etire=et, flou=(-34, 44) if et else None)
        if t >= h:
            S.eclat(X, Y, 260, t - h, 'feu', 1, 9)
            impact_devant(S, t - h, X, Y, 130, A=18)
        return
    k = t - 24
    S.cam.r = kf(k, (0, -20), (24, 6))
    S.cam.z = kf(k, (0, .62), (24, 2.6, 'in2'))
    S.fond('sol_dessus', 1400, -1100, 1.6, p=1.)
    S.ton((.72, .68, .74))
    S.cam.z, S.cam.r = 1., 0
    S.concentration(960, 540, 90, 440, .9)
    e, rot = kf(k, (0, 14), (24, 8)), kf(k, (0, -10), (24, 8))
    X, Y = 910 + 5 * (-1) ** t, 640
    S.ombre(960, 700, 60 + 130 * k / 24, .55)
    leve = 7 <= k < 16                                           # le deuxième coup tombe sur le temps (image 40 du plan)
    i, px, py = ('10_2', 16, 13) if leve else ('10_3', 18, 12)
    xf, yf = plante(F, i, px, py, X, Y, e, 1, rot)
    if leve:
        iE = 'marteau1'
        xe, ye = plante(EN, iE, 12, 51, X + 7 * e, Y + 5 * e - kf(k, (7, 0), (10, 2.5 * e, 'out'), (15, 3 * e)), e, -1, rot)
    else:
        iE = 'plonge2'
        xe, ye = plante(EN, iE, 8, 30, X, Y, e, -1, rot)
    S.cone(xe + 620, -300, xe + 3 * e, ye - 3 * e, 330, 12 * e, CYAN, .7)
    if k >= 16:
        S.eclat(X, Y, 230, k - 16, 'feu', 5, 8)
    S.perso(F, i, xf, yf, e, vers=1, rot=rot)
    S.perso(EN, iE, xe, ye, e, vers=-1, rot=rot)
    if leve:
        S.lumiere(*point(EN, iE, 20, 7, xe, ye, e, -1, rot), 7 * e, (255, 170, 60), .6 + .2 * (t % 2))
    else:
        S.lumiere(X, Y, 11 * e, (255, 170, 60), .5 + .2 * (t % 2))
    if k >= 16:
        impact_devant(S, k - 16, X, Y, 130, 3, A=22)


@M.plan(3.5, sons=[(0, 'explose', 1.3), (0, 'mega', 1.), (6, 'grondement', 1.), (18, 'gravats', 1.), (30, 'verre_gros', .6)])
def c21_impact_sol(S):
    """Le choc au sol : noir et blanc, puis l'onde qui passe devant l'école."""
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 4:                                                    # trois images : le poing, le corps plié, un liseré blanc entre les deux
        def f():
            S.im[:] = 0
            q = [((960 - 420 - 200 * t) * S.R, 0), ((960 + 420 + 200 * t) * S.R, 0), ((960 + 130 + 60 * t) * S.R, S.H), ((960 - 130 - 60 * t) * S.R, S.H)]
            cv2.fillPoly(S.im, [np.round(q).astype(np.int32)], (255, 255, 255), cv2.LINE_AA)
            S.cam = Cam()
            X, Y, e = 940, 700, 11
            S.perso(F, '10_3', *plante(F, '10_3', 18, 12, X, Y, e, 1), e, vers=1, plat=NOIR, contour=BLANC)
            S.perso(EN, 'plonge2', *plante(EN, 'plonge2', 8, 30, X, Y - 10, e, -1), e, vers=-1, plat=NOIR, contour=BLANC)
        S.remplace = f
        return
    k = t - 4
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
