"""Evan, dessiné à la main. Regarde vers la droite (trois quarts). Page 1200 × 1300, sol à y = 1232."""
from encre import *
BLEU, OMBRE, CLAIR, LIS = '#4f47b8', '#2c1e5c', '#6a66dc', '#b978e6'
PEAU, PEAU_O, PEAU_L = '#dfa03e', '#a8642f', '#fbe3a0'
BLANC, BLANC_O, GANT, GANT_O, GANT_L = '#efe6d4', '#b8a99a', '#dccdb0', '#9c8272', '#f8f0da'
ROUGE, ROUGE_O, ROUGE_L = '#b81f2b', '#6f1620', '#f0563c'

def tete(p, oeil='ouvert', bouche='repos', sourcil=0):
    # --- oreille du fond
    o2 = [(700, 268), (742, 205), (806, 158, 1), (812, 230), (790, 300), (764, 340)]
    p.forme(o2, BLEU, [([(690, 262), (742, 205), (806, 158, 1), (786, 206), (752, 250), (728, 300)], OMBRE)], lis=LIS, lum=(.9, .1), le=12)
    # --- crâne et piques
    crane = [(786, 372), (774, 318), (742, 268), (694, 228), (632, 202), (556, 180), (470, 158), (384, 146), (292, 150, 1), (356, 180), (412, 216), (446, 256, 1),
             (360, 254), (272, 278), (190, 330), (122, 416, 1), (214, 392), (304, 388), (380, 404, 1), (322, 446), (278, 506), (252, 578), (246, 668, 1), (312, 610), (392, 576), (470, 560), (536, 552), (640, 540), (730, 500), (776, 430)]
    ch = p.forme(crane, BLEU, [
        ([(292, 150, 1), (356, 180), (412, 216), (452, 262, 1), (560, 268, 1), (500, 222), (430, 184), (360, 160)], OMBRE),
        ([(122, 416, 1), (214, 392), (304, 388), (384, 408, 1), (486, 360, 1), (430, 330), (356, 322), (280, 336), (204, 366)], OMBRE),
        ([(246, 668, 1), (312, 610), (392, 576), (470, 560), (560, 560, 1), (520, 520), (492, 462, 1), (430, 466), (366, 498), (306, 562)], OMBRE)], lis=LIS, le=13)
    p.fuseau([(446, 256), (500, 262), (548, 284)], 5); p.fuseau([(380, 404), (430, 392), (480, 398)], 5)
    # --- oreille de devant
    o1 = [(494, 316), (506, 258), (532, 200), (572, 146, 1), (606, 196), (630, 250), (642, 296), (598, 292), (540, 300)]
    oc = trace(o1); p.plein(oc, BLEU); p.clip(oc); p.plein([(470, 330), (506, 250), (532, 200), (572, 146, 1), (562, 206), (552, 256), (556, 312)], OMBRE); p.fin(); p.plein([(452, 276, 1), (480, 290), (497, 318), (540, 300, 1), (512, 262)], OMBRE)
    p.lisere(oc, LIS, 10, (.5, -.6)); p.encre(o1[:7], 5, ferme=False)
    p.forme([(562, 272, 1), (566, 232), (579, 196, 1), (602, 232), (616, 268, 1), (590, 262)], PEAU_O, [([(560, 284, 1), (574, 250), (598, 246), (620, 280, 1)], PEAU)], e=3.5)
    visage(p, oeil, bouche, sourcil)

MUSEAU = [(508, 476), (530, 462), (566, 476), (616, 500), (672, 502), (722, 486), (762, 484), (784, 502), (778, 532), (746, 562), (692, 584), (626, 592), (566, 582), (522, 554), (502, 516)]
DEDANS, LANGUE, LANGUE_O, DENTS = '#5c1020', '#e8707c', '#c04e60', '#fbf8f0'
def machoire(d, dx=0):
    """Le menton descend de d (le haut du museau ne bouge pas)."""
    return [(x + dx * max(0, min(1, (y - 500) / 80)), y + d * max(0, min(1, (y - 496) / 90)) ** .8) for x, y in MUSEAU]
