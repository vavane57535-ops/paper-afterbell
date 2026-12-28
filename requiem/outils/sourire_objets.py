"""Trousse du chapitre « Le Sourire » : objets mobiles communs à la forêt, au laboratoire et à l'école (chargés par le script dans n'importe quel lieu)."""
import sys; from mobilier import *
m = Monde('sourire_objets', 6, couches=('normal',), volume=(2., 1.5)); P = Mobilier(m); m.zone('a', (-6, 0, -6), (6, 3, 6)); m.sol(-6, -6, 6, 6, 0, 'lino', '#8a8a92'); m.plafond(-6, -6, 6, 6, 3.); [m.mur(a, b, 3.) for a, b in (((-6, 6), (-6, -6)), ((-6, -6), (6, -6)), ((6, -6), (6, 6)), ((6, 6), (-6, 6)))]; m.lampe((0, 2.7, 0), force=2.)
E_, NO = 'encre', '#0b0812'
@meuble(None)
def flaque(graine=0):
    """Matière noire au sol, rayon 1 environ (échelle libre)."""
    q = np.random.default_rng(graine); F = Forme(); n = 26; R0 = [1 + .13 * math.sin(i / n * 6.283 * 3 + graine) + q.uniform(-.1, .12) for i in range(n)]; V = [(0, .05, 0)] + [(math.cos(i / n * 6.283) * R0[i] * k, y, math.sin(i / n * 6.283) * R0[i] * k) for k, y in ((.55, .045), (.86, .03), (1., .002)) for i in range(n)]; T_ = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for a in range(2):
        for i in range(n): p, q_, r, s = 1 + a * n + i, 1 + a * n + (i + 1) % n, 1 + (a + 1) * n + i, 1 + (a + 1) * n + (i + 1) % n; T_ += [(p, q_, s), (p, s, r)]
    F.mail(V, T_, E_, NO); [F.boule((math.cos(a) * r, .03, math.sin(a) * r), (b, b * .7, b), 8, E_, '#120d1c') for a, r, b in ((.6, .3, .1), (2.4, .5, .07), (4.2, .42, .12), (5.4, .66, .06))]; return F
@meuble(None)
def masque_triangle():
    """Triangle blanc du Sourire, à poser devant un visage ou au loin dans la brume."""
    F = Forme(); v = lambda k, z: [(-.5 * k, -.42 * k, z), (.5 * k, -.42 * k, z), (0, .5 * k, z)]; F.mail(v(1., 0), [(0, 1, 2)], 'uni', '#ffffff', False, lueur=1.); F.mail(v(1., -.02), [(0, 2, 1)], 'uni', '#ffffff', False, lueur=1.); return F
@meuble(None)
def torche(allume=1):
    F = Forme(); F.cyl((0, 0, 0), (0, .62, 0), .024, .032, 8, 'bois', '#6d4a3a'); F.cyl((0, .56, 0), (0, .74, 0), .05, .06, 10, 'tissu', '#3a2a2a'); 
    if allume: F.boule((0, .84, 0), (.08, .13, .08), 9, 'uni', '#ff8a3a', lueur=1., bruit=.3); F.boule((0, .9, 0), (.045, .13, .045), 8, 'uni', '#ffe08a', lueur=1.)
    return F
@meuble(None)
def seringue(): F = Forme(); F.cyl((0, .03, -.09), (0, .03, .07), .022, n=12, mat='plastique', col='#bfe6f0', lueur=.3); F.cyl((0, .03, -.05), (0, .03, .05), .018, n=10, mat='uni', col='#7a5cff', lueur=.8); F.cyl((0, .03, .07), (0, .03, .17), .003, n=5, mat='metal', col=METAL); F.cyl((0, .03, -.09), (0, .03, -.17), .008, n=7, mat='metal', col=METAL); F.cyl((0, .03, -.17), (0, .03, -.18), .024, n=12, mat='plastique', col='#e6e2ee'); F.cyl((0, .03, -.09), (0, .03, -.1), .034, n=12, mat='plastique', col='#e6e2ee'); return F
@meuble()
def mallette(col='#4a6a5a'): F = Forme(); F.boite((0, .12, 0), (.52, .24, .34), 'metal_peint', col, .03); F.tube([(-.1, .24, 0), (-.1, .31, 0), (.1, .31, 0), (.1, .24, 0)], .014, 7, 'metal', METAL); F.boite((0, .13, .172), (.16, .05, .01), 'uni', '#f2f4f6', .002); F.boite((0, .13, .174), (.05, .16, .01), 'uni', '#f2f4f6', .002); return F
@meuble(None)
def bidon(col='#3f8fd0'): F = Forme(); F.boite((0, .17, 0), (.24, .32, .15), 'plastique', col, .04); F.cyl((.06, .33, 0), (.06, .39, 0), .028, n=10, mat='plastique', col='#e6e2ee'); F.tube([(-.08, .33, 0), (-.08, .38, 0), (.01, .38, 0), (.01, .33, 0)], .014, 6, 'plastique', col); F.boite((0, .16, .077), (.16, .16, .004), 'uni', '#f2f4f6', .001); [F.boite((0, .16, .081), t, 'uni', '#3f8fd0', .001) for t in ((.1, .03, .002), (.03, .1, .002))]; return F
@meuble('propre')
def haut_parleur():
    """Pavillon d'alerte sur un mât."""
    F = Forme(); F.cyl((0, 0, 0), (0, 2.5, 0), .05, .04, 8, 'metal_peint', '#5a6270'); F.boite((0, 1.15, .07), (.26, .36, .12), 'metal_peint', '#3f4854', .012); F.cyl((.05, 1.24, .13), (.05, 1.24, .15), .022, n=9, mat='uni', col='#ff5a4a', lueur=.9); F.cyl((-.05, 1.08, .13), (-.05, 1.08, .17), .035, n=10, mat='plastique', col='#c2303e')
    for s in (-1, 1): F.cyl((0, 2.4, s * .06), (0, 2.46, s * .22), .05, .06, 10, 'metal_peint', '#8a93a0'); F.cyl((0, 2.46, s * .22), (0, 2.56, s * .62), .07, .3, 16, 'metal_peint', '#a7afba', bouts=False); F.cyl((0, 2.555, s * .6), (0, 2.47, s * .26), .28, .06, 14, 'uni', '#2a2536', bouts=False)
    F.solide((0, 1.2, 0), (.2, 2.4, .2)); return F
