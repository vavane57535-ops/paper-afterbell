"""Lieu « sommet » du film 2 (décor r2) : le sommet de la montagne du Maître — s14 « Ce qu'est réellement un fondateur »
(après-midi doré, vent) et s15 « Le véritable entraînement » (montage du jour au coucher). Tout est peint par le code (aucune
image importée, aucune photo).

LE PLATEAU : sol de TERRE (y = 0) jusqu'au bord, en profondeur d = 305 (BORD) ; au-delà, le vide : une mer de nuages (dorée,
blanche ou rose selon la lumière) d'où sortent des pics enneigés ; plus haut, le ciel devient l'espace Discord (nébuleuse,
étoiles) où flottent les îles-serveurs (icônes rondes géantes). Sur le plateau :
  - la grande PIERRE PLATE (x = -300, face avant d = 4, largeur 96, dessus y = 13) : un perso assis / debout dessus se pose
    en ASSIS = (x -300, y 13, d 9) (pieds sur le dessus de la pierre dans tous les cadrages, plongée comprise) ;
  - le DESSIN du Maître (états dessin / perce / brise) : grand cercle (x -195, d -18, rayon 26) + 6 petits cercles autour ;
  - les CERCLES d'entraînement tracés dans la terre (centre x = 260, d = 0 ; rayons 112, 80, 34) ;
  - les ROCHERS à traverser : rocher 1 (x = 455, d = 8, 44 × 40) et rocher 2 (x = 575, d = 12, 54 × 47) + 4 rochers du
    parcours d'obstacles (PARCOURS, tous derrière les persos : d 26 à 50, rien ne masque un perso dans la zone de jeu) ;
  - HERBES qui ondulent au vent, se couchent aux chocs et s'écartent sous les pieds : touffes d'herbe d'altitude (brins verts
    et secs, épis, quelques edelweiss) le long du bord et éparses sur le plateau DERRIÈRE la zone de jeu (d 40..300, jamais
    sur les cercles), au pied de la pierre et des rochers ; bande d'herbe rase au bord ; touffes floues au premier plan hors
    de la zone de jeu ; cairn et drapeau de tissu qui claque (x = 130, d = 272) ; escarpements rocheux avec des pins tordus
    de chaque côté (|x| > 720, jusqu'à ±2300 pour les plans très larges).
Lumières : dore (après-midi doré, défaut), jour, crepuscule (= le COUCHER de soleil, soleil bas droit devant au-dessus des
nuages). NB : decor2 traduit le nom « coucher » en « dore » (alias général des lumières) ; pour le coucher de soleil de s15,
passer lumiere='crepuscule'.
Caméra : z >= 0.9 (en dessous, le ciel du moteur est plus étroit que l'écran) ; plans larges du sommet et des serveurs :
caméra levée (ex. cx -120, cy 210, z 1.9, hc 58) ; « la caméra s'éloigne » : jusqu'à z 0.9, cy 270, hc 190.
États (cumulatifs, dans l'ordre du récit) : normal (s14 début) ; dessin (+ le dessin du Maître) ; perce (+ rocher 1 troué de
part en part) ; brise (+ rocher 2 fendu, éclats au sol).

AIDES (pour les scènes) :
  impact(D, x, y=0, force=0.6, d=0)      impact d'entraînement : onde dans le décor (herbes, poussière) + éclats de roche + poussière
  brise_rocher(D, k=1, sens=1)           le rocher k vole en éclats (débris dans le sens du passage) et le décor passe à l'état
                                         perce (k = 1) ou brise (k = 2) sans changer la lumière
  dessine(D, quoi='tout', debut=0, …)    le Maître trace le dessin dans la terre, sillon qui s'allonge (effet 'under' persistant) ;
                                         point_dessin(k, u) = point de la pointe du bâton (k = 0 grand cercle, 1..6 petits)
  etat(D, etat_)                         change d'état sans animation, en gardant la lumière
"""
import math
import numpy as np
import cv2
from . import decor2
from . import decor2_mat as M
from . import fx as _fx
from .decor2 import Sc, mrgb, SKY_W, SKY_H, DCAM
from .decor2_mat import col, F32, Toile
from .decor2_lieux import lieu, _ile, _halo, _decoupe, _herbe, _arbres, _air, _sol_bruit, _peint
from .gfx import W, H, rng, smoothstep

# ------------------------------------------------------------------ géométrie (unités monde ; y = 0 = le sol du plateau)
X_JEU = (-700.0, 700.0)
BORD = 305.0                                        # bord du plateau (au-delà : le vide, la mer de nuages)
PIERRE = (-300.0, 4.0, 96.0, 13.0)                  # x centre, d face avant, largeur, hauteur du dessus
ASSIS = (-300.0, 13.0, 9.0)                         # (x, y, d) d'un perso assis / debout sur la pierre (pieds sur le dessus)
DESSIN = (-195.0, -18.0, 26.0, 50.0, 7.0, 6)        # centre x, d, rayon du grand cercle, distance et rayon des petits, nombre
CERCLES = (260.0, 0.0, (112.0, 80.0, 34.0))         # cercles d'entraînement : centre x, d, rayons
ROCHERS = (dict(x=455.0, d=8.0, w=44.0, h=40.0, seed=3), dict(x=575.0, d=12.0, w=54.0, h=47.0, seed=7))
PARCOURS = ((395.0, 26.0, 22.0, 17.0, 11), (515.0, 50.0, 34.0, 30.0, 12), (632.0, 32.0, 26.0, 21.0, 13), (690.0, 44.0, 30.0, 33.0, 14))
CAIRN = (130.0, 272.0)
ETATS = ('normal', 'dessin', 'perce', 'brise')
POUSSIERE = '#b49a78'
# escarpements des côtés : (x centre, d, largeur, hauteur, graine)
_ESCARPS = ((-1420.0, 232.0, 300.0, 140.0, 24), (-1080.0, 262.0, 400.0, 200.0, 21), (-860.0, 176.0, 210.0, 92.0, 22), (-748.0, 96.0, 80.0, 34.0, 23),
            (1430.0, 242.0, 280.0, 130.0, 34), (1110.0, 252.0, 440.0, 215.0, 31), (880.0, 166.0, 230.0, 100.0, 32), (792.0, 82.0, 76.0, 32.0, 33),
            (-2000.0, 150.0, 560.0, 250.0, 25), (-1700.0, 40.0, 300.0, 120.0, 26), (2010.0, 160.0, 580.0, 260.0, 35), (1720.0, 50.0, 320.0, 125.0, 36))
_PINS = ((-940.0, 236.0, 150.0), (-1240.0, 284.0, 190.0), (1000.0, 216.0, 140.0), (1300.0, 270.0, 175.0))
_HERBE = ('#4a4a24', '#7a7a36', '#c4b464')          # herbe rase d'altitude, un peu sèche

REPERES = dict(
    pierre=dict(x=PIERRE[0], d=PIERRE[1], largeur=PIERRE[2], haut=PIERRE[3], assis=ASSIS),
    dessin=dict(x=DESSIN[0], d=DESSIN[1], rayon=DESSIN[2], petits=[(round(DESSIN[0] + DESSIN[3] * math.cos(-math.pi / 2 + k * 2 * math.pi / DESSIN[5]), 1),
                                                                     round(DESSIN[1] + DESSIN[3] * math.sin(-math.pi / 2 + k * 2 * math.pi / DESSIN[5]), 1))
                                                                    for k in range(DESSIN[5])], rayon_petits=DESSIN[4]),
    cercles=dict(x=CERCLES[0], d=CERCLES[1], rayons=CERCLES[2]),
    rochers=[dict(x=r['x'], d=r['d'], largeur=r['w'], haut=r['h']) for r in ROCHERS],
    parcours=[dict(x=p[0], d=p[1], largeur=p[2], haut=p[3]) for p in PARCOURS],
    bord=BORD, cairn=CAIRN, escarpements=((-2300.0, -700.0), (740.0, 2300.0)))
INFO = dict(x=X_JEU, reperes=REPERES, murs=[], sol='terre', poussiere=POUSSIERE)


# ------------------------------------------------------------------ ciel : l'espace Discord au-dessus de la mer de nuages
_ESP = dict(dore=('#1a1238', 0.80, 0.70), jour=('#12235c', 0.62, 0.35), crepuscule=('#100c2e', 0.92, 1.10))


