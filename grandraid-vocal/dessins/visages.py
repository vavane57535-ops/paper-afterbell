"""Les expressions des dix persos, dessinées par-dessus leur image (bouches, yeux fermés, cri, souffle).

Chaque fiche est en pixels de l'image d'origine. Images fabriquées pour chaque perso :
  base                       repos (bouche fermée)        clin                 pareil, yeux fermés
  petite grande rond         trois formes de bouche       petite_c grande_c rond_c   pareil, yeux fermés
  cri1 cri2                  cri (mâchoire qui s'ouvre)   souffle1 souffle2    joues gonflées + air
"""
import scipy.sparse as sp, scipy.sparse.linalg as spl
from bases import *

DEDANS, LANGUE, LANGUE2, DENTS = (104, 20, 32), (228, 112, 124), (196, 78, 94), (250, 250, 252)


def prend(img, k, x, y, r=3):
    x, y = round(x * k), round(y * k); z = img[max(y - r, 0):y + r + 1, max(x - r, 0):x + r + 1, :3].reshape(-1, 3); return tuple(int(v) for v in np.median(z, 0))


def gomme(img, k, traits, l):
    """Efface des traits en tendant une membrane entre les bords (dégradés respectés, aucune bavure)."""
    T = Toile(np.zeros((*img.shape[:2], 4), np.uint8), k)
    for t in traits:
        if isinstance(t, tuple): T.plein(courbe(list(t[0])), (255, 255, 255)); T.trait(courbe(list(t[0])), l, (255, 255, 255))
        else: T.trait(courbe(t, ferme=False), l, (255, 255, 255))
    m = T.buf[..., 3] > 4; o = img.copy()
    n, lab = cv2.connectedComponents(m.astype(np.uint8), connectivity=4)
    for i in range(1, n):
        ys, xs = np.nonzero(lab == i); idx = -np.ones(img.shape[:2], np.int64); idx[ys, xs] = np.arange(len(ys))
        L, C, V, B, D = [], [], [], np.zeros((len(ys), 3)), np.full(len(ys), 1e-6)
        an = cv2.dilate((lab == i).astype(np.uint8), np.ones((3, 3), np.uint8)) - (lab == i); peau = np.median(img[an > 0][:, :3], 0)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            j = idx[ys + dy, xs + dx]; d = j >= 0
            L.append(np.nonzero(d)[0]); C.append(j[d]); V.append(-np.ones(d.sum())); D[d] += 1
            v = img[ys + dy, xs + dx, :3].astype(float); bon = ~d & (np.abs(v - peau).max(1) < 30); B[bon] += v[bon]; D[bon] += 1
        B += 1e-6 * peau; N = len(ys); A = sp.csc_matrix((np.concatenate(V + [D]), (np.concatenate(L + [np.arange(N)]), np.concatenate(C + [np.arange(N)]))), (N, N))
        s = spl.splu(A); o[ys, xs, :3] = np.clip(np.stack([s.solve(B[:, c]) for c in range(3)], 1), 0, 255).round()
    return o


def paupiere(img, k, yeux, c, bord, iris=(), retrace=(), pousse=0, dec=(0, 0), trait=(14, 11, 18)):
    """Remplit les yeux avec la couleur de la paupière sans toucher au trait noir qui les entoure.
    `iris` : zones remplies jusqu'au bord ; `retrace` : bouts de contour redessinés là où l'iris touchait le trait."""
    rgb = img[..., :3].astype(np.float32); lum0 = rgb.mean(2); sat = rgb.max(2) - rgb.min(2); I = np.zeros(img.shape[:2], np.float32)
    for p in iris:
        if isinstance(p, tuple):
            cx, cy, rx, ry, an = p; q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)); m = skia.Matrix(); m.setRotate(an, cx, cy); q.transform(m)
        else: q = courbe(p)
        q.offset(*dec); I = np.maximum(I, masque(q, img.shape, k))
    for pts in yeux:
        m = masque(courbe(pts), img.shape, k); d = (m > .5).astype(np.uint8)
        if pousse:                                                             # rattrape les bouts de blanc oubliés par le tracé
            r = int(pousse * k) | 1; blanc_ = ((lum0 > 105) & (sat < 85) & (rgb[..., 2] >= rgb[..., 0] - 8)).astype(np.uint8); loin = cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
            n, l = cv2.connectedComponents(((d | blanc_) & loin).astype(np.uint8), connectivity=4); g = np.unique(l[d > 0]); d = np.isin(l, g[g > 0]).astype(np.uint8)
            m = np.maximum(m, cv2.GaussianBlur(cv2.dilate(d, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .7) * 1.0)
        dist = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5)
        f = np.maximum(np.clip((dist - bord * k) / 1.5, 0, 1), I * np.clip(dist / 1.5, 0, 1))[..., None]
        zone = d > 0; lum = rgb.mean(2); blanc = np.percentile(rgb[zone & (lum >= np.percentile(lum[zone], 60))], 60, axis=0)
        mul = np.clip(rgb / blanc, 0, 1).min(2, keepdims=True) * np.array(c, np.float32)   # au bord : on garde le trait, on teinte le blanc
        rgb = rgb * (1 - m[..., None]) + (mul * (1 - f) + np.array(c, np.float32) * f) * m[..., None]
    o = img.copy(); o[..., :3] = rgb.clip(0, 255).round()
    if retrace:
        T = Toile(o, k); T.c.translate(*dec)
        for l, p in retrace: T.fuseau(p, l, trait, .6, .6)
        o = T.image()
    return o


def rang_dents(T, haut, h, l, pointues=0, n=0):
    """Dents du haut : bande blanche sous la lèvre (pointues = crocs)."""
    b = courbe(haut, ferme=False); q = skia.Path(b)
    bas = [(x, y + h) for x, y, *_ in haut][::-1]
    for x, y in bas: q.lineTo(x, y)
    q.close(); T.plein(q, DENTS)
    T.trait(courbe([(x, y + h) for x, y, *_ in haut], ferme=False), l * .55, (120, 96, 104))


