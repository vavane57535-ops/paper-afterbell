"""Lieu « livre » du film 2 (décor r2) : le vieux livre relié cuir posé sur un pupitre en bois, dans l'obscurité.
Cadre du récit (s01 « Être fondateur », s40 « La dernière page »). Tout est peint par le code (aucune image importée).

LE LIVRE EST POSÉ À PLAT : ses pages sont le SOL du décor (y = 0), vues en plongée ou en gros plan rasant.
  dos (reliure) en x = 0 ; page de droite x 14..226, page de gauche x -226..-14 (zones utiles, marges comprises) ;
  profondeur d -24 (bas de la page, côté caméra) .. 136 (haut de la page, au loin). Livre fermé : x 0..246 (dos à gauche).
  Les persos peuvent se tenir DEBOUT sur les pages (d 0..60 : nets) ou devant le livre fermé, sur le pupitre (d ≈ -58).
Lumières : sombre (bougie chaude à l'arrière droite, x = 310, d = 170 ; défaut) ; blanche (la page blanche éclaire tout).
  NB : decor2 traduit le nom « sombre » en « orage » (alias général des lumières) : la variante s'appelle
  r2.livre.orage.<état> et ce lieu la peint comme « sombre » (bougie). « blanche » est une lumière ajoutée par ce module.
États : ferme ; ouvert ; demi (page de droite seule, côté gauche nu : utilisé pendant ouvre() / ferme()).

AIDES (effets posés SUR les pages, sous les persos, en perspective, éclairés par le lieu ; fonctions pures de l'image) :
  encre(D, texte, page='d', …)          l'encre s'écrit toute seule (lettre après lettre, étincelle au bout de la plume)
  aquarelle(D, motif, page='d', …)      une illustration à l'aquarelle se peint d'elle-même (taches qui s'étalent)
  portrait(D, cle, image, x, d, …)      un perso (son sprite) peint à l'aquarelle, à plat sur la page
  efface(D, e, n)                        l'encre / l'illustration / le portrait s'efface en n images
  ouvre(D) / ferme(D)                    la couverture s'ouvre / se referme (le décor passe ferme -> demi -> ouvert et retour)
  tourne(D)                              une page se tourne (droite -> gauche ; sens='arriere' : gauche -> droite)
Détails et exemples : engine/DECOR2.md § 3 et § 7."""
import math, os
import numpy as np
import cv2
from . import decor2, gfx, paths
from . import decor2_mat as M
from . import fx as _fx
from .decor2 import Sc, mrgb, DCAM
from .decor2_mat import col, F32, Toile
from .decor2_lieux import lieu, _txt, _halo
from .gfx import W, H, rng, smoothstep

# ------------------------------------------------------------------ géométrie (unités monde ; y = 0 = dessus des pages)
GOUT = 12.0                      # demi-largeur du pli central (gouttière)
PX1 = 232.0                      # bord extérieur du papier
PB = 238.0                       # bord du bloc de pages (tranche)
CX1 = 246.0                      # bord de la couverture
PD0, PD1 = -30.0, 142.0          # papier, en profondeur
CD0, CD1 = -40.0, 152.0          # couverture, en profondeur
PAGE = dict(d=(14.0, -24.0, 226.0, 136.0), g=(-226.0, -24.0, -14.0, 136.0), double=(-226.0, -24.0, 226.0, 136.0))
BOUGIE = (310.0, 170.0, 108.0)   # x, d, hauteur de la flamme
ENCRIER = (-305.0, 60.0)
PILE = (-430.0, 205.0)
PLATEAU = (-560.0, -150.0, 560.0, 380.0)
EP = 12.0                        # épaisseur d'une moitié du livre (plat + demi-bloc de pages)
PAPIER = '#f2e6cc'
CUIR = '#5c1f17'
OR = '#d8ae58'

# caméras conseillées : D.cam.cut(**CAMERAS['plongee'], auto_hc=False)
CAMERAS = dict(
    plongee=dict(cx=0.0, cy=4.5, z=2.9, hc=280.0),             # tout le livre ouvert, la bougie en haut à droite
    plongee_fermee=dict(cx=165.0, cy=41.7, z=4.0, hc=225.0),    # le livre fermé et la bougie
    page_d=dict(cx=120.0, cy=26.0, z=6.7, hc=232.0),           # gros plan sur la page de droite
    page_g=dict(cx=-120.0, cy=26.0, z=6.7, hc=232.0),          # gros plan sur la page de gauche
    rasant=dict(cx=60.0, cy=55.9, z=5.5, hc=55.0),              # à hauteur des persos, debout au bord de la page (d ≈ -12)
    large=dict(cx=0.0, cy=75.0, z=1.8, hc=160.0),               # le pupitre dans la pièce sombre (profondeur, fenêtre)
)

# ------------------------------------------------------------------ lumières (« sombre » arrive ici sous le nom « orage »)
SOMBRE = dict(zen='#000000', mid='#030202', hor='#080504', sol=dict(az=0.5, el=0.9, c='#ffb060', r=1, halo=0.0),
              nu=dict(couvert=0.0, sombre='#000000', clair='#000000', bord='#000000'), L=(0.55, -0.6),
              mur='#ffd8a8', ombre='#2a1810', sol_mul='#ffffff', veg='#a08060', brume='#070403', brume_k=0.55, expo=1.0,
              nuit=True, allume=0.0, lampes=True, vitre_h='#101824', vitre_b='#203048',
              sprite=dict(mul='#ffe6c8', rim='#ffbe6a', rim_amt=0.60, ombre=(-0.45, -0.30, 0.40), ton=(0.10, 0.20)),
              post=dict(grade=dict(curve=0.22, sat=1.06, shadows=(6, 2, 0), highlights=(-4, 4, 10)), bloom=0.55, vignette=0.40),
              part='poussiere')
BLANCHE = dict(zen='#0c0a08', mid='#16120e', hor='#241e18', sol=dict(az=0.5, el=0.9, c='#fff6e0', r=1, halo=0.0),
               nu=dict(couvert=0.0, sombre='#000000', clair='#000000', bord='#000000'), L=(0.0, -0.35),
               mur='#fff4e4', ombre='#5a4e44', sol_mul='#ffffff', veg='#c8c0b0', brume='#1a1612', brume_k=0.45, expo=1.0,
               nuit=False, allume=0.0, lampes=False, vitre_h='#20283a', vitre_b='#40506a',
               sprite=dict(mul='#f4eee6', rim='#fffaf0', rim_amt=0.30, ombre=(0.0, -0.22, 0.26), ton=(0.04, 0.08)),
               post=dict(grade=dict(curve=0.16, sat=1.02, highlights=(2, 4, 8)), bloom=0.16, vignette=0.36),
               part='lueurs')
decor2.LUM.setdefault('blanche', BLANCHE)


def _cle(lum):
    return 'blanche' if lum == 'blanche' else 'sombre'


def _pal(lum):
    return BLANCHE if _cle(lum) == 'blanche' else SOMBRE


def _look(lum, etat):
    lm = _pal(lum); sp = lm['sprite']
    return dict(mul=tuple(float(v) for v in mrgb(sp['mul'])), rim=tuple(int(v) for v in col(sp['rim'])), rim_amt=float(sp['rim_amt']),
                L=(float(lm['L'][0]), float(-lm['L'][1])), ombre=tuple(sp['ombre']), ton=tuple(sp['ton']), sol=True, reflet=0.0)


def _eclairage(X, Dg, cle, page=None, etat_ferme=False):
    """lumière reçue au point (x, d) du dessus du pupitre / du livre -> multiplicateur BGR (h, w, 3).
    page : masque des pages (plus éclairées : c'est le sujet ; en lumière blanche elles ÉMETTENT)."""
    bx, bd, bh = BOUGIE
    r = np.sqrt((X - bx) ** 2 + (Dg - bd) ** 2 + bh ** 2)
    f = 1.0 / (1.0 + (r / 300.0) ** 2)
    if cle == 'sombre':
        I = (0.035 + 1.65 * f ** 1.6)[..., None] * mrgb('#ffe8cc')
        if page is not None: I = np.where(page[..., None], (0.50 + 0.80 * f)[..., None] * mrgb('#ffe6c4'), I)
        return I.astype(F32)
    if etat_ferme:                                                      # livre fermé : la lumière ne filtre que par les tranches
        dx = np.maximum(np.maximum(-X, X - CX1), 0); dd = np.maximum(np.maximum(CD0 - 13 - Dg, Dg - CD1), 0)
        dist = np.hypot(dx, dd)
        g = 0.55 * np.exp(-dist / 70.0) + 0.14 * np.exp(-dist / 300.0)            # + un peu de lumière diffuse dans la pièce
    else:
        dx = np.maximum(np.abs(X) - 236.0, 0); dd = np.maximum(np.maximum(CD0 - Dg, Dg - CD1), 0)
        g = np.exp(-np.hypot(dx, dd) / 150.0)
    I = (0.05 + 1.05 * g)[..., None] * mrgb('#fff2e2') + (0.05 * f)[..., None] * mrgb('#ffd8a8')
    if page is not None: I = np.where(page[..., None], 1.0, I)
    return I.astype(F32)


def _grille(T, x0, d0, x1, d1):
    """tranches de T.im et coordonnées monde (X, D) des texels du rectangle (x0..x1, d0..d1) d'une Toile (x, profondeur)"""
    xa, xb, ya, yb = T._box(x0, d0, x1, d1)
    xs = T.x0 + (np.arange(xa, xb, dtype=F32) + 0.5) / T.k
    ds = T.y1 - (np.arange(ya, yb, dtype=F32) + 0.5) / T.k
    X, Dg = np.meshgrid(xs, ds)
    return (slice(ya, yb), slice(xa, xb)), X, Dg


def _masque_pages(X, Dg, etat):
    if etat == 'ferme': return np.zeros(X.shape, bool)
    m = (np.abs(X) <= PB) & (Dg >= PD0 - 7) & (Dg <= PD1)
    return m & (X > 0) if etat == 'demi' else m


def _eclaire_toile(T, cle, etat):
    sl, X, Dg = _grille(T, T.x0, T.y0, T.x1, T.y1)
    T.im[sl][..., :3] *= _eclairage(X, Dg, cle, _masque_pages(X, Dg, etat), etat == 'ferme')


# ------------------------------------------------------------------ matières et peinture du livre (vu du dessus)
_TEX = {}


def _cuir_tex(n=512, seed=7):
    t = _TEX.get(('cuir', n, seed))
    if t is None:
        g = M.bruit(n, n, seed, base=5, octv=5)
        f = M.bruit(n, n, seed + 1, base=110, octv=2)
        cr = M.bruit(n, n, seed + 2, base=9, octv=4, stretch=(1.0, 2.6))
        c = col(CUIR)[None, None] * (0.74 + 0.46 * g[..., None]) * (0.93 + 0.12 * f[..., None])
        c *= (1 - 0.20 * smoothstep(0.62, 0.80, cr))[..., None]                      # plis sombres
        c *= M.relief(f * 0.30 + g * 0.25 + cr * 0.2, (-0.5, -0.6), 0.50)[..., None]
        t = _TEX[('cuir', n, seed)] = np.clip(c, 0, 255).astype(F32)
    return t


def _papier(T, cote, seed=5, blanche=False):
    """une page ouverte : papier crème, grain, bords vieillis, rousseurs, pli de la gouttière. cote +1 = droite, -1 = gauche"""
    xa, xb = (0.0, PX1) if cote > 0 else (-PX1, 0.0)
    T.rect(xa, PD0, xb, PD1, '#fbf7ee' if blanche else PAPIER)
    sl, X, Dg = _grille(T, xa, PD0, xb, PD1)
    h, w = X.shape
    if h < 2 or w < 2: return
    n1 = M.bruit(w, h, seed, base=4, octv=4, tile=False); n2 = M.bruit(w, h, seed + 1, base=48, octv=3, tile=False)
    m = (0.975 + 0.04 * n1) * (0.99 + 0.02 * n2)
    ax = np.abs(X)
    bord = np.minimum(np.minimum(PX1 - ax, Dg - PD0), PD1 - Dg)                    # distance au bord extérieur
    age = smoothstep(14.0, 0.0, bord) * (0.6 + 0.4 * n1)
    if blanche: age *= 0.3
    g = 1 - 0.55 * np.clip(1 - ax / 42.0, 0, 1) ** 1.9                               # la page plonge dans la gouttière
    g = g * (1 + 0.05 * np.exp(-((ax - 50.0) / 14.0) ** 2))                         # le bombé de la page accroche la lumière
    roi = T.im[sl]
    roi[..., :3] *= (m * g * (1 - 0.10 * age))[..., None]
    roi[..., :3] *= (1 - age[..., None] * (1 - mrgb('#e8c890')) * 0.6)              # jauni près des bords
    if not blanche:
        r = rng(seed + 9)
        for _ in range(8):                                                           # rousseurs du vieux papier
            ex = (PX1 - 5 - r.random() * 30) if r.random() < 0.7 else (40 + r.random() * 160)
            T.ell(cote * ex, PD0 + 5 + r.random() * (PD1 - PD0 - 10), 1.0 + 2.0 * r.random(), 0.9 + 1.6 * r.random(), '#b88a58', 0.09, blur=0.8)
    T.rect(-0.5, PD0, 0.5, PD1, '#3a2418', 0.5)                                      # le fond du pli


