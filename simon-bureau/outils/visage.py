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
class Trait:                                          # on dessine en points de l'image de la peluche
    def __init__(s, im, hx, py, k): s.im, s.hx, s.py, s.k = im, hx, py, k; s.d = ImageDraw.Draw(im)
    recale = staticmethod(lambda x, y: (x, y))
    def u(s, l): return [((x - s.hx) / s.k, (s.py - y) / s.k) for x, y in (s.recale(*p) for p in l)]
    def fil(s, l, e, c): fil(s.d, s.u(l), e / s.k, c)
    def courbe(s, e, c, p, *cs): s.fil(bez(p, *cs), e, c)
    def plein(s, l, c): s.d.polygon(px(s.u(l)), fill=c)
    def ronde(s, x, y, a, b, c, n=40, t=0.): w = np.arange(n) / n * 2 * np.pi; ca, sa = np.cos(t), np.sin(t); s.plein([(x + a * np.cos(q) * ca - b * np.sin(q) * sa, y + a * np.cos(q) * sa + b * np.sin(q) * ca) for q in w], c)
    def pinceau(s, l, larg, c):                       # un trait qui s'affine
        l = np.array(l, float); n = len(l); w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(larg)), larg) / 2
        for (x, y), r in zip(l, w): s.ronde(x, y, r, r, c, 14)
        for i in range(n - 1): d = l[i + 1] - l[i]; d = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-6); s.plein([tuple(l[i] + d * w[i]), tuple(l[i + 1] + d * w[i + 1]), tuple(l[i + 1] - d * w[i + 1]), tuple(l[i] - d * w[i])], c)
    def dans(s, forme, f):                            # un dessin coupé par une forme (l'iris dans l'œil)
        M = Image.new('L', s.im.size, 0); ImageDraw.Draw(M).polygon(px(s.u(forme)), fill=255); o = Image.new('RGBA', s.im.size, (0, 0, 0, 0)); t = Trait(o, s.hx, s.py, s.k); f(t); a = np.minimum(np.asarray(M), np.asarray(o)[..., 3]); s.im.paste(o, (0, 0), Image.fromarray(a)); s.d = ImageDraw.Draw(s.im)
def lun(im):                                          # relevé trait pour trait sur l'image ; le visage bombé est plus près de l'œil que le reste : on le resserre un peu
    T = Trait(im, 635., 690., 98.); B = (236, 232, 232, 255); N = (24, 23, 27, 255); T.recale = lambda x, y: (635 + (x - 635) * .955, y + np.interp(y, [360, 460, 593, 650], [17, 15, 5, 0]))
    for s in (-1, 1):
        M = lambda x: 635 + s * (x - 635); m = lambda l: [(M(x), y) for x, y in l]
        T.ronde(M(795), 374, 9, 9, B); T.ronde(M(743), 366, 19, 19, B); T.ronde(M(743), 366, 13, 13, N)
        bas = bez((680, 482), ((702, 512), (722, 523), (745, 523)), ((768, 523), (796, 512), (814, 480))); T.plein(m(bas), N)
        T.plein(m([(722, 470), (760, 469), (758, 492), (752, 521), (730, 521), (724, 494)]), B)                                                               # la pupille, droit devant, sous la paupière
        T.fil(m(bas), 5.5, B); T.plein(m(bez((674, 481), ((694, 463), (726, 451), (754, 451)), ((784, 451), (808, 458), (824, 468))) + bez((824, 468), ((790, 464), (736, 464), (674, 481)))), B)   # la paupière, une fine lentille
        for a, b in (((703, 511), (692, 538)), ((743, 521), (744, 553)), ((784, 513), (796, 539))): T.pinceau(m([a, b]), [9, 2.5], B)
        for k in (-1, 1): T.fil(m([(647, 359 + k * 39), (688, 359 + k * 5)]), 6.5, B)
    T.ronde(635, 359, 18, 18, B); T.ronde(635, 359, 12, 12, N); T.fil([(617, 593), (650, 593)], 7, B); T.pinceau(bez((453, 571), ((486, 626), (560, 649), (634, 649)), ((708, 649), (784, 626), (816, 573))), [2, 6, 7.5, 6, 2], B)
