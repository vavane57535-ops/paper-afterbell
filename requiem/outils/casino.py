"""Le Cabaret de l'Underground : grande salle de jeu et scène ; coulisses (couloir qui boucle : la branche B est la branche A décalée de T) ; poche de Miller, damier au-dessus du vide ; clairière noire (souvenir)."""
import sys; from mobilier import *
from abysses import amande
pi = math.pi
VIN, PRUNE, NUIT, ORO, ORO2, IVOIRE, FEUTRE, ENC = '#7a1f3c', '#4a2450', '#1c1430', '#d9a441', '#8f6226', '#efe4d2', '#1f6a50', '#0e0a16'
ROUGE, ROSE, BLEU, AMBRE = '#e23b52', '#ff4fa8', '#3f8cff', '#ffb65a'
T = (9.6, 26.); CX, CZ = 48., 0.  # décalage de la boucle ; centre de la poche
# ── enseignes ──
def coeur(e=1.): return [(e * .062 * 16 * math.sin(t) ** 3 / 1.05, e * .062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 1.05) for t in np.linspace(0, 2 * pi, 25)[:-1]]
def pique(e=1.): P = [(-x * .9, -y * .9 + .12 * e) for x, y in coeur(e)]; return P
def trefle(e=1.): return [(e * (.42 * math.cos(a) + .36 * abs(math.sin(1.5 * a)) * math.cos(a)) * 1.15, e * (.42 * math.sin(a) + .36 * abs(math.sin(1.5 * a)) * math.sin(a)) * 1.15 + .06 * e) for a in np.linspace(pi / 2, 2.5 * pi, 31)[:-1]]
def carreau(e=1.): return [(0, e), (.68 * e, 0), (0, -e), (-.68 * e, 0)]
FIG = {'coeur': coeur, 'pique': pique, 'trefle': trefle, 'carreau': carreau}
def tubes(F, P, r, col, lueur=.55, z=0., ferme=True, n=5): P = [(x, y, z) for x, y in P]; F.tube(P + P[:1] if ferme else P, r, n, 'uni', col, bouts=not ferme, lueur=lueur)
@meuble(None, ombre=False)
def neon_fig(f='coeur', e=.6, col=ROSE):
    F = Forme(); tubes(F, FIG[f](e), .028, col); tubes(F, FIG[f](e * .72), .014, col, .4)
    if f in ('pique', 'trefle'): tubes(F, [(-.04 * e, -.55 * e), (-.22 * e, -.98 * e), (.22 * e, -.98 * e), (.04 * e, -.55 * e)], .022, col, .5, ferme=False)
    return F
LET = {'U': [[(0, 1), (0, .2), (.15, 0), (.45, 0), (.6, .2), (.6, 1)]], 'N': [[(0, 0), (0, 1), (.6, 0), (.6, 1)]], 'D': [[(0, 0), (0, 1), (.35, 1), (.6, .75), (.6, .25), (.35, 0), (0, 0)]], 'E': [[(.55, 1), (0, 1), (0, 0), (.55, 0)], [(0, .52), (.42, .52)]], 'R': [[(0, 0), (0, 1), (.4, 1), (.58, .84), (.58, .66), (.4, .5), (0, .5)], [(.32, .5), (.6, 0)]], 'G': [[(.58, .82), (.42, 1), (.16, 1), (0, .8), (0, .2), (.16, 0), (.44, 0), (.6, .2), (.6, .46), (.34, .46)]], 'O': [[(.16, 0), (0, .2), (0, .8), (.16, 1), (.44, 1), (.6, .8), (.6, .2), (.44, 0), (.16, 0)]]}
@meuble(None, ombre=False)
def neon_mot(mot='UNDERGROUND', h=.9, col=ROSE):
    F = Forme(); L = .82 * len(mot) - .22
    for i, c in enumerate(mot):
        for t in LET[c]: F.tube([((i * .82 - L / 2 + x) * h, y * h, .02 * (i % 2)) for x, y in t], .034, 5, 'uni', col, lueur=.55); F.tube([((i * .82 - L / 2 + x) * h + .03, y * h - .04, -.09) for x, y in t], .045, 4, 'metal', '#2a1830')
    [F.cyl((x * L * h / 2, .5 * h, -.1), (x * L * h / 2, .5 * h, -.4), .02, n=5, mat='metal', col=SOMBRE) for x in (-.8, -.3, .3, .8)]; return F
# ── jeu ──
def pion(F, c, r=.02, n=5, col=ROUGE, h=.006, g=None):
    for i in range(n): dx, dz = (g.uniform(-.003, .003), g.uniform(-.003, .003)) if g is not None else (0, 0); F.cyl((c[0] + dx, c[1] + i * h, c[2] + dz), (c[0] + dx, c[1] + (i + .86) * h, c[2] + dz), r, n=10, mat='plastique', col=col if i % 4 else IVOIRE)
@meuble(None)
def pile_jetons(n=6, col=ROUGE): F = Forme(); pion(F, (0, 0, 0), .036, n, col, .012, np.random.default_rng(n)); return F
@meuble('propre')
def pilier_jetons(h=3.7, ray=.5, graine=0, casse=0):
    """Colonne : une pile de jetons géants."""
    F = Forme(); r = ray; g = np.random.default_rng(graine); y = 0; C = (VIN, '#241a34', ORO2, '#3a2c66', VIN, '#241a34'); i = 0; F.solide((0, h / 2, 0), (r * 1.9, h, r * 1.9))
    while y < h - .05:
        e = .42 if h - y > .62 else h - y; dx, dz = g.uniform(-.045, .045, 2) * (0 if y < .1 or y > h - .5 and not casse else 1); c = C[(i + graine) % 6]; F.cyl((dx, y + .012, dz), (dx, y + e - .012, dz), r, n=16, mat='plastique', col=c); a0 = g.uniform(0, 1)
        for k in range(6):
            a = a0 + k * pi / 3; w = .2; q = r * 1.012; A_, B_ = (math.cos(a - w), -math.sin(a - w)), (math.cos(a + w), -math.sin(a + w)); c2 = IVOIRE if i % 2 else ORO; o = lambda t, yy, k_=q: (dx + t[0] * k_, yy, dz + t[1] * k_); F.quad(o(A_, y + .03), o(B_, y + .03), o(B_, y + e - .03), o(A_, y + e - .03), 'plastique', c2); F.quad(o(A_, y + e - .008), o(B_, y + e - .008), o(B_, y + e - .008, r * .78), o(A_, y + e - .008, r * .78), 'plastique', c2)
        y += e; i += 1
    return F
@meuble()
def table_bj():
    """Table de blackjack : le croupier derrière (côté plat, +Z), les joueurs devant."""
    F = Forme(); A = np.linspace(pi, 2 * pi, 23); R = 1.62; f = lambda k, y: [(math.cos(a) * R * k, y, math.sin(a) * R * .74 * k + .35) for a in A]
    V = [(0, .8, .35)] + f(.95, .8); F.mail(V, [(0, i + 1, i + 2) for i in range(22)], 'velours', FEUTRE, False); V = f(.95, .8) + f(.95, .62); F.mail(V, [t for i in range(22) for t in ((i, i + 23, i + 24), (i, i + 24, i + 1))], 'bois', '#5a2f2c', True); F.tube(f(1., .805), .06, 8, 'cuir', '#3a1626'); F.tube(f(1.0, .72), .022, 6, 'metal', ORO)
    F.boite((0, .77, .37), (3.2, .1, .06), 'bois', '#5a2f2c', .012); F.boite((0, .42, .02), (1.5, .74, .5), 'bois', '#4a2626', .02); F.boite((0, .06, .02), (1.8, .12, .8), 'bois', '#341a1e', .02); [F.boite((x, .42, -.24), (.36, .5, .02), 'bois', '#6a3a34', .01) for x in (-.48, 0, .48)]
    for i in range(5): a = pi + (i + .5) * pi / 5; x, z = math.cos(a) * 1.12, math.sin(a) * .82 + .33; F.boite((x, .803, z), (.24, .006, .32), 'uni', ORO, .003, 90 - math.degrees(a) + 180); F.boite((x, .805, z), (.215, .007, .295), 'velours', nuance(FEUTRE, .86), .003, 90 - math.degrees(a) + 180)
    F.tube([(math.cos(a) * .78, .806, math.sin(a) * .5 + .3) for a in A[2:-2]], .008, 4, 'uni', ORO); F.boite((.95, .83, .2), (.62, .05, .22), 'bois', '#2c1420', .01); g = np.random.default_rng(1); [pion(F, (.7 + k * .1, .845, .2 + s * .05), .036, int(g.integers(3, 9)), c, .012, g) for k, c in enumerate((ROUGE, '#2a2340', FEUTRE, ORO, ROUGE, '#4a3a9a')) for s in (-1, 1)]; F.boite((-1.02, .88, .2), (.24, .16, .36), 'plastique', '#17121f', .02, (0, 14, 0)); F.boite((-1.02, .86, .0), (.16, .02, .1), 'papier', IVOIRE, .004, (12, 14, 0)); return F
@meuble()
def roulette():
    F = Forme(); F.boite((.9, .74, 0), (2.5, .12, 1.3), 'bois', '#5a2f2c', .03); F.boite((.95, .805, 0), (2.2, .012, 1.06), 'velours', FEUTRE, .004); F.boite((.9, .38, 0), (2., .7, .8), 'bois', '#3a1e22', .02)
    for i in range(11):
        for j in range(3): F.boite((.12 + i * .17, .813, -.28 + j * .2), (.15, .006, .18), 'uni', ROUGE if (i + j) % 2 else '#1a1424', .002)
    c = (-.85, .0, 0); F.tour(c, [(0, .1), (.5, .1), (.58, .6), (.78, .76), (.8, .9), (.72, .92), (.66, .84), (.2, .8), (0, .82)], 26, 'bois', '#4a2626'); a = np.linspace(0, 2 * pi, 25); V, Q = [], []
    for i in range(24): F.quad(*[(c[0] + math.cos(b) * r, y, math.sin(b) * r) for b, r, y in ((a[i], .4, .832), (a[i], .64, .852), (a[i + 1], .64, .852), (a[i + 1], .4, .832))], 'uni', FEUTRE if i == 0 else ROUGE if i % 2 else '#17121f', double=True)
    F.cyl((c[0], .8, 0), (c[0], 1.02, 0), .05, .02, 10, 'metal', ORO); [F.cyl((c[0], .96, 0), (c[0] + math.cos(b) * .2, .92, math.sin(b) * .2), .014, n=6, mat='metal', col=ORO) for b in np.arange(4) * pi / 2]; g = np.random.default_rng(4); [pion(F, (g.uniform(.1, 1.9), .815, g.uniform(-.35, .4)), .03, int(g.integers(2, 7)), c_, .012, g) for c_ in (ROUGE, ORO, '#4a3a9a', ROUGE, IVOIRE, ORO)]; return F