def gueule(p, haut, bas, dents=0, langue=.5, e=5.):
    """Bouche ouverte, sur la joue de devant : lèvre du haut de gauche à droite, lèvre du bas de droite à gauche."""
    q = trace([(*haut[0], 1)] + haut[1:-1] + [(*haut[-1], 1)] + bas); p.plein(q, DEDANS); p.clip(q); xs = [x for x, _ in bas]; yb = max(y for _, y in bas); yh = min(y for _, y in haut); cx = sum(xs) / len(xs); l = (max(xs) - min(xs)) * .62; h = (yb - yh) * langue
    if langue: p.plein(rond(cx, yb + h * .35, l, h), LANGUE); p.fuseau([(cx + 2, yb - h * .5), (cx + 4, yb)], 4, LANGUE_O)
    if dents: p.plein(skia.Op(trace(haut + [(x, y + dents) for x, y in haut[::-1]]), q, skia.PathOp.kIntersect_PathOp), DENTS); p.fuseau([(x, y + dents) for x, y in haut], 3, '#8a7a80', .6, .6)
    p.fin(); p.encre(q, e)
def visage(p, oeil, bouche, d):
    yeux = [(530, 452), (518, 410), (530, 362), (562, 328), (602, 322), (644, 352), (676, 398), (702, 446, 1), (728, 412), (758, 382), (786, 366), (796, 404), (790, 448), (770, 492), (720, 510), (640, 512), (572, 490)]
    serre = oeil in ('clos', 'serre'); y = p.forme(yeux, BLEU if serre else BLANC, [] if serre else [([(500, 420), (520, 350), (562, 318), (606, 312), (654, 348), (702, 440, 1), (740, 386), (800, 350), (790, 390), (752, 410), (704, 470, 1), (668, 412), (636, 368), (598, 344), (560, 350), (534, 392), (532, 440)], BLANC_O)], e=5)
    p.clip(y)
    if not serre:
        for x, yy, rx, ry, a in ((636, 440, 21, 49, 9), (742, 448, 15, 41, 13)):
            p.plein(rond(x, yy, rx + 4, ry + 4, a), p.noir); q = rond(x, yy, rx, ry, a); p.plein(q, '#8fb02a', deg=((x, yy - ry), (x, yy + ry), ['#3f5c12', '#86a826', '#c8e05a'])); p.clip(q); p.plein(rond(x + 1, yy + 3, rx * .58, ry * .66, a), p.noir); p.fin(); p.plein(rond(x + 2, yy - ry * .42, rx * .42, ry * .24, a), '#ffffff')
        if oeil == 'mi':
            for pp in ([(490, 300, 1), (702, 300, 1), (700, 446, 1), (660, 424), (600, 412), (545, 418), (505, 434, 1)], [(702, 300, 1), (830, 300, 1), (820, 420, 1), (780, 418), (740, 426), (702, 446, 1)]): p.plein(pp, BLEU)
            p.fuseau([(514, 430), (545, 418), (600, 412), (660, 424), (704, 448)], 8, a=.5, b=.5); p.fuseau([(704, 448), (740, 426), (780, 418), (800, 418)], 8, a=.5, b=.5)
    elif oeil == 'clos':
        p.plein([(510, 300, 1), (800, 300, 1), (800, 372), (750, 400), (702, 462, 1), (660, 400), (600, 356), (545, 366), (520, 420)], OMBRE)
        p.fuseau([(528, 440), (560, 470), (606, 480), (654, 472), (692, 452)], 10, a=.3, b=.2); p.fuseau([(722, 458), (750, 468), (776, 460), (794, 438)], 10, a=.2, b=.3)
    else:
        p.plein([(510, 300, 1), (800, 300, 1), (800, 372), (750, 400), (702, 462, 1), (660, 400), (600, 356), (545, 366), (520, 420)], OMBRE)
        p.fuseau([(534, 404), (580, 424), (640, 446), (692, 458)], 10, a=.2, b=.3); p.fuseau([(540, 474), (590, 466), (640, 460), (692, 460)], 8, a=.1, b=.3); p.fuseau([(790, 396), (760, 424), (724, 452)], 10, a=.2, b=.3); p.fuseau([(784, 462), (754, 462), (722, 456)], 7, a=.1, b=.3)
    p.fin()
    # arcade : elle pince le regard
    arc = [(512, 392), (520, 336), (556, 290), (606, 276), (656, 300), (692, 348), (712, 392), (730, 364), (764, 330), (800, 318), (812, 352), (800, 404, 1), (796, 372), (778, 368), (744, 394), (712, 440), (700, 462, 1), (680, 420), (648, 370), (606, 332), (566, 334), (534, 364), (522, 410, 1)]
    a = p.forme(arc, BLEU, [([(516, 400), (530, 356), (566, 326), (608, 324), (650, 362), (684, 420), (701, 470, 1), (716, 430), (748, 384), (786, 356), (806, 372), (800, 420), (700, 500), (500, 420)], OMBRE)], e=0)
    p.lisere(a, LIS, 11); p.encre(arc[:-1], 5, ferme=False); p.fuseau([(804, 398), (794, 370), (776, 368), (744, 396), (712, 444), (701, 464)], 9, a=.5); p.fuseau([(701, 464), (680, 420), (648, 370), (606, 332), (566, 334), (534, 364), (520, 414)], 13, a=.5)
    p.fuseau([(712, 392), (706, 372), (710, 350)], 5)
    # museau, bouche, nez
    M = machoire({'petite': 8, 'grande': 30, 'rond': 20, 'cri1': 66, 'cri2': 96}.get(bouche, 0), {'cri1': -14, 'cri2': -24}.get(bouche, 0)); ombre = [(500, 470), (524, 520), (580, 560), (660, 570), (740, 548), (790, 500), (800, 560), (700, 620), (540, 610), (480, 540)]; de = M[11][1] - MUSEAU[11][1]
    if bouche.startswith('souffle'): g = 1 + (bouche == 'souffle2') * .5; M = [(x - (14 * g if x < 560 else 0) + (6 * g if x > 740 and y > 500 else 0), y + (10 * g if y > 540 else -3 * g if y < 480 else 0)) for x, y in MUSEAU]; M[2] = (560, 466)
    p.forme(M, PEAU, [([(x, y + de * max(0, min(1, (y - 480) / 90))) for x, y in ombre], PEAU_O)], e=5, lis=[(PEAU_L, 8, (.1, -1), .5)])
    if bouche == 'repos': p.fuseau([(534, 512), (556, 540), (594, 554), (636, 552)], 5); p.fuseau([(528, 526), (530, 512), (544, 504)], 4.5)
    elif bouche == 'petite': gueule(p, [(536, 512), (572, 528), (618, 536), (664, 530)], [(646, 552), (606, 562), (562, 548)], langue=.45)
    elif bouche == 'grande': gueule(p, [(532, 508), (570, 522), (624, 530), (690, 522)], [(680, 562), (640, 592), (584, 588), (546, 554)], dents=9)
    elif bouche == 'rond': gueule(p, [(588, 540), (600, 526), (618, 522), (636, 530), (642, 546)], [(638, 572), (618, 586), (598, 578), (588, 560)], langue=.35)
    elif bouche == 'cri1': gueule(p, [(526, 500), (572, 512), (640, 518), (722, 506)], [(722, 560), (690, 622), (616, 640), (556, 592)], dents=15)
    elif bouche == 'cri2': gueule(p, [(522, 498), (570, 510), (640, 516), (730, 502)], [(732, 574), (690, 654), (604, 670), (544, 604)], dents=17)
    elif bouche.startswith('souffle'): p.forme(rond(742, 540, 13, 12), DEDANS, e=5); p.fuseau([(712, 522), (720, 540), (714, 560)], 4.5); p.fuseau([(532, 520), (540, 506), (556, 500)], 4)
    if bouche in ('grande', 'petite', 'cri1', 'cri2'): p.fuseau([(522, 524), (527, 509), (542, 501)], 4.5)
    p.forme([(730, 488), (752, 475), (784, 471), (808, 478), (797, 495), (770, 505), (745, 502)], '#15121c', e=3); p.fuseau([(754, 484), (770, 479), (787, 480)], 6, '#ffffff')

