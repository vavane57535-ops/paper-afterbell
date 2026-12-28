"""Planche d'images dessinées à la plume : affiches, panneaux, livres, écrans, taches d'encre. → res/affiches.webp + .json"""
import skia, json, os, math, random, numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(ICI, '..', 'res'); TF = {n: skia.Typeface.MakeFromFile(os.path.join(ICI, 'polices', n + '.ttf')) for n in ('L9', 'L4', 'L3', 'K7', 'K4')}
ENC = '#17121f'; L = []; W = 2048
def h2c(c, a=1.): c = c.lstrip('#'); return skia.Color(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), int(255 * a))
def pt(c=ENC, w=0, a=1., tremble=.0, **k): p = skia.Paint(AntiAlias=True, Color=h2c(c, a), StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join); (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(w)) if w else None; tremble and p.setPathEffect(skia.DiscretePathEffect.Make(9, tremble)); return p
class D:
    def __init__(s, c, w, h, r): s.c, s.w, s.h, s.r = c, w, h, r
    def fond(s, c): s.c.drawColor(h2c(c)); return s
    def papier(s, c='#efe8dc', bord=ENC, e=5): s.fond(c); [s.trait([(s.r.uniform(0, s.w), s.r.uniform(0, s.h)), (s.r.uniform(0, s.w), s.r.uniform(0, s.h))], .6, '#8f8296', .22) for _ in range(7)]; s.rect(e / 2, e / 2, s.w - e, s.h - e, bord, e, 1.6); return s
    def rect(s, x, y, w, h, c=ENC, e=0, t=1., a=1.): p = skia.Path(); p.addRect(skia.Rect.MakeXYWH(x, y, w, h)); s.c.drawPath(p, pt(c, e, a, t if e else 0)); return s
    def rond(s, x, y, r, c=ENC, e=0, t=1.2, a=1., ry=None): p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(x - r, y - (ry or r), x + r, y + (ry or r))); s.c.drawPath(p, pt(c, e, a, t if e else 0)); return s
    def trait(s, P, e=3, c=ENC, a=1., t=1.1): p = skia.Path(); p.moveTo(*P[0]); [p.lineTo(*q) for q in P[1:]]; s.c.drawPath(p, pt(c, e, a, t)); return s
    def poly(s, P, c=ENC, e=0, t=1.2, a=1.): p = skia.Path(); p.moveTo(*P[0]); [p.lineTo(*q) for q in P[1:]]; p.close(); s.c.drawPath(p, pt(c, e, a, t if e else 0)); return s
    def courbe(s, d, c=ENC, e=0, t=1., a=1.): p = skia.ParsePath.FromSVGString(d) if hasattr(skia, 'ParsePath') else skia.Path(); s.c.drawPath(p, pt(c, e, a, t if e else 0)); return s
    def txt(s, x, y, t, taille=40, f='L9', c=ENC, al='c', rot=0, lmax=None):
        F = skia.Font(TF[f], taille); w = F.measureText(t)
        if lmax and w > lmax: F.setSize(taille * lmax / w); w = lmax
        s.c.save(); s.c.translate(x, y); s.c.rotate(rot); s.c.drawString(t, -w / 2 if al == 'c' else -w if al == 'd' else 0, 0, F, pt(c)); s.c.restore(); return s
    def hach(s, x, y, w, h, pas=9, c=ENC, a=.35, e=1.6):
        s.c.save(); s.c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
        for i in range(int((w + h) / pas) + 1): s.trait([(x + i * pas, y), (x + i * pas - h, y + h)], e, c, a, .8)
        s.c.restore(); return s
    def tache(s, x, y, r, c='#0d0a12', n=26, k=.35, gouttes=8):
        P = []; ph = [s.r.uniform(0, 6.3) for _ in range(4)]
        for i in range(n * 3): a = i / (n * 3) * 6.283; q = r * (1 - k * .5 + k * (.5 * math.sin(a * 5 + ph[0]) * .5 + .5 * math.sin(a * 9 + ph[1]) + .4 * math.sin(a * 3 + ph[2]))); P.append((x + math.cos(a) * q, y + math.sin(a) * q))
        s.poly(P, c); [s.rond(x + math.cos(a) * d, y + math.sin(a) * d, s.r.uniform(.03, .10) * r, c) for a, d in ((s.r.uniform(0, 6.3), r * s.r.uniform(1., 1.35)) for _ in range(gouttes))]; return s
def ajoute(nom, w, h):
    def deco(f): L.append((nom, w, h, f)); return f
    return deco
