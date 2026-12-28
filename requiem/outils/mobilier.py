"""Mobilier commun à tous les lieux. Usage :
  from mobilier import *; P = Mobilier(m); P('canape', (x, 0, z), 90, col='#6a4a78')
Chaque fonction ci-dessous fabrique une Forme posée au sol, devant = +Z, origine au centre de la base (sauf mention). Les options changent l'objet ; un objet identique n'est fabriqué qu'une fois."""
from decor import *
import inspect
BOIS, BOIS2, METAL, SOMBRE, CLAIR = '#8f7466', '#5f4a4c', '#8a859c', '#2a2536', '#d8d1e0'
F_ = {}
def meuble(solide='boite', ombre=True, double=False, portee=60.):
    def d(f): F_[f.__name__] = (f, solide, ombre, double, portee); return f
    return d
class Mobilier:
    def __init__(s, m): s.m = m; s.vu = {}
    def cle(s, nom, _nom=None, **o):
        """Déclare l'objet (sans le poser) et rend son nom : pour les objets mobiles du jeu (portes, caisses…)."""
        k = (nom, _nom, tuple(sorted(o.items())))
        if k not in s.vu: f, so, om, db, po = F_[nom]; n = _nom if _nom else nom if nom not in s.m.objets else f'{nom}_{sum(1 for q in s.vu if q[0] == nom)}'; s.m.objet(n, f(**o), o_sol(so), om, db, po); s.vu[k] = n; s.m.objets[n]['garde'] = _nom is not None
        return s.vu[k]
    def __call__(s, nom, p, r=0., e=1., teinte='#ffffff', solide=True, zone=None, **o): return s.m.pose(s.cle(nom, **o), p, r, e, teinte, solide, zone)
o_sol = lambda s: s
# ── aides de forme ──
def coussin(F, c, t, mat='tissu', col='#6a5a7c', gonfle=.35, n=5, r=None):
    """Volume rembourré : boîte arrondie."""
    t = np.asarray(t, float) / 2; g = np.linspace(-1, 1, n + 1); V, T = [], []; k = 0
    for a in range(3):
        for sg in (-1, 1):
            u, v = np.meshgrid(g, g, indexing='ij'); q = np.zeros((n + 1, n + 1, 3)); q[..., a] = sg; q[..., (a + 1) % 3] = u; q[..., (a + 2) % 3] = v; q = q.reshape(-1, 3); V.append(q)
            for i in range(n):
                for j in range(n): a0, b0, c0, d0 = k + i * (n + 1) + j, k + (i + 1) * (n + 1) + j, k + (i + 1) * (n + 1) + j + 1, k + i * (n + 1) + j + 1; T += [(a0, b0, c0), (a0, c0, d0)] if sg > 0 else [(a0, c0, b0), (a0, d0, c0)]
            k += (n + 1) ** 2
    V = np.concatenate(V); l = (np.abs(V) ** 5).sum(1) ** .2; d = V / l[:, None]; V = V * (1 - gonfle) + d * gonfle * 1.02; _, ix = np.unique(np.round(V, 4), axis=0, return_index=True)
    vv = V * t; nn = d ** 5 / np.maximum(t, 1e-6); nn = np.sign(d) * np.abs(d) ** 4 / t; nn /= np.linalg.norm(nn, axis=1, keepdims=True); a = np.abs(nn).argmax(1); u = np.where(a[:, None] == 0, vv[:, [2, 1]], np.where(a[:, None] == 1, vv[:, [0, 2]], vv[:, [0, 1]]))
    with F.la(c, r): F.brut(vv, nn, u, T, mat, col)
    return F
def pieds(F, l, p, h, r=.018, mat='bois', col=BOIS2, bas=.75, ecart=0): [F.cyl((x * (1 + ecart), 0, z * (1 + ecart)), (x, h, z), r * bas, r, n=8, mat=mat, col=col) for x in (-l / 2, l / 2) for z in (-p / 2, p / 2)]
def bte(F, *a, **k): return F.boite(*a, **k)
# ── école ──
@meuble()
def bureau_eleve(col='#b79f8f'):
    F = Forme(); F.boite((0, .735, 0), (.7, .03, .5), 'bois', col, .008, bois=0); F.boite((0, .64, .02), (.6, .13, .4), 'metal_peint', '#5d5670', .006); [F.cyl((x, 0, z), (x, .72, z), .014, n=8, mat='metal', col=METAL) for x in (-.31, .31) for z in (-.2, .2)]; [F.cyl((x, .1, -.2), (x, .1, .2), .011, n=6, mat='metal', col=METAL) for x in (-.31, .31)]; F.affiche((-.2, .7525, .14), (.02, .7525, .17), (.05, .7525, -.12), (-.17, .7525, -.15), 'dessin5'); F.cyl((.14, .756, .1), (.27, .756, .02), .005, n=6, mat='uni', col='#c2303e'); return F
@meuble()
def chaise_ecole(col='#a8907f'):
    F = Forme(); F.boite((0, .44, 0), (.4, .025, .4), 'bois', col, .008); F.boite((0, .74, -.19), (.38, .2, .02), 'bois', col, .008, (-8, 0, 0)); [F.cyl((x, 0, .18), (x, .43, .17), .011, n=8, mat='metal', col=METAL) for x in (-.17, .17)]; [F.tube([(x, 0, -.2), (x, .42, -.17), (x, .84, -.2)], .011, 8, 'metal', METAL) for x in (-.17, .17)]; return F
@meuble()
def bureau_prof(col=BOIS):
    F = Forme(); F.boite((0, .755, 0), (1.5, .04, .7), 'bois', col, .01, bois=0); F.boite((0, .42, .3), (1.42, .6, .03), 'bois', nuance(col, .85), .008, bois=0); [F.boite((x, .38, 0), (.36, .7, .62), 'bois', nuance(col, .8), .01) for x in (-.54, .54)]; [(F.boite((x, .2 + i * .2, -.32), (.3, .17, .02), 'bois', col, .008, bois=0), F.boule((x, .2 + i * .2, -.34), .014, 8, 'metal', '#c9b98a')) for x in (-.54, .54) for i in range(3)]; return F
@meuble()
def tableau_noir(l=3.2, h=1.2, img=''):
    """Accroché : origine au centre du tableau, dos au mur."""
    F = Forme(); F.boite((0, 0, 0), (l, h, .04), 'bois', '#5d4f5a', .01); F.boite((0, 0, .015), (l - .12, h - .12, .03), 'uni', '#23202b', .004); img and F.panneau_image((0, 0, .032), min(l - .14, (h - .14) * 2.7), h - .14, img); F.boite((0, -h / 2, .06), (l - .2, .03, .1), 'bois', '#5d4f5a', .006); [F.cyl((x, -h / 2 + .022, .06), (x + .06, -h / 2 + .022, .065), .007, n=6, col=c) for x, c in ((-.5, '#ffffff'), (-.35, '#f0b7bd'), (.4, '#a9d6e6'))]; F.boite((.7, -h / 2 + .04, .06), (.13, .045, .05), 'tissu', '#4d4660', .008); return F
@meuble()
def casier(col='#8a84a0', num=0):
    F = Forme(); F.boite((0, .95, 0), (.4, 1.9, .45), 'metal_peint', col, .012); F.boite((0, .97, .228), (.36, 1.78, .012), 'metal_peint', nuance(col, 1.13), .006); [F.boite((0, 1.6 - i * .05, .236), (.2, .012, .006), 'uni', SOMBRE, .002) for i in range(4)]; F.boite((.13, 1., .245), (.03, .12, .02), 'metal', '#c9c5d3', .004)
    if num == 1: F.panneau_image((-.02, 1.2, .236), .13, .16, 'dessin0', (0, 0, 6))
    if num == 2: F.panneau_image((.03, 1.25, .236), .15, .115, 'photo', (0, 0, -4)); F.panneau_image((-.06, .9, .236), .11, .14, 'dessin2', (0, 0, 8))
    if num == 3: F.boite((0, .97, .24), (.34, 1.7, .01), 'metal_peint', nuance(col, .9), .004, (2, 14, 0))
    return F
@meuble()
def porte_casier(col='#8a84a0'):
    """Porte seule (pour un casier ouvert) ; origine au bas du côté gonds."""
    F = Forme(); F.boite((.18, .97, 0), (.36, 1.78, .014), 'metal_peint', nuance(col, 1.13), .005); [F.boite((.18, 1.6 - i * .05, .008), (.2, .012, .006), 'uni', SOMBRE, .002) for i in range(4)]; return F
@meuble()
def casier_vide(col='#8a84a0'):
    """Casier sans porte, creux : pour s'y cacher."""
    F = Forme(); c = nuance(col, .5); F.boite((0, .95, -.21), (.5, 1.9, .03), 'metal_peint', c, .006); [F.boite((x, .95, 0), (.03, 1.9, .46), 'metal_peint', col, .006) for x in (-.24, .24)]; F.boite((0, 1.89, 0), (.5, .03, .46), 'metal_peint', col, .006); F.boite((0, .03, 0), (.5, .06, .46), 'metal_peint', col, .006); F.boite((0, 1.6, 0), (.45, .02, .4), 'metal_peint', c, .004); return F
