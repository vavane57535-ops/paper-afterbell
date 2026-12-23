"""Actes A (face à face) et B (le faux Evan attaque à toute vitesse) — temps 0 à 36."""
from .base import *

COURSE_F = ids('evan2', '17_0', '17_3')          # course à pleine vitesse (jambes en ruban rouge)
BOULE_F = ids('evan2', '21_5', '21_8')
COURSE_E = ids('erzo', '3_19', '4_1')
FOULEE_F = ids('evan2', '16_0', '16_7')          # la même course, jambes dessinées une à une (vue au ralenti)
_im, _b = compo.planche(F)                       # course 17_1 : un pixel rouge isolé traînait sous le ruban des jambes
_im[_b['r17_1']['y'] + 32, _b['r17_1']['x'] + 21] = 0


def voile(S, x, y, r, coul, al=1., sx=1., sy=1., rot=0.):
    """Halo de couleur qui COUVRE au lieu de s'ajouter : reste rouge même sur le blanc de l'œil."""
    g = np.zeros((512, 512, 4), np.uint8)
    g[..., :3], g[..., 3] = compo.bgr(coul), compo._tex('halo')
    S._pose(g, S.m() @ compo._T(x, y) @ compo._R(rot) @ compo._S(r * sx / 256., r * sy / 256.) @ compo._T(-256, -256), al, interp=cv2.INTER_LINEAR)


# =================================================================== A : 0-12
@M.plan(4, sons=[(56, 'souffle', .5)])
def a1_face_a_face(S):
    """Ils se jaugent : le faux Evan ouvre la main (« viens »), Erzo lève les poings. Un geste chacun, une seule fois."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n - 10, 1.16, 'lin'), (S.n, 2.1, 'in'))
    S.cam.x = kf(t, (0, 900), (S.n - 10, 990, 'lin'), (S.n, 560, 'in'))
    S.cam.y = kf(t, (0, 520), (S.n - 10, 560), (S.n, 690, 'in'))
    S.cam.r = kf(t, (0, -2.), (S.n, 1.5))
    cour(S, 560, ox=t * 1.2)
    S.perso(F, '1_0' if t < 9 else '5_3' if t < 12 else '5_1' if t < 27 else '5_2' if t < 30 else '5_3', 470, 860, 7.5, vers=1, anc='p', ombre=862)
    S.perso(E, '0_0' if t < 34 else '0_9' if t < 37 else '0_10', 1490, 860, 7.5, vers=-1, anc='p', ombre=862)
    S.fond('feuilles_flou', 500 - t * 9, -430, 1., p=1.3, al=.95)
    S.objet('buisson_flou1', -330 - t * 6, 1250, 1., p=1.7)


# pupilles élargies de 103_10 (px de l'image) : sans elles, le rouge tient en quatre pixels
PUPILLES = ((49, 32), (51, 32), (49, 33), (50, 33), (51, 33), (49, 34), (50, 34), (57, 31), (58, 31), (57, 32), (58, 32), (58, 33))


@M.plan(2, sons=[(14, 'pop', .8), (16, 'dbz/divers/tonal_court_02', .5)])
def a2_yeux_rouges(S):
    """Il agite le doigt, puis baisse la main : ses yeux s'allument en rouge et la caméra se jette dessus. Ce n'est pas Evan."""
    t = S.t
    ROUGE_V, ROUGE_C = (255, 18, 12), (255, 120, 96)
    x = kf(t, (0, 560), (6, 760, 'out'), (S.n, 800, 'lin'))
    k = t - 14
    e = 9.6
    S.cam.z = kf(t, (0, 1.), (14, 1.05, 'lin'), (19, 1.42, 'out'), (S.n, 1.50, 'lin'))
    S.cam.x = kf(t, (0, 960), (14, 960), (19, 930, 'out'), (S.n, 940, 'lin'))
    S.cam.y = kf(t, (0, 540), (14, 540), (19, 650, 'out'), (S.n, 655, 'lin'))
    decor(S, d=2 * t, z=2.1, flou=10, lum=.72)
    S.ton((.80, .90, 1.10))
    if k < 0:                                    # buste coupé sous le bord du cadre ; la tête reste en place au changement de pose
        S.perso(F, '103_7', x, 748, e, vers=1)
    else:
        M_ = S.perso(F, '103_10', x, 700, e, vers=1)
        im = compo.image(F, '103_10')
        g = np.zeros_like(im)
        for px, py in PUPILLES:
            g[py, px] = (24, 34, 255, 255)
        cx, _, cy = corps(F, '103_10')
        P = [(x + (px + .5 - cx) * e, 700 + (py + .5 - cy) * e) for px, py in ((50, 33), (57.5, 32))]
        f = kf(k, (0, .4), (2, 1., 'out'), (6, .85, 'lin'), (12, 0., 'in'))
        for i, (X, Y) in enumerate(P):           # le halo reste sur les deux pupilles jusqu'à la coupe
            voile(S, X, Y, (62, 40)[i] * (1 + .5 * f), ROUGE_V, .55 + .35 * f)
        if f > 0:
            X, Y = P[0]
            voile(S, X, Y, 620 * f, ROUGE_V, .95 * f, sy=.05)
            voile(S, X, Y, 170 * f, ROUGE_V, .9 * f, sx=.09)
            voile(S, X, Y, 330 * f, ROUGE_C, f, sy=.022)
            voile(S, X, Y, 46 * f, ROUGE_C, f)
        S._pose(g, M_)                           # les pupilles par-dessus l'éclat : elles ne disparaissent jamais dedans
    S.zfin = 1 + .05 * clamp(1 - t / 5)


@M.plan(3, sons=[(12, 'voix/film2/erzo_v2_1', 1.1), (8, 'mat', 1.), (24, 'mat', 1.), (24, 'elec', .3)])
def a3_erzo_poings(S):
    """Il cogne ses poings l'un contre l'autre. En pied, au-dessus de la ligne du texte (jamais rouge sur rouge)."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.07, 'lin'))
    S.cam.r = 2
    decor(S, d=-2 * t, z=2.1, flou=10, lum=.80)
    e = 21.5
    x = kf(t, (0, 1420), (7, 1130, 'out'), (S.n, 1090, 'lin'))
    k = min(abs(t - 8) if t >= 8 else 99, abs(t - 24) if t >= 24 else 99)
    i = '0_9' if t < 6 else '0_10' if t < 8 else '0_11' if t < 11 else '0_12' if t < 13 else '0_13' if t < 22 else '0_10' if t < 24 else '0_11' if t < 27 else '0_13'
    S.perso(E, i, x, 868, e, vers=-1, anc='p', ombre=868)
    if k < 7:
        xp, yp = x - 8.4 * e, 868 - 14.5 * e
        S.lumiere(xp, yp, 300 * (1 - k / 7), (255, 240, 200), .9, 'halo')
        S.onde(xp, yp, 80 + 85 * k, .5 * (1 - k / 7))
        S.secoue(k, 14, 7)
    S.titre('Erzo: Allez, viens !', ERZO_C)