def _tranches(T, cote):
    """le bloc de pages vu du dessus sur le bord extérieur (fines feuilles empilées)"""
    xa, xb = (PX1, PB) if cote > 0 else (-PB, -PX1)
    T.rect(xa, PD0 - 7, xb, PD1 - 1, '#d8c8a8')
    sl, X, Dg = _grille(T, xa, PD0 - 7, xb, PD1 - 1)
    if X.size: T.im[sl][..., :3] *= (0.82 + 0.10 * np.sin(np.abs(X) * 9.1) + 0.05 * np.sin(np.abs(X) * 23.0 + 1.0))[..., None]
    T.rect(xb - 0.6 if cote > 0 else xa, PD0 - 7, xb if cote > 0 else xa + 0.6, PD1 - 1, '#2a1a12', 0.45)


def _couverture(T, x0, x1, d0, d1, ferme=True):
    """plat de couverture en cuir : arêtes frottées plus claires, dorures (double filet, fleurons), titre si fermé"""
    T.mat(x0, d0, x1, d1, _cuir_tex(), ech=3.2)
    sl, X, Dg = _grille(T, x0, d0, x1, d1)
    if X.size:
        b = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Dg - d0, d1 - Dg))
        T.im[sl][..., :3] *= ((1 + 0.36 * smoothstep(3.0, 0.0, b)) * (0.9 + 0.1 * smoothstep(0.0, 30.0, b)))[..., None]
    if not ferme: return

    def filet(a, b_, c, e, w=0.9):
        for (p, q, rr, s) in ((a, b_, c, b_ + w), (a, e - w, c, e), (a, b_, a + w, e), (c - w, b_, c, e)):
            T.rect(p + 0.5, q - 0.5, rr + 0.5, s - 0.5, '#1c0806', 0.65)                         # creux du fer
            T.rect(p, q, rr, s, OR, 0.92)
            T.rect(p, s - 0.3, rr, s, '#fff0b8', 0.35)
    m1, m2 = 9.0, 13.0
    filet(x0 + m1, d0 + m1, x1 - m1, d1 - m1, 1.1); filet(x0 + m2, d0 + m2, x1 - m2, d1 - m2, 0.7)
    for (cx, cd, sx, sd) in ((x0 + m2, d0 + m2, 1, 1), (x1 - m2, d0 + m2, -1, 1), (x0 + m2, d1 - m2, 1, -1), (x1 - m2, d1 - m2, -1, -1)):
        pts = [(cx, cd), (cx + sx * 11, cd + sd * 3), (cx + sx * 14, cd + sd * 14), (cx + sx * 3, cd + sd * 11)]
        T.poly([(px + 0.6, py - 0.6) for px, py in pts], '#1c0806', 0.6); T.poly(pts, OR, 0.9)
        T.ell(cx + sx * 9, cd + sd * 9, 1.6, 1.6, CUIR, 0.9)
    mx, md = (x0 + x1) / 2, (d0 + d1) / 2
    T.ell(mx, md + 6, 52, 34, '#1c0806', 0.5); T.ell(mx, md + 6, 51, 33, OR, 0.9); T.ell(mx, md + 6, 48.5, 30.5, CUIR, 1.0)
    T.ell(mx, md + 6, 48.5, 30.5, '#4a1610', 0.35)
    _txt(T, 'FPE', mx + 0.8, md - 6.8, 24, '#1c0806', 0.7, police='Montserrat-ExtraBold.ttf')
    _txt(T, 'FPE', mx, md - 6, 24, OR, 0.95, police='Montserrat-ExtraBold.ttf')
    T.rect(mx - 26, md - 14, mx + 26, md - 12.8, OR, 0.85)
    for k in (-1, 1):
        T.poly([(mx + k * 30, md - 13.4), (mx + k * 38, md - 11.2), (mx + k * 46, md - 13.4), (mx + k * 38, md - 15.6)], OR, 0.85)


def _rayures(T, x0, d0, x1, d1, c, per=0.9):
    """feuilles empilées vues par la tranche (lignes parallèles à x)"""
    T.rect(x0, d0, x1, d1, c)
    sl, X, Dg = _grille(T, x0, d0, x1, d1)
    if X.size: T.im[sl][..., :3] *= (0.84 + 0.09 * np.sin(Dg * 6.2832 / per) + 0.05 * np.sin(Dg * 17.0 + X * 0.05))[..., None]


def _peint_livre(T, etat, cle):
    """le livre vu du dessus (trace du sol), selon l'état ; son épaisseur est peinte devant lui (vue plongeante)"""
    bl = cle == 'blanche'
    if etat == 'ferme':
        T.rect(-8, CD0 - 26, CX1 + 4, CD0 - 15, '#000000', 0.55, blur=2.5)                     # ombre de contact
        T.rect(0, CD0 - 17, CX1, CD0 - 13, '#3e140e'); T.rect(0, CD0 - 13.6, CX1, CD0 - 13, '#000000', 0.4)   # plat du dessous
        _rayures(T, 5, CD0 - 13, PB, CD0 - 3, '#d9ccb0', 0.8)                                  # tranche des pages
        T.rect(5, CD0 - 3.6, PB, CD0 - 3, '#000000', 0.45)
        T.rect(0, CD0 - 3, CX1, CD0, '#4a1810'); T.rect(0, CD0 - 0.7, CX1, CD0, '#c87858', 0.5)  # chant du plat
        T.ell(0, CD0 - 8.5, 7, 8.5, '#3a120c')                                                 # bout du dos arrondi
        T.rect(-5.0, CD0, 5.0, CD1, '#3a120c')                                               # le dos, côté gauche
        for q in range(5): T.rect(-5.0, CD0 + 20 + q * 38, 5.0, CD0 + 23 + q * 38, '#7a2c20', 0.9)   # nerfs
        T.rect(-5.0, CD0, -3.6, CD1, '#000000', 0.45)
        _couverture(T, 0.0, CX1, CD0, CD1, True)
        T.rect(5.5, CD0 + 2, 7.5, CD1 - 2, '#000000', 0.30)                                   # le mors
        if bl: T.rect(5, CD0 - 11, PB, CD0 - 5, '#fff6dc', 0.85, blur=1.2)                     # la lumière filtre entre les pages
        return
    sides = (1,) if etat == 'demi' else (-1, 1)
    for s in sides:
        xa, xb = (0.0, CX1) if s > 0 else (-CX1, 0.0)
        T.rect(xa - 2 * (s < 0), CD0 - 12, xb + 2 * (s > 0), CD0 - 4, '#000000', 0.55, blur=2.5)   # ombre de contact
        T.rect(xa, CD0 - 6, xb, CD0 - 2, '#3e140e'); T.rect(xa, CD0 - 2.6, xb, CD0 - 2, '#c87858', 0.35)  # chant du plat
        _couverture(T, xa, xb, CD0 - 2, CD1, False)
    if etat == 'demi': T.rect(-5.0, CD0 - 4, 2.0, CD1, '#3a120c')
    for s in sides:
        _tranches(T, s)
        xa, xb = (2.0, PB) if s > 0 else (-PB, -2.0)
        _rayures(T, xa, PD0 - 7, xb, PD0, '#e6dabe', 0.75)                                    # tranche avant du bloc
        T.rect(xa, PD0 - 7.5, xb, PD0 - 6.8, '#000000', 0.35)
        _papier(T, s, seed=5 + s, blanche=bl)
    if len(sides) == 2:
        T.ell(0, PD0 - 6.5, 6, 1.8, '#1e0a08', 0.9, blur=0.4)                                  # le dos sous la gouttière
        T.rect(-1.2, PD1, 1.2, CD1, '#2a0e0a', 0.9)                                            # tranchefile du haut


def _plateau(T):
    """dessus du pupitre : larges planches de chêne ciré dans le sens x (sans joint en travers), veinage étiré, patine"""
    x0, d0, x1, d1 = PLATEAU
    T.rect(x0, d0, x1, d1, '#5e3820')
    sl, X, Dg = _grille(T, x0, d0, x1, d1)
    h, w = X.shape
    LP = 72.0                                                                        # largeur d'une planche
    j = np.floor((Dg - d0) / LP)
    r = rng(17); var = np.array([0.84 + 0.30 * r.random() for _ in range(24)], F32)
    teinte = var[np.clip(j.astype(int), 0, 23)]
    g1 = M.bruit(w, h, 61, base=6, octv=5, pers=0.6, stretch=(10.0, 0.7), tile=False)
    g2 = M.bruit(w, h, 62, base=60, octv=2, stretch=(8.0, 0.5), tile=False)
    v = np.sin((Dg - d0) * 0.85 + g1 * 9.0 + j * 2.3 + X * 0.004)
    veine = smoothstep(0.72, 1.0, v) * 0.20
    fr = (Dg - d0) / LP - j
    joint = np.clip(np.exp(-(fr / 0.012) ** 2) + np.exp(-((1 - fr) / 0.012) ** 2), 0, 1)
    nz = M.bruit(w, h, 12, base=6, octv=4, tile=False)
    m = teinte * (0.72 + 0.46 * g1) * (0.94 + 0.12 * g2) * (1 - veine) * (1 - 0.5 * joint) * (0.86 + 0.22 * nz)
    T.im[sl][..., :3] *= m[..., None]


# ------------------------------------------------------------------ accessoires (cartes verticales, toutes derrière les persos)
def _bougie(sc, cle):
    x, d, hf = BOUGIE
    allumee = cle == 'sombre'
    T = Toile(x - 42, x + 42, -2, hf + 2, 6.0)
    T.ell(x, 3.5, 34, 5.5, '#3a2810'); T.ell(x, 5.0, 33, 4.6, '#b8893c'); T.ell(x - 6, 6.2, 22, 2.0, '#f4d690', 0.55)   # coupelle
    T.ell(x, 5.4, 26, 3.0, '#7a5a26', 0.6)
    T.ell(x + 35, 9, 7, 6, '#9a7230'); T.ell(x + 35, 9, 4.2, 3.4, '#000000', 1.0, 'trou')                              # anneau
    T.rect(x - 4.5, 6, x + 4.5, 20, '#a87a34'); T.rect(x - 3.5, 6, x - 1.8, 20, '#f0d088', 0.5)
    T.ell(x, 21, 11, 3.2, '#c89a48'); T.ell(x - 2, 22, 7, 1.4, '#f8e2a0', 0.6)                                         # bobèche
    T.rect(x - 7.5, 21, x + 7.5, hf - 15, '#efe4cc')                                                                 # cire
    T.degrade(x - 7.5, 21, x + 7.5, hf - 15, 0.82, 1.12)
    T.degrade(x - 7.5, 21, x + 7.5, hf - 15, 1.08, 0.70, horiz=True)
    for (cx, l) in ((x - 5.0, 18), (x + 2.0, 26), (x + 5.5, 12)):                                                   # coulures
        T.poly([(cx - 1.6, hf - 15), (cx + 1.6, hf - 15), (cx + 1.2, hf - 15 - l), (cx, hf - 16.5 - l), (cx - 1.2, hf - 15 - l)], '#f8f0de', 0.95)
    T.ell(x, hf - 15, 7.5, 1.6, '#fff4dc' if allumee else '#ddd2bc')
    if allumee: T.ell(x, hf - 15.5, 6.0, 1.1, '#ffd890', 0.9)                                                           # cire fondue, lumineuse
    T.ligne([(x, hf - 15.5), (x + 0.3, hf - 11.5), (x - 0.4, hf - 9.5)], '#140c08', 0.9)                               # mèche
    T.im[..., :3] *= (mrgb('#ffe4c0') * (0.95 if allumee else 0.55))
    if allumee: T.lueur(x, hf - 18, 10, 9, '#ffb060', 0.35)
    sc.carte(T, d=d)
    if allumee:
        F = Toile(-5, 5, 0, 20, 10.0)
        F.ell(0, 6.5, 4.2, 6.5, '#ff7a20', 0.55, blur=0.9); F.ell(0, 7.6, 2.8, 7.6, '#ffc24a', 0.9, blur=0.5)
        F.poly([(-2.4, 6), (2.4, 6), (0.3, 19.5), (-0.3, 19.5)], '#ffd060', 0.9, blur=0.6)
        F.ell(0, 5.5, 1.6, 3.4, '#fff6dc', 1.0, blur=0.4); F.ell(0, 1.6, 1.4, 1.4, '#4a6aff', 0.55, blur=0.5)
        F.im[..., 3] = 1
        sc.carte(F, x - 5, hf - 11, d - 0.3, add=True, brume=False, puls=(1.0, 0.09, 0.83, 0.4), flick=0.12, choc_flick=True, net=True,
                 vent=0.9, pied=0.25)
        _halo(sc, x, hf - 2, d - 0.6, 16, '#ffd090', 0.9, puls=(1.0, 0.10, 0.83, 0.4), flick=0.12, choc_flick=True)
        _halo(sc, x, hf - 6, d - 0.7, 70, '#ff9a40', 0.30, puls=(1.0, 0.07, 0.37, 1.7), flick=0.08, choc_flick=True)
        sc.flaque(x, d, 165.0, '#ff9c48', 0.24, puls=(1.0, 0.09, 0.83, 0.4))
    else:
        sc.fumee(x, d - 0.4, hf - 10, 120, 3.5, '#b8b0a4', 0.10, 6, 0.010, 18)                                            # mèche éteinte


