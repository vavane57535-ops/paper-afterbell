"""Werewolf, d'après son dessin : grande silhouette humaine voûtée, crinière gris mauve en pointes qui mange le visage, œil et museau bandés, longue oreille couchée,
pelisse déchirée, jambes interminables bandées, genoux en paquets de linge, pattes à griffes claires, queue en fer de lance, grappin rouge à deux crocs.
Fabrique : python tapes/outils/perso/werewolf.py [sortie.glb]"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils')); sys.path.append(ICI)
from ski import *
from outils_quatre import sortie
ENCRE = '#15111a'; CRIN, CRIN2, CRIN3, CORPS, CORPS2, LINGE, LINGE2, CAPE, CAPE2, GRIFFE, ROUGE, ROUGE2, MAIN = '#6d6473', '#4b4452', '#a096a8', '#4a434f', '#342e39', '#a89fae', '#7c7484', '#2c2630', '#1c1820', '#dcd6e2', '#7d2430', '#4d141d', '#6b463f'
def fabrique():
    s = rig(H=2.36, tete=.40, epaule=.235, hanche=.125, jambe=.545, bras=.46, avant=.44, main=.165, pied=.40, cou=.10); cheville(s, .15); bouge(s, ['cou'], (0, -.03, .10)); bouge(s, ['tete'], (0, -.10, .27)); M = []; hy, sy = s.hy, s.sy; Hc = s.P['tete'] + V3(0, .13, .02); R = V3(.172, .188, .182); tp = sur(Hc, R); chs = []; sou = {}; T3 = ['torse', 'colonne', 'bassin']; d = s.d; no = V3(math.sin(ANG), math.cos(ANG), 0)
    pc = fond_grad(CRIN, CRIN2, .55, ((64, 9), (114, 7)), ENCRE); ps = fond_grad(CRIN2, CORPS2, .5, ((70, 9),), ENCRE); pk = fond_grad(CRIN3, CRIN, .6, ((66, 8),), ENCRE)
    def linge(k=6):
        def f(c):
            c.fond(LINGE); c.degrade(.5, 1., LINGE2, 0., .7)
            for i in range(k): t = (i + .5) / k; c.trait([(.02, t), (.5, t + .02), (.98, t - .015)], 5)
        return f
    def ch(nom, P, w, ep=.42, p=pc, i0=None, att='tete', n=9, de=None, pere='tete', **o):
        if i0 is not None: a = chaine_os(s, nom, P[i0:], pere); chs.append(a); sou[a[0]] = dict(raide=120, amorti=8, max=.4, poids=1.) | o; att = ('chaine', [pere, *a])
        M.append(lame(nom, P, w, ep, de or ('c', Hc - [0, .05, .02]), p, att, n=n, feuille='cri' + ('p' if p is pk else 's' if p is ps else ''), plume=1.7))
    # ── tête : un trou sombre sous la crinière, rien d'autre que du linge
    M.append(boule_tete(s, Hc, R, '#1d1822', joue=.02, menton=.10, plume=1.4)); M.append(calotte(Hc, R, CRIN2, k=1.10))
    # l'œil bandé : trois tours de linge en travers
    pl = linge(5)
    for n_, h, w_, k in (((.22, 1, .30), .020, .040, 1.05), ((.30, 1, .22), .062, .036, 1.07), ((-.10, 1, .26), -.012, .030, 1.06)): P, N = tour(Hc, R, n_, h, k); M.append(sangle('bande', P, N, w_, .014, lambda c: (c.fond(LINGE), [c.trait([(.02, x), (.5, x + .02), (.98, x - .012)], 5) for x in (.06, .17, .3, .42, .55, .66, .8, .92)]), 'tete', ferme=True, plume=1.2))
    # museau court, bandé, qui pointe vers le bas
    m0, m1 = Hc + V3(0, -.075, .10), Hc + V3(0, -.190, .385)
    mu = tuyau('museau', [m0, (m0 + m1) / 2 + V3(0, .018, 0), m1], [(0, .112, .088), (.4, .092, .076), (.8, .062, .052), (1, .036, .030)], lambda c: (c.fond(LINGE), c.degrade(.55, 1., LINGE2, 0., .9), [c.trait([(-170, t + .03), (-70, t - .02), (0, t + .015), (70, t - .02), (170, t + .03)], 6) for t in (.10, .24, .38, .52, .66, .80)], c.forme([(-40, .90), (0, .86), (40, .90), (50, 1.1), (-50, 1.1)], '#1d1822')), 'tete', n=14, anneaux=8, devant=(0, 1, 0), sq=2.5, net=.6, plume=1.6); M.append(mu)
    s.os('machoire', 'tete', Hc + V3(0, -.13, .08), Hc + V3(0, -.24, .30)); j0, j1 = Hc + V3(0, -.150, .06), Hc + V3(0, -.262, .320)
    M.append(tuyau('machoire', [j0, (j0 + j1) / 2, j1], [(0, .086, .040), (.5, .066, .034), (1, .030, .018)], lambda c: (c.fond(CORPS2), c.forme([(-50, -.1), (-50, 1.1), (50, 1.1), (50, -.1)], '#3a1218')), 'machoire', n=10, anneaux=5, devant=(0, 1, 0), sq=2.4, net=.6, plume=1.4)); ax = m1 - m0; jx = j1 - j0
    for g in (1, -1):
        for u, h in ((.86, .060), (.66, .044), (.46, .050)): w = np.interp(u, [0, .4, .8, 1], [.112, .092, .062, .036]); p = m0 + ax * u + V3(g * w * .80, -np.interp(u, [0, .4, 1], [.060, .050, .018]), 0); M.append(cone('croc', [p, p + V3(0, -h * .5, .006), p + V3(-g * .004, -h, 0)], .013, GRIFFE, 'tete', n=5, plume=.8, brille=.5))
        for u, h in ((.90, .046), (.62, .036)): w = np.interp(u, [0, .5, 1], [.086, .066, .030]); p = j0 + jx * u + V3(g * w * .8, .010, 0); M.append(cone('croc', [p, p + V3(0, h * .5, .004), p + V3(0, h, 0)], .010, GRIFFE, 'machoire', n=5, plume=.7, brille=.5))
    # ── crinière : casque de pointes, grandes mèches claires qui tombent devant
    for i, (az, el, L_, w, up) in enumerate(((0, 58, .30, .105, .10), (-34, 52, .26, .095, .06), (34, 52, .26, .095, .05), (-70, 44, .30, .10, .02), (70, 44, .30, .10, .02))):
        a = tp(az, el, 1.02); o = nz(V3((a - Hc)[0] * 1.3, .02, (a - Hc)[2] * .9)); ch('fr%d' % i, [tp(az, 78, 1.02), a + o * .05 + V3(0, .05, 0), a + o * L_ * .6 + V3(0, -.02 + up * .3, 0), a + o * L_ + V3(0, -.17 + up, .02)], [w * .7, w, w * .7, 0], .50, pc)
    for g in (1, -1):
        S = 'G' if g > 0 else 'D'
        ch('jo%s' % S, [tp(58 * g, 34, 1.04), tp(56 * g, 2, 1.24), Hc + V3(.215 * g, -.22, .170), Hc + V3(.165 * g, -.46, .215)], [.075, .105, .080, 0], .45, pk, 1)
        ch('jp%s' % S, [tp(84 * g, 28, 1.05), tp(86 * g, -8, 1.28), Hc + V3(.275 * g, -.28, .060), Hc + V3(.300 * g, -.56, .090)], [.085, .115, .085, 0], .45, pc, 1)
        ch('jq%s' % S, [tp(40 * g, 40, 1.05), tp(36 * g, 16, 1.22), Hc + V3(.120 * g, -.10, .245), Hc + V3(.150 * g, -.27, .285)], [.050, .066, .046, 0], .45, pk)
        ch('co%s' % S, [tp(112 * g, 24, 1.04), tp(114 * g, 6, 1.34), Hc + V3(.40 * g, -.10, -.10), Hc + V3(.56 * g, -.20, -.16)], [.08, .115, .080, 0], .48, pc, 1)
        ch('cn%s' % S, [tp(138 * g, 14, 1.04), tp(138 * g, -14, 1.34), Hc + V3(.27 * g, -.34, -.24), Hc + V3(.38 * g, -.60, -.30)], [.10, .135, .10, 0], .48, ps, 1)
    ch('su', [tp(180, 80, 1.0), tp(180, 58, 1.34), tp(180, 34, 1.9), tp(180, 26, 2.7)], [.11, .16, .11, 0], .5, pc, 1); ch('sv', [tp(180, 40, 1.0), tp(180, 14, 1.42), tp(180, -8, 2.0), tp(180, -16, 2.8)], [.11, .16, .11, 0], .5, ps, 1); ch('sw', [tp(180, 8, 1.), tp(180, -24, 1.42), Hc + V3(0, -.42, -.36), Hc + V3(0, -.70, -.44)], [.12, .17, .12, 0], .5, ps, 1)
    # oreilles couchées, longues et fines
    for g, S in ((1, 'G'), (-1, 'D')): a = tp(78 * g, 48, 1.02); ch('oreille_' + S, [a, a + V3(.13 * g, .035, -.05), a + V3(.27 * g, .055, -.13), a + V3(.43 * g, .085, -.22)], [.040, .066, .050, 0], .40, ps, 1, de=(0, .6, 1), raide=200)
    # ── cou, buste maigre rayé de linge
    M.append(tuyau('cou', [(0, sy - .16, -.02), (0, sy + .02, .08), Hc + V3(0, -.08, -.05)], [(0, .15, .14), (.5, .105, .11), (1, .10, .10)], CORPS2, ['torse', 'cou', 'tete'], n=12, anneaux=6, lisse_chemin=1, plume=1.4, dur=.08))
    def pb(c):
        c.fond(CORPS); c.degrade(.6, 1., CORPS2, 0., .8)
        for t in (.40, .47, .62, .69, .84): c.forme([(-190, t), (-90, t + .03), (0, t - .005), (90, t + .03), (190, t), (190, t + .040), (90, t + .068), (0, t + .034), (-90, t + .068), (-190, t + .040)], LINGE2, trait=5)
        for g in (1, -1): c.trait([(g * 10, .14), (g * 40, .24), (g * 74, .22)], 8); [c.trait([(g * 18, .28 + i * .05), (g * 46, .32 + i * .05), (g * 70, .29 + i * .05)], 6) for i in range(2)]
    M.append(tuyau('buste', [(0, sy + .02, -.02), (0, sy - .26, -.03), (0, hy + .24, .0), (0, hy + .06, .0), (0, hy - .10, -.01)], [(0, .12, .10), (.12, .225, .155), (.34, .225, .175), (.60, .140, .115), (.80, .150, .125), (1, .13, .115)], pb, T3, n=20, anneaux=14, sq=2.2, net=.45, plume=1.7, dur=.08, lisse_chemin=1))
    P, N = [], []
    for z in np.linspace(0, 360, 21): a = math.radians(z); P.append((math.sin(a) * .165, sy + .005 - .05 * math.cos(a), .03 + math.cos(a) * .15)); N.append((math.sin(a), .4, math.cos(a)))
    M.append(sangle('collier', P, N, .034, .022, lambda c: (c.fond(CAPE2), c.ligne([(.15, 0), (.15, 1)], 4, LINGE2)), ['torse', 'cou'], ferme=True, plume=1.2)); q0 = V3(0, sy - .05, .19); M.append(tuyau('anneau', [q0 + V3(math.sin(a) * .042, -.035 - math.cos(a) * .042, .006) for a in np.linspace(0, 2 * math.pi, 13)], [(0, .010, .010), (1, .010, .010)], GRIFFE, 'torse', n=6, anneaux=12, devant=(0, 0, 1), plume=.8, brille=.6))
    # ── pelisse déchirée, ouverte devant
    dent = lambda a: -.20 + .26 * np.abs(((a / 30) % 2) - 1) * (.6 + .4 * np.sin(a * 2.3))
    def pcp(c):
        c.fond(CAPE); c.degrade(.5, 1., CAPE2, 0., .9)
        for a in (56, 92, 128, 164, 200, 238, 274, 306): c.trait([(a, .16), (a + 7, .5), (a - 3, .95)], 9)
        for a, t in ((110, .55), (226, .62), (290, .5)): c.forme([(a - 5, t), (a, t - .06), (a + 6, t + .02), (a + 1, t + .07)], '#120f15')
    M.append(ouvert('cape', [(sy + .07, .17, .16, .03, 34), (sy - .02, .29, .22, .0, 40), (sy - .20, .36, .27, -.02, 52), (sy - .48, .35, .29, -.05, 66), (hy + .02, .37, .33, -.09, 78), (hy - .34, .42, .37, -.13, 86)], .024, pcp, ['torse', 'colonne', 'bassin', 'epaule_G', 'epaule_D'], n=30, bas=dent, anneaux=14, plume=1.6, dur=.12))
    B = []; rang(B, 'epaule', s.P['bras_G'] + d * .0, .125, .135, (-60, -10, 40, 90, 140, 190), (.34, .28), .095, pc, ['epaule_G', 'bras_G'], d=nz(d + no * .22), X=no, Z=(0, 0, 1), feuille='cri', plume=1.7, ouvre=.40); M += B + [miroite(q) for q in B]
    # ── bras longs et maigres : linge au poignet
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']
    def pa(c):
        c.fond(CORPS); c.degrade(.5, 1., CORPS2, 0., .7)
        for t in (.30, .37, .60, .67, .74, .81): c.forme([(-190, t), (0, t + .012), (190, t), (190, t + .042), (0, t + .054), (-190, t + .042)], LINGE2, trait=5)
    m = tuyau('bras_G', [a - d * .10 + V3(0, .01, 0), a, b, w + d * .02], [(0, .075, .085), (.12, .098, .105), (.30, .078, .084), (.52, .060, .066), (.62, .072, .076), (.84, .062, .066), (1, .050, .054)], pa, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=14, anneaux=16, net=.5, dur=.05, plume=1.6); M += [m, miroite(m)]
    B = []; rang(B, 'coude', b - d * .02, .055, .060, (130, 180, 230), .20, .050, pc, ['bras_G', 'avant_G'], d=nz(-d * .3 + V3(0, 0, -1)), X=no, feuille='cri', plume=1.5); rang(B, 'poignet', b + d * .30, .060, .064, np.arange(5) * 72, (.17, .14), .055, ps, ['avant_G'], d=d, X=no, feuille='cris', plume=1.5, ouvre=.40); M += B + [miroite(q) for q in B]
    M += patte(s, 'G', MAIN, GRIFFE, doigts=3, taille=1.05, Lg=.95, plume=1.5, gros=1.05); M += patte(s, 'D', LINGE2, GRIFFE, doigts=3, taille=1.05, Lg=.70, plume=1.5, gros=1.05)
    # ── jambes : cuisses rayées, genoux en paquets de linge, tibias bandés, poils aux chevilles
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pj(c):
        c.fond(CORPS); c.degrade(.75, 1., CORPS2, 0., .9)
        for t in (.20, .27, .36, .60, .67, .74): c.forme([(-190, t + .01), (0, t), (190, t + .01), (190, t + .046), (0, t + .036), (-190, t + .046)], LINGE2, trait=5)
    m = tuyau('jambe_G', [h + V3(-.01, .10, -.01), h + V3(.01, -.06, 0), k, an + V3(.0, .02, -.01)], [(0, .100, .115), (.14, .118, .132), (.36, .092, .102), (.52, .076, .084), (.70, .070, .078), (.88, .058, .066), (1, .070, .074)], pj, ['bassin', 'cuisse_G', 'jambe_G'], n=16, anneaux=16, sq=2.2, net=.5, dur=.06, plume=1.6); m.v[:, 0] = np.maximum(m.v[:, 0], .008); M += [m, miroite(m)]
    G_ = tuyau('genou', [k + V3(0, .125, .008), k + V3(0, .02, .02), k + V3(0, -.115, .006)], [(0, .098, .105), (.22, .132, .142), (.5, .122, .134), (.78, .118, .126), (1, .084, .092)], lambda c: (c.fond(LINGE), c.degrade(.45, 1., LINGE2, 0., .8), [c.trait(L_, 7, lisse=False) for L_ in ([(-160, .2), (-80, .34), (0, .22), (80, .38), (160, .26)], [(-140, .55), (-40, .5), (30, .62), (120, .52)], [(-100, .8), (0, .74), (90, .82)])]), ['cuisse_G', 'jambe_G'], n=9, anneaux=6, net=.8, plume=1.7, dur=.05); M += [G_, miroite(G_)]
    B = []; rang(B, 'cheville', an + V3(0, .24, -.005), .066, .072, np.arange(6) * 60, (.26, .21), .075, ps, ['jambe_G'], feuille='cris', plume=1.6, ouvre=.42); rang(B, 'botte', k + V3(0, -.10, 0), .085, .09, (20, 100, 180, 260, 330), .16, .055, linge(3), ['jambe_G'], feuille='lin', plume=1.4, ouvre=.30); M += B + [miroite(q) for q in B]
    x0 = an[0] + .005; B = [tuyau('pied', [(x0, .105, an[2] - .11), (x0, .125, an[2] + .05), (x0 + .005, .070, an[2] + .23)], [(0, .062, .066), (.35, .092, .098), (.8, .116, .066), (1, .100, .046)], CORPS2, ['pied_G', 'orteil_G'], n=12, anneaux=6, devant=(0, 1, 0), sq=2.6, net=.6, plume=1.6, dur=.03)]
    for x in (-.072, 0, .072): p = V3(x0 + .005 + x, .055, an[2] + .245 - abs(x) * .4); B.append(boule('orteil', p, (.044, .048, .070), CORPS2, 'orteil_G', n=9, m=7, plume=1.3)); B.append(cone('griffe', [p + V3(0, .012, .04), p + V3(x * .2, .030, .125), p + V3(x * .3, -.044, .215)], .027, GRIFFE, 'orteil_G', n=6, plume=1., brille=.5))
    M += B + [miroite(q) for q in B]
    # ── queue en fer de lance
    P = [V3(0, hy + .02, -.10), V3(0, hy - .16, -.34), V3(0, hy - .40, -.56), V3(0, hy - .55, -.88), V3(0, hy - .46, -1.24)]; a_ = chaine_os(s, 'queue', coupe_os(P, 5), 'bassin'); chs.append(a_); sou[a_[0]] = dict(raide=80, amorti=6, max=.45, poids=.35); att = ('chaine', ['bassin', *a_])
    M.append(lame('queue', P, [.055, .075, .095, .235, 0], .22, (1, 0, 0), fond_grad(CRIN2, CORPS2, .5, ((74, 10), (106, 9)), ENCRE), att, n=16, feuille='queue', plume=1.8)); q_ = P[3]; M.append(lame('queue2', [q_ + V3(0, .02, .12), q_ + V3(0, .16, .02), q_ + V3(0, .32, .06), q_ + V3(0, .46, .20)], [.05, .085, .055, 0], .25, (1, 0, 0), fond_grad(CRIN2, CORPS2, .5, (), ENCRE), att, n=8, feuille='queue2', plume=1.7))
    # ── le grappin : long manche sombre, tête rouge, deux crocs qui remontent
    gp = s.P['main_D'] + V3(-d[0], d[1], 0) * s.main * .92 + V3(.015, -.02, 0); A = nz(V3(-.08, -.30, 1)); s.os('pioche', 'main_D', gp, gp + A * .4); dR = nz(V3(-d[0], d[1], 0)); dR = nz(dR - A * (dR @ A)); K = np.cross(A, dR); p0, p1 = gp - A * .34, gp + A * .92
    M.append(tuyau('manche', [p0, p0 + A * .4 + K * .012, p0 + A * .9 - K * .010, p1], [(0, .020, .020), (.03, .030, .030), (.10, .023, .022), (.65, .027, .026), (.80, .042, .038), (1, .064, .044)], lambda c: (c.fond(LINGE2), c.degrade(.40, .72, ROUGE, 0., 1.), c.degrade(.72, 1., ROUGE2, 0., .6), [c.trait([(z, .1 + i * .11), (z + 30, .13 + i * .11)], 6) for i, z in enumerate((-60, 40, 140, -120, 10, 80))]), 'pioche', n=8, anneaux=14, net=.4, lisse_chemin=1, plume=1.5, brille=.3))
    fer = lambda c: (c.fond(ROUGE), c.degrade(.0, .6, ROUGE2, .8, 0.), c.trait([(.10, .5), (.4, .4), (.8, .6)], 7), c.trait([(.55, .2), (.7, .4)], 6, '#b8505a'))
    M.append(extrude('fer', [(-.40, .20), (-.38, .02), (-.26, -.16), (-.10, -.24), (0, -.21), (.10, -.24), (.27, -.15), (.36, .02), (.37, .30), (.30, .12), (.24, .0), (.14, -.10), (.05, -.10), (0, -.06), (-.05, -.10), (-.14, -.11), (-.25, -.02), (-.31, .08)], .060, .020, (p1 - A * .16, dR, -A), fer, 'pioche', plume=1.7, brille=.6))
    for x in (-.030, .028): M.append(cone('pointe', [p1 + dR * x - A * .02, p1 + dR * x * 1.2 + A * .05, p1 + dR * x * 1.5 + A * .13], .030, ROUGE2, 'pioche', n=5, plume=1.4))
    V_ = dict(trait=ENCRE, peau='#1d1822', oeil=dict(x=.150, y=.455, l=.060, h=.034, iris='#f4f0ff', pupille='#f4f0ff', blanc='#f4f0ff', rx=.2, ry=.4, repos=.55, queue=.0, inc=.0, t=.004, pli=0, vers=0, rot=.18, ombre=0), oeilD=dict(non=1), base=dict(c=0), bouche=dict(y=.9, l=.05, t=.01, non=1))
    return s, M, dict(nom='Werewolf', visage=V_, chaines=chs, souples=sou, encre=ENCRE, taille=2.36)
if __name__ == '__main__': sortie(fabrique, 'werewolf')
