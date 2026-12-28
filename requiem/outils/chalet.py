"""Le chalet d'∆iden : une seule pièce, douillette au premier regard."""
import sys; from ski_mobilier import *
m = Monde('chalet', 14, couches=('chaud', 'braise', 'lune', 'eveil'), ciel={'lune': (('#3a4a80', .3), ('#5a6aa0', .3), ('#8a96c0', .2))}, volume=(.5, .5), nav=.2); P = Mobilier(m); g = np.random.default_rng(8)
X, Z, H = 5., 4., 2.75; BO = ('bois', '#8a6250'); B2 = ('bois', '#6a4a42'); m.zone('piece', (-X, 0, -Z), (X, 5.2, Z)); m.zone('dehors', (-14, -2, -16), (14, 7, -Z), ext=True); m.z = 0
m.sol(-X, -Z, X, Z, 0, 'parquet', '#8a6858')
FE = (1.1, 3.1, .95, 2.35)
m.mur((X, Z), (-X, Z), H, A=B2, B=BO) if False else None
m.mur((-X, -Z), (X, -Z), H, trous=[(X + 1.1, X + 3.1, .95, 2.35)], A=BO, B=BO, plinthe='#4a332f'); m.mur((X, Z), (-X, Z), H, trous=[(1.5, 2.45, 0, 2.12)], A=BO, B=BO, plinthe='#4a332f'); m.mur((-X, Z), (-X, -Z), H, A=BO, B=BO, plinthe='#4a332f'); m.mur((X, -Z), (X, Z), H, A=BO, B=BO, plinthe='#4a332f')
# charpente : deux pans, poutres
F = m.fixe; HF = 4.9
for s in (-1, 1): F.quad(*[(x, y, z) for x, y, z in (((-X, H, s * Z), (X, H, s * Z), (X, HF, 0), (-X, HF, 0)) if s < 0 else ((X, H, s * Z), (-X, H, s * Z), (-X, HF, 0), (X, HF, 0)))][::1], mat='bois', col='#5a3f3a', double=True)
for sx in (-1, 1): [F.boite((sx * X, H + .12 + i * .3, 0), (.14, .3, 2 * Z * (1 - (i * .3 + .15) / (HF - H))), 'bois', nuance('#7a5648', .9 + .1 * (i % 2)), .01, bois=2) for i in range(7)]
for sx in (-1, 1): F.quad(*[(sx * (X + .02), y, z) for y, z in (((H - .1, -Z), (H - .1, Z), (HF, 0), (HF, 0)) if sx > 0 else ((H - .1, Z), (H - .1, -Z), (HF, 0), (HF, 0)))], mat='bois', col='#5a3f3a', double=True)
for x in (-3.4, 0, 3.4):
    F.boite((x, H - .02, 0), (.2, .24, 2 * Z), 'bois', '#4a332f', .02, bois=2, decoupe=1.4); F.boite((x, (H + HF) / 2, 0), (.16, HF - H, .16), 'bois', '#4a332f', .02, bois=1)
    for s in (-1, 1): F.tube([(x, H, s * Z), (x, HF - .06, 0)], .1, 6, 'bois', '#4a332f')
