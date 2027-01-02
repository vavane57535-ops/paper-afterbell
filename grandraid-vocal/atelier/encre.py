"""Dessin au trait : formes pleines, ombres franches, liseré de lumière et encrage d'épaisseur variable.
Tout part d'une page blanche : des points posés à la main, aucune image chargée."""
import math, numpy as np, skia, cv2

def coul(c, a=255):
    if isinstance(c, str): c = c.lstrip('#'); c = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(a))

def trace(pts, ferme=True):
    """Courbe lisse passant par les points ; (x, y, 1) = angle vif ; (x, y, .5) = virage plus serré."""
    P = [(float(p[0]), float(p[1])) for p in pts]; v = [p[2] if len(p) > 2 else 0 for p in pts]; n = len(P); c = skia.Path(); c.moveTo(*P[0])
    def t(i):
        if v[i % n] == 1 or (not ferme and i in (0, n - 1)): return None
        a, b = P[(i - 1) % n], P[(i + 1) % n]; o = P[i % n]; d = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*d) or 1; u = (d[0] / l, d[1] / l); la, lb = math.dist(a, o), math.dist(o, b); k = (1 - v[i % n]) / 3; return u, la * k, lb * k   # tangente à la corde, longueurs propres à chaque côté : pas de boucle
    for i in range(n if ferme else n - 1):
        p, q = P[i % n], P[(i + 1) % n]; ta, tb = t(i), t((i + 1) if ferme else i + 1)
        a = (p[0] + ta[0][0] * ta[2], p[1] + ta[0][1] * ta[2]) if ta else None; b = (q[0] - tb[0][0] * tb[1], q[1] - tb[0][1] * tb[1]) if tb else None
        if a is None: a = (p[0] + (b[0] - p[0]) * .4, p[1] + (b[1] - p[1]) * .4) if b else (p[0] + (q[0] - p[0]) / 3, p[1] + (q[1] - p[1]) / 3)
        if b is None: b = (q[0] + (a[0] - q[0]) * .4, q[1] + (a[1] - q[1]) * .4)
        c.cubicTo(*a, *b, *q)
    if ferme: c.close()
    return c

def rond(x, y, rx, ry=None, a=0):
    q = skia.Path(); ry = ry or rx; q.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry))
    if a: m = skia.Matrix(); m.setRotate(a, x, y); q.transform(m)
    return q
def chemin(f, ferme=True): return f if isinstance(f, skia.Path) else trace(f, ferme)
def unit(*L):
    o = chemin(L[0])
    for q in L[1:]: o = skia.Op(o, chemin(q), skia.PathOp.kUnion_PathOp)
    return o
def commun(a, b): return skia.Op(chemin(a), chemin(b), skia.PathOp.kIntersect_PathOp)
def sans(a, b): return skia.Op(chemin(a), chemin(b), skia.PathOp.kDifference_PathOp)
def deplace(f, dx=0, dy=0, a=0, e=1, c=(0, 0), ey=None):
    m = skia.Matrix(); m.setScale(e, ey if ey is not None else e, *c); m.postRotate(a, *c); m.postTranslate(dx, dy); q = skia.Path(chemin(f)); q.transform(m); return q

def echantillons(ch, pas=3.):
    """Points et normales le long du tracé (une liste par contour)."""
    R = []; m = skia.PathMeasure(ch, False)
    while True:
        L = m.getLength()
        if L > 1:
            n = max(6, int(L / pas)); P, T = [], []
            for i in range(n + 1): p, t = m.getPosTan(min(L * i / n, L - 1e-3)); P.append((p.x(), p.y())); T.append((t.x(), t.y()))
            R.append((np.array(P), np.array(T), m.isClosed()))
        if not m.nextContour(): return R

