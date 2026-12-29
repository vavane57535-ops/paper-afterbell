"""Socle de la vallée : le monde, ses zones, ses couches de lumière et les aides de pose communes à vallee_lieux.py et vallee.py."""
from vallee_mobilier import *; from vallee_mobilier import _g
from vallee_plan import *
m = Monde('vallee', 5.6, couches=('nuit', 'lampes', 'rouge'), ciel={'nuit': (('#26365a', .07), ('#31415f', .055), ('#04060a', .0)), 'rouge': (('#5a0a12', .16), ('#8a1618', .15), ('#160204', .01))}, volume=(2.7, 2.6), nav=.6); g = _g(1348); _P = Mobilier(m)
# peu de teintes par meuble lourd : chaque teinte est une géométrie de plus
PAL = dict(lit=('#4a4440', '#565a5e', '#5a4448'), canape=('#5a4a3e', '#4a4a5a'), fauteuil=('#4a3f38',), armoire=('#4a3a34', '#443630'), commode=('#54443c',), comptoir=('#544239',), voiture=('#4a5660', '#5f4a42', '#55584a', '#6a3a36', '#5f6468', '#4a4a56', '#6a5a44'), epave=('#5a4a40', '#4a4e52', '#5f4238'), tente=('#4a5040', '#5a443c'), benne=('#3a4a42', '#4a4238'), nu=('#453c40',))
def P(nom, *a, **o):
    if nom in PAL and 'col' in o: c = np.array(coul(o['col']), float); o['col'] = min(PAL[nom], key=lambda k: float(np.abs(np.array(coul(k), float) - c).sum()))
    if nom == 'decalque' and str(o.get('img', '')).startswith('tapis'): o['teinte'] = '#7a6a50'                      # tapis passés, sales
    if nom == 'flaque_eau' and len(a) < 4: o.setdefault('teinte', '#c8a050')                                          # eau boueuse, pas bleue
    return _P(nom, *a, **o)
m.vismax = 84.; m.extra = {}
# ── zones : damier de 8 × 8, puis une zone par intérieur ──
NZ = 8; TZ = 2 * DEMI / NZ; YB, YH = -3., 28.
for i in range(NZ):
    for j in range(NZ): m.zone(f'v{i}{j}', (-DEMI + i * TZ, YB, -DEMI + j * TZ), (-DEMI + (i + 1) * TZ, YH, -DEMI + (j + 1) * TZ), ext=True)
