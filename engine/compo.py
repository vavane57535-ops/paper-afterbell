"""Compositeur de plans du film 3 (refait de zéro).

Principe (étudié sur la vidéo de référence « Metallix ») : un combat = une suite de PLANS COMPOSÉS À LA MAIN.
Chaque plan est un petit tableau animé : un fond qui défile, une ou deux poses FORTES tirées des planches, une
seule idée, et tout ce qui bouge autour (lignes, rayons, éclats, fumée, poussière) porte la vitesse. Les gros
coups sont TENUS à l'écran. Rien ici ne simule des acteurs dans une scène : tout est placé image par image.

Repère : écran virtuel 1920x1080, y vers le bas. `S.t` = image dans le plan, `S.n` = durée du plan.
La caméra (`S.cam`) translate/zoome/penche tout ce qui est dessiné ensuite, avec parallaxe `p`.
"""
import json
import math
import os
from functools import lru_cache

import cv2
import numpy as np

cv2.setNumThreads(1)
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(RACINE, 'assets', 'sprites')
DEC = os.path.join(RACINE, 'assets', 'decors3')
TAU = math.tau

# ------------------------------------------------------------------ couleurs (R, V, B)
BLANC = (255, 255, 255)
NOIR = (0, 0, 0)
ROUGE = (255, 60, 30)
ORANGE = (255, 150, 40)
CYAN = (60, 215, 255)
BLEU = (50, 110, 255)
VERT = (70, 255, 90)
CREME = (244, 232, 204)


# ------------------------------------------------------------------ courbes
def clamp(v, a=0., b=1.):
    return a if v < a else b if v > b else v


def _e(u, mode):
    if mode == 'lin':
        return u
    if mode == 'out':            # part vite, se pose
        return 1 - (1 - u) ** 3
    if mode == 'out5':
        return 1 - (1 - u) ** 5
    if mode == 'in':             # accélère
        return u ** 3
    if mode == 'in2':
        return u * u
    if mode == 's':
        return u * u * (3 - 2 * u)
    if mode == 'dos':            # dépasse un peu puis revient
        c = 1.9
        return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
    if mode == 'pas':
        return 0. if u < 1 else 1.
    return u


def kf(t, *cles):
    """Interpolation par images clés : kf(t, (0, a), (6, b, 'out'), (12, c, 'in')). Valeurs = nombres ou tuples."""
    if t <= cles[0][0]:
        return cles[0][1]
    for k0, k1 in zip(cles, cles[1:]):
        if t <= k1[0]:
            u = (t - k0[0]) / max(1e-6, k1[0] - k0[0])
            u = _e(u, k1[2] if len(k1) > 2 else 's')
            a, b = k0[1], k1[1]
            if isinstance(a, (tuple, list)):
                return tuple(x + (y - x) * u for x, y in zip(a, b))
            return a + (b - a) * u
    return cles[-1][1]


def alea(*g):
    h = 2166136261
    for v in g:
        for c in str(v).encode():
            h = ((h ^ c) * 16777619) & 0xffffffff
    return np.random.default_rng(h)


def bgr(c):
    return (int(c[2]), int(c[1]), int(c[0]))


# ------------------------------------------------------------------ sprites
ALIAS = {'faux': 'evan2'}                      # faux Evan : Evan aux yeux rouges


@lru_cache(None)
def planche(cle):
    if os.environ.get('COMPO_ESSAI') and not os.path.exists(os.path.join(SPR, ALIAS.get(cle, cle))):
        return planche('tango0')
    if cle in ALIAS:
        im, b = planche(ALIAS[cle])
        im = im.copy()
        q = im.astype(np.int16)
        m = (q[..., 1] > q[..., 2] + 50) & (q[..., 1] > q[..., 0] + 50) & (q[..., 3] > 127)
        im[m] = (24, 34, 255, 255)
        return im, b
    d = json.load(open(os.path.join(SPR, cle, 'boxes.json')))
    im = cv2.imread(os.path.join(SPR, cle, 'sheet_rgba.png'), cv2.IMREAD_UNCHANGED)
    return im, {b['id']: b for b in d['boxes']}


# images de planche qui ne sont pas des poses (textes, flèches) ou qui montrent un perso la tête en bas
INTERDIT = {'evan2': {f'r52_{i}' for i in range(6, 20)} | {f'r45_{i}' for i in (8, 9)} | {'r28_0', 'r28_8', 'r40_1', 'r36_13'}
            | {'r53_4', 'r53_5', 'r53_10', 'r44_3', 'r44_11', 'r44_12', 'r30_18', 'r30_19', 'r35_18', 'r35_19', 'r35_20', 'r54_16', 'r54_17'},
            'erzo': {'r18_0', 'r8_13', 'r8_14', 'r8_15', 'r12_24', 'r16_2', 'r16_3', 'r16_4', 'r16_5', 'r16_6', 'r18_1'},
            'tangoc': {'r10_10', 'r10_11', 'r10_12', 'r6_0', 'r6_1', 'r6_2', 'r9_0', 'r2_0', 'r2_1', 'r4_6'}}
SENS = {'erzo': -1, 'hypererzo': -1, 'erzon': -1}          # -1 : la planche regarde à gauche


# boîte de la main ÉLOIGNÉE (px de l'image) : elle passe derrière l'adversaire, le reste du corps devant
PROCHE = {('erzon', 'poings1'): (0, 0, 17, 17), ('erzon', 'poings2'): (0, 0, 17, 17)}


@lru_cache(None)
def image(cle, iid):
    """RGBA (BGRA) d'une image de planche, isolée (bord transparent de 1 px), avec ses exceptions."""
    if iid.endswith('~p'):                                        # tout sauf la main éloignée : à dessiner par-dessus l'adversaire
        s = image(cle, iid[:-2]).copy()
        x0, y0, x1, y1 = PROCHE[cle, iid[:-2]]
        s[y0:y1, x0:x1] = 0
        return s
    im, b = planche(cle)
    iid = iid if iid.startswith('r') else 'r' + iid
    if iid in INTERDIT.get(ALIAS.get(cle, cle), ()):
        raise ValueError(f'image interdite : {cle} {iid}')
    q = b[iid]
    s = im[q['y']:q['y'] + q['h'], q['x']:q['x'] + q['w']].copy()
    s[..., 3] = np.where(s[..., 3] > 127, 255, 0)
    s[s[..., 3] == 0] = 0
    return cv2.copyMakeBorder(s, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))


@lru_cache(None)
def corps(cle, iid):
    """(centre x, bas y) du corps en px de planche, centre = médiane des px opaques."""
    if iid.endswith('~p'):
        return corps(cle, iid[:-2])
    a = image(cle, iid)[..., 3] > 0
    ys, xs = np.nonzero(a)
    return float(np.median(xs)), float(ys.max() + 1), float(np.median(ys))


@lru_cache(None)
def pointe(cle, iid, ou='avant', vers=None):
    """Point extrême du dessin (poing, pied) par rapport au centre du corps, en px de planche, APRÈS orientation.
    `vers` = 1 (droite) ou -1 (gauche)."""
    im = image(cle, iid)
    s = SENS.get(cle, 1)
    vers = vers or s
    if vers != s:
        im = im[:, ::-1]
    a = im[..., 3] > 0
    ys, xs = np.nonzero(a)
    cx, cy = float(np.median(xs)), float(np.median(ys))
    d = {'avant': xs * vers, 'arriere': -xs * vers, 'haut': -ys, 'bas': ys}[ou]
    m = d >= d.max() - 3
    return float(xs[m].mean()) - cx, float(ys[m].mean()) - cy


@lru_cache(None)
def bord(cle, iid, vers, dy, cote):
    """Bord du dessin (décalage x depuis le centre du corps, px de planche) du côté `cote` (1 droite, -1 gauche),
    à la hauteur dy (px de planche depuis le centre), une fois le perso tourné vers `vers`."""
    im = image(cle, iid)
    s = SENS.get(cle, 1)
    if (vers or s) != s:
        im = im[:, ::-1]
    a = im[..., 3] > 0
    ys, xs = np.nonzero(a)
    cx, cy = float(np.median(xs)), float(np.median(ys))
    y = int(round(cy + dy))
    for k in (3, 6, 12, 99):
        m = np.abs(ys - y) <= k
        if m.sum() > 3:
            return float(np.percentile(xs[m] * cote, 97)) * cote - cx
    return 0.


def _mat(a, b, c, d, e, f):
    return np.array([[a, b, c], [d, e, f], [0, 0, 1]], np.float64)


def _T(x, y):
    return _mat(1, 0, x, 0, 1, y)


