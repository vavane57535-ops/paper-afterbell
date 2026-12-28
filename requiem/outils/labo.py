"""Le laboratoire sous la forêt, août 2025 : salle de contrôle, cuves, machines, grand puits à trois niveaux de passerelles, bunker et relique, tunnels, vallon enneigé."""
import sys; from mobilier import *
m = Monde('labo', 7.5, couches=('secteur', 'alarme', 'ambre', 'dehors'), ciel={'dehors': (('#26407c', .15), ('#5a6cae', .12), ('#0a0c18', .0))}, volume=(1.35, 1.2), nav=.3); P = Mobilier(m); g = np.random.default_rng(41)
Y0, Y1, Y2, Y3, HP = -8., -4., 0., 4., 10.
for n, a, b, e in (('puits', (-9, -9, -9), (9, HP, 9), 0), ('cuves', (-25, 0, -9), (-9, 4.4, 9), 0), ('machines', (9, 0, -9), (25, 8., 9), 0), ('controle', (-9, 0, 9), (9, 4., 19), 0), ('crypte', (-19, Y0, -2), (-9, Y0 + 3.7, 8), 0), ('abri', (9, Y0, -6), (18, Y0 + 3.2, 3), 0), ('t1', (-1.8, 4, -16), (1.8, 7, -9), 0), ('f1', (-7, 4, -21), (7, 7.4, -16), 0), ('c1g', (-7, 4, -30), (-3.4, 7, -21), 0), ('c1d', (3.4, 4, -30), (7, 7, -21), 0), ('f2', (-7, 4, -35), (7, 7.4, -30), 0), ('c2g', (-7, 4, -44), (-3.4, 7, -35), 0), ('c2d', (3.4, 4, -44), (7, 7, -35), 0), ('f3', (-7, 4, -49), (7, 7.4, -44), 0), ('t4', (-1.8, 4, -57), (1.8, 8.6, -49), 0), ('vallon1', (-24, 2, -88), (24, 16, -57), 1), ('vallon2', (-24, 0, -124), (24, 16, -88), 1)): m.zone(n, a, b, ext=bool(e))
Z = {z['nom']: i for i, z in enumerate(m.zones)}
def dans(n): m.z = Z[n]; return m.zones[m.z]
BT, BT2, MT, FA, VX = ('beton', '#7f8894'), ('beton', '#6a7280'), ('metal_peint', '#5f7280'), ('faience', '#a9bcc2'), ('pierre', '#77707a')
def mu(a, b, h, y=0., ouv=(), **k):  # ouv : (centre sur l'axe, largeur, bas, haut) relatifs à y
    i = 0 if abs(b[0] - a[0]) > .01 else 1; s = 1 if b[i] > a[i] else -1; m.mur(a, b, h, y=y, trous=[((c - a[i]) * s - l / 2, (c - a[i]) * s + l / 2, y0, y1) for c, l, y0, y1 in ouv], plinthe=k.pop('plinthe', '#39404c'), **k)
def neons(pts, y, r=0, f=1.5, col='#d8f0ff', couche='secteur', mort=(), l=1.24):
    for i, (x, z) in enumerate(pts):
        P('neon', (x, y - .03, z), r, l=l, **({'teinte': '#6a6478'} if i in mort else {}))
        if i not in mort: a = R_(r); [m.lampe((x + math.cos(a) * d, y - .42, z - math.sin(a) * d), col, f * .5, couche, r=.12, halo=.45 if d < 0 else None) for d in (-.3, .3)]
JB = '#c9a13a'
def dalle(x0, z0, x1, z1, y, col='#6d7a88', ep=.14): m.sol(x0, z0, x1, z1, y, 'metal', col); m.plafond(x0, z0, x1, z1, y - ep, 'metal', nuance(col, .7)); [m.fixe.boite(((x0 + x1) / 2, y - ep / 2, z), (x1 - x0 + .04, ep + .02, .06), 'metal_peint', JB, .008) for z in (z0, z1)]; [m.fixe.boite((x, y - ep / 2, (z0 + z1) / 2), (.06, ep + .02, z1 - z0), 'metal_peint', JB, .008) for x in (x0, x1)]
def rampe(a, b, y, y2=None, bloc=True):  # garde-corps de a à b (x, z)
    y2 = y if y2 is None else y2; a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, round(L / 1.3)); p = lambda t, h: (a[0] + (b[0] - a[0]) * t, y + (y2 - y) * t + h, a[1] + (b[1] - a[1]) * t)
    [m.fixe.cyl(p(i / n, 0), p(i / n, 1.02), .022, n=5, mat='metal_peint', col=JB) for i in range(n + 1)]; [m.fixe.cyl(p(0, h), p(1, h), r, n=5, mat='metal_peint', col=JB) for h, r in ((1.02, .028), (.55, .016))]
    if bloc: d = b - a; an = -math.degrees(math.atan2(d[1], d[0])); pe = math.degrees(math.atan2(y2 - y, L)); m.bloc(((a[0] + b[0]) / 2, (y + y2) / 2 + .55, (a[1] + b[1]) / 2), (L / max(math.cos(R_(pe)), .1), 1.1, .06), (0, an, pe))
def escalier(axe, w0, w1, u0, u1, y0, y1, garde=(1, 1)):  # monte de u0 à u1 le long de l'axe
    n = max(2, round(abs(y1 - y0) / .22)); c = (w0 + w1) / 2; W = w1 - w0; du = (u1 - u0) / n; L = math.hypot(u1 - u0, y1 - y0); pe = math.degrees(math.atan2(y1 - y0, abs(u1 - u0))); um, ym = (u0 + u1) / 2, (y0 + y1) / 2
    for i in range(n): u, y = u0 + du * (i + .5), y0 + (y1 - y0) * (i + 1) / n - .03; m.fixe.boite((c, y, u) if axe == 'z' else (u, y, c), (W, .05, abs(du) * 1.05) if axe == 'z' else (abs(du) * 1.05, .05, W), 'metal', '#74818f', .006)
    s = 1 if u1 > u0 else -1; r = (-pe * s, 0, 0) if axe == 'z' else (0, 0, pe * s)
    for w in (w0, w1): m.fixe.boite((w, ym - .1, um) if axe == 'z' else (um, ym - .1, w), (.05, .24, L) if axe == 'z' else (L, .24, .05), 'metal_peint', JB, .006, r)
    k = .06 / math.cos(R_(pe)); m.bloc((c, ym - k, um) if axe == 'z' else (um, ym - k, c), (W, .1, L) if axe == 'z' else (L, .1, W), r)
    for w, q in zip((w0, w1), garde): q and rampe((w, u0) if axe == 'z' else (u0, w), (w, u1) if axe == 'z' else (u1, w), y0, y1)