def crocs(T, courbe_pts, h, n, l, sens=1, u0=.04, u1=.96):
    """Rangée de dents pointues le long d'une ligne."""
    ch = courbe(courbe_pts, ferme=False); m = skia.PathMeasure(ch, False); L = m.getLength()
    for i in range(n):
        a, _ = m.getPosTan(L * (u0 + (u1 - u0) * i / n)); b, _ = m.getPosTan(L * (u0 + (u1 - u0) * (i + 1) / n))
        hh = h * (1 - .35 * abs(i - (n - 1) * .4) / n); q = skia.Path(); q.moveTo(a.x(), a.y() - sens * l); q.lineTo((a.x() + b.x()) / 2, (a.y() + b.y()) / 2 + sens * hh); q.lineTo(b.x(), b.y() - sens * l); q.close()
        T.plein(q, DENTS); T.trait(q, l * .5, (70, 62, 84))


def bouche(T, haut, bas, l, trait, dents=0, langue=.45, croc=None, tick=None, dedans=DEDANS):
    """Bouche ouverte : lèvre du haut (gauche -> droite), lèvre du bas (droite -> gauche)."""
    q = courbe([(*haut[0][:2], 1)] + list(haut[1:-1]) + [(*haut[-1][:2], 1)] + list(bas))
    T.plein(q, dedans); T.clip(q)
    xs = [p[0] for p in haut + bas]; ys = [p[1] for p in haut + bas]; x0, x1, y1 = min(xs), max(xs), max(ys); y0 = min(ys)
    if langue:
        bx = sum(p[0] for p in bas) / len(bas); w = (x1 - x0) * .36; h = (y1 - y0) * langue
        e = skia.Path(); e.addOval(skia.Rect.MakeLTRB(bx - w, y1 - h, bx + w, y1 + h)); T.plein(e, LANGUE)
        e2 = skia.Path(); e2.moveTo(bx, y1 - h * .72); e2.lineTo(bx + w * .03, y1); T.trait(e2, l * .6, LANGUE2)
    if dents: rang_dents(T, haut, dents, l)
    if croc: croc(T, haut, bas)
    T.fin(); T.trait(q, l, trait)
    if tick: T.fuseau(tick, l * 1.15, trait, .3, .3)


def ovale(T, cx, cy, rx, ry, l, trait, ang=0, langue=.5, dedans=DEDANS):
    q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    if ang: m = skia.Matrix(); m.setRotate(ang, cx, cy); q.transform(m)
    T.plein(q, dedans)
    if langue:
        T.clip(q); e = skia.Path(); e.addOval(skia.Rect.MakeLTRB(cx - rx * .75, cy + ry * (1 - langue), cx + rx * .75, cy + ry * 2)); T.plein(e, LANGUE); T.fin()
    T.trait(q, l, trait)


def eclats(T, x, y, r, angles, l, u):
    """Petits éclats de cri devant la bouche."""
    for a, f in angles:
        a = np.radians(a); ca, sa = np.cos(a), np.sin(a); r0, r1 = r, r + u * f
        q = skia.Path(); e = u * .11; q.moveTo(x + ca * r0, y + sa * r0); q.lineTo(x + ca * r1 - sa * e, y + sa * r1 + ca * e); q.lineTo(x + ca * r1 + sa * e, y + sa * r1 - ca * e); q.close()
        T.trait(q, l * 2.2, (20, 18, 26)); T.plein(q, (255, 240, 120)); T.trait(q, l * .5, (255, 250, 215))


def souffle(T, x, y, s, u, l, ang=8, t=0):
    """Nuage d'air qui part de la bouche vers s (-1 gauche, 1 droite). u = taille, t = 0 ou 1 (deux images)."""
    T.c.save(); T.c.translate(x, y); T.c.scale(s, 1); T.c.rotate(ang)
    av = u * (.10 + .22 * t); e = .86 + .2 * t
    boules = [(.35, .02, .13), (.56, -.10, .17), (.60, .13, .15), (.84, -.13, .22), (.86, .12, .20), (1.08, 0, .21)]
    q = skia.Path()
    for cx, cy, r in boules:
        b = skia.Path(); b.addCircle(av + cx * u * e, cy * u * e, r * u * e); q = skia.Op(q, b, skia.PathOp.kUnion_PathOp) or q
    T.trait(q, l * 2, (62, 84, 122)); T.plein(q, (250, 253, 255)); T.clip(q)
    for cx, cy, r in boules[2::2]:
        b = skia.Path(); b.addCircle(av + cx * u * e + u * .02, cy * u * e + r * u * .75, r * u * e * .8); T.plein(b, (196, 220, 242))
    T.fin()
    for dy, a, b in ((-.05, .02, .22), (.05, .05, .26)) if t == 0 else ((-.07, .02, .36), (.0, .06, .30), (.07, .02, .36)):
        T.trait(courbe([(a * u, dy * u * .7), ((a + b) / 2 * u, dy * u * 1.0), (b * u, dy * u * 1.5)], ferme=False), l * 1.3, (62, 84, 122))
        T.trait(courbe([(a * u, dy * u * .7), ((a + b) / 2 * u, dy * u * 1.0), (b * u, dy * u * 1.5)], ferme=False), l * .6, (235, 246, 255))
    for cx, cy, r in ((1.36, -.20, .05), (1.44, .10, .07)) if t else ((1.30, .05, .05),):
        b = skia.Path(); b.addCircle(av + cx * u * e, cy * u * e, r * u); T.trait(b, l * 1.6, (62, 84, 122)); T.plein(b, (250, 253, 255))
    T.c.restore()


def crocs_luna(T, haut, bas):
    for (x, y), h in (((haut[0][0] + (haut[-1][0] - haut[0][0]) * .24, haut[1][1]), 1), ((haut[0][0] + (haut[-1][0] - haut[0][0]) * .78, haut[-2][1]), 1)):
        e = (haut[-1][0] - haut[0][0]) * .07; q = skia.Path(); q.moveTo(x - e, y - 4); q.lineTo(x + e, y - 4); q.lineTo(x, y + e * 2.6); q.close(); T.plein(q, DENTS); T.trait(q, .5, (90, 70, 90))


def crocs_hanane(h1, n1, h2, n2):
    def f(T, haut, bas):
        crocs(T, haut, h1, n1, 1.0); crocs(T, [haut[0]] + list(bas)[::-1] + [haut[-1]], h2, n2, 1.0, sens=-1, u0=.12, u1=.9)
    return f


