"""Bleuette, élève : toute mince, queue-de-cheval bleue jusqu'aux chevilles, grande frange qui avale l'œil droit, nœud géant, blazer court, bras gauche en prothèse, bottines à talons."""
from uniformes import *
from ashura import coque
PEAU, CHEV, PROF, CLAIR, BLEU, NUIT, NUIT2, BLANC, GRIS, METAL, METAL2 = '#f1ecf7', '#6f8fd8', '#3f56a4', '#a9c0f2', '#2f55c8', '#2f2a44', '#221d33', '#f0ebf6', '#8f86a3', '#a9a4b8', '#4a445c'
def fabrique():
    p = Perso(1.52, tete=.335, R=(.176, .162, .165), epaule=.100, hanche=.068, jambe=.470, bras=.195, avant=.185, main=.076, pied=.165, cou=.038); s, ny, hy, sy, d = p.s, p.ny, p.hy, p.sy, p.d; p.tete(PEAU, joue=.02, menton=.99)
    # ── cheveux ──
    p.cheveux = pcheveux(CHEV, PROF, racine=CLAIR); fr = pcheveux(CHEV, PROF, traits=3, t=.6, ep=4); long_ = pcheveux(CHEV, PROF, racine=CLAIR, traits=2, ep=6, t=.55); p.calotte(CHEV, (1.09, 1.10, 1.12))
    # chignon d'attache haut, à sa gauche, et immense queue en quatre pans
    base = p.tp(168, 48, 1.22)
    for i, (x, z, w, y, tw) in enumerate(((.02, -.30, .100, .20, .10), (.16, -.24, .095, .30, .24), (-.12, -.25, .095, .26, -.20), (.06, -.17, .080, .42, .06))): p.meche(f'queue{i}', [base + [x * .1, -.02, .02], base + [x * .35, .075, -.075 + z * .1], base + [x * .7, .02, -.150 + z * .25], V3(x * 1.0 + .02, 1.10, z), V3(x * 1.35 + .02, .82, z * 1.02), V3(x * 1.2 + .02, .55, z * .95), V3(x * 1.7 + .02, y + .06, z * .9), V3(x * 1.7 + tw, y - .06, z * .72)], [.030, w * .72, w * 1.05, w * 1.12, w * 1.1, w * .98, w * .62, 0], .48, peint=long_, os=5, i0=2, suit='torse', n=16, raide=70, amorti=6, max=.5, poids=.7, feuille='queue', taille=(.22, 1.1))
    p.plus(tuyau('elastique', [base + [0, -.028, .034], base + [0, .012, -.012]], [(0, .052, .052), (.5, .060, .060), (1, .054, .054)], NUIT2, 'tete', n=12, anneaux=3, net=1, devant=(0, .5, .8)))
    p.plus(noeud('noeud_tete', base + [0, .050, -.002], (1, .08, .05), (0, .85, -.5), (0, -.5, -.85), .170, 'tete', BLEU))
    for g in (1, -1): p.meche(f'pan_n{g}', [base + [.02 * g, .03, -.03], base + [.075 * g, -.045, -.105], base + [.125 * g, -.16, -.120], base + [.150 * g, -.25, -.105]], [.018, .036, .042, .030], .2, peint=lambda c: (c.fond(BLEU), c.trait([(90, .1), (86, .7)], 4)), os=2, i0=0, n=8, dehors=(.3, .1, -1), feuille='pan', plume=.8, raide=70, poids=.8)
    # frange immense à droite, mèche fine à gauche
    p.meche('fr1', [(22, 72, 1.05), (-2, 56, 1.24), (-22, 34, 1.34), (-34, 6, 1.36), (-34, -24, 1.32), (-24, -52, 1.24), V3(-.055, ny - .035, .175)], [.050, .092, .112, .110, .088, .050, 0], .36, peint=fr, n=15, feuille='frange', taille=(.2, .36)); p.meche('fr2', [(-14, 70, 1.05), (-40, 50, 1.26), (-58, 24, 1.34), (-66, -6, 1.36), (-66, -38, 1.36), V3(-.165, ny - .10, .098), V3(-.120, ny - .20, .140)], [.05, .088, .096, .088, .070, .046, 0], .36, peint=fr, n=15, os=2, i0=4, feuille='frange', taille=(.2, .36))
    p.meche('fr3', [(20, 72, 1.05), (34, 50, 1.23), (48, 30, 1.27), (62, 6, 1.24), (62, -14, 1.17)], [.045, .072, .062, .040, 0], .34, peint=fr, n=11, feuille='frange'); p.meche('fr4', [(14, 72, 1.05), (18, 48, 1.23), (23, 32, 1.24), (26, 22, 1.18)], [.036, .046, .030, 0], .34, peint=fr, n=8, feuille='frange')
    p.meche('tempe', [(66, 52, 1.04), (76, 18, 1.20), (78, -18, 1.24), V3(.165, ny - .06, .085), V3(.150, ny - .20, .110), V3(.185, ny - .30, .125)], [.040, .054, .050, .042, .028, 0], .42, os=2, i0=2, n=12, raide=100)
    p.meche('nuque', [(140, 30, 1.0), (140, -6, 1.16), (138, -40, 1.24), V3(.125, ny - .10, -.10)], [.06, .080, .060, 0], .38, sym=True, n=8); p.meche('nuq2', [(180, 20, 1.0), (180, -14, 1.17), (180, -46, 1.26), V3(0, ny - .12, -.13)], [.06, .085, .062, 0], .38, n=8)
    p.meche('crete', [(20, 80, 1.02), (60, 74, 1.24), (96, 58, 1.42), (106, 44, 1.66)], [.04, .056, .040, 0], .44, n=9); p.meche('crete2', [(-30, 80, 1.02), (-80, 70, 1.24), (-104, 52, 1.40), (-108, 40, 1.58)], [.04, .056, .040, 0], .44, n=9)
    # ── chemise, blazer court ──
    p.buste('chemise', lambda c: (c.fond(BLANC), c.ligne([(0, .2), (0, 1)], 3), [c.forme(cercle(4, t, 2.4, 8, .010), GRIS) for t in (.62, .74, .86)]), .82, .86, y1=.03)
    def pv(c):
        c.fond(NUIT); c.ligne([(0, .965), (360, .965)], 5, BLEU)
        for g in (0, 1):
            X = lambda a: 360 - a if g else a; c.forme([(X(24), .52), (X(38), .02), (X(62), .02), (X(66), .16), (X(52), .22), (X(56), .28)], NUIT2, trait=4); c.trait([(X(74), .34), (X(60), .56), (X(66), .76)], 4, '#6a6088'); c.trait([(X(128), .5), (X(158), .56)], 4, '#6a6088'); c.trait([(X(96), .2), (X(100), .5)], 4, '#6a6088')
        c.forme([(52, .36), (68, .36), (68, .50), (60, .55), (52, .50)], BLEU, trait=3.4); c.forme(cercle(33, .66, 4.2, 10, .022), '#c9c3d6', trait=3)
    p.plus(coque('blazer', sy - .008, hy + .065, [(0, .066, .062, -.012), (.06, .098, .078, -.010), (.15, .116, .088, -.006), (.38, .116, .094, 0), (.78, .106, .088, 0), (1, .122, .102, 0)], [(0, 56), (.12, 40), (.45, 20), (.7, 14), (1, 26)], .011, pv, ['bassin', 'colonne', 'torse'], n=22, anneaux=11, dur=.05)); p.col_chemise(BLANC, (.064, .058), k=.92); p.plus(noeud('noeud_col', (0, sy - .034, .090), (1, 0, 0), (0, 1, -.3), (0, .25, 1), .054, 'torse', BLEU, plume=.8))
    # ── jupe à volant bleu, collants ──
    p.jupe(NUIT, NUIT2, .072, .505, (.110, .092), (.232, .208), 11, peint=lambda c: (c.ligne([(-180, .84), (180, .84)], 12, BLEU), c.ligne([(-180, .72), (180, .72)], 3.4, '#8f9fd0')))
    p.plus(tuyau('ceinture', [(0, hy + .092, 0), (0, hy + .052, 0)], [(0, .104, .086), (.15, .112, .094), (.85, .116, .098), (1, .108, .090)], NUIT2, 'bassin', n=20, anneaux=4, sq=2.3, net=1))
    p.jambes('collant', lambda c: (c.fond('#cfc6de'), c.trait([(-34, .56), (2, .60), (32, .56)], 4), c.trait([(84, .3), (90, .7)], 3.4)), [(0, .054, .072), (.2, .055, .066), (.52, .037, .044), (.60, .040, .047), (.8, .035, .041), (1, .032, .038)], bas=.17, n=14, anneaux=10); p.hanches('#cfc6de', .095, .080, plume=0, y0=.02)
    # ── bras droit : manche de blazer ; bras gauche : prothèse ──
    def pm(c): c.fond(NUIT); plis_manche(c, '#6a6088', 4); c.bande(.88, .93, BLEU); c.ligne([(-180, .93), (180, .93)], 3)
    p.manche('manche', pm, [(0, .034, .038), (.10, .049, .052), (.32, .050, .050), (.48, .044, .046), (.56, .050, .050), (.85, .058, .058), (1, .060, .060)], cote='D', fin=-.012)
    p.anneau('poignet', -.026, .014, [(0, .046, .046), (.2, .051, .051), (.85, .050, .050), (1, .040, .040)], BLANC, cote='D')
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; p.plus(tuyau('mancheron', [a - d * .035 + [0, .004, 0], a, a + d * .095], [(0, .034, .038), (.25, .050, .053), (.8, .062, .062), (1, .058, .058)], lambda c: (c.fond(NUIT), c.bande(.82, .92, BLEU), c.trait([(60, .3), (80, .7)], 4, '#6a6088')), ['torse', 'epaule_G', 'bras_G'], n=16, anneaux=6, net=.7, dur=.022))
    def pp(c): c.fond(METAL); c.ligne([(-180, .16), (180, .16)], 4); c.ligne([(-180, .84), (180, .84)], 4); c.forme([(-34, .28), (34, .28), (26, .72), (-26, .72)], '#c9c5d6', trait=4); c.trait([(80, .2), (92, .8)], 4); c.trait([(-110, .3), (-100, .7)], 4)
    p.plus(tuyau('proth_bras', [a + d * .070, b - d * .030], [(0, .030, .030), (.15, .038, .038), (.8, .034, .034), (1, .026, .026)], pp, 'bras_G', n=12, anneaux=5, net=.8, brille=.8)); p.plus(boule('coude', b, (.036, .036, .036), METAL2, 'avant_G', n=12, m=8, brille=.8)); p.plus(boule('rivet', b + [0, 0, .030], (.014, .014, .012), BLEU, 'avant_G', n=8, m=5, plume=.5, lueur=.5))
    p.plus(tuyau('proth_avant', [b + d * .024, w - d * .006], [(0, .028, .028), (.12, .044, .044), (.45, .050, .050), (.88, .038, .038), (1, .030, .030)], lambda c: (pp(c), c.bande(.88, .97, BLEU)), 'avant_G', n=12, anneaux=7, net=.8, brille=.8))
    p.mains(PEAU, 1.05, tris=1700, cote='D'); p.mains(METAL, 1.16, griffe=.12, tris=1700, cote='G', brille=.8)
    # ── bottines à talon ──
    def pb(c): [c.ligne([(.36 + i * .075, .36), (.42 + i * .075, .5), (.36 + i * .075, .64)], 5, BLEU) for i in range(4)]
    x0, z0 = p.souliers('#2a2439', '#15111f', L=.250, l=.060, h=.030, talon=.050, bout=.074, tige=.105, dessin=pb, sq=2.4)
    p.tibia('bottine', .285, .085, [(0, .058, .062), (.10, .062, .066), (.30, .054, .058), (.7, .050, .058), (1, .054, .066)], lambda c: (c.fond('#2a2439'), c.bande(-.1, .12, BLEU), c.ligne([(-180, .12), (180, .12)], 3.4), [c.ligne([(-16, .24 + i * .14), (0, .29 + i * .14), (16, .24 + i * .14)], 4.6, BLEU) for i in range(5)]), dx=(.008, .004), brille=.4)
    V = dict(peau=PEAU, joues='#d9c2de', marques=[dict(f='ligne', p=[(.60, .352), (.68, .322), (.770, .346)], col='#2f3f80', l=.013)], oeil=dict(x=.210, y=.550, l=.142, h=.140, iris='#3f66d8', pupille='#1a2148', rx=.50, ry=.82, repos=.68, lueur='#ffffff', queue=-.06, cils=3, cerne=None), oeilD=dict(non=1), base=dict(c=.75, w=1.), bouche=dict(x=.035, y=.800, l=.078, t=.0135))
    return p.fini('Bleuette', V)
