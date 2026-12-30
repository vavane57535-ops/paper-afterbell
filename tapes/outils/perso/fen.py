"""Fen, d'après sa planche de poses : frange orange en grandes lames taillées droit, mèche dressée en crochet, visage mangé par l'ombre (un seul œil visible, menton orangé),
haut noir court à manches, bermuda en jean à revers, bandages, avant-bras et tibias d'encre finissant en griffes et en piques, et l'immense chevelure rousse qui tombe dans le dos et s'enroule comme une queue de renard.
Fabrique : python tapes/outils/perso/fen.py [sortie.glb]   (ateliers communs lus dans requiem/outils)"""
import os, sys, json, struct
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils'))
from trait import *
from corps import tronc; import corps; corps.ANG = math.radians(49)
ENCRE = '#141a29'; NOIR, NOIR2, NOIR3 = '#151f31', '#1c273c', '#0e1522'; OR, ORO, ORB, ROUGE, ROUGE2 = '#f7a552', '#ffc862', '#dc7049', '#cf5d49', '#ad4a43'; PEAU, PEAU2, PEAU3, BAND, BAND2 = '#e8a48c', '#c98676', '#f4b7a0', '#e6cbb4', '#c9a08e'
Q0, Q1, Q2, Q3, QF, QO = '#833840', '#a14b4b', '#c4664b', '#d0704e', '#96484a', '#fb9248'; JEAN, JEAN2, JEAN3, JEAN4 = '#43527d', '#354469', '#6678a4', '#8b9bc2'
K = .001045
def X(px): return (px - 745) * K                    # la pose debout de la planche, agrandie 5 fois : pixels -> mètres
def Y(py): return (1925 - py) * K
def T(tx, ty): return tx * .5 + 400, ty * .5        # le recadrage de la tête (x10) dans le même repère

def facettes(m, seuil=30):
    """Papier découpé : arêtes franches ; seules les faces presque dans le même plan partagent leur lumière."""
    v = m.v[m.f].reshape(-1, 3); fa = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]]); fn = nz(fa); _, g = np.unique(np.round(v, 5), axis=0, return_inverse=True); g = g.ravel(); ff = np.repeat(np.arange(len(m.f)), 3); o = np.argsort(g, kind='stable'); lim = np.r_[0, np.flatnonzero(np.diff(g[o])) + 1, len(o)]; N = np.zeros_like(v); cs = math.cos(math.radians(seuil))
    for a, b in zip(lim[:-1], lim[1:]): i = o[a:b]; q = ff[i]; ok = fn[q] @ fn[q].T > cs; N[i] = nz(ok.astype(float) @ fa[q])
    m.uv = m.uv[m.f].reshape(-1, 2) if m.uv is not None else None; m.v = v; m.n = N; m.f = np.arange(len(v)).reshape(-1, 3); return m

def pan(nom, A, B, ep, dehors, peint, att, n=None, dos=.55, feuille=None, crete=(.28, .72), net=.4, plume=.5, taille=(.16, .3), prof=None, arr=None, fond=None, **k):
    """Lame taillée entre deux bords A et B (mêmes nombres de points 3D) : face à deux arêtes, dos, bout franc. u = 0 bord A, .5 bord B, au-delà le dos."""
    A, B = np.asarray(A, float), np.asarray(B, float); n = n or len(A) * 2; Mi = (A + B) / 2; w = np.linalg.norm(A - B, axis=1)
    AB = spline(np.c_[A, B], n, net) if len(A) > 2 else spline(np.c_[A, B], n); A, B = AB[:, :3], AB[:, 3:]; Mi = (A + B) / 2; t = np.linspace(0, 1, n); e = np.interp(t, np.linspace(0, 1, np.size(ep)), np.atleast_1d(ep)); D = nz(Mi - np.asarray(dehors[1], float)) if isinstance(dehors, tuple) and dehors[0] == 'c' else np.broadcast_to(np.asarray(dehors, float), Mi.shape); Tg = nz(np.gradient(Mi, axis=0)); D = nz(D - Tg * (D * Tg).sum(1, keepdims=True)); W = B - A; D = nz(D - W * ((D * W).sum(1) / np.maximum((W * W).sum(1), 1e-9))[:, None])
    us = [0, crete[0] * .5, crete[1] * .5, .5, .5 + (1 - crete[1]) * .5, .5 + (1 - crete[0]) * .5, 1]; q = [(0, 0), (crete[0], 1), (crete[1], 1), (1, 0), (crete[1], -dos), (crete[0], -dos), (0, 0)]
    if prof and arr: q = [*prof, *arr, (0, 0)]; us = [a * .5 for a, _ in prof] + [1 - a * .5 for a, _ in arr] + [1]
    elif prof: q = [*prof, *[(a, -b * dos) for a, b in prof[-2::-1]]]; h = len(prof) - 1; us = [a * .5 for a, _ in prof] + [1 - a * .5 for a, _ in prof[-2::-1]]
    if fond: q = [*prof, (0, 0), (0, 0), (0, 0)]; us = [a * .5 for a, _ in prof] + [.62, .88, 1]; prof = None
    m = len(q)
    v = np.concatenate([np.stack([A[i] + W[i] * a + D[i] * e[i] * b for a, b in q]) for i in range(n)]); uv = np.concatenate([np.stack([us, np.full(m, t[i])], 1) for i in range(n)]); f = [x for i in range(n - 1) for j in range(m - 1) for x in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))]
    if fond:
        for i in range(n): v[i * m + m - 2], v[i * m + m - 3] = fond(A[i], B[i], t[i])
    for i in (0, n - 1): f += [(i * m, i * m + j, i * m + j + 1)[::1 if i == 0 else -1] for j in range(1, m - 2)]
    f = np.array(f); ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-9; r = Morceau(nom, v, f[ar], None, uv, taille, peint, att, plume=plume, feuille=feuille or nom, a=(0, 1), dur=k.pop('dur', .02), **k); return facettes(oriente(r))

def gonfle(nom, ct, ep, rep, peint, att, pas=.022, larg=None, courbe=None, seuil=24, net=False, **k):
    """Forme pleine taillée d'après un contour 2D : arêtes vives au bord, épaisse au milieu. rep = (centre, x, y) ; courbe(p) -> décalage de profondeur."""
    from scipy.spatial import Delaunay
    P = np.asarray(ct, float); L = []
    for a, b in zip(P, np.roll(P, -1, 0)): n = max(1, int(np.ceil(np.linalg.norm(b - a) / pas))); L += [a + (b - a) * i / n for i in range(n)]
    B = np.array(L); C = np.roll(B, -1, 0)
    def dist(q): d = C - B; t = np.clip(((q[:, None] - B) * d).sum(2) / np.maximum((d * d).sum(1), 1e-12), 0, 1); return np.linalg.norm(q[:, None] - B - d * t[..., None], axis=2).min(1)
    def dans(q): y = q[:, 1:2]; c = ((B[:, 1] > y) != (C[:, 1] > y)); x = B[:, 0] + (y - B[:, 1]) * (C - B)[:, 0] / np.where(np.abs((C - B)[:, 1]) < 1e-12, 1e-12, (C - B)[:, 1]); return ((c & (q[:, :1] < x)).sum(1) % 2) == 1
    lo, hi = B.min(0), B.max(0); G = np.array([(x + (j % 2) * pas * .5, y) for j, y in enumerate(np.arange(lo[1], hi[1], pas * .87)) for x in np.arange(lo[0], hi[0], pas)]).reshape(-1, 2); G = G[dans(G)]; G = G[dist(G) > pas * .42] if len(G) else G; Q = np.vstack([B, G]); f = Delaunay(Q).simplices; f = f[dans(Q[f].mean(1))]; e = Q[f]; cr = np.cross(np.c_[e[:, 1] - e[:, 0], np.zeros(len(e))], np.c_[e[:, 2] - e[:, 0], np.zeros(len(e))])[:, 2]; f = f[np.abs(cr) > 1e-9]; cr = cr[np.abs(cr) > 1e-9]; f = np.where(cr[:, None] > 0, f, f[:, ::-1])
    d = np.r_[np.zeros(len(B)), dist(G)] if len(G) else np.zeros(len(B)); w = larg or max(d.max() * .8, 1e-4); h = ep / 2 * np.minimum(1, d / w) ** .8; z = courbe(Q) if courbe else np.zeros(len(Q)); o, X_, Y_ = [np.asarray(q, float) for q in rep]; X_, Y_ = nz(X_), nz(Y_); Z_ = np.cross(X_, Y_); A = lambda z_: o + Q[:, :1] * X_ + Q[:, 1:] * Y_ + z_[:, None] * Z_
    v = np.vstack([A(z + h), A(z - h)]); f = np.vstack([f, f[:, ::-1] + len(Q)]); t = (Q - lo) / (hi - lo); t[:, 1] = 1 - t[:, 1]; return facettes(oriente(Morceau(nom, v, f, None, np.vstack([t, t]), tuple(hi - lo), peint, att, a=(0, 1), dur=k.pop('dur', .03), **k)), seuil)

