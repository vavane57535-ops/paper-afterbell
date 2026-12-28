"""La rue, été 2026 : ville reconstruite et déserte. Tronçon sud, place à la fontaine-horloge, galerie, cinéma, escalier et toit-terrasse, camionnette."""
import sys; from mobilier import *
m = Monde('rue', 7, couches=('soir', 'lampes', 'lune', 'aube'), ciel={'soir': (('#5a56a8', .17), ('#ff8a62', .2), ('#1c1626', .0)), 'lune': (('#2a3a78', .13), ('#38447e', .09), ('#06080f', .0)), 'aube': (('#8a8fc4', .2), ('#ffc09a', .24), ('#2a2430', .02))}, volume=(2.3, 1.8), nav=.4); P = Mobilier(m); g = np.random.default_rng(26)
_brut = Forme.brut
def brut(s, v, n, u, f, *a, **k):
    """Oublie les sommets des faces retirées."""
    v, n, u, f = [np.asarray(x) for x in (v, n, u, f)]; q, i = np.unique(f, return_inverse=True); return _brut(s, v[q], n[q], u[q], i.reshape(f.shape), *a, **k) if len(q) < len(v) and np.ndim(v) == 2 and len(u) == len(v) else _brut(s, v, n, u, f, *a, **k)
Forme.brut = brut
Z0, Z1, RUE, PL, HE = -34., 30., 6., 13., 3.3
m.zone('rue', (-26, -1, -36), (26, 22, 34), ext=True); m.zone('sud', (-9, -1, 8), (9, 22, 34), ext=True); m.zone('place', (-14, -1, -8), (14, 22, 8), ext=True); m.zone('nord', (-9.6, -1, -36), (10, 22, -8), ext=True); m.zone('ouest', (-26, -1, -9), (-13, 22, 9), ext=True)
Zn = {z['nom']: i for i, z in enumerate(m.zones)}
def dans(n): m.z = Zn[n]; return m.fixe
MUR = {'creme': ('platre', '#e2d0b8'), 'rose': ('platre', '#d59a92'), 'bleu': ('platre', '#8ea2c8'), 'brique': ('brique', '#b0685a'), 'ocre': ('platre', '#d8a868'), 'vert': ('platre', '#8fae98'), 'lilas': ('platre', '#a896c4'), 'pierre': ('platre', '#cdbfc0')}
BOISP = ('#3f4f7a', '#7a3a44', '#3d6656', '#6a4a7a', '#8a5a34', '#34586a')
# ── sols ──
dans('rue'); m.sol(-3.5, Z0, 3.5, -8, -.1, 'asphalte', '#6a6676'); m.sol(-3.5, 8, 3.5, Z1 + 3, -.1, 'asphalte', '#6a6676')
for s in (-1, 1):
    a, b = (-6, -3.5) if s < 0 else (3.5, 6); m.sol(a, Z0, b, -8, 0, 'dalle', '#a59cac'); m.sol(a, 8, b, Z1 + 3, 0, 'dalle', '#a59cac')
    for z0, z1 in ((Z0, -8), (8, Z1 + 3)): F = dans('sud' if z0 > 0 else 'nord'); F.boite((s * 3.56, -.05, (z0 + z1) / 2), (.16, .12, z1 - z0), 'pierre', '#c2b9c6', .02, decoupe=1.4); m.bloc((s * 3.56, -.06, (z0 + z1) / 2), (.16, .12, z1 - z0))
m.sol(-PL, -8, PL, 8, 0, 'pierre', '#a99ca6'); m.sol(-26, -8, -PL, -4.6, 0, 'dalle', '#8d8494'); m.sol(RUE, -30, 9.2, -10, 0, 'carrelage', '#a48f94'); m.sol(RUE, -10, 10.2, -8, 0, 'dalle', '#a59cac'); m.mur((RUE, Z0), (RUE, -30), 8.6, A=None, B=('brique', '#7d5a62'))
F = dans('sud'); [F.boite((0, -.094, z), (.14, .006, 1.5), 'uni', '#d9d2c4', 0) for z in np.arange(10.5, 30, 3.2)]; [F.boite((x, -.093, 9.2), (.5, .006, 1.9), 'uni', '#e2dbce', 0) for x in np.arange(-3, 3.1, .95)]
F = dans('nord'); [F.boite((0, -.094, z), (.14, .006, 1.5), 'uni', '#d9d2c4', 0) for z in np.arange(-32, -11, 3.2)]; [F.boite((x, -.093, -9.2), (.5, .006, 1.9), 'uni', '#e2dbce', 0) for x in np.arange(-3, 3.1, .95)]
# ── meubles de la rue ──
@meuble('propre', False, portee=90.)
def reverbere(allume=1):
    F = Forme(); c = '#2a2f40'; F.tour((0, 0, 0), [(.2, 0), (.19, .1), (.11, .2), (.1, .7), (.13, .75), (.06, .82), (.045, 3.2)], 12, 'metal_peint', c); F.boite((0, 3.2, 0), (.7, .05, .05), 'metal_peint', c, .01); F.tour((0, 3.3, 0), [(.05, 0), (.16, .06), (0, .07)], 6, 'metal_peint', c); F.tour((0, 3.84, 0), [(0, 0), (.24, .01), (.05, .26), (.02, .4)], 6, 'metal_peint', c); F.tour((0, 3.37, 0), [(.15, 0), (.19, .47)], 6, 'uni', '#ffdf9a' if allume else '#4a4658', 1. if allume else 0, dur=5); [F.tube([(math.cos(a) * .17, 3.36, math.sin(a) * .17), (math.cos(a) * .215, 3.86, math.sin(a) * .215)], .012, 4, 'metal_peint', c) for a in np.arange(6) * math.pi / 3]
    [F.tube([(s * .06, 2.7, 0), (s * .3, 2.8, 0), (s * .33, 3.05, 0), (s * .2, 3.18, 0)], .014, 5, 'metal_peint', c) for s in (-1, 1)]; F.solide((0, 1.4, 0), (.26, 2.8, .26)); return F
@meuble('propre', portee=80.)
def cabine():
    """Cabine téléphonique, ouverte vers +z."""
    F = Forme(); c = '#a3323c'; [F.boite((x, 1.15, z), (.08, 2.3, .08), 'metal_peint', c, .012) for x in (-.46, .46) for z in (-.46, .46)]; F.boite((0, 2.36, 0), (1.06, .2, 1.06), 'metal_peint', c, .03); F.boite((0, 2.38, .535), (.7, .1, .01), 'uni', '#fff2cf', 0, lueur=.8); F.boite((0, .04, 0), (1., .08, 1.), 'metal_peint', nuance(c, .7), .01)
    for q, r in (((-.46, 0, 0), 90), ((.46, 0, 0), 90), ((0, 0, -.46), 0)):
        with F.la(q, (0, r, 0)): F.boite((0, 1.2, 0), (.84, 1.9, .012), 'glace', '#3a4460', 0); [F.boite((0, y, 0), (.84, .03, .03), 'metal_peint', c, 0) for y in (.3, .75, 1.2, 1.65, 2.1)]; [F.boite((x, 1.2, 0), (.03, 1.9, .03), 'metal_peint', c, 0) for x in (-.14, .14)]
    F.boite((0, 1.35, -.36), (.34, .5, .14), 'metal_peint', '#2a2f40', .02); F.boite((.05, 1.42, -.28), (.16, .2, .02), 'metal', '#a9a4b8', .004); F.tube([(-.12, 1.56, -.25), (-.14, 1.42, -.22), (-.12, 1.26, -.25)], [.035, .02, .035], 7, 'plastique', '#14121c'); F.tube([(-.12, 1.24, -.25), (-.05, 1.05, -.2), (.06, 1.02, -.24), (.1, 1.16, -.28)], .008, 5, 'metal', METAL); F.boite((0, 1.0, -.32), (.5, .03, .24), 'bois', '#6d4a3c', .006)
    [F.solide(q, t) for q, t in (((-.48, 1.2, 0), (.08, 2.4, 1.)), ((.48, 1.2, 0), (.08, 2.4, 1.)), ((0, 1.2, -.48), (1., 2.4, .08)))]; return F