def figure(d, x, y, k, cheveux='#1b1524', corps='#54496b', peau='#efe3dc', oeil=ENC, yeux='rond'):  # petit élève dessiné
    d.poly([(x - 17 * k, y + 60 * k), (x - 12 * k, y + 20 * k), (x + 12 * k, y + 20 * k), (x + 17 * k, y + 60 * k)], corps); d.rond(x, y, 23 * k, peau); d.rond(x, y, 23 * k, ENC, 2.4 * k); d.poly([(x - 25 * k, y + 4 * k), (x - 21 * k, y - 21 * k), (x, y - 30 * k), (x + 22 * k, y - 20 * k), (x + 25 * k, y + 5 * k), (x + 13 * k, y - 9 * k), (x + 4 * k, y - 3 * k), (x - 6 * k, y - 10 * k), (x - 14 * k, y - 2 * k)], cheveux)
    if yeux == 'x': [d.trait([(x + q - 4 * k, y + 2 * k), (x + q + 4 * k, y + 10 * k)], 2 * k, oeil).trait([(x + q + 4 * k, y + 2 * k), (x + q - 4 * k, y + 10 * k)], 2 * k, oeil) for q in (-9 * k, 9 * k)]
    else: [d.rond(x + q, y + 5 * k, 3.4 * k, oeil) for q in (-9 * k, 9 * k)]
    d.trait([(x - 6 * k, y + 14 * k), (x, y + 16 * k), (x + 6 * k, y + 14 * k)], 1.8 * k)
