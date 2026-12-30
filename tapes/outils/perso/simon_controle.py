"""Simon sous contrôle : tout noir, regard vide (une tache d'encre), frange qui mange un œil, étoile à l'oreille, pull à col montant, sangles croisées, treillis bouffant, bottes à plateforme, hache.
Fabrique : python tapes/outils/perso/simon_controle.py [sortie.glb]   (ateliers communs lus dans requiem/outils)"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, next(q for q in (os.path.join(ICI, '..', '..', '..', 'requiem', 'outils'), '/home/user/paper-afterbell/requiem/outils') if os.path.isdir(q)))
from trait import *
from trait import _cub
import importlib.util as _iu  # l'atelier papier de yiero.py (à côté de ce fichier), pas celui de requiem
_f = next(q for q in (os.path.join(ICI, 'yiero.py'), '/home/user/paper-afterbell/tapes/outils/perso/yiero.py') if os.path.isfile(q)); _s = _iu.spec_from_file_location('papier_yiero', _f); _m = _iu.module_from_spec(_s); _s.loader.exec_module(_m); bombe = _m.bombe
from corps import boite_main
ENCRE = '#050406'; NOIR, PEAU, PULL, SANGLE, CEINT, TREIL, BOTTE, SEM = '#0a0a0c', '#d2d1d6', '#313136', '#101013', '#151518', '#29292d', '#0f0f12', '#09090b'; ACIER, MANCHE, SANG, SANG2 = '#6f7078', '#1a171a', '#6e1019', '#3d0a10'

def sang(c, g, n, A, T, k=1., pente=16):
    """Coulures et gouttes sèches, toutes dans le même sens, comme sur le dessin."""
    r = np.random.default_rng(g)
    for _ in range(max(1, n // 9)): a, t = r.uniform(*A), r.uniform(*T); w, h = r.uniform(9, 20), r.uniform(.05, .13); c.forme([(a - w, t), (a, t - h * .5), (a + w * .8, t - h * .1), (a + w, t + h * .6), (a + w * .2, t + h), (a - w * .6, t + h * .5)], SANG2, True, a=.42)
    for i in range(n):
        a, t = r.uniform(*A), r.uniform(*T); l = r.uniform(.03, .10) * k
        if i % 3: c.trait([(a, t), (a + pente * l * 5, t + l * .5), (a + pente * l * 11, t + l)], r.uniform(4, 9), SANG, (.35, 1, .3), a=.86)
        else: c.trait([(a, t), (a + 1.5, t + .012), (a + 3, t + .022)], r.uniform(5, 8), SANG, (.8, 1, .8), a=.9)

def griffes(c, g, n, A, T, col=('#0d0d10', '#121216', '#46474d'), l=(.03, .11), pente=34):
    """Tissu usé : des coups de plume serrés, presque tous dans le même sens."""
    r = np.random.default_rng(400 + g)
    for i in range(n):
        a, t = r.uniform(*A), r.uniform(*T); h = r.uniform(*l); s = r.normal(pente, 16) * h * 6; k = r.uniform(-4, 4); c.trait([(a, t), (a + s * .5 + k, t + h * .5), (a + s, t + h)], r.uniform(1.2, 3.4), col[i % len(col)], (.05, 1, .05), a=r.uniform(.45, .95))

def plans(c, g, n, A, T, cl, so, l=(.07, .16), larg=26):
    """Tissu raide : de longs plis cassés en V, un pan clair et un pan sombre de part et d'autre, des hachures parallèles dans l'ombre."""
    r = np.random.default_rng(700 + g)
    for i in range(n):
        a, t = r.uniform(*A), r.uniform(*T); s = 1 if i % 3 else -1; w, h = r.uniform(.8, 1.7) * larg, r.uniform(*l); q0, q1, q2 = (a - s * w, t - h * .75), (a, t), (a + s * w * r.uniform(.5, 1.), t + h * r.uniform(.25, .9))
        c.forme([q0, q1, q2, (a + s * w * .1, t + h * 1.0), (a - s * w * .5, t + h * .1)], so, False, a=.85); c.forme([q0, (a + s * w * .2, t - h * .75), q2, q1], cl, False, a=.55); c.trait([q0, q1], r.uniform(3., 5.), '#08080a', (.05, 1)); c.trait([q1, q2], r.uniform(2.4, 4.), '#08080a', (1, .05))
        for j_ in range(6): e = j_ / 6; x, y = q0[0] + (q1[0] - q0[0]) * e, q0[1] + (q1[1] - q0[1]) * e; c.trait([(x, y), (x + s * w * .10, y + h * r.uniform(.25, .55))], r.uniform(1.2, 2.2), '#08080a', (1, .05), a=.85)

def loft(nom, x0, z0, L, z, w, bas, haut, peint, att, sq=4., n=18, **k):
    """Forme posée le long du pied : sections (largeur, dessous, dessus)."""
    an = np.radians(np.linspace(-180, 180, n + 1)); m = n + 1; vs, us = [], []; e = np.abs(np.cos(an)) ** sq + np.abs(np.sin(an)) ** sq; q = e ** (-1 / sq)
    for i in range(len(z)): hh = (haut[i] - bas[i]) / 2; vs.append(np.stack([x0 + np.sin(an) * q * w[i], bas[i] + hh + np.cos(an) * q * hh, np.full(m, z0 + z[i] * L)], 1)); us.append(np.stack([np.full(m, z[i]), np.linspace(0, 1, m)], 1))
    v, uv = np.concatenate(vs), np.concatenate(us); f = [t for i in range(len(z) - 1) for j in range(n) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))]
    for i in (0, len(z) - 1): k0 = len(v); v = np.vstack([v, v[i * m:i * m + n].mean(0)]); uv = np.vstack([uv, [z[i], .5]]); f += [(k0, i * m + j, i * m + j + 1)[::1 if i == 0 else -1] for j in range(n)]
    return oriente(Morceau(nom, v, f, None, uv, (L, .3), peint, att, a=(0, 1), dur=.02, **k))

def facette(m):
    """Cassures franches : chaque triangle garde sa propre normale."""
    v = m.v[m.f].reshape(-1, 3); m.uv = m.uv[m.f].reshape(-1, 2); m.n = np.repeat(nz(np.cross(v[1::3] - v[0::3], v[2::3] - v[0::3])), 3, 0); m.v = v; m.f = np.arange(len(v)).reshape(-1, 3); return m

def gouttes(c, g, n, A, T, k=1.):
    """Éclaboussures serrées : petites gouttes et traits courts, tous dans le même sens."""
    r = np.random.default_rng(900 + g); K = 24 if A[1] - A[0] > 3 else .1
    for i in range(n): a, t = r.uniform(*A), r.uniform(*T); l = r.choice([.004, .008, .02, .035]) * k; c.trait([(a, t), (a + K * l * 4, t + l), (a + K * l * 8, t + l * 2)], r.uniform(2., 5.5), (SANG, '#821420', SANG2)[i % 3], (.7, 1, .4), a=.92)

def partage(m, col, quoi):
    """Coupe un morceau uni en deux teintes sans toucher aux normales (le contour reste d'un seul tenant)."""
    o = quoi(m.v[m.f].mean(1)); r = []
    for ok, c, x in ((~o, m.peint, ''), (o, col, '_2')):
        i, j = np.unique(m.f[ok], return_inverse=True); r.append(Morceau(m.nom + x, m.v[i], j.reshape(-1, 3), m.n[i], None, None, c, m.att, m.plume, m.brille, dur=m.dur))
    return r

def poignes(s, col):
    """La droite tient la hache ; la gauche reste crispée : phalanges cassées, jointures saillantes, doigts pointus."""
    D_ = [m for m in mains(s, col, ep=1.30) if m.nom == 'main_D']; W, m, d = s.P['main_G'], s.main, V3(*s.d); z = V3(0, 0, 1.); n = V3(-math.sin(ANG), -math.cos(ANG), 0); L = []
    for o, l in ((.33, .88), (.11, 1.), (-.12, .96), (-.33, .80)): a = W + d * m * .86 + z * o * m; b = a + d * m * .62 * l + n * m * .10 + z * o * m * .22; c = b + n * m * .56 * l + d * m * .02; e = c - d * m * .34 * l + n * m * .10; L.append((a, b, c, e))
    pa, pb, pc = W + d * m * .22 + z * m * .34, W + d * m * .62 + z * m * .62 + n * m * .22, W + d * m * .86 + z * m * .44 + n * m * .62
    def f(q):
        e = q - (W + d * m * .48); u = np.stack([e @ d, e @ n, e @ z], -1); a = box(u, (m * .06, m * .20, 0), (m * .48, m * .36, m * .42), m * .10); a = U(a, cap(q, W - d * m * .3, W + d * m * .2, m * .30, m * .33), m * .2); r = m * .150
        r = m * .124
        for A, B, C, E in L: x = np.minimum(cap(q, A, B, r * 1.05, r * 1.12), np.minimum(cap(q, B, C, r * 1.12, r * .92), cap(q, C, E, r * .92, r * .45))); a = U(a, x, r * .25)
        return U(a, U(cap(q, pa, pb, m * .20, m * .18), cap(q, pb, pc, m * .18, m * .09), m * .03), m * .08)
    lo, hi = boite_main(s); G = volume('main_G', f, lo, hi, .0040, 1300, col, ['avant_G', 'main_G', 'doigts_G', 'pouce_G'], dur=.012, plume=.8); return [G] + D_

def fabrique():
    s = rig(H=1.54, tete=.272, epaule=.136, hanche=.080, jambe=.535, bras=.226, avant=.216, main=.082, pied=.22, cou=.058); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .154, -.004); R = V3(.170, .158, .163)
    def tp(az, el, r=1.): a, e = math.radians(az), math.radians(el); return Hc + R * r * V3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
    KT = .88; m0 = len(M); b0 = len(s.n)
    # ── tête ── (bâtie à l'ancienne taille, réduite d'un bloc à la fin de la chevelure : sur le dessin, la tête et la crinière font le quart de la silhouette)
    tete = boule('tete', Hc, R, PEAU, 'tete', n=28, m=18, deforme=lambda d: np.stack([1 + .02 * np.exp(-((d[:, 1] + .25) / .35) ** 2), np.where(d[:, 1] < 0, .98, 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    # ── cheveux ── de grands éclats à facettes, en aplat presque noir (aucune strie) ; tout est bâti après la réduction de la tête
    ch = {}
    def os_ch(nom, pts, p='tete'):
        l = []; r = p
        for i in range(len(pts) - 1): o = f'{nom}{i}'; s.os(o, p, pts[i], pts[i + 1]); p = o; l.append(o)
        ch[nom] = l; return ('chaine', [r, *l])
    # étoile à l'oreille
    o = Hc + [R[0] * 1.10, -.112, .040]; M.append(extrude('etoile', [(0, .046), (.012, .013), (.048, .024), (.019, -.012), (.010, -.070), (-.011, -.016), (-.044, -.006), (-.014, .014)], .014, .004, (o, nz((1, 0, -.55)), (0, 1, 0)), lambda c: (c.fond('#26262b'), c.trait([(.52, .08), (.5, .4), (.5, .9)], 2.4, '#0c0c0f'), c.trait([(.08, .42), (.5, .42), (.94, .28)], 2.4, '#0c0c0f')), 'tete', brille=.35, plume=.7)); M.append(tuyau('anneau', [o + [-.004, .044, .002], o + [-.006, .078, .002]], [(0, .004, .004), (1, .004, .004)], '#26262b', 'tete', n=6, anneaux=2, plume=.4))
    P0 = V3(0, ny, 0)
    for m in M[m0:]:
        m.v = P0 + (m.v - P0) * KT
        if getattr(m, 'face', None) is not None: a_, y_, h_ = m.face; m.face = (a_, ny + (y_ - ny) * KT, h_ * KT)
    for i in range(b0, len(s.n)): s.pos[i] = P0 + (s.pos[i] - P0) * KT; s.bout[i] = P0 + (s.bout[i] - P0) * KT
    s.P = {n: s.pos[i] for i, n in enumerate(s.n)}; s.B = {n: s.bout[i] for i, n in enumerate(s.n)}
    # ── la chevelure ── deux coiffes de devant : « voile0 » quand il fixe (rideau sur l'œil droit, dessins 1 et 2), « vide0 » quand son regard est vide (front ouvert en triangle, dessin 3)
    PX = lambda L_: [((x - 1000) * .00087, ny + (445 - y) * .00087) for x, y in L_]; PV = lambda L_: [((x - 541) * .00054, ny + (872 - y) * .00054) for x, y in L_]
    FA = (V3(0, 0, 0), V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, 1)); Hd = P0 + (Hc - P0) * KT; Rd = R * KT; HAUTE, BASSE = '#17171b', '#0b0b0e'
    s.os('voile0', 'tete', Hd + [0, .05, 0], Hd + [0, .20, 0]); s.os('vide0', 'tete', Hd + [0, .05, 0], Hd + [0, .20, 0])
    M.append(boule('calotte', Hd + [0, .004, -.010], Rd * [1.05, 1.06, 1.05], BASSE, 'tete', n=20, m=12, deforme=lambda q: 1 - .20 * ss(.0, .16, q[:, 2] - .22 - .62 * np.maximum(q[:, 1], 0) ** 1.4 + .35 * np.maximum(-q[:, 1], 0)) * ss(-1.2, -.6, -np.abs(q[:, 1]))))
    def devant(r): return lambda x, y: Hd[2] + Rd[2] * r * np.sqrt(np.clip(1 - (x / Rd[0] / r) ** 2 - ((y - Hd[1]) / Rd[1] / r) ** 2, .0, 1))
    def eclat(nom, P, w, e, D, col=HAUTE, at='tete', cr=.25, n=0):
        """Une mèche : section en losange, arête décalée, cassures franches ; elle finit en vraie pointe."""
        P = np.asarray(P, float); m = len(P); T = nz(np.gradient(P, axis=0)); D = nz(np.broadcast_to(np.asarray(D, float), P.shape)); D = nz(D - T * (D * T).sum(1, keepdims=True)); X = np.cross(D, T); V = []
        for i in range(m - 1): V += [P[i] + X[i] * w[i], P[i] + X[i] * w[i] * cr + D[i] * e[i], P[i] - X[i] * w[i], P[i] - X[i] * w[i] * cr - D[i] * e[i] * .8]
        V.append(P[-1]); f = [(0, 2, 1), (0, 3, 2)]
        for i in range(m - 2):
            for j in range(4): a, b = i * 4 + j, i * 4 + (j + 1) % 4; f += [(a, b, b + 4), (a, b + 4, a + 4)]
        a = (m - 2) * 4; f += [(a + j, a + (j + 1) % 4, len(V) - 1) for j in range(4)]; V, f = np.array(V), np.array(f); c = V[f] - V.mean(0)
        if np.einsum('ij,ij->', np.cross(c[:, 0], c[:, 1]), c[:, 2]) < 0: f = f[:, ::-1]
        v = V[f].reshape(-1, 3); M.append(Morceau(nom, v, np.arange(len(v)).reshape(-1, 3), np.repeat(nz(np.cross(v[1::3] - v[0::3], v[2::3] - v[0::3])), 3, 0), None, None, col, at, .8))
    def masse(nom, L_, z, haut, pente=1., os_=None, zf=None, maille=.06, col=BASSE, at='tete', px=PX, dessous=True):
        a = at
        if os_: q = [np.array([*px([p])[0], z + (zf(*[np.array([v]) for v in px([p])[0]])[0] if zf else 0)]) for p in os_]; a = os_ch('ch_' + nom, q, at)
        m = bombe(nom, px(L_), FA, NOIR, a, haut, pente, zf, maille, 0, z, dessous=dessous)[0]; m.uv = m.taille = None; m.peint, m.plume = col, .8; M.append(m)
    rec = lambda k_: lambda x, y: -k_ * np.maximum(np.hypot(x, y - Hd[1]) - .12, 0)
    pt = lambda x, y, z: np.array([*PX([(x, y)])[0], z]); fr = lambda x, y, r=1.08: np.array([*PX([(x, y)])[0], float(devant(r)(*[np.array([q]) for q in PX([(x, y)])[0]])[0])])
    # les côtés et l'arrière, communs aux deux
    masse('gau1', [(900, 190), (790, 214), (700, 218), (548, 262), (668, 292), (632, 328), (760, 352), (890, 360)], -.020, .085, 1.1, [(850, 280), (720, 258), (548, 262)], rec(.25), col=HAUTE)
    masse('gau2', [(890, 300), (770, 318), (690, 352), (586, 452), (690, 430), (668, 496), (790, 446), (900, 430)], .000, .070, 1.1, [(850, 350), (710, 380), (586, 452)], rec(.35))
    masse('gau3', [(890, 370), (800, 400), (728, 470), (640, 612), (742, 550), (728, 622), (850, 512), (940, 440)], -.010, .060, 1., [(860, 410), (750, 490), (640, 612)], rec(.35))
    masse('dr2', [(1090, 210), (1170, 270), (1282, 372), (1190, 358), (1210, 420), (1120, 390), (1070, 330)], -.020, .070, 1.1, [(1120, 300), (1190, 320), (1282, 372)], rec(.35), col=HAUTE)
    masse('dr3', [(1090, 320), (1170, 390), (1240, 560), (1166, 490), (1160, 600), (1096, 480), (1060, 400)], -.015, .060, 1., [(1120, 400), (1170, 460), (1240, 560)], rec(.35))
    masse('traine', [(800, 330), (752, 480), (690, 650), (775, 600), (770, 740), (858, 640), (900, 800), (968, 660), (1030, 810), (1076, 660), (1150, 752), (1170, 620), (1262, 660), (1226, 500), (1190, 330)], -.095, .060, .8, [(1000, 400), (985, 560), (975, 700), (980, 800)], None, .08)
    for i, (az, el, l, w, tb) in enumerate(((180, 56, .18, .085, -.02), (140, 40, .20, .080, -.04), (-140, 44, .24, .085, -.01), (108, 30, .11, .060, -.03), (180, 22, .26, .090, -.06), (145, 6, .20, .080, -.10), (-145, 10, .28, .085, -.07), (112, -8, .13, .060, -.08), (-112, -2, .21, .065, -.07), (180, -18, .30, .085, -.14), (142, -24, .26, .070, -.16), (-142, -26, .30, .075, -.15))):
        a_, e_ = math.radians(az), math.radians(el); q = V3(math.sin(a_) * math.cos(e_), math.sin(e_), math.cos(a_) * math.cos(e_)); b_ = Hd + q * Rd * .70; tt = b_ + q * l + V3(0, tb, 0); m1, m2 = b_ + (tt - b_) * .36 + V3(0, .026, 0), b_ + (tt - b_) * .68 + V3(0, .020, 0); at_ = os_ch('ch_ar%d_' % i, [m1, m2, tt]); eclat('ar%d' % i, [b_, m1, m2, tt], [w * 1.05, w * 1.05, w * .62], [w * .75, w * .62, w * .36], q + [0, .6, 0], (BASSE, HAUTE)[el > 30], at_, (.25, -.3)[i % 2])
    # ── coiffe 1 : il fixe
    V1 = 'voile0'
    P = [pt(1010, 235, -.02), pt(905, 135, .010), pt(800, 20, -.005), pt(738, -92, -.030)]; eclat('pic', P, [.135, .120, .060], [.105, .080, .036], (.35, .45, 1), HAUTE, os_ch('ch_pic', P[1:], V1), -.25)   # la grande pointe
    P = [pt(905, 270, -.02), pt(800, 215, -.005), pt(672, 128, -.05)]; eclat('pic2', P, [.085, .060], [.085, .050], (.2, .5, 1), HAUTE, V1, .3)
    eclat('sommet', [pt(1015, 230, -.02), pt(1080, 160, .0), pt(1160, 165, -.01), pt(1290, 208, -.05)], [.105, .085, .045], [.105, .085, .040], (-.2, .8, 1), HAUTE, V1, .2)
    eclat('cote', [pt(1050, 230, -.01), pt(1140, 235, .010), pt(1205, 300, .0), pt(1262, 400, -.02)], [.080, .070, .036], [.090, .070, .030], (.9, .3, .6), HAUTE, V1, .2)
    eclat('epi', [pt(1040, 150, .03), pt(985, 98, .03), pt(925, 66, .01)], [.040, .022], [.035, .018], (0, .4, 1), HAUTE, V1, .2)
    # la mèche pliée : elle sort de la frange, monte, se casse
    q0, q1_, q2_, q3_ = fr(985, 250, 1.10), fr(1046, 140, 1.14), pt(1140, 62, .050), pt(1076, -48, .020); eclat('pli_a', [q0 - [0, 0, .01], q1_, q2_ + [.006, .010, 0]], [.022, .062], [.016, .040], (0, .5, 1), HAUTE, V1, .3); eclat('pli_b', [q1_ + [.020, .014, -.004], q2_ + [-.006, .004, .004], q3_], [.064, .062], [.036, .030], (0, .35, 1), HAUTE, V1, -.3)
    # le rideau : trois lames larges, plaquées sur le visage, qui finissent en pointe ; l'œil gauche reste dégagé
    B1 = lambda nom, L_, w, e, col=HAUTE, r=(1.0, 1.10, 1.10, 1.09, 1.08), at=V1, cr=.25: eclat(nom, [fr(x, y, r[i]) for i, (x, y) in enumerate(L_)], w, e, (0, .15, 1), col, at, cr)
    B1('rid4', [(900, 170), (850, 235), (836, 330), (872, 440)], [.070, .070, .052], [.050, .040, .030], BASSE); B1('rid3', [(930, 150), (890, 225), (872, 320), (905, 452)], [.060, .064, .052], [.050, .040, .030], BASSE, cr=-.2); B1('rid2', [(965, 140), (930, 220), (915, 310), (958, 424)], [.056, .062, .050], [.050, .044, .032]); B1('rid1', [(1000, 135), (980, 215), (972, 290), (1010, 372)], [.054, .060, .044], [.050, .044, .030], cr=-.25)
    B1('fr1', [(1040, 140), (1044, 210), (1040, 262), (1036, 318)], [.046, .046, .030], [.045, .036, .022]); B1('fr2', [(1075, 145), (1094, 205), (1108, 252), (1138, 300)], [.046, .044, .028], [.045, .036, .022], cr=-.2)
    eclat('fr3', [fr(1080, 160), fr(1124, 225, 1.10), pt(1160, 300, .070), pt(1168, 402, .060)], [.050, .046, .026], [.045, .036, .020], (.7, .1, .8), HAUTE, V1, .2)
    # ── coiffe 2 : le regard vide
    V2 = 'vide0'; dv = devant(1.10); k2 = dict(at=V2, px=PV, maille=.05)
    masse('ouvG', [(545, 405), (500, 480), (462, 552), (376, 712), (386, 575), (344, 664), (322, 650), (284, 806), (215, 770), (170, 600), (150, 470), (210, 330), (330, 250), (545, 240)], -.008, .040, .7, None, dv, col=HAUTE, dessous=.4, **k2); masse('ouvD', [(545, 405), (592, 480), (640, 575), (720, 712), (704, 575), (744, 640), (764, 640), (798, 775), (870, 770), (915, 600), (906, 470), (860, 330), (760, 250), (545, 240)], -.006, .040, .7, None, dv, col=HAUTE, dessous=.4, **k2)
    masse('houpG', [(330, 420), (150, 480), (83, 285), (85, 230), (57, 158), (100, 200), (90, 120), (120, 182), (182, 254), (146, 140), (207, 190), (256, 256), (306, 303), (232, 164), (335, 215), (430, 260)], -.030, .075, 1.1, None, col=HAUTE, **k2); masse('houpD', [(750, 420), (905, 470), (958, 285), (956, 235), (986, 166), (948, 200), (949, 127), (920, 182), (868, 246), (895, 146), (838, 192), (800, 246), (772, 246), (800, 164), (705, 212), (640, 260)], -.030, .075, 1.1, None, col=HAUTE, **k2)
    masse('basG', [(300, 500), (150, 482), (108, 470), (40, 410), (0, 320), (5, 480), (55, 600), (20, 594), (78, 660), (135, 750), (95, 880), (200, 790), (300, 700)], -.020, .060, 1.1, None, **k2); masse('basD', [(780, 500), (905, 470), (965, 440), (1015, 330), (1015, 480), (980, 610), (1020, 718), (965, 650), (930, 715), (965, 838), (880, 760), (780, 700)], -.020, .060, 1.1, None, **k2)
    masse('bloc', [(330, 330), (350, 218), (480, 105), (530, 63), (592, 66), (673, 77), (660, 103), (688, 155), (700, 215), (740, 330), (545, 420)], -.010, .110, 1.2, None, col=HAUTE, **k2)
    # ── pull à col montant ──
    TK = [(0, .066, .062), (.055, .116, .078), (.13, .134, .090), (.27, .126, .094), (.50, .106, .086), (.74, .098, .082), (.80, .104, .090), (.86, .110, .094), (1, .110, .090)]; yh, yb = sy + .012, hy + .004; T_ = np.array(TK)
    def surf(a, y, e=0.):
        t = (yh - y) / (yh - yb); r = math.radians(a); rx, rz = float(_cub([t], T_[:, 0], T_[:, 1])[0]), float(_cub([t], T_[:, 0], T_[:, 2])[0]); c, q_ = math.cos(r), math.sin(r); q = (abs(c) ** 2.3 + abs(q_) ** 2.3) ** (-1 / 2.3); N = nz(V3(q_ * q / rx, 0, c * q / rz)); return V3(q_ * q * rx, y, c * q * rz - .012 * (1 - t)) + N * e, N
    def pt(c):
        c.fond(PULL); c.degrade(.55, 1., '#1f1e23', 0., .5)
        c.forme([(-190, .79), (190, .79), (190, 1.1), (-190, 1.1)], '#2b2a30'); c.cotes(.80, 1.02, 54, 1.8, pente=1); c.ligne([(-180, .79), (180, .79)], 3.2); c.trait([(-84, .10), (-58, .20), (-30, .24)], 4.6); c.trait([(80, .12), (62, .19), (46, .21)], 4.2); c.trait([(-66, .60), (-20, .53), (22, .57), (58, .52)], 4.6, plein=(.1, 1, .8, .1)); c.trait([(-58, .70), (-28, .77), (4, .74)], 5); c.trait([(66, .66), (38, .76), (12, .80), (-8, .79)], 5, plein=(.2, 1, 1, .1)); c.trait([(-70, .80), (-44, .86), (-22, .85)], 4.4); c.trait([(74, .80), (54, .86), (34, .855)], 4.2)
        for g in (1, -1): c.trait([(g * 100, .24), (g * 95, .55), (g * 100, .98)], 3.6); c.trait([(g * 150, .34), (g * 168, .42), (g * 178, .41)], 4.4); c.trait([(g * 130, .74), (g * 156, .80), (g * 176, .78)], 4.2)
        # accrocs : le tissu a cédé
        for a, t, l in ((-30, .43, 15), (46, .47, 13), (24, .73, 14)): c.forme([(a - l, t), (a, t - .018), (a + l, t + .006), (a + l * .2, t + .022)], '#0e0d11', trait=2.6)
        plans(c, 1, 34, (-170, 170), (.06, .82), '#3b3b41', '#1f1f23'); griffes(c, 1, 210, (-180, 180), (.02, .86)); sang(c, 7, 34, (-85, 80), (.02, .94), 1.5); gouttes(c, 7, 230, (-95, 90), (.0, .9)); sang(c, 9, 8, (120, 170), (.2, .7))
    M.append(tuyau('pull', [(0, yh, -.012), (0, yb, 0)], TK, pt, ['bassin', 'colonne', 'torse'], n=28, anneaux=16, sq=2.3, net=.35, dur=.05))
    M.append(tuyau('col', [(0, ny + .016, .002), (0, sy - .020, -.010)], [(0, .058, .056), (.10, .068, .066), (.45, .066, .064), (.62, .064, .062), (.74, .072, .068), (1, .088, .078)], lambda c: (c.fond(PULL), c.cotes(.0, .58, 30, 2.2, pente=2), c.ligne([(-180, .60), (180, .60)], 3.4), sang(c, 3, 9, (-70, 60), (.1, .85), 1.6)), ['tete', 'cou', 'torse'], n=18, anneaux=7, net=.4, bouts=(True, False), plume=.8))
    # sangles croisées : elles épousent le torse
    def bandouliere(nom, g, e):
        W = [(38, sy - .034), (14, sy - .100), (-14, sy - .172), (-46, sy - .238), (-84, sy - .276), (-124, sy - .262), (-168, sy - .176), (-206, sy - .094), (-240, sy - .034), (-268, sy - .002), (-296, sy - .008), (-322, sy - .034)]
        q = spline(np.array([[a, y, 0] for a, y in W]), 40); P, N = zip(*(surf(g * a, y, e) for a, y, _ in q)); P, N = np.array(P), np.array(N); up = np.clip((P[:, 1] - (sy - .030)) / .03, 0, 1)[:, None]; N = nz(N * (1 - up * .85) + np.array([0, 1., 0]) * up); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = 34; D = np.stack([np.interp(np.linspace(0, 1, n), u / u[-1], N[:, i]) for i in range(3)], 1)
        M.append(tuyau(nom, P, [(0, .021, .0075), (1, .021, .0075)], lambda c: (c.fond(SANGLE), c.ligne([(-52, 0), (-52, 1)], 1.8, '#25232b'), c.ligne([(52, 0), (52, 1)], 1.8, '#25232b'), sang(c, 21 + g, 3, (-50, 50), (0, .35), .4, 40)), ['bassin', 'colonne', 'torse'], n=8, anneaux=n, sq=5, devant=D, lisse_chemin=1, net=1, feuille='sangle' + nom, dur=.05, plume=.8))
    bandouliere('sangle_b', -1, .004); bandouliere('sangle_a', 1, .012)
    # ── ceinture : passants, boucle carrée, anneau à la hanche ──
    yc = hy + .036; M.append(tuyau('ceinture', [(0, yc + .026, .001), (0, yc - .026, .001)], [(0, .110, .090), (.12, .116, .095), (.88, .119, .098), (1, .114, .093)], lambda c: (c.fond(CEINT), c.ligne([(-180, .17), (180, .17)], 1.8, '#2b2931'), c.ligne([(-180, .83), (180, .83)], 1.8, '#2b2931'), [c.forme([(a - 5, -.1), (a + 5, -.1), (a + 5, 1.1), (a - 5, 1.1)], '#24222a', trait=3) for a in (-152, -118, -76, -40, 40, 76, 118, 152)], sang(c, 5, 6, (-60, 60), (.1, .8), 2)), 'bassin', n=28, anneaux=5, sq=2.4, net=1))
    for a_, l_, h_ in ((-34, .026, .034), (-62, .024, .030), (34, .026, .034)): q_ = math.radians(a_); M.append(extrude('pochette', [(-l_, h_ * .8), (l_, h_ * .8), (l_, -h_ * .8), (l_ * .7, -h_), (-l_ * .7, -h_), (-l_, -h_ * .8)], .034, .008, ((math.sin(q_) * .126, yc - .006, math.cos(q_) * .106), (math.cos(q_), 0, -math.sin(q_)), (0, 1, 0)), lambda c: (c.fond('#1c1c20'), c.ligne([(-.1, .36), (1.1, .36)], 3), c.forme([(.42, .28), (.58, .28), (.58, .48), (.42, .48)], '#3a3a40', trait=2)), 'bassin', feuille='pochette', plume=.7))
    M.append(extrude('boucle', [(-.027, -.022), (.027, -.022), (.027, .022), (-.027, .022)], .016, .004, ((-.006, yc, .101), (1, 0, .02), (.05, 1, -.02)), lambda c: (c.fond('#a9abb3'), c.trait([(.12, .9), (.35, .45), (.5, .05)], 3.4, SANG), c.trait([(.42, .95), (.6, .5), (.72, .1)], 4.4, SANG), c.trait([(.75, .9), (.86, .55), (.95, .35)], 3., SANG)), 'bassin', brille=.75)); a = math.radians(58)
    M.append(extrude('mousqueton', [(-.018, -.026), (.018, -.026), (.018, .026), (-.018, .026)], .014, .003, ((math.sin(a) * .124, yc + .010, math.cos(a) * .106), (math.cos(a), 0, -math.sin(a)), (0, 1, 0)), lambda c: (c.fond('#4a4952'), c.forme([(.25, .22), (.75, .22), (.75, .78), (.25, .78)], CEINT, trait=3)), 'bassin', brille=.6))
    # ── manches ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    def pm(g):
        def f(c):
            c.fond(PULL)
            for A in (0, 175): c.trait([(A - 50, .50), (A - 8, .46), (A + 26, .50), (A + 54, .48)], 4.6, plein=(.1, 1, .8, .1)); c.trait([(A + 14, .55), (A + 44, .575)], 3.6)
            c.trait([(-60, .13), (-20, .19), (24, .17)], 4.4); c.trait([(80, .16), (98, .25), (92, .36)], 3.8); c.trait([(-30, .74), (12, .77), (48, .74)], 4); c.trait([(130, .72), (158, .77), (178, .75)], 4); c.trait([(-64, .86), (-28, .84)], 3.6)
            plans(c, 5 + g, 26, (-170, 170), (.06, .86), '#3b3b41', '#1f1f23', (.05, .11), 34); griffes(c, 5 + g, 130, (-180, 180), (.02, .90), l=(.02, .07)); c.forme([(28, .60), (52, .585), (60, .61), (40, .628)], '#0e0d11', trait=2.4); sang(c, 31 + g, 26, (-170, 170), (.04, .96), 1.2); gouttes(c, 31 + g, 90, (-170, 170), (.0, 1.))
        return f
    m = tuyau('manche_G', [a - d * .085 + [0, .010, 0], a + [0, .012, 0], b, w - d * .002], [(0, .034, .040), (.12, .050, .054), (.20, .076, .062), (.25, .056, .054), (.29, .048, .052), (.35, .054, .050), (.44, .042, .044), (.525, .054, .050), (.57, .042, .045), (.68, .052, .049), (.76, .042, .043), (.86, .050, .046), (.93, .042, .041), (1, .036, .035)], pm(0), ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=11, anneaux=13, net=1., dur=.022); r = reflet(m, 'manche_D'); r.peint = pm(5); M += [m, r]
    m = tuyau('poignet_G', [w - d * .016, w + d * .018], [(0, .042, .041), (.2, .044, .043), (.85, .041, .040), (1, .033, .032)], lambda c: (c.fond('#2b2a30'), c.cotes(.1, .95, 18, 2)), 'avant_G', n=16, anneaux=4, net=1); M += [m, reflet(m)]
    # mains nues, les doigts rouges
    def peau_main(g):
        def f(c):
            c.fond(PEAU); r = np.random.default_rng(60 + g)
            for i in range(9): c.trait([(.08 + .105 * i + r.uniform(-.02, .02), .02), (.09 + .105 * i, .16), (.08 + .105 * i, r.uniform(.24, .40))], r.uniform(1.5, 3.4), SANG, (1, .8, .2))
            for q in (([(-.1, .52), (.10, .40), (.22, .56), (.34, .44), (.46, .60), (.62, .50), (.74, .64), (.90, .52), (1.1, .60), (1.1, 1.1), (-.1, 1.1)],) if not g else ([(-.1, .34), (.12, .22), (.24, .40), (.38, .28), (.52, .52), (.70, .30), (.86, .44), (1.1, .30), (1.1, 1.1), (-.1, 1.1)],)): c.forme(q, '#7a121c', True); c.forme([(x, y + .22) for x, y in q[:-2]] + [(1.1, 1.1), (-.1, 1.1)], '#570d15', True)
            for x, y, w in ((.16, .62, .05), (.40, .56, .045), (.62, .66, .05), (.82, .58, .04), (.30, .80, .04), (.70, .84, .04)): c.forme([(x - w, y - .05), (x + w * .3, y - .08), (x + w, y + .02), (x + w * .2, y + .09), (x - w * .7, y + .05)], PEAU, True, a=.9)
            for i in range(20): x, y = r.uniform(.0, 1.), r.uniform(.24, .74); l = r.uniform(.12, .34); k = r.uniform(-.05, .05); c.trait([(x, y), (x + k, y + l * .5), (x + k * 1.4, y + l)], r.uniform(2.4, 6.4), ('#7a121c', SANG, '#4a0b12')[i % 3], (.4, 1, .25), a=.95)
            for i in range(26): x, y = r.uniform(.0, 1.), r.uniform(.05, .95); c.trait([(x, y), (x + .012, y + .02)], r.uniform(1.6, 3.6), SANG, (.8, 1, .8))
            for x in (.22, .41, .60, .79): c.trait([(x, .44), (x + .012, .70), (x, .98)], 2.2, '#1c0508', (.1, 1, .8))
            c.trait([(.12, .46), (.28, .42), (.44, .47)], 1.8, '#3a3a42'); c.trait([(.50, .44), (.66, .41), (.86, .47)], 1.8, '#3a3a42')
        return f
    for m in poignes(s, PEAU):
        g = m.nom[-1]; W, D = s.P['main_' + g], (d if g == 'G' else d * [-1, 1, 1]); q = np.stack([(m.v - W)[:, 2], (m.v - W) @ D], 1); lo, hi = q.min(0), q.max(0); m.uv = (q - lo) / (hi - lo); m.taille = tuple(hi - lo); m.peint = peau_main(g == 'D'); m.feuille = m.nom; m.a = (0, 1); m.dens = 1.6; M.append(m)
    # ── treillis bouffant ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']; yo = .318; JP = np.array([h + [-.004, .062, 0], h + [.008, -.05, .002], k + [.020, .02, .008], [an[0] + .014, yo, .004]]); JK = [(0, .074, .090), (.12, .086, .096), (.30, .076, .086), (.42, .090, .092), (.54, .084, .092), (.66, .110, .128), (.76, .100, .112), (.87, .132, .134), (.95, .096, .100), (1, .062, .064)]
    def pj(g):
        def f(c):
            c.fond(TREIL)
            for a_, t, r in ((-20, .72, 26), (60, .30, 30), (150, .6, 34), (-120, .35, 30), (-90, .82, 26)): c.forme([(a_ - r, t), (a_ - r * .3, t - .08), (a_ + r * .7, t - .05), (a_ + r, t + .05), (a_ + r * .1, t + .09), (a_ - r * .7, t + .06)], '#3a393f', True, a=.7)
            c.trait([(-52, .12), (-22, .17), (14, .15)], 5); c.trait([(-60, .90), (-24, .74), (6, .70), (30, .80), (40, .90)], 5.4, plein=(.1, 1, 1, 1, .2)); c.trait([(-46, .80), (-18, .87), (14, .90)], 5); c.trait([(-14, .79), (12, .83)], 4); c.trait([(-40, .94), (-6, .97), (24, .95)], 4.4); c.trait([(-38, .44), (-10, .48), (12, .46)], 4.2)
            c.trait([(150, .16), (178, .22)], 4.6); c.trait([(140, .56), (172, .61), (180, .60)], 4.6); c.trait([(-160, .66), (-130, .62)], 4); c.trait([(130, .92), (160, .80), (180, .82)], 5); c.trait([(-180, .88), (-150, .94), (-120, .86)], 4.6); c.ligne([(90, 0), (92, 1)], 3.2)
            plans(c, 11 + g, 34, (-170, 170), (.05, .90), '#35353a', '#18181b', (.07, .15), 30); griffes(c, 11 + g, 170, (-180, 180), (.02, .90)); sang(c, 51 + g, 20, (-100, 100), (.06, .94), 1.7); gouttes(c, 51 + g, 110, (-110, 110), (.02, .95), 1.3); z = 1 if g else -1
            c.forme([(-74, .815), (z * 18, .665), (76, .80), (z * -10, .965)], '#3d3d43', trait=6.5); c.forme([(-74, .815), (z * 18, .665), (z * 6, .80)], '#48484f'); griffes(c, 77 + g, 34, (-50, 50), (.72, .90)); c.forme([(-56, .815), (z * 8, .835), (62, .805), (z * -8, .935)], '#0a0a0d', trait=4); c.forme([(-40, .835), (z * 4, .855), (40, .832), (z * -8, .905)], '#1f1f23'); c.trait([(z * 18, .665), (z * 40, .56), (z * 70, .47)], 6, '#0a0a0d', (1, .1)); c.trait([(-74, .815), (-110, .77), (-140, .79)], 5, '#0a0a0d', (1, .1)); c.trait([(76, .80), (112, .74), (150, .77)], 5, '#0a0a0d', (1, .1)); gouttes(c, 53 + g, 16, (-60, 60), (.70, .93))
        return f
    m = tuyau('jambe_G', JP, JK, pj(0), ['bassin', 'cuisse_G', 'jambe_G'], n=15, anneaux=16, sq=2.3, net=1., dur=.03, module=lambda u, an: 1 + .055 * np.abs(((an * 3 / 360 + u * 2.6) % 1) * 2 - 1) - .03); m.v[:, 0] = np.maximum(m.v[:, 0], .006); m = facette(m); r = reflet(m, 'jambe_D'); r.peint = pj(9); M += [m, r]
    M.append(tuyau('hanches', [(0, hy + .046, 0), (0, hy - .066, 0)], [(0, .110, .088), (.45, .128, .100), (.8, .116, .094), (1, .06, .07)], lambda c: (c.fond(TREIL), c.trait([(-46, .50), (-8, .76), (8, .76)], 5), c.ligne([(6, .1), (7, .7)], 3.6), c.trait([(24, .2), (20, .5), (6, .72)], 4), c.forme([(16, .18), (30, .16), (80, .86), (66, .98)], SANGLE, trait=3.4), sang(c, 71, 5, (-50, 40), (.2, .8), 2)), 'bassin', n=24, anneaux=6, sq=2.4, net=.6))
    # poches, posées sur la cuisse : p = (angle, hauteur)
    JF = spline(JP, 60, 0.); JD = np.r_[0, np.cumsum(np.linalg.norm(np.diff(JF, axis=0), axis=1))]; JD /= JD[-1]; JA = np.array(JK)
    def cuisse(g, a_, y, e=0., pench=0.):
        t = float(np.interp(-y, -JF[:, 1], JD)); o = np.array([np.interp(t, JD, JF[:, i]) for i in range(3)]); q = math.radians(a_); r = np.hypot(math.sin(q) * np.interp(t, JA[:, 0], JA[:, 1]), math.cos(q) * np.interp(t, JA[:, 0], JA[:, 2])); D = V3(math.sin(q), 0, math.cos(q)); T = V3(math.cos(q), 0, -math.sin(q)); m_ = V3(g, 1, 1); X = T * m_ * g; Y = nz(V3(0, 1, 0) + D * m_ * pench); return (o + D * (r + e)) * m_, X, Y
    def poche(c, l=.30): c.fond('#313036'); c.ligne([(-.1, l), (1.1, l)], 4); c.ligne([(.14, l), (.14, 1.1)], 3)
    M.append(extrude('poche_G', [(-.050, .072), (.050, .072), (.050, -.050), (.010, -.082), (-.050, -.050)], .038, .009, cuisse(1, 46, .560, -.014, -.10), lambda c: (poche(c), sang(c, 80, 5, (.1, .7), (.3, .8), 1.5, .12), c.forme([(.2, .36), (.95, .36), (.95, .75), (.62, .95), (.2, .74)], SANG2, True, a=.55)), 'cuisse_G'))
    for i, (y, h_) in enumerate(((.640, .038), (.530, .056))): M.append(extrude('poche_D%d' % i, [(-.036, h_), (.036, h_), (.036, -h_), (-.036, -h_)], .036, .008, cuisse(-1, 62, y, -.002, -.06), lambda c: (poche(c, .36), c.forme([(.42, .28), (.58, .28), (.58, .46), (.42, .46)], CEINT, trait=2.6)), 'cuisse_D', feuille='poche_D'))
    # dague dans son étui, à la hanche gauche
    o, X, Y = cuisse(1, 78, hy - .085, .010); Y = nz(Y + X * -.16); X = nz(X + Y * .16); M.append(extrude('etui', [(-.015, .020), (.015, .020), (.014, -.075), (.003, -.120), (-.012, -.075)], .020, .005, (o, X, Y), lambda c: (c.fond(CEINT), c.ligne([(.5, .05), (.5, .85)], 2.4), c.ligne([(-.1, .16), (1.1, .16)], 3)), 'cuisse_G', plume=.7)); M.append(extrude('garde', [(-.030, -.006), (.030, -.006), (.030, .006), (-.030, .006)], .018, .003, (o + Y * .028, X, Y), '#8d8f9b', 'cuisse_G', brille=.6, plume=.6)); M.append(tuyau('fusee', [o + Y * .032, o + Y * .092], [(0, .0085, .0085), (.8, .0085, .0085), (1, .012, .012)], '#241f2b', 'cuisse_G', n=8, anneaux=4, plume=.6))
    # ── bottes ──
    x0, z0, Lo = an[0] + .011, an[2] - .104, .338; l = .079
    def pb_(c):
        c.fond(BOTTE); c.degrade(.0, .3, '#1c1a21', .5, 0.)
        for i in range(6): t = .16 + i * .125; c.ligne([(-24, t), (24, t + .125)], 5.4, '#26242b'); c.ligne([(24, t), (-24, t + .125)], 5.4, '#26242b')
        for g in (1, -1): c.ligne([(g * 30, .1), (g * 32, 1)], 3.4); c.trait([(g * 60, .5), (g * 90, .56), (g * 120, .52)], 4); c.trait([(g * 70, .74), (g * 104, .80), (g * 140, .76)], 4)
    m = tuyau('tige_G', [(x0 + .004, yo + .040, .000), (x0 + .002, .20, -.010), (x0, .096, -.012)], [(0, .054, .056), (.08, .060, .062), (.45, .058, .062), (.80, .060, .068), (1, .062, .076)], pb_, ['jambe_G', 'pied_G'], n=18, anneaux=9, net=.4, dur=.02); M += [m, reflet(m)]
    zt = [.03, .10, .22, .36, .50, .64, .80, .92, .985]; m = loft('empeigne', x0, z0, Lo, zt, np.array([.70, .84, .86, .84, .92, 1., 1., .94, .80]) * l, np.full(9, .072), [.166, .196, .208, .208, .192, .176, .168, .158, .134], lambda c: (c.fond(BOTTE), c.trait([(.62, .30), (.60, .5), (.62, .70)], 4.4), [c.ligne([(.42 + i * .05, .40), (.47 + i * .05, .60)], 5, '#26242b') or c.ligne([(.47 + i * .05, .40), (.42 + i * .05, .60)], 5, '#26242b') for i in range(3)], c.ligne([(-.1, .22), (1.1, .22)], 3.2), c.ligne([(-.1, .78), (1.1, .78)], 3.2), c.forme([(.70, .44), (.95, .46), (.95, .54), (.70, .56)], '#1c1a21', True, a=.6)), ['pied_G', 'orteil_G'], sq=5.); m = facette(m); M += [m, reflet(m)]
    z, bas = [], []; cr = [(0, .16), (.21, .30), (.35, .44), (.49, .58), (.63, .72), (.77, .86), (.91, 1.)]  # semelle à crampons : chaque creux est une vraie encoche
    for i, (p, q) in enumerate(cr):
        z += [p, q]; bas += [0, 0]
        if i < 6: z += [q + .004, cr[i + 1][0] - .004]; bas += [.034, .034]
    z = np.array(z); m = loft('semelle', x0, z0 - .006, Lo + .016, z, np.interp(z, [0, .05, .2, .4, .62, .82, .93, 1], np.array([.74, .92, .98, .95, 1.05, 1.08, 1.02, .88]) * l), np.array(bas), np.full(len(z), .090), lambda c: (c.fond(SEM), c.ligne([(-.1, .30), (1.1, .30)], 3, '#1c1a21'), c.ligne([(-.1, .70), (1.1, .70)], 3, '#1c1a21')), ['pied_G', 'orteil_G'], sq=6., n=16, brille=.15); M += [m, reflet(m)]
    for g, pl in ((1, .0), (-1, .4)):  # nœuds de lacet qui pendent
        O = V3(x0 + .004, yo + .006, .064)
        for P in ([O, O + [g * .034, .014, .014], O + [g * .050, -.026, .016], O + [g * .022, -.030, .012], O], [O, O + [g * .020, -.030, .012], O + [g * (.030 - .01 * pl), -.080, .010]]): m = tuyau('lacet', P, [(0, .0056, .0056), (1, .0062, .0062)], '#4a4a52', 'jambe_G', n=6, anneaux=9, plume=.4); M += [m, reflet(m)]
    # ── hache, tenue dans la main droite (son propre os) ──
    W, D = s.P['main_D'], d * [-1, 1, 1]; N = V3(math.sin(ANG), -math.cos(ANG), 0); G = W + D * s.main * .98 + N * s.main * .30; q = math.radians(34); T = nz(V3(0, 0, 1) * math.cos(q) + D * math.sin(q)); Y = nz(D - T * (D @ T)); Z = np.cross(T, Y); s.os('hache', 'main_D', G, G + T * .30); A = lambda x, y=0., z=0.: G + T * x + Y * y + Z * z
    M.append(tuyau('manche_hache', [A(-.185, .012), A(-.10, .002), A(.10), A(.30, -.003), A(.425)], [(0, .013, .021), (.08, .0125, .018), (.4, .012, .015), (1, .012, .016)], lambda c: (c.fond(MANCHE), c.trait([(-30, .1), (-10, .4), (-24, .7)], 2.6), c.trait([(40, .3), (20, .6), (34, .9)], 2.6), sang(c, 91, 6, (-120, 120), (.35, .95), .6)), 'hache', n=10, anneaux=10, devant=tuple(Y), plume=.8))
    lm = [(.338, -.044), (.420, -.044), (.424, .036), (.440, .092), (.482, .176), (.508, .212), (.448, .238), (.372, .240), (.296, .214), (.318, .158), (.334, .092), (.338, .036)]
    def pl(c):  # t = 0 au tranchant, 1 côté manche
        c.fond(ACIER); c.degrade(-.02, .92, '#4a0c14', 1., .15); c.degrade(-.02, .5, '#3a0910', .9, 0.); c.forme([(-.1, -.1), (1.1, -.1), (1.1, .03), (.5, .015), (-.1, .06)], '#8b8d96', True)
        for i in range(12): x = (i - 5.5) / 5.5; c.trait([(.42 + x * .46, .02 + abs(x) * .06), (.42 + x * .30, .26), (.44 + x * .16, .40 + (i % 4) * .06)], 5.4, SANG, (.5, 1, .1))
        c.trait([(.34, .66), (.62, .62)], 3.4); [c.trait([(x, y), (x + .02, y + .03)], 5, SANG, (.8, 1, .8)) for x, y in ((.42, .72), (.52, .86), (.44, .6), (.56, .78))]
    M.append(extrude('fer', lm, .022, .007, (A(0), T, Y), pl, 'hache', brille=.25)); f2 = extrude('fer_dos', lm, .022, .007, (A(0), T, Y), pl, 'hache', brille=.25); f2.v = f2.v - 2 * ((f2.v - A(0)) @ Z)[:, None] * Z; f2.f = f2.f[:, ::-1]; f2.n = norm_l(f2.v, f2.f); M.append(f2); M.append(tuyau('oeillet', [A(.330), A(.436)], [(0, .021, .027), (1, .021, .027)], '#4c4a52', 'hache', n=10, anneaux=2, devant=tuple(Y), net=1, brille=.6))
    # ── visage : le noir descend du front, le menton reste gris ; deux taches d'encre à la place des yeux ; le sang a coulé et séché
    cou = lambda P, l_, a=.92, e=(1, .7, .5, .9, .2), col='#2f070c': dict(f='coulee', p=[list(q) for q in P], l=l_, a=a, e=list(e), col=col)
    r_ = np.random.default_rng(17)
    G_ = lambda si, Y: dict(f='degrade', si=si, y=[.0, 1.], col=[[y, f'rgba(5,5,7,{a})'] for y, a in Y])
    marques = [G_('fixe', [(0, 1), (.42, 1), (.52, .90), (.61, .46), (.74, .14), (.90, 0), (1, 0)]), G_('vide', [(0, 1), (.26, 1), (.38, .82), (.50, .44), (.64, .16), (.82, 0), (1, 0)]), dict(f='degrade', si='vide', y=[.0, 1.], col=[[y, f'rgba(236,232,226,{a})'] for y, a in ((0, 0), (.50, 0), (.68, .34), (.86, .62), (1, .70))]),
        *[dict(f='ligne', p=[[0, y], [1, y + .001]], col='#000000', l=.0022, a=.09) for y in [.46 + i * .024 for i in range(20)]],
        # la joue et le menton en sang : une masse au bord du menton, des traits serrés tous dans le même sens, des gouttes
        dict(f='poly', si='fixe', p=[[.40, 1.0], [.43, .93], [.47, .955], [.50, .88], [.54, .93], [.58, .85], [.615, .91], [.66, .80], [.69, .87], [.735, .75], [.765, .83], [.82, .70], [.86, 1.0]], col='#5a0d15', a=.62),
        *[dict(cou([(x, y), (x - .012 - l_ * .10, y + l_ * .5), (x - .02 - l_ * .22, y + l_)], w_, .94, (.25, 1, .8, .1), c_), si='fixe') for x, y, l_, w_, c_ in [(float(.45 + .0118 * i + r_.uniform(-.008, .008)), float(.80 - .0042 * i + r_.uniform(-.09, .10)), float(r_.uniform(.07, .24)), float(r_.uniform(.006, .019)), ('#6e1019', '#430a10', '#8a1622')[i % 3]) for i in range(34)]],
        *[dict(f='rond', si='fixe', p=[float(r_.uniform(.36, .86)), float(r_.uniform(.70, .97)), w_, w_ * 1.4], col=('#6e1019', '#4a0b12')[i % 2], a=.95) for i, w_ in enumerate(np.round(r_.uniform(.003, .0095, 34), 4).tolist())],
        cou([(.300, .690), (.306, .75), (.300, .80)], .007, .6)]
    V_ = dict(trait='#040305', peau=PEAU, fixe=1, oeil=dict(x=.200, y=.555, l=.186, h=.138, iris='#ffffff', pupille='#000000', blanc='#ffffff', forme='vide', rx=.2, ry=.4, repos=.72, queue=-.10, iy=-.16, vers=-.05, ombre=0, pli=0, t=.0200), base=dict(c=0, w=1., inc=.06, bas=.24), bouche=dict(x=0, y=.80, l=.052, t=.0085, tirets=1), marques=marques, humeurs=dict(fixe=dict(inc=.95, ouv=.72, bas=.40, iris=.035, rot=-.26, ech=1.06, uni=1), absent=dict(ouv=1.30, inc=-.02, bas=.06, iris=1.0, ech=.68, oy=-.045), eteint=dict(ouv=1.36, inc=-.02, bas=.04, ech=.70, oy=-.045)))
    return s, M, dict(nom='Simon', visage=V_, chaines=list(ch.values()), souples={c[0]: dict(raide=420, amorti=13, max=.24) for c in ch.values()}, encre=ENCRE, contour='#0a0a0c')

def assemble(s, M, x, d):
    """Les deux coiffes de devant ne sont jamais là ensemble : elles ne comptent pas dans l'ombre cuite (sinon elles salissent le visage)."""
    import trait
    mob = lambda m: (m.att if isinstance(m.att, str) else m.att[1][0]) in ('voile0', 'vide0'); M = [m for m in M if not mob(m)] + [m for m in M if mob(m)]; n = sum(len(m.f) for m in M if not mob(m)); v = trait.TriangleMesh; trait.TriangleMesh = lambda sc, t: v(sc, t[:n]); assemble_perso(s, M, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, d, 2048, ENCRE); trait.TriangleMesh = v

if __name__ == '__main__':
    s, M, x = fabrique(); assemble(s, M, x, sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', '..', 'res', 'perso', 'simon_controle.glb'))
