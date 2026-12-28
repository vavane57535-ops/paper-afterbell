"""Trousse « nuit » : provisions, objets d'enquête, le collier d'Alice, portes, cachettes et bizarreries."""
from nuit_outils import *
from scipy.spatial import cKDTree
q_ = np.random.default_rng
def en_l(F, a, b, r, n=8, mat='bois', col='#5a4434', seg=.09, bouts=True):
    """Cylindre subdivisé en longueur, pour que l'usure se voie."""
    a, b = A3(*a), A3(*b); k = max(2, int(np.linalg.norm(b - a) / seg)); r = np.linspace(*r, k + 1) if isinstance(r, tuple) else r; s = Forme(); s.tube([a + (b - a) * t for t in np.linspace(0, 1, k + 1)], r, n, mat, '#ffffff', bouts); return F.brut(s.V[0], s.N[0], s.U[0], s.F[0], mat, col(s.V[0], s.N[0]) if callable(col) else col)
def planche(F, c, t, col='#6a5442', r=None, graine=0, casse=0, mat='bois', clous=0):
    """Planche irrégulière dans le sens x ; casse : bout droit éclaté."""
    q = q_(graine); L, h, e = t; n = max(3, int(L / .22)); X = np.linspace(-L / 2, L / 2, n + 1); dy = q.uniform(-.006, .006, (2, n + 1)); hx = [(x, -h / 2 + a) for x, a in zip(X, dy[0])]; k = 5 if casse else 0; hd = [(L / 2 + q.uniform(-.02, casse) * (1 if i % 2 else -.3), -h / 2 + h * (i + 1) / (k + 1)) for i in range(k)]; P = hx + hd + [(x, h / 2 + a) for x, a in zip(X[::-1], dy[1])]; C_ = use(col, 6, .22, nuance(col, .4), .15, graine)
    with F.la(c, r):
        P2, T, (B,) = decoupe(P, (), .16, .3); m = len(P2); V = np.concatenate([np.c_[P2, np.full(m, e / 2)], np.c_[P2, np.full(m, -e / 2)]]); i = B; j = np.roll(B, -1); pose(F, V, np.concatenate([T, T[:, ::-1] + m, np.c_[i, i + m, j + m], np.c_[i, j + m, j]]), mat, lambda p, n: C_(p * [.4, 3, 3], n), angle=30); [F.cyl((s * (L / 2 - .05), y, e / 2 - .002), (s * (L / 2 - .05), y, e / 2 + .003), .006, n=6, mat='metal', col=ROUILLE) for s in (-1, 1)[:clous] for y in (-h * .22, h * .22)]
    return F
# ── provisions ──
@obj('pile')
def pile():
    F = Forme()
    for x, z, a, c in ((-.012, .012, 8, '#8a6a2a'), (.004, .052, -14, '#8a6a2a')):
        with F.la((x, .017, z), (0, a, 0)): F.cyl((-.031, 0, 0), (.012, 0, 0), .0168, n=16, mat='metal', col='#1c1b1f'); F.cyl((.012, 0, 0), (.029, 0, 0), .0168, n=16, mat='metal', col=c); F.cyl((.029, 0, 0), (.0305, 0, 0), .0150, n=14, mat='metal', col='#a9a69e'); F.cyl((.0305, 0, 0), (.034, 0, 0), .0055, n=10, mat='metal', col='#c2bfb6'); [F.quad((-.022 + d, .0175 * math.cos(b), .0175 * math.sin(b)), (.006 + d, .0175 * math.cos(b), .0175 * math.sin(b)), (.006 + d, .0175 * math.cos(b - .5), .0175 * math.sin(b - .5)), (-.022 + d, .0175 * math.cos(b - .5), .0175 * math.sin(b - .5)), 'uni', '#c9bf9c') for d, b in ((0, .9),)]; tache(F, lambda P: np.stack([P[:, 0], .0170 * np.cos(P[:, 1]), .0170 * np.sin(P[:, 1])], 1), (.024, .4), (.005, .4), (0, 1, .3), ('#9aa58a', '#5a6a52'), 'uni', 3, 9, .0004)
    c = use('#a08558', 40, .2, '#5a4630', .2, 1); V = [(-.050, .001, -.012), (.044, .001, -.012), (.044, .001, -.055), (-.050, .001, -.055), (-.050, .048, -.058), (.040, .050, -.060), (.010, .040, -.059), (-.012, .056, -.062), (-.052, .001, .030), (-.052, .030, -.030), (.046, .001, .010), (.046, .024, -.036), (.0, .001, .036), (-.03, .004, .043), (.03, .003, .024)]; pose(F, V, [(0, 1, 2), (0, 2, 3), (3, 2, 5), (3, 5, 6), (3, 6, 7), (3, 7, 4), (0, 3, 4), (0, 4, 9), (0, 9, 8), (1, 11, 2), (2, 11, 5), (1, 10, 11), (0, 8, 13), (0, 13, 12), (0, 12, 1), (1, 12, 14), (1, 14, 10)], 'papier', c, angle=20); [ruban(F, lambda P: np.stack([P[:, 0], P[:, 1], -.0575 + 0 * P[:, 0]], 1), [(-.038, y), (.030, y + .002)], w, (0, 0, 1), k, 'uni', .0016) for y, w, k in ((.030, .011, '#7a2418'), (.013, .004, '#3a332a'))]; return F
@obj('fusee')
def fusee():
    F = Forme(); R_c = '#8a1d18'; f = lambda P: np.stack([P[:, 0], .019 + .0186 * np.sin(P[:, 1]), .0186 * np.cos(P[:, 1])], 1)
    en_l(F, (-.13, .019, 0), (.085, .019, 0), .0185, 14, 'papier', use(R_c, 30, .22, '#4a100d', .2), .04); F.cyl((.085, .019, 0), (.128, .019, 0), .0205, .0205, 14, 'plastique', '#b5a98a', biseau=.003); F.cyl((.128, .019, 0), (.136, .019, 0), .012, n=10, mat='uni', col='#2a1a14'); F.cyl((-.142, .019, 0), (-.128, .019, 0), .0195, n=14, mat='metal', col='#6d6a64', biseau=.002); [ruban(F, f, [(x, .1), (x, 1.0), (x, 1.9), (x, 2.8)], w, (0, 1, 0), c, 'uni', .0006, .5) for x, w, c in ((-.10, .004, '#d8cfb0'), (.06, .004, '#d8cfb0'))]; [ruban(F, f, [(x, 1.15), (x + l, 1.15 + d)], .0035, (0, 1, 0), '#d8cfb0', 'uni', .0006) for x, l, d in ((-.08, .05, 0), (-.08, .035, .3), (-.02, .05, 0), (-.02, .06, .3))]; tache(F, f, (-.04, 1.9), (.03, .5), (0, 1, .2), ('#2c1512', '#1a0d0b'), 'papier', 4, 11, .0005); F.tube([(-.142, .019, 0), (-.155, .016, .01), (-.150, .004, .03), (-.12, .003, .042)], .0016, 4, 'tissu', '#cfc6b0'); anneau(F, [(-.108 + math.cos(a) * .012, .003, .045 + math.sin(a) * .012) for a in np.linspace(0, 6.283, 13)], .0014, 4, 'metal', '#8d8a84'); return F