# ------------------------------------------------------------------------------------------- corps
def manchon(p, x, y, l, a=0, c=(GANT, GANT_O, GANT_L)):
    """Tissu en deux plis (gants et chaussettes). l = largeur ; x, y = milieu du bas."""
    p.c.save(); p.c.translate(x, y); p.c.rotate(a); k = l / 130; p.c.scale(k, k)
    haut = [(-52, -84), (-20, -96), (28, -94), (60, -82), (68, -58), (56, -40), (0, -34), (-58, -42), (-68, -62)]; bas = [(-62, -46), (-20, -56), (40, -54), (70, -42), (80, -16), (62, 8), (4, 18), (-60, 8), (-78, -18)]
    for f, o, h in ((haut, [(-80, -60), (-30, -58), (6, -66), (-2, -48), (40, -58), (80, -74), (80, -20), (-80, -20)], (-38, -74, 34, 7, -14)), (bas, [(-90, -14), (-30, -14), (18, -24), (8, -4), (60, -16), (90, -34), (90, 30), (-90, 30)], (-36, -34, 30, 7, -14))):
        p.forme(f, c[0], [(o, c[1])], e=5 / k, lis=[(c[2], 8, (-.3, -1), .4)])
    p.fuseau([(20, -60), (44, -66), (58, -76)], 4.5 / k); p.fuseau([(66, -30), (44, -24), (26, -10)], 4.5 / k); p.c.restore()

