"""Engel, élève : grandes ailes de plumes à demi ouvertes, tignasse noire qui rebique comme deux petites ailes, gilet d'uniforme, cravate bleu ciel, pansements de bagarre ; toujours entre Claire et le danger."""
from uniformes import *
PEAU, CHEV, REFLET, PLUME, OMBRE, CIEL, GILET, BLANC, PANT, GRIS = '#efe9f6', '#292136', '#453a5a', '#f3eff9', '#b4b2d6', '#8db4ff', '#40374f', '#f1ecf7', '#5a5267', '#8d849c'
def plume_(nom, o, dir_, l, w, face, att, peint, courbe=0., ep=.15, n=6, feuille='plume', **k):
    """Plume large : base, corps, pointe ; courbe : cambrure vers le bas."""
    o, dir_ = V3(o), nz(V3(dir_)); g = V3(0, -1, 0) * courbe * l; return lame(nom, [o, o + dir_ * l * .34 + g * .05, o + dir_ * l * .72 + g * .38, o + dir_ * l + g], [w * .55, w, w * .86, 0], ep, face, peint, att, n=n, c=6, feuille=feuille, **{'plume': .8, 'dos': .9, **k})
def ailes(p, haut=1., env=1., cols=(PLUME, OMBRE, CIEL)):
    """Deux ailes repliées à moitié : trois os chacune ; rémiges, secondaires, couvertures."""
    s, sy = p.s, p.sy
    def pr(c): c.fond(cols[0]); c.degrade(.50, .86, cols[1], 0., .8); c.degrade(.72, 1., cols[2], 0., 1.); c.trait([(90, .0), (90, .55), (90, .96)], 4.6, p.e, (1, .8, .1)); c.trait([(270, .0), (270, .55), (270, .96)], 4.6, p.e, (1, .8, .1)); [c.trait([(a, t), (a + (90 - a) * .55, t - .10)], 3.4, p.e, (1, .1)) for a, t in ((28, .62), (150, .50), (208, .62), (330, .50))]
    def pc(c): c.fond(cols[0]); c.degrade(.55, 1., cols[1], 0., 1.); [c.trait([(a, .1), (a, .5)], 3.6, p.e, (1, .1)) for a in (90, 270)]
    for g, S in ((1, 'G'), (-1, 'D')):
        m = V3(g, 1, 1); J = [V3(.055, sy - .125, -.085) * m, V3(.215 * env, sy + .055 * haut, -.215) * m, V3(.440 * env, sy + .205 * haut, -.275) * m, V3(.640 * env, sy + .035 * haut, -.265) * m]; a = [s.os(f'aile{S}{i}', 'torse' if i == 0 else f'aile{S}{i-1}', J[i], J[i + 1]) for i in range(3)]; p.ch.append(a); p.so[a[0]] = dict(raide=150, amorti=8, max=.30, poids=.12); face = V3(.30 * g, .10, 1)
        C, L = le_long(np.array(J), np.linspace(0, 1, 60)); at = lambda u: C[int(round(u * 59))]; os_ = lambda u: a[min(2, int(u * 3 + .12))]
        p.plus(tuyau('aile_bras', J, [(0, .034, .030), (.3, .046, .034), (.62, .050, .034), (.9, .034, .026), (1, .010, .010)], cols[0], ('chaine', a), n=6, anneaux=8, lisse_chemin=1, devant=(0, 0, 1)))
        for i in range(6): u = 1 - i * .068; an = math.radians(-34 - i * 11.5); p.plus(plume_('remige', at(u) + [0, 0, -.004 * i], (math.cos(an) * g, math.sin(an), .02 * i), (.40, .52, .60, .62, .58, .52)[i] * env, .064, face, os_(u), pr, .16))
        for i in range(5): u = .56 - i * .105; an = math.radians(-92 + i * 3); p.plus(plume_('second', at(u) + [0, 0, -.012 - .004 * i], (math.cos(an) * g, math.sin(an), .05), (.50, .46, .41, .35, .28)[i] * env, .062, face, os_(u), pr, .06))
        for i in range(7): u = .97 - i * .125; an = math.radians(-26 - i * 12); p.plus(plume_('couv', at(u) + [0, .012, .022], (math.cos(an) * g, math.sin(an), .10), (.17, .21, .24, .24, .22, .19, .16)[i] * env, .046, face, os_(u), pc, .10, ep=.24, n=5, feuille='couv'))
