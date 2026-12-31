"""Les trois personnages de la cassette 04, d'après les dessins de l'utilisateur, en pose neutre.
Shawn : grand bonnet mou, cheveux blancs en bataille, visage gris, paupières lourdes, sweat ouvert sur une chemise à pans pointus, avant-bras bandés, pantalon évasé.
Hyuto : tout en violets, col roulé, masse de boucles qui cache un œil, un œil fendu blanc, un sourire blanc, longue queue à pointe de flèche.
Raven : cheveux noirs à mèches blanches, œil cyan, chemise bouffante à jabot, gilet, deux ceintures à boucle de cuivre, gant noir, pantalon large, lanière à la cuisse.
Fabrique : python tapes/outils/perso/labo_gens.py shawn|hyuto|raven [sortie.glb]"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils')); sys.path.append(ICI)
from ski import *
from outils_quatre import vers_visage, oeil_trace, releve, fin, tete_ronde, mains_dessin
ENCRE = '#100d14'
def atelier(s, Hc, R):
    """Mèches et chaînes d'os de la tête."""
    M, chs, sou = [], [], {}; tp = sur(Hc, R)
    def chaine(nom, P, k, pere='tete', **o): a = chaine_os(s, nom, coupe_os(P, k), pere); chs.append(a); sou[a[0]] = dict(raide=90, amorti=7, max=.5, poids=.8) | o; return ('chaine', [pere, *a])
    def meche(ph):
        def me(nom, P, w, ep=.42, k=0, n=10, fin_=('c', Hc - V3(0, .08, .02)), peint=None, **o): M.append(lame(nom, P, w, ep, fin_, peint or ph, chaine(nom, P[1:], k, **o) if k else 'tete', n=n, feuille='cheveux_bl' if peint else 'cheveux'))
        return me
    return M, chs, sou, tp, chaine, meche
def traits(col, bas=None, encre=ENCRE, e=4.4, haut=None):
    def ph(c):
        c.fond(col)
        if haut: c.degrade(.0, .4, haut, .7, 0.)
        if bas: c.degrade(.55, 1., bas, 0., .6)
        for a, q in ((52, .8), (92, 1.1), (132, .75)): c.trait([(a, .12), (a + (90 - a) * .25, .55), (90 + (a - 90) * .25, .94)], e * q, encre, (.2, 1, .1))
    return ph