F.boite((0, HF - .08, 0), (2 * X, .2, .2), 'bois', '#4a332f', .02, bois=0)
for i in range(9): F.boite((0, .15 + i * .3, -Z + .012), (2 * X, .02, .02), 'bois', '#3f2a28', .002) if i in (0,) else None
[F.boite((0, .1, s * (Z - .02)), (2 * X, .2, .05), 'bois', '#4a332f', .01, bois=0) for s in (-1, 1) if s < 0]
# ── le coin du feu (mur ouest) ──
P('cheminee', (-X + .3, 0, -.4), 90, l=2.); F.boite((-X + .34, 3.1, -.4), (.7, 3.4, 1.4), 'pierre', '#6a6072', .03, decoupe=1.); P('decalque', (-2.7, .008, -.2), (-90, 0, 90), l=3., h=2.1, img='tapis'); P('fauteuil', (-2.5, 0, -1.9), 40, col='#7a3f3f'); P('fauteuil', (-1.9, 0, 1.5), 140, col='#5a4a3a')
P('tas_bois', (-X + .5, 0, 1.7), 90, l=1., graine=4) if False else [F.cyl((-X + .2, .1 + j * .17, 1.35 + i * .18 + (j % 2) * .09), (-X + .75, .1 + j * .17, 1.35 + i * .18 + (j % 2) * .09), .085, n=8, mat='ecorce', col=nuance(RONDIN, g.uniform(.8, 1.2))) for j in range(4) for i in range(5 - j)]
[P('bougie', (-X + .36, 1.36, z), 0) for z in (-1.1, .3)]; P('horloge', (-X + .72, 2.3, -.4), 90); P('cadre', (-X + .1, 1.75, 2.9), 90, img='photo', l=.5, h=.4)
@meuble('propre')
def panier_chien(): F = Forme(); F.tour((0, 0, 0), [(.42, 0), (.5, .05), (.52, .2), (.46, .22), (.4, .08), (0, .07)], 18, 'paille', '#a8804e'); coussin(F, (0, .12, 0), (.74, .12, .74), 'tissu', '#8a4a4a', .5, 5); F.solide((0, .1, 0), (.9, .2, .9)); return F
@meuble(None)
def gamelle(): F = Forme(); F.tour((0, 0, 0), [(.12, 0), (.11, .05), (.09, .05), (.08, .015), (0, .015)], 14, 'metal', '#a9a4b8'); return F
P('panier_chien', (-3.9, 0, -2.6)); P('gamelle', (-3.1, 0, -3.3)); P('gamelle', (-2.75, 0, -3.35))
# ── la table et la soupe ──
@meuble('propre')
def bol(): F = Forme(); F.tour((0, 0, 0), [(.05, 0), (.1, .06), (.105, .07), (.09, .06), (0, .05)], 14, 'faience', '#d9d3e6'); F.cyl((0, .055, 0), (0, .058, 0), .085, n=14, mat='uni', col='#b8743a'); return F
P('table', (1.7, 0, -1.6), 0, l=1.7, prof=.9); P('chaise', (1.7, 0, -.8), 180); P('chaise', (.5, 0, -1.7), 90); P('bol', (1.75, .77, -1.35)); P('bol', (.98, .77, -1.7)); P('lampe_table', (2.2, .77, -1.85)); P('decalque', (1.35, .775, -1.5), (-90, 0, 14), l=.42, h=.3, img='plan')
fenetre_mur(m, P, 2.1, 1.65, -Z, 0, 2., 1.4, '#7a3f3f'); P('commode', (4.4, 0, -3.5), 0); P('lampe_table', (4.4, .84, -3.5)); P('cadre', (-.6, 1.8, -Z + .1), 0, img='chalet', l=.7, h=.5)
# ── le mur qu'on ne regarde pas tout de suite (est) ──
@meuble(None, portee=30.)
def fusil():
    F = Forme(); F.cyl((-.1, 0, 0), (.62, .02, 0), .014, n=8, mat='metal', col='#4a4658'); F.prisme([(-.62, -.11), (-.3, -.03), (.12, -.025), (.12, .02), (-.3, .025), (-.6, .03)], .04, 'bois', '#6a4434', 'z'); F.boite((-.12, .0, .02), (.2, .05, .05), 'metal', '#5f5b70', .008); F.tube([(-.16, -.03, .02), (-.12, -.075, .02), (-.06, -.03, .02)], .006, 5, 'metal', '#5f5b70'); return F