@meuble('propre', portee=140.)
def camionnette(ouverte=1, col='#59654f'):
    """Camionnette de l'armée, avant vers +z, portes arrière ouvertes vers -z."""
    F = Forme(); c = col; k = nuance(c, .72); F.boite((0, .62, -.4), (1.9, .16, 4.), 'metal_peint', k, .02); [F.boite((s * .97, 1.5, -.7), (.06, 1.66, 3.1), 'metal_peint', c, .02) for s in (-1, 1)]; F.boite((0, 2.34, -.7), (2., .08, 3.14), 'metal_peint', c, .03); F.boite((0, 1.5, .84), (1.9, 1.66, .06), 'metal_peint', k, .01)
    with F.la((-.99, 0, 0)): F.prisme([(-.86, 2.38), (-1.36, 2.3), (-1.78, 1.42), (-2.52, 1.26), (-2.68, .95), (-2.62, .5), (-.86, .5)], 1.98, 'metal_peint', c, 'x')
    F.quad((-.86, 1.46, 1.8), (.86, 1.46, 1.8), (.8, 2.22, 1.44), (-.8, 2.22, 1.44), 'glace', '#121728', double=True); [F.quad((s * 1.0, 1.44, .98), (s * 1.0, 1.44, 1.62), (s * 1.0, 2.16, 1.3), (s * 1.0, 2.16, .98), 'glace', '#121728', double=True) for s in (-1, 1)]; [F.boite((s * .7, .95, 2.66), (.34, .22, .05), 'uni', '#fff0cc', .02, lueur=1.) for s in (-1, 1)]; F.boite((0, .95, 2.68), (.86, .26, .03), 'metal', '#2a2f2a', .01); F.boite((0, .5, 2.68), (2., .2, .16), 'plastique', '#24222e', .03); F.boite((0, .5, -2.4), (2., .16, .14), 'plastique', '#24222e', .03)
    [(F.cyl((s * .74, .38, z), (s * 1., .38, z), .38, n=18, mat='plastique', col='#1c1924'), F.cyl((s * .98, .38, z), (s * 1.02, .38, z), .2, n=10, mat='metal', col='#8a8f80')) for s in (-1, 1) for z in (-1.5, 1.85)]; [F.boite((s * .86, 1.02, -2.29), (.14, .34, .04), 'uni', '#e0303a', .01, lueur=.8) for s in (-1, 1)]
    [(F.boite((s * .72, 1.02, -.75), (.42, .08, 2.7), 'cuir', '#3d4438', .03), F.boite((s * .9, 1.4, -.75), (.06, .5, 2.7), 'cuir', '#3d4438', .03), F.boite((s * .72, .85, -.75), (.3, .3, 2.6), 'metal_peint', nuance(c, .5), 0)) for s in (-1, 1)]; F.boite((0, 2.27, -.7), (.24, .04, 1.2), 'uni', '#cfe0ff', 0, lueur=.75)
    for s in (-1, 1):
        with F.la((s * .97, 0, -2.27), (0, (s * 118 if ouverte else 0), 0)): F.boite((-s * .485, 1.5, 0), (.96, 1.64, .05), 'metal_peint', c, .02); F.boite((-s * .48, 1.85, -.03), (.5, .42, .02), 'glace', '#121728', .004); F.boite((-s * .84, 1.4, -.04), (.05, .22, .05), 'metal', '#a9a4b8', .01)
    with F.la((0, 0, 0)): [F.boite((s * 1.006, 1.62, -.7), (.012, .5, .12), 'uni', '#e2e6d6', 0) for s in (-1, 1)]; [F.boite((s * 1.006, 1.62, -.7), (.012, .12, .5), 'uni', '#e2e6d6', 0) for s in (-1, 1)]
    [F.solide(q, t) for q, t in (((0, 1.2, 1.7), (2., 2.4, 1.9)), ((-.96, 1.4, -.7), (.14, 1.9, 3.2)), ((.96, 1.4, -.7), (.14, 1.9, 3.2)), ((0, .4, -.6), (1.9, .56, 3.4)), ((0, 2.36, -.7), (2., .1, 3.2)))]; return F
@meuble('propre', portee=110.)
def fontaine():
    """Fontaine-horloge de la place."""
    F = Forme(); st = '#b9aeb8'; F.tour((0, 0, 0), [(2.5, 0), (2.5, .14), (2.3, .16), (2.24, .5), (2.4, .54), (2.4, .64), (2.12, .64), (2.12, .3), (0, .3)], 28, 'pierre', st); F.cyl((0, .44, 0), (0, .46, 0), 2.12, n=28, mat='glace', col='#3a5684'); F.tour((0, .3, 0), [(.7, 0), (.62, .3), (.36, .44), (.3, 1.1), (.86, 1.34), (.92, 1.44), (.8, 1.42), (.24, 1.3), (.2, 1.9), (.3, 1.96), (.3, 2.06), (.13, 2.12), (.11, 3.5), (.2, 3.56)], 16, 'pierre', st); F.cyl((0, 1.68, 0), (0, 1.7, 0), .82, n=20, mat='glace', col='#4a6a9c')
    with F.la((0, 4.25, 0)):
        for r in (0, 90):
            with F.la((0, 0, 0), (0, r, 0)): F.cyl((0, 0, -.2), (0, 0, .2), .46, n=24, mat='metal_peint', col='#2f4a5a'); [F.cyl((0, 0, s * .19), (0, 0, s * .215), .39, n=24, mat='uni', col='#fff0c8', lueur=.7) for s in (-1, 1)]; [F.boite((math.sin(a) * .32, math.cos(a) * .32, s * .22), (.025, .08, .01), 'uni', '#17121f', 0, (0, 0, -math.degrees(a))) for a in np.arange(12) * math.pi / 6 for s in (-1, 1)]; [(F.boite((.0, .12, s * .222), (.03, .26, .01), 'uni', '#17121f', 0, (0, 0, 0)), F.boite((s * -.09, -.05, s * .222), (.22, .03, .01), 'uni', '#17121f', 0, (0, 0, s * 28))) for s in (-1, 1)]
        F.tour((0, .4, 0), [(.3, 0), (.26, .08), (.06, .3), (.03, .62)], 10, 'metal_peint', '#2f4a5a')
    F.solide((0, .32, 0), (3.4, .64, 4.6)); F.solide((0, .32, 0), (4.6, .64, 3.4)); F.solide((0, 2.4, 0), (.9, 4.8, .9)); return F
@meuble('propre', portee=70.)
def parasol(col='#c2505a', ouvert=1):
    F = Forme(); F.cyl((0, 0, 0), (0, 2.4, 0), .028, n=7, mat='bois', col='#8a6a50'); F.cyl((0, 0, 0), (0, .1, 0), .26, n=12, mat='pierre', col='#8a8496')
    if ouvert: an = np.linspace(0, 2 * math.pi, 9); [F.mail([(0, 2.62, 0), (math.cos(an[i]) * 1.35, 2.12, math.sin(an[i]) * 1.35), (math.cos(an[i + 1]) * 1.35, 2.12, math.sin(an[i + 1]) * 1.35), (math.cos(an[i]) * 1.35, 1.96, math.sin(an[i]) * 1.35), (math.cos(an[i + 1]) * 1.35, 1.96, math.sin(an[i + 1]) * 1.35)], [(0, 2, 1), (0, 1, 2), (1, 2, 4), (1, 4, 3), (2, 1, 4), (1, 3, 4)], 'tissu', (col, '#efe4d2')[i % 2], False) for i in range(8)]
    else: F.tour((0, 1.1, 0), [(.05, 0), (.13, .3), (.05, 1.4)], 8, 'tissu', col)
    return F
@meuble('propre', portee=60.)
def velo(col='#c2505a'):
    F = Forme(); a_ = np.linspace(0, 2 * math.pi, 19)
    for z in (-.52, .52): F.tube([(0, .34 + math.sin(a) * .33, z + math.cos(a) * .33) for a in a_], .018, 6, 'plastique', '#1c1924', bouts=False); [F.tube([(0, .34, z), (0, .34 + math.sin(a) * .32, z + math.cos(a) * .32)], .004, 3, 'metal', METAL) for a in a_[::2]]
    [F.tube(p, .018, 6, 'metal_peint', col) for p in ([(0, .34, -.52), (0, .74, -.2), (0, .74, .32), (0, .32, .0), (0, .74, -.2)], [(0, .34, -.52), (0, .32, 0)], [(0, .34, .52), (0, .74, .34), (0, .98, .28)])]; F.boite((0, .8, -.22), (.12, .05, .26), 'cuir', '#3a2a35', .02); F.tube([(-.26, 1., .16), (0, 1., .3), (.26, 1., .16)], .015, 6, 'metal', METAL); F.solide((0, .4, 0), (.3, .8, 1.6)); return F
@meuble('propre', portee=70.)
def bac(l=1.4, cols='#e989b8,#ffe08a,#c9a7ff', graine=0):
    F = Forme(); q = np.random.default_rng(graine); F.boite((0, .24, 0), (l, .48, .5), 'pierre', '#a79eac', .03); F.boite((0, .48, 0), (l - .1, .02, .4), 'terre', '#4a3a34', 0); C = cols.split(',')
    for i in range(int(l * 14)): x, z = q.uniform(-l / 2 + .08, l / 2 - .08), q.uniform(-.17, .17); h = q.uniform(.12, .34); F.tube([(x, .48, z), (x + q.uniform(-.05, .05), .48 + h, z)], .006, 3, 'feuille', '#4d6a4a'); F.boule((x, .5 + h, z), .05, 6, 'uni', C[i % len(C)]) if i % 2 else F.boule((x, .46 + h * .6, z), (.09, .06, .09), 6, 'feuille', '#4d6a4a', bruit=.3, graine=i)
    F.solide((0, .3, 0), (l, .6, .5)); return F
@meuble('propre', portee=70.)
def boite_lettres(): F = Forme(); F.boite((0, .8, 0), (.5, 1., .4), 'metal_peint', '#d8a02e', .04); F.boite((0, .2, 0), (.34, .4, .28), 'metal_peint', '#7a5a24', .02); F.boite((0, 1.08, .205), (.32, .05, .01), 'uni', '#17121f', 0); F.boite((0, .8, .205), (.26, .3, .01), 'papier', '#efe6d6', .004); F.solide((0, .7, 0), (.5, 1.4, .4)); return F
@meuble('propre', portee=70.)
def chevalet(img='cafe', l=.7, h=.24): F = Forme(); [(F.boite((0, .5, s * .16), (.66, .98, .03), 'bois', '#6d4a3c', .01, (s * -14, 0, 0))) for s in (-1, 1)]; F.boite((0, .52, .185), (.56, .84, .01), 'uni', '#1f2a2a', 0, (-14, 0, 0)); F.panneau_image((0, .74, .15), .5, .17, img, (-14, 0, 0)); [F.boite((-.05 + .04 * i, .52 - .11 * i, .192 + .027 * i), (.34 - .06 * i, .02, .004), 'uni', '#efe6d6', 0, (-14, 0, 0)) for i in range(3)]; F.solide((0, .5, 0), (.66, 1., .4)); return F
@meuble('propre', portee=90.)
def kiosque():
    """Kiosque à journaux, ouvert vers +z."""
    F = Forme(); c = '#2f5a4a'; F.boite((0, .55, .1), (2.3, 1.1, 1.3), 'bois', c, .02, bois=1); F.boite((0, 1.7, -.6), (2.3, 1.4, .1), 'bois', nuance(c, .8), .02); [F.boite((s * 1.1, 1.7, -.1), (.1, 1.4, 1.1), 'bois', nuance(c, .85), .02) for s in (-1, 1)]; F.tour((0, 2.4, -.05), [(1.75, 0), (1.7, .1), (.5, .62), (.3, .66), (.1, 1.05)], 8, 'metal_peint', nuance(c, .7)); F.boite((0, 1.12, .1), (2.4, .05, 1.4), 'bois', '#8a6a50', .01)
    [F.panneau_image((-.8 + i * .4, 1.72, -.53), .34, .46, n) for i, n in enumerate(('journal', 'affiche_ville', 'bal', 'journal', 'disparu'))]; [F.boite((-.8 + i * .4, 1.18, .3), (.3, .06, .4), 'papier', ('#efe6d6', '#d9cfe2', '#e8c98a')[i % 3], .004, (0, 6 * i, 0)) for i in range(5)]; [F.panneau_image((s * 1.16, .62, .1), .7, .9, 'affiche_ville', (0, 90 * s, 0)) for s in (-1, 1)]; F.solide((0, 1.3, 0), (2.4, 2.6, 1.5)); return F
