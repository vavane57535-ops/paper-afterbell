"""Les visages brodés des peluches : une image de 640 x 480 posée à plat sur le devant de la tête (voir velours.hlsl)."""
import numpy as np
from PIL import Image, ImageDraw
K, G = 640 / 5.4, 4                                   # pixels par unité, suréchantillonnage
X = lambda x: (x + 2.7) / 5.4 * 640 * G
Y = lambda y: (1 - (y + .2) / 4.05) * 480 * G
def bez(p, *cs, n=24):                                # une suite de courbes de Bézier cubiques
    o = [np.array(p, float)]
    for c in cs:
        a, b, c_, d = o[-1], *[np.array(q, float) for q in c]; t = np.linspace(0, 1, n + 1)[1:, None]; o += list((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c_ + t ** 3 * d)
    return [tuple(q) for q in o]
def px(l): return [(X(a), Y(b)) for a, b in l]
def fil(d, l, e, c):                                  # un trait de broderie, bouts ronds
    r = e * K * G / 2; q = px(l); d.line(q, fill=c, width=int(round(2 * r)), joint='curve')
    for a, b in q: d.ellipse((a - r, b - r, a + r, b + r), fill=c)
def simon(im):
    d = ImageDraw.Draw(im); noir = (20, 17, 24, 255)
    for s in (-1, 1):
        P = lambda u, v: (s * 1.25 + s * u, 1.72 + v); cils = bez(P(-.88, -.17), (P(-.66, .12), P(-.42, .29), P(-.10, .33)), (P(.25, .37), P(.55, .39), P(.88, .41))); oeil = bez(P(-.88, -.17), (P(-.66, .12), P(-.42, .29), P(-.10, .33)), (P(.25, .37), P(.55, .39), P(.88, .41)), (P(.90, .04), P(.62, -.52), P(.02, -.52)), (P(-.40, -.52), P(-.70, -.34), P(-.88, -.17)))
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(px(oeil), fill=255); o = Image.new('RGBA', im.size, (203, 196, 195, 255)); q = ImageDraw.Draw(o)
        q.rectangle((0, Y(1.72 + .5), im.size[0], Y(1.72 + .26)), fill=(160, 152, 156, 255)); cx, cy = X(s * 1.25), Y(1.75); q.ellipse((cx - K * G * .335, cy - K * G * .42, cx + K * G * .335, cy + K * G * .42), fill=(27, 24, 30, 255)); im.paste(o, (0, 0), m); d = ImageDraw.Draw(im)
        fil(d, oeil, .066, noir); fil(d, cils, .125, noir); fil(d, bez(P(-.70, .60), (P(-.46, .78), P(-.14, .92), P(.26, 1.02))), .046, (58, 52, 66, 255))
    fil(d, bez((-.54, .64), ((-.30, .44), (.24, .42), (.56, .70))), .052, noir)
def militaire(im):                                    # le regard vide, droit devant ; l'ombre des cheveux sur le front
    n, m = im.size; yy = (1 - np.arange(m) / m) * 4.05 - .2; xx = np.abs(np.arange(n) / n * 5.4 - 2.7); k = np.clip((yy[:, None] - 1.72 - .30 * np.clip(xx[None] - .35, 0, 1.2)) / 1.25, 0, 1); k = (k * k * (3 - 2 * k)) ** .8; r = np.random.default_rng(4).normal(0, .05, (m // 8 + 1, n // 8 + 1)).repeat(8, 0).repeat(8, 1)[:m, :n]; a = np.clip(k + r * (k > .03) * (k < .97), 0, 1) * 238
    im.paste(Image.merge('RGBA', [Image.new('L', im.size, v) for v in (24, 22, 27)] + [Image.fromarray(a.astype('u1'))]))
    d = ImageDraw.Draw(im); noir = (16, 15, 18, 255)
    for s in (-1, 1):
        P = lambda u, v: (s * 1.29 + s * u, 2.10 + v)                                # u vers la tempe
        haut = bez(P(-.90, -.06), (P(-.62, .30), P(-.25, .47), P(.05, .47)), (P(.42, .47), P(.74, .36), P(.92, .16))); oeil = haut + bez(P(.92, .16), (P(.84, -.22), P(.48, -.55), P(-.02, -.56)), (P(-.42, -.56), P(-.72, -.36), P(-.90, -.06)))[1:]
        M = Image.new('L', im.size, 0); ImageDraw.Draw(M).polygon(px(oeil), fill=255); o = Image.new('RGBA', im.size, (238, 236, 236, 255)); q = ImageDraw.Draw(o); cx, cy = X(s * 1.29), Y(2.10 + .10); R = K * G * .50; q.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(14, 13, 16, 255)); q.rectangle((0, 0, n, Y(2.10 + .36)), fill=(30, 28, 33, 255)); im.paste(o, (0, 0), M); d = ImageDraw.Draw(im)
        fil(d, oeil + oeil[:1], .070, noir); fil(d, haut, .125, noir); fil(d, bez(P(-.90, -.06), (P(-.97, -.14), P(-.96, -.20), P(-.93, -.24))), .06, noir)
        fil(d, [(s * .10, .80), (s * .37, .80)], .050, noir)
def visage(nom):
    im = Image.new('RGBA', (640 * G, 480 * G), (0, 0, 0, 0)); globals()[nom](im); a = np.asarray(im).astype('f4') / 255; a[..., :3] *= a[..., 3:]; a = a.reshape(480, G, 640, G, 4).mean((1, 3)); return np.round(a * 255).astype('u1')   # couleurs déjà multipliées par la transparence
if __name__ == '__main__':
    import sys; Image.fromarray(visage(sys.argv[1])).save(sys.argv[2])