# ------------------------------------------------------------------------------------------- fiches
F = {}
F['evan'] = dict(l=1.9, trait=(34, 14, 20), lg=6, sens=1,
    gomme=[[(487, 361), (490, 354), (495, 351), (503, 356)], [(494, 352), (495, 364), (503, 376), (521, 384)]],
    tick=[(487, 360), (490, 354), (496, 352), (503, 356)],
    petite=dict(haut=[(495, 353), (503, 368), (522, 377), (548, 380)], bas=[(540, 391), (520, 393), (503, 381)], m=(525, 405, 90, 42, 0, 4)),
    grande=dict(haut=[(493, 352), (505, 364), (530, 372), (566, 375)], bas=[(563, 395), (540, 408), (513, 404), (497, 382)], m=(530, 408, 110, 50, 0, 11)),
    rond=(534, 388, 13, 14, 0, (530, 408, 90, 46, 0, 7)),
    cri1=dict(haut=[(490, 350), (508, 360), (540, 367), (584, 371)], bas=[(586, 402), (560, 424), (522, 422), (498, 392)], m=(540, 410, 125, 62, 0, 20), dents=7),
    cri2=dict(haut=[(486, 347), (506, 354), (542, 361), (598, 366)], bas=[(603, 412), (572, 443), (524, 440), (494, 400)], m=(545, 412, 140, 76, 0, 36), dents=8),
    yeux=[[(487, 302), (486, 280), (491, 262), (504, 247), (522, 240), (541, 243), (557, 256), (569, 275), (580, 298), (592, 322), (601, 337), (612, 341), (624, 338), (634, 330), (642, 318), (656, 298), (668, 279), (677, 274),
                 (677, 300), (671, 330), (661, 350), (650, 364), (634, 367), (624, 361), (600, 362), (572, 367), (549, 369), (531, 361), (515, 350), (499, 334)]],
    bord=3.2, lid=(520, 285 - 60), cils=[[(493, 312), (512, 336), (545, 350), (580, 350), (603, 345)], [(626, 349), (645, 347), (660, 334), (672, 308)]], lc=4.2,
    plis=[[(493, 326), (515, 333), (545, 338), (590, 332)], [(628, 338), (645, 336), (672, 312)]], rides=[[(520, 352), (545, 350), (566, 353)], [(505, 300), (530, 312), (560, 314)]],
    souffle=(612, 394, 6, 6), joue=[(520, 385, 60, 44, -7, 8), (600, 400, 60, 34, 4, 5)], air=(655, 398, 82, 4), cri_air=(640, 400, 40, [(-28, 1), (4, 1.25), (36, 1)], 46))
F['ink'] = dict(l=2.0, trait=(12, 10, 14), lg=6, sens=-1,
    gomme=[[(395, 467), (404, 457), (415, 452), (426, 455)]], tick=[(419, 449), (427, 453), (430, 460)],
    petite=dict(haut=[(364, 468), (384, 460), (404, 455), (426, 455)], bas=[(417, 466), (398, 476), (377, 477)], m=(385, 486, 75, 34, 0, 5)),
    grande=dict(haut=[(350, 466), (373, 459), (400, 453), (429, 452)], bas=[(427, 468), (406, 486), (379, 491), (358, 482)], m=(385, 486, 90, 42, 0, 14)),
    rond=(386, 472, 12, 12, 0, (385, 486, 75, 38, 0, 8)),
    cri1=dict(haut=[(340, 464), (366, 456), (398, 449), (432, 448)], bas=[(433, 470), (414, 496), (382, 503), (352, 490)], m=(385, 484, 105, 54, 0, 24), dents=6),
    cri2=dict(haut=[(330, 462), (360, 453), (396, 446), (437, 443)], bas=[(441, 474), (422, 508), (382, 519), (342, 498)], m=(385, 484, 120, 68, 0, 40), dents=7),
    yeux=[[(250, 394), (264, 396), (281, 402), (291, 416), (300, 429), (308, 439), (304, 444), (292, 448), (282, 452), (270, 445), (258, 425), (250, 404)],
          [(303, 444), (308, 437), (320, 436), (330, 427), (341, 406), (356, 386), (373, 370), (388, 361), (408, 355), (424, 348), (429, 370), (429, 396), (422, 417), (410, 432), (394, 444), (375, 450), (345, 449), (320, 445)]],
    bord=2.4, lid=(330, 330), cils=[[(254, 414), (266, 431), (284, 439), (300, 440)], [(332, 436), (360, 443), (392, 434), (425, 402)]], lc=4.4,
    plis=[[(254, 420), (275, 428), (300, 440)], [(322, 440), (365, 434), (427, 404)]], rides=[[(270, 440), (284, 444), (296, 445)], [(372, 420), (396, 412), (420, 392)]],
    souffle=(300, 477, 6, 5.5), joue=[(405, 465, 62, 42, 7, 9), (320, 486, 60, 30, -3, 4)], air=(268, 482, 88, 6), cri_air=(280, 486, 30, [(212, 1), (180, 1.25), (148, 1)], 46))
F['luna'] = dict(l=1.25, trait=(44, 34, 46), lg=4, sens=-1,
    gomme=[[(229, 300), (234, 296), (242, 296)]], tick=None,
    petite=dict(haut=[(212, 303), (222, 299), (233, 296), (244, 296)], bas=[(240, 303), (230, 309), (219, 309)], m=(225, 312, 45, 22, 0, 3)),
    grande=dict(haut=[(203, 303), (216, 299), (231, 295), (246, 294)], bas=[(245, 305), (233, 315), (216, 316), (207, 310)], m=(225, 312, 52, 26, 0, 8), croc=crocs_luna),
    rond=(226, 304, 7, 7.4, 0, (225, 312, 45, 24, 0, 5)),
    cri1=dict(haut=[(196, 302), (213, 297), (231, 292), (249, 290)], bas=[(250, 307), (238, 322), (216, 325), (202, 315)], m=(225, 312, 60, 32, 0, 15), croc=crocs_luna),
    cri2=dict(haut=[(190, 301), (210, 295), (231, 290), (251, 287)], bas=[(254, 308), (242, 331), (216, 336), (196, 320)], m=(225, 312, 68, 40, 0, 25), croc=crocs_luna),
    yeux=[[(121, 249), (135, 249), (147, 256), (159, 268), (171, 282), (174, 286), (165, 292), (155, 294), (143, 289), (132, 276), (124, 261)],
          [(192, 285), (193, 268), (200, 252), (212, 239), (226, 231), (241, 226), (256, 225), (258, 240), (256, 258), (250, 270), (238, 279), (223, 286), (211, 289), (199, 286)]],
    bord=1.8, lid=(180, 240), cils=[[(121, 256), (131, 274), (147, 285), (168, 286)], [(194, 275), (212, 281), (236, 270), (256, 242)]], lc=2.8,
    plis=[[(123, 262), (145, 274), (170, 286)], [(194, 280), (220, 270), (256, 248)]], rides=[[(140, 284), (152, 287), (162, 288)], [(222, 264), (238, 254), (250, 240)]],
    souffle=(163, 304, 3.6, 3.4), joue=[(235, 300, 40, 26, 4, 5), (190, 314, 40, 20, 0, 3)], air=(138, 306, 52, 4), cri_air=(150, 312, 18, [(212, 1), (182, 1.25), (152, 1)], 27))
