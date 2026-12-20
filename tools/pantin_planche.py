#!/usr/bin/env python3
"""Planches de contrôle d'un PANTIN (engine/pantin.py) : à REGARDER avant d'utiliser une pose ou une animation.

  python3 -I tools/pantin_planche.py <clé>                 -> analysis/pantins/<clé>_morceaux.png, <clé>_poses.png,
                                                               <clé>_anim_<nom>.png (une par animation)
  python3 -I tools/pantin_planche.py <clé> poses garde direct   -> seulement ces poses ;  … anims crochet -> ces animations
  python3 -I tools/pantin_planche.py <clé> ref r0_0 r1_15       -> images de la planche agrandies avec grille (pour relever
                                                                  rectangles et pivots : x vers la droite, y vers le bas)
Agrandissement x8, ligne de sol jaune, croix rouge = ancre (sol sous le bassin), image d'impact encadrée en rouge.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import cv2, numpy as np
from engine import pantin, sprites

Z = 8
OUT = os.path.join(ROOT, 'analysis', 'pantins')
BG = (58, 54, 62)


def vignette(fr, titre, cadre=None, w=64, h=60, sol=50, grille=False):
    im = np.full((h, w, 3), BG, np.uint8)
    x0 = w // 2 - int(round(fr.ax)); y0 = sol - int(round(fr.ay))
    r = fr.rgba; fh, fw = r.shape[:2]
    xs0, ys0 = max(0, x0), max(0, y0); xs1, ys1 = min(w, x0 + fw), min(h, y0 + fh)
    if xs1 > xs0 and ys1 > ys0:
        sub = r[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
        a = sub[..., 3:4] > 0
        im[ys0:ys1, xs0:xs1] = np.where(a, sub[..., 2::-1], im[ys0:ys1, xs0:xs1])
    im = cv2.resize(im, (w * Z, h * Z), interpolation=cv2.INTER_NEAREST)
    if grille:
        for gx in range(0, w, 4): cv2.line(im, (gx * Z, 0), (gx * Z, h * Z), (78, 74, 84), 1)
        for gy in range(0, h, 4): cv2.line(im, (0, gy * Z), (w * Z, gy * Z), (78, 74, 84), 1)
    cv2.line(im, (0, sol * Z), (w * Z, sol * Z), (60, 200, 230), 1)
    cx = (w // 2) * Z
    cv2.line(im, (cx - 6, sol * Z), (cx + 6, sol * Z), (40, 40, 255), 2); cv2.line(im, (cx, sol * Z - 6), (cx, sol * Z + 6), (40, 40, 255), 2)
    cv2.putText(im, titre, (5, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    if cadre: cv2.rectangle(im, (1, 1), (w * Z - 2, h * Z - 2), cadre, 3)
    return im


def grille(tuiles, cols):
    while len(tuiles) % cols: tuiles.append(np.full_like(tuiles[0], BG))
    return np.vstack([np.hstack(tuiles[i:i + cols]) for i in range(0, len(tuiles), cols)])


def ref(cle, ids):
    sh = sprites.sheet(cle)
    T = []
    for gk in ids:
        fr = sh.frame(gk); r = fr.rgba; h, w = r.shape[:2]
        z = 14
        im = np.full((h + 2, w + 2, 3), BG, np.uint8)
        a = r[..., 3:4] > 0
        im[1:h + 1, 1:w + 1] = np.where(a, r[..., 2::-1], im[1:h + 1, 1:w + 1])
        im = cv2.resize(im, ((w + 2) * z, (h + 2) * z), interpolation=cv2.INTER_NEAREST)
        for x in range(w + 1):
            cv2.line(im, ((x + 1) * z, 0), ((x + 1) * z, (h + 2) * z), (90, 86, 96) if x % 5 else (200, 200, 210), 1)
            if x % 5 == 0: cv2.putText(im, str(x), ((x + 1) * z + 1, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (255, 255, 0), 1)
        for y in range(h + 1):
            cv2.line(im, (0, (y + 1) * z), ((w + 2) * z, (y + 1) * z), (90, 86, 96) if y % 5 else (200, 200, 210), 1)
            if y % 5 == 0: cv2.putText(im, str(y), (0, (y + 1) * z + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (255, 255, 0), 1)
        p = os.path.join(OUT, f'{cle}_ref_{gk}.png'); cv2.imwrite(p, im); print(p, f'{w}x{h}')


def main():
    os.makedirs(OUT, exist_ok=True)
    cle = sys.argv[1]; quoi = sys.argv[2] if len(sys.argv) > 2 else 'tout'; noms = sys.argv[3:]
    if quoi == 'ref': return ref(cle, noms)
    R = pantin.rig(cle); sh = R.sh
    if quoi in ('tout', 'morceaux'):
        T = []
        for n, p in R.parts.items():
            r = p['rgba']; h, w = r.shape[:2]; z = 12
            im = np.full((40, 40, 3), BG, np.uint8)
            if h <= 38 and w <= 38:
                a = r[..., 3:4] > 0; im[1:h + 1, 1:w + 1] = np.where(a, r[..., 2::-1], im[1:h + 1, 1:w + 1])
            im = cv2.resize(im, (40 * z, 40 * z), interpolation=cv2.INTER_NEAREST)
            px, py = p['pivot']; cv2.circle(im, (int((px + 1) * z), int((py + 1) * z)), 5, (0, 0, 255), 2)
            for k, (qx, qy) in p['pts'].items():
                cv2.circle(im, (int((qx + 1) * z), int((qy + 1) * z)), 4, (0, 255, 255), 2)
                cv2.putText(im, k, (int((qx + 1) * z) + 6, int((qy + 1) * z)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
            cv2.putText(im, f'{n} {w}x{h}', (5, 40 * z - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            T.append(im)
        p = os.path.join(OUT, f'{cle}_morceaux.png'); cv2.imwrite(p, grille(T, 4)); print(p)
    if quoi in ('tout', 'poses'):
        T = [vignette(sh.frame(sh.cat.stand_id), 'ORIGINAL debout')]
        for n in (noms or sorted(R.poses)):
            T.append(vignette(sh.frame(R.image(n)), n))
        p = os.path.join(OUT, f'{cle}_poses.png'); cv2.imwrite(p, grille(T, 5)); print(p, len(T) - 1, 'poses')
    if quoi in ('tout', 'anims'):
        for n in (noms or sorted(R.anims)):
            a = R.anims[n]
            T = [vignette(sh.frame(gk), f'{n} {t}', cadre=(0, 0, 255) if t == a['impact'] else None) for t, gk in enumerate(a['ids'])]
            p = os.path.join(OUT, f'{cle}_anim_{n}.png'); cv2.imwrite(p, grille(T, 6)); print(p, a['n'], 'images, impact', a['impact'])
    for w in R.avert: print('  !', w)


if __name__ == '__main__':
    main()