def chaussure(p, x, y, sens=1, a=0, e=1.):
    """Repère : cheville en (0, 0), sol vers y = 150, pointe vers la droite."""
    p.c.save(); p.c.translate(x, y); p.c.rotate(a); p.c.scale(sens * e, e)
    dessus = [(-66, -6), (-82, 50), (-88, 118, 1), (246, 122, 1), (222, 78), (168, 34), (104, 2), (62, -18), (0, -30)]
    d = p.forme(dessus, ROUGE, [([(-100, 60), (-30, 84), (60, 82), (150, 92), (260, 124), (260, 140), (-100, 140)], ROUGE_O), ([(-90, -20), (-50, 10), (-52, 70), (-70, 130), (-110, 130)], ROUGE_O)]); p.lisere(d, ROUGE_L, 12, (.35, -1), .45)
    bande = [(56, -24, 1), (112, 2, 1), (158, 60), (172, 124, 1), (104, 124, 1), (92, 60), (64, 14)]; p.clip(d); p.forme(bande, BLANC, [([(60, 10), (96, 50), (112, 130), (80, 130)], BLANC_O), ([(90, 84), (190, 90), (190, 130), (90, 130)], BLANC_O)], e=4.5); p.fin()
    p.forme([(116, 62, 1), (168, 58, 1), (178, 108, 1), (122, 112, 1)], '#d9a53c', [([(110, 92), (182, 88), (182, 120), (110, 120)], '#8f5f22')], e=4.5); p.forme([(130, 74, 1), (158, 72, 1), (164, 97, 1), (133, 99, 1)], BLANC_O, e=3.5); p.encre(d, 5)
    sem = [(-92, 112, 1), (40, 120), (150, 120), (252, 116, 1), (262, 134), (236, 154), (100, 160), (-60, 156), (-94, 142)]; p.forme(sem, BLANC, [([(-100, 138), (60, 142), (200, 140), (280, 128), (280, 170), (-100, 170)], BLANC_O)], e=5); p.c.restore()
    manchon(p, x - 2 * sens, y + 4, 156 * e, a)

