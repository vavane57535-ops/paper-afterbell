"""Fabrique de figurants de la Paper School : une carcasse réglable (taille, corpulence), des hauts, des bas, des coiffures et des accessoires à combiner ; moins de 9 000 triangles pièce."""
from uniformes import *
from ashura import coque
BLANC, SOMBRE, GRIS = '#efe9f5', '#3a3249', '#857d95'
def eleve(nom, H, ampleur=1., peau='#efe8f3', accent='#d9a93c', haut='gilet', bas='pantalon', teinte=SOMBRE, bas_col='#5a5268', coiffure=None, extra=None, visage=None, tete=.342, R=(.178, .168, .168), jambe=.455, epaule=.122, chaussettes=None, cuir='#2b2438', cou=.040, joue=.03, large=1., corps=None):
    """ampleur : corpulence (1 = mince) ; large : largeur du pantalon ; haut : gilet, blazer, cardigan, sweat ; bas : pantalon, short, jupe, jupe_longue ; coiffure(p) et extra(p) ajoutent leurs morceaux ; corps : autres mesures du squelette."""
    k = H / 1.6; A = ampleur; p = Perso(H, tete=tete, R=R, epaule=epaule * (1 + (A - 1) * .35), hanche=.080 * (1 + (A - 1) * .5), jambe=jambe, bras=.215 * k, avant=.200 * k, main=.088 * min(1, k), pied=.185, cou=cou, **(corps or {})); s, ny, hy, sy, d = p.s, p.ny, p.hy, p.sy, p.d; p.accent, p.A = accent, A; p.tete(peau, n=22, m=13, joue=joue); T = sy - hy
    if coiffure: coiffure(p)
    B = [(0, .062, .058), (.06, .106, .078), (.13, .130 + .012 * (A - 1), .090 * A), (.32, .134 * A, .098 * A), (.62, .134 * A ** 1.25, .102 * A ** 1.35), (.86, .138 * A ** 1.15, .104 * A ** 1.2), (1, .138 * A, .100 * A)]; g_ = lambda e: [(u, a + e, b + e) for u, a, b in B]; att = ['bassin', 'colonne', 'torse']
    enc = '#8d83a3' if int(teinte[1:3], 16) < 90 else ENCRE; r0 = (.142 * A ** 1.1 + .006, .106 * A ** 1.2 + .006)
    def pl(c, f=teinte): c.fond(f); c.trait([(-70, .30), (-54, .44)], 5, enc); c.trait([(66, .62), (46, .70)], 5, enc); c.trait([(-60, .74), (-34, .80)], 5, enc); c.trait([(140, .5), (176, .54)], 5, enc)
    # ── hauts ──
    if haut == 'gilet':
        def pg(c): pl(c); c.forme([(-26, -.05), (26, -.05), (0, .28)], BLANC); c.ligne([(-26, -.02), (0, .28), (26, -.02)], 13, accent); c.bande(.90, .935, accent); c.bande(.955, 1.1, nuance(teinte, .7))
        p.buste('gilet', pg, y0=.008, y1=.030, cles=g_(.006), n=20, anneaux=11); p.col_chemise(BLANC); p.cravate(accent, accent, z=.086 * min(1.1, A), L=.13, w=.023, n=6); mc, mf = BLANC, ENCRE
    elif haut in ('blazer', 'cardigan'):
        p.buste('chemise', BLANC, y1=.03, cles=g_(0), n=16, anneaux=8); p.col_chemise(BLANC); O = [(0, 56), (.12, 42), (.45, 20), (.75, 12), (1, 20)] if haut == 'blazer' else [(0, 60), (.12, 48), (.5, 30), (1, 34)]
        def pv(c):
            c.fond(teinte)
            for g in (0, 1):
                X = lambda a: 360 - a if g else a
                if haut == 'blazer': c.forme([(X(14), .56), (X(32), .32), (X(40), .02), (X(70), .02), (X(70), .20), (X(58), .24), (X(36), .50)], nuance(teinte, .72), trait=5, enc=enc)
                else: c.ligne([(X(44), .02), (X(30), .5), (X(36), 1.)], 12, accent)
                c.trait([(X(92), .34), (X(84), .56), (X(90), .78)], 5, enc); c.trait([(X(134), .5), (X(164), .55)], 5, enc)
            c.bande(.95, 1.1, accent); c.ligne([(-10, .95), (370, .95)], 4); c.forme([(62, .36), (84, .35), (84, .46), (73, .49), (62, .47)], accent, trait=4)
        e = .010; p.plus(coque('veste', sy - .006, hy + .035, [(u, a + e, b + e, -.012 if u < .1 else 0) for u, a, b in B[:-1]] + [(1, B[-1][1] + .020, B[-1][2] + .022, 0)], O, .011, pv, att, n=18, anneaux=9, dur=.05)); mc, mf = teinte, enc
        if haut == 'blazer': p.cravate(accent, accent, z=.090, L=.16, w=.023, n=6)
        else: p.plus(noeud('ruban', (0, sy - .034, .098), (1, 0, 0), (0, 1, -.3), (0, .25, 1), .056, 'torse', accent, plume=.8)[:3])
    else:
        def ps(c): pl(c); c.forme([(-40, .64), (40, .64), (52, .86), (-52, .86)], nuance(teinte, .75), trait=5, enc=enc); c.bande(.94, 1.1, nuance(teinte, .7)); c.bande(.36, .44, accent); c.ligne([(-180, .36), (180, .36)], 4); c.ligne([(-180, .44), (180, .44)], 4)
        p.buste('sweat', ps, y0=.010, y1=-.004, cles=[(u, a + .010 + .022 * u, b + .010 + .020 * u) for u, a, b in B], n=20, anneaux=11); p.bourrelet((.100, .096), .004, .026, .032, teinte, ouv=14, pente=-.028, n=8, anneaux=14, nom='col_sweat'); p.plus(boule('capuche', (0, sy - .055, -.118 * A), (.124, .092, .060), pl, 'torse', n=14, m=8)); mc, mf = teinte, enc
    def pm(c): c.fond(mc); plis_manche(c, mf, 4.6); (c.bande(.93, 1.1, accent), c.ligne([(-180, .93), (180, .93)], 4)) if haut != 'gilet' else None
    q = .9 + .1 * A; p.manche('manche', pm, [(0, .044, .046), (.10, .060 * q, .062 * q), (.28, .061 * q, .061 * q), (.46, .054, .054), (.56, .060, .060), (.84, .062, .062), (.95, .060, .060), (1, .046, .046)], n=12, anneaux=10); p.mains(peau, 1.18, tris=1000)
    # ── bas ──
    if bas == 'pantalon': p.jambes('jambe', lambda c: (c.fond(bas_col), plis_jambe(c, e=5)), [(u, a * A ** .7, c * A ** .7) for u, a, c in ((0, .082, .100), (.18, .090, .104), (.44, .080, .092), (.6, .084 * large, .092 * large), (.92, .086 * large ** 1.4, .092 * large ** 1.4), (1, .074 * large, .080 * large))], bas=.125, n=14, anneaux=11)
    elif bas == 'short':
        h0, q0 = s.P['cuisse_G'], s.P['jambe_G']; A7 = A ** .7; m = tuyau('short_G', [h0 + [-.006, .062, 0], h0 + [.008, -.05, .002], V3(q0[0] + .016, q0[1] + .040, h0[2] + .004)], [(0, .082 * A7, .100 * A7), (.4, .098 * A7, .108 * A7), (1, .108 * A7, .116 * A7)], lambda c: (c.fond(bas_col), c.trait([(-40, .3), (0, .4), (36, .32)], 5, '#8d83a3'), c.trait([(130, .3), (176, .36)], 5, '#8d83a3'), c.bande(.88, 1.1, nuance(bas_col, .75)), c.ligne([(-180, .88), (180, .88)], 4)), ['bassin', 'cuisse_G'], n=14, anneaux=7, sq=2.3, net=1, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .006); m.n = norm_l(m.v, m.f); p.plus(m, sym=True)
        p.tibia('genou', s.P['jambe_G'][1] + .10, s.P['jambe_G'][1] - .07, [(0, .052, .056), (.5, .056, .062), (1, .050, .056)], peau, n=12)
    else:
        long = bas == 'jupe_longue'; y1 = .30 * H / 1.7 if long else s.P['jambe_G'][1] - .02; r1 = (.215 * A, .190 * A) if long else (.235 * A, .205 * A); p.jupe(bas_col, nuance(bas_col, .78), .052, y1, r0, r1, NP=10, seg=3, mou=.94, peint=lambda c: (c.bande(.86, .90, accent), c.ligne([(-180, .86), (180, .86)], 3), c.ligne([(-180, .90), (180, .90)], 3))); p.jambes('jambe', '#443b55', [(0, .058, .070), (.2, .062, .070), (.48, .046, .052), (.65, .048, .054), (1, .038, .044)], bas=.10, n=10, anneaux=8)
    if bas in ('pantalon', 'short'): p.hanches(bas_col, .136 * A, .100 * A ** 1.15, plume=0)
    if chaussettes: c1, c2, y0 = chaussettes; p.tibia('chaussette', y0, .085, [(0, .050, .055), (.12, .057, .062), (.5, .053, .058), (1, .046, .052)], lambda c: (c.fond(c1), c.bande(.06, .13, c2), c.bande(.18, .25, c2)), n=12)
    p.souliers(cuir, nuance(cuir, .6) if cuir != '#2b2438' else '#d9d1e2', L=.295 * (.75 + .25 * k), l=.068, h=.034, bout=.088, tige=.112)
    if extra: extra(p)
    return p.fini(nom, visage)
