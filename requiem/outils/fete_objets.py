"""Trousse des chapitres « Lysia piratée » et « Le bal d'Halloween » : objets mobiles chargés par le script dans n'importe quel lieu."""
import sys; from mobilier import *
m = Monde('fete_objets', 6, couches=('normal',), volume=(2., 1.5)); P = Mobilier(m); m.zone('a', (-6, 0, -6), (6, 3, 6)); m.sol(-6, -6, 6, 6, 0, 'lino', '#8a8a92'); m.plafond(-6, -6, 6, 6, 3.); [m.mur(a, b, 3.) for a, b in (((-6, 6), (-6, -6)), ((-6, -6), (6, -6)), ((6, -6), (6, 6)), ((6, 6), (-6, 6)))]; m.lampe((0, 2.7, 0), force=2.)
VERT, PL = '#7df0c4', '#2a2838'
@meuble(None)
def telecommande():
    """Télécommande bricolée de Shawn, posée à plat, antenne vers +z."""
    F = Forme(); F.boite((0, .02, 0), (.09, .034, .19), 'plastique', PL, .01); F.boite((0, .039, .03), (.066, .004, .06), 'uni', VERT, .001, lueur=.8); F.cyl((0, .036, -.045), (0, .052, -.045), .024, n=14, mat='plastique', col='#e23b4a', lueur=.55); [F.boite((x, .039, z), (.016, .008, .016), 'plastique', '#8d86a0', .002) for x in (-.026, .026) for z in (-.01, -.075)]; F.cyl((.032, .025, .09), (.05, .03, .27), .004, .003, 6, 'metal', METAL); F.boule((.05, .03, .272), .008, 7, 'plastique', '#e23b4a', lueur=.9); return F
@meuble(None)
def drone_casse():
    """Débris du drone : coque ouverte, deux bras tordus, hélices, vis."""
    F = Forme(); q = np.random.default_rng(4)
    with F.la((0, .03, 0), (0, 24, 9)): F.boite((0, .02, 0), (.2, .05, .15), 'plastique', '#d9d4e4', .014); F.boite((.03, .05, .01), (.1, .012, .09), 'plastique', '#3f8f6a', .002); [F.boite((x, .06, z), (.02, .012, .014), 'plastique', '#17121f', .002) for x, z in ((0, 0), (.05, .02), (.03, -.02))]; F.cyl((.11, .02, 0), (.14, .02, 0), .024, n=12, mat='plastique', col='#17121f'); F.cyl((.139, .02, 0), (.142, .02, 0), .013, n=10, mat='uni', col='#e23b4a', lueur=.9)
    for x, z, a in ((-.2, .1, 30), (.18, -.16, 200)):
        with F.la((x, .02, z), (0, a, 6)): F.tube([(-.08, 0, 0), (0, .02, 0), (.09, -.004, .02)], .009, 6, 'plastique', '#d9d4e4'); F.cyl((.09, -.01, .02), (.09, .03, .02), .018, n=10, mat='metal', col='#5a6078'); F.boite((.09, .034, .02), (.15, .004, .018), 'plastique', '#4a4560', .001, (0, 40, 0))
    F.boite((-.02, .008, .22), (.14, .004, .017), 'plastique', '#4a4560', .001, (0, -33, 4)); [F.cyl((x, .004, z), (x + .004, .012, z), .005, n=6, mat='metal', col=METAL) for x, z in q.uniform(-.27, .27, (9, 2))]; F.tube([(.05, .04, .06), (.11, .07, .12), (.16, .01, .13), (.23, .01, .2)], .003, 5, 'plastique', '#e23b4a'); F.tube([(0, .04, .06), (.02, .08, .14), (-.06, .01, .17)], .003, 5, 'plastique', '#5a8ae0'); return F
