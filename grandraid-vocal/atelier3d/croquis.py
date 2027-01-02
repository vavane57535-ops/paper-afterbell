"""Aperçu instantané (sans Blender) pour juger les mouvements : triangles triés et remplis à plat."""
import sys, os, numpy as np, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from joue3d import *
class Croquis:
    def __init__(s, cle, h=300):
        s.j = Jeu(cle); c = s.j.c; s.H = h; s.L = int(h * .96); D = f'{ICI}/../modeles/{cle}/'; col = np.zeros((len(c.tri), 3)); u = c.uv.mean(1) % 1
        for m, f in enumerate(('gants.png', 'chaussures.png', 'corps.jpg', 'yeux.jpg')): i = cv2.imread(D + f); k = c.mat == m; col[k] = i[((1 - u[k, 1]) * (i.shape[0] - 1)).astype(int), (u[k, 0] * (i.shape[1] - 1)).astype(int)]
        col[c.mat == 0] = 225; s.col = np.clip(col * 1.15, 0, 255)
    def vue(s, nom, i, y=0, b=0, t=''):
        W = s.j.image(nom, i, y, b)[0]; c = s.j.c; d = 14.; yc = W[:, 1] + d; e = s.H / 4.42 * d / yc; X = np.stack([s.L / 2 + (W[:, 0] - .10) * e, s.H / 2 - (W[:, 2] + 1.07 - .125 * W[:, 1]) * e], 1); V = W[c.tri]; n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; k = np.where(n[:, 1] < .05)[0]; k = k[np.argsort(-V[k, :, 1].mean(1))]; l = np.clip(.45 + .6 * (n[k] @ unit((-.45, -.75, .6))), .3, 1.1); I = np.full((s.H, s.L, 3), (92, 74, 66), np.uint8); Q = np.round(X[c.tri[k]] * 8).astype(np.int32); C = (s.col[k] * l[:, None]).clip(0, 255)
        for q, g in zip(Q, C.tolist()): cv2.fillConvexPoly(I, q, g, 8, 3)
        cv2.putText(I, t or f'{nom} {i}', (4, 14), 0, .42, (255, 255, 255), 1, 16); return I
if __name__ == '__main__':
    cle, sortie, col, *L = sys.argv[1:]; c = Croquis(cle); R = []
    for x in L:
        n, a, b, p = (x.split(':') + ['0', '999', '4'][len(x.split(':')) - 1:])[:4]; R += [c.vue(n, i, 0, 0 if n in ('repos', 'tourne') else (0, 1, 2, 1)[(i // 4) % 4]) for i in range(int(a), min(int(b), len(c.j.S[n]['pen'])), int(p))]
    col = int(col); R += [R[0] * 0] * (-len(R) % col); cv2.imwrite(sortie, np.vstack([np.hstack(R[j:j + col]) for j in range(0, len(R), col)]))
