"""Miss Locky, professeure : deux mètres quarante de sang-froid ; carré clair tranché en biais, long veston gris à basques en queue d'hirondelle, col roulé violet, cadenas et trousseau de clés, bras gauche de métal griffu, bottines en pointe."""
from uniformes import *
from ashura import coque
PEAU, CHEV, OMBRE, GRIS, GRIS2, NUIT, VIOLET, VIOLET2, METAL, METAL2, LAITON, BLANC = '#f1ebf6', '#efe9ee', '#b3a5c8', '#8d8799', '#6d667a', '#2b2438', '#7a4fc0', '#54328c', '#b4b0c2', '#4c475c', '#c9b87a', '#f0ebf6'
def cadenas(p, o, k, att, x=(1, 0, 0), y=(0, 1, 0)):
    """Cadenas à trou de serrure : corps découpé, anse."""
    o, x, y = V3(o), nz(V3(x)), nz(V3(y)); ct = [(-.9, -.75), (-.65, -1), (.65, -1), (.9, -.75), (.9, .45), (.65, .7), (-.65, .7), (-.9, .45)]
    p.plus(extrude('cadenas', [(a * k, b * k) for a, b in ct], k * .7, k * .16, (o, x, y), lambda c: (c.fond(METAL), c.forme(cercle(.5, .42, .13, 14, .13), NUIT), c.forme([(.44, .45), (.56, .45), (.62, .78), (.38, .78)], NUIT)), att, brille=.8))
    p.plus(tuyau('anse', [o + (x * math.cos(q) * .55 + y * (.62 + math.sin(q) * .75)) * k for q in np.radians(np.linspace(0, 180, 9))], [(0, k * .16, k * .16), (1, k * .16, k * .16)], METAL2, att, n=6, anneaux=9, lisse_chemin=1, brille=.8))
def cle(p, o, k, att, x, y):
    o, x, y = V3(o), nz(V3(x)), nz(V3(y)); q = [(math.cos(a) * .42, math.sin(a) * .42 + 1.0) for a in np.radians(np.linspace(-60, 240, 10))]; ct = q + [(-.13, .55), (-.13, -.9), (.13, -.9), (.13, -.78), (.46, -.78), (.46, -.52), (.22, -.52), (.22, -.36), (.40, -.36), (.40, -.12), (.13, -.12), (.13, .55)]
    return p.plus(extrude('cle', [(a * k, b * k) for a, b in ct], k * .16, k * .04, (o, x, y), lambda c: (c.fond(LAITON), c.forme(cercle(.45, .18, .16, 12, .075), NUIT)), att, brille=.7, plume=.8))