@meuble('propre', portee=110.)
def echafaudage(l=7., n=3):
    F = Forme(); q = np.random.default_rng(3); [F.cyl((x, 0, z), (x, n * 2.1 + .9, z), .028, n=6, mat='metal', col='#a9a4b8') for x in np.linspace(-l / 2, l / 2, 4) for z in (-.5, .5)]
    for i in range(n): y = 2.1 * (i + 1); F.boite((0, y, 0), (l, .06, 1.), 'bois', '#a5826a', .01, bois=0, decoupe=1.8); [F.cyl((-l / 2, y + h, .5), (l / 2, y + h, .5), .02, n=5, mat='metal', col='#a9a4b8') for h in (.5, 1.)]; F.cyl((-l / 2 + (i % 2) * l / 3, y - 2.1, .52), (-l / 6 + (i % 2) * l / 3, y, .52), .018, n=5, mat='metal', col='#a9a4b8')
    F.mail([(x, y, .56 + .08 * math.sin(x * 2.2 + y)) for y in (2.2, 4.3, 6.6) for x in np.linspace(-l / 2, l * .1, 9)], [t for j in range(2) for i in range(8) for a in ((j * 9 + i,),) for t in ((a[0], a[0] + 1, a[0] + 10), (a[0], a[0] + 10, a[0] + 9), (a[0], a[0] + 10, a[0] + 1), (a[0], a[0] + 9, a[0] + 10))], 'tissu', '#6a8a8f'); [F.solide((x, 1., 0), (.3, 2., 1.)) for x in np.linspace(-l / 2, l / 2, 4)]; return F
@meuble('propre', portee=130.)
def citerne(): F = Forme(); [F.cyl((s * .9, 0, z), (s * .8, 2., z * .9), .08, n=6, mat='metal', col='#5a5870') for s in (-1, 1) for z in (-.9, .9)]; F.cyl((0, 2., 0), (0, 4.2, 0), 1.25, n=14, mat='bois', col='#8a6248'); F.tour((0, 4.2, 0), [(1.4, 0), (0, .9)], 14, 'metal_peint', '#4f4a66'); [F.cyl((0, y, 0), (0, y + .08, 0), 1.28, n=14, mat='metal', col='#5a5870') for y in (2.5, 3.6)]; F.solide((0, 1.6, 0), (2., 3.2, 2.)); return F
@meuble('propre', portee=110.)
def souche_chem(n=3, h=1.5): F = Forme(); F.boite((0, h / 2, 0), (.5 * n, h, .6), 'brique', '#9a5a50', .02); F.boite((0, h, 0), (.5 * n + .14, .1, .74), 'pierre', '#b9aeb8', .01); [F.cyl(((i - (n - 1) / 2) * .46, h, 0), ((i - (n - 1) / 2) * .46, h + .5, 0), .12, .1, 9, 'tuile', '#b0684e') for i in range(n)]; F.solide((0, h / 2, 0), (.5 * n, h, .6)); return F
@meuble(None, portee=110.)
def antenne(): F = Forme(); F.cyl((0, 0, 0), (0, 2.6, 0), .02, n=5, mat='metal', col='#5a5870'); [F.cyl((-.4 + i * .05, 2.5 - i * .22, 0), (.4 - i * .05, 2.5 - i * .22, 0), .012, n=4, mat='metal', col='#5a5870') for i in range(5)]; F.tube([(0, 1.2, 0), (.5, .1, .3)], .006, 3, 'metal', '#5a5870'); return F
@meuble('propre', portee=100.)
def clim(): F = Forme(); F.boite((0, .6, 0), (1.6, 1.1, 1.), 'metal_peint', '#8a90a2', .04); F.cyl((0, 1.15, 0), (0, 1.2, 0), .4, n=14, mat='metal', col='#3a3848'); [F.boite((0, .3 + i * .2, .51), (1.3, .05, .02), 'metal', '#5a5f74', 0) for i in range(4)]; F.solide((0, .6, 0), (1.6, 1.2, 1.)); return F
@meuble(None, portee=90.)
def store(l=3., col='#c2505a', prof=1.3):
    """Store banne rayé : bord haut au mur (z=0), descend vers +z."""
    F = Forme(); n = max(4, round(l / .36)); w = l / n; [(F.quad((-l / 2 + i * w, -.55, prof), (-l / 2 + (i + 1) * w, -.55, prof), (-l / 2 + (i + 1) * w, 0, 0), (-l / 2 + i * w, 0, 0), 'tissu', (col, '#efe4d2')[i % 2], double=True), F.mail([(-l / 2 + i * w, -.55, prof), (-l / 2 + (i + 1) * w, -.55, prof), (-l / 2 + (i + .85) * w, -.74, prof), (-l / 2 + (i + .15) * w, -.74, prof)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], 'tissu', (col, '#efe4d2')[i % 2], False)) for i in range(n)]; [F.cyl((s * l / 2, -.5, .02), (s * l / 2, -.55, prof), .014, n=5, mat='metal', col='#5a5870') for s in (-1, 1)]; F.cyl((-l / 2, 0, .02), (l / 2, 0, .02), .04, n=8, mat='metal_peint', col='#4a4658'); return F
@meuble(None, portee=80.)
def enseigne_drap(forme='pain', col='#d8a868'):
    """Enseigne découpée sur potence, vue de profil dans la rue (plan xy, potence vers -x)."""
    F = Forme(); F.tube([(-1., .5, 0), (.35, .5, 0)], .02, 6, 'metal_peint', '#2a2536'); F.tube([(-1., 0., 0), (-.5, .42, 0), (-.2, .5, 0)], .014, 5, 'metal_peint', '#2a2536'); [F.cyl((x, .3, 0), (x, .5, 0), .008, n=4, mat='metal', col=METAL) for x in (-.2, .2)]
    if forme == 'pain': F.tube([(math.cos(a) * r, -.02 + math.sin(a) * r * .8, .03 * math.sin(a * 2)) for a, r in ((-.9, .16), (-.2, .3), (.8, .33), (1.57, .2), (2.34, .33), (3.34, .3), (4.04, .16))], .055, 8, 'uni', '#c98a4a')
    if forme == 'fleur': [F.boule((math.cos(a) * .2, .02 + math.sin(a) * .2, 0), (.13, .13, .05), 9, 'uni', '#e989b8') for a in np.arange(6) * math.pi / 3]; F.boule((0, .02, 0), (.12, .12, .07), 9, 'uni', '#ffe08a')
    if forme == 'botte': F.prisme([(-.18, .3), (.06, .3), (.06, -.06), (.3, -.16), (.3, -.3), (-.18, -.3)], .08, 'bois', '#a35a3c', 'z')
    if forme == 'jouet': F.boule((0, -.04, 0), (.22, .22, .12), 12, 'uni', '#c98a5a'); [F.boule((s * .17, .16, 0), (.09, .09, .05), 9, 'uni', '#c98a5a') for s in (-1, 1)]; [F.boule((s * .07, .02, .11), .02, 6, 'uni', '#17121f') for s in (-1, 1)]; F.boule((0, -.08, .11), (.06, .04, .03), 7, 'uni', '#e8c98a')
    if forme == 'note': F.boule((-.1, -.18, 0), (.1, .08, .05), 9, 'uni', '#efe6d6'); F.tube([(-.02, -.18, 0), (-.02, .25, 0), (.2, .16, 0), (.2, .02, 0)], .025, 6, 'uni', '#efe6d6')
    return F
