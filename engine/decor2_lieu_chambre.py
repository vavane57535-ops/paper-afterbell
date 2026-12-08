"""Lieu « chambre » du film 2 : la MAISON D'EVAN EN COUPE LATÉRALE (s01 : réveil, appel, miroir, horloge, sprint, sortie par la
fenêtre ; s41 : le lit la nuit, l'écran du téléphone qui éclaire la chambre, le téléphone jeté par la fenêtre).

De gauche à droite (x, unités monde ; perso debout ≈ 33 ; sol y = 0 ; plafond y = 130) :
  chambre      x -800..-186  mur du fond d = 60  : commode + console de jeu, guitare, pouf, bureau + PC, table de nuit + lampe + TÉLÉPHONE, LIT défait (couverture qui pend
                                                 jusqu'au sol), FENÊTRE au-dessus du lit (rideaux au vent), armoire, panier à linge
  cloison A    x -179        passage ouvert (y 0..84) de la coupe à d = 30, porte ouverte côté chambre
  salle de bain x -172..128  mur du fond d = 54  : porte-serviettes, LAVABO + MIROIR, HORLOGE murale bien visible (11 h 50),
                                                 baignoire + rideau de douche, petite fenêtre dépolie
  cloison B    x 135         passage ouvert, porte ouverte côté couloir
  couloir      x 142..500    mur du fond d = 110 : console + cadres photo, escalier vu de profil, veilleuse
  entrée       x 500..1000   mur du fond d = 110 : meuble à clés + miroir, range-chaussures, PORTE D'ENTRÉE (x 680..722) ET, JUSTE À
                                                 CÔTÉ, une FENÊTRE basse (x 736..806, appui y = 24) — le gag de s01 —, portemanteau,
                                                 grande plante
Les cloisons et les murs d'extrémité sont des murs perpendiculaires au fond, faits de tranches face caméra (vraie parallaxe) ;
leur bord avant (d = -14, la « coupe ») passe DEVANT les persos : seul le linteau des passages est au-dessus d'eux.
Lumières : matin (soleil rasant par les fenêtres, rais de lumière, poussière dorée qui flotte) ; nuit (nuit bleutée, lune, réverbère
orange par la fenêtre de l'entrée, veilleuse ; l'écran du téléphone éclaire la chambre). États : normal (téléphone posé, éteint),
sonne (téléphone posé, écran allumé qui pulse), en_main (pas de téléphone sur la table de nuit ; la nuit, son écran éclaire
l'oreiller : Evan le tient, couché). Tout est peint par le code."""
import math
import numpy as np
from .decor2_lieux import lieu, _eclaire, _txt, _halo, _arbres, _sol_bruit, _chaise
from . import decor2_mat as M
from .decor2 import Sc
from .decor2_mat import col, F32, Toile
from .gfx import rng

HC = 130.0                                     # plafond
DCOUPE = -14.0                                 # bord avant (coupe) des murs perpendiculaires au fond
PORTE_H = 84.0                                 # hauteur des passages / portes
D_PASS = 30.0                                  # les passages des cloisons vont de la coupe à d = 30
XG, XD, EP = -800.0, 1000.0, 16.0              # faces intérieures des murs d'extrémité, épaisseur
CA, CB, EPC = -179.0, 135.0, 14.0              # cloisons (centre, épaisseur)
DW = dict(chambre=60.0, sdb=54.0, couloir=110.0)
PIECES = dict(chambre=(XG, CA - EPC / 2), sdb=(CA + EPC / 2, CB - EPC / 2), couloir=(CB + EPC / 2, 500.0), entree=(500.0, XD))
LIT = (-494.0, -382.0); LIT_Y = 24.0; OREILLER = -470.0
TABLE_NUIT = (-526.0, -498.0); TEL = (-503.0, 27.0)
FEN_CH = (-470.0, -370.0, 40.0, 104.0)
LAVABO = (-112.0, -64.0); MIROIR = (-106.0, -70.0, 38.0, 76.0); HORLOGE = (-40.0, 60.0, 11.0)
BAIGNOIRE = (8.0, 120.0); FEN_SDB = (52.0, 100.0, 84.0, 112.0)
ESCALIER = (270.0, 430.0)
PORTE_E = (680.0, 722.0, 86.0); FEN_E = (736.0, 806.0, 24.0, 102.0)
HEURE = (11, 50, 12)                           # l'heure de l'horloge de la salle de bain (h, min, s)

INFO = dict(
    x=(-780.0, 985.0), sol='dur', plafond=HC, coupe=DCOUPE,
    murs=[(XG - EP, CA, DW['chambre'], HC), (CA, CB, DW['sdb'], HC), (CB, XD + EP, DW['couloir'], HC)],
    profondeurs=dict(DW),
    reperes=dict(
        pieces={k: (float(a), float(b)) for k, (a, b) in PIECES.items()},
        lit=LIT, lit_y=LIT_Y, lit_d=(10.0, 56.0), oreiller=OREILLER, pied_du_lit=-390.0, couverture_au_sol=(-420.0, -362.0),
        table_de_nuit=TABLE_NUIT, telephone=TEL, telephone_d=34.0,
        couche=dict(x=-452.0, y=LIT_Y - 2.0, d=30.0),        # perso couché dans le lit (entre le fond d = 52 et la couette devant d = 10)
        chute_du_lit=dict(x=-440.0, y=0.0, d=0.0),           # où il atterrit en tombant du lit (devant le lit, sur le parquet)
        fenetre_chambre=dict(x=(FEN_CH[0], FEN_CH[1]), y=(FEN_CH[2], FEN_CH[3]), d=DW['chambre'], traverse=81.0,
                             vitre_basse=(-445.0, 60.0)),   # degat(D, -445, 'vitre', y=60) : le carreau bas gauche éclate (s41, téléphone jeté)
        commode=-758.0, guitare=-709.0, bureau=-615.0, armoire=-320.0, porte_chambre=CA,
        lavabo=(LAVABO[0] + LAVABO[1]) / 2, miroir=dict(x=(MIROIR[0], MIROIR[1]), y=(MIROIR[2], MIROIR[3]), d=DW['sdb'] - 0.5),
        horloge=dict(x=HORLOGE[0], y=HORLOGE[1], r=HORLOGE[2], d=DW['sdb'] - 0.6, heure='11:50'),
        baignoire=BAIGNOIRE, porte_sdb=CB,
        escalier=ESCALIER, console=200.0, veilleuse=250.0,
        porte_entree=dict(x=(PORTE_E[0], PORTE_E[1]), centre=(PORTE_E[0] + PORTE_E[1]) / 2, h=PORTE_E[2], d=DW['couloir']),
        fenetre_entree=dict(x=(FEN_E[0], FEN_E[1]), centre=(FEN_E[0] + FEN_E[1]) / 2, y=(FEN_E[2], FEN_E[3]), d=DW['couloir']),
        chaussures=629.0, portemanteau=870.0, plante=968.0,
        traversee=(-460.0, 860.0),
        cameras=dict(lit_large=dict(cx=-450, cy=56, z=4.2, hc=44), miroir=dict(cx=-60, cy=40, z=7.0, hc=34),
                     horloge_gros_plan=dict(cx=-40, cy=60, z=24.0, hc=60, dof=2.0), entree=dict(cx=730, cy=56, z=4.4, hc=44),
                     cx_conseille=(-560.0, 770.0)),   # à z ≈ 4, centre caméra dans cet intervalle : on ne voit pas le dehors de la coupe
    ),
)


# ------------------------------------------------------------------ outils
def _tranches(sc, x0, x1, d0, d1, haut, peint, n=None, k=2.0, flou=1.0):
    """objet PERPENDICULAIRE au plan de l'image (cloison, mur d'extrémité, montant de lit) : n tranches face caméra de d0 à d1,
    réparties régulièrement en 1/(300 + d) (même pas à l'écran). peint(T, i, d, n) peint la tranche i ; la caméra ne voit
    d'une tranche que son bord du côté de la face qu'elle regarde (moitié gauche = face gauche, moitié droite = face droite)."""
    n = n or max(8, int((d1 - d0) / 2.2))
    u0, u1 = 1.0 / (300.0 + d0), 1.0 / (300.0 + d1)
    for i in range(n):
        d = 1.0 / (u0 + (u1 - u0) * i / (n - 1)) - 300.0
        T = Toile(x0, x1, 0, haut, k)
        if peint(T, i, d, n) is False: continue
        sc.carte(T, d=d, flou=flou)


def _faces(sc):
    """facteurs d'éclairage (face gauche, face droite) des murs perpendiculaires selon la lumière clé"""
    lx = sc.lum['L'][0]
    return (0.66, 0.92) if lx > 0.15 else (0.92, 0.66) if lx < -0.15 else (0.8, 0.8)


def _mur_perp(sc, xc, ep, d1, g, dr, passage=None, coupe='#76675c'):
    """cloison / mur d'extrémité en x = xc : g, dr = (mur, plinthe, (y_haut, soubassement) | None) pour la face gauche / droite ;
    passage = d_fond : porte ouverte de la coupe à d_fond (le linteau seul reste) ; la tranche avant (coupe) est sombre."""
    fg, fd = _faces(sc)
    x0, x1 = xc - ep / 2, xc + ep / 2
    chambranle = '#efeae0'

    def peint(T, i, d, n):
        if i == 0:                                                        # la coupe : section du mur (poché)
            T.rect(x0, 0, x1, HC, coupe); T.rect(x0, 0, x0 + 0.8, HC, '#a0928a', 0.6); T.rect(x1 - 0.8, 0, x1, HC, '#a0928a', 0.6)
            T.im[..., :3] *= np.asarray(sc.mur(0.8), F32)
        else:
            for (a, b, face) in ((x0, xc, g), (xc, x1, dr)):
                T.rect(a, 0, b, HC, face[0])
                if face[2]: T.rect(a, 7, b, face[2][0], face[2][1]); T.rect(a, face[2][0] - 1.2, b, face[2][0], '#ffffff', 0.35)
                T.rect(a, 0, b, 7, face[1])
            T.degrade(x0, 0, x1, 30, 0.80, 1.0)                             # occlusion au pied
            mid = int(round((xc - T.x0) * T.k))                                # face gauche / face droite : éclairage uniforme
            T.im[:, :mid, :3] *= np.asarray(sc.mur(fg), F32); T.im[:, mid:, :3] *= np.asarray(sc.mur(fd), F32)
            ao = 1.0 - 0.32 * math.exp(-(d1 - d) / 9.0) - 0.10 * math.exp(-(d - DCOUPE) / 6.0)   # coin sombre contre le fond
            T.im[..., :3] *= ao
        if passage is not None and d < passage - 0.01:                      # passage : seul le linteau reste
            T.trou(x0, 0, x1, PORTE_H)
            T.rect(x0, PORTE_H, x1, PORTE_H + 2.6, chambranle)                 # sous-face du linteau (éclairée comme le reste, bords compris)
            T.im[max(0, T.h - int((PORTE_H + 2.6) * T.k) - 1):T.h - int(PORTE_H * T.k) + 2, :, :3] *= np.asarray(sc.mur(0.75), F32)
        elif passage is not None and i > 0 and abs(d - passage) < 4.5:      # montant de la porte (vu de face par le passage)
            T.rect(x0, 0, x1, PORTE_H + 2.6, chambranle); T.rect(x0, 0, x1, 7, '#d8d0c2')
            T.im[max(0, T.h - int((PORTE_H + 2.6) * T.k) - 1):, :, :3] *= np.asarray(sc.mur(0.82), F32)
        top = int(5 * T.k)                                                   # haut adouci (raccord au plafond sans marches)
        T.im[:top] *= np.linspace(0.0, 1.0, top, dtype=F32)[:, None, None]

    _tranches(sc, x0, x1, DCOUPE, d1, HC, peint)


