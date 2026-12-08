"""Lieu « poppy » du film 2 (décor r2) : le HALL D'UNE USINE DE JOUETS colorée (s03 « Le pire partenariat de l'histoire »).
Joyeux mais inquiétant : tout est pastel, néons rose et bleu, ballons, fanions… mais les néons grésillent, les peluches géantes
ont des yeux-boutons qui pendent et des sourires cousus trop larges, il y a des ombres partout. Tout est peint par le code
(aucune image importée). Les mascottes sont des PELUCHES ORIGINALES inventées ici (aucun personnage de jeu existant).

De gauche à droite (x, unités monde ; perso debout ≈ 33 ; sol y = 0 ; plafond y = 300 ; mur du fond d = 460) :
  x -1000      ENTRÉE : grande porte cintrée dans le mur du fond (portes à hublots, arche de ballons, ampoules qui chassent,
               néon « BIENVENUE ! » au-dessus) ; c'est là que Luna et Ink arrivent (#0-3)
  x -560       mascotte OURSON (ours en peluche miel assis sur une boîte cadeau, un œil-bouton qui pend au bout d'un fil)
  x -200       grande enseigne « LA FABRIQUE À CÂLINS » (néons rose et bleu, ampoules) ; machine « EMBALLAGE » sur le tapis du fond
  x  150       mascotte DINO (dinosaure en peluche menthe, crête rose, sourire cousu à dents de feutre, yeux qui louchent)
  x  420       machine « REMBOURRAGE » (trémie pleine de rembourrage) ; horloge-jouet arrêtée au-dessus
  x  640       mascotte MOUTON-NUAGE (laine blanche et bleue, un œil cousu en croix) ; néon « JOUETS »
  x  640..820  ESCALIER (vu de profil) qui monte au balcon : y = 0,533·(x − 640)
  x  840..1200 BALCON DU VOCAL (plancher y = 96) : cabine insonorisée, écran « VOCAL GÉNÉRAL » (avatars, anneau vert de
               celui qui parle), enceintes, néon vert « VOCAL », micro sur pied (x 880), ballons aux deux bouts
Tapis roulants (ils défilent) : tapis du fond d = 360 (plateau y = 40, vers la droite), tapis du milieu d = 220 (plateau
y = 30, vers la gauche), chargés de cartons, de peluches, de balles ; portique « CONTRÔLE » sur le tapis du milieu (x = -560).
Grue (poutre d = 280, y ≈ 280) : une caisse suspendue (x = -760) et une étoile en peluche pendue au crochet (x = 330) qui se
balancent (et s'agitent aux chocs). Caisses et palettes d 110..150, coursive le long du mur du fond (y = 160), fanions,
lampes d'usine, poutres, fenêtres hautes (elles peuvent éclater).
Lumières : normal (hall éclairé, néons et spots colorés sur les mascottes ; défaut) ; inquietant (lampes presque toutes
éteintes, néons qui grésillent fort, lettres mortes, yeux des peluches qui luisent, gyrophares rouges, brume sombre).
État : normal.
PERSOS SUR LE BALCON : y = 96, d 0..40 (d = 0 conseillé), x 850..1190 ; leur couper l'ombre portée au sol (a.shadow = False) ;
caméra sous le plancher du balcon (hc <= 90 : on les voit d'en bas, plan normal) ou à sa hauteur (hc ≈ 100..115)."""
import math, os
import numpy as np
import cv2
from . import decor2, paths
from . import decor2_mat as M
from .decor2 import Sc
from .decor2_mat import col, F32, Toile
from .decor2_lieux import lieu, _eclaire, _txt, _halo, _sol_bruit, _h
from .gfx import rng

HC = 300.0                       # plafond
DW = 460.0                       # mur du fond
DPASS = 444.0                    # coursive le long du mur du fond (plancher y = 160)
ENTREE = -1000.0
OURSON, DINO, MOUTON = -560.0, 150.0, 640.0
D_MASC = 430.0
ENSEIGNE = -200.0
TAPIS_A = dict(d=360.0, y=40.0, vx=0.55)       # tapis du fond : vers la droite
TAPIS_B = dict(d=220.0, y=30.0, vx=-0.65)      # tapis du milieu : vers la gauche
EMBALLAGE, REMBOURRAGE, CONTROLE = -200.0, 420.0, -560.0
D_GRUE = 280.0
GRUE_CAISSE, GRUE_ETOILE = -760.0, 330.0
BAL_X = (840.0, 1200.0); BAL_Y = 96.0; BAL_DF = 60.0; BAL_DA = -12.0     # balcon : x, plancher, fond (cabine), bord avant
ESC = (640.0, 820.0)             # escalier : pied (y = 0) -> haut (y = 96)
MICRO = 880.0
ECRAN = 1020.0

INFO = dict(
    x=(-1200.0, 1200.0), sol='dur', plafond=HC,
    murs=[(-1e5, 1e5, DW, HC), (BAL_X[0] - 20, BAL_X[1] + 20, BAL_DF, 240.0)],
    reperes=dict(
        entree=ENTREE, entree_d=DW, mascottes=dict(ourson=OURSON, dino=DINO, mouton=MOUTON), mascottes_d=D_MASC,
        enseigne=ENSEIGNE, emballage=EMBALLAGE, rembourrage=REMBOURRAGE, controle=CONTROLE,
        tapis_fond=dict(d=TAPIS_A['d'], y=TAPIS_A['y'], sens='droite'), tapis_milieu=dict(d=TAPIS_B['d'], y=TAPIS_B['y'], sens='gauche'),
        grue=dict(d=D_GRUE, caisse=GRUE_CAISSE, etoile=GRUE_ETOILE),
        caisses=[(-1160.0, 130.0), (-760.0, 112.0), (-60.0, 140.0), (520.0, 118.0)],
        coursive=dict(d=DPASS, y=160.0),
        balcon=dict(x=BAL_X, y=BAL_Y, d=(0.0, 40.0), bord_d=BAL_DA, fond_d=BAL_DF, ecran=ECRAN, micro=MICRO,
                    escalier=dict(x=ESC, y=(0.0, BAL_Y), pente=BAL_Y / (ESC[1] - ESC[0]), d=24.0),
                    note="persos sur le balcon : y = 96, a.shadow = False ; caméra hc <= 90 (d'en bas) ou ≈ 100..115"),
        allee=(-30.0, 50.0)),
)

# ------------------------------------------------------------------ lumières propres au lieu
NORMAL = dict(zen='#16121e', mid='#241c2e', hor='#3a2c44', sol=dict(az=0.5, el=0.9, c='#fff0e8', r=1, halo=0.0),
              nu=dict(couvert=0.0, sombre='#000000', clair='#101418', bord='#202830'), L=(0.0, -1.0),
              mur='#f8eef4', ombre='#6c5c84', sol_mul='#f4ecf2', veg='#ffffff', brume='#a596bc', brume_k=0.20, expo=1.0,
              nuit=True, allume=0.0, lampes=True, vitre_h='#6a7ea8', vitre_b='#9aaac6',
              sprite=dict(mul='#fbf4f8', rim='#ffc2ea', rim_amt=0.32, ombre=(0.0, 0.16, 0.32), ton=(0.06, 0.14)),
              post=dict(grade=dict(curve=0.20, sat=1.06, shadows=(8, 2, 6)), bloom=0.46, vignette=0.30), part='poussiere')
INQUIETANT = dict(zen='#05030a', mid='#0c0814', hor='#1a1226', sol=dict(az=0.5, el=0.9, c='#c8b8ff', r=1, halo=0.0),
                  nu=dict(couvert=0.0, sombre='#000000', clair='#08060c', bord='#141020'), L=(0.0, -1.0),
                  mur='#9c8ab4', ombre='#2a2040', sol_mul='#9a8cb0', veg='#a898c0', brume='#1c1230', brume_k=0.50, expo=1.0,
                  nuit=True, allume=0.0, lampes=True, vitre_h='#1a2038', vitre_b='#2c3458',
                  sprite=dict(mul='#d6cbe4', rim='#ff6ac0', rim_amt=0.52, ombre=(0.0, 0.18, 0.30), ton=(0.06, 0.22)),
                  post=dict(grade=dict(curve=0.26, sat=1.02, shadows=(10, 0, 10)), bloom=0.58, vignette=0.42), part='poussiere')
_LUMS = dict(normal=NORMAL, inquietant=INQUIETANT)
for _k, _v in _LUMS.items(): decor2.LUM.setdefault(_k, _v)

ROSE, BLEU, VERT_VOC, JAUNE = '#ff5ab8', '#4ab8ff', '#43e07a', '#ffd25a'


# ------------------------------------------------------------------ petits outils
def _police(nom):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(paths.FONTS, nom), 96)


def _txt_l(s, h, police='Montserrat-Black.ttf'):
    """largeur monde d'un texte de hauteur h (même calcul que _txt)"""
    l, t, r, b = _police(police).getbbox(s)
    return (r - l + 8) * h / (b - t + 8)


def _colle_masque(T, N, m, c, a=1.0):
    """peint le masque m (taille de la toile N) sur la toile T, au même endroit du monde"""
    if abs(T.k - N.k) > 1e-6:
        m = cv2.resize(m, (max(1, int(round(N.w * T.k / N.k))), max(1, int(round(N.h * T.k / N.k)))), interpolation=cv2.INTER_AREA)
    xa, ya = int(round(T.X(N.x0))), int(round(T.Y(N.y1)))
    x1, y1, x2, y2 = max(0, xa), max(0, ya), min(T.w, xa + m.shape[1]), min(T.h, ya + m.shape[0])
    if x2 > x1 and y2 > y1: T._comp((np.ascontiguousarray(m[y1 - ya:y2 - ya, x1 - xa:x2 - xa]), x1, y1), c, a)