@meuble(None, portee=30.)
def bois_cerf(): F = Forme(); F.boite((0, 0, .02), (.24, .32, .04), 'bois', '#5a3f34', .03); [F.tube([(s * .04, .06, .05), (s * .16, .22, .12), (s * .34, .34, .1), (s * .38, .56, .06)], [.022, .02, .016, .005], 7, 'pierre', '#c9b79e') for s in (-1, 1)]; [F.tube([(s * .17, .23, .12), (s * .14, .42, .16)], [.016, .004], 6, 'pierre', '#c9b79e') for s in (-1, 1)]; [F.tube([(s * .33, .34, .1), (s * .5, .42, .14)], [.014, .004], 6, 'pierre', '#c9b79e') for s in (-1, 1)]; return F
@meuble(None, portee=30.)
def trophees():
    """Des affaires d'enfants sur des patères."""
    F = Forme(); F.boite((0, 0, .02), (1.9, .12, .04), 'bois', '#5a3f34', .01, bois=0); [F.cyl((x, -.01, .03), (x, .02, .12), .012, n=6, mat='metal', col='#8f8a9e') for x in np.linspace(-.8, .8, 6)]
    F.tour((-.8, -.2, .12), [(.12, 0), (.125, .05), (.11, .12), (.05, .18), (0, .19)], 12, 'tissu', '#4f7a9a'); F.tube([(-.48, 0, .1), (-.54, -.3, .1), (-.5, -.62, .09)], .04, 7, 'tissu', '#c8a03a'); F.tube([(-.48, 0, .11), (-.42, -.26, .12), (-.44, -.5, .1)], .04, 7, 'tissu', '#c8a03a'); [coussin(F, (-.16 + s * .06, -.14, .1), (.09, .16, .05), 'tissu', '#b04a5a', .4, 3) for s in (-1, 1)]; coussin(F, (.18, -.2, .13), (.26, .32, .14), 'tissu', '#5a7a5a', .3, 4); F.tour((.5, -.17, .12), [(.11, 0), (.115, .05), (.1, .1), (.05, .15), (0, .16)], 12, 'tissu', '#9a5a8a'); F.boule((.5, .0, .12), .035, 8, 'tissu', '#f1ecf4'); return F
[P('fusil', (X - .09, 1.35 + i * .3, -.5), -90) for i in range(3)]; P('bois_cerf', (X - .09, 2.35, -.5), -90); P('trophees', (X - .09, 1.85, 1.7), -90); [P('mors', (X - .1, 1.05 + .0 * i, 1.1 + i * .62), (90, -90, 0) if False else (0, -90, 90), ouvert=i % 2) for i in range(0)]
@meuble('propre')
def etabli():
    F = Forme(); F.boite((0, .84, 0), (2., .08, .7), 'bois', '#7a5a4a', .01, bois=0); [F.boite((x, .4, z), (.1, .8, .1), 'bois', '#5a3f34', .01, bois=1) for x in (-.92, .92) for z in (-.28, .28)]; F.boite((0, .3, 0), (1.8, .04, .6), 'bois', '#5a3f34', .01, bois=0); [F.tube([(-.6 + .11 * i + .03 * math.sin(i), .9 + .015 * (i % 2), -.05 + .05 * math.cos(i * 1.3)), (-.52 + .11 * i, .91, .02 + .05 * math.cos(i * 1.3))], .018, 6, 'metal', '#6d6a80') for i in range(8)]; F.boite((.62, .95, -.1), (.3, .14, .2), 'metal_peint', '#4a5a4a', .01); [F.cyl((.3 + i * .05, .88, .2), (.3 + i * .05, .95, .2), .014, n=7, mat='metal', col='#c9a03a') for i in range(6)]; F.solide((0, .45, 0), (2., .9, .7)); return F
