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


def comme(S, g, f, *a, **k):
    """Dessine avec la graine d'un autre plan : exactement le même lieu, les mêmes fissures, d'un plan à l'autre."""
    g0, S.g = S.g, g
    f(*a, **k)
    S.g = g0


def fond_comme(S, g, k, vers, ejec, d0=0.):
    """Fond d'un coup (pour `frappe`) pris au même endroit que le plan g : même glissement que celui de base.frappe, décalé de d0."""
    q = max(0., k - 5)

    def f(S, X, Y):
        comme(S, g, decor, S, d=d0 + vers * 11 * q ** 1.45 * ejec / 6 + .8 * (S.cam.x - 960), v=26 * clamp((k - 6) / 4) * ejec / 6)
    return f


def tenu_en(c, i, col, lig, X, Y, e, vers, rot=0.):
    """Centre à donner à `perso` pour que le pixel (col, lig) du dessin tombe en (X, Y), le perso étant penché de `rot` degrés :
    il pivote autour du point où on le tient (ou du point où on le frappe), pas autour de son ventre."""
    cx, _, cy = corps(c, i)
    s, r = 1 if vers == compo.SENS.get(c, 1) else -1, math.radians(rot)
    dx, dy = (col + 1.5 - cx) * s * e, (lig + 1.5 - cy) * e
    return X - (dx * math.cos(r) - dy * math.sin(r)), Y - (dx * math.sin(r) + dy * math.cos(r))


ECOLE_D = 'd12_paume'                                # d8 à d12 : une seule et même place, devant l'école


@M.plan(2, sons=[(0, 'dbz/sol/grondement_01', .5), (6, 'dbz/divers/craquement_01', .9), (14, 'verre', .7), (22, 'verre', 1.), (24, 'dbz/divers/tonal_court_02', .7)])
def d1_masque_craque(S):
    """Même cratère, on se rapproche : le visage du vaincu se fend, une lumière verte sort des fentes. Erzo recule d'un bond."""
    t = S.t
    X, Y = 960, 800                                  # comme à la fin de c21
    S.cam.z = kf(t, (0, 1.75), (S.n, 2.6, 's'))
    S.cam.x, S.cam.y = kf(t, (0, 1030), (S.n, 1018)), kf(t, (0, 775), (S.n, 752))
    S.cam.r = kf(t, (0, 0), (S.n, -2))
    cour(S, 560)
    comme(S, 'c21_impact_sol', S.fissures, X, Y + 40, 900, 9, 18, 14, plat=.26)
    S.objet('cratere', X, Y + 50, .62, 'c', sy=.34)
    nuit(S, .6 * t / S.n)
    g = kf(t, (4, 0), (10, .4, 'out'), (14, .4), (18, .75, 'out'), (22, .75), (S.n, 1.2, 'out'))
    ch = [k for k in (4, 14, 22) if 0 <= t - k < 4]          # à chaque craquement il se cabre
    xf, yf = X - 30, Y + 66
    xe = kf(t, (14, X + 190), (21, X + 262, 'out'))
    S.lumiere(xf - 10, yf - 90, 420, VERT, .5 * g, 'halo')
    S.perso(E, '11_22' if t < 14 else '5_16' if t < 20 else '0_9', xe, Y + (30 if t < 14 else 36), 7.5, vers=-1, anc='p')
    if 14 <= t < 30:
        S.fumee(X + 150, Y + 36, 40, t - 14, 16, n=8, var=5, plat=.6)
    S.perso(F, '53_8' if ch else '53_9', xf, yf - (8 if ch else 0), 7, vers=1, anc='p')
    if g > 0:
        x, y = (xf - 22, yf - 118) if ch else (xf - 20, yf - 84)           # le front, dans les deux images
        for ep, c in ((8, (20, 190, 60)), (4.5, (160, 255, 150)), (2, (255, 255, 240))):
            S.fissures(x, y, 100, 4, 9, ep, g=g, coul=c)
        S.lumiere(x, y, 130 * g, VERT, .5 * g + .12 * (t % 2), 'halo')
    if t >= 15:
        S.debris(xf - 20, yf - 90, t - 14, 9, 6, var=3, coul=((20, 70, 200), (60, 130, 240), (10, 40, 140)), g=.7, taille=(5, 12))
    if t >= 24:
        S.ting(xf - 20, yf - 84, kf(t, (24, 40), (28, 210, 'out')), VERT, 1.)
    S.secoue(min(t - k for k in ch) if ch else 99, 12, 5)


