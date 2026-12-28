"""Ashura, d'après sa planche : peau noire absolue, yeux en demi-lune, épines à pointes blanches, sweat violet au losange, veste ouverte à bandes, casque au cou, mains bandées, jogging très large, chaussures-rollers L.R.S."""
from trait import *
from lysia import Libre, chaine_os, le_long
from usayuko import mains_dessin, bandage
ENCRE = '#f1edf6'; NOIR, PEAU, VIOLET, VIOLET2, PLI, BLANC, GRIS, GRISF, MOUSSE, MARQUE = '#19171f', '#070609', '#825ad0', '#5c3ba6', '#47307f', '#f6f3fa', '#c4cad0', '#8d8a96', '#26242e', '#676072'
def facette(m):
    """Facettes franches : un plan, un ton."""
    t = m.v[m.f]; n = nz(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); m.uv = m.uv[m.f].reshape(-1, 2) if m.uv is not None else None; m.v = t.reshape(-1, 3); m.n = np.repeat(n, 3, 0); m.f = np.arange(len(m.v)).reshape(-1, 3); return m
def coupe(nom, st, x0, z0, L, l, peint, att, sq=7., n=16, **k):
    """Volume taillé le long du pied : st = [(z, demi-largeur, y bas, y haut[, resserrement du haut])], z de 0 (talon) à 1 (pointe)."""
    an = np.linspace(-180, 180, n + 1); r = np.radians(an); c, sn = np.cos(r), np.sin(r); q = (np.abs(c) ** sq + np.abs(sn) ** sq) ** (-1 / sq); vs, us, f, m = [], [], [], n + 1
    for z, w, a, b, *g in st: g = g[0] if g else 1.; Y = c * q; vs.append(np.stack([x0 + sn * q * w * l * (1 + (g - 1) * (Y + 1) / 2), a + (Y + 1) / 2 * (b - a), np.full(m, z0 + z * L)], 1)); us.append(np.stack([np.full(m, z), (an + 180) / 360], 1))
    v, uv = np.concatenate(vs), np.concatenate(us)
    for i in range(len(st) - 1):
        for j in range(n): f += [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1)]
    for i in (0, len(st) - 1): k0 = len(v); v = np.vstack([v, v[i * m:i * m + n].mean(0)]); uv = np.vstack([uv, [st[i][0], .5]]); f += [(k0, i * m + j, i * m + j + 1)[::1 if i == 0 else -1] for j in range(n)]
    return facette(oriente(Morceau(nom, v, f, None, uv, (L, 2 * l + .2), peint, att, a=(0, 1), dur=.02, **k)))
def coque(nom, y0, y1, cles, ouv, e, peint, att, n=26, anneaux=12, sq=2.4, net=.5, **k):
    """Vêtement ouvert devant, avec épaisseur. a : 0 → 360 (180 = dos)."""
    c = np.array([list(q) + [0] * (4 - len(q)) for q in cles], float); u = np.unique(np.round(np.r_[np.linspace(0, 1, anneaux), c[:, 0]], 4)); g = lambda i: np.interp(u, c[:, 0], c[:, i]) * net + _cubique(u, c[:, 0], c[:, i]) * (1 - net); A, B, Z = g(1), g(2), g(3); O = np.interp(u, *np.array(ouv, float).T); vs, us, f, m = [], [], [], 2 * (n + 1)
    for i in range(len(u)):
        th = np.linspace(O[i], 360 - O[i], n + 1); r = np.radians(th); cs, sn = np.cos(r), np.sin(r); q = (np.abs(cs) ** sq + np.abs(sn) ** sq) ** (-1 / sq); y = np.full(n + 1, y0 + (y1 - y0) * u[i]); ext = np.stack([sn * q * (A[i] + e), y, cs * q * (B[i] + e) + Z[i]], 1); inn = np.stack([sn * q * (A[i] - .004), y, cs * q * (B[i] - .004) + Z[i]], 1); w = np.stack([th / 360, np.full(n + 1, u[i])], 1); vs += [ext, inn[::-1]]; us += [w, w[::-1]]
    v, uv = np.concatenate(vs), np.concatenate(us)
    for i in range(len(u) - 1):
        for j in range(m): a, b, d, h = i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m; f += [(a, b, d), (a, d, h)]
    for i, s_ in ((0, -1), (len(u) - 1, 1)):
        for j in range(n): a, b = i * m + j, i * m + m - 1 - j; f += [t[::s_] for t in ((a, a + 1, b - 1), (a, b - 1, b))]
    mm = Morceau(nom, v, f, None, uv, (2 * np.pi * np.sqrt((A ** 2 + B ** 2) / 2).max(), abs(y1 - y0)), peint, att, a=(0, 360), **k); a, b, c_ = [mm.v[mm.f[:, i]] for i in range(3)]; o = V3(0, 0, 0)
    ex = np.arange(len(mm.f)) < 2 * n; no = np.cross(b - a, c_ - a)[ex]; ce = ((a + b + c_) / 3)[ex]
    if (no[:, 0] * ce[:, 0] + no[:, 2] * ce[:, 2]).sum() < 0: mm.f = mm.f[:, ::-1]
    mm.n = norm_l(mm.v, mm.f); return mm
