"""Le chien d'Aiden : petit bâtard tout rond, oreilles tombantes, langue pendante, queue en crosse, foulard rouge à bande blanche. Modelé debout sur le squelette commun, à n'utiliser qu'avec l'allure « quadru »."""
from ski import *
ENCRE = '#2a1c26'; CREME, CREME2, CREME3, BRUN, BRUN2, NOIR, ROUGE, ROUGE2, BLANC, BLEU, ROSE, ROSE2 = '#f6ead8', '#ddc8b4', '#fffaf0', '#9a6242', '#6b3f33', '#221823', '#c23a45', '#8c2438', '#f7f1ea', '#5b86cf', '#ec7f8e', '#b94f68'
def fabrique():
    s = rig(H=.713, tete=.22, epaule=.052, hanche=.046, jambe=.365, bras=.094, avant=.082, main=.030, pied=.085, cou=.06); cheville(s, .036); M = []; hy, sy, ny = s.hy, s.sy, s.ny; Hc = s.P['tete'] + V3(0, .088, .022); R = V3(.122, .104, .108); tp = sur(Hc, R); chs = []; sou = {}
    def chaine(nom, P, k, pere='tete', **o): a = chaine_os(s, nom, coupe_os(P, k), pere); chs.append(a); sou[a[0]] = dict(raide=60, amorti=5, max=.9, poids=.8) | o; return ('chaine', [pere, *a])
    # ── tête ronde, tache sur l'œil ──
    def pt(c): c.fond(CREME); c.forme([(12, -.1), (10, .22), (16, .44), (40, .62), (66, .60), (90, .40), (120, -.1)], BRUN); c.ligne([(12, -.02), (10, .22), (16, .44), (40, .62), (66, .60), (90, .40)], 2.6)
    M.append(boule_tete(s, Hc, R, pt, joue=.10, n=24, m=16, plume=.7))
    m0 = Hc + V3(0, -.034, .100)
    def pmu(c): c.fond(CREME3); c.trait([(0, .42), (0, .60), (-10, .67), (-26, .68), (-40, .60)], 2.8, ENCRE, (.7, 1, 1, 1, .2)); c.trait([(0, .60), (10, .67), (26, .68), (40, .60)], 2.8, ENCRE, (1, 1, 1, .2)); [c.forme([(g * a + 2.2 * math.cos(q), t + .018 * math.sin(q)) for q in np.linspace(0, 6.28, 7)], BRUN2) for g in (1, -1) for a, t in ((34, .46), (46, .52), (32, .56))]
    M.append(boule('museau', m0, (.056, .043, .050), pmu, 'tete', n=16, m=11, plume=.7)); M.append(boule('truffe', m0 + V3(0, .026, .044), (.021, .015, .014), NOIR, 'tete', n=10, m=7, plume=.6, brille=.9))
    # langue pendante
    P = [m0 + V3(.010, -.020, .034), m0 + V3(.012, -.030, .053), m0 + V3(.015, -.060, .058), m0 + V3(.018, -.092, .048)]
    M.append(lame('langue', P, [.014, .019, .021, .012], .34, (0, .1, 1), lambda c: (c.fond(ROSE), c.degrade(.0, .4, ROSE2, .9, 0.), c.trait([(90, .15), (90, .72)], 2.4, ROSE2)), chaine('langue', P[1:], 2, raide=70, poids=1.), n=8, c=6, plume=.6, pointe=False))
    # oreilles tombantes
    def po(c): c.fond(BRUN); c.degrade(.45, 1., BRUN2, 0., 1.); c.trait([(60, .22), (78, .55), (86, .86)], 2.6); c.trait([(122, .30), (106, .6), (96, .86)], 2.4)
    for g, S in ((1, 'G'), (-1, 'D')): P = [tp(62 * g, 62, .96), tp(78 * g, 48, 1.26), tp(88 * g, 10, 1.34), tp(84 * g, -28, 1.36), tp(80 * g, -52, 1.42)]; M.append(lame('oreille', P, [.026, .046, .052, .040, .0], .34, ('c', Hc), po, chaine('oreille' + S, P[1:], 2), n=11, feuille='oreille', plume=.7))
    # houppe et joues ébouriffées
    def pf(c): c.fond(CREME); c.degrade(.0, .4, CREME2, .8, 0.); c.trait([(70, .12), (84, .5), (90, .85)], 2.4); c.trait([(116, .2), (100, .55), (93, .85)], 2.)
    for a0, e, dx, w, L in ((-6, 74, .004, .026, 1.), (-40, 66, -.034, .022, .80), (30, 68, .030, .022, .84), (170, 80, .010, .024, .8)): p = tp(a0, e, .93); M.append(lame('houppe', [p, p + V3(dx * .4, .036 * L, .016), p + V3(dx * 1.1, .062 * L, .044)], [w * .8, w, 0], .55, (0, .3, 1), pf, 'tete', n=6, c=6, feuille='poil', plume=.6))
    for g in (1, -1):
        for a, e, L in ((66, -14, 1.), (76, -34, .9), (58, -46, .8)): M.append(lame('joue', [tp(a * g, e, .92), tp((a + 6) * g, e - 8, 1.12), tp((a + 14) * g, e - 22, 1. + .34 * L)], [.018, .024, 0], .5, ('c', Hc), pf, 'tete', n=6, c=6, feuille='poil', plume=.6))
    # ── corps : tonneau crème, selle brune ──
    def pc(c):
        c.fond(CREME); c.degrade(.0, 1., CREME2, 0., .35); [(c.forme([(g * 181, .20), (g * 150, .17), (g * 116, .30), (g * 104, .50), (g * 122, .74), (g * 150, .86), (g * 181, .90)], BRUN), c.ligne([(g * 181, .20), (g * 150, .17), (g * 116, .30), (g * 104, .50), (g * 122, .74), (g * 150, .86), (g * 181, .90)], 2.6)) for g in (1, -1)]
        for a, t in ((60, .42), (70, .58), (-62, .5), (-74, .66), (20, .5), (-18, .62)): c.trait([(a - 9, t - .03), (a, t + .02), (a + 5, t - .05)], 2.4)
    M.append(tuyau('corps', [(0, sy + .022, -.004), (0, sy - .06, .0), (0, hy + .06, .0), (0, hy - .055, -.004)], [(0, .040, .042), (.18, .064, .068), (.42, .074, .080), (.70, .066, .068), (.90, .060, .060), (1, .030, .030)], pc, ['torse', 'colonne', 'bassin'], n=18, anneaux=13, plume=.8))
    M.append(tuyau('cou', [Hc + V3(0, -.03, -.03), (0, sy - .012, -.004)], [(0, .062, .058), (.5, .054, .054), (1, .056, .058)], pf and CREME, ['tete', 'cou', 'torse'], n=14, anneaux=7, plume=.7))
    for i, (x, y, z, L) in enumerate(((0, -.012, .056, 1.), (.030, -.004, .048, .85), (-.030, -.004, .048, .85), (.014, -.046, .068, .8), (-.016, -.050, .068, .8))): p = V3(x, sy + y, z); M.append(lame('poitrail', [p, p + V3(x * .25, -.026 * L, .022), p + V3(x * .5, -.066 * L, .020)], [.018, .026, 0], .5, (0, .2, 1), pf, 'torse', n=6, c=6, feuille='poil', plume=.6))
    # foulard rouge à bande blanche, losange bleu
    M.append(robe('foulard', [(sy + .040, .056, .056, -.004), (sy + .032, .068, .068, -.004), (sy + .006, .072, .074, -.004), (sy - .006, .062, .064, -.004)], lambda c: (c.fond(ROUGE), c.degrade(.5, 1., ROUGE2, 0., 1.), c.ligne([(-180, .5), (180, .5)], 7, BLANC)), ['torse', 'cou'], anneaux=5, n=16, bouts=(True, True)))
    M.append(lame('pointe', [(0, sy + .020, -.062), (0, sy - .012, -.071), (0, sy - .052, -.079), (0, sy - .096, -.083)], [.050, .054, .038, 0], .15, (0, 0, -1), lambda c: (c.fond(ROUGE), c.degrade(.4, 1., ROUGE2, 0., 1.), c.trait([(20, .44), (90, .56), (160, .44)], 6, BLANC, (1, 1, 1))), 'torse', n=9, c=8, plume=.7))
    M.append(extrude('medaille', [(0, .017), (.012, 0), (0, -.017), (-.012, 0)], .008, .003, ((0, sy + .002, .080), (1, 0, 0), (0, 1, .3)), BLEU, ['torse', 'cou'], brille=.8, plume=.6))
    # ── pattes ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    pa = lambda c: (c.fond(CREME), c.degrade(.55, 1., CREME3, 0., 1.), c.trait([(150, .42), (170, .50), (196, .46)], 2.4))
    m = tuyau('patte_G', [a - d * .022, a + d * .02, b, w + d * .008], [(0, .030, .034), (.25, .036, .040), (.55, .026, .028), (1, .024, .025)], pa, ['torse', 'bras_G', 'avant_G'], n=11, anneaux=10, plume=.7); M += [m, miroite(m)]
    pp = lambda c: (c.fond(CREME3), [c.ligne([(q, .55), (q, .80)], 2.4) for q in (-20, 20)])
    m = boule('pied_av_G', w + d * .020, (.032, .028, .032), pp, 'main_G', n=12, m=8, plume=.7); M += [m, miroite(m)]
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    pq = lambda c: (c.fond(CREME), c.degrade(.5, 1., CREME3, 0., 1.), c.trait([(60, .14), (84, .26), (80, .40)], 2.6))
    m = tuyau('gigot_G', [h + V3(0, .030, -.002), h + V3(.004, -.03, 0), k, an + V3(0, -.004, 0)], [(0, .032, .036), (.25, .044, .052), (.5, .034, .038), (.72, .023, .025), (1, .023, .024)], pq, ['bassin', 'cuisse_G', 'jambe_G'], n=12, anneaux=11, plume=.7); M += [m, miroite(m)]
    m = boule('pied_ar_G', an + V3(.002, -.012, .020), (.029, .024, .042), lambda c: (c.fond(CREME3), [c.ligne([(q, .40), (q, .62)], 2.4) for q in (-14, 14)]), ['pied_G'], n=12, m=8, plume=.7); M += [m, miroite(m)]
    # queue en crosse
    P = [(0, hy - .020, -.040), (0, hy - .072, -.092), (0, hy - .066, -.160), (0, hy - .004, -.192), (0, hy + .044, -.158)]
    M.append(lame('queue', P, [.024, .042, .058, .044, 0], .85, (1, 0, 0), lambda c: (c.fond(CREME), c.degrade(.0, .45, BRUN, 1., 0.), c.trait([(60, .3), (80, .6), (88, .88)], 2.6), c.trait([(124, .35), (104, .65), (92, .88)], 2.4), c.trait([(262, .3), (270, .85)], 2.4)), chaine('queue', P, 4, 'bassin', raide=150, amorti=7, max=.7, poids=.2), n=12, feuille='queue', plume=.8))
    V_ = dict(trait=ENCRE, peau=CREME, oeil=dict(x=.200, y=.470, l=.120, h=.150, iris='#7d4a36', pupille=NOIR, rx=.74, ry=.86, repos=.88, iy=.0, t=.013, queue=0, inc=-.10, blanc='#ffffff', cils=0, lueur='#ffffff'), base=dict(c=0, w=1.2), bouche=dict(non=1))
    return s, M, dict(nom='Le chien d\'Aiden', visage=V_, chaines=chs, souples=sou, encre=ENCRE, taille=.713)
