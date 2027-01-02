"""Découpe un perso en morceaux qui se superposent, et redessine ce que chaque morceau cachait.

On repasse sur l'image fournie : chaque pixel visible reste le sien. Le contour que je donne pour un morceau est
approximatif ; il est ensuite collé sur le milieu du trait noir le plus proche (ligne de partage des eaux)."""
import sys, os
import numpy as np, cv2
from scipy import ndimage as ndi
from skimage.segmentation import watershed
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dessins'))
from outils import courbe, Toile, masque

def poly(forme, pts, lisse=True):
    return masque(courbe(pts) if lisse else courbe([(x, y, 1) for x, y, *_ in pts]), (*forme[:2], 4), 1)

class Decoupe:
    def __init__(s, img): s.reste = img.copy(); s.orig = img.copy(); s.mor = {}
    def morceau(s, nom, pts, jeu=7, trait=5, noir=52, sec=(), lisse=False):
        """Sort un morceau. `jeu` : marge (px) autour de mon contour où le vrai trait est cherché ; `trait` : épaisseur de trait emportée ;
        `sec` : zones où mon contour est suivi tel quel (pas de trait à cet endroit)."""
        R = s.reste; m = poly(R.shape, pts, lisse) > .5; al = R[..., 3] > 8; lum = R[..., :3].astype(np.float32) @ np.float32([.3, .5, .2])
        el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * jeu + 1,) * 2)
        dedans = cv2.erode(m.astype(np.uint8), el, borderValue=0) > 0; dehors = cv2.dilate(m.astype(np.uint8), el) == 0
        mar = np.zeros(m.shape, np.int32); mar[dedans] = 1; mar[dehors] = 2; mar[~al] = 2 * (mar[~al] > 0) * (~m[~al]) + 1 * m[~al] * 1
        topo = 255 - cv2.GaussianBlur(lum, (0, 0), 1.1); topo[~al] = 255
        F = watershed(topo, mar) == 1
        for p in sec: z = poly(R.shape, p, False) > .5; F[z] = m[z]
        # le morceau de devant garde son trait noir en entier
        pres = (ndi.distance_transform_edt(~F) <= trait) & (lum < noir) & al
        lab, _ = ndi.label(pres | F); F = np.isin(lab, np.unique(lab[F])) & (F | pres)
        F = ndi.binary_opening(F & al, np.ones((3, 3))) | (F & cv2.dilate(ndi.binary_opening(F & al, iterations=3).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
        lab, n = ndi.label(F); t = np.bincount(lab.ravel()); F &= (t[lab] > 400); F = ndi.binary_fill_holes(F) & al
        a = np.clip((cv2.GaussianBlur(F.astype(np.float32), (0, 0), 1.0) - .5) * 1.8 + .5, 0, 1)
        a = np.where(cv2.dilate(F.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, a, 0)
        bord = ndi.distance_transform_edt(al) < 3; a = np.where(bord & F, 1, a)   # au bord de l'image, l'alpha d'origine suffit
        o = R.copy(); o[..., 3] = np.round(R[..., 3] * a); s.mor[nom] = o; s.trou = F
        return F
    def enleve(s, F, large=3):
        """Retire ces pixels de ce qui reste (le trait du morceau de devant part avec lui)."""
        D = cv2.dilate(F.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * large + 1,) * 2)) > 0
        s.reste[D] = 0; s.D = D; return D
    def comble(s, img, D, pts, traits=(), ep=3.2, c=(12, 10, 16), source=None, noir=42, lisse=True, flou=2.2, bord=True, seul=False):
        """Redessine la partie cachée : la couleur voisine se prolonge dans `pts`, puis je repasse les traits."""
        al = img[..., 3] > 200; lum = img[..., :3].astype(np.float32) @ np.float32([.3, .5, .2])
        bon = al & ~D & (lum > noir)
        if source is not None: bon &= poly(img.shape, source, False) > .5
        else: bon &= cv2.erode((al & ~D).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        Z = poly(img.shape, pts, lisse); cible = (Z > .02) & (D if seul else D | (img[..., 3] < 250))
        # seulement les pixels de bord utiles : la couleur la plus proche
        _, (iy, ix) = ndi.distance_transform_edt(~bon, return_indices=True)
        col = img[iy, ix, :3].astype(np.float32)
        w = cible.astype(np.float32); f = cv2.GaussianBlur(col, (0, 0), flou)
        o = img.astype(np.float32); a0 = o[..., 3:] / 255; z = (Z * cible)[..., None]
        pm = o[..., :3] * a0 + f * z * (1 - a0); a = a0 + z * (1 - a0)
        o[..., :3] = np.where(a > 1e-3, pm / np.maximum(a, 1e-3), 0); o[..., 3:] = a * 255
        o = np.clip(np.round(o), 0, 255).astype(np.uint8)
        if bord:                                                                   # le trait suit le bord de la partie redessinée, jamais par-dessus le dessin d'origine
            T = Toile(np.zeros_like(o), 1); T.trait(courbe(pts) if lisse else courbe([(x, y, 1) for x, y, *_ in pts]), ep * 2, c); t = T.buf[..., 3:].astype(np.float32) / 255 * (Z * cible)[..., None]
            o[..., :3] = np.round(o[..., :3] * (1 - t) + np.float32(c) * t).astype(np.uint8)
        T = Toile(o, 1)
        for t in traits:
            e = ep
            if isinstance(t, tuple): e, t = t
            T.trait(courbe(t, ferme=False), e, c)
        return T.image()

def sur(img, fond=(150, 140, 120)):
    a = img[..., 3:].astype(np.float32) / 255; return np.round(img[..., 2::-1] * a + np.float32(fond) * (1 - a)).astype(np.uint8)

def planche(mor, f, ech=.5):
    """Montre tous les morceaux séparés (fond uni) pour contrôle."""
    V = [cv2.putText(cv2.resize(sur(i), None, fx=ech, fy=ech, interpolation=cv2.INTER_AREA), n, (8, 22), 0, .7, (0, 255, 255), 2) for n, i in mor.items()]
    while len(V) % 4: V.append(np.zeros_like(V[0]))
    cv2.imwrite(f, np.vstack([np.hstack(V[i:i + 4]) for i in range(0, len(V), 4)]))
