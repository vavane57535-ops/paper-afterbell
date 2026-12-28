"""Yiero (5 m), démon originel : masque long à six yeux, cornes en lyre, douze bras dont deux joints en prière, un œil dans la poitrine, robe de vide qui finit en tentacules."""
from grands import *
from alice_vraie import tentacule_peint
N0, N1, N2, PLI, ROUGE, VIF, CLAIR = '#0c0813', '#150e20', '#20142e', '#56182c', '#b5121e', '#ff2e22', '#fff0c8'
OEIL = dict(blanc='#c01018', iris='#ff3424', pup='#14040a', trait='#0c0813', vif=CLAIR)
def fabrique():
    s = rig(H=2.60, tete=.40, epaule=.165, hanche=.085, jambe=.43, bras=.52, avant=.56, main=.170, pied=.20, cou=.30); M = []; S = Souples(s); ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .205, .020); R = V3(.170, .240, .160); tp = crane(Hc, R)
    po = peint_oeil(OEIL['iris'], OEIL['blanc'], OEIL['pup'], OEIL['trait'], OEIL['vif'], 'fente', .30, CLAIR, .16)
    def oeil(c, de, w, h, att, inc=0., q=.2, n=10, haut=(0, 1, 0), lueur=.8, bombe=.38): M.append(oeil3d('oeil', c, de, w, h, po, att, q, haut, bombe, inc, lueur, 1.5, n))
    # ── tête : long masque ──
    t = boule('tete', Hc, R, N0, 'tete', n=30, m=20, lueur=.55, deforme=lambda d: np.stack([1 - .42 * np.maximum(-d[:, 1], 0) ** 1.35 + .06 * np.maximum(d[:, 1], 0), 1 + .16 * np.maximum(-d[:, 1], 0), 1 + .12 * np.maximum(d[:, 2], 0) * np.maximum(-d[:, 1], 0)], 1), plume=1.6); t.face = (2.3, Hc[1] + R[1], R[1] * 2.1); M.append(t)
    for az, el, w, h, inc in ((25, 21, .056, .037, 24), (24, 42, .044, .030, 30)):
        for g in (1, -1): c = tp(az * g, el, 1.0); oeil(c, nz(c - Hc + V3(0, 0, .10)), w, h, 'tete', inc * g)
    # cou : pile de vertèbres rougies
    M.append(tuyau('cou', [(0, ny + .08, -.02), (0, ny - .08, -.01), (0, sy - .08, -.014)], [(0, .062, .060), *[(i / 9, .056 + .010 * (i % 2), .054 + .010 * (i % 2)) for i in range(1, 9)], (1, .088, .076)], lambda c: (c.fond(N1), *[c.ligne([(-180, i / 9), (180, i / 9)], 6, PLI) for i in (2, 4, 6, 8)], *[c.trait([(-30, i / 9), (0, i / 9 + .02), (30, i / 9)], 8, ROUGE, (.05, 1, .05)) for i in (2, 4, 6, 8)]), ['tete', 'cou', 'torse'], n=10, anneaux=11, plume=1.6))
    # ── cornes en lyre, à andouillers ──
    pc = lambda c: (c.fond(N1), c.forme([(50, -.02), (120, -.02), (100, .9), (70, .9)], N2, True), *[c.ligne([(-180, .08 + i * .075), (180, .10 + i * .075)], 5.5 - i * .3, PLI) for i in range(9)], c.degrade(.60, 1., VIF, 0, 1))
    Pc = [tp(62, 56, .84), V3(.225, ny + .575, -.03), V3(.42, ny + .76, -.06), V3(.52, ny + 1.02, -.12), V3(.42, ny + 1.32, -.12), V3(.30, ny + 1.54, -.04)]; M += deux(tuyau('corne_G', Pc, [(0, .062, .056), (.25, .062, .054), (.6, .040, .036), (.85, .020, .018), (1, .001, .001)], pc, 'tete', n=9, anneaux=19, lisse_chemin=1, feuille='corne', plume=1.7, lueur=.25))
    for A, B, C, r in ((V3(.40, ny + .74, -.055), V3(.58, ny + .74, -.02), V3(.74, ny + .90, .02), .034), (V3(.515, ny + 1.00, -.12), V3(.66, ny + 1.06, -.12), V3(.78, ny + 1.26, -.10), .028), (V3(.24, ny + .600, -.03), V3(.215, ny + .73, .03), V3(.145, ny + .90, .05), .026)): M += deux(tuyau('andouiller_G', [A, B, C], [(0, r, r), (.5, r * .7, r * .7), (1, .001, .001)], lambda c: (c.fond(N1), c.degrade(.40, 1., VIF, 0, 1)), 'tete', n=6, anneaux=7, lisse_chemin=1, feuille='epine', plume=1.6, lueur=.25))
    # crinière de lames, raide, vers l'arrière et le bas : pas des cheveux, des épines
    pe = lambda c: (c.fond(N1), c.trait([(66, .02), (74, .4), (86, .85)], 9, PLI, (.2, 1, .1)), c.trait([(116, .05), (106, .45), (96, .8)], 7, PLI, (.1, 1, .1)), c.degrade(.70, 1., ROUGE, 0, 1))
    for i, (az, el, L_, up) in enumerate(((180, 40, .62, .20), (150, 26, .62, .06), (-150, 26, .62, .06), (126, 6, .58, .10), (-126, 6, .58, .10), (180, 0, .66, -.16), (110, -18, .46, -.14), (-110, -18, .46, -.14))): o = tp(az, el, .80); d_ = nz((o - Hc) * [1.2, .3, 1] + V3(0, up, 0)); M.append(lame('lame', [o, o + d_ * L_ * .35 + [0, -.015, 0], o + d_ * L_ * .72 + [0, -.01, 0], o + d_ * L_ + [0, .07, 0]], [.066, .078, .044, 0], .34, (0, 1, .3) if abs(az) > 140 else (0, .2, 1), pe, 'tete', n=9, c=6, dos=.8, feuille='lame', plume=1.7))
    # ── buste : cage d'os rouges, un grand œil au milieu ──
    def pb(c):
        c.fond(N0)
        for g in (1, -1):
            for i, y in enumerate((.17, .245, .32, .395, .47, .545)): L_ = 104 - i * 7; c.trait([(g * (24 - i), y + .035), (g * 46, y - .018), (g * 80, y + .006), (g * L_, y + .05)], 15 - i * 1.3, ROUGE, (.35, 1, .8, .1)); c.trait([(g * (26 - i), y + .032), (g * 46, y - .020), (g * 74, y + .000)], 4.5, VIF, (.1, 1, .05))
            c.trait([(g * 150, .10), (g * 158, .5), (g * 150, .98)], 8, PLI); c.trait([(g * 60, .66), (g * 40, .82), (g * 52, 1.)], 8, PLI)
        c.trait([(0, .50), (4, .62), (-3, .74), (2, .90)], 12, ROUGE, (.3, 1, .7, .1))
    M.append(tuyau('buste', [(0, sy + .020, -.014), (0, sy - .20, .008), (0, sy - .50, .000), (0, sy - .76, .004), (0, hy + .04, .0)], [(0, .068, .062), (.05, .150, .088), (.13, .196, .122), (.30, .178, .136), (.48, .128, .108), (.64, .086, .076), (.78, .078, .070), (.90, .104, .088), (1, .130, .104)], pb, ['bassin', 'colonne', 'torse'], n=22, anneaux=19, sq=2.15, net=.12, dur=.08, plume=1.8, lueur=.35))
    y_ = sy - .235; M.append(oeil3d('oeilc', (0, y_, .148), (0, .05, 1), .092, .068, peint_oeil('#ff7a3a', '#c91418', '#14040a', N0, CLAIR, 'fente', .32, CLAIR, .10), 'torse', 0., (0, 1, 0), .42, 0, .9, 1.7, 16))
    # épines du dos
    for i in range(9): u = i / 8; y = sy - .02 - u * .80; h_ = .30 * (1 - .55 * abs(u - .28)); o = V3(0, y, -.085); M.append(tuyau('vertebre', [o, o + [0, .05, -h_ * .55], o + [0, .18, -h_]], [(0, .046, .040), (.45, .026, .022), (1, .001, .001)], lambda c: (c.fond(N1), c.degrade(.40, 1., VIF, 0, 1)), 'torse' if u < .45 else 'colonne', n=5, anneaux=4, lisse_chemin=1, feuille='epine', plume=1.5, lueur=.25))
    # ── les bras ──
    def pbr(c):
        c.fond(N0)
        for q in (([(70, .06), (84, .20), (66, .40)]), ([(-80, .10), (-94, .28), (-78, .44)]), ([(74, .54), (88, .72), (72, .92)]), ([(-84, .56), (-70, .74), (-84, .94)]), ([(170, .1), (184, .3), (168, .46)])): c.trait(q, 9, PLI, (.1, 1, .1))
        for k, y in enumerate((.10, .20, .30, .60, .70, .80)): c.trait([(-26, y), (0, y + .025), (26, y)], 8, ROUGE, (.05, 1, .05))
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; dv = V3(0, 0, 1)
    M += deux(tuyau('bras_G', [a, b, w + d * .02], [(0, .078, .074), (.18, .064, .060), (.40, .044, .042), (.485, .060, .062), (.56, .052, .050), (.80, .038, .036), (1, .040, .038)], pbr, ['epaule_G', 'bras_G', 'avant_G'], n=10, anneaux=13, net=.1, dur=.05, lueur=.35, plume=1.8))
    M += griffes(s, N0, VIF, L=1.70, r=1.05, G=1.30, n=6, plume=1.6, lueur=.18, ouvre=1.4, brille=.4, anneaux=6)
    for k, (x, q) in enumerate(((-.01, .30), (.08, .24), (.16, .16))): o = a + d * x + V3(0, .05, -.01); M += deux(tuyau(f'epaule{k}_G', [o - [0, .03, 0], o + [.05, q * .5, -.04], o + [.15, q, -.12]], [(0, .046, .040), (.45, .028, .022), (1, .001, .001)], lambda c: (c.fond(N1), c.degrade(.45, 1., VIF, 0, 1)), ['epaule_G', 'bras_G'], n=6, anneaux=5, lisse_chemin=1, feuille='epine', plume=1.6, lueur=.25))
    # nom : épaule, coude, poignet, direction, paume, rayon, main, longueur des doigts
    B_ = (('bras2_', (.11, sy - .04, -.08), (.66, sy + .36, -.32), (1.02, sy + 1.06, .02), (.10, .9, .35), (-.35, -.2, .9), .054, .190, 1.7), ('bras3_', (.12, sy - .20, -.09), (.92, sy - .02, -.40), (1.70, sy + .48, .06), (.65, .45, .55), (-.45, .05, .9), .056, .195, 1.7), ('bras4_', (.12, sy - .36, -.09), (1.02, sy - .54, -.40), (1.86, sy - .42, .16), (.75, -.15, .60), (-.4, .1, .9), .054, .190, 1.7), ('bras5_', (.10, sy - .56, -.07), (.96, sy - .30, -.52), (1.34, .575, -.12), (.32, -.55, .75), (-.1, -1., -.3), .054, .190, 1.5), ('bras6_', (.12, sy - .30, .06), (.46, sy - .86, .20), (.074, sy - .76, .50), (-.02, .97, .25), (-1., 0, .0), .036, .120, 1.35))
    for nom, A, K, W, D, N, r, m, L_ in B_:
        for g, X in ((1, 'G'), (-1, 'D')):
            e = V3(g, 1, 1); pri = nom == 'bras6_'; k = 1. if g > 0 or pri else {'bras2_': .90, 'bras3_': .96, 'bras4_': 1.04, 'bras5_': .94}[nom]; dy = 0 if g > 0 or pri or nom == 'bras5_' else {'bras2_': -.16, 'bras3_': .16, 'bras4_': -.18}[nom]
            K_, W__ = V3(*K) * [g * k, 1, 1] + V3(0, dy * .5, 0), V3(*W) * [g * k, 1, 1] + V3(0, dy, 0); mm_, l = bras_libre(s, nom + X, 'torse' if nom != 'bras5_' else 'colonne', V3(*A) * e, K_, W__, V3(*D) * e, V3(*N) * e, r, m, pbr, N0, VIF, nos=(2, 2), n=7, anneaux=10, plume=1.8, lueur=.18, feuille='bras_sup', dur=.05, main=dict(ouvre=.25 if pri else 1.5, anneaux=4), L=L_, G=.9 if pri else 1.25); M += mm_; S.ajoute(l, 60 if pri or nom == 'bras5_' else 32, 5, .22 if pri else .38, .08)
            if not pri:
                D_ = nz(V3(*D) * e); N_ = nz(V3(*N) * e - D_ * (D_ @ (V3(*N) * e))); oeil(W__ + D_ * m * .46 + N_ * m * .20, N_, m * .27, m * .19, l[-1], 0, .1, 9, D_)
                T_ = nz(K_ - V3(*A) * e); F_ = nz(dv - T_ * T_[2]); oeil(V3(*A) * e + (K_ - V3(*A) * e) * .62 + F_ * r * .92, F_, .058, .034, l[1], 0, .15, 8, np.cross(F_, T_))
    # ── robe de vide : l'encre coule, des yeux s'y ouvrent ──
    y0 = hy + .12
    def robe(A, T): q = np.radians(A); f = .5 - .5 * np.cos(q); dent = 1 - tri((A - 6) / 36.); y = y0 + (.02 - y0) * T + (.24 * (1 - dent)) * T ** 4 + .11 * (1 - tri(A / 18.)) * (1 - T) ** 9; r = .118 + (.50 + .22 * f) * T ** 1.5 + .13 * dent * T ** 5 + .035 * (dent - .5) * T; return np.stack([np.sin(q) * r * 1.14, y, np.cos(q) * r - .10 * f * T], -1)
    J = []
    for i, (q, pere, g) in enumerate(((24, 'cuisse_G', '_G'), (72, 'cuisse_G', '_G'), (118, 'bassin', '_G'), (160, 'bassin', '_G'), (-160, 'bassin', '_D'), (-118, 'bassin', '_D'), (-72, 'cuisse_D', '_D'), (-24, 'cuisse_D', '_D'))): l = chaine_os(s, f'ro{i}', pere, [np.asarray(robe(np.array(q % 360.), np.array(t))) for t in (.18, .45, .72, .98)], 3, g); J += l; S.ajoute(l, 40, 6, .45, .7)
    YR = [(-52, .60, 15, .040), (34, .66, 17, .046), (-14, .80, 13, .034), (76, .52, 13, .036), (-96, .74, 15, .040), (112, .76, 15, .040), (152, .56, 13, .036), (-150, .62, 15, .040), (4, .44, 11, .030)]
    def pr(c):
        c.fond(N0); c.degrade(.70, 1.02, '#3c0a16', 0, 1)
        for i in range(20): q = -180 + i * 18 + 6; c.trait([(q, .03), (q + (4 if i % 2 else -4), .45), (q + (2 if i % 3 else -5), .92)], 11 if i % 2 else 7, PLI, (.1, 1, .7, .1))
        for i in range(10): q = -180 + i * 36 + 24; z = [(q, .98), (q - 4, .90), (q + 3, .82), (q - 1, .72 - .05 * (i % 2))]; c.ligne(z, 9, ROUGE)
        c.ligne([(q, .985) for q in range(-180, 181, 6)], 12, VIF)
    M += nappe('robe', robe, -180, 180, 60, 8, .014, pr, ['bassin', 'colonne', *J], '#240812', ferme=True, dur=.09, dens=.62, lueur=.25, plume=1.9)
    for A, t_, w_, h_ in YR:
        p0, p1, p2 = [np.asarray(robe(np.array(float(A) + x), np.array(t_ + y))) for x, y in ((0, 0), (2, 0), (0, .02))]; n_ = nz(np.cross(p1 - p0, p0 - p2)); n_ = n_ if n_ @ (p0 * [1, 0, 1]) > 0 else -n_; oeil(p0 + n_ * .016, n_, w_ * .0056, h_ * 1.35, ['bassin', *J], (A * 7) % 21 - 10, .15, 9)
    # ── tentacules au sol ──
    pt = tentacule_peint(N1, ROUGE, PLI, 9)
    for i, (az, L_, r, h_) in enumerate(((14, .98, .070, .30), (-32, .90, .074, .16), (58, 1.06, .080, .14), (-78, 1.10, .080, .34), (100, 1.10, .078, .40), (-122, 1.06, .076, .16), (146, 1.10, .080, .14), (-168, 1.16, .080, .36))):
        q = math.radians(az); u = V3(math.sin(q), 0, math.cos(q)); v = V3(math.cos(q), 0, -math.sin(q)) * (1 if i % 2 else -1); o = V3(0, .30, 0) + u * .30; P = spirale([o, o + u * L_ * .30 + [0, -.18, 0], o + u * L_ * .62 + v * .10 + [0, -.235, 0], o + u * L_ * .92 + v * .24 + [0, -.18, 0]], o + u * L_ * 1.06 + v * .16 + [0, h_ - .06, 0], .13, -.35, .80); l = S.chaine(f'te{i}', 'bassin', P, 5, 46, 5, .4, .05); M.append(corde('tent', P, [r, r * 1.05, r * .92, r * .74, r * .54, r * .34, .004], pt, ['bassin', *l], n=7, anneaux=15, fin=1.5, devant=(0, 1, .1), feuille='tentacule', plume=1.8, brille=.08, dur=.05))
    marq = [dict(f='ligne', p=[(.5, .06), (.5, .18), (.485, .26)], col=ROUGE, l=.014), *[dict(f='ligne', p=[(.5 + g * .30, .66), (.5 + g * .24, .72), (.5 + g * .25, .80)], col=ROUGE, l=.012) for g in (1, -1)]]
    V_ = dict(trait=VIF, peau=N0, oeil=dict(x=.180, y=.560, l=.138, h=.125, t=.0150, blanc='#6e0812', iris='#ff3a22', pupille='#14040a', forme='fente', rx=.42, ry=.90, repos=.66, queue=-.26, iy=-.02, vers=.0, cils=0, lueur=CLAIR, ombre=0), base=dict(c=1.5, w=1.8, bas=.12, inc=.40, o=.34), bouche=dict(y=.765, l=.150, t=.0190, crocs=1.7, fond='#8a0e16', langue=VIF, dents=CLAIR), marques=marq)
    ys = [0, hy - .1, hy + .25, sy - .45, sy, sy + .20, ny + .04, ny + .5, 9]
    def voute(p): z = np.interp(p[:, 1], ys, [0, .02, -.03, -.10, .03, .14, .20, .20, .20]); q = np.clip(1 - (np.abs(p[:, 0]) - .4) / .5, .25, 1); return np.stack([0 * z, 0 * z, z * q], 1)
    tord(s, M, voute); agrandis(s, M, 5. / 2.6); return s, M, dict(nom='Yiero', visage=V_, chaines=S.ch, souples=S.so, encre=PLI, contour='#e2452e', taille=5.)
if __name__ == '__main__': s, M, x = fabrique(); print(sum(len(m.f) for m in M), len(s.n), s.hy, s.sy, s.ny, compte(M)[:24])
