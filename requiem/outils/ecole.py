"""Paper School, l'école. Hall à galerie, couloirs en boucle autour d'un patio, classes, bibliothèque, infirmerie, cantine, gymnase, et au bout, la chambre d'Alice.
ecole.py [apercu]        -> res/lieux/ecole
ecole.py ruine [apercu]  -> res/lieux/ecole_ruine : même plan, mêmes repères ; tout ce qui change passe par RUINE et abime()."""
import sys; from mobilier import *
RUINE = 'ruine' in sys.argv; NOM = 'ecole_ruine' if RUINE else 'ecole'
m = Monde(NOM, 11, couches=('normal', 'nuit', 'panne', 'alarme'), ciel={'nuit': (('#2a3a72', .36), ('#4a4a86', .24), ('#0a0a14', .0))}, volume=(1., .9)); P = Mobilier(m); g = np.random.default_rng(13)
# lieu immense : formes allégées à la source (biseaux invisibles, tuyaux fins trop ronds, coussins)
_bo, _cy, _tu, _to = Forme.boite, Forme.cyl, Forme.tube, Forme.tour
def _boite(s, c, t, mat='uni', col='#ffffff', b=.008, *a, **k): return _bo(s, c, t, mat, col, 0 if b <= .008 or (b <= .014 and min(t) < .13) else b, *a, **k)
def _cyl(s, a, b, r0, r1=None, n=12, *q, **k): return _cy(s, a, b, r0, r1, min(n, 6) if max(r0, r1 or 0) < .035 else n, *q, **k)
def _tube(s, p, r, n=8, *a, **k): return _tu(s, p, r, min(n, 5) if np.max(r) < .03 else n, *a, **k)
def _tour(s, c, profil, n=16, *a, **k): return _to(s, c, profil, min(n, 12) if max(q[0] for q in profil) < .2 else n, *a, **k)
Forme.boite, Forme.cyl, Forme.tube, Forme.tour = _boite, _cyl, _tube, _tour; coussin.__defaults__ = ('tissu', '#6a5a7c', .35, 4, None)
H, HB, HH, HG, HF, SOL = 3.4, 4.4, 7.2, 7., 4.7, -.45  # couloirs, bibliothèque, hall, gymnase, façades basses, sol de la cour
# ── zones ──
ZONES = dict(boucle_n=(-18.6, -10.6, 18.6, -7, H), boucle_s=(-18.6, 7, 18.6, 10.6, H), boucle_o=(-18.6, -7, -15, 7, H), boucle_e=(15, -7, 18.6, 7, H), biblio=(1, -7, 15, 7, HB), hall=(-7, 10.6, 7, 21.6, HH), info=(-13.6, 10.6, -7, 17.6, H), toilettes=(-18.6, 10.6, -13.6, 17.6, H), direction=(7, 10.6, 13.6, 17.6, H), infirmerie=(13.6, 10.6, 22, 17.6, H), classe=(-27.4, 0, -18.6, 10.6, H), maths=(-27.4, -10.6, -18.6, 0, H), musique=(-15.2, -19.6, -5, -10.6, H), coulisses=(-15.2, -26, -5, -19.6, H), couloir_alice=(-18.6, -27.6, -15.2, -10.6, H), alice=(-22.4, -37, -11.4, -27.6, H), gym=(-5, -27.6, 16, -10.6, HG), reserve=(16, -17, 24, -10.6, H), cantine=(18.6, -10.6, 30.6, 4, H), cuisine=(18.6, 4, 30.6, 10.6, H))
[m.zone(n, (a, 0, b), (c, h, d)) for n, (a, b, c, d, h) in ZONES.items()]; m.zone('patio', (-15, 0, -7), (1, 9, 7), ext=True); m.zone('cour', (-22, SOL, 17.6), (26, 10, 38), ext=True); m.zone('rue', (-22, SOL, 38), (26, 9, 47), ext=True)
Z = {z['nom']: i for i, z in enumerate(m.zones)}
def dans(n): m.z = Z[n]; return m.zones[m.z]
# ── finitions : ((matière, couleur) du haut, soubassement) ──
f_ = lambda c, bas=None, mt='platre': ((mt, c), bas)
COUL = f_('#cfc8d6', (1.2, 'metal_peint', '#56688f')); HALL = f_('#d3c9cf', (1.2, 'bois', '#6a4d5a')); CLA = f_('#d8cdbd', (1., 'bois', '#7a6258')); MAT = f_('#c3cddd', (1., 'bois', '#4f5f7c')); MUS = f_('#c9a9ae', (1.1, 'bois', '#5a3a48')); COU = f_('#8d8494'); INF = f_('#dbe4e4', (1.4, 'faience', '#b7cfd2')); DIR = f_('#b9b49c', (1.1, 'bois', '#5c463f')); SUR = f_('#8f97ad', (1., 'metal_peint', '#3e4663')); EAU = f_('#c8ccda', (1.7, 'faience', '#9fb0c4')); BIB = f_('#b7a893', (1.1, 'bois', '#5b4240')); CAN = f_('#dcc9a4', (1.1, 'metal_peint', '#b56f45')); CUI = f_('#d9dce2', (1.9, 'faience', '#c9d2d8')); GYM = f_('#c5c3d4', (2.2, 'bois', '#8a6a58')); RES = f_('#a39cab', None, 'beton'); SOM = f_('#77707f', (1.2, 'metal_peint', '#3b3a52')); ALI = f_('#8b7a88', (.9, 'bois', '#3f313d')); FAC = f_('#94798a', None, 'brique'); PAT = f_('#a08a92', None, 'brique'); DEH = f_('#6d5f70', None, 'brique')
L1, L2 = 1.1, 1.9  # portes simples, doubles
PORTES = {}  # nom : (axe, ligne, centre, largeur)
def mur(axe, c, t0, t1, neg, pos, ouv=(), h=H, y=0., **k):
    """Mur droit. axe 'x' : z = c, de x = t0 à t1 ; 'z' : x = c. neg / pos : finition côté petites / grandes coordonnées (None : rien).
    ouv : ('p', nom, centre, largeur[, hauteur]) porte ; ('f', centre, largeur, bas, haut, côté intérieur ±1[, rideau]) fenêtre ; ('v', centre, largeur, bas, haut) vide."""
    T = []
    for o in ouv:
        if o[0] == 'p':
            _, n, p, l, *hh = o; hh = hh[0] if hh else 2.12; T.append((p - l / 2 - t0, p + l / 2 - t0, 0, hh)); PORTES[n] = (axe, c, p, l); P('cadre_porte', (p, y, c) if axe == 'x' else (c, y, p), 0 if axe == 'x' else 90, l=l, h=hh, col='#5a4c66', ep=.2)
        elif o[0] == 'f':
            _, p, l, b, ht, s, *ri = o; T.append((p - l / 2 - t0, p + l / 2 - t0, b - y, ht - y)); r = (0 if s > 0 else 180) if axe == 'x' else (90 if s > 0 else -90); q = (p, (b + ht) / 2, c) if axe == 'x' else (c, (b + ht) / 2, p); fenetre_mur(m, P, *q, r, l, ht - b, ri[0] if ri else None, nx=max(2, round(l)), ny=max(2, round((ht - b) / .9)))
        else: _, p, l, b, ht = o; T.append((p - l / 2 - t0, p + l / 2 - t0, b - y, ht - y))
    a, b = ((t0, c), (t1, c)) if axe == 'x' else ((c, t0), (c, t1)); A, B = (neg, pos) if axe == 'x' else (pos, neg); L = t1 - t0
    if B is None and A: a, b, A, B, T = b, a, None, A, [(L - q1, L - q0, *r) for q0, q1, *r in T]
    m.mur(a, b, h, y=y, trous=T, A=A and A[0], B=B and B[0], bas=(A and A[1], B and B[1]), **{'cadre': '#6a5a72', **k})
def haut(axe, c, t0, t1, neg, pos, y0, y1, ouv=()): mur(axe, c, t0, t1, neg and (neg[0], None), pos and (pos[0], None), ouv, h=y1 - y0, y=y0, plinthe=None)
# ── sols et plafonds ──
for n, mt, c, pl in (('boucle_n', 'carrelage', '#aba3b8', '#cdc7d8'), ('boucle_s', 'carrelage', '#aba3b8', '#cdc7d8'), ('boucle_o', 'carrelage', '#aba3b8', '#cdc7d8'), ('boucle_e', 'carrelage', '#aba3b8', '#cdc7d8'), ('info', 'lino', '#6d7288', '#a9a9ba'), ('toilettes', 'faience', '#b7c3d0', '#cdc7d8'), ('direction', 'parquet', '#8a6a5c', '#c4b9b9'), ('infirmerie', 'lino', '#a9bdbd', '#d3d6dc'), ('classe', 'parquet', '#a58a76', '#d3cbc6'), ('maths', 'lino', '#8f9cb4', '#cbd0dc'), ('coulisses', 'parquet', '#6f5a58', '#6d6674'), ('couloir_alice', 'lino', '#6a6578', '#837c8c'), ('alice', 'parquet', '#66525a', '#6f6470'), ('reserve', 'beton', '#8b8794', '#8f8998'), ('cantine', 'carrelage', '#c4a98f', '#d6cdc2'), ('cuisine', 'faience', '#a7b2bc', '#cfd2da')):
    z = dans(n); a, b = z['a'], z['b']; m.sol(a[0], a[2], b[0], b[2], 0, mt, c); m.plafond(a[0], a[2], b[0], b[2], H, 'platre' if n in ('direction', 'alice', 'coulisses') else 'dalle', pl)
dans('biblio'); m.sol(1, -7, 15, 7, 0, 'parquet', '#8a6a5a'); m.plafond(1, -7, 15, 7, HB, 'platre', '#b5a79c', trous=[(6, -2.6, 10, 2.6)])
dans('musique'); m.sol(-15.2, -19.6, -5, -10.6, 0, 'parquet', '#93705f'); m.plafond(-15.2, -19.6, -5, -10.6, H, 'dalle', '#c9bcc4', trous=[(-13.4, -17, -11.4, -13.4), (-9, -17, -7, -13.4)])
dans('gym'); m.sol(-5, -27.6, 16, -10.6, 0, 'parquet', '#b08a66'); m.plafond(-5, -27.6, 16, -10.6, HG, 'metal_peint', '#7c7f95')
dans('hall'); m.sol(-7, 10.6, 7, 21.6, 0, 'carrelage', '#b9a9ac'); m.plafond(-7, 10.6, 7, 21.6, HH, 'platre', '#c3b6bd'); m.sol(-7, 10.6, 7, 13.4, 3.6, 'parquet', '#8a6a5c'); m.plafond(-7, 10.6, 7, 13.4, H, 'platre', '#c3b6bd')
# ── murs de la boucle ──
fp = lambda c, s, l=2.4: ('f', c, l, 1., 2.7, s)
mur('x', -7, -15, 1, COUL, PAT, [fp(-13, -1), fp(-10.2, -1), ('p', 'patio_n', -7, L2), fp(-3.8, -1), fp(-1, -1)]); mur('x', 7, -15, 1, PAT, COUL, [fp(-13, 1), fp(-10.2, 1), ('p', 'patio_s', -7, L2), fp(-3.8, 1), fp(-1, 1)]); mur('z', -15, -7, 7, COUL, PAT, [fp(t, -1, 2.6) for t in (-4.8, -1.6, 1.6, 4.8)])
mur('x', -7, 1, 15, COUL, BIB, [('p', 'biblio_n', 8, L2)]); mur('x', 7, 1, 15, BIB, COUL, [('p', 'biblio_s', 8, L2)]); mur('z', 15, -7, 7, BIB, COUL); mur('z', 1, -7, 7, PAT, BIB, [('f', t, 2.8, .9, 3.3, 1, '#4c5a4c') for t in (-4.4, 0, 4.4)], h=HB)
haut('x', -7, 1, 15, None, BIB, H, HB); haut('x', 7, 1, 15, BIB, None, H, HB); haut('z', 15, -7, 7, BIB, None, H, HB)
haut('x', -7, -15, 1, None, PAT, H, HF); haut('z', -15, -7, 7, None, PAT, H, HF); haut('z', 1, -7, 7, PAT, None, HB, HF); haut('x', 7, -15, 1, PAT, None, H, HH)
# portes coupe-feu, à deux coins opposés
mur('x', -7, -18.6, -15, COUL, COUL, [('p', 'cf_no', -16.8, 2.4, 2.6)]); mur('x', 7, 15, 18.6, COUL, COUL, [('p', 'cf_se', 16.8, 2.4, 2.6)])
# mur nord de la boucle
mur('x', -10.6, -18.6, -15.2, SOM, COUL, [('p', 'couloir_alice', -16.9, 2.2, 2.4)]); mur('x', -10.6, -15.2, -5, MUS, COUL, [('p', 'musique', -12.4, L1)]); mur('x', -10.6, -5, 16, GYM, COUL, [('p', 'gym', 1.6, L2, 2.4), ('p', 'gym_e', 12, L2, 2.4)]); mur('x', -10.6, 16, 18.6, RES, COUL, [('p', 'reserve', 17.3, L1)]); mur('x', -10.6, 18.6, 24, RES, CAN); mur('x', -10.6, 24, 30.6, DEH, CAN)
# mur sud
mur('x', 10.6, -18.6, -13.6, COUL, EAU, [('p', 'toilettes', -15.6, L1)]); mur('x', 10.6, -13.6, -7, COUL, SUR, [('p', 'info', -10.2, L1)]); mur('x', 10.6, -7, 7, COUL, HALL, [('v', 0, 6, 0, 2.95)]); mur('x', 10.6, 7, 13.6, COUL, DIR, [('p', 'direction', 10.2, L1)]); mur('x', 10.6, 13.6, 18.6, COUL, INF, [('p', 'infirmerie', 16, L1)]); mur('x', 10.6, 18.6, 22, CUI, INF); mur('x', 10.6, 22, 30.6, CUI, DEH)
# ouest et est
mur('z', -18.6, -10.6, 0, MAT, COUL, [('p', 'maths', -8.2, L1)]); mur('z', -18.6, 0, 10.6, CLA, COUL, [('p', 'classe', 8.2, L1)])
mur('z', 18.6, -10.6, 4, COUL, CAN, [('p', 'cantine', -8.8, L2), ('p', 'cantine_s', 1.4, L2)]); mur('z', 18.6, 4, 10.6, COUL, CUI, [('p', 'cuisine', 7.6, L1)])
# classes
mur('x', 0, -27.4, -18.6, MAT, CLA, [('p', 'classe_maths', -20, L1)]); mur('z', -27.4, 0, 10.6, DEH, CLA, [('f', t, 2.2, 1., 2.7, 1, '#6a6a4a') for t in (2.2, 5.3, 8.4)]); mur('z', -27.4, -10.6, 0, DEH, MAT, [('f', t, 2.2, 1., 2.7, 1, '#4a5a7a') for t in (-8.4, -5.3, -2.2)]); mur('x', 10.6, -27.4, -18.6, CLA, DEH); mur('x', -10.6, -27.4, -18.6, DEH, MAT)
# musique, coulisses, couloir et chambre d'Alice
mur('z', -15.2, -19.6, -10.6, SOM, MUS); mur('x', -19.6, -15.2, -5, COU, MUS, [('p', 'coulisses', -13.6, L1)]); mur('z', -15.2, -26, -19.6, SOM, COU, [('p', 'coulisses_o', -23, L1)]); mur('z', -15.2, -27.6, -26, SOM, DEH); mur('x', -26, -15.2, -5, DEH, COU); mur('z', -18.6, -27.6, -10.6, DEH, SOM)
mur('x', -27.6, -18.6, -15.2, ALI, SOM, [('p', 'alice', -16.9, 1.5, 2.5)]); mur('x', -27.6, -22.4, -18.6, ALI, DEH); mur('x', -27.6, -15.2, -11.4, ALI, DEH); mur('z', -22.4, -37, -27.6, DEH, ALI, [('f', -34.4, 1.8, 1., 2.6, 1), ('f', -30.4, 1.8, 1., 2.6, 1)]); mur('z', -11.4, -37, -27.6, ALI, DEH); mur('x', -37, -22.4, -11.4, DEH, ALI, [('f', -14.4, 1.8, 1., 2.6, 1)])
# gymnase et réserve
mur('z', -5, -19.6, -10.6, MUS, GYM); mur('z', -5, -26, -19.6, COU, GYM, [('p', 'gym_coulisses', -24.6, L1)]); mur('z', -5, -27.6, -26, DEH, GYM); haut('z', -5, -27.6, -10.6, None, GYM, H, HG); mur('z', 16, -17, -10.6, GYM, RES, [('p', 'gym_reserve', -14, L1)]); mur('z', 16, -27.6, -17, GYM, DEH); haut('z', 16, -27.6, -10.6, GYM, None, H, HG)
FG = lambda s: [('f', t, 3., 4.4, 6.2, s) for t in (.4, 5.2, 10., 14.)]
mur('x', -27.6, -5, 16, DEH, GYM, [('p', 'secours', .4, L2, 2.4)]); haut('x', -27.6, -5, 16, None, GYM, H, HG, FG(1)); haut('x', -10.6, -5, 16, GYM, None, H, HG, FG(-1))
mur('x', -17, 16, 24, DEH, RES); mur('z', 24, -17, -10.6, RES, DEH)
# cantine, cuisine
mur('z', 30.6, -10.6, 4, CAN, DEH, [('f', t, 2.4, .9, 2.8, -1, '#a8623c') for t in (-8.2, -4.6, -1., 2.)]); mur('x', 4, 18.6, 30.6, CAN, CUI, [('p', 'cuisine_cantine', 20, L1), ('v', 26, 6.4, 1.02, 2.3)]); mur('z', 30.6, 4, 10.6, CUI, DEH, [('p', 'livraison', 8.6, L1), ('f', 6., 1.4, 1.3, 2.6, -1)])
# aile sud et façade
mur('z', -18.6, 10.6, 17.6, DEH, EAU); mur('z', -13.6, 10.6, 17.6, EAU, SUR); mur('z', -7, 10.6, 17.6, SUR, HALL, [('p', 'hall_info', 12.2, L1)]); mur('z', 7, 10.6, 17.6, HALL, DIR, [('p', 'hall_direction', 12.2, L1)]); mur('z', 13.6, 10.6, 17.6, DIR, INF, [('p', 'direction_infirmerie', 12.2, L1)]); mur('z', 22, 10.6, 17.6, INF, DEH)
mur('z', -7, 17.6, 21.6, FAC, HALL); mur('z', 7, 17.6, 21.6, HALL, FAC); haut('z', -7, 10.6, 17.6, None, HALL, H, HH); haut('z', 7, 10.6, 17.6, HALL, None, H, HH); haut('z', -7, 17.6, 21.6, FAC, HALL, H, HH); haut('z', 7, 17.6, 21.6, HALL, FAC, H, HH); haut('x', 10.6, -7, 7, None, HALL, H, HH)
mur('x', 21.6, -7, 7, HALL, FAC, [('p', 'hall', 0, 3., 2.9), ('f', -4.7, 1.9, .9, 2.7, -1), ('f', 4.7, 1.9, .9, 2.7, -1)]); haut('x', 21.6, -7, 7, HALL, FAC, H, HH, [('f', t, 2.6, 4., 6.5, -1) for t in (-4.4, 0, 4.4)])
mur('x', 17.6, -22, -18.6, None, FAC); mur('x', 17.6, -18.6, -13.6, EAU, FAC, [('f', -16.1, 1.6, 1.9, 2.7, -1)]); mur('x', 17.6, -13.6, -7, SUR, FAC, [('f', -10.3, 2.6, 1., 2.7, -1, '#3e4663')]); mur('x', 17.6, 7, 13.6, DIR, FAC, [('f', 10.3, 3.6, .8, 2.9, -1, '#5a2f3c')]); mur('x', 17.6, 13.6, 22, INF, FAC, [('f', 18.4, 2.8, .8, 2.8, -1, '#a9c2c6')]); mur('x', 17.6, 22, 26, None, FAC)
haut('x', 17.6, -22, -7, None, FAC, H, HH); haut('x', 17.6, 7, 26, None, FAC, H, HH)
SOCLE = f_('#7d7686', None, 'pierre'); [mur('x', c, a, b, None, SOCLE, h=.45, y=SOL, plinthe=None) for c, a, b in ((17.6, -22, -7), (17.6, 7, 26), (21.6, -7, 7))]; mur('z', -7, 17.6, 21.6, SOCLE, None, h=.45, y=SOL, plinthe=None); mur('z', 7, 17.6, 21.6, None, SOCLE, h=.45, y=SOL, plinthe=None)

