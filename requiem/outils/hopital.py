"""L'hôpital abandonné, mai 2025 : hall d'accueil, anneau de couloirs, chambres, pharmacie, archives, jardin intérieur, chapelle, bloc, ascenseurs en panne, morgue, quai des ambulances."""
import sys; from mobilier import *
m = Monde('hopital', 8.5, couches=('secours', 'nuit', 'bougies', 'alarme'), ciel={'nuit': (('#22386c', .20), ('#3c4f8c', .12), ('#080a14', .0)), 'secours': (('#141c30', .05), ('#1a2438', .03), ('#000000', .0))}, volume=(.85, .85)); P = Mobilier(m); g = np.random.default_rng(20)
H, HA, HC = 3.2, 5.6, 5.4; T = 13.92
for n, a, b in (('accueil', (-9, 0, 8), (9, HA, 22)), ('pharmacie', (-17, 0, 8), (-9, H, 16)), ('archives', (9, 0, 8), (17, H, 16)), ('sud', (-14, 0, 4.8), (14, H, 8)), ('nord', (-14, 0, -12), (14, H, -8.8)), ('ouest', (-14, 0, -8.8), (-10.8, H, 4.8)), ('est', (10.8, 0, -8.8), (14, H, 4.8)), ('chapelle', (-.2, 0, -8.8), (10.8, HC, 4.8)), ('s101', (-22, 0, 1.4), (-14, H, 8)), ('s102', (-22, 0, -5.2), (-14, H, 1.4)), ('s103', (-22, 0, -12), (-14, H, -5.2)), ('s104', (14, 0, 1.4), (22, H, 8)), ('s105', (14, 0, -5.2), (22, H, 1.4)), ('s106', (14, 0, -12), (22, H, -5.2)), ('bloc', (-14, 0, -21), (-4, H, -12)), ('ascenseurs', (-4, 0, -17), (3, H, -12)), ('service', (-4, 0, -21), (3, H, -17)), ('morgue', (3, 0, -21), (14, H, -12))): m.zone(n, a, b)
m.zone('jardin', (-10.8, 0, -8.8), (-.2, 12, 4.8), ext=True); m.zone('quai', (-12, 0, -36), (24, 12, -21), ext=True)
Z = {z['nom']: i for i, z in enumerate(m.zones)}
def dans(n): m.z = Z[n]; return m.zones[m.z]
def neons(m, P, pts, y, r=0, f=1.7, col='#fff3e2', couche='normal', mort=(), l=1.24):  # lampes ponctuelles : les plaques de cuisson.py n'éclairent pas vers le bas
    for i, (x, z) in enumerate(pts):
        P('neon', (x, y - .03, z), r, l=l, **({'teinte': '#6a6478'} if i in mort else {}))
        if i not in mort: a = R_(r); [m.lampe((x + math.cos(a) * d, y - .42, z - math.sin(a) * d), col, f * .34, couche, r=.12, halo=.45 if d < 0 else None) for d in (-.3, .3)]
# ── matières ──
MC, BC = ('platre', '#b4c2ba'), (1.35, 'faience', '#7d9c92'); MA, BA = ('platre', '#c3c6ba'), (1.35, 'faience', '#7a948e'); MS = {'s101': '#b9c6cc', 's102': '#c8c2b0', 's103': '#b7c4b4', 's104': '#c4b8c0', 's105': '#b4c0cc', 's106': '#c6c4b4'}; MP, BP = ('pierre', '#8f8696'), (1.5, 'bois', '#5a4448')
for n, mt, c, hp, cp in (('accueil', 'carrelage', '#97a09a', HA, 0), ('sud', 'carrelage', '#84948e', H, 1), ('nord', 'carrelage', '#84948e', H, 1), ('ouest', 'carrelage', '#84948e', H, 1), ('est', 'carrelage', '#84948e', H, 1), ('pharmacie', 'lino', '#7f8f86', H, 1), ('archives', 'parquet', '#84705e', H, 2), ('chapelle', 'pierre', '#7f7684', HC, 2), ('s101', 'lino', '#7c8c94', H, 1), ('s102', 'lino', '#8c8874', H, 1), ('s103', 'lino', '#788a7c', H, 1), ('s104', 'lino', '#887c86', H, 1), ('s105', 'lino', '#7a8896', H, 1), ('s106', 'lino', '#8a8876', H, 1), ('bloc', 'faience', '#8aa6a2', H, 1), ('ascenseurs', 'carrelage', '#84948e', H, 1), ('service', 'beton', '#6c6a76', H, 2), ('morgue', 'carrelage', '#7c8698', H, 2)):
    z = dans(n); a, b = z['a'], z['b']; m.sol(a[0], a[2], b[0], b[2], 0, mt, c)
    if n == 'accueil': m.plafond(a[0], a[2], b[0], b[2], hp, 'dalle', '#8e9690', [(-3.4, 11.6, 3.4, 17.4)])
    else: m.plafond(a[0], a[2], b[0], b[2], hp, ('dalle', 'dalle', 'platre')[cp], '#9aa39d' if cp == 1 else '#6d6876')
def mu(a, b, h=H, ouv=(), **k):  # ouv : (centre sur l'axe, largeur, bas, haut)
    i = 0 if abs(b[0] - a[0]) > .01 else 1; s = 1 if b[i] > a[i] else -1; tr = [((c - a[i]) * s - l / 2, (c - a[i]) * s + l / 2, y0, y1) for c, l, y0, y1 in ouv]; m.mur(a, b, h, trous=tr, plinthe='#39424a', **k)
    for c, l, y0, y1 in ouv:
        if y0 < .1 and y1 < 2.2: porte_mur(m, P, a[0] if i else c, c if i else a[1], 'z' if i else 'x', l, '#5c6a68')
PO = lambda c, l=1.1: (c, l, 0, 2.12); FE = lambda c, l=2.2: (c, l, .85, 2.75); d3 = (4.7, -1.9, -8.6)
# ── anneau de couloirs ──
mu((-14, 8), (-9, 8), ouv=[PO(-12.4)], A=MC, B=('faience', '#a9b9ac'), bas=(BC, None)); mu((9, 8), (14, 8), ouv=[PO(12.4)], A=MC, B=('platre', '#a2917e'), bas=(BC, None)); mu((-9, 8), (9, 8), HA, ouv=[(0, 7.2, 0, 2.8)], A=MC, B=MA, bas=(BC, BA))
mu((-14, 8), (-14, -12), ouv=[PO(z) for z in d3], A=MC, B=None, bas=(None, BC)); mu((14, -12), (14, 8), ouv=[PO(z) for z in d3], A=None, B=MC, bas=(None, BC))
for s, x in ((-1, -14), (1, 14)):  # faces intérieures des chambres (cloison mince accolée)
    for i, z in enumerate(d3):
        n = f's10{(1 if s < 0 else 4) + i}'; c = ('platre', MS[n]); za, zb = ((1.4, 8), (-5.2, 1.4), (-12, -5.2))[i]; X = x + s * .09
        for o, l, y0, h_ in ((za, z - .55 - za, 0, H), (z + .55, zb - z - .55, 0, H), (z - .55, 1.1, 2.12, H - 2.12)): m.pan((X, y0, o) if s < 0 else (X, y0, o + l), (0, 0, l) if s < 0 else (0, 0, -l), (0, h_, 0), *c)
mu((-14, -12), (-4, -12), ouv=[PO(-9.4, 1.5)], A=('faience', '#9db8b2'), B=MC, bas=(None, BC)); mu((3, -12), (14, -12), ouv=[PO(8.4, 1.5)], A=('faience', '#98a4b8'), B=MC, bas=(None, BC))
# cour et chapelle
BR = ('brique', '#7a6a6e')
mu((-10.8, 4.8), (-.2, 4.8), ouv=[FE(-9.2, 1.9), PO(-5.4, 1.3), FE(-7.3 + .35, 1.5), FE(-2.2, 2.6)], A=BR, B=MC, bas=(None, BC)); mu((-10.8, -8.8), (-.2, -8.8), ouv=[FE(-8.9, 2.4), FE(-5.5, 2.4), FE(-2.1, 2.4)], A=MC, B=BR, bas=(BC, None)); mu((-10.8, -8.8), (-10.8, 4.8), ouv=[FE(-6.6, 2.6), PO(-3.2, 1.3), FE(.2, 2.6), FE(3.2, 2.)], A=BR, B=MC, bas=(None, BC))
VT = lambda c: (c, 1.5, 1.7, 4.6)
mu((-.2, -8.8), (-.2, 4.8), HC, ouv=[VT(-7.1), VT(-4.8), VT(2.), PO(-1.6, 1.3)], A=MP, B=BR, bas=(BP, None)); mu((10.8, 4.8), (10.8, -8.8), HC, ouv=[PO(-1.6, 1.3)], A=MP, B=MC, bas=(BP, BC)); mu((10.8, 4.8), (-.2, 4.8), HC, ouv=[PO(5.3, 1.7)], A=MC, B=MP, bas=(BC, BP)); mu((-.2, -8.8), (10.8, -8.8), HC, A=MC, B=MP, bas=(BC, BP))
# accueil, pharmacie, archives
mu((9, 22), (-9, 22), HA, ouv=[(0, 2.6, 0, 2.7), (-5.6, 3., 1., 4.2), (5.6, 3., 1., 4.2)], A=None, B=MA, bas=(None, BA)); mu((-9, 22), (-9, 8), HA, ouv=[PO(12.2)], A=('faience', '#a9b9ac'), B=MA, bas=(None, BA)); mu((9, 8), (9, 22), HA, ouv=[PO(12.2)], A=('platre', '#a2917e'), B=MA, bas=(None, BA))
mu((-9, 16), (-17, 16), A=None, B=('faience', '#a9b9ac')); mu((-17, 16), (-17, 8), ouv=[(12, 2., 1.2, 2.6)], A=('faience', '#a9b9ac')); mu((-17, 8), (-14, 8), A=None, B=('faience', '#a9b9ac'))
mu((17, 16), (9, 16), A=None, B=('platre', '#a2917e')); mu((17, 8), (17, 16), A=None, B=('platre', '#a2917e')); mu((14, 8), (17, 8), A=None, B=('platre', '#a2917e'))
# chambres : cloisons et fenêtres
for s in (-1, 1):
    k = 1 if s < 0 else 4; n1, n2, n3 = [('platre', MS[f's10{k + i}']) for i in range(3)]; x0, x1 = (-22, -14) if s < 0 else (14, 22)
    mu((x0, 8), (x1, 8), A=n1, B=None); mu((x0, 1.4), (x1, 1.4), A=n2, B=n1); mu((x0, -5.2), (x1, -5.2), A=n3, B=n2); mu((x0, -12), (x1, -12), A=None, B=n3)
    for i, (za, zb) in enumerate(((1.4, 8), (-5.2, 1.4), (-12, -5.2))): c = (n1, n2, n3)[i]; zc = (za + zb) / 2; mu((-22, zb), (-22, za), ouv=[(zc, 2.4, .9, 2.6)], A=c) if s < 0 else mu((22, za), (22, zb), ouv=[(zc, 2.4, .9, 2.6)], A=None, B=c)