@meuble()
def banc(l=1.4, col=BOIS): F = Forme(); [F.boite((0, .44, z), (l, .035, .1), 'bois', col, .008, bois=0) for z in (-.12, 0, .12)]; [F.boite((x, .21, 0), (.05, .42, .3), 'metal_peint', SOMBRE, .008) for x in (-l / 2 + .15, l / 2 - .15)]; return F
@meuble(None, False)
def neon(l=1.24): F = Forme(); F.boite((0, 0, 0), (l, .06, .2), 'metal_peint', '#cfcad8', .01); F.boite((0, -.035, 0), (l - .08, .02, .12), 'uni', '#ffffff', .004, lueur=1.); return F
@meuble(None, False)
def plafonnier(col='#fff2d8'): F = Forme(); F.tour((0, -.1, 0), [(0, 0), (.13, .012), (.17, .06), (.16, .1)], 16, 'uni', col, 1.); F.cyl((0, -.01, 0), (0, .02, 0), .19, n=16, mat='metal_peint', col=METAL); return F
@meuble(None, False)
def suspension(h=.8, col='#6d4a5c'): F = Forme(); F.cyl((0, -h, 0), (0, 0, 0), .006, n=5, col=SOMBRE); F.tour((0, -h - .22, 0), [(.2, 0), (.19, .02), (.07, .2), (.02, .24)], 16, 'metal_peint', col); F.tour((0, -h - .21, 0), [(.0, .15), (.18, .02)], 16, 'metal_peint', '#efe6d2'); F.boule((0, -h - .15, 0), .05, 10, 'uni', '#fff0cf', 1.); return F
@meuble(None, False)
def applique(col='#e8c79a'): F = Forme(); F.boite((0, 0, .02), (.09, .2, .04), 'metal', '#8d7a66', .01); F.tour((0, -.02, .11), [(.05, 0), (.085, .16)], 12, 'tissu', col, .8); return F
@meuble()
def distributeur():
    F = Forme(); F.boite((0, .92, 0), (.9, 1.84, .75), 'metal_peint', '#7a3b56', .02); F.boite((-.1, 1.1, .38), (.58, 1.15, .02), 'uni', '#1c1826', .006); g = np.random.default_rng(3)
    for i in range(5): F.boite((-.1, .62 + i * .22, .3), (.56, .015, .16), 'metal', METAL, .003); [F.boite((-.32 + j * .11, .69 + i * .22, .33), (.07, .12, .05), 'papier', ('#c2303e', '#e2bd3f', '#4a8ac2', '#8fbf6a', '#d98ac2')[g.integers(5)], .01, lueur=.12) for j in range(5) if g.random() > .15]
    F.boite((-.1, 1.1, .392), (.57, 1.13, .004), VERRE, '#cfd8ff', .001); F.boite((.31, 1.2, .385), (.16, .5, .02), 'metal_peint', '#4a2438', .006); F.boite((.31, 1.36, .397), (.11, .06, .006), 'uni', '#8ff0c0', .002, lueur=.8); F.boite((-.1, .3, .385), (.5, .16, .02), 'uni', '#120e18', .006); return F
@meuble()
def poubelle(col='#5a5468'): F = Forme(); F.tour((0, 0, 0), [(.14, 0), (.17, .42), (.18, .42), (.18, .45), (.155, .45), (.13, .06), (0, .06)], 14, 'metal_peint', col); F.boule((.03, .4, .02), .06, 6, 'papier', '#e6e0ea', bruit=.3); F.boule((-.05, .42, -.03), .05, 6, 'papier', '#d9d3c6', bruit=.3); return F
@meuble(None)
def extincteur(): F = Forme(); F.tour((0, 0, .1), [(0, 0), (.06, 0), (.065, .02), (.065, .36), (.03, .42), (.02, .45)], 12, 'metal_peint', '#c2303e'); F.boite((0, .47, .1), (.03, .05, .09), 'metal', SOMBRE, .005); F.tube([(0, .46, .12), (.07, .44, .13), (.085, .3, .11), (.075, .12, .11)], .009, 6, 'plastique', SOMBRE); return F
@meuble(None)
def radiateur(l=1.): F = Forme(); n = int(l / .08); [F.boite((-l / 2 + .04 + i * .08, .38, .07), (.06, .56, .1), 'metal_peint', '#cfc8d6', .02) for i in range(n)]; F.boite((0, .62, .07), (l, .04, .06), 'metal_peint', '#cfc8d6', .01); F.cyl((l / 2, .14, .07), (l / 2 + .08, .14, .07), .012, n=8, mat='metal', col=METAL); return F
@meuble(None, False)
def affiche(img='courir', l=.5, h=0.): h = h or l * 1.3; F = Forme(); F.panneau_image((0, 0, .006), l, h, img); [F.boite((x, y, .008), (.05, .02, .003), 'papier', '#e6dcb0', .001, (0, 0, a)) for x, y, a in ((-l * .46, h * .47, 40), (l * .46, h * .47, -40))]; return F
@meuble(None, False)
def cadre(img='photo', l=.5, h=.4, col=BOIS2): F = Forme(); F.panneau_image((0, 0, .012), l, h, img); [F.boite(c, t, 'bois', col, .006) for c, t in (((0, h / 2, .012), (l + .06, .04, .03)), ((0, -h / 2, .012), (l + .06, .04, .03)), ((-l / 2, 0, .012), (.04, h, .03)), ((l / 2, 0, .012), (.04, h, .03)))]; return F
@meuble(None, False)
def decalque(img='encre0', l=1., h=0.): F = Forme(); F.panneau_image((0, 0, .004), l, h or l, img); return F  # tourner (-90,0,0) pour le sol
@meuble(None, False)
def enseigne(img='sortie', l=.5, h=.19, lueur=.6, double=False): F = Forme(); F.boite((0, 0, 0), (l + .03, h + .03, .05), 'metal_peint', SOMBRE, .006); F.panneau_image((0, 0, .027), l, h, img, None, lueur); double and F.panneau_image((0, 0, -.027), l, h, img, 180, lueur); return F
@meuble(None)
def horloge(): F = Forme(); F.cyl((0, 0, 0), (0, 0, .05), .17, n=20, mat='plastique', col=SOMBRE); an = np.linspace(0, 2 * np.pi, 21); F.panneau_image((0, 0, .053), .235, .235, 'horloge'); return F
@meuble('propre')
def porte(col='#7a6a86', vitre=0, l=.95, num=''):
    """Battant mobile : origine au gond, s'étend vers +X. Nom à donner dans S.porte(...)."""
    F = Forme(); F.boite((l / 2, 1.05, 0), (l - .02, 2.08, .045), 'bois', col, .008, bois=1)
    for sg in (1, -1):
        if vitre: F.boite((l / 2, 1.55, sg * .022), (l * .5, .62, .012), 'bois', nuance(col, .7), .004); F.boite((l / 2, 1.55, sg * .028), (l * .42, .54, .006), 'uni', '#1a1c2c', .002); F.boite((l / 2, 1.55, sg * .032), (l * .42, .54, .003), VERRE, '#cfd8ff', .001)
        else: F.boite((l / 2, 1.55, sg * .024), (l * .66, .72, .008), 'bois', nuance(col, 1.08), .004)
        F.boite((l / 2, .56, sg * .024), (l * .66, .74, .008), 'bois', nuance(col, 1.08), .004); F.boite((l - .1, 1.02, sg * .028), (.05, .18, .012), 'metal', '#b9a98a', .004); F.tube([(l - .1, 1.04, sg * .03), (l - .1, 1.04, sg * .07), (l - .2, 1.04, sg * .075)], .01, 8, 'metal', '#c9b98a')
        num and F.panneau_image((l / 2, 1.55 if not vitre else 1.92, sg * .036 if vitre else sg * .032), .2, .135, 'n' + str(num), None if sg > 0 else 180)
    return F
@meuble('propre')
def porte_metal(col='#5d6478', l=1.): F = Forme(); F.boite((l / 2, 1.05, 0), (l - .02, 2.08, .06), 'metal_peint', col, .01); [(F.boite((l / 2, y, sg * .032), (l * .8, .05, .01), 'metal', METAL, .004), ) for sg in (1, -1) for y in (.25, 1.05, 1.85)]; [F.boite((l * .55, 1.05, sg * .06), (l * .7, .05, .04), 'metal', '#a33a3a', .01) for sg in (1, -1)]; [F.boite((l / 2, 1.6, sg * .034), (.3, .2, .006), 'uni', '#11131d', .002) for sg in (1, -1)]; return F
@meuble(None)
def cadre_porte(l=.95, h=2.12, col='#5a4c66', ep=.18):
    """Encadrement : origine au milieu du passage, au sol."""
    F = Forme(); [F.boite((x, h / 2, 0), (.09, h, ep + .04), 'bois', col, .01, bois=1) for x in (-l / 2 - .045, l / 2 + .045)]; F.boite((0, h + .045, 0), (l + .18, .09, ep + .04), 'bois', col, .01, bois=0); return F
@meuble(None, False)
def fenetre(l=2., h=1.6, nx=2, ny=2, col='#d5cedf', ep=.1, vitre='#aebcf0'):
    """Origine au centre de l'ouverture."""
    F = Forme(); [F.boite((x, 0, 0), (.05, h, ep), 'bois', col, .008, bois=1) for x in np.linspace(-l / 2 + .025, l / 2 - .025, nx + 1)]; [F.boite((0, y, 0), (l, .05, ep), 'bois', col, .008, bois=0) for y in np.linspace(-h / 2 + .025, h / 2 - .025, ny + 1)]; F.boite((0, 0, 0), (l - .05, h - .05, .008), VERRE, vitre, .001); F.boite((0, -h / 2 - .03, .1), (l + .12, .04, .2), 'bois', col, .01, bois=0); return F
