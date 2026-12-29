"""Simon sous contrôle : tout noir, regard vide (une tache d'encre), frange qui mange un œil, étoile à l'oreille, pull à col montant, sangles croisées, treillis bouffant, bottes à plateforme, hache.
Fabrique : python tapes/outils/perso/simon_controle.py [sortie.glb]   (ateliers communs lus dans requiem/outils)"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils'))
from trait import *
from trait import _cub
ENCRE = '#050406'; NOIR, PEAU, PULL, SANGLE, CEINT, TREIL, BOTTE, SEM = '#0b0a0d', '#c3c2c8', '#34333a', '#121115', '#17161b', '#2c2b31', '#111014', '#0a090c'; ACIER, MANCHE, SANG, SANG2 = '#9a9ba3', '#1d191e', '#3a080e', '#1f070b'

def sang(c, g, n, A, T, k=1., pente=16):
    """Coulures et gouttes sèches, toutes dans le même sens, comme sur le dessin."""
    r = np.random.default_rng(g)
    for _ in range(max(1, n // 5)): a, t = r.uniform(*A), r.uniform(*T); w, h = r.uniform(9, 20), r.uniform(.05, .13); c.forme([(a - w, t), (a, t - h * .5), (a + w * .8, t - h * .1), (a + w, t + h * .6), (a + w * .2, t + h), (a - w * .6, t + h * .5)], SANG2, True, a=.42)
    for i in range(n):
        a, t = r.uniform(*A), r.uniform(*T); l = r.uniform(.03, .10) * k
        if i % 3: c.trait([(a, t), (a + pente * l * 5, t + l * .5), (a + pente * l * 11, t + l)], r.uniform(4, 9), SANG, (.35, 1, .3), a=.86)
        else: c.trait([(a, t), (a + 1.5, t + .012), (a + 3, t + .022)], r.uniform(5, 8), SANG, (.8, 1, .8), a=.9)

def griffes(c, g, n, A, T, col=('#141317', '#141317', '#47464e'), l=(.03, .11), pente=34):
    """Tissu usé : des coups de plume serrés, presque tous dans le même sens."""
    r = np.random.default_rng(400 + g)
    for i in range(n):
        a, t = r.uniform(*A), r.uniform(*T); h = r.uniform(*l); s = r.normal(pente, 16) * h * 6; k = r.uniform(-4, 4); c.trait([(a, t), (a + s * .5 + k, t + h * .5), (a + s, t + h)], r.uniform(1.2, 3.4), col[i % len(col)], (.05, 1, .05), a=r.uniform(.45, .95))

def loft(nom, x0, z0, L, z, w, bas, haut, peint, att, sq=4., n=18, **k):
    """Forme posée le long du pied : sections (largeur, dessous, dessus)."""
    an = np.radians(np.linspace(-180, 180, n + 1)); m = n + 1; vs, us = [], []; e = np.abs(np.cos(an)) ** sq + np.abs(np.sin(an)) ** sq; q = e ** (-1 / sq)
    for i in range(len(z)): hh = (haut[i] - bas[i]) / 2; vs.append(np.stack([x0 + np.sin(an) * q * w[i], bas[i] + hh + np.cos(an) * q * hh, np.full(m, z0 + z[i] * L)], 1)); us.append(np.stack([np.full(m, z[i]), np.linspace(0, 1, m)], 1))
    v, uv = np.concatenate(vs), np.concatenate(us); f = [t for i in range(len(z) - 1) for j in range(n) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))]
    for i in (0, len(z) - 1): k0 = len(v); v = np.vstack([v, v[i * m:i * m + n].mean(0)]); uv = np.vstack([uv, [z[i], .5]]); f += [(k0, i * m + j, i * m + j + 1)[::1 if i == 0 else -1] for j in range(n)]
    return oriente(Morceau(nom, v, f, None, uv, (L, .3), peint, att, a=(0, 1), dur=.02, **k))

def partage(m, col, quoi):
    """Coupe un morceau uni en deux teintes sans toucher aux normales (le contour reste d'un seul tenant)."""
    o = quoi(m.v[m.f].mean(1)); r = []
    for ok, c, x in ((~o, m.peint, ''), (o, col, '_2')):
        i, j = np.unique(m.f[ok], return_inverse=True); r.append(Morceau(m.nom + x, m.v[i], j.reshape(-1, 3), m.n[i], None, None, c, m.att, m.plume, m.brille, dur=m.dur))
    return r

def fabrique():
    s = rig(H=1.54, tete=.315, epaule=.134, hanche=.086, jambe=.495, bras=.212, avant=.205, main=.082, pied=.22, cou=.058); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .154, -.004); R = V3(.170, .158, .163)
    def tp(az, el, r=1.): a, e = math.radians(az), math.radians(el); return Hc + R * r * V3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
    # ── tête ──
    tete = boule('tete', Hc, R, PEAU, 'tete', n=32, m=22, deforme=lambda d: np.stack([1 + .02 * np.exp(-((d[:, 1] + .25) / .35) ** 2), np.where(d[:, 1] < 0, .98, 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    # ── cheveux ──
    def pc(c):
        c.fond(NOIR); c.degrade(.0, .4, '#17161b', .5, 0.)
        for a, e in ((58, 2.4), (92, 3.4), (124, 2.2)): c.trait([(a, .16), (a + (90 - a) * .3, .55), (90 + (a - 90) * .25, .93)], e, '#1f1d24', (.1, 1, .1))
        c.trait([(232, .1), (262, .5), (270, .9)], 4, ENCRE); c.trait([(300, .15), (285, .6), (272, .92)], 3.4, ENCRE)
    M.append(boule('calotte', Hc + [0, .006, -.006], R * [1.08, 1.09, 1.09], NOIR, 'tete', n=28, m=18, deforme=lambda d: 1 - .17 * ss(.0, .16, d[:, 2] - .30 - .62 * np.maximum(d[:, 1], 0) ** 1.4 + .35 * np.maximum(-d[:, 1], 0)) * ss(-1.2, -.6, -np.abs(d[:, 1]))))
    L = lambda nom, P, w, ep=.42, att='tete', n=10, **k: M.append(lame(nom, P, w, ep, ('c', Hc - [0, .02, .02]), pc, att, n=n, **k)); ch = {}
    def os_ch(nom, pts):
        l = []; p = 'tete'
        for i in range(len(pts) - 1): o = f'{nom}{i}'; s.os(o, p, pts[i], pts[i + 1]); p = o; l.append(o)
        ch[nom] = l; return ('chaine', ['tete', *l])
    def pique(nom, P, w, ep=.5, n=10, net=0.): a = os_ch('ch_' + nom, [P[1], P[2], P[3]]); L(nom, P, w, ep, a, n, net=net)
    # trois étages de pointes énormes vers l'arrière, taillées droit
    pique('haut', [tp(-14, 40, 1.19), tp(-30, 78, 1.38), tp(204, 76, 2.12), tp(208, 70, 3.20)], [.018, .142, .092, 0], [.30, .46, .6], 14, .45)
    pique('dos', [tp(180, 60, 1.0), tp(180, 44, 1.38), tp(180, 30, 2.0), tp(180, 24, 2.85)], [.08, .150, .100, 0], .44, 11, .35)
    for g, S in ((1, 'G'), (-1, 'D')):
        pique('sup' + S, [tp(44 * g, 56, 1.0), tp(96 * g, 56, 1.34), tp(118 * g, 42, 2.0), tp(122 * g, 36, 2.95)], [.07, .135, .088, 0], .46, 12, .35)
        pique('mil' + S, [tp(80 * g, 26, .98), tp(108 * g, 16, 1.32), tp(120 * g, 7, 1.92), tp(123 * g, 1, 2.72)], [.06, .125, .080, 0], .46, 11, .35)
        pique('bas' + S, [tp(104 * g, -4, .98), tp(128 * g, -20, 1.24), tp(136 * g, -36, 1.70), tp(138 * g, -43, 2.40)], [.05, .108, .066, 0], .46, 11, .35)
    pique('nuque', [tp(180, 6, 1.), tp(180, -18, 1.30), tp(180, -38, 1.66), tp(180, -47, 2.30)], [.07, .125, .080, 0], .44, 10, .3)
    # rideau sur l'œil droit : des mèches cassées qui descendent jusqu'au menton
    L('voile1', [tp(-20, 82, 1.02), tp(-22, 50, 1.18), tp(-29, 16, 1.215), tp(-31, -18, 1.20), tp(-13, -47, 1.13)], [.045, .064, .058, .034, 0], .30, n=13, net=.45)
    L('voile2', [tp(-50, 74, 1.02), tp(-56, 38, 1.19), tp(-63, 2, 1.245), tp(-62, -30, 1.25), tp(-44, -60, 1.30)], [.045, .070, .062, .040, 0], .36, n=12, net=.45)
    L('voile3', [tp(-80, 60, 1.03), tp(-84, 26, 1.20), tp(-88, -8, 1.27), tp(-82, -38, 1.36), tp(-66, -56, 1.62)], [.045, .072, .066, .042, 0], .38, n=12, net=.45)
    # pointe centrale entre les yeux, puis la frange qui recouvre le haut de l'œil gauche
    L('coin', [tp(8, 82, 1.03), tp(9, 48, 1.20), tp(4, 20, 1.22), tp(0, -13, 1.18)], [.045, .072, .050, 0], .32, net=.4)
    L('fr1', [tp(36, 80, 1.03), tp(33, 48, 1.20), tp(43, 28, 1.225), tp(62, 9, 1.24)], [.045, .066, .046, 0], .32, net=.4)
    L('fr2', [tp(66, 70, 1.03), tp(62, 42, 1.21), tp(74, 26, 1.34), tp(84, 19, 1.86)], [.045, .062, .038, 0], .38, net=.4)
    P = [tp(70, 40, 1.06), tp(80, 12, 1.19), tp(84, -18, 1.28), tp(80, -40, 1.62)]; L('tempe', P, [.045, .066, .046, 0], .40, os_ch('ch_tempe', [P[1], P[2], P[3]]), 11)
    # mèches fines : elles hachent le bord de la silhouette et tombent en pointes
    for i, (a0, e0, a1, e1, r1, w) in enumerate(((52, 30, 74, 8, 1.62, .026), (-62, 34, -80, 14, 1.66, .026), (60, 6, 74, -24, 1.72, .028), (-66, 4, -78, -30, 1.78, .028), (74, -14, 70, -52, 2.02, .030), (-78, -16, -72, -56, 2.10, .030), (118, -30, 122, -62, 2.30, .030), (-118, -30, -122, -62, 2.36, .030))):
        L('fine%d' % i, [tp(a0, e0, 1.02), tp((a0 * 2 + a1) / 3, (e0 * 2 + e1) / 3, 1.24), tp((a0 + a1 * 2) / 3, (e0 + e1 * 2) / 3 - 3, (1.24 + r1) / 2 + .04), tp(a1, e1, r1)], [w * .7, w, w * .62, 0], .5, n=7, net=.5)
    # la touffe cassée du sommet, et l'épi fin juste à côté
    b = tp(24, 58, 1.10); k = 1.12; X, Y = nz((1, 0, -.28)), nz((.04, 1, -.12)); M.append(extrude('touffe', [(x * k, y * k) for x, y in ((-.030, -.030), (.030, -.040), (.098, .044), (.132, .076), (.066, .166), (.013, .112), (.066, .082))], .056, .017, (b, X, Y), lambda c: (c.fond(NOIR), c.trait([(.15, .95), (.45, .62), (.62, .42)], 4, ENCRE), c.trait([(.86, .36), (.66, .2), (.60, .08)], 3.4, ENCRE)), 'tete'))
    L('epi', [tp(20, 66, 1.08), tp(16, 74, 1.24), Hc + [-.022, .236, .034]], [.022, .024, 0], .6)
    # étoile à l'oreille
    o = Hc + [R[0] * 1.10, -.112, .040]; M.append(extrude('etoile', [(0, .046), (.012, .013), (.048, .024), (.019, -.012), (.010, -.070), (-.011, -.016), (-.044, -.006), (-.014, .014)], .014, .004, (o, nz((1, 0, -.55)), (0, 1, 0)), lambda c: (c.fond('#9fa2ae'), c.trait([(.52, .08), (.5, .4), (.5, .9)], 2.4, '#6d6f7c'), c.trait([(.08, .42), (.5, .42), (.94, .28)], 2.4, '#6d6f7c')), 'tete', brille=.8, plume=.7)); M.append(tuyau('anneau', [o + [-.004, .044, .002], o + [-.006, .078, .002]], [(0, .004, .004), (1, .004, .004)], '#9fa2ae', 'tete', n=6, anneaux=2, plume=.4))
    # ── pull à col montant ──
    TK = [(0, .070, .064), (.055, .116, .080), (.13, .138, .094), (.27, .137, .100), (.50, .125, .096), (.74, .124, .098), (.86, .134, .108), (.90, .134, .108), (1, .122, .096)]; yh, yb = sy + .012, hy + .040; T_ = np.array(TK)
    def surf(a, y, e=0.):
        t = (yh - y) / (yh - yb); r = math.radians(a); rx, rz = float(_cub([t], T_[:, 0], T_[:, 1])[0]), float(_cub([t], T_[:, 0], T_[:, 2])[0]); c, q_ = math.cos(r), math.sin(r); q = (abs(c) ** 2.3 + abs(q_) ** 2.3) ** (-1 / 2.3); N = nz(V3(q_ * q / rx, 0, c * q / rz)); return V3(q_ * q * rx, y, c * q * rz - .012 * (1 - t)) + N * e, N
    def pt(c):
        c.fond(PULL); c.degrade(.55, 1., '#1f1e23', 0., .5)
        c.forme([(-190, .885), (190, .885), (190, 1.1), (-190, 1.1)], '#2b2a30'); c.cotes(.895, 1.02, 54, 1.8, pente=1); c.ligne([(-180, .885), (180, .885)], 3.2); c.trait([(-84, .10), (-58, .20), (-30, .24)], 4.6); c.trait([(80, .12), (62, .19), (46, .21)], 4.2); c.trait([(-66, .60), (-20, .53), (22, .57), (58, .52)], 4.6, plein=(.1, 1, .8, .1)); c.trait([(-58, .70), (-28, .77), (4, .74)], 5); c.trait([(66, .66), (38, .76), (12, .80), (-8, .79)], 5, plein=(.2, 1, 1, .1)); c.trait([(-70, .80), (-44, .86), (-22, .85)], 4.4); c.trait([(74, .80), (54, .86), (34, .855)], 4.2)
        for g in (1, -1): c.trait([(g * 100, .24), (g * 95, .55), (g * 100, .98)], 3.6); c.trait([(g * 150, .34), (g * 168, .42), (g * 178, .41)], 4.4); c.trait([(g * 130, .74), (g * 156, .80), (g * 176, .78)], 4.2)
        # accrocs : le tissu a cédé
        for a, t, l in ((-30, .43, 15), (46, .47, 13), (24, .73, 14)): c.forme([(a - l, t), (a, t - .018), (a + l, t + .006), (a + l * .2, t + .022)], '#0e0d11', trait=2.6)
        griffes(c, 1, 210, (-180, 180), (.02, .86)); sang(c, 7, 20, (-85, 80), (.06, .94)); sang(c, 9, 6, (120, 170), (.2, .7))
    M.append(tuyau('pull', [(0, yh, -.012), (0, yb, 0)], TK, pt, ['bassin', 'colonne', 'torse'], n=28, anneaux=16, sq=2.3, net=.35, dur=.05))
    M.append(tuyau('col', [(0, ny + .052, .004), (0, sy - .020, -.010)], [(0, .062, .062), (.08, .074, .074), (.50, .076, .074), (.62, .070, .068), (.74, .078, .073), (1, .088, .078)], lambda c: (c.fond(PULL), c.cotes(.0, .58, 30, 2.2, pente=2), c.ligne([(-180, .60), (180, .60)], 3.4), sang(c, 3, 9, (-70, 60), (.1, .85), 1.6)), ['tete', 'cou', 'torse'], n=18, anneaux=7, net=.4, bouts=(True, False), plume=.8))
    # sangles croisées : elles épousent le torse
    def bandouliere(nom, g, e):
        W = [(38, sy - .034), (14, sy - .100), (-14, sy - .172), (-46, sy - .238), (-84, sy - .276), (-124, sy - .262), (-168, sy - .176), (-206, sy - .094), (-240, sy - .034), (-268, sy - .002), (-296, sy - .008), (-322, sy - .034)]
        q = spline(np.array([[a, y, 0] for a, y in W]), 40); P, N = zip(*(surf(g * a, y, e) for a, y, _ in q)); P, N = np.array(P), np.array(N); up = np.clip((P[:, 1] - (sy - .030)) / .03, 0, 1)[:, None]; N = nz(N * (1 - up * .85) + np.array([0, 1., 0]) * up); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = 34; D = np.stack([np.interp(np.linspace(0, 1, n), u / u[-1], N[:, i]) for i in range(3)], 1)
        M.append(tuyau(nom, P, [(0, .021, .0075), (1, .021, .0075)], lambda c: (c.fond(SANGLE), c.ligne([(-52, 0), (-52, 1)], 1.8, '#25232b'), c.ligne([(52, 0), (52, 1)], 1.8, '#25232b'), sang(c, 21 + g, 3, (-50, 50), (0, .35), .4, 40)), ['bassin', 'colonne', 'torse'], n=8, anneaux=n, sq=5, devant=D, lisse_chemin=1, net=1, feuille='sangle' + nom, dur=.05, plume=.8))
    bandouliere('sangle_b', -1, .004); bandouliere('sangle_a', 1, .012)
    # ── ceinture : passants, boucle carrée, anneau à la hanche ──
    yc = hy + .036; M.append(tuyau('ceinture', [(0, yc + .026, .001), (0, yc - .026, .001)], [(0, .133, .105), (.12, .139, .110), (.88, .141, .112), (1, .136, .107)], lambda c: (c.fond(CEINT), c.ligne([(-180, .17), (180, .17)], 1.8, '#2b2931'), c.ligne([(-180, .83), (180, .83)], 1.8, '#2b2931'), [c.forme([(a - 5, -.1), (a + 5, -.1), (a + 5, 1.1), (a - 5, 1.1)], '#24222a', trait=3) for a in (-152, -118, -76, -40, 40, 76, 118, 152)], sang(c, 5, 6, (-60, 60), (.1, .8), 2)), 'bassin', n=28, anneaux=5, sq=2.4, net=1))
    M.append(extrude('boucle', [(-.027, -.022), (.027, -.022), (.027, .022), (-.027, .022)], .016, .004, ((-.006, yc, .116), (1, 0, .02), (.05, 1, -.02)), lambda c: (c.fond('#a9abb3'), c.trait([(.12, .9), (.35, .45), (.5, .05)], 3.4, SANG), c.trait([(.42, .95), (.6, .5), (.72, .1)], 4.4, SANG), c.trait([(.75, .9), (.86, .55), (.95, .35)], 3., SANG)), 'bassin', brille=.75)); a = math.radians(58)
    M.append(extrude('mousqueton', [(-.018, -.026), (.018, -.026), (.018, .026), (-.018, .026)], .014, .003, ((math.sin(a) * .147, yc + .010, math.cos(a) * .122), (math.cos(a), 0, -math.sin(a)), (0, 1, 0)), lambda c: (c.fond('#4a4952'), c.forme([(.25, .22), (.75, .22), (.75, .78), (.25, .78)], CEINT, trait=3)), 'bassin', brille=.6))
    # ── manches ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    def pm(g):
        def f(c):
            c.fond(PULL)
            for A in (0, 175): c.trait([(A - 50, .50), (A - 8, .46), (A + 26, .50), (A + 54, .48)], 4.6, plein=(.1, 1, .8, .1)); c.trait([(A + 14, .55), (A + 44, .575)], 3.6)
            c.trait([(-60, .13), (-20, .19), (24, .17)], 4.4); c.trait([(80, .16), (98, .25), (92, .36)], 3.8); c.trait([(-30, .74), (12, .77), (48, .74)], 4); c.trait([(130, .72), (158, .77), (178, .75)], 4); c.trait([(-64, .86), (-28, .84)], 3.6)
            griffes(c, 5 + g, 130, (-180, 180), (.02, .90), l=(.02, .07)); c.forme([(28, .60), (52, .585), (60, .61), (40, .628)], '#0e0d11', trait=2.4); sang(c, 31 + g, 18, (-150, 150), (.04, .96), .8)
        return f
    m = tuyau('manche_G', [a - d * .040 + [0, .004, 0], a, b, w - d * .002], [(0, .046, .048), (.10, .060, .060), (.25, .057, .057), (.42, .050, .051), (.50, .045, .047), (.58, .054, .053), (.76, .053, .052), (.90, .050, .048), (1, .038, .037)], pm(0), ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=19, net=.6, dur=.022); r = reflet(m, 'manche_D'); r.peint = pm(5); M += [m, r]
    m = tuyau('poignet_G', [w - d * .016, w + d * .018], [(0, .042, .041), (.2, .044, .043), (.85, .041, .040), (1, .033, .032)], lambda c: (c.fond('#2b2a30'), c.cotes(.1, .95, 18, 2)), 'avant_G', n=16, anneaux=4, net=1); M += [m, reflet(m)]
    # mains nues, les doigts rouges
    for m in mains(s, PEAU, ep=1.30): g = m.nom[-1]; W, D = s.P['main_' + g], (d if g == 'G' else d * [-1, 1, 1]); M += partage(m, '#4a0d14', lambda p: ((p - W) @ D) / s.main + .30 * np.sin(p[:, 2] * 210 + 1.3) + .22 * np.sin(p @ V3(160, 90, 60)) > (1.02 if g == 'D' else 1.16))
    # ── treillis bouffant ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']; yo = .318; JP = np.array([h + [-.004, .062, 0], h + [.008, -.05, .002], k + [.020, .02, .008], [an[0] + .014, yo, .004]]); JK = [(0, .084, .102), (.16, .096, .108), (.42, .098, .102), (.60, .104, .110), (.76, .118, .122), (.88, .124, .124), (.95, .104, .106), (1, .062, .064)]
    def pj(g):
        def f(c):
            c.fond(TREIL)
            for a_, t, r in ((-20, .72, 26), (60, .30, 30), (150, .6, 34), (-120, .35, 30), (-90, .82, 26)): c.forme([(a_ - r, t), (a_ - r * .3, t - .08), (a_ + r * .7, t - .05), (a_ + r, t + .05), (a_ + r * .1, t + .09), (a_ - r * .7, t + .06)], '#3a393f', True, a=.7)
            c.trait([(-52, .12), (-22, .17), (14, .15)], 5); c.trait([(-60, .90), (-24, .74), (6, .70), (30, .80), (40, .90)], 5.4, plein=(.1, 1, 1, 1, .2)); c.trait([(-46, .80), (-18, .87), (14, .90)], 5); c.trait([(-14, .79), (12, .83)], 4); c.trait([(-40, .94), (-6, .97), (24, .95)], 4.4); c.trait([(-38, .44), (-10, .48), (12, .46)], 4.2)
            c.trait([(150, .16), (178, .22)], 4.6); c.trait([(140, .56), (172, .61), (180, .60)], 4.6); c.trait([(-160, .66), (-130, .62)], 4); c.trait([(130, .92), (160, .80), (180, .82)], 5); c.trait([(-180, .88), (-150, .94), (-120, .86)], 4.6); c.ligne([(90, 0), (92, 1)], 3.2)
            griffes(c, 11 + g, 170, (-180, 180), (.02, .90)); sang(c, 51 + g, 11, (-80, 70), (.12, .92), 1.3)
        return f
    m = tuyau('jambe_G', JP, JK, pj(0), ['bassin', 'cuisse_G', 'jambe_G'], n=22, anneaux=22, sq=2.3, net=.55, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .006); r = reflet(m, 'jambe_D'); r.peint = pj(9); M += [m, r]
    M.append(tuyau('hanches', [(0, hy + .046, 0), (0, hy - .066, 0)], [(0, .130, .100), (.45, .144, .110), (.8, .124, .100), (1, .06, .07)], lambda c: (c.fond(TREIL), c.trait([(-46, .50), (-8, .76), (8, .76)], 5), c.ligne([(6, .1), (7, .7)], 3.6), c.trait([(24, .2), (20, .5), (6, .72)], 4), c.forme([(16, .18), (30, .16), (80, .86), (66, .98)], SANGLE, trait=3.4), sang(c, 71, 5, (-50, 40), (.2, .8), 2)), 'bassin', n=24, anneaux=6, sq=2.4, net=.6))
    # poches, posées sur la cuisse : p = (angle, hauteur)
    JF = spline(JP, 60, 0.); JD = np.r_[0, np.cumsum(np.linalg.norm(np.diff(JF, axis=0), axis=1))]; JD /= JD[-1]; JA = np.array(JK)
    def cuisse(g, a_, y, e=0., pench=0.):
        t = float(np.interp(-y, -JF[:, 1], JD)); o = np.array([np.interp(t, JD, JF[:, i]) for i in range(3)]); q = math.radians(a_); r = np.hypot(math.sin(q) * np.interp(t, JA[:, 0], JA[:, 1]), math.cos(q) * np.interp(t, JA[:, 0], JA[:, 2])); D = V3(math.sin(q), 0, math.cos(q)); T = V3(math.cos(q), 0, -math.sin(q)); m_ = V3(g, 1, 1); X = T * m_ * g; Y = nz(V3(0, 1, 0) + D * m_ * pench); return (o + D * (r + e)) * m_, X, Y
    def poche(c, l=.30): c.fond('#313036'); c.ligne([(-.1, l), (1.1, l)], 4); c.ligne([(.14, l), (.14, 1.1)], 3)
    M.append(extrude('poche_G', [(-.050, .072), (.050, .072), (.050, -.050), (.010, -.082), (-.050, -.050)], .038, .009, cuisse(1, 46, .560, -.004, -.10), lambda c: (poche(c), sang(c, 80, 5, (.1, .7), (.3, .8), 1.5, .12), c.forme([(.2, .36), (.95, .36), (.95, .75), (.62, .95), (.2, .74)], SANG2, True, a=.55)), 'cuisse_G'))
    for i, (y, h_) in enumerate(((.640, .038), (.530, .056))): M.append(extrude('poche_D%d' % i, [(-.036, h_), (.036, h_), (.036, -h_), (-.036, -h_)], .036, .008, cuisse(-1, 62, y, -.002, -.06), lambda c: (poche(c, .36), c.forme([(.42, .28), (.58, .28), (.58, .46), (.42, .46)], CEINT, trait=2.6)), 'cuisse_D', feuille='poche_D'))
    # dague dans son étui, à la hanche gauche
    o, X, Y = cuisse(1, 78, hy - .085, .010); Y = nz(Y + X * -.16); X = nz(X + Y * .16); M.append(extrude('etui', [(-.015, .020), (.015, .020), (.014, -.075), (.003, -.120), (-.012, -.075)], .020, .005, (o, X, Y), lambda c: (c.fond(CEINT), c.ligne([(.5, .05), (.5, .85)], 2.4), c.ligne([(-.1, .16), (1.1, .16)], 3)), 'cuisse_G', plume=.7)); M.append(extrude('garde', [(-.030, -.006), (.030, -.006), (.030, .006), (-.030, .006)], .018, .003, (o + Y * .028, X, Y), '#8d8f9b', 'cuisse_G', brille=.6, plume=.6)); M.append(tuyau('fusee', [o + Y * .032, o + Y * .092], [(0, .0085, .0085), (.8, .0085, .0085), (1, .012, .012)], '#241f2b', 'cuisse_G', n=8, anneaux=4, plume=.6))
    # ── bottes ──
    x0, z0, Lo = an[0] + .004, an[2] - .100, .330; l = .068
    def pb_(c):
        c.fond(BOTTE); c.degrade(.0, .3, '#1c1a21', .5, 0.)
        for i in range(6): t = .16 + i * .125; c.ligne([(-24, t), (24, t + .125)], 5.4, '#26242b'); c.ligne([(24, t), (-24, t + .125)], 5.4, '#26242b')
        for g in (1, -1): c.ligne([(g * 30, .1), (g * 32, 1)], 3.4); c.trait([(g * 60, .5), (g * 90, .56), (g * 120, .52)], 4); c.trait([(g * 70, .74), (g * 104, .80), (g * 140, .76)], 4)
    m = tuyau('tige_G', [(x0 + .004, yo + .040, .000), (x0 + .002, .20, -.010), (x0, .096, -.012)], [(0, .054, .056), (.08, .060, .062), (.45, .058, .062), (.80, .060, .068), (1, .062, .076)], pb_, ['jambe_G', 'pied_G'], n=18, anneaux=9, net=.4, dur=.02); M += [m, reflet(m)]
    zt = [.03, .10, .22, .36, .50, .64, .80, .92, .985]; m = loft('empeigne', x0, z0, Lo, zt, np.array([.66, .86, .92, .90, .94, 1., .99, .86, .56]) * l, np.full(9, .060), [.160, .190, .204, .206, .182, .160, .148, .136, .108], lambda c: (c.fond(BOTTE), c.trait([(.62, .30), (.60, .5), (.62, .70)], 4.4), [c.ligne([(.42 + i * .05, .40), (.47 + i * .05, .60)], 5, '#26242b') or c.ligne([(.47 + i * .05, .40), (.42 + i * .05, .60)], 5, '#26242b') for i in range(3)], c.ligne([(-.1, .22), (1.1, .22)], 3.2), c.ligne([(-.1, .78), (1.1, .78)], 3.2), c.forme([(.70, .44), (.95, .46), (.95, .54), (.70, .56)], '#1c1a21', True, a=.6)), ['pied_G', 'orteil_G'], sq=3.2); M += [m, reflet(m)]
    z, bas = [], []; cr = [(0, .16), (.21, .30), (.35, .44), (.49, .58), (.63, .72), (.77, .86), (.91, 1.)]  # semelle à crampons : chaque creux est une vraie encoche
    for i, (p, q) in enumerate(cr):
        z += [p, q]; bas += [0, 0]
        if i < 6: z += [q + .004, cr[i + 1][0] - .004]; bas += [.026, .026]
    z = np.array(z); m = loft('semelle', x0, z0 - .006, Lo + .016, z, np.interp(z, [0, .05, .2, .4, .62, .82, .93, 1], np.array([.70, .92, 1.02, .98, 1.08, 1.08, .95, .66]) * l), np.array(bas), np.full(len(z), .074), lambda c: (c.fond(SEM), c.ligne([(-.1, .30), (1.1, .30)], 3, '#1c1a21'), c.ligne([(-.1, .70), (1.1, .70)], 3, '#1c1a21')), ['pied_G', 'orteil_G'], sq=6., n=16, brille=.15); M += [m, reflet(m)]
    for g, pl in ((1, .0), (-1, .4)):  # nœuds de lacet qui pendent
        O = V3(x0 + .004, yo + .006, .064)
        for P in ([O, O + [g * .034, .014, .014], O + [g * .050, -.026, .016], O + [g * .022, -.030, .012], O], [O, O + [g * .020, -.030, .012], O + [g * (.030 - .01 * pl), -.080, .010]]): m = tuyau('lacet', P, [(0, .0042, .0042), (1, .0048, .0048)], '#26242b', 'jambe_G', n=6, anneaux=9, plume=.4); M += [m, reflet(m)]
    # ── hache, tenue dans la main droite (son propre os) ──
    W, D = s.P['main_D'], d * [-1, 1, 1]; N = V3(math.sin(ANG), -math.cos(ANG), 0); G = W + D * s.main * .98 + N * s.main * .30; q = math.radians(34); T = nz(V3(0, 0, 1) * math.cos(q) + D * math.sin(q)); Y = nz(D - T * (D @ T)); Z = np.cross(T, Y); s.os('hache', 'main_D', G, G + T * .30); A = lambda x, y=0., z=0.: G + T * x + Y * y + Z * z
    M.append(tuyau('manche_hache', [A(-.185, .012), A(-.10, .002), A(.10), A(.30, -.003), A(.425)], [(0, .013, .021), (.08, .0125, .018), (.4, .012, .015), (1, .012, .016)], lambda c: (c.fond(MANCHE), c.trait([(-30, .1), (-10, .4), (-24, .7)], 2.6), c.trait([(40, .3), (20, .6), (34, .9)], 2.6), sang(c, 91, 6, (-120, 120), (.35, .95), .6)), 'hache', n=10, anneaux=10, devant=tuple(Y), plume=.8))
    lm = [(.352, -.034), (.412, -.034), (.414, .030), (.424, .072), (.452, .140), (.468, .168), (.418, .184), (.362, .182), (.312, .160), (.336, .118), (.350, .070), (.354, .030)]
    def pl(c):  # t = 0 au tranchant, 1 côté manche
        c.fond(ACIER); c.degrade(-.02, .55, '#4a1018', .95, 0.); c.forme([(-.1, -.1), (1.1, -.1), (1.1, .05), (.5, .03), (-.1, .10)], '#c9cbd2', True)
        for i in range(12): x = (i - 5.5) / 5.5; c.trait([(.42 + x * .46, .02 + abs(x) * .06), (.42 + x * .30, .26), (.44 + x * .16, .40 + (i % 4) * .06)], 5.4, SANG, (.5, 1, .1))
        c.trait([(.34, .66), (.62, .62)], 3.4); [c.trait([(x, y), (x + .02, y + .03)], 5, SANG, (.8, 1, .8)) for x, y in ((.42, .72), (.52, .86), (.44, .6), (.56, .78))]
    M.append(extrude('fer', lm, .022, .007, (A(0), T, Y), pl, 'hache', brille=.8)); f2 = extrude('fer_dos', lm, .022, .007, (A(0), T, Y), pl, 'hache', brille=.8); f2.v = f2.v - 2 * ((f2.v - A(0)) @ Z)[:, None] * Z; f2.f = f2.f[:, ::-1]; f2.n = norm_l(f2.v, f2.f); M.append(f2); M.append(tuyau('oeillet', [A(.345), A(.432)], [(0, .019, .024), (1, .019, .024)], '#8b8d98', 'hache', n=10, anneaux=2, devant=tuple(Y), net=1, brille=.6))
    # ── visage : le noir descend du front, le menton reste gris ; deux taches d'encre à la place des yeux ; le sang a coulé et séché
    cou = lambda P, l_, a=.92, e=(1, .7, .5, .9, .2), col='#2f070c': dict(f='coulee', p=[list(q) for q in P], l=l_, a=a, e=list(e), col=col)
    marques = [dict(f='degrade', y=[.0, 1.], col=[[0, 'rgba(3,3,4,1)'], [.46, 'rgba(4,4,5,.99)'], [.60, 'rgba(8,8,10,.92)'], [.70, 'rgba(16,16,19,.74)'], [.82, 'rgba(28,28,33,.44)'], [1, 'rgba(36,36,42,.16)']]),
        *[dict(f='ligne', p=[[0, y], [1, y + .001]], col='#000000', l=.0022, a=.16) for y in [.60 + i * .021 for i in range(18)]],
        *[dict(f='rond', p=[.5 + g * .205, .575, .215 * k, .150 * k], col='#020203', a=.26) for g in (1, -1) for k in (1.06, .92)],
        cou([(.585, .655), (.580, .72), (.588, .79), (.583, .88), (.586, .93)], .013), cou([(.640, .680), (.646, .73), (.640, .775), (.643, .80)], .010), cou([(.700, .688), (.694, .77), (.703, .86), (.697, .96), (.700, 1.0)], .016), cou([(.748, .676), (.756, .72), (.750, .77)], .009), cou([(.800, .640), (.806, .72), (.798, .80), (.802, .84)], .012), cou([(.300, .690), (.306, .75), (.300, .80)], .009, .7),
        *[cou([(x, y), (x + dx * .5, y + dy * .45), (x + dx, y + dy)], l_, .8, (.2, 1, .1), '#3d0a10') for x, y, dx, dy, l_ in ((.625, .735, -.030, .060, .006), (.770, .715, .045, .050, .006), (.835, .640, .050, .030, .007))]]
    V_ = dict(trait='#040305', peau=PEAU, fixe=1, oeil=dict(x=.205, y=.565, l=.150, h=.136, iris='#ffffff', pupille='#000000', blanc='#f1f1ec', forme='vide', rx=.2, ry=.4, repos=.72, queue=-.10, iy=-.16, vers=-.05, ombre=0, pli=0, t=.0165), base=dict(c=0, w=1., inc=.06, bas=.24), bouche=dict(x=0, y=.835, l=.052, t=.0085, tirets=1), marques=marques)
    return s, M, dict(nom='Simon', visage=V_, chaines=list(ch.values()), souples={c[0]: dict(raide=150, amorti=9, max=.40) for c in ch.values()}, encre=ENCRE)

if __name__ == '__main__':
    s, M, x = fabrique(); d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', '..', 'res', 'perso', 'simon_controle.glb'); assemble_perso(s, M, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, d, 2048, ENCRE)
