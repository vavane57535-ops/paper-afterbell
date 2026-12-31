"""Shoda, d'après le dessin de l'utilisateur (debout, seule, les poings sur les hanches) : peau d'ombre, un œil blanc plissé sous la frange, l'autre caché ; grands pics noirs aux reflets bleu nuit rejetés en arrière ; casque blanc ; grand col noir ; veste blanche ouverte ; boucle claire ; gants sombres ; pantalon noir très évasé ; grosses chaussures blanches.
Pose neutre : c'est le jeu qui l'anime. Fabrique : python tapes/outils/perso/shoda.py [sortie.glb]"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils')); sys.path.append(ICI)
from ski import *
from outils_quatre import vers_visage, oeil_trace, releve, fin, tete_ronde, mains_dessin, facettes, plis3d, Pied, sortie
ENCRE = '#09080d'; NOIR, BLEU, PEAU, OMBRE, BLANC, GRIS, COL, PANT, PANT2, GANT, LAV = '#15131d', '#17124a', '#47464c', '#322f42', '#f3eee8', '#b9b9b9', '#232228', '#302f33', '#1f1e22', '#33313d', '#bdbcd2'
def fabrique():
    s = rig(H=1.64, tete=.335, epaule=.120, hanche=.082, jambe=.480, bras=.238, avant=.222, main=.094, pied=.24, cou=.03); hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .176, -.002); R = V3(.190, .170, .174); M, chs, sou = [], [], {}; tp = sur(Hc, R); K = .00196; D = releve(184, 268, K, Hc)
    H_ = lambda x, y, z: Hc + V3(x, y, z)
    def chaine(nom, P, k, **o): a = chaine_os(s, nom, coupe_os(P, k)); chs.append(a); sou[a[0]] = dict(raide=210, amorti=10, max=.22, poids=.0) | o; return ('chaine', ['tete', *a])
    # noir d'encre, un reflet bleu nuit franc sur une moitié de la mèche : le dessin n'a pas de dégradé
    def pm(bleu=1):
        def f(c):
            c.fond(NOIR)
            if bleu: c.forme([(96, .16), (122, .10), (138, .40), (116, .84), (102, .90), (90, .55)], BLEU, True)
            c.trait([(58, .14), (68, .5), (86, .9)], 4, '#2a2738', (.1, .8, .1))
        return f
    def me(nom, P, w, ep=.5, k=0, n=11, vers=('c', Hc - V3(0, .06, .02)), bleu=1, **o): M.append(lame(nom, P, w, ep, vers, pm(bleu), chaine('ch_' + nom, P[1:], k, **o) if k else 'tete', n=n, feuille='meche'))
    T = tete_ronde(Hc, R, PEAU, .05, .045, pointu=.10, bas=1.02); M.append(T); M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .048, .046), (1, .056, .052)], OMBRE, ['tete', 'cou', 'torse'], n=12, anneaux=4, plume=.5))
    M.append(calotte(Hc, R, NOIR, k=1.09, front=.34))
    # ── les cinq grands pics du dessin : ils partent de derrière le casque, montent et filent en arrière, vers sa gauche ──
    for nom, P, w in (('p1', [H_(-.105, .110, -.03), H_(-.128, .215, -.06), H_(-.140, .300, -.085), H_(-.150, .392, -.10)], [.062, .058, .036, 0]),
                      ('p2', [H_(-.040, .120, -.04), H_(-.036, .270, -.09), H_(.018, .400, -.135), H_(.074, .515, -.17)], [.090, .092, .060, 0]),
                      ('p3', [H_(.050, .115, -.05), H_(.110, .260, -.13), H_(.200, .375, -.20), H_(.300, .480, -.26)], [.092, .100, .064, 0]),
                      ('p4', [H_(.110, .085, -.06), H_(.215, .170, -.16), H_(.330, .250, -.24), H_(.452, .312, -.30)], [.090, .098, .060, 0]),
                      ('p5', [H_(.120, .020, -.07), H_(.225, .058, -.17), H_(.345, .102, -.25), H_(.468, .136, -.31)], [.088, .098, .062, 0])): me(nom, P, w, .62, 2, 13, (0, .35, 1) if nom < 'p4' else (.2, .8, .6))
    # le reste de la gerbe : pleine de dos et de l'autre côté
    for nom, P, w in (('g1', [H_(-.120, .060, -.05), H_(-.215, .115, -.09), H_(-.290, .130, -.13), H_(-.372, .098, -.16)], [.074, .070, .042, 0]), ('g2', [H_(-.140, -.010, -.05), H_(-.225, -.010, -.10), H_(-.290, -.035, -.14), H_(-.352, -.080, -.16)], [.070, .066, .040, 0]), ('g3', [H_(-.130, -.075, -.04), H_(-.200, -.105, -.08), H_(-.240, -.140, -.10), H_(-.290, -.190, -.11)], [.056, .054, .034, 0]),
                      ('a1', [H_(-.060, .110, -.10), H_(-.080, .235, -.21), H_(-.075, .330, -.31), H_(-.050, .400, -.42)], [.088, .092, .056, 0]), ('a2', [H_(.040, .060, -.12), H_(.075, .160, -.26), H_(.125, .230, -.38), H_(.190, .270, -.50)], [.090, .096, .058, 0]), ('a3', [H_(-.070, .020, -.12), H_(-.110, .070, -.25), H_(-.130, .090, -.36), H_(-.140, .070, -.47)], [.088, .090, .054, 0]),
                      ('a4', [H_(.080, -.030, -.11), H_(.150, -.010, -.23), H_(.220, .000, -.33), H_(.300, -.010, -.42)], [.084, .086, .052, 0]), ('a5', [H_(-.010, -.060, -.12), H_(-.020, -.070, -.25), H_(-.030, -.105, -.34), H_(-.040, -.165, -.42)], [.084, .084, .050, 0])): me(nom, P, w, .62, 2, 12, (0, .6, -1) if nom[0] == 'a' else (-.3, .6, .7), bleu=nom in ('g1', 'a1', 'a3'))
    # nuque : petites pointes noires sous le casque
    for i, (az, L) in enumerate(((-100, .13), (-122, .16), (-146, .15), (-170, .19), (166, .16), (142, .17), (118, .15), (98, .17))): me(f'n{i}', [tp(az, -6, 1.02), tp(az, -30, 1.12), tp(az + 4, -52, 1.16) + V3(0, -L * .25, 0), tp(az + 7, -58, 1.24) + V3(0, -L * .62, 0)], [.050, .054, .032, 0], .42, bleu=0)
    # ── la frange, sous le casque : une grande mèche bleu nuit tombe sur l'œil gauche ──
    me('f_oeil', [tp(-4, 62, 1.08), tp(8, 34, 1.19), tp(21, 6, 1.21), tp(27, -36, 1.12)], [.040, .062, .062, 0], .30, 1, max=.10)
    me('f_joue', [tp(34, 58, 1.07), tp(44, 28, 1.18), tp(50, -4, 1.20), tp(47, -46, 1.16)], [.040, .058, .052, 0], .30, 1, bleu=0, max=.12)
    me('f_mil', [tp(-14, 62, 1.08), tp(-12, 40, 1.17), tp(-7, 20, 1.19), tp(-1, -9, 1.12)], [.034, .046, .034, 0], .30, bleu=0)
    me('f_d1', [tp(-28, 60, 1.07), tp(-32, 38, 1.17), tp(-29, 22, 1.18), tp(-19, 4, 1.11)], [.034, .046, .032, 0], .30, bleu=0)
    me('f_d2', [tp(-46, 56, 1.07), tp(-54, 32, 1.17), tp(-54, 12, 1.18), tp(-42, -4, 1.12)], [.036, .050, .038, 0], .30)
    me('f_d3', [tp(-66, 48, 1.06), tp(-72, 20, 1.17), tp(-72, -10, 1.17), tp(-60, -38, 1.13)], [.036, .048, .036, 0], .32, bleu=0)
    me('f_g3', [tp(66, 50, 1.06), tp(70, 18, 1.17), tp(72, -14, 1.18), H_(.168, -.215, .060)], [.038, .054, .044, 0], .32, 1, bleu=0)
    # ── casque audio : large bande blanche posée sur le devant du crâne, gros écouteurs pointus vers le haut ──
    q = np.radians(np.linspace(-97, 97, 25)); AR = [H_(math.sin(a) * .222, math.cos(a) * .212 - .004, .058 * math.cos(a) ** .7 if math.cos(a) > 0 else 0) for a in q]
    M.append(tuyau('arceau', AR, [(0, .022, .010), (.18, .030, .012), (.5, .036, .012), (.82, .030, .012), (1, .022, .010)], lambda c: (c.fond(BLANC), c.forme([(-120, .22), (-60, .26), (-58, .70), (-120, .72)], GRIS, True)), 'tete', n=12, anneaux=25, sq=3.2, net=.6, lisse_chemin=1, devant=(0, 1, .3)))
    for g in (1, -1):
        o = Hc + V3(.226 * g, -.018, .006); hx = V3(0, 0, -g); CO = [(-.012, .158), (.022, .140), (.052, .086), (.066, .010), (.058, -.070), (.028, -.118), (-.022, -.124), (-.054, -.084), (-.066, -.010), (-.054, .078)]
        M.append(facettes(extrude('coussin', CO, .052, .016, (o, hx, (.10 * g, 1, 0)), lambda c: (c.fond(BLANC), c.forme([(.62, .30), (.86, .42), (.80, .80), (.52, .92), (.46, .60)], GRIS, True), c.trait([(.42, .06), (.34, .34), (.38, .60), (.30, .90)], 5), c.trait([(.42, .06), (.62, .24), (.70, .50)], 3.6)), 'tete')))
        M.append(facettes(extrude('coque', [(x * .60, y * .60 + .004) for x, y in CO], .026, .010, (o + V3(.034 * g, 0, 0), hx, (.10 * g, 1, 0)), lambda c: (c.fond(GRIS), c.trait([(.3, .2), (.5, .5), (.4, .8)], 5)), 'tete')))
    # ── haut noir, bande bleu nuit, veste blanche courte et bouffante, ouverte ──
    att = ['torse', 'colonne', 'bassin']
    M.append(robe('haut', [(sy + .004, .074, .064), (sy - .03, .118, .084), (sy - .12, .130, .096), (hy + .12, .122, .094), (hy + .02, .128, .098)], lambda c: (c.fond('#1a191f'), c.forme([(-30, .40), (-4, .30), (16, 1.02), (-34, 1.02)], '#1a144e', True), c.forme([(8, .28), (26, .34), (40, 1.02), (18, 1.02)], '#3b3a40', True), c.trait([(4, .2), (12, .6), (20, 1.)], 4)), att, n=26, anneaux=12))
    def pv(c):
        c.fond(BLANC)
        for a in (60, 300): c.trait([(a, .16), (a + 6, .42), (a - 6, .60)], 5)
        c.forme([(66, .20), (84, .34), (92, .56), (78, .62), (70, .44)], GRIS, True); c.forme([(286, .66), (322, .62), (330, .90), (300, .94)], GRIS, True); c.trait([(330, .60), (310, .66), (296, .80)], 5); c.trait([(34, .60), (52, .64), (60, .80)], 5); c.trait([(120, .30), (150, .42), (180, .40), (214, .44), (240, .32)], 5); c.trait([(130, .80), (170, .74), (220, .82)], 5); c.ligne([(0, .93), (360, .93)], 4)
    M.append(ouvert('veste', [(sy + .010, .100, .084, 0, 20), (sy - .03, .148, .104, 0, 18), (sy - .11, .166, .122, 0, 19), (hy + .16, .176, .132, 0, 22), (hy + .075, .172, .128, 0, 25), (hy + .040, .150, .112, 0, 27)], .018, pv, att, n=30, anneaux=14, net=.7))
    def pc(c): c.fond(COL); c.trait([(60, .2), (90, .5), (80, .9)], 5); c.trait([(300, .2), (270, .5), (282, .9)], 5); c.trait([(150, .3), (180, .5), (214, .35)], 5); c.forme([(236, .10), (300, .16), (290, .70), (244, .66)], '#211a55', True)
    # le grand col : il monte contre la nuque, s'évase sur les épaules et se referme en pointe devant
    M.append(ouvert('col', [(sy + .036, .098, .090, -.012, 7), (sy + .030, .126, .112, -.012, 8), (sy + .010, .170, .138, -.014, 10), (sy - .024, .200, .154, -.016, 14), (sy - .052, .186, .144, -.014, 21), (sy - .060, .150, .118, -.010, 27)], .020, pc, ['cou', 'torse'], n=30, anneaux=15, net=.6, bas=lambda a: -.034 * np.maximum(np.cos(np.radians(a)), 0) ** 3)); M.append(robe('col_int', [(sy + .020, .088, .082), (sy - .005, .088, .080), (sy - .05, .100, .080)], '#17161b', ['cou', 'torse'], n=20, anneaux=5))
    M.append(boule('capuche', (0, sy - .044, -.112), (.144, .088, .062), lambda c: (c.fond(COL), c.trait([(150, .4), (180, .56)], 5), c.trait([(-150, .4), (-180, .56)], 5)), 'torse', n=20, m=12))
    # manches : pleines au coude, resserrées sur le gant
    def pw(c): c.fond(BLANC); c.forme([(-60, .40), (-10, .47), (30, .56), (-20, .72), (-66, .62)], GRIS, True); c.forme([(120, .70), (176, .62), (178, .90), (130, .92)], GRIS, True); plis_bras(c, 5)
    M += [plis3d(m, [(-60, .44, 40, .51, .012, .022), (110, .43, 200, .51, .012, .022), (-40, .74, 40, .80, .012, .020), (130, .82, 215, .76, .012, .020)]) for m in manches(s, [(0, .052, .056), (.12, .076, .080), (.34, .082, .084), (.50, .092, .100, .004), (.62, .096, .098, .002), (.80, .088, .088), (.93, .070, .070), (1, .050, .050)], pw, n=18, anneaux=20)[:1]]; m = M.pop(); M += [m, miroite(m)]
    w, d = s.P['main_G'], s.d; m = tuyau('gant_G', [w - d * .050, w + d * .022], [(0, .050, .050), (.2, .058, .060), (.8, .052, .056), (1, .044, .050)], lambda c: (c.fond(GANT), c.ligne([(-180, .30), (180, .30)], 4)), 'avant_G', n=14, anneaux=5); M += [m, miroite(m)]; M += mains_dessin(s, GANT, larg=1.20, gros=1.22, courbe=.36, pointe=.74)
    # ── ceinture et sa grande boucle claire ──
    M.append(tuyau('hanches', [(0, hy + .066, 0), (0, hy - .062, 0)], [(0, .132, .100), (.45, .142, .106), (.8, .118, .088), (1, .05, .045)], PANT, 'bassin', n=24, anneaux=7, sq=2.4, net=.6)); M.append(tuyau('ceinture', [(0, hy + .066, 0), (0, hy + .022, 0)], [(0, .136, .106), (.15, .146, .114), (.85, .148, .116), (1, .138, .108)], lambda c: (c.fond(PANT2), c.ligne([(-180, .5), (180, .5)], 3, '#4a4950')), 'bassin', n=26, anneaux=5, sq=2.4, net=1))
    M.append(extrude('boucle', [(-.064, .036), (.062, .042), (.066, -.030), (-.058, -.036)], .016, .005, (V3(.006, hy + .042, .118), V3(1, 0, 0), V3(0, 1, .03)), lambda c: (c.fond('#cfcdc9'), c.forme([(.30, 1.), (.52, 0), (.66, 0), (.46, 1.)], '#f6f3ee', False), c.forme([(-.02, -.02), (.10, -.02), (.10, 1.02), (-.02, 1.02)], '#26252a', False)), 'bassin', brille=.5))
    # ── pantalon : droit à la cuisse, très évasé, il s'empile en gros plis sur les chaussures ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pp(c):
        c.fond(PANT); c.forme([(-180, .0), (-64, .0), (-56, .5), (-72, 1.02), (-180, 1.02)], PANT2, True); E = '#0b0a0e'
        c.trait([(-40, .06), (0, .12), (40, .09)], 5, E); c.trait([(-20, .44), (16, .49), (44, .46)], 5, E); c.trait([(-60, .82), (-10, .74), (40, .68)], 6, E); c.trait([(-50, .90), (0, .83), (54, .79)], 5.4, E); c.trait([(-30, .96), (20, .90), (66, .88)], 5, E); c.trait([(120, .80), (160, .74), (178, .75)], 5.4, E); c.trait([(130, .92), (170, .86)], 5, E)
    m = tuyau('jambe_G', [h + [-.006, .058, 0], h + [.008, -.08, .002], k + [.026, .0, .006], an + [.034, .062, .004]], [(0, .084, .100), (.14, .096, .104), (.32, .092, .098), (.46, .094, .098), (.60, .108, .112), (.74, .126, .130, .004), (.80, .142, .148, .006), (.845, .132, .138, .006), (.90, .152, .162, .008), (.94, .144, .152, .008), (.985, .158, .172, .010), (1, .138, .150, .010)], pp, ['bassin', 'cuisse_G', 'jambe_G'], n=28, anneaux=28, sq=2.3, net=.8, dur=.03, lisse_chemin=.5)
    plis3d(m, [(-60, .84, 60, .70, .014, .024), (-50, .93, 70, .82, .012, .022), (120, .80, 220, .72, .013, .024), (120, .92, 230, .86, .012, .022), (-30, .42, 50, .47, .010, .024)]); m.v[:, 0] = np.maximum(m.v[:, 0], .005); m.n = norm_l(m.v, m.f); M += [m, miroite(m)]
    # ── grosses chaussures blanches : bout rond, semelle épaisse à trois traits, ombre lavande vers le talon ──
    F = Pied(s, .365, .098, .030, 16, .28); PQ = 2.5
    def ps(c): c.fond(BLANC); [c.ligne([(-185, t), (185, t)], e) for t, e in ((.10, 5), (.46, 6), (.72, 5))]; c.forme([(-185, .94), (185, .94), (185, 1.1), (-185, 1.1)], ENCRE)
    SM = F.semelle([0, .12, .32, .50, .70, .88, 1], [.84, .88, .88, .92, 1.0, 1.0, .96], [(0, .070), (.3, .062), (.6, .058), (1, .066)], [(0, .004), (.1, 0), (.85, 0), (1, .010)], [(0, .98), (.12, 1.05), (.55, 1.07), (.90, 1.04), (1, .97)], ps, ENCRE, n=30, p=PQ)
    SM.append(F.dessus([.03, .10, .20, .34, .48, .62, .76, .88, .96], [.60, .78, .84, .86, .90, .96, .97, .86, .54], [.075, .110, .128, .124, .108, .092, .074, .050, .018], [(0, .066), (.3, .058), (.6, .054), (1, .062)], lambda c: (c.fond(BLANC), c.forme([(-.1, -.1), (.44, -.1), (.36, .30), (.52, .50), (.36, .70), (.44, 1.1), (-.1, 1.1)], LAV, True), c.trait([(.34, .04), (.56, .16), (.62, .5), (.56, .84), (.34, .96)], 5), c.trait([(.80, .20), (.86, .5), (.80, .80)], 4)), n=18, p=2.2)); M += SM + [reflet(q) for q in SM]
    # ── visage, relevé sur le dessin et remis de face : l'œil plissé, pupille en fente au centre ; l'autre, sous la mèche ──
    U = vers_visage(s, T, D); PU = '#0b0a10'; X = lambda P: [(368 - x, y) for x, y in P[::-1]]
    haut, bas = [(103, 300), (116, 291), (132, 289), (148, 295), (163, 306)], [(103, 302), (113, 314), (128, 320), (145, 319), (163, 308)]; fe = lambda x: [(x, 283), (x + 3.6, 296), (x + 4.4, 305), (x + 3.2, 314), (x, 323), (x - 3.2, 314), (x - 4.4, 305), (x - 3.6, 296)]
    oD = oeil_trace(U, haut, bas, .062, .024, (134, 305), [dict(p=fe(134), col=PU)], sur=[dict(p=[(112, 277), (136, 280), (158, 290), (174, 301)], l=.024, pr=[.2, .9, 1.2, .5])], ph=(.5, 1.1, 1.5, 1.4, .8), pb=(.3, .7, 1, .8, .4), pend=1)
    oG = oeil_trace(U, X(haut), X(bas), .062, .024, (234, 305), [dict(p=fe(234), col=PU)], sur=[dict(p=X([(112, 277), (136, 280), (158, 290), (174, 301)]), l=.024, pr=[.5, 1.2, .9, .2])], ph=(.8, 1.4, 1.5, 1.1, .5), pb=(.4, .8, 1, .7, .3), pend=1)
    V_ = dict(trait=ENCRE, peau=PEAU, oeil=dict(x=.2, y=.62, l=.19, h=.16, blanc='#f6f1eb', trace=oG), oeilD=dict(trace=oD), base=dict(c=0, w=1.), bouche=dict(x=.0, y=.86, l=.11, t=.018, trace=U(fin([(155, 339), (169, 331), (186, 328), (203, 331), (215, 337)], 18)), pr=[.5, 1, 1.1, .9, .4]))
    return s, M, dict(nom='Shoda', visage=V_, chaines=chs, souples=sou, encre=ENCRE)
if __name__ == '__main__': sortie(fabrique, 'shoda')