@meuble(None)
def rideau(l=1.1, h=2.2, col='#5a3a5e', ouvert=1.):
    """Origine en haut, au centre."""
    F = Forme(); n = 26; x = np.linspace(-l / 2, l / 2, n); z = .05 * np.sin(x * 34) + .02 * np.sin(x * 13); V, T = [], []
    for j, y in enumerate(np.linspace(0, -h, 7)): k = 1 + .10 * j / 6; V += [(xx * k, y, zz * (.6 + .8 * j / 6)) for xx, zz in zip(x, z)]
    for j in range(6):
        for i in range(n - 1): a = j * n + i; T += [(a, a + n, a + n + 1), (a, a + n + 1, a + 1)]
    F.mail(V, T, 'velours', col, souple=0); F.cyl((-l * .56, .02, 0), (l * .56, .02, 0), .014, n=8, mat='metal', col='#b9a07a'); return F
# ── salon, chambre ──
@meuble()
def canape(l=2., col='#6d4a6e', dos=1):
    F = Forme(); n = max(1, round((l - .3) / .75)); w = (l - .34) / n; coussin(F, (0, .2, 0), (l, .26, .86), col=nuance(col, .8), gonfle=.3); [coussin(F, (-l / 2 + .17 + w * (i + .5), .39, .06), (w - .01, .2, .7), col=col, gonfle=.5) for i in range(n)]; dos and [coussin(F, (-l / 2 + .17 + w * (i + .5), .66, -.26), (w - .02, .5, .24), col=col, gonfle=.55, r=(-10, 0, 0)) for i in range(n)]; dos and coussin(F, (0, .5, -.38), (l, .72, .16), col=nuance(col, .85), gonfle=.4); [coussin(F, (x, .42, 0), (.2, .44, .86), col=nuance(col, .92), gonfle=.5) for x in (-l / 2 + .08, l / 2 - .08)]; coussin(F, (-l / 2 + .36, .62, .06), (.4, .38, .15), col='#d9b48a', gonfle=.8, r=(-22, 24, 8)); [F.cyl((x, 0, z), (x, .08, z), .025, n=8, mat='bois', col=BOIS2) for x in (-l / 2 + .1, l / 2 - .1) for z in (-.34, .34)]; return F
@meuble()
def fauteuil(col='#7a4a4a'): F = Forme(); coussin(F, (0, .2, 0), (.9, .26, .84), col=nuance(col, .8), gonfle=.35); coussin(F, (0, .39, .06), (.56, .2, .66), col=col, gonfle=.5); coussin(F, (0, .72, -.3), (.62, .72, .24), col=col, gonfle=.6, r=(-10, 0, 0)); [coussin(F, (x, .42, .02), (.19, .42, .82), col=nuance(col, .9), gonfle=.55) for x in (-.37, .37)]; [F.cyl((x, 0, z), (x, .08, z), .025, n=8, mat='bois', col=BOIS2) for x in (-.34, .34) for z in (-.32, .32)]; return F
@meuble()
def pouf(col='#c98a5a'): F = Forme(); coussin(F, (0, .2, 0), (.56, .4, .56), col=col, gonfle=.8); return F
@meuble()
def table_basse(l=1.3, prof=.7, col=BOIS): F = Forme(); F.boite((0, .38, 0), (l, .05, prof), 'bois', col, .014, bois=0); F.boite((0, .14, 0), (l - .2, .025, prof - .16), 'bois', nuance(col, .85), .006, bois=0); pieds(F, l - .14, prof - .14, .36, .026, col=nuance(col, .7), ecart=.03); F.boite((l * .22, .42, .06), (.26, .035, .19), 'papier', '#5a4a8a', .006, 14); F.boite((l * .22, .452, .06), (.23, .03, .17), 'papier', '#a85a5a', .006, -5); mug(F, (-l * .2, .405, -.05)); return F
def mug(F, prof, col='#e6dfee'): F.tour(prof, [(0, 0), (.036, 0), (.04, .09), (.035, .09), (.032, .015), (0, .015)], 12, 'faience', col); F.tube([(prof[0] + .038, prof[1] + .072, prof[2]), (prof[0] + .068, prof[1] + .06, prof[2]), (prof[0] + .066, prof[1] + .03, prof[2]), (prof[0] + .037, prof[1] + .022, prof[2])], .006, 6, 'faience', col); return F
@meuble()
def table(l=1.6, prof=.85, h=.75, col=BOIS): F = Forme(); F.boite((0, h, 0), (l, .045, prof), 'bois', col, .014, bois=0); F.boite((0, h - .07, 0), (l - .16, .09, prof - .16), 'bois', nuance(col, .8), .006, bois=0); pieds(F, l - .16, prof - .16, h - .03, .032, col=nuance(col, .75)); return F
@meuble()
def table_ronde(ray=.55, h=.74, col=BOIS): F = Forme(); F.tour((0, h - .03, 0), [(0, 0), (ray - .02, 0), (ray, .012), (ray, .03), (ray - .012, .042), (0, .042)], 24, 'bois', col); F.tour((0, 0, 0), [(.26, 0), (.25, .03), (.06, .07), (.045, .4), (.06, h - .04), (.14, h - .02)], 14, 'bois', nuance(col, .7)); return F
@meuble()
def chaise(col=BOIS, assise='#6d4a5c'): F = Forme(); F.boite((0, .44, 0), (.42, .04, .42), 'bois', col, .012); coussin(F, (0, .475, .01), (.38, .05, .36), col=assise, gonfle=.6); [F.cyl((x, 0, .18), (x * .95, .42, .17), .014, .02, n=8, mat='bois', col=col) for x in (-.18, .18)]; [F.tube([(x, 0, -.21), (x, .44, -.18), (x * .95, .95, -.24)], .018, 8, 'bois', col) for x in (-.18, .18)]; [F.boite((0, y, -.2 - (y - .44) * .09), (.33, .05, .02), 'bois', col, .008, (-6, 0, 0), bois=0) for y in (.62, .76, .9)]; return F
@meuble()
def tabouret(h=.7, col='#7a3b46'): F = Forme(); F.tour((0, h - .08, 0), [(0, 0), (.15, 0), (.17, .03), (.165, .07), (.12, .085), (0, .09)], 16, 'cuir', col); F.cyl((0, .02, 0), (0, h - .07, 0), .022, n=10, mat='metal', col=METAL); F.tour((0, 0, 0), [(.2, 0), (.19, .015), (.03, .035)], 16, 'metal', METAL); F.tube([(math.cos(a) * .13, h * .38, math.sin(a) * .13) for a in np.linspace(0, 2 * np.pi, 13)], .009, 6, 'metal', METAL, bouts=False); return F
@meuble()
def lit(l=1., col='#5a4a8a', tete='#6d5348', defait=0):
    F = Forme(); F.boite((0, .24, 0), (l, .12, 2.), 'bois', tete, .012, bois=2); F.boite((0, .5, -1.), (l + .06, 1., .06), 'bois', tete, .014, bois=0); F.boite((0, .32, 1.), (l + .06, .5, .05), 'bois', tete, .014, bois=0); coussin(F, (0, .38, 0), (l - .04, .2, 1.92), col='#e6e0ea', gonfle=.3); coussin(F, (0, .5, -.74), (l * .66, .14, .36), col='#f1ecf4', gonfle=.75, r=(8, 4 if defait else 0, 0)); coussin(F, (0 if not defait else .1, .47, .24), (l + .04, .13, 1.4), col=col, gonfle=.45, r=(0, 7 if defait else 0, 0)); coussin(F, (0, .51, -.38), (l + .05, .09, .22), col='#e6e0ea', gonfle=.6, r=(0, 7 if defait else 0, 0)); return F
@meuble()
def lit_superpose(col='#4a5a8a', col2='#8a4a6a'):
    F = Forme(); b = '#6d5a72'; [F.boite((x, .95, z), (.06, 1.9, .06), 'bois', b, .01, bois=1) for x in (-.48, .48) for z in (-1., 1.)]
    for y, c in ((.32, col), (1.34, col2)): F.boite((0, y, 0), (.96, .08, 2.), 'bois', b, .01, bois=2); coussin(F, (0, y + .12, 0), (.9, .16, 1.9), col='#e6e0ea', gonfle=.3); coussin(F, (0, y + .22, -.74), (.6, .12, .34), col='#f1ecf4', gonfle=.75); coussin(F, (0, y + .2, .24), (.95, .12, 1.36), col=c, gonfle=.45)
    [F.boite((x, 1.66, .1), (.03, .05, 1.7), 'bois', b, .008, bois=2) for x in (-.48, .48)]; [F.cyl((.55, .3 + i * .3, .62), (.55, .3 + i * .3, .95), .015, n=8, mat='bois', col=b) for i in range(5)]; [F.boite((.55, .85, z), (.04, 1.7, .04), 'bois', b, .008, bois=1) for z in (.6, .97)]; return F