def lunettes(p, r=.066, col='#2f2740', y=-3, ecart=25, carre=2.):
    """Montures : deux cercles (carre > 2 : anguleux), pont et branches."""
    L = []
    for g in (1, -1): o = p.tp(ecart * g, y, 1.09); n = nz((o - p.Hc) * [1, .3, 1]); x = nz(np.cross((0, 1, 0), n)); v = np.cross(n, x); e = 2 / carre; L.append((o, x)); p.plus(tuyau('verre', [o + (x * np.sign(math.cos(q)) * abs(math.cos(q)) ** e + v * np.sign(math.sin(q)) * abs(math.sin(q)) ** e * .92) * r for q in np.linspace(0, 2 * math.pi, 15)], [(0, .0066, .0066), (1, .0066, .0066)], col, 'tete', n=5, anneaux=14, lisse_chemin=1, plume=.35, brille=.5))
    a, b = L[0][0] - L[0][1] * r, L[1][0] + L[1][1] * r; p.plus(tuyau('pont', [a, (a + b) / 2 + [0, .008, .006], b], [(0, .006, .006), (1, .006, .006)], col, 'tete', n=5, anneaux=4, plume=.35)); [p.plus(tuyau('branche', [o + x * g * r, p.tp(92 * g, y + 6, 1.07)], [(0, .006, .006), (1, .006, .006)], col, 'tete', n=5, anneaux=3, plume=.35)) for (o, x), g in zip(L, (1, -1))]
