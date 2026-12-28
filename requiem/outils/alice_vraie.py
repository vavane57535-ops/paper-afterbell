"""Alice, vraie forme (4,20 m) : la reine étirée, tordue ; bras interminables, huit tentacules, collier-delta qui rougeoie, l'œil caché s'est ouvert."""
from grands import *
from trait import _cub
ENCRE = '#14060d'; NOIR, NOIR2, ROUGE, CRAMOISI, OR, PEAU, CHEV, CHEV2, CHEV3, LUEUR = '#281a2c', '#160c18', '#d0213c', '#7c1329', '#f2b632', '#fae6ec', '#6e2f22', '#a4553a', '#3a1214', '#ff3048'
LONG, COURT = (.30, 1.15), (.24, .40)
def reflets(c, y, h, col=CHEV2): c.forme([(-2, y + h * .3), (24, y + h * .1), (44, y - h * .15), (70, y + h * .2), (96, y - h * .1), (128, y + h * .15), (182, y), (182, y + h * .45), (150, y + h * .9), (132, y + h * .55), (112, y + h * 1.5), (92, y + h * .7), (72, y + h * 1.15), (52, y + h * .6), (30, y + h), (-2, y + h * .7)], col)
def pc(c):
    c.fond(CHEV); c.degrade(.45, 1., CHEV3, 0., .9); reflets(c, .22, .12); c.trait([(62, .03), (66, .36), (78, .70), (88, .97)], 6, ENCRE, (.1, 1, .9, .2)); c.trait([(118, .30), (110, .62), (95, .95)], 5, ENCRE, (.05, 1, .2)); c.trait([(268, .1), (270, .9)], 5, ENCRE)
def pl(c):
    c.fond(CHEV); c.degrade(.40, .85, CHEV3, 0., 1.); c.degrade(.84, 1., '#12060c', 0., 1.); reflets(c, .16, .055); reflets(c, .46, .03, '#7f382c'); c.trait([(58, .02), (62, .25), (70, .60), (86, .97)], 9, ENCRE, (.1, 1, .8, .2)); c.trait([(120, .16), (122, .40), (112, .70), (95, .96)], 7.5, ENCRE, (.05, 1, .8, .1)); c.trait([(34, .34), (38, .52), (50, .68)], 5.6, ENCRE, (.05, 1, .05)); c.trait([(250, .1), (262, .5), (270, .95)], 7, ENCRE)
def pcal(c):
    c.fond(CHEV); y = .30; c.forme([(q, y + (.035 if i % 2 else -.01)) for i, q in enumerate(range(-190, 191, 19))] + [(q, y + (.105 if i % 2 else .055)) for i, q in enumerate(range(190, -191, -19))], CHEV2)
    for q in (-160, -128, -100, -70, 66, 104, 136, 166): c.trait([(q, .12), (q * 1.02, .34), (q * 1.01, .62)], 4.6, ENCRE, (.1, 1, .1))