# ───────────── Shawn ─────────────
def shawn():
    s = rig(H=1.66, tete=.330, epaule=.120, hanche=.080, jambe=.500, bras=.240, avant=.226, main=.088, pied=.24, cou=.03); hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .160, -.002); R = V3(.188, .168, .172); M, chs, sou, tp, chaine, meche = atelier(s, Hc, R)
    GR, BL, SW, SW2, NO, BA = '#565452', '#f1eff0', '#3f3d3e', '#302e30', '#1b191d', '#dcd8d8'
    T = tete_ronde(Hc, R, GR, .04, .04, pointu=.06, bas=1.0); M.append(T); M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .048, .046), (1, .054, .05)], NO, ['tete', 'cou', 'torse'], n=10, anneaux=4, plume=.5))
    ph = traits(BL, '#cfcad2', '#2a2730', 3.8); me = meche(ph); M.append(calotte(Hc, R, BL, k=1.06))
    # frange : deux rideaux qui s'écartent, une longue mèche fine entre les yeux
    me('fr0', [tp(6, 58, 1.05), tp(4, 34, 1.18), tp(5, 8, 1.20), tp(4, -24, 1.13)], [.024, .034, .022, 0], .32)
    for i, (a0, e1, a2, e2, a3, e3, w) in enumerate(((-4, 34, -20, 18, -42, 9, .056), (-26, 36, -44, 16, -70, 2, .058), (-52, 32, -72, 8, -98, -8, .054), (18, 34, 32, 18, 54, 9, .056), (40, 36, 58, 16, 80, 2, .058), (64, 32, 82, 8, 104, -8, .054))): me(f'ri{i}', [tp(a0, 60, 1.05), tp(a0 + (a2 - a0) * .3, e1, 1.18), tp(a2, e2, 1.20), tp(a3, e3, 1.34)], [w * .8, w, w * .72, 0], .34)
    for g, S in ((1, 'G'), (-1, 'D')):
        me('te' + S, [tp(78 * g, 24, 1.05), tp(80 * g, -8, 1.17), Hc + V3(.200 * g, -.120, .050), Hc + V3(.176 * g, -.200, .070)], [.044, .056, .040, 0], .36, 2)
        me('re' + S, [tp(96 * g, 14, 1.05), tp(96 * g, -14, 1.20), Hc + V3(.236 * g, -.112, .010), Hc + V3(.300 * g, -.128, .020)], [.044, .056, .038, 0], .36, 2)
        me('co' + S, [tp(118 * g, 10, 1.05), tp(118 * g, -20, 1.18), Hc + V3(.200 * g, -.160, -.070), Hc + V3(.236 * g, -.236, -.080)], [.05, .066, .046, 0], .38, 2)
        me('do' + S, [tp(152 * g, 6, 1.05), tp(150 * g, -24, 1.18), Hc + V3(.105 * g, -.180, -.165), Hc + V3(.120 * g, -.262, -.190)], [.056, .074, .052, 0], .38, 2, fin_=(0, 0, -1))
        me('nu' + S, [tp(132 * g, -20, 1.0), Hc + V3(.10 * g, -.150, -.05), Hc + V3(.112 * g, -.206, .010), Hc + V3(.080 * g, -.250, .030)], [.05, .06, .044, 0], .4)
    me('do0', [tp(180, 6, 1.05), tp(180, -24, 1.18), Hc + V3(0, -.185, -.185), Hc + V3(.01, -.275, -.205)], [.056, .074, .052, 0], .38, 2, fin_=(0, 0, -1))
    # bonnet : bord côtelé sombre, poche qui tombe sur sa gauche jusqu'à l'épaule
    M.append(tuyau('bord_bonnet', [Hc + V3(-.004, .056, -.018), Hc + V3(-.010, .122, -.026)], [(0, .220, .216), (.15, .230, .224), (.8, .224, .216), (1, .206, .198)], lambda c: (c.fond(SW2), c.cotes(0, 1, 26, 3.4, pente=3)), 'tete', n=30, anneaux=6, net=.6))
    def pb(c): c.fond(SW); c.degrade(.0, .4, '#4c4a4b', .7, 0.); [c.trait([(a, .1), (a + 8, .5), (a - 4, .9)], 4.6, plein=(.2, 1, .1)) for a in (-120, -40, 30, 110)]
    P = [Hc + V3(-.012, .108, -.030), Hc + V3(.000, .168, -.036), Hc + V3(.080, .200, -.056), Hc + V3(.190, .130, -.076), Hc + V3(.248, .000, -.076), Hc + V3(.244, -.100, -.066)]; M.append(tuyau('bonnet', P, [(0, .206, .200), (.14, .212, .204), (.32, .190, .184), (.56, .138, .150), (.78, .092, .110), (.93, .062, .080), (1, .020, .030)], pb, chaine('bonnet', P[2:], 2, raide=70, max=.35), n=24, anneaux=20, lisse_chemin=1, devant=(0, 0, 1)))
    # chemise blanche à deux pans pointus, cravate, sweat ouvert
    att = ['torse', 'colonne', 'bassin']
    M.append(robe('chemise', [(sy - .002, .070, .062), (sy - .03, .120, .086), (sy - .12, .134, .098), (hy + .12, .128, .098), (hy + .02, .134, .102)], lambda c: (c.fond(BL), c.ligne([(0, 0), (0, 1)], 3.4), c.trait([(40, .3), (30, .55), (36, .8)], 3.4), c.trait([(-40, .3), (-30, .55), (-36, .8)], 3.4)), att, n=26, anneaux=12))
    for g in (1, -1): M.append(extrude('pan', [(-.062, .060), (.062, .060), (.060, -.010), (.010, -.118), (-.056, -.020)] if g > 0 else [(-.062, .060), (.062, .060), (.056, -.020), (-.010, -.118), (-.060, -.010)], .012, .004, (V3(.062 * g, hy + .012, .100), nz(V3(1, 0, -.34 * g)), V3(0, 1, .02)), BL, ['bassin', 'cuisse_G' if g > 0 else 'cuisse_D'], dur=.02))
    for g in (1, -1): M.append(extrude('col', [(0, .022), (.060 * g, .030), (.066 * g, -.012), (.030 * g, -.060)][::g], .012, .004, (V3(.004 * g, sy - .004, .076), nz(V3(1, 0, -.35 * g)), nz(V3(0, 1, .25))), BL, 'torse'))
    M.append(extrude('noeud', [(-.020, .018), (.020, .018), (.013, -.022), (-.013, -.022)], .024, .006, (V3(0, sy - .022, .092), (1, 0, 0), (0, 1, .15)), NO, 'torse')); M.append(lame('cravate', [V3(0, sy - .040, .100), V3(0, sy - .14, .112), V3(0, hy + .14, .112), V3(0, hy + .020, .114)], [.012, .020, .028, 0], .22, (0, 0, 1), lambda c: (c.fond(NO), c.trait([(80, .2), (88, .8)], 3, '#4a464e')), att, n=9, feuille='cravate'))
    def psw(c):
        c.fond(SW); c.degrade(.5, 1., SW2, 0., .6); [c.trait([(a, .2), (a + 6, .5), (a - 8, .7)], 4.4) for a in (92, 268)]; [c.trait([(a, .62), (a + 14, .72), (a + 34, .70)], 4) for a in (70, 140, 200, 280)]
    M.append(ouvert('sweat', [(sy + .016, .096, .084, 0, 44), (sy - .03, .144, .102, 0, 36), (sy - .12, .156, .114, 0, 30), (hy + .14, .152, .116, 0, 30), (hy + .040, .164, .124, 0, 34), (hy - .020, .164, .124, 0, 38)], .016, psw, att, n=30, anneaux=13, net=.7))
    M.append(boule('capuche', (0, sy - .010, -.098), (.128, .078, .062), lambda c: (c.fond(SW), c.trait([(150, .4), (180, .56)], 4.4), c.trait([(-150, .4), (-180, .56)], 4.4), c.degrade(.5, 1., SW2, 0., .7)), 'torse', n=20, m=12))
    for g in (1, -1): q = [V3(.030 * g, sy + .014, -.070), V3(.098 * g, sy + .022, -.020), V3(.104 * g, sy + .004, .050), V3(.074 * g, sy - .040, .102)]; M.append(tuyau('bord_capuche', q, [(0, .020, .030), (.5, .026, .034), (1, .010, .014)], SW, 'torse', n=9, anneaux=9, lisse_chemin=1)); M.append(tuyau('cordon', [V3(.078 * g, sy - .040, .116), V3(.082 * g, sy - .12, .126), V3(.080 * g, hy + .16, .126)], [(0, .005, .005), (.9, .005, .005), (.92, .007, .007), (1, .006, .006)], '#b9b5b8', 'torse', n=6, anneaux=8, plume=.6))
    def pm(c): c.fond(SW); c.degrade(.6, 1., SW2, 0., .5); plis_bras(c, 4.4)
    b, w = s.P['avant_G'], s.P['main_G']; d = s.d; M += manches(s, [(0, .046, .050), (.16, .062, .064), (.52, .064, .064), (.70, .062, .064), (.82, .070, .070), (.95, .072, .072), (1, .050, .050)], pm, n=16, anneaux=14, fin=-np.linalg.norm(w - b) * .56)
    for i, u in enumerate((.30, .42)): m = tuyau(f'revers{i}_G', [b + (w - b) * (u - .08), b + (w - b) * (u + .06)], [(0, .060, .060), (.3, .076, .076), (.8, .074, .074), (1, .056, .056)], lambda c: (c.fond(SW), c.trait([(-60, .4), (0, .55), (60, .4)], 4)), 'avant_G', n=14, anneaux=7, net=1); M += [m, miroite(m)]
    m = tuyau('bande_G', [b + (w - b) * .44, w + d * .012], [(0, .048, .048), (.4, .050, .050), (.8, .045, .047), (1, .042, .046)], lambda c: (c.fond(BA), [c.trait([(-180, t), (-60, t + .05), (60, t - .02), (180, t + .03)], 3.8, '#3a363c') for t in (.08, .24, .38, .54, .70, .86)]), 'avant_G', n=12, anneaux=6); M += [m, miroite(m)]; M += mains_dessin(s, BA, GR, larg=1.12, gros=1.15)
    # pantalon noir évasé
    def pp(c): c.fond(NO); [c.trait(q, 4.6, '#8d8896', (.1, 1, .1)) for q in ([(30, .52), (46, .64), (42, .76)], [(-20, .62), (0, .76), (20, .84)], [(-60, .10), (-10, .16), (40, .12)], [(150, .5), (170, .6)])]
    M += jambes(s, [(0, .086, .100), (.25, .092, .098), (.48, .084, .090), (.62, .090, .098), (.86, .116, .124), (.97, .122, .130), (1, .104, .112)], pp, bas=.045, n=20, anneaux=16); M.append(tuyau('hanches', [(0, hy + .040, 0), (0, hy - .060, 0)], [(0, .126, .096), (.5, .134, .102), (1, .05, .045)], NO, 'bassin', n=22, anneaux=6))
    for m in allege(chaussure(s, semelle='#f4f2f3', dessus='#efecee', langue='#e2dee2', lacet='#fbfafb', oeillets=None, L=.300, l=.072, h=.034, tige=.05)): M += [m, reflet(m)]
    q = s.P['pied_G']; m = tuyau('crochet_G', [V3(q[0] + .078, .070, .130), V3(q[0] + .084, .050, .080), V3(q[0] + .080, .060, .030)], [(0, .003, .003), (.6, .012, .005), (1, .003, .003)], ENCRE, 'pied_G', n=6, anneaux=8, lisse_chemin=1, plume=.4); M += [m, miroite(m)]
    # visage : relevé sur le dessin, pupilles recentrées
    U = vers_visage(s, T, releve(378, 176, .00142, Hc)); PU = '#0f0d12'; r = lambda x0, x1, y0, y1: [(x0 + 3, y0), (x1 - 3, y0), (x1, y0 + 8), (x1, y1 - 9), (x1 - 6, y1), (x0 + 6, y1), (x0, y1 - 9), (x0, y0 + 8)]
    oG = oeil_trace(U, [(390, 203), (410, 201), (440, 200), (470, 201), (492, 203)], [(390, 226), (402, 240), (424, 247), (450, 240), (474, 220), (492, 203)], .060, .022, (437, 220), [dict(p=r(419, 455, 190, 243), col=PU)], sur=[dict(p=[(402, 254), (428, 260), (452, 253)], l=.014)], ph=(.9, 1.1, 1.2, 1.3, .8), pb=(.4, .7, 1, .8, .5), pend=1)
    oD = oeil_trace(U, [(262, 203), (284, 201), (314, 200), (344, 201), (364, 203)], [(262, 203), (280, 222), (304, 241), (330, 247), (352, 240), (364, 226)], .060, .022, (317, 220), [dict(p=r(299, 335, 190, 243), col=PU)], sur=[dict(p=[(302, 253), (326, 260), (350, 254)], l=.014)], ph=(.8, 1.3, 1.2, 1.1, .9), pb=(.5, .8, 1, .7, .4), pend=1)
    return s, M, dict(nom='Shawn', visage=dict(trait='#0f0d12', peau=GR, oeil=dict(x=.2, y=.62, l=.19, h=.16, blanc='#f4f2f4', trace=oG), oeilD=dict(trace=oD), base=dict(c=0, w=1.), bouche=dict(x=0, y=.885, l=.07, t=.012)), chaines=chs, souples=sou, encre=ENCRE, taille=1.66)