def _ciel_espace(fond, force, etoiles, seed=31):
    """le haut du ciel s'ouvre sur l'espace (vu seulement dans les plans larges / caméra levée) : nébuleuse, étoiles"""
    def f(g):
        v = np.linspace(0, 1, SKY_H, dtype=F32)[:, None]
        w = (smoothstep(0.80, 0.22, v) * force)[..., None]
        n1 = M.bruit(SKY_W, SKY_H, seed, base=3, octv=5); n2 = M.bruit(SKY_W, SKY_H, seed + 1, base=5, octv=4)
        esp = col(fond)[None, None] * (0.80 + 0.35 * n2[..., None])
        esp = esp + (col('#6a3ad0') * (smoothstep(0.55, 0.95, n1) * 0.24)[..., None] + col('#2a6ae0') * (smoothstep(0.58, 0.95, n2) * 0.22)[..., None]
                     + col('#e04a9a') * (smoothstep(0.35, 0.65, n1 * n2) * 0.12)[..., None])
        r = rng(seed + 2); n = int(1500 * etoiles)
        xs, ys = r.integers(0, SKY_W, n), ((0.07 + 0.79 * r.random(n) ** 1.5) * SKY_H).astype(int)   # (aucune étoile tout en haut)
        st = np.zeros((SKY_H, SKY_W), F32); st[ys, xs] = (r.random(n) ** 3 * 210 + 45).astype(F32)
        st = st + cv2.GaussianBlur(st, (0, 0), 1.0) * 2.4
        esp = esp + st[..., None] * np.array([1.0, 0.95, 0.92], F32)
        out = g * (1 - w) + esp * w
        # au-dessus du haut de la texture, le moteur répète sa 1re ligne (caméra très levée) : on lisse le haut horizontalement
        # pour que cette répétition reste un dégradé doux (sans stries verticales)
        nb = int(SKY_H * 0.12); p = 200
        top = np.pad(out[:nb], ((0, 0), (p, p), (0, 0)), mode='wrap')
        top = cv2.GaussianBlur(top, (0, 0), 60.0)[:, p:-p]
        k = smoothstep(0.12, 0.0, v[:nb])[..., None]
        out[:nb] = out[:nb] * (1 - k) + top * k
        return out
    return f


def _nuages_bas(sc, force):
    """les couches de nuages du ciel s'effacent là où l'espace apparaît"""
    v = np.linspace(0, 1, SKY_H, dtype=F32)
    k = (1 - smoothstep(0.80, 0.35, v) * force)[:, None, None]
    sc.ciel_['couches'] = [(np.clip(pm.astype(F32) * k + 0.5, 0, 255).astype(np.uint8), vit) for pm, vit in sc.ciel_['couches']]


# ------------------------------------------------------------------ peintres
def _wrap_blur(a, s):
    p = int(s * 3) + 1
    return cv2.GaussianBlur(np.pad(a, p, mode='wrap'), (0, 0), s)[p:-p, p:-p]


def _mer(sc, n=1024, seed=17):
    """tuile périodique de la MER DE NUAGES (sol au-delà du bord) : moutonnements éclairés par le soleil, trouées bleutées"""
    lm = sc.lum; nu = lm['nu']
    a = M.bruit(n, n, seed, base=4, octv=6, pers=0.55); b = M.bruit(n, n, seed + 1, base=14, octv=3)
    hm = 0.72 * a + 0.28 * b
    lx = float(np.clip(lm['L'][0], -0.9, 0.9))
    sh = M.relief(_wrap_blur(hm, 2.5), (lx, 0.75), 1.4)
    t = (np.clip((sh - 0.55) / 0.9, 0, 1) * (0.35 + 0.65 * smoothstep(0.30, 0.75, hm)))[..., None]
    c = col(nu['sombre'])[None, None] * (1 - t) + col(nu['clair'])[None, None] * t
    c = c * 0.86 + col(lm['hor'])[None, None] * 0.14
    gap = smoothstep(0.40, 0.24, hm)[..., None]                                      # trouées : on devine le fond, bleuté
    c = c * (1 - gap * 0.55) + (col(lm['ombre']) * 0.55)[None, None] * gap * 0.55
    c = c / np.maximum(mrgb(lm['sol_mul']), 0.35)[None, None]                       # (le sol est teinté par sol_mul : compensé)
    return np.clip(c, 0, 255).astype(F32)


def _bloc(sc, w, h, seed, teinte='#8a847a', ex=0.62, mousse=0.25, neige=0.0, k=2.0, perce=False, fendu=False, lichen=0.5):
    """rocher peint, éclairé par la lumière du lieu -> Toile (x centré sur 0, pied en y = 0). ex < 0.5 : dessus plat."""
    r = rng(seed); lm = sc.lum
    T = Toile(-w / 2 - 3, w / 2 + 3, -1, h * 1.12 + 3, k)
    T.mat(T.x0, T.y0, T.x1, T.y1, M.matiere('roche', 512, teinte=teinte, strates=0.35), ech=k * 1.3, ox=seed * 37, oy=seed * 53)
    n = 30; ph = r.random() * 6.283; pts = [(w / 2, -1.0)]
    for i in range(n + 1):
        a = math.pi * i / n
        j = 1 + 0.08 * math.sin(3 * a + ph) + 0.06 * math.sin(7 * a + 2 * ph) + (r.random() - 0.5) * 0.05
        pts.append((math.cos(a) * w / 2 * min(1.0, j), max(0.0, abs(math.sin(a)) ** ex * h * j)))
    pts.append((-w / 2, -1.0))
    _decoupe(T, pts)
    ys = (T.y1 - (np.arange(T.h, dtype=F32) + 0.5) / T.k)[:, None]; xs = (T.x0 + (np.arange(T.w, dtype=F32) + 0.5) / T.k)[None, :]
    nx = np.clip(xs / (w / 2), -1, 1); ny = np.clip((ys - h * 0.40) / (h * 0.62), -1, 1)
    nz = np.sqrt(np.clip(1 - 0.72 * nx ** 2 - 0.45 * ny ** 2, 0.04, 1))
    lx, ly = lm['L']; lyu = -ly
    lam = np.clip((nx * lx + ny * lyu + nz * 0.42) / math.sqrt(lx * lx + lyu * lyu + 0.18), 0, 1)
    kk = np.clip(0.20 + 0.92 * lam, 0, 1.12)[..., None]
    T.im[..., :3] *= mrgb(lm['ombre'])[None, None] * (1 - kk) + mrgb(lm['mur'])[None, None] * kk
    T.degrade(T.x0, -1, T.x1, h * 0.32, 0.55, 1.0)                                  # occlusion au pied
    for q in range(int(2 + w / 30)):                                                 # fissures
        x0 = (r.random() - 0.5) * w * 0.7; y0 = h * (0.25 + 0.6 * r.random()); a = -math.pi / 2 + (r.random() - 0.5) * 1.4; p_ = [(x0, y0)]
        for _ in range(int(3 + 4 * r.random())):
            a += (r.random() - 0.5) * 0.8; p_.append((p_[-1][0] + math.cos(a) * h * 0.08, p_[-1][1] + math.sin(a) * h * 0.08))
        T.ligne(p_, '#1c1814', 0.7, 0.45, 'atop')
    for q in range(int(lichen * (3 + w / 12))):                                      # lichens
        T.ell((r.random() - 0.5) * w * 0.8, h * (0.2 + 0.7 * r.random()), 0.8 + 2.2 * r.random(), 0.6 + 1.4 * r.random(),
              ['#a8a040', '#c88a3a', '#d8d0b0'][q % 3], 0.30, 'atop', blur=0.3)
    if mousse > 0: T.rect(T.x0, -1, T.x1, h * 0.16, '#3e5224', mousse, 'atop', blur=h * 0.06)
    if neige > 0:                                                                    # névé sur le dessus
        T.poly([(-w * 0.42, h * (1 - 0.30 * neige)), (-w * 0.1, h * (1 - 0.18 * neige) + 2), (w * 0.3, h * (1 - 0.34 * neige)), (w * 0.5, h * 1.2), (-w * 0.5, h * 1.2)],
               '#eef2f8', 0.85, 'atop', blur=0.6)
        T.degrade(-w / 2, h * 0.5, w / 2, h * 1.12, 1.0, 1.0)
    if perce:                                                                        # troué de part en part (rocher 1 traversé)
        cy = h * 0.42; R_ = (w * 0.27, h * 0.27)
        pg = [((math.cos(a) * R_[0] * (0.8 + 0.4 * r.random())), cy + math.sin(a) * R_[1] * (0.8 + 0.4 * r.random())) for a in np.linspace(0, 6.283, 19)[:-1]]
        T.poly([(px * 1.28, cy + (py - cy) * 1.28) for px, py in pg], '#5a5248', 0.55, 'atop')                  # matière arrachée autour
        T.poly([(px + 1.6, py - 0.6) for px, py in pg], '#1e1a17', 0.95, 'atop')                               # épaisseur du trou (paroi)
        T.poly(pg, (0, 0, 0), 1.0, 'trou')
        for q in range(9):
            a = r.random() * 6.283; p_ = [(math.cos(a) * R_[0] * 0.95, cy + math.sin(a) * R_[1] * 0.95)]
            for _ in range(int(2 + 4 * r.random())):
                a += (r.random() - 0.5) * 0.7; p_.append((p_[-1][0] + math.cos(a) * w * 0.07, p_[-1][1] + math.sin(a) * w * 0.07))
            T.ligne(p_, '#16120f', 0.55, 0.62, 'atop')
    if fendu:                                                                        # fendu en deux, morceau arraché en haut à gauche
        p_ = [(w * 0.06, h * 1.15)]
        y = h * 1.15
        while y > h * 0.06:
            y -= h * (0.08 + 0.06 * r.random()); p_.append((w * (0.06 + 0.10 * (r.random() - 0.5)) - (h * 1.15 - y) * 0.06, y))
        gauche = [(px - (2.6 * (py / h) + 0.4), py) for px, py in p_]; droite = [(px + (2.6 * (py / h) + 0.4), py) for px, py in p_]
        T.poly(gauche + droite[::-1], (0, 0, 0), 1.0, 'trou')
        T.ligne(gauche, '#1a1613', 1.6, 0.85, 'atop'); T.ligne(droite, '#d8cfc0', 0.8, 0.35, 'atop')
        T.poly([(-w * 0.52, h * 0.72), (-w * 0.30, h * 0.84), (-w * 0.18, h * 1.2), (-w * 0.6, h * 1.2)], (0, 0, 0), 1.0, 'trou')
        T.poly([(-w * 0.50, h * 0.70), (-w * 0.29, h * 0.80), (-w * 0.17, h * 1.0), (-w * 0.25, h * 1.0), (-w * 0.34, h * 0.86), (-w * 0.52, h * 0.76)], '#a69e92', 0.6, 'atop')
    return T


