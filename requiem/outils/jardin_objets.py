"""Trousse du chapitre « La chute d'Alice » : objets mobiles chargés par le script dans l'école et le cabaret."""
import sys; from mobilier import *
m = Monde('jardin_objets', 6, couches=('normal',), volume=(2., 1.5)); P = Mobilier(m); m.zone('a', (-6, 0, -6), (6, 3, 6)); m.sol(-6, -6, 6, 6, 0, 'lino', '#8a8a92'); m.plafond(-6, -6, 6, 6, 3.); [m.mur(a, b, 3.) for a, b in (((-6, 6), (-6, -6)), ((-6, -6), (6, -6)), ((6, -6), (6, 6)), ((6, 6), (-6, 6)))]; m.lampe((0, 2.7, 0), force=2.)
@meuble(None, portee=60.)
def fauteuil_roulant():
    """Fauteuil roulant : assise à 0,5 m, dossier vers -z, poignées à 0,95 m, avance vers +z."""
    F = Forme(); T = '#3a4a78'; F.boite((0, .5, 0), (.46, .06, .44), 'tissu', T, .02); F.boite((0, .78, -.23), (.46, .54, .05), 'tissu', T, .02)
    for s in (-1, 1):
        F.tube([(math.cos(a) * .3, .31 + math.sin(a) * .3, 0) for a in np.linspace(0, 2 * math.pi, 25)] if False else [(s * .29, .31 + math.sin(a) * .3, -.08 + math.cos(a) * .3) for a in np.linspace(0, 2 * math.pi, 25)], .02, 6, 'plastique', '#1d1b26', bouts=False); F.tube([(s * .33, .31 + math.sin(a) * .25, -.08 + math.cos(a) * .25) for a in np.linspace(0, 2 * math.pi, 21)], .009, 5, 'metal', '#c9c5d3', bouts=False)
        [F.tube([(s * .29, .31, -.08), (s * .29, .31 + math.sin(a) * .29, -.08 + math.cos(a) * .29)], .005, 4, 'metal', '#8a879a') for a in np.arange(0, 6.2, .785)]; F.cyl((s * .25, .31, -.08), (s * .32, .31, -.08), .035, n=10, mat='metal', col='#8a879a')
        F.cyl((s * .19, .09, .32), (s * .24, .09, .32), .09, n=12, mat='plastique', col='#1d1b26'); F.tube([(s * .22, .1, .32), (s * .23, .46, .24), (s * .23, .5, -.22), (s * .23, 1., -.25), (s * .23, .98, -.4)], .014, 6, 'metal', '#c9c5d3'); F.tube([(s * .24, .52, .2), (s * .25, .72, .16), (s * .25, .72, -.2)], .014, 6, 'metal', '#c9c5d3'); F.boite((s * .25, .74, -.02), (.05, .035, .3), 'plastique', '#1d1b26', .01); F.tube([(s * .16, .48, .24), (s * .14, .14, .44)], .011, 5, 'metal', '#c9c5d3'); F.boite((s * .13, .12, .46), (.15, .02, .16), 'plastique', '#1d1b26', .005)
    return F
@meuble(None, portee=60.)
def pendentif():
    """Le pendentif de Miller : une goutte de verre où tient une flamme bleue."""
    F = Forme(); F.boule((0, 0, 0), (.05, .065, .03), 10, 'uni', '#5aa8ff', lueur=1.); F.boule((0, -.01, .01), (.022, .036, .026), 8, 'uni', '#eaf6ff', lueur=1.); F.tube([(math.cos(a) * .06, math.sin(a) * .078, 0) for a in np.linspace(0, 2 * math.pi, 17)], .009, 5, 'metal', '#c9c5d3', bouts=False); return F