def _S(x, y):
    return _mat(x, 0, 0, 0, y, 0)


def _R(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return _mat(c, -s, 0, s, c, 0)


# ------------------------------------------------------------------ textures radiales
@lru_cache(None)
def _tex(genre):
    n = 512
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / (n / 2)
    if genre == 'halo':
        a = np.clip(1 - r, 0, 1) ** 2
    elif genre == 'boule':          # coeur plein, bord doux
        a = np.clip((1 - r) / .35, 0, 1) ** 1.3
    elif genre == 'sphere':         # onde de choc : vide au centre, blanche au bord
        a = np.where(r < .86, .85 * (r / .86) ** 7, .85 * np.clip((1 - r) / .14, 0, 1))
    elif genre == 'anneau':
        a = np.exp(-((r - .88) / .045) ** 2) + .35 * np.exp(-((r - .80) / .09) ** 2)
    else:
        raise KeyError(genre)
    a[r >= 1] = 0
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)


@lru_cache(None)
def _dec(nom):
    p = os.path.join(DEC, nom + '.png')
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if im is None:
        if os.environ.get('COMPO_ESSAI'):      # plaque pas encore peinte : un damier pour régler les plans
            im = np.zeros((300, 3840, 4), np.uint8)
            im[..., :3], im[..., 3] = 120 + 40 * (len(nom) % 3), 255
            im[:, ::240, :3] = 60
            if 'dessus' in nom or 'mur' in nom:
                im = np.full((2048, 2048, 3), 130, np.uint8)
                im[::128], im[:, ::128] = 80, 80
            return im
        raise FileNotFoundError(p)
    return im