def carte_plate(F, p, r, img='carte0', e=1.): 
    with F.la(p, (0, r, 0)): F.boite((0, 0, 0), (.09 * e, .004, .13 * e), 'papier', IVOIRE, .001); F.panneau_image((0, .004, 0), .082 * e, .118 * e, img, (-90, 0, 0))
@meuble()
def table_poker(graine=0, col='#3a2a5a'):
    F = Forme(); g = np.random.default_rng(graine); F.tour((0, 0, 0), [(.42, 0), (.4, .05), (.12, .1), (.1, .6), (.34, .7), (.86, .7), (.9, .74), (.88, .79), (.76, .79), (.75, .775), (0, .775)], 22, 'bois', '#5a2f2c'); F.cyl((0, .77, 0), (0, .782, 0), .75, n=22, mat='velours', col=col)
    for i in range(4):
        a = i * pi / 2 + .3; x, z = math.cos(a), math.sin(a); [carte_plate(F, (x * .5 + k * .05, .79 + k * .004, z * .5), -math.degrees(a) + 90 + k * 14, ('carte_dos', f'carte{(i + k) % 4}')[g.integers(2)]) for k in (0, 1)]; [pion(F, (x * .52 + .16 * z + .08 * q * x, .785, z * .52 - .16 * x + .08 * q * z), .034, int(g.integers(2, 9)), (ROUGE, ORO, '#4a3a9a', IVOIRE)[g.integers(4)], .012, g) for q in (0, 1)]
    [pion(F, (g.uniform(-.16, .16), .785, g.uniform(-.16, .16)), .034, int(g.integers(1, 5)), (ROUGE, ORO, '#4a3a9a')[k % 3], .012, g) for k in range(6)]; return F
@meuble()
def gueridon_nappe(h=1.02, ray=.42, col='#cfc4d8'):
    """Table haute sous une nappe blanche : la meilleure cachette pour qui porte la même."""
    F = Forme(); r = ray; n = 28; A = np.linspace(0, 2 * pi, n, endpoint=False); V = [(0, h, 0)]; K = [(r * .9, h, 0), (r, h - .02, .0), (r * 1.02, h - .3, .03), (r * 1.1, h * .4, .055), (r * 1.22, .02, .085)]
    for rr, y, w in K: V += [(math.cos(a) * (rr + w * math.sin(a * 9)), y + (.03 * math.sin(a * 9 + 1) if y < .1 else 0), math.sin(a) * (rr + w * math.sin(a * 9))) for a in A]
    I = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for j in range(len(K) - 1): a = 1 + j * n; I += [t for i in range(n) for t in ((a + i, a + (i + 1) % n, a + n + (i + 1) % n), (a + i, a + n + (i + 1) % n, a + n + i))]
    F.mail(V, I, 'tissu', col, True, 60); F.tour((.08, h, .05), [(0, 0), (.05, 0), (.05, .01), (.008, .02), (.008, .1), (.045, .16), (.04, .24), (.0, .1)], 10, 'faience', '#cfd8ff'); F.cyl((-.12, h, -.06), (-.12, h + .13, -.06), .022, n=8, mat='papier', col='#fff2d8'); F.boule((-.12, h + .16, -.06), (.014, .03, .014), 6, 'uni', AMBRE, lueur=.9); return F
@meuble()
def machine_sous(col=VIN, graine=0):
    F = Forme(); g = np.random.default_rng(graine); F.boite((0, .45, 0), (.7, .9, .6), 'metal_peint', col, .03); F.boite((0, 1.2, -.06), (.7, .62, .48), 'metal_peint', nuance(col, 1.15), .03); F.boite((0, .94, .22), (.68, .08, .3), 'metal', ORO, .015); F.boite((0, 1.2, .185), (.54, .32, .02), 'uni', '#120d1c', .004)
    for i in range(3): F.boite((-.175 + i * .175, 1.2, .195), (.15, .27, .012), 'papier', '#f4ead2', .004); F.boule((-.175 + i * .175, 1.2, .2), (.05, .06, .012), 7, 'uni', (ROUGE, ORO, '#3a2c66')[g.integers(3)])
    F.tour((0, 1.51, -.06), [(.3, 0), (.3, .12), (.2, .24), (0, .28)], 14, 'uni', ORO, .28); F.boule((0, 1.84, -.06), .06, 8, 'uni', ROUGE, .7); F.cyl((.37, .95, 0), (.45, 1.42, .04), .016, n=6, mat='metal', col='#d9d3e2'); F.boule((.45, 1.45, .04), .045, 8, 'plastique', ROUGE); [F.boule((x, 1.42, .2), .016, 5, 'uni', c, .8) for x, c in zip(np.linspace(-.27, .27, 7), (AMBRE, ROSE) * 4)]; return F
# ── convives ──
HABIT = ('#2a2038', '#4a1f34', '#1f3040', '#3a3020', '#241c2c', '#352348')
def convive_corps(F, g, col, debout=0, col2=IVOIRE):
    y = .0 if not debout else .42; F.tour((0, .44 + y, 0), [(.2, 0), (.215, .14), (.19, .3), (.225, .5), (.17, .62), (.06, .66), (.05, .7)], 11, 'tissu', col); F.boite((0, .92 + y, .185), (.1, .26, .03), 'tissu', col2, .01, (-8, 0, 0)); F.boite((0, 1.05 + y, .2), (.12, .05, .04), 'velours', VIN, .012)
    for s in (-1, 1):
        a = g.uniform(-.05, .05); F.tube([(s * .22, 1.0 + y, 0), (s * .3, .8 + y, .12 + a), (s * .2, .84 + y, .38 + a)], [.07, .062, .05], 6, 'tissu', col); F.boule((s * .19, .85 + y, .43 + a), .05, 6, 'uni', col2)
        if debout: F.tube([(s * .1, .9, 0), (s * .11, .4, 0), (s * .11, .04, 0)], [.1, .075, .06], 6, 'tissu', nuance(col, .7)); F.boite((s * .11, .04, .06), (.1, .08, .24), 'cuir', ENC, .02)
        else: F.tube([(s * .1, .5, .02), (s * .12, .52, .36), (s * .12, .1, .4)], [.095, .08, .055], 6, 'tissu', nuance(col, .7)); F.boite((s * .12, .05, .46), (.1, .08, .22), 'cuir', ENC, .02)
def tete_convive(F, k, y=0.):
    """Têtes : 0 cornes, 1 chapeau, 2 oreilles, 3 crâne-masque, 4 poisson, 5 chignon. Origine : la nuque."""
    P_ = ('#3a2f4e', '#e6cdb8', '#c98a5a', '#e9e2d6', '#3f7f86', '#e6cdb8')[k]
    with F.la((0, y, 0)):
        F.boule((0, .16, .01), (.15, .175, .155), 11, 'uni', P_); o = lambda x, yy, c, l, r=.024: F.boule((x, yy, .145), (r, r * 1.15, .016), 6, 'uni', c, lueur=l)
        if k == 0: [F.tube([(s * .08, .28, 0), (s * .2, .36, -.03), (s * .22, .5, .02), (s * .15, .58, .07)], [.045, .036, .024, .006], 6, 'faience', '#cfc0a8') for s in (-1, 1)]; [o(s * .06, .18, '#ffd23a', .9) for s in (-1, 1)]; F.boite((0, .08, .145), (.12, .018, .02), 'uni', IVOIRE, .004)
        elif k == 1: F.cyl((0, .28, 0), (0, .3, 0), .22, n=14, mat='tissu', col='#1c1626'); F.cyl((0, .3, 0), (0, .54, 0), .145, .155, 14, 'tissu', '#1c1626'); F.cyl((0, .31, 0), (0, .35, 0), .152, n=14, mat='velours', col=VIN); [o(s * .055, .17, ENC, 0) for s in (-1, 1)]; F.tube([(-.07, .09, .145), (0, .11, .16), (.07, .09, .145)], .016, 5, 'tissu', '#4a3a3a')
        elif k == 2: [F.cyl((s * .09, .26, 0), (s * .15, .48, -.02), .07, .008, 6, 'tissu', P_) for s in (-1, 1)]; F.cyl((0, .12, .12), (0, .1, .25), .06, .02, 7, 'uni', IVOIRE); F.boule((0, .105, .25), .02, 5, 'uni', ENC); [o(s * .07, .19, ENC, 0) for s in (-1, 1)]; F.boule((0, .06, -.06), (.17, .1, .12), 7, 'tissu', '#8f5a3a')
        elif k == 3: [F.boule((s * .062, .18, .125), (.045, .055, .035), 6, 'uni', ENC) for s in (-1, 1)]; [o(s * .062, .18, BLEU, .9, .014) for s in (-1, 1)]; F.boite((0, .06, .12), (.13, .06, .05), 'faience', '#d8cfc0', .01); [F.boite((x, .06, .148), (.006, .05, .006), 'uni', ENC, .001) for x in (-.04, -.013, .013, .04)]; F.tour((0, .3, 0), [(.17, 0), (.1, .06), (0, .07)], 10, 'velours', '#4a2a66')
        elif k == 4: F.boule((0, .15, .1), (.11, .08, .1), 8, 'uni', nuance(P_, 1.2)); F.tube([(-.09, .12, .19), (0, .1, .215), (.09, .12, .19)], .012, 5, 'uni', ENC); [F.boule((s * .13, .21, .06), .042, 7, 'uni', '#fff3c8', .35) for s in (-1, 1)]; [F.boule((s * .145, .21, .09), .018, 5, 'uni', ENC) for s in (-1, 1)]; F.cyl((0, .28, -.04), (0, .5, -.12), .08, .01, 5, 'uni', nuance(P_, .7))
        else: F.boule((0, .2, -.03), (.175, .17, .16), 9, 'tissu', '#3a1a24'); F.boule((0, .42, -.05), .09, 8, 'tissu', '#3a1a24'); F.cyl((-.16, .47, -.05), (.16, .4, -.05), .01, n=5, mat='metal', col=ORO); [o(s * .055, .16, ENC, 0) for s in (-1, 1)]; F.boule((0, .085, .15), (.03, .014, .01), 5, 'uni', ROUGE)