def _cubique(x, xs, ys):
    from scipy.interpolate import PchipInterpolator; return PchipInterpolator(xs, ys)(x)
def doublure(m, t0, col='#0b0a0f', serre=.955):
    """Intérieur sombre d'un vêtement ouvert : reprise des derniers anneaux, retournée et resserrée."""
    t = m.uv[:, 1]; g = m.f[(t[m.f] > t0).all(1)]; k = np.unique(g); q = np.zeros(len(m.v), int); q[k] = np.arange(len(k)); v = m.v[k].copy(); T = np.round(t[k], 4)
    for u in np.unique(T): i = T == u; c = v[i].mean(0); v[i] = c + (v[i] - c) * [serre, 1, serre]
    f = q[g][:, ::-1]; return Morceau('doublure', v, f, norm_l(v, f), None, None, col, m.att, plume=0, dur=.03)
def losange(c, a, t, h, clip=None):
    """Emblème : hexagones emboîtés (h : demi-hauteur en m)."""
    A, T = 360 / c.larg, 1 / c.haut
    for k, col in ((1., '#2e0854'), (.735, '#ffffff'), (.46, '#9083e0'), (.235, '#050407')): c.forme([(a + x * h * k * .84 * A, t - y * h * k * T) for x, y in ((0, 1.), (1, .48), (.98, -.50), (.02, -1.), (-1, -.48), (-.98, .50))], col)