def _porte_ouverte(sc, x_charniere, sens, d, couleur='#f2eee6'):
    """battant de porte ouvert à 90° contre l'intérieur d'une pièce : face caméra, de la charnière vers sens (+1 / -1)"""
    a, b = (x_charniere, x_charniere + 40 * sens) if sens > 0 else (x_charniere - 40, x_charniere)
    T = Toile(min(a, b) - 1, max(a, b) + 1, 0, PORTE_H + 1, 3.0)
    T.rect(min(a, b), 0.5, max(a, b), PORTE_H - 0.5, couleur)
    for (y0, y1) in ((8, 38), (44, 78)):                                    # panneaux moulurés
        T.rect(min(a, b) + 6, y0, max(a, b) - 6, y1, '#000000', 0.10); T.rect(min(a, b) + 6.8, y0 + 0.8, max(a, b) - 6.8, y1 - 0.8, couleur)
        T.rect(min(a, b) + 6.8, y1 - 1.6, max(a, b) - 6.8, y1 - 0.8, '#ffffff', 0.35)
    xp = b - 4 * sens if sens > 0 else a + 4
    T.rect(xp - 1.4, 40, xp + 1.4, 43, '#b89a5a'); T.ell(xp, 41.5, 1.6, 1.6, '#d8c080')                    # poignée
    for yy in (12, 70): T.rect(x_charniere - 1 if sens > 0 else x_charniere - 1, yy, x_charniere + 1, yy + 6, '#9a9488')
    T.degrade(min(a, b), 0, max(a, b), PORTE_H, 0.84, 1.02)
    _eclaire(sc, T, 0.80, 0.86, 1.02, 0.06)
    sc.carte(T, d=d, flou=1.2)


def _faisceau(sc, x0, x1, y0, y1, dw, dirx, diry, c, gain, n=9, dmin=-40.0, barres=(), traverses=(), poussiere=0, seed=1, puls=0.10):
    """RAI DE LUMIÈRE entrant par une fenêtre (x0..x1, y0..y1) du mur à la profondeur dw : n coupes additives du volume ; à la
    profondeur d la fenêtre est décalée de (dw - d)·(-dirx, -diry). barres / traverses : ombres des croisillons.
    poussiere : grains qui flottent dans le rai (petites lueurs qui montent et descendent lentement)."""
    cc = col(c)
    r = rng(seed)
    for i in range(n):
        d = dw - 3 - (dw - 3 - dmin) * (i + 0.5) / n
        L = dw - d
        sx, sy = -L * dirx, -L * diry
        a0, a1, b0, b1 = x0 + sx, x1 + sx, y0 + sy, y1 + sy
        if b1 <= 2: continue
        b0c = max(b0, 0.0)
        T = Toile(a0 - 12, a1 + 12, b0c, b1 + 12, 0.5)
        T.rect(a0, b0c, a1, b1, cc, 1.0, blur=2.6)
        for bx in barres: T.rect(bx + sx - 1.5, b0c, bx + sx + 1.5, b1, (0, 0, 0), 0.75, blur=1.0)
        for by in traverses: T.rect(a0, by + sy - 1.5, a1, by + sy + 1.5, (0, 0, 0), 0.75, blur=1.0)
        T.degrade(a0 - 12, b0c, a1 + 12, b1 + 12, 0.55, 1.0)
        t = (i + 0.5) / n                                                        # faible contre la vitre (pas d'éblouissement), plein au milieu
        k = gain * min(1.0, 0.2 + 2.4 * t) * (1.0 - 0.45 * t) / n
        T.im[..., :3] *= k; T.im[..., 3] = 1
        sc.carte(T, d=d, add=True, brume=False, puls=(1.0, puls, 0.011, i * 0.4))
    for q in range(poussiere):                                                 # grains de poussière dans le rai
        d = dmin + (dw - 6 - dmin) * r.random()
        L = dw - d
        x = x0 + (x1 - x0) * r.random() - L * dirx; y = y0 + (y1 - y0) * r.random() - L * diry
        if y < 3: continue
        _halo(sc, x, y, d, 0.75 + 0.5 * r.random(), c, 1.0, puls=(0.55, 0.45, 0.02 + 0.04 * r.random(), r.random() * 6.28),
              flotte=(1.5 + 3.5 * r.random(), 260 + 260 * r.random(), r.random() * 6.28))


def _tache(S_, x0, x1, y0, y1, dw, dirx, diry, c, a, barres=(), traverses=(), blur=2.0):
    """tache de lumière d'une fenêtre sur la trace du sol (x, profondeur) : là où les rayons touchent y = 0"""
    rx = dirx / diry

    def P(x, y): return (x - y * rx, dw - y / diry)
    pts = [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]
    S_.poly(pts, c, a, blur=blur)
    for bx in barres: S_.poly([P(bx - 1.6, y0), P(bx + 1.6, y0), P(bx + 1.6, y1), P(bx - 1.6, y1)], (0, 0, 0), a * 0.55, blur=1.0)
    for by in traverses:
        S_.poly([P(x0, by - 1.6), P(x1, by - 1.6), P(x1, by + 1.6), P(x0, by + 1.6)], (0, 0, 0), a * 0.55, blur=1.0)


def _horloge(sc, x, y, d, R=11.0, nuit=False):
    """horloge murale peinte en haute définition (gros plan possible) : 11 h 50"""
    k = 14.0
    T = Toile(-R - 3, R + 3, -R - 3, R + 3, k)
    T.ell(-0.7, -0.9, R + 0.9, R + 0.9, '#000000', 0.30, blur=0.9)                    # ombre portée sur le mur
    T.ell(0, 0, R, R, '#2b2a2e'); T.ell(0, 0, R - 0.15, R - 0.15, '#4a4850'); T.ell(0, 0, R - 0.9, R - 0.9, '#1d1c20')
    T.ell(0, 0, R - 1.3, R - 1.3, '#f7f3ea')
    T.degrade(-R, -R, R, R, 0.93, 1.03)
    for m in range(60):                                                          # graduations
        a = m / 60 * 6.2832; s, c_ = math.sin(a), math.cos(a)
        l0, w = (R - 3.1, 0.55) if m % 5 == 0 else (R - 2.1, 0.18)
        T.ligne([(s * l0, c_ * l0), (s * (R - 1.6), c_ * (R - 1.6))], '#16161a', w)
    for h_ in range(1, 13):                                                      # chiffres
        a = h_ / 12 * 6.2832; rr = R - 4.6
        _txt(T, str(h_), math.sin(a) * rr, math.cos(a) * rr - 0.95, 1.9, '#1a1a20', 1.0, 'Montserrat-Black.ttf')
    hh, mm, ss = HEURE
    ah = ((hh % 12) + mm / 60) / 12 * 6.2832; am = mm / 60 * 6.2832; as_ = ss / 60 * 6.2832

    def aiguille(a, l, w, c, queue=1.2):
        s, c_ = math.sin(a), math.cos(a)
        T.poly([(-s * queue - c_ * w * 0.5, -c_ * queue + s * w * 0.5), (-s * queue + c_ * w * 0.5, -c_ * queue - s * w * 0.5),
                (s * l + c_ * w * 0.18, c_ * l - s * w * 0.18), (s * l - c_ * w * 0.18, c_ * l + s * w * 0.18)], c)
    for a, l, w in ((ah, R * 0.52, 1.25), (am, R * 0.78, 0.85)):                 # ombre des aiguilles
        s, c_ = math.sin(a), math.cos(a)
        T.poly([(-s * 1.2 + 0.25 - c_ * w * 0.5, -c_ * 1.2 - 0.35 + s * w * 0.5), (-s * 1.2 + 0.25 + c_ * w * 0.5, -c_ * 1.2 - 0.35 - s * w * 0.5),
                (s * l + 0.25, c_ * l - 0.35)], '#000000', 0.18, blur=0.25)
    aiguille(ah, R * 0.52, 1.25, '#121216'); aiguille(am, R * 0.78, 0.85, '#121216'); aiguille(as_, R * 0.84, 0.28, '#d0281e', 2.4)
    T.ell(0, 0, 0.9, 0.9, '#121216'); T.ell(0, 0, 0.45, 0.45, '#d0281e')
    _eclaire(sc, T, 0.9, 0.97, 1.02, 0.04)
    T.poly([(-R * 0.75, R * 0.1), (-R * 0.35, R * 0.72), (-R * 0.15, R * 0.62), (-R * 0.6, R * 0.0)], '#ffffff', 0.10 if not nuit else 0.05)   # reflet du verre
    sc.carte(T, x - R - 3, y - R - 3, d, flou=0.6)


def _rideau(sc, x0, x1, y0, y1, d, c, vent, plis=7, seed=1):
    """rideau suspendu (bas qui bouge au vent, réagit aux chocs)"""
    T = Toile(x0 - 2, x1 + 2, y0, y1, 3.0)
    w = x1 - x0
    pts = [(x0, y1)] + [(x0 + w * q / 12 + 1.2 * math.sin(q * 1.9 + seed), y0 + 1.0 * math.sin(q * 2.3)) for q in range(13)] + [(x1, y1)]
    T.poly(pts, c)
    for q in range(plis):                                                      # plis : creux sombres, crêtes claires
        xx = x0 + w * (q + 0.5) / plis
        T.rect(xx - w / plis * 0.22, y0, xx + w / plis * 0.05, y1, '#000000', 0.22, 'atop', 0.8)
        T.rect(xx + w / plis * 0.12, y0, xx + w / plis * 0.28, y1, '#ffffff', 0.12, 'atop', 0.6)
    T.rect(x0, y1 - 3, x1, y1, '#000000', 0.18, 'atop')
    _eclaire(sc, T, 0.86, 0.80, 1.04, 0.05)
    sc.carte(T, d=d, vent=vent, inv=True, flou=1.2)


# ------------------------------------------------------------------ dehors (vu par les fenêtres)
def _ciel_toile(T, lm, nuit, r, lune=None, soleil=None):
    zen, mid, hor = col(lm['zen']), col(lm['mid']), col(lm['hor'])
    v = np.linspace(1, 0, T.h, dtype=F32)[:, None, None]
    T.im[..., :3] = np.where(v > 0.4, mid + (zen - mid) * ((v - 0.4) / 0.6), hor + (mid - hor) * (v / 0.4)); T.im[..., 3] = 1
    if nuit:
        for _ in range(int(T.w * T.h / 900)):
            x = T.x0 + (T.x1 - T.x0) * r.random(); y = T.y0 + (T.y1 - T.y0) * (0.25 + 0.75 * r.random())
            T.ell(x, y, 0.5 + 0.7 * r.random() ** 3, 0.5 + 0.7 * r.random() ** 3, '#e8ecff', 0.4 + 0.6 * r.random())
        if lune:
            lx, ly, lr = lune
            T.lueur(lx, ly, lr * 6, lr * 6, '#5a6aa8', 0.6, libre=True)
            T.ell(lx, ly, lr, lr, '#e8ecf8'); T.ell(lx + lr * 0.3, ly + lr * 0.2, lr * 0.25, lr * 0.22, '#c4cadc', 0.7)
            T.ell(lx - lr * 0.35, ly - lr * 0.3, lr * 0.18, lr * 0.16, '#c4cadc', 0.6)
    else:
        if soleil: T.lueur(soleil[0], soleil[1], soleil[2], soleil[2] * 0.8, lm['sol']['c'], 0.45, libre=True)
        for q in range(7):                                                         # nuages doux
            cx, cy = T.x0 + (T.x1 - T.x0) * r.random(), T.y0 + (T.y1 - T.y0) * (0.55 + 0.4 * r.random()); w = 30 + 50 * r.random()
            for e in range(6): T.ell(cx + (r.random() - 0.5) * w, cy + (r.random() - 0.3) * w * 0.18, w * (0.2 + 0.2 * r.random()), w * 0.10, '#ffffff', 0.35, blur=3.0)