def bouts(P, T, ferme, seuil=.72):
    """Coupe un contour à ses angles vifs -> liste de tranches d'indices."""
    c = [i for i in range(1, len(P) - 1) if T[i - 1] @ T[i + 1] < seuil]; k = []
    for i in c:
        if not k or i - k[-1] > 3: k.append(i)
    if not k: return [np.arange(len(P))]
    if ferme: R = [np.arange(a, b + 1) for a, b in zip(k, k[1:])]; R.append(np.r_[np.arange(k[-1], len(P) - 1), np.arange(0, k[0] + 1)]); return [r for r in R if len(r) > 3]
    return [r for r in (np.arange(a, b + 1) for a, b in zip([0] + k, k + [len(P) - 1])) if len(r) > 3]

def tube(pts, w, bout=1.):
    """Doigt, bras, jambe : tube d'épaisseur variable le long d'une ligne, bouts ronds."""
    P, T, _ = echantillons(trace(pts, False), 2.)[0]; u = np.linspace(0, 1, len(P)); e = np.interp(u, np.linspace(0, 1, len(w)), w) / 2; e = np.convolve(np.pad(e, 6, mode='edge'), np.ones(13) / 13, 'valid'); N = np.stack([-T[:, 1], T[:, 0]], 1); q = skia.Path(); g, d = P + N * e[:, None], P - N * e[:, None]; q.addPoly([skia.Point(*a) for a in np.vstack([g, d[::-1]])], True)
    for i in (0, -1): q = skia.Op(q, rond(*P[i], e[i]), skia.PathOp.kUnion_PathOp)
    return q

def ruban(P, N, g, d):
    a = P + N * np.asarray(g)[:, None]; b = P - N * np.asarray(d)[:, None]; q = skia.Path()
    for i in range(len(P) - 1):
        q.moveTo(*a[i]); q.lineTo(*a[i + 1]); q.lineTo(*b[i + 1]); q.lineTo(*b[i]); q.close()
    q.setFillType(skia.PathFillType.kWinding); return q

