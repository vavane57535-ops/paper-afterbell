#!/usr/bin/env python3
"""Peint par programme les plaques de décor du combat (assets/decors3).

    python3 -I tools/peint_decors3.py ciel ville arbres …   (ou « tout », ou « json »)

Aucune image téléchargée, aucune photo, aucune IA : numpy + OpenCV + Pillow, graines fixes.
Couleurs en RVB float32 0..1 ; lumière chaude venant de la droite, ombres lavande.
"""
import sys, json, math, time
from pathlib import Path
import numpy as np
import cv2

cv2.setNumThreads(2)
RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "assets" / "decors3"
F = np.float32
LUM = np.array([0.62, -0.60, 0.50], F)
LUM /= np.linalg.norm(LUM)


# ------------------------------------------------------------------ outils
def c(h):
    """'#rrggbb' -> triplet 0..1"""
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F)


def c255(h):
    return tuple(int(round(float(v) * 255)) for v in c(h))


def mix(a, b, t):
    return a * (1 - t) + b * t


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _poids(n, m, boucle):
    """matrice n×m de B-splines cubiques (interpolation lisse d'une petite grille)"""
    M = np.zeros((n, m), F)
    if boucle:
        u = (np.arange(n) + .5) * m / n
    else:
        u = (np.arange(n) + .5) * (m - 3) / n + 1
    i = np.floor(u).astype(int)
    f = u - i
    w = [(1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6,
         (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6]
    r = np.arange(n)
    for k in range(4):
        np.add.at(M, (r, (i - 1 + k) % m), w[k].astype(F))
    return M


def bruit(h, w, cx, cy=None, graine=0, octaves=1, pers=.5, tx=True, ty=False):
    """bruit lisse, moyenne 0, écart-type 1. cx, cy = taille des taches en px."""
    cy = cy or cx
    rng = np.random.default_rng(graine)
    out = np.zeros((h, w), F)
    amp = tot = 1.0
    tot = 0
    for _ in range(octaves):
        nx = max(2, int(round(w / cx))) if tx else int(np.ceil(w / cx)) + 4
        ny = max(2, int(round(h / cy))) if ty else int(np.ceil(h / cy)) + 4
        g = rng.standard_normal((ny, nx)).astype(F)
        z = _poids(h, ny, ty) @ g @ _poids(w, nx, tx).T
        out += amp * z / 0.48
        tot += amp * amp
        amp *= pers
        cx /= 2
        cy /= 2
        if cx < 1.5 or cy < 1.5:
            break
    return out / math.sqrt(tot)


def rampe(t, stops):
    """t (H,W) -> couleurs ; stops = [(pos, '#hex'), …]"""
    p = [s[0] for s in stops]
    cs = np.stack([c(s[1]) for s in stops])
    lut = np.stack([np.interp(np.linspace(p[0], p[-1], 2048), p, cs[:, k]) for k in range(3)], 1).astype(F)
    i = np.clip((t - p[0]) / (p[-1] - p[0]) * 2047, 0, 2047).astype(np.int32)
    return lut[i]


def paliers(t, n, doux=.35):
    """adoucit un dégradé en n tons peints (transitions larges = doux)"""
    u = np.clip(t, 0, .99999) * n
    k = np.floor(u)
    f = u - k
    return (k + sstep(.5 - doux, .5 + doux, f)) / n


def bord(img, p, tx=True, ty=False):
    img = cv2.copyMakeBorder(img, 0, 0, p, p, cv2.BORDER_WRAP if tx else cv2.BORDER_REFLECT_101)
    return cv2.copyMakeBorder(img, p, p, 0, 0, cv2.BORDER_WRAP if ty else cv2.BORDER_REFLECT_101)


def flou(img, s, sy=None, tx=True, ty=False):
    sy = s if sy is None else sy
    if max(s, sy) < .2:
        return img
    p = int(max(s, sy) * 3) + 2
    ph = min(p, img.shape[0] - 1)
    pw = min(p, img.shape[1] - 1)
    b = cv2.copyMakeBorder(img, 0, 0, pw, pw, cv2.BORDER_WRAP if tx else cv2.BORDER_REFLECT_101)
    b = cv2.copyMakeBorder(b, ph, ph, 0, 0, cv2.BORDER_WRAP if ty else cv2.BORDER_REFLECT_101)
    if min(s, sy) > 9:            # grand flou : calculé en réduit
        k = int(min(s, sy) / 3.5)
        q = cv2.resize(b, (b.shape[1] // k, b.shape[0] // k), interpolation=cv2.INTER_AREA)
        q = cv2.GaussianBlur(q, (0, 0), s * q.shape[1] / b.shape[1], sigmaY=sy * q.shape[0] / b.shape[0])
        b = cv2.resize(q, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_CUBIC)
    else:
        b = cv2.GaussianBlur(b, (0, 0), max(s, .01), sigmaY=max(sy, .01))
    return b[ph:-ph, pw:-pw]


def deforme(img, dx, dy, tx=True, ty=False):
    h, w = img.shape[:2]
    p = int(max(np.abs(dx).max(), np.abs(dy).max())) + 3
    p = min(p, h - 1, w - 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    return cv2.remap(bord(img, p, tx, ty), xx + dx + p, yy + dy + p, cv2.INTER_LINEAR)


def kuwahara(img, r, q=5., tx=True, ty=False, eps=2e-4):
    """filtre « peinture » : aplats doux, bords gardés (secteurs = flous décalés)"""
    nc = 1 if img.ndim == 2 else img.shape[2]
    p = int(r * 3) + 3
    b = bord(img.astype(F), p, tx, ty)
    if nc == 1:
        b = b[..., None]
    g = b[..., :3].mean(2) if nc >= 3 else b[..., 0]
    s = r * .55
    m = cv2.GaussianBlur(b, (0, 0), s)
    if m.ndim == 2:
        m = m[..., None]
    g1 = cv2.GaussianBlur(g, (0, 0), s)
    v = np.maximum(cv2.GaussianBlur(g * g, (0, 0), s) - g1 * g1, 0)
    wv = (1 / (eps + v)) ** (q / 4)
    h, w = img.shape[:2]
    num = np.zeros((h, w, nc), F)
    den = np.zeros((h, w), F)
    for k in range(8):
        a = k * math.pi / 4 + .2
        ox, oy = int(round(r * math.cos(a))), int(round(r * math.sin(a)))
        ww = wv[p + oy:p + oy + h, p + ox:p + ox + w]
        num += m[p + oy:p + oy + h, p + ox:p + ox + w] * ww[..., None]
        den += ww
    num /= den[..., None]
    return num[..., 0] if img.ndim == 2 else num


def touches(img, n, lon, lar, graine, angle=None, opac=.6, gigue=.02, tx=True, ty=False, zone=None, haut=None, bas=None):
    """repeint l'image avec n petites touches de pinceau (ellipses) qui prennent la couleur dessous.
    angle : champ (H,W) en radians ou None (horizontal ± un peu)"""
    h, w = img.shape[:2]
    rng = np.random.default_rng(graine)
    src = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    out = src.copy()
    xs = rng.integers(0, w, n)
    ys = rng.integers(haut or 0, bas or h, n)
    ls = lon * rng.uniform(.5, 1.25, n)
    es = lar * rng.uniform(.5, 1.25, n)
    jit = rng.normal(0, gigue * 255, n)
    da = rng.normal(0, .25, n)
    for i in range(n):
        x, y = int(xs[i]), int(ys[i])
        if zone is not None and zone[y, x] < .5:
            continue
        a = da[i] + (angle[y, x] if angle is not None else 0)
        col = src[y, x].astype(float) + jit[i]
        col = tuple(float(v) for v in np.clip(col, 0, 255))
        ax = (max(1, int(ls[i])), max(1, int(es[i])))
        d = ax[0] + 2
        for ox in ((0, -w, w) if tx else (0,)):
            if x + ox + d < 0 or x + ox - d >= w:
                continue
            for oy in ((0, -h, h) if ty else (0,)):
                if y + oy + d < 0 or y + oy - d >= h:
                    continue
                cv2.ellipse(out, (x + ox, y + oy), ax, math.degrees(a), 0, 360, col, -1, cv2.LINE_AA)
    o = out.astype(F) / 255
    return img * (1 - opac) + o * opac


def saigne(rgb, a, tx=True, ty=False):
    """étend la couleur sous les pixels transparents (pas de liseré au redimensionnement)"""
    out = rgb * a[..., None]
    w = a.copy()
    for s in (1.5, 4, 12, 40, 120):
        n = flou(rgb * a[..., None], s, tx=tx, ty=ty)
        d = flou(a, s, tx=tx, ty=ty)
        k = np.clip(1 - w, 0, 1)
        out += n / np.maximum(d, 1e-4)[..., None] * (k * np.clip(d * 50, 0, 1))[..., None]
        w += k * np.clip(d * 50, 0, 1)
    moy = (rgb * a[..., None]).sum((0, 1)) / max(a.sum(), 1)
    return out + moy * np.clip(1 - w, 0, 1)[..., None]


def propre(rgb, a, tx=True):
    """refait la couleur des pixels de bord à partir de l'intérieur (pas de liseré de fond)"""
    return saigne(rgb, (a > .985).astype(F) * .98 + .02 * a, tx)


def pose(fond, rgb, a):
    a = a[..., None]
    return fond * (1 - a) + rgb * a


def pose_alpha(F1, A1, rgb, a):
    """rgb/a posé par-dessus (F1, A1) ; couleurs non prémultipliées"""
    A = a + A1 * (1 - a)
    R = (rgb * a[..., None] + F1 * (A1 * (1 - a))[..., None]) / np.maximum(A, 1e-5)[..., None]
    return R, A


def sauve(nom, rgb, a=None, tx=True, ty=False):
    SORTIE.mkdir(parents=True, exist_ok=True)
    if a is not None:
        rgb = saigne(np.clip(rgb, 0, 1), np.clip(a, 0, 1), tx, ty)
    r = (np.clip(rgb, 0, 1) * 255 + .5).astype(np.uint8)
    im = cv2.cvtColor(r, cv2.COLOR_RGB2BGR)
    if a is not None:
        im = np.dstack([im, (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)])
    tmp = SORTIE / ("." + nom)
    tmp = SORTIE / ("_tmp_" + nom)
    cv2.imwrite(str(tmp), im, [cv2.IMWRITE_PNG_COMPRESSION, 6])
    tmp.replace(SORTIE / nom)
    print(nom, im.shape, "%.1f Mo" % ((SORTIE / nom).stat().st_size / 1e6), flush=True)


def peinture(img, graine, r=4, var=.012, tx=True, ty=False, teinte=.012):
    """passe « gouache » : aplats doux + petites variations de teinte et de valeur"""
    h, w = img.shape[:2]
    k = kuwahara(img, r, tx=tx, ty=ty)
    v = bruit(h, w, 90, 60, graine, 3, .6, tx, ty) * var
    t = bruit(h, w, 220, 160, graine + 1, 2, .6, tx, ty) * teinte
    k = k + v[..., None] * .8
    k[..., 0] += t
    k[..., 2] -= t
    return k


# ------------------------------------------------------------------ nuages : amas de boules
def _dirs(rng, n, haut=.35):
    """directions 3D sur une demi-sphère tournée vers nous, plutôt vers le haut"""
    d = rng.standard_normal((n * 3, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    d[:, 2] = np.abs(d[:, 2]) * .9
    d[:, 1] -= haut
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return d[d[:, 1] < .45][:n]


def amas(rng, B, x, y, r, z, lum, niveaux=2, n=(9, 7), rap=(.5, .46), rmin=7):
    """boule + boules filles posées sur sa surface (chou-fleur)"""
    B.append((x, y, r, z, lum))
    if niveaux == 0 or r < rmin:
        return
    k = n[0]
    for d in _dirs(rng, k):
        rr = r * rap[0] * rng.uniform(.65, 1.2)
        e = r * .82
        l2 = lum * .62 + .38 * float(np.dot(d, LUM)) + rng.normal(0, .035)
        amas(rng, B, x + d[0] * e, y + d[1] * e, rr, z + d[2] * e, l2, niveaux - 1, n[1:] or (6,), rap[1:] or (.45,), rmin)


def cumulus(rng, cx, base, w, h, tours=3, taille=1., lum0=0., niveaux=2, pic=None, colonne=False):
    """un cumulus d'été : pied plat, tours bourgeonnantes ; renvoie les boules"""
    B = []
    P = []
    px = pic if pic is not None else rng.uniform(-.18, .22)
    P.append((cx + px * w, h, w * rng.uniform(.13, .18)))
    for _ in range(tours - 1):
        P.append((cx + rng.uniform(-.36, .36) * w, h * rng.uniform(.4, .8), w * rng.uniform(.10, .2)))
    if colonne:                 # colonne d'orage : étages de plus en plus étroits, axe qui dérive
        P, ax = [], cx + rng.uniform(-.05, .05) * w
        for hh, ww in ((.30, .44), (.46, .33), (.62, .25), (.78, .185), (.91, .135), (1., .085)):
            P.append((ax, h * hh, w * ww))
            ax += rng.uniform(-.055, .075) * w
        P.append((cx - .30 * w, h * rng.uniform(.38, .5), .11 * w))
        P.append((cx + .31 * w, h * rng.uniform(.30, .44), .12 * w))

    def prof(x):
        v = max(ph * math.exp(-abs((x - p) / pw) ** 2.4 * .7) for p, ph, pw in P)
        v = max(v, h * .26)
        u = abs(x - cx) / (w / 2)
        return v * max(0, 1 - u ** 2.1) ** .72
    R = min(h * .22, w * .13) * taille
    x = cx - w / 2
    while x < cx + w / 2 - R * .35:
        H = prof(x)
        y = 0
        while y < H:
            f = y / max(h, 1)
            r = R * rng.uniform(.62, 1.15) * (1 - .35 * f) * (.5 + .5 * min(1, H / (h * .5)))
            yy = max(0, min(y, H - r * .7))
            lum = lum0 + .30 * (x - cx) / (w / 2) + .50 * (f - .42) + .22 * (yy / max(H, 1) - .5)
            amas(rng, B, x + rng.normal(0, R * .18), base - yy, r, -f * R * 1.6 + rng.normal(0, R * .3), lum, niveaux)
            y += r * rng.uniform(.75, 1.1)
        x += R * rng.uniform(.5, .85)
    return B


def rend_boules(H, W, B, tx=True, part=.52):
    """projette les boules (les plus proches gagnent) -> ton (≈ -1..1) et masque"""
    Z = np.full((H, W), -1e9, F)
    T = np.zeros((H, W), F)
    for x, y, r, z, l in B:
        y0, y1 = max(0, int(y - r)), min(H, int(y + r) + 2)
        if y1 <= y0:
            continue
        for ox in ((0, -W, W) if tx else (0,)):
            x0, x1 = max(0, int(x + ox - r)), min(W, int(x + ox + r) + 2)
            if x1 <= x0:
                continue
            ny = (np.arange(y0, y1, dtype=F)[:, None] - y) / r
            nx = (np.arange(x0, x1, dtype=F)[None] - x - ox) / r
            nz2 = 1 - nx * nx - ny * ny
            nz = np.sqrt(np.maximum(nz2, 0))
            zz = z + nz * r
            m = (nz2 > 0) & (zz > Z[y0:y1, x0:x1])
            if not m.any():
                continue
            t = l * (1 - part * .55) + part * (nx * LUM[0] + ny * LUM[1] + nz * LUM[2])
            Z[y0:y1, x0:x1][m] = zz[m]
            T[y0:y1, x0:x1][m] = t[m]
    return T, (Z > -1e8).astype(F), Z


NUAGE = [(0.00, "#8f9ad6"), (.18, "#a3a9de"), (.34, "#bdbbe6"), (.50, "#d9cfe8"), (.62, "#f1dfe2"),
         (.74, "#fdeeda"), (.87, "#fff8e8"), (1.0, "#fffdf6")]


def nuage_peint(H, W, B, graine, pal=NUAGE, tx=True, defo=1., net=1., pied=None, ech=1., tons=6, contraste=1.):
    """amas de boules -> (rgb, alpha) peint. pied=(y_haut, y_bas) : fondu du bas"""
    T, M, _ = rend_boules(H, W, B, tx)
    # silhouette : bourgeons arrondis, pas de pointes
    Mr = np.clip((flou(M, 5.5 * ech, tx=tx) - .5) * 3.2 * ech + .5, 0, 1)
    # bords et creux irréguliers : on tord le champ avec du bruit
    dx = (bruit(H, W, 60 * ech, None, graine, 3, .6, tx) * 5.5 + bruit(H, W, 13 * ech, None, graine + 2, 2, .6, tx) * 1.1) * defo
    dy = (bruit(H, W, 60 * ech, None, graine + 1, 3, .6, tx) * 5.0 + bruit(H, W, 13 * ech, None, graine + 3, 2, .6, tx) * 1.1) * defo
    # ton étendu hors du masque avant flou
    def etend(s):
        return flou(T * M, s, tx=tx) / np.maximum(flou(M, s, tx=tx), 1e-3)
    t1 = np.where(M > 0, T, etend(6))
    M = Mr
    t2 = etend(26 * ech)
    t = .60 * flou(t1, 1.6 * ech, tx=tx) + .40 * t2
    t = deforme(t, dx, dy, tx)
    m = deforme(M, dx, dy, tx)
    # bords : nets en haut à droite, plus fondus ailleurs
    m1 = np.clip((flou(m, 1.6 * net, tx=tx) - .5) * 1.8 + .5, 0, 1)
    m2 = flou(m, 9 * ech * net, tx=tx)
    m2 = np.clip(m2 * 1.35 - .12, 0, 1)
    fond = sstep(-.9, 1.1, bruit(H, W, 170 * ech, 120 * ech, graine + 7, 2, .6, tx) - 1.4 * (t2 - .1))
    a = mix(m1, m2, fond * .8)
    if pied:
        yy = np.arange(H, dtype=F)[:, None] + bruit(H, W, 150 * ech, 60 * ech, graine + 9, 3, .6, tx) * (pied[1] - pied[0]) * .22
        a = a * (1 - sstep(pied[0], pied[1], yy))
    grand = deforme(etend(80 * ech), dx, dy, tx)
    t2 = deforme(t2, dx, dy, tx)
    fin_ = deforme(flou(t1, 1.6 * ech, tx=tx), dx, dy, tx)
    q = .62 * (fin_ - t2) + 1.15 * (t2 - grand) + .62 * grand
    ech_ = q[m > .5][::97]
    b5, b50, b95 = np.percentile(ech_, (4, 50, 96)) if ech_.size > 50 else (-.3, 0, .3)
    v = np.interp(q, (b5 - (b50 - b5) * .5, b5, b50, b95, b95 + (b95 - b50) * .8), (.02, .62 - .42 * contraste, .62, .62 + .29 * contraste, 1.)).astype(F)
    v = np.clip(v + bruit(H, W, 110 * ech, 70 * ech, graine + 5, 3, .55, tx) * .03, 0, 1)
    v = .45 * v + .55 * paliers(v, tons, .34)
    rgb = rampe(v, pal)
    rgb = kuwahara(rgb, 5 * ech, tx=tx)
    # liseré lumineux côté soleil
    bordh = np.clip(a - np.roll(flou(a, 5 * ech, tx=tx), (int(4 * ech), -int(4 * ech)), (0, 1)), 0, 1)
    rgb = mix(rgb, np.broadcast_to(c("#fffaf0"), rgb.shape), (np.clip(bordh * 1.5, 0, 1) * sstep(-.25, .35, t2))[..., None] * .8)
    return rgb.astype(F), a.astype(F)


def nuage_local(rng, x, base, w, h, tours, graine, ech, H, W, mou=1., taille=1.1, lum=.08, contraste=1.):
    """un nuage isolé peint dans son propre cadre : bas fondu, bords effilochés.
    renvoie (rgb, alpha, x0, y0) à poser avec colle()"""
    mx, my = int(w * .34) + 60, int(h * .55) + 60
    lw, lh = int(w) + 2 * mx, int(h) + 2 * my
    by = lh - my
    B = cumulus(rng, lw / 2, by - h * .10, w, h * .92, tours, taille, lum)
    # traîne basse et plate
    for _ in range(5):
        r = h * rng.uniform(.10, .17)
        B.append((lw / 2 + rng.uniform(-.44, .44) * w, by - r * rng.uniform(.6, 1.4), r, -h * .1, -.15))
    r, a = nuage_peint(lh, lw, B, graine, tx=False, ech=ech, defo=ech * 1.25, net=1.2 * mou, contraste=contraste,
                       pied=(by - h * .24, by + h * .10))
    n = bruit(lh, lw, 95 * ech, 34 * ech, graine + 20, 4, .62, False)
    vo = flou(a, 26 * ech * mou, 9 * ech * mou, tx=False)
    bas = sstep(by - h * .75, by - h * .05, np.arange(lh, dtype=F)[:, None])
    a = np.clip(a - sstep(.6, 2.0, n) * (1 - sstep(.5, 1., vo)) * .75, 0, 1)
    fil = np.clip(vo * 1.5, 0, 1) * sstep(-.2, 1.5, n) * (.25 + .55 * bas)          # filaments autour
    yy, xx = np.mgrid[0:lh, 0:lw].astype(F)
    cadre = sstep(0, 34, xx) * sstep(lw, lw - 34, xx) * sstep(0, 34, yy) * sstep(lh, lh - 34, yy)
    teinte = mix(np.broadcast_to(c("#f4ecf2"), r.shape), np.broadcast_to(c("#cfc8ea"), r.shape), (bas * np.ones((1, lw), F))[..., None] * .8)
    r, a = pose_alpha(teinte, fil * cadre, r, a * cadre)
    return r, a, int(x - lw / 2), int(base - by)


def colle(R, A, r, a, x0, y0):
    """pose (r, a) dans la plaque avec raccord horizontal ; A=None : plaque opaque"""
    H, W = R.shape[:2]
    lh, lw = a.shape
    ya, yb = max(0, y0), min(H, y0 + lh)
    xs = (np.arange(x0, x0 + lw)) % W
    ix = np.ix_(np.arange(ya, yb), xs)
    rr, aa = r[ya - y0:yb - y0], a[ya - y0:yb - y0]
    if A is None:
        R[ix] = pose(R[ix], rr, aa)
    else:
        R[ix], A[ix] = pose_alpha(R[ix], A[ix], rr, aa)


def brume(rgb, coul, q):
    return mix(rgb, np.broadcast_to(c(coul), rgb.shape), q)


def cirrus(H, W, graine, y0, y1, force=.5, tx=True, vague=1.):
    """voiles fins étirés"""
    n = bruit(H, W, 620, 34, graine, 4, .62, tx)
    n = deforme(n, bruit(H, W, 500, 200, graine + 1, 2, .5, tx) * 60 * vague, bruit(H, W, 700, 240, graine + 2, 2, .5, tx) * 46 * vague, tx)
    m = sstep(.35, 2.1, n + bruit(H, W, 900, 260, graine + 3, 1, .5, tx) * .7)
    yy = np.arange(H, dtype=F)[:, None]
    return m * sstep(y0, y0 + (y1 - y0) * .35, yy) * (1 - sstep(y1 - (y1 - y0) * .35, y1, yy)) * force


# ------------------------------------------------------------------ 1. ciel
def degrade_ciel(H, W, stops, graine, amp=18):
    yy = np.arange(H, dtype=F)[:, None] + bruit(H, W, 900, 160, graine, 3, .55) * amp
    g = rampe(yy, stops)
    n = bruit(H, W, 520, 46, graine + 4, 3, .55) * .010
    return g + n[..., None]


def ciel():
    W, H = 3840, 1620
    g = degrade_ciel(H, W, [(0, "#0f6fbf"), (260, "#1f8bd2"), (560, "#3fabe0"), (820, "#76c9ea"), (1020, "#aeddee"),
                            (1160, "#dbe5ea"), (1260, "#fae3d3"), (1370, "#ffdab0"), (1470, "#ffd09c"), (1620, "#ffcfa2")], 11)
    ci = cirrus(H, W, 21, 60, 900, .55)
    g = mix(g, np.broadcast_to(c("#f3fbff"), g.shape), ci[..., None] * .7)
    rng = np.random.default_rng(3)
    # banc lointain, pâle et doré
    B = []
    for x, w, h in ((260, 760, 170), (900, 900, 240), (1700, 820, 170), (2350, 700, 220), (3000, 900, 200), (3560, 700, 260)):
        B += cumulus(rng, x, 1470, w, h, 4, .9, .08)
    r, a = nuage_peint(H, W, B, 31, pied=(1380, 1490), ech=.6, defo=.6)
    r = brume(r, "#ffdcb4", .42)
    g = pose(g, r, a * .88)
    # deuxième plan
    B = []
    for x, w, h, t in ((480, 1150, 430, 4), (1630, 900, 330, 3), (2560, 1000, 380, 4), (3500, 760, 300, 3)):
        B += cumulus(rng, x, 1360, w, h, t, 1., .06)
    r, a = nuage_peint(H, W, B, 41, pied=(1240, 1400), ech=.85, defo=.85)
    yy = np.arange(H, dtype=F)[:, None]
    r = mix(r, np.broadcast_to(c("#ffd9b4"), r.shape), (.16 + .38 * sstep(1100, 1380, yy))[..., None])
    g = pose(g, r, a * .97)
    # grandes masses
    B = []
    for x, y, w, h, t, p in ((3020, 1240, 1500, 940, 5, .06), (1080, 1270, 1180, 660, 4, -.12), (2060, 1180, 520, 250, 3, 0)):
        B += cumulus(rng, x, y, w, h, t, 1., .05, pic=p)
    r, a = nuage_peint(H, W, B, 51, pied=(1090, 1330), ech=1.15, defo=1.25)
    r = mix(r, np.broadcast_to(c("#ffd6b8"), r.shape), (.30 * sstep(900, 1260, yy))[..., None])
    g = pose(g, r, a)
    # petits nuages isolés, en hauteur
    for k, (x, y, w, h, t, e) in enumerate(((430, 470, 560, 150, 4, .8), (1990, 330, 700, 180, 5, .9), (1520, 690, 300, 80, 3, .55), (120, 760, 330, 80, 3, .55),
                                            (2300, 800, 380, 96, 4, .6), (2560, 150, 420, 90, 4, .7), (860, 210, 300, 64, 3, .6))):
        colle(g, None, *nuage_local(rng, x, y, w, h, t, 610 + 7 * k, e, H, W))
    g = peinture(g, 71, 3, .006, teinte=.006)
    sauve("ciel.png", g)


# ------------------------------------------------------------------ feuillages : milliers de petites touches
VERT = ["#2f6350", "#387645", "#4c8c40", "#6ba445", "#90ba4c", "#b7cf5f", "#dbe083"]


def lut_pal(pal, n=64):
    p = np.linspace(0, 1, len(pal))
    cs = np.stack([c(h) if isinstance(h, str) else np.asarray(h, F) for h in pal])
    return np.stack([np.interp(np.linspace(0, 1, n), p, cs[:, k]) for k in range(3)], 1) * 255


def feuillage(im, al, B, rng, pal=VERT, taille=8, dens=1., allonge=.55, tx=True, expo=.44, gain=.62, fond=True, modele=.55, grainf=.10):
    """im (uint8 RVB) et al (uint8) sont peints sur place. B = boules (x,y,r,z,lum)."""
    H, W = al.shape
    lut = lut_pal(pal)
    for x, y, r, z, l in sorted(B, key=lambda b: b[3]):
        n = max(6, int(dens * 2.3 * (r / taille) ** 2))
        a = rng.uniform(0, 2 * math.pi, n)
        d = np.sqrt(rng.uniform(0, 1, n))
        nx, ny = np.cos(a) * d, np.sin(a) * d
        nz = np.sqrt(np.maximum(0, 1 - d * d))
        t = .55 * l + modele * (nx * LUM[0] + ny * LUM[1] + nz * LUM[2]) - .22 * modele + rng.normal(0, grainf, n)
        v = np.clip(expo + gain * t, 0, 1)
        o = np.argsort(v + rng.normal(0, .12, n))
        tl = taille * rng.uniform(.6, 1.35, n)
        an = np.degrees(np.arctan2(ny + .5, nx)) + rng.normal(0, 35, n)
        offs = [k for k in ((0, -W, W) if tx else (0,)) if x + k + r * 1.3 > 0 and x + k - r * 1.3 < W]
        if fond:
            col = tuple(float(q) for q in lut[int(np.clip(expo + gain * (.55 * l - .04), 0, 1) * 63)])
            for k in offs:
                cv2.circle(im, (int(x + k), int(y)), int(r * .9), col, -1, cv2.LINE_AA)
                cv2.circle(al, (int(x + k), int(y)), int(r * .9), 255, -1, cv2.LINE_AA)
        ti = rng.normal(0, 5, n)
        for i in o:
            q = lut[int(v[i] * 63)]
            col = (float(np.clip(q[0] + ti[i], 0, 255)), float(np.clip(q[1] + ti[i] * .5, 0, 255)), float(np.clip(q[2] - ti[i] * .6, 0, 255)))
            ax = (max(1, int(tl[i])), max(1, int(tl[i] * allonge)))
            for k in offs:
                ce = (int(x + k + nx[i] * r * 1.06), int(y + ny[i] * r * 1.06))
                cv2.ellipse(im, ce, ax, float(an[i]), 0, 360, col, -1, cv2.LINE_AA)
                cv2.ellipse(al, ce, ax, float(an[i]), 0, 360, 255, -1, cv2.LINE_AA)


def couronne(rng, cx, cy, rx, ry, n=34, rb=.30, lum=0.):
    """houppier rond : bouquets répartis sur un ellipsoïde"""
    B = []
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        d = math.sqrt(rng.uniform(0, 1)) * .86
        ux, uy = math.cos(a) * d, math.sin(a) * d
        uz = math.sqrt(max(0, 1 - ux * ux - uy * uy))
        r = rx * rb * rng.uniform(.7, 1.25) * (1.12 - .35 * d)
        l = lum + 1.05 * float(ux * LUM[0] + uy * LUM[1] + uz * LUM[2]) - .30 + rng.normal(0, .10)
        B.append((cx + ux * rx, cy + uy * ry, r, uz * rx * .8 + uy * ry * .5 + rng.normal(0, rx * .12), l))
    return B


def trous(im, al, rng, cx, cy, rx, ry, n, taille, tx=True):
    """petits trous de ciel dans le feuillage"""
    H, W = al.shape
    for _ in range(n):
        a = rng.uniform(math.pi * .95, math.pi * 2.05)
        d = rng.uniform(.5, .9)
        x, y = cx + math.cos(a) * d * rx, cy + math.sin(a) * d * ry
        for _ in range(rng.integers(3, 8)):
            px, py = int(x + rng.normal(0, taille * 1.6)), int(y + rng.normal(0, taille * 1.2))
            s = max(1, int(taille * rng.uniform(.4, 1.1)))
            for k in ((0, -W, W) if tx else (0,)):
                cv2.ellipse(al, (px + k, py), (s, max(1, int(s * .7))), float(rng.uniform(0, 180)), 0, 360, 0, -1, cv2.LINE_AA)


def voile(pal, coul, q):
    return [mix(c(h) if isinstance(h, str) else h, c(coul), q) for h in pal]


# ------------------------------------------------------------------ toile d'architecture (suréchantillonnée)
class Toile:
    def __init__(s, W, H, S=2, fond="#b8a898", tx=True):
        s.W, s.H, s.S, s.tx = W, H, S, tx
        s.im = np.empty((int(H * S), int(W * S), 3), np.uint8)
        s.im[:] = c255(fond)
        s.a = np.zeros((int(H * S), int(W * S)), np.uint8)

    def _offs(s, x0, x1):
        return [k for k in ((0, -s.W, s.W) if s.tx else (0,)) if x1 + k > 0 and x0 + k < s.W]

    @staticmethod
    def col(k):
        if isinstance(k, str):
            return c255(k)
        return tuple(float(np.clip(v, 0, 1) * 255) for v in k)

    def poly(s, pts, col, alpha=True):
        p = np.asarray(pts, float)
        col = s.col(col)
        for k in s._offs(p[:, 0].min(), p[:, 0].max()):
            q = np.round((p + [k, 0]) * s.S * 16).astype(np.int32)
            cv2.fillPoly(s.im, [q], col, cv2.LINE_AA, 4)
            if alpha:
                cv2.fillPoly(s.a, [q], 255, cv2.LINE_AA, 4)

    def rect(s, x, y, w, h, col, alpha=True):
        e = 1 / s.S
        s.poly([(x, y), (x + w - e, y), (x + w - e, y + h - e), (x, y + h - e)], col, alpha)

    def ell(s, x, y, rx, ry, col, alpha=True, ang=0, a0=0, a1=360):
        col = s.col(col)
        for k in s._offs(x - rx - ry, x + rx + ry):
            ce = (int(round((x + k) * s.S * 16)), int(round(y * s.S * 16)))
            ax = (int(rx * s.S * 16), int(ry * s.S * 16))
            cv2.ellipse(s.im, ce, ax, ang, a0, a1, col, -1, cv2.LINE_AA, 4)
            if alpha:
                cv2.ellipse(s.a, ce, ax, ang, a0, a1, 255, -1, cv2.LINE_AA, 4)

    def ligne(s, pts, col, ep, alpha=True, ferme=False):
        p = np.asarray(pts, float)
        col = s.col(col)
        t = max(1, int(round(ep * s.S)))
        for k in s._offs(p[:, 0].min() - ep, p[:, 0].max() + ep):
            q = np.round((p + [k, 0]) * s.S * 16).astype(np.int32)
            cv2.polylines(s.im, [q], ferme, col, t, cv2.LINE_AA, 4)
            if alpha:
                cv2.polylines(s.a, [q], ferme, 255, t, cv2.LINE_AA, 4)

    def zone(s, x, y, w, h):
        S = s.S
        return (slice(max(0, int(y * S)), min(s.im.shape[0], int((y + h) * S))),
                slice(max(0, int(x * S)), min(s.im.shape[1], int((x + w) * S))))

    def degr(s, x, y, w, h, c1, c2, horiz=False, alpha=True):
        """rectangle en dégradé (pas de raccord : à garder dans la plaque)"""
        z = s.zone(x, y, w, h)
        hh, ww = s.a[z].shape
        if hh == 0 or ww == 0:
            return
        t = (np.linspace(0, 1, ww)[None] if horiz else np.linspace(0, 1, hh)[:, None])[..., None]
        s.im[z] = (mix(np.array(s.col(c1)), np.array(s.col(c2)), t) + .5).astype(np.uint8)
        if alpha:
            s.a[z] = 255

    def texture(s, x, y, w, h, tex, alpha=True):
        """colle une texture (uint8, à l'échelle S, répétée) en gardant sa phase globale"""
        z = s.zone(x, y, w, h)
        hh, ww = s.a[z].shape
        ys = (np.arange(hh) + z[0].start) % tex.shape[0]
        xs = (np.arange(ww) + z[1].start) % tex.shape[1]
        s.im[z] = tex[ys[:, None], xs[None]]
        if alpha:
            s.a[z] = 255

    def ombre(s, pts, coul="#5b5a94", op=.35, fl=0., mode="ombre"):
        """ombre portée ou lumière translucide (floue si fl>0), limitée au masque existant"""
        p = np.asarray(pts, float)
        m = fl * 3 + 2
        x0, y0 = p.min(0) - m
        x1, y1 = p.max(0) + m
        for k in s._offs(x0, x1):
            z = s.zone(x0 + k, y0, x1 - x0, y1 - y0)
            hh, ww = s.a[z].shape
            if hh < 2 or ww < 2:
                continue
            M = np.zeros((hh, ww), np.uint8)
            q = np.round(((p + [k, 0]) * s.S - [z[1].start, z[0].start]) * 16).astype(np.int32)
            cv2.fillPoly(M, [q], 255, cv2.LINE_AA, 4)
            M = M.astype(F) / 255
            if fl:
                M = cv2.GaussianBlur(M, (0, 0), fl * s.S)
            M = (M * op)[..., None]
            b = s.im[z].astype(F) / 255
            if mode == "ombre":       # multiplie vers la teinte d'ombre
                t = b * (c(coul) * .9 + .28)
            else:
                t = 1 - (1 - b) * (1 - c(coul))
            s.im[z] = (np.clip(b * (1 - M) + t * M, 0, 1) * 255 + .5).astype(np.uint8)

    def fin(s):
        im = cv2.resize(s.im, (s.W, s.H), interpolation=cv2.INTER_AREA).astype(F) / 255
        a = cv2.resize(s.a, (s.W, s.H), interpolation=cv2.INTER_AREA).astype(F) / 255
        return mix(im, propre(im, a, s.tx), (a < .985).astype(F)[..., None]), a


def R4(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


# ------------------------------------------------------------------ 5. arbres
def arbres():
    W, H = 3840, 560
    rng = np.random.default_rng(5)
    # rangée du fond, bleutée
    im = np.empty((H, W, 3), np.uint8)
    im[:] = c255("#6d9a86")
    al = np.zeros((H, W), np.uint8)
    pal = voile(VERT[:6], "#a9c9d6", .42)
    x = 0
    B = []
    while x < W:
        rx = rng.uniform(110, 170)
        B += couronne(rng, x, H - rng.uniform(170, 250), rx, rx * 1.05, 26, .34, .02)
        B += couronne(rng, x + rng.uniform(-60, 60), H - 90, rx * 1.1, 110, 18, .36, -.25)
        x += rx * 1.15
    feuillage(im, al, B, rng, pal, 9, 1.)
    al[H - 90:] = 255
    f1, a1 = im.astype(F) / 255, al.astype(F) / 255
    f1 = flou(propre(f1, a1), 2.4)
    a1 = flou(a1, 2.4)
    yy = np.arange(H, dtype=F)[:, None]
    f1 = mix(f1, np.broadcast_to(c("#bcd3cf"), f1.shape), (.25 * sstep(300, 560, yy))[..., None] * np.ones((1, W, 1), F))
    # grande rangée
    im = np.empty((H, W, 3), np.uint8)
    im[:] = c255("#3f7a45")
    al = np.zeros((H, W), np.uint8)
    xs = []
    n = 9
    for i in range(n):
        xs.append((i + .5) * W / n + rng.uniform(-50, 50))
    ordre = rng.permutation(n)
    # buissons au pied
    for i in range(26):
        r = rng.uniform(26, 46)
        feuillage(im, al, couronne(rng, (i + rng.uniform(0, 1)) * W / 26, H - rng.uniform(4, 26), r * 1.9, r, 9, .42, -.12), rng,
                  voile(VERT[:6], "#8fb6a8", .16), 7, 1.)
    for i in ordre:
        rx = rng.uniform(205, 265)
        ry = rng.uniform(160, 195)
        cy = rng.uniform(205, 250)
        x = xs[i]
        # tronc et branches
        T = [(x - 30, H), (x - 15, H - 40), (x - 12, H - 110), (x - 10, cy + 40), (x + 12, cy + 40), (x + 14, H - 110), (x + 18, H - 40), (x + 36, H)]
        for k in (0, -W, W):
            q = np.array(T) + [k, 0]
            cv2.fillPoly(im, [q.astype(np.int32)], c255("#6f5a58"), cv2.LINE_AA)
            cv2.fillPoly(al, [q.astype(np.int32)], 255, cv2.LINE_AA)
            q = np.array([(x + 3, H), (x + 4, cy + 40), (x + 12, cy + 40), (x + 14, H - 110), (x + 18, H - 40), (x + 36, H)]) + [k, 0]
            cv2.fillPoly(im, [q.astype(np.int32)], c255("#a58a72"), cv2.LINE_AA)
            for sx, dx in ((-1, 90), (1, 100), (-1, 50)):
                p0, p1 = (int(x + k), int(cy + 150)), (int(x + k + sx * dx), int(cy + 60))
                cv2.line(im, p0, p1, c255("#77605a"), 11, cv2.LINE_AA)
                cv2.line(al, p0, p1, 255, 11, cv2.LINE_AA)
        B = couronne(rng, x, cy, rx, ry, 27, .36, -.04)
        B += couronne(rng, x - rx * .60, cy + ry * .50, rx * .52, ry * .46, 9, .46, -.16)
        B += couronne(rng, x + rx * .60, cy + ry * .46, rx * .52, ry * .48, 9, .46, .0)
        B = [(bx, max(by, r_ * 1.08 + 20), r_, z, l) for bx, by, r_, z, l in B]
        feuillage(im, al, B, rng, VERT, 8, 1.7, modele=1.0, grainf=.085, expo=.36, gain=.66)
        trous(im, al, rng, x, cy, rx, ry, 6, 5)
    f2, a2 = im.astype(F) / 255, al.astype(F) / 255
    f2 = propre(f2, a2)
    a2 = flou(a2, 1.5)
    f2 = kuwahara(f2, 3)
    # ombre douce sous les houppiers, lumière chaude en haut à droite
    f2 = f2 * (1 - .10 * sstep(300, 430, yy) * (1 - sstep(470, 540, yy)))[..., None]
    f2 = flou(f2, 1.5)
    r, a = pose_alpha(f1, a1, f2, a2)
    r = r + bruit(H, W, 260, 160, 77, 2)[..., None] * np.array([.022, .014, -.01], F)
    r = brume(r, "#dfe6d8", .07)
    sauve("arbres.png", r, a)


# ------------------------------------------------------------------ 6. clôture : haie, muret, grille
def cloture():
    W, H = 3840, 300
    rng = np.random.default_rng(66)
    im = np.empty((H, W, 3), np.uint8)
    im[:] = c255("#3d7a42")
    al = np.zeros((H, W), np.uint8)
    B = []
    for i in range(420):
        x = (i + rng.uniform(-.5, .5)) * W / 420
        y = 52 + 14 * (i % 2) if i % 3 == 0 else rng.uniform(64, 250)
        r = rng.uniform(24, 40)
        l = .55 - (y - 40) / 210 * 1.0 + rng.normal(0, .12)
        B.append((x, max(r + 22, y + 10 + bruit1(x, W) * 7), r, (y - 40) * .8 + rng.normal(0, 20), l))
    feuillage(im, al, B, rng, modele=.8, pal=["#2f664c", "#3b7b46", "#549542", "#79ae48", "#a5c859", "#d2e07c"], taille=6.5, dens=1.1)
    al[120:] = 255
    f1, a1 = im.astype(F) / 255, al.astype(F) / 255
    f1 = kuwahara(propre(f1, a1), 2)
    f1, a1 = flou(f1, .8), flou(a1, .9)
    T = Toile(W, H, 2, "#8aa0a0")
    P = 480
    # grille
    fonce, clair = "#3f6f78", "#8fc0bf"
    for i in range(W // 24):
        x = i * 24 + 12
        if abs((x + P / 2) % P - P / 2) < 44:
            continue
        T.rect(x - 3, 92, 6, 130, fonce)
        T.rect(x + .5, 92, 2.5, 130, clair)
        T.poly([(x - 5.5, 93), (x, 76), (x + 5.5, 93)], fonce)
        T.poly([(x, 92), (x, 78), (x + 4.5, 92)], clair)
    for y in (104, 196):
        T.rect(0, y, W, 9, fonce)
        T.rect(0, y, W, 3.5, clair)
    # muret
    tex = briques_tex(960, 240, 40, 20, 8, ["#c98e74", "#d39b7e", "#c4866f", "#dba88a", "#cf9379"], "#e8d2bd", 2)
    T.texture(0, 226, W, 74, tex)
    T.degr(0, 284, W, 16, "#b7a5a6", "#a897a0")
    T.rect(0, 284, W, 3, "#d9c8bd")
    T.ombre(R4(0, 226, W, 11), op=.5, fl=2)
    T.degr(0, 210, W, 17, "#fbf0dc", "#e9d6c6")
    T.rect(0, 224, W, 3.5, "#b9a3b0")
    for i in range(W // 60):
        T.rect(i * 60 + 22, 211, 1.5, 13, "#cdb8b4")
    # piliers
    for i in range(W // P):
        x = i * P
        T.poly(R4(x - 30, 84, 60, 216), "#efdfca")
        T.poly(R4(x - 30, 84, 20, 216), "#cdbbc6")
        T.poly(R4(x + 20, 84, 10, 216), "#fff6e2")
        for y in range(112, 290, 34):
            T.rect(x - 30, y, 60, 2, "#c3adb4")
        T.ombre(R4(x - 30, 84, 60, 10), op=.45, fl=2)
        T.poly(R4(x - 38, 72, 76, 14), "#f8ead4")
        T.poly(R4(x - 38, 82, 76, 4), "#bba6b2")
        T.poly([(x - 30, 72), (x - 16, 56), (x + 16, 56), (x + 30, 72)], "#ead9c8")
        T.ell(x, 40, 19, 19, "#cbb9c6")
        T.ell(x + 3, 38, 15.5, 15.5, "#ecdccb")
        T.ell(x + 7, 33, 7.5, 7.5, "#fff8e8")
        T.ombre([(x - 30, 210), (x - 30, 300), (x - 62, 300), (x - 44, 210)], op=.35, fl=2)
    f2, a2 = T.fin()
    f2 = peinture(saigne(f2, a2), 67, 2, .012)
    # ombre de la grille sur la haie
    om = flou(np.roll(a2, (6, -9), (0, 1)), 2.5)
    f1 = f1 * (1 - .28 * om)[..., None]
    r, a = pose_alpha(f1, a1, f2, a2)
    # herbes folles au pied
    im = (np.clip(r, 0, 1) * 255).astype(np.uint8)
    al = (a * 255).astype(np.uint8)
    brins(im, al, rng, [(rng.uniform(0, W), H + 2, rng.uniform(10, 26)) for _ in range(420)], ["#4c8a44", "#79ae48", "#b3cf62"])
    r, a = im.astype(F) / 255, al.astype(F) / 255
    sauve("cloture.png", r, a)


def bruit1(x, W, k=5):
    u = x / W * 2 * math.pi
    return math.sin(u * k + 1) * .6 + math.sin(u * (2 * k + 1) + 2) * .4


def brins(im, al, rng, L, cols, W=None, ep=3):
    """touffes de brins d'herbe (x, pied, hauteur)"""
    W = W or im.shape[1]
    for x, y, h in L:
        for _ in range(rng.integers(3, 6)):
            dx = rng.normal(0, h * .45)
            hh = h * rng.uniform(.6, 1.1)
            b = x + rng.normal(0, h * .18)
            col = c255(cols[rng.integers(len(cols))])
            for k in (0, -W, W):
                if b + k < -60 or b + k > W + 60:
                    continue
                p = np.array([(b + k - ep / 2, y), (b + k + dx * .35 - ep * .3, y - hh * .6), (b + k + dx, y - hh), (b + k + dx * .4 + ep * .4, y - hh * .55), (b + k + ep / 2, y)])
                q = np.round(p * 16).astype(np.int32)
                cv2.fillPoly(im, [q], col, cv2.LINE_AA, 4)
                if al is not None:
                    cv2.fillPoly(al, [q], 255, cv2.LINE_AA, 4)


# ------------------------------------------------------------------ briques
def briques_tex(w, h, bw, bh, graine, cols, joint, S=2, force=1., jeu=2.2):
    """texture de briques peintes, raccord XY. w,h multiples de bw et 2*bh. renvoie uint8 à l'échelle S"""
    Ws, Hs = int(w * S), int(h * S)
    rng = np.random.default_rng(graine)
    yy, xx = np.mgrid[0:Hs, 0:Ws].astype(F)
    xx = xx / S + bruit(Hs, Ws, 26 * S, None, graine + 1, 2, .5, True, True) * .5 * bh / 14
    yy = yy / S + bruit(Hs, Ws, 34 * S, None, graine + 2, 2, .5, True, True) * .45 * bh / 14
    ny, nx = h // bh, w // bw
    r = np.floor(yy / bh).astype(int)
    fy = yy / bh - r
    r %= ny
    xd = xx / bw + (r % 2) * .5
    k = np.floor(xd).astype(int)
    fx = xd - k
    k %= nx
    pal = np.stack([c(q) for q in cols])
    idx = rng.integers(0, len(cols), (ny, nx))
    val = rng.normal(0, .028, (ny, nx)).astype(F)
    col = pal[idx][r, k] + val[r, k][..., None]
    ex = np.minimum(fx, 1 - fx) * bw
    ey = np.minimum(fy, 1 - fy) * bh
    e = np.minimum(ex, ey)
    m = sstep(jeu * .28, jeu * .75, e)
    # petit relief : arête haute/droite claire, basse/gauche sombre
    rel = (sstep(jeu * 1.9, jeu * .7, fy * bh) + sstep(jeu * 1.9, jeu * .7, (1 - fx) * bw)) * .035 - \
          (sstep(jeu * 2.1, jeu * .7, (1 - fy) * bh) + sstep(jeu * 2.1, jeu * .7, fx * bw)) * .045
    n = bruit(Hs, Ws, 9 * S, 5 * S, graine + 3, 2, .6, True, True) * .012 + bruit(Hs, Ws, 120 * S, None, graine + 4, 3, .6, True, True) * .022
    col = col + (rel * force + n)[..., None]
    out = mix(np.broadcast_to(c(joint), col.shape), col, (.35 + .65 * m)[..., None] if force < 1 else m[..., None])
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)


# ------------------------------------------------------------------ 7. sol vu de côté, strié
def sol_course():
    W, H = 3840, 420
    rng = np.random.default_rng(70)
    yy, xx = np.mgrid[0:H, 0:W].astype(F)
    # herbe
    st = bruit(H, W, 420, 5, 71, 3, .7) * .5 + bruit(H, W, 160, 3, 72, 2, .6) * .3 + bruit(H, W, 900, 24, 73, 2, .6) * .6
    v = np.clip(.52 + .17 * st + .12 * sstep(95, 20, yy) - .14 * sstep(70, 100, yy), 0, 1)
    herbe = rampe(v, [(0, "#3f8145"), (.3, "#5a9c45"), (.55, "#7fb84c"), (.8, "#aad25f"), (1, "#d6e685")])
    # dalles
    lim = [140, 168, 206, 254, 312, 376, 440]
    nb = [48, 40, 32, 24, 20, 16]
    st = bruit(H, W, 700, 6, 74, 3, .65) * .55 + bruit(H, W, 240, 3, 75, 2, .6) * .25
    dal = rampe(np.clip(.55 + .13 * st + bruit(H, W, 500, 60, 76, 2) * .08, 0, 1),
                [(0, "#c9a9a0"), (.3, "#dcc0ad"), (.55, "#ecd7bd"), (.8, "#f8e8cd"), (1, "#fff5dd")])
    for i in range(6):
        y0, y1 = lim[i], lim[i + 1]
        z = (slice(y0, min(H, y1)), slice(None))
        n = nb[i]
        o = rng.uniform(0, 1)
        u = xx[z] / W * n + o
        k = np.floor(u).astype(int) % n
        val = rng.normal(0, .020, n).astype(F)[k]
        tei = rng.normal(0, .012, n).astype(F)[k]
        dal[z] += val[..., None] + tei[..., None] * np.array([1, 0, -1], F)
        fu = np.abs(u - np.round(u)) * W / n
        ep = 1.6 + i * .5
        j = sstep(ep * 2.0, ep * .5, fu) * .55
        jh = sstep(ep * 1.7, ep * .4, np.abs(yy[z] - y0)) * .75
        jj = np.maximum(j, jh)[..., None]
        dal[z] = mix(dal[z], np.broadcast_to(c("#b0949c"), dal[z].shape), jj)
        cl = sstep(ep * 1.8, ep * .6, np.abs(yy[z] - y0 - ep * 2.2))[..., None] * .35
        dal[z] = mix(dal[z], np.broadcast_to(c("#fffbe9"), dal[z].shape), cl)
    dal = flou(dal, 5, .5)
    g = np.where(yy[..., None] < 100, herbe, dal)
    # bordure de pierre claire
    b = (yy >= 100) & (yy < 140)
    t = (yy - 100) / 40
    bor = rampe(np.clip(t + bruit(H, W, 380, 8, 78, 2) * .05, 0, 1), [(0, "#fffaea"), (.42, "#fbeed8"), (.5, "#e2cfc6"), (.92, "#cbb5ba"), (1, "#a58fa2")])
    u = xx / 120
    f = np.abs(u - np.round(u)) * 120
    bor = mix(bor, np.broadcast_to(c("#b9a2ac"), bor.shape), (sstep(3.2, 1, f) * .6)[..., None])
    g = np.where(b[..., None], bor, g)
    # ombre de la bordure sur les dalles ; bas un peu plus soutenu
    g = g * (1 - .16 * sstep(154, 140, yy) * (yy >= 140))[..., None]
    g = g * (1 - .07 * sstep(260, 420, yy))[..., None]
    # brins qui débordent sur la bordure
    im = (np.clip(g, 0, 1) * 255).astype(np.uint8)
    brins(im, None, rng, [(rng.uniform(0, W), 104 + rng.uniform(-3, 4), rng.uniform(8, 20)) for _ in range(330)], ["#5a9c45", "#86bb4d", "#b5d765", "#4a8a45"])
    g = im.astype(F) / 255
    g = flou(g, 2.2, .5)
    # traînées claires et sombres (vitesse)
    tr = bruit(H, W, 640, 4, 80, 2, .6)
    g = g + (sstep(1.1, 2.6, tr) * .10 - sstep(1.1, 2.6, -tr) * .07)[..., None]
    sauve("sol_course.png", g)


# ------------------------------------------------------------------ 11. dalles vues du dessus
def sol_dessus():
    N = 2048
    rng = np.random.default_rng(110)
    joint = rampe(np.clip(.5 + bruit(N, N, 60, None, 111, 3, .6, True, True) * .2, 0, 1), [(0, "#9c8a80"), (.5, "#b09c8c"), (1, "#bfae96")])
    g = joint.copy()
    yy, xx = np.mgrid[0:N, 0:N].astype(F)
    wx = bruit(N, N, 46, None, 112, 3, .55, True, True) * 1.8
    wy = bruit(N, N, 46, None, 113, 3, .55, True, True) * 1.8
    grain = bruit(N, N, 26, 15, 114, 3, .6, True, True)
    tache = bruit(N, N, 210, None, 115, 3, .6, True, True)
    rangs = [256, 224, 288, 256, 240, 272, 256, 256]
    pal = [c(h) for h in ("#efdcc4", "#ead5bd", "#f3e3cc", "#e8d1bd", "#eedbc7", "#f0dfc6", "#e6d3c3")]
    y = 0
    coins = []
    for rh in rangs:
        ws = []
        while sum(ws) < N:
            ws.append(int(rng.choice([224, 256, 288, 320, 384, 416])))
        ex = sum(ws) - N
        ws[-1] -= ex
        if ws[-1] < 200:
            q = ws.pop()
            ws[-1] += q
        x = int(rng.integers(0, N))
        for w in ws:
            col = pal[rng.integers(len(pal))] + rng.normal(0, .012) + rng.normal(0, .006) * np.array([1, 0, -1])
            cx, cy = x + w / 2, y + rh / 2
            coins.append((x, y))
            ys = np.arange(y - 4, y + rh + 4) % N
            xs = np.arange(x - 4, x + w + 4) % N
            ix = np.ix_(ys, xs)
            Y = (np.arange(y - 4, y + rh + 4)[:, None] + .5 - cy) + wy[ix]
            X = (np.arange(x - 4, x + w + 4)[None] + .5 - cx) + wx[ix]
            an = rng.normal(0, .004)
            X, Y = X + an * Y, Y - an * X
            jeu = 5 + rng.uniform(-1, 1)
            ra = 13
            qx = np.abs(X) - (w / 2 - jeu - ra)
            qy = np.abs(Y) - (rh / 2 - jeu - ra)
            d = np.minimum(np.maximum(qx, qy), 0) + np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - ra
            m = sstep(1.2, -1.2, d)
            gx, gy = rng.normal(0, .02, 2)
            v = grain[ix] * .011 + tache[ix] * .018 + X / w * gx + Y / rh * gy
            t = np.broadcast_to(col.astype(F), m.shape + (3,)) + v[..., None] * np.array([1, 1, 1.05], F)
            # biseau : clair en haut à droite, lavande en bas à gauche
            bi = sstep(-9, -1.5, d)
            dirl = np.clip((X / (w / 2) * .7 - Y / (rh / 2) * .7), -1, 1)
            t = t + (bi * np.maximum(dirl, 0) * .07)[..., None]
            t = mix(t, np.broadcast_to(c("#b398a4"), t.shape), (bi * np.maximum(-dirl, 0) * .45)[..., None])
            g[ix] = mix(g[ix], t, m[..., None])
            x += w
        y += rh
    im = (np.clip(g, 0, 1) * 255).astype(np.uint8)
    # fissures
    def fissure(x, y, a, L, ep):
        P = [(x, y)]
        for _ in range(int(L / 12)):
            a += rng.normal(0, .38)
            x += math.cos(a) * 12
            y += math.sin(a) * 12
            P.append((x, y))
            if ep > 1.3 and rng.random() < .10:
                fissure(x, y, a + rng.choice([-1, 1]) * rng.uniform(.5, 1), L * .35, ep * .6)
        P = np.array(P)
        for k in (0, -N, N):
            for l in (0, -N, N):
                q = P + [k, l]
                if q[:, 0].max() < -4 or q[:, 0].min() > N + 4 or q[:, 1].max() < -4 or q[:, 1].min() > N + 4:
                    continue
                cv2.polylines(im, [np.round((q + [-1.2, 1.4]) * 16).astype(np.int32)], False, c255("#fff3df"), max(1, int(ep)), cv2.LINE_AA, 4)
                cv2.polylines(im, [np.round(q * 16).astype(np.int32)], False, c255("#ad929a"), max(1, int(round(ep))), cv2.LINE_AA, 4)
    for _ in range(11):
        fissure(rng.uniform(0, N), rng.uniform(0, N), rng.uniform(0, 6.3), rng.uniform(90, 260), rng.uniform(1.4, 2.4))
    # touffes d'herbe dans les joints
    pal = lut_pal(["#4f8a45", "#6fa548", "#98c156", "#c8da78"], 32)
    for i in rng.choice(len(coins), 15, replace=False):
        x, y = coins[i]
        for _ in range(int(rng.integers(20, 60))):
            hz = rng.random() < .7
            px = x + (rng.normal(0, 34) if hz else rng.normal(0, 4))
            py = y + (rng.normal(0, 4) if hz else rng.normal(0, 26))
            s = rng.uniform(4, 10)
            col = tuple(float(v) for v in pal[rng.integers(32)])
            for k in (0, -N, N):
                for l in (0, -N, N):
                    if -20 < px + k < N + 20 and -20 < py + l < N + 20:
                        cv2.ellipse(im, (int(px + k), int(py + l)), (int(s), max(1, int(s * .35))), float(rng.uniform(0, 360)) if k == 0 and l == 0 else 0., 0, 360, col, -1, cv2.LINE_AA)
    g = im.astype(F) / 255
    g = peinture(g, 118, 2.4, .008, True, True, .008)
    sauve("sol_dessus.png", g, tx=True, ty=True)


# ------------------------------------------------------------------ 4. ville lointaine
def immeuble(T, rng, x, base, w, h, mur, clair, toit, fen, genre, q=0.):
    """petit immeuble / maison vu de loin : façade à l'ombre + côté droit au soleil"""
    y = base - h
    cw = w * .24
    T.degr(max(0, x), y, w - cw if x >= 0 else w - cw + x, h, mur, voile([mur], "#e6d8dd", .35)[0]) if 0 <= x and x + w <= T.W else T.poly(R4(x, y, w - cw, h), mur)
    T.poly(R4(x + w - cw, y, cw, h), clair)
    if genre == "plat":
        T.poly(R4(x - 2, y - 5, w - cw + 2, 7), voile([mur], "#ffffff", .25)[0])
        T.poly(R4(x + w - cw, y - 5, cw + 2, 7), voile([clair], "#ffffff", .5)[0])
        if rng.random() < .7:
            bx = x + w * rng.uniform(.1, .5)
            T.poly(R4(bx, y - 20, w * .2, 16), mur)
            T.poly(R4(bx + w * .2, y - 20, w * .06, 16), clair)
        if rng.random() < .5:
            ax = x + w * rng.uniform(.3, .7)
            T.ligne([(ax, y - 4), (ax, y - 44)], mur, 1.6)
            T.ligne([(ax - 7, y - 36), (ax + 7, y - 36)], mur, 1.4)
    elif genre == "pignon":
        ht = w * rng.uniform(.30, .42)
        T.poly([(x - 4, y + 1), (x + w * .18, y - ht), (x + w * .86, y - ht), (x + w - cw + 2, y + 1)], toit)
        T.poly([(x + w - cw + 1, y + 1), (x + w * .86, y - ht), (x + w + 4, y + 1)], voile([toit], "#fff0d0", .45)[0])
        T.poly(R4(x + w * .3, y - ht - 12, w * .09, 20), voile([toit], "#8f86a8", .3)[0])
        T.ligne([(x + w * .18, y - ht), (x + w * .86, y - ht)], voile([toit], "#fff4dc", .55)[0], 2)
    else:                                   # croupe mansardée
        ht = min(38, w * .3)
        T.poly([(x - 3, y + 1), (x + 9, y - ht), (x + w - 9, y - ht), (x + w + 3, y + 1)], toit)
        T.poly([(x + w - cw, y + 1), (x + w - cw * .8, y - ht), (x + w - 9, y - ht), (x + w + 3, y + 1)], voile([toit], "#fff0d8", .4)[0])
        for k in range(int(w // 34)):
            T.poly(R4(x + 14 + k * 30, y - ht * .7, 9, ht * .5), fen)
    pas = rng.uniform(15, 19)
    n = int((w - cw - 8) // pas)
    for i in range(n):
        for j in range(int((h - 10) // 24)):
            fx, fy = x + 7 + i * pas, y + 10 + j * 24
            k = fen if rng.random() > .14 else "#ffe9b8"
            T.poly(R4(fx, fy, pas * .5, 12), voile([k], "#c8cfe6", .15)[0])
    for j in range(int((h - 10) // 24)):
        for i in range(int((cw - 4) // 14)):
            T.poly(R4(x + w - cw + 5 + i * 14, y + 10 + j * 24, 6, 12), voile([fen], "#ffe6c4", .35)[0])


def ville():
    W, H = 3840, 520
    rng = np.random.default_rng(44)
    yy = np.arange(H, dtype=F)[:, None]
    xx = np.arange(W, dtype=F)[None]
    # collines
    R = np.empty((H, W, 3), F)
    R[:] = c("#b9cbea")
    A = np.zeros((H, W), F)
    for q, (h0, amp, coul, clair, g) in enumerate(((250, 60, "#a9bfe4", "#d7dcf0", 1), (165, 52, "#93b5d2", "#cfe0dc", 2))):
        cr = H - h0 - amp * bruit(8, W, 620, 200, 400 + g, 3, .5)[4:5] * .8
        d = yy - cr - bruit(H, W, 26, 14, 410 + g, 2, .6) * 2.6
        a = sstep(-1.5, 1.5, d)
        v = np.clip(.62 - d / 260 + bruit(H, W, 150, 46, 420 + g, 3, .6) * .16 + np.gradient(cr[0])[None] * .55, 0, 1)
        r = mix(c(coul), c(clair), v[..., None])
        R, A = pose_alpha(R, A, r, a)
    couches = [
        # base, hauteurs, brume, couleurs
        dict(n=54, h=(110, 235), w=(56, 120), br=.50, genre=("plat", "plat", "mansarde", "pignon"), pas=1.),
        dict(n=40, h=(60, 150), w=(84, 150), br=.24, genre=("pignon", "pignon", "mansarde", "plat"), pas=1.),
    ]
    murs = ["#c9b9c9", "#cdbcb8", "#b9b5cf", "#d6c4bd", "#bfc3d6"]
    clairs = ["#fff0d8", "#ffe6c6", "#ffeccf", "#fdf3e2"]
    toits = ["#c98a7a", "#b97f86", "#8795bd", "#d29a7e", "#9a8fb4", "#7f9bbd"]
    haze = "#c3d3ec"
    for ci, L in enumerate(couches):
        T = Toile(W, H, 2, "#b3bcd8")
        br = L["br"]
        v = lambda h: voile([h], haze, br)[0]
        ordre = rng.permutation(L["n"])
        if ci == 1:
            # clocher
            x = 2730
            m, cl, to = v("#d3c1bf"), v("#fff0d6"), v("#6f86b4")
            T.poly(R4(x - 34, 170, 50, 350), m)
            T.poly(R4(x + 16, 170, 20, 350), cl)
            T.poly([(x - 42, 172), (x - 28, 128), (x - 2, 18), (x + 30, 128), (x + 44, 172)], to)
            T.poly([(x + 18, 172), (x + 14, 128), (x - 2, 18), (x + 30, 128), (x + 44, 172)], voile([to], "#fff0d8", .42)[0])
            T.ligne([(x - 2, 20), (x - 2, 5)], to, 2)
            T.poly(R4(x - 38, 168, 78, 8), v("#efe0d2"))
            T.poly(R4(x - 38, 262, 78, 6), v("#efe0d2"))
            T.ell(x - 9, 300, 15, 15, v("#fff6e2"))
            T.ligne([(x - 9, 300), (x - 9, 290)], v("#6d6f98"), 2)
            T.ligne([(x - 9, 300), (x - 2, 303)], v("#6d6f98"), 2)
            for k in (-22, -4):
                T.poly(R4(x + k, 200, 10, 46), v("#7d86b0"))
                T.ell(x + k + 5, 200, 5, 6, v("#7d86b0"))
            T.poly([(x - 150, 520), (x - 150, 380), (x - 120, 318), (x - 40, 318), (x - 40, 520)], to)
            T.poly(R4(x - 150, 382, 118, 140), m)
            T.ligne([(x - 120, 318), (x - 40, 318)], voile([to], "#fff4dc", .5)[0], 2.5)
        for i in ordre:
            x = (i + rng.uniform(-.25, .25)) * W / L["n"]
            w = rng.uniform(*L["w"])
            h = rng.uniform(*L["h"]) * (.8 + .4 * max(0, bruit1(x, W, 3)))
            if ci == 1 and 2540 < x + w and x < 2780:
                h = min(h, 80)
            immeuble(T, rng, x, H, w, h, v(murs[rng.integers(5)]), v(clairs[rng.integers(4)]), v(toits[rng.integers(6)]), v("#7f8fb8"), L["genre"][rng.integers(len(L["genre"]))])
        # arbres entre les maisons
        r, a = T.fin()
        r = saigne(r, a)
        r = kuwahara(r, 2)
        im = (np.clip(r, 0, 1) * 255).astype(np.uint8)
        al = (a * 255).astype(np.uint8)
        pal = voile(["#2f6a58", "#47875a", "#6ba561", "#a0c674", "#d6e294"], haze, br * .9 + .08)
        B = []
        for i in range(26 if ci == 0 else 34):
            x = rng.uniform(0, W)
            rr = rng.uniform(24, 44) * (.8 if ci == 0 else 1.15)
            B += couronne(rng, x, H - rng.uniform(10, 46) - (46 if ci == 0 else 0), rr * 1.3, rr, 10, .42, .02)
        feuillage(im, al, B, rng, pal, 5, 1., modele=.8)
        r, a = im.astype(F) / 255, al.astype(F) / 255
        r = r + bruit(H, W, 200, 120, 430 + ci, 2)[..., None] * np.array([.014, .008, -.008], F)
        hz = (.16 + .10 * (ci == 0)) * sstep(H - 260, H, yy)
        r = mix(r, np.broadcast_to(c("#f6dcd2"), r.shape), (hz * np.ones((1, W), F))[..., None])
        r, a = flou(r, .9 - .3 * ci), flou(a, .9 - .3 * ci)
        R, A = pose_alpha(R, A, r, a)
        if ci == 0:          # nappe de brume entre les deux plans
            n = sstep(H - 190, H - 40, yy + bruit(H, W, 420, 60, 440, 3) * 16) * .42
            R, A = pose_alpha(R, A, np.broadcast_to(c("#dfe0ee"), R.shape).copy(), n * np.ones((1, W), F))
    sauve("ville.png", R, A)


# ------------------------------------------------------------------ 8. école
BRIQUE = ["#d38d70", "#d89878", "#cd846a", "#dca27f", "#d39074", "#cf886c"]
CREME, CREME_O, CREME_L = "#f6e6cc", "#cfb8b8", "#fff8e6"
ARDOISE = ["#6f8db4", "#7b98bd", "#6685ae", "#86a3c4", "#7391b6"]


def reflet(h, w, graine, S=2, haut="#4fa9da", bas="#d8f0f0"):
    """vitre : reflet de ciel peint (uint8)"""
    rng = np.random.default_rng(graine)
    y = np.linspace(0, 1, h)[:, None] + bruit(h, w, max(8, w * .9), None, graine, 2, .5, False) * .05
    g = rampe(y.astype(F), [(0, haut), (.55, "#93d2ea"), (1, bas)])
    n = bruit(h, w, max(6, w * .55), max(5, h * .16), graine + 1, 3, .55, False)
    d = sstep(.25, 1.1, n + 1.1 * (y - .55))
    g = mix(g, rampe(np.clip(.5 + n * .22, 0, 1), [(0, "#cfd0ec"), (.5, "#fbeee2"), (1, "#fffaf0")]), (d * .85)[..., None])
    # deux éclats obliques
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    u = xx / w + yy / h * .55
    o = rng.uniform(.35, 1.0)
    e = sstep(.0, .02, u - o) * sstep(.17, .15, u - o) + sstep(.0, .02, u - o - .22) * sstep(.06, .045, u - o - .22)
    g = mix(g, np.ones_like(g), (e * .30)[..., None])
    return (np.clip(g, 0, 1) * 255).astype(np.uint8)


def fenetre(T, x, y, w, h, graine, arc=False, u=1., cols=2, rangs=3, rideau=0., cadre=CREME_L, enc=True, appui=True, ouverte=False):
    """fenêtre complète. (x, y, w, h) = baie ; u = unité de détail (1 = école, plus = gros plan)"""
    S = T.S
    rng = np.random.default_rng(graine)
    ha = w * .5 if arc else 0

    def forme(m, bas=0):
        if arc:
            a = np.linspace(math.pi, 2 * math.pi, 40)
            P = [(x + w / 2 + (w / 2 + m) * math.cos(t), y + ha + (ha + m) * math.sin(t)) for t in a]
        else:
            P = [(x - m, y - m), (x + w + m, y - m)]
        return P + [(x + w + m, y + h + bas), (x - m, y + h + bas)]
    if enc:                                      # encadrement de pierre
        e = 9 * u
        T.ombre([(px - 5 * u, py + 6 * u) for px, py in forme(e)], op=.38, fl=2.5 * u)
        T.poly(forme(e), CREME)
        T.poly([(x - e, y + ha), (x - e * .45, y + ha), (x - e * .45, y + h), (x - e, y + h)], CREME_O)
        for k in range(int(h // (28 * u))):
            yy = y + ha + k * 28 * u + 8 * u
            if yy < y + h - 4 * u:
                T.rect(x - e, yy, e, 1.3 * u, "#d3bfba")
                T.rect(x + w, yy, e, 1.3 * u, "#dcc8bd")
        if arc or w > 40 * u:                    # clé
            ky = y - e - 5 * u
            T.poly([(x + w / 2 - 9 * u, ky), (x + w / 2 + 9 * u, ky), (x + w / 2 + 6 * u, y + 3 * u), (x + w / 2 - 6 * u, y + 3 * u)], CREME_L)
            T.poly([(x + w / 2 - 9 * u, ky), (x + w / 2 - 6 * u, ky), (x + w / 2 - 4 * u, y + 3 * u), (x + w / 2 - 6 * u, y + 3 * u)], CREME_O)
    # tableau (retrait à l'ombre)
    T.poly(forme(0), "#8f86a6")
    # vitre
    z = T.zone(x, y, w, h)
    hh, ww = T.a[z].shape
    v = reflet(hh, ww, graine, S)
    M = np.zeros((hh, ww), np.uint8)
    m = 4 * u
    q = np.array([(px + (m if px < x + w / 2 else -m * .4), py + (m if py < y + h / 2 else -m * .3)) for px, py in forme(0)])
    q = np.round((q * S - [z[1].start, z[0].start]) * 16).astype(np.int32)
    cv2.fillPoly(M, [q], 255, cv2.LINE_AA, 4)
    if rideau:                                   # rideaux clairs derrière la vitre
        n = bruit(hh, ww, 9 * u * S, h * S, graine + 5, 2, .5, False)
        rx = np.linspace(0, 1, ww)[None]
        ry = np.linspace(0, 1, hh)[:, None]
        b = sstep(.02, -.02, np.minimum(rx, 1 - rx) - rideau * (.65 + .35 * ry))
        rc = rampe(np.clip(.55 + n * .2, 0, 1), [(0, "#c9b7c4"), (.5, "#efdccb"), (1, "#fff3df")])
        v = (mix(v.astype(F) / 255, rc, (b * .72)[..., None]) * 255).astype(np.uint8)
    Mf = (M.astype(F) / 255)[..., None]
    T.im[z] = (T.im[z] * (1 - Mf) + v * Mf).astype(np.uint8)
    # ombre du linteau et du montant gauche/droit sur la vitre
    T.ombre([(x, y), (x + w, y), (x + w, y + ha * .6 + 13 * u), (x, y + ha * .6 + 20 * u)] if not arc else [(x, y), (x + w, y), (x + w, y + ha * .55), (x + w / 2, y + 13 * u), (x, y + ha * .95)], "#4c5f9c", .42, 2 * u)
    # menuiserie
    f = 4.2 * u
    ft = f * .62

    def barre(bx, by, bw, bh):
        T.rect(bx - 1.2 * u, by + 1.4 * u, bw, bh, "#6f88ad")
        T.rect(bx, by, bw, bh, cadre)
    y0 = y + ha if arc else y
    if arc:                                      # imposte rayonnante
        for a in (math.pi * 1.25, math.pi * 1.5, math.pi * 1.75):
            p = [(x + w / 2 + ha * .30 * math.cos(a), y + ha + ha * .30 * math.sin(a)), (x + w / 2 + ha * .97 * math.cos(a), y + ha + ha * .97 * math.sin(a))]
            T.ligne(p, cadre, ft)
        a = np.linspace(math.pi, 2 * math.pi, 40)
        T.ligne([(x + w / 2 + (ha - f * .7) * math.cos(t), y + ha + (ha - f * .7) * math.sin(t)) for t in a], cadre, f * 1.3)
        T.ligne([(x + w / 2 + ha * .32 * math.cos(t), y + ha + ha * .32 * math.sin(t)) for t in a], cadre, ft)
        barre(x, y + ha - f * .6, w, f * 1.3)
    else:
        barre(x, y, w, f)
    for k in range(1, rangs):
        barre(x, y0 + (h - (y0 - y)) * k / rangs - ft / 2, w, ft)
    for k in range(1, cols * 2):
        e = f * 1.5 if k == cols else ft
        if k == cols or cols > 1:
            barre(x + w * k / (cols * 2) - e / 2, y0, e, y + h - y0)
    barre(x, y0, f, y + h - y0)
    barre(x + w - f, y0, f, y + h - y0)
    barre(x, y + h - f * 1.3, w, f * 1.3)
    if appui:
        T.ombre(R4(x - 15 * u, y + h + 9 * u, w + 26 * u, 9 * u), op=.42, fl=2.4 * u)
        T.rect(x - 13 * u, y + h, w + 26 * u, 10 * u, CREME)
        T.rect(x - 13 * u, y + h, w + 26 * u, 3.4 * u, CREME_L)
        T.rect(x - 13 * u, y + h + 8 * u, w + 26 * u, 2.2 * u, "#bda5b0")


def ardoises(T, pts, graine, u=1., taille=(22, 13)):
    """pan de toit en ardoises (polygone)"""
    p = np.asarray(pts, float)
    x0, y0 = p.min(0)
    x1, y1 = p.max(0)
    z = T.zone(x0, y0, x1 - x0, y1 - y0)
    hh, ww = T.a[z].shape
    S = T.S
    rng = np.random.default_rng(graine)
    bw, bh = taille[0] * u, taille[1] * u
    yy, xx = np.mgrid[0:hh, 0:ww].astype(F)
    yy, xx = yy / S, xx / S
    r = np.floor(yy / bh).astype(int)
    fy = yy / bh - r
    xd = xx / bw + (r % 2) * .5
    k = np.floor(xd).astype(int)
    fx = xd - k
    pal = np.stack([c(h) for h in ARDOISE])
    ny, nx = r.max() + 1, k.max() + 1
    col = pal[rng.integers(0, len(pal), (ny, nx))][r, k] + rng.normal(0, .016, (ny, nx)).astype(F)[r, k][..., None]
    arr = np.sqrt(np.maximum(0, 1 - ((fx - .5) * 2) ** 2)) * .45       # bas arrondi
    om = sstep(.62 + arr * .8, .74 + arr * .8, fy)
    col = col * (1 - .20 * np.clip(om, 0, 1) - .10 * sstep(.10, .02, np.minimum(fx, 1 - fx)))[..., None]
    col = col + (sstep(.02, .14, fy) * sstep(.34, .2, fy) * .045)[..., None]
    gx = xx / max(1, xx.max())
    col = mix(col, np.broadcast_to(c("#dfe9ea"), col.shape), (.20 * sstep(.8, 0, yy / max(1, yy.max())) + .10 * gx + .05 * bruit(hh, ww, 90 * S, 40 * S, graine + 1, 3, .6, False))[..., None].clip(0, 1))
    M = np.zeros((hh, ww), np.uint8)
    q = np.round((p * S - [z[1].start, z[0].start]) * 16).astype(np.int32)
    cv2.fillPoly(M, [q], 255, cv2.LINE_AA, 4)
    Mf = (M.astype(F) / 255)[..., None]
    T.im[z] = (T.im[z] * (1 - Mf) + np.clip(col, 0, 1) * 255 * Mf).astype(np.uint8)
    T.a[z] = np.maximum(T.a[z], M)


def corniche(T, x, y, w, ep=1., dents=True):
    """corniche de pierre moulurée ; y = haut"""
    T.ombre(R4(x + 4, y + 30 * ep, w - 8, 16 * ep), op=.50, fl=4 * ep)
    T.rect(x + 6 * ep, y + 18 * ep, w - 12 * ep, 14 * ep, "#d9c3bb")
    if dents:
        k = x + 12 * ep
        while k < x + w - 14 * ep:
            T.rect(k, y + 19 * ep, 9 * ep, 10 * ep, "#fbedd4")
            T.rect(k, y + 19 * ep, 2.4 * ep, 10 * ep, "#c2abb4")
            k += 17 * ep
    T.rect(x, y + 8 * ep, w, 11 * ep, CREME)
    T.rect(x, y + 17 * ep, w, 2.4 * ep, "#b9a2ae")
    T.rect(x - 5 * ep, y, w + 10 * ep, 9 * ep, CREME_L)
    T.rect(x - 5 * ep, y + 7.5 * ep, w + 10 * ep, 1.8 * ep, "#cdb7b8")


def bandeau(T, x, y, w, h=18):
    T.ombre(R4(x, y + h, w, 8), op=.42, fl=2.5)
    T.rect(x, y, w, h, CREME)
    T.rect(x, y, w, h * .32, CREME_L)
    T.rect(x, y + h - 2.6, w, 2.6, "#c0a9b2")


def chainage(T, x, y, w, h, u=1.):
    """chaîne d'angle en pierre alternée"""
    k, yy = 0, y
    while yy < y + h - 1:
        hh = min(26 * u, y + h - yy)
        l = w if k % 2 == 0 else w * .72
        T.rect(x, yy, l, hh - 1.6 * u, CREME if k % 3 else "#efdcc6")
        T.rect(x, yy, l, 3 * u, CREME_L)
        T.rect(x, yy, 3 * u, hh - 1.6 * u, CREME_O)
        T.rect(x, yy + hh - 1.8 * u, l, 1.8 * u, "#bba4ac")
        yy += hh
        k += 1


def lucarne(T, x, y, graine, w=64, h=78):
    T.ombre([(x - w / 2 - 6, y), (x + w / 2, y), (x + w / 2 - 14, y + h), (x - w / 2 - 34, y + h)], op=.4, fl=4)
    T.poly(R4(x - w / 2, y, w, h), CREME)
    T.poly(R4(x - w / 2, y, 7, h), CREME_O)
    fenetre(T, x - w / 2 + 12, y + 10, w - 24, h - 16, graine, enc=False, appui=False, cols=1, rangs=2, u=.8)
    T.poly([(x - w / 2 - 10, y + 2), (x, y - 34), (x + w / 2 + 10, y + 2)], "#cdb6b6")
    T.poly([(x - w / 2 - 2, y - 1), (x, y - 27), (x + w / 2 + 2, y - 1)], CREME)
    T.ligne([(x - w / 2 - 11, y + 1), (x, y - 36)], "#8ba4c4", 4)
    T.ligne([(x, y - 36), (x + w / 2 + 11, y + 1)], "#c9dbe4", 4)


def cheminee(T, x, y, h=90, w=54, tex=None):
    T.texture(x, y, w, h, tex)
    T.ombre(R4(x, y, w * .3, h), op=.38)
    T.rect(x - 6, y - 4, w + 12, 11, CREME)
    T.rect(x - 6, y - 4, w + 12, 3.5, CREME_L)
    T.rect(x - 6, y + 6, w + 12, 2, "#b39cab")
    for k in (.2, .6):
        T.rect(x + w * k, y - 24, 13, 21, "#cf8b70")
        T.rect(x + w * k, y - 24, 4, 21, "#a86f6c")
        T.rect(x + w * k - 1.5, y - 26, 16, 4, "#e6ad8d")


def drapeau(T, x, y, sens, ph, cols, graine, L=190, h=116):
    """drapeau ondulant au bout d'un mât vertical ; (x,y) = sommet du mât"""
    T.rect(x - 4, y, 8, ph, "#b9b7c9")
    T.rect(x, y, 4, ph, "#fdf5e6")
    T.ell(x, y - 5, 8, 8, "#f1c569")
    T.ell(x + 2.4, y - 7.4, 3.2, 3.2, "#fff3c9")
    n = 60
    t = np.linspace(0, 1, n)
    ond = lambda t: np.sin(t * 7.2 + graine) * 11 * t ** .7 + 14 * t ** 1.6
    X = x + sens * (4 + t * L * (1 - .04 * np.sin(t * 7)))
    for i in range(n - 1):
        pente = np.cos(t[i] * 7.2 + graine)
        for b0, b1, col in cols:
            col = mix(c(col), c("#fff6df") if pente * sens > 0 else c("#54589a"), abs(pente) * (.22 if pente * sens > 0 else .20))
            y0a, y0b = y + 8 + ond(t[i]) + h * b0, y + 8 + ond(t[i + 1]) + h * b0
            y1a, y1b = y + 8 + ond(t[i]) + h * b1, y + 8 + ond(t[i + 1]) + h * b1
            T.poly([(X[i], y0a), (X[i + 1] + sens * .7, y0b), (X[i + 1] + sens * .7, y1b), (X[i], y1a)], col)
    m = 24
    cx, cy = X[m], y + 8 + ond(t[m]) + h * .5
    et = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = 25 if k % 2 == 0 else 11
        et.append((cx + rr * math.cos(a) * .95, cy + rr * math.sin(a)))
    T.poly(et, "#ffe08a")


def texte(T, s_, cx, cy, corps, col, police="Montserrat-ExtraBold.ttf", esp=0, ombre=None):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(RACINE / "assets/fonts" / police), int(corps * T.S))
    larg = sum(f.getlength(ch) for ch in s_) + esp * T.S * (len(s_) - 1)
    x = cx * T.S - larg / 2
    im = Image.new("L", (T.im.shape[1], int(corps * T.S * 1.6)))
    d = ImageDraw.Draw(im)
    for ch in s_:
        d.text((x, im.height / 2), ch, font=f, fill=255, anchor="lm")
        x += f.getlength(ch) + esp * T.S
    M = np.asarray(im)
    y0 = int(cy * T.S - im.height / 2)
    for (dx, dy, k) in ([(ombre[0], ombre[1], ombre[2])] if ombre else []) + [(0, 0, col)]:
        Mr = np.roll(M, int(dx * T.S), 1).astype(F)[..., None] / 255
        yy = y0 + int(dy * T.S)
        z = slice(yy, yy + im.height)
        T.im[z] = (T.im[z] * (1 - Mr) + np.array(T.col(k)) * Mr).astype(np.uint8)


def romain(T, s_, cx, cy, h, ang, col, ep=1.):
    """chiffre romain dessiné en polygones (empattements), tourné de ang"""
    larg = {"I": .30, "V": .74, "X": .74}
    L = sum(larg[k] for k in s_) * h
    x = -L / 2
    P = []
    g, f, e = .150 * h * ep, .055 * h * ep, .05 * h * ep     # plein, délié, empattement
    H2 = h / 2

    def serif(a, b, y):
        P.append([(a, y - e / 2), (b, y - e / 2), (b, y + e / 2), (a, y + e / 2)])
    for k in s_:
        w = larg[k] * h
        if k == "I":
            m = x + w / 2
            P.append([(m - g / 2, -H2), (m + g / 2, -H2), (m + g / 2, H2), (m - g / 2, H2)])
            serif(m - g * .95, m + g * .95, -H2)
            serif(m - g * .95, m + g * .95, H2)
        elif k == "V":
            a, b = x + w * .20, x + w * .80
            m = x + w / 2
            P.append([(a - g / 2, -H2), (a + g / 2, -H2), (m + g * .35, H2), (m - g * .25, H2)])
            P.append([(b - f / 2, -H2), (b + f / 2, -H2), (m + g * .25, H2), (m - f * .3, H2)])
            serif(a - g * .9, a + g * .9, -H2)
            serif(b - g * .6, b + g * .6, -H2)
        else:
            a, b = x + w * .18, x + w * .82
            P.append([(a - g / 2, -H2), (a + g / 2, -H2), (b + g / 2, H2), (b - g / 2, H2)])
            P.append([(b - f / 2, -H2), (b + f / 2, -H2), (a + f / 2, H2), (a - f / 2, H2)])
            for q in (a, b):
                serif(q - g * .85, q + g * .85, -H2)
                serif(q - g * .85, q + g * .85, H2)
        x += w
    ca, sa = math.cos(ang), math.sin(ang)
    for p in P:
        T.poly([(cx + u * ca - v * sa, cy + u * sa + v * ca) for u, v in p], col)


def cadran(T, cx, cy, r, detail=1):
    """cadran complet de rayon r (bord compris) sans aiguilles"""
    T.ell(cx, cy, r, r, "#a58fa6")
    T.ell(cx + r * .012, cy - r * .012, r * .985, r * .985, "#efdcc6")
    T.ell(cx + r * .02, cy - r * .02, r * .955, r * .955, "#fdf0da")
    T.ell(cx, cy, r * .90, r * .90, "#b59d9f")
    # métal
    T.ell(cx, cy, r * .88, r * .88, "#5d7f9f")
    T.ell(cx - r * .008, cy + r * .008, r * .865, r * .865, "#9fc3d4")
    T.ell(cx, cy, r * .835, r * .835, "#4f6f92")
    # cadran crème
    T.ell(cx, cy, r * .815, r * .815, "#fbf0d8")
    for i in range(24):
        q = 1 - i / 24
        T.ell(cx + r * .06 * (1 - q), cy - r * .07 * (1 - q), r * .80 * q, r * .80 * q, mix(c("#f3e3c8"), c("#fffbee"), (i / 23) ** .6))
    enc = "#3f4f7a"
    a = np.linspace(0, 2 * math.pi, 181)
    for q, e in ((.775, .012), (.715, .006), (.475, .006)):
        T.ligne([(cx + r * q * math.cos(t), cy + r * q * math.sin(t)) for t in a], enc, max(.6, r * e), ferme=True)
    for k in range(60):
        t = k * math.pi / 30
        g = k % 5 == 0
        q0, q1, e = (.715, .775, .022) if g else (.728, .765, .008)
        T.ligne([(cx + r * q0 * math.cos(t), cy + r * q0 * math.sin(t)), (cx + r * q1 * math.cos(t), cy + r * q1 * math.sin(t))], enc, max(.6, r * e))
    noms = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for k, n in enumerate(noms):
        t = -math.pi / 2 + k * math.pi / 6
        romain(T, n, cx + r * .595 * math.cos(t), cy + r * .595 * math.sin(t), r * .185, t + math.pi / 2, enc, 1.15 if r < 300 else 1)
    # rosace centrale
    for k in range(12):
        t = k * math.pi / 6
        T.poly([(cx + r * .10 * math.cos(t - .16), cy + r * .10 * math.sin(t - .16)), (cx + r * .27 * math.cos(t), cy + r * .27 * math.sin(t)), (cx + r * .10 * math.cos(t + .16), cy + r * .10 * math.sin(t + .16))], "#ecd2a4")
    # ombre du bord sur le cadran (soleil à droite, en haut)
    A = np.linspace(0, 2 * math.pi, 90)
    ext = [(cx + r * .815 * math.cos(t), cy + r * .815 * math.sin(t)) for t in A]
    inn = [(cx - r * .035 + r * .80 * math.cos(t), cy + r * .045 + r * .80 * math.sin(t)) for t in A[::-1]]
    T.ombre(ext + inn, "#6a69a4", .38, r * .008)


def aiguille(T, cx, cy, L, larg, ang, col="#3a4a78", clair="#7d92bf"):
    """aiguille losangée ; ang = 0 vers le haut, sens horaire"""
    P = [(-larg * .35, L * .16), (-larg * .30, 0), (-larg * .5, -L * .62), (0, -L), (larg * .5, -L * .62), (larg * .30, 0), (larg * .35, L * .16)]
    ca, sa = math.cos(ang), math.sin(ang)
    f = lambda p: [(cx + u * ca - v * sa, cy + u * sa + v * ca) for u, v in p]
    T.poly(f(P), col)
    T.poly(f([(larg * .04, L * .14), (larg * .04, -L * .92), (larg * .34, -L * .62), (larg * .16, 0), (larg * .2, L * .14)]), clair)


ECOLE_H = dict(cx=1700, cy=278, r=132)


def ecole(aig=True):
    W, H = 3400, 1500
    S = 2
    rng = np.random.default_rng(88)
    T = Toile(W, H, S, "#cbb0a4", tx=False)
    tex = briques_tex(720, 384, 24, 12, 80, BRIQUE, "#ecd3bb", S, .8, 1.7)
    tex_s = (np.clip(tex.astype(F) / 255 * .97 + .01, 0, 1) * 255).astype(np.uint8)
    # ---------------- toits des ailes
    hc = 560                      # haut des murs des ailes
    for x0, x1 in ((150, 1290), (2110, 3250)):
        for k, cxm in enumerate((x0 + 330, x1 - 330)):
            cheminee(T, cxm - 27, 356, 120, 54, tex)
        ardoises(T, [(x0 - 20, hc + 4), (x0 + 60, 404), (x1 - 60, 404), (x1 + 20, hc + 4)], 81 + x0, taille=(24, 14))
        T.rect(x0 + 56, 398, x1 - x0 - 112, 9, "#a9c0d6")
        T.rect(x0 + 56, 398, x1 - x0 - 112, 3, "#e4eef0")
        for k in range(int((x1 - x0 - 140) // 36)):
            T.poly([(x0 + 76 + k * 36, 399), (x0 + 82 + k * 36, 386), (x0 + 88 + k * 36, 399)], "#8faccb")
        v0, v1 = (330, 1210) if x0 < 1000 else (2190, 3070)
        for k in range(4):
            lucarne(T, v0 + (v1 - v0) * (k + .5) / 4 + (18 if x0 < 1000 else -18), 456, 300 + k + x0, 62, 78)
    # ---------------- ailes
    def aile(x0, x1, g):
        T.texture(x0, hc, x1 - x0, H - hc, tex)
        # rez-de-chaussée en pierre à refends
        T.degr(x0, 1210, x1 - x0, 230, "#f8e8cf", "#f0dcc6")
        for y in range(1210, 1440, 29):
            T.rect(x0, y, x1 - x0, 1.8, "#cdb5b0")
            T.rect(x0, y + 1.8, x1 - x0, 1.6, "#fff6e4")
        xa, xb = x0, x1
        x0, x1 = (334, 1196) if g == 1 else (2204, 3066)
        n = 6
        p = (x1 - x0) / n
        for i in range(n):
            x = x0 + p * (i + .5)
            for j, (y, h) in enumerate(((640, 168), (930, 180))):
                fenetre(T, x - 38, y, 76, h, g * 100 + i * 7 + j, cols=2, rangs=3, rideau=rng.choice([0, 0, .22, .3]))
            fenetre(T, x - 40, 1246, 80, 156, g * 100 + i * 7 + 5, arc=True, cols=2, rangs=2)
            if i:
                xp = x0 + p * i
                T.ombre(R4(xp - 24, 596, 16, 614), op=.30, fl=3)
                T.rect(xp - 13, 594, 26, 616, "#e3a884")          # pilastre
                T.texture(xp - 13, 594, 26, 616, tex_s)
                T.ombre(R4(xp - 13, 594, 5, 616), op=.38)
                T.ombre(R4(xp + 7, 594, 6, 616), "#ffdfae", .34, mode="lumiere")
        x0, x1 = xa, xb
        bandeau(T, x0, 870, x1 - x0, 17)
        bandeau(T, x0, 1194, x1 - x0, 20)
        # soubassement
        T.degr(x0, 1440, x1 - x0, 60, "#d9c4bd", "#c3adb2")
        T.rect(x0, 1440, x1 - x0, 5, "#f8e9d4")
        corniche(T, x0, hc - 4, x1 - x0, 1.1)
        for i in range(1, n):
            xp = (334 if g == 1 else 2204) + p * i
            T.rect(xp - 18, 594, 36, 13, CREME)
            T.rect(xp - 18, 594, 36, 4, CREME_L)
            T.rect(xp - 18, 605, 36, 2, "#bba4ac")
            T.rect(xp - 18, 1184, 36, 10, CREME)
    aile(150, 1290, 1)
    aile(2110, 3250, 2)
    # ---------------- pavillons d'angle
    def pavillon(x0, x1, g):
        yt = 500
        T.ombre([(x0 - 58, yt + 80), (x0, yt + 20), (x0, H), (x0 - 58, H)], op=.42, fl=3)
        ardoises(T, [(x0 - 18, yt + 4), (x0 + 62, 306), (x1 - 62, 306), (x1 + 18, yt + 4)], 90 + g, taille=(24, 14))
        T.rect(x0 + 56, 300, x1 - x0 - 112, 9, "#c9dbe4")
        for x in (x0 + 64, x1 - 64):
            T.rect(x - 2.5, 262, 5, 40, "#7f9cc0")
            T.ell(x, 262, 7, 7, "#f1cf86")
        T.texture(x0, yt, x1 - x0, H - yt, tex)
        T.ombre(R4(x0, yt, x1 - x0, H - yt), "#ffd9a8", .10, mode="lumiere")
        T.degr(x0, 1210, x1 - x0, 230, "#f8e8d0", "#ecd8c6")
        for y in range(1210, 1440, 29):
            T.rect(x0, y, x1 - x0, 1.8, "#cdb5b0")
            T.rect(x0, y + 1.8, x1 - x0, 1.6, "#fff6e4")
        chainage(T, x0, yt + 34, 40, 1210 - yt - 34)
        chainage(T, x1 - 40, yt + 34, 40, 1210 - yt - 34)
        xm = (x0 + x1) / 2
        fenetre(T, xm - 52, 610, 104, 206, g + 1, arc=True, cols=2, rangs=3)
        fenetre(T, xm - 50, 926, 100, 186, g + 2, cols=2, rangs=3, rideau=.24)
        fenetre(T, xm - 48, 1240, 96, 164, g + 3, arc=True, cols=2, rangs=2)
        lucarne(T, xm, 392, g + 4, 74, 88)
        bandeau(T, x0 - 4, 870, x1 - x0 + 8, 17)
        bandeau(T, x0 - 4, 1194, x1 - x0 + 8, 20)
        T.degr(x0 - 5, 1440, x1 - x0 + 10, 60, "#dfcac0", "#c8b2b5")
        T.rect(x0 - 5, 1440, x1 - x0 + 10, 5, "#f8e9d4")
        corniche(T, x0 - 6, yt - 6, x1 - x0 + 12, 1.2)
    pavillon(50, 330, 910)
    pavillon(3070, 3350, 940)
    # ---------------- corps central
    x0, x1, yt = 1210, 2190, 440
    drapeau(T, 1300, 118, -1, 340, [(0, .5, "#2f7fc4"), (.5, 1, "#f7f0dc")], 1.)
    drapeau(T, 2100, 118, -1, 340, [(0, .5, "#e2705c"), (.5, 1, "#f7f0dc")], 2.6)
    ardoises(T, [(x0 - 16, yt + 6), (x0 + 110, 292), (x1 - 110, 292), (x1 + 16, yt + 6)], 95, taille=(24, 14))
    T.rect(x0 + 104, 286, x1 - x0 - 208, 9, "#c9dbe4")
    lucarne(T, 1392, 352, 71, 66, 80)
    lucarne(T, 2008, 352, 72, 66, 80)
    T.ombre([(x0 - 96, yt + 130), (x0, yt + 30), (x0, H), (x0 - 96, H)], op=.46, fl=3)
    T.texture(x0, yt, x1 - x0, H - yt, tex)
    T.ombre(R4(x0, yt, x1 - x0, H - yt), "#ffd9a8", .12, mode="lumiere")
    T.degr(x0, 1130, x1 - x0, 310, "#fbecd4", "#ecd9c7")
    for y in range(1130, 1440, 31):
        T.rect(x0, y, x1 - x0, 1.8, "#d0b8b1")
        T.rect(x0, y + 1.8, x1 - x0, 1.6, "#fff8e8")
    chainage(T, x0, yt + 34, 46, 1050 - yt - 34, 1.1)
    chainage(T, x1 - 46, yt + 34, 46, 1050 - yt - 34, 1.1)
    # grands pilastres crème
    for xp in (1452, 1948):
        T.ombre(R4(xp - 44, 500, 24, 548), op=.34, fl=4)
        T.degr(xp - 27, 500, 54, 548, "#fbeed8", "#efdcc8")
        T.rect(xp - 27, 500, 9, 548, CREME_O)
        T.rect(xp + 19, 500, 8, 548, "#fffaec")
        for k in (-9, 1, 11):
            T.rect(xp + k, 540, 2.2, 480, "#d5c0ba")
        T.rect(xp - 34, 492, 68, 20, CREME_L)
        T.rect(xp - 34, 510, 68, 3, "#bba4ac")
        T.rect(xp - 34, 1028, 68, 20, CREME)
    for i, x in enumerate((1335, 1575, 1700, 1825, 2065)):
        g = i in (0, 4)
        w = 100 if g else 88
        fenetre(T, x - w / 2, 556, w, 196, 700 + i, arc=True, cols=2, rangs=3, rideau=.2 if i == 1 else 0)
        fenetre(T, x - w / 2, 838, w, 172, 720 + i, cols=2, rangs=3, rideau=.26 if i in (0, 3) else 0)
    bandeau(T, x0 - 4, 790, x1 - x0 + 8, 17)
    # frise avec le nom de l'école
    T.ombre(R4(x0, 1136, x1 - x0, 12), op=.4, fl=4)
    T.degr(x0 - 6, 1048, x1 - x0 + 12, 88, "#fff4de", "#f3e1ca")
    T.rect(x0 - 10, 1044, x1 - x0 + 20, 9, CREME_L)
    T.rect(x0 - 10, 1052, x1 - x0 + 20, 2.4, "#c2abb0")
    T.rect(x0 - 10, 1130, x1 - x0 + 20, 9, CREME)
    T.rect(x0 - 10, 1137, x1 - x0 + 20, 2.6, "#b39cab")
    texte(T, "ÉCOLE  FPE", 1700, 1090, 62, "#33578c", esp=20, ombre=(-2, 2.4, "#d2bdb6"))
    for sx in (-1, 1):
        for k in range(3):
            T.ell(1700 + sx * (330 + k * 44), 1092, 9 - k * 1.5, 9 - k * 1.5, "#e0b56c")
    # fenêtres du rez-de-chaussée
    for i, x in enumerate((1318, 1450, 1950, 2082)):
        fenetre(T, x - 45, 1196, 90, 200, 740 + i, arc=True, cols=2, rangs=2)
    T.degr(x0 - 6, 1440, x1 - x0 + 12, 60, "#e2cec2", "#cab4b6")
    T.rect(x0 - 6, 1440, x1 - x0 + 12, 5, "#fbeed8")
    # porche
    T.ombre([(1500, 1160), (1540, 1160), (1540, 1450), (1466, 1450), (1466, 1200)], op=.42, fl=5)
    T.poly(R4(1532, 1160, 336, 290), "#fdf0da")
    ar = [(1700 + 108 * math.cos(t), 1290 + 108 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 50)]
    T.poly([(px + (px - 1700) * .13, 1290 + (py - 1290) * 1.13) for px, py in ar] + [(1822, 1450), (1578, 1450)], CREME_O)
    T.poly([(px + (px - 1700) * .11 + 2, 1290 + (py - 1290) * 1.11) for px, py in ar] + [(1822, 1450), (1582, 1450)], CREME_L)
    T.poly(ar + [(1808, 1450), (1592, 1450)], "#7a7299")
    # imposte vitrée
    z = T.zone(1592, 1182, 216, 108)
    v = reflet(T.a[z].shape[0], T.a[z].shape[1], 777)
    M = np.zeros(T.a[z].shape, np.uint8)
    q = np.array([(1700 + 98 * math.cos(t), 1288 + 98 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 50)])
    cv2.fillPoly(M, [np.round((q * S - [z[1].start, z[0].start]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    Mf = (M / 255.)[..., None]
    T.im[z] = (T.im[z] * (1 - Mf) + v * Mf).astype(np.uint8)
    for a in np.linspace(math.pi, 2 * math.pi, 7)[1:-1]:
        T.ligne([(1700 + 34 * math.cos(a), 1288 + 34 * math.sin(a)), (1700 + 98 * math.cos(a), 1288 + 98 * math.sin(a))], CREME_L, 4)
    T.ligne([(1700 + 34 * math.cos(a), 1288 + 34 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 30)], CREME_L, 4)
    T.ombre([(1592, 1182), (1808, 1182), (1808, 1230), (1700, 1206), (1592, 1290)], "#4c5f9c", .35, 4)
    # vantaux bleus vitrés
    T.rect(1592, 1284, 216, 10, CREME_L)
    for sx in (0, 1):
        x = 1596 + sx * 106
        T.degr(x, 1294, 98, 156, "#3f78b2", "#34659b")
        T.rect(x, 1294, 4, 156, "#2f568c")
        T.rect(x + 94, 1294, 4, 156, "#7fb2d8")
        z = T.zone(x + 14, 1308, 70, 80)
        T.im[z] = reflet(T.a[z].shape[0], T.a[z].shape[1], 780 + sx)
        T.rect(x + 47, 1308, 4, 80, "#5a93c6")
        T.rect(x + 14, 1346, 70, 4, "#5a93c6")
        T.rect(x + 14, 1402, 70, 34, "#2f5c94")
        T.rect(x + 17, 1405, 67, 31, "#4a86be")
        T.rect(x + (84 if sx == 0 else 8), 1386, 6, 20, "#f1cf86")
    # colonnes et fronton du porche
    for xc in (1552, 1848):
        T.ombre(R4(xc - 34, 1176, 18, 270), op=.4, fl=3)
        T.degr(xc - 19, 1176, 38, 266, "#fff6e4", "#f3e2cc")
        T.rect(xc - 19, 1176, 9, 266, "#ccb6ba")
        T.rect(xc - 10, 1176, 5, 266, "#e8d6c8")
        T.rect(xc + 12, 1176, 7, 266, "#fffdf2")
        T.rect(xc - 25, 1164, 50, 14, CREME_L)
        T.rect(xc - 25, 1176, 50, 3, "#b9a2ae")
        T.rect(xc - 25, 1430, 50, 16, CREME)
    T.ombre(R4(1512, 1172, 376, 14), op=.5, fl=4)
    T.rect(1512, 1146, 376, 26, CREME)
    T.rect(1506, 1140, 388, 9, CREME_L)
    T.rect(1512, 1168, 376, 4, "#bca5b0")
    # marches
    for k in range(4):
        xa, y = 1500 - k * 22, 1448 + k * 13
        T.rect(xa, y, 3400 - 2 * xa, 13, "#d3bdb9")
        T.rect(xa, y, 3400 - 2 * xa, 6, "#fff3de")
        T.rect(xa, y + 11, 3400 - 2 * xa, 2, "#b098a6")
    corniche(T, x0 - 10, yt - 8, x1 - x0 + 20, 1.35)
    # ---------------- étage de l'horloge
    hx, hy, hr = ECOLE_H["cx"], ECOLE_H["cy"], ECOLE_H["r"]
    a0, a1 = 1508, 1892
    # ailerons en volute
    for s_ in (-1, 1):
        xb = a0 if s_ < 0 else a1
        t = np.linspace(0, math.pi / 2, 30)
        cu = [(xb + s_ * (92 - 88 * math.sin(u)), 434 - 160 * (1 - math.cos(u))) for u in t]
        T.poly([(xb, 434)] + cu + [(xb, 268)], CREME if s_ > 0 else "#e7d3c6")
        T.ligne(cu, CREME_L if s_ > 0 else "#d9c3bd", 7)
        T.ell(xb + s_ * 74, 420, 16, 16, CREME_L if s_ > 0 else "#e2cec2")
        T.ell(xb + s_ * 74, 420, 8, 8, "#c2abb0")
    T.texture(a0, 104, a1 - a0, 330, tex)
    T.ombre(R4(a0, 104, a1 - a0, 330), "#ffd9a8", .14, mode="lumiere")
    for x in (a0, a1 - 44):
        T.degr(x, 104, 44, 330, "#fdf0da", "#f1dfca")
        T.rect(x, 104, 7, 330, CREME_O)
        T.rect(x + 37, 104, 7, 330, "#fffaec")
        T.rect(x + 14, 150, 2, 250, "#d8c3bc")
        T.rect(x + 26, 150, 2, 250, "#d8c3bc")
    corniche(T, a0 - 12, 92, a1 - a0 + 24, 1.1)
    # fronton triangulaire
    T.poly([(a0 - 26, 96), (hx, 6), (a1 + 26, 96)], "#c4adb4")
    T.poly([(a0 - 14, 93), (hx, 12), (a1 + 22, 93)], CREME_L)
    T.poly([(a0 + 34, 88), (hx, 27), (a1 - 34, 88)], "#d9c3bd")
    T.poly([(a0 + 44, 88), (hx + 3, 31), (a1 - 36, 88)], "#f3e0c8")
    T.ell(hx, 68, 13, 13, "#e3b970")
    T.ell(hx + 2, 66, 9, 9, "#ffe7a8")
    # horloge
    T.ombre([(hx - 12 + hr * 1.06 * math.cos(t), hy + 13 + hr * 1.06 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)], op=.5, fl=5)
    T.ell(hx, hy, hr + 14, hr + 14, "#c9b2b4")
    T.ell(hx + 2, hy - 2, hr + 12, hr + 12, CREME)
    for k in range(4):
        t = k * math.pi / 2
        x, y = hx + (hr + 6) * math.cos(t), hy + (hr + 6) * math.sin(t)
        T.ell(x, y, 15, 15, "#c4adb4")
        T.ell(x + 1.5, y - 1.5, 12, 12, CREME_L)
    cadran(T, hx, hy, hr, 0)
    if aig:
        T.ombre([(hx - 5 + 7 * math.cos(t), hy + 6 + 7 * math.sin(t)) for t in np.linspace(0, 6.28, 20)], op=.3, fl=2)
        aiguille(T, hx, hy, hr * .46, 13, math.radians(152 + 5), clair="#6f86b8")
        aiguille(T, hx, hy, hr * .68, 9, math.radians(60), clair="#6f86b8")
    T.ell(hx, hy, 9, 9, "#d9a95c")
    T.ell(hx + 1.6, hy - 1.6, 5, 5, "#ffe7a8")
    # ---------------- passe peinte
    r, a = T.fin()
    del T
    rr = saigne(r, a, tx=False)
    k = kuwahara(rr, 1.8, tx=False)
    yy, xx = np.mgrid[0:H, 0:W].astype(F)
    g = np.hypot(xx - hx, yy - hy) < hr * 1.02                  # l'horloge reste nette
    k = np.where(flou(g.astype(F), 2, tx=False)[..., None] > .5, rr, mix(rr, k, .72))
    v = bruit(H, W, 420, 300, 85, 3, .6, False) * .022 + bruit(H, W, 60, 90, 86, 3, .6, False) * .010
    k = k * (1 + v)[..., None]
    lum = (xx / W - .5) * .10 + (.5 - yy / H) * .08
    k = k * (1 + lum)[..., None]
    k = mix(k, np.broadcast_to(c("#a9a6d6"), k.shape), (.08 * sstep(.75, 0, xx / W) * sstep(500, 1500, yy))[..., None])
    k = mix(k, np.broadcast_to(c("#fff0d0"), k.shape), (.09 * sstep(.4, 1, xx / W) * sstep(1400, 300, yy))[..., None])
    # ---------------- lierre et massifs au pied
    im = (np.clip(k, 0, 1) * 255).astype(np.uint8)
    al = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    B = []
    for x0, l, h in ((60, 150, 760), (3280, 80, 420), (1240, 60, 300)):
        n = int(l * h / 900)
        for _ in range(n):
            t = rng.uniform(0, 1) ** .8
            y = 1500 - t * h
            x = x0 + rng.normal(0, l * .28 * (1 - t * .7)) + math.sin(t * 5) * 14
            B.append((x, y, rng.uniform(13, 26) * (1.15 - .5 * t), rng.normal(0, 10), rng.normal(.10, .22)))
    B = [b for b in B if b[2] + 12 < b[0] < W - b[2] - 12]
    feuillage(im, al, B, rng, ["#3a6f4a", "#4f8a48", "#74a84c", "#a3c65c", "#d3de80"], 6, .75, tx=False, fond=False, modele=.7)
    B = []
    for a_, b_ in ((345, 1185), (2215, 3055)):
        x = a_
        while x < b_:
            r_ = rng.uniform(26, 44)
            B += couronne(rng, x, 1500 - r_ * .55, r_ * 1.35, r_ * 1.0, 9, .42, .0)
            x += r_ * rng.uniform(1.2, 1.9)
    feuillage(im, al, B, rng, VERT, 6, 1.1, tx=False, modele=.85)
    # fleurs
    for _ in range(330):
        a_, b_ = ((345, 1185), (2215, 3055))[rng.integers(2)]
        x, y = rng.uniform(a_, b_), rng.uniform(1452, 1494)
        col = [(255, 246, 226), (255, 206, 120), (246, 148, 140)][rng.integers(3)]
        cv2.circle(im, (int(x), int(y)), int(rng.integers(2, 5)), col, -1, cv2.LINE_AA)
    k, a = im.astype(F) / 255, al.astype(F) / 255
    sauve("ecole.png" if aig else "ecole_sans_aiguilles.png", k, a, tx=False)


def ecole_sans_aiguilles():
    ecole(False)


# ------------------------------------------------------------------ 2. plein ciel
def ciel_haut():
    W, H = 3840, 2160
    yy = np.arange(H, dtype=F)[:, None]
    g = degrade_ciel(H, W, [(0, "#0b56a8"), (420, "#1272c4"), (900, "#2794d8"), (1300, "#5bbbe4"), (1600, "#a3dcec"), (1800, "#dfe9ee"),
                            (1960, "#fbe6d4"), (2160, "#ffdcb8")], 201, 26)
    ci = cirrus(H, W, 221, 40, 1100, .55, vague=.5)
    g = mix(g, np.broadcast_to(c("#f3fbff"), g.shape), ci[..., None] * .6)
    rng = np.random.default_rng(23)

    def plan(L, base, graine, ech, voile_c, voile_q, bas, lum=.05, contraste=1., col=False):
        nonlocal g
        B = []
        for x, w, h, t in L:
            B += cumulus(rng, x, base + rng.uniform(-20, 20), w, h, t, .72 if col else 1., lum, colonne=col)
        r, a = nuage_peint(H, W, B, graine, pied=bas, ech=ech, defo=ech * 1.05, contraste=contraste)
        r = mix(r, np.broadcast_to(c(voile_c), r.shape), voile_q)
        r = mix(r, np.broadcast_to(c("#ffdcc0"), r.shape), (.34 * sstep(bas[0] - 260, bas[1], yy))[..., None])
        g = pose(g, r, a)
    # horizon : mer de nuages lointaine, bleutée
    plan([(k * 480 + rng.uniform(-60, 60), 760, rng.uniform(120, 230), 4) for k in range(8)], 1640, 231, .55, "#cfe2f2", .42, (1580, 1680))
    plan([(300, 900, 520, 4), (1330, 640, 330, 3), (2130, 760, 640, 4), (3270, 860, 400, 4)], 1730, 241, .75, "#d5e4f2", .26, (1620, 1760))
    # colonnes
    plan([(860, 1150, 1230, 5), (2780, 1250, 960, 5)], 1880, 251, 1.1, "#dfe8f4", .06, (1720, 1930), col=True)
    # mer de nuages, devant
    plan([(k * 640 + rng.uniform(-80, 80), 1050, rng.uniform(230, 400), 4) for k in range(6)], 2030, 261, 1.0, "#ffffff", .0, (1900, 2110), .10)
    plan([(k * 768 + 300 + rng.uniform(-90, 90), 1250, rng.uniform(190, 330), 4) for k in range(5)], 2260, 271, 1.35, "#fff4ec", .12, (2300, 2500), .02, contraste=.72)
    # petits nuages en altitude
    for k, (x, y, w, h, t, e) in enumerate(((1700, 520, 760, 200, 5, .95), (3420, 380, 560, 140, 4, .8), (120, 330, 460, 110, 4, .7), (2140, 960, 360, 90, 3, .6),
                                            (3700, 900, 420, 110, 4, .65), (2560, 250, 340, 70, 3, .6), (1240, 860, 300, 70, 3, .55))):
        colle(g, None, *nuage_local(rng, x, y, w, h, t, 2810 + 7 * k, e, H, W))
    g = peinture(g, 291, 3, .006, teinte=.006)
    sauve("ciel_haut.png", g)


# ------------------------------------------------------------------ 3. nuages proches
def nuages_pres():
    W, H = 3840, 900
    rng = np.random.default_rng(33)
    R = np.empty((H, W, 3), F)
    R[:] = c("#f1e6ee")
    A = np.zeros((H, W), F)
    for k, (x, y, w, h, t, e) in enumerate(((2280, 420, 760, 260, 4, 1.2), (820, 770, 1450, 600, 5, 1.7), (3150, 790, 1080, 470, 4, 1.5))):
        colle(R, A, *nuage_local(rng, x, y, w, h, t, 350 + 9 * k, e, H, W, mou=1.7, taille=1.15))
    yy = np.arange(H, dtype=F)[:, None]
    A = A * sstep(0, 40, yy) * sstep(H, H - 60, yy)
    R = peinture(saigne(R, A), 37, 3, .008)
    sauve("nuages_pres.png", flou(R, 1.2), flou(A, 1.4) * sstep(0, 6, yy) * sstep(H, H - 6, yy))


# ------------------------------------------------------------------ 9. mur en gros
def mur():
    N = 2048
    S = 1
    T = Toile(N, N, S, "#d0a08a", tx=True)
    tex = briques_tex(N, N, 64, 32, 90, BRIQUE, "#ecd4bf", S, 1., 3.4)
    T.im[:] = tex
    T.a[:] = 255
    P = 1024
    for j in range(2):
        y = j * P
        for i in range(2):
            x = i * P
            # chaîne de pierre entre les travées (à cheval sur x)
            for k0 in (x - 60,):
                if j == 0:
                    T.ombre(R4(k0 - 34, -60, 34, N + 120), op=.34, fl=6)
                for q in range(16):
                    yy = y + q * 64
                    l = 120 if q % 2 == 0 else 88
                    xx = k0 + (120 - l) / 2
                    T.poly(R4(xx, yy, l, 62), "#f3e2ca" if q % 3 else "#eedac4")
                    T.poly(R4(xx, yy, l, 6), CREME_L)
                    T.poly(R4(xx, yy, 6, 62), CREME_O)
                    T.poly(R4(xx + l - 6, yy, 6, 62), "#fffaec")
                    T.poly(R4(xx, yy + 57, l, 5), "#bfa8b0")
            fenetre(T, x + 312, y + 236, 400, 640, 900 + j * 2 + i, cols=2, rangs=3, u=4.2, rideau=(.0, .22, .26, 0)[j * 2 + i])
    for j in range(2):
        # bandeau d'étage
        y = j * P
        T.ombre(R4(0, y + 78, N, 34), op=.45, fl=8)
        T.im[y:y + 84] = c255(CREME)
        T.im[y:y + 24] = c255(CREME_L)
        T.im[y + 24:y + 28] = c255("#d9c4bd")
        T.im[y + 74:y + 84] = c255("#bda6b1")
        for k in range(16):
            T.poly(R4(k * 128 + 40, y + 28, 2.5, 46), "#d5c0ba")
    r = T.im.astype(F) / 255
    k = kuwahara(r, 2.6, tx=True, ty=True)
    k = mix(r, k, .8)
    v = bruit(N, N, 420, 520, 91, 3, .6, True, True) * .022 + bruit(N, N, 40, 90, 92, 3, .6, True, True) * .010
    t = bruit(N, N, 340, None, 93, 2, .6, True, True) * .010
    k = k * (1 + v)[..., None] + t[..., None] * np.array([1, .2, -1], F)
    sauve("mur.png", k, tx=True, ty=True)


# ------------------------------------------------------------------ 10. horloge en gros plan
def horloge():
    N = 1400
    m = N / 2
    T = Toile(N, N, 2, "#d9c5bd", tx=False)
    A = np.linspace(0, 2 * math.pi, 240, endpoint=False)
    # couronne de pierre appareillée
    R = 690
    T.ell(m, m, R, R, "#b59db0")
    T.ell(m + 5, m - 5, R - 7, R - 7, "#f1dfc9")
    n = 24
    pal = ["#f3e2cb", "#ecd8c3", "#f8ead4", "#e9d3c2", "#f1ddc6"]
    rng = np.random.default_rng(100)
    for k in range(n):
        a0, a1 = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
        t = np.linspace(a0 + .008, a1 - .008, 14)
        P = [(m + (R - 14) * math.cos(u), m + (R - 14) * math.sin(u)) for u in t] + [(m + (R - 84) * math.cos(u), m + (R - 84) * math.sin(u)) for u in t[::-1]]
        am = (a0 + a1) / 2
        l = math.cos(am) * .62 - math.sin(am) * .6
        base = c(pal[rng.integers(5)])
        T.poly(P, mix(base, c("#fffaf0") if l > 0 else c("#c3adbd"), abs(l) * .5))
        T.ligne([P[0], P[-1]], "#b9a1ac", 4)
        T.ligne(P[:14], "#fffaf0" if l > 0 else "#cdb8bf", 4)
        T.ligne(P[14:], "#b7a0ac" if l > 0 else "#ead8cb", 4)
    # quatre clés
    for k in range(4):
        a = k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        f = lambda p: [(m + u * ca - v * sa, m + u * sa + v * ca) for u, v in p]
        T.ombre([(px - 10, py + 12) for px, py in f([(R - 96, -46), (R + 2, -60), (R + 2, 60), (R - 96, 46)])], op=.35, fl=8)
        T.poly(f([(R - 96, -46), (R + 4, -60), (R + 4, 60), (R - 96, 46)]), CREME_L)
        T.poly(f([(R - 84, -36), (R - 8, -46), (R - 8, 46), (R - 84, 36)]), CREME)
        T.poly(f([(R - 66, 0), (R - 46, -18), (R - 26, 0), (R - 46, 18)]), "#e0b56c")
    # métal
    for r, col in ((604, "#8a7793"), (598, "#4f7396"), (590, "#7fa9c4"), (572, "#b7d8e0"), (560, "#8db6cc"), (546, "#557da1"), (532, "#3f6189")):
        T.ell(m, m, r, r, col)
    # reflets du métal
    for a0, a1, r, col, e in ((-1.25, -.25, 580, "#eef9f7", 10), (-1.0, -.45, 568, "#ffffff", 5), (1.9, 2.9, 580, "#5f86aa", 12), (2.1, 2.7, 553, "#8fb4cc", 5), (-.95, -.4, 541, "#a8cfdd", 5)):
        T.ligne([(m + r * math.cos(t), m + r * math.sin(t)) for t in np.linspace(a0, a1, 60)], col, e)
    for k in range(48):                 # rivets
        a = k * math.pi / 24 + math.pi / 48
        x, y = m + 566 * math.cos(a), m + 566 * math.sin(a)
        T.ell(x - 1.5, y + 2, 7.5, 7.5, "#5b83a6")
        T.ell(x, y, 6.5, 6.5, "#cfe6ea")
        T.ell(x + 1.8, y - 2, 2.6, 2.6, "#ffffff")
    # cadran
    r = 660.
    T.ell(m, m, 524, 524, "#fbf0d8")
    im = T.im
    S = T.S
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(F)
    d = np.hypot(xx / S - m, yy / S - m)
    n_ = bruit(im.shape[0], im.shape[1], 260, None, 101, 3, .55, False) * .07 + bruit(im.shape[0], im.shape[1], 60, 34, 102, 2, .6, False) * .05
    g = .72 + ((xx / S - m) - (yy / S - m)) / 1400 * .34 - .20 * sstep(330, 524, d) + n_
    cr = rampe(np.clip(g, 0, 1), [(0, "#dcc6b4"), (.4, "#efdcc0"), (.7, "#fbf0d8"), (1, "#fffcf0")])
    M = (d < 523).astype(np.uint8)
    im[M > 0] = (np.clip(cr[M > 0], 0, 1) * 255).astype(np.uint8)
    del cr, g, n_, xx, yy
    enc, or_ = "#35466f", "#d8ab62"
    R0 = 524
    for q, e in ((.965, 7), (.885, 3.5), (.575, 4), (.555, 1.8)):
        T.ligne([(m + R0 * q * math.cos(t), m + R0 * q * math.sin(t)) for t in A], enc, e, ferme=True)
    for k in range(60):
        t = k * math.pi / 30
        if k % 5 == 0:
            f = lambda p: [(m + u * math.cos(t) - v * math.sin(t), m + u * math.sin(t) + v * math.cos(t)) for u, v in p]
            T.poly(f([(R0 * .892, 0), (R0 * .925, -11), (R0 * .958, 0), (R0 * .925, 11)]), enc)
            T.poly(f([(R0 * .903, 0), (R0 * .925, -6), (R0 * .947, 0), (R0 * .925, 6)]), or_)
        else:
            T.ligne([(m + R0 * .895 * math.cos(t), m + R0 * .895 * math.sin(t)), (m + R0 * .955 * math.cos(t), m + R0 * .955 * math.sin(t))], enc, 3.4)
    for k, s_ in enumerate(["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]):
        t = -math.pi / 2 + k * math.pi / 6
        x, y = m + R0 * .73 * math.cos(t), m + R0 * .73 * math.sin(t)
        romain(T, s_, x - 1.8, y + 2.4, 124, t + math.pi / 2, "#cdb4a4", .92)
        romain(T, s_, x, y, 124, t + math.pi / 2, enc, .92)
    # rosace
    for k in range(24):
        t = k * math.pi / 12
        L = 262 if k % 2 == 0 else 190
        w = .085 if k % 2 == 0 else .06
        p0 = [(m + 62 * math.cos(t), m + 62 * math.sin(t)), (m + 120 * math.cos(t - w), m + 120 * math.sin(t - w)), (m + L * math.cos(t), m + L * math.sin(t)), (m + 120 * math.cos(t + w), m + 120 * math.sin(t + w))]
        T.poly(p0, "#ead2a6" if k % 2 == 0 else "#d9d3cf")
        T.poly([p0[0], p0[1], p0[2]], "#dfc08a" if k % 2 == 0 else "#c5c6d2")
    T.ligne([(m + 62 * math.cos(t), m + 62 * math.sin(t)) for t in A], enc, 3, ferme=True)
    # ombre portée du bord
    ext = [(m + 527 * math.cos(t), m + 527 * math.sin(t)) for t in np.r_[A, 0]]
    inn = [(m - 22 + 519 * math.cos(t), m + 28 + 519 * math.sin(t)) for t in np.r_[A, 0][::-1]]
    T.ombre(ext + inn, "#6a69a4", .42, 7)
    # reflet de verre très doux
    T.ombre([(m + 60, m - 508), (m + 230, m - 462), (m - 330, m + 398), (m - 440, m + 262)], "#ffffff", .10, 10, mode="lumiere")
    r_, a = T.fin()
    k = kuwahara(saigne(r_, a, False), 2.2, tx=False)
    k = mix(r_, k, .75)
    k = k * (1 + bruit(N, N, 260, None, 103, 3, .6, False) * .016)[..., None]
    sauve("horloge.png", k, a, tx=False)
    # aiguilles : pivot en bas de l'image
    for nom, L, w, W_, H_ in (("aiguille_h.png", 330, 62, 180, 460), ("aiguille_m.png", 480, 46, 160, 620)):
        T = Toile(W_, H_, 2, "#4a5c8c", tx=False)
        px, py = W_ / 2, H_ - 100
        ou, cl, mo = "#33446e", "#8aa0cf", "#4d6197"
        # fût, losange ajouré, pointe
        P = [(-w * .16, 66), (-w * .13, 0), (-w * .11, -L * .52), (-w * .5, -L * .68), (-w * .12, -L * .84), (0, -L), (w * .12, -L * .84), (w * .5, -L * .68), (w * .11, -L * .52), (w * .13, 0), (w * .16, 66)]
        T.poly([(px + u, py + v) for u, v in P], ou)
        T.poly([(px + u * .72, py + v) for u, v in [(-w * .12, 60), (-w * .10, -L * .52), (-w * .45, -L * .68), (-w * .08, -L * .84), (0, -L * .97), (w * .08, -L * .84), (w * .45, -L * .68), (w * .10, -L * .52), (w * .12, 60)]], mo)
        T.poly([(px + u, py + v) for u, v in [(w * .02, 60), (w * .02, -L * .95), (w * .08, -L * .83), (w * .34, -L * .68), (w * .07, -L * .53), (w * .09, 60)]], cl)
        T.poly([(px, py - L * .60), (px + w * .20, py - L * .68), (px, py - L * .77), (px - w * .20, py - L * .68)], or_)
        T.poly([(px, py - L * .60), (px + w * .20, py - L * .68), (px, py - L * .77)], "#ffe3a0")
        T.ell(px, py + 70, w * .30, w * .30, ou)
        T.ell(px + 2, py + 68, w * .20, w * .20, mo)
        T.ell(px, py, 40, 40, ou)
        T.ell(px, py, 35, 35, or_)
        T.ell(px + 4, py - 4, 26, 26, "#f0cd85")
        T.ell(px + 10, py - 10, 9, 9, "#fff6d6")
        T.ell(px, py, 6, 6, "#8a6a52")
        r_, a = T.fin()
        r_ = mix(r_, kuwahara(saigne(r_, a, False), 2, tx=False), .7)
        sauve(nom, r_, a, tx=False)


# ------------------------------------------------------------------ 12. pelouse vue du dessus
def herbe_dessus():
    N = 2048
    rng = np.random.default_rng(120)
    g = bruit(N, N, 330, None, 121, 3, .6, True, True) * .10 + bruit(N, N, 90, None, 122, 3, .6, True, True) * .06
    P = [(0, "#4d8f45"), (.3, "#62a247"), (.55, "#7eb64c"), (.8, "#a0cb59"), (1, "#c5de74")]
    im = (rampe(np.clip(.47 + g, 0, 1), P) * 255).astype(np.uint8)
    lut = lut_pal([q[1] for q in P])
    ang = bruit(N, N, 300, None, 123, 2, .5, True, True) * .5
    for passe, (n, L, e, op) in enumerate(((26000, 17, 4.5, .0), (30000, 13, 3, .03), (15000, 10, 2, .08))):
        xs, ys = rng.integers(0, N, n), rng.integers(0, N, n)
        a = -math.pi / 2 + ang[ys, xs] + rng.normal(0, .42, n)
        v = np.clip(.45 + g[ys, xs] + rng.normal(op, .085, n), 0, 1)
        l = L * rng.uniform(.6, 1.4, n)
        for i in range(n):
            q = lut[int(v[i] * 63)]
            col = (float(q[0]), float(q[1]), float(q[2]))
            x, y = int(xs[i]), int(ys[i])
            for k in (0, -N, N):
                if not -30 < x + k < N + 30:
                    continue
                for m in (0, -N, N):
                    if -30 < y + m < N + 30:
                        cv2.ellipse(im, (x + k, y + m), (int(l[i]), max(1, int(e))), math.degrees(a[i]), 0, 360, col, -1, cv2.LINE_AA)
    # petites fleurs, en semis
    for _ in range(16):
        cx, cy = rng.uniform(0, N, 2)
        col = [c255("#fff8e6"), c255("#ffe59a"), c255("#f6cfe0")][rng.integers(3)]
        for _ in range(rng.integers(3, 8)):
            x, y = (cx + rng.normal(0, 60)) % N, (cy + rng.normal(0, 60)) % N
            if not (12 < x < N - 12 and 12 < y < N - 12):
                continue
            for k in range(5):
                a = k * 1.2566 + x
                cv2.circle(im, (int(x + 5.5 * math.cos(a)), int(y + 5.5 * math.sin(a))), 4, col, -1, cv2.LINE_AA)
            cv2.circle(im, (int(x), int(y)), 3, c255("#f3bd55"), -1, cv2.LINE_AA)
    r = im.astype(F) / 255
    r = peinture(r, 124, 3.2, .010, True, True, .010)
    sauve("herbe_dessus.png", r, tx=True, ty=True)


# ------------------------------------------------------------------ 13. toits au premier-moyen plan
def tuiles(T, pts, graine, pal, u=1., taille=(20, 17), clair="#fff0d4"):
    """pan de toit en tuiles canal vues de face"""
    p = np.asarray(pts, float)
    x0, y0 = p.min(0)
    x1, y1 = p.max(0)
    S = T.S
    for dec in (T._offs(x0, x1)):
        z = T.zone(x0 + dec, y0, x1 - x0, y1 - y0)
        hh, ww = T.a[z].shape
        if hh < 2 or ww < 2:
            continue
        yy, xx = np.mgrid[0:hh, 0:ww].astype(F)
        yy, xx = yy / S, xx / S + (z[1].start / S - x0 - dec)
        rng = np.random.default_rng(graine)
        bw, bh = taille[0] * u, taille[1] * u
        k = np.floor(xx / bw).astype(int)
        fx = xx / bw - k
        yv = yy + np.sin(fx * math.pi) * bh * .35
        r = np.floor(yv / bh).astype(int)
        fy = yv / bh - r
        P = np.stack([c(h) for h in pal])
        ny, nx = r.max() + 1, int((x1 - x0) / bw) + 3
        col = P[rng.integers(0, len(P), (ny, nx))][r, k] + rng.normal(0, .018, (ny, nx)).astype(F)[r, k][..., None]
        rond = np.sin(fx * math.pi)
        col = col * (.86 + .15 * rond)[..., None] + (sstep(.45, .75, fx) * sstep(1, .8, fx) * .07)[..., None]
        col = col * (1 - .17 * sstep(.80, .97, fy) - .0)[..., None] + (sstep(.0, .12, fy) * sstep(.3, .16, fy) * .05)[..., None]
        col = mix(col, np.broadcast_to(c(clair), col.shape), (.22 * sstep((y1 - y0), 0, yy))[..., None])
        M = np.zeros((hh, ww), np.uint8)
        q = np.round(((p + [dec, 0]) * S - [z[1].start, z[0].start]) * 16).astype(np.int32)
        cv2.fillPoly(M, [q], 255, cv2.LINE_AA, 4)
        Mf = (M.astype(F) / 255)[..., None]
        T.im[z] = (T.im[z] * (1 - Mf) + np.clip(col, 0, 1) * 255 * Mf).astype(np.uint8)
        T.a[z] = np.maximum(T.a[z], M)


TUILES = [["#d98a68", "#e29a74", "#cf7f63", "#e5a681"], ["#c97a68", "#d48a74", "#bd7062", "#d99a80"], ["#7f9abf", "#8ba6c8", "#7490b8", "#98b0cd"], ["#d9a377", "#e3b286", "#cf966e", "#e9be95"]]


def toits():
    W, H = 3840, 800
    rng = np.random.default_rng(130)
    T = Toile(W, H, 2, "#c9a797", tx=True)
    murs = ["#f4e3cb", "#f1d6bd", "#e9d9d8", "#f6e8d3", "#e8cfc0"]
    tex = briques_tex(480, 240, 24, 12, 131, BRIQUE, "#ecd3bb", 2, .8, 1.7)

    def chem(x, y, h, w=50, brique=True):
        if brique:
            for k in T._offs(x, x + w):
                T.texture(x + k, y, w, h, tex)
        else:
            T.poly(R4(x, y, w, h), "#f0dfcb")
        T.ombre(R4(x, y, w * .34, h), op=.40)
        T.poly(R4(x - 6, y - 6, w + 12, 12), CREME)
        T.poly(R4(x - 6, y - 6, w + 12, 4), CREME_L)
        T.poly(R4(x - 6, y + 5, w + 12, 2), "#b39cab")
        for q in (.14, .56):
            T.poly(R4(x + w * q, y - 30, 14, 25), "#d99474")
            T.poly(R4(x + w * q, y - 30, 5, 25), "#b27470")
            T.poly(R4(x + w * q - 2, y - 33, 18, 5), "#edb596")

    def fen(x, y, w, h, g, volet=None):
        if volet:
            for vx in (x - w * .52, x + w + w * .04):
                T.poly(R4(vx, y - 2, w * .48, h + 4), volet)
                T.poly(R4(vx, y - 2, 3, h + 4), mix(c(volet), c("#4b4c86"), .35))
                for q in range(int(h // 9)):
                    T.poly(R4(vx + 5, y + 5 + q * 9, w * .48 - 10, 2.4), mix(c(volet), c("#4b4c86"), .22))
        for k in T._offs(x - 20, x + w + 20):
            if x + k - 16 >= 0 and x + k + w + 16 <= W:
                fenetre(T, x + k, y, w, h, g, enc=not volet, cols=1, rangs=2, u=.95)

    def maison(x, w, faitage, egout, coul, mur, g, chemi=True):
        """long pan face à nous : toit de faitage à égout puis mur jusqu'en bas"""
        T.ombre([(x - 46, egout + 30), (x, egout - 6), (x, H), (x - 46, H)], op=.36, fl=5)
        if chemi:
            for q in rng.choice([.16, .34, .62, .8], 2, replace=False):
                chem(x + w * q, faitage - rng.uniform(46, 76), 130, 50, rng.random() < .6)
        T.poly(R4(x, egout - 4, w, H - egout + 4), mur)
        T.ombre(R4(x + w * .72, egout, w * .28, H - egout), "#ffe2b0", .22, 14, mode="lumiere")
        ret = min(46, w * .09)
        P = [(x - 16, egout), (x + ret - 16, faitage), (x + w - ret + 16, faitage), (x + w + 16, egout)]
        (tuiles if coul != 2 else lambda T_, p, g_, pal: tuiles(T_, p, g_, pal, 1., (24, 13)))(T, P, g, TUILES[coul])
        # faîtage
        T.poly(R4(x + ret - 20, faitage - 7, w - 2 * ret + 40, 12), mix(c(TUILES[coul][1]), c("#fff0d4"), .35))
        T.poly(R4(x + ret - 20, faitage + 3, w - 2 * ret + 40, 3), mix(c(TUILES[coul][0]), c("#5b4c86"), .35))
        # lumière à droite, ombre à gauche
        T.ombre([P[0], P[1], (P[1][0] + w * .34, faitage), (P[0][0] + w * .22, egout)], op=.16, fl=26)
        T.ombre([(P[3][0] - w * .3, egout), (P[2][0] - w * .3, faitage), P[2], P[3]], "#ffd9a0", .16, 26, mode="lumiere")
        # gouttière
        T.ombre(R4(x - 10, egout + 10, w + 20, 20), op=.46, fl=5)
        T.poly(R4(x - 18, egout - 3, w + 36, 13), "#c5cedb")
        T.poly(R4(x - 18, egout - 3, w + 36, 5), "#f3f3ee")
        T.poly(R4(x - 18, egout + 8, w + 36, 3), "#8f93b4")
        T.poly(R4(x + 12, egout + 8, 10, H - egout), "#c9cbd8")
        T.poly(R4(x + 12, egout + 8, 3, H - egout), "#9aa0bd")
        # fenêtres de toit
        n = int(w // 230)
        for i in range(n):
            fx = x + w * (i + .5) / n + rng.uniform(-30, 30)
            fy = faitage + (egout - faitage) * .42
            fh = min(66, (egout - faitage) * .42)
            T.ombre(R4(fx - 34, fy + 6, 60, fh + 6), op=.4, fl=4)
            T.poly(R4(fx - 27, fy - 5, 54, fh + 10), "#d9e2ea")
            T.poly(R4(fx - 27, fy - 5, 5, fh + 10), "#9aa6c4")
            for k in T._offs(fx - 30, fx + 30):
                z = T.zone(fx + k - 21, fy, 42, fh)
                if T.a[z].size:
                    T.im[z] = reflet(T.a[z].shape[0], T.a[z].shape[1], g + 40 + i)
        # fenêtres du mur
        if H - egout > 90:
            pas = 128
            vol = [None, "#7fb0b4", "#8fb58a", "#6f9cc4"][rng.integers(4)]
            m = int((w - 50) // pas)
            for i in range(m):
                fen(x + (w - m * pas) / 2 + i * pas + 36, egout + 46, 56, min(116, H - egout - 30) if H - egout < 190 else 116, g + i, vol)

    # rangée du fond, plus haute, plus voilée
    x = -40
    k = 0
    L0 = [420, 360, 500, 330, 440, 380, 470, 400, 540]
    tot = sum(L0)
    L0 = [l * W / tot for l in L0]
    for w in L0:
        f = rng.uniform(150, 260)
        e = f + rng.uniform(110, 150)
        maison(x, w - 14, f, e, [0, 2, 1, 3, 0, 2, 3, 1, 2][k], murs[k % 5], 1300 + 31 * k)
        x += w
        k += 1
    # voile atmosphérique sur le fond
    a = (T.a > 0).astype(F)
    im = T.im.astype(F) / 255
    T.im[:] = ((mix(im, np.broadcast_to(c("#d3dcec"), im.shape), .26)) * 255).astype(np.uint8)
    # terrasse avec linge, citerne, plantes
    def terrasse(x, w, y):
        T.ombre([(x - 40, y + 30), (x, y), (x, H), (x - 40, H)], op=.36, fl=5)
        T.poly(R4(x, y, w, H - y), "#f5e5cd")
        T.ombre(R4(x + w * .7, y, w * .3, H - y), "#ffe2b0", .22, 14, mode="lumiere")
        T.poly(R4(x - 10, y - 12, w + 20, 18), CREME)
        T.poly(R4(x - 10, y - 12, w + 20, 6), CREME_L)
        T.ombre(R4(x, y + 7, w, 12), op=.4, fl=3)
        for q in range(int(w // 18)):
            T.poly(R4(x + 6 + q * 18, y - 74, 4, 62), "#6f93b5")
            T.poly(R4(x + 8 + q * 18, y - 74, 2, 62), "#bcd8e4")
        T.poly(R4(x - 4, y - 80, w + 8, 8), "#8db1cc")
        T.poly(R4(x - 4, y - 80, w + 8, 3), "#e3f0f1")
        for i in range(int((w - 40) // 150)):
            fen(x + 62 + i * 150, y + 50, 66, 120, 1500 + i + int(x), ["#6f9cc4", "#8fb58a"][i % 2])
    # premier rang
    k = 0
    X = [(0, 640, "m", 420, 600, 1), (640, 420, "t", 560, 0, 0), (1060, 760, "m", 380, 580, 0), (1820, 520, "m", 470, 630, 2),
         (2340, 440, "t", 530, 0, 0), (2780, 640, "m", 400, 590, 3), (3420, 420, "m", 480, 640, 1)]
    for x, w, t, f, e, cc in X:
        if t == "t":
            # citerne sur pieds + linge
            cx = x + w * .74
            for q in (-26, 22):
                T.poly(R4(cx + q, f - 130, 6, 122), "#8a8fae")
            T.poly(R4(cx - 40, f - 212, 80, 90), "#b9c6da")
            T.poly(R4(cx - 40, f - 212, 22, 90), "#8f9cc0")
            T.poly(R4(cx + 20, f - 212, 14, 90), "#eef3f2")
            for q in (190, 150):
                T.poly(R4(cx - 41, f - q, 82, 4), "#7f8db3")
            T.poly([(cx - 46, f - 210), (cx, f - 244), (cx + 46, f - 210)], "#d38b72")
            T.poly([(cx + 6, f - 210), (cx, f - 244), (cx + 46, f - 210)], "#efb492")
            T.poly(R4(x + 26, f - 168, 5, 160), "#8a8fae")
            T.poly(R4(x + w * .56, f - 168, 5, 160), "#8a8fae")
            T.ligne([(x + 28, f - 162), (x + w * .3, f - 150), (x + w * .56 + 2, f - 162)], "#f6efe4", 2)
            for q, col in enumerate(("#f7f0e4", "#7fb7d6", "#f2b9a2", "#f7f0e4", "#f3d48c")):
                lx = x + 44 + q * 36
                T.poly([(lx, f - 157), (lx + 28, f - 155), (lx + 31, f - 100), (lx + 16, f - 96), (lx + 3, f - 101)], col)
                T.poly([(lx, f - 157), (lx + 7, f - 157), (lx + 9, f - 100), (lx + 3, f - 101)], mix(c(col), c("#6a6aa8"), .3))
            terrasse(x + 6, w - 18, f)
        else:
            maison(x + 4, w - 16, f, e, cc, murs[(k * 2) % 5], 1700 + 37 * k)
        k += 1
    # antennes
    for x in (330, 1290, 2060, 3080, 3590):
        y = 300 + 60 * math.sin(x)
        T.ligne([(x, y), (x, y + 190)], "#7f86a8", 3.4, alpha=True) if False else None
    r, a = T.fin()
    r = saigne(r, a)
    r = mix(r, kuwahara(r, 1.8), .75)
    yy = np.arange(H, dtype=F)[:, None]
    v = bruit(H, W, 380, 240, 135, 3, .6) * .022
    r = r * (1 + v)[..., None]
    im = (np.clip(r, 0, 1) * 255).astype(np.uint8)
    al = (a * 255).astype(np.uint8)
    B = []
    for x, w, t, f, e, cc in X:                       # plantes sur les terrasses
        if t == "t":
            for q in range(6):
                B += couronne(rng, x + 30 + q * 24 + rng.uniform(-6, 6) + (0 if q < 4 else w - 190), f - 26, rng.uniform(20, 30), rng.uniform(16, 28), 7, .45, .05)
    feuillage(im, al, B, rng, VERT, 5, 1.2, modele=.85)
    r, a = im.astype(F) / 255, al.astype(F) / 255
    sauve("toits.png", r, a)


# ------------------------------------------------------------------ 14. cratère vu du dessus
def cratere():
    N = 1600
    m = N / 2
    rng = np.random.default_rng(140)
    yy, xx = np.mgrid[0:N, 0:N].astype(F)
    X, Y = xx - m, yy - m
    d = np.hypot(X, Y)
    an = np.arctan2(Y, X)
    # rayon irrégulier (périodique en angle)
    def per(k0, amp, g):
        q = np.random.default_rng(g)
        return sum(amp / (1 + .35 * k) * math.sqrt(1) * np.sin(an * (k0 + k) + q.uniform(0, 6.3)) * q.uniform(.4, 1) for k in range(7))
    n1 = bruit(N, N, 60, None, 141, 3, .6, False)
    dd = d + n1 * 9 + per(3, 20, 5)
    R = 430
    prof = np.clip(1 - dd / R, 0, 1)
    # couleurs : terre et gravats, sombre au centre
    v = .20 + .62 * np.maximum(dd / R, 0) ** 1.1 + n1 * .045
    # lumière : paroi gauche-basse éclairée (soleil à droite-haut), paroi droite-haute à l'ombre
    l = -(X * LUM[0] + Y * LUM[1]) / np.maximum(d, 1)
    v = v + l * .17 * sstep(0, .45, dd / R) * sstep(1.05, .75, dd / R)
    v = .5 * v + .5 * paliers(np.clip(v, 0, 1), 6, .3)
    col = rampe(np.clip(v, 0, 1), [(0, "#4a3b52"), (.25, "#6d5562"), (.45, "#94746f"), (.65, "#bf9a83"), (.85, "#dfc0a0"), (1, "#f0d9b8")])
    st = np.sin(an * 46 + per(2, 2.2, 9) + n1 * .8) * .5 + np.sin(an * 27 + n1) * .5
    col = col * (1 + .07 * st * sstep(.12, .5, dd / R))[..., None]
    a = sstep(R + 10, R - 6, dd)
    im = (np.clip(col, 0, 1) * 255).astype(np.uint8)
    al = (a * 255).astype(np.uint8)
    # auréole poussiéreuse
    hal = np.clip(sstep(690, 400, dd + n1 * 26) * .62, 0, 1)
    # fissures rayonnantes
    T = Toile(N, N, 2, "#7b626c", tx=False)
    for k in range(30):
        a0 = k * 2 * math.pi / 30 + rng.normal(0, .07)
        L = rng.uniform(150, 340)
        r0 = R - 40
        P = []
        a_ = a0
        n = 9
        for i in range(n + 1):
            r_ = r0 + (L + 40) * i / n
            a_ += rng.normal(0, .035)
            P.append((m + r_ * math.cos(a_), m + r_ * math.sin(a_)))
        P = np.array(P)
        ep = rng.uniform(7, 17)
        for i in range(n):
            t0, t1 = 1 - i / n, 1 - (i + 1) / n
            u = P[i + 1] - P[i]
            nn = np.array([-u[1], u[0]]) / max(1e-3, np.hypot(*u))
            T.poly([P[i] + nn * ep * t0 / 2, P[i + 1] + nn * ep * t1 / 2, P[i + 1] - nn * ep * t1 / 2, P[i] - nn * ep * t0 / 2], "#6a5361")
            if i in (3, 5) and rng.random() < .7:
                s_ = rng.choice([-1, 1])
                a2 = math.atan2(u[1], u[0]) + s_ * rng.uniform(.5, 1)
                q = P[i + 1]
                e2 = q + np.array([math.cos(a2), math.sin(a2)]) * rng.uniform(40, 100)
                T.poly([q + nn * ep * t1 * .3, e2, q - nn * ep * t1 * .3], "#6a5361")
    rf, af = T.fin()
    # bord clair des fissures (côté bas-gauche éclairé)
    cl = np.clip(np.roll(af, (3, -3), (0, 1)) - af, 0, 1) * .8
    base_a = np.clip(hal, 0, 1)
    rgb = np.empty((N, N, 3), F)
    rgb[:] = c("#e2c9ae")
    rgb = rgb + (n1 * .02)[..., None]
    rgb, A = pose_alpha(rgb, base_a, np.broadcast_to(c("#fff2dc"), rgb.shape), cl)
    rgb, A = pose_alpha(rgb, A, rf, af * .92)
    rgb, A = pose_alpha(rgb, A, im.astype(F) / 255, a)
    # éclats de dalles soulevés
    T = Toile(N, N, 2, "#d9c0ac", tx=False)
    O = np.zeros((N, N), F)

    def eclat(x, y, r_, ang, h):
        k = rng.integers(4, 7)
        aa = np.sort(rng.uniform(0, 2 * math.pi, k))
        aa = np.linspace(0, 2 * math.pi, k, endpoint=False) + rng.normal(0, .22, k)
        rr = r_ * rng.uniform(.75, 1.2, k)
        P = np.stack([rr * np.cos(aa) * 1.0, rr * np.sin(aa) * .72], 1)
        ca, sa = math.cos(ang), math.sin(ang)
        P = P @ np.array([[ca, sa], [-sa, ca]]) + [x, y]
        som = np.round((P + [-h * 1.3, h * 1.2]) * 16).astype(np.int32)
        M = np.zeros((N, N), np.uint8)
        cv2.fillPoly(M, [som], 255, cv2.LINE_AA, 4)
        np.maximum(O, M.astype(F) / 255, out=O)
        T.poly(P + [-h * .45, h * .55], "#9a7f86")
        T.poly(P + [-h * .22, h * .28], "#b59a95")
        base = c(["#efdcc4", "#ead5bd", "#f3e3cc", "#e8d1bd"][rng.integers(4)])
        T.poly(P, base)
        # arête éclairée en haut à droite
        for i in range(k):
            p, q = P[i], P[(i + 1) % k]
            n_ = np.array([q[1] - p[1], p[0] - q[0]])
            n_ = n_ / max(1e-3, np.hypot(*n_))
            if n_ @ (P.mean(0) - p) > 0:
                n_ = -n_
            li = n_[0] * .7 - n_[1] * .7
            T.ligne([p, q], mix(base, c("#fffaf0") if li > 0 else c("#a98f9b"), abs(li) * .85), 3.2)
        if rng.random() < .6:
            T.ligne([P[0] * .8 + P.mean(0) * .2, P.mean(0), P[k // 2] * .7 + P.mean(0) * .3], "#b89ea2", 1.8)
    L = []
    for k in range(34):
        a0 = k * 2 * math.pi / 34 + rng.normal(0, .06)
        r_ = R + rng.uniform(-34, 26) - 20
        L.append((m + r_ * math.cos(a0), m + r_ * math.sin(a0), rng.uniform(34, 74), a0 + math.pi / 2 + rng.normal(0, .3), rng.uniform(12, 24)))
    for k in range(40):
        a0, r_ = rng.uniform(0, 6.3), rng.uniform(R + 30, 720)
        L.append((m + r_ * math.cos(a0), m + r_ * math.sin(a0), rng.uniform(7, 24) * (1.3 - (r_ - R) / 420), rng.uniform(0, 6), rng.uniform(5, 10)))
    for k in range(26):
        a0, r_ = rng.uniform(0, 6.3), R * math.sqrt(rng.uniform(.02, .7))
        L.append((m + r_ * math.cos(a0), m + r_ * math.sin(a0), rng.uniform(9, 26), rng.uniform(0, 6), rng.uniform(5, 10)))
    for e in sorted(L, key=lambda e: e[1]):
        eclat(*e)
    re, ae = T.fin()
    O = flou(O, 5, tx=False) * .55
    rgb, A = pose_alpha(rgb, A, np.broadcast_to(c("#5a4662"), rgb.shape), O)
    # les éclats du fond du trou sont plus sombres
    re = re * (1 - .42 * sstep(R, R * .15, d))[..., None]
    rgb, A = pose_alpha(rgb, A, re, ae)
    rgb = saigne(rgb, A, False)
    rgb = mix(rgb, kuwahara(rgb, 3, tx=False), .8)
    rgb = rgb * (1 + bruit(N, N, 180, None, 148, 3, .6, False) * .02)[..., None]
    A = A * sstep(798, 740, d)
    sauve("cratere.png", rgb, flou(A, .7, tx=False), tx=False)


# ------------------------------------------------------------------ 15. accessoires
def banc():
    W, H = 760, 380
    T = Toile(W, H, 2, "#b08a72", tx=False)
    bois, bc, bo = "#d39a6c", "#f3c995", "#96665c"
    fer, fc, fo_ = "#54788e", "#a8cfd4", "#3d587a"
    y0 = H - 14
    # pieds arrière
    for x in (128, 620):
        T.ligne([(x + 14, 60), (x + 2, 200), (x - 8, y0 - 8)], "#486680", 13)
    # dossier
    for k in range(4):
        y = 46 + k * 38
        T.poly([(40, y + 2), (W - 40, y - 4), (W - 38, y + 24), (38, y + 30)], bo)
        T.poly([(40, y), (W - 40, y - 6), (W - 38, y + 19), (38, y + 25)], bois)
        T.poly([(40, y), (W - 40, y - 6), (W - 40, y + 1), (40, y + 7)], bc)
        for x, l in ((90, 210), (380, 150), (520, 120)):
            T.ligne([(x, y + 15 + k % 2 * 3), (x + l, y + 12 + k % 2 * 3)], "#c08860", 1.6)
    # assise
    T.ombre(R4(40, 232, W - 80, 30), op=.4, fl=8)
    for k in range(3):
        y = 206 + k * 19
        dx = k * 7
        T.poly([(34 - dx, y), (W - 34 + dx, y - 3), (W - 32 + dx, y + 17), (32 - dx, y + 19)], bo)
        T.poly([(34 - dx, y - 2), (W - 34 + dx, y - 5), (W - 33 + dx, y + 11), (33 - dx, y + 14)], bois if k < 2 else "#dba577")
        T.poly([(34 - dx, y - 2), (W - 34 + dx, y - 5), (W - 34 + dx, y), (34 - dx, y + 4)], bc)
    # piètements en fonte (courbes lisses)
    def lisse(P):
        P = np.array(P, float)
        t = np.linspace(0, len(P) - 1, 60)
        q = np.stack([np.interp(t, np.arange(len(P)), P[:, i]) for i in (0, 1)], 1)
        k = np.ones(13) / 13
        e = np.vstack([q[:1]] * 6 + [q] + [q[-1:]] * 6)
        q = np.stack([np.convolve(e[:, i], k, "valid") for i in (0, 1)], 1)
        q[0], q[-1] = P[0], P[-1]
        return q
    for x in (112, 604):
        C = lisse([(x + 34, 40), (x + 26, 150), (x + 20, 210), (x + 24, 262), (x + 8, 300), (x + 4, y0)])
        T.ligne(C, fo_, 20)
        T.ligne(C + [1.5, -1], fer, 15)
        T.ligne([(p + 4, q) for p, q in C], fc, 4)
        C = lisse([(x + 24, 262), (x - 26, 268), (x - 40, 300), (x - 50, y0)])
        T.ligne(C, fo_, 20)
        T.ligne(C + [1.5, -1], fer, 15)
        T.ligne([(p + 3, q - 3) for p, q in C], fc, 3.6)
        A = lisse([(x + 26, 146), (x - 10, 134), (x - 52, 138), (x - 62, 170), (x - 44, 186), (x - 30, 172)])
        T.ligne(A, fo_, 19)
        T.ligne(A + [1, -1], fer, 14)
        T.ligne([(p, q - 4) for p, q in A[:34]], fc, 4)
        T.ligne([(x - 42, 178), (x - 34, 262)], fer, 10)
        T.poly(R4(x - 64, y0 - 5, 30, 12), fer)
        T.poly(R4(x - 10, y0 - 5, 30, 12), fer)
    _fin_acc(T, "banc.png", 150)


def _fin_acc(T, nom, g, r=1.8):
    W, H = T.W, T.H
    q, a = T.fin()
    q = saigne(q, a, False)
    q = mix(q, kuwahara(q, r, tx=False), .75)
    yy, xx = np.mgrid[0:H, 0:W].astype(F)
    q = q * (1 + bruit(H, W, 160, None, g, 3, .6, False) * .025 + (xx / W - .5) * .06 + (.5 - yy / H) * .10)[..., None]
    sauve(nom, q, a, tx=False)


def lampadaire():
    W, H = 420, 1420
    T = Toile(W, H, 2, "#5f8296", tx=False)
    m = W / 2
    f, fo, fc = "#5a7f95", "#3f5c7c", "#b9dbdc"

    def fut(y0, y1, l0, l1):
        T.poly([(m - l0, y0), (m + l0, y0), (m + l1, y1), (m - l1, y1)], f)
        T.poly([(m - l0, y0), (m - l0 * .35, y0), (m - l1 * .35, y1), (m - l1, y1)], fo)
        T.poly([(m + l0 * .35, y0), (m + l0 * .75, y0), (m + l1 * .75, y1), (m + l1 * .35, y1)], fc)

    def bague(y, l, h):
        T.poly(R4(m - l, y, 2 * l, h), f)
        T.poly(R4(m - l, y, l * .6, h), fo)
        T.poly(R4(m + l * .3, y, l * .45, h), fc)
        T.poly(R4(m - l, y + h - 3, 2 * l, 3), fo)
    fut(400, 1180, 10, 15)
    fut(1180, 1360, 24, 34)
    for y, l, h in ((1360, 52, 24), (1384, 66, 30), (1172, 30, 16), (1010, 21, 14), (700, 19, 12), (398, 24, 16)):
        bague(y, l, h)
    for k in range(5):
        T.poly([(m - 20 + k * 9, 1200), (m - 17 + k * 9, 1200), (m - 22 + k * 12, 1345), (m - 26 + k * 12, 1345)], fo)
    # crosses
    for s_ in (-1, 1):
        C = [(m + s_ * 6, 470), (m + s_ * 60, 452), (m + s_ * 108, 412), (m + s_ * 120, 372)]
        t = np.linspace(0, 1, 30)
        B = [((1 - u) ** 3 * C[0][0] + 3 * u * (1 - u) ** 2 * C[1][0] + 3 * u * u * (1 - u) * C[2][0] + u ** 3 * C[3][0],
              (1 - u) ** 3 * C[0][1] + 3 * u * (1 - u) ** 2 * C[1][1] + 3 * u * u * (1 - u) * C[2][1] + u ** 3 * C[3][1]) for u in t]
        T.ligne(B, fo if s_ < 0 else f, 9)
        T.ligne([(x + 1, y - 2.5) for x, y in B], fc, 3)
        V = [(m + s_ * (34 + 16 * math.cos(a) * (1 - a / 16)), 494 + 16 * math.sin(a) * (1 - a / 16)) for a in np.linspace(-1.5, 7, 40)]
        T.ligne(V, f, 5)
        lanterne(T, m + s_ * 120, 372, .78, f, fo, fc)
    lanterne(T, m, 398, 1.25, f, fo, fc)
    _fin_acc(T, "lampadaire.png", 152)


def lanterne(T, x, y, u, f, fo, fc):
    """lanterne : y = dessous"""
    h, l = 150 * u, 52 * u
    T.poly([(x - l * .55, y - 10 * u), (x + l * .55, y - 10 * u), (x + l * .3, y + 2), (x - l * .3, y + 2)], f)
    T.poly([(x - l * .62, y - 12 * u), (x - l, y - h), (x + l, y - h), (x + l * .62, y - 12 * u)], "#ffeec2")
    T.poly([(x - l * .62, y - 12 * u), (x - l, y - h), (x - l * .30, y - h), (x - l * .18, y - 12 * u)], "#e6cfc4")
    T.poly([(x + l * .22, y - 12 * u), (x + l * .36, y - h), (x + l * .8, y - h), (x + l * .5, y - 12 * u)], "#fffdf0")
    T.ell(x, y - h * .5, l * .26, h * .20, "#fff9dc")
    for a, b in ((-.62, -1), (-.18, -.30), (.20, .34), (.62, 1)):
        T.ligne([(x + l * a, y - 12 * u), (x + l * b, y - h)], fo if a < 0 else f, 5 * u)
    T.poly(R4(x - l * .70, y - 16 * u, l * 1.4, 8 * u), f)
    T.poly(R4(x - l * 1.12, y - h - 8 * u, l * 2.24, 11 * u), f)
    T.poly(R4(x - l * 1.12, y - h - 8 * u, l * 2.24, 4 * u), fc)
    T.poly([(x - l * 1.05, y - h - 8 * u), (x - l * .45, y - h - 44 * u), (x + l * .45, y - h - 44 * u), (x + l * 1.05, y - h - 8 * u)], fo)
    T.poly([(x, y - h - 8 * u), (x + l * .05, y - h - 44 * u), (x + l * .45, y - h - 44 * u), (x + l * 1.05, y - h - 8 * u)], f)
    T.poly([(x + l * .5, y - h - 10 * u), (x + l * .24, y - h - 42 * u), (x + l * .40, y - h - 42 * u), (x + l * .82, y - h - 10 * u)], fc)
    T.poly(R4(x - l * .3, y - h - 56 * u, l * .6, 13 * u), f)
    T.ell(x, y - h - 64 * u, 9 * u, 11 * u, "#e9bf6c")
    T.ell(x + 2.4 * u, y - h - 67 * u, 4 * u, 5 * u, "#fff0c0")


def feuille(im, al, x, y, L, l, a, col, clair, sombre):
    """grande feuille pointue avec nervure (premier plan)"""
    t = np.linspace(0, 1, 16)
    e = l * np.sin(t ** .75 * math.pi) * (1 - .15 * t)
    ca, sa = math.cos(a), math.sin(a)
    co = .18 * L * np.sin(t * 2.2)
    f = lambda u, v: np.stack([x + u * ca - v * sa, y + u * sa + v * ca], -1)
    h, b, m = f(t * L, co - e / 2), f(t * L, co + e / 2), f(t * L, co)
    cote = (h if h[8, 1] < b[8, 1] else b), (b if h[8, 1] < b[8, 1] else h)
    q = lambda p: [np.round(p * 16).astype(np.int32)]
    cv2.fillPoly(im, q(np.vstack([h, b[::-1]])), sombre, cv2.LINE_AA, 4)
    cv2.fillPoly(im, q(np.vstack([cote[0], m[::-1]])), col, cv2.LINE_AA, 4)
    cv2.fillPoly(im, q(np.vstack([m + (cote[0] - m) * .9, (m + (cote[0] - m) * .45)[::-1]])), clair, cv2.LINE_AA, 4)
    cv2.polylines(im, q(m), False, clair, max(2, int(l * .05)), cv2.LINE_AA, 4)
    cv2.fillPoly(al, q(np.vstack([h, b[::-1]])), 255, cv2.LINE_AA, 4)


def buissons_flous():
    W, H = 1400, 900
    for nom, g, fl in (("buisson_flou1.png", 160, 15), ("buisson_flou2.png", 170, 17), ("feuilles_flou.png", 180, 15)):
        rng = np.random.default_rng(g)
        im = np.empty((H, W, 3), np.uint8)
        im[:] = c255("#3f7a48")
        al = np.zeros((H, W), np.uint8)
        P = [("#5f9c4a", "#a3c85e", "#33684a"), ("#4f8d47", "#8dba54", "#2d5f4a"), ("#7ab04d", "#c8dc76", "#437c49"), ("#437f49", "#74a74f", "#285647")]
        col = lambda: tuple(c255(h) for h in P[rng.integers(4)])
        marge = 60
        if nom == "buisson_flou1.png":          # masse ronde et feuillue
            B = []
            for x, y, rx, ry in ((700, 640, 420, 330), (380, 740, 270, 220), (1040, 730, 270, 230)):
                B += couronne(rng, x, y, rx, ry, 26, .30, -.05)
            B = [b for b in B if marge + b[2] < b[0] < W - marge - b[2]]
            feuillage(im, al, B, rng, VERT, 24, 1.3, tx=False, modele=.95, expo=.40)
            al[H - 60:][:, 160:-160] = 255
        elif nom == "buisson_flou2.png":        # touffe de longues feuilles
            for i in range(120):
                t = rng.uniform(-1, 1)
                x = W / 2 + t * 330
                a = -math.pi / 2 + t * .95 + rng.normal(0, .22)
                L = rng.uniform(380, 700) * (1 - .30 * abs(t))
                a = max(-math.pi * .93, min(-math.pi * .07, a))
                feuille(im, al, x, H + 20, L, rng.uniform(56, 96), a, *col())
        else:                                   # branche qui entre par le haut
            E = []
            for i in range(230):
                x = rng.uniform(70, W - 70)
                u = (x - W / 2) / (W / 2)
                fond_ = (90 + 330 * (.55 + .45 * math.sin(x / 150 + 1.2))) * (1 - abs(u) ** 2.4) - 40 * abs(u) ** 3
                y = fond_ * rng.uniform(0, 1) ** 1.1 - 60 - 110 * abs(u) ** 3
                E.append((y, x, fond_))
            for y, x, fond_ in sorted(E):
                L = rng.uniform(150, 260)
                a = math.pi / 2 + rng.normal(0, .55) + (x - W / 2) / W * -.5
                if x + math.cos(a) * L > W - 60 or x + math.cos(a) * L < 60:
                    a = math.pi / 2
                feuille(im, al, x, y, L, rng.uniform(60, 96), a, *col())
        r, a = im.astype(F) / 255, al.astype(F) / 255
        r = saigne(r, a, False)
        r, a = flou(r, fl, tx=False), flou(a, fl, tx=False)
        r = r * (1 + bruit(H, W, 300, None, g + 1, 2, .6, False) * .03)[..., None]
        # aucun bord coupé net sur les côtés
        yy, xx = np.mgrid[0:H, 0:W].astype(F)
        a = a * sstep(0, 50, xx) * sstep(W, W - 50, xx)
        a = a * (sstep(0, 50, yy) if nom != "feuilles_flou.png" else sstep(H, H - 50, yy))
        sauve(nom, r, a, tx=False)


# ------------------------------------------------------------------ 16. decors.json
def json_():
    infos = {
        "ciel.png": dict(tuile="X", alpha=False, horizon_y=1450, note="sous l'horizon : brume pêche unie, à couvrir par ville/arbres"),
        "ciel_haut.png": dict(tuile="X", alpha=False, horizon_y=1650, note="plein ciel ; mer de nuages à partir de y=1650"),
        "nuages_pres.png": dict(tuile="X", alpha=True, base_y=900),
        "ville.png": dict(tuile="X", alpha=True, base_y=520, clocher=[2730, 0]),
        "arbres.png": dict(tuile="X", alpha=True, base_y=560, dessous_houppiers_y=430),
        "cloture.png": dict(tuile="X", alpha=True, base_y=300, piliers_x=[480 * k for k in range(8)], haut_muret_y=210, haut_grille_y=76),
        "sol_course.png": dict(tuile="X", alpha=False, herbe_y=[0, 100], bordure_y=[100, 140], dalles_y=[140, 420], ligne_de_course_y=300),
        "ecole.png": dict(tuile=None, alpha=True, base_y=1500, horloge=dict(centre=[ECOLE_H["cx"], ECOLE_H["cy"]], rayon=ECOLE_H["r"], heure_peinte="5 h 10",
                          longueur_aiguilles=[round(ECOLE_H["r"] * .46), round(ECOLE_H["r"] * .68)]),
                          porte=dict(rect=[1592, 1182, 216, 268], seuil_y=1500), corniche_centrale_y=432, corniche_ailes_y=556, faitage_ailes_y=398,
                          fronton_sommet=[1700, 6], drapeaux=[[1300, 118], [2100, 118]], corps_central_x=[1210, 2190], enseigne=[1700, 1090]),
        "ecole_sans_aiguilles.png": dict(tuile=None, alpha=True, base_y=1500, note="identique à ecole.png, horloge sans aiguilles (pour les animer)"),
        "mur.png": dict(tuile="XY", alpha=False, travee=1024, etage=1024, fenetres=[[x + 312, y + 236, 400, 640] for y in (0, 1024) for x in (0, 1024)],
                        appuis_y=[876, 1900], bandeaux_y=[[0, 84], [1024, 1108]], chaines_x=[[-60, 60], [964, 1084]]),
        "horloge.png": dict(tuile=None, alpha=True, centre=[700, 700], rayon=690, rayon_cadran=524, rayon_chiffres=383),
        "aiguille_h.png": dict(tuile=None, alpha=True, pivot=[90, 360], longueur=330, note="pointe vers le haut ; à l'échelle de horloge.png"),
        "aiguille_m.png": dict(tuile=None, alpha=True, pivot=[80, 520], longueur=480, note="pointe vers le haut ; à l'échelle de horloge.png"),
        "sol_dessus.png": dict(tuile="XY", alpha=False, dalle_moyenne_px=290),
        "herbe_dessus.png": dict(tuile="XY", alpha=False),
        "toits.png": dict(tuile="X", alpha=True, base_y=800, faitages_devant=[[0, 640, 420], [1060, 1820, 380], [1820, 2340, 470], [2780, 3420, 400], [3420, 3840, 480]],
                          terrasses=[[646, 1048, 560], [2346, 2768, 530]], note="faitages/terrasses = [x0, x1, y] où un perso peut courir"),
        "cratere.png": dict(tuile=None, alpha=True, centre=[800, 800], rayon_trou=430, rayon_fissures=750),
        "banc.png": dict(tuile=None, alpha=True, base_y=374, assise_y=206),
        "lampadaire.png": dict(tuile=None, alpha=True, base_y=1414, axe_x=210, lanternes=[[90, 313], [210, 304], [330, 313]]),
        "buisson_flou1.png": dict(tuile=None, alpha=True, base_y=900, note="premier plan flou, posé en bas"),
        "buisson_flou2.png": dict(tuile=None, alpha=True, base_y=900, note="premier plan flou, posé en bas"),
        "feuilles_flou.png": dict(tuile=None, alpha=True, base_y=0, note="premier plan flou, accroché en haut"),
    }
    out = {}
    for n, d in infos.items():
        f = SORTIE / n
        if f.exists():
            h, w = cv2.imread(str(f), -1).shape[:2]
            out[n] = dict(taille=[w, h], **d)
    doc = dict(lumiere="soleil en haut à droite, ombres lavande vers la gauche", couleurs="RVB 8 bits, alpha non prémultiplié (couleur étendue sous le transparent)",
               outil="tools/peint_decors3.py", plaques=out)
    (SORTIE / "decors.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    print("decors.json", len(out), "plaques")


# ------------------------------------------------------------------ programme
PLAQUES = {}


def _enregistre():
    for n, f in list(globals().items()):
        if callable(f) and n in ORDRE:
            PLAQUES[n] = f


ORDRE = ["ciel", "ciel_haut", "nuages_pres", "ville", "arbres", "cloture", "sol_course", "ecole", "ecole_sans_aiguilles", "mur", "horloge",
         "sol_dessus", "herbe_dessus", "toits", "cratere", "banc", "lampadaire", "buissons_flous", "json_"]

if __name__ == "__main__":
    _enregistre()
    quoi = sys.argv[1:] or ["tout"]
    if quoi == ["tout"]:
        quoi = [n for n in ORDRE if n in PLAQUES]
    for n in quoi:
        t0 = time.time()
        PLAQUES[n]()
        print("  %s : %.1f s" % (n, time.time() - t0), flush=True)