@obj('soin')
def soin():
    F = Forme(); rouleau(F, (-.075, .030, .01), (-.005, .030, .022), .030, 'tissu', '#a0967f', '#6f664f'); V = [(-.072, .003, .035), (-.004, .003, .046), (-.010, .002, .085), (-.078, .002, .074), (-.018, .006, .12), (-.082, .004, .105)]; pose(F, V, [(0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5)][::1], 'tissu', '#a0967f', angle=60); tache(F, plan_y(.0065), (-.045, .085), (.012, .010), (0, 1, 0), ('#6a1d15', '#3f0f0b'), 'tissu', 2, 10, .001)
    F.tour((.045, 0, -.01), [(.0, .0), (.024, 0), (.026, .004), (.026, .060), (.022, .070), (.012, .076), (.012, .084)], 16, 'glace', '#4a2412'); F.cyl((.045, .080, -.01), (.045, .098, -.01), .015, n=14, mat='plastique', col='#1f1d22', biseau=.002); f = lambda P: np.stack([.045 + .0264 * np.sin(P[:, 0]), P[:, 1], -.01 + .0264 * np.cos(P[:, 0])], 1); P, T, _ = decoupe([(-1.3, .012), (1.3, .012), (1.3, .054), (-1.3, .054)], (), .5, .4); pose(F, f(P), T, 'papier', '#b8ad90', angle=80); [ruban(F, f, l, w, (0, 0, 1), '#8a1d18', 'uni', .0006, .3) for l, w in (([(-.35, .036), (.35, .036)], .006), ([(0, .026), (0, .046)], .0065))]; ruban(F, f, [(-.9, .019), (.9, .019)], .002, (0, 0, 1), '#3a332a', 'uni', .0006, .3); return F
def _feuille(F, V, T, lignes, col='#b3a684', graine=0, encre_='#2a2420', w=.0018):
    c = use(col, 22, .12, '#6a553a', .25, graine); pose(F, V, T, 'uni', c, angle=20); return F
@obj('carte_pliee')
def carte_pliee():
    """Carte de la vallée, à demi dépliée."""
    F = Forme(); L, H, n, m = .30, .21, 6, 2; h = lambda i, j: .003 + .014 * (i % 2) * (1 - .25 * j) + .004 * (j == 1); V = np.array([(-L / 2 + L * i / n, h(i, j), -H / 2 + H * j / m) for i in range(n + 1) for j in range(m + 1)]); T = [t for i in range(n) for j in range(m) for a in ((i * (m + 1) + j),) for t in ((a, a + 1, a + m + 2), (a, a + m + 2, a + m + 1))]; pose(F, V, T, 'uni', use('#877b5a', 14, .13, '#5f4d33', .22, 4), angle=12)
    def f(P): i = np.clip((P[:, 0] + L / 2) / L * n, 0, n - 1e-6); a = i.astype(int); t = i - a; j = np.clip((P[:, 1] + H / 2) / H * m, 0, m - 1e-6); b = j.astype(int); u = j - b; g = lambda x, y: np.vectorize(h)(x, y); y = (g(a, b) * (1 - t) + g(a + 1, b) * t) * (1 - u) + (g(a, b + 1) * (1 - t) + g(a + 1, b + 1) * t) * u; return np.stack([P[:, 0], y, P[:, 1]], 1)
    up = (0, 1, 0); R = lambda P, w, c: ruban(F, f, P, w, up, c, 'uni', .0012, .016); k = q_(3); R([(-.14, .06), (-.09, .04), (-.05, .05), (0, .01), (.06, .02), (.10, -.03), (.145, -.05)], .0035, '#5f7078'); R([(-.13, -.07), (-.06, -.05), (-.02, -.01), (.04, -.03), (.07, -.09)], .0022, '#4a3a2c'); R([(-.02, -.01), (.0, .05), (.03, .095)], .0022, '#4a3a2c'); [R([(x + r * math.cos(a), z + r * .7 * math.sin(a)) for a in np.linspace(0, 6.28, 11)], .0009, '#7a6a4a') for x, z in ((-.09, -.02), (.09, .06)) for r in (.014, .024, .034)]; [(R([(x - .005, z - .005), (x + .005, z + .005)], .002, '#7d1b16'), R([(x - .005, z + .005), (x + .005, z - .005)], .002, '#7d1b16')) for x, z in ((-.10, .075), (.035, -.045), (.11, -.06), (-.045, -.075), (.075, .08), (-.005, .03))]; R([(.035 + .017 * math.cos(a), -.045 + .014 * math.sin(a)) for a in np.linspace(0, 6.6, 13)], .0017, '#7d1b16'); tache(F, f, (.115, .07), (.018, .022), up, ('#5a1f16', '#3a120d'), 'uni', 5, 13, .001); return F
def _papier(F, graine=1, L=.21, H=.29, amp=.012, col='#94896c'):
    n, m = 9, 12; X, Z = np.meshgrid(np.linspace(-L / 2, L / 2, n + 1), np.linspace(-H / 2, H / 2, m + 1), indexing='ij'); p = np.c_[X.ravel(), 0 * X.ravel(), Z.ravel()]; g = lambda P: .003 + amp * np.abs(Sc.crete(np.c_[P[:, 0], 0 * P[:, 0], P[:, 1]].astype('f4') * 9, 1, graine)).astype(float) * .6 + amp * 1.3 * ss(.6, 1.2, np.hypot(P[:, 0] / L * 2, P[:, 1] / H * 2)); V = np.c_[p[:, 0], g(p[:, [0, 2]]), p[:, 2]]; a = (np.arange(n)[:, None] * (m + 1) + np.arange(m)).ravel(); pose(F, V, np.concatenate([np.c_[a, a + 1, a + m + 2], np.c_[a, a + m + 2, a + m + 1]]), 'uni', use(col, 16, .12, '#6d5a3c', .22, graine), angle=25); return lambda P: np.stack([P[:, 0], g(P), P[:, 1]], 1)
@obj('papier')
def papier():
    F = Forme(); f = _papier(F); q = q_(4); up = (0, 1, 0)
    for i in range(13):
        z = -.115 + i * .0165; x = -.080 + (.02 if i == 0 else 0); fin = .08 if i % 5 != 4 else q.uniform(-.02, .04)
        while x < fin: l = q.uniform(.008, .026); k = max(2, int(l / .0045)); ruban(F, f, [(x + l * j / k, z + (.0028 if j % 2 else -.0022) * q.uniform(.3, 1.1)) for j in range(k + 1)], .0015 + .0008 * (i > 9), up, '#2a2428' if i < 10 else '#5a1512', 'uni', .0011, .1); x += l + .006
    tache(F, f, (.06, .115), (.022, .018), up, ('#5a1f16', '#3a120d'), 'uni', 7, 13, .0016); return F