@meuble()
def congere(): F = Forme(); F.boule((0, .06, 0), (.75, .38, .62), 14, 'neige', '#e2e6f4', bruit=.16, graine=2); [F.boule((x, .4 - abs(x) * .3, z), .11, 9, 'neige', '#f2f4fc') for x, z in ((-.18, .12), (.05, .18), (.2, -.02), (0, -.12), (.03, .05))]; F.boule((.03, .52, .06), .1, 9, 'neige', '#f2f4fc'); return F
@meuble('propre')
def pic_roche(graine=0): F = Forme(); q = np.random.default_rng(graine); [F.cyl((x, -.3, z), (x + dx, L, z + dz), r, .03, 7, 'roche', ('#6d6a7c', '#5a5768', '#7f7b90')[i % 3]) for i, (x, z, dx, dz, L, r) in enumerate((q.uniform(-.35, .35), q.uniform(-.35, .35), q.uniform(-.4, .4), q.uniform(-.4, .4), q.uniform(1.1, 2.5), q.uniform(.16, .3)) for _ in range(6))]; F.solide((0, .8, 0), (1., 1.6, 1.)); return F
@meuble('propre')
def poutre_brulee(graine=0): F = Forme(); q = np.random.default_rng(graine); [F.boite((q.uniform(-.5, .5), .16 + i * .16, q.uniform(-.4, .4)), (q.uniform(1.6, 3.), .2, .22), 'bois', ('#4a3830', '#5d4638', '#3a2c2a')[i % 3], .02, (0, q.uniform(-50, 50), q.uniform(-9, 9)), bois=0) for i in range(5)]; F.solide((0, .4, 0), (2., .8, 1.)); return F
@meuble(None)
def hache_aiden(): F = Forme(); F.cyl((0, 0, 0), (0, 1.1, 0), .026, .03, 8, 'bois', '#7a5644'); F.prisme([(-.02, .86), (.24, .78), (.3, .98), (.24, 1.14), (-.02, 1.04)], .04, 'metal', '#a9b2c0', 'z'); F.boite((-.07, .95, .02), (.12, .14, .05), 'metal', '#7a8492', .01); return F
@meuble(None)
def fusil_encre(): F = Forme(); F.boite((0, 0, -.2), (.05, .13, .4), 'bois', '#6d4a3a', .015, (12, 0, 0)); F.boite((0, .04, .1), (.06, .1, .3), 'metal_peint', '#3a3f4c', .01); F.cyl((0, .06, .2), (0, .06, .95), .02, n=9, mat='metal', col='#5a6270'); F.cyl((0, -.03, .16), (0, -.03, .5), .035, n=10, mat='plastique', col=NO); F.boule((0, .06, .97), .035, 8, E_, NO); return F
@meuble(None)
def collet(): F = Forme(); F.tube([(math.cos(a) * .55, .03 + .01 * math.sin(a * 3), math.sin(a) * .55) for a in np.linspace(0, 6.6, 34)], .018, 6, 'tissu', '#b08a5a'); F.tube([(.55, .04, 0), (.8, .3, .1), (.9, 1.6, .15), (.7, 5., .1)], .016, 6, 'tissu', '#b08a5a'); return F
@meuble(None)
def piege_ours(ferme=0):
    F = Forme(); F.cyl((0, .02, 0), (0, .05, 0), .13, n=14, mat='metal', col='#5a6270')
    for s in (-1, 1):
        an = 62 if ferme else 8; 
        with F.la((0, .04, 0), (-s * an, 0, 0)):
            P_ = [(math.cos(a) * .36, 0, s * math.sin(a) * .36) for a in np.linspace(0, math.pi, 13)]; F.tube(P_, .02, 6, 'metal', '#7a8492'); [F.cyl(P_[i], (P_[i][0] * .9, .1, P_[i][2] * .9), .018, .002, 5, 'metal', '#a9b2c0') for i in range(1, 12)]
    F.tube([(.13, .03, 0), (.5, .02, .2), (.9, .02, .1)], .014, 5, 'metal', '#5a6270'); return F