@meuble(None)
def convive(k=0, col=HABIT[0], debout=0, tete=0): F = Forme(); convive_corps(F, np.random.default_rng(k * 7 + debout), col, debout); tete and tete_convive(F, k % 6, 1.12 + (.42 if debout else 0)); return F
@meuble(None)
def tete_c(k=0): F = Forme(); tete_convive(F, k); return F
# ── le croupier : quatre bras, un masque de porcelaine ──
@meuble(None)
def croupier():
    F = Forme(); F.tour((0, .3, 0), [(.3, 0), (.26, .5), (.24, .8), (.36, 1.22), (.3, 1.4), (.1, 1.5), (.075, 1.62)], 16, 'tissu', '#17121f'); F.tour((0, .32, .012), [(.31, .4), (.27, .6), (.25, .82), (.345, 1.12)], 16, 'velours', VIN); F.boite((0, 1.4, .27), (.16, .42, .05), 'tissu', '#8f8494', .02, (-14, 0, 0)); [F.boule((0, y, .3), .018, 6, 'metal', ORO) for y in (.86, .98, 1.1, 1.22)]; [F.cyl((s * .02, 1.62, .27), (s * .15, 1.66 - .01, .24), .012, .055, 6, 'velours', ROUGE) for s in (-1, 1)]
    for s in (-1, 1): F.tube([(s * .33, 1.55, 0), (s * .62, 1.24, .1), (s * .5, 1.02, .5)], [.09, .07, .055], 8, 'tissu', '#8f8494'); F.tube([(s * .3, 1.35, 0), (s * .56, 1.0, .02), (s * .9, .9, .3)], [.085, .065, .05], 8, 'tissu', '#8f8494'); [F.cyl(a, b, .075, n=8, mat='velours', col=VIN) for a, b in (((s * .58, 1.2, .14), (s * .55, 1.15, .22)), ((s * .66, .98, .1), (s * .7, .965, .14)))]
    return F
@meuble(None, True, True)
def croupier_tete():
    F = Forme(); F.boule((0, .2, 0), (.19, .25, .2), 14, 'tissu', '#17121f'); F.boule((0, .2, .05), (.175, .23, .17), 14, 'faience', '#c9bfb8')
    F.mail([(x + .072, y + .25, .222 - .9 * x * x) for x, y in pique(.06)] + [(.072, .25, .226)], [(24, i, (i + 1) % 24) for i in range(24)] + [(24, (i + 1) % 24, i) for i in range(24)], 'uni', ENC, False); F.tube([(-.115, .25, .19), (-.075, .275, .212), (-.03, .25, .22)], .011, 5, 'uni', ENC); F.tube([(-.11, .13, .185), (-.05, .085, .212), (.04, .08, .212), (.12, .15, .182)], .012, 5, 'uni', ROUGE); [F.cyl((x, .1 + abs(x) * .18, .2), (x, .07 + abs(x) * .2, .208), .004, n=4, col=ENC) for x in (-.08, -.03, .02, .07)]
    F.tour((0, .36, .0), [(.21, 0), (.2, .05), (.1, .09), (0, .1)], 14, 'cuir', '#17121f'); F.mail([(math.cos(a) * r, .385 + (r - .2) * -.25, math.sin(a) * r) for r in (.2, .36) for a in np.linspace(.35, pi - .35, 9)], [t for i in range(8) for t in ((i, i + 10, i + 9), (i, i + 1, i + 10))], 'plastique', FEUTRE, True); return F
@meuble(None)
def gant():
    F = Forme(); F.boule((0, 0, 0), (.055, .03, .06), 8, 'tissu', '#bdb3b4'); [F.tube([(x, .004, .04), (x * 1.3, .012, .1), (x * 1.4, -.012, .145)], [.016, .015, .011], 5, 'tissu', '#bdb3b4') for x in (-.036, -.012, .012, .036)]; F.tube([(.045, 0, 0), (.085, 0, .04)], [.017, .012], 5, 'tissu', '#bdb3b4'); F.cyl((0, 0, -.05), (0, .01, -.09), .042, .048, 8, 'tissu', '#8f8494'); return F
# ── salle ──
@meuble('propre')
def banquette(R=1.5, col=VIN):
    """Alcôve capitonnée en demi-cercle, ouverte vers +Z."""
    F = Forme(); A = np.linspace(-.25, pi + .25, 13); f = lambda r, y: [(math.cos(a) * r, y, -math.sin(a) * r) for a in A]
    F.tube(f(R - .32, .36), .19, 8, 'velours', col); F.tube(f(R - .32, .12), .16, 6, 'bois', '#3a1e22')
    for i in range(12): a = (A[i] + A[i + 1]) / 2; coussin(F, (math.cos(a) * R, .86, -math.sin(a) * R), (.44, .95, .2), 'velours', nuance(col, 1.12 if i % 2 else .95), .5, 3, (0, math.degrees(a) + 90, 0)); F.boule((math.cos(a) * (R - .11), .98, -math.sin(a) * (R - .11)), .02, 5, 'metal', ORO); F.solide((math.cos(a) * (R - .15), .6, -math.sin(a) * (R - .15)), (.46, 1.2, .62), (0, math.degrees(a) + 90, 0))
    F.tube(f(R + .02, 1.36), .04, 6, 'metal', ORO); F.solide((0, .4, -.1), (.8, .8, .8)); F.tour((0, 0, -.1), [(.24, 0), (.05, .05), (.05, .66), (.5, .7), (.52, .73), (0, .74)], 14, 'bois', '#5a2f2c'); return F
@meuble(None)
def balustre(l=4.):
    F = Forme(); F.boite((0, .95, 0), (l, .07, .12), 'bois', '#5a2f2c', .02); F.boite((0, .06, 0), (l, .1, .1), 'bois', '#5a2f2c', .01); [F.tour((x, .1, 0), [(.02, 0), (.045, .18), (.022, .42), (.03, .6), (.02, .82)], 7, 'metal', ORO) for x in np.linspace(-l / 2 + .16, l / 2 - .16, int(l / .32))]; return F
def drape(F, a, b, h, plis=9, amp=.13, col=VIN, mat='velours', n=0, bas=0., resserre=0.):
    n = n or plis * 6; a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a) / np.linalg.norm(b - a); g = np.array([-d[2], 0, d[0]]); V, I = [], []; m = 7
    for j in range(m):
        t = j / (m - 1); w = 1 - resserre * math.sin(t * pi) ** .8 * (1 if t < .75 else .8)
        for i in range(n + 1): u = i / n; p = a + (b - a) * (u * w if resserre >= 0 else 1 - (1 - u) * (1 + resserre * math.sin(t * pi))); V.append(p + g * amp * math.sin(u * plis * 2 * pi) * (.55 + .45 * t) + (0, h * (1 - t) + bas, 0))
    for j in range(m - 1): I += [t for i in range(n) for k in ((j * (n + 1) + i),) for t in ((k, k + n + 1, k + n + 2), (k, k + n + 2, k + 1))]
    C = np.array([nuance_rgb(col, .78 + .3 * (.5 + .5 * math.sin(u * plis * 2 * pi))) for _ in range(m) for u in np.linspace(0, 1, n + 1)]); F.mail(V, I, mat, C, True, 80)
def nuance_rgb(c, k): return np.clip(np.array(coul(c), float) * k, 0, 255)
@meuble(None, True, True)
def grand_rideau(l=4., h=6., resserre=.45, col=VIN): F = Forme(); drape(F, (0, 0, 0), (l, 0, 0), h, int(l * 1.8), .14, col, resserre=resserre); return F
@meuble(None, True, True)
def lambrequin(l=14., h=1.2, col=VIN):
    F = Forme(); n = int(l / 2); w = l / n
    for i in range(n): V = [(x * w - l / 2 + i * w, h * (1 - s) - (1 - s * .2) * 0 - s * (.35 + .65 * math.sin(x * pi)) * h * .75, .1 + .08 * math.sin(s * 14)) for s in np.linspace(0, 1, 7) for x in np.linspace(0, 1, 9)]; F.mail(V, [t for j in range(6) for q in range(8) for k in (j * 9 + q,) for t in ((k, k + 9, k + 10), (k, k + 10, k + 1))], 'velours', nuance(col, 1. if i % 2 else 1.18), True, 80); F.tube([(x * w - l / 2 + i * w, h * 0 - (.35 + .65 * math.sin(x * pi)) * h * .75, .13) for x in np.linspace(0, 1, 9)], .035, 5, 'metal', ORO)
    return F
@meuble()
def batterie():
    F = Forme()
    for c, r, h, a in (((0, .36, .15), .34, .4, (90, 0, 0)), ((-.36, .72, .3), .17, .2, (18, 0, 0)), ((.3, .74, .3), .17, .22, (18, 0, 0)), ((.66, .42, -.1), .24, .42, (0, 0, 0)), ((-.62, .56, -.12), .18, .14, (0, 0, 0))):
        with F.la(c, a): F.cyl((0, -h / 2, 0), (0, h / 2, 0), r, n=16, mat='plastique', col='#5a1a3a'); [F.tube([(math.cos(t) * r, y, math.sin(t) * r) for t in np.linspace(0, 2 * pi, 15)], .016, 5, 'metal', ORO, bouts=False) for y in (-h / 2, h / 2)]; [F.cyl((0, y, 0), (0, y * 1.02, 0), r * .96, n=16, mat='papier', col=IVOIRE) for y in (-h / 2 - .003, h / 2 + .003)]
    for x, y, z, r in ((-.75, 1.15, .2, .26), (.78, 1.25, .25, .3), (-.98, .82, -.15, .2)): F.cyl((x, 0, z), (x, y, z), .012, n=5, mat='metal', col=METAL); F.cyl((x, y, z), (x, y + .03, z), r, .04, 16, 'metal', ORO)
    F.tour((0, 0, -.55), [(.14, 0), (.02, .02), (.02, .44), (.17, .46), (.17, .54), (0, .55)], 12, 'cuir', ENC); return F