@obj('cassette')
def cassette():
    """Magnétophone portable posé à plat, la bande visible."""
    F = Forme(); C_ = use('#2b2b2e', 25, .25, '#6a665d', .55, 2); F.boite((0, .021, 0), (.135, .042, .215), 'plastique', '#2c2c30', .008); F.boite((0, .0425, -.022), (.112, .003, .078), 'plastique', '#17161a', 0); F.boite((0, .0445, -.022), (.098, .002, .062), 'uni', '#8d8570', 0); [(F.cyl((x, .0445, -.024), (x, .0475, -.024), .0145, n=14, mat='uni', col='#1c1614'), F.cyl((x, .0475, -.024), (x, .0485, -.024), .0055, n=6, mat='uni', col='#c9c0a6')) for x in (-.022, .022)]; F.boite((0, .046, -.044), (.07, .0012, .008), 'uni', '#7a2418', 0); F.quad((-.054, .0505, .015), (.054, .0505, .015), (.054, .0505, -.058), (-.054, .0505, -.058), VERRE, '#c8d4d0')
    [F.boite((-.045 + i * .0225, .048, .040), (.018, .012, .020), 'plastique', '#8a1d18' if i == 0 else '#5d5b56', .003, (0 if i != 1 else 10, 0, 0)) for i in range(5)]; [F.boite((-.036 + i * .009, .0425, .078), (.0035, .002, .036), 'uni', '#0c0b0d', 0) for i in range(9)]; F.cyl((.055, .035, .098), (.066, .035, .098), .009, n=10, mat='plastique', col='#3d3b3f'); F.tube([(-.062, .02, -.100), (-.064, .025, -.125), (0, .028, -.138), (.064, .025, -.125), (.062, .02, -.100)], .0055, 6, 'plastique', '#1f1e22'); F.cyl((.045, .043, .064), (.045, .0455, .064), .003, n=7, mat='uni', col='#5a120e')
    f = plan_y(.0432); tache(F, f, (-.045, .085), (.014, .010), (0, 1, 0), ('#5a1f16', '#3a120d'), 'uni', 7, 11, .0006); [ruban(F, f, [(a, z), (a + l, z + .004)], .0012, (0, 1, 0), '#77746c', 'uni', .0006) for a, z, l in ((.01, .060, .03), (-.05, -.09, .04), (.02, .095, .025), (.03, -.085, .03))]; F.tube([(.066, .015, .06), (.09, .004, .07), (.10, .003, .03), (.085, .003, -.01), (.10, .003, -.05)], .0018, 4, 'plastique', NOIR); return F
@obj('radio')
def radio():
    """Talkie-walkie debout."""
    F = Forme(); C = '#3d4234'; F.boite((0, .095, 0), (.066, .18, .040), 'plastique', C, .008); F.boite((0, .045, -.022), (.058, .085, .012), 'plastique', nuance(C, .75), .004); F.cyl((-.022, .185, 0), (-.022, .205, 0), .008, n=9, mat='plastique', col='#17161a'); F.tube([(-.022, .20, 0), (-.0225, .28, .001), (-.020, .345, .004)], [.006, .005, .004], 7, 'plastique', '#17161a'); [F.cyl((x, .185, 0), (x, .199, 0), .0075, .0068, 10, 'plastique', '#1f1e22') for x in (.004, .023)]; F.boite((0, .148, .0205), (.046, .026, .002), 'uni', '#26301f', 0); [F.boite((0, .118 - i * .0062, .0207), (.044, .0026, .002), 'uni', '#0c0b0d', 0) for i in range(6)]; [F.boite((-.014 + i * .014, .062 - j * .013, .0215), (.0095, .0075, .004), 'plastique', '#55544c', 0) for i in range(3) for j in range(3)]; F.boite((.0345, .115, 0), (.006, .045, .020), 'plastique', '#1c1b1f', .002); F.cyl((.024, .170, .020), (.024, .170, .0225), .0028, n=7, mat='uni', col='#6a1510')
    f = plan_z(.0202); tache(F, f, (-.018, .035), (.012, .016), (0, 0, 1), ('#5a1f16', '#3a120d'), 'uni', 3, 11, .0006); tache(F, f, (.022, .015), (.010, .012), (0, 0, 1), ('#5d523f', '#3d3428'), 'uni', 9, 9, .0006); F.tube([(.033, .175, -.01), (.05, .15, -.012), (.052, .06, -.01), (.042, .012, .005), (.055, .004, .03)], .0025, 5, 'tissu', '#1c1b1f'); return F
@obj('cle')
def cle():
    F = Forme(); anneau(F, [(math.cos(a) * .024, .004 + .002 * math.sin(a), math.sin(a) * .024) for a in np.linspace(0, 6.283, 21)], .0016, 5, 'metal', '#8d8a84')
    for a, L, c, k in ((20, .075, '#6a5a34', 0), (62, .062, '#77746c', 1), (118, .088, '#5a4032', 2)):
        with F.la((math.sin(R_(a)) * .024, .004 + .003 * k, math.cos(R_(a)) * .024), (4, a, 0)):
            if k < 2: P, T, _ = decoupe([(-.004, .012), (.004, .012), (.004, L), (0, L + .004), (-.004, L)] if 0 else cercle((0, .006), .012, 1.9, 1.24 + 6.283, 12, True) + [(.0035, .022), (.0035, L - .004), (.0, L), (-.0035, L - .003)] + [(-.0035 - (.0028 if i % 2 else .0008), L - .008 - i * .004) for i in range(6)] + [(-.0035, .022)], [cercle((0, .003), .0045, n=8)], .012, .006); m = len(P); V = np.concatenate([np.c_[P[:, 0], np.full(m, .001), P[:, 1]], np.c_[P[:, 0], np.full(m, -.001), P[:, 1]]]); pose(F, V, np.concatenate([T[:, ::-1], T + m]), 'metal', use(c, 60, .25, '#3a2a1c', .2), angle=30)
            else: anneau(F, [(math.cos(t) * .012, 0, .008 + math.sin(t) * .010) for t in np.linspace(0, 6.283, 15)], .0024, 6, 'metal', c); F.cyl((0, 0, .018), (0, 0, L), .0032, n=8, mat='metal', col=c); [F.boite((-.007, 0, z), (.012, .0035, .006), 'metal', c, 0) for z in (L - .006, L - .017)]; F.cyl((0, 0, .022), (0, 0, .025), .0052, n=8, mat='metal', col=c)
    with F.la((-.022, .003, -.012), (0, 235, 0)): P = [(-.014, .008), (.014, .008), (.014, .05), (-.014, .05)]; F.boite((0, 0, .030), (.026, .002, .042), 'uni', '#8a7f62', 0); [F.boite((0, .0014, .022 + i * .009), (.016, .0006, .0018), 'uni', '#2a2420', 0) for i in range(3)]; F.tube([(0, 0, .010), (0, .002, .002), (.002, .002, -.006)], .0009, 4, 'tissu', '#6d6350')
    return F