def usayuko(im):                                      # son vrai visage : un seul grand œil, l'autre côté barré de cicatrices
    T = Trait(im, 628., 597., 90.); N = (52, 24, 62, 255); B = (244, 240, 246, 255); I = (96, 32, 110, 255); O = (140, 124, 168, 255)
    oeil = bez((652, 462), ((676, 436), (706, 408), (744, 398)), ((780, 392), (812, 396), (836, 404)), ((834, 448), (806, 488), (764, 500)), ((722, 498), (684, 482), (652, 462)))
    T.plein(oeil, B); T.dans(oeil, lambda q: (q.ronde(742, 436, 30, 46, I), q.ronde(742, 430, 15, 27, (38, 14, 46, 255)), q.ronde(754, 418, 7, 9, B))); T.fil(oeil, 9, N); T.pinceau(bez((648, 464), ((676, 434), (706, 404), (744, 394)), ((782, 388), (816, 392), (842, 400))), [9, 17, 17, 12], N)
    T.pinceau(bez((690, 372), ((720, 358), (770, 346), (812, 352))), [5, 12, 6], N)
    for l, w in ((((536, 352), (500, 392), (462, 452), (446, 508)), [4, 10, 10, 3]), (((452, 388), (492, 436), (540, 478), (588, 506)), [3, 10, 10, 3]), (((424, 432), (436, 470), (444, 506), (438, 548)), [3, 8, 8, 3]), (((470, 360), (478, 378), (488, 400), (500, 412)), [3, 7, 7, 3])): T.pinceau(bez(l[0], l[1:]), w, N if w[1] > 8 else O)
    T.pinceau(bez((536, 558), ((590, 566), (680, 552), (730, 508))), [5, 9, 9, 6], N); T.fil([(730, 508), (738, 500)], 6, N)
    for l in ([(786, 546), (822, 536), (806, 574)], [(452, 566), (478, 552), (474, 584)]): T.plein(l, O); T.fil(l + l[:1], 4, N)
def ashura(im):
    T = Trait(im, 615., 612., 95.); B = (240, 237, 240, 255); M = (108, 95, 131, 255)
    for s in (-1, 1):
        m = lambda l: [(615 + s * (x - 615), y) for x, y in l]; T.plein(m(bez((712, 462), ((714, 500), (722, 540), (734, 578))) + bez((780, 578), ((768, 540), (762, 500), (764, 462)))), M); T.plein(m([(660, 430), (798, 428)] + bez((798, 428), ((790, 462), (760, 478), (728, 478)), ((694, 476), (668, 458), (660, 430)))), B)
    T.fil([(592, 544), (640, 544)], 6, B)
def miles(im):                                        # un seul œil, à l'étoile ; la cible rouge est cousue par-dessus les cheveux
    T = Trait(im, 650., 600., 88.); N = (24, 23, 27, 255); B = (244, 241, 243, 255); R = (200, 34, 40, 255); O = bez((452, 402), ((520, 396), (612, 406), (658, 440)), ((632, 466), (592, 482), (552, 480)), ((506, 476), (474, 440), (452, 402)))
    T.plein(O, B); T.fil(O, 9, N); T.pinceau(bez((450, 400), ((520, 394), (612, 404), (662, 441))), [12, 16, 13, 6], N); T.plein([(555 + (19 if i % 2 == 0 else 8) * np.sin(i * np.pi / 5), 436 - (19 if i % 2 == 0 else 8) * np.cos(i * np.pi / 5)) for i in range(10)], N)
    H = bez((560, 515), ((604, 540), (684, 544), (746, 525))); Q = bez((746, 525), ((712, 560), (662, 570), (630, 561)), ((596, 552), (574, 536), (560, 515))); T.plein(H + Q, B); T.fil([(580, 529), (600, 545), (613, 534), (630, 556), (647, 540), (657, 560), (673, 541), (686, 558), (698, 539), (711, 548), (722, 533)], 4, N); T.fil(H + Q + H[:1], 7, N)
    T.fil([(782 + 90 * np.cos(a), 402 + 90 * np.sin(a)) for a in np.linspace(.75, .2 + 2 * np.pi, 60)], 7, R); T.pinceau([(764, 270), (770, 330), (777, 402), (778, 470), (775, 540)], [4, 8, 9, 8, 4], R); T.pinceau([(672, 406), (740, 403), (810, 400), (886, 397)], [8, 8, 8, 5], R)
def tirlot(im):
    T = Trait(im, 630., 605., 88.); N = (44, 22, 58, 255); B = (246, 240, 236, 255); I = (92, 54, 168, 255); O = bez((456, 428), ((486, 424), (530, 432), (547, 456)), ((546, 474), (530, 482), (508, 480)), ((488, 478), (470, 474), (456, 470)))
    T.plein(O, B); T.dans(O, lambda q: (q.ronde(511, 456, 29, 27, N), q.ronde(511, 456, 23, 21, I))); T.fil(bez((456, 470), ((474, 474), (490, 479), (508, 480)), ((530, 482), (546, 474), (547, 456))), 5, N)
    for l, w in ((bez((399, 415), ((420, 430), (452, 434), (484, 428)), ((512, 424), (540, 436), (549, 460))), [3, 10, 12, 10, 6]), (bez((420, 372), ((424, 394), (436, 414), (458, 426))), [3, 9, 9]), (bez((454, 366), ((458, 390), (474, 410), (500, 422))), [3, 9, 9])): T.pinceau(l, w, N)
    H = bez((494, 493), ((530, 528), (612, 548), (694, 542))); Q = bez((694, 542), ((676, 584), (642, 602), (596, 600)), ((542, 598), (502, 556), (494, 493))); T.plein(H + Q, B); T.fil([(513, 556), (548, 540), (568, 577), (597, 556), (616, 580), (646, 557), (664, 577)], 5, N); T.fil(H + Q + H[:1], 6.5, N)
