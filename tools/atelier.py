#!/usr/bin/env python3
"""Atelier de sprites : dessiner de NOUVELLES poses d'Erzo et de Tango, au pixel, dans le style exact de leurs planches.

Une pose = une grille de LETTRES (une lettre = une couleur de la planche d'origine, « . » = vide). On la compose avec de
vrais morceaux de leurs planches (tête, torse, bras, jambe) placés AU PIXEL, puis on redessine à la main ce qui relie
les morceaux (épaules, hanches, plis, visage, dreads) : le résultat doit avoir l'air dessiné d'un seul trait.

    python3 -I tools/atelier.py assemble                       -> assets/sprites/{erzon,tangon}/{sheet_rgba.png,boxes.json}
    python3 -I tools/atelier.py montre FICHIER.jpg nom1 nom2…   agrandi x10, à côté de vraies images de la planche
    python3 -I tools/atelier.py lettres erzo 16_0 [16_1 …]      grille de lettres (avec coordonnées)
    python3 -I tools/atelier.py apercu F.jpg tangoc:7_2 erzon:ventre1   dans le vrai décor, à l'échelle du film (1er = frappe, 2e = reçoit)
    python3 -I tools/atelier.py controle [nom…]                 contrôles de style (palette, contour, taille, pixels isolés)

Les poses sont dans tools/atelier_poses/*.py : chaque fichier commence par `from atelier import *` et déclare
    @pose('erzon', 'ventre1', "ce que montre l'image", refs=('16_0', '16_17'))
    def _():
        c = Toile(44, 44)
        ...
        return c
Sens : Erzo (erzon) est dessiné regardant à GAUCHE (comme sa planche), Tango (tangon) regardant à DROITE (comme la sienne).
"""
import glob
import importlib.util
import json
import math
import os
import sys

import cv2
import numpy as np

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(RACINE, 'assets', 'sprites')
sys.modules.setdefault('atelier', sys.modules[__name__])

# lettre -> couleur exacte de la planche
PAL = {
    'erzo': {'#': '101010', 'R': 'f82000', 'r': 'b80000', 'd': '700000', 'W': 'f8f8f8', 'w': 'b0b0b0', 'q': '707070',
             'Y': 'f8f898', 'O': 'f8a850', 'o': '985000', 'g': '00a810', 'G': '70f800', 'J': 'f8d800', 'A': 'f89800', 'B': '2040f8'},
    # Tango : 3 noirs (# contour, c/C cuir), verts G g d (clair -> foncé), V v n = chaussures/jambes, R r m = lunettes
    'tango': {'#': '030303', 'c': '1c1c1c', 'C': '2c2c2c', 'G': '0ce800', 'g': '169800', 'd': '016000', 'V': '37f820', 'v': '09a800',
              'n': '096200', 'W': 'f7f7f7', 'w': 'a9a9a9', 'q': '646464', 'Y': 'f8f893', 'O': 'f8a850', 'o': '843b07', 'e': '00ced9',
              'm': '590000', 'R': 'cb0707', 'r': 'ff1111', 'f': 'ff8e11'},
}
PERSO = {'erzo': 'erzo', 'erzo_alt': 'erzo', 'erzon': 'erzo', 'tango': 'tango', 'tangoc': 'tango', 'tango0': 'tango', 'tangon': 'tango'}
_rgb = {p: {k: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) for k, h in d.items()} for p, d in PAL.items()}
_pl = {}


def _planche(cle):
    if cle not in _pl:
        d = json.load(open(os.path.join(SPR, cle, 'boxes.json')))
        im = cv2.imread(os.path.join(SPR, cle, 'sheet_rgba.png'), cv2.IMREAD_UNCHANGED)
        _pl[cle] = im, {b['id']: b for b in d['boxes']}
    return _pl[cle]


def src(cle, iid):
    """Grille de lettres (tableau numpy de caractères) d'une vraie image de planche."""
    im, b = _planche(cle)
    q = b[iid if iid.startswith('r') else 'r' + iid]
    s = im[q['y']:q['y'] + q['h'], q['x']:q['x'] + q['w']]
    P = _rgb[PERSO[cle]]
    L = list(P)
    C = np.stack([P[k] for k in L]).astype(int)
    r = s[..., 2::-1].astype(int)
    d = ((r[:, :, None] - C[None, None]) ** 2).sum(-1)
    g = np.array(L)[d.argmin(-1)]
    g[s[..., 3] < 128] = '.'
    return g


def txt(bloc):
    """Grille à partir d'un bloc de texte ASCII (une ligne = une rangée ; espace ou « . » = vide)."""
    l = bloc.strip('\n').split('\n')
    n = max(map(len, l))
    return np.array([list(x.ljust(n).replace(' ', '.')) for x in l])