# ───────────── Hyuto ─────────────
def hyuto():
    s = rig(H=2.34, tete=.340, epaule=.150, hanche=.095, jambe=.535, bras=.390, avant=.370, main=.135, pied=.30, cou=.07); hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .168, .004); R = V3(.172, .172, .166); M, chs, sou, tp, chaine, meche = atelier(s, Hc, R)
    PE, CH, CH2, PU_, PU2, PA, PA2, SO, EN = '#77708f', '#352b4a', '#463b5f', '#54476b', '#453a5a', '#3c3252', '#312845', '#2a2239', '#1c1529'
    T = tete_ronde(Hc, R, PE, .0, .02, pointu=.16, bas=1.03); M.append(T); M.append(tuyau('cou', [(0, ny + .05, -.004), (0, sy - .06, -.012)], [(0, .056, .054), (1, .064, .058)], PE, ['tete', 'cou', 'torse'], n=12, anneaux=5, plume=.5))
    ph = traits(CH, CH2, EN, 5.2); me = meche(ph); M.append(calotte(Hc, R, CH, k=1.12, front=.24)); r = np.random.RandomState(4)
    # grosse masse de boucles : chaque mèche ondule et se retourne au bout
    def boucle(nom, az, el, L, w, tour_, ex=.05, k=1, on=.030):
        a = math.radians(az); o = V3(math.sin(a), 0, math.cos(a)); t = V3(math.cos(a), 0, -math.sin(a)) * tour_; p = tp(az, el, 1.08); P = [p]
        for i, u in enumerate((.22, .46, .70, .88, 1.)): P.append(p + o * (ex * math.sin(u * 1.9) + .045) + t * (on * math.sin(u * 7.) + .050 * max(0, u - .7) / .3) - V3(0, L * u - .055 * max(0, u - .82) / .18, 0))
        me(nom, P, [w * .7, w, w * .98, w * .74, w * .4, 0], .52, k, 15, raide=110)
    for i, (az, el, L, w, t) in enumerate(((-88, 34, .300, .062, -1), (88, 34, .300, .062, 1), (-112, 26, .350, .068, -1), (112, 26, .350, .068, 1), (-136, 28, .380, .070, -1), (136, 28, .380, .070, 1), (-160, 30, .400, .070, -1), (160, 30, .400, .070, 1), (180, 30, .410, .070, 1), (-72, 18, .230, .054, -1), (72, 18, .230, .054, 1), (-100, 8, .270, .058, -1), (100, 8, .270, .058, 1), (-126, 4, .300, .060, 1), (126, 4, .300, .060, -1), (-150, 4, .310, .060, 1), (150, 4, .310, .060, -1), (180, 4, .320, .060, -1))): boucle(f'bo{i}', az, el, L, w, t)
    for i, (az, el, w) in enumerate(((-30, 74, .070), (40, 72, .072), (110, 70, .070), (-110, 70, .070), (180, 70, .074), (-70, 56, .066), (74, 56, .066), (-145, 54, .068), (145, 54, .068))): a = az + (30 if i % 2 else -30); me(f'ha{i}', [tp(az, el, 1.10), tp((az + a) / 2, el - 10, 1.30), tp(a, el - 28, 1.33), tp(a + 6, el - 48, 1.20)], [w * .8, w, w * .8, 0], .55, 0, 11)
    # frange : à sa droite elle descend jusqu'à la pommette et cache l'œil
    for i, (a0, a1, a2, e2, w) in enumerate(((-58, -58, -54, -40, .058), (-40, -42, -40, -44, .058), (-22, -28, -29, -42, .054), (-4, -14, -18, -34, .048), (14, 12, 6, -4, .036), (32, 36, 40, 10, .044), (52, 58, 62, -4, .050))): me(f'fr{i}', [tp(a0, 62, 1.08), tp(a1, 36, 1.27), tp((a1 + a2) / 2, 10, 1.25), tp(a2, e2, 1.15)], [w * .9, w, w * .74, 0], .36)
    e = lambda x, y, z=.02: Hc + V3(x, y, z); P = [e(-.060, .170), e(-.102, .235), e(-.098, .305), e(-.050, .350), e(-.010, .352)]; M.append(lame('epi', P, [.016, .026, .022, .012, 0], .5, (0, .1, 1), ph, chaine('epi', P[1:], 2, raide=120), n=13))
    # pull à col roulé, trop serré, tout en longueur
    att = ['torse', 'colonne', 'bassin']
    def pp_(c):
        c.fond(PU_); c.degrade(.55, 1., PU2, 0., .7); [c.trait(q, 5.4, EN, (.1, 1, .1)) for q in ([(-20, .16), (-34, .34), (-44, .52)], [(24, .18), (20, .32), (10, .46)], [(44, .22), (40, .42)], [(-60, .78), (-10, .84), (50, .80)], [(-86, .14), (-78, .34)], [(86, .14), (78, .34)], [(140, .3), (170, .42)], [(-150, .6), (-176, .66)])]
    M.append(robe('pull', [(sy + .012, .082, .072), (sy - .03, .158, .102), (sy - .14, .172, .118), (sy - .34, .154, .112), (hy + .12, .158, .114), (hy + .010, .186, .126), (hy - .040, .192, .130), (hy - .052, .180, .122)], pp_, att, n=28, anneaux=18))
    M.append(tuyau('bas_pull', [(0, hy - .020, 0), (0, hy - .085, 0)], [(0, .190, .128), (.15, .198, .136), (.85, .197, .135), (1, .184, .122)], lambda c: (c.fond(PU2), c.cotes(0, 1, 40, 3.4)), 'bassin', n=28, anneaux=5, net=1))
    for i, (y, r_, e_, h) in enumerate(((sy + .050, .088, .024, .058), (sy + .016, .108, .026, .044))): P = [(math.sin(a) * r_ * 1.04, y - .020 * max(0, math.cos(a)) ** 3, math.cos(a) * r_ - .010) for a in np.radians(np.linspace(10, 370, 22))]; M.append(tuyau(f'colr{i}', P, [(0, e_, h), (1, e_, h)], lambda c: (c.fond(PU_), [c.trait([(q, t), (q + 40, t + .02)], 4, EN) for t in np.arange(.05, 1, .11) for q in (-20,)]), ['cou', 'torse'], n=12, anneaux=22, devant=(0, 1, 0), lisse_chemin=1, bouts=(False, False)))
    def pm(c): c.fond(PU_); c.degrade(.6, 1., PU2, 0., .6); [c.trait(q, 5, EN, (.1, 1, .1)) for q in ([(-50, .47), (0, .43), (50, .48)], [(-30, .54), (30, .56)], [(120, .5), (180, .46)], [(-40, .82), (20, .86)], [(60, .12), (80, .26)])]
    M += manches(s, [(0, .050, .054), (.10, .064, .066), (.40, .056, .058), (.50, .054, .058), (.56, .062, .060), (.80, .054, .054), (.95, .050, .050), (1, .044, .044)], pm, n=16, anneaux=18); M += mains_dessin(s, SO, SO, larg=.95, gros=.80, long=1.35, pointe=.55, courbe=.30)
    def pj(c): c.fond(PA); c.degrade(.6, 1., PA2, 0., .7); c.ligne([(0, 0), (0, 1)], 4.4, EN); c.ligne([(180, 0), (180, 1)], 4.4, EN); [c.trait(q, 4.8, EN, (.1, 1, .1)) for q in ([(-60, .06), (-10, .11), (40, .08)], [(-40, .50), (20, .53)], [(-40, .95), (0, .90), (40, .94)])]
    M += jambes(s, [(0, .092, .104), (.25, .092, .098), (.5, .080, .086), (.75, .084, .090), (.95, .096, .104), (1, .084, .092)], pj, bas=.12, n=18, anneaux=16); M.append(tuyau('hanches', [(0, hy + .020, 0), (0, hy - .080, 0)], [(0, .140, .104), (.5, .146, .108), (1, .05, .045)], PA, 'bassin', n=22, anneaux=6))
    for m in allege(chaussure(s, semelle=EN, dessus=SO, langue=SO, lacet=SO, oeillets=None, L=.390, l=.084, h=.034, tige=.13)):
        if m.nom != 'lacet': M += [m, reflet(m)]
    # queue : longue courbe, pointe de flèche
    P = [V3(0, hy + .02, -.10), V3(-.05, hy - .08, -.30), V3(-.16, hy - .34, -.50), V3(-.24, hy - .66, -.56), V3(-.22, hy - .92, -.50), V3(-.10, hy - 1.06, -.42), V3(.06, hy - 1.08, -.38)]; aq = chaine('queue', P, 6, 'bassin', raide=26, amorti=4.5, max=.8, poids=.4); M.append(tuyau('queue', P, [(0, .030, .030), (.15, .034, .034), (.7, .034, .034), (1, .024, .024)], lambda c: (c.fond(SO), c.degrade(.0, .3, PA, .5, 0.)), aq, n=11, anneaux=26, lisse_chemin=1))
    q = P[-1]; D_ = nz(P[-1] - P[-2]); M.append(extrude('fleche', [(-.01, .030), (-.045, .125), (.050, .060), (.215, .004), (.050, -.060), (-.045, -.125), (-.01, -.030)], .030, .010, (q, D_, (0, 1, 0)), SO, aq, plume=1.2))
    # visage : un sourire blanc trop large, un œil blanc en fente (l'autre est sous la frange)
    y0 = .60; oe = dict(x=.185, y=y0, l=.200, h=.060, iris='#fbfaff', pupille='#fbfaff', blanc='#fbfaff', forme='fente', rx=.0, ry=1., repos=1., queue=.06, inc=-.06, vers=0, cerne=0, t=.020, pli=0, ombre=0)
    return s, M, dict(nom='Hyuto', visage=dict(trait=EN, peau=PE, oeil=oe, base=dict(c=1., w=1.), force=dict(c=1., o=.30, w=1.), bouche=dict(y=.835, l=.235, t=.012, fond='#fbfaff', langue='#fbfaff', monte=.0)), chaines=chs, souples=sou, encre=EN, taille=2.34)