def _dehors_jardin(sc, nuit, lm):
    """derrière la fenêtre de la chambre : jardin (gazon, palissade, massifs), arbres qui bougent, maison voisine, ciel"""
    r = rng(41)
    F = Toile(-860, -80, 0, 200, 0.7)                                           # lointain (d = 450) borné en hauteur
    _ciel_toile(F, lm, nuit, r, lune=(-400, 132, 9) if nuit else None, soleil=None if nuit else (-150, 120, 220))
    for q in range(26):                                                         # rideau d'arbres au loin
        x = -860 + 32 * q + 10 * r.random(); h = 50 + 30 * r.random()
        F.ell(x, h * 0.55, 22 + 10 * r.random(), h * 0.55, '#3c5a3a', 1.0)
    F.rect(-860, 0, -80, 22, '#3c5a3a')
    F.rect(-700, 0, -560, 70, '#d8c8b0'); F.poly([(-712, 70), (-548, 70), (-630, 112)], '#8a4a3a')            # maison voisine
    for xx in (-680, -620): F.rect(xx, 30, xx + 22, 54, '#ffd08a' if (nuit and xx == -680) else '#6a88a8', 0.9)
    F.brume(lm['brume'], 0.25 if not nuit else 0.15)
    sc.carte(F, d=450, brume=False, flou=0.8)
    _arbres(sc, [-640, -430, -250], 255, h=118, vent=1.1, seed=7, dj=8.0)
    N = Toile(-900, -100, 0, 60, 1.2)                                            # proche (d = 140) : gazon, palissade, massifs
    N.rect(-900, 0, -100, 9, '#4f7a34')
    bois = M.matiere('bois', 512, teinte='#a07850', lames=1)
    N.rect(-900, 30, -100, 33, '#7a5a3a'); N.rect(-900, 12, -100, 15, '#7a5a3a')
    for q in range(-900, -100, 9):
        N.mat(q, 0, q + 7.4, 44, bois, ech=1.2); N.poly([(q, 44), (q + 7.4, 44), (q + 3.7, 47)], col('#a07850'))
        N.rect(q, 0, q + 1.2, 44, '#000000', 0.2)
    for q in range(16):
        x = -900 + 52 * q + 20 * r.random(); w = 18 + 14 * r.random()
        N.ell(x, 8, w, 10 + 8 * r.random(), ['#3e6a2e', '#4f7f36', '#365e2a'][q % 3]); N.ell(x - w * 0.3, 14, w * 0.4, 5, '#7aa04a', 0.6)
        for f in range(4): N.ell(x + (r.random() - 0.5) * w, 6 + 10 * r.random(), 1.4, 1.4, ['#f0d040', '#f07a8a', '#ffffff'][f % 3])
    _eclaire(sc, N, 0.9, 0.80, 1.04, 0.08)
    sc.carte(N, d=140, flou=0.8)


def _dehors_rue(sc, nuit, lm):
    """devant l'entrée : jardinet (haie basse, boîte aux lettres), trottoir, rue, maisons d'en face, arbres, ciel ; réverbère"""
    r = rng(57)
    F = Toile(340, 1660, 0, 206, 0.6)                                           # lointain (d = 600)
    _ciel_toile(F, lm, nuit, r, soleil=None if nuit else (1450, 150, 220))
    F.rect(340, 0, 1660, 9, '#4a4c52'); F.rect(340, 9, 1660, 14, '#b8b2a8'); F.rect(340, 8.5, 1660, 9.5, '#d8d4cc')
    x = 360.0; q = 0
    while x < 1640:                                                             # maisons d'en face
        w = 120 + 60 * r.random(); h = 70 + 40 * r.random()
        mur = _enduit(['#e2d6c0', '#d8c0a8', '#c8d0d0', '#e8dcc8'][q % 4], seed=41 + q, var=0.06)
        M.facade(F, x, x + w, 14, 14 + h, mur, etages=2, trav=14.0, fen=(13.0, 17.0), allege=9.0, L=lm['L'], lum=lm, seed=q + 3,
                 corniche=3.0, porte=(x + w * 0.5, 14.0, 26.0), allume=lm.get('allume', 0.0) if nuit else 0.0)
        F.poly([(x - 6, 14 + h), (x + w + 6, 14 + h), (x + w * 0.5, 14 + h + 34 + 10 * r.random())], ['#7a3a2e', '#5a4a4a', '#8a5a40'][q % 3])
        x += w + 26 + 30 * r.random(); q += 1
    F.rect(810, 14, 813, 128, '#2a2c32'); F.rect(806, 124, 826, 129, '#2a2c32')            # réverbère
    if nuit: F.rect(810, 120, 824, 124, '#ffcf8a')
    F.brume(lm['brume'], 0.22 if not nuit else 0.12)
    if not nuit: F.im[..., :3] *= 0.86                                         # pas d'éblouissement par la fenêtre de l'entrée
    sc.carte(F, d=600, brume=False, flou=0.8)
    if nuit:
        _halo(sc, 817, 121, 596, 26, '#ffb35a', 0.9, puls=(1.0, 0.04, 0.5, 0.0), flick=0.05, choc_flick=True)
        _halo(sc, 817, 60, 595, 70, '#ff9a3a', 0.25, puls=(1.0, 0.03, 0.5, 0.0), rx=90)
    _arbres(sc, [610, 930, 1180], 330, h=128, vent=1.0, seed=12, dj=8.0)
    N = Toile(400, 1300, 0, 52, 1.0)                                             # proche (d = 200)
    N.rect(400, 0, 1300, 7, '#5a8a3a'); N.rect(640, 0, 760, 7, '#b0a898')
    for q in range(26):
        x = 400 + 36 * q + 10 * r.random(); N.ell(x, 12, 22 + 6 * r.random(), 16 + 6 * r.random(), ['#2f5a28', '#3a6a2e'][q % 2])
    N.rect(780, 0, 783, 36, '#3a3a40'); N.rect(772, 34, 792, 46, '#c83a2e'); N.rect(772, 44, 792, 46, '#e85a4a')     # boîte aux lettres
    _eclaire(sc, N, 0.9, 0.80, 1.04, 0.08)
    sc.carte(N, d=200, flou=0.8)


# ------------------------------------------------------------------ meubles
def _coin_gauche(sc, nuit):
    """à gauche du bureau : commode + console de jeu + enceinte, guitare sur son pied, pouf"""
    T = Toile(-794, -722, 0, 56, 3.0)                                            # commode (d = 36)
    T.mat(-790, 2, -726, 36, _enduit('#ece4d4', seed=37, var=0.02), ech=2.0)
    T.rect(-791, 35, -725, 38, '#d8ccb6'); T.rect(-791, 37.2, -725, 38, '#ffffff', 0.35)
    T.rect(-788, 0, -785, 2, '#6a5a48'); T.rect(-731, 0, -728, 2, '#6a5a48')
    for (y0_, y1_) in ((4, 13), (14, 24), (25, 34)):
        T.rect(-788, y0_, -728, y1_, '#000000', 0.10); T.rect(-787.2, y0_ + 0.8, -728.8, y1_ - 0.8, '#ece4d4')
        T.rect(-762, (y0_ + y1_) / 2 - 0.6, -754, (y0_ + y1_) / 2 + 0.6, '#a89878')
    T.rect(-784, 38, -762, 42, '#e8e8ec'); T.rect(-784, 41.2, -762, 42, '#ffffff', 0.5)                       # console de jeu
    T.ell(-756, 39.2, 3.2, 1.4, '#2a2c34'); T.ell(-748, 39.2, 3.2, 1.4, '#c83a3a')                              # manettes
    T.rect(-740, 38, -731, 52, '#2a2c32'); T.ell(-735.5, 42.5, 3, 3, '#16181c'); T.ell(-735.5, 48.5, 1.6, 1.6, '#16181c')   # enceinte
    _eclaire(sc, T, 0.86, 0.82, 1.02, 0.06)
    T.rect(-767, 39.4, -765, 40.4, '#3a8af0')                                                                 # voyant (allumé)
    sc.carte(T, d=36, flou=1.2)
    G = Toile(-722, -696, 0, 64, 3.0)                                            # guitare sur son pied (d = 30)
    G.ligne([(-716, 0), (-709, 20)], '#2a2a2e', 0.8); G.ligne([(-702, 0), (-709, 20)], '#2a2a2e', 0.8)
    G.ell(-709, 14, 6.6, 7.0, '#c8442e'); G.ell(-709, 25, 5.0, 5.2, '#c8442e'); G.ell(-709, 17.5, 2.0, 2.0, '#1c1c20')
    G.ell(-710.5, 12, 3.0, 3.6, '#ffffff', 0.12, blur=0.8)
    G.rect(-710, 28, -708, 56, '#5a3a24'); G.rect(-711, 55, -707, 61, '#3a2a1c'); G.rect(-711.4, 8.4, -706.6, 9.4, '#1c1c20')
    for q in range(3): G.rect(-709.6 + q * 0.5, 9.4, -709.4 + q * 0.5, 56, '#e8e4dc', 0.6)
    _eclaire(sc, G, 0.86, 0.82, 1.03, 0.06)
    sc.carte(G, d=30, flou=1.1)
    Po = Toile(-792, -738, 0, 22, 3.0)                                           # pouf (d = 14)
    Po.ell(-765, 8.5, 21, 9.5, '#2f8a7a'); Po.ell(-770, 12.5, 12, 5, '#5ab8a6', 0.55, blur=1.5); Po.ell(-765, 1.0, 20, 2.0, '#000000', 0.25, blur=1.0)
    _eclaire(sc, Po, 0.88, 0.80, 1.04, 0.06)
    sc.carte(Po, d=14, flou=0.9)


def _bureau(sc, nuit):
    T = Toile(-666, -566, 0, 70, 3.0)
    bois = M.matiere('bois', 512, teinte='#c8a274', lames=2)
    T.mat(-664, 27, -568, 31, bois, ech=3.0); T.rect(-664, 27, -568, 27.8, '#000000', 0.3)
    T.rect(-662, 0, -658, 27, '#8a6a48'); T.mat(-612, 0, -570, 27, bois, ech=3.0)                                  # pied + caisson
    for yy in (2, 10, 18): T.rect(-610, yy, -572, yy + 7, '#000000', 0.12); T.rect(-594, yy + 3, -588, yy + 4, '#d8d0c0')
    T.rect(-650, 31, -646, 37, '#2a2c32'); T.rect(-654, 31, -642, 32, '#2a2c32')                                # écran (pied)
    T.rect(-668 + 4, 37, -626, 62, '#16181e'); T.rect(-662, 39, -628, 60, '#0c0e12')
    T.rect(-640, 31.2, -600, 32.6, '#2a2c32'); T.rect(-598, 31, -592, 37, '#e8e2d8'); T.rect(-598, 36, -592, 37, '#5a3a2a')  # clavier, mug
    T.rect(-586, 31, -572, 33, '#1e2028')                                                                     # casque posé
    T.ell(-579, 37, 6, 5, '#1e2028')
    _eclaire(sc, T, 0.85, 0.80, 1.02, 0.06)
    if not nuit: T.rect(-662, 39, -628, 60, '#3a4a5e', 0.25); T.poly([(-660, 60), (-650, 60), (-640, 39), (-650, 39)], '#ffffff', 0.06)
    sc.carte(T, d=32, flou=1.2)
    P = Toile(-654, -634, 0, 30, 3.0)                                                                         # tour du PC (sous le bureau)
    P.rect(-652, 0, -636, 25, '#1c1e24'); P.rect(-650, 2, -648, 23, '#2a2e36')
    _eclaire(sc, P, 0.8, 0.8, 1.0, 0)
    P.rect(-638, 3, -637, 22, '#7a5aff', 0.9 if nuit else 0.5)
    sc.carte(P, d=36, flou=1.2)
    C = Toile(-630, -590, 0, 50, 3.0); _chaise(C, -610, 0, True, '#2a3a6a', 0.95); C.im[..., :3] *= sc.mur(0.85); sc.carte(C, d=16, flou=1.0)
    _halo(sc, -637.5, 13, 35, 9, '#7a5aff', 0.55 if nuit else 0.25, puls=(0.8, 0.2, 0.03, 0.0), choc_flick=True)


