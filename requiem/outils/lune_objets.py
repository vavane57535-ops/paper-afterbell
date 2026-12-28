"""Trousse du chapitre « Lune de sang » : objets mobiles et parures (chargés par le script dans l'école)."""
import sys; from mobilier import *
m = Monde('lune_objets', 6, couches=('normal',), volume=(2., 1.5)); P = Mobilier(m); m.zone('a', (-6, 0, -6), (6, 3, 6)); m.sol(-6, -6, 6, 6, 0, 'lino', '#8a8a92'); m.plafond(-6, -6, 6, 6, 3.); [m.mur(a, b, 3.) for a, b in (((-6, 6), (-6, -6)), ((-6, -6), (6, -6)), ((6, -6), (6, 6)), ((6, 6), (-6, 6)))]; m.lampe((0, 2.7, 0), force=2.)
OS, NUIT, CYAN = '#e8dcc6', '#14101d', '#6ff0ff'
def pointe(F, a, b, r, col, mat='uni', n=7, l=0): F.cyl(a, b, r, r * .06, n, mat, col, lueur=l)
# ── le fusil tranquillisant : canon vers +z, poignée à l'origine ──
@meuble(None)
def fusil_sommeil():
    F = Forme(); F.boite((0, .02, -.02), (.05, .09, .34), 'metal_peint', '#5b6b7c', .014); F.boite((0, -.02, -.3), (.045, .12, .3), 'bois', '#9a6a4a', .02, (-9, 0, 0)); F.boite((0, -.03, -.46), (.05, .16, .04), 'cuir', SOMBRE, .012, (-9, 0, 0)); F.boite((0, -.08, -.03), (.04, .13, .05), 'cuir', SOMBRE, .012, (18, 0, 0)); F.cyl((0, .035, .14), (0, .035, .82), .019, n=12, mat='metal', col='#c9ccd8'); F.cyl((0, .035, .8), (0, .035, .9), .03, n=12, mat='metal_peint', col='#e85a6a'); F.cyl((0, -.012, .16), (0, -.012, .56), .016, n=10, mat='metal', col='#8d90a0'); F.boite((0, -.01, .36), (.052, .05, .2), 'bois', '#9a6a4a', .014)
    F.cyl((0, .1, -.12), (0, .1, .12), .032, n=14, mat='verre' if 'verre' in M else 'plastique', col='#2a3340'); F.cyl((0, .1, .118), (0, .1, .126), .027, n=14, mat='uni', col='#ff6a5a', lueur=.8); F.cyl((.045, .03, -.08), (.045, .03, .1), .022, n=12, mat='uni', col=CYAN, lueur=.75); [F.cyl((.045, .03, z), (.045, .03, z + .014), .026, n=12, mat='metal', col='#c9ccd8') for z in (-.09, .095)]; F.tube([(0, -.02, -.06), (0, -.075, -.03), (0, -.075, .04), (0, -.02, .06)], .007, 6, 'metal', '#8d90a0'); return F
@meuble(None)
def flechette(): # pointe vers +z, origine au centre
    F = Forme(); F.cyl((0, 0, -.05), (0, 0, .06), .014, n=10, mat='uni', col=CYAN, lueur=.8); F.cyl((0, 0, .06), (0, 0, .15), .004, n=6, mat='metal', col='#e6e8f2'); F.cyl((0, 0, -.06), (0, 0, -.045), .017, n=10, mat='metal', col='#c9ccd8'); [pointe(F, (0, 0, -.06), (math.cos(a) * .045, math.sin(a) * .045, -.15), .012, '#ff5a78', 'tissu', 5, .25) for a in np.linspace(0, 6.283, 7)[:-1]]; return F
@meuble()
def cartouches(n=6): # boîte de six
    F = Forme(); F.boite((0, .05, 0), (.3, .1, .2), 'bois', '#6d5348', .01, sauf='y+')
    for i in range(n): x, z = -.09 + i % 3 * .09, -.045 + i // 3 * .09; F.cyl((x, .05, z), (x, .15, z), .02, n=10, mat='uni', col=CYAN, lueur=.8); pointe(F, (x, .15, z), (x, .21, z), .02, '#ff5a78', 'tissu', 7, .3)
    return F
