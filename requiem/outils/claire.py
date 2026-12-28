"""Claire, élève : papier blanc, immense chevelure pâle à deux touffes en oreilles de chat, cardigan trop grand, uniforme marin sombre, ruban jaune beurre, chat en peluche à la hanche."""
from uniformes import *
PEAU, CHEV, OMBRE, FOND, NUIT, NUIT2, LAINE, LAINE2, BLANC, JAUNE = '#f4eff9', '#ebe4f0', '#b3a6c6', '#8f82a8', '#383049', '#292236', '#a79bbd', '#8b7fa3', '#f1ebf6', '#f0cf6e'
def fabrique():
    p = Perso(1.63, tete=.350, R=(.182, .168, .170), epaule=.112, hanche=.076, jambe=.450, bras=.205, avant=.195, main=.082, pied=.17, cou=.036); s, ny, hy, sy, d = p.s, p.ny, p.hy, p.sy, p.d; p.tete(PEAU)
    # ── cheveux : rideau de grosses mèches jusqu'aux genoux, touffes en oreilles, frange inquiète ──
    p.cheveux = pcheveux(CHEV, OMBRE); fr = pcheveux(CHEV, OMBRE, traits=3, t=.55); dc = pcheveux(CHEV, OMBRE, traits=1, ep=5.5); fo = pcheveux(FOND, '#6f6389', traits=2); p.calotte(CHEV, (1.10, 1.11, 1.13))
    for i, (x, bx, by, r, w) in enumerate(((0, .02, .52, 180, .128), (.10, .20, .56, 146, .125), (-.10, -.26, .46, -146, .125))): p.meche(f'dos{i}', [(r, 66, 1.02), (r, 30, 1.26), (r, -12, 1.30), V3(x * 1.3, 1.16, -.215), V3(x * 1.7, .86, -.235), V3(bx * 1.15, .66, -.215), V3(bx * 1.95, by, -.120)], [.07, w, w * 1.02, w, w * .94, w * .66, 0], .40, os=4, i0=2, suit='torse', n=13, c=7, peint=dc, raide=75, amorti=6.5, max=.5, feuille='dos', taille=(.2, .9))
    p.meche('flanc', [(104, 58, 1.02), (106, 24, 1.26), (104, -18, 1.32), V3(.215, 1.14, -.125), V3(.265, .90, -.150), V3(.300, .72, -.120), V3(.430, .655, -.040)], [.06, .104, .108, .100, .092, .060, 0], .40, os=4, i0=2, suit='torse', n=13, c=7, peint=dc, sym=True, raide=75, amorti=6.5, feuille='dos', taille=(.2, .9))
    p.meche('fond', [(76, 40, 1.0), (84, 4, 1.10), (84, -36, 1.14), V3(.150, 1.12, -.02)], [.05, .078, .078, .03], .36, peint=fo, sym=True, feuille='fond', plume=.7)
    p.meche('joue', [(60, 66, 1.05), (74, 34, 1.24), (78, 0, 1.28), V3(.196, 1.27, .070), V3(.160, 1.10, .130), V3(.150, .97, .150), V3(.192, .86, .165)], [.045, .070, .072, .068, .058, .040, 0], .44, os=3, i0=2, suit='torse', n=13, c=7, sym=True, raide=90, dehors=(.55, .1, 1), taille=(.14, .5), feuille='joue')
    p.meche('oreille', [(38, 42, .98), (37, 56, 1.22), (36, 62, 1.50), (36, 66, 1.96)], [.104, .110, .078, 0], .40, os=1, i0=1, n=11, c=7, sym=True, raide=220, amorti=9, max=.28, poids=0, dehors=(.15, .1, 1))
    p.meche('fr_g', [(8, 74, 1.05), (26, 54, 1.22), (42, 34, 1.27), (54, 10, 1.25), (58, -8, 1.20)], [.045, .074, .068, .046, 0], .34, peint=fr, n=11, feuille='frange'); p.meche('fr_d', [(-8, 74, 1.05), (-26, 54, 1.22), (-40, 34, 1.27), (-52, 12, 1.25), (-60, -12, 1.20)], [.045, .074, .070, .050, 0], .34, peint=fr, n=11, feuille='frange')
    p.meche('fr_m1', [(6, 76, 1.05), (8, 50, 1.23), (12, 28, 1.25), (17, 9, 1.19)], [.040, .058, .042, 0], .34, peint=fr, n=9, feuille='frange'); p.meche('fr_m2', [(-4, 76, 1.05), (-10, 52, 1.24), (-13, 34, 1.25), (-8, 17, 1.19)], [.040, .054, .038, 0], .34, peint=fr, n=9, feuille='frange')
    p.meche('epi', [(0, 80, 1.0), (-10, 86, 1.26), (-40, 78, 1.42), (-70, 66, 1.36)], [.018, .024, .018, 0], .6, n=8, dehors=(0, .2, 1), plume=.8)
    # ruban de tête
    o = p.tp(-62, 34, 1.36); p.plus(noeud('ruban', o, (.62, .10, 1), (-.25, 1, .1), (-.9, .2, .6), .082, 'tete', JAUNE))
    # ── robe marine : buste, jupe plissée ──
    def pb(c): c.fond(NUIT); [c.trait([(g * 60, .30), (g * 44, .55), (g * 42, .95)], 4) for g in (1, -1)]
    p.buste('robe', pb, .92, .93, y1=.05)
    p.jupe(NUIT, NUIT2, .055, .535, (.140, .110), (.285, .250), 12, peint=lambda c: (c.ligne([(-180, .80), (180, .80)], 9, BLANC), c.ligne([(-180, .90), (180, .90)], 5, BLANC)))
    # ── cardigan trop grand, ouvert, épaules tombantes ──
    from ashura import coque, doublure
    def pc(c):
        c.fond(LAINE); c.bande(.90, 1.1, LAINE2); c.ligne([(0, .90), (360, .90)], 3.4); [c.ligne([(a, .91), (a + 1, 1.)], 2.6) for a in range(20, 345, 9)]
        for a0, a1 in ((0, 38), (322, 360)): c.forme([(a0, -.1), (a1, -.1), (a1, .90), (a0, .90)], LAINE2)
        for a in (38, 322): c.ligne([(a, 0), (a, .9)], 3.4)
        for g in (0, 1): X = lambda a: 360 - a if g else a; c.trait([(X(60), .30), (X(66), .46), (X(58), .60)], 4.2); c.trait([(X(46), .70), (X(70), .76), (X(96), .72)], 4.2); c.trait([(X(130), .5), (X(158), .56)], 4); c.trait([(X(100), .18), (X(104), .4)], 4)
        for t in (.34, .54, .74): c.forme(cercle(33, t, 3.6, 12, .018), NUIT2)
    p.plus(coque('cardigan', sy - .010, hy - .045, [(0, .080, .072, -.012), (.06, .116, .086, -.010), (.13, .134, .097, -.006), (.32, .139, .106, 0), (.72, .152, .118, 0), (.90, .176, .138, 0), (1, .168, .130, .0)], [(0, 60), (.10, 42), (.30, 28), (.7, 24), (1, 30)], .012, pc, ['bassin', 'colonne', 'torse'], n=24, anneaux=12, dur=.05))
    def pm(c): c.fond(LAINE); plis_manche(c); c.bande(.905, 1.1, LAINE2); c.ligne([(-180, .905), (180, .905)], 3.4); [c.ligne([(a, .915), (a + 4, 1.)], 2.6) for a in range(-180, 180, 20)]
    p.manche('manche', pm, [(0, .040, .044), (.10, .060, .062), (.30, .063, .062), (.46, .058, .058), (.56, .070, .068), (.76, .080, .078), (.89, .076, .076), (.91, .062, .064), (1, .058, .060)], fin=.028)
    p.mains(PEAU, 1.08, tris=1900)
    # ── col marin, nœud jaune ──
    A = [0, 14, 40, 70, 110, 135, 180]; p.col((A, [.060, .066, .074, .078, .078, .076, .072], [.074, .072, .070, .068, .066, .066, .066], [-.052, -.018, .020, .034, .036, .034, .032], [.030, .080, .146, .160, .154, .146, .128], [.104, .108, .116, .110, .118, .140, .134], [-.110, -.088, -.066, -.058, -.078, -.150, -.156]), lambda c: (c.fond(BLANC), c.ligne([(-180, .74), (180, .74)], 5.5, NUIT), c.ligne([(-180, .87), (180, .87)], 5.5, NUIT)), nom='col_marin', bombe=.010, na=32, nt=4)
    p.plus(noeud('noeud', (0, sy - .098, .122), (1, 0, .05), (0, 1, -.2), (0, .15, 1), .086, 'torse', JAUNE))
    for g in (1, -1): p.meche(f'pan{g}', [V3(.004 * g, sy - .105, .124), V3(.030 * g, sy - .165, .135), V3(.050 * g, sy - .235, .138)], [.012, .024, .021], .22, peint=lambda c: (c.fond(JAUNE), c.trait([(90, .1), (90, .7)], 4)), os=1, i0=0, n=6, pere='torse', dehors=(0, 0, 1), feuille='pan', plume=.7, raide=60, poids=.8)
    # ── jambes : collants noirs, chaussettes plissées, souliers à bride ──
    p.jambes('collant', lambda c: (c.fond(NUIT2), c.trait([(-30, .60), (4, .63), (34, .60)], 4, '#51466a')), [(0, .062, .082), (.2, .064, .078), (.52, .045, .052), (.60, .048, .055), (.8, .044, .050), (1, .038, .044)], bas=.13, n=14, anneaux=10); p.hanches(NUIT2, .110, .088, plume=0, y0=.02)
    p.tibia('chaussette', .250, .100, [(0, .058, .064), (.14, .070, .076), (.34, .060, .066), (.5, .072, .078), (.7, .062, .068), (.86, .072, .080), (1, .056, .064)], lambda c: (c.fond(BLANC), c.trait([(-70, .30), (0, .38), (70, .30)], 4), c.trait([(-60, .66), (10, .74), (80, .64)], 4), c.trait([(130, .3), (180, .36)], 4), c.trait([(-180, .68), (-130, .62)], 4)), net=.4)
    p.souliers('#2c2539', '#d8cfe2', L=.290, l=.074, h=.034, bout=.100, tige=.082, bride=[.40], boucle=JAUNE)
    # ── chat en peluche accroché au cardigan ──
    o = V3(-.150, hy - .040, .128); a = p.chaine('peluche', [o, o + [-.012, -.055, .012], o + [-.018, -.170, .018]], 2, 'bassin', raide=70, amorti=5, max=.8, poids=.8); c0 = o + [-.018, -.105, .020]; p.plus(tuyau('cordon', [o + [.004, .03, 0], c0 + [0, .04, 0]], [(0, .005, .005), (1, .005, .005)], JAUNE, ('chaine', a), n=6, anneaux=4, plume=.5))
    def pch(c): c.fond('#cbbfda'); [c.forme(cercle(g * 24, .46, 9, 12, .10), ENCRE) for g in (1, -1)]; c.trait([(-12, .62), (-5, .67), (0, .62), (5, .67), (12, .62)], 5, ENCRE, (1, 1, 1))
    p.plus(boule('chat', c0, (.058, .050, .042), pch, a[-1], n=14, m=9, plume=.7), boule('chat_corps', c0 + [0, -.066, -.002], (.032, .038, .027), '#cbbfda', a[-1], n=10, m=7, plume=.6), *[extrude(f'chat_or{g}', [(-.021, 0), (.021, 0), (.007 * g, .038)], .014, .003, (c0 + [.032 * g, .034, 0], (1, -.3 * g, 0), (.3 * g, 1, 0)), '#cbbfda', a[-1], plume=.6) for g in (1, -1)])
    k = lambda P: dict(f='ligne', p=P, col=ENCRE, l=.016, m=1)
    V = dict(peau=PEAU, joues='#e6c9d8', marques=[k([(.605, .372), (.672, .338), (.768, .392)])], oeil=dict(x=.200, y=.560, l=.128, h=.152, iris='#4a4062', pupille='#1b1424', rx=.56, ry=.80, repos=.80, lueur='#ffffff', queue=.06, inc=-.10, vers=-.02, cils=2, pli=0), base=dict(c=-.05, w=.8, iris=.92), bouche=dict(y=.810, l=.062, t=.0125))
    return p.fini('Claire', V)