def _contour(m, ep):
    """ne garde que le bord (épaisseur ep px) d'un masque : lettres en tubes de néon"""
    k = max(1, int(round(ep)))
    er = cv2.erode(m, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
    return np.clip(m - er, 0, 1)


def _neon(sc, Tw, dessin, box, d, c, gain=1.0, flick=0.0, puls=None, k=2.0, contour=None, eteint='#6a5a70', halo=1.0, mort=False):
    """NÉON : dessin(N) peint la forme (alpha = tube) dans une toile N couvrant box = (x0, y0, x1, y1) ; contour = épaisseur des
    tubes (unités) si on ne garde que le bord des formes pleines (lettres). Le tube éteint est peint sur la toile du mur Tw
    (visible quand le néon grésille) ; la lumière (cœur blanc, halo coloré, lueur sur le mur) est une carte additive qui
    respire, grésille (flick) et clignote aux chocs. mort=True : tube éteint seulement (lettre morte)."""
    x0, y0, x1, y1 = box; pad = 26.0
    N = Toile(x0 - pad, x1 + pad, y0 - pad, y1 + pad, k)
    dessin(N)
    m = N.im[..., 3].copy()
    if contour: m = _contour(m, contour * k)
    if Tw is not None: _colle_masque(Tw, N, m, eteint, 0.9)
    if mort: return None
    cc = col(c)
    core = m[..., None] * (cc * 0.45 + 255 * 0.55)
    g1 = cv2.GaussianBlur(m, (0, 0), 1.6 * k)[..., None] * cc * 1.25
    g2 = cv2.GaussianBlur(m, (0, 0), 6.5 * k)[..., None] * cc * 0.85 * halo
    N.im[..., :3] = (core + g1 + g2) * gain; N.im[..., 3] = 1
    return sc.carte(N, d=d - 0.3, add=True, brume=False, puls=puls or (1.0, 0.03, 1.3, x0 * 0.013), flick=flick, choc_flick=True)


def _neon_txt(sc, Tw, s, x, y, h, d, c, police='Bangers-Regular.ttf', ep=1.5, **kw):
    w = _txt_l(s, h, police)
    return _neon(sc, Tw, lambda N: _txt(N, s, x, y, h, '#ffffff', 1.0, police), (x - w / 2, y, x + w / 2, y + h), d, c, contour=ep, **kw)


def _ampoules(sc, Tw, pts, d, c='#ffe2a0', r=2.0, w=0.45, k=2.0, ph=0.0, gain=1.0):
    """guirlande d'ampoules qui « chassent » (une sur deux s'allume en alternance) : culots sur le mur + 2 cartes additives"""
    if not pts: return
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    box = (min(xs) - 14, min(ys) - 14, max(xs) + 14, max(ys) + 14)
    for (x, y) in pts:
        Tw.ell(x, y, r * 1.15, r * 1.15, '#3a3038'); Tw.ell(x, y, r, r, '#efe2c4', 0.95); Tw.ell(x - r * 0.3, y + r * 0.3, r * 0.4, r * 0.4, '#ffffff', 0.7)
    for par in (0, 1):
        N = Toile(*box[::2], *box[1::2], k) if False else Toile(box[0], box[2], box[1], box[3], k)
        for i, (x, y) in enumerate(pts):
            if i % 2 == par:
                N.lueur(x, y, r * 4.0, r * 4.0, c, 0.9 * gain, libre=True); N.ell(x, y, r * 0.85, r * 0.85, '#fff8e8')
        N.im[..., 3] = 1
        sc.carte(N, d=d - 0.3, add=True, brume=False, puls=(0.5, 0.5, w, ph + par * math.pi), choc_flick=True, net=True)


def _couture(T, pts, c='#2a1a1a', w=1.2, pas=4.0, a=0.95):
    """point de couture (tirets) le long d'une polyligne"""
    P = np.array(pts, F32); segs = []
    for i in range(len(P) - 1):
        a_, b_ = P[i], P[i + 1]; L = float(np.hypot(*(b_ - a_)))
        n = max(1, int(L / pas))
        for q in range(n):
            u0, u1 = q / n, (q + 0.6) / n
            T.ligne([tuple(a_ + (b_ - a_) * u0), tuple(a_ + (b_ - a_) * u1)], c, w, a)


def _courbe(x0, y0, x1, y1, creux, n=14):
    """arc (sourire) de (x0, y0) à (x1, y1) qui descend de creux au milieu"""
    return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n - creux * math.sin(math.pi * i / n)) for i in range(n + 1)]


def _boule(T, cx, cy, rx, ry, c, ombre=0.70, reflet=1.14):
    """volume de peluche éclairé d'en haut : bord sombre, corps, reflet doux vers le haut"""
    c = col(c)
    T.ell(cx, cy, rx, ry, c * ombre)
    T.ell(cx, cy + ry * 0.09, rx * 0.90, ry * 0.88, c, blur=min(rx, ry) * 0.14)
    T.ell(cx - rx * 0.10, cy + ry * 0.38, rx * 0.55, ry * 0.36, np.minimum(c * reflet, 255), 0.65, blur=min(rx, ry) * 0.28)


def _bouton(T, x, y, r):
    """œil-bouton : bouton noir à 4 trous, fil en croix, petit reflet"""
    T.ell(x, y - r * 0.12, r * 1.08, r * 1.08, '#000000', 0.30, blur=r * 0.25)
    T.ell(x, y, r, r, '#3a3242'); T.ell(x, y, r * 0.80, r * 0.80, '#120e16')
    for dx, dy in ((-0.27, 0.27), (0.27, 0.27), (-0.27, -0.27), (0.27, -0.27)): T.ell(x + dx * r, y + dy * r, r * 0.11, r * 0.11, '#5a5262')
    T.ligne([(x - 0.27 * r, y + 0.27 * r), (x + 0.27 * r, y - 0.27 * r)], '#cfc6b4', max(0.5, r * 0.09), 0.85)
    T.ligne([(x - 0.27 * r, y - 0.27 * r), (x + 0.27 * r, y + 0.27 * r)], '#cfc6b4', max(0.5, r * 0.09), 0.85)
    T.ell(x - r * 0.36, y + r * 0.42, r * 0.24, r * 0.15, '#ffffff', 0.6)