class Page:
    def __init__(s, l=1200, h=1300, k=1.):
        s.l, s.h, s.k = l, h, k; s.buf = np.zeros((round(h * k), round(l * k), 4), np.uint8); s.surf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(round(l * k), round(h * k), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), s.buf, round(l * k) * 4); s.c = s.surf.getCanvas(); s.c.scale(k, k); s.noir = '#0d0a14'
    def plein(s, f, c, a=255, flou=0, deg=None):
        p = skia.Paint(AntiAlias=True, Color=coul(c, a))
        if deg: (x0, y0), (x1, y1), L = deg; p.setShader(skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], [coul(q) for q in L]))
        if flou: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, flou))
        s.c.drawPath(chemin(f), p)
    def clip(s, f): s.c.save(); s.c.clipPath(chemin(f), skia.ClipOp.kIntersect, True)
    def fin(s): s.c.restore()
    def encre(s, f, e=5., c=None, ferme=True, lum=(-.45, -.9)):
        """Contour : plus gras du côté de l'ombre, plus fin vers la lumière."""
        ch = chemin(f, ferme); c = c or s.noir; s.c.drawPath(ch, skia.Paint(AntiAlias=True, Color=coul(c), Style=skia.Paint.kStroke_Style, StrokeWidth=e * (.72 if ferme else .3), StrokeJoin=skia.Paint.kMiter_Join, StrokeMiter=5, StrokeCap=skia.Paint.kRound_Cap))
        for P, T, cl in echantillons(ch):
            N = np.stack([-T[:, 1], T[:, 0]], 1); aire = np.sum(P[:-1, 0] * P[1:, 1] - P[1:, 0] * P[:-1, 1]); N = N if aire < 0 else -N   # vers l'extérieur
            w = e * (.34 + .34 * np.clip(-(N @ np.array(lum)), 0, 1)); w = np.convolve(np.pad(w, 4, mode='wrap' if cl else 'edge'), np.ones(9) / 9, 'valid')
            if not ferme: x = np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]); w *= np.minimum(1, .1 + x / 12); s.plein(ruban(P, N, w, w * .55), c)
    def fuseau(s, pts, e=5., c=None, a=.1, b=.1, plat=.35):
        """Trait de plume : naît fin, s'épaissit, meurt fin."""
        for P, T, _ in echantillons(chemin(pts, False), 2.):
            u = np.linspace(0, 1, len(P)); w = e / 2 * np.minimum(1, a + (1 - a) * np.minimum(1, u / plat)) * np.minimum(1, b + (1 - b) * np.minimum(1, (1 - u) / plat)); N = np.stack([-T[:, 1], T[:, 0]], 1); s.plein(ruban(P, N, w, w), c or s.noir)
            for i in (0, -1): s.plein(rond(*P[i], max(w[i], .3)), c or s.noir)
    def lisere(s, f, c, e=9., lum=(-.45, -.9), seuil=.25, a=255):
        """Filet de lumière à l'intérieur du bord tourné vers la lumière."""
        ch = chemin(f); s.clip(ch)
        for P0, T0, cl in echantillons(ch, 2.):
            aire = np.sum(P0[:-1, 0] * P0[1:, 1] - P0[1:, 0] * P0[:-1, 1])
            for r in bouts(P0, T0, cl):
                P, T = P0[r], T0[r]; N = np.stack([-T[:, 1], T[:, 0]], 1); N = N if aire < 0 else -N; w = e * np.clip((N @ np.array(lum) - seuil) / (1 - seuil), 0, 1) ** .6; n = len(P); x = np.minimum(np.arange(n), np.arange(n)[::-1]) * 2.; entier = cl and n == len(P0); w = np.convolve(np.pad(w, 10, mode='wrap' if entier else 'edge'), np.ones(21) / 21, 'valid') * (1 if entier else np.minimum(1, .35 + x / 60)); s.plein(ruban(P, N, np.minimum(0, -w * .12), w), c, a)
        s.fin()
    def forme(s, f, base, ombres=(), lueurs=(), e=5., lis=None, deg=None, le=9., lum=(-.45, -.9), seuil=.25, ligne=None):
        """Forme complète : aplat, ombres (liste de (tracé, couleur)), liseré, contour encré."""
        ch = chemin(f); s.plein(ch, base, deg=deg); s.clip(ch)
        for o in ombres: s.plein(o[0], o[1], *(o[2:]))
        for o in lueurs: s.plein(o[0], o[1], *(o[2:]))
        s.fin()
        for q in (lis if isinstance(lis, list) else [(lis, le, lum, seuil)] if lis else []): s.lisere(ch, *q)
        if e: s.encre(ch, e, ligne, lum=lum)
        return ch
    def image(s):
        o = s.buf.astype(np.float32); a = o[..., 3:]; o[..., :3] = np.where(a > 0, o[..., :3] * 255 / np.maximum(a, 1), 0); return np.clip(np.round(o), 0, 255).astype(np.uint8)

def montre(im, f, fond=(150, 140, 120), ech=1., grille=0):
    a = im[..., 3:].astype(np.float32) / 255; o = np.round(im[..., 2::-1] * a + np.float32(fond) * (1 - a)).astype(np.uint8).copy()
    if grille:
        for x in range(0, o.shape[1], grille): cv2.line(o, (x, 0), (x, o.shape[0]), (110, 110, 100), 1); cv2.putText(o, str(x), (x + 2, 12), 0, .42, (0, 0, 0), 1)
        for y in range(0, o.shape[0], grille): cv2.line(o, (0, y), (o.shape[1], y), (110, 110, 100), 1); cv2.putText(o, str(y), (2, y + 12), 0, .42, (0, 0, 0), 1)
    if ech != 1: o = cv2.resize(o, None, fx=ech, fy=ech, interpolation=cv2.INTER_AREA)
    cv2.imwrite(f, o); return o