# ── meubles de l'école ──
@meuble()
def bloc_casiers(n=4, col='#7f8fb4', graine=0):
    F = Forme(); q = np.random.default_rng(graine); L = .42 * n; F.boite((0, .05, -.01), (L, .1, .42), 'metal_peint', SOMBRE, 0); F.boite((0, 1.01, 0), (L, 1.82, .44), 'metal_peint', nuance(col, .72), .01)
    for i in range(n):
        x = -L / 2 + .21 + .42 * i; k = q.uniform(.95, 1.12); F.boite((x, 1.01, .226), (.386, 1.75, .014), 'metal_peint', nuance(col, k), .004); [F.quad((x - .1, y, .2345), (x + .1, y, .2345), (x + .1, y + .013, .2345), (x - .1, y + .013, .2345), 'uni', SOMBRE) for y in (1.72, 1.685, 1.65, .4, .365)]; F.boite((x + .14, 1.02, .242), (.026, .12, .02), 'metal', '#c9c5d3', 0); F.boite((x - .02, 1.52, .235), (.1, .05, .004), 'papier', '#e6dfd0', 0); r = q.random()
        if r < .1: F.panneau_image((x - .02, 1.24, .2352), .14, .175, f'dessin{q.integers(6)}', (0, 0, q.uniform(-9, 9)))
        elif r < .15: F.panneau_image((x + .0, 1.27, .2352), .17, .13, 'photo', (0, 0, q.uniform(-7, 7)))
    return F
def casiers(x, z, r, n, col='#7f8fb4', bl=4):
    """n blocs de casiers à la suite, centrés en (x, z)."""
    for i in range(n): d = (i - (n - 1) / 2) * .42 * bl; P('bloc_casiers', (x + d, 0, z) if r in (0, 180) else (x, 0, z + d), r, n=bl, col=col, graine=int(g.integers(3)))
@meuble()
def casier_cachette(col='#a86a5c'):
    F = Forme(); F.boite((0, .05, -.01), (.62, .1, .46), 'metal_peint', SOMBRE, 0); F.boite((0, 1.05, 0), (.66, 1.92, .5), 'metal_peint', nuance(col, .72), .012); F.boite((0, 1.05, .256), (.6, 1.84, .016), 'metal_peint', col, .006); [F.boite((0, y, .266), (.36, .02, .004), 'uni', '#0c0912', 0) for y in (1.78, 1.73, 1.68, 1.63, .42, .37, .32)]; F.boite((.23, 1.04, .275), (.034, .16, .026), 'metal', '#e0d9c8', .004); F.panneau_image((-.05, 1.3, .2655), .2, .25, 'dessin2', (0, 0, 5)); return F
@meuble(None)
def casier_creux(col='#a86a5c'):
    F = Forme(); c = nuance(col, .55); F.boite((0, 1.05, -.24), (.66, 1.92, .02), 'metal_peint', c, 0); [F.boite((x, 1.05, 0), (.03, 1.92, .5), 'metal_peint', nuance(col, .72), .004) for x in (-.315, .315)]; [F.boite((0, y, 0), (.66, .04, .5), 'metal_peint', nuance(col, .72), .004) for y in (.08, 2.)]; F.boite((0, .05, -.01), (.62, .06, .46), 'metal_peint', SOMBRE, 0); return F
@meuble(None)
def casier_battant(col='#a86a5c'):
    F = Forme(); F.boite((.3, 1.05, 0), (.6, 1.84, .016), 'metal_peint', col, .006); [F.boite((.3, y, 0), (.36, .02, .02), 'uni', '#0c0912', 0) for y in (1.78, 1.73, 1.68, 1.63, .42, .37, .32)]; F.boite((.53, 1.04, .019), (.034, .16, .026), 'metal', '#e0d9c8', .004); F.panneau_image((.25, 1.3, .0095), .2, .25, 'dessin2', (0, 0, 5)); return F
@meuble('propre')
def porte_double(l=.95, h=2.12, col='#5d6f92', vitre=1):
    """Un battant de porte double à hublot haut ; gond à l'origine, s'étend vers +X."""
    F = Forme(); F.boite((l / 2, h / 2, 0), (l - .015, h - .03, .05), 'metal_peint', col, .008)
    for s in (1, -1):
        F.boite((l / 2, .16, s * .028), (l - .1, .24, .008), 'metal', '#a5a2b4', .003); F.boite((l * .54, 1.05, s * .06), (l * .66, .045, .035), 'metal', '#c9c5d3', .008)
        if vitre: F.boite((l / 2, h * .73, s * .026), (l * .5, h * .3, .01), 'metal_peint', nuance(col, .6), .003); F.boite((l / 2, h * .73, s * .032), (l * .42, h * .27, .004), 'uni', '#1c2233', 0); F.boite((l / 2, h * .73, s * .036), (l * .42, h * .27, .003), VERRE, '#cfd8ff', 0)
    return F
@meuble('propre')
def grande_porte(l=1.5, h=2.88):
    """Battant de l'entrée : bois, petits carreaux ; gond à l'origine, vers +X."""
    F = Forme(); c = '#7a4f4c'; F.boite((l / 2, h / 2, 0), (l - .02, h - .03, .07), 'bois', c, .01, bois=1)
    for s in (1, -1):
        [F.boite((x, .62, s * .04), (l * .38, .86, .015), 'bois', nuance(c, 1.14), .006, bois=1) for x in (l * .27, l * .73)]; F.boite((l / 2, 1.96, s * .037), (l * .8, 1.36, .008), 'uni', '#1c2233', 0); F.boite((l / 2, 1.96, s * .043), (l * .8, 1.36, .003), VERRE, '#cfd8ff', 0); [F.boite((l * .5 + x * l * .27, 1.96, s * .046), (.035, 1.36, .014), 'bois', c, 0) for x in (-1.5, -.5, .5, 1.5)]; [F.boite((l / 2, 1.28 + i * .453, s * .046), (l * .84, .035, .014), 'bois', c, 0) for i in range(4)]; F.tube([(l - .12, .95, s * .04), (l - .12, .98, s * .12), (l - .12, 1.42, s * .12), (l - .12, 1.45, s * .04)], .018, 8, 'metal', '#d0b878')
    return F
@meuble('propre')
def porte_alice(l=1.5, h=2.46):
    """La lourde porte : acier, traverses, judas grillagé, verrous. Côté +Z = couloir."""
    F = Forme(); c = '#565a72'; F.boite((l / 2, h / 2, 0), (l - .02, h - .02, .12), 'metal_peint', c, .012)
    for s in (1, -1):
        [F.boite((l / 2, y, s * .07), (l - .06, .16, .03), 'metal', '#77778c', .006) for y in (.2, 1.18, 2.26)]; [F.boite((x, h / 2, s * .066), (.1, h - .1, .02), 'metal', '#6a6a80', .004) for x in (.07, l - .07)]; [F.boule((x, y, s * .088), .017, 6, 'metal', '#a9a7b8') for y in (.2, 1.18, 2.26) for x in np.linspace(.12, l - .12, 7)]; F.boite((l / 2, 1.76, s * .068), (.46, .3, .03), 'metal', '#77778c', .006); F.boite((l / 2, 1.76, s * .085), (.36, .2, .008), 'uni', '#07060b', 0); [F.cyl((l / 2 + x, 1.65, s * .095), (l / 2 + x, 1.87, s * .095), .011, n=6, mat='metal', col='#a9a7b8') for x in (-.13, -.045, .045, .13)]
    [(F.boite((l - .24, y, .1), (.4, .07, .05), 'metal', '#a9a7b8', .008), F.boite((l - .3, y, .13), (.05, .13, .03), 'metal', '#8a3a3a', .006)) for y in (.72, 1.42)]; F.panneau_image((l * .46, .74, .0625), .62, .43, 'interdit', (0, 0, -3)); F.panneau_image((l * .5, 1.15, -.09), .9, 1.05, 'griffes', 180); return F
@meuble('propre', portee=100.)
def grille_battant(l=2.2, h=2.7, col='#3a3548'):
    F = Forme(); [F.boite((x, h / 2, 0), (.06, h, .06), 'metal_peint', col, .006) for x in (.03, l - .03)]; [F.boite((l / 2, y, 0), (l, .05, .04), 'metal_peint', col, .004) for y in (.18, 1.2, h - .25)]
    for x in np.arange(.17, l - .1, .135): t = h + .28 * math.sin(math.pi * x / (2 * l)); F.cyl((x, .1, 0), (x, t, 0), .013, n=5, mat='metal_peint', col=col); F.cyl((x, t, 0), (x, t + .11, 0), .026, .001, n=5, mat='metal_peint', col=col)
    return F
@meuble(None, False, portee=100.)
def fausse_fenetre(l=1.6, h=1.5, lum=0):
    F = Forme(); F.boite((0, 0, 0), (l + .16, h + .16, .05), 'pierre', '#a39aa8', .01); F.boite((0, 0, .028), (l, h, .01), 'uni', '#e8bd78' if lum else '#1b1e30', 0, lueur=1. if lum else 0); [F.boite((x, 0, .04), (.05, h, .03), 'bois', '#d5cedf', 0) for x in (-l / 2 + .03, 0, l / 2 - .03)]; [F.boite((0, y, .04), (l, .05, .03), 'bois', '#d5cedf', 0) for y in (-h / 2 + .03, h * .12, h / 2 - .03)]; F.boite((0, -h / 2 - .1, .07), (l + .24, .06, .16), 'pierre', '#b3aab6', .008); return F
LETTRES = {'P': [[(0, 0), (0, 6), (2.6, 6), (3.4, 5.2), (3.4, 3.8), (2.6, 3), (0, 3)]], 'A': [[(0, 0), (1.8, 6), (3.6, 0)], [(.7, 2), (2.9, 2)]], 'E': [[(3, 0), (0, 0), (0, 6), (3, 6)], [(0, 3.1), (2.4, 3.1)]], 'R': [[(0, 0), (0, 6), (2.6, 6), (3.4, 5.2), (3.4, 3.8), (2.6, 3), (0, 3)], [(1.6, 3), (3.5, 0)]], 'S': [[(3.3, 5.1), (2.5, 6), (.9, 6), (0, 5.2), (0, 4), (.9, 3.2), (2.5, 2.9), (3.4, 2), (3.4, .9), (2.5, 0), (.8, 0), (0, .9)]], 'C': [[(3.3, 5), (2.5, 6), (1, 6), (0, 5), (0, 1), (1, 0), (2.5, 0), (3.3, 1)]], 'H': [[(0, 0), (0, 6)], [(3.4, 0), (3.4, 6)], [(0, 3.1), (3.4, 3.1)]], 'O': [[(0, 1), (0, 5), (1, 6), (2.5, 6), (3.5, 5), (3.5, 1), (2.5, 0), (1, 0), (0, 1)]], 'L': [[(0, 6), (0, 0), (3, 0)]]}
@meuble(None, portee=110.)
def lettres(t='PAPER SCHOOL', col='#e6d9b8', mat='metal'):
    F = Forme(); n = len(t); e = .1
    for i, ch in enumerate(t):
        for tr in LETTRES.get(ch, []):
            with F.la(((i - n / 2) * 4.7 * e, 0, .06), None, (e, e, e * .7)): [F.boite(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0), (math.hypot(b[0] - a[0], b[1] - a[1]) + .8, .95, 1.), mat, col, 0, (0, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))) for a, b in zip(tr, tr[1:])]
    return F
@meuble(None, False)
def haut_parleur(): F = Forme(); F.boite((0, 0, .05), (.34, .26, .1), 'metal_peint', '#cfc8d6', .02); F.cyl((0, 0, .1), (0, 0, .108), .1, n=16, mat='plastique', col='#2a2536'); [F.boite((0, y, .109), (.18, .008, .004), 'metal', '#8a859c', 0) for y in (-.06, -.03, 0, .03, .06)]; F.boule((.13, -.09, .1), .012, 6, 'plastique', '#ff5a4a', lueur=.9); return F
@meuble(None, False)
def camera_mur(): F = Forme(); F.boite((0, 0, .02), (.1, .1, .04), 'metal_peint', '#cfc8d6', .008); F.tube([(0, 0, .03), (0, -.02, .12), (0, -.06, .16)], .016, 6, 'metal_peint', '#a9a3b8'); F.boite((0, -.1, .24), (.1, .1, .24), 'metal_peint', '#d8d2e0', .014, (22, 0, 0)); F.cyl((0, -.146, .345), (0, -.16, .375), .036, n=10, mat='plastique', col='#17121f'); F.boule((.034, -.09, .352), .009, 5, 'plastique', '#ff3a34', lueur=.9); return F
@meuble(None, False)
def gyrophare(): F = Forme(); F.cyl((0, 0, 0), (0, -.04, 0), .09, n=12, mat='metal_peint', col=SOMBRE); F.tour((0, -.16, 0), [(0, 0), (.05, .01), (.075, .06), (.075, .12)], 12, 'plastique', '#ff3a34'); return F
@meuble(None, False)
def veilleuse(): F = Forme(); F.boite((0, 0, .03), (.16, .26, .06), 'metal_peint', '#4a4358', .01); F.boite((0, .01, .066), (.11, .18, .02), 'uni', '#ffbf74', .006, lueur=.55); [F.boite((x, .01, .08), (.008, .2, .01), 'metal', '#8a7a66', 0) for x in (-.03, .03)]; return F
@meuble()
def fontaine(): F = Forme(); F.boite((0, .48, .02), (.42, .96, .38), 'metal_peint', '#b9bccb', .02); F.boite((0, .97, .03), (.46, .05, .42), 'metal', '#d5d6e0', .012); F.boite((0, .99, .05), (.32, .02, .26), 'metal', '#8a8d9f', .004); F.tube([(-.1, 1., -.08), (-.1, 1.1, -.06), (-.06, 1.12, .0)], .014, 6, 'metal', '#e0dfe8'); F.boite((0, .62, .215), (.16, .05, .02), 'plastique', '#5a7ac2', .004); return F
@meuble(None, False)
def tableau_liege(l=1.8, h=1.1, graine=0):
    F = Forme(); q = np.random.default_rng(graine); F.boite((0, 0, .012), (l, h, .024), 'bois', '#6d5348', .006); F.boite((0, 0, .022), (l - .08, h - .08, .012), 'papier', '#b28a62', 0); T = ['plan', 'cantine', 'club', 'dessin2', 'dessin5', 'courir', 'dessin3', 'disparu', 'silence', 'dessin5']; q.shuffle(T); x = -l / 2 + .2
    for k, n in enumerate(T):
        w = .4 if n == 'plan' else q.uniform(.2, .28); hh = w * (.72 if n == 'plan' else 1.28)
        if x + w > l / 2 - .06: break
        F.panneau_image((x + w / 2 - .08, q.uniform(-.2, .2) * (h - .45), .0295 + k * .0004), w, hh, n, (0, 0, q.uniform(-6, 6))); x += w + q.uniform(.01, .06)
    return F