# ── trente kilos de viande, ficelés dans du papier de boucher ──
@meuble(None)
def viande30():
    F = Forme(); F.boule((0, .24, 0), (.44, .24, .27), 18, 'uni', '#8e3a42', bruit=.16, graine=4); F.boule((.12, .34, .03), (.27, .15, .2), 14, 'uni', '#b35a5e', bruit=.18, graine=7); F.boule((-.2, .33, .05), (.18, .1, .17), 12, 'uni', '#d9a7a2', bruit=.2, graine=2); F.cyl((.36, .26, 0), (.66, .33, .02), .045, .038, 10, 'uni', OS); [F.boule((.69, .33 + s * .035, .02), .052, 9, 'uni', OS) for s in (-1, 1)]
    F.boule((-.16, .2, 0), (.35, .225, .285), 14, 'papier', '#d8cdb6', bruit=.1, graine=9)
    for x in (-.34, -.12, .1): t = np.linspace(0, 6.283, 17); F.tube([(x, .22 + math.sin(a) * .235, math.cos(a) * .292) for a in t], .009, 5, 'corde' if 'corde' in M else 'tissu', '#6d4a3a')
    F.tube([(-.52, .22, 0), (-.2, .47, .02), (.3, .47, .02)], .009, 5, 'tissu', '#6d4a3a'); return F
@meuble(None)
def morceau(): F = Forme(); F.boule((0, .06, 0), (.13, .06, .1), 11, 'uni', '#9a3f45', bruit=.24, graine=3); F.boule((.03, .09, .01), (.08, .035, .06), 9, 'uni', '#d09a96', bruit=.2, graine=5); F.cyl((.09, .06, 0), (.21, .08, .01), .017, n=8, mat='uni', col=OS); F.boule((.215, .08, .01), .026, 8, 'uni', OS); return F
@meuble(None)
def verre_eau(plein=1):
    F = Forme(); F.cyl((0, 0, 0), (0, .15, 0), .036, .046, 16, 'plastique', '#a9c4da', bouts=False); F.cyl((0, 0, 0), (0, .012, 0), .036, n=16, mat='plastique', col='#c9dcea')
    if plein: F.cyl((0, .012, 0), (0, .118, 0), .0345, .042, 16, 'uni', '#5fb4ea', lueur=.4); F.cyl((0, .118, 0), (0, .121, 0), .042, n=16, mat='uni', col='#e6f6ff', lueur=.6)
    F.cyl((0, .146, 0), (0, .153, 0), .048, n=16, mat='uni', col='#eef6ff', bouts=False, lueur=.35); return F
@meuble(None)
def telephone(allume=1): F = Forme(); F.boite((0, 0, 0), (.078, .155, .011), 'plastique', '#2b2438', .008); F.boite((0, 0, .0062), (.068, .14, .002), 'uni', '#dfeaff' if allume else '#171322', 0, lueur=1. if allume else 0); [F.boite((0, y, .0076), (.05, .016, .001), 'uni', c, 0, lueur=.5) for y, c in ((.02, '#8fa6d8'), (-.005, '#8fa6d8'), (-.03, '#e88aa0'))] if allume else None; F.cyl((-.02, .055, -.006), (-.02, .055, -.01), .01, n=8, mat='uni', col='#5a5468'); F.tube([(.03, .075, 0), (.05, .1, 0), (.045, .13, .01)], .004, 5, 'tissu', '#e88aa0'); return F
@meuble(None)
def feuille(): F = Forme(); F.mail([(-.15, 0, 0), (.15, 0, 0), (.15, .42, .012), (-.15, .42, .0)], [(0, 1, 2), (0, 2, 3)], 'papier', '#f3eee2'); return F
# ── parures accrochées à la tête (origine : os de la tête, y vers le haut, visage vers +z ; mètres pour une tête de 1,55 m de haut) ──
@meuble(None)
def bois_cerf():
    F = Forme()
    for s in (-1, 1): F.tube([(s * .09, 0, 0), (s * .22, .16, -.05), (s * .46, .3, -.1), (s * .56, .58, -.05), (s * .48, .86, .04)], .034, 8, 'bois', '#c9b79a'); [pointe(F, a, b, r, '#d9c9ac', 'bois', 7) for a, b, r in (((s * .24, .17, -.05), (s * .2, .42, .12), .028), ((s * .45, .3, -.1), (s * .72, .42, .02), .028), ((s * .55, .52, -.06), (s * .78, .74, -.1), .026), ((s * .52, .72, 0), (s * .34, .94, .1), .024), ((s * .48, .84, .04), (s * .44, 1.04, .08), .03))]; F.boule((s * .09, .0, 0), (.06, .04, .06), 9, 'uni', '#4a3f3a')
    return F
@meuble(None)
def oreilles_chat():
    F = Forme(); f = F
    for s in (-1, 1): 
        with F.la((s * .17, 0, 0), (0, 0, -s * 18)): F.mail([(-.09, -.02, .03), (.09, -.02, .03), (0, .21, .0), (0, -.02, -.07)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], 'uni', '#3a3140', False); F.mail([(-.05, .0, .036), (.05, .0, .036), (0, .15, .012)], [(0, 1, 2)], 'uni', '#e7a0b0', False)
    return F