@meuble()
def table_nuit(col=BOIS): F = Forme(); F.boite((0, .27, 0), (.42, .5, .36), 'bois', col, .012); F.boite((0, .54, 0), (.46, .03, .4), 'bois', nuance(col, 1.1), .008, bois=0); [(F.boite((0, .16 + i * .22, .185), (.35, .18, .015), 'bois', nuance(col, 1.1), .006, bois=0), F.boule((0, .16 + i * .22, .2), .014, 8, 'metal', '#c9b98a')) for i in range(2)]; return F
@meuble('boite', False)
def lampe_table(col='#e8c79a'): F = Forme(); F.tour((0, 0, 0), [(.07, 0), (.07, .015), (.02, .04), (.028, .12), (.012, .22)], 12, 'faience', '#6d5a86'); F.tour((0, .2, 0), [(.13, 0), (.085, .17)], 14, 'tissu', col, .85); return F
@meuble()
def armoire(l=1.1, col=BOIS): F = Forme(); F.boite((0, 1., 0), (l, 1.96, .56), 'bois', nuance(col, .85), .014, bois=1); [(F.boite((x, 1.03, .285), (l / 2 - .04, 1.8, .02), 'bois', col, .008, bois=1), F.boite((x, 1.03, .297), (l / 2 - .16, 1.62, .01), 'bois', nuance(col, 1.1), .005, bois=1), F.boule((x * .16, 1., .31), .018, 8, 'metal', '#c9b98a')) for x in (-l / 4, l / 4)]; F.boite((0, 2., .01), (l + .06, .06, .62), 'bois', nuance(col, .7), .012, bois=0); return F
@meuble()
def commode(l=1., col=BOIS): F = Forme(); F.boite((0, .42, 0), (l, .78, .46), 'bois', nuance(col, .85), .012, bois=0); F.boite((0, .83, 0), (l + .05, .035, .5), 'bois', col, .01, bois=0); [(F.boite((0, .18 + i * .25, .235), (l - .08, .21, .018), 'bois', nuance(col, 1.08), .006, bois=0), [F.boule((x, .18 + i * .25, .255), .016, 8, 'metal', '#c9b98a') for x in (-l * .25, l * .25)]) for i in range(3)]; return F
@meuble()
def etagere(l=1.2, h=2., n=5, col=BOIS, livres=.85, prof=.3, graine=0):
    F = Forme(); g = np.random.default_rng(graine); [F.boite((x, h / 2, 0), (.03, h, prof), 'bois', col, .006, bois=1) for x in (-l / 2 + .015, l / 2 - .015)]; F.boite((0, h / 2, -prof / 2 + .01), (l - .04, h, .015), 'bois', nuance(col, .6), .003, bois=1)
    for i in range(n + 1): F.boite((0, .06 + (h - .09) * i / n, 0), (l - .04, .03, prof), 'bois', col, .006, bois=0)
    e = (h - .09) / n
    for i in range(n):
        y = .075 + e * i; x = -l / 2 + .05
        while x < l / 2 - .3:
            if g.random() < livres: w = min(g.uniform(.34, .62), l / 2 - .04 - x); H = min(e - .05, .26) * g.uniform(.85, 1.); F.boite((x + w / 2, y + H / 2 - .004, -.02), (w, H, prof * .62), 'papier', '#4a3f56', .003); F.panneau_image((x + w / 2, y + H / 2, -.02 + prof * .315), w, H, f'livres{g.integers(4)}'); x += w + g.uniform(.0, .06)
            else: x += .3; g.random() < .5 and F.tour((x - .15, y, .02), [(.0, 0), (.05, 0), (.065, .09), (.03, .15), (.035, .18)], 10, 'faience', ('#7c5ccf', '#c98a5a', '#5a8a8a')[g.integers(3)])
    return F
@meuble()
def pile_livres(graine=0): F = Forme(); g = np.random.default_rng(graine); y = 0; [(F.boite((g.uniform(-.02, .02), y + .02, g.uniform(-.02, .02)), (g.uniform(.2, .26), .036, g.uniform(.15, .19)), 'papier', ('#6b4a5e', '#3f4d6e', '#7c6a4a', '#7a3b46', '#56457c')[g.integers(5)], .005, g.uniform(-25, 25)), y := y + .037) for _ in range(5)]; return F
@meuble()
def tele(img='', l=.95, lueur=.9): F = Forme(); h = l * .62; F.boite((0, .04, 0), (l * .5, .03, .22), 'plastique', SOMBRE, .008); F.boite((0, .09, 0), (.1, .1, .05), 'plastique', SOMBRE, .006); F.boite((0, .13 + h / 2, 0), (l, h, .06), 'plastique', SOMBRE, .014); F.panneau_image((0, .13 + h / 2, .033), l - .07, h - .07, img, None, lueur) if img else F.boite((0, .13 + h / 2, .03), (l - .07, h - .07, .004), 'plastique', '#0c0a12', .001); return F
@meuble()
def tele_vieille(img='tele', lueur=.9): F = Forme(); F.boite((0, .27, 0), (.66, .52, .5), 'bois', '#6d4a3c', .03, bois=0); F.boite((-.08, .28, .24), (.46, .4, .03), 'plastique', SOMBRE, .02); F.panneau_image((-.08, .28, .258), .4, .33, img, None, lueur) if img else None; [F.cyl((.24, .38 - i * .1, .25), (.24, .38 - i * .1, .275), .024, n=10, mat='plastique', col='#c9b98a') for i in range(2)]; [F.cyl((0, .53, -.05), (x, .85, -.08), .005, n=5, mat='metal', col=METAL) for x in (-.18, .2)]; return F
@meuble()
def meuble_tele(l=1.5, col=BOIS): F = Forme(); F.boite((0, .26, 0), (l, .44, .42), 'bois', col, .012, bois=0); [F.boite((x, .26, .215), (l / 2 - .06, .36, .015), 'bois', nuance(col, 1.1), .006, bois=0) for x in (-l / 4, l / 4)]; return F
@meuble()
def ordinateur(img='ecran', lueur=.8): F = Forme(); F.boite((0, .02, -.08), (.22, .02, .16), 'plastique', '#cfc8d6', .006); F.boite((0, .27, -.09), (.5, .36, .05), 'plastique', '#cfc8d6', .014); F.panneau_image((0, .275, -.063), .44, .29, img, None, lueur); F.boite((0, .012, .14), (.42, .02, .14), 'plastique', '#bdb5c8', .006); [F.boite((-.17 + i * .042, .026, .1 + j * .032), (.034, .01, .026), 'plastique', '#efeaf4', .003) for i in range(9) for j in range(3)]; return F
@meuble()
def cheminee(l=1.7, feu=1):
    F = Forme(); c = '#7a6f80'; [F.boite((x, .6, 0), (.3, 1.2, .5), 'pierre', c, .02) for x in (-l / 2 + .15, l / 2 - .15)]; F.boite((0, 1.12, 0), (l, .3, .5), 'pierre', c, .02); F.boite((0, 1.32, .03), (l + .2, .08, .6), 'bois', BOIS2, .014, bois=0); F.boite((0, .04, .1), (l + .1, .08, .7), 'pierre', nuance(c, .8), .02); F.boite((0, .55, -.2), (l - .6, 1., .06), 'brique', '#3a2f38', .006)
    [F.cyl((x, .15 + (i % 2) * .09, z), (x + .55 * k, .16 + (i % 2) * .09, z + .1 * k), .055, n=8, mat='ecorce', col='#4a3636') for i, (x, z, k) in enumerate(((-.3, .0, 1), (.28, .08, -1), (-.24, -.08, 1)))]; feu and [F.boule((x, .24 + q * .3, 0), (.07, q * .5 + .1, .06), 8, 'uni', c_, lueur=.9) for x, q, c_ in ((-.14, .3, '#ff9b3a'), (.02, .5, '#ffd06a'), (.15, .34, '#ff7a2a'))]; return F
@meuble()
def piano(): F = Forme(); c = '#3a2a35'; F.boite((0, .62, -.1), (1.5, 1.24, .42), 'bois', c, .016, bois=0); F.boite((0, .7, .22), (1.5, .08, .34), 'bois', c, .012, bois=0); [F.boite((-.66 + i * .047, .752, .25), (.043, .02, .2), 'plastique', '#f1ecf4', .003) for i in range(29)]; [F.boite((-.637 + i * .047, .768, .2), (.024, .02, .12), 'plastique', '#17121f', .003) for i in range(28) if i % 7 not in (2, 6)]; [F.boite((x, .34, .32), (.08, .66, .08), 'bois', c, .01, bois=1) for x in (-.68, .68)]; F.panneau_image((0, .98, .115), .3, .2, 'dessin5'); return F
@meuble()
def billard(): F = Forme(); F.boite((0, .78, 0), (2.3, .16, 1.3), 'bois', BOIS2, .02, bois=0); F.boite((0, .855, 0), (2.06, .02, 1.06), 'velours', '#2f6b52', .004); [F.boite(c, t, 'velours', '#28584a', .012) for c, t in (((0, .875, .555), (2.06, .045, .06)), ((0, .875, -.555), (2.06, .045, .06)), ((1.055, .875, 0), (.06, .045, 1.06)), ((-1.055, .875, 0), (.06, .045, 1.06)))]; [F.tour((x, 0, z), [(.05, 0), (.06, .1), (.045, .3), (.09, .7)], 12, 'bois', BOIS2) for x in (-.95, .95) for z in (-.45, .45)]; g = np.random.default_rng(2); [F.boule((g.uniform(-.8, .8), .893, g.uniform(-.4, .4)), .028, 10, 'plastique', c) for c in ('#f1ecf4', '#c2303e', '#e2bd3f', '#2f6fc2', '#17121f', '#8a4ab0', '#e8782a')]; F.cyl((-.7, .9, -.3), (.6, .905, .25), .013, .006, 8, 'bois', '#c9a07a'); return F
@meuble()
def plante(h=1., col='#4d6a55', pot='#8a5a4a', graine=0):
    F = Forme(); g = np.random.default_rng(graine); F.tour((0, 0, 0), [(0, 0), (.13, 0), (.17, .26), (.19, .26), (.19, .3), (.16, .3), (.155, .27), (0, .27)], 14, 'faience', pot)
    for i in range(11):
        a = i * 2.4 + g.uniform(-.3, .3); L = h * g.uniform(.5, .95); k = g.uniform(.25, .6); P = [(math.cos(a) * k * L * t ** 1.4, .27 + L * (t - .32 * t * t * (1 + k)), math.sin(a) * k * L * t ** 1.4) for t in np.linspace(0, 1, 6)]; P = np.array(P); F.tube(P[:4], .008, 5, 'feuille', nuance(col, .7)); W = np.array([.0, .05, .085, .09, .06, .0]) * (h ** .5); s = np.array([-math.sin(a), 0, math.cos(a)]); V = np.concatenate([P + s * W[:, None], P + [0, .012, 0], P - s * W[:, None]]); T = []
        for j in range(5):
            for q in (0, 6): T += [(q + j, q + j + 1, q + 7 + j), (q + j, q + 7 + j, q + 6 + j)]
        F.mail(V, T, 'feuille', nuance(col, g.uniform(.8, 1.2)), souple=0); F.mail(V - [0, .002, 0], [t[::-1] for t in T], 'feuille', nuance(col, .65))
    return F
