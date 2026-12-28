"""Lysia, d'après son dessin : cheveux en bataille, épi en cœur, mèche sur l'œil, étoile dans la pupille, deux nattes immenses à nœuds roses, câble à prise, jupe en éventail, semelles striées."""
from trait import *
import trait as _t
ENCRE = '#1f1630'; CHEV, CHEV2, PEAU, BLANC, GILET, JUPE, PANT, GANT, BLEU, ROSE, CABLE, GUETRE = '#52456f', '#6a5b8d', '#ece2f5', '#dfd5ec', '#3d3455', '#4b4162', '#54487a', '#43355f', '#3e3088', '#d98aac', '#3b3350', '#cdc2e0'
class Libre(list):
    """Attache à poids libres : Libre([os…], f) où f(sommets) rend une colonne de poids par os."""
    def __init__(s, noms, f): super().__init__(noms); s.f = f
if not hasattr(_t, '_poids0'):
    _t._poids0 = _t.poids
    def _p(sk, v, f, noms, *a, **k):
        if not isinstance(noms, Libre): return _t._poids0(sk, v, f, noms, *a, **k)
        W = np.zeros((len(v), len(sk.n))); w = noms.f(np.asarray(v, float)); W[:, [sk.i(n) for n in noms]] = w / w.sum(1, keepdims=True); return W
    _t.poids = _p
def chaine_os(s, nom, pts, pere='tete'):
    l = []; p = pere
    for i in range(len(pts) - 1): o = f'{nom}{i}'; s.os(o, p, pts[i], pts[i + 1]); p = o; l.append(o)
    return l
def le_long(P, u):
    f = spline(P, 300); D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; return np.stack([np.interp(np.asarray(u) * D[-1], D, f[:, i]) for i in range(3)], -1), D[-1]
def natte(nom, P, W, peint, att, pas=.50, devant=(0, 0, 1), n=8, m=6, prof=.80, plume=.8):
    """Tresse : lobes en goutte alternés, bout rond dehors, pointe qui plonge au centre."""
    f, L = le_long(P, np.linspace(0, 1, 200)); T, X, Z = reperes(f, devant); M = []; y = 0.; k = 0; us = np.linspace(0, 1, 200)
    while True:
        u = y / L; w = np.interp(u, np.linspace(0, 1, len(W)), W)
        if u > 1: break
        c, t, x, z = [np.array([np.interp(u, us, q[:, i]) for i in range(3)]) for q in (f, T, X, Z)]; g = 1 if k % 2 else -1; a = nz(x * g * .74 - t * .67); b = z; e = np.cross(a, b); ro = np.stack([e, a, b], 1)
        r = np.array([w * .62, w * .96, w * prof]); de = lambda d: np.stack([.74 + .30 * d[:, 1] - .10 * d[:, 1] ** 2, np.ones(len(d)), .74 + .34 * d[:, 1] - .10 * d[:, 1] ** 2], 1)
        M.append(boule(f'{nom}_l', c + x * g * w * .46, r, peint, att, n=n, m=m, deforme=de, rot=ro, feuille='natte', plume=plume, ao=.98)); y += w * pas; k += 1
    return M
def noeud(nom, o, x, y, z, k, att, col=ROSE, plume=.9):
    """Gros nœud : deux coques évasées, serre-nœud. (o, x, y, z) : repère ; k : demi-largeur."""
    o, x, y, z = V3(o), nz(x), nz(y), nz(z); M = []
    def pc(c):
        c.fond(col); c.degrade(.0, .5, nuance(col, .72), .75, 0.)
        for a in (0, 180, -180): c.trait([(a - 34, .04), (a - 46, .52)], 5, ENCRE, (1, .8, .1)); c.trait([(a + 30, .04), (a + 26, .62)], 5, ENCRE, (1, .8, .1)); c.trait([(a - 4, .06), (a - 8, .40)], 4, ENCRE, (1, .8, .1))
        c.bande(.955, 1.1, nuance(col, .66))
    for g in (1, -1):
        P = [o + x * g * k * .10, o + x * g * k * .55 + y * k * .10, o + x * g * k * 1.05 + y * k * .22]; M.append(tuyau(f'{nom}_c', P, [(0, k * .15, k * .16), (.35, k * .36, k * .30), (.80, k * .56, k * .30), (.95, k * .55, k * .24), (1, k * .42, k * .14)], pc, att, n=12, anneaux=8, devant=z, sq=2.3, net=.5, feuille='coque', plume=plume))
    M.append(tuyau(f'{nom}_s', [o + y * k * .24, o - y * k * .24], [(0, k * .17, k * .24), (.2, k * .22, k * .31), (.8, k * .22, k * .31), (1, k * .17, k * .24)], lambda c: (c.fond(col), c.trait([(-50, .3), (10, .42), (40, .36)], 5, ENCRE), c.trait([(-40, .66), (20, .74)], 4, ENCRE)), att, n=10, anneaux=4, devant=z, sq=3, net=1, feuille='serre', plume=plume)); return M