# ───────────── Raven ─────────────
def raven():
    s = rig(H=1.74, tete=.330, epaule=.126, hanche=.084, jambe=.512, bras=.252, avant=.236, main=.092, pied=.24, cou=.035); hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .160, -.002); R = V3(.182, .168, .172); M, chs, sou, tp, chaine, meche = atelier(s, Hc, R)
    PE, OM, NO, BL, CM, CM2, GI, BR, PA, PA2, CU, BRA = '#474549', '#2a282c', '#19171b', '#eeecee', '#9fabac', '#7c888b', '#3a383b', '#3a2b28', '#69676a', '#4e4a4c', '#c98a58', '#97959a'
    T = tete_ronde(Hc, R, PE, .02, .03, pointu=.12, bas=1.02); M.append(T); M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .048, .046), (1, .054, .05)], PE, ['tete', 'cou', 'torse'], n=10, anneaux=4, plume=.5))
    ph = traits(NO, '#2a272e', '#4c4753', 4.2); pbl = traits(BL, '#c9c5cd', '#2a2730', 3.4); me = meche(ph); M.append(calotte(Hc, R, NO, k=1.10))
    for i, (a0, a1, a2, e2, w) in enumerate(((-50, -56, -60, -10, .052), (-30, -36, -44, 0, .048), (-12, -18, -28, -8, .044), (8, 4, -2, -2, .040), (26, 26, 24, 2, .044), (44, 50, 52, -4, .050))): me(f'fr{i}', [tp(a0, 60, 1.07), tp(a1, 34, 1.20), tp((a1 + a2) / 2, 14, 1.20), tp(a2, e2, 1.13)], [w * .9, w, w * .7, 0], .34)
    for i, (a0, a1, a2, e2, w) in enumerate(((-22, -28, -37, -16, .020), (-4, -8, -14, -14, .022), (17, 17, 12, -4, .015))): me(f'bl{i}', [tp(a0, 54, 1.15), tp(a1, 34, 1.25), tp((a1 + a2) / 2, 12, 1.24), tp(a2, e2, 1.15)], [w * .8, w, w * .8, 0], .32, peint=pbl)
    for g, S in ((1, 'G'), (-1, 'D')):
        me('te' + S, [tp(74 * g, 30, 1.06), tp(78 * g, -4, 1.18), Hc + V3(.186 * g, -.130, .060), Hc + V3(.150 * g, -.196, .082)], [.05, .062, .046, 0], .36, 2)
        me('co' + S, [tp(100 * g, 20, 1.06), tp(102 * g, -12, 1.20), Hc + V3(.196 * g, -.150, -.020), Hc + V3(.180 * g, -.226, .000)], [.056, .070, .052, 0], .38, 2)
        me('ar' + S, [tp(130 * g, 14, 1.06), tp(130 * g, -18, 1.20), Hc + V3(.150 * g, -.165, -.120), Hc + V3(.150 * g, -.240, -.120)], [.060, .076, .056, 0], .40, 2)
        me('pi' + S, [tp(112 * g, 4, 1.10), Hc + V3(.255 * g, .004, -.080), Hc + V3(.322 * g, .030, -.100)], [.036, .034, 0], .4)
        me('bi' + S, [tp(92 * g, -22, 1.02), Hc + V3(.206 * g, -.172, .010), Hc + V3(.272 * g, -.192, .020)], [.030, .032, 0], .4, peint=pbl)
    me('do', [tp(180, 14, 1.06), tp(180, -18, 1.20), Hc + V3(0, -.170, -.180), Hc + V3(0, -.246, -.176)], [.066, .082, .060, 0], .40, 2, fin_=(0, 0, -1)); me('epi', [Hc + V3(.02, .172, -.03), Hc + V3(.050, .218, -.03), Hc + V3(.034, .262, -.03)], [.020, .024, 0], .5)
    att = ['torse', 'colonne', 'bassin']; M.append(robe('chemise', [(sy + .004, .074, .066), (sy - .03, .130, .092), (sy - .12, .140, .104), (hy + .10, .128, .100)], lambda c: (c.fond(CM), c.trait([(20, .1), (30, .6)], 4)), att, n=24, anneaux=8))
    def pg(c):
        c.fond(GI); [c.forme([(g * 60, -.1), (g * 95, -.1), (g * 95, 1.1), (g * 74, 1.1)], BR, trait=0) for g in (1, -1)]; c.ligne([(0, 0), (0, 1)], 4.4); [c.trait([(g * 40, .2), (g * 32, .5)], 4) for g in (1, -1)]; c.trait([(150, .3), (178, .4)], 4)
    G = robe('gilet', [(sy - .030, .134, .100), (sy - .12, .150, .114), (hy + .14, .142, .112), (hy + .02, .150, .118), (hy - .10, .166, .132), (hy - .115, .158, .124)], pg, buste(s, hy - .12), n=34, anneaux=15, net=.6, bouts=(False, False)); x, z = G.v[:, 0], G.v[:, 2]; o = np.clip((G.v[:, 1] - sy + .20) / .17, 0, 1); d_ = np.clip(1 - np.abs(x) / .10, 0, 1) * (z > 0) * o; G.v[:, 0] += np.sign(x + 1e-9) * d_ * .085; G.v[:, 2] += .008 * (z > .05); q_ = np.clip((hy - .02 - G.v[:, 1]) / .1, 0, 1) * (z > 0) * np.exp(-(np.abs(x) / .05) ** 2); G.v[:, 1] += q_ * .050; G.n = norm_l(G.v, G.f); M.append(G)
    for i in range(3): M.append(boule('bouton', (0, sy - .215 - i * .062, .128), (.011, .011, .008), '#a9a6ac', 'colonne', n=8, m=6, brille=.8, plume=.7))
    # jabot : grand col froissé à pans pointus
    for g in (1, -1):
        for i, (x0, y0, x1, y1, w) in enumerate(((.022, .020, .100, -.040, .040), (.016, -.010, .066, -.120, .040), (.006, -.030, .026, -.180, .036))): M.append(lame('jabot', [V3(x0 * g, sy + y0, .080), V3((x0 + x1) / 2 * g, sy + (y0 + y1) / 2, .126), V3(x1 * g, sy + y1, .122)], [.020, w, 0], .34, (g * .3, .1, 1), lambda c: (c.fond(CM), c.degrade(.5, 1., CM2, 0., .6), c.trait([(80, .2), (90, .8)], 4)), 'torse', n=8, feuille='jabot'))
        q = [V3(.020 * g, sy + .030, -.076), V3(.082 * g, sy + .034, -.030), V3(.088 * g, sy + .022, .036), V3(.034 * g, sy + .004, .094)]; M.append(tuyau('col', q, [(0, .018, .034), (.5, .022, .038), (1, .014, .022)], lambda c: (c.fond(CM), c.trait([(0, .2), (20, .5)], 4)), ['cou', 'torse'], n=9, anneaux=9, lisse_chemin=1))
    def pm(c): c.fond(CM); c.degrade(.55, 1., CM2, 0., .6); plis_bras(c, 4.2)
    b, w = s.P['avant_G'], s.P['main_G']; d = s.d; M += manches(s, [(0, .050, .054), (.12, .072, .074), (.34, .078, .080), (.66, .080, .084), (.90, .086, .088), (.96, .064, .064), (1, .048, .048)], pm, n=16, anneaux=15, fin=-np.linalg.norm(w - b) * .66)
    m = tuyau('brassard_G', [s.P['bras_G'] + d * .075, s.P['bras_G'] + d * .110], [(0, .076, .078), (.5, .082, .084), (1, .078, .080)], NO, 'bras_G', n=16, anneaux=4); M.append(m)
    dd = d * V3(-1, 1, 1); bD, wD = s.P['avant_D'], s.P['main_D']; M.append(tuyau('avant_nu', [bD + (wD - bD) * .30, wD + dd * .01], [(0, .044, .044), (.4, .046, .046), (1, .038, .040)], lambda c: (c.fond(BRA), [c.ligne([(a, t), (a + 40, t), (a + 40, t + .16), (a + 8, t + .16), (a + 8, t + .06), (a + 28, t + .06)], 3.4, '#5d5a62') for a, t in ((-60, .2), (20, .55), (110, .3), (-150, .6))]), 'avant_D', n=12, anneaux=7)); M.append(tuyau('gant_long', [b + (w - b) * .26, w + d * .012], [(0, .050, .050), (.5, .048, .048), (1, .044, .046)], NO, 'avant_G', n=12, anneaux=6))
    mg = mains_dessin(s, NO, NO, larg=1.05, gros=1.1); md = mains_dessin(s, BRA, NO, larg=1.05, gros=1.1); M += mg[:len(mg) // 2] + md[len(md) // 2:]
    # ceintures croisées à boucle de cuivre
    for i, (y, pe, rx, rz, bx) in enumerate(((hy + .110, .0, .148, .118, .060), (hy + .045, -.040, .158, .126, -.052))):
        P = [(math.sin(a) * rx, y + pe * math.sin(a), math.cos(a) * rz) for a in np.linspace(0, 2 * np.pi, 27)]; M.append(tuyau(f'ceinture{i}', P, [(0, .008, .019), (1, .008, .019)], lambda c: (c.fond(NO), [c.ligne([(-180, t), (180, t)], 2.6, '#4a464e') for t in np.arange(.04, 1, .08)]), 'bassin' if i else ['colonne', 'bassin'], n=8, anneaux=27, devant=(0, 1, 0), sq=3., net=1, bouts=(False, False)))
        a = math.asin(bx / rx); c0 = V3(bx, y + pe * math.sin(a), math.cos(a) * rz + .012); X = nz(V3(math.cos(a), pe * 3 * math.cos(a), -math.sin(a) * .8)); Y = V3(0, 1, 0); Q = [c0 + X * u + Y * v for u, v in ((-.026, -.026), (.026, -.026), (.026, .026), (-.026, .026), (-.026, -.026))]; M.append(tuyau('boucle', Q, [(0, .006, .006), (1, .006, .006)], CU, 'bassin', n=6, anneaux=17, brille=.9, plume=.7))
    def pp(c): c.fond(PA); c.degrade(.6, 1., PA2, 0., .7); [c.forme([(g * 95, .3), (g * 140, .3), (g * 140, 1.1), (g * 95, 1.1)], '#4a4142', trait=0) for g in (1,)]; plis_jambe(c, 4.4)
    M += jambes(s, [(0, .088, .102), (.25, .098, .106), (.50, .096, .104), (.68, .102, .112), (.88, .122, .130), (.97, .126, .134), (1, .106, .114)], pp, bas=.050, n=20, anneaux=16); M.append(tuyau('hanches', [(0, hy + .040, 0), (0, hy - .060, 0)], [(0, .128, .098), (.5, .138, .104), (1, .05, .045)], PA, 'bassin', n=22, anneaux=6))
    k, h = s.P['jambe_D'], s.P['cuisse_D']; c0 = h + (k - h) * .62; P = [c0 + V3(math.sin(a) * .106 + .0, .012 * math.sin(a), math.cos(a) * .112) for a in np.linspace(0, 2 * np.pi, 21)]; M.append(tuyau('laniere', P, [(0, .007, .014), (1, .007, .014)], NO, 'cuisse_D', n=7, anneaux=21, devant=(0, 1, 0), sq=3., net=1)); M.append(extrude('etui', [(-.022, .040), (.022, .040), (.024, -.040), (-.024, -.040)], .030, .008, (c0 + V3(-.112, 0, .010), (0, 0, 1), (0, 1, 0)), NO, 'cuisse_D'))
    for m in allege(chaussure(s, semelle=NO, dessus=NO, langue=NO, lacet=NO, oeillets=None, L=.300, l=.078, h=.040, tige=.05)):
        if m.nom != 'lacet': M += [m, reflet(m)]
    # sa pipe, rangée à la ceinture
    q = V3(.146, hy + .060, .060); M.append(tuyau('pipe', [q + V3(0, .130, -.012), q, q + V3(.012, -.070, .016)], [(0, .006, .006), (.9, .008, .008), (1, .010, .010)], '#6a4a34', 'bassin', n=7, anneaux=9, lisse_chemin=1)); M.append(tuyau('fourneau', [q + V3(.012, -.085, .012), q + V3(.036, -.040, .040)], [(0, .012, .012), (.3, .026, .026), (1, .022, .022)], lambda c: (c.fond('#6a4a34'), c.ligne([(-180, .85), (180, .85)], 4)), 'bassin', n=10, anneaux=6))
    oe = dict(x=.190, y=.585, l=.170, h=.135, iris='#7fd3e8', pupille='#141118', blanc='#f1f0f3', forme='ovale', rx=.17, ry=.72, repos=.62, queue=.06, inc=.04, vers=0, cerne=0, t=.022, pli=0, ombre=0)
    return s, M, dict(nom='Raven', visage=dict(trait='#0d0b10', peau=PE, oeil=oe, base=dict(c=0, w=1.), bouche=dict(y=.86, l=.07, t=.012), marques=[dict(f='poly', p=[[.13, .36], [.87, .36], [.84, .66], [.62, .70], [.50, .66], [.38, .70], [.16, .66]], col=OM)]), chaines=chs, souples=sou, encre=ENCRE, taille=1.74)
if __name__ == '__main__':
    n = sys.argv[1]; s, M, x = dict(shawn=shawn, hyuto=hyuto, raven=raven)[n](); d = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ICI, '..', '..', 'res', 'perso', n + '.glb'); assemble_perso(s, M, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, d, 2048, x.get('encre', ENCRE))
