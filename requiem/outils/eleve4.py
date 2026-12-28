"""Figurante 4 : une montagne de boucles et un bandeau, cardigan à lisière lilas, taches de rousseur, sourire de travers."""
from eleve import *
def cheveux(p):
    C = '#3a2f47'; f = lambda c: (c.fond(C), [c.trait([(a, .22), (a + 34, .42), (a + 20, .62), (a - 8, .52)], 5, '#7a6b92', (.2, 1, .2)) for a in range(-160, 180, 80)]); p.cheveux = pcheveux(C, '#5d5070', traits=1); p.calotte(C, (1.12, 1.14, 1.14), n=16, m=9)
    B = [(0, 88, 1.40, .108), (102, 62, 1.44, .108), (-102, 62, 1.44, .108), (180, 56, 1.44, .116), (112, 28, 1.54, .112), (-112, 28, 1.54, .112), (140, 24, 1.52, .118), (-140, 24, 1.52, .118), (180, 8, 1.50, .118), (88, -2, 1.46, .100), (-88, -2, 1.46, .100), (128, -22, 1.50, .108), (-128, -22, 1.50, .108), (180, -30, 1.42, .110), (96, -36, 1.46, .082), (-96, -36, 1.46, .082)]
    for i, (a, e, r, k) in enumerate(B): p.plus(boule(f'boucle{i}', p.tp(a, e, r), (k, k * .95, k), f, 'tete', n=10, m=6, feuille='boucle', deforme=lambda d, i=i: 1 + .09 * np.sin(d[:, 0] * 5 + i) * np.sin(d[:, 1] * 6 + i * 2)))
    for i, (a, e, r, k) in enumerate(((-30, 40, 1.17, .060), (2, 43, 1.18, .062), (34, 40, 1.17, .060), (-60, 26, 1.17, .056), (62, 26, 1.17, .056))): p.plus(boule(f'frison{i}', p.tp(a, e, r), (k, k * .9, k * .8), f, 'tete', n=8, m=5, feuille='boucle'))
    P = [p.tp(a, 60 - 34 * abs(a / 96) ** 2, 1.36) for a in np.linspace(-96, 96, 13)]; p.plus(tuyau('bandeau', P, [(0, .040, .016), (.5, .050, .022), (1, .040, .016)], lambda c: (c.fond(p.accent), [c.ligne([(-180, t), (180, t + .02)], 5, BLANC) for t in np.arange(.06, 1, .11)]), 'tete', n=6, anneaux=13, lisse_chemin=1, sq=3, devant=(0, 1, 0)))
def extra(p):
    for i, x in enumerate((-.012, .016)): p.plus(boule(f'badge{i}', V3(-.082 + x * 1.4, p.sy - .120 - .040 * i, .112 * p.A ** .8), (.019, .019, .008), (p.accent, BLANC)[i], 'torse', n=9, m=6, plume=.6, brille=.5))
def fabrique():
    k = dict(col='#5d4860'); MQ = [dict(f='rond', p=[x, y, .0085], m=1, **k) for x, y in ((.640, .690), (.675, .712), (.710, .688), (.690, .742))] + [dict(f='ligne', p=[(.60, .396), (.69, .352), (.790, .386)], l=.020, m=1, col=ENCRE)]
    return eleve('Élève 4', 1.54, ampleur=1.16, peau='#b29db4', accent='#b98ae0', haut='cardigan', bas='jupe', teinte='#8b829b', bas_col='#423850', coiffure=cheveux, extra=extra, chaussettes=(BLANC, '#b98ae0', .200), joue=.05, jambe=.445,
        visage=dict(peau='#b29db4', marques=MQ, oeil=dict(x=.205, y=.550, l=.138, h=.132, iris='#6d4f94', pupille='#1f1430', rx=.46, ry=.80, repos=.74, queue=.02, cils=2, lueur='#ffffff'), base=dict(c=.8, w=1.2, dx=.2), bouche=dict(y=.800, l=.085, t=.0145)))