@meuble()
def carton(t=.45, col='#b08a68', ouvert=0):
    F = Forme(); F.boite((0, t * .4, 0), (t, t * .8, t * .8), 'papier', col, .006); F.boite((0, t * .8, 0), (.06, .004, t * .8), 'papier', '#d9c49a', .001); F.boite((0, t * .5, t * .402), (.06, t * .5, .003), 'papier', '#d9c49a', .001)
    if ouvert: [F.boite((x, t * .86, 0), (.01, t * .3, t * .78), 'papier', col, .002, (0, 0, a)) for x, a in ((-t * .58, 40), (t * .58, -40))]
    return F
@meuble()
def caisse(t=.7, col='#8f7058'): F = Forme(); F.boite((0, t / 2, 0), (t - .05, t - .05, t - .05), 'bois', nuance(col, .7), .006, bois=0); [F.boite((x * (t / 2 - .02), t / 2, z * (t / 2 - .02)), (.09, t, .09), 'bois', col, .008, bois=1) for x in (-1, 1) for z in (-1, 1)]; [F.boite((0, y, z * (t / 2 - .012)), (t - .14, .08, .025), 'bois', col, .006, bois=0) for y in (.05, t - .05) for z in (-1, 1)]; [F.boite((x * (t / 2 - .012), y, 0), (.025, .08, t - .14), 'bois', col, .006, bois=2) for y in (.05, t - .05) for x in (-1, 1)]; [F.boite((0, t / 2, z * (t / 2 - .01)), (t * 1.12, .08, .02), 'bois', nuance(col, .9), .006, (0, 0, 42), bois=0) for z in (-1, 1)]; return F
@meuble()
def tonneau(col='#7a5a4a'): F = Forme(); F.tour((0, 0, 0), [(0, 0), (.24, 0), (.29, .2), (.31, .42), (.29, .64), (.24, .84), (.22, .82), (0, .82)], 16, 'bois', col, dur=60); [F.tour((0, y, 0), [(r, 0), (r + .012, .005), (r + .012, .045), (r, .05)], 16, 'metal', '#5a5468') for y, r in ((.1, .27), (.66, .283))]; return F
@meuble()
def baril(col='#4a6a7a'): F = Forme(); F.tour((0, 0, 0), [(0, 0), (.29, 0), (.29, .28), (.305, .3), (.29, .32), (.29, .56), (.305, .58), (.29, .6), (.29, .88), (.275, .88), (.27, .86), (0, .86)], 18, 'metal_peint', col); return F
# ── cuisine, soin, labo ──
@meuble()
def comptoir(l=2., col='#6a5468', prof=.6, h=.92, img=''): F = Forme(); F.boite((0, h / 2 - .02, 0), (l, h - .04, prof), 'bois', col, .014, bois=1); F.boite((0, h, .02), (l + .06, .05, prof + .08), 'bois', nuance(col, 1.5), .014, bois=0); [F.boite((-l / 2 + l / (2 * n_) * (2 * i + 1), h * .5, prof / 2 + .005), (l / n_ - .1, h * .7, .012), 'bois', nuance(col, 1.15), .006, bois=1) for n_ in (max(1, round(l / .65)),) for i in range(n_)]; F.boite((0, .05, prof / 2 + .01), (l, .1, .02), 'bois', nuance(col, .6), .006, bois=0); return F
@meuble()
def frigo(col='#cfd4e0'): F = Forme(); F.boite((0, .92, 0), (.68, 1.82, .66), 'metal_peint', col, .03); F.boite((0, 1.42, .335), (.65, .74, .03), 'metal_peint', nuance(col, 1.05), .02); F.boite((0, .55, .335), (.65, .92, .03), 'metal_peint', nuance(col, 1.05), .02); [F.boite((-.26, y, .37), (.03, .3, .03), 'metal', METAL, .008) for y in (1.3, .82)]; F.panneau_image((.1, 1.5, .352), .16, .2, 'dessin3', (0, 0, 5)); F.panneau_image((-.05, 1.25, .352), .13, .16, 'dessin1', (0, 0, -7)); return F
@meuble()
def cuisiniere(): F = Forme(); F.boite((0, .44, 0), (.62, .88, .6), 'metal_peint', '#cfd4e0', .012); F.boite((0, .9, 0), (.62, .03, .6), 'metal', '#2a2536', .006); [F.tour((x, .915, z), [(.09, 0), (.09, .012), (.02, .014)], 14, 'metal', '#4a4558') for x in (-.15, .15) for z in (-.14, .14)]; F.boite((0, .42, .305), (.5, .44, .02), 'metal_peint', '#1c1826', .01); F.boite((0, .69, .33), (.46, .025, .025), 'metal', METAL, .006); [F.cyl((-.2 + i * .1, .8, .3), (-.2 + i * .1, .8, .33), .018, n=10, mat='plastique', col=SOMBRE) for i in range(5)]; return F
@meuble()
def micro_ondes(): F = Forme(); F.boite((0, .14, 0), (.48, .28, .34), 'metal_peint', '#cfd4e0', .012); F.boite((-.05, .14, .172), (.32, .21, .008), 'uni', '#17121f', .003); F.boite((.18, .19, .174), (.08, .04, .006), 'uni', '#8ff0c0', .002, lueur=.8); return F
@meuble(None)
def lavabo(): F = Forme(); F.boite((0, .82, .2), (.5, .14, .4), 'faience', '#e6e3ee', .04); F.boite((0, .885, .22), (.38, .02, .28), 'faience', '#b9b4c6', .01); F.cyl((0, .1, .12), (0, .78, .16), .06, .09, 12, 'faience', '#e6e3ee'); F.tube([(0, .88, .05), (0, 1.02, .06), (0, 1.03, .16), (0, .98, .19)], .014, 8, 'metal', '#c9c5d3'); return F
@meuble(None, False)
def miroir(l=.5, h=.7): F = Forme(); F.boite((0, 0, 0), (l + .05, h + .05, .03), 'metal', '#8a859c', .006); F.boite((0, 0, .015), (l, h, .008), 'glace', '#d5dcec', .002); return F
@meuble()
def toilette(): F = Forme(); F.tour((0, 0, .08), [(.13, 0), (.12, .1), (.1, .2), (.18, .36), (.2, .4), (.15, .4), (.1, .3), (0, .25)], 16, 'faience', '#e6e3ee'); F.boite((0, .58, -.2), (.4, .4, .18), 'faience', '#e6e3ee', .02); F.boite((0, .42, .06), (.38, .025, .44), 'plastique', '#f1ecf4', .01); return F
@meuble()
def lit_hopital(col='#cfd9e4'): F = Forme(); [F.tube([(x, .1, -.95), (x, .98, -.98), (0, .98, -.98)], .018, 8, 'metal', METAL) for x in (-.42, .42)]; [F.tube([(x, .1, .95), (x, .78, .97), (0, .78, .97)], .018, 8, 'metal', METAL) for x in (-.42, .42)]; F.boite((0, .48, 0), (.88, .05, 1.94), 'metal_peint', '#8a93a6', .01); coussin(F, (0, .58, 0), (.86, .16, 1.9), col='#e6e3ee', gonfle=.3); coussin(F, (0, .7, -.72), (.56, .12, .34), col='#f4f2f8', gonfle=.75); coussin(F, (0, .66, .28), (.9, .1, 1.24), col=col, gonfle=.4); [F.boule((x, .06, z), .055, 10, 'plastique', SOMBRE) for x in (-.42, .42) for z in (-.95, .95)]; return F
@meuble(None)
def perfusion(): F = Forme(); F.cyl((0, .05, 0), (0, 1.8, 0), .012, n=8, mat='metal', col=METAL); [F.cyl((0, .06, 0), (math.cos(a) * .24, .03, math.sin(a) * .24), .012, n=6, mat='metal', col=METAL) for a in np.arange(0, 6.2, 1.257)]; F.tube([(-.12, 1.76, 0), (0, 1.82, 0), (.12, 1.76, 0)], .008, 6, 'metal', METAL); F.boite((.12, 1.6, 0), (.12, .22, .04), 'plastique', '#d5e6f0', .02); F.tube([(.12, 1.49, 0), (.13, 1.2, .05), (.05, .9, .12)], .004, 5, 'plastique', '#e6eef4'); return F
@meuble()
def paravent(col='#a9c2c6'): F = Forme(); [(F.boite((i * .6, .95, .1 * (i % 2)), (.58, 1.4, .02), 'tissu', col, .006, 18 if i % 2 else -18), [F.cyl((i * .6 + x, .05, .1 * (i % 2) + x * (.3 if i % 2 else -.3) * -1), (i * .6 + x, 1.68, .1 * (i % 2) + x * (.3 if i % 2 else -.3) * -1), .012, n=6, mat='metal', col=METAL) for x in (-.28, .28)]) for i in (-1, 0, 1)]; return F
@meuble()
def paillasse(l=2.2, col='#d5dbe4'):
    F = Forme(); F.boite((0, .44, 0), (l, .84, .7), 'metal_peint', nuance(col, .75), .012); F.boite((0, .89, 0), (l + .06, .045, .76), 'faience', '#2f2b3a', .01); [F.boite((-l / 2 + l / 6 * (2 * i + 1), .46, .355), (l / 3 - .06, .7, .015), 'metal_peint', col, .006) for i in range(3)]
    for x, c in ((-l * .32, '#7c5ccf'), (-l * .2, '#4ab0a0'), (l * .05, '#c2607a')): F.tour((x, .912, -.1), [(0, 0), (.06, 0), (.065, .02), (.022, .13), (.022, .19)], 12, VERRE, '#d5e6ff'); F.tour((x, .916, -.1), [(0, 0), (.054, 0), (.058, .02), (.036, .07), (0, .07)], 12, 'uni', c, .35)
    F.boite((l * .3, 1.0, -.05), (.12, .03, .2), 'metal', METAL, .006); F.tube([(l * .3, 1., -.1), (l * .3, 1.24, -.12), (l * .3, 1.28, .0)], .018, 8, 'metal_peint', '#e6e3ee'); F.cyl((l * .3, 1.08, .06), (l * .3, 1.3, -.02), .028, n=10, mat='metal_peint', col='#e6e3ee'); return F