@meuble(None)
def pied_micro(): F = Forme(); F.tour((0, 0, 0), [(.16, 0), (.15, .02), (.015, .035), (.012, 1.42)], 12, 'metal', METAL); F.cyl((0, 1.4, 0), (0, 1.52, .06), .02, .026, 8, 'metal', '#3a3548'); F.boule((0, 1.55, .075), .042, 9, 'metal', '#cfc8da'); F.tube([(0, 1.4, 0), (.05, .9, .04), (.12, .3, .1), (.5, .02, .3), (1., .015, .1)], .008, 4, 'plastique', ENC); return F
@meuble(None)
def guitare(): F = Forme(); F.boule((-.06, .34, 0), (.2, .16, .05), 12, 'bois', '#c2303e'); F.boule((.05, .58, 0), (.15, .13, .05), 12, 'bois', '#c2303e'); F.boite((0, .98, .02), (.05, .7, .03), 'bois', '#4a2a2a', .006, (0, 0, -3)); F.boite((.03, 1.38, .02), (.08, .16, .03), 'bois', ENC, .01); F.boite((-.02, .42, .05), (.1, .16, .02), 'metal', '#cfc8da', .006); return F
@meuble(None)
def lustre_cartes(R=1.7, n=26, graine=1):
    """Lustre : des cartes géantes suspendues en spirale autour d'un anneau d'ampoules."""
    F = Forme(); g = np.random.default_rng(graine); a = np.linspace(0, 2 * pi, 25); F.tube([(math.cos(t) * R, 0, math.sin(t) * R) for t in a], .05, 6, 'metal', ORO, bouts=False); F.tube([(math.cos(t) * R * .55, -.5, math.sin(t) * R * .55) for t in a], .04, 6, 'metal', ORO, bouts=False); [F.cyl((math.cos(t) * R, 0, math.sin(t) * R), (0, 2.2, 0), .014, n=4, mat='metal', col=ORO2) for t in np.arange(4) * pi / 2]; F.cyl((0, 2.1, 0), (0, 3.2, 0), .03, n=5, mat='metal', col=ORO2)
    [F.boule((math.cos(t) * r, y + .09, math.sin(t) * r), (.045, .07, .045), 6, 'uni', AMBRE, lueur=.95) for r, y, m in ((R, 0, 14), (R * .55, -.5, 8)) for t in np.arange(m) * 2 * pi / m]
    for i in range(n): t = i * 2.39996; r = R * (.25 + .85 * math.sqrt((i + 1) / n)); y = -.5 - .7 * (1 - r / R / 1.1) - g.uniform(0, .5); F.cyl((math.cos(t) * r, y + .2, math.sin(t) * r), (math.cos(t) * r, -.02, math.sin(t) * r), .005, n=3, col=ORO2); F.panneau_image((math.cos(t) * r, y, math.sin(t) * r), .3, .42, f'carte{i % 4}', (g.uniform(-12, 12), g.uniform(0, 360), g.uniform(-16, 16)), .06)
    return F
@meuble()
def etagere_bar(l=5., graine=0):
    F = Forme(); g = np.random.default_rng(graine); F.boite((0, 1.6, -.14), (l, 3.2, .06), 'bois', '#3a1e22', .01); [F.boite((0, y, .02), (l, .05, .3), 'bois', '#6a3a34', .01) for y in (.9, 1.45, 2., 2.55)]; F.boite((0, .44, .04), (l, .86, .36), 'bois', '#4a2626', .01); [F.boite((x, 1.6, .02), (.08, 3.2, .34), 'bois', '#5a2f2c', .01) for x in np.linspace(-l / 2, l / 2, 4)]; [F.boite((0, y + .5, -.1), (l - .1, .03, .02), 'uni', c, .002, lueur=.5) for y, c in ((.92, ROSE), (1.47, AMBRE), (2.02, BLEU))]
    for y in (.93, 1.48, 2.03, 2.58):
        x = -l / 2 + .15
        while x < l / 2 - .12: h = g.uniform(.2, .36); r = g.uniform(.03, .05); c = ('#3f7f5a', '#8a3a2a', '#c98a3a', '#4a3a9a', '#d9d3e2', '#a03060', '#2f6fa2')[g.integers(7)]; F.tour((x, y, .04), [(r, 0), (r, h * .55), (r * .35, h * .75), (r * .35, h)], 7, 'plastique', c, .05); x += r * 2 + g.uniform(.03, .14)
    return F
@meuble(None)
def pilastre(h=7., col=ORO2): F = Forme(); F.boite((0, h / 2, .06), (.5, h, .12), 'bois', '#4a1f34', .02); F.boite((0, h / 2, .13), (.28, h - .8, .03), 'metal', col, .01); F.boite((0, .2, .1), (.62, .4, .2), 'bois', '#341a1e', .02); F.boite((0, h - .3, .12), (.66, .5, .26), 'bois', '#341a1e', .03); F.boule((0, h - .3, .26), .12, 8, 'metal', ORO); return F
@meuble(None)
def boa(): F = Forme(); F.tube([(-.2, 0, 0), (-.1, -.5, .05), (.05, -.7, .05), (.18, -.4, 0), (.2, 0, 0)], .06, 6, 'tissu', ROSE); return F

# ── coulisses ──
@meuble(None)
def loge_etoile(num=0): F = Forme(); a = [(math.sin(k * pi / 5) * (.13 if k % 2 == 0 else .055), math.cos(k * pi / 5) * (.13 if k % 2 == 0 else .055)) for k in range(10)]; F.mail([(x, y, .012) for x, y in a] + [(0, 0, .035)], [(10, (i + 1) % 10, i) for i in range(10)] + [(10, i, (i + 1) % 10) for i in range(10)], 'metal', ORO, False); F.panneau_image((0, -.24, .012), .2, .13, f'n10{1 + num % 8}'); return F
@meuble()
def portant(graine=0):
    F = Forme(); g = np.random.default_rng(graine); [F.cyl((x, .08, 0), (x, 1.75, 0), .018, n=7, mat='metal', col=METAL) for x in (-.85, .85)]; F.cyl((-.9, 1.75, 0), (.9, 1.75, 0), .018, n=7, mat='metal', col=METAL); [F.cyl((x, .08, -.25), (x, .08, .25), .02, n=6, mat='metal', col=METAL) for x in (-.85, .85)]
    for i, x in enumerate(np.linspace(-.72, .72, 9)):
        c = (VIN, '#2a2340', '#1f4a50', '#c98a3a', '#5a2a6a', IVOIRE, '#17121f')[g.integers(7)]; l = g.uniform(.8, 1.25); r = g.uniform(-14, 14)
        with F.la((x, 1.72, 0), (0, r, 0)): F.tour((0, -l, 0), [(.0, .02), (.14, 0), (.12, l * .5), (.13, l * .8), (.05, l - .04), (0, l)], 8, ('velours', 'tissu')[i % 2], c); [F.tube([(0, -.1, s * .1), (.02, -.35, s * .17), (.0, -.6, s * .15)], .045, 5, 'tissu', nuance(c, .9)) for s in (-1, 1)]
    return F
@meuble(None)
def mannequin(tete=1, col='#efe4d2', habit=VIN):
    """Buste de couture sur pied, masque de scène au visage."""
    F = Forme(); F.tour((0, 0, 0), [(.22, 0), (.2, .03), (.03, .06), (.025, .82)], 12, 'bois', '#3a1e22'); F.tour((0, .8, 0), [(.1, 0), (.17, .1), (.14, .3), (.19, .52), (.16, .64), (.05, .72), (.045, .8)], 13, 'tissu', habit); F.tour((0, .62, 0), [(.42, 0), (.36, .1), (.2, .3)], 16, 'velours', nuance(habit, .8))
    if tete: F.boule((0, 1.75, 0), (.13, .17, .14), 12, 'faience', col); [F.boule((s * .05, 1.78, .115), (.03, .042, .03), 7, 'uni', ENC) for s in (-1, 1)]; F.tube([(-.055, 1.67, .115), (0, 1.645, .135), (.055, 1.67, .115)], .01, 5, 'uni', ROUGE)
    return F
@meuble()
def coiffeuse():
    F = Forme(); F.boite((0, .74, 0), (1.3, .05, .5), 'bois', '#6a3a34', .012); [F.boite((x, .37, 0), (.32, .7, .46), 'bois', '#4a2626', .014) for x in (-.46, .46)]; F.boite((0, 1.4, -.2), (1.2, 1.15, .06), 'bois', '#5a2f2c', .02); F.boite((0, 1.4, -.165), (.98, .93, .012), 'uni', '#46507a', .004); [F.boule((x, y, -.15), .035, 7, 'uni', '#ffe6b8', lueur=.95) for x, y in [(s * .55, yy) for s in (-1, 1) for yy in (1., 1.27, 1.54, 1.8)]]; [F.tour((x, .765, z), [(r, 0), (r, h), (0, h + .01)], 8, 'plastique', c) for x, z, r, h, c in ((-.4, .05, .04, .12, ROSE), (-.28, .1, .03, .08, ORO), (.3, .08, .045, .06, '#4a3a9a'), (.42, .0, .03, .16, IVOIRE))]; return F
@meuble(None, ombre=False)
def ampoule(): F = Forme(); F.cyl((0, -.5, 0), (0, 0, 0), .007, n=4, col=SOMBRE); F.cyl((0, -.56, 0), (0, -.48, 0), .022, n=7, mat='metal', col=METAL); F.boule((0, -.63, 0), (.05, .065, .05), 9, 'uni', '#fff0cf', lueur=1.); return F
@meuble(None)
def cadre_carte(): F = Forme(); F.boite((0, 0, 0), (1.06, 1.42, .06), 'bois', '#5a2f2c', .02); F.boite((0, 0, .02), (.98, 1.34, .05), 'metal', ORO, .01); F.boite((0, 0, .03), (.9, 1.26, .05), 'uni', '#17121f', .004); return F
@meuble(None)
def fantome_nappe(h=1.95):
    """Une nappe blanche, debout, sans personne dessous."""
    F = Forme(); n = 26; A = np.linspace(0, 2 * pi, n, endpoint=False); V = [(0, h, 0)]; K = [(.13, h - .04, 0), (.17, h - .2, .004), (.2, h - .42, .012), (.3, h - .6, .02), (.33, h * .45, .04), (.44, .03, .07)]
    for r, y, w in K: V += [(math.cos(a) * (r + w * math.sin(a * 7)), y + (.05 * math.sin(a * 7) if y < .1 else 0), math.sin(a) * (r * .8 + w * math.sin(a * 7))) for a in A]
    I = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for j in range(len(K) - 1): a = 1 + j * n; I += [t for i in range(n) for t in ((a + i, a + (i + 1) % n, a + n + (i + 1) % n), (a + i, a + n + (i + 1) % n, a + n + i))]
    F.mail(V, I, 'tissu', '#f1ecf6', True, 70); [F.boule((s * .055, h - .2, .125), (.028, .05, .02), 7, 'uni', ENC) for s in (-1, 1)]; return F