def _encrier(sc, cle):
    x, d = ENCRIER
    T = Toile(x - 48, x + 36, -2, 126, 6.0)
    T.ell(x, 1.5, 24, 3.5, '#000000', 0.6, blur=1.2)
    T.poly([(x - 20, 0), (x + 20, 0), (x + 22, 14), (x + 15, 24), (x - 15, 24), (x - 22, 14)], '#1a2420')                 # verre sombre
    T.degrade(x - 22, 0, x + 22, 24, 0.65, 1.15, horiz=True)
    T.poly([(x + 9, 3), (x + 14, 4), (x + 16, 13), (x + 12, 21), (x + 9, 20), (x + 12, 12)], '#ffe2b0', 0.30)            # reflet de la bougie
    T.rect(x - 8, 24, x + 8, 30, '#22302a'); T.rect(x - 9.5, 29, x + 9.5, 32, '#b08a44'); T.rect(x - 9.5, 31, x + 9.5, 32, '#f4d690', 0.6)
    T.ell(x, 31.8, 6.8, 1.0, '#05070a')
    a0, a1 = (x - 2, 30), (x - 38, 122)                                                                              # la plume
    T.ligne([a0, a1], '#d8ccb4', 0.9)
    ux, uy = a1[0] - a0[0], a1[1] - a0[1]; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L; nx, ny = -uy, ux
    pts_g, pts_d = [], []
    for i in range(13):
        t = 0.30 + 0.70 * i / 12; px, py = a0[0] + ux * L * t, a0[1] + uy * L * t
        wg = 9.5 * math.sin(math.pi * min(1.0, (t - 0.30) / 0.72)) ** 0.8; wd = wg * 0.55
        pts_g.append((px + nx * wg, py + ny * wg)); pts_d.append((px - nx * wd, py - ny * wd))
    T.poly(pts_g + pts_d[::-1], '#ece4d4')
    for i in range(1, 12):
        t = 0.30 + 0.70 * i / 12; px, py = a0[0] + ux * L * t, a0[1] + uy * L * t
        T.ligne([(px, py), (pts_g[i][0] + ux * 3, pts_g[i][1] + uy * 3)], '#b8ac98', 0.35, 0.8)
    T.ligne([(a0[0] + ux * L * 0.3, a0[1] + uy * L * 0.3), a1], '#9a8e7a', 0.7)
    T.im[..., :3] *= mrgb('#ffe4c0') * (0.62 if cle == 'sombre' else 0.95)
    T.degrade(x - 48, 0, x + 36, 126, 0.75, 1.1, horiz=True)
    sc.carte(T, d=d)


def _pile(sc, cle):
    x, d = PILE
    T = Toile(x - 72, x + 72, -1, 64, 4.0)
    T.ell(x, 1, 70, 3, '#000000', 0.55, blur=1.5)
    for (w, y0, h, c) in ((128, 0, 19, '#3a2440'), (118, 19, 15, '#22402e'), (110, 34, 18, '#6a3418')):
        x0, x1 = x - w / 2, x + w / 2
        T.rect(x0, y0, x1, y0 + h, c); T.degrade(x0, y0, x1, y0 + h, 0.62, 1.15)
        T.rect(x0, y0 + h - 1.0, x1, y0 + h, '#ffffff', 0.10)
        for bx in (x0 + 10, x0 + 16, x1 - 16, x1 - 10): T.rect(bx, y0 + 1, bx + 2.2, y0 + h - 1, OR, 0.75)
        T.rect(x - w * 0.18, y0 + h * 0.3, x + w * 0.18, y0 + h * 0.7, '#1c120c', 0.55); T.rect(x - w * 0.14, y0 + h * 0.45, x + w * 0.14, y0 + h * 0.55, OR, 0.5)
    T.im[..., :3] *= mrgb('#ffe4c0') * (0.50 if cle == 'sombre' else 0.85)
    T.degrade(x - 72, 0, x + 72, 64, 0.8, 1.15, horiz=True)
    sc.carte(T, d=d)


def _fond(sc, cle, etat='ouvert'):
    """la pièce, très loin dans le noir : boiseries, bibliothèques, fenêtre au clair de lune (profondeur, à peine visible)"""
    T = Toile(-4200, 4200, -1500, 2600, 0.16)
    T.rect(-4200, -1500, 4200, 2600, '#24160e')
    r = rng(31)
    for x0 in (-3600, -2700, 800, 1700, 2600):
        T.rect(x0, -1400, x0 + 820, 2300, '#1a0e08')
        for yy in range(-1300, 2200, 420):
            x = x0 + 30
            while x < x0 + 790:
                w = 40 + 70 * r.random(); h = 250 + 120 * r.random()
                c = ['#4a2a1c', '#2c3a30', '#4a3a24', '#3a2434', '#5a4630'][int(r.random() * 5)]
                T.rect(x, yy, x + w, yy + h, c); T.rect(x + w * 0.15, yy + h * 0.6, x + w * 0.85, yy + h * 0.64, OR, 0.25)
                x += w + 6
            T.rect(x0, yy - 30, x0 + 820, yy, '#3a2414')
    wx0, wx1 = -1900, -1150                                                            # fenêtre en ogive
    vitre = '#25324c' if cle == 'sombre' else '#3a4458'
    T.rect(wx0 - 40, -200, wx1 + 40, 1500, '#2a1a10'); T.ell((wx0 + wx1) / 2, 1500, (wx1 - wx0) / 2 + 40, 300, '#2a1a10')
    T.rect(wx0, -150, wx1, 1500, vitre); T.ell((wx0 + wx1) / 2, 1500, (wx1 - wx0) / 2, 260, vitre)
    T.lueur((wx0 + wx1) / 2 + 120, 1350, 260, 260, '#c8d8ff', 0.5)
    for q in range(1, 4): T.rect(wx0 + (wx1 - wx0) * q / 4 - 9, -150, wx0 + (wx1 - wx0) * q / 4 + 9, 1700, '#140c08')
    for yy in range(150, 1500, 330): T.rect(wx0, yy - 9, wx1, yy + 9, '#140c08')
    sl, X, Dg = _grille(T, -4200, -1500, 4200, 2600)
    g = np.exp(-((X - 300) / 2600.0) ** 2 - ((Dg - 300) / 1800.0) ** 2)
    T.im[sl][..., :3] *= (0.30 + 0.75 * g)[..., None] * (mrgb('#ffd0a0') if cle == 'sombre' else mrgb('#fff0e0'))
    if cle == 'blanche' and etat == 'ferme': T.im[sl][..., :3] *= 0.55                    # livre fermé : la page n'éclaire plus la pièce
    sc.carte(T, d=2600, flou=1.2, brume_k=0.85)
    _halo(sc, (wx0 + wx1) / 2, 900, 2590, 900, '#5a78c8', 0.10 if cle == 'sombre' else 0.06, puls=(1.0, 0.02, 0.01, 0.0), rx=600)


def _plateau_avant(sc, cle):
    """le chant avant du pupitre (moulure), qui plonge dans le noir (carte de premier plan : elle pend SOUS le bord du
    plateau, elle ne recouvre jamais un perso debout sur le pupitre)"""
    x0, d0, x1, _ = PLATEAU
    T = Toile(x0 - 2, x1 + 2, -110, 1, 2.5)
    T.mat(x0, -110, x1, 0, M.matiere('bois', 512, teinte='#5a3420', lames=3), ech=1.4)
    T.rect(x0, -7, x1, 0, '#7a4a2c'); T.degrade(x0, -7, x1, 0, 0.7, 1.25); T.rect(x0, -0.8, x1, 0, '#f0b880', 0.35)
    T.rect(x0, -9, x1, -7, '#000000', 0.5)
    T.degrade(x0, -110, x1, -7, 0.0, 0.55)
    T.im[..., :3] *= mrgb('#ffe0c0') * (0.45 if cle == 'sombre' else 0.70)
    if cle == 'sombre': T.degrade(x0, -110, x1, 0, 0.55, 1.0, horiz=True)
    sc.carte(T, d=d0 - 0.5)


# ------------------------------------------------------------------ le lieu
@lieu('livre', ['sombre', 'blanche'], ('ferme', 'ouvert', 'demi'),
      info=dict(x=(-560.0, 560.0),
                reperes=dict(dos=0.0, page_d=PAGE['d'], page_g=PAGE['g'], double_page=PAGE['double'],
                             papier_d=(GOUT, PD0, PX1, PD1), papier_g=(-PX1, PD0, -GOUT, PD1),
                             livre_ouvert=(-CX1, CD0, CX1, CD1), livre_ferme=(0.0, CD0, CX1, CD1), centre_ferme=CX1 / 2,
                             rectangles='(x0, d0, x1, d1) au sol (y = 0) ; d grand = haut de la page (loin), d petit = bas (côté caméra)',
                             persos_sur_page='debout sur les pages : d -12..60 (nets ; -12 = au bord, pour la caméra rasant)',
                             persos_livre_ferme='debout sur le plat : d 0..100 ; devant le livre fermé : d ≈ -58 (léger flou)',
                             bougie=BOUGIE, encrier=ENCRIER, pile_livres=PILE, plateau=PLATEAU, cameras=CAMERAS),
                murs=[], sol='dur', plafond=None),
      look=_look)
def livre(lum, etat):
    """le vieux livre sur son pupitre (voir l'en-tête du module) ; lum : sombre (arrive ici sous le nom « orage ») | blanche"""
    cle = _cle(lum)
    if etat not in ('ferme', 'ouvert', 'demi'): etat = 'ouvert'
    sc = Sc('livre', lum, etat); sc.lum = dict(_pal(lum)); sc.ciel_ = None
    bl = cle == 'blanche'
    _fond(sc, cle, etat)
    _pile(sc, cle)
    _bougie(sc, cle)
    _encrier(sc, cle)
    _plateau_avant(sc, cle)
    if bl:                                                                     # la page éclaire : lueur qui monte du livre
        L = Toile(-440, 440, 0, 320, 0.5)
        if etat == 'ferme':
            L.lueur(CX1 / 2, 10, 230, 90, '#fff0d0', 0.16, libre=True)
        else:
            L.lueur(0, 50, 420, 230, '#fff2d8', 0.24, libre=True); L.lueur(0, 30, 240, 110, '#ffffff', 0.12, libre=True)
        L.im[..., 3] = 1
        sc.carte(L, d=CD1 + 2, add=True, brume=False, puls=(0.92, 0.08, 0.035, 0.0), net=True)
        if etat == 'ferme':
            for q in range(4): sc.flaque(30 + q * 62.0, CD0 - 24, 85.0, '#fff0c8', 0.17, puls=(0.9, 0.12, 0.05, q * 0.4))
            for q in range(3): sc.flaque(CX1 + 14, CD0 + 30 + q * 60.0, 70.0, '#fff0c8', 0.12, puls=(0.9, 0.12, 0.05, q * 0.5 + 1))
        sc.particules('poussiere', 46, 700, (2, 230), (-80, 200), '#fff4d8', 1.0, (0.0, 0.14), 0.55)
        sc.particules('lucioles', 18, 600, (4, 120), (-40, 160), '#ffffff', 1.1, (0.0, 0.06), 0.6)
    else:
        sc.particules('poussiere', 40, 1000, (3, 210), (-120, 420), '#ffd9a8', 0.9, (0.035, 0.012), 0.34)
    # ---- le sol : pupitre (bois), le livre et son épaisseur, les ombres, la lumière de la bougie (ou de la page)
    T = Toile(-700, 700, -170, 420, 2.4)
    T.rect(-700, -170, 700, 420, '#000000')
    _plateau(T)
    T.rect(PLATEAU[0], PLATEAU[1], PLATEAU[2], PLATEAU[1] + 5, '#b07a4c', 0.45)                  # moulure du bord avant
    bx, bd, _ = BOUGIE
    T.ell(bx - 22, bd - 16, 46, 22, '#000000', 0.55, blur=6)                                       # ombres des accessoires
    T.ell(ENCRIER[0] - 14, ENCRIER[1] - 12, 30, 16, '#000000', 0.55, blur=5)
    T.ell(PILE[0] - 22, PILE[1] - 10, 82, 26, '#000000', 0.5, blur=7)
    x0b = -6.0 if etat in ('ferme', 'demi') else -CX1
    T.rect(x0b - 26, CD0 - 30, CX1 + 4, CD1 - 10, '#000000', 0.50, blur=14)                       # ombre du livre (vers l'avant gauche)
    _peint_livre(T, etat, cle)
    _eclaire_toile(T, cle, etat)
    if not bl:                                                                                    # la bougie se reflète dans le vernis
        T.ell(bx - 3, bd - 34, 26, 40, '#ffb868', 0.16, 'add', blur=14)
    for (a, b_, c, e) in ((-700, -170, 700, PLATEAU[1]), (-700, PLATEAU[3], 700, 420), (-700, -170, PLATEAU[0], 420), (PLATEAU[2], -170, 700, 420)):
        T.rect(a, b_, c, e, '#000000', 1.0)
    T.rect(-700, PLATEAU[3] - 70, 700, PLATEAU[3], '#000000', 0.6, blur=20)                       # le fond du plateau se perd dans le noir
    T.rect(PLATEAU[0], -170, PLATEAU[0] + 90, 420, '#000000', 0.5, blur=22); T.rect(PLATEAU[2] - 90, -170, PLATEAU[2], 420, '#000000', 0.5, blur=22)
    noir = np.zeros((64, 64, 3), F32)
    sc.sol(M.matiere('bois', 256, teinte='#0c0806', lames=4), tk=1.0, trace=T, mul='#ffffff', horizon='#000000',
           zones=[(PLATEAU[3], 1e6, noir, 1.0), (-1e6, PLATEAU[1], noir, 1.0)])
    sc.info.update(x=(-560.0, 560.0), poussiere='#c8a888' if not bl else '#e8e0d0', sol='bois')
    return sc.fini()


