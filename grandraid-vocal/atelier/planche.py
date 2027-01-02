"""Planche de six expressions (2 rangées : yeux ouverts / fermés ; 3 colonnes : bouche fermée / parle / grande ouverte)
-> cases agrandies ×3, nettes, et découpées proprement (contour noir net, fond retiré)."""
import os, numpy as np, cv2
ICI = os.path.dirname(os.path.abspath(__file__)); K, KK = 3, 6                 # taille finale, taille de travail

def net(i):
    """Agrandit sans flou : chaque pixel rejoint la couleur franche la plus proche, puis on adoucit d'un cheveu."""
    g = cv2.bilateralFilter(i, 5, 14, 3); g = cv2.resize(g, None, fx=KK, fy=KK, interpolation=cv2.INTER_CUBIC); e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    for _ in range(2): g = cv2.GaussianBlur(g, (0, 0), 1.6); a, b = cv2.dilate(g, e), cv2.erode(g, e); g = np.where(a.astype(int) - g < g.astype(int) - b, a, b).astype(np.uint8); g = cv2.medianBlur(g, 5)
    return g
def petit(i): return cv2.resize(i, None, fx=K / KK, fy=K / KK, interpolation=cv2.INTER_AREA)
def poly(h, l, P, k=KK): m = np.zeros((h, l), np.uint8); cv2.fillPoly(m, [np.round(np.array(P, float) * k).astype(np.int32)], 255, cv2.LINE_AA); return m

class Planche:
    def __init__(s, cle):
        im = cv2.cvtColor(cv2.imread(f'{ICI}/../planches/{cle}.png'), cv2.COLOR_BGR2RGB); H, L = im.shape[0] // 2, im.shape[1] // 3; s.h, s.l = H, L
        s.c = [[im[H * r:H * r + H, L * k:L * k + L] for k in range(3)] for r in range(2)]; s.g = {}
    def case(s, r, k):
        if (r, k) not in s.g: s.g[r, k] = net(s.c[r][k])
        return s.g[r, k]
    def decoupe(s, r, k, dehors, zone, noir=62, garde=(), trait=3.9, encre=()):
        """Retire tout ce qui touche les graines `dehors` (fond, morceaux voisins) sans passer le contour noir ; garde l'intérieur de `zone`."""
        g = s.case(r, k); h, l = g.shape[:2]; clair = (g.max(2) > noir).astype(np.uint8); clair = cv2.erode(clair, np.ones((3, 3), np.uint8)); _, lab = cv2.connectedComponents(clair, connectivity=4)
        ids = {int(lab[int(y * KK), int(x * KK)]) for x, y in dehors} - {0}; ids -= {int(lab[int(y * KK), int(x * KK)]) for x, y in garde}; m = np.isin(lab, list(ids)).astype(np.uint8) * 255; m = cv2.dilate(m, np.ones((3, 3), np.uint8)); m = 255 - cv2.GaussianBlur(m, (0, 0), 1.5); m = np.where(m > 127, 255, 0).astype(np.uint8)
        m = np.minimum(m, poly(h, l, zone)); n, lab, st, _ = cv2.connectedComponentsWithStats((m > 127).astype(np.uint8)); m[lab != 1 + np.argmax(st[1:, 4])] = 0
        # contour d'épaisseur régulière : on rabote les bavures du fond restées collées à l'encre
        plein = ((m > 127) & (g.max(2) > noir)).astype(np.uint8); plein = cv2.morphologyEx(plein, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); loin = cv2.distanceTransform(1 - plein, cv2.DIST_L2, 5); 
        libre = np.zeros_like(m)
        for q in encre: libre = np.maximum(libre, poly(h, l, q))             # taches noires voulues (nez)
        m[(loin > trait * KK) & (libre < 128)] = 0
        m = np.where(cv2.GaussianBlur(m, (0, 0), 4.) > 127, 255, 0).astype(np.uint8)
        # le bord est de l'encre pure : aucune trace du fond
        g = g.copy(); d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 3); gris = (np.ptp(g.astype(int), axis=2) < 40) & (d < 9) & (g.max(2) < 170) | (d < 4); g[gris] = (8, 8, 14); g[m < 128] = (8, 8, 14)
        return np.dstack([petit(g), petit(m)])
