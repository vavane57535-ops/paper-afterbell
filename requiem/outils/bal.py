"""Le bal d'Halloween : gymnase décoré, bout du couloir nord, coin maternelle. Mêmes axes et même gymnase que l'école.
bal.py [apercu] -> res/lieux/bal"""
import sys, ast, pathlib; from mobilier import *
m = Monde('bal', 12, couches=('normal', 'nuit', 'scene', 'alarme'), ciel={'nuit': (('#2a3a72', .36), ('#4a4a86', .24), ('#0a0a14', .0))}, volume=(.9, .85)); P = Mobilier(m); g = np.random.default_rng(31)
# meubles et murs de l'école : repris de son script, sans le lancer
_t = ast.parse((pathlib.Path(__file__).parent / 'ecole.py').read_text()); _ga = {'f_', 'COUL', 'CLA', 'MUS', 'COU', 'GYM', 'RES', 'DEH', 'PAT', 'CAN', 'L1', 'L2', 'PORTES', 'LETTRES', 'FG', 'R_'}
_ok = [n for n in _t.body if isinstance(n, ast.FunctionDef) and (n.decorator_list or n.name in ('mur', 'haut')) or isinstance(n, ast.Assign) and any(getattr(q, 'id', '') in _ga for t in n.targets for q in (t.elts if isinstance(t, ast.Tuple) else [t]))]
H, HG, HM, SOL = 3.4, 7., 3.2, -.45
exec(compile(ast.Module(_ok, []), 'ecole.py', 'exec'))
LETTRES['B'] = [[(0, 0), (0, 6), (3, 6), (3.4, 5), (3, 3.2), (0, 3.2)], [(3, 3.2), (3.8, 2), (3, 0), (0, 0)]]
_bo, _cy = Forme.boite, Forme.cyl
Forme.boite = lambda s, c, t, mat='uni', col='#ffffff', b=.008, *a, **k: _bo(s, c, t, mat, col, 0 if b <= .008 or (b <= .014 and min(t) < .13) else b, *a, **k)
Forme.cyl = lambda s, a, b, r0, r1=None, n=12, *q, **k: _cy(s, a, b, r0, r1, min(n, 6) if max(r0, r1 or 0) < .035 else n, *q, **k)
OR, VI, NO, CR = '#ff9b45', '#8a5ac2', '#2b1a3a', '#efe6f6'
MAT = f_('#e3d3b4', (1.05, 'bois', '#7fa3a0'))
for n, a, b in (('gym', (-5, 0, -27.6), (16, HG, -10.6)), ('couloir', (-8, 0, -10.6), (19, H, -7)), ('maternelle', (19, 0, -14), (29.6, HM, -4))): m.zone(n, a, b)
m.zone('patio', (-8, 0, -7), (19, 7, .5), ext=True); Z = {z['nom']: i for i, z in enumerate(m.zones)}
def dans(n): m.z = Z[n]; return m.zones[m.z]
# ── coque ──
dans('gym'); m.sol(-5, -27.6, 16, -10.6, 0, 'parquet', '#a07a60'); m.plafond(-5, -27.6, 16, -10.6, HG, 'metal_peint', '#5f5a78')
dans('couloir'); m.sol(-8, -10.6, 19, -7, 0, 'carrelage', '#aba3b8'); m.plafond(-8, -10.6, 19, -7, H, 'dalle', '#cdc7d8')
dans('maternelle'); m.sol(19, -14, 29.6, -4, 0, 'parquet', '#b58f6e'); m.plafond(19, -14, 29.6, -4, HM, 'platre', '#d8cfd6')
dans('patio'); m.sol(-8, -7, 19, .5, -.02, 'herbe', '#4a5a4c'); m.fixe.boite((5.5, 1.6, .4), (27, 3.4, .2), 'brique', '#6d5f70', 0, solide=True); [P('arbre_mort', (x, 0, z), k * 70, e=.8, graine=k, h=4.4) for k, (x, z) in enumerate(((-4.5, -3), (4.6, -2.2), (12.4, -3.4)))]; [P('tombe', (x, 0, z), r, graine=k) for k, (x, z, r) in enumerate(((1.2, -4.4, 170), (2.6, -4.7, 190), (9., -4.6, 175)))]; P('citrouille', (7.6, 0, -5.4), 180, t=.36)
dans('gym'); mur('x', -10.6, -5, 16, GYM, COUL, [('p', 'gym', 1.6, L2, 2.4), ('p', 'gym_e', 12, L2, 2.4)]); mur('z', -5, -27.6, -10.6, DEH, GYM); haut('z', -5, -27.6, -10.6, None, GYM, H, HG); mur('z', 16, -27.6, -10.6, GYM, DEH); haut('z', 16, -27.6, -10.6, GYM, None, H, HG); mur('x', -27.6, -5, 16, DEH, GYM, [('p', 'secours', .4, L2, 2.4)]); haut('x', -27.6, -5, 16, None, GYM, H, HG, FG(1)); haut('x', -10.6, -5, 16, GYM, None, H, HG, FG(-1))
dans('couloir'); mur('x', -10.6, -8, -5, DEH, COUL); mur('x', -10.6, 16, 19, DEH, COUL); mur('z', -8, -10.6, -7, DEH, COUL, [('p', 'bout', -8.8, 2.2, 2.4)]); mur('x', -7, -8, 19, COUL, PAT, [('f', t, 2.6, 1., 2.8, -1) for t in (-3.4, 3., 9.4, 15.4)])
dans('maternelle'); mur('z', 19, -14, -10.6, DEH, MAT); mur('z', 19, -10.6, -7, COUL, MAT, [('p', 'maternelle', -7.95, L1), ('v', -9.6, 1.5, 1.05, 2.45)]); mur('z', 19, -7, -4, DEH, MAT); mur('x', -14, 19, 29.6, DEH, MAT, [('f', 24.6, 2.6, .9, 2.5, 1, '#c98a5a')], h=HM); mur('x', -4, 19, 29.6, MAT, DEH, h=HM); mur('z', 29.6, -14, -4, MAT, DEH, [('f', -11.2, 2., .9, 2.5, -1, '#6a8a9a')], h=HM)
# ── décor de fête ──
@meuble(None)
def nappe_ronde(r=.62, h=.76, col='#6a3a8a', bord=OR):
    """Table ronde à nappe tombante : on peut se glisser dessous."""
    F = Forme(); n = 28; an = np.linspace(0, 2 * np.pi, n + 1)[:-1]; V, T = [], []
    for y, k, w in ((h, 1., 0), (h - .02, 1.03, 0), (h * .55, 1.07, .035), (.03, 1.13, .075)): V += [(math.cos(a) * (r * k + w * math.sin(a * 9)), y, math.sin(a) * (r * k + w * math.sin(a * 9))) for a in an]
    for j in range(3): T += [t for i in range(n) for a, b in ((j * n + i, j * n + (i + 1) % n),) for t in ((a, b, b + n), (a, b + n, a + n))]
    F.mail(V, T, 'tissu', col); F.cyl((0, h - .004, 0), (0, h + .008, 0), r * 1.01, n=n, mat='tissu', col=nuance(col, 1.15)); [F.quad(*[(math.cos(b) * q, h + .0095, math.sin(b) * q) for b, q in ((a1, r * .82), (a0, r * .82), (a0, r * .9), (a1, r * .9))], 'uni', bord) for a0, a1 in zip(an, np.r_[an[1:], 2 * np.pi])]; return F