@meuble(None)
def portable():
    """Ordinateur portable de Shawn, écran allumé côté +z."""
    F = Forme(); F.boite((0, .011, .02), (.36, .02, .25), 'plastique', PL, .006); [F.boite((-.14 + i * .031, .023, -.05 + j * .034), (.025, .006, .026), 'plastique', '#5a5470', .002) for i in range(10) for j in range(4)]
    with F.la((0, .02, -.1), (-16, 0, 0)): F.boite((0, .125, -.008), (.36, .25, .012), 'plastique', PL, .006); F.boite((0, .13, 0), (.325, .205, .004), 'uni', '#12302a', .001, lueur=.5); [F.boite((-.14 + w / 2, .21 - i * .022, .003), (w, .008, .002), 'uni', c, .0005, lueur=1.) for i, (w, c) in enumerate(((.16, VERT), (.23, VERT), (.09, '#efe9f4'), (.2, VERT), (.26, VERT), (.12, '#ff6a7a'), (.18, VERT), (.07, '#efe9f4')))]
    F.boule((.13, .13, -.115), .001, 4, 'uni', VERT); return F
@meuble()
def borne():
    """Borne de recharge murale (dos au mur, face +z), haute de 1,2 m."""
    F = Forme(); F.boite((0, .62, .07), (.34, 1.24, .14), 'metal_peint', '#d9d4e4', .02); F.boite((0, .98, .144), (.24, .26, .01), 'plastique', PL, .004); F.boite((0, 1.0, .15), (.19, .15, .004), 'uni', '#133028', .001, lueur=.4); F.prisme([(-.03, .94), (.012, 1.0), (-.006, 1.0), (.03, 1.07), (-.012, 1.01), (.006, 1.01)], .006, 'uni', '#ffd35a', 'z', lueur=1.) if hasattr(F, 'prisme') else None
    F.cyl((-.05, .74, .14), (-.05, .74, .152), .035, n=14, mat='plastique', col='#17121f'); F.cyl((.07, .74, .14), (.07, .74, .152), .035, n=14, mat='plastique', col='#17121f'); F.tube([(.07, .74, .15), (.1, .6, .2), (.02, .42, .19), (-.09, .5, .18), (-.12, .64, .16)], .011, 7, 'plastique', '#ff9b45'); F.boite((0, .1, .142), (.28, .08, .006), 'metal', METAL, .001); return F
@meuble(None)
def trousse_soin(): F = Forme(); F.boite((0, .13, 0), (.4, .24, .24), 'tissu', '#c2303e', .04); F.boite((0, .15, .123), (.12, .035, .006), 'uni', '#f6f3fa', .001); F.boite((0, .15, .1235), (.035, .12, .006), 'uni', '#f6f3fa', .001); F.tube([(-.09, .25, 0), (-.08, .32, 0), (.08, .32, 0), (.09, .25, 0)], .013, 7, 'cuir', '#3a2a35'); [F.cyl((-.13 + i * .05, .25, .05), (-.13 + i * .05, .3, .06), .017, n=10, mat='tissu', col='#f6f3fa') for i in range(3)]; return F
@meuble(None)
def feuille_perso():
    """La feuille de Simon, remplie de son écriture."""
    F = Forme(); q = np.random.default_rng(2); F.boite((0, .003, 0), (.21, .003, .297), 'papier', '#f6f1e4', .0005); [F.boite((-.085 + w / 2 + q.uniform(0, .006), .0052, -.125 + i * .021), (w, .0008, .004), 'uni', '#3a3f8a' if i else '#c2303e', .0002) for i, w in enumerate(q.uniform(.09, .165, 12))]; return F
