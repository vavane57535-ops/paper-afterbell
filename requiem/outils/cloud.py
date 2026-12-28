"""Miss Cloud : grande femme-nuage au calme inquiétant. Chevelure de cumulus en traînes, robe sévère à col haut qui se dissout en brume au sol (pas de jambes). Les éclairs dorment dans les cheveux (os « eclairs » : échelle 1 = cachés, 2,4 = colère)."""
from ski import *
import os as _os
ENCRE = '#1c1730'; PEAU, N1, N2, N3, N4, ROBE, ROBE2, ROBE3, PERLE, OR, ECL = '#e6ebf6', '#ffffff', '#dfe2f3', '#a9abd0', '#6f7099', '#3c4064', '#25274a', '#5a6190', '#f2f0fa', '#e9c45a', '#ffe26a'
def fabrique():
    s = rig(H=2.06, tete=.36, epaule=.138, hanche=.092, jambe=.500, bras=.300, avant=.290, main=.105, pied=.20, cou=.075); M = []; hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .176, .002); R = V3(.170, .182, .166); tp = sur(Hc, R); chs = []; sou = {}
    def chaine(nom, P, k, pere='tete', **o): a = chaine_os(s, nom, coupe_os(P, k), pere); chs.append(a); sou[a[0]] = dict(raide=30, amorti=5, max=.8, poids=.7) | o; return ('chaine', [pere, *a])
    M.append(boule_tete(s, Hc, R, PEAU, menton=.24, joue=.01, n=26, m=18)); M.append(tuyau('cou', [(0, ny + .06, -.006), (0, sy - .06, -.012)], [(0, .040, .042), (.5, .038, .040), (1, .062, .054)], PEAU, ['tete', 'cou', 'torse'], n=12, anneaux=6, plume=.8))
    # ── nuages ──
    def pn(c):
        c.fond(N1); c.degrade(.34, .66, N2, 0., 1.); c.degrade(.58, .98, N3, 0., 1.)
        for a, t, k in ((-120, .42, 1.), (-30, .52, 1.2), (60, .40, 1.), (140, .55, 1.1), (15, .72, .9), (-90, .74, .9), (105, .74, .8)): c.trait([(a - 15 * k, t + .050 * k), (a - 11 * k, t - .030 * k), (a + 2 * k, t - .050 * k), (a + 13 * k, t - .005 * k), (a + 9 * k, t + .040 * k), (a + 2 * k, t + .022 * k)], 4.2, N4, (.2, 1, 1, .8, .2))
    def pn2(c): c.fond(N2); c.degrade(.25, .95, N3, 0., 1.); [c.trait([(a - 15, t + .04), (a - 10, t - .03), (a + 3, t - .05), (a + 13, t)], 4.2, N4) for a, t in ((-120, .42), (-30, .52), (60, .40), (140, .55), (15, .72))]
    i_ = [0]
    def bouffee(c, r, att='tete', sombre=False, n=13, m=9, e=(1, .92, 1)):
        i_[0] += 1; q = i_[0] * 2.39996; rt = np.array([[math.cos(q), 0, math.sin(q)], [0, 1, 0], [-math.sin(q), 0, math.cos(q)]]); M.append(boule('nuage', c, np.asarray(e, float) * r, pn2 if sombre else pn, att, n=n, m=m, rot=rt, feuille='nuage2' if sombre else 'nuage', plume=1.25, deforme=lambda d: 1 + .055 * np.sin(5 * np.arctan2(d[:, 0], d[:, 2]) + 1) * np.sin(3.1 * np.arccos(np.clip(d[:, 1], -1, 1)))))
    M.append(calotte(Hc, R, N2, k=1.09, front=.30, creux=.17, plume=1.2))
    # grande masse au-dessus et autour du crâne
    for az, el, k, r in ((0, 82, 1.45, .150), (62, 62, 1.55, .150), (-58, 60, 1.62, .160), (150, 58, 1.60, .165), (-140, 52, 1.55, .160), (92, 26, 1.52, .140), (-94, 22, 1.55, .145), (132, 14, 1.52, .155), (-130, 10, 1.52, .155), (180, 20, 1.50, .160), (22, 78, 2.05, .110), (-26, 76, 2.15, .125)): bouffee(tp(az, el, k), r)
    for az, el, k, r in ((34, 52, 1.22, .078), (4, 58, 1.22, .080), (-30, 50, 1.22, .082), (62, 34, 1.24, .072), (-60, 32, 1.24, .074), (76, 6, 1.26, .070), (-76, 4, 1.26, .070)): bouffee(tp(az, el, k), r, n=11, m=8)
    # traînes : deux sur les côtés, une longue dans le dos
    def traine(nom, P, rs, k, **o):
        at = chaine(nom, P, k, **o); Q, _ = le_long(P, np.linspace(.04, 1, len(rs)))
        for j, (p, r) in enumerate(zip(Q, rs)):
            a = j * 2.4 + len(P); u = j / (len(rs) - 1); bouffee(p + V3(math.cos(a), 0, math.sin(a)) * r * .22, r, at, sombre=u > .55, n=10, m=7, e=(1, 1.10, 1))
            if j < len(rs) - 1: q_ = p + V3(math.cos(a + 2.6) * .92, -.42, math.sin(a + 2.6) * .92) * r; bouffee(q_, r * (.62 + .10 * math.sin(j * 1.7)), at, sombre=u > .40, n=9, m=6)
        return at
    for g, S in ((1, 'G'), (-1, 'D')): traine('nu' + S, [tp(100 * g, -8, 1.42), Hc + V3(.250 * g, -.30, -.02), Hc + V3(.285 * g, -.52, .0), Hc + V3(.255 * g, -.76, .03), Hc + V3(.300 * g, -.98 - .08 * g, .02)], [.128, .142, .118, .126, .096, .078, .044], 4)
    traine('nudos', [tp(180, -8, 1.40), Hc + V3(0, -.34, -.27), Hc + V3(.04, -.66, -.33), Hc + V3(-.03, -.98, -.38), Hc + V3(.06, -1.28, -.46), Hc + V3(.0, -1.52, -.58)], [.165, .185, .160, .172, .140, .128, .098, .078, .040], 5)
    # deux boucles de brume qui encadrent le visage
    def ph(c): c.fond(N1); c.degrade(.3, 1., N3, 0., 1.); c.trait([(60, .1), (84, .5), (90, .9)], 4., N4); c.trait([(124, .1), (104, .5), (94, .9)], 4., N4)
    for g, S in ((1, 'G'), (-1, 'D')): P = [tp(74 * g, 8, 1.18), tp(70 * g, -30, 1.24), Hc + V3(.150 * g, -.24, .10), Hc + V3(.175 * g, -.36, .12), Hc + V3(.135 * g, -.44, .13), Hc + V3(.120 * g, -.39, .13)]; M.append(lame('boucle', P, [.034, .042, .034, .026, .016, 0], .6, ('c', Hc - V3(0, .2, .05)), ph, chaine('boucle' + S, P[1:5], 2, raide=60), n=13, feuille='boucle'))
    # ── robe longue et sobre ──
    y1 = .075
    def pr(c):
        c.fond(ROBE); c.degrade(.45, .92, ROBE2, 0., 1.); c.degrade(.90, 1.02, N4, 0., .9)
        for t in np.linspace(.055, .50, 12): c.forme([(3.6 * k_ * math.cos(q), t + .0055 * math.sin(q)) for q in np.linspace(0, 6.28, 9) for k_ in ((1 + 1.2 * (1 - min(1, t / .1))),)], PERLE, trait=2.6)
        c.ligne([(7, .03), (6, .3), (5, .56)], 3.6)
        for g in (1, -1):
            c.trait([(g * 40, .06), (g * 34, .20), (g * 22, .345)], 5); c.trait([(g * 74, .10), (g * 66, .24), (g * 48, .345)], 4.6); c.trait([(g * 140, .1), (g * 150, .24), (g * 160, .34)], 4.6)
            for a, t0 in ((16, .42), (36, .40), (58, .43), (80, .41), (104, .43), (128, .41), (152, .43), (172, .41)): c.trait([(g * a, t0), (g * (a + 1.5), .66), (g * a, .985)], 6., ENCRE, (.1, .8, 1, .5)); c.trait([(g * (a + 9), t0 + .22), (g * (a + 9), .97)], 3.4, ROBE3, (.1, 1, .3))
    M.append(robe('robe', [(sy + .015, .056, .052), (sy - .025, .118, .078), (sy - .10, .148, .098), (hy + .30, .132, .096), (hy + .17, .106, .084), (hy + .08, .128, .104), (hy - .10, .186, .166), (hy - .50, .270, .250), (.22, .330, .315), (y1, .400, .385)], pr, buste(s, y1, lx=.13, k=.52), n=24, anneaux=16, dur=.05, bouts=(True, True)))
    M.append(tuyau('col', [(0, sy + .092, .008), (0, sy - .02, -.004)], [(0, .054, .056), (.12, .061, .063), (.6, .062, .062), (1, .088, .074)], lambda c: (c.fond(ROBE3), c.ligne([(-180, .14), (180, .14)], 2.6, PERLE), c.trait([(0, .15), (0, 1)], 3.4)), ['cou', 'torse'], n=14, anneaux=5, net=.6))
    M.append(extrude('broche', [(-.010, .046), (.026, .046), (.010, .012), (.030, .012), (-.016, -.052), (-.002, -.008), (-.024, -.008)], .014, .004, ((0, sy + .012, .082), (1, 0, 0), (0, 1, .1)), OR, ['torse', 'cou'], brille=.9, plume=.8))
    M.append(robe('ceinture', [(hy + .205, .110, .088), (hy + .195, .118, .096), (hy + .145, .118, .096), (hy + .135, .110, .090)], lambda c: (c.fond(ROBE2), c.ligne([(-180, .3), (180, .3)], 2.2, ROBE3), c.ligne([(-180, .72), (180, .72)], 2.2, ROBE3)), ['bassin', 'colonne'], anneaux=4, net=1, n=18, bouts=(False, False)))
    at = buste(s, y1, lx=.13, k=.52)
    for j in range(13): a = math.radians(j * 360 / 13 + 8); bouffee(V3(math.sin(a) * .385, .085 + .018 * math.sin(j * 2.3), math.cos(a) * .370), .098 + .020 * math.sin(j * 1.9), at, sombre=j % 3 != 0, n=10, m=7)
    # ── manches étroites, poignets de brume, mains fines ──
    def pm(c): c.fond(ROBE); c.degrade(.5, 1., ROBE2, 0., .8); plis_bras(c, 4.4); [c.forme([(90 + 9 * math.cos(q), t + .010 * math.sin(q)) for q in np.linspace(0, 6.28, 9)], PERLE, trait=2.4) for t in (.70, .76, .82, .88)]
    M += manches(s, [(0, .048, .050), (.09, .074, .076), (.22, .062, .064), (.48, .045, .048), (.60, .050, .052), (.90, .046, .048), (1, .044, .046)], pm, n=10, anneaux=11)
    d, w = s.d, s.P['main_G']; no = V3(math.sin(ANG), math.cos(ANG), 0); T = []
    for j in range(5): a = j * 2 * math.pi / 5; p = w - d * .012 + (no * math.cos(a) + V3(0, 0, 1) * math.sin(a)) * .036; T.append(p)
    for g in (1, -1):
        for j, p in enumerate(T): bouffee(p * V3(g, 1, 1), .040 + .006 * math.sin(j * 2), 'avant_' + ('G' if g > 0 else 'D'), n=8, m=6)
    M += mains_s(s, PEAU, ep=1.05, griffe=.30, tris=1400)
    # ── éclairs : endormis dans les nuages, os « eclairs » à agrandir ──
    s.os('eclairs', 'tete', Hc + V3(0, .05, -.02), Hc + V3(0, .25, -.02)); O = s.P['eclairs'] if 'eclairs' in s.P else Hc + V3(0, .05, -.02); K_ = float(_os.environ.get('ECLAIRS', 1))
    zig = [(-.012, .0), (.022, .0), (.014, .092), (.048, .088), (.022, .142), (.046, .139), (-.004, .222), (.006, .162), (-.020, .166), (-.002, .110), (-.030, .114)]
    for az, el, k in ((38, 48, 1.), (-34, 56, 1.12), (80, 30, .95), (-82, 24, 1.), (4, 84, 1.1), (128, 44, 1.), (-126, 40, 1.05)): D = nz(V3(math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)) * .7)); X = nz(np.cross(D, V3(0, 0, 1)) + 1e-6); M.append(extrude('eclair', [(x * K_ * k * 1.1, y * K_ * k) for x, y in zig], .022 * K_, .006 * K_, (O + D * .045 * K_, X, D), ECL, 'eclairs', lueur=.85, plume=1.))
    V_ = dict(trait=ENCRE, peau=PEAU, oeil=dict(x=.190, y=.545, l=.150, h=.120, iris='#7c9be0', pupille='#eef4ff', rx=.40, ry=.92, repos=.40, queue=-.16, iy=.02, cils=3, t=.0145, cerne='#b4bbdc'), base=dict(c=.85, w=1.15), bouche=dict(y=.760, l=.108, t=.0115))
    return s, M, dict(nom='Miss Cloud', visage=V_, chaines=chs, souples=sou, encre=ENCRE, taille=2.2)
