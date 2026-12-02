"""Décors intérieurs du film (D3 #général, D4 le couloir, D5 #bienvenue), même style que la cour (engine/decor_ecole.py) :
une école en papier et en carton façon livre animé, peinte procéduralement en calques à des profondeurs réelles, flou de
profondeur (seul le plan des persos est net). Design original, rien d'un jeu existant (et rien de Paper Afterbell).

Vues (variante 'ecole.<vue>.<lumière>', ou decor_interieurs.bg(vue, lumiere)) :
  general      D3 #général, axe principal : canapé moutarde face caméra, fenêtres sur la cour (à gauche), tableau
               « BON ANNIV' », guirlandes, banderole JOYEUX ANNIVERSAIRE, gâteau en papier, bouton rouge « APPUYER ICI »
  tele         D3 contrechamp : la vieille télé sur son meuble (écran remplaçable : ecran(D, …)), étagères, porte du couloir ;
               dos du canapé en premier plan : premier_plan(D, n, 'tele', objets=[('canape_dos', 0, -14)])
  couloir      D4 le couloir de profil : casiers, fenêtres ouvertes sur la lune, gyrophares d'alarme (alarme(D, …))
  couloir_axe  D4 le couloir dans l'axe : casiers des deux côtés en perspective, porte vitrée au bout (on voit à travers)
  bienvenue    D5 #bienvenue, le premier salon archivé : classe poussiéreuse, lampe chaude, rayon de lumière
Lumières : general/tele : soir, noir, jour ; couloir/couloir_axe : lune ; bienvenue : lampe, neuve (flash-back sépia clair).
Effets : ecran (télé), alarme (pulsation), poussiere (rayon de lumière), tableau (craie qui s'écrit), premier_plan (canapé de
dos, porte vitrée, pupitres…), grain (vieux film, flash-back).

Même monde, même caméra et même loi de distance que la cour (x à droite, y en haut, d = profondeur derrière le plan des persos,
Evan ≈ 33 px monde) : la profondeur des persos (a.d) et leur flou suivent le décor (render.depth_cam reconnaît 'ecole.').
Éclairage : les cartes sont peintes une fois (albedo), puis éclairées par lumière (ambiance + lampes ponctuelles + taches de
lune/soleil par les fenêtres, éléments émissifs non éclairés) : les lumières d'une vue ont le même dessin (fondus sans saut).
S'enregistre dans backdrop.py (une ligne). Voir engine/README.md, section « Décors intérieurs ».
"""
import math, os, hashlib, json
import numpy as np
import cv2
from .gfx import W, H, nfbm, smoothstep, hexc, rng, glow
from . import paths
from . import decor_ecole as de
from .decor_ecole import Card, C, F32, lit, Proj, coc, soft_blur, mip, _over, _over4, _draw_front, _draw_quad

VERSION = 5                      # à augmenter quand la peinture change (invalide le cache)
CACHE = paths.CACHE

# ------------------------------------------------------------------ géométrie des salles (px monde)
# x0..x1 murs latéraux, h plafond, dm mur du fond, dn bord avant (derrière la caméra)
SALLE = {
    'general': dict(x0=-560.0, x1=560.0, h=200.0, dm=150.0, dn=-170.0),
    'tele': dict(x0=-560.0, x1=560.0, h=200.0, dm=130.0, dn=-170.0),
    'couloir': dict(x0=-1500.0, x1=1500.0, h=180.0, dm=60.0, dn=-170.0),
    'couloir_axe': dict(x0=-100.0, x1=100.0, h=180.0, dm=720.0, dn=-170.0),
    'bienvenue': dict(x0=-520.0, x1=520.0, h=190.0, dm=160.0, dn=-170.0),
}
VUES = tuple(SALLE)
LUMIERES = {'general': ('soir', 'noir', 'jour'), 'tele': ('soir', 'noir', 'jour'), 'couloir': ('lune',),
            'couloir_axe': ('lune',), 'bienvenue': ('lampe', 'neuve')}
LUM_DEFAUT = {'general': 'soir', 'tele': 'soir', 'couloir': 'lune', 'couloir_axe': 'lune', 'bienvenue': 'lampe'}

# repères utiles aux scènes (monde)
GEN_FENETRES = [(-480.0, -360.0, 54.0, 162.0), (-320.0, -200.0, 54.0, 162.0)]       # fenêtres sur la cour (x0, x1, y0, y1), d = 150
GEN_CANAPE = dict(x0=-84.0, x1=84.0, d=46.0, assise=13.0)       # canapé face caméra : persos assis a.d = 44, y = 13, x -70…70
GEN_BOUTON = dict(x=318.0, y=47.0, d=150.0)                      # bouton « APPUYER ICI » (perso qui appuie : a.d ≈ 146)
GEN_GATEAU = dict(x=228.0, d=70.0)
TELE_ECRAN = dict(x0=-27.0, x1=19.0, y0=37.0, y1=73.0, d=107.0)  # écran de la télé (vue 'tele')
TELE = dict(x=0.0, d=108.0)
CANAPE_DOS = dict(x0=-84.0, x1=84.0, assise=13.0, dossier=31.0)  # dos du canapé (premier plan 'canape_dos')
COUL_FENETRES = [(-1160.0, -1040.0), (-770.0, -650.0), (-380.0, -260.0), (10.0, 130.0), (400.0, 520.0), (790.0, 910.0), (1180.0, 1300.0)]
COUL_PORTE = dict(x0=-62.0, x1=62.0, y0=0.0, y1=150.0, d=720.0)   # porte vitrée au bout (vue 'couloir_axe')
BV_TABLEAU = dict(x0=-160.0, x1=160.0, y0=62.0, y1=148.0, d=160.0)
GEN_TABLEAU = dict(x0=-118.0, x1=118.0, y0=72.0, y1=146.0, d=150.0)
BV_LAMPE = dict(x=0.0, y=146.0, d=70.0)
TABLEAUX = {'bienvenue': BV_TABLEAU, 'general': GEN_TABLEAU}

# ------------------------------------------------------------------ palettes
PB = dict(pencil='#2c2140', paper='#f2e8d4', ruled='#7d9ad6', margin='#e0605e', card='#c88f58', card2='#9a6a42',
          flute='#7a5434', face='#ffffff', face_top='#ffffff', rim='#fff4dc', rim_k=0.20, glass='#9fb8e8', chalk='#f4f2ea',
          interior='#ffc070', win_lit='#ffd27e', win_dark='#4a4080', bokeh=0.6, shadow='#5a4a6a')

# éclairage par (vue, lumière) : amb = multiplicateur d'ambiance ; pts = lampes (x, y, d, couleur, intensité, rayon) ;
# fen = taches de lumière par les fenêtres (couleur, intensité, direction) ; ext = lumière du dehors (palette de la cour)
LUM = {
    ('general', 'soir'): dict(amb='#b8988a', ext='crepuscule', lampes=True,
                              pts=[(-190, 176, 80, '#ffc070', 0.36, 220), (190, 176, 80, '#ffc070', 0.36, 220),
                                   (-150, 60, 60, '#ffb060', 0.30, 150), (-340, 110, 150, '#a08ad8', 0.30, 170)],
                              fen=('#ffb8a0', 0.22, (0.35, -1.0, -0.75))),
    ('general', 'noir'): dict(amb='#7484be', ext='nuit', lampes=False,
                              pts=[(0, 40, -260, '#9db4e0', 0.30, 380), (0, 30, 60, '#8ea6dc', 0.18, 260)],
                              fen=('#bcd0ff', 0.62, (0.35, -1.0, -0.75))),
    ('general', 'jour'): dict(amb='#e0dad0', ext='aube', lampes=False,
                              pts=[(-340, 110, 150, '#fff4dc', 0.20, 260), (0, 150, 0, '#ffffff', 0.05, 500)],
                              fen=('#fff0c8', 0.32, (0.45, -1.0, -0.80))),
    ('tele', 'soir'): dict(amb='#b8988a', ext='crepuscule', lampes=True,
                           pts=[(-190, 176, 30, '#ffc070', 0.34, 220), (190, 176, 30, '#ffc070', 0.34, 220),
                                (240, 70, 100, '#ffb060', 0.30, 140)],
                           fen=('#ffb8a0', 0.18, (-0.25, -0.30, 1.0)), fen_src=[(-430.0, -300.0, 54.0, 162.0, -230.0), (-260.0, -130.0, 54.0, 162.0, -230.0)]),
    ('tele', 'noir'): dict(amb='#7484be', ext='nuit', lampes=False,
                           pts=[(-4, 56, 98, '#9ab0d8', 0.42, 150), (0, 40, -200, '#8ea6dc', 0.15, 300)],
                           fen=('#bcd0ff', 0.55, (-0.25, -0.30, 1.0)), fen_src=[(-430.0, -300.0, 54.0, 162.0, -230.0), (-260.0, -130.0, 54.0, 162.0, -230.0)]),
    ('tele', 'jour'): dict(amb='#e0dad0', ext='aube', lampes=False, pts=[(0, 150, 0, '#ffffff', 0.05, 500)],
                           fen=('#fff0c8', 0.30, (-0.25, -0.30, 1.0)), fen_src=[(-430.0, -300.0, 54.0, 162.0, -230.0), (-260.0, -130.0, 54.0, 162.0, -230.0)]),
    ('couloir', 'lune'): dict(amb='#8090c8', ext='nuit', lampes=False,
                              pts=[(0, 60, -220, '#8ea6dc', 0.16, 420)],
                              fen=('#c4d6ff', 0.62, (0.30, -1.0, -0.55))),
    ('couloir_axe', 'lune'): dict(amb='#8090c8', ext='nuit', lampes=False,
                                  pts=[(0, 80, 760, '#ffc070', 0.55, 160), (0, 60, -150, '#8ea6dc', 0.14, 300)],
                                  fen=('#c4d6ff', 0.55, (1.0, -0.65, -0.25))),
    ('bienvenue', 'lampe'): dict(amb='#7e6f72', ext=None, lampes=True,
                                 pts=[(0, 146, 70, '#ffc070', 1.00, 190), (0, 40, 40, '#ffb060', 0.35, 150),
                                      (-330, 110, 160, '#90a8e0', 0.22, 160)],
                                 fen=('#a8c0f0', 0.30, (0.35, -1.0, -0.75)), poussiere=True),
    ('bienvenue', 'neuve'): dict(amb='#d6ccbc', ext=None, lampes=False,
                                 pts=[(-330, 110, 160, '#fff4dc', 0.22, 240), (0, 150, 0, '#ffffff', 0.04, 500)],
                                 fen=('#fff0c8', 0.35, (0.45, -1.0, -0.80)), sepia=True),
}
# ciel peint dans les fenêtres (haut, bas) par lumière ; lune dessinée dans la fenêtre ?
CIEL_FEN = {'soir': ('#4a3a86', '#f2a07a', False), 'noir': ('#0e1a46', '#3c5aa0', True), 'jour': ('#7fb0ec', '#e8f0fa', False),
            'lune': ('#0e1a46', '#3c5aa0', True), 'lampe': ('#0e1a46', '#3c5aa0', True), 'neuve': ('#a8c8f0', '#f4f2ea', False)}


def spec_lum(vue, lum):
    s = LUM[(vue, lum)]
    p = dict(PB)
    p.update(lum=lum, vue=vue, lampes=s['lampes'], poussiere=s.get('poussiere', False), neuf=(lum == 'neuve'),
             ciel=CIEL_FEN[lum])
    return s, p


# ------------------------------------------------------------------ carte avec zones émissives (non éclairées)
class ICard(Card):
    def __init__(self, x0, x1, y0, y1, k, geo, lw=1.0, la=1.0):
        super().__init__(x0, x1, y0, y1, k, lw, la)
        self.U = np.zeros((self.h, self.w), F32)
        self.geo = geo                      # ('front', d) | ('side', x, face) | ('bottom', y) | ('floor',) | ('none',)
        self.post = []                      # fonctions appelées après l'éclairage (lueurs)

    def emit(self, mk, col, a=1.0, grain=0.0):
        self.comp(mk, col, a, 'over', grain)
        m, x0, y0 = mk
        r = self._roi(x0, y0, m.shape[1], m.shape[0])
        if r is None: return
        X0, Y0, X1, Y1 = r
        u = self.U[Y0:Y1, X0:X1]
        np.maximum(u, m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * a, out=u)

    def emit_poly(self, pts, col, a=1.0, grain=0.0):
        mk = self.mask_poly(self.TP(pts)); self.emit(mk, col, a, grain); return mk

    def emit_ellipse(self, x, y, rx, ry, col, a=1.0):
        cx, cy = self.T(x, y)
        mk = self.mask_ellipse(cx, cy, rx * self.k, ry * self.k); self.emit(mk, col, a); return mk

    def glow_add(self, x, y, rx, ry, col, a):
        """lueur additive (après éclairage)"""
        def f(c=self):
            cx, cy = c.T(x, y)
            yy, xx = np.mgrid[0:c.h, 0:c.w].astype(F32) if c.w * c.h < 4e6 else (None, None)
            if yy is None: return
            g = np.exp(-(((xx - cx) / (rx * c.k)) ** 2 + ((yy - cy) / (ry * c.k)) ** 2))
            c.P += (g * a)[..., None] * C(col)[None, None, :] * c.A[..., None]
        self.post.append(f)


def _txt(c, txt, x, y, size, col, a=1.0, rot=0.0, font='Montserrat-ExtraBold.ttf', emit=False, grain=0.0):
    """texte centré en (x, y) monde, hauteur size px monde"""
    from PIL import Image, ImageDraw, ImageFont
    fp = os.path.join(paths.FONTS, font)
    if not os.path.exists(fp): fp = os.path.join(paths.FONTS, 'Montserrat-ExtraBold.ttf')
    px = max(8, int(size * c.k))
    f = ImageFont.truetype(fp, px)
    bb = f.getbbox(txt)
    w, h = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    im = Image.new('L', (w, h), 0)
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), txt, fill=255, font=f)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    m = np.asarray(im, F32) / 255.0
    if grain:
        m = m * np.clip(0.55 + 0.45 * (de.grain_roi(int(x * 7) & 511, int(y * 5) & 511, m.shape[1], m.shape[0]) * 0.5 + 0.5) + 0.25, 0, 1)
    cx, cy = c.T(x, y)
    mk = (m, int(cx - m.shape[1] / 2), int(cy - m.shape[0] / 2))
    if emit and hasattr(c, 'emit'): c.emit(mk, col, a)
    else: c.comp(mk, col, a, 'over', 0.0)


# ------------------------------------------------------------------ éléments peints (albedo)
def _wall(c, p, x0, x1, y0, y1, seed, col='#efe4cf', soub=34.0, soub_col='#b98a5e', ruled=True):
    """mur de papier : panneaux pliés, lignes de cahier, soubassement en carton ondulé, plinthe"""
    pc = C(p['pencil'])
    c.rect(x0, y0, x1, y1, C(col), grain=0.05)
    de._folds(c, p, x0, x1, y0, y1, seed, pan=80.0, amt=0.05)
    if ruled: de._ruled(c, p, x0, x1, soub, y1, gap=10.0, margin=False, a=0.16)
    if soub > 0:
        c.rect(x0, y0, x1, soub, C(soub_col), grain=0.08)
        xs = np.arange(x0, x1, 3.2)
        for i, xx in enumerate(xs[::2]):
            c.rect(xx, y0 + 4, xx + 1.4, soub - 3, C(soub_col) * 0.86, grain=0)
        c.rect(x0, soub - 3, x1, soub + 1, C(soub_col) * 1.12, grain=0.05)
        c.pencil([(x0, soub + 1), (x1, soub + 1)], pc, 1.3, 0.6, seed=seed + 3, wob=0.3, step=20)
        c.rect(x0, y0, x1, y0 + 4, C('#7a5a44'), grain=0.05)
    c.vgrad(y1 - 30, y1, 1.0, 0.88)


def _hole_window(c, p, x0, x1, y0, y1, seed, frame='#d9c6a2'):
    """fenêtre découpée (trou : on voit le décor derrière), cadre en carton, croisillons, appui"""
    pc = C(p['pencil'])
    fr = C(frame)
    c.rect(x0 - 6, y0 - 6, x1 + 6, y1 + 6, fr, grain=0.06)
    c.pencil_rect(x0 - 6, y0 - 6, x1 + 6, y1 + 6, pc, 1.3, 0.7, seed=seed)
    c.rect(x0, y0, x1, y1, np.zeros(3, F32), mode='erase', grain=0)
    xm = (x0 + x1) / 2; ym = y0 + (y1 - y0) * 0.58
    c.rect(xm - 2.2, y0, xm + 2.2, y1, fr * 0.95, grain=0.05)
    c.rect(x0, ym - 2.2, x1, ym + 2.2, fr * 0.95, grain=0.05)
    c.pencil([(xm, y0), (xm, y1)], pc, 1.0, 0.45, seed=seed + 1, wob=0.2, over=0)
    c.pencil([(x0, ym), (x1, ym)], pc, 1.0, 0.45, seed=seed + 2, wob=0.2, over=0)
    c.pencil_rect(x0, y0, x1, y1, pc, 1.2, 0.7, seed=seed + 3)
    sill = c.rect(x0 - 10, y0 - 9, x1 + 10, y0 - 4, fr * 1.08, grain=0.05)
    c.shadow(sill, pc, 0.3, dx=0, dy=-2, blur=2, mode='atop')
    c.pencil_rect(x0 - 10, y0 - 9, x1 + 10, y0 - 4, pc, 1.1, 0.6, seed=seed + 4)