@meuble(None)
def arbre_noir(h=6., graine=0):
    F = Forme(); g = np.random.default_rng(graine + 40); P_ = [np.array([0., -.3, 0])]; d = np.array([g.uniform(-.1, .1), 1., g.uniform(-.1, .1)])
    for i in range(5): P_.append(P_[-1] + d * h / 5); d = d + g.uniform(-.28, .28, 3) * (1, .1, 1)
    F.tube(P_, [.2, .15, .12, .09, .06, .02], 7, 'ecorce', '#2a2238')
    for i in range(9): k = g.uniform(1.6, 4.6); q = int(k); o = P_[q] + (P_[q + 1] - P_[q]) * (k - q); a = i * 2.4 + g.uniform(-.4, .4); l = (5.4 - k) * .42 * g.uniform(.7, 1.2); u = np.array([math.cos(a), .45, math.sin(a)]); m_ = o + u * l * .55; F.tube([o, m_, m_ + (u + g.uniform(-.5, .5, 3)) * l * .6], [.055, .032, .006], 4, 'ecorce', '#2a2238'); F.tube([m_, m_ + (np.array([-math.sin(a), .7, math.cos(a)])) * l * .4], [.025, .004], 3, 'ecorce', '#2a2238')
    return F
@meuble(None)
def clef_coulisses(): F = Forme(); F.tube([(math.cos(a) * .05, .2 + math.sin(a) * .05, 0) for a in np.linspace(0, 2 * pi, 13)], .009, 5, 'metal', ORO, bouts=False); F.cyl((0, .15, 0), (0, -.04, 0), .01, n=6, mat='metal', col=ORO); [F.boite((.022, y, 0), (.036, .018, .012), 'metal', ORO, .002) for y in (-.03, .0)]; F.prisme([(math.cos(pi / 2 + k * pi / 5) * (.075 if k % 2 == 0 else .032) + .07, math.sin(pi / 2 + k * pi / 5) * (.075 if k % 2 == 0 else .032) + .08) for k in range(10)], .012, 'metal', ROUGE, 'z', lueur=.2); return F
@meuble(None)
def coupe_vin(): F = Forme(); F.tour((0, 0, 0), [(0, 0), (.05, 0), (.05, .01), (.008, .02), (.008, .1), (.045, .16), (.04, .24), (.036, .235), (0, .12)], 10, 'faience', '#cfd8ff'); F.cyl((0, .15, 0), (0, .2, 0), .036, .041, 10, 'uni', '#b01f3c'); return F
@meuble(None)
def siege(h=.48, col=VIN): F = Forme(); F.cyl((0, h - .07, 0), (0, h, 0), .17, n=12, mat='cuir', col=col); F.cyl((0, .02, 0), (0, h - .06, 0), .025, n=6, mat='metal', col=ORO2); F.cyl((0, 0, 0), (0, .025, 0), .18, .16, 12, 'metal', ORO2); return F
# ── poche de Miller ──
@meuble(None, ombre=False)
def roue_geante(R=8.):
    """Roulette géante, debout derrière le vide, comme un astre."""
    F = Forme(); a = np.linspace(0, 2 * pi, 38); [F.tube([(math.cos(t) * r, math.sin(t) * r, z) for t in np.linspace(0, 2 * pi, 49)], e, 6, 'metal', c, bouts=False, lueur=l) for r, e, z, c, l in ((R, .32, 0, ORO, 0), (R * .74, .16, .1, ORO, 0), (R * .4, .2, .2, ORO, 0), (R * 1.03, .07, .3, BLEU, .7), (R * .57, .05, .25, '#7fb4ff', .6))]
    for i in range(37):
        for r0, r1, c, l, z in ((.76, .98, '#1fae7a' if i == 0 else '#8a1f34' if i % 2 else '#15101f', .12, 0), (.42, .72, '#241a3a' if i % 2 else '#2f2350', .05, .05)): F.quad(*[(math.cos(b) * r * R, math.sin(b) * r * R, z) for b, r in ((a[i], r0), (a[i], r1), (a[i + 1], r1), (a[i + 1], r0))], 'uni', c, lueur=l, double=True)
    F.boule((0, 0, .2), (R * .38, R * .38, .7), 20, 'metal', '#2a2050'); F.boule((0, 0, .75), (R * .2, R * .27, .4), 14, 'uni', BLEU, .55); F.boule((0, 0, 1.05), (R * .06, R * .21, .2), 10, 'uni', ENC)
    for k in range(4): t = k * pi / 2 + .4; F.tube([(math.cos(t) * R * .36, math.sin(t) * R * .36, .5), (math.cos(t) * R * .7, math.sin(t) * R * .7, .5)], [.3, .16], 7, 'metal', ORO); F.boule((math.cos(t) * R * .7, math.sin(t) * R * .7, .5), .4, 9, 'metal', ORO)
    return F
@meuble()
def de_geant(t=1.6, col=IVOIRE, pts=ENC):
    F = Forme(); F.boite((0, t / 2, 0), (t, t, t), 'faience', col, t * .09); q = t * .26; r = t * .075; N = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 0)], 6: [(-1, 1), (1, 1), (-1, -1), (1, -1), (-1, 0), (1, 0)]}
    for n, ax, s in ((1, 1, 1), (2, 2, 1), (5, 2, -1), (3, 0, 1), (4, 0, -1)):
        for u, w in N[n]: c = [0, t / 2, 0]; c[ax] += s * t * .5; o = [i for i in range(3) if i != ax]; c[o[0]] += u * q; c[o[1]] += w * q; e = [r, r, r]; e[ax] = .02; F.boule(c, e, 8, 'uni', ROUGE if n == 1 else pts)
    return F
@meuble(None)
def carte_geante(img='carte0', h=3.4): F = Forme(); l = h * .7; F.boite((0, 0, 0), (l, h, .07), 'papier', IVOIRE, .03); F.panneau_image((0, 0, .04), l * .93, h * .95, img); F.panneau_image((0, 0, -.04), l * .93, h * .95, 'carte_dos', 180); return F
@meuble(None)
def case_plate(c='#ddd3e6', e=.5): F = Forme(); F.boite((0, -e / 2, 0), (2.94, e, 2.94), 'pierre', c, .06); return F
@meuble('propre')
def porte_seule():
    F = Forme(); [F.boite((s * .75, 1.3, 0), (.2, 2.6, .3), 'bois', '#241a34', .02) for s in (-1, 1)]; F.boite((0, 2.65, 0), (1.9, .24, .36), 'bois', '#241a34', .03); F.boite((0, 1.27, 0), (1.32, 2.5, .08), 'bois', '#100b18', .01); [F.boite((0, y, .05), (.9, .8, .03), 'bois', '#1c1430', .02) for y in (.65, 1.75)]; F.boule((.52, 1.2, .1), .05, 8, 'metal', BLEU); return F
@meuble(None)
def fusil_miller():
    F = Forme(); F.boite((0, 0, .1), (.06, .1, .7), 'metal', '#2a2f4a', .012); F.boite((0, -.02, -.36), (.05, .14, .3), 'metal', '#1c2036', .012, (6, 0, 0)); F.cyl((0, .02, .45), (0, .02, .86), .022, n=8, mat='metal', col='#59617a'); F.cyl((0, .02, .84), (0, .02, .92), .034, n=8, mat='metal', col='#2a2f4a'); F.boite((0, -.13, .02), (.045, .18, .09), 'metal', '#1c2036', .008, (-12, 0, 0)); F.cyl((0, .1, -.05), (0, .1, .2), .03, n=8, mat='metal', col='#2a2f4a'); F.boite((.034, .0, .2), (.006, .03, .34), 'uni', BLEU, .002, lueur=.9); F.boite((-.034, .0, .2), (.006, .03, .34), 'uni', BLEU, .002, lueur=.9); return F
@meuble(None)
def eclat_rouge(): F = Forme(); F.mail([(0, .16, 0), (.05, .02, .03), (-.045, .03, .035), (0, .0, -.05), (.012, -.13, 0)], [(0, 2, 1), (0, 1, 3), (0, 3, 2), (4, 1, 2), (4, 3, 1), (4, 2, 3)], 'uni', '#ff2a3a', False, lueur=.95); return F
@meuble(None)
def prothese(): F = Forme(); F.cyl((0, .0, 0), (0, .16, 0), .07, .06, 9, 'metal_peint', '#3a3548'); F.cyl((0, .16, 0), (0, .5, 0), .028, n=8, mat='metal', col='#cfc8da'); [F.tube([(math.cos(t) * .045, .18 + t * .012, math.sin(t) * .045) for t in np.linspace(0, 24, 40)], .008, 4, 'metal', '#8a859c')]; F.boite((0, .55, .05), (.11, .09, .27), 'metal_peint', '#c2303e', .03); return F

@meuble(None)
def pioche():
    F = Forme(); F.cyl((0, -.42, 0), (0, .78, 0), .026, .022, 8, 'metal_peint', '#2a2f48'); [F.cyl((0, y, 0), (0, y + .05, 0), .034, n=8, mat='caoutchouc' if 0 else 'metal_peint', col='#151828') for y in (-.38, -.28, -.18, -.08)]; F.boite((0, .8, 0), (.11, .13, .12), 'metal_peint', '#3a4268', .02)
    F.prisme([(.05, .76), (.3, .8), (.62, .62), (.36, .87), (.05, .86)], .05, 'metal', '#c8d2ee', 'z'); F.prisme([(-.05, .76), (-.05, .86), (-.36, .87), (-.62, .62), (-.3, .8)], .05, 'metal', '#c8d2ee', 'z')
    F.boite((0, .8, .065), (.05, .05, .012), 'uni', BLEU, lueur=1.); F.boite((0, .8, -.065), (.05, .05, .012), 'uni', BLEU, lueur=1.); return F

@meuble(None)
def telephone():
    F = Forme(); F.boite((0, 0, 0), (.075, .15, .012), 'metal_peint', '#241c38', .008); F.boite((0, 0, .0072), (.064, .134, .001), 'uni', '#dfe8ff', lueur=.9); F.cyl((.02, .055, -.009), (.02, .055, -.005), .008, n=8, mat='uni', col='#ffffff', lueur=1.); return F

@meuble(None, ombre=False)
def oeil_bleu(iris=BLEU, blanc='#0c1c44'):
    F = Forme()
    for k, z, c, lu in ((1.12, 0., ENC, 0), (1., .012, blanc, .6)):
        with F.la((0, 0, z)): F.prisme([(x * k, y * k) for x, y in amande(.5, .26)], .01, 'uni', c, 'z', lueur=lu)
    for r, z, c, lu in ((.215, .03, iris, .95), (.15, .036, mel(iris, '#ffffff', .5), 1.)): F.cyl((0, 0, z - .02), (0, 0, z), r, n=18, mat='uni', col=c, lueur=lu)
    with F.la((0, 0, .038)): F.prisme(amande(.04, .17, 12), .008, 'uni', ENC, 'z')
    return F