F['sasaki'] = dict(l=1.7, trait=(40, 24, 30), lg=5, sens=-1,
    gomme=[([(206, 250), (224, 246), (238, 237), (248, 228), (249, 244), (244, 255), (236, 258), (222, 254)],)], repos=[(207, 249), (220, 253), (234, 249), (243, 240), (247, 230)],
    tick=[(243, 228), (248, 229), (251, 233)],
    petite=dict(haut=[(209, 250), (224, 246), (237, 239), (247, 230)], bas=[(246, 242), (236, 251), (222, 253)], m=(225, 262, 50, 22, 0, 1)),
    grande=dict(haut=[(206, 249), (222, 245), (237, 237), (249, 226)], bas=[(251, 244), (243, 259), (228, 261), (215, 256)], m=(228, 262, 50, 26, 0, 5)),
    rond=(229, 246, 8.5, 9.5, 12, (226, 262, 50, 24, 0, 3)),
    cri1=dict(haut=[(203, 246), (218, 243), (236, 234), (252, 222)], bas=[(256, 244), (246, 268), (226, 272), (209, 262)], m=(228, 260, 62, 34, 0, 14), dents=5),
    cri2=dict(haut=[(199, 244), (216, 241), (236, 231), (255, 218)], bas=[(261, 246), (250, 279), (226, 284), (204, 268)], m=(228, 260, 68, 42, 0, 25), dents=6),
    yeux=[[(159, 180), (162, 168), (172, 166), (182, 180), (191, 200), (199, 219), (193, 226), (189, 233), (184, 241), (173, 226), (163, 205), (159, 190)],
          [(195, 166), (198, 152), (207, 146), (220, 148), (236, 158), (251, 175), (260, 195), (263, 211), (257, 216), (243, 219), (225, 218), (216, 217), (209, 205), (201, 185)]],
    bord=2.0, lid=(240, 150), cils=[[(165, 206), (172, 219), (182, 224), (194, 219)], [(205, 197), (221, 210), (243, 211), (260, 199)]], lc=3.6,
    plis=[[(164, 200), (178, 212), (195, 220)], [(208, 210), (232, 203), (260, 190)]], rides=[[(174, 224), (181, 228), (188, 228)], [(228, 192), (242, 186), (252, 178)]],
    souffle=(203, 251, 4.6, 4.4), joue=[(245, 245, 40, 30, 4, 4), (215, 264, 40, 20, -2, 3)], air=(182, 255, 56, 4), cri_air=(186, 262, 20, [(212, 1), (182, 1.25), (152, 1)], 30))
F['ashura'] = dict(l=4.2, trait=(16, 12, 14), lg=13, sens=-1,
    gomme=[[(451, 573), (468, 550), (498, 526), (530, 521), (542, 530), (541, 538)], [(524, 509), (534, 514), (543, 523)]], tick=[(528, 505), (541, 514), (547, 528)],
    petite=dict(haut=[(424, 580), (458, 555), (496, 530), (538, 520)], bas=[(530, 545), (500, 571), (458, 588)], m=(450, 622, 150, 70, 0, 8)),
    grande=dict(haut=[(392, 578), (438, 554), (490, 527), (543, 516)], bas=[(544, 550), (512, 594), (462, 618), (412, 608)], m=(450, 618, 175, 90, 0, 24)),
    rond=(470, 568, 25, 26, 0, (450, 620, 150, 78, 0, 14)),
    cri1=dict(haut=[(372, 574), (426, 548), (486, 520), (550, 507)], bas=[(554, 556), (520, 622), (458, 648), (394, 624)], m=(450, 614, 205, 108, 0, 44), dents=14),
    cri2=dict(haut=[(354, 571), (418, 541), (484, 512), (555, 497)], bas=[(564, 560), (530, 648), (456, 682), (376, 642)], m=(450, 612, 230, 132, 0, 76), dents=16),
    yeux=[[(164, 438), (181, 444), (202, 466), (226, 493), (247, 520), (268, 538), (262, 552), (240, 562), (222, 567), (205, 545), (185, 510), (172, 476)],
          [(262, 522), (290, 517), (322, 498), (348, 466), (371, 430), (390, 390), (407, 345), (421, 300), (445, 292), (468, 308), (488, 336), (502, 366), (508, 396), (509, 434), (480, 460), (455, 490), (430, 520), (408, 537), (388, 539), (320, 540), (290, 545), (268, 552)]],
    bord=5.5, lid=None, lidc=(62, 64, 72), cils=[[(170, 462), (190, 510), (222, 546), (262, 548)], [(330, 530), (390, 530), (444, 490), (504, 420)]], lc=8.5,
    plis=[[(172, 478), (215, 518), (264, 546)], [(300, 536), (400, 502), (506, 424)]], rides=[[(205, 540), (225, 553), (244, 555)], [(418, 470), (456, 444), (490, 400)]], cilc=(8, 8, 10), liner=(214, 44, 48),
    souffle=(283, 606, 13, 12), joue=[(500, 560, 130, 92, 16, 18), (340, 630, 130, 60, -6, 8)], air=(212, 622, 185, 5), cri_air=(235, 640, 60, [(212, 1), (182, 1.25), (152, 1)], 100))
