"""Les visages : bouches, yeux, cri et souffle dessinés sur le morceau « tête » seul (la mâchoire qui s'ouvre recouvre le corps)."""
from decoupe import *
import visages as V
from visages import F, skia

def nuage(u=100, l=3.2):
    """Bouffée d'air : image à part, que l'animation fait partir de la bouche."""
    n = int(u * 1.7); T = Toile(np.zeros((n, n, 4), np.uint8), 1); q = skia.Path(); c = n / 2
    B = [(-.42, .10, .20), (-.20, -.16, .25), (.12, -.20, .30), (.40, -.04, .25), (.16, .18, .25), (-.14, .18, .22)]
    for x, y, r in B: b = skia.Path(); b.addCircle(c + x * u, c + y * u, r * u); q = skia.Op(q, b, skia.PathOp.kUnion_PathOp) or q
    T.trait(q, l * 2, (62, 84, 122)); T.plein(q, (250, 253, 255)); T.clip(q)
    b = skia.Path(); b.addOval(skia.Rect.MakeLTRB(c - u * .7, c + u * .22, c + u * .7, c + u * .8)); T.plein(b, (200, 222, 243)); T.fin(); return T.image()
def eclat(u=100, l=3.0):
    """Trait de cri (un triangle allongé), pointe vers la gauche."""
    h = int(u * .5); T = Toile(np.zeros((h, int(u * 1.3), 4), np.uint8), 1); q = skia.Path(); c = h / 2
    q.moveTo(u * .12, c); q.lineTo(u * 1.12, c - u * .13); q.lineTo(u * 1.16, c + u * .13); q.close(); T.trait(q, l * 2.4, (20, 18, 26)); T.plein(q, (255, 236, 110)); return T.image()

def variantes(cle, b0, k, ox=0, oy=0):
    f = F[cle]; l, tr = f['l'], f['trait']; f.setdefault('pousse', 0)
    def toile(im): T = Toile(im, k); T.c.translate(ox, oy); return T
    dec = lambda P: [(p[0] + ox, p[1] + oy, *p[2:]) for p in P]
    vide = V.gomme(b0, k, [(dec(t[0]),) if isinstance(t, tuple) else dec(t) for t in f['gomme']], f['lg']); R = {}; b = b0
    if 'repos' in f: T = toile(vide); T.fuseau(f['repos'], l * 1.25, tr, .3, .5); T.fuseau(f['tick'], l, tr, .3, .3); b = T.image()
    R['repos'] = b; lidc = f.get('lidc') or V.prend(b0, k, f['lid'][0] + ox, f['lid'][1] + oy); yeux = [dec(y) for y in f['yeux']]; cc = f.get('cilc', (14, 11, 18))
    def ferme(im, mode='cils', trait=True):
        o = V.paupiere(im, k, yeux, lidc, f['bord'], f.get('iris', ()), f.get('retrace', ()), f['pousse'], (ox, oy), tr)
        if not trait: return o
        T = toile(o)
        if f.get('liner'):
            for p in f[mode]: T.fuseau([(x, y + f['lc'] * 1.1) for x, y in p], f['lc'], f['liner'], .3, .3)
        V.lignes(T, f[mode], f['lc'], cc)
        if mode == 'plis': V.lignes(T, f['rides'], f['lc'] * .5, cc)
        return T.image()
    def mi(im, u=.5):
        """Yeux à moitié fermés : la paupière descend entre le haut de l'œil et la ligne des cils."""
        C = ferme(im, trait=False); o = im.copy(); cils = []
        for y, c in zip(f['yeux'], f['cils']):
            p = np.float32(y); xs = np.linspace(p[:, 0].min() + 1, p[:, 0].max() - 1, 14); haut = []
            for x in xs:
                ys = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(y, y[1:] + y[:1]) if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]]; haut.append(min(ys))
            bas = np.interp(xs, [q[0] for q in c], [q[1] for q in c]); m = np.array(haut) * (1 - u) + np.maximum(bas, haut) * u; cils.append(list(zip(xs, m)))
            z = masque(courbe([(xs[0] - 9, min(haut) - 30, 1), (xs[-1] + 9, min(haut) - 30, 1), (xs[-1] + 9, m[-1], 1)] + [(a, b_) for a, b_ in cils[-1]][::-1] + [(xs[0] - 9, m[0], 1)]) if not (ox or oy) else courbe([(a + ox, b_ + oy, 1) for a, b_ in [(xs[0] - 9, min(haut) - 30), (xs[-1] + 9, min(haut) - 30), (xs[-1] + 9, m[-1])] + cils[-1][::-1] + [(xs[0] - 9, m[0])]]), im.shape, k)[..., None]
            o = np.round(o * (1 - z) + C * z).astype(np.uint8)
        T = toile(o)
        for c in cils: T.fuseau(c, f['lc'] * .9, cc, .5, .5)
        return T.image()
    def ouvre(d, im, mul=1.):
        d = dict(d); T = toile(V.machoire(im, k, d['m'], d['haut'], (ox, oy), f.get('nez'))); V.bouche(T, d['haut'], d['bas'], l, tr, d.get('dents', 0), d.get('langue', .45), d.get('croc'), f.get('tick')); return T.image()
    for n in ('petite', 'grande'): R[n] = ouvre(f[n], vide)
    cx, cy, rx, ry, a, m = f['rond']; T = toile(V.machoire(vide, k, m, [(cx - rx, cy - ry), (cx + rx, cy - ry)], (ox, oy), f.get('nez'))); V.ovale(T, cx, cy, rx, ry, l, tr, a); R['rond'] = T.image()
    R['mi'] = mi(b); R['clin'] = ferme(b); crie = ferme(vide, 'plis')
    for n in ('cri1', 'cri2'): R[n] = ouvre(f[n], crie)
    R['aspire'] = R['rond']; fer = mi(vide, .62)
    for i in (0, 1):
        g = .8 + .35 * i; T = toile(V.deforme(fer, k, [(a + ox, b_ + oy, c, d, e * g, h * g) for a, b_, c, d, e, h in f['joue']])); x, y, rx, ry = f['souffle']; V.ovale(T, x, y, rx * (1 - .1 * i), ry * (1 - .1 * i), l * 1.15, tr, langue=0)
        s = f['sens']; T.fuseau([(x - s * rx * 2.0, y - ry * 1.5), (x - s * rx * 1.65, y), (x - s * rx * 2.0, y + ry * 1.5)], l * .9, tr, .2, .2); R[f'souffle{i + 1}'] = T.image()
    return R