def fabrique():
    p = Perso(2.40, tete=.420, R=(.186, .205, .186), hc=1.0, epaule=.190, hanche=.096, jambe=.520, bras=.340, avant=.320, main=.125, pied=.24, cou=.110); s, ny, hy, sy, d, R, Hc = p.s, p.ny, p.hy, p.sy, p.d, p.R, p.Hc; p.tete(PEAU, joue=-.01, menton=1.04, cou=(.056, .064))
    # ── carré tranché : jusqu'à la poitrine à sa droite, à la mâchoire à sa gauche ──
    p.cheveux = pcheveux(CHEV, OMBRE, traits=2, ep=5); fr = pcheveux(CHEV, OMBRE, traits=2, ep=5, t=.6); fo = pcheveux('#8f82a8', '#6f6389', traits=1); p.calotte(CHEV, (1.10, 1.10, 1.13))
    coupe_ = lambda az: .095 - .235 * (.5 - .5 * math.sin(math.radians(az)))  # plus bas à droite
    for i, az in enumerate((70, 104, 140, 180, -140, -104, -72)): y = ny + coupe_(az); q = p.tp(az, 0, 1.36); lo = .5 - .5 * math.sin(math.radians(az)); p.meche(f'carre{i}', [(az, 66, 1.02), (az, 34, 1.25), (az, 0, 1.32), V3(q[0] * 1.04, (ny + .13 + y) / 2, q[2] * 1.04), V3(q[0] * 1.02, y + .03, q[2] * 1.0), V3(q[0] * .90, y - .06 - .07 * lo, q[2] * .86)], [.07, .124, .130, .128, .100, 0], .40, os=2, i0=2, n=12, peint=fr, raide=150, amorti=9, max=.30, feuille='carre', taille=(.24, .6))
    for g in (1, -1): p.meche(f'fond{g}', [(90 * g, 10, 1.0), (96 * g, -20, 1.10), V3(.13 * g, ny + (.02 if g > 0 else -.08), -.03)], [.08, .10, .05], .4, peint=fo, n=6, plume=.6)
    # frange lourde, balayée, un œil à demi dans l'ombre
    p.meche('fr1', [(30, 74, 1.05), (12, 58, 1.24), (-10, 40, 1.30), (-32, 20, 1.31), (-50, -4, 1.29), (-56, -30, 1.24)], [.06, .098, .104, .088, .056, 0], .34, peint=fr, n=13, feuille='frange'); p.meche('fr2', [(26, 74, 1.05), (22, 52, 1.23), (10, 32, 1.26), (-8, 13, 1.20)], [.05, .078, .062, 0], .34, peint=fr, n=9, feuille='frange'); p.meche('fr3', [(34, 74, 1.05), (46, 52, 1.23), (58, 26, 1.27), (66, 0, 1.24), (62, -20, 1.18)], [.05, .082, .074, .046, 0], .34, peint=fr, n=11, feuille='frange')
    p.meche('fr4', [(-40, 66, 1.05), (-58, 40, 1.25), (-70, 8, 1.33), (-72, -26, 1.36), V3(-.200, ny - .10, .100), V3(-.150, ny - .26, .130)], [.05, .084, .084, .078, .056, 0], .38, peint=fr, n=13, os=2, i0=3, raide=130, max=.35, feuille='frange')
    p.meche('epi', [(24, 78, 1.04), (44, 70, 1.26), (70, 54, 1.44), (88, 40, 1.74)], [.05, .070, .052, 0], .44, peint=fr, n=9, feuille='frange')
    # boucle d'oreille : une clé
    o = V3(R[0] * 1.02 + Hc[0], ny + .075, .062); a = p.chaine('boucle', [o, o + [0, -.10, .004]], 1, 'tete', raide=60, amorti=4, max=.8, poids=.8); cle(p, o + [0, -.050, 0], .044, a[0], (.3, 0, 1), (0, 1, 0)); p.M[-1].plume = .7
    # ── col roulé violet, chemisier ──
    p.plus(tuyau('col_roule', [(0, ny + .012, -.006), (0, sy - .040, -.010)], [(0, .070, .066), (.12, .080, .076), (.30, .074, .070), (.55, .088, .082), (1, .098, .088)], lambda c: (c.fond(VIOLET), c.ligne([(-180, .30), (180, .30)], 5, VIOLET2), *[c.ligne([(a, .04), (a + 2, .27)], 4, VIOLET2) for a in range(-180, 180, 18)], c.trait([(-40, .6), (0, .72), (36, .62)], 5)), ['cou', 'torse'], n=18, anneaux=7, net=.8, dur=.02)); p.buste('haut', lambda c: (c.fond(VIOLET), c.trait([(-16, .30), (4, .34)], 5), c.trait([(14, .46), (-4, .50)], 5)), 1., 1., y1=.08, cles=[(0, .080, .074), (.07, .150, .094), (.16, .170, .112), (.36, .146, .110), (.60, .110, .090), (.80, .120, .096), (1, .134, .104)])
    # ── long veston ──
    def pv(c):
        c.fond(GRIS); c.bande(.985, 1.1, NUIT)
        for g in (0, 1):
            X = lambda a: 360 - a if g else a; c.forme([(X(8), .60), (X(30), .34), (X(38), .02), (X(74), .02), (X(76), .20), (X(60), .22), (X(66), .30), (X(34), .56)], GRIS2, trait=6)
            c.trait([(X(96), .30), (X(84), .52), (X(88), .72)], 6); c.trait([(X(60), .62), (X(40), .70), (X(22), .66)], 6); c.trait([(X(110), .16), (X(104), .60), (X(112), .98)], 5); c.trait([(X(140), .56), (X(166), .62)], 5.4); c.trait([(X(134), .74), (X(164), .70)], 5.4)
        c.ligne([(180, .04), (180, .98)], 5); c.forme([(56, .37), (82, .35), (82, .385), (56, .405)], VIOLET, trait=4)
        for t in (.66, .82): c.forme(cercle(14, t, 4.2, 12, .016), LAITON, trait=4)
    p.plus(coque('veston', sy - .012, hy + .070, [(0, .092, .080, -.012), (.05, .148, .098, -.010), (.12, .186, .116, -.006), (.22, .190, .124, 0), (.40, .164, .120, 0), (.62, .126, .100, 0), (.80, .132, .106, 0), (1, .152, .122, 0)], [(0, 54), (.10, 44), (.40, 16), (.60, 5), (.80, 5), (1, 10)], .014, pv, ['bassin', 'colonne', 'torse'], n=26, anneaux=15, dur=.06))
    A = [0, 30, 44, 80, 180]; p.col((A, [.080, .088, .098, .100, .092], [.090, .090, .086, .080, .078], [-.060, -.040, .050, .078, .080], [.120, .134, .150, .152, .128], [.124, .124, .116, .112, .118], [-.130, -.120, -.040, -.004, .000]), GRIS, NUIT, a=(30, 330), nom='col_veste', na=26, nt=3, ep=.014)
    def pb(c): c.fond(GRIS); [c.trait([(a, .0), (a + (180 - a) * .05, .5), (a, .96)], 6) for a in (56, 100, 140, 220, 260, 304)]; c.ligne([(180, .0), (180, 1.)], 7); c.bande(.955, 1.1, VIOLET)
    queue = lambda A: -.34 * np.exp(-((np.abs(np.abs(A - 180) - 46)) / 26.) ** 2) - .05
    p.pans('basques', 26, 334, .085, .860, (.158, .126), (.285, .262), pb, VIOLET2, na=28, nt=6, centre=-.03, bas=queue, ep=.012, mou=.62)
    # ceinture à cadenas, trousseau
    p.plus(tuyau('ceinture', [(0, hy + .120, 0), (0, hy + .066, 0)], [(0, .150, .122), (.15, .164, .134), (.85, .170, .140), (1, .160, .130)], NUIT, ['bassin', 'colonne'], n=24, anneaux=4, sq=2.4, net=1, brille=.4)); cadenas(p, (0, hy + .078, .156), .048, 'bassin')
    o = V3(-.150, hy + .064, .095); a = p.chaine('cles', [o, o + [-.010, -.10, .020], o + [-.012, -.27, .026]], 2, 'bassin', raide=55, amorti=4, max=.9, poids=.9); p.plus(tuyau('anneau_cles', [o + [-.006 + math.cos(q) * .012, -.070 + math.sin(q) * .046, .016 + math.cos(q) * .044] for q in np.linspace(0, 2 * math.pi, 13)], [(0, .007, .007), (1, .007, .007)], METAL2, a[0], n=5, anneaux=12, lisse_chemin=1, brille=.8))
    for i, (z, r) in enumerate(((.034, .25), (.012, -.05), (-.012, -.32))): cle(p, o + [-.012 - .012 * i, -.180 + .012 * i, .016 + z * 1.6], .056, a[1], (.15, 0, 1), (0, 1, -r))
    # ── manches : veston à droite ; épaulière et bras de fer à gauche ──
    def pm(c): c.fond(GRIS); plis_manche(c, e=6); c.bande(.955, 1.1, NUIT)
    p.manche('manche', pm, [(0, .056, .062), (.07, .084, .086), (.20, .078, .076), (.44, .058, .058), (.50, .054, .056), (.58, .060, .060), (.85, .062, .062), (1, .072, .072)], cote='D', fin=-.020); p.anneau('poignet', -.040, .022, [(0, .056, .056), (.2, .062, .062), (.85, .062, .062), (1, .048, .048)], VIOLET, cote='D'); p.mains(PEAU, 1.05, tris=1400, cote='D')
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; q = tuyau('epauliere', [a - d * .080 + [0, .020, 0], a + d * .010 + [0, .010, 0], a + d * .110], [(0, .050, .060), (.25, .092, .096), (.65, .100, .102), (1, .094, .096)], lambda c: (c.fond(GRIS), c.bande(.86, 1.1, NUIT), c.trait([(60, .3), (84, .7)], 6), c.trait([(150, .3), (130, .7)], 6)), ['torse', 'epaule_G', 'bras_G'], n=18, anneaux=7, net=.7, dur=.025, bouts=(True, True)); p.plus(q)
    def pf(c): c.fond(METAL); [c.ligne([(-180, t), (180, t)], 5) for t in (.12, .50, .88)]; c.trait([(80, .16), (92, .46)], 5); c.trait([(-20, .56), (10, .84)], 5); [c.forme(cercle(x, .31, 9, 10, .035), METAL2) for x in (-60, 0, 60, 150)]
    p.plus(tuyau('humerus', [a + d * .090, b - d * .030], [(0, .050, .050), (.2, .058, .058), (.48, .050, .050), (.52, .040, .040), (.9, .044, .044), (1, .036, .036)], pf, 'bras_G', n=12, anneaux=7, net=1, brille=.8)); p.plus(boule('coude', b, (.058, .058, .058), METAL2, 'avant_G', n=12, m=8, brille=.8)); p.plus(cone('eperon', b - d * .010 + [.010, .030, -.030], (.55, .55, -.75), .150, .034, METAL, 'avant_G', n=6, brille=.8))
    def pa(c): c.fond(METAL); c.bande(-.1, .10, METAL2); c.bande(.90, 1.1, METAL2); [c.trait([(x, .14), (x + 8, .5), (x, .86)], 6, None, (.6, 1, .6)) for x in (-130, -50, 34, 100, 160)]; c.forme([(66, .24), (110, .24), (102, .60), (88, .70), (74, .60)], VIOLET, trait=5)
    p.plus(tuyau('gantelet', [b + d * .030, w + d * .010], [(0, .044, .044), (.08, .066, .066), (.35, .080, .080), (.70, .066, .066), (.92, .060, .062), (1, .050, .052)], pa, 'avant_G', n=14, anneaux=9, net=.8, brille=.8)); [p.plus(cone('lame', b + (w - b) * t + nz(V3(.75, .60, 0)) * .058, nz(V3(.8, .72, -.10)) - d * .65, l, .026, METAL, 'avant_G', n=5, brille=.8)) for t, l in ((.30, .120), (.52, .100), (.74, .080))]
    m = main_griffue(p, w, d); p.plus(m)
    # ── jambes en pointe, bottines ──
    p.jambes('pantalon', lambda c: (c.fond(NUIT), c.trait([(4, .02), (0, .5), (2, .98)], 4.6, '#6a6088'), c.trait([(-40, .50), (0, .54), (36, .50)], 5, '#6a6088'), c.trait([(130, .5), (176, .54)], 5, '#6a6088')), [(0, .080, .100), (.16, .088, .102), (.42, .070, .080), (.50, .064, .074), (.60, .064, .074), (.85, .044, .054), (1, .036, .044)], bas=.225, n=16, anneaux=14, dx=(.004, .006, .006)); p.hanches(NUIT, .130, .104, plume=0)
    p.souliers('#2b2438', VIOLET, L=.370, l=.062, h=.022, talon=.100, bout=.052, tige=.100, pointe=.55, sq=2.4, dx=.006, vernis=.6); p.tibia('bottine', .400, .150, [(0, .056, .064), (.12, .062, .070), (.5, .050, .058), (1, .050, .062)], lambda c: (c.fond('#2b2438'), c.bande(-.1, .07, VIOLET), [c.ligne([(76, .24 + i * .2), (104, .24 + i * .2)], 6, METAL) for i in range(4)]), dx=(.006, .006), brille=.4)
    k = dict(col=ENCRE); MQ = [dict(f='ligne', p=[(.610, .392), (.690, .368), (.790, .386)], l=.015, m=1, **k), dict(f='rond', p=[.735, .660, .0085], **k)]
    V = dict(peau=PEAU, marques=MQ, oeil=dict(x=.200, y=.530, l=.140, h=.104, iris='#7a4fc0', pupille='#1b1424', rx=.40, ry=.90, repos=.38, queue=-.08, cils=3, vers=0, cerne='#a99cbd', t=.0135), base=dict(c=-.22, w=.95), bouche=dict(y=.795, l=.078, t=.0135))
    return p.fini('Miss Locky', V, epais=1.3)
