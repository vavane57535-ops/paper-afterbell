"""∆iden, d'après sa fiche : chapka noire à fourrure gris bleu marquée d'un triangle, larges yeux blancs fendus, larmes noires peintes, foulard brun, gilet et manteau noirs,
cheveux bleu nuit jusqu'aux cuisses en pointes déchirées, pantalon large, énormes bottes fourrées, long fusil dans le dos, hache tactique au manche bandé.
Fabrique : python tapes/outils/perso/aiden.py [sortie.glb]"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils')); sys.path.append(ICI)
from ski import *
from outils_quatre import sortie
ENCRE = '#100d14'; PEAU, OMBRE, NOIR, NOIR2, GRIS, CHEV, CHEV2, FOUR, FOUR2, FOUL, FOUL2, PANT, PANT2, SOUL, BANDE, FER, LAME = '#d8b6b6', '#5a3f44', '#2b2a2f', '#1d1c21', '#45434a', '#1e1c2f', '#36344e', '#76809a', '#535b72', '#4a3634', '#332524', '#3b3a40', '#26252a', '#232228', '#9b979c', '#4b4a55', '#e2e2ea'
def fabrique():
    s = rig(H=1.76, tete=.300, epaule=.126, hanche=.080, jambe=.520, bras=.262, avant=.240, main=.080, pied=.25, cou=.04); M = []; hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .148, -.004); R = V3(.158, .150, .152); k_ = .90; tp = sur(Hc, R); chs = []; sou = {}; d = s.d
    def chaine(nom, P, k, pere='tete', **o): a = chaine_os(s, nom, coupe_os(P, k), pere); chs.append(a); sou[a[0]] = dict(raide=60, amorti=6, max=.7, poids=2.) | o; return ('chaine', [pere, *a])
    M.append(boule_tete(s, Hc, R, PEAU, menton=.06, n=24, m=16)); M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .05, .048), (1, .056, .05)], PEAU, ['tete', 'cou', 'torse'], n=10, anneaux=4, plume=.5))
    # ── cheveux
    def ph(c): c.fond(CHEV); c.degrade(.0, .18, '#121020', .8, 0.); c.degrade(.6, 1., CHEV2, 0., .5); [c.trait([(a, .10), (a + (90 - a) * .25, .55), (90 + (a - 90) * .25, .95)], e, ENCRE, (.2, 1, .1)) for a, e in ((50, 4.), (90, 5.4), (132, 3.6))]
    M.append(calotte(Hc, R, CHEV, k=1.07))
    def me(nom, P, w, ep=.42, k=0, n=10, fin=('c', Hc - V3(0, .08, .02)), **o): M.append(lame(nom, P, w, ep, fin, ph, chaine(nom, P[1:], k, **o) if k else 'tete', n=n, feuille='cheveux'))
    me('fr0', [tp(-2, 62, 1.05), tp(-6, 40, 1.17), tp(-16, 24, 1.17), tp(-26, 14, 1.13)], [.040, .052, .034, 0], .34); me('fr1', [tp(26, 60, 1.05), tp(30, 40, 1.17), tp(38, 26, 1.18), tp(44, 12, 1.14)], [.040, .048, .034, 0], .34); me('fr2', [tp(-36, 58, 1.05), tp(-46, 36, 1.17), tp(-54, 14, 1.17), tp(-52, -10, 1.13)], [.036, .044, .034, 0], .34); me('fr3', [tp(56, 56, 1.05), tp(62, 30, 1.15), tp(64, 4, 1.17), tp(58, -20, 1.14)], [.036, .044, .034, 0], .34)
    for g, S in ((1, 'G'), (-1, 'D')):
        me('av' + S, [tp(82 * g, 14, 1.06), tp(82 * g, -20, 1.18), Hc + V3(.215 * g, -.26, .055), Hc + V3(.255 * g, -.48, .070), Hc + V3(.225 * g, -.66, .080), Hc + V3(.315 * g, -.82, .090)], [.045, .072, .086, .090, .070, 0], .42, 4, 13)
        me('co' + S, [tp(116 * g, 10, 1.05), tp(118 * g, -26, 1.18), Hc + V3(.240 * g, -.32, -.09), Hc + V3(.300 * g, -.58, -.12), Hc + V3(.270 * g, -.80, -.13), Hc + V3(.390 * g, -.98, -.12)], [.05, .086, .108, .112, .086, 0], .42, 4, 13)
        me('do' + S, [tp(158 * g, 0, 1.04), tp(156 * g, -30, 1.20), Hc + V3(.10 * g, -.34, -.195), Hc + V3(.140 * g, -.62, -.24), Hc + V3(.110 * g, -.88, -.25), Hc + V3(.19 * g, -1.10, -.24)], [.06, .098, .112, .114, .086, 0], .40, 4, 13, fin=(0, 0, -1))
        me('ep' + S, [Hc + V3(.20 * g, -.36, -.06), Hc + V3(.30 * g, -.44, -.07), Hc + V3(.40 * g, -.55, -.08)], [.05, .055, 0], .4, 0, 7)
    # ── chapka
    def pf(c): c.fond(FOUR); c.degrade(.45, 1., FOUR2, 0., .9); c.trait([(60, .15), (78, .5), (88, .9)], 3.4); c.trait([(124, .25), (108, .6)], 3.)
    def pcu(c): c.fond(NOIR); c.degrade(.0, .55, GRIS, .7, 0.); [c.trait([(a, .0), (a, .3), (a, .7)], 4.4, plein=(.4, 1, .6)) for a in (0, 90, 180, -90)]
    M.append(boule('chapka', Hc + V3(0, .080, -.018), (.200, .172, .198), pcu, 'tete', n=22, m=11, deforme=lambda q: np.stack([np.ones(len(q)), np.where(q[:, 1] > 0, 1 - .22 * q[:, 1] ** 4, .5), np.ones(len(q))], 1), plume=1.1))
    def triangle(c):
        c.fond(FOUR); c.degrade(.5, 1., FOUR2, 0., .8); a, b, e = (.5, .16), (.37, .80), (.63, .80)
        c.ligne([a, b], 5); c.ligne([b, e], 5); c.ligne([e, a], 5); c.ligne([(.5, .16), (.5, .80)], 3.4); c.ligne([(.37, .80), (.565, .48)], 3.4); c.ligne([(.63, .80), (.435, .48)], 3.4); c.ligne([(.5 + .055 * math.sin(z), .60 + .17 * math.cos(z)) for z in np.linspace(0, 6.3, 15)], 4)
        for x in (.08, .17, .84, .92): c.trait([(x, .3), (x + .01, .6), (x - .01, .85)], 4)
    A = np.linspace(-62, 62, 11); G = np.array([[tp(a, 22 + 40 * (1 - t) * (1 - .20 * abs(a) / 62), 1.30 + .14 * (1 - t)) for a in A] for t in np.linspace(0, 1, 5)]); M.append(nappe('visiere', G, .030, triangle, 'tete', envers=True, dur=.02))
    al = np.linspace(-58, 58, 9); touffes(M, 'fourrure', [tp(a, 57 - 9 * abs(a) / 58, 1.42) for a in al], [nz(tp(a, 20) - Hc) for a in al], (.050, .038), .034, pf, 'tete', lambda i: V3(math.sin(math.radians(al[i])) * .75, 1, .15), ouvre=.16)
    al2 = np.linspace(-56, 56, 8); touffes(M, 'fourrure', [tp(a, 28, 1.33) for a in al2], [nz(tp(a, 10) - Hc) for a in al2], (.034, .046), .030, pf, 'tete', lambda i: V3(math.sin(math.radians(al2[i])) * .5, -1, .1), ouvre=.2)
    A = np.linspace(62, 298, 23); G = np.array([[tp(a, 34 - 26 * t - (9 * t ** 3 if i % 2 else 0), 1.25 + .07 * t) for i, a in enumerate(A)] for t in np.linspace(0, 1, 4)]); M.append(nappe('tour', G, .024, lambda c: (c.fond(FOUR), c.degrade(.4, 1., FOUR2, 0., .85), *[c.trait([((i * 2 + 1) / 22, .35), ((i * 2 + 1.2) / 22, .7), ((i * 2 + 1) / 22, .98)], 3.6) for i in range(11)]), 'tete', envers=True, dur=.02))
    for g, S in ((1, 'G'), (-1, 'D')):  # rabats qui s'évasent, attache de métal au bout
        C = [tp(90 * g, 24, 1.24), tp(88 * g, 0, 1.36), Hc + V3(.265 * g, -.09, .030), Hc + V3(.325 * g, -.200, .045)]; at = chaine('rabat' + S, C, 2, raide=120, amorti=9, max=.4, poids=1.); P, _ = le_long(C, np.linspace(0, 1, 7)); w = np.array([.080, .088, .092, .092, .084, .064, .030]); G = np.array([[P[i] + V3(-.012 * abs(u) ** 2 * g, 0, u * w[i]) for u in (-1, -.5, 0, .5, 1)] for i in range(7)])
        M.append(nappe('rabat', G + V3(.018 * g, 0, 0), .020, lambda c: (c.fond(NOIR), c.degrade(.5, 1., NOIR2, 0., .8), c.trait([(.4, .2), (.5, .45), (.46, .7)], 4)), at, envers=g < 0, dur=.02)); M.append(nappe('rabatf', G + V3(-.006 * g, 0, 0), .020, lambda c: (c.fond(FOUR2), c.degrade(.5, 1., '#3c4356', 0., .7), *[c.trait([(x, y), (x + (.5 - x) * .28, y - .035)], 3.2) for y in (.2, .38, .56, .74) for x in (.05, .95)]), at, envers=g < 0, dur=.02)); e = C[-1]; M.append(boule('attache', e + V3(.004 * g, -.030, 0), (.020, .034, .024), LAME, at, n=8, m=6, plume=.8, brille=.8))
    # ── manteau, gilet, foulard
    def pm(c):
        c.fond(NOIR); c.degrade(.55, 1., NOIR2, 0., .7); c.ligne([(-3, .46), (-6, 1.0)], 6, GRIS); c.ligne([(4, .46), (12, 1.0)], 4.6)
        for g in (1, -1): c.forme([(g * 30, .64), (g * 62, .62), (g * 66, .78), (g * 34, .80)], GRIS, trait=4.4); c.trait([(g * 84, .55), (g * 80, .75), (g * 88, .98)], 5); c.trait([(g * 118, .56), (g * 122, .8), (g * 116, .97)], 5)
        c.trait([(180, .52), (178, .8), (180, 1.)], 5.4); c.trait([(-180, .52), (-178, .8), (-180, 1.)], 5.4)
    M.append(robe('manteau', [(sy + .012, .060, .056), (sy - .02, .112, .082), (sy - .08, .140, .096), (hy + .26, .134, .104), (hy + .12, .124, .102), (hy + .02, .150, .126), (hy - .14, .196, .170), (hy - .30, .236, .206)], pm, buste(s, hy - .30), n=24, anneaux=14, dur=.05))
    def pg(c):
        c.fond(NOIR2); [c.forme([(a, t), (a + 26, t), (a + 26, t + .24), (a, t + .24)], NOIR, trait=4.6) for a in (-54, -27, 1, 28) for t in (.34, .62)]; c.ligne([(-180, .28), (180, .28)], 4, GRIS); [c.forme([(g * 50, -.1), (g * 66, -.1), (g * 62, .3), (g * 46, .3)], GRIS, trait=4) for g in (1, -1)]
    M.append(robe('gilet', [(sy - .015, .122, .100), (sy - .05, .152, .118), (hy + .28, .152, .124), (hy + .15, .142, .118), (hy + .135, .130, .110)], pg, ['torse', 'colonne'], anneaux=6, net=.8, bouts=(False, False)))
    def pe(c): c.fond(FOUL); c.degrade(.4, 1., FOUL2, 0., .6); [c.trait([(a, t0), (a + 14, (t0 + t1) / 2), (a, t1)], 4.2) for a, t0, t1 in ((20, .04, .16), (-30, .10, .24), (40, .42, .54), (-10, .50, .62), (30, .60, .70), (-30, .84, .95))]
    for i, (y, r, e, h, pl) in enumerate(((sy + .020, .104, .036, .034, .034), (sy - .018, .136, .040, .042, .055))): P = [(math.sin(a) * r * 1.08, y + .016 * (1 - math.cos(a)) - pl * max(0, math.cos(a)) ** 2 + (.012 * math.sin(a) if i else -.008 * math.sin(a)), math.cos(a) * r - .012) for a in np.radians(np.linspace(20, 380, 22))]; M.append(tuyau(f'foulard{i}', P, [(0, e, h), (.5, e * 1.12, h * 1.1), (1, e, h)], pe, ['cou', 'torse'], n=10, anneaux=22, devant=(0, 1, 0), lisse_chemin=1, dur=.02))
    # ── manches, gants, avant-bras bandé à droite
    def pb(c): c.fond(NOIR); c.degrade(.6, 1., NOIR2, 0., .6); plis_bras(c, 4.6)
    M += manches(s, [(0, .05, .052), (.12, .060, .062), (.42, .058, .060), (.50, .052, .054), (.58, .062, .062), (.86, .062, .062), (1, .056, .056)], pb, n=14, anneaux=13); w = s.P['main_D']; dd = d * V3(-1, 1, 1); M.append(tuyau('bandage', [w - dd * .17, w - dd * .01], [(0, .066, .066), (.5, .067, .067), (1, .060, .060)], lambda c: (c.fond(BANDE), [c.trait([(-180, t), (0, t + .05), (180, t)], 4) for t in (.1, .26, .42, .58, .74, .9)]), 'avant_D', n=12, anneaux=5, plume=1.)); M += mains_s(s, NOIR2, ep=1.40, tris=1600)
    # ── pantalon large, bottes énormes
    def pp(c): c.fond(PANT); c.degrade(.55, 1., PANT2, 0., .7); plis_jambe(c, 5)
    M += jambes(s, [(0, .082, .098), (.3, .084, .094), (.55, .080, .088), (.85, .086, .094), (1, .084, .090)], pp, bas=.22, n=12, anneaux=9)
    for m in allege(chaussure(s, semelle='#121116', dessus=SOUL, langue=PANT, lacet=GRIS, oeillets=None, L=.375, l=.092, h=.080, tige=.18)): M += [m, reflet(m)]
    q = s.P['pied_G']; X = V3(q[0] + .006, 0, q[2]); m = tuyau('tige_G', [X + V3(0, .33, .004), X + V3(0, .12, .0)], [(0, .096, .100), (.5, .088, .094), (1, .084, .094)], lambda c: (c.fond(SOUL), [c.ligne([(-34, t), (34, t)], 7, GRIS) for t in (.35, .55, .75)]), 'jambe_G', n=14, anneaux=6, bouts=(True, False)); M += [m, miroite(m)]
    m = fourrure('fourrure_botte_G', [X + V3(0, .385, .004), X + V3(0, .265, .004)], [(0, .088, .092), (.22, .116, .120), (1, .130, .134)], GRIS, 'jambe_G', 10, .055, .014, NOIR); M += [m, miroite(m)]
    # ── long fusil dans le dos
    a, b = V3(.33, .56, -.250), V3(-.30, 1.72, -.225); T = nz(b - a); Y = nz(np.cross((0, 0, 1), T)); s.os('fusil', 'torse', a + T * .45, a + T * .9); L = np.linalg.norm(b - a); O = lambda x, y=0., z=0.: a + T * x + Y * y + V3(0, 0, z)
    M.append(tuyau('canon', [O(0, .006), O(L * .62, .006)], [(0, .024, .024), (.14, .024, .024), (.145, .014, .014), (1, .016, .016)], FER, 'fusil', n=8, anneaux=8, net=1, brille=.8, plume=.8)); [M.append(boule('event', O(.03 + i * .03, .006, .0), (.026, .010, .026), NOIR2, 'fusil', n=6, m=4, plume=.6)) for i in range(4)]
    M.append(extrude('corps_fusil', [(L * .56, .040), (L * .56, -.036), (L * .74, -.044), (L * .75, -.120), (L * .79, -.120), (L * .80, -.036), (L * .92, -.040), (L * .93, -.100), (L * 1.02, -.110), (L * 1.02, .034)], .054, .011, (O(0), T, Y), lambda c: (c.fond(FER), c.forme([(.86, .5), (.96, .5), (.96, .7), (.86, .7)], NOIR2, trait=3), c.ligne([(.1, .62), (.8, .62)], 4), c.ligne([(.3, .7), (.3, 1.)], 4)), 'fusil', plume=1.1, brille=.6)); M.append(tuyau('lunette', [O(L * .60, .078), O(L * .86, .078)], [(0, .032, .032), (.2, .024, .024), (.7, .022, .022), (1, .030, .030)], NOIR2, 'fusil', n=9, anneaux=6, net=1, brille=.9, plume=.8)); M.append(extrude('monture', [(L * .68, .074), (L * .68, .034), (L * .78, .034), (L * .78, .074)], .022, .005, (O(0), T, Y), FER, 'fusil', plume=.7))
    for z_ in (.022, -.022): M.append(tuyau('bipied', [O(L * .50, -.016, z_), O(L * .26, -.055, z_ * 1.6)], [(0, .008, .008), (1, .007, .007)], FER, 'fusil', n=5, anneaux=3, plume=.6))
    # ── hache tactique
    gp = s.P['main_D'] + dd * s.main * .92 + V3(.012, -.015, 0); A = nz(V3(-.04, -.20, 1)); s.os('hache', 'main_D', gp, gp + A * .4); dR = nz(dd - A * (dd @ A)); p0, p1 = gp - A * .30, gp + A * .62
    M.append(tuyau('manche', [p0, p1], [(0, .017, .015), (.05, .024, .019), (.30, .023, .018), (.31, .018, .015), (.9, .018, .015), (1, .021, .017)], lambda c: (c.fond(BANDE), c.bande(-.1, .30, NOIR2), [c.trait([(-180, t), (0, t + .03), (180, t)], 4) for t in np.arange(.34, .98, .05)]), 'hache', n=9, anneaux=12, net=1, plume=1.))
    M.append(extrude('tete_hache', [(-.055, -.040), (.030, -.075), (.075, -.190), (.115, -.215), (.170, -.060), (.150, .060), (.080, .035), (.020, .040), (-.030, .050), (-.120, .020), (-.245, -.120), (-.130, -.050)], .040, .015, (p1 - A * .02, dR, A), lambda c: (c.fond(FER), c.forme([(.86, -.1), (1.1, .0), (1.1, 1.1), (.90, 1.1), (.92, .6)], LAME, True), c.forme([(-.1, -.1), (.12, .3), (.05, .8), (-.1, .9)], LAME, True), c.trait([(.35, .55), (.6, .5)], 5)), 'hache', plume=1.2, brille=.9))
    larme = lambda x, y0, y1, l: dict(f='poly', p=[[.5 + x - l, y0], [.5 + x + l, y0], [.5 + x + l * .25, y1]], col='#0f0c12', m=1)
    V_ = dict(trait=ENCRE, peau=PEAU, oeil=dict(x=.190, y=.470, l=.180, h=.165, iris='#f4f2f4', pupille='#141118', blanc='#f4f2f4', forme='fente', rx=.045, ry=1.0, repos=.50, queue=.05, inc=.05, vers=0, cerne=0, t=.014, pli=0, ombre=0), base=dict(c=0, w=1.), bouche=dict(y=.86, l=.052, t=.011),
        marques=[dict(f='poly', p=[[.14, .30], [.86, .30], [.80, .62], [.56, .60], [.54, .66], [.46, .66], [.44, .60], [.20, .62]], col=OMBRE)] + [larme(x, .50, y1, l) for x, y1, l in ((.110, .84, .012), (.145, .93, .014), (.180, .97, .014), (.215, .95, .014), (.250, .90, .013), (.280, .80, .012))])
    return s, M, dict(nom='Aiden', visage=V_, chaines=chs, souples=sou, encre=ENCRE, taille=1.76)
if __name__ == '__main__': sortie(fabrique, 'aiden')
