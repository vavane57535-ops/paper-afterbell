"""Aperçu instantané (sans Blender) d'un perso articulé : croquis_os.py CLE SORTIE.png COLONNES scene:debut:fin:pas …"""
import sys, os, numpy as np, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from joue_os import *
COUL = dict(ink={1: (60, 60, 60), 3: (235, 235, 235), 4: (225, 225, 225)}, luna={1: (150, 60, 90), 2: (210, 205, 205), 3: (220, 110, 150), 4: (150, 190, 230), 5: (235, 230, 230), 6: (20, 20, 20), 7: (70, 60, 200), 8: (250, 250, 250), 9: (40, 20, 190), 10: (240, 240, 240), 11: (40, 190, 240), 12: (70, 40, 200), 13: (230, 230, 230), 14: (90, 90, 90), 16: (245, 245, 245), 26: (20, 20, 20), 30: (200, 90, 130)}, erzo={3: (240, 240, 240)}); TEX = dict(ink={0: 'corps.png', 12: 'corps.png', 1: 'tenue.png', 2: 'yeux.png', 11: 'tenue.png'}, luna={15: 'yeux.png'}, erzo={0: 'corps.png', 1: 'corps.png', 2: 'corps.png', 7: 'corps.png', 8: 'corps.png', 4: 'yeux.png', 5: 'chaussures.png', 6: 'semelles.png'})
class Croquis:
    def __init__(s, cle, h=300):
        s.j = JeuOs(cle); c = s.j.c; s.H = h; s.L = int(h * .96); s.im = {k: cv2.imread(f'{ICI}/../modeles/{cle}/{f}') for k, f in TEX[cle].items()}; s.C = COUL[cle]
    def coul(s, uv):
        c = s.j.c; col = np.full((len(c.tri), 3), 200.); u = uv.mean(1) % 1
        for m, v in s.C.items(): col[c.mat == m] = v
        for m, i in s.im.items(): k = c.mat == m; col[k] = i[((1 - u[k, 1]) * (i.shape[0] - 1)).astype(int), (u[k, 0] * (i.shape[1] - 1)).astype(int), :3]
        return np.clip(col * 1.15, 0, 255)
    def vue(s, nom, i, y=0, b=0, t=''):
        W, p, D, bo = s.j.image(nom, i, y, b); K = s.j.K; c = s.j.c; d = 14.; R = K.regard_cam; f = lambda W: np.stack([s.L / 2 + (W[:, 0] - R[0]) * s.H / K.champ * d / (W[:, 1] + d), s.H / 2 - (W[:, 2] - R[2] - .125 * W[:, 1]) * s.H / K.champ * d / (W[:, 1] + d)], 1); X = f(W); V = W[c.tri]; n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; k = np.where(n[:, 1] < .05)[0]; k = k[np.argsort(-V[k, :, 1].mean(1))]; l = np.clip(.45 + .6 * (n[k] @ unit((-.45, -.75, .6))), .3, 1.1); I = np.full((s.H, s.L, 3), (92, 74, 66), np.uint8); Q = np.round(X[c.tri[k]] * 8).astype(np.int32); C = (s.coul(s.j.uv(p))[k] * l[:, None]).clip(0, 255)
        for q, g in zip(Q, C.tolist()): cv2.fillConvexPoly(I, q, g, 8, 3)
        for q, r, g in K.croquis(s.j, nom, i, p, D): z = f(np.array([q], float))[0]; cv2.circle(I, tuple(np.round(z).astype(int).tolist()), max(1, int(r * s.H / K.champ)), g, 2, 16)
        cv2.putText(I, t or f'{nom} {i}', (4, 14), 0, .42, (255, 255, 255), 1, 16); return I
if __name__ == '__main__':
    cle, sortie, col, *L = sys.argv[1:]; c = Croquis(cle); R = []
    for x in L:
        q = x.split(':'); n, a, b, p = q + ['', '0', '999', '4'][len(q):]; R += [c.vue(n, i, 0, (0, 1, 2, 1)[(i // 4) % 4] if n in c.j.a.gestes else 0) for i in range(int(a), min(int(b), len(c.j.S[n]['pen'])), int(p))]
    col = int(col); R += [R[0] * 0] * (-len(R) % col); cv2.imwrite(sortie, np.vstack([np.hstack(R[j:j + col]) for j in range(0, len(R), col)]))
