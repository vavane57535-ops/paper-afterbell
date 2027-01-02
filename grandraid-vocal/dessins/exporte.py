"""Exporte les persos pour l'appli : ../assets/persos/<cle>/{base.png, <image>.png…, fiche.json}.
Chaque image autre que `base` est le rectangle qui change, posé en (x, y) ; un pixel (255, 0, 255, 0) veut dire
« inchangé, garder la base ». `buste` et `tete` = cadrages serrés (le bas s'efface en fondu)."""
import sys
from concurrent.futures import ProcessPoolExecutor
from visages import *

NOMS = dict(evan=('Evan', '#4a6cff'), ink=('Ink', '#c9d3dc'), ashura=('Ashura', '#f03434'), luna=('Luna', '#d9a8f5'), erzo=('Erzo', '#ff4d5e'), hanane=('Hanane', '#7fe01a'),
            sasaki=('Sasaki', '#ffb020'), darky=('Darky', '#fcd800'), chauvesouris=('Chauve-souris', '#19c4dc'), rose=('Hérissonne rose', '#ff8fb8'))
# cadrages en px de l'image d'origine : (gauche, haut, droite, bas)
CADRES = dict(evan=((140, 60, 800, 640), (140, 60, 760, 470)), ink=((60, 0, 720, 720), (60, 0, 690, 530)), ashura=((0, 0, 1199, 1010), (0, 0, 1199, 700)), luna=((40, 0, 400, 470), (40, 0, 390, 345)),
              hanane=((0, 0, 640, 470), (90, 0, 640, 370)), sasaki=((40, 0, 522, 430), (40, 0, 400, 290)), chauvesouris=((0, 0, 1167, 1120), (200, 0, 1167, 790)), rose=((60, 0, 1081, 1180), (100, 0, 1081, 760)),
              erzo=((0, -122, 1076, 800), (0, -122, 1076, 720)), darky=((180, 130, 560, 385), (230, 130, 500, 320)))
TOUTES = ['base', 'petite', 'grande', 'rond', 'clin', 'petite_c', 'grande_c', 'rond_c', 'cri1', 'cri2', 'souffle1', 'souffle2']
HMAX = 840
SORTIE = f'{ICI}/../assets/persos'


def un(cle):
    R, k, (ox, oy) = expressions(cle); d = f'{SORTIE}/{cle}'; os.makedirs(d, exist_ok=True)
    tout = np.max([R[n][..., 3] for n in TOUTES], 0); x0, y0, x1, y1 = recadre(np.dstack([tout] * 4), 4)
    e = min(1.0, HMAX / (y1 - y0)); taille = (round((x1 - x0) * e), round((y1 - y0) * e))
    def reduit(i):
        i = i[y0:y1, x0:x1].astype(np.float32); i[..., :3] *= i[..., 3:] / 255
        i = cv2.resize(i, taille, interpolation=cv2.INTER_AREA) if e < 1 else i
        a = i[..., 3:]; i[..., :3] = np.where(a > .5, i[..., :3] * 255 / np.maximum(a, .5), 0); i[a[..., 0] <= 1] = 0
        return np.clip(np.round(i), 0, 255).astype(np.uint8)
    B = reduit(R['base']); bx0, by0, bx1, by1 = recadre(B, 0); im = {}
    enc = lambda p, i: cv2.imwrite(p, cv2.cvtColor(i, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    enc(f'{d}/base.png', B)
    for n in TOUTES[1:]:
        I = reduit(R[n]); diff = np.abs(I.astype(int) - B.astype(int)).max(2) > 3
        if not diff.any(): im[n] = None; continue
        ys, xs = np.nonzero(diff); a, b, c, e_ = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        J = I.copy(); J[~diff] = (255, 0, 255, 0); enc(f'{d}/{n}.png', J[b:e_, a:c]); im[n] = [int(a), int(b)]
    cad = [[int(np.clip(round(((v + d_) * k - o) * e), 0, m)) for v, d_, o, m in zip(q, (ox, oy, ox, oy), (x0, y0, x0, y0), taille * 2)] for q in CADRES[cle]]
    nom, coul_ = NOMS[cle]
    json.dump(dict(cle=cle, nom=nom, couleur=coul_, taille=list(taille), corps=[int(bx0), int(by0), int(bx1), int(by1)], buste=cad[0], tete=cad[1], images=im), open(f'{d}/fiche.json', 'w'), ensure_ascii=False, indent=1)
    return cle, taille, sum(os.path.getsize(f'{d}/{f}') for f in os.listdir(d)) // 1024


if __name__ == '__main__':
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(un, sys.argv[1:] or list(NOMS)): print(*r, 'Kio')
