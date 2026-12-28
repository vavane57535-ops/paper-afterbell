"""Alice, la reine en couleur : chevelure acajou jusqu'aux genoux, robe de cour noire et cramoisie, couronne d'or, tentacules d'encre."""
from patrons import *
ENCRE = '#16080f'; NOIR, NOIR2, ROUGE, CRAMOISI, OR, PEAU, CHEV, CHEV2, CHEV3 = '#2a1c2e', '#1d1220', '#c0203a', '#7c1329', '#f2b632', '#fdeceb', '#6e2f22', '#a4553a', '#4a1b17'
def fabrique():
    s = rig(H=2.10, tete=.42, epaule=.128, hanche=.078, jambe=.53, bras=.33, avant=.31, main=.112, pied=.20, cou=.13); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .208, 0); R = V3(.196, .206, .186); tp = crane(Hc, R); ch = []; so = {}
    # ── tête ──
    tete = boule('tete', Hc, R, PEAU, 'tete', n=32, m=22, deforme=lambda d: np.stack([1 - .13 * np.maximum(-d[:, 1], 0) ** 2.2, np.where(d[:, 1] < 0, 1 + .05 * np.maximum(d[:, 2], 0) * np.maximum(-d[:, 1], 0), 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    M.append(tuyau('cou', [(0, ny + .06, -.008), (0, sy - .05, -.012)], [(0, .047, .046), (.5, .043, .043), (1, .056, .05)], PEAU, ['tete', 'cou', 'torse'], n=16, anneaux=7, plume=.7))
    # ── cheveux ──
    LONG, COURT = (.30, 1.15), (.24, .40)
    def reflets(c, y, h, col=CHEV2): c.forme([(-2, y + h * .3), (24, y + h * .1), (44, y - h * .15), (70, y + h * .2), (96, y - h * .1), (128, y + h * .15), (182, y), (182, y + h * .45), (150, y + h * .9), (132, y + h * .55), (112, y + h * 1.5), (92, y + h * .7), (72, y + h * 1.15), (52, y + h * .6), (30, y + h), (-2, y + h * .7)], col)
    def pc(c):
        c.fond(CHEV); c.degrade(.45, 1., CHEV3, 0., .8); reflets(c, .22, .12); c.trait([(62, .03), (66, .36), (78, .70), (88, .97)], 5.5, ENCRE, (.1, 1, .9, .2)); c.trait([(118, .30), (110, .62), (95, .95)], 4.6, ENCRE, (.05, 1, .2)); c.trait([(268, .1), (270, .9)], 4, ENCRE)
    def pl(c):
        c.fond(CHEV); c.degrade(.40, 1., CHEV3, 0., .9); reflets(c, .20, .055); reflets(c, .56, .03, '#7f382c'); c.trait([(58, .02), (62, .25), (70, .60), (86, .97)], 7, ENCRE, (.1, 1, .8, .2)); c.trait([(120, .16), (122, .40), (112, .70), (95, .96)], 6, ENCRE, (.05, 1, .8, .1)); c.trait([(34, .34), (38, .52), (50, .68)], 4.6, ENCRE, (.05, 1, .05)); c.trait([(250, .1), (262, .5), (270, .95)], 6, ENCRE)
    def pcal(c):
        c.fond(CHEV); y = .30; c.forme([(q, y + (.035 if i % 2 else -.01)) for i, q in enumerate(range(-190, 191, 19))] + [(q, y + (.105 if i % 2 else .055)) for i, q in enumerate(range(190, -191, -19))], CHEV2)
        for q in (-160, -128, -100, -70, 66, 104, 136, 166): c.trait([(q, .12), (q * 1.02, .34), (q * 1.01, .62)], 4, ENCRE, (.1, 1, .1))
    M.append(boule('calotte', Hc + [0, .012, -.012], R * [1.09, 1.10, 1.13], pcal, 'tete', n=28, m=17, deforme=lambda d: 1 - .19 * ss(.0, .16, d[:, 2] - .22 - .70 * np.maximum(d[:, 1], 0) ** 1.4 + .30 * np.maximum(-d[:, 1], 0))))
    L = lambda nom, P, w, ep=.36, n=13, att='tete', dehors=None, **k: M.append(meche(nom, P, w, ep, dehors or ('c', Hc - [0, .03, .02]), pc, att, COURT, n=n, feuille='frange', dens=2.2, **k))
    def longue(nom, P, w, ep, dehors, n=17, os=5, souple=(70, 6, .5, 1.2)): l = chaine_os(s, nom, 'tete', P[1:], os); ch.append(l); so[l[0]] = dict(raide=souple[0], amorti=souple[1], max=souple[2], poids=souple[3]); M.append(meche(nom, P, w, ep, dehors, pl, ('chaine', ['tete', *l]), LONG, n=n, feuille='longs', dens=1.1, c=8))
    # masse du dos : grandes mèches ondulées qui s'évasent en pointes jusqu'aux genoux
    for i, (az, x, z, y, w, e, o) in enumerate(((180, .0, -.31, .60, .125, .02, .03), (158, .115, -.29, .74, .115, .10, -.03), (-158, -.115, -.29, .68, .115, -.10, .03), (132, .215, -.24, .88, .105, .20, .035), (-132, -.215, -.24, .82, .105, -.20, -.035), (108, .262, -.155, 1.06, .085, .22, -.03), (-108, -.262, -.155, .98, .085, -.22, .03))):
        t = math.radians(az); P = [tp(az, 56, 1.0), tp(az, 16, 1.18), (x, ny - .06, z), (x * 1.06 + o, sy - .26, z - .03), (x * 1.10 - o * .8, (sy + y) / 2 - .10, z - .05), (x * 1.16 + e * .45 + o * .6, y + .20, z - .07), (x * 1.2 + e * 1.15, y, z - .03)]; longue(f'do{i}_', P, [w * .5, w * .95, w, w * .92, w * 1.02, w * .72, 0], .30, (math.sin(t) * .9, .05, math.cos(t)))
    # longues mèches de devant, ondulées, par-dessus les épaules
    for g, y in ((1, 1.00), (-1, .90)): P = [tp(92 * g, 46, 1.05), tp(86 * g, 6, 1.15), (g * .212, ny - .02, .070), (g * .176, sy - .15, .148), (g * .214, sy - .37, .150), (g * .180, y + .13, .190), (g * .262, y, .215)]; longue(f'de{"GD"[g < 0]}_', P, [.03, .054, .060, .054, .060, .044, 0], .42, (g * .75, .1, .75), 22, 5)
    # raie à gauche ; grande vague qui cache l'œil droit et repart en crochet
    L('vague0', [tp(26, 80, 1.05), tp(6, 58, 1.19), tp(-13, 34, 1.25), tp(-20, 8, 1.25), tp(-26, -18, 1.27), tp(-38, -40, 1.40), tp(-60, -44, 1.78)], [.05, .088, .098, .086, .060, .036, 0], .30, 18)
    L('vague1', [tp(22, 82, 1.06), tp(-30, 60, 1.21), tp(-50, 32, 1.29), tp(-56, 2, 1.31), tp(-58, -28, 1.40), tp(-66, -48, 1.66), tp(-80, -46, 2.10)], [.05, .084, .092, .084, .062, .038, 0], .32, 18)
    L('vague2', [tp(12, 82, 1.05), tp(-66, 54, 1.19), tp(-82, 24, 1.25), tp(-84, -8, 1.28), tp(-80, -34, 1.44), tp(-86, -46, 1.84)], [.05, .078, .080, .066, .044, 0], .34, 15)
    L('pointe', [tp(26, 78, 1.06), tp(16, 56, 1.24), tp(2, 34, 1.31), tp(-3, 12, 1.30), tp(3, -10, 1.19)], [.03, .052, .050, .030, 0], .34, 14)
    L('gau0', [tp(20, 80, 1.05), tp(46, 60, 1.20), tp(62, 36, 1.26), tp(67, 8, 1.26), tp(65, -20, 1.29), tp(68, -44, 1.48), tp(80, -46, 1.92)], [.045, .072, .072, .058, .042, .030, 0], .34, 17)
    L('gau1', [tp(18, 80, 1.04), tp(76, 56, 1.17), tp(86, 26, 1.23), tp(88, -6, 1.26), tp(84, -34, 1.42), tp(90, -48, 1.80)], [.05, .078, .078, .064, .042, 0], .34, 15)
    L('petite', [tp(28, 82, .99), tp(28, 60, 1.23), tp(26, 42, 1.29), tp(18, 24, 1.21)], [.030, .046, .034, 0], .34, 12)
    L('petite2', [tp(28, 82, .99), tp(42, 58, 1.23), tp(50, 38, 1.29), tp(51, 18, 1.27), tp(43, 5, 1.19)], [.030, .048, .040, .024, 0], .34, 13)
    M.append(meche('epi', [(-.03, ny + .42, .0), (-.095, ny + .490, .02), (-.175, ny + .490, .03), (-.235, ny + .425, .035)], [.013, .026, .020, 0], .5, (0, .3, 1), pc, 'tete', COURT, n=12, feuille='frange', dens=2.2))
    # ── couronne ──
    co = V3(.028, Hc[1] + R[1] * 1.045, .012); X, Y, Z = nz(V3(1, -.13, 0)), nz(V3(.13, 1, .10)), None; Z = np.cross(X, Y)
    def cour(A, T):
        t = np.radians(A); pic = 1 - tri(A / 60.); av = .5 + .5 * np.cos(t); h = .030 + (.052 + .026 * av) * (1 - pic) ** 1.0; r = .076 + .020 * (1 - T); y = h * (1 - T); return co + X * (np.sin(t) * r)[..., None] + Z * (np.cos(t) * r)[..., None] + Y * (y - .012)[..., None]
    M += nappe('couronne', cour, -180, 180, 48, 4, .007, lambda c: (c.fond(OR), c.bande(.74, 1.01, '#c98420'), c.ligne([(-180, .74), (180, .74)], 3), *[c.forme(cercle(a, .87, 5, 10, .07), '#ffe08a', trait=2) for a in range(-150, 180, 60)]), 'tete', '#b87518', ferme=True, brille=.9)
    for a in range(0, 360, 60): t = math.radians(a + 0); pass
    for a in range(-150, 180, 60): t = math.radians(a); av = .5 + .5 * math.cos(t); M.append(boule('perle', co + X * math.sin(t) * .099 + Z * math.cos(t) * .097 + Y * (.021 + .052 + .026 * av), .0105, '#fff0c4', 'tete', n=8, m=6, plume=.7, brille=.8))
    M.append(extrude('gemme', [(0, .026), (.018, .006), (.012, -.018), (-.012, -.018), (-.018, .006)], .016, .006, (co + Z * .099 + Y * .022, X, nz(Y + Z * -.15)), lambda c: (c.fond('#e0223f'), c.forme([(.3, .1), (.55, .35), (.3, .6), (.1, .45)], '#ff8a94')), 'tete', brille=1., lueur=.35))
    # ── buste ──
    def pb(c):
        c.fond(NOIR)
        for g in (1, -1):
            c.trait([(g * 62, .10), (g * 44, .34), (g * 30, .60), (g * 17, .98)], 4.6); c.trait([(g * 96, .24), (g * 88, .6), (g * 92, .98)], 4.2); c.trait([(g * 128, .16), (g * 146, .5), (g * 158, .98)], 4.2)
            c.trait([(g * 60, .50), (g * 48, .54), (g * 38, .53)], 3.4); c.trait([(g * 74, .66), (g * 60, .70), (g * 48, .68)], 3.2)
        c.forme([(-34, -.02), (34, -.02), (30, .10), (0, .335), (-30, .10)], CRAMOISI, trait=5); c.forme([(-34, -.02), (34, -.02), (31, .05), (0, .26), (-31, .05)], ROUGE)
        c.trait([(-20, .06), (-7, .16), (0, .24)], 3); c.trait([(20, .06), (7, .16), (0, .24)], 3); c.ligne([(0, .335), (0, 1)], 3.4)
        c.ligne([(-34, -.02), (-30, .10), (0, .345), (30, .10), (34, -.02)], 3.2, OR)
    M.append(tuyau('buste', [(0, sy + .010, -.012), (0, sy - .18, -.004), (0, hy + .10, 0)], [(0, .054, .052), (.07, .098, .068), (.16, .126, .084), (.30, .126, .096), (.42, .118, .096), (.62, .094, .078), (.76, .086, .070), (.90, .096, .078), (1, .108, .086)], pb, ['bassin', 'colonne', 'torse'], n=28, anneaux=18, sq=2.15, net=.12, dur=.05))
    for y in (sy - .205, sy - .268, sy - .331): M.append(boule('bouton', (0, y, float(np.interp(y, [sy - .36, sy - .30, sy - .20], [.076, .086, .097])) ), (.0125, .0125, .008), OR, 'torse' if y > sy - .28 else 'colonne', n=10, m=7, plume=.7, brille=.8))
    # col dressé, doublé de rouge
    def col(A, T): t = np.radians(A); h = .055 + .055 * np.abs(np.sin(t * .5)) ** .7 + .045 * np.exp(-((np.abs(A) - 58) / 16) ** 2); r = .064 + .050 * (1 - T) ** 1.3; dv = .012 * np.maximum(np.cos(t), 0); return np.stack([np.sin(t) * r * 1.12, sy - .012 - .022 * np.maximum(np.cos(t), 0) + h * (1 - T), np.cos(t) * r * .95 - .010 + dv], -1)
    M += nappe('col', col, 24, 336, 30, 4, .008, lambda c: (c.fond(NOIR), c.ligne([(24, .05), (336, .05)], 5, OR), c.trait([(120, .2), (124, .9)], 3), c.trait([(236, .2), (232, .9)], 3)), ['cou', 'torse'], ROUGE, dur=.02)
    # ── manches bouffantes, avant-bras ajusté, manchette en pointe ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; P = [a - d * .045 + [0, .006, 0], a, b, w]
    def pm(c):
        c.fond(NOIR)
        for A, e in ((-150, 4), (-105, 4.4), (-60, 4.8), (-20, 5), (22, 5), (64, 4.8), (108, 4.4), (150, 4)): c.trait([(A * .8, .02), (A, .12), (A * .9, .275)], e)
        c.forme([(-185, .283), (185, .283), (185, .315), (-185, .315)], ROUGE, trait=3.4); c.ligne([(-185, .299), (185, .299)], 2.4, OR)
        c.trait([(-40, .50), (-4, .53), (34, .51)], 4); c.trait([(-20, .57), (14, .585)], 3.4); c.trait([(130, .49), (172, .53)], 4); c.trait([(-160, .53), (-120, .5)], 4); c.trait([(86, .36), (92, .7), (88, .96)], 3.2)
    m = tuyau('manche_G', P, [(0, .036, .040), (.05, .084, .082), (.12, .104, .098), (.21, .100, .094), (.275, .056, .054), (.30, .046, .045), (.33, .047, .046), (.46, .041, .041), (.54, .044, .043), (.64, .043, .042), (.9, .034, .034), (1, .031, .031)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=19, net=.15, dur=.022); M += [m, reflet(m)]
    ex = nz(np.cross((0, 0, 1), d)); ez = V3(0, 0, 1)
    def manch(A, T): t = np.radians(A); pt = 1 - tri(A / 60.); r = .036 + .052 * T ** 1.5; l = .125 + .040 * pt * 1.0 + .035 * np.cos(t - math.pi / 2) ** 2; o = w - d * .105; return o + d * (T * l)[..., None] + ex * (np.sin(t) * r)[..., None] + ez * (np.cos(t) * r)[..., None]
    for m in nappe('manchette_G', manch, -180, 180, 36, 5, .006, lambda c: (c.fond(NOIR), c.ligne([(-180, .90), (180, .90)], 5.5, OR), c.ligne([(-180, .06), (180, .06)], 3), *[c.trait([(q, .1), (q, .8)], 3, plein=(.1, 1, .1)) for q in range(-150, 180, 60)]), 'avant_G', CRAMOISI, ferme=True): M += [m, reflet(m)]
    # ── mains : longs doigts noirs, ongles rouges ──
    mm = s.main; no = V3(-math.sin(ANG), -math.cos(ANG), 0)
    def pmain(c): c.fond(NOIR2)
    pa = boule('paume_G', w + d * mm * .48 + no * .004, (.020, mm * .56, .040), NOIR2, 'main_G', n=16, m=10, rot=np.stack([no, -d, ez], 1), plume=.8); M += [pa, reflet(pa)]
    for j, (o, l, r) in enumerate(((.31, 1.30, .0105), (.10, 1.55, .0112), (-.11, 1.45, .0108), (-.31, 1.15, .0098))):
        A0 = w + d * mm * .72 + ez * o * mm * .9; A1 = w + d * mm * (.95 + l * .48) + ez * o * mm * 1.35 + no * mm * .10; A2 = w + d * mm * (.95 + l * .98) + ez * o * mm * 1.50 + no * mm * .34; A3 = A2 + d * mm * .36 + no * mm * .24
        for m in (tuyau(f'doigt{j}_G', [A0, (A0 + A1) / 2, A1, (A1 + A2) / 2, A2], [(0, r * 1.15, r * 1.15), (.28, r * .92, r * .92), (.5, r * 1.12, r * 1.12), (.78, r * .80, r * .80), (1, r * .72, r * .72)], NOIR2, ['main_G', 'doigts_G'], n=8, anneaux=8, net=0, plume=.7, dur=.012), tuyau(f'ongle{j}_G', [A2 - (A3 - A2) * .28, A3], [(0, r * .88, r * .88), (.45, r * .70, r * .70), (1, .0008, .0008)], ROUGE, 'doigts_G', n=8, anneaux=4, net=0, plume=.6, brille=.7)): M += [m, reflet(m)]
    A0, A1, A2 = w + d * mm * .28 + ez * mm * .26, w + d * mm * .70 + ez * mm * .66 + no * mm * .06, w + d * mm * 1.22 + ez * mm * .84 + no * mm * .20; A3 = A2 + (A2 - A1) * .52 + no * mm * .1
    for m in (tuyau('pouce_G', [A0, A1, A2], [(0, .015, .015), (.5, .0125, .0125), (1, .0085, .0085)], NOIR2, ['main_G', 'pouce_G'], n=8, anneaux=6, net=0, plume=.7, dur=.012), tuyau('onglep_G', [A2 - (A3 - A2) * .28, A3], [(0, .0100, .0100), (.45, .0078, .0078), (1, .0008, .0008)], ROUGE, 'pouce_G', n=8, anneaux=4, net=0, plume=.6, brille=.7)): M += [m, reflet(m)]
    # ── jupe de cour : dessous cramoisi plissé, dessus noir ouvert devant avec traîne ──
    y0 = hy + .175; prof = lambda T: 1 - (1 - T) ** 1.7
    def dessous(A, T): t = np.radians(A); f = .5 - .5 * np.cos(t); bas = .115 - .02 * f; pli = 1 - tri(A / 15.); y = y0 - .05 + (bas + .055 * (1 - pli) * T ** 3 - y0 + .05) * T; r = .085 + (.275 + .05 * f - .085) * prof(T) + .016 * (pli - .5) * T; return np.stack([np.sin(t) * r * 1.05, y, np.cos(t) * r - .01], -1)
    def dessus(A, T): t = np.radians(A); f = .5 - .5 * np.cos(t); av = np.exp(-(np.minimum(A, 360 - A) / 42) ** 2); dent = 1 - tri(A / 20.); y = y0 + (.21 - .17 * f ** 1.5 + .05 * av - y0) * T + .075 * (1 - dent) * T ** 4; r = .092 + (.325 + .18 * f ** 2 - .092) * prof(T) + .020 * (dent - .5) * T; return np.stack([np.sin(t) * r * (1.06 - .06 * f), y, np.cos(t) * r - .01 - .05 * f * T], -1)
    JU = []
    for i, (q, pere, g) in enumerate(((22, 'cuisse_G', '_G'), (68, 'cuisse_G', '_G'), (112, 'cuisse_G', '_G'), (158, 'bassin', '_G'), (-158, 'bassin', '_D'), (-112, 'cuisse_D', '_D'), (-68, 'cuisse_D', '_D'), (-22, 'cuisse_D', '_D'))):
        l = chaine_os(s, f'ju{i}', pere, [np.asarray(dessus(np.array(q % 360.), np.array(t))) * [1, 1, 1] for t in (.18, .45, .72, .98)], 3, g); JU += l; ch.append(l); so[l[0]] = dict(raide=52, amorti=7, max=.52, poids=1.7)
    def pde(c):
        c.fond(CRAMOISI); c.degrade(0, .45, '#3d0a18', .75, 0)
        for i in range(24): q = i * 15 + 7.5; c.trait([(q, .02), (q, .5), (q, .93)], 7, ENCRE, (.2, 1, .3)); c.trait([(q - 7.5, .30), (q - 7.5, .80)], 10, ROUGE, (.05, 1, .1))
    M += nappe('jupon', dessous, 0, 360, 72, 7, 0, pde, ['bassin', 'colonne', *JU], ferme=True, dur=.05, dens=.45)
    def pdd(c):
        c.fond(NOIR)
        for i in range(8): q = 34 + i * 40; c.forme([(q, .02), (q + 9, .5), (q + 13, 1.02), (q - 5, 1.02), (q - 3, .5)], NOIR2, True)
        for i in range(17): q = 20 + i * 20; c.trait([(q, .03), (q + (3 if i % 2 else -3), .4), (q, .88)], 9 if i % 2 else 6, ENCRE, (.15, 1, .7, .1))
        for q in (52, 88, 140, 212, 268, 310): c.trait([(q - 7, .30), (q - 3, .44), (q - 5, .60)], 6, '#4b3654', (.05, 1, .05))
        bord = [16 + 328 * i / 68 for i in range(69)]; c.forme([(10, 1.05), *[(q, .945) for q in bord], (350, 1.05)], ROUGE); c.ligne([(q, .945) for q in bord], 6); c.ligne([(q, .895) for q in bord], 6.5, OR)
        for g, q in ((1, 16), (-1, 344)): c.forme([(q, -.02), (q + g * 5.5, -.02), (q + g * 5.5, 1.02), (q, 1.02)], ROUGE); c.ligne([(q + g * 5.5, 0), (q + g * 5.5, .94)], 6); c.ligne([(q + g * 8, 0), (q + g * 8.4, .90)], 5, OR)
    M += nappe('robe', dessus, 16, 344, 82, 9, .010, pdd, ['bassin', 'colonne', *JU], CRAMOISI, dur=.05, dens=.62)
    # ceinture en pointe
    M.append(tuyau('taille', [(0, y0 + .030, 0), (0, y0 - .040, 0)], [(0, .092, .076), (.2, .100, .083), (.8, .108, .090), (1, .100, .084)], lambda c: (c.fond(CRAMOISI), c.ligne([(-180, .12), (180, .12)], 3.6, OR), c.ligne([(-180, .88), (180, .88)], 3.6, OR), c.trait([(-60, .4), (-30, .55), (-8, .5)], 3), c.trait([(60, .4), (30, .55), (8, .5)], 3)), ['bassin', 'colonne'], n=28, anneaux=5, net=.4))
    M.append(extrude('boucle', [(0, .036), (.026, 0), (0, -.046), (-.026, 0)], .016, .006, ((0, y0 - .008, .092), (1, 0, 0), (0, 1, -.06)), lambda c: (c.fond(OR), c.forme([(.5, .18), (.80, .45), (.5, .80), (.20, .45)], '#e0223f', trait=4)), ['bassin'], brille=.8))
    # ── jambes et bottines ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']; m = tuyau('jambe_G', [h + [0, .02, 0], k, an + [0, .02, 0]], [(0, .074, .080), (.35, .054, .058), (.5, .044, .046), (.62, .046, .050), (.9, .030, .032), (1, .032, .036)], NOIR2, ['cuisse_G', 'jambe_G'], n=10, anneaux=9, net=.1); m.v[:, 0] = np.maximum(m.v[:, 0], .006); M += [m, reflet(m)]
    o = V3(an[0], 0, an[2]); m = tuyau('bottine_G', [o + [0, .175, -.004], o + [0, .085, -.004], o + [0, .052, .045], o + [.004, .026, .130], o + [.006, .010, .215]], [(0, .042, .044), (.10, .037, .040), (.34, .038, .046), (.55, .040, .036), (.82, .034, .022), (1, .004, .005)], lambda c: (c.fond(NOIR), c.ligne([(-180, .05), (180, .05)], 4, ROUGE), *[c.ligne([(-26, t), (26, t + .04)], 3, OR) for t in (.12, .2, .28)]), ['jambe_G', 'pied_G', 'orteil_G'], n=12, anneaux=12, net=.1, lisse_chemin=1, devant=(0, .3, 1), dur=.02); M += [m, reflet(m)]
    m = tuyau('talon_G', [o + [0, .060, -.030], o + [0, .0, -.040]], [(0, .024, .026), (1, .011, .012)], CRAMOISI, 'pied_G', n=10, anneaux=4); M += [m, reflet(m)]
    # ── tentacules d'encre dans le dos ──
    def pt(c):
        c.fond('#1a0f1d')
        for i in range(15): t = .10 + i * .06; r = 1 - t * .7; c.forme(cercle(180 if i % 2 else 172, t, 26 * r, 10, .016 * r), CRAMOISI, trait=2.4); c.forme(cercle(-180 if i % 2 else -188, t, 26 * r, 10, .016 * r), CRAMOISI, trait=2.4)
        c.trait([(30, .02), (36, .5), (30, .95)], 7, '#4a2f52', (.1, 1, .1)); c.trait([(-20, .05), (-26, .3), (-20, .55)], 4, '#4a2f52', (.1, 1, .1))
    def spirale(P, c, r, a0, tours, n=9): return P + [(c[0] + math.cos(a0 + tours * 2 * math.pi * i / n) * r * (1 - .72 * i / n), c[1] + math.sin(a0 + tours * 2 * math.pi * i / n) * r * (1 - .72 * i / n), c[2] + .05 * i / n) for i in range(n + 1)]
    T1 = spirale([(.05, sy - .10, -.09), (.20, sy - .08, -.33), (.46, sy + .08, -.42), (.70, sy + .32, -.36)], (.62, sy + .62, -.26), .125, -.1, .92); T2 = spirale([(.05, sy - .24, -.08), (.28, sy - .36, -.34), (.60, sy - .38, -.42), (.90, sy - .20, -.32)], (.86, sy + .08, -.16), .115, -.2, .95); T3 = spirale([(.04, sy - .36, -.08), (.24, sy - .60, -.36), (.50, sy - .78, -.44), (.76, sy - .78, -.36)], (.80, sy - .56, -.20), .10, -1.1, .95)
    for i, (T, r) in enumerate(((T1, 1.), (T2, .92), (T3, .84))):
        for g in (1, -1):
            P = [(g * x * (1 if g > 0 else .95), y + (0 if g > 0 else (.10, -.05, .06)[i] * min(1, abs(x) / .7)), z) for x, y, z in T]; l = chaine_os(s, f'te{i}{"GD"[g < 0]}', 'torse', P, 7); ch.append(l); so[l[0]] = dict(raide=46, amorti=4.5, max=.45, poids=.15); M.append(corde('tent', P, [.050 * r, .056 * r, .052 * r, .045 * r, .035 * r, .023 * r, .001], pt, ('chaine', ['torse', *l]), n=9, anneaux=24, fin=1.7, devant=(0, .2, 1), feuille='tentacule', plume=1.1, brille=.10))
    fard = [dict(f='poly', p=[(.600, .44), (.66, .395), (.76, .40), (.845, .47), (.80, .56), (.72, .625), (.62, .59), (.565, .55)], col='#b0465e', a=.20), dict(f='ligne', p=[(.715, .625), (.722, .665), (.716, .70)], col='#8a0f22', l=.007, a=.9)]
    V_ = dict(trait='#1c0a12', peau=PEAU, oeil=dict(x=.200, y=.530, l=.158, h=.150, t=.0145, iris='#8a0f22', pupille='#1e0308', forme='fente', rx=.42, ry=.86, repos=.50, queue=-.20, iy=-.04, vers=.0, cils=3, lueur='#ff9aa2', cerne='#c98592'), oeilD=dict(blanc='#1a060c', iris='#ff2b3a', pupille='#fff0f0'), base=dict(c=1.45, w=1.75, bas=.20, inc=.10), bouche=dict(y=.765, l=.100, t=.0165, crocs=.9, fond='#3a0612', langue='#c0203a', dents='#fff6f2'), marques=fard)
    return s, M, dict(nom='Alice', visage=V_, chaines=ch, souples=so, encre=ENCRE)