def plateforme(s, L, l, h, ps, dessous, dx=.014, sq=2.7, n=26, haut=1.02, bas=.90, taille=1.):
    """Semelle droite à flancs nets : ps peint le tour (a autour, t du haut vers le bas), dessous peint la plante."""
    o = s.P['pied_G']; x0, z0 = o[0] + dx, o[2] - L * .30; zc = z0 + L / 2; forme = lambda an: 1 - .10 * np.exp(-((np.cos(np.radians(an)) + .10) / .30) ** 2) + .05 * np.maximum(np.cos(np.radians(an)), 0) ** 2
    M = [tuyau('semelle', [(x0, h, zc), (x0, .0, zc - .004)], [(0, l * .97, L * .490), (.18, l * haut, L * .505), (.85, l * .99, L * .495), (1, l * bas, L * (bas + 1.03) * .24)], ps, ['pied_G', 'orteil_G'], n=n, anneaux=4, sq=sq, net=1, module=lambda u, an: forme(an), dur=.02)]
    q = np.radians(np.linspace(-180, 180, 23)[:-1]); r = (np.abs(np.cos(q)) ** sq + np.abs(np.sin(q)) ** sq) ** (-1 / sq) * forme(np.degrees(q)); ct = np.stack([np.sin(q) * r * l * .84, np.cos(q) * r * L * .445], 1)
    M.append(extrude('patin', ct, .014, .004, ((x0, .001, zc - .004), (1, 0, 0), (0, 0, 1)), dessous, ['pied_G', 'orteil_G'], plume=0, dur=.02)); return M, x0, z0, zc
def chaussures(s, L=.365, l=.094, h=.104, col='#e6ddf1', bleu=BLEU):
    """Plateforme striée, dessus bleu nuit, bout blanc, revers."""
    def ps(c):
        c.fond(col); c.ligne([(-180, .22), (180, .22)], 4); c.ligne([(-180, .88), (180, .88)], 3)
        for i in range(30): a = -180 + i * 12 + 4; c.ligne([(a, .36), (a + 1.5, .80)], 4.4)
    M, x0, z0, zc = plateforme(s, L, l, h, ps, lambda c: (c.fond(col), [c.ligne([(-.1, .10 + i * .115), (1.1, .06 + i * .115)], 5) for i in range(9)]))
    def pd(c):
        c.fond(bleu); c.trait([(.52, .12), (.58, .34), (.58, .66), (.52, .88)], 5); c.trait([(.60, .10), (.67, .34), (.67, .66), (.60, .90)], 3.6)
        for g in (0, 1): y = lambda q: 1 - q if g else q; c.forme([(-.1, y(-.1)), (.13, y(-.1)), (.20, y(.20)), (.10, y(.32)), (-.1, y(.30))], '#2a2166', True, trait=3); c.trait([(.26, y(.02)), (.40, y(.18)), (.46, y(.36))], 3.6)
    for m in chaussure(s, dessus=bleu, langue=col, lacet=col, oeillets=None, L=L, l=l * .98, h=h * 1.02, tige=.185):
        if m.nom in ('semelle', 'lacet', 'langue'): continue
        m.v = np.stack([x0 + (m.v[:, 0] + .010 - x0) * .92, m.v[:, 1], zc + (m.v[:, 2] - zc) * .95], 1)
        if m.nom == 'basket': m.peint = pd
        M.append(m)
    M.append(boule('bout', (x0, h * .98, z0 + L * .80), (l * .85, .083, L * .178), lambda c: (c.fond(col), c.trait([(-70, .40), (-30, .30), (20, .30), (64, .40)], 4)), 'orteil_G', n=16, m=9, deforme=lambda d: np.stack([1 + .10 * np.maximum(-d[:, 2], 0), np.where(d[:, 1] < 0, .4, 1.), np.ones(len(d))], 1)))
    return M + [reflet(m) for m in M]