def anneau(F, r, y, h, col, e=.012, n=26, k=1.): t = np.linspace(0, 6.283, n + 1); V = [(math.sin(a) * (r + d), y + yy, math.cos(a) * (r + d) * k) for d, yy in ((0, -h / 2), (e, -h / 2), (e, h / 2), (0, h / 2)) for a in t]; w = n + 1; F.mail(V, [q for a in range(3) for i in range(n) for q in ((a * w + i, a * w + i + 1, (a + 1) * w + i + 1), (a * w + i, (a + 1) * w + i + 1, (a + 1) * w + i))], 'tissu', col)
@meuble(None)
def bandeau_a(): F = Forme(); anneau(F, .25, 0, .06, '#c9435a', k=.96); [F.boite(c, t, 'uni', '#fff2e8', .002, (0, 0, a)) for c, t, a in (((-.017, .0, .262), (.011, .062, .006), -16), ((.017, .0, .262), (.011, .062, .006), 16), ((0, -.008, .262), (.03, .01, .006), 0))]; return F
@meuble(None)
def bandeau_yeux(): F = Forme(); anneau(F, .262, 0, .13, '#c9c3d2', k=.98); [F.tube([(.0, .02, -.26), (s * .06, -.03, -.3), (s * .1, -.16, -.31)], .018, 6, 'tissu', '#d6cfde') for s in (-1, 1)]; [anneau(F, .272, y, .006, '#8a8298', .003) for y in (-.03, .025)]; return F
@meuble(None)
def cheveux_blancs():
    """Longue crinière blanche ébouriffée : masse, mèches du front et du dos."""
    F = Forme(); q = np.random.default_rng(5); F.boule((0, .05, -.05), (.29, .25, .27), 16, 'uni', '#b9b4cb', bruit=.06)
    for i in range(46):
        a = 1.05 + (i / 45) * 4.18 + q.uniform(-.08, .08); y0 = q.uniform(-.06, .2); L = q.uniform(.42, .8) if 1.6 < a < 4.7 else q.uniform(.24, .4); d = np.array([math.sin(a), 0, math.cos(a)]); p0 = d * .2 + (0, y0, -.03); p1 = p0 + d * q.uniform(.12, .2) + (0, -L * .42, 0); p2 = p1 + d * q.uniform(-.02, .12) + (0, -L * .58, 0); r = q.uniform(.05, .075); c = ('#cdc9dc', '#b9b4cb', '#a7a1bd')[i % 3]; F.cyl(p0, p1, r * .8, r, 6, 'uni', c); pointe(F, p1, p2, r, c, 'uni', 6)
    for i, x in enumerate((-.2, -.13, -.05, .04, .12, .2)): p0 = (x * .8, .24 - abs(x) * .4, .17); p1 = (x * 1.25, .1 - abs(x) * .2, .285 - abs(x) * .35); F.cyl(p0, p1, .05, .05, 6, 'uni', '#cdc9dc'); pointe(F, p1, (x * 1.45 + .02, -.0 - (i % 2) * .05 - abs(x) * .3, .295 - abs(x) * .4), .05, '#cdc9dc', 'uni', 6)
    for i in range(9): a = i / 9 * 6.283; pointe(F, (math.sin(a) * .12, .24, math.cos(a) * .1 - .05), (math.sin(a) * .3, .44 + (i % 3) * .05, math.cos(a) * .26 - .08), .06, '#bdb8cf', 'uni', 6)
    return F
@meuble(None)
def chapeau_belier():
    """Son chapeau, rabattu sur la pupille (tête de 4 m : rayon .7)."""
    F = Forme(); F.cyl((0, 0, 0), (0, .05, 0), .86, .86, 28, 'tissu', NUIT, biseau=.02); F.cyl((0, .05, 0), (0, .58, 0), .5, .46, 26, 'tissu', '#1c1728', biseau=.03); F.cyl((0, .07, 0), (0, .17, 0), .51, .505, 26, 'uni', '#f2b92c', bouts=False, lueur=.25); F.boite((0, .12, .51), (.16, .14, .03), 'metal', '#ffd25a', .01, lueur=.3); return F
# ── le décor qui souffre ──
@meuble(None)
def planche(n=0): F = Forme(); F.boite((0, 0, 0), (1.34, .15, .03), 'bois', ('#9a7d6c', '#86695a', '#a78a72')[n % 3], .006, (0, 0, (-7, 5, 11)[n % 3]), bois=0); [F.cyl((x, 0, .012), (x, 0, .024), .012, n=7, mat='metal', col='#c9ccd8') for x in (-.58, .58)]; return F
@meuble(None)
def fissure():
    F = Forme(); q = np.random.default_rng(8)
    for i in range(11):
        a = i / 11 * 6.283 + q.uniform(-.2, .2); p = np.zeros(2); w = .055
        for k in range(5): a += q.uniform(-.45, .45); L = q.uniform(.22, .5); d = np.array([math.cos(a), math.sin(a)]); n_ = np.array([-d[1], d[0]]); e = p + d * L; F.mail([(*(p + n_ * w), .02), (*(p - n_ * w), .02), (*(e - n_ * w * .6), .02), (*(e + n_ * w * .6), .02)], [(0, 1, 2), (0, 2, 3)], 'encre', '#0b0812'); p = e; w *= .62
    F.boule((0, 0, .0), (.2, .16, .025), 10, 'encre', '#0b0812', bruit=.2); return F