def fabrique():
    p = Perso(1.70, tete=.345, R=(.178, .165, .168), epaule=.132, hanche=.082, jambe=.468, bras=.225, avant=.210, main=.092, pied=.185, cou=.045); s, ny, hy, sy, d = p.s, p.ny, p.hy, p.sy, p.d; p.tete(PEAU)
    # ── tignasse : deux ailerons sur les tempes, pointes couchées, mèche entre les yeux ──
    p.cheveux = pcheveux(CHEV, REFLET, enc='#120d1a', racine=None, traits=2); p.calotte(CHEV, (1.09, 1.11, 1.12))
    for i, (az, r2, w) in enumerate(((180, 1.62, .110), (142, 1.60, .105), (-142, 1.60, .105))): p.meche(f'nuq{i}', [(az, 40, 1.0), (az, 10, 1.26), (az, -22, 1.30), (az, -40, r2)], [.08, w, w * .85, 0], .42, n=9)
    p.meche('dessus', [(170, 84, 1.0), (176, 66, 1.30), (180, 40, 1.42), (180, 22, 1.86)], [.08, .125, .10, 0], .46, n=9); p.meche('dessusb', [(60, 78, 1.0), (112, 60, 1.30), (134, 36, 1.42), (140, 22, 1.84)], [.07, .115, .09, 0], .46, n=9, sym=True)
    for i, (e0, e1, r, w) in enumerate(((34, 30, 2.02, .070), (18, 10, 1.92, .066), (2, -10, 1.70, .058))): p.meche(f'aileron{i}', [(72, e0 + 16, 1.02), (84, e0 + 4, 1.30), (92, e0 - 2, 1.52), (98, e1, r)], [.05, w, w * .74, 0], .40, os=1, i0=1, n=9, sym=True, raide=230, amorti=9, max=.3, poids=0)
    p.meche('fr1', [(-12, 76, 1.05), (-16, 52, 1.23), (-12, 28, 1.25), (-3, 5, 1.18)], [.045, .064, .048, 0], .34, n=10); p.meche('fr2', [(14, 76, 1.05), (24, 52, 1.23), (36, 32, 1.27), (54, 18, 1.36)], [.045, .066, .050, 0], .34, n=10)
    p.meche('fr3', [(-28, 72, 1.05), (-42, 50, 1.23), (-54, 30, 1.27), (-68, 8, 1.30)], [.045, .066, .052, 0], .34, n=10); p.meche('fr4', [(4, 76, 1.05), (8, 50, 1.22), (15, 24, 1.21)], [.036, .046, 0], .34, n=8); p.meche('patte', [(74, 30, 1.03), (76, 4, 1.18), (70, -26, 1.17)], [.040, .048, 0], .38, n=8, sym=True)
    p.meche('epi', [(6, 82, 1.02), (16, 84, 1.28), (40, 74, 1.52), (62, 66, 1.62)], [.022, .032, .024, 0], .55, n=9, dehors=(.1, .3, 1))
    ailes(p, 1., .94)
    # ── chemise, gilet sans manches, cravate ──
    p.buste('chemise', BLANC, .95, .95, y1=.02)
    def pg(c):
        c.fond(GILET); c.forme([(-27, -.05), (27, -.05), (0, .30)], BLANC); c.ligne([(-27, -.02), (0, .30), (27, -.02)], 16, CIEL); c.ligne([(-31, -.02), (0, .335), (31, -.02)], 4); c.ligne([(-23, -.02), (0, .265), (23, -.02)], 4); c.bande(.90, 1.1, '#352c42'); c.ligne([(-180, .90), (180, .90)], 4); [c.ligne([(a, .91), (a + 2, 1.)], 3) for a in range(-176, 180, 11)]
        for g in (1, -1): c.trait([(g * 66, .38), (g * 50, .54), (g * 54, .68)], 4.4); c.trait([(g * 20, .70), (g * 40, .78), (g * 62, .74)], 4.2); c.trait([(g * 98, .3), (g * 94, .7)], 3.8); c.trait([(g * 150, .55), (g * 172, .60)], 4)
        c.forme([(30, .40), (52, .40), (52, .54), (41, .60), (30, .54)], CIEL, trait=3.4)
    p.buste('gilet', pg, 1.04, 1.06, y0=.002, y1=.030, cles=[(0, .072, .066), (.05, .108, .078), (.12, .128, .089), (.26, .137, .098), (.5, .132, .099), (.88, .138, .102), (.92, .144, .106), (1, .136, .100)])
    p.col_chemise(BLANC, (.076, .068)); p.cravate(CIEL, '#5a86dc', y=-.018, z=.088, L=.155, w=.024, dz=(.014, .022), peint=lambda c: [c.ligne([(0, t), (180, t + .10)], 9, '#5f8ce6') for t in (.42, .66)])
    # ── manches retroussées, bras nus, bandages aux mains ──
    def pm(c): c.fond(BLANC); c.trait([(-40, .52), (0, .46), (40, .52)], 4.4); c.trait([(140, .5), (180, .45)], 4.4); c.trait([(70, .2), (86, .34)], 4); c.trait([(-20, .74), (20, .70)], 4)
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; p.plus(tuyau('manche', [a - d * .035 + [0, .004, 0], a, b, b + d * .045], [(0, .042, .046), (.12, .062, .064), (.34, .066, .066), (.70, .062, .062), (.88, .060, .060), (1, .056, .056)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=16, anneaux=11, net=.7, dur=.022), sym=True)
    p.anneau('revers', -.175, -.118, [(0, .060, .060), (.12, .072, .070), (.88, .073, .071), (1, .060, .060)], lambda c: (c.fond(BLANC), c.ligne([(-180, .52), (180, .52)], 3), c.trait([(-30, .2), (-20, .8)], 3.4)), n=16)
    p.manche('avant', PEAU, [(0, .030, .030), (.5, .036, .036), (.72, .042, .042), (.92, .034, .034), (1, .033, .033)], deb=.05, fin=.012, n=12, anneaux=9)
    from usayuko import mains_dessin, bandage
    p.plus(mains_dessin(s, bandage('#e9e3f1', '#8f86a3', phal=False), ep=1.3, tris=1560)); p.anneau('bande', -.052, .006, [(0, .040, .040), (.5, .043, .043), (1, .040, .040)], lambda c: (c.fond('#e9e3f1'), [c.ligne([(-180, t), (180, t + .16)], 3, '#8f86a3') for t in (.1, .4, .7)]), n=12)
    # ── pantalon droit retroussé, grosses baskets ──
    def pp(c): c.fond(PANT); plis_jambe(c); c.bande(.88, 1.1, GRIS); c.ligne([(-180, .88), (180, .88)], 4); c.forme([(-34, .49), (22, .47), (28, .63), (-28, .65)], '#6f667e', trait=3.6); [c.ligne([(a, .505), (a + 2, .475)], 3) for a in (-24, -8, 8)]
    p.jambes('pantalon', pp, [(0, .080, .098), (.16, .094, .108), (.38, .092, .102), (.47, .074, .086), (.55, .096, .104), (.72, .100, .108), (.87, .078, .086), (.885, .088, .096), (.985, .090, .098), (1, .080, .088)], bas=.205, net=.9); p.hanches(PANT, .136, .100)
    p.plus(tuyau('ceinture', [(0, hy + .052, 0), (0, hy + .018, 0)], [(0, .138, .102), (.15, .144, .107), (.85, .145, .108), (1, .138, .102)], '#2a2335', 'bassin', n=22, anneaux=4, sq=2.4, net=1)); p.plus(extrude('boucle', [(-.024, -.016), (.024, -.016), (.024, .016), (-.024, .016)], .012, .004, ((0, hy + .034, .110), (1, 0, 0), (0, 1, 0)), GRIS, 'bassin', brille=.7))
    p.tibia('chaussette', .262, .120, [(0, .046, .050), (.5, .050, .054), (1, .048, .054)], lambda c: (c.fond(BLANC), c.cotes(0, 1, 18, 3), c.bande(.18, .34, CIEL)))
    p.baskets(dessus='#362d45', semelle='#e2dcec', langue=CIEL, lacet='#f1ecf7', L=.320, l=.076, h=.062, tige=.195)
    k = dict(col=ENCRE); MQ = [dict(f='ligne', p=[(.598, .392), (.690, .352), (.795, .342)], l=.028, m=1, **k), dict(f='poly', p=[(.262, .690), (.352, .650), (.372, .700), (.282, .742)], col='#cfc4dd'), dict(f='ligne', p=[(.262, .690), (.352, .650), (.372, .700), (.282, .742)], l=.008, ferme=1, **k), dict(f='ligne', p=[(.296, .676), (.318, .726)], l=.006, **k), dict(f='ligne', p=[(.322, .664), (.342, .714)], l=.006, **k)]
    V = dict(peau=PEAU, marques=MQ, oeil=dict(x=.205, y=.545, l=.138, h=.128, iris='#6f97ea', pupille='#1b1a33', rx=.44, ry=.82, repos=.64, inc=.10, queue=-.05), base=dict(c=.1, w=1.), bouche=dict(y=.800, l=.090, t=.0145))
    return p.fini('Engel', V)