@meuble()
def cuve(col='#7bf0c8', h=2.3, plein=1): F = Forme(); F.tour((0, 0, 0), [(.62, 0), (.62, .28), (.54, .34), (0, .34)], 20, 'metal_peint', '#5a6478'); F.tour((0, h - .3, 0), [(0, 0), (.54, 0), (.62, .06), (.62, .24), (.3, .3), (0, .3)], 20, 'metal_peint', '#5a6478'); F.cyl((0, .34, 0), (0, h - .3, 0), .5, n=20, mat=VERRE, col='#d5fff0', bouts=False); plein and F.cyl((0, .34, 0), (0, h - .5, 0), .44, n=18, mat='uni', col=nuance(col, .4), lueur=.25); [F.tube([(math.cos(a) * .3, h - .02, math.sin(a) * .3), (math.cos(a) * .34, h + .3, math.sin(a) * .34), (math.cos(a) * .3, h + .9, math.sin(a) * .5)], .05, 8, 'plastique', SOMBRE) for a in (0, 2.1, 4.2)]; return F
@meuble()
def armoire_serveur(): F = Forme(); F.boite((0, 1., 0), (.65, 2., .8), 'metal_peint', '#2a2c3c', .014); [F.boite((0, .2 + i * .16, .405), (.56, .13, .012), 'metal_peint', '#3a3d52', .004) for i in range(11)]; g = np.random.default_rng(5); [F.boite((-.22 + j * .05, .2 + i * .16, .414), (.018, .018, .006), 'uni', ('#7bf0a8', '#7bc4ff', '#ff6a6a')[g.integers(3)], .001, lueur=.9) for i in range(11) for j in range(6) if g.random() < .5]; return F
# ── bal, spectacle ──
@meuble(None, False)
def guirlande(l=4., n=10, cols='#ffb45a,#c98aff,#7bf0c8', fleche=.4): F = Forme(); C = cols.split(','); P = [(-l / 2 + l * t, -4 * fleche * t * (1 - t), 0) for t in np.linspace(0, 1, 13)]; F.tube(P, .006, 5, 'plastique', SOMBRE); [F.boule((-l / 2 + l * t, -4 * fleche * t * (1 - t) - .05, 0), (.035, .05, .035), 8, 'uni', C[i % len(C)], lueur=1.) for i, t in enumerate(np.linspace(.04, .96, n))]; return F
@meuble(None, False)
def fanions(l=4., cols='#ff9b45,#2b1a3a,#8a5ac2'): F = Forme(); C = cols.split(','); n = int(l / .24); f = lambda t: (-l / 2 + l * t, -.9 * t * (1 - t) * l * .22, 0); F.tube([f(t) for t in np.linspace(0, 1, 13)], .005, 5, 'tissu', '#efe6f6'); [F.quad(*[np.array(f((i + .5) / n)) + d for d in ((-.09, 0, 0), (0, -.2, .01), (0, -.2, .01), (.09, 0, 0))][:1], *[np.array(f((i + .5) / n)) + d for d in ((-.002, -.2, 0), (.002, -.2, 0), (.09, 0, 0))], 'tissu', C[i % len(C)], double=True) for i in range(n)]; return F
@meuble()
def citrouille(t=.32, lueur=.9): F = Forme(); an = np.linspace(0, 2 * np.pi, 33); V, T = [], []; [V.append((math.sin(p) * math.cos(a) * t * (1 + .09 * abs(math.sin(a * 4))), t * .78 + math.cos(p) * t * .78, math.sin(p) * math.sin(a) * t * (1 + .09 * abs(math.sin(a * 4))))) for p in np.linspace(.02, 3.12, 11) for a in an]; [T.extend([(j * 33 + i, j * 33 + i + 1, (j + 1) * 33 + i + 1), (j * 33 + i, (j + 1) * 33 + i + 1, (j + 1) * 33 + i)]) for j in range(10) for i in range(32)]; F.mail(V, T, 'uni', '#d9702a'); F.tube([(0, t * 1.5, 0), (.02, t * 1.75, .01), (.06, t * 1.9, 0)], .03, 7, 'ecorce', '#5d6a3a'); Z = lambda x, y: (x, y, math.sqrt(max(.01, 1 - (x / t) ** 2 - ((y - t * .78) / (t * .78)) ** 2)) * t * 1.075); [F.quad(Z(x - .055, t * .92), Z(x + .055, t * .92), Z(x + .008, t * 1.16), Z(x - .008, t * 1.16), 'uni', '#ffd06a', lueur=lueur) for x in (-t * .36, t * .36)]; P = [(-.62, .74), (-.36, .52), (-.18, .6), (0, .48), (.18, .6), (.36, .52), (.62, .74), (.36, .4), (0, .32), (-.36, .4)]; [F.quad(Z(P[i][0] * t, P[i][1] * t), Z(P[j][0] * t, P[j][1] * t), Z(P[j2][0] * t, P[j2][1] * t), Z(P[i2][0] * t, P[i2][1] * t), 'uni', '#ffd06a', lueur=lueur) for i, j, j2, i2 in ((9, 8, 2, 1), (8, 7, 5, 4))]; return F
@meuble()
def bougie(n=3): F = Forme(); [(F.cyl((x, 0, z), (x, h, z), .028, n=10, mat='uni', col='#efe6d2'), F.boule((x, h + .035, z), (.012, .03, .012), 8, 'uni', '#ffd06a', lueur=1.)) for x, z, h in ((0, 0, .18), (.08, .03, .11), (-.06, .06, .14), (.02, -.09, .08))[:n]]; return F
@meuble()
def enceinte(h=1.4): F = Forme(); F.boite((0, h / 2, 0), (.6, h, .5), 'plastique', '#1c1826', .016); [(F.cyl((0, y, .25), (0, y, .27), r, n=20, mat='plastique', col='#3a3448'), F.tour((0, 0, 0), [(0, 0)] * 2, 8) if False else None, F.boule((0, y, .262), (r * .5, r * .5, .03), 12, 'plastique', '#4a4458')) for y, r in ((h * .28, .22), (h * .66, .2), (h * .9, .07))]; return F
@meuble('propre')
def gradins(l=6., n=4): F = Forme(); [(F.boite((0, .4 * (i + 1) - .03, -.7 * i), (l, .06, .72), 'bois', '#a58a72', .01, bois=0, decoupe=1.6), F.boite((0, .2 + .4 * i, -.7 * i + .33), (l, .4, .03), 'metal_peint', '#4a4560', .006, decoupe=1.6), F.solide((0, .2 * (i + 1), -.7 * i), (l, .4 * (i + 1), .72))) for i in range(n)]; return F
@meuble(None)
def panier_basket(): F = Forme(); F.boite((0, 3.3, 0), (1.5, .95, .04), 'plastique', '#e6e3ee', .008); F.boite((0, 3.2, .022), (.55, .42, .004), 'uni', '#c2303e', .001); F.boite((0, 3.2, .025), (.47, .34, .004), 'plastique', '#e6e3ee', .001); F.tube([(math.cos(a) * .23, 3., .27 + math.sin(a) * .23) for a in np.linspace(0, 2 * np.pi, 21)], .012, 6, 'metal_peint', '#e8782a', bouts=False); [F.tube([(math.cos(a) * .22, 3., .27 + math.sin(a) * .22), (math.cos(a + .3) * .16, 2.75, .27 + math.sin(a + .3) * .16), (math.cos(a) * .13, 2.55, .27 + math.sin(a) * .13)], .006, 4, 'tissu', '#efe6f6') for a in np.arange(0, 6.2, .52)]; F.tube([(0, 3.3, -.02), (0, 3.4, -.6), (0, 3.4, -.9)], .05, 8, 'metal_peint', '#4a4560'); return F
@meuble()
def matelas(col='#3f6a9a'): F = Forme(); coussin(F, (0, .11, 0), (1.9, .22, 1.1), 'plastique', col, .25); return F
# ── dehors ──
@meuble('propre', portee=120.)
def sapin(h=6., neige=1., col='#33474a', graine=0):
    F = Forme(); g = np.random.default_rng(graine); F.cyl((0, 0, 0), (0, h * .9, 0), .035 * h, .01, 8, 'ecorce', '#4a3a40'); F.solide((0, .9, 0), (.3 + h * .02, 1.8, .3 + h * .02)); n = int(5 + h * .55)
    for i in range(n):
        t = i / (n - 1); y = h * (.17 + .74 * t); R = h * .25 * (1 - t) ** .8 + .13; m = 11; V = [(0, y + h * .13 * (1 - t * .3), 0)]; a0 = g.uniform(0, 6); q = [(math.cos(a0 + j * math.pi / m) * R * (1. if j % 2 == 0 else .70) * g.uniform(.86, 1.1), y - R * (.30 if j % 2 == 0 else .13) + g.uniform(-.04, .04), math.sin(a0 + j * math.pi / m) * R * (1. if j % 2 == 0 else .70)) for j in range(2 * m)]; V += q; V += [(x * .35, y + R * .05, z * .35) for x, _, z in q]; M_ = 2 * m; T = [(0, 1 + (j + 1) % M_, 1 + j) for j in range(M_)] + [t_ for j in range(M_) for t_ in ((1 + j, 1 + (j + 1) % M_, 1 + M_ + (j + 1) % M_), (1 + j, 1 + M_ + (j + 1) % M_, 1 + M_ + j))]
        ca = np.array(coul(col), float) * g.uniform(.85, 1.15); cn = np.array([226, 230, 244.]); C = np.array([cn if neige else ca] + [ca * .8 if j % 2 else (ca * .4 + cn * .6 if neige and g.random() < neige * .75 else ca) for j in range(M_)] + [ca * .5] * M_); F.mail(V, T, 'feuille', C, lisse=False, souple=int(10 + 40 * t))
    return F