def _painted_window(c, p, x0, x1, y0, y1, seed, moon_at=None, blinds=0.0):
    """fenêtre peinte (ciel émissif : la nuit reste lisible), étoiles, lune éventuelle, store à moitié baissé"""
    pc = C(p['pencil'])
    top, bot, has_moon = p['ciel']
    c.rect(x0 - 6, y0 - 6, x1 + 6, y1 + 6, C('#d9c6a2'), grain=0.06)
    ys = np.linspace(0, 1, 16)
    for i in range(15):
        ya, yb = y1 - (y1 - y0) * ys[i], y1 - (y1 - y0) * ys[i + 1]
        col = C(top) * (1 - ys[i]) + C(bot) * ys[i]
        c.emit_poly([(x0, yb), (x1, yb), (x1, ya), (x0, ya)], col)
    r = rng(seed)
    if has_moon:
        for i in range(int((x1 - x0) * (y1 - y0) / 140)):
            sx, sy = x0 + r.random() * (x1 - x0), y0 + (y1 - y0) * (0.35 + 0.65 * r.random())
            c.emit_ellipse(sx, sy, 0.5 + r.random() * 0.5, 0.5 + r.random() * 0.5, C('#e8f0ff'), a=0.5 + 0.5 * r.random())
        if moon_at is not None:
            mx, my, mr = moon_at
            c.emit_ellipse(mx, my, mr * 1.9, mr * 1.9, C('#7fa6ff'), a=0.25)
            c.emit_ellipse(mx, my, mr, mr, C('#d8e6ff'))
            for j in range(4):
                a_ = r.random() * 6.28; rr = mr * 0.5 * r.random()
                c.pencil([(mx + math.cos(a_) * rr + math.cos(t) * mr * 0.18, my + math.sin(a_) * rr + math.sin(t) * mr * 0.18) for t in np.linspace(0, 6.3, 10)],
                         C('#8c9cc4'), 1.0, 0.5, seed=seed + 40 + j, wob=0.2, over=0)
    else:
        for j in range(2):
            cx_, cy_ = x0 + (x1 - x0) * (0.3 + 0.4 * r.random()), y0 + (y1 - y0) * (0.55 + 0.3 * r.random())
            for k_ in range(3):
                c.emit_ellipse(cx_ + (k_ - 1) * 7, cy_ + (k_ % 2) * 3, 8, 4.5, C('#ffffff') * 0.97, a=0.75)
    if blinds > 0:
        yb = y1 - (y1 - y0) * blinds
        c.rect(x0, yb, x1, y1, C('#e8dcc0'), grain=0.05)
        for yy in np.arange(yb + 3, y1, 4.0):
            c.pencil([(x0, yy), (x1, yy)], pc, 0.9, 0.35, seed=seed + int(yy), wob=0.1, over=0)
    xm = (x0 + x1) / 2; ym = y0 + (y1 - y0) * 0.58
    fr = C('#d9c6a2')
    c.rect(xm - 2.2, y0, xm + 2.2, y1, fr * 0.95, grain=0.05)
    c.rect(x0, ym - 2.2, x1, ym + 2.2, fr * 0.95, grain=0.05)
    c.pencil_rect(x0, y0, x1, y1, pc, 1.2, 0.7, seed=seed + 3)
    c.pencil_rect(x0 - 6, y0 - 6, x1 + 6, y1 + 6, pc, 1.2, 0.6, seed=seed + 5)
    c.rect(x0 - 10, y0 - 9, x1 + 10, y0 - 4, fr * 1.08, grain=0.05)
    c.pencil_rect(x0 - 10, y0 - 9, x1 + 10, y0 - 4, pc, 1.1, 0.6, seed=seed + 4)


def _blackboard(c, p, x0, x1, y0, y1, seed, poussiere=False):
    pc = C(p['pencil'])
    bm = c.rect(x0, y0, x1, y1, C('#2f5a48'), grain=0.07)
    c.shadow(bm, pc, 0.35, dx=2, dy=-2, blur=3, mode='under')
    if poussiere:      # vieux brouillon effacé à la craie : traînées
        r = rng(seed)
        for i in range(9):
            y = y0 + (y1 - y0) * r.random(); xa = x0 + (x1 - x0) * r.random() * 0.6
            c.pencil([(xa, y), (xa + 40 + 60 * r.random(), y + (r.random() - 0.5) * 6)], C('#c8d4c8'), 6.0, 0.10, seed=seed + i, wob=1.5, over=0)
    c.rect(x0 - 5, y0 - 5, x1 + 5, y0, C('#b98a5e'), grain=0.06)
    c.rect(x0 - 5, y1, x1 + 5, y1 + 4, C('#b98a5e'), grain=0.06)
    c.rect(x0 - 5, y0, x0, y1, C('#b98a5e'), grain=0.06); c.rect(x1, y0, x1 + 5, y1, C('#b98a5e'), grain=0.06)
    c.pencil_rect(x0 - 5, y0 - 5, x1 + 5, y1 + 4, pc, 1.5, 0.75, seed=seed + 11)
    for i, xx in enumerate((x0 + 20, x0 + 34, x1 - 30)):      # craies et brosse sur le rebord
        c.rect(xx, y0 - 3, xx + (10 if i == 2 else 5), y0 - 0.5, C('#f4f2ea') if i < 2 else C('#6a5040'), grain=0)


def _bunting(c, p, x0, x1, y, sag, seed, cols=('#e86a5a', '#f0c050', '#6ab0e0', '#7cc070', '#c47ad0'), step=15.0, size=12.0):
    pc = C(p['pencil'])
    xs = np.arange(x0, x1, step)
    def yy(x): return y - sag * math.sin((x - x0) / (x1 - x0) * math.pi)
    for j, fx in enumerate(xs):
        c.poly([(fx, yy(fx)), (fx + size, yy(fx + size)), (fx + size / 2, yy(fx + size / 2) - size * 0.9)], C(cols[j % len(cols)]), grain=0.04)
    c.pencil([(fx, yy(fx)) for fx in np.arange(x0, x1 + 5, 8.0)], pc, 1.0, 0.55, seed=seed, wob=0.2)


def _banner(c, p, text, x0, x1, y, sag, seed, size=15.0):
    """banderole : une lettre par fanion carré suspendu"""
    pc = C(p['pencil'])
    cols = ['#f4d8a0', '#f6c4c8', '#c8dcf4', '#d4ecc0']
    n = len(text)
    step = (x1 - x0) / n
    def yy(x): return y - sag * math.sin((x - x0) / (x1 - x0) * math.pi)
    c.pencil([(fx, yy(fx) + 1) for fx in np.arange(x0 - 6, x1 + 8, 8.0)], pc, 1.1, 0.6, seed=seed, wob=0.2)
    for i, ch in enumerate(text):
        if ch == ' ': continue
        cx = x0 + (i + 0.5) * step; ct = yy(cx)
        w = size * 0.5
        pts = [(cx - w, ct), (cx + w, ct), (cx + w, ct - size * 1.15), (cx, ct - size * 1.45), (cx - w, ct - size * 1.15)]
        mk = c.poly(pts, C(cols[i % 4]), grain=0.04)
        c.shadow(mk, pc, 0.18, dx=1, dy=-1.5, blur=1.5)
        c.pencil(pts, pc, 1.0, 0.6, closed=True, seed=seed + i, wob=0.2)
        _txt(c, ch, cx, ct - size * 0.62, size * 0.78, C('#c0392b') if i % 2 else C('#2c4a9a'), font='Bangers-Regular.ttf')


def _chain(c, p, x0, x1, y, sag, seed, cols=('#f0c050', '#e86a5a', '#6ab0e0')):
    """guirlande de papier en anneaux"""
    pc = C(p['pencil'])
    for j, fx in enumerate(np.arange(x0, x1, 6.0)):
        yy = y - sag * math.sin((fx - x0) / (x1 - x0) * math.pi)
        c.ellipse(fx, yy, 3.6, 2.4, C(cols[j % len(cols)]), grain=0.03)
        c.ellipse(fx, yy, 1.8, 1.0, C('#000000'), mode='erase', grain=0)


def _lantern(c, p, x, y, r, col, seed):
    pc = C(p['pencil'])
    c.pencil([(x, y + r), (x, y + r + 14)], pc, 0.9, 0.6, seed=seed, wob=0.1, over=0)
    mk = c.ellipse(x, y, r, r * 1.15, C(col), grain=0.05)
    for k_ in (-0.5, 0, 0.5):
        c.pencil([(x + k_ * r * 1.2, y - r * 1.05), (x + k_ * r * 1.6, y), (x + k_ * r * 1.2, y + r * 1.05)], pc, 0.8, 0.35, seed=seed + int(k_ * 10), wob=0.1, over=0)
    c.rect(x - r * 0.4, y - r * 1.25, x + r * 0.4, y - r * 1.05, C('#5a4a3a'), grain=0)
    c.rect(x - r * 0.4, y + r * 1.05, x + r * 0.4, y + r * 1.25, C('#5a4a3a'), grain=0)


def _poster(c, p, x, y, w, h, col, seed, kind=0):
    pc = C(p['pencil'])
    r = rng(seed)
    ang = (r.random() - 0.5) * 0.08
    pts = [(x, y), (x + w, y + w * ang), (x + w - h * ang, y + h + w * ang), (x - h * ang, y + h)]
    mk = c.poly(pts, C(col), grain=0.05)
    c.shadow(mk, pc, 0.25, dx=1.5, dy=-1.5, blur=1.5)
    c.pencil(pts, pc, 1.0, 0.55, closed=True, seed=seed, wob=0.2)
    cx, cy = x + w / 2, y + h / 2
    if kind == 0:      # dessin d'enfant : soleil + maison
        c.ellipse(cx - w * 0.2, cy + h * 0.22, w * 0.12, w * 0.12, C('#f0c040'), grain=0)
        c.poly([(cx - w * 0.1, y + h * 0.15), (cx + w * 0.3, y + h * 0.15), (cx + w * 0.3, cy), (cx + w * 0.1, cy + h * 0.18), (cx - w * 0.1, cy)], C('#e86a5a'), grain=0)
    elif kind == 1:    # bonhomme bâton
        c.ellipse(cx, cy + h * 0.2, w * 0.12, w * 0.12, C('#ffffff'), grain=0)
        c.pencil([(cx, cy + h * 0.08), (cx, cy - h * 0.15)], pc, 1.2, 0.8, seed=seed + 1, over=0)
        c.pencil([(cx - w * 0.2, cy - h * 0.35), (cx, cy - h * 0.15), (cx + w * 0.2, cy - h * 0.35)], pc, 1.2, 0.8, seed=seed + 2, over=0)
        c.pencil([(cx - w * 0.25, cy), (cx + w * 0.25, cy + h * 0.02)], pc, 1.2, 0.8, seed=seed + 3, over=0)
    else:              # étoile
        pts2 = [(cx + math.cos(t) * (w * (0.32 if i % 2 == 0 else 0.14)), cy + math.sin(t) * (w * (0.32 if i % 2 == 0 else 0.14))) for i, t in enumerate(np.linspace(math.pi / 2, math.pi / 2 + 2 * math.pi, 11)[:-1])]
        c.poly(pts2, C('#f0c040'), grain=0)
    c.ellipse(cx, y + h - 1.5, 1.4, 1.4, C('#d04040'), grain=0)       # punaise


def _clock(c, p, x, y, r, seed, heure=(10.0, 2.0)):
    pc = C(p['pencil'])
    c.ellipse(x, y, r, r, C('#fbf4e2'), grain=0.03)
    c.pencil([(x + math.cos(t) * r, y + math.sin(t) * r) for t in np.linspace(0, 6.3, 26)], pc, 1.4, 0.75, seed=seed, wob=0.2, over=0)
    for i in range(12):
        t = i / 12 * 6.283
        c.pencil([(x + math.cos(t) * r * 0.78, y + math.sin(t) * r * 0.78), (x + math.cos(t) * r * 0.9, y + math.sin(t) * r * 0.9)], pc, 1.0, 0.6, seed=seed + i, over=0, wob=0)
    hh, mm = heure
    th = math.pi / 2 - hh / 12 * 6.283; tm = math.pi / 2 - mm / 12 * 6.283
    c.pencil([(x, y), (x + math.cos(th) * r * 0.5, y + math.sin(th) * r * 0.5)], pc, 1.8, 0.9, seed=seed + 20, over=0, wob=0)
    c.pencil([(x, y), (x + math.cos(tm) * r * 0.75, y + math.sin(tm) * r * 0.75)], pc, 1.3, 0.9, seed=seed + 21, over=0, wob=0)


def _door(c, p, x0, x1, y1, seed, col='#9a6a42', label=None):
    pc = C(p['pencil'])
    fr = c.rect(x0 - 5, 0, x1 + 5, y1 + 5, C('#d9c6a2'), grain=0.05)
    c.pencil_rect(x0 - 5, 0, x1 + 5, y1 + 5, pc, 1.3, 0.7, seed=seed)
    c.rect(x0, 0, x1, y1, C(col), grain=0.07)
    c.rect(x0 + 6, y1 * 0.55, x1 - 6, y1 - 7, C(col) * 0.85, grain=0.05)
    c.pencil_rect(x0 + 6, y1 * 0.55, x1 - 6, y1 - 7, pc, 1.0, 0.5, seed=seed + 1)
    c.rect(x0 + 6, 8, x1 - 6, y1 * 0.5, C(col) * 0.9, grain=0.05)
    c.pencil_rect(x0 + 6, 8, x1 - 6, y1 * 0.5, pc, 1.0, 0.5, seed=seed + 2)
    c.ellipse(x1 - 8, y1 * 0.5, 2.4, 2.4, C('#e0c050'), grain=0)
    c.pencil_rect(x0, 0, x1, y1, pc, 1.3, 0.75, seed=seed + 3)
    if label:
        c.rect((x0 + x1) / 2 - 22, y1 + 8, (x0 + x1) / 2 + 22, y1 + 20, C('#f8f2e2'), grain=0.03)
        c.pencil_rect((x0 + x1) / 2 - 22, y1 + 8, (x0 + x1) / 2 + 22, y1 + 20, pc, 1.0, 0.6, seed=seed + 4)
        _txt(c, label, (x0 + x1) / 2, y1 + 14, 8.0, C('#2c2140'))