# ═════ le lieu ═════
NAPPES = [(-9.2, 4.6), (-8.9, 10.4), (-8.7, 15.8), (-8.9, 21.6), (-2.9, 21.4), (3.4, 21.6), (8.6, 21.2), (8.9, 15.2), (8.7, 9.2), (8.4, 4.4), (2.8, 5.0), (-2.6, 6.4)]
BJ = (0, 13.)
def salle(m, P, g):
    H = 7.2; z = m.zones[0]; m.z = 0; V = ('velours', '#5c1f3c'); B = (1.25, 'bois', '#4a2430')
    m.sol(-15, 0, 15, 31, 0, 'moquette', '#46203c'); m.plafond(-15, 0, 15, 31, H, 'platre', '#2c1c38')
    m.mur((15, 0), (-15, 0), H, trous=[(13.6, 16.4, 0, 2.9)], A=V, bas=B, ep=.3, plinthe='#2c1420'); m.mur((-15, 0), (-15, 31), H, A=V, bas=B, ep=.3, plinthe='#2c1420'); m.mur((15, 31), (15, 0), H, A=V, bas=B, ep=.3, plinthe='#2c1420'); m.mur((-15, 31), (15, 31), H, trous=[(1.6, 3., 0, 2.3)], A=V, bas=B, ep=.3, plinthe='#2c1420')
    F = m.fixe
    # moquette à losanges
    for i in range(15):
        for j in range(12):
            x, zz = -14 + 2 * i, 1.4 + 2 * j; c = (ORO2, '#6a2f5c', '#2c1f4a')[(i + 2 * j) % 3]; F.quad((x - .62, .004, zz), (x, .004, zz + .9), (x + .62, .004, zz), (x, .004, zz - .9), 'moquette', c)
            (i + j) % 2 and F.quad((x + .8, .005, zz + 1), (x + 1, .005, zz + 1.2), (x + 1.2, .005, zz + 1), (x + 1, .005, zz + .8), 'moquette', ORO)
    [F.boite((0, H - .16, zz), (30, .34, .3), 'bois', '#341a26', .03) for zz in (5, 10.2, 15.4, 20.6)]; [F.boite((x, H - .12, 13), (.24, .26, 26), 'bois', '#341a26', .03) for x in (-6, 6)]
    for i in range(7):
        for s in (-1, 1): P('pilastre', (s * 14.85, 0, .8 + i * 4.9), -90 * s, solide=False)
    [P('pilastre', (x, 0, .15), 0, solide=False) for x in (-11, -5.6, -2.4, 2.4, 5.6, 11)]
    # balcons
    for s in (-1, 1):
        F.boite((s * 13.1, 3.62, 12), (3.8, .24, 24), 'bois', '#3a1e2a', .02); F.boite((s * 11.2, 3.62, 12), (.16, .42, 24), 'bois', ORO2, .02); [P('balustre', (s * 11.25, 3.74, 2 + k * 4), 90, solide=False, l=4.) for k in range(6)]
        [P('pilier_jetons', (s * 11.1, 0, zz), 0, h=3.5, ray=.42, graine=k % 3) for k, zz in enumerate((2., 7.4, 12.8, 18.2, 23.4))]; F.boite((s * 13.1, 4.6, 24.1), (3.8, 2., .2), 'bois', '#3a1e2a', .03)
        for k in range(8): zz = 1.7 + k * 2.85; q = int(g.integers(6)); P('convive', (s * 12.3, 3.74, zz), -90 * s + g.uniform(-24, 24), solide=False, k=q, col=HABIT[q], tete=1); P('siege', (s * 12.35, 3.74, zz))
        [P('lampe_table', (s * 13.6, 4.4, zz)) for zz in (4.5, 10.5, 16.5, 21.5)]; [P('table_ronde', (s * 13.6, 3.74, zz), ray=.4, h=.66, solide=False) for zz in (4.5, 10.5, 16.5, 21.5)]
        for zz in (4.5, 13.5, 21.5): m.lampe((s * 13.4, 5.4, zz), '#ff9a5a', 1.5, 'or')
        [P('neon_fig', (s * 14.8, 5.6, zz), -90 * s, f=f, e=.62, col=c, solide=False) for zz, f, c in ((6.6, 'pique', '#7fa8ff'), (12.2, 'coeur', ROUGE), (17.8, 'trefle', '#58f0a0'), (2.4, 'carreau', AMBRE))]
    # la scène
    m.z = 0; SC = '#6a3a34'; F.boite((0, .5, 27.5), (15, 1., 7), 'parquet', SC, .02); m.bloc((0, .5, 27.5), (15, 1., 7)); F.boite((0, 1.01, 24.06), (15.1, .1, .24), 'metal', ORO, .02); [F.boule((x, 1.1, 24.02), (.07, .09, .07), 7, 'uni', '#ffe6b8', lueur=.95) for x in np.linspace(-7, 7, 15)]; F.boite((0, .5, 23.98), (14.8, .7, .06), 'bois', '#4a1f34', .02); [F.boite((x, .5, 23.94), (.9, .5, .04), 'bois', '#7a2f4a', .02) for x in np.linspace(-6.4, 6.4, 9)]
    for s in (-1, 1): F.boite((s * 7.7, 3.6, 24.4), (.7, 7.2, .7), 'bois', '#4a1f34', .05); F.boite((s * 7.7, 3.6, 24.02), (.36, 6.6, .1), 'metal', ORO2, .02); F.boite((s * 11.4, 3.6, 24.6), (7.2, 7.2, .2), 'velours', '#4a1a34', .01); m.bloc((s * 11.35, 2, 24.6), (.01, .01, .01))
    m.z = 0; P('grand_rideau', (-7.3, 1, 24.9), 0, l=4.6, h=5.4, resserre=.5, solide=False); P('grand_rideau', (7.3, 1, 24.9), 180, l=4.6, h=5.4, resserre=.5, solide=False); P('lambrequin', (0, 6.6, 24.5), 180, l=14.6, h=1.5, solide=False); P('grand_rideau', (-7.4, 1, 30.4), 0, l=14.8, h=5.8, resserre=0., col='#3a1a5a', solide=False); P('neon_mot', (0, 4.2, 30), 180, h=1.15, solide=False)
    P('batterie', (0, 1, 28.6), 180); P('piano', (-5., 1, 27.6), 140); P('enceinte', (6.3, 1, 25.7), 200, h=1.7); P('enceinte', (-6.6, 1, 25.6), 160, h=1.7); P('pied_micro', (0, 1, 25.6), 180); P('guitare', (3.4, 1, 28.2), 200, solide=False); P('tabouret', (-4.4, 1, 26.7), h=.52); P('caisse', (4.8, 1, 29.4), 15, t=.8)
    [m.lampe((x, 6.7, 25.4), c, 15., 'scene', 'spot', dir=(d, -1, .42), cone=58, r=.12) for x, d, c in ((-4.6, .4, '#c04cff'), (4.6, -.4, '#ff4f9a'))]; m.lampe((0, 6.6, 25), '#ffd9b0', 14., 'scene', 'spot', dir=(0, -1, .28), cone=46, r=.1); m.lampe((0, 4.8, 28.8), ROSE, 2.4, 'scene'); [m.lampe((x, 6.7, 16.5), c, 46., 'scene', 'spot', dir=(-x * .05, -.52, 1), cone=50, r=.12) for x, c in ((-5, '#b46cff'), (5, '#ff7ab8'), (0, '#ffe0c0'))]; m.lampe((0, 1.5, 23.4), '#ff8ac0', 1.4, 'scene'); [m.lampe((x, 1.3, 23.6), '#ffb070', .8, 'or') for x in (-5, 5)]
    # tables
    P('table_bj', (BJ[0], 0, BJ[1])); P('roulette', (-4.7, 0, 9.6), 12); P('roulette', (5.6, 0, 17.4), 170); P('table_poker', (5.4, 0, 8.6), 20); P('table_poker', (-5.6, 0, 17.8), 60, graine=1, col='#5a1f34'); P('table_poker', (-6.2, 0, 2.9), 10, graine=2, col=FEUTRE); P('table_poker', (5.8, 0, 2.6), 40, graine=3)
    for x, zz, c in ((0, 12.9, '#ffd39a'), (-4.4, 9.6, '#ffbf80'), (5.2, 17.4, '#ffbf80'), (5.4, 8.6, '#ffb888'), (-5.6, 17.8, '#ffb888'), (-6.2, 2.9, '#ffc08a'), (5.8, 2.6, '#ffc08a')): P('suspension', (x, H, zz), h=4.1 if x else 3.7, col=VIN); m.lampe((x, 2.72 if x else 3.1, zz), c, 3.6 if x else 9., 'or', r=.1, halo=.5)
    assis = lambda x, zz, r, tete=0, h=.5: (P('convive', (x, h - .5, zz), r, solide=False, k=(q := int(g.integers(6))), col=HABIT[q], tete=tete), P('siege', (x, 0, zz), h=round(h - .02, 2)))
    global TETES; TETES = []
    def joueur(x, zz, vers, h=.5): r = math.degrees(math.atan2(vers[0] - x, vers[1] - zz)); assis(x, zz, r, h=h); TETES.append((round(x, 2), round(zz, 2), round(h - .5 + 1.12, 2), int(g.integers(6)), round(math.radians(r), 2)))
    for (x, zz), n, a0, R in (((5.4, 8.6), 3, .6, 1.35), ((-5.6, 17.8), 4, .5, 1.35), ((-6.2, 2.9), 3, .2, 1.35), ((5.8, 2.6), 4, .9, 1.35)): [joueur(x + math.cos(a0 + i * 2 * pi / n) * R, zz + math.sin(a0 + i * 2 * pi / n) * R, (x, zz)) for i in range(n)]
    [joueur(x, zz, q) for x, zz, q in ((-3.2, 8.2, (-3.6, 9.6)), (-4.7, 8.1, (-4.7, 9.6)), (-3.9, 11.1, (-4, 9.6)), (6.4, 18.9, (6.3, 17.4)), (4.4, 18.7, (4.4, 17.4)), (4.6, 16., (4.6, 17.4)), (-1.75, 12.1, (-.8, 13.1)), (1.75, 12.1, (.8, 13.1)))]
    # alcôves à l'ouest, bar à l'est
    for k, zz in enumerate((5.2, 10.4, 15.6, 20.8)): P('banquette', (-13.1, 0, zz), 90, R=1.35, col=(VIN, '#3a2a66')[k % 2]); F.boite((-13.4, .95, zz + 2.6), (2.7, 1.9, .14), 'bois', '#4a2430', .03); m.bloc((-13.4, .95, zz + 2.6), (2.7, 1.9, .14)); P('bougie', (-13., .74, zz), n=3); m.lampe((-13., 1.7, zz), '#ff9a50', .9, 'or'); [joueur(-13.1 + dx, zz + dz, (-12.6, zz)) for dx, dz in (((-.75, -.6), (-.75, .7)) if k % 2 == 0 else ((-.9, .1),))]
    P('comptoir', (11.7, 0, 12), -90, l=10., prof=.7, h=1.08, col='#5a2f38'); [P('etagere_bar', (14.72, 0, zz), -90, l=5., graine=k) for k, zz in enumerate((9.5, 14.5))]; [m.lampe((13.4, 2.3, zz), c, 1.7, 'or') for zz, c in ((8, '#ff7ab0'), (12, AMBRE), (16, '#ff7ab0'))]; [joueur(10.75, zz, (11.7, zz), .74) for zz in (8.6, 10.6, 14.2)]; [P('siege', (10.8, 0, zz), h=.72) for zz in (9.6, 12.2, 15.6)]
    [P('machine_sous', (x, 0, .7), 0, col=c, graine=k % 3) for k, (x, c) in enumerate(((-13.6, VIN), (-12.6, '#3a2c66'), (-9.9, VIN), (-8.9, '#1f5a50'), (8.9, '#3a2c66'), (9.9, VIN), (12.6, '#1f5a50'), (13.6, VIN)))]; [m.lampe((x, 2.1, 1.6), '#ff70a0', 1.1, 'or') for x in (-11.4, 11.4)]
    [P('gueridon_nappe', (x, 0, zz), g.uniform(0, 360)) for x, zz in NAPPES]; P('lustre_cartes', (0, 5.6, 7.6), solide=False, R=1.9); P('lustre_cartes', (0, 5.7, 18.6), solide=False, R=1.5, n=20, graine=2); [m.lampe((0, 5.1, zz), '#ffc890', 4.2, 'or', r=.4, halo=1.1) for zz in (7.6, 18.6)]
    [P('neon_fig', (x, 5.2, .22), 0, f=f, e=.7, col=c, solide=False) for x, f, c in ((-8.2, 'coeur', ROSE), (8.2, 'pique', '#7fa8ff'))]; [P('affiche', (x, 2.5, .2), 0, img=f'carte{k}', l=.9) for k, x in enumerate((-4, 4, -7.2, 7.2))]; P('enseigne', (0, 3.4, .22), 0, img='casino', l=1.7, h=.8, lueur=.5); [P('affiche', (-14.82, 2.6, zz), 90, img=f'carte{k}', l=.8) for k, zz in enumerate((7.8, 13., 18.2))]
    # accès des coulisses
    P('enseigne', (-12.7, 2.62, 30.82), 180, img='interdit', l=.6, h=.42, lueur=.4); P('caisse', (-14.2, 0, 26.4), 10, t=.9); P('caisse', (-14.1, 0, 27.5), -14, t=.7); P('portant', (-9.6, 0, 26.2), 90); P('tonneau', (-14.3, 0, 29.4)); P('mannequin', (-9.4, 0, 29.6), 200, solide=True); m.lampe((-12.6, 2.9, 29.8), '#ff5a6a', 1.1, 'or'); m.lampe((-12.2, 3.0, 26.6), '#ffb070', .9, 'or')
    F.boite((-12.7, .01, 30.2), (2., .02, 1.4), 'moquette', VIN, .004); P('grand_rideau', (-10.6, 0, 24.75), 180, l=3.6, h=3.6, resserre=.55, solide=False)
    for p, c in (((-8, 4.5, 6), '#5a8cff'), ((8, 4.5, 6), '#5a8cff'), ((-7, 4.5, 18), '#5a8cff'), ((7, 4.5, 18), '#5a8cff')): m.lampe(p, c, 3., 'bleu', r=.3)
    for p in ((-10, 3.2, 12), (10, 3.2, 12), (0, 5, 3)): m.lampe(p, '#ff2a3a', 2.8, 'rouge', r=.3)