@meuble()
def nappe_longue(l=2.6, p=.8, h=.8, col='#5a2f7a', bord=OR):
    F = Forme(); n = int(l / .11); X = np.linspace(-l / 2, l / 2, n + 1); F.boite((0, h, 0), (l + .02, .03, p + .02), 'tissu', nuance(col, 1.12), .008)
    for s in (1, -1): z = lambda i, j: s * (p / 2 + .012 + j * (.015 + .028 * math.sin(i * 1.4))); V = [(x, h * (1 - j * .49), z(i, j)) for j in range(3) for i, x in enumerate(X)]; F.mail(V, [t for j in range(2) for i in range(n) for a in (j * (n + 1) + i,) for t in ((a, a + n + 1, a + n + 2), (a, a + n + 2, a + 1))], 'tissu', col)
    [F.boite((s * (l / 2 + .012), h / 2, 0), (.012, h - .04, p), 'tissu', nuance(col, .9), 0) for s in (1, -1)]
    for i in range(int(l / .2)): x = -l / 2 + .1 + i * .2; F.mail([(x - .1, h - .015, p / 2 + .03), (x + .1, h - .015, p / 2 + .03), (x, h - .19, p / 2 + .045)], [(0, 2, 1), (0, 1, 2)], 'tissu', bord if i % 2 else CR, False)
    return F
@meuble(None, False)
def ballons(n=5, graine=0, h=1.4, cols='#ff9b45,#8a5ac2,#2b1a3a,#efe6f6'):
    F = Forme(); q = np.random.default_rng(graine); C = cols.split(',')
    for i in range(n): a = i * 2.4; x, z, y = math.cos(a) * .22 * (i > 0), math.sin(a) * .22 * (i > 0), h + q.uniform(-.25, .25); F.boule((x, y, z), (.15, .19, .15), 10, 'plastique', C[(i + graine) % len(C)]); F.tube([(0, 0, 0), (x * .3, h * .5, z * .3), (x, y - .19, z)], .004, 4, 'uni', '#d8d1e0')
    return F
@meuble(None, False)
def drape(l=9., f=1.1, col='#5a2f7a', la=.7):
    """Grand voile tendu sous le plafond, de (0,0,0) à (l,0,0), avec sa flèche."""
    F = Forme(); n, k = 12, 4; V = [(l * i / n, -f * 4 * (i / n) * (1 - i / n) - (.18 * math.sin(j / k * math.pi)), (j / k - .5) * la * (1 - .35 * math.sin(math.pi * i / n))) for i in range(n + 1) for j in range(k + 1)]; F.mail(V, [t for i in range(n) for j in range(k) for a in (i * (k + 1) + j,) for t in ((a, a + 1, a + k + 2), (a, a + k + 2, a + k + 1), (a, a + k + 2, a + 1), (a, a + k + 1, a + k + 2))], 'tissu', col); return F
@meuble(None, False)
def chauves_souris(n=5, graine=0, l=2.4):
    F = Forme(); q = np.random.default_rng(graine)
    for i in range(n):
        with F.la((q.uniform(-l / 2, l / 2), q.uniform(-.5, .5), q.uniform(-.3, .3)), (q.uniform(-20, 20), q.uniform(-50, 50), q.uniform(-20, 20)), q.uniform(.7, 1.2)):
            for s in (1, -1): F.mail([(0, .04, 0), (s * .1, .1, .03), (s * .28, .03, .07), (s * .2, -.03, .05), (s * .13, .0, .035), (s * .07, -.06, .02), (0, -.05, 0)], [t for j in range(1, 6) for t in ((0, j, j + 1), (0, j + 1, j))], 'papier', '#17101f', False)
            F.boule((0, .02, 0), (.035, .06, .03), 7, 'papier', '#17101f')
    return F
@meuble(None, False)
def fantome_pendu(graine=0):
    F = Forme(); n = 18; an = np.linspace(0, 2 * np.pi, n + 1)[:-1]; V, T = [], []; V.append((0, .3, 0))
    for y, r, w in ((.27, .13, 0), (.12, .19, 0), (-.1, .2, .02), (-.4, .24, .05), (-.75, .3, .09)): V += [(math.cos(a) * (r + w * math.sin(a * 5 + graine)), y + (w and w * .6 * math.sin(a * 5 + graine)), math.sin(a) * (r + w * math.sin(a * 5 + graine))) for a in an]
    T += [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]; T += [t for j in range(4) for i in range(n) for a, b in ((1 + j * n + i, 1 + j * n + (i + 1) % n),) for t in ((a, b, b + n), (a, b + n, a + n))]; F.mail(V, T, 'tissu', '#e9e3f1', angle=80); [F.boule((x, .1, .175), (.03, .05, .02), 8, 'uni', '#120d18') for x in (-.07, .07)]; F.boule((0, -.02, .19), (.035, .045, .015), 8, 'uni', '#120d18'); F.cyl((0, .3, 0), (0, 1.6, 0), .004, n=4, col='#cfc8d6'); return F
@meuble(None)
def boule_facettes(r=.42):
    F = Forme(); q = np.random.default_rng(3); C = ['#dfe6ff', '#b9c4ec', '#ffffff', '#c9b4f0', '#ffd9b0']; n = 11
    for i in range(1, n):
        t = math.pi * i / n; k = max(5, int(2 * math.pi * math.sin(t) * r / .125))
        for j in range(k): a = 2 * math.pi * (j + .5 * (i % 2)) / k; d = np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)]); F.boite(d * r, (.112, .112, .02), 'glace', C[q.integers(5)], 0, (math.degrees(-math.asin(d[1])), math.degrees(math.atan2(d[0], d[2])), 0), lueur=.35 if q.random() < .3 else 0)
    F.boule((0, 0, 0), r * .97, 14, 'metal', '#4a4560'); F.cyl((0, r, 0), (0, r + 1.1, 0), .012, n=6, mat='metal', col='#8a859c'); return F
@meuble(None)
def piste(n=6, t=1.15):
    """Dalles lumineuses de la piste de danse ; uEmis règle l'éclat depuis le script."""
    F = Forme(); C = [OR, VI, '#ff5a8a', '#5ab8ff', '#ffd35a', '#a46bff']; F.boite((0, .012, 0), (n * t + .16, .024, n * t + .16), 'plastique', '#17121f', .01); [F.boite(((i - (n - 1) / 2) * t, .027, (j - (n - 1) / 2) * t), (t - .07, .012, t - .07), 'plastique', C[(i * 2 + j * 3 + i * j) % 6], .004, lueur=.16) for i in range(n) for j in range(n)]; return F