def fabrique():
    H = 1.60; s = rig(H=H, tete=.345, epaule=.122, hanche=.080, jambe=.455, bras=.215, avant=.20, main=.100, pied=.19, cou=.035); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .166, -.002); R = V3(.182, .168, .170); chs = {}; sou = {}
    def tp(az, el, r=1.): a, e = math.radians(az), math.radians(el); return Hc + R * r * V3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
    # ── tête ──
    tete = boule('tete', Hc, R, PEAU, 'tete', n=32, m=22, deforme=lambda d: np.stack([1 + .03 * np.exp(-((d[:, 1] + .22) / .35) ** 2), np.where(d[:, 1] < 0, .98, 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .046, .044), (1, .054, .048)], PEAU, ['tete', 'cou', 'torse'], n=12, anneaux=4, plume=.5))
    # ── cheveux ──
    def pc(c):
        c.fond(CHEV); c.degrade(.0, .7, CHEV2, .7, 0.)
        for a, e in ((62, 2.2), (118, 2.8)): c.trait([(a, .22), (a + (90 - a) * .3, .6), (90 + (a - 90) * .25, .93)], e, ENCRE, (.1, 1, .1))
        c.trait([(262, .2), (268, .6), (270, .9)], 2.6, ENCRE)
    def pf(c): c.fond(CHEV); c.degrade(.0, .8, CHEV2, .7, 0.); c.trait([(104, .12), (124, .42), (112, .80)], 2.6, ENCRE, (.1, 1, .1)); c.trait([(66, .55), (76, .78), (86, .94)], 2.2, ENCRE, (.1, 1, .1)); c.trait([(262, .2), (270, .9)], 2.6, ENCRE)
    M.append(boule('calotte', Hc + [0, .012, -.010], R * [1.10, 1.10, 1.13], CHEV, 'tete', n=22, m=13, deforme=lambda d: 1 - .19 * ss(.0, .16, d[:, 2] - .26 - .66 * np.maximum(d[:, 1], 0) ** 1.5 + .35 * np.maximum(-d[:, 1], 0))))
    L = lambda nom, P, w, ep=.42, att='tete', n=9, **k: M.append(lame(nom, P, w, ep, ('c', Hc - [0, .02, .02]), pf if nom.startswith('frange') else pc, att, n=n, feuille='frange' if nom.startswith('frange') else 'cheveux', **k))
    # masse ébouriffée : grosses vagues qui bouffent puis rebiquent
    for az, h0, w in ((180, 60, .130), (140, 56, .120), (-140, 56, .120)): L('dos', [tp(az, h0, 1.0), tp(az, 30, 1.30), tp(az, -8, 1.40), tp(az, -42, 1.42), tp(az * 1.02, -58, 1.78)], [.07, w, w * .95, w * .66, 0], .44, n=10)
    for g in (1, -1):
        L('cote', [tp(108 * g, 58, 1.0), tp(106 * g, 30, 1.30), tp(104 * g, -2, 1.38), tp(100 * g, -30, 1.42), tp(110 * g, -40, 1.92)], [.06, .104, .098, .066, 0], .46, n=10)
    for az, e0, e1, e2, r1, w in ((58, 74, 52, 24, 1.40, .100), (104, 76, 56, 30, 1.46, .090), (148, 80, 58, 28, 1.46, .100), (-150, 80, 60, 30, 1.46, .100), (-106, 76, 54, 28, 1.42, .092), (-62, 74, 52, 24, 1.40, .100)):
        L('vague', [tp(az, e0, 1.0), tp(az, e1 + 8, r1 * .93), tp(az, e1 - 8, r1), tp(az, e2, r1 * .98), tp(az, e2 - 12, r1 * 1.10)], [.045, w, w, w * .62, 0], .56, n=9)
    # boucles qui rebiquent : grand crochet et pointes à sa gauche, petit crochet à droite
    a = chaine_os(s, 'ch_crochet', [tp(110, 6, 1.2), tp(108, -2, 1.80), tp(103, -28, 2.00)]); chs['cr'] = a; L('crochet', [tp(110, 16, 1.1), tp(110, 10, 1.60), tp(107, -6, 1.98), tp(103, -28, 2.00), tp(105, -36, 1.70)], [.06, .078, .062, .036, 0], .5, ('chaine', ['tete', *a]), 11)
    a = chaine_os(s, 'ch_pointe', [tp(112, 34, 1.2), tp(106, 22, 1.75), tp(100, 24, 2.34)]); chs['po'] = a; L('pointe', [tp(116, 50, 1.1), tp(111, 34, 1.48), tp(106, 22, 1.80), tp(102, 19, 2.10), tp(98, 25, 2.44)], [.06, .084, .062, .034, 0], .5, ('chaine', ['tete', *a]), 9)
    a = chaine_os(s, 'ch_petit', [tp(-104, 2, 1.2), tp(-104, -10, 1.66), tp(-100, 8, 1.95)]); chs['pe'] = a; L('petit', [tp(-104, 18, 1.1), tp(-106, -4, 1.50), tp(-102, -10, 1.84), tp(-98, 8, 1.92), tp(-100, 16, 1.76)], [.055, .060, .040, .024, 0], .5, ('chaine', ['tete', *a]), 11)
    # frange : grande mèche ronde sur l'œil droit, balayage sur le front, mèches des joues
    L('frange_oeil', [tp(12, 76, 1.05), tp(-12, 56, 1.22), tp(-29, 30, 1.32), tp(-28, 5, 1.33), tp(-28, -20, 1.27), tp(-19, -46, 1.14)], [.050, .088, .106, .100, .066, 0], .40, n=16)
    L('frange_oeil2', [tp(-36, 64, 1.06), tp(-48, 36, 1.24), tp(-55, 8, 1.29), tp(-52, -14, 1.26), tp(-42, -34, 1.19)], [.05, .084, .080, .056, 0], .38, n=11)
    L('frange_front', [tp(-10, 74, 1.06), tp(14, 54, 1.21), tp(34, 38, 1.25), tp(54, 26, 1.24), tp(66, 8, 1.20)], [.05, .074, .066, .040, 0], .38, n=11)
    L('frange_mil', [tp(4, 70, 1.05), tp(2, 44, 1.20), tp(4, 22, 1.17)], [.04, .044, 0], .36, n=7)
    for g in (1, -1): L('joue', [tp(74 * g, 44, 1.05), tp(76 * g, 10, 1.22), tp(76 * g, -20, 1.24), tp(66 * g, -46, 1.20), tp(48 * g, -54, 1.12)], [.050, .066, .060, .040, 0], .42, n=11)
    # épi en cœur
    b = Hc + [0, R[1] * 1.12, -.005]; a = chaine_os(s, 'ch_coeur', [b, b + [0, .075, 0], b + [0, .165, 0]]); chs['co'] = a; sou[a[0]] = dict(raide=190, amorti=8, max=.35)
    for g, bout in ((1, [(.050, .060), (.062, .030)]), (-1, [(-.012, .100), (-.030, .092)])):
        P = [(0, -.03), (.030 * g, .035), (.074 * g, .095), (.076 * g, .150), (.040 * g, .176), (.004 * g, .140)]
        P = [b + [x, y, 0] for x, y in P]; M.append(lame('coeur', P, [.012, .015, .019, .021, .018, .004], .9, (0, 0, 1), pc, ('chaine', ['tete', *a]), n=14, c=7, plume=.9))
    # ── nattes ──
    def pn(c):
        c.fond(CHEV); c.degrade(.0, .55, CHEV2, .9, 0.); c.degrade(.62, 1., '#352b4c', 0., .9)
        for a in (-150, -30, 30, 150): c.trait([(a, .30), (a * .98, .62)], 3.2, ENCRE, (.1, 1, .2))
    for g, S in ((1, 'G'), (-1, 'D')):
        P = [V3(.110 * g, ny + .07, -.140), V3(.205 * g, ny - .05, -.205), V3(.325 * g, 1.03, -.225), V3(.400 * g, .82, -.210), V3(.385 * g, .61, -.180), V3(.340 * g, .42, -.130), V3(.390 * g, .25, -.085)]; N = 7; Q, _ = le_long(P, np.linspace(0, 1, N + 1)); T = nz(Q[-1] - Q[-2]); q = V3(Q[-1] + T * .17); a = chaine_os(s, 'natte' + S, [*Q[:-1], q]); chs['n' + S] = a; sou[a[0]] = dict(raide=95, amorti=6, max=.5, poids=.7); att = ('chaine', ['tete', *a]); M += natte('natte', P, [.050, .066, .076, .078, .072, .060, .044], pn, att); e = Q[-1]
        for k in range(5): d = (k - 2) / 2; X = V3(1, 0, .2 * g); M.append(lame('touffe', [e - T * .01, e + T * .07 + X * d * .034 + [0, 0, .022 * (1 if k % 2 else -1)], e + T * .135 + X * d * .050, e + T * (.20 - .02 * abs(d)) + X * d * .034], [.018, .030, .024, 0], .7, (0, 0, 1 if k % 2 else -1), pc, att, n=7, plume=.8))
        M += noeud('noeud', e + T * .012 + [0, 0, .010], (1, .10 * g, .18 * g), -T, (0, .1, 1), .150, att)
    # ── câble et prise ──
    P = [V3(.01, hy + .035, -.05), V3(-.04, hy + .005, -.18), V3(-.17, hy + .01, -.31), V3(-.40, .84, -.37), V3(-.56, 1.06, -.36), V3(-.60, 1.30, -.33), V3(-.50, 1.46, -.30), V3(-.375, 1.40, -.28)]; Q, _ = le_long(P, np.linspace(0, 1, 8)); d = nz(P[-1] - P[-2]); d = nz(d + [0, -.8, 0]); e = P[-1]; a = chaine_os(s, 'cable', [*Q[:-1], e + d * .12], 'bassin'); chs['ca'] = a; sou[a[0]] = dict(raide=120, amorti=7, max=.5, poids=.15); att = ('chaine', ['bassin', *a])
    M.append(tuyau('cable', P, [(0, .030, .030), (.9, .027, .027), (1, .027, .027)], CABLE, att, n=9, anneaux=30, lisse_chemin=1, brille=.5))
    M.append(tuyau('prise', [e - d * .035, e + d * .062], [(0, .028, .028), (.24, .034, .032), (.34, .056, .038), (.9, .058, .040), (1, .048, .032)], lambda c: (c.fond(CABLE), c.ligne([(-180, .30), (180, .30)], 4, '#6d6288')), att, n=12, anneaux=7, sq=3, net=.8, brille=.5)); x = nz(np.cross(d, (0, 0, 1)))
    for g in (1, -1): M.append(extrude('broche', [(-.014, 0), (.014, 0), (.014, .064), (-.014, .064)], .009, .002, (e + d * .058 + x * g * .026, x, d), lambda c: (c.fond('#d8cfe2'), c.forme([(.5 + .24 * math.cos(q), .26 + .11 * math.sin(q)) for q in np.linspace(0, 6.28, 14)], '#2a2140')), att, brille=.8, plume=.7))
    # ── buste ──
    def pv(c):
        c.fond(GILET); c.forme([(-26, -.02), (26, -.02), (13, .26), (11, 1.02), (-11, 1.02), (-13, .26)], BLANC, trait=4)
        for i in range(5): y = .30 + i * .13; c.ligne([(-15, y), (15, y + .09)], 5, '#2c2440'); c.ligne([(15, y), (-15, y + .09)], 5, '#2c2440')
        for g in (1, -1): c.trait([(g * 15, .26), (g * 34, .10), (g * 50, .02)], 4.4); c.trait([(g * 60, .30), (g * 44, .55), (g * 40, .98)], 4.4); c.trait([(g * 98, .24), (g * 92, .6), (g * 96, 1)], 3.8); c.trait([(g * 78, .60), (g * 46, .74), (g * 18, .96)], 4.2); c.trait([(g * 70, .40), (g * 40, .34)], 3.6)
        for g in (1, -1): c.trait([(g * 140, .10), (g * 150, .5), (g * 160, 1.)], 4.2)
    M.append(tuyau('gilet', [(0, sy + .008, -.012), (0, hy + .085, -.002)], [(0, .056, .054), (.07, .104, .074), (.17, .128, .086), (.38, .126, .094), (.72, .108, .084), (1, .112, .086)], pv, ['bassin', 'colonne', 'torse'], n=26, anneaux=14, sq=2.35, net=.5, dur=.05))
    # col blanc à pointes, ras-de-cou à bouton
    M.append(tuyau('col', [(0, sy + .036, -.012), (0, sy - .012, -.010)], [(0, .070, .064), (.5, .078, .070), (1, .086, .072)], lambda c: (c.fond(BLANC), c.bande(-.1, .12, '#2c2440')), ['cou', 'torse'], n=16, anneaux=3, net=1, dur=.02))
    for g in (1, -1): M.append(extrude('pointe_col', [(.004 * g, .022), (.050 * g, .030), (.066 * g, .002), (.036 * g, -.046), (.008 * g, -.004)], .012, .003, ((0, sy + .006, .072), (1, 0, -.30 * g), (0, 1, -.35)), lambda c: (c.fond(BLANC),), 'torse', plume=.8, feuille='pc%d' % g))
    M.append(tuyau('ras', [(0, ny + .012, -.008), (0, ny - .024, -.010)], [(0, .054, .052), (.2, .057, .055), (.8, .058, .056), (1, .055, .053)], '#2c2440', ['cou', 'torse'], n=14, anneaux=4, net=1, plume=.7))
    M.append(boule('bouton', (0, sy + .012, .078), (.013, .013, .009), ROSE, 'torse', n=10, m=6, plume=.7, brille=.6))
    # ceinture de tissu blanc froissé, sacoche
    M.append(tuyau('ceinture', [(0, hy + .108, -.002), (0, hy + .030, 0)], [(0, .112, .088), (.15, .124, .099), (.5, .127, .102), (.85, .134, .108), (1, .124, .098)], lambda c: (c.fond(BLANC), [c.trait([(q, .30 + .1 * (k % 2)), (q + 38, .52), (q + 80, .44)], 4.2) or c.trait([(q + 30, .72), (q + 62, .82), (q + 92, .74)], 3.6) for k, q in enumerate(range(-175, 120, 58))]), ['bassin', 'colonne'], n=26, anneaux=7, sq=2.35, net=.7))
    M.append(extrude('sacoche', [(-.050, .045), (.044, .052), (.058, .0), (.036, -.062), (-.030, -.068), (-.056, -.018)], .040, .010, ((-.150, hy - .012, .085), (.62, 0, .78), (.08, 1, .10)), lambda c: (c.fond('#5b5077'), c.trait([(.05, .38), (.42, .56), (.92, .34)], 4), c.ligne([(.42, .56), (.40, .72)], 4), c.trait([(.3, .85), (.7, .86)], 3)), 'bassin'))
    # ── jupe en éventail ──
    NP = 13; y0, y1 = hy + .050, .455
    def pj(c):
        c.fond(JUPE); w = 360 / NP
        for i in range(NP):
            a = -180 + i * w; c.forme([(a + w * .5, .02), (a + w * .98, .0), (a + w * 1.02, 1.05), (a + w * .56, 1.05)], '#3f3654'); c.ligne([(a, .0), (a, 1.02)], 5); c.trait([(a + w * .5, .16), (a + w * .52, .6), (a + w * .5, 1.02)], 4., ENCRE, (.1, .7, 1))
    def tri(a): q = ((a + 180) / 360 * NP) % 1; return np.where(q < .5, 1 - 4 * np.abs(q - .25), -1 + 4 * np.abs(q - .75))
    ju = tuyau('jupe', [(0, y0, 0), (0, y1, 0)], [(0, .124, .098), (.08, .142, .118), (.45, .236, .205), (1, .325, .290)], pj, 'bassin', n=NP * 4, anneaux=8, sq=2.1, net=.3, bouts=(True, False), module=lambda u, an: 1 + .085 * u * tri(an))
    an, t = ju.uv[:, 0] * 360 - 180, ju.uv[:, 1]; an = np.where(t < .001, 0, an); ju.v[:, 1] -= (t ** 6) * (.030 * tri(an) + .012 * np.cos(np.radians(an * 3))); ju.n = norm_l(ju.v, ju.f)
    def wj(v):
        t = np.clip((y0 - v[:, 1]) / (y0 - y1), 0, 1); x = np.clip(v[:, 0] / .16, -1, 1); k = ss(.05, 1., t) * .74; g = .5 + .5 * np.sign(x) * np.abs(x) ** .8; return np.stack([1 - k, k * g, k * (1 - g)], 1) + 1e-6
    ju.att = Libre(['bassin', 'cuisse_G', 'cuisse_D'], wj); M.append(ju)
    # ── manches et épaulettes ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; P = [a - d * .035 + [0, .002, 0], a, b, w + d * .010]
    def pm(c):
        c.fond(BLANC)
        for A in (4, 176): c.trait([(A - 34, .30), (A + 4, .38), (A - 14, .52)], 4.6, plein=(.15, 1, .15), lisse=False); c.trait([(A + 40, .44), (A + 14, .66)], 4.4); c.trait([(A - 34, .62), (A - 6, .70), (A - 26, .88)], 4.6, plein=(.15, 1, .15), lisse=False); c.trait([(A + 34, .74), (A + 26, .90)], 4)
        c.trait([(82, .24), (90, .40), (80, .54)], 4.2, lisse=False); c.trait([(-92, .5), (-84, .66), (-96, .80)], 4.2, lisse=False)
    m = tuyau('manche_G', P, [(0, .040, .042), (.10, .054, .055), (.30, .056, .056), (.46, .050, .051), (.56, .058, .058), (.78, .072, .074), (1, .084, .088)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=16, net=.6, dur=.022); M += [m, reflet(m)]
    def pr(c):
        c.fond(BLANC); c.ligne([(-180, .10), (180, .10)], 4); c.ligne([(-180, .86), (180, .86)], 6, '#2c2440'); c.bande(.975, 1.1, '#2c2440')
        for A in (62, -118): c.forme([(A, .74), (A - 13, .46), (A - 11, .32), (A - 4, .30), (A, .40), (A + 4, .30), (A + 11, .32), (A + 13, .46)], '#2c2440', True)
    m = tuyau('revers_G', [w - d * .045, w + d * .040], [(0, .080, .084), (.06, .089, .093), (.93, .100, .104), (1, .088, .092)], pr, 'avant_G', n=18, anneaux=5, net=1); M += [m, reflet(m)]
    NZ = 7; m = tuyau('epaulette_G', [a - d * .062 + [0, .012, 0], a - d * .01 + [0, .004, 0], a + d * .100], [(0, .034, .040), (.16, .060, .064), (.45, .072, .074), (1, .080, .082)], lambda c: (c.fond(GILET), c.trait([(80, .1), (92, .45), (84, .9)], 4.2), c.trait([(-20, .3), (4, .52), (0, .8)], 4), c.trait([(170, .3), (150, .6)], 4)), ['torse', 'epaule_G', 'bras_G'], n=NZ * 4, anneaux=8, net=.4, bouts=(True, False), dur=.022); q = m.uv[:, 0] * NZ % 1; m.v += d * ((m.uv[:, 1] ** 5) * (.022 - .060 * np.abs(q - .5)))[:, None]; m.n = norm_l(m.v, m.f); M += [m, reflet(m)]
    M += mains(s, GANT, ep=1.12, griffe=.40, tris=2300)
    # ── jambes ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    m = tuyau('jambe_G', [h + [-.004, .050, 0], h + [.004, -.05, .002], k + [.010, 0, .004], an + [.010, .200, .002]], [(0, .070, .090), (.2, .080, .092), (.6, .072, .080), (.8, .070, .076), (1, .064, .070)], lambda c: (c.fond(PANT), c.trait([(-40, .58), (0, .62), (38, .57)], 4), c.trait([(130, .6), (170, .56)], 4), c.trait([(70, .3), (84, .5), (80, .8)], 4)), ['bassin', 'cuisse_G', 'jambe_G'], n=16, anneaux=12, sq=2.2, net=.5, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .006); M += [m, reflet(m)]
    M.append(tuyau('hanches', [(0, hy + .066, 0), (0, hy - .055, 0)], [(0, .100, .080), (.5, .108, .086), (1, .06, .06)], PANT, 'bassin', n=18, anneaux=5, sq=2.3, net=.6, plume=0))
    # guêtres : tissu ample qui tombe en cloche sur la chaussure
    def pg(c):
        c.fond(GUETRE); c.degrade(.0, .35, '#a99cc6', .55, 0.); c.ligne([(-180, .05), (180, .05)], 3.6)
        c.trait([(-52, .14), (-34, .18)], 4.6); c.trait([(-28, .17), (8, .25), (-26, .60)], 5.2, plein=(.2, 1, .15), lisse=False); c.trait([(48, .14), (22, .46)], 5); c.trait([(-34, .40), (-30, .52), (-34, .64)], 4.4); c.trait([(100, .16), (84, .40), (96, .60)], 4.8); c.trait([(60, .62), (72, .84)], 4); c.trait([(150, .24), (176, .44), (160, .62)], 4.8); c.trait([(-150, .30), (-120, .52), (-134, .74)], 4.8); c.trait([(-92, .60), (-80, .84)], 4.2)
    NG = 8; m = tuyau('guetre_G', [k + [.012, -.030, .0], an + [.024, .080, .014]], [(0, .072, .078), (.05, .080, .086), (.30, .090, .096), (.62, .106, .116), (1, .138, .150)], pg, ['jambe_G', 'cuisse_G'], n=NG * 3, anneaux=11, sq=2.2, net=.1, bouts=(True, False), dur=.02, module=lambda u, a: 1 + .05 * u * np.cos(np.radians(a * NG / 2 * 2)))
    m.att = 'jambe_G'; q = np.radians(m.uv[:, 0] * 360 - 180); m.v[:, 1] += (m.uv[:, 1] ** 4) * (.016 * np.cos(q * 5 + 1) + .012 * np.cos(q * 8) + .055 * np.maximum(np.cos(q), 0) ** 2); m.v[:, 0] = np.maximum(m.v[:, 0], .005); m.n = norm_l(m.v, m.f); M += [m, reflet(m)]
    M += chaussures(s)
    q = lambda P: [(.5 + .205 + x * .165, .530 + y * .155) for x, y in P]; k = dict(f='poly', col=ENCRE, m=0)
    MQ = [dict(k, p=q(P)) for P in ([(-1.02, .10), (-.62, .52), (-.80, 1.02), (-.98, .66), (-1.12, .98), (-1.20, .34)], [(.10, .66), (.62, .50), (.52, 1.16), (.36, .80), (.12, .92)], [(.86, -.40), (1.50, -.72), (1.22, -.22), (1.62, .30), (1.12, .18), (.80, .42)], [(-1.0, .22), (-.74, -.50), (-.96, -.62), (-.40, -.96), (.30, -1.22), (.94, -1.10), (1.44, -.78), (1.0, -.12), (.40, -.60), (-.30, -.62), (-.80, .10)])]
    V_ = dict(trait=ENCRE, peau=PEAU, marques=MQ, oeil=dict(x=.205, y=.530, l=.165, h=.155, iris='#1f1630', pupille='#ffffff', forme='etoile', rx=.50, ry=.80, repos=.78, queue=-.10, iy=.02, vers=.08, t=.020, pli=0), oeilD=dict(non=1), base=dict(c=1.25, w=1.3), bouche=dict(x=.06, y=.800, l=.140, t=.018))
    return s, M, dict(nom='Lysia', visage=V_, chaines=list(chs.values()), souples=sou, encre=ENCRE)