def _table_nuit(sc, etat, nuit):
    x0, x1 = TABLE_NUIT
    T = Toile(x0 - 2, x1 + 2, 0, 52, 6.0)
    bois = M.matiere('bois', 512, teinte='#b8875a', lames=2)
    T.mat(x0, 2, x1, 24, bois, ech=6.0); T.rect(x0 - 1, 23.4, x1 + 1, 26, '#a87a50'); T.rect(x0 - 1, 25.3, x1 + 1, 26, '#ffffff', 0.18)
    T.rect(x0 + 1, 0, x0 + 3, 2, '#5a4030'); T.rect(x1 - 3, 0, x1 - 1, 2, '#5a4030')
    T.rect(x0 + 2, 13, x1 - 2, 22, '#000000', 0.12); T.rect(x0 + 2.6, 13.6, x1 - 2.6, 21.4, '#c09060'); T.ell((x0 + x1) / 2, 17.5, 1.1, 1.1, '#e0c890')
    T.rect(x0 + 2, 3, x1 - 2, 12, '#000000', 0.12)
    lx = x0 + 7                                                                 # lampe de chevet (éteinte)
    T.ell(lx, 27.4, 3.6, 1.4, '#d8d0c0'); T.rect(lx - 0.6, 27, lx + 0.6, 38, '#c8b890')
    T.poly([(lx - 6, 38), (lx + 6, 38), (lx + 4.4, 47), (lx - 4.4, 47)], '#efe2c8'); T.rect(lx - 6, 38, lx + 6, 38.8, '#000000', 0.15)
    T.rect(x0 + 13, 26, x0 + 16, 31, '#cfe4ee', 0.55); T.rect(x0 + 13, 26, x0 + 16, 29, '#7ab0d0', 0.4)          # verre d'eau
    if etat != 'en_main':                                                       # le téléphone, posé debout contre la lampe
        tx = TEL[0]
        T.rect(tx - 3.6, 26, tx + 3.6, 27.2, '#3a3a40')
        T.poly([(tx - 3.2, 26.8), (tx + 3.0, 26.8), (tx + 3.6, 38.2), (tx - 2.6, 38.2)], '#141418')
    _eclaire(sc, T, 0.86, 0.82, 1.03, 0.06)
    if etat != 'en_main':
        tx = TEL[0]
        if etat == 'sonne':                                                     # écran allumé : appel entrant
            T.poly([(tx - 2.6, 27.6), (tx + 2.5, 27.6), (tx + 3.0, 37.4), (tx - 2.1, 37.4)], '#dbe8ff')
            T.ell(tx + 0.3, 34.5, 1.5, 1.5, '#5a8ac0'); T.ell(tx + 0.1, 30.0, 1.1, 1.1, '#35c060'); T.ell(tx + 0.1, 30.0, 0.5, 0.5, '#ffffff')
        else:
            T.poly([(tx - 2.6, 27.6), (tx + 2.5, 27.6), (tx + 3.0, 37.4), (tx - 2.1, 37.4)], '#1c1e26')
            T.poly([(tx - 1.5, 37.0), (tx + 0.0, 37.0), (tx + 2.2, 28.0), (tx + 0.7, 28.0)], '#ffffff', 0.10)
    sc.carte(T, d=34, flou=0.9)
    if etat == 'sonne':
        g = 0.75 if nuit else 0.25
        _halo(sc, TEL[0] + 0.3, 32.5, 33.5, 9, '#e8f0ff', 0.9, puls=(0.75, 0.25, 0.45, 0.0), choc_flick=True)
        _halo(sc, TEL[0], 34, 57.5, 46, '#a8c4ff', g, puls=(0.7, 0.3, 0.45, 0.0), rx=58)        # lueur sur le mur
        sc.flaque(TEL[0], 30, 80, '#a8c4ff', 0.40 if nuit else 0.12, puls=(0.7, 0.3, 0.45, 0.0))


def _lit(sc, etat, nuit, soleil):
    """lit défait vu de profil : tête à gauche (x -494), pied à droite (-382) ; matelas + couette à y = 24 sur le devant (d = 10)"""
    a, b = LIT
    linge, couette, couette2 = '#f2efe8', '#3d6fb0', '#2c5490'
    bois = M.matiere('bois', 512, teinte='#9a6e48', lames=2)
    fg, fd = _faces(sc)

    def montant(xa, xb, hh):                                                    # tête de lit / pied de lit (tranches de d = 10 à 56)
        def peint(T, i, d, n):
            T.mat(xa, 0, xb, hh, bois, ech=4.0)
            T.poly([(xa, hh - 2), (xb, hh - 2), (xb - 1.5, hh), (xa + 1.5, hh)], '#b8875a')
            T.trou(xa - 1, hh, xb + 1, 60)
            T.degrade(xa, 0, xb, hh, np.asarray(sc.mur(fg), F32), np.asarray(sc.mur(fd), F32), horiz=True)
            T.im[..., :3] *= 0.92 - 0.12 * (i / max(1, n - 1))
        _tranches(sc, xa, xb, 10.0, 56.0, 60.0, peint, n=8, k=4.0, flou=0.8)
    # ---- fond (d = 52) : oreiller, drap, dessus de la couette froissée
    B = Toile(a, b, 0, 44, 4.0)
    B.rect(a + 4, 0, b - 4, 18, '#6a4a32')
    B.poly([(a + 6, 24), (a + 30, 26.5), (a + 60, 25), (b - 30, 27), (b - 6, 24.5), (b - 6, 14), (a + 6, 14)], couette2)
    B.ell(a + 20, 27.5, 13, 5.2, linge); B.ell(a + 22, 29.4, 10, 2.4, '#ffffff', 0.5)                   # oreiller (de travers)
    B.ell(a + 37, 25.4, 9, 2.2, linge, 0.9)                                                          # drap découvert
    _eclaire(sc, B, 0.86, 0.85, 1.03, 0.05)
    sc.carte(B, d=52, flou=0.9)
    montant(a - 2, a + 6, 50.0)
    montant(b - 6, b + 2, 34.0)
    # ---- devant (d = 10) : sommier, matelas, couette qui pend et retombe au sol
    T = Toile(a - 4, b + 26, 0, 40, 5.0)
    T.mat(a + 4, 4, b - 4, 13, bois, ech=5.0); T.rect(a + 4, 4, b - 4, 5, '#000000', 0.25)                     # cadre (sommier)
    T.rect(a + 4, 13, b - 4, 20, '#e8e4dc'); T.rect(a + 4, 15.6, b - 4, 16.4, '#a8b4c8', 0.6)                  # matelas
    T.rect(a + 4, 19.2, b - 4, 20, '#000000', 0.12)
    hem = [(a + 30 + q * 3.2, 4.0 + 2.4 * math.sin(q * 1.3) + 1.2 * math.sin(q * 3.1)) for q in range(int((b - 4 - a - 30) / 3.2) + 1)]
    top = [(a + 4, 22.0), (a + 14, 24.6), (a + 26, 23.2), (a + 40, 25.6), (a + 58, 24.0), (a + 76, 26.2), (a + 96, 24.4), (b - 4, 23.6)]
    T.poly(top + [(b - 4, 11.0)] + hem[::-1] + [(a + 30, 18.0), (a + 4, 20.0)], couette)                      # couette (pend sur le devant)
    for q in range(9):                                                          # plis verticaux
        xx = a + 34 + q * 8.4
        T.rect(xx, 3, xx + 2.2, 24, '#000000', 0.16, 'atop', 0.8); T.rect(xx + 3.4, 3, xx + 4.6, 24, '#ffffff', 0.10, 'atop', 0.6)
    T.poly([(b - 4, 23.6), (b + 3, 18.0), (b + 9, 8.0), (b + 18, 4.5), (b + 22, 1.6), (b + 10, 0.0), (b - 8, 0.0), (b - 6, 6.0)], couette)  # au sol
    T.poly([(b - 2, 0.0), (b + 6, 3.4), (b + 16, 2.2), (b + 21, 0.4), (b + 12, 0)], couette2)
    T.ell(b + 7, 6.5, 6, 2.0, '#ffffff', 0.10, blur=0.6)
    T.degrade(a - 4, 0, b + 26, 40, 0.80, 1.06)
    _eclaire(sc, T, 0.88, 0.86, 1.03, 0.05)
    if soleil:                                                                  # le soleil du matin tombe sur le lit
        x0, x1, y0, y1 = FEN_CH; dx, dy = soleil
        L = DW['chambre'] - 10.0
        T.rect(x0 - L * dx, max(0.0, y0 - L * dy), x1 - L * dx, y1 - L * dy, '#ffd89a', 0.30, 'atop', 1.2)
    if etat == 'en_main' and nuit:                                              # l'écran du téléphone éclaire l'oreiller et la couette
        T.lueur(OREILLER + 8, 30, 46, 22, '#7a9ad8', 0.55)
    sc.carte(T, d=10, flou=0.6)


def _armoire(sc):
    T = Toile(-354, -286, 0, 122, 2.6)                                         # armoire peinte (crème), deux portes moulurées
    T.mat(-350, 3, -290, 112, _enduit('#e6dcc8', seed=29, var=0.02), ech=2.0)
    T.rect(-352, 110, -288, 114, '#d8ccb4'); T.rect(-352, 113.2, -288, 114, '#ffffff', 0.35); T.rect(-350, 0, -290, 3, '#8a7a64')
    T.rect(-320.6, 5, -319.4, 110, '#000000', 0.30)
    for (a_, b_) in ((-346, -324), (-316, -294)):
        for (y0_, y1_) in ((10, 56), (62, 104)):
            T.rect(a_, y0_, b_, y1_, '#000000', 0.10); T.rect(a_ + 0.8, y0_ + 0.8, b_ - 0.8, y1_ - 0.8, '#e6dcc8')
            T.rect(a_ + 0.8, y1_ - 1.6, b_ - 0.8, y1_ - 0.8, '#ffffff', 0.30)
    for xx in (-323.5, -316.5): T.rect(xx - 0.7, 54, xx + 0.7, 64, '#a89878'); T.rect(xx - 0.7, 63, xx + 0.7, 64, '#ffffff', 0.4)
    T.rect(-344, 114, -318, 122, '#7a5a8a'); T.rect(-312, 114, -296, 120, '#c8a070')                       # sac de sport, carton
    _eclaire(sc, T, 0.84, 0.80, 1.02, 0.06)
    sc.carte(T, d=36, flou=1.2)
    Pn = Toile(-292, -250, 0, 24, 3.0)                                          # panier à linge qui déborde
    Pn.poly([(-286, 0), (-260, 0), (-258, 18), (-288, 18)], '#c8b48a')
    for q in range(5): Pn.rect(-287, 2 + q * 3.4, -259, 3 + q * 3.4, '#000000', 0.12)
    Pn.ell(-280, 19, 6, 3, '#d04a3a'); Pn.ell(-270, 20, 7, 3.4, '#f0f0f0'); Pn.poly([(-262, 18), (-255, 12), (-252, 2), (-256, 1), (-259, 10)], '#3a6ab0')
    _eclaire(sc, Pn, 0.86, 0.82, 1.02, 0.05)
    sc.carte(Pn, d=20, flou=1.0)


def _sdb_meubles(sc, nuit):
    dw = DW['sdb']
    T = Toile(-118, -58, 0, 42, 4.0)                                             # meuble-lavabo
    T.rect(-114, 0, -62, 3, '#4a4a50'); T.rect(-113, 3, -63, 25, '#f2f0ea'); T.rect(-88.5, 4, -87.5, 24, '#000000', 0.25)
    for xx in (-92, -84): T.rect(xx - 0.6, 14, xx + 0.6, 20, '#a8a8b0')
    T.rect(-116, 25, -60, 28.5, '#e8e6e2'); T.rect(-116, 28, -60, 28.6, '#ffffff', 0.5)
    T.rect(-90, 28.5, -86, 36, '#c8ccd4'); T.rect(-90, 34, -80, 36, '#c8ccd4'); T.rect(-89.4, 28.5, -88.6, 36, '#ffffff', 0.5)  # robinet
    T.rect(-110, 28.5, -104, 36, '#7ab8d8'); T.rect(-108.6, 33, -107.4, 41, '#e85a5a'); T.rect(-106.4, 33, -105.2, 40, '#5ac85a')  # verre + brosses
    T.rect(-72, 28.5, -66, 38, '#f0e0b0'); T.rect(-70, 38, -68, 41, '#c8c0a8')                             # savon
    T.degrade(-118, 0, -58, 42, 0.84, 1.02)
    _eclaire(sc, T, 0.88, 0.84, 1.02, 0.05)
    sc.carte(T, d=dw - 26, flou=1.0)
    Bn = Toile(4, 124, 0, 32, 3.0)                                               # baignoire
    Bn.rect(8, 0, 120, 23, '#f4f2ee'); Bn.rect(6, 22, 122, 26, '#f8f6f2'); Bn.rect(6, 25.4, 122, 26, '#ffffff', 0.6)
    Bn.degrade(8, 0, 120, 23, 0.80, 1.02); Bn.rect(8, 0, 120, 2, '#000000', 0.15)
    Bn.ell(100, 28, 3.2, 2.4, '#f4cc2a'); Bn.ell(102.4, 31, 1.9, 1.9, '#f4cc2a'); Bn.poly([(104, 31), (106.4, 30.4), (104, 30)], '#f08a2a')   # canard
    Bn.rect(112, 26, 116, 35, '#5a8ad8'); Bn.rect(117, 26, 120, 32, '#e87ab0')
    _eclaire(sc, Bn, 0.9, 0.86, 1.02, 0.05)
    sc.carte(Bn, d=dw - 28, flou=1.0)
    _rideau(sc, 8, 44, 30, 118, dw - 10, '#7ac8c0', 0.35, plis=6, seed=3)                      # rideau de douche tiré
    _rideau(sc, -158, -138, 30, 60, dw - 2, '#e8a04a', 0.25, plis=4, seed=5)                  # serviette


