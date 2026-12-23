"""Fin de l'acte G (coup de boule, déluge, l'horloge qui tombe, le coup final) et H (silence) — temps 178 à la fin."""
from .base import *
from .base import _e, compo
from .ab import COURSE_E
from .d import BOULE_T, COURSE_T, POING_T
from .f import PIECES, cielO, courO, courseO, rouage


@M.plan(2, sons=[(0, 'gravats', .7), (8, 'charge', .9), (8, 'dbz/aura/aura_pulsee_02', .8), (18, 'elec', .6), (24, 'cri', 1.)])
def g6_a_fond(S):
    """Écran coupé : les deux montent à fond."""
    def g(s):
        s.cam.r = -3
        decor(s, lum=.6)
        s.ton((.62, 1., .80))
        aura_x = 560
        s.aura(aura_x, 560, 420 + 12 * (s.t % 3), 560, 'vert', .95, q=10)
        s.perso(TG, '5_14' if s.t > 6 else '5_13', aura_x, 620, 18, vers=1)
        s.eclairs(aura_x, 600, 520, VERT, 5)
        s.debris(aura_x, 1040, s.t, 12, 24, g=.2, ouv=50)

    def d(s):
        s.cam.r = 3
        decor(s, lum=.68)
        s.aura(1420, 560, 420 + 12 * (s.t % 3), 560, 'feu', .95, q=10)
        s.perso(EN, 'cri1' if s.t % 4 < 2 else 'cri2', 1420, 640, 18, vers=-1)
        s.eclairs(1420, 600, 520, (255, 190, 90), 5)
        s.debris(1420, 1040, s.t, 12, 24, g=.2, ouv=50)
    S.partage(g, d, 1090, 830)
    S.secoue(1 + S.t % 2, 9, 5)
    S.zfin = 1 + .003 * S.t


@M.plan(2.5, sons=[(2, 'gros', 1.2), (20, 'dbz/divers/tonal_court_01', .5), (27, 'mega', 1.3), (27, 'mal', .8)])
def g7_coup_de_boule(S):
    """Le poing de Tango s'écrase sur son front. Erzo ne recule pas. Il l'empoigne : coup de boule."""
    t = S.t
    h = 27
    if t < h - 9:
        S.cam.r = 3
        S.cam.z = kf(t, (0, 1.12), (4, 1., 'out'), (20, 1.3, 'in2'))
        S.cam.x = kf(t, (0, 960), (20, 1080))
        S.cam.y = 520
        decor(S, z=1.7, lum=.85)
        xv, yv, X, Y = contact(T, '7_2', 560, 560, 20, 1, E, '8_18', -1, yv=650, prof=4)
        if t < 12:
            S.eclat(X, Y, 330, t, 'vert', 3, 10)
        S.perso(E, '8_18', xv, yv, 20, vers=-1)
        S.perso(T, '7_2', 560, 560, 20, vers=1)
        if t > 10:
            S.ting(xv - 80, yv - 50, 60 + 40 * (t - 10), (255, 120, 60), 1.)
        impact_devant(S, t, X, Y, 190, A=20)
        return
    if t < h:
        k = t - h + 9
        S.cam.r = kf(k, (0, 0), (9, 5))
        S.cam.z = 1.1 + .01 * k
        decor(S, z=1.7, lum=.85)
        S.perso(TN, 'garde1', 700, 610, 20, vers=1)
        S.perso(EN, 'tete1', 1180 + 5 * k, 610, 21, vers=-1)
        return
    frappe(S, t - h, EN, 'tete2', TN, 'tete_arriere1', 1200, 600, 21, -1, True, 'feu', prof=6, roul=-7, tenu=9, r=600, A_=50, R=270, dy=-1, ejec=8, z=((0, 1.25), (4, 1., 'out'), (16, 1.06)))