@M.plan(3, sons=[(2, 'dbz/charge/charge_montee_02', .55), (38, 'dash', 1.), (38, 'explosion1', .5)])
def a4_depart(S):
    t, p = S.t, S.n - 9
    S.cam.r = kf(t, (0, 4), (S.n, 7))
    S.cam.z = kf(t, (0, 1.), (p, 1.25, 'in2'), (S.n, 1.02, 'out'))
    S.cam.x, S.cam.y = 760, 660
    cour(S, 470, ox=60, ecole=False)
    if t < p:
        k = t / p
        x, y = 560 + 5 * (t % 2), 800
        S.lumiere(x, y, 420 * k + 100, CYAN, .55 * k)
        S.anneau_sol(x, 890, 260 + 14 * (t * 1.7 % 26), .8 * (1 - (t * 1.7 % 26) / 26), (150, 230, 255))
        for j in range(3):
            S.fumee(x - 150 - 30 * j, 860, 100 + 30 * j, (t - j * 9) % 27, 26, 'creme', var=t // 27 * 3 + j, n=9, dirn=195)
        if t < 6:
            S.perso(F, ('21_1', '21_2', '21_3')[t // 2], x, y, 13, vers=1)
        else:
            S.perso(F, boucle(ids('evan2', '24_2', '24_5'), t, 1 if t > 20 else 2), x, y, 11 + k, vers=1, lueur=(CYAN, 26, .7))
        S.eclairs(x, y, 260, CYAN, 4)
        S.debris(x, 890, t * .7, 10, 11 + 8 * k, g=.2, taille=(6, 18), ouv=60)
        S.secoue(2, 4 + 10 * k, 14)
    else:
        k = t - p
        S.cone(500, 850, 2300, 520, 30, 230, CYAN, 1 - k / 12)
        S.fumee(520, 860, 230, k, 24, n=22, dirn=190)
        S.debris(520, 880, k, 16, 28)
        S.onde(560, 800, 120 + 130 * k, .8 * (1 - k / 9))
        S.secoue(k, 34, 9)


# =================================================================== B : 12-36
@M.plan(1.5, sons=[(3, 'bloc', 1.2), (3, 'gros', .7)])
def b1_boule_garde(S):
    t = S.t
    if t < 2:
        decor(S)
        S.perso(E, '1_12', 1330, 610, 18, vers=-1)
        elan(S, t, 2, F, BOULE_F[t], -200, 640, 560, 14, 1, CYAN)
        return
    if t == 2:
        return S.blanc()
    if t == 3:
        return S.noir_trace(-100, 300, 980, 560, etoile=True)
    k = t - 4
    S.cam.r = -4
    S.cam.z = kf(k, (0, 1.2), (4, 1., 'out'), (24, 1.06, 'lin'))
    decor(S, d=5 * k, v=12)
    X = 1040 + 2.2 * k
    impact_fort(S, k, X, 560, 'bleu', r=470, tenu=12)
    tx, ty = repere(EN, 'garde1', 'touche', -1)
    S.perso(EN, 'garde1' if k < 14 else 'garde2', X + 40 - tx * 18 + 3 * (k % 2), 560 - ty * 18, 18, vers=-1)
    S.perso(F, boucle(ids('evan2', '24_2', '24_6'), k, 1), X - 205, 560, 13, vers=1, lueur=(CYAN, 24, .6))
    S.etincelles(X, 560, (k * 1.6) % 14, 22, 46, (190, 240, 255), var=k // 9, dirn=0, ouv=80)
    impact_devant(S, k, X, 560, 220, coul=(170, 235, 255))


@M.plan(1.5, sons=[(0, 'dash', .7), (2, 'gravats', .8), (15, 'souffle', .6)])
def b2_glisse(S):
    """Erzo recule sur les talons ; la boule a rebondi sur sa garde et sort par le haut."""
    t = S.t
    S.cam.r = 3
    course(S, 80, hor=660, sens=1, t=t)
    x = kf(t, (0, 900), (S.n, 1330, 'out'))
    for j in range(5):
        S.fumee(x - 90 - 105 * j, 862, 95 + 16 * j, t + 2 + j * 4, 30, n=8, var=j, dirn=200, p=1.)
    S.perso(EN, 'garde2', x, 880, 9, vers=-1, anc='p', ombre=882)
    S.debris(x - 60, 880, t % 12, 5, 13, var=t // 12, dirn=-140, ouv=30, taille=(5, 14))

    def vol(k):
        q = max(0., k) / 14
        return 740 - 360 * q, 760 - 960 * q + 130 * q * q
    p = [vol(t - 9 + i * .75) for i in range(13)]
    S.arc_trainee(p, 120, CYAN, .85)
    S.perso(F, BOULE_F[t % 4], p[-1][0], p[-1][1], 8.5, vers=1)


# d'où la boule arrive (angle autour d'Erzo, 0 = à droite, 90 = en bas), pose d'Erzo tournée VERS elle ; puis où elle repart
CHOCS = ((204, EN, 'garde1', 268), (318, E, '15_1', 62), (8, E, '10_2', 100), (172, EN, 'garde2', 236), (222, E, '15_2', 300),
         (352, EN, 'garde1', 84), (183, E, '9_18', None))


@M.plan(4, sons=[(4, 'bloc', .8), (12, 'coup', .8), (20, 'coup', .9), (28, 'bloc', .9), (36, 'coup', .9), (44, 'bloc', 1.), (52, 'gros', .9),
                 (0, 'souffle', .5), (16, 'souffle', .5), (32, 'souffle', .5), (48, 'souffle', .5), (57, 'dash', .5)])
def b3_billard(S):
    """Vu d'en haut : la boule ricoche autour d'Erzo et dessine une étoile bleue ; il se tourne vers elle à chaque fois,
    pare ou la frappe, et le dernier poing la renvoie à gauche."""
    t = S.t
    S.cam.z = kf(t, (0, 1.35), (10, 1.02, 'out'), (S.n, 1.18, 'lin'))
    S.cam.r = kf(t, (0, -10), (S.n, 12, 'lin'))
    S.fond('sol_dessus', 300, -400, 1.1, p=1.)
    S.ton((.74, .70, .74))
    cx, cy = 960, 560

    def rond(a, rx, ry=None):
        return cx + rx * math.cos(math.radians(a)), cy + (ry or rx) * math.sin(math.radians(a))
    e = 8

    def touche(a, c, im):
        """Le point d'Erzo que la boule touche : son poing, ou ses avant-bras en garde."""
        v = 1 if math.cos(math.radians(a)) > 0 else -1
        dx, dy = repere(c, im, 'touche', v) or pointe(c, im, 'avant', v)
        return cx + dx * e, pieds(c, im, 688, e) + dy * e, v
    # la boule s'arrête AU BORD de ce point (jamais par-dessus Erzo) et repart de ce côté-là
    H = [(200, 200)]
    for a, c, im, s in CHOCS:
        X, Y, _ = touche(a, c, im)
        H += [(X + 84 * math.cos(math.radians(a)), Y + 84 * math.sin(math.radians(a))), rond(s, 760, 430) if s is not None else (300, 590)]

    def pos(q):
        q = max(0., q)
        if q >= 56:                              # renvoyée à gauche, elle revient droit sur lui : le plan suivant est l'arrivée
            return kf(q, (56, H[-1]), (58, (250, 590)), (64, (735, 565), 'in2'))
        i = int(q // 4)
        u = (q % 4) / 4
        u = u ** 1.35 if i % 2 == 0 else 1 - (1 - u) ** 1.5
        return tuple(a + (b - a) * u for a, b in zip(H[i], H[i + 1]))
    for i in range(1, 15):                       # l'étoile reste imprimée au sol
        if t >= i * 4:
            S.cone(*H[i - 1], *H[i], 16, 26, CYAN, .5 * clamp(1 - (t - i * 4) / 46), .3)
    n = min(int(t // 8), 6)                      # choc le plus proche : Erzo se tourne pendant que la boule change de côté
    k = t - (n * 8 + 4)
    a, c, im, _ = CHOCS[n]
    X, Y, v = touche(a, c, im)
    if t >= 58:
        c, im = EN, 'garde1'                     # il remonte sa garde : la pluie de poings arrive
    r = 20 * clamp(1 - k / 5) if k >= 0 else 0.
    if k >= 0:
        S.eclat(X, Y, 250 if n == 6 else 190, k, 'bleu', n, 9)
        S.anneau_sol(960, 600, 120 + 60 * k, .7 * (1 - k / 5), plat=.9) if k < 5 else None
    S.ombre(960, 672, 150, .5)
    S.perso(c, im, cx - r * math.cos(math.radians(a)), 688 - .4 * r * math.sin(math.radians(a)), e, vers=v, anc='p')
    x, y = pos(t)
    S.arc_trainee([pos(t - j * .55) for j in range(11, -1, -1)], 120, CYAN, .9)
    S.perso(F, BOULE_F[t % 4], x, y, 7, vers=1)
    for j in (0, 1):                             # elle repart d'un appui au sol : petite gerbe de poussière
        if t >= 8 * (n + j) and n + j and n + j < 7:
            S.fumee(*H[2 * (n + j)], 60, t - 8 * (n + j), 12, n=7, var=n + j)
    if 0 <= k < 4:
        S.lumiere(X, Y, 62, BLANC, 1 - k / 4, 'boule')
        S.etincelles(X, Y, k, 14, 36, (190, 240, 255), n, dirn=a, ouv=70)
        S.secoue(k, 26 if n == 6 else 16, 6)


@M.plan(2, sons=[(1, 'rafale', 1.), (0, 'cri', .7), (14, 'rafale', 1.), (26, 'gros', .6)])
def b4_rafale_poings(S):
    """Pluie de poings sur la garde d'Erzo : un vrai bras tendu toutes les deux images, le poing sur la garde."""
    t = S.t
    S.cam.z = kf(t, (0, 1.12), (S.n, 1.0, 'lin'))
    S.cam.r = 3 + 1.2 * math.sin(t * .7)
    decor(S, d=26 * t, v=26)
    e, sol = 17, 880
    n = min(int(t // 2), 13)
    COUPS = ('29_0', '32_1', '31_1', '28_3', '29_0', '33_2', '31_1', '32_1')
    xv = 1140 + 2.4 * t + 7 * (t % 2)
    g = 'garde1' if t < 14 else 'garde2'         # il cède : le pied arrière part en glissade
    yv = pieds(EN, g, sol, e)
    tx, _ = repere(EN, g, 'touche', -1)

    def lui(j, recul=0.):
        """Evan au j-ième coup : pieds au sol, le bout du poing pile sur la garde."""
        i = COUPS[j % 8]
        dx, dy = pointe(F, i, 'avant', 1)
        y = pieds(F, i, sol, e)
        X = xv + (tx + (3 if i == '32_1' else 1)) * e
        return i, X - dx * e - recul, y, X, y + dy * e
    S.perso(EN, g, xv, yv, e, vers=-1, ombre=sol)
    if t < 28:
        for j in (2, 1):                         # les deux coups d'avant, encore visibles : bras entiers, un peu en arrière
            if n >= j:
                i, x, y, _, _ = lui(n - j, 34 * j)
                S.perso(F, i, x, y, e, vers=1, al=.42 / j, teinte=(CYAN, .3))
        i, x, y, X, Y = lui(n)
        if n:
            _, _, _, X1, Y1 = lui(n - 1)
            S.eclat(X1 + 45, Y1 - 60 * (-1) ** n, 170, t % 2 + 3, 'bleu', n - 1, 8)
        S.eclat(X + 34, Y, 190 + 40 * (n % 3), t % 2 + 1.5, 'bleu', n, 8)
        S.perso(F, i, x, y, e, vers=1, ombre=sol)          # le poing par-dessus l'éclat : on voit chaque bras arriver
        S.etincelles(X, Y, t % 7, 12, 40, (200, 240, 255), t // 7, dirn=180, ouv=70)
        S.secoue(3, 13, 14)
    else:                                        # il se détend d'un pas en arrière : l'élan du coup de pied qui suit
        _, x, _, _, _ = lui(13)
        x -= 150 * (t - 27)
        S.cone(x + 520, 700, x, 700, 20, 150, CYAN, .5)
        S.perso(F, '35_4', x, sol, e, vers=1, anc='p', ombre=sol)


@M.plan(1.5, sons=[(3, 'gros', 1.2), (4, 'aie', .7)])
def b5_pied_visage(S):
    t = S.t
    if t < 3:
        S.cam.r = 5
        decor(S)
        S.perso(E, '1_12', 1330, 620, 18, vers=-1)
        elan(S, t, 3, F, '33_3', -100, 640, 640, 18, 1, CYAN)
        return
    k = t - 3
    frappe(S, k, F, '33_4', EN, 'joue1', 640, 640, 18, 1, True, 'bleu', prof=4, roul=5, tenu=11, etin=(190, 240, 255))


@M.plan(2, sons=[(0, 'dash', .6), (6, 'gravats', .7), (9, 'dash', .6), (22, 'pop', .6)])
def b6_rattrape(S):
    """Erzo part en arrière, plante la main au sol et se redresse ; le faux Evan arrive et tourne déjà autour de lui."""
    t = S.t
    S.cam.r = kf(t, (0, -6), (S.n, 1))
    S.cam.z = kf(t, (0, 1.12), (S.n, 1.))
    course(S, 60, hor=684, lignes=t < 14, t=min(t, 14) + max(0, t - 14) * .12)
    x = kf(t, (0, 700), (14, 1110, 'out'), (S.n, 1140))
    y = kf(t, (0, 560), (7, 890, 'in2'), (99, 890))
    c, im = (EN, 'projete1') if t < 4 else (EN, 'projete2') if t < 7 else (EN, 'ramasse1') if t < 22 else (E, '1_19')

    def lui(q):
        """(x, pieds, échelle, vers, profondeur) : il arrive par la gauche, puis fait le tour, toujours sur le chemin."""
        if q < 12:
            return x - 520 - 190 * (12 - q), 890, 9.4, 1, -.01
        a = math.pi + (q - 12) * .60
        z = math.sin(a)
        return x + 520 * math.cos(a), 890 + 78 * z, 9.4 + 1.5 * z, 1 if z < 0 else -1, z
    T_ = [lui(t - j * .9) + (j,) for j in range(5, -1, -1)] if t >= 7 else []

    def tour(devant):
        for X, Y, e, v, z, j in T_:
            if (z >= 0) == devant:
                S.perso(F, COURSE_F[(t - j) % 4], X, Y, e, vers=v, anc='p', al=1. if j == 0 else (.6 - .1 * j) * (.6 if devant else 1.), teinte=(CYAN, .14 * j) if j else None,
                        ombre=Y if j == 0 else None)
    tour(False)
    S.perso(c, im, x, y, 10, vers=-1, anc='p' if t >= 7 else 'c', ombre=894)
    if t >= 7:
        for j in range(4):
            S.fumee(x - 70 - 80 * j, 880, 90, t - 7 + j * 3, 26, n=7, var=j)
    tour(True)


@M.plan(2, sons=[(0, 'dash', .5), (16, 'dbz/divers/tonal_court_01', .5)])
def b7_lit_ses_pieds(S):
    """Le faux Evan en pleine course, la caméra descend sur ses jambes : le ruban rouge ralentit et devient une foulée qu'on peut
    lire, pas après pas ; puis le regard d'Erzo : il a compris le rythme."""
    t, m = S.t, S.n // 2
    if t < m:
        e, sol, R = 25, 985, 6                   # R : à partir de là, on voit comme Erzo, au ralenti
        S.cam.r = -4
        S.cam.z = kf(t, (0, 1.), (4, 1.03, 'lin'), (m, 1.36, 's'))
        S.cam.y = kf(t, (0, 540), (4, 545, 'lin'), (m, 770, 's'))
        S.cam.x = kf(t, (0, 960), (m, 930, 's'))
        v = kf(t, (0, 120), (R - 1, 120), (R + 3, 48, 'out'), (m, 40))
        d = 120 * min(t, R) + 46 * max(0, t - R)
        decor(S, d=d, z=1.75, hor=640, v=v)
        x = 960 + 4 * t
        S.ombre(x - 70, sol + 4, 330, .45)
        for j in range(3):
            S.fumee(x - 330 - 150 * j, sol, 120, (t * 1.5 + 8 * j) % 26, 26, n=10, var=j, dirn=190)
        S.perso(F, COURSE_F[t // 2 % 4] if t < R else FOULEE_F[(t - R) // 2 % 8], x, sol, e, vers=1, anc='p')
    else:
        k = t - m
        e = 38
        S.cam.z = kf(k, (0, 1.), (16, 1.07, 'lin'))
        decor(S, d=-3 * k, z=2.4, flou=12, lum=.62)
        x = kf(k, (0, 1100), (4, 1040, 'out'), (16, 1020))
        S.perso(E, '8_18', x, 720, e, vers=-1)
        S.ting(x - 1.9 * e, 720 - 3.6 * e, kf(k, (0, 40), (3, 300, 'out'), (14, 140)), (255, 230, 160), 1.)


# les quatre esquives : (attaque, x final, hauteur des pieds, esquive, x de départ, x final, hauteur des pieds)
ESQ = ((('33_2', 870, 770), (EN, 'esquive2', 1290, 1290, 960)),              # poing sauté : il passe dessous
       (('33_4', 760, 955), (EN, 'esquive1', 1250, 1420, 960)),              # pied au visage : il se cambre, le pied s'arrête devant son nez
       (('31_16', 960, 960), (E, '8_0', 1290, 1350, 640)),                   # balayette : il saute par-dessus
       (('32_1', 770, 960), (E, '5_18', 1240, 1515, 960)))                   # gros poing : il glisse en arrière


@M.plan(2, sons=[(2, 'souffle', 1.), (10, 'souffle', 1.), (18, 'souffle', 1.), (26, 'souffle', 1.1), (26, 'dbz/whoosh/dash_02', .5)])
def b8_esquives(S):
    """Quatre coups, quatre esquives différentes, au rythme : dessous, cambré, par-dessus, en arrière."""
    t = S.t
    k, n = t % 8, min(int(t // 8), 3)
    S.cam.r = (-4, 4, -3, 5)[n]
    S.cam.z = 1.04 + .008 * k
    pres(S, 130)
    e = 16
    (atk, xa, ya), (ce, esq, x0, x1, ye) = ESQ[n]
    u = kf(k, (0, 0.), (3, 1., 'out'), (7, 1.05, 'lin'))
    xe = x0 + (x1 - x0) * u
    y0 = 960
    yp = y0 + (ye - y0) * clamp(u)
    for j in (3, 2, 1):
        q = clamp(u - .22 * j)
        S.perso(ce, esq, x0 + (x1 - x0) * q, y0 + (ye - y0) * q, e, vers=-1, anc='p', al=.15 * (4 - j), teinte=(ORANGE, .5))
    S.perso(ce, esq, xe, yp, e, vers=-1, anc='p', ombre=960)
    X = kf(k, (0, xa - 330), (3, xa, 'out'), (7, xa + (50 if n in (0, 2) else 30), 'lin'))
    if k < 4:                                    # filé court, de son dos jusqu'au poing : il s'arrête AU poing
        dx, dy = pointe(F, atk, 'avant', 1)
        yc = pieds(F, atk, ya, e) + dy * e
        S.cone(X - 420, yc, X + (dx - 5) * e, yc, 10, 100, BLANC, .5 * (1 - k / 4), 0)
    S.perso(F, atk, X, ya, e, vers=1, anc='p', ombre=960, etire=(0, kf(k, (0, 1.3), (3, 1.04), (7, 1.))))


@M.plan(2.5, sons=[(3, 'claque', 1.), (3, 'garde', 1.), (14, 'souffle', 1.), (14, 'effort', .8), (28, 'souffle', 1.2), (28, 'dash', .8)])
def b9_poignet(S):
    """Il attrape le poing en plein élan, soulève le faux Evan à bout de bras au-dessus de sa tête et le jette vers la gauche.
    Un seul quart de cercle à la montée, un à la descente : la main d'Erzo tient le poing à chaque image."""
    t = S.t
    e, sol = 18, 905
    LACHE = 28
    S.cam.r = kf(t, (0, 4), (13, 4), (20, -2), (LACHE, 3))
    S.cam.z = kf(t, (0, 1.2), (3, 1., 'out'), (13, 1.03, 'lin'), (20, .62), (40, .60, 'lin'))
    S.cam.x = kf(t, (0, 960), (13, 960), (20, 1010), (LACHE, 940), (40, 900, 'lin'))
    S.cam.y = kf(t, (0, 540), (13, 540), (20, 285), (40, 300))
    decor(S, d=kf(t, (13, 0), (20, 40), (40, -40)), hor=670, z=1.7)
    # où en est le geste : (pose d'Erzo, x du corps, point de la main)
    xe = contact(F, '28_3', 560, 600, e, 1, EN, 'attrape_poing1', -1)[0]
    rot = kf(t, (13, 0.), (20, 74., 'out'), (25, 80., 'lin'), (LACHE, 14., 'in2'))
    pose = 'attrape_poing1' if t < 15 else 'bloque_pied1' if t < 18 else 'marteau1' if t < 26 else 'marteau2' if t < LACHE else 'lance1'
    y = pieds(EN, pose, sol, e)
    if pose == 'marteau1':
        hx, hy = pointe(EN, pose, 'haut', -1)
        hy += 3
    else:
        hx, hy = repere(EN, pose, 'frappe', -1) or repere(EN, pose, 'touche', -1)
    X, Y = xe + hx * e, y + hy * e
    im = '28_3' if t < 15 else '48_0' if t < LACHE else '48_1'

    def tenu(X, Y, rot, al=1.):
        """Le faux Evan, le poing dans la main d'Erzo, le corps qui suit en arc de cercle."""
        dx, dy = pointe(F, im, 'avant', 1)
        r = math.radians(rot)
        S.perso(F, im, X - (dx * math.cos(r) - dy * math.sin(r)) * e, Y - (dx * math.sin(r) + dy * math.cos(r)) * e, e, vers=1, rot=rot, al=al,
                teinte=(CYAN, .3) if al < 1 else None)
    if 5 < t < 13:                               # il tire pour se dégager : la main ne bouge pas
        rot = 1.6 * (-1) ** (t // 2)
    if t < LACHE:
        for j in (3, 2, 1):
            if 13 < t < 20 or t > 25:
                tenu(X, Y, rot + (-1 if t < 20 else 1) * 9 * j, .34 - .08 * j)
        tenu(X, Y, rot)
        S.perso(EN, pose, xe, y, e, vers=-1, ombre=sol)
    else:
        k = t - LACHE
        S.fumee(xe + 150, sol, 150, k, 24, n=12, dirn=0)
        S.perso(EN, 'lance1', xe, y, e, vers=-1, ombre=sol)
        xf, yf = X - 260 - 128 * k, Y - 60 + 3 * k
        S.cone(X, Y, xf, yf, 30, 330, CYAN, .8)
        S.perso(F, im, xf, yf, e, vers=1, rot=-10, etire=(0, 1.15))
        S.onde(X, Y, 120 + 110 * k, .7 * (1 - k / 7)) if k < 7 else None
        S.secoue(k, 22, 8)
    if t < 13:
        S.lumiere(X, Y, 330 * (1 - t / 20), (255, 244, 210), .9 * (1 - t / 13), 'halo')
        S.onde(X, Y, 80 + 70 * t, .5 * (1 - t / 13))
        S.secoue(t, 14, 6)


def casse(S, nom, x, y, ech, k, coupes, vit, axe=0):
    """Un objet du décor cassé en morceaux (la plaque peinte coupée en dents de scie) qui s'écartent en tournant.
    (x, y) = milieu du bas, comme S.objet ; coupes = positions 0-1 le long de l'axe (0 : largeur, 1 : hauteur) ;
    vit = [(vx, vy, rotation par image, pesanteur)] par morceau ; k = images depuis le choc."""
    im = compo.plaque(nom, 1., 0, None, False)
    h, w = im.shape[:2]
    L, l = (h, w) if axe else (w, h)
    B = [0., *coupes, 1.]
    rg = alea('casse', nom, len(coupes))

    def scie(u):
        if u in (0., 1.):
            return [(u * L, 0), (u * L, l)]
        return [(u * L + (.05 * L if i % 2 else -.05 * L) * rg.uniform(.4, 1.), i * l / 7) for i in range(8)]
    bords = [scie(u) for u in B]
    for (a, b), (vx, vy, vr, g) in zip(zip(bords, bords[1:]), vit):
        P = np.array(a + b[::-1])
        if axe:
            P = P[:, ::-1]
        m = np.zeros((h, w), np.uint8)
        cv2.fillPoly(m, [np.round(P).astype(np.int32)], 255)
        bout = cv2.bitwise_and(im, im, mask=m)
        cx, cy = P[:, 0].mean(), P[:, 1].mean()
        S._pose(bout, S.m() @ compo._T(x + (cx - w / 2) * ech + vx * k, y + (cy - h) * ech + vy * k + .5 * g * k * k) @ compo._R(vr * k)
                @ compo._S(ech, ech) @ compo._T(-cx, -cy), interp=cv2.INTER_LINEAR, premult=True)


BOIS_C = ((150, 96, 52), (110, 66, 36), (190, 132, 80))
METAL_C = ((90, 96, 110), (150, 156, 170), (250, 240, 190))


@M.plan(4, sons=[(0, 'dash', 1.), (0, 'cri', .7), (13, 'bois', 1.2), (30, 'bois', 1.2), (30, 'coup', .8), (47, 'metal', 1.), (47, 'verre', .8)])
def b10_a_travers_les_bancs(S):
    """Lancé vers la gauche : un banc, un deuxième, le lampadaire. Chaque obstacle casse en deux sur lui, sa pose change au choc."""
    t = S.t
    v = 105
    S.cam.r = 3
    S.cam.z = kf(t, (0, 1.2), (8, 1., 'out'), (S.n, 1.1, 'lin'))
    course(S, v, hor=684, sens=-1)
    CH = ((13, 'banc', .85), (30, 'banc', .85), (47, 'lampadaire', .8))
    fait = [h for h, _, _ in CH if t >= h]
    k0 = t - fait[-1] if fait else 99
    x = kf(t, (0, 1200), (10, 760, 'out'), (S.n, 700)) + 46 * clamp(1 - k0 / 6)        # le choc le freine
    y = 640 + 6 * math.sin(t * .9)
    S.cone(x + 1500, y - 60, x, y, 20, 210, CYAN, .8)
    apres = []
    for i, (h, nom, ech) in enumerate(CH):
        k = t - h
        x0 = x if k < 0 else 760
        if k < 0:                                                    # il arrive : son bord droit est dans le dos d'Evan à k = 0
            S.objet(nom, x0 + k * v - (300 if i < 2 else 120), 885, ech)
        elif k < 26:
            X = x0 - (300 if i < 2 else 120)
            if i < 2:
                casse(S, nom, X, 885, ech, k, (.55,), ((34, -9, -4.5, .9), (52, -30, 9, 2.4)))
            else:
                casse(S, nom, X, 885, ech, k, (.78,), ((64, -10, 7.5, 1.4), (88, 0, 0, 0)), axe=1)
            S.debris(x0 - 40, 730, k + 1, 20, 24, var=i, coul=BOIS_C if i < 2 else METAL_C, dirn=-35, ouv=75, taille=(10, 36), g=2.2)
            S.eclat(x0 - 60 + k * 40, y + 20, 330, k, 'sable' if i < 2 else 'feu', i, 9)
            S.secoue(k, 30, 9)
            if i == 2:
                S.etincelles(x0 - 40, 640, k, 22, 44, var=3, dirn=0, ouv=80)
    im = '48_1' if t < 13 else '50_1' if t < 30 else '53_2' if t < 47 else '48_2'
    S.perso(F, im, x, y, 9.5, vers=1, rot=-12 + 4 * math.sin(t * .5) - 8 * clamp(1 - k0 / 5), etire=(0, 1.1))


@M.plan(1, sons=[(9, 'souffle', .8)])
def b11_mur_arrive(S):
    """Le mur de l'école arrive dans son dos : son bord touche le dos d'Evan à la toute dernière image, le flash suivant est le choc."""
    t = S.t
    u = t / (S.n - 1)
    course(S, 105, hor=684, sens=-1, lignes=False, t=t + 60)
    im, e, x = '48_2', 15, 1000 - 100 * u
    dos = x - 1.1 * cote(F, im, -1, 1) * e
    demi = compo._dec('mur').shape[1] / 2
    S.objet('mur', dos + 14 - 1030 * (1 - .55 * u * u - .45 * u) - demi, 540, 1., anc='c')
    S.perso(F, im, x, 540, e, vers=1, rot=-8, etire=(0, 1.15), flou=(22 * (1 - u) + 2, 0))