def _couloir_meubles(sc, nuit):
    dw = DW['couloir']
    T = Toile(156, 244, 0, 60, 3.0)                                              # console + lampe + plante
    bois = M.matiere('bois', 512, teinte='#8a5a3a', lames=2)
    T.mat(160, 28, 240, 32, bois, ech=3.0); T.rect(162, 0, 165, 28, '#6a4430'); T.rect(235, 0, 238, 28, '#6a4430'); T.rect(165, 22, 235, 24, '#6a4430')
    T.rect(170, 32, 180, 34, '#d8d0c0'); T.rect(174.4, 34, 175.6, 46, '#c8c0a8'); T.poly([(168, 46), (182, 46), (179, 54), (171, 54)], '#f0e4c8')
    T.poly([(220, 32), (230, 32), (229, 40), (221, 40)], '#c86a3a')
    for q in range(7):
        a_ = -1.2 + q * 0.4; T.poly([(225, 39), (225 + 14 * math.sin(a_) - 1.5, 39 + 16 * math.cos(a_) ** 0.6), (225 + 14 * math.sin(a_) + 1.5, 39 + 16 * math.cos(a_) ** 0.6)], ['#3a6a2e', '#4f8a3a'][q % 2])
    T.rect(196, 32, 210, 34.5, '#2a4a7a'); T.ell(203, 34.6, 5, 1.4, '#c8b080')
    _eclaire(sc, T, 0.86, 0.82, 1.02, 0.05)
    sc.carte(T, d=dw - 22, flou=1.2)
    a, b = ESCALIER                                                              # escalier vu de profil, monte vers la droite
    S = Toile(a - 8, b + 4, 0, HC, 2.4)
    nm = 13; run = (b - a) / nm; rise = HC / nm
    pts = [(a, 0)]
    for q in range(nm): pts += [(a + q * run, (q + 1) * rise), (a + (q + 1) * run, (q + 1) * rise)]
    pts += [(b, HC), (b, HC - 12)]
    limon = [(a, 0), (a + 4, 0), (b, HC - 16), (b, HC - 6)]
    bois2 = M.matiere('bois', 512, teinte='#b48a5c', lames=2)
    S.poly(pts + [(a + 14, 0)], '#c49a6a'); S.mat(a - 8, 0, b + 4, HC, bois2, ech=2.4, a=0.0)
    for q in range(nm): S.rect(a + q * run, (q + 1) * rise - 1.6, a + (q + 1) * run + 0.6, (q + 1) * rise, '#e0c49a')
    S.poly([(a, 0), (a + 10, 0), (b, HC - 18), (b, HC - 8)], '#9a6e44')                                        # limon
    for q in range(nm):                                                         # balustres + main courante
        xx = a + (q + 0.5) * run; S.rect(xx - 0.7, (q + 1) * rise, xx + 0.7, (q + 1) * rise + 30, '#efe8dc')
    S.ligne([(a - 2, 40), (b, HC + 28)], '#7a4e30', 2.2)
    S.rect(a - 6, 0, a + 1, 46, '#8a5e3a'); S.rect(a - 7, 44, a + 2, 48, '#7a4e30')                               # pilastre
    S.trou(a - 8, HC - 0.1, b + 4, HC)
    _eclaire(sc, S, 0.88, 0.84, 1.03, 0.06)
    sc.carte(S, d=dw - 26, flou=1.1)
    E = Toile(510, 580, 0, 40, 3.0)                                              # meuble à clés
    E.mat(514, 0, 576, 34, M.matiere('bois', 512, teinte='#e8dcc4', lames=2), ech=3.0); E.rect(512, 33, 578, 36, '#c8b898')
    E.rect(545, 2, 546, 32, '#000000', 0.3); E.ell(530, 37, 6, 1.6, '#4a6a8a'); E.rect(534, 36, 538, 38, '#d8b84a')
    _eclaire(sc, E, 0.86, 0.82, 1.02, 0.05)
    sc.carte(E, d=dw - 20, flou=1.2)
    R = Toile(592, 666, 0, 28, 3.0)                                              # range-chaussures
    R.rect(596, 0, 662, 2, '#5a4a3a'); R.rect(596, 11, 662, 13, '#8a6a4a'); R.rect(596, 22, 662, 24, '#8a6a4a'); R.rect(596, 0, 598, 24, '#8a6a4a'); R.rect(660, 0, 662, 24, '#8a6a4a')
    for q, (xx, yy, c) in enumerate(((602, 2, '#3a5a9a'), (614, 2, '#3a5a9a'), (632, 2, '#6a4a2a'), (644, 2, '#6a4a2a'), (602, 13, '#e8e4dc'), (614, 13, '#e8e4dc'), (640, 13, '#c84a8a'))):
        R.poly([(xx, yy), (xx + 10, yy), (xx + 10, yy + 3), (xx + 4, yy + 6), (xx, yy + 6)], c); R.rect(xx, yy, xx + 10, yy + 1, '#f4f0e8')
    _eclaire(sc, R, 0.86, 0.82, 1.02, 0.05)
    sc.carte(R, d=dw - 18, flou=1.2)
    Pm = Toile(846, 896, 0, 104, 2.6)                                             # portemanteau
    Pm.rect(869, 0, 873, 96, '#5a3e2a'); Pm.ell(871, 1.5, 12, 2, '#4a3222'); Pm.rect(860, 94, 882, 97, '#5a3e2a')
    _eclaire(sc, Pm, 0.86, 0.82, 1.02, 0.05)
    sc.carte(Pm, d=dw - 30, flou=1.2)
    _rideau(sc, 856, 872, 54, 94, dw - 30.5, '#2a3a5a', 0.18, plis=3, seed=8)                  # veste
    _rideau(sc, 872, 882, 40, 92, dw - 31, '#c83a3a', 0.22, plis=2, seed=9)                    # écharpe
    Pl = Toile(938, 998, 0, 92, 2.6)                                             # grande plante (ficus) dans le coin
    Pl.poly([(956, 0), (980, 0), (983, 22), (953, 22)], '#d8d0c4'); Pl.rect(952, 21, 984, 24, '#e8e2d8')
    Pl.rect(967, 22, 969, 60, '#6a4a32')
    r = rng(23)
    for q in range(26):
        lx_, ly_ = 968 + (r.random() - 0.5) * 40, 40 + 46 * r.random()
        Pl.ell(lx_, ly_, 4.5 + 2 * r.random(), 2.6 + r.random(), ['#2f5a2a', '#3f7a34', '#57923e'][q % 3])
    _eclaire(sc, Pl, 0.86, 0.80, 1.04, 0.07)
    sc.carte(Pl, d=dw - 26, flou=1.2, vent=0.25)
    U = Toile(898, 926, 0, 44, 3.0)                                              # porte-parapluies
    U.rect(902, 0, 922, 22, '#3a4a5a'); U.ligne([(906, 20), (904, 40), (908, 42)], '#2a2a2a', 1.2); U.ligne([(914, 20), (916, 38), (912, 40)], '#c83a2e', 1.2)
    _eclaire(sc, U, 0.86, 0.82, 1.02, 0.05)
    sc.carte(U, d=dw - 16, flou=1.2)


# ------------------------------------------------------------------ murs du fond
_ENDUITS = {}


def _enduit(teinte, n=512, seed=7, var=0.035, grain=0.012):
    """peinture LISSE (mur ou plafond d'intérieur) : teinte unie, à peine nuagée, grain très fin — pas de crépi « peau d'orange »"""
    key = (teinte, n, seed, var, grain)
    t = _ENDUITS.get(key)
    if t is None:
        g = M.bruit(n, n, seed, base=2, octv=3)
        f = M.bruit(n, n, seed + 1, base=96, octv=2, pers=0.6)
        t = col(teinte)[None, None] * (1.0 + var * (g[..., None] - 0.5) + grain * (f[..., None] - 0.5))
        t = _ENDUITS[key] = np.clip(t, 0, 255).astype(F32)
    return t


def _papier(T, x0, x1, c, rayure=9.0):
    """papier peint : fond lisse, rayures ton sur ton et un filet fin"""
    T.mat(x0, 0, x1, HC, _enduit(c, seed=11, var=0.03), ech=2.0)
    for xx in np.arange(x0, x1, rayure):
        T.rect(xx, 7, xx + rayure * 0.5, 124, '#ffffff', 0.05); T.rect(xx + rayure * 0.74, 7, xx + rayure * 0.78, 124, '#ffffff', 0.10)


def _plinthe_corniche(T, x0, x1, c='#ece6da'):
    T.rect(x0, 0, x1, 7, c); T.rect(x0, 6.2, x1, 7.2, '#ffffff', 0.45); T.rect(x0, 7, x1, 8.6, '#000000', 0.10)
    T.rect(x0, 124, x1, HC, '#f2eee6'); T.rect(x0, 122.8, x1, 124, '#000000', 0.10); T.rect(x0, 124, x1, 124.8, '#ffffff', 0.4)


def _cadre(T, x0, y0, x1, y1, contenu, seed=0, cadre='#3a2a20', passe='#f4f0e6'):
    T.rect(x0 - 0.8, y0 - 1.6, x1 + 0.8, y1 + 0.2, '#000000', 0.18, blur=0.8)
    T.rect(x0, y0, x1, y1, cadre); T.rect(x0 + 1.4, y0 + 1.4, x1 - 1.4, y1 - 1.4, passe)
    a, b, c, e = x0 + 3.4, y0 + 3.4, x1 - 3.4, y1 - 3.4
    r = rng(seed)
    if contenu == 'paysage':
        T.rect(a, b, c, e, '#8ac0e8'); T.rect(a, b, c, b + (e - b) * 0.45, '#5a9a5a'); T.poly([(a, b + (e - b) * 0.45), (a + (c - a) * 0.4, e - 2), (c, b + (e - b) * 0.45)], '#7a8aa0')
        T.ell(c - 4, e - 4, 2, 2, '#fff0b0')
    elif contenu == 'groupe':
        T.rect(a, b, c, e, '#d8e0e8')
        for q, cc in enumerate(('#2a5ad8', '#c0c8d0', '#1a1a20', '#a050c8', '#d83a2a')):
            xx = a + (c - a) * (q + 0.5) / 5; T.ell(xx, b + (e - b) * 0.38, (c - a) * 0.07, (e - b) * 0.26, cc); T.ell(xx, b + (e - b) * 0.75, (c - a) * 0.06, (c - a) * 0.06, cc)
    elif contenu == 'eclair':                                                 # affiche : vitesse
        T.rect(a, b, c, e, '#1c2a5a'); T.poly([(a + (c - a) * 0.55, e - 2), (a + (c - a) * 0.25, b + (e - b) * 0.45), (a + (c - a) * 0.5, b + (e - b) * 0.45),
                                               (a + (c - a) * 0.4, b + 2), (a + (c - a) * 0.78, b + (e - b) * 0.58), (a + (c - a) * 0.52, b + (e - b) * 0.58)], '#f4c82a')
        for q in range(5): T.rect(a + 1, b + (e - b) * (0.2 + 0.15 * q), a + (c - a) * 0.25, b + (e - b) * (0.2 + 0.15 * q) + 0.8, '#5a8af0')
    else:
        T.rect(a, b, c, e, '#e8d8c0'); T.ell((a + c) / 2, (b + e) / 2, (c - a) * 0.3, (e - b) * 0.3, '#c87a5a')
    T.poly([(a, e), (a + (c - a) * 0.35, e), (a, e - (e - b) * 0.5)], '#ffffff', 0.10)