@lru_cache(48)
def plaque(nom, ech=1., flou=0, teinte=None, double=True):
    """Plaque de décor mise à l'échelle (1 = px virtuel), floutée (px, ou (fx, fy)), teintée, doublée en X."""
    im = _dec(nom)
    if ech != 1.:
        im = cv2.resize(im, None, fx=ech, fy=ech, interpolation=cv2.INTER_AREA if ech < 1 else cv2.INTER_LINEAR)
    a = im.shape[2] == 4
    if a:
        im = im.astype(np.float32)
        im[..., :3] *= im[..., 3:] / 255.
        im = im.astype(np.uint8)
    if flou:
        fx, fy = flou if isinstance(flou, tuple) else (flou, flou)
        im = cv2.copyMakeBorder(im, 0, 0, min(400, im.shape[1] // 4), min(400, im.shape[1] // 4), cv2.BORDER_WRAP)
        pad = min(400, (im.shape[1]) // 6 if False else min(400, im.shape[1] // 4))
        im = cv2.blur(im, (max(1, int(fx) | 1), max(1, int(fy) | 1)))
        im = cv2.blur(im, (max(1, int(fx) | 1), max(1, int(fy) | 1)))
        p0 = (im.shape[1] - int(round(_dec(nom).shape[1] * ech))) // 2
        im = im[:, p0:p0 + int(round(_dec(nom).shape[1] * ech))]
    if teinte:
        (c, k, lum) = teinte
        f = im.astype(np.float32)
        al = f[..., 3:4] / 255. if a else 1.
        f[..., :3] = f[..., :3] * lum * (1 - k) + np.array(bgr(c), np.float32) * k * al
        im = np.clip(f, 0, 255).astype(np.uint8)
    if double:
        im = np.concatenate([im, im], 1)
    return im


class Cam:
    __slots__ = ('x', 'y', 'z', 'r')

    def __init__(s, x=960., y=540., z=1., r=0.):
        s.x, s.y, s.z, s.r = x, y, z, r


class Image:
    """Une image de film en cours de composition."""

    def __init__(S, W=1920, H=1080, t=0, n=30, graine='', N=0):
        S.W, S.H, S.R = W, H, H / 1080.
        S.t, S.n, S.u, S.N, S.g = t, n, t / max(1, n - 1), N, graine
        S.im = np.zeros((H, W, 3), np.uint8)
        S.cam = Cam()
        S.secx = S.secy = 0.
        S.remplace = None
        S.eclat_bloom = .55
        S.chroma = 0.
        S.st = []                    # sous-titres
        S.vig = .28
        S.zfin, S.rfin = 1., 0.      # zoom et roulis de l'image finie

    # --------------------------------------------------------------- caméra
    def m(S, p=1.):
        c = S.cam
        z = 1 + (c.z - 1) * p if p < 1 else c.z * (1 + (p - 1) * .5 * (c.z - 1)) if p > 1 else c.z
        return _S(S.R, S.R) @ _T(960, 540) @ _R(c.r) @ _S(z, z) @ _T(-960 - (c.x - 960) * p, -540 - (c.y - 540) * p)

    def ecran(S, x, y, p=1.):
        v = S.m(p) @ np.array([x, y, 1.])
        return v[0], v[1]

    def _ech(S, p=1.):
        M = S.m(p)
        return math.hypot(M[0, 0], M[1, 0])

    # --------------------------------------------------------------- mélanges
    def _add(S, masque, coul, k=1.):
        """Ajoute `coul` pondérée par un masque uint8 (pleine image, ou demi-résolution)."""
        if masque.shape[:2] != (S.H, S.W):
            masque = cv2.resize(masque, (S.W, S.H), interpolation=cv2.INTER_LINEAR)
        c = [cv2.convertScaleAbs(masque, alpha=k * v / 255.) for v in bgr(coul)]
        S.im = cv2.add(S.im, cv2.merge(c))

    def _mix(S, masque, coul, k=1.):
        """Couvre avec `coul` selon le masque : reste coloré même sur un fond clair."""
        if masque.shape[:2] != (S.H, S.W):
            masque = cv2.resize(masque, (S.W, S.H), interpolation=cv2.INTER_LINEAR)
        x0, y0, w, h = cv2.boundingRect(masque)
        if not w:
            return
        z = S.im[y0:y0 + h, x0:x0 + w]
        a = masque[y0:y0 + h, x0:x0 + w].astype(np.float32)[..., None] * (min(1., k) / 255.)
        z[:] = (z * (1 - a) + np.array(bgr(coul), np.float32) * a).astype(np.uint8)

    def _pose(S, rgba, M, al=1., interp=cv2.INTER_NEAREST, premult=False, add=False, flou=None):
        """Dessine une image BGRA avec la matrice 3x3 M (px source -> px écran)."""
        h, w = rgba.shape[:2]
        c = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], np.float64)
        mg = 2 if not flou else int(max(abs(flou[0]), abs(flou[1])) * S.R) + 4
        x0, x1 = int(max(0, math.floor(c[0].min()) - mg)), int(min(S.W, math.ceil(c[0].max()) + mg))
        y0, y1 = int(max(0, math.floor(c[1].min()) - mg)), int(min(S.H, math.ceil(c[1].max()) + mg))
        if x1 - x0 < 1 or y1 - y0 < 1:
            return
        A = (_T(-x0, -y0) @ M)[:2]
        # centre du pixel : décale d'un demi-pixel source
        A = (np.vstack([A, [0, 0, 1]]) @ _T(.5, .5))[:2] - np.array([[0, 0, .5], [0, 0, .5]])
        p = cv2.warpAffine(rgba, A, (x1 - x0, y1 - y0), flags=interp, borderMode=cv2.BORDER_CONSTANT)
        p = p.astype(np.float32)
        if not premult:
            p[..., :3] *= p[..., 3:] * (1 / 255.)
        if flou:
            L = max(2, int(math.hypot(*flou) * S.R))
            k = np.zeros((L | 1, L | 1), np.float32)
            ct = (L | 1) // 2
            dx, dy = flou[0] * S.R / 2, flou[1] * S.R / 2
            cv2.line(k, (int(round(ct - dx)), int(round(ct - dy))), (int(round(ct + dx)), int(round(ct + dy))), 1.)
            p = cv2.filter2D(p, -1, k / k.sum(), borderType=cv2.BORDER_CONSTANT)
        if al < 1:
            p *= al
        z = S.im[y0:y1, x0:x1]
        if add:
            z[:] = cv2.add(z, np.clip(p[..., :3], 0, 255).astype(np.uint8))
        else:
            z[:] = np.clip(z * (1 - p[..., 3:] * (1 / 255.)) + p[..., :3] + .5, 0, 255).astype(np.uint8)

    # --------------------------------------------------------------- persos
    def perso(S, cle, iid, x, y, e, vers=None, rot=0., sx=1., sy=1., anc='c', al=1., teinte=None, plat=None, lum=1.,
              etire=None, flou=None, p=1., lueur=None, contour=None, ombre=None):
        """Pose un sprite. (x, y) = centre du corps (anc='c') ou pieds (anc='p'). e = px virtuels par px de planche.
        vers = 1 droite / -1 gauche. etire = (angle°, facteur) : étirement de vitesse. lueur = (couleur, rayon, force).
        ombre = y du sol : ombre portée elliptique."""
        im = image(cle, iid)
        cx, by, cy = corps(cle, iid)
        s = SENS.get(cle, 1)
        f = 1 if (vers or s) == s else -1
        ay = by if anc == 'p' else cy
        M = _T(x, y) @ _R(rot)
        if etire:
            a, k = etire
            M = _T(x, y) @ _R(a) @ _S(k, 1 / math.sqrt(k)) @ _R(-a) @ _R(rot)
        M = S.m(p) @ M @ _S(e * sx * f, e * sy) @ _T(-cx, -ay)
        if ombre is not None:
            haut = max(0., ombre - (y if anc == 'p' else y + (by - cy) * e * sy))
            k = clamp(1 - haut / 700.)
            S.ombre(x, ombre, 15 * e * (.6 + .4 * k), al=.42 * k, p=p)
        if teinte or plat or lum != 1.:
            g = im.astype(np.float32)
            a = g[..., 3:] > 0
            if plat:
                g[..., :3] = np.array(bgr(plat), np.float32) * a
            else:
                g[..., :3] *= lum
                if teinte:
                    g[..., :3] = (g[..., :3] * (1 - teinte[1]) + np.array(bgr(teinte[0]), np.float32) * teinte[1]) * a
            im = np.clip(g, 0, 255).astype(np.uint8)
        if lueur:
            S._halo_sprite(im, M, *lueur)
        if contour:
            g = im.copy()
            g[..., :3] = np.array(bgr(contour), np.uint8)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                S._pose(g, M @ _T(dx, dy), al)
        S._pose(im, M, al, flou=flou)
        return M

    def _halo_sprite(S, im, M, coul, ray, force=1.):
        q = 6
        w, h = S.W // q, S.H // q
        A = (_S(1 / q, 1 / q) @ M)[:2]
        a = cv2.warpAffine(im[..., 3], A, (w, h), flags=cv2.INTER_LINEAR)
        r = max(1, int(ray * S.R / q))
        a = cv2.dilate(a, np.ones((r | 1, r | 1), np.uint8))
        a = cv2.GaussianBlur(a, (0, 0), max(1., r * .8))
        S._add(a, coul, force)

    def trainee_persos(S, cle, iids, pos, e, n=4, al=.45, coul=None, vers=None, **kw):
        """Images fantômes : pos(k) -> (x, y) il y a k images ; iids(k) -> image."""
        for k in range(n, 0, -1):
            x, y = pos(k)
            S.perso(cle, iids(k), x, y, e, vers=vers, al=al * (1 - k / (n + 1)), teinte=(coul, .75) if coul else None, **kw)

    def ombre(S, x, y, r, al=.4, p=1.):
        M = S.m(p) @ _T(x, y) @ _S(r / 256., r * .26 / 256.) @ _T(-256, -256)
        t = _tex('boule')
        g = np.zeros((512, 512, 4), np.uint8)
        g[..., 3] = t
        S._pose(g, M, al, interp=cv2.INTER_LINEAR)

    # --------------------------------------------------------------- décors
    def fond(S, nom, ox=0., y=0., ech=1., p=.2, flou=0, teinte=None, base=None, al=1.):
        """Plaque défilante. ox = défilement (px virtuels) ; y = haut de la plaque, ou base = bas de la plaque."""
        im = plaque(nom, ech, flou, teinte)
        w = im.shape[1] // 2
        if base is not None:
            y = base - im.shape[0]
        M = S.m(p)
        # décale d'un nombre entier de tuiles pour couvrir l'écran
        gauche = 960 + (S.cam.x - 960) * p - 1300 / max(.2, min(S.cam.z, 1.))
        dx = -(ox % w)
        while dx > gauche:
            dx -= w
        while dx + w < gauche:
            dx += w
        n = 0
        while True:
            A = (M @ _T(dx + n * 2 * w, y))
            if im.shape[2] == 3:
                if n == 0 and al >= 1:
                    S.im = cv2.warpAffine(im, A[:2], (S.W, S.H), dst=S.im, flags=cv2.INTER_LINEAR,
                                          borderMode=cv2.BORDER_TRANSPARENT)
                else:
                    cv2.warpAffine(im, A[:2], (S.W, S.H), dst=S.im, flags=cv2.INTER_LINEAR,
                                   borderMode=cv2.BORDER_TRANSPARENT)
            else:
                S._pose(im, A, al, interp=cv2.INTER_LINEAR, premult=True)
            n += 1
            if dx + n * 2 * w > gauche + 2600 / max(.2, min(S.cam.z, 1.)):
                break

    def objet(S, nom, x, y, ech=1., anc='b', rot=0., al=1., p=1., teinte=None, flou=0, sx=1., sy=1.):
        """Décor posé (non répété) : (x, y) = milieu du bas (anc 'b') ou centre ('c')."""
        im = plaque(nom, 1., flou, teinte, False)
        h, w = im.shape[:2]
        M = S.m(p) @ _T(x, y) @ _R(rot) @ _S(ech * sx, ech * sy) @ _T(-w / 2, -h if anc == 'b' else -h / 2)
        S._pose(im, M, al, interp=cv2.INTER_LINEAR if ech * S.R > .6 else cv2.INTER_AREA, premult=im.shape[2] == 4) \
            if im.shape[2] == 4 else cv2.warpAffine(im, M[:2], (S.W, S.H), dst=S.im, flags=cv2.INTER_LINEAR,
                                                    borderMode=cv2.BORDER_TRANSPARENT)

    def sol(S, horizon, ox=0., oz=0., nom='sol_dessus', haut=520., k=1., brume=((214, 226, 236), .9), lum=1., p=1.,
            fuite=960.):
        """Sol en vraie perspective sous la ligne `horizon`. ox, oz = position au sol (px de texture)."""
        q = 2
        w, h = S.W // q, S.H // q
        inv = np.linalg.inv(_S(1 / q, 1 / q) @ S.m(p))
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        vx = (inv[0, 0] * X + inv[0, 1] * Y + inv[0, 2]).astype(np.float32)
        vy = (inv[1, 0] * X + inv[1, 1] * Y + inv[1, 2]).astype(np.float32) - horizon
        ok = vy > .5
        d = haut / np.maximum(vy, .5)
        u = (vx - fuite) * d * k + ox
        v = -d * 1000 * k + oz
        tex = _dec(nom)[..., :3]
        n = tex.shape[0]
        net = cv2.remap(tex, u % n, v % n, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
        dx = _dec_flou(nom)
        f = clamp_arr((d * k - .9) / 1.6)[..., None]
        fl = cv2.remap(dx, (u / 8) % (n // 8), (v / 8) % (n // 8), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        c = (net * (1 - f) + fl.astype(np.float32) * f) * lum
        b = (clamp_arr((d - 1.) / 9.) * brume[1])[..., None]
        c = c * (1 - b) + np.array(bgr(brume[0]), np.float32) * b
        a = ok.astype(np.float32)[..., None]
        if q > 1:
            c = cv2.resize(c, (S.W, S.H), interpolation=cv2.INTER_LINEAR)
            a = cv2.resize(a, (S.W, S.H), interpolation=cv2.INTER_LINEAR)[..., None]
        S.im = np.clip(S.im * (1 - a) + c * a, 0, 255).astype(np.uint8)

    def aplat(S, haut, bas=None):
        """Dégradé vertical plein écran."""
        bas = bas or haut
        g = np.linspace(0, 1, S.H, dtype=np.float32)[:, None, None]
        c = np.array(bgr(haut), np.float32) * (1 - g) + np.array(bgr(bas), np.float32) * g
        S.im[:] = np.broadcast_to(c, (S.H, S.W, 3)).astype(np.uint8)

    def fond_rayons(S, a, b, x=960, y=540, var=0, contraste=1., p=1.):
        """Fond abstrait de corps à corps : stries radiales de `a` (sombre) à `b` (vif) autour de (x, y)."""
        X, Y = S.ecran(x, y, p)
        q = 3
        w, h = S.W // q, S.H // q
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        dx, dy = xx - X / q, yy - Y / q
        ang = ((np.arctan2(dy, dx) / TAU + .5) * 1024).astype(np.float32)
        r = np.hypot(dx, dy) / (h * .9)
        bruit = _bruit_ang(var % 6)
        v = cv2.remap(bruit, ang, np.clip(r * 40, 0, 62).astype(np.float32), cv2.INTER_LINEAR)
        v = clamp_arr(v * contraste * (.35 + .75 * np.clip(r, 0, 1.2)))[..., None]
        c = np.array(bgr(a), np.float32) * (1 - v) + np.array(bgr(b), np.float32) * v
        S.im = cv2.resize(np.clip(c, 0, 255).astype(np.uint8), (S.W, S.H), interpolation=cv2.INTER_LINEAR)

    def fond_stries(S, a, b, v=160, angle=0., t=None):
        """Fond abstrait de très grande vitesse : stries qui défilent (couleurs a sombre -> b vif -> blanc)."""
        t = S.t if t is None else t
        tx = _stries()
        n = tx.shape[1]
        L = _S(S.R, S.R) @ _T(960, 540) @ _R(angle) @ _S(2.4, 2.4) @ _T(-(v * t / 2.4) % n - n, -tx.shape[0] / 2)
        m = cv2.warpAffine(np.concatenate([tx, tx, tx], 1), L[:2], (S.W, S.H), flags=cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_REFLECT)
        lut = np.zeros((256, 1, 3), np.uint8)
        g = np.linspace(0, 1, 256)[:, None]
        A, B = np.array(bgr(a), float), np.array(bgr(b), float)
        k = np.clip(g / .72, 0, 1)
        k2 = np.clip((g - .72) / .28, 0, 1)
        lut[:, 0] = np.clip((A * (1 - k) + B * k) * (1 - k2) + 255 * k2, 0, 255)
        S.im = cv2.applyColorMap(m, lut)

    def voile(S, coul, al):
        if al <= 0:
            return
        S.im = cv2.addWeighted(S.im, 1 - al, np.full_like(S.im, bgr(coul)), al, 0)

    def ton(S, mul=(1., 1., 1.), add=(0, 0, 0), cont=1.):
        """Étalonnage de ce qui est déjà dessiné : multiplie (R, V, B), ajoute, contraste autour du gris."""
        a = [m * cont for m in mul]
        b = [v + 118 * (1 - cont) for v in add]
        L = np.stack([np.clip(np.arange(256) * a[i] + b[i], 0, 255) for i in (2, 1, 0)], 1).astype(np.uint8)
        S.im = cv2.LUT(S.im, L[:, None, :])

    def assombrit(S, k):
        S.im = cv2.convertScaleAbs(S.im, alpha=k)

    # --------------------------------------------------------------- lignes et rayons
    def _demi(S):
        return np.zeros((S.H // 2, S.W // 2), np.uint8)

    def rayons(S, x, y, n=34, coul=BLANC, al=.85, r0=150, ep=26, pas=2, var=None, arc=None, p=1., r1=2600):
        """Rayons larges qui partent de (x, y), fins au centre, larges au bord. Redessinés toutes les `pas` images."""
        rg = alea(S.g, 'ray', (S.t // pas) if var is None else var)
        X, Y = S.ecran(x, y, p)
        X, Y = X / 2, Y / 2
        q = S.R / 2
        m = S._demi()
        a0, a1 = arc if arc else (0, 360)
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * (i + rg.uniform(-.45, .45)) / n)
            ra, l = r0 * rg.uniform(.7, 1.9) * q, r1 * q
            w = ep * rg.uniform(.25, 1.3) * q
            ca, sa = math.cos(a), math.sin(a)
            pts = np.array([[X + ca * ra, Y + sa * ra], [X + ca * l - sa * w * 3, Y + sa * l + ca * w * 3],
                            [X + ca * l + sa * w * 3, Y + sa * l - ca * w * 3]])
            cv2.fillPoly(m, [np.round(pts * 16).astype(np.int32)], int(rg.uniform(120, 255)), cv2.LINE_AA, 4)
        S._add(m, coul, al)

    def lignes(S, n=46, angle=0., v=260, al=.8, lon=(160, 800), ep=(1.5, 5), coul=BLANC, bandes=None, p=0.):
        """Lignes de vitesse parallèles (scintillantes). angle 0 = le monde file vers la gauche."""
        m = S._demi()
        ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        rg = alea(S.g, 'lig', S.t // 2)
        q = S.R / 2
        for i in range(n):
            a, b = rg.uniform(-1250, 1250), rg.uniform(-700, 700) * (1 if not angle else 1.6)
            if bandes and not any(u <= b <= w for u, w in bandes):
                continue
            a -= (S.t % 2) * v * .8
            L, w = rg.uniform(*lon), max(1, rg.uniform(*ep) * q * 2)
            x0, y0 = 960 + a * ca - b * sa, 540 + a * sa + b * ca
            x1, y1 = x0 + L * ca, y0 + L * sa
            cv2.line(m, (int(x0 * q * 16), int(y0 * q * 16)), (int(x1 * q * 16), int(y1 * q * 16)),
                     int(rg.uniform(90, 255)), max(1, int(round(w / 1.6))), cv2.LINE_AA, 4)
        S._add(m, coul, al)

    def concentration(S, x, y, n=70, r=430, al=.8, coul=BLANC, ep=9, p=1.):
        """Lignes fines qui convergent vers (x, y) en laissant un trou de rayon r (plongées, plans larges)."""
        rg = alea(S.g, 'con', S.t // 2)
        X, Y = S.ecran(x, y, p)
        q = S.R / 2
        m = S._demi()
        for i in range(n):
            a = TAU * (i + rg.uniform(-.5, .5)) / n
            ra = r * rg.uniform(.85, 2.1) * q
            w = ep * rg.uniform(.3, 1.2) * q
            ca, sa = math.cos(a), math.sin(a)
            l = 2400 * q
            pts = np.array([[X / 2 + ca * ra, Y / 2 + sa * ra], [X / 2 + ca * l - sa * w * 4, Y / 2 + sa * l + ca * w * 4],
                            [X / 2 + ca * l + sa * w * 4, Y / 2 + sa * l - ca * w * 4]])
            cv2.fillPoly(m, [np.round(pts * 16).astype(np.int32)], int(rg.uniform(110, 255)), cv2.LINE_AA, 4)
        S._add(m, coul, al)

    def cone(S, x0, y0, x1, y1, w0, w1, coul, al=.8, coeur=.45, p=1.):
        """Traînée de lumière d'un perso rapide : de (x0, y0) (queue) à (x1, y1) (perso)."""
        X0, Y0 = S.ecran(x0, y0, p)
        X1, Y1 = S.ecran(x1, y1, p)
        z = S._ech(p)
        L = math.hypot(X1 - X0, Y1 - Y0) + 1e-6
        nx, ny = -(Y1 - Y0) / L, (X1 - X0) / L
        for k, (c, g) in enumerate(((coul, 1.), (BLANC, coeur))):
            if g <= 0:
                continue
            m = S._demi()
            N = 10
            for i in range(N):
                u0, u1 = i / N, (i + 1) / N
                a0, a1 = (w0 + (w1 - w0) * u0) * g * z / 2, (w0 + (w1 - w0) * u1) * g * z / 2
                q = [[X0 + (X1 - X0) * u0 + nx * a0, Y0 + (Y1 - Y0) * u0 + ny * a0],
                     [X0 + (X1 - X0) * u1 + nx * a1, Y0 + (Y1 - Y0) * u1 + ny * a1],
                     [X0 + (X1 - X0) * u1 - nx * a1, Y0 + (Y1 - Y0) * u1 - ny * a1],
                     [X0 + (X1 - X0) * u0 - nx * a0, Y0 + (Y1 - Y0) * u0 - ny * a0]]
                cv2.fillPoly(m, [np.round(np.array(q) * 8).astype(np.int32)], int(255 * (.08 + .92 * u1 ** 1.4)),
                             cv2.LINE_8, 4)
            a1 = w1 * g * z / 2                               # tête arrondie : jamais de bout carré visible
            if a1 > 2:
                cv2.ellipse(m, (int(X1 * 8), int(Y1 * 8)), (int(a1 * .8 * 8), int(a1 * 8)), math.degrees(math.atan2(Y1 - Y0, X1 - X0)),
                            -90, 90, 255, -1, cv2.LINE_8, 4)
            (S._mix if k == 0 else S._add)(m, c, al * (1. if k == 0 else .7))

    def arc_trainee(S, pts, w, coul, al=.8, coeur=.4, p=1.):
        """Traînée le long d'une courbe (liste de points, la fin = le perso)."""
        P = np.array([S.ecran(x, y, p) for x, y in pts]) / 2
        z = S._ech(p) / 2
        for c, g in ((coul, 1.), (BLANC, coeur)):
            m = S._demi()
            n = len(P)
            for i in range(n - 1):
                u = (i + 1) / (n - 1)
                cv2.line(m, tuple(np.round(P[i] * 16).astype(int)), tuple(np.round(P[i + 1] * 16).astype(int)),
                         int(255 * u ** 1.3), max(1, int(w * g * z * (.15 + .85 * u))), cv2.LINE_AA, 4)
            m = cv2.GaussianBlur(m, (0, 0), 1.2)
            (S._mix if g == 1. else S._add)(m, c, al)

    # --------------------------------------------------------------- lumières et ondes
    def lumiere(S, x, y, r, coul=BLANC, al=1., genre='halo', sx=1., sy=1., rot=0., p=1.):
        M = S.m(p) @ _T(x, y) @ _R(rot) @ _S(r * sx / 256., r * sy / 256.) @ _T(-256, -256)
        t = _tex(genre)
        c = M @ np.array([[0, 512, 512, 0], [0, 0, 512, 512], [1, 1, 1, 1]], float)
        x0, x1 = int(max(0, c[0].min() - 1)), int(min(S.W, c[0].max() + 2))
        y0, y1 = int(max(0, c[1].min() - 1)), int(min(S.H, c[1].max() + 2))
        if x1 <= x0 or y1 <= y0:
            return
        m = cv2.warpAffine(t, (_T(-x0, -y0) @ M)[:2], (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
        z = S.im[y0:y1, x0:x1]
        z[:] = cv2.add(z, cv2.merge([cv2.convertScaleAbs(m, alpha=al * v / 255.) for v in bgr(coul)]))

    def onde(S, x, y, r, al=1., coul=BLANC, p=1.):
        S.lumiere(x, y, r, coul, al, 'sphere', p=p)

    def anneau_sol(S, x, y, r, al=.9, coul=CREME, plat=.26, p=1.):
        S.lumiere(x, y, r, coul, al, 'anneau', sy=plat, p=p)

    def ting(S, x, y, r=260, coul=CYAN, al=1., rot=0., p=1.):
        """Éclat d'objectif : étoile fine + traînée horizontale."""
        S.lumiere(x, y, r * 2.6, coul, al * .9, 'halo', sy=.045, rot=rot, p=p)
        S.lumiere(x, y, r * 1.6, BLANC, al, 'halo', sy=.022, rot=rot, p=p)
        S.lumiere(x, y, r * .9, BLANC, al * .8, 'halo', sx=.05, rot=rot, p=p)
        S.lumiere(x, y, r * .55, coul, al, 'halo', p=p)

    def eclairs(S, x, y, r, coul=CYAN, n=4, var=None, al=1., ep=5, p=1.):
        """Arcs électriques : 2 images allumés, 2 éteints ; redessinés à chaque allumage."""
        k = S.t // 4 if var is None else var
        if var is None and S.t % 4 > 1:
            return
        rg = alea(S.g, 'ecl', k)
        m = S._demi()
        q = S._ech(p) / 2
        X, Y = S.ecran(x, y, p)
        for i in range(n):
            a = rg.uniform(0, TAU)
            px, py = X / 2 + math.cos(a) * r * .25 * q, Y / 2 + math.sin(a) * r * .25 * q
            for j in range(rg.integers(5, 9)):
                a += rg.uniform(-1.1, 1.1)
                l = r * rg.uniform(.12, .3) * q
                nx, ny = px + math.cos(a) * l, py + math.sin(a) * l
                cv2.line(m, (int(px * 16), int(py * 16)), (int(nx * 16), int(ny * 16)), 255,
                         max(1, int(ep * q * rg.uniform(.6, 1.3))), cv2.LINE_AA, 4)
                px, py = nx, ny
        g = cv2.GaussianBlur(m, (0, 0), max(1.5, 7 * S.R))
        S._add(g, coul, al * 1.6)
        S._add(m, BLANC, al)

    # --------------------------------------------------------------- effets en gros pixels
    def _pix(S, x, y, w, h, q, dessin, al=1., rot=0., p=1., sx=1., sy=1.):
        """Dessine en basse résolution (1 case = q px virtuels), dans le style des sprites."""
        a = np.zeros((max(2, int(h / q)), max(2, int(w / q)), 4), np.uint8)
        dessin(a)
        hh, ww = a.shape[:2]
        M = S.m(p) @ _T(x, y) @ _R(rot) @ _S(q * sx, q * sy) @ _T(-ww / 2, -hh / 2)
        S._pose(a, M, al)

    def eclat(S, x, y, r, t, coul='feu', var=0, dur=13, dirn=None, p=1., q=7, tenu=0):
        """Éclat d'impact en pixels : étoile déchiquetée blanche/jaune/orange qui s'ouvre et part en morceaux.
        dirn = angle (°) de la gerbe si le coup a un sens."""
        t0 = t
        if tenu and t > 3:                  # reste ouvert `tenu` images, en vibrant, avant de se défaire
            var = var * 31 + int(min(t, 3 + tenu)) // 3
            t = 3. if t < 3 + tenu else t - tenu
        if t < 0 or t >= dur:
            return
        pal = {'feu': ((214, 78, 20), (255, 158, 32), (255, 226, 120), (255, 255, 246)),
               'bleu': ((20, 74, 214), (40, 160, 255), (150, 230, 255), (250, 255, 255)),
               'vert': ((14, 120, 30), (50, 220, 60), (180, 255, 150), (250, 255, 246)),
               'sable': ((120, 92, 66), (176, 146, 110), (226, 208, 172), (250, 244, 226)),
               'violet': ((86, 30, 170), (170, 80, 255), (226, 170, 255), (255, 250, 255))}[coul]
        u = t / dur
        g = _e(clamp((t + 1.6) / 5.), 'out')
        rg = alea(S.g, 'eclat', var, int(x), int(y))
        n = 17
        an = [(i + rg.uniform(-.4, .4)) * TAU / n for i in range(n)]
        lo = [rg.uniform(.5, 1.) for _ in range(n)]
        if dirn is not None:
            d = math.radians(dirn)
            lo = [l * (.45 + .75 * max(0., math.cos(a - d)) ** 1.5 + (.25 if abs(math.sin(a - d)) > .9 else 0)) for l, a in zip(lo, an)]
        w = r * 2.5
        c = w / q / 2

        def des(a):
            for k, (co, f) in enumerate(((pal[0], 1.), (pal[1], .93), (pal[2], .78), (pal[3], .64))):
                f2 = f * g - (.0 if k < 2 else u * .75)
                if f2 <= .05:
                    continue
                pts = []
                for i in range(n):
                    R = r * lo[i] * f2 / q
                    pts.append((c + math.cos(an[i]) * R, c + math.sin(an[i]) * R))
                    b = an[i] + TAU / n / 2
                    R2 = r * .34 * f2 / q
                    pts.append((c + math.cos(b) * R2, c + math.sin(b) * R2))
                cv2.fillPoly(a, [np.round(pts).astype(np.int32)], (*bgr(co), 255))
            if t > 3:                       # s'ouvre par le milieu
                cv2.circle(a, (int(c), int(c)), int(r * .92 * _e(clamp((t - 3) / (dur - 4)), 'out') / q), (0, 0, 0, 0), -1)
            for i in range(26):             # morceaux projetés
                b = rg.uniform(0, TAU) if dirn is None or rg.random() < .3 else math.radians(dirn) + rg.normal(0, .5)
                R = r * (.35 + 1.0 * _e(clamp((t + 1) / dur), 'out')) * rg.uniform(.5, 1.05) / q
                s = max(0, int(round(rg.uniform(1, 4.2) * (1 - u) * 7 / q)))
                if t > 1 and s > 0:
                    R *= 1 + .02 * (t0 - t)
                    X, Y = int(c + math.cos(b) * R), int(c + math.sin(b) * R)
                    cv2.rectangle(a, (X, Y), (X + s, Y + max(0, s - 1)), (*bgr(pal[1 + int(rg.integers(0, 3))]), 255), -1)
        S._pix(x, y, w, w, q, des, p=p)

    def fumee(S, x, y, r, t, dur=26, coul='creme', var=0, n=16, etal=1., mont=.25, dirn=None, p=1., q=7, plat=1.):
        """Nuage en gros pixels, 3 tons, qui gonfle vite puis se troue. dirn = angle si la fumée part d'un côté."""
        if t < 0 or t >= dur:
            return
        pal = {'creme': ((176, 148, 118), (226, 208, 176), (250, 242, 222)),
               'gris': ((96, 96, 108), (156, 158, 170), (214, 216, 224)),
               'noir': ((26, 24, 32), (58, 56, 68), (104, 102, 116)),
               'brun': ((92, 66, 48), (150, 116, 84), (204, 174, 136)),
               'vert': ((22, 84, 40), (60, 160, 70), (170, 236, 150))}[coul]
        u = t / dur
        rg = alea(S.g, 'fum', var, int(x), int(y))
        W = r * 4.4
        H = W * plat if plat < 1 else W
        cx, cy = W / q / 2, H / q / 2
        g = _e(clamp((t + 1) / (dur * .55)), 'out')
        B = []
        for i in range(n):
            a = rg.uniform(0, TAU) if dirn is None else math.radians(dirn) + rg.normal(0, .55)
            d = rg.uniform(.15, 1.) * r * 1.25 * etal * g
            b = rg.uniform(.28, .62) * r * (.45 + .55 * g) * (1 - .55 * max(0., u - .45) / .55)
            B.append((cx + math.cos(a) * d / q, cy + (math.sin(a) * d * plat - mont * r * u * 1.4) / q, b / q,
                      rg.uniform(.35, .8), rg.uniform(-.5, .5), rg.uniform(-.5, .5)))

        def des(a):
            for X, Y, b, *_ in B:
                cv2.circle(a, (int(X), int(Y)), max(1, int(b)), (*bgr(pal[0]), 255), -1)
            for X, Y, b, *_ in B:
                cv2.circle(a, (int(X - b * .1), int(Y - b * .16)), max(1, int(b * .84)), (*bgr(pal[1]), 255), -1)
            for X, Y, b, *_ in B:
                cv2.circle(a, (int(X - b * .22), int(Y - b * .34)), max(1, int(b * .52)), (*bgr(pal[2]), 255), -1)
            if u > .42:                       # se troue
                f = (u - .42) / .58
                for X, Y, b, s, ox, oy in B:
                    cv2.circle(a, (int(X + ox * b), int(Y + oy * b)), int(b * f * (.7 + s)), (0, 0, 0, 0), -1)
        S._pix(x, y, W, H, q, des, p=p)

    def debris(S, x, y, t, n=14, v=26, var=0, coul=((150, 140, 134), (112, 104, 102), (186, 176, 166)), g=1.6, dirn=-90,
               ouv=70, taille=(10, 34), p=1., sol=None):
        """Éclats de pierre : polygones à contour noir qui tournent et retombent."""
        if t < 0:
            return
        rg = alea(S.g, 'deb', var, int(x), int(y))
        z = S._ech(p)
        for i in range(n):
            a = math.radians(dirn + rg.uniform(-ouv, ouv))
            vi = v * rg.uniform(.4, 1.25)
            px, py = x + math.cos(a) * vi * t, y + math.sin(a) * vi * t + .5 * g * t * t
            s = rg.uniform(*taille)
            ro = rg.uniform(0, 6) + t * rg.uniform(-.35, .35)
            if sol is not None and py > sol:
                py, ro = sol, ro * 0 + i
            X, Y = S.ecran(px, py, p)
            k = rg.integers(4, 7)
            pts = [(X + math.cos(ro + j * TAU / k) * s * z * rg.uniform(.6, 1.), Y + math.sin(ro + j * TAU / k) * s * z * rg.uniform(.6, 1.)) for j in range(k)]
            q = np.round(np.array(pts)).astype(np.int32)
            cv2.fillPoly(S.im, [q], bgr(coul[i % len(coul)]))
            cv2.polylines(S.im, [q], True, (20, 16, 18), max(1, int(3 * z)))

    def bloc(S, x, y, s, ro=0., var=0, ep=.45, lum=1., p=1.):
        """Bloc de pavage qui flotte : contour irrégulier, texture de la cour, tranche sombre en dessous."""
        rg = alea('bloc', var)
        n = int(rg.integers(6, 9))
        P = np.array([(x + math.cos(ro + i * TAU / n) * s * rg.uniform(.78, 1.12), y + math.sin(ro + i * TAU / n) * s * rg.uniform(.66, .95)) for i in range(n)])
        P = np.array([S.ecran(*q, p) for q in P])
        S.dalle(P, s * ep * S._ech(p), var, lum)

    def dalle(S, P, ep, var=0, lum=1.):
        """Polygone écran P (px) texturé en pavage, avec une tranche de hauteur ep dessous."""
        P = np.asarray(P, np.float32)
        D = P + np.array([0, ep], np.float32)
        o = max(2, int(6 * S.R))
        for a, b in zip(range(len(P)), list(range(1, len(P))) + [0]):
            q = np.round(np.array([P[a], P[b], D[b], D[a]])).astype(np.int32)
            cv2.fillPoly(S.im, [q], bgr([v * lum for v in (112, 88, 80)]))
        cv2.polylines(S.im, [np.round(D).astype(np.int32)], True, bgr((38, 26, 30)), o, cv2.LINE_AA)
        for a, b in zip(range(len(P)), list(range(1, len(P))) + [0]):
            q = np.round(np.array([P[a], P[b], D[b], D[a]])).astype(np.int32)
            cv2.fillPoly(S.im, [q], bgr([v * lum for v in (112, 88, 80)]))
        x0, y0 = np.floor(P.min(0)).astype(int)
        x1, y1 = np.ceil(P.max(0)).astype(int) + 1
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(S.W, x1), min(S.H, y1)
        if X1 > X0 and Y1 > Y0:
            t = _dec('sol_dessus')
            c = max(120, int(420 * min(1., (x1 - x0) / (400 * S.R))))
            u, v = (var * 397) % (2048 - c), (var * 613) % (2048 - c)
            g = cv2.resize(t[v:v + c, u:u + c, :3], (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
            g = cv2.convertScaleAbs(g, alpha=.86 * lum)
            m = np.zeros((y1 - y0, x1 - x0), np.uint8)
            cv2.fillPoly(m, [np.round(P - [x0, y0]).astype(np.int32)], 255, cv2.LINE_AA)
            a = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None].astype(np.float32) / 255
            z = S.im[Y0:Y1, X0:X1]
            z[:] = (z * (1 - a) + g[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * a).astype(np.uint8)
        cv2.polylines(S.im, [np.round(P).astype(np.int32)], True, bgr((38, 26, 30)), o, cv2.LINE_AA)

    def etincelles(S, x, y, t, n=26, v=42, coul=(255, 214, 90), var=0, dur=14, dirn=None, ouv=180, p=1.):
        if t < 0 or t > dur:
            return
        rg = alea(S.g, 'eti', var, int(x), int(y))
        z = S._ech(p)
        for i in range(n):
            a = math.radians((0 if dirn is None else dirn) + rg.uniform(-ouv, ouv))
            vi = v * rg.uniform(.3, 1.2)
            d = vi * (1 - .9 ** (t + 1)) * 9
            d0 = vi * (1 - .9 ** max(0, t - .6)) * 9
            A, B = S.ecran(x + math.cos(a) * d, y + math.sin(a) * d, p), S.ecran(x + math.cos(a) * d0, y + math.sin(a) * d0, p)
            e = max(1, int(rg.uniform(3, 9) * z * (1 - t / dur)))
            cv2.line(S.im, (int(A[0]), int(A[1])), (int(B[0]), int(B[1])), bgr(coul if i % 3 else BLANC), e)

    def aura(S, x, y, w, h, coul='vert', al=1., var=0, p=1., q=8, vent=0., pas=2, rot=0.):
        """Aura à pointes (flammes en gros pixels), redessinée toutes les `pas` images. (x, y) = centre."""
        pal = {'vert': ((16, 130, 40), (60, 235, 80), (190, 255, 170), (250, 255, 246)),
               'bleu': ((20, 90, 220), (40, 190, 255), (170, 240, 255), (252, 255, 255)),
               'feu': ((190, 40, 14), (255, 120, 24), (255, 214, 90), (255, 252, 230))}[coul]
        rg = alea(S.g, 'aura', var, S.t // pas)
        n = 22
        W, H = w * 2.6, h * 2.6
        cx, cy = W / q / 2, H / q / 2

        def des(a):
            sp = []
            for i in range(n):
                b = (i + rg.uniform(-.3, .3)) * TAU / n
                up = max(0., -math.sin(b))
                sp.append((b, (.82 + .45 * up ** 2) * rg.uniform(.72, 1.18)))
            for k, (co, f) in enumerate(zip(pal, (1., .86, .7, .5))):
                pts = []
                for i, (b, l) in enumerate(sp):
                    X = math.cos(b) * w * .62 * l * f + vent * max(0., l - .7) * w
                    Y = math.sin(b) * h * .62 * l * f - h * .06
                    pts.append((cx + X / q, cy + Y / q))
                    b2 = b + TAU / n / 2
                    pts.append((cx + math.cos(b2) * w * .40 * f / q, cy + math.sin(b2) * h * .42 * f / q))
                cv2.fillPoly(a, [np.round(pts).astype(np.int32)], (*bgr(co), 255))
        S._pix(x, y, W, H, q, des, al, p=p, rot=rot)

    def fissures(S, x, y, r, var=0, n=9, ep=7, al=.9, plat=1., g=1., p=1., coul=(22, 16, 22)):
        """Fissures qui partent de (x, y) ; g = avancement 0-1."""
        rg = alea(S.g, 'fis', var)
        z = S._ech(p)
        for i in range(n):
            a = (i + rg.uniform(-.35, .35)) * TAU / n
            px, py, l = x, y, 0.
            L = r * rg.uniform(.55, 1.) * g
            while l < L:
                a += rg.uniform(-.5, .5)
                s = r * rg.uniform(.08, .16)
                nx, ny = px + math.cos(a) * s, py + math.sin(a) * s * plat
                A, B = S.ecran(px, py, p), S.ecran(nx, ny, p)
                cv2.line(S.im, (int(A[0]), int(A[1])), (int(B[0]), int(B[1])), bgr(coul), max(1, int(ep * z * (1 - .75 * l / L))), cv2.LINE_AA)
                px, py, l = nx, ny, l + s

    def croissant(S, x, y, r, a0, a1, ep=90, coul=BLANC, al=.9, p=1., plat=1.):
        """Trace d'un membre qui fauche : croissant de l'angle a0 (queue, fine) à a1 (tête, large), en degrés."""
        N = 18
        ext, inn = [], []
        for i in range(N + 1):
            u = i / N
            a = math.radians(a0 + (a1 - a0) * u)
            w = ep * u ** .8 * (1 - max(0., u - .92) * 9)
            for l, R in ((ext, r + w * .5), (inn, r - w * .5)):
                l.append(S.ecran(x + math.cos(a) * R, y + math.sin(a) * R * plat, p))
        for c, f, k in ((coul, 1., al), (BLANC, .45, al)):
            m = S._demi()
            E = np.array(ext)
            I = np.array(inn)
            mid = (E + I) / 2
            q = np.concatenate([mid + (E - mid) * f, (mid + (I - mid) * f)[::-1]]) / 2
            cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            S._add(m, c, k)

    def partage(S, fa, fb, haut=1120, bas=800, bord=16, coul=NOIR):
        """Écran coupé en diagonale : fa à gauche, fb à droite (haut/bas = x de la coupe)."""
        ims = []
        for f in (fa, fb):
            s = Image(S.W, S.H, S.t, S.n, S.g + f.__name__, S.N)
            f(s)
            ims.append(s.im)
        m = np.zeros((S.H, S.W), np.uint8)
        cv2.fillPoly(m, [np.round(np.array([(0, 0), (haut * S.R, 0), (bas * S.R, S.H), (0, S.H)])).astype(np.int32)], 255, cv2.LINE_AA)
        a = m[..., None].astype(np.float32) / 255.
        S.im = (ims[0] * a + ims[1] * (1 - a)).astype(np.uint8)
        cv2.line(S.im, (int(haut * S.R), 0), (int(bas * S.R), S.H), bgr(coul), max(2, int(bord * S.R)), cv2.LINE_AA)

    # --------------------------------------------------------------- images d'impact (remplacent toute l'image)
    def blanc(S):
        S.remplace = lambda: S.im.fill(255)

    def noir_trace(S, x0, y0, x1, y1, var=0, etoile=True, ep=230, coul=BLANC):
        """Noir + trajectoire du coup en blanc, terminée (ou non) par une étoile."""
        def f():
            S.im.fill(0)
            rg = alea(S.g, 'ntr', var, S.t)
            X0, Y0, X1, Y1 = [v * S.R for v in (x0, y0, x1, y1)]
            L = math.hypot(X1 - X0, Y1 - Y0) + 1e-6
            nx, ny = -(Y1 - Y0) / L, (X1 - X0) / L
            for i in range(7):
                o = rg.uniform(-1, 1) * ep * S.R * (.15 if i == 0 else 1.05)
                w = ep * S.R * (.5 if i == 0 else rg.uniform(.05, .2))
                k = 1. if i == 0 else rg.uniform(.55, .92)
                ex, ey = X0 + (X1 - X0) * k, Y0 + (Y1 - Y0) * k
                pts = [(X0 + nx * (o * 2.2 - w), Y0 + ny * (o * 2.2 - w)), (X0 + nx * (o * 2.2 + w), Y0 + ny * (o * 2.2 + w)),
                       (ex + nx * (o * .5 + w * .25), ey + ny * (o * .5 + w * .25)), (ex + nx * (o * .5 - w * .25), ey + ny * (o * .5 - w * .25))]
                cv2.fillPoly(S.im, [np.round(pts).astype(np.int32)], bgr(coul), cv2.LINE_AA)
            if etoile:
                S._etoile_blanche(X1, Y1, ep * 1.25 * S.R, rg, coul)
        S.remplace = f

    def _etoile_blanche(S, X, Y, r, rg, coul=BLANC, n=15):
        pts = []
        for i in range(n * 2):
            a = i * TAU / (2 * n) + rg.uniform(-.06, .06)
            R = r * (rg.uniform(.75, 1.5) if i % 2 == 0 else .48)
            pts.append((X + math.cos(a) * R, Y + math.sin(a) * R))
        cv2.fillPoly(S.im, [np.round(pts).astype(np.int32)], bgr(coul), cv2.LINE_AA)

    def noir_etoile(S, x, y, r=420, var=0, coul=BLANC, inv=False):
        def f():
            S.im.fill(255 if inv else 0)
            S._etoile_blanche(x * S.R, y * S.R, r * S.R, alea(S.g, 'net', var, S.t), NOIR if inv else coul, 19)
        S.remplace = f

    def gris_etoile(S, x, y, var=0, sombre=False, coul=(232, 234, 255)):
        """Gris + grande étoile en X + arc : l'impact « moyen »."""
        def f():
            rg = alea(S.g, 'gri', var, S.t)
            h, w = S.H // 4, S.W // 4
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            X, Y = x * S.R, y * S.R
            r = np.hypot(xx - X / 4, yy - Y / 4) / (h * 1.0)
            ang = ((np.arctan2(yy - Y / 4, xx - X / 4) / TAU + .5) * 1024).astype(np.float32)
            b = cv2.remap(_bruit_ang(int(var) % 6), ang, np.clip(r * 30, 0, 62).astype(np.float32), cv2.INTER_LINEAR)
            v = np.clip((.62 if not sombre else .32) - r * .42 + (b - .5) * .28 * np.clip(r, 0, 1), .02, .95)
            S.im = cv2.resize(cv2.merge([(v * k).astype(np.uint8) for k in (255, 246, 244)]), (S.W, S.H))
            m = np.zeros((S.H, S.W), np.uint8)
            a0 = rg.uniform(0, 180)
            for i, da in enumerate((0, 38, 96)):
                a = math.radians(a0 + da + rg.uniform(-8, 8))
                w_ = (15, 8, 11)[i] * S.R
                ca, sa = math.cos(a) * 2400 * S.R, math.sin(a) * 2400 * S.R
                nx, ny = -math.sin(a) * w_, math.cos(a) * w_
                for s in (1, -1):
                    pts = [(X + nx, Y + ny), (X - nx, Y - ny), (X + s * ca, Y + s * sa)]
                    cv2.fillPoly(m, [np.round(pts).astype(np.int32)], 255, cv2.LINE_AA)
            d = rg.uniform(0, 360)
            cv2.ellipse(m, (int(X), int(Y)), (int(430 * S.R), int(430 * S.R)), d, 0, 215, 255, max(2, int(13 * S.R)), cv2.LINE_AA)
            S._add(cv2.GaussianBlur(m, (0, 0), 9 * S.R), (190, 196, 255), 1.)
            S._add(m, BLANC, 1.)
        S.remplace = f

    def seuil(S, k=.5, inv=False):
        def f():
            g = cv2.cvtColor(S.im, cv2.COLOR_BGR2GRAY)
            v = cv2.threshold(g, int(k * 255), 255, cv2.THRESH_BINARY_INV if inv else cv2.THRESH_BINARY)[1]
            S.im = cv2.merge([v, v, v])
        S.remplace = f

    def negatif(S, coul=None):
        def f():
            S.im = 255 - S.im
            if coul:
                g = cv2.cvtColor(S.im, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255.
                S.im = np.clip(np.array(bgr(coul), np.float32) * g * 1.7, 0, 255).astype(np.uint8)
        S.remplace = f

    def silhouettes(S, liste, x=960, larg=(120, 560), sol=860, fond=NOIR, cone=BLANC):
        """Noir, cône de lumière qui tombe du haut, persos en aplat noir. liste = [(cle, id, x, y, e, vers, rot)]."""
        def f():
            S.im[:] = np.array(bgr(fond), np.uint8)
            a, b = larg
            pts = [((x - b) * S.R, 0), ((x + b) * S.R, 0), ((x + a) * S.R, sol * S.R), ((x + a * .4) * S.R, S.H),
                   ((x - a * .4) * S.R, S.H), ((x - a) * S.R, sol * S.R)]
            cv2.fillPoly(S.im, [np.round(pts).astype(np.int32)], bgr(cone), cv2.LINE_AA)
            rg = alea(S.g, 'sil', S.t)
            for i in range(6):
                s = -1 if i % 2 else 1
                X = x + s * a * rg.uniform(1., 2.6)
                q = [((x + s * a * .8) * S.R, S.H), ((x + s * a * 1.3) * S.R, S.H), (X * S.R, (sol - rg.uniform(60, 330)) * S.R)]
                cv2.fillPoly(S.im, [np.round(q).astype(np.int32)], bgr(cone), cv2.LINE_AA)
            c = S.cam
            S.cam = Cam()
            for cl, i, xx, y, e, vers, rot in liste:
                S.perso(cl, i, xx, y, e, vers=vers, rot=rot, plat=NOIR if fond == NOIR else cone)
            S.cam = c
        S.remplace = f

    # --------------------------------------------------------------- secousse, texte, fin
    def secoue(S, t, A, dur=14, diag=False):
        """Tremblement alterné d'une image à l'autre, amorti. t = images depuis l'impact, A en px virtuels."""
        if t < 0 or t >= dur:
            return
        a = A * (1 - t / dur)
        S.secx += a * (1 if t % 2 else -1) * .8
        S.secy += a * ((-1 if t % 2 else 1) if diag else (1 if (t // 2) % 2 else -1))

    def titre(S, txt, coul=BLANC, y=965):
        S.st.append((txt, coul, y))

    def finit(S):
        if S.remplace:
            S.remplace()
        else:
            if S.eclat_bloom > 0:
                q = cv2.resize(S.im, (S.W // 6, S.H // 6), interpolation=cv2.INTER_AREA)
                q = cv2.subtract(q, (178, 178, 178))
                q = cv2.GaussianBlur(q, (0, 0), 9 * S.R)
                S.im = cv2.addWeighted(S.im, 1., cv2.resize(q, (S.W, S.H), interpolation=cv2.INTER_LINEAR), S.eclat_bloom * 1.7, 0)
            if S.chroma > .4:
                d = int(round(S.chroma * S.R))
                if d:
                    b, g, r = cv2.split(S.im)
                    S.im = cv2.merge([np.roll(b, -d, 1), g, np.roll(r, d, 1)])
            if S.secx or S.secy or S.zfin != 1. or S.rfin:
                k = S.zfin * (1 + 2.2 * max(abs(S.secx) / 1920, abs(S.secy) / 1080) + abs(S.rfin) * .012)
                M = _T(S.W / 2 + S.secx * S.R, S.H / 2 + S.secy * S.R) @ _R(S.rfin) @ _S(k, k) @ _T(-S.W / 2, -S.H / 2)
                S.im = cv2.warpAffine(S.im, M[:2], (S.W, S.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            if S.vig > 0:
                S.im = cv2.multiply(S.im, _vignette(S.W, S.H, round(S.vig, 2)), scale=1 / 255.)
        for txt, coul, y in S.st:
            im = _texte(txt, coul, S.H)
            h, w = im.shape[:2]
            x0, y0 = (S.W - w) // 2, min(int(y * S.R - h / 2), S.H - h - int(24 * S.R))
            # ombre douce derrière le texte : lisible même rouge sur rouge
            mx, my = int(120 * S.R), int(70 * S.R)
            X0, X1, Y0, Y1 = max(0, x0 - mx), min(S.W, x0 + w + mx), max(0, y0 - my), min(S.H, y0 + h + my)
            m = np.zeros((Y1 - Y0, X1 - X0), np.float32)
            m[max(0, y0 - Y0 + h // 6):y0 - Y0 + h - h // 6, x0 - X0 + h // 4:x0 - X0 + w - h // 4] = .74
            m = cv2.GaussianBlur(m, (0, 0), 30 * S.R, borderType=cv2.BORDER_CONSTANT)
            z = S.im[Y0:Y1, X0:X1]
            z[:] = (z * (1 - m[..., None])).astype(np.uint8)
            z = S.im[y0:y0 + h, x0:x0 + w]
            a = im[..., 3:].astype(np.float32) / 255.
            z[:] = (z * (1 - a) + im[..., :3] * a).astype(np.uint8)
        return S.im


def clamp_arr(a):
    return np.clip(a, 0, 1)


@lru_cache(None)
def _dec_flou(nom):
    t = _dec(nom)[..., :3]
    p = cv2.resize(t, (t.shape[1] // 8, t.shape[0] // 8), interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(cv2.copyMakeBorder(p, 8, 8, 8, 8, cv2.BORDER_WRAP), (0, 0), 2)[8:-8, 8:-8]


@lru_cache(None)
def _bruit_ang(v):
    rg = np.random.default_rng(100 + v)
    a = np.zeros((64, 1025), np.float32)
    for amp, k in ((.55, 90), (.5, 220), (.35, 512)):
        s = rg.random(k).astype(np.float32)
        l = np.interp(np.linspace(0, k, 1025), np.arange(k + 1), np.append(s, s[0]))
        a += amp * l[None]
    a = (a - a.min()) / (a.max() - a.min())
    a = np.clip((a - .38) * 2.1, 0, 1)
    a *= np.linspace(.55, 1., 64, dtype=np.float32)[:, None]
    return a


@lru_cache(None)
def _stries():
    rg = np.random.default_rng(7)
    h, w = 520, 1600
    a = np.zeros((h, w), np.float32)
    for amp, ey, ex in ((1., 26, 500), (.8, 9, 300), (.6, 3, 160)):
        b = rg.random((h, w)).astype(np.float32)
        b = cv2.blur(cv2.copyMakeBorder(b, ey, ey, ex, ex, cv2.BORDER_WRAP), (ex, ey))[ey:-ey, ex:-ex]
        b = (b - b.mean()) / b.std()
        a += amp * b
    c = 1 - np.abs(np.linspace(-1, 1, h))[:, None] ** 1.4
    a = a * .16 + .28 + c * .5
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)


@lru_cache(None)
def _vignette(W, H, k):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2)) / 1.42
    v = np.clip(1 - k * np.clip(r - .45, 0, 1) ** 1.6 * 2.4, 0, 1) * 255
    return cv2.merge([v.astype(np.uint8)] * 3)


@lru_cache(None)
def _texte(txt, coul, H):
    from PIL import Image as I, ImageDraw, ImageFont
    k = H / 1080.
    f = ImageFont.truetype(os.path.join(RACINE, 'assets/fonts/Montserrat-ExtraBold.ttf'), int(82 * k))
    d = ImageDraw.Draw(I.new('RGBA', (8, 8)))
    o = max(2, int(10 * k))
    maxi = 1640 * k                                   # jamais rogné : 2 lignes si besoin
    if d.textlength(txt, font=f) > maxi:
        m = txt.split(' ')
        i = min(range(1, len(m)), key=lambda i: abs(d.textlength(' '.join(m[:i]), font=f) - d.textlength(' '.join(m[i:]), font=f)))
        txt = ' '.join(m[:i]) + '\n' + ' '.join(m[i:])
    kw = dict(font=f, stroke_width=o, align='center', spacing=int(6 * k))
    b = d.multiline_textbbox((0, 0), txt, **kw)
    im = I.new('RGBA', (int(b[2] - b[0]) + 8, int(b[3] - b[1]) + 8))
    ImageDraw.Draw(im).multiline_text((4 - b[0], 4 - b[1]), txt, fill=(*coul, 255), stroke_fill=(8, 8, 12, 255), **kw)
    a = np.array(im)
    return a[..., [2, 1, 0, 3]]