def _lanterne(feu):
    F = Forme(); C = '#4d4a44'; F.tour((0, 0, 0), [(0, 0), (.066, 0), (.070, .006), (.070, .040), (.060, .050), (.042, .056), (.042, .070), (.052, .074), (.052, .080)], 20, 'metal', C); F.tour((0, .195, 0), [(.052, -.006), (.052, 0), (.040, .010), (.044, .024), (.034, .040), (.030, .052), (.036, .056), (.020, .072), (0, .074)], 18, 'metal', C); F.cyl((.055, .030, .02), (.080, .034, .029), .010, n=9, mat='metal', col='#5d5a52'); F.tube([(.030, .066, .02), (.058, .068, .030), (.070, .068, .036)], .0028, 5, 'metal', '#6d6a62'); F.cyl((.068, .068, .035), (.074, .068, .038), .010, n=10, mat='metal', col='#6d6a62')
    [F.tube([(s * .066, .040, 0), (s * .078, .075, 0), (s * .080, .17, 0), (s * .066, .225, 0), (s * .040, .236, 0)], .0055, 6, 'metal', C) for s in (-1, 1)]; [anneau(F, [(math.cos(a) * r, y + .010 * math.sin(a * 1 + y * 40), math.sin(a) * r) for a in np.linspace(0, 6.283, 17)], .0018, 4, 'metal', '#5d5a52') for r, y in ((.053, .105), (.053, .168))]; F.tour((0, .078, 0), [(.038, 0), (.047, .022), (.050, .048), (.045, .082), (.036, .112)], 18, VERRE, '#d8cdb0'); anneau_ = [(math.cos(a) * .085, .20 + math.sin(a) * .115, 0) for a in np.linspace(.12, math.pi - .12, 13)]; F.tube([(x, y, .012 * (y - .2) * 9) for x, y, _ in anneau_], .0024, 5, 'metal', '#77746c'); F.cyl((-.018, .322, .0125), (.018, .322, .0125), .0055, n=8, mat='bois', col='#5a4434')
    F.boite((0, .080, 0), (.016, .014, .004), 'tissu', '#2a2420', 0); f = lambda P: np.stack([.0704 * np.sin(P[:, 0]), P[:, 1], .0704 * np.cos(P[:, 0])], 1); [tache(F, f, (a, y), (.35, .010), (math.sin(a), 0, math.cos(a)), ('#7d4524', '#3a1d10'), 'metal', i, 11, .0006) for i, (a, y) in enumerate(((.3, .015), (1.9, .03), (3.4, .012), (4.8, .028)))]
    if feu: F.tour((0, .086, 0), [(.0, 0), (.0085, .010), (.0105, .020), (.007, .038), (0, .062)], 10, 'uni', '#ff9a3a', 1.); F.tour((0, .087, .0), [(0, 0), (.005, .008), (.0045, .020), (0, .036)], 8, 'uni', '#fff0b8', 1.); F.tour((0, .080, 0), [(.036, 0), (.045, .022), (.048, .048), (.043, .082), (.034, .108)], 16, VERRE, '#ffb860')
    else: F.tour((0, .079, 0), [(.0465, .055), (.0445, .080), (.0355, .108)], 14, VERRE, '#1c1612')
    return salit(F, .1, '#2c2118', .35, 3, .22)
@obj('lanterne')
def lanterne(): return _lanterne(0)
@obj('lanterne_feu')
def lanterne_feu(): return _lanterne(1)
@obj('bougie')
def bougie():
    F = Forme(); q = q_(2); F.tour((0, 0, 0), [(0, 0), (.052, 0), (.060, .010), (.058, .013), (.046, .006), (0, .006)], 18, 'metal', '#5d5648'); c = lambda p: Sc.U(Sc.cap(p, (0, .004, 0), (.002, .075, .001), .0195, .0185), np.minimum.reduce([Sc.cap(p, (math.cos(a) * .017, y, math.sin(a) * .017), (math.cos(a) * .020, y - l, math.sin(a) * .020), .004, .0055) for a, y, l in ((.4, .078, .050), (1.7, .074, .066), (2.9, .080, .035), (4.2, .076, .062), (5.3, .079, .044))] + [Sc.ell(p, (0, .008, 0), (.036, .007, .032))]), .008); sculpte(F, lambda p: Sc.moins(c(p), Sc.ell(p, (.003, .098, .001), (.0155, .012, .0150)), .004), (-.045, -.002, -.045), (.045, .100, .045), .0022, 640, use('#a09276', 60, .12, '#8a7a5a', .3), 'uni'); F.tube([(.002, .080, .001), (.003, .094, .001), (.007, .101, .002)], [.0016, .0014, .0010], 5, 'uni', '#1a1412'); return F
@obj('allumettes')
def allumettes():
    F = Forme(); F.boite((0, .0085, 0), (.058, .017, .038), 'papier', '#8a2f1e', .0005, sauf='x+,x-'); F.boite((.026, .008, 0), (.052, .0135, .034), 'papier', '#b09a6c', 0, sauf='y+'); F.quad((-.024, .0173, .013), (.024, .0173, .013), (.024, .0173, -.013), (-.024, .0173, -.013), 'uni', '#c2b48c'); F.boule((0, .0174, 0), (.009, .0006, .009), 10, 'uni', '#2a2420'); [F.quad((-.028, y, z), (.028, y, z), (.028, y + .008, z), (-.028, y + .008, z), 'uni', '#33201c') for y, z in ((.0045, .0194), (.0045, -.0194))]; q = q_(1)
    for i in range(7): z = -.013 + i * .0043; F.boite((.027 + q.uniform(-.004, .004), .0138, z), (.043, .0022, .0022), 'bois', '#b59d70', 0); F.boule((.050 + q.uniform(-.004, .003), .0138, z), (.0032, .0021, .0021), 5, 'uni', '#6a1f16')
    [(F.la((x, .0014, z), (0, a, 0)).__enter__(), F.boite((0, 0, 0), (.044, .0022, .0022), 'bois', c, 0), F.boule((.0225, 0, 0), (.0032, .0021, .0021), 5, 'uni', k), F.pile.pop()) for x, z, a, c, k in ((.02, .036, 14, '#b59d70', '#6a1f16'), (-.02, .042, -30, '#4a3c2c', '#14100f'))]; return F
@obj('fusible')
def fusible():
    F = Forme(); F.cyl((-.034, .020, 0), (.034, .020, 0), .0165, n=16, mat='faience', col='#a89c80'); [(F.cyl((s * .032, .020, 0), (s * .056, .020, 0), .0200, n=16, mat='metal', col='#8a6a3a', biseau=.003), F.boite((s * .072, .020, 0), (.036, .017, .0045), 'metal', '#8a6a3a', .001)) for s in (-1, 1)]; f = lambda P: np.stack([P[:, 0], .020 + .0168 * np.cos(P[:, 1]), .0168 * np.sin(P[:, 1])], 1); P, T, _ = decoupe([(-.022, -.9), (.022, -.9), (.022, .9), (-.022, .9)], (), .4, .3); pose(F, f(P), T[:, ::-1], 'uni', '#c2b793', angle=80); [ruban(F, f, l, .0028, (0, 1, .1), '#7a1d16', 'uni', .0005) for l in ([(-.014, .1), (-.004, .1)], [(-.014, .35), (-.007, .35)], [(-.014, -.15), (-.014, .6)], [(.003, -.2), (.003, .5)], [(.003, -.2), (.012, -.2), (.012, .5), (.003, .5)])]; tache(F, f, (.030, .9), (.010, .35), (0, 1, 1), ('#2c211a', '#14100e'), 'uni', 3, 11, .0007); return F
