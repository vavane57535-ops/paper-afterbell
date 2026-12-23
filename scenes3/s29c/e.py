"""Acte E (raclée aérienne, puis le mur, la riposte et l'horloge) — temps 109 à 144."""
from .base import *
from .base import _e, compo
from .ab import COURSE_E
from .d import BOULE_T, COURSE_T, POING_T, aura_t, cielN, courseN, eclair_rouge, nuit, tour


# =================================================================== E : 112-144, en l'air
@M.plan(2, sons=[(4, 'mega', 1.2), (4, 'mal', .8), (17, 'dash', 1.1)])
def e1_decolle(S):
    t = S.t
    if t < 4:
        S.cam.r = 6
        decor(S)
        S.perso(EN, 'souleve2', 1130, 540, 18, vers=-1)
        S.perso(TN, 'uppercut1', 760 + 10 * t, 760, 18, vers=1)
        return
    k = t - 4
    if k < 13:
        S.cam.r = 7
        X, Y = frappe(S, k, TN, 'uppercut2', EN, 'tete_arriere1', 800, 700 - 3 * k, 18, 1, True, 'vert', roul=0, tenu=8, r=520, etin=(200, 255, 170), A_=40, R=240,
                      dy=-9., dv=1., ejec=0., z=((0, 1.22), (4, 1., 'out'), (14, 1.05)))
        return
    k -= 13
    cour(S, 760)
    nuit(S)
    y = kf(k, (0, 620), (9, -500, 'in2'))
    S.cone(1000, 960, 1000, y, 30, 200, VERT, .8)
    S.perso(EN, 'tete_arriere2', 1000, y, 8, vers=-1, etire=(90, 1.2))
    S.perso(TN, 'uppercut2', 860, 960, 8, vers=1, anc='p')
    S.anneau_sol(960, 950, 160 + 60 * k, .8 * clamp(1 - k / 14))
    S.fumee(960, 940, 170, k, 20, n=14, plat=.5)


@M.plan(4, sons=[(0, 'dash', .8), (8, 'gros', 1.), (16, 'dash', .6), (20, 'gros', 1.), (32, 'gros', 1.1), (40, 'dash', .6), (44, 'gros', 1.1), (56, 'mega', 1.), (21, 'aie', .6), (45, 'aie', .6)])
def e2_billard_du_ciel(S):
    """Plan large : Erzo est la boule, Tango un trait vert qui le renvoie d'un nuage à l'autre."""
    t = S.t
    S.cam.r = kf(t, (0, -5), (S.n, 6))
    S.cam.z = kf(t, (0, 1.15), (S.n, 1.))
    cielN(S, (26, 0), ny=620)
    H = [(300, 1200), (520, 330), (1480, 700), (1050, 230), (420, 760), (1500, 260), (1900, 900)]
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
            S.perso(*pz(T, ('8_6', 'tangon:genou1', '7_7', 'tangon:talon2', 'tangon:pied_vol1')[n - 1]), X - math.cos(a) * 130, Y - math.sin(a) * 60 - 20, 6.5, vers=1 if math.cos(a) > 0 else -1)
        S.secoue(k, 20, 7)
    if k >= 6 and n < 6:                                      # Tango file vers le point suivant en trait de lumière
        a, b = H[n], H[min(n + 1, 6)]
        u = clamp((k - 5) / 6)
        q = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - 260 * math.sin(u * math.pi))
        S.cone(*a, *q, 10, 60, VERT, .95)
        S.perso(T, BOULE_T[t % 4], *q, 4.5, vers=1, lueur=(VERT, 20, .8))
    S.perso(EN, ('projete1', 'joue2', 'ventre2', 'projete3', 'projete2')[n % 5], x, y, 6.5, vers=-1 if n % 2 else 1, rot=8 * math.sin(t * .6))


@M.plan(1, sons=[(2, 'gros', 1.2), (2, 'aie', .6)])
def e3_pres1(S):
    t = S.t
    S.cam.r = -10
    if t < 2:
        decor(S)
        S.perso(EN, 'projete2', 1180, 600, 19, vers=-1)
        return elan(S, t, 2, T, '7_1', -200, 560, 600, 20, 1, VERT)
    frappe(S, t - 2, T, '8_6', EN, 'joue1', 560, 600, 20, 1, True, 'vert', prof=5, roul=0, tenu=8, r=480, etin=(200, 255, 170), ejec=8)