def _lockers(c, p, x0, x1, y0, y1, seed, w=22.0, cols=('#cc6e5c', '#dca05c', '#70ac9e')):
    """casiers en carton : portes à fentes d'aération, numéros, autocollants"""
    pc = C(p['pencil'])
    r = rng(seed)
    n = max(1, int(round((x1 - x0) / w)))
    w = (x1 - x0) / n
    c.rect(x0 - 2, y0 - 3, x1 + 2, y1 + 4, C('#4a3a40'), grain=0.04)
    for i in range(n):
        a, b = x0 + i * w + 0.8, x0 + (i + 1) * w - 0.8
        col = C(cols[(i // 3 + seed) % len(cols)]) * (0.92 + 0.12 * r.random())
        mk = c.rect(a, y0, b, y1, col, grain=0.07)
        for k_ in range(4):
            yy = y1 - 10 - k_ * 3.4
            c.rect(a + 4, yy, b - 4, yy + 1.5, col * 0.55, grain=0)
        c.rect(b - 5, (y0 + y1) / 2 - 5, b - 3.2, (y0 + y1) / 2 + 5, C('#d8d0c0'), grain=0)
        c.rect(a + w * 0.3, y1 - 26, b - w * 0.3, y1 - 20, C('#f4ecd8'), grain=0)
        _txt(c, str(101 + (seed % 9) * 24 + i), (a + b) / 2, y1 - 23, 4.2, C('#2c2140'))
        if r.random() < 0.3:
            sx, sy = a + 4 + r.random() * (w - 10), y0 + 18 + r.random() * (y1 - y0 - 50)
            c.ellipse(sx, sy, 3.2, 3.2, C(['#f0c040', '#ffffff', '#6ab0e0', '#e86a5a'][int(r.random() * 4)]), grain=0)
        if r.random() < 0.15:     # porte entrouverte
            c.poly([(a, y0), (a + 4, y0 + 2), (a + 4, y1 - 2), (a, y1)], C('#1a1420'), a=0.8, grain=0)
        c.pencil_rect(a, y0, b, y1, pc, 1.1, 0.65, seed=seed * 31 + i, wob=0.25)
    c.rect(x0 - 2, y1, x1 + 2, y1 + 4, C('#7a5a50'), grain=0.04)


def _couch_front(c, p, x0, x1, seed, col='#d4a040', assise=13.0, dossier=34.0):
    """canapé vu de face (moutarde : Evan bleu et Metallix marine s'en détachent)"""
    pc = C(p['pencil'])
    cc = C(col)
    c.rect(x0 + 6, 0, x0 + 9, 3, C('#5a4030')); c.rect(x1 - 9, 0, x1 - 6, 3, C('#5a4030'))
    back = c.rect(x0 + 8, assise, x1 - 8, dossier, cc * 0.82, grain=0.07)
    c.pencil_rect(x0 + 8, assise, x1 - 8, dossier, pc, 1.3, 0.7, seed=seed)
    n = 3
    cw = (x1 - x0 - 20) / n
    for i in range(n):
        a = x0 + 10 + i * cw
        mk = c.poly([(a + 1, assise + 1), (a + cw - 1, assise + 1), (a + cw - 2, dossier - 2), (a + 2, dossier - 2)], cc * 0.95, grain=0.06)
        c.pencil([(a + 1, assise + 1), (a + cw - 1, assise + 1), (a + cw - 2, dossier - 2), (a + 2, dossier - 2)], pc, 1.1, 0.55, closed=True, seed=seed + i)
        c.pencil([(a + cw / 2, assise + 6), (a + cw / 2 + 0.5, assise + 8)], pc, 1.4, 0.6, seed=seed + 10 + i, over=0)
    seat = c.rect(x0 + 6, 3, x1 - 6, assise + 1, cc, grain=0.07)
    for i in range(n):
        a = x0 + 9 + i * cw
        c.pencil([(a + 1, assise + 1), (a + cw - 1, assise + 1)], pc, 1.1, 0.6, seed=seed + 20 + i, over=0)
        if i: c.pencil([(a, 4), (a, assise + 1)], pc, 1.0, 0.45, seed=seed + 30 + i, over=0)
    c.pencil_rect(x0 + 6, 3, x1 - 6, assise + 1, pc, 1.3, 0.7, seed=seed + 2)
    for (a, b) in ((x0, x0 + 12), (x1 - 12, x1)):
        arm = [(a, 3), (b, 3), (b, assise + 9), (a + 0.5, assise + 11)]
        c.poly(arm, cc * 1.05, grain=0.07)
        c.ellipse((a + b) / 2, assise + 10, (b - a) / 2 + 0.4, 3, cc * 1.12, grain=0.05)
        c.pencil(arm, pc, 1.3, 0.7, closed=True, seed=seed + int(a))
    # coussin et plaid
    c.poly([(x0 + 16, assise + 1), (x0 + 30, assise + 2), (x0 + 31, assise + 14), (x0 + 15, assise + 13)], C('#6ab0a0'), grain=0.05)
    c.pencil([(x0 + 16, assise + 1), (x0 + 30, assise + 2), (x0 + 31, assise + 14), (x0 + 15, assise + 13)], pc, 1.0, 0.6, closed=True, seed=seed + 40)
    c.poly([(x1 - 40, dossier - 1), (x1 - 22, dossier - 1), (x1 - 20, 4), (x1 - 42, 4)], C('#c45a5a'), a=0.9, grain=0.05)
    for yy in np.arange(8, dossier - 2, 6.0):
        c.pencil([(x1 - 41, yy), (x1 - 21, yy)], C('#f4e0c0'), 1.0, 0.45, seed=seed + int(yy), over=0, wob=0.1)


def _couch_back(c, p, x0, x1, seed, col='#d4a040', assise=13.0, dossier=31.0):
    """canapé vu de dos (premier plan : la bande assise devant la télé, de dos)"""
    pc = C(p['pencil'])
    cc = C(col)
    for (a, b) in ((x0, x0 + 12), (x1 - 12, x1)):
        c.rect(a, 0, b, assise + 10, cc * 0.92, grain=0.07)
        c.ellipse((a + b) / 2, assise + 10, (b - a) / 2 + 0.4, 3, cc * 1.05, grain=0.05)
        c.pencil_rect(a, 0, b, assise + 10, pc, 1.3, 0.7, seed=seed + int(a))
    back = [(x0 + 8, 0), (x1 - 8, 0), (x1 - 8, dossier - 3), (x1 - 12, dossier), (x0 + 12, dossier), (x0 + 8, dossier - 3)]
    c.poly(back, cc * 0.80, grain=0.08)
    for xx in np.arange(x0 + 20, x1 - 14, 9.0):
        c.pencil([(xx, 3), (xx + 0.5, dossier - 4)], C('#8a6020'), 1.0, 0.25, seed=seed + int(xx), over=0, wob=0.3)
    c.pencil(back, pc, 1.5, 0.75, closed=True, seed=seed + 1)
    c.rect(x0 + 10, dossier - 4, x1 - 10, dossier - 1, cc * 1.05, grain=0.05)
    c.rim('#fff0d0', 0.25, w=1.0, side=(0.0, 1.0))


def _tv(c, p, x, y0, seed):
    """vieille télé cathodique à antennes, sur un meuble bas (l'écran reste sombre : l'image vient de ecran())"""
    pc = C(p['pencil'])
    E = TELE_ECRAN
    # antennes
    for (ang, L) in ((0.45, 46), (-0.38, 40)):
        c.pencil([(x - 4, y0 + 58), (x - 4 + math.sin(ang) * L, y0 + 58 + math.cos(ang) * L)], C('#6a6a7a'), 1.6, 0.9, seed=seed + int(L), wob=0, over=0)
        c.ellipse(x - 4 + math.sin(ang) * L, y0 + 58 + math.cos(ang) * L, 1.6, 1.6, C('#4a4a5a'), grain=0)
    c.ellipse(x - 4, y0 + 59, 7, 3, C('#4a4050'), grain=0)
    body = c.rect(x - 40, y0, x + 40, y0 + 60, C('#8a6a52'), grain=0.07)
    c.shadow(body, pc, 0.35, dx=3, dy=-2, blur=3)
    c.rect(x - 38, y0 + 2, x + 38, y0 + 58, C('#9c7a5c'), grain=0.06)
    for yy in np.arange(y0 + 6, y0 + 56, 3.5):       # veinures du faux bois
        c.pencil([(x - 37, yy), (x + 37, yy + 0.6)], C('#6a4a34'), 0.8, 0.18, seed=seed + int(yy), over=0, wob=0.3)
    # cadre noir arrondi de l'écran + verre sombre bombé
    sx0, sx1, sy0, sy1 = E['x0'] - 4, E['x1'] + 4, E['y0'] - 4, E['y1'] + 4
    c.rect(sx0, sy0, sx1, sy1, C('#2a2630'), grain=0.04)
    c.pencil_rect(sx0, sy0, sx1, sy1, pc, 1.3, 0.8, seed=seed + 3)
    scr = c.rect(E['x0'], E['y0'], E['x1'], E['y1'], C('#3a4450'), grain=0.02)
    c.poly([(E['x0'] + 3, E['y1'] - 3), (E['x0'] + 16, E['y1'] - 3), (E['x0'] + 5, E['y0'] + 12)], C('#c8d8e8'), a=0.18, grain=0)
    # panneau de boutons
    c.rect(x + 23, y0 + 6, x + 37, y0 + 54, C('#4a3a34'), grain=0.04)
    for i, yy in enumerate((y0 + 46, y0 + 36)):
        c.ellipse(x + 30, yy, 4.0, 4.0, C('#d8d0c0'), grain=0)
        c.pencil([(x + 30, yy), (x + 30 + math.cos(i * 2.0) * 3.4, yy + math.sin(i * 2.0) * 3.4)], pc, 1.0, 0.8, seed=seed + 7 + i, over=0, wob=0)
    for yy in np.arange(y0 + 10, y0 + 28, 3.0):
        c.rect(x + 25, yy, x + 35, yy + 1.2, C('#1a1418'), grain=0)
    c.emit_ellipse(x + 30, y0 + 9, 1.1, 1.1, C('#ff5040'))
    c.pencil_rect(x - 40, y0, x + 40, y0 + 60, pc, 1.5, 0.8, seed=seed + 9)
    c.rect(x - 34, y0 - 3, x - 28, y0, C('#3a3036')); c.rect(x + 28, y0 - 3, x + 34, y0, C('#3a3036'))


def _cabinet(c, p, x0, x1, y1, seed, col='#7a5a8a'):
    pc = C(p['pencil'])
    c.rect(x0, 0, x1, y1, C(col), grain=0.07)
    n = 3; w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * w + 2, x0 + (i + 1) * w - 2
        c.rect(a, 4, b, y1 - 4, C(col) * 0.9, grain=0.05)
        c.pencil_rect(a, 4, b, y1 - 4, pc, 1.0, 0.5, seed=seed + i)
        c.ellipse((a + b) / 2, y1 - 8, 1.6, 1.6, C('#e0c050'), grain=0)
    c.rect(x0 - 3, y1 - 1, x1 + 3, y1 + 2, C(col) * 1.15, grain=0.05)
    c.pencil_rect(x0, 0, x1, y1 + 2, pc, 1.3, 0.75, seed=seed + 9)
    # cassettes vidéo empilées (le best-of)
    for k_ in range(3):
        c.rect(x0 + 6, y1 + 2 + k_ * 4, x0 + 30, y1 + 5.5 + k_ * 4, C(['#2a2a34', '#c0392b', '#2a2a34'][k_]), grain=0)
        c.rect(x0 + 10, y1 + 2.8 + k_ * 4, x0 + 22, y1 + 4.6 + k_ * 4, C('#f4ecd8'), grain=0)


def _shelf(c, p, x0, x1, y, seed, things=True):
    pc = C(p['pencil'])
    c.rect(x0, y - 3, x1, y, C('#b98a5e'), grain=0.06)
    c.pencil_rect(x0, y - 3, x1, y, pc, 1.1, 0.6, seed=seed)
    c.poly([(x0 + 8, y - 3), (x0 + 12, y - 3), (x0 + 8, y - 12)], C('#8a6a4a'), grain=0)
    c.poly([(x1 - 12, y - 3), (x1 - 8, y - 3), (x1 - 8, y - 12)], C('#8a6a4a'), grain=0)
    if not things: return
    r = rng(seed)
    xx = x0 + 6
    cols = ['#d85a4a', '#4a7ad0', '#e8b040', '#5aa060', '#a060c0', '#f0e0c0']
    while xx < x1 - 10:
        kind = r.random()
        if kind < 0.55:          # livres
            for i in range(int(3 + r.random() * 4)):
                hh = 12 + r.random() * 6; ww = 2.5 + r.random() * 1.5
                c.rect(xx, y, xx + ww, y + hh, C(cols[int(r.random() * 6)]), grain=0.05)
                c.pencil_rect(xx, y, xx + ww, y + hh, pc, 0.8, 0.45, seed=seed + int(xx * 3))
                xx += ww + 0.3
        elif kind < 0.8:         # trophée en papier doré
            c.rect(xx + 2, y, xx + 10, y + 3, C('#6a4a34'), grain=0)
            c.rect(xx + 5, y + 3, xx + 7, y + 8, C('#e8c050'), grain=0)
            cup = [(xx + 1, y + 8), (xx + 11, y + 8), (xx + 9, y + 17), (xx + 3, y + 17)]
            c.poly(cup, C('#f0c850'), grain=0.04); c.pencil(cup, pc, 1.0, 0.6, closed=True, seed=seed + int(xx))
            xx += 14
        else:                    # plante en pot
            c.poly([(xx + 1, y), (xx + 9, y), (xx + 10, y + 7), (xx, y + 7)], C('#c86a44'), grain=0.04)
            for a_ in (-0.6, -0.2, 0.2, 0.6):
                c.ellipse(xx + 5 + a_ * 8, y + 12 + abs(a_) * -4, 3.5, 6, C('#5a9a5a'), grain=0.04, ang=a_ * 50)
            xx += 14
        xx += 3


def _cake_table(c, p, x, seed):
    pc = C(p['pencil'])
    c.rect(x - 34, 26, x + 34, 30, C('#f6efe0'), grain=0.04)
    c.poly([(x - 36, 30), (x + 36, 30), (x + 33, 18), (x - 33, 18)], C('#f2e8f2'), grain=0.04)        # nappe
    for xx in np.arange(x - 32, x + 32, 8.0):
        c.ellipse(xx + 4, 18, 4, 2, C('#f2e8f2'), grain=0)
    c.rect(x - 30, 0, x - 27, 18, C('#8a6a4a')); c.rect(x + 27, 0, x + 30, 18, C('#8a6a4a'))
    c.pencil([(x - 36, 30), (x + 36, 30), (x + 33, 18), (x - 33, 18)], pc, 1.2, 0.6, closed=True, seed=seed)
    for (cw, ch_, cy_, col_) in ((22, 9, 30, '#f0c8d8'), (16, 8, 39, '#f8b0c8'), (10, 7, 47, '#f0c8d8')):
        c.rect(x - cw, cy_, x + cw, cy_ + ch_, C(col_), grain=0.04)
        for xx in np.arange(x - cw + 2, x + cw - 1, 4.0):
            c.ellipse(xx, cy_ + ch_ - 0.5, 1.6, 1.2, C('#ffffff'), grain=0)
        c.pencil_rect(x - cw, cy_, x + cw, cy_ + ch_, pc, 1.1, 0.6, seed=seed + cy_)
    for k_ in range(5):
        xk = x - 8 + k_ * 4
        c.rect(xk - 0.6, 54, xk + 0.6, 59, C('#90b8f0'))
        c.emit_ellipse(xk, 60.5, 1.3, 2.0, C('#ffe080'))
        c.glow_add(xk, 61, 5, 6, '#ffb040', 0.30)
    # assiettes en carton, gobelets
    for xx in (x - 26, x + 22):
        c.ellipse(xx, 31, 6, 1.5, C('#ffffff'), grain=0)
    c.rect(x + 28, 30, x + 32, 37, C('#e86a5a'), grain=0)


def _button(c, p, x, y, seed):
    """gros bouton rouge « APPUYER ICI » (et son gyrophare)"""
    pc = C(p['pencil'])
    pl = c.rect(x - 11, y - 11, x + 11, y + 11, C('#f0c040'), grain=0.04)
    c.shadow(pl, pc, 0.3, dx=1.5, dy=-1.5, blur=1.5)
    for i in range(6):                                   # bandes noires et jaunes du cadre
        a = x - 11 + i * 4
        c.poly([(a, y - 11), (a + 2, y - 11), (a - 2, y - 8), (a - 4, y - 8)], C('#1a1418'), grain=0)
    c.pencil_rect(x - 11, y - 11, x + 11, y + 11, pc, 1.2, 0.75, seed=seed)
    c.ellipse(x, y, 7.5, 7.5, C('#8a1a1a'), grain=0)
    c.ellipse(x, y + 0.8, 6.4, 6.4, C('#e0302a'), grain=0.03)
    c.ellipse(x - 2, y + 3, 2.2, 1.4, C('#ff9a90'), grain=0)
    c.pencil([(x + math.cos(t) * 7.5, y + math.sin(t) * 7.5) for t in np.linspace(0, 6.3, 20)], pc, 1.2, 0.8, seed=seed + 1, over=0, wob=0)
    # pancarte écrite au feutre, flèche
    sx, sy = x + 2, y + 34
    sign = [(sx - 26, sy - 9), (sx + 26, sy - 8), (sx + 25, sy + 9), (sx - 25, sy + 8)]
    mk = c.poly(sign, C('#fbf6e8'), grain=0.03)
    c.shadow(mk, pc, 0.25, dx=1, dy=-1.5, blur=1.5)
    c.pencil(sign, pc, 1.1, 0.6, closed=True, seed=seed + 2)
    _txt(c, 'APPUYER ICI', sx, sy + 0.5, 9.0, C('#c0302a'), rot=1.5, font='Bangers-Regular.ttf')
    c.pencil([(sx - 2, sy - 10), (x + 1, y + 15)], C('#c0302a'), 2.0, 0.9, seed=seed + 3, over=0, wob=0.3)
    c.pencil([(x - 3, y + 19), (x + 1, y + 14), (x + 5, y + 19)], C('#c0302a'), 2.0, 0.9, seed=seed + 4, over=0, wob=0.2)
    # gyrophare d'alarme au-dessus
    c.rect(x + 22, y + 46, x + 30, y + 49, C('#3a3036'), grain=0)
    c.ellipse(x + 26, y + 52, 4.5, 4.5, C('#c03028'), grain=0.03)
    c.ellipse(x + 25, y + 53.5, 1.4, 1.0, C('#ffb0a0'), grain=0)


def _beacon(c, p, x, y, seed):
    pc = C(p['pencil'])
    c.rect(x - 5, y - 4, x + 5, y - 1, C('#3a3036'), grain=0)
    c.ellipse(x, y + 2.5, 4.5, 4.5, C('#b02820'), grain=0.03)
    c.ellipse(x - 1, y + 4, 1.4, 1.0, C('#ff9a90'), grain=0)
    c.pencil([(x + math.cos(t) * 4.5, y + 2.5 + math.sin(t) * 4.5) for t in np.linspace(0, 3.2, 10)], pc, 1.0, 0.6, seed=seed, over=0, wob=0)


def _cobweb(c, p, x, y, s, side, seed):
    pc = C('#f0ece4')
    for k_ in range(5):
        a = math.pi / 2 * k_ / 4
        c.pencil([(x, y), (x + side * math.cos(a) * s, y - math.sin(a) * s)], pc, 0.8, 0.45, seed=seed + k_, over=0, wob=0.2)
    for rr in (0.3, 0.55, 0.8):
        c.pencil([(x + side * math.cos(math.pi / 2 * k_ / 4) * s * rr, y - math.sin(math.pi / 2 * k_ / 4) * s * rr) for k_ in range(5)], pc, 0.7, 0.4, seed=seed + int(rr * 10), over=0, wob=0.3)


# ------------------------------------------------------------------ cartes : murs, sol, plafond, meubles
def _ceiling(vue, p, seed):
    S = SALLE[vue]
    c = ICard(S['x0'] - 2, S['x1'] + 2, S['dn'], S['dm'] + 1, 1.0, ('bottom', S['h']), lw=1.6, la=1.1)
    pc = C(p['pencil'])
    c.rect(S['x0'] - 2, S['dn'], S['x1'] + 2, S['dm'] + 1, C('#cbbfae'), grain=0.05)
    for xx in np.arange(math.ceil(S['x0'] / 60) * 60, S['x1'], 60.0):
        c.pencil([(xx, S['dn']), (xx, S['dm'])], pc, 1.0, 0.35, seed=seed + int(xx), wob=0.3, over=0, step=20)
    for dd in np.arange(S['dn'], S['dm'], 50.0):
        c.pencil([(S['x0'], dd), (S['x1'], dd)], pc, 1.0, 0.35, seed=seed + int(dd) + 7, wob=0.3, over=0, step=20)
    if vue in ('couloir', 'couloir_axe'):      # tubes lumineux éteints
        xs = [0.0] if vue == 'couloir_axe' else list(np.arange(-1400, 1450, 280.0))
        for xx in xs:
            for dd in (np.arange(-120, S['dm'], 140.0) if vue == 'couloir_axe' else (-20.0,)):
                c.rect(xx - (6 if vue == 'couloir_axe' else 40), dd - (30 if vue == 'couloir_axe' else 5), xx + (6 if vue == 'couloir_axe' else 40), dd + (30 if vue == 'couloir_axe' else 5), C('#cfd6e0'), grain=0.02)
    return c


def _floor_tex(vue, p, seed):
    """sol (u = x, v = profondeur ; ligne 0 = fond) : parquet en carton, linoléum en damier, tapis"""
    S = SALLE[vue]
    k = 1.5 if vue != 'couloir' else 1.0
    c = ICard(S['x0'], S['x1'], S['dn'] - 30, S['dm'] + 2, k, ('floor',), lw=1.8, la=1.1)
    pc = C(p['pencil'])
    r = rng(seed)
    if vue in ('couloir', 'couloir_axe'):
        c.rect(S['x0'], S['dn'] - 30, S['x1'], S['dm'] + 2, C('#b8b0a4'), grain=0.06)
        t = 26.0
        for i, xx in enumerate(np.arange(math.floor(S['x0'] / t) * t, S['x1'], t)):
            for j, vv in enumerate(np.arange(math.floor((S['dn'] - 30) / t) * t, S['dm'] + 2, t)):
                if (i + j) % 2: c.rect(xx, vv, xx + t, vv + t, C('#7c8a8e'), grain=0.05)
        if vue == 'couloir_axe':
            for s_ in (-1, 1):
                c.rect(s_ * 100 - (8 if s_ > 0 else 0), S['dn'] - 30, s_ * 100 + (0 if s_ > 0 else 8), S['dm'] + 2, C('#5a4a44'), grain=0.05)
        else:
            c.rect(S['x0'], S['dm'] - 6, S['x1'], S['dm'] + 2, C('#5a4a44'), grain=0.05)
        for i in range(int((S['x1'] - S['x0']) / 60)):
            x_, v_ = S['x0'] + r.random() * (S['x1'] - S['x0']), S['dn'] + r.random() * (S['dm'] - S['dn'])
            c.pencil([(x_, v_), (x_ + 4 + r.random() * 10, v_ + (r.random() - 0.5) * 4)], C('#3a3040'), 1.0, 0.35, seed=seed + i, wob=0.3, over=0)
    else:
        base = C('#c49a6a') if vue != 'bienvenue' else C('#b08a62')
        c.rect(S['x0'], S['dn'] - 30, S['x1'], S['dm'] + 2, base, grain=0.07)
        pw = 14.0
        for j, vv in enumerate(np.arange(S['dn'] - 30, S['dm'] + 2, pw)):
            sh = 0.9 + 0.18 * r.random()
            c.rect(S['x0'], vv, S['x1'], vv + pw, base * sh, mode='over', grain=0.06)
            c.pencil([(S['x0'], vv), (S['x1'], vv)], C('#5a3a28'), 1.2, 0.45, seed=seed + j, wob=0.3, over=0, step=30)
            off = r.random() * 120
            for xx in np.arange(S['x0'] + off, S['x1'], 120.0 + 40 * r.random()):
                c.pencil([(xx, vv), (xx, vv + pw)], C('#5a3a28'), 1.0, 0.4, seed=seed + int(xx) + j, wob=0.1, over=0)
        if vue in ('general', 'tele'):        # tapis rond tressé sous le canapé / devant la télé
            cx_, cv_ = (0.0, 20.0) if vue == 'general' else (0.0, 50.0)
            for i, (rx, col) in enumerate(((150, '#c45a5a'), (128, '#e8c070'), (104, '#6a8ac0'), (78, '#e8c070'), (50, '#c45a5a'))):
                c.ellipse(cx_, cv_, rx, rx * 0.42, C(col), grain=0.06)
            for rx in (150, 128, 104, 78, 50):
                c.pencil([(cx_ + math.cos(t) * rx, cv_ + math.sin(t) * rx * 0.42) for t in np.linspace(0, 6.3, 40)], pc, 1.0, 0.35, seed=seed + rx, wob=0.3, over=0)
        if p['poussiere']:     # salle archivée : poussière, papiers, traces de pas
            c.rect(S['x0'], S['dn'] - 30, S['x1'], S['dm'] + 2, C('#c8c0b4'), a=0.28, grain=0.3)
            for i in range(14):
                x_, v_ = S['x0'] + 60 + r.random() * (S['x1'] - S['x0'] - 120), S['dn'] + 60 + r.random() * (S['dm'] - S['dn'] - 60)
                a_ = r.random() * 6.28
                pts = [(x_ + math.cos(a_ + t) * 7, v_ + math.sin(a_ + t) * 9) for t in (0.6, 2.5, 3.7, 5.6)]
                c.poly(pts, C('#f2ecdc'), grain=0.04); c.pencil(pts, pc, 1.0, 0.45, closed=True, seed=seed + 50 + i, wob=0.2)
            for i in range(10):
                c.ellipse(-40 + (i % 2) * 14 + i * 3, 150 - i * 22, 4, 7, C('#8a7a6a'), a=0.25, grain=0)
    # bords du sol : l'extérieur de la salle est transparent (les murs sont des cartes à part)
    return c


def scene_general():
    S = SALLE['general']
    return _room_cards('general') + [
        dict(t='canape', k='front', x0=GEN_CANAPE['x0'] - 2, x1=GEN_CANAPE['x1'] + 2, y0=-1, y1=40, d=GEN_CANAPE['d']),
        dict(t='fauteuil', k='front', x0=-262, x1=-178, y0=-1, y1=40, d=74.0),
        dict(t='gateau', k='front', x0=GEN_GATEAU['x'] - 40, x1=GEN_GATEAU['x'] + 40, y0=-1, y1=70, d=GEN_GATEAU['d']),
        dict(t='lampadaire', k='front', x0=-150, x1=-110, y0=-1, y1=110, d=60.0),
        dict(t='suspension', k='front', x0=-215, x1=-165, y0=150, y1=S['h'] + 1, d=80.0),
        dict(t='suspension', k='front', x0=165, x1=215, y0=150, y1=S['h'] + 1, d=80.0),
    ]


def scene_tele():
    S = SALLE['tele']
    return _room_cards('tele') + [
        dict(t='meuble_tele', k='front', x0=TELE['x'] - 66, x1=TELE['x'] + 66, y0=-1, y1=44, d=TELE['d'] + 3),
        dict(t='tele', k='front', x0=TELE['x'] - 46, x1=TELE['x'] + 46, y0=24, y1=116, d=TELE['d']),
        dict(t='lampadaire', k='front', x0=220, x1=260, y0=-1, y1=110, d=100.0),
        dict(t='suspension', k='front', x0=-215, x1=-165, y0=150, y1=S['h'] + 1, d=30.0),
        dict(t='suspension', k='front', x0=165, x1=215, y0=150, y1=S['h'] + 1, d=30.0),
    ]


def scene_couloir():
    return _room_cards('couloir')


def scene_couloir_axe():
    S = SALLE['couloir_axe']
    return _room_cards('couloir_axe') + [dict(t='aile', k='front', x0=-160, x1=160, y0=-2, y1=210, d=S['dm'] + 260.0, ext=True)]


def scene_bienvenue():
    S = SALLE['bienvenue']
    cards = _room_cards('bienvenue')
    for (x, d) in ((-300, 110), (-200, 110), (200, 110), (300, 110), (-330, 52), (-215, 52), (215, 52), (330, 52)):
        cards.append(dict(t='pupitre_bv', k='front', x0=x - 26, x1=x + 26, y0=-1, y1=34, d=float(d)))
        cards.append(dict(t='chaise_bv', k='front', x0=x - 14, x1=x + 14, y0=29, y1=64, d=float(d) - 0.5))
    cards += [
        dict(t='bureau_bv', k='front', x0=150, x1=270, y0=-1, y1=44, d=138.0),
        dict(t='lampe_bv', k='front', x0=-24, x1=24, y0=130, y1=S['h'] + 1, d=BV_LAMPE['d']),
        dict(t='rayon_bv', k='front', x0=-110, x1=110, y0=-1, y1=150, d=BV_LAMPE['d'] - 1, add=True),
    ]
    return cards


def _room_cards(vue):
    S = SALLE[vue]
    cards = []
    if vue in ('general', 'couloir'):          # le dehors, vu par les fenêtres découpées (textures de la cour)
        cards += [dict(t='ext_ciel', k='front', x0=de.SKY_X0, x1=de.SKY_X1, y0=de.SKY_Y0, y1=de.SKY_Y1, d=de.SKY_D, sky=True, ext=True),
                  dict(t='ext_ecole', k='front', x0=-2600, x1=2600, y0=-10, y1=330, d=1180.0, ext=True),
                  dict(t='ext_arbres_fond', k='front', x0=-2700, x1=2700, y0=-5, y1=320, d=720.0, ext=True),
                  dict(t='ext_arbres_milieu', k='front', x0=-2700, x1=2700, y0=-5, y1=320, d=470.0, ext=True)]
    cards += [
        dict(t='mur', k='front', x0=S['x0'] - 4, x1=S['x1'] + 4, y0=-2, y1=S['h'] + 2, d=S['dm']),
        dict(t='mur_g', k='side', x=S['x0'], d0=S['dn'], d1=S['dm'] + 1, y0=-2, y1=S['h'] + 2, face=1),
        dict(t='mur_d', k='side', x=S['x1'], d0=S['dn'], d1=S['dm'] + 1, y0=-2, y1=S['h'] + 2, face=-1),
        dict(t='plafond', k='bottom', x0=S['x0'] - 2, x1=S['x1'] + 2, d0=S['dn'], d1=S['dm'] + 1, y=S['h']),
    ]
    return cards


SCENES = {'general': scene_general, 'tele': scene_tele, 'couloir': scene_couloir, 'couloir_axe': scene_couloir_axe,
          'bienvenue': scene_bienvenue}


# ------------------------------------------------------------------ peintres
def paint_mur(vue, p, seed):
    S = SALLE[vue]
    x0, x1, h = S['x0'] - 4, S['x1'] + 4, S['h'] + 2
    c = ICard(x0, x1, -2, h, 2.0, ('front', S['dm']), lw=1.4, la=1.1)
    pc = C(p['pencil'])
    if vue == 'general':
        _wall(c, p, x0, x1, -2, h, seed, col='#efe0c8')
        for (a, b, y0, y1) in GEN_FENETRES: _hole_window(c, p, a, b, y0, y1, seed + int(a))
        _blackboard(c, p, GEN_TABLEAU['x0'], GEN_TABLEAU['x1'], GEN_TABLEAU['y0'], GEN_TABLEAU['y1'], seed + 5)
        ch = C(p['chalk'])
        _txt(c, "BON ANNIV'", -20, 124, 15.0, ch, a=0.85, rot=2.0, font='Bangers-Regular.ttf', grain=0.5)
        _txt(c, 'LE SERVEUR !', -14, 104, 12.0, ch, a=0.8, rot=1.0, font='Bangers-Regular.ttf', grain=0.5)
        c.pencil([(60 + math.cos(t) * 14, 96 + math.sin(t) * 6) for t in np.linspace(0, 6.3, 20)], ch, 1.6, 0.6, seed=seed + 41, wob=0.3, over=0)
        c.pencil([(46, 96), (46, 110), (74, 110), (74, 96)], ch, 1.6, 0.6, seed=seed + 42, wob=0.3, over=0)
        for k_ in range(3): c.pencil([(52 + k_ * 8, 110), (52 + k_ * 8, 117)], ch, 1.4, 0.6, seed=seed + 43 + k_, over=0)
        for (sx, sy) in ((-96, 88), (88, 132), (-90, 136)):
            c.pencil([(sx + math.cos(t) * (5 if i % 2 == 0 else 2.2), sy + math.sin(t) * (5 if i % 2 == 0 else 2.2)) for i, t in enumerate(np.linspace(0, 6.28, 11))], ch, 1.2, 0.55, seed=seed + int(sx), over=0, wob=0.1)
        _banner(c, p, 'JOYEUX ANNIVERSAIRE', -300, 300, 196, 14, seed + 60, size=13.0)
        _bunting(c, p, x0 + 10, -150, 178, 20, seed + 61)
        _bunting(c, p, 150, x1 - 10, 178, 20, seed + 62)
        _chain(c, p, -520, -120, 160, 12, seed + 63)
        _chain(c, p, 130, 520, 160, 12, seed + 64)
        for (lx, ly, col) in ((-150, 150, '#e86a5a'), (138, 146, '#6ab0e0'), (470, 150, '#f0c050')):
            _lantern(c, p, lx, ly, 7, col, seed + int(lx))
        _poster(c, p, 152, 74, 36, 44, '#f6e6c8', seed + 70, 0)
        _poster(c, p, 196, 86, 30, 36, '#d8ecf4', seed + 71, 1)
        _poster(c, p, -170, 68, 30, 38, '#f4d8e0', seed + 72, 2)
        _clock(c, p, 232, 150, 13, seed + 73)
        _button(c, p, GEN_BOUTON['x'], GEN_BOUTON['y'], seed + 80)
        _door(c, p, 400, 470, 92, seed + 90, label='COULOIR')
        _shelf(c, p, -560, -500, 120, seed + 95)
    elif vue == 'tele':
        _wall(c, p, x0, x1, -2, h, seed, col='#e9dcc8', soub_col='#a88a6a')
        _shelf(c, p, -150, -62, 104, seed + 10)
        _shelf(c, p, 62, 150, 112, seed + 11)
        _shelf(c, p, -150, -62, 140, seed + 12)
        _poster(c, p, -250, 70, 50, 62, '#2c4a9a', seed + 20, 2)
        _txt(c, 'BEST-OF', -225, 82, 9.0, C('#f0c040'), font='Bangers-Regular.ttf')
        _poster(c, p, 170, 60, 38, 46, '#f6e6c8', seed + 21, 0)
        _poster(c, p, -330, 90, 34, 40, '#f4d8e0', seed + 22, 1)
        _clock(c, p, 96, 158, 12, seed + 23, heure=(9.0, 0.0))
        _bunting(c, p, -400, 400, 182, 18, seed + 30)
        _chain(c, p, -520, 520, 168, 10, seed + 31)
        _door(c, p, 360, 430, 92, seed + 40, label='COULOIR')
        _shelf(c, p, 480, 560, 120, seed + 41)
    elif vue == 'couloir':
        _wall(c, p, x0, x1, -2, h, seed, col='#e4dccb', soub=0.0, ruled=True)
        c.rect(x0, -2, x1, 10, C('#6a5a54'), grain=0.05)
        for i, (a, b) in enumerate(COUL_FENETRES):
            _hole_window(c, p, a, b, 64, 164, seed + i * 13)
        prev = x0 + 20
        for i, (a, b) in enumerate(COUL_FENETRES + [(x1 - 10, x1)]):
            if a - 24 - prev > 40:
                _lockers(c, p, prev, a - 24, 10, 118, seed + i, w=21.0)
                c.rect(prev, 122, a - 24, 128, C('#8a6a54'), grain=0.04)
            prev = b + 24
        for i, (a, b) in enumerate(COUL_FENETRES):
            _beacon(c, p, b + 50, 172, seed + 200 + i)
        _txt(c, 'AILE ARCHIVÉE →', 1420, 150, 7.0, C('#2c2140'))
        c.vgrad(0, 50, 0.8, 1.0)
    elif vue == 'couloir_axe':
        _wall(c, p, x0, x1, -2, h, seed, col='#e4dccb', soub=0.0)
        P_ = COUL_PORTE
        c.rect(P_['x0'] - 8, 0, P_['x1'] + 8, P_['y1'] + 8, C('#b98a5e'), grain=0.06)
        c.pencil_rect(P_['x0'] - 8, 0, P_['x1'] + 8, P_['y1'] + 8, pc, 1.4, 0.75, seed=seed + 1)
        for (a, b) in ((P_['x0'], -3.0), (3.0, P_['x1'])):
            c.rect(a, 0, b, P_['y1'], C('#a87850'), grain=0.06)
            c.pencil_rect(a, 0, b, P_['y1'], pc, 1.2, 0.7, seed=seed + int(a))
            g0, g1 = a + 8, b - 8
            c.rect(g0, 40, g1, P_['y1'] - 10, np.zeros(3, F32), mode='erase', grain=0)        # vitre : trou
            c.rect(g0, 40, g1, P_['y1'] - 10, C('#a8c0e0'), a=0.22, grain=0)                   # teinte du verre
            c.poly([(g0 + 4, P_['y1'] - 14), (g0 + 14, P_['y1'] - 14), (g0 + 4, P_['y1'] - 50)], C('#e8f0ff'), a=0.25, grain=0)
            c.pencil_rect(g0, 40, g1, P_['y1'] - 10, pc, 1.1, 0.7, seed=seed + int(g0))
            c.rect(b - 12 if a < 0 else a + 4, 72, b - 4 if a < 0 else a + 12, 76, C('#d8d0c0'), grain=0)
        c.rect(-26, P_['y1'] + 11, 26, P_['y1'] + 23, C('#f8f2e2'), grain=0)
        _txt(c, 'ARCHIVES', 0, P_['y1'] + 17, 8.0, C('#2c2140'))
        _beacon(c, p, 0, 172, seed + 9)
    elif vue == 'bienvenue':
        dusty = p['poussiere']
        _wall(c, p, x0, x1, -2, h, seed, col='#ebdcc4' if not dusty else '#d8cbb4', soub_col='#a8805a')
        B = BV_TABLEAU
        _blackboard(c, p, B['x0'], B['x1'], B['y0'], B['y1'], seed + 5, poussiere=dusty)
        if dusty:
            _txt(c, 'bienvenue', -60, 118, 16.0, C('#c8d4c8'), a=0.22, rot=2.0, font='Bangers-Regular.ttf', grain=0.6)
        _painted_window(c, p, -470, -360, 56, 160, seed + 20, moon_at=(-430, 136, 9) if p['ciel'][2] else None, blinds=0.25 if dusty else 0.0)
        _painted_window(c, p, -330, -220, 56, 160, seed + 21, blinds=0.45 if dusty else 0.1)
        _clock(c, p, 0, 170, 11, seed + 30, heure=(4.0, 7.0))
        _shelf(c, p, 220, 330, 112, seed + 31)
        _poster(c, p, 360, 80, 40, 50, '#f6e6c8' if not dusty else '#d8ccb0', seed + 32, 0)
        _poster(c, p, 420, 92, 34, 40, '#d8ecf4' if not dusty else '#c8ccc4', seed + 33, 1)
        _bunting(c, p, 200, 500, 176, 14, seed + 34, cols=('#e86a5a', '#f0c050', '#6ab0e0') if not dusty else ('#b88a80', '#c8b080', '#90a0b0'))
        _door(c, p, 420, 490, 92, seed + 40, label='#bienvenue')
        if dusty:
            _cobweb(c, p, x0 + 2, h - 2, 26, 1, seed + 50)
            _cobweb(c, p, x1 - 2, h - 2, 22, -1, seed + 51)
            c.rect(x0, -2, x1, h, C('#9a9088'), a=0.10, grain=0.4)
    if vue != 'couloir_axe':
        c.vgrad(-2, 30, 0.82, 1.0)
    return c


def paint_mur_cote(vue, p, seed, face):
    S = SALLE[vue]
    d0, d1 = S['dn'], S['dm'] + 1
    if face > 0: c = ICard(d0, d1, -2, S['h'] + 2, 2.0, ('side', S['x0'], 1), lw=1.4, la=1.1); U = lambda d: d
    else: c = ICard(-d1, -d0, -2, S['h'] + 2, 2.0, ('side', S['x1'], -1), lw=1.4, la=1.1); U = lambda d: -d
    pc = C(p['pencil'])
    a, b = c.x0, c.x1
    if vue in ('couloir', 'couloir_axe'):
        _wall(c, p, a, b, -2, S['h'] + 2, seed, col='#e4dccb', soub=0.0)
        c.rect(a, -2, b, 10, C('#6a5a54'), grain=0.05)
        if vue == 'couloir_axe':
            # côté gauche : fenêtres peintes (la lune) entre des rangées de casiers ; côté droit : casiers + gyrophares
            segs = np.arange(-150.0, S['dm'] - 40, 170.0)
            for i, dd in enumerate(segs):
                u0, u1 = sorted((U(dd), U(dd + 110)))
                if face > 0 and i % 2 == 1:
                    _painted_window(c, p, u0 + 8, u1 - 8, 64, 160, seed + i, moon_at=((u0 + u1) / 2 + 14, 138, 13) if i == 3 else None)
                else:
                    _lockers(c, p, u0, u1, 10, 118, seed + i * 3 + (0 if face > 0 else 50), w=20.0)
                    c.rect(u0, 122, u1, 128, C('#8a6a54'), grain=0.04)
                if face < 0: _beacon(c, p, U(dd + 140), 168, seed + 300 + i)
    else:
        dusty = p.get('poussiere')
        _wall(c, p, a, b, -2, S['h'] + 2, seed, col='#e9dcc6' if not dusty else '#d6c8b0', soub_col='#a8805a' if vue == 'bienvenue' else '#b98a5e')
        mid = (a + b) / 2
        _poster(c, p, mid - 40, 70, 34, 42, '#f6e6c8', seed + 1, int(seed) % 3)
        _poster(c, p, mid + 30, 80, 30, 36, '#d8ecf4', seed + 2, (int(seed) + 1) % 3)
        _shelf(c, p, mid - 70, mid + 60, 128, seed + 3)
    return c


def paint_canape(p, seed):
    c = ICard(GEN_CANAPE['x0'] - 2, GEN_CANAPE['x1'] + 2, -1, 40, 4.0, ('front', GEN_CANAPE['d']), lw=1.5, la=1.1)
    _couch_front(c, p, GEN_CANAPE['x0'], GEN_CANAPE['x1'], seed, assise=GEN_CANAPE['assise'])
    return c


def paint_fauteuil(p, seed):
    c = ICard(-262, -178, -1, 40, 4.0, ('front', 74.0), lw=1.5, la=1.1)
    _couch_front(c, p, -260, -180, seed, col='#b8544c', assise=12.0, dossier=36.0)
    return c


def paint_canape_dos(p, seed):
    D_ = CANAPE_DOS
    c = ICard(D_['x0'] - 2, D_['x1'] + 2, -1, 36, 4.0, ('front', -14.0), lw=1.5, la=1.1)
    _couch_back(c, p, D_['x0'], D_['x1'], seed, assise=D_['assise'], dossier=D_['dossier'])
    return c


def paint_gateau(p, seed):
    x = GEN_GATEAU['x']
    c = ICard(x - 40, x + 40, -1, 70, 4.0, ('front', GEN_GATEAU['d']), lw=1.5, la=1.1)
    _cake_table(c, p, x, seed)
    return c


def paint_lampadaire(p, seed, x=-130.0, d=60.0):
    c = ICard(x - 20, x + 20, -1, 110, 4.0, ('front', d), lw=1.4)
    pc = C(p['pencil'])
    c.ellipse(x, 1.5, 10, 2.5, C('#3a3036'), grain=0)
    c.rect(x - 0.9, 2, x + 0.9, 88, C('#4a4050'), grain=0)
    shade = [(x - 16, 86), (x + 16, 86), (x + 9, 104), (x - 9, 104)]
    if p['lampes']:
        c.emit_poly(shade, C('#ffe2a8'), grain=0.03)
        c.glow_add(x, 92, 34, 26, '#ffb860', 0.45)
    else:
        c.poly(shade, C('#e8d8b8'), grain=0.04)
    c.pencil(shade, pc, 1.2, 0.7, closed=True, seed=seed)
    return c


def paint_suspension(p, seed, y_top=201.0, x0=-215.0, x1=-165.0, d=80.0):
    c = ICard(-25, 25, 150, y_top, 4.0, ('front', d), lw=1.4)
    pc = C(p['pencil'])
    c.rect(-0.6, 170, 0.6, y_top, C('#3a3040'), grain=0)
    shade = [(-20, 156), (20, 156), (8, 171), (-8, 171)]
    c.poly(shade, C('#f0e2c4'), grain=0.04)
    c.pencil(shade, pc, 1.2, 0.7, closed=True, seed=seed)
    if p['lampes']:
        c.emit_ellipse(0, 156, 9, 2.6, C('#fff2c8'))
        c.glow_add(0, 154, 34, 18, '#ffc070', 0.6)
    return c


def paint_meuble_tele(p, seed):
    c = ICard(TELE['x'] - 66, TELE['x'] + 66, -1, 44, 4.0, ('front', TELE['d'] + 3), lw=1.5, la=1.1)
    _cabinet(c, p, TELE['x'] - 62, TELE['x'] + 62, 24, seed)
    return c


def paint_tele(p, seed):
    c = ICard(TELE['x'] - 46, TELE['x'] + 46, 24, 116, 5.0, ('front', TELE['d']), lw=1.5, la=1.1)
    _tv(c, p, TELE['x'], 26, seed)
    return c


def paint_aile(p, seed):
    """au-delà de la porte vitrée : l'aile archivée, chaude (vue par la vitre)"""
    c = ICard(-160, 160, -2, 210, 1.5, ('none',), lw=1.8, la=1.1)
    pc = C(p['pencil'])
    c.rect(-160, -2, 160, 210, C('#c89060'), grain=0.06)
    c.rect(-160, -2, 160, 30, C('#8a5a3a'), grain=0.06)
    for xx in (-110, 0, 110):
        c.rect(xx - 30, 30, xx + 30, 120, C('#a8704a'), grain=0.06)
        c.pencil_rect(xx - 30, 30, xx + 30, 120, pc, 1.4, 0.6, seed=seed + int(xx))
    yy, xx = np.mgrid[0:c.h, 0:c.w].astype(F32)
    cx, cy = c.T(0, 150)
    g = np.exp(-(((xx - cx) / (150 * c.k)) ** 2 + ((yy - cy) / (110 * c.k)) ** 2))
    c.P = c.P * (0.55 + 0.75 * g)[..., None]
    c.ellipse(0, 172, 14, 4, C('#fff0c0'), grain=0)
    c.U[:] = 1.0
    return c


def paint_pupitre_bv(p, seed):
    c = ICard(-26, 26, -1, 34, 5.0, ('front', 80.0), lw=1.6, la=1.1)
    src = de.paint_pupitre(p, seed)
    c.P, c.A = src.P, src.A
    if p['poussiere']: c.rect(-25, 24, 25, 30, C('#d8d0c4'), a=0.35, mode='atop', grain=0.4)
    return c


def paint_chaise_bv(p, seed):
    """chaise retournée sur le pupitre (salle archivée) ; salle neuve : pas de chaise sur les pupitres"""
    c = ICard(-14, 14, 29, 64, 5.0, ('front', 80.0), lw=1.6, la=1.1)
    if p['poussiere']:
        src = de.paint_chaise(p, seed)
        c.P, c.A = np.ascontiguousarray(src.P[::-1]), np.ascontiguousarray(src.A[::-1])
    return c


def paint_bureau_bv(p, seed):
    c = ICard(150, 270, -1, 44, 4.0, ('front', 138.0), lw=1.5, la=1.1)
    pc = C(p['pencil'])
    wood = C('#9a6a42')
    c.rect(154, 0, 160, 30, wood * 0.8); c.rect(260, 0, 266, 30, wood * 0.8)
    c.rect(152, 22, 268, 30, wood, grain=0.07)
    c.rect(214, 2, 262, 22, wood * 0.9, grain=0.06)
    for yy in (8, 15):
        c.rect(230, yy, 246, yy + 1.5, C('#d8c050'), grain=0)
    c.pencil_rect(152, 22, 268, 30, pc, 1.3, 0.7, seed=seed)
    c.pencil_rect(214, 2, 262, 22, pc, 1.1, 0.6, seed=seed + 1)
    c.ellipse(178, 33, 7, 3, C('#5a8ac0'), grain=0)      # globe
    c.rect(177, 30, 179, 33, C('#4a4050'))
    c.ellipse(178, 39, 6, 6, C('#5a8ac0'), grain=0.03); c.ellipse(176, 40, 2.5, 3, C('#6aa060'), grain=0)
    for k_ in range(4):
        c.rect(196 + k_ * 0.6, 30 + k_ * 2.2, 222 - k_ * 0.6, 32 + k_ * 2.2, C(['#d85a4a', '#4a7ad0', '#e8b040', '#f4ecd8'][k_]), grain=0.04)
    if p['poussiere']: c.rect(152, 28, 268, 30, C('#d8d0c4'), a=0.4, mode='atop', grain=0.4)
    return c


def paint_lampe_bv(p, seed):
    L = BV_LAMPE
    c = ICard(-24, 24, 130, SALLE['bienvenue']['h'] + 1, 4.0, ('front', L['d']), lw=1.4)
    pc = C(p['pencil'])
    c.rect(-0.6, 160, 0.6, 192, C('#3a3040'), grain=0)
    shade = [(-18, L['y']), (18, L['y']), (5, L['y'] + 15), (-5, L['y'] + 15)]
    c.poly(shade, C('#3a6a5a'), grain=0.05)
    c.pencil(shade, pc, 1.2, 0.7, closed=True, seed=seed)
    c.rect(-5, L['y'] + 15, 5, L['y'] + 18, C('#3a6a5a') * 0.8)
    if p['lampes']:
        c.emit_ellipse(0, L['y'] - 0.5, 9, 2.8, C('#fff2c8'))
        c.glow_add(0, L['y'] - 2, 30, 14, '#ffc070', 0.7)
    return c


def paint_rayon_bv(p, seed):
    """cône de lumière de la lampe (additif : alpha nul), visible dans l'air poussiéreux"""
    c = ICard(-110, 110, -1, 150, 1.5, ('none',))
    if not p['lampes']: return c
    yy, xx = np.mgrid[0:c.h, 0:c.w].astype(F32)
    X = c.x0 + (xx + 0.5) / c.k; Y = c.y1 - (yy + 0.5) / c.k
    top = BV_LAMPE['y'] - 2
    half = 13 + (top - Y) * 0.42
    inside = smoothstep(1.0, 0.65, np.abs(X) / np.maximum(half, 1)) * smoothstep(top + 2, top - 6, Y)
    fall = 0.55 + 0.45 * np.clip(Y / top, 0, 1)
    n = nfbm(c.w, c.h, seed + 5, octaves=3, base=6, stretch=(1, 3))
    a = inside * fall * (0.6 + 0.4 * n) * 0.32
    c.P = (a[..., None] * C('#ffd090')[None, None, :]).astype(F32)
    c.A[:] = 0.0
    c.U[:] = 1.0
    return c


PAINTERS = {
    'canape': paint_canape, 'fauteuil': paint_fauteuil, 'gateau': paint_gateau, 'canape_dos': paint_canape_dos,
    'meuble_tele': paint_meuble_tele, 'tele': paint_tele, 'aile': paint_aile,
    'pupitre_bv': paint_pupitre_bv, 'chaise_bv': paint_chaise_bv, 'bureau_bv': paint_bureau_bv, 'lampe_bv': paint_lampe_bv,
    'rayon_bv': paint_rayon_bv,
}


def _painter(vue, name):
    if name == 'mur': return lambda p, s: paint_mur(vue, p, s)
    if name == 'mur_g': return lambda p, s: paint_mur_cote(vue, p, s + 11, 1)
    if name == 'mur_d': return lambda p, s: paint_mur_cote(vue, p, s + 23, -1)
    if name == 'plafond': return lambda p, s: _ceiling(vue, p, s + 31)
    if name == 'lampadaire':
        return (lambda p, s: paint_lampadaire(p, s, -130.0, 60.0)) if vue == 'general' else (lambda p, s: paint_lampadaire(p, s, 240.0, 100.0))
    if name == 'suspension':
        return lambda p, s: paint_suspension(p, s, SALLE[vue]['h'] + 1)
    return PAINTERS[name]


# ------------------------------------------------------------------ éclairage
def _coords(c, gs=4):
    """coordonnées monde (X, Y, D) d'une grille réduite de la carte"""
    ww, hh = max(2, int(math.ceil(c.w / gs))), max(2, int(math.ceil(c.h / gs)))
    a = c.x0 + (np.arange(ww, dtype=F32) + 0.5) * (c.w / ww) / c.k
    b = c.y1 - (np.arange(hh, dtype=F32) + 0.5) * (c.h / hh) / c.k
    A, B = np.meshgrid(a, b)
    g = c.geo
    if g[0] == 'front': return A, B, np.full_like(A, g[1])
    if g[0] == 'side': return np.full_like(A, g[1]), B, (A if g[2] > 0 else -A)
    if g[0] == 'bottom': return A, np.full_like(A, g[1]), B
    if g[0] == 'floor': return A, np.zeros_like(A), B
    return None


def _win_patches(vue, s):
    """taches de lumière des fenêtres : polygones (plan, données) obtenus en projetant les coins des fenêtres selon la direction de
    la lumière sur le sol (y = 0), le mur du fond et le mur de droite"""
    S = SALLE[vue]
    fen = s.get('fen')
    if not fen: return []
    col, I, (lx, ly, lz) = fen
    wins = []                                   # (x0, x1, y0, y1, plan, valeur) ; plan = ('d', d) ou ('x', x)
    if vue == 'general':
        wins = [(a, b, y0, y1, ('d', S['dm'])) for (a, b, y0, y1) in GEN_FENETRES]
    elif vue == 'tele':
        wins = [(a, b, y0, y1, ('d', dw)) for (a, b, y0, y1, dw) in s['fen_src']]
    elif vue == 'couloir':
        wins = [(a, b, 64.0, 164.0, ('d', S['dm'])) for (a, b) in COUL_FENETRES]
    elif vue == 'bienvenue':
        wins = [(-470.0, -360.0, 56.0, 160.0, ('d', S['dm'])), (-330.0, -220.0, 56.0, 160.0 - (65 if s.get('poussiere') else 10), ('d', S['dm']))]
    elif vue == 'couloir_axe':
        segs = np.arange(-150.0, S['dm'] - 40, 170.0)
        wins = [(dd + 8, dd + 102, 64.0, 160.0, ('x', S['x0'])) for i, dd in enumerate(segs) if i % 2 == 1]
    out = []
    for (a, b, y0, y1, pl) in wins:
        if pl[0] == 'd':
            corners = [(a, y0, pl[1]), (b, y0, pl[1]), (b, y1, pl[1]), (a, y1, pl[1])]
        else:
            corners = [(pl[1], y0, a), (pl[1], y0, b), (pl[1], y1, b), (pl[1], y1, a)]
        fl = []
        for (x, y, d) in corners:
            t = y / max(1e-3, -ly)
            fl.append((x + lx * t, d + lz * t))
        out.append(('floor', None, fl))
        if vue == 'tele':                       # la lumière qui file vers le mur de la télé
            wl = []
            for (x, y, d) in corners:
                t = (S['dm'] - d) / lz
                wl.append((x + lx * t, y + ly * t))
            out.append(('front', S['dm'], wl))
        if vue == 'couloir_axe':                # vers le mur de droite
            wl = []
            for (x, y, d) in corners:
                t = (S['x1'] - x) / lx
                wl.append((d + lz * t, y + ly * t))
            out.append(('side', S['x1'], wl))
    return [(pl, v, pts, C(col) / 255.0 * I) for (pl, v, pts) in out]


def light_map(c, s, vue):
    co = _coords(c)
    if co is None: return None
    X, Y, Dd = co
    L = np.empty(X.shape + (3,), F32)
    L[:] = C(s['amb']) / 255.0
    for (x, y, d, col, I, r) in s['pts']:
        g = np.exp(-((X - x) ** 2 + (Y - y) ** 2 + (Dd - d) ** 2) / (r * r)) * I
        L += g[..., None] * (C(col) / 255.0)[None, None, :]
    L = cv2.resize(L, (c.w, c.h), interpolation=cv2.INTER_LINEAR)
    g = c.geo
    for (pl, v, pts, col) in _win_patches(vue, s):
        if pl == 'floor' and g[0] != 'floor': continue
        if pl == 'front' and not (g[0] == 'front' and abs(g[1] - v) < 3): continue
        if pl == 'side' and not (g[0] == 'side' and abs(g[1] - v) < 3): continue
        if pl == 'side' and g[2] < 0: pts = [(-u, y) for (u, y) in pts]
        m, x0, y0 = c.mask_poly(c.TP(pts))
        b = int(4 * c.k) + 2
        m = cv2.GaussianBlur(np.pad(m, b), (0, 0), 1.6 * c.k)
        x0 -= b; y0 -= b
        r = c._roi(x0, y0, m.shape[1], m.shape[0])
        if r is None: continue
        X0, Y0, X1, Y1 = r
        L[Y0:Y1, X0:X1] += m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None] * col[None, None, :]
    return L


def _sepia(P, A):
    """flash-back : sépia clair (jamais sombre), sur couleur prémultipliée"""
    a = np.maximum(A, 1e-3)[..., None]
    col = np.where(A[..., None] > 0.004, P / a, P)
    l = col @ np.array([0.114, 0.587, 0.299], F32)
    l = 42.0 + 0.80 * l
    tone = C('#f2dcb2') / 255.0
    sep = l[..., None] * tone[None, None, :] * 1.04
    out = col * 0.22 + sep * 0.78
    return np.where(A[..., None] > 0.004, out * a, out)


def finish(c, s, vue, sepia=False):
    """éclairage + lueurs + étalonnage -> BGRA prémultiplié uint8"""
    if c.geo[0] != 'none':
        L = light_map(c, s, vue)
        if L is not None:
            U = c.U[..., None]
            c.P = c.P * (L * (1 - U) + U)
    for f in c.post: f()
    if sepia:
        c.P = _sepia(c.P, c.A)
        g = de.grain_roi(37, 91, c.w, c.h)
        c.P *= (1.0 + 0.05 * g)[..., None]
    return c.pm8()


# ------------------------------------------------------------------ cache des textures
_TEX = {}


def _key(vue, lum):
    return hashlib.md5(json.dumps([VERSION, de.VERSION, vue, lum, LUM[(vue, lum)], PB], sort_keys=True, default=str).encode()).hexdigest()[:10]


def _split(card, tex, name, t, step=110.0):
    """coupe une carte de côté / plafond en tranches de profondeur (chacune son flou)"""
    k = card['k']
    d0, d1 = card['d0'], card['d1']
    n = max(1, int(math.ceil((d1 - d0) / step)))
    out = []
    if k == 'side':
        kk = tex.shape[1] / (d1 - d0)
    else:
        kk = tex.shape[0] / (d1 - d0)
    for i in range(n):
        a, b = d0 + (d1 - d0) * i / n, d0 + (d1 - d0) * (i + 1) / n
        nm = f'{name}#{i}'
        if nm not in t:
            if k == 'side':
                i0, i1 = (int(round((a - d0) * kk)), int(round((b - d0) * kk))) if card.get('face', 1) > 0 else (int(round((d1 - b) * kk)), int(round((d1 - a) * kk)))
                t[nm] = np.ascontiguousarray(tex[:, i0:max(i0 + 2, i1)])
            else:
                j0, j1 = int(round((d1 - b) * kk)), int(round((d1 - a) * kk))
                t[nm] = np.ascontiguousarray(tex[j0:max(j0 + 2, j1)])
        cc = dict(card); cc['t'] = nm; cc['d0'] = a; cc['d1'] = b; cc['dsort'] = 0.5 * (a + b)
        out.append(cc)
    return out


def textures(vue, lum):
    key = (vue, lum)
    t = _TEX.get(key)
    if t is not None: return t
    path = os.path.join(CACHE, f'int_{vue}_{lum}_{_key(vue, lum)}.npz')
    if os.path.exists(path):
        d = np.load(path)
        t = {k: d[k] for k in d.files}
    else:
        s, p = spec_lum(vue, lum)
        seed = 6100 + 37 * VUES.index(vue)
        t = {}
        names = sorted({c['t'] for c in SCENES[vue]() if not c['t'].startswith('ext_')})
        for n in names:
            c = _painter(vue, n)(p, seed)
            t[n] = finish(c, s, vue, s.get('sepia', False))
        c = _floor_tex(vue, p, seed + 700)
        t['sol'] = finish(c, s, vue, s.get('sepia', False))
        os.makedirs(CACHE, exist_ok=True)
        tmp = path[:-4] + f'.{os.getpid()}.tmp.npz'
        np.savez_compressed(tmp, **t)
        os.replace(tmp, path)
    s = LUM[(vue, lum)]
    if s.get('ext'):                            # le dehors : textures de la cour (déjà en cache), même lumière
        te = de.textures('cour', s['ext'])
        for n in ('ciel', 'ecole', 'arbres_fond', 'arbres_milieu'):
            t['ext_' + n] = te[n]
    _TEX[key] = t
    return t


def cards_of(vue, t):
    out = []
    for c in SCENES[vue]():
        if c['k'] in ('side', 'bottom') and c['t'] in t:
            out += _split(c, t[c['t']], c['t'], t)
        else:
            out.append(c)
    return out


# ------------------------------------------------------------------ rendu
BANDES = [(1500.0, 1e9), (600.0, 1500.0), (300.0, 600.0), (175.0, 300.0), (95.0, 175.0), (40.0, 95.0), (-30.0, 40.0), (-1e9, -30.0)]
SHARP = 6


def _depth(c):
    if 'dsort' in c: return c['dsort']
    if 'd' in c: return c['d']
    return 0.5 * (c['d0'] + c['d1'])


def _floor(P, t, vue, decal, dof, blur_x):
    """sol en perspective (lignes du tampon -> profondeur), limité à la salle (alpha), flou de profondeur par ligne"""
    S = SALLE[vue]
    Wb, Hb = P.Wb, P.Hb
    y0 = max(0, int(math.floor(P.yh)) + 1)
    if y0 >= Hb: return None, None, Hb
    rows = np.arange(y0, Hb, dtype=F32) + 0.5 - P.yh
    rows = np.maximum(rows, 0.4)
    srow = rows / P.hc
    v = P.Fq / srow - P.D
    keep = v <= S['dm'] + 1.0
    xs = np.arange(Wb, dtype=F32) + 0.5 - P.xc
    u = P.cx + xs[None, :] / srow[:, None]
    tex = t['sol']
    k = tex.shape[1] / (S['x1'] - S['x0'])
    v1 = S['dm'] + 2
    lu = ((u - S['x0']) * k - 0.5).astype(F32)
    lv = np.broadcast_to(((v1 - np.maximum(v, S['dn'] - 28.0)) * k - 0.5)[:, None], u.shape).astype(F32)
    fl = cv2.remap(tex, lu, lv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(F32)
    if decal is not None and decal.get('img') is not None:
        kd = decal['k']
        du = ((u - decal['u0']) * kd - 0.5).astype(F32)
        dv = np.broadcast_to(((decal['v1'] - v) * kd - 0.5)[:, None], u.shape).astype(F32)
        dc = cv2.remap(decal['img'], du, dv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(F32)
        a = dc[..., 3:4] / 255.0 * 0.85
        fl[..., :3] = fl[..., :3] * (1 - a) + dc[..., :3] * 0.85 * (fl[..., 3:4] / 255.0)
    fl[~keep] = 0
    fl = np.clip(fl, 0, 255).astype(np.uint8)
    sig_row = np.array([coc(P.vue, P.z, float(vv), dof) for vv in v[::8]], F32) * P.q
    sig_row = np.interp(np.arange(len(v)), np.arange(0, len(v), 8), sig_row).astype(F32)
    smax = float(sig_row.max()) if len(sig_row) else 0.0
    if smax > 0.6:
        s1 = min(smax, 2.5)
        out = fl.astype(F32)
        w1 = np.clip(sig_row / s1, 0, 1)[:, None, None]
        out = out * (1 - w1) + soft_blur(fl, s1).astype(F32) * w1
        if smax > s1 + 0.5:
            w2 = np.clip((sig_row - s1) / (smax - s1), 0, 1)[:, None, None]
            out = out * (1 - w2) + soft_blur(fl, smax).astype(F32) * w2
        fl = np.clip(out, 0, 255).astype(np.uint8)
    if blur_x * P.q > 3:
        fl = cv2.blur(fl, (int(blur_x * P.q) | 1, 1))
    return fl, y0, Hb


def _draw(buf, t, c, P, four=True):
    tex = t.get(c['t'])
    if tex is None: return
    if c['k'] == 'front': _draw_front(buf, tex, c, P, four)
    else: _draw_quad(buf, tex, c, P, four)


def render(cam, spec, decal=None, dof=None, blur_x=0.0):
    vue, lum = spec['vue'], spec['lum']
    raw = decal.raw if isinstance(decal, de._Decals) else (tuple(decal) if isinstance(decal, (tuple, list)) else ())
    sol_dec, mur_dec, _ = de._split_decals(raw)
    elum = LUM[(vue, lum)].get('ext') or 'nuit'
    fdec = de.floor_decal_tex(tuple(d for d in sol_dec if d[0] in ('scorch', 'crack', 'dirt', 'crater')), elum)
    roll = cam.get('roll', 0.0)
    shx, shy = cam.get('shx', 0.0), cam.get('shy', 0.0)
    q = 0.5
    if abs(roll) > 0.01:
        cr, sr = abs(math.cos(math.radians(roll))), abs(math.sin(math.radians(roll)))
        Wf, Hf = int(W * cr + H * sr) + 8, int(W * sr + H * cr) + 8
        ox = oy = 0.0
    else:
        Wf, Hf = W, H
        ox, oy = shx, shy
    Wb, Hb = int(math.ceil(Wf * q)), int(math.ceil(Hf * q))
    P = Proj(cam, vue, q, Wb, Hb, ox * q, oy * q)
    t = textures(vue, lum)
    cards = sorted(cards_of(vue, t), key=lambda c: -_depth(c))
    S = SALLE[vue]
    buf = np.zeros((Hb, Wb, 3), np.uint8)
    buf[:] = np.clip(C('#e0d4c0') * C(LUM[(vue, lum)]['amb']) / 255.0 * 0.8, 0, 255).astype(np.uint8)
    floor_done = False
    sharp = []
    for bi, (dlo, dhi) in enumerate(BANDES):
        group = [c for c in cards if dlo <= _depth(c) < dhi]
        if not floor_done and (any(_depth(c) <= S['dm'] + 0.5 for c in group) or bi == len(BANDES) - 1):
            fl, y0, y1 = _floor(P, t, vue, fdec, dof, blur_x)
            if fl is not None: _over(buf, fl, 0, y0)
            floor_done = True
        if bi == SHARP and abs(roll) <= 0.01:
            sharp = group; continue
        if not group: continue
        layer = np.zeros((Hb, Wb, 4), np.uint8)
        for c in group: _draw(layer, t, c, P)
        dm = float(np.median([_depth(c) for c in group]))
        sig = coc(vue, P.z, min(dm, 6000.0), dof) * q
        if bi == 0: sig = max(sig, 1.2)
        layer = soft_blur(layer, sig)
        sp = P.s(dm) / max(1e-6, P.s(0.0))
        bxl = blur_x * q * sp
        if bxl > 2: layer = cv2.blur(layer, (int(bxl) | 1, 1))
        _over(buf, layer, 0, 0)
        if mur_dec and S['dm'] >= dlo and S['dm'] < dhi:
            _wall_decals(buf, mur_dec, P, vue, elum)
    if abs(roll) > 0.01:
        c_, s_ = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        R = np.array([[c_, s_, 0], [-s_, c_, 0], [0, 0, 1.0]])
        M = np.array([[1, 0, W / 2 + shx], [0, 1, H / 2 + shy], [0, 0, 1.0]]) @ R @ np.array([[1 / q, 0, -Wb / (2 * q)], [0, 1 / q, -Hb / (2 * q)], [0, 0, 1.0]])
        return cv2.warpAffine(buf, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    out = cv2.resize(buf, (W, H), interpolation=cv2.INTER_LINEAR)
    if sharp:
        P2 = Proj(cam, vue, 1.0, W, H, ox, oy)
        layer = np.zeros((H, W, 4), np.uint8)
        for c in sharp: _draw(layer, t, c, P2)
        sig = coc(vue, P2.z, float(np.median([_depth(c) for c in sharp])), dof)
        layer = soft_blur(layer, sig)
        _over(out, layer, 0, 0)
    return out


def _wall_decals(buf, mur_dec, P, vue, elum):
    """cratères / fissures (D.decal('mur_cratere', x, y, r)) sur le mur du fond"""
    S = SALLE[vue]
    for (kind, u, v, r, seed) in mur_dec:
        tex = de.wall_decal_tex(kind, r, seed, elum)
        R = r * 1.9
        x0, x1, y0, y1 = u - R, u + R, v - R, v + R
        k = tex.shape[1] / (x1 - x0)
        cx0, cx1, cy0, cy1 = max(x0, S['x0']), min(x1, S['x1']), max(y0, 0.0), min(y1, S['h'])
        if cx1 <= cx0 or cy1 <= cy0: continue
        i0, i1 = int(round((cx0 - x0) * k)), int(round((cx1 - x0) * k))
        j0, j1 = int(round((y1 - cy1) * k)), int(round((y1 - cy0) * k))
        sub = np.ascontiguousarray(tex[j0:j1, i0:i1])
        if sub.size == 0: continue
        sub = (sub.astype(F32) * np.array([0.8, 0.8, 0.8, 1.0], F32)).astype(np.uint8)
        _draw_front(buf, sub, dict(t=f'dec{seed}_{i0}_{j0}_{i1}_{j1}_{vue}', x0=x0 + i0 / k, x1=x0 + i1 / k, y0=y1 - j1 / k, y1=y1 - j0 / k, d=S['dm'] - 0.2), P, False)


# ------------------------------------------------------------------ API pour les scènes
def parse(variant):
    parts = str(variant).split('.')
    if len(parts) < 2 or parts[0] != 'ecole' or parts[1] not in SALLE: return None
    vue = parts[1]
    lum = parts[2] if len(parts) > 2 and parts[2] else LUM_DEFAUT[vue]
    if (vue, lum) not in LUM:
        raise ValueError(f"décor intérieur « {vue} » : lumière inconnue « {lum} » (lumières : {', '.join(LUMIERES[vue])})")
    return dict(vue=vue, lum=lum, opts=set(parts[3:]))


def variante(vue='general', lumiere=None):
    return f'ecole.{vue}.{lumiere or LUM_DEFAUT[vue]}'


def bg(vue='general', lumiere=None, mix=None, **kw):
    """dict pour D.bg. mix=('noir', 0.4) : mélange avec une autre lumière de la même vue (fondu animé : moves.mix_to)."""
    d = dict(kind='world', variant=variante(vue, lumiere), **kw)
    if mix: d['mix'] = (variante(vue, mix[0]), float(mix[1]))
    return d


def x_ecran(D, fx, d=0.0, vue='general'):
    """x monde qui tombe à la fraction fx (0..1) de la largeur de l'écran pour un objet à la profondeur d (caméra actuelle)"""
    cam = D.cam
    z = cam.z * getattr(cam, 'zmul', 1.0)
    Dv = de.distance(vue, z)
    s = z * Dv / (Dv + d)
    return cam.cx + (fx * W - W / 2) / s


# ------------------------------------------------------------------ effets (enregistrés dans fx.FX par install())
def _cam_d(cam):
    return dict(cx=cam.cx, cy=cam.cy, z=cam.z, roll=cam.roll, hc=cam.hc, shx=cam.shx, shy=cam.shy)


def _proj_fx(cam, vue):
    """projection plein écran + matrice de roulis (comme le premier plan de la cour)"""
    return Proj(_cam_d(cam), vue, 1.0, W, H, 0.0, 0.0), de._roll_M(cam)


def _pt(P, R, x, y, d):
    X, Y = P.pt(x, y, d)
    v = R @ np.array([X, Y, 1.0])
    return float(v[0]), float(v[1]), P.s(d)


def _place(dst, img, M, sg, add=False):
    """image BGR(A) -> écran par la matrice M (3x3, image -> écran), flou sg ; BGRA prémultiplié = 'over', BGR + add = additif"""
    h, w = img.shape[:2]
    pad = int(sg * 3) + 3
    cor = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.0]])
    bx0, by0 = int(max(-pad, cor[0].min() - pad)), int(max(-pad, cor[1].min() - pad))
    bx1, by1 = int(min(W + pad, cor[0].max() + pad)), int(min(H + pad, cor[1].max() + pad))
    if bx1 <= bx0 or by1 <= by0 or bx1 < 0 or by1 < 0 or bx0 > W or by0 > H: return
    Mr = np.array([[1, 0, -bx0], [0, 1, -by0], [0, 0, 1.0]]) @ M
    out = cv2.warpAffine(img, Mr[:2], (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if sg > 0.4: out = soft_blur(out, sg)
    if add:
        X0, Y0 = max(0, bx0), max(0, by0); X1, Y1 = min(W, bx1), min(H, by1)
        if X1 > X0 and Y1 > Y0:
            dst[Y0:Y1, X0:X1] = cv2.add(dst[Y0:Y1, X0:X1], out[Y0 - by0:Y1 - by0, X0 - bx0:X1 - bx0, :3])
    else:
        _over(dst, out, bx0, by0)


def _rect_M(P, R, x0, x1, y0, y1, d, w, h):
    """matrice image (w x h) -> écran pour un rectangle monde vertical (x0..x1, y0..y1) à la profondeur d"""
    X0, Y0 = P.pt(x0, y1, d); X1, Y1 = P.pt(x1, y0, d)
    sx, sy = (X1 - X0) / w, (Y1 - Y0) / h
    return R @ np.array([[sx, 0, X0 + 0.5 * sx - 0.5], [0, sy, Y0 + 0.5 * sy - 0.5], [0, 0, 1.0]])


# ---- la télé
_ECR = {}


def _font(name, px):
    from PIL import ImageFont
    fp = os.path.join(paths.FONTS, name)
    if not os.path.exists(fp): fp = os.path.join(paths.FONTS, 'Montserrat-ExtraBold.ttf')
    return ImageFont.truetype(fp, px)


def _text_img(txt, px, font='Bangers-Regular.ttf'):
    from PIL import Image, ImageDraw
    key = (txt, px, font)
    m = _ECR.get(key)
    if m is None:
        f = _font(font, px)
        bb = f.getbbox(txt)
        im = Image.new('L', (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), 0)
        ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), txt, fill=255, font=f)
        m = np.asarray(im, F32) / 255.0
        _ECR[key] = m
    return m


def _stamp(img, m, cx, cy, col, a=1.0):
    h, w = m.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(img.shape[1], x0 + w), min(img.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    mm = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None] * a
    img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - mm) + np.asarray(col, F32) * mm


ECW, ECH = 256, 200


def contenu_ecran(contenu, age, seed, titre='BEST-OF'):
    """image BGR float (ECH, ECW) de l'écran : 'neige', 'rouge', 'bestof', 'mire', 'eteint', ou chemin d'une image
    (« …{i}… » = une image par numéro d'image de l'effet)"""
    r = rng(seed * 1009 + age * 7919)
    if contenu == 'neige':
        n = r.random((ECH // 3, ECW // 3)).astype(F32)
        img = cv2.resize(n, (ECW, ECH), interpolation=cv2.INTER_NEAREST)[..., None] * np.array([235, 235, 225], F32)
        bar = (age * 5) % (ECH + 60) - 30
        yy = np.arange(ECH, dtype=F32)[:, None, None]
        img *= 0.75 + 0.35 * np.exp(-((yy - bar) / 18.0) ** 2)
        return img
    if contenu == 'rouge':
        yy, xx = np.mgrid[0:ECH, 0:ECW].astype(F32)
        d = np.hypot(xx - ECW / 2, yy - ECH / 2) / (ECW / 2)
        img = (C('#ff3a24') * (1 - d[..., None] * 0.55) + C('#5a0808') * (d[..., None] * 0.55))
        img *= (0.92 + 0.08 * np.sin(yy * 1.6))[..., None]
        pulse = 0.5 + 0.5 * math.sin(age * 0.25)
        ring = np.exp(-((d - 0.42 - 0.04 * pulse) / 0.035) ** 2)
        img += ring[..., None] * C('#ffd0a0') * 0.6
        img = img * (1 - smoothstep(0.12, 0.10, d)[..., None]) + C('#fff0d0')[None, None, :] * smoothstep(0.12, 0.10, d)[..., None]
        for i in range(3):                              # bandes de glitch
            if r.random() < 0.6:
                y0 = int(r.random() * ECH); hh = int(3 + r.random() * 12); sh = int((r.random() - 0.5) * 60)
                img[y0:y0 + hh] = np.roll(img[y0:y0 + hh], sh, axis=1) * 1.15
        return img
    if contenu == 'bestof':
        yy, xx = np.mgrid[0:ECH, 0:ECW].astype(F32)
        cols = np.array([hexc(c) for c in ('#e86a5a', '#f0c050', '#6ab0e0', '#7cc070', '#c47ad0')], F32)
        band = ((xx + yy + age * 3) // 34).astype(int) % 5
        img = cols[band] * 0.85
        m = _text_img(titre, 64)
        _stamp(img, cv2.dilate(m, np.ones((7, 7), np.uint8)), ECW / 2, ECH / 2 - 6, C('#1a1420'))
        _stamp(img, m, ECW / 2, ECH / 2 - 6, C('#ffffff'))
        sc = 1.0 + 0.04 * math.sin(age * 0.3)
        st = _text_img('★', 30, 'Montserrat-ExtraBold.ttf')
        for k_ in range(3):
            _stamp(img, st, ECW / 2 + (k_ - 1) * 70 * sc, ECH * 0.82, C('#fff4c0'))
        return img
    if contenu == 'mire':
        cols = ['#c0c0c0', '#c0c000', '#00c0c0', '#00c000', '#c000c0', '#c00000', '#0000c0']
        img = np.zeros((ECH, ECW, 3), F32)
        for i, c in enumerate(cols): img[:, i * ECW // 7:(i + 1) * ECW // 7] = C(c)
        return img
    if contenu == 'eteint' or contenu is None:
        return None
    path = str(contenu)
    if '{i}' in path: path = path.format(i=age)
    key = ('img', path)
    im = _ECR.get(key)
    if im is None:
        im = cv2.imread(path if os.path.isabs(path) else os.path.join(paths.ROOT if hasattr(paths, 'ROOT') else '.', path))
        if im is None: im = np.zeros((ECH, ECW, 3), np.uint8)
        im = cv2.resize(im, (ECW, ECH), interpolation=cv2.INTER_AREA).astype(F32)
        if len(_ECR) > 64: _ECR.clear()
        _ECR[key] = im
    return im.copy()


def _crt(img, seed, age):
    """aspect tube cathodique : lignes, vignette, bords arrondis (alpha), léger flou"""
    yy, xx = np.mgrid[0:ECH, 0:ECW].astype(F32)
    u, v = (xx / ECW - 0.5) * 2, (yy / ECH - 0.5) * 2
    vig = 1 - 0.35 * (u * u + v * v) ** 1.5
    img = img * vig[..., None] * (0.9 + 0.1 * (np.mod(yy, 3) < 1.5))[..., None]
    img = cv2.GaussianBlur(img, (0, 0), 0.8)
    rr = np.maximum(np.abs(u) - 0.86, 0) ** 2 + np.maximum(np.abs(v) - 0.82, 0) ** 2
    a = smoothstep(0.0062, 0.0, rr)
    img = img + np.exp(-((u + 0.45) ** 2 / 0.08 + (v + 0.6) ** 2 / 0.05))[..., None] * 40.0     # reflet du verre
    out = np.empty((ECH, ECW, 4), np.uint8)
    out[..., :3] = np.clip(img * a[..., None], 0, 255); out[..., 3] = np.clip(a * 255, 0, 255)
    return out


def ecran(D, dur, contenu='neige', vue='tele', bombe=None, lueur=1.0, titre='BEST-OF', layer='under', delay=0):
    """image de la vieille télé (vue 'tele' : sur l'écran ; vue 'general' : la télé est derrière la caméra, seule sa lueur
    colorée éclaire la salle). contenu : 'neige' | 'rouge' (Metallix) | 'bestof' (titre=…) | 'mire' | 'eteint' | chemin d'image
    ('…{i}…' = une image par image de l'effet). bombe=(debut, duree, ampleur) : l'écran se bombe vers la caméra (sc. 5).
    lueur : force de la lumière que l'écran jette sur le décor (0 = aucune). Couche 'under' : derrière les persos."""
    return D.fx('int_ecran', dur, layer, delay=delay, contenu=contenu, vue=vue, bombe=tuple(bombe) if bombe else None,
                lueur=float(lueur), titre=titre)


def fx_ecran(dst, cam, age, dur, seed, p):
    vue = p.get('vue', 'tele')
    img = contenu_ecran(p.get('contenu', 'neige'), age, seed, p.get('titre', 'BEST-OF'))
    lu = p.get('lueur', 1.0)
    fl = 0.85 + 0.15 * math.sin(age * 0.9 + 1.3) * math.sin(age * 0.37)
    col = (img.reshape(-1, 3).mean(0) if img is not None else np.zeros(3, F32))
    if vue != 'tele':
        if img is None or lu <= 0: return
        g = np.linspace(0, 1, 90, dtype=F32)[:, None] ** 1.6
        wash = cv2.resize(np.repeat(g, 160, 1), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * (col / 255.0) * (60.0 * lu * fl)
        dst[:] = cv2.add(dst, np.clip(wash, 0, 255).astype(np.uint8))
        return
    E = TELE_ECRAN
    P, R = _proj_fx(cam, vue)
    sc = 1.0
    b = p.get('bombe')
    if b:
        t0, n, amp = b
        u = min(1.0, max(0.0, (age - t0) / max(1, n)))
        sc = 1.0 + amp * (u * u * (3 - 2 * u))
    cx, cy = (E['x0'] + E['x1']) / 2, (E['y0'] + E['y1']) / 2
    hw, hh = (E['x1'] - E['x0']) / 2 * sc, (E['y1'] - E['y0']) / 2 * sc
    d = E['d'] - 0.4 - (sc - 1.0) * 30.0
    sg = coc(vue, P.z, d)
    if img is not None:
        tex = _crt(img, seed, age)
        M = _rect_M(P, R, cx - hw, cx + hw, cy - hh, cy + hh, d, ECW, ECH)
        _place(dst, tex, M, sg)
    if img is not None and lu > 0:
        X, Y, s = _pt(P, R, cx, cy, E['d'])
        cc = tuple(float(v) for v in np.clip(col * 1.1 + 25, 0, 255))
        glow(dst, X, Y, 150 * s, 110 * s, color=cc, gain=0.55 * lu * fl * min(1.0, sc))
        Xf, Yf, sf = _pt(P, R, cx, 0.0, E['d'] - 60)
        glow(dst, Xf, Yf, 170 * sf, 40 * sf, color=cc, gain=0.35 * lu * fl)


# ---- l'alarme (gyrophares qui pulsent)
ALARMES = {
    'couloir': [(b + 50.0, 174.5, SALLE['couloir']['dm'] - 0.5) for (a, b) in COUL_FENETRES],
    'couloir_axe': [(SALLE['couloir_axe']['x1'] - 0.5, 170.5, dd + 140.0) for dd in np.arange(-150.0, SALLE['couloir_axe']['dm'] - 40, 170.0)] + [(0.0, 174.5, SALLE['couloir_axe']['dm'] - 0.5)],
    'general': [(GEN_BOUTON['x'] + 26, GEN_BOUTON['y'] + 52, GEN_BOUTON['d'] - 0.5)],
}


def alarme(D, dur, vue='couloir', force=0.5, periode=40, couleur='#ff3a20', layer='under', delay=0):
    """pulsation douce de l'alarme : les gyrophares du décor s'allument en rythme et teintent un peu la salle.
    force 0..1 (0,3-0,5 = douce), periode en images (40 = 1,6 s à 25 i/s). Couche 'under' : les persos ne sont pas teintés
    ('over' : la lueur passe aussi sur eux)."""
    return D.fx('int_alarme', dur, layer, delay=delay, vue=vue, force=float(force), periode=float(periode), couleur=couleur)


def fx_alarme(dst, cam, age, dur, seed, p):
    vue = p.get('vue', 'couloir')
    v = p.get('force', 0.5) * (0.5 - 0.5 * math.cos(2 * math.pi * age / max(2.0, p.get('periode', 40.0))))
    if v < 0.01: return
    col = C(p.get('couleur', '#ff3a20'))
    cc = tuple(float(x) for x in col)
    dst[:] = cv2.add(dst, np.full_like(dst, 0) + np.clip(col * 0.10 * v, 0, 255).astype(np.uint8))
    P, R = _proj_fx(cam, vue)
    for (x, y, d) in ALARMES.get(vue, ()):
        if P.D + d < 0.2 * P.D: continue
        X, Y, s = _pt(P, R, x, y + 2.5, d)
        if X < -400 or X > W + 400: continue
        glow(dst, X, Y, 70 * s, 55 * s, color=cc, gain=0.8 * v)
        glow(dst, X, Y, 9 * s, 9 * s, color=(220.0, 230.0, 255.0), gain=1.6 * v)
        Xf, Yf, sf = _pt(P, R, x, 0.0, max(d - 40, -0.5 * P.D))
        glow(dst, Xf, Yf, 90 * sf, 22 * sf, color=cc, gain=0.35 * v)


# ---- poussière dans le rayon de la lampe
def poussiere(D, dur, vue='bienvenue', n=70, zone=None, layer='over', delay=0):
    """grains de poussière qui flottent dans la lumière (par défaut : le cône de la lampe de #bienvenue).
    zone=(x, y, d, demi-largeur, demi-hauteur, demi-profondeur) en px monde."""
    if zone is None: zone = (BV_LAMPE['x'], 70.0, BV_LAMPE['d'], 55.0, 70.0, 50.0)
    return D.fx('int_poussiere', dur, layer, delay=delay, vue=vue, n=int(n), zone=tuple(float(v) for v in zone))


def fx_poussiere(dst, cam, age, dur, seed, p):
    vue = p.get('vue', 'bienvenue')
    x0, y0, d0, sx, sy, sd = p['zone']
    P, R = _proj_fx(cam, vue)
    r = rng(seed + 77)
    n = p.get('n', 70)
    fade = min(1.0, age / 12.0, (dur - age) / 12.0 if dur > 24 else 1.0)
    for i in range(n):
        bx, by, bd = (r.random() - 0.5) * 2, (r.random() - 0.5) * 2, (r.random() - 0.5) * 2
        f1, f2, ph = 0.6 + r.random(), 0.5 + r.random(), r.random() * 6.28
        y = y0 + by * sy + 6 * math.sin(age * 0.011 * f2 + ph) - (age * 0.03 * f1) % (2 * sy) * 0.15
        cone = 13 + max(0.0, (BV_LAMPE['y'] - y)) * 0.42 if vue == 'bienvenue' else sx
        x = x0 + bx * min(sx, cone) * 0.95 + 4 * math.sin(age * 0.017 * f1 + ph * 2)
        d = d0 + bd * sd
        if P.D + d < 0.2 * P.D: continue
        X, Y, s = _pt(P, R, x, y, d)
        sg = coc(vue, P.z, d)
        rad = max(1.2, 0.45 * s + sg * 1.4)
        tw = 0.55 + 0.45 * math.sin(age * 0.15 * f2 + ph * 3)
        gain = 0.9 * tw * fade * min(1.0, (2.2 / rad) ** 1.2)
        glow(dst, X, Y, rad, rad, color=(200.0, 235.0, 255.0), gain=gain)


# ---- le tableau qui s'écrit à la craie
_TAB = {}


def tableau(D, dur, texte, vue='bienvenue', debut=0, duree=None, taille=None, couleur='#f4f2ea', police='Bangers-Regular.ttf',
            layer='under', delay=0):
    """texte écrit à la craie sur le tableau (vue 'bienvenue' ou 'general'), qui s'écrit de gauche à droite à partir de
    l'image debut de l'effet, en duree images (défaut : 3 images par lettre ; 0 = déjà écrit). '\\n' = ligne suivante.
    taille = hauteur des lettres en px monde (défaut : selon le tableau)."""
    if duree is None: duree = 3 * len(texte.replace('\n', ''))
    return D.fx('int_tableau', dur, layer, delay=delay, texte=texte, vue=vue, debut=int(debut), duree=int(duree),
                taille=None if taille is None else float(taille), couleur=couleur, police=police)


def _tab_tex(vue, texte, taille, couleur, police):
    key = (vue, texte, taille, couleur, police)
    t = _TAB.get(key)
    if t is not None: return t
    B = TABLEAUX[vue]
    k = 6.0
    w, h = int((B['x1'] - B['x0']) * k), int((B['y1'] - B['y0']) * k)
    lines = texte.split('\n')
    if taille is None: taille = min(26.0, (B['y1'] - B['y0']) * 0.7 / max(1, len(lines)))
    m = np.zeros((h, w), F32)
    spans = []                                  # (ligne, x0, x1) en texels
    lh = taille * 1.25 * k
    ytop = h / 2 - lh * len(lines) / 2
    for i, ln in enumerate(lines):
        mm = _text_img(ln, max(8, int(taille * k)), police) if ln.strip() else np.zeros((4, 4), F32)
        if mm.shape[1] > w - 20: mm = cv2.resize(mm, (w - 20, int(mm.shape[0] * (w - 20) / mm.shape[1])))
        cy = ytop + lh * (i + 0.5)
        x0 = int(w / 2 - mm.shape[1] / 2); y0 = int(cy - mm.shape[0] / 2)
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(w, x0 + mm.shape[1]), min(h, y0 + mm.shape[0])
        m[Y0:Y1, X0:X1] = np.maximum(m[Y0:Y1, X0:X1], mm[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0])
        spans.append((Y0, Y1, X0, X1, len(ln)))
    g = de.grain_roi(13, 57, w, h)
    m *= np.clip(0.62 + 0.38 * (g * 0.5 + 0.5) + 0.12, 0, 1)
    t = dict(m=m, spans=spans, col=C(couleur), k=k)
    if len(_TAB) > 16: _TAB.clear()
    _TAB[key] = t
    return t


def fx_tableau(dst, cam, age, dur, seed, p):
    vue = p.get('vue', 'bienvenue')
    B = TABLEAUX[vue]
    t = _tab_tex(vue, p['texte'], p.get('taille'), p.get('couleur', '#f4f2ea'), p.get('police', 'Bangers-Regular.ttf'))
    n = max(1, p.get('duree', 0))
    u = 1.0 if p.get('duree', 0) <= 0 else min(1.0, max(0.0, (age - p.get('debut', 0)) / n))
    if u <= 0: return
    m = t['m']
    tot = sum(sp[4] for sp in t['spans']) or 1
    rev = np.zeros_like(m)
    left = u * tot
    for (Y0, Y1, X0, X1, nch) in t['spans']:
        if left <= 0: break
        f = min(1.0, left / max(1, nch)); left -= nch
        xe = int(X0 + (X1 - X0) * f)
        rev[Y0:Y1, X0:xe] = m[Y0:Y1, X0:xe]
    h, w = m.shape
    tex = np.zeros((h, w, 4), np.uint8)
    tex[..., :3] = np.clip(rev[..., None] * t['col'] * 0.92, 0, 255); tex[..., 3] = np.clip(rev * 235, 0, 255)
    P, R = _proj_fx(cam, vue)
    M = _rect_M(P, R, B['x0'], B['x1'], B['y0'], B['y1'], B['d'] - 0.3, w, h)
    sc = abs(M[0, 0]) + abs(M[0, 1])
    if sc < 0.6:                                 # réduction : on pré-réduit (anticrénelage)
        f = max(1, int(1 / max(sc, 1e-3) / 1.2))
        tex = cv2.resize(tex, (max(2, w // f), max(2, h // f)), interpolation=cv2.INTER_AREA)
        M = _rect_M(P, R, B['x0'], B['x1'], B['y0'], B['y1'], B['d'] - 0.3, tex.shape[1], tex.shape[0])
    _place(dst, tex, M, coc(vue, P.z, B['d']))


# ---- premier plan : canapé de dos, porte vitrée, pupitres…
def paint_porte_vitree(p, seed):
    """mur + double porte vitrée (premier plan) : on voit à travers les grandes vitres (teinte légère + reflets)"""
    c = ICard(-420, 420, -2, 214, 2.0, ('front', -40.0), lw=1.5, la=1.1)
    pc = C(p['pencil'])
    _wall(c, p, -420, 420, -2, 214, seed, col='#e4dccb', soub=0.0)
    c.rect(-420, -2, 420, 10, C('#6a5a54'), grain=0.05)
    c.rect(-80, 0, 80, 180, C('#b98a5e'), grain=0.06)
    c.pencil_rect(-80, 0, 80, 180, pc, 1.6, 0.8, seed=seed + 1)
    for (a, b) in ((-72.0, -2.0), (2.0, 72.0)):
        c.rect(a, 0, b, 172, C('#a87850'), grain=0.06)
        g0, g1 = a + 8, b - 8
        c.rect(g0, 16, g1, 162, np.zeros(3, F32), mode='erase', grain=0)
        c.rect(g0, 16, g1, 162, C('#b0c8ec'), a=0.13, grain=0)
        for (o, w_, al) in ((10, 9, 0.20), (24, 4, 0.14)):
            c.poly([(g0 + o, 162), (g0 + o + w_, 162), (g0 + o + w_ - 40, 16), (g0 + o - 40, 16)], C('#eef4ff'), a=al, grain=0)
        c.rect(g0, 16, g1, 26, C('#dde8f8'), a=0.12, grain=0)               # buée en bas de la vitre
        c.pencil_rect(g0, 16, g1, 162, pc, 1.2, 0.75, seed=seed + int(a))
        c.rect(a + 6, 78, b - 6, 84, C('#c8c8d0'), grain=0)                  # barre anti-panique
        c.pencil_rect(a + 6, 78, b - 6, 84, pc, 1.0, 0.6, seed=seed + int(a) + 3)
        c.pencil_rect(a, 0, b, 172, pc, 1.4, 0.75, seed=seed + int(a) + 5)
    c.rect(-34, 188, 34, 202, C('#f8f2e2'), grain=0.03)
    c.pencil_rect(-34, 188, 34, 202, pc, 1.0, 0.6, seed=seed + 9)
    _txt(c, 'ARCHIVES', 0, 195, 8.5, C('#2c2140'))
    return c


def paint_av_ecole(name):
    f = {'pupitre': de.paint_pupitre, 'chaise': de.paint_chaise, 'pile': de.paint_pile, 'cartable': de.paint_cartable,
         'boule': de.paint_boule}[name]

    def g(p, seed):
        src = f(p, seed)
        c = ICard(src.x0, src.x1, src.y0, src.y1, src.k, ('front', -40.0))
        c.P, c.A = src.P, src.A
        return c
    return g


AVANT = {'canape_dos': (paint_canape_dos, (CANAPE_DOS['x0'] - 2, CANAPE_DOS['x1'] + 2, -1, 36)),
         'porte_vitree': (paint_porte_vitree, (-420, 420, -2, 214)),
         'pupitre': (paint_av_ecole('pupitre'), (-26, 26, -1, 34)), 'chaise': (paint_av_ecole('chaise'), (-14, 14, -1, 34)),
         'pile': (paint_av_ecole('pile'), (-18, 18, -1, 30)), 'cartable': (paint_av_ecole('cartable'), (-14, 14, -1, 24)),
         'boule': (paint_av_ecole('boule'), (-8, 8, -1, 12))}
_AV = {}


def textures_avant(vue, lum):
    t = _AV.get((vue, lum))
    if t is None:
        path = os.path.join(CACHE, f'int_avant_{vue}_{lum}_{_key(vue, lum)}.npz')
        if os.path.exists(path):
            d = np.load(path); t = {k: d[k] for k in d.files}
        else:
            s, p = spec_lum(vue, lum)
            t = {}
            for i, (n, (f, _)) in enumerate(AVANT.items()):
                c = f(p, 7000 + i * 13)
                c.geo = ('front', -40.0)
                t[n] = finish(c, s, vue, s.get('sepia', False))
            os.makedirs(CACHE, exist_ok=True)
            tmp = path[:-4] + f'.{os.getpid()}.tmp.npz'
            np.savez_compressed(tmp, **t); os.replace(tmp, path)
        _AV[(vue, lum)] = t
    return t


def premier_plan(D, dur, vue='tele', lumiere=None, objets=None, flou=1.0, layer='over', delay=0):
    """objets DEVANT les persos, posés dans le monde : [(nom, x, d[, miroir[, y]])] (d < 0 = devant le plan des persos).
    noms : canape_dos (dos du canapé : la bande assise, de dos, devant la télé ; persos assis à y = 13, d = 0,
    canapé à d ≈ -14), porte_vitree (mur + double porte vitrée : on filme À TRAVERS la vitre, porte à d ≈ -40), pupitre, chaise,
    pile, cartable, boule. Flou de profondeur : net au plan des persos (d = 0). x_ecran(D, 0.1, d) : x pour un bord d'écran."""
    lum = lumiere or LUM_DEFAUT[vue]
    if objets is None: objets = [('canape_dos', 0.0, -14.0)] if vue in ('tele', 'general') else [('pupitre', x_ecran(D, 0.08, -60, vue), -60.0)]
    objs = [(str(o[0]), float(o[1]), float(o[2]), bool(o[3]) if len(o) > 3 else False, float(o[4]) if len(o) > 4 else 0.0) for o in objets]
    return D.fx('int_avant', dur, layer, delay=delay, vue=vue, lum=lum, objs=objs, flou=float(flou))


def fx_avant(dst, cam, age, dur, seed, p):
    vue, lum = p.get('vue', 'tele'), p.get('lum', 'soir')
    P, R = _proj_fx(cam, vue)
    ta = textures_avant(vue, lum)
    k = p.get('flou', 1.0)
    for (nom, x, d, mir, yb) in sorted(p.get('objs', ()), key=lambda o: -o[2]):
        if P.D + d < 0.12 * P.D: continue
        tex = ta.get(nom)
        if tex is None: continue
        x0, x1, y0, y1 = AVANT[nom][1]
        if mir: tex = np.ascontiguousarray(tex[:, ::-1])
        M = _rect_M(P, R, x + x0, x + x1, yb + y0, yb + y1, d, tex.shape[1], tex.shape[0])
        sg = min(de.DOF_MAX * 1.3, (de.DOF_A * P.z + de.DOF_B) * k * abs(d) / max(1.0, P.D + d))
        sc = abs(M[0, 0]) + abs(M[0, 1])
        if sc < 0.6:
            f = max(1, int(1 / max(sc, 1e-3) / 1.2))
            tex = cv2.resize(tex, (max(2, tex.shape[1] // f), max(2, tex.shape[0] // f)), interpolation=cv2.INTER_AREA)
            M = _rect_M(P, R, x + x0, x + x1, yb + y0, yb + y1, d, tex.shape[1], tex.shape[0])
        _place(dst, tex, M, sg)


# ---- grain de vieux film (flash-back)
def grain(D, dur, force=0.07, scintillement=0.035, layer='under', delay=0):
    """grain et scintillement de vieux film (flash-back, lumière 'neuve') ; 'under' = le décor seul, 'top' = toute l'image"""
    return D.fx('int_grain', dur, layer, delay=delay, force=float(force), scint=float(scintillement))


def fx_grain(dst, cam, age, dur, seed, p):
    r = rng(seed * 31 + age * 977)
    n = (r.random((H // 3, W // 3)).astype(F32) - 0.5) * 2
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    f = 1.0 + p.get('scint', 0.035) * (r.random() - 0.5) * 2
    out = dst.astype(F32) * f + (n * 255 * p.get('force', 0.07))[..., None]
    if r.random() < 0.25:                                   # rayure verticale fugitive
        x = int(r.random() * W)
        out[:, x:x + 2] = out[:, x:x + 2] * 0.85 + 40
    dst[:] = np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ enregistrement dans backdrop (après decor_ecole)
def install():
    from . import backdrop
    if getattr(backdrop, '_interieurs_installe', False): return
    og, orb = backdrop.get, backdrop.render_bg

    def get(variant):
        if isinstance(variant, str):
            sp = parse(variant)
            if sp is not None: return {'_int': sp}
        return og(variant)

    def render_bg(cam, bd, decal=None, dof=None, blur_x=0.0):
        if isinstance(bd, dict) and '_int' in bd:
            return render(cam, bd['_int'], decal=decal, dof=dof, blur_x=blur_x)
        return orb(cam, bd, decal=decal, dof=dof, blur_x=blur_x)

    backdrop.get, backdrop.render_bg = get, render_bg
    backdrop._interieurs_installe = True
    from . import fx as _fx
    _fx.FX.update(int_ecran=fx_ecran, int_alarme=fx_alarme, int_poussiere=fx_poussiere, int_tableau=fx_tableau,
                  int_avant=fx_avant, int_grain=fx_grain)


install()