@obj('levier')
def levier():
    """Interrupteur à couteau : levier mural, manche rouge usé (dos contre un mur, -z)."""
    F = Forme(); F.boite((0, .16, .010), (.16, .32, .020), 'metal_peint', '#3c4442', .006); F.boite((0, .16, .023), (.12, .25, .008), 'faience', '#7d7566', .003); [F.cyl((x, y, .018), (x, y, .026), .008, n=6, mat='metal', col=ROUILLE) for x in (-.068, .068) for y in (.02, .30)]; [(F.boite((s * .035, .245, .040), (.008, .045, .030), 'metal', '#8a5a34', 0), F.boite((s * .035, .245, .050), (.018, .040, .004), 'metal', '#8a5a34', 0), F.boite((s * .035, .085, .040), (.014, .030, .030), 'metal', '#8a5a34', .002)) for s in (-1, 1)]
    with F.la((0, .085, .046), (52, 0, 0)): [F.boite((s * .035, .09, 0), (.006, .19, .020), 'metal', '#9a6a3e', .001) for s in (-1, 1)]; F.boite((0, .175, 0), (.10, .018, .022), 'metal', '#5d5a55', .003); F.cyl((0, .18, 0), (0, .29, 0), .012, .016, 12, 'plastique', '#7a1f18'); F.boule((0, .292, 0), .021, 10, 'plastique', '#7a1f18'); F.cyl((-.05, 0, 0), (.05, 0, 0), .007, n=8, mat='metal', col='#5d5a55')
    F.tube([(.05, .02, .012), (.055, -.0, .012), (.05, .0, .012)], .007, 5, 'plastique', NOIR) if 0 else F.tube([(-.045, .034, .015), (-.050, .015, .018), (-.052, .0, .012)], .007, 6, 'plastique', NOIR); tache(F, plan_z(.0275), (.03, .165), (.018, .05), (0, 0, 1), ('#2a211c', '#14100e'), 'uni', 4, 13, .0008); [tache(F, plan_z(.0205), c, r, (0, 0, 1), ('#7d4524', '#3a1d10'), 'metal', i, 11, .0008, coule=.03) for i, (c, r) in enumerate((((-.068, .286), (.010, .012)), ((.070, .025), (.008, .014)), ((.066, .27), (.009, .02))))]; return F
@obj('vanne')
def vanne():
    """Volant de vanne posé à plat (axe y)."""
    F = Forme(); C = use('#7a2a1c', 18, .22, '#4a2312', .05, 3); a = np.linspace(0, 2 * math.pi, 31); s = Forme(); anneau(s, np.stack([np.cos(a) * .115, 0 * a + .030, np.sin(a) * .115], 1), .0125 * (1 + .08 * np.sin(np.arange(30) * 2.1)), 8, 'metal_peint'); F.brut(s.V[0], s.N[0], s.U[0], s.F[0], 'metal_peint', C(s.V[0], s.N[0])); [en_l(F, (math.cos(t) * .018, .022, math.sin(t) * .018), (math.cos(t) * .108, .030, math.sin(t) * .108), (.0105, .0085), 7, 'metal_peint', C, .03) for t in np.arange(5) / 5 * 6.283]; F.tour((0, 0, 0), [(0, 0), (.026, 0), (.026, .034), (.022, .040), (.012, .040), (.012, .030), (0, .030)], 14, 'metal', '#5d5148'); F.cyl((0, .03, 0), (0, .052, 0), .011, n=6, mat='metal', col=ROUILLE); return F
@obj('jerrycan')
def jerrycan():
    F = Forme(); C = peinture('#4a4c38', .45, .55, .0, .28, 5, .2); co = lambda p: Sc.moins(Sc.box(p, (0, .215, 0), (.080, .205, .165), .030), np.minimum(Sc.box(p, (.092, .20, 0), (.016, .125, .010), .008, Sc.rotx(.65)), np.minimum(Sc.box(p, (.092, .20, 0), (.016, .125, .010), .008, Sc.rotx(-.65)), np.minimum(Sc.box(p, (-.092, .20, 0), (.016, .125, .010), .008, Sc.rotx(.65)), Sc.box(p, (-.092, .20, 0), (.016, .125, .010), .008, Sc.rotx(-.65))))), .010); sculpte(F, co, (-.10, -.002, -.18), (.10, .43, .18), .0072, 1000, C, 'metal_peint'); [F.tube([(x, .405, -.10), (x, .458, -.085), (x, .462, .02), (x, .412, .035)], .0085, 7, 'metal_peint', '#45472f') for x in (-.045, 0, .045)]; F.cyl((0, .405, .105), (0, .452, .135), .030, .027, 12, 'metal_peint', '#45472f'); F.cyl((0, .450, .134), (0, .464, .143), .032, n=12, mat='metal', col='#5d5a4c', biseau=.004); F.tube([(-.02, .455, .115), (-.025, .478, .13), (.025, .478, .13), (.02, .455, .115)], .004, 5, 'metal', '#5d5a4c')
    f = lambda P: np.stack([.0805 + 0 * P[:, 0], P[:, 1], P[:, 0]], 1); [tache(F, f, c, r, (1, 0, 0), ('#7d4524', '#3a1d10'), 'metal', i, 12, .001, coule=.03) for i, (c, r) in enumerate((((-.10, .06), (.028, .022)), ((.09, .33), (.014, .020)), ((.11, .05), (.03, .015))))]; return F
@obj('cric')
def cric():
    """Cric losange et sa manivelle."""
    F = Forme(); C = '#3c4a52'; F.boite((0, .010, 0), (.17, .020, .095), 'metal', C, .003); X = .155; y0, y1, y2 = .030, .115, .200; [[F.boite(((s * X / 2), (a + b) / 2, z), (math.hypot(X, b - a), .026, .006), 'metal', nuance(C, .9), .002, (0, 0, math.degrees(math.atan2((b - a) * s * k, X)))) for a, b, k in ((y0, y1, 1), (y1, y2, -1))] for s in (-1, 1) for z in (-.026, .026)]; [F.cyl((s * X, y1, -.038), (s * X, y1, .038), .014, n=9, mat='metal', col='#5d5b58') for s in (-1, 1)]; en_l(F, (-X - .03, y1, 0), (X + .055, y1, 0), .008, 8, 'metal', use('#77746c', 60, .3, '#3a2415', .1), .025); [F.cyl((0, y, -.032), (0, y, .032), .010, n=8, mat='metal', col='#5d5b58') for y in (y0, y2)]; F.boite((0, y2 + .016, 0), (.075, .016, .060), 'metal', C, .003); [F.boite((x, y2 + .028, 0), (.012, .012, .060), 'metal', C, 0) for x in (-.030, .030)]
    F.cyl((X + .055, y1 - .012, 0), (X + .055, y1 + .012, 0), .010, n=8, mat='metal', col='#5d5b58'); F.tube([(-.10, .010, .10), (.09, .010, .13), (.12, .010, .19), (.25, .010, .20), (.28, .010, .15), (.36, .010, .15)], .0075, 7, 'metal', '#5d4a3c'); return salit(F, .3, '#5a3018', .45, 4, .25)