@meuble(None)
def cle_usb(): F = Forme(); F.boite((0, 0, 0), (.022, .012, .05), 'plastique', '#1f7a5c', .004); F.boite((0, 0, .034), (.015, .006, .02), 'metal', METAL, .001); F.boule((0, .007, -.012), .004, 7, 'uni', VERT, lueur=1.); return F
@meuble('propre')
def carton_fete():
    """Carton de décorations pour le bal : fanions qui débordent, petite citrouille, étoile."""
    F = Forme(); F.boite((0, .19, 0), (.56, .38, .42), 'papier', '#b08a64', .006, sauf='y+'); [F.boite((x, .4, z), t, 'papier', '#b8946c', .003, r) for x, z, t, r in ((-.36, 0, (.2, .01, .42), (0, 0, 24)), (.36, 0, (.2, .01, .42), (0, 0, -24)), (0, .28, (.56, .01, .18), (24, 0, 0)))]
    for i in range(9): a = i * .7; F.prisme([(-.06, 0), (.06, 0), (0, -.15)], .004, 'tissu', ('#ff9b45', '#8a5ac2', '#2b1a3a')[i % 3], 'z') if False else F.mail([(-.24 + i * .058, .41 + .02 * math.sin(a), .1 + .1 * math.sin(a)), (-.18 + i * .058, .41, .1 + .1 * math.sin(a + .5)), (-.21 + i * .058, .26 + .1 * (i % 2), .23)], [(0, 1, 2), (0, 2, 1)], 'tissu', ('#ff9b45', '#8a5ac2', '#2b1a3a')[i % 3], False)
    F.boule((-.1, .42, -.06), (.13, .11, .13), 12, 'uni', '#d9702a'); F.cyl((-.1, .52, -.06), (-.08, .58, -.05), .016, .01, 6, 'ecorce', '#4f6a3a'); F.boule((.14, .4, -.02), (.1, .1, .1), 10, 'uni', '#efe6f6', lueur=.15); F.solide((0, .22, 0), (.56, .44, .42)); return F
@meuble('propre')
def brancard():
    F = Forme(); F.boite((0, .74, 0), (.62, .08, 1.9), 'tissu', '#dfe6ee', .03); F.boite((0, .8, -.72), (.46, .1, .32), 'tissu', '#f6f3fa', .04); [F.cyl((x, .68, -.98), (x, .68, .98), .016, n=8, mat='metal', col=METAL) for x in (-.29, .29)]
    for s in (-1, 1): F.cyl((s * .27, .68, -.6), (s * -.2, .1, .5), .014, n=7, mat='metal', col=METAL); F.cyl((s * .27, .68, .6), (s * -.2, .1, -.5), .014, n=7, mat='metal', col=METAL); [F.cyl((s * .25 - .015, .06, z), (s * .25 + .015, .06, z), .06, n=12, mat='plastique', col='#17121f') for z in (-.55, .55)]
    F.solide((0, .45, 0), (.62, .9, 1.9)); return F