@meuble(None)
def trefle(): F = Forme(); [F.boule((math.cos(a) * .05, .16, math.sin(a) * .05), (.045, .008, .045), 9, 'feuille', '#4fae6a') for a in (.4, 1.97, 3.54, 5.1)]; F.tube([(0, .16, 0), (.01, .08, 0), (0, 0, .01)], .006, 5, 'feuille', '#3f8a54'); return F
@meuble(None)
def sac_craie(): F = Forme(); F.boule((0, .15, 0), (.17, .17, .14), 10, 'tissu', '#d9d2c4', bruit=.12); F.cyl((0, .28, 0), (0, .36, 0), .05, .09, 9, 'tissu', '#d9d2c4'); F.tube([(math.cos(a) * .056, .3, math.sin(a) * .056) for a in np.linspace(0, 6.283, 13)], .01, 5, 'tissu', '#7a5c8a'); [F.cyl((x, .02, .2 + z), (x + .08, .02, .22 + z), .012, n=7, mat='uni', col=c) for x, z, c in ((-.1, 0, '#ffffff'), (.04, .04, '#ffd9a8'), (0, -.04, '#c9e2ff'))]; return F
@meuble(None)
def lame(): F = Forme(); F.prisme([(-.03, 0), (.03, 0), (.03, .26), (0, .36), (-.03, .3)], .012, 'metal', '#c9d2de', 'z'); F.boite((0, -.01, .006), (.12, .025, .04), 'metal', '#7a6a4a', .006); F.cyl((0, -.14, .006), (0, -.02, .006), .02, n=8, mat='cuir', col='#4a2f3a'); return F
@meuble('propre')
def barricade():
    F = Forme(); F.boite((-.5, .38, 0), (1.2, .06, .7), 'bois', '#8f7466', .012, (0, 0, 80)); F.boite((.35, .45, .1), (.9, .9, .4), 'bois', '#7a5f54', .02, (0, 12, 4), bois=1); F.boite((-.1, 1.05, 0), (1.5, .08, .6), 'bois', '#9a7d6c', .012, (6, 4, -9), bois=0); [F.cyl((x, .1, .3), (x + .2, 1.5, .1), .03, n=7, mat='bois', col='#6d5348') for x in (-.7, .1, .6)]; [F.boite((x, y, -.2), (.3, .22, .08), 'papier', c, .006, (0, 8, a)) for x, y, a, c in ((-.3, 1.2, 10, '#6b4a5e'), (.1, 1.22, -6, '#3f4d6e'), (.4, 1.15, 14, '#4d6b55'))]; F.solide((0, .7, 0), (1.7, 1.4, .6)); return F
@meuble('propre')
def rocher_tombe(graine=0): F = Forme(); F.boule((0, 0, 0), (.62, .5, .56), 12, 'roche', '#6d6a76', bruit=.34, graine=graine); return F
@meuble(None)
def cercle_lumiere():
    F = Forme(); n = 40
    for r0, r1, c, l in ((.93, 1., '#ffd23a', 1.), (.60, .62, '#ffd23a', .8)):
        V = [(math.cos(i / n * 6.283) * r, .03, math.sin(i / n * 6.283) * r) for r in (r0, r1) for i in range(n)]; F.mail(V, [t for i in range(n) for t in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))], 'uni', c, lueur=l)
    return F
for i in range(3): P.cle('flaque', _nom=f'flaque{i}', graine=i)
P.cle('pieu_encre', _nom='pieu', h=2.4, graine=4); P.cle('torche', _nom='torche'); P.cle('torche', _nom='torche_eteinte', allume=0); P.cle('piege_ours', _nom='piege_ours'); P.cle('piege_ours', _nom='piege_ours_ferme', ferme=1); [P.cle('pic_roche', _nom=f'pic_roche{i}', graine=i) for i in range(2)]; [P.cle('poutre_brulee', _nom=f'poutre_brulee{i}', graine=i) for i in range(2)]; [P.cle('rocher_tombe', _nom=f'rocher_tombe{i}', graine=i) for i in range(2)]; [P.cle('decalque', _nom=f'dess{i}', img=f'dessin{i}', l=.6, h=.75) for i in range(6)]; P.cle('decalque', _nom='fleche_encre', img='fleche', l=1., h=.5); P.cle('decalque', _nom='main_encre', img='main', l=.5); P.cle('decalque', _nom='griffes_encre', img='griffes', l=1.)
[P.cle(n, _nom=n) for n in ('masque_triangle', 'seringue', 'mallette', 'bidon', 'haut_parleur', 'congere', 'hache_aiden', 'fusil_encre', 'collet', 'trefle', 'sac_craie', 'lame', 'barricade', 'cercle_lumiere', 'porte_casier')]
m.repere('depart', (0, 0, 0), 0); m.cuire(apercu='apercu' in sys.argv)