@M.plan(1, sons=[(2, 'gros', 1.2)])
def e4_pres2(S):
    t = S.t
    S.cam.r = 9
    if t < 2:
        decor(S)
        S.perso(EN, 'projete1', 780, 560, 19, vers=1)
        return elan(S, t, 2, T, '7_6', 2100, 1360, 700, 20, -1, VERT)
    frappe(S, t - 2, TN, 'genou1', EN, 'ventre1', 1300, 680, 20, -1, True, 'vert', prof=8, roul=0, tenu=8, r=500, dy=-3, etin=(200, 255, 170), ejec=8)


@M.plan(2, sons=[(4, 'souffle', 1.1), (4, 'effort', .8), (16, 'souffle', 1.1), (28, 'pop', .8), (30, 'dbz/divers/tonal_court_03', .4)])
def e5_dans_le_vide(S):
    """Erzo frappe, mais rien sous les pieds : son propre coup le fait tourner. Tango recule d'un pas dans l'air."""
    t = S.t
    S.cam.r = kf(t, (0, 4), (S.n, -4))
    S.cam.z = 1.05
    cielN(S, (10, 0), ny=700)
    k = t % 20 if t < 40 else 19
    n = min(1, t // 20)
    c, i = (E, ('9_18', '1_14')[n]) if k < 9 else (E, f'17_{min(13, 6 + (k - 8) * 7 // 10)}') if not n else (EN, 'flotte1' if k % 10 < 5 else 'flotte2')     # emporté par son propre poing
    r = kf(k, (0, 0), (8, 0), (19, -8, 'out')) if n else 0
    x = 1240 - 20 * n
    S.perso(c, i, x + kf(k, (0, 0), (4, -90, 'out'), (19, 40)), 580 + 30 * n, 15, vers=-1, rot=r, etire=(0, kf(k, (0, 1.3), (5, 1.))))
    if k < 7:
        S.croissant(x - 60, 600, 300, 20, 190, 90, BLANC, .6 * (1 - k / 7))
    xt = 600 - 110 * _e(clamp((k - 1) / 4), 'out') + 6 * math.sin(t * .3)
    for j in (2, 1):
        S.perso(TN, 'bras_croises1', xt + 50 * j, 560, 14, vers=1, al=.22, teinte=(VERT, .7)) if k < 8 else None
    S.perso(TN, 'bras_croises1', xt, 560 + 8 * math.sin(t * .25), 14, vers=1, lueur=(VERT, 14, .6))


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
    S.lignes(16, 0, 300, .45, coul=(190, 255, 210))
    y = 560 + 10 * math.sin(t * .8)
    x = 900 + 60 * math.sin(t * .13)
    for i, h in enumerate((6, 16, 26, 36)):
        k = t - h
        if 0 <= k < 18:
            S.fumee(x + 330 - k * v * .7, 760, 220, k, 18, var=i, n=11, coul='creme', dirn=-150)
    S.cone(x - 1500, y - 70, x - 200, y, 24, 230, VERT, .8)
    colle(S, TN, 'pied_vol1' if t % 8 < 4 else 'pied_vol2', x - 150, y, 13, 1, EN, 'projete1' if t % 8 < 4 else 'projete2', prof=6)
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
    S.perso(TN, 'lance1' if t % 6 < 2 else 'lance2', 330, 420, 9, vers=1, lueur=(VERT, 16, .7))
    X, Y = 1480, 600
    S.perso(EN, 'garde1' if t % 8 < 5 else 'garde2', X + 1.6 * t, Y + 4 * (t % 2), 13, vers=-1)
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
        decor(S, d=120 * t)
        S.objet('mur', kf(t, (0, 3300), (h, 2030, 'in2')), 540, 1.1, 'c', teinte=((16, 40, 50), .3, .7))
        S.perso(EN, 'projete3', kf(t, (0, 500), (h, 1080, 'in2')), 520, 14, vers=-1, etire=(0, 1.15), flou=(40, 0))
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
    mur_profil(S, 1190, d)
    for j, dy in enumerate((-60, 60)):
        a, b = S.ecran(1194 + 16 * j, 520 + dy), S.ecran(1194 + 16 * j, 520 + dy - d)
        cv2.line(S.im, tuple(map(int, a)), tuple(map(int, b)), bgr((14, 12, 18)), max(2, int(9 * S.R)), cv2.LINE_AA)
    if v > 3:
        S.etincelles(1200, 470, k % 8, 18, 50, (255, 210, 110), k // 8, dirn=-90, ouv=45)
        S.fumee(1190, 420, 130, k % 20, 20, var=k // 20, n=9, dirn=-100)
        S.debris(1190, 480, k % 12, 9, 26, var=k // 12, dirn=-110, ouv=40)
        S.secoue(1 + k % 2, 10, 5)
    S.perso(E, '13_18' if k < 8 else '13_19', 1080, 560, 15, vers=1)


@M.plan(1, sons=[(4, 'pierre', 1.2), (10, 'pierre', 1.2), (4, 'mur', .5), (10, 'mur', .7)])
def e9_les_deux_pieds(S):
    """Ses deux pieds se plantent dans la brique : un appui, enfin. Il se ramasse comme un ressort."""
    t = S.t
    h = 5
    S.cam.r = kf(t, (0, 5), (S.n, -3))
    S.cam.z = kf(t, (0, 1.1), (S.n, 1.25, 'in2'))
    S.fond('ciel', 1400, -470, p=.15)
    S.fond('ville', 600, base=1180, p=.3, ech=1.1)
    nuit(S)
    mur_profil(S, 1330, 200)
    if t >= h:
        for y, v in ((470, 1), (640, 2)):
            S.fissures(1350, y, 430, v, 10, 12, g=clamp((t - h) / 3))
    e = 22
    x = kf(t, (0, 820), (h, 0, 'in2')) if t < h else 0
    S.lumiere(1000, 560, 700, (255, 140, 60), .35 * clamp((t - h) / 6), 'halo')
    if t < h:
        S.perso(EN, 'projete3', 1040 - x * .5, 560, e, vers=-1, flou=(40, 0))
    else:
        im = compo.image(EN, 'accroche1')
        cx, _, cy = corps(EN, 'accroche1')
        S.perso(EN, 'accroche1', 1338 - (im.shape[1] - 1 - cx) * e, 560, e, vers=-1, sx=kf(t, (h, .86), (h + 3, 1., 'out')))
    for i, y in enumerate((470, 640)):
        k = t - h - i
        if 0 <= k < 12:
            S.fumee(1330, y, 190, k, 14, var=i, n=10, dirn=180)
            S.debris(1330, y, k, 9, 24, var=i, dirn=180, ouv=70)
            S.secoue(k, 24, 7)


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
        decor(s, d=3 * s.t, flou=10, lum=.8)
        s.perso(TG, '0_8', 420 + 3 * s.t, 760, 42, vers=1)

    def d(s):
        s.fond('mur', 300 + 2 * s.t, -500, 1.5, p=1.)
        s.ton((.62, .46, .46))
        s.im = cv2.GaussianBlur(s.im, (0, 0), 6 * s.R)
        s.perso(E, '1_12', 1560 - 3 * s.t, 780, 44, vers=-1)
        s.ting(1330 - 3 * s.t, 520, 60 + 26 * s.t, (255, 220, 150), .9)
    S.partage(g, d)
    S.zfin = 1 + .004 * S.t


@M.plan(1.5, sons=[(0, 'cri', 1.2), (5, 'explose', 1.), (5, 'dash', 1.1)])
def e12_se_propulse(S):
    """Il pousse. Le mur entier explose derrière lui."""
    t = S.t
    h = 6
    S.cam.r = 3
    if t == h:
        return S.silhouettes([(EN, 'accroche2', 960, 560, 14, -1, 0)], x=960, larg=(500, 700), sol=700)
    S.cam.z = kf(t, (0, 1.2), (h, 1.3), (h + 6, 1., 'out'), (S.n, 1.04))
    S.fond('ciel', 1400, -500, p=.15)
    S.fond('ville', 600, base=1180, p=.3, ech=1.1)
    nuit(S)
    mur_profil(S, 1330, 200)
    cx, _, cy = corps(EN, 'accroche1')
    xa = 1338 - (compo.image(EN, 'accroche1').shape[1] - 1 - cx) * 17
    if t < h:
        S.fissures(1380, 540, 700, 6, 14, 12, g=t / h)
        S.perso(EN, 'accroche1', xa + 4 * t, 560, 17, vers=-1, sx=1 - .035 * t)
        S.lumiere(xa, 560, 300 + 60 * t, (255, 150, 60), .8, 'halo')
        S.perso(EN, 'accroche1', xa + 4 * t, 560, 17, vers=-1, sx=1 - .035 * t, al=.8)
        return
    k = t - h - 1
    trou(S, 1560, 540, kf(k, (0, 240), (5, 430, 'out')), 11, 1., (20, 24, 34))
    S.eclat(1400, 540, 700, k, 'feu', 5, 14, tenu=5)
    S.debris(1400, 540, k, 40, 52, dirn=-20, ouv=100, taille=(18, 80), coul=((168, 92, 74), (120, 62, 52), (214, 190, 172)))
    for j in range(5):
        S.fumee(1480 + 60 * j, 230 + 160 * j, 270, k + j, 30, var=j, n=13, dirn=0)
    x = kf(k, (0, 1000), (2, 900), (9, -600, 'in2'))
    S.cone(1330, 540, x, 540, 200, 160, ORANGE, .85 * clamp(1.4 - k / 14))
    S.perso(EN, 'accroche2' if k < 2 else 'poings1', x, 540, 16, vers=-1, etire=(0, 1. if k < 2 else 1.3), flou=(0 if k < 2 else 60, 0) if k >= 2 else None)
    S.onde(1330, 540, 160 + 120 * k, .8 * clamp(1 - k / 12))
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
    S.cam.r = -5
    X, Y = frappe(S, k, EN, 'poings1' if k % 6 < 3 or k < 14 else 'poings2', TN, 'ventre1', 1390, 600, 21, -1, eclair_rouge if k < 14 else lambda s, x, y: (decor(s, d=-7 * (k - 14) ** 1.6), s.lignes(14, 180, 320, .5, coul=(255, 220, 190))), 'feu', prof=9, dv=3, ejec=0., roul=-3, tenu=20, r=680, A_=60, R=320,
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
    S.lignes(18, 180, 320, .5, coul=(255, 220, 190))
    x, y = 830 + 12 * math.sin(t * .5), 540 + 10 * math.sin(t * .7)
    S.cone(x + 1900, y - 60, x + 260, y, 40, 300, ORANGE, .85)
    S.aura(x + 250, y, 330, 260, 'feu', .85, q=9, vent=1.6)
    X, Y = colle(S, EN, 'poings1' if t % 6 < 3 else 'poings2', x + 260, y + 20, 15, -1, TN, 'ventre2', prof=8)
    S.lumiere(X, Y, 260 + 30 * (t % 2), (255, 200, 120), .55, 'halo')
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
        s = kf(t, (0, .35), (h, 1.5, 'in2'))
        tour(S, s)
        S.objet('horloge', 960, 540, s, 'c', teinte=((16, 60, 60), .18, .9))
        S.objet('aiguille_h', 960, 540, s, 'c', rot=60)
        S.objet('aiguille_m', 960, 540, s, 'c', rot=300 + 60 * t / h)
        e = kf(t, (0, 34), (h, 9, 'out'))
        colle(S, EN, 'poings1', 960 + e * 12, 540 + 2 * e, e, -1, TN, 'ventre2', prof=8)
        return
    if t == h:
        return S.blanc()
    if t == h + 1:
        return S.noir_etoile(960, 540, 760)
    k = t - h - 2
    S.cam.z = kf(k, (0, 1.25), (5, 1., 'out'), (24, 1.08))
    S.cam.r = -3
    tour(S, 1.1)
    S.objet('horloge', 960, 540, 1.1, 'c')
    S.fissures(960, 540, 900, 12, 16, 14, g=clamp(.4 + k / 12))
    S.objet('aiguille_h', 960, 540, 1.1, 'c', rot=60 + 9 * math.sin(k * 2.2) * math.exp(-k / 6))
    S.objet('aiguille_m', 960, 540, 1.1, 'c', rot=359 + 14 * math.sin(k * 2.7) * math.exp(-k / 7))
    trou(S, 930, 560, 230, 14, 1.)
    S.perso(TN, 'incruste1' if k < 12 else 'incruste2', 900, 570, 13, vers=1)
    S.perso(E, '1_14', 1290, 560, 13, vers=-1)
    if k > 9:
        S.lumiere(960, 560, 200 + 70 * (k - 9), (255, 200, 90), clamp((k - 9) / 12), 'halo')
    S.debris(960, 540, k, 22, 34, coul=((240, 236, 220), (200, 150, 60), (90, 80, 90)))
    impact_devant(S, k, 960, 560, 330, A=56)