# bloc, ascenseurs, service, morgue
FB, FM = ('faience', '#9db8b2'), ('faience', '#98a4b8'); SV = ('beton', '#77747f')
mu((-14, -21), (-14, -12), A=FB); mu((-4, -21), (-14, -21), A=FB, B=BR); mu((-4, -12), (-4, -21), ouv=[PO(-19, 1.2)], A=FB, B=MC)
mu((-4, -17), (3, -17), ouv=[], A=SV, B=MC, bas=(None, BC)); mu((3, -21), (3, -12), ouv=[PO(-19, 1.2)], A=FM, B=MC); mu((3, -21), (-4, -21), A=SV, B=BR)
mu((14, -21), (3, -21), ouv=[(8.4, 2.2, 0, 2.5)], A=FM, B=BR); mu((14, -12), (14, -21), A=FM)
# ── meubles propres à l'hôpital ──
OS, OSB = '#d9d0c0', '#b8ad9c'
def f_os(F, a, b, r=.018, c=OS): a, b = np.asarray(a, float), np.asarray(b, float); F.cyl(a, b, r, n=5, mat='uni', col=c, bouts=False); [F.boule(p, r * 1.7, 4, 'uni', c) for p in (a, b)]
def f_crane(F, p, r=0, e=1., c=OS):
    with F.la(p, r, e):
        F.boule((0, .1, 0), (.082, .09, .1), 10, 'uni', c); F.boite((0, .035, .045), (.09, .05, .07), 'uni', c, .018); [F.boule((x, .09, .085), (.026, .03, .02), 6, 'uni', '#17131f') for x in (-.035, .035)]; F.boite((0, .055, .098), (.016, .025, .01), 'uni', '#17131f', .002); [F.boite((x, .022, .082), (.004, .026, .006), 'uni', '#4a4350', .001) for x in (-.024, -.008, .008, .024)]
@meuble(None)
def crane(): F = Forme(); f_crane(F, (0, 0, 0)); return F
@meuble('propre')
def tas_os(graine=0, n=50):
    F = Forme(); h = np.random.default_rng(graine); F.boule((0, .02, 0), (1., .42, .85), 14, 'uni', '#a89f94', bruit=.22, graine=graine)
    for i in range(n):
        a, q = h.uniform(0, 6.28), h.uniform(0, 1) ** .6; x, z = math.cos(a) * q * 1.05, math.sin(a) * q * .9; y = .44 * (1 - q ** 2) + .03; b, L, v = h.uniform(0, 6.28), h.uniform(.14, .3), h.uniform(-.25, .35); f_os(F, (x - math.cos(b) * L / 2, max(.03, y - v * L / 2), z - math.sin(b) * L / 2), (x + math.cos(b) * L / 2, max(.03, y + v * L / 2), z + math.sin(b) * L / 2), h.uniform(.012, .022), (OS, OSB, '#cbbfae')[h.integers(3)])
    for i in range(7): a, q = i * .9 + h.uniform(0, .6), h.uniform(.15, .85); f_crane(F, (math.cos(a) * q, .4 * (1 - q ** 2), math.sin(a) * q * .85), (h.uniform(-30, 25), 90 - math.degrees(a) + h.uniform(-40, 40), h.uniform(-25, 25)), h.uniform(.95, 1.2), (OS, OSB)[h.integers(2)])
    for i in range(3):  # cages thoraciques
        a = h.uniform(0, 6.28); 
        with F.la((math.cos(a) * .45, .3, math.sin(a) * .4), (h.uniform(-100, -60), h.uniform(0, 360), 0)): [F.tube([(math.cos(t) * .12, y, math.sin(t) * .085) for t in np.linspace(.5, 5.8, 9)], .008, 4, 'uni', OS) for y in np.arange(0, .24, .06)]; F.cyl((-.0, -.05, -.08), (0, .28, -.08), .014, n=6, mat='uni', col=OS)
    F.solide((0, .3, 0), (1.55, .6, 1.3)); return F
@meuble()
def fauteuil_roulant(col='#4a5a6a'):
    F = Forme(); [(F.tube([(x + math.copysign(.0, x), .3 + math.sin(a) * .29, math.cos(a) * .29 - .05) for a in np.linspace(0, 6.283, 19)], .014, 6, 'plastique', SOMBRE, bouts=False), [F.cyl((x, .3, -.05), (x, .3 + math.sin(a) * .28, math.cos(a) * .28 - .05), .003, n=4, mat='metal', col=METAL) for a in np.arange(0, 6.2, .785)], F.cyl((x * .82, .07, .34), (x * .82 + .02, .07, .34), .07, n=10, mat='plastique', col=SOMBRE), F.tube([(x * .82, .09, .34), (x * .82, .46, .28), (x * .82, .48, -.2), (x * .82, .95, -.26), (x * .82, .96, -.36)], .013, 6, 'metal', METAL), F.boite((x * .82, .68, .02), (.05, .03, .34), 'cuir', SOMBRE, .01)) for x in (-.29, .29)]; F.boite((0, .47, .03), (.46, .04, .44), 'cuir', col, .012); F.boite((0, .74, -.235), (.46, .42, .03), 'cuir', col, .012, (-6, 0, 0)); [F.boite((x, .1, .46), (.13, .02, .16), 'metal', METAL, .006, (18, 0, 0)) for x in (-.12, .12)]; return F
@meuble()
def brancard(drap='#c9cfcf', forme=0):
    F = Forme(); [F.cyl((x, .12, z), (x, .78, z * .7), .015, n=8, mat='metal', col=METAL) for x in (-.26, .26) for z in (-.75, .75)]; [F.cyl((x, .07, z), (x + .03, .07, z), .065, n=10, mat='plastique', col=SOMBRE) for x in (-.27, .25) for z in (-.75, .75)]; F.boite((0, .8, 0), (.62, .05, 1.9), 'metal_peint', '#8a93a6', .01); coussin(F, (0, .86, 0), (.6, .1, 1.86), col='#dfe2e6', gonfle=.4); [F.boite((x, .96, 0), (.02, .03, 1.2), 'metal', METAL, .006) for x in (-.33, .33)]
    if forme: F.boule((0, .94, .05), (.27, .16, .82), 12, 'tissu', drap, bruit=.06, graine=3); F.boule((0, .97, -.72), (.14, .13, .15), 10, 'tissu', drap); F.boite((0, .8, .06), (.74, .3, 1.5), 'tissu', drap, .08)
    else: coussin(F, (.04, .93, .45), (.62, .1, .7), col=drap, gonfle=.9); F.boite((.33, .72, .5), (.02, .36, .6), 'tissu', drap, .008, (0, 0, 6))
    return F
@meuble(None, False)
def scialytique():
    F = Forme(); F.cyl((0, 0, 0), (0, -.45, 0), .04, n=10, mat='metal_peint', col='#9aa4b0'); F.tube([(0, -.45, 0), (.35, -.55, 0), (.6, -.85, 0)], .028, 8, 'metal_peint', '#9aa4b0')
    with F.la((.62, -1., 0), (0, 0, 14)): F.tour((0, 0, 0), [(0, .1), (.12, .1), (.42, .03), (.44, 0), (.4, -.02), (0, -.01)][::-1], 20, 'metal_peint', '#c3cad2'); [F.cyl((math.cos(a) * .24, -.028, math.sin(a) * .24), (math.cos(a) * .24, -.012, math.sin(a) * .24), .085, n=12, mat='uni', col='#eafff4', lueur=.35) for a in np.arange(0, 6.2, 1.047)]
    return F
@meuble()
def table_op(): F = Forme(); F.tour((0, 0, 0), [(.3, 0), (.3, .06), (.12, .12), (.1, .7), (.16, .78)], 14, 'metal_peint', '#8a96a0'); coussin(F, (0, .86, 0), (.62, .1, 1.1), 'cuir', '#3d5a5a', .3); coussin(F, (0, .87, -.78), (.4, .1, .4), 'cuir', '#3d5a5a', .4); coussin(F, (0, .86, .86), (.5, .09, .56), 'cuir', '#3d5a5a', .3); [F.boite((x, .86, -.2), (.36, .03, .14), 'cuir', '#3d5a5a', .01) for x in (-.5, .5)]; return F
@meuble()
def chariot(): F = Forme(); [F.boite((0, y, 0), (.62, .03, .42), 'metal', '#aab2bc', .008) for y in (.3, .8)]; [F.cyl((x, .06, z), (x, .92, z), .013, n=8, mat='metal', col=METAL) for x in (-.29, .29) for z in (-.19, .19)]; [F.boule((x, .045, z), .045, 8, 'plastique', SOMBRE) for x in (-.29, .29) for z in (-.19, .19)]; F.boite((-.1, .83, 0), (.3, .03, .22), 'metal', '#c9d2da', .008); [F.boite((-.18 + i * .05, .85, .0), (.012, .008, .16), 'metal', '#e6ecf2', .002) for i in range(4)]; F.tour((.2, .815, .05), [(0, 0), (.05, 0), (.05, .1), (.02, .12), (.02, .15)], 10, 'plastique', '#a86a4a'); F.boule((.18, .35, 0), (.12, .06, .1), 8, 'tissu', '#d6dad6', bruit=.2); return F
@meuble()
def tiroirs(n=3, k=3):
    F = Forme(); L, HT = n * .82, k * .74 + .16; F.boite((0, HT / 2, -.05), (L + .1, HT, .7), 'metal_peint', '#6a7484', .014)
    for i in range(n):
        for j in range(k): x, y = -L / 2 + .41 + i * .82, .45 + j * .74; F.boite((x, y, .31), (.74, .66, .05), 'metal', '#a4aebc', .016); F.boite((x, y - .16, .36), (.3, .03, .05), 'metal', '#5a6474', .008); F.boite((x + .2, y + .18, .338), (.16, .09, .006), 'papier', '#dcd8c8', .001)
    return F