@obj('pneu')
def pneu():
    """Pneu usé posé à plat."""
    F = Forme()
    with F.la((0, .105, 0), (0, 0, 90)): pneu_(F, .33, .21, .20, paves=24, sculp=.006, n=26); F.tour((0, 0, 0), [(.20, 0)], 3) if 0 else None
    with F.la((0, .105, 0), None): F.tour((0, 0, 0), [(.200, .064), (.225, .050), (.235, 0), (.225, -.050), (.200, -.064)][::-1], 24, 'uni', '#0d0c0e')
    flaque_(F, (0, 0), (.20, .20), ('#1c1a18', '#0e0d0e'), 3, 'encre', .05, 16, .05); return salit(F, .25, force=.55, graine=3, amp=.2)
@obj('cadenas_chaine', portee=80.)
def cadenas_chaine():
    """Chaîne tendue de 2 m et gros cadenas ; les bouts sont à y = 1,15, le cadenas pend devant (+z)."""
    F = Forme(); chaine(F, [(-1., 1.15, .02), (-.5, 1.055, .035), (0, 1.02, .05), (.5, 1.06, .035), (1., 1.15, .02)], .090, .0098, '#55534f', n=8, m=4, graine=1); chaine(F, [(-1., 1.02, .02), (-.45, 1.09, .055), (-.06, 1.035, .06), (.0, 1.0, .065), (.08, 1.03, .06), (.5, 1.12, .05), (1., 1.03, .02)], .090, .0098, '#4f4d4a', n=8, m=4, graine=2); cadenas(F, (0, .925, .085), (0, 0, 4), .125, '#5f5030'); return F
@obj('chaine_cassee', portee=50.)
def chaine_cassee():
    F = Forme(); q = q_(4); P = [(-.62, .012, .10), (-.42, .014, -.06), (-.18, .016, .05), (-.02, .020, .16), (.12, .022, .02), (-.04, .036, -.06), (-.12, .040, .06), (.10, .030, .12)]; chaine(F, P, .090, .0098, '#55534f', n=8, m=4, graine=1); maillon(F, (.18, .012, .19), (1, 0, .4), .085, .0095, 1.4, ouvert=1); chaine(F, [(.30, .012, .10), (.46, .012, -.02), (.62, .012, .06), (.70, .012, .22)], .090, .0098, '#55534f', n=8, m=4, graine=3); cadenas(F, (.22, .026, -.10), (-88, 30, 0), .125, '#5f5030', 1); return F
# ── le collier d'Alice ──
RC, HC = .185, .030; NOIRC = '#25222a'
PROF = [(-.012, -.026), (-.008, -.030), (.012, -.030), (.0165, -.026), (.0165, -.0215), (.0130, -.0205), (.0130, -.0175), (.0137, -.0165), (.0137, .0165), (.0130, .0175), (.0130, .0205), (.0165, .0215), (.0165, .026), (.012, .030), (-.008, .030), (-.012, .026)]
_CAS = [q_(77 + i).uniform(-1, 1, 8) for i in range(6)]
def cassure(k, r, y):
    """Décalage d'angle de la cassure k, commun aux deux fragments voisins."""
    w = _CAS[k % 6]; return .040 * (w[0] * np.sin(y * 150 + w[1] * 3) + .7 * w[2] * np.sin(y * 330 + r * 220 * w[3] + w[4] * 3) + .5 * w[5] * r * 60 + .55 * w[6])
def fcol(P): t, y = P[:, 0], P[:, 1]; r = RC + np.interp(np.abs(y), [0, .006, .0165, .0175, .0205, .0215, .026, .030], [.0137, .0137, .0137, .0130, .0130, .0165, .0165, .012]); return np.stack([np.sin(t) * r, y, np.cos(t) * r], 1)
RUNES = ['|/', '|<', 'X|', '|=', 'Y', '|>', 'N', 'A', '|\\/', 'H', '|_/', 'V|', 'T', 'Z', 'M', '|-', '/\\', 'E']
def rune(F, t, k, w=.045, h=.0125, col='#8d8892', lueur=0.):
    """Signe gravé, arêtes polies par l'usure ; t : angle."""
    S_ = {'|': [((0, -1), (0, 1))], '/': [((-.8, -1), (.8, 1))], '\\': [((-.8, 1), (.8, -1))], '<': [((.8, 1), (-.4, 0), (.8, -1))], '>': [((-.4, .9), (.8, .2), (-.4, -.5))], 'X': [((-.8, -1), (.8, 1)), ((-.8, 1), (.8, -1))], '=': [((-.8, .4), (.8, .4)), ((-.8, -.4), (.8, -.4))], 'Y': [((0, -1), (0, 0), (.8, 1)), ((0, 0), (-.8, 1))], 'N': [((-.7, -1), (-.7, 1), (.7, -1), (.7, 1))], 'A': [((-.8, -1), (0, 1), (.8, -1)), ((-.4, -.1), (.4, -.1))], 'H': [((-.7, -1), (-.7, 1)), ((.7, -1), (.7, 1)), ((-.7, .3), (.7, -.3))], '_': [((-.8, -1), (.8, -1))], 'V': [((-.8, 1), (0, -1), (.8, 1))], 'T': [((0, -1), (0, 1)), ((-.8, .5), (0, 1), (.8, .5))], 'Z': [((-.8, 1), (.8, 1), (-.8, -1), (.8, -1))], 'M': [((-.8, -1), (-.8, 1), (0, 0), (.8, 1), (.8, -1))], '-': [((-.8, 0), (.8, 0))], 'E': [((.6, 1), (-.6, 1), (-.6, -1), (.6, -1)), ((-.6, 0), (.4, 0))]}
    for c in RUNES[k % len(RUNES)]:
        for l in S_[c]: P = [(t + x * w, y * h) for x, y in l]; ruban(F, fcol, P, .0042, (math.sin(t), 0, math.cos(t)), '#0b0a0c', 'uni', .0004, .05); ruban(F, fcol, [(a + .010, b + .0005) for a, b in P], .0014, (math.sin(t), 0, math.cos(t)), col, 'metal', .0007, .05, lueur=lueur)
