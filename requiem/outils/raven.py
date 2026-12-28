"""Raven : coupé en deux comme une page noir et blanc. Moitié gauche blanche, moitié droite noire ; cheveux, cornes et souliers inversés. Pas de bouche. Long manteau déchiré en plumes, cravate, écouteurs."""
from ski import *
ENCRE = '#171220'; N1, N2, N3, B1, B2, B3, GRIS, GRIS2, GRIS3, VIO, VIO2 = '#1d1826', '#120e19', '#4a415c', '#f3eef7', '#c3b9d2', '#8f84a4', '#77707f', '#544e60', '#a39cac', '#b48ae8', '#6d4aa6'
def fabrique():
    s = rig(H=1.65, tete=.33, epaule=.126, hanche=.082, jambe=.465, bras=.220, avant=.215, main=.084, pied=.19, cou=.045); M = []; hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .162, -.002); R = V3(.172, .166, .164); tp = sur(Hc, R); chs = []; sou = {}
    def chaine(nom, P, k, pere='tete', **o): a = chaine_os(s, nom, coupe_os(P, k), pere); chs.append(a); sou[a[0]] = dict(raide=46, amorti=5, max=.8, poids=2.) | o; return ('chaine', [pere, *a])
    def moitie(c, A=N1, B=B1, inv=False):  # a < 0 = sa droite
        if inv: A, B = B, A
        c.fond(B); c.forme([(-190, -.1), (0, -.1), (0, 1.1), (-190, 1.1)], A)
    def pt(c):
        moitie(c); d = [(0, -.05), (4, .18), (-3, .30), (5, .42), (-4, .55), (3, .68), (-2, .80), (0, 1.05)]; c.forme([(-60, -.05), *d, (-60, 1.05)], N1); c.ligne(d, 3.2)
    M.append(boule_tete(s, Hc, R, pt, menton=.12, n=26, m=17)); M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .05, -.012)], [(0, .046, .046), (1, .054, .05)], moitie, ['tete', 'cou', 'torse'], n=10, anneaux=4, plume=.6))
    # ── cheveux inversés : noirs du côté blanc, blancs du côté noir ──
    def meche(col, bas, enc, cl):
        def f(c):
            c.fond(col); c.degrade(.55, 1., bas, 0., .9); c.forme([(-5, .14), (24, .18), (50, .13), (78, .21), (104, .14), (132, .20), (160, .14), (185, .17), (185, .20), (160, .18), (132, .25), (104, .19), (78, .28), (50, .18), (24, .23), (-5, .18)], cl)
            for a, e in ((50, 4.), (90, 5.4), (132, 3.6)): c.trait([(a, .10), (a + (90 - a) * .25, .55), (90 + (a - 90) * .25, .95)], e, enc, (.2, 1, .1))
            c.trait([(262, .1), (270, .5), (270, .9)], 5, enc)
        return f
    HN, HB = meche(N1, N2, '#5d5370', N3), meche(B1, B2, ENCRE, '#ffffff'); f_ = ('c', Hc - V3(0, .08, .02))
    M.append(calotte(Hc, R, lambda c: moitie(c, inv=True), k=1.07, front=.24))
    def me(nom, P, w, noir, ep=.42, k=0, n=10, i0=1, fin=f_, **o): M.append(lame(nom, P, w, ep, fin, HN if noir else HB, chaine(nom, P[i0:], k, **o) if k else 'tete', n=n, feuille='chn' if noir else 'chb'))
    # frange : la raie tombe droit, une mèche noire traverse la moitié noire, une blanche la moitié blanche
    me('fr0', [tp(-6, 80, 1.04), tp(-18, 56, 1.18), tp(-34, 34, 1.22), tp(-58, 16, 1.22), tp(-74, -8, 1.28)], [.04, .072, .064, .046, 0], False, .34, n=11)
    me('fr1', [tp(6, 80, 1.04), tp(12, 54, 1.18), tp(10, 30, 1.19), tp(-3, 4, 1.13)], [.04, .062, .042, 0], True, .34)
    me('fr2', [tp(30, 74, 1.04), tp(40, 48, 1.19), tp(48, 24, 1.21), tp(44, -2, 1.15)], [.045, .062, .046, 0], True, .34)
    me('fr3', [tp(-30, 72, 1.04), tp(-52, 46, 1.20), tp(-72, 20, 1.24), tp(-78, -12, 1.24)], [.045, .060, .050, 0], False, .34)
    for g, S, noir in ((1, 'G', True), (-1, 'D', False)):
        me('av' + S, [tp(64 * g, 50, 1.05), tp(72 * g, 14, 1.20), tp(72 * g, -26, 1.24), Hc + V3(.200 * g, -.30, .130), Hc + V3(.165 * g, -.50, .165), Hc + V3(.215 * g, -.72, .155)], [.040, .064, .066, .062, .046, 0], noir, .42, 4, 13, 2)
        me('co' + S, [tp(96 * g, 50, 1.04), tp(100 * g, 10, 1.22), tp(104 * g, -30, 1.30), Hc + V3(.255 * g, -.40, -.02), Hc + V3(.205 * g, -.66, -.02), Hc + V3(.285 * g, -.90, -.03)], [.05, .082, .090, .086, .064, 0], noir, .42, 4, 13, 2)
        me('do' + S, [tp(146 * g, 56, 1.03), tp(148 * g, 8, 1.24), tp(150 * g, -34, 1.40), Hc + V3(.150 * g, -.50, -.235), Hc + V3(.105 * g, -.80, -.24), Hc + V3(.175 * g, -1.06, -.25)], [.06, .098, .104, .100, .074, 0], noir, .40, 4, 13, 2, fin=(.3 * g, 0, -1))
        me('di' + S, [tp(172 * g, 70, 1.03), tp(172 * g, 20, 1.28), tp(174 * g, -30, 1.50), Hc + V3(.052 * g, -.44, -.268), Hc + V3(.040 * g, -.70, -.300), Hc + V3(.075 * g, -.96, -.310)], [.05, .084, .092, .090, .066, 0], not noir, .40, 4, 13, 2, fin=(0, 0, -1))
        # aile de cheveux redressée, comme une plume
        me('ail' + S, [tp(86 * g, 44, .98), tp(110 * g, 44, 1.36), tp(122 * g, 34, 1.75), tp(126 * g, 32, 2.25)], [.05, .078, .054, 0], noir, .46, 0)
    # petites cornes (couleur inverse des cheveux)
    for g, col in ((1, B1), (-1, N1)): p = tp(38 * g, 56, 1.06); M.append(tuyau('corne', [p, p + V3(.028 * g, .052, .006), p + V3(.030 * g, .108, -.010), p + V3(.006 * g, .160, -.024)], [(0, .034, .034), (.35, .029, .029), (.7, .018, .018), (1, .001, .001)], lambda c, col=col: (c.fond(col), *[c.ligne([(-180, t), (180, t + .03)], 3, ENCRE if col == B1 else N3) for t in (.18, .34, .50, .66)]), 'tete', n=8, anneaux=7, lisse_chemin=1, feuille='corne%d' % g, bouts=(True, False)))
    # ── chemise, cravate ──
    def pc(c):
        c.fond(GRIS3); c.forme([(-34, -.02), (34, -.02), (0, .22)], B1); c.ligne([(0, .2), (0, 1)], 3.4)
        for g in (1, -1): c.forme([(g * 4, .0), (g * 48, -.02), (g * 44, .12), (g * 20, .26), (g * 3, .10)], '#d9d1e2', trait=4); c.trait([(g * 50, .42), (g * 30, .50), (g * 10, .50)], 4.2); c.trait([(g * 60, .74), (g * 34, .80), (g * 14, .78)], 4.2)
    M.append(robe('chemise', [(sy + .015, .060, .056), (sy - .03, .108, .076), (sy - .12, .130, .092), (hy + .16, .124, .094), (hy + .02, .134, .100), (hy - .05, .125, .095)], pc, ['torse', 'colonne', 'bassin'], n=20, anneaux=11, dur=.05))
    at = chaine('cravate', [(0, sy - .02, .092), (0, sy - .16, .118), (.0, sy - .34, .118), (-.02, sy - .46, .124)], 3, 'torse', raide=60, amorti=6, max=.7, poids=1.4)
    def pcr(c):
        c.fond(N1); [c.forme([(-.1, t), (1.1, t - .08), (1.1, t - .02), (-.1, t + .06)], B1) for t in (.24, .42, .60, .78)]; c.degrade(0, .2, N2, .9, 0.)
    M.append(sangle('cravate', [(0, sy - .025, .088), (0, sy - .10, .112), (0, sy - .24, .122), (-.006, sy - .36, .122), (-.022, sy - .47, .126)], (0, .1, 1), [.020, .028, .040, .048, .004], .016, pcr, at, m=9, net=.6)); M.append(extrude('noeud', [(-.030, .022), (.030, .022), (.018, -.026), (-.018, -.026)], .030, .008, ((0, sy - .012, .090), (1, 0, 0), (0, 1, .15)), N1, ['torse', 'cou']))
    # ── manteau déchiré : sa gauche blanche, sa droite noire, ourlet en plumes ──
    def pb(c):
        c.fond(B1); c.forme([(180, -.1), (370, -.1), (370, 1.1), (180, 1.1)], N1); c.degrade(.55, 1., '#7f739a', 0., .35)
        for o, enc, rv in ((0, ENCRE, B2), (1, '#8d82a3', N3)):
            f = (lambda a: 360 - a) if o else (lambda a: a); c.forme([(f(10), -.02), (f(64), -.02), (f(74), .08), (f(56), .125), (f(66), .155), (f(34), .34), (f(12), .36)], rv, trait=4, enc=enc); c.trait([(f(34), .50), (f(60), .51), (f(86), .50)], 5, enc); c.trait([(f(96), .18), (f(100), .44), (f(94), .72)], 5, enc); c.trait([(f(44), .60), (f(42), .78), (f(48), .96)], 5, enc); c.trait([(f(70), .66), (f(72), .82), (f(66), .98)], 4.4, enc); c.trait([(f(122), .56), (f(126), .78), (f(120), .97)], 5, enc); c.trait([(f(150), .5), (f(152), .75), (f(146), .98)], 5, enc)
            for a, t in ((112, .62), (52, .70), (140, .84)): c.forme([(f(a), t - .035), (f(a + 9), t + .005), (f(a + 2), t + .05), (f(a - 5), t + .01)], N2 if not o else GRIS2, trait=3.4, enc=enc)  # accrocs
        c.ligne([(180, .0), (182, .3), (178, .6), (180, 1.05)], 4, GRIS)
    NB = 28; y1 = .40
    def dents(a): i = np.round((a - a[0]) / (a[1] - a[0])).astype(int); return np.where(i % 2, -.075 - .045 * np.sin(i * 2.1), .05 + .035 * np.cos(i * 1.3))
    M.append(ouvert('manteau', [(sy + .008, .084, .074, 0, 40), (sy - .035, .134, .094, 0, 38), (sy - .13, .158, .112, 0, 32), (hy + .16, .146, .114, 0, 28), (hy + .02, .162, .130, -.004, 28), (hy - .16, .210, .182, -.014, 33), (y1, .285, .250, -.034, 42)], .018, pb, buste(s, y1, k=.68), n=NB, anneaux=14, bas=dents, dur=.05, plume=1.1))
    # col dressé en pointes
    A = np.linspace(48, 312, 13)
    M.append(ouvert('col', [(sy + .135, .170, .140, -.012, 58), (sy + .06, .128, .108, -.004, 50), (sy - .025, .118, .094, 0, 40)], .018, lambda c: (c.fond(B2), c.forme([(180, -.1), (370, -.1), (370, 1.1), (180, 1.1)], N3), c.trait([(110, .2), (116, .9)], 4), c.trait([(250, .2), (244, .9)], 4, B3)), ['torse', 'cou'], n=14, anneaux=5))
    # ── manches ──
    def pm(col, bas, enc): return lambda c: (c.fond(col), c.degrade(.6, 1., bas, 0., .8), plis_bras(c, 4.6, enc))
    cl = [(0, .046, .048), (.10, .064, .066), (.42, .058, .060), (.50, .050, .053), (.60, .064, .064), (.86, .078, .076), (1, .088, .086)]; NM = 14; a_, b_ = manches(s, cl, pm(B1, B2, ENCRE), fin=.022, n=NM, anneaux=13); b_.peint = pm(N1, N2, '#8d82a3'); b_.feuille = 'manche_D'
    for m in (a_, b_): q = np.round(m.uv[:, 0] * NM).astype(int) % NM; dd = s.d * (V3(1, 1, 1) if m is a_ else V3(-1, 1, 1)); m.v += dd * (m.uv[:, 1] ** 7 * np.where(q % 2, .034, -.010))[:, None]; m.n = norm_l(m.v, m.f); M.append(m)
    M += mains_s(s, B1, ep=1.35, tris=1500, qui='G'); M += mains_s(s, N1, ep=1.35, griffe=.75, tris=1900, qui='D')
    # ── pantalon gris, souliers inversés ──
    def pj(c): c.fond(GRIS); c.degrade(.65, 1., GRIS2, 0., .7); plis_jambe(c, 4.8); c.trait([(90, 0), (92, .5), (90, 1)], 3.6)
    M += jambes(s, [(0, .080, .098), (.16, .092, .104), (.44, .080, .090), (.52, .078, .088), (.75, .100, .108), (.90, .112, .118), (1, .100, .104)], pj, bas=.085, n=14, anneaux=13); M.append(tuyau('hanches', [(0, hy + .066, 0), (0, hy - .062, 0)], [(0, .134, .098), (.45, .142, .104), (.8, .12, .094), (1, .06, .07)], GRIS, 'bassin', n=18, anneaux=5, sq=2.4, net=.6)); M.append(robe('ceinture', [(hy + .062, .140, .106), (hy + .02, .148, .112)], lambda c: (c.fond(N1), c.forme([(-9, .1), (9, .1), (9, .9), (-9, .9)], B1, trait=4)), 'bassin', anneaux=2, net=1, n=18))
    for g, col in ((1, (N1, B1)), (-1, (B1, N1))):
        for m in allege(chaussure(s, semelle=col[1], dessus=col[0], langue=col[1], lacet=GRIS3, oeillets=None, L=.330, l=.076, h=.066, tige=.17)):
            m = m if g > 0 else reflet(m)
            if not isinstance(m.peint, str): m.feuille = m.nom + str(g)
            M.append(m)
    # ── écouteurs : deux gouttes violettes et leur fil jusqu'à la poche ──
    for g in (1, -1):
        o = tp(80 * g, -4, 1.30) + V3(0, 0, .012); M.append(boule('ecouteur', o, (.024, .030, .026), lambda c: (c.fond(VIO), c.forme([(90 + 34 * math.cos(q), .5 + .17 * math.sin(q)) for q in np.linspace(0, 6.28, 12)], N2, trait=2.4), c.forme([(-90 + 34 * math.cos(q), .5 + .17 * math.sin(q)) for q in np.linspace(0, 6.28, 12)], N2, trait=2.4)), 'tete', n=10, m=7, brille=.6, lueur=.10, feuille='ecouteur')); M.append(tuyau('tige_e', [o + V3(0, -.012, .010), o + V3(-.004 * g, -.060, .026)], [(0, .0095, .0095), (1, .008, .008)], VIO, 'tete', n=6, anneaux=2, net=1, plume=.7))
        M.append(tuyau('fil', [o + V3(-.004 * g, -.055, .026), Hc + V3(.150 * g, -.20, .155), V3(.075 * g, sy - .06, .160), V3(.0, sy - .22, .158)], [(0, .0055, .0055), (1, .0055, .0055)], VIO, ['tete', 'cou', 'torse'], n=5, anneaux=10, lisse_chemin=1, plume=.6))
    M.append(tuyau('fil_bas', [(0, sy - .215, .158), (.030, sy - .34, .162), (.100, hy + .12, .148), (.150, hy + .02, .125)], [(0, .0065, .0065), (1, .0055, .0055)], VIO, ['torse', 'colonne', 'bassin'], n=5, anneaux=9, lisse_chemin=1, plume=.6)); M.append(boule('jonction', (0, sy - .215, .160), (.012, .017, .012), VIO2, 'torse', n=6, m=5, plume=.7))
    V_ = dict(trait=ENCRE, peau=B1, oeil=dict(x=.200, y=.560, l=.158, h=.140, rx=.36, ry=.78, repos=.45, queue=.06, iy=-.08, inc=-.10, t=.0145, lueur='#ffffff'), oeilG=dict(iris='#4a4158', pupille='#120e19', blanc='#ffffff', trait=ENCRE, cerne='#b9aec8'), oeilD=dict(iris='#f3eef7', pupille='#120e19', blanc='#4b425e', trait='#f3eef7', cerne='#5d5370', lueur=0), base=dict(), bouche=dict(non=1))
    return s, M, dict(nom='Raven', visage=V_, chaines=chs, souples=sou, encre=ENCRE, contour='#4b4260', taille=1.65)