P('etabli', (4.55, 0, 1.9), -90); P('mors', (4.5, .89, 2.5), 30, ouvert=1); P('mors', (4.3, .35, 1.6), 80, ouvert=0); P('mors', (4.5, .35, 2.2), 10, ouvert=0); P('caisse', (4.4, 0, 3.4), 6, t=.6); P('bidon', (3.6, 0, 3.5)) if 'bidon' in F_ else None
# ── la porte aux quatre verrous ──
porte_mur(m, P, 3.02, Z, 'x'); P('porte', (2.54, 0, Z), 0)
@meuble(None, portee=30.)
def verrous(): F = Forme(); [(F.boite((0, y, 0), (.2, .07, .04), 'metal', '#8f8a9e', .008), F.cyl((-.12, y, .03), (.16, y, .03), .014, n=7, mat='metal', col='#4a4658')) for y in (.5, .95, 1.4, 1.85)]; return F
@meuble('propre')
def portemanteau(): F = Forme(); F.cyl((0, 0, 0), (0, 1.75, 0), .03, n=8, mat='bois', col='#5a3f34'); [F.tube([(0, .12, 0), (math.cos(a) * .25, .0, math.sin(a) * .25)], .025, 6, 'bois', '#5a3f34') for a in (0, 2.1, 4.2)]; [F.tube([(0, 1.6, 0), (math.cos(a) * .16, 1.72, math.sin(a) * .16)], .015, 6, 'bois', '#5a3f34') for a in (.5, 2.6, 4.7)]; coussin(F, (.05, 1.15, .08), (.5, .95, .2), 'tissu', '#35507e', .35, 5); F.tour((-.1, 1.62, -.12), [(.13, 0), (.15, .07), (.14, .15), (0, .2)], 12, 'tissu', '#6a4a34'); F.solide((0, .8, 0), (.4, 1.6, .4)); return F
P('verrous', (3.36, 0, Z - .1), 180); P('portemanteau', (1.6, 0, 3.5), 200); P('etagere', (-1.1, 0, Z - .24), 180, l=1.6, h=2.2, graine=5); P('etagere', (-2.9, 0, Z - .24), 180, l=1.4, h=1.8, graine=9); P('caisse', (-4.4, 0, 3.4), 12, t=.5); P('rideau', (3.9, 2.4, Z - .1), 180, col='#7a3f3f', l=.5, h=2.2) if False else None
@meuble(None, portee=30.)
def raquettes(): F = Forme(); [(F.tube([(x + math.sin(a) * .16, math.cos(a) * .42 + (.12 if math.cos(a) < 0 else 0) * -abs(math.cos(a)), .03) for a in np.linspace(0, 6.283, 17)], .018, 6, 'bois', '#8a6a4a'), [F.cyl((x - .13, y, .03), (x + .13, y + .05, .03), .006, n=5, mat='cuir', col='#4a3a30') for y in np.arange(-.3, .31, .1)]) for x in (-.24, .24)]; return F
@meuble(None, portee=30.)
def skis(): F = Forme(); [F.tube([(x, 0, .1), (x, 1.5, .03), (x, 1.75, .06), (x, 1.88, .14)], [.045, .045, .04, .02], 6, 'bois', c) for x, c in ((-.09, '#a84a3e'), (.09, '#a84a3e'))]; [F.cyl((x, 0, .16), (x * .8, 1.3, .05), .012, n=6, mat='bois', col='#8a6a4a') for x in (-.24, .24)]; return F
@meuble(None, portee=30.)
def guirlande_herbes(l=2.2): F = Forme(); F.tube([(-l / 2, 0, 0), (0, -.12, 0), (l / 2, 0, 0)], .008, 5, 'tissu', '#a8804e'); [(F.boule((x, -.24 - .1 * (i % 2), 0), (.06, .14, .06), 7, 'feuille', c, bruit=.3, graine=i), F.cyl((x, -.05, 0), (x, -.16, 0), .008, n=5, mat='tissu', col='#a8804e')) for i, (x, c) in enumerate(zip(np.linspace(-l / 2 + .2, l / 2 - .2, 7), ('#5d7350', '#8a4a4a', '#6a7a4a', '#7a5a7a', '#5d7350', '#a87a3a', '#6a7a4a')))]; return F
@meuble(None, portee=30.)
def marmite(): F = Forme(); F.tour((0, .3, 0), [(.0, 0), (.15, .02), (.2, .12), (.19, .24), (.21, .26)], 16, 'metal', '#3a3646'); F.tube([(-.19, .54, 0), (0, .78, 0), (.19, .54, 0)], .01, 5, 'metal', '#5f5b70'); F.cyl((0, .78, 0), (0, 1.2, 0), .008, n=5, mat='metal', col='#5f5b70'); F.cyl((0, .5, 0), (0, .51, 0), .18, n=14, mat='uni', col='#b8743a'); return F
P('raquettes', (-2.6, 1.75, -Z + .1), 0); P('skis', (-1.5, 0, -Z + .12), 0); P('guirlande_herbes', (-3.4, H - .16, 1.8), 90); P('guirlande_herbes', (0, H - .16, -2.2), 90); P('marmite', (-X + .62, 0, -.4), 90); P('cadre', (-4., 1.8, -Z + .1), 0, img='lune', l=.5, h=.6); P('decalque', (.6, .007, 1.9), (-90, 0, 12), l=1.9, h=1.3, img='tapis_rond'); P('tabouret', (-3.7, 0, .9), h=.42); P('pile_livres', (-1.2, 0, 2.2), 30); P('caisse', (4.5, 0, -1.7), 88, t=.5); P('conserve', (4.5, .5, -1.7)); P('conserve', (4.4, .5, -1.5), 40)
# ── le coin du réveil : un matelas, un anneau scellé, une chaîne ──
@meuble('propre')
def paillasse(): F = Forme(); coussin(F, (0, .1, 0), (.86, .2, 1.8), 'tissu', '#6a6a86', .3, 6); coussin(F, (0, .24, -.62), (.6, .14, .36), 'tissu', '#b9b3c6', .5, 5); coussin(F, (.06, .22, .3), (.84, .06, .9), 'tissu', '#8a4a4a', .3, 5); F.solide((0, .1, 0), (.86, .22, 1.8)); return F
@meuble(None, portee=30.)
def anneau_chaine():
    F = Forme(); F.boite((0, .02, 0), (.2, .04, .2), 'metal', '#5f5b70', .01); F.tube([(math.cos(a) * .07, .1 + math.sin(a) * .07, 0) for a in np.linspace(0, 6.283, 13)], .014, 6, 'metal', '#8f8a9e')
    for i in range(16): t = i / 15; c = np.array([.1 + t * .95, .02, .28 * math.sin(t * 5)]); a = 90 * (i % 2); F.tube([c + np.array([math.cos(q) * .05, math.sin(q) * .026 * (1 if a else .3), math.sin(q) * .026 * (.3 if a else 1)]) for q in np.linspace(0, 6.283, 9)], .009, 5, 'metal', '#8f8a9e')
    return F