def _fragment(F, k, seul=1):
    """Secteur k (0 à 5) de l'anneau entier, dans le repère de l'anneau."""
    a0, a1 = (k - .5) * math.pi / 3, (k + .5) * math.pi / 3; pr = np.array(PROF); m = len(pr); n = 13; t0, t1 = a0 + cassure(k, pr[:, 0], pr[:, 1]), a1 + cassure(k + 1, pr[:, 0], pr[:, 1]); q = q_(k); V = []; bos = lambda t, i: .0009 * np.sin(t * 23 + i * 1.7 + k) * (np.abs(pr[:, 1]) > .02)
    for i in range(n + 1): t = t0 + (t1 - t0) * i / n; r = RC + pr[:, 0] + bos(t, np.arange(m)); V.append(np.c_[np.sin(t) * r, pr[:, 1], np.cos(t) * r])
    V = np.concatenate(V); T, Tr = [], []
    for i in range(n):
        for j in range(m): b = (j + 1) % m; p, s, u, w = i * m + j, i * m + b, (i + 1) * m + b, (i + 1) * m + j; (Tr if j in (5, 9) else T).extend([(p, w, u), (p, u, s)])
    def c(p, n_): b = fbm(p, 60, 3, 4 + k); u = np.abs(np.hypot(p[:, 0], p[:, 2]) - RC); C = np.tile(C3(NOIRC), (len(p), 1)) * (1 + .35 * b)[:, None]; C = melc(C, C3('#6b6670'), ss(.0150, .0168, u) * ss(-.2, .5, b) * .8); return melc(C, C3('#4a2a1c'), ss(.35, .7, fbm(p, 24, 2, 9 + k)) * .55)
    pose(F, V, T, 'metal', c, angle=32); pose(F, V, Tr, 'uni', '#7d0c13', angle=60, lueur=.26)
    if seul:
        for kk, sg in ((k, -1), (k + 1, 1)):  # tranche brisée, commune aux deux voisins
            P, T, _ = decoupe([tuple(x) for x in pr], (), .0055, .05); g = lambda P: np.c_[P, np.full(len(P), (kk % 6) * 1.)]; D = cKDTree(pr).query(P)[0]; a = (kk - .5) * math.pi / 3 + cassure(kk, P[:, 0], P[:, 1]) + .030 * ss(.0005, .005, D) * fbm(g(P) * [1, 1, .1], 230, 2, kk % 6) + .010 * ss(.0005, .005, D); r = RC + P[:, 0]; W = np.c_[np.sin(a) * r, P[:, 1], np.cos(a) * r]; pose(F, W, T if sg > 0 else T[:, ::-1], 'metal', lambda p, n_: melc(melc(np.tile(C3('#55515a'), (len(p), 1)), C3('#8d8892'), ss(-.2, .5, fbm(p, 200, 2, kk))), C3('#4a1216'), ss(.1, .6, fbm(p, 90, 2, 5 + kk)) * .7), angle=14)
    [rune(F, (a0 + a1) / 2 + x, k * 3 + j) for j, x in enumerate((-.27, 0, .27)) if not (k in (0, 2, 3) and j == 1)]; f = fcol; am = (a0 + a1) / 2; d = (math.sin(am), 0, math.cos(am)); R = lambda t, y, z=0.: tuple(A3(math.sin(t), 0, math.cos(t)) * (RC + .014 + z) + [0, y, 0])
    [F.boule(R(am + x, y, .0008), .0032, 6, 'metal', '#5a555e') for x in (-.40, .40) for y in (-.0245, .0245)]
    if k == 0:  # médaillon et anneau de laisse
        with F.la(R(am, 0, -.001), (90, math.degrees(am), 0)): F.tour((0, 0, 0), [(.0215, 0), (.0215, .005), (.018, .008), (.0165, .0055), (0, .0065)], 18, 'metal', NOIRC); F.boule((0, .0075, 0), (.0085, .0030, .0085), 12, 'uni', '#8a0e15', lueur=.38); [F.cyl((math.cos(t) * .013, .006, math.sin(t) * .013), (math.cos(t) * .013, .0082, math.sin(t) * .013), .0018, n=5, mat='metal', col='#8d8892') for t in np.arange(6) * math.pi / 3]
        F.tube([R(am - .035, -.026, -.004), R(am - .03, -.034, .004), R(am + .03, -.034, .004), R(am + .035, -.026, -.004)], .0032, 6, 'metal', '#4a464e'); anneau(F, [tuple(A3(*R(am, -.048, .004)) + A3(math.cos(am), 0, -math.sin(am)) * math.cos(t) * .015 + A3(0, 1, 0) * math.sin(t) * .015) for t in np.linspace(0, 6.283, 17)], .0028, 6, 'metal', '#5a555e')
    if k == 2:  # serrure
        with F.la(R(am, 0, .003), (0, math.degrees(am), 0)): F.boite((0, 0, 0), (.040, .036, .014), 'metal', NOIRC, .004); F.cyl((0, .004, .006), (0, .004, .0082), .0055, n=10, mat='metal', col='#5a555e'); F.cyl((0, .004, .0080), (0, .004, .0086), .0030, n=8, mat='uni', col='#050506'); F.boite((0, -.003, .0080), (.0026, .010, .0012), 'uni', '#050506', 0); [F.cyl((x, y, .006), (x, y, .0085), .0024, n=6, mat='metal', col='#8d8892') for x in (-.015, .015) for y in (-.013, .013)]
    if k == 3: [F.cyl(R(am, y, -.002), R(am, y + .0165, -.002), .0085, n=10, mat='metal', col=c_, biseau=.0015) for y, c_ in ((-.028, '#3a363e'), (-.0095, '#4a464e'), (.009, '#3a363e'))]
    if k in (1, 4, 5): [F.cyl(R(am + x, 0, -.002), R(am + x, 0, .012 if k != 5 else .006), .0055, .0006 if k != 5 else .004, 7, 'metal', '#5a555e') for x in ((-.135, .135) if k != 5 else (-.135, 0 * 1 + .135))]
    return F
@obj('frag1', 'frag2', 'frag3', 'frag4', 'frag5', 'frag6', sol=False, force=.3)
def frag(i):
    """Fragment centré sur son origine, face gravée vers +z. Dans l'anneau : p = (RC sin a, 0, RC cos a), rotation.y = a, a = i·60°."""
    F = Forme(); a = i * 60
    with F.la((0, 0, -RC), (0, -a, 0)): _fragment(F, i)
    return F
@obj('collier')
def collier():
    """Anneau réassemblé, posé à plat ; les cassures rougeoient."""
    F = Forme()
    with F.la((0, HC, 0)):
        [_fragment(F, i, 0) for i in range(6)]
        for k in range(6): a = (k - .5) * math.pi / 3; ruban(F, fcol, [(a + float(cassure(k, .0135, y)), y) for y in np.linspace(-.029, .029, 11)], .0026, (math.sin(a), 0, math.cos(a)), '#a01218', 'uni', .0006, .02, lueur=.5)
    return F