# ================================================================== EFFETS ANIMÉS SUR LES PAGES (registre engine/fx.py)
# Chaque effet est une fonction pure (image, caméra, âge, durée, graine, paramètres) dessinée dans la couche 'under' : APRÈS le
# décor, AVANT les persos. Les paramètres n'ont jamais de clé 'd' (elle déplacerait la caméra de l'effet).
def _proj(cam):
    """-> pt(x, y, d) -> (X, Y) écran : la projection de decor2.render (roulis compris)"""
    cd = cam.as_dict()
    z = cd['z']; F = z * DCAM; hc = max(0.5, cd['hc'])
    yh = (cd['cy'] - hc) * z
    ro = math.radians(cd.get('roll', 0.0) or 0.0); c, s = math.cos(ro), math.sin(ro)
    ox, oy = W / 2.0 + (cd.get('shx', 0.0) or 0.0), H / 2.0 + (cd.get('shy', 0.0) or 0.0)

    def pt(x, y, d):
        k = F / np.maximum(1e-3, DCAM + np.asarray(d, np.float64))
        dx = (np.asarray(x, np.float64) - cd['cx']) * k; dy = yh + (hc - np.asarray(y, np.float64)) * k
        return ox + c * dx + s * dy, oy - s * dx + c * dy
    pt.z = z
    pt.cam = (cd['cx'], hc, -DCAM)
    return pt


def _bbox(Xs, Ys):
    xa, xb = max(0, int(math.floor(np.min(Xs))) - 1), min(W, int(math.ceil(np.max(Xs))) + 2)
    ya, yb = max(0, int(math.floor(np.min(Ys))) - 1), min(H, int(math.ceil(np.max(Ys))) + 2)
    return xa, xb, ya, yb


def _warp(tex, Xs, Ys, xa, xb, ya, yb, fond):
    """texture (h, w, c) -> quadrilatère écran (coins : haut-gauche, haut-droit, bas-droit, bas-gauche de la texture)"""
    h, w = tex.shape[:2]
    pw = max(math.hypot(Xs[1] - Xs[0], Ys[1] - Ys[0]), math.hypot(Xs[2] - Xs[3], Ys[2] - Ys[3]))
    ph = max(math.hypot(Xs[3] - Xs[0], Ys[3] - Ys[0]), math.hypot(Xs[2] - Xs[1], Ys[2] - Ys[1]))
    f = min(w / max(pw, 1.0), h / max(ph, 1.0))
    if f > 1.6:                                                     # anticrénelage : la texture est réduite avant
        k = 1.25 / f
        tex = cv2.resize(tex, (max(2, int(w * k)), max(2, int(h * k))), interpolation=cv2.INTER_AREA); h, w = tex.shape[:2]
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    dst = np.float32(np.stack([np.asarray(Xs) - xa, np.asarray(Ys) - ya], 1))
    Mx = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(tex, Mx, (xb - xa, yb - ya), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=fond)


def _multiplie(dst, tex, Xs, Ys, a=1.0):
    """pose une texture de TRANSMISSION (float 0..1 BGR, 1 = papier intact) : encre et aquarelle multiplient le papier éclairé"""
    xa, xb, ya, yb = _bbox(Xs, Ys)
    if xb - xa < 2 or yb - ya < 2: return
    out = _warp(tex, Xs, Ys, xa, xb, ya, yb, (1.0, 1.0, 1.0, 1.0))
    if a < 0.999: out = 1.0 - a * (1.0 - out)
    roi = dst[ya:yb, xa:xb]
    roi[:] = np.clip(roi.astype(F32) * out + 0.5, 0, 255).astype(np.uint8)


def _par_dessus(dst, tex, Xs, Ys, mul=None):
    """pose une texture RGBA prémultipliée float (0..255, alpha 0..1) ; mul = multiplicateur de lumière (scalaire / BGR)"""
    xa, xb, ya, yb = _bbox(Xs, Ys)
    if xb - xa < 2 or yb - ya < 2: return
    out = _warp(tex, Xs, Ys, xa, xb, ya, yb, (0.0, 0.0, 0.0, 0.0))
    roi = dst[ya:yb, xa:xb].astype(F32)
    rgb = out[..., :3] if mul is None else out[..., :3] * np.asarray(mul, F32)
    dst[ya:yb, xa:xb] = np.clip(roi * (1 - out[..., 3:]) + rgb + 0.5, 0, 255).astype(np.uint8)


def _sol(pt, rect):
    """coins écran d'un rectangle (x0, d0, x1, d1) posé au sol : haut-gauche (loin), haut-droit, bas-droit, bas-gauche"""
    x0, d0, x1, d1 = rect
    return pt(np.array([x0, x1, x1, x0], np.float64), 0.0, np.array([d1, d1, d0, d0], np.float64))


def _fondu(age, dur, p):
    fo = max(1.0, float(p.get('fo', 14)))
    fi = float(p.get('fi', 0))
    a = float(np.clip((dur - age) / fo, 0, 1)) if dur < 10 ** 6 else 1.0
    if fi > 0: a *= float(np.clip((age + 1) / fi, 0, 1))
    return a


_CACHE = {}


def _memo(key, fn, maxn=24):
    v = _CACHE.get(key)
    if v is None:
        if len(_CACHE) >= maxn: _CACHE.pop(next(iter(_CACHE)))
        v = _CACHE[key] = fn()
    return v