@M.plan(2, sons=[(0, 'explose', 1.1), (0, 'verre_gros', 1.), (4, 'dbz/aura/aura_electrique_01', .8)])
def d2_eclosion(S):
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 5:
        return S.silhouettes([(TG, '5_14', 960, 640, 10, 1, 0), (EN, 'garde2', 1190 + 14 * t, 742, 10, -1, 0)], x=960, larg=(200 + 60 * t, 300 + 190 * t), sol=900, cone=(200, 255, 200))
    k = t - 5
    S.cam.z = kf(k, (0, 1.3), (8, 1., 'out'), (30, 1.05))
    cour(S, 560)
    nuit(S, .6 + .4 * clamp(k / 8))
    X, Y = 960, 690
    S.rayons(X, Y, 26, (150, 255, 160), .55, r0=300)
    S.objet('cratere', X, 880, .8, 'c', sy=.32, teinte=((10, 40, 30), .35, .8))
    aura_t(S, X, Y - 20, 1.05 + .5 * clamp(1 - k / 6))
    S.eclairs(X, Y, 620, VERT, 6)

    def xe(k):
        return kf(k, (0, 1240), (13, 1570, 'out'))
    for j in range(4):                               # il laboure le sol : la poussière reste où elle est née
        S.fumee(xe(3 * j) - 70, 904, 62 + 6 * j, k - 3 * j, 20, var=j, n=9, plat=.6)
    c, i = (EN, 'garde2') if k < 13 else (EN, 'garde1') if k < 19 else (E, '0_9')
    S.perso(c, i, xe(k) + (2 * (-1) ** k if k < 16 else 0), 916, 10, vers=-1, anc='p', ombre=918)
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
    """Il s'efface. Gros plan d'Erzo : un trait vert lui passe dans le dos, il se retourne."""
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
        decor(S, z=2.1, flou=11, lum=.85)
        x1 = -300 + 640 * k                          # de gauche à droite, derrière lui
        S.cone(x1 - 1700, 470, x1, 430, 30, 210, VERT, .9)
        c, i, v = (E, '0_9', -1) if k < 3 else (E, '5_0', -1) if k < 5 else (E, '1_12', 1)
        S.perso(c, i, 960 + (0 if k < 5 else 30), 640, 31, vers=v)
        S.zfin = 1 + .012 * k


@M.plan(1.5, sons=[(3, 'gros', 1.), (3, 'aie', .7), (0, 'souffle', .8)])
def d5_fauche(S):
    """Il était bien derrière : balayage au ras du sol. Premier principe, lui enlever ses appuis.
    Tango garde sa botte d'appui plantée dans l'allée ; la semelle prend Erzo aux chaussures et l'envoie en l'air."""
    t = S.t
    e, sol, xa = 17, 940, 1160
    S.cam.r = -4
    if t < 3:
        decor(S)
        S.perso(E, '1_12', 700, sol, e, vers=1, anc='p', ombre=sol)
        S.ombre(1160 + (2020 - 1160) * (1 - _e(t / 3, 'in2')), sol, 15 * e)
        elan(S, t, 3, TN, 'balayage1', 2020, xa, pieds(TN, 'balayage1', sol, e), e, -1, VERT, k=1.25)
        return
    k = t - 3
    xs = xa + .6 * min(k, 6)                         # sa botte d'appui (colonne 18 des deux dessins) ne bouge plus
    it = 'balayage2' if k < 11 else 'balayage1'      # la jambe passée, il la ramène sous lui, prêt à repartir
    xt = xs + (corps(TN, it)[0] - corps(TN, 'balayage2')[0]) * e
    yt = pieds(TN, it, sol, e)
    fx, fy = repere(TN, 'balayage2', 'frappe', -1)
    X, Y = xs + fx * e, pieds(TN, 'balayage2', sol, e) + fy * e
    q = max(0., k - 4)
    ej = 3. * q ** 1.45
    xc, yc = X - 2. * min(k, 4) - ej, Y - 13. * q ** 1.08            # sa chaussure du bas, d'abord collée à la botte, puis soulevée
    rot = kf(k, (0, 24), (4, 24), (21, 3, 'lin'))
    xv, yv = tenu_en(EN, 'balaye1', 3, 29, xc, yc, e, 1, rot)
    S.cam.z = kf(k, (0, 1.14), (4, 1., 'out'), (30, 1.06, 'lin'))
    S.cam.x -= .55 * ej
    cadre(S, (TN, 'balayage2', xs, pieds(TN, 'balayage2', sol, e), e, -1), (EN, 'balaye1', xv, yv, e, 1), marge=44)
    decor(S, d=-4.6 * max(0., k - 5) ** 1.45 + .8 * (S.cam.x - 960), v=11 * clamp((k - 6) / 4))
    impact_fort(S, k, X, Y, 'vert', r=400, tenu=8)
    S.fumee(X - 60, sol - 4, 120, k - 1, 20, n=12, plat=.45, var=5, dirn=180)
    tr, g = 5 * (-1) ** k * clamp(1 - k / 6), kf(k, (0, 1.1), (3, 1., 'out'))
    for n in (2, 1):
        if q > 1:
            S.perso(EN, 'balaye1', xv + n * .3 * ej, yv + n * 5, e, vers=1, rot=rot, al=.24 / n)
    S.perso(EN, 'balaye1', xv + tr, yv, e, vers=1, rot=rot, sx=2 - g, sy=g, ombre=sol)
    S.perso(TN, it, xt, yt, e, vers=-1, ombre=sol)
    impact_devant(S, k, X, Y, 220, 0, (190, 255, 170), A=26)


@M.plan(1, sons=[(2, 'gros', 1.1), (3, 'mal', .6)])
def d6_pied_ventre(S):
    """Il n'a pas touché terre que le pied le reprend."""
    t = S.t
    d0 = -330.                                       # là où le glissement de d5 s'arrête
    if t < 2:
        S.cam.r = 6
        comme(S, 'd5_fauche', decor, S, d=d0)
        S.perso(EN, 'balaye1', 440 + 40 * t, 580 + 20 * t, 17.3, vers=1, rot=2 - 2 * t, ombre=1010)     # il plane encore, là où d5 l'a laissé
        return elan(S, t, 2, T, '10_5', 1900, 1120, 700, 18, -1, VERT)
    frappe(S, t - 2, T, '10_7', EN, 'ventre1', 1090, 700, 18, -1, fond_comme(S, 'd5_fauche', t - 2, -1, 7, d0), 'vert', prof=8, dy=-1, roul=6, tenu=9, etin=(190, 255, 170), ejec=7, z=((0, 1.05), (4, .88, 'out'), (30, .92, 'lin')))