def _mur_chambre(sc, nuit):
    x0, x1 = XG - EP, CA
    T = Toile(x0, x1, 0, HC, 1.8)
    _papier(T, x0, x1, '#a6b9cc')
    _plinthe_corniche(T, x0, x1)
    fx0, fx1, fy0, fy1 = FEN_CH
    T.rect(fx0 - 6, fy0 - 6, fx1 + 6, fy1 + 5, '#000000', 0.12, blur=1.5)
    T.rect(fx0 - 5, fy0 - 4, fx1 + 5, fy1 + 4, '#f4f1ea')                       # chambranle
    T.trou(fx0, fy0, fx1, fy1)
    xm, ym = (fx0 + fx1) / 2, 81.0
    T.rect(xm - 1.5, fy0, xm + 1.5, fy1, '#f4f1ea'); T.rect(fx0, ym - 1.5, fx1, ym + 1.5, '#f4f1ea')
    T.rect(fx0 - 1, fy0, fx1 + 1, fy0 + 2, '#f4f1ea'); T.rect(fx0 - 1, fy1 - 2, fx1 + 1, fy1, '#f4f1ea')
    T.rect(fx0, fy0, fx0 + 2, fy1, '#f4f1ea'); T.rect(fx1 - 2, fy0, fx1, fy1, '#f4f1ea')
    T.rect(fx0 - 9, fy0 - 6, fx1 + 9, fy0 - 3, '#ebe5d8'); T.rect(fx0 - 9, fy0 - 8.5, fx1 + 9, fy0 - 6, '#000000', 0.12, blur=0.8)   # rebord
    T.rect(fx0 - 26, 112, fx1 + 26, 114, '#6a5040'); T.ell(fx0 - 26, 113, 1.8, 1.8, '#6a5040'); T.ell(fx1 + 26, 113, 1.8, 1.8, '#6a5040')   # tringle
    T.poly([(fx0 + 8, fy0 - 3), (fx0 + 14, fy0 - 3), (fx0 + 13, fy0 + 3), (fx0 + 9, fy0 + 3)], '#c87a4a'); T.ell(fx0 + 11, fy0 + 7, 5, 4, '#4f8a3a')  # cactus
    # étagères + affiche au-dessus du bureau ; cadre au-dessus de la table de nuit ; tableau de liège
    for yy in (80.0, 100.0):
        T.rect(-664, yy - 2.4, -572, yy, '#c8a274'); T.rect(-664, yy - 4, -572, yy - 2.4, '#000000', 0.15, blur=0.6)
    r = rng(5); xx = -662.0
    while xx < -600:
        w = 2.4 + 2 * r.random(); h = 10 + 6 * r.random()
        T.rect(xx, 80, xx + w, 80 + h, ['#c83a3a', '#3a6ac8', '#e8c040', '#3a9a5a', '#7a4ac8', '#e8e0d0'][int(r.random() * 6)]); xx += w + 0.3
    T.rect(-590, 80, -584, 86, '#d8b030'); T.rect(-591, 86, -583, 88, '#d8b030'); T.ell(-587, 91, 3.5, 3.5, '#e8c040')        # coupe (trophée)
    T.ell(-650, 104, 6, 4, '#4f8a3a'); T.rect(-654, 100, -646, 104, '#c86a3a')                                            # plante
    for q in range(4): T.rect(-630 + q * 9, 100, -624 + q * 9, 110, ['#2a5ad8', '#d83a2a', '#e8c040', '#5ac85a'][q])           # figurines
    T.rect(-782, 73.4, -740, 80.6, '#000000', 0.15, blur=1.0)                     # skate accroché au mur
    T.rect(-780, 75, -742, 81, '#2a6ad8'); T.ell(-780, 78, 3, 3, '#2a6ad8'); T.ell(-742, 78, 3, 3, '#2a6ad8')
    T.rect(-778, 77.4, -744, 78.6, '#f4c82a'); T.ell(-774, 74.2, 1.6, 1.6, '#e8e4dc'); T.ell(-748, 74.2, 1.6, 1.6, '#e8e4dc')
    _cadre(T, -566, 44, -538, 82, 'eclair', 1)                                   # affiche (à côté du bureau, plus derrière l'écran)
    _cadre(T, -524, 62, -500, 84, 'groupe', 2, '#f2eee6', '#ffffff')
    T.rect(-276, 50, -236, 84, '#b88a5a'); T.rect(-274.6, 51.4, -237.4, 82.6, '#c89e6e')                                 # liège + notes
    for q in range(6):
        ax, ay = -272 + 30 * r.random(), 54 + 22 * r.random(); T.rect(ax, ay, ax + 7, ay + 6, ['#f8f0a0', '#a0e0f0', '#f8b0c0', '#ffffff'][q % 4])
        T.ell(ax + 3.5, ay + 5.4, 0.7, 0.7, '#d83a2a')
    T.ombre(x0, 0, x1, 18, 0.25, 6.0); T.ombre(x0, 112, x1, HC, 0.18, 6.0)
    _eclaire(sc, T, 0.90, 0.86, 1.04, 0.05)
    wins = []
    for (a, b, c, e) in ((fx0 + 2, fy0 + 2, xm - 1.5, ym - 1.5), (xm + 1.5, fy0 + 2, fx1 - 2, ym - 1.5), (fx0 + 2, ym + 1.5, xm - 1.5, fy1 - 2), (xm + 1.5, ym + 1.5, fx1 - 2, fy1 - 2)):
        T.rect(a, b, c, e, sc.lum['vitre_b'], 0.08)
        T.poly([(a + 4, b), (a + 12, b), (a + 26, e), (a + 18, e)], '#ffffff', 0.07)
        wins.append((a, b, c, e, False))
    sc.carte(T, d=DW['chambre'], flou=1.6)
    sc.fen(wins, DW['chambre'])
    vent = 0.45 if nuit else 1.1
    _rideau(sc, fx0 - 24, fx0 + 6, 28, 112, DW['chambre'] - 2, '#d99256', vent, seed=1)
    _rideau(sc, fx1 - 6, fx1 + 24, 28, 112, DW['chambre'] - 2.2, '#d99256', vent, seed=2)
    L = Toile(-446, -414, HC - 26, HC, 3.0)                                      # suspension (éteinte)
    L.rect(-430.6, HC - 14, -429.4, HC, '#2a2a2e'); L.poly([(-442, HC - 26), (-418, HC - 26), (-421, HC - 14), (-439, HC - 14)], '#f0e4cc')
    L.rect(-442, HC - 26, -418, HC - 25, '#000000', 0.2); L.degrade(-446, HC - 26, -414, HC, 0.8, 1.0)
    _eclaire(sc, L, 0.85, 0.8, 1.0, 0)
    sc.carte(L, d=30, flou=1.0)


def _mur_sdb(sc, nuit):
    x0, x1 = CA, CB
    dw = DW['sdb']
    T = Toile(x0, x1, 0, HC, 2.2)
    T.mat(x0, 0, x1, HC, _enduit('#e8eeec', seed=13), ech=2.0)

    def faience(a, b, c, e, pas=10.0):                                           # carreaux blancs brillants, joints clairs
        T.rect(a, b, c, e, '#f2f6f4')
        r = rng(17)
        for xx in np.arange(a, c, pas):
            for yy in np.arange(b, e - 0.1, pas):
                T.rect(xx + 0.4, yy + 0.4, min(c, xx + pas) - 0.4, min(e, yy + pas) - 0.4, '#dfe8e6', 0.25 + 0.3 * r.random())
                T.rect(xx + 0.6, min(e, yy + pas) - 2.2, xx + pas * 0.55, min(e, yy + pas) - 0.6, '#ffffff', 0.35)
        for xx in np.arange(a, c + 0.1, pas): T.rect(xx - 0.35, b, xx + 0.35, e, '#b4c4c4', 0.9)
        for yy in np.arange(b, e + 0.1, pas): T.rect(a, yy - 0.35, c, yy + 0.35, '#b4c4c4', 0.9)
    faience(x0, 0, x1, 58)
    faience(6, 58, 124, 98)                                                      # faïence de la douche
    T.rect(x0, 56.5, x1, 59, '#4aa0b0'); T.rect(6, 96.5, 124, 99, '#4aa0b0')
    T.rect(x0, 58.4, x1, 59, '#ffffff', 0.3); T.rect(6, 98.4, 124, 99, '#ffffff', 0.3)
    T.rect(x0, 0, x1, 4, '#c8d8dc')
    T.rect(4, 117.4, 124, 119, '#b8bcc4'); T.ell(4, 118.2, 1.6, 1.6, '#b8bcc4'); T.ell(124, 118.2, 1.6, 1.6, '#b8bcc4')       # tringle de douche
    T.rect(104, 92, 107, 104, '#b8bcc4'); T.ell(101, 104, 5, 2.2, '#c8ccd4')                                             # pommeau
    mx0, mx1, my0, my1 = MIROIR                                                  # miroir
    T.rect(mx0 - 2.6, my0 - 2.6, mx1 + 2.6, my1 + 2.6, '#000000', 0.15, blur=1.0)
    T.rect(mx0 - 2, my0 - 2, mx1 + 2, my1 + 2, '#e8e2d6')
    T.rect(mx0, my0, mx1, my1, '#b8c8d0'); T.degrade(mx0, my0, mx1, my1, 0.86, 1.10)
    T.rect(mx0, my0, mx1, my0 + (my1 - my0) * 0.35, '#9ab8c0', 0.5)            # reflet : la faïence d'en face, flou
    T.rect(mx0 + 8, my0 + 6, mx0 + 13, my1 - 4, '#f0ece4', 0.35)               # (un chambranle de porte dans le reflet)
    for q in range(3): T.poly([(mx0 + 4 + q * 9, my1), (mx0 + 8 + q * 9, my1), (mx0 + 16 + q * 9, my0), (mx0 + 12 + q * 9, my0)], '#ffffff', 0.14 - q * 0.03)
    T.rect(mx0 - 2, my1 + 6, mx1 + 2, my1 + 9, '#e8e8ec'); T.rect(mx0 - 2, my1 + 5, mx1 + 2, my1 + 6, '#000000', 0.15)   # applique (éteinte)
    T.rect(-160, 60, -136, 62, '#b8bcc4')                                        # porte-serviettes
    fx0, fx1, fy0, fy1 = FEN_SDB                                                 # petite fenêtre dépolie
    T.rect(fx0 - 3, fy0 - 3, fx1 + 3, fy1 + 3, '#f2f0ea')
    T.ombre(x0, 0, x1, 14, 0.22, 5.0); T.ombre(x0, 112, x1, HC, 0.16, 6.0)
    _eclaire(sc, T, 0.92, 0.88, 1.04, 0.05)
    verre = '#d6cebe' if not nuit else '#3a4a78'
    T.rect(fx0, fy0, fx1, fy1, verre); T.degrade(fx0, fy0, fx1, fy1, 0.9, 1.06)
    T.rect((fx0 + fx1) / 2 - 1, fy0, (fx0 + fx1) / 2 + 1, fy1, col('#f2f0ea') * np.asarray(sc.mur(0.9), F32), 0.9)   # meneau (éclairé)
    for q in range(10): T.rect(fx0, fy0 + q * 2.8, fx1, fy0 + q * 2.8 + 0.6, '#ffffff', 0.05 if nuit else 0.18)
    sc.carte(T, d=dw, flou=1.5)
    sc.fen([(fx0, fy0, (fx0 + fx1) / 2 - 1, fy1, False), ((fx0 + fx1) / 2 + 1, fy0, fx1, fy1, False)], dw)
    _horloge(sc, HORLOGE[0], HORLOGE[1], dw - 0.6, HORLOGE[2], nuit)
    if not nuit: _halo(sc, (fx0 + fx1) / 2, (fy0 + fy1) / 2, dw - 1, 28, '#fff0d0', 0.12, puls=(1.0, 0.05, 0.01, 0.0), rx=38)
    else: _halo(sc, (fx0 + fx1) / 2, (fy0 + fy1) / 2, dw - 1, 26, '#6a82c8', 0.25, puls=(1.0, 0.05, 0.01, 0.0), rx=34)
    Lp = Toile(-34, -6, HC - 6, HC, 3.0)                                         # plafonnier (éteint)
    Lp.ell(-20, HC - 1, 12, 3.6, '#f4f4f0'); Lp.rect(-32, HC - 1, -8, HC, '#000000', 0.15)
    _eclaire(sc, Lp, 0.9, 0.85, 1.0, 0)
    sc.carte(Lp, d=27, flou=1.0)