def branche(m, P, dx, dz, bout):
    """Couloir coudé : identique au début et à la fin, à la translation T près."""
    F = m.fixe; X = lambda x: x + dx; Z = lambda z: z + dz; MU = ('platre', '#6d5f86'); BA = (1.1, 'bois', '#4a2a3e'); H = 3.1
    m.mur((X(-31.6), Z(3.2)), (X(-38), Z(3.2)), H, A=MU, bas=BA); m.mur((X(-38), Z(0)), (X(-31.6), Z(0)), H, A=MU, bas=BA)
    P('portant', (X(-36.7), 0, Z(.62)), 0); P('radiateur', (X(-33.6), 0, Z(3.05)), 180, l=1.2); P('affiche', (X(-35.4), 1.65, Z(3.1)), 180, img='club', l=.5, h=.5); P('ampoule', (X(-34.8), H, Z(1.6)), solide=False); m.lampe((X(-34.8), H - .7, Z(1.6)), '#ffca90', .62, 'or', halo=.35); m.lampe((X(-34.8), H - .5, Z(1.6)), '#4a7cff', 1.1, 'bleu'); m.lampe((X(-34.8), H - .5, Z(1.6)), '#ff2a3a', 1.2, 'rouge')
def coulisses(m, P, g):
    H = 3.1; m.z = 1; MU = ('platre', '#6d5f86'); BA = (1.1, 'bois', '#4a2a3e'); F = m.fixe; D = lambda z: (z - .475, z + .475, 0, 2.12)
    # sols et plafonds : souche d'avant, branche A, couloir, branche B, souche d'après
    for x0, z0, x1, z1 in ((-41.2, -5.6, -38, 3.2), (-38, 0, -31.6, 3.2), (-31.6, 0, -28.4, 29.2), (-28.4, 26, -22, 29.2), (-22, 26, -18.8, 34.8)): m.sol(x0, z0, x1, z1, 0, 'parquet', '#6f5868'); m.plafond(x0, z0, x1, z1, H, 'dalle', '#6a6078')
    [F.boite((x, .006, (a + b) / 2), (1.5, .012, b - a), 'moquette', VIN, .002) for x, a, b in ((-30, .2, 29), (-39.6, -5.6, 3), (-20.4, 26.2, 34.8))]; [F.boite((x + s * .7, .008, (a + b) / 2), (.05, .012, b - a), 'moquette', ORO, .002) for x, a, b in ((-30, .2, 29), (-39.6, -5.6, 3), (-20.4, 26.2, 34.8)) for s in (-1, 1)]; [F.boite((x, .005, z), (8.4, .012, 1.5), 'moquette', VIN, .002) for x, z in ((-35.2, 1.6), (-25.6, 27.6))]
    branche(m, P, 0, 0, 0); branche(m, P, *T, 1)
    m.mur((-41.2, 3.2), (-38, 3.2), H, A=None, B=MU, bas=(None, BA))
    m.mur((-41.2, 3.2), (-41.2, -5.6), H, A=MU, bas=BA)
    m.mur((-38, -5.6), (-38, 0), H, A=MU, bas=BA); m.mur((-41.2, -5.6), (-38, -5.6), H, A=MU, bas=BA)
    m.mur((-31.6, 29.2), (-31.6, 3.2), H, trous=[D(29.2 - 24.2), D(29.2 - 18.), D(29.2 - 11.8), D(29.2 - 5.6)], A=MU, bas=BA); m.mur((-28.4, 0), (-28.4, 26), H, A=MU, bas=BA); m.mur((-31.6, 0), (-28.4, 0), H, A=MU, bas=BA)
    m.mur((-18.8, 26), (-18.8, 34.8), H, A=MU, bas=BA); m.mur((-22, 34.8), (-22, 29.2), H, A=MU, bas=BA); m.mur((-18.8, 34.8), (-22, 34.8), H, A=MU, bas=BA); m.mur((-22, 26), (-18.8, 26), H, A=MU, bas=BA)
    m.mur((-28.4, 29.2), (-31.6, 29.2), H, A=MU, bas=BA)
    for k, z in enumerate((5.6, 11.8, 18., 24.2)): F.boite((-31.9, 1.06, z), (.1, 2.1, .95), 'uni', ENC, .004); [F.boite((-31.52, y, z + s), (.05, h, w), 'bois', '#2c1a2c', .008) for y, h, s, w in ((1.06, 2.16, -.53, .1), (1.06, 2.16, .53, .1), (2.16, .1, 0, 1.16))]; P('loge_etoile', (-31.5, 2.42, z), 90, num=k, solide=False)
    for z in (4., 9.4, 14.8, 20.2, 25.4, -3.2 + 0): x = -30 if z > 0 else -39.6; P('ampoule', (x, H, z), solide=False); m.lampe((x, H - .7, z), '#ffca90', .7, 'or', halo=.35); m.lampe((x, H - .4, z), '#4a7cff', 1.3, 'bleu'); m.lampe((x, H - .4, z), '#ff2a3a', 1.4, 'rouge')
    P('ampoule', (-20.4, H, 30.), solide=False); m.lampe((-20.4, H - .7, 30.), '#ffca90', .7, 'or', halo=.35)
    [F.tube([(x, H - .16, z0), (x, H - .16, z1)], .06, 7, 'metal', '#6a5f78') for x, z0, z1 in ((-28.65, .1, 25.9), (-31.4, 3.3, 29.1))]; [F.tube([(-28.65, H - .34, .1), (-28.65, H - .34, 25.9)], .035, 6, 'metal', '#8f4a3a')]
    P('coiffeuse', (-28.68, 0, 7.4), -90); P('chaise', (-29.35, 0, 7.4), 90); P('commode', (-28.7, 0, 13.6), -90, l=1.2); P('caisse', (-28.9, 0, 21.4), 8, t=.7); P('caisse', (-28.85, .7, 21.4), 30, t=.45); P('extincteur', (-28.52, .7, 17.2), -90); P('affiche', (-28.49, 1.7, 11.2), -90, img='bal', l=.55); P('affiche', (-28.49, 1.7, 19.), -90, img='affiche_ville', l=.55); P('affiche', (-31.5, 1.65, 14.9), 90, img='silence', l=.5); P('affiche', (-31.5, 1.65, 8.7), 90, img='dessin4', l=.4)
