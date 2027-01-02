"""Boîte à outils des dessins : nettoyage, détourage, tracé vectoriel, export.

Toutes les coordonnées des fiches persos sont en pixels de l'image d'origine (sources/<clé>.png) ;
la toile est agrandie d'un facteur K au moment du nettoyage.
"""
import json, os
import cv2, numpy as np, skia

ICI = os.path.dirname(os.path.abspath(__file__))


def lire(cle):
    return cv2.cvtColor(cv2.imread(f'{ICI}/sources/{cle}.png'), cv2.COLOR_BGR2RGB)


def nettoie(im, k, h=5, net=1.2):
    """Enlève le bruit de compression et agrandit k fois en gardant le trait net."""
    d = cv2.fastNlMeansDenoisingColored(im, None, h, h, 5, 15) if h else im
    g = max(2 * k, 2)
    u = cv2.resize(d, None, fx=g, fy=g, interpolation=cv2.INTER_LANCZOS4)
    u = cv2.bilateralFilter(u, 9, 40, 7)
    b = cv2.GaussianBlur(u, (0, 0), 3.0)
    s = np.clip(u.astype(np.float32) * (1 + net) - b.astype(np.float32) * net, 0, 255).astype(np.uint8)
    s = cv2.medianBlur(s, 7)
    return cv2.resize(s, (round(im.shape[1] * k), round(im.shape[0] * k)), interpolation=cv2.INTER_AREA)


def detoure_blanc(im, k, trous=(), seuil=232, bouche=(), garde_bord=True):
    """Fond blanc -> transparent, en partant des bords de l'image et des graines `trous` (px d'origine).
    `bouche` : segments (x0,y0,x1,y1) qui ferment un contour ouvert avant le remplissage."""
    h, w = im.shape[:2]
    clair = (im.min(2) >= seuil).astype(np.uint8)
    for x0, y0, x1, y1 in bouche:
        cv2.line(clair, (round(x0 * k), round(y0 * k)), (round(x1 * k), round(y1 * k)), 0, 2)
    m = np.zeros((h + 2, w + 2), np.uint8)
    g = [(round(x * k), round(y * k)) for x, y in trous]
    if garde_bord:
        g += [(x, y) for x in range(0, w, 7) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 7) for x in (0, w - 1)]
    fond = np.zeros((h, w), np.uint8)
    for x, y in g:
        if clair[y, x] and not fond[y, x]:
            t = clair.copy(); m[:] = 0
            cv2.floodFill(t, m, (x, y), 2, flags=4)
            fond |= (t == 2).astype(np.uint8)
    # bord lissé : le trait est noir, le fond blanc -> la transparence se lit dans la clarté
    pres = cv2.dilate(fond, np.ones((3, 3), np.uint8), iterations=2) > 0
    clarte = im.astype(np.float32).min(2) / 255
    a = np.where(fond > 0, 0.0, 1.0).astype(np.float32)
    bord = pres & (fond == 0)
    a[bord] = np.clip((1 - clarte[bord]) * 1.15, 0, 1)
    rgb = im.astype(np.float32)
    b = bord & (a > 0.02)
    rgb[b] = np.clip((rgb[b] - 255 * (1 - a[b][:, None])) / a[b][:, None], 0, 255)
    rgb[a <= 0.02] = 0
    return np.dstack([rgb, a * 255]).astype(np.uint8)


def recadre(im, marge=6):
    ys, xs = np.nonzero(im[..., 3] > 8)
    y0, y1, x0, x1 = max(ys.min() - marge, 0), ys.max() + 1 + marge, max(xs.min() - marge, 0), xs.max() + 1 + marge
    return x0, y0, min(x1, im.shape[1]), min(y1, im.shape[0])


# --------------------------------------------------------------------------- tracé vectoriel
def coul(c, a=255):
    if isinstance(c, str):
        c = c.lstrip('#'); c = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(a))


def courbe(pts, ferme=True, tension=0.5):
    """Courbe lisse passant par tous les points (Catmull-Rom). Un point (x, y, 1) est un angle vif."""
    P = [(p[0], p[1]) for p in pts]; vif = [len(p) > 2 and bool(p[2]) for p in pts]
    n = len(P); c = skia.Path(); c.moveTo(*P[0])
    def t(i):
        if vif[i % n]: return None
        if not ferme and i in (0, n - 1): return None
        a, b = P[(i - 1) % n], P[(i + 1) % n]
        return ((b[0] - a[0]) * tension / 3 * 1.0, (b[1] - a[1]) * tension / 3 * 1.0)
    for i in range(n if ferme else n - 1):
        p, q = P[i % n], P[(i + 1) % n]
        ta, tb = t(i % n), t((i + 1) % n)
        a = (p[0] + ta[0] * 1.0, p[1] + ta[1]) if ta else (p[0] + (q[0] - p[0]) / 3, p[1] + (q[1] - p[1]) / 3)
        b = (q[0] - tb[0], q[1] - tb[1]) if tb else (q[0] - (q[0] - p[0]) / 3, q[1] - (q[1] - p[1]) / 3)
        c.cubicTo(*a, *b, *q)
    if ferme: c.close()
    return c


