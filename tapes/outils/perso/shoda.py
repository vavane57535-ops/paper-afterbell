"""Shoda, d'après le dessin de l'utilisateur (la fille à droite sur la planche de Simon) : mêmes vêtements que Simon, cheveux dressés en flamme, grand front pâle, yeux blancs à pupille fendue, étoile de lancer qui brille en bleu, tissu à damier à la ceinture.
Fabrique : python tapes/outils/perso/shoda.py [sortie.glb]"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils_quatre import *
import importlib.util
_s = importlib.util.spec_from_file_location('simon_tapes', os.path.join(ICI, 'simon.py')); simon = importlib.util.module_from_spec(_s); _s.loader.exec_module(simon)  # celui d'ici, pas celui de requiem/outils
NOIR, BLEU, CLAIR, ENCRE = '#211c32', '#2a56c4', '#e4dfe4', '#17111f'
def variante(s, M, Hc, R, os_ch, TT):
    """Cheveux dressés, d'un seul mouvement vers le haut ; rend le visage."""
    K = .00133; D = releve(468, 363, K, Hc)
    # base des cheveux : elle laisse tout le front à découvert, descend derrière les oreilles
    M.append(boule('calotte', Hc + [0, .012, -.020], R * [1.05, 1.06, 1.08], lambda c: (c.fond(NOIR), c.degrade(.05, .60, BLEU, .60, 0.)), 'tete', n=28, m=18, deforme=lambda d: 1 - .24 * ss(.0, .14, d[:, 2] + .16 - 1.32 * np.maximum(d[:, 1] - .18, 0) + .10 * np.maximum(-d[:, 1] - .55, 0))))
    def mecheP(c): c.fond(NOIR); c.degrade(.0, .50, BLEU, .60, 0.); [c.trait([(a, .10), (a + b, .45), (a, .86)], 5.5, ENCRE, (.1, 1, .1)) for a, b in ((52, 6), (96, -6), (140, 4))]
    def meche(nom, az, el, L, w, out, e=.60, cour=0.):
        """az : angle autour de la tête (0 = devant), el : hauteur de la racine, L : longueur, out : ce qu'elle s'écarte en montant."""
        a, h = math.radians(az), math.radians(el); n = V3(math.sin(a) * math.cos(h), math.sin(h), math.cos(a) * math.cos(h)); p0 = Hc + n * R * .90 - V3(0, .012, 0); o = V3(math.sin(a), 0, math.cos(a) * .75 - .22)
        P = [p0 + o * out * L * u ** 1.25 + V3(0, L * (u * .92 + .08 * u * u), 0) + o * cour * L * math.sin(u * math.pi) for u in (0, .34, .70, 1)]; at = os_ch('ch_' + nom, [P[1], P[2], P[3]]); M.append(lame(nom, P, w, e, (math.sin(a), .15, math.cos(a)), mecheP, at, n=10, c=8, net=.2, dos=.9, feuille='meche'))
    r = np.random.RandomState(7)
    # rang de devant : il part de la lisière du front et monte tout droit (le dessin)
    for i, (az, L, w, out) in enumerate(((-64, .44, .066, .34), (-40, .54, .070, .20), (-17, .60, .072, .08), (6, .57, .070, .02), (28, .60, .070, .11), (50, .50, .068, .24), (72, .40, .062, .36))): meche(f'dev{i}', az, 50 - abs(az) * .30, L, [w * .55, w, w * .64, 0], out)
    # tempes : elles partent plus bas, longent la joue et remontent en s'ouvrant
    for g in (1, -1):
        meche(f'tempe{g}', 82 * g, 6, .44, [.034, .070, .046, 0], .34, cour=.05); meche(f'cote{g}', 104 * g, -18, .46, [.034, .074, .048, 0], .30, cour=.09); meche(f'bas{g}', 128 * g, -30, .42, [.036, .076, .048, 0], .34, cour=.10)
    # couronne et arrière : la flamme est pleine de profil comme de dos
    for i, (az, el, L, w, out) in enumerate(((-90, 58, .52, .070, .18), (90, 58, .52, .070, .18), (-30, 72, .56, .072, .06), (32, 72, .58, .072, .07), (180, 66, .54, .078, .16), (150, 40, .50, .080, .26), (-150, 40, .50, .080, .26), (180, 24, .48, .084, .34), (156, -4, .44, .082, .38), (-156, -4, .44, .082, .38), (180, -30, .38, .080, .44), (120, 34, .50, .074, .26), (-120, 34, .50, .074, .26))): meche(f'dos{i}', az, el, L, [w * .6, w, w * .62, 0], out)
    # petites pointes fines entre les grandes, sur la lisière
    for i, (az, L) in enumerate(((-52, .30), (-28, .34), (-5, .36), (17, .34), (40, .31), (62, .27))): meche(f'fin{i}', az, 44 - abs(az) * .3, L, [.014, .034, .020, 0], .20)
    # tissu à damier qui pend de la ceinture
    def damier(c): c.fond('#3b3348'); [c.forme([(i / 7, j / 6), ((i + 1) / 7, j / 6), ((i + 1) / 7, (j + 1) / 6), (i / 7, (j + 1) / 6)], '#6d5f92') for i in range(7) for j in range(6) if (i + j) % 2]
    M.append(extrude('damier', [(.055, .045), (.035, -.030), (-.055, -.105), (-.098, -.150), (-.088, .030)], .010, .003, (V3(-.085, s.hy + .010, .128), (.86, 0, .50), (0, 1, -.06)), damier, ['bassin', 'cuisse_D'], dur=.02))
    # ── visage relevé sur le dessin : paupière du haut épaisse qui plonge vers le nez, pupille en fente, bouche droite
    U = vers_visage(s, TT, D); PU = '#17111f'
    G_ = oeil_trace(U, [(516, 430), (528, 404), (543, 380), (560, 366), (578, 361), (600, 367), (621, 379)], [(516, 436), (532, 447), (556, 455), (580, 446), (600, 430), (612, 414), (619, 398)], .040, .020, (549, 412), [dict(p=[(549, 387), (553, 400), (554, 412), (552, 425), (548, 437), (544, 424), (543, 411), (545, 399)], col=PU)], ph=(.5, 1.1, 1.3, 1.1, .8, .5), pb=(.3, .7, 1, .9, .4), pend=1)
    d_ = oeil_trace(U, [(327, 375), (346, 360), (366, 351), (386, 353), (406, 368), (426, 393), (448, 428)], [(334, 390), (345, 408), (362, 428), (384, 445), (408, 452), (430, 445), (446, 435)], .040, .020, (413, 409), [dict(p=[(413, 384), (417, 396), (419, 409), (418, 421), (415, 433), (410, 422), (409, 409), (410, 396)], col=PU)], ph=(.5, .8, 1.1, 1.3, 1.1, .5), pb=(.3, .8, 1, .7, .3), pend=1)
    return dict(trait=ENCRE, peau=CLAIR, oeil=dict(x=.225, y=.600, l=.192, h=.165, blanc='#f2f1f8', trace=G_), oeilD=dict(trace=d_), base=dict(c=0, w=1.), bouche=dict(x=.0, y=.868, l=.10, t=.0135, trace=U(fin([(444, 492), (456, 485), (478, 484), (502, 485), (526, 488)], 18)), pr=[.8, 1, 1, 1, .7]))
def fabrique():
    s, M, x = simon.fabrique(variante); x['souples'] = {k: dict(raide=210, amorti=9, max=.16, poids=.0) for k in x['souples']}; return s, M, x
if __name__ == '__main__': sortie(fabrique, 'shoda')