# ── le grand puits ──
dans('puits'); AP = ((13.2, '#0', 0),)
mu((-9, 9), (-9, -9), HP - Y0, Y0, ouv=[(0, 2.4, 8, 10.7), (4., 2.2, 0, 2.5)], A=FA, B=BT); mu((9, -9), (9, 9), HP - Y0, Y0, ouv=[(0, 2.4, 8, 10.7), (7.1, 1.8, 12, 14.3), (-1.5, 2., 0, 2.4)], A=BT2, B=BT)
mu((-9, 9), (9, 9), HP - Y0, Y0, ouv=[(0, 2.4, 8, 10.7), (-4.8, 4.8, 8.9, 11.), (4.8, 4.8, 8.9, 11.)], A=BT, B=FA); mu((9, -9), (-9, -9), HP - Y0, Y0, ouv=[(0, 2.4, 12, 14.6)], A=BT, B=BT2)
m.sol(-9, -9, 9, 9, Y0, 'beton', '#5f6672', [(-2.6, -2.6, 2.6, 2.6)]); m.plafond(-9, -9, 9, 9, HP, 'beton', '#4a5260'); [m.pan(o, u, (0, 8, 0), 'beton', '#3a3f4a') for o, u in (((-2.6, -16, -2.6), (5.2, 0, 0)), ((2.6, -16, 2.6), (-5.2, 0, 0)), ((2.6, -16, -2.6), (0, 0, 5.2)), ((-2.6, -16, 2.6), (0, 0, -5.2)))]; m.sol(-2.6, -2.6, 2.6, 2.6, -16, 'encre', '#0b0812')
[rampe(a, b, Y0) for a, b in (((-2.7, -2.7), (2.7, -2.7)), ((2.7, -2.7), (2.7, 2.7)), ((2.7, 2.7), (-2.7, 2.7)), ((-2.7, 2.7), (-2.7, -2.7)))]
W = 2.
# niveau −4 : ouest, sud, est, nord-est ; l'angle nord-ouest s'est effondré
dalle(-9, -5.2, -7, 9, Y1); dalle(-7, 7, 7, 9, Y1); dalle(7, -9, 9, 9, Y1); dalle(3., -9, 7, -7, Y1); dalle(-7, -5.2, -5.4, -3.5, Y1); dalle(4., -7, 5.6, -5.4, Y1)
rampe((-7, -3.5), (-7, 7), Y1); rampe((-7, 7), (7, 7), Y1); rampe((7, 7), (7, -7), Y1); rampe((7, -7), (5.6, -7), Y1); rampe((5.6, -7), (5.6, -5.4), Y1); rampe((5.6, -5.4), (4., -5.4), Y1); rampe((3., -9), (3., -7), Y1, bloc=False); rampe((-9, -5.2), (-5.4, -5.2), Y1); rampe((-5.4, -5.2), (-5.4, -3.5), Y1); rampe((4., -7), (3., -7), Y1)
escalier('z', -7, -5.4, 5., -3.5, Y0, Y1); escalier('x', -7, -5.4, 4., -4.5, Y1, Y2)
# niveau 0 : anneau complet
[dalle(*q, Y2) for q in ((-9, -9, -7, 9), (7, -9, 9, 9), (-7, -9, 7, -7), (-7, 7, 7, 9), (-6.3, -7, -4.5, -5.4), (5.4, -5.6, 7, -4.))]
rampe((-7, -5.4), (-7, 7), Y2); rampe((-7, 7), (7, 7), Y2); rampe((7, 7), (7, -4.), Y2); rampe((7, -5.6), (7, -7), Y2); rampe((7, -7), (-4.5, -7), Y2); rampe((-6.3, -5.4), (-4.5, -5.4), Y2); rampe((-7, -5.4), (-6.3, -5.4), Y2); rampe((5.4, -5.6), (7, -5.6), Y2); rampe((5.4, -5.6), (5.4, -4.), Y2)
escalier('z', 5.4, 7., -4., 4.6, Y2, Y3)
# niveau 4 : passerelle est brisée, pont nord-sud
[dalle(*q, Y3) for q in ((-9, -9, -7, 9), (7, -9, 9, -3.2), (7, -.5, 9, 9), (-7, -9, 7, -7), (-7, 7, 7, 9), (5.4, 4.6, 7, 6.2), (-1., -7, 1., 7))]
rampe((-7, -7), (-7, 7), Y3); rampe((-7, 7), (-1., 7), Y3); rampe((1., 7), (7, 7), Y3); rampe((7, 7), (7, 6.2), Y3); rampe((5.4, 6.2), (7, 6.2), Y3); rampe((5.4, 6.2), (5.4, 4.6), Y3); rampe((7, 4.6), (7, -.5), Y3); rampe((7, -3.2), (7, -7), Y3); rampe((7, -7), (1., -7), Y3); rampe((-1., -7), (-7, -7), Y3); rampe((-1., -7), (-1., 7), Y3); rampe((1., -7), (1., 7), Y3)
[m.fixe.cyl((x, y, 0), (x, y2, z), .05, n=6, mat='metal_peint', col=JB) for x in (-1, 1) for y, y2, z in ()]; [m.fixe.cyl((x, Y3 - .1, z), (x, HP, z), .02, n=5, mat='metal', col='#4a4f5a') for x in (-1., 1.) for z in (-3.5, 3.5)]
for y in (Y1, Y2, Y3):  # consoles sous les passerelles
    for x, z, r in [(-9, t, 0) for t in (-7, -2.2, 2.2, 7.5)] + [(9, t, 180) for t in (-7, -4., 3., 7.6)] + [(t, -9, -90) for t in (-6, -2., 4., 6)] + [(t, 9, 90) for t in (-6, -2, 2., 6)]:
        if y == Y1 and (z == -9 and x < 3 or x == -9 and z < -5): continue
        a = R_(r); d = np.array([math.cos(a), 0, -math.sin(a)]); m.fixe.tube([np.array([x, y - .16, z]) + d * 1.9, np.array([x, y - 1.3, z]) + d * .06], .045, 6, 'metal_peint', '#4a5866')