def tete_alice(M, Hc, R, peau=PEAU, lueur=0.):
    t = boule('tete', Hc, R, peau, 'tete', n=30, m=19, lueur=lueur, deforme=lambda d: np.stack([1 - .20 * np.maximum(-d[:, 1], 0) ** 1.9, np.where(d[:, 1] < 0, 1 + .10 * np.maximum(d[:, 2], 0) * np.maximum(-d[:, 1], 0), 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); t.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(t); return t
def tentacule_peint(fond=NOIR2, vent=CRAMOISI, clair='#4a2f52', n=13):
    def f(c):
        c.fond(fond)
        for i in range(n): t = .10 + i * .84 / n; r = 1 - t * .7; [c.forme(cercle(q, t, 28 * r, 9, .020 * r), vent, trait=2.6) for q in ((180 if i % 2 else 170), (-180 if i % 2 else -190))]
        c.trait([(30, .02), (36, .5), (30, .95)], 8, clair, (.1, 1, .1)); c.trait([(-24, .05), (-30, .3), (-22, .6)], 5, clair, (.1, 1, .1))
    return f
def dard(nom, A, T, L, w, col, os_, dehors=(0, 0, 1), lueur=.2, plume=1.4, bord=None):
    """Lame au bout d'un tentacule."""
    A = np.asarray(A, float); T = nz(V3(*T)); return lame(nom, [A - T * L * .22, A + T * L * .16, A + T * L * .55, A + T * L], [w * .35, w, w * .62, 0], .42, dehors, (lambda c: (c.fond(col), c.trait([(90, .0), (90, .9)], 6, bord or '#ff8a94', (.4, 1, .1)))) if bord != 0 else col, os_, n=8, c=6, dos=.8, feuille='dard', lueur=lueur, plume=plume, brille=.6)
def couronne(M, co, X, Y, r, h, or_=OR, or2='#b87518', gemme='#ff2b46', n=7, lueur=.9, plume=1., brisee=2, pas=.0, na=42):
    Z = np.cross(X, Y); q = 360. / n
    def cour(A, T): t = np.radians(A); pic = 1 - tri(A / q); k = np.round(A / q); g = np.where(np.mod(k, n) == brisee % n, .45, 1.) * (.72 + .28 * np.cos(t)); hh = h * .24 + h * .76 * g * (1 - pic) ** 1.1; rr = r * (1 + .34 * (1 - T) ** 1.4); y = hh * (1 - T); return co + X * (np.sin(t) * rr)[..., None] + Z * (np.cos(t) * rr)[..., None] + Y * (y - .012)[..., None]
    M += nappe('couronne', cour, -180, 180, na, 4, r * .09, lambda c: (c.fond(or_), c.bande(.76, 1.01, or2), c.ligne([(-180, .76), (180, .76)], 4), *[c.trait([(a, .1), (a, .7)], 4, ENCRE, (.1, 1, .3)) for a in np.arange(-180, 181, q)]), 'tete', or2, ferme=True, brille=.9, plume=plume)
    M.append(extrude('gemme', [(0, h * .30), (r * .28, h * .06), (r * .18, -h * .12), (-r * .18, -h * .12), (-r * .28, h * .06)], r * .22, r * .07, (co + Z * r * 1.10 + Y * h * .12, X, nz(Y + Z * -.15)), lambda c: (c.fond(gemme), c.forme([(.3, .1), (.55, .35), (.3, .6), (.1, .45)], '#ffb0b8')), 'tete', brille=1., lueur=lueur, plume=plume))
def fabrique():
    s = rig(H=2.50, tete=.42, epaule=.150, hanche=.085, jambe=.525, bras=.52, avant=.54, main=.155, pied=.21, cou=.26); M = []; S = Souples(s); ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .205, .012); R = V3(.186, .212, .182); tp = crane(Hc, R)
    tete_alice(M, Hc, R)
    # ── cou étiré, crevassé ──
    M.append(tuyau('cou', [(0, ny + .06, -.004), (.018, ny - .06, .012), (-.010, sy + .02, -.004), (0, sy - .06, -.012)], [(0, .048, .046), (.4, .038, .038), (.7, .040, .040), (1, .064, .056)], lambda c: (c.fond(PEAU), c.degrade(.45, 1., NOIR2, 0., 1.), c.trait([(-20, .1), (-8, .4), (-24, .8)], 4), c.trait([(24, .05), (12, .45), (26, .75)], 4), c.trait([(0, .2), (4, .5)], 3)), ['tete', 'cou', 'torse'], n=14, anneaux=9, plume=1.2, lisse_chemin=1))
    # ── cheveux ──
    M.append(boule('calotte', Hc + [0, .012, -.012], R * [1.10, 1.09, 1.13], pcal, 'tete', n=26, m=14, deforme=lambda d: 1 - .19 * ss(.0, .16, d[:, 2] - .22 - .70 * np.maximum(d[:, 1], 0) ** 1.4 + .30 * np.maximum(-d[:, 1], 0))))
    L = lambda nom, P, w, ep=.36, n=11, att='tete', dehors=None, **k: M.append(meche(nom, P, w, ep, dehors or ('c', Hc - [0, .03, .02]), pc, att, COURT, n=n, feuille='frange', dens=2.0, plume=1.2, c=7, **k))
    def longue(nom, P, w, ep, dehors, n=15, os=4, raide=46, poids=.7): l = S.chaine(nom, 'tete', P[1:], os, raide, 5, .55, poids); m = meche(nom, P, w, ep, dehors, pl, ['tete', *l], LONG, n=n, feuille='longs', dens=1., c=7, plume=1.4, dur=.05); M.append(m)
    for i, (az, x, z, y, w, e, o) in enumerate(((180, .0, -.36, .34, .150, .06, .05), (156, .150, -.33, .62, .135, .18, -.05), (-156, -.150, -.33, .50, .135, -.22, .05), (130, .27, -.27, .92, .115, .34, .06), (-130, -.27, -.27, .78, .115, -.40, -.06), (106, .33, -.16, 1.24, .092, .42, -.05), (-106, -.33, -.16, 1.10, .092, -.36, .05))):
        t = math.radians(az); P = [tp(az, 56, 1.0), tp(az, 14, 1.20), (x, ny - .10, z), (x * 1.10 + o, sy - .34, z - .05), (x * 1.25 - o * .8, (sy + y) / 2 - .16, z - .09), (x * 1.35 + e * .5 + o * .6, y + .24, z - .12), (x * 1.4 + e * 1.35, y, z - .05)]; longue(f'do{i}_', P, [w * .5, w * .95, w, w * .90, w * 1.02, w * .66, 0], .30, (math.sin(t) * .9, .05, math.cos(t)))
    for g, y, e in ((1, 1.06, .20), (-1, .84, .12)): P = [tp(92 * g, 46, 1.05), tp(88 * g, 4, 1.18), (g * .232, ny - .08, .050), (g * .180, sy - .16, .150), (g * .240, sy - .48, .170), (g * .190, y + .18, .220), (g * (.20 + e), y, .250)]; longue(f'de{"GD"[g < 0]}_', P, [.03, .058, .062, .054, .064, .046, 0], .42, (g * .75, .1, .75), 17, 4)
    # mèches soulevées, comme sous l'eau
    for i, (az, el, P2, w) in enumerate(((118, 40, [(.36, ny + .30, -.20), (.56, ny + .42, -.28), (.66, ny + .72, -.30), (.88, ny + .74, -.26)], .070), (-112, 36, [(-.36, ny + .22, -.18), (-.60, ny + .26, -.28), (-.72, ny + .54, -.32), (-.98, ny + .60, -.28)], .076), (104, 8, [(.38, ny + .02, -.16), (.62, ny - .10, -.24), (.80, ny + .08, -.26), (1.04, ny + .02, -.22)], .060), (-104, 4, [(-.38, ny - .06, -.16), (-.60, ny - .22, -.24), (-.80, ny - .10, -.26), (-1.02, ny - .22, -.20)], .060))): longue(f'le{i}_', [tp(az, el, 1.0), *P2], [w * .8, w * 1.15, w, w * .7, 0], .36, (0, .25, 1), 13, 3, 40, -.25)
    # la vague s'est fendue : l'œil caché regarde
    L('vague0', [tp(28, 80, 1.05), tp(8, 58, 1.20), tp(-9, 36, 1.27), tp(-13, 16, 1.25), tp(-7, -2, 1.21)], [.05, .082, .072, .040, 0], .32, 12)
    L('vague1', [tp(22, 82, 1.06), tp(-26, 62, 1.21), tp(-47, 36, 1.30), tp(-60, 6, 1.33), tp(-61, -24, 1.42), tp(-62, -46, 1.68), tp(-78, -44, 2.15)], [.05, .086, .090, .070, .058, .036, 0], .32, 15)
    L('vague2', [tp(12, 82, 1.05), tp(-66, 54, 1.19), tp(-82, 24, 1.27), tp(-86, -8, 1.32), tp(-82, -36, 1.52), tp(-92, -44, 2.05)], [.05, .080, .084, .070, .046, 0], .34, 13)
    L('fente', [tp(-6, 66, 1.10), tp(-22, 44, 1.30), tp(-36, 26, 1.30), tp(-36, 13, 1.25)], [.040, .058, .036, 0], .32, 8)
    L('gau0', [tp(20, 80, 1.05), tp(46, 60, 1.20), tp(62, 36, 1.27), tp(68, 8, 1.28), tp(66, -20, 1.32), tp(72, -44, 1.55), tp(88, -44, 2.10)], [.045, .074, .074, .058, .044, .030, 0], .34, 14)
    L('gau1', [tp(18, 80, 1.04), tp(76, 56, 1.17), tp(88, 26, 1.25), tp(92, -6, 1.30), tp(88, -34, 1.50), tp(98, -44, 2.0)], [.05, .078, .080, .066, .044, 0], .34, 12)
    L('petite', [tp(30, 82, .99), tp(34, 60, 1.23), tp(38, 42, 1.29), tp(28, 24, 1.22)], [.032, .052, .038, 0], .34, 9)
    # ── couronne : plus haute, une pointe brisée ──
    co = V3(.030, Hc[1] + R[1] * 1.03, .010); X, Y = nz(V3(1, -.17, 0)), nz(V3(.17, 1, .10)); couronne(M, co, X, Y, .096, .215)
    # ── buste tordu en S, corset sur des côtes trop longues ──
    def pb(c):
        c.fond(NOIR); V_ = [(-40, -.02), (40, -.02), (33, .09), (0, .27), (-33, .09)]; c.forme(V_, CRAMOISI, trait=6); c.forme([(-36, -.02), (36, -.02), (29, .06), (0, .21), (-29, .06)], ROUGE); c.ligne([(-40, -.02), (-33, .09), (0, .28), (33, .09), (40, -.02)], 4.4, OR)
        for g in (1, -1):
            for i, t in enumerate((.26, .33, .40, .47, .54)): c.trait([(g * (18 - i), t + .03), (g * 44, t - .02), (g * 80, t + .015), (g * 104, t + .05)], 7 - i * .6, NOIR2, (.1, 1, .8, .1)); c.trait([(g * 24, t + .045), (g * 46, t - .002), (g * 70, t + .02)], 3.4, '#5b3a62', (.05, 1, .05))
            c.trait([(g * 150, .10), (g * 158, .5), (g * 150, .98)], 6)
        c.forme([(-9, .29), (9, .29), (13, 1.02), (-13, 1.02)], CRAMOISI, trait=4)
        for i in range(9): t = .33 + i * .072; w = 12; c.ligne([(-w, t), (w, t + .045)], 4, OR); c.ligne([(w, t), (-w, t + .045)], 4, OR)
    M.append(tuyau('buste', [(0, sy + .012, -.014), (.030, sy - .20, .012), (.018, sy - .36, .010), (-.030, sy - .52, -.004), (0, hy + .06, .0)], [(0, .062, .056), (.05, .120, .074), (.12, .152, .092), (.28, .146, .110), (.44, .118, .094), (.62, .078, .066), (.74, .074, .064), (.88, .100, .080), (1, .124, .096)], pb, ['bassin', 'colonne', 'torse'], n=20, anneaux=15, sq=2.15, net=.12, dur=.07, lisse_chemin=1, plume=1.5))
    for i in range(7): t = i / 6; y = sy - .02 - t * .50; h_ = .16 * (1 - .5 * abs(t - .35)); o = V3(.02 * math.sin(t * 5), y, -.075 - .025 * math.sin(t * 3)); M.append(tuyau('vertebre', [o, o + [0, .02, -h_ * .55], o + [0, .085, -h_]], [(0, .034, .030), (.45, .020, .018), (1, .001, .001)], lambda c: (c.fond(NOIR2), c.degrade(.45, 1., ROUGE, 0, 1)), 'torse' if t < .55 else 'colonne', n=6, anneaux=5, lisse_chemin=1, feuille='epine', plume=1.3, brille=.5))
    # col de reine déchiré, doublé de rouge
    def col(A, T): t = np.radians(A); d_ = np.minimum(A, 360 - A); h = .10 + .09 * np.abs(np.sin(t * .5)) + .10 * np.exp(-((d_ - 74) / 18) ** 2) + .05 * (1 - tri(A / 24.)); r = .072 + .150 * (1 - T) ** 1.2; return np.stack([np.sin(t) * r * 1.12, sy - .020 + h * (1 - T), np.cos(t) * r * .95 - .014], -1)
    M += nappe('col', col, 50, 310, 30, 4, .009, lambda c: (c.fond(NOIR), c.ligne([(50, .06), (310, .06)], 6, OR), *[c.trait([(q, .2), (q + 3, .9)], 4) for q in (84, 122, 238, 276)]), ['cou', 'torse'], ROUGE, dur=.03, plume=1.3)
    # collier : anneau d'or noirci, delta qui rougeoie, gouttes
    A_ = [(math.sin(q) * .064, sy + .035 - .030 * math.cos(q), math.cos(q) * .060 - .004) for q in np.linspace(-math.pi, math.pi, 17)]; M.append(tuyau('collier', A_, [(0, .015, .019), (1, .015, .019)], lambda c: (c.fond('#d89428'), [c.bande(k / 12, k / 12 + .02, ENCRE) for k in range(12)]), ['cou'], n=8, anneaux=17, lisse_chemin=1, devant=(0, 1, 0), brille=1., bouts=(False, False)))
    pd = V3(0, sy - .075, .112); l = S.chaine('delta', 'torse', [pd + [0, .09, -.03], pd + [0, .03, 0], pd + [0, -.08, .01]], 2, 90, 5, .3, 1.5)
    M.append(extrude('delta', [(-.078, .062), (.078, .062), (0, -.088)], .034, .012, (pd, (1, 0, 0), (0, 1, .10)), lambda c: (c.fond('#ff2440'), c.forme([(.20, .13), (.80, .13), (.5, .78)], '#ff8088'), c.forme([(.34, .22), (.66, .22), (.5, .58)], '#ffd0cc')), l[1], lueur=.55, plume=1.6)); M.append(extrude('monture', [(-.100, .080), (.100, .080), (0, -.116)], .018, .006, (pd + [0, 0, -.012], (1, 0, 0), (0, 1, .10)), OR, l[1], brille=1., plume=1.4)); M.append(tuyau('attache', [pd + [0, .115, -.030], pd + [0, .07, -.004]], [(0, .010, .010), (1, .010, .010)], OR, [l[0]], n=6, anneaux=2, brille=1.))
    # ── manches bouffantes en lambeaux, épines ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; ex = nz(np.cross((0, 0, 1), d)); ez = V3(0, 0, 1)
    def man(A, T): t = np.radians(A); dn = 1 - tri(A / 40.); r = np.interp(T, [0, .16, .42, .66, .74, 1], [.046, .112, .128, .088, .078, .118]); u = T * (.27 + .11 * dn * np.maximum(T - .7, 0) / .3); o = a - d * .055 + V3(0, .010, 0); return o + d * u[..., None] + ex * (np.sin(t) * r)[..., None] + ez * (np.cos(t) * r * .95)[..., None]
    def pm(c):
        c.fond(NOIR)
        for A, e in ((-150, 5), (-100, 5.4), (-50, 6), (0, 6), (50, 6), (100, 5.4), (150, 5)): c.trait([(A * .85, .06), (A, .32), (A * .92, .66)], e)
        c.bande(.68, .79, ROUGE); c.ligne([(-185, .68), (185, .68)], 4); c.ligne([(-185, .79), (185, .79)], 4); c.ligne([(-185, .735), (185, .735)], 3.4, OR)
    for m in nappe('manche_G', man, -180, 180, 25, 6, .009, pm, ['torse', 'epaule_G', 'bras_G'], CRAMOISI, ferme=True, dur=.04, plume=1.4): M += deux(m)
    for k, (x, q) in enumerate(((.02, .20), (.085, .16), (.145, .11))): o = a + d * x + V3(0, .095, -.01); M += deux(tuyau(f'epaule{k}_G', [o - [0, .03, 0], o + [.02, q * .55, -.02], o + [.075, q, -.05]], [(0, .034, .032), (.45, .020, .018), (1, .001, .001)], lambda c: (c.fond(NOIR2), c.degrade(.45, 1., ROUGE, 0, 1)), ['epaule_G', 'bras_G'], n=6, anneaux=5, lisse_chemin=1, feuille='epine', plume=1.2, brille=.5))
    # bras interminables : l'encre monte, veines rouges
    def pbr(c):
        c.fond(NOIR2)
        for q in (([(12, .22), (26, .30), (8, .40), (24, .49), (6, .60), (22, .72), (4, .86), (12, .98)]), ([(150, .26), (168, .42), (150, .6), (166, .8)])): c.ligne(q, 9, CRAMOISI); c.ligne(q, 3.6, LUEUR)
        for q in ([(24, .49), (54, .52), (72, .50)], [(6, .60), (-22, .63), (-44, .60)], [(22, .72), (50, .74), (66, .72)]): c.trait(q, 7, CRAMOISI, (1, .8, .1))
        c.trait([(96, .2), (104, .4), (96, .48)], 6, '#4a2f52'); c.trait([(-96, .54), (-106, .7), (-96, .9)], 6, '#4a2f52')
    M += deux(tuyau('bras_G', [a, b, w + d * .02], [(0, .058, .058), (.22, .050, .048), (.40, .038, .036), (.485, .048, .050), (.56, .044, .042), (.80, .034, .032), (1, .036, .034)], pbr, ['epaule_G', 'bras_G', 'avant_G'], n=12, anneaux=14, net=.1, dur=.04, lueur=.35, plume=1.5))
    M += deux(tuyau('coude_G', [b + [.0, .0, -.02], b + V3(.07, .05, -.10), b + V3(.12, .15, -.20)], [(0, .036, .032), (.45, .022, .020), (1, .001, .001)], lambda c: (c.fond(NOIR2), c.degrade(.45, 1., ROUGE, 0, 1)), ['bras_G', 'avant_G'], n=7, anneaux=6, lisse_chemin=1, feuille='epine', plume=1.2, brille=.5))
    def manch(A, T): t = np.radians(A); pt = 1 - tri(A / 45.); r = .044 + .085 * T ** 1.4; l_ = .17 + .10 * pt; o = w - d * .16; return o + d * (T * l_)[..., None] + ex * (np.sin(t) * r)[..., None] + ez * (np.cos(t) * r)[..., None]
    for m in nappe('manchette_G', manch, -180, 180, 24, 4, .008, lambda c: (c.fond(NOIR), c.ligne([(-180, .90), (180, .90)], 7, OR), c.ligne([(-180, .06), (180, .06)], 4, OR), *[c.trait([(q, .1), (q, .8)], 4, plein=(.1, 1, .1)) for q in range(-158, 180, 45)]), 'avant_G', CRAMOISI, ferme=True, plume=1.3): M += deux(m)
    M += griffes(s, NOIR2, ROUGE, L=1.40, r=1.02, G=1.45, n=7, plume=1.4, lueur=.22, ouvre=1.25, brille=.7)
    # ── robe éventrée qui se change en encre ──
    y0 = hy + .16; prof = lambda T: 1 - (1 - T) ** 1.8
    def dessous(A, T): t = np.radians(A); f = .5 - .5 * np.cos(t); pli = 1 - tri(A / 20.); y = y0 - .05 + (.10 - y0 + .05) * T + .16 * (1 - pli) * T ** 3; r = .085 + (.33 + .06 * f - .085) * prof(T) + .024 * (pli - .5) * T; return np.stack([np.sin(t) * r * 1.05, y, np.cos(t) * r - .01], -1)
    def dessus(A, T): t = np.radians(A); f = .5 - .5 * np.cos(t); dent = 1 - tri((A - 4) / 26.); d2 = .5 + .5 * np.sin(A * .13); y = y0 + (.09 - .06 * f - y0) * T + (.30 * (1 - dent) + .20 * d2 * (1 - f)) * T ** 3; r = .094 + (.43 + .36 * f ** 2 - .094) * (T ** .85 * .55 + prof(T) * .45) + .034 * (dent - .5) * T; return np.stack([np.sin(t) * r * (1.10 - .06 * f), y, np.cos(t) * r - .01 - .10 * f * T], -1)
    J = []
    for i, (q, pere, g) in enumerate(((30, 'cuisse_G', '_G'), (74, 'cuisse_G', '_G'), (118, 'bassin', '_G'), (160, 'bassin', '_G'), (-160, 'bassin', '_D'), (-118, 'bassin', '_D'), (-74, 'cuisse_D', '_D'), (-30, 'cuisse_D', '_D'))): l = chaine_os(s, f'ju{i}', pere, [np.asarray(dessus(np.array(q % 360.), np.array(t))) for t in (.18, .45, .72, .98)], 3, g); J += l; S.ajoute(l, 44, 6, .55, 1.2)
    def pde(c):
        c.fond(CRAMOISI); c.degrade(0, .40, '#33081a', .8, 0); c.degrade(.62, .98, '#12060c', 0, 1)
        for i in range(18): q = i * 20 + 10; c.trait([(q, .02), (q, .5), (q, .93)], 9, ENCRE, (.2, 1, .3)); c.trait([(q - 10, .28), (q - 10, .74)], 13, ROUGE, (.05, 1, .1))
    M += nappe('jupon', dessous, 0, 360, 54, 5, 0, pde, ['bassin', 'colonne', *J], ferme=True, dur=.07, dens=.45, plume=1.3)
    def pdd(c):
        c.fond(NOIR); c.degrade(.55, 1., NOIR2, 0., 1.)
        for i in range(15): q = 24 + i * 22.4; c.trait([(q, .03), (q + (3 if i % 2 else -3), .4), (q, .84)], 11 if i % 2 else 7.5, ENCRE, (.15, 1, .7, .1))
        for q in (50, 90, 140, 212, 268, 310): c.trait([(q - 7, .28), (q - 3, .42), (q - 5, .58)], 7, '#53395c', (.05, 1, .05))
        for q, t, h_ in ((40, .70, .05), (76, .78, .04), (118, .66, .055), (158, .76, .045), (204, .68, .055), (246, .78, .04), (284, .68, .05), (322, .74, .045)): c.forme([(q - h_ * 62, t - h_ * .45), (q + h_ * 62, t - h_ * .45), (q, t + h_ * .75)], NOIR2); c.ligne([(q - h_ * 62, t - h_ * .45), (q + h_ * 62, t - h_ * .45), (q, t + h_ * .75), (q - h_ * 62, t - h_ * .45)], 6.5, LUEUR)
        bord = np.linspace(14, 346, 60); c.forme([(10, 1.05), *[(q, .952) for q in bord], (350, 1.05)], ROUGE); c.ligne([(q, .952) for q in bord], 7); c.ligne([(q, .905) for q in bord if not 150 < q < 176 and q < 262], 7.5, OR)
        for g, q in ((1, 14), (-1, 346)): c.forme([(q, -.02), (q + g * 6, -.02), (q + g * 6, 1.02), (q, 1.02)], ROUGE); c.ligne([(q + g * 6, 0), (q + g * 6, .94)], 7); c.ligne([(q + g * 8.6, 0), (q + g * 9, .88)], 6, OR)
    M += nappe('robe', dessus, 14, 346, 70, 7, .012, pdd, ['bassin', 'colonne', *J], CRAMOISI, dur=.07, dens=.62, lueur=.10, plume=1.6)
    M.append(tuyau('taille', [(-.006, y0 + .045, 0), (0, y0 - .040, 0)], [(0, .094, .078), (.2, .106, .088), (.8, .114, .094), (1, .104, .086)], lambda c: (c.fond(CRAMOISI), c.ligne([(-180, .12), (180, .12)], 4.4, OR), c.ligne([(-180, .88), (180, .88)], 4.4, OR)), ['bassin', 'colonne'], n=24, anneaux=5, net=.4, plume=1.2))
    M.append(extrude('boucle', [(0, .050), (.036, 0), (0, -.064), (-.036, 0)], .020, .007, ((0, y0 - .002, .098), (1, 0, 0), (0, 1, -.06)), lambda c: (c.fond(OR), c.forme([(.5, .18), (.80, .45), (.5, .80), (.20, .45)], '#ff2440', trait=4)), ['bassin'], brille=.8, lueur=.25))
    # jambes d'encre
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']; m = tuyau('jambe_G', [h + [0, .02, 0], k + [0, 0, .01], an + [0, .03, 0]], [(0, .074, .080), (.35, .050, .054), (.5, .046, .050), (.62, .042, .046), (.9, .028, .030), (1, .030, .032)], NOIR2, ['cuisse_G', 'jambe_G'], n=8, anneaux=8, net=.1, dur=.04, plume=1.3); m.v[:, 0] = np.maximum(m.v[:, 0], .006); M += deux(m); M += pattes(s, NOIR2, ROUGE, L=1.15, r=1.05, n=8, plume=1.2)
    # ── huit tentacules ──
    pt = tentacule_peint()
    T = [spirale([(.05, sy - .08, -.09), (.26, sy + .02, -.40), (.60, sy + .30, -.52), (.82, sy + .72, -.44)], (.66, sy + 1.00, -.28), .19, -.1, .95), [(.05, sy - .20, -.09), (.44, sy - .16, -.48), (.94, sy + .10, -.50), (1.22, sy + .46, -.20), (1.18, sy + .58, .24), (1.02, sy + .34, .62)], spirale([(.05, sy - .34, -.08), (.40, sy - .54, -.44), (.88, sy - .62, -.52), (1.26, sy - .40, -.36)], (1.22, sy - .06, -.18), .17, -.3, .95), [(.04, hy + .14, -.09), (.32, hy - .16, -.46), (.66, hy - .74, -.60), (1.02, .30, -.44), (1.36, .19, -.10), (1.44, .32, .24), (1.26, .66, .42)]]
    for i, (P0, r) in enumerate(zip(T, (1., .92, .90, .94))):
        for g in (1, -1):
            P = [np.array([g * x * (1 if g > 0 else (.92, 1.08, .94, 1.04)[i]), y + (0 if g > 0 else (.16, -.14, .12, 0)[i] * min(1, abs(x) / .8)), z]) for x, y, z in P0]; l = S.chaine(f'te{i}{"GD"[g < 0]}', 'torse' if i < 3 else 'bassin', P, 7, 40, 4., .45, .1); M.append(corde('tent', P, [.066 * r, .074 * r, .068 * r, .058 * r, .046 * r, .030 * r, .004 if i in (0, 2) else .020], pt, ['torse' if i < 3 else 'bassin', *l], n=7, anneaux=19, fin=1.6, devant=(0, .2, 1), feuille='tentacule', plume=1.7, brille=.10, dur=.05, lueur=.10))
            if i in (1, 3): M.append(dard('dard', P[-1], P[-1] - P[-2], .42, .070, '#b3142f', l[-1], dehors=(g * .5, 1, .2)))
    marq = [dict(f='poly', p=[(.600, .44), (.66, .395), (.76, .40), (.845, .47), (.82, .56), (.74, .635), (.62, .60), (.565, .55)], col='#8a1530', a=.30), dict(f='poly', p=[(.24, .40), (.36, .40), (.42, .50), (.36, .63), (.22, .62), (.16, .50)], col='#2a0812', a=.92),
        dict(f='poly', p=[(.665, .600), (.690, .608), (.684, .74), (.692, .86), (.676, .95), (.664, .85), (.670, .74)], col='#16060e'), dict(f='poly', p=[(.728, .612), (.748, .604), (.744, .70), (.735, .77), (.727, .70)], col='#16060e'), dict(f='poly', p=[(.27, .60), (.292, .60), (.288, .72), (.296, .82), (.282, .90), (.272, .80)], col='#ff2b3a'), dict(f='ligne', p=[(.80, .44), (.86, .40), (.88, .345), (.93, .33)], col='#16060e', l=.009), dict(f='ligne', p=[(.82, .52), (.89, .53), (.93, .57)], col='#16060e', l=.007)]
    V_ = dict(trait='#12060c', peau=PEAU, oeil=dict(x=.200, y=.515, l=.168, h=.170, t=.0165, iris='#c4122c', pupille='#1e0308', forme='fente', rx=.46, ry=.90, repos=.64, queue=-.28, iy=-.04, vers=.0, cils=3, lueur='#ffb0b8', cerne='#8a1530'), oeilD=dict(blanc='#1a060c', iris='#ff2b3a', pupille='#fff0f0', repos=.80, l=.135, cils=0), base=dict(c=1.6, w=1.9, bas=.10, inc=.22, o=.22), bouche=dict(y=.755, l=.120, t=.0300, crocs=1.25, fond='#2a030c', langue='#c0203a', dents='#fff6f2'), marques=marq)
    ys = [0, hy - .15, hy + .05, hy + .26, sy - .22, sy, sy + .16, ny + .04, 9]
    def torsion(p):
        x = np.interp(p[:, 1], ys, [0, -.075, -.095, -.01, .095, .070, .030, 0, 0]); z = np.interp(p[:, 1], ys, [0, .02, .045, .0, -.055, -.01, .06, .10, .10]); k = np.clip((p[:, 1] - hy + .3) / .8, 0, 1) * np.clip((ny + .15 - p[:, 1]) / .25, 0, 1); return np.stack([x, -.34 * np.clip(p[:, 0], -.32, .32) * k, z], 1)
    tord(s, M, torsion); agrandis(s, M, 4.2 / 2.5); return s, M, dict(nom='Alice', visage=V_, chaines=S.ch, souples=S.so, encre=ENCRE, taille=4.2)
if __name__ == '__main__': s, M, x = fabrique(); print(sum(len(m.f) for m in M), len(s.n), compte(M)[:22])
