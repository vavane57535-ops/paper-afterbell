"""Evan, d'après sa planche d'expressions (planches/evan.png). Coordonnées de la case, ×3."""
from planche import *
from encre import *
import mains
COUL = dict(peau='#f6c67f', peau_o='#c98a55', peau_l='#ffe6b4', gant='#f6f6f8', gant_o='#aeb2cc', gant_l='#ffffff'); BLEU, NUIT, CLAIR, PEAU, INK = '#1644b0', '#171f5f', '#5499e2', '#f7c880', '#08080e'
LX, LY = 448 * K, 400 * K                                                       # le buste descend un peu sous la case
EPG, EPD = (672, 862), (884, 890)
DEHORS = [(20, 20), (400, 300), (60, 300), (170, 290), (260, 280), (235, 300), (200, 296), (215, 345), (440, 200)]
ZONE = [(0, 0), (448, 0), (448, 225), (352, 240), (346, 248), (338, 254), (325, 266), (307, 271.8), (296, 272.4), (285, 274.5), (262, 277.5), (236, 275), (227, 269.5), (221, 267), (200, 268), (150, 300), (82, 350), (0, 350)]
NEZ = [(309, 222), (322, 215), (342, 211), (352, 216), (350, 226), (338, 234), (318, 235), (308, 230)]
def feuille(f, *a, h=None, **k): p = Page(LX, h or LY); f(p, *a, **k); return p.image()
def haut(i): return np.vstack([i, np.zeros((LY - i.shape[0], LX, 4), np.uint8)])
def dessus(fond, f):
    """Dessine par-dessus une image (repère ×3)."""
    a = feuille(f).astype(np.float32); al = a[..., 3:] / 255; o = fond.astype(np.float32); ao = o[..., 3:] / 255; t = al + ao * (1 - al); c = (a[..., :3] * al + o[..., :3] * ao * (1 - al)) / np.maximum(t, 1e-4); return np.dstack([c, t * 255]).clip(0, 255).astype(np.uint8)
def coud(a, b, P, flou=5):
    """Colle la région P de b sur a."""
    m = poly(LY, LX, P, K).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), flou)[..., None] / 255; return (a * (1 - m) + b * m).round().astype(np.uint8)
def plie(i, f):
    """Déforme une image : f(x, y) -> où lire (repère de la case)."""
    y, x = np.mgrid[0:LY, 0:LX].astype(np.float32); u, v = f(x / K, y / K); q = i.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.remap(q, (u * K).astype(np.float32), (v * K).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); q = q.clip(0, 255); q[..., :3] = np.where(q[..., 3:] > 0, q[..., :3] * 255 / np.maximum(q[..., 3:], 1), 0); return q.clip(0, 255).astype(np.uint8)
S = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))

YEUX = [(206, 168), (214, 142), (236, 130), (262, 136), (282, 164), (300, 198), (318, 200), (338, 154), (352, 142), (360, 170), (354, 212), (330, 216), (305, 217), (266, 226), (232, 222), (214, 212)]
BOUCHE = [(212, 228), (228, 221), (300, 226), (306, 250), (290, 268), (262, 279), (232, 277), (212, 262)]
def machoire(i, d, l=0.):
    """La mâchoire descend : tout ce qui est sous la lèvre du haut s'étire vers le bas."""
    def f(x, y):
        w = S((x - 190) / 34) * S((352 - x) / 50); e = d * w; y0, y1 = 229, 272; b = y1 + e; v = np.where(y <= y0, y, np.where(y < b, y0 + (y - y0) * (y1 - y0) / (b - y0), y - e)); c = 258; g = 1 + l * S((v - 222) / 14) * S((284 - v) / 10) * np.exp(-((x - c) / 42) ** 2); return c + (x - c) / g, v
    return plie(i, f)