# ------------------------------------------------------------------ morceaux
def poly(g, pts):
    """Garde seulement les pixels dont le centre est dans le polygone (points en px de la grille). Même taille de grille."""
    m = np.zeros(g.shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts, float)).astype(np.int32)], 1)
    o = g.copy()
    o[m == 0] = '.'
    return o


def rect(g, x0, y0, x1, y1):
    """Garde le rectangle [x0..x1] x [y0..y1] (bords compris). Même taille de grille."""
    o = np.full(g.shape, '.')
    o[y0:y1 + 1, x0:x1 + 1] = g[y0:y1 + 1, x0:x1 + 1]
    return o


def sans(g, *rects):
    """Efface des rectangles (x0, y0, x1, y1)."""
    o = g.copy()
    for x0, y0, x1, y1 in rects:
        o[y0:y1 + 1, x0:x1 + 1] = '.'
    return o


def serre(g):
    """Recadre au plus juste."""
    ys, xs = np.nonzero(g != '.')
    return g[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def miroir(g):
    return g[:, ::-1].copy()


def bascule(g):
    """Retourne de haut en bas (pour un membre, jamais pour un personnage entier)."""
    return g[::-1].copy()


def quart(g, n=1):
    """Rotation exacte de n quarts de tour (sens inverse des aiguilles d'une montre) : aucun pixel abîmé."""
    return np.rot90(g, n).copy()


def _x2(a):
    h, w = a.shape
    p = np.pad(a, 1, mode='edge')
    B, D, F, H, E = p[:-2, 1:-1], p[1:-1, :-2], p[1:-1, 2:], p[2:, 1:-1], a
    o = np.empty((h * 2, w * 2), a.dtype)
    o[::2, ::2] = np.where((D == B) & (B != F) & (D != H), D, E)
    o[::2, 1::2] = np.where((B == F) & (B != D) & (F != H), F, E)
    o[1::2, ::2] = np.where((D == H) & (D != B) & (H != F), D, E)
    o[1::2, 1::2] = np.where((H == F) & (D != H) & (B != F), F, E)
    return o


def tourne(g, angle, ech=1.):
    """Rotation « RotSprite » (agrandi x8 en pixel-art, tourné, réduit) : garde des pixels nets. angle > 0 = sens des aiguilles
    d'une montre. À réserver à de petits angles ou à des morceaux ; TOUJOURS nettoyer ensuite le contour et le visage à la main."""
    L = sorted(set(g.ravel()) | {'.'})
    a = np.searchsorted(np.array(L), g).astype(np.uint8)
    k = L.index('.')
    n = int(math.ceil(math.hypot(*a.shape))) + 4
    c = np.full((n, n), k, np.uint8)
    y0, x0 = (n - a.shape[0]) // 2, (n - a.shape[1]) // 2
    c[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
    for _ in range(3):
        c = _x2(c)
    N = n * 8
    M = cv2.getRotationMatrix2D((N / 2 - .5, N / 2 - .5), -angle, ech)
    c = cv2.warpAffine(c, M, (N, N), flags=cv2.INTER_NEAREST, borderValue=int(k))
    b = c.reshape(n, 8, n, 8).transpose(0, 2, 1, 3).reshape(n, n, 64)
    cnt = np.stack([(b == i).sum(-1) for i in range(len(L))], -1).astype(float)
    if '#' in L:
        cnt[..., L.index('#')] *= 1.25          # le contour noir ne doit pas s'effilocher
    cnt[..., k] *= .98
    return serre(np.array(L)[cnt.argmax(-1)])


class Toile:
    """Grille de dessin. (0, 0) en haut à gauche, x vers la droite, y vers le bas."""

    def __init__(c, w=48, h=48):
        c.g = np.full((h, w), '.')

    def met(c, g, x, y, sous=False):
        """Pose une grille avec son coin haut-gauche en (x, y). sous=True : seulement là où c'est encore vide (derrière)."""
        H, W = c.g.shape
        for j in range(g.shape[0]):
            for i in range(g.shape[1]):
                v = g[j, i]
                if v != '.' and 0 <= y + j < H and 0 <= x + i < W and (not sous or c.g[y + j, x + i] == '.'):
                    c.g[y + j, x + i] = v
        return c

    def dessine(c, x, y, bloc):
        """Retouche à la main : bloc ASCII posé en (x, y). Espace = ne pas toucher ; « . » = effacer ; lettre = couleur."""
        for j, l in enumerate(bloc.strip('\n').split('\n')):
            for i, v in enumerate(l):
                if v != ' ' and 0 <= y + j < c.g.shape[0] and 0 <= x + i < c.g.shape[1]:
                    c.g[y + j, x + i] = v
        return c

    def px(c, *p):
        """px((x, y, 'R'), …) : pixels isolés."""
        for x, y, v in p:
            c.g[y, x] = v
        return c

    def ligne(c, pts, v, ep=1):
        """Ligne brisée de couleur v."""
        m = np.zeros(c.g.shape, np.uint8)
        cv2.polylines(m, [np.array(pts, np.int32)], False, 1, ep)
        c.g[m > 0] = v
        return c

    def remplit(c, pts, v):
        """Polygone plein de couleur v."""
        m = np.zeros(c.g.shape, np.uint8)
        cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
        c.g[m > 0] = v
        return c

    def contour(c, epais=False):
        """Ajoute le contour noir manquant AUTOUR de la silhouette (là où un pixel coloré touche le vide)."""
        g = np.pad(c.g, 1, constant_values='.')
        pl = (g != '.') & (g != '#')
        v = np.zeros_like(pl)
        v[1:] |= pl[:-1]; v[:-1] |= pl[1:]; v[:, 1:] |= pl[:, :-1]; v[:, :-1] |= pl[:, 1:]
        g[v & (g == '.')] = '#'
        c.g = g
        return c

    def nettoie(c):
        """Enlève les pixels isolés (aucun voisin plein sur 8) et bouche les trous d'un seul pixel vide."""
        g = np.pad(c.g, 1, constant_values='.')
        pl = (g != '.').astype(np.uint8)
        n = cv2.filter2D(pl, -1, np.ones((3, 3)), borderType=cv2.BORDER_CONSTANT) - pl
        g[(pl == 1) & (n == 0)] = '.'
        g[(pl == 0) & (n == 8)] = '#'
        c.g = g[1:-1, 1:-1]
        return c


# ------------------------------------------------------------------ registre
POSES = {}


def pose(planche, nom, desc, refs=(), touche=None, frappe=None):
    """touche = (x, y) : point du corps qui REÇOIT le coup ; frappe = (x, y) : bout du poing/pied qui DONNE le coup.
    Coordonnées dans la grille finie (celle qu'affiche `lettres erzon nom`)."""
    def d(f):
        if (planche, nom) in POSES:
            raise ValueError(f'pose en double : {planche} {nom}')
        POSES[planche, nom] = dict(f=f, desc=desc, refs=refs, touche=touche, frappe=frappe, fichier=f.__globals__.get('__file__', ''))
        return f
    return d


_faites = {}


def grille(planche, nom):
    """Grille finie d'une pose déjà déclarée (pour en dériver une autre : ventre2 à partir de ventre1)."""
    if (planche, nom) not in _faites:
        c = POSES[planche, nom]['f']()
        _faites[planche, nom] = serre(c.g if isinstance(c, Toile) else c)
    return _faites[planche, nom].copy()


def charge():
    for f in sorted(glob.glob(os.path.join(RACINE, 'tools', 'atelier_poses', '*.py'))):
        s = importlib.util.spec_from_file_location('poses_' + os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(s)
        try:
            s.loader.exec_module(m)
        except Exception as e:                       # le fichier d'un autre dessinateur est peut-être en cours d'écriture
            print(f'!! {os.path.basename(f)} : {type(e).__name__} {e}', file=sys.stderr)


def en_image(g, perso):
    o = np.zeros(g.shape + (4,), np.uint8)
    for k, c in _rgb[perso].items():
        o[g == k] = (int(c[2]), int(c[1]), int(c[0]), 255)
    return o


# ------------------------------------------------------------------ contrôles
SEUIL = {'erzo': .88, 'tango': .90}
BORD = {'erzo': '#qdro', 'tango': '#cCndgqmv'}       # couleurs sombres qui servent de contour sur les vraies planches


def mesures(g, p):
    q = np.pad(g, 1, constant_values='.')
    pl = q != '.'
    lab, _ = _composantes(~pl)
    vide = lab == lab[0, 0]
    b = np.zeros_like(pl)
    b[1:] |= vide[:-1]; b[:-1] |= vide[1:]; b[:, 1:] |= vide[:, :-1]; b[:, :-1] |= vide[:, 1:]
    b &= pl
    return (b & np.isin(q, list(BORD[p]))).sum() / max(1, b.sum()), int(pl.sum())


def controle(planche, nom, g=None):
    g = grille(planche, nom) if g is None else g
    p = PERSO[planche]
    e = []
    inc = set(np.unique(g)) - set(PAL[p]) - {'.'}
    if inc:
        e.append(f'lettres hors palette : {sorted(inc)}')
    q = np.pad(g, 1, constant_values='.')
    pl = q != '.'
    k, _ = mesures(g, p)
    if k < SEUIL[p]:
        e.append(f'contour troué : {k:.0%} des pixels de bord sont sombres (vraies images : {SEUIL[p]:.0%} au moins)')
    lab, n = _composantes(pl)
    t = sorted([(lab == i).sum() for i in range(1, n + 1)], reverse=True)
    if len(t) > 1:
        e.append(f'{len(t)} morceaux séparés : {t}')
    trous, m = _composantes(~pl)
    t = [(trous == i).sum() for i in range(1, m + 1)]
    if sum(1 for v in t if v <= 2) > 5:              # les vraies images en ont 1 ou 2, jamais plus de 6
        e.append(f'{sum(1 for v in t if v <= 2)} mini-trou(s) transparents dans le corps')
    aire = pl.sum()
    if not 420 <= aire <= 1000:
        e.append(f'surface {aire} px (les vraies poses font 480 à 800 px)')
    if max(g.shape) > (60 if g.shape[0] <= 24 else 56):         # étendu au sol, dreads et jambes comprises : jusqu'à 60
        e.append(f'taille {g.shape[1]}x{g.shape[0]} : trop grand')
    return e


def _composantes(m):
    n, lab = cv2.connectedComponents(m.astype(np.uint8), connectivity=8 if m[0, 0] == 0 else 4)
    return lab, n - 1


# ------------------------------------------------------------------ sorties
def assemble(ecrire=True, seules=None):
    """Range toutes les poses sur leurs planches. ecrire=False : renvoie {planche: (image, boîtes)} sans toucher aux fichiers."""
    out = {}
    mem = {}
    for pla in ('erzon', 'tangon'):
        noms = [n for q, n in POSES if q == pla and (seules is None or f'{pla}:{n}' in seules)]
        S = []
        for n in noms:
            try:
                S.append((n, en_image(grille(pla, n), PERSO[pla])))
            except Exception as e:
                print(f'!! {pla} {n} : {type(e).__name__} {e}', file=sys.stderr)
        if not S:
            continue
        W = 900
        x = y = 2
        h = 0
        pos = []
        for n, im in S:
            if x + im.shape[1] + 2 > W:
                x, y, h = 2, y + h + 2, 0
            pos.append((x, y))
            x += im.shape[1] + 2
            h = max(h, im.shape[0])
        P = np.zeros((y + h + 2, W, 4), np.uint8)
        B = []
        for k, ((n, im), (x, y)) in enumerate(zip(S, pos)):
            P[y:y + im.shape[0], x:x + im.shape[1]] = im
            B.append(dict(x=x, y=y, w=im.shape[1], h=im.shape[0], area=int((im[..., 3] > 0).sum()), id=n if n.startswith('r') else 'r' + n,
                          row=0, k=k, nom=n, description=POSES[pla, n]['desc'],
                          **{c: list(POSES[pla, n][c]) for c in ('touche', 'frappe') if POSES[pla, n][c]}))
        mem[pla] = P, {b['id']: b for b in B}
        if not ecrire:
            continue
        d = os.path.join(SPR, pla)
        os.makedirs(d, exist_ok=True)
        t = os.path.join(d, f'.tmp{os.getpid()}.png')
        cv2.imwrite(t, P)
        os.replace(t, os.path.join(d, 'sheet_rgba.png'))
        t = os.path.join(d, f'.tmp{os.getpid()}.json')
        json.dump(dict(sheet='sheet_rgba.png', size=[P.shape[1], P.shape[0]], rows=1, boxes=B), open(t, 'w'), ensure_ascii=False, indent=1)
        os.replace(t, os.path.join(d, 'boxes.json'))
        out[pla] = len(S)
    if ecrire:
        print('assemblé :', out)
    return mem


def montre(sortie, noms, ech=10, larg=1900, fond=(200, 205, 200)):
    """Chaque pose à côté de ses vraies images de référence (cadre bleu = vraie image de la planche)."""
    cases = []
    for (pla, n), q in POSES.items():
        if noms and n not in noms and f'{pla}:{n}' not in noms:
            continue
        p = PERSO[pla]
        cases.append((f'{pla} {n}', en_image(grille(pla, n), p), False))
        for r in q['refs']:
            cle, i = r.split(':') if ':' in r else ({'erzon': 'erzo', 'tangon': 'tangoc'}[pla], r)
            im, b = _planche(cle)
            z = b[i if i.startswith('r') else 'r' + i]
            cases.append((f'vraie {cle} {i}', im[z['y']:z['y'] + z['h'], z['x']:z['x'] + z['w']], True))
    rangs, x, r = [], 0, []
    for t, im, v in cases:
        w = max(im.shape[1] * ech, 120) + 16
        if x + w > larg and r:
            rangs.append(r)
            r, x = [], 0
        r.append((t, im, v))
        x += w
    rangs.append(r)
    H = [max(im.shape[0] for _, im, _ in r) * ech + 30 for r in rangs]
    o = np.full((sum(H), larg, 3), fond, np.uint8)
    y = 0
    for r, h in zip(rangs, H):
        x = 6
        for t, im, v in r:
            z = cv2.resize(im, None, fx=ech, fy=ech, interpolation=cv2.INTER_NEAREST)
            y1 = y + h - 4 - z.shape[0]
            q = o[y1:y1 + z.shape[0], x:min(larg, x + z.shape[1])]
            a = z[:, :q.shape[1], 3:] > 127
            q[:] = np.where(a, z[:, :q.shape[1], :3], q)
            cv2.putText(o, t, (x, y + 16), 0, .5, (170, 60, 0) if v else (0, 0, 190), 1, 16)
            if v:
                cv2.rectangle(o, (x - 3, y1 - 3), (x + z.shape[1] + 2, y1 + z.shape[0] + 1), (200, 120, 40), 1)
            x += max(z.shape[1], 120) + 16
        y += h
    cv2.imwrite(sortie, o, [1, 92])
    print(sortie, o.shape)


def apercu(sortie, *q, sol=None):
    """Une pose dans le vrai décor, à la vraie échelle du film : apercu(sortie, 'tangoc:7_2', 'erzon:ventre1').
    Deux persos = le premier frappe le second (contact au pixel). Un seul = posé dans la cour."""
    sys.path.insert(0, RACINE)
    from engine import compo as C
    from engine import compo_plans as CP
    mem = assemble(False, set(q))                    # en mémoire : rien n'est écrit, plusieurs dessinateurs à la fois
    vraie = C.planche
    C.planche = CP.planche = lambda k: mem[k] if k in mem else vraie(k)
    contact, course = CP.contact, CP.course
    S = C.Image(1280, 720, 0, 30, 'apercu', 0)
    S.cam = C.Cam(960, 640, 1.6, 0)
    course(S, 0, hor=700, lignes=False)
    S.cam = C.Cam()
    q = [x.split(':') for x in q]
    sens = {'erzo': -1, 'erzon': -1}
    if len(q) == 1:
        (k, i), = q
        S.perso(k, i, 960, 560, 18, vers=sens.get(k, 1), ombre=sol)
    else:
        (ka, ia), (kv, iv) = q
        v = -sens.get(kv, 1)
        xa = 620 if v > 0 else 1300
        xv, yv, X, Y = contact(ka, ia, xa, 560, 18, v, kv, iv, -v, yv=560, prof=3)
        S.eclat(X, Y, 330, 4, 'feu', 0, tenu=9)
        S.perso(kv, iv, xv, yv, 18, vers=-v)
        S.perso(ka, ia, xa, 560, 18, vers=v)
    cv2.imwrite(sortie, S.finit(), [1, 92])
    print(sortie)


def ecrit(g):
    print('    ' + ''.join(str(i // 10) if i % 10 == 0 else ' ' for i in range(g.shape[1])))
    print('    ' + ''.join(str(i % 10) for i in range(g.shape[1])))
    for j, l in enumerate(g):
        print(f'{j:3d} ' + ''.join(l))


def principal(a):
    c = a[0] if a else ''
    if c == 'lettres':
        for i in a[2:]:
            print(f'--- {a[1]} {i}')
            if a[1] in ('erzon', 'tangon') and not POSES:
                charge()
            ecrit(grille(a[1], i) if (a[1], i) in POSES else src(a[1], i))
        return
    charge()
    if c == 'assemble':
        assemble()
    elif c == 'montre':
        montre(a[1], a[2:])
    elif c == 'apercu':
        apercu(a[1], *a[2:])
    elif c == 'controle':
        ko = 0
        for (pla, n) in POSES:
            if len(a) > 1 and n not in a[1:]:
                continue
            try:
                e = controle(pla, n)
            except Exception as x:
                e = [f'{type(x).__name__} {x}']
            ko += bool(e)
            print(('KO ' if e else 'ok ') + f'{pla} {n}' + ''.join(f'\n     - {v}' for v in e))
        print(f'{ko} pose(s) à revoir sur {len(POSES)}')
    else:
        print(__doc__)


if __name__ == '__main__':
    principal(sys.argv[1:])