# ── affiches de l'école ──
@ajoute('maths', 240, 340)
def _(d): d.papier('#e8d9a9'); d.txt(120, 58, 'LES MATHS', 44, c='#3a2c52'); d.txt(120, 88, "c'est la vie (la tienne)", 18, 'K7'); d.poly([(50, 250), (120, 120), (190, 250)], '#c9b06a').poly([(50, 250), (120, 120), (190, 250)], ENC, 4); d.trait([(120, 120), (120, 250)], 2.5); d.txt(82, 200, 'a', 26, 'K7').txt(160, 200, 'b', 26, 'K7').txt(120, 278, 'a² + b² = c²', 26, 'K7'); d.hach(120, 180, 60, 70); d.txt(120, 318, 'Zéro pointé, zéro pitié', 19, 'L4', '#a02c3a')
@ajoute('courir', 240, 300)
def _(d): d.papier('#f1ece6'); d.rond(120, 125, 78, '#c2303e', 15); [d.trait(P, 9) for P in ([(128, 90), (112, 128), (140, 150), (128, 186)], [(112, 128), (86, 150), (72, 176)], [(124, 104), (152, 118), (166, 104)], [(124, 104), (98, 108), (84, 124)])]; d.rond(136, 74, 13); d.trait([(66, 70), (174, 180)], 14, '#c2303e'); d.txt(120, 244, 'NE COURS PAS', 34).txt(120, 276, 'elle entend tout', 24, 'K7', '#7a2432')
@ajoute('silence', 220, 300)
def _(d): d.papier('#cfd3e6'); d.rond(110, 130, 66, '#efe3dc').rond(110, 130, 66, ENC, 5); d.poly([(44, 120), (52, 70), (110, 52), (168, 70), (176, 120), (140, 92), (110, 104), (78, 90)], '#2d2440'); d.rond(86, 128, 8).rond(134, 128, 8); d.poly([(103, 215), (103, 140), (110, 132), (117, 140), (117, 215)], '#efe3dc').poly([(103, 215), (103, 140), (110, 132), (117, 140), (117, 215)], ENC, 4); d.txt(110, 262, 'SILENCE', 44)
@ajoute('bal', 260, 360)
def _(d): d.fond('#1c1329'); d.rond(180, 86, 46, '#f0d9a0'); [d.poly([(x, y), (x + 16 * k, y - 9 * k), (x + 22 * k, y), (x + 28 * k, y - 9 * k), (x + 44 * k, y), (x + 30 * k, y + 4 * k), (x + 22 * k, y + 12 * k), (x + 14 * k, y + 4 * k)], '#07050b') for x, y, k in ((36, 70, 1.), (150, 104, .8), (80, 120, .6), (200, 60, .7))]; d.txt(130, 196, "BAL D'HALLOWEEN", 62, c='#ff9b45', lmax=226).txt(130, 226, '31 octobre, au gymnase', 24, 'K7', '#efe6f6').txt(130, 344, 'Costume obligatoire', 20, 'L4', '#c8b9e0'); d.rond(130, 284, 34, '#e8782a', ry=28); d.poly([(110, 278), (118, 266), (126, 278)], '#1c1329').poly([(134, 278), (142, 266), (150, 278)], '#1c1329').poly([(106, 290), (116, 294), (122, 289), (130, 296), (138, 289), (144, 294), (154, 290), (144, 304), (116, 304)], '#1c1329'); d.rect(3, 3, 254, 354, '#ff9b45', 4)
@ajoute('cantine', 220, 300)
def _(d): d.papier('#efe8dc'); d.txt(110, 50, 'CANTINE', 42, c='#7a2432'); [d.txt(26, 90 + i * 34, t, 21, 'K7', al='g') for i, t in enumerate(('Lun. purée', 'Mar. purée froide', 'Mer. fermé', 'Jeu. mystère', 'Ven. poisson ?'))]; d.trait([(24, 262), (196, 262)], 3); d.txt(110, 286, 'Pas de couverts au micro-ondes !', 17, 'L4', '#a02c3a', lmax=190)
@ajoute('club', 240, 240)
def _(d): d.papier('#d9c4e6'); d.txt(120, 48, 'CLUB MUSIQUE', 34); [(d.rond(70 + i * 46, 150 - (i % 2) * 22, 13, ry=10), d.trait([(82 + i * 46, 150 - (i % 2) * 22), (82 + i * 46, 86 - (i % 2) * 12)], 5)) for i in range(3)]; d.trait([(82, 86), (174, 80)], 8); d.txt(120, 206, 'mardi, salle de M. Demi', 21, 'K7')
@ajoute('sortie', 260, 100)
def _(d): d.fond('#1f8f56'); d.txt(168, 68, 'SORTIE', 50, c='#ffffff', lmax=150); [d.trait(P, 8, '#ffffff') for P in ([(50, 34), (42, 56), (56, 68), (48, 90)], [(42, 56), (26, 66), (18, 82)], [(48, 42), (66, 52), (76, 44)])]; d.rond(55, 22, 8, '#ffffff')
@ajoute('plan', 300, 220)
def _(d): d.papier('#e9eef0'); d.txt(150, 34, "PLAN D'ÉVACUATION", 28); [d.rect(*q, ENC, 3) for q in ((20, 50, 90, 60), (110, 50, 80, 60), (190, 50, 90, 60), (20, 140, 70, 60), (90, 140, 110, 60), (200, 140, 80, 60))]; d.trait([(60, 125), (240, 125)], 5, '#1f8f56'); d.poly([(240, 114), (262, 125), (240, 136)], '#1f8f56'); d.rond(66, 125, 8, '#c2303e'); d.txt(145, 176, 'vous êtes ici', 16, 'K7', '#c2303e')
@ajoute('disparu', 220, 300)
def _(d): d.papier('#efe8dc'); d.txt(110, 46, 'AVEZ-VOUS VU', 32).rect(40, 60, 140, 140, '#b8aec6').rect(40, 60, 140, 140, ENC, 3); figure(d, 110, 124, 1.7); d.txt(110, 234, 'Absent depuis', 22, 'K7').txt(110, 258, 'jeudi', 24, 'K7'); [d.trait([(20 + i * 23, 272), (20 + i * 23, 298)], 1.6) for i in range(9)]
@ajoute('interdit', 260, 180)
def _(d): d.papier('#e2bd3f'); d.txt(130, 76, 'NE PAS', 56).txt(130, 128, 'OUVRIR', 60, c='#a3202e'); d.txt(130, 160, 'même si elle demande gentiment', 17, 'K7')
@ajoute('danger', 200, 180)
def _(d): d.fond('#00000000' if False else '#e2bd3f'); d.poly([(100, 14), (186, 160), (14, 160)], '#e8c84a').poly([(100, 14), (186, 160), (14, 160)], ENC, 11); d.trait([(100, 62), (100, 112)], 13).rond(100, 136, 8)
@ajoute('labo', 280, 120)
def _(d): d.fond('#d7dde4'); d.rect(3, 3, 274, 114, ENC, 4); d.txt(170, 56, 'LABORATOIRE', 32, lmax=190).txt(170, 90, 'accès réglementé', 22, 'K7', '#a3202e'); d.poly([(34, 30), (34, 58), (18, 96), (66, 96), (50, 58), (50, 30)], '#17121f', 5); d.poly([(27, 78), (57, 78), (64, 95), (20, 95)], '#7c5ccf')
@ajoute('croix', 120, 120)
def _(d): d.fond('#eef1f2'); d.rect(46, 18, 28, 84, '#c2303e').rect(18, 46, 84, 28, '#c2303e').rect(3, 3, 114, 114, ENC, 4)
@ajoute('wc', 120, 120)
def _(d): d.fond('#d9dce8'); d.rect(3, 3, 114, 114, ENC, 4).txt(60, 80, 'WC', 60)
@ajoute('biblio', 280, 90)
def _(d): d.fond('#5a4a78'); d.rect(3, 3, 274, 84, '#efe6f6', 3).txt(140, 60, 'BIBLIOTHÈQUE', 46, c='#efe6f6', lmax=246)
@ajoute('infirmerie', 280, 90)
def _(d): d.fond('#e9eef0'); d.rect(3, 3, 274, 84, ENC, 3).txt(160, 60, 'INFIRMERIE', 44, lmax=200); d.rect(30, 26, 12, 40, '#c2303e').rect(16, 40, 40, 12, '#c2303e')
for n in ('101', '102', '103', '104', '105', '106', '107', '108', '201', '202', '203', '204'):
    ajoute('n' + n, 90, 60)(lambda d, n=n: d.fond('#3a3148').rect(3, 3, 84, 54, '#d9cfe6', 3).txt(45, 44, n, 38, c='#efe6f6'))