def corps(p):
    # queue et pointes du dos
    p.forme([(560, 800), (500, 822), (452, 820), (408, 798, 1), (440, 850), (500, 876), (570, 868)], BLEU, [([(408, 798, 1), (460, 836), (520, 846), (580, 840), (570, 880), (480, 890)], OMBRE)], lis=LIS, le=9)
    for pts, o in (([(566, 690), (520, 700), (474, 728), (438, 786, 1), (490, 776), (540, 782), (580, 800)], [(438, 786, 1), (492, 748), (560, 744), (600, 760), (580, 810), (480, 800)]), ([(590, 606), (530, 618), (478, 650), (442, 706, 1), (498, 690), (546, 692), (590, 720)], [(442, 706, 1), (494, 668), (560, 660), (610, 680), (590, 730), (480, 716)])): p.forme(pts, BLEU, [(o, OMBRE)], lis=LIS, le=11)
    # jambes
    for L, w, om in (([(664, 806), (704, 894), (728, 980), (732, 1096)], [80, 54, 45, 45], -1), ([(590, 808), (556, 894), (522, 986), (504, 1102)], [88, 58, 47, 47], 1)):
        t = tube(L, w); p.forme(t, BLEU, [(tube([(x - 20, y) for x, y in L], [v * .8 for v in w]), OMBRE)], e=5, lis=[(LIS, 9, (1, -.2), .5)])
    chaussure(p, 734, 1130, 1, 0, .86); chaussure(p, 500, 1136, -1, 0, .86)
    # tronc
    tr = [(596, 556), (572, 602), (550, 660), (536, 726), (544, 790), (582, 838), (636, 852), (690, 834), (716, 784), (718, 722), (706, 656), (688, 602), (670, 556)]
    c = p.forme(tr, BLEU, [([(540, 556), (600, 596), (588, 690), (582, 764), (608, 826), (660, 864), (560, 880), (500, 770)], OMBRE)], lis=[(LIS, 9, (1, -.1), .5)])
    v = [(666, 624), (632, 650), (616, 708), (620, 772), (648, 810), (688, 806), (712, 766), (714, 706), (698, 650)]; p.clip(c); p.forme(v, PEAU, [([(600, 640), (648, 656), (638, 730), (650, 780), (700, 800), (680, 840), (600, 820)], PEAU_O)], e=4.5, lis=[(PEAU_L, 7, (1, -.3), .6)]); p.fin(); p.encre(c, 5)

def bras(p, x, y):
    """Bras tendu vers le bas depuis l'épaule (x, y) ; coude à +150, poignet à +292."""
    t = tube([(x, y), (x + 3, y + 80), (x, y + 150), (x, y + 230), (x, y + 304)], [44, 47, 42, 42, 40]); p.forme(t, PEAU, [([(x - 40, y - 40), (x - 8, y - 10), (x - 6, y + 150), (x - 4, y + 320), (x - 50, y + 320)], PEAU_O)], lis=[(PEAU_L, 7, (1, -.1), .55)])

# ------------------------------------------------------------------------------------------- mains (poignet en (0, 0), doigts vers le bas)
def doigt(p, pts, w, om=1, e=5.):
    t = tube(pts, w); d = np.array(pts[-1][:2], float) - pts[0][:2]; d /= np.hypot(*d); n = np.array([-d[1], d[0]]) * om; p.forme(t, GANT, [(tube([(x + n[0] * w[0] * .42, y + n[1] * w[0] * .42) for x, y, *_ in pts], [v * .72 for v in w]), GANT_O)], e=e, lis=[(GANT_L, 6, tuple(-n), .6)]); return t
def main(p, x, y, pose='poing'):
    p.c.save(); p.c.translate(x, y)
    if pose == 'ouverte':
        for pts, w in (([(-34, 84), (-54, 130), (-74, 172)], [38, 34, 28]), ([(-10, 96), (-20, 150), (-30, 206)], [40, 37, 30]), ([(18, 96), (20, 152), (20, 212)], [40, 37, 30]), ([(40, 84), (56, 134), (68, 184)], [39, 35, 29])): doigt(p, pts, w)
        pa = [(-44, 0), (-56, 46), (-52, 96), (-18, 118), (26, 116), (58, 92), (62, 44), (46, 0)]; p.plein(trace(pa), GANT); p.clip(pa); p.plein([(-70, 0), (-30, 20), (-26, 70), (-36, 130), (-80, 120)], GANT_O); p.fin(); p.encre([(-44, 0), (-56, 46), (-54, 92)], 5, ferme=False); p.encre([(46, 0), (62, 44), (60, 88)][::-1], 5, ferme=False)
        doigt(p, [(40, 34), (86, 56), (112, 96)], [46, 40, 30], 1); p.plein(rond(36, 34, 24), GANT); p.fuseau([(34, 62), (16, 78), (-16, 84)], 4)
    else:
        if pose == 'pointe': doigt(p, [(34, 92), (40, 160), (42, 226)], [42, 38, 30])
        f = [(-52, 0), (-76, 48), (-76, 102), (-50, 142), (-4, 154), (44, 146), (74, 112), (78, 56), (54, 0)]
        ch = p.forme(f, GANT, [([(-100, 20), (-50, 40), (-44, 90), (-14, 120), (40, 122), (90, 96), (90, 170), (-100, 170)], GANT_O)], lis=[(GANT_L, 8, (.5, -.9), .5)])
        for a in ([(-42, 148), (-40, 122), (-30, 102)], [(-8, 155), (-8, 128), (0, 106)], [(28, 152), (26, 126), (30, 104)]): p.fuseau(a, 5, b=.05, a=.7)
        if pose == 'pouce': doigt(p, [(40, 56), (96, 40), (146, 20)], [52, 48, 36], 1); p.plein(rond(36, 58, 25), GANT); p.fuseau([(58, 84), (40, 88), (22, 78)], 4.5)
        else: doigt(p, [(54, 30), (74, 76), (34, 104)], [44, 42, 32], 1); p.plein(rond(46, 24, 24), GANT)
    p.c.restore(); manchon(p, x, y + 22, 128)