F['chauvesouris'] = dict(l=4.2, trait=(16, 12, 14), lg=14, sens=1,
    gomme=[[(600, 618), (589, 620), (591, 644), (609, 674), (638, 694), (664, 706)], [(611, 706), (622, 716), (637, 717)], ([(611, 676), (640, 694), (652, 704), (640, 709), (622, 706), (612, 695)],)],
    tick=[(600, 617), (590, 619), (589, 634)],
    petite=dict(haut=[(589, 626), (601, 660), (634, 686), (676, 699)], bas=[(660, 721), (628, 724), (602, 698)], m=(640, 745, 130, 62, 0, 6)),
    grande=dict(haut=[(588, 622), (602, 654), (642, 680), (700, 692)], bas=[(694, 730), (658, 755), (618, 742), (595, 694)], m=(645, 745, 150, 76, 0, 24)),
    rond=(648, 702, 24, 26, 0, (645, 745, 130, 66, 0, 12)),
    cri1=dict(haut=[(586, 618), (604, 646), (650, 671), (720, 682)], bas=[(722, 738), (682, 784), (628, 774), (594, 708)], m=(650, 742, 180, 96, 0, 46), dents=14),
    cri2=dict(haut=[(582, 614), (604, 637), (654, 661), (738, 671)], bas=[(744, 746), (696, 813), (626, 802), (588, 716)], m=(655, 742, 200, 118, 0, 78), dents=16),
    yeux=[[(575, 486), (610, 488), (642, 493), (682, 514), (718, 550), (743, 594), (720, 596), (640, 599), (620, 583), (598, 571), (579, 564), (574, 528)], [(829, 621), (868, 620), (905, 627), (930, 640), (918, 662), (893, 680), (866, 690), (845, 686), (838, 660), (830, 648)]],
    bord=5, lid=(720, 500), cils=[[(576, 540), (600, 572), (650, 594), (740, 595)], [(832, 648), (850, 676), (880, 682), (925, 648)]], lc=8.5,
    plis=[[(577, 556), (640, 566), (740, 594)], [(834, 656), (870, 668), (926, 648)]], rides=[[(610, 552), (650, 560), (690, 575)], [(842, 672), (862, 682), (880, 680)]],
    souffle=(792, 706, 13, 12), joue=[(610, 690, 130, 92, -14, 16), (760, 730, 110, 50, 6, 8)], air=(878, 712, 180, 4), cri_air=(858, 742, 60, [(-32, 1), (-2, 1.25), (28, 1)], 96))
F['rose'] = dict(l=4.0, trait=(16, 12, 14), lg=13, sens=1,
    gomme=[[(630, 695), (642, 688), (656, 685), (674, 690)]], tick=None,
    petite=dict(haut=[(624, 686), (643, 677), (664, 674), (688, 678)], bas=[(679, 695), (657, 703), (637, 699)], m=(652, 706, 120, 54, 0, 12)),
    grande=dict(haut=[(606, 678), (634, 666), (664, 662), (700, 666)], bas=[(694, 698), (664, 718), (628, 713)], m=(652, 704, 140, 66, 0, 30)),
    rond=(660, 684, 20, 22, 0, (655, 706, 120, 58, 0, 22)),
    cri1=dict(haut=[(596, 670), (628, 654), (666, 648), (710, 652)], bas=[(711, 700), (676, 738), (632, 734), (602, 704)], m=(652, 702, 165, 86, 0, 50), dents=12),
    cri2=dict(haut=[(586, 662), (624, 642), (668, 635), (720, 640)], bas=[(724, 708), (682, 766), (628, 760), (592, 710)], m=(652, 700, 185, 108, 0, 82), dents=14),
    yeux=[[(502, 520), (513, 482), (535, 450), (560, 430), (580, 416), (610, 390), (642, 358), (668, 368), (702, 398), (738, 430), (764, 438), (786, 428), (794, 396), (800, 360), (808, 345), (832, 352), (849, 372), (853, 430), (850, 470), (843, 493), (815, 489), (780, 495), (742, 520), (702, 560), (668, 594), (644, 611), (600, 612), (540, 607), (516, 578), (503, 545)]],
    bord=5, lid=(620, 330), cils=[[(508, 506), (536, 556), (580, 574), (634, 556)], [(780, 462), (802, 476), (826, 468), (848, 436)]], lc=8.5,
    plis=[[(510, 520), (570, 540), (632, 560)], [(780, 474), (815, 462), (848, 446)]], rides=[[(540, 560), (570, 570), (600, 568)], [(690, 470), (706, 484), (712, 500)]],
    souffle=(782, 610, 12, 11), joue=[(620, 660, 130, 80, -14, 14), (750, 640, 100, 60, 8, 8)], air=(856, 626, 170, 10), cri_air=(812, 672, 50, [(-24, 1), (8, 1.25), (40, 1)], 92))
F['hanane'] = dict(l=1.5, trait=(24, 16, 20), lg=3.5, sens=1,
    gomme=[([(266, 290), (262, 293), (270, 304), (286, 311), (313, 322), (298, 321), (275, 327), (257, 322), (250, 312), (250, 299), (256, 292)],)], tick=[(268, 290), (262, 292), (264, 297)], dessus=1,
    petite=dict(haut=[(262, 295), (270, 305), (286, 312), (311, 321)], bas=[(298, 327), (276, 334), (256, 328), (250, 313), (252, 299)], m=(285, 340, 50, 24, 0, 1), croc=crocs_hanane(8, 7, 7, 6), langue=0),
    grande=dict(haut=[(261, 293), (270, 302), (288, 309), (314, 318)], bas=[(305, 334), (281, 345), (256, 338), (247, 318), (250, 299)], m=(285, 346, 55, 30, 0, 6), croc=crocs_hanane(9, 7, 7, 6), langue=.3),
    rond=(283, 316, 10.5, 11, 0, (285, 344, 50, 26, 0, 2)),
    cri1=dict(haut=[(258, 290), (270, 297), (290, 304), (322, 313)], bas=[(318, 338), (290, 356), (258, 350), (244, 324), (247, 298)], m=(285, 346, 64, 36, 0, 15), croc=crocs_hanane(11, 7, 9, 6), langue=.3),
    cri2=dict(haut=[(256, 287), (270, 293), (292, 299), (328, 308)], bas=[(327, 342), (294, 368), (257, 360), (240, 326), (244, 296)], m=(285, 344, 72, 46, 0, 28), croc=crocs_hanane(12, 7, 10, 6), langue=.3),
    yeux=[[(247, 226), (262, 229), (278, 239), (289, 250), (296, 265), (300, 278), (285, 282), (268, 284), (256, 280), (254, 262), (250, 262), (244, 258), (243, 248)], [(333, 268), (345, 260), (358, 255), (359, 275), (353, 290), (347, 293), (338, 284), (330, 279)]],
    bord=1.6, lid=None, lidc=(26, 25, 30), cils=[[(247, 250), (258, 270), (274, 277), (297, 273)], [(333, 277), (343, 284), (351, 281), (358, 266)]], lc=2.6, cilc=(188, 190, 214),
    plis=[[(248, 258), (270, 266), (298, 276)], [(332, 279), (345, 274), (358, 266)]], rides=[[(262, 274), (272, 278), (282, 277)], [(338, 282), (345, 284), (351, 281)]],
    souffle=(334, 308, 4.6, 4.3), joue=[(290, 325, 48, 34, -4, 6), (330, 325, 36, 24, 4, 4)], air=(366, 314, 60, 4), cri_air=(360, 330, 22, [(-30, 1), (0, 1.25), (30, 1)], 32))