for x, z, r, c in ((-3.8, -3.9, .55, '#4f6a72'), (-3.8, 3.6, .42, '#6a5a4a'), (3.4, 3.9, .5, '#4f6a72')): m.fixe.cyl((x, -8, z), (x, HP, z), r, n=18, mat='metal_peint', col=c); [m.fixe.cyl((x, y, z), (x, y + .14, z), r + .07, n=18, mat='metal', col='#7a8492') for y in np.arange(-6.5, HP, 2.6)]; m.bloc((x, 1, z), (r * 1.7, 18, r * 1.7))
[m.fixe.tube([(-8.8, y, z), (-8.8, y, z2), (-8.8, y + 2.6, z2), (-8.8, y + 2.6, z)], .07, 8, 'metal_peint', c) for y, z, z2, c in ((-7.2, -8.2, -5.8, '#8a4a44'), (-2.6, -8.4, -6.4, '#4f6a72'), (1.6, 3., 6.4, '#8a4a44'))]
P('enseigne', (0, 7.05, -8.86), 0, l=.9, h=.34, lueur=.9); P('decalque', (8.88, 2.2, -5.6), -90, l=2.4, h=2.4, img='danger'); P('decalque', (-8.88, -2.2, 5.4), 90, l=2., h=2., img='fissure'); P('decalque', (4.5, -2., -8.88), 0, l=2.4, h=3., img='coulure'); P('decalque', (-4.6, 6.4, 8.88), 180, l=2.6, h=3.2, img='coulure'); P('decalque', (-4., 2.3, -8.88), 0, l=2.2, h=2.2, img='fissure'); [P('affiche', (x, 1.75, z), r, img=im, l=.7, h=.52) for x, z, r, im in ((-8.88, -4.4, 90, 'interdit'), (8.88, 3.2, -90, 'labo'))]
# ── salle de contrôle ──
@meuble()
def pupitre(l=2.4, graine=0):
    F = Forme(); q = np.random.default_rng(graine); F.boite((0, .42, -.05), (l, .84, .6), 'metal_peint', '#59636f', .014); F.boite((0, .92, .02), (l + .04, .06, .82), 'metal_peint', '#737f8c', .01, (16, 0, 0)); F.boite((0, 1.2, -.3), (l, .55, .12), 'metal_peint', '#4a535f', .012)
    for i in range(int(l / .13)):
        for j in range(2): c = ('#ff6a5a', '#ffd06a', '#7bf0a8', '#7bc4ff', '#3a3f4c')[q.integers(5)]; F.cyl((-l / 2 + .1 + i * .13, .95 - j * .075, .06 + j * .2), (-l / 2 + .1 + i * .13, .985 - j * .075, .07 + j * .2), .022, n=8, mat='plastique', col=c, lueur=.7 if c != '#3a3f4c' else 0)
    [F.boite((-l / 2 + .32 + i * .6, 1.22, -.235), (.48, .36, .01), 'uni', '#10242a', .004, lueur=0) for i in range(int(l / .6))]; [F.boite((-l / 2 + .32 + i * .6 - .18 + k * .06, 1.12 + h * .5, -.228), (.036, h, .006), 'uni', '#5af0c8', .001, lueur=.8) for i in range(int(l / .6)) for k in range(7) for h in (q.uniform(.03, .22),)]; return F