@meuble('propre')
def gravats(graine=0): F = Forme(); q = np.random.default_rng(graine); [F.boite((q.uniform(-.8, .8), .1 + q.uniform(0, .16), q.uniform(-.6, .6)), tuple(q.uniform(.12, .5, 3)), ('brique', 'platre', 'bois')[i % 3] if 'brique' in M and 'platre' in M else 'uni', ('#a86a5e', '#c9c2ce', '#8f7466')[i % 3], .02, tuple(q.uniform(-40, 40, 3))) for i in range(13)]; return F
@meuble()
def trousse_soin(): F = Forme(); F.boite((0, .12, 0), (.4, .24, .2), 'cuir', '#e9e4ee', .03); F.tube([(-.08, .24, 0), (-.08, .3, 0), (.08, .3, 0), (.08, .24, 0)], .013, 7, 'cuir', '#c2303e'); F.boite((0, .13, .102), (.14, .045, .008), 'uni', '#e23b4a', .002, lueur=.35); F.boite((0, .13, .103), (.045, .14, .008), 'uni', '#e23b4a', .002, lueur=.35); return F
@meuble()
def flacons(): F = Forme(); F.boite((0, .03, 0), (.36, .06, .2), 'metal', '#a9a4b8', .01); [(F.cyl((x, .06, z), (x, .2, z), .035, n=12, mat='uni', col=c, lueur=.5), F.cyl((x, .2, z), (x, .235, z), .02, n=10, mat='plastique', col='#f2f4f6')) for x, z, c in ((-.11, 0, CYAN), (0, .03, '#b48cff'), (.11, -.01, CYAN))]; return F
@meuble()
def couvertures(): F = Forme(); [coussin(F, (0, .06 + i * .11, 0), (.56 - i * .03, .12, .4), col=c) for i, c in enumerate(('#7d6f98', '#b98a92', '#8fa3b8'))]; return F
@meuble(None)
def matelas(col='#8f86ae'): F = Forme(); coussin(F, (0, .09, 0), (.86, .17, 1.9), col=col, gonfle=.25); coussin(F, (0, .2, -.72), (.6, .13, .34), col='#e9e4ee', gonfle=.5); return F
@meuble(None)
def lampe_max(): F = Forme(); F.cyl((0, 0, -.12), (0, 0, .06), .022, n=12, mat='metal_peint', col='#4d4660'); F.cyl((0, 0, .06), (0, 0, .13), .024, .042, 14, 'metal', '#c9ccd8'); F.cyl((0, 0, .13), (0, 0, .134), .039, n=14, mat='uni', col='#fff6de', lueur=1.); return F
@meuble(None)
def bon(): F = Forme(); F.boite((0, 0, 0), (.3, .4, .008), 'papier', '#ffd83e', .002, lueur=.25); return F
NOMS = ('fusil_sommeil', 'flechette', 'cartouches', 'viande30', 'morceau', 'feuille', 'bois_cerf', 'oreilles_chat', 'bandeau_a', 'bandeau_yeux', 'cheveux_blancs', 'chapeau_belier', 'fissure', 'trousse_soin', 'flacons', 'couvertures', 'matelas', 'lampe_max', 'bon')
[P.cle(n, _nom=n) for n in NOMS]; P.cle('verre_eau', _nom='verre_eau'); P.cle('verre_eau', _nom='verre_vide', plein=0); P.cle('telephone', _nom='telephone_lune'); P.cle('telephone', _nom='telephone_noir', allume=0); [P.cle('planche', _nom=f'planche{i}', n=i) for i in range(3)]; [P.cle('gravats', _nom=f'gravats{i}', graine=i) for i in range(2)]
if 'vitrine' in sys.argv: [P(n, (-4.5 + i % 7 * 1.5, .9 if n in ('fusil_sommeil', 'flechette', 'bois_cerf', 'oreilles_chat', 'bandeau_a', 'bandeau_yeux', 'cheveux_blancs', 'fissure', 'telephone_lune') else 0, -4 + i // 7 * 2.2)) for i, n in enumerate(NOMS)]; P('verre_eau', (-4.5, .5, 3.4)); P('telephone', (-3., .5, 3.4))
m.repere('depart', (0, 0, 0), 0); m.cuire(apercu='apercu' in sys.argv)
