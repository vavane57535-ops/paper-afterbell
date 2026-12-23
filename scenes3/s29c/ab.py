"""Actes A (face à face) et B (le faux Evan attaque à toute vitesse) — temps 0 à 36."""
from .base import *

COURSE_F = ids('evan2', '17_0', '17_3')          # course à pleine vitesse (jambes en ruban rouge)
BOULE_F = ids('evan2', '21_5', '21_8')
COURSE_E = ids('erzo', '3_19', '4_1')


# =================================================================== A : 0-12
@M.plan(4, sons=[(56, 'souffle', .5)])
def a1_face_a_face(S):
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n - 10, 1.16, 'lin'), (S.n, 2.1, 'in'))
    S.cam.x = kf(t, (0, 900), (S.n - 10, 990, 'lin'), (S.n, 560, 'in'))
    S.cam.y = kf(t, (0, 520), (S.n - 10, 560), (S.n, 690, 'in'))
    S.cam.r = kf(t, (0, -2.), (S.n, 1.5))
    cour(S, 560, ox=t * 1.2)
    S.perso(F, boucle(ids('evan2', '5_1', '5_3'), t, 7), 470, 860, 7.5, vers=1, anc='p', ombre=862)
    S.perso(E, boucle(ids('erzo', '0_9', '0_10'), t, 9), 1490, 860, 7.5, vers=-1, anc='p', ombre=862)
    S.fond('feuilles_flou', 500 - t * 9, -430, 1., p=1.3, al=.95)
    S.objet('buisson_flou1', 120 - t * 2.2, 1250, 1., p=1.7)


@M.plan(2, sons=[(14, 'pop', .8), (16, 'dbz/divers/tonal_court_02', .5)])
def a2_yeux_rouges(S):
    t = S.t
    S.aplat((14, 26, 92), (40, 120, 214))
    S.fond_stries((10, 20, 86), (52, 140, 236), 26)
    S.rayons(1500, 200, 16, (150, 200, 255), .25, r0=0, ep=40, pas=6, arc=(90, 190))
    S.cam.z = kf(t, (0, 1.), (S.n, 1.12, 'lin'))
    x = kf(t, (0, 560), (6, 760, 'out'), (S.n, 800, 'lin'))
    S.perso('faux', '103_7' if t < 15 else '103_10', x, 700, 9.6, vers=1)
    if t >= 14:
        k = t - 14
        S.ting(x + 130, 716, kf(k, (0, 40), (3, 210, 'out'), (12, 70)), (255, 60, 40), kf(k, (0, 1.), (16, .35)), 0)
    S.zfin = 1 + .05 * clamp(1 - t / 5)