P('paillasse', (.2, 0, 2.7), 90 + 8); P('anneau_chaine', (.9, 0, 1.6), 150)
# ── dehors : la neige, le lac tout en bas ──
m.z = 1; F = m.fixe; F.quad((-14, -.5, -4.1), (14, -.5, -4.1), (14, -.9, -16), (-14, -.9, -16), 'neige', NEIGE) if False else m.terrain(-14, -16, 14, -4.1, lambda x, z: -.5 + .1 * np.sin(np.asarray(x, float)) + .1 * np.asarray(z, float) * .3, pas=1.4, dens=3, solide=False); [P('sapin_neige', (x, -1.2, z), i * 50, h=5.4, graine=i % 3) for i, (x, z) in enumerate(((-1.5, -9), (.4, -12), (5.2, -8.6), (7, -12)))]
# ── lumières ──
m.lampe((-X + .75, .6, -.4), '#ff8a3e', 3.4, 'chaud', r=.18, halo=.5); m.lampe((-X + .75, .4, -.4), '#ff5a2a', 1.1, 'braise', r=.18, halo=.35); m.lampe((2.2, 1.2, -1.85), '#ffc87a', 1.9, 'chaud', r=.08, halo=.4); m.lampe((4.4, 1.27, -3.5), '#ffc87a', 1.2, 'chaud', r=.08, halo=.3); [m.lampe((-X + .36, 1.62, z), '#ffb45a', .5, 'chaud', r=.03, halo=.16) for z in (-1.1, .3)]
m.lampe((0, 0, 0), '#93aaff', 5.5, 'lune', 'soleil', r=.02, dir=(-.12, -.62, .77)); m.lampe((2.1, 1.7, -3.6), '#8fa6ff', .5, 'lune', r=.4); m.lampe((4.2, 2.6, .8), '#c9d8ff', 2.2, 'eveil', 'spot', dir=(.5, -.75, .1), cone=70, r=.1); m.lampe((4.2, 2.3, 1.9), '#c9d8ff', .8, 'eveil', r=.2)
for n in ('conserve', 'grenade'): P.cle(n, _nom=n)
P.cle('fusil', _nom='fusil_main')
R = m.repere; R('depart', (.2, 0, 1.7), 200); R('menu', (0, 0, 0), 270); R('reveil', (.1, .2, 2.6), 180); R('feu', (-3.4, 0, -.4), 270); R('table', (1.7, 0, -.7), 180); R('fenetre', (2.1, 0, -3.2), 180); R('etabli', (3.6, 0, 1.9), 90); R('porte', (3.02, 0, 3.1), 0); R('chien', (-3.9, .12, -2.6), 60); R('fauteuil', (-2.5, 0, -1.9), 40); R('centre', (.4, 0, .4), 270); R('armes', (3.9, 0, -.5), 90)
m.cuire(apercu='apercu' in sys.argv)