@M.plan(3, sons=[(0, 'rafale', 1.2), (14, 'rafale', 1.2), (0, 'cri', 1.), (33, 'mega', 1.2), (34, 'mal', .8)])
def g8_deluge(S):
    """Déluge de poings d'Erzo, puis le dernier le décolle."""
    t = S.t
    h = 30
    if t < h:
        S.cam.z = kf(t, (0, 1.15), (h, 1.02))
        S.cam.r = -3 + 1.3 * math.sin(t * .8)
        decor(S, d=-24 * t, v=24)
        x = 1250 - 4 * t
        n = t // 3
        ie = 'rafale%d' % (n % 3 + 1)
        it = ('joue1', 'ventre1', 'joue2', 'tete_arriere1', 'ventre2')[n % 5]
        xv, yv, X, Y = contact(EN, ie, x, 620, 17, -1, TN, it, 1, prof=5)
        xt = .35 * xv + .65 * (x - 560)                          # il tressaute à chaque coup sans traverser l'écran
        S.perso(TN, it, xt + 6 * (t % 2), .4 * yv + .6 * 600, 17, vers=1)
        S.perso(EN, ie, x, 620, 17, vers=-1)
        for j in range(2):
            rg = alea('del', n, j)
            S.eclat(X + rg.uniform(-60, 60), 580 + rg.uniform(-170, 170), rg.uniform(130, 220), t % 3 + 1 + j, 'feu', n + 9 * j, 8)
        S.etincelles(X, Y, t % 7, 14, 44, (255, 220, 130), t // 7, dirn=180, ouv=80)
        S.secoue(3, 16, 14)
        return
    if t < h + 3:
        S.cam.r = 6
        decor(S)
        S.perso(TN, 'joue2', 700, 610, 19, vers=1)
        S.perso(EN, 'crochet1', 1300 - 12 * (t - h), 640, 20, vers=-1)
        return
    S.cam.r = 6
    frappe(S, t - h - 3, E, '1_15', TN, 'joue1', 1330, 640, 22, -1, True, 'feu', prof=5, roul=0, tenu=9, r=560, dv=6, A_=50, ejec=12)


@M.plan(1.5, sons=[(0, 'grondement', 1.1), (0, 'dbz/divers/craquement_01', .8), (12, 'voix/film2/chann_v2_1', 1.2)])
def g9_la_tour_tombe(S):
    """Au-dessus : un pan entier de la tour se détache. Dessous : Chann."""
    t = S.t
    S.cam.r = -3
    courO(S, 600, ecole=True)
    k = kf(t, (0, 0), (S.n, 1, 'in2'))
    y = -40 + 400 * k
    ombre_ = 260 + 260 * k
    S.ombre(520, 930, ombre_, .6)
    S.perso('chann', '9_3' if t < 9 else '30_9' if t % 6 < 3 else '30_10', 520, 930, 7.5, vers=1, anc='p')
    for dx, dy, r, v in ((-300, -60, 170, 21), (300, -90, 200, 22), (-170, 180, 130, 23), (210, 170, 150, 24), (0, -230, 190, 25)):
        S.bloc(560 + dx, y + dy, r, .3 * v + .3 * k, v, lum=.82)
    S.objet('horloge', 560, y, .56, 'c', rot=-14 + 10 * k)
    S.fissures(560, y, 330, 5, 7, 9, g=.9)
    S.objet('aiguille_h', 560, y, .56, 'c', rot=46 + 10 * k)
    S.objet('aiguille_m', 560, y, .56, 'c', rot=-20 + 60 * k)
    S.debris(560, y + 200, t % 14, 10, 14, var=t // 14, dirn=90, coul=PIECES)
    S.titre('Chann: ERZO !', (255, 170, 60))


@M.plan(1, sons=[(0, 'dbz/divers/tonal_court_01', .6), (8, 'dash', 1.)])
def g10_il_choisit(S):
    """Tango est à sa merci. Il tourne la tête."""
    t = S.t
    if t < 9:
        decor(S, d=2 * t, z=2.4, flou=11, lum=.8)
        S.perso(E, '1_10' if t < 4 else '25_17', 960, 720, 40, vers=-1 if t < 4 else 1)
        S.ting(1080, 520, 60 + 50 * t, (255, 220, 150), .8) if t > 4 else None
    else:
        decor(S, d=-140 * t, v=120)
        x = kf(t, (9, 1200), (S.n, 200, 'in2'))
        S.cone(2400, 700, x, 520, 40, 260, ORANGE, .8)
        S.perso(EN, 'poings1', x, 520, 17, vers=-1, etire=(4, 1.25), flou=(60, 6))


@M.plan(2, sons=[(3, 'mega', 1.2), (3, 'crash', 1.3), (3, 'metal_gros', 1.), (8, 'verre_gros', .8)])
def g11_il_la_brise(S):
    t = S.t
    if t < 2:
        return S.noir_trace(1700, 1200, 860, 400, var=130, etoile=t == 1, ep=380, coul=(255, 232, 196))
    if t == 2:
        return S.blanc()
    k = t - 3
    S.cam.z = kf(k, (0, 1.25), (5, 1., 'out'), (30, 1.06))
    S.cam.r = 5
    cielO(S, (0, 0), nuages=False)
    X, Y = 800, 400
    if k < 8:
        S.rayons(X, Y, 30, (255, 236, 190), .7 * (1 - k / 8), r0=300)
    S.eclat(X, Y, 640, k, 'feu', 4, 16, tenu=8)
    rg = alea('morceaux')
    for j in range(13):
        a, v = rg.uniform(0, TAU), rg.uniform(12, 38)
        x, y = X + math.cos(a) * (120 + v * k), Y + math.sin(a) * (90 + v * k) + .6 * k * k
        if j % 4 == 0:
            rouage(S, x, y, rg.uniform(60, 120), k * .15 + j)
        else:
            S.bloc(x, y, rg.uniform(60, 170), k * .06 * (1 if j % 2 else -1) + j, 30 + j, lum=.85)
    S.debris(X, Y, k, 34, 48, ouv=180, coul=PIECES, taille=(12, 46))
    if k < 11:
        S.perso(E, '8_3', X + 130, Y + 250, 15, vers=-1)
    else:
        S.perso(E, '8_2', X + 130 + 4 * (k - 11), Y + 250, 15, vers=1)
    S.arc_trainee([(1700 - 60 * i, 1200 - 50 * i) for i in range(12)], 220, ORANGE, .7 * clamp(1 - k / 14))
    impact_devant(S, k, X, Y, 330, A=56)


@M.plan(1, sons=[(3, 'sol', 1.), (8, 'gravats', .9)])
def g12_chann_sauve(S):
    """Les morceaux tombent de chaque côté d'elle."""
    t = S.t
    courO(S, 560)
    S.perso('chann', '9_10', 960, 900, 8.5, vers=-1, anc='p', ombre=902)
    for j, (x, s) in enumerate(((430, 200), (1500, 230), (180, 150), (1780, 160))):
        k = t - 2 - j
        y = 900 - max(0, -k) * 170
        S.bloc(x, min(860, y), s, j, 40 + j, lum=.85)
        if k >= 0:
            S.fumee(x, 890, 190, k, 24, var=j, n=11)
            S.debris(x, 860, k, 8, 26, var=j)
            S.secoue(k, 30, 9)


def enlace(S, x, y, e):
    """Tango tient Erzo par derrière : Erzo, dos à lui, regarde vers la droite et se débat."""
    fx, fy = repere(TN, 'enserre1', 'frappe', 1)
    tx, ty = repere(EN, 'enserre1', 'touche', 1)
    X, Y = x + fx * e, y + fy * e
    S.perso(EN, 'enserre1', X - tx * e + 40, Y - ty * e, e, vers=1)
    S.perso(TN, 'enserre1', x, y, e, vers=1)
    return X, Y


@M.plan(1.5, sons=[(0, 'claque', 1.2), (0, 'dbz/divers/tonal_glisse_01', .4), (4, 'voix/film2/chronox_v2_6', 1.1)])
def g13_par_derriere(S):
    """Deux bras se referment sur lui, par derrière."""
    t = S.t
    S.cam.z = kf(t, (0, 1.2), (4, 1., 'out'), (S.n, 1.12))
    S.cam.r = -4
    decor(S, d=1.5 * t, z=1.9, flou=5, lum=.8)
    X, Y = enlace(S, 800 + 3 * (t % 2), 620, 19)
    if t < 5:
        S.lumiere(X, Y, 300 * (1 - t / 5), BLANC, 1., 'halo')
    S.eclairs(X, Y, 300, VERT, 3)
    S.titre('Tango: T\'aurais dû me finir.', TANGO_C)


@M.plan(1, sons=[(3, 'mega', 1.3), (3, 'mal', 1.)])
def g14_ventre(S):
    t = S.t
    S.cam.r = 6
    if t < 3:
        decor(S)
        S.perso(EN, 'enserre1', 1220, 610, 19, vers=1) if t < 1 else S.perso(EN, 'joue2', 1240, 610, 19, vers=-1)
        return elan(S, t, 3, T, '7_1', 200, 580, 640, 21, 1, VERT)
    frappe(S, t - 3, T, '7_2', EN, 'ventre1', 590, 640, 21, 1, True, 'vert', prof=6, dy=-1, roul=0, tenu=12, r=600, etin=(200, 255, 170), A_=52, R=280, ejec=3)


@M.plan(1.5, sons=[(0, 'dbz/charge/charge_montee_02', .7), (14, 'souffle', 1.3), (16, 'cri', .9)])
def g15_souleve(S):
    """Tango l'emporte au-dessus des nuages, à bout de bras."""
    t = S.t
    S.cam.r = kf(t, (0, 4), (S.n, -8))
    S.cam.z = kf(t, (0, 1.), (S.n, 1.2, 'in2'))
    cielO(S, (0, -60), ny=700)
    S.lumiere(960, 300, 800, (255, 220, 150), .7, 'halo')
    y = 640 - 2 * t
    S.cone(930, 1500, 930, y + 120, 30, 200, VERT, .5)
    S.aura(950, y, 300, 380, 'vert', .8, q=9)
    colle(S, TN, 'saisit2', 930, y + 60, 15, 1, EN, 'souleve3', prof=1, tr=2 * (t % 2))
    S.eclairs(960, y - 100, 460, VERT, 4)


def colle_pieds(S, x, y, e):
    """Les deux semelles de Tango posées en (x, y)."""
    fx, fy = repere(TN, 'ecrase_pieds1', 'frappe', 1)
    S.perso(TN, 'ecrase_pieds1', x - fx * e, y - fy * e, e, vers=1)


@M.plan(3.93, sons=[(0, 'dash', 1.2), (12, 'gros', 1.1), (13, 'mal', .7), (20, 'dbz/charge/charge_montee_04', .8), (34, 'dash', 1.), (44, 'cri', .8)])
def g16_chute_finale(S):
    """La même chute que tout à l'heure, à l'envers des rôles : Erzo dessous, Tango dessus."""
    t = S.t
    if t < 30:
        S.cam.r = kf(t, (0, -10), (30, -4))
        cielO(S, (0, 140), x0=1200)
        S.lignes(26, 90, 320, .55, coul=(255, 236, 200))
        ye = 700 + 14 * math.sin(t * .7)
        S.cone(1010, ye - 1400, 1010, ye, 30, 420, VERT, .8)
        i = 'projete1' if t % 8 < 4 else 'projete2'
        S.perso(EN, i, 1000, ye, 13, vers=-1)
        tx, ty = repere(EN, i, 'touche', -1)
        if t < 12:
            S.perso(TG, '5_11', 1000 + tx * 13, ye - kf(t, (0, 760), (12, 430, 'in2')), 13, vers=1)
        else:
            colle_pieds(S, 1000 + tx * 13, ye + (ty - 2) * 13, 13)       # les deux semelles sur le ventre d'Erzo
            S.lumiere(1000 + tx * 13, ye + ty * 13, 260 * clamp(1 - (t - 12) / 6), BLANC, 1., 'halo') if t < 18 else None
        S.eclairs(960, 560, 520, VERT, 4)
        return
    k, n = t - 30, S.n - 30
    S.cam.r = kf(k, (0, 24), (n, -6))
    S.cam.z = kf(k, (0, .55), (n, 3.4, 'in'))
    S.fond('sol_dessus', 1500, -1300, 1.7, p=1.)
    S.ton(**SOL_OR)
    S.ton((.82, .82, .86))
    S.cam.z = 1.
    S.concentration(960, 540, 60, 480, .6)
    e = kf(k, (0, 17), (n, 7, 'lin'))
    S.ombre(960, 560, 50 + 170 * k / n, .6)
    S.cone(300, -500, 950, 520, 380, 110, VERT, .8)
    i = 'projete1' if t % 8 < 4 else 'projete2'
    S.perso(EN, i, 980, 600, e, vers=-1)
    tx, ty = repere(EN, i, 'touche', -1)
    colle_pieds(S, 980 + tx * e, 600 + (ty - 2) * e, e)
    S.secoue(1 + t % 2, 6 + 14 * k / n, 6)


# =================================================================== H : la musique s'arrête net
@M.plan(6.2, sons=[(0, 'explose', 1.6), (0, 'mega', 1.3), (4, 'grondement', .8), (16, 'gravats', 1.), (40, 'cailloux', .8), (70, 'cailloux', .5), (30, 'ambiance/vent/vent_parc_01', .7)])
def h1_beton(S):
    """Écrasé. Plus de musique : la poussière, les cailloux qui retombent."""
    t = S.t
    if t < 2:
        return S.blanc()
    if t < 9:
        return S.silhouettes([(EN, 'ecrase1', 980, 800, 8, -1, 0), (TN, 'ecrase_pieds1', 950, 640, 8, 1, 0)], x=960, larg=(80 + 60 * (t - 2), 360 + 180 * (t - 2)), sol=890)
    k = t - 9
    S.cam.z = kf(k, (0, 1.3), (12, 1., 'out'), (110, 1.08))
    courO(S, 520)
    S.ton((.74, .74, .80), (12, 10, 14), .9)
    X, Y = 960, 820
    S.fissures(X, Y + 20, 1150, 20, 22, 16, plat=.27, g=clamp(k / 5))
    S.objet('cratere', X, Y + 30, .95, 'c', sy=.34)
    if k > 14:
        S.perso(EN, 'a_terre1', X + 30, Y + 66, 8, vers=-1, anc='p', lum=.9)
        S.perso(TG, '10_0' if k > 60 else '8_0', X - 330, Y + 50, 8, vers=1, anc='p', ombre=Y + 52) if k > 40 else None
    r = kf(k, (0, 200), (14, 900, 'out'), (60, 1100))
    al = kf(k, (0, 1.), (7, .85), (18, 0.))
    for j in range(9):
        a = math.radians(-180 + 22.5 * j)
        S.fumee(X + math.cos(a) * r * .85, Y + math.sin(a) * r * .28, 230 + 2 * k, k * .78 + j % 3, 40, var=j, n=15, coul='gris' if j % 2 else 'creme')
    S.lumiere(X, Y, r, BLANC, al, 'boule', sy=.7)
    S.onde(X, Y, r * 1.3, .8 * al)
    S.debris(X, Y, k, 44, 52, g=1.1, taille=(12, 62), sol=1000)
    S.secoue(k, 90, 34)


@M.plan(6.4, sons=[(4, 'voix/combat_hommes/effort_tension_homme_03', .5), (20, 'combat/pas/reception_lourde_01', .4), (0, 'ambiance/vent/vent_parc_01', .8)])
def h2_silence(S):
    """Gros plan : Erzo ne bouge plus. Tango s'éloigne. Noir."""
    t = S.t
    m = 44
    if t < m:
        S.cam.z = kf(t, (0, 1.), (m, 1.1, 'lin'))
        S.fond('sol_dessus', 700, -300, 1.6, p=.7)
        S.ton((.46, .42, .50))
        S.fissures(960, 760, 900, 22, 14, 18)
        S.lumiere(700, 200, 900, (255, 190, 120), .3, 'halo')
        S.perso(EN, 'a_terre2' if 8 < t < 28 else 'a_terre1', 980, 860, 25, vers=-1, anc='p', lum=.92)       # il essaie de se relever… et retombe
        for j in range(3):
            S.fumee(300 + 700 * j, 1000, 200, (t * .5 + j * 9) % 34, 34, var=j, n=9, coul='gris')
    else:
        k = t - m
        courO(S, 520)
        S.ton((.70, .70, .78), (10, 8, 12), .92)
        S.objet('cratere', 1160, 850, .8, 'c', sy=.34)
        S.perso(EN, 'a_terre1', 1180, 888, 7.5, vers=-1, anc='p', lum=.86)
        S.perso(TG, boucle(ids('tango', '4_0', '4_7'), t, 6), 740 - 3.2 * k, 930, 10, vers=-1, anc='p', ombre=932)
        for j in range(4):
            S.fumee(200 + 520 * j, 980, 170, (k * .5 + j * 8) % 34, 34, var=j, n=8, coul='gris')
        S.assombrit(clamp((S.n - 2 - t) / 26))