def _mur_couloir(sc, nuit):
    x0, x1 = CB, XD + EP
    dw = DW['couloir']
    T = Toile(x0, x1, 0, HC, 1.6)
    T.mat(x0, 0, x1, HC, _enduit('#e8d8bc', seed=19), ech=2.0)
    T.mat(x0, 0, x1, 44, _enduit('#f0ece2', seed=23, var=0.02), ech=2.0)         # lambris bas (peint)
    for q in np.arange(x0 + 8, x1, 28): T.rect(q, 10, q + 22, 38, '#000000', 0.07); T.rect(q + 0.8, 10.8, q + 21.2, 37.2, '#f0ece2'); T.rect(q + 0.8, 36.4, q + 21.2, 37.2, '#ffffff', 0.4)
    T.rect(x0, 43, x1, 46.5, '#e4ddd0'); T.rect(x0, 46.5, x1, 47.3, '#000000', 0.10)
    _plinthe_corniche(T, x0, x1, '#e6e0d4')
    a, b = ESCALIER                                                              # sous l'escalier : placard + ombre
    T.poly([(a + 10, 0), (b, 0), (b, HC - 16)], '#000000', 0.22)
    T.rect(370, 0, 410, 70, '#e8e2d6'); T.rect(372, 0, 408, 68, '#f2eee6'); T.ell(402, 34, 1.2, 1.2, '#b89a5a')
    _cadre(T, 160, 62, 186, 90, 'paysage', 3); _cadre(T, 192, 70, 216, 96, 'groupe', 4, '#f2eee6', '#ffffff'); _cadre(T, 222, 60, 240, 84, 'autre', 5)
    T.ell(545, 70, 15, 17, '#000000', 0.15, blur=1.0); T.ell(545, 71, 14, 16, '#c8a060'); T.ell(545, 71, 12.4, 14.4, '#b8ccd8'); T.degrade(533, 57, 557, 85, 0.9, 1.1)   # miroir rond
    for (hx) in (600, 612, 624): T.rect(hx - 1, 56, hx + 1, 60, '#8a7a60')    # patères (vides : il a pris ses affaires)
    px0, px1, ph = PORTE_E                                                       # porte d'entrée
    T.rect(px0 - 5, 0, px1 + 5, ph + 5, '#000000', 0.12, blur=1.2)
    T.rect(px0 - 4, 0, px1 + 4, ph + 4, '#f2eee6')
    T.rect(px0, 0, px1, ph, '#2f5e70')
    for (yy0, yy1) in ((6, 40), (46, 82)):
        T.rect(px0 + 5, yy0, px1 - 5, yy1, '#000000', 0.14); T.rect(px0 + 5.8, yy0 + 0.8, px1 - 5.8, yy1 - 0.8, '#346878')
    gx0, gx1, gy0, gy1 = px0 + 9, px1 - 9, 52, 78                                # vitrage de la porte (on voit dehors)
    T.trou(gx0, gy0, gx1, gy1)
    T.rect((gx0 + gx1) / 2 - 0.8, gy0, (gx0 + gx1) / 2 + 0.8, gy1, '#346878')
    T.rect(px1 - 6, 38, px1 - 2, 41, '#c8a85a'); T.ell(px1 - 4, 39.5, 1.6, 1.6, '#e0c070')                                # poignée
    T.rect(px0 + 13, 24, px1 - 13, 27, '#c8a85a')                                                                       # boîte aux lettres
    T.rect(px1 + 7, 40, px1 + 11, 46, '#e8e4dc'); T.rect(px0 - 14, 52, px0 - 8, 64, '#d8d4cc'); T.rect(px0 - 12.5, 54, px0 - 9.5, 58, '#3a3a40')  # interrupteur, interphone
    fx0, fx1, fy0, fy1 = FEN_E                                                   # la fenêtre juste à côté (appui bas)
    T.rect(fx0 - 4, fy0 - 3, fx1 + 4, fy1 + 4, '#000000', 0.12, blur=1.2)
    T.rect(fx0 - 4, fy0 - 3, fx1 + 4, fy1 + 4, '#f2eee6')
    T.trou(fx0, fy0, fx1, fy1)
    xm, ym = (fx0 + fx1) / 2, 78.0
    for (a_, b_, c_, e_) in ((xm - 1.6, fy0, xm + 1.6, fy1), (fx0, ym - 1.4, fx1, ym + 1.4), (fx0, fy0, fx1, fy0 + 2), (fx0, fy1 - 2, fx1, fy1), (fx0, fy0, fx0 + 2, fy1), (fx1 - 2, fy0, fx1, fy1)):
        T.rect(a_, b_, c_, e_, '#f2eee6')
    T.rect(fx0 - 7, fy0 - 4, fx1 + 7, fy0 - 1, '#ebe5d8'); T.rect(fx0 - 7, fy0 - 6.5, fx1 + 7, fy0 - 4, '#000000', 0.12, blur=0.8)
    T.ombre(x0, 0, x1, 14, 0.22, 6.0); T.ombre(x0, 112, x1, HC, 0.16, 6.0)
    _eclaire(sc, T, 0.90, 0.86, 1.04, 0.05)
    wins = [(gx0, gy0, (gx0 + gx1) / 2 - 0.8, gy1, False), ((gx0 + gx1) / 2 + 0.8, gy0, gx1, gy1, False)]
    for (a_, b_, c_, e_) in ((fx0 + 2, fy0 + 2, xm - 1.6, ym - 1.4), (xm + 1.6, fy0 + 2, fx1 - 2, ym - 1.4), (fx0 + 2, ym + 1.4, xm - 1.6, fy1 - 2), (xm + 1.6, ym + 1.4, fx1 - 2, fy1 - 2)):
        wins.append((a_, b_, c_, e_, False))
    for (a_, b_, c_, e_, _) in wins:
        T.rect(a_, b_, c_, e_, sc.lum['vitre_b'], 0.07); T.poly([(a_ + 3, b_), (a_ + 9, b_), (a_ + 19, e_), (a_ + 13, e_)], '#ffffff', 0.06)
    sc.carte(T, d=dw, flou=1.5)
    sc.fen(wins, dw)
    for (lx_, d_) in ((300.0, 55.0), (760.0, 55.0)):                               # plafonniers (éteints)
        Lp = Toile(lx_ - 14, lx_ + 14, HC - 6, HC, 3.0)
        Lp.ell(lx_, HC - 1, 12, 3.4, '#f4f2ec'); Lp.rect(lx_ - 12, HC - 1, lx_ + 12, HC, '#000000', 0.15)
        _eclaire(sc, Lp, 0.9, 0.85, 1.0, 0); sc.carte(Lp, d=d_, flou=1.0)
    if nuit:                                                                     # veilleuse dans la prise
        Vt = Toile(244, 256, 6, 16, 4.0); Vt.rect(246, 7, 254, 15, '#e8e4dc'); _eclaire(sc, Vt, 0.8, 0.8, 1.0, 0); Vt.rect(247.5, 8.5, 252.5, 13.5, '#ffd8a0')
        sc.carte(Vt, d=dw - 0.6)
        _halo(sc, 250, 11, dw - 1, 8, '#ffc27a', 1.0, puls=(1.0, 0.04, 0.2, 0.0), choc_flick=True)
        _halo(sc, 250, 14, dw - 1.5, 38, '#ff9a4a', 0.30, puls=(1.0, 0.04, 0.2, 0.0), rx=46)
        sc.flaque(250, dw - 12, 70, '#ff9a4a', 0.30)


# ------------------------------------------------------------------ sol et plafond
def _sol_trace(nuit, soleil, lune, rue):
    S_ = Toile(-1050, 1250, -290, 125, 1.5)
    _sol_bruit(S_, 7, 0.10)
    sombre = '#1a1614'
    S_.rect(-1050, -290, XG - EP, 125, sombre); S_.rect(XD + EP, -290, 1250, 125, sombre)
    carr = col('#e8ecec'); carr2 = col('#cfd6d8')
    S_.rect(CA, -290, CB, DW['sdb'] + 4, carr)                                     # salle de bain : carrelage
    for q in np.arange(CA, CB, 12.0):
        for v in np.arange(-288, DW['sdb'], 12.0):
            if (int((q - CA) / 12) + int((v + 288) / 12)) % 2: S_.rect(q, v, q + 12, v + 12, carr2, 0.6)
    for q in np.arange(CA, CB + 1, 12.0): S_.rect(q - 0.4, -290, q + 0.4, DW['sdb'], '#9aa4a8', 0.8)
    for v in np.arange(-288, DW['sdb'], 12.0): S_.rect(CA, v - 0.4, CB, v + 0.4, '#9aa4a8', 0.8)
    S_.rect(30, 2, 100, 24, '#7ab8d8', 0.95); S_.rect(30, 2, 100, 3.5, '#5a98b8', 0.9)                       # tapis de bain
    e0 = 500.0                                                                     # entrée : carreaux de ciment
    S_.rect(e0, -290, XD + EP, DW['couloir'] + 4, '#c8c0b0')
    for q in np.arange(e0, XD + EP, 16.0):
        for v in np.arange(-288, DW['couloir'], 16.0):
            k_ = (int((q - e0) / 16) + int((v + 288) / 16)) % 2
            S_.rect(q + 0.5, v + 0.5, q + 15.5, v + 15.5, '#a8a49a' if k_ else '#e8e0d0', 0.95)
            S_.ell(q + 8, v + 8, 4.6, 4.6, '#e8e0d0' if k_ else '#a8a49a', 0.45)
            S_.poly([(q + 8, v + 2.5), (q + 13.5, v + 8), (q + 8, v + 13.5), (q + 2.5, v + 8)], '#7a8c96', 0.22)
    S_.rect(e0 - 2, -290, e0 + 2, DW['couloir'], '#c8a050', 0.9)                  # seuil
    S_.rect(PORTE_E[0] - 6, 76, PORTE_E[1] + 6, 104, '#8a6a40', 0.95); S_.rect(PORTE_E[0] - 4, 78, PORTE_E[1] + 4, 102, '#a07a48', 0.8)   # paillasson
    S_.rect(-560, -60, -330, 6, '#2a3e6a', 0.92); S_.rect(-554, -54, -336, 0, '#34508a', 0.9)                 # tapis de la chambre
    for q in range(8): S_.rect(-552 + q * 27, -54, -548 + q * 27, 0, '#e8dcc0', 0.25)
    S_.rect(150, -24, 486, 30, '#8a3a2e', 0.92); S_.rect(156, -18, 480, 24, '#a84a36', 0.9)                  # chemin de couloir
    for q in range(12): S_.ell(176 + q * 27, 3, 6, 6, '#e0b070', 0.5)
    for (vx, vd, vc) in ((-262, 34, '#5a6a8a'), (-256, 30, '#5a6a8a'), (-268, 31, '#4a5a7a')):              # sweat roulé en boule près du panier
        S_.ell(vx, vd, 7, 4, vc, 0.95)
    S_.ell(-318, 30, 3.6, 2.0, '#f0f0f0', 0.9); S_.ell(-311, 28, 3.0, 1.8, '#e8e8e8', 0.9)                        # chaussettes
    for (x0, x1, dw) in ((XG - EP, CA, DW['chambre']), (CA, CB, DW['sdb']), (CB, XD + EP, DW['couloir'])):  # occlusion au pied des murs
        S_.rect(x0, dw - 14, x1, dw + 6, '#000000', 0.34, blur=6.0)
    for xc in (XG - EP / 2, CA, CB, XD + EP / 2):                                   # le long des murs perpendiculaires
        S_.rect(xc - 16, DCOUPE + 6, xc + 16, 125, '#000000', 0.22, blur=6.0)
    S_.rect(LIT[0] - 4, 0, LIT[1] + 4, 14, '#000000', 0.40, blur=3.0)               # ombres des meubles
    S_.rect(TABLE_NUIT[0], 26, TABLE_NUIT[1], 40, '#000000', 0.30, blur=3.0)
    S_.rect(-668, 22, -564, 38, '#000000', 0.25, blur=4.0); S_.rect(-356, 28, -284, 42, '#000000', 0.30, blur=4.0)
    S_.rect(LAVABO[0], 22, LAVABO[1], 34, '#000000', 0.25, blur=3.0); S_.rect(BAIGNOIRE[0], 20, BAIGNOIRE[1], 32, '#000000', 0.25, blur=3.0)
    S_.rect(-790, 26, -726, 40, '#000000', 0.28, blur=4.0); S_.ell(-765, 14, 22, 5, '#000000', 0.30, blur=3.0)
    S_.rect(156, 82, 244, 94, '#000000', 0.25, blur=3.0); S_.rect(ESCALIER[0], 78, ESCALIER[1], 90, '#000000', 0.25, blur=4.0)
    if soleil:
        dx, dy = soleil
        fx0, fx1, fy0, fy1 = FEN_CH
        _tache(S_, fx0 + 2, fx1 - 2, fy0 + 2, fy1 - 2, DW['chambre'], dx, dy, '#fff0c8', 0.40, barres=((fx0 + fx1) / 2,), traverses=(81.0,))
        fx0, fx1, fy0, fy1 = FEN_E
        _tache(S_, fx0 + 2, fx1 - 2, fy0 + 2, fy1 - 2, DW['couloir'], dx, dy, '#fff0c8', 0.40, barres=((fx0 + fx1) / 2,), traverses=(78.0,))
        _tache(S_, PORTE_E[0] + 9, PORTE_E[1] - 9, 52, 78, DW['couloir'], dx, dy, '#fff0c8', 0.30, barres=((PORTE_E[0] + PORTE_E[1]) / 2,))
    if lune:
        dx, dy = lune
        fx0, fx1, fy0, fy1 = FEN_CH
        _tache(S_, fx0 + 2, fx1 - 2, fy0 + 2, fy1 - 2, DW['chambre'], dx, dy, '#9ab4ff', 0.20, barres=((fx0 + fx1) / 2,), traverses=(81.0,), blur=3.0)
    if rue:
        dx, dy = rue
        fx0, fx1, fy0, fy1 = FEN_E
        _tache(S_, fx0 + 2, fx1 - 2, fy0 + 2, fy1 - 2, DW['couloir'], dx, dy, '#ffb060', 0.24, barres=((fx0 + fx1) / 2,), traverses=(78.0,), blur=3.0)
        _tache(S_, PORTE_E[0] + 9, PORTE_E[1] - 9, 52, 78, DW['couloir'], dx, dy, '#ffb060', 0.16, blur=3.0)
    return S_


