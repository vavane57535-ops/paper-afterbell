"""Shoda, l'ombre de Simon : même silhouette au trait près, vidée de sa lumière ; noir d'encre, liseré clair, pointes et bandes rose braise, deux yeux qui luisent."""
import trait, simon
from trait import *
ROSE, ROSE2, NUIT, BRUME, LIGNE, TETE = '#ff7ba6', '#b8416e', '#0c0911', '#2f2439', '#8f5a78', '#120d19'
# teintes de Simon qui deviennent des accents, par pièce
VIF = {'jambe': {simon.CLAIR: ROSE}, 'gilet': {simon.GRIS: ROSE}, 'etoile': {'#f4eff8': '#ffb5cd', '#4d4460': NUIT}, 'arceau': {simon.CLAIR: ROSE2}, 'coque': {simon.CLAIR: ROSE2, '#cfc7d6': ROSE}, 'pan': {'#4a4058': ROSE2}, 'tirette': {'#a9a3b2': ROSE}, 'poignet': {}, 'lacet': None}
def ombre(h):
    """Tout Simon ramené dans une rampe de nuit ; les traits d'encre deviennent un fil rose éteint."""
    if h.lower() == simon.ENCRE: return LIGNE
    r = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; l = float(r @ [.3, .59, .11]) ** 1.5; a, b = (np.array([int(x[i:i + 2], 16) for i in (1, 3, 5)]) for x in (NUIT, BRUME)); return '#%02x%02x%02x' % tuple(int(round(v)) for v in a + (b - a) * l)
def teinte(nom):
    d = next((v for k, v in VIF.items() if nom.startswith(k)), {}); return (lambda h: ROSE) if d is None else (lambda h: d.get(h, None) or ombre(h) if isinstance(h, str) else h)
def recolore(m):
    t = teinte(m.nom)
    if isinstance(m.peint, str): m.peint = t(m.peint); return
    f, bout = m.peint, m.feuille == 'cheveux'
    def g(c):
        vrai = trait.couleur; trait.couleur = lambda h, *a, **k: vrai(t(h), *a, **k)
        try: f(c)
        finally: trait.couleur = vrai
        if bout: c.degrade(.66, 1., ROSE, 0., .95)
    m.peint = g
def leger(k=.80):
    """Simon avec moins de subdivisions : mêmes formes, budget de figure secondaire."""
    garde = {n: getattr(simon, n) for n in ('tuyau', 'boule', 'lame', 'mains')}; r = lambda v, mini: max(mini, int(round(v * k)))
    def tuyau_(*a, n=20, anneaux=None, **q): return garde['tuyau'](*a, n=n if n < 9 else r(n, 8), anneaux=anneaux if anneaux is None or anneaux < 6 else r(anneaux, 5), **q)
    def boule_(*a, n=28, m=18, **q): return garde['boule'](*a, n=r(n, 8), m=r(m, 6), **q)
    def lame_(*a, n=9, c=8, **q): return garde['lame'](*a, n=r(n, 7), c=7, **q)
    simon.tuyau, simon.boule, simon.lame, simon.mains = tuyau_, boule_, lame_, lambda *a, **q: garde['mains'](*a, **{**q, 'tris': 1700})
    try: return simon.fabrique()
    finally: [setattr(simon, n, f) for n, f in garde.items()]
def fabrique():
    s, M, X = leger()
    for m in M:
        recolore(m)
        if m.nom.startswith('etoile'): m.lueur = .55
        if m.nom.startswith('coque'): m.lueur = .25
        if m.nom == 'tete': m.lueur, m.peint = .7, TETE
    V = dict(trait='#ff9dbd', peau=TETE, oeil=dict(x=.205, y=.535, l=.158, h=.130, blanc='#ffd9e6', iris='#ff5a90', pupille='#ffffff', rx=.30, ry=.78, repos=.40, queue=.10, inc=.10, iy=-.12, vers=.05, ombre=0, pli=0), base=dict(c=.95, w=1.2, rx=0), bouche=dict(y=.80, l=.098, t=.012, fond='#ff7ba6', dents='#0c0911', langue='#ff7ba6'))
    return s, M, {**X, 'nom': 'Shoda', 'visage': V, 'encre': LIGNE, 'contour': '#e9b9cf'}