@M.plan(1, sons=[(0, 'dash', 1.), (10, 'dash', .8)])
def d7_le_double(S):
    """Erzo vole ; Tango court plus vite que lui, passe dessous et le dépasse. Erzo se retourne en l'air et le voit."""
    t = S.t
    S.cam.r = 4
    courseN(S, 120, hor=660, sens=-1)
    S.fond('buisson_flou2', -260 * t, 700, 1., p=1.4, al=.9)
    x, y = 800 - 10 * math.sin(t * .5), 480
    S.cone(x + 1200, y - 40, x, y, 10, 120, ORANGE, .55)
    if t < 7:
        S.perso(EN, 'projete1' if t % 6 < 3 else 'projete2', x, y, 9.5, vers=1)
    elif t < 11:
        S.perso(EN, 'flotte1' if t < 9 else 'flotte2', x, y, 9.5, vers=1, rot=-10)
    else:
        S.perso(EN, 'dos1', x, y, 9.5, vers=-1, rot=-14)
    xt = kf(t, (0, 2120), (S.n, 160, 's'))
    for j in (3, 2, 1):
        S.perso(T, COURSE_T[(t // 2 - j) % 6], xt + 110 * j, 780, 9.5, vers=-1, al=.5 - .12 * j, teinte=(VERT, .6))
    S.cone(xt + 1100, 790, xt, 780, 20, 170, VERT, .85)
    S.perso(T, boucle(COURSE_T, t, 2), xt, 780, 9.5, vers=-1)


@M.plan(1, sons=[(0, 'souffle', .8), (4, 'mega', .8), (4, 'aie', .7)])
def d8_talon(S):
    """Tango l'attend devant, déjà en l'air, la jambe levée : le talon tombe sur le crâne d'Erzo qui arrive tête la première."""
    t = S.t
    e, xa, ya = 17, 720, 470
    xv, yv, X, Y = contact(TN, 'talon2', xa, ya, e, 1, EN, 'nuque1', -1)
    sol = yv + (33 - 18) * e
    if t < 4:
        S.cam.r = 5
        S.cam.z = 1.1
        cadre(S, (TN, 'talon1', xa - 8, ya - 46, e, 1), (EN, 'nuque1', xv + 60, yv, e, -1), marge=36)
        comme(S, ECOLE_D, decor, S, d=.8 * (S.cam.x - 960))
        x = kf(t, (0, xv + 760), (4, xv + 60, 'lin'))
        S.cone(x + 1300, yv - 150, x + 60, yv - 60, 20, 200, ORANGE, .6)
        S.perso(EN, 'dos1', x, yv - 60 + 8 * t, e, vers=-1, rot=-12, ombre=sol)
        S.perso(TN, 'talon1', xa - 8 + 2 * t, ya - 46 + 6 * t, e, vers=1, ombre=sol)
        return
    frappe(S, t - 4, TN, 'talon2', EN, 'nuque1', xa, ya, e, 1, fond_comme(S, ECOLE_D, t - 4, 1, 0.), 'vert', roul=3.5, tenu=8, r=480, etin=(190, 255, 170), A_=36, dy=5., dv=.6, da=.4, ejec=0., R=210, ombre=sol,
           z=((0, .89), (4, .87, 'out'), (30, .93, 'lin')))


@M.plan(2, sons=[(0, 'coup', 1.), (8, 'gros', .8), (16, 'coup', 1.), (24, 'gros', 1.), (8, 'aie', .5), (27, 'sol', .8)])
def d9_quatre_coups(S):
    """Quatre coups, quatre angles : direct en pleine figure (la tête part en arrière), coude à la tempe (elle part de côté),
    pied sous le menton (elle remonte), puis le bras qui le rabat au sol."""
    t = S.t
    e = 18
    if t < 22:
        n, k = min(2, t // 8), t - 8 * min(2, t // 8)
        c, A, V, xa, ya, r, roul, ra = ((T, '7_2', 'erzo:16_17' if k < 4 else 'erzo:16_18', 560, 610, 380, -7, 0), (TN, 'coude1', 'joue1' if k < 4 else 'joue2', 640, 650, 430, 4, 0),
                                        (T, '7_7', 'tete_arriere1', 640, 640, 430, -4, -24))[n]
        S.cam.r = roul
        yv = ya + (pointe(c, A, 'avant', 1)[1] + 5) * 17 if n == 0 else None
        frappe(S, k, c, A, EN, V, xa, ya, (17, 19, 18)[n], 1, fond_comme(S, ECOLE_D, k, 1, 3.), 'vert', roul=0, tenu=3, r=r, var=n, A_=26, dv=4, etin=(200, 255, 170), ejec=3., ra=ra, yv=yv, dy=-6. if n == 2 else 0.)
        return
    k = t - 24                                       # il est encore en l'air, la tête en arrière : le bras s'abat
    sol = 930
    S.cam.r = 5
    comme(S, ECOLE_D, decor, S, d=30)
    xt, yt = 700 + 5 * min(k, 3), kf(k, (-2, sol - 170), (0, sol - 150), (4, sol, 'in2'))
    X, Y = xt + 15 * e, yt - 27 * e                  # bout du bras au moment du contact
    xv = X + 4 * e
    if k >= 3:
        for j in range(3):
            S.fumee(xv - 150 + 190 * j, sol - 6, 120, k - 3, 20, var=j, n=11, plat=.55)
        S.fissures(xv, sol, 420, 3, 12, 10, plat=.24, g=clamp((k - 2) / 3))
    if k < 3:
        if k >= 0:
            impact_fort(S, k, X, Y, 'vert', r=430, var=3, tenu=3)
        S.perso(EN, 'tete_arriere2', xv, Y + 6 * e + kf(k, (-2, 20), (0, 0), (3, 330, 'in2')), e, vers=-1, rot=6, flou=(0, 60) if k == 2 else None, ombre=sol)
    else:
        S.debris(xv + 60, sol - 30, k - 2, 16, 34, var=9, g=1.4, ouv=80, taille=(10, 34))
        S.perso(EN, 'ecrase1', xv + 80, sol + 8, e, vers=-1, anc='p', sy=1. if k > 3 else .9, ombre=sol)
    S.perso(T, '11_0' if k < 0 else '11_1' if k < 2 else '11_2', xt, yt, e, vers=1, anc='p', ombre=sol)
    if k >= 0:
        impact_devant(S, k, X, Y, 230, 3, (200, 255, 170), A=20)
    if k >= 3:
        S.secoue(k - 3, 40, 10)


@M.plan(2, sons=[(5, 'souffle', 1.), (13, 'souffle', 1.), (21, 'souffle', 1.1), (2, 'effort', .6), (19, 'effort', .6), (23, 'pop', .9)])
def d10_il_esquive(S):
    """Erzo se relève et répond : trois poings. Tango se cambre, s'accroupit, puis se retrouve debout sur le bras tendu, bras croisés."""
    t = S.t
    e, sol = 15, 930
    n = 0 if t < 11 else 1 if t < 19 else 2
    k = t - (5, 13, 21)[n]                           # images depuis que le poing est tendu (négatif : il arme)
    S.cam.r = (3, -4, 2)[n]
    pas = kf(t, (3, 0), (6, 150, 'out'), (11, 150), (14, 330, 'out'), (S.n, 330))        # il avance d'un pas à chaque poing
    comme(S, ECOLE_D, decor, S, d=-.6 * pas, v=22 if 0 <= k < 2 and n < 2 else 0)
    ie, rot = (('1_14', 7), ('9_18', 8), ('10_3', 0))[n]
    saut = 66 if n == 1 else 0                       # le deuxième poing part en bondissant
    cx, by, cy = corps(E, ie)
    pw = -pointe(E, ie, 'avant', -1)[0] * e          # du centre du corps au bout du poing
    xt0 = 700 - .55 * pas
    # le poing tendu manque Tango de peu : un vide net devant son menton, puis au-dessus de ses oreilles
    if n == 0:
        xt = xt0 + kf(k, (-2, 60), (1, 0, 'out'), (5, -10))              # il se cambre encore un peu, le poing reste en l'air
        ct, it, yt = (TN, 'esquive1', pieds(TN, 'esquive1', sol, e)) if k >= -1 else (TG, '12_4', pieds(TG, '12_4', sol, e))
        xe1 = xt0 + (bord(TN, 'esquive1', 1, -6, 1) + 6.) * e + pw
    elif n == 1:
        xt = xt0
        ct, it, yt = (TN, 'esquive2', pieds(TN, 'esquive2', sol + 62, e)) if k >= -1 else (TG, '12_4', pieds(TG, '12_4', sol, e))
        xe1 = xt - 2 * e + pw
    else:
        xe1 = xt0 + 40 + pw
        xt, ct, it, yt = xt0, TG, '12_4', pieds(TG, '12_4', sol, e)
    arme = k < 0
    xe = xe1 + (170 if arme else kf(k, (0, 110), (2, 0, 'out')))
    if t < 3:                                        # il se remet sur ses jambes
        im, ye, rot = '1_20' if t < 1 else '1_19', None, 0
    elif arme:
        im, rot = '1_13', 0
    else:
        im = ie
    ye = pieds(E, im, sol, e) - (saut * clamp(1.2 - .05 * k) if n == 1 and not arme else 0)
    hp = ye + (pointe(E, ie, 'avant', -1)[1] - 5.5) * e         # dessus du poing tendu
    perche = n == 2 and k >= 2
    if perche:
        plie = kf(k, (2, 16), (5, 0, 'out'))         # le bras plie un peu sous son poids
        ye += plie * .4
        ct, it, xt, yt = TG, '10_0', xe - pw + 4.5 * e, hp + plie - (corps(TG, '10_0')[1] - corps(TG, '10_0')[2]) * e + 2.8 * e
    S.cam.x = 960 - .1 * pas
    if n == 2:
        S.cam.z, S.cam.y = kf(k, (-2, 1.), (4, .93, 'out')), kf(k, (-2, 540), (4, 455, 'out'))
        for j in range(4):
            if 0 <= k - j < 5:                       # la traînée : de sa place au sommet du bras
                S.cone(xt0, sol - 120, xt0 + 30, hp - 260, 30, 190, VERT, .5 * (1 - k / 6))
    S.perso(E, im, xe, ye, e, vers=-1, rot=rot, etire=(0, kf(k, (0, 1.22), (3, 1.))) if not arme and t >= 3 and not perche else None, ombre=sol)
    if n == 2 and 0 <= k < 2:                        # il n'est déjà plus là : une silhouette s'efface sous le poing
        S.perso(TG, '12_4', xt0 - 60, pieds(TG, '12_4', sol, e), e, vers=1, al=.5 - .25 * k, teinte=(VERT, .8))
    else:
        if n < 2 and 0 <= k < 5:
            for j in (3, 2, 1):
                S.perso(ct, it, xt + (30 * j if n == 0 else 0), yt - (0 if n == 0 else 34 * j), e, vers=1, al=.14 * (4 - j) * (1 - k / 5), teinte=(VERT, .6))
        S.perso(ct, it, xt, yt, e, vers=1, ombre=None if perche else sol + (62 if n == 1 and k >= -1 else 0))
    if 0 <= k < 5:
        py = hp + 5.5 * e
        S.cone(xe + 460, py + 30, xe - pw + 60, py, 10, 100, BLANC, .5 * (1 - k / 5), 0)


@M.plan(1.5, sons=[(2, 'claque', 1.2), (2, 'bloc', 1.), (8, 'dbz/sol/grondement_03', .5)])
def d11_main_ouverte(S):
    """Le quatrième, il l'arrête dans sa paume, l'autre main à la hanche."""
    t = S.t
    k = t - 2
    e, xe, ye = 18, 1330, 640
    S.cam.r = -3
    S.cam.z = kf(k, (0, 1.18), (4, 1., 'out'), (24, 1.06, 'lin'))
    xv, yv, X, Y = contact(E, '1_14', xe, ye, e, -1, TN, 'attrape_poing1', 1, rot=7)
    cadre(S, (TN, 'attrape_poing1', xv, yv, e, 1), (E, '1_14', xe, ye, e, -1))
    comme(S, ECOLE_D, decor, S)
    if 0 <= k < 14:
        S.onde(X, Y, 100 + 90 * k, .7 * (1 - k / 14))
    if k >= 0:
        S.eclat(X, Y, 250, k, 'vert', 1, 8)
    S.perso(TN, 'attrape_poing1', xv, yv, e, vers=1)
    S.perso(E, '1_14' if t >= 2 else '1_13', xe + 60 * max(0, 2 - t) + 3 * (t % 2), ye, e, vers=-1, rot=7 if t >= 2 else 0)
    if k >= 0:
        impact_devant(S, k, X, Y, 170, A=24)


@M.plan(1.5, sons=[(5, 'mega', 1.), (5, 'mal', .8), (6, 'dbz/explosion/explosion_petite_03', .8)])
def d12_paume(S):
    """Il ne lâche pas le poing. L'autre paume, à bout portant, dans le ventre : la décharge verte lui traverse le dos."""
    t = S.t
    e = 18
    if t < 5:
        S.cam.r = -3 + 1.4 * t
        S.cam.z = 1.02 + .03 * t
        xe, ye = 1330, 640
        px, py = pointe(E, '1_15', 'avant', -1)
        r = math.radians(-5)
        X, Y = xe + (px * math.cos(r) - py * math.sin(r)) * e, ye + (px * math.sin(r) + py * math.cos(r)) * e
        qx, qy = pointe(TN, 'paume1', 'avant', 1)
        xt, yt = X - (qx - 4) * e, Y - qy * e
        cadre(S, (TN, 'paume1', xt, yt, e, 1), (E, '1_15', xe, ye, e, -1))
        comme(S, ECOLE_D, decor, S)
        S.perso(TN, 'paume1', xt, yt, e, vers=1)
        S.perso(E, '1_15', xe + 3 * (t % 2), ye, e, vers=-1, rot=-5)
        bx, by = xt - 15.5 * e, yt + 4 * e                       # la main ramenée en arrière se charge
        S.lumiere(bx, by, 130 + 30 * t, VERT, .9, 'halo')
        S.eclairs(bx, by, 160, VERT, 4)
        return
    k = t - 5
    X, Y = frappe(S, k, TN, 'paume2', EN, 'ventre1', 600, 650, 19, 1, fond_comme(S, ECOLE_D, k, 1, 7), 'vert', prof=8, dv=3., roul=6, tenu=12, r=560, etin=(200, 255, 170), A_=44, R=260, ejec=7)
    if k < 12:
        S.onde(X, Y, 160 + 110 * k, .8 * (1 - k / 12), (200, 255, 200))
        S.cone(X, Y, X + 1500, Y - 60, 60, 330, VERT, .7 * (1 - k / 12), 0)


@M.plan(3, sons=[(8, 'crash', 1.1), (22, 'crash', 1.1), (35, 'crash', 1.25), (22, 'verre_gros', .8), (35, 'verre_gros', .9), (0, 'dash', .8), (40, 'gravats', .8), (9, 'aie', .5), (36, 'mal', .6)])
def d13_trois_murs(S):
    """Erzo traverse un mur, puis un deuxième, puis un troisième : à chaque choc il se plie en deux, freiné, puis repart."""
    t = S.t
    v = 120
    H = (8, 22, 35)
    S.cam.r = -3
    for h in H:
        if t == h:
            return S.silhouettes([(EN, 'projete3', 960, 520, 10, -1, 0)], x=960, larg=(330, 520), sol=820)
    S.cam.z = kf(t, (0, 1.12), (30, 1.), (35, 1.05, 'in2'), (39, 1.38, 'out'), (S.n, 1.3))
    S.cam.x, S.cam.y = kf(t, (0, 960), (33, 960), (39, 1000)), kf(t, (0, 540), (33, 540), (39, 525))
    courseN(S, v, hor=670)
    x0, y = 960 + 40 * math.sin(t * .3), 520
    n = sum(t > h for h in H)
    q = t - H[n - 1] if n else 99                                     # images depuis le dernier mur
    x = x0 + (kf(q, (0, 0), (2, (-95, -125, -150)[n - 1], 'out'), (7, (-80, -100, -120)[n - 1]), (14, 0)) if n else -120 + 15 * min(t, 8))
    for i, h in enumerate(H):
        k = t - h
        xm = x0 + 60 - k * v * .9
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
    S.cone(x - 1500, y, x, y, 20, 210, VERT, .8 if q > 6 else .45)
    if q <= 7:                                                        # plié en deux par le choc
        S.perso(EN, 'projete3', x, y + 6 * math.sin(q * 2.), 10, vers=-1, rot=(-6, 8, -10)[n - 1] * (1 - q / 9), sx=kf(q, (1, .8), (4, 1., 'out')), sy=kf(q, (1, 1.12), (4, 1., 'out')))
    else:
        S.perso(EN, 'projete1' if t % 6 < 3 else 'projete2', x, y, 10, vers=-1, rot=(0, 5, -6, 7)[n], etire=(0, 1.1))


@M.plan(1.5, sons=[(0, 'gravats', .9), (4, 'pierre', 1.), (0, 'dbz/sol/fracas_01', .6), (22, 'effort', .9)])
def d14_griffe_le_sol(S):
    """Il plante ses doigts dans le sol pour s'arrêter : cinq sillons partent de sa main."""
    t = S.t
    arret = S.n - 6

    def D(q):                                        # chemin parcouru, en px d'écran à hauteur de ses mains
        return kf(q, (0, 0), (arret, 1900, 'out')) if q >= 0 else q * 300.
    d, v = D(t), D(t + 1) - D(t)
    S.cam.r = 6
    S.cam.z = 1.08
    x, y, hor, haut = kf(t, (0, 1010), (arret, 1130, 'out')), 905, 540, 760
    prof = haut / (y - hor)                          # px de sol pour un px d'écran, à ses pieds
    S.fond('ciel', 300, -500, p=.15)
    S.fond('ville', d * .1, base=560, p=.3)
    S.fond('arbres', d * .4, base=580, p=.5, ech=.7)
    S.sol(hor, d * prof, 0, haut=haut, lum=.8)
    if v > 12:                                       # le dallage file
        m = np.zeros(S.im.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.round([S.ecran(*q) for q in ((-600, hor + 6), (2600, hor + 6), (2600, 2600), (-600, 2600))]).astype(np.int32)], 255)
        S.im = np.where(m[..., None] > 0, cv2.blur(S.im, (max(1, int(min(90, v * .42) * S.R)) | 1, 1)), S.im)
    nuit(S)
    rg = alea('d14', 'cailloux')
    for j in range(34):                              # cailloux et éclats posés au sol : ils restent derrière lui
        yc = rg.uniform(610, 1060)
        pc = (yc - hor) / (y - hor)
        xc = (rg.uniform(0, 2600) - d * pc) % 2600 - 340
        a, b = rg.uniform(7, 17) * pc, rg.uniform(4, 8) * pc
        X, Y = S.ecran(xc, yc)
        c = (128, 142, 156) if j % 3 else (30, 38, 50)
        cv2.ellipse(S.im, (int(X), int(Y)), (int((a + min(60, v * .3) * pc) * S.R) + 1, int(b * S.R) + 1), 6, 0, 360, bgr(c), -1, cv2.LINE_AA)
    main = x - 128                                   # le bout de ses doigts
    for j in range(5):                               # cinq sillons fins, irréguliers, qui restent gravés dans le sol
        yj, x1 = y - 62 + 25 * j, main + (0, -16, -22, -14, 4)[j]
        P, w = [], (-d)
        u = x1
        while u > max(x1 - d, -260):
            m = (u + d) / 46.                        # position dans le sol : le dessin défile avec lui
            g = alea('sillon', j, int(m // 1))
            P.append((u, yj + g.uniform(-5, 5), g.uniform(3., 6.)))
            u -= 46
        for (xa, ya, wa), (xb, yb, _) in zip(P, P[1:]):
            A, B = S.ecran(xa, ya), S.ecran(xb, yb)
            cv2.line(S.im, tuple(map(int, A)), tuple(map(int, B)), bgr((44, 40, 50)), max(1, int(wa * 1.5 * S.R)), cv2.LINE_AA)
            A, B = S.ecran(xa, ya + wa + 1), S.ecran(xb, yb + wa + 1)
            cv2.line(S.im, tuple(map(int, A)), tuple(map(int, B)), bgr((150, 156, 160)), max(1, int(2 * S.R)), cv2.LINE_AA)
    for j in range(8):                               # chaque nuage reste là où ses doigts ont arraché le sol
        n = 2 * j
        if t >= n and n < arret:
            S.fumee(main - 30 - (d - D(n)), y - 24, 96 - 5 * j, t - n, 24, var=j, n=9, plat=.75)
    if t < arret:
        S.debris(main - 10, y - 10, t % 9, 8, 22, var=t // 9, dirn=-120, ouv=40, taille=(6, 20))
    i = '2_2' if t < arret else '1_20' if t < S.n - 2 else '1_19'
    S.perso(E, i, x, y + 30, 14, vers=-1, anc='p', ombre=y + 32)
    if t < arret:
        S.secoue(1 + t % 2, 9 * (1 - t / arret) + 2, 4)


@M.plan(2, sons=[(0, 'dash', .8), (6, 'souffle', 1.2), (10, 'mega', 1.2), (10, 'mal', .9), (11, 'dbz/explosion/explosion_petite_04', .7)])
def d15_faux_noire(S):
    """Erzo se redresse, trop tard. Le grand coup de pied retourné : Tango pivote de dos, la botte fauche à hauteur de tête."""
    t = S.t
    h, e = 10, 19
    if t < h:
        S.cam.r = kf(t, (0, 0), (h, 5))
        S.cam.z = kf(t, (0, .98), (h, 1.08))
        decor(S, d=4 * t)
        x = kf(t, (0, -300), (h - 3, 560, 'in2'), (h, 640))
        S.cone(x - 1500, 420, x, 560, 20, 260, VERT, .7) if t < h - 2 else None
        i = '1_19' if t < 4 else '1_18' if t < 6 else '0_9'
        S.perso(E, i, 1330 - 6 * t, pieds(E, i, 985, e), e, vers=-1, ombre=985)
        if t < 5:                                    # il arrive en courant, puis pivote sur sa jambe d'appui
            c = COURSE_T[(t // 2) % 6]
            S.perso(T, c, x, pieds(T, c, 985, e), e, vers=1, ombre=985, flou=(50, 0))
        else:
            S.perso(TN, 'tournant1', x, pieds(TN, 'tournant1', 985, e), e, vers=1, ombre=985)
        return
    k = t - h
    frappe(S, k, TN, 'tournant2', EN, 'joue1', 680, 625, e, 1, fond_comme(S, S.g, k, 1, 6.5, 40), 'vert', roul=-5, tenu=14, r=600, etin=(200, 255, 170), A_=46, R=270, ejec=6.5, z=((0, 1.05), (4, .93, 'out'), (30, .97)))


@M.plan(3, sons=[(0, 'corps', 1.), (0, 'gravats', .5), (6, 'voix/combat_hommes/effort_tension_homme_01', .7), (10, 'ambiance/vent/vent_parc_01', .5)])
def d16_a_genoux(S):
    """Le silence retombe. Erzo à genoux ; Tango marche jusqu'à lui, sans se presser, et tend la main vers son cou."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (30, 1.08), (S.n, 1.42, 's'))
    S.cam.x, S.cam.y = kf(t, (0, 960), (26, 1000), (S.n, 1240, 's')), kf(t, (0, 540), (26, 550), (S.n, 690, 's'))
    S.cam.r = 2
    cour(S, 500, ox=-t * 1.)
    nuit(S)
    S.fumee(1440, 884, 120, t, 24, n=12, var=2, plat=.5)
    xe, sol, e = 1430, 890, 10
    S.perso(EN, 'a_genoux1' if t < 26 else 'a_genoux2', xe, sol + (2 if t % 20 < 10 else 0), e, vers=-1, anc='p', ombre=sol + 2)
    n = 39
    x1 = xe - 268
    if t < n:
        x = kf(t, (0, 330), (n, x1, 'lin'))
        S.perso(TG, boucle(ids('tango', '4_0', '4_7'), t, 3), x, sol, e, vers=1, anc='p', ombre=sol + 2, lueur=(VERT, 12, .5))
    else:
        i = '1_6' if t < n + 3 else '1_7'
        S.perso(TG, i, x1 + kf(t, (n, 0), (S.n, 22, 'out')), sol, e, vers=1, anc='p', ombre=sol + 2, lueur=(VERT, 12, .5))
    S.fond('feuilles_flou', 300 - t * 7, -470, 1., p=1.3)


@M.plan(5, sons=[(0, 'voix/film2/chronox_v2_7', 1.1), (9, 'dbz/sol/grondement_02', .65), (15, 'cailloux', .8)])
def d17_les_pieds(S):
    """« T'as besoin d'avoir les pieds au sol, hein ? » Dans l'ordre : la main se referme sur le cou, les chaussures quittent
    le sol, et Erzo pend au bout de son bras, d'abord de près, puis en entier (c'est là que e1 le reprend)."""
    t = S.t

    def tenus(sol, e, xt, i, bas=0., rot=0., tr=0., ombre=True):
        """Tango debout, bras tendu ; Erzo pendu à sa main, qui se balance autour d'elle de `rot` degrés.
        bas = de combien de px les deux sont plus bas (il se penche pour l'attraper, jambes hors cadre)."""
        ya = pieds(TN, 'saisit1', sol, e) + bas
        fx, fy = repere(TN, 'saisit1', 'frappe', 1)
        X, Y = xt + fx * e, ya + fy * e
        xv, yv = tenu_en(EN, i, *planche(EN)[1]['r' + i]['touche'], X, Y, e, -1, rot)
        S.perso(EN, i, xv + tr, yv, e, vers=-1, rot=rot, ombre=sol if ombre else None)
        S.perso(TN, 'saisit1', xt, ya, e, vers=1, ombre=sol if ombre else None)
        return X, Y

    def force(k, *passages):
        """Il se débat : jambes serrées, puis un coup de pied dans le vide, à des moments irréguliers."""
        return 'souleve2' if any(a <= k < b for a, b in passages) else 'souleve1'
    if t < 8:                                        # la main se referme sur son cou et l'arrache du sol
        e = 30
        S.cam.r = kf(t, (0, -2), (8, 0))
        S.cam.z = kf(t, (0, 1.04), (8, 1.))
        decor(S, d=2 * t, flou=5, lum=.95)
        sol = 1080 + 5 * e                           # on les cadre à mi-jambes
        if t < 3:
            X, Y = 1050, sol - 17 * e                # son cou, juste sous le menton
            xe, ye = tenu_en(EN, 'a_genoux2', 15, 12, X, Y, e, -1)
            xt, yt = tenu_en(TG, '1_7', 29, 21, X - (46, 18, 0)[t], Y, e, 1)
            S.perso(EN, 'a_genoux2', xe, ye, e, vers=-1)
            S.perso(TG, '1_7', xt, yt, e, vers=1)
        else:
            k = t - 3
            X, Y = tenus(sol, e, 560, 'souleve1', bas=kf(k, (0, 8 * e), (4, 4.3 * e, 'out')), tr=3 * (t % 2), ombre=False)
            S.lumiere(X, Y, 380, VERT, .35 + .1 * (t % 2), 'halo')
            S.secoue(k, 14, 4)
    elif t < 32:
        k = t - 8
        S.cam.r = 3
        # au ras du sol : les bottes de Tango restent plantées, les chaussures d'Erzo quittent le sol, les cailloux montent avec lui
        S.fond('ciel', 500, -420, p=.15)
        S.fond('arbres', 500, base=760, ech=1.2, flou=17, p=.4)
        S.sol(700, 200, k * 2, haut=560, lum=.8)
        nuit(S)
        g, y0 = 50, 850
        up = kf(k, (0, 0), (1, 0), (14, 160, 's'), (24, 200))
        S.lumiere(960, 860, 700, VERT, .35 + .1 * (t % 2), 'halo', sy=.4)
        xe = 1370
        S.ombre(xe, y0 + 6, 330 - up * .5, .5)
        S.ombre(400, y0 + 6, 420, .5)
        r = 7 * math.sin(max(0, k - 1) * .5) * clamp(k / 9)              # il se balance, pendu à la main hors cadre…
        i = force(k, (12, 16), (20, 23))                                # …et ses jambes battent dans le vide
        q = planche(EN)[1]
        hx = xe + repere(EN, 'souleve1', 'touche', -1)[0] * g
        hy = y0 - up - (corps(EN, 'souleve1')[1] - q['rsouleve1']['touche'][1] - 1.5) * g
        xv, yv = tenu_en(EN, i, *q['r' + i]['touche'], hx, hy, g, -1, r)
        S.perso(EN, i, xv + 3 * (t % 2), yv, g, vers=-1, rot=r)
        S.perso(TN, 'saisit1', 330, y0 + 20, g, vers=1, anc='p')
        rg = alea('caillou')
        for j in range(16):
            X, dd = rg.uniform(80, 1840), rg.uniform(0, 9)
            S.bloc(X, 900 - max(0., k - dd) ** 1.55 * rg.uniform(4, 9), rg.uniform(10, 40), j + k * .1, j, lum=.62)
        S.secoue(1 + k % 2, 8, 6)
    elif t < 57:                                     # la réplique : leurs deux visages, lui au-dessus, qui étouffe
        k = t - 32
        e = 25
        S.cam.z = kf(k, (0, 1.), (25, 1.08, 'lin'))
        S.cam.r = kf(k, (0, -3), (25, 1))
        S.cam.y = 520
        decor(S, d=40 + 1.6 * k, flou=6, lum=.95)
        X, Y = tenus(1080 + 4.5 * e, e, 640, force(k, (6, 12), (19, 25)), bas=-1.2 * k, rot=3.5 * math.sin(k * .34), tr=2 * (t % 2), ombre=False)
        S.lumiere(X, Y, 360, VERT, .32 + .1 * (t % 2), 'halo')
    else:                                            # il le tient toujours, à bout de bras : e1 le reprend ici
        k = t - 57
        S.cam.z = kf(k, (0, .98), (24, 1.05, 'lin'))
        S.cam.r = kf(k, (0, 3), (24, 6))
        comme(S, 'e1_decolle', decor, S, flou=0, lum=.95)
        X, Y = tenus(880, 17, 760, force(k, (5, 10), (16, 21)), rot=4 * math.sin(k * .3 + 1), tr=2 * (t % 2))
        S.lumiere(X, Y, 220, VERT, .35 + .1 * (t % 2), 'halo')
    S.titre('Tango: T\'as besoin d\'avoir les pieds au sol, hein ?', TANGO_C)