# ------------------------------------------------------------------------------------------- montage
EPG, EPD = (572, 640), (692, 636)                                               # épaules ; les bras sont dessinés pendants, le mannequin les plie
def feuille(f, *a, **k): p = Page(); f(p, *a, **k); return p.image()
def morceaux():
    t = lambda o, b: feuille(tete, o, b)
    return dict(brasD=feuille(bras, *EPD), corps=feuille(corps), brasG=feuille(bras, *EPG),
        tete=dict(repos=t('ouvert', 'repos'), petite=t('ouvert', 'petite'), grande=t('ouvert', 'grande'), rond=t('ouvert', 'rond'), mi=t('mi', 'repos'), clin=t('clos', 'repos'), cri1=t('serre', 'cri1'), cri2=t('serre', 'cri2'), souffle1=t('mi', 'souffle1'), souffle2=t('mi', 'souffle2')),
        mainD={n: feuille(main, EPD[0], EPD[1] + 292, n) for n in ('poing', 'ouverte', 'pouce', 'pointe')}, mainG={n: feuille(main, EPG[0], EPG[1] + 292, n) for n in ('poing', 'ouverte')})
def tout(p):
    for x, o, b in ((0, 'ouvert', 'grande'), (0, 'serre', 'cri2')): tete(p, o, b); p.c.translate(0, 620)