def _pierre_plate(sc, k=4.0):
    """la grande pierre plate (où l'on s'assoit) : gros bloc tabulaire aux bords arrondis et irréguliers, face avant modelée par
    la lumière du lieu, dessus usé plus clair vu un peu d'en haut (bande y 13..16.6), fissures, lichens -> Toile (pied en y = 0)"""
    x, d, w, h = PIERRE; lm = sc.lum; r = rng(77); ht = h + 3.6
    T = Toile(-w / 2 - 5, w / 2 + 5, -1, ht + 2, k)
    T.mat(T.x0, T.y0, T.x1, T.y1, M.matiere('roche', 512, teinte='#968f84', strates=0.25), ech=k * 0.8, ox=91, oy=37)
    n = 48; pts = [(w / 2 - 5, -1.0)]
    for q in range(n + 1):                                                           # profil : flancs bombés, dessus presque plat
        a = math.pi * q / n; c_ = math.cos(a)
        j = 1 + 0.02 * math.sin(4 * a + 1.3) + (r.random() - 0.5) * 0.012
        px = c_ * (w / 2 + 1.5) * (1 + 0.03 * math.sin(2 * a))
        py = min(ht, (abs(math.sin(a)) ** 0.20) * (ht + 0.25) * j) * (1 - 0.10 * max(0.0, c_) ** 6 - 0.16 * max(0.0, -c_) ** 5)
        pts.append((px, py))
    pts.append((-w / 2 + 4, -1.0))
    _decoupe(T, pts)
    T.poly([(-w / 2 + 6, ht + 1), (-w / 2 + 15, ht + 1), (-w / 2 + 11, ht - 2.2), (-w / 2 + 5, ht - 1.4)], (0, 0, 0), 1.0, 'trou')  # coin ébréché
    ys = (T.y1 - (np.arange(T.h, dtype=F32) + 0.5) / T.k)[:, None]; xs = (T.x0 + (np.arange(T.w, dtype=F32) + 0.5) / T.k)[None, :]
    nx = np.clip(xs / (w / 2 + 1.5), -1, 1); lx, ly = lm['L']
    top = smoothstep(h - 0.6, h + 0.6, ys)                                            # dessus (horizontal) : reçoit le ciel et le soleil
    bord = np.clip((np.abs(nx) - 0.80) / 0.20, 0, 1) ** 1.5                           # flancs qui tournent
    sx = -np.sign(lx) if abs(lx) > 0.08 else 0.0
    face = 0.62 + 0.12 * smoothstep(0, h, ys) + 0.30 * bord * (sx * np.sign(nx)) - 0.10 * bord
    kk = np.clip(face * (1 - top) + (0.95 + 0.2 * min(1.0, -ly + 0.3)) * top, 0.15, 1.15)[..., None]
    T.im[..., :3] *= mrgb(lm['ombre'])[None, None] * (1 - kk) + mrgb(lm['mur'])[None, None] * kk
    T.im[..., :3] *= (1 + 0.10 * top * (1 - 0.5 * smoothstep(h + 1.0, ht, ys)))[..., None]
    T.degrade(T.x0, -1, T.x1, h * 0.45, 0.70, 1.0)                                  # occlusion au pied
    T.ligne([(px, min(py, h + 0.1)) for px, py in pts[6:-6] if py > h - 0.5], '#f0e2c4', 0.55, 0.40, 'atop')   # arête éclairée
    T.ligne([(px, h - 0.6) for px, py in pts[6:-6] if py > h - 0.5], '#1e1814', 0.7, 0.30, 'atop', blur=0.3)   # ombre sous l'arête
    for q in range(3):                                                               # fissures de la face (verticales, ramifiées)
        x0 = (r.random() - 0.5) * w * 0.8; y0 = h - 0.5; p_ = [(x0, y0)]
        for e in range(int(3 + 3 * r.random())):
            p_.append((p_[-1][0] + (r.random() - 0.5) * 2.2, p_[-1][1] - 1.2 - 1.6 * r.random()))
        T.ligne(p_, '#1e1814', 0.42, 0.42, 'atop')
    for q in range(2):                                                               # deux lits de strates, discrets et cassés
        y = h * (0.32 + 0.30 * q); xg = -w / 2
        while xg < w / 2:
            l_ = 6 + 16 * r.random()
            T.ligne([(xg, y + (r.random() - 0.5) * 0.6), (xg + l_ * 0.5, y + (r.random() - 0.5) * 0.8), (xg + l_, y + (r.random() - 0.5) * 0.6)], '#2a241e', 0.5, 0.22, 'atop')
            xg += l_ + 3 + 9 * r.random()
    for q in range(6):                                                               # fissures du dessus
        x0 = (r.random() - 0.5) * w * 0.8; T.ligne([(x0, h + 0.3), (x0 + 3 * (r.random() - 0.5), h + 1.8), (x0 + 5 * (r.random() - 0.5), h + 3.0)], '#3a3228', 0.45, 0.32, 'atop')
    for q in range(16): T.ell((r.random() - 0.5) * w * 0.9, h * (0.15 + 0.9 * r.random()), 0.8 + 1.6 * r.random(), 0.5 + 0.9 * r.random(),
                              ['#a8a040', '#c88a3a', '#e0d8c0'][q % 3], 0.24, 'atop', blur=0.3)
    T.rect(T.x0, -1, T.x1, 1.2, '#4a4626', 0.14, 'atop', blur=0.8)                  # mousse au ras du sol
    return T