@meuble('propre', portee=120.)
def arbre_mort(h=5., graine=0, neige=0):
    F = Forme(); g = np.random.default_rng(graine); F.solide((0, .9, 0), (.36, 1.8, .36))
    def br(p, d, L, r, k):
        P = [np.array(p, float)]; d = np.array(d, float)
        for _ in range(5): d = d + g.normal(0, .16, 3) + [0, .05, 0]; d /= np.linalg.norm(d); P.append(P[-1] + d * L / 5)
        F.tube(P, np.linspace(r, r * .45, 6), max(5, 9 - k * 2), 'ecorce', '#4d4250' if not neige else '#5d5566', souple=min(60, k * 16))
        if k < 3: [br(P[i], d + g.normal(0, .75, 3) + [0, .25, 0], L * g.uniform(.45, .7), r * .5, k + 1) for i in ((3, 4, 5, 5) if k == 0 else (3, 5, 5) if k == 1 else (4, 5))]
    br((0, 0, 0), (0, 1, 0), h * .55, .035 * h, 0); return F
@meuble('propre', portee=120.)
def arbre(h=6., col='#4d6a4a', graine=0): F = Forme(); g = np.random.default_rng(graine); F.solide((0, .9, 0), (.4, 1.8, .4)); F.tube([(0, 0, 0), (.05, h * .2, .02), (-.03, h * .4, 0), (.02, h * .6, .03)], [.045 * h, .032 * h, .028 * h, .015 * h], 9, 'ecorce', '#5a4850'); [F.tube([(0, h * .35, 0), (x * .6, h * .5, z * .6), (x, h * .62, z)], [.02 * h, .014 * h, .006 * h], 6, 'ecorce', '#5a4850') for x, z in ((h * .16, .1), (-h * .15, h * .06), (0, -h * .16))]; [F.boule((math.cos(a) * h * q, h * y, math.sin(a) * h * q), (h * r, h * r * .82, h * r), 11, 'feuille', nuance(col, g.uniform(.82, 1.16)), bruit=.2, graine=i, souple=26) for i, (a, q, y, r) in enumerate(((0, .0, .8, .23), (.4, .19, .68, .17), (2.2, .2, .7, .18), (3.9, .19, .66, .17), (5.2, .17, .78, .15)))]; return F
@meuble(None, portee=45.)
def buisson(t=.7, col='#4a6048', graine=0, neige=0): F = Forme(); g = np.random.default_rng(graine); [F.boule((math.cos(i * 1.6) * t * .4 * (i > 0), t * g.uniform(.32, .5), math.sin(i * 1.6) * t * .4 * (i > 0)), t * g.uniform(.36, .5), 9, 'feuille', nuance(col, g.uniform(.8, 1.2)), bruit=.24, graine=i, souple=16) for i in range(5)]; neige and [F.boule((math.cos(i * 1.6) * t * .36 * (i > 0), t * .66, math.sin(i * 1.6) * t * .36 * (i > 0)), (t * .36, t * .16, t * .36), 8, 'neige', '#e2e6f4', bruit=.2, graine=i) for i in range(4)]; return F
@meuble(None, False, portee=26.)
def herbe(t=.5, col='#5d7350', n=14, graine=0):
    F = Forme(); g = np.random.default_rng(graine)
    for i in range(n): a, r, h, b = g.uniform(0, 6.28), g.uniform(0, t * .5), t * g.uniform(.45, 1.), g.uniform(-.35, .35); x, z = math.cos(a) * r, math.sin(a) * r; s = np.array([math.cos(a * 3), 0, math.sin(a * 3)]) * .016; F.brut([np.array([x, 0, z]) - s, np.array([x, 0, z]) + s, (x + b * t * .4, h, z + b * t * .3)], [(0, 1, 0)] * 3, [(0, 0), (.03, 0), (.015, h)], [(0, 1, 2), (0, 2, 1)], 'feuille', nuance(col, g.uniform(.75, 1.25)), souple=[0, 0, 60])
    return F