D = dict(pas=dict(brasG=8, brasD=8), sens=1, hanche=(630, 800), pieds=1050, epaules=(632, 640), cou=(632, 580), crane=(645, 400, 190, 195, 120), bosses=[(770, 490, 60, 42), (660, 530, 100, 14), (600, 230, 60, -25), (790, 230, 60, -45)],
    piques=[((540, 220), (292, 150), 75), ((470, 330), (122, 416), 90), ((480, 480), (246, 668), 90)], oreilles=[((574, 290), (572, 146), 55), ((755, 310), (806, 158), 50)], queues=[((560, 850), (408, 798), 50), ((560, 745), (438, 786), 42), ((560, 660), (442, 706), 42)],
    sourcils=[(610, 320, 125, 85, 3, -22), (770, 360, 60, 65, 0, -16), (704, 410, 75, 70, 0, -16)], pupilles=[(637, 440, 46, 66), (743, 448, 34, 56)],
    membres=dict(brasG=dict(os=[EPG, (572, 790), (572, 932), (572, 1060)], neutre=(56, -112, 30), souple=52), brasD=dict(os=[EPD, (692, 786), (692, 928), (692, 1060)], neutre=(-22, -30, 4), souple=44)),
    buste=(110, 110, 960, 820), portrait=(110, 110, 900, 640), taille_effets=135, air=(776, 544), cri_air=(840, 560), pente_cri=-4, calme=dict(brasG0=1.5, brasG1=-2, brasD0=-2, brasD1=-3, brasD2=-3),
    gestes=dict(
        explique=(1.7, [(0, {'brasD0': -14, 'brasD1': -62, 'brasD2': -26, '=mainD': 'ouverte', 'lacet': 7, 'roul': 3, 'tang': -3, 'penche': 2, 'sourcil': .5, 'regx': 3}), (.36, {'brasD0': -6, 'brasD1': -36, 'brasD2': 6, '=mainD': 'ouverte', 'lacet': 5, 'roul': -1, 'tang': 4, 'ty': 5}), (.66, {'brasD0': -18, 'brasD1': -66, 'brasD2': -34, '=mainD': 'ouverte', 'lacet': 9, 'roul': 4, 'tang': -2, 'sourcil': .6, 'ty': -4}), (.98, {'brasD0': -8, 'brasD1': -44, 'brasD2': 0, '=mainD': 'ouverte', 'lacet': 4, 'tang': 3})]),
        pouce=(1.6, [(0, {'brasD0': -16, 'brasD1': -70, 'brasD2': 44, '=mainD': 'pouce', 'lacet': 6, 'roul': -6, 'tang': 2, 'sourcil': -.3, 'bx': 4}), (.3, {'brasD0': -22, 'brasD1': -56, 'brasD2': 30, '=mainD': 'pouce', 'lacet': 9, 'roul': -4, 'tang': -4, 'ty': -5, 'sourcil': .3}), (.75, {'brasD0': -18, 'brasD1': -64, 'brasD2': 40, '=mainD': 'pouce', 'lacet': 7, 'roul': -5, 'tang': 3, 'ty': 3})]),
        pointe=(1.5, [(0, {'brasD0': -48, 'brasD1': -30, 'brasD2': 0, '=mainD': 'pointe', 'lacet': 10, 'roul': 2, 'tang': -2, 'penche': 4, 'bx': 6, 'sourcil': -.5, 'regx': 4}), (.28, {'brasD0': -40, 'brasD1': -22, 'brasD2': 8, '=mainD': 'pointe', 'lacet': 8, 'tang': 5, 'ty': 4, 'penche': 3}), (.55, {'brasD0': -52, 'brasD1': -32, 'brasD2': -4, '=mainD': 'pointe', 'lacet': 11, 'roul': 3, 'tang': -2, 'penche': 5, 'sourcil': -.6})]),
        hausse=(1.5, [(0, {'brasD0': -18, 'brasD1': -46, 'brasD2': -8, '=mainD': 'ouverte', 'brasG0': 12, 'brasG1': -6, 'roul': 8, 'tang': -4, 'ty': -8, 'resp': 1.5, 'sourcil': 1, 'lacet': 2, 'ecrase': .02}), (.55, {'brasD0': -10, 'brasD1': -36, 'brasD2': 0, '=mainD': 'ouverte', 'brasG0': 4, 'roul': -6, 'tang': 2, 'sourcil': .6, 'lacet': -4})]),
        hoche=(1.4, [(0, {'tang': 7, 'ty': 7, 'lacet': 6, 'penche': 2, 'brasD1': -12, 'sourcil': -.2}), (.2, {'tang': -5, 'ty': -5, 'lacet': 7, 'sourcil': .4, 'brasD1': -20}), (.42, {'tang': 7, 'ty': 6, 'lacet': 4, 'penche': 2, 'brasD1': -8}), (.64, {'tang': -3, 'ty': -2, 'lacet': 2, 'sourcil': .3})]),
        tourne=(1.6, [(0, {'lacet': -14, 'roul': -5, 'tx': -8, 'bx': -7, 'penche': -2, 'regx': -5, 'brasD1': -10}), (.6, {'lacet': 12, 'roul': 5, 'tx': 8, 'bx': 7, 'penche': 2, 'regx': 5, 'brasD1': -24, 'brasD2': -10, 'tang': -2}), (.95, {'lacet': 6, 'roul': 2, 'tang': 4, 'regx': 2})])),
    cri={'tang': -9, 'roul': -7, 'zoom': .06, 'ecrase': .03, 'penche': -5, 'ty': -6, 'sourcil': -.8, 'brasG0': 30, 'brasG1': 50, 'brasG2': -10, '=mainG': 'ouverte', 'brasD0': -20, 'brasD1': 2, 'brasD2': -16, '=mainD': 'ouverte', 'bx': -4},
    souffler={'tang': 3, 'roul': 5, 'lacet': 9, 'tx': 12, 'penche': 6, 'bx': 6, 'brasG0': -4, 'brasD0': 8, 'brasD1': 6})