@meuble(None, portee=80.)
def lettres(t='LUNE', h=1., col='#ffe6a8', lueur=1.):
    """Lettres en ampoules (police 5 × 7)."""
    A = dict(L='1000010000100001000010000100001111 1'.replace(' ', ''), U='10001100011000110001100011000101110', N='10001110011010110011100011000110001', E='11111100001000011110100001000011111', C='01110100011000010000100001000101110', I='11111001000010000100001000010011111', M='10001110111010110001100011000110001', A='01110100011000111111100011000110001', B='11110100011000111110100011000111110', R='11110100011000111110101001001010001')
    A['O'] = '01110100011000110001100011000101110'; A['T'] = '11111001000010000100001000010000100'; A['H'] = '10001100011000111111100011000110001'; F = Forme(); p = h / 7; X = -len(t) * 6 * p / 2 + p * .5
    for i, ch in enumerate(t): [F.boite((X + (i * 6 + k % 5) * p, h - (k // 5 + .5) * p, .04), (p * .66, p * .66, .07), 'uni', col, 0, lueur=lueur) for k, b in enumerate(A.get(ch, '0' * 35)) if b == '1']
    return F
# ── façades ──
def fenetres(F, o, u, L, y, nb, col, vol, graine, allume=.0, balcon=0):
    q = np.random.default_rng(graine); n = np.array([-u[1], u[0]], float); u = np.array(u, float); o = np.array(o, float); r = math.degrees(math.atan2(n[0], n[1])); pas = L / nb
    for i in range(nb):
        c = o + u * pas * (i + .5); lu = q.random() < allume
        with F.la((c[0], y, c[1]), (0, r, 0)):
            F.boite((0, 1.62, .03), (1.3, 1.92, .1), 'pierre', nuance(col, 1.12), 0, sauf='z-'); F.boite((0, 1.62, .07), (1.04, 1.66, .04), 'glace', '#ffb868' if lu else ('#191c38', '#20203a', '#141830')[i % 3], 0, sauf='z-,x-,x+,y-,y+', lueur=.8 if lu else 0); [F.boite(q_, t, 'bois', '#e6dccf', 0, sauf='z-') for q_, t in (((0, 1.62, .1), (.05, 1.66, .03)), ((0, 1.98, .1), (1.04, .05, .03)), ((0, 1.24, .1), (1.04, .04, .02)))]; F.boite((0, .62, .1), (1.42, .1, .26), 'pierre', nuance(col, 1.2), 0, sauf='z-'); F.boite((0, 2.66, .08), (1.46, .12, .2), 'pierre', nuance(col, 1.2), 0, sauf='z-')
            if lu or q.random() < .5: [F.boite((s * .36, 1.62, .094), (.28, 1.64, .006), 'tissu', '#e8d8cf' if not lu else '#ffcf90', 0, sauf='z-,x-,x+,y-,y+', lueur=.3 if lu else 0) for s in (-1, 1)]
            if vol: a = 0 if q.random() < .84 else 64; [F.boite((s * (.65 + .3 * math.cos(math.radians(a))), 1.62, .07 + .3 * math.sin(math.radians(a))), (.6, 1.86, .05), 'bois', vol, 0, (0, -s * a, 0), bois=1) for s in (-1, 1)]; [F.boite((s * .95, 1.62 + d, .1), (.5, .05, .02), 'bois', nuance(vol, .75), 0, sauf='z-,x-,x+') for s in (-1, 1) for d in (-.6, 0, .6)] if a == 0 else None
            if balcon == 1 and i % 2 == 0 or balcon == 2: F.boite((0, .5, .45), (1.7, .1, .8), 'pierre', nuance(col, 1.1), 0, sauf='z-'); F.tube([(-.82, 1.4, .1), (-.82, 1.4, .82), (.82, 1.4, .82), (.82, 1.4, .1)], .022, 6, 'metal_peint', '#2a2536'); [F.cyl((x, .54, .82), (x, 1.4, .82), .011, n=3, bouts=False, mat='metal_peint', col='#2a2536') for x in np.linspace(-.8, .8, 8)]
            elif q.random() < .45: F.boite((0, .74, .22), (1.1, .18, .2), 'bois', '#7a5644', 0, sauf='z-'); [F.boule((-.44 + k * .15, .9, .22), (.1, .09, .09), 5, 'feuille' if k % 2 else 'uni', '#4d6a4a' if k % 2 else ('#e989b8', '#ff9a6a', '#c9a7ff')[graine % 3], bruit=.2, graine=k) for k in range(6)]
def corniche(F, o, u, L, y, col, h=.22, e=.3):
    n = np.array([-u[1], u[0]], float); c = np.array(o, float) + np.array(u, float) * L / 2 + n * e / 2; r = math.degrees(math.atan2(n[0], n[1])); F.boite((c[0], y, c[1]), (L + .1, h, e), 'pierre', nuance(col, 1.14), 0, (0, r, 0), decoupe=2.4, sauf='z-'); F.boite((c[0] - n[0] * .07, y - h * .75, c[1] - n[1] * .07), (L + .02, h * .5, e * .5), 'pierre', nuance(col, 1.05), 0, (0, r, 0), decoupe=2.4, sauf='z-')
def vitrine(z, o, u, t0, t1, genre, col, y0=.55, y1=2.75, prof=1.1, f=2.2):
    """Trou de boutique : caisson éclairé derrière la façade."""
    n = np.array([-u[1], u[0]], float); u = np.array(u, float); o = np.array(o, float); a, b = o + u * t0, o + u * t1; N, U = -n * prof, u * (t1 - t0); q = lambda p, y: np.array((p[0], y, p[1])); D = lambda w: np.array((w[0], 0, w[1])); m.z = z
    m.pan(q(a - n * .02, y0) + D(N), D(U), (0, y1 - y0, 0), 'bois', '#8a6a58', solide=False); m.pan(q(a, y0), D(U), D(N), 'bois', '#7a5a4a', solide=False); m.pan(q(b, y1), -D(U), D(N), 'platre', '#b9a9a4', solide=False); m.pan(q(a, y0), D(N), (0, y1 - y0, 0), 'bois', '#8a6a58', solide=False); m.pan(q(b, y0) + D(N), -D(N), (0, y1 - y0, 0), 'bois', '#8a6a58', solide=False)
    c = (a + b) / 2 - n * prof * .55; r = math.degrees(math.atan2(n[0], n[1])); L = t1 - t0; m.lampe((c[0] + n[0] * .3, y1 - .16, c[1] + n[1] * .3), '#ffd096', f, 'lampes', r=.1, portee=9); F = m.fixe
    with F.la((c[0], y0, c[1]), (0, r, 0)): etal(F, genre, L)
    with F.la(((a + b)[0] / 2 + n[0] * .02, 0, (a + b)[1] / 2 + n[1] * .02), (0, r, 0)): [F.boite(c_, t, 'bois', col, .01) for c_, t in (((0, y0 - .04, .04), (L + .16, .1, .16)), ((0, y1 + .05, .03), (L + .16, .12, .14)), ((-L / 2, (y0 + y1) / 2, .02), (.1, y1 - y0, .1)), ((L / 2, (y0 + y1) / 2, .02), (.1, y1 - y0, .1)), ((0, (y0 + y1) / 2, .0), (.05, y1 - y0, .06)), ((0, y1 - .42, 0), (L, .04, .05)))]; [F.boite((-L / 2 + (i + .5) * L / 2, y0 / 2 - .02, .03), (L / 2 - .1, y0 - .14, .05), 'bois', nuance(col, .85), .02) for i in range(2)]
    m.bloc((*(((a + b) / 2)[:1] - n[:1] * .1), 1.6, ((a + b) / 2)[1] - n[1] * .1), (abs(U[0]) + .2, 3.2, abs(U[1]) + .2))
def etal(F, k, L):
    q = np.random.default_rng(int(L * 10) + len(k))
    if k == 'pain': [(F.boite((x, .28, -.1), (.8, .05, .5), 'bois', '#a5826a', .01), F.boite((x, .13, -.1), (.7, .26, .4), 'bois', '#6d4a3c', 0), [F.boule((x - .25 + .16 * i, .38, -.2 + .14 * (i % 2)), (.12, .07, .08), 8, 'uni', ('#c98a4a', '#e0ae6a', '#a86a3a')[i % 3]) for i in range(4)]) for x in np.arange(-L / 2 + .6, L / 2 - .3, 1.)]; [F.tube([(-L / 2 + .4 + .16 * i, .02, .34), (-L / 2 + .46 + .16 * i, .85, .1)], .045, 7, 'uni', '#c98a4a') for i in range(4)]
    if k == 'livres': [(F.boite((0, y, -.4), (L - .3, .04, .28), 'bois', '#6d4a3c', 0), [F.boite((x, y + .02 + h / 2, -.38), (.075, h, .19), 'papier', ('#8a4a5a', '#4a6a8a', '#c98a5a', '#5a7a6a', '#e0c890', '#5a4a7a')[int(q.integers(6))], 0, sauf='x-,x+,z-,y-') for x in np.arange(-L / 2 + .25, L / 2 - .2, .098) for h in (q.uniform(.2, .3),) if q.random() < .86]) for y in (.0, .42, .84, 1.26)]; [F.boite((x, .16, .2), (.3, .4, .04), 'papier', c, .004, (-16, 12, 0)) for x, c in ((-.8, '#c2505a'), (0, '#e0c890'), (.8, '#4a6a8a'))]
    if k == 'fleurs': [(F.tour((x, 0, z), [(.09, 0), (.13, .26), (.12, .26), (.08, .04), (0, .04)], 10, 'metal_peint', '#6a7a8a'), [F.boule((x + math.cos(a) * .12, .42 + .1 * (j % 2), z + math.sin(a) * .12), (.08, .07, .08), 5, 'uni', c) for j, a in enumerate(np.arange(5) * 1.26)], F.boule((x, .32, z), (.13, .1, .13), 6, 'feuille', '#4d6a4a', bruit=.3)) for i, x in enumerate(np.arange(-L / 2 + .3, L / 2 - .1, .42)) for z, c in (((-.2 + .4 * (i % 2)), ('#e989b8', '#ffe08a', '#c9a7ff', '#ff8a6a', '#efe6ee')[i % 5]),)]
    if k == 'jouets': [(F.boule((x, .24, 0), (.17, .2, .15), 9, 'velours', c), F.boule((x, .52, .03), (.14, .13, .12), 9, 'velours', c), [F.boule((x + s * .1, .63, .02), .05, 7, 'velours', c) for s in (-1, 1)], [F.boule((x + s * .05, .54, .14), .015, 5, 'uni', '#17121f') for s in (-1, 1)]) for x, c in ((-L * .32, '#c98a5a'), (-L * .1, '#d9b8c8'))]; [F.boite((L * .16 + dx, .11 + y, dz), (.2, .2, .2), 'bois', c, .02, (0, r, 0)) for dx, y, dz, c, r in ((0, 0, 0, '#c2505a', 8), (.26, 0, .05, '#4a7a9a', -12), (.12, .21, .02, '#e0b84a', 24))]; F.tube([(L * .36, .1, 0), (L * .36, .8, 0)], .02, 5, 'bois', '#8a6a50'); F.boule((L * .36, .95, 0), (.2, .24, .2), 10, 'uni', '#c2505a')
    if k == 'robes': [(F.cyl((x, 0, 0), (x, .5, 0), .02, n=6, mat='metal', col=METAL), F.cyl((x, 0, 0), (x, .03, 0), .16, n=12, mat='bois', col='#6d4a3c'), F.tour((x, .45, 0), [(.3, 0), (.14, .5), (.1, .62), (.17, .84), (.15, .98), (.05, 1.06), (.05, 1.14)], 12, 'tissu', c)) for x, c in ((-L * .26, '#8a4a7a'), (L * .02, '#d9b8a8'), (L * .3, '#3f5a86'))]
    if k == 'cafe': [(F.tour((x, 0, -.2), [(.2, 0), (.03, .03), (.03, .7), (.3, .72), (.3, .75), (0, .75)], 12, 'bois', '#6d4a3c'), F.tour((x, .75, -.2), [(.04, 0), (.05, .1), (.04, .1), (0, .02)], 9, 'faience', '#efe6d6')) for x in np.arange(-L / 2 + .6, L / 2 - .3, 1.2)]; [F.cyl((x, 1.3, -.1), (x, 2.2, -.1), .008, n=4, mat='metal', col=SOMBRE) for x in (-.7, .7)]; [F.tour((x, 1.2, -.1), [(.2, 0), (.06, .16), (.03, .2)], 12, 'metal_peint', '#c2505a') for x in (-.7, .7)]
    if k == 'fioles': [(F.boite((0, y, -.35), (L - .2, .03, .3), 'glace', '#a9c2c6', 0), [F.cyl((x, y + .015, -.35), (x, y + q.uniform(.14, .26), -.35), .05, n=8, mat='uni', col=('#7bc0a8', '#c98a5a', '#a86a9a', '#6a8ac0', '#e6e3ee')[int(q.integers(5))]) for x in np.arange(-L / 2 + .25, L / 2 - .2, .17)]) for y in (.2, .7, 1.2)]
    if k == 'arcade': [(F.boite((x, .7, -.2), (.6, 1.4, .5), 'metal_peint', c, .02), F.boite((x, 1.05, .06), (.46, .36, .02), 'uni', l_, 0, lueur=1.), F.boite((x, .74, .12), (.56, .05, .22), 'metal_peint', '#1f1c2a', .01)) for x, c, l_ in ((-L * .3, '#5a3a86', '#7bf0c8'), (0, '#8a3a4a', '#ffb45a'), (L * .3, '#3a5a86', '#ff7ac0'))]
    if k == 'linge': [(F.boite((x, .5, -.2), (.64, 1., .56), 'metal_peint', '#dfe2ec', .02), F.cyl((x, .5, .07), (x, .5, .1), .22, n=16, mat='metal', col=METAL), F.cyl((x, .5, .09), (x, .5, .11), .17, n=16, mat='plastique', col='#1c2230')) for x in np.arange(-L / 2 + .5, L / 2 - .2, .7)]
def immeuble(zone, o, u, L, et, mur, vol, graine, rez=(), toit='plat', prof=6., balcon=0, allume=.05, nb=None, porte=None):
    """o : coin gauche vu de la rue ; u : direction vers la droite ; et : nombre d'étages au-dessus du rez ; rez : (t0, t1, genre, couleur, store)."""
    mt, c = MUR[mur]; z = Zn[zone]; m.z = z; u = np.array(u, float); o = np.array(o, float); n = np.array([-u[1], u[0]]); HR = 3.5; H = HR + et * HE; e = o + u * L; r = math.degrees(math.atan2(n[0], n[1])); tr = [(t0, t1, .55, 2.75) for t0, t1, *_ in rez] + ([(porte - .55, porte + .55, 0, 2.3)] if porte else []); Lx = np.array((u[0], 0, u[1]))
    for x0, x1, y0, y1 in m._rects(L, HR, tr): m.pan((o[0] + u[0] * x0, y0, o[1] + u[1] * x0), Lx * (x1 - x0), (0, y1 - y0, 0), mt, nuance(c, .92), uv0=(x0, y0))
    m.pan((o[0], HR, o[1]), Lx * L, (0, H - HR, 0), mt, c, uv0=(0, HR)); F = m.fixe; corniche(F, o, u, L, HR - .02, c, .2, .24); corniche(F, o, u, L, H - .1, c)
    [fenetres(F, o + u * .3, u, L - .6, HR + i * HE, nb or max(2, int(L / 2.5)), c, vol, graine * 7 + i, allume, balcon if i == 0 else 0) for i in range(et)]
    for t0, t1, genre, cb, st in rez:
        vitrine(z, o, u, t0, t1, genre, cb); q = o + u * (t0 + t1) / 2 + n * .06
        if st: P('store', (q[0], 3.3, q[1]), r, l=round(t1 - t0 + .5, 2), col=st)
    if porte:
        q = o + u * porte - n * .12; m.z = z; F = m.fixe
        with F.la((q[0], 0, q[1]), (0, r, 0)): F.boite((0, 1.15, 0), (1.1, 2.3, .08), 'bois', nuance(vol or '#6d4a3c', .8), .02, bois=1); F.boite((0, 1.6, .045), (.6, .8, .02), 'glace', '#191c38', .004); F.boite((.42, 1.05, .07), (.05, .16, .05), 'metal', '#d8b06a', .01); F.boite((0, 2.4, .14), (1.4, .14, .3), 'pierre', nuance(c, 1.15), .02); F.boite((0, .06, .3), (1.4, .12, .5), 'pierre', '#b9aeb8', .02)
        m.bloc((q[0], 1.2, q[1]), (1.3 if abs(u[0]) > .5 else .2, 2.4, 1.3 if abs(u[1]) > .5 else .2))
    # flancs, toit
    B = o - n * prof; m.pan((B[0], 0, B[1]), (n[0] * prof, 0, n[1] * prof), (0, H, 0), mt, nuance(c, .85)); m.pan((e[0], 0, e[1]), (-n[0] * prof, 0, -n[1] * prof), (0, H, 0), mt, nuance(c, .85)); c0 = (o + e) / 2 - n * prof / 2
    m.bloc((c0[0], H / 2, c0[1]), (abs(u[0]) * (L - .04) + abs(n[0]) * (prof - 2.4), H, abs(u[1]) * (L - .04) + abs(n[1]) * (prof - 2.4)))
    F = m.fixe
    with F.la((((o + e) / 2)[0], H, ((o + e) / 2)[1]), (0, r, 0)):
        if toit == 'plat':
            F.quad((-L / 2, .02, 0), (L / 2, .02, 0), (L / 2, .02, -prof), (-L / 2, .02, -prof), 'gravier', '#7a7282'); [F.boite(c_, t, mt, nuance(c, .95), .02, decoupe=1.6) for c_, t in (((0, .38, -.12), (L, .76, .24)), ((-L / 2 + .1, .38, -prof / 2), (.2, .76, prof)), ((L / 2 - .1, .38, -prof / 2), (.2, .76, prof)))]; F.boite((0, .79, -.1), (L + .06, .08, .34), 'pierre', nuance(c, 1.15), .01, decoupe=1.6)
        else:
            hc, rc = 2.3, 1.7; F.quad((-L / 2, 0, 0), (L / 2, 0, 0), (L / 2, hc, -rc), (-L / 2, hc, -rc), 'tuile', toit); F.quad((-L / 2, hc, -rc), (L / 2, hc, -rc), (L / 2, hc + .3, -prof), (-L / 2, hc + .3, -prof), 'tuile', nuance(toit, .85)); [F.mail([(s * L / 2, 0, 0), (s * L / 2, hc, -rc), (s * L / 2, hc + .3, -prof), (s * L / 2, 0, -prof)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], mt, nuance(c, .85), False) for s in (-1, 1)]; F.boite((0, hc, -rc), (L + .06, .12, .16), 'pierre', '#8a8496', .02, decoupe=2.)
            for x in np.linspace(-L / 2 + 1.5, L / 2 - 1.5, max(1, int(L / 3.4))):
                with F.la((x, .2, -.35)): F.boite((0, .8, -.5), (1.2, 1.5, 1.4), mt, nuance(c, 1.02), .02); F.boite((0, .8, .21), (.8, 1.05, .04), 'glace', '#191c38', 0); [F.boite(q_, t, 'bois', '#e6dccf', 0) for q_, t in (((0, .8, .24), (.05, 1.05, .03)), ((0, .8, .24), (.8, .05, .03)), ((0, 1.36, .22), (.96, .1, .08)), ((0, .25, .24), (.96, .1, .14)))]; F.mail([(-.76, 1.5, .3), (.76, 1.5, .3), (0, 2.05, .3), (-.76, 1.5, -1.3), (.76, 1.5, -1.3), (0, 2.05, -1.3)], [(0, 1, 2), (0, 2, 5), (0, 5, 3), (1, 4, 5), (1, 5, 2), (0, 3, 4), (0, 4, 1)], 'tuile', nuance(toit, .9), False)
    return H
W, E, S_, N_ = (0, -1), (0, 1), (1, 0), (-1, 0)  # u des façades : ouest (regarde +x) va vers -z ; est (regarde -x) va vers +z ; sud→ regarde +z ; nord→ regarde -z
# côté ouest (o = coin gauche vu de la rue = z le plus grand)
immeuble('sud', (-RUE, 30), W, 8., 2, 'ocre', '#3d6656', 1, [(1., 4.4, 'cafe', '#3d6656', '#3d7a5a')], 'plat', porte=6.4, balcon=1)
immeuble('sud', (-RUE, 22), W, 7., 1, 'bleu', '#7a3a44', 2, [(.8, 4.2, 'livres', '#7a3a44', None)], '#7a4a5a', porte=5.6)
immeuble('sud', (-RUE, 15), W, 7., 2, 'creme', '#6a4a7a', 3, [(1., 5.2, 'fleurs', '#6a4a7a', '#8a6ab0')], 'plat', porte=6.2, balcon=2)
immeuble('nord', (-RUE, -8), W, 8.5, 2, 'rose', '#34586a', 4, [(.8, 4.2, 'fioles', '#2f6a5a', None)], '#5a5470', porte=6.2, balcon=1)
immeuble('nord', (-RUE, -16.5), W, 8.5, 2, 'brique', None, 5, [(1.2, 4.8, 'linge', '#4a6a8a', None)], 'plat', porte=6.6)
immeuble('nord', (-RUE, -25), W, 9., 1, 'lilas', '#3f4f7a', 6, [(1., 5.4, 'jouets', '#3f4f7a', '#c2505a')], '#6a4458', porte=7.2)
# côté est
immeuble('sud', (RUE, 8), E, 7., 1, 'vert', '#8a5a34', 7, [(1.4, 5.8, 'arcade', '#5a3a86', None)], '#74485a')
immeuble('sud', (RUE, 15), E, 7.5, 2, 'rose', '#7a3a44', 8, [(2., 6.2, 'pain', '#8a5a34', '#d08a3a')], 'plat', porte=1.1, balcon=1)
immeuble('sud', (RUE, 22.5), E, 7.5, 2, 'pierre', '#34586a', 9, [(1., 5., 'robes', '#5a4a7a', '#5a4a7a')], '#5a5470', porte=6.2)
# galerie nord-est : rez ouvert sur piliers, étages en surplomb
z = Zn['nord']; m.z = z; H5 = 3.5 + 2 * HE; cg = MUR['pierre'][1]; F = m.fixe
m.pan((RUE, 3.5, -30), (0, 0, 22), (0, H5 - 3.5, 0), 'platre', cg, uv0=(0, 3.5)); m.plafond(RUE, -30, 9.2, -8, 3.5, 'platre', '#b9a9a4'); corniche(F, (RUE, -30), E, 22, 3.46, cg, .3, .24); corniche(F, (RUE, -30), E, 22, H5 - .1, cg); [fenetres(F, (RUE, -29.7), E, 21.4, 3.5 + i * HE, 8, cg, ('#7a3a44', None)[i], 50 + i, .06, 1 if i == 0 else 0) for i in (0, 1)]
F = m.fixe; F.quad((RUE, H5 + .02, -30), (RUE, H5 + .02, -8), (12, H5 + .02, -8), (12, H5 + .02, -30), 'gravier', '#7a7282'); F.boite((RUE + .12, H5 + .38, -19), (.24, .76, 22), 'pierre', nuance(cg, .95), .02, decoupe=1.6); F.boite((RUE + .1, H5 + .79, -19), (.34, .08, 22.06), 'pierre', nuance(cg, 1.12), .01, decoupe=1.6); m.bloc((9.4, (H5 + 3.5) / 2, -19), (6.6, H5 - 3.6, 21.9))
PZ = np.linspace(-29.6, -8.4, 7)
for i, zz in enumerate(PZ):
    F.boite((RUE + .3, 1.6, zz), (.56, 3.2, .56), 'platre', cg, .03, decoupe=.8); F.boite((RUE + .3, .2, zz), (.72, .4, .72), 'pierre', nuance(cg, .9), .03); F.boite((RUE + .3, 3.1, zz), (.74, .16, .74), 'pierre', nuance(cg, 1.1), .02); m.bloc((RUE + .3, 1.75, zz), (.66, 3.5, .66))
    if i < 6:  # arcs
        w = (PZ[1] - PZ[0]) / 2 - .3; A = [(math.cos(a) * w, 2.72 + math.sin(a) * .66) for a in np.linspace(0, math.pi, 11)]; mz = zz + (PZ[1] - PZ[0]) / 2
        with F.la((RUE + .04, 0, mz), (0, -90, 0)): [F.mail([(A[j][0], A[j][1], .0), (A[j + 1][0], A[j + 1][1], .0), (A[j + 1][0], 3.5, .0), (A[j][0], 3.5, .0), (A[j][0], A[j][1], -.5), (A[j + 1][0], A[j + 1][1], -.5)], [(0, 2, 1), (0, 3, 2), (0, 1, 2), (0, 2, 3), (0, 1, 5), (0, 5, 4), (0, 5, 1), (0, 4, 5)], 'platre', nuance(cg, .96), False) for j in range(10)]
m.mur((9.2, -8), (9.2, -30), 3.5, trous=[(1.6, 5.6, .55, 2.75), (8.6, 12.6, .55, 2.75), (15.6, 19.6, .55, 2.75)], A=('platre', '#c4a090'), ep=.1, bas=(.5, 'bois', '#5a4256'))
for (t0, t1, k, c) in ((1.6, 5.6, 'robes', '#7a3a44'), (8.6, 12.6, 'livres', '#34586a'), (15.6, 19.6, 'cafe', '#5a4256')): vitrine(z, (9.15, -30), E, 22 - t1, 22 - t0, k, c, f=1.7)
[(P('suspension', (7.7, 3.5, zz), 0, h=.5, col='#5a4256'), m.lampe((7.7, 2.75, zz), '#ffcf94', 1.8, 'lampes', r=.1, halo=.3, portee=8)) for zz in (-12, -19, -26)]; P('banc_public', (8.7, 0, -15.6), -90); P('plante', (8.7, 0, -22.4), h=1.3, graine=3); P('plante', (8.7, 0, -9.), h=1.1, graine=5); m.mur((6, -30), (9.3, -30), 3.5, A=('platre', '#c4a090'), ep=.2); P('affiche', (7.6, 1.7, -29.88), 0, img='bal', l=.8); m.mur((13, -8.), (6, -8.), H5 - .01, y=0., ep=.24, trous=[(3.7, 6.8, 0, 2.9)], A=('platre', cg), plinthe=None)
# place : ouest (immeuble au toit-terrasse), est (grand café), flancs
T = 3.5 + HE  # hauteur du toit-terrasse
immeuble('place', (-PL, 8), W, 12.6, 1, 'creme', '#3d6656', 11, [(1., 4.8, 'cafe', '#3d6656', '#3d7a5a'), (7.6, 11.4, 'robes', '#7a3a44', '#c2505a')], 'plat', prof=11., porte=6.2, balcon=2, nb=5)
immeuble('place', (PL, -8), E, 16., 2, 'brique', '#3f4f7a', 12, [(1.2, 5.2, 'arcade', '#34586a', None), (6.2, 9.8, 'cafe', '#7a3a44', '#c2505a'), (10.8, 14.8, 'cafe', '#7a3a44', '#c2505a')], '#5a5470', balcon=2, nb=6, allume=.08)
def cote(o, u, L, H, mur, gr, vol, et, aff=None):
    mt, c = MUR[mur]; m.z = Zn['place']; u = np.array(u, float); o = np.array(o, float); m.pan((o[0], 0, o[1]), np.array((u[0], 0, u[1])) * L, (0, H, 0), mt, nuance(c, .97)); F = m.fixe; corniche(F, o, u, L, 3.48, c, .2, .2); corniche(F, o, u, L, H - .1, c); [fenetres(F, o + u * .4, u, L - .8, 3.5 + i * HE, 2, c, vol, gr + i, .06) for i in range(et)]; n = np.array([-u[1], u[0]]); r = math.degrees(math.atan2(n[0], n[1])); q = o + u * L / 2 + n * .02
    if aff: P('affiche', (q[0], 1.7, q[1]), r, img=aff, l=1.1)
    e = o + u * L; m.bloc(((o[0] + e[0]) / 2 - n[0] * .3, H / 2, (o[1] + e[1]) / 2 - n[1] * .3), (L if abs(u[0]) > .5 else .5, H, L if abs(u[1]) > .5 else .5))
cote((-RUE, 8), N_, 7, 3.5 + 2 * HE, 'creme', 60, '#6a4a7a', 2, 'affiche_ville'); cote((PL, 8), N_, 7, 3.5 + HE, 'vert', 63, '#8a5a34', 1, 'bal'); cote((-PL, -8), S_, 7, 3.5 + 2 * HE, 'rose', 66, '#34586a', 2, 'journal')
# ── ruelle, escalier de fer et toit-terrasse ──
z = Zn['ouest']; m.z = z; m.mur((-13, -8), (-26, -8), 3.5 + 2 * HE, A=('brique', '#8f5a54'), plinthe=None, ep=.2); m.pan((-13, 0, -4.6), (-11, 0, 0), (0, T, 0), 'platre', '#c9b8a4'); m.mur((-26, -4.6), (-26, -8), 4., A=('brique', '#7a4c4a'), plinthe=None); m.bloc((-26, 4, -6), (.3, 9, 5))
x0, x1 = -14.6, -23.6; F = dans('ouest'); nb = 26; lg = x0 - x1
for i in range(nb): F.boite((x0 - lg * (i + .5) / nb, T * (i + 1) / nb - .03, -5.45), (lg / nb + .06, .05, 1.5), 'metal_peint', '#4a5468', 0)
for s in (-6.2, -4.72): F.boite(((x0 + x1) / 2, T / 2 - .06, s), (math.hypot(lg, T) + .1, .24, .06), 'metal_peint', '#3a4256', .01, (0, 0, -math.degrees(math.atan2(T, lg)))); s < -5 and F.tube([(x0, 1.05, s), (x1, T + 1.05, s)], .025, 6, 'metal_peint', '#3a4256')
[F.cyl((x0 - lg * t, T * t, -6.2), (x0 - lg * t, T * t + 1.05, -6.2), .018, n=5, mat='metal_peint', col='#3a4256') for t in np.linspace(0, 1, 12)]; m.bloc(((x0 + x1) / 2, T / 2 - .13, -5.45), (math.hypot(lg, T), .2, 1.5), (0, 0, -math.degrees(math.atan2(T, lg)))); m.bloc(((x0 + x1) / 2, T / 2 + .5, -6.24), (math.hypot(lg, T), 1.1, .08), (0, 0, -math.degrees(math.atan2(T, lg))))
F.boite((-24.6, T - .04, -5.6), (2., .08, 2.), 'metal_peint', '#4a5468', .01); m.bloc((-24.6, T - .1, -5.6), (2., .2, 2.)); m.bloc((-25.5, T + .5, -5.6), (.1, 1.1, 2.)); m.bloc((-24.6, T + .5, -6.5), (2., 1.1, .1)); F.tube([(-23.6, T + 1.05, -6.5), (-25.5, T + 1.05, -6.5), (-25.5, T + 1.05, -4.6)], .025, 6, 'metal_peint', '#3a4256'); [F.cyl((x, 0, zz), (x, T, zz), .05, n=6, mat='metal_peint', col='#3a4256') for x, zz in ((-25.4, -6.4), (-23.7, -6.4))]
m.pan((-26, T, 8), (13, 0, 0), (0, 0, -12.6), 'beton', '#8a8090'); m.bloc((-19.5, T / 2, 1.7), (12.96, T, 12.56))
[F.boite(c_, t, 'platre', '#c9b8a4', .02, decoupe=1.4) for c_, t in (((-13.12, T + .42, 1.7), (.24, .84, 12.6)), ((-19.5, T + .42, 7.88), (13, .84, .24)), ((-25.88, T + .42, 1.7), (.24, .84, 12.6)), ((-18.2, T + .42, -4.48), (9.8, .84, .24)))]; [F.boite(c_, t, 'pierre', '#d2c2ae', .01, decoupe=1.4) for c_, t in (((-13.12, T + .87, 1.7), (.36, .08, 12.7)), ((-19.5, T + .87, 7.88), (13.1, .08, .36)), ((-18.2, T + .87, -4.48), (9.9, .08, .36)))]
[m.bloc(c_, t) for c_, t in (((-13.12, T + .6, 1.7), (.24, 1.2, 12.6)), ((-19.5, T + .6, 7.88), (13, 1.2, .24)), ((-25.88, T + .6, 1.7), (.24, 1.2, 12.6)), ((-18.2, T + .6, -4.48), (9.8, 1.2, .24)))]
P('citerne', (-23.6, T, 5.4)); P('clim', (-24.6, T, .6), 90); P('souche_chem', (-20.4, T, 7.2)); P('antenne', (-21.6, T, 7.)); P('caisse', (-14.2, T, 6.6), 12, t=.7); P('caisse', (-15.1, T, 7.1), -20, t=.5); P('bac', (-14., T, -3.6), 90, l=1.6, graine=4); P('bac', (-14., T, -1.4), 90, l=1.6, graine=7); P('chaise', (-15.6, T, 1.2), 100); P('chaise', (-15.8, T, 2.6), 70); P('table_basse', (-15., T, 1.9), 90, l=.8, prof=.5); P('guirlande', (-19, T + 2.4, 1.4), 90, l=11., n=20, fleche=.5, cols='#ffb45a,#ffdf9a'); F = dans('ouest'); [F.cyl((-19, T, zz), (-19, T + 2.5, zz), .03, n=6, mat='metal_peint', col='#3a4256') for zz in (-4.2, 7.)]; m.lampe((-18.4, T + 2., 1.4), '#ffc890', 1.8, 'lampes', r=.4)
P('carton', (-24.6, 0, -7.3), 20); P('carton', (-25.1, 0, -6.6), -10, t=.36); P('poubelle', (-13.6, 0, -7.5)); m.lampe((-14.4, 3., -7.7), '#ffcf94', 1.6, 'lampes', r=.1, halo=.3); P('applique', (-14.4, 2.9, -7.88), 0); P('decalque', (-20, 1.8, -7.88), 0, l=2., img='poing')
# ── fond nord : le cinéma ──
z = Zn['nord']; m.z = z; m.mur((-RUE - .1, Z0), (RUE + .1, Z0), 11., trous=[(3.6, 8.6, 0, 2.7)], A=None, B=('platre', '#7a4a6a'), ep=.3, plinthe=None); F = m.fixe
m.sol(-3, Z0 - 2.4, 3, Z0, .0, 'carrelage', '#8a5a6a'); m.plafond(-3, Z0 - 2.4, 3, Z0, 2.7, 'platre', '#c9a9a4'); m.mur((-3, Z0 - 2.4), (3, Z0 - 2.4), 2.7, A=None, B=('bois', '#6a3a4a')); m.mur((-2.7, Z0), (-2.7, Z0 - 2.4), 2.7, A=('bois', '#6a3a4a')); m.mur((2.7, Z0 - 2.4), (2.7, Z0), 2.7, A=('bois', '#6a3a4a')); [F.boite((x, 1.1, Z0 - 2.26), (1.1, 2.2, .1), 'bois', '#8a2f3e', .02, bois=1) for x in (-1.2, 0, 1.2)]; [F.boite((x + .4, 1.1, Z0 - 2.18), (.05, .4, .05), 'metal', '#d8b06a', .01) for x in (-1.2, 0, 1.2)]
F.boite((0, 3.1, Z0 + .8), (6.6, .5, 1.9), 'metal_peint', '#3a2436', .04); F.boite((0, 3.42, Z0 + .84), (6.8, .08, 2.), 'metal_peint', '#d8b06a', .01); F.boite((0, 2.84, Z0 + .8), (6.4, .04, 1.8), 'uni', '#ffe2a8', 0, lueur=.75); [F.boule((x, 3.1, Z0 + 1.78), .045, 6, 'uni', '#ffe6a8', lueur=1.) for x in np.linspace(-3.2, 3.2, 22)]; P('lettres', (0, 3.6, Z0 + 1.6), 0, t='CINEMA', h=.9)
F = dans('nord'); [F.boite((x, 7., Z0 + .3), (.5, 6.6, .3), 'pierre', '#b58a9a', .03, decoupe=1.4) for x in (-4.9, 4.9, -3.2, 3.2)]; F.boite((0, 6.8, Z0 + .2), (5.8, 3.4, .06), 'uni', '#efe0ce', .01); F.panneau_image((0, 6.8, Z0 + .24), 3.2, 3.2, 'lune'); F.boite((0, 10.4, Z0 + .3), (12.2, .3, .5), 'pierre', '#b58a9a', .02, decoupe=1.4); F.boite((0, 11.2, Z0 - .1), (7., 1.4, .4), 'platre', '#7a4a6a', .04); [P('affiche', (x, 1.5, Z0 + .17), 0, img=i, l=1., h=1.4) for x, i in ((-4.3, 'bal'), (4.3, 'affiche_ville'))]; m.lampe((0, 2.6, Z0 + .9), '#ffd9a0', 5., 'lampes', 'plaque', taille=(6., 1.6)); m.lampe((0, 2.4, Z0 - 1.2), '#ffb08a', 1.6, 'lampes', r=.2); m.lampe((0, 4.4, Z0 + 2.6), '#ffd9a0', 2.4, 'lampes', r=.5)
m.bloc((0, 5, Z0 - 2.5), (14, 10, .4)); m.bloc((-4.5, 5, Z0 - .1), (3.4, 10, .5)); m.bloc((4.5, 5, Z0 - .1), (3.4, 10, .5))
# ── sud : barrage et camionnette (posée par le script), suite de la rue dessinée ──
m.z = Zn['sud']; m.bloc((0, 5, Z1 + 1.4), (14, 10, .3)); F = m.fixe
@meuble('propre', portee=90.)
def barrage(): F = Forme(); [F.tube([(x, 0, -.3), (x, .95, 0), (x, 0, .3)], .03, 6, 'metal_peint', '#4a5148') for x in (-.95, .95)]; [F.boite((-.84 + i * .24, .82, .02), (.24, .2, .04), 'metal_peint', ('#c2303e', '#efe6d6')[i % 2], 0) for i in range(8)]; F.boite((0, .45, .02), (1.96, .1, .04), 'metal_peint', '#efe6d6', .005); F.boule((-.95, 1.05, 0), .07, 8, 'uni', '#ff8a3a', lueur=1.); F.solide((0, .6, 0), (2., 1.2, .4)); return F
[P('barrage', (x, 0 if abs(x) > 3.5 else -.1, Z1 + .6), r) for x, r in ((-4.8, 6), (-2.4, -4), (0, 3), (2.4, -5), (4.8, 4))]; m.lampe((0, 1., Z1 + .6), '#ff9a4a', 1.2, 'lampes', r=.3)
# silhouettes de la ville, au loin
def loin(x, z, l, h, k, zone):
    F = dans(zone); q = np.random.default_rng(k); c = ('#3a3658', '#443a5a', '#33385a', '#4a3e58')[k % 4]; F.boite((x, h / 2 - 1, z), (l, h + 2, l * .8), 'uni', c, 0); k % 2 and F.mail([(x - l / 2, h, z - l * .4), (x + l / 2, h, z - l * .4), (x + l / 2, h, z + l * .4), (x - l / 2, h, z + l * .4), (x, h + 2.6, z)], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)], 'uni', nuance(c, .85), False); [F.boite((x + q.uniform(-l * .4, l * .4), q.uniform(5, h - 1), z + s * l * .405), (.8, 1.1, .05), 'uni', '#ffb868', 0, lueur=.55) for s in (-1, 1) for _ in range(2)]
k = 0
for x, z, l, h in [(sx * (13 + 8 * i), 42 + 6 * i, g.uniform(6, 8), g.uniform(8, 13)) for sx in (-1, 1) for i in range(3)] + [(-24 + i * 8 + g.uniform(-1, 1), -46 - 5 * (i % 2), g.uniform(6.5, 9), g.uniform(13, 24)) for i in range(7)] + [(sx * (22 + 6 * (i % 2)), -30 + i * 9, g.uniform(6, 8.4), g.uniform(11, 20)) for sx in (1,) for i in range(8)] + [(-(32 + 5 * (i % 2)), -28 + i * 9, g.uniform(6, 8.4), g.uniform(10, 18)) for i in range(7)] + [(-15.6, -15, 7, 8), (-16, -25, 7, 9), (-16, 20, 8, 8.6), (16, 16, 7, 8), (17, 25, 7, 10)]: loin(x, z, l, h, k, 'rue'); k += 1
# ── vie de la rue : tout est resté en plan ──
P('fontaine', (0, 0, 0)); P('kiosque', (-9.4, 0, 4.4), 120); P('boite_lettres', (-5.4, 0, 14.7), 90)
for x, z, r in ((-8.2, -5.6, 20), (8.6, -5.4, -30), (9.2, 5.6, 200)): P('arbre', (x, 0, z), r * 3, h=5.4, col='#4a6e56', graine=int(abs(x * 3))); F = dans('place'); F.tour((x, 0, z), [(.95, 0), (.95, .22), (.8, .24), (.78, .1), (0, .1)], 10, 'pierre', '#b9aeb8')
for x, z, r in ((-3.9, 5.4, 30), (4.2, -5.2, 210), (-4.6, -4.2, 150)): P('banc_public', (x, 0, z), r)
for i, (x, z, c, ou) in enumerate(((10.4, -2., '#c2505a', 1), (10.2, 1.6, '#efe4d2', 1), (10.6, 4.2, '#c2505a', 0))): P('table_ronde', (x, 0, z), ray=.42, h=.72); P('parasol', (x, 0, z), col=c, ouvert=ou); P('chaise', (x - .8, 0, z + .1), 90 + 14 * i); P('chaise', (x + .1, 0, z + .85), 184 + 20 * i)
P('chaise', (8.7, .22, -.4), (90, 30, 0), solide=False); P('chevalet', (11.8, 0, 6.6), -120); P('chevalet', (-4.4, 0, 24.4), 60); P('velo', (-4.6, .06, 12.6), (0, 20, 78), solide=False); P('velo', (5.5, 0, 14.4), 4, col='#4a7a9a'); P('caisse', (5.4, 0, 21.), 10, t=.5); P('bac', (-5.6, 0, 8.7), 0, l=.9, graine=1); P('bac', (-5.5, 0, 19.4), 90, l=1.5, graine=3); P('bac', (-5.5, 0, -14.6), 90, l=1.4, graine=5); P('poubelle', (4.2, 0, 11.)); P('poubelle', (-4.2, 0, -21.4)); P('banc_public', (-5.4, 0, -22.4), 90); P('carton', (-4.7, 0, -30.6), 14); P('voiture', (2.3, -.1, 17.8), 0, col='#7a8aa8'); P('voiture', (-2.3, -.1, -14.6), 178, col='#a85a52'); P('voiture', (2.4, -.1, -25.2), 4, col='#5a7a6a'); P('echafaudage', (-5.3, 0, -21.4), 90, l=6.4)
for x, z, i in ((1.6, 12.4, 'encre1'), (-1.4, -19.6, 'encre2'), (0.8, 25., 'journal'), (-2.2, 4.6, 'journal'), (3.4, 2.9, 'marelle'), (-1.8, -28, 'journal')): P('decalque', (x, .008 if abs(z) < 8 else -.092, z), (-90, 0, g.uniform(0, 360)), l=.5 if i == 'journal' else 1.3 if i != 'marelle' else 1.6, h=.65 if i == 'journal' else 0., img=i)
[P('enseigne_drap', (x, 3.1, z), r, forme=f) for x, z, r, f in ((5.1, 16., 180, 'pain'), (-5.1, 9.4, 0, 'fleur'), (5.1, 29., 180, 'botte'), (-5.1, -26., 0, 'jouet'), (5.1, 8.6, 180, 'note'))]; P('enseigne', (-5.93, 3.02, 20.2), 90, img='biblio', l=2., h=.6, lueur=.35); P('enseigne', (-5.93, 3.02, -10.5), 90, img='pharmacie', l=1.8, h=.58, lueur=.6); P('enseigne', (-12.92, 3.1, 1.8), 90, img='hotel', l=2.1, h=.58, lueur=.5)
P('guirlande', (0, 6.4, 24.), 0, l=12., n=20, fleche=.5, cols='#c2505a,#efe4d2,#4a7a9a'); P('guirlande', (0, 6.2, 12.), 0, l=12., n=20, fleche=.5, cols='#efe4d2,#e0b84a,#c2505a'); P('fanions', (0, 6.6, 18.), 0, l=12., cols='#c2505a,#efe4d2,#4a7a9a'); P('fanions', (0, 6.8, -13.), 0, l=12., cols='#e0b84a,#efe4d2,#8a5ac2'); P('guirlande', (0, 6.4, -20.), 0, l=12., n=20, fleche=.5, cols='#c2505a,#efe4d2,#4a7a9a')
# toits
for x, z, y, n, r in ((-10, 28.6, 10.1, 3, 90), (-9.4, 9.4, 10.1, 2, 90), (9.6, 16, 10.1, 3, 90), (-9.6, -18, 10.1, 3, 90), (9.6, -12, 10.1, 2, 0), (-9, 19.4, 9.3, 2, 90), (9, 11, 9.3, 2, 90), (9.6, 27, 12.6, 3, 90), (-9.4, -10, 12.6, 3, 90), (-9, -31, 9.3, 2, 90), (16.4, 3, 12.6, 3, 90)): P('souche_chem', (x, y, z), r, n=n)
P('citerne', (9.4, 10.1, 20.4)); P('citerne', (-9.6, 10.1, -22.4)); P('citerne', (9.8, 10.1, -24)); P('clim', (-9., 10.1, 25), 20); P('clim', (9.8, 10.1, -18), 90); [P('antenne', (x, y, z), 40 * i) for i, (x, y, z) in enumerate(((-8.6, 10.1, 11.4), (8.4, 10.1, 18.4), (-8.4, 10.1, -24), (8.6, 10.1, -28), (-7.8, 9.2, 17), (7.8, 9.2, 9.6)))]
# réverbères
REV = [(-3.9, 27.5), (3.9, 21.4), (-3.9, 16.6), (4., 9.4), (-6.4, 6.6), (6.6, 6.8), (6.8, -6.6), (-6.4, -7.), (3.9, -14), (-3.9, -18.4), (3.9, -23.4), (-3.9, -28.6), (-11.6, -2.6), (11.8, .2)]
for i, (x, z) in enumerate(REV): P('reverbere', (x, 0, z), 90 * (i % 2)); m.lampe((x, 3.62, z), '#ffca82', 2.3, 'lampes', r=.12, halo=.7, portee=13)
# lumières du ciel
m.lampe((0, 0, 0), '#ff9a62', 1.5, 'soir', 'soleil', dir=(.62, -.36, .5), r=.02); m.lampe((0, 0, 0), '#9ab4ff', .8, 'lune', 'soleil', dir=(-.42, -.72, .4), r=.02); m.lampe((0, 0, 0), '#ffc090', 2.4, 'aube', 'soleil', dir=(.1, -.27, -1.), r=.015)
# ── objets du script ──
@meuble(None, portee=60.)
def flechette(): F = Forme(); F.cyl((0, 0, -.05), (0, 0, .05), .012, n=8, mat='uni', col='#7bf0c8', lueur=.5); F.cyl((0, 0, .05), (0, 0, .12), .003, n=4, mat='metal', col=METAL); [F.boite((0, 0, -.08), (.05, .004, .06), 'uni', '#ff4a5a', 0, (0, 0, a)) for a in (0, 60, 120)]; return F
@meuble(None, portee=140.)
def fusil_long(): F = Forme(); F.boite((0, 0, -.1), (.05, .09, .6), 'metal_peint', '#2a2f3a', .01); F.cyl((0, .01, .2), (0, .01, .95), .018, n=7, mat='metal', col='#4a4f5a'); F.cyl((0, .085, -.12), (0, .085, .16), .03, n=9, mat='metal_peint', col='#1c1f2a'); F.boite((0, -.05, -.42), (.045, .13, .24), 'metal_peint', '#3a3a30', .01); F.boule((0, .085, .165), .02, 7, 'uni', '#ff2a44', lueur=1.); return F
@meuble()
def valise(): F = Forme(); F.boite((0, .22, 0), (.62, .42, .2), 'cuir', '#7a4a3c', .03); F.tube([(-.08, .43, 0), (-.08, .5, 0), (.08, .5, 0), (.08, .43, 0)], .012, 5, 'metal', METAL); [F.boite((s * .2, .22, 0), (.04, .43, .21), 'cuir', '#4a2f2a', 0) for s in (-1, 1)]; return F
[P.cle(n, _nom=n) for n in ('cabine', 'camionnette', 'flechette', 'fusil_long', 'valise', 'velo', 'parasol', 'barrage')]; P.cle('camionnette', _nom='camionnette_fermee', ouverte=0)
for n, p, r in (('depart', (0, -.1, 27.4), 180), ('sud', (0, -.1, 18), 180), ('place', (0, 0, 4.6), 180), ('fontaine', (0, 0, 3.4), 180), ('kiosque', (-7.8, 0, 3.4), 120), ('ruelle', (-14, 0, -6.9), -90), ('toit', (-17, T, 0), 90), ('toit_bord', (-14.6, T, .4), 90), ('escalier', (-14.2, 0, -5.4), -90), ('galerie', (7.8, 0, -19), 0), ('galerie_s', (7.6, 0, -9.4), 0), ('galerie_n', (7.8, 0, -28), 180), ('nord', (0, -.1, -20), 180), ('cinema', (0, -.1, -30.6), 180), ('porche', (0, 0, -35), 0), ('camion', (0, -.1, 26.4), 0), ('derriere_camion', (0, -.1, 22.6), 0), ('terrasse', (9.4, 0, 0), -90), ('cab0', (4.7, 0, 13.), -90), ('cab1', (-11.6, 0, 6.9), 180), ('cab2', (10.9, 0, -6.9), 0), ('cab3', (-4.7, 0, -26.2), 90)): m.repere(n, p, r)
for n, p in (('tir0', (-6.9, 3.5 + 2 * HE, 26.6)), ('tir1', (6.9, 3.5 + 2 * HE, 19)), ('tir2', (-6.9, 3.5 + 2 * HE, 11.6)), ('tir3', (-13.9, T, 3.6)), ('tir4', (6.9, H5, -12.6)), ('tir5', (-6.9, 3.5 + 2 * HE, -19.4)), ('tir6', (6.9, H5, -26.4)), ('tir7', (1.2, 11.9, -34.3))): m.repere(n, p, 90 if p[0] < 0 else -90, hors=True)
m.cuire(apercu='apercu' in sys.argv)