INTS = []
def interieur(nom, x0, y0, z0, x1, y1, z1): INTS.append((x0, y0, z0, x1, y1, z1)); return m.zone(nom, (x0, y0, z0), (x1, y1, z1))
def zone_de(p):
    """Même résultat que Monde._zone, sans parcourir les 64 cases du damier."""
    x, y, z = [float(q) for q in p]; k, v = int(np.clip((x + DEMI) // TZ, 0, NZ - 1)) * NZ + int(np.clip((z + DEMI) // TZ, 0, NZ - 1)), 1e18
    for i, (a, b, c, d, e, f) in enumerate(INTS):
        if a - .02 <= x <= d + .02 and b - .02 <= y <= e + .02 and c - .02 <= z <= f + .02:
            w = (d - a) * (e - b) * (f - c)
            if w < v: v, k = w, NZ * NZ + i
    return k
m._zone = zone_de
def fx(x, y, z): m.z = zone_de((x, y, z)); return m.fixe
def G_(nom, x, z, r=0., dy=0., e=1., teinte='#ffffff', solide=True, **o):
    """Pose un meuble sur le terrain."""
    return P(nom, (x, Y(x, z) + dy, z), r, e, teinte, solide, None, **o)
def penche(nom, x, z, r=0., dy=0., **o):
    """Pose en suivant la pente du sol."""
    e = 1.; a = math.degrees(math.atan2(Y(x + math.sin(R_(r)) * e, z + math.cos(R_(r)) * e) - Y(x - math.sin(R_(r)) * e, z - math.cos(R_(r)) * e), 2 * e)); b = math.degrees(math.atan2(Y(x + math.cos(R_(r)) * e, z - math.sin(R_(r)) * e) - Y(x - math.cos(R_(r)) * e, z + math.sin(R_(r)) * e), 2 * e)); return P(nom, (x, Y(x, z) + dy, z), (-a, r, b), **o)
LIBRE = []                                                                       # disques sans végétation : (x, z, rayon)
RECTS = []                                                                       # rectangles sans végétation
CPT = dict(cache=0, butin=0, mur=0, ronde=0); NOTE = {}
def rep(nom, x, z, r=0., y=None, libre=2.2, **k): y = Y(x, z) if y is None else y; m.repere(nom, (x, y, z), r, **k); libre and LIBRE.append((x, z, libre))
def cache(n, x, z, r, y=None): rep(f'cache{n}', x, z, r, y, 1.6)
def butin(n, x, y, z): m.repere(f'butin{n}', (x, y, z), 0, hors=True)
def butin_sol(n, x, z): butin(n, x, Y(x, z) + .03, z); LIBRE.append((x, z, .8))
def mur_r(n, x, z, r, y): m.repere(f'mur{n}', (x, y, z), r, hors=True)
PORTES = []
def coque(r, h, y, n=(), s=(), e=(), o=(), dehors=('platre', '#8d857c'), dedans=('platre', '#8a8272'), sol=('parquet', '#5c4a40'), plaf='#5f5850', bas=None, basin=None, plinthe='#33292a', ep=.2, haut_ext=0.):
    """Murs percés d'un bâtiment rectangulaire, sol à y + .12 et plafond ; trous en coordonnées absolues (début, fin, bas, haut)."""
    x0, z0, x1, z1 = r; k = dict(y=y, A=dehors, B=dedans, plinthe=plinthe, bas=(bas, basin), ep=ep)
    m.mur((x0, z0), (x1, z0), h, trous=[(a - x0, b - x0, c, d) for a, b, c, d in n], **k); m.mur((x1, z1), (x0, z1), h, trous=[(x1 - b, x1 - a, c, d) for a, b, c, d in s], **k); m.mur((x0, z1), (x0, z0), h, trous=[(z1 - b, z1 - a, c, d) for a, b, c, d in o], **k); m.mur((x1, z0), (x1, z1), h, trous=[(a - z0, b - z0, c, d) for a, b, c, d in e], **k)
    if sol: m.sol(x0, z0, x1, z1, y + .12, *sol)
    if plaf: m.plafond(x0, z0, x1, z1, y + h, 'bois', plaf)
    RECTS.append((x0, z0, x1, z1))
def cloison(a, b, h, y, trous=(), A=('platre', '#8a8272'), B=None, basin=None):
    """Cloison le long d'un axe ; trous en coordonnées absolues le long de cet axe."""
    q = a[0] if a[1] == b[1] else a[1]; m.mur(a, b, h, y=y, ep=.12, trous=[(t[0] - q, t[1] - q, t[2], t[3]) for t in trous], A=A, B=B or A, plinthe='#33292a', bas=(basin, basin))
def porte_en(nom, x, z, axe, y, l=1.1, cote=-1, h=2.1, double=False, cadre='#4a3a38', col=None):
    """Ouverture centrée en (x, z), dans un mur le long de l'axe ; crée l'encadrement et le repère du gond (battant vers +x local)."""
    yf = y + .12; P('cadre_porte', (x, yf, z), 0 if axe == 'x' else 90, l=l, h=h, col=cadre, ep=.22); d = l / 2 * cote
    def gond(n, s): m.repere(n, (x + s * l / 2, yf, z) if axe == 'x' else (x, yf, z + s * l / 2), (0 if s < 0 else 180) if axe == 'x' else (-90 if s < 0 else 90), hors=True, l=round(l / (1 + double), 2), h=h)
    gond('p_' + nom, cote); double and gond('p_' + nom + '_b', -cote); PORTES.append((nom, l / 2 if double else l, h, double)); LIBRE.append((x, z, 2.6))
def fenetre(x, y, z, r, l=1.3, h=1.2, rideau=None, casse=0, planche=0):
    """Fenêtre dans son trou ; r : côté intérieur ; planche : clouée dehors."""
    P('fenetre', (x, y, z), r + 180, l=l, h=h, col='#8a8078', vitre='#56626c') if not casse else P('fenetre', (x, y, z), r + 180, l=l, h=h, col='#6a5f58', vitre='#2a3036', nx=2, ny=2)
    a = R_(r)
    if rideau: [P('rideau', (x + math.cos(a) * s * (l / 2 + .1) + math.sin(a) * .16, y + h / 2 + .14, z - math.sin(a) * s * (l / 2 + .1) + math.cos(a) * .16), r, col=rideau, l=.5, h=h + .5) for s in (-1, 1)]
    if planche: P('planches', (x - math.sin(a) * .16, y, z - math.cos(a) * .16), r + 180, l=l + .3, h=h + .2, graine=int(planche))
def toit(r, y, faite=2.2, axe='x', col='#3f3a44', deb=.5, pignon=('platre', '#8d857c'), trou=0):
    """Toit à deux pans et pignons."""
    x0, z0, x1, z1 = r; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; L, W = (x1 - x0, z1 - z0) if axe == 'x' else (z1 - z0, x1 - x0); F = fx(cx, y + 6, cz); a = math.degrees(math.atan2(faite, W / 2)); lg = math.hypot(faite, W / 2) + deb
    with F.la((cx, y, cz), 0 if axe == 'x' else 90):
        for sg in (-1, 1):
            with F.la((0, faite + .05, 0), (sg * a, 0, 0)): F.boite((0, 0, sg * lg / 2), (L + 2 * deb, .12, lg), 'tuile', col, 0, decoupe=2.6); F.boite((0, .09, sg * (lg - .06)), (L + 2 * deb + .05, .1, .14), 'bois', nuance(col, .7), 0, bois=0)
            F.solide((0, faite / 2 + .1, sg * W / 4), (L + deb, .14, lg), (sg * a, 0, 0))
        for sg in (-1, 1): F.mail([(sg * (L / 2 - .02), 0, -W / 2), (sg * (L / 2 - .02), 0, W / 2), (sg * (L / 2 - .02), faite, 0)], [(0, 2, 1) if sg > 0 else (0, 1, 2)], *pignon, lisse=False)
        F.boite((0, faite + .1, 0), (L + 2 * deb, .14, .24), 'tuile', nuance(col, .75), 0, decoupe=0)
def cheminee_toit(x, y, z, h=1.6): F = fx(x, y + 2, z); F.boite((x, y + h / 2, z), (.7, h, .55), 'brique', '#5a4440', 0); F.boite((x, y + h, z), (.84, .1, .7), 'pierre', '#4a464a', 0)
def lampe(x, y, z, col, f, couche='lampes', **k): m.lampe((x, y, z), col, f, couche, **k)
CHAUD, VERT, FROID = '#ffb060', '#b8d890', '#b0c8d8'