def tetes():
    P = Planche('evan'); t = {(r, k): haut(P.decoupe(r, k, DEHORS, ZONE, encre=[NEZ])) for r, k in ((0, 0), (0, 1), (0, 2), (1, 0), (1, 2))}; base = t[0, 0]; B = lambda k: coud(base, t[0, k], BOUCHE, 3)
    repos, petite, grande = base, B(1), B(2); clin = coud(base, t[1, 0], YEUX, 2); serre = coud(coud(base, t[1, 2], YEUX, 2), t[1, 2], BOUCHE, 3)
    nue = dessus(base, lambda p: p.plein([(k * 1., v * 1.) for k, v in [(652, 700), (672, 684), (700, 688), (730, 722), (802, 750), (808, 772), (760, 776), (700, 752), (664, 716)]], PEAU))
    d = np.abs(base[..., :3].astype(int) - t[1, 0][..., :3]).max(2); oeil = ((d > 50) & (poly(LY, LX, YEUX, K) > 127)).astype(np.uint8) * 255; oeil = cv2.morphologyEx(oeil, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))); oeil = cv2.morphologyEx(oeil, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    yy, xx = np.mgrid[0:LY, 0:LX]; bord = np.interp(np.arange(LX), [600, 640, 700, 780, 860, 925, 950, 985, 1030, 1090], [560, 549, 538, 538, 560, 592, 575, 552, 541, 548])[None]; w = cv2.GaussianBlur(oeil, (0, 0), 1.2).astype(np.float32)[..., None] / 255; w = cv2.dilate(w, np.ones((3, 3)))[..., None]; lid = (yy < bord)[..., None] * w
    mi = (base * (1 - lid) + t[1, 0] * lid).astype(np.uint8); tr = feuille(lambda p: (p.fuseau([(622, 556), (700, 537), (780, 538), (860, 562), (925, 592)], 12, a=.7, b=.5), p.fuseau([(950, 575), (985, 552), (1030, 541), (1072, 546)], 11, a=.5, b=.7))).astype(np.float32); al = tr[..., 3:] / 255 * w; mi = np.dstack([mi[..., :3] * (1 - al) + tr[..., :3] * al, mi[..., 3]]).astype(np.uint8)
    rond_ = dessus(nue, lambda p: (p.forme([(742, 704), (772, 690), (804, 700), (814, 732), (796, 766), (764, 770), (742, 742)], '#571418', [(rond(780, 766, 34, 22), '#e8868a')], e=8)))
    def bec(g):
        def f(p): p.forme(rond(958, 742, 15 * g, 14 * g), '#571418', e=8); p.fuseau([(922, 716), (932, 742), (924, 768)], 7); p.fuseau([(648, 706), (664, 690), (686, 688)], 6)
        o = dessus(nue, f); o = np.where(coud(np.zeros_like(o), np.full_like(o, 255), YEUX, 2) > 127, mi, o).astype(np.uint8)
        return plie(o, lambda x, y: (x + 5 * g * S((y - 214) / 20) * S((284 - y) / 14) * np.exp(-((x - 205) / 16) ** 2) * S((226 - x) / 20), y - 4 * g * S((y - 240) / 26) * np.exp(-((x - 245) / 44) ** 2)))
    return dict(repos=repos, petite=petite, grande=grande, rond=rond_, mi=mi, clin=clin, cri1=machoire(serre, 15, .16), cri2=machoire(serre, 25, .24), souffle1=bec(1.), souffle2=bec(1.3))

def buste():
    P = Planche('evan'); Z = [(230, 262), (228, 276), (216, 292), (205, 308), (196, 318), (189, 345), (190, 372), (204, 372), (216, 356), (230, 346), (237, 358), (239, 378), (309, 378), (312, 360), (316, 338), (316, 318), (310, 300), (302, 286), (290, 268)]
    i = haut(P.decoupe(0, 0, [(20, 20), (440, 200), (60, 300), (190, 308), (326, 336), (150, 370), (360, 365), (270, 250), (150, 262), (205, 252), (224, 366), (212, 372), (316, 356), (400, 300)], Z))
    i[375 * K:] = i[375 * K - 1]                                                # prolongé sous le cadre
    G, D = [(690, 690), (688, 770), (676, 826), (652, 872), (616, 926), (592, 966)], [(848, 690), (856, 780), (888, 838), (916, 884), (932, 930)]
    def d(p):
        p.plein([(x, y, 1) for x, y in G[:5]] + [(652, 950), (690, 900), (716, 850), (770, 818), (850, 812), (880, 832, 1)] + [(x, y, 1) for x, y in D[2::-1]], BLEU)
        p.plein([(690, 690, 1), (848, 690, 1), (856, 780), (886, 836, 1), (850, 823), (812, 823), (770, 836), (700, 838), (674, 828, 1), (688, 770)], NUIT)
        p.encre(G, 11, ferme=False); p.encre(D[:4], 11, ferme=False)
    return dessus(i, d)

def morceaux():
    c = COUL; T = tetes(); W = 300
    return dict(brasD=feuille(mains.bras, *EPD, c, h=1560), corps=buste(), brasG=feuille(mains.bras, *EPG, c, h=1560), tete=T,
        mainD={n: feuille(mains.main, EPD[0], EPD[1] + W, n, c, h=1560) for n in ('poing', 'ouverte', 'pouce', 'pointe')}, mainG={n: feuille(mains.main, EPG[0], EPG[1] + W, n, c, h=1560) for n in ('poing', 'ouverte')})

D = dict(sens=1, hanche=(790, 1096), pieds=1170, epaules=(790, 870), cou=(790, 800), crane=(795, 450, 290, 330, 190), bosses=[(995, 672, 75, 70), (830, 740, 150, 26), (620, 240, 90, -30), (1090, 260, 90, -60)], souffle=7,
    piques=[((500, 260), (196, 154), 90), ((440, 440), (50, 656), 120), ((500, 660), (246, 1008), 120)], oreilles=[((650, 320), (598, 134), 80), ((1030, 330), (1128, 190), 70)], queues=[((680, 930), (586, 1100), 60)],
    sourcils=[(730, 380, 170, 100, 2, -20), (1060, 420, 70, 110, 0, -16), (935, 590, 110, 90, 0, -14)], pupilles=[(806, 582, 62, 104), (990, 592, 34, 80)],
    pas=dict(brasG=10, brasD=10), membres=dict(brasG=dict(os=[EPG, (EPG[0], EPG[1] + 150), (EPG[0], EPG[1] + 300), (EPG[0], EPG[1] + 480)], neutre=(50, -16, 4), souple=70), brasD=dict(os=[EPD, (EPD[0], EPD[1] + 150), (EPD[0], EPD[1] + 300), (EPD[0], EPD[1] + 480)], neutre=(-36, -2, -6), souple=70)),
    buste=(20, 20, 1320, 1120), portrait=(20, 20, 1200, 1020), coupe=1122, taille_effets=150, air=(962, 744), cri_air=(1080, 770), pente_cri=-8, calme=dict(brasG0=1.5, brasG1=-2, brasD0=-2, brasD1=-2),
    gestes=dict(
        explique=(1.7, [(0, {'brasD0': -36, 'brasD1': -52, 'brasD2': -6, '=mainD': 'ouverte', 'lacet': 7, 'roul': 3, 'tang': -3, 'penche': 2, 'sourcil': .5, 'regx': 5}), (.36, {'brasD0': -28, 'brasD1': -28, 'brasD2': 12, '=mainD': 'ouverte', 'lacet': 5, 'roul': -1, 'tang': 4, 'ty': 6}), (.66, {'brasD0': -40, 'brasD1': -54, 'brasD2': -12, '=mainD': 'ouverte', 'lacet': 9, 'roul': 4, 'tang': -2, 'sourcil': .6, 'ty': -5}), (.98, {'brasD0': -30, 'brasD1': -36, 'brasD2': 6, '=mainD': 'ouverte', 'lacet': 4, 'tang': 3})]),
        pouce=(1.6, [(0, {'brasD0': -30, 'brasD1': -50, 'brasD2': 36, '=mainD': 'pouce', 'lacet': 6, 'roul': -5, 'tang': 2, 'sourcil': -.3, 'bx': 4}), (.3, {'brasD0': -38, 'brasD1': -40, 'brasD2': 24, '=mainD': 'pouce', 'lacet': 9, 'roul': -4, 'tang': -4, 'ty': -6, 'sourcil': .3}), (.75, {'brasD0': -33, 'brasD1': -46, 'brasD2': 32, '=mainD': 'pouce', 'lacet': 7, 'roul': -5, 'tang': 3, 'ty': 4})]),
        pointe=(1.5, [(0, {'brasD0': -44, 'brasD1': -38, 'brasD2': 4, '=mainD': 'pointe', 'lacet': 10, 'roul': 2, 'tang': -2, 'penche': 3, 'bx': 6, 'sourcil': -.5, 'regx': 6}), (.28, {'brasD0': -36, 'brasD1': -26, 'brasD2': 10, '=mainD': 'pointe', 'lacet': 8, 'tang': 5, 'ty': 5, 'penche': 2}), (.55, {'brasD0': -48, 'brasD1': -40, 'brasD2': 0, '=mainD': 'pointe', 'lacet': 11, 'roul': 3, 'tang': -2, 'penche': 4, 'sourcil': -.6})]),
        hausse=(1.5, [(0, {'brasD0': -34, 'brasD1': -48, 'brasD2': 4, '=mainD': 'ouverte', 'brasG0': 12, 'brasG1': 84, 'brasG2': -14, '=mainG': 'ouverte', 'roul': 7, 'tang': -4, 'ty': -9, 'resp': 1.5, 'sourcil': 1, 'lacet': 2, 'ecrase': .02}), (.55, {'brasD0': -18, 'brasD1': -48, 'brasD2': 16, '=mainD': 'ouverte', 'brasG0': 8, 'brasG1': 64, 'brasG2': -18, '=mainG': 'ouverte', 'roul': -5, 'tang': 2, 'sourcil': .6, 'lacet': -4})]),
        hoche=(1.4, [(0, {'tang': 7, 'ty': 8, 'lacet': 6, 'penche': 1, 'brasD1': -12, 'sourcil': -.2}), (.2, {'tang': -5, 'ty': -6, 'lacet': 7, 'sourcil': .4, 'brasD1': -20}), (.42, {'tang': 7, 'ty': 7, 'lacet': 4, 'penche': 1, 'brasD1': -8}), (.64, {'tang': -3, 'ty': -2, 'lacet': 2, 'sourcil': .3})]),
        tourne=(1.6, [(0, {'lacet': -13, 'roul': -4, 'tx': -8, 'bx': -7, 'penche': -2, 'regx': -9, 'brasD1': -10}), (.6, {'lacet': 12, 'roul': 4, 'tx': 8, 'bx': 7, 'penche': 2, 'regx': 7, 'brasD1': -24, 'brasD2': -10, 'tang': -2}), (.95, {'lacet': 6, 'roul': 2, 'tang': 4, 'regx': 3})])),
    cri={'tang': -8, 'roul': -6, 'zoom': .05, 'ecrase': .02, 'penche': -3, 'ty': -6, 'sourcil': -.4, 'brasG0': 26, 'brasG1': 44, 'brasG2': 0, '=mainG': 'ouverte', 'brasD0': -36, 'brasD1': -16, 'brasD2': -4, '=mainD': 'ouverte', 'bx': -4},
    souffler={'tang': 3, 'roul': 4, 'lacet': 8, 'tx': 12, 'penche': 4, 'bx': 6, 'brasG0': -4, 'brasD0': 6, 'brasD1': 4})