def lysia(im):
    T = Trait(im, 640., 562., 90.); N = (26, 23, 30, 255); B = (246, 242, 246, 255); I = (64, 42, 82, 255); O = bez((668, 424), ((676, 392), (704, 366), (744, 362)), ((780, 360), (806, 368), (812, 386)), ((812, 412), (800, 434), (776, 442)), ((744, 438), (700, 440), (676, 444)), ((672, 438), (668, 430), (668, 424)))
    T.plein(O, B); T.dans(O, lambda q: (q.ronde(734, 406, 48, 48, N), q.ronde(734, 406, 42, 43, I), q.plein([(734 + (27 if i % 2 == 0 else 11.5) * np.sin(i * np.pi / 5), 406 - (27 if i % 2 == 0 else 11.5) * np.cos(i * np.pi / 5)) for i in range(10)], B)))
    T.pinceau(bez((664, 426), ((670, 392), (700, 360), (744, 356)), ((786, 352), (812, 374), (850, 356))), [4, 9, 15, 20, 16, 3], N); T.pinceau(bez((806, 366), ((822, 392), (812, 428), (776, 444))), [14, 9, 4], N); T.fil(bez((676, 444), ((704, 438), (744, 436), (778, 444))), 5, N)
    for l, w in ((((762, 338), (752, 348), (738, 360)), [3, 9]), (((811, 336), (806, 350), (782, 364)), [3, 12]), (((758, 440), (762, 452)), [5, 2]), (((778, 441), (788, 450)), [5, 2])): T.pinceau(l, w, N)
    T.pinceau(bez((710, 318), ((718, 312), (728, 311), (738, 314))), [2, 5, 3], N); T.pinceau(bez((581, 489), ((606, 514), (662, 514), (688, 488))), [5, 6, 5], N)
def frigy(im):
    T = Trait(im, 640., 574., 92.); N = (30, 24, 30, 255); B = (247, 244, 244, 255); I = (62, 30, 58, 255); O = bez((680, 420), ((720, 414), (780, 412), (824, 414)), ((820, 440), (796, 466), (756, 470)), ((716, 472), (690, 446), (680, 416)))
    T.plein(O, B); T.dans(O, lambda q: (q.ronde(746, 424, 45, 42, N), q.ronde(746, 424, 40, 37, I), q.ronde(746, 420, 20, 20, (36, 16, 34, 255)), q.ronde(724, 427, 8.5, 8.5, B))); T.fil(O[16:], 5, N); T.pinceau(bez((670, 420), ((712, 408), (776, 405), (828, 412))), [14, 18, 17, 9], N)
    for l in (((806, 452), (818, 458)), ((814, 440), (827, 444))): T.pinceau(l, [4, 2], N)
    T.pinceau(bez((688, 358), ((700, 348), (718, 342), (738, 342))), [3, 6, 4], N); T.pinceau(bez((690, 388), ((704, 378), (722, 374), (738, 374))), [2, 4, 2], (196, 180, 176, 255)); T.pinceau(bez((628, 513), ((638, 507), (650, 508), (663, 510))), [4, 6, 5], N)
def visage(nom):
    im = Image.new('RGBA', (640 * G, 480 * G), (0, 0, 0, 0)); globals()[nom](im)
    if nom not in ('simon', 'militaire'): q = ImageDraw.Draw(im); q.rectangle((0, 0, im.size[0], 3 * G), fill=(0, 0, 0, 0)); q.rectangle((0, 0, 3 * G, im.size[1]), fill=(0, 0, 0, 0)); q.rectangle((im.size[0] - 3 * G, 0, im.size[0], im.size[1]), fill=(0, 0, 0, 0))   # rien ne touche le bord : rien ne bave au-delà
    a = np.asarray(im).astype('f4') / 255; a[..., :3] *= a[..., 3:]; a = a.reshape(480, G, 640, G, 4).mean((1, 3)); return np.round(a * 255).astype('u1')   # couleurs déjà multipliées par la transparence
if __name__ == '__main__':
    import sys; Image.fromarray(visage(sys.argv[1])).save(sys.argv[2])