# ------------------------------------------------------------------ l'encre qui s'écrit seule
KT = 10.0                                    # texels par unité monde pour l'écriture
_POLICES = ('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf', '/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 'Montserrat-Medium.ttf')


def _police(nom, px):
    from PIL import ImageFont
    for c in ((nom,) if nom else ()) + _POLICES:
        p = c if os.path.isabs(c) else os.path.join(paths.FONTS, c)
        if os.path.exists(p): return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def _texte_tex(texte, larg, taille, police, inter, align):
    """masque de l'écriture (0..1) + étendue de chaque ligne (y0, y1, x0, x1) en texels ; coupure automatique des lignes"""
    from PIL import Image, ImageDraw
    px = max(10, int(round(taille * KT / 0.66)))            # taille = hauteur des majuscules (unités monde)
    f = _police(police, px)
    wmax = larg * KT
    lignes = []
    for para in str(texte).split('\n'):
        cur = ''
        for mot in para.split(' '):
            essai = (cur + ' ' + mot).strip()
            if not cur or f.getlength(essai) <= wmax: cur = essai
            else: lignes.append(cur); cur = mot
        lignes.append(cur)
    lh = int(round(px * inter)); asc, desc = f.getmetrics()
    pad = int(px * 0.3)
    Wt, Ht = int(wmax) + 2 * pad, lh * len(lignes) + 2 * pad
    im = Image.new('L', (Wt, Ht), 0); dr = ImageDraw.Draw(im)
    spans = []
    for i, ln in enumerate(lignes):
        lw = f.getlength(ln)
        x0 = pad + (0.0 if align == 'gauche' else (wmax - lw) / 2 if align == 'centre' else wmax - lw)
        yt = pad + i * lh + (lh - asc - desc) // 2
        dr.text((x0, yt), ln, 255, font=f)
        spans.append((pad + i * lh, pad + (i + 1) * lh, int(x0), int(math.ceil(x0 + lw))))
    m = np.asarray(im, F32) / 255.0
    nz = M.bruit(Wt, Ht, 77, base=max(3, Wt // 40), octv=3, tile=False)
    m = cv2.GaussianBlur(m, (0, 0), 0.45) * (0.80 + 0.26 * nz)                # l'encre n'est pas imprimée : plus ou moins chargée
    return dict(m=np.clip(m, 0, 1).astype(F32), spans=spans, px=px, lh=lh, pad=pad)


def fx_encre(dst, cam, age, dur, seed, p):
    x0, d0, x1, d1 = p['rect']
    t = _memo(('txt', p['texte'], x1 - x0, p['taille'], p.get('police'), p['inter'], p['align']),
              lambda: _texte_tex(p['texte'], x1 - x0, p['taille'], p.get('police'), p['inter'], p['align']))
    m = t['m']; Ht, Wt = m.shape
    a = _fondu(age, dur, p)
    if a <= 0.003: return
    duree = max(1.0, float(p['duree']))
    u = float(np.clip(age / duree, 0, 1))
    spans = t['spans']; tot = float(sum(max(1, s[3] - s[2]) for s in spans))
    pos = u * tot
    dry = col(p['couleur']) / 255.0; wetc = col('#101830') / 255.0
    cols = np.arange(Wt, dtype=F32)
    fe = t['px'] * 0.35
    rev = np.zeros((Ht, Wt), F32); wet = np.zeros((Ht, Wt), F32)
    cum = 0.0; pointe = None
    for (ya, yb, xa, xb) in spans:
        L = float(max(1, xb - xa))
        if pos <= cum: break
        xr = xa + min(L, pos - cum)
        ramp = np.clip((xr - cols) / fe + 0.5, 0, 1) if pos - cum < L else np.ones(Wt, F32)
        tw = (cum + np.clip(cols - xa, 0, L)) / tot * duree                  # quand chaque colonne a été écrite
        wv = np.exp(-np.maximum(age - tw, 0) / 16.0) * ramp
        rev[ya:yb] = m[ya:yb] * ramp[None]; wet[ya:yb] = wv[None]
        if pos - cum < L: pointe = (xr, (ya + yb) / 2.0)
        cum += L
    if not rev.any(): return
    ink = dry[None, None] * (1 - wet[..., None]) + wetc[None, None] * wet[..., None]
    T = 1.0 - rev[..., None] * (1.0 - ink) * 0.96
    top = d1 - p.get('ligne', 0) * t['lh'] / KT + t['pad'] / KT
    rect = (x0 - t['pad'] / KT, top - Ht / KT, x0 - t['pad'] / KT + Wt / KT, top)
    pt = _proj(cam)
    Xs, Ys = _sol(pt, rect)
    _multiplie(dst, T.astype(F32), Xs, Ys, a)
    if pointe is not None and p.get('et', True) and a > 0.5:                 # l'étincelle au bout de la plume invisible
        wx = rect[0] + pointe[0] / KT; wd = rect[3] - pointe[1] / KT
        X, Y = pt(wx, 0.6, wd); s = pt.z * DCAM / (DCAM + wd)
        c = col('#ffd27a' if p.get('lum') != 'blanche' else '#fff0c0')
        fl = 0.75 + 0.25 * math.sin(age * 1.9)
        gfx.glow(dst, float(X), float(Y), p['taille'] * s * 0.9, p['taille'] * s * 0.7, color=tuple(float(v) for v in c), gain=0.55 * fl)
        gfx.glow(dst, float(X), float(Y), p['taille'] * s * 0.25, p['taille'] * s * 0.25, color=(235.0, 250.0, 255.0), gain=0.8 * fl)
        for q in range(4):                                                   # petites paillettes qui retombent derrière la pointe
            k = (age * 0.37 + q * 0.25) % 1.0
            h1 = math.sin((int(age * 0.37 + q * 0.25) * 7 + q) * 12.9898) * 43758.5453; h1 -= math.floor(h1)
            sx, sy = pt(wx - k * p['taille'] * 1.4 - h1 * 2, 0.6 + (1 - k) * 3.0 + h1 * 2, wd + (h1 - 0.5) * 4)
            gfx.glow(dst, float(sx), float(sy), s * 0.6 + 0.8, s * 0.6 + 0.8, color=tuple(float(v) for v in c), gain=0.7 * (1 - k))


# ------------------------------------------------------------------ l'aquarelle qui se peint d'elle-même
KA = 4.0                                     # texels par unité monde pour les aquarelles


class _Aq:
    """feuille d'aquarelle (w x h texels, coordonnées normalisées u à droite, v vers le HAUT de la page) : 4 couches
    (0 fond, 1 formes, 2 détails, 3 traits d'encre) multipliées ; chaque couche a sa carte de temps (quand chaque point se
    peint pendant l'apparition, 0..1)."""

    def __init__(self, w, h, seed):
        self.w, self.h, self.seed = int(w), int(h), seed
        self.T = [np.ones((self.h, self.w, 3), F32) for _ in range(4)]
        self.Tm = [np.full((self.h, self.w), 9.0, F32) for _ in range(4)]
        self.nb = M.bruit(self.w, self.h, seed, base=max(3, self.w // 70), octv=4, tile=False)
        self.ng = M.bruit(self.w, self.h, seed + 1, base=max(10, self.w // 12), octv=3, tile=False)
        self.nt = M.bruit(self.w, self.h, seed + 2, base=3, octv=3, tile=False)
        self.uu, self.vv = np.meshgrid(np.linspace(0, 1, self.w, dtype=F32), np.linspace(1, 0, self.h, dtype=F32))

    def _px(self, pts):
        return np.array([[u * self.w * 16, (1 - v) * self.h * 16] for u, v in pts], np.float64).round().astype(np.int32)

    def poly(self, pts):
        m = np.zeros((self.h, self.w), np.uint8); cv2.fillPoly(m, [self._px(pts)], 255, cv2.LINE_AA, 4)
        return m.astype(F32) / 255.0

    def ell(self, cu, cv, ru, rv, n=48):
        return self.poly([(cu + ru * math.cos(6.2832 * i / n), cv + rv * math.sin(6.2832 * i / n)) for i in range(n)])

    def rect(self, u0, v0, u1, v1):
        return self.poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    def bande(self, v0, v1, f0=0.06, f1=0.06):
        """1 entre v0 et v1, fondu doux au-dessous / au-dessus"""
        return (smoothstep(v0 - f0, v0 + f0, self.vv) * (1 - smoothstep(v1 - f1, v1 + f1, self.vv))).astype(F32)

    def lavis(self, k, m, c, dens=0.5, t=(0.0, 1.0), src=None, flou=1.6, bords=0.32, sombre=0.55):
        """une tache de couleur : bords irréguliers, granulation, pigment accumulé sur le bord (le propre de l'aquarelle)"""
        ms = cv2.GaussianBlur(m, (0, 0), flou * KA * 0.5) if flou else m
        mn = smoothstep(0.30, 0.70, ms + bords * (self.nb - 0.5)).astype(F32)
        if not mn.any(): return
        e = np.clip(mn - cv2.GaussianBlur(mn, (0, 0), 3.0), 0, 1)
        de = np.clip(dens * (0.86 + 0.24 * self.ng) * mn + dens * sombre * 2.2 * e, 0, 0.97)
        pig = col(c) / 255.0
        self.T[k] *= 1.0 - de[..., None] * (1.0 - pig)
        if src is None:
            wsum = mn.sum() + 1e-6; src = (float((mn * self.uu).sum() / wsum), float((mn * self.vv).sum() / wsum))
        dist = np.hypot((self.uu - src[0]) * self.w, (self.vv - src[1]) * self.h)
        dmax = float(dist[mn > 0.05].max()) if (mn > 0.05).any() else 1.0
        tt = t[0] + (t[1] - t[0]) * np.clip(0.72 * dist / max(1.0, dmax) + 0.28 * self.nt, 0, 1)
        self.Tm[k] = np.where(mn > 0.03, np.minimum(self.Tm[k], tt), self.Tm[k]).astype(F32)

    def trait(self, pts, c='#3a2418', larg=0.9, dens=0.85, t=(0.6, 1.0), k=3):
        """trait d'encre (tracé à la plume, de gauche à droite) ; larg en unités monde"""
        m = np.zeros((self.h, self.w), np.uint8)
        cv2.polylines(m, [self._px(self._tremble(pts))], False, 255, max(1, int(round(larg * KA))), cv2.LINE_AA, 4)
        mf = cv2.GaussianBlur(m.astype(F32) / 255.0, (0, 0), 0.6) * (0.78 + 0.3 * self.ng)
        de = np.clip(mf * dens, 0, 0.97)
        self.T[k] *= 1.0 - de[..., None] * (1.0 - col(c) / 255.0)
        us = [q[0] for q in pts]; u0, u1 = min(us), max(us) + 1e-3
        tt = t[0] + (t[1] - t[0]) * np.clip((self.uu - u0) / (u1 - u0), 0, 1)
        self.Tm[k] = np.where(mf > 0.03, np.minimum(self.Tm[k], tt), self.Tm[k]).astype(F32)

    def _tremble(self, pts, amp=0.0022):
        """la main n'est pas une règle : chaque segment est subdivisé et légèrement ondulé"""
        out = [pts[0]]
        self._nt = getattr(self, '_nt', 0) + 1
        for (a, b) in zip(pts[:-1], pts[1:]):
            L = math.hypot((b[0] - a[0]) * self.w, (b[1] - a[1]) * self.h)
            n = max(2, int(L / 14))
            nx, ny = -(b[1] - a[1]) * self.h, (b[0] - a[0]) * self.w
            nl = math.hypot(nx, ny) or 1.0; nx, ny = nx / nl, ny / nl
            for i in range(1, n + 1):
                t = i / n
                o = amp * (math.sin(t * 7.3 + self._nt * 1.7 + a[0] * 31) + 0.5 * math.sin(t * 17.1 + self._nt)) * (1 if i < n else 0)
                out.append((a[0] + (b[0] - a[0]) * t + nx * o * self.h / self.w, a[1] + (b[1] - a[1]) * t + ny * o))
        return out

    def fini(self, bord=True):
        """-> couches compactes (uint8) : seulement celles qui ont reçu de la peinture. bord : les lavis s'arrêtent en
        bords irréguliers avant le bord du rectangle (vignette d'illustration), les traits d'encre non"""
        if bord:
            dist = np.minimum(np.minimum(self.uu * self.w, (1 - self.uu) * self.w), np.minimum(self.vv * self.h, (1 - self.vv) * self.h))
            e = smoothstep(0.0, 0.05 * min(self.w, self.h), dist + (self.nb - 0.5) * 0.08 * min(self.w, self.h))[..., None]
            for k in range(3): self.T[k] = 1.0 - (1.0 - self.T[k]) * e
        out = []
        for k in range(4):
            if (self.Tm[k] < 8).any():
                out.append((np.clip(self.T[k] * 255 + 0.5, 0, 255).astype(np.uint8), np.clip(self.Tm[k] * 200, 0, 255).astype(np.uint8)))
        return out


def _rendu_aq(couches, prog, front=0.14):
    """transmission (h, w, 3) d'une aquarelle à l'avancement prog (0..1+)"""
    T = None
    for (t8, tm8) in couches:
        Tk = t8.astype(F32) / 255.0
        if prog < 1.0 + front:
            tm = tm8.astype(F32) / 200.0
            r = smoothstep(0.0, 1.0, (prog * (1 + front) - tm) / front)
            band = (r * (1 - r) * 4.0)[..., None]
            Tk = 1.0 - r[..., None] * (1.0 - Tk) * (1.0 + 0.22 * band)          # le pigment s'accumule au front mouillé
        T = Tk if T is None else T * Tk
    return np.clip(T, 0, 1) if T is not None else None


def _ciel(A, haut='#7ea4d4', bas='#f2d6a8', v0=0.38, dens=(0.55, 0.40), t=(0.0, 0.5), plein=False):
    m = A.bande(-0.2, 1.2) * (0.45 + 0.55 * A.vv) if plein else A.bande(v0, 1.2, 0.05, 0.02) * smoothstep(v0, 1.0, A.vv)
    A.lavis(0, m, haut, dens[0], t, src=(0.5, 1.0), flou=0.5, bords=0.25)
    A.lavis(0, A.bande(v0 - 0.04, v0 + 0.30, 0.04, 0.12), bas, dens[1], t, src=(0.5, v0 + 0.1), flou=0.5, bords=0.25)


def _nuages(A, r, n=4, v=(0.68, 0.92), c='#f8f0e4', k=1, t=(0.15, 0.55)):
    for i in range(n):
        cu, cv = 0.1 + 0.8 * r.random(), v[0] + (v[1] - v[0]) * r.random()
        m = np.zeros((A.h, A.w), F32)
        for q in range(4): m = np.maximum(m, A.ell(cu + (q - 1.5) * 0.045, cv + 0.012 * math.sin(q * 2.1), 0.05 + 0.02 * r.random(), 0.035))
        A.lavis(k, m, c, 0.25, t)
        A.lavis(k, m * A.bande(cv - 0.08, cv - 0.01, 0.02, 0.02), '#b8b0c4', 0.22, t)


def _ecole(A, k=1, t=(0.25, 0.75), ruine=0.0):
    """l'école FPE (corps central à fronton, deux ailes, fenêtres, drapeaux) ; base en v = 0.30"""
    pierre = '#dccbb0'
    A.lavis(k, A.rect(0.36, 0.30, 0.64, 0.70), pierre, 0.55, t)
    A.lavis(k, A.poly([(0.34, 0.70), (0.66, 0.70), (0.5, 0.82)]), '#9a5a48', 0.6, t)
    for (a, b) in ((0.10, 0.36), (0.64, 0.90)):
        if ruine and a > 0.5: continue
        A.lavis(k, A.rect(a, 0.30, b, 0.60), pierre, 0.48, t)
        A.lavis(k, A.rect(a - 0.01, 0.60, b + 0.01, 0.645), '#8a5040', 0.6, t)
    fen = '#4a5c80'
    for i in range(4):
        for (a, b) in ((0.13, 0.33), (0.67, 0.87)):
            if ruine and a > 0.5: continue
            u = a + (b - a) * (i + 0.5) / 4
            A.lavis(2, A.rect(u - 0.018, 0.40, u + 0.018, 0.52), fen, 0.65, (t[0] + 0.2, t[1] + 0.15))
    for i in range(3):
        u = 0.40 + 0.2 * (i + 0.5) / 3
        A.lavis(2, A.rect(u - 0.02, 0.52, u + 0.02, 0.64), fen, 0.65, (t[0] + 0.2, t[1] + 0.15))
    A.lavis(2, A.poly([(0.47, 0.30), (0.53, 0.30), (0.53, 0.44), (0.5, 0.47), (0.47, 0.44)]), '#5a3424', 0.7, (t[0] + 0.25, t[1] + 0.2))
    for (u, c) in ((0.42, '#c03a30'), (0.58, '#3a5ac0')):
        A.trait([(u, 0.70), (u, 0.92)], '#3a2418', 0.5, 0.9, (t[0] + 0.3, t[1] + 0.2))
        A.lavis(2, A.poly([(u, 0.92), (u + 0.06, 0.90), (u, 0.87)]), c, 0.7, (t[0] + 0.3, t[1] + 0.2))
    tr = (t[0] + 0.35, min(1.0, t[1] + 0.25))
    A.trait([(0.36, 0.30), (0.36, 0.70), (0.64, 0.70), (0.64, 0.30)], larg=0.55, t=tr)
    A.trait([(0.34, 0.70), (0.5, 0.82), (0.66, 0.70)], larg=0.55, t=tr)
    A.trait([(0.10, 0.30), (0.10, 0.60), (0.36, 0.60)], larg=0.5, t=tr)
    if not ruine: A.trait([(0.64, 0.60), (0.90, 0.60), (0.90, 0.30)], larg=0.5, t=tr)


def _sol_herbe(A, c='#8fb06a', v1=0.32, t=(0.05, 0.5)):
    A.lavis(0, A.bande(-0.2, v1, 0.02, 0.03), c, 0.50, t, src=(0.5, 0.0), flou=0.5)
    A.trait([(0.02, v1 - 0.01), (0.98, v1 - 0.01)], '#4a3a24', 0.4, 0.6, (0.5, 0.9))


def _arbre(A, u, v, s=1.0, k=1, t=(0.3, 0.8)):
    A.lavis(k, A.rect(u - 0.008 * s, v, u + 0.008 * s, v + 0.14 * s), '#6a4a30', 0.7, t)
    m = np.maximum(A.ell(u, v + 0.20 * s, 0.07 * s, 0.10 * s), np.maximum(A.ell(u - 0.05 * s, v + 0.15 * s, 0.05 * s, 0.07 * s), A.ell(u + 0.05 * s, v + 0.16 * s, 0.05 * s, 0.07 * s)))
    A.lavis(k, m, '#5a8a3c', 0.6, t)
    A.lavis(2, m * A.bande(v + 0.06 * s, v + 0.17 * s, 0.03, 0.04), '#2c5a2a', 0.45, (t[0] + 0.15, t[1] + 0.1))


def _motif(nom, w, h, graine, cadre):
    A = _Aq(w, h, 1000 + graine * 17 + sum(map(ord, nom)))
    r = rng(graine * 7 + 3)
    if nom == 'ecole':
        _ciel(A); _nuages(A, r, 3); _sol_herbe(A); _ecole(A)
        _arbre(A, 0.075, 0.26, 0.8); _arbre(A, 0.93, 0.26, 0.75)
        A.lavis(1, A.poly([(0.45, 0.30), (0.55, 0.30), (0.62, 0.06), (0.38, 0.06)]), '#c8b490', 0.45, (0.3, 0.7))   # l'allée
        A.trait([(0.45, 0.30), (0.38, 0.06)], larg=0.4, t=(0.7, 1.0)); A.trait([(0.55, 0.30), (0.62, 0.06)], larg=0.4, t=(0.7, 1.0))
    elif nom == 'calme':
        _ciel(A, '#e8b878', '#f8e0b0', 0.36, (0.45, 0.40))
        A.lavis(0, A.ell(0.70, 0.62, 0.07, 0.07 * w / h), '#ffd890', 0.55, (0.1, 0.5))
        A.lavis(1, A.poly([(0, 0.30), (0.2, 0.42), (0.45, 0.36), (0.7, 0.45), (1.0, 0.33), (1.0, 0.25), (0, 0.25)]), '#a8b890', 0.45, (0.2, 0.6))
        _sol_herbe(A, '#9ab868', 0.30); _arbre(A, 0.25, 0.28, 1.4); _nuages(A, r, 2, (0.75, 0.9), '#fff0d8')
        for i in range(3):
            u, v = 0.5 + 0.12 * i, 0.80 + 0.04 * r.random()
            A.trait([(u - 0.02, v + 0.01), (u, v), (u + 0.02, v + 0.012)], larg=0.45, t=(0.7, 0.95))
    elif nom == 'combat':
        A.lavis(0, A.bande(0.2, 1.2, 0.05, 0.02), '#d8603a', 0.55, (0.0, 0.5), src=(0.5, 0.55), flou=0.5)
        A.lavis(0, A.bande(0.6, 1.2, 0.15, 0.02) * (np.abs(A.uu - 0.5) * 2) ** 0.8, '#5a3a7a', 0.6, (0.1, 0.6), src=(0.0, 1.0))
        A.lavis(0, A.bande(-0.2, 0.26, 0.02, 0.04), '#6a5040', 0.6, (0.05, 0.5), src=(0.5, 0.0))
        pts = []
        for i in range(24):
            a = 6.2832 * i / 24; rr = (0.22 if i % 2 == 0 else 0.09) * (0.8 + 0.4 * r.random())
            pts.append((0.5 + rr * math.cos(a) * h / w * 1.3, 0.50 + rr * math.sin(a)))
        A.lavis(1, A.poly(pts), '#f8d880', 0.65, (0.25, 0.7), src=(0.5, 0.5))
        A.lavis(1, A.ell(0.5, 0.5, 0.05, 0.07), '#fff4d0', 0.3, (0.25, 0.5), src=(0.5, 0.5))
        for i in range(7):
            cu, cv = 0.08 + 0.84 * r.random(), 0.30 + 0.5 * r.random()
            A.lavis(1, A.ell(cu, cv, 0.06, 0.05), '#8a7a90', 0.35, (0.3, 0.8))
        for i in range(7):
            a = 6.2832 * (i + 0.3 * r.random()) / 7; d0 = 0.20 + 0.03 * r.random(); d1 = d0 + 0.08 + 0.08 * r.random()
            A.trait([(0.5 + d0 * math.cos(a) * h / w, 0.5 + d0 * math.sin(a)), (0.5 + d1 * math.cos(a) * h / w, 0.5 + d1 * math.sin(a))], larg=0.5, t=(0.6, 0.95))
        for i in range(6):
            cu = 0.1 + 0.8 * r.random(); A.lavis(2, A.poly([(cu, 0.20), (cu + 0.02, 0.24), (cu + 0.035, 0.19)]), '#3a2a24', 0.7, (0.5, 0.9))
        A.trait([(0.2, 0.18), (0.32, 0.14), (0.4, 0.17), (0.55, 0.12)], larg=0.45, t=(0.6, 0.95))
    elif nom == 'chronox':
        A.lavis(0, A.bande(0.15, 1.2, 0.05, 0.02), '#4a3264', 0.65, (0.0, 0.5), src=(0.5, 1.0), flou=0.5)
        A.lavis(0, A.ell(0.5, 0.28, 0.45, 0.16), '#c03a48', 0.5, (0.1, 0.55))
        A.lavis(0, A.bande(-0.2, 0.22, 0.02, 0.04), '#2c2430', 0.65, (0.05, 0.5), src=(0.5, 0.0))
        for (cu, hh, ww, c) in ((0.5, 0.70, 0.11, '#3a1a4a'), (0.38, 0.50, 0.07, '#4a2058'), (0.63, 0.55, 0.08, '#4a2058'), (0.28, 0.32, 0.05, '#5a2a68'), (0.73, 0.36, 0.05, '#5a2a68')):
            m = A.poly([(cu - ww, 0.22), (cu - ww * 0.4, 0.22 + hh * 0.75), (cu, 0.22 + hh), (cu + ww * 0.5, 0.22 + hh * 0.7), (cu + ww, 0.22)])
            A.lavis(1, m, c, 0.82, (0.25, 0.75), src=(cu, 0.22))
            A.lavis(2, m * (A.uu > cu).astype(F32), '#a060c0', 0.30, (0.45, 0.85))
            A.trait([(cu - ww, 0.22), (cu - ww * 0.4, 0.22 + hh * 0.75), (cu, 0.22 + hh), (cu + ww * 0.5, 0.22 + hh * 0.7), (cu + ww, 0.22)], larg=0.5, t=(0.6, 0.95))
        for i in range(8):
            cu, cv = 0.1 + 0.8 * r.random(), 0.45 + 0.45 * r.random()
            A.lavis(2, A.poly([(cu, cv), (cu + 0.015, cv + 0.04), (cu + 0.03, cv)]), '#7a3a90', 0.7, (0.5, 0.9))
        A.trait([(0.15, 0.18), (0.3, 0.2), (0.42, 0.16)], '#c03030', 0.6, 0.8, (0.6, 0.95))
    elif nom == 'reconstruction':
        _ciel(A, '#a8c4e0', '#f4c8a0', 0.36, (0.45, 0.45)); _sol_herbe(A, '#b8a880', 0.30)
        _ecole(A, ruine=1.0)
        for i in range(5):
            u = 0.66 + 0.06 * i; A.trait([(u, 0.30), (u, 0.62)], '#6a4a30', 0.5, 0.85, (0.5, 0.9))
        for v in (0.40, 0.51, 0.62): A.trait([(0.64, v), (0.92, v)], '#6a4a30', 0.5, 0.85, (0.55, 0.95))
        for i in range(9):
            u, v = 0.70 + 0.025 * (i % 4) + 0.012 * (i // 4), 0.30 + 0.022 * (i // 4)
            A.lavis(2, A.rect(u, v, u + 0.022, v + 0.018), '#b0604a', 0.7, (0.5, 0.9))
        A.trait([(0.95, 0.30), (0.95, 0.85), (0.70, 0.85)], '#3a2418', 0.6, 0.85, (0.6, 0.95)); A.trait([(0.82, 0.85), (0.82, 0.72)], larg=0.4, t=(0.7, 1.0))
    elif nom == 'serveur':
        _ciel(A, '#9ab8e0', '#e8eef4', 0.30, (0.45, 0.30), plein=True); _nuages(A, r, 5, (0.12, 0.36), '#ffffff')
        rr = 0.24
        disque = A.ell(0.5, 0.58, rr * h / w, rr)
        from PIL import Image, ImageDraw
        im = Image.new('L', (A.w, A.h), 0); dr = ImageDraw.Draw(im)
        f = _police('Montserrat-Black.ttf', int(A.h * 0.26)); l, tp, rr_, b = f.getbbox('F')
        dr.text((A.w * 0.5 - (rr_ - l) / 2 - l, A.h * 0.42 - (b - tp) / 2 - tp), 'F', 255, font=f)
        lettre = cv2.GaussianBlur(np.asarray(im, F32) / 255.0, (0, 0), 1.0)
        A.lavis(1, disque * (1 - lettre), '#5865f2', 0.75, (0.25, 0.75), src=(0.5, 0.58), flou=0.6, bords=0.15)
        A.trait([(0.5 + rr * h / w * math.cos(a), 0.58 + rr * math.sin(a)) for a in np.linspace(0, 6.2832, 60)], larg=0.5, t=(0.6, 0.95))
    elif nom == 'souvenirs':
        A.lavis(0, A.bande(-0.2, 1.2), '#f0dcc0', 0.25, (0.0, 0.4), src=(0.5, 0.5), flou=0.5)
        cs = ['#9ab8e0', '#a8c890', '#f0b890', '#c0a8d8', '#e8d090', '#a8d0d0']
        for i in range(6):
            cu, cv = 0.18 + 0.32 * (i % 3), 0.70 - 0.40 * (i // 3) + 0.03 * (r.random() - 0.5)
            ru, rv = 0.13, 0.15
            A.lavis(1, A.rect(cu - ru, cv - rv, cu + ru, cv + rv), cs[i], 0.50, (0.15 + 0.1 * i, 0.55 + 0.07 * i), src=(cu, cv))
            A.trait([(cu - ru, cv - rv), (cu + ru, cv - rv), (cu + ru, cv + rv), (cu - ru, cv + rv), (cu - ru, cv - rv)], larg=0.45, t=(0.5 + 0.06 * i, 0.7 + 0.05 * i))
    elif nom == 'nuit':
        A.lavis(0, A.bande(0.25, 1.2, 0.05, 0.02), '#2a3a6a', 0.75, (0.0, 0.55), src=(0.5, 1.0), flou=0.5)
        A.lavis(0, A.bande(-0.2, 0.28, 0.02, 0.04), '#3a4a3a', 0.6, (0.05, 0.5), src=(0.5, 0.0))
        m = np.zeros((A.h, A.w), F32)
        for i in range(40): m = np.maximum(m, A.ell(r.random(), 0.35 + 0.65 * r.random(), 0.004, 0.006))
        A.T[0] = 1 - (1 - A.T[0]) * (1 - 0.9 * cv2.GaussianBlur(m, (0, 0), 0.6))[..., None]           # étoiles : papier épargné
        lune = A.ell(0.78, 0.80, 0.05 * h / w, 0.05); A.T[0] = 1 - (1 - A.T[0]) * (1 - lune)[..., None]
    elif nom == 'ciel':
        _ciel(A, '#8ab0dc', '#eef0f0', 0.0, (0.5, 0.3), plein=True); _nuages(A, r, 6, (0.2, 0.9), '#ffffff')
    if cadre:
        e = 0.025; ew = e * h / w
        A.trait([(ew, e), (1 - ew, e), (1 - ew, 1 - e), (ew, 1 - e), (ew, e)], '#3a2418', 0.55, 0.85, (0.75, 1.0))
        e2 = 0.045; ew2 = e2 * h / w
        A.trait([(ew2, e2), (1 - ew2, e2), (1 - ew2, 1 - e2), (ew2, 1 - e2), (ew2, e2)], '#3a2418', 0.3, 0.6, (0.8, 1.0))
    return A.fini()


MOTIFS = ('ecole', 'calme', 'combat', 'chronox', 'reconstruction', 'serveur', 'souvenirs', 'nuit', 'ciel', 'vide')


def fx_aquarelle(dst, cam, age, dur, seed, p):
    x0, d0, x1, d1 = p['rect']
    w, h = max(8, int((x1 - x0) * KA)), max(8, int((d1 - d0) * KA))
    couches = _memo(('aq', p['motif'], w, h, p.get('graine', 1), bool(p.get('cadre'))), lambda: _motif(p['motif'], w, h, p.get('graine', 1), p.get('cadre')))
    if not couches: return
    a = _fondu(age, dur, p) * float(p.get('force', 1.0))
    if a <= 0.003: return
    prog = age / max(1.0, float(p['duree']))
    if prog <= 0: return
    if prog >= 1.2:
        T = _memo(('aqf', p['motif'], w, h, p.get('graine', 1), bool(p.get('cadre'))), lambda: _rendu_aq(couches, 2.0))
    else:
        T = _rendu_aq(couches, prog)
    pt = _proj(cam)
    _multiplie(dst, T, *_sol(pt, p['rect']), a=a)


# ------------------------------------------------------------------ un perso peint à l'aquarelle (son sprite), à plat sur la page
KP = 8                                       # texels de texture par pixel de planche


def _portrait_tex(cle, image, k, regarde, lumineux):
    from . import sprites
    sh = sprites.sheet(cle)
    an = sh.anim(image if image else sh.cat.stand_id)
    gk = an['frames'][max(0, min(int(k), len(an['frames']) - 1))]
    fr = sh.frame(gk, an['faces'])
    rgba = fr.rgba[:, ::-1] if regarde == 'G' else fr.rgba                       # (les images sont rangées tournées vers la droite)
    pad = 6
    rgba = cv2.copyMakeBorder(np.ascontiguousarray(rgba), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    h0, w0 = rgba.shape[:2]
    big = cv2.resize(rgba, (w0 * KP, h0 * KP), interpolation=cv2.INTER_NEAREST)
    al = big[..., 3].astype(F32) / 255.0
    rgb = big[..., 2::-1].astype(F32) / 255.0                                        # RGB -> BGR
    lum_ = rgb.mean(2)
    trait = ((lum_ < 0.22) & (al > 0.5)).astype(F32)
    A = _Aq(w0 * KP, h0 * KP, 500 + sum(map(ord, cle)))
    if lumineux:                                                                      # silhouette de lumière (souvenir)
        m = cv2.GaussianBlur(al, (0, 0), KP * 0.9)
        A.lavis(1, m, '#f0c860', 0.45, (0.1, 0.8), src=(0.5, 0.0), flou=0, bords=0.15, sombre=0.2)
    else:
        prem = cv2.GaussianBlur(rgb * al[..., None], (0, 0), KP * 0.28); asf = cv2.GaussianBlur(al, (0, 0), KP * 0.28)
        cc = prem / np.maximum(asf, 1e-3)[..., None]                                  # (le dessin du sprite reste lisible)
        pig = 1.0 - (1.0 - cc) * 0.92                                                 # couleurs transparentes
        mn = smoothstep(0.25, 0.65, asf + 0.25 * (A.nb - 0.5))
        e = np.clip(mn - cv2.GaussianBlur(mn, (0, 0), 3.0), 0, 1)
        de = np.clip((0.78 + 0.3 * A.ng) * mn + 0.9 * e, 0, 0.96)
        A.T[1] = 1.0 - de[..., None] * (1.0 - pig)
        halo = cv2.GaussianBlur(cv2.dilate(al, np.ones((KP * 3, KP * 3), np.uint8)), (0, 0), KP * 1.6)
        moy = (rgb * al[..., None]).sum((0, 1)) / max(1.0, al.sum())
        A.T[0] = 1.0 - (halo * 0.16)[..., None] * (1.0 - (1.0 - (1.0 - moy) * 0.8))[None, None]
        ti = cv2.GaussianBlur(trait, (0, 0), KP * 0.16) * (0.72 + 0.32 * A.ng)
        A.T[3] = 1.0 - np.clip(ti * 0.95, 0, 0.95)[..., None] * (1.0 - col('#2a1a12') / 255.0)
        tt = np.clip(0.10 + 0.55 * A.vv + 0.30 * A.nt, 0, 1)                         # des pieds vers la tête
        A.Tm[0] = np.where(halo > 0.01, tt * 0.8, 9).astype(F32); A.Tm[1] = np.where(mn > 0.02, tt, 9).astype(F32)
        A.Tm[3] = np.where(ti > 0.02, np.clip(tt + 0.15, 0, 1), 9).astype(F32)
    res = cv2.GaussianBlur(al, (0, 0), KP * 0.35)                                     # réserve : le papier est « épargné » sous le perso
    res_t = np.where(res > 0.02, np.clip(0.10 + 0.55 * A.vv + 0.30 * A.nt, 0, 1), 9).astype(F32)
    reserve = (np.clip(res * 255 + 0.5, 0, 255).astype(np.uint8), np.clip(res_t * 200, 0, 255).astype(np.uint8))
    return (A.fini(bord=False), (w0 * sh.scale, h0 * sh.scale), (fr.ax + pad) / w0 if regarde != 'G' else 1 - (fr.ax + pad) / w0,
            pad / h0, reserve)


def fx_portrait(dst, cam, age, dur, seed, p):
    key = ('pt', p['cle'], p.get('image'), p.get('k', 0), p.get('regarde', 'D'), bool(p.get('lumineux')))
    couches, (wu, hu), ax, ay, reserve = _memo(key, lambda: _portrait_tex(p['cle'], p.get('image'), p.get('k', 0), p.get('regarde', 'D'), p.get('lumineux')))
    a = _fondu(age, dur, p)
    if a <= 0.003: return
    prog = age / max(1.0, float(p['duree']))
    if prog <= 0: return
    T = _memo(key + ('f',), lambda: _rendu_aq(couches, 2.0)) if prog >= 1.2 else _rendu_aq(couches, prog)
    x, dp = p['pos']
    sc = float(p['hauteur']) / (hu * (1 - 2 * ay))                                  # hauteur du perso peint (sans la marge)
    w_, h_ = wu * sc, hu * sc
    rect = (x - ax * w_, dp - ay * h_, x - ax * w_ + w_, dp - ay * h_ + h_)
    pt = _proj(cam)
    Xs, Ys = _sol(pt, rect)
    if p.get('reserve', True) and not p.get('lumineux'):
        _reserve(dst, reserve, prog, Xs, Ys, _papier_eclaire(p.get('lum', 'sombre'), x, dp + h_ * 0.3), 0.94 * a)
    _multiplie(dst, T, Xs, Ys, a=a)
    if p.get('lumineux'):
        X, Y = pt(x, 0.0, dp + h_ * 0.4)
        gfx.glow(dst, float(X), float(Y), w_ * pt.z * 0.9, h_ * pt.z * 0.6, color=tuple(float(v) for v in col('#ffe8b0')), gain=0.35 * a * min(1.0, prog))


def _papier_eclaire(lum, x, dp):
    """couleur (BGR 0..255) du papier nu, éclairé, au point (x, dp) d'une page"""
    cle = _cle(lum)
    I = _eclairage(np.array([[float(x)]], F32), np.array([[float(dp)]], F32), cle, np.array([[True]]))[0, 0]
    return col('#fbf7ee' if cle == 'blanche' else PAPIER) * 0.97 * I


def _reserve(dst, reserve, prog, Xs, Ys, P, k):
    """rend au papier sa couleur sous la silhouette (comme une réserve en aquarelle) : le portrait reste lisible même posé sur
    une illustration sombre"""
    m8, t8 = reserve
    m = m8.astype(F32) / 255.0
    if prog < 1.14:
        r = smoothstep(0.0, 1.0, (prog * 1.14 - t8.astype(F32) / 200.0) / 0.14)
        m = m * r
    xa, xb, ya, yb = _bbox(Xs, Ys)
    if xb - xa < 2 or yb - ya < 2: return
    w = _warp(m.astype(F32), Xs, Ys, xa, xb, ya, yb, 0.0)
    roi = dst[ya:yb, xa:xb].astype(F32)
    roi += (np.asarray(P, F32)[None, None] - roi) * (w * k)[..., None]
    dst[ya:yb, xa:xb] = np.clip(roi + 0.5, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ la couverture qui s'ouvre / se ferme ; la page qui tourne
def _tex_livre(quoi, cle):
    """textures (BGRA prémultiplié float) des faces mobiles, éclairées comme le sol à leur place d'arrivée"""
    def fab():
        if quoi == 'plat':                                                          # dessus du livre fermé (x 0..246)
            T = Toile(-6.0, CX1, CD0, CD1, 3.0)
            T.rect(-6.0, CD0, 5.0, CD1, '#3a120c')
            for q in range(5): T.rect(-6.0, CD0 + 20 + q * 38, 5.0, CD0 + 23 + q * 38, '#7a2c20', 0.9)
            _couverture(T, 0.0, CX1, CD0, CD1, True); T.rect(5.5, CD0 + 2, 7.5, CD1 - 2, '#000000', 0.30)
            _eclaire_toile(T, cle, 'ferme')
        elif quoi == 'gauche':                                                      # intérieur : page de gauche + bord du plat
            T = Toile(-CX1, 0.0, CD0, CD1, 3.0)
            _couverture(T, -CX1, 0.0, CD0, CD1, False); _tranches(T, -1); _papier(T, -1, seed=4, blanche=cle == 'blanche')
            _eclaire_toile(T, cle, 'ouvert')
        elif quoi == 'recto':                                                       # une feuille, côté droit (x 0..232)
            T = Toile(0.0, PX1, PD0, PD1, 3.0); _papier(T, 1, seed=6, blanche=cle == 'blanche'); _eclaire_toile(T, cle, 'ouvert')
        else:                                                                       # la même feuille, côté gauche
            T = Toile(-PX1, 0.0, PD0, PD1, 3.0); _papier(T, -1, seed=4, blanche=cle == 'blanche'); _eclaire_toile(T, cle, 'ouvert')
        T.im[..., 3] = np.maximum(T.im[..., 3], 0.0)
        return T.im.astype(F32)
    return _memo(('livre', quoi, cle), fab, 64)


def _lambert(n, P):
    """facteur de lumière d'une face de normale n au point P, relatif à la même face posée à plat (n = (0, 1, 0))"""
    bx, bd, bh = BOUGIE
    L = np.array([bx - P[0], bh - P[1], bd - P[2]]); L /= np.linalg.norm(L) + 1e-6
    L0 = np.array([bx - P[0], bh, bd - P[2]]); L0 /= np.linalg.norm(L0) + 1e-6
    return float(np.clip(0.32 + 0.68 * max(0.0, float(np.dot(n, L))) / max(0.25, L0[1]), 0.28, 1.25))


def _ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def fx_volet(dst, cam, age, dur, seed, p):
    """la couverture (et la moitié gauche du bloc de pages) pivote autour du dos : angle 0 = fermé (posée à droite, le plat
    dessus), pi = ouvert (posée à gauche, la page dessus). L'épaisseur glisse d'un côté à l'autre du pivot pour que les deux
    positions de repos tombent exactement sur le décor peint ('ferme' / 'ouvert')."""
    n = max(1.0, float(p['duree']))
    u = _ease(age / n) if p['sens'] > 0 else 1.0 - _ease(age / n)
    th = math.pi * u
    cle = p.get('lum', 'sombre')
    pt = _proj(cam)
    c, s = math.cos(th), math.sin(th)
    Wc = CX1; ep = EP + 3.0
    nrm = np.array([-s, c])                                                          # normale du plat (côté extérieur)
    o = ep * th / math.pi
    A0 = nrm * o                                                                     # plan extérieur (le cuir) au dos
    B0 = A0 - nrm * ep                                                               # plan intérieur (la page) au dos
    dv = np.array([c, s])
    A1, B1 = A0 + dv * Wc, B0 + dv * Wc
    C = np.array(pt.cam[:2])
    mid = 0.5 * (A0 + A1)
    k_ext = _lambert(np.array([nrm[0], nrm[1], 0.0]), (mid[0], mid[1], 60.0))
    k_int = _lambert(np.array([-nrm[0], -nrm[1], 0.0]), (mid[0], mid[1], 60.0))
    if float(np.dot(nrm, C - mid)) > 0:                                             # on voit le cuir
        tex = _tex_livre('plat', cle)                                               # texture x -6..246 (le dos à x = 0)
        uu = np.array([-6.0, Wc, Wc, -6.0])
        P0 = A0[None] + dv[None] * uu[:, None]
        Xs, Ys = pt(P0[:, 0], P0[:, 1], np.array([CD1, CD1, CD0, CD0]))
        _par_dessus(dst, tex, Xs, Ys, k_ext)
    else:                                                                            # on voit la page de gauche
        tex = _tex_livre('gauche', cle)                                             # texture x -246..0 : x = -u est à u du dos
        uu = np.array([Wc, 0.0, 0.0, Wc])
        P0 = B0[None] + dv[None] * uu[:, None]
        Xs, Ys = pt(P0[:, 0], P0[:, 1], np.array([CD1, CD1, CD0, CD0]))
        _par_dessus(dst, tex, Xs, Ys, k_int)
    if float(np.dot(dv, C - A1)) > 0 and abs(c) > 0.04:                              # la tranche (côté opposé au dos)
        tr = _memo(('tranche', cle), lambda: _tranche_tex(cle), 8)
        Xs, Ys = pt(np.array([A1[0], B1[0], B1[0], A1[0]]), np.array([A1[1], B1[1], B1[1], A1[1]]), np.array([CD1, CD1, CD0, CD0]))
        _par_dessus(dst, tr, Xs, Ys, _lambert(np.array([c, s, 0.0]), (A1[0], A1[1], 60.0)))
    # le chant avant (plan d = CD0, face à la caméra) : bloc de pages crème, cuir du plat sur le côté extérieur
    kk = 0.62 if cle == 'sombre' else 0.9
    Q = [A0, A1, B1, B0]
    Xs, Ys = pt(np.array([q[0] for q in Q]), np.array([q[1] for q in Q]), CD0)
    xa, xb, ya, yb = _bbox(Xs, Ys)
    if xb - xa > 1 and yb - ya > 1:
        m = np.zeros((yb - ya, xb - xa), np.uint8)
        cv2.fillPoly(m, [np.round((np.stack([Xs, Ys], 1) - [xa, ya]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        gfx.blend_mask(dst, m, tuple(float(v) * kk for v in col('#d8cbb0')), xa, ya, 1.0)
        Q2 = [A0, A1, A1 - nrm * 3.2, A0 - nrm * 3.2]                                # épaisseur du cuir
        Xs, Ys = pt(np.array([q[0] for q in Q2]), np.array([q[1] for q in Q2]), CD0 - 0.1)
        xa, xb, ya, yb = _bbox(Xs, Ys)
        if xb - xa > 1 and yb - ya > 1:
            m = np.zeros((yb - ya, xb - xa), np.uint8)
            cv2.fillPoly(m, [np.round((np.stack([Xs, Ys], 1) - [xa, ya]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            gfx.blend_mask(dst, m, tuple(float(v) * kk for v in col('#4a1810')), xa, ya, 1.0)


def _tranche_tex(cle):
    T = Toile(0, 40, CD0, CD1, 3.0)
    _rayures(T, 0, CD0, 40, CD1, '#e6dabe', 0.8)
    T.rect(0, CD0, 40, CD1, '#000000', 0.0)
    im = T.im.copy()
    k = 0.75 if cle == 'sombre' else 1.05
    im[..., :3] *= k
    # la texture est posée en largeur sur l'épaisseur : on la transpose (feuilles parallèles au dos)
    return np.ascontiguousarray(np.transpose(im, (1, 0, 2))[:, ::-1])


def fx_page(dst, cam, age, dur, seed, p):
    """une feuille se soulève du côté droit, s'enroule et se pose à gauche (sens > 0) ; sens < 0 : de gauche à droite"""
    n = max(1.0, float(p['duree']))
    t = min(1.0, max(0.0, age / n))
    cle = p.get('lum', 'sombre')
    sens = 1 if p['sens'] > 0 else -1
    N = 22; lag = 0.42; Wp = PX1
    us = np.linspace(0, Wp, N + 1)
    phi = math.pi * np.array([_ease(t * (1 + lag) - lag * (u / Wp)) for u in us])
    if sens < 0: phi = math.pi - phi
    xs = np.zeros(N + 1); ys = np.zeros(N + 1)
    for i in range(N):
        a = 0.5 * (phi[i] + phi[i + 1]); du = us[i + 1] - us[i]
        xs[i + 1] = xs[i] + math.cos(a) * du; ys[i + 1] = ys[i] + math.sin(a) * du
    # les 6 premières images, la feuille apparaît en fondu pendant que ce qui était peint sur sa page s'efface : pas de saut
    ag = min(1.0, (age + 1.0) / 7.0)
    dst0 = dst
    if ag < 0.999: dst = dst0.copy()
    pt = _proj(cam)
    # ombre portée de la feuille soulevée sur les pages
    lev = float(np.mean(np.sin(phi)))
    if lev > 0.02:
        cote = 1 if np.mean(xs) > 0 else -1
        xe = float(np.max(np.abs(xs))) + 10
        g = np.linspace(1, 0, 64, dtype=F32) ** 1.6
        sh = np.ones((8, 64, 3), F32) * (1 - 0.30 * lev * g)[None, :, None]
        rect = (0.0, PD0, cote * xe, PD1) if cote > 0 else (-xe, PD0, 0.0, PD1)
        if cote < 0: sh = sh[:, ::-1]
        _multiplie(dst, sh, *_sol(pt, rect))
    recto, verso = _tex_livre('recto', cle), _tex_livre('verso', cle)
    C = np.array(pt.cam)
    segs = []
    for i in range(N):
        mx_, my_ = 0.5 * (xs[i] + xs[i + 1]), 0.5 * (ys[i] + ys[i + 1])
        segs.append((-math.hypot(C[0] - mx_, C[1] - my_, ), i))
    segs.sort()
    for _, i in segs:
        a = 0.5 * (phi[i] + phi[i + 1])
        nrm = np.array([-math.sin(a), math.cos(a), 0.0])
        if sens < 0: nrm = -nrm
        mid = (0.5 * (xs[i] + xs[i + 1]), 0.5 * (ys[i] + ys[i + 1]), (PD0 + PD1) / 2)
        vis_r = float(np.dot(nrm, C - np.array(mid))) > 0
        face = recto if (vis_r == (sens > 0)) else verso
        hh, ww = face.shape[:2]
        e0 = 0.0 if i == 0 else 0.9; e1 = 0.0 if i == N - 1 else 0.9          # bandes qui se chevauchent : pas de couture
        u0, u1 = us[i] - e0, us[i + 1] + e1
        dx_, dy_ = (xs[i + 1] - xs[i]) / (us[i + 1] - us[i]), (ys[i + 1] - ys[i]) / (us[i + 1] - us[i])
        xa_, ya_ = xs[i] - dx_ * e0, ys[i] - dy_ * e0
        xb_, yb_ = xs[i + 1] + dx_ * e1, ys[i + 1] + dy_ * e1
        if face is recto:
            ca, cb = int(round(u0 / PX1 * ww)), int(round(u1 / PX1 * ww))
            sub = face[:, max(0, ca):min(ww, cb)]
        else:
            ca, cb = int(round((1 - u1 / PX1) * ww)), int(round((1 - u0 / PX1) * ww))
            sub = face[:, max(0, ca):min(ww, cb)][:, ::-1]
        if sub.shape[1] < 2: continue
        sg = 1.0 if vis_r else -1.0                                       # éclairage interpolé d'un bord de bande à l'autre (pas de facettes)
        kv = []
        for ph in (phi[i], phi[i + 1]):
            nv = np.array([-math.sin(ph), math.cos(ph), 0.0]) * (1 if sens > 0 else -1) * sg
            kv.append(_lambert(nv, (xs[i], ys[i], (PD0 + PD1) / 2)))
        sub = sub.copy(); sub[..., :3] *= np.linspace(kv[0], kv[1], sub.shape[1], dtype=F32)[None, :, None]
        Xs, Ys = pt(np.array([xa_, xb_, xb_, xa_]), np.array([ya_, yb_, yb_, ya_]), np.array([PD1, PD1, PD0, PD0]))
        _par_dessus(dst, sub, Xs, Ys)
    if dst is not dst0:
        dst0[:] = np.clip(dst0.astype(F32) * (1.0 - ag) + dst.astype(F32) * ag + 0.5, 0, 255).astype(np.uint8)


_fx.FX.update(livre_encre=fx_encre, livre_aquarelle=fx_aquarelle, livre_portrait=fx_portrait, livre_volet=fx_volet, livre_page=fx_page)


# ================================================================== API DES SCÈNES
def _lum_de(D):
    v = str(getattr(D, 'bg', {}).get('variant', ''))
    return 'blanche' if '.blanche.' in v else 'sombre'


def etat(D, etat_):
    """change l'état du livre SANS animation, en gardant la lumière ('ferme', 'ouvert', 'demi')"""
    b = getattr(D, 'bg', None)
    if not (isinstance(b, dict) and str(b.get('variant', '')).startswith('r2.livre.')):
        decor2.pose(D, 'livre', None, etat_); return
    lum = decor2.parse(b['variant'])[1]
    b['variant'] = f'r2.livre.{lum}.{etat_}'


def _plus_tard(D, n, fn):
    """exécute fn() dans n images (n = 0 : tout de suite)"""
    n = int(round(n))
    if n <= 0: fn(); return

    def run():
        if n - 1 > 0: yield n - 1
        fn()
    D.go(run())


def encre(D, texte, page='d', ligne=0, debut=0, duree=None, taille=8.0, couleur='#2b1a10', align='gauche', inter=1.5,
          rect=None, marge=12.0, police=None, fo=14, etincelle=True):
    """l'ENCRE S'ÉCRIT SEULE sur la page : lettre après lettre (de gauche à droite, ligne après ligne, coupure automatique),
    l'encre fraîche bleu-noir sèche en brun sépia, une petite étincelle dorée suit la pointe de la plume invisible.
    page 'd' | 'g' | 'double' (ou rect=(x0, d0, x1, d1) au sol) ; ligne = n° de ligne où commencer (sous un texte déjà
    écrit) ; debut = images avant de commencer ; duree = images pour tout écrire (défaut : 2 images par lettre) ;
    taille = hauteur des majuscules (unités monde ; 8 ≈ lisible en plongée, 5 pour un gros plan) ; align 'gauche' |
    'centre' | 'droite' ; marge (unités) autour du texte quand rect n'est pas donné. L'écriture reste jusqu'à efface(D, e).
    -> l'effet (dict)"""
    if rect is None:
        x0, d0, x1, d1 = PAGE[page]; r = (x0 + marge, d0 + marge, x1 - marge, d1 - marge)
    else:
        r = rect
    p = dict(texte=str(texte), rect=tuple(float(v) for v in r), ligne=float(ligne), taille=float(taille), couleur=couleur, align=align,
             inter=float(inter), police=police, duree=float(duree if duree is not None else max(12, 2 * len(str(texte)))), fo=fo,
             et=bool(etincelle), lum=_lum_de(D))
    return D.fx('livre_encre', dur=10 ** 7, layer='under', delay=int(debut), **p)


def aquarelle(D, motif, page='d', debut=0, duree=54, rect=None, marge=8.0, cadre=False, graine=1, force=1.0, fo=14):
    """une ILLUSTRATION À L'AQUARELLE se peint d'elle-même sur la page : les lavis s'étalent depuis leur point de départ (fond,
    puis formes, détails, enfin les traits d'encre), le pigment s'accumule au front mouillé, le grain du papier reste visible.
    motif : 'ecole' (l'école FPE), 'calme' (soir tranquille), 'combat' (explosion, ciel en feu), 'chronox' (cristaux
    sombres menaçants), 'reconstruction' (l'école en chantier), 'serveur' (l'icône du serveur dans le ciel), 'souvenirs'
    (6 cadres colorés : y poser des portraits), 'nuit', 'ciel', 'vide'. page 'd' | 'g' | 'double' (ou rect) ; marge en
    unités ; cadre=True : filet d'encre autour. Reste jusqu'à efface(D, e). -> l'effet"""
    x0, d0, x1, d1 = rect or PAGE[page]
    if rect is None: x0, d0, x1, d1 = x0 + marge, d0 + marge, x1 - marge, d1 - marge
    p = dict(motif=motif, rect=(float(x0), float(d0), float(x1), float(d1)), duree=float(duree), cadre=bool(cadre), graine=int(graine),
             force=float(force), fo=fo)
    return D.fx('livre_aquarelle', dur=10 ** 7, layer='under', delay=int(debut), **p)


def portrait(D, cle, image=None, x=120.0, d=20.0, hauteur=None, regarde='D', k=0, debut=0, duree=40, lumineux=False, reserve=True,
             fo=14):
    """un PERSO PEINT À L'AQUARELLE à plat sur la page, d'après son sprite (cle = clé de planche : 'evan', 'ashura'…, image =
    animation / pose du catalogue ou id brut, k = n° d'image dans l'animation ; défaut : sa meilleure pose de dialogue).
    (x, d) = ses pieds sur la page ; hauteur = taille du perso peint en unités (défaut 1,3 × sa taille réelle) ; regarde
    'D' | 'G'. Il se peint des pieds vers la tête (lavis, puis le trait d'encre du contour). lumineux=True : silhouette
    de lumière dorée (souvenir). reserve=True : le papier est rendu blanc sous la silhouette avant de peindre (le perso reste
    lisible posé sur une illustration sombre). Reste jusqu'à efface(D, e). -> l'effet"""
    if hauteur is None:
        from . import sprites
        hauteur = sprites.sheet(cle).stand_h * 1.3
    p = dict(cle=cle, image=image, k=int(k), pos=(float(x), float(d)), hauteur=float(hauteur), regarde='G' if str(regarde).upper().startswith('G') else 'D',
             duree=float(duree), lumineux=bool(lumineux), reserve=bool(reserve), fo=fo, lum=_lum_de(D))
    return D.fx('livre_portrait', dur=10 ** 7, layer='under', delay=int(debut), **p)


def efface(D, e, n=14):
    """fait disparaître en n images un effet d'encre / d'aquarelle / de portrait (fondu)"""
    if e is None: return
    D.fx_set(e, fo=max(1, int(n)))
    D.stop_fx(e, fade=max(1, int(n)))


_PAGE_FX = ('livre_encre', 'livre_aquarelle', 'livre_portrait')


def _effets_page(D, cote=None):
    """effets posés sur les pages (encre, aquarelle, portraits) ; cote -1 : page de gauche, +1 : de droite, None : toutes"""
    out = []
    f = getattr(D, 'f', 0)
    for e in list(getattr(D, 'fxs', ())):
        if e.get('kind') not in _PAGE_FX: continue
        if e.get('t0', 0) > f: continue          # pas encore commencé (posé pour plus tard, ex. debut = duree d'un tourne) : on le garde
        p = e['p']
        xm = p['pos'][0] if 'pos' in p else 0.5 * (p['rect'][0] + p['rect'][2])
        if cote is None or (xm > 0) == (cote > 0): out.append(e)
    return out


def efface_tout(D, n=10, cote=None):
    """efface en n images tout ce qui est écrit / peint sur les pages (cote -1 : page de gauche, +1 : de droite)"""
    for e in _effets_page(D, cote): efface(D, e, n)


def ouvre(D, duree=44, debut=0):
    """la COUVERTURE S'OUVRE (pivote autour du dos de droite à gauche) ; le décor doit être 'ferme' : il passe à 'demi' au
    début du mouvement puis à 'ouvert' à la fin. -> l'effet"""
    e = D.fx('livre_volet', dur=int(duree) + 3, layer='under', delay=int(debut), sens=1, duree=float(duree), lum=_lum_de(D))
    _plus_tard(D, debut, lambda: etat(D, 'demi'))
    _plus_tard(D, int(debut) + int(duree), lambda: etat(D, 'ouvert'))
    return e


def ferme(D, duree=44, debut=0):
    """le LIVRE SE REFERME (la couverture revient de gauche à droite) : 'ouvert' -> 'demi' -> 'ferme'. -> l'effet"""
    e = D.fx('livre_volet', dur=int(duree) + 3, layer='under', delay=int(debut), sens=-1, duree=float(duree), lum=_lum_de(D))
    _plus_tard(D, debut, lambda: (efface_tout(D, 4, -1), etat(D, 'demi')))           # la page de gauche part avec la couverture
    _plus_tard(D, int(debut) + int(duree), lambda: (efface_tout(D, 1), etat(D, 'ferme')))   # le reste disparaît sous le plat
    return e


def tourne(D, duree=34, debut=0, sens='avant', vide=True):
    """une PAGE SE TOURNE (feuille qui se soulève, s'enroule, se pose) ; sens 'avant' : de droite à gauche, 'arriere' : de
    gauche à droite. Le décor reste 'ouvert'. Ce qui est écrit / peint sur la page qui part s'efface tout seul au moment
    où elle se soulève, et ce qui était sur la page d'en face disparaît sous la feuille quand elle s'y pose (vide=False pour
    l'empêcher) ; poser les nouvelles images dans le même appel avec debut = duree (ou après). -> l'effet"""
    s = -1 if str(sens).startswith('arr') else 1
    if vide:
        _plus_tard(D, debut, lambda: efface_tout(D, 6, s))
        _plus_tard(D, int(debut) + max(1, int(duree) - 2), lambda: efface_tout(D, 1, -s))    # recouvert par la feuille posée
    return D.fx('livre_page', dur=int(duree) + 1, layer='under', delay=int(debut), sens=s, duree=float(duree), lum=_lum_de(D))
