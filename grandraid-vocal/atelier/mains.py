"""Bras et gants dessinés (communs à tous les persos). Couleurs = dict(peau, peau_o, peau_l, gant, gant_o, gant_l). Repère : poignet en (0, 0), doigts vers le bas."""
from encre import *

def bras(p, x, y, c, l=300, w=(60, 74, 74, 78, 84), e=9.):
    """Bras tendu vers le bas depuis l'épaule (x, y) ; l = longueur jusqu'au poignet."""
    t = tube([(x, y + l * 1.04 * i / (len(w) - 1)) for i in range(len(w))], w); p.forme(t, c['peau'], [([(x + 60, y - 60), (x + 18, y - 20), (x + 24, y + l * .5), (x + 24, y + l * 1.2), (x + 70, y + l * 1.2)], c['peau_o'])], e=e, lis=[(c['peau_l'], 9, (-1, -.1), .55)])

def _doigt(p, pts, w, c, e, om=1):
    t = tube(pts, w); d = np.array(pts[-1][:2], float) - pts[0][:2]; d /= np.hypot(*d); n = np.array([-d[1], d[0]]) * om; p.forme(t, c['gant'], [(tube([(x - n[0] * w[0] * .5, y - n[1] * w[0] * .5) for x, y, *_ in pts], [v * .62 for v in w]), c['gant_o'])], e=e); return t

def manchette(p, c, e):
    """Poignet du gant : un gros bourrelet de tissu avec deux plis."""
    f = [(-62, -8), (-70, -36), (-58, -62), (-24, -74), (26, -74), (60, -62), (72, -36), (64, -8), (34, 8), (-30, 8)]
    p.forme(f, c['gant'], [([(-90, -14), (-40, 0), (10, -2), (50, -14), (54, -50), (90, -60), (90, 30), (-90, 30)], c['gant_o'])], e=e); p.fuseau([(-64, -20), (-46, -30), (-30, -28), (-22, -20)], e * .9, b=.25); p.fuseau([(62, -22), (40, -36), (34, -50)], e * .9, b=.25)

def main(p, x, y, pose, c, k=1.45, e=9.):
    p.c.save(); p.c.translate(x, y); p.c.scale(k, k); e = e / k; G, O = c['gant'], c['gant_o']; D = lambda pts, w, om=1: _doigt(p, pts, w, c, e, om)
    if pose == 'ouverte':
        for pts, w in (([(-36, 62), (-58, 100), (-78, 134)], [38, 35, 28]), ([(-12, 74), (-24, 124), (-36, 168)], [41, 38, 31]), ([(18, 74), (20, 128), (20, 176)], [41, 38, 31]), ([(42, 62), (60, 108), (74, 150)], [39, 36, 29])): D(pts, w)
        pa = [(-44, -6), (-58, 30), (-56, 74), (-20, 96), (28, 94), (62, 70), (64, 28), (46, -6)]; p.plein(trace(pa), G); p.clip(pa); p.plein([(80, -10), (40, 6), (44, 50), (30, 100), (90, 100)], O); p.fin(); p.encre([(-38, -40), (-46, -6), (-58, 30), (-57, 70), (-60, 92)], e * 1.15, ferme=False); p.encre([(66, 92), (64, 66), (64, 28), (46, -6), (40, -40)], e * 1.15, ferme=False)
        D([(42, 22), (86, 40), (112, 76)], [46, 41, 31]); p.plein(rond(36, 24, 23), G); p.fuseau([(36, 48), (18, 62), (-14, 66)], e * .8)
    else:
        if pose == 'pointe': D([(32, 72), (40, 130), (44, 188)], [43, 39, 31])
        f = [(-50, -6), (-74, 34), (-76, 80), (-52, 116), (-4, 128), (44, 120), (74, 88), (78, 40), (52, -6)]; p.forme(f, G, [([(100, 0), (62, 20), (58, 70), (20, 100), (-50, 96), (-100, 70), (-100, 150), (100, 150)], O)], e=e)
        for a in ([(-42, 122), (-40, 98), (-30, 80)], [(-8, 129), (-8, 104), (0, 84)], [(28, 126), (26, 102), (30, 82)]): p.fuseau(a, e * .95, b=.05, a=.7)
        if pose == 'pouce': D([(40, 36), (96, 20), (146, 0)], [54, 50, 37]); p.plein(rond(36, 38, 26), G); p.fuseau([(60, 64), (42, 68), (22, 58)], e * .9)
        else: D([(54, 12), (76, 54), (36, 80)], [45, 43, 33]); p.plein(rond(46, 8, 24), G)
    manchette(p, c, e); p.c.restore()