@M.plan(3, sons=[(12, 'voix/film2/erzo_v2_1', 1.1), (8, 'mat', 1.), (24, 'mat', 1.), (24, 'elec', .3)])
def a3_erzo_poings(S):
    t = S.t
    S.fond_stries((96, 10, 14), (255, 96, 40), 22)
    S.cam.z = kf(t, (0, 1.05), (S.n, 1.18, 'lin'))
    S.cam.r = 2
    x = kf(t, (0, 1420), (7, 1130, 'out'), (S.n, 1090, 'lin'))
    k = min(abs(t - 8) if t >= 8 else 99, abs(t - 24) if t >= 24 else 99)
    i = '0_9' if t < 6 else '0_10' if t < 8 else '0_11' if t < 11 else '0_12' if t < 13 else '0_13' if t < 22 else '0_10' if t < 24 else '0_11' if t < 27 else '0_13'
    if k < 14:
        S.rayons(x - 190, 690, 20, (255, 220, 170), .6 * (1 - k / 14), r0=200)
    S.perso(E, i, x, 610, 25, vers=-1)
    if k < 7:
        S.lumiere(x - 210, 690, 330 * (1 - k / 7), (255, 240, 200), .9, 'halo')
        S.onde(x - 210, 690, 90 + 95 * k, .5 * (1 - k / 7))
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
        bleu(S, 1100, 560)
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
    bleu(S, 960, 560)
    X = 1040 + 2.2 * k
    impact_fort(S, k, X, 560, 'bleu', r=470, tenu=12)
    S.perso(E, '8_19' if k % 6 < 3 else '8_20', X + 250, 610, 18, vers=-1, rot=4)
    S.perso(F, boucle(ids('evan2', '24_2', '24_6'), k, 1), X - 205, 560, 13, vers=1, lueur=(CYAN, 24, .6))
    S.etincelles(X, 560, (k * 1.6) % 14, 22, 46, (190, 240, 255), var=k // 9, dirn=0, ouv=80)
    impact_devant(S, k, X, 560, 220, coul=(170, 235, 255))


@M.plan(1.5, sons=[(0, 'dash', .7), (2, 'gravats', .8), (20, 'pop', .6)])
def b2_glisse(S):
    """Erzo recule sur les talons ; la boule rebondit déjà vers le haut."""
    t = S.t
    v = kf(t, (0, 90), (S.n, 34, 'out'))
    S.cam.r = 3
    course(S, 80, hor=660, sens=1, t=t)
    x = kf(t, (0, 900), (S.n, 1330, 'out'))
    for j in range(5):
        S.fumee(x - 90 - 105 * j, 862, 95 + 16 * j, t + 2 + j * 4, 30, n=8, var=j, dirn=200, p=1.)
    S.perso(E, '8_20', x, 880, 9, vers=-1, anc='p', rot=7, ombre=882)
    S.debris(x - 60, 880, t % 12, 5, 13, var=t // 12, dirn=-140, ouv=30, taille=(5, 14))
    pts = [(x - 200 - 60 * u + 0 * i, 700 - 60 * i) for i, u in enumerate(range(2))]
    a = clamp(t / 14)
    p = [(kf(q, (0, x - 160), (1, 560)), 760 - 900 * (q - .35 * q * q)) for q in [a * i / 12 for i in range(13)]]
    S.arc_trainee(p, 120, CYAN, .85)
    S.perso(F, BOULE_F[t % 4], p[-1][0], p[-1][1], 8.5, vers=1)


PIN = [(300, 250), (820, 640), (1560, 260), (1130, 610), (1640, 900), (1080, 640), (300, 860), (860, 560), (980, 130), (960, 560)]


@M.plan(4, sons=[(4, 'bloc', .8), (12, 'coup', .8), (20, 'bloc', .9), (28, 'coup', .9), (36, 'bloc', .9), (44, 'coup', 1.), (52, 'gros', .9),
                 (0, 'souffle', .5), (16, 'souffle', .5), (32, 'souffle', .5), (48, 'souffle', .5)])
def b3_billard(S):
    """Vu d'en haut : la boule ricoche autour d'Erzo et dessine une étoile bleue ; il pare de tous les côtés."""
    t = S.t
    S.cam.z = kf(t, (0, 1.35), (10, 1.02, 'out'), (S.n, 1.18, 'lin'))
    S.cam.r = kf(t, (0, -10), (S.n, 12, 'lin'))
    S.fond('sol_dessus', 300, -400, 1.1, p=1.)
    S.ton((.74, .70, .74))
    # trajectoire : 8 images d'un point à l'autre ; les points impairs sont sur Erzo
    H = [PIN[0]]
    for i in range(16):
        a = i * 137.5 + 40
        H.append((960 + 90 * math.cos(math.radians(a)), 560 + 80 * math.sin(math.radians(a))) if i % 2 == 0 else
                 (960 + 700 * math.cos(math.radians(a * 1.13)), 540 + 420 * math.sin(math.radians(a * 1.13))))

    def pos(q):
        q = max(0., q)
        i = int(q // 4)
        u = (q % 4) / 4
        A, B = H[min(i, 16)], H[min(i + 1, 16)]
        return A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u
    for i in range(1, 16):                       # l'étoile reste imprimée au sol
        if t >= i * 4:
            f = clamp(1 - (t - i * 4) / 46)
            S.cone(*H[i - 1], *H[i], 16, 26, CYAN, .5 * f, .3)
    n = int(t // 8)
    k = t - (n * 8 + 4)
    if k >= 0:
        X, Y = H[n * 2 + 1]
        S.eclat(X, Y, 210, k, 'bleu', n, 9)
        S.anneau_sol(960, 600, 120 + 60 * k, .7 * (1 - k / 5), plat=.9)
    im = ('8_19', '8_22', '0_10', '8_20', '10_2', '8_21', '16_18', '8_23')[n % 8]
    S.ombre(960, 660, 150, .5)
    S.perso(E, im, 960 + (6 * (1 if t % 2 else -1) if 0 <= k < 3 else 0), 560, 8, vers=(-1, 1, -1, 1)[n % 4])
    x, y = pos(t)
    S.arc_trainee([pos(t - j * .7) for j in range(11, -1, -1)], 130, CYAN, .9)
    S.perso(F, BOULE_F[t % 4], x, y, 7.5, vers=1)
    if 0 <= k < 4:
        S.etincelles(*H[n * 2 + 1], k, 14, 36, (190, 240, 255), n)
        S.secoue(k, 16, 6)


@M.plan(2, sons=[(3, 'rafale', 1.), (0, 'cri', .7), (16, 'rafale', 1.)])
def b4_rafale_poings(S):
    """Pluie de poings sur la garde d'Erzo."""
    t = S.t
    S.cam.z = kf(t, (0, 1.12), (S.n, 1.0, 'lin'))
    S.cam.r = 3 + 1.2 * math.sin(t * .7)
    S.fond_stries((10, 16, 70), (90, 190, 255), 190)
    x = 640 + 2 * t
    S.perso(E, ('8_19', '8_20')[t // 2 % 2], x + 560 + 5 * (t % 2), 600, 17, vers=-1, rot=5)
    S.perso(F, ('37_1', '37_2', '37_3', '37_5')[t // 2 % 4], x - 40, 580, 17, vers=1)
    rg = alea('raf', t // 3)
    for j in range(2):
        S.eclat(x + 400 + rg.uniform(-90, 60), 560 + rg.uniform(-190, 170), rg.uniform(130, 220), t % 3 + 1 + j, 'bleu', t // 3 + 9 * j, 7)
    S.etincelles(x + 420, 570, t % 7, 12, 40, (200, 240, 255), t // 7, dirn=180, ouv=70)
    S.secoue(3, 13, 14)


@M.plan(1.5, sons=[(3, 'gros', 1.2), (4, 'aie', .7)])
def b5_pied_visage(S):
    t = S.t
    if t < 3:
        return S.gris_etoile(1010, 430, var=1)
    k = t - 3
    frappe(S, k, F, '33_4', E, '16_17', 640, 640, 18, 1, bleu, 'bleu', prof=4, yv=740, rv=9, roul=5, tenu=11, etin=(190, 240, 255))


@M.plan(2, sons=[(0, 'dash', .6), (6, 'gravats', .7), (22, 'pop', .8)])
def b6_rattrape(S):
    """Erzo part en arrière, plante la main au sol et se redresse ; le faux Evan tourne déjà autour de lui."""
    t = S.t
    S.cam.r = kf(t, (0, -6), (S.n, 1))
    S.cam.z = kf(t, (0, 1.12), (S.n, 1.))
    course(S, 60, hor=610, lignes=t < 14, t=min(t, 14) + max(0, t - 14) * .12)
    x = kf(t, (0, 700), (14, 1240, 'out'), (S.n, 1290))
    y = kf(t, (0, 560), (7, 880, 'in2'), (99, 880))
    im = '20_2' if t < 4 else '20_3' if t < 7 else '15_22' if t < 10 else '2_3' if t < 22 else '1_19'
    S.perso(E, im, x, y, 10, vers=-1, anc='p' if t >= 7 else 'c', ombre=884)
    if t >= 7:
        for j in range(4):
            S.fumee(x - 70 - 80 * j, 870, 90, t - 7 + j * 3, 26, n=7, var=j)
    # tourbillon bleu autour de lui
    if t > 10:
        for j in range(4, -1, -1):
            a = (t - j * 1.1) * .62
            z = math.sin(a)
            S.perso(F, COURSE_F[(t + j) % 4], x + 620 * math.cos(a), 760 + 190 * z, 5.5 + 3.2 * z, vers=1 if math.sin(a) < 0 else -1,
                    al=1. if j == 0 else .75 - .13 * j, teinte=(CYAN, .16 * j))


@M.plan(2, sons=[(0, 'dash', .5), (16, 'dbz/divers/tonal_court_01', .5)])
def b7_lit_ses_pieds(S):
    """Très gros plan des pieds du faux Evan, puis de l'oeil d'Erzo qui suit : il a compris le rythme."""
    t, m = S.t, S.n // 2
    if t < m:
        S.cam.r = -4
        S.fond_stries((150, 116, 84), (240, 214, 170), 210)
        S.perso(F, boucle(COURSE_F, t, 3), 940 + 14 * t, 330, 34, vers=1)
        S.fumee(420, 960, 260, (t * 1.5) % 26, 26, n=14, dirn=190)
        S.lignes(40, 0, 340, .7)
    else:
        k = t - m
        S.fond_stries((70, 8, 12), (214, 60, 30), 40)
        S.perso(E, '8_18', kf(k, (0, 1100), (4, 1040, 'out'), (16, 1020)), 800, 58, vers=-1)
        S.ting(935 + 1.2 * k, 612, kf(k, (0, 40), (3, 330, 'out'), (14, 160)), (255, 230, 160), 1.)


@M.plan(2, sons=[(2, 'souffle', 1.), (10, 'souffle', 1.), (18, 'souffle', 1.), (26, 'souffle', 1.1), (26, 'dbz/whoosh/dash_02', .5)])
def b8_esquives(S):
    """Quatre coups dans le vide : Erzo passe sous, à côté, sous, à côté — au rythme."""
    t = S.t
    k, n = t % 8, int(t // 8)
    S.cam.r = (-4, 4, -3, 5)[n % 4]
    S.cam.z = 1.06 + .01 * k
    pres(S, 130)
    S.ton(mul=(.72, .80, 1.)) if n % 2 else None
    atk = ('28_3', '33_4', '32_1', '34_9')[n % 4]
    esq = ('2_5', '17_15', '1_2', '6_17')[n % 4]
    u = kf(k, (0, 0.), (2, 1., 'out'), (7, 1.06))
    xe = 1290 + (0, 90, 0, 60)[n % 4] * u
    ye = pieds(E, esq, 960, 16)
    for j in (3, 2, 1):
        S.perso(E, esq, xe - 34 * j * (1 - u + .3), ye - 14 * j, 16, vers=-1, al=.16 * (4 - j), teinte=(ORANGE, .5))
    S.perso(E, esq, xe, ye, 16, vers=-1)
    ya = pieds(F, atk, 960, 16) - (60 if n % 2 == 0 else 20)
    xa = kf(k, (0, 420), (2, 700, 'out'), (7, 730))
    S.perso(F, atk, xa, ya, 16, vers=1, etire=(0, kf(k, (0, 1.4), (3, 1.05), (7, 1.))))
    if k < 5:
        dx, dy = pointe(F, atk, 'avant', 1)
        S.cone(xa - 300, ya + dy * 16, xa + dx * 16 + 240, ya + dy * 16, 10, 120, BLANC, .55 * (1 - k / 5), 0)
        S.concentration(xa + dx * 16, ya + dy * 16, 40, 620, .5 * (1 - k / 5))


@M.plan(2.5, sons=[(3, 'claque', 1.), (3, 'garde', 1.), (14, 'souffle', 1.), (22, 'souffle', 1.2)])
def b9_poignet(S):
    """Il attrape le poignet en plein élan et le fait tourner autour de lui."""
    t = S.t
    if t < 13:
        S.cam.z = kf(t, (0, 1.2), (3, 1., 'out'), (13, 1.06, 'lin'))
        S.cam.r = 4
        S.fond_rayons((58, 26, 8), (255, 196, 80), 960, 520, var=t // 2)
        xv, yv, X, Y = contact(F, '28_3', 560, 600, 18, 1, E, '8_19', -1, yv=600, prof=6)
        S.perso(F, '28_4', 560, 600, 18, vers=1)
        S.perso(E, '10_2', X + 430, 600, 18, vers=-1)
        S.lumiere(X, Y, 330 * (1 - t / 20), (255, 244, 210), .9 * (1 - t / 13), 'halo')
        S.onde(X, Y, 80 + 70 * t, .5 * (1 - t / 13))
        S.secoue(t, 14, 6)
        return
    k = t - 13
    S.cam.r = kf(k, (0, -3), (S.n - 13, -10, 'in2'))
    S.cam.z = 1.06
    course(S, 40, hor=640, lignes=False, t=k)
    a0 = kf(k, (0, 180.), (S.n - 13, 180 + 620, 'in2'))
    for j in range(6, -1, -1):                  # lancer de marteau : il tourne à plat autour d'Erzo
        a = math.radians(a0 - j * (5 + k * 1.2))
        z = math.sin(a)
        if j == 6:
            devant = []
        im = '53_2' if math.cos(a) < 0 else '53_3'
        devant.append((z, (im, 960 + 470 * math.cos(a), 640 + 130 * z, 8.5 + 3 * z, 1 if math.cos(a) < 0 else -1, (1 - j / 7))))
    for z, (im, x, y, e, v, al) in devant:
        if z < 0:
            S.perso(F, im, x, y, e, vers=v, al=al, teinte=(CYAN, .35) if al < 1 else None)
    S.perso(E, boucle(ids('erzo', '19_10', '19_17'), k, 2), 960, 720, 10.5, vers=-1, ombre=880)
    for z, (im, x, y, e, v, al) in devant:
        if z >= 0:
            S.perso(F, im, x, y, e, vers=v, al=al, teinte=(CYAN, .35) if al < 1 else None)
    S.anneau_sol(960, 870, 520, .5, CREME)


@M.plan(4, sons=[(0, 'dash', 1.), (0, 'cri', .9), (13, 'bois', 1.2), (27, 'bois', 1.2), (27, 'coup', .8), (41, 'metal', 1.), (41, 'verre', .8)])
def b10_a_travers_les_bancs(S):
    """Lancé vers la gauche : un banc, deux bancs, le lampadaire. La caméra court à côté."""
    t = S.t
    v = 105
    S.cam.r = 3
    S.cam.z = kf(t, (0, 1.2), (8, 1., 'out'), (S.n, 1.1, 'lin'))
    course(S, v, hor=650, sens=-1)
    x = kf(t, (0, 1200), (10, 760, 'out'), (S.n, 700))
    y = 640 + 6 * math.sin(t * .9)
    S.cone(x + 1500, y - 60, x, y, 20, 210, CYAN, .8)
    for i, (h, nom, ech) in enumerate(((13, 'banc', .85), (27, 'banc', .85), (41, 'lampadaire', .8))):
        k = t - h
        if k < 0:
            S.objet(nom, x + k * v - 40, 885, ech)
        elif k < 30:
            X = x + k * v * .55
            S.debris(X, 760, k, 18, 30, var=i, coul=((150, 96, 52), (110, 66, 36), (190, 132, 80)) if i < 2 else ((90, 96, 110), (150, 156, 170), (250, 240, 190)),
                     dirn=-20, ouv=70, taille=(12, 40), g=2.2)
            S.eclat(x + k * 34, y + 30, 330, k, 'sable' if i < 2 else 'feu', i, 9)
            S.secoue(k, 26, 9)
    S.perso(F, '50_1' if t % 28 > 13 else '48_1', x, y, 9.5, vers=1, rot=-14 + 5 * math.sin(t * .5), etire=(0, 1.12))


@M.plan(1)
def b11_mur_arrive(S):
    """Le mur de l'école arrive dans son dos."""
    t = S.t
    S.fond_stries((20, 26, 60), (120, 200, 255), -260)
    u = clamp(t / S.n)
    S.objet('mur', kf(t, (0, -700), (S.n, 260, 'in2')), 540, 1., anc='c')
    S.concentration(700, 540, 60, 380, .7)
    S.perso(F, '48_2', kf(t, (0, 1000), (S.n, 900)), 540, 15, vers=1, rot=-10, etire=(0, 1.3), flou=(60, 0))
    M_ = u