@meuble(None, False, portee=26.)
def fleurs(t=.5, cols='#e989b8,#c9a7ff,#ffe08a', n=7, graine=0): F = Forme(); g = np.random.default_rng(graine); C = cols.split(','); [(F.tube([(x, 0, z), (x + .02, h * .6, z), (x, h, z + .02)], .006, 4, 'feuille', '#5d7350', souple=30), F.boule((x, h, z + .02), (.045, .02, .045), 7, 'papier', C[i % len(C)], souple=30), F.boule((x, h + .015, z + .02), .015, 6, 'uni', '#e2bd3f', souple=30)) for i, (x, z, h) in enumerate(zip(g.uniform(-t / 2, t / 2, n), g.uniform(-t / 2, t / 2, n), g.uniform(.2, .42, n)))]; return F
@meuble('maille', portee=90.)
def rocher(t=1., col='#7f7a8c', graine=0, neige=0): F = Forme(); F.boule((0, t * .32, 0), (t * .62, t * .48, t * .5), 13, 'roche', col, bruit=.32, graine=graine); neige and F.boule((0, t * .56, 0), (t * .5, t * .3, t * .42), 11, 'neige', '#e2e6f4', bruit=.25, graine=graine); return F
@meuble()
def souche(col='#6a5560'): F = Forme(); F.tour((0, 0, 0), [(.32, 0), (.24, .1), (.22, .36), (.2, .38), (0, .38)], 12, 'ecorce', col); F.cyl((0, .381, 0), (0, .384, 0), .19, n=12, mat='bois', col='#b0927c'); return F
@meuble('propre', portee=80.)
def cloture(l=2.4, col='#7a6458'): F = Forme(); [F.boite((x, .6, 0), (.09, 1.2, .09), 'bois', col, .012, (0, 0, a), bois=1) for x, a in ((-l / 2, 2), (l / 2, -1.5))]; [F.boite((0, y, .03), (l + .1, .1, .03), 'bois', nuance(col, 1.1), .01, (0, 0, a), bois=0) for y, a in ((.42, .8), (.72, -.6), (1.02, .4))]; F.solide((0, .6, 0), (l, 1.2, .14)); return F
@meuble('propre', portee=80.)
def grille(l=2., h=2., col='#3a3548'): F = Forme(); [F.cyl((x, 0, 0), (x, h, 0), .014, n=6, mat='metal_peint', col=col) for x in np.arange(-l / 2 + .06, l / 2, .13)]; [F.boite((0, y, 0), (l, .04, .03), 'metal_peint', col, .006) for y in (.16, h - .18)]; [F.tour((x, h, 0), [(.022, 0), (.026, .03), (0, .11)], 6, 'metal_peint', col) for x in np.arange(-l / 2 + .06, l / 2, .13)]; [F.boite((x, h / 2, 0), (.07, h + .1, .07), 'metal_peint', col, .01) for x in (-l / 2, l / 2)]; F.solide((0, h / 2, 0), (l, h, .1)); return F
@meuble('propre', portee=100.)
def lampadaire(h=4.4, col='#2f2b3a', allume=1): F = Forme(); F.tour((0, 0, 0), [(.16, 0), (.15, .12), (.07, .22), (.05, .6)], 12, 'metal_peint', col); F.tube([(0, .5, 0), (0, h - .4, 0), (0, h - .08, .12), (0, h, .5), (0, h - .04, .9)], [.05, .042, .04, .035, .03], 10, 'metal_peint', col); F.tour((0, h - .2, .92), [(.2, 0), (.19, .04), (.06, .16), (.03, .18)], 14, 'metal_peint', col); F.tour((0, h - .21, .92), [(0, 0), (.17, .012)], 14, 'uni', '#ffe6b8' if allume else '#5a5468', 1. if allume else 0); F.solide((0, 1.2, 0), (.24, 2.4, .24)); return F
@meuble('propre', portee=100.)
def voiture(col='#5a6a8a', epave=0):
    F = Forme(); P = [(-2.05, .32), (2.05, .32), (2.1, .62), (1.95, .82), (1.05, .92), (.62, 1.4), (-.75, 1.42), (-1.35, .96), (-2., .9), (-2.12, .6)]
    with F.la((.82, 0, 0) if False else (0, 0, 0)):
        with F.la((-.8, 0, 0)): F.prisme([(z, y) for z, y in P], 1.6, 'metal_peint', col, 'x')
    for sg in (-1, 1): F.prisme([(z, y) for z, y in ((-1.2, .96), (.95, .93), (.56, 1.34), (-.7, 1.36))], .012, 'uni', '#161a28', 'x') if False else None; F.boite((sg * .805, 1.14, -.62), (.015, .34, .82), 'glace', '#1a1e2e', .004); F.boite((sg * .805, 1.14, .3), (.015, .34, .72), 'glace', '#1a1e2e', .004); [(F.cyl((sg * .66, .33, z), (sg * .84, .33, z), .33, n=18, mat='plastique', col='#1c1924'), F.cyl((sg * .8, .33, z), (sg * .85, .33, z), .17, n=12, mat='metal', col='#a9a4b8')) for z in (-1.28, 1.3)]; F.boite((sg * .56, .68, 2.07), (.34, .16, .06), 'uni', '#fff2cf' if not epave else '#5a5468', .02, lueur=0 if epave else .8); F.boite((sg * .58, .72, -2.08), (.3, .14, .05), 'uni', '#c2303e', .02, lueur=0 if epave else .4)
    F.boite((0, 1.17, .86), (1.42, .02, .62), 'glace', '#1a1e2e', .004, (47, 0, 0)); F.boite((0, 1.2, -1.06), (1.4, .02, .66), 'glace', '#1a1e2e', .004, (-40, 0, 0)); F.boite((0, .42, 2.1), (1.5, .16, .08), 'plastique', SOMBRE, .02); F.boite((0, .42, -2.12), (1.5, .16, .08), 'plastique', SOMBRE, .02); F.solide((0, .6, 0), (1.7, 1.2, 4.2)); F.solide((0, 1.15, -.05), (1.5, .6, 2.)); return F
@meuble()
def benne(col='#3f5a52'): F = Forme(); F.boite((0, .62, 0), (1.8, 1.1, 1.), 'metal_peint', col, .02); F.boite((0, 1.2, -.02), (1.86, .06, 1.06), 'plastique', nuance(col, .7), .02, (4, 0, 0)); [F.boite((x, .62, .51), (.08, 1., .04), 'metal_peint', nuance(col, .8), .01) for x in (-.7, 0, .7)]; F.boite((.5, .8, .52), (.4, .3, .01), 'papier', '#d9d3c6', .002, (0, 0, 6)); return F
@meuble()
def banc_public(): F = Forme(); [F.boite((0, .44, z), (1.6, .035, .11), 'bois', BOIS, .008, bois=0) for z in (-.14, 0, .14)]; [F.boite((0, y, -.23 - (y - .6) * .2), (1.6, .11, .03), 'bois', BOIS, .008, (-12, 0, 0), bois=0) for y in (.64, .8)]; [F.tube([(x, 0, .18), (x, .42, .18), (x, .42, -.2), (x, .9, -.3)], .02, 8, 'metal_peint', SOMBRE) for x in (-.7, .7)]; [F.tube([(x, .42, -.2), (x, 0, -.26)], .02, 8, 'metal_peint', SOMBRE) for x in (-.7, .7)]; return F
@meuble(portee=80.)
def botte_paille(): F = Forme(); F.cyl((-.55, .6, 0), (.55, .6, 0), .6, n=20, mat='paille', col='#c9a860'); return F
@meuble(portee=80.)
def ballot(): F = Forme(); F.boite((0, .24, 0), (1., .48, .5), 'paille', '#c9a860', .04); [F.boite((x, .24, 0), (.02, .5, .52), 'tissu', '#7a5a4a', .004) for x in (-.25, .25)]; return F
@meuble('propre', portee=100.)
def feu_camp(allume=1): F = Forme(); [F.boule((math.cos(a) * .42, .07, math.sin(a) * .42), (.12, .1, .1), 7, 'roche', '#6d6878', bruit=.25, graine=int(a * 9)) for a in np.arange(0, 6.2, .7)]; [F.cyl((math.cos(a) * .32, .05, math.sin(a) * .32), (-math.cos(a) * .06, .34, -math.sin(a) * .06), .045, n=7, mat='ecorce', col='#4a3636') for a in (0, 1.3, 2.5, 3.8, 5.)]; allume and [F.boule((x, .22 + q * .4, z), (.09, q * .6 + .1, .09), 8, 'uni', c, lueur=1.) for x, z, q, c in ((0, 0, .5, '#ffd06a'), (.1, .05, .32, '#ff9b3a'), (-.09, .06, .34, '#ff8a2a'), (0, -.1, .3, '#ff7a2a'))]; F.solide((0, .15, 0), (.8, .3, .8)); return F
@meuble()
def tombe(graine=0): F = Forme(); F.prisme([(-.3, 0), (.3, 0), (.3, .62)] + [(math.cos(a) * .3, .62 + math.sin(a) * .22) for a in np.linspace(.2, 2.94, 9)] + [(-.3, .62)], .14, 'pierre', '#8a8598', 'z'); F.boite((0, .05, .07), (.76, .1, .3), 'pierre', '#77728a', .02); return F
@meuble('propre', portee=100.)
def pilier(h=3.2, t=.4, mat='platre', col='#cfc8d8'): F = Forme(); F.boite((0, h / 2, 0), (t, h, t), mat, col, .016, decoupe=.8); F.boite((0, .09, 0), (t + .08, .18, t + .08), 'bois', '#4a4358', .012); F.boite((0, h - .07, 0), (t + .08, .14, t + .08), mat, nuance(col, .9), .012); F.solide((0, h / 2, 0), (t, h, t)); return F
@meuble('propre', portee=100.)
def pieu_encre(h=2.6, graine=0): F = Forme(); g = np.random.default_rng(graine); [F.tube([(x, -.1, z), (x + dx * .3, L * .4, z + dz * .3), (x + dx, L, z + dz)], [r, r * .7, .005], 7, 'encre', '#1a1426') for x, z, dx, dz, L, r in ((g.uniform(-.25, .25), g.uniform(-.2, .2), g.uniform(-.5, .5), g.uniform(-.3, .3), h * g.uniform(.45, 1.), g.uniform(.05, .11)) for _ in range(7))]; F.solide((0, h * .35, 0), (.7, h * .7, .6)); return F
# ── aides d'assemblage ──
def rangee_casiers(m, P, x0, z, n, r=0, saute=(), col='#8a84a0', cache=()):
    """n casiers côte à côte en partant de x0 (le long de X si r = 0 ou 180, de Z sinon)."""
    for i in range(n):
        if i in saute: continue
        d = .42 * i; p = (x0 + d, 0, z) if r in (0, 180) else (x0, 0, z + d); P('casier', p, r, num=(1 if i % 7 == 2 else 2 if i % 9 == 5 else 0), col=col)
def neons(m, P, pts, y, r=0, f=1.7, col='#fff3e2', couche='normal', mort=(), l=1.24):
    """Néons au plafond : pts = [(x, z)…] ; mort : indices éteints (l'objet reste)."""
    for i, (x, z) in enumerate(pts):
        P('neon', (x, y - .03, z), r, l=l) if i not in mort else P('neon', (x, y - .03, z), r, l=l, teinte='#6a6478')
        if i not in mort: m.lampe((x, y - .08, z), col, f, couche, 'plaque', taille=(l - .08, .12), rot=r, halo=.45)
def porte_mur(m, P, x, z, axe='x', l=.95, col='#5a4c66'):
    """Encadrement d'une ouverture centrée en (x, z) dans un mur le long de l'axe donné."""
    P('cadre_porte', (x, 0, z), 0 if axe == 'x' else 90, l=l, col=col)
def fenetre_mur(m, P, x, y, z, r, l=2., h=1.6, rideau_col=None, **o):
    P('fenetre', (x, y, z), r, l=l, h=h, **o)
    if rideau_col: a = R_(r); [P('rideau', (x + math.cos(a) * s * (l / 2 + .12) + math.sin(a) * .17, y + h / 2 + .16, z - math.sin(a) * s * (l / 2 + .12) + math.cos(a) * .17), r, col=rideau_col, l=.55, h=h + .55) for s in (-1, 1)]