@ajoute('tableau_maths', 620, 230)
def _(d): d.fond('#232a2c'); d.hach(0, 0, 620, 230, 60, '#5a6466', .10, 30); c = '#e6ebe6'; d.txt(30, 60, '9 × 7 = 63', 44, 'K7', c, 'g').txt(30, 112, '12 ÷ ? = 4', 44, 'K7', c, 'g').txt(30, 164, 'x² − 4 = 0', 44, 'K7', c, 'g'); d.rond(400, 110, 64, c, 3.5).trait([(400, 110), (464, 110)], 3, c).trait([(400, 110), (356, 64)], 3, c).txt(434, 100, 'r', 30, 'K7', c); d.txt(545, 60, 'Contrôle', 32, 'K7', '#f0b7bd').txt(545, 96, 'demain !!', 32, 'K7', '#f0b7bd'); d.txt(40, 212, 'Nolan au coin', 24, 'K4', '#a9d6e6', 'g')
@ajoute('tableau_alice', 620, 230)
def _(d):
    d.fond('#1f2426'); c = '#e6ebe6'; [d.txt(60 + (i % 4) * 165 + d.r.uniform(-20, 20), 46 + (i // 4) * 56, 'elle est là', 30 + d.r.uniform(-6, 12), 'K7', c, rot=d.r.uniform(-9, 9)) for i in range(16)]; d.tache(330, 126, 58, '#0b0810'); d.rond(312, 118, 9, '#e6ebe6').rond(348, 118, 9, '#e6ebe6'); d.trait([(296, 146), (330, 160), (364, 146)], 4, '#e6ebe6')
@ajoute('horloge', 160, 160)
def _(d): d.fond('#efe8dc'); d.rond(80, 80, 74, '#f5f1ea').rond(80, 80, 73, ENC, 9); [d.trait([(80 + math.sin(i * .5236) * 56, 80 - math.cos(i * .5236) * 56), (80 + math.sin(i * .5236) * 64, 80 - math.cos(i * .5236) * 64)], 5 if i % 3 == 0 else 2.5) for i in range(12)]; d.trait([(80, 80), (116, 58)], 7).trait([(80, 80), (72, 26)], 4.5).rond(80, 80, 6, '#c2303e')
for k in range(4):
    @ajoute(f'livres{k}', 300, 74)
    def _(d, k=k):
        d.fond('#120e18'); x = 2; C = ['#6b4a5e', '#3f4d6e', '#7c6a4a', '#4a5e52', '#7a3b46', '#56457c', '#8d8398', '#2f2a3d', '#a58a5c']
        while x < 292:
            w = d.r.uniform(9, 24); h = d.r.uniform(48, 72); c = d.r.choice(C)
            if d.r.random() < .07: x += w * .7; continue
            d.rect(x, 74 - h, w, h, c).rect(x, 74 - h, w, h, ENC, 2, .7); d.rect(x + 2, 74 - h + 9, w - 4, 3, '#e6dcc4', a=.7); w > 15 and d.rect(x + 3, 74 - h * .5, w - 6, 8, '#e6dcc4', a=.55); x += w + .8
for k in range(6):
    @ajoute(f'dessin{k}', 150, 190)
    def _(d, k=k):
        d.papier(['#f3eee6', '#efe9f2', '#eaf0ef', '#f3eadb', '#efe8dc', '#f1e6e6'][k], '#6b6078', 2)
        if k == 0: d.poly([(75 + math.sin(i * .6283) * (52 if i % 2 == 0 else 22), 90 - math.cos(i * .6283) * (52 if i % 2 == 0 else 22)) for i in range(10)], '#e989b8').poly([(75 + math.sin(i * .6283) * (52 if i % 2 == 0 else 22), 90 - math.cos(i * .6283) * (52 if i % 2 == 0 else 22)) for i in range(10)], ENC, 3); d.txt(75, 176, 'Lysia ♥'.replace(' ♥', ''), 24, 'K7')
        if k == 1: d.tache(75, 84, 44); d.rond(62, 78, 7, '#ffffff').rond(90, 78, 7, '#ffffff'); [d.trait([(75 + x, 120), (75 + x * 1.6, 158)], 5) for x in (-22, -8, 8, 22)]; d.txt(75, 182, 'le monstre', 20, 'K7')
        if k == 2: figure(d, 48, 80, .95, '#17121f', '#2d2838'); figure(d, 102, 82, .95, '#b79ad6', '#40325a'); d.txt(75, 176, 'mes amis', 22, 'K7')
        if k == 3: d.rond(110, 44, 20, '#eec24d'); [d.trait([(110 + math.cos(a) * 25, 44 + math.sin(a) * 25), (110 + math.cos(a) * 35, 44 + math.sin(a) * 35)], 3, '#d99a2b') for a in np.arange(0, 6.2, .78)]; d.rect(30, 96, 60, 50, '#b98a72').rect(30, 96, 60, 50, ENC, 3).poly([(22, 98), (60, 66), (98, 98)], '#8a4550').trait([(8, 148), (142, 148)], 4, '#5d8a4e'); d.txt(75, 178, 'la maison', 20, 'K7')
        if k == 4: [d.trait([(12, y), (138, y)], 1.2, '#7f9bd0', .8) for y in range(26, 180, 13)]; d.txt(110, 62, 'F', 74, c='#c2303e'); d.txt(60, 100, 'Au coin.', 24, 'K7', '#c2303e', rot=-6); [d.trait([(14, y - 3), (14 + d.r.uniform(40, 110), y - 3)], 2, '#3d4a7a', .7, 2.4) for y in range(117, 178, 13)]
        if k == 5: [d.trait([(12, y), (138, y)], 1.2, '#7f9bd0', .8) for y in range(26, 180, 13)]; [d.trait([(14, y - 4), (14 + d.r.uniform(60, 120), y - 4)], 2, '#3d4a7a', .75, 2.6) for y in range(26, 178, 13)]
@ajoute('photo', 170, 130)
def _(d): d.fond('#efe8dc'); d.rect(8, 8, 154, 104, '#a9b4c6'); [figure(d, 38 + i * 31, 62 + (i % 2) * 6, .58, c, k) for i, (c, k) in enumerate((('#17121f', '#2d2838'), ('#c7a8e2', '#40325a'), ('#5a3a8a', '#53405f'), ('#d8d8e6', '#33425e')))]; d.rect(8, 8, 154, 104, ENC, 3)
@ajoute('tele', 260, 180)
def _(d):
    n = np.random.default_rng(4); d.fond('#c9d4e0'); [d.rect(float(x), float(y), 5, 3, '#1b2230', a=float(a)) for x, y, a in zip(n.integers(0, 260, 2600), n.integers(0, 60, 2600) * 3, n.uniform(.2, .9, 2600))]; [d.rect(0, y, 260, d.r.uniform(4, 12), '#ffffff', a=.25) for y in (30, 88, 140)]
@ajoute('mire', 260, 180)
def _(d): [d.rect(i * 37.2, 0, 38, 130, c) for i, c in enumerate(('#d9d9d9', '#d2c84a', '#4ac2c8', '#4ec25a', '#c24ab8', '#c23a3a', '#3a48c2'))]; d.rect(0, 130, 260, 50, '#17121f'); d.txt(130, 164, 'PAS DE SIGNAL', 28, c='#ffffff')
@ajoute('ecran', 220, 140)
def _(d): d.fond('#0f1c2e'); [d.txt(12, 24 + i * 18, t, 15, 'L4', c, 'g') for i, (t, c) in enumerate((('> LYSIA.EXE', '#ff8fc4'), ('température : 41°', '#a8d4ff'), ('conscience : 63 %', '#a8d4ff'), ('intrusion détectée', '#ff6a6a'), ('verrou : actif', '#8fe0a8'), ('> _', '#ffffff')))]
@ajoute('cameras', 260, 180)
def _(d): d.fond('#07090d'); [(d.rect(6 + (i % 3) * 84, 6 + (i // 3) * 86, 80, 80, '#24333a'), d.poly([(6 + (i % 3) * 84, 86 + (i // 3) * 86), (34 + (i % 3) * 84, 40 + (i // 3) * 86), (58 + (i % 3) * 84, 40 + (i // 3) * 86), (86 + (i % 3) * 84, 86 + (i // 3) * 86)], '#3c545c'), d.txt(14 + (i % 3) * 84, 22 + (i // 3) * 86, f'CAM {i + 1}', 13, 'L4', '#b8f0c8', 'g')) for i in range(6)]; d.tache(214, 134, 15, '#050407')
@ajoute('piste', 320, 240)
def _(d): d.papier('#dfe9f2'); d.poly([(10, 200), (90, 60), (130, 110), (190, 30), (310, 200)], '#f8fbff').poly([(10, 200), (90, 60), (130, 110), (190, 30), (310, 200)], ENC, 4); d.trait([(190, 40), (170, 90), (200, 130), (180, 196)], 5, '#2f6fc2').trait([(92, 70), (110, 120), (80, 160), (96, 196)], 5, '#1f8f56').trait([(196, 40), (240, 110), (250, 196)], 5, '#17121f'); d.txt(160, 228, 'DOMAINE SKIABLE', 28)
@ajoute('chalet', 280, 90)
def _(d): d.fond('#6b4a36'); d.rect(4, 4, 272, 82, '#e8d3a8', 4).txt(140, 60, 'LE REFUGE', 50, c='#f3e3c0', lmax=230)
@ajoute('panneau_bois', 260, 120)
def _(d): d.fond('#7a5a42'); d.hach(0, 0, 260, 120, 26, ENC, .15, 2); d.rect(4, 4, 252, 112, ENC, 5); d.txt(130, 54, 'FERME', 44, c='#f3e3c0').txt(130, 96, 'chien gentil, moi non', 22, 'K7', '#f3e3c0')
@ajoute('hotel', 320, 90)
def _(d): d.fond('#2b1a3a'); d.txt(160, 66, 'HÔTEL MINUIT', 58, c='#ff8fc4', lmax=290)
@ajoute('cafe', 260, 90)
def _(d): d.fond('#20302c'); d.txt(130, 66, 'CAFÉ', 62, c='#ffd98a')
@ajoute('pharmacie', 260, 90)
def _(d): d.fond('#0f3022'); d.txt(150, 62, 'PHARMACIE', 40, c='#7bf0a8', lmax=190); d.rect(26, 22, 16, 46, '#7bf0a8').rect(11, 37, 46, 16, '#7bf0a8')
@ajoute('casino', 360, 110)
def _(d): d.fond('#3a0f1c'); d.txt(180, 82, 'CASINO', 82, c='#ffd36a'); [d.rond(12 + i * 24, 9, 5, '#fff0b8').rond(12 + i * 24, 101, 5, '#fff0b8') for i in range(15)]
@ajoute('machine', 160, 160)
def _(d): d.fond('#efe8dc'); [d.rect(6 + i * 51, 10, 46, 140, '#ffffff').rect(6 + i * 51, 10, 46, 140, ENC, 3) for i in range(3)]; [d.txt(29 + i * 51, 98, t, 60, c=c) for i, (t, c) in enumerate((('7', '#c2303e'), ('7', '#c2303e'), ('0', '#3a48c2')))]
for k, (n, s, c) in enumerate((('A', 'pique', ENC), ('K', 'coeur', '#c2303e'), ('10', 'pique', ENC), ('7', 'coeur', '#c2303e'))):
    @ajoute(f'carte{k}', 80, 112)
    def _(d, n=n, s=s, c=c): d.fond('#f7f3ec'); d.rect(2, 2, 76, 108, ENC, 3); d.txt(20, 32, n, 28, c=c, lmax=30); x, y = 40, 66; (d.poly([(x, y - 20), (x + 20, y + 8), (x + 5, y + 6), (x + 9, y + 20), (x - 9, y + 20), (x - 5, y + 6), (x - 20, y + 8)], c) if s == 'pique' else d.rond(x - 9, y - 6, 11, c).rond(x + 9, y - 6, 11, c).poly([(x - 19, y - 1), (x + 19, y - 1), (x, y + 22)], c))
@ajoute('carte_dos', 80, 112)
def _(d): d.fond('#3a2756'); d.rect(5, 5, 70, 102, '#d9c4f0', 3); d.hach(8, 8, 64, 96, 9, '#d9c4f0', .7, 1.8); d.rond(40, 56, 14, '#d9c4f0').rond(40, 56, 6)
@ajoute('journal', 200, 260)
def _(d): d.papier('#d9d3c6'); d.txt(100, 40, 'LE FOLIO', 38); d.trait([(12, 50), (188, 50)], 3).rect(14, 62, 84, 70, '#8a8094').rect(14, 62, 84, 70, ENC, 2); d.txt(146, 80, 'NUIT', 26).txt(146, 104, 'ROUGE', 26, c='#a3202e'); [d.trait([(x, y), (x + d.r.uniform(60, 82), y)], 2, '#4a4356', .7) for x in (14, 106) for y in range(146, 250, 10)]
@ajoute('affiche_ville', 220, 300)
def _(d): d.fond('#1a2440'); [d.rect(10 + i * 34, 130 + (i * 37) % 70, 30, 170, '#0c1120') for i in range(6)]; d.rond(160, 60, 26, '#f0e8c8'); d.txt(110, 120, 'LA NUIT', 48, c='#ffd98a').txt(110, 280, 'reste chez toi', 24, 'K7', '#e8e4f4'); d.rect(3, 3, 214, 294, '#e8e4f4', 4)
@ajoute('poing', 260, 200)
def _(d): d.fond('#a8353f'); [d.rect(70 + i * 27, 62, 24, 52, '#f1e6d8').rect(70 + i * 27, 62, 24, 52, ENC, 4) for i in range(4)]; d.poly([(66, 104), (178, 104), (170, 160), (80, 160)], '#f1e6d8').poly([(66, 104), (178, 104), (170, 160), (80, 160)], ENC, 5); d.poly([(60, 96), (116, 100), (120, 122), (72, 126)], '#f1e6d8').poly([(60, 96), (116, 100), (120, 122), (72, 126)], ENC, 4); d.txt(130, 42, 'TENEZ BON', 42, c='#f7efe4').txt(130, 190, 'on est encore là', 22, 'K7', '#f7efe4')
@ajoute('cible', 180, 180)
def _(d): d.fond('#efe8dc'); [d.rond(90, 90, r, c) for r, c in ((84, '#17121f'), (68, '#efe8dc'), (52, '#c2303e'), (36, '#efe8dc'), (18, '#c2303e'))]
@ajoute('lune', 200, 200)
def _(d): d.c.clear(0); d.rond(100, 100, 92, '#f4eedd'); [d.rond(x, y, r, '#d8cfc4') for x, y, r in ((70, 70, 18), (128, 92, 12), (92, 134, 22), (146, 138, 9), (60, 112, 8))]
@ajoute('lune_sang', 200, 200)
def _(d): d.c.clear(0); d.rond(100, 100, 92, '#d8323a'); [d.rond(x, y, r, '#a01c28') for x, y, r in ((70, 70, 18), (128, 92, 12), (92, 134, 22), (146, 138, 9), (60, 112, 8))]
@ajoute('fenetres', 240, 240)
def _(d): d.fond('#171424'); [d.rect(12 + i * 38, 12 + j * 46, 24, 32, d.r.choice(['#ffd98a', '#2a2640', '#2a2640', '#2a2640', '#ffc27a', '#35304e'])).rect(12 + i * 38, 12 + j * 46, 24, 32, '#08060c', 2.5) for i in range(6) for j in range(5)]
@ajoute('tapis', 300, 200)
def _(d): d.fond('#5d2f4a'); d.rect(12, 12, 276, 176, '#d9b48a', 5, 1.5).rect(24, 24, 252, 152, '#8a4a6a', 4); [d.poly([(x, 100), (x + 22, 70), (x + 44, 100), (x + 22, 130)], '#3d1f3a').poly([(x, 100), (x + 22, 70), (x + 44, 100), (x + 22, 130)], '#d9b48a', 3) for x in (50, 106, 162, 206)]
@ajoute('tapis_rond', 220, 220)
def _(d): d.c.clear(0); [d.rond(110, 110, r, c) for r, c in ((106, '#4a3a6a'), (92, '#c9a7d8'), (84, '#4a3a6a'), (56, '#8a6ab0'), (48, '#4a3a6a'))]
@ajoute('panneau_stop', 140, 140)
def _(d): d.c.clear(0); P = [(70 + math.cos(.3927 + i * .7854) * 66, 70 + math.sin(.3927 + i * .7854) * 66) for i in range(8)]; d.poly(P, '#c2303e').poly(P, '#ffffff', 6, .5).txt(70, 88, 'STOP', 48, c='#ffffff')
# ── décalques à fond transparent ──
for k in range(3):
    @ajoute(f'encre{k}', 260, 260)
    def _(d, k=k): d.c.clear(0); d.tache(130, 130, (84, 70, 58)[k], k=(.35, .7, 1.)[k], gouttes=(8, 14, 20)[k])
@ajoute('coulure', 200, 320)
def _(d):
    d.c.clear(0); [(d.trait([(x, 0), (x + d.r.uniform(-4, 4), h * .5), (x + d.r.uniform(-4, 4), h)], w, '#0d0a12', 1, 1.5), d.rond(x, h, w * .8, '#0d0a12')) for x, w, h in ((d.r.uniform(18, 182), d.r.uniform(5, 15), d.r.uniform(60, 300)) for _ in range(13))]; d.rect(10, -4, 180, 26, '#0d0a12')
@ajoute('griffes', 220, 260)
def _(d): d.c.clear(0); [d.poly([(30 + i * 42, 14 + i * 7), (44 + i * 42, 12 + i * 7), (52 + i * 40, 130), (40 + i * 38, 246 - i * 9), (36 + i * 40, 130)], '#0d0a12') for i in range(4)]
@ajoute('main', 130, 160)
def _(d): d.c.clear(0); d.rond(65, 106, 34, '#0d0a12', ry=38); [d.trait([(x0, 90), (x1, y1)], 15, '#0d0a12') for x0, x1, y1 in ((40, 26, 40), (56, 50, 18), (72, 76, 16), (88, 102, 34))]; d.trait([(94, 118), (120, 88)], 15, '#0d0a12')
@ajoute('fissure', 260, 260)
def _(d):
    d.c.clear(0)
    def b(x, y, a, l, w):
        if l < 8 or w < .8: return
        P = [(x, y)]
        for _ in range(max(2, int(l / 14))): a += d.r.uniform(-.5, .5); x += math.cos(a) * 14; y += math.sin(a) * 14; P.append((x, y)); d.r.random() < .28 and b(x, y, a + d.r.choice((-.9, .9)), l * .5, w * .6)
        d.trait(P, w, '#0d0a12')
    [b(130, 130, i * 1.256 + .3, 105, 6) for i in range(5)]
@ajoute('toile_araignee', 200, 200)
def _(d): d.c.clear(0); A = np.linspace(0, math.pi / 2, 7); [d.trait([(2, 2), (2 + math.cos(a) * 190, 2 + math.sin(a) * 190)], 2.6, '#cfc8da') for a in A]; [d.trait([(2 + math.cos(a) * r * (1 - .06 * (i % 2)), 2 + math.sin(a) * r * (1 - .06 * (i % 2))) for i, a in enumerate(np.linspace(0, math.pi / 2, 13))], 2.2, '#cfc8da') for r in (30, 60, 92, 126, 160)]
@ajoute('fais_attention', 300, 120)
def _(d): d.c.clear(0); d.txt(150, 80, "ELLE N'AIME PAS LE BRUIT", 64, 'K7', '#0d0a12', rot=-3, lmax=280)
@ajoute('cours', 260, 120)
def _(d): d.c.clear(0); d.txt(130, 88, 'COURS', 96, 'K7', '#7a1420', rot=-4, lmax=236)
@ajoute('fleche', 200, 100)
def _(d): d.c.clear(0); d.trait([(16, 54), (150, 48)], 13, '#0d0a12', t=3).trait([(116, 16), (182, 48), (120, 84)], 13, '#0d0a12', t=3)
@ajoute('marelle', 120, 420)
def _(d): d.c.clear(0); [(d.rect(x, 415 - y - 56, 50, 54, '#e6e0ea', 4, 2), d.txt(x + 25, 415 - y - 16, str(n), 36, 'K7', '#e6e0ea')) for n, (x, y) in enumerate(((35, 0), (35, 58), (8, 116), (60, 116), (35, 174), (8, 232), (60, 232), (35, 290)), 1)]
@ajoute('cercle_rituel', 300, 300)
def _(d): d.c.clear(0); d.rond(150, 150, 140, '#0d0a12', 9, 2).rond(150, 150, 116, '#0d0a12', 4, 2); d.poly([(150 + math.sin(i * 2.0944) * 114, 150 - math.cos(i * 2.0944) * 114) for i in range(3)], '#0d0a12', 6, 2); d.rond(150, 150, 30, '#0d0a12', 6, 2).rond(150, 150, 10, '#0d0a12')
def fait():
    Ls = sorted(L, key=lambda q: -q[2]); x = y = lig = 0; pos = {}; im = np.zeros((W, W, 4), 'u1')
    for nom, w, h, f in Ls:
        if x + w + 6 > W: x = 0; y += lig + 6; lig = 0
        assert y + h <= W, ('planche pleine', nom); s = skia.Surface.MakeRasterN32Premul(w, h); c = s.getCanvas(); f(D(c, w, h, random.Random(nom))); a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType); a = np.asarray(a).copy()
        m = a[..., 3] < 8
        if m.any(): q = ~m; a[m, :3] = np.array(a[q][:, :3].mean(0) if q.any() else (0, 0, 0), 'u1')
        im[y:y + h, x:x + w] = a; im[y:y + h, x + w:x + w + 2] = a[:, -1:]; h + y + 2 <= W and im[y + h:y + h + 2, x:x + w].__setitem__(slice(None), a[-1:]); pos[nom] = [round(q / W, 6) for q in (x + 1.5, y + 1.5, w - 3, h - 3)]; x += w + 6; lig = max(lig, h)
    im = im[:W]; Image.fromarray(im).save(os.path.join(RES, 'affiches.webp'), quality=90, method=6, exact=True); json.dump(pos, open(os.path.join(RES, 'affiches.json'), 'w')); print(len(pos), 'images, hauteur', y + lig)
if __name__ == '__main__': fait()