F['erzo'] = dict(l=3.6, trait=(28, 18, 24), lg=13, sens=1, oy=122,
    gomme=[[(534, 645), (560, 649), (600, 620), (640, 598), (674, 614)], [(618, 592), (634, 593), (650, 599)]], tick=[(656, 588), (676, 594), (686, 610)],
    petite=dict(haut=[(512, 634), (566, 618), (620, 602), (674, 602)], bas=[(660, 632), (612, 654), (552, 656)], m=(580, 672, 220, 80, 0, 10)),
    grande=dict(haut=[(480, 628), (546, 610), (614, 592), (684, 590)], bas=[(682, 636), (634, 676), (560, 688), (502, 666)], m=(575, 668, 250, 110, 0, 34)),
    rond=(588, 630, 34, 34, 0, (580, 670, 220, 90, 0, 18)),
    cri1=dict(haut=[(452, 614), (530, 594), (612, 576), (698, 576)], bas=[(700, 644), (648, 708), (556, 722), (476, 684)], m=(570, 664, 290, 140, 0, 62), dents=20),
    cri2=dict(haut=[(430, 604), (520, 582), (612, 564), (710, 564)], bas=[(716, 654), (660, 742), (552, 760), (452, 704)], m=(570, 660, 320, 170, 0, 106), dents=24),
    yeux=[[(243, 262), (264, 268), (302, 288), (332, 314), (362, 362), (388, 402), (412, 430), (430, 466), (448, 482), (430, 494), (410, 506), (396, 504), (350, 482), (300, 468), (284, 466), (256, 438), (238, 400)],
          [(548, 480), (572, 462), (590, 430), (612, 400), (652, 350), (702, 310), (750, 294), (806, 286), (808, 420), (782, 464), (760, 484), (740, 486), (690, 500), (640, 520), (612, 523), (592, 512), (570, 494)]],
    bord=5, lid=(430, 330), cils=[[(246, 412), (300, 446), (360, 472), (424, 492)], [(566, 486), (640, 496), (720, 470), (804, 420)]], lc=9,
    plis=[[(246, 418), (330, 444), (430, 486)], [(560, 484), (680, 450), (804, 416)]], rides=[[(330, 470), (366, 482), (396, 492)], [(620, 500), (660, 496), (700, 484)]],
    souffle=(560, 632, 20, 18), joue=[(330, 590, 150, 110, -16, 16), (700, 590, 150, 110, 20, 16)], air=(600, 648, 250, 10), cri_air=(716, 660, 50, [(-24, 1), (8, 1.25), (40, 1)], 130))


