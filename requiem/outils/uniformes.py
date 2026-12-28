"""Garde-robe de l'école : tête, cheveux, uniformes, chaussures et accessoires partagés par les élèves et les adultes de la Paper School."""
from trait import *
from patrons import nappe, corde, crane, cercle
from lysia import Libre, natte, noeud, le_long
ENCRE = '#1b1424'
def P2(*a): return a  # point polaire autour de la tête : (azimut, élévation, rayon)
def loft(nom, st, x0, z0, L, l, peint, att, sq=3., n=14, **k):
    """Volume le long du pied : st = [(z, demi-largeur, y bas, y haut)], z de 0 (talon) à 1 (pointe). Dessin : a = z, t = tour (0 et 1 dessous, .5 dessus)."""
    st = np.array(st, float); r = np.radians(np.linspace(-180, 180, n + 1)); c, sn = np.cos(r), np.sin(r); q = (np.abs(c) ** sq + np.abs(sn) ** sq) ** (-1 / sq); vs, us, f, m = [], [], [], n + 1
    for z, w, a, b in st: vs.append(np.stack([x0 + sn * q * w * l, a + (c * q + 1) / 2 * (b - a), np.full(m, z0 + z * L)], 1)); us.append(np.stack([np.full(m, z), (r / np.pi + 1) / 2], 1))
    v, uv = np.concatenate(vs), np.concatenate(us)
    for i in range(len(st) - 1):
        for j in range(n): f += [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1)]
    for i in (0, len(st) - 1): k0 = len(v); v = np.vstack([v, v[i * m:i * m + n].mean(0)]); uv = np.vstack([uv, [st[i][0], .5]]); f += [(k0, i * m + j, i * m + j + 1)[::1 if i == 0 else -1] for j in range(n)]
    return oriente(Morceau(nom, v, f, None, uv, (L, 2 * l + .2), peint, att, a=(0, 1), **{'dur': .02, **k}))
def pcheveux(col, bout=None, enc=ENCRE, racine=None, traits=2, ep=3.4, t=.45):
    """Mèche à l'encre : aplat, bout nuancé, quelques traits décidés."""
    def f(c):
        c.fond(col)
        if racine: c.degrade(.0, .5, racine, .9, 0.)
        if bout: c.degrade(t, 1., bout, 0., 1.)
        for a, e in ((58, ep), (124, ep * 1.15), (92, ep * .8))[:traits]: c.trait([(a, .12), (a + (90 - a) * .25, .55), (90 + (a - 90) * .3, .93)], e, enc, (.05, 1, .1))
        c.trait([(268, .15), (270, .9)], ep, enc)
    return f
def plis_manche(c, enc=ENCRE, e=4.2, coude=.5):
    for A in (0, 176): c.trait([(A - 48, coude), (A - 8, coude - .045), (A + 26, coude), (A + 56, coude - .025)], e, enc, (.1, 1, .8, .1)); c.trait([(A + 18, coude + .06), (A + 46, coude + .08)], e * .8, enc)
    c.trait([(-20, .80), (18, .84), (50, .80)], e, enc); c.trait([(130, .74), (160, .79), (178, .77)], e, enc); c.trait([(72, .15), (88, .24), (84, .34)], e * .85, enc)
def plis_jambe(c, enc=ENCRE, e=4.4):
    c.trait([(-52, .10), (-20, .16), (16, .14)], e, enc); c.trait([(-58, .20), (-28, .24)], e * .85, enc); c.trait([(-32, .46), (4, .51), (38, .47)], e, enc); c.trait([(-14, .56), (16, .59)], e * .8, enc); c.trait([(-40, .92), (-8, .86), (18, .90)], e, enc); c.trait([(150, .16), (178, .22)], e, enc); c.trait([(-178, .22), (-140, .12)], e, enc); c.trait([(140, .52), (178, .48)], e, enc); c.trait([(-178, .85), (-146, .90)], e, enc)
