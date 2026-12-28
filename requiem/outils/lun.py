"""Lun, d'après son dessin : silhouette bleu nuit cernée de clair, grandes oreilles à éclair, touffes en pointes, losange au front, pull trop grand, deux longues queues fourchues."""
from patrons import *
NUIT, CHEV, MECHE, BLANC, PLI, CLAIR, OMBRE = '#252942', '#2c3152', '#6d7aa8', '#d6dcda', '#7a98a8', '#f4f6f8', '#1c1f34'
K = .00152
def px(x, y, z=0.): return V3((x - 470) * K, (1160 - y) * K, z)  # relevé direct sur le dessin
def fabrique():
    s = rig(H=1.60, tete=.300, epaule=.128, hanche=.060, jambe=.505, bras=.200, avant=.185, main=.078, pied=.19, cou=.03); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .148, 0); R = V3(.166, .156, .150); tp = crane(Hc, R); ch = []; so = {}
    # ── tête ──
    tete = boule('tete', Hc, R, NUIT, 'tete', n=32, m=24, plume=1.7, deforme=lambda d: np.stack([1 + .05 * np.exp(-((d[:, 1] + .30) / .4) ** 2), np.where(d[:, 1] < 0, .96, 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .05, -.012)], [(0, .055, .052), (1, .060, .054)], NUIT, ['tete', 'cou', 'torse'], n=12, anneaux=4, plume=0.))
    # ── oreilles / cornes de félin, intérieur en éclair clair ──
    OR = []
    for g, S, tip in ((-1, 'D', px(318, 58, -.016)), (1, 'G', px(606, 26, -.016))):
        b = V3(g * .088, Hc[1] + .040, -.010); q = tip - b; ex = nz(V3(q[1] * g, -q[0] * g, 0)); o = tuyau('oreille_' + S, [tip, tip * .66 + b * .34 + ex * .010, tip * .30 + b * .70 + ex * .008, b], [(0, .003, .003), (.08, .015, .012), (.34, .044, .030), (.62, .068, .044), (.85, .084, .056), (1, .084, .062)], lambda c: (c.fond(NUIT), c.trait([(150, .2), (165, .5), (160, .8)], 5, MECHE), c.trait([(-150, .3), (-160, .55), (-150, .8)], 4, MECHE)), 'tete', n=20, anneaux=13, net=.1, lisse_chemin=1, plume=1.7); OR.append(o)
    M += OR
    # ── cheveux : touffes de joue en pointes, dents dessous, crinière derrière ──
    def pc(c):
        c.fond(CHEV); c.degrade(.55, 1., NUIT, 0., 1.); c.trait([(56, .10), (66, .50), (84, .92)], 5, MECHE, (.1, 1, .7, .05)); c.trait([(112, .24), (106, .58), (96, .90)], 4.4, MECHE, (.05, 1, .05)); c.trait([(270, .15), (270, .9)], 4, MECHE, (.1, 1, .1))
    def pj(c): c.fond(NUIT); c.trait([(118, .34), (108, .60), (94, .88)], 4.6, MECHE, (.05, 1, .05)); c.trait([(66, .46), (76, .70), (88, .92)], 4.2, MECHE, (.05, 1, .05)); c.trait([(-110, .3), (-94, .9)], 4.2, MECHE, (.05, 1, .05))
    calotte = boule('calotte', Hc + [0, .001, -.014], R * [1.05, 1.03, 1.10], lambda c: (c.fond(CHEV), *[c.trait([(a, .12), (a * 1.02, .36), (a, .6)], 4, MECHE, (.05, 1, .05)) for a in (-168, -140, -112, 112, 140, 168)]), 'tete', n=26, m=17, deforme=lambda d: 1 - .20 * ss(-.42, -.18, d[:, 2]), plume=1.7); M.append(calotte)
    L = lambda nom, P, w, ep=.42, att='tete', n=12, dehors=None, pe=pc, **k: M.append(meche(nom, P, w, ep, dehors or ('c', Hc - [0, .02, .03]), pe, att, (.16, .24), n=n, dens=1.6, feuille='joues' if pe is pj else 'cheveux', **{'plume': 1.6, **k}))
    def pique(nom, P, w, ep=.45, n=12, os=2, dehors=None, pe=pc): l = chaine_os(s, 'ch_' + nom, 'tete', P[1:], os); ch.append(l); so[l[0]] = dict(raide=170, amorti=10, max=.35, poids=.6); L(nom, P, w, ep, ('chaine', ['tete', *l]), n, dehors, pe)
    H0 = Hc[1]
    for g, S in ((-1, 'D'), (1, 'G')):
        pique('joue' + S, [V3(g * .070, H0 - .038, .010), V3(g * .150, H0 - .056, .016), V3(g * .220, H0 - .064, .010), V3(g * .288, H0 - .028, .002)], [.062, .076, .050, 0], .62, 13, 2, (g * .12, .05, 1), pj)
        pique('dent' + S, [V3(g * .070, H0 - .085, .0), V3(g * .132, H0 - .112, .012), V3(g * .186, H0 - .144, .010), V3(g * .230, H0 - .154, .004)], [.044, .048, .032, 0], .62, 11, 2, (g * .12, .05, 1), pj)
        pique('dent2' + S, [V3(g * .060, H0 - .115, -.004), V3(g * .112, H0 - .148, .006), V3(g * .150, H0 - .180, .006), V3(g * .176, H0 - .196, .0)], [.036, .036, .024, 0], .62, 10, 2, (g * .12, .05, 1), pj)
        pique('cr1' + S, [tp(140 * g, 34, .98), tp(140 * g, 10, 1.22), tp(142 * g, -14, 1.60), tp(140 * g, -20, 2.10)], [.052, .084, .064, 0], .46)
        pique('cr2' + S, [tp(140 * g, 4, .98), tp(148 * g, -20, 1.28), tp(152 * g, -42, 1.72), tp(148 * g, -48, 2.24)], [.058, .092, .068, 0], .46)
        pique('cr3' + S, [tp(150 * g, 56, .98), tp(150 * g, 32, 1.24), tp(152 * g, 8, 1.62), tp(150 * g, 2, 2.14)], [.058, .092, .066, 0], .46)
    pique('nuque', [tp(180, 20, .98), tp(180, -8, 1.24), tp(180, -34, 1.66), tp(180, -44, 2.30)], [.060, .100, .074, 0], .44)
    pique('som', [tp(180, 78, .92), tp(180, 54, 1.20), tp(180, 32, 1.62), tp(180, 26, 2.10)], [.058, .092, .066, 0], .44)
    E1 = np.array([(327, 68), (362, 122), (386, 142), (355, 142), (388, 170), (432, 134), (410, 98), (402, 122), (374, 90)], float); E1 = np.stack([(E1[:, 0] - 470) * K, (1160 - E1[:, 1]) * K], 1); q1 = px(318, 58)[:2] - [-.088, H0 + .040]; e1 = E1 - [-.088, H0 + .040]; lo = np.stack([e1 @ q1 / (q1 @ q1), (e1[:, 0] * q1[1] - e1[:, 1] * q1[0]) / np.linalg.norm(q1)], 1)
    for g, S in ((-1, 'D'), (1, 'G')): tip = px(318, 58) if g < 0 else px(606, 26); q = (tip - V3(g * .088, H0 + .040, 0))[:2]; pe = V3(q[1], -q[0], 0)[:2] / np.linalg.norm(q) * -g; M.append(decalque('eclair_' + S, V3(g * .088, H0 + .040, 0)[:2] + lo[:, :1] * q + lo[:, 1:] * pe, [tete, *OR], BLANC, 'tete', leve=.004, plume=.6))
    # ── pull trop grand ──
    def pp(c):
        c.fond(BLANC)
        for g in (1, -1): c.trait([(g * 66, .20), (g * 58, .34), (g * 56, .50)], 5, PLI, (.4, 1, .6, .1))
        c.trait([(-74, .845), (-48, .875), (-20, .945), (2, .985)], 5.5, PLI, (.2, 1, 1, .4)); c.trait([(-74, .85), (-60, .862), (-50, .858)], 4, PLI); c.trait([(40, .80), (22, .86), (10, .855)], 4.5, PLI); c.trait([(130, .3), (150, .5), (148, .66)], 5, PLI); c.trait([(-128, .36), (-150, .55)], 4.4, PLI); c.trait([(-160, .82), (170 - 360, .86)], 4, PLI); c.trait([(120, .84), (150, .80), (178, .83)], 4.6, PLI)
    def ourlet(u, an): return 1 + .10 * max(0, (u - .86) / .14) * np.sin(np.radians(an * 3 + 40))
    T0 = sy + .012; M.append(tuyau('pull', [(0, T0, -.010), (0, hy + .10, -.002), (0, .800, .004)], [(0, .066, .054), (.030, .098, .066), (.10, .142, .084), (.26, .134, .096), (.45, .128, .098), (.62, .130, .102), (.78, .146, .114), (.90, .158, .124), (.97, .150, .118), (1, .132, .104)], pp, ['bassin', 'colonne', 'torse'], n=28, anneaux=17, sq=2.35, net=.45, plume=1.6, dur=.05, module=ourlet))
    # ── bras : manche longue et large à gauche, manche courte déchirée à droite, bras de vide ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    def pm(c): c.fond(BLANC); c.trait([(-30, .52), (4, .475), (40, .50), (66, .57)], 5.5, PLI, (.2, 1, 1, .2)); c.trait([(-16, .14), (-6, .28), (4, .42)], 5, PLI, (.3, 1, .1)); c.trait([(130, .5), (170, .54)], 5, PLI); c.trait([(-160, .56), (-120, .5)], 4.4, PLI); c.trait([(20, .92), (10, .84), (18, .74)], 4, PLI); c.trait([(-70, .93), (-60, .84)], 4, PLI)
    M.append(tuyau('manche', [a - d * .040 + [0, .004, 0], a, b, w + d * .030], [(0, .044, .046), (.10, .056, .060), (.28, .052, .056), (.44, .056, .058), (.54, .072, .068), (.74, .084, .076), (.90, .088, .080), (1, .068, .062)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=17, net=.55, plume=1.6, dur=.022))
    aD, bD, wD = [q * [-1, 1, 1] for q in (a, b, w)]; dD = d * [-1, 1, 1]; ex = nz(np.cross((0, 0, 1), dD)); ez = V3(0, 0, 1)
    def court(A, T): t = np.radians(A); r = np.interp(T, [0, .25, .6, 1], [.046, .062, .062, .068]); l = -.040 + T * (.185 + .030 * (1 - tri(A / 72. + .2)) + .014 * tri(A / 40.)); o = aD; return o + dD * l[..., None] + ex * (np.sin(t) * r)[..., None] + ez * (np.cos(t) * r)[..., None]
    M += nappe('manche_c', court, -180, 180, 36, 6, .005, lambda c: (c.fond(BLANC), c.trait([(24, .2), (10, .5), (14, .9)], 5, PLI, (.2, 1, .4)), c.trait([(150, .4), (170, .8)], 4, PLI), *[c.trait([(q, 1.0), (q + 4, .86)], 3, PLI, (1, .1)) for q in range(-170, 180, 34)]), ['torse', 'epaule_D', 'bras_D'], OMBRE, ferme=True, plume=1.6, dur=.022)
    M.append(tuyau('bras_vide', [aD, bD, wD + dD * .01], [(0, .034, .036), (.4, .031, .033), (.5, .033, .034), (.6, .033, .033), (.92, .025, .026), (1, .024, .025)], lambda c: (c.fond(NUIT), c.trait([(-30, .22), (-10, .34), (-24, .46)], 5, MECHE), c.trait([(40, .30), (20, .44), (30, .60)], 4, MECHE), c.trait([(120, .3), (150, .5), (130, .7)], 4, MECHE)), ['bras_D', 'avant_D'], n=12, anneaux=11, net=.1, plume=1.7, dur=.02))
    M += mains(s, NUIT, ep=1.12, griffe=.10, plume=1.1)
    # ── short clair, jambes interminables, bottes pointues ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    m = tuyau('short_G', [h + [.002, .050, 0], h + [.004, -.118, .002]], [(0, .064, .092), (.45, .066, .084), (.92, .067, .078), (1, .062, .072)], lambda c: (c.fond(BLANC), c.trait([(-70, .2), (-86, .6), (-88, .98)], 5, PLI, (.2, 1, .6)), c.trait([(30, .7), (44, .84)], 4, PLI)), ['bassin', 'cuisse_G'], n=18, anneaux=6, net=.6, plume=1.6); m.v[:, 0] = np.maximum(m.v[:, 0], .005); M += [m, reflet(m)]
    m = tuyau('jambe_G', [h + [.004, -.080, .002], k + [.003, 0, .002], an + [0, .055, .004]], [(0, .052, .058), (.35, .053, .057), (.52, .051, .054), (.70, .051, .055), (.92, .043, .045), (1, .044, .046)], lambda c: (c.fond(NUIT), c.trait([(24, .50), (52, .485), (74, .50)], 4, MECHE), c.trait([(-168, .5), (170, .52)], 4, MECHE)), ['cuisse_G', 'jambe_G'], n=16, anneaux=16, net=.1, plume=1.7, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .004); M += [m, reflet(m)]
    o = V3(an[0], 0, an[2]); t = nz(V3(.36, 0, 1)); m = tuyau('botte_G', [o + [0, .165, .004], o + [0, .095, .006], o + t * .040 + [0, .058, 0], o + t * .130 + [0, .046, 0], o + t * .220 + [0, .030, 0], o + t * .292 + [0, .013, 0]], [(0, .047, .049), (.12, .047, .049), (.28, .060, .068), (.52, .066, .052), (.78, .044, .032), (.93, .020, .015), (1, .004, .005)], lambda c: (c.fond(NUIT), c.trait([(-46, .22), (-8, .255), (34, .235)], 5, CLAIR, (.2, 1, .2)), c.trait([(60, .4), (44, .62), (20, .84)], 3.6, MECHE)), ['jambe_G', 'pied_G', 'orteil_G'], n=16, anneaux=18, net=.05, lisse_chemin=1, devant=(0, .5, 1), plume=1.7, dur=.02); m.v[:, 1] = np.maximum(m.v[:, 1], .0); M += [m, reflet(m)]
    m = tuyau('talonnette_G', [o + [0, .070, -.012], o + [0, .0, -.030]], [(0, .040, .040), (.6, .036, .040), (1, .034, .036)], NUIT, 'pied_G', n=12, anneaux=4, net=.2, plume=1.7); M += [m, reflet(m)]
    # ── deux longues queues en S, bout clair fourchu à pointes sombres ──
    def pq(c):
        c.fond(NUIT); c.trait([(60, .06), (66, .5), (60, .9)], 6, MECHE, (.05, 1, .05)); c.trait([(-120, .1), (-126, .6)], 5, MECHE, (.05, 1, .05))
        for t in (.885, .925): c.bande(t, t + .012, CLAIR)
        c.bande(.965, 1.02, BLANC); c.ligne([(-180, .965), (180, .965)], 4, PLI)
    def pf(c):
        c.fond(BLANC)
        for u, v in ((-.02, .27), (.73, 1.02)): c.forme([(c.a0 - 5, u), (c.a1 + 5, u), *[(q, v + (.03 if i % 2 else -.01)) if u < 0 else (q, u) for i, q in enumerate(np.linspace(c.a1 + 5, c.a0 - 5, 13))], (c.a0 - 5, v)], NUIT)
        c.forme([(c.a0 - 5, .73), *[(q, .73 + (-.03 if i % 2 else .01)) for i, q in enumerate(np.linspace(c.a0 - 5, c.a1 + 5, 13))], (c.a1 + 5, 1.02), (c.a0 - 5, 1.02)], NUIT)
        for t in (.36, .64): c.trait([(-170, t), (-60, t + .02), (60, t - .02), (170, t)], 3.4, PLI, (.3, 1, .3))
    for g, S, dy in ((-1, 'D', 0.), (1, 'G', -.012)):
        P = [V3(g * x, y + dy * (1.2 - y), z) for x, y, z in ((.022, .885, -.085), (.075, 1.06, -.170), (.165, 1.150, -.175), (.205, 1.050, -.150), (.160, .935, -.165), (.180, .830, -.200), (.226, .710, -.205), (.196, .575, -.185), (.140, .455, -.175), (.165, .345, -.170), (.250, .310, -.150), (.330, .368, -.120), (.352, .404, -.108))]
        l = chaine_os(s, 'qu' + S, 'bassin', P, 9); ch.append(l); so[l[0]] = dict(raide=90, amorti=5, max=.4, poids=.3); M.append(corde('queue_' + S, P, [.030, .036, .040, .040, .040, .040, .039, .038, .036, .032], pq, ('chaine', ['bassin', *l]), n=12, anneaux=40, devant=(0, .2, 1), feuille='queue', plume=1.7))
        c0 = P[-1]; M.append(tuyau('fourche_' + S, [c0 + [g * .074, -.060, .02], c0 + [g * .050, -.018, .010], c0 + [g * .010, .012, 0], c0 + [g * -.040, .046, .006], c0 + [g * -.078, .124, .016]], [(0, .001, .001), (.14, .018, .017), (.34, .033, .031), (.5, .037, .034), (.66, .033, .031), (.86, .018, .017), (1, .001, .001)], pf, l[-1], n=14, anneaux=16, net=0., lisse_chemin=1, feuille='fourche', plume=1.7))
    # ── visage : traits clairs ──
    y0 = .345; ma = [dict(f='ligne', p=[(.5 + g * x0, y0 + v0), (.5 + g * x1, y0 + v1)], col=CLAIR, l=.0125) for g in (1, -1) for x0, v0, x1, v1 in ((.016, -.078, .078, -.016), (.078, .016, .020, .072))]
    ma += [dict(f='rond', p=[.5, y0, .020, .024], col=CLAIR, l=.0105), dict(f='rond', p=[.5, y0, .008, .010], col=CLAIR), dict(f='rond', p=[.655, y0 + .012, .018, .024], col=CLAIR, l=.0105, m=1), dict(f='rond', p=[.738, y0 + .040, .0145, .018], col=CLAIR, m=1), dict(f='ligne', p=[(.472, .800), (.50, .794), (.530, .798)], col=CLAIR, l=.0105)]
    ma += [dict(f='ligne', p=[(.5 + g * (.190 + u), .672 + v), (.5 + g * (.190 + u + e), .672 + v + .042)], col=CLAIR, l=.0125) for g in (1, -1) for u, v, e in ((-.072, .006, -.022), (.004, .020, .002), (.074, -.004, .024))]
    V_ = dict(trait=CLAIR, peau=NUIT, oeil=dict(x=.190, y=.600, l=.118, h=.098, t=.0150, blanc=OMBRE, iris=CLAIR, pupille=CLAIR, rx=.34, ry=1.0, repos=.54, queue=-.16, iy=-.42, vers=-.12, pli=0, ombre=0, bas=[.1, .8, .5, .8, .2]), base=dict(c=1.62, w=1., bas=.12), bouche=dict(y=.815, l=.285, t=.0150, fond=OMBRE, langue=MECHE, dents=CLAIR), marques=ma)
    return s, M, dict(nom='Lun', visage=V_, chaines=ch, souples=so, encre=PLI, contour=CLAIR)
