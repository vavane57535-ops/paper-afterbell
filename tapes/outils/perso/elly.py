"""Elly, d'après son dessin en couleur : cheveux verts en bataille, grandes oreilles de chien cassées qui retombent, œil d'encre à reflet blanc,
menton mal rasé, foulard sombre, longue blouse blanche à trois boutons qui s'ouvre et s'évase jusqu'aux chevilles, pantalon brun, gros souliers noirs.
Fabrique : python tapes/outils/perso/elly.py [sortie.glb]   (ateliers communs lus dans requiem/outils)"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils'))
from uniformes import *
sys.path.append(ICI)
from calque import *
from elly_meches import *
from elly_poses import RIG, poses
from sculpt import poids as _P0
ENCRE = '#1a1424'; VERT, VERT2, BLANC, OMBRE, PEAU, BRUN, FOULARD, FOULARD2, SOULIER, SEMELLE = '#446b41', '#355634', '#cccccc', '#9b99ab', '#d2b0b0', '#463433', '#38343d', '#141119', '#2b2633', '#15111c'

def fabrique():
    p = Perso(R=(.133, .146, .142), encre=ENCRE, z=.022, **RIG); H = 1.75; s, ny, hy, sy, d, R, Hc = p.s, p.ny, p.hy, p.sy, p.d, p.R, p.Hc
    visage_plat(p, PEAU)
    # ── tête : tout est relevé sur le dessin (pixels) ──
    T = Repere(452, 543, ny + .002, .00101); K_ = T.k; hp = lambda py: float(T((0, py))[1])
    # tignasse : fond sur tout le tour, puis trois couches de mèches courtes qui rebiquent
    G = Tignasse(p, [1.768, 1.755, 1.715, 1.64, 1.56, 1.48, 1.425, 1.385], [.030, .085, .140, .176, .186, .180, .162, .128], [.035, .095, .150, .182, .186, .172, .146, .112], [-.030, -.030, -.030, -.030, -.034, -.040, -.046, -.050], VERT, ENCRE, [('nuque_0', 180), ('nuque_G', 138), ('nuque_D', -138), ('cote_G', 98), ('cote_D', -98)], 1.52, 1.39, ep=6, lisere=5.)
    G.fond(.96, lambda y: .030 + .075 * ss(1.53, 1.62, y) - .10 * ss(1.47, 1.40, y), n=20, anneaux=11, plume=.6)
    k_ = dict(alea=.018, plume=.9, n=10, c=7, plis=1, ep=.22, larg=(.60, 1., .92, .58, 0))
    anneau(G, 1.60, 1.375, [112, 131, 150, 168, 187, 206, 225, 246], .050, [14, 20, 12, -16, 16, -12, -20, -14], .40, -.012, graine=4, r0=.86, **k_)
    anneau(G, 1.71, 1.510, [104, 130, 157, 185, 212, 238, 258], .056, [16, 20, 13, -16, -12, -20, -16], .38, -.010, graine=7, r0=.86, **k_)
    anneau(G, 1.765, 1.620, [120, 152, 200, 236], .062, [18, 13, -14, -18], .26, -.012, graine=9, r0=.74, **k_)
    # touffes des côtés, telles que dessinées : crochets qui rebiquent vers l'extérieur
    EL = lambda L: [(452 + (q[0] - 452) * 1.10, 440 + (q[1] - 440) * 1.04, *q[2:]) for q in L]  # plus loin que l'oreille : agrandi d'autant
    zt = lambda x, y: .060 - .55 * np.maximum(np.abs(x) - .13, 0) - .06 * ss(1.50, 1.40, y)
    tG = [(588, 400), (640, 420), (655, 438), (666, 455), (669, 476), (664, 495), (656, 511), (661, 526), (677, 535), (694, 530), (709, 515, 1), (699, 536), (680, 546), (656, 545), (636, 533), (622, 546), (604, 557), (584, 563, 1), (596, 546), (599, 533), (590, 527), (577, 536), (568, 549), (553, 554, 1), (550, 535), (566, 505), (578, 470), (586, 440)]
    tD = [(338, 396), (290, 398), (262, 405), (242, 416), (221, 427, 1), (240, 434), (262, 433), (284, 423, 1), (269, 437), (260, 452), (260, 470), (267, 483), (275, 492, 1), (278, 477), (286, 467), (296, 470), (299, 480), (291, 493), (276, 506, 1), (298, 502), (318, 492), (346, 488), (352, 470), (340, 430)]
    p.plus(coussin('touffe_G', EL(tG), T, zt, VERT, G.att, av=.55, ar=1.1, hav=.020, har=.055, pas=11, bordpas=6, bord=9, traits=[(EL(z), *q) for z, *q in [([(634, 456), (633, 478), (616, 502), (586, 520), (556, 532)], 8, (.9, 1, 1, .8)), ([(634, 456), (639, 484), (632, 508), (624, 526)], 8, (.9, 1, .8)), ([(620, 504), (626, 518), (633, 532)], 8, (.9, 1, .8)), ([(586, 405), (590, 446), (578, 484), (556, 520)], 8)]]))
    p.plus(coussin('touffe_D', EL(tD), T, zt, VERT, G.att, av=.55, ar=1.1, hav=.020, har=.055, pas=11, bordpas=6, bord=9, traits=[(EL([(299, 402), (299, 430), (308, 456), (326, 476), (344, 484)]), 9, (.8, 1, 1, .8))]))
    # mèches qui encadrent le visage et reviennent en pointe sur la joue
    zj = lambda x, y: .104 - 1.5 * np.maximum(np.abs(x) - .108, 0)
    p.plus(coussin('joue_G', [(552, 380), (590, 400), (592, 440), (580, 482), (556, 504), (515, 511, 1), (544, 497), (558, 478), (565, 452), (563, 425)], T, zj, VERT, 'tete', av=.4, ar=2.2, hav=.012, har=.06, pas=10, bordpas=6, bord=8))
    p.plus(coussin('joue_D', [(346, 385), (302, 392), (300, 430), (308, 460), (326, 479), (346, 485), (368, 479, 1), (346, 465), (333, 442), (329, 415)], T, zj, VERT, 'tete', av=.4, ar=2.2, hav=.012, har=.06, pas=10, bordpas=6, bord=8))
    # frange d'un seul tenant : trois pointes courbes, un trou de peau à sa droite
    fr = [(330, 250), (360, 222), (400, 206), (450, 200), (500, 206), (548, 225), (575, 262), (588, 320), (591, 380), (592, 420), (588, 452), (577, 482), (556, 503), (516, 509, 1), (545, 499), (559, 480), (567, 455), (566, 428), (552, 402), (530, 378), (505, 362, 1), (507, 388), (499, 412), (479, 437), (446, 452, 1), (456, 428), (452, 408, 1), (443, 422), (420, 440), (386, 452), (354, 455), (341, 446, 1), (364, 424), (380, 398), (390, 353, 1), (366, 380), (334, 392, 1), (329, 418), (330, 442), (342, 464), (366, 480, 1), (345, 483), (318, 468), (303, 440), (300, 400), (304, 330)]
    zq = coque(0, Hc[1], Hc[2], .205, .235, R[2] + .034); zd = lambda x, y: zq(x, y) - .055 * ss(.80, 1.12, np.hypot(np.asarray(x) / R[0], (np.asarray(y) - Hc[1]) / R[1])) * ss(1.53, 1.47, y); p.plus(coussin('frange', fr, T, zd, VERT, 'tete', av=.42, ar=.42, hav=.020, har=.020, pas=12, bordpas=7, bord=0, traits=[(fr[9:21], 9, (.3, 1, 1, .4)), (fr[20:26], 9, (.7, 1, 1, .8)), (fr[25:32], 9, (.7, 1, 1, .8)), (fr[31:35], 9, (.7, 1, 1)), (fr[34:41], 8, (.8, 1, 1, .5)), (fr[40:], 7, (.4, 1, .6)), ([(388, 226), (391, 250), (420, 246), (455, 266), (505, 260), (525, 265), (543, 286)], 10, (.7, 1, 1, .8)), ([(461, 388), (485, 389), (508, 393)], 7), ([(390, 353), (396, 344)], 8), ([(452, 408), (462, 387)], 9)]))
    # la bosse entre les oreilles, fondue dans le crâne ; deux épis derrière les oreilles
    p.plus(coussin('bosse', [(425, 262), (440, 215), (450, 201), (470, 196), (488, 191), (502, 200), (512, 220), (530, 262)], T, lambda x, y: .045 - .05 * ss(1.70, 1.76, y), VERT, 'tete', av=.8, ar=1.2, hav=.05, har=.10, pas=13, bord=0))
    p.plus(coussin('epi_D', [(352, 218), (325, 206), (306, 192), (285, 171, 1), (299, 200), (320, 222), (345, 240)], T, lambda x, y: -.03 + 0 * x, VERT, 'tete', hav=.02, har=.02, pas=9, bord=8)); p.plus(coussin('epi_G', [(630, 280), (648, 277), (666, 271), (681, 262, 1), (673, 281), (655, 300), (630, 310)], T, lambda x, y: -.02 + 0 * x, VERT, 'tete', hav=.02, har=.02, pas=9, bord=8))
    # ── oreilles de chien : une racine large qui monte du crâne, un pli presque plat, puis le pan qui retombe en s'évasant vers l'extérieur et l'arrière ──
    OD = [(452, 236, 1), (446, 205), (443, 178), (437, 160, 1), (405, 152), (374, 152), (361, 158, 1), (340, 192), (290, 250), (240, 305), (218, 332), (212, 352), (221, 375), (245, 394), (280, 402), (308, 397), (322, 387), (334, 360), (342, 330), (353, 298), (370, 260), (388, 228), (405, 236)]
    OG = [(499, 236, 1), (516, 219), (530, 191), (546, 161, 1), (566, 156), (590, 163), (612, 174, 1), (614, 200), (626, 237), (645, 276), (661, 303), (686, 347), (701, 376), (701, 392), (690, 412), (660, 430), (630, 441), (604, 444, 1), (590, 425), (574, 395), (563, 350), (555, 318), (549, 285), (532, 256)]
    for nom, P, g, a, b, tr in (('oreille_D', OD, -1, (400, 200), (262, 385), [([(406, 212), (388, 228), (370, 262), (352, 300)], 9)]), ('oreille_G', OG, 1, (565, 205), (640, 425), [([(557, 192), (552, 240), (550, 285)], 9)])):
        zo = lambda x, y, xi=.135 if g > 0 else .100, xb=.089 if g > 0 else .070: zd(x, y) + .030 + .035 * ss(1.66, 1.74, y) - (.32 if xi > .12 else .0) * np.maximum(np.abs(x) - xi, 0) - .075 * ss(xb + .008, xb - .014, np.abs(x)) * ss(1.768, 1.738, y); C = [V3(*T(q), zo(*T(q))) for q in (a, tuple((np.array(a) * .45 + np.array(b) * .55)), b)]
        l = p.chaine(nom, C, 2, 'tete', raide=95, amorti=6, max=.26, poids=.45); y0, y1 = T(a)[1], T(b)[1]
        def Wo(v, y0=y0, y1=y1): t = np.clip((y0 - v[:, 1]) / (y0 - y1), 0, 1); k = ss(.25, .8, t); b_ = ss(.55, 1., t); return np.stack([1 - k + 1e-9, k * (1 - b_), k * b_], 1)
        p.plus(coussin(nom, P, T, zo, VERT, Libre(['tete', *l], Wo), av=.30, ar=.34, hav=.013, har=.016, pas=14, bordpas=9, bord=9, traits=tr, dos=[([(np.mean([q[0] for q in P]) + 6 * g, 215), (np.mean([q[0] for q in P]) + 22 * g, 330)], 7)]))
        # racine : le dos de l'oreille, du crâne jusqu'au pli
        xs = [float(T((q, 200))[0]) for q in ((398, 402, 408) if g < 0 else (578, 566, 552))]; p.plus(tuyau('racine_' + nom[-1], [(xs[0], hp(163), .020), (xs[1], hp(195), .004), (xs[2], hp(262), -.020)], [(0, .020, .012), (.10, .032, .030), (.35, .036, .044), (1, .046, .062)], VERT, 'tete', n=12, anneaux=7, sq=2.6, plume=.8))
    # ── foulard sombre : corps, drapé en V, bourrelet au cou ──
    def pf(c): c.fond(FOULARD2); c.forme([(-46, -.02), (46, -.02), (30, .30), (0, .62), (-30, .30)], FOULARD, True); [c.trait(z, 6, FOULARD2, (.1, 1, .2)) for z in ([(-24, .02), (-16, .22), (-2, .40)], [(26, .0), (16, .20), (2, .30)], [(4, .02), (0, .16), (6, .26)], [(34, .14), (16, .36), (2, .50)])]
    p.plus(tuyau('chandail', [(0, sy + .012, -.012), (0, hy + .10, 0)], [(0, .066, .062), (.06, .108, .080), (.14, .134, .094), (.5, .130, .098), (1, .126, .098)], pf, ['bassin', 'colonne', 'torse'], n=22, anneaux=10, sq=2.4, dur=.05))
    def pfo(c): c.fond(FOULARD); [c.trait([(a, t), (a + 30, t + .05), (a - 10, t + .11)], 5, FOULARD2) for a, t in ((-60, .06), (40, .18), (-40, .36), (50, .52), (-50, .68), (30, .84))]
    p.bourrelet((.090, .088), .004, .032, .036, pfo, ouv=2, pente=.030, n=10, anneaux=22, nom='foulard1', z=-.004)
    B = Repere(0, 543, 1.414, .00101); p.plus(coussin('drape', [(-108, 545), (-60, 528), (0, 542), (60, 528), (112, 545), (116, 580), (100, 612), (58, 664), (22, 706), (-6, 744, 1), (-26, 700), (-56, 640), (-88, 590)], B, lambda x, y: .080 + .008 * np.sin(y * 60) - 1.5 * x * x - .012 * ss(1.36, 1.42, y), FOULARD, 'torse', av=.6, ar=.5, hav=.032, har=.03, pas=15, bord=10, enc=FOULARD2,
        formes=[([(-66, 520), (60, 520), (84, 552), (40, 566), (30, 600), (8, 640), (-20, 662), (-8, 620), (-14, 600), (-26, 632), (-34, 650), (-48, 610)], FOULARD2)],
        traits=[([(88, 548), (62, 600), (20, 640), (-10, 664)], 15, (.7, 1, 1, .5)), ([(104, 590), (70, 630), (36, 668)], 9, (.2, 1, .3)), ([(-88, 540), (-80, 590), (-52, 640)], 9, (.6, 1, .1)), ([(-46, 600), (-34, 660), (-14, 705)], 12, (.8, 1, .2)), ([(46, 612), (24, 652), (6, 690)], 9, (.1, 1, .2))]))
    # ── blouse : haut croisé fermé par trois boutons ──
    yt = .985
    # ── blouse d'un seul tenant : croisée en haut, très évasée et fendue en bas ; le bas suit les cuisses, les tibias derrière, et quatre chaînes souples ──
    yb, r0, r1, cz = .208, (.150, .124), (.345, .320), -.030
    pan = {}
    for S_, g in (('G', 1), ('D', -1)):
        for z, az in (('av', 32), ('ar', 142)):
            t = math.radians(az); X = lambda T_: V3(g * math.sin(t) * (r0[0] + (r1[0] - r0[0]) * T_), yt + (yb - yt) * T_, math.cos(t) * (r0[1] + (r1[1] - r0[1]) * T_)); pan[z + S_] = p.chaine(f'pan_{z}{S_}', [X(.30), X(.65), X(1.)], 2, 'cuisse_' + S_, raide=70, amorti=7, max=.22, poids=.25)
    noms = [o for z in ('avG', 'arG', 'avD', 'arD') for o in pan[z]] + ['jambe_G', 'jambe_D', 'bassin', 'colonne', 'torse']
    def Wp(v):
        t = np.clip((yt - v[:, 1]) / (yt - yb), 0, 1); an = np.degrees(np.arctan2(v[:, 0], v[:, 2] + .012)); k = np.abs(an); gg = .5 + .5 * np.clip(np.sin(np.radians(an)) * 1.05, -1, 1); gg = np.where(k < 90, (an > 0) * 1., gg); ar = ss(60, 125, k); q0 = ss(.02, .55, t) * (.96 - .16 * ar); b = ss(.42, .92, t); jb = ar * ss(.22, 1.0, t) * .64
        W = np.zeros((len(v), 11)); 
        for i, (h, G_) in enumerate(((1 - ar, gg), (ar, gg), (1 - ar, 1 - gg), (ar, 1 - gg))): x = q0 * h * G_ * (1 - jb); W[:, 1 + 2 * i] = x * (1 - b); W[:, 2 + 2 * i] = x * b
        gj = .5 + .5 * np.clip(np.sin(np.radians(an)) * 1.0, -1, 1); W[:, 9] = q0 * jb * gj; W[:, 10] = q0 * jb * (1 - gj); w0 = _P0(s, v, np.zeros((0, 3), int), ['bassin', 'colonne', 'torse'], .05, 0)[:, [s.i(o) for o in ('bassin', 'colonne', 'torse')]]; W[:, 0] = 0; W = np.concatenate([W[:, 1:], w0 * (1 - q0)[:, None]], 1); return np.maximum(W - np.sort(W, 1)[:, -5][:, None], 0) + 1e-9  # quatre os au plus par point, sans saut entre voisins
    KY = np.array([sy + .004, sy - .030, sy - .075, sy - .20, 1.06, yt, .87, .75, .55, .38, yb]); KX = np.array([.090, .136, .162, .158, .146, .150, .190, .242, .312, .346, r1[0]]); KZ = np.array([.078, .096, .112, .124, .118, .124, .156, .200, .262, .300, r1[1]]); KC = np.array([-.018, -.016, -.010, -.004, 0, 0, -.004, -.010, -.018, -.025, cz]); KO = np.array([54, 46, 31, 1.2, .2, .2, 5, 11, 13, 12.5, 12]); HT = sy + .004 - yb; sq = 2.3
    AH = [0, 12, 40, 66, 92, 130, 180, 235, 270, 284, 305, 330, 348, 360]; HH = [.205, .205, .205, .232, .300, .300, .295, .340, .400, .430, .400, .345, .300, .300]  # hauteur de l'ourlet autour du corps : pan droit de l'image long, pan gauche en diagonale
    def S3(A, T):
        y = sy + .004 - HT * T; g_ = lambda K: np.interp(-y, -KY, K); o = g_(KO); b_ = np.clip((yt - y) / .3, 0, 1); oG, oD = o * (1 - .10 * b_), o * (1 + .10 * b_); a = np.radians(oG + (360 - oG - oD) * A / 360); q_ = (np.abs(np.cos(a)) ** sq + np.abs(np.sin(a)) ** sq) ** (-1 / sq); t = np.clip((yt - y) / (yt - yb), 0, 1); m = 1 + .045 * t ** 1.5 * np.cos(a * 7 + .4) * np.abs(np.sin(a / 2)); y = y + (np.interp(np.degrees(a) % 360, AH, HH) - yb) * t ** 2; m = m * (1 + .10 * t ** 2 * np.exp(-((np.degrees(a) % 360 - 284) / 16) ** 2) + .07 * t ** 2 * np.exp(-((np.degrees(a) % 360 - 84) / 26) ** 2))
        return np.stack([np.sin(a) * q_ * g_(KX) * m, y, np.cos(a) * q_ * g_(KZ) * m + g_(KC)], -1)
    ty = lambda y: (sy + .004 - y) / HT
    def surf(a, y, e): o = np.interp(-y, -KY, KO); return S3((a - o) / (360 - 2 * o) * 360, (sy + .004 - y) / HT) + np.stack([np.sin(np.radians(a)) * e, 0 * y, np.cos(np.radians(a)) * e], -1)
    AZ = np.linspace(0, 100, 201)
    def az_(x, y): return float(np.interp(x, surf(AZ, np.full(201, y), 0)[:, 0], AZ))  # largeur vue de face -> angle autour du corps
    PO = lambda q: ((q[0] - 370) * .00101, hp(q[1]))  # pixels du dessin -> (x, y) sur le devant
    def pb(c):
        c.fond(BLANC); X = lambda a: 360 + a if a < 0 else a; o = lambda a, y: (a - np.interp(-y, -KY, KO)) / (360 - 2 * np.interp(-y, -KY, KO)) * 360
        c.ligne([(180, .04), (180, ty(.95))], 6); c.trait([(180, ty(.95)), (181, ty(.6)), (180, ty(.26))], 8, None, (.8, 1, 1.))
        c.ligne([(356.5, ty(1.215)), (356.5, ty(yt))], 8)
        for a, t0, t1 in ((104, .60, .34), (228, .66, .36), (150, .52, .32)): c.trait([(a, ty(t0)), (a + (180 - a) * .03, ty((t0 + t1) / 2)), (a, ty(t1))], 7, None, (.05, 1, .5))
        c.forme([(o(az_(*PO(q)), PO(q)[1]), ty(PO(q)[1])) for q in ((455, 930), (466, 962), (484, 1007), (512, 1046), (522, 1052), (534, 1040), (530, 940), (490, 922))], ENCRE)  # l'ouverture de la poche, noire derrière le poignet
        for x in (0, 360): c.ligne([(x, ty(yt + .01)), (x, 1)], 13)
        c.ligne([(0, .997), (360, .997)], 13)
    BL = nappe('blouse', S3, 0, 360, 36, 23, .010, pb, Libre(noms, Wp), OMBRE, plume=1.25); bl = BL[0]; w_ = ss(95, 135, np.abs(np.degrees(np.arctan2(bl.v[:, 0], bl.v[:, 2] + .03)))) * ss(.80, .58, bl.v[:, 1]); bl.plume = 1.9 - 1.45 * w_; p.plus(BL)  # contour plus fin là où le tissu se replie en courant
    # revers crantés relevés sur le dessin : large et remonté jusqu'à l'épaule d'un côté, étroit de l'autre
    RR = Repere(370, 543, 1.414, .00101); gx = .86
    def zr(e): 
        def f(x, y): kx, kz, kc = [np.interp(-np.asarray(y), -KY, K) for K in (KX, KZ, KC)]; q_ = np.clip(np.abs(x) / kx, 0, .97); return kc + kz * (1 - q_ ** sq) ** (1 / sq) + e + .026 * ss(.07, .14, np.abs(x))
        return f
    dr = lambda L: [((q[0] - 370) * (gx if q[0] > 370 else .98) + 370, *q[1:]) for q in L]
    RV = dict(av=.10, ar=.10, hav=.004, har=.004, pas=17, bordpas=11, bord=7, plume=.7)
    p.plus(coussin('revers_G', dr([(368, 745, 1), (420, 706), (470, 670), (512, 626), (530, 604), (542, 612), (549, 640, 1), (528, 664), (522, 678), (532, 692, 1), (470, 720), (420, 738)]), RR, zr(.026), BLANC, ['colonne', 'torse'], **RV))
    p.plus(coussin('revers_D', dr([(370, 745, 1), (352, 700), (334, 650), (326, 600), (322, 560), (306, 600), (309, 612), (292, 616), (290, 632, 1), (325, 680)]), RR, zr(.026), BLANC, ['colonne', 'torse'], **RV))
    A = [0, 34, 60, 110, 180]; p.col((A, [.094, .096, .098, .096, .090], [.094, .092, .086, .080, .078], [-.030, -.010, .016, .036, .040], [.112, .150, .176, .176, .130], [.120, .150, .128, .108, .118], [-.080, -.078, -.006, .012, -.004]), lambda c: (c.fond(BLANC), c.ligne([(0, .975), (400, .975)], 8)), OMBRE, a=(54, 306), nom='col_blouse', na=24, nt=4, ep=.012, bombe=.016)
    def pbo(c): c.fond(BLANC)
    for y, x in ((1.150, .036), (1.066, .034), (1.004, .032)): p.plus(tuyau('bouton_bord', [(x, y, .118), (x + .002, y, .1315)], [(0, .0228, .0228), (1, .0228, .0228)], ENCRE, ['colonne', 'bassin'] if y < 1.1 else ['colonne', 'torse'], n=14, anneaux=2, net=1, devant=(0, 1, 0), plume=0.))
    for y, x in ((1.150, .036), (1.066, .034), (1.004, .032)): p.plus(tuyau('bouton', [(x, y, .118), (x + .002, y, .1365)], [(0, .0185, .0185), (.7, .0185, .0185), (1, .015, .015)], BLANC, ['colonne', 'bassin'] if y < 1.1 else ['colonne', 'torse'], n=14, anneaux=3, net=1, devant=(0, 1, 0), plume=0.))
    # le grand rabat de la poche, net, en biais, à l'écart des boutons ; la manche s'enfonce derrière lui
    LG, LD = [(432, 934), (434, 966), (446, 1004), (466, 1048), (494, 1104)], [(462, 934), (466, 970), (480, 1006), (502, 1044), (542, 1096)]
    def SPo(A, T):
        o_ = np.zeros((*np.shape(A), 3))
        for i in np.ndindex(np.shape(A)): u = T[i] * 4; l, d_ = [np.array([np.interp(u, range(5), [q[k] for q in L]) for k in (0, 1)]) for L in (LG, LD)]; x, y = PO(l * (1 - A[i]) + d_ * A[i]); o_[i] = surf(np.array(az_(x, y)), np.array(y), .020 + .012 * A[i])
        return o_
    p.plus(nappe('poche', SPo, 0, 1, 2, 8, .012, lambda c: (c.fond(BLANC), c.ligne([(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], 11)), Libre(noms, Wp), ENCRE, plume=.9))
    # ── manches amples, mains couleur peau ──
    def pm(c): c.fond(BLANC); c.trait([(-46, .60), (-22, .565), (2, .585)], 9, None, (.4, 1, 1)); c.trait([(-4, .925), (30, .915), (56, .88), (66, .77)], 9, None, (.7, 1, 1, .8)); c.trait([(150, .48), (176, .53)], 6); c.ligne([(-180, .99), (180, .99)], 11)
    def pm2(c): c.fond(BLANC); c.trait([(-150, .50), (-176, .54)], 6); c.trait([(6, .10), (-4, .34), (8, .58), (2, .80)], 8, None, (.2, 1, 1, .2)); c.ligne([(-180, .99), (180, .99)], 11)
    m = p.manche('manche', pm, [(0, .026, .040), (.09, .050, .060), (.18, .076, .078), (.235, .066, .073), (.42, .072, .074), (.50, .092, .090), (.565, .074, .075), (.80, .076, .074), (1, .084, .080)], deb=-.044, fin=.006, n=14, anneaux=13, net=1, bouts=(True, True), plume=1.4); p.M[-1].peint = pm2; p.M[-1].feuille = 'manche_D'
    p.mains(PEAU, 1.0, tris=1300)
    # ── pantalon brun, large, qui casse sur les souliers ──
    def ppa(L):
        def f(c): c.fond(BRUN); [c.trait(P, e, None, (.1, 1, .6, .1)) for P, e in L]
        return f
    KJ = [(0, .080, .096), (.16, .088, .098), (.40, .084, .092), (.52, .078, .088), (.72, .080, .088), (.81, .092, .100), (.84, .086, .096), (.90, .112, .118), (.95, .098, .108), (1, .114, .126)]
    m = p.s and tuyau('pantalon_G', [s.P['cuisse_G'] + [-.006, .062, 0], s.P['cuisse_G'] + [.004, -.05, .002], s.P['jambe_G'] + [.012, 0, .005], V3(s.P['pied_G'][0] + .008, .078, s.P['pied_G'][2] + .012)], KJ, ppa([([(-60, .47), (-20, .53), (14, .50)], 7), ([(-80, .80), (-30, .855), (30, .84)], 8), ([(70, .90), (20, .945), (-16, .93)], 8), ([(120, .86), (165, .90)], 7), ([(-140, .55), (-170, .60)], 6)]), ['bassin', 'cuisse_G', 'jambe_G'], n=16, anneaux=17, sq=2.3, net=1, dur=.03, module=lambda u, an: 1 + .05 * ss(.74, .9, u) * np.sin(np.radians(an * 3) + u * 40)); a_, t_ = np.radians(m.uv[:, 0] * 360 - 180), m.uv[:, 1]; m.v[:, 1] += ss(.90, 1., t_) * (.052 * np.maximum(np.cos(a_), 0) ** 2 + .010 * np.sin(a_ * 3)); m.v[:, 0] = np.maximum(m.v[:, 0], .006); m.n = norm_l(m.v, m.f)
    r_ = reflet(m, 'pantalon_D'); r_.peint = ppa([([(50, .38), (20, .44)], 7), ([(74, .83), (30, .80), (-6, .845)], 8), ([(-60, .875), (-10, .92), (44, .90)], 8), ([(10, .97), (50, .945)], 7), ([(150, .50), (175, .55)], 6), ([(-120, .83), (-160, .87)], 7)]); p.plus(m, r_); p.hanches(BRUN, .128, .092, y0=.16, y1=-.030)
    # ── gros souliers mats, anguleux, bout carré, d'un seul bloc ──
    o = s.P['pied_G']; L_, l_ = .375, .106; x0, z0 = o[0] + .010, o[2] - .095
    def pso(c): c.fond(SOULIER); c.trait([(.60, .37), (.72, .36), (.80, .42), (.84, .54)], 9, SEMELLE, (.3, 1, 1, .3)); c.forme([(-.1, -.1), (1.1, -.1), (1.1, .175), (-.1, .175)], SEMELLE); c.forme([(-.1, .825), (1.1, .825), (1.1, 1.1), (-.1, 1.1)], SEMELLE)
    p.plus(loft('soulier', [(0, .78, .0, .090), (.04, .86, .0, .118), (.30, .86, .0, .150), (.42, .90, .0, .150), (.64, 1.02, .0, .120), (.90, 1.10, .0, .094), (.985, 1.04, .0, .084), (1., .96, .006, .074)], x0, z0, L_, l_, pso, ['pied_G', 'orteil_G'], sq=7, n=16, brille=0., plume=1.2), sym=True)
    # ── visage : relevé sur le dessin ──
    f = sur_visage(p, T); k = dict(col=ENCRE); K = lambda L, e: dict(f='ligne', p=[f(q) for q in tour(L, 4, False)], l=e, **k); r = np.random.default_rng(3); MQ = [K([(507, 393), (520, 397), (537, 406)], .013)]
    jaw = tour([(366, 482), (385, 508), (420, 531), (460, 541), (500, 537), (522, 525)], 3, False); n_ = 21
    for i in range(n_): q = jaw[int((i + r.uniform(.0, 1.)) / n_ * (len(jaw) - 1))]; l = r.uniform(5, 11) * (.7 if i % 3 else 1.25); MQ.append(dict(f='ligne', p=[f(q + [0, 2]), f(q + [r.uniform(1, 8), -l])], l=r.uniform(.0045, .0075), **k))
    e_ = lambda q: (497 + (q[0] - 497) * .86, 458 + (q[1] - 458) * .90)  # l'œil dessiné, réduit de ce que la rondeur du visage lui rajoute
    MQ += [K([e_(q) for q in L], e) for L, e in (([(432, 474), (442, 490), (458, 503)], .0065), ([(438, 478), (450, 493), (468, 503)], .0065), ([(446, 484), (458, 495), (474, 502)], .0065))]; MQ.append(dict(f='poly', p=[f(e_(q)) for q in ((420, 467), (436, 462), (446, 484), (464, 497), (484, 501), (500, 496), (518, 482), (544, 456), (560, 440), (540, 434), (500, 432), (470, 442))], col='#171125'))
    x_, y_ = f(e_((494, 455))); l_x = (f(e_((556, 452)))[0] - f(e_((432, 452)))[0]) / 2; u = 1.01e-3 / (2 * p.R[1]); lb = f((405, 500))
    V = dict(peau=PEAU, marques=MQ, oeil=dict(x=x_ - .5, y=y_, l=l_x, h=44 * u, blanc='#171125', iris='#171125', pupille='#ffffff', forme='losange', rx=.22, ry=.44, iy=-.12, vers=.12, repos=.24, queue=-.14, inc=.0, t=.0150, pli=0, ombre=0), oeilD=dict(non=1), base=dict(c=0., w=1., dx=-3.4), bouche=dict(x=lb[0] - .5 + .036, y=lb[1] - .008, l=.038, t=.050))
    for m in p.M: m.ao = 1.15 if m.nom.startswith(('blouse', 'manche', 'revers', 'col', 'fond', 'meche', 'touffe', 'joue', 'racine', 'frange', 'bosse', 'oreille', 'epi', 'poche')) else 1.
    s_, M, x = p.fini('Elly', V, epais=1.6, contour=ENCRE, poses=poses()); return s_, M, x
def cuit(sortie, taille=2048): s, M, x = fabrique(); assemble_perso(s, M, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, sortie, taille, ENCRE); c = {}; [c.__setitem__(m.nom, c.get(m.nom, 0) + len(m.f)) for m in M]; print(sorted(c.items(), key=lambda z: -z[1])[:14])
if __name__ == '__main__': cuit(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', '..', 'res', 'perso', 'elly.glb'))