@meuble()
def vitrine_trophees(l=1.8):
    F = Forme(); q = np.random.default_rng(3); F.boite((0, .3, 0), (l, .6, .42), 'bois', '#5f4a4c', .012, bois=0); F.boite((0, 2.02, 0), (l, .06, .42), 'bois', '#5f4a4c', .01, bois=0); F.boite((0, 1.3, -.2), (l, 1.4, .02), 'velours', '#4a2f45', 0); [F.boite((x, 1.3, z), (.03, 1.4, .03), 'metal', '#a59a78', 0) for x in (-l / 2 + .02, l / 2 - .02) for z in (-.19, .19)]; F.boite((0, 1.3, .2), (l - .04, 1.4, .006), VERRE, '#cfd8ff', 0); F.boite((0, 1.34, 0), (l - .05, .02, .38), VERRE, '#cfd8ff', 0)
    for y in (.61, 1.36):
        for x in np.arange(-l / 2 + .2, l / 2 - .1, .27): c = ('#d8b85a', '#c9c5d3', '#b98a5a')[q.integers(3)]; k = q.uniform(.75, 1.2); F.tour((x, y, q.uniform(-.06, .06)), [(.05 * k, 0), (.05 * k, .05 * k), (.015 * k, .08 * k), (.015 * k, .16 * k), (.06 * k, .22 * k), (.075 * k, .36 * k), (0, .25 * k)], 7, 'metal', c)
    return F
@meuble('propre')
def cabine(ouvert=0):
    """Cabine de toilettes ; fond contre le mur, ouverture vers +Z."""
    F = Forme(); c = '#7f8aa6'
    for x in (-.55, .55): F.boite((x, 1.08, 0), (.035, 1.86, 1.5), 'metal_peint', c, .006); F.solide((x, 1., 0), (.05, 2., 1.5)); F.cyl((x, 0, .7), (x, .15, .7), .018, n=6, mat='metal', col=METAL)
    F.boite((0, 1.99, .74), (1.12, .05, .04), 'metal', METAL, 0); [F.boite((x, 1.08, .74), (.2, 1.86, .03), 'metal_peint', c, .006) for x in (-.45, .45)]; F.solide((-.45, 1., .74), (.2, 2., .05)); F.solide((.45, 1., .74), (.2, 2., .05))
    with F.la((-.35, 0, .74), -ouvert): F.boite((.35, 1.08, 0), (.69, 1.8, .028), 'metal_peint', nuance(c, 1.12), .006); F.boite((.62, 1.05, .02), (.03, .1, .02), 'metal', '#d0ccd8', 0); F.solide((.35, 1., 0), (.69, 2., .05))
    return F