@meuble('propre')
def tiroir_ouvert(): F = Forme(); F.boite((0, .45, .7), (.7, .05, 1.5), 'metal', '#a4aebc', .01); [F.boite((x, .51, .7), (.02, .1, 1.5), 'metal', '#8a94a4', .006) for x in (-.35, .35)]; F.boite((0, .47, 1.46), (.74, .66, .05), 'metal', '#a4aebc', .016); F.boite((.0, .52, .6), (.56, .07, 1.2), 'tissu', '#c9cfcf', .03); F.solide((0, .45, .75), (.74, .5, 1.5)); return F
@meuble(None, False)
def vitrail(l=1.5, h=2.9, graine=0):
    F = Forme(); q = np.random.default_rng(graine); C = ['#3a5ac2', '#7a3ac2', '#c2453a', '#e0a83a', '#3aa288', '#2a3a8a']; nx, ny = 4, 8; X = np.linspace(-l / 2, l / 2, nx + 1); Y = np.linspace(-h / 2, h / 2, ny + 1); J = lambda i, j: (X[i] + (q.uniform(-.09, .09) if 0 < i < nx else 0), Y[j] + (q.uniform(-.08, .08) if 0 < j < ny else 0)); G = [[J(i, j) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]; dx, dy = (i + .5) / nx - .5, (j + .5) / ny - .62; co = '#f2d27a' if dx * dx + dy * dy * 1.4 < .035 else C[q.integers(len(C))]
            for T_ in ((a, b, c), (a, c, d)): v = [(x, y, 0) for x, y in T_]; F.mail(v, [(0, 1, 2), (0, 2, 1)], 'uni', nuance(co, q.uniform(.7, 1.15)), False, lueur=.5)
            F.tube([(*a, 0), (*b, 0)], .014, 4, 'metal', '#1a1822'); F.tube([(*a, 0), (*d, 0)], .014, 4, 'metal', '#1a1822')
    [F.boite(c, t, 'pierre', '#6d6474', .01) for c, t in (((0, h / 2, 0), (l, .08, .2)), ((0, -h / 2, 0), (l, .08, .2)), ((-l / 2, 0, 0), (.08, h, .2)), ((l / 2, 0, 0), (.08, h, .2)))]; return F
@meuble()
def banc_eglise(l=2.6): F = Forme(); F.boite((0, .44, 0), (l, .05, .4), 'bois', '#5d4438', .01, bois=0); F.boite((0, .74, -.2), (l, .56, .05), 'bois', '#5d4438', .012, (-6, 0, 0), bois=0); [F.boite((x, .46, -.04), (.07, .9, .52), 'bois', '#4a352e', .02, bois=1) for x in (-l / 2, l / 2)]; return F
@meuble()
def autel(): F = Forme(); F.boite((0, .48, 0), (2., .94, .8), 'pierre', '#8d8494', .02); F.boite((0, .99, 0), (2.3, .1, .96), 'pierre', '#a59cac', .02); F.boite((0, .8, .41), (.8, .5, .02), 'velours', '#5a2f4a', .006); F.boite((0, 1.05, .0), (.7, .015, .97), 'velours', '#5a2f4a', .004); return F
@meuble('propre')
def ange(col='#a9a4b4'):
    F = Forme(); F.boite((0, .35, 0), (.8, .7, .8), 'pierre', nuance(col, .8), .03); F.boite((0, .74, 0), (.92, .1, .92), 'pierre', col, .02); F.tour((0, .78, 0), [(.32, 0), (.26, .3), (.17, .7), (.2, .95), (.1, 1.12), (0, 1.14)], 14, 'pierre', col); F.boule((0, 2.05, .04), (.13, .16, .14), 12, 'pierre', col); F.tube([(-.17, 1.72, .02), (-.2, 1.5, .16), (-.04, 1.52, .26)], .05, 7, 'pierre', col); F.tube([(.17, 1.72, .02), (.2, 1.5, .16), (.04, 1.52, .26)], .05, 7, 'pierre', col)
    for s in (-1, 1): v = [(s * .06, 1.75, -.14), (s * .4, 2.25, -.3), (s * .78, 2.1, -.36), (s * .7, 1.5, -.32), (s * .46, 1.05, -.24), (s * .2, 1.2, -.16)]; [F.mail([v[0], v[i], v[i + 1]], [(0, 1, 2), (0, 2, 1)], 'pierre', col, False) for i in range(1, 5)]
    F.solide((0, .9, 0), (.9, 1.8, .9)); return F
@meuble('propre')
def fontaine():
    F = Forme(); F.tour((0, 0, 0), [(1.3, 0), (1.34, .08), (1.24, .14), (1.24, .46), (1.34, .52), (1.34, .58), (1.12, .58), (1.12, .2), (0, .2)], 22, 'pierre', '#7f7888'); F.tour((0, .2, 0), [(.22, 0), (.14, .2), (.12, .7), (.5, .86), (.54, .94), (.46, .94), (.1, .86), (0, .86)], 18, 'pierre', '#8d8696'); F.cyl((0, .2, 0), (0, .34, 0), 1.12, n=22, mat='encre', col='#161224'); [F.boule((math.cos(a) * 1.25, .56, math.sin(a) * 1.25), (.16, .05, .1), 7, 'herbe', '#4a5f48', bruit=.3) for a in (.4, 1.9, 3.1, 4.6)]; F.solide((0, .3, 0), (2.2, .6, 2.2)); return F
@meuble('propre')
def ascenseur(ouvert=0):
    F = Forme(); [F.boite(c, t, 'metal', '#8c949c', .012) for c, t in (((-.72, 1.15, .02), (.12, 2.3, .16)), ((.72, 1.15, .02), (.12, 2.3, .16)), ((0, 2.36, .02), (1.56, .16, .16)))]
    F.boite((0, 1.14, -.03), (1.32, 2.28, .02), 'uni', '#0b0a12', .002); [F.boite((s * (.33 + ouvert * .16), 1.14, .0), (.64 - ouvert * .3, 2.26, .04), 'metal', '#a4acb4', .008, (0, 0, s * ouvert * 2)) for s in (-1, 1)]; F.boite((.98, 1.2, .02), (.14, .26, .03), 'metal', '#6a727c', .006); F.cyl((.98, 1.24, .03), (.98, 1.24, .05), .028, n=10, mat='uni', col='#ff5a4a', lueur=.5); F.panneau_image((0, 1.5, .03), .5, .36, 'interdit'); F.solide((0, 1.2, 0), (1.6, 2.4, .12)); return F
@meuble('propre')
def gravats(graine=0, t=1.):
    F = Forme(); q = np.random.default_rng(graine); [F.boite((q.normal(0, .35) * t, q.uniform(.04, .3) * t, q.normal(0, .3) * t), (q.uniform(.12, .42) * t, q.uniform(.08, .2) * t, q.uniform(.12, .34) * t), ('beton', 'platre', 'brique')[q.integers(3)], ('#8d8a90', '#a9aaa4', '#7a5a56')[q.integers(3)], .012, tuple(q.uniform(-40, 40, 3))) for _ in range(15)]; F.solide((0, .16 * t, 0), (.8 * t, .32 * t, .7 * t)); return F
@meuble(None)
def papiers(graine=0, n=9): F = Forme(); q = np.random.default_rng(graine); [F.boite((q.uniform(-.8, .8), .006 + i * .0016, q.uniform(-.7, .7)), (.21, .003, .29), 'papier', ('#dcd8c8', '#cfd3cc', '#d8cfb8')[q.integers(3)], .0005, (0, q.uniform(0, 360), 0)) for i in range(n)]; return F
@meuble(None)
def dalles_tombees(graine=0):
    F = Forme(); q = np.random.default_rng(graine); [F.boite((q.uniform(-.7, .7), .03 + i * .02, q.uniform(-.6, .6)), (.56 * q.uniform(.5, 1), .025, .56 * q.uniform(.5, 1)), 'dalle', '#9aa39d', .004, (q.uniform(-9, 9), q.uniform(0, 90), q.uniform(-9, 9))) for i in range(5)]; return F
@meuble(None, False)
def cables(l=1.4, n=4, graine=0): F = Forme(); q = np.random.default_rng(graine); [F.tube([(q.uniform(-.2, .2), 0, q.uniform(-.2, .2)), (q.uniform(-.25, .25), -l * .5, q.uniform(-.25, .25)), (q.uniform(-.4, .4), -l * q.uniform(.7, 1.1), q.uniform(-.4, .4))], .011, 5, 'plastique', (SOMBRE, '#7a3a3a', '#3a4a6a')[i % 3]) for i in range(n)]; F.boite((0, -.02, 0), (.56, .02, .56), 'uni', '#0c0b12', .002); return F
@meuble(None)
def tuyaux(l=4., col='#7a6a62'): F = Forme(); [(F.cyl((-l / 2, y, z), (l / 2, y, z), r, n=10, mat='metal_peint', col=c), [F.cyl((x, y, z), (x + .06, y, z), r * 1.3, n=10, mat='metal', col=METAL) for x in np.arange(-l / 2, l / 2, 1.3)]) for y, z, r, c in ((0, 0, .06, col), (-.02, .17, .04, '#5a7480'), (.02, .29, .03, '#8a4a44'))]; return F
@meuble()
def etagere_medic(graine=0, l=1.4):
    F = Forme(); q = np.random.default_rng(graine); [F.boite((x, .95, 0), (.03, 1.9, .34), 'metal_peint', '#8a9a98', .006) for x in (-l / 2, l / 2)]; F.boite((0, .95, -.165), (l, 1.9, .015), 'metal_peint', '#74827f', .004)
    for k in range(5):
        y = .12 + k * .42; F.boite((0, y, 0), (l, .025, .34), 'metal_peint', '#8a9a98', .004); x = -l / 2 + .08
        while x < l / 2 - .08:
            if q.random() < .72:
                if q.random() < .55: c = ('#a86a3a', '#c9c2b0', '#5a86a0', '#7a5a86')[q.integers(4)]; hh = q.uniform(.09, .17); F.tour((x, y + .013, q.uniform(-.05, .08)), [(.032, 0), (.034, hh * .75), (.018, hh * .85), (.02, hh), (0, hh)], 6, 'plastique', c)
                else: F.boite((x, y + .08, q.uniform(-.04, .06)), (.08, .13, .1), 'papier', ('#d6d2c4', '#b8564a', '#5a7a9a', '#d8b86a')[q.integers(4)], .004, (0, q.uniform(-20, 20), 0))
            x += q.uniform(.08, .14)
    return F
@meuble()
def classeurs(n=4, col='#7c8288'): F = Forme(); F.boite((0, .66, 0), (.5, 1.32, .6), 'metal_peint', col, .012); [(F.boite((0, .18 + i * .32, .3 + (i == 2) * .16), (.45, .29, .03), 'metal_peint', nuance(col, 1.1), .008), F.boite((0, .2 + i * .32, .325 + (i == 2) * .16), (.16, .025, .02), 'metal', METAL, .004), F.boite((0, .27 + i * .32, .32 + (i == 2) * .16), (.14, .05, .004), 'papier', '#dcd8c8', .001)) for i in range(4)]; F.boite((0, .8, .36), (.42, .2, .14), 'papier', '#d8cfb8', .01); return F
@meuble()
def rayonnage(graine=0, l=2.2):
    F = Forme(); q = np.random.default_rng(graine); [F.boite((x, 1.15, z), (.05, 2.3, .05), 'metal_peint', '#5f5a62', .006) for x in (-l / 2, l / 2) for z in (-.22, .22)]
    for k in range(5):
        y = .12 + k * .5; F.boite((0, y, 0), (l, .035, .5), 'bois', '#7a624e', .006, bois=0); x = -l / 2 + .2
        while x < l / 2 - .15 and k < 5: w = q.uniform(.2, .34); q.random() < .82 and (F.boite((x, y + .15, .02), (w - .03, .27, .4), 'papier', ('#a88a66', '#8f7a5e', '#6d7a86', '#9a7060')[q.integers(4)], .01, (0, q.uniform(-5, 5), 0)), F.boite((x, y + .16, .223), (w * .5, .08, .004), 'papier', '#e0d8c4', .001)); x += w
    return F
@meuble(None)
def lustre_mort(): F = Forme(); F.cyl((0, 0, 0), (0, -1.2, 0), .015, n=6, mat='metal', col=SOMBRE); F.tour((0, -1.5, 0), [(.0, 0), (.9, .04), (.94, .1), (.88, .12), (0, .3)], 22, 'metal_peint', '#5a6460'); [F.tour((math.cos(a) * .6, -1.6, math.sin(a) * .6), [(0, 0), (.09, .02), (.11, .08), (.06, .12)], 10, 'uni', '#c9cfc4') for a in np.arange(0, 6.2, 1.047)]; return F
@meuble('propre')
def guichet():
    F = Forme(); A_ = np.linspace(.35, 2.79, 11)
    for a, b in zip(A_[:-1], A_[1:]):
        c = (a + b) / 2; x, z = math.cos(c) * 2.7, math.sin(c) * 2.7 - 1.6; L = 2 * 2.72 * math.sin((b - a) / 2) + .02; r = 90 - math.degrees(c); F.boite((x, .52, z), (L, 1.04, .5), 'bois', '#6a5a58', .008, (0, r, 0), bois=1); F.boite((x, 1.07, z), (L + .03, .06, .64), 'pierre', '#a4aca6', .012, (0, r, 0)); F.solide((x, .53, z), (L, 1.08, .56), (0, r, 0)); F.boite((x + math.cos(c) * .262, .55, z + math.sin(c) * .262), (L - .06, .16, .012), 'metal_peint', '#4f7a72', .004, (0, r, 0))
    return F
@meuble('propre')
def ambulance():
    F = Forme(); c = '#c9cdd0'; F.boite((0, 1.35, -.5), (2., 1.9, 3.4), 'metal_peint', c, .08); F.boite((0, .95, 1.75), (1.94, 1.1, 1.3), 'metal_peint', c, .1); F.boite((0, 1.72, 1.3), (1.8, .7, .5), 'metal_peint', c, .1, (-24, 0, 0)); F.boite((0, 1.7, 1.56), (1.56, .56, .04), 'uni', '#171a26', .01, (-24, 0, 0)); [F.boite((x, 1.1, -.5), (.012, .22, 3.3), 'uni', '#b03a34', .002) for x in (-1.008, 1.008)]; [F.panneau_image((x, 1.75, -.7), .7, .7, 'pharmacie', 90 * (1 if x > 0 else -1)) for x in ()]; [F.boite((x, 1.7, -.4), (.014, t1, t2), 'uni', '#b03a34', .002) for x in (-1.01, 1.01) for t1, t2 in ((.6, .2), (.2, .6))]
    [F.cyl((x - .1, .36, z), (x + .1, .36, z), .36, n=16, mat='plastique', col='#1c1a24') for x in (-.92, .92) for z in (-1.4, 1.6)]; F.boite((0, 2.38, .7), (1.2, .14, .3), 'plastique', '#5a7ac2', .03); [F.boite((x, .85, 2.4), (.3, .18, .04), 'uni', '#d8dcc8', .01) for x in (-.65, .65)]; F.boite((0, .5, 2.44), (1.9, .2, .12), 'plastique', SOMBRE, .03); F.solide((0, 1.1, 0), (2., 2.2, 4.6)); return F
# ── objets du script ──
@meuble(None)
def regard(rit=1, cote=1):
    """Symbole du Sourire peint à l'encre : visage rond qui regarde d'un côté (vers +X si cote = 1), souriant ou triste."""
    F = Forme(); E = 'encre'; c = '#0d0a14'; q = np.random.default_rng(3 + rit * 2 + cote); arc = lambda a, b, r, n=26, cx=0, cy=0: [(cx + math.cos(t) * r, cy + math.sin(t) * r, .008) for t in np.linspace(a, b, n)]; F.tube([(math.cos(t) * (.36 + .006 * math.sin(t * 5)), math.sin(t) * (.36 + .008 * math.cos(t * 3)), .006) for t in np.linspace(-.25, 6.4, 44)], [.014 + .007 * math.sin(i * .5) ** 2 for i in range(44)], 5, E, c)
    for x in (-.13, .13): F.tube([(x + math.cos(t) * .085, .08 + math.sin(t) * .1, .007) for t in np.linspace(0, 6.4, 20)], .009, 5, E, c); F.boule((x + cote * .042, .075, .006), (.04, .055, .008), 10, E, c)
    F.tube(arc(math.pi + .35, 6.283 - .35, .2, 18, 0, .02) if rit else arc(.45, math.pi - .45, .2, 18, 0, -.36), [.006 + .012 * math.sin(math.pi * i / 17) for i in range(18)], 5, E, c)
    if rit: [F.tube([(math.cos(t) * .16, .02 + math.sin(t) * .19, .007), (math.cos(t) * .2, .02 + math.sin(t) * .24, .007)], .005, 4, E, c) for t in np.linspace(math.pi + .6, 6.283 - .6, 6)]
    [F.tube([(x, y, .006), (x + .004, y - L * .6, .008), (x, y - L, .006)], [.009, .006, .008], 5, E, c) for x, y, L in ((-.2, -.3, .22), (.05, -.36, .34), (.24, -.27, .16))]; return F
@meuble(None)
def cierge(allume=1): F = Forme(); F.tour((0, 0, 0), [(.06, 0), (.065, .012), (.03, .02)], 12, 'metal', '#8d7a56'); F.cyl((0, .015, 0), (0, .2, 0), .024, .022, 10, 'uni', '#efe6d2'); F.tube([(.022, .19, .0), (.026, .12, .004), (.025, .06, 0)], .006, 5, 'uni', '#e6dcc4'); F.cyl((0, .2, 0), (0, .222, 0), .003, n=5, mat='uni', col='#17131f'); allume and F.boule((0, .245, 0), (.013, .034, .013), 8, 'uni', '#ffc65a', lueur=1.); return F
@meuble(None)
def flacon(col='#4ac28a'): F = Forme(); F.tour((0, 0, 0), [(0, 0), (.045, 0), (.05, .02), (.05, .12), (.02, .16), (.02, .19)], 12, 'plastique', col, .3); F.cyl((0, .19, 0), (0, .22, 0), .024, n=10, mat='plastique', col=SOMBRE); F.boite((0, .07, .049), (.06, .06, .004), 'papier', '#e6e2d2', .001); return F
@meuble(None)
def telephone(): F = Forme(); F.boite((0, .035, 0), (.24, .07, .2), 'plastique', '#c2303e', .02); F.boite((0, .08, -.03), (.2, .04, .09), 'plastique', '#9a2632', .014); F.tour((0, .07, .045), [(0, .01), (.055, .01), (.06, 0)][::-1], 16, 'plastique', '#e6e2d2'); [F.cyl((math.cos(a) * .038, .078, .045 + math.sin(a) * .038), (math.cos(a) * .038, .083, .045 + math.sin(a) * .038), .008, n=8, mat='uni', col='#17131f') for a in np.arange(.3, 5.9, .62)]; F.tube([(-.12, .12, -.03), (-.09, .135, -.03), (.09, .135, -.03), (.12, .12, -.03)], .018, 8, 'plastique', '#c2303e'); [F.cyl((x, .125, -.03), (x, .095, -.03), .034, .038, 12, 'plastique', '#c2303e') for x in (-.115, .115)]; F.tube([(-.12, .04, .06), (-.2, .02, .1), (-.22, .02, .02), (-.3, .015, .04), (-.36, .015, -.06)], .007, 5, 'plastique', SOMBRE); return F
@meuble()
def coffret(ouvert=0):
    F = Forme(); F.boite((0, .62, -.02), (.9, 1.24, .4), 'metal_peint', '#5f6a72', .02); F.boite((0, 1.27, 0), (.98, .06, .48), 'metal_peint', '#4a545c', .012)
    if ouvert: F.boite((0, .72, .185), (.78, .9, .01), 'uni', '#0d0c14', .002); F.boite((-.62, .72, .36), (.5, .92, .04), 'metal_peint', '#75818a', .012, (0, 62, 0)); F.boite((0, .5, .1), (.7, .02, .2), 'metal', METAL, .004)
    else: F.boite((0, .72, .19), (.8, .94, .04), 'metal_peint', '#75818a', .014)
    if not ouvert: [(F.cyl((-.27 + i * .18, .92, .2), (-.27 + i * .18, .92, .25), .075, .07, 16, 'metal', '#c9a85a'), [F.boite((-.27 + i * .18 + math.cos(a) * .074, .92 + math.sin(a) * .074, .23), (.014, .014, .03), 'metal', '#8d7436', .003) for a in np.arange(0, 6.2, .785)]) for i in range(4)]; F.cyl((0, .55, .2), (0, .55, .27), .05, n=14, mat='metal', col='#8a93a0'); F.tube([(-.1, .55, .28), (.1, .55, .28)], .014, 6, 'metal', '#c9d2da')
    return F
@meuble(None)
def lettre(): F = Forme(); F.boite((0, .004, 0), (.24, .004, .32), 'papier', '#efe8d6', .001, (0, 8, 0)); F.boite((.02, .008, .01), (.23, .003, .31), 'papier', '#e6dcc4', .001, (0, -6, 0)); [F.boite((.01, .0105, -.1 + i * .035), (.17 - (i % 3) * .03, .001, .006), 'uni', '#2a2233', .0002, (0, -6, 0)) for i in range(6)]; F.boule((.05, .011, .11), (.03, .003, .03), 10, 'encre', '#0d0a14'); return F
@meuble(None)
def chemise(col='#b08a5a'): F = Forme(); F.boite((0, .012, 0), (.26, .02, .35), 'papier', col, .004); F.boite((.09, .013, -.18), (.08, .014, .03), 'papier', nuance(col, 1.15), .002); F.boite((0, .024, -.04), (.15, .002, .09), 'papier', '#efe8d6', .0005); F.boite((-.03, .024, .09), (.1, .002, .05), 'uni', '#a3303a', .0005, (0, 14, 0)); return F
@meuble(None)
def robot_metal():
    F = Forme(); c, d = '#8a94a4', '#5d6676'; [F.boite((x, .06, .03), (.17, .12, .28), 'metal_peint', d, .03) for x in (-.14, .14)]; [F.cyl((x, .1, 0), (x, .46, 0), .055, .07, 10, 'metal', c) for x in (-.14, .14)]; F.boite((0, .74, 0), (.5, .56, .34), 'metal_peint', c, .06); F.boite((0, .78, .176), (.3, .3, .02), 'metal_peint', d, .012); [F.cyl((-.09 + i * .09, .84, .186), (-.09 + i * .09, .84, .2), .026, n=10, mat='uni', col=k, lueur=.8) for i, k in enumerate(('#ff6a5a', '#ffd06a', '#7bf0a8'))]; [F.boite((0, .68 + i * .035, .19), (.2, .012, .006), 'uni', '#17131f', .001) for i in range(3)]
    F.cyl((0, 1.02, 0), (0, 1.1, 0), .07, n=12, mat='metal', col=d); F.boite((0, 1.27, 0), (.4, .34, .34), 'metal_peint', c, .07); F.boite((0, 1.29, .165), (.32, .17, .02), 'uni', '#11131d', .01); [F.cyl((x, 1.3, .176), (x, 1.3, .184), .042, n=14, mat='uni', col='#7be0ff', lueur=1.) for x in (-.08, .08)]; F.tube([(-.05, 1.215, .182), (0, 1.205, .184), (.05, 1.215, .182)], .006, 5, 'uni', '#7be0ff', lueur=.8); F.cyl((.12, 1.44, 0), (.12, 1.62, 0), .008, n=6, mat='metal', col=METAL); F.boule((.12, 1.64, 0), .026, 8, 'uni', '#ff6a5a', lueur=.9); [F.cyl((x, 1.27, 0), (x * 1.22, 1.27, 0), .07, n=12, mat='metal', col=d) for x in (-.2, .2)]
    F.tube([(-.27, .95, 0), (-.4, .74, .04), (-.36, .52, .16)], [.055, .045, .045], 8, 'metal', c); F.boule((-.36, .48, .18), .065, 9, 'metal_peint', d); F.tube([(.27, .95, 0), (.44, .92, .1), (.36, 1.18, .18)], [.055, .045, .045], 8, 'metal', c); F.boule((.33, 1.22, .18), .065, 9, 'metal_peint', d); F.tube([(.3, 1.1, .24), (.29, 1.24, .2), (.29, 1.38, .2)], .022, 8, 'plastique', '#c2303e'); return F
@meuble(None)
def robot_brule():
    F = Forme(); c, d = '#3a3a44', '#24232d'; F.boite((0, .3, 0), (.5, .5, .34), 'metal_peint', c, .06, (-14, 0, 6)); F.boite((.12, .66, .08), (.4, .34, .34), 'metal_peint', c, .07, (24, 18, 22)); [F.cyl((.02 + i * .16, .67 + i * .06, .25), (.02 + i * .16, .67 + i * .06, .262), .042, n=12, mat='uni', col='#17131f') for i in range(2)]; F.tube([(-.25, .4, 0), (-.5, .2, .2), (-.6, .05, .4)], .05, 8, 'metal', d); F.tube([(.25, .4, 0), (.5, .14, .3), (.7, .06, .24)], .05, 8, 'metal', d); [F.tube([(x, .14, .1), (x * 1.6, .1, .46), (x * 1.7, .06, .7)], .06, 8, 'metal', d) for x in (-.14, .16)]; F.boule((0, .52, .05), (.3, .2, .22), 10, 'encre', '#0d0a14', bruit=.3, graine=4); [F.tube([(x, .5, .1), (x * 1.5, .2, .3), (x * 2, .02, .5)], [.04, .03, .05], 6, 'encre', '#0d0a14') for x in (-.2, .05, .26)]; return F
@meuble(None)
def flaque(graine=0):
    """Matière noire au sol, rayon 1 environ (échelle libre)."""
    q = np.random.default_rng(graine); F = Forme(); n = 26; R0 = [1 + .13 * math.sin(i / n * 6.283 * 3 + graine) + q.uniform(-.1, .12) for i in range(n)]; V = [(0, .05, 0)] + [(math.cos(i / n * 6.283) * R0[i] * k, y, math.sin(i / n * 6.283) * R0[i] * k) for k, y in ((.55, .045), (.86, .03), (1., .002)) for i in range(n)]; T_ = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for a in range(2):
        for i in range(n): p, q_, r, s = 1 + a * n + i, 1 + a * n + (i + 1) % n, 1 + (a + 1) * n + i, 1 + (a + 1) * n + (i + 1) % n; T_ += [(p, q_, s), (p, s, r)]
    F.mail(V, T_, 'encre', '#0b0812'); [F.boule((math.cos(a) * r, .03, math.sin(a) * r), (b, b * .7, b), 8, 'encre', '#120d1c') for a, r, b in ((.6, .3, .1), (2.4, .5, .07), (4.2, .42, .12), (5.4, .66, .06))]; return F
@meuble(None)
def levier(): F = Forme(); F.boite((0, 0, .04), (.26, .5, .08), 'metal_peint', '#6a7078', .012); F.boite((0, 0, .085), (.06, .34, .02), 'uni', '#17131f', .003); F.cyl((0, -.02, .08), (0, .16, .26), .018, n=8, mat='metal', col=METAL); F.boule((0, .17, .27), .042, 10, 'plastique', '#c2303e'); F.cyl((.08, .2, .08), (.08, .2, .1), .022, n=10, mat='uni', col='#ff5a4a', lueur=1.); return F
@meuble()
def douche_urgence():
    """Poste de désinfection : douche de sécurité et rince-œil."""
    F = Forme(); F.cyl((0, 0, -.1), (0, .03, -.1), .3, n=18, mat='metal_peint', col='#3f7a62'); F.tube([(0, 0, -.1), (0, 2.2, -.1), (0, 2.28, .0), (0, 2.28, .42)], .03, 8, 'metal_peint', '#4aa27e'); F.tour((0, 2.12, .42), [(.17, 0), (.18, .03), (.05, .14), (0, .15)], 16, 'metal_peint', '#4aa27e'); F.tour((0, .98, .1), [(0, .02), (.12, .02), (.17, .09), (.19, .09), (.13, 0)][::-1], 16, 'metal', '#a4b4b0'); F.cyl((0, .98, -.1), (0, 1., .1), .02, n=8, mat='metal_peint', col='#4aa27e'); [F.cyl((x, 1.04, .1), (x, 1.12, .1), .02, n=8, mat='plastique', col='#e6d86a') for x in (-.05, .05)]; F.boite((0, 1.62, -.06), (.36, .26, .02), 'uni', '#2f8f66', .004); [F.boite((0, 1.62, -.045), t, 'uni', '#eafff4', .002) for t in ((.16, .05, .01), (.05, .16, .01))]; F.tube([(.1, 2.24, .3), (.12, 1.8, .3)], .006, 5, 'metal', METAL); F.boite((.12, 1.74, .3), (.12, .1, .02), 'plastique', '#e6d86a', .02); return F
# ── accueil ──
z = dans('accueil'); P('guichet', (0, 0, 13.6), 0)
P('tabouret', (.8, 0, 12.6), h=.6); P('chaise', (-1.2, 0, 12.4), 40); P('classeurs', (-1.9, 0, 10.7), 0); P('classeurs', (-1.35, 0, 10.7), 0); P('classeurs', (1.7, 0, 10.7), 6); P('lustre_mort', (0, HA, 19.4)); P('enseigne', (0, 3.45, 8.14), 0, img='infirmerie', l=1.6, h=.5, lueur=.0); P('horloge', (4.6, 3.1, 8.1), 0); [m.fixe.boite((x, HA - .02, 14.5), (.09, .14, 5.8), 'metal_peint', '#3c4648', .01) for x in np.linspace(-3.4, 3.4, 6)]; [m.fixe.boite((0, HA - .02, z_), (6.8, .12, .08), 'metal_peint', '#3c4648', .01) for z_ in np.linspace(11.6, 17.4, 5)]; [m.fixe.boite((x, HA + .03, z_), (1.28, .012, 1.36), VERRE, '#8a9ac0', .001) for x, z_ in ((-2.72, 12.32), (-1.36, 12.32), (2.72, 12.32), (-2.72, 15.2), (2.72, 13.8), (2.72, 16.7), (0, 16.7))]
for x in (-6.2, 6.2):
    for z_ in (11.4, 17.2): P('pilier', (x, 0, z_), 0, h=HA, t=.5, mat='platre', col='#aeb6ac')
[P('banc', (x, 0, z_), r, l=2., col='#5f7a78') for x, z_, r in ((-8.3, 14.6, 90), (-8.3, 19.6, 84), (8.3, 15.4, -90), (3.6, 20.6, 172))]; P('banc', (-3.6, 0, 20.2), 196, l=2., col='#5f7a78')
P('fauteuil_roulant', (6.9, 0, 19.7), -140); P('brancard', (-7.4, 0, 9.4), 78); P('brancard', (7.6, 0, 9.9), -96, forme=0); P('distributeur', (8.55, 0, 18.4), -90, teinte='#8f9a96'); P('plante', (-8.4, 0, 21.4), h=1.4, col='#6a6a4e', graine=4); P('plante', (8.4, 0, 21.3), h=1.2, col='#6a644e', graine=8); P('poubelle', (3.6, 0, 9.)); P('carton', (-6.6, 0, 21.2), 24); P('caisse', (4.9, 0, 21.3), 12)
[P('papiers', (x, 0, z_), r, graine=i % 4) for i, (x, z_, r) in enumerate(((-2.6, 16.8, 0), (3.2, 18.6, 60), (-5., 12.8, 130), (5.2, 13.2, 200), (0, 9.6, 20)))]; [P('gravats', (x, 0, z_), r, graine=i, t=t) for i, (x, z_, r, t) in enumerate(((2.9, 16.9, 0, 1.2), (-2.7, 17.9, 40, .9), (4.7, 11.8, 80, .7)))]; P('dalles_tombees', (1.4, 0, 18.1), 0); P('dalles_tombees', (-1.6, 0, 16.2), 50, graine=2); [P('cables', (x, HA, z_), 0, l=2., graine=i) for i, (x, z_) in enumerate(((-3.2, 13.), (3.1, 16.4), (-2.2, 17.2)))]
TAS = [(-6.6, 13.9, 20), (-4.4, 17.4, 80), (3.9, 14.9, -30), (6.6, 12.8, 120), (4.2, 18.9, 200), (-6.9, 18.6, 250)]
[P('tas_os', (x, 0, z_), r, graine=i % 2) for i, (x, z_, r) in enumerate(TAS)]; [P('crane', (x, 0, z_), r) for x, z_, r in ((-2.2, 19.3, 60), (1.9, 20.4, -130), (5.2, 16.7, 20), (-7.8, 16.4, 100), (2.6, 9.4, 200))]
for x, r in ((-5.6, 0), (5.6, 0)): P('fenetre', (x, 2.6, 22), 180, l=3., h=3.2, nx=4, ny=4, col='#5a625e'); [m.fixe.boite((x + dx, y, 21.86), (3.3, .2, .04), 'bois', '#6a5648', .006, (0, 0, a), bois=0) for dx, y, a in ((0, 1.6, 4), (.1, 2.7, -7), (-.1, 3.7, 3))]
m.bloc((0, 1.35, 22), (2.6, 2.7, .3)); [m.fixe.boite((x, 1.3, 21.98), (1.2, 2.6, .07), 'metal_peint', '#4a5854', .012) for x in (-.62, .62)]; [m.fixe.boite((0, y, 21.86), (3., .2, .05), 'bois', '#6a5648', .006, (0, 0, a), bois=0) for y, a in ((.8, 5), (1.5, -6), (2.2, 3))]; P('enseigne', (0, 2.98, 21.84), 180, l=.8, h=.3, lueur=.5)
P('affiche', (-8.9, 1.9, 10.2), 90, img='disparu'); P('affiche', (-8.9, 1.85, 16.8), 90, img='silence', l=.6); P('cadre', (8.9, 2., 10.4), -90, img='plan', l=1.2, h=.88); P('affiche', (8.9, 1.9, 16.9), -90, img='main', l=.5, h=.5); [P('decalque', (x, .008, z_), (-90, 0, r), l=l, img=im) for x, z_, r, l, im in ((-3., 14.8, 20, 2.6, 'encre2'), (4.8, 16.6, 100, 2.2, 'encre0'), (-6., 10.6, 60, 1.6, 'encre1'), (.4, 17.4, 0, 1.8, 'encre1'))]; [P('decalque', (x, y, 8.1), 0, l=l, img=im) for x, y, l, im in ((-6.2, 2.9, 2.2, 'fissure'), (6.3, 1.9, 1.3, 'main'))]; [P('decalque', (sx * 8.9, y, z_), -90 * sx, l=l, h=h_, img=im) for sx, y, z_, l, h_, im in ((-1, 4., 13.4, 1.8, 2.8, 'coulure'), (1, 4., 20., 1.8, 2.8, 'coulure'), (1, 2.6, 13.6, 2., 2., 'fissure'))]
[P('tuyaux', (0, HA - .35, z_), 0, l=17.6) for z_ in (9.,)]
# ── couloirs ──
for x, z_, r, im, l in ((-13.9, 2.9, 90, 'courir', .5), (13.9, -.2, -90, 'infirmerie', .9), (-7.4, 7.88, 180, 'silence', .55), (6.4, 4.92, 0, 'danger', .5), (-12.2, -11.9, 0, 'interdit', .7), (13.9, -7., -90, 'disparu', .5), (10.6, -8.88, 180, 'plan', .8)): P('affiche', (x, 1.75, z_), r, img=im, l=l, h={'interdit': .48, 'plan': .58, 'infirmerie': .3, 'danger': .44}.get(im, 0.))
for i, z_ in enumerate(d3): P('enseigne', (-13.88, 1.95, z_ + .82), 90, img=f'n10{1 + i}', l=.26, h=.18, lueur=.05); P('enseigne', (13.88, 1.95, z_ - .82), -90, img=f'n10{4 + i}', l=.26, h=.18, lueur=.05)
P('brancard', (-12.9, 0, -4.6), 4, forme=1); P('fauteuil_roulant', (11.5, 0, -6.1), 210); P('perfusion', (-11.3, 0, -.6)); P('chariot', (13.3, 0, .8), 90); P('brancard', (4.4, 0, -11.2), 88); P('fauteuil_roulant', (-7.2, 0, -9.5), 140, col='#6a4a4a'); P('banc', (-9., 0, 7.6), 180, l=1.8, col='#5f7a78'); P('banc', (7.4, 0, 7.6), 180, l=1.8, col='#5f7a78'); P('poubelle', (11.3, 0, 4.2)); P('radiateur', (9.4, 0, 7.86), 180, l=1.2)
[P('papiers', (x, 0, z_), r, graine=i % 4) for i, (x, z_, r) in enumerate(((-12.2, 2.6, 0), (12.6, -3.4, 90), (-1.4, 6.4, 40), (6.4, -10.4, 10), (-9.6, -10.2, 200)))]; [P('gravats', (x, 0, z_), r, graine=3 + i, t=t) for i, (x, z_, r, t) in enumerate(((13.2, -10.9, 0, 1.1), (-11.5, 6.9, 30, .8), (-3.2, -9.4, 70, .7), (10.2, 5.4, 10, .6)))]; [P('dalles_tombees', (x, 0, z_), r, graine=i) for i, (x, z_, r) in enumerate(((-12.5, -6.8, 0), (3.6, 6.2, 30), (12.4, 3., 70), (-5.4, -10.6, 0), (9.6, -10.6, 45)))]; [P('cables', (x, H, z_), 0, l=1.2, graine=i) for i, (x, z_) in enumerate(((-12.5, -6.9), (3.5, 6.1), (12.3, 3.1), (-5.4, -10.5)))]
[P('tuyaux', (0, H - .28, z_), r, l=27.6) for z_, r in ((-11.75, 0),)]; P('tuyaux', (13.7, H - .28, -2), -90, l=13.4, col='#6a7a72')
[P('decalque', (x, .008, z_), (-90, 0, r), l=l, img=im) for x, z_, r, l, im in ((-12.6, -2.6, 0, 1.6, 'encre2'), (12.2, -8., 40, 1.8, 'encre0'), (1.6, 6., 90, 1.5, 'encre1'), (-8., -10.8, 0, 1.4, 'encre0'), (6., -10., 120, 2., 'encre2'))]; [P('decalque', p, r, l=l, h=h_, img=im) for p, r, l, h_, im in (((-13.9, 1.6, -7.), 90, 1.1, 1.1, 'main'), ((13.9, 1.7, -4.), -90, 1.6, 1.6, 'griffes'), ((-10.9, 2.1, 1.75), -90, 1., 1.6, 'coulure'), ((10.92, 2.2, -5.4), 90, 1.6, 1.6, 'fissure'), ((7.4, 2.2, -8.92), 180, 1.5, 1.9, 'coulure'), ((12.4, 1.8, -11.88), 0, 1.4, 1.4, 'encre0'))]
P('enseigne', (-13.86, 2.72, 6.4), 90, l=.6, h=.23, lueur=.9); P('enseigne', (13.86, 2.72, 6.4), -90, l=.6, h=.23, lueur=.9); P('enseigne', (8.4, 2.62, -11.86), 0, l=.7, h=.26, lueur=.9)
# fenêtres sur la cour
for x, l in ((-9.2, 1.9), (-6.95, 1.5), (-2.2, 2.6)): P('fenetre', (x, 1.8, 4.8), 0, l=l, h=1.9, nx=max(1, round(l)), ny=2, col='#6a7a74'); m.bloc((x, 1.8, 4.8), (l, 1.9, .1))
for x in (-8.9, -5.5, -2.1): P('fenetre', (x, 1.8, -8.8), 180, l=2.4, h=1.9, nx=2, ny=2, col='#6a7a74'); m.bloc((x, 1.8, -8.8), (2.4, 1.9, .1))
for z_, l in ((-6.6, 2.6), (.2, 2.6), (3.2, 2.)): P('fenetre', (-10.8, 1.8, z_), -90, l=l, h=1.9, nx=max(1, round(l)), ny=2, col='#6a7a74'); m.bloc((-10.8, 1.8, z_), (.1, 1.9, l))
for z_, i in ((-7.1, 0), (-4.8, 1), (2., 2)): P('vitrail', (-.2, 3.15, z_), 90, graine=i); m.bloc((-.2, 3.15, z_), (.12, 2.9, 1.5))
# ── jardin intérieur ──
dans('jardin'); bos = lambda x, z: -.03 + .05 * np.sin(x * 1.1) * np.cos(z * .9)
m.terrain(-10.8, -8.8, -.2, 4.8, bos, .6, 'herbe', lambda X, Z_, N: np.clip(np.array([70, 88, 74]) * (1 + .2 * np.sin(X * 2.3 + Z_ * 1.7))[..., None], 0, 255)); m.sol(-6.1, -4., -4.7, 4.72, .03, 'dalle', '#767c84'); m.sol(-10.72, -3.9, -6.1, -2.5, .03, 'dalle', '#767c84'); m.sol(-4.7, -2.3, -.28, -.9, .03, 'dalle', '#767c84')
P('fontaine', (-5.4, 0, -5.4)); P('ange', (-9.3, 0, 3.3), 125); P('arbre_mort', (-2.3, 0, -5.9), 30, h=6.6, graine=5); P('arbre_mort', (-9.4, 0, -7.), 200, h=5., graine=2); P('banc_public', (-2., 0, 1.4), -100); P('banc_public', (-9.6, 0, -.6), 90); [P('buisson', (x, 0, z_), i * 50, t=t, col='#4f5f4a', graine=i) for i, (x, z_, t) in enumerate(((-9.9, 4., .9), (-1.1, 4., 1.), (-1., -8., 1.1), (-7.4, -8.1, .9), (-3.6, 3.9, .7), (-10.2, -4.9, .7), (-1., -3.2, .8)))]; [P('herbe', (g.uniform(-10.5, -.6), 0, g.uniform(-8.5, 4.5)), g.uniform(0, 360), t=g.uniform(.35, .7), col='#66785a', graine=i % 4) for i in range(46)]; P('tombe', (-7.9, 0, 1.5), 40, graine=1); [P('fleurs', (x, 0, z_), 0, t=.4, cols='#c9c2e6,#8a7ab0', graine=i) for i, (x, z_) in enumerate(((-7.8, 1.1), (-6.9, -6.9), (-3.7, -6.7)))]
# ── chapelle ──
dans('chapelle'); P('autel', (5.3, .2, -7.2), 0); m.sol(1.6, -8.72, 9., -5.4, .2, 'pierre', '#8a8090'); [m.pan(o, u, v, 'pierre', '#77707f') for o, u, v in (((1.6, 0, -5.4), (7.4, 0, 0), (0, .2, 0)), ((1.6, 0, -8.72), (0, 0, 3.32), (0, .2, 0)), ((9., 0, -5.4), (0, 0, -3.32), (0, .2, 0)))]
[P('banc_eglise', (x, 0, z_), r) for x, z_, r in ((3.2, 3.2, 180), (3.2, 1.6, 180), (3.3, -.1, 174), (3.2, -3.3, 180), (7.4, 3.2, 180), (7.4, 1.6, 183), (7.5, -.1, 180), (7.4, -3.4, 180))]; m.fixe.boite((5.3, 3.6, -8.62), (.16, 2.1, .12), 'bois', '#4a352e', .01, bois=1); m.fixe.boite((5.3, 4., -8.62), (1.2, .16, .12), 'bois', '#4a352e', .01, bois=0); [P('pilier', (x, 0, z_), 0, h=HC, t=.4, mat='pierre', col='#8f8696') for x in (.5, 10.1) for z_ in (-5.9, .4)]
[m.fixe.boite((5.3, HC - .16, z_), (11., .3, .26), 'bois', '#4a352e', .02, bois=0, decoupe=1.) for z_ in (-6., -2.6, .8, 4.)]; P('decalque', (5.3, .012, -.6), (-90, 0, 90), l=9., h=1.5, img='tapis'); P('table', (9.9, 0, 3.7), -90, l=1.4, prof=.5); P('papiers', (2.4, 0, -4.4), 0, graine=2); P('gravats', (.7, 0, 3.9), 20, graine=6, t=.9); P('decalque', (8.6, .01, -4.2), (-90, 0, 20), l=1.8, img='cercle_rituel'); P('crane', (4.6, 1.24, -7.1), 20)
# ── chambres ──
def lit_mur(x, z, s, col, **k): P('lit_hopital', (x, 0, z), -90 * s, col=col, **k)
for s in (-1, 1):
    for i, zc in enumerate((4.7, -1.9, -8.6)):
        n = f's10{(1 if s < 0 else 4) + i}'; dans(n); X = s * 18; col = ('#8fa4b4', '#a49c84', '#8ca48c')[i]; P('fenetre', (s * 22, 1.75, zc), -90 * s, l=2.4, h=1.7, nx=3, ny=2, col='#6a7a74'); m.bloc((s * 22, 1.75, zc), (.1, 1.7, 2.4))
        lit_mur(s * 20.7, zc - 2.3, s, col); (n in ('s101', 's104', 's106')) and lit_mur(s * 20.7, zc + 2.2, s, col); P('perfusion', (s * 21.3, 0, zc - 1.35)); P('table_nuit', (s * 21.6, 0, zc + 1.25), -90 * s, col='#8a938e'); P('paravent', (s * 18.5, 0, zc + (1.2 if n in ('s102', 's105', 's103') else 0)), 90, col='#9ab0a8'); P('lavabo', (s * 17.4, 0, zc + 3.18), 180); P('miroir', (s * 17.4, 1.5, zc + 3.17), 180); P('decalque', (s * 16.6, .008, zc), (-90, 0, i * 50), l=1.5, img=f'encre{i}'); P('papiers', (s * 19., 0, zc - .6), i * 60, graine=i); P('decalque', (s * 19.4, 2., zc - 3.18), 0, l=1.4, h=1.8, img=('coulure', 'fissure', 'coulure')[i]); P('dalles_tombees', (s * 16., 0, zc - 2.2), i * 30, graine=i); P('cables', (s * 16., H, zc - 2.2), 0, l=.9, graine=i)
P('fauteuil_roulant', (-16., 0, 6.4), 150); P('armoire', (-19.6, 0, .98), 180, l=1.2, col='#7c8a84'); P('table', (-16., 0, -10.6), 20, l=1.2, prof=.6, col='#7a8a84'); P('tele_vieille', (-16., .76, -10.6), 60, img='tele', lueur=.7); P('fauteuil', (16.4, 0, 6.6), 200, col='#6a4a4a'); P('plante', (21.4, 0, .8), h=1., col='#6a644e', graine=3); P('tas_os', (16.6, 0, -10.9), 40, graine=1); P('chariot', (-16.4, 0, .2), 20)
# ── pharmacie ──
dans('pharmacie'); [P('etagere_medic', (x, 0, 15.75), 180, graine=i % 3) for i, x in enumerate((-16., -14.5, -13., -11.5, -10.))]; P('etagere_medic', (-16.75, 0, 14.4), 90, graine=0); P('etagere_medic', (-16.75, 0, 9.6), 90, graine=1); P('comptoir', (-12.6, 0, 12.3), 0, l=3., col='#6f8a80'); P('lampe_table', (-13.6, .95, 12.3)); P('etagere_medic', (-14.4, 0, 9.9), 90, graine=2); P('enseigne', (-9.12, 2.6, 12.2), -90, img='pharmacie', l=1.2, h=.4, lueur=.35); P('enseigne', (-8.88, 2.6, 12.2), 90, img='pharmacie', l=1.2, h=.4, lueur=.5); P('fenetre', (-17, 1.9, 12), 90, l=2., h=1.4, col='#6a7a74'); m.bloc((-17, 1.9, 12), (.1, 1.4, 2.)); P('papiers', (-11.4, 0, 10.2), 0); P('carton', (-9.7, 0, 9.), 20); P('carton', (-9.7, .45, 9.), 44, t=.34); P('decalque', (-14.6, .008, 13.8), (-90, 0, 0), l=1.6, img='encre1'); P('frigo', (-9.45, 0, 14.6), -90, teinte='#a8b4b0')
# ── archives ──
dans('archives'); [P('rayonnage', (x, 0, z_), r, graine=i % 3) for i, (x, z_, r) in enumerate(((16.7, 14.3, -90), (16.7, 11.9, -90), (16.7, 9.5, -90), (13.7, 14.6, 90), (13.7, 12.2, 90), (11., 15.7, 180)))]; P('bureau_prof', (11.2, 0, 13.4), 90, col='#6d5348'); P('lampe_table', (11.2, .78, 14.1)); P('chaise', (10.2, 0, 13.4), 70); [P('classeurs', (9.45, 0, z_), 90, col=c) for z_, c in ((9.6, '#7c8288'), (10.2, '#6f7a6c'), (14.6, '#7c8288'), (15.2, '#80746a'))]; P('papiers', (12.4, 0, 10.4), 0); P('papiers', (15.2, 0, 10.6), 90, graine=3); P('pile_livres', (11.3, .78, 12.8)); P('carton', (14.6, 0, 8.6), 14); P('carton', (15.2, 0, 8.7), -20, t=.4, ouvert=1); P('affiche', (12.4, 1.95, 15.88), 180, img='labo', l=.9, h=.38); P('decalque', (15.3, .008, 13.), (-90, 0, 0), l=1.4, img='encre0'); P('cadre', (9.12, 1.85, 13.2), 90, img='piste', l=1., h=.75)
# ── bloc ──
dans('bloc'); P('scialytique', (-9.7, H, -16.6)); P('table_op', (-9.1, 0, -16.6), 90); P('chariot', (-7.8, 0, -17.8), 20); P('chariot', (-10.6, 0, -15.), 100); P('perfusion', (-10.8, 0, -17.6)); [P('paillasse', (x, 0, -20.5), 0) for x in (-12., -9.6)]; P('armoire', (-13.6, 0, -14.4), 90, l=1.2, col='#7c9a94'); P('etagere_medic', (-13.7, 0, -18.2), 90, graine=1); [P('lavabo', (x, 0, -12.18), 180) for x in (-6.6, -5.6)]; P('paravent', (-6., 0, -15.4), 100, col='#8ab0a8'); P('brancard', (-5.3, 0, -20.2), 90, forme=1); P('decalque', (-9.4, .008, -15.6), (-90, 0, 30), l=2.4, img='encre2'); P('decalque', (-4.1, 1.7, -14.), -90, l=1.6, img='griffes'); P('tele_vieille', (-6.6, .0, -20.5), 0, img='tele', lueur=0); P('dalles_tombees', (-7., 0, -14.), 0, graine=3)
# ── ascenseurs et service ──
dans('ascenseurs'); [P('ascenseur', (x, 0, -16.9), 0, ouvert=o) for x, o in ((-2.4, 0), (-.3, 1), (1.7, 0))]; P('gravats', (-3.2, 0, -13.2), 0, graine=8, t=1.2); P('plante', (2.5, 0, -16.4), h=1.1, col='#6a644e', graine=6); P('fauteuil_roulant', (-2.4, 0, -15.3), 200); P('papiers', (.6, 0, -14.4), 0, graine=1); P('decalque', (-.3, .008, -15.8), (-90, 0, 0), l=1.9, img='encre0'); P('affiche', (-3.9, 1.8, -15.2), 90, img='plan', l=1., h=.72); P('banc', (2.65, 0, -13.6), -90, l=1.6, col='#5f7a78')
dans('service'); P('tuyaux', (-.5, 2.8, -20.7), 0, l=6.6); P('baril', (-3.4, 0, -17.6)); P('baril', (2.4, 0, -20.3), col='#7a5a4a'); P('caisse', (-.4, 0, -20.4), 8); P('caisse', (.4, 0, -20.45), -4, t=.6); P('carton', (1.2, 0, -17.6), 30); P('decalque', (-1.2, .008, -19.), (-90, 0, 0), l=1.3, img='encre1')
# ── morgue ──
dans('morgue'); [P('tiroirs', (13.55, 0, z_), -90) for z_ in (-19.4, -16.8, -14.2)]; P('tiroirs', (5., 0, -12.5), 180); [P('brancard', (x, 0, z_), r, forme=f, drap='#b8c0cc') for x, z_, r, f in ((10.6, -18.9, 90, 1), (10.4, -14.6, 86, 1), (6., -15.6, 10, 0))]; P('scialytique', (8., H, -16.6)); P('lavabo', (3.1, 0, -15.8), 90); P('chariot', (4.1, 0, -20.3), 0); P('classeurs', (3.5, 0, -14.), 90, col='#6a7484'); P('decalque', (7.4, .008, -18.4), (-90, 0, 0), l=2., img='encre1'); P('horloge', (3.12, 2.5, -16.4), 90); P('papiers', (5.6, 0, -18.), 0)
# ── quai des ambulances ──
dans('quai'); neige_ = lambda X, Z_: -.04 + .06 * np.sin(X * .7) * np.cos(Z_ * .8) + np.clip(np.abs(X - 8.4) - 6., 0, 9) * .1; m.terrain(-12, -36, 24, -21.08, neige_, 1.2, 'terre', '#4c4a58'); m.sol(3, -30, 14, -21.08, .02, 'asphalte', '#4a4a56'); P('ambulance', (12.2, 0, -26.), 8); [P('sapin', (x, 0, z_), i * 40, h=h_, neige=0, graine=i % 4) for i, (x, z_, h_) in enumerate(((-3., -25., 7.), (-1., -31., 8.), (4., -34., 9.), (10., -35., 8.), (17., -32., 8.5), (20., -26., 7.), (-8., -28., 9.), (1.6, -27.6, 5.5), (18.4, -22.6, 6.)))]; P('lampadaire', (3.4, 0, -25.5), 90); m.lampe((4.3, 4.1, -25.5), '#ffdca8', 3., 'nuit', r=.12, halo=.6); P('grille', (6., 0, -30.4), 0, l=4.); P('grille', (13., 0, -30.4), 0, l=5.); P('tombe', (15.4, 0, -29.), -20); P('caisse', (4.2, 0, -22.), 10)
m.bloc((2.6, 1.5, -26), (.3, 3, 9)); m.bloc((14.6, 1.5, -26), (.3, 3, 9)); m.bloc((8.4, 1.5, -30.6), (12, 3, .3))
# ── lumières ──
V1, V2 = '#c9ffe6', '#d8f4ff'
neons(m, P, [(-12.4, 6.4), (-7, 6.4), (0, 6.4), (7, 6.4), (12.4, 6.4)], H, 0, 1.25, V1, 'secours', mort=(1, 3)); neons(m, P, [(-12.4, 2.4), (-12.4, -3.), (12.4, 1.4), (12.4, -4.4)], H, 90, 1.2, V1, 'secours', mort=(1, 2)); neons(m, P, [(-12.4, -10.4), (-7., -10.4), (-.5, -10.4), (6., -10.4), (12., -10.4)], H, 0, 1.25, V1, 'secours', mort=(1, 4))
neons(m, P, [(-6.2, 20.), (6.2, 20.), (-7.4, 10.4), (7.4, 10.4), (0, 9.4)], HA, 0, 2.6, V1, 'secours', mort=(1, 2)); neons(m, P, [(-18, 4.7), (-18, -1.9), (-18, -8.6), (18, 4.7), (18, -1.9), (18, -8.6)], H, 90, 1.1, V2, 'secours', mort=(1, 3, 5)); neons(m, P, [(-13., 12.)], H, 0, 1.3, V2, 'secours'); neons(m, P, [(-11.4, -14.), (-6.4, -18.4)], H, 0, 1.3, V2, 'secours', mort=(1,)); neons(m, P, [(-.5, -14.4)], H, 0, 1.2, V1, 'secours'); neons(m, P, [(6.4, -14.), (9.4, -19.4)], H, 0, 1.2, '#b8d4ff', 'secours', mort=(0,)); m.lampe((-9.1, 2., -16.6), '#eafff4', 2.4, 'secours', 'spot', r=.2, cone=90, halo=.5)
for x, y, z_ in ((0, 2.75, 21.6), (-13.6, 2.55, 6.4), (13.6, 2.55, 6.4), (8.4, 2.45, -11.6)): m.lampe((x, y, z_), '#3dff9a', .07, 'secours', r=.08)
m.lampe((0, 0, 0), '#a4bcff', 2.1, 'nuit', 'soleil', r=.012, dir=(-.36, -.80, -.30)); m.lampe((0, 0, 0), '#8ea6f0', .45, 'nuit', 'soleil', r=.02, dir=(.45, -.6, .25)); m.lampe((21, 3.4, 0), '#8ea6f0', .01, 'nuit')
B1 = '#ffb45c'
for x, y, z_, f in ((2.3, .62, -7.7, .9), (8.4, .62, -7.6, .9), (2.1, .6, -5.9, .7), (5.3, 1.5, -6.7, 1.1), (9.7, 1.2, 3.9, .9)): m.lampe((x, y, z_), B1, f, 'bougies', r=.07, halo=.3)
P('lampe_table', (2.1, 1.1, 14.75), 200); m.lampe((2.1, 1.45, 14.75), '#ffbe78', 1.7, 'bougies', r=.08, halo=.3); m.lampe((-13.6, 1.3, 12.35), '#ffcf94', 1.1, 'bougies', r=.08); m.lampe((11.2, 1.15, 14.1), '#ffc684', 1.3, 'bougies', r=.08); m.lampe((-16., 1.2, -10.3), '#a9c4ff', .8, 'bougies', r=.15)
@meuble(None, False)
def gyrophare(): F = Forme(); F.cyl((0, 0, 0), (0, -.04, 0), .09, n=12, mat='metal_peint', col=SOMBRE); F.tour((0, -.16, 0), [(0, 0), (.05, .01), (.075, .06), (.075, .12)], 12, 'plastique', '#ff3a34'); return F
for x, y, z_, f in ((-5.6, HA, 14.6, 1.7), (5.6, HA, 14.6, 1.7), (-10.4, H, 6.4, .7), (4., H, 6.4, .7), (-12.4, H, -.6, .7), (12.4, H, -1.2, .7), (-9., H, -10.4, .7), (3., H, -10.4, .7), (12.4, H, 10., .7), (-13., H, 10., .7), (7., H, -16.6, .8), (-8., H, -14., .7), (-.5, H, -19., .7)): P('gyrophare', (x, y, z_)); m.lampe((x, y - .22, z_), '#ff2a20', f, 'alarme', r=.08, halo=.45)
# ── objets mobiles ──
[P.cle('porte', _nom=f'porte10{k}', num=f'10{k}', col=c, l=1.1) for k, c in ((1, '#6d8a90'), (2, '#8a8468'), (3, '#6d8a72'), (4, '#8a7280'), (5, '#6a8096'), (6, '#8a866a'))]; P.cle('porte_metal', _nom='porte_quai', l=1.1, col='#5a6674')
[P.cle('regard', _nom=f'regard_{"r" if r else "t"}{"d" if c > 0 else "g"}', rit=r, cote=c) for r in (0, 1) for c in (-1, 1)]; P.cle('cierge', _nom='cierge', allume=1); P.cle('cierge', _nom='cierge_eteint', allume=0); P.cle('decalque', _nom='main_noire', img='main', l=.34); [P.cle('flacon', _nom=f'flacon_{n}', col=c) for n, c in (('vert', '#3fd08a'), ('bleu', '#4a7ae0'), ('rouge', '#d04a4a'))]
[P.cle(n, _nom=n) for n in ('crane', 'telephone', 'lettre', 'robot_metal', 'robot_brule', 'levier', 'douche_urgence')] ; P.cle('coffret', _nom='coffret'); P.cle('coffret', _nom='coffret_ouvert', ouvert=1); [P.cle('flaque', _nom=f'flaque{i}', graine=i) for i in range(3)]; P.cle('pieu_encre', _nom='pieu', h=2.4, graine=4); [P.cle('chemise', _nom=f'chemise{i}', col=c) for i, c in enumerate(('#b08a5a', '#7a8a9a', '#a86a5a', '#7f9a7a'))]
# ── repères ──
R = m.repere; R('depart', (0, 0, 10.), 180); R('menu', (0, 0, 19.), 180); R('accueil', (0, 0, 19.4), 180); R('sud', (0, 0, 6.4), 180); R('jardin', (-5.4, 0, 1.5), 180); R('chapelle', (5.3, 0, 2.4), 180); R('bloc', (-9.4, 0, -13.4), 180); R('ascenseurs', (-.4, 0, -13.4), 180); R('service', (-.5, 0, -19.), 90); R('morgue', (8.4, 0, -13.6), 180); R('quai', (8.4, 0, -23.), 180); R('sortie', (8.4, 0, -27.), 180); R('pharmacie', (-12., 0, 10.), 0); R('archives', (12.2, 0, 11.4), 90)
for i, z_ in enumerate(d3): R(f'c10{1 + i}', (-16.2, 0, z_), -90); R(f'c10{4 + i}', (16.2, 0, z_), 90)
m.cuire(apercu='apercu' in sys.argv)