SOCLE = dict(p=(0, 1.04, .02), incl=.42)
@obj('socle', portee=80.)
def socle():
    """Support de fer forgé : plateau incliné vers +z, six empreintes numérotées par des points."""
    F = Forme(); C = '#2a282c'; fer = lambda P, r=.014, n=7: F.tube(Sc.courbe(P, 14), r, n, 'metal', C); an = lambda a: (math.sin(a), math.cos(a))
    for i in range(3):
        s, c = an(i * 2.0944 + .52); fer([(s * .05, .86, c * .05), (s * .06, .60, c * .06), (s * .09, .30, c * .09), (s * .26, .08, c * .26), (s * .33, .012, c * .33)], [.013, .015, .016, .015, .013] and .0145); fer([(s * .33, .012, c * .33), (s * .37, .03, c * .37), (s * .355, .065, c * .355), (s * .325, .055, c * .325)], .0095, 6); fer([(s * .06, .62, c * .06), (s * .17, .66, c * .17), (s * .21, .56, c * .21), (s * .15, .50, c * .15), (s * .12, .56, c * .12)], .008, 6)
    F.tube([(0, .20, 0), (0, .55, 0), (0, .95, 0)], .017, 9, 'metal', C); [F.tour((0, y, 0), [(.02, -.018), (.034, 0), (.02, .018)], 12, 'metal', '#3a363a') for y in (.34, .62, .88)]; anneau(F, [(math.cos(a) * .15, .235, math.sin(a) * .15) for a in np.linspace(0, 6.283, 25)], .010, 6, 'metal', C)
    with F.la(SOCLE['p'], (math.degrees(SOCLE['incl']), 0, 0)):
        F.tour((0, -.040, 0), [(0, 0), (.10, 0), (.235, .012), (.245, .022), (.245, .034), (.238, .040), (RC + .024, .040)], 32, 'metal', '#353238'); F.tour((0, 0, 0), [(RC - .020, .0), (.10, .0), (.085, .010), (.06, .012), (0, .012)][::1], 28, 'metal', '#353238') if 0 else F.tour((0, 0, 0), [(RC - .018, 0), (.10, .001), (.088, .010), (0, .012)], 28, 'metal', '#353238')
        F.tour((0, 0, 0), [(RC + .024, 0), (RC + .022, -.016), (RC - .016, -.016), (RC - .018, 0)], 36, 'uni', '#0a090b')
        for k in range(6):
            a = (k - .5) * math.pi / 3; s, c = an(a); F.boite((s * (RC + .003), -.007, c * (RC + .003)), (.010, .016, .042), 'metal', '#4a464c', .002, (0, math.degrees(a), 0)); b = k * math.pi / 3; anneau_ = [(math.sin(t) * (RC + .003), -.0145, math.cos(t) * (RC + .003)) for t in np.linspace(b - .40, b + .40, 9)]; F.tube(anneau_, .0016, 4, 'uni', '#7a1016', lueur=.35)
            for j in range(k + 1): t = b + (j - k / 2) * .055; F.cyl((math.sin(t) * (RC + .040), .000, math.cos(t) * (RC + .040)), (math.sin(t) * (RC + .040), .0025, math.cos(t) * (RC + .040)), .0036, n=6, mat='metal', col='#8d8892')
        [F.tube([(math.sin(b) * .035, .0125, math.cos(b) * .035), (math.sin(b) * .080, .0115, math.cos(b) * .080)], .0022, 4, 'uni', '#0a090b') for b in np.arange(6) * math.pi / 3]; F.tour((0, .010, 0), [(.026, 0), (.024, .010), (.014, .013), (0, .014)], 16, 'metal', '#4a464c')
        [F.tube([(math.cos(a) * .028, .018, math.sin(a) * .028), (math.cos(a) * r, .004, math.sin(a) * r), (math.cos(a) * (r + .03), -.03, math.sin(a) * (r + .03))], [.006, .008, .003], 6, 'uni', '#7d1218' if 0 else '#b3a484') for a, r in ((.3, .03),)] if 0 else None
    for i, (a, d, h, inc) in enumerate(((.9, .24, .07, 0), (2.4, .27, .05, 0), (4.0, .25, .09, 0), (5.3, .28, .04, 0))): s, c = an(a); F.tour((s * d, 0, c * d), [(0, 0), (.032, 0), (.026, .008), (.019, .010), (.018, h), (.010, h - .006), (0, h - .006)], 10, 'uni', '#b3a484'); F.cyl((s * d, h - .006, c * d), (s * d + .002, h + .008, c * d), .0012, n=4, mat='uni', col='#14100f')
    [tache(F, plan_y(.002), (x, z), r, (0, 1, 0), ('#3f0d0c', '#1f0606'), 'uni', i, 13, .001) for i, (x, z, r) in enumerate(((.05, .22, (.10, .06)), (-.16, .10, (.05, .07))))]; return F
@obj('porte_chaines', portee=90.)
def porte_chaines():
    """Chaînes scellées devant une porte double ; plan de la porte en z = 0, chaînes et sceau vers +z."""
    F = Forme(); C = '#47454a'; O = (0, 1.28, .10); q = q_(3)
    for x, y in ((-1., 2.32), (1., 2.32), (-1., .22), (1., .22), (-1., 1.62), (1., 1.62), (-1., .92), (1., .92)):
        F.boite((x, y, .008), (.13, .13, .016), 'metal', '#3a373b', .003, (0, 0, q.uniform(-6, 6))); [F.cyl((x + a * .045, y + b * .045, .014), (x + a * .045, y + b * .045, .024), .010, n=6, mat='metal', col=ROUILLE) for a in (-1, 1) for b in (-1, 1)]; anneau(F, [(x + math.cos(t) * .030, y + math.sin(t) * .030, .035 + .012 * math.sin(t)) for t in np.linspace(0, 6.283, 13)], .009, 6, 'metal', '#4b484c'); fl = .10 if abs(y - 1.28) < .5 else .05; e = A3(*O) + A3(x * .20, (y - 1.28) * .18, -.02); a = A3(x, y - .02, .045); chaine(F, [a, a * .66 + e * .34 - [0, fl, -.015], a * .33 + e * .67 - [0, fl, -.03], e], .150, .0140, C, n=8, m=4, graine=int(y * 10 + x), rouille=.5)
    with F.la(O, (90, 0, 0)):
        F.tour((0, -.05, 0), [(.245, 0), (.265, .012), (.265, .040), (.25, .052), (.225, .052), (.215, .040), (.150, .040), (.140, .054), (.115, .058), (.105, .046), (0, .050)], 32, 'metal', '#2f2c31')
        for k in range(6):
            b = k * math.pi / 3; t = np.linspace(b - .42, b + .42, 8); F.tube([(math.sin(u) * RC, -.006, math.cos(u) * RC) for u in t], .0045, 5, 'uni', '#a3121a', lueur=.5); a = b + math.pi / 6; F.boite((math.sin(a) * RC, -.004, math.cos(a) * RC), (.018, .018, .066), 'metal', '#4a464c', .003, (0, math.degrees(a), 0)); F.cyl((math.sin(a) * .24, .0, math.cos(a) * .24), (math.sin(a) * .24, .012, math.cos(a) * .24), .011, n=6, mat='metal', col=ROUILLE)
        [F.tube([(math.cos(a + d) * r0, .0035, math.sin(a + d) * r0), (math.cos(a) * .085, .0035, math.sin(a) * .085)], .0035, 4, 'uni', '#0a090b') for a in np.arange(6) * math.pi / 3 for d, r0 in ((.9, .03), (-.9, .03))]; F.boule((0, .004, 0), (.022, .008, .022), 14, 'uni', '#a3121a', lueur=.55)
    [tache(F, plan_z(.056 + .04), (x, y), r, (0, 0, 1), ('#4a100e', '#280908'), 'uni', i, 13, .004, coule=.08) for i, (x, y, r) in enumerate(((.05, 1.10, (.05, .05)), (-.10, 1.16, (.03, .05))))]; F.solide((0, 1.25, .06), (2., 2.3, .16)); return F