def main_griffue(p, w, d):
    """Main mécanique : paume, trois grands doigts et un pouce, phalanges à cassures, longues griffes courbes."""
    M = []; n = V3(-d[1], d[0], 0); z = V3(0, 0, 1); s = p.s; q = nz(V3(d)); dos = nz(V3(.766, .643, 0)); M.append(tuyau('paume', [w - q * .010, w + q * .130], [(0, .034, .040), (.25, .040, .066), (.9, .042, .080), (1, .030, .066)], METAL2, 'main_G', n=10, anneaux=5, net=.9, sq=3.4, devant=(0, 0, 1), brille=.8))
    for i, (zz, l) in enumerate(((.064, .92), (.021, 1.05), (-.022, 1.0), (-.064, .86))):
        o = w + q * .118 + z * zz; g = o + q * .080 * l + z * zz * .25 + dos * .018; h = g + q * .085 * l - dos * .012 + z * zz * .10; e = h + q * .135 * l - dos * .055 + z * zz * .10; M += [boule('jointure', o, (.021, .021, .021), METAL2, 'main_G', n=8, m=5, brille=.8, plume=.7), tuyau('phalange', [o, g], [(0, .016, .016), (.3, .022, .022), (1, .017, .017)], METAL, 'doigts_G', n=6, anneaux=3, net=1, brille=.8, plume=.7), tuyau('griffe', [g - q * .012, h, e], [(0, .014, .014), (.12, .024, .022), (.5, .018, .018), (1, .0008, .0008)], METAL, 'doigts_G', n=6, anneaux=7, net=.5, lisse_chemin=1, brille=.9, plume=.7)]
    o = w + q * .045 + z * .058; g = o + q * .055 + z * .058; e = g + q * .130 + z * .010 - dos * .030; M += [tuyau('pouce', [o, g], [(0, .018, .018), (.4, .023, .023), (1, .018, .018)], METAL, 'pouce_G', n=6, anneaux=3, net=1, brille=.8, plume=.7), tuyau('griffe_p', [g - q * .010, (g + e) / 2 + z * .012, e], [(0, .014, .014), (.15, .022, .022), (.5, .016, .016), (1, .0008, .0008)], METAL, 'pouce_G', n=6, anneaux=6, net=.5, lisse_chemin=1, brille=.9, plume=.7)]
    return M