class Toile:
    """Dessin anticrénelé par-dessus une image RGBA, en coordonnées d'origine."""
    def __init__(s, img, k):
        s.k = k; s.h, s.w = img.shape[:2]
        pm = img.astype(np.float32); pm[..., :3] *= pm[..., 3:] / 255
        s.buf = np.ascontiguousarray(np.round(pm).astype(np.uint8))
        s.surf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(s.w, s.h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), s.buf, s.w * 4)
        s.c = s.surf.getCanvas(); s.c.scale(k, k)

    def plein(s, chemin, c, a=255, flou=0):
        p = skia.Paint(AntiAlias=True, Color=coul(c, a))
        if flou: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, flou))
        s.c.drawPath(chemin, p)

    def trait(s, chemin, l, c='#0b0b10', a=255, bout=True):
        p = skia.Paint(AntiAlias=True, Color=coul(c, a), Style=skia.Paint.kStroke_Style, StrokeWidth=l,
                       StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap if bout else skia.Paint.kButt_Cap)
        s.c.drawPath(chemin, p)

    def fuseau(s, pts, l, c='#0b0b10', l0=0.15, l1=0.15):
        """Trait de pinceau : fin aux deux bouts, épais au milieu."""
        ch = courbe(pts, ferme=False); m = skia.PathMeasure(ch, False); L = m.getLength(); n = 40
        g, d = [], []
        for i in range(n + 1):
            p, t = m.getPosTan(L * i / n); u = i / n
            e = l / 2 * (min(1, l0 + (1 - l0) * min(1, u / .35)) * min(1, l1 + (1 - l1) * min(1, (1 - u) / .35)))
            g.append((p.x() - t.y() * e, p.y() + t.x() * e)); d.append((p.x() + t.y() * e, p.y() - t.x() * e))
        q = skia.Path(); q.moveTo(*g[0])
        for x in g[1:] + d[::-1]: q.lineTo(*x)
        q.close(); s.plein(q, c)

    def clip(s, chemin):
        s.c.save(); s.c.clipPath(chemin, skia.ClipOp.kIntersect, True)

    def fin(s): s.c.restore()

    def image(s):
        s.surf.flushAndSubmit() if hasattr(s.surf, 'flushAndSubmit') else None
        o = s.buf.astype(np.float32); a = o[..., 3:]; o[..., :3] = np.where(a > 0, o[..., :3] * 255 / np.maximum(a, 1), 0)
        return np.clip(np.round(o), 0, 255).astype(np.uint8)


def masque(chemin, forme, k, flou=0):
    t = np.zeros((*forme[:2], 4), np.uint8); T = Toile(t, k); T.plein(chemin, (255, 255, 255)); m = T.buf[..., 3].astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), flou * k) if flou else m


def efface(img, chemin, k, flou=0.6, rayon=5):
    """Efface un trait (la bouche d'origine) en prolongeant les couleurs autour."""
    m = masque(chemin, img.shape, k)
    dur = (m > 0.02).astype(np.uint8) * 255
    dur = cv2.dilate(dur, np.ones((3, 3), np.uint8))
    rgb = cv2.inpaint(img[..., :3], dur, rayon, cv2.INPAINT_TELEA)
    lisse = cv2.GaussianBlur(rgb, (0, 0), 2.2 * k)
    p = cv2.GaussianBlur((dur > 0).astype(np.float32), (0, 0), flou * k)[..., None]
    p = np.where(dur[..., None] > 0, 1, 0) * 1.0
    o = img.copy(); o[..., :3] = np.round(rgb * (1 - p) + lisse * p).astype(np.uint8) if False else np.where(dur[..., None] > 0, rgb, img[..., :3])
    return o


def deforme(img, k, champs):
    """Pousse doucement une zone : champs = [(cx, cy, rx, ry, dx, dy)], en px d'origine (effet pâte à modeler)."""
    h, w = img.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    DX = np.zeros((h, w), np.float32); DY = DX.copy()
    for cx, cy, rx, ry, dx, dy in champs:
        r = ((X / k - cx) / rx) ** 2 + ((Y / k - cy) / ry) ** 2
        f = np.where(r < 1, (1 - r) ** 2, 0).astype(np.float32); DX += f * dx * k; DY += f * dy * k
    pm = img.astype(np.float32); pm[..., :3] *= pm[..., 3:] / 255
    o = cv2.remap(pm, X - DX, Y - DY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = o[..., 3:]; o[..., :3] = np.where(a > 0.5, o[..., :3] * 255 / np.maximum(a, 0.5), 0)
    return np.clip(np.round(o), 0, 255).astype(np.uint8)


def sur_fond(img, c=(90, 120, 150)):
    a = img[..., 3:].astype(np.float32) / 255
    return np.round(img[..., :3] * a + np.array(c) * (1 - a)).astype(np.uint8)


def ecrit(p, rgb): cv2.imwrite(p, cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