def machoire(img, k, m, haut, dec, nez=None):
    """Ouvre la mâchoire : tout ce qui est sous la lèvre descend, rien ne bouge au-dessus (yeux, nez)."""
    cx, cy, rx, ry, dx, dy = m; h, w = img.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); X = X / k - dec[0]; Y = Y / k - dec[1]
    lev = np.interp(X, [p[0] for p in haut], [p[1] for p in haut]).astype(np.float32)
    bas = cy + abs(dy) * .3; t = np.clip((Y - lev) / np.maximum(bas + dy - lev, abs(dy) * 1.25 + 1), 0, 1); mont = t * t * (3 - 2 * t) * .35 + t * .65
    desc = np.clip(1 - (Y - bas - dy) / (ry * 1.3), 0, 1); desc = desc * desc * (3 - 2 * desc)
    lat = np.clip(1 - ((X - cx) / rx) ** 2, 0, 1) ** 1.3
    f = lat * np.where(Y < bas + dy, mont, desc)
    if nez:
        nx, ny, nr = nez; d = np.hypot(X - nx, Y - ny) / nr; g = np.clip((d - 1) / 1.1, 0, 1); f = f * g * g * (3 - 2 * g)
    pm = img.astype(np.float32); pm[..., :3] *= pm[..., 3:] / 255
    u, v = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); f = f.astype(np.float32)
    o = cv2.remap(pm, u - f * dx * k, v - f * dy * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    al = o[..., 3:]; o[..., :3] = np.where(al > .5, o[..., :3] * 255 / np.maximum(al, .5), 0)
    return np.clip(np.round(o), 0, 255).astype(np.uint8)


C = dict(
    evan=dict(nez=(628, 377, 24), iris=[(538, 328, 15, 37, 9), (627, 344, 11, 29, 25)], retrace=[(3.4, [(506, 343), (520, 354), (534, 363), (552, 369)]), (2.6, [(596, 363), (612, 361), (626, 362), (637, 368)]), (3.6, [(622, 340), (634, 331), (642, 319), (654, 301)])]),
    ink=dict(nez=(280, 459, 30), iris=[[(274, 400), (286, 404), (294, 417), (311, 438), (305, 448), (294, 445), (283, 423)], (384, 390, 14, 33, -10)], retrace=[(3.2, [(272, 399), (284, 407), (292, 419), (300, 432), (307, 440)]), (3, [(360, 380), (372, 369), (386, 361), (402, 355)])]),
    luna=dict(nez=(169, 292, 8), iris=[[(142, 250), (153, 255), (175, 284), (168, 288), (148, 272)], (226, 247, 10, 21, -5)], retrace=[(3, [(138, 248), (152, 257), (164, 272), (174, 287)]), (3, [(208, 243), (220, 234), (236, 227)])]),
    sasaki=dict(nez=(199, 231, 9), iris=[(185, 211, 11, 24, -24), (235, 192, 12, 27, -24)], retrace=[(2.4, [(186, 189), (193, 205), (199, 220)]), (2.2, [(214, 217), (230, 218), (245, 218), (258, 214)])]),
    ashura=dict(nez=(215, 585, 62), pousse=14, iris=[[(222, 492), (246, 508), (264, 522), (276, 545), (268, 556), (252, 548), (236, 528)], (437, 447, 27, 66, -15)], retrace=[(6, [(214, 484), (240, 508), (264, 524)]), (6, [(405, 539), (428, 524), (452, 494), (484, 459)])]),
    chauvesouris=dict(nez=(805, 640, 32), iris=[(622, 525, 27, 52, 0), (850, 640, 24, 28, 0)], retrace=[(9, [(580, 484), (622, 488), (660, 500)]), (8, [(822, 619), (850, 618), (884, 622)])]),
    rose=dict(nez=(812, 510, 34), pousse=12, iris=[(569, 482, 34, 72, 0), (806, 405, 24, 68, 4)], retrace=[(7, [(540, 444), (562, 428), (590, 405)]), (5, [(780, 436), (792, 410), (798, 375), (803, 342)])]),
    hanane=dict(nez=(333, 286, 8)),
    erzo=dict(nez=(495, 530, 48), pousse=16, lid=(520, 150), iris=[(402, 462, 26, 54, 0), (597, 474, 26, 54, 0)], retrace=[(4.5, [(350, 484), (384, 500), (410, 509), (436, 492), (458, 482)]), (4.5, [(540, 478), (572, 496), (596, 516), (618, 523), (650, 516)])]),
)
for _c, _d in C.items(): F[_c].update(_d)
F['hanane']['gomme'] = [([(269, 288), (261, 291), (270, 304), (286, 311), (313, 322), (298, 321), (275, 327), (257, 322), (252, 312), (252.5, 300), (257, 293)],), [(262, 293), (266, 290.5), (270, 289)]]; F['hanane']['lg'] = 3.2
F['erzo']['gomme'] = [[(532, 645), (560, 649), (600, 620), (640, 598), (676, 616), (680, 622)], [(614, 591), (634, 593), (650, 599), (668, 608)]]
F['erzo']['lg'] = 15


def lignes(T, L, l, c):
    for p in L: T.fuseau(p, l, c, .35, .35)


def expressions(cle):
    """-> {nom: image RGBA}, K, décalage"""
    b0, k, (ox, oy) = base(cle)
    if cle == 'darky': return darky(b0, k)
    f = F[cle]; p = round(max(1.9 * f['air'][2], 1.9 * f['cri_air'][4]) * k)          # place pour le nuage et les éclats
    b0 = cv2.copyMakeBorder(b0, 0, 0, p, p, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); ox += p / k
    l, tr = f['l'], f['trait']
    def toile(im): T = Toile(im, k); T.c.translate(ox, oy); return T
    dec = lambda P: [(p[0] + ox, p[1] + oy, *p[2:]) for p in P]
    vide = gomme(b0, k, [(dec(t[0]),) if isinstance(t, tuple) else dec(t) for t in f['gomme']], f['lg'])
    R = {}
    b = b0
    if 'repos' in f:
        T = toile(vide); T.fuseau(f['repos'], l * 1.25, tr, .3, .5); T.fuseau(f['tick'], l, tr, .3, .3); b = T.image()
    R['base'] = b
    lidc = f.get('lidc') or prend(b0, k, f['lid'][0] + ox, f['lid'][1] + oy)
    yeux = [dec(y) for y in f['yeux']]; cc = f.get('cilc', (14, 11, 18))
    def ferme(im, mode='cils'):
        T = toile(paupiere(im, k, yeux, lidc, f['bord'], f.get('iris', ()), f.get('retrace', ()), f.get('pousse', 0), (ox, oy), tr))
        if f.get('liner'):
            for p in f[mode]: T.fuseau([(x, y + f['lc'] * 1.1) for x, y in p], f['lc'], f['liner'], .3, .3)
        lignes(T, f[mode], f['lc'], cc)
        if mode == 'plis': lignes(T, f['rides'], f['lc'] * .5, cc)
        return T.image()
    def ouvre(d, im, dents=0):
        T = toile(machoire(im, k, d['m'], d['haut'], (ox, oy), f.get('nez')))
        bouche(T, d['haut'], d['bas'], l, tr, d.get('dents', 0), d.get('langue', .45), d.get('croc'), f.get('tick')); return T
    for n in ('petite', 'grande'): R[n] = ouvre(f[n], vide).image()
    cx, cy, rx, ry, a, m = f['rond']; T = toile(machoire(vide, k, m, [(cx - rx, cy - ry), (cx + rx, cy - ry)], (ox, oy), f.get('nez'))); ovale(T, cx, cy, rx, ry, l, tr, a); R['rond'] = T.image()
    R['clin'] = ferme(b)
    for n in ('petite', 'grande', 'rond'): R[n + '_c'] = ferme(R[n])
    crie = ferme(vide, 'plis')
    for i, n in enumerate(('cri1', 'cri2')):
        T = ouvre(f[n], crie); x, y, r, ang, u = f['cri_air']; eclats(T, x, y + i * u * .12, r * (1 + .25 * i), ang, l, u * (1 + .2 * i)); R[n] = T.image()
    for i in (0, 1):
        g = .8 + .35 * i; im = deforme(ferme(vide), k, [(a + ox, b_ + oy, c, d, e * g, h * g) for a, b_, c, d, e, h in f['joue']]); T = toile(im)
        x, y, rx, ry = f['souffle']; ovale(T, x, y, rx * (1 - .1 * i), ry * (1 - .1 * i), l * 1.15, tr, langue=0)
        s = f['sens']; T.fuseau([(x - s * rx * 2.0, y - ry * 1.5), (x - s * rx * 1.65, y), (x - s * rx * 2.0, y + ry * 1.5)], l * .9, tr, .2, .2)
        x, y, u, a = f['air']; souffle(T, x, y, s, u, l, a, i); R[f'souffle{i + 1}'] = T.image()
    return R, k, (ox, oy)


def darky(b0, k):
    """Darky : lunettes noires (pas d'yeux à fermer), bouche et menton sous la moustache, moustache qui bouge."""
    tr = (30, 12, 14); l = 1.5; peau, ombre = prend(b0, k, 360, 195), prend(b0, k, 384, 252, 1)
    nez = [(357, 214), (368, 219), (371, 230), (366, 241), (358, 251), (349, 256), (342, 253), (338, 244), (339, 233), (344, 221)]
    M = masque(courbe(nez), b0.shape, k)[..., None]
    lev = [(326, 247), (334, 242), (345, 240), (358, 240), (372, 242), (385, 247), (396, 256)]                      # bas de la moustache
    def moust(im, d, a=0):
        # la moustache se soulève quand il parle : les deux ailes montent, le centre reste sous le nez
        return deforme(im, k, [(305, 245, 46, 52, -a, -d), (425, 250, 50, 56, a, -d)])
    def visage(bas_y, large, d, a=0, dents=0, rond=False, front=0):
        im = moust(b0, d, a)
        if front: im = deforme(im, k, [(365, 196, 70, 34, 0, -front)])
        T = Toile(im, k); cx = 361; w = large
        ment = courbe([(cx - w - 4, 244), (cx - w - 1, bas_y - 8), (cx - w * .55, bas_y + 5), (cx, bas_y + 9), (cx + w * .6, bas_y + 6), (cx + w + 1, bas_y - 6), (cx + w + 5, 252)], ferme=False)
        haut = skia.Path(ment); haut.lineTo(cx + w + 5, 240); haut.lineTo(cx - w - 4, 238); haut.close()
        T.plein(haut, peau); T.clip(haut); om = courbe([(cx - w, bas_y + 3), (cx, bas_y + 5), (cx + w, bas_y + 2), (cx + w + 6, bas_y + 20), (cx - w - 6, bas_y + 20)]); T.plein(om, ombre); T.fin(); T.trait(ment, l, tr)
        if rond: ovale(T, cx + 2, (246 + bas_y) / 2, w * .5, (bas_y - 244) / 2, l, tr, langue=.4)
        else: bouche(T, [(cx - w + 2, 245), (345, 241), (372, 243), (cx + w - 1, 250)], [(cx + w * .8, bas_y - 5), (cx + w * .2, bas_y), (cx - w * .5, bas_y - 2), (cx - w + 1, bas_y - 9)], l, tr, dents, .4)
        o = T.image()
        # la moustache repasse devant la lèvre, puis le nez
        mm = masque(courbe([(300, 222), (330, 226), (372, 228), (420, 226), (420, 262), (400, 262), (388, 249), (374, 243.5), (358, 241.5), (345, 241.5), (334, 244), (326, 250), (318, 262), (300, 262)]), b0.shape, k)[..., None]
        o = np.where(mm > .5, im, o); src = im.astype(np.float32)
        return np.round(o * (1 - M) + b0 * M).astype(np.uint8)
    R = {'base': b0, 'petite': visage(262, 22, 2.5, .5), 'grande': visage(272, 26, 5, 1.5), 'rond': visage(268, 20, 4, -1.5, rond=True)}
    R['clin'] = b0
    for n in ('petite', 'grande', 'rond'): R[n + '_c'] = R[n]
    for i, n in enumerate(('cri1', 'cri2')):
        T = Toile(visage((284, 298)[i], (30, 34)[i], (10, 15)[i], (4, 7)[i], dents=7, front=(3, 5)[i]), k); eclats(T, 292, 262 + i * 4, 22 + i * 6, [(200, 1), (172, 1.25), (144, 1)], l, 40 + 8 * i); R[n] = T.image()
    for i in (0, 1):
        im = moust(b0, 7 + 4 * i, 5 + 4 * i); T = Toile(im, k); q = courbe([(336, 246), (338, 262), (350, 270), (366, 270), (380, 264), (388, 250), (372, 243), (350, 241)]); T.plein(q, peau); T.trait(q, l, tr)
        ovale(T, 348, 260, 5.4, 5, l, tr, langue=0); o = T.image(); mm = masque(courbe([(300, 222), (330, 226), (372, 228), (420, 226), (420, 262), (400, 262), (388, 251), (374, 246), (358, 244), (345, 243), (334, 246), (326, 250), (318, 262), (300, 262)]), b0.shape, k)[..., None]
        o = np.where(mm > .5, im, o); o = np.round(o * (1 - M) + b0 * M).astype(np.uint8); T = Toile(o, k); souffle(T, 334, 264, -1, 78, l, 8, i); R[f'souffle{i + 1}'] = T.image()
    return R, k, (0, 0)


ORDRE = ['base', 'petite', 'grande', 'rond', 'clin', 'cri1', 'cri2', 'souffle1', 'souffle2']


def planche(cle, fichier, boite, H=420, noms=ORDRE, par=5):
    R, k, (ox, oy) = expressions(cle); x0, y0, x1, y1 = [round(v * k) for v in (boite[0] + ox, boite[1] + oy, boite[2] + ox, boite[3] + oy)]
    v = []
    for n in noms:
        i = sur_fond(R[n], (96, 150, 110)); h, w = i.shape[:2]; i = i[max(y0, 0):min(y1, h), max(x0, 0):min(x1, w)]; i = cv2.resize(i, (round(i.shape[1] * H / i.shape[0]), H), interpolation=cv2.INTER_AREA)
        cv2.putText(i, n, (8, 24), 0, .7, (0, 0, 0), 4); cv2.putText(i, n, (8, 24), 0, .7, (255, 255, 0), 1); v.append(i)
    while len(v) % par: v.append(np.zeros_like(v[0]))
    ecrit(fichier, np.vstack([np.hstack(v[i:i + par]) for i in range(0, len(v), par)])); return R


BOITES = dict(evan=(420, 200, 830, 520), ink=(120, 290, 490, 600), luna=(40, 190, 310, 400), sasaki=(90, 120, 330, 330), ashura=(0, 230, 660, 800), chauvesouris=(440, 430, 1160, 920), rose=(440, 320, 1081, 860), hanane=(200, 190, 480, 430), erzo=(40, 200, 1060, 940), darky=(180, 130, 560, 400))
if __name__ == '__main__':
    import sys
    for c in sys.argv[2:]: planche(c, f'{sys.argv[1]}/exp_{c}.png', BOITES[c])
