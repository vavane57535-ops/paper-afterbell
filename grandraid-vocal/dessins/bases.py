"""Les dix persos détourés, au repos, à partir des images fournies. `base(cle)` -> (image RGBA, K, (ox, oy)).
K = agrandissement ; (ox, oy) = décalage ajouté (px d'origine) quand la toile est prolongée."""
from outils import *

NOIR = (10, 9, 14)


def lisse_masque(m, k, s=1.1):
    """Masque binaire (px d'origine) -> masque lissé à l'échelle k."""
    u = cv2.resize(m.astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    u = cv2.GaussianBlur(u, (0, 0), s * k)
    return np.clip((u - 0.5) * 2.2 * k + 0.5, 0, 1)


def pose_contour(rgb, m, k, ep=1.6, c=NOIR):
    """Remplace le bord par un trait noir régulier : intérieur = image, anneau = trait."""
    d = (m > 0.5).astype(np.uint8)
    dehors = cv2.distanceTransform(1 - d, cv2.DIST_L2, 5) - cv2.distanceTransform(d, cv2.DIST_L2, 5)
    a = np.clip(ep * k - dehors + 0.5, 0, 1)
    dedans = np.clip(-dehors + 0.5 - 0.3 * k, 0, 1)[..., None]
    o = rgb.astype(np.float32) * dedans + np.array(c, np.float32) * (1 - dedans)
    return np.dstack([o, a * 255]).clip(0, 255).astype(np.uint8)


def plein_poly(forme, pts):
    m = np.zeros(forme, np.uint8); cv2.fillPoly(m, [np.round(np.array(pts)).astype(np.int32)], 1); return m


def evan():
    k = 1.15; im = lire('evan'); V = lambda P: [(x / 2 + 140, y / 2 + 50) for x, y in P]
    f = cv2.bilateralFilter(im, 7, 25, 5).astype(int); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    m = (((b > r + 10) & (b > 42)) | ((g > .6 * r) & (g > 68) & (r > 75))).astype(np.uint8); m[:60] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, l, s, _ = cv2.connectedComponentsWithStats(m); m = (l == 1).astype(np.uint8)
    m[850:] = 0
    # trous à reboucher (yeux, nez, ombres) mais pas les vrais vides entre bras et corps
    inv = (1 - m).astype(np.uint8); n, l, s, c = cv2.connectedComponentsWithStats(inv, connectivity=4)
    vides = [V([(615, 985)])[0], V([(700, 1000)])[0], V([(940, 1010)])[0]]
    gard = {l[int(y), int(x)] for x, y in vides}
    for i in range(1, n):
        if i != l[0, 0] and i not in gard: m[l == i] = 1
    m |= plein_poly(m.shape, V([(930, 642), (985, 638), (1010, 630), (1034, 638), (1018, 660), (1000, 690), (930, 680)]))
    # chaussures : la partie visible vient de l'image, la semelle cachée par la branche est redessinée
    g_ = [(412, 1612), (440, 1560), (490, 1528), (600, 1505), (760, 1560), (776, 1640), (770, 1668), (700, 1690), (560, 1694), (440, 1672)]
    d_ = [(940, 1605), (948, 1560), (960, 1530), (1100, 1490), (1262, 1520), (1300, 1540), (1395, 1620), (1470, 1680), (1527, 1752),
          (1530, 1782), (1480, 1806), (1330, 1792), (1100, 1744), (935, 1700), (914, 1664)]
    m |= plein_poly(m.shape, V(g_)); m |= plein_poly(m.shape, V(d_))
    M = lisse_masque(m, k)
    u = nettoie(im, k, 4, .9)
    T = Toile(np.dstack([u, np.full(u.shape[:2], 255, np.uint8)]), k)
    P = lambda P_, **q: courbe([(x / 2 + 140, y / 2 + 50, *w) for x, y, *w in P_], **q)
    sem, clair, omb = (88, 97, 84), (176, 163, 140), (120, 108, 96)
    # semelle gauche
    T.plein(P([(405, 1613), (470, 1606), (620, 1618), (700, 1632), (790, 1640), (790, 1710), (560, 1715), (400, 1690)]), sem)
    T.plein(P([(405, 1640), (560, 1660), (700, 1662), (790, 1644), (790, 1720), (560, 1720), (400, 1700)]), clair)
    T.plein(P([(405, 1662), (560, 1682), (700, 1682), (790, 1660), (790, 1720), (560, 1720), (400, 1700)]), omb)
    T.trait(P([(408, 1640), (560, 1660), (700, 1662), (778, 1644)], ferme=False), 1.3, NOIR)
    # semelle droite
    T.plein(P([(905, 1652), (1000, 1664), (1110, 1686), (1300, 1716), (1420, 1728), (1535, 1748), (1540, 1820), (1300, 1820), (905, 1730)]), (128, 32, 32))
    T.plein(P([(905, 1655), (1000, 1668), (1100, 1690), (1300, 1735), (1440, 1762), (1540, 1752), (1540, 1820), (1300, 1820), (905, 1730)]), clair)
    T.plein(P([(905, 1680), (1000, 1696), (1100, 1716), (1300, 1760), (1440, 1784), (1540, 1770), (1540, 1830), (1300, 1830), (905, 1740)]), omb)
    T.trait(P([(918, 1657), (1000, 1668), (1100, 1690), (1300, 1735), (1440, 1762), (1528, 1753)], ferme=False), 1.3, NOIR)
    u = T.image()[..., :3]
    # un peu de lumière : l'image d'origine est une scène de nuit
    x = u.astype(np.float32) / 255; x = np.clip(x * 1.16, 0, 1) ** 0.93
    gris = x.mean(2, keepdims=True); x = np.clip(gris + (x - gris) * 1.06, 0, 1)
    return pose_contour(x * 255, M, k, 1.5), k, (0, 0)


def erzo():
    k = 1.0; im = lire('erzo'); oy = 122; W = im.shape[1]; H = 720 + oy + 200
    # poussières et rayures de la pellicule
    med = cv2.medianBlur(im, 7); ecart = np.abs(im.astype(int) - med.astype(int)).max(2)
    sale = ((ecart > 12) & (cv2.medianBlur(im, 15).max(2) < 150)).astype(np.uint8)
    net = im.copy(); net[sale > 0] = med[sale > 0]
    u = nettoie(net, 1, 7, .8)
    t = np.zeros((H, W, 3), np.uint8); t[:] = (41, 34, 41); t[:oy] = (90, 40, 51); t[oy:oy + 720] = u
    # silhouette mesurée ligne par ligne sur l'image
    f = cv2.medianBlur(im, 9).astype(int); fond = (f[..., 2] > f[..., 0] + 10) & (f[..., 0] < 48) & (f[..., 2] > 44)
    g = np.array([np.argmax(~fond[y]) for y in range(720)], np.float32); d = np.array([W - 1 - np.argmax(~fond[y, ::-1]) for y in range(720)], np.float32)
    d[:24] = np.interp(np.arange(24), [0, 24], [856, 881]); g[:24] = np.interp(np.arange(24), [0, 24], [265, 238])
    lis_ = lambda v: cv2.GaussianBlur(cv2.medianBlur(v[None], 5), (0, 0), 3, borderType=cv2.BORDER_REPLICATE)[0]
    g, d = lis_(g), lis_(d)
    plein = lambda z: np.dstack([z, np.full((H, W), 255, np.uint8)])
    T = Toile(plein(t), k); T.c.translate(0, oy); P = courbe
    corps, lis, nuit, blanc = (90, 40, 51), (202, 50, 87), (41, 34, 41), (220, 224, 238)
    # haut du crâne (coupé sur l'image) : même pente que les bords visibles
    dome = skia.Path(); dome.moveTo(244, 20); dome.lineTo(264, 2); dome.cubicTo(427, -141, 698, -141, 856, 2); dome.lineTo(877, 20); dome.close()
    ded = skia.Path(); ded.moveTo(278, 20); ded.lineTo(312, 2); ded.cubicTo(505, -98, 676, -100, 810, 2); ded.lineTo(834, 20); ded.close()
    T.clip(skia.Path.Rect(skia.Rect(0, -oy, W, 20))); T.plein(dome, lis); T.plein(ded, corps); T.fin()
    # buste prolongé : chaque couleur repart de là où l'image s'arrête
    Y = 696; T.clip(skia.Path.Rect(skia.Rect(0, Y, W, H)))
    T.plein(skia.Path.Rect(skia.Rect(0, Y, W, H)), nuit)
    tronc = [(253, 696), (243, 716), (226, 760), (212, 810), (206, 862), (226, 884), (360, 904), (530, 910), (700, 904), (812, 884), (832, 862), (824, 810), (806, 760), (800, 716), (799, 696)]
    T.plein(P(tronc), corps)
    T.plein(P([(252, 696), (243, 716), (226, 760), (212, 810), (206, 862), (222, 882), (222, 830), (236, 766), (255, 716), (263, 696)]), lis)
    T.plein(P([(390, 690, 1), (402, 704), (420, 716), (452, 734), (530, 746), (596, 732), (620, 716), (645, 704), (664, 690, 1)]), nuit)   # ombre sous le menton
    T.fuseau([(311, 690), (311, 716), (318, 770), (314, 830), (318, 893)], 4, NOIR, 1, .5); T.fuseau([(317, 696), (318, 716), (325, 770), (321, 826)], 5, lis, .8, .1)
    T.fuseau([(734, 690), (732, 716), (726, 770), (730, 830), (726, 893)], 4, NOIR, 1, .5); T.fuseau([(727, 690), (726, 716), (720, 770), (722, 826)], 5, lis, 1, .1)
    cr = P([(382, 690, 1), (385, 716), (394, 756), (430, 806), (486, 832), (531, 838), (578, 832), (632, 804), (666, 756), (675, 716), (677, 690, 1), (658, 716, 1), (636, 750), (594, 778), (531, 790), (466, 778), (424, 750), (398, 716, 1)])
    T.plein(cr, blanc); T.trait(cr, 2.4, NOIR)
    # mèches : extérieure puis intérieure, de chaque côté
    def meche(contour, bandes):
        q = P(contour); T.plein(q, nuit); T.clip(q)
        for pts, c in bandes: T.plein(P(pts), c)
        T.fin(); T.trait(P(contour, ferme=False), 2.4, NOIR)
    meche([(68, 690), (69, 716), (76, 762), (92, 796), (104, 804), (118, 786), (128, 744), (129, 716), (126, 690)], [([(60, 690), (60, 770), (100, 812), (104, 800), (90, 766), (81, 716), (79, 690)], lis)])
    meche([(1023, 690), (1023, 716), (1019, 764), (1000, 812), (982, 826), (956, 808), (930, 764), (920, 716), (920, 690)],
          [([(948, 690), (948, 716), (954, 770), (984, 822), (1002, 800), (1012, 716), (1012, 690)], corps), ([(998, 690), (998, 716), (994, 764), (976, 828), (1030, 830), (1030, 716), (1030, 690)], lis)])
    meche([(127, 690), (129, 716), (136, 766), (160, 818), (182, 834), (206, 818), (228, 766), (236, 716), (236, 690)],
          [([(140, 690), (142, 716), (150, 770), (182, 838), (198, 800), (194, 716), (193, 690)], corps), ([(120, 690), (122, 716), (126, 770), (176, 842), (184, 830), (160, 776), (148, 716), (144, 690)], lis)])
    meche([(919, 690), (918, 716), (910, 770), (884, 826), (860, 842), (836, 822), (810, 770), (800, 716), (799, 690)],
          [([(841, 690), (842, 716), (848, 780), (864, 838), (884, 800), (880, 716), (883, 690)], corps), ([(896, 690), (893, 716), (884, 776), (856, 844), (870, 850), (935, 800), (930, 716), (930, 690)], lis)])
    T.fin()
    dess = T.image()[..., :3].astype(np.float32)
    # fondu de quelques lignes entre l'image et le prolongement
    yy = np.arange(H) - oy; f = np.maximum(np.clip((16 - yy) / 14, 0, 1), np.clip((yy - 700) / 17, 0, 1))[:, None, None]
    u = t.astype(np.float32) * (1 - f) + cv2.GaussianBlur(dess, (0, 0), .7) * f
    M = masque(P([(x, y + oy) for x, y in tronc]), (H, W), 1)
    cote = skia.Path(); cote.moveTo(float(g[0]), oy)
    for y in range(0, 720, 4): cote.lineTo(float(g[y]), y + oy)
    for x, y in [(69, 716), (75, 760), (92, 796), (104, 804), (118, 786), (128, 750), (136, 766), (160, 818), (182, 834), (206, 818), (230, 766), (400, 800), (660, 800), (810, 770), (836, 822), (860, 842), (884, 826),
                 (910, 770), (924, 750), (930, 764), (956, 808), (982, 826), (1000, 812), (1019, 764), (1023, 716)]: cote.lineTo(x, y + oy)
    for y in range(719, -1, -4): cote.lineTo(float(d[y]), y + oy)
    cote.cubicTo(698, -141 + oy, 427, -141 + oy, float(g[0]), oy); cote.close()
    M = np.maximum(M, masque(cote, (H, W), 1))
    x = u.astype(np.float32) / 255; x = np.clip(x * 1.14, 0, 1) ** 0.95
    return pose_contour(x * 255, M, k, 1.2), k, (0, oy)


def darky():
    k = 1.7; im = lire('darky'); h, w = im.shape[:2]; s = 2.5
    corps = [(330, 652), (385, 660), (450, 700), (500, 745), (520, 745), (560, 700), (592, 655), (604, 620), (604, 590), (650, 545), (700, 527), (748, 533), (768, 540), (752, 519), (800, 540), (790, 520), (797, 503),
             (806, 480), (814, 458), (808, 440), (808, 424), (822, 404), (826, 394), (850, 391), (880, 404), (950, 402), (966, 402), (984, 388), (1014, 391), (1024, 408), (1030, 440), (1052, 465), (1066, 494),
             (1150, 486), (1240, 480), (1284, 488), (1306, 512), (1322, 560), (1334, 640), (1334, 672), (1348, 712), (1374, 792), (1440, 812), (1492, 862), (1526, 930), (1546, 992), (1546, 1050), (330, 1050)]
    m = plein_poly((h, w), [(x / s, y / s) for x, y in corps])
    band = cv2.dilate(m, np.ones((7, 7), np.uint8)) - cv2.erode(m, np.ones((7, 7), np.uint8))
    gc = np.where(m > 0, cv2.GC_FGD, cv2.GC_BGD).astype(np.uint8); gc[band > 0] = np.where(m[band > 0] > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD)
    cv2.grabCut(cv2.cvtColor(im, cv2.COLOR_RGB2BGR), gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    m2 = ((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)).astype(np.uint8)
    u = nettoie(im, k, 3, 1.0)
    T = Toile(np.dstack([u, np.full(u.shape[:2], 255, np.uint8)]), k)
    P = lambda P_, **q: courbe([(x / s, y / s, *z) for x, y, *z in P_], **q)
    # verrière : on remplace les immeubles vus à travers par un verre uni
    verre = P([(14, 950, 1), (24, 862), (70, 778), (150, 708), (240, 666), (330, 652, 1), (352, 664), (420, 712), (480, 776), (520, 838), (544, 884, 1), (400, 893), (200, 915)])
    T.clip(verre)
    garde = P([(392, 900), (410, 868), (440, 836), (500, 800), (560, 800), (600, 900)])
    fd = skia.Path.Rect(skia.Rect(0, 0, w, h)); fd.addPath(garde); fd.setFillType(skia.PathFillType.kEvenOdd)
    T.plein(fd, (140, 140, 204))
    T.plein(P([(14, 950), (30, 862), (76, 778), (156, 708), (246, 668), (300, 660), (200, 716), (120, 790), (70, 880), (56, 960)]), (168, 172, 226))
    T.plein(P([(84, 858, 1), (150, 770), (236, 704), (318, 694, 1), (240, 740), (160, 806), (100, 862)]), (214, 240, 250))
    T.fin()
    T.trait(P([(14, 950, 1), (24, 862), (70, 778), (150, 708), (240, 666), (330, 652, 1)], ferme=False), 1.4, NOIR)
    T.trait(P([(56, 940), (74, 880), (118, 796), (190, 724), (262, 684)], ferme=False), .7, (70, 70, 130))
    u = T.image()[..., :3]
    M = lisse_masque(m2, k, .8)
    M = np.maximum(M, masque(verre, M.shape, k))
    coque = P([(6, 952, 1), (150, 915), (400, 891), (620, 881), (850, 885), (1100, 905), (1380, 953), (1594, 1004, 1), (1560, 1070), (1440, 1130), (1200, 1176), (900, 1192), (600, 1186), (330, 1150), (120, 1084), (30, 1016)])
    C = masque(coque, M.shape, k); bas = np.zeros_like(M); yy = np.arange(M.shape[0]) / k * s
    M = np.where((yy[:, None] > 1000), C, np.maximum(M, C))
    # rien ne dépasse sous la ligne haute de la coque, hors coque
    X = np.arange(M.shape[1]) / k * s; ligne = np.interp(X, [0, 150, 400, 620, 850, 1100, 1380, 1600], [952, 915, 891, 881, 885, 905, 953, 1006])
    M = np.where(yy[:, None] > ligne[None] + 4, C, M)
    return pose_contour(u.astype(np.float32), M, k, .9), k, (0, 0)


BLANCS = {  # clé : (K, débruitage, trous de fond à vider)
    'ink': (1.0, 3, [(350, 700), (406, 604), (368, 608), (394, 662), (390, 614), (431, 607)]),
    'luna': (1.45, 6, [(219, 357), (135, 417), (127, 446), (119, 469), (182, 486), (170, 500), (220, 479)]),
    'ashura': (.55, 0, [(237, 815), (473, 950), (507, 1072), (423, 1213)]),
    'hanane': (1.35, 4, [(350, 491)]),
    'chauvesouris': (.52, 0, [(455, 1078), (71, 969)]),
    'rose': (.52, 0, [(891, 329), (555, 1318)]),
    'sasaki': (1.6, 5, [(322, 297), (181, 331), (206, 276)]),
}


def base(cle):
    if cle in BLANCS:
        k, h, t = BLANCS[cle]; im = lire(cle)
        if cle in ('ashura', 'chauvesouris', 'rose'):
            im = cv2.copyMakeBorder(im, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=(255, 255, 255)); t = [(x + 20, y + 20) for x, y in t]
        n = nettoie(im, k, h); d = detoure_blanc(n, k, t, seuil=225 if cle == 'luna' else 232)
        # miettes isolées
        nb, l, s, _ = cv2.connectedComponentsWithStats((d[..., 3] > 10).astype(np.uint8))
        g = 1 + s[1:, 4].argmax(); d[(l != g)] = 0
        return d, k, (20, 20) if im.shape != lire(cle).shape else (0, 0)
    return {'evan': evan, 'erzo': erzo, 'darky': darky}[cle]()


if __name__ == '__main__':
    import sys
    S = sys.argv[1]
    for c in sys.argv[2:] or ['evan', 'erzo', 'ink', 'luna', 'ashura', 'darky', 'hanane', 'sasaki', 'chauvesouris', 'rose']:
        b, k, o = base(c); x0, y0, x1, y1 = recadre(b); ecrit(f'{S}/base_{c}.png', sur_fond(b[y0:y1, x0:x1], (96, 150, 110))); print(c, b.shape, (x1 - x0, y1 - y0))