@meuble()
def pupitre(): F = Forme(); F.cyl((0, .02, 0), (0, .98, 0), .014, n=6, mat='metal', col=SOMBRE); [F.cyl((0, .1, 0), (math.cos(a) * .24, .01, math.sin(a) * .24), .01, n=5, mat='metal', col=SOMBRE) for a in (.5, 2.6, 4.7)]; F.boite((0, 1.08, -.02), (.46, .32, .02), 'metal', SOMBRE, .004, (-24, 0, 0)); F.panneau_image((.0, 1.1, .008), .34, .26, 'dessin5', (-24, 0, 0)); return F
@meuble()
def contrebasse(): F = Forme(); c = '#8a4f35'; [F.boule((0, y, 0), (r, r * 1.05, .13), 16, 'bois', c) for y, r in ((.46, .33), (.86, .25))]; F.boite((0, 1.35, .03), (.05, .8, .04), 'bois', '#241a22', .008); F.boule((0, 1.78, .02), (.05, .08, .05), 8, 'bois', c); [F.cyl((x, .4, .14), (x * .5, 1.72, .06), .003, n=4, mat='metal', col='#e0dfe8') for x in (-.024, -.008, .008, .024)]; F.boite((0, .55, .13), (.14, .09, .03), 'bois', '#d8b890', .004); F.cyl((0, 0, 0), (0, .16, 0), .01, n=6, mat='metal', col=METAL); return F
@meuble()
def batterie(): F = Forme(); F.cyl((0, .3, -.18), (0, .3, .2), .28, n=20, mat='metal_peint', col='#8a3a4a'); F.cyl((0, .3, .2), (0, .3, .21), .26, n=20, mat='papier', col='#e6dfe8'); [(F.cyl((x, y, z), (x, y + .2, z), .16, n=16, mat='metal_peint', col='#8a3a4a'), F.cyl((x, y + .2, z), (x, y + .206, z), .155, n=16, mat='papier', col='#e6dfe8')) for x, y, z in ((-.2, .62, 0), (.2, .62, 0), (.55, .48, -.3), (-.55, .5, -.3))]; [(F.cyl((x, 0, z), (x, 1.05, z), .01, n=5, mat='metal', col=METAL), F.tour((x, 1.05, z), [(.2, 0), (.05, .02), (0, .03)], 18, 'metal', '#d8b85a')) for x, z in ((-.6, .12), (.6, .14))]; F.tour((0, 0, -.62), [(.02, 0), (.02, .44), (.16, .45), (.16, .5), (0, .51)], 12, 'cuir', SOMBRE); return F
@meuble()
def globe(): F = Forme(); F.tour((0, 0, 0), [(.11, 0), (.1, .02), (.02, .04), (.015, .1)], 14, 'bois', BOIS2); F.boule((0, .27, 0), .15, 18, 'papier', '#8fb0c9'); [F.boule((.15 * math.cos(a) * .82, .27 + b, .15 * math.sin(a) * .82), (.05, .045, .05), 7, 'papier', '#b9b07a', bruit=.3, graine=i) for i, (a, b) in enumerate(((.3, .05), (1.5, -.03), (2.8, .06), (4.1, .01), (5.3, -.06)))]; F.tube([(math.sin(a) * .17, .27 + math.cos(a) * .17, 0) for a in np.linspace(.2, 3.3, 14)], .006, 5, 'metal', '#c9a860'); return F
@meuble(None)
def solides():
    """Polyèdres de papier pendus au plafond (y = 0 au plafond)."""
    F = Forme(); q = np.random.default_rng(5); ph = (1 + 5 ** .5) / 2
    TE = ([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], [(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)]); OC = ([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], [(2, 4, 0), (2, 0, 5), (2, 5, 1), (2, 1, 4), (3, 0, 4), (3, 5, 0), (3, 1, 5), (3, 4, 1)]); IC = ([(-1, ph, 0), (1, ph, 0), (-1, -ph, 0), (1, -ph, 0), (0, -1, ph), (0, 1, ph), (0, -1, -ph), (0, 1, -ph), (ph, 0, -1), (ph, 0, 1), (-ph, 0, -1), (-ph, 0, 1)], [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for x, h, z, (v, f), t, c in ((-1.6, .62, .3, TE, .15, '#e0b8c0'), (-.8, .85, -.2, OC, .2, '#b8c9e0'), (0, .55, .2, IC, .12, '#e6d9a8'), (.9, .95, -.1, TE, .17, '#b9d9b8'), (1.7, .66, .25, OC, .18, '#d0b8e0')):
        F.cyl((x, -h, z), (x, 0, z), .003, n=4, col=SOMBRE)
        with F.la((x, -h - t * .8, z), tuple(q.uniform(0, 90, 3))): F.mail(np.array(v, float) * t, f, 'papier', c, lisse=False)
    return F
@meuble(None)
def compas_regle(): F = Forme(); [F.boite((-.55 + s * .12, .0, .02), (.045, .95, .025), 'bois', '#c9a878', .006, (0, 0, s * 14)) for s in (-1, 1)]; F.boule((-.55, .46, .03), .045, 8, 'metal', '#c9b070'); F.boite((.25, .22, .02), (1., .07, .015), 'bois', '#d8b888', .004); [F.boite((-.2 + i * .1, .235, .029), (.006, .035, .002), 'uni', SOMBRE, 0) for i in range(10)]; [F.boite(c, t, 'bois', '#c9a878', .004, (0, 0, a)) for c, t, a in (((.3, -.42, .02), (.72, .06, .018), 0), ((-.04, -.18, .02), (.06, .5, .018), 0), ((.3, -.18, .02), (.84, .06, .018), -34))]; return F
@meuble()
def table_cantine(l=2.2, col='#c9a27a'):
    F = Forme(); F.boite((0, .74, 0), (l, .04, .74), 'bois', col, .012, bois=0); [F.boite((x, .37, 0), (.05, .72, .5), 'metal_peint', '#5a6478', .006) for x in (-l * .36, l * .36)]
    for s in (-1, 1): F.boite((0, .43, s * .62), (l - .1, .035, .26), 'plastique', '#b56f45', .01); [F.boite((x, .22, s * .5), (.045, .04, .44), 'metal_peint', '#5a6478', 0) for x in (-l * .36, l * .36)]; [F.boite((x, .21, s * .66), (.045, .42, .045), 'metal_peint', '#5a6478', 0) for x in (-l * .36, l * .36)]
    [(F.boite((x, .765, z), (.4, .015, .28), 'plastique', c, .006), F.tour((x - .06, .772, z), [(0, 0), (.08, .005), (.1, .02)], 12, 'faience', '#efe9ee'), F.cyl((x + .14, .772, z - .06), (x + .14, .87, z - .06), .03, n=8, mat=VERRE, col='#d5e6ff')) for x, z, c in ((-l * .28, .18, '#8a9ab8'), (l * .22, -.17, '#b88a8a'))]; return F
@meuble('propre')
def self_service(l=6.4):
    """Comptoir de la cantine : rails, bacs, vitre."""
    F = Forme(); F.boite((0, .45, 0), (l, .9, .66), 'metal_peint', '#8a9ab0', .012, decoupe=1.6); F.solide((0, .55, .1), (l, 1.1, .95)); F.boite((0, .92, 0), (l + .04, .05, .7), 'metal', '#d5d6e0', .01); [F.cyl((-l / 2, .86, z), (l / 2, .86, z), .014, n=6, mat='metal', col='#d5d6e0') for z in (.42, .5, .58)]; [F.boite((x, .84, .46), (.03, .03, .3), 'metal', METAL, 0) for x in np.linspace(-l / 2 + .2, l / 2 - .2, 5)]
    for i, x in enumerate(np.linspace(-l / 2 + .45, l / 2 - .45, 7)): c = ('#d9b45a', '#a8573f', '#7a9a5a', '#e0d3b8', '#8a6a4a', '#c97a4a', '#b9c98a')[i]; F.boite((x, .95, -.04), (.6, .03, .42), 'metal', '#9a9cae', .004); F.boule((x, .95, -.04), (.25, .05, .16), 10, 'uni', c, bruit=.2, graine=i)
    [F.cyl((x, .94, .26), (x, 1.42, .2), .012, n=6, mat='metal', col=METAL) for x in np.linspace(-l / 2 + .1, l / 2 - .1, 5)]; F.boite((0, 1.32, .2), (l - .1, .34, .008), VERRE, '#cfe0ff', 0, (-14, 0, 0)); F.boite((0, 1.46, .1), (l, .02, .3), VERRE, '#cfe0ff', 0); return F
@meuble()
def plan_inox(l=2.4, evier=0):
    F = Forme(); F.boite((0, .9, 0), (l, .05, .72), 'metal', '#cfd2de', .01); F.boite((0, .2, 0), (l - .1, .03, .6), 'metal', '#a5a8b8', .004); [F.cyl((x, 0, z), (x, .88, z), .022, n=6, mat='metal', col='#b9bccb') for x in (-l / 2 + .07, l / 2 - .07) for z in (-.3, .3)]
    if evier: [F.boite((x, .84, .02), (.5, .16, .44), 'metal', '#8a8d9f', .02) for x in (-.32, .32)]; F.tube([(0, .92, -.28), (0, 1.3, -.28), (0, 1.36, -.18), (0, 1.26, -.04)], .018, 8, 'metal', '#e0dfe8')
    else:
        [F.tour((x, .925, z), [(0, 0), (r, 0), (r, h), (r - .01, h), (r - .012, .02), (0, .02)], 14, 'metal', c) for x, z, r, h, c in ((-l * .3, 0, .17, .24, '#b9bccb'), (-l * .1, .12, .12, .14, '#c98a5a'))]; F.boite((l * .2, .945, .05), (.44, .03, .28), 'bois', '#c9a27a', .008); F.boite((l * .2, .965, .02), (.24, .006, .035), 'metal', '#e6e6f0', 0, 24)
        [F.tour((x, .215, 0), [(0, 0), (.16, 0), (.16, .2), (.15, .2), (.15, .02), (0, .02)], 12, 'metal', '#9a9cae') for x in (-l * .25, l * .05, l * .3)]
    return F
@meuble(None)
def hotte(l=2.6): F = Forme(); F.boite((0, .06, .05), (l, .12, .9), 'metal', '#c3c5d2', .01); F.boite((0, .36, -.1), (l * .7, .5, .56), 'metal', '#a9abbd', .02); F.boite((0, .9, -.14), (.42, .7, .4), 'metal', '#9a9cae', .01); return F
@meuble(None)
def ustensiles(l=1.8):
    """Barre de casseroles et d'ustensiles, au mur."""
    F = Forme(); F.cyl((-l / 2, 0, .05), (l / 2, 0, .05), .012, n=6, mat='metal', col='#d5d6e0')
    for i, x in enumerate(np.linspace(-l / 2 + .15, l / 2 - .15, 8)):
        if i % 2 == 0: F.cyl((x, -.02, .06), (x, -.2, .06), .009, n=5, mat='metal', col=SOMBRE); F.cyl((x, -.32, .03), (x, -.32, .1), .12, n=14, mat='metal', col=('#c98a5a', '#b9bccb')[i % 4 // 2])
        else: F.boite((x, -.08, .05), (.026, .13, .02), 'bois', SOMBRE, .004); F.boite((x, -.24, .05), (.05, .19, .005), 'metal', '#e6e6f0', 0)
    return F
@meuble(None)
def tuyaux(l=4., n=3): F = Forme(); [(F.tube([(-l / 2, -.12 * i, .07), (l / 2 - .3 - i * .2, -.12 * i, .07), (l / 2 - .25 - i * .2, -.12 * i - .06, .07), (l / 2 - .25 - i * .2, -2.4, .07)], .035 - .007 * i, 8, 'metal', ('#b08a6a', '#a5a8b8', '#8a6a5a')[i % 3]), [F.boite((x, -.12 * i, .05), (.05, .1, .1), 'metal', METAL, 0) for x in np.arange(-l / 2 + .4, l / 2 - 1, 1.3)]) for i in range(n)]; F.tour((l / 2 - .25, -1.2, .12), [(.09, 0), (.1, .012), (.09, .024)], 12, 'metal_peint', '#c2303e'); return F
@meuble()
def rayonnage(l=1.8, h=2.2, graine=0):
    F = Forme(); q = np.random.default_rng(graine); [F.boite((x, h / 2, z), (.035, h, .035), 'metal', '#77778c', 0) for x in (-l / 2, l / 2) for z in (-.22, .22)]
    for i in range(5):
        y = .12 + (h - .16) * i / 4; F.boite((0, y, 0), (l, .025, .48), 'metal', '#8a8d9f', 0); x = -l / 2 + .05
        while i < 4 and x < l / 2 - .3:
            w = min(q.uniform(.24, .46), l / 2 - .03 - x); hh = q.uniform(.18, .4); k = q.random()
            if k < .6: F.boite((x + w / 2, y + .013 + hh / 2, q.uniform(-.05, .05)), (w, hh, .36), 'papier', ('#b08a68', '#a07a5c', '#8a8d9f', '#7a5a6a')[q.integers(4)], .008)
            elif k < .8: F.tour((x + .14, y + .013, 0), [(0, 0), (.09, 0), (.1, .22), (.05, .27), (0, .28)], 10, 'plastique', ('#5a7ac2', '#c2a85a', '#7aa88a')[q.integers(3)])
            x += w + .04
    return F
@meuble()
def rayon_livres(l=1.9, h=2.5, n=6, graine=0, double=0):
    """Rayonnage de bibliothèque léger ; double : livres des deux côtés."""
    F = Forme(); q = np.random.default_rng(graine); pr = .56 if double else .32; c = '#6d5048'; [F.boite((x, h / 2, 0), (.05, h, pr), 'bois', c, .008, bois=1) for x in (-l / 2 + .025, l / 2 - .025)]; F.boite((0, h - .02, 0), (l + .06, .06, pr + .05), 'bois', nuance(c, 1.1), .01, bois=0); F.boite((0, .06, 0), (l - .05, .12, pr), 'bois', nuance(c, .8), 0, bois=0); F.boite((0, h / 2, 0 if double else -pr / 2 + .01), (l - .05, h, .02), 'bois', nuance(c, .55), 0, bois=1); e = (h - .2) / n
    for i in range(n):
        y = .13 + e * i; i and F.boite((0, y - .012, 0), (l - .05, .024, pr), 'bois', c, 0, bois=0)
        for s in ((1, -1) if double else (1,)):
            x = -l / 2 + .07
            while x < l / 2 - .32:
                w = min(q.uniform(.45, .8), l / 2 - .06 - x); hh = min(e - .05, .27)
                if q.random() < .86:
                    with F.la((0, 0, 0), 0 if s > 0 else 180): F.boite((x + w / 2, y + hh / 2, pr / 2 - .11), (w, hh, .16), 'papier', '#4a3f56', 0); F.panneau_image((x + w / 2, y + hh / 2, pr / 2 - .028), w, hh, f'livres{q.integers(4)}')
                x += w + q.choice([.0, .02, .12])
    return F
@meuble()
def echelle(h=2.7):
    F = Forme()
    with F.la((0, h / 2, 0), (-12, 0, 0)): [F.boite((x, 0, 0), (.04, h, .06), 'bois', '#a5805c', .006, bois=1) for x in (-.2, .2)]; [F.boite((0, -h / 2 + .28 + i * .3, 0), (.38, .03, .08), 'bois', '#b08a68', 0, bois=0) for i in range(8)]
    return F
@meuble()
def lampe_verte(): F = Forme(); F.tour((0, 0, 0), [(.09, 0), (.09, .015), (.015, .03), (.012, .34)], 12, 'metal', '#c9b070'); F.boule((0, .36, .04), (.17, .06, .09), 12, 'faience', '#4f9a6e', lueur=.3); F.boite((0, .325, .04), (.24, .01, .1), 'uni', '#fff0c0', 0, lueur=.6); return F
@meuble()
def table_lecture(l=2.4): F = Forme(); F.boite((0, .74, 0), (l, .05, 1.), 'bois', '#7a5648', .012, bois=0); F.boite((0, .66, 0), (l - .2, .1, .8), 'bois', '#5f4238', 0, bois=0); [F.boite((x, .35, z), (.08, .7, .08), 'bois', '#5f4238', .01, bois=1) for x in (-l / 2 + .12, l / 2 - .12) for z in (-.38, .38)]; F.boite((0, .765, 0), (l - .3, .004, .7), 'cuir', '#3f5a4c', 0); return F
@meuble()
def grand_bureau(l=2.3): F = Forme(); c = '#5f3f3c'; F.boite((0, .76, 0), (l, .06, 1.), 'bois', nuance(c, 1.15), .014, bois=0); F.boite((0, .4, .42), (l - .2, .66, .04), 'bois', c, .008, bois=0); [F.boite((x, .38, 0), (.5, .72, .86), 'bois', c, .012, bois=1) for x in (-l / 2 + .33, l / 2 - .33)]; [F.boite((x, y, -.435), (.42, .2, .015), 'bois', nuance(c, 1.2), .006, bois=0) for x in (-l / 2 + .33, l / 2 - .33) for y in (.17, .39, .61)]; F.boite((0, .795, -.05), (.7, .008, .48), 'cuir', '#4a2f3c', 0); [F.boite((x, .41, .445), (l * .26, .5, .012), 'bois', nuance(c, 1.2), .006, bois=0) for x in (-l * .3, 0, l * .3)]; return F
@meuble(None)
def telephone(): F = Forme(); F.boite((0, .04, 0), (.2, .08, .2), 'plastique', '#8a2f3c', .02); F.boite((0, .115, -.04), (.26, .045, .06), 'plastique', '#a33a48', .02); [F.boite((-.05 + i % 3 * .05, .083, .03 + i // 3 * .03), (.03, .01, .02), 'plastique', '#efe6e0', 0) for i in range(6)]; return F
@meuble(None)
def micro_annonce(): F = Forme(); F.boite((0, .03, 0), (.2, .06, .15), 'metal_peint', SOMBRE, .012); F.tube([(0, .05, -.03), (0, .22, -.05), (0, .34, .02)], .008, 6, 'metal', '#c9c5d3'); F.boule((0, .37, .05), .032, 9, 'metal', '#77778c'); F.boite((.05, .064, .04), (.04, .012, .03), 'plastique', '#ff5a4a', 0, lueur=.6); return F
@meuble()
def mur_ecrans(nx=3, ny=2):
    F = Forme(); F.boite((0, 1.5, -.02), (nx * .92 + .1, ny * .68 + .12, .06), 'metal_peint', '#2a2c3c', .01)
    for i in range(nx):
        for j in range(ny): x, y = (i - (nx - 1) / 2) * .92, 1.5 + (j - (ny - 1) / 2) * .68; F.boite((x, y, .08), (.88, .64, .16), 'plastique', '#17151f', .012); F.panneau_image((x, y, .1615), .8, .56, ('cameras', 'cameras', 'tele', 'cameras', 'mire', 'cameras')[(i + j * 3) % 6], None, .85)
    return F
@meuble()
def chaise_bureau(col='#3e4663'): F = Forme(); F.boite((0, .48, 0), (.46, .08, .46), 'tissu', col, .03); F.boite((0, .84, -.22), (.42, .5, .06), 'tissu', col, .03, (6, 0, 0)); F.cyl((0, .08, 0), (0, .46, 0), .026, n=8, mat='metal', col=METAL); [F.boite((math.cos(a) * .13, .06, math.sin(a) * .13), (.27, .03, .04), 'metal', SOMBRE, 0, -math.degrees(a)) for a in np.arange(0, 6.2, 1.2566)]; return F
@meuble()
def armoire_pharma(l=1.1): F = Forme(); F.boite((0, 1., 0), (l, 1.96, .42), 'metal_peint', '#c9d5da', .012); [(F.boite((x, 1.34, .213), (l / 2 - .06, 1.14, .012), 'metal_peint', '#dfe8ea', .004), F.boite((x, 1.36, .221), (l / 2 - .16, .96, .004), 'uni', '#33444c', 0), F.boite((x, .4, .213), (l / 2 - .06, .66, .012), 'metal_peint', '#dfe8ea', .004)) for x in (-l / 4, l / 4)]; q = np.random.default_rng(2); [F.boite((x, .95 + j * .27 + .05, .226), (.05, q.uniform(.07, .15), .005), 'papier', ('#c2607a', '#6a9ac2', '#e6dfc8', '#7aa88a')[q.integers(4)], 0) for j in range(4) for x in np.arange(-l / 2 + .14, l / 2 - .1, .085) if abs(x) > .07]; F.panneau_image((0, 1.82, .222), .13, .13, 'croix'); return F
@meuble('propre')
def espalier(l=1.8, h=2.6): F = Forme(); [F.boite((x, h / 2, .06), (.06, h, .12), 'bois', '#b08a66', .008, bois=1) for x in (-l / 2, 0, l / 2)]; [F.cyl((-l / 2, .25 + i * .2, .1), (l / 2, .25 + i * .2, .1), .017, n=6, mat='bois', col='#c9a27a') for i in range(12)]; F.solide((0, h / 2, .06), (l, h, .14)); return F
@meuble()
def bac_ballons(): F = Forme(); [F.boite(c, t, 'metal', '#8a8d9f', 0) for c, t in (((0, .12, 0), (.9, .03, .6)), ((0, .62, .3), (.9, .03, .03)), ((0, .62, -.3), (.9, .03, .03)), ((.45, .62, 0), (.03, .03, .6)), ((-.45, .62, 0), (.03, .03, .6)))]; [F.boite((x, .34, z), (.03, .6, .03), 'metal', '#8a8d9f', 0) for x in (-.45, .45) for z in (-.3, .3)]; [F.boule((x, y, z), .115, 12, 'cuir', c) for x, y, z, c in ((-.3, .25, .1, '#c97a3a'), (-.05, .25, -.12, '#c97a3a'), (.2, .25, .08, '#e6dfe8'), (.32, .26, -.14, '#5a7ac2'), (-.2, .46, -.06, '#c97a3a'), (.06, .47, .08, '#c25a5a'), (.28, .47, -.02, '#c97a3a'))]; return F
@meuble(None, False)
def projecteur(): F = Forme(); F.cyl((0, 0, 0), (0, -.3, 0), .012, n=5, col=SOMBRE); F.boite((0, -.36, 0), (1., .14, .5), 'metal_peint', '#4a4d62', .02); F.boite((0, -.44, 0), (.9, .02, .4), 'uni', '#ffffff', 0, lueur=1.); [F.boite((x, -.47, 0), (.012, .012, .46), 'metal', '#8a8d9f', 0) for x in np.linspace(-.4, .4, 7)]; return F
@meuble()
def portant(graine=0): F = Forme(); q = np.random.default_rng(graine); [F.cyl((x, 0, 0), (x, 1.7, 0), .018, n=6, mat='metal', col=METAL) for x in (-.8, .8)]; F.cyl((-.8, 1.7, 0), (.8, 1.7, 0), .016, n=6, mat='metal', col=METAL); [F.boite((x, .06, 0), (.05, .05, .5), 'metal', METAL, 0) for x in (-.8, .8)]; [(F.boite((x, 1.68 - h / 2 - .06, 0), (.07, h, .42), 'tissu', c, .03, q.uniform(-9, 9))) for x, h, c in zip(np.linspace(-.68, .68, 11), q.uniform(.8, 1.35, 11), ['#6a2f3e', '#2f3a5a', '#c9b070', '#4a2f5a', '#d8d1e0', '#2a2536', '#7a4a3a', '#3f5a4c', '#8a3a4a', '#2a2536', '#b9a3c9'])]; return F
@meuble()
def decor_carton(n=0): F = Forme(); (F.cyl((0, 1.25, 0), (0, 1.25, .04), .95, n=28, mat='papier', col='#e8dfc0'), F.panneau_image((0, 1.25, .043), 1.6, 1.6, 'lune')) if n == 0 else [F.prisme(p, .03, 'papier', c, 'z') for p, c in (([(-.8, .1), (.8, .1), (.1, 1.1), (-.1, 1.1)], '#4d6a55'), ([(-.6, .8), (.6, .8), (.08, 1.75), (-.08, 1.75)], '#56755e'), ([(-.4, 1.5), (.4, 1.5), (0, 2.3)], '#628468'), ([(-.1, 0), (.1, 0), (.1, .15), (-.1, .15)], '#7a5a4a'))]; [F.boite((x, .5, -.2), (.05, 1., .04), 'bois', '#a5805c', 0, (-22, 0, 0)) for x in (-.4, .4)]; return F
@meuble()
def coiffeuse(): F = Forme(); F.boite((0, .74, 0), (1.4, .05, .5), 'bois', '#7a5a5a', .01, bois=0); [F.boite((x, .37, 0), (.3, .7, .44), 'bois', '#6a4a4c', .01, bois=1) for x in (-.52, .52)]; F.boite((0, 1.35, -.2), (1.3, .95, .05), 'bois', '#6a4a4c', .01); F.boite((0, 1.35, -.17), (1.04, .76, .01), 'glace', '#d5dcec', 0); [F.boule((x, y, -.15), .035, 8, 'uni', '#ffe2a8', lueur=.5) for x, y in [(sx * .59, 1. + i * .23) for sx in (-1, 1) for i in range(4)] + [(-.4 + i * .27, 1.78) for i in range(4)]]; F.tour((.3, .765, .05), [(0, 0), (.05, 0), (.04, .1), (.015, .14), (0, .15)], 10, 'faience', '#c98aa6'); return F
@meuble()
def servante(): F = Forme(); F.tour((0, 0, 0), [(.22, 0), (.2, .03), (.02, .05), (.014, 1.5)], 12, 'metal', SOMBRE); F.boule((0, 1.58, 0), .07, 10, 'uni', '#ffd9a0', lueur=.7); [F.tube([(math.cos(a) * .02, 1.48, math.sin(a) * .02), (math.cos(a) * .11, 1.58, math.sin(a) * .11), (math.cos(a) * .02, 1.7, math.sin(a) * .02)], .004, 4, 'metal', '#8a8d9f') for a in np.arange(0, 6.2, 1.047)]; return F
@meuble(None)
def chaine(pts='0,0,0;0,-1.4,.05', t=.06):
    """Chaîne suivant des points ; maillons alternés. Premier point : anneau au mur."""
    F = Forme(); Q = np.array([[float(x) for x in p.split(',')] for p in pts.split(';')]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = int(s[-1] / (t * 1.5)); C = np.stack([np.interp(np.linspace(0, s[-1], n), s, Q[:, i]) for i in range(3)], 1); c = '#6a6878'
    F.boite(Q[0] + [0, 0, -.01], (.16, .16, .03), 'metal', '#565468', .008); F.tube([Q[0] + [math.cos(a) * .06, math.sin(a) * .06 - .04, .03] for a in np.linspace(0, 6.283, 13)], .012, 6, 'metal', c, bouts=False)
    for i in range(1, n):
        d = C[i] - C[i - 1]; d /= max(np.linalg.norm(d), 1e-6); u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .8 else [1., 0, 0]); u /= np.linalg.norm(u); u = u if i % 2 else np.cross(d, u); F.tube([C[i] + d * math.cos(a) * t + u * math.sin(a) * t * .52 for a in np.linspace(0, 6.283, 7)], t * .18, 3, 'metal', c, bouts=False)
    return F
@meuble(None)
def planches(l=2.2, h=1.8, graine=0): F = Forme(); q = np.random.default_rng(graine); [(F.boite((q.uniform(-.06, .06), y, .03 + .012 * (i % 2)), (l, .2, .03), 'bois', ('#7a6458', '#6a5650', '#86705f')[i % 3], .006, (0, 0, q.uniform(-7, 7)), bois=0), [F.boule((x, y, .055), .012, 5, 'metal', '#a5a2b4') for x in (-l * .44, l * .44)]) for i, y in enumerate(np.arange(-h / 2 + .12, h / 2, .37))]; return F
@meuble()
def peluche(col='#a58a92', graine=0): F = Forme(); F.boule((0, .16, 0), (.12, .14, .1), 10, 'tissu', col); F.boule((.02 * (graine % 3 - 1), .36, .01), (.105, .1, .095), 10, 'tissu', col); [F.boule((s * .08, .45, 0), .036, 7, 'tissu', nuance(col, .85)) for s in (-1, 1)]; [F.boule((s * .13, .2, .04), (.04, .08, .04), 7, 'tissu', nuance(col, .92)) for s in (-1, 1)]; [F.boule((s * .07, .04, .12), (.045, .042, .09), 7, 'tissu', nuance(col, .92)) for s in (-1, 1)]; F.boule((0, .335, .095), (.04, .03, .02), 7, 'tissu', nuance(col, 1.2)); F.boule((-.04, .375, .092), .014, 6, 'plastique', '#17121f'); [F.boite((.04, .375, .1), (.034, .008, .004), 'uni', '#17121f', 0, (0, 0, a)) for a in (45, -45)]; return F
@meuble()
def assiettes(n=6): F = Forme(); q = np.random.default_rng(n); [F.tour((q.uniform(-.015, .015), i * .022, q.uniform(-.015, .015)), [(0, 0), (.07, 0), (.12, .018), (.115, .022), (.07, .006), (0, .006)], 14, 'faience', '#d8d1da') for i in range(n)]; return F
@meuble()
def couverture(col='#5a4450'): F = Forme(); x, z = np.meshgrid(np.linspace(-.6, .6, 11), np.linspace(-.45, .45, 9), indexing='ij'); y = .05 + .05 * np.sin(x * 9 + z * 4) + .05 * np.cos(z * 11 - x * 5) + .06 * np.exp(-(x * x + z * z) * 6); V = np.stack([x + .06 * np.sin(z * 7), y, z + .05 * np.sin(x * 6)], -1).reshape(-1, 3); a = (np.arange(10)[:, None] * 9 + np.arange(8)).ravel(); F.mail(V, np.concatenate([np.stack([a, a + 1, a + 10], 1), np.stack([a, a + 10, a + 9], 1)]), 'tissu', col); return F
@meuble(None, portee=130.)
def maison(l=7., h=6., col='#2c2a3e', graine=0): F = Forme(); q = np.random.default_rng(graine); F.boite((0, h / 2, 0), (l, h, .6), 'uni', col, 0); F.prisme([(-l / 2 - .3, h), (l / 2 + .3, h), (0, h + l * .32)], .6, 'uni', nuance(col, .7), 'z'); [F.boite((x, y, .31), (.8, 1., .01), 'uni', *((('#e8b56a', 0, None, '', 0, None, .35)) if q.random() < .22 else ('#171626', 0))) for x in np.arange(-l / 2 + 1., l / 2 - .5, 1.6) for y in np.arange(1.5, h - .6, 1.9)]; return F
@meuble('propre', portee=100.)
def pilier_grille(h=3.1): F = Forme(); F.boite((0, h / 2, 0), (.7, h, .7), 'brique', '#94798a', .02); F.boite((0, h + .06, 0), (.86, .12, .86), 'pierre', '#a39aa8', .02); F.boule((0, h + .36, 0), .24, 14, 'pierre', '#a39aa8'); F.solide((0, h / 2, 0), (.7, h, .7)); return F
@meuble(None, portee=70.)
def grille(l=2.35, h=1.9, col='#3a3548'): F = Forme(); X = np.arange(-l / 2 + .07, l / 2, .15); [(F.cyl((x, 0, 0), (x, h, 0), .015, n=4, mat='metal_peint', col=col, bouts=False), F.cyl((x, h, 0), (x, h + .13, 0), .028, .002, n=4, mat='metal_peint', col=col, bouts=False)) for x in X]; [F.boite((0, y, 0), (l, .045, .035), 'metal_peint', col, 0) for y in (.16, h - .18)]; F.boite((l / 2, h / 2, 0), (.07, h + .12, .07), 'metal_peint', col, 0); return F
@meuble(None)
def radiateur(l=1.): F = Forme(); [F.boite((x, .38, .07), (.055, .56, .1), 'metal_peint', '#cfc8d6', 0) for x in np.arange(-l / 2 + .04, l / 2, .085)]; [F.boite((0, y, .07), (l, .05, .07), 'metal_peint', '#bdb6c6', 0) for y in (.14, .62)]; F.cyl((l / 2, .14, .07), (l / 2 + .08, .14, .07), .012, n=5, mat='metal', col=METAL); return F
@meuble(None)
def rideau(l=1.1, h=2.2, col='#5a3a5e', ouvert=1.):
    F = Forme(); n = 17; x = np.linspace(-l / 2, l / 2, n); z = .05 * np.sin(x * 34 / max(1, l)) + .02 * np.sin(x * 13); V = [(xx * (1 + .1 * j / 3), -h * j / 3, zz * (.6 + .8 * j / 3)) for j in range(4) for xx, zz in zip(x, z)]; F.mail(V, [t for j in range(3) for i in range(n - 1) for a in (j * n + i,) for t in ((a, a + n, a + n + 1), (a, a + n + 1, a + 1))], 'velours', col, souple=0); F.cyl((-l * .56, .02, 0), (l * .56, .02, 0), .014, n=5, mat='metal', col='#b9a07a'); return F
@meuble()
def range_velos(): F = Forme(); [F.tube([(x, 0, -.25), (x, .7, -.25), (x, .7, .25), (x, 0, .25)], .02, 6, 'metal', METAL) for x in np.arange(-1.2, 1.3, .6)]; F.cyl((-1.2, .02, .25), (1.2, .02, .25), .02, n=6, mat='metal', col=METAL); return F

# ── couloirs ──
BL, RO, VE = '#7f8fb4', '#9a7f96', '#7f9a94'; N1, N2, S1, S2 = -10.285, -7.315, 7.315, 10.285  # axes des casiers contre chaque mur
for a in ((-9.2, N1, 0, 2, BL), (-3.4, N1, 0, 2, BL), (6.5, N1, 0, 4, BL), (14.9, N1, 0, 1, BL), (4.1, N2, 180, 3, VE), (11.9, N2, 180, 3, VE), (4.1, S1, 0, 3, RO), (11.9, S1, 0, 3, RO), (-12.7, S2, 180, 1, RO, 3), (-6.2, S2, 180, 3, RO), (6.2, S2, 180, 3, RO), (13.1, S2, 180, 2, RO), (-18.285, -3.9, 90, 3, BL), (-18.285, 3.3, 90, 3, BL), (18.285, -4.4, -90, 2, VE), (18.285, 4.6, -90, 2, VE), (15.315, -3.4, 90, 3, VE), (15.315, 3.4, 90, 3, VE)): casiers(*a)
# emplacements libres entre les rangées : place exacte d'un casier-cachette
CACHES = [(-6.3, -10.26, 0), (10.35, -10.26, 0), (14.75, -7.34, 180), (1.2, 7.34, 0), (14.75, 7.34, 0), (-9.1, 10.26, 180), (9., 10.26, 180), (-18.26, -.3, 90), (18.26, -2.3, -90), (15.34, 0, 90)]
for n in ('boucle_n', 'boucle_s'): dans(n); a, b = m.zones[m.z]['a'], m.zones[m.z]['b']; [m.fixe.quad((a[0] + .1, .004, z + .05), (b[0] - .1, .004, z + .05), (b[0] - .1, .004, z - .05), (a[0] + .1, .004, z - .05), 'uni', '#6f7fa6') for z in ((a[2] + b[2]) / 2 - 1., (a[2] + b[2]) / 2 + 1.)]
for x, z_, r, im, l, h_ in ((-14.3, -10.51, 0, 'courir', .55, 0), (-7.35, -10.51, 0, 'club', .5, .5), (-1.1, -10.51, 0, 'silence', .5, 0), (3.4, -10.51, 0, 'plan', .9, .66), (13.5, -10.51, 0, 'disparu', .5, 0), (6.4, -7.09, 180, 'courir', .5, 0), (-14.6, -7.09, 180, 'cantine', .5, 0), (-8.55, -7.09, 180, 'dessin2', .34, 0), (-8.5, 7.09, 0, 'cantine', .5, 0), (-5.5, 7.09, 0, 'dessin3', .34, 0), (9.55, 7.09, 0, 'maths', .5, 0), (-17.2, 10.51, 180, 'plan', .9, .66), (3.35, 10.51, 180, 'silence', .4, 0), (-3.3, 10.51, 180, 'courir', .4, 0), (17.6, 10.51, 180, 'disparu', .5, 0), (-18.51, .35, 90, 'dessin5', .3, 0), (-18.51, 6.4, 90, 'courir', .5, 0), (-18.51, -6.4, 90, 'maths', .5, 0), (18.51, -6.4, -90, 'cantine', .5, 0), (18.51, 2.75, -90, 'disparu', .4, 0), (15.09, 6.3, 90, 'silence', .5, 0), (15.09, -6.3, 90, 'dessin0', .34, 0)): P('affiche', (x, 1.62, z_), r, img=im, l=l, h=h_)
P('tableau_liege', (-2.4, 1.62, -7.085), 180, l=.36, h=.9, graine=2); P('tableau_liege', (18.515, 1.6, -.9), -90, l=2.2, h=1.2, graine=1)
for x, z_, r in ((-13, -7.5, 180), (-3.8, -7.5, 180), (-10.2, 7.5, 0), (-1, 7.5, 0), (-15.5, -1.6, -90), (-15.5, 4.8, -90)): P('banc', (x, 0, z_), r)
for x, z_, r in ((-10.2, -7.09, 180), (-1, -7.09, 180), (-13, 7.09, 0), (-3.8, 7.09, 0), (-15.09, 1.6, -90), (-15.09, -4.8, -90)): P('radiateur', (x, 0, z_), r, l=1.4)
P('fontaine', (-14.4, 0, 10.3), 180); P('fontaine', (.0, 0, -10.3), 0); P('poubelle', (-14.9, 0, -10.2)); P('poubelle', (3.6, 0, 10.3)); P('poubelle', (18.3, 0, .55)); P('plante', (.6, 0, -7.5), 201, 1.1, graine=0); P('plante', (-18.1, 0, 10.1), 42, 1.3, graine=0); P('plante', (18.1, 0, 10.1), 176, 1.2, graine=2)
for x, z_, r in ((-11.4, -10.5, 0), (13.9, -10.5, 0), (-3.7, 10.5, 180), (14.95, 10.5, 180), (-18.5, 7., 90)): P('extincteur', (x, .7, z_), r)
[P('haut_parleur', p, r) for p, r in (((-7.4, 2.85, -10.51), 0), ((9.6, 2.85, -7.09), 180), ((-9.1, 2.85, 10.51), 180), ((9.6, 2.85, 7.09), 0), ((-18.51, 2.85, -.3), 90), ((18.51, 2.85, -.9), -90))]; [P('horloge', p, r) for p, r in (((-14.2, 2.7, -10.51), 0), ((3.4, 2.65, -10.51), 0), ((3.6, 2.65, 10.51), 180))]; [P('camera_mur', p, r) for p, r in (((-18.4, 3.1, -10.4), 45), ((18.4, 3.1, 10.4), -135), ((18.4, 3.1, -10.4), -45), ((-18.4, 3.1, 10.4), 135))]
# plaques des salles
def plaque(img, x, z, r, l=.26, h=.17): P('enseigne', (x, 1.72, z), r, img=img, l=l, h=h, lueur=.04)
for a in (('n101', -18.5, 7.42, 90), ('n102', -18.5, -7.42, 90), ('n103', -11.6, -10.5, 0), ('n104', -11., 10.5, 180), ('n105', 9.4, 10.5, 180), ('infirmerie', 16.95, 10.5, 180, .56, .18), ('biblio', 9.45, -7.1, 180, .62, .2), ('biblio', 6.55, 7.1, 0, .62, .2), ('wc', -14.8, 10.5, 180, .24, .24), ('n106', 16.5, -10.5, 0)): plaque(*a)
[P('enseigne', p, 90, double=True) for p in ((-3.6, 2.95, 8.8), (3.6, 2.95, 8.8), (-14.6, 2.95, -8.8), (14.6, 2.95, -8.8))]; P('enseigne', (16.8, 2.95, 1.2), 0, double=True)
# traces du temps
[P('decalque', p, r, l=l, img=i) for p, r, l, i in (((-6.3, .006, -8.4), (-90, 0, 20), 1.5, 'encre1'), ((12.8, .006, 8.6), (-90, 0, 70), 1.3, 'encre2'), ((-14., 2.2, -10.515), 0, 1.4, 'fissure'), ((9.2, 2.5, 10.515), 180, 1.6, 'fissure'), ((-18.515, 2.4, -1.4), 90, 1.4, 'fissure'), ((18.3, 3.1, -10.2), -45, .8, 'toile_araignee'), ((-14.9, 1.3, -10.515), 0, .8, 'griffes'))]

# ── hall ──
dans('hall')
for sg in (-1, 1):
    xm, la, xr = sg * 5.86, 2.12, sg * 4.84
    for i in range(20): y = .18 * (i + 1); z_ = 19.4 - .3 * (i + .5); m.fixe.boite((xm, y / 2, z_), (la, y, .3), 'bois', '#6a4d5a', 0, solide=True, bois=0, sauf='y-,z-'); m.fixe.boite((xm, y + .008, z_ + .01), (la + .03, .03, .33), 'bois', '#a07a66', .006, bois=0); m.fixe.boite((xm, y + .024, z_), (1.1, .006, .3), 'velours', '#7a3040', 0); m.fixe.boite((xr, y + .43, z_), (.035, .84, .035), 'metal_peint', '#3a3548', 0); m.bloc((xr, y + .45, z_), (.1, 1., .3))
    m.fixe.tube([(xr, 1.02, 19.5), (xr, 4.6, 13.55), (xr, 4.62, 13.4)], .045, 8, 'bois', '#7a5648'); m.fixe.boite((xr, .62, 19.52), (.2, 1.24, .2), 'bois', '#5f4238', .014); m.fixe.boule((xr, 1.34, 19.52), .13, 14, 'bois', '#a07a66'); P('pilier', (sg * 3.4, 0, 13.2), 0, h=H, t=.42, mat='platre', col='#cfc3c8')
m.fixe.boite((0, 3.5, 13.44), (9.7, .34, .1), 'bois', '#6a4d5a', .012, bois=0, decoupe=1.6); m.fixe.boite((0, 4.62, 13.4), (9.6, .07, .1), 'bois', '#7a5648', .012, bois=0, decoupe=1.6); [m.fixe.boite((x, 4.12, 13.4), (.035, .94, .035), 'metal_peint', '#3a3548', 0) for x in np.arange(-4.7, 4.75, .2)]; m.bloc((0, 4.15, 13.4), (9.6, 1.1, .12))
[P('porte', (x - .475, 3.6, 10.7), 0, num=n, col='#7a5648') for x, n in ((-4.6, '201'), (4.6, '202'))]; [P('cadre_porte', (x, 3.6, 10.69), 0, col='#5a4c66', ep=.06) for x in (-4.6, 4.6)]
P('lettres', (0, 4.7, 13.36), 0, e=1.15); P('horloge', (-5.4, 6.1, 10.69), 0, e=1.7); [P('cadre', (x, 4.75, 10.69), 0, img=i, l=.7, h=.55) for x, i in ((-2.6, 'photo'), (-1.3, 'dessin3'), (1.3, 'dessin2'), (2.6, 'photo'))]
P('decalque', (0, .006, 17.2), (-90, 0, 90), l=5.6, h=3.2, img='tapis'); P('vitrine_trophees', (-4.5, 0, 14.9), 90); P('comptoir', (3.9, 0, 17.2), -90, l=2.4, col='#6a4d5a'); P('lampe_table', (3.9, .95, 16.4)); P('pile_livres', (3.9, .95, 17.9), graine=3)
P('banc', (-4.35, 0, 17.4), 90, l=1.6); P('plante', (-2.3, 0, 20.9), 134, 1.7, graine=2); P('plante', (2.3, 0, 20.9), 268, 1.6, graine=1); P('plante', (-3.4, 0, 12.4), 335, 1.1, graine=2); P('tableau_liege', (-5.2, 1.62, 10.69), 0, l=2., h=1.2, graine=8); P('affiche', (5.2, 1.7, 10.69), 0, img='plan', l=1.2, h=.88); P('poubelle', (6.5, 0, 20.8)); P('extincteur', (-6.9, .7, 20.6), 90); P('enseigne', (0, 3.16, 21.5), 180, l=.8, h=.3, lueur=.7); P('haut_parleur', (-6.9, 5.2, 16), 90); [P('cadre', (sg * 6.9, 1.75 + .6 * i, 18.6 - i * 1.), -sg * 90, img=im, l=.62, h=.5) for sg in (-1, 1) for i, im in enumerate(('photo', 'dessin3', 'photo', 'dessin2', 'photo'))]; [m.fixe.boite((sg * 6.96, 4.9, 16.1), (.06, .1, 10.8), 'bois', '#7a5648', 0, bois=2) for sg in (-1, 1)]; [P('cadre', (sg * 6.9, 5.9, z_), -sg * 90, img=im, l=1.3, h=1.) for sg in (-1, 1) for z_, im in ((14., 'photo'), (18.4, 'affiche_ville'))]; [P('fanions', (0, 6.7, z_), 0, l=13., cols='#e6dfd0,#8a3a4a,#56688f') for z_ in (15.6, 18.6)]

# ── classe de Miss Locky ──
dans('classe'); P('tableau_noir', (-23.2, 1.62, 10.49), 180, l=4.2, h=1.35); P('bureau_prof', (-25.8, 0, 9.1), 180); P('chaise', (-25.8, 0, 9.95), 180); P('globe', (-26.3, .78, 9.1)); P('pile_livres', (-25.4, .78, 9.05), graine=1)
PLACES = [(x, z_) for z_ in (6.9, 5.3, 3.7, 2.1) for x in (-25.7, -23.9, -22.1, -20.3)]; PLACE_ALICE = (-20.3, 3.7)
for i, (x, z_) in enumerate(PLACES):
    P('bureau_eleve', (x, 0, z_), 0); (x, z_) != PLACE_ALICE and P('chaise_ecole', (x + g.uniform(-.06, .06), 0, z_ - .58 + g.uniform(-.05, .05)), g.uniform(-9, 9)); i % 3 == 0 and P('decalque', (x + g.uniform(-.1, .1), .772, z_), (-90, 0, g.uniform(-15, 15)), l=.21, h=.28, img='dessin5'); i % 5 == 1 and P('pile_livres', (x + .12, .765, z_ + .02), g.uniform(0, 90), graine=i)
[P('etagere', (x, 0, .3), 0, l=1.4, h=1.9, graine=k % 2) for x, k in ((-26.4, 11), (-25., 12))]; P('armoire', (-22., 0, .4), 0, l=1.3); P('cadre', (-23.5, 1.75, .09), 0, img='photo', l=.8, h=.6); [P('affiche', (x, 1.7, .09), 0, img=i, l=.32) for x, i in ((-18.95, 'dessin0'), (-21.1, 'dessin3'))]; [P('affiche', (-18.69, 1.75, z_), -90, img=i, l=l) for z_, i, l in ((1.2, 'dessin2', .34), (1.75, 'dessin0', .32), (2.3, 'dessin3', .34), (4.2, 'silence', .5), (5.6, 'courir', .5))]; [P('radiateur', (-27.3, 0, z_), 90, l=1.3) for z_ in (2.2, 5.3)]; P('horloge', (-20.2, 2.75, 10.5), 180); P('haut_parleur', (-26.6, 2.85, 10.51), 180); P('poubelle', (-27., 0, 8.)); P('plante', (-19.1, 0, 10.1), 243, 1.1, graine=0)
# ── maths ──
dans('maths'); P('tableau_noir', (-23.2, 1.62, -10.49), 0, l=4.2, h=1.35, img='tableau_maths'); P('bureau_prof', (-26., 0, -9.1), 0); P('chaise', (-26., 0, -9.95), 0); P('pile_livres', (-25.6, .78, -9.1), graine=4); P('compas_regle', (-19.75, 1.7, -10.5), 0)
for i, (x, z_) in enumerate([(x, z_) for z_ in (-6.9, -5.3, -3.7, -2.1) for x in (-25.7, -23.9, -22.1, -20.3)]): P('bureau_eleve', (x, 0, z_), 180, col='#9aa2b4'); P('chaise_ecole', (x + g.uniform(-.06, .06), 0, z_ + .58), 180 + g.uniform(-9, 9), col='#7f8aa6'); i % 3 == 1 and P('decalque', (x, .772, z_), (-90, 0, 180 + g.uniform(-15, 15)), l=.21, h=.28, img='dessin4')
P('solides', (-23.4, H, -4.6)); P('solides', (-22.6, H, -7.4), 170); P('tabouret', (-27., 0, -.42), h=.5); P('etagere', (-22.6, 0, -.3), 180, l=1.4, h=1.9, graine=1); P('armoire', (-24.4, 0, -.4), 180, l=1.3, col='#6d7286'); [P('affiche', (-18.69, 1.75, z_), -90, img=i, l=l) for z_, i, l in ((-1.4, 'maths', .6), (-2.6, 'dessin4', .32), (-3.1, 'dessin4', .32), (-5.4, 'courir', .5))]; P('affiche', (-21.3, 1.7, -.09), 180, img='maths', l=.55); [P('radiateur', (-27.3, 0, z_), 90, l=1.3) for z_ in (-5.3, -2.2)]; P('horloge', (-26.3, 2.7, -10.5), 0); P('poubelle', (-19.1, 0, -10.1))
# ── musique ──
dans('musique'); P('piano', (-9.6, 0, -19.25), 0); P('tabouret', (-9.6, 0, -18.55), h=.5); P('lampe_table', (-9.1, 1.24, -19.35)); P('batterie', (-6.3, 0, -18.4), -40); P('contrebasse', (-14.7, 0, -11.3), 120); P('enceinte', (-5.5, 0, -16.4), -90); P('decalque', (-10.2, .006, -15.6), (-90, 0, 0), l=3.4, img='tapis_rond')
for a in np.linspace(-1.05, 1.05, 6): x, z_ = -10.2 + math.sin(a) * 2.8, -17.1 + math.cos(a) * 2.9; P('chaise_ecole', (x, 0, z_), 180 + math.degrees(a), col='#8a5a5c'); P('pupitre', (x - math.sin(a) * .72, 0, z_ - math.cos(a) * .72), math.degrees(a))
P('etagere', (-14.95, 0, -17.6), 90, l=1.4, h=1.9, graine=1); P('affiche', (-15.1, 1.75, -14.4), 90, img='club', l=.7, h=.7); P('affiche', (-5.09, 1.8, -13), -90, img='dessin3', l=.4); P('commode', (-5.4, 0, -12.6), -90, l=1.2); P('plante', (-5.6, 0, -11.2), 84, 1.1, graine=0); P('cadre', (-8.4, 1.75, -10.69), 180, img='photo', l=.8, h=.6)
for x in (-12.4, -8.): m.fixe.boite((x, H + .02, -15.2), (2.1, .1, .07), 'metal_peint', '#5a4c66', 0); m.fixe.boite((x, H + .02, -15.2), (.07, .1, 3.7), 'metal_peint', '#5a4c66', 0); [m.fixe.boite((x + sx * 1.02, H + .1, -15.2), (.06, .24, 3.7), 'platre', '#b5a9b2', 0) for sx in (-1, 1)]; [m.fixe.boite((x, H + .1, -15.2 + sz * 1.82), (2.1, .24, .06), 'platre', '#b5a9b2', 0) for sz in (-1, 1)]; m.fixe.boite((x, H + .16, -15.2), (2., .01, 3.6), VERRE, '#aebcf0', 0)
# ── coulisses ──
dans('coulisses'); [P('portant', (x, 0, z_), 0, graine=k) for x, z_, k in ((-7.4, -20.6, 1), (-9.6, -20.6, 2), (-12.6, -25.3, 3))]; P('coiffeuse', (-9.4, 0, -25.6), 0); P('tabouret', (-9.4, 0, -24.9), h=.48); P('decor_carton', (-14.2, 0, -25.3), 60, n=1); P('decor_carton', (-6.6, 0, -25.6), 0, n=0); P('caisse', (-11.9, 0, -20.3), 12, t=.8); P('caisse', (-11.85, .8, -20.35), -14, t=.5); P('enceinte', (-5.5, 0, -22.4), -90, h=1.2); P('fauteuil', (-11.1, 0, -25.2), 20, col='#7a3040')
# ── gymnase ──
dans('gym'); xs, zs0, zs1 = -2., -22., -12.6; zm = (zs0 + zs1) / 2; m.fixe.boite(((xs - 4.92) / 2, .45, zm), (xs + 4.92, .9, zs1 - zs0), 'bois', '#7a5a4c', .012, solide=True, bois=2, decoupe=1.6); m.fixe.boite((xs + .015, .45, zm), (.03, .8, zs1 - zs0 - .1), 'bois', '#5f3f4a', 0, bois=2)
for s, z0 in ((1, zs1), (-1, zs0)): [m.fixe.boite((-3.5, .1125 * (3 - i), z0 + s * (.15 + .3 * i)), (1.4, .225 * (3 - i), .3), 'bois', '#8a6a58', .006, solide=True, bois=0) for i in range(3)]
for z_ in (zs0 + .25, zs1 - .25): m.fixe.boite((xs - .1, 3.2, z_), (.3, 6.4, .5), 'bois', '#5f3f4a', .012, bois=1); m.bloc((xs - .1, 2.6, z_), (.3, 3.4, .5))
m.fixe.boite((xs - .1, 5.9, zm), (.34, 1.2, zs1 - zs0), 'bois', '#6a4654', .012, bois=2, decoupe=2.); [P('rideau', (xs - .34, 5.4, z_), 90, l=2., h=4.5, col='#7a2436') for z_ in (zs0 + 1.4, zs1 - 1.4)]; [P('rideau', (-4.6, 5.2, z_), 90, l=2.6, h=4.3, col='#4a1a2a') for z_ in np.arange(zs0 + 1.6, zs1 - .5, 2.15)]; P('fanions', (xs + .12, 5.4, zm), 90, l=8., cols='#e6dfd0,#8a3a4a,#56688f')
P('servante', (-3.3, .9, -17.3)); P('enceinte', (xs - .75, .9, zs0 + .9), 80); P('enceinte', (xs - .75, .9, zs1 - .9), 100); P('panier_basket', (15.88, 0, -19.1), -90); P('gradins', (8.6, 0, -25.95), 0, l=10., n=3); [P('espalier', (x, 0, -10.7), 180) for x in (4.6, 6.5, 8.4)]; [P('matelas', p, 0) for p in ((14.8, 0, -12), (14.8, .22, -12.02), (14.75, .44, -11.98))]; P('bac_ballons', (15.4, 0, -16.2), 90); P('banc', (-3., 0, -11.0), 180, l=2.)
def ligne(x0, z0, x1, z1, c='#e6dfe8', e=.05): m.fixe.quad((min(x0, x1) - e / 2, .004, max(z0, z1) + e / 2), (max(x0, x1) + e / 2, .004, max(z0, z1) + e / 2), (max(x0, x1) + e / 2, .004, min(z0, z1) - e / 2), (min(x0, x1) - e / 2, .004, min(z0, z1) - e / 2), 'uni', c)
[ligne(*l) for l in ((-1.2, -25., 15.2, -25.), (-1.2, -12.6, 15.2, -12.6), (-1.2, -25., -1.2, -12.6), (15.2, -25., 15.2, -12.6), (7, -25., 7, -12.6), (10.6, -21., 15.2, -21.), (10.6, -17.2, 15.2, -17.2), (10.6, -21., 10.6, -17.2))]; an = np.linspace(0, 6.2832, 33); [m.fixe.quad(*[(7 + math.cos(a) * r, .005, -18.8 + math.sin(a) * r) for a, r in ((a1, 1.8), (a0, 1.8), (a0, 1.86), (a1, 1.86))], 'uni', '#c2505a') for a0, a1 in zip(an, an[1:])]
[P('porte_metal', (.4 - s * .95, 0, -27.56), 0 if s > 0 else 180, l=.95, col='#5d6f92') for s in (1, -1)]; P('enseigne', (.4, 2.75, -27.46), 0, l=.7, h=.27, lueur=.8); P('horloge', (12, 3.3, -10.69), 180, e=1.4); P('haut_parleur', (15.9, 4.2, -14), -90); P('extincteur', (13.4, .7, -10.7), 180); [m.fixe.boite((x, HG - .22, -19.1), (.18, .4, 16.9), 'metal_peint', '#5a5f7c', 0) for x in (-1., 2.8, 7.6, 12.)]
# ── réserve ──
dans('reserve'); [P('rayonnage', p, r, l=2., graine=k % 2) for p, r, k in (((19.4, 0, -16.7), 0, 1), ((21.6, 0, -16.7), 0, 2), ((23.65, 0, -14.6), -90, 3), ((23.65, 0, -12.3), -90, 4), ((20.6, 0, -13.6), 0, 5))]; P('carton', (22.6, 0, -11.2), 10); P('carton', (22.1, 0, -11.2), -20, t=.36); P('carton', (22.6, .45, -11.2), 30, t=.3); P('bac_ballons', (19.1, 0, -11.1), 0); P('matelas', (17.2, 0, -16.2), 0); P('matelas', (17.2, .22, -16.2), 0, col='#8a3a4a'); P('caisse', (20.6, 0, -11.1), 8, t=.6); P('affiche', (16.09, 1.7, -12), 90, img='interdit', l=.7, h=.48)
# ── bibliothèque ──
dans('biblio'); k = 0
for x0, z_, r in ((2.1, -6.72, 0), (10.95, -6.72, 0), (2.1, 6.72, 180), (10.95, 6.72, 180)):
    for i in range(3 if x0 < 5 else 2): k += 1; P('rayon_livres', (x0 + i * 1.74, 0, z_), r, l=1.7, h=2.9, n=7, graine=k % 3)
for i in range(7): k += 1; P('rayon_livres', (14.74, 0, -5.4 + i * 1.8), -90, l=1.7, h=2.9, n=7, graine=k % 3)
[P('rayon_livres', (12., 0, z_), 0, l=2.9, h=2.2, n=5, graine=j % 2, double=1) for j, z_ in enumerate((-4.3, -1.75, 1.75, 4.3))]
for j, z_ in enumerate((-4.4, 0, 4.4)):
    P('table_lecture', (3.4, 0, z_), 90); [P('lampe_verte', (3.4, .765, z_ + d), 90 * (1 if d > 0 else -1)) for d in (-.55, .55)]; [P('chaise', (3.4 + s * .82, 0, z_ + d), -90 * s) for s in (-1, 1) for d in (-.55, .55)]; P('pile_livres', (3.2, .77, z_ + .1), 30 * j, graine=j); P('decalque', (3.55, .772, z_ - .1), (-90, 0, 70), l=.2, h=.27, img='dessin5')
P('decalque', (8, .006, 0), (-90, 0, 0), l=4., img='tapis_rond'); P('fauteuil', (6.7, 0, -1.6), 45, col='#4f6a5c'); P('fauteuil', (6.7, 0, 1.6), 135, col='#4f6a5c'); P('fauteuil', (9.4, 0, 1.6), -135, col='#6a4a5e'); P('table_basse', (8., 0, 0), 0, l=1., prof=.6); P('globe', (8., .41, 0), e=1.3); P('echelle', (5.6, 0, -6.2), 0); P('comptoir', (6.3, 0, 4.4), 90, l=1.8, col='#5b4240'); P('lampe_table', (6.3, .95, 5.)); P('affiche', (9.6, 1.8, -6.91), 0, img='silence', l=.5); P('enseigne', (8, 2.7, 6.9), 180); P('enseigne', (8, 2.7, -6.9), 0); P('horloge', (8, 3.6, 6.9), 180, e=1.4); P('plante', (5.7, 0, -2.9), 218, 1.5, graine=2)
for x in (7.33, 8.67): m.fixe.boite((x, HB + .04, 0), (.07, .12, 5.2), 'metal_peint', '#5a4c66', 0)
for z_ in (-1.3, 0, 1.3): m.fixe.boite((8, HB + .04, z_), (4., .12, .07), 'metal_peint', '#5a4c66', 0)
m.fixe.boite((8, HB + .1, 0), (4., .01, 5.2), VERRE, '#aebcf0', 0); [m.fixe.boite((8 + s * 2.03, HB + .1, 0), (.08, .3, 5.36), 'platre', '#b5a79c', 0) for s in (-1, 1)]; [m.fixe.boite((8, HB + .1, s * 2.64), (4., .3, .08), 'platre', '#b5a79c', 0) for s in (-1, 1)]; [m.fixe.boite((x, HB - .12, 0), (.22, .24, 13.8), 'bois', '#5b4240', 0, bois=2) for x in (5.4, 10.6)]
# ── informatique et surveillance ──
dans('info'); P('mur_ecrans', (-13.48, .25, 14.6), 90, nx=4); P('comptoir', (-12.3, 0, 14.6), 90, l=3.6, col='#3e4663'); [P('ordinateur', (-12.35, .95, z_), 90, img=i) for z_, i in ((13.4, 'cameras'), (14.6, 'ecran'), (15.8, 'cameras'))]; P('micro_annonce', (-12.1, .95, 14.05), 90); P('chaise_bureau', (-11.3, 0, 14.4), -80); P('chaise_bureau', (-11.2, 0, 15.8), -120); [P('armoire_serveur', (x, 0, 17.05), 180) for x in (-13.1, -12.4)]; [(P('table', (-7.55, 0, z_), -90, l=1.5, prof=.7), P('ordinateur', (-7.5, .78, z_ - .35), -90, img='ecran'), P('ordinateur', (-7.5, .78, z_ + .4), -90, img='mire'), P('chaise_bureau', (-8.5, 0, z_), 90 + 14 * j)) for j, z_ in enumerate((14.4, 16.2))]; P('affiche', (-13.5, 1.7, 11.6), 90, img='interdit', l=.7, h=.48); P('carton', (-13.1, 0, 11.2), 5); P('poubelle', (-7.4, 0, 13.3)); P('cadre', (-9., 1.75, 10.69), 0, img='plan', l=.9, h=.66)
[m.fixe.tube([(x0, .015, 14.6), ((x0 + x1) / 2, .015, z1 - .5), (x1, .015, z1)], .012, 5, 'plastique', '#17151f') for x0, x1, z1 in ((-12., -7.8, 14.), (-12., -12.6, 16.6), (-12.1, -7.8, 16.4))]
# ── toilettes ──
dans('toilettes'); [(P('cabine', (-17.77, 0, 12.3 + i * 1.12), 90, ouvert=o), P('toilette', (-18.1, 0, 12.3 + i * 1.12), 90)) for i, o in enumerate((70, 0, 35, 0))]; [(P('lavabo', (-13.72, 0, z_), -90), P('miroir', (-13.7, 1.5, z_), -90)) for z_ in (12.2, 13.2, 14.2, 15.2)]; P('radiateur', (-16.1, 0, 17.5), 180, l=1.2); P('poubelle', (-14., 0, 16.2)); P('decalque', (-15.4, .006, 15.), (-90, 0, 30), l=1.3, img='encre2'); P('decalque', (-13.685, 2.1, 14.7), -90, l=.9, h=1.2, img='coulure')
# ── direction ──
dans('direction'); P('grand_bureau', (10.3, 0, 15.), 180); P('fauteuil', (10.3, 0, 16.3), 180, col='#4a3040'); P('telephone', (9.55, .8, 15.), 200); P('micro_annonce', (10.9, .8, 15.1), 200); P('lampe_table', (11.2, .8, 14.75)); P('pile_livres', (9.95, .8, 14.7), graine=6); [P('chaise', (x, 0, 13.4), a, assise='#7a3040') for x, a in ((9.6, 8), (11., -10))]; P('decalque', (10.3, .006, 14.2), (-90, 0, 0), l=3.8, h=2.6, img='tapis'); [P('etagere', (7.28, 0, z_), 90, l=1.4, h=1.9, graine=k) for z_, k in ((14.6, 0), (16.3, 1))]; P('meuble_tele', (13.25, 0, 14.6), -90, l=1.6); [P('tele', (13.3, .5, z_), -90, img='cameras', l=.7) for z_ in (14.2, 15.)]; P('armoire', (13.2, 0, 16.6), -90, l=1.3, col='#6a4a42'); P('plante', (8.3, 0, 17.1), 352, 1.5, graine=1); P('cadre', (8.4, 1.8, 10.69), 0, img='photo', l=1., h=.76); P('cadre', (12.2, 1.8, 10.69), 0, img='affiche_ville', l=.6, h=.8)
# ── infirmerie ──
dans('infirmerie'); [P('lit_hopital', (20.9, 0, z_), -90) for z_ in (12., 14.1, 16.2)]; [P('paravent', (20.6, 0, z_), 0) for z_ in (13.05, 15.15)]; [P('perfusion', (21.6, 0, z_)) for z_ in (12.8, 16.95)]; P('armoire_pharma', (13.95, 0, 14.4), 90); P('armoire_pharma', (13.95, 0, 15.6), 90); P('table', (14.6, 0, 17.1), 180, l=1.5, prof=.7, col='#b9c5c9'); P('chaise_bureau', (14.8, 0, 16.3), 0, col='#6a9a9a'); P('lampe_table', (14.2, .78, 17.2)); P('lavabo', (18.2, 0, 10.69), 0); P('miroir', (18.2, 1.5, 10.69), 0); P('cadre', (17.4, 1.7, 10.69), 0, img='croix', l=.4, h=.4); P('affiche', (19.4, 1.7, 10.69), 0, img='silence', l=.5); P('poubelle', (18.8, 0, 11.)); P('chaise', (17.1, 0, 17.), 180, assise='#6a9a9a'); P('table_nuit', (21.6, 0, 11.2), -90, col='#b9c5c9')
# ── cantine ──
dans('cantine'); [P('table_cantine', (x, 0, z_), 0) for x in (22.4, 26.6) for z_ in (-8.6, -6., -3.4, -.8)]; P('self_service', (26., 0, 3.35), 180); P('distributeur', (19.1, 0, -5.), 90); P('distributeur', (19.1, 0, -3.8), 90); P('poubelle', (19., 0, -.4)); P('poubelle', (19., 0, -.95), col='#6a8a5a'); P('plante', (30., 0, -10.), 126, 1.6, graine=0); P('plante', (30.1, 0, .5), 193, 1.3, graine=1); P('affiche', (24.6, 1.8, -10.51), 0, img='cantine', l=.8); P('affiche', (26.2, 1.75, -10.51), 0, img='dessin3', l=.45); P('affiche', (22.8, 1.75, -10.51), 0, img='dessin2', l=.45); P('horloge', (20.9, 2.6, -10.51), 0, e=1.3); P('haut_parleur', (28.2, 2.8, -10.51), 0); P('affiche', (21.6, 1.7, 3.91), 180, img='courir', l=.5); [P('fanions', (24.6, 3.2, z_), 0, l=11., cols='#e6dfd0,#b56f45,#d9b45a') for z_ in (-7.3, -2.1)]; P('enseigne', (18.75, 2.72, 1.4), 90); P('enseigne', (18.75, 2.72, -8.8), 90); [P('pilier', (24.5, 0, z_), 0, h=H, t=.36, mat='platre', col='#d6c7ae') for z_ in (-7.3, -2.1)]
# ── cuisine ──
dans('cuisine'); P('plan_inox', (24.4, 0, 7.4), 0, l=2.6); P('plan_inox', (27.2, 0, 7.4), 0, l=2.2); P('plan_inox', (22.6, 0, 10.1), 180, l=1.8, evier=1); [P('cuisiniere', (x, 0, 10.15), 180) for x in (24.6, 25.3, 26.)]; P('hotte', (25.3, 2.15, 10.), 180, l=2.6); [P('frigo', (x, 0, 10.1), 180) for x in (28.2, 29.)]; P('ustensiles', (22.6, 1.9, 10.5), 180); P('tuyaux', (28.4, 2.9, 10.5), 180, l=4.); P('rayonnage', (21.7, 0, 4.4), 0, l=1.3, h=1.9, graine=7); P('poubelle', (19.2, 0, 10.1)); P('extincteur', (18.7, .7, 5.2), 90); P('porte_metal', (30.56, 0, 9.15), 90, l=1.1, col='#7a8296'); P('caisse', (30., 0, 4.7), 6, t=.6); P('caisse', (29.95, .6, 4.7), -10, t=.5)
# ── couloir d'Alice ──
dans('couloir_alice'); [P('affiche', p, r, img=i, l=l, h=h_) for p, r, i, l, h_ in (((-18.51, 1.65, -13.2), 90, 'interdit', .95, .65), ((-15.29, 1.65, -15.4), -90, 'courir', .55, 0), ((-18.51, 1.6, -18.6), 90, 'disparu', .5, 0), ((-18.51, 1.65, -19.3), 90, 'disparu', .46, 0), ((-15.29, 1.6, -19.6), -90, 'silence', .5, 0), ((-15.7, 1.7, -27.51), 0, 'danger', .42, .3))]
[P('decalque', p, r, l=l, h=h_, img=i) for p, r, l, h_, i in (((-18.515, 1.5, -21.8), 90, 1.6, 0, 'griffes'), ((-15.285, 1.4, -25.6), -90, 1.5, 0, 'griffes'), ((-18.515, 2., -25.4), 90, 1.1, 1.6, 'coulure'), ((-15.285, 2.3, -13.), -90, 1.6, 0, 'fissure'), ((-18.515, 2.3, -16.4), 90, 1.7, 0, 'fissure'), ((-17.4, .006, -24.4), (-90, 0, 40), 2., 0, 'encre0'), ((-16.3, .006, -18.6), (-90, 0, 80), 1.3, 0, 'encre2'), ((-16.9, .007, -26.6), (-90, 0, 0), 1.4, 0, 'griffes'), ((-18.3, 3., -27.4), 45, .9, 0, 'toile_araignee'), ((-15.5, 3., -10.9), -135, .8, 0, 'toile_araignee'))]
P('caisse', (-18.1, 0, -14.6), 8, t=.7); P('carton', (-18.15, 0, -15.4), -14); P('chaise_ecole', (-15.75, 0, -17.), 200); P('bureau_eleve', (-15.7, 0, -17.8), -86); P('camera_mur', (-15.35, 3.05, -24.6), -115); P('camera_mur', (-18.45, 3.05, -11.), 150); P('planches', (-18.51, 1.5, -23.4), 90, l=1.5, h=1.3, graine=3); P('haut_parleur', (-18.51, 2.8, -20.2), 90); P('extincteur', (-15.3, .7, -12.2), -90)
# ── chambre d'Alice ──
dans('alice'); [P('planches', p, r, l=2.2, h=1.8, graine=k) for p, r, k in (((-22.3, 1.8, -34.4), 90, 1), ((-22.3, 1.8, -30.4), 90, 2), ((-14.4, 1.8, -36.9), 0, 4))]; P('matelas', (-21.3, 0, -35.9), 0, col='#5a4a5c'); P('couverture', (-21.1, .2, -35.8), 15); P('couverture', (-20., 0, -35.2), 70, col='#6a3040'); P('peluche', (-21.9, .22, -36.1), 40, col='#8a7a92', graine=1)
P('tableau_noir', (-18.4, 1.65, -36.89), 0, l=4.2, h=1.35, img='tableau_alice'); P('table_ronde', (-15.6, 0, -31.6), ray=.5, h=.46, col='#6a4a4c'); [P('peluche', (-15.6 + math.cos(a) * .95, 0, -31.6 + math.sin(a) * .95), 270 - math.degrees(a), col=c, graine=i) for i, (a, c) in enumerate(((.4, '#a58a92'), (1.7, '#7a8296'), (2.9, '#b9a27a'), (4.3, '#8a5a66')))]; P('assiettes', (-15.45, .48, -31.5), n=2); P('bougie', (-15.75, .48, -31.75)); P('assiettes', (-12.1, 0, -28.6)); P('assiettes', (-12.45, 0, -28.4), 70); P('assiettes', (-12.12, .13, -28.62), 30); P('chaise_ecole', (-16.9, 0, -34.2), 0, col='#7a5a60')
# meubles d'école cassés, entassés dans l'angle
[P('bureau_eleve', p, r) for p, r in (((-12.2, .02, -35.9), 20), ((-12.5, 1.56, -35.8), (180, 30, 0)), ((-13.3, .36, -36.3), (0, 10, 88)), ((-12., .3, -34.6), (90, 70, 0)))]; [P('chaise_ecole', p, r) for p, r in (((-12.3, 1.6, -36.), (15, 60, 20)), ((-13.2, .25, -35.2), (90, 20, 0)), ((-12.3, .35, -33.8), (0, 120, 95)))]
D_ = [((-22.31, z_), 90) for z_ in [*np.arange(-33.1, -31.4, .42), -28.9, -28.4]] + [((-11.49, z_), -90) for z_ in np.arange(-33.4, -28.2, .5)] + [((x, -27.69), 180) for x in (-21.6, -21.1, -20.5, -19.9, -14.9, -14.4, -13.8, -13.2, -12.7)] + [((x, -36.91), 0) for x in (-20.9, -15.95)]
for i, ((x, z_), r) in enumerate(D_):
    for j in range(2 if i % 3 else 1): P('affiche', (x, 1.15 + j * .62 + g.uniform(-.12, .16), z_), (0, r, g.uniform(-12, 12)), img=('dessin1', 'dessin2', 'dessin0', 'dessin1', 'dessin3', 'dessin1')[int(g.integers(6))], l=float(g.choice([.28, .34, .4, .44])))
[P('decalque', p, r, l=l, h=h_, img=i) for p, r, l, h_, i in (((-11.485, 1.5, -34.9), -90, 1.7, 0, 'griffes'), ((-22.315, 1.4, -32.3), 90, 1.5, 0, 'griffes'), ((-17.6, .006, -32.2), (-90, 0, 0), 3., 0, 'encre0'), ((-20.4, .006, -30.2), (-90, 0, 50), 1.5, 0, 'encre2'), ((-19.3, 1.6, -27.685), 180, .5, .62, 'main'), ((-15.4, 1.9, -27.685), 180, .45, .56, 'main'), ((-22.1, 3.05, -27.9), 135, 1., 0, 'toile_araignee'), ((-11.7, 3.05, -36.8), -45, 1., 0, 'toile_araignee'), ((-12.4, 2.2, -27.685), 180, 1.2, 1.7, 'coulure'))]
P('chaine', (-22.3, 1.9, -32.7), 90, pts='0,0,0;.05,-1.1,.05;.2,-1.85,.2;.6,-1.88,.9;.2,-1.88,1.5'); P('chaine', (-22.3, 1.9, -31.9), 90, pts='0,0,0;.0,-1.2,.05;-.1,-1.86,.3;.2,-1.88,.8'); P('chaine', (-11.5, 2., -31.2), -90, pts='0,0,0;.0,-1.3,.05;.1,-1.95,.3;-.4,-1.97,.7')
# ── patio ──
dans('patio'); m.sol(-15, -7, 1, 7, -.02, 'herbe', '#5d6d5a'); m.sol(-8.1, -6.9, -5.9, 6.9, .0, 'dalle', '#8a8494'); P('arbre', (-11.2, 0, -.2), 0, 1.00, h=6.4, col='#5a6f55', graine=1); P('arbre', (-2.2, 0, 2.6), 40, 0.72, h=6.4, col='#5a6f55', graine=1); [P('banc_public', p, r) for p, r in (((-9.3, 0, 2.6), 90), ((-9.3, 0, -3.), 90), ((-4.7, 0, -1.6), -90))]; [P('buisson', (x, -.03, z_), k * 40, .8, t=1., graine=k % 3) for k, (x, z_) in enumerate(((-14.2, -6.2), (-14.3, 6.1), (-12.6, 6.3), (.1, -6.2), (.2, 6.2), (-3.4, 6.3), (-3.2, -6.3)))]; [P('fleurs', (x, -.03, z_), k * 50, graine=k % 2) for k, (x, z_) in enumerate(((-13.2, -5.9), (-10.6, -5.6), (-1., -5.8), (-1.6, 5.9), (-11., 6.1), (-4.3, 5.4)))]; [P('herbe', (float(g.uniform(-14.4, .4)), -.03, float(g.uniform(-6.4, 6.4))), float(g.uniform(0, 360)), graine=int(g.integers(4))) for _ in range(46)]; P('decalque', (-7, .008, 3.4), (-90, 0, 0), l=.95, h=3.4, img='marelle'); P('lampadaire', (-5.5, 0, 5.2), -90, h=3.6)
[P('fausse_fenetre', (x, 5.4, 6.9), 180, l=1.5, h=1.7, lum=l_) for x, l_ in ((-13, 0), (-10.2, 1), (-7, 0), (-3.8, 0), (-1, 0))]
# ── cour ──
dans('cour'); m.sol(-22, 17.6, 26, 38, SOL, 'terre', '#6d6572'); m.sol(-2.6, 24.2, 2.6, 38, SOL + .012, 'dalle', '#8f8898'); m.sol(-12, 26.6, -2.6, 34.4, SOL + .01, 'asphalte', '#716c7e'); m.sol(2.6, 26.6, 14, 34.4, SOL + .01, 'asphalte', '#716c7e')
m.sol(-3.4, 21.6, 3.4, 23.4, 0, 'pierre', '#a39aa8'); m.fixe.boite((0, SOL / 2 - .005, 22.5), (6.8, .44, 1.8), 'pierre', '#8d8594', .01); [m.fixe.boite((0, SOL + .15 * (2 - i) / 2, 23.6 + .4 * i), (6.8, .15 * (2 - i), .4), 'pierre', '#a39aa8', .012, solide=True) for i in range(2)]; [m.fixe.boite((sg * 3.55, .12, 22.9), (.3, 1.15, 2.7), 'pierre', '#8d8594', .02, solide=True) for sg in (-1, 1)]
[P('pilier', (sg * 2.7, 0, 23.), 0, h=3.5, t=.4, mat='pierre', col='#b3aab6') for sg in (-1, 1)]; m.fixe.boite((0, 3.66, 22.5), (6.4, .32, 2.), 'pierre', '#a39aa8', .02, decoupe=1.6); m.fixe.boite((0, 3.86, 22.5), (6.6, .1, 2.2), 'pierre', '#8d8594', .02); P('lettres', (0, 4.0, 23.35), 0)
[m.fixe.boite((x, HH + .1, z_), t, 'pierre', '#a39aa8', .02, decoupe=2.) for x, z_, t in ((0, 21.62, (14.5, .24, .4)), (-14.5, 17.62, (15., .24, .4)), (16.5, 17.62, (19., .24, .4)))]; [m.fixe.boite((x, 3.42, 17.7), (l, .14, .12), 'pierre', '#a39aa8', .01, decoupe=2.) for x, l in ((-14.5, 15.), (16.5, 19.))]
[P('fausse_fenetre', (x, 5.3, 17.7), 0, l=1.5, h=1.8, lum=l_) for x, l_ in ((-20.2, 0), (-16.8, 0), (-13.4, 1), (-10., 0), (10.2, 0), (13.6, 0), (17., 1), (20.4, 0), (23.8, 0))]; [P('fausse_fenetre', (x, 1.85, 17.7), 0, l=1.5, h=1.6) for x in (-20.2, 24.)]
m.mur((-22, 17.6), (-22, 38), 2.6, y=SOL, A=('brique', '#94798a'), B=('brique', '#6d5f70'), plinthe=None); m.mur((26, 17.6), (26, 38), 2.6, y=SOL, A=('brique', '#6d5f70'), B=('brique', '#94798a'), plinthe=None); [m.mur((a, 38), (b, 38), 1., y=SOL, ep=.34, A=('brique', '#94798a'), B=('brique', '#94798a'), plinthe=None) for a, b in ((-22, -2.9), (2.9, 26))]
[P('grille', (float(x), SOL + 1., 38)) for x in [*np.arange(-20.8, -3.6, 2.35), *np.arange(4.1, 25.6, 2.35)]]; [P('pilier_grille', (sg * 2.55, SOL, 38)) for sg in (-1, 1)]
[P('arbre', (x, SOL, z_), k * 70, h_ / 6.4, h=6.4, col='#5a6f55', graine=k % 2) for k, (x, z_, h_, c) in enumerate(((-16.5, 23.5, 7., '#566a52'), (-19.2, 33., 6.4, '#62734f'), (18.4, 24.2, 7.4, '#566a52'), (22.4, 33.6, 6.6, '#62734f'), (-6.6, 36.2, 5.6, '#5a6f55'), (9.4, 36.4, 5.8, '#5a6f55')))]; [P('buisson', (x, SOL, z_), k * 60, 1. + k % 3 * .12, t=1., graine=k % 3) for k, (x, z_) in enumerate(((-20.6, 18.6), (-18., 18.5), (-14., 18.5), (-8.4, 18.6), (8.6, 18.6), (12.8, 18.5), (15., 18.6), (22.6, 18.6), (25., 18.8), (-21., 27.), (25.1, 28.4)))]; [P('banc_public', (x, SOL, z_), r) for x, z_, r in ((-13.4, 27.4, 90), (-13.4, 31.4, 90), (15.2, 29.6, -90))]; [P('herbe', (float(g.choice([g.uniform(-21, -13), g.uniform(15, 25)])), SOL, float(g.uniform(19, 37))), float(g.uniform(0, 360)), graine=int(g.integers(4))) for _ in range(60)]
P('decalque', (-7.2, SOL + .02, 30.4), (-90, 0, 0), l=1.2, h=4.3, img='marelle'); P('range_velos', (10.6, SOL, 24.2), 0); P('panier_basket', (13.6, SOL, 30.5), -90); [P('lampadaire', (x, SOL, z_), r) for x, z_, r in ((-3.6, 30.6, 90), (3.6, 35.4, -90), (3.8, 24.9, -90))]
# rue
dans('rue'); m.sol(-22, 38, 26, 40.4, SOL, 'dalle', '#7d7888'); m.sol(-22, 40.4, 26, 47, SOL - .02, 'asphalte', '#5a5668'); [P('maison', (x, SOL, 46.8), 180, (l / 7, h_ / 6.4, 1), h=6.4, graine=k % 3) for k, (x, l, h_, c) in enumerate(((-18.4, 7., 6.4, '#2c2a3e'), (-10.6, 7.6, 7.6, '#33304a'), (-3., 6.6, 5.6, '#2c2a3e'), (4., 6.8, 7., '#302c44'), (11.4, 7.4, 6., '#2c2a3e'), (19.4, 8., 7.8, '#33304a')))]; [m.bloc(c, t) for c, t in (((2, 2, 46.6), (48, 6, .3)), ((-22, 2, 42.5), (.3, 6, 9)), ((26, 2, 42.5), (.3, 6, 9)))]; P('lampadaire', (-7.4, SOL, 39.), 0); P('lampadaire', (13., SOL, 39.), 0)

# ── lumières : normal ──
XN = (-15.6, -11, -6.4, -1.8, 2.8, 7.4, 12, 16.6); neons(m, P, [(x, -8.8) for x in XN], H, 0, 1.2, mort=(1, 6)); neons(m, P, [(x, 8.8) for x in XN], H, 0, 1.2, mort=(2, 7)); neons(m, P, [(-16.8, z_) for z_ in (-4.4, 0, 4.4)], H, 90, 1.2, mort=(1,)); neons(m, P, [(16.8, z_) for z_ in (-4.4, 0, 4.4)], H, 90, 1.2, mort=(2,))
for n, c in (('classe', '#ffedd0'), ('maths', '#eef2ff')): z = dans(n); zc = (z['a'][2] + z['b'][2]) / 2; neons(m, P, [(x, zc + d) for x in (-25.2, -21.2) for d in (-2.6, 1.8)], H, 0, 1.1, c)
for pts, r, f, c, mo in (([(-12.4, -12.2), (-7.8, -12.2), (-12.4, -18.4), (-7.6, -18.4)], 0, 1., '#ffe6d0', ()), ([(-10., -22.9)], 0, 1., '#ffdcb8', ()), ([(-10.3, 12.6), (-10.3, 15.8)], 0, .8, '#dfe8ff', (1,)), ([(-15.6, 12.6), (-15.6, 15.6)], 90, 1.1, '#eaf4ff', ()), ([(16.4, 13.4), (19.6, 13.4), (16.4, 16.2)], 0, 1.1, '#f0fbff', ()), ([(18.4, -13.2), (21.8, -13.2)], 0, 1., '#ffeccc', (1,)), ([(21., 7.2), (24.6, 7.2), (28.2, 7.2)], 0, 1.2, '#f0f6ff', ()), ([(-16.9, -14.4), (-16.9, -19.4), (-16.9, -24.4)], 90, .7, '#d5dcff', (1, 2))): neons(m, P, pts, H, r, f, c, mort=mo)
def pendue(x, h_, z_, l, f, col, c='#ffdcae', halo=.35): P('suspension', (x, h_, z_), h=l, col=col); m.lampe((x, h_ - l - .24, z_), c, f, 'normal', r=.12, halo=halo)
[pendue(x, H, z_, .75, .62, '#b56f45') for x in (22.4, 26.6) for z_ in (-8.6, -4.3, 0.)]; [pendue(x, H, 13., .5, .8, '#7a3040') for x in (8.9, 11.7)]; m.lampe((11.2, 1.18, 14.75), '#ffcf94', .8, 'normal', r=.08); [pendue(x, HH, z_, 2.6, 1.6, '#8a6a4a', '#ffe6c0', .5) for x in (-2.8, 2.8) for z_ in (15.6, 19.)]; [pendue(x, HB, z_, 1.1, .95, '#3f5a4c', '#ffe2b0') for x, z_ in ((3.4, -4.4), (3.4, 0), (3.4, 4.4), (12.3, -5.5), (12.3, 0), (12.3, 5.5), (8., -4.6), (8., 4.6))]; [m.lampe((3.4, 1.05, z_), '#ffe9b0', .5, 'normal', r=.08) for z_ in (-4.4, 0, 4.4)]
[(P('plafonnier', (x, H, 12.)), m.lampe((x, H - .14, 12.), '#ffe6c0', .9, 'normal', r=.12)) for x in (-1.6, 1.6)]; [(P('applique', (x, 5.6, 10.7), 0), m.lampe((x, 5.7, 11.), '#ffdca8', .4, 'normal', r=.1)) for x in (-6., 6.)]
[(P('projecteur', (x, HG, z_)), m.lampe((x, HG - .5, z_), '#f2f0ff', 4., 'normal', 'plaque', taille=(.9, .4), halo=.6)) for x in (.9, 5.2, 9.8, 14.) for z_ in (-22.6, -15.4)]; [m.lampe((-3.4, 5.6, z_), '#ffd9a0', 1.6, 'normal', 'spot', r=.1, dir=(-.1, -1, 0), cone=80) for z_ in (-19.4, -15.2)]
m.lampe((-15.7, .85, -31.7), '#ff9a5a', .5, 'normal', r=.07, halo=.2); m.lampe((-9.4, 1.4, -25.2), '#ffd9a0', .6, 'normal', r=.2); m.lampe((-12.9, 1.75, 14.6), '#9ac0ff', .7, 'normal', r=.3)
# ── nuit : lune, blocs de secours, réverbères, écrans ──
m.lampe((0, 0, 0), '#a4b8ff', 1.8, 'nuit', 'soleil', r=.012, dir=(-.35, -.62, -.78)); m.lampe((0, 0, 0), '#8ea6f0', 1.25, 'nuit', 'soleil', r=.02, dir=(.7, -.5, .3))
for x, y, z_ in ((0, 3.05, 21.3), (-3.6, 2.7, 8.8), (3.6, 2.7, 8.8), (-14.6, 2.7, -8.8), (14.6, 2.7, -8.8), (8, 2.6, 6.7), (8, 2.6, -6.7), (18.95, 2.6, 1.4), (18.95, 2.6, -8.8), (.4, 2.6, -27.2), (16.8, 2.7, 1.2)): m.lampe((x, y, z_), '#3dff9a', .075, 'nuit', r=.08)
for x, z_, r in ((-3.6, 30.6, 90), (3.6, 35.4, -90), (3.8, 24.9, -90)): m.lampe((x + (.92 if r > 0 else -.92), SOL + 4.05, z_), '#ffdca8', 2.6, 'nuit', r=.12, halo=.6)
for x in (-7.4, 13.): m.lampe((x, SOL + 4.05, 39.92), '#ffdca8', 2.2, 'nuit', r=.12, halo=.6)
[m.lampe((x, 1.9, z_), '#7288dc', .3, 'nuit', r=.5) for x, z_ in ((-26.7, 2.2), (-26.7, 8.4), (-26.7, -8.4), (-26.7, -2.2), (29.8, -6.4), (29.8, .4), (10.3, 16.9), (18.4, 16.9))]; m.lampe((-6.42, 3.3, 5.2), '#ffdca8', 1.1, 'nuit', r=.12, halo=.45); m.lampe((-12.6, 1.8, 14.6), '#8fb4ff', .55, 'nuit', r=.3); m.lampe((12.8, 1., 14.6), '#8fb4ff', .22, 'nuit', r=.2); m.lampe((19.8, 1.3, -4.4), '#9ad0ff', .3, 'nuit', r=.3); m.lampe((-15.7, .85, -31.7), '#ff8a4a', .6, 'nuit', r=.07, halo=.2)
# ── panne : quelques lampes chaudes, loin les unes des autres ──
def veille(x, z_, r, f=.95, y=2.25): P('veilleuse', (x, y, z_), r); a = R_(r); m.lampe((x + math.sin(a) * .22, y, z_ + math.cos(a) * .22), '#ffb45e', f, 'panne', r=.07, halo=.3)
for a in ((-13., -10.51, 0), (1.3, -7.09, 180), (15.6, -10.51, 0), (-11.6, 10.51, 180), (4.1, 10.51, 180), (-18.51, 1., 90), (15.09, 1., 90), (-6.9, 15.6, 90), (-4.91, -11.6, 90), (15.91, -22., -90), (18.69, -6.4, 90), (24.4, 4.09, 0), (-15.09, -21.2, 90), (16.95, 10.69, 0), (-16.4, 10.69, 0), (18., -16.91, 0), (-16., -27.51, 0, .55, 2.75)): veille(*a)
for p, f in (((3.9, 1.3, 16.4), 1.3), ((3.4, 1.05, -4.4), 1.2), ((3.4, 1.05, 4.4), 1.2), ((6.3, 1.3, 5.), 1.), ((11.2, 1.15, 14.75), 1.5), ((14.2, 1.13, 17.2), 1.1), ((-9.1, 1.6, -19.2), 1.3), ((-3.3, 2.48, -17.3), 2.6), ((-9.4, 1.4, -25.2), 1.1), ((-15.7, .85, -31.7), 1.5), ((-25.8, 1.2, 9.3), .9)): m.lampe(p, '#ffbf74', f, 'panne', r=.08, halo=.28)
# ── alarme ──
for x, z_, h_, f in ((-13.4, -8.8, H, .62), (-4., -8.8, H, .62), (5.1, -8.8, H, .62), (14.4, -8.8, H, .62), (-13.4, 8.8, H, .62), (-4.1, 8.8, H, .62), (5.1, 8.8, H, .62), (14.4, 8.8, H, .62), (-16.8, 2.2, H, .62), (16.8, -2.2, H, .62), (-16.9, -12.4, H, .5), (-16.9, -22., H, .7), (8., -3.4, HB, .8), (-23.2, 4.6, H, .6), (-23.2, -4.8, H, .6), (-10.2, -14.2, H, .6), (24.5, -5., H, .85), (-10.3, 14.2, H, .5), (17.8, 14.8, H, .6), (24.6, 8.8, H, .6), (10.3, 12., H, .55)): P('gyrophare', (x, h_, z_)); m.lampe((x, h_ - .22, z_), '#ff2a20', f, 'alarme', r=.08, halo=.45)
for p, f in (((0, HH, 17.2), 2.2), ((3., HG, -18.8), 2.4), ((11.6, HG, -18.8), 2.4)): P('gyrophare', p, e=1.5); m.lampe((p[0], p[1] - .3, p[2]), '#ff2a20', f, 'alarme', r=.1, halo=.6)

# ── objets mobiles ──
[P.cle('porte', _nom=f'porte{k}', num=str(k), l=L1, vitre=1, col=c) for k, c in ((101, '#8a6f5e'), (102, '#66789a'), (103, '#8a5a66'), (104, '#5f6684'), (105, '#7a5648'), (106, '#77707f'))]; P.cle('porte', _nom='porte_infirmerie', l=L1, vitre=1, col='#8fb0b4'); P.cle('porte', _nom='porte_simple', l=L1, col='#7a6a86'); P.cle('porte', _nom='porte_wc', l=L1, col='#7f8aa6'); P.cle('porte_metal', _nom='porte_service', l=L1, col='#6a6f86')
P.cle('porte_double', _nom='porte_battante', l=.95); P.cle('porte_double', _nom='porte_haute', l=.95, h=2.4); P.cle('porte_double', _nom='porte_coupe_feu', l=1.2, h=2.58, col='#8a4a50'); P.cle('porte_double', _nom='porte_verte', l=.95, col='#5f7a6c'); P.cle('porte_double', _nom='porte_sombre', l=1.1, h=2.4, col='#55536a')
@meuble(None)
def boulette(): F = Forme(); F.boule((0, .07, 0), .07, 9, 'papier', '#f1ecf4', bruit=.3, graine=2); return F
@meuble(None)
def viande(): F = Forme(); F.tour((0, 0, 0), [(0, 0), (.16, 0), (.24, .025), (.23, .035), (.15, .012), (0, .012)], 18, 'faience', '#d8d1da'); F.boule((0, .06, 0), (.15, .06, .1), 12, 'uni', '#8a3f42', bruit=.2, graine=1); F.boule((-.02, .085, .0), (.1, .045, .06), 10, 'uni', '#b8696a', bruit=.2, graine=3); F.cyl((.1, .07, 0), (.25, .1, .02), .018, n=8, mat='uni', col='#efe6da'); F.boule((.26, .105, .02), .028, 8, 'uni', '#efe6da'); return F
@meuble(None)
def cadenas(): F = Forme(); F.boite((0, .05, 0), (.1, .1, .04), 'metal', '#c9b070', .01); F.tube([(-.03, .1, 0), (-.03, .15, 0), (0, .175, 0), (.03, .15, 0), (.03, .1, 0)], .009, 6, 'metal', '#d5d6e0'); F.boite((0, .045, .022), (.018, .035, .004), 'uni', SOMBRE, 0); return F
@meuble(None)
def sonnerie():
    """Cloche des cours et son boîtier, contre le mur (regarde +Z)."""
    F = Forme(); F.boite((0, 0, .04), (.3, .42, .08), 'metal_peint', '#cfc8d6', .02); F.cyl((0, .34, .02), (0, .34, .09), .05, n=10, mat='metal', col=METAL); F.boule((0, .34, .1), (.17, .17, .07), 16, 'metal_peint', '#c2303e'); F.cyl((0, .34, .16), (0, .34, .185), .022, n=8, mat='metal', col='#e0d9c8'); F.boite((.13, .17, .09), (.03, .16, .03), 'metal', '#8a859c', 0, (0, 0, 28)); F.boite((0, .06, .083), (.2, .1, .012), 'plastique', '#2a2536', .004); F.boite((0, .06, .09), (.15, .05, .004), 'uni', '#ff6a4a', 0, lueur=.8); [F.boite((x, -.1, .088), (.05, .1, .02), 'plastique', c, .006) for x, c in ((-.08, '#c2303e'), (.0, '#e2bd3f'), (.08, '#5a7ac2'))]; F.tube([(0, -.21, .03), (0, -.5, .02), (.06, -.7, .02)], .014, 6, 'plastique', SOMBRE); return F
@meuble(None)
def sonnerie_coupee(): F = Forme(); F.boite((0, 0, .04), (.3, .42, .08), 'metal_peint', '#cfc8d6', .02); F.boule((0, .34, .1), (.17, .17, .07), 16, 'metal_peint', '#6a5a66'); F.boite((0, .06, .083), (.2, .1, .012), 'plastique', '#2a2536', .004); F.boite((0, .06, .09), (.15, .05, .004), 'uni', '#7bf0a8', 0, lueur=.5); F.tube([(0, -.21, .03), (.05, -.3, .08), (.12, -.26, .12)], .014, 6, 'plastique', SOMBRE); [F.tube([(0, -.5, .02), (.02 * k, -.42, .05), (.05 * k, -.4, .09)], .006, 5, 'uni', c) for k, c in ((-1, '#c2303e'), (1, '#5a7ac2'))]; return F
@meuble(None)
def fiche(): F = Forme(); [(F.boite((x, .006 + i * .006, z), (.22, .004, .3), 'papier', '#f1ecf4', 0, a), F.panneau_image((x, .0085 + i * .006, z), .2, .28, 'dessin5', (-90, 0, a))) for i, (x, z, a) in enumerate(((-.05, .02, 14), (.06, -.03, -22), (0, .01, 3)))]; return F
@meuble(None)
def pile_boites():
    """Boîtes de conserve en équilibre : de quoi faire du vacarme."""
    F = Forme(); F.boite((0, .29, 0), (.62, .58, .42), 'bois', BOIS2, .012, bois=0); [F.cyl((x, y, 0), (x, y + .13, 0), .055, n=12, mat='metal', col=c) for x, y, c in ((-.18, .58, '#c2505a'), (-.06, .58, '#5a7ac2'), (.06, .58, '#d9b45a'), (.18, .58, '#7a9a5a'), (-.12, .715, '#d9b45a'), (0, .715, '#c2505a'), (.12, .715, '#5a7ac2'), (-.06, .85, '#7a9a5a'), (.06, .85, '#c2505a'), (0, .985, '#d9b45a'))]; return F
@meuble(None)
def boites_tombees(): F = Forme(); F.boite((0, .29, 0), (.62, .58, .42), 'bois', BOIS2, .012, bois=0); q = np.random.default_rng(3); [F.cyl((x, .056, z), (x + math.cos(a) * .13, .056, z + math.sin(a) * .13), .055, n=12, mat='metal', col=c) for x, z, a, c in zip(q.uniform(-.7, .7, 9), q.uniform(.35, 1.1, 9), q.uniform(0, 6.28, 9), ('#c2505a', '#5a7ac2', '#d9b45a') * 3)]; return F
[P.cle(n, _nom=n) for n in ('sonnerie', 'sonnerie_coupee', 'fiche', 'pile_boites', 'boites_tombees', 'grande_porte', 'porte_alice', 'grille_battant', 'casier_cachette', 'casier_creux', 'casier_battant', 'boulette', 'viande', 'cadenas')]; P.cle('peluche', _nom='doudou'); P.cle('telephone', _nom='combine'); P.cle('chaise_ecole', _nom='chaise_mobile'); P.cle('bureau_eleve', _nom='bureau_mobile'); P.cle('armoire', _nom='armoire_cachette', l=1.2, col='#77605f'); P.cle('banc', _nom='banc_mobile'); P.cle('rayon_livres', _nom='etagere_mobile', l=1.7, h=2.2, n=5, graine=2); P.cle('table_cantine', _nom='table_mobile')

# ── repères ──
R = m.repere
for n, p, r in (('depart', (0, 0, 19.6), 180), ('menu', (-1.5, 0, 19.8), 170), ('hall', (0, 0, 17.2), 180), ('galerie', (0, 3.6, 12.), 0), ('biblio', (8, 0, -3.6), 0), ('infirmerie', (17.6, 0, 14.), 90), ('direction', (10.3, 0, 12.4), 0), ('info', (-10.2, 0, 13.), 0), ('toilettes', (-15.6, 0, 13.6), 0), ('classe', (-19.5, 0, 7.6), -90), ('maths', (-19.5, 0, -7.8), -90), ('musique', (-12.4, 0, -12.4), 180), ('coulisses', (-10.4, 0, -22.8), 90), ('gym', (7., 0, -18.8), -90), ('scene', (-3.3, .9, -15.8), 90), ('reserve', (18., 0, -12.6), 180), ('cantine', (20.4, 0, -7.2), 90), ('cuisine', (23., 0, 8.8), 90), ('couloir_alice', (-16.9, 0, -13.), 180), ('devant_alice', (-16.9, 0, -25.6), 180), ('alice', (-17., 0, -30.), 0), ('patio', (-7, 0, 0), 0), ('cour', (0, SOL, 29.), 180), ('perron', (0, 0, 22.4), 180), ('rue', (0, SOL, 42.), 180), ('boucle_n', (0, 0, -8.8), 90), ('boucle_s', (0, 0, 8.8), -90), ('boucle_o', (-16.8, 0, 0), 180), ('boucle_e', (16.8, 0, 0), 0), ('coin_no', (-16.8, 0, -8.8), 135), ('coin_ne', (16.8, 0, -8.8), -135), ('coin_se', (16.8, 0, 8.8), -45), ('coin_so', (-16.8, 0, 8.8), 45), ('place_alice', (PLACE_ALICE[0], 0, PLACE_ALICE[1] - .58), 0)): R(n, p, r)
for n, (axe, c, p, l) in PORTES.items():  # au gond ; _b : second battant
    if axe == 'x': R(f'p_{n}', (p - l / 2, 0, c), 0, hors=1, l=l, axe=axe); l > 1.6 and R(f'p_{n}_b', (p + l / 2, 0, c), 180, hors=1, l=l, axe=axe)
    else: R(f'p_{n}', (c, 0, p - l / 2), -90, hors=1, l=l, axe=axe); l > 1.6 and R(f'p_{n}_b', (c, 0, p + l / 2), 90, hors=1, l=l, axe=axe)
R('p_grille', (-2.2, SOL, 38), 0, hors=1, l=4.4, axe='x'); R('p_grille_b', (2.2, SOL, 38), 180, hors=1, l=4.4, axe='x')
for i, (x, z_, r) in enumerate(CACHES): R(f'cache{i + 1}', (x, 0, z_), r, hors=1)
def abime():
    """Variante « ruine » : ajouter ici gravats, planches, néons pendants, encre… (plan et repères inchangés)."""
if RUINE: abime()
if __name__ == '__main__': m.cuire(apercu='apercu' in sys.argv)