def poche(m, P, g):
    m.z = 2; F = m.fixe; X0, Z0 = CX - 18, CZ - 15; C = ('#d9cfe4', '#2c2444')
    for i in range(12):
        for j in range(10):
            x, z = X0 + 1.5 + 3 * i, Z0 + 1.5 + 3 * j; F.boite((x, -.25, z), (2.97, .5, 2.97), 'pierre', nuance(C[(i + j) % 2], g.uniform(.9, 1.06)), .03)
    m.sol(X0, Z0, X0 + 36, Z0 + 30, -.004, 'pierre', '#1a1430')
    for i in range(46):  # tranche brisée et débris au bord
        a = g.uniform(0, 4); k = int(a); u = a - k; x, z = ((X0 + 36 * u, Z0 - .4), (X0 + 36.4, Z0 + 30 * u), (X0 + 36 * u, Z0 + 30.4), (X0 - .4, Z0 + 30 * u))[k]; t = g.uniform(.5, 1.5); F.boite((x, -.5 - g.uniform(0, 1.6), z), (t, t * .6, t * .9), 'pierre', nuance(C[i % 2], .7), .04, (g.uniform(-24, 24), g.uniform(0, 90), g.uniform(-24, 24)))
    V, I = [], []; n = 40; R = [(1., -.5), (.86, -2.4), (.62, -5.), (.34, -8.5), (.05, -13.)]; rr = np.random.default_rng(3)
    for q, y in R:
        for i in range(n): t = i / n * 4; k = int(t); u = t - k; x, z = ((-18 + 36 * u, -15), (18, -15 + 30 * u), (18 - 36 * u, 15), (-18, 15 - 30 * u))[k]; j_ = 1 + (rr.uniform(-.14, .1) if y < -.6 else 0); V.append((CX + x * q * j_, y + (rr.uniform(-.7, .7) if y < -.6 else 0), CZ + z * q * j_))
    for a in range(len(R) - 1): I += [t for i in range(n) for t in ((a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n), (a * n + i, (a + 1) * n + (i + 1) % n, (a + 1) * n + i))]
    F.mail(V, I, 'roche', '#3a2f58', False)
    for k, (x, z) in enumerate(((-11, -7.5), (11, -7.5), (-11, 7.5), (11, 7.5))): P('pilier_jetons', (CX + x, 0, CZ + z), 0, h=(6.4, 4.2, 5., 7.2)[k], ray=1.05, graine=k, casse=1)
    P('roue_geante', (CX, 9.5, CZ + 28), 180, 1.45, solide=False); P('porte_seule', (CX, 0, CZ - 14.4), 0)
    for k in range(20): a = k * 2.4 + .3; r = 21 + 9 * g.random(); y = g.uniform(-3, 13); P('carte_geante', (CX + math.cos(a) * r * 1.1, y, CZ + math.sin(a) * r), (g.uniform(-35, 35), g.uniform(0, 360), g.uniform(-40, 40)), g.uniform(.7, 1.5), solide=False, img=f'carte{k % 4}')
    for k in range(9): a = k * .698 + .5; r = 23 + 5 * g.random(); P('de_geant', (CX + math.cos(a) * r, g.uniform(-3, 9), CZ + math.sin(a) * r), (g.uniform(0, 90), g.uniform(0, 90), g.uniform(0, 90)), g.uniform(.9, 2.2), solide=False)
    for k in range(7): a = k * .9 + .1; P('pilier_jetons', (CX + math.cos(a) * 25, g.uniform(-9, -3), CZ + math.sin(a) * 23), (g.uniform(-20, 20), 0, g.uniform(-20, 20)), h=7., ray=1.3, graine=k % 3, casse=1, solide=False)
    P('lustre_cartes', (CX, 8.2, CZ), solide=False, R=2.6, n=26, graine=5); P('grand_rideau', (CX - 21, -2, CZ + 16), 60, 1.7, l=4.6, h=6.5, resserre=.5, col='#1f2a5a', solide=False); P('grand_rideau', (CX + 21, -2, CZ + 16), 120, 1.7, l=4.6, h=6.5, resserre=.5, col='#1f2a5a', solide=False)
    for p, c, f in (((CX, 7.6, CZ), '#ffd9b0', 5.), ((CX - 11, 5., CZ), '#ffb888', 2.2), ((CX + 11, 5., CZ), '#ffb888', 2.2)): m.lampe(p, c, f, 'or', r=.4)
    for p, f in (((CX, 7, CZ + 19), 26.), ((CX - 15, 6, CZ + 6), 9.), ((CX + 15, 6, CZ + 6), 9.), ((CX, 5.6, CZ - 11), 6.)): m.lampe(p, '#3f78ff', f, 'bleu', r=.5)
    for p, f in (((CX, 6.4, CZ), 11.), ((CX - 14, 5, CZ - 8), 7.), ((CX + 14, 5, CZ - 8), 7.)): m.lampe(p, '#ff2436', f, 'rouge', r=.5)
    for p in ((CX - 9, 6, CZ - 12), (CX + 9, 6, CZ - 12)): m.lampe(p, '#c04cff', 4., 'scene', r=.4)
def foret(m, P, g):
    m.z = 3; F = m.fixe; x0, z0 = 0., -40.; hh = lambda x, z: .16 * np.sin(x * .9) * np.cos(z * .7) + .1 * np.sin(x * 2.3 + z * 1.7) - .1
    m.terrain(x0 - 13, z0 - 13, x0 + 13, z0 + 13, hh, .65, 'terre', '#3a3148')
    for k in range(34): a = k * 2.39996; r = 3.6 + 8.6 * math.sqrt(k / 34); x, z = x0 + math.cos(a) * r, z0 + math.sin(a) * r; P('arbre_noir', (x, float(hh(x, z)) - .1, z), g.uniform(0, 360), g.uniform(.8, 1.4), graine=k % 4, solide=False)
    for k in range(16): a = g.uniform(0, 6.28); r = g.uniform(1.8, 9); x, z = x0 + math.cos(a) * r, z0 + math.sin(a) * r; P(('rocher', 'souche', 'herbe', 'herbe')[k % 4], (x, float(hh(x, z)) - .05, z), g.uniform(0, 360), solide=False, **({'t': .6, 'graine': k % 3} if k % 4 == 0 else {}))
    m.lampe((x0 - 4, 9, z0 - 6), '#4a5cc0', 2.4, 'bleu', r=.6); m.lampe((x0, 1.1, z0), '#ff2436', 1.6, 'rouge', r=.2); m.lampe((x0 + 3, 6, z0 + 5), '#6a5aa0', 1.2, 'or', r=.5)
def casino():
    m = Monde('casino', 7, couches=('or', 'scene', 'bleu', 'rouge'), ciel={'or': (('#3a2c5a', .05), ('#4a2c50', .05), ('#1c1030', .03)), 'scene': (('#4a2a80', .06), ('#7a2a6a', .06), ('#1a1030', .03)), 'bleu': (('#2a4aa0', .10), ('#3a5ac0', .10), ('#141c48', .06)), 'rouge': (('#8a1420', .07), ('#c0203a', .08), ('#38060e', .05))}, volume=(1.2, 1.2), nav=.25); P = Mobilier(m); g = np.random.default_rng(21)
    m.zone('salle', (-15.2, 0, -.2), (15.2, 7.4, 31.2)); m.zone('coulisses', (-41.6, 0, -6), (-18.4, 3.2, 35.2)); m.zone('poche', (CX - 32, -4, CZ - 25), (CX + 32, 15, CZ + 33), ext=True); m.zone('foret', (-14, -1, -54), (14, 9, -26), ext=True)
    salle(m, P, g); coulisses(m, P, g); poche(m, P, g); foret(m, P, g)
    for n, p, r in (('depart', (0, 0, 2.2), 0), ('siege', (0, 0, 11.5), 0), ('croupier', (0, 0, 14.05), 180), ('alice', (-12.4, 0, 2.6), 0)): m.repere(n, p, r)
    for n, p, r in (('bar', (13.2, 0, 12.), -90), ('miroir', (7.4, 0, 12.4), -90), ('coulisse', (-12.7, 0, 30), 180), ('boucle', (-30, 0, 2.2), 0), ('poche', (CX, 0, CZ - 9), 0), ('foret', (0, 0, -40), 0), ('scene', (0, 1, 26.6), 180)): m.repere(n, p, r, **({} if n in ('boucle', 'poche', 'foret') else {'hors': True}))
    for a in (dict(nom='croupier', f='croupier'), dict(nom='croupier_tete', f='croupier_tete'), dict(nom='gant', f='gant'), dict(nom='nappe', f='fantome_nappe'), dict(nom='gueridon_c', f='gueridon_nappe'), dict(nom='mannequin_c', f='mannequin'), dict(nom='mannequin_n', f='mannequin', tete=0, habit='#2a2340'), dict(nom='loge', f='porte', col='#7a3a4a'), dict(nom='porte_c', f='porte_metal', col='#4a3a5a', l=1.4), dict(nom='horloge_c', f='horloge'), dict(nom='chaise_c', f='chaise'), dict(nom='cadre_c', f='cadre_carte'), dict(nom='oeil_bleu', f='oeil_bleu'), dict(nom='oeil_rouge', f='oeil_bleu', iris='#ff2a3a', blanc='#3a0a14'), dict(nom='affiche_c', f='affiche', img='carte2', l=.6), dict(nom='affiche_d', f='affiche', img='carte_dos', l=.6), dict(nom='de', f='de_geant'), dict(nom='case_b', f='case_plate', c='#d9cfe4'), dict(nom='case_n', f='case_plate', c='#2c2444'), dict(nom='fusil', f='fusil_miller'), dict(nom='pioche', f='pioche'), dict(nom='telephone', f='telephone'), dict(nom='eclat', f='eclat_rouge'), dict(nom='prothese', f='prothese'), dict(nom='pile_r', f='pile_jetons', n=5), dict(nom='pile_o', f='pile_jetons', n=5, col=ORO), dict(nom='pile_v', f='pile_jetons', n=5, col='#4a3a9a'), dict(nom='clef_c', f='clef_coulisses'), dict(nom='verre_c', f='coupe_vin'), dict(nom='pieu', f='pieu_encre', h=2.2), dict(nom='porte_noire', f='porte_seule')): n, f = a.pop('nom'), a.pop('f'); P.cle(f, _nom=n, **a)
    for k in range(6): P.cle('tete_c', _nom=f'tete{k}', k=k)
    m.cuire(apercu='apercu' in sys.argv)
if __name__ == '__main__': casino()