class Perso:
    """Établi : squelette, liste des morceaux, chaînes souples, repère polaire de la tête."""
    def __init__(p, H, tete=.345, R=(.180, .166, .168), encre=ENCRE, z=-.002, hc=.98, **r):
        p.s = s = rig(H=H, tete=tete, **r); p.e, p.R = encre, V3(*R); p.Hc = V3(0, s.ny + R[1] * hc, z); p.tp = crane(p.Hc, p.R); p.M, p.ch, p.so = [], [], {}; p.ny, p.hy, p.sy, p.d = s.ny, s.hy, s.sy, s.d
    def plus(p, *L, sym=False):
        for m in L:
            for x in (m if isinstance(m, list) else [m]): p.M += [x, reflet(x)] if sym else [x]
        return L[0]
    def pt(p, q, g=1): v = p.tp(*q) if isinstance(q, tuple) else V3(q); return v * [g, 1, 1]
    def chaine(p, nom, pts, n, pere='tete', **reg):
        """n os le long des points ; reg : raide, amorti, max, poids."""
        C, _ = le_long(np.array(pts, float), np.linspace(0, 1, n + 1)); l = []; q = pere
        for i in range(n): p.s.os(f'{nom}{i}', q, C[i], C[i + 1]); q = f'{nom}{i}'; l.append(q)
        p.ch.append(l); p.so[l[0]] = {**dict(raide=110, amorti=7.5, max=.5, poids=.6), **reg}; return l
    def tete(p, peau, joue=.03, menton=.97, envergure=2.3, n=28, m=17, cou=(.050, .056), **k):
        t = boule('tete', p.Hc, p.R, peau, 'tete', n=n, m=m, deforme=lambda d: np.stack([1 + joue * np.exp(-((d[:, 1] + .25) / .35) ** 2), np.where(d[:, 1] < 0, menton, 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1), **k); t.face = (envergure, p.Hc[1] + p.R[1], p.R[1] * 2); p.plus(t)
        if cou: p.plus(tuyau('cou', [(0, p.ny + .05, -.01), (0, p.sy - .06, -.012)], [(0, cou[0], cou[0] * .96), (1, cou[1], cou[1] * .92)], peau, ['tete', 'cou', 'torse'], n=12, anneaux=4, plume=.5))
        return t
    def calotte(p, col, k=(1.08, 1.09, 1.10), haut=.62, bas=.30, dy=.008, n=20, m=12, **q): return p.plus(boule('calotte', p.Hc + [0, dy, -.008], p.R * k, col, 'tete', n=n, m=m, deforme=lambda d: 1 - .19 * ss(.0, .16, d[:, 2] - bas - haut * np.maximum(d[:, 1], 0) ** 1.4 + .35 * np.maximum(-d[:, 1], 0)), **q))
    def meche(p, nom, P, w, ep=.42, peint=None, os=0, i0=1, n=10, c=8, sym=False, pere='tete', suit=None, dehors=None, feuille=None, taille=(.12, .24), **k):
        """Mèche massive ; os : nombre d'os souples (0 : rigide), à partir du point i0 ; suit='torse' : la partie souple suit le dos et non la tête (cheveux très longs). Réglages de souplesse : raide, amorti, max, poids."""
        reg = {q: k.pop(q) for q in ('raide', 'amorti', 'max', 'poids') if q in k}; r = None
        for g in ((1, -1) if sym else (1,)):
            Q = [p.pt(q, g) for q in P]; S = ('G' if g > 0 else 'D') if sym else ''; att = pere
            if os: att = ('chaine', [pere, *p.chaine(f'm_{nom}{S}', Q[i0:], os, suit or pere, **reg)])
            D = ('c', p.Hc - [0, .02, .02]) if dehors is None else (dehors if isinstance(dehors, tuple) and dehors[0] == 'c' else V3(dehors) * [g, 1, 1]); r = lame(nom + S, Q, w, ep, D, peint or p.cheveux, att, n=n, c=c, feuille=feuille or 'cheveux', **k); r.taille = taille; p.M.append(r)
        return r
    def buste(p, nom, peint, larg=1., prof=1., y0=.012, y1=.070, cles=None, att=('bassin', 'colonne', 'torse'), n=24, anneaux=13, sq=2.4, net=.5, **k):
        cles = cles or [(0, .062, .058), (.055, .106, .076), (.12, .130, .088), (.26, .135, .096), (.5, .128, .097), (.78, .130, .096), (1, .137, .100)]; return p.plus(tuyau(nom, [(0, p.sy + y0, -.012), (0, p.hy + y1, 0)], [(c[0], c[1] * larg, c[2] * prof, *c[3:]) for c in cles], peint, list(att), n=n, anneaux=anneaux, sq=sq, net=net, **{'dur': .05, **k}))
    def manche(p, nom, peint, cles, deb=-.035, fin=-.004, cote='GD', n=16, anneaux=15, net=.7, **k):
        s = p.s; a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; m = tuyau(nom + '_G', [a + p.d * deb + [0, .004, 0], a, b, w + p.d * fin], cles, peint, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=n, anneaux=anneaux, net=net, **{'dur': .022, **k}); p.M += ([m] if 'G' in cote else []) + ([reflet(m)] if 'D' in cote else []); return m
    def anneau(p, nom, u0, u1, cles, peint, os='avant_G', cote='GD', n=16, **k):
        """Manchette, bracelet : de u0 à u1 mètres du poignet (ou de l'épaule si os = bras_G)."""
        o = p.s.P['main_G' if os in ('avant_G', 'main_G') else os]; m = tuyau(nom + '_G', [o + p.d * u0, o + p.d * u1], cles, peint, os, n=n, anneaux=max(3, len(cles)), net=1, **k); p.M += ([m] if 'G' in cote else []) + ([reflet(m)] if 'D' in cote else []); return m
    def jambes(p, nom, peint, cles, bas=.15, haut=.062, dx=(.006, .014, .014), n=18, anneaux=16, sq=2.3, net=.65, **k):
        s = p.s; h, q, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']; m = tuyau(nom + '_G', [h + [-.006, haut, 0], h + [dx[0], -.05, .002], q + [dx[1], 0, .005], V3(an[0] + dx[2], bas, an[2] + .004)], cles, peint, ['bassin', 'cuisse_G', 'jambe_G'], n=n, anneaux=anneaux, sq=sq, net=net, **{'dur': .03, **k}); m.v[:, 0] = np.maximum(m.v[:, 0], .006); m.n = norm_l(m.v, m.f); return p.plus(m, sym=True)
    def tibia(p, nom, y0, y1, cles, peint, n=16, dx=(.010, .010), **k):
        an, q = p.s.P['pied_G'], p.s.P['jambe_G']; m = tuyau(nom + '_G', [V3(q[0] + dx[0], y0, q[2] + (an[2] - q[2]) * np.clip((q[1] - y0) / (q[1] - an[1]), 0, 1)), V3(an[0] + dx[1], y1, an[2] + .004)], cles, peint, 'jambe_G', n=n, anneaux=max(4, len(cles) + 1), **{'net': .6, **k}); m.v[:, 0] = np.maximum(m.v[:, 0], .005); return p.plus(m, sym=True)
    def hanches(p, peint, rx=.140, rz=.102, y0=.066, y1=-.062, **k): return p.plus(tuyau('hanches', [(0, p.hy + y0, 0), (0, p.hy + y1, 0)], [(0, rx * .95, rz * .95), (.45, rx, rz), (.8, rx * .86, rz * .92), (1, .06, .07)], peint, 'bassin', n=22, anneaux=6, sq=2.4, net=.6, **k))
    def jupe(p, col, sombre, y0, y1, r0, r1, NP=12, ondule=.085, peint=None, chute=.020, mou=.94, seg=4, centre=0., **k):
        """Jupe plissée : y0 (depuis la hanche), y1 (hauteur du bas), r0 et r1 = (demi-largeur, demi-profondeur)."""
        y0 = p.hy + y0; w = 360 / NP; tri = lambda a: (lambda q: np.where(q < .5, 1 - 4 * np.abs(q - .25), -1 + 4 * np.abs(q - .75)))(((a + 180) / 360 * NP) % 1)
        def pj(c):
            c.fond(col)
            for i in range(NP): a = -180 + i * w; c.forme([(a + w * .5, .02), (a + w * .98, .0), (a + w * 1.02, 1.05), (a + w * .56, 1.05)], sombre)
            if peint: peint(c)
            for i in range(NP): a = -180 + i * w; c.ligne([(a, .0), (a, 1.02)], 4.6, p.e); c.trait([(a + w * .5, .16), (a + w * .52, .6), (a + w * .5, 1.02)], 3.6, p.e, (.1, .7, 1))
        m = tuyau('jupe', [(0, y0, 0), (0, y1, 0)], [(0, r0[0] * .9, r0[1] * .9), (.08, *r0), (.45, r0[0] + (r1[0] - r0[0]) * .50, r0[1] + (r1[1] - r0[1]) * .50, 0, centre * .5), (1, *r1, 0, centre)], pj, 'bassin', n=NP * seg, anneaux=7, sq=2.1, net=.3, bouts=(True, False), module=lambda u, an: 1 + ondule * u * tri(an), **k); an, t = m.uv[:, 0] * 360 - 180, m.uv[:, 1]; an = np.where(t < .001, 0, an); m.v[:, 1] -= (t ** 6) * (chute * tri(an) + chute * .4 * np.cos(np.radians(an * 3))); m.n = norm_l(m.v, m.f)
        def W(v): t = np.clip((y0 - v[:, 1]) / (y0 - y1), 0, 1); x = np.clip(v[:, 0] / (r1[0] * .5), -1, 1); q = ss(.05, 1., t) * mou; g = .5 + .5 * np.sign(x) * np.abs(x) ** .8; return np.stack([1 - q, q * g, q * (1 - g)], 1) + 1e-6
        m.att = Libre(['bassin', 'cuisse_G', 'cuisse_D'], W); return p.plus(m)
    def pans(p, nom, a0, a1, y0, y1, r0, r1, peint, doublure, na=12, nt=5, centre=0., sq=2.4, ep=.008, bas=None, mou=.72, os=0, sym=False, **k):
        """Basques de veste, pans de manteau : portion de tour entre deux angles ; devant et côtés collent vite aux cuisses, le dos suit mollement. bas(A) : décalage vertical de l'ourlet."""
        y0 = p.hy + y0
        def S(A, T): t = np.radians(A); q = (np.abs(np.cos(t)) ** sq + np.abs(np.sin(t)) ** sq) ** (-1 / sq); u = T ** 1.1; rx, rz = r0[0] + (r1[0] - r0[0]) * u, r0[1] + (r1[1] - r0[1]) * u; y = y0 + (y1 - y0) * T + (bas(A) * T ** 2 if bas else 0); return np.stack([np.sin(t) * q * rx, y, np.cos(t) * q * rz + centre * u], -1)
        def W(v): t = np.clip((y0 - v[:, 1]) / (y0 - y1), 0, 1); x = np.clip(v[:, 0] / (r1[0] * .30), -1, 1); av = ss(-.7, .15, v[:, 2] / r0[1]); q = ss(.03, 1., np.clip(t / (1 - .62 * av), 0, 1)) * (mou + (.97 - mou) * av); g = .5 + .5 * np.sign(x) * np.abs(x) ** .8; return np.stack([1 - q, q * g, q * (1 - g)], 1) + 1e-6
        L = nappe(nom, S, a0, a1, na, nt, ep, peint, Libre(['bassin', 'cuisse_G', 'cuisse_D'], W), doublure, **k)
        if sym: L = L + [Morceau(m.nom + '_r', m.v * [-1, 1, 1], m.f[:, ::-1], m.n * [-1, 1, 1], m.uv, m.taille, m.peint, m.att, m.plume, feuille=m.feuille, a=m.a, dur=m.dur) for m in L]
        return p.plus(L)
    def col(p, tables, peint, doublure=None, ep=.010, na=36, nt=5, bombe=.012, att=('cou', 'torse', 'epaule_G', 'epaule_D'), a=(-180, 180), nom='col', **k):
        """Col, pèlerine, capuche posée : tables = (angles, rx0, rz0, y0, rx1, rz1, y1) ; hauteurs relatives aux épaules."""
        T_ = [np.asarray(t, float) for t in tables]
        def S(A, T): q = np.abs((np.asarray(A) + 180) % 360 - 180); t = np.radians(A); f = [np.interp(q, T_[0], z) for z in T_[1:]]; b = np.sin(np.pi * T) * bombe; return np.stack([np.sin(t) * (f[0] + (f[3] - f[0]) * T), p.sy + f[2] + (f[5] - f[2]) * T ** 1.2 + b, np.cos(t) * (f[1] + (f[4] - f[1]) * T) - .008], -1)
        return p.plus(nappe(nom, S, *a, na, nt, ep, peint, list(att), doublure, ferme=a == (-180, 180), **{'dur': .04, **k}))
    def bourrelet(p, r, y, ep, haut, peint, ouv=8, att=('cou', 'torse'), pente=.03, n=10, anneaux=22, z=-.010, nom='bourrelet', **k):
        """Écharpe, col roulé mou, encolure : boudin autour du cou, plus bas devant."""
        P = [(math.sin(a) * r[0], p.sy + y + pente * (1 - math.cos(a)) / 2, math.cos(a) * r[1] + z) for a in np.radians(np.linspace(ouv, 360 - ouv, 24))]; return p.plus(tuyau(nom, P, [(0, ep * .6, haut * .6), (.08, ep, haut), (.5, ep * 1.12, haut * 1.05), (.92, ep, haut), (1, ep * .6, haut * .6)], peint, list(att), n=n, anneaux=anneaux, devant=(0, 1, 0), lisse_chemin=1, **{'dur': .02, **k}))
    def col_chemise(p, col, r=(.074, .066), y=.0, k=1., tour=True):
        if tour: p.plus(tuyau('tour_cou', [(0, p.sy + .034 + y, -.012), (0, p.sy - .014 + y, -.010)], [(0, r[0] * .92, r[1] * .94), (.5, *r), (1, r[0] * 1.1, r[1] * 1.08)], col, ['cou', 'torse'], n=16, anneaux=3, net=1, dur=.02))
        for g in (1, -1): p.plus(extrude('pointe_col%d' % g, [(x * g * k, q * k) for x, q in ((.004, .024), (.052, .034), (.070, .002), (.040, -.050), (.008, -.004))], .013, .003, ((0, p.sy + .004 + y, r[1] + .010), (1, 0, -.34 * g), (0, 1, -.38)), col, 'torse', plume=.8))
    def cravate(p, col, sombre, y=-.012, z=.082, L=.20, w=.026, dz=(.012, .016), peint=None, dx=0., n=9):
        def pc(c): c.fond(col); (peint(c) if peint else c.trait([(60, .1), (84, .34)], 3, p.e)); c.trait([(268, .1), (270, .9)], 3, p.e)
        o = V3(dx * .3, p.sy + y, z); p.plus(lame('cravate', [o + [0, -.012, .002], o + [dx * .4, -L * .45, dz[0]], o + [dx * .8, -L * .80, dz[1]], o + [dx, -L, dz[1]]], [w * .55, w * .82, w * 1.15, .0], .26, (0, .05, 1), pc, ['torse', 'colonne'], n=n, net=.8, feuille='cravate', plume=.8, dur=.04)); p.plus(tuyau('noeud_cravate', [o + [0, .018, -.006], o + [0, -.020, .004]], [(0, w * .95, w * .62), (1, w * .62, w * .55)], col, 'torse', n=8, anneaux=2, net=1, plume=.7, sq=3))
    def mains(p, col, ep=1.15, griffe=0., tris=2100, cote='GD', brille=0., **k):
        L = mains(p.s, col, ep, griffe, tris, **k); [setattr(m, 'brille', brille) for m in L]; p.M += [m for m, g in zip(L, 'GD') if g in cote]; return L
    def souliers(p, cuir, semelle, L=.29, l=.070, h=.036, talon=0., bout=.092, tige=.120, col=None, bride=None, boucle=None, dessin=None, sq=2.6, dx=.004, vernis=.5, pointe=0.):
        """Soulier rond : semelle, talon éventuel, empeigne, bride ; tige : hauteur au cou-de-pied."""
        o = p.s.P['pied_G']; x0, z0 = o[0] + dx, o[2] - L * .30; A = ['pied_G', 'orteil_G']; y = lambda z: h + talon * (1 - ss(.30, .62, z)); st = [(z, w, (0 if z < .26 or z > .55 or not talon else y(z) - h * .9) if z < .93 else .010 + (z - .93) * .22, y(z)) for z, w in ((0, .60), (.05, .82), (.18, .92), (.29, .88), (.42, .84), (.58, .95), (.74, 1.), (.88, .90), (.96, .66), (1., .42))]
        fin = lambda S: [(z, w * (1 - pointe * max(0, (z - .42) / .58) ** 1.4), *r) for z, w, *r in S]
        p.plus(loft('semelle', fin(st), x0, z0, L, l, semelle, A, sq=5, n=12), sym=True); e = lambda z: y(z) - .006; hz = [(.03, .56, e(0), y(0) + tige * .72), (.10, .74, e(.1), y(.1) + tige * .92), (.24, .80, e(.24), y(.24) + tige), (.38, .79, e(.38), y(.38) + tige * .92), (.52, .84, e(.52), y(.52) + max(tige * .62, bout * .92)), (.68, .92, e(.68), y(.68) + bout), (.82, .88, e(.82), y(.82) + bout * .96), (.92, .70, e(.92), y(.92) + bout * .74), (.985, .42, e(.98) + .006, y(.98) + bout * .40)]
        def ps(c):
            c.fond(cuir)
            if dessin: dessin(c)
            for g in (.0, 1.): q = lambda t: 1 - t if g else t; c.trait([(.46, q(.20)), (.56, q(.36)), (.60, q(.5))], 3.4, p.e, (.2, 1, 1))
        p.plus(loft('empeigne', fin(hz), x0, z0, L, l, ps, A, sq=sq, n=14, brille=vernis), sym=True)
        if col: p.plus(tuyau('col_soulier', [(x0, y(.24) + tige * 1.10, z0 + L * .23), (x0, y(.24) + tige * .55, z0 + L * .23)], [(0, l * .86, L * .185), (1, l * .84, L * .20)], col, 'pied_G', n=14, anneaux=2, net=1, bouts=(True, False)), sym=True)
        if bride:
            for i, zz in enumerate(bride if isinstance(bride, (list, tuple)) else [.44]): yb = np.interp(zz, [q[0] for q in hz], [q[3] for q in hz]); wb = np.interp(zz, [q[0] for q in hz], [q[1] for q in hz]) * l; p.plus(tuyau('bride', [(x0 - wb * 1.04, y(zz) + .012, z0 + zz * L), (x0 - wb * .86, yb * .86, z0 + zz * L), (x0, yb + .005, z0 + zz * L + .004), (x0 + wb * .86, yb * .86, z0 + zz * L), (x0 + wb * 1.04, y(zz) + .012, z0 + zz * L)], [(0, .006, .015), (1, .006, .015)], cuir, 'pied_G', n=6, anneaux=9, lisse_chemin=1, devant=(0, 0, 1), sq=4, plume=.7, brille=vernis), sym=True)
            if boucle: p.plus(boule('boucle', (x0 + wb * .92, yb * .80, z0 + zz * L), (.010, .015, .015), boucle, 'pied_G', n=8, m=6, plume=.6, brille=.7), sym=True)
        return x0, z0
    def baskets(p, lacet='#e6e0ea', barres=3, L=.285, l=.062, h=.052, tige=.17, **k):
        """Grosses baskets, laçage simplifié en barres."""
        for m in chaussure(p.s, L=L, l=l, h=h, tige=tige, **{**k, 'oeillets': None}):
            if m.nom != 'lacet': p.plus(m, sym=True)
        o = p.s.P['pied_G']; x0, z0 = o[0] + .004, o[2] - L * .30; z = np.array([.035, .10, .20, .32, .45, .58, .72, .86, .95]); hz = np.array([.118, .135, .145, .142, .122, .098, .078, .062, .046]) * tige / .17 * .95; w = np.array([.60, .74, .78, .76, .78, .84, .84, .66, .40]) * l
        for i in range(barres): u = .45 + i * .26 / max(1, barres - 1); y = np.interp(u, [0, .5, 1], [.055, .045, .055]) * h / .055 + np.interp(u, z, hz); b = np.interp(u, z, w) * .70; c = V3(x0, y, z0 + u * L); p.plus(tuyau('lacet', [c + [-b, -.026, -.006], c + [-b * .55, .003, 0], c + [b * .55, .003, 0], c + [b, -.026, -.006]], [(0, .007, .009), (1, .007, .009)], lacet, 'pied_G', n=6, anneaux=4, plume=.6, lisse_chemin=.5), sym=True)
    def fini(p, nom, visage, epais=1., **k):
        for m in p.M: m.plume = np.asarray(m.plume) * epais
        V = dict(trait=p.e, **visage); return p.s, p.M, dict(nom=nom, visage=V, chaines=p.ch, souples=p.so, encre=p.e, **k)
def cone(nom, o, dir_, l, r, peint, att, n=6, **k): o = V3(o); return tuyau(nom, [o - nz(V3(dir_)) * r * .4, o + nz(V3(dir_)) * l], [(0, r, r), (1, .0008, .0008)], peint, att, n=n, anneaux=2, net=1, devant=(.12, .2, 1) if abs(nz(V3(dir_))[2]) < .8 else (0, 1, 0), **{'plume': .7, **k})
def feuille_papier(nom, o, x, y, l, h, att, n=5, enc=ENCRE, col='#f4f0f8', plume=.6):
    """Copie d'élève lignée."""
    return extrude(nom, [(-l, -h), (l, -h), (l, h), (-l, h)], .006, .001, (o, x, y), lambda c: (c.fond(col), *[c.ligne([(.14, .18 + i * .64 / n), (.86 - .2 * (i % 2), .18 + i * .64 / n)], 3, enc) for i in range(n)]), att, plume=plume)