def _plafond_trace():
    P = Toile(-1050, 1250, -290, 125, 0.5)
    sombre = '#1a1614'
    P.rect(-1050, -290, XG - EP, 125, sombre); P.rect(XD + EP, -290, 1250, 125, sombre)
    for (x0, x1, dw) in ((XG - EP, CA, DW['chambre']), (CA, CB, DW['sdb']), (CB, XD + EP, DW['couloir'])):
        P.rect(x0, dw - 26, x1, dw + 4, '#000000', 0.22, blur=10.0)
    for xc in (XG - EP / 2, CA, CB, XD + EP / 2):
        P.rect(xc - 22, DCOUPE, xc + 22, 125, '#000000', 0.16, blur=10.0)
        P.rect(xc - EPC / 2, DCOUPE, xc + EPC / 2, 125, '#76675c', 0.9)
    v = P.y1 - (np.arange(P.h, dtype=F32) + 0.5) / P.k                              # le plafond s'assombrit vers la caméra (dégradé lisse)
    a = (0.42 * np.clip((40.0 - v) / 230.0, 0.0, 1.0) ** 0.8)[:, None]
    P.im[..., :3] = P.im[..., :3] * (1 - a)[..., None] + col('#2a2018')[None, None] * a[..., None]
    P.im[..., 3] = P.im[..., 3] * (1 - a) + a
    return P


# ------------------------------------------------------------------ le lieu
def _look(lum, etat):
    return dict(reflet=0.0)


@lieu('chambre', ['matin', 'nuit'], ('normal', 'sonne', 'en_main'), info=INFO, look=_look)
def chambre(lum, etat):
    """maison d'Evan en coupe latérale (voir le docstring du module). lum : matin | nuit (une autre lumière de jour ou de nuit
    est acceptée : le soleil ou la lune suivent) ; etat : normal | sonne | en_main."""
    if etat not in ('normal', 'sonne', 'en_main'): etat = 'normal'
    sc = Sc('chambre', lum, etat); lm = sc.lum; sc.ciel_ = None
    lm['brume_k'] = 0.05                                                        # intérieur : presque pas de brume
    nuit = bool(lm.get('nuit'))
    soleil = None if nuit else (0.55, 0.45)                                      # direction des rayons (par unité de profondeur vers nous)
    lune = (0.40, 0.85) if nuit else None
    rue = (-0.10, 0.62) if nuit else None
    # ---- dehors (par les fenêtres)
    _dehors_jardin(sc, nuit, lm)
    _dehors_rue(sc, nuit, lm)
    # ---- murs du fond
    _mur_chambre(sc, nuit)
    _mur_sdb(sc, nuit)
    _mur_couloir(sc, nuit)
    sc.info['murs'] = [tuple(float(v) for v in m) for m in INFO['murs']]
    # ---- murs perpendiculaires : extrémités + cloisons (passages ouverts, battants)
    papier = col('#a6b9cc'); pl = '#ece6da'
    ext = ('#cfc6b8', '#d8d0c4', None)
    _mur_perp(sc, XG - EP / 2, EP, DW['chambre'], ext, (papier, pl, None))
    _mur_perp(sc, CA, EPC, DW['chambre'], (papier, pl, None), ('#e6eef0', '#c8d8dc', (58.0, '#dfeef0')), passage=D_PASS)
    _mur_perp(sc, CB, EPC, DW['couloir'], ('#e6eef0', '#c8d8dc', (58.0, '#dfeef0')), ('#eadcc2', '#e6e0d4', (46.0, '#f0ece2')), passage=D_PASS)
    _mur_perp(sc, XD + EP / 2, EP, DW['couloir'], ('#eadcc2', '#e6e0d4', (46.0, '#f0ece2')), ext)
    _porte_ouverte(sc, CA - EPC / 2, -1, D_PASS + 1.5)
    _porte_ouverte(sc, CB + EPC / 2, 1, D_PASS + 1.5)
    # ---- au-delà des murs d'extrémité : la maçonnerie en coupe (sombre)
    for (a, b) in ((-1600.0, XG - EP), (XD + EP, 1800.0)):
        V = Toile(a, b, 0, 640, 0.25); V.rect(a, 0, b, 640, '#221c1a')
        sc.carte(V, d=2.0, brume=False)
    # ---- meubles
    _coin_gauche(sc, nuit)
    _bureau(sc, nuit)
    _table_nuit(sc, etat, nuit)
    _lit(sc, etat, nuit, soleil)
    _armoire(sc)
    _sdb_meubles(sc, nuit)
    _couloir_meubles(sc, nuit)
    # ---- lumière : rais du soleil / de la lune / du réverbère, lueurs
    fx0, fx1, fy0, fy1 = FEN_CH; ex0, ex1, ey0, ey1 = FEN_E
    if soleil:
        _faisceau(sc, fx0 + 2, fx1 - 2, fy0 + 2, fy1 - 2, DW['chambre'], *soleil, '#ffd890', 0.30, n=9, dmin=-60.0,
                  barres=((fx0 + fx1) / 2,), traverses=(81.0,), poussiere=26, seed=3)
        _faisceau(sc, ex0 + 2, ex1 - 2, ey0 + 2, ey1 - 2, DW['couloir'], *soleil, '#ffd890', 0.28, n=10, dmin=-60.0,
                  barres=((ex0 + ex1) / 2,), traverses=(78.0,), poussiere=22, seed=4)
        _faisceau(sc, PORTE_E[0] + 9, PORTE_E[1] - 9, 52, 78, DW['couloir'], *soleil, '#ffd890', 0.16, n=7, dmin=-40.0, poussiere=6, seed=5)
        _halo(sc, (fx0 + fx1) / 2, (fy0 + fy1) / 2, DW['chambre'] - 1, 46, '#fff0c8', 0.20, puls=(1.0, 0.04, 0.012, 0.0), rx=72)
        _halo(sc, (ex0 + ex1) / 2, (ey0 + ey1) / 2, DW['couloir'] - 1, 44, '#fff0c8', 0.14, puls=(1.0, 0.04, 0.012, 1.0), rx=56)
        sc.particules('poussiere', 36, 900, (4, 120), (-60, 50), '#fff0d0', 0.9, (0.05, 0.02), 0.20)
    else:
        _faisceau(sc, fx0 + 2, fx1 - 2, fy0 + 2, fy1 - 2, DW['chambre'], *lune, '#8fb0ff', 0.20, n=8, dmin=-40.0,
                  barres=((fx0 + fx1) / 2,), traverses=(81.0,), poussiere=10, seed=6)
        _faisceau(sc, ex0 + 2, ex1 - 2, ey0 + 2, ey1 - 2, DW['couloir'], *rue, '#ffa850', 0.16, n=8, dmin=-40.0,
                  barres=((ex0 + ex1) / 2,), traverses=(78.0,), poussiere=0, seed=7, puls=0.04)
        _halo(sc, (fx0 + fx1) / 2, (fy0 + fy1) / 2, DW['chambre'] - 1, 40, '#7a96e0', 0.22, puls=(1.0, 0.05, 0.01, 0.0), rx=64)
        _halo(sc, (ex0 + ex1) / 2, (ey0 + ey1) / 2, DW['couloir'] - 1, 40, '#ff9a4a', 0.20, puls=(1.0, 0.04, 0.01, 0.0), rx=50)
        sc.particules('poussiere', 14, 900, (4, 120), (-60, 50), '#a8b8ff', 0.8, (0.03, 0.01), 0.12)
        if etat == 'en_main':                                                   # Evan tient le téléphone, couché : l'écran éclaire
            _halo(sc, OREILLER + 6, 36, 4.0, 30, '#c8dcff', 0.45, puls=(0.92, 0.08, 0.05, 0.0), rx=40, choc_flick=True)
            _halo(sc, OREILLER + 6, 40, DW['chambre'] - 1.5, 60, '#8aa8f0', 0.28, puls=(0.92, 0.08, 0.05, 0.0), rx=90)
    # ---- sol (parquet, carrelage, carreaux de ciment, tapis, taches de lumière) et plafond
    parquet = np.ascontiguousarray(M.matiere('bois', 1024, teinte='#b08458', lames=32, long=3, var=0.22).transpose(1, 0, 2))
    sc.sol(parquet, tk=5.0, trace=_sol_trace(nuit, soleil, lune, rue), reflet=0.0)
    sc.sol(_enduit('#e2dbd0', seed=31, var=0.05, grain=0.008), tk=2.0, plafond=True, h=HC, trace=_plafond_trace())
    sc.info.update(x=INFO['x'], poussiere='#c8b8a0', sol='dur', reperes=dict(INFO['reperes']))
    return sc.fini()