@meuble(None)
def jauge(col='#c2303e'):
    """Grand cadran mural 0 à 6 ; l'aiguille est un objet mobile."""
    F = Forme(); F.cyl((0, 0, 0), (0, 0, .09), .5, n=30, mat='metal_peint', col=col); F.cyl((0, 0, .09), (0, 0, .1), .43, n=30, mat='uni', col='#ece6d6', lueur=.12); F.cyl((0, 0, .09), (0, 0, .13), .045, n=12, mat='metal', col=SOMBRE)
    for i in range(7):
        a = R_(210 - i * 40); F.boite((math.cos(a) * .36, math.sin(a) * .36, .104), (.1, .03, .008), 'uni', '#17131f', .001, (0, 0, 210 - i * 40))
        [F.boule((math.cos(a) * .245 + (k % 3 - (min(3, i - k // 3 * 3) - 1) / 2) * .04, math.sin(a) * .245 - (k // 3) * .04 + (.02 if i > 3 else 0), .104), (.014, .014, .006), 8, 'uni', col) for k in range(i)]
    F.tube([(0, -.5, .04), (0, -.8, .04), (0, -1.6, .02)], .05, 8, 'metal_peint', col); return F
@meuble(None)
def aiguille(): F = Forme(); F.prisme([(-.03, -.08), (.03, -.08), (.008, .34), (-.008, .34)], .015, 'uni', '#17131f', 'z'); return F
@meuble(None)
def repere_jauge(): F = Forme(); F.prisme([(-.06, .5), (.06, .5), (0, .39)], .03, 'uni', '#3dff9a', 'z', lueur=1.); return F
dans('controle'); m.sol(-9, 9.08, 9, 19, 0, 'lino', '#66727c'); m.plafond(-9, 9.08, 9, 19, 4., 'dalle', '#848e98'); mu((-9, 19), (-9, 9), 4., A=BT, bas=(1.2, 'metal_peint', '#4f6470')); mu((9, 9), (9, 19), 4., A=BT, bas=(1.2, 'metal_peint', '#4f6470')); mu((9, 19), (-9, 19), 4., ouv=[(0, 2.4, 0, 2.5)], A=BT, bas=(1.2, 'metal_peint', '#4f6470'))
[P('fenetre', (x, 1.95, 9), 180, l=4.8, h=2.1, nx=3, ny=1, col='#4a5866') for x in (-4.8, 4.8)]; [m.bloc((x, 1.95, 9), (4.8, 2.1, .1)) for x in (-4.8, 4.8)]; [P('pupitre', (x, 0, 9.75), 0, l=2.4, graine=i) for i, x in enumerate((-6., -3.4, 3.4, 6.))]; [P('chaise', (x, 0, 11.2), r) for x, r in ((-5.6, 170), (3.8, 200))]; [P('armoire_serveur', (-8.5, 0, z), 90) for z in (12., 12.8, 13.6, 15.4, 16.2)]; P('table', (0, 0, 14.4), 0, l=2.2, prof=1.1, col='#7a8490'); P('ordinateur', (-.6, .78, 14.3), 170); P('lampe_table', (.8, .78, 14.5)); [P('casier', (8.72, 0, 15. + i * .42), -90, col='#6a7884', num=i % 4 if i < 3 else 0) for i in range(8)]; P('extincteur', (-8.9, .7, 10.4), 90); P('affiche', (8.88, 1.9, 13.2), -90, img='plan', l=1.2, h=.87); P('affiche', (-4., 1.9, 18.88), 180, img='labo', l=1.2, h=.5); P('cadre', (4.4, 1.9, 18.88), 180, img='photo', l=.9, h=.68); P('tele', (5.8, 2.2, 18.6), 180, img='cameras', l=1.4, lueur=.8); P('decalque', (-2., .008, 16.6), (-90, 0, 0), l=2., img='encre1'); P('caisse', (-5.4, 0, 18.3), 10); P('caisse', (-6.2, 0, 18.2), -8, t=.9); P('baril', (3., 0, 18.3)); P('banc', (6.4, 0, 18.4), 180)
for i, (x, c) in enumerate(((-6.6, '#c2303e'), (-5.2, '#3f6ac2'), (-3.8, '#3f9a5a'))): P('jauge', (x + 1.6, 2.6, 18.84), 180, col=c)
# ── salle des cuves ──
@meuble()
def cuve_noire(graine=0): F = F_['cuve'][0]('#7bf0c8', 2.6, 1); F.boule((0, 1.1, 0), (.2, .42, .18), 10, 'encre', '#0b0812', bruit=.35, graine=graine); [F.tube([(0, .9, 0), (.2 * math.cos(a), .7, .2 * math.sin(a)), (.12 * math.cos(a + 1), .42, .12 * math.sin(a + 1))], [.04, .025, .008], 6, 'encre', '#0b0812') for a in (0.4, 2.2, 4.1)]; return F
@meuble('propre')
def vanne_mur(col='#c2303e'): F = Forme(); F.tube([(0, 0, .25), (0, .75, .25), (0, 1.12, .25), (0, 2.6, .25)], .1, 10, 'metal_peint', col); [F.cyl((0, y, .25), (0, y + .08, .25), .15, n=14, mat='metal', col='#8a93a0') for y in (.1, .85, 1.4, 2.4)]; F.boite((0, 1.15, .25), (.26, .32, .26), 'metal_peint', nuance(col, .8), .03); F.cyl((0, 1.15, .36), (0, 1.15, .5), .035, n=8, mat='metal', col=METAL); F.solide((0, 1.2, .2), (.36, 2.4, .5)); return F
@meuble(None)
def roue_vanne(col='#e0b83a'): F = Forme(); F.tube([(math.cos(a) * .24, math.sin(a) * .24, 0) for a in np.linspace(0, 6.283, 21)], .024, 7, 'metal_peint', col, bouts=False); [F.cyl((0, 0, 0), (math.cos(a) * .24, math.sin(a) * .24, 0), .016, n=6, mat='metal_peint', col=col) for a in (0.3, 2.4, 4.5)]; F.cyl((0, 0, -.03), (0, 0, .04), .05, n=12, mat='metal', col=METAL); return F
dans('cuves'); m.sol(-25, -9, -9, 9, 0, 'carrelage', '#76868e'); m.plafond(-25, -9, -9, 9, 4.4, 'metal_peint', '#46525e'); mu((-25, 9), (-25, -9), 4.4, A=FA); mu((-9, 9), (-25, 9), 4.4, A=BT, B=FA); mu((-25, -9), (-9, -9), 4.4, A=BT, B=FA)
[P('cuve_noire', (x, 0, z), i * 70, graine=i % 2) if i in (1, 4, 6) else P('cuve', (x, 0, z), 0, col='#7bf0c8', h=2.6, plein=int(i != 3)) for i, (x, z) in enumerate(((-23.6, -6.4), (-23.6, -3.), (-23.6, .4), (-23.6, 3.8), (-19., -4.6), (-16.4, -4.6), (-13.8, -4.6), (-19., 3.6)))]; [m.lampe((x, 1.3, z), '#4af0c0', .55, 'secteur', r=.3, halo=.0) for x, z in ((-22.8, -4.6), (-22.8, 2.), (-17.6, -3.7), (-13.8, -3.7), (-18.2, 3.6))]
[P('paillasse', (x, 0, z), r, l=2.2) for x, z, r in ((-15.2, 3.4, 0), (-12.6, 3.4, 0), (-17., 8.5, 180), (-14.4, 8.5, 180))]; [P('armoire', (x, 0, -8.6), 0, col='#8296a0') for x in (-22., -20.7)]; P('ordinateur', (-14.4, .91, 8.5), 180); P('etagere', (-11.4, 0, 8.7), 180, l=1.6, h=2.2, graine=3); P('chaise', (-14.4, 0, 7.4), 10); [P('tabouret', (x, 0, 4.3), h=.6, col='#4a5a6a') for x in (-15.6, -12.2)]; [m.fixe.tube([(x, 2.9, z), (x, 3.7, z), (x, 3.7, z2), (-9.4, 3.7, z2)], .06, 8, 'metal_peint', c) for x, z, z2, c in ((-23.6, -6.4, -7.4, '#4f6a72'), (-23.6, .4, -7.1, '#8a4a44'), (-19., -4.6, -6.6, '#4f6a72'), (-13.8, -4.6, -6.2, '#6a5a4a'))]; P('decalque', (-18., .008, 0), (-90, 0, 0), l=3., img='encre0'); P('decalque', (-24.88, 2.4, -1.4), 90, l=1.6, img='main'); P('affiche', (-24.88, 2., 6.6), 90, img='danger', l=.8, h=.7); P('decalque', (-11.8, .008, -3.), (-90, 0, 60), l=2., img='encre2'); P('vanne_mur', (-9.1, 0, -5.4), -90, col='#c2303e'); [P('caisse', (x, 0, z), r, t=t) for x, z, r, t in ((-10., 8.2, 10, .8), (-24.2, 8.2, 0, .9), (-24.1, -8.2, 20, .7))]; [P('baril', (x, 0, z), 0, col='#3f6a5a') for x, z in ((-12.4, -8.4), (-11.7, -8.3))]; P('decalque', (-14.2, .008, 1.2), (-90, 0, 140), l=2.6, img='encre1'); P('table', (-20.6, 0, .4), 90, l=2., prof=.8, col='#7a8490'); P('ordinateur', (-20.6, .78, .9), 100); P('chaise', (-19.6, 0, .4), -80); P('tele', (-17., 2.6, -8.86), 0, img='ecran', l=1.6, lueur=.8); [P('decalque', (x, 2.2, -8.88), 0, l=1.8, h=2.4, img='coulure') for x in (-13.2, -10.6)]
# ── machines ──
@meuble('propre')
def turbine():
    F = Forme(); F.boite((0, .3, 0), (6.2, .6, 3.), 'beton', '#6a7280', .03); F.cyl((-2.4, 1.9, 0), (2.4, 1.9, 0), 1.35, n=26, mat='metal_peint', col='#4f7280', biseau=.12); [F.cyl((x, 1.9, 0), (x + .16, 1.9, 0), 1.46, n=26, mat='metal', col='#8a93a0') for x in (-2.2, -.9, .7, 2.)]; F.cyl((2.4, 1.9, 0), (3.1, 1.9, 0), .5, n=18, mat='metal', col='#7a8492'); F.cyl((-3.1, 1.9, 0), (-2.4, 1.9, 0), .7, n=18, mat='metal_peint', col='#8a4a44'); [F.boite((x, .9, 0), (.24, 1.1, 2.6), 'metal_peint', '#3f4c58', .02) for x in (-1.7, 1.6)]; [F.cyl((x, 3.1, .3), (x, 5.4, .3), .24, n=14, mat='metal_peint', col='#4f6a72') for x in (-1., .9)]; F.boite((0, 1.9, 1.38), (1.2, .5, .06), 'metal_peint', '#c9a13a', .01); F.panneau_image((0, 1.9, 1.415), .5, .44, 'danger'); F.solide((0, 1.5, 0), (6.2, 3., 3.)); return F
@meuble('propre')
def pompe(): F = Forme(); F.boite((0, .12, 0), (1.5, .24, .9), 'beton', '#6a7280', .02); F.cyl((-.55, .62, 0), (.15, .62, 0), .34, n=18, mat='metal_peint', col='#3f6a5a'); F.cyl((.15, .62, 0), (.55, .62, 0), .2, n=14, mat='metal', col='#8a93a0'); F.tube([(-.2, .9, 0), (-.2, 1.5, 0), (-.2, 1.7, -.2), (-.2, 1.7, -.7)], .1, 10, 'metal_peint', '#8a4a44'); [F.boite((-.5 + i * .12, .98, 0), (.04, .05, .4), 'metal_peint', '#2f5246', .006) for i in range(5)]; F.solide((0, .5, 0), (1.5, 1., .9)); return F
@meuble()
def chariot_outils(): F = Forme(); F.boite((0, .5, 0), (.8, .7, .46), 'metal_peint', '#a33a3a', .02); [F.boite((0, .28 + i * .2, .235), (.72, .16, .02), 'metal_peint', '#b84a44', .006) for i in range(3)]; [F.cyl((x, .07, z), (x + .04, .07, z), .07, n=10, mat='plastique', col=SOMBRE) for x in (-.34, .3) for z in (-.17, .17)]; F.boite((.1, .87, 0), (.3, .04, .06), 'metal', METAL, .01, (0, 30, 0)); F.cyl((-.2, .87, .1), (-.02, .87, -.1), .02, n=7, mat='metal', col='#8a93a0'); return F
dans('machines'); m.sol(9, -9, 25, 9, 0, 'beton', '#606874'); m.plafond(9, -9, 25, 9, 8., 'metal_peint', '#3f4854'); mu((25, -9), (25, 9), 8., A=BT2); mu((25, 9), (9, 9), 8., A=BT, B=BT2); mu((9, -9), (25, -9), 8., A=BT, B=BT2)
P('turbine', (14.4, 0, -3.4), 0); [P('pompe', (x, 0, z), r) for x, z, r in ((11., 7.6, 180), (13.4, 7.6, 180), (23.6, -7., -90), (23.6, -4.6, -90))]; dalle(21, -9, 25, 9, Y3); dalle(9, 5.2, 21, 9, Y3); rampe((21, 5.2), (21, -9), Y3); rampe((9.1, 5.2), (16.8, 5.2), Y3); rampe((18.6, 5.2), (21, 5.2), Y3); escalier('z', 16.9, 18.5, -4., 5.2, 0, Y3); [m.fixe.cyl((x, 0, z), (x, Y3, z), .09, n=8, mat='metal_peint', col='#4a5866') for x, z in ((21.1, -8.6), (21.1, -1.6), (21.1, 5.3), (15.2, 5.3), (9.6, 5.3))]; [m.bloc((x, 2, z), (.2, 4, .2)) for x, z in ((21.1, -8.6), (21.1, -1.6), (21.1, 5.3), (15.2, 5.3), (9.6, 5.3))]
[m.fixe.tube([(9.4, y, z), (13., y, z), (13., y2, z), (24.6, y2, z)], r, 9, 'metal_peint', c) for y, y2, z, r, c in ((6.4, 7.2, -8.4, .16, '#8a4a44'), (5.6, 6.6, -8., .12, '#4f6a72'), (6.9, 7.5, 8.4, .14, '#6a5a4a'))]; [P('armoire_serveur', (24.5, Y3, z), -90) for z in (-7.4, -6.6, -5.8)]; P('pupitre', (24.4, Y3, 0), -90, l=2.4, graine=5); P('baril', (10., 0, -8.2), col='#7a5a4a'); P('baril', (10.7, 0, -8.3)); [m.fixe.tube([(9.6, .14, z), (12.2, .14, z), (12.2, .14, z2), (24.4, .14, z2)], .09, 8, 'metal_peint', c) for z, z2, c in ((4.6, 3.9, '#8a4a44'), (4.9, 4.25, '#4f6a72'))]; [P('caisse', (x, 0, z), r, t=t) for x, z, r, t in ((22.6, 2.2, 8, 1.), (23.5, 1.5, -12, .8), (22.7, 1.3, 20, .6))]; P('chariot_outils', (17.6, 0, .4), 30); P('decalque', (11.6, .008, -.6), (-90, 0, 30), l=2., img='encre0'); P('decalque', (20., .008, -4.4), (-90, 0, 0), l=1.8, img='encre1'); P('caisse', (19.8, 0, -8.2), 12); P('caisse', (10.2, 0, 3.6), -10, t=.8); P('decalque', (17., .008, 1.6), (-90, 0, 0), l=2.4, img='encre2'); P('decalque', (24.88, 2.4, 3.), -90, l=2.2, h=2.8, img='coulure'); P('vanne_mur', (24.9, 0, 6.4), -90, col='#3f6ac2'); P('vanne_mur', (12.6, Y3, 8.9), 180, col='#3f9a5a'); P('affiche', (9.12, 1.8, -5.2), 90, img='interdit', l=.8, h=.55); P('tele_vieille', (22.2, Y3, 8.4), 200, lueur=.7); P('caisse', (20., Y3, 8.3), 4, t=.6)
# ── bunker : la crypte et l'abri ──
OS, OSB = '#d9d0c0', '#b8ad9c'
@meuble(None)
def crane(): F = Forme(); F.boule((0, .1, 0), (.082, .09, .1), 10, 'uni', OS); F.boite((0, .035, .045), (.09, .05, .07), 'uni', OS, .018); [F.boule((x, .09, .085), (.026, .03, .02), 6, 'uni', '#17131f') for x in (-.035, .035)]; [F.boite((x, .022, .082), (.004, .026, .006), 'uni', '#4a4350', .001) for x in (-.024, -.008, .008, .024)]; return F
@meuble(None)
def ossements(graine=0):
    F = Forme(); h = np.random.default_rng(graine)
    for i in range(16): x, z, b, L = h.normal(0, .35), h.normal(0, .3), h.uniform(0, 6.28), h.uniform(.14, .32); a, c = (x - math.cos(b) * L / 2, .03 + i * .004, z - math.sin(b) * L / 2), (x + math.cos(b) * L / 2, .03 + i * .004, z + math.sin(b) * L / 2); F.cyl(a, c, .015, n=5, mat='uni', col=(OS, OSB)[i % 2], bouts=False); [F.boule(p, .027, 4, 'uni', (OS, OSB)[i % 2]) for p in (a, c)]
    return F
@meuble('propre')
def relique(pleine=1):
    """Dalle scellée dans le mur : une petite silhouette de pierre retenue par quatre sceaux triangulaires."""
    F = Forme(); F.boite((0, 1.55, 0), (2.6, 3.1, .3), 'pierre', '#5f5a66', .04); F.boite((0, 1.6, .13), (1.7, 2.5, .1), 'pierre', '#3a3642', .02); [F.boite((x, 1.55, .2), (.16, 3., .22), 'pierre', '#75707c', .03) for x in (-1.12, 1.12)]; F.boite((0, 3.05, .2), (2.6, .2, .3), 'pierre', '#75707c', .03)
    if pleine:
        c = '#b9b2c6'; F.tour((0, .75, .24), [(.2, 0), (.3, .06), (.2, .5), (.13, .78), (.06, .86)], 12, 'pierre', c); F.boule((0, 1.86, .26), (.16, .18, .13), 12, 'pierre', c); [F.tube([(s * .12, 1.94, .24), (s * .24, 1.7, .22), (s * .2, 1.3, .24), (s * .3, 1., .22)], [.05, .045, .035, .012], 7, 'pierre', nuance(c, .85)) for s in (-1, 1)]; [F.tube([(s * .14, 1.5, .24), (s * .3, 1.3, .3), (s * .1, 1.18, .38)], .035, 6, 'pierre', c) for s in (-1, 1)]
    else: F.tour((0, .75, .16), [(.2, 0), (.3, .06), (.2, .5), (.13, .78), (.06, .86)], 12, 'uni', '#0b0a10'); F.boule((0, 1.86, .16), (.18, .2, .05), 12, 'uni', '#0b0a10'); [F.tube([(x, y, .2), (x * 1.5, y * .8 + .3, .24)], .02, 5, 'pierre', '#3a3642') for x, y in ((-.5, 1.2), (.5, 1.9), (.3, .9))]
    for x, y in ((-.62, 2.5), (.62, 2.5), (-.62, .7), (.62, .7)):
        F.mail([(x - .16, y - .12, .22), (x + .16, y - .12, .22), (x, y + .16, .22)], [(0, 1, 2)], 'uni', '#e6e0ff' if pleine else '#2a2733', False, lueur=.9 if pleine else 0); pleine and F.tube([(x, y, .22), (x * .5, 1.6 + (y - 1.6) * .5, .34), (0, 1.5, .4)], .018, 5, 'metal', '#5a5562')
    F.solide((0, 1.5, 0), (2.6, 3., .4)); return F
dans('crypte'); YC = Y0 + 3.7; m.sol(-19, -2, -9.0, 8, Y0, 'pierre', '#5a5560'); m.plafond(-19, -2, -9, 8, YC, 'roche', '#4a4652'); mu((-19, 8), (-19, -2), 3.7, Y0, A=VX); mu((-9, 8), (-19, 8), 3.7, Y0, A=BT, B=VX); mu((-19, -2), (-9, -2), 3.7, Y0, A=BT, B=VX); [m.pan((-9.09, Y0 + y, z + l), (0, 0, -l), (0, h, 0), *VX) for y, z, l, h in ((0, -2, 4.9, 3.7), (0, 5.1, 2.9, 3.7), (2.5, 2.9, 2.2, 1.2))]
[P('pilier', (x, Y0, z), 0, h=3.7, t=.5, mat='pierre', col='#77707a') for x in (-15.6, -12.) for z in (.2, 5.8)]; [P('ossements', (x, Y0, z), r, graine=i) for i, (x, z, r) in enumerate(((-17.8, .2, 0), (-13.6, 7., 60), (-11., -.9, 120), (-17.6, 6.9, 200)))]; [P('crane', (x, Y0, z), r) for x, z, r in ((-17.2, .6, 60), (-13., 6.6, -160), (-11.4, -.4, 30), (-16.8, 6.4, 100), (-10.2, 6.8, -120))]; [P('bougie', (x, Y0, z), r) for x, z, r in ((-18.2, 1.4, 0), (-18.2, 4.8, 80))]; [m.lampe((x, Y0 + .45, z), '#ffb45c', .8, 'ambre', r=.07, halo=.3) for x, z in ((-18.1, 1.45), (-18.1, 4.75))]; P('decalque', (-15., Y0 + .008, 3.), (-90, 0, 0), l=3.4, img='cercle_rituel'); P('tombe', (-13.8, Y0, -1.5), 0); P('tombe', (-16.4, Y0, -1.5), 0, graine=1)
dans('abri'); m.sol(9., -6, 18, 3, Y0, 'beton', '#5f5c5a'); m.plafond(9, -6, 18, 3, Y0 + 3.2, 'beton', '#57555a'); mu((18, -6), (18, 3), 3.2, Y0, A=('beton', '#77736e')); mu((18, 3), (9, 3), 3.2, Y0, A=BT, B=('beton', '#77736e')); mu((9, -6), (18, -6), 3.2, Y0, A=BT, B=('beton', '#77736e'))
[P('lit_superpose', (x, Y0, -4.9), 0, col='#5a5a46', col2='#6a5a46') for x in (11., 12.6, 14.2)]; P('table', (14., Y0, .6), 10, l=1.5); P('tele_vieille', (14.2, Y0 + .78, .6), 190, img='tele', lueur=0); P('chaise', (13.4, Y0, 1.6), 160); P('etagere', (17.7, Y0, -1.), -90, l=1.6, h=2., livres=.3, graine=4); [P('caisse', (x, Y0, z), r, t=t) for x, z, r, t in ((17.4, 2.4, 0, .8), (16.4, 2.5, 14, .6), (17.3, -5.3, 5, .9))]; P('baril', (9.6, Y0, 2.4)); P('affiche', (15.6, Y0 + 1.7, 2.88), 180, img='horloge', l=.5, h=.5); P('cadre', (17.88, Y0 + 1.9, -3.6), -90, img='photo', l=.8, h=.6); P('lampe_table', (13.6, Y0 + .78, .5)); P('ossements', (10.6, Y0, -1.6), 0, graine=2)
P('suspension', (13., Y0 + 3.2, -1.4), h=.7); m.lampe((13., Y0 + 2.3, -1.4), '#ffc07a', 1.6, 'ambre', r=.12, halo=.35); m.lampe((13.6, Y0 + 1.15, .5), '#ffc07a', .8, 'ambre', r=.08); [(P('suspension', (x, YC, 3.), h=.6), m.lampe((x, YC - .8, 3.), '#ffb870', 1.3, 'ambre', r=.12, halo=.35)) for x in (-11.4,)]
# ── tunnels ──
def boyau(n, mt=('beton', '#70747e'), so='#565c66'): z = dans(n); a, b = z['a'], z['b']; m.sol(a[0], a[2], b[0], b[2], 4, 'beton', so); m.plafond(a[0], a[2], b[0], b[2], b[1], 'beton', '#4a4e58'); return a, b
def mt(a, b, h, ouv=(), y=4.): mu(a, b, h, y, ouv=ouv, A=('beton', '#70747e'))
for n in ('t1', 'f1', 'c1g', 'c1d', 'f2', 'c2g', 'c2d', 'f3'): boyau(n)
mt((-1.8, -9), (-1.8, -16), 3.); mt((1.8, -16), (1.8, -9), 3.)
for z0 in (-16, -30, -44): mt((-7, z0), (-7, z0 - 5), 3.4); mt((7, z0 - 5), (7, z0), 3.4)
mt((-7, -16), (7, -16), 3.4, [(0, 3.6, 0, 3.)]); [mt((7, z), (-7, z), 3.4, [(-5.2, 3.6, 0, 3.), (5.2, 3.6, 0, 3.)]) for z in (-21, -30, -35, -44)]; mt((7, -49), (-7, -49), 3.4, [(0, 3.6, 0, 3.)])
for z0, z1 in ((-21, -30), (-35, -44)): [mt((x, z0), (x, z1), 3.) for x in (-7, -3.4, 3.4, 7)]
dans('t4'); m.pan((-1.8, 5.5, -57), (0, -1.5, 8), (3.6, 0, 0), 'beton', '#565c66'); m.pan((-1.8, 7., -49), (3.6, 0, 0), (0, 1.5, -8), 'beton', '#4a4e58'); m.pan((-1.8, 7., -49), (0, 1.5, -8), (3.6, 0, 0), 'beton', '#4a4e58'); mt((-1.8, -49), (-1.8, -57), 4.7); mt((1.8, -57), (1.8, -49), 4.7)
def fz(x, y, z): m.z = m._zone(np.array([x, y, z], float)); return m.fixe
for c, zs, w in ((0, (-11., -14.), 1.8), (-5.2, (-23.5, -27.5, -37.5, -41.5), 1.8), (5.2, (-23.5, -27.5, -37.5, -41.5), 1.8)):
    for z in zs: F_z = fz(c, 5, z); [F_z.boite((c + s_ * (w - .13), 5.5, z), (.2, 3., .24), 'bois', '#5d4a40', .02, bois=1) for s_ in (-1, 1)]; F_z.boite((c, 6.86, z), (3.5, .26, .26), 'bois', '#5d4a40', .02, bois=0)
for c, z0, z1 in ((0, -9.2, -15.9), (-5.2, -21.2, -29.9), (5.2, -21.2, -29.9), (-5.2, -35.2, -43.9), (5.2, -35.2, -43.9)): F_z = fz(c, 5, (z0 + z1) / 2); [F_z.cyl((c + 1.62, y, z0), (c + 1.62, y, z1), r, n=8, mat='metal_peint', col=k) for y, r, k in ((6.4, .07, '#8a4a44'), (6.2, .05, '#4f6a72'), (4.12, .09, '#4a5866'))]
for x in (-6.6, 6.6):
    for z0 in (-16.1, -30.1, -44.1): F_z = fz(x, 5, z0 - 2); F_z.cyl((x, 7.1, z0), (x, 7.1, z0 - 4.8), .1, n=9, mat='metal_peint', col='#4f6a72')
for i, (x, y, z, r, im, l) in enumerate(((-1.69, 5.6, -12.4, 90, 'fissure', 1.6), (-6.89, 5.7, -18.6, 90, 'coulure', 1.5), (6.89, 5.6, -19., -90, 'fissure', 1.8), (-3.52, 5.6, -25.4, -90, 'encre0', 1.3), (3.52, 5.7, -26.2, 90, 'main', 1.), (6.89, 5.6, -40., -90, 'griffes', 1.5), (-6.89, 5.7, -39.2, 90, 'coulure', 1.4), (0, 5.8, -30.12, 180, 'encre2', 1.8), (0, 5.8, -44.12, 180, 'fissure', 2.), (6.89, 5.8, -32.4, -90, 'disparu', .5), (-6.89, 5.8, -46.4, 90, 'interdit', .9))): P('decalque', (x, y, z), r, l=l, img=im)
[P('decalque', (x, 4.008, z), (-90, 0, r), l=l, img=im) for x, z, r, l, im in ((.4, -18.4, 0, 2., 'encre1'), (-5., -25.8, 40, 1.4, 'encre0'), (5.4, -38., 90, 1.6, 'encre2'), (1.8, -46.8, 0, 1.8, 'encre0'))]
@meuble('propre')
def gravats(graine=0, t=1.):
    F = Forme(); q = np.random.default_rng(graine); [F.boite((q.normal(0, .35) * t, q.uniform(.04, .3) * t, q.normal(0, .3) * t), (q.uniform(.12, .42) * t, q.uniform(.08, .2) * t, q.uniform(.12, .34) * t), ('beton', 'roche', 'beton')[q.integers(3)], ('#7d8088', '#6a6870', '#5f5c66')[q.integers(3)], .012, tuple(q.uniform(-40, 40, 3))) for _ in range(15)]; F.solide((0, .16 * t, 0), (.8 * t, .32 * t, .7 * t)); return F
[P('gravats', (x, 4, z), r, graine=i % 3, t=t) for i, (x, z, r, t) in enumerate(((-6.2, -17., 0, 1.), (6.3, -31.2, 60, 1.1), (-1., -33.6, 30, .8), (1.6, -46.4, 90, 1.), (-6., -47.6, 0, 1.2), (2.4, -18.6, 200, .7)))]; [P('caisse', (x, 4, z), r, t=t) for x, z, r, t in ((6.3, -20.2, 0, .8), (-.8, -20.3, 20, .6), (.4, -34.3, -12, .7))]; [P('baril', (x, 4, z)) for x, z in ((-6.4, -34.3), (6.4, -48.2))]
for z in (-18.5, -32.5, -46.5): P('suspension', (0, 7.4, z), h=.5); m.lampe((0, 6.7, z), '#ffb870', 1.3, 'ambre', r=.12, halo=.35); m.lampe((0, 6.9, z), '#ff2a20', .9, 'alarme', r=.1, halo=.5)
[m.lampe((x, 6.4, z), '#ff2a20', .55, 'alarme', r=.1) for x in (-5.2, 5.2) for z in (-25.4, -39.4)]; m.lampe((0, 6.5, -12.5), '#ff2a20', .5, 'alarme', r=.1); P('enseigne', (0, 7.02, -48.88), 0, l=.9, h=.34, lueur=.9)
# ── le vallon ──
def haut(x, z): c = 4. * np.sin((z + 57) / 13.) * np.clip((-z - 60) / 12, 0, 1); d = np.abs(x - c); return 5.5 - np.clip((-z - 62) / 40, 0, 1) * 2.6 + np.clip(d - 6.5, 0, 30) ** 1.35 * .42 + .10 * np.sin(x * .9 + z * .4) * np.clip((-z - 58) / 4, 0, 1) + .16 * np.sin(x * .37 - z * .53) * np.clip((-z - 60) / 6, 0, 1)
dans('vallon1'); m.terrain(-24, -124, 24, -57., haut, 1.5, 'neige', '#d2d4e6', dens=3.)
mu((24, -57), (-24, -57), 14., 3.4, ouv=[(0, 3.6, 2.1, 5.1)], A=BT, B=('roche', '#6d6a7a'), plinthe=None); [m.fixe.boite((x, 7.2, -57.5), (.7, 4., 1.2), 'beton', '#7f8490', .06) for x in (-2.3, 2.3)]; m.fixe.boite((0, 9.2, -57.6), (6., .7, 1.6), 'beton', '#7f8490', .08); P('enseigne', (0, 8.72, -58.3), 180, img='labo', l=1.6, h=.66, lueur=.3)
for i in range(74):
    z = g.uniform(-122, -60.5); c = 4. * math.sin((z + 57) / 13.) * min(1, max(0, (-z - 60) / 12)); x = c + g.choice([-1, 1]) * g.uniform(6.2, 17); 
    if abs(x) < 23: P('sapin', (x, float(haut(np.array(x), np.array(z))) - .15, z), g.uniform(0, 360), h=(6., 8., 9.5)[i % 3], neige=1., graine=i % 3)
for i, (x, z, t) in enumerate(((-4.4, -66, 1.6), (5.2, -73, 1.3), (9., -83, 1.8), (-1.6, -92, 1.2), (-7.6, -101, 1.7), (3.4, -104, 1.4), (2.6, -112, 1.2), (6., -63, 1.1))): P('rocher', (x, float(haut(np.array(x), np.array(z))) - .15, z), i * 60, t=t, neige=1, graine=i % 3)
[P('souche', (x, float(haut(np.array(x), np.array(z))) - .05, z), i * 40) for i, (x, z) in enumerate(((2., -69.), (6., -80.), (-3., -97.)))]; P('arbre_mort', (-3.4, float(haut(np.array(-3.4), np.array(-76.))) - .1, -76.), 40, h=6., neige=1, graine=5)
m.bloc((0, 8, -123.), (48, 14, .4))
# ── lumières ──
CB = '#cfeaff'
neons([(-5, 11.6), (5, 11.6), (-5, 16.), (5, 16.)], 4., 0, 1.5, CB, mort=(3,)); neons([(-21.4, -2.), (-21.4, 5.), (-16.4, -.4), (-11.8, .4), (-14., 6.6), (-15., -7.2)], 4.4, 0, 1.5, CB, mort=(1,)); m.lampe((.8, 1.15, 14.5), '#ffbe78', 1., 'secteur', r=.08)
for x, z in ((12., 1.), (19.4, -6.), (19.4, 7.)): P('suspension', (x, 8., z), h=1.6, col='#4a5866'); m.lampe((x, 6.2, z), '#dff0ff', 5., 'secteur', r=.14, halo=.4)
m.lampe((12.4, 3.2, 7.4), CB, 1.2, 'secteur', r=.12); m.lampe((23., 3.2, 0), CB, 1.4, 'secteur', r=.12); P('neon', (12.4, 3.82, 7.4)); P('neon', (23., 3.82, 0), 90)
@meuble(None, False)
def hublot(col='#dff0ff'): F = Forme(); F.cyl((0, 0, 0), (0, 0, .08), .16, n=16, mat='metal_peint', col='#3f4854'); F.boule((0, 0, .08), (.12, .12, .07), 12, 'uni', col, lueur=1.); [F.boite(c, t, 'metal', SOMBRE, .004) for c, t in (((0, 0, .16), (.28, .02, .02)), ((0, 0, .16), (.02, .28, .02)))]; return F
for x, y, z, r in ((-8.9, 2.6, -6, 90), (8.9, 2.6, 5.4, -90), (-4.6, 2.9, -8.9, 0), (5., 2.9, -8.9, 0), (-8.9, 6.6, 0, 90), (8.9, 6.6, 0, -90), (0, 6.8, 8.9, 180), (-6., 6.6, -8.9, 0)): P('hublot', (x, y, z), r); a = R_(r); m.lampe((x + math.sin(a) * .35, y, z + math.cos(a) * .35), CB, 1.5, 'secteur', r=.12, halo=.2)
for x, y, z, r in ((-8.9, -1.6, 2.4, 90), (8.9, -1.6, -2.4, -90), (0, -1.6, 8.9, 180), (5., -1.6, -8.9, 0), (-8.9, -5.4, -2.8, 90), (8.9, -5.4, 4.4, -90), (0, -5.4, -8.9, 0), (-3., -5.4, 8.9, 180)): P('hublot', (x, y, z), r, col='#ffc890'); a = R_(r); m.lampe((x + math.sin(a) * .35, y, z + math.cos(a) * .35), '#ffb870', 1.5, 'ambre', r=.12, halo=.2)
@meuble(None, False)
def gyrophare(): F = Forme(); F.cyl((0, 0, 0), (0, -.04, 0), .09, n=12, mat='metal_peint', col=SOMBRE); F.tour((0, -.16, 0), [(0, 0), (.05, .01), (.075, .06), (.075, .12)], 12, 'plastique', '#ff3a34'); return F
for x, y, z, f in ((-8., 3.84, -8., 1.), (8., 3.84, 8., 1.), (-8., 3.84, 8., 1.), (8., -.16, 0, 1.), (-8., -.16, 3., 1.), (0, -.16, 8., 1.), (0, 4., 12., 1.4), (-17., 4.4, 1., 1.6), (17., 8., 1., 3.), (0, HP, 3., 3.4), (0, HP, -5., 3.4)): P('gyrophare', (x, y, z)); m.lampe((x, y - .24, z), '#ff2a20', f, 'alarme', r=.1, halo=.45)
m.lampe((0, 0, 0), '#a9bcff', .62, 'dehors', 'soleil', r=.012, dir=(.42, -.62, .55)); m.lampe((0, 0, 0), '#93a8f0', .16, 'dehors', 'soleil', r=.02, dir=(-.5, -.7, -.3))
# ── objets mobiles ──
[P.cle(n, _nom=n) for n in ('aiguille', 'repere_jauge', 'roue_vanne')]; P.cle('relique', _nom='relique', pleine=1); P.cle('relique', _nom='relique_vide', pleine=0)
@meuble('propre')
def grille_levee(l=1.9, h=2.4): F = Forme(); [F.cyl((x, 0, 0), (x, h, 0), .028, n=7, mat='metal_peint', col='#a33a3a') for x in np.linspace(-l / 2 + .08, l / 2 - .08, 8)]; [F.boite((0, y, 0), (l, .08, .07), 'metal_peint', '#7a2f2f', .008) for y in (.06, h * .5, h - .04)]; return F
P.cle('grille_levee', _nom='grille_levee')
@meuble('propre')
def porte_blindee(l=1.2, h=2.5): F = Forme(); F.boite((0, h / 2, 0), (l, h, .14), 'metal_peint', '#59636f', .02); [F.boite((0, y, s * .075), (l - .1, .1, .03), 'metal_peint', JB, .01) for y in (.4, h - .4) for s in (-1, 1)]; [F.cyl((0, h / 2, s * .07), (0, h / 2, s * .11), .22, n=18, mat='metal', col='#8a93a0') for s in (-1, 1)]; [F.cyl((x, y, s * .07), (x, y, s * .095), .03, n=8, mat='metal', col='#8a93a0') for x in (-l / 2 + .1, l / 2 - .1) for y in (.2, h / 2, h - .2) for s in (-1, 1)]; return F
P.cle('porte_blindee', _nom='porte_blindee'); P.cle('porte_blindee', _nom='porte_tunnel', l=2.38, h=2.58)
@meuble('propre')
def eboulis(): F = Forme(); q = np.random.default_rng(9); [F.boule((q.uniform(-1.5, 1.5), q.uniform(.1, 2.3) * (1 - abs(i - 11) / 40), q.uniform(-.5, .5)), q.uniform(.3, .72), 9, 'roche', ('#6d6a76', '#5f5c68', '#7a7684')[i % 3], bruit=.3, graine=i) for i in range(20)]; F.solide((0, 1.4, 0), (3.6, 2.8, 1.1)); return F
P.cle('eboulis', _nom='eboulis')
# ── repères ──
R = m.repere; R('depart', (0, 0, 16.), 180); R('menu', (0, 0, 7.8), 180); R('controle', (0, 0, 12.4), 180); R('porte', (0, 0, 18.), 0); R('cuves', (-12., 0, 0), -90); R('machines', (12., 0, .8), 90); R('mezzanine', (22.6, Y3, 6.), -90); R('mezz2', (12.6, Y3, 7.6), 0); R('anneau0', (0, 0, 8.), 180); R('fond_puits', (-4.6, Y0, 7.), 90); R('crypte', (-12.8, Y0, 3.), -90); R('abri', (11., Y0, -1.5), 90); R('anneau1', (8., Y1, 0), 0); R('anneau2', (-5.4, Y2, -6.2), 0); R('anneau3', (6.2, Y3, 5.4), 0); R('haut', (0, Y3, -8.), 180); R('tunnel', (0, 4, -12.), 180); R('f1', (0, 4, -18.5), 180); R('f2', (0, 4, -32.5), 180); R('f3', (0, 4, -46.5), 180); R('dehors', (0, 5.5, -60.), 180); R('vallon', (0, float(haut(np.array(2.), np.array(-88.))), -88.), 180); R('sortie', (float(4. * math.sin((-118 + 57) / 13.)), float(haut(np.array(4. * math.sin((-118 + 57) / 13.)), np.array(-118.))), -118.), 180)
m.cuire(apercu='apercu' in sys.argv)
