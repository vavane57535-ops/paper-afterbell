"""Décors RÉALISTES, VIVANTS et RÉACTIFS du film 2 — entièrement fabriqués par le code (aucune image importée).

Principe (voir engine/DECOR2.md) :
- un décor = un ciel volumétrique (nuages qui dérivent), des cartes peintes à des profondeurs réelles (montagnes, ville,
  bâtiments, arbres, mobilier…), un SOL en vraie perspective (matière procédurale éclairée + tracé + reflets), des éléments
  dynamiques (lampes, fenêtres, écrans, fumées, drapeaux, particules) ; brume atmosphérique et flou de profondeur par calque ;
- chaque image est une fonction pure de la liste d'affichage : le temps du décor (`bg['r2t']`), les évènements
  (`bg['r2ev']`) et les dégâts (`bg['r2dg']`) y sont enregistrés ;
- API des scènes / du moteur de combat : pose(), choc(), degat(), lumiere(), repare(), info().
Variante de fond : 'r2.<décor>.<lumière>.<état>' (kind='world'). Même caméra que le moteur (distance 300, comme render.depth_cam)."""
import math, os, pickle, zlib
import numpy as np
import cv2
from .gfx import W, H, hexc, rng, over_pm, smoothstep
from . import gfx, paths
from . import decor2_mat as M
from .decor2_mat import col, F32

VERSION = 3                    # à augmenter quand la peinture change (invalide le cache)
DCAM = 300.0                   # distance caméra -> plan des persos (unités monde)
DSPLIT = 220.0                 # au-delà : calques rendus en demi-résolution (ils sont flous de toute façon)
SKY_W, SKY_H = 2048, 512       # ciel : colonne = azimut (périodique), ligne SKY_H = horizon


def mrgb(h):
    """'#rrggbb' -> multiplicateur BGR (0..1+)"""
    return col(h) / 255.0


# ------------------------------------------------------------------ lumières
# L = d'où vient la lumière clé dans l'image (x<0 : de la gauche ; y<0 : d'en haut). mur/sol/veg = teinte des surfaces.
LUM = {
    'jour': dict(zen='#2c69bd', mid='#6fa8e0', hor='#d3e6f5', sol=dict(az=0.30, el=0.58, c='#fff8e0', r=13, halo=0.55),
                 nu=dict(couvert=0.40, sombre='#93a2bb', clair='#ffffff', bord='#ffffff'), L=(-0.55, -0.75),
                 mur='#fff6e6', ombre='#8f9bb8', sol_mul='#fff4e2', veg='#ffffff', brume='#cfe0f0', brume_k=0.16, expo=1.0,
                 nuit=False, allume=0.0, vitre_h='#7fb0e6', vitre_b='#e6eef6',
                 sprite=dict(mul='#fffaf0', rim='#fff2cc', rim_amt=0.30, ombre=(0.55, 0.26, 0.42), ton=(0.10, 0.16)),
                 post=dict(grade=dict(curve=0.22, sat=1.06), bloom=0.30, vignette=0.22), part='pollen'),
    'matin': dict(zen='#5b8fd0', mid='#a9c8e8', hor='#ffe9c9', sol=dict(az=0.72, el=0.20, c='#fff0c8', r=15, halo=0.9),
                  nu=dict(couvert=0.34, sombre='#a9a7bd', clair='#fff4e0', bord='#ffe2b0'), L=(0.8, -0.45),
                  mur='#ffeed6', ombre='#9aa0c4', sol_mul='#ffeeda', veg='#fff6e0', brume='#f4e6d2', brume_k=0.30, expo=1.0,
                  nuit=False, allume=0.05, vitre_h='#a6c6ea', vitre_b='#ffe8c8',
                  sprite=dict(mul='#fff2e2', rim='#ffe6b0', rim_amt=0.45, ombre=(-1.1, 0.30, 0.36), ton=(0.12, 0.18)),
                  post=dict(grade=dict(curve=0.20, sat=1.04, highlights=(-4, 6, 12)), bloom=0.42, vignette=0.24), part='pollen'),
    'dore': dict(zen='#4a6fae', mid='#c9a58c', hor='#ffd08a', sol=dict(az=0.24, el=0.16, c='#fff0b8', r=16, halo=1.2),
                 nu=dict(couvert=0.46, sombre='#7c6a86', clair='#ffd9a0', bord='#fff0c0'), L=(-0.85, -0.38),
                 mur='#ffd9a8', ombre='#7f779f', sol_mul='#ffd6a2', veg='#ffe2a6', brume='#f2c08a', brume_k=0.34, expo=1.0,
                 nuit=False, allume=0.12, vitre_h='#9fb4d8', vitre_b='#ffd9a0',
                 sprite=dict(mul='#ffeccd', rim='#ffd98a', rim_amt=0.62, ombre=(1.35, 0.34, 0.40), ton=(0.16, 0.22)),
                 post=dict(grade=dict(curve=0.26, sat=1.08, shadows=(10, 2, 6), highlights=(-6, 6, 14)), bloom=0.50, vignette=0.28), part='poussiere'),
    'crepuscule': dict(zen='#2a2f6e', mid='#8d5a8e', hor='#ff9a56', sol=dict(az=0.50, el=0.05, c='#ffc070', r=18, halo=1.5),
                       nu=dict(couvert=0.52, sombre='#3d335e', clair='#ff8f5a', bord='#ffd08a'), L=(0.0, -0.25),
                       mur='#c98f86', ombre='#5a4f86', sol_mul='#d79a84', veg='#b98a70', brume='#e58a5c', brume_k=0.40, expo=0.96,
                       nuit=False, allume=0.45, lampes=True, vitre_h='#5a5a9a', vitre_b='#ffa868',
                       sprite=dict(mul='#f1d6cc', rim='#ffb066', rim_amt=0.75, ombre=(0.15, -0.55, 0.36), ton=(0.10, 0.24)),
                       post=dict(grade=dict(curve=0.30, sat=1.10, shadows=(14, 0, 8), highlights=(-8, 4, 14)), bloom=0.55, vignette=0.32), part='poussiere'),
    'nuit': dict(zen='#070b1e', mid='#131c40', hor='#2a3a6a', sol=dict(az=0.66, el=0.50, c='#eef2ff', r=17, halo=0.55, lune=True),
                 nu=dict(couvert=0.30, sombre='#0d1228', clair='#44527e', bord='#8f9cc8'), L=(0.5, -0.8), etoiles=1.0,
                 mur='#5d6a94', ombre='#2b3156', sol_mul='#6672a0', veg='#4a5a7a', brume='#1c2850', brume_k=0.34, expo=1.0,
                 nuit=True, allume=0.38, lampes=True, vitre_h='#1c2646', vitre_b='#3a4a78',
                 sprite=dict(mul='#b9c3e6', rim='#aebcf0', rim_amt=0.55, ombre=(-0.5, 0.24, 0.30), ton=(0.08, 0.20)),
                 post=dict(grade=dict(curve=0.24, sat=1.0, shadows=(10, 2, 0)), bloom=0.60, vignette=0.36), part='lucioles'),
    'aube': dict(zen='#5d7fc0', mid='#c9b7d6', hor='#ffd3b0', sol=dict(az=0.60, el=0.07, c='#ffe6c0', r=16, halo=1.3),
                 nu=dict(couvert=0.30, sombre='#8f86aa', clair='#ffd2c0', bord='#fff0d8'), L=(0.7, -0.3),
                 mur='#f2d6cc', ombre='#8a86b4', sol_mul='#f0d2c8', veg='#e6d2c0', brume='#f7d9c6', brume_k=0.44, expo=1.0,
                 nuit=False, allume=0.10, vitre_h='#9fb0dc', vitre_b='#ffd9c0',
                 sprite=dict(mul='#fbe9e0', rim='#ffdcc0', rim_amt=0.55, ombre=(-1.2, 0.32, 0.30), ton=(0.10, 0.18)),
                 post=dict(grade=dict(curve=0.18, sat=1.02, highlights=(0, 4, 10)), bloom=0.50, vignette=0.24), part='brume'),
    'orage': dict(zen='#1b1f2c', mid='#3a4050', hor='#6d6f78', sol=dict(az=0.40, el=0.50, c='#c8ccd8', r=10, halo=0.25),
                  nu=dict(couvert=0.86, sombre='#1c202b', clair='#7c8292', bord='#a8aebb'), L=(-0.3, -0.9),
                  mur='#8f96a6', ombre='#4a4f62', sol_mul='#8c93a4', veg='#74808a', brume='#5a606e', brume_k=0.46, expo=0.95,
                  nuit=False, allume=0.30, lampes=True, vitre_h='#3a4254', vitre_b='#7a8090',
                  sprite=dict(mul='#d2d6e2', rim='#c8d0e8', rim_amt=0.40, ombre=(0.2, 0.22, 0.26), ton=(0.06, 0.16)),
                  post=dict(grade=dict(curve=0.26, sat=0.92), bloom=0.40, vignette=0.34), part='cendres'),
    'rouge': dict(zen='#06040a', mid='#1c0a12', hor='#7a1c1c', sol=dict(az=0.5, el=0.40, c='#ff4a3a', r=22, halo=0.9),
                  nu=dict(couvert=0.60, sombre='#0a0508', clair='#5a1418', bord='#c0302a'), L=(0.0, -0.6),
                  mur='#a0747c', ombre='#4a2c3c', sol_mul='#a67a80', veg='#6a4a4e', brume='#4a1418', brume_k=0.36, expo=1.0,
                  nuit=True, allume=0.10, lampes=True, vitre_h='#1c0a12', vitre_b='#5a1a1c', glitch=True,
                  sprite=dict(mul='#e6d2d2', rim='#ff6a50', rim_amt=0.60, ombre=(0.0, 0.26, 0.30), ton=(0.08, 0.20)),
                  post=dict(grade=dict(curve=0.26, sat=1.04, lift=(6, 4, 8)), bloom=0.60, vignette=0.34), part='braises'),
    'neige': dict(zen='#7f98be', mid='#b9c8dc', hor='#eef2f8', sol=dict(az=0.34, el=0.30, c='#fff6e6', r=12, halo=0.5),
                  nu=dict(couvert=0.72, sombre='#8a98b4', clair='#f6f8fc', bord='#ffffff'), L=(-0.4, -0.8),
                  mur='#eef2fb', ombre='#8a98bc', sol_mul='#f2f6ff', veg='#dfe8f2', brume='#dde5f0', brume_k=0.55, expo=1.0,
                  nuit=False, allume=0.55, lampes=True, vitre_h='#8fa6c8', vitre_b='#dfe6f0',
                  sprite=dict(mul='#f1f4fb', rim='#ffffff', rim_amt=0.36, ombre=(0.35, 0.20, 0.28), ton=(0.08, 0.14)),
                  post=dict(grade=dict(curve=0.20, sat=1.02, shadows=(8, 3, 0)), bloom=0.42, vignette=0.24), part='neige'),
    # ---- intérieurs
    'int_neon': dict(zen='#101418', mid='#1c2228', hor='#2a3238', sol=dict(az=0.5, el=0.9, c='#e8f4ff', r=1, halo=0.0),
                     nu=dict(couvert=0.0, sombre='#000000', clair='#101418', bord='#202830'), L=(0.0, -1.0),
                     mur='#dfe8e6', ombre='#5a6670', sol_mul='#d8e2e0', veg='#b8c8c0', brume='#8a98a0', brume_k=0.05, expo=1.0,
                     nuit=True, allume=0.0, lampes=True, vitre_h='#3a4650', vitre_b='#8a98a0',
                     sprite=dict(mul='#eef4f2', rim='#e8f6ff', rim_amt=0.40, ombre=(0.0, 0.16, 0.34), ton=(0.06, 0.16)),
                     post=dict(grade=dict(curve=0.22, sat=1.0, shadows=(6, 4, 0)), bloom=0.50, vignette=0.34), part='poussiere'),
    'int_jour': dict(zen='#3f7cc8', mid='#86b6e4', hor='#dcebf6', sol=dict(az=0.3, el=0.55, c='#fff8e0', r=12, halo=0.5),
                     nu=dict(couvert=0.4, sombre='#93a2bb', clair='#ffffff', bord='#ffffff'), L=(-0.6, -0.7),
                     mur='#f6efe4', ombre='#a9a6b4', sol_mul='#f4ecde', veg='#ffffff', brume='#e6e2d8', brume_k=0.05, expo=1.0,
                     nuit=False, allume=0.0, vitre_h='#7fb0e6', vitre_b='#e6eef6',
                     sprite=dict(mul='#fbf4ea', rim='#fff0d0', rim_amt=0.32, ombre=(0.5, 0.20, 0.34), ton=(0.08, 0.14)),
                     post=dict(grade=dict(curve=0.20, sat=1.04), bloom=0.36, vignette=0.26), part='poussiere'),
    'int_soir': dict(zen='#2a2f6e', mid='#8d5a8e', hor='#ff9a56', sol=dict(az=0.5, el=0.06, c='#ffc070', r=18, halo=1.4),
                     nu=dict(couvert=0.5, sombre='#3d335e', clair='#ff8f5a', bord='#ffd08a'), L=(0.3, -0.7),
                     mur='#e6c7a6', ombre='#6a5a78', sol_mul='#e2c2a0', veg='#c8a080', brume='#c08a60', brume_k=0.06, expo=0.96,
                     nuit=False, allume=0.5, lampes=True, vitre_h='#5a5a9a', vitre_b='#ffa868',
                     sprite=dict(mul='#f4dcc6', rim='#ffc27a', rim_amt=0.50, ombre=(-0.4, 0.20, 0.34), ton=(0.10, 0.20)),
                     post=dict(grade=dict(curve=0.26, sat=1.06, shadows=(10, 2, 6)), bloom=0.50, vignette=0.32), part='poussiere'),
    'int_nuit': dict(zen='#070b1e', mid='#131c40', hor='#2a3a6a', sol=dict(az=0.66, el=0.5, c='#eef2ff', r=17, halo=0.5, lune=True),
                     nu=dict(couvert=0.3, sombre='#0d1228', clair='#44527e', bord='#8f9cc8'), L=(0.5, -0.8), etoiles=1.0,
                     mur='#59648e', ombre='#2a2f52', sol_mul='#5c6894', veg='#4a5a7a', brume='#1a2244', brume_k=0.05, expo=1.0,
                     nuit=True, allume=0.3, lampes=False, vitre_h='#1c2646', vitre_b='#3a4a78',
                     sprite=dict(mul='#aeb8de', rim='#9fb2f2', rim_amt=0.55, ombre=(0.4, 0.18, 0.26), ton=(0.06, 0.20)),
                     post=dict(grade=dict(curve=0.24, sat=0.98, shadows=(10, 2, 0)), bloom=0.55, vignette=0.38), part='poussiere'),
    'int_alarme': dict(zen='#16060a', mid='#3a0c12', hor='#7a1c1c', sol=dict(az=0.5, el=0.4, c='#ff4a3a', r=20, halo=0.8),
                       nu=dict(couvert=0.6, sombre='#0a0508', clair='#5a1418', bord='#c0302a'), L=(0.0, -0.9),
                       mur='#c98a8a', ombre='#4a2030', sol_mul='#c48686', veg='#8a5a5a', brume='#5a1418', brume_k=0.08, expo=1.0,
                       nuit=True, allume=0.2, lampes=True, vitre_h='#1c0a12', vitre_b='#5a1a1c',
                       sprite=dict(mul='#f0cccc', rim='#ff5a44', rim_amt=0.62, ombre=(0.0, 0.18, 0.30), ton=(0.08, 0.22)),
                       post=dict(grade=dict(curve=0.26, sat=1.06), bloom=0.60, vignette=0.36), part='poussiere'),
    'int_cyan': dict(zen='#04101c', mid='#0a2a40', hor='#1c5a78', sol=dict(az=0.5, el=0.5, c='#8af0ff', r=16, halo=0.6),
                     nu=dict(couvert=0.4, sombre='#04101c', clair='#1c5a78', bord='#5ad0e8'), L=(0.0, -0.9),
                     mur='#86b6c8', ombre='#243a52', sol_mul='#80b0c4', veg='#5a8a9a', brume='#0c3048', brume_k=0.10, expo=1.0,
                     nuit=True, allume=0.2, lampes=True, vitre_h='#0a1c2c', vitre_b='#1c5a78',
                     sprite=dict(mul='#cfe6f0', rim='#6ae6ff', rim_amt=0.60, ombre=(0.0, 0.18, 0.28), ton=(0.08, 0.20)),
                     post=dict(grade=dict(curve=0.24, sat=1.04), bloom=0.60, vignette=0.36), part='poussiere'),
    'espace': dict(zen='#05030f', mid='#120a30', hor='#2a1c66', sol=dict(az=0.3, el=0.6, c='#c8d0ff', r=9, halo=0.3),
                   nu=dict(couvert=0.0, sombre='#0a0620', clair='#3a2c7a', bord='#7a6ad0'), L=(-0.4, -0.8), etoiles=2.2,
                   mur='#b6b0e6', ombre='#3a3470', sol_mul='#a8a2e0', veg='#8a84c0', brume='#1c1450', brume_k=0.10, expo=1.0,
                   nuit=True, allume=0.6, lampes=True, vitre_h='#1c1650', vitre_b='#5865f2',
                   sprite=dict(mul='#d6d2f4', rim='#9aa4ff', rim_amt=0.60, ombre=(0.0, 0.20, 0.22), ton=(0.08, 0.20)),
                   post=dict(grade=dict(curve=0.24, sat=1.06), bloom=0.65, vignette=0.36), part='pixels'),
    'noir': dict(zen='#020204', mid='#050508', hor='#0c0c14', sol=dict(az=0.5, el=0.9, c='#404050', r=1, halo=0.0),
                 nu=dict(couvert=0.0, sombre='#000000', clair='#101018', bord='#202030'), L=(0.0, -1.0),
                 mur='#8a8a9a', ombre='#2a2a3a', sol_mul='#7a7a8a', veg='#5a5a6a', brume='#06060a', brume_k=0.5, expo=1.0,
                 nuit=True, allume=0.0, vitre_h='#101018', vitre_b='#202030',
                 sprite=dict(mul='#dcdce8', rim='#e8e8ff', rim_amt=0.45, ombre=(0.0, 0.16, 0.20), ton=(0.06, 0.18)),
                 post=dict(grade=dict(curve=0.22, sat=0.96), bloom=0.55, vignette=0.42), part='lueurs'),
}
ALIAS_LUM = {'coucher': 'dore', 'soir': 'crepuscule', 'sombre': 'orage', 'glitch': 'rouge', 'siege': 'crepuscule', 'apresmidi': 'dore'}