@meuble(None)
def engrenage(n=11, r=.09, col='#b9c0d2'): F = Forme(); F.cyl((0, 0, 0), (0, .02, 0), r, n=22, mat='metal', col=col); [F.boite((math.cos(a) * r, .01, math.sin(a) * r), (.026, .02, .02), 'metal', col, .002, (0, -math.degrees(a), 0)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]; F.cyl((0, -.004, 0), (0, .028, 0), r * .28, n=12, mat='metal', col='#5a6078'); return F
@meuble(None)
def fusil_pompe(): F = Forme(); F.boite((0, -.05, -.24), (.042, .11, .3), 'bois', '#8a4f34', .016, (-14, 0, 0)); F.boite((0, -.075, -.385), (.046, .14, .03), 'plastique', '#17121f', .008, (-14, 0, 0)); F.boite((0, .01, .04), (.05, .085, .3), 'metal_peint', '#2f3140', .01); F.cyl((0, .03, .16), (0, .03, .74), .017, n=12, mat='metal', col='#767d92'); F.cyl((0, -.012, .16), (0, -.012, .62), .016, n=10, mat='metal', col='#565c70'); F.cyl((0, -.012, .3), (0, -.012, .48), .031, n=12, mat='bois', col='#8a4f34'); F.cyl((0, .03, .735), (0, .03, .75), .021, n=12, mat='metal', col='#3a3f4c'); F.boite((0, -.055, .02), (.012, .05, .07), 'metal', '#3a3f4c', .004); F.boule((0, .052, .72), .006, 6, 'uni', '#ff6a8a', lueur=.4); [F.cyl((.03, .012, z), (.03, .042, z), .009, n=8, mat='uni', col='#c2303e') for z in (-.05, -.022, .006)]; return F
@meuble(None)
def chapeau_sorciere(): F = Forme(); F.cyl((0, 0, 0), (0, .02, 0), .34, n=22, mat='tissu', col='#2b1a3a'); F.cyl((0, .015, 0), (.03, .24, -.02), .19, .09, 16, 'tissu', '#2b1a3a'); F.cyl((.03, .24, -.02), (.13, .38, -.05), .09, .012, 12, 'tissu', '#2b1a3a'); F.cyl((0, .02, 0), (0, .06, 0), .192, n=18, mat='tissu', col='#ff9b45'); return F
@meuble(None)
def chapeau_citrouille(): F = Forme(); [F.boule((math.cos(a) * .07, .1, math.sin(a) * .07), (.11, .12, .11), 9, 'uni', '#d9702a') for a in np.arange(0, 6.2, 1.047)]; F.cyl((0, .19, 0), (.03, .28, .01), .024, .014, 7, 'ecorce', '#4f6a3a'); return F
@meuble(None)
def cornes(): F = Forme(); [F.tube([(s * .13, 0, 0), (s * .17, .09, .01), (s * .15, .19, .04)], .026, 8, 'uni', '#c2303e') for s in (1, -1)]; F.tube([(-.15, 0, 0), (0, .05, 0), (.15, 0, 0)], .012, 6, 'plastique', '#17121f'); return F
@meuble(None)
def cape_vampire():
    """Cape ouverte, col montant, à poser derrière les épaules (origine : la nuque)."""
    F = Forme(); n = 9; X = np.linspace(-1, 1, n); V = [(x * w, y, z - .05 * (1 - x * x) - .02 * math.cos(x * 12)) for y, w, z in ((.1, .16, .02), (0, .18, -.05), (-.3, .3, -.14), (-.72, .42, -.2)) for x in X]; T = [t for j in range(3) for i in range(n - 1) for a in (j * n + i,) for t in ((a, a + 1, a + n + 1), (a, a + n + 1, a + n))]; F.mail(V, T, 'velours', '#7a1a2c'); F.mail([(x, y, z - .012) for x, y, z in V], [(a, c, b) for a, b, c in T], 'velours', '#17121f'); return F
@meuble(None)
def masque_blanc():
    """Le masque de Locky : bois peint, deux fentes."""
    F = Forme(); F.boule((0, 0, 0), (.15, .19, .05), 14, 'bois', '#efe9f4'); [F.boite((x, .03, .045), (.06, .014, .02), 'uni', '#17121f', 0, (0, 0, -s * 10)) for x, s in ((-.055, 1), (.055, -1))]; F.tube([(-.13, .02, -.01), (-.2, .0, -.1)], .006, 5, 'tissu', '#6a5a7a'); F.tube([(.13, .02, -.01), (.2, .0, -.1)], .006, 5, 'tissu', '#6a5a7a'); return F
[P.cle(n, _nom=n) for n in ('chapeau_sorciere', 'chapeau_citrouille', 'cornes', 'cape_vampire', 'masque_blanc')]
[P.cle(n, _nom=n) for n in ('telecommande', 'drone_casse', 'portable', 'borne', 'trousse_soin', 'feuille_perso', 'cle_usb', 'carton_fete', 'brancard', 'engrenage', 'fusil_pompe')]
P.cle('citrouille', _nom='citrouille'); P.cle('fanions', l=3.4, _nom='fanions_fete'); P.cle('guirlande', l=3.4, n=12, cols='#ff9b45,#c98aff,#ffb45a', _nom='guirlande_fete'); P.cle('table', l=1.6, prof=.75, _nom='table_ninja')
m.repere('depart', (0, 0, 0), 0); m.cuire(apercu='apercu' in sys.argv)