def fabrique():
    s = rig(H=1.80, tete=.255, epaule=.092, hanche=.074, jambe=.608, bras=.425, avant=.285, main=.145, pied=.16, cou=.064); M = []; ny, hy, sy = s.ny, s.hy, s.sy
    def bouge(o, d):  # un os et toute sa descendance
        i0 = s.i(o); L = {i0}
        for i in range(len(s.n)):
            if s.pere[i] in L: L.add(i)
        for i in L: s.pos[i] = np.asarray(s.pos[i], float) + d; s.bout[i] = np.asarray(s.bout[i], float) + d
    for g, c in (('G', 1), ('D', -1)): bouge('jambe_' + g, V3((X(873) - s.pos[s.i('jambe_G')][0]) * c if g == 'G' else -(X(873) - .074 * 1.02), Y(1392) - s.pos[s.i('jambe_' + g)][1], 0)); bouge('pied_' + g, V3(c * X(855) - s.pos[s.i('pied_' + g)][0], .075 - s.pos[s.i('pied_' + g)][1], 0))
    for g in 'GD': bouge('epaule_' + g, V3(0, -.012, 0)); bouge('bras_' + g, V3(0, -.020, 0))  # épaules tombantes
    s.P = {n: np.asarray(s.pos[i], float) for i, n in enumerate(s.n)}; s.B = {n: np.asarray(s.bout[i], float) for i, n in enumerate(s.n)}; ch = {}; sou = {}
    def chaine(nom, pere, pts, **r):
        l = []; p = pere
        for i in range(len(pts) - 1): o = f'{nom}{i}'; s.os(o, p, np.asarray(pts[i], float), np.asarray(pts[i + 1], float)); p = o; l.append(o)
        if r: ch[nom] = l; sou[l[0]] = r
        return l
    # ── tête : taillée à plat, menton en V très ouvert dont la pointe touche presque le col, le haut du visage noyé d'ombre ──
    Hc = V3(0, Y(322), -.004); R = V3(.112, .127, .108); YT, YM = 1.802, 1.5450
    LY = [1.802, 1.786, 1.745, 1.675, 1.625, 1.590, 1.5450]; LW = [.030, .070, .102, .112, .108, .096, .002]; LF = [.020, .055, .090, .107, .109, .107, .096]; LDOS = [.030, .060, .095, .108, .100, .080, -.090]; LS = [.0, .006, .010, .012, .012, .014, .093]
    def contour_tete(y):  # section polygonale (x, z), du milieu du front vers sa gauche puis derrière
        w, f, b, c = [np.interp(-y, [-a for a in LY], L_) for L_ in (LW, LF, LDOS, LS)]; f2 = c + (f - c) * .80; return np.array([(0, f), (w * .64, f2), (w, c), (w * .74, -b * .74 if b > 0 else c), (0, -b)])
    def surf_tete(az, y, k=1.):  # point de la surface à l'azimut az (degrés)
        p = contour_tete(y); g = 1 if az >= 0 else -1; e = [0, 38, 84, 134, 180]; x, z = np.interp(abs(az), e, p[:, 0]), np.interp(abs(az), e, p[:, 1]); return V3(x * g * k, y, z * k)
    def ptete(c):
        c.fond(PEAU3)
        c.forme([(-190, -.1), (190, -.1), (190, .56), (84, .56), (64, .57), (56, .61), (50, .655), (30, .705), (8, .755), (-30, .80), (-70, .845), (-84, .83), (-110, .70), (-190, .62)], NOIR3)
    az = np.array([-180, -157, -134, -109, -84, -68, -53, -38, -28, -19, -10, 0, 10, 19, 28, 38, 53, 68, 84, 109, 134, 157, 180.]); ly = np.array(sorted({*LY, 1.765, 1.71, 1.65, 1.61, 1.575, 1.56}, reverse=True)); v = np.array([surf_tete(a, y) for y in ly for a in az]); m_ = len(az); f = [t for i in range(len(ly) - 1) for j in range(m_ - 1) for t in ((i * m_ + j, (i + 1) * m_ + j, (i + 1) * m_ + j + 1), (i * m_ + j, (i + 1) * m_ + j + 1, i * m_ + j + 1))]; uv = np.array([((a + 180) / 360, (YT - y) / (YT - YM)) for y in ly for a in az]); v = np.vstack([v, [0, YT + .002, 0]]); uv = np.vstack([uv, [.5, 0]]); f += [(len(v) - 1, j, j + 1) for j in range(m_ - 1)]
    tete = (lambda m_: (setattr(m_, 'n', nz(m_.n * (1 - ss(1.615, 1.60, m_.v[:, 1:2]) * (m_.v[:, 2:3] > 0)) + np.array([0, .55, .85]) * ss(1.615, 1.60, m_.v[:, 1:2]) * (m_.v[:, 2:3] > 0))), m_)[1])(facettes(oriente(Morceau('tete', v, f, None, uv, (.66, .30), ptete, 'tete', plume=.5)), 14)); tete.face = (2.3, YT, YT - YM); M.append(tete)
    M.append(tuyau('cou', [(0, ny + .05, -.020), (0, sy - .015, -.022)], [(0, .036, .032), (1, .028, .022)], Q0, ['tete', 'cou', 'torse'], n=10, anneaux=4, plume=0))
    # ── cheveux ──
    def surf(x, y, r=1.): q = max(.05, 1 - (x / .345) ** 2 - ((y - 1.655) / .200) ** 2); return .130 * math.sqrt(q) * r
    def bord(P, r=1., z=None): o = []; [o.append(V3(X(px), Y(py), (surf(X(px), Y(py), r) if z is None else (z[i] if np.ndim(z) else z)))) for i, (px, py) in enumerate(T(*p) for p in P)]; return o
    DC = ('c', Hc - V3(0, .03, .10))
    def pf(or_bout=True, dessous=True, clair=OR, fd=.40):
        def p(c):
            c.fond(clair); c.degrade(.0, .35, ORO, .30, 0.)
            if dessous: c.forme([(fd, -.05), (fd, .15), (fd + .01, .55), (.45, .86), (.50, .97), (.50, 1.1), (1.05, 1.1), (1.05, -.05)], ORB)
            if or_bout: c.forme([(-.05, .885), (.52, .93), (.52, 1.1), (-.05, 1.1)], ORO)
            c.forme([(.5, -.05), (1.05, -.05), (1.05, 1.05), (.5, 1.05)], ROUGE)
        return p
    # calotte facettée : or devant, roux derrière ; elle descend sur les tempes et la nuque, d'un seul tenant
    def pcal(c): c.fond(ROUGE); c.forme([(-100, -.1), (100, -.1), (92, .26), (60, .46), (-60, .46), (-92, .26)], OR); c.degrade(.40, .95, Q1, 0., 1.); [c.forme([(a, .0), (a + 26, .0), (a + 20, .62), (a + 6, 1.05)], ROUGE2, a=.55) for a in (-172, -128, 104, 150)]
    M.append(facettes(boule('calotte', Hc + [0, .020, -.016], R * [1.14, 1.15, 1.17], pcal, 'tete', n=14, m=10, deforme=lambda d: 1 - .24 * ss(.0, .14, d[:, 2] - .44 - .42 * np.maximum(d[:, 1], 0) ** 1.4 + .30 * np.maximum(-d[:, 1], 0)), plume=.3)))
    def pnu(c): c.fond(ROUGE2); c.degrade(.45, .85, Q0, 0., 1.); [c.forme([(a, .2), (a + 22, .2), (a + 16, .7), (a + 5, 1.05)], Q1, a=.7) for a in (-160, -110, 84, 128)]
    M.append(facettes(boule('nuque', (0, 1.652, -.034), (.128, .150, .120), pnu, ['tete', 'cou'], n=16, m=11, deforme=lambda d: np.stack([1 - .16 * ss(.05, .35, d[:, 2]) - .10 * ss(.5, 1., -d[:, 1]), np.ones(len(d)), 1 - .36 * ss(.05, .35, d[:, 2])], 1), plume=.3)))
    # la frange : une seule grande aile pliée, de la pointe droite à la pointe gauche, sans couture au milieu
    def pfr(c):
        c.fond(OR); c.degrade(.0, .22, ORO, .85, 0.); c.degrade(.80, 1., ORO, 0., .85)
        c.forme([(.40, .46), (.415, .34), (.44, .24), (.51, .20), (.51, .52)], ORB); c.forme([(.51, .50), (.36, .52), (.385, .64), (.405, .78), (.45, .92), (.51, .93)], ORB); c.forme([(-.05, -.05), (.51, -.05), (.51, .055), (.25, .045), (-.05, .02)], '#ffd97e'); c.forme([(.5, -.05), (1.05, -.05), (1.05, 1.05), (.5, 1.05)], ROUGE); c.forme([(.88, -.05), (1.05, -.05), (1.05, 1.05), (.88, 1.05)], ORB)
    def fond_fr(a, b, t):
        def g(p, z0, x0): s_ = 1 if p[0] > 0 else -1; k_ = ss(.09, .27, abs(p[0])); q = V3(np.clip(p[0], -x0, x0), p[1], z0 + .055 * (1 - (min(abs(p[0]), x0) / x0) ** 2)); return q * (1 - k_) + (p - V3(s_ * .012, 0, .030)) * k_
        return g(a, -.035, .112) - V3(0, .006, 0), g(b, .010, .104) + V3(0, .004, 0)
    FR = (pan('frange', bord([(108, 610), (300, 470), (458, 356), (600, 358), (752, 304), (850, 356), (1010, 432), (1158, 460)]), bord([(290, 716), (410, 672), (505, 610), (610, 480), (735, 508), (810, 572), (900, 616), (1000, 612)]), [.004, .012, .016, .018, .018, .016, .012, .004], DC, pfr, 'tete', n=22, net=.9, prof=[(0, 0), (.42, 1), (1, 0)], fond=fond_fr, dos=.5, plume=.5, taille=(.22, .62))); u3 = FR.uv[:, 0].reshape(-1, 3); des = np.repeat((u3.min(1) > .499) & (u3.max(1) < .621), 3); FR.n[des] = nz(V3(0, -.9, .45)); M.append(FR)
    def pfc(c): c.fond(OR); c.degrade(.55, .95, ORO, 0., .7); c.forme([(-.05, .84), (.52, .94), (.52, 1.1), (-.05, 1.1)], '#ffd97e'); c.forme([(.5, -.05), (1.05, -.05), (1.05, 1.05), (.5, 1.05)], ROUGE)
    A, B = bord([(584, 375), (582, 470), (580, 600), (592, 696)], 1.04, [.106, .134, .131, .124]), bord([(686, 375), (690, 470), (692, 620), (704, 770)], 1.04, [.106, .134, .130, .121]); s.os('meche_C', 'tete', (A[0] + B[0]) / 2, (A[-1] + B[-1]) / 2)
    mc_ = pan('frange_C', A, B, [.012, .014, .011, .003], (0, 0, 1), pfc, 'meche_C', plume=.35, n=8, net=.9, prof=[(0, 0), (.10, .8), (.90, .8), (1, 0)], fond=lambda a_, b_, t: (a_ * [1, 1, 0] + V3(.004, 0, .098 + .016 * ss(.6, 1, t)), b_ * [1, 1, 0] + V3(-.004, 0, .098 + .012 * ss(.6, 1, t))), dos=1., taille=(.10, .26)); mc_.plume = .4 * ss(-Y(T(0, 500)[1]), -Y(T(0, 560)[1]), -mc_.v[:, 1]); M.append(mc_)
    # mèches des tempes : rouges dans l'ombre de la frange, bout doré ; elles serrent la joue et s'arrêtent sous le menton
    def pt(c): c.fond(OR); c.degrade(.55, 1., ORO, 0., .9); c.forme([(-.05, -.05), (.52, -.05), (.52, .42), (-.05, .55)], ROUGE); c.forme([(.5, -.05), (1.05, -.05), (1.05, 1.05), (.5, 1.05)], ROUGE); c.forme([(.5, .5), (1.05, .5), (1.05, 1.05), (.5, 1.05)], ORB)
    zt = [.040, .058, .070, .070]
    for nom, A, B in (('tempe_D', [(378, 450), (386, 690), (410, 850), (520, 985)], [(500, 450), (492, 690), (502, 830), (524, 990)]), ('tempe_G', [(842, 440), (850, 640), (862, 780), (884, 930)], [(948, 440), (945, 640), (962, 800), (888, 934)])):
        g_ = 1 if nom == 'tempe_G' else -1; a, b = (bord(A, 1, zt), bord(B, 1, [z - q for z, q in zip(zt, (.030, .030, .022, 0))])) if g_ > 0 else (bord(A, 1, [z - q for z, q in zip(zt, (.030, .030, .022, 0))]), bord(B, 1, zt)); os_ = chaine('ch_' + nom, 'tete', [(a[1] + b[1]) / 2, (a[2] + b[2]) / 2, (a[3] + b[3]) / 2], raide=140, amorti=9, max=.35, poids=.8)
        def fond_t(a_, b_, t, g_=g_): k_ = (1 - t) ** .7; i_, o_ = (a_, b_) if g_ > 0 else (b_, a_); pi, po = i_ * [1, 1, 1] + V3(g_ * .004, 0, -.075 * k_), o_ + V3(-g_ * .022 * k_, 0, -.085 * k_); return (pi, po) if g_ > 0 else (po, pi)
        M.append(pan(nom, a, b, [.006, .010, .010, .002], DC, pt, ('chaine', ['tete', *os_]), n=8, net=.9, prof=[(0, 0), (.5, 1), (1, 0)], fond=fond_t, dos=.5, feuille='tempe', taille=(.10, .28)))
    # pointes de l'arrière, plus sombres
    def pr(c): c.fond(ROUGE); c.degrade(.0, .55, Q1, 1., 0.); c.degrade(.6, 1., '#d86e54', 0., .7); c.forme([(.34, .3), (.40, .7), (.5, 1.), (1.05, 1.05), (1.05, .3)], ROUGE2, a=.6)
    W3 = lambda L_: [V3(*p) for p in L_]
    for g, S in ((1, 'G'), (-1, 'D')):
        xb, yt, yb = (X(T(1060, 0)[0]), Y(158), Y(205)) if g > 0 else (X(T(154, 0)[0]), Y(219), Y(252))
        M.append(pan('arr_' + S, W3([(.01 * g, 1.826, -.075), (.10 * g, 1.792, -.062), (xb, yt, -.045)]), W3([(.06 * g, 1.600, -.150), (.128 * g, 1.665, -.090), (xb * .80, yb - .012, -.050)]), [.007, .010, .002], (0, .5, -.85), pr, 'tete', n=7, feuille='arriere', dos=.8))
        M.append(pan('cote_' + S, W3([(.02 * g, 1.815, -.105), (.10 * g, 1.760, -.100), (.134 * g, 1.665, -.080), (.122 * g, 1.500, -.070)]), W3([(.03 * g, 1.640, -.155), (.07 * g, 1.590, -.150), (.105 * g, 1.560, -.115), (.119 * g, 1.497, -.072)]), [.008, .012, .010, .002], (g * .6, .1, -.8), lambda c: (c.fond(Q1), c.degrade(.45, 1., ROUGE, 0., .9), c.forme([(.30, .3), (.42, .7), (.52, 1.05), (1.05, 1.05), (1.05, .3)], ROUGE2, a=.7)), ['tete'], n=8, feuille='cote', dos=.5, plume=.4))
    # mèche dressée en crochet
    def pe(c): c.fond(OR); c.forme([(-.05, .44), (1.05, .36), (1.05, 1.1), (-.05, 1.1)], ROUGE); c.degrade(.5, .85, '#e07a58', 0., .8); c.degrade(.0, .3, ORO, .7, 0.)
    A, B = bord([(598, 372), (520, 290), (470, 172), (640, 108), (808, 44), (820, 210)], 1, -.010), bord([(604, 372), (596, 300), (586, 208), (670, 165), (780, 122), (816, 212)], 1, -.010); e = chaine('epi', 'tete', [(A[0] + B[0]) / 2, (A[2] + B[2]) / 2, (A[4] + B[4]) / 2], raide=170, amorti=7, max=.4, poids=.4); M.append(pan('epi', A, B, [.0015, .0045, .007, .006, .004, .001], (0, 0, 1), pe, ('chaine', ['tete', *e]), n=14, net=.95, dos=1., prof=[(0, 0), (.5, 1), (1, 0)], taille=(.08, .5)))
    # ── la chevelure-queue ──
    D5 = lambda L_: [(a * 1.25, b * 1.25) for a, b in L_]
    QA = [(775, 172), (846, 222), (888, 310), (935, 430), (1010, 600), (1078, 780), (1062, 960), (930, 1085), (740, 1106), *D5([(400, 838), (320, 778), (252, 735), (185, 741), (120, 745), (138, 800), (172, 850), (192, 872), (212, 885), (244, 878), (268, 858), (252, 838), (204, 834)])]
    QB = [(715, 172), (640, 222), (632, 310), (645, 470), (665, 620), (672, 715), (640, 725), (600, 736), (560, 738), *D5([(405, 588), (285, 555), (170, 620), (86, 684), (12, 752), (56, 816), (116, 868), (190, 914), (276, 940), (306, 890), (332, 828), (262, 820), (202, 832)])]
    QZ = [-.050, -.078, -.105, -.135, -.175, -.220, -.268, -.308, -.332, -.345, -.352, -.352, -.346, -.336, -.324, -.314, -.306, -.298, -.292, -.288, -.284, -.280]; E_ = [.030, .066, .092, .108, .120, .135, .148, .155, .152, .140, .130, .118, .100, .072, .066, .058, .050, .044, .036, .028, .018, .002]
    large = lambda a: a if a > 500 else 745 + (a - 745) * (1 + .06 * min(1, (500 - a) / 150))
    QA = np.array([(X(large(a)), Y(b), z) for (a, b), z in zip(QA, QZ)]); QB = np.array([(X(large(a)), Y(b), z) for (a, b), z in zip(QB, QZ)]); P = (QA + QB) / 2
    q = chaine('queue', 'torse', [P[i] for i in (3, 5, 7, 9, 11, 12, 13, 15, 17)], raide=78, amorti=6, max=.42, poids=.18)
    PRO = [(0, 0), (.08, .52), (.27, .96), (.44, .80), (.64, 1), (.90, .58), (1, 0)]; ARR = [(.90, -.60), (.66, -1.02), (.36, -.92), (.12, -.62)]  # u : 0 bord du bas / de droite, .5 bord du haut ; au-delà le dos, en grosses mèches
    def pq(c):
        c.fond(Q3); c.degrade(-.02, .26, Q1, 1., .8); c.degrade(.24, .42, Q1, .8, 0.); c.forme([(-.05, -.05), (.52, -.05), (.52, .16), (.32, .13), (.22, .17), (.135, .12), (-.05, .18)], Q0, a=.75)
        c.forme([(.135, .20), (.22, .24), (.24, .40), (.18, .52), (.135, .46)], Q2, a=.8); c.forme([(.40, .10), (.45, .28), (.38, .42), (.42, .52), (.51, .53), (.51, .1)], QF)
        c.forme([(.45, .50), (.462, .62), (.44, .72), (.462, .86), (.53, .88), (.53, .50)], QO); c.forme([(-.05, .28), (.04, .30), (.055, .42), (.03, .50), (-.05, .50)], QO); c.forme([(-.05, .50), (.05, .52), (.10, .60), (.13, .70), (.10, .84), (.04, .90), (-.05, .90)], QF, a=.9)
        c.forme([(.54, .05), (.66, .10), (.80, .30), (.72, .52), (.60, .36)], Q0, a=.55); c.forme([(.80, .16), (.95, .22), (.93, .44), (.86, .50)], Q1, a=.6); c.forme([(.60, .46), (.72, .56), (.66, .80), (.56, .74)], Q2, a=.7); c.forme([(.70, .34), (.80, .40), (.82, .62), (.74, .70), (.68, .52)], QO, a=.35); c.forme([(1.05, .28), (.965, .30), (.95, .44), (.97, .52), (1.05, .52)], QO); c.forme([(1.05, .52), (.95, .54), (.90, .70), (.95, .90), (1.05, .90)], Q1, a=.7); c.degrade(.86, 1., '#b54e4c', 0., .9)
    M.append(pan('queue', QA, QB, E_, (0, 0, 1), pq, ('chaine', ['tete', 'cou', 'torse', *q]), n=46, net=.72, dos=.95, prof=PRO, arr=ARR, plume=.55, taille=(.62, 2.6), dens=.55, dur=.05))
    def pl(a, b, t=.5):
        def p(c): c.fond(a); c.forme([(-.05, t), (.55, t + .12), (.55, 1.1), (-.05, 1.1)], b); c.forme([(.5, -.05), (1.05, -.05), (1.05, 1.05), (.5, 1.05)], QF)
        return p
    pt3 = lambda L_: [V3(X(a), Y(b), z) for a, b, z in L_]; PLI = [(0, 0), (.45, 1), (1, 0)]
    # la mèche qui s'en échappe en haut, et celle du bas, derrière les jambes
    M.append(pan('fl_haut', pt3([(660, 700, -.33), (520, 716, -.35), (400, 610, -.36), (248, 578, -.36)]), pt3([(640, 840, -.33), (480, 760, -.35), (340, 700, -.36), (252, 582, -.36)]), [.015, .080, .045, .002], (0, 0, 1), pl(Q1, '#d8604a', .40), ('chaine', [q[2], q[3], q[4]]), n=10, net=.6, feuille='fl1', dos=1., prof=PLI))
    M.append(pan('fl_fond', pt3([(980, 860, -.31), (900, 1010, -.33), (770, 1085, -.34), (610, 1078, -.34)]), pt3([(840, 850, -.31), (790, 940, -.33), (700, 1000, -.34), (616, 1070, -.34)]), [.10, .10, .06, .003], (0, 0, 1), pl(Q3, QO, .30), ('chaine', [q[1], q[2], q[3]]), n=8, feuille='fl4', dos=.15, prof=PLI))
    # de dos : de longues mèches plates partent du sommet du crâne et se couchent sur la chevelure
    im = np.linspace(0, 1, len(QA)); tt = np.linspace(0, 1, 120); Pc, Pw, Pe = [np.stack([np.interp(tt, im, a[:, i]) for i in range(3)], 1) for a in (P, (QA - QB) / 2)] + [np.interp(tt, im, E_)]
    def sur_dos(t, f, e=.012): i = min(119, max(0, int(round(t * 119)))); return Pc[i] + Pw[i] * f + V3(0, 0, -Pe[i] * .95 * (1 - .45 * abs(f) ** 2.5) - e)
    LG = [(-.62, -.34, .25, .34, Q1, Q2), (.60, .52, .38, .36, Q1, Q3), (-.10, .10, .24, .30, ROUGE2, '#c4614a'), (.42, .22, .155, .26, ROUGE2, '#c4614a'), (-.45, -.62, .17, .26, ROUGE2, '#c4614a')]
    for i, (f0, f1, lg, wd, c0, c1) in enumerate(LG):  # grandes masses de longueurs inégales, à pointe déjetée, posées en tuiles
        t = np.linspace(.015, lg, 6); fr = np.interp(t, [.015, lg * .6, lg], [f0, (f0 + f1) / 2, f1]); wl = wd * np.array([1.0, 1.25, 1.25, 1.0, .62, .02]); h_ = .004 + .006 * i + .004 * (t / lg) ** 3; top = V3(f0 * .085, 1.846 - .035 * f0 * f0, -.030); bo = lambda y_, h: sur_dos(x_, float(np.clip(y_, -1.0, 1.0)), h); a = [top + V3(-.034, 0, 0)]; b = [top + V3(.034, 0, 0)]
        for x_, y_, w_, h in zip(t, fr, wl, h_): a.append(bo(y_ - w_, h)); b.append(bo(y_ + w_, h))
        M.append(pan(f'dos{i}', a, b, [.004, .010, .012, .014, .014, .010, .002], (0, 0, -1), pl(c0, c1, .70), ('chaine', ['tete', 'cou', 'torse', *q[:4]]), n=12, net=.75, dos=1.2, feuille=f'dos{i}', prof=[(0, 0), (.30 if i % 2 else .62, 1), (1, 0)], plume=.4, dur=.05))
    # ── haut noir court : torse, épaules tombantes et manches d'un seul volume ; taille marquée, ourlet froissé ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; pd = V3(d[1], -d[0], 0) * -1
    YS = [Y(816), Y(792), Y(768), Y(742), Y(698), Y(650), Y(568), Y(525), Y(497), Y(462)]; RX = [.097, .094, .080, .065, .054, .062, .076, .072, .056, .034]; RZ = [.078, .074, .065, .054, .048, .050, .054, .052, .048, .038]
    e1 = a + d * .150
    def shaut(p):
        q = p.astype(float).copy(); an = np.arctan2(q[:, 0], q[:, 2]); bas = ss(-Y(730), -Y(808), -q[:, 1]); q[:, 1] -= bas * (.011 * np.abs(((an * 1.75 + .6) / np.pi) % 2 - 1) - .004 + .010 * np.sin(an)); pli = .0035 * np.sin(an * 5 + q[:, 1] * 60) * bas; t = tronc(q, YS, RX, RZ, None, .008, 2.15) - pli
        m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1).astype(F); r = m.astype(float); ep = cap(m, V3(.012, Y(494), -.008), a + V3(-.008, -.004, 0), .020, .032); mc = cap(m, a + V3(-.008, -.002, 0), e1 + d * .06, .031, .041); lo = (r - e1) @ d + .006 * np.sin(np.arctan2(r[:, 2], (r - e1) @ pd) * 2 + .7); mc = np.maximum(mc, lo); return U(U(t, ep, .030), mc, .022)
    haut = volume('haut', shaut, (-.30, Y(860), -.11), (.30, Y(440), .11), .0055, 1500, NOIR, ['bassin', 'colonne', 'torse', 'epaule_G', 'bras_G', 'epaule_D', 'bras_D'], dur=.028, plume=.45); M.append(haut)
    # ── bras : peau, bande, puis l'encre en dents de scie ──
    LB = np.linalg.norm(b - a) + np.linalg.norm(w - b); tb = lambda q: (q - .10) / (np.linalg.norm(b - a) - .10 + .09)
    def pb(c):
        c.fond(PEAU); c.forme([(60, -.05), (130, -.05), (120, .5), (70, .5)], PEAU3); c.forme([(-160, -.05), (-60, -.05), (-70, .5), (-150, .5)], PEAU2, a=.8); c.forme([(-185, tb(.150)), (185, tb(.150)), (185, tb(.176)), (0, tb(.186)), (-185, tb(.172))], PEAU2, a=.8)
        c.forme([(-185, tb(.205)), (-60, tb(.235)), (60, tb(.21)), (185, tb(.24)), (185, tb(.275)), (60, tb(.25)), (-60, tb(.275)), (-185, tb(.245))], BAND, a=.55)
        c.forme([(-185, tb(.330)), (-160, tb(.352)), (-118, tb(.322)), (-96, tb(.345)), (-62, tb(.326)), (-30, tb(.360)), (-4, tb(.332)), (24, tb(.352)), (58, tb(.318)), (92, tb(.362)), (128, tb(.328)), (160, tb(.350)), (185, tb(.330)), (185, 1.1), (-185, 1.1)], NOIR); c.forme([(30, tb(.40)), (110, tb(.38)), (120, 1.05), (40, 1.05)], NOIR2, a=.8)
    m = facettes(tuyau('bras_G', [a + d * .10, b, b + nz(w - b) * .09], [(0, .018, .018), (tb(.14), .026, .026), (tb(.25), .0265, .027), (tb(.34), .028, .028), (tb(.425), .031, .030), (1, .020, .020)], pb, ['bras_G', 'avant_G'], n=10, anneaux=10, net=.7, dur=.03, plume=.45)); M += [m, reflet(m)]
    # ── mains : une seule masse d'encre, large et pleine, depuis l'avant-bras ; elle ne se fend en trois pointes que vers le bas ──
    o = pd; aa = np.array([375., 342.]); ua = nz(np.array([-85., 265.])); na = np.array([-ua[1], ua[0]]); kb = K / 1.4
    ma = lambda L_: [(float((np.array(q_) - aa) @ na) * kb, .140 + float((np.array(q_) - aa) @ ua) * kb) for q_ in L_]
    for g in 'GD': s.os('griffe_' + g, 'avant_' + g, s.P['avant_' + g], s.B['avant_' + g])
    CM = ma([(262, 625), (238, 660), (200, 780), (150, 872), (108, 965), (80, 1080), (62, 1200), (56, 1262), (72, 1312), (120, 1425), (124, 1330), (140, 1262), (150, 1300), (152, 1372), (176, 1425), (276, 1537), (240, 1440), (230, 1330), (228, 1200), (240, 1120), (262, 1070), (290, 1112), (330, 1242), (344, 1170), (327, 1060), (306, 960), (303, 862), (326, 722), (314, 625)])
    CM = [(x_ + max(0, y_ - .40) * .07, y_) for x_, y_ in CM]
    def pmn(c): c.fond(NOIR); c.forme([(.30, .02), (.42, .02), (.30, .60), (.24, 1.0), (.16, .70)], NOIR2); c.forme([(.62, .2), (.80, .38), (1.02, .60), (1.02, .75), (.72, .50)], NOIR2)
    m = gonfle('main_G', CM, .074, (a, o, d), pmn, ['bras_G', 'griffe_G'], pas=.026, larg=.034, courbe=lambda q: np.maximum(0, q[:, 1] - .41) * .44 - .05 * ss(.0, -.10, q[:, 0]) * ss(.45, .7, q[:, 1]), dur=.04, plume=.4); M += [m, reflet(m)]
    # ── bermuda ──
    def pj(c):
        c.fond(JEAN); c.forme([(14, -.05), (100, -.05), (120, .5), (96, 1.05), (52, 1.05), (30, .5)], '#4e6090'); c.forme([(-180, -.05), (-62, -.05), (-30, .5), (-58, 1.05), (-180, 1.05)], JEAN2); c.forme([(-24, 1.05), (30, .70), (84, 1.05)], JEAN2); c.forme([(100, .62), (150, .50), (170, 1.05), (104, 1.05)], JEAN2)
        c.ligne([(12, .05), (22, .27), (72, .32)], 11, JEAN4); c.ligne([(104, -.05), (112, .5), (100, 1.0)], 5, JEAN3); c.ligne([(178, .14), (142, .15), (142, .36), (160, .43), (178, .36)], 8, JEAN4)
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']; pj_ = lambda px, py, z=0: V3(X(px), Y(py), z)
    m = tuyau('jean_G', [pj_(787, 806, .002), pj_(797, 918, .002), pj_(816, 996, .002), pj_(832, 1098, .002)], [(0, .040, .050), (.38, .053, .054), (.64, .047, .051), (.80, .050, .053), (.90, .060, .058, .004), (1, .050, .050)], pj, ['bassin', 'cuisse_G'], n=12, anneaux=9, net=.95, dur=.04, plume=.45, module=lambda t, a_: 1 + (.07 * np.cos(np.radians((a_ - 90) * 2)) + .03 * np.cos(np.radians(a_ * 3 + 40))) * ss(.6, .9, t) * (1 - ss(.9, 1., t))); m.v[:, 0] = np.maximum(m.v[:, 0], .004); m = facettes(m); M += [m, reflet(m)]
    M.append(facettes(tuyau('hanches', [(0, Y(785), .002), (0, Y(912), .002)], [(0, .080, .056), (.45, .096, .058), (1, .098, .050)], lambda c: (c.fond(JEAN), c.bande(-.1, .16, JEAN2), c.forme([(-22, .30), (4, .24), (4, 1.02), (-6, 1.02)], '#5b6a98'), c.forme([(-76, .22), (-92, .22), (-90, .62), (-68, .54)], PEAU), c.ligne([(-72, .22), (-60, .62), (-32, .56)], 11, JEAN4), c.ligne([(34, .18), (42, .66), (72, .70)], 11, JEAN4), c.ligne([(-180, .17), (180, .17)], 4, JEAN3), c.trait([(178, .0), (180, .9)], 2, JEAN2)), 'bassin', n=16, anneaux=5, sq=2.3, net=.7, plume=.45)))
    for g, S, dy in ((1, 'G', 5), (-1, 'D', -4)):  # revers retroussés de travers
        m = tuyau('revers_' + S, [pj_(836, 1086, .002), pj_(839, 1146, .002)], [(0, .052, .052), (.12, .060, .058), (.80, .056, .055), (1, .046, .046)], lambda c: (c.fond(JEAN3), c.forme([(-70, -.05), (-10, -.05), (70, 1.05), (-10, 1.05)], JEAN4), c.forme([(70, -.05), (180, -.05), (180, .5), (110, .9)], JEAN), c.forme([(-180, -.05), (-110, -.05), (-90, 1.05), (-180, 1.05)], JEAN)), 'cuisse_G', n=12, anneaux=4, net=1, plume=.45, feuille='revers', module=lambda t, a_: 1 + .05 * np.cos(np.radians(a_ * 2 + 30 * dy)) + .035 * np.sin(np.radians(a_ * 3 + 20 * dy)))
        x0 = X(837); m.v[:, 1] += (m.v[:, 0] - x0) * .16 * (1 if dy > 0 else -.6) + .004 * np.sin(np.arctan2(m.v[:, 0] - x0, m.v[:, 2]) * 2 + dy); m = facettes(m); M.append(m if g > 0 else reflet(m))
    # ── jambes : peau, bandages, genou anguleux, puis la pique d'encre ──
    LJ = [(1120, 836, .041), (1143, 837, .0415), (1225, 842, .0395), (1318, 848, .034), (1346, 854, .037), (1386, 872, .0485), (1425, 874.5, .0435), (1468, 874, .037), (1639, 866, .020), (1782, 859, .010), (1920, 852, .0015)]; y0, y1 = 1120, 1920; tj = lambda py: (py - y0) / (y1 - y0)
    def pjb(c):
        c.fond(PEAU); c.bande(-.05, tj(1190), PEAU2); c.forme([(-180, tj(1185)), (-70, tj(1185)), (-70, tj(1360)), (-180, tj(1360))], PEAU2, a=.6); c.forme([(-60, tj(1335)), (70, tj(1300)), (110, tj(1330)), (-40, tj(1372))], PEAU2, a=.6); c.forme([(60, tj(1370)), (150, tj(1352)), (150, tj(1420)), (80, tj(1425))], PEAU3, a=.7)
        c.forme([(-185, tj(1428)), (-150, tj(1448)), (-120, tj(1420)), (-92, tj(1440)), (-66, tj(1412)), (-44, tj(1428)), (-16, tj(1418)), (14, tj(1450)), (34, tj(1424)), (60, tj(1462)), (92, tj(1430)), (124, tj(1456)), (150, tj(1424)), (185, tj(1428)), (185, 1.1), (-185, 1.1)], NOIR); c.forme([(20, tj(1480)), (110, tj(1480)), (80, 1.05), (40, 1.05)], NOIR2, a=.8)
    m = tuyau('jambe_G', [pj_(850, y0, .003), pj_(850, y1, .003)], [(tj(y_), r_, r_ * (1.04 if y_ < 1346 else .90), (x_ - 850) * K, .003 * (1386 < y_ < 1500)) for y_, x_, r_ in LJ], pjb, ['cuisse_G', 'jambe_G'], n=12, anneaux=10, net=.9, dur=.03, plume=.45); m = facettes(m); M += [m, reflet(m)]
    # bandages : des bandes jetées en biais, qui laissent voir la peau entre elles
    for g, S, BD in ((1, 'G', ((1196, 1226, .20, 0), (1218, 1244, .05, .0015), (1262, 1288, -.66, 0), (1296, 1303, -.74, 0))), (-1, 'D', ((1182, 1212, -.05, 0), (1206, 1232, .12, .0015), (1266, 1298, .85, 0)))):
        for i, (p0, p1, pen, e_) in enumerate(BD):
            pc = lambda py: V3(np.interp(py, [1120, 1318], [X(836), X(848)]), Y(py), .003); r = np.interp((p0 + p1) / 2, [1143, 1225, 1318], [.0415, .0395, .034]); m = tuyau('bande_' + S, [pc(p0), pc(p1)], [(0, r + .0040 + e_, r + .0056 + e_), (.5, r + .0062 + e_, r + .0078 + e_), (1, r + .0036 + e_, r + .0052 + e_)], lambda c: (c.fond(BAND), c.forme([(60, -.05), (185, -.05), (185, 1.05), (110, 1.05)], BAND2, a=.55), c.forme([(-185, .72), (0, .80), (185, .70), (185, 1.05), (-185, 1.05)], '#dcb5a3', a=.8), c.ligne([(-180, .45), (-40, .40), (60, .48), (180, .42)], 1.6, BAND2)), 'cuisse_G', n=12, anneaux=3, net=1, plume=.10, feuille='bande'); m.v[:, 1] += (m.v[:, 0] - pc(p0)[0]) * pen * (-1 if g < 0 else 1) + m.v[:, 2] * .10 * (-1) ** i; m = facettes(m, 40); M.append(m if g > 0 else reflet(m))
    # ── ce qui ne sort que quand elle attaque (os repliés dans le modèle) ──
    # 1. la gueule : tout le bas du visage s'ouvre en un sourire de travers, deux rangées de longues dents serrées
    s.os('gueule', 'tete', (0, 1.62, .02), (0, 1.62, .12)); FOND, DENT, DENT2, OMD = '#1a0d18', '#ecd9cf', '#fbeee4', '#b58d92'
    LH = lambda x: np.interp(x, [0, .15, .30, .47, .62, .78, .97], [.86, .81, .705, .605, .515, .42, .285]); LB_ = lambda x: np.interp(x, [0, .15, .25, .40, .55, .70, .82, .91, .97], [.88, .835, .905, .955, .955, .905, .77, .58, .30])
    def pgu(c):
        xs = np.linspace(-.05, 1.05, 45); xm = np.linspace(.15, .97, 45); c.fond(NOIR3)
        c.forme([(-.05, 1.1), *[(x, LB_(x) + .010) for x in xs], (1.05, 1.1)], Q0); c.forme([*[(x, LB_(x) - .01) for x in xm], *[(x, LB_(x) + .022 + .018 * math.sin(math.pi * (x - .15) / .82)) for x in xm[::-1]]], PEAU)
        c.forme([*[(x, LH(x) - .012) for x in xm], *[(x, LB_(x) + .004) for x in xm[::-1]]], FOND)
        N = 12; e = .165 + .79 * np.linspace(0, 1, N + 1) ** .94
        def dent(x0, x1, h0, h1, k, col, col2):  # une dent bombée : base ronde, pointe effilée
            m_ = (x0 + x1) / 2; w_ = (x1 - x0) / 2; H = h1 - h0; pt_ = [(-.55, .02), (0, -.06), (.55, .02), (.92, .22), (.86, .46), (.45, .76), (.05, 1), (-.40, .74), (-.86, .44), (-.92, .22)]; c.forme([(m_ + a_ * w_, h0 + H * k * b_ + (LH(m_ + a_ * w_) - LH(m_)) * (1 - max(0, b_)) * .9) for a_, b_ in pt_], col); c.forme([(m_ + a_ * w_, h0 + H * k * b_ + (LH(m_ + a_ * w_) - LH(m_)) * (1 - max(0, b_)) * .9) for a_, b_ in ((-.5, .06), (0, .0), (.1, .5), (-.1, .7), (-.7, .4))], col2)
        for i in range(N + 1):  # rangée du bas, plantée entre celles du haut
            x_ = e[i]; w_ = (e[min(N, i + 1)] - e[max(0, i - 1)]) / (4 if 0 < i < N else 2.6); h_ = LB_(x_) - LH(x_); c.forme([(x_ - w_ * 1.15, LB_(x_ - w_) + .004), (x_ - w_ * .55, LB_(x_) - h_ * .34), (x_, LB_(x_) - h_ * .74), (x_ + w_ * .55, LB_(x_) - h_ * .34), (x_ + w_ * 1.15, LB_(x_ + w_) + .004)], OMD if i % 2 else '#d3b3ae'); c.forme([(x_ - w_ * .9, LB_(x_ - w_) + .004), (x_ - w_ * .4, LB_(x_) - h_ * .32), (x_ - w_ * .05, LB_(x_) - h_ * .66), (x_ + w_ * .1, LB_(x_) + .004)], DENT)
        for i in range(N): dent(e[i] + .0015, e[i + 1] - .0015, LH((e[i] + e[i + 1]) / 2), LB_((e[i] + e[i + 1]) / 2), .72 if i % 3 else .80, FOND, FOND); dent(e[i] + .0045, e[i + 1] - .0045, LH((e[i] + e[i + 1]) / 2), LB_((e[i] + e[i + 1]) / 2), .68 if i % 3 else .76, DENT, DENT2)
        c.trait([(.60, .36), (.66, .235), (.76, .16), (.90, .115)], 5.5, DENT, plein=(1, .55, .8, .35)); c.trait([(.60, .37), (.625, .30), (.655, .25)], 7, DENT, plein=(.9, .6, .1))
    az_ = np.linspace(-74, 74, 27); ty = np.linspace(0, 1, 15); v = []
    for t_ in ty:
        for a_ in az_:
            y_ = 1.715 - t_ * .180; p = surf_tete(a_, max(y_, 1.592)); k_ = max(0, (1.592 - y_) / .057); p = p * [1 - .50 * k_, 1, 1 - .10 * k_]; v.append(V3(p[0] * 1.04, y_ - .012 * ss(.4, 1, t_) * math.cos(math.radians(a_)), p[2] + .008 + .010 * math.sin(math.pi * min(1, t_ * .9)) * math.cos(math.radians(a_))))
    v = np.array(v); n_ = len(az_); f = [t for i in range(len(ty) - 1) for j in range(n_ - 1) for t in ((i * n_ + j, (i + 1) * n_ + j, (i + 1) * n_ + j + 1), (i * n_ + j, (i + 1) * n_ + j + 1, i * n_ + j + 1))]; uv = np.array([((a_ + 74) / 148, t_) for t_ in ty for a_ in az_]); m = Morceau('gueule', v, f, None, uv, (.26, .19), pgu, 'gueule', plume=.0, a=(0, 1), dens=2.4)
    if (m.n[:, 2]).sum() < 0: m.f = m.f[:, ::-1]; m.n = norm_l(m.v, m.f)
    m.n = nz(m.n * [.35, .2, .3] + [0, .35, .8]); M.append(m)
    # 1 bis. les entailles et l'encre rose : la frange est doublée d'une peau marquée, la mèche de la tempe et le haut portent des taches en relief
    BORD_, ENT, RO, RO2 = '#7a3146', '#3b1a28', '#c9748a', '#e6a3aa'
    def pfa(c):
        pfr(c); bi = lambda u, t, L_, e_, col: c.forme([(u - L_ / 2, t + .020 - e_), (u - L_ * .2, t + .012 - e_), (u + L_ / 2, t - .022), (u + L_ * .2, t - .008 + e_)], col)
        c.forme([(.51, .615), (.33, .635), (.25, .650), (.27, .672), (.36, .680), (.38, .715), (.51, .735)], BORD_); c.forme([(.51, .615), (.37, .632), (.30, .655), (.40, .664), (.51, .660)], ENT)
        for q_ in ((.20, .735, .26, .0035, ENT), (.36, .72, .16, .003, ENT), (.17, .855, .13, .008, ENT), (.26, .885, .20, .013, BORD_), (.25, .882, .15, .009, ENT), (.12, .68, .06, .004, ENT), (.22, .665, .05, .003, ENT), (.30, .80, .07, .003, ENT)): bi(*q_)
        c.forme([(.51, .10), (.30, .14), (.22, .17), (.30, .20), (.34, .235), (.51, .30)], BORD_); c.forme([(.51, .14), (.38, .165), (.33, .19), (.51, .215)], ENT)
        for q_ in ((.20, .20, .24, .008, ENT), (.27, .255, .17, .004, ENT), (.16, .115, .10, .006, ENT), (.27, .095, .09, .005, ENT), (.34, .27, .10, .007, BORD_), (.13, .165, .06, .003, ENT)): bi(*q_)
    M.append(Morceau('frange_att', Hc + (FR.v - Hc) * 1.016, FR.f, FR.n, FR.uv, FR.taille, pfa, 'gueule', plume=.4, a=(0, 1), dur=.02))
    prs = lambda c: (c.fond(RO), c.forme([(.05, -.05), (.5, -.05), (.35, 1.05), (.1, 1.05)], RO2)); goutte = lambda x, y, r, L_: [(x - r, y), (x - r * .7, y + r * .8), (x + r * .3, y + r), (x + r, y + r * .3), (x + r * .85, y - r * .6), (x + r * .50, y - r * .95), (x + r * .34, y - L_ * .62), (x + r * .60, y - L_ * .82), (x + r * .55, y - L_ * .95), (x + r * .15, y - L_), (x - r * .25, y - L_ * .90), (x - r * .18, y - L_ * .5), (x - r * .55, y - r * .9)]
    for (px, py), r_, L_ in (((352, 690), .017, .098), ((392, 668), .013, .040), ((322, 706), .009, .055)): x_, y_ = X(T(px, py)[0]), Y(T(px, py)[1]); M.append(gonfle('rose', goutte(0, 0, r_, L_), .014, ((x_, y_, surf(x_, y_) + .006), (1, 0, 0), (0, 1, 0)), prs, 'gueule', pas=.02, larg=.006, plume=.3))
    s.os('tache_T', 'ch_tempe_D0', (-.13, 1.60, .06), (-.13, 1.55, .06)); s.os('tache_H', 'torse', (0, 1.36, .05), (0, 1.40, .06))
    for (px, py), L_, e_, col in (((432, 770), .046, .0055, ENT), ((456, 800), .034, .0040, ENT), ((440, 838), .036, .0090, BORD_), ((446, 836), .028, .0050, ENT)): x_, y_ = X(T(px, py)[0]), Y(T(px, py)[1]); M.append(gonfle('entaille', [(-L_ * .25, -L_ / 2), (-L_ * .25 + e_ * 2, -L_ * .3), (L_ * .25, L_ / 2), (L_ * .25 - e_ * 2, L_ * .3)], .004 if col == ENT else .002, ((x_ + .010, y_, .066), (1, 0, -.35), (0, 1, 0)), col, 'tache_T', pas=.03, larg=.002, plume=0))
    for x_, y_, r_, L_ in ((-.024, 1.412, .013, .024), (.006, 1.396, .012, .062), (.044, 1.402, .005, .010)): M.append(gonfle('rose', goutte(0, 0, r_, L_), .010, ((x_, y_, .064), (1, 0, 0), (0, 1, -.13)), prs, 'tache_H', pas=.02, larg=.006, plume=.3))
    # 2. les épines : deux grandes cornes courbes et une petite, larges à la base, derrière l'épaule gauche
    s.os('dard0', 'torse', (.06, 1.38, -.05), (.20, 1.60, -.12)); pn = lambda c: (c.fond(NOIR), c.forme([(.35, -.05), (.52, -.05), (.95, 1.05), (.80, 1.05)], NOIR2)); kd = .00125; dc = lambda L_: [((x - 865) * kd, (345 - y) * kd) for x, y in L_]
    for ct_, ep_, z_ in (([(832, 372), (845, 300), (826, 232), (858, 190), (900, 148), (950, 98), (1015, 62), (960, 124), (918, 190), (896, 262), (888, 330), (884, 378)], .066, -.075), ([(925, 384), (936, 330), (985, 292), (1060, 270), (1160, 258), (1080, 284), (1010, 316), (968, 362), (956, 400)], .054, -.06), ([(905, 440), (960, 430), (1062, 438), (990, 452), (945, 492), (926, 480)], .040, -.05)): M.append(gonfle('dard', dc(ct_), ep_, ((.075, 1.415, z_), nz(V3(1, 0, -.42 if z_ < -.07 else -.12)), (0, 1, -.10)), pn, 'dard0', pas=.030, larg=.024, plume=.4, courbe=lambda q: -.35 * np.maximum(0, np.linalg.norm(q, axis=1) - .08) ** 1.5))
    # 3. le bras droit : dès le coude l'encre devient une lame énorme, dentelée, au liseré rouge ; sa base est aussi large que le buste
    aD, dD, oD = s.P['avant_D'], s.d * [-1, 1, 1], pd * [-1, 1, 1]; s.os('lame_D', 'bras_D', aD, aD + oD * .6); kl = .00132; f2 = nz(np.array([-65., 230.])); g2 = np.array([-f2[1], f2[0]]); lp = lambda x, y: ((np.array([x - 626., y - 690.])) @ g2 * kl, (np.array([x - 626., y - 690.])) @ f2 * kl)
    CL = [(15, 165), (62, 232), (100, 285), (195, 385), (255, 432), (330, 474), (404, 494), (372, 530), (366, 580), (388, 622), (415, 640), (450, 634), (485, 612), (512, 645), (560, 660), (606, 622), (664, 640), (640, 735), (610, 795), (560, 822), (470, 842), (360, 820), (440, 806), (515, 782), (430, 770), (385, 756), (320, 724), (392, 708), (335, 672), (285, 628), (232, 575), (178, 500), (118, 410), (68, 310)]; ct = np.array([lp(*p_) for p_ in CL]); c0, c1 = ct.min(0), ct.max(0); u_ = lambda *L_: [((lp(x, y)[0] - c0[0]) / (c1[0] - c0[0]), 1 - (lp(x, y)[1] - c0[1]) / (c1[1] - c0[1])) for x, y in L_]
    def plm(c):
        c.fond(NOIR); c.forme(u_((0, 140), (110, 290), (200, 385), (230, 420), (205, 470), (200, 545), (170, 510), (110, 410), (55, 300)), '#7c2a3a'); c.forme(u_((58, 262), (100, 312), (106, 372), (84, 330)), '#3a1826'); c.forme(u_((112, 318), (182, 392), (170, 412), (122, 398)), NOIR3); c.forme(u_((126, 412), (186, 426), (182, 496), (150, 456)), NOIR3)
        c.ligne(u_((15, 165), (68, 310), (118, 410), (178, 500), (232, 575)), 11, '#e2485a'); c.ligne(u_((15, 165), (62, 232), (100, 285), (195, 385)), 8, '#b43a4c'); c.ligne(u_((15, 165), (40, 235)), 16, '#ff5a5e'); c.ligne(u_((325, 625), (358, 664)), 5, '#8c3a52')
        c.forme(u_((236, 446), (300, 492), (316, 512), (290, 512), (262, 486)), '#8c3a52'); c.forme(u_((224, 492), (246, 488), (252, 512), (236, 524), (222, 512)), '#8c3a52'); c.forme(u_((264, 552), (278, 556), (274, 572), (262, 568)), '#8c3a52'); c.forme(u_((410, 652), (560, 672), (650, 650), (600, 730), (500, 742)), NOIR2)
    LP = lambda L_, z_, ep_, pt_, **k_: M.append(gonfle('lame', np.array([lp(*p_) for p_ in L_]), ep_, (aD + dD * -.045 + V3(0, 0, z_), oD, dD), pt_, 'lame_D', **k_))
    LP(CL, 0, .125, plm, pas=.040, larg=.075, plume=.5, brille=.2)
    for sg in (1, -1):  # l'encre rose qui colle à la lame, des deux côtés
        for L_ in ([(204, 392), (226, 388), (244, 412), (248, 434), (228, 432), (212, 412)], [(216, 446), (232, 444), (238, 460), (222, 466)], [(240, 588), (266, 584), (272, 612), (262, 640), (242, 632)], [(262, 624), (292, 622), (312, 652), (304, 700), (292, 722), (290, 676), (276, 668)]): LP(L_, sg * .036, .030, prs, pas=.03, larg=.008, plume=.35, feuille='rose')
    # 3 bis. l'autre main : grosse patte à facettes, poignet cassé, larges doigts en pointe
    s.os('patte_G', 'avant_G', s.P['avant_G'], s.B['avant_G']); kp = .00142; aG = s.P['avant_G']; pp_ = lambda L_: [((x - 1172) * kp, (y - 412) * kp) for x, y in L_]
    def ppt(c): c.fond(NOIR); c.forme([(.42, -.05), (.70, -.05), (.58, .55), (.62, 1.05), (.44, 1.05)], NOIR2)
    pdo = lambda c: (c.fond('#1f2943'), c.forme([(.5, -.05), (1.05, -.05), (1.05, .8), (.62, 1.05)], NOIR))
    for L_, z_, ep_, av in (([(1096, 392), (1140, 374), (1214, 384), (1226, 480), (1238, 566), (1214, 640), (1150, 668), (1088, 640), (1066, 580), (1108, 530), (1128, 470), (1118, 430)], 0, .115, 0), ([(1176, 560), (1214, 552), (1244, 588), (1256, 645), (1240, 705), (1212, 775), (1202, 706), (1166, 672), (1162, 612)], -.030, .075, .10), ([(1080, 540), (1118, 572), (1140, 612), (1130, 666), (1098, 696), (1102, 746), (1092, 800), (1064, 748), (1048, 690), (1056, 610)], .045, .075, .16), ([(1030, 612), (1062, 604), (1062, 690), (1044, 756), (1020, 700)], -.035, .050, .05), ([(1086, 570), (1090, 632), (1050, 640), (1016, 655), (984, 706), (974, 785), (942, 694), (962, 640), (1004, 588), (1050, 566)], .012, .070, .12)):
        M.append(gonfle('patte', pp_(L_), ep_, (aG + V3(0, 0, z_), pd, s.d), ppt if av == 0 or av == .05 else pdo, 'patte_G', pas=.034, larg=.030, seuil=12, plume=.45, courbe=lambda q, av=av: av * np.maximum(0, q[:, 1] - .20) ** 1.3 * -1.0))
    # 4. la queue gonflée : une masse à plusieurs pointes qui se dresse derrière le corps et se recourbe ; elle remplace la chevelure pendante
    kq = .00132; vq = nz(V3(0, 1, -.42)); hq = nz(V3(1, 0, -.22)); aq = math.radians(-14); q3 = lambda L_, e=0.: [V3(.0, 1.22, -.17) + hq * ((x - 850) * math.cos(aq) - (440 - y) * -math.sin(aq)) * kq + vq * ((440 - y) * math.cos(aq) + (x - 850) * math.sin(aq)) * kq + np.cross(hq, vq) * (e[i_] if np.ndim(e) else e) for i_, (x, y) in enumerate(L_)]; nq = nz(np.cross(hq, vq))
    O_ = [(800, 330), (905, 285), (1050, 212), (1220, 165), (1360, 205), (1475, 285), (1540, 395), (1556, 520), (1500, 612), (1368, 714), (1316, 600), (1386, 588)]; I_ = [(860, 560), (960, 566), (1062, 536), (1200, 486), (1300, 428), (1372, 398), (1422, 470), (1440, 556), (1426, 620), (1394, 652), (1352, 604), (1384, 592)]; PO, PI_ = np.array(q3(O_)), np.array(q3(I_)); Pm = (PO + PI_) / 2
    e = chaine('panache', 'torse', [Pm[1], Pm[3], Pm[5], Pm[7], Pm[9]], raide=95, amorti=6, max=.30, poids=.12)
    def ppa(c): c.fond(Q3); c.degrade(-.02, .30, Q0, .95, 0.); c.forme([(.30, .12), (.40, .30), (.36, .48), (.42, .56), (.51, .6), (.51, .1)], Q1, a=.7); c.forme([(-.05, .30), (.05, .34), (.07, .52), (.05, .74), (-.05, .78)], QO); c.forme([(-.05, .60), (.20, .64), (.12, .76), (.25, .80), (-.05, .84)], QO); c.forme([(.44, .44), (.40, .56), (.45, .74), (.51, .76), (.51, .44)], QF); c.degrade(.82, 1., '#b54e4c', 0., .9); c.forme([(.60, .1), (.70, .3), (.66, .6), (.58, .5)], Q1); c.forme([(.80, .1), (.88, .3), (.84, .6), (.78, .5)], Q1)
    M.append(pan('panache', PO, PI_, [.04, .08, .11, .12, .12, .11, .10, .08, .07, .05, .03, .002], nq, ppa, ('chaine', e), n=32, net=.6, dos=1., prof=PRO, arr=ARR, plume=.6, taille=(.62, 2.2), dens=.4))
    FL = [  # longues flammes qui quittent la masse, chacune à sa profondeur
        ([(960, 262), (1090, 185), (1165, 120), (1206, 34)], [(1130, 330), (1235, 220), (1226, 130), (1212, 34)], [.06, .07, .045, .002], (0, .02, .05, .09), (Q3, QO, .62), 1),
        ([(1150, 215), (1270, 128), (1370, 112), (1500, 224)], [(1240, 330), (1330, 236), (1400, 196), (1492, 228)], [.07, .08, .05, .002], (.02, .06, .10, .10), (Q3, QO, .42), 1),
        ([(1330, 330), (1470, 262), (1550, 330), (1590, 520)], [(1400, 430), (1470, 330), (1530, 380), (1584, 522)], [.06, .06, .035, .002], (-.05, -.09, -.13, -.17), (QF, QO, .35), 2),
        ([(960, 420), (1080, 470), (1190, 500), (1330, 500)], [(930, 520), (1040, 566), (1150, 560), (1326, 506)], [.06, .07, .045, .002], (.04, .10, .15, .20), (Q3, QO, .6), 0),
        ([(960, 250), (1080, 200), (1200, 235), (1330, 300)], [(1000, 380), (1110, 330), (1210, 310), (1326, 306)], [.07, .07, .045, .002], (-.06, -.13, -.20, -.29), (Q2, QO, .5), 1),
        ([(1020, 380), (1150, 400), (1260, 430), (1400, 380)], [(1000, 500), (1130, 510), (1260, 490), (1396, 386)], [.06, .07, .045, .002], (-.06, -.14, -.21, -.27), (Q1, Q3, .5), 0),
        ([(700, 330), (640, 480), (610, 620), (640, 745)], [(900, 420), (930, 540), (800, 650), (650, 742)], [.05, .06, .05, .002], (-.02, 0, .02, .03), (Q1, Q2, .5), 0)]
    for i, (o_, i_, ep_, z_, co_, j_) in enumerate(FL): M.append(pan(f'pp{i}', q3(o_, z_), q3(i_, z_), ep_, nq, pl(*co_), ('chaine', [e[j_]]), n=9, net=.45, dos=1., prof=PLI, feuille=f'pp{i}', plume=.5))
    V_ = dict(trait=NOIR3, oeil=dict(x=.150, y=.622, l=.170, h=.150, iris='#ead8cb', pupille='#0d1422', rx=.36, ry=2.1, forme='fente', repos=.60, t=.0006, blanc='#ead8cb', iy=-.02, vers=-.04, pli=0, ombre=0, queue=-.20, bas=[0, 0, 0, 0, 0]), oeilD=dict(non=1), base=dict(c=.1, w=1., iris=.42), bouche=dict(non=1))
    return s, M, dict(nom='Fen', visage=V_, chaines=list(ch.values()), souples=sou, encre=ENCRE)

def replie(f, noms, k=.001):
    """Os rangés au repos : leur échelle dans le modèle est presque nulle ; le jeu la remet à 1 pour les sortir."""
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); r = b[20 + n:]
    for o in j['nodes']:
        if o['name'] in noms: o['scale'] = [k] * 3
    j = json.dumps(j, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(j) + len(r)) + struct.pack('<II', len(j), 0x4E4F534A) + j + r)

if __name__ == '__main__':
    f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', '..', 'res', 'perso', 'fen.glb'); s, M, x = fabrique(); assemble_perso(s, M, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, f, 2048, x['encre']); replie(f, ('gueule', 'dard0', 'lame_D', 'panache0', 'patte_G', 'tache_T', 'tache_H'))