def _massif(sc, w, h, seed, neige=0.6, base=-40.0, k=0.45):
    """massif enneigé qui sort de la mer de nuages : une chaîne (decor2_mat.montagnes) resserrée en un massif isolé (chaque
    colonne écrasée vers la base selon une enveloppe), base fondue dans la brume -> Toile (x centré, y de base à h)"""
    lm = sc.lum; r = rng(seed)
    Wp, Hp = max(64, int(w * k)), max(32, int((h - base) * k))
    mo = M.montagnes(Wp, Hp, seed, base='#5c6272', clair='#c8ced8', L=lm['L'], haut=0.96, rude=0.62, neige=neige, foret=0.0)
    u = np.linspace(0, 1, Wp, dtype=F32)
    c1 = 0.25 + 0.5 * r.random(); c2 = c1 + (0.25 if c1 < 0.5 else -0.25)
    env = 0.72 * np.exp(-((u - c1) / 0.20) ** 2) + 0.42 * np.exp(-((u - c2) / 0.16) ** 2) + 0.18 * np.sin(np.pi * u)
    env = np.clip(env / env.max(), 0.0, 1.0) * np.clip(np.sin(np.pi * u) * 3.0, 0, 1)
    yy = np.arange(Hp, dtype=F32)[:, None]
    mapy = (Hp - (Hp - yy) / np.maximum(env[None, :], 1e-3)).astype(F32)
    mapx = np.broadcast_to(np.arange(Wp, dtype=F32)[None, :], (Hp, Wp)).copy()
    mo = cv2.remap(mo, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    mo[..., :3] *= sc.mur(0.82)
    T = Toile(-w / 2, w / 2, base, h, k); T.im = mo[:T.h, :T.w] if mo.shape[0] >= T.h and mo.shape[1] >= T.w else cv2.resize(mo, (T.w, T.h))
    fond = smoothstep(base, base + (h - base) * 0.42, (T.y1 - (np.arange(T.h, dtype=F32) + 0.5) / T.k))[:, None, None]
    br = col(lm['brume']) * 0.55 + col(lm['nu']['clair']) * 0.45
    T.im[..., :3] = T.im[..., :3] * (0.40 + 0.60 * fond) + br[None, None] * T.im[..., 3:] * (1 - fond) * 0.60
    T.im *= (0.10 + 0.90 * fond) ** 1.3
    return T


def _rais(sc, d=340.0, larg=2600.0, haut=600.0, gain=0.12, seed=3):
    """rais de lumière dans l'air (soleil bas) : nappes additives obliques, bords et sommet fondus (aucune arête), périodiques"""
    lm = sc.lum; lx = lm['L'][0]; r = rng(seed)
    T = Toile(0, larg, 0, haut, 0.25); cc = col(lm['sol']['c']); sk = -lx * haut * 0.9
    for i in range(16):
        x = larg * r.random(); w = 40 + 110 * r.random(); g = 0.25 + 0.5 * r.random()
        for ox in (-larg, 0.0, larg):
            m = T._mask_poly([(x + ox, 0), (x + ox + w, 0), (x + ox + w * 0.6 - sk, haut), (x + ox - sk, haut)], 16.0)
            if m is not None: T.im[m[2]:m[2] + m[0].shape[0], m[1]:m[1] + m[0].shape[1], :3] += cc * (m[0] * g)[..., None]
    v = np.linspace(0, 1, T.h, dtype=F32)                                           # 0 en haut -> 1 en bas
    T.im[..., :3] *= (smoothstep(0.0, 0.55, v) * (1 - 0.6 * v))[:, None, None] * gain
    T.im[..., 3] = 1
    sc.carte(T, -larg / 2, 0, d, add=True, brume=False, puls=(1.0, 0.18, 0.011, 0.0), net=True, per=larg)


def _banc(sc, w_px, h_px, seed, couvert=0.6):
    """banc de nuages (mer de nuages) : dense en bas (se fond dans la mer), festons éclairés en haut -> RGBA prémultiplié"""
    lm = sc.lum; nu = lm['nu']
    im = M.nuages(w_px, h_px, seed, couvert=couvert, L=lm['L'], sombre=nu['sombre'], clair=nu['clair'], bord=nu['bord'], echelle=5, doux=0.22)
    v = np.linspace(0, 1, h_px, dtype=F32)[:, None, None]
    im[..., :3] = im[..., :3] * (0.80 + 0.20 * (1 - v)) + col(lm['hor'])[None, None] * im[..., 3:] * 0.14 * v
    return im * (1 - smoothstep(0.82, 1.0, v) * 0.5)


def _terre(n=1024):
    """terre battue du plateau : matière « terre » adoucie (grain fin atténué, contraste réduit) -> tuile périodique"""
    t = M.matiere('terre', n, teinte='#8a6c4c', cailloux=0.25)
    p = 12; b = cv2.GaussianBlur(np.pad(t, ((p, p), (p, p), (0, 0)), mode='wrap'), (0, 0), 2.2)[p:-p, p:-p]
    m = t.reshape(-1, 3).mean(0)
    return np.clip(m + (0.40 * t + 0.60 * b - m) * 0.72, 0, 255).astype(F32)


def _touffe(sc, x, d, w=40.0, h=8.0, seed=1, vent=1.6):
    """touffe d'herbe locale (bords fondus) : ondule au vent, se couche aux chocs"""
    def f():
        im = M.bande_herbe(512, 64, 30 + seed % 5, _HERBE, 1.6, pied=False)
        u = np.linspace(0, 1, im.shape[1], dtype=F32)
        return im * (np.clip(np.sin(np.pi * u), 0, 1) ** 0.7)[None, :, None]
    im = _peint(sc, ('touffe', seed % 5), f, veg=True)
    sc.carte(im, x - w / 2, 0, d, w=w, h=h, vent=vent, herbe=True)


def _plumet(sc, v, w=20.0, h=13.0, k=9.0):
    """touffe d'HERBE D'ALTITUDE (variante v) : brins qui partent d'un pied serré et s'ouvrent en éventail, courbés par le
    vent dominant, verts et secs dorés mêlés, quelques épis et une ou deux petites fleurs blanches -> RGBA prémultiplié
    (base en bas). Posée en carte souple (vent=…, herbe=True) : elle ondule, se couche aux chocs, s'écarte sous les pieds."""
    def f():
        r = rng(400 + v); Wp, Hp = int(w * k), int(h * k)
        im = np.zeros((Hp, Wp, 3), np.uint8); al = np.zeros((Hp, Wp), np.uint8)
        verts = [col(c) for c in ('#2e3a1a', '#5c6a2c', '#93944a')]; secs = [col(c) for c in ('#5a4c28', '#9a8444', '#d6c27c')]
        n = int(46 + 20 * r.random())
        for q in range(n):
            sec = r.random() < 0.38; c0, c1, c2 = secs if sec else verts
            bx = Wp / 2 + r.normal(0, Wp * 0.07); hh = Hp * (0.40 + 0.58 * r.random() ** 0.8)
            ouv = (bx - Wp / 2) / (Wp * 0.07 + 1e-3)                      # éventail : les brins du bord penchent plus
            lean = (ouv * 0.18 + r.normal(0.10, 0.16)) * hh                # (vent dominant vers la droite)
            pts = [(bx, Hp + 1), (bx + lean * 0.15, Hp - hh * 0.45), (bx + lean * 0.55, Hp - hh * 0.82), (bx + lean, Hp - hh)]
            t = r.random(); cb = c0 * (1 - t) + c1 * t; ct = c1 * (1 - t) + c2 * t
            P = np.array([[px * 16, py * 16] for px, py in pts], np.int32)
            ep = 2 if hh > Hp * 0.6 else 1
            cv2.polylines(im, [P[:3]], False, tuple(float(x) for x in cb), ep + 1, cv2.LINE_AA, 4); cv2.polylines(al, [P[:3]], False, 255, ep + 1, cv2.LINE_AA, 4)
            cv2.polylines(im, [P[2:]], False, tuple(float(x) for x in ct), ep, cv2.LINE_AA, 4); cv2.polylines(al, [P[2:]], False, 255, ep, cv2.LINE_AA, 4)
            if sec and r.random() < 0.45:                                  # épi au bout d'un brin sec
                ex, ey = pts[-1]; a_ = math.atan2(-hh, lean)
                cv2.ellipse(im, (int(ex * 16), int(ey * 16)), (int(2.0 * 16), int(5.5 * 16)), math.degrees(a_) + 90, 0, 360,
                            tuple(float(x) for x in col('#e2d08e')), -1, cv2.LINE_AA, 4)
                cv2.ellipse(al, (int(ex * 16), int(ey * 16)), (int(2.0 * 16), int(5.5 * 16)), math.degrees(a_) + 90, 0, 360, 255, -1, cv2.LINE_AA, 4)
        for q in range(int(r.random() * 2.4)):                            # petites fleurs blanches (edelweiss)
            fx, fy = Wp / 2 + r.normal(0, Wp * 0.16), Hp * (0.45 + 0.3 * r.random())
            for a_ in range(6):
                px, py = fx + 3.0 * math.cos(a_ * 1.047), fy + 3.0 * math.sin(a_ * 1.047)
                cv2.circle(im, (int(px * 16), int(py * 16)), 38, (230, 236, 236), -1, cv2.LINE_AA, 4); cv2.circle(al, (int(px * 16), int(py * 16)), 38, 255, -1, cv2.LINE_AA, 4)
            cv2.circle(im, (int(fx * 16), int(fy * 16)), 30, tuple(float(x) for x in col('#d8b040')), -1, cv2.LINE_AA, 4)
        a = al.astype(F32) / 255.0
        rgb = im.astype(F32) * (0.62 + 0.38 * (1 - np.linspace(1, 0, Hp, dtype=F32) ** 1.6))[:, None, None]     # pied à l'ombre
        out = np.empty((Hp, Wp, 4), F32); out[..., :3] = rgb * a[..., None]; out[..., 3] = a
        return out
    return _peint(sc, ('plumet', v, w, h), f, veg=True)


def _plumets(sc, pts, w=20.0, h=13.0, vent=1.9):
    """pose des touffes d'herbe d'altitude [(x, d, échelle)] (variantes tournantes)"""
    for i, (x, d, e) in enumerate(pts):
        im = _plumet(sc, i % 6, w, h)
        sc.carte(im, x - w * e / 2, 0, d, w=w * e, h=h * e, vent=vent * e, herbe=True)


def _sillon(T, pts, w=2.2, a=0.6, frais=False):
    """sillon tracé dans la terre (vu d'en haut, dans la trace du sol) : creux sombre + lèvre claire du côté de la lumière"""
    T.ligne(pts, '#2a1e14', w, a)
    T.ligne([(x, v + w * 0.55) for x, v in pts], '#e2c8a0', w * 0.45, a * (0.55 if frais else 0.38))
    if frais: T.ligne([(x, v - w * 0.6) for x, v in pts], '#c8a878', w * 0.35, a * 0.35)


def _cercle(cx, cv, R, n=None, a0=-math.pi / 2, u=1.0):
    n = n or max(16, int(R * 1.2))
    return [(cx + R * math.cos(a0 + 6.2832 * u * q / n), cv + R * math.sin(a0 + 6.2832 * u * q / n)) for q in range(n + 1)]


def _ombre_sol(sc, S_, x, v, w, h, a=0.45, blur=5.0):
    """ombre portée d'un objet (pied x ± w/2 à la profondeur v, hauteur h) dans le sens de la lumière du lieu ; longueur
    bornée (soleil bas : pas de longues bandes sombres sur tout le plateau) et bout qui s'efface (4 tronçons dégressifs)"""
    shear, flat, amt = sc.lum['sprite']['ombre']
    dx = shear * h * 0.85; dv = flat * h * 4.0
    ln = math.hypot(dx, dv); lmax = min(170.0, 1.6 * h + 20.0)
    if ln > lmax: dx, dv = dx * lmax / ln, dv * lmax / ln
    aa = a * min(1.0, amt / 0.36)
    for q in range(4):
        u0, u1 = q / 4.0, (q + 1) / 4.0
        w0, w1 = w / 2 * (1 - 0.3 * u0), w / 2 * (1 - 0.3 * u1)
        S_.poly([(x - w0 + dx * u0, v + dv * u0), (x + w0 + dx * u0, v + dv * u0), (x + w1 + dx * u1, v + dv * u1), (x - w1 + dx * u1, v + dv * u1)],
                (18, 12, 22), aa * (1.0 - 0.22 * q), blur=blur)
    S_.ell(x, v + 1, w * 0.55, max(2.0, w * 0.10), (12, 8, 14), 0.55, blur=2.0)            # contact


# ================================================================== LE LIEU
@lieu('sommet', ['dore', 'jour', 'crepuscule'], ETATS, info=INFO)
def sommet(lum, etat):
    """sommet de la montagne du Maître : plateau de terre, pierre plate, cercles d'entraînement, rochers à traverser, herbes au
    vent ; au-delà du bord (d = 305), la mer de nuages, des pics enneigés et les îles-serveurs flottant dans l'espace Discord."""
    sc = Sc('sommet', lum, etat); lm = sc.lum; L = lm['L']
    if etat not in ETATS: etat = 'normal'
    dessin, perce, brise = etat != 'normal', etat in ('perce', 'brise'), etat == 'brise'
    jour, couchant = lum == 'jour', lum == 'crepuscule'
    # ---- ciel : peu de nuages au-dessus du sommet, l'espace en haut, vent
    lm['nu'] = dict(lm['nu'], couvert=lm['nu']['couvert'] * 0.62)
    if lum == 'dore': lm['sol'] = dict(lm['sol'], halo=0.85)                       # (copie : decor2.LUM reste intact)
    fond, fo, et = _ESP.get(lum, ('#140c30', 0.9, 0.7))
    sc.ciel(etoiles=0, vitesse=1.8, extra=_ciel_espace(fond, fo, et))
    _nuages_bas(sc, fo)
    # ---- très loin : chaîne enneigée dans la brume, puis une seconde chaîne
    mo = M.montagnes(3072, 300, 9, base='#5a6274', clair='#c6ccd8', L=L, haut=0.80, rude=0.6, neige=0.62, foret=0.0); mo[..., :3] *= sc.mur(0.78)
    sc.carte(mo, -13000, -60, 9000, w=26000, h=1300, per=26000, brume_k=0.62, flou=0.3)
    mo2 = M.montagnes(2048, 320, 14, base='#545c6c', clair='#b8c0cc', L=L, haut=0.72, rude=0.62, neige=0.5, foret=0.0); mo2[..., :3] *= sc.mur(0.8)
    fade = smoothstep(0.62, 1.0, np.linspace(0, 1, mo2.shape[0], dtype=F32))[:, None, None]
    mo2 *= 1 - fade * 0.85
    sc.carte(mo2, -6000, -80, 4200, w=12000, h=1100, per=12000, brume_k=0.7, flou=0.4)
    # ---- les îles-serveurs dans l'espace (icônes rondes géantes), qui flottent doucement
    iles = [(-1150, 230, 2600, 460, '#5865f2', 'F'), (1080, 340, 3300, 560, '#3ba55d', 'S'), (2550, 200, 4300, 600, '#faa61a', 'G'),
            (-420, 170, 7600, 640, '#57f287', 'T'), (-3900, 300, 6200, 700, '#3ba55d', 'E'),                          # près de l'horizon
            (-2600, 600, 5200, 760, '#ed4245', 'A'), (280, 980, 6600, 900, '#eb459e', 'M'), (3700, 1050, 8000, 1000, '#5865f2', 'D'),
            (-7000, 4200, 7000, 2600, '#9b59f5', 'P'), (3600, 3500, 7600, 2200, '#ed4245', 'R'), (9000, 4700, 8200, 2800, '#faa61a', 'C'),
            (-13000, 3300, 8400, 2400, '#57f287', 'N'), (200, 5700, 9000, 3000, '#5865f2', 'F')]                      # hautes : plans larges
    g_halo = 0.32 if jour else 0.70 if couchant else 0.55
    for i, (x, y, d, w, c, l) in enumerate(iles):
        T = _ile(sc, 120 + i, w, c, l, k=(0.9 if d < 3500 else 0.5 if w < 1500 else 0.25))
        fl = (10 + w * 0.015, 430 + 70 * i, i * 1.7)
        sc.carte(T, x - w / 2, y, d, flotte=fl, brume_k=0.45)
        _halo(sc, x, y + w * 0.97, d - 1, w * 0.36, c, g_halo, flotte=fl)
    # ---- massifs enneigés qui sortent de la mer de nuages (bases noyées dans la brume)
    for i, (x, d, w, h) in enumerate(((-1950, 1600, 900, 230), (-700, 2500, 1300, 360), (1450, 1900, 1000, 270), (2900, 2900, 1500, 470),
                                      (250, 3800, 1800, 520), (-3300, 3300, 1500, 440))):
        b = -min(0.25 * h, 0.022 * (DCAM + d))
        sc.carte(_massif(sc, w, h, 50 + i, neige=0.62, base=b, k=(0.5 if d < 2200 else 0.38)), x - w / 2, b, d, brume_k=0.75, flou=0.6)
    # ---- mer de nuages en relief : bancs qui dérivent lentement devant les massifs
    nu = lm['nu']
    for i, (d, w, hh, vx, cv) in enumerate(((3200, 6400, 230, 0.16, 0.58), (2000, 4600, 150, 0.26, 0.60), (1250, 3400, 100, 0.40, 0.62), (760, 2600, 62, 0.62, 0.66))):
        im = _banc(sc, 1536, 192, 70 + i * 5, cv)
        sc.carte(im, i * 600, -8, d, w=w, h=hh, per=w, derive=(vx, 0.0), brume_k=0.50)
    # ---- bord du plateau (d = 305) : lèvre rocheuse continue, blocs, herbes ; derrière, le vide
    P_ = 1600.0
    Rm = Toile(0, P_, -2, 42, 1.4); r = rng(8)
    Rm.mat(0, -2, P_, 5, M.matiere('roche', 512, teinte='#7a746a'), ech=1.8)
    Rm.rect(0, 3, P_, 5, '#000000', 0.25, 'atop', 1.2)
    x = 0.0
    while x < P_:
        w = 26 + 80 * r.random() ** 1.4; h = 6 + 22 * r.random() ** 1.5
        if r.random() < 0.12: h += 12
        B = _bloc(sc, w, h, 200 + int(x), teinte=['#8a847a', '#7e786e', '#948c80'][int(x) % 3], ex=0.5 + 0.3 * r.random(), mousse=0.3, k=1.4, lichen=0.3)
        for ox in (-P_, 0.0, P_): Rm.colle(B.im, x + ox - w / 2 - 3, -1)
        x += w * (0.55 + 0.55 * r.random()) + (24 * r.random() if r.random() < 0.35 else 0)
    hb = M.bande_herbe(2048, 64, 12, _HERBE, 0.9, pied=False); hb[..., :3] *= mrgb(lm['veg'])
    Rm.colle(hb, 0, 0, P_, 9)
    sc.carte(Rm, 0, -2, BORD, per=P_)
    _herbe(sc, BORD - 4, 7.0, 520.0, 9, _HERBE, vent=1.6, dens=0.7)
    # ---- herbes d'altitude en touffes (elles ondulent au vent) : le long du bord, éparses sur le plateau derrière la zone de
    #      jeu (jamais sur les cercles ni devant la pierre), au pied des escarpements
    r = rng(44); pl = []
    x = -1560.0
    while x < 1560.0:
        pl.append((x + 30 * r.random(), BORD - 12 - 40 * r.random(), 0.8 + 0.5 * r.random())); x += 70 + 70 * r.random()
    for q in range(70):
        x, d = -1500 + 3000 * r.random(), 40 + 200 * r.random() ** 0.8
        if math.hypot((x - CERCLES[0]) / 175.0, (d - CERCLES[1]) / 150.0) < 1.0: continue           # cercles d'entraînement
        if abs(x - CAIRN[0]) < 40 and d > 240: continue
        if abs(x) < 380 and d < 90 and r.random() < 0.6: continue                                     # plateau dégagé au centre
        pl.append((x, d, 0.7 + 0.5 * r.random()))
    _plumets(sc, pl)
    # ---- escarpements rocheux des côtés, pins tordus par le vent
    for (x, d, w, h, sd) in _ESCARPS:
        B = _bloc(sc, w, h, sd, teinte='#857f76', ex=0.85, mousse=0.35, neige=(0.6 if h > 150 else 0.0), k=(1.2 if w > 200 else 1.6), lichen=0.6)
        sc.carte(B, x - w / 2 - 3, -1, d)
        _touffe(sc, x - w * 0.3, d - 6, w * 0.5, 9.0, sd, 1.4); _touffe(sc, x + w * 0.32, d - 5, w * 0.4, 8.0, sd + 1, 1.4)
    for (x, d, h) in _PINS: _arbres(sc, [x], d, h, 'sapin', 2.2, nvar=2, seed=int(abs(x)) % 5, dj=0.0)
    # ---- cairn et drapeau de tissu (souple : il claque au vent et aux chocs)
    cx, cd = CAIRN
    Cn = Toile(cx - 24, cx + 24, -1, 34, 2.0)
    yy = 0.0
    for q, (w, h) in enumerate(((40, 8), (32, 7), (26, 6), (18, 5), (12, 4.5))):
        B = _bloc(sc, w, h, 300 + q, teinte='#8e887e', ex=0.35, mousse=0.15, k=2.0, lichen=0.4)
        Cn.colle(B.im, cx - w / 2 - 3 + (q % 2 - 0.5) * 2.5, yy - 1); yy += h * 0.86
    sc.carte(Cn, d=cd)
    Pm = Toile(-2, 2, 0, 78, 2.0); Pm.rect(-0.9, 0, 0.9, 78, '#5a4630'); Pm.rect(-0.9, 0, -0.2, 78, '#8a7050', 0.6); Pm.im[..., :3] *= sc.mur(0.85)
    sc.carte(Pm, cx + 14 - 2, 0, cd - 2)
    Fl = Toile(0, 46, 0, 14, 2.0); Fl.rect(0, 0, 46, 14, '#3a5a8a'); Fl.rect(0, 0, 46, 3, '#d8c890'); Fl.rect(0, 11, 46, 14, '#d8c890')
    for q in range(5): Fl.poly([(46 - q * 2.5, 0), (46, q * 3.0), (46, q * 3.0 + 1.6)], (0, 0, 0), 1.0, 'trou')      # tissu effiloché
    Fl.degrade(0, 0, 46, 14, 0.85, 1.05); Fl.im[..., :3] *= sc.mur(0.95)
    sc.carte(Fl, cx + 14, 62, cd - 2.5, souple=2.4)
    # ---- la grande pierre plate (+ une petite derrière)
    xp, dp, wp, hp = PIERRE
    sc.carte(_pierre_plate(sc), xp - wp / 2 - 4, -1, dp)
    B = _bloc(sc, 30, 12, 401, ex=0.45, mousse=0.3, k=2.0); sc.carte(B, xp - 72 - 18, -1, 46)
    _touffe(sc, xp + wp / 2 + 6, dp - 2, 24, 6.0, 4, 1.8); _touffe(sc, xp - wp / 2 - 4, dp - 1, 20, 5.5, 2, 1.8)
    _plumets(sc, [(xp + wp / 2 + 2, dp - 1.5, 0.66), (xp - wp / 2 - 10, 30.0, 0.8)])
    # ---- rochers à traverser (s15) et parcours d'obstacles
    for i, R in enumerate(ROCHERS):
        B = _bloc(sc, R['w'], R['h'], R['seed'], teinte='#8c8478', ex=0.66, mousse=0.12, k=2.4, perce=(perce and i == 0), fendu=(brise and i == 1))
        sc.carte(B, R['x'] - R['w'] / 2 - 3, -1, R['d'])
        _touffe(sc, R['x'] - R['w'] * 0.45, R['d'] - 3, 16, 5.0, 10 + i, 1.8)
        _plumets(sc, [(R['x'] + R['w'] * 0.40, R['d'] - 2, 0.62)])
    if perce:                                                                          # éclats au pied du rocher troué (projetés vers la droite)
        E = Toile(ROCHERS[0]['x'] - 30, ROCHERS[0]['x'] + 70, -1, 10, 2.4); r2 = rng(61)
        for q in range(9):
            w = 2.5 + 5 * r2.random(); x = ROCHERS[0]['x'] + 18 + 46 * r2.random() ** 0.8
            B = _bloc(sc, w, w * (0.5 + 0.4 * r2.random()), 500 + q, teinte='#8c8478', ex=0.5, mousse=0.0, k=2.4, lichen=0.0); E.colle(B.im, x - w / 2 - 3, -1)
        sc.carte(E, d=ROCHERS[0]['d'] - 2)
    if brise:
        E = Toile(ROCHERS[1]['x'] - 70, ROCHERS[1]['x'] + 50, -1, 14, 2.4); r2 = rng(62)
        for q in range(11):
            w = 3 + 8 * r2.random() ** 1.5; x = ROCHERS[1]['x'] - 30 - 36 * r2.random() + (40 * r2.random() if q % 4 == 0 else 0)
            B = _bloc(sc, w, w * (0.45 + 0.4 * r2.random()), 520 + q, teinte='#8c8478', ex=0.5, mousse=0.0, k=2.4, lichen=0.0); E.colle(B.im, x - w / 2 - 3, -1)
        sc.carte(E, d=ROCHERS[1]['d'] - 3)
    for (x, d, w, h, sd) in PARCOURS:
        B = _bloc(sc, w, h, sd, teinte='#867e72', ex=0.6, mousse=0.14, k=2.2)
        sc.carte(B, x - w / 2 - 3, -1, d)
        if d > 0: _touffe(sc, x + w * 0.4, d - 2, 14, 5.0, sd, 1.8)
    # ---- rochers flous au tout premier plan, hors de la zone de jeu (cadre des plans qui longent les côtés)
    for (x, d, w, h, sd) in ((-905.0, -95.0, 150.0, 52.0, 81), (935.0, -105.0, 170.0, 58.0, 82)):
        sc.carte(_bloc(sc, w, h, sd, teinte='#7a746a', ex=0.7, mousse=0.4, k=1.2), x - w / 2 - 3, -1, d)
    # ---- le sol : terre battue, herbe rase par plaques, roche près du bord, cercles tracés, cailloux, ombres
    X0, X1, V0, V1, kt = -1750.0, 1750.0, -300.0, 322.0, 1.0
    S_ = Toile(X0, X1, V0, V1, kt)
    _sol_bruit(S_, 7, 0.20, (40, 30, 24))
    Xg = (X0 + (np.arange(S_.w, dtype=F32) + 0.5) / kt)[None, :]; Vg = (V1 - (np.arange(S_.h, dtype=F32) + 0.5) / kt)[:, None]
    nz = M.bruit(S_.w, S_.h, 33, base=9, octv=4, tile=False)
    z = 0.30 + 0.75 * smoothstep(380, 820, np.abs(Xg)) + 0.55 * smoothstep(170, 290, Vg) + 0.25 * smoothstep(-120, -260, Vg)
    z = z * (1 - 0.85 * smoothstep(165, 120, np.hypot(Xg - CERCLES[0], (Vg - CERCLES[1]) * 1.1)))       # piétiné : cercles d'entraînement
    z = z * (1 - 0.7 * smoothstep(1.0, 0.6, np.hypot((Xg + 240) / 150, (Vg + 10) / 75)))                # piétiné : devant la pierre
    z = z * (1 - 0.5 * smoothstep(1.0, 0.5, np.hypot((Xg - 520) / 230, (Vg - 10) / 90)))                # parcours
    m = np.clip(smoothstep(0.78 - 0.42 * np.clip(z, 0, 1.2), 0.94 - 0.42 * np.clip(z, 0, 1.2), nz), 0, 1)
    m = m * (0.22 + 0.78 * smoothstep(-175.0, -55.0, Vg))                                # premier plan : terre (l'herbe y ferait des taches floues)
    G = Toile(X0, X1, V0, V1, kt); G.mat(X0, V0, X1, V1, M.matiere('herbe', 512, teinte='#5e6e30', sec='#a8984e', seche=0.55), ech=2.6)
    G.im *= (m * 0.92)[..., None]; S_.colle(G.im, X0, V0)
    mr = np.clip(smoothstep(0.62, 0.80, nz * 0.6 + 0.55 * smoothstep(230, 305, Vg) + 0.35 * smoothstep(650, 1000, np.abs(Xg))), 0, 1)
    Rk = Toile(X0, X1, V0, V1, kt); Rk.mat(X0, V0, X1, V1, M.matiere('roche', 512, teinte='#7c766c'), ech=2.0)
    Rk.im *= (mr * 0.9)[..., None]; S_.colle(Rk.im, X0, V0)
    S_.ell(CERCLES[0], CERCLES[1] + 4, 150, 130, '#c4a47c', 0.22, blur=14.0)                              # terre battue, plus claire
    S_.ell(-240, -8, 150, 70, '#c4a47c', 0.18, blur=14.0)
    cx_, cv_, Rs = CERCLES
    for i, R in enumerate(Rs): _sillon(S_, _cercle(cx_, cv_, R), 2.6 if i < 2 else 2.0, 0.80)
    for q in range(12):                                                              # rayons et repères du cercle d'entraînement
        a = q * math.pi / 6
        if q % 3 == 0: _sillon(S_, [(cx_ + 84 * math.cos(a), cv_ + 84 * math.sin(a)), (cx_ + 108 * math.cos(a), cv_ + 108 * math.sin(a))], 1.8, 0.72)
        else: S_.ell(cx_ + 96 * math.cos(a), cv_ + 96 * math.sin(a), 2.0, 2.0, '#2a1e14', 0.6)
    S_.ligne(_cercle(cx_, cv_, 128, 120), '#3a2a1c', 9.0, 0.10, blur=3.0)            # anneau usé (on y court en rond)
    r = rng(91)
    for q in range(90):                                                              # traces de pas
        a = r.random() * 6.283; rr = 40 + 110 * r.random(); x, v = cx_ + rr * math.cos(a), cv_ + rr * math.sin(a) * 0.9
        S_.ell(x, v, 2.4, 1.2, '#2c2016', 0.28); S_.ell(x + 3, v + 2.2, 2.4, 1.2, '#2c2016', 0.24)
    for q in range(40):
        x, v = -330 + 260 * r.random(), -60 + 90 * r.random()
        S_.ell(x, v, 2.4, 1.2, '#2c2016', 0.22)
    if dessin:                                                                       # le dessin du Maître : grand cercle + petits cercles
        dx_, dv_, R0, dist, rp, n = DESSIN
        _sillon(S_, _cercle(dx_, dv_, R0), 2.3, 0.95, frais=True)
        for k in range(n):
            a = -math.pi / 2 + k * 2 * math.pi / n
            _sillon(S_, _cercle(dx_ + dist * math.cos(a), dv_ + dist * math.sin(a), rp, 18), 1.5, 0.90, frais=True)
        for q in range(30):                                                          # terre remuée le long du tracé
            a = r.random() * 6.283; rr = R0 + 1.6 + 1.8 * r.random(); S_.ell(dx_ + rr * math.cos(a), dv_ + rr * math.sin(a), 0.8, 0.5, '#d8bc90', 0.25, blur=0.4)
    for q in range(320):                                                             # cailloux
        x, v = X0 + (X1 - X0) * r.random(), V0 + (V1 - V0) * r.random() ** 0.8
        rr = 0.7 + 2.2 * r.random() ** 2
        S_.ell(x + rr * 0.4, v - rr * 0.3, rr * 1.1, rr * 0.7, '#1c1610', 0.35, blur=0.6); S_.ell(x, v, rr, rr * 0.65, ['#c8b498', '#9a8c7a', '#e0d4c0'][q % 3], 0.8)
    if perce:                                                                        # éclats au sol, projetés vers la droite
        for q in range(36):
            x, v = ROCHERS[0]['x'] + 10 + 90 * r.random() ** 0.9, ROCHERS[0]['d'] - 30 + 60 * r.random(); s_ = 0.8 + 2.4 * r.random()
            S_.poly([(x - s_, v), (x + s_ * 0.3, v + s_ * 0.8), (x + s_, v - s_ * 0.2)], ['#8c8478', '#a8a094', '#6a645a'][q % 3], 0.9)
        S_.ell(ROCHERS[0]['x'] + 40, ROCHERS[0]['d'], 46, 18, '#c8b49a', 0.20, blur=8.0)
    if brise:
        for q in range(40):
            x, v = ROCHERS[1]['x'] - 80 + 110 * r.random(), ROCHERS[1]['d'] - 32 + 64 * r.random(); s_ = 0.8 + 2.8 * r.random()
            S_.poly([(x - s_, v), (x + s_ * 0.3, v + s_ * 0.8), (x + s_, v - s_ * 0.2)], ['#8c8478', '#a8a094', '#6a645a'][q % 3], 0.9)
        S_.ell(ROCHERS[1]['x'] - 20, ROCHERS[1]['d'], 50, 20, '#c8b49a', 0.20, blur=8.0)
    for (x, d, w, h, sd) in _ESCARPS: _ombre_sol(sc, S_, x, d - 4, w * 0.9, h, 0.40, 12.0)
    _ombre_sol(sc, S_, PIERRE[0], PIERRE[1] + 18, PIERRE[2], PIERRE[3] + 3, 0.40, 4.0)
    for R in ROCHERS: _ombre_sol(sc, S_, R['x'], R['d'] + 4, R['w'] * 0.9, R['h'], 0.42, 4.0)
    for (x, d, w, h, sd) in PARCOURS: _ombre_sol(sc, S_, x, d + 3, w * 0.9, h, 0.40, 3.5)
    _ombre_sol(sc, S_, CAIRN[0], CAIRN[1] - 2, 36, 30, 0.35, 5.0)
    S_.rect(X0, BORD - 22, X1, V1, (20, 16, 18), 0.30, blur=8.0)                     # le sol s'assombrit avant le bord
    fx_ = smoothstep(X0, X0 + 260.0, Xg) * smoothstep(X1, X1 - 260.0, Xg) * smoothstep(V0, V0 + 160.0, Vg)
    S_.im *= fx_[..., None]                                                          # bords de la trace fondus (aucune couture au sol)
    sc.sol(_terre(), tk=3.0, trace=S_, zones=[(BORD + 5.0, 1e9, _mer(sc), 0.5)])
    # ---- premier plan : herbes floues qui ondulent ; air ; vent ; lumière
    for i, (x, d, w, h) in enumerate(((-1120, -120, 60, 9), (-820, -150, 50, 8), (880, -110, 46, 8), (1180, -160, 60, 9))):
        _touffe(sc, x, d, w, h, 20 + i, 1.9)                                         # touffes floues au premier plan, hors de la zone de jeu
    _air(sc, x=1200.0, y=(4.0, 200.0), n=40, d=(-140.0, 300.0))
    sc.particules('feuilles', 7, 1400, (6, 120), (-80, 260), '#c8a048', 1.2, (1.5, -0.08), 0.85)                 # brins secs emportés par le vent
    sc.particules('volutes', 12, 2600, (36, 170), (520, 1600), nu['clair'], 85.0, (0.7, 0.0), 0.16)             # filets de brume au-delà du bord
    if jour: sc.particules('oiseaux', 4, 4200, (300, 900), (1400, 3000), '#2a2c34', 1.3, (1.1, 0.0), 1.0)     # rapaces au loin
    if lum in ('dore', 'crepuscule'): _rais(sc, 340, gain=0.12)
    sc.info.update(x=X_JEU, reperes=REPERES, murs=[], poussiere=POUSSIERE, sol='terre')
    return sc.fini()


# ================================================================== AIDES DES SCÈNES
def _lum_de(D):
    b = getattr(D, 'bg', None)
    if isinstance(b, dict) and str(b.get('variant', '')).startswith('r2.sommet.'): return decor2.parse(b['variant'])[1]
    return None


def etat(D, etat_):
    """change l'état du sommet SANS animation, en gardant la lumière (et les dégâts, le flou, etc. de D.bg)"""
    if etat_ not in ETATS: raise ValueError(f"état inconnu « {etat_} » (états : {', '.join(ETATS)})")
    lum = _lum_de(D)
    if lum is None: decor2.pose(D, 'sommet', None, etat_); return
    D.bg['variant'] = f'r2.sommet.{lum}.{etat_}'


def impact(D, x, y=0.0, force=0.6, d=0.0, eclats=True, poussiere=True):
    """impact d'entraînement (coup au sol, atterrissage lourd, rocher frappé) : onde dans le décor (herbes couchées, brins
    chassés, poussière soulevée par decor2.choc) + éclats de roche (r_debris 'pierre') + volutes de poussière de terre"""
    force = float(max(0.05, min(1.2, force)))
    decor2.choc(D, x, y, force)
    kw = dict(d=d) if d else {}
    if eclats:
        D.fx('r_debris', 50, 'over', x=x, y=max(1.0, y), n=int(6 + 14 * force), force=2.2 + 4.0 * force, matiere='pierre', taille=1.6 + 2.2 * force, **kw)
    if poussiere:
        D.fx('r_poussiere', 40, 'over', x=x, y=0.0, n=int(8 + 10 * force), taille=6.0 + 6.0 * force, couleur=POUSSIERE, alpha=0.7, **kw)


def brise_rocher(D, k=1, sens=1):
    """le rocher k (1 ou 2) vole en éclats au passage d'un perso (sens +1 : il vient de la gauche) : éclats projetés dans le sens
    du passage, poussière, onde ; le décor passe à l'état « perce » (k = 1 : rocher troué de part en part) ou « brise » (k = 2)"""
    R = ROCHERS[int(k) - 1]
    etat(D, 'perce' if int(k) == 1 and '.brise' not in str(D.bg.get('variant', '')) else 'brise')
    x, y = R['x'], R['h'] * 0.45
    impact(D, x, y, 0.9, d=R['d'])
    kw = dict(d=R['d']) if R['d'] else {}
    D.fx('r_debris', 56, 'over', x=x + sens * R['w'] * 0.3, y=y, n=22, force=6.0, dir=(25.0 if sens > 0 else 155.0), ouverture=110.0, matiere='pierre', taille=3.4, **kw)
    D.fx('r_poussiere', 44, 'over', x=x + sens * 10, y=R['h'] * 0.3, n=16, taille=11.0, couleur=POUSSIERE, dir=(10.0 if sens > 0 else 170.0), ouverture=80.0, alpha=0.75, **kw)


def point_dessin(k=0, u=0.0):
    """position (x, d) de la pointe du bâton qui trace le cercle k (0 = grand cercle, 1..6 = petits) à la fraction u (0..1)"""
    dx_, dv_, R0, dist, rp, n = DESSIN
    if k <= 0: cx, cv, R = dx_, dv_, R0
    else:
        a = -math.pi / 2 + (k - 1) * 2 * math.pi / n; cx, cv, R = dx_ + dist * math.cos(a), dv_ + dist * math.sin(a), rp
    a = -math.pi / 2 + 6.2832 * float(np.clip(u, 0, 1))
    return cx + R * math.cos(a), cv + R * math.sin(a)


def dessine(D, quoi='tout', debut=0, duree=36, duree_petit=9, pause=4):
    """le Maître trace le dessin dans la terre : le sillon s'allonge (effet 'under' persistant, mêmes cercles que l'état
    « dessin », passer à cet état à la coupe suivante). quoi = 'grand' (le grand cercle, en `duree` images), 'petits' (les 6
    petits, l'un après l'autre, `duree_petit` images chacun, `pause` entre deux) ou 'tout' (le grand puis les petits)."""
    dx_, dv_, R0, dist, rp, n = DESSIN
    cer = []; t = 0.0
    if quoi in ('grand', 'tout'):
        cer.append((dx_, dv_, R0, t, t + float(duree))); t += float(duree) + pause * 2
    if quoi in ('petits', 'tout'):
        for k in range(n):
            a = -math.pi / 2 + k * 2 * math.pi / n
            cer.append((dx_ + dist * math.cos(a), dv_ + dist * math.sin(a), rp, t, t + float(duree_petit))); t += float(duree_petit) + pause
    return D.fx('sommet_trait', dur=10 ** 7, layer='under', delay=int(debut), cercles=cer)


def _proj(cam):
    cd = cam.as_dict()
    z = cd['z']; F = z * DCAM; hc = max(0.5, cd['hc'])
    yh = (cd['cy'] - hc) * z
    ro = math.radians(cd.get('roll', 0.0) or 0.0); c, s = math.cos(ro), math.sin(ro)
    ox, oy = W / 2.0 + (cd.get('shx', 0.0) or 0.0), H / 2.0 + (cd.get('shy', 0.0) or 0.0)

    def pt(x, y, d):
        k = F / np.maximum(1e-3, DCAM + np.asarray(d, np.float64))
        dx = (np.asarray(x, np.float64) - cd['cx']) * k; dy = yh + (hc - np.asarray(y, np.float64)) * k
        return ox + c * dx + s * dy, oy - s * dx + c * dy, k
    return pt


def fx_trait(dst, cam, age, dur, seed, p):
    """sillon tracé dans la terre qui s'allonge (assombrit le sol éclairé + lèvre claire) : p['cercles'] = [(x, d, r, t0, t1)]"""
    pt = _proj(cam)
    for (cx, cv, R, t0, t1) in p.get('cercles', ()):
        u = float(np.clip((age - t0) / max(1e-3, t1 - t0), 0, 1))
        if u <= 0: continue
        nn = max(6, int(72 * u * max(0.4, R / 26.0) ** 0.5))
        a = -math.pi / 2 + 6.2832 * u * np.linspace(0, 1, nn + 1)
        X, Y, k = pt(cx + R * np.cos(a), 0.0, cv + R * np.sin(a))
        if np.max(Y) < 0 or np.min(Y) > H or np.max(X) < 0 or np.min(X) > W: continue
        ep = max(1.0, 1.6 * float(np.mean(k)) * 0.5)
        xa, xb = max(0, int(np.min(X) - ep * 3) - 2), min(W, int(np.max(X) + ep * 3) + 3)
        ya, yb = max(0, int(np.min(Y) - ep * 3) - 2), min(H, int(np.max(Y) + ep * 3) + 3)
        if xb - xa < 2 or yb - ya < 2: continue
        P = np.stack([X - xa, Y - ya], 1)
        m = np.zeros((yb - ya, xb - xa), np.uint8); lip = np.zeros_like(m); lip2 = np.zeros_like(m)
        cv2.polylines(m, [np.round(P * 16).astype(np.int32)], False, 255, max(1, int(round(ep))), cv2.LINE_AA, 4)
        cv2.polylines(lip, [np.round((P - [0, ep * 0.75]) * 16).astype(np.int32)], False, 255, max(1, int(round(ep * 0.5))), cv2.LINE_AA, 4)
        cv2.polylines(lip2, [np.round((P + [0, ep * 0.8]) * 16).astype(np.int32)], False, 255, max(1, int(round(ep * 0.4))), cv2.LINE_AA, 4)
        sb = max(0.6, ep * 0.32)                                                     # bords doux (terre creusée, pas un trait)
        mf = cv2.GaussianBlur(m.astype(F32) / 255.0, (0, 0), sb)[..., None]
        lf = cv2.GaussianBlur(lip.astype(F32) / 255.0, (0, 0), sb)[..., None] * (1 - mf)
        lf2 = cv2.GaussianBlur(lip2.astype(F32) / 255.0, (0, 0), sb)[..., None] * (1 - mf)
        roi = dst[ya:yb, xa:xb].astype(F32)
        roi = roi * (1 - 0.50 * mf) * (1 + 0.20 * lf + 0.10 * lf2)
        dst[ya:yb, xa:xb] = np.clip(roi + 0.5, 0, 255).astype(np.uint8)


_fx.FX.update(sommet_trait=fx_trait)