def fabrique():
    s = rig(H=1.60, tete=.298, epaule=.126, hanche=.086, jambe=.492, bras=.215, avant=.195, main=.094, pied=.19, cou=.062); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .146, 0); R = V3(.160, .147, .151); chs = []; sou = {}
    def tp(az, el, r=1.): a, e = math.radians(az), math.radians(el); return Hc + R * r * V3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
    # ── tête ──
    tete = boule('tete', Hc, R, PEAU, 'tete', n=32, m=22, plume=.75, deforme=lambda d: np.stack([1 + .03 * np.exp(-((d[:, 1] + .25) / .35) ** 2), np.where(d[:, 1] < 0, .97, 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    M.append(tuyau('cou', [(0, ny + .04, -.01), (0, sy - .05, -.012)], [(0, .05, .048), (1, .056, .05)], PEAU, ['tete', 'cou', 'torse'], n=12, anneaux=4, plume=0))
    # ── épines à pointe blanche : peu de mèches, larges à la base, droites et pointues ──
    def pe(c): c.fond('#08070a'); c.degrade(.46, 1., BLANC, 0., .75); c.degrade(.66, .98, BLANC, 0., .9)
    def pf(c): c.fond('#08070a'); c.degrade(.40, 1., BLANC, 0., .7); c.degrade(.62, .98, BLANC, 0., .85); [c.trait([(a, .06), (a, .5), (a, .97)], 5, BLANC, (.4, 1, 1)) for a in (3, 177)]
    M.append(boule('calotte', Hc + [0, .008, -.008], R * [1.10, 1.11, 1.12], '#08070a', 'tete', n=24, m=16, plume=.7, deforme=lambda d: 1 - .19 * ss(.0, .16, d[:, 2] - .30 - .62 * np.maximum(d[:, 1], 0) ** 1.4 + .35 * np.maximum(-d[:, 1], 0))))
    q_ = lambda *p: Hc + R * V3(*p)
    def L(nom, P, w, ep=.36, i0=None, n=9, p=pe, plume=.8, c=8):
        att = 'tete'
        if i0 is not None: a = chaine_os(s, 'ep_' + nom, P[i0:]); chs.append(a); sou[a[0]] = dict(raide=190, amorti=10, max=.35); att = ('chaine', ['tete', *a])
        M.append(lame(nom, P, w, ep, ('c', Hc - [0, .02, .02]), p, att, n=n, feuille='epine' if p is pe else 'frange', plume=plume, c=c))
    def E(nom, a, b, c, w, sym=1, ch=1, ep=.36):
        """Épine : racine a, ventre b, pointe c (en rayons de tête) ; bout droit."""
        for g in ((1, -1) if sym else (1,)):
            A, B, C = [q_(p[0] * g, p[1], p[2]) for p in (a, b, c)]; L(nom + (('g' if g > 0 else 'd') if sym else ''), [A, B, B + (C - B) * .5, C], [w * .60, w, w * .60, .0006], ep, 1 if ch else None, 11)
    E('haut', (.30, .92, .20), (.86, 1.02, -.42), (1.62, 1.42, -1.18), .098)
    E('mil', (.62, .62, -.05), (1.10, .48, -.46), (2.02, .52, -1.12), .098)
    E('bas', (.74, .12, -.18), (1.08, -.12, -.52), (1.74, -.46, -1.10), .082)
    E('nuque', (.55, -.2, -.5), (.78, -.55, -.74), (1.12, -1.16, -1.16), .066, ch=0)
    E('temp', (.80, .42, .30), (1.10, .10, .20), (1.52, -.20, -.06), .056, ch=0)
    E('patte', (.90, .02, .28), (1.05, -.36, .22), (1.20, -.86, .16), .042, ch=0)
    E('crete', (0, .95, .20), (0, 1.16, -.52), (.06, 1.50, -1.72), .112, 0)
    E('dos', (0, .70, -.55), (0, .56, -1.12), (.50, -.04, -1.90), .118, 0)
    E('col', (0, .05, -.85), (0, -.36, -1.14), (0, -.88, -1.86), .100, 0)
    E('cr1', (-.12, .92, .42), (-.42, 1.16, .14), (-.74, 1.74, -.18), .068, 0, 0, .42)
    E('cr2', (.22, .94, .36), (.56, 1.12, .10), (1.10, 1.62, -.24), .074, 0, 0, .42)
    E('cr3', (-.46, .80, .30), (-.84, .86, .04), (-1.42, 1.12, -.26), .066, 0, 0, .42)
    # frange : pointe centrale, balayage relevé à sa gauche, mèches à sa droite
    L('fr3', [tp(-24, 70, 1.05), tp(-36, 46, 1.20), tp(-50, 26, 1.25), tp(-70, 6, 1.36)], [.045, .066, .046, .0006], .32, p=pf, n=11)
    L('fr4', [tp(-52, 58, 1.05), tp(-66, 38, 1.20), tp(-78, 26, 1.30), tp(-92, 22, 1.62)], [.045, .060, .038, .0006], .34, p=pf, n=11)
    L('fr2', [tp(2, 72, 1.07), tp(20, 54, 1.22), tp(38, 37, 1.28), tp(50, 32, 1.40), tp(60, 33, 1.82)], [.045, .066, .060, .034, .0006], .32, n=13, p=pf)
    L('fr1', [tp(-12, 72, 1.07), tp(-10, 50, 1.22), tp(-4, 26, 1.24), tp(3, -6, 1.16)], [.036, .054, .040, .0006], .32, p=pf, n=11)
    # ── sweat ──
    def ps(c):
        c.fond(VIOLET); losange(c, 0, .395, .088)
        c.trait([(-30, .12), (-10, .17), (4, .13)], 4, PLI); c.trait([(28, .10), (10, .16)], 4, PLI); c.trait([(-6, .19), (8, .20)], 3.4, PLI); c.trait([(-24, .84), (-8, .92)], 4, PLI); c.trait([(26, .80), (18, .90)], 4, PLI)
        c.trait([(150, .5), (180, .56)], 4, PLI); c.bande(.93, 1.1, VIOLET2); c.ligne([(-180, .93), (180, .93)], 3, PLI)
    B = [(0, .078, .070), (.06, .116, .084), (.13, .138, .096), (.30, .142, .104), (.70, .138, .106), (.93, .142, .110), (1, .134, .102)]
    M.append(tuyau('sweat', [(0, sy - .004, -.010), (0, hy + .048, 0)], B, ps, ['bassin', 'colonne', 'torse'], n=26, anneaux=14, sq=2.45, net=.5, dur=.05, plume=.6, bouts=(True, True)))
    # capuche : bourrelet autour du cou, masse dans le dos
    def pcap(c): c.fond(VIOLET); c.trait([(-150, .40), (-176, .60)], 4, PLI); c.trait([(150, .40), (176, .60)], 4, PLI); c.trait([(-120, .30), (-134, .52), (-160, .66)], 4.4, PLI); c.trait([(120, .30), (134, .52), (160, .66)], 4.4, PLI); c.trait([(-96, .42), (-108, .58)], 4, PLI); c.trait([(96, .42), (108, .58)], 4, PLI); c.trait([(170, .24), (178, .44)], 3.6, PLI)
    M.append(boule('capuche', (0, sy + .004, -.088), (.186, .094, .098), pcap, ['torse', 'cou'], n=22, m=13, plume=.6, dur=.02, deforme=lambda d: np.stack([1 - .20 * np.maximum(-d[:, 1], 0), np.ones(len(d)), np.ones(len(d))], 1)))
    P = [(math.sin(a) * (.122 - .016 * max(0, math.cos(a))), sy + .010 + .026 * (1 - math.cos(a)) / 2 - .052 * max(0, math.cos(a)) ** 2.5, math.cos(a) * .092 - .012) for a in np.radians(np.linspace(6, 354, 24))]
    M.append(tuyau('bourrelet', P, [(0, .016, .024), (.08, .028, .034), (.25, .046, .050), (.5, .046, .050), (.75, .046, .050), (.92, .028, .034), (1, .016, .024)], lambda c: (c.fond(VIOLET), [c.trait([(x, q), (x + 34, q + .05)], 4, PLI) for x, q in ((10, .10), (-40, .15), (30, .22), (-20, .30), (20, .68), (-36, .76), (8, .84), (40, .90))]), ['cou', 'torse'], n=10, anneaux=24, devant=(0, 1, 0), lisse_chemin=1, dur=.02, plume=.6))
    M.append(tuyau('gorge', [(0, ny + .018, -.008), (0, sy - .010, -.008)], [(0, .074, .070), (1, .086, .080)], VIOLET2, ['cou', 'torse'], n=14, anneaux=2, net=1, plume=0, dur=.02))
    # ── casque autour du cou ──
    A = [V3(math.sin(q) * .160, sy + .040 + .006 * math.cos(q), math.cos(q) * .138 - .014) for q in np.radians(np.linspace(68, 292, 15))]; M.append(tuyau('arceau', A, [(0, .011, .016), (.5, .013, .021), (1, .011, .016)], GRIS, 'cou', n=8, anneaux=15, sq=4, devant=(0, 1, 0), lisse_chemin=1, brille=.5, plume=.5))
    ax = nz(V3(.95, .02, .32)); o = V3(.122, sy + .026, .074)
    def pco(c): c.fond(GRIS); c.ligne([(-180, .30), (180, .30)], 3, '#55525f'); c.bande(-.1, .16, MOUSSE); c.ligne([(-180, .74), (180, .74)], 2.6, '#7b7884'); c.trait([(30, .80), (60, .90), (100, .82)], 4, '#7b7884')
    m = tuyau('oreillette', [o - ax * .034, o + ax * .036], [(0, .034, .046), (.10, .044, .058), (.28, .046, .060), (.32, .052, .066), (.60, .052, .066), (.70, .044, .058), (.90, .040, .054), (1, .030, .044)], pco, 'cou', n=18, anneaux=9, net=1, devant=(0, 1, 0), brille=.5, plume=.5); M += [m, reflet(m)]
    m = tuyau('mousse', [o - ax * .046, o - ax * .024], [(0, .030, .042), (.3, .040, .054), (1, .042, .056)], MOUSSE, 'cou', n=14, anneaux=3, net=1, devant=(0, 1, 0), plume=.5); M += [m, reflet(m)]
    m = tuyau('creux', [o - ax * .050, o - ax * .044], [(0, .015, .026), (1, .016, .027)], '#0d0c12', 'cou', n=10, anneaux=2, net=1, devant=(0, 1, 0), plume=0); M += [m, reflet(m)]
    # ── veste ouverte ──
    def pv(c):
        c.fond(NOIR); lig = lambda P, e=4.6, pl=(.35, 1, .5): c.trait(P, e, BLANC, pl, lisse=False)
        for g in (0, 1):
            X = lambda a: 360 - a if g else a
            c.forme([(X(80), -.05), (X(86), -.05), (X(86), .2), (X(80), .2)], BLANC); c.forme([(X(94), -.05), (X(100), -.05), (X(100), .2), (X(94), .2)], BLANC)
            lig([(X(61), .20), (X(63), .36), (X(60), .52), (X(66), .60)]); lig([(X(60), .54), (X(61), .74), (X(58), .98)], 4.2); lig([(X(48), .70), (X(45), .78), (X(38), .84)], 4.6, (.3, 1, .6)); lig([(X(120), .52), (X(134), .60), (X(128), .74)], 4)
        lig([(180, .10), (176, .40), (181, .72), (178, .98)], 3.4); lig([(146, .16), (160, .22)], 4); lig([(214, .16), (200, .22)], 4)
    M.append(coque('veste', sy - .008, hy + .022, [(0, .088, .076, -.012), (.055, .126, .092, -.010), (.12, .148, .104, -.006), (.30, .152, .112, 0), (.72, .152, .116, 0), (1, .166, .128, .002)], [(0, 58), (.10, 44), (.24, 30), (.6, 27), (1, 34)], .010, pv, ['bassin', 'colonne', 'torse'], n=26, anneaux=12, dur=.05, plume=.8))
    # ── manches ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; P = [a - d * .052 + [0, .002, 0], a, b, w - d * .008]
    def pm(c):
        c.fond(NOIR); z = [(0, 0), (.20, 2), (.44, -3), (.50, -10), (.56, 3), (.80, -2), (1, 1)]
        for k in (-13, 13): c.forme([(90 + k + q - 7, t) for t, q in z] + [(90 + k + q + 7, t) for t, q in z[::-1]], BLANC)
        lig = lambda P, e=4.4, pl=(.3, 1, .4): c.trait(P, e, BLANC, pl, lisse=False)
        for A in (0, 180, -180): lig([(A - 40, .46), (A - 8, .50), (A + 22, .46)]); lig([(A - 26, .56), (A + 6, .60)], 3.8); lig([(A - 50, .30), (A - 30, .38)], 3.8); lig([(A - 14, .82), (A + 12, .90)], 3.8)
    m = tuyau('manche_G', P, [(0, .046, .050), (.10, .066, .066), (.28, .066, .066), (.45, .058, .060), (.55, .064, .064), (.80, .074, .078), (1, .084, .088)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=16, net=.75, dur=.022, plume=.8); M += [m, reflet(m)]
    m = tuyau('revers_G', [w - d * .030, w + d * .022], [(0, .070, .074), (.5, .078, .082), (.92, .078, .082), (1, .060, .064)], lambda c: (c.fond(VIOLET), c.bande(.965, 1.1, '#2b1a55'), c.trait([(-40, .3), (-30, .8)], 3, PLI), c.trait([(40, .3), (30, .8)], 3, PLI)), 'avant_G', n=18, anneaux=5, net=1, plume=.6); M += [m, reflet(m)]
    M += mains_dessin(s, bandage('#f3f0f7', '#6d6878'), ep=1.35, tris=2400, plume=.5)
    # ── jogging ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pp(c):
        c.fond(NOIR); z = [(0, 0), (.12, 4), (.40, -2), (.47, 5), (.52, -3), (.74, 2), (.83, 8), (.90, -2), (1.05, 3)]
        for k_ in (-10, 10): c.forme([(92 + k_ + q - 5.4, t) for t, q in z] + [(92 + k_ + q + 5.4, t) for t, q in z[::-1]], BLANC)
        lig = lambda P, e=5, pl=(.3, 1, .4): c.trait(P, e, BLANC, pl, lisse=False)
        lig([(-52, .30), (-46, .44), (-56, .54)]); lig([(-58, .56), (-52, .70), (-30, .80)]); lig([(-34, .90), (-20, .80), (8, .78)], 4.6); lig([(16, .92), (30, .84)], 4.4); lig([(20, .46), (38, .52), (30, .60)], 4.4); lig([(150, .44), (176, .50)], 4.4); lig([(-150, .60), (-164, .72), (-140, .84)], 4.6); lig([(140, .78), (166, .86)], 4.4)
    m = tuyau('jambe_G', [h + [-.012, .036, 0], h + [.006, -.06, .002], k + [.018, 0, .006], an + [.026, .062, .010]], [(0, .074, .104), (.10, .098, .118), (.34, .102, .116), (.47, .100, .112), (.52, .108, .120), (.74, .122, .136), (.84, .130, .144), (.93, .136, .142), (1, .140, .142)], pp, ['bassin', 'cuisse_G', 'jambe_G'], n=22, anneaux=20, sq=2.3, net=.75, dur=.03, plume=.8, bouts=(True, False)); m.v[:, 0] = np.maximum(m.v[:, 0], .006); k_ = 1 - ss(an[1] + .06, an[1] + .26, m.v[:, 1]); m.v[:, 1] += k_ * (.058 * ss(-.02, .13, m.v[:, 2] - an[2]) - .018 * ss(.02, .13, an[2] - m.v[:, 2])); db = doublure(m, .66); M += [m, reflet(m), db, reflet(db)]
    M.append(tuyau('hanches', [(0, hy + .072, 0), (0, hy - .062, 0)], [(0, .124, .098), (.4, .140, .110), (.75, .138, .108), (1, .06, .07)], lambda c: (c.fond(NOIR), c.trait([(0, .44), (1, .7), (-2, 1)], 4.4, BLANC, (.4, 1, .6)), c.ligne([(0, .72), (12, .70)], 4, BLANC)), 'bassin', n=24, anneaux=6, sq=2.4, net=.6, plume=.8))
    for i, (x, l1) in enumerate(((-.030, .092), (.026, .128))):  # cordons à embout
        o = V3(x, hy + .034, .116); Q = [o, o + [.004, -l1 * .5, .014], o + [-.002, -l1, .012]]; a_ = chaine_os(s, f'cordon{i}_', Q, 'bassin'); chs.append(a_); sou[a_[0]] = dict(raide=60, amorti=5, max=.8, poids=.8); M.append(tuyau('cordon', Q, [(0, .0042, .0042), (1, .0042, .0042)], BLANC, ('chaine', a_), n=6, anneaux=6, plume=.3)); M.append(boule('embout', Q[-1] + [0, -.004, 0], .0085, BLANC, a_[-1], n=8, m=6, plume=.3)); M.append(boule('oeillet', o, (.012, .006, .006), BLANC, 'bassin', n=8, m=5, plume=.3))
    # ── chaussures-rollers L.R.S. ──
    Ls, l = .350, .090; o = s.P['pied_G']; x0, z0 = o[0] + .012, o[2] - Ls * .30
    def pse(c):
        c.fond(BLANC); G = '#a8a3b4'
        for S in (0, 1):  # dessous strié, cerné d'un liseré, en trapèze sous la pointe
            Y = lambda y: 1 - y if S else y; T = lambda e: [(.05 - e * .02, Y(-.02)), (.05 - e * .02, Y(.094 + e * .012)), (.78, Y(.094 + e * .012)), (.90 + e * .02, Y(.062 + e * .016)), (.90 + e * .02, Y(-.02))]
            c.forme(T(1.), '#cfc9de'); c.forme(T(0.), GRISF, trait=3, enc='#6a6675'); [c.ligne([(z, Y(-.02)), (z, Y(.090 - max(0, z - .78) * .27))], 2.6, '#6a6675') for z in np.arange(.09, .90, .040)]
        for y in (.018, .982): [c.ligne([(z, y), (z + .24, y)], 6, '#4c4957') for z in (.15, .63)]
        for z in (.18, .74): c.ligne([(z, .13), (z + (.02 if z < .5 else .03), .40)], 3, G); c.ligne([(z, .87), (z + (.02 if z < .5 else .03), .60)], 3, G)
    SO = [(0, .60, .034, .076), (.05, .78, .020, .070), (.18, .97, .0, .050), (.46, .98, .0, .047), (.72, 1., .0, .048), (.79, .98, .0, .086), (.865, .80, .036, .122), (.95, .56, .086, .130), (1., .42, .112, .126)]
    PM = [coupe('semelle', SO, x0, z0, Ls, l, pse, ['pied_G', 'orteil_G'], plume=.5)]
    PM.append(coupe('bande', [(.020, .62, .044, .102), (.17, .88, .030, .078), (.45, .91, .030, .074), (.74, .90, .030, .074)], x0, z0, Ls, l, lambda c: (c.fond(VIOLET), c.ligne([(0, .40), (1, .40)], 2.4, PLI), c.ligne([(0, .60), (1, .60)], 2.4, PLI)), ['pied_G', 'orteil_G'], plume=.4))
    PM.append(coupe('tige', [(.045, .52, .070, .186, .9), (.13, .74, .060, .160, .92), (.24, .78, .060, .176, .84), (.38, .80, .060, .166, .74), (.55, .80, .060, .140, .70), (.70, .80, .055, .114, .70), (.78, .78, .050, .092, .70)], x0, z0, Ls, l, '#0c0b10', ['pied_G', 'orteil_G'], sq=4., plume=.7))
    PM.append(tuyau('cheville', [(x0, .235, o[2] + .004), (x0, .120, o[2] + .010)], [(0, .052, .056), (1, .062, .072)], '#0c0b10', ['jambe_G', 'pied_G'], n=12, anneaux=3, net=1, plume=.5))
    t1, t0 = V3(x0, .150, z0 + Ls * .445), V3(x0, .222, z0 + Ls * .335); ay = nz(t0 - t1); lt = np.linalg.norm(t0 - t1) / 2; PM.append(extrude('langue', [(-.034, -lt), (.034, -lt), (.040, lt * .7), (.028, lt), (-.028, lt), (-.040, lt * .7)], .024, .007, ((t0 + t1) / 2, (1, 0, 0), ay), lambda c: (c.fond(VIOLET), c.trait([(.12, .12), (.5, .06), (.88, .12)], 3, PLI)), 'pied_G', plume=.4))
    for i, (z, y, wx) in enumerate(((.47, .160, .064), (.565, .146, .068), (.66, .130, .072), (.745, .116, .070))):  # gros laçage : barres blanches retombantes
        c0 = V3(x0, y, z0 + z * Ls); P = [c0 + [-wx, -.034, -.004], c0 + [-wx * .82, -.008, 0], c0 + [0, .006, .002], c0 + [wx * .82, -.008, 0], c0 + [wx, -.034, -.004]]; PM.append(tuyau('lacet', P, [(0, .005, .006), (.16, .0165, .013), (.5, .0145, .012), (.84, .0165, .013), (1, .005, .006)], BLANC, ['pied_G', 'orteil_G'], n=8, anneaux=11, lisse_chemin=.6, net=.4, plume=.35, dur=.02))
    # roues escamotées dans la semelle : descendre l'os roues_X de 34 mm pour les sortir
    for c, S in ((1, 'G'), (-1, 'D')): s.os('roues_' + S, 'pied_' + S, V3(c * x0, .036, z0 + Ls * .47), V3(c * x0, .036, z0 + Ls * .55))
    for z in (.27, .72): PM.append(tuyau('roue', [(x0 - .014, .036, z0 + z * Ls), (x0 + .014, .036, z0 + z * Ls)], [(0, .026, .026), (.15, .034, .034), (.85, .034, .034), (1, .026, .026)], lambda c: (c.fond('#2b2933'), [c.ligne([(-180 + i * 30, .1), (-165 + i * 30, .9)], 2.4, '#5d5968') for i in range(12)]), 'roues_G', n=14, anneaux=4, net=1, plume=0))
    M += PM + [reflet(m) for m in PM]
    MQ = [dict(f='poly', p=[(.728, .560), (.856, .560), (.862, .66), (.835, .77), (.775, .87), (.690, .955), (.635, .985), (.655, .93), (.705, .82), (.732, .70)], col=MARQUE, m=1)] + [dict(f='ligne', p=[(.655 + i * .008, .612 + i * .013), (.74, .642 + i * .012), (.835 - i * .010, .606 + i * .014)], col='#a7a1b3', l=.0035, m=1) for i in range(3)]
    V_ = dict(trait=BLANC, peau=PEAU, marques=MQ, oeil=dict(x=.238, y=.478, l=.148, h=.142, blanc='#ffffff', iris='#ffffff', pupille='#ffffff', plein=1, rx=.3, ry=.6, repos=.09, queue=.27, inc=-.10, t=.008, pli=0, ombre=0, bas=[.4, 1, 1, 1, .4]), base=dict(c=.05, w=1.), bouche=dict(y=.800, l=.036, t=.013, fond='#1b1624', langue='#4a3b62'))
    return s, M, dict(nom='Ashura', visage=V_, chaines=chs, souples=sou, encre=ENCRE, contour='#ddd6e8', roues=dict(os=['roues_G', 'roues_D'], sortie=.034))
