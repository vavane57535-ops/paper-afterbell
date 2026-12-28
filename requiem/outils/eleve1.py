"""Figurant 1 : petit rond inquiet, coupe au bol, grosses lunettes, culotte courte, cartable plus large que lui."""
from eleve import *
def cheveux(p):
    f = pcheveux('#4a3f5e', '#75688d', traits=1, ep=4.6, t=.35); p.cheveux = f; p.calotte('#4a3f5e', (1.08, 1.10, 1.10), n=16, m=9)
    for i, az in enumerate(range(-180, 180, 36)): e = 20 if abs(az) < 20 else 14 if abs(az) < 50 else -8 if abs(az) < 80 else -20; p.meche(f'bol{i}', [(az, 82, 1.06), (az, 48, 1.24), (az, (48 + e) / 2, 1.30), (az, e, 1.22)], [.050, .078, .080, .062], .30, n=8, c=6, feuille='bol', pointe=False)
    p.meche('epi', [(180, 80, 1.05), (170, 80, 1.34), (150, 70, 1.62)], [.030, .038, 0], .5, n=6, c=6)
def fabrique():
    k = dict(col=ENCRE); MQ = [dict(f='ligne', p=[(.60, .372), (.68, .372), (.775, .412)], l=.018, m=1, **k), dict(f='poly', p=[(.474, .800), (.526, .800), (.522, .845), (.478, .845)], col='#ffffff'), dict(f='ligne', p=[(.474, .800), (.478, .845), (.522, .845), (.526, .800)], l=.007, **k)]
    return eleve('Élève 1', 1.36, ampleur=1.38, accent='#d9a93c', haut='gilet', bas='short', teinte='#5b5070', bas_col='#3f364f', coiffure=cheveux, chaussettes=(BLANC, '#d9a93c', .255), jambe=.415, cou=.022, joue=.08, tete=.336, extra=lambda p: (lunettes(p, .070), cartable(p, '#8a7f9c', l=.160, h=.140, ep=.120, y=-.190)),
        visage=dict(peau='#efe8f3', joues='#dcc3dd', marques=MQ, oeil=dict(x=.205, y=.560, l=.112, h=.116, iris='#4b4060', pupille='#1b1626', rx=.44, ry=.72, repos=.74, inc=-.14, lueur='#ffffff'), base=dict(c=-.2, w=.9), bouche=dict(y=.795, l=.075, t=.0140)))