# ------------------------------------------------------------------ scène en construction (utilisée par decor2_lieux)
class Sc:
    """constructeur de décor : ciel, cartes (plans verticaux face caméra), sol, éléments dynamiques, repères."""

    def __init__(self, nom, lum, etat):
        self.nom, self.lum_nom, self.etat = nom, lum, etat
        self.lum = dict(LUM[lum])
        self.cartes = []; self.sol_ = None; self.ciel_ = None; self.plafond_ = None
        self.part = []; self.fenetres = []; self.flaques = []; self.fumees = []; self._memo = {}
        self.info = dict(x=(-2500.0, 2500.0), reperes={}, murs=[], poussiere='#b8ab98', sol='dur')
        self.look = {}

    # -- teintes
    def mur(self, face=1.0):
        return mrgb(self.lum['ombre']) * (1 - face) + mrgb(self.lum['mur']) * face

    def brume_amt(self, d):
        return float(1 - math.exp(-max(0.0, d) * self.lum['brume_k'] / 1000.0))

    # -- ciel
    def ciel(self, etoiles=None, sans_nuages=False, vitesse=1.0, extra=None, dessous=None):
        """dessous (décors sans sol) : 'degrade' = le ciel continue sous l'horizon en s'assombrissant ; 'miroir' = espace"""
        lm = self.lum; r = rng(77)
        v = np.linspace(0, 1, SKY_H, dtype=F32)[:, None, None] ** 1.25
        zen, mid, hor = col(lm['zen']), col(lm['mid']), col(lm['hor'])
        g = np.where(v < 0.55, zen + (mid - zen) * (v / 0.55), mid + (hor - mid) * ((v - 0.55) / 0.45))
        g = np.repeat(g, SKY_W, 1).astype(F32)
        g *= (0.97 + 0.06 * M.bruit(SKY_W, SKY_H, 5, base=3, octv=3)[..., None])
        et = lm.get('etoiles', 0.0) if etoiles is None else etoiles
        if et > 0:
            n = int(900 * et)
            xs, ys = r.integers(0, SKY_W, n), (r.random(n) ** 1.3 * SKY_H * 0.96).astype(int)
            br = (r.random(n) ** 3 * 200 + 40).astype(F32)
            st = np.zeros((SKY_H, SKY_W), F32); st[ys, xs] = br
            st = st + cv2.GaussianBlur(st, (0, 0), 1.1) * 3.0
            g += st[..., None] * np.array([1.0, 0.94, 0.9], F32)
        s = lm['sol']; sx, sy = s['az'] * SKY_W, SKY_H * (1 - s['el'])
        xx = np.arange(SKY_W, dtype=F32)[None, :]; yy = np.arange(SKY_H, dtype=F32)[:, None]
        dx = np.minimum(np.abs(xx - sx), SKY_W - np.abs(xx - sx)); dd = np.sqrt(dx ** 2 + (yy - sy) ** 2)
        sc = col(s['c'])
        if s.get('halo', 0) > 0:
            g += sc * (np.exp(-dd / (s['r'] * 9.0)) * 0.55 * s['halo'] + np.exp(-dd / (s['r'] * 30.0)) * 0.22 * s['halo'])[..., None]
        disc = np.clip((s['r'] - dd) / 1.5, 0, 1)
        if s.get('lune'):
            cr = M.bruit(SKY_W, SKY_H, 9, base=160, octv=2)
            g = g * (1 - disc[..., None]) + sc * (0.72 + 0.28 * cr[..., None]) * disc[..., None]
        else:
            g = g * (1 - disc[..., None]) + np.minimum(sc * 1.25, 255) * disc[..., None]
        if extra is not None: g = extra(g)
        couches = []
        nu = lm['nu']
        if nu['couvert'] > 0.01 and not sans_nuages:
            for k, (ech, vit, cov, op) in enumerate(((4, 0.10, nu['couvert'], 1.0), (9, 0.22, nu['couvert'] * 0.8, 0.85))):
                tx = M.nuages(SKY_W, SKY_H, 300 + k * 7, couvert=cov, L=(-0.6 if s['az'] < 0.5 else 0.6, -0.5), sombre=nu['sombre'],
                              clair=nu['clair'], bord=nu['bord'], echelle=ech)
                # éclaircissement près du soleil (contre-jour) + fondu vers l'horizon (brume)
                near = np.exp(-dd / (s['r'] * 22.0))[..., None] * 0.6 * min(1.0, s.get('halo', 0.5))
                tx[..., :3] = tx[..., :3] * (1 - near) + sc * tx[..., 3:] * near
                fade = np.clip((SKY_H - yy) / (SKY_H * 0.16), 0, 1)[..., None] ** 0.8
                hz = col(lm['hor'])
                tx[..., :3] = tx[..., :3] * fade + hz * tx[..., 3:] * (1 - fade) * 0.9
                tx *= op
                if dessous: tx *= np.clip((SKY_H - yy) / (SKY_H * 0.12), 0, 1)[..., None]      # pas de coupure nette à l'horizon
                pm = np.clip(tx * np.array([1, 1, 1, 255], F32) + 0.5, 0, 255).astype(np.uint8)
                couches.append((np.concatenate([pm, pm], 1), vit * vitesse))
        g8 = np.clip(g * lm['expo'] + 0.5, 0, 255).astype(np.uint8)
        bas = None
        if dessous == 'miroir': bas = g8[::-1]
        elif dessous:
            w_ = (np.linspace(0, 1, SKY_H // 2, dtype=F32) ** 0.6)[:, None, None]
            bas = np.clip((g[-1:] * (1 - w_) + (mid * 0.70 + hor * 0.22) * w_) * lm['expo'] + 0.5, 0, 255).astype(np.uint8)
        self.ciel_ = dict(grad=np.concatenate([g8, g8], 1), couches=couches, bas=None if bas is None else np.concatenate([bas, bas], 1))

    # -- cartes
    def carte(self, src, x0=None, y0=None, d=0.0, w=None, h=None, brume=True, **attrs):
        """ajoute un plan vertical face caméra. src = Toile (ses dimensions monde sont reprises) ou image RGBA prémultipliée
        float (alors x0, y0 = coin bas-gauche et w = largeur monde). attrs : per (période de répétition), vent (souplesse au
        vent : arbres ~2.5, herbe ~1.4), herbe=True, souple (drapeau), add=True (additif : lumières), puls=(a0, a1, w, ph),
        flick, choc_flick, flotte=(amp, période, phase), mur=True (reçoit les dégâts 'mur'), nom."""
        if isinstance(src, M.Toile):
            im = src.im; x0 = src.x0 if x0 is None else x0; y0 = src.y0 if y0 is None else y0
            w = src.x1 - src.x0; h = src.y1 - src.y0
        else:
            im = src; h = h or w * im.shape[0] / im.shape[1]
        bk = attrs.pop('brume_k', 1.0)
        key = (id(im), round(self.brume_amt(d), 2) if brume else -1, bool(attrs.get('add')), bk)
        tex = self._memo.get(key)                       # même peinture posée plusieurs fois (arbres, bancs…) : une seule texture
        if tex is None:
            src_ = im
            im = np.array(im, F32, copy=True)
            if brume and not attrs.get('add'):
                a = self.brume_amt(d) * bk
                if a > 0.004: im[..., :3] = im[..., :3] * (1 - a) + col(self.lum['brume']) * im[..., 3:] * a
            if attrs.get('add'):
                tex = np.clip(im[..., :3] + 0.5, 0, 255).astype(np.uint8)
            else:
                im[..., :3] *= self.lum['expo']
                tex = np.clip(im * np.array([1, 1, 1, 255], F32) + 0.5, 0, 255).astype(np.uint8)
            self._memo[key] = tex; self._memo[('src', key)] = src_      # (garde la source en vie : id() stable)
        c = dict(tex=tex, x0=float(x0), y0=float(y0), w=float(w), h=float(h), d=float(d)); c.update(attrs)
        self.cartes.append(c)
        return c

    def sol(self, tuile, tk=3.0, trace=None, reflet=0.0, reflet_d=None, horizon=None, plafond=False, a=1.0, h=200.0, mul=None, zones=()):
        """sol en perspective : tuile matière (float BGR), tk texels par unité ; trace = Toile en (x, profondeur) posée
        par-dessus (marquages, autres matières, ombres portées) ; reflet 0..0.6 (sol mouillé / poli)."""
        lm = self.lum
        sm = mrgb(mul or lm['sol_mul'])
        t8 = np.clip(tuile * sm * lm['expo'] + 0.5, 0, 255).astype(np.uint8)
        s = dict(tuile=t8, tk=float(tk), reflet=float(reflet), reflet_d=reflet_d, brume=col(horizon or lm['brume']),
                 brume_k=lm['brume_k'], a=float(a), h=float(h))
        if trace is not None:
            im = trace.im.copy(); im[..., :3] *= sm * lm['expo']
            s['trace'] = np.clip(im * np.array([1, 1, 1, 255], F32) + 0.5, 0, 255).astype(np.uint8)[::-1].copy()   # ligne 0 = profondeur v0
            s['tr'] = (trace.x0, trace.y0, trace.k)
        s['zones'] = [dict(v0=float(v0), v1=float(v1), tk=float(k2), tuile=np.clip(tu * sm * lm['expo'] + 0.5, 0, 255).astype(np.uint8))
                      for (v0, v1, tu, k2) in zones]              # autres matières par bande de profondeur (pelouse, trottoir…)
        if plafond: self.plafond_ = s
        else: self.sol_ = s
        return s

    def lampe(self, x, d, h=150.0, c='#ffd9a0', r=120.0, halo=26.0, mat=True, flick=0.0):
        """lampadaire : mât (carte), halo additif, flaque de lumière au sol (dynamiques : scintillent, clignotent aux chocs)"""
        on = bool(self.lum.get('lampes'))
        if mat:
            T = M.Toile(-7, 7, 0, h + 8, 2.0)
            T.rect(-1.3, 0, 1.3, h, '#3a3f48'); T.rect(-2.4, 0, 2.4, 9, '#2c3038'); T.rect(-0.4, 0, 0.5, h, '#6a7078', 0.6)
            T.poly([(-6, h + 5), (6, h + 5), (4.2, h - 2), (-4.2, h - 2)], '#2c3038')
            T.rect(-3.6, h - 3.2, 3.6, h - 1.2, c if on else '#c8ccd0')
            T.im[..., :3] *= self.mur(0.6)
            self.carte(T, x - 7, 0, d)
        if on:
            n = 96; yy, xx = np.mgrid[0:n, 0:n].astype(F32); dd = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
            g = (np.clip(1 - dd, 0, 1) ** 2.4)[..., None] * col(c) * 0.95 + (np.clip(1 - dd * 3.5, 0, 1) ** 1.5)[..., None] * 200
            self.carte(np.dstack([g, np.ones((n, n, 1), F32)]), x - halo, h - 2 - halo, d - 0.5, w=2 * halo, add=True,
                       puls=(1.0, 0.04, 0.9, x * 0.1), flick=flick, choc_flick=True, brume=False)
            self.flaques.append(dict(x=float(x), d=float(d), r=float(r), c=tuple(float(v) for v in col(c)), g=0.42, flick=flick))
        self.info['reperes'].setdefault('lampes', []).append(float(x))

    def flaque(self, x, d, r, c, g=0.4, puls=None):
        self.flaques.append(dict(x=float(x), d=float(d), r=float(r), c=tuple(float(v) for v in col(c)), g=float(g), puls=puls))

    def particules(self, genre, n=40, x=900.0, y=(0.0, 220.0), d=(-120.0, 500.0), c='#fff2d0', taille=1.0, vit=(0.25, 0.05), a=0.5, suivi=False):
        """genre : poussiere | pollen | lucioles | braises | neige (points doux) ; pixels (carrés) ; feuilles | cendres (pétales) ;
        oiseaux ; volutes (bouffées douces : nuages, brume). x = largeur de la zone (autour de la caméra) ; vit = (vx, vy) par image ;
        suivi=True : la zone suit aussi la caméra en hauteur (ciel, espace : défilement infini)."""
        self.part.append(dict(g=genre, n=int(n), x=float(x), y=tuple(y), d=tuple(d), c=tuple(float(v) for v in col(c)),
                              t=float(taille), v=tuple(vit), a=float(a), seed=len(self.part) * 31 + 5, suivi=bool(suivi)))

    def fumee(self, x, d, y=0.0, h=320.0, r=38.0, c='#2c2a30', a=0.55, n=9, vit=0.006, vent=60.0, feu=None):
        """colonne de fumée animée (bouffées qui montent, grossissent, dérivent et s'effacent) ; feu = couleur d'une lueur à la base"""
        self.fumees.append(dict(x=float(x), d=float(d), y=float(y), h=float(h), r=float(r), c=tuple(float(v) for v in col(c)),
                                a=float(a), n=int(n), v=float(vit), vent=float(vent), feu=(tuple(float(v) for v in col(feu)) if feu else None)))

    def fen(self, wins, d, dx=0.0):
        """déclare des fenêtres [(x0, y0, x1, y1, allumée)] d'un mur à la profondeur d (scintillement, tremblement, bris)"""
        for (a, b, c2, e, on) in wins: self.fenetres.append((a + dx, b, c2 + dx, e, float(d), bool(on)))

    def fini(self):
        self.cartes.sort(key=lambda c: -c['d'])
        look = dict(self.lum['sprite']); look.update(self.look)
        return dict(nom=self.nom, lum=self.lum_nom, etat=self.etat, ciel=self.ciel_, cartes=self.cartes, sol=self.sol_,
                    plafond=self.plafond_, part=self.part, fenetres=self.fenetres, flaques=self.flaques, fumees=self.fumees, info=self.info,
                    look=look, post=self.lum['post'], L=self.lum['L'], glitch=bool(self.lum.get('glitch')),
                    brume=tuple(float(v) for v in col(self.lum['brume'])))


# ------------------------------------------------------------------ cache des scènes
_SC = {}
_ORDRE = []


def parse(variant):
    p = str(variant).split('.')
    dec = p[1] if len(p) > 1 else 'cour'
    lum = p[2] if len(p) > 2 and p[2] else None
    etat = p[3] if len(p) > 3 and p[3] else 'normal'
    return dec, lum, etat


def variante(decor='cour', lumiere=None, etat='normal'):
    from . import decor2_lieux as LX
    if decor not in LX.DECORS: raise ValueError(f"décor inconnu « {decor} » (décors : {', '.join(sorted(LX.DECORS))})")
    lum = lumiere or LX.DECORS[decor]['lum'][0]
    lum = ALIAS_LUM.get(lum, lum)
    if lum not in LUM: raise ValueError(f"lumière inconnue « {lum} » (lumières : {', '.join(sorted(LUM))})")
    return f'r2.{decor}.{lum}.{etat}'


def _mips(tex, n=5):
    out = [tex]
    for _ in range(n - 1):
        t = out[-1]
        if min(t.shape[:2]) < 8: break
        out.append(cv2.resize(t, (max(1, t.shape[1] // 2), max(1, t.shape[0] // 2)), interpolation=cv2.INTER_AREA))
    return out


def scene(variant):
    S = _SC.get(variant)
    if S is not None: return S
    from . import decor2_lieux as LX
    dec, lum, etat = parse(variant)
    lum = lum or LX.DECORS[dec]['lum'][0]
    path = os.path.join(paths.CACHE, f'r2_{dec}_{lum}_{etat}_v{VERSION}_{LX.VERSION}.pkz')
    S = None
    if os.path.exists(path):
        try:
            S = pickle.loads(zlib.decompress(open(path, 'rb').read()))
        except Exception:
            S = None
    if S is None:
        S = LX.DECORS[dec]['fn'](lum, etat)
        os.makedirs(paths.CACHE, exist_ok=True)
        tmp = path + f'.{os.getpid()}.tmp'
        with open(tmp, 'wb') as fh: fh.write(zlib.compress(pickle.dumps(S, protocol=4), 1))
        os.replace(tmp, path)
    mm = {}
    for c in S['cartes']:
        k = id(c['tex'])
        if k not in mm: mm[k] = _mips(c['tex'])
        c['mips'] = mm[k]
    for key in ('sol', 'plafond'):
        s = S.get(key)
        if s:
            s['mips'] = _mips(s['tuile'], 6)
            for zn in s.get('zones', ()): zn['mips'] = _mips(zn['tuile'], 6)
            if 'trace' in s: s['tmips'] = _mips(s['trace'], 4)
    for g in S.get('part', ()):
        r = rng(g['seed']); g['r'] = r.random((g['n'], 6)).astype(F32)
    if len(_ORDRE) >= 3:
        _SC.pop(_ORDRE.pop(0), None)
    _SC[variant] = S; _ORDRE.append(variant)
    return S


# ------------------------------------------------------------------ projection
class Proj:
    """caméra à axe horizontal : point (x, y, d) -> tampon plein écran (px)"""

    def __init__(self, cam, Wb, Hb, ox=0.0, oy=0.0):
        z = cam['z']
        self.z = z; self.cx = cam['cx']; self.cy = cam['cy']; self.hc = max(0.5, cam['hc'])
        self.xc = Wb / 2 + ox; self.yh = Hb / 2 + oy + (cam['cy'] - self.hc) * z
        self.F = z * DCAM; self.Wb, self.Hb = Wb, Hb

    def s(self, d):
        return self.F / max(1e-3, DCAM + d)

    def pt(self, x, y, d):
        s = self.s(d)
        return self.xc + (x - self.cx) * s, self.yh + (self.hc - y) * s


class Ctx:
    """état dynamique d'une image : temps, évènements, dégâts, persos"""

    def __init__(self, S, P, t, bg, dl, z, dof):
        self.S, self.P, self.t, self.z = S, P, t, z
        self.df = float(bg.get('focus', 0.0) or 0.0)             # profondeur de la mise au point (0 = le plan des persos)
        zf = z * DCAM / (DCAM + self.df)
        self.base = (0.65 * zf + 2.0) if dof is None else float(dof)
        ev = bg.get('r2ev', ())
        self.chocs = [e for e in ev if e[0] in ('choc', 'souffle') and 0 <= t - e[1] < 170]
        self.lums = [e for e in ev if e[0] == 'lum' and 0 <= t - e[1] < e[7] + 1]
        self.pas = [e for e in ev if e[0] in ('pas', 'pose') and 0 <= t - e[1] < 46]
        self.dg = list(bg.get('r2dg', ()))
        for k in bg.get('decals', ()) or ():          # marques du moteur (D.decal) -> dégâts au sol
            ty = {'crater': 'cratere', 'scorch': 'brulure', 'crack': 'fissure', 'dirt': 'brulure'}.get(k[0])
            if ty: self.dg.append((ty, k[1], 0.0, k[3] * 2.0, k[4], -1e9, k[2]))
        self.acts = [(a['x'], a['y'], a.get('d', 0.0)) for a in (dl.get('actors', ()) if dl else ())]

    def sig(self, d):
        return min(22.0, self.base * abs(d - self.df) / max(1.0, DCAM + d))


def _hash(i):
    x = math.sin(i * 12.9898 + 78.233) * 43758.5453
    return x - math.floor(x)


# ------------------------------------------------------------------ ciel
def _ciel(S, P, Q, Wa, Ha, t):
    ci = S['ciel']
    if ci is None:
        return np.zeros((Ha, Wa, 3), np.uint8)
    ks = 1.9 * (P.z / 4.0) ** 0.45 * Q                     # px du tampon par texel de ciel
    yh = P.yh * Q; xc = P.xc * Q
    win = Wa / ks
    u0 = (SKY_W * 0.5 + P.cx * 0.045) % SKY_W
    if u0 - win / 2 < 0: u0 += SKY_W
    Mx = np.array([[ks, 0, xc - u0 * ks], [0, ks, yh - SKY_H * ks]], np.float64)
    buf = cv2.warpAffine(ci['grad'], Mx, (Wa, Ha), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    bas = ci.get('bas')
    if bas is not None and yh < Ha:                        # pas de sol : le ciel continue sous l'horizon
        y0 = max(0, int(yh))
        buf[y0:] = cv2.warpAffine(bas, np.array([[ks, 0, xc - u0 * ks], [0, ks, yh - y0]], np.float64), (Wa, Ha - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for pm, vit in ci['couches']:
        u1 = (SKY_W * 0.5 + P.cx * 0.045 + vit * t) % SKY_W
        if u1 - win / 2 < 0: u1 += SKY_W
        Mc = np.array([[ks, 0, xc - u1 * ks], [0, ks, yh - SKY_H * ks]], np.float64)
        lay = cv2.warpAffine(pm, Mc, (Wa, Ha), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        over_pm(buf, lay, 0, 0)
    if S.get('glitch'):                                    # ciel strié d'erreurs : barres rouges qui sautent
        k = int(t // 3)
        for i in range(7):
            h1 = _hash(k * 7 + i); h2 = _hash(k * 13 + i * 3 + 1); h3 = _hash(k * 5 + i * 11 + 2)
            if h3 < 0.45: continue
            y = int(h1 * max(1, Ha if bas is not None else min(Ha, yh))); hh = max(1, int((1 + h2 * 5) * Q * 2)); x = int(h2 * Wa); ww = int((0.08 + 0.5 * h3) * Wa)
            roi = buf[y:y + hh, x:x + ww]
            if roi.size: roi[:] = cv2.add(roi, np.full_like(roi, (30, 20, int(120 + 100 * h1))))
    return buf


# ------------------------------------------------------------------ déplacements (vent, chocs, persos)
def _vent(xw, t, amp):
    return amp * (0.55 * np.sin(0.017 * xw + 0.052 * t) + 0.30 * np.sin(0.041 * xw - 0.083 * t + 1.3) + 0.15 * np.sin(0.11 * xw + 0.19 * t))


def _depl(xw, yw, c, ctx):
    """déplacement horizontal (unités monde) des points (xw, yw) d'une carte souple : vent + chocs + persos"""
    amp = c.get('vent', 0.0)
    if c.get('inv'): hf = np.clip((c['y0'] + c['h'] - yw) / max(1e-3, c['h']), 0, 1) ** 1.5      # suspendu : c'est le bas qui bouge
    else: hf = np.clip((yw - c['y0'] - c.get('pied', 0.0) * c['h']) / max(1e-3, c['h'] * (1 - c.get('pied', 0.0))), 0, 1) ** 1.5
    t = ctx.t
    dx = _vent(xw, t, amp) + amp * 0.22 * np.sin(0.31 * yw + 0.27 * t + 0.05 * xw)
    k = 4.5 if c.get('herbe') else 2.4
    for e in ctx.chocs:
        age = t - e[1]; xe, ye, force, R = e[2], e[3], e[4], e[5]
        dist = np.sqrt((xw - xe) ** 2 + (c['d'] * 0.5) ** 2)
        tau = age - dist / 9.0
        env = np.where(tau > 0, np.exp(-np.maximum(tau, 0) / 30.0) * np.cos(np.maximum(tau, 0) * 0.21) * (1 - np.exp(-np.maximum(tau, 0) / 1.5)), 0.0)
        fall = np.clip(1 - dist / max(1.0, R), 0, 1) ** 1.2
        sgn = np.sign(xw - xe) if e[0] == 'choc' else (e[6] if len(e) > 6 else 1.0)
        dx = dx + sgn * env * fall * force * k * amp * 3.2
    if c.get('herbe') and abs(c['d']) < 80:
        for (ax, ay, ad) in ctx.acts:
            if ay > 8 or abs(ad - c['d']) > 70: continue
            near = np.clip(1 - np.abs(xw - ax) / 13.0, 0, 1)
            dx = dx + np.sign(xw - ax) * near * 4.5
    return (dx * hf).astype(F32)


# ------------------------------------------------------------------ cartes
def _carte(buf, Q, c, ctx):
    P = ctx.P; t = ctx.t
    y0c = c['y0']
    fl = c.get('flotte')
    if fl: y0c = y0c + fl[0] * math.sin(6.2832 * t / fl[1] + fl[2])
    s = P.s(c['d']); sq = s * Q
    dv = c.get('derive')                                      # dérive lente (nuages, débris) : unités monde par image
    X0 = (P.xc + (c['x0'] + (dv[0] * t if dv else 0.0) - P.cx) * s) * Q
    if dv: y0c = y0c + dv[1] * t
    Yb = (P.yh + (P.hc - y0c) * s) * Q
    wp, hp = c['w'] * sq, c['h'] * sq
    Hb_, Wb_ = buf.shape[:2]
    pery = c.get('pery')
    if pery:                                                  # répétition verticale (ciel : défilement infini en hauteur)
        ppy = pery * sq
        c.setdefault('_mw', {})
        for k in range(int(math.floor((Yb - hp - Hb_) / ppy)) + 1, int(math.floor(Yb / ppy)) + 1):
            c2 = dict(c); c2['pery'] = None; c2['flotte'] = None; c2['y0'] = y0c + k * pery
            _carte(buf, Q, c2, ctx)
        return
    if Yb - hp >= Hb_ or Yb <= 0 or wp < 0.6 or hp < 0.6: return
    gain = 1.0
    if c.get('add'):
        pu = c.get('puls')
        if pu: gain = pu[0] + pu[1] * math.sin(pu[2] * t + pu[3])
        fk = c.get('flick', 0.0)
        if fk: gain *= 1 - fk * (0.5 + 0.5 * math.sin(t * 1.7 + c['x0'])) * (1.0 if _hash(int(t // 2) + int(c['x0'])) > 0.35 else 0.35)
        if c.get('choc_flick'):
            for e in ctx.chocs:
                if e[0] == 'choc' and t - e[1] < 34 * max(0.4, e[4]) and abs(e[2] - c['x0']) < e[5] * 2.2:
                    gain *= 0.15 + 0.85 * (1.0 if _hash(int(t) * 3 + int(c['x0'])) > 0.5 else 0.0)
        if gain <= 0.01: return
    sig = 0.0 if c.get('net') else ctx.sig(c['d']) * Q * c.get('flou', 1.0)
    per = c.get('per')
    mips = c['mips']; tk = mips[0].shape[1] / c['w']
    if per and abs(per - c['w']) < 0.5 and not (c.get('vent', 0.0) > 0 or c.get('souple')):   # carte périodique jointive rigide : UNE passe, texture répétée (aucune couture)
        ya, yb = max(0, int(math.ceil(Yb - hp))), min(Hb_, int(math.floor(Yb)))
        if yb <= ya: return
        qi = 1.0 if sig < 1.1 else (0.5 if sig < 3.2 else 0.25)
        L = int(min(len(mips) - 1, max(0, math.floor(math.log2(max(1.0, tk / max(1e-6, sq * qi)))))))
        mw = c.setdefault('_mw', {}).get(L)
        if mw is None: mw = c['_mw'][L] = cv2.copyMakeBorder(mips[L], 1, 1, 0, 0, cv2.BORDER_REPLICATE)     # (pas de repli vertical)
        sc = sq * qi / (tk / (2 ** L))
        rw, rh = max(1, int(math.ceil(Wb_ * qi))), max(1, int(math.ceil((yb - ya) * qi)))
        Mx = np.array([[sc, 0, (X0 % (per * sq)) * qi], [0, sc, (Yb - hp - ya) * qi - sc]], np.float64)
        img = cv2.warpAffine(mw, Mx, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        pt = pb = 0
        if sig * qi > 0.45:
            pq = int(sig * qi * 3) + 1
            pt = min(pq, int(ya * qi)); pb = min(pq if c.get('add') else 1, int((Hb_ - yb) * qi))
            if pt or pb: img = cv2.copyMakeBorder(img, pt, pb, 0, 0, cv2.BORDER_CONSTANT, value=0)
            img = cv2.GaussianBlur(img, (0, 0), sig * qi)
        ya -= int(pt / qi); yb += int(pb / qi)
        if qi < 1.0: img = cv2.resize(img, (Wb_, yb - ya), interpolation=cv2.INTER_LINEAR)
        if c.get('add'): gfx.add_bgr(buf, img[:yb - ya, :Wb_], 0, ya, gain)
        else: over_pm(buf, img[:yb - ya, :Wb_], 0, ya, c.get('a', 1.0))
        return
    if per:
        pp = per * sq
        k0 = int(math.floor((-X0 - wp) / pp)) + 1; k1 = int(math.floor((Wb_ - X0) / pp))
        offs = [X0 + k * pp for k in range(k0, k1 + 1)]
    else:
        offs = [X0]
    souple = (c.get('vent', 0.0) > 0) or c.get('souple')
    for xo in offs:
        pad = int(sig * 3) + 2 + (int(6 * sq) if souple else 0)
        xa, xb = max(0, int(math.floor(xo)) - pad), min(Wb_, int(math.ceil(xo + wp)) + pad)
        ya, yb = max(0, int(math.floor(Yb - hp)) - pad), min(Hb_, int(math.ceil(Yb)) + (pad if c.get('add') else min(pad, 2)))
        if xb <= xa or yb <= ya: continue
        qi = 1.0 if sig < 1.1 else (0.5 if sig < 3.2 else 0.25)
        rw, rh = max(1, int(math.ceil((xb - xa) * qi))), max(1, int(math.ceil((yb - ya) * qi)))
        L = int(min(len(mips) - 1, max(0, math.floor(math.log2(max(1.0, tk / max(1e-6, sq * qi)))))))
        mp = mips[L]; sc = sq * qi / (tk / (2 ** L))            # px du ROI par texel du mip
        ox, oy = (xo - xa) * qi, (Yb - hp - ya) * qi
        if souple:
            jx = (np.arange(rw, dtype=F32) + 0.5); jy = (np.arange(rh, dtype=F32) + 0.5)
            xw = c['x0'] + (jx - ox) / (sq * qi) + (xo - X0) / sq       # x monde (avec la répétition)
            yw = y0c + c['h'] - (jy - oy) / (sq * qi)
            XW, YW = np.meshgrid(xw, yw)
            if c.get('souple'):                                           # drapeau : onde qui court depuis le mât
                u = np.clip((XW - c['x0'] - (xo - X0) / sq) / c['w'], 0, 1)
                ph = 7.5 * u - 0.36 * t
                dxw = c['souple'] * u * 0.5 * np.sin(ph * 0.7 + 1.0)
                dyw = c['souple'] * u * (np.sin(ph) + 0.30 * np.sin(ph * 2.1 + t * 0.2))
                for e in ctx.chocs:
                    if t - e[1] < 60: dyw = dyw + u * e[4] * 5.0 * math.exp(-(t - e[1]) / 18.0) * np.sin(ph * 1.7)
                mapx = ((XW - (xo - X0) / sq - c['x0'] - dxw) * (tk / 2 ** L)).astype(F32)
                mapy = ((y0c + c['h'] - (YW - dyw)) * (tk / 2 ** L)).astype(F32)
            else:
                dxw = _depl(XW, YW, c, ctx)
                mapx = ((XW - (xo - X0) / sq - c['x0'] - dxw) * (tk / 2 ** L)).astype(F32)
                mapy = np.broadcast_to(((y0c + c['h'] - yw) * (tk / 2 ** L)).astype(F32)[:, None], mapx.shape).copy()
            img = cv2.remap(mp, mapx - 0.5, mapy - 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        else:
            Mx = np.array([[sc, 0, ox], [0, sc, oy]], np.float64)
            img = cv2.warpAffine(mp, Mx, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        if sig * qi > 0.45: img = cv2.GaussianBlur(img, (0, 0), sig * qi)
        if qi < 1.0: img = cv2.resize(img, (xb - xa, yb - ya), interpolation=cv2.INTER_LINEAR)
        if c.get('add'): gfx.add_bgr(buf, img, xa, ya, gain)
        else: over_pm(buf, img, xa, ya, c.get('a', 1.0))


# ------------------------------------------------------------------ sol (et plafond)
def _plan(s, P, Wb_, Hb_, ctx, plafond=False, hp=0.0):
    """sol en perspective -> (image des lignes y0.., y0, profondeur de chaque ligne). plafond : plan horizontal à la hauteur hp.
    Le plan est une homographie de l'écran : cv2.warpPerspective par bande de niveau de détail (mip), tuile périodique."""
    if plafond:
        hc = hp - P.hc; sgn = -1.0
        if hc <= 1: return None
        y1 = min(Hb_, int(math.ceil(P.yh)) - 1)
        if y1 <= 0: return None
        y0 = 0; rows = np.maximum(P.yh - (np.arange(0, y1, dtype=F32) + 0.5), 0.5)
    else:
        hc = P.hc; sgn = 1.0
        y0 = max(0, int(math.floor(P.yh)) + 1)
        if y0 >= Hb_: return None
        rows = np.maximum(np.arange(y0, Hb_, dtype=F32) + 0.5 - P.yh, 0.5)
    sr = rows / hc                                           # px par unité monde sur cette ligne
    d = P.F / sr - DCAM
    sg = np.minimum(22.0, ctx.base * np.abs(d - ctx.df) / np.maximum(1.0, DCAM + d))      # flou de profondeur (px) de chaque ligne
    foot1 = np.maximum(np.maximum(1.0 / sr, P.F * hc / (rows * rows)) * 0.55, sg * 1.3 / sr)      # unités monde couvertes par un px
    out = np.empty((len(rows), Wb_, 3), np.uint8)
    FL = cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP

    def Hm(k, dx, v0, ya):                                   # px (x, j) de la bande -> texel (u - x0, v - v0)·k, avec dx = cx - x0
        A = np.array([[k * hc, sgn * k * dx, 0.0], [0.0, -sgn * k * (DCAM + v0), k * P.F * hc], [0.0, sgn, 0.0]])
        return A @ np.array([[1, 0, 0.5 - P.xc], [0, 1, y0 + ya + 0.5 - P.yh], [0, 0, 1.0]])

    def bandes(lod):                                         # plages CONTIGUËS de même niveau (le niveau n'est pas monotone : le flou
        if len(lod) == 0: return                             # de profondeur le remonte près de la caméra ; une plage par niveau
        cut = np.flatnonzero(np.diff(lod)) + 1               # recouvrait le milieu -> trace du sol composée 2 fois, couture au sol)
        for a, b in zip(np.concatenate([[0], cut]), np.concatenate([cut, [len(lod)]])):
            yield int(lod[a]), int(a), int(b)

    def remplir(a0, b0, mips, tk_):
        lod = np.clip(np.floor(np.log2(np.maximum(foot1[a0:b0] * tk_, 1.0))), 0, len(mips) - 1).astype(np.int32)
        per = mips[0].shape[1] / tk_                         # période de la tuile (unités monde)
        for L, a, b in bandes(lod):
            out[a0 + a:a0 + b] = cv2.warpPerspective(mips[L], Hm(tk_ / 2 ** L, P.cx % per, 0.0, a0 + a), (Wb_, b - a), flags=FL, borderMode=cv2.BORDER_WRAP)
    remplir(0, len(rows), s['mips'], s['tk'])
    for zn in s.get('zones', ()):
        idx = np.where((d >= zn['v0']) & (d < zn['v1']))[0]
        if len(idx): remplir(int(idx[0]), int(idx[-1]) + 1, zn['mips'], zn['tk'])
    if 'trace' in s:
        x0, v0, kt = s['tr']; tm = s['tmips']
        idx = np.where((d >= v0) & (d <= v0 + tm[0].shape[0] / kt))[0]
        if len(idx):
            a0, b0 = int(idx[0]), int(idx[-1]) + 1
            lt = np.clip(np.floor(np.log2(np.maximum(foot1[a0:b0] * kt, 1.0))), 0, len(tm) - 1).astype(np.int32)
            for L, a, b in bandes(lt):
                tr = cv2.warpPerspective(tm[L], Hm(kt / 2 ** L, P.cx - x0, v0, a0 + a), (Wb_, b - a), flags=FL, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
                over_pm(out[a0 + a:a0 + b], tr, 0, 0)
    # brume vers l'horizon + reflet rasant du ciel
    hz = (1 - np.exp(-np.maximum(d, 0) * s['brume_k'] / 1000.0 * 1.6)) * 0.92 + np.clip(0.18 - sr / (P.z + 1e-6) * 0.6, 0, 0.18)
    hz = np.clip(hz, 0, 1).astype(F32)
    hz8 = (hz * 255).astype(np.uint8)[:, None]
    hzm = np.repeat(hz8, Wb_, 1)
    inv = cv2.bitwise_not(hzm)
    o = cv2.multiply(out, cv2.merge([inv, inv, inv]), scale=1 / 255.0)
    bc = s['brume']
    out = cv2.add(o, cv2.merge([cv2.convertScaleAbs(hzm, alpha=float(bc[0]) / 255.0), cv2.convertScaleAbs(hzm, alpha=float(bc[1]) / 255.0),
                                cv2.convertScaleAbs(hzm, alpha=float(bc[2]) / 255.0)]))
    return out, y0, d


def _quad_sol(buf, tex, P, x, d, rx, rd, y0buf=0, a=1.0):
    """pose une texture RGBA prémultipliée sur le sol : centre (x, d), demi-largeur rx, demi-profondeur rd"""
    d0, d1 = max(-DCAM * 0.8, d - rd), d + rd
    pts = [P.pt(x - rx, 0, d1), P.pt(x + rx, 0, d1), P.pt(x + rx, 0, d0), P.pt(x - rx, 0, d0)]
    xs = [p[0] for p in pts]; ys = [p[1] - y0buf for p in pts]
    xa, xb = max(0, int(min(xs))), min(buf.shape[1], int(max(xs)) + 2)
    ya, yb = max(0, int(min(ys))), min(buf.shape[0], int(max(ys)) + 2)
    if xb - xa < 2 or yb - ya < 2: return
    h, w = tex.shape[:2]
    src = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32)
    dst = np.array([[px - xa, py - ya] for px, py in zip(xs, ys)], np.float32)
    Mx = cv2.getPerspectiveTransform(src, dst)
    img = cv2.warpPerspective(tex, Mx, (xb - xa, yb - ya), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    over_pm(buf, img, xa, ya, a)


# ------------------------------------------------------------------ dégâts (textures mises en cache)
_DG = {}


def _tex_degat(typ, seed):
    key = (typ, int(seed) % 6)
    t = _DG.get(key)
    if t is not None: return t
    n = 256; r = rng(1000 + key[1] * 17 + sum(map(ord, typ)))
    a = np.zeros((n, n), F32); c = np.zeros((n, n, 3), F32)
    yy, xx = np.mgrid[0:n, 0:n].astype(F32); dd = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
    nz = M.bruit(n, n, 40 + key[1], base=6, octv=4, tile=False)

    def fissures(nb, lon, wd=2, depuis=0.0):
        m = np.zeros((n, n), np.uint8)
        for i in range(nb):
            ang = r.random() * 6.283; x, y = n / 2 + math.cos(ang) * depuis * n / 2, n / 2 + math.sin(ang) * depuis * n / 2
            for sgm in range(int(lon * n / 2 / 7)):
                ang += (r.random() - 0.5) * 0.8
                x2, y2 = x + math.cos(ang) * 7, y + math.sin(ang) * 7
                cv2.line(m, (int(x), int(y)), (int(x2), int(y2)), 255, max(1, int(wd * (1 - sgm / (lon * n / 14 + 1)) + 0.5)), cv2.LINE_AA)
                if r.random() < 0.18:
                    b = ang + (1 if r.random() < 0.5 else -1) * 0.9
                    cv2.line(m, (int(x2), int(y2)), (int(x2 + math.cos(b) * 20), int(y2 + math.sin(b) * 20)), 255, 1, cv2.LINE_AA)
                x, y = x2, y2
        return m.astype(F32) / 255.0
    if typ == 'fissure':
        m = fissures(5, 0.9, 3)
        a = m * 0.9; c[:] = (14, 12, 12)
        hi = np.roll(m, 2, 0) * (1 - m) * 0.35
        c = c * a[..., None] + np.array([200, 200, 205], F32) * hi[..., None]; a = np.clip(a + hi, 0, 1)
        out = np.dstack([c, a * 255])
    elif typ == 'brulure':
        a = np.clip(1 - dd * 1.05, 0, 1) ** 1.3 * (0.55 + 0.6 * nz) * 0.9
        out = np.dstack([np.full((n, n, 3), (10, 10, 12), F32) * a[..., None], np.clip(a, 0, 1) * 255])
    elif typ == 'cratere':
        bowl = np.clip(1 - dd / 0.55, 0, 1) ** 0.8
        rim = np.exp(-((dd - 0.62) / 0.10) ** 2) * (0.6 + 0.6 * nz)
        ej = np.clip(1 - dd, 0, 1) * (nz > 0.62) * 0.5
        m = fissures(7, 0.95, 2, depuis=0.5)
        a = np.clip(bowl * 0.82 + rim * 0.55 + ej + m * 0.8, 0, 1)
        c = (np.array([20, 20, 24], F32) * (bowl * 0.82)[..., None] + np.array([168, 172, 178], F32) * (rim * 0.55)[..., None]
             + np.array([120, 124, 130], F32) * ej[..., None] + np.array([12, 10, 10], F32) * (m * 0.8)[..., None])
        # ombre intérieure côté lumière, éclat du bord opposé
        c *= (1 + 0.5 * np.clip((yy - n / 2) / (n / 2), -1, 1) * bowl)[..., None]
        out = np.dstack([np.clip(c, 0, 255), a * 255])
    elif typ == 'mur':                                       # trou anguleux, briques apparentes autour, fissures
        def poly(r0, r1, nb):
            pts = [(n / 2 + math.cos(k / nb * 6.283) * n * (r0 + (r1 - r0) * r.random()), n / 2 + math.sin(k / nb * 6.283) * n * (r0 + (r1 - r0) * r.random())) for k in range(nb)]
            m = np.zeros((n, n), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA)
            return m.astype(F32) / 255.0
        hole = poly(0.17, 0.30, 13); ring = np.clip(poly(0.30, 0.43, 17) - hole, 0, 1)
        m = fissures(7, 0.95, 2, depuis=0.62) * (1 - hole) * (1 - ring)
        br = M.matiere('brique', 256, teinte='#a8604a', rangs=11, par_rang=4)
        inner = np.array([14, 11, 13], F32) + np.array([46, 40, 40], F32) * np.clip((yy - n * 0.55) / (n * 0.2), 0, 1)[..., None] * (nz[..., None] > 0.45)
        c = inner * hole[..., None] + br * (0.72 + 0.4 * nz[..., None]) * ring[..., None] + np.array([16, 13, 14], F32) * (m * 0.85)[..., None]
        c *= (1 - 0.45 * cv2.GaussianBlur(hole, (0, 0), 5.0) * (1 - hole))[..., None]          # ombre du bord du trou sur les briques
        out = np.dstack([np.clip(c, 0, 255), np.clip(hole * 0.97 + ring * 0.96 + m * 0.85, 0, 1) * 255])
    else:                                                    # vitre brisée : le cadre entier devient sombre, des éclats restent le long du cadre
        sh = np.zeros((n, n), np.uint8); ed = np.zeros((n, n), np.uint8)
        for side in range(4):
            for k in range(4):
                u0 = (k + 0.15 * r.random()) * n / 4; u1 = u0 + n * (0.14 + 0.16 * r.random()); tip = n * (0.10 + 0.26 * r.random()); um = (u0 + u1) / 2 + (r.random() - 0.5) * 30
                tri = [(u0, 0), (u1, 0), (um, tip)]
                if side == 1: tri = [(u, n - v) for u, v in tri]
                elif side == 2: tri = [(v, u) for u, v in tri]
                elif side == 3: tri = [(n - v, u) for u, v in tri]
                pa = np.array(tri, np.int32); cv2.fillPoly(sh, [pa], 255, cv2.LINE_AA); cv2.polylines(ed, [pa], True, 255, 2, cv2.LINE_AA)
        shf, edf = sh.astype(F32) / 255.0, ed.astype(F32) / 255.0
        cr = fissures(6, 0.5, 1, depuis=0.75) * shf
        c = (np.array([18, 13, 11], F32) * (1 - shf)[..., None] + np.array([214, 196, 170], F32) * (shf * (0.75 + 0.3 * nz))[..., None])
        c = c * (1 - edf * 0.8)[..., None] + np.array([255, 250, 240], F32) * (edf * 0.8)[..., None]
        c = c * (1 - cr * 0.7)[..., None]
        out = np.dstack([np.clip(c, 0, 255), np.clip(0.94 * (1 - shf) + shf * 0.8 + edf, 0, 1) * 255])
    t = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    _DG[key] = t
    return t


_PUFF = {}


def _puff(i):
    p = _PUFF.get(i)
    if p is None:
        n = 96; yy, xx = np.mgrid[0:n, 0:n].astype(F32); dd = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
        nz = M.bruit(n, n, 600 + i, base=4, octv=4, tile=False)
        p = np.clip(1.15 - dd - 0.55 * (1 - nz), 0, 1) ** 1.2 * np.clip((1 - dd) / 0.3, 0, 1)      # (s'annule au bord du carré)
        p = _PUFF[i] = (p / max(1e-6, float(p.max()))).astype(F32)
    return p


def _bouffee(buf, Q, X, Y, r, c, a, i=0):
    """volute de poussière douce (centre écran X, Y ; rayon r px du tampon)"""
    r = max(2.0, r * Q); X, Y = X * Q, Y * Q
    n = int(2 * r)
    if n < 3 or a <= 0.01: return
    x0, y0 = int(X - r), int(Y - r)
    if gfx.clip_roi(x0, y0, n, n, buf.shape[1], buf.shape[0]) is None: return
    m = cv2.resize(_puff(i % 4), (n, n), interpolation=cv2.INTER_LINEAR)
    gfx.blend_mask(buf, (m * 255).astype(np.uint8), c, x0, y0, min(1.0, a))


def _lueur(buf, Q, X, Y, rx, ry, c, g):
    rx, ry = max(1.5, rx * Q), max(1.0, ry * Q)
    if g <= 0.004: return
    gfx.glow(buf, X * Q, Y * Q, rx, ry, color=c, gain=float(g))


# ------------------------------------------------------------------ rendu du fond
def render(cam, bg, f, dl=None):
    """cam : dict de la caméra du moteur ; bg : dl['bg'] ; f : numéro d'image ; dl : liste d'affichage (persos). -> BGR (H, W, 3)"""
    S = scene(bg['variant'])
    t = float(bg.get('r2t', f))
    z = cam['z']; roll = cam.get('roll', 0.0); shx, shy = cam.get('shx', 0.0), cam.get('shy', 0.0)
    if abs(roll) > 0.01:
        c_, s_ = abs(math.cos(math.radians(roll))), abs(math.sin(math.radians(roll)))
        Wf, Hf = int(W * c_ + H * s_) + 8, int(W * s_ + H * c_) + 8; ox = oy = 0.0
    else:
        Wf, Hf = W, H; ox, oy = shx, shy
    Wf += Wf % 2; Hf += Hf % 2
    P = Proj(cam, Wf, Hf, ox, oy)
    ctx = Ctx(S, P, t, bg, dl, z, bg.get('dof'))
    # ---- éléments ordonnés du plus loin au plus près
    items = [(c['d'], 0, c) for c in S['cartes'] if c['d'] >= 0]
    for fq in S['flaques']: items.append((fq['d'] + 1.0, 1, fq))
    for fu in S.get('fumees', ()): items.append((fu['d'], 3, fu))
    for e in ctx.chocs:                                          # vitres proches d'un choc : leur reflet tremble (à LEUR profondeur)
        age = t - e[1]
        if e[0] != 'choc' or age >= 22: continue
        for w in S['fenetres']:
            if abs((w[0] + w[2]) / 2 - e[2]) < e[5] * 0.8 and abs(w[4]) < 420:
                g = int(34 * e[4] * (1 - age / 22) * (0.5 + 0.5 * math.sin(age * 2.4 + w[0])))
                if g > 3: items.append((w[4] - 0.4, 4, (w, g)))
    for g in ctx.dg:
        if g[0] in ('mur', 'vitre'): items.append((_dg_prof(S, g) - 0.6, 2, g))
    items.sort(key=lambda it: -it[0])
    Q = 0.5; Wa, Ha = Wf // 2, Hf // 2
    A = _ciel(S, P, Q, Wa, Ha, t)
    sol = _plan(S['sol'], P, Wf, Hf, ctx) if S['sol'] else None
    Ys = P.yh + P.hc * P.s(DSPLIT)
    sa = S['sol'].get('a', 1.0) if S['sol'] else 1.0
    if sol is not None:
        img, y0, dep = sol
        _sol_dyn(img, y0, S, P, ctx)
        n_far = int(min(len(img), max(0, math.ceil(Ys) - y0 + 2)))
        if n_far > 0:
            ya = y0 // 2; hh = (y0 + n_far + 1) // 2 - ya
            hh = min(hh, Ha - ya)
            if hh > 0:
                part = cv2.resize(img[:n_far], (Wa, (y0 + n_far + 1) // 2 - ya), interpolation=cv2.INTER_AREA)[:hh]
                if sa < 0.995: cv2.addWeighted(A[ya:ya + hh], 1 - sa, part, sa, 0, dst=A[ya:ya + hh])
                else: A[ya:ya + hh] = part
    pl = S.get('plafond'); plaf = None
    if pl:
        r = _plan(pl, P, Wf, Hf, ctx, plafond=True, hp=pl.get('h', 200.0))
        if r is not None:
            pimg = cv2.resize(r[0], (Wa, max(1, len(r[0]) // 2)), interpolation=cv2.INTER_AREA)
            A[:min(Ha, pimg.shape[0])] = pimg[:min(Ha, pimg.shape[0])]
            plaf = r[0]
    i = 0
    while i < len(items) and items[i][0] >= DSPLIT:
        _item(A, Q, items[i], S, ctx); i += 1
    buf = cv2.resize(A, (Wf, Hf), interpolation=cv2.INTER_LINEAR)
    if sol is not None:
        ys = int(max(y0, min(Hf, math.floor(Ys))))
        if ys < Hf:
            if sa < 0.995: cv2.addWeighted(buf[ys:], 1 - sa, img[ys - y0:], sa, 0, dst=buf[ys:])
            else: buf[ys:] = img[ys - y0:]
    if plaf is not None:                                       # plafond proche : pleine résolution
        yp = int(min(len(plaf), max(0, math.ceil(P.yh - (pl.get('h', 200.0) - P.hc) * P.s(DSPLIT)))))
        if yp > 0: buf[:yp] = plaf[:yp]
    refl = S['sol'].get('reflet', 0.0) if S['sol'] else 0.0
    rd = (S['sol'].get('reflet_d') if S['sol'] else None)
    done = refl <= 0.01
    while i < len(items):
        if not done and rd is not None and items[i][0] < rd:
            _reflet(buf, P, rd, refl); done = True
        _item(buf, 1.0, items[i], S, ctx); i += 1
    if not done: _reflet(buf, P, rd if rd is not None else 400.0, refl)
    _evenements(buf, S, ctx, devant=False)
    _particules(buf, S, ctx, devant=False)
    if abs(roll) > 0.01:
        c_, s_ = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        R = np.array([[c_, s_, 0], [-s_, c_, 0], [0, 0, 1.0]])
        Mx = np.array([[1, 0, W / 2 + shx], [0, 1, H / 2 + shy], [0, 0, 1.0]]) @ R @ np.array([[1, 0, -Wf / 2], [0, 1, -Hf / 2], [0, 0, 1.0]])
        buf = cv2.warpAffine(buf, Mx[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    bx = bg.get('blur_x', 0.0)
    if bx * 0.3 > 3: buf = cv2.blur(buf, (int(bx * 0.3) | 1, 1))
    return buf


def _dg_prof(S, g):
    """profondeur du mur (ou de la fenêtre) le plus proche de x pour un dégât 'mur' / 'vitre'"""
    x = g[1]
    if g[0] == 'vitre' and S['fenetres']:
        w = min(S['fenetres'], key=lambda w: abs((w[0] + w[2]) / 2 - x) + abs((w[1] + w[3]) / 2 - g[2]) * 0.5)
        return w[4]
    murs = S['info'].get('murs') or []
    best = None
    for (x0, x1, d, h) in murs:
        if x0 <= x <= x1 and (best is None or d < best): best = d
    return best if best is not None else (min((m[2] for m in murs), default=400.0))


def _item(buf, Q, it, S, ctx):
    d, kind, o = it
    P = ctx.P
    if kind == 0:
        _carte(buf, Q, o, ctx)
    elif kind == 3:                                              # colonne de fumée : bouffées qui montent et dérivent
        s = P.s(o['d']); t = ctx.t
        if o['feu']:
            X, Y = P.pt(o['x'], o['y'], o['d'])
            _lueur(buf, Q, X, Y - o['r'] * 0.4 * s, o['r'] * 2.4 * s, o['r'] * 1.6 * s, o['feu'], 0.5 + 0.12 * math.sin(t * 0.9 + o['x']) + 0.08 * math.sin(t * 2.3))
        sg = ctx.sig(o['d'])
        for i in range(o['n']):
            ph = (t * o['v'] + i / o['n'] + _hash(i + o['x']) * 0.07) % 1.0
            x = o['x'] + o['vent'] * ph * ph + 9 * math.sin(ph * 7 + i * 2.1) * (0.3 + ph)
            for e in ctx.chocs:
                if e[0] == 'choc' and t - e[1] < 60: x += (1 if o['x'] > e[2] else -1) * e[4] * 30 * ph * math.exp(-(t - e[1]) / 25.0)
            X, Y = P.pt(x, o['y'] + ph * o['h'], o['d'])
            a = o['a'] * min(1.0, ph * 6) * (1 - ph) ** 1.3
            _bouffee(buf, Q, X, Y, (o['r'] * (0.45 + 1.5 * ph)) * s + sg, o['c'], a, i)
    elif kind == 4:                                              # reflet d'une vitre qui tremble
        (x0, y0, x1, y1, dw, on), g = o
        Xa, Ya = P.pt(x0, y1, dw); Xb, Yb = P.pt(x1, y0, dw)
        roi = buf[max(0, int(Ya * Q)):max(0, int(Yb * Q)), max(0, int(Xa * Q)):max(0, int(Xb * Q))]
        if roi.size: roi[:] = cv2.add(roi, np.full_like(roi, g))
    elif kind == 1:                                              # flaque de lumière d'une lampe
        g = o['g']
        pu = o.get('puls')
        if pu: g *= pu[0] + pu[1] * math.sin(pu[2] * ctx.t + pu[3])
        for e in ctx.chocs:
            if e[0] == 'choc' and ctx.t - e[1] < 34 * max(0.4, e[4]) and abs(e[2] - o['x']) < e[5] * 2.2:
                g *= 0.15 + 0.85 * (1.0 if _hash(int(ctx.t) * 3 + int(o['x'] - 7)) > 0.5 else 0.0)
        X, Y = P.pt(o['x'], 0, o['d']); s = P.s(o['d'])
        _lueur(buf, Q, X, Y, o['r'] * s, max(2.0, o['r'] * s * min(0.5, P.hc / (DCAM + o['d']) * 1.6)), o['c'], g)
    else:                                                        # dégât sur un mur / une vitre
        typ, x, y, taille, seed, t0 = o[:6]
        tex = _tex_degat(typ, seed)
        dd = d
        if typ == 'vitre' and S['fenetres']:
            w = min(S['fenetres'], key=lambda w: abs((w[0] + w[2]) / 2 - x) + abs((w[1] + w[3]) / 2 - y) * 0.5)
            x0, y0, wd, ht = w[0], w[1], w[2] - w[0], w[3] - w[1]
        else:
            x0, y0, wd, ht = x - taille / 2, max(2.0, y - taille / 2), taille, taille
        s = P.s(dd) * Q
        X0, Y1 = (P.xc + (x0 - P.cx) * P.s(dd)) * Q, (P.yh + (P.hc - y0) * P.s(dd)) * Q
        w_, h_ = int(wd * s), int(ht * s)
        if w_ >= 2 and h_ >= 2:
            img = cv2.resize(tex, (w_, h_), interpolation=cv2.INTER_AREA)
            sg = ctx.sig(dd) * Q
            if sg > 0.6: img = cv2.GaussianBlur(img, (0, 0), sg)
            over_pm(buf, img, int(X0), int(Y1 - h_))


def _sol_dyn(img, y0, S, P, ctx):
    """dégâts au sol (fissures, cratères, brûlures) posés en perspective sur l'image du sol"""
    for g in ctx.dg:
        typ = g[0]
        if typ not in ('fissure', 'cratere', 'brulure'): continue
        x, taille, seed = g[1], g[3], g[4]
        dv = g[6] if len(g) > 6 else 0.0
        _quad_sol(img, _tex_degat(typ, seed), P, x, dv, taille * 0.5, taille * (0.42 if typ != 'fissure' else 0.5), y0buf=y0)
    for g in ctx.dg:                                             # gravats au pied d'un mur abîmé
        if g[0] == 'mur':
            _quad_sol(img, _tex_degat('brulure', g[4] + 1), P, g[1], _dg_prof(S, g) - g[3] * 0.25, g[3] * 0.6, g[3] * 0.3, y0buf=y0, a=0.7)


def _reflet(buf, P, d_ref, r):
    """reflet du décor dans un sol poli / mouillé : image retournée autour du pied du plan de profondeur d_ref"""
    Hb_ = buf.shape[0]
    yax = int(P.yh + P.hc * P.s(d_ref))
    n = min(Hb_ - yax, yax, int(Hb_ * 0.6))
    if n < 6 or yax <= 0 or yax >= Hb_: return
    src = buf[yax - n:yax][::-1]
    sm = cv2.resize(src, (src.shape[1] // 4, max(1, n // 4)), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 1.2, sigmaY=3.0)
    rf = cv2.resize(sm, (src.shape[1], n), interpolation=cv2.INTER_LINEAR)
    wgt = (np.clip(1 - np.arange(n, dtype=F32) / n, 0, 1) ** 1.3 * r * 255).astype(np.uint8)[:, None]
    wm = np.repeat(wgt, buf.shape[1], 1); inv = cv2.bitwise_not(wm)
    dst = buf[yax:yax + n]
    a = cv2.multiply(dst, cv2.merge([inv, inv, inv]), scale=1 / 255.0)
    b = cv2.multiply(rf, cv2.merge([wm, wm, wm]), scale=1 / 255.0)
    dst[:] = cv2.add(a, b)


def _evenements(buf, S, ctx, devant):
    """lumières d'attaque, poussière des chocs / des pas (derrière ou devant les persos)"""
    P, t = ctx.P, ctx.t
    pc = S['info'].get('poussiere'); pc = tuple(float(v) for v in col(pc)) if pc else None
    if not devant:
        for e in ctx.lums:
            _, t0, x, y, c, I, R, dur = e
            age = t - t0
            env = min(1.0, (age + 1) / 2.0) * float(np.clip(1 - (age - dur * 0.55) / (dur * 0.45 + 1e-6), 0, 1))
            if env <= 0.01: continue
            X, Yf = P.pt(x, 0, 0); _, Ys = P.pt(x, y, 0)
            k = 1.0 / (1.0 + max(0.0, y) / max(20.0, R))
            if S['sol'] is not None: _lueur(buf, 1.0, X, Yf, R * P.z * 1.15, max(3.0, R * P.z * 0.26), c, 0.55 * I * env * k)
            _lueur(buf, 1.0, X, Ys, R * P.z * 1.9, R * P.z * 1.5, c, 0.20 * I * env)
    if pc is None: return
    for e in ctx.chocs:                                         # anneau de poussière soulevée
        if e[0] != 'choc': continue
        age = t - e[1]; force, R = e[4], e[5]
        if age > 80 or e[3] > 90: continue
        k = max(0.0, 1 - e[3] / 90.0)
        for i in range(10):
            h1, h2 = _hash(i * 7.1 + e[2]), _hash(i * 3.3 + e[1])
            front = (i % 3 == 0)
            if front != devant: continue
            sgn = -1 if i % 2 else 1
            spread = (0.25 + 0.75 * h1) * R * 0.9 * (1 - math.exp(-age / 14.0))
            x = e[2] + sgn * spread; dp = (-22 if front else 24) * h2
            y = 4 + (8 + 26 * h2) * (1 - math.exp(-age / 22.0)) * force
            X, Y = P.pt(x, y, dp); s = P.s(dp)
            a = 0.50 * force * k * (1 - age / 80.0) ** 1.4 * min(1.0, age / 3.0)
            _bouffee(buf, 1.0, X, Y, (10 + 26 * h1 + age * 0.55) * s * (0.6 + 0.6 * force), pc, a, i)
    for e in ctx.pas:                                           # petites volutes sous les pieds
        age = t - e[1]; front = (int(e[1]) % 2 == 0)
        if front != devant: continue
        if e[0] == 'pas':
            x = e[2] - e[3] * (3 + age * 0.5); r0 = 4 + 5 * e[4]; a0 = 0.30 * e[4]
            X, Y = P.pt(x, 2 + age * 0.22, 0)
            _bouffee(buf, 1.0, X, Y, (r0 + age * 0.45) * P.z, pc, a0 * (1 - age / 46.0) ** 1.5, int(e[1]))
        else:
            for sgn in (-1, 1):
                x = e[2] + sgn * (5 + age * 0.9 * e[3]); X, Y = P.pt(x, 2 + age * 0.15, 0)
                _bouffee(buf, 1.0, X, Y, (6 + 8 * e[3] + age * 0.5) * P.z, pc, 0.40 * e[3] * (1 - age / 46.0) ** 1.4, int(e[1]) + sgn)


def _particules(buf, S, ctx, devant):
    P, t = ctx.P, ctx.t
    Hb_, Wb_ = buf.shape[:2]
    for g in S.get('part', ()):
        r = g['r']; n = g['n']; span = g['x']
        d = g['d'][0] + r[:, 2] * (g['d'][1] - g['d'][0])
        sel = (d < 0) if devant else (d >= 0)
        if not sel.any(): continue
        vx, vy = g['v']
        x = r[:, 0] * span + vx * t * (0.6 + 0.8 * r[:, 3]) + 6 * np.sin(t * 0.04 * (0.5 + r[:, 4]) + r[:, 5] * 6.283)
        x = P.cx + np.mod(x - P.cx + span / 2, span) - span / 2
        hy = g['y'][1] - g['y'][0]
        y = g['y'][0] + np.mod(r[:, 1] * hy + vy * t * (0.5 + r[:, 4]) + 3 * np.sin(t * 0.05 + r[:, 3] * 6.283), hy)
        if g.get('suivi'): y = P.cy + np.mod(y - P.cy + hy / 2, hy) - hy / 2
        for e in ctx.chocs:                                      # l'air est chassé par l'onde
            age = t - e[1]
            if e[0] == 'choc' and age < 60:
                dx = x - e[2]; k = np.clip(1 - np.abs(dx) / (e[5] * 2), 0, 1) * e[4] * 26 * (1 - math.exp(-age / 6.0)) * math.exp(-age / 30.0)
                x = x + np.sign(dx) * k; y = y + k * 0.4
        s = P.F / (DCAM + d)
        X = P.xc + (x - P.cx) * s; Y = P.yh + (P.hc - y) * s
        genre = g['g']
        for i in np.where(sel)[0]:
            Xi, Yi = float(X[i]), float(Y[i])
            mg = 40 + (g['t'] * float(s[i]) * 1.4 if genre == 'volutes' else 0)
            if Xi < -mg or Xi > Wb_ + mg or Yi < -mg or Yi > Hb_ + mg: continue
            sg = ctx.sig(float(d[i]))
            tw = 0.6 + 0.4 * math.sin(t * (0.08 + 0.1 * r[i, 3]) + r[i, 5] * 6.283)
            if genre == 'oiseaux':
                rr = max(1.5, g['t'] * float(s[i]) * 5); fl = math.sin(t * 0.5 + i * 2.0) * rr * 0.6
                pts = np.array([[Xi - rr, Yi - fl], [Xi, Yi], [Xi + rr, Yi - fl]], np.float32)
                cv2.polylines(buf, [np.round(pts * 16).astype(np.int32)], False, tuple(int(v) for v in g['c']), max(1, int(rr * 0.3)), cv2.LINE_AA, 4)
            elif genre == 'volutes':
                _bouffee(buf, 1.0, Xi, Yi, g['t'] * float(s[i]) * (0.6 + 0.8 * r[i, 4]) + sg, g['c'], g['a'] * (0.6 + 0.4 * tw), i)
            elif genre in ('feuilles', 'cendres', 'neige_sombre'):
                rr = max(1.0, g['t'] * float(s[i]) * (0.7 + 0.6 * r[i, 4]))
                ang = (t * (3 + 6 * r[i, 3]) + r[i, 5] * 360) % 360
                if sg > 2.5: _bouffee(buf, 1.0, Xi, Yi, rr + sg, g['c'], g['a'] * 0.5, i)
                else: cv2.ellipse(buf, (int(Xi * 16), int(Yi * 16)), (int(rr * 16), int(rr * 7 * (0.3 + 0.7 * abs(math.sin(t * 0.07 + i))) + 8)), ang, 0, 360,
                                  tuple(int(v * (0.7 + 0.5 * r[i, 4])) for v in g['c']), -1, cv2.LINE_AA, 4)
            else:                                                # points lumineux doux (poussière au soleil, lucioles, braises, pixels, neige)
                rr = max(1.2, g['t'] * float(s[i]) * (0.6 + 0.8 * r[i, 4]) + sg * 0.8)
                ga = g['a'] * tw / (1.0 + sg * 0.25)
                if genre == 'lucioles': ga *= max(0.0, math.sin(t * 0.06 * (0.6 + r[i, 3]) + r[i, 5] * 6.283)) ** 2 * 2.2
                if genre == 'pixels':
                    q = max(1, int(rr)); roi = buf[int(Yi):int(Yi) + q, int(Xi):int(Xi) + q]
                    if roi.size and Yi > 0 and Xi > 0: roi[:] = cv2.add(roi, np.full_like(roi, tuple(int(v * ga) for v in g['c'])))
                else:
                    gfx.glow(buf, Xi, Yi, rr * 2.2, rr * 2.2, color=g['c'], gain=float(ga))


# ------------------------------------------------------------------ premier plan (après les persos)
def render_front(frame, cam, bg, f, dl=None):
    """éléments DEVANT les persos : cartes de profondeur négative (herbes, objets flous), poussière et particules proches"""
    S = scene(bg['variant'])
    t = float(bg.get('r2t', f))
    fr = [c for c in S['cartes'] if c['d'] < 0]
    if not fr and not S.get('part') and not bg.get('r2ev'): return
    P = Proj(cam, W, H, cam.get('shx', 0.0), cam.get('shy', 0.0))
    ctx = Ctx(S, P, t, bg, dl, cam['z'], bg.get('dof'))
    for c in sorted(fr, key=lambda c: -c['d']): _carte(frame, 1.0, c, ctx)
    _evenements(frame, S, ctx, devant=True)
    _particules(frame, S, ctx, devant=True)


# ------------------------------------------------------------------ API des scènes
def bg(decor='cour', lumiere=None, etat='normal', **kw):
    """-> dict D.bg (kind='world'). kw : dof, dim, grade… comme les autres décors."""
    v = variante(decor, lumiere, etat)
    b = dict(kind='world', variant=v, r2ev=(), r2dg=())
    b.update(kw)
    return b


def _now(D):
    try:
        return float(D.now_s())
    except Exception:
        return float(D.f)


def _est_r2(D):
    b = getattr(D, 'bg', None)
    return isinstance(b, dict) and str(b.get('variant', '')).startswith('r2.')


def pose(D, decor='cour', lumiere=None, etat='normal', garde=True, etalonnage=True, **kw):
    """installe le décor sur le Director (à faire à chaque changement de lieu / de lumière ; à une coupe).
    garde=True : les dégâts déjà faits dans le MÊME décor sont conservés. Renvoie info(decor).
    Installe aussi : l'étalonnage et le bloom de la lumière choisie (D.post), l'intégration lumineuse des sprites (look2),
    et la veille qui fait réagir le décor aux persos (poussière sous les pieds, souffle des passages rapides)."""
    old = D.bg if isinstance(getattr(D, 'bg', None), dict) else {}
    b = bg(decor, lumiere, etat, **kw)
    if garde and str(old.get('variant', '')).split('.')[:2] == b['variant'].split('.')[:2]:
        b['r2dg'] = old.get('r2dg', ()); b['r2ev'] = old.get('r2ev', ())
    S_lum = LUM[parse(b['variant'])[1]]
    from . import look2
    b['look'] = look2.look_de(b['variant'])
    D.bg = b
    if etalonnage:
        po = S_lum['post']
        D.post['grade'] = dict(po.get('grade', {}), rapide=True); D.post['bloom_gain'] = po.get('bloom', 0.4); D.post['vignette'] = po.get('vignette', 0.3)
    if not getattr(D, '_r2_veille', None):
        D._r2_veille = D.go(_veille(D), cat='real')
    b['r2t'] = _now(D)
    return info(decor)


def info(decor):
    """repères du décor : dict(x=(xmin, xmax) zone jouable, reperes={nom: x…}, murs=[(x0, x1, d, h)], sol='dur'|'herbe'|…)"""
    from . import decor2_lieux as LX
    return dict(LX.DECORS[decor].get('info', {}), lumieres=LX.DECORS[decor]['lum'], etats=LX.DECORS[decor].get('etats', ('normal',)))


def _push(D, key, item, maxn=60):
    if not _est_r2(D): return False
    cur = tuple(D.bg.get(key, ()))
    D.bg[key] = (cur + (item,))[-maxn:]
    return True


def choc(D, x, y=0.0, force=0.5, rayon=None, profondeur=0.0):
    """ONDE DE CHOC dans le décor (impact, explosion, atterrissage lourd) : l'herbe, les arbres et les drapeaux se couchent
    puis reviennent, les lampes clignotent, les vitres PROCHES tremblent (et, si force >= 0.8, celles qui sont à moins de
    220 de profondeur et tout près de l'impact éclatent : 1 à 4), la poussière se soulève, les particules sont chassées. force 0..1, rayon en unités monde (défaut 120 + 380·force). Sans effet (et sans
    erreur) si le décor courant n'est pas un décor r2."""
    force = float(max(0.0, min(1.5, force)))
    R = float(rayon if rayon is not None else 120 + 380 * force)
    if not _push(D, 'r2ev', ('choc', _now(D), float(x), float(y), force, R)): return
    if force >= 0.8:
        try:
            S = scene(D.bg['variant'])
            near = [w for w in S['fenetres'] if abs(w[4] - profondeur) <= 220 and abs((w[0] + w[2]) / 2 - x) < R * 0.45 and abs((w[1] + w[3]) / 2 - y) < R * 0.6]
            near.sort(key=lambda w: abs((w[0] + w[2]) / 2 - x))
            deja = {(round(g[1]), round(g[2])) for g in D.bg.get('r2dg', ()) if g[0] == 'vitre'}
            for w in near[:int(1 + 3 * (force - 0.8) / 0.4)]:
                cx_, cy_ = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
                if (round(cx_), round(cy_)) not in deja:
                    D.seed = getattr(D, 'seed', 0) + 1
                    _push(D, 'r2dg', ('vitre', float(cx_), float(cy_), float(w[2] - w[0]), int(D.seed), _now(D)), 80)
        except Exception:
            pass


def degat(D, x, type='fissure', taille=40.0, y=None, profondeur=0.0):
    """DÉGÂT PERSISTANT dans le décor (jusqu'à repare() ou au changement de décor). type : 'fissure' | 'cratere' |
    'brulure' (au sol, à la profondeur donnée) | 'mur' (trou dans le mur le plus proche derrière x, centré à la hauteur y)
    | 'vitre' (la fenêtre la plus proche de (x, y) éclate). taille en unités monde."""
    if type not in ('fissure', 'cratere', 'brulure', 'mur', 'vitre'): type = 'fissure'
    D.seed = getattr(D, 'seed', 0) + 1
    yy = float(y if y is not None else (taille * 0.6 + 8 if type == 'mur' else 60.0 if type == 'vitre' else 0.0))
    if _push(D, 'r2dg', (type, float(x), yy, float(taille), int(D.seed), _now(D), float(profondeur)), 80):
        if type in ('cratere', 'mur'): _push(D, 'r2ev', ('pose', _now(D), float(x), min(1.0, taille / 60.0)))


def lumiere(D, x, y, couleur='#ffffff', intensite=1.0, rayon=120.0, dur=20):
    """une attaque d'énergie / une aura ÉCLAIRE le sol, les murs et les persos proches pendant `dur` images (monte en 2
    images, s'éteint sur la fin). couleur '#rrggbb' ou (b, g, r)."""
    c = tuple(float(v) for v in col(couleur))
    _push(D, 'r2ev', ('lum', _now(D), float(x), float(y), c, float(intensite), float(rayon), float(max(2, dur))))


def repare(D):
    """efface tous les dégâts du décor courant"""
    if _est_r2(D): D.bg['r2dg'] = ()


def _veille(D):
    """tâche de fond : horloge du décor + réactions automatiques aux persos (pas, atterrissages, passages rapides)"""
    prev = {}
    while True:
        if _est_r2(D):
            b = D.bg
            now = float(getattr(D, 'simt', D.f)) if getattr(D, 'warp', False) else float(D.f)
            b['r2t'] = now
            ev = b.get('r2ev', ())
            if ev: b['r2ev'] = tuple(e for e in ev if now - e[1] < (e[7] + 2 if e[0] == 'lum' else 175))
            for a in getattr(D, 'actors', ()):
                if not getattr(a, 'visible', True): prev.pop(id(a), None); continue
                p = prev.get(id(a)); prev[id(a)] = (a.x, a.y, now)
                if p is None or getattr(a, 'd', 0.0): continue
                vx, vy = a.x - p[0], a.y - p[1]
                if abs(vx) > 60: continue                         # téléportation / coupe
                k = int(now)
                if a.y <= 1.0 and abs(vx) >= 2.6 and k % max(2, 6 - int(abs(vx) / 4)) == 0:
                    _push(D, 'r2ev', ('pas', now, float(a.x), 1.0 if vx > 0 else -1.0, min(1.0, abs(vx) / 13.0)))
                if p[1] > 3.5 and a.y <= 0.5 and vy < -1.5:
                    _push(D, 'r2ev', ('pose', now, float(a.x), min(1.0, 0.25 + abs(vy) / 12.0)))
                if abs(vx) >= 11 and a.y < 80 and k % 5 == 0:
                    _push(D, 'r2ev', ('souffle', now, float(a.x), float(a.y), min(1.0, abs(vx) / 26.0), 150.0, 1.0 if vx > 0 else -1.0))
        yield


# ------------------------------------------------------------------ enregistrement dans le moteur
def est_r2(bg_):
    return isinstance(bg_, dict) and bg_.get('kind', 'world') == 'world' and str(bg_.get('variant', '')).startswith('r2.')