def cartable(p, col, l=.125, h=.125, ep=.110, y=-.200, rabat=None):
    """Cartable d'écolier au dos, bretelles comprises."""
    s, sy = p.s, p.sy; o = V3(0, sy + y, -.100 * p.A ** 1.3 - ep / 2 - .028); k = .025; p.plus(extrude('cartable', [(-l + k, -h), (l - k, -h), (l, -h + k), (l, h - k), (l - k, h), (-l + k, h), (-l, h - k), (-l, -h + k)], ep, .016, (o, (-1, 0, 0), (0, 1, 0)), lambda c: (c.fond(col), c.forme([(.02, -.05), (.98, -.05), (.94, .56), (.06, .56)], rabat or nuance(col, .8), trait=6), [c.forme([(x - .05, .46), (x + .05, .46), (x + .05, .70), (x - .05, .70)], p.accent, trait=5) for x in (.27, .73)]), 'torse'))
    for g in (1, -1): p.plus(tuyau('bretelle', [V3(.076 * g, sy - .020, -.118), V3(.084 * g, sy + .034, -.026), V3(.092 * g, sy - .014, .080 * p.A), V3(.108 * g * p.A ** .5, sy - .130, .108 * p.A), V3(.132 * g * p.A, sy - .235, .050)], [(0, .008, .017), (1, .008, .015)], col, 'torse', n=6, anneaux=10, lisse_chemin=1, sq=4, devant=(1, 0, 0), plume=.7))