def _fourrure(T, seed, force=0.16, base=None):
    """poil de peluche : grain fin + mèches, seulement sur la matière"""
    nz = M.bruit(T.w, T.h, seed, base=base or max(8, T.w // 7), octv=3, tile=False)
    st = M.bruit(T.w, T.h, seed + 1, base=max(6, T.w // 12), octv=2, stretch=(1.0, 3.0), tile=False)
    T.im[..., :3] *= (1 - force * 0.5 + force * (0.6 * nz + 0.4 * st))[..., None]


def _caisse(T, x0, y0, w, h, seed=1, txt=None, teinte='#b88e5c', fleche=False):
    """caisse en bois : planches, cadre, croisillon, inscription au pochoir"""
    bo = M.matiere('bois', 256, teinte=teinte, lames=4, var=0.3)
    T.mat(x0, y0, x0 + w, y0 + h, bo, ech=3.0, ox=seed * 37, oy=seed * 11)
    e = max(2.5, min(w, h) * 0.11); fc = col(teinte) * 0.72
    for (a, b, c_, d_) in ((x0, y0, x0 + w, y0 + e), (x0, y0 + h - e, x0 + w, y0 + h), (x0, y0, x0 + e, y0 + h), (x0 + w - e, y0, x0 + w, y0 + h)):
        T.mat(a, b, c_, d_, bo, ech=3.0, mul=0.80, ox=seed * 13)
    T.ligne([(x0 + e, y0 + e), (x0 + w - e, y0 + h - e)], fc, e * 0.9, 0.9)
    for q in range(1, 4): T.rect(x0 + e, y0 + h * q / 4 - 0.25, x0 + w - e, y0 + h * q / 4 + 0.25, '#000000', 0.25)
    T.rect(x0, y0 + h - 1.0, x0 + w, y0 + h, '#ffffff', 0.15); T.rect(x0, y0, x0 + w, y0 + 1.2, '#000000', 0.35)
    if txt:
        hh = min(h * 0.16, w * 0.9 / max(1, len(txt)) * 1.4)
        T.rect(x0 + w * 0.12, y0 + h * 0.5 - hh * 0.75, x0 + w * 0.88, y0 + h * 0.5 + hh * 0.75, col(teinte) * 1.12, 0.9)
        _txt(T, txt, x0 + w / 2, y0 + h * 0.5 - hh * 0.5, hh, '#3a2418', 0.75)
    if fleche:
        ax, ay = x0 + w * 0.82, y0 + h * 0.72
        T.poly([(ax - 3, ay), (ax + 3, ay), (ax + 3, ay + 5), (ax + 6, ay + 5), (ax, ay + 10), (ax - 6, ay + 5), (ax - 3, ay + 5)], '#3a2418', 0.7)


def _carton(T, x0, y0, w, h, scotch='#ff7ab8', logo=True):
    """carton d'emballage : faces kraft, rabats, scotch coloré, petite étoile imprimée"""
    T.rect(x0, y0, x0 + w, y0 + h, '#c89a62'); T.degrade(x0, y0, x0 + w, y0 + h, 0.86, 1.06)
    T.rect(x0, y0 + h - 1.2, x0 + w, y0 + h, '#e0b880'); T.rect(x0 + w * 0.5 - 0.3, y0 + h * 0.62, x0 + w * 0.5 + 0.3, y0 + h, '#000000', 0.3)
    T.rect(x0 + w * 0.42, y0 + h * 0.62, x0 + w * 0.58, y0 + h, scotch, 0.9)
    if logo:
        cx, cy, r = x0 + w * 0.5, y0 + h * 0.32, min(w, h) * 0.16
        T.poly([(cx + r * math.cos(math.pi / 2 + q * math.pi / 5) * (1 if q % 2 == 0 else 0.45), cy + r * math.sin(math.pi / 2 + q * math.pi / 5) * (1 if q % 2 == 0 else 0.45)) for q in range(10)], scotch, 0.8)
    T.rect(x0, y0, x0 + w, y0 + 0.8, '#000000', 0.4)


def _etoile_pts(cx, cy, r, ri=0.48, rot=0.0):
    return [(cx + r * (1 if q % 2 == 0 else ri) * math.cos(math.pi / 2 + rot + q * math.pi / 5),
             cy + r * (1 if q % 2 == 0 else ri) * math.sin(math.pi / 2 + rot + q * math.pi / 5)) for q in range(10)]


def _coeur_pts(cx, cy, r, n=40):
    return [(cx + r * 0.062 * 16 * math.sin(t) ** 3, cy + r * 0.062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
            for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


# ------------------------------------------------------------------ jouets (petits, sur les tapis et au sol)
_JOUETS = ['#ff8ac0', '#7cc8ff', '#ffd25a', '#8ee0b0', '#c8a0ff', '#ff9a6a']


def _jouet(T, x, y, genre, c, s=1.0):
    """petit jouet posé en (x, y) : ours, balle, cube, étoile, canard, carton"""
    cc = col(c)
    if genre == 'ours':
        T.ell(x - 4.5 * s, y + 4 * s, 3 * s, 3 * s, cc * 0.8); T.ell(x + 4.5 * s, y + 4 * s, 3 * s, 3 * s, cc * 0.8)
        _boule(T, x, y + 7 * s, 6 * s, 6.5 * s, c); T.ell(x - 4 * s, y + 19 * s, 2.4 * s, 2.4 * s, cc * 0.85); T.ell(x + 4 * s, y + 19 * s, 2.4 * s, 2.4 * s, cc * 0.85)
        _boule(T, x, y + 15.5 * s, 5 * s, 4.5 * s, c)
        T.ell(x - 1.8 * s, y + 16.5 * s, 0.8 * s, 0.8 * s, '#120e16'); T.ell(x + 1.8 * s, y + 16.5 * s, 0.8 * s, 0.8 * s, '#120e16')
    elif genre == 'balle':
        _boule(T, x, y + 7 * s, 7 * s, 7 * s, c, 0.75, 1.25); T.rect(x - 7 * s, y + 6.2 * s, x + 7 * s, y + 7.8 * s, '#ffffff', 0.8, 'atop')
    elif genre == 'cube':
        T.rect(x - 6 * s, y, x + 6 * s, y + 12 * s, c); T.degrade(x - 6 * s, y, x + 6 * s, y + 12 * s, 0.8, 1.1)
        T.rect(x - 4 * s, y + 2 * s, x + 4 * s, y + 10 * s, '#ffffff', 0.85); _txt(T, 'ABC'[int(abs(x)) % 3], x, y + 3 * s, 6 * s, c)
    elif genre == 'etoile':
        T.poly(_etoile_pts(x, y + 8 * s, 8.5 * s), cc * 0.75); T.poly(_etoile_pts(x, y + 8.4 * s, 7.4 * s), c)
        T.ell(x - 2 * s, y + 9 * s, 0.9 * s, 0.9 * s, '#120e16'); T.ell(x + 2 * s, y + 9 * s, 0.9 * s, 0.9 * s, '#120e16')
    elif genre == 'canard':
        _boule(T, x, y + 5 * s, 8 * s, 5.5 * s, '#ffd84a'); _boule(T, x + 3 * s, y + 12 * s, 4.5 * s, 4.2 * s, '#ffd84a')
        T.poly([(x + 7 * s, y + 12 * s), (x + 11.5 * s, y + 11 * s), (x + 7 * s, y + 10 * s)], '#ff8a2a'); T.ell(x + 4 * s, y + 13.2 * s, 0.9 * s, 0.9 * s, '#120e16')
    else:
        _carton(T, x - 9 * s, y, 18 * s, 14 * s, c)


def _chargement(T, x0, x1, y, seed, dens=1.0):
    """jouets et cartons répartis sur un tapis (x0..x1, posés à la hauteur y)"""
    r = rng(seed); x = x0 + 10
    genres = ['carton', 'ours', 'balle', 'carton', 'cube', 'etoile', 'canard', 'carton', 'ours']
    while x < x1 - 14:
        g = genres[int(r.random() * len(genres))]; c = _JOUETS[int(r.random() * len(_JOUETS))]
        s = 0.95 + 0.25 * r.random()
        _jouet(T, x, y, g, c, s)
        x += (26 + 46 * r.random()) / dens


# ------------------------------------------------------------------ les mascottes géantes (peluches originales)
def _ourson(cx, sombre=False):
    """OURSON : ours en peluche miel assis sur une boîte cadeau ; œil droit qui pend au bout d'un fil, sourire cousu trop
    large, pièce rose sur le ventre, coutures"""
    T = Toile(cx - 126, cx + 126, 0, 300, 1.4)
    boite, ruban = '#86bfe8', '#f27ab4'
    T.rect(cx - 102, 0, cx + 102, 70, boite); T.degrade(cx - 102, 0, cx + 102, 70, 0.80, 1.04)
    for i in range(9):
        for j in range(3): T.ell(cx - 90 + i * 22 + (j % 2) * 11, 12 + j * 20, 3.4, 3.4, '#eaf4ff', 0.8)
    T.rect(cx - 108, 62, cx + 108, 80, col(boite) * 1.06); T.rect(cx - 108, 62, cx + 108, 64, '#000000', 0.25)
    T.rect(cx - 15, 0, cx + 15, 80, ruban); T.rect(cx - 15, 0, cx - 11, 80, '#ffffff', 0.25); T.degrade(cx - 15, 0, cx + 15, 80, 0.85, 1.05)
    fur, clair, fonce = '#dca25c', '#f4dcaa', '#9a6a36'
    _boule(T, cx - 76, 140, 24, 46, fur)                                                   # bras (derrière le corps)
    _boule(T, cx + 76, 140, 24, 46, fur)
    _boule(T, cx, 150, 74, 70, fur)                                                        # corps
    T.ell(cx, 136, 48, 46, clair, 0.95, blur=3.0)
    pc = [(cx + 16 + 13 * math.cos(a + 0.3), 122 + 13 * math.sin(a + 0.3)) for a in (0.0, 1.5708, 3.1416, 4.7124)]
    T.poly(pc, '#f27ab4'); _couture(T, pc + [pc[0]], '#7a2a4a', 1.0, 3.2)                   # pièce rose cousue
    _couture(T, [(cx, 88), (cx, 210)], '#7a5028', 1.0, 4.5)
    for sx in (-1, 1):                                                                      # jambes assises : plantes vers nous
        _boule(T, cx + sx * 50, 96, 36, 30, fur)
        T.ell(cx + sx * 50, 92, 22, 17, clair); T.ell(cx + sx * 50, 92, 22, 17, '#000000', 0.10, 'atop')
        for q in (-1, 0, 1): T.ell(cx + sx * 50 + q * 10, 112, 5.5, 4.5, '#e8b8a0')
    for sx in (-1, 1):                                                                      # oreilles
        _boule(T, cx + sx * 50, 272, 24, 22, fur); T.ell(cx + sx * 50, 270, 13, 12, clair)
    _boule(T, cx, 228, 63, 54, fur)                                                         # tête
    _couture(T, [(cx, 282), (cx, 250)], '#7a5028', 1.0, 4.0)
    T.ell(cx, 208, 31, 21, clair); T.ell(cx, 206, 31, 21, '#000000', 0.08, 'atop', blur=4.0)
    T.ell(cx, 217, 9.5, 7, '#2a1a14'); T.ell(cx - 3, 219.5, 3, 1.8, '#ffffff', 0.4)
    _couture(T, [(cx, 210), (cx, 203)], '#2a1a14', 1.4, 3.0)
    smile = _courbe(cx - 40, 214, cx + 40, 214, 16, 18)                                     # sourire cousu (trop large)
    _couture(T, smile, '#2a1a14', 1.6, 3.6)
    for (x, y) in smile[2:-1:2]: T.ligne([(x, y - 2.6), (x, y + 2.6)], '#2a1a14', 1.0, 0.9)
    _bouton(T, cx - 25, 241, 10.0)
    T.ligne([(cx + 25, 242), (cx + 28, 234), (cx + 27, 226), (cx + 29, 220)], '#e8dcc0', 0.9)   # l'œil qui pend
    T.ell(cx + 25, 242, 3.5, 3.5, fonce)
    _bouton(T, cx + 29, 214, 10.0)
    _fourrure(T, 11)
    return T


def _dino(cx):
    """DINO : dinosaure en peluche menthe debout, crête et joues roses, ventre crème cousu, yeux de feutre qui louchent,
    sourire cousu à dents de feutre"""
    T = Toile(cx - 160, cx + 160, 0, 300, 1.4)
    vert, ventre, crete = '#76d0ac', '#f2eab0', '#f27ab4'
    T.poly([(cx + 30, 70), (cx + 96, 44), (cx + 138, 14), (cx + 150, 4), (cx + 112, 2), (cx + 60, 16), (cx + 22, 30)], col(vert) * 0.74)   # queue
    T.poly([(cx + 34, 64), (cx + 94, 40), (cx + 132, 14), (cx + 110, 8), (cx + 58, 20), (cx + 26, 34)], vert, blur=1.0)
    for i, (x, y) in enumerate(((cx + 70, 38), (cx + 100, 26), (cx + 126, 13))):
        T.poly([(x - 8, y + 2), (x + 6, y + 6), (x + 2, y + 16 - i * 2)], crete)
    for sx in (-1, 1):
        _boule(T, cx + sx * 36, 38, 25, 38, vert)                                          # jambes
        _boule(T, cx + sx * 40, 9, 32, 11, vert, 0.62)
        for q in (-1, 0, 1): T.poly([(cx + sx * 40 + q * 11 - 3.5, 2), (cx + sx * 40 + q * 11 + 3.5, 2), (cx + sx * 40 + q * 11, -3)], '#fff4dc')
    for (x, y, s) in ((cx - 64, 186, 15), (cx + 64, 186, 15), (cx - 70, 150, 12), (cx + 70, 150, 12)):    # crête du dos (dépasse sur les côtés)
        sx = -1 if x < cx else 1
        T.poly([(x - sx * 4, y - s * 0.7), (x + sx * s, y), (x - sx * 4, y + s * 0.7)], crete)
    _boule(T, cx, 124, 72, 88, vert)                                                       # corps
    T.ell(cx, 112, 47, 66, ventre, blur=2.0)
    for q in range(5): _couture(T, _courbe(cx - 40 + q * 2, 70 + q * 22, cx + 40 - q * 2, 70 + q * 22, -4, 10), '#b8a868', 1.0, 3.6)
    for sx in (-1, 1): _boule(T, cx + sx * 64, 158, 16, 26, vert)                           # petits bras
    for (x, y, s) in ((cx - 32, 270, 17), (cx, 284, 20), (cx + 32, 270, 17)):              # crête sur la tête
        T.poly([(x - s * 0.7, y - 10), (x + s * 0.7, y - 10), (x, y + s * 0.9)], col(crete) * 0.8); T.poly([(x - s * 0.5, y - 8), (x + s * 0.5, y - 8), (x, y + s * 0.75)], crete)
    _boule(T, cx, 236, 57, 47, vert)                                                       # tête
    _boule(T, cx, 214, 47, 26, vert, 0.80, 1.10)                                           # museau
    for sx in (-1, 1):
        T.ell(cx + sx * 12, 223, 2.6, 1.8, '#1c3a2c'); T.ell(cx + sx * 42, 214, 9, 6, '#ff8ab8', 0.55, blur=3.0)
    smile = _courbe(cx - 38, 212, cx + 38, 212, 12, 16)
    T.ligne(smile, '#1c2a24', 1.8)
    for i in range(1, 16, 2):                                                              # dents de feutre
        x, y = smile[i]; T.poly([(x - 3.2, y + 0.3), (x + 3.2, y + 0.3), (x, y - 5.5)], '#fffaf0')
    for sx, dx in ((-1, 3.5), (1, -3.5)):                                                  # yeux de feutre, boutons qui louchent
        T.ell(cx + sx * 23, 251, 14, 13, '#000000', 0.25, blur=2.0); T.ell(cx + sx * 23, 252, 13, 12.5, '#fbf8f0')
        _bouton(T, cx + sx * 23 + dx, 250, 6.5)
    _fourrure(T, 12, 0.14)
    return T


def _mouton(cx):
    """MOUTON-NUAGE : grosse boule de laine blanche et bleu ciel sur 4 pattes courtes, visage gris, un œil de feutre et l'autre
    cousu en croix"""
    T = Toile(cx - 132, cx + 132, 0, 236, 1.4)
    laine, bleu, tete = '#efeaf8', '#bcd6f6', '#5a5468'
    for x in (-62, -24, 24, 62):                                                           # pattes
        T.rect(cx + x - 9, 0, cx + x + 9, 40, tete); T.degrade(cx + x - 9, 0, cx + x + 9, 40, 0.8, 1.05); T.rect(cx + x - 10, 0, cx + x + 10, 7, '#2e2a38')
    T.ell(cx, 120, 104, 78, laine)
    r = rng(5)
    pts = [(cx + 106 * math.cos(a), 120 + 82 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17, endpoint=False)]
    for i, (x, y) in enumerate(pts):                                                       # touffes du contour
        rr = 25 + 9 * r.random(); _boule(T, x, y, rr, rr * 0.92, bleu if i % 3 == 1 else laine, 0.82, 1.06)
    for i in range(9):                                                                     # touffes du milieu
        a = r.random() * 6.283; rad = 50 * r.random()
        rr = 26 + 8 * r.random(); _boule(T, cx + rad * math.cos(a) * 1.3, 124 + rad * math.sin(a), rr, rr * 0.9, bleu if i % 4 == 2 else laine, 0.84, 1.05)
    for sx in (-1, 1):                                                                     # oreilles
        T.ell(cx + sx * 54, 136, 26, 10.5, tete); T.ell(cx + sx * 56, 136, 16, 5.5, '#e8a0b8')
    _boule(T, cx, 110, 40, 48, tete, 0.78, 1.18)                                           # visage
    for x in (-15, 0, 15): _boule(T, cx + x, 158, 13, 12, laine, 0.85, 1.05)                # mèche sur le front
    T.ell(cx - 15, 122, 12, 12, '#000000', 0.25, blur=1.5); T.ell(cx - 15, 123, 11, 11, '#fbf8f0'); _bouton(T, cx - 14, 122, 6.0)
    for sgn in (-1, 1): T.ligne([(cx + 9, 122 + sgn * 6), (cx + 21, 122 - sgn * 6)], '#f4ecdc', 2.0)       # œil cousu en croix
    for sx in (-1, 1): T.ell(cx + sx * 26, 104, 7, 4.5, '#ff9ac0', 0.45, blur=2.0)
    T.ell(cx, 98, 5, 3.5, '#2a2430')
    _couture(T, [(cx - 9, 92), (cx - 4.5, 87), (cx, 91), (cx + 4.5, 87), (cx + 9, 92)], '#f4ecdc', 1.2, 2.4)
    _fourrure(T, 13, 0.12, base=max(8, T.w // 5))
    return T


def _etoile_pendue(cx, y_haut, y_crochet):
    """étoile en peluche rose accrochée par une pointe au crochet de la grue (câble au-dessus)"""
    T = Toile(cx - 46, cx + 46, y_crochet - 80, y_haut, 1.8)
    T.rect(cx - 0.9, y_crochet + 10, cx + 0.9, y_haut, '#2a2a30'); T.rect(cx - 0.3, y_crochet + 10, cx + 0.2, y_haut, '#8a8a96', 0.6)
    T.rect(cx - 5, y_crochet + 8, cx + 5, y_crochet + 14, '#3a3a44')
    T.ligne([(cx, y_crochet + 9), (cx, y_crochet), (cx - 1, y_crochet - 5), (cx - 6, y_crochet - 7), (cx - 9, y_crochet - 3)], '#c8a030', 2.4)
    sc_ = y_crochet - 40; rot = 0.12
    T.poly(_etoile_pts(cx + 1, sc_, 37, 0.5, rot), '#c8628f'); T.poly(_etoile_pts(cx + 1, sc_ + 0.8, 33, 0.5, rot), '#f59ac6')
    T.ell(cx - 8, sc_ + 6, 15, 10, '#ffffff', 0.18, blur=3.0)
    _bouton(T, cx - 7, sc_ + 2, 4.0); _bouton(T, cx + 9, sc_ + 3, 4.0)
    _couture(T, _courbe(cx - 9, sc_ - 7, cx + 11, sc_ - 6, 4, 8), '#5a1a34', 1.0, 2.2)
    _couture(T, [(cx + 1, sc_ + 33), (cx + 1, sc_ + 18)], '#a8487a', 0.8, 2.6)
    _fourrure(T, 14, 0.10)
    return T


def _caisse_pendue(cx, y_haut, y_crochet):
    """caisse suspendue au crochet par 4 élingues"""
    T = Toile(cx - 34, cx + 34, y_crochet - 62, y_haut, 1.8)
    T.rect(cx - 0.9, y_crochet + 10, cx + 0.9, y_haut, '#2a2a30')
    T.rect(cx - 5, y_crochet + 8, cx + 5, y_crochet + 14, '#3a3a44')
    T.ligne([(cx, y_crochet + 9), (cx, y_crochet), (cx - 1, y_crochet - 4), (cx - 5, y_crochet - 6)], '#c8a030', 2.2)
    for x in (-28, -14, 14, 28): T.ligne([(cx - 1, y_crochet - 4), (cx + x, y_crochet - 22)], '#4a4a54', 0.9)
    _caisse(T, cx - 30, y_crochet - 60, 60, 38, 3, 'JOUETS', '#c49660')
    return T


# ------------------------------------------------------------------ éléments du hall
def _lampe_usine(sc, x, d, on=True, flick=0.0, c='#fff0dc', g=0.30, cone=True):
    """lampe d'usine suspendue (abat-jour en cloche) ; allumée : cône de lumière dans l'air, halo, flaque au sol"""
    T = sc._memo.get(('p', 'cloche'))
    if T is None:
        T = Toile(-16, 16, 0, 52, 2.2); T.rect(-0.6, 12, 0.6, 52, '#1a1820')
        T.poly([(-15, 0), (15, 0), (9, 9), (3, 13), (-3, 13), (-9, 9)], '#4a4658'); T.poly([(-15, 0), (15, 0), (12, 3), (-12, 3)], '#5e5a70')
        T.rect(-12, 0, 12, 1.4, '#fff4e0'); sc._memo[('p', 'cloche')] = T
    sc.carte(T, x - 16, HC - 52, d)
    if not on: return
    if cone:
        C = sc._memo.get(('p', 'cone_u', c))
        if C is None:
            C = Toile(-110, 110, 0, 230, 0.5); m = C._mask_poly([(-12, 230), (12, 230), (106, 0), (-106, 0)], 12.0)
            C.im[m[2]:m[2] + m[0].shape[0], m[1]:m[1] + m[0].shape[1], :3] = col(c) * m[0][..., None] * 0.13
            C.im[..., :3] *= np.linspace(1.0, 0.15, C.h, dtype=F32)[:, None, None]; C.im[..., 3] = 1; sc._memo[('p', 'cone_u', c)] = C
        sc.carte(C, x - 110, HC - 52 - 230, d - 0.4, add=True, brume=False, puls=(1.0, 0.04, 0.5, x * 0.1), flick=flick, choc_flick=True, net=True)
    _halo(sc, x, HC - 52, d - 0.5, 14, c, 1.0, puls=(1.0, 0.04, 0.5, 0.0), flick=flick, choc_flick=True)
    sc.flaques.append(dict(x=float(x), d=float(d), r=170.0, c=tuple(float(v) for v in col(c)), g=g, flick=flick))


def _spot(sc, x, d, y_bas, c, gain=0.16, larg=90.0, flick=0.0, depuis_sol=False):
    """faisceau coloré (projecteur du plafond sur une mascotte ; depuis_sol : lumière par en dessous, inquiétante)"""
    h = (HC - y_bas) if not depuis_sol else 230.0
    C = Toile(-larg - 10, larg + 10, 0, h, 0.5)
    if depuis_sol: pts = [(-12, 0), (12, 0), (larg, h), (-larg, h)]
    else: pts = [(-10, h), (10, h), (larg, 0), (-larg, 0)]
    m = C._mask_poly(pts, 14.0)
    C.im[m[2]:m[2] + m[0].shape[0], m[1]:m[1] + m[0].shape[1], :3] = col(c) * m[0][..., None] * gain
    gr = np.linspace(1.0, 0.25, C.h, dtype=F32) if not depuis_sol else np.linspace(0.1, 1.0, C.h, dtype=F32)
    C.im[..., :3] *= gr[:, None, None]; C.im[..., 3] = 1
    sc.carte(C, x - larg - 10, y_bas if not depuis_sol else 0.0, d, add=True, brume=False, puls=(1.0, 0.05, 0.3, x * 0.07), flick=flick, choc_flick=True, net=True)


# ================================================================== LE HALL
@lieu('poppy', ['normal', 'inquietant'], ('normal',), info=INFO, look=dict(reflet=0.16))
def poppy(lum, etat):
    sc = Sc('poppy', lum, etat); sc.lum = dict(_LUMS.get(lum, NORMAL)); lm = sc.lum; sc.ciel_ = None
    peur = lum == 'inquietant'
    bri = 0.55 if peur else 1.0                                        # force des lumières colorées
    # ---------------------------------------------------------------- mur du fond (d = 460)
    X0, X1 = -2600.0, 2600.0
    Tw = Toile(X0, X1, 0, HC, 1.2)
    brique = M.matiere('brique', 512, teinte='#9ccfc0', joint_c='#d6e8e0', rangs=16, par_rang=6, var=0.12)
    Tw.mat(X0, 0, X1, 156, brique, ech=4.0)
    Tw.rect(X0, 0, X1, 30, '#d47aa6'); Tw.rect(X0, 28, X1, 31, '#f4b6d4'); Tw.rect(X0, 0, X1, 4, '#3a2a36')        # soubassement rose
    lav = M.matiere('metal', 512, teinte='#b6a6d6', panneaux=2, rouille=0.06)
    Tw.mat(X0, 156, X1, HC, lav, ech=1.6)
    for q in np.arange(X0, X1, 7.0):                                                       # bardage ondulé
        Tw.rect(q, 156, q + 2.6, HC, '#000000', 0.10); Tw.rect(q + 3.2, 156, q + 4.2, HC, '#ffffff', 0.07)
    Tw.rect(X0, 154, X1, 158, '#6a5a7a')
    for q in np.arange(X0 + 100, X1, 400.0):                                               # poteaux métalliques
        if abs(q - ENTREE) < 130: continue
        Tw.rect(q - 9, 0, q + 9, HC, '#7a5c8a'); Tw.rect(q - 9, 0, q - 5, HC, '#ffffff', 0.12); Tw.rect(q + 5, 0, q + 9, HC, '#000000', 0.22)
        for yy in (40, 120, 200, 270): Tw.rect(q - 11, yy, q + 11, yy + 4, '#5a4268')
    wins = []
    for q in np.arange(X0 + 300, X1, 260.0):                                               # fenêtres hautes (claire-voie)
        if abs(q - ENSEIGNE) < 300 or abs(q - ENTREE) < 140: continue
        a, b = q - 70, q + 70
        Tw.rect(a - 4, 218, b + 4, 290, '#4a3e58')
        for i in range(3):
            for j in range(2):
                x0, x1 = a + i * (b - a) / 3 + 2, a + (i + 1) * (b - a) / 3 - 2; y0, y1 = 222 + j * 33, 220 + (j + 1) * 33
                Tw.rect(x0, y0, x1, y1, lm['vitre_h']); Tw.degrade(x0, y0, x1, y1, 0.8, 1.15)
                wins.append((float(x0), float(y0), float(x1), float(y1), False))
        Tw.poly([(a + 8, 222), (a + 30, 222), (a + 70, 286), (a + 48, 286)], '#ffffff', 0.08)
        Tw.ombre(a, 214, b, 220, 0.4, 2.0)
    # entrée : grande porte cintrée
    ex = ENTREE
    Tw.rect(ex - 96, 0, ex + 96, 128, '#e26aa4'); Tw.ell(ex, 128, 96, 34, '#e26aa4')
    Tw.rect(ex - 84, 0, ex + 84, 124, '#203a44'); Tw.ell(ex, 124, 84, 26, '#203a44')
    acier = M.matiere('metal', 256, teinte='#4a8a92', panneaux=2, rouille=0.1)
    Tw.mat(ex - 80, 0, ex - 1.5, 120, acier, ech=2.0); Tw.mat(ex + 1.5, 0, ex + 80, 120, acier, ech=2.0)
    for sx in (-1, 1):
        Tw.ell(ex + sx * 40, 80, 16, 16, '#2a3a40'); Tw.ell(ex + sx * 40, 80, 13, 13, '#9ec8e0' if not peur else '#2a3a58')
        Tw.ell(ex + sx * 44, 84, 5, 4, '#ffffff', 0.35)
        Tw.rect(ex + sx * 8 - 2, 50, ex + sx * 8 + 2, 66, '#d8c8a0')
        Tw.rect(ex + sx * 40 - 30, 6, ex + sx * 40 + 30, 30, '#000000', 0.12, 'atop')
    Tw.rect(ex - 52, 136, ex + 52, 150, '#3a2a44'); Tw.rect(ex - 50, 138, ex + 50, 148, '#f6eef8')
    _txt(Tw, 'ENTRÉE', ex, 139.5, 7.5, '#c23a7e')
    wins += [(ex - 56.0, 64.0, ex - 24.0, 96.0, False), (ex + 24.0, 64.0, ex + 56.0, 96.0, False)]
    # affiche « SOURIEZ ! »
    for (px, txt, sous) in ((-345.0, 'SOURIEZ !', 'ON VOUS AIME'), (905.0, 'SOYEZ SAGES', 'ON VOUS REGARDE')):
        Tw.rect(px - 32, 66, px + 32, 132, '#f8f0e0'); Tw.rect(px - 32, 66, px + 32, 68, '#000000', 0.25)
        Tw.ell(px, 108, 16, 16, '#ffd25a'); Tw.ell(px - 6, 112, 2.2, 3.2, '#2a1a14'); Tw.ell(px + 6, 112, 2.2, 3.2, '#2a1a14')
        Tw.ligne(_courbe(px - 10, 104, px + 10, 104, 6, 10), '#2a1a14', 1.4)
        _txt(Tw, txt, px, 80, 7, '#e2408e'); _txt(Tw, sous, px, 71, 4, '#5a4a60')
        Tw.ombre(px - 32, 66, px + 32, 132, 0.18, 6.0)
    # horloge-jouet arrêtée
    hx, hy = REMBOURRAGE, 236.0
    Tw.ell(hx, hy, 27, 27, '#e2408e'); Tw.ell(hx, hy, 23, 23, '#fff8ee')
    for q in range(12): Tw.ell(hx + 18 * math.sin(q * 0.5236), hy + 18 * math.cos(q * 0.5236), 1.6, 1.6, _JOUETS[q % 6])
    Tw.ligne([(hx, hy), (hx - 7, hy + 9)], '#2a1a2a', 2.2); Tw.ligne([(hx, hy), (hx + 1, hy + 15)], '#2a1a2a', 1.4); Tw.ell(hx, hy, 2, 2, '#2a1a2a')
    # néons du mur (tubes éteints peints sur le mur, lumière additive)
    Tw_neons = []
    Tw_neons.append(_neon_txt(sc, Tw, 'BIENVENUE !', ex, 196, 24, DW, JAUNE, gain=bri, flick=0.10 if not peur else 0.45))
    Tw_neons.append(_neon_txt(sc, Tw, 'JOUETS', MOUTON - 20, 228, 26, DW, BLEU, gain=bri, flick=0.06 if not peur else 0.0))
    if peur:                                                                               # une lettre morte, une qui grésille
        pass
    _neon(sc, Tw, lambda N: N.poly(_etoile_pts(-760, 232, 16), '#ffffff'), (-780, 212, -740, 252), DW, ROSE, gain=bri, contour=1.3, flick=0.05 if not peur else 0.6)
    _neon(sc, Tw, lambda N: N.poly(_coeur_pts(260, 246, 15), '#ffffff'), (240, 228, 280, 264), DW, ROSE, gain=bri, contour=1.3, flick=0.04)
    _neon(sc, Tw, lambda N: N.poly(_etoile_pts(1060, 240, 14), '#ffffff'), (1040, 222, 1080, 258), DW, BLEU, gain=bri, contour=1.3, flick=0.05)
    # ampoules autour de la porte
    arc = [(ex + 102 * math.cos(a), 128 + 38 * math.sin(a)) for a in np.linspace(0.0, math.pi, 15)]
    arc = [(ex + 102, y) for y in np.arange(14, 128, 14)][::-1][::-1] + arc + [(ex - 102, y) for y in np.arange(114, 0, -14)]
    _ampoules(sc, Tw, arc, DW, '#ffe2a0', 2.3, 0.42, gain=bri)
    _eclaire(sc, Tw, 0.88, 0.80, 1.04, 0)
    if peur: Tw.degrade(X0, 0, X1, HC, 0.85, 0.60)
    for (x0, y0, x1, y1, _) in wins[:-2]: Tw.rect(x0, y0, x1, y1, lm['vitre_b'], 0.10)
    sc.carte(Tw, d=DW); sc.info['murs'] = [(-1e5, 1e5, DW, HC), (BAL_X[0] - 20, BAL_X[1] + 20, BAL_DF, 240.0)]
    sc.fen(wins, DW)
    # ballons de l'arche d'entrée (devant le mur)
    Ba = Toile(ex - 140, ex + 140, 0, 190, 1.6); r = rng(8)
    for i, a in enumerate(np.linspace(-0.12, math.pi + 0.12, 26)):
        for q in range(2):
            x = ex + (118 + 9 * q) * math.cos(a) + (r.random() - 0.5) * 6; y = 132 + 54 * math.sin(a) + (r.random() - 0.5) * 6
            if a < 0.1 or a > math.pi - 0.1: y = 132 + 54 * math.sin(a) - 8 * q
            c = _JOUETS[(i * 2 + q) % 6]; rr = 9 + 2.5 * r.random()
            _boule(Ba, x, y, rr, rr * 1.08, c, 0.72, 1.3)
    for sx in (-1, 1):
        for k_ in range(6):
            x = ex + sx * (124 + 4 * (k_ % 2)); y = 12 + k_ * 20
            _boule(Ba, x, y, 10, 10.5, _JOUETS[(k_ + (sx > 0)) % 6], 0.72, 1.3)
    _eclaire(sc, Ba, 0.95, 0.85, 1.05, 0)
    sc.carte(Ba, d=DW - 6)
    sc.info['reperes']['entree'] = ex
    # ---------------------------------------------------------------- coursive le long du mur (y = 160) + néon rose dessous
    Co = Toile(0, 200, 140, 192, 2.0)
    Co.rect(0, 152, 200, 162, '#5a4a6a'); Co.rect(0, 160, 200, 162, '#9a8aaa'); Co.rect(0, 152, 200, 153.5, '#2a2030')
    for q in range(0, 200, 8): Co.rect(q, 162, q + 1.1, 186, '#4a3e58')
    Co.rect(0, 185, 200, 188, '#e86aa8'); Co.rect(0, 173, 200, 174.5, '#4a3e58')
    for q in (0, 100): Co.rect(q, 162, q + 3, 188, '#3a2e48'); Co.ligne([(q + 1.5, 152), (q + 30, 141)], '#3a2e48', 2.2)
    _eclaire(sc, Co, 0.85, 0.85, 1.02, 0)
    sc.carte(Co, 0, 140, DPASS, per=200)
    Ns = Toile(0, 200, 130, 160, 1.0); Ns.rect(0, 149.5, 200, 151.5, '#ffffff'); Ns.rect(0, 149.5, 200, 151.5, ROSE, 0.6)
    g = cv2.GaussianBlur(Ns.im[..., 3], (0, 0), 4.0); Ns.im[..., :3] = (Ns.im[..., :3] + g[..., None] * col(ROSE) * 1.6) * bri; Ns.im[..., 3] = 1
    sc.carte(Ns, 0, 130, DPASS - 1, per=200, add=True, brume=False, puls=(1.0, 0.04, 1.1, 0.0), flick=0.05 if not peur else 0.3, choc_flick=True)
    # ---------------------------------------------------------------- grande enseigne « LA FABRIQUE À CÂLINS »
    E = Toile(ENSEIGNE - 250, ENSEIGNE + 250, 196, 274, 1.8)
    E.rect(ENSEIGNE - 240, 198, ENSEIGNE + 240, 272, '#2a1838'); E.rect(ENSEIGNE - 234, 204, ENSEIGNE + 234, 266, '#3a2050')
    E.rect(ENSEIGNE - 240, 198, ENSEIGNE + 240, 200, '#000000', 0.4)
    _eclaire(sc, E, 0.9, 0.9, 1.0, 0)
    bulbs = [(ENSEIGNE - 236 + i * 472 / 30, 268.5) for i in range(31)] + [(ENSEIGNE + 236, 268.5 - j * 66 / 6) for j in range(1, 6)] + \
            [(ENSEIGNE + 236 - i * 472 / 30, 202.5) for i in range(31)] + [(ENSEIGNE - 236, 202.5 + j * 66 / 6) for j in range(1, 6)]
    _ampoules(sc, E, bulbs, DW - 10, '#ffe6b0', 1.7, 0.5, ph=1.0, gain=bri)
    sc.carte(E, d=DW - 10)
    _neon_txt(sc, None, 'LA FABRIQUE', ENSEIGNE, 236, 27, DW - 10, ROSE, gain=bri * 1.05, flick=0.03 if not peur else 0.0)
    if peur:                                                                               # « À CÂLINS » : grésille fort, le « À » est mort
        _neon_txt(sc, None, 'CÂLINS', ENSEIGNE + 22, 208, 23, DW - 10, BLEU, gain=bri, flick=0.75)
        _neon_txt(sc, E, 'À', ENSEIGNE - 64, 208, 23, DW - 10, BLEU, mort=True)
        sc.carte(E, d=DW - 10.05)
    else:
        _neon_txt(sc, None, 'À CÂLINS', ENSEIGNE, 208, 23, DW - 10, BLEU, gain=bri, flick=0.08)
    for sx in (-1, 1):
        _neon(sc, None, lambda N, sx=sx: N.poly(_coeur_pts(ENSEIGNE + sx * 205, 236, 14), '#ffffff'), (ENSEIGNE + sx * 205 - 18, 218, ENSEIGNE + sx * 205 + 18, 254),
              DW - 10, ROSE if sx < 0 else BLEU, gain=bri, contour=1.2, flick=0.04)
    sc.flaque(ENSEIGNE, DW - 30, 320, ROSE, 0.22 * bri, puls=(1.0, 0.04, 1.3, 0.0))
    sc.flaque(ENTREE, DW - 30, 200, JAUNE, 0.20 * bri)
    sc.flaque(MOUTON - 20, DW - 30, 220, BLEU, 0.18 * bri)
    # ---------------------------------------------------------------- les mascottes (d = 430) + projecteurs colorés
    for fn, x, c in ((_ourson, OURSON, ROSE), (_dino, DINO, BLEU), (_mouton, MOUTON, JAUNE)):
        T = fn(x)
        _eclaire(sc, T, 0.95, 0.70 if not peur else 0.55, 1.08, 0)
        if peur: T.degrade(T.x0, T.y0, T.x1, T.y1, 0.75, 0.42)
        T.ombre(T.x0, 0, T.x1, 12, 0.35, 5.0)
        sc.carte(T, d=D_MASC)
        sc.flaque(x, D_MASC - 14, 140, '#000000', 0.0)
        if not peur:
            _spot(sc, x, D_MASC - 2, 0.0, c, 0.10, 120.0)
            sc.flaque(x, D_MASC - 20, 150, c, 0.30)
        else:
            _spot(sc, x, D_MASC - 2, 0.0, '#8a5aff', 0.07, 80.0, flick=0.25, depuis_sol=True)
    yeux = [(OURSON - 25, 241), (OURSON + 29, 214), (DINO - 19.5, 250), (DINO + 19.5, 250), (MOUTON - 14, 122)]
    for i, (x, y) in enumerate(yeux):                                                     # reflets dans les yeux-boutons (rouges : inquiétant)
        if peur: _halo(sc, x, y, D_MASC - 1, 9, '#ff3a4a', 0.9, puls=(0.55, 0.45, 0.035, i * 1.7), flick=0.2)
        else: _halo(sc, x - 2, y + 3, D_MASC - 1, 3.2, '#ffffff', 0.5, puls=(0.9, 0.1, 0.05, i))
    # ---------------------------------------------------------------- tapis roulant du fond (d = 360) et machines
    def tapis(dd, y, vx, seed, couleur):
        F = Toile(0, 200, 0, y, 2.0)                                                       # châssis (fixe)
        for q in (18, 118): F.rect(q, 0, q + 7, y - 6, '#3a3446'); F.rect(q - 4, 0, q + 11, 3, '#2a2432')
        F.ligne([(25, 6), (118, y - 10)], '#3a3446', 1.6); F.ligne([(118, 6), (25, y - 10)], '#3a3446', 1.6)
        F.rect(0, y - 9, 200, y - 1.5, couleur); F.rect(0, y - 9, 200, y - 7.5, '#000000', 0.35); F.rect(0, y - 3, 200, y - 1.5, '#ffffff', 0.25)
        for q in range(0, 200, 10): F.ell(q + 5, y - 5.2, 2.2, 2.2, '#2a2432'); F.ell(q + 5, y - 5.2, 1.0, 1.0, '#8a8498')
        _eclaire(sc, F, 0.85, 0.75, 1.0, 0)
        sc.carte(F, 0, 0, dd, per=200)
        B = Toile(0, 48, y - 1.5, y, 3.0); B.rect(0, y - 1.5, 48, y, '#26222c')                 # bande (défile)
        for q in range(0, 48, 8): B.rect(q, y - 1.5, q + 1.2, y, '#4a4454')
        B.rect(0, y - 0.4, 48, y, '#5a5468', 0.7); B.im[..., :3] *= sc.mur(0.9)
        sc.carte(B, 0, y - 1.5, dd + 0.2, per=48, derive=(vx, 0.0))
        C = Toile(0, 640, y, y + 28, 2.0); _chargement(C, 0, 640, y, seed)                 # chargement (défile)
        _eclaire(sc, C, 0.92, 0.85, 1.04, 0)
        if peur: C.im[..., :3] *= 0.8
        sc.carte(C, 0, y, dd + 0.4, per=640, derive=(vx, 0.0))
        S = Toile(0, 200, 0, 6, 1.0); S.rect(0, 0, 200, 6, '#000000', 0.0)
    ya, yb = TAPIS_A['y'], TAPIS_B['y']
    tapis(TAPIS_A['d'], ya, TAPIS_A['vx'], 21, '#e86aa8')
    # machine EMBALLAGE (le tapis la traverse)
    mx = EMBALLAGE
    Ma = Toile(mx - 92, mx + 92, 0, 176, 1.8)
    Ma.rect(mx - 84, 0, mx + 84, 112, '#f2cf62'); Ma.degrade(mx - 84, 0, mx + 84, 112, 0.82, 1.06)
    Ma.rect(mx - 88, 108, mx + 88, 118, '#e2408e'); Ma.rect(mx - 84, 0, mx + 84, 6, '#5a4a2a')
    Ma.rect(mx - 60, ya - 6, mx + 60, ya + 36, '#1a1420')
    for q in range(16): Ma.rect(mx - 58 + q * 7.4, ya + 2, mx - 53 + q * 7.4, ya + 35, '#3a3048', 0.95)          # rideau de lanières
    Ma.rect(mx - 64, ya + 36, mx + 64, ya + 40, '#c8a040')
    for q in range(3): Ma.ell(mx - 50 + q * 50, 92, 9, 9, '#3a3040'); Ma.ell(mx - 50 + q * 50, 92, 6.5, 6.5, ['#ff5ab8', '#43e07a', '#4ab8ff'][q])
    Ma.rect(mx - 70, 118, mx + 70, 140, '#3a2a50'); _txt(Ma, 'EMBALLAGE', mx, 122, 13, '#ffffff')
    for sx in (-1, 1): Ma.rect(mx + sx * 52 - 6, 140, mx + sx * 52 + 6, 176, '#6a6478'); Ma.rect(mx + sx * 52 - 6, 140, mx + sx * 52 - 3, 176, '#ffffff', 0.18)
    _eclaire(sc, Ma, 0.9, 0.82, 1.04, 0)
    sc.carte(Ma, d=TAPIS_A['d'] - 4)
    for q in range(3): _halo(sc, mx - 50 + q * 50, 92, TAPIS_A['d'] - 5, 9, ['#ff5ab8', '#43e07a', '#4ab8ff'][q], 0.9 * bri, puls=(0.6, 0.4, 0.21, q * 2.1), choc_flick=True)
    # machine REMBOURRAGE (trémie de rembourrage)
    mx = REMBOURRAGE
    Mr = Toile(mx - 70, mx + 70, 0, 200, 1.8)
    for sx in (-1, 1): Mr.rect(mx + sx * 52 - 5, 0, mx + sx * 52 + 5, 92, '#5a5468')
    Mr.poly([(mx - 52, 150), (mx + 52, 150), (mx + 16, 100), (mx - 16, 100)], '#c8d4e0', 0.55)                   # trémie de verre
    r = rng(31)
    for i in range(22):
        a = r.random() * 6.283; rad = r.random()
        x = mx + (r.random() - 0.5) * 80 * (0.4 + 0.6 * (1 - rad)); y = 112 + 34 * r.random() ** 0.7
        if abs(x - mx) < 16 + (y - 100) * 0.72: Mr.ell(x, y, 8 + 4 * r.random(), 6 + 3 * r.random(), '#f8f6fc', 0.95, blur=1.0)
    Mr.poly([(mx - 52, 150), (mx + 52, 150), (mx + 16, 100), (mx - 16, 100)], '#ffffff', 0.10)
    Mr.ligne([(mx - 52, 150), (mx - 16, 100), (mx + 16, 100), (mx + 52, 150)], '#6a6478', 1.6)
    Mr.rect(mx - 56, 150, mx + 56, 156, '#e2408e')
    Mr.rect(mx - 20, 70, mx + 20, 100, '#f28ab8'); Mr.degrade(mx - 20, 70, mx + 20, 100, 0.85, 1.05)
    Mr.poly([(mx - 10, 70), (mx + 10, 70), (mx + 5, ya + 14), (mx - 5, ya + 14)], '#8a8498')
    Mr.ell(mx, 86, 8, 8, '#fff8ee'); Mr.ligne([(mx, 86), (mx + 5, 90)], '#2a1a2a', 1.2)
    Mr.rect(mx - 46, 160, mx + 46, 178, '#3a2a50'); _txt(Mr, 'REMBOURRAGE', mx, 163, 10, '#ffffff')
    Mr.rect(mx - 2, 178, mx + 2, 200, '#4a4458')
    _eclaire(sc, Mr, 0.9, 0.82, 1.04, 0)
    sc.carte(Mr, d=TAPIS_A['d'] - 4)
    # ---------------------------------------------------------------- grue (poutre d = 280) : caisse et étoile suspendues
    Gb = Toile(0, 400, 270, 294, 2.0)
    Gb.rect(0, 274, 400, 290, '#e8b830'); Gb.rect(0, 274, 400, 277, '#a07818'); Gb.rect(0, 287, 400, 290, '#a07818')
    for q in range(0, 400, 50): Gb.poly([(q, 277), (q + 12, 277), (q + 24, 287), (q + 12, 287)], '#2a2430', 0.85)
    Gb.rect(0, 290, 400, 294, '#3a3446')
    _eclaire(sc, Gb, 0.9, 0.85, 1.0, 0)
    sc.carte(Gb, 0, 270, D_GRUE, per=400)
    for x, fn, yc in ((GRUE_CAISSE, _caisse_pendue, 182.0), (GRUE_ETOILE, _etoile_pendue, 214.0)):
        Tr = Toile(x - 22, x + 22, 256, 276, 2.0)
        Tr.rect(x - 20, 258, x + 20, 274, '#4a4458'); Tr.rect(x - 20, 270, x + 20, 274, '#2a2432')
        for sx in (-1, 1): Tr.ell(x + sx * 13, 275, 4, 4, '#1a1820')
        Tr.rect(x - 6, 256, x + 6, 258, '#e8b830'); _eclaire(sc, Tr, 0.9, 0.85, 1.0, 0)
        sc.carte(Tr, d=D_GRUE - 0.5)
        P = fn(x, 262.0, yc); _eclaire(sc, P, 0.95, 0.85, 1.05, 0)
        if peur: P.im[..., :3] *= 0.75
        sc.carte(P, d=D_GRUE + 0.2, vent=1.1, inv=True)
    # ---------------------------------------------------------------- tapis du milieu (d = 220) et portique CONTRÔLE
    tapis(TAPIS_B['d'], yb, TAPIS_B['vx'], 47, '#4ab8ff')
    mx = CONTROLE
    Pq = Toile(mx - 44, mx + 44, 0, 104, 2.0)
    for sx in (-1, 1): Pq.rect(mx + sx * 36 - 4, 0, mx + sx * 36 + 4, 84, '#d8dce4'); Pq.rect(mx + sx * 36 - 4, 0, mx + sx * 36 - 1.5, 84, '#ffffff', 0.4)
    Pq.rect(mx - 42, 80, mx + 42, 96, '#d8dce4'); Pq.rect(mx - 38, 83, mx + 38, 93, '#2a2432')
    _txt(Pq, 'CONTRÔLE', mx, 84.5, 7, '#ffffff')
    Pq.ell(mx, 100, 5, 5, '#3a3446')
    _eclaire(sc, Pq, 0.92, 0.85, 1.04, 0)
    sc.carte(Pq, d=TAPIS_B['d'] - 3)
    cl = '#43e07a' if not peur else '#ff3a3a'
    _halo(sc, mx, 100, TAPIS_B['d'] - 4, 8, cl, 1.0, puls=(0.65, 0.35, 0.12, 0.0), flick=0.0 if not peur else 0.4, choc_flick=True)
    _halo(sc, mx, 60, TAPIS_B['d'] - 4, 40, cl, 0.18 * bri, puls=(0.65, 0.35, 0.12, 0.0), rx=34)
    # ---------------------------------------------------------------- caisses, palettes, bac de peluches (d 110..150)
    for (x, dd, kind) in ((-1160.0, 130.0, 'pile'), (-760.0, 112.0, 'bac'), (-60.0, 140.0, 'palette'), (520.0, 118.0, 'caisses')):
        Cs = Toile(x - 60, x + 60, 0, 90, 2.0)
        if kind == 'pile':
            _caisse(Cs, x - 46, 0, 46, 36, 1, 'FRAGILE'); _caisse(Cs, x + 2, 0, 40, 32, 2, None, fleche=True); _caisse(Cs, x - 30, 36, 44, 34, 4, 'JOUETS')
        elif kind == 'bac':
            Cs.rect(x - 44, 0, x + 44, 42, '#4a4458')
            r = rng(9)
            for i in range(26):
                xx, yy = x - 38 + 76 * r.random(), 30 + 22 * r.random(); c = _JOUETS[i % 6]
                _boule(Cs, xx, yy, 7 + 3 * r.random(), 6 + 3 * r.random(), c, 0.72, 1.2)
                if i % 3 == 0: Cs.ell(xx - 2, yy + 1, 0.9, 0.9, '#120e16'); Cs.ell(xx + 2, yy + 1, 0.9, 0.9, '#120e16')
            Cs.rect(x - 46, 0, x + 46, 40, '#4a4458'); Cs.degrade(x - 46, 0, x + 46, 40, 0.75, 1.0)
            for q in range(-40, 44, 8): Cs.rect(x + q, 4, x + q + 1.4, 38, '#2a2632')
            for yy in (4, 21, 38): Cs.rect(x - 46, yy - 1, x + 46, yy + 1, '#6a6478')
            Cs.rect(x - 22, 14, x + 22, 26, '#f6eef8'); _txt(Cs, 'PELUCHES', x, 16, 7, '#c23a7e')
        elif kind == 'palette':
            Cs.rect(x - 50, 0, x + 50, 8, '#a8845a'); Cs.rect(x - 50, 3, x + 50, 5, '#000000', 0.35)
            for q in (-46, -6, 34): Cs.rect(x + q, 0, x + q + 12, 8, '#8a6a44')
            for (bx, by, bw, bh, c) in ((-48, 8, 32, 26, '#ff7ab8'), (-14, 8, 30, 24, '#7cc8ff'), (18, 8, 30, 28, '#ffd25a'), (-34, 34, 34, 24, '#8ee0b0'), (2, 32, 30, 22, '#ff7ab8')):
                _carton(Cs, x + bx, by, bw, bh, c)
            Cs.rect(x - 49, 8, x + 49, 60, '#ffffff', 0.10, 'atop'); Cs.poly([(x - 40, 8), (x - 28, 8), (x + 10, 60), (x - 2, 60)], '#ffffff', 0.10, 'atop')
        else:
            _caisse(Cs, x - 50, 0, 54, 44, 5, 'PELUCHES'); _caisse(Cs, x + 8, 0, 34, 28, 6, None); _carton(Cs, x + 10, 28, 26, 18, '#4ab8ff')
        _eclaire(sc, Cs, 0.92, 0.80, 1.04, 0)
        if peur: Cs.im[..., :3] *= 0.8
        sc.carte(Cs, d=dd)
    # ---------------------------------------------------------------- BALCON DU VOCAL (x 840..1200, plancher y = 96)
    bx0, bx1 = BAL_X[0] - 20, BAL_X[1] + 20
    Bf = Toile(bx0, bx1, 0, 246, 1.8)                                                      # fond (d = 60) : réserve dessous, cabine dessus
    Bf.rect(bx0, 0, bx1, 72, '#3e3448')
    for yy in (24, 48):
        Bf.rect(bx0 + 10, yy - 2, bx1 - 10, yy, '#6a6478')
    r = rng(17)
    for yy in (0, 24, 48):
        x = bx0 + 14
        while x < bx1 - 40:
            w = 14 + 14 * r.random(); h = 12 + 8 * r.random()
            if not (1080 < x < 1150): _carton(Bf, x, yy, w, min(h, 21), _JOUETS[int(r.random() * 6)], logo=False)
            x += w + 4 + 8 * r.random()
    Bf.rect(1088, 0, 1146, 62, '#5a4a6a'); Bf.rect(1092, 0, 1142, 58, '#2a2234'); Bf.rect(1094, 44, 1140, 54, '#f6eef8'); _txt(Bf, 'RÉSERVE', 1117, 46, 6, '#3a2a44')
    Bf.rect(bx0, 72, bx1, 93, '#16121c')
    for q in np.arange(bx0 + 20, bx1, 60.0): Bf.rect(q - 4, 72, q + 4, 93, '#241e2c')
    Bf.rect(bx0, 93, bx1, 97, '#7a748a'); Bf.rect(bx0, 96, bx1, 97, '#aaa4ba')                              # plancher vu de dessus (bande fine)
    Bf.rect(bx0, 97, bx1, 246, '#2c2a5a')                                                  # cabine insonorisée : mousse acoustique
    for i, x in enumerate(np.arange(bx0 + 4, bx1 - 4, 22.0)):
        for j, y in enumerate(np.arange(100, 240, 22.0)):
            Bf.rect(x, y, x + 20, y + 20, '#34326a'); Bf.poly([(x, y), (x + 20, y), (x + 10, y + 10)], '#26245a', 0.9) if (i + j) % 2 else Bf.poly([(x, y), (x, y + 20), (x + 10, y + 10)], '#26245a', 0.9)
    Bf.rect(bx0, 240, bx1, 246, '#1c1a3a')
    for sx in (-1, 1):                                                                     # enceintes
        ex_ = ECRAN + sx * 150
        Bf.rect(ex_ - 22, 104, ex_ + 22, 190, '#141218'); Bf.rect(ex_ - 22, 186, ex_ + 22, 190, '#3a3644')
        for (yy, rr) in ((168, 12), (128, 17)): Bf.ell(ex_, yy, rr, rr, '#2a2832'); Bf.ell(ex_, yy, rr * 0.7, rr * 0.7, '#0c0a10'); Bf.ell(ex_, yy, rr * 0.22, rr * 0.22, '#4a4656')
    sx0, sx1, sy0, sy1 = ECRAN - 92, ECRAN + 92, 116, 206                                  # écran « VOCAL GÉNÉRAL »
    Bf.rect(sx0 - 5, sy0 - 5, sx1 + 5, sy1 + 5, '#0c0a10')
    _eclaire(sc, Bf, 0.85, 0.75, 1.0, 0)
    Bf.rect(sx0, sy0, sx1, sy1, '#2b2d31'); Bf.rect(sx0, sy1 - 16, sx1, sy1, '#1e1f22')
    _txt(Bf, 'VOCAL GÉNÉRAL', ECRAN - 12, sy1 - 12, 8, '#f2f3f5')
    Bf.poly([(sx0 + 8, sy1 - 9), (sx0 + 12, sy1 - 9), (sx0 + 17, sy1 - 5), (sx0 + 17, sy1 - 13), (sx0 + 12, sy1 - 9)], '#b5bac1')
    for i, (c, w) in enumerate((('#f27ab4', 46), ('#7cc8ff', 34), ('#ffd25a', 52), ('#8ee0b0', 40))):
        yy = sy1 - 30 - i * 19
        if i == 0: Bf.ell(sx0 + 18, yy, 8.4, 8.4, VERT_VOC)
        Bf.ell(sx0 + 18, yy, 6.6, 6.6, c); Bf.ell(sx0 + 18, yy + 1.2, 2.6, 2.6, '#ffffff', 0.7); Bf.ell(sx0 + 18, yy - 3.2, 4.2, 2.4, '#ffffff', 0.7)
        Bf.rect(sx0 + 32, yy - 2.5, sx0 + 32 + w, yy + 2.5, '#dbdee1' if i == 0 else '#949ba4')
        if i == 0:
            for q in range(5): Bf.rect(sx0 + 96 + q * 6, yy - 1 - 3 * abs(math.sin(q * 1.7)), sx0 + 99 + q * 6, yy + 1 + 3 * abs(math.sin(q * 1.7)), VERT_VOC)
    Bf.rect(sx0, sy0, sx1, sy0 + 12, '#232428'); Bf.ell(sx1 - 14, sy0 + 6, 4, 4, '#f23f43'); Bf.ell(sx1 - 28, sy0 + 6, 4, 4, '#4e5058')
    sc.carte(Bf, d=BAL_DF); sc.fen([(sx0, sy0, sx1, sy1, True)], BAL_DF)
    _halo(sc, sx0 + 18, sy1 - 30, BAL_DF - 0.5, 12, VERT_VOC, 1.0, puls=(0.55, 0.45, 0.45, 0.0), choc_flick=True)     # anneau vert : quelqu'un parle
    _halo(sc, ECRAN, (sy0 + sy1) / 2, BAL_DF - 0.6, 70, '#7c8cff', 0.20 * bri + 0.08, rx=120, puls=(0.9, 0.1, 0.07, 0.0))
    _neon(sc, Bf, lambda N: _txt(N, 'VOCAL', ECRAN + 14, 214, 20, '#ffffff', 1.0, 'Bangers-Regular.ttf'), (ECRAN - 40, 214, ECRAN + 68, 234), BAL_DF, VERT_VOC,
          gain=0.9 * bri + 0.1, contour=1.2, flick=0.06 if not peur else 0.5)
    _neon(sc, None, lambda N: N.ligne([(ECRAN - 46 + 8 * math.cos(a), 224 + 8 * math.sin(a)) for a in np.linspace(0, 6.3, 30)], '#ffffff', 1.6), (ECRAN - 56, 214, ECRAN - 36, 234),
          BAL_DF, VERT_VOC, gain=0.9 * bri + 0.1, puls=(0.6, 0.4, 0.45, 0.0))
    # plancher du balcon vu de (un peu) dessus : bandes fines (invisibles d'en bas, cachées par le bord avant)
    for dd in (40.0, 20.0, 0.0):
        Pl = Toile(bx0, bx1, 90, 96, 1.6); Pl.rect(bx0, 90, bx1, 96, '#8a849a')
        for q in np.arange(bx0, bx1, 6.0): Pl.rect(q, 90, q + 1.0, 96, '#000000', 0.25)
        _eclaire(sc, Pl, 0.9, 0.85, 1.0, 0); sc.carte(Pl, d=dd)
    # micro sur pied + ballons aux deux bouts
    Mi = Toile(MICRO - 12, MICRO + 12, BAL_Y, BAL_Y + 42, 3.0)
    Mi.ell(MICRO, BAL_Y + 1, 8, 1.6, '#1a1820'); Mi.rect(MICRO - 0.8, BAL_Y, MICRO + 0.8, BAL_Y + 30, '#2a2832')
    Mi.ligne([(MICRO, BAL_Y + 30), (MICRO + 7, BAL_Y + 35)], '#2a2832', 1.4); Mi.ell(MICRO + 8, BAL_Y + 36.5, 2.6, 3.6, '#4a4656'); Mi.ell(MICRO + 7.4, BAL_Y + 37.5, 1.2, 1.4, '#9a96a8', 0.7)
    _eclaire(sc, Mi, 0.9, 0.85, 1.05, 0); sc.carte(Mi, d=36.0)
    for i, x in enumerate((BAL_X[0] - 14, BAL_X[1] + 14)):
        Bl = Toile(x - 22, x + 22, BAL_Y + 18, BAL_Y + 92, 2.0)
        for q, (dx, h_, c) in enumerate(((-9, 74, '#ff7ab8'), (6, 80, '#7cc8ff'), (0, 66, '#ffd25a'))):
            Bl.ligne([(x, BAL_Y + 24), (x + dx, BAL_Y + h_ - 8)], '#f4f0f8', 0.5)
            _boule(Bl, x + dx, BAL_Y + h_, 8, 9.2, c, 0.72, 1.3); Bl.poly([(x + dx - 1.5, BAL_Y + h_ - 9.5), (x + dx + 1.5, BAL_Y + h_ - 9.5), (x + dx, BAL_Y + h_ - 7.5)], c)
        _eclaire(sc, Bl, 0.95, 0.9, 1.05, 0); sc.carte(Bl, d=BAL_DA + 2, flotte=(1.6, 90 + 13 * i, i * 2.0), vent=0.5, pied=0.0)
    # escalier (vu de profil, d = 24) et sa rampe
    e0, e1 = ESC; n = 12; run = (e1 - e0) / n; rise = BAL_Y / n
    Es = Toile(e0 - 6, e1 + 8, 0, BAL_Y + 36, 2.0)
    prof = [(e0, 0.0)]
    for i in range(n): prof += [(e0 + i * run, (i + 1) * rise), (e0 + (i + 1) * run, (i + 1) * rise)]
    Es.poly(prof + [(e1, BAL_Y - 10), (e0 + 10, 0.0)], '#6a6478')
    for i in range(n): Es.rect(e0 + i * run, (i + 1) * rise - 1.6, e0 + (i + 1) * run + 1.5, (i + 1) * rise, '#e8b830')
    Es.poly([(e0 - 2, 0), (e0 + 14, 0), (e1 + 2, BAL_Y - 8), (e1 + 2, BAL_Y - 18)], '#4a4458')
    for i in range(0, n + 1, 3):
        x = e0 + i * run; y = i * rise
        Es.rect(x - 1, y, x + 1, y + 30, '#3a3446')
    Es.ligne([(e0 - 1, 30), (e1 + 1, BAL_Y + 30)], '#e26aa4', 2.2)
    _eclaire(sc, Es, 0.9, 0.82, 1.04, 0)
    sc.carte(Es, d=24.0)
    sc.info['reperes']['escalier'] = ESC
    # bord avant du balcon (d = -12, DEVANT les persos du sol) : poutre, poteaux, garde-corps aux deux bouts, néon rose
    Av = Toile(bx0, bx1, 0, BAL_Y + 30, 2.0)
    for x in (BAL_X[0] + 4, BAL_X[1] - 4):
        Av.rect(x - 7, 0, x + 7, 82, '#b85a8e'); Av.rect(x - 7, 0, x - 3, 82, '#ffffff', 0.18); Av.rect(x + 3, 0, x + 7, 82, '#000000', 0.25)
        for q in range(0, 16, 4): Av.poly([(x - 7, q), (x + 7, q + 4), (x + 7, q + 6), (x - 7, q + 2)], '#2a2430', 0.8)
    Av.rect(bx0, 80, bx1, BAL_Y, '#4a3a5a'); Av.rect(bx0, BAL_Y - 3.5, bx1, BAL_Y, '#e8b830')
    for q in np.arange(bx0, bx1, 10.0): Av.poly([(q, BAL_Y - 3.5), (q + 4, BAL_Y - 3.5), (q + 7, BAL_Y), (q + 3, BAL_Y)], '#2a2430', 0.85)
    Av.rect(bx0, 80, bx1, 82, '#000000', 0.35)
    for (a, b) in ((bx0, bx0 + 50), (bx1 - 50, bx1)):
        for x in (a + 2, b - 2): Av.rect(x - 1.4, BAL_Y, x + 1.4, BAL_Y + 26, '#3a3446')
        Av.rect(a, BAL_Y + 24, b, BAL_Y + 27, '#e26aa4'); Av.rect(a, BAL_Y + 12, b, BAL_Y + 13.4, '#3a3446')
    _eclaire(sc, Av, 0.9, 0.85, 1.04, 0)
    sc.carte(Av, d=BAL_DA)
    Nb = Toile(bx0, bx1, 70, 92, 1.4); Nb.rect(bx0 + 6, 83.2, bx1 - 6, 84.8, '#ffffff')
    g = cv2.GaussianBlur(Nb.im[..., 3], (0, 0), 3.0); Nb.im[..., :3] = (Nb.im[..., :3] * 0.6 + g[..., None] * col(ROSE) * 1.5 + Nb.im[..., 3:] * col(ROSE) * 0.4) * bri; Nb.im[..., 3] = 1
    sc.carte(Nb, d=BAL_DA - 0.3, add=True, brume=False, puls=(1.0, 0.04, 1.0, 2.0), flick=0.04 if not peur else 0.35, choc_flick=True)
    sc.flaque((BAL_X[0] + BAL_X[1]) / 2, 20, 260, ROSE, 0.16 * bri)
    _spot(sc, ECRAN - 60, 30, BAL_Y, ROSE if not peur else '#8a5aff', 0.07 * bri, 110, flick=0.0 if not peur else 0.3)
    # ---------------------------------------------------------------- plafond : poutres, lampes d'usine, fanions
    for dd in (130.0, 330.0):
        Tt = Toile(0, 240, 262, 300, 1.6)
        Tt.rect(0, 294, 240, 300, '#3a3446'); Tt.rect(0, 262, 240, 267, '#3a3446')
        for q in range(0, 240, 30): Tt.ligne([(q, 267), (q + 15, 294), (q + 30, 267)], '#3a3446', 1.8)
        _eclaire(sc, Tt, 0.8, 0.8, 1.0, 0); sc.carte(Tt, 0, 262, dd, per=240)
    on_k = (lambda k: True) if not peur else (lambda k: k in (-2, 3))
    for k in range(-5, 6):
        _lampe_usine(sc, k * 380.0 + 40, 150.0, on_k(k), flick=(0.0 if not peur else 0.65) if k % 4 else (0.35 if not peur else 0.8), g=0.30)
        _lampe_usine(sc, k * 380.0 + 230, 330.0, not peur or k == 0, flick=0.0 if not peur else 0.5, g=0.24, cone=not peur)
    for dd, per, ph in ((200.0, 300.0, 0), (360.0, 260.0, 3)):                           # fanions (ils se balancent)
        Fa = Toile(0, per, 226, 268, 1.8)
        pts = [(per * i / 30, 262 - 12 * math.sin(math.pi * i / 30)) for i in range(31)]
        Fa.ligne(pts, '#e8e0f0', 0.7)
        for i in range(1, 15):
            x, y = pts[i * 2]; c = _JOUETS[(i + ph) % 6]
            Fa.poly([(x - 6, y), (x + 6, y), (x, y - 14)], c); Fa.poly([(x - 6, y), (x, y), (x, y - 14)], '#000000', 0.12)
        _eclaire(sc, Fa, 0.95, 0.85, 1.05, 0)
        if peur: Fa.im[..., :3] *= 0.7
        sc.carte(Fa, 0, 226, dd, per=per, vent=0.9, inv=True)
    if peur:                                                                               # gyrophares rouges
        for (x, dd, y) in ((ENTREE + 120, DW - 2, 170.0), (BAL_X[1] - 10, BAL_DF - 1, 232.0), (-60.0, DPASS - 2, 196.0)):
            _halo(sc, x, y, dd, 9, '#ff2a2a', 1.0, puls=(0.5, 0.5, 0.30, x * 0.01), choc_flick=True)
            _halo(sc, x, y - 20, dd - 0.5, 80, '#ff2a2a', 0.22, puls=(0.5, 0.5, 0.30, x * 0.01), rx=140)
    sc.sol(M.matiere('metal', 512, teinte='#3e3850', panneaux=2, rouille=0.05), tk=1.6, plafond=True, h=HC)
    # ---------------------------------------------------------------- sol : béton peint poli, allée rose, lignes de sécurité, jouets perdus
    S_ = Toile(-2700, 2700, -290, 470, 0.8)
    _sol_bruit(S_, 7, 0.16, (40, 30, 50))
    S_.rect(-2700, 430, 2700, 470, '#000000', 0.42, blur=6.0)                               # pied du mur
    S_.rect(-2700, -30, 2700, 50, '#f0a0c8', 0.30, blur=1.0)                                # allée rose
    for v in (-30.0, 50.0):
        for q in range(-2700, 2700, 24): S_.rect(q, v - 1.2, q + 13, v + 1.2, '#fff4fa', 0.55)
    for v in (TAPIS_B['d'] - 26, TAPIS_B['d'] + 24, TAPIS_A['d'] - 26):                    # lignes jaunes le long des tapis
        S_.rect(-2700, v - 2.2, 2700, v + 2.2, '#f2c84a', 0.7)
        for q in range(-2700, 2700, 30): S_.poly([(q, v - 2.2), (q + 8, v - 2.2), (q + 14, v + 2.2), (q + 6, v + 2.2)], '#2a2430', 0.45)
    for dd in (TAPIS_A['d'], TAPIS_B['d']): S_.rect(-2700, dd - 10, 2700, dd + 8, '#000000', 0.35, blur=5.0)
    for (x, dd) in ((-1160, 130), (-760, 112), (-60, 140), (520, 118)): S_.ell(x, dd - 4, 64, 14, '#000000', 0.35, blur=6.0)
    for x in (OURSON, DINO, MOUTON): S_.ell(x, D_MASC - 6, 120, 22, '#000000', 0.40, blur=10.0)
    S_.rect(BAL_X[0] - 20, BAL_DA - 6, BAL_X[1] + 20, BAL_DF + 4, '#000000', 0.48, blur=8.0)   # sous le balcon
    S_.ell(ENTREE, DW - 50, 110, 40, '#f6c8e0', 0.25, blur=6.0)                             # paillasson d'entrée
    for (x, dd, c) in ((-180.0, 70.0, '#3a1c24'), (760.0, -120.0, '#2a1c2a')):              # taches (inquiétant)
        S_.ell(x, dd, 26, 9, c, 0.35, blur=4.0); S_.ell(x + 18, dd - 4, 9, 4, c, 0.3, blur=2.0)
    r = rng(44)
    for i in range(70):                                                                    # rembourrage, confettis, petits cubes perdus
        x = -1500 + 3000 * r.random(); dd = -240 + 400 * r.random()
        if -40 < dd < 56: continue
        k_ = r.random()
        if k_ < 0.4: S_.ell(x, dd, 3.5 + 2 * r.random(), 2.2, '#f6f2fa', 0.8, blur=0.8)
        elif k_ < 0.8: S_.rect(x, dd, x + 2.2, dd + 1.6, _JOUETS[i % 6], 0.9)
        else: S_.rect(x, dd, x + 5, dd + 4, _JOUETS[i % 6], 0.95); S_.rect(x, dd, x + 5, dd + 1, '#000000', 0.3)
    dal = M.matiere('dalles', 1024, teinte='#bab0c0', teinte2='#aea6ba', nx=4, ny=4, joint=2, var=0.05, decale=False, poli=0.9)
    sc.sol(dal, tk=2.4, trace=S_, reflet=0.24 if not peur else 0.30, reflet_d=DW)
    # ---------------------------------------------------------------- premier plan (flou, BAS : ne cache pas les persos)
    Fp = Toile(-700, -580, 0, 22, 2.0)
    for (x, s, c) in ((-668, 1.5, '#ff7ab8'), (-646, 1.3, '#7cc8ff'), (-626, 1.1, '#ffd25a')): _jouet(Fp, x, 0, 'cube', c, s)
    _jouet(Fp, -606, 0, 'balle', '#8ee0b0', 1.2)
    _eclaire(sc, Fp, 0.9, 0.8, 1.05, 0); sc.carte(Fp, d=-110.0)
    Fq = Toile(270, 330, 0, 18, 2.0); _jouet(Fq, 286, 0, 'ours', '#c8a0ff', 0.95); _jouet(Fq, 312, 0, 'canard', '#ffd84a', 1.0)
    _eclaire(sc, Fq, 0.9, 0.8, 1.05, 0); sc.carte(Fq, d=-140.0)
    Fb = Toile(0, 420, 136, 172, 1.2)                                                      # fanions au premier plan (haut de l'image)
    pts = [(420 * i / 30, 168 - 14 * math.sin(math.pi * i / 30)) for i in range(31)]; Fb.ligne(pts, '#e8e0f0', 0.9)
    for i in range(1, 15):
        x, y = pts[i * 2]; Fb.poly([(x - 8, y), (x + 8, y), (x, y - 18)], _JOUETS[(i + 2) % 6])
    _eclaire(sc, Fb, 0.75, 0.75, 0.95, 0)
    Fb.im[..., :3] *= 0.8 if not peur else 0.5
    sc.carte(Fb, 0, 136, -110.0, per=420, vent=0.8, inv=True)
    # ---------------------------------------------------------------- air : poussière dans la lumière, confettis, brume
    sc.particules('poussiere', 34, 1300, (6, 280), (40, 440), '#fff0f8', 1.0, (0.10, 0.03), 0.32 if not peur else 0.22)
    if not peur:
        sc.particules('feuilles', 14, 1300, (20, 290), (30, 420), '#ff8ac0', 0.9, (0.04, -0.20), 0.8)
        sc.particules('feuilles', 14, 1300, (20, 290), (30, 420), '#7cc8ff', 0.9, (-0.03, -0.18), 0.8)
    else:
        sc.particules('volutes', 12, 1800, (0, 60), (60, 440), '#0c0814', 80.0, (0.10, 0.0), 0.26)
    sc.info.update(x=(-1200.0, 1200.0), poussiere='#c8bcd0', sol='dur')
    return sc.fini()