@meuble('propre', portee=110.)
def camion(col='#4d5a4a'):
    F = Forme(); F.boite((0, 1.1, 2.5), (2.2, 1.5, 1.7), 'metal_peint', col, .08); F.boite((0, 2.05, 2.3), (2.1, .7, 1.2), 'metal_peint', nuance(col, .92), .08); F.boite((0, 2.1, 2.92), (1.8, .5, .06), 'glace', '#1a1e30', .01, (-8, 0, 0)); F.boite((0, .8, -.9), (2.3, .3, 5.), 'metal_peint', nuance(col, .7), .03)
    F.mail([(math.cos(a) * 1.18, 1. + (math.sin(a) * 1.5 if 0 < i < 8 else 0), z) for z in (-3.35, 1.45) for i, a in enumerate(np.linspace(0, math.pi, 9))], [t for i in range(8) for t in ((i, i + 1, i + 10), (i, i + 10, i + 9))], 'tissu', '#6a6e58', lisse=True); F.boite((0, 1.6, 1.44), (2.2, 1.6, .04), 'tissu', '#55593f', 0)
    [(F.cyl((s * .95, .5, z), (s * 1.2, .5, z), .5, n=14, mat='plastique', col='#1d1b26'), F.cyl((s * 1.2, .5, z), (s * 1.23, .5, z), .22, n=10, mat='metal', col='#8a879a')) for s in (-1, 1) for z in (2.5, -1., -2.4)]; [F.boite((s * .8, 1.2, 3.37), (.3, .24, .05), 'uni', '#fff4d8', .02, lueur=.9) for s in (-1, 1)]; F.boite((0, .55, 3.4), (2.2, .24, .16), 'metal', '#3a3848', .03); F.solide((0, 1.2, -.3), (2.3, 2.4, 7.)); return F
@meuble(None, portee=140.)
def lame_noire(h=3.4, r=.34):
    """Pique d'Alice : haute lame torsadée, arête rouge."""
    F = Forme(); F.tube([(0, -.4, 0), (.06, h * .35, .03), (-.05, h * .7, -.02), (.02, h, 0)], [r, r * .8, r * .42, .004], 6, 'encre', '#120a18'); [F.tube([(math.cos(a) * r * .9, 0, math.sin(a) * r * .9), (math.cos(a + .5) * r * .72 + .05, h * .4, math.sin(a + .5) * r * .72), (0, h * .98, 0)], [.035, .028, .003], 4, 'uni', '#ff2a44', lueur=.8) for a in (0, 2.1, 4.2)]; return F
@meuble(None, portee=60.)
def prothese(jambe=0):
    F = Forme(); c = '#c9ccd8'; L = .62 if jambe else .5; F.tube([(0, 0, 0), (.02, L * .5, .02), (0, L, 0)], [.05, .042, .062], 9, 'metal', c); F.boule((.02, L * .5, .02), .056, 9, 'metal', '#5a6078'); F.cyl((0, L, 0), (0, L + .06, 0), .07, n=10, mat='plastique', col='#2a2d3f'); (F.boite((.0, -.02, .06), (.09, .05, .22), 'metal', c, .02) if jambe else [F.tube([(x, 0, 0), (x * 1.5, -.08, .02), (x * 1.3, -.14, .05)], .012, 5, 'metal', c) for x in (-.03, -.01, .012, .033)]); return F
@meuble('propre', portee=80.)
def marchepied(l=2.6):
    """Trois marches de scène de 25 cm, montent vers +z, le haut à 0,75 m ; l'origine au pied."""
    F = Forme(); [(F.boite((0, .125 + k * .25 - k * .125, .2 + k * .36), (l, .25 * (k + 1), .36), 'bois', nuance('#4a1f34', 1 - .06 * k), .015), F.boite((0, .25 * (k + 1) + .006, .2 + k * .36), (l - .3, .014, .35), 'moquette', '#7a2338', .004), F.boite((0, .25 * (k + 1) - .02, .02 + k * .36), (l + .02, .05, .03), 'metal', '#c99a4a', .006)) for k in range(3)]; return F
P.cle('fauteuil_roulant', _nom='fauteuil_roulant'); P.cle('pendentif', _nom='pendentif'); P.cle('camion', _nom='camion'); P.cle('prothese', _nom='prothese'); P.cle('prothese', _nom='prothese_jambe', jambe=1); P.cle('lame_noire', _nom='lame_noire'); P.cle('marchepied', _nom='marchepied')
m.repere('depart', (0, 0, 0), 0); m.cuire(apercu='apercu' in sys.argv)