@meuble(None)
def platines(): F = Forme(); F.boite((0, .06, 0), (1.5, .12, .56), 'plastique', '#1c1826', .02); [(F.cyl((x, .12, 0), (x, .135, 0), .2, n=28, mat='plastique', col='#0f0c16'), F.cyl((x, .135, 0), (x, .139, 0), .07, n=16, mat='papier', col=c), F.boule((x, .142, 0), .012, 6, 'metal', METAL), F.tube([(x + .24, .16, -.2), (x + .22, .165, 0), (x + .13, .15, .08)], .009, 5, 'metal', METAL)) for x, c in ((-.45, OR), (.45, VI))]; [F.boite((-.1 + i * .066, .127, z), (.036, .016, .05), 'plastique', c, 0, lueur=.6) for i, c in enumerate(('#7df0c4', OR, '#ff5a8a', '#5ab8ff')) for z in (-.16, -.06)]; [F.boite((-.09 + i * .09, .128, .13), (.012, .02, .14), 'metal', '#8a859c', 0) for i in range(3)]; return F
@meuble(None)
def saladier(col='#c2304a'): F = Forme(); F.tour((0, 0, 0), [(.12, 0), (.1, .03), (.06, .05), (.24, .16), (.31, .3), (.3, .31), (.27, .29), (0, .29)], 24, 'glace', '#cfe0f0'); F.cyl((0, .262, 0), (0, .27, 0), .285, n=24, mat='glace', col=col, lueur=.12); [F.boule((math.cos(a) * r, .275, math.sin(a) * r), .03, 7, 'uni', c) for a, r, c in ((.4, .15, '#ffd35a'), (2., .18, OR), (3.9, .12, '#efe6f6'), (5.2, .2, '#ffd35a'))]; F.tube([(.05, .28, 0), (.24, .42, .02), (.36, .5, .03)], .012, 6, 'metal', METAL); return F
@meuble(None)
def gobelets(n=8, graine=0): F = Forme(); q = np.random.default_rng(graine); C = [OR, VI, CR, '#2b1a3a']; [F.tour((x, 0, z), [(.028, 0), (.038, .1), (.034, .1), (.026, .012), (0, .012)], 10, 'plastique', C[q.integers(4)]) for x, z in zip(q.uniform(-.34, .34, n), q.uniform(-.16, .16, n))]; return F
@meuble(None)
def briquettes(): F = Forme(); C = ['#ff9b45', '#c2304a', '#7a9a5a', '#8a5ac2']; [(F.boite((-.3 + (i % 5) * .13, .065 + (i // 5) * .13, 0), (.085, .125, .06), 'papier', C[(i * 3) % 4], .004), F.tube([(-.28 + (i % 5) * .13, .128 + (i // 5) * .13, .01), (-.28 + (i % 5) * .13, .16 + (i // 5) * .13, .01), (-.255 + (i % 5) * .13, .175 + (i // 5) * .13, .02)], .005, 5, 'plastique', '#f1ecf4')) for i in range(9)]; return F
@meuble(None)
def gateaux(graine=0):
    F = Forme(); q = np.random.default_rng(graine); F.tour((0, 0, 0), [(.12, 0), (.03, .03), (.03, .13), (.26, .15), (.27, .165), (0, .16)], 20, 'faience', '#e6dfee')
    for i in range(9): a, r = i * .7, .19 if i < 7 else .06; x, z = math.cos(a) * r, math.sin(a) * r; F.cyl((x, .165, z), (x, .205, z), .034, .044, 9, 'papier', NO); F.boule((x, .225, z), (.05, .035, .05), 8, 'uni', (OR, '#a4c26a', VI, CR)[(i + graine) % 4]); F.boule((x, .26, z), .01, 5, 'uni', '#120d18')
    return F
@meuble(None)
def boite_conserve(col='#c2505a'): F = Forme(); F.cyl((0, 0, 0), (0, .19, 0), .075, n=16, mat='papier', col=col); [F.cyl((0, y, 0), (0, y + .012, 0), .079, n=16, mat='metal', col=METAL) for y in (0, .178)]; [F.boule((x, .115, .07), (.014, .022, .01), 6, 'uni', '#120d18') for x in (-.026, .026)]; F.boite((0, .07, .073), (.05, .008, .008), 'uni', '#120d18', 0); return F
@meuble(None)
def balle(): F = Forme(); F.boule((0, 0, 0), .07, 10, 'tissu', OR); F.tour((0, -.008, 0), [(.071, 0), (.072, .008), (.071, .016)], 14, 'tissu', NO); return F
@meuble()
def stand(l=2.6, col=OR, col2=NO, h=2.5):
    """Barnum rayé : comptoir devant, auvent en festons."""
    F = Forme(); [F.boite((s * l / 2, h / 2, z), (.07, h, .07), 'bois', '#6d4a3c', .008, bois=1, solide=True) for s in (1, -1) for z in (.42, -.42)]; k = int(l / .26); w = l / k
    for i in range(k): x = -l / 2 + w * (i + .5); c = col if i % 2 else col2; F.boite((x, h + .1, .3), (w, .02, .92), 'tissu', c, 0, (24, 0, 0)); F.boite((x, h + .1, -.3), (w, .02, .74), 'tissu', c, 0, (-24, 0, 0)); F.cyl((x, h - .1, .716), (x, h - .1, .73), w / 2, n=10, mat='tissu', col=c)
    return F
@meuble(None)
def miroir_pied(): F = Forme(); F.boite((0, .95, 0), (.7, 1.7, .05), 'bois', '#7a5a4a', .02, (-6, 0, 0)); F.boite((0, .95, .03), (.58, 1.56, .012), 'glace', '#cfd8ee', 0, (-6, 0, 0)); [F.cyl((x, 0, -.3), (x, 1.1, -.03), .018, n=6, mat='bois', col='#6d4a3c') for x in (-.28, .28)]; return F
@meuble(None)
def pinceaux(): F = Forme(); F.boite((-.16, .012, 0), (.34, .024, .2), 'plastique', '#1c1826', .006); [F.cyl((-.28 + i % 4 * .078, .024, -.045 + i // 4 * .09), (-.28 + i % 4 * .078, .03, -.045 + i // 4 * .09), .03, n=10, mat='uni', col=c) for i, c in enumerate(('#f6f3fa', '#c2304a', '#120d18', '#7a9a5a', VI, OR, '#5a8ae0', '#ffd35a'))]; F.tour((.2, 0, 0), [(.05, 0), (.045, .11), (.04, .11), (.04, .01), (0, .01)], 12, 'faience', '#c98aa6'); [F.tube([(.2, .02, 0), (.2 + x, .24, z)], .006, 5, 'bois', '#c9a878') for x, z in ((-.05, .02), (.04, .03), (.01, -.05))]; return F
@meuble()
def cadre_photo():
    """Fond de photo : grande lune, tombes et chauves-souris peintes, avec sa marque au sol."""
    F = Forme(); F.boite((0, 1.3, -.05), (2.9, 2.6, .05), 'papier', '#2a2050', .01); F.cyl((.55, 1.75, -.025), (.55, 1.75, -.015), .62, n=30, mat='papier', col='#ffe3a0'); F.panneau_image((.55, 1.75, -.012), 1.04, 1.04, 'lune'); F.prisme([(-1.45, 0), (1.45, 0), (1.45, .5), (.7, .72), (-.2, .46), (-1., .78), (-1.45, .6)], .02, 'papier', '#17102a', 'z'); [F.prisme([(x - .16, .3), (x + .16, .3), (x + .16, .85), (x + .1, .98), (x - .1, .98), (x - .16, .85)], .04, 'papier', '#5a5478', 'z') for x in (-1.05, .95)]
    for x, y, e in ((-.6, 2.1, 1.), (-.95, 1.7, .7), (.1, 2.2, .8)): [F.mail([(x, y + .04 * e, 0), (x + s * .12 * e, y + .12 * e, 0), (x + s * .3 * e, y + .02 * e, 0), (x + s * .14 * e, y, 0), (x, y - .07 * e, 0)], [t for j in range(1, 4) for t in ((0, j, j + 1), (0, j + 1, j))], 'papier', '#120d18', False) for s in (1, -1)]
    [F.boite((x, .8, -.3), (.05, 1.6, .05), 'bois', '#7a5a4a', 0, (-18, 0, 0)) for x in (-1.1, 1.1)]; return F
@meuble(None)
def appareil_photo(): F = Forme(); [F.tube([(0, 1.05, 0), (math.cos(a) * .32, 0, math.sin(a) * .32)], .014, 6, 'metal_peint', SOMBRE) for a in (.5, 2.6, 4.7)]; F.boite((0, 1.16, 0), (.26, .18, .14), 'plastique', '#1c1826', .02); F.cyl((0, 1.16, .07), (0, 1.16, .17), .06, n=16, mat='plastique', col='#2a2536'); F.cyl((0, 1.16, .165), (0, 1.16, .172), .048, n=14, mat='glace', col='#8fa6e0'); F.boite((.0, 1.28, .02), (.12, .05, .06), 'uni', '#fff2d8', .01, lueur=.3); return F
@meuble(None, False)
def projo(col='#b46bff'):
    """Projecteur de plafond à gélatine colorée, tourné vers le bas."""
    F = Forme(); F.boite((0, .2, 0), (.05, .4, .05), 'metal_peint', SOMBRE, 0); [F.boite((s * .2, -.1, 0), (.02, .34, .06), 'metal_peint', SOMBRE, 0) for s in (1, -1)]; F.boite((0, .06, 0), (.42, .02, .06), 'metal_peint', SOMBRE, 0)
    with F.la((0, -.12, 0), (28, 0, 0)): F.cyl((0, .2, 0), (0, -.16, 0), .13, .17, 16, 'metal_peint', '#2a2838'); F.cyl((0, -.155, 0), (0, -.175, 0), .15, n=16, mat='uni', col=col, lueur=1.4)
    return F
@meuble(None)
def projecteur_pied():
    """Projecteur de scène sur trépied : on le tourne vers les ombres."""
    F = Forme(); [F.tube([(0, 1.1, 0), (math.cos(a) * .42, 0, math.sin(a) * .42)], .018, 6, 'metal_peint', SOMBRE) for a in (.5, 2.6, 4.7)]; F.cyl((0, .5, 0), (0, 1.45, 0), .022, n=8, mat='metal', col=METAL); F.cyl((0, 1.55, -.24), (0, 1.55, .2), .16, .19, 18, 'metal_peint', '#2a2838'); F.cyl((0, 1.55, .195), (0, 1.55, .21), .17, n=18, mat='uni', col='#fff4d8', lueur=.8); [F.boite((s * .22, 1.62, .27), (.02, .34, .2), 'metal_peint', '#1c1826', 0, (0, s * 28, 0)) for s in (1, -1)]; F.solide((0, .75, 0), (.5, 1.5, .5)); return F
def _oeil(F, x, y, z, c='#120d18', lu=0, r=(.035, .055, .02)): F.boule((x, y, z), r, 8, 'uni', c, lueur=lu)
def _pieds(F, col='#2a2536', h=.12): [F.boite((s * .1, .045, .03), (.12, .09, .2), 'cuir', col, .02) for s in (1, -1)]
@meuble(None)
def invite(n=0):
    """Invités costumés, vus de loin : un seul maillage léger chacun."""
    F = Forme(); k = 16; an = np.linspace(0, 2 * np.pi, k + 1)[:-1]
    def jupe(P_, mat, col, w=.0, f=5):
        V = [(math.cos(a) * (r + (w * r if j == 0 else 0) * math.sin(a * f)), y, math.sin(a) * (r + (w * r if j == 0 else 0) * math.sin(a * f))) for j, (r, y) in enumerate(P_) for a in an]; F.mail(V, [t for j in range(len(P_) - 1) for i in range(k) for a, b in ((j * k + i, j * k + (i + 1) % k),) for t in ((a, b + k, b), (a, a + k, b + k))], mat, col)
    _pieds(F)
    if n == 0: jupe([(.36, .07), (.33, .3), (.27, .68), (.29, .86), (.27, 1.06), (.19, 1.2), (.02, 1.27)], 'tissu', '#efe9f4', .13); [_oeil(F, x, .98, .262, r=(.045, .07, .02)) for x in (-.1, .1)]; F.boule((0, .84, .278), (.05, .035, .015), 8, 'uni', '#120d18'); [F.boule((s * .3, .66, .1), (.09, .07, .12), 8, 'tissu', '#e3dcec') for s in (1, -1)]
    elif n == 1:
        jupe([(.31, .1), (.24, .4), (.13, .76)], 'tissu', '#2b1a3a', .1); [F.tube([(s * .14, .7, 0), (s * .3, .55, .05), (s * .34, .4, .12)], .05, 7, 'tissu', '#3a2450') for s in (1, -1)]; F.boule((0, 1.02, 0), (.33, .28, .32), 14, 'uni', '#d9702a'); [F.boule((math.cos(a) * .15, 1.02, math.sin(a) * .15), (.2, .285, .2), 9, 'uni', '#e07c34') for a in np.arange(0, 6.2, 1.047)]; F.cyl((0, 1.28, 0), (.04, 1.4, .02), .035, .02, 7, 'ecorce', '#4f6a3a')
        [F.mail([(x - .06, 1.04, .345), (x + .06, 1.04, .345), (x, 1.14, .335)], [(0, 1, 2)], 'uni', '#ffd35a', False, lueur=1.) for x in (-.12, .12)]; F.mail([(-.16, .96, .34), (-.07, .9, .352), (0, .95, .355), (.07, .9, .352), (.16, .96, .34), (0, .85, .35)], [(0, 5, 1), (1, 5, 2), (2, 5, 3), (3, 5, 4)], 'uni', '#ffd35a', False, lueur=1.)
    elif n == 2:
        jupe([(.36, .08), (.25, .42), (.13, .76)], 'tissu', '#6a3a8a', .09, 7); [F.tube([(s * .13, .7, 0), (s * .28, .56, .06), (s * .3, .42, .16)], .045, 7, 'tissu', '#7a4a9a') for s in (1, -1)]; F.boule((0, .98, 0), (.25, .24, .24), 13, 'uni', '#e9d2c4'); F.boule((0, 1.0, -.05), (.29, .27, .25), 12, 'uni', '#2f2438'); [F.tube([(s * .24, .95, 0), (s * .28, .7, .03), (s * .24, .5, .02)], .05, 6, 'uni', '#2f2438') for s in (1, -1)]; [_oeil(F, x, .97, .232) for x in (-.09, .09)]; F.cyl((0, 1.13, 0), (0, 1.155, 0), .42, n=20, mat='tissu', col='#2b1a3a'); F.cyl((0, 1.15, 0), (.05, 1.42, -.04), .22, .09, 14, 'tissu', '#2b1a3a'); F.cyl((.05, 1.42, -.04), (.17, 1.56, -.08), .09, .015, 10, 'tissu', '#2b1a3a'); F.cyl((0, 1.155, 0), (0, 1.2, 0), .222, n=16, mat='tissu', col=OR)
    elif n == 3: [F.boite((s * .11, .22, 0), (.13, .34, .15), 'papier', '#8f8878', .01) for s in (1, -1)]; F.boite((0, .6, 0), (.5, .48, .34), 'papier', '#b9a88a', .02); F.boite((0, 1.04, 0), (.5, .4, .4), 'papier', '#c9b896', .02); [F.boite((x, 1.08, .203), (.1, .1, .01), 'uni', '#7df0c4', .004, lueur=.9) for x in (-.11, .11)]; F.boite((0, .94, .203), (.22, .03, .01), 'uni', '#17121f', 0); [F.boite((-.07 + i * .07, .66, .173), (.045, .045, .01), 'uni', c, 0, lueur=.7) for i, c in enumerate(('#ff5a4a', '#ffd35a', '#7df0c4'))]; [F.boite((s * .33, .6, .04), (.12, .4, .14), 'papier', '#b9a88a', .01, (-14, 0, s * 8)) for s in (1, -1)]; F.cyl((.1, 1.24, 0), (.14, 1.42, 0), .01, n=5, mat='metal', col=METAL); F.boule((.14, 1.43, 0), .03, 7, 'uni', '#ff5a4a', lueur=.8)
    elif n == 4:
        F.boule((0, .56, 0), (.2, .3, .16), 11, 'tissu', '#ddd2ba'); [F.tube([(s * .1, .4, 0), (s * .11, .08, .02)], .075, 7, 'tissu', '#d3c7ad') for s in (1, -1)]; [F.tube([(s * .17, .7, 0), (s * .26, .62, .14), (s * .2, .6, .34)], .055, 7, 'tissu', '#ddd2ba') for s in (1, -1)]; F.boule((0, 1.0, 0), (.25, .25, .24), 13, 'tissu', '#e3d9c4'); [F.tour((0, y, 0), [(r, 0), (r + .012, .02), (r, .045)], 16, 'tissu', c) for y, r, c in ((.42, .185, '#c4b698'), (.58, .2, '#cfc2a6'), (.86, .212, '#c4b698'), (1.12, .222, '#cfc2a6'))]; [_oeil(F, x, 1.02, .232, '#ffd35a', 1.) for x in (-.085, .085)]
    else:
        jupe([(.3, .3), (.22, .55), (.13, .78)], 'tissu', '#17121f', .08); [F.tube([(s * .09, .4, 0), (s * .1, .08, .02)], .06, 7, 'tissu', '#2a2536') for s in (1, -1)]; F.mail([(s * r, y, z) for y, r, z in ((.8, .16, -.06), (.2, .42, -.2)) for s in (1, -1)] + [(0, .8, -.17), (0, .2, -.34)], [(0, 4, 2), (4, 5, 2), (4, 1, 3), (4, 3, 5), (0, 2, 4), (4, 2, 5), (4, 3, 1), (4, 5, 3)], 'velours', '#a02a3a'); F.boule((0, 1.0, 0), (.24, .24, .23), 13, 'uni', '#cfd3e6'); F.boule((0, 1.05, -.05), (.265, .23, .23), 12, 'uni', '#1c1826'); [F.boule((s * .17, 1.22, 0), (.05, .1, .04), 7, 'uni', '#1c1826') for s in (1, -1)]; [_oeil(F, x, .99, .222, '#c2304a') for x in (-.085, .085)]; [F.cyl((s * .03, .9, .225), (s * .03, .865, .225), .01, .002, 5, 'uni', '#ffffff') for s in (1, -1)]
    return F
# maternelle
@meuble()
def coffre_jouets(): F = Forme(); F.boite((0, .28, 0), (1.2, .56, .62), 'bois', '#c98a4a', .02, bois=0); [F.boite((x, .28, .315), (.2, .2, .012), 'bois', c, .006) for x, c in ((-.36, '#5a8ae0'), (0, '#c2505a'), (.36, '#7a9a5a'))]; F.boite((0, .74, -.27), (1.24, .5, .05), 'bois', '#b57a40', .014, (-10, 0, 0)); [F.boule((x, .56, z), r, 9, 'tissu', c) for x, z, r, c in ((-.3, .05, .14, '#a58a92'), (.05, -.05, .12, '#c98aa6'), (.34, .06, .13, '#7a8ac2'))]; return F
@meuble()
def tente_enfant(): F = Forme(); C = ['#c98a5a', '#e6d3a8', '#c98a5a', '#e6d3a8']; S_ = [(-.8, .8), (.8, .8), (.8, -.8), (-.8, -.8)]; [F.mail([(x0, 0, z0), (x1, 0, z1), (0, 1.75, 0)] if i else [(x0, 0, z0), (x0 * .28, 0, z0), (0, 1.75, 0), (x1, 0, z1), (x1 * .28, 0, z1)], [(0, 1, 2), (0, 2, 1)] if i else [(0, 1, 2), (0, 2, 1), (4, 3, 2), (4, 2, 3)], 'tissu', C[i], False) for i, ((x0, z0), (x1, z1)) in enumerate(zip(S_, S_[1:] + S_[:1]))]; [F.tube([(x, 0, z), (0, 1.75, 0), (-x * .14, 2., -z * .14)], .018, 6, 'bois', '#b08a66') for x, z in S_]; F.boite((0, .03, -.1), (1.2, .06, 1.1), 'tissu', '#7a5a9a', .02); return F
@meuble()
def castelet(): F = Forme(); F.boite((0, .5, 0), (1.5, 1., .5), 'bois', '#8a3a5a', .02); F.boite((0, 1.86, 0), (1.5, .34, .5), 'bois', '#8a3a5a', .02); [F.boite((s * .69, 1.35, 0), (.12, .72, .5), 'bois', '#8a3a5a', .01) for s in (1, -1)]; F.boite((0, 1.35, -.2), (1.3, .7, .03), 'tissu', '#2b1a3a', 0); [F.boite((s * .5, 1.36, .2), (.26, .68, .04), 'velours', '#c2404a', .01) for s in (1, -1)]; F.mail([(.12 * math.cos(a + 1.571) * (1 if i % 2 else .42), 1.86 + .12 * math.sin(a + 1.571) * (1 if i % 2 else .42), .262) for i, a in enumerate(np.arange(10) * .6283)] + [(0, 1.86, .262)], [(10, i, (i + 1) % 10) for i in range(10)], 'uni', '#ffd35a', False); return F
@meuble()
def petite_table(col='#d9b27a'): F = Forme(); F.boite((0, .48, 0), (1.3, .04, .8), 'bois', col, .012, bois=0); pieds(F, 1.2, .7, .46, .024, 'bois', '#c2505a'); return F
@meuble()
def petite_chaise(col='#c2505a'): F = Forme(); F.boite((0, .27, 0), (.32, .03, .32), 'bois', col, .008); F.boite((0, .46, -.15), (.32, .2, .025), 'bois', col, .008); pieds(F, .27, .27, .26, .014, 'metal', METAL); return F
@meuble(None)
def cubes(graine=0): F = Forme(); q = np.random.default_rng(graine); C = ['#c2505a', '#5a8ae0', '#d9b45a', '#7a9a5a', '#8a5ac2']; [F.boite((q.uniform(-.35, .35), .07, q.uniform(-.3, .3)), (.14, .14, .14), 'bois', C[i % 5], .012, (0, q.uniform(0, 90), 0)) for i in range(6)]; F.boite((.1, .21, 0), (.14, .14, .14), 'bois', C[3], .012, (0, 20, 0)); return F
@meuble()
def lit_sieste(col='#7a9ac2'): F = Forme(); F.boite((0, .1, 0), (.7, .08, 1.3), 'bois', '#c9a27a', .012); coussin(F, (0, .19, 0), (.66, .12, 1.24), col='#efe9f4', gonfle=.4); coussin(F, (0, .25, .2), (.68, .1, .84), col=col, gonfle=.5); coussin(F, (0, .29, -.46), (.42, .1, .26), col='#f6f3fa', gonfle=.8); return F
@meuble(None, False)
def mobile_etoiles(): F = Forme(); F.cyl((0, 0, 0), (0, -.3, 0), .005, n=4, col=SOMBRE); [F.tube([(-.35 * math.cos(a), -.3, -.35 * math.sin(a)), (.35 * math.cos(a), -.3, .35 * math.sin(a))], .008, 5, 'bois', '#c9a878') for a in (0, 1.571)]; [(F.cyl((x, -.3, z), (x, -.3 - l, z), .003, n=4, col=SOMBRE), F.mail([(x + (.09 if i % 2 else .04) * math.cos(i * .6283), -.38 - l + (.09 if i % 2 else .04) * math.sin(i * .6283), z) for i in range(10)] + [(x, -.38 - l, z)], [t for i in range(10) for t in ((10, i, (i + 1) % 10), (10, (i + 1) % 10, i))], 'uni', c, False, lueur=.4)) for x, z, l, c in ((-.35, 0, .2, '#ffe3a0'), (.35, 0, .35, '#c9a7ff'), (0, .35, .28, '#ffb45a'), (0, -.35, .12, '#9ad0ff'))]; return F
@meuble(None, False)
def lettres_murales(): F = Forme(); C = ['#c2505a', '#d9b45a', '#7a9a5a', '#5a8ae0', '#8a5ac2']; [F.boite((-1.9 + i * .2, .06 * math.sin(i * .9), .01), (.15, .15, .02), 'papier', C[i % 5], .006, (0, 0, 8 * math.sin(i * 2.1))) for i in range(20)]; return F

# ── gymnase : scène ──
dans('gym'); xs, zs0, zs1 = -2., -22., -12.6; zm = (zs0 + zs1) / 2; m.fixe.boite(((xs - 4.92) / 2, .45, zm), (xs + 4.92, .9, zs1 - zs0), 'bois', '#7a5a4c', .012, solide=True, bois=2, decoupe=1.6); m.fixe.boite((xs + .015, .45, zm), (.03, .8, zs1 - zs0 - .1), 'bois', '#5f3f4a', 0, bois=2)
for s, z0 in ((1, zs1), (-1, zs0)): [m.fixe.boite((-3.5, .1125 * (3 - i), z0 + s * (.15 + .3 * i)), (1.4, .225 * (3 - i), .3), 'bois', '#8a6a58', .006, solide=True, bois=0) for i in range(3)]
for z_ in (zs0 + .25, zs1 - .25): m.fixe.boite((xs - .1, 3.2, z_), (.3, 6.4, .5), 'bois', '#5f3f4a', .012, bois=1); m.bloc((xs - .1, 2.6, z_), (.3, 3.4, .5))
m.fixe.boite((xs - .1, 5.7, zm), (.34, 1.4, zs1 - zs0), 'bois', '#4a2f5a', .012, bois=2, decoupe=2.); [P('rideau', (xs - .34, 5.1, z_), 90, l=2., h=4.2, col='#7a2436') for z_ in (zs0 + 1.4, zs1 - 1.4)]; [P('rideau', (-4.6, 5.2, z_), 90, l=2.6, h=4.3, col='#3f1a3a') for z_ in np.arange(zs0 + 1.6, zs1 - .5, 2.15)]
P('lettres', (xs + .1, 5.18, zm + .1), 90, 1.75, t='BAL', col=OR); [P('citrouille', (xs + .22, 6.42, zm + s * 2.5), 90, t=.3) for s in (1, -1)]; P('fanions', (xs + .14, 5.1, zm), 90, l=8.4)
[P('enceinte', (xs - .75, .9, z_), r, h=1.7) for z_, r in ((zs0 + 1., 80), (zs1 - 1., 100))]; P('servante', (-4.3, .9, -13.6)); [P('ballons', (xs - .5, .9, z_), graine=k, n=6, h=1.5) for k, z_ in enumerate((zs0 + 1.75, zs1 - 1.75))]; [P('citrouille', (xs - .3, .9, z_), 90 + r, t=t) for z_, r, t in ((-14.9, 10, .26), (-14.45, -20, .2), (-20.3, 0, .24))]
# piste, tables, stands
PX, PZ = 3.2, -18.6
TABLES = [(9.4, -23.6), (11.6, -21.2), (9.3, -15.2), (11.7, -17.4), (.3, -24.6), (.2, -12.7)]
for k, (x, z_) in enumerate(TABLES):
    P('bougie', (x + .1, .775, z_ - .06), k * 50); P('gobelets', (x - .05, .775, z_ + .12), k * 40, n=4, graine=k); k % 2 and P('citrouille', (x - .22, .775, z_ - .16), 30 * k, t=.13)
    for j in range(3): a = R_(k * 37 + j * 120 + 20); P('chaise', (x + math.sin(a) * 1.02, 0, z_ + math.cos(a) * 1.02), math.degrees(a) + 180, col='#7a5a4c', assise=(VI, OR, '#5a2f4a')[(k + j) % 3])
def etal(x, z_, r, l, c1, c2, *quoi):
    P('nappe_longue', (x, 0, z_), r, l=l - .3, col=c1, bord=c2); P('stand', (x, 0, z_), r, l=l, col=c2, col2=c1); a = R_(r); [P(n, (x + math.cos(a) * dx + math.sin(a) * dz, .82, z_ - math.sin(a) * dx + math.cos(a) * dz), r + rr, **o) for n, dx, dz, rr, o in quoi]
etal(14.5, -24.6, -90, 3., '#4a2a6a', OR, ('saladier', -.35, .05, 0, {}), ('gobelets', .5, .05, 20, dict(n=11, graine=3)), ('citrouille', 1.05, -.05, 20, dict(t=.17)), ('bougie', -1.05, 0, 0, {}))
etal(14.5, -20.6, -90, 3., '#7a3a2a', CR, ('gateaux', -.8, .05, 0, dict(graine=1)), ('briquettes', .05, .1, 0, {}), ('gateaux', .9, .05, 0, dict(graine=2)), ('bougie', .5, -.2, 0, {}))
etal(10.8, -26.7, 0, 2.8, '#2b1a3a', '#c2304a', ('citrouille', 1.12, 0, -10, dict(t=.18))); P('affiche', (10.8, 2.9, -27.5), 0, img='cible', l=.9, h=.9)
P('cadre_photo', (5.6, 0, -27.2), 0); [P('citrouille', (5.6 + dx, 0, -26.6), r, t=t) for dx, r, t in ((-1.2, 25, .3), (1.25, -20, .24))]
P('nappe_longue', (5.2, 0, -11.5), 180, l=2.4, col='#8a3a5a', bord=CR); P('pinceaux', (4.7, .82, -11.55), 170); P('pinceaux', (5.8, .82, -11.5), 200); [P('miroir', (x, 1.32, -11.25), 180, l=.55, h=.75) for x in (4.7, 5.8)]; [P('chaise', (x, 0, -12.45), 0, col='#7a5a4c', assise=OR) for x in (4.7, 5.8)]; P('fanions', (5.2, 2.7, -10.72), 180, l=3.2)
[P('portant', (x, 0, z_), r, graine=k) for x, z_, r, k in ((8.1, -11.15, 0, 4), (9.9, -11.2, 4, 5))]; P('miroir_pied', (7., 0, -11.3), 190); P('paravent', (3., 0, -11.3), 170, col='#a07ac2')
P('table', (14.6, 0, -16.2), 90, l=2.2, prof=1., col='#c9a27a'); [P('citrouille', (14.6 + dx, .775, -16.2 + dz), r, t=t) for dx, dz, r, t in ((-.2, -.7, -70, .19), (.15, -.25, -110, .15), (-.1, .75, -60, .17))]; P('fiche', (14.5, .776, -15.9), 40); P('pinceaux', (14.8, .776, -16.5), 90); [P('tabouret', (13.75, 0, -16.2 + dz), h=.48, col=VI) for dz in (-.6, .5)]
P('decor_carton', (14.9, 0, -12.6), -120, n=0); P('caisse', (15.3, 0, -26.9), 20, t=.7); P('carton', (14.6, 0, -27.), -15, t=.5); P('panier_basket', (15.88, 0, -18.6), -90)
# plafond et murs
for k in range(8):
    a = k * math.pi / 4 + .2; dx, dz = math.cos(a), -math.sin(a); l = min((15.7 - PX) / dx if dx > .01 else 99, (-1.6 - PX) / dx if dx < -.01 else 99, (-10.8 - PZ) / dz if dz > .01 else 99, (-27.4 - PZ) / dz if dz < -.01 else 99); P('drape', (PX, 6.72, PZ), math.degrees(a), l=round(l, 1), f=.9, col=('#6a2f8a', '#d9702a', '#3a1f52', '#a83a5a')[k % 4], la=1.)
GUI = [((-1.8, 4.9, -21.6), (15.8, 4.6, -26.4)), ((-1.8, 4.9, -13.), (15.8, 4.6, -11.4)), ((-1.8, 5., -17.6), (15.8, 4.5, -14.6)), ((-1.8, 5., -17.2), (15.8, 4.5, -22.6))]
for (x0, y0, z0), (x1, y1, z1) in GUI:
    l = math.hypot(x1 - x0, z1 - z0); P('guirlande', ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), math.degrees(-math.atan2(z1 - z0, x1 - x0)), l=round(l, 2), n=26, cols='#ffb45a,#ffd9a0,#c98aff,#ff8a5a', fleche=1.05)
    for t in (.14, .38, .62, .86): m.lampe((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - 4 * 1.05 * t * (1 - t) - .12, z0 + (z1 - z0) * t), ('#ffc27a', '#ffb070')[int(t * 9) % 2], .55, 'normal', r=.16)
[P('fanions', p, r, l=l) for p, r, l in (((7., 4.1, -10.74), 180, 8.), ((13., 4.1, -27.46), 0, 5.), ((5.4, 4.1, -27.46), 0, 6.), ((15.86, 4.1, -22.6), -90, 8.), ((15.86, 4.1, -14.4), -90, 6.6))]
[P('chauves_souris', p, r, graine=k, n=5) for k, (p, r) in enumerate((((8.6, 5.1, -20.), 20), ((-.4, 5.3, -25.2), 90), ((12.6, 5.2, -13.6), -40), ((1.2, 5.6, -13.8), 10)))]; [P('fantome_pendu', p, r, graine=k) for k, (p, r) in enumerate((((8.2, 4.4, -25.8), 10), ((12.9, 4.2, -19.), -80), ((7.4, 4.5, -12.2), 170), ((-.2, 4.3, -11.6), 120)))]
[P('decalque', p, r, l=1.7, img='toile_araignee') for p, r in (((15.86, 3.4, -11.6), (0, -90, 0)), ((-4.86, 3.5, -26.7), (0, 90, 0)), ((14.9, 5.4, -27.46), (0, 0, 0)))]
[P('ballons', p, graine=k + 3, n=n, h=h_) for k, (p, n, h_) in enumerate((((3.3, 0, -27.), 6, 1.7), ((7.9, 0, -27.1), 6, 1.6), ((15.4, 0, -22.6), 5, 1.8), ((3.7, 0, -11.), 5, 1.7), ((10.9, 0, -11.), 6, 1.6), ((15.4, 0, -14.2), 5, 1.5), ((.0, 0, -10.95), 5, 1.6)))]
[P('citrouille', p, r, t=t) for p, r, t in (((-1.2, 0, -22.6), 70, .36), ((-1.3, 0, -12.1), 110, .34), ((2.9, 0, -10.95), 180, .26), ((13.3, 0, -11.), 200, .3), ((8.6, 0, -26.8), 10, .28), ((15.4, 0, -18.4), -90, .34), ((-4.2, 0, -26.8), 40, .4))]
P('enseigne', (.4, 2.75, -27.46), 0, l=.7, h=.27, lueur=.8); P('horloge', (13.6, 3.2, -10.69), 180, e=1.5); P('haut_parleur', (15.9, 4.2, -25.4), -90); P('extincteur', (13.6, .7, -10.7), 180); [m.fixe.boite((x, HG - .22, -19.1), (.18, .4, 16.9), 'metal_peint', '#3f3a56', 0) for x in (-1., 2.8, 7.6, 12.)]
def ligne(x0, z0, x1, z1, c='#cfc4cc', e=.05): m.fixe.quad((min(x0, x1) - e / 2, .004, max(z0, z1) + e / 2), (max(x0, x1) + e / 2, .004, max(z0, z1) + e / 2), (max(x0, x1) + e / 2, .004, min(z0, z1) - e / 2), (min(x0, x1) - e / 2, .004, min(z0, z1) - e / 2), 'uni', c)
[ligne(*l) for l in ((-1.2, -25., 15.2, -25.), (-1.2, -12.6, 15.2, -12.6), (15.2, -25., 15.2, -12.6))]
# ── couloir ──
dans('couloir'); [P('bloc_casiers', (x, 0, z_), r, n=n, graine=k, col=c) for k, (x, z_, r, n, c) in enumerate(((-5.4, -10.36, 0, 5, '#7f8fb4'), (5.6, -10.36, 0, 6, '#7f8fb4'), (8.6, -10.36, 0, 4, '#6f8f86'), (15.4, -10.36, 0, 5, '#7f8fb4'), (-.4, -7.24, 180, 5, '#6f8f86'), (6.2, -7.24, 180, 4, '#7f8fb4'), (12.6, -7.24, 180, 4, '#6f8f86')))]
[P('fanions', (x, 3.2, -8.8), 90, l=3.3) for x in (-5.6, -.4, 4.6, 9.6, 14.6)]; [P('citrouille', (x, 0, z_), r, t=t) for x, z_, r, t in ((-3., -10.1, 20, .3), (3.4, -10.2, -10, .24), (10.2, -10.15, 30, .34), (17.7, -7.4, 200, .3), (-7.5, -7.5, 120, .26))]; P('fontaine', (3.6, 0, -7.24), 180); P('banc', (10., 0, -7.4), 180, l=1.6); P('extincteur', (-3.2, .7, -10.5), 0); P('poubelle', (13.9, 0, -10.1)); [P('affiche', p, r, img=i) for p, r, i in (((-.6, 1.7, -10.5), 0, 'bal'), ((14., 1.7, -10.5), 0, 'bal'), ((3.9, 1.8, -10.5), 0, 'courir'), ((10.4, 1.7, -7.1), 180, 'silence'), ((18.9, 1.7, -8.5), -90, 'dessin1'))]; P('chauves_souris', (2., 2.9, -8.8), 40, graine=8, n=4, l=2.); P('fantome_pendu', (12., 3.1, -8.9), -60, e=.7, graine=2)
[(P('neon', (x, H - .03, -8.8), 0), m.lampe((x, H - .12, -8.8), '#ffe9cf', 1.7, 'normal', 'plaque', taille=(1.2, .2))) for x in (-5., 1.6, 8.2, 14.8)]; [P('gyrophare', (x, H, -8.8)) for x in (-2., 11.4)]; P('enseigne', (18.86, 2.62, -7.95), -90, l=.5, h=.19, img='fleche', lueur=.5)
P('ballons', (13.4, 0, -10.2), 0, graine=2, n=4, h=1.5); P('ballons', (1.6 + 1.3, 0, -10.2), 0, graine=5, n=4, h=1.5)
# ── maternelle ──
dans('maternelle'); P('decalque', (25.2, .006, -10.4), (-90, 0, 0), l=4.4, img='tapis_rond'); P('tente_enfant', (28.2, 0, -12.6), -35); P('coffre_jouets', (22.6, 0, -13.6), 0); P('castelet', (20.1, 0, -12.7), 50); P('petite_table', (22.6, 0, -8.6), 12); P('petite_table', (26.6, 0, -7.4), -20, col='#a9c2a0')
for k, (x, z_, r) in enumerate(((22.2, -9.3, 20), (23.1, -9.25, 0), (22.1, -7.9, 190), (26.1, -8.2, -10), (27.2, -8., -30), (27.1, -6.7, 160))): P('petite_chaise', (x, 0, z_), r, col=('#c2505a', '#5a8ae0', '#d9b45a')[k % 3])
[P('lit_sieste', (x, 0, -4.85), 180, col=c) for x, c in ((21., '#7a9ac2'), (22.1, '#c98aa6'), (23.2, '#a8c27a'))]; P('etagere', (25.6, 0, -4.2), 180, l=1.8, h=1.1, n=3, col='#c98a4a', livres=.6, graine=4); [P('peluche', (x, 1.12, -4.25), r, col=c, graine=k) for k, (x, r, c) in enumerate(((25.1, 170, '#a58a92'), (25.6, 190, '#7a8ac2'), (26.1, 175, '#c98a5a')))]
[P('cubes', p, r, graine=k) for k, (p, r) in enumerate((((24.2, 0, -11.6), 0), ((26.2, 0, -9.7), 50)))]; P('mobile_etoiles', (25.2, HM, -10.4), 20); P('mobile_etoiles', (22.1, HM, -5.4), 60, e=.8); P('lettres_murales', (24.6, 2.8, -13.9), 0)
[P('affiche', p, r, img=f'dessin{k % 6}', l=.42, h=.54) for k, (p, r) in enumerate((((21.4, 1.6, -13.9), 0), ((22.1, 1.75, -13.9), 0), ((22.8, 1.55, -13.9), 0), ((27., 1.6, -13.9), 0), ((29.5, 1.7, -8.6), -90), ((29.5, 1.5, -9.3), -90), ((21., 1.6, -4.1), 180), ((22.2, 1.75, -4.1), 180), ((19.1, 1.7, -11.2), 90), ((19.1, 1.55, -5.4), 90)))]; P('fanions', (24.3, 2.9, -13.9), 0, l=6.); P('fanions', (24.3, 2.9, -4.1), 180, l=8.); P('citrouille', (22.6, .5, -8.6), 200, t=.17); P('citrouille', (28.9, 0, -4.6), -140, t=.28); P('gyrophare', (23.6, HM, -8.6)); P('radiateur', (24.6, 0, -13.85), 0, l=1.6)
[(P('plafonnier', (x, HM, z_)), m.lampe((x, HM - .14, z_), '#ffe2b4', 1.25, 'normal', r=.14)) for x, z_ in ((22., -6.4), (22., -11.4), (27., -6.4), (27., -11.4))]
# ── lumières ──
SPOT = lambda p, v, c, f, co, couche='normal', **k: m.lampe(p, c, f, couche, 'spot', r=.09, dir=tuple(np.subtract(v, p)), cone=co, **k)
[(P('projo', (x, HG - .42, z_), math.degrees(math.atan2(PX - x, PZ - z_)), col=c), SPOT((x, HG - .8, z_), (PX + dx, 0, PZ + dz), c, 5.2, 52)) for x, z_, dx, dz, c in ((-1., -23.6, -1.4, -1.6, '#b46bff'), (7.6, -23.6, 1.6, -1.4, '#ff8a3a'), (-1., -13.4, -1.4, 1.6, '#ff5a9a'), (7.6, -13.4, 1.6, 1.4, '#5aa8ff'))]
SPOT((1.2, 6.2, zm + 1.6), (-3.6, 1.2, zm), '#ff9ad0', 11., 58); SPOT((-2.6, 5.2, zm - 3.), (-4.4, 1.5, zm), '#8a5aff', 6., 70); [m.lampe(p, c, f, 'normal', r=.14, halo=.25) for p, c, f in (((14.3, 2.15, -24.6), '#ffb45a', 1.1), ((14.3, 2.15, -20.6), '#ffc88a', 1.1), ((10.8, 2.15, -26.5), '#ff8a6a', 1.), ((5.2, 1.9, -11.7), '#ffe0c0', .8), ((14.4, 2., -16.2), '#ffcf9a', .8), ((9., 2.4, -11.8), '#d0a0ff', .7))]; SPOT((5.6, 4.4, -23.6), (5.6, 1., -27.2), '#fff0d8', 2.6, 44)
m.lampe((0, 0, 0), '#a4b8ff', 1.7, 'nuit', 'soleil', r=.012, dir=(-.35, -.62, -.78)); m.lampe((0, 0, 0), '#8ea6f0', 1.3, 'nuit', 'soleil', r=.02, dir=(.42, -.55, .62))
[m.lampe(p, '#3dff9a', .1, 'nuit', r=.08) for p in ((.4, 2.6, -27.2), (18.7, 2.5, -8.))]; [m.lampe((x, y, z_), '#ff9a4a', f, 'nuit', r=.08, halo=.15) for x, y, z_, f in ((-1., .45, -22.4, .3), (-1.1, .45, -12.3, .3), (15.2, .45, -18.4, .3), (8.6, .4, -26.5, .25), (13.3, .4, -11.3, .25), (-4., .5, -26.5, .3), (-3., .4, -9.8, .22), (10.2, .42, -9.85, .22), (17.6, .4, -7.7, .22), (28.6, .4, -4.9, .3), (22.6, .8, -8.5, .22))]; [m.lampe((x, 1., z_), '#ffb060', .16, 'nuit', r=.05) for x, z_ in TABLES]; m.lampe((20.9, 2.1, -4.4), '#ffcf9a', .28, 'nuit', r=.1, halo=.3); P('veilleuse', (20.4, 2., -4.09), 180)
SPOT((1.4, 6.3, -17.3), (-3.3, .9, -17.3), '#f0e6ff', 34., 32, 'scene'); SPOT((-4.4, 5.4, -20.6), (-2.6, 1., -16.6), '#b02a6a', 12., 66, 'scene'); SPOT((-4.4, 5.4, -14.), (-2.6, 1., -18.), '#6a2ac0', 12., 66, 'scene')
for p, f in (((3., HG, -21.6), 2.2), ((11.6, HG, -15.6), 2.2)): P('gyrophare', p, e=1.5); m.lampe((p[0], p[1] - .3, p[2]), '#ff2a20', f, 'alarme', r=.1, halo=.5)
for x, z_, h_, f in ((-2., -8.8, H, .7), (11.4, -8.8, H, .7), (23.6, -8.6, HM, .6)): m.lampe((x, h_ - .2, z_), '#ff2a20', f, 'alarme', r=.07, halo=.5)
# ── objets mobiles ──
P.cle('porte_double', _nom='porte_battante', l=.95); P.cle('porte_double', _nom='porte_haute', l=.95, h=2.4); P.cle('porte_double', _nom='porte_sombre', l=1.1, h=2.4, col='#55536a'); P.cle('porte', _nom='porte_mat', l=L1, vitre=1, col='#7fa3a0'); P.cle('nappe_ronde', _nom='table_nappe'); P.cle('nappe_ronde', _nom='table_nappe2', col='#8a3a2a', bord=CR); P.cle('chaise', _nom='chaise_mobile', col='#7a5a4c', assise=VI); P.cle('table', _nom='table_mobile', l=1.8, prof=.8); P.cle('armoire', _nom='placard', l=1.7, col='#c98a4a'); P.cle('armoire', _nom='armoire_cachette', l=1.1, col='#77605f'); P.cle('porte_metal', _nom='porte_secours', l=.95, col='#5d6f92')
[P.cle(n, _nom=n) for n in ('piste', 'boule_facettes', 'platines', 'boite_conserve', 'balle', 'projecteur_pied', 'appareil_photo', 'peluche', 'cadre_photo')]; [P.cle('boite_conserve', _nom=f'conserve{i}', col=c) for i, c in enumerate(('#c2505a', '#5a8ae0', '#d9b45a', '#8a5ac2'))]; [P.cle('invite', _nom=f'invite{i}', n=i) for i in range(6)]; P.cle('nappe_longue', _nom='comptoir_dj', l=1.8, p=.7, col='#2b1a3a')
# ── repères ──
R = m.repere
for n, p, r in (('depart', (8.4, 0, -13.2), 200), ('menu', (8.4, 0, -13.2), 215), ('gym', (7.6, 0, -18.8), -90), ('piste', (PX, 0, PZ), -90), ('scene', (-3.2, .9, -17.3), 90), ('punch', (13.1, 0, -24.6), 90), ('gouter', (13.1, 0, -20.6), 90), ('chamboule', (10.8, 0, -21.6), 180), ('photo', (5.6, 0, -26.), 0), ('appareil', (5.6, 0, -23.), 180), ('maquillage', (5.2, 0, -13.), 0), ('costumes', (9., 0, -12.4), 0), ('manuel', (13., 0, -16.2), 90), ('secours', (.4, 0, -26.4), 180), ('couloir', (5.4, 0, -8.8), 90), ('bout', (-6.6, 0, -8.8), -90), ('couloir_est', (17., 0, -8.8), 90), ('vitre', (18.1, 0, -9.6), 90), ('maternelle', (21., 0, -8.), 90), ('tapis', (25.2, 0, -10.4), 0), ('placard', (28.98, 0, -10.), -90), ('tente', (28.2, 0, -12.6), -35), ('coffre', (22.6, 0, -13.6), 0), ('castelet', (20.1, 0, -12.7), 50)): R(n, p, r)
for k, (x, z_) in enumerate(TABLES): R(f'table{k}', (x, 0, z_), 0, hors=1)
for n, (axe, c, p, l) in PORTES.items():
    if axe == 'x': R(f'p_{n}', (p - l / 2, 0, c), 0, hors=1, l=l, axe=axe); l > 1.6 and R(f'p_{n}_b', (p + l / 2, 0, c), 180, hors=1, l=l, axe=axe)
    else: R(f'p_{n}', (c, 0, p - l / 2), -90, hors=1, l=l, axe=axe); l > 1.6 and R(f'p_{n}_b', (c, 0, p + l / 2), 90, hors=1, l=l, axe=axe)
if __name__ == '__main__': m.cuire(apercu='apercu' in sys.argv)
