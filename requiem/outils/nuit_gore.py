"""Trousse « nuit » : corps d'adultes, os, carcasses et objets macabres. Sobre : visages cachés, ni enfant, ni nudité, ni pendu."""
from nuit_outils import *
q_ = np.random.default_rng; OS_ = '#8f8264'; CHAIR_ = '#5d1714'; GRAS = '#6f604b'
def loc(p, c, R=None): q = p - np.array(c, 'f4'); return q if R is None else q @ np.asarray(R, 'f4')
def pli(p, f, a, s=0): return -a * (Sc.crete(p, f, s, 2) - .35)
# ── tissus d'uniforme ──
def treillis(base='#4a4d3a', graine=0, sang=(), boue=.4, y=.0):
    """Drap militaire : taches fondues, usure claire sur les plis, boue vers le sol, sang."""
    b_, c_, d_ = C3(base), C3(nuance(base, .42)), C3('#54472f')
    def g(p, n): C = np.tile(b_, (len(p), 1)); C = melc(C, c_, ss(.12, .22, fbm(p, 7, 2, graine))); C = melc(C, d_, ss(.18, .28, fbm(p, 6, 2, graine + 5)) * .8); C = C * (1 + .22 * fbm(p, 30, 2, graine + 9))[:, None]; return melc(C, C3(BOUE), ss(y + .16, y, p[:, 1] + .05 * fbm(p, 9, 2, 3)) * boue)
    return tachee(g, sang, SANG_SEC, 11, graine) if sang else g
def membre(p, P, R, plis=.007, f=16, s=0, n=12): return Sc.tube(p, P, R, n) + pli(p, f, plis, s)
def casque(F, c, r, col='#3f4233', e=1., graine=0, jug=1):
    """Casque lourd et cagoule : le visage reste dans l'ombre. c : centre de la tête, r : rotation (degrés)."""
    with F.la(c, r):
        f = lambda p: Sc.moins(Sc.U(Sc.ell(p, (0, .045, -.008), (.128, .125, .148)), Sc.inter(Sc.ell(p, (0, -.005, -.015), (.150, .075, .172)), p[:, 1] - .012 - .25 * np.maximum(p[:, 2], 0), .01), .03), Sc.U(Sc.ell(p, (0, .030, -.008), (.114, .112, .134)), Sc.box(p, (0, -.12, 0), (.3, .115, .3)), .004), .004); c1 = tachee(treillis(col, graine + 3, (), 0), [((.06, .10, .08), (.07, .06, .08), .8)] if graine else [], SANG_SEC, 20, graine); sculpte(F, f, (-.17, -.03, -.20), (.17, .19, .18), .0095, 520, c1, 'tissu', ech=5.5); an = np.linspace(0, 2 * math.pi, 21); anneau(F, [(math.sin(a) * .1275, .052 + .010 * math.cos(a), -.008 + math.cos(a) * .1475) for a in an], .0065, 5, 'cuir', '#1f1b16')
        tet = lambda p: Sc.U(Sc.ell(p, (0, .005, -.005), (.086, .118, .105)), Sc.ell(p, (0, -.075, .035), (.055, .050, .058)), .04) + pli(p, 26, .004, graine); sculpte(F, tet, (-.12, -.16, -.13), (.12, .08, .13), .0105, 260, use('#17161a', 18, .3, '#0c0b0d', .1), 'tissu'); [F.boite((s * .036, .012, .094), (.040, .018, .010), 'uni', '#060507', .002, (0, s * 18, 0)) for s in (-1, 1)]
        if jug: F.tube([(-.112, .0, .02), (-.085, -.085, .055), (0, -.132, .070), (.085, -.085, .055), (.112, .0, .02)], .0055, 5, 'cuir', '#2a2119')
    return F
def botte(F, a, b, d, ecart=0., graine=0):
    """Botte lacée : a genou, b cheville, d direction de la pointe."""
    a, b, d = A3(*a), A3(*b), A3(*d); d = d / np.linalg.norm(d); j = (a - b) / np.linalg.norm(a - b); h = b + j * .17; t = b - j * .055; C = use('#231d19', 20, .3, '#4a3d2c', .25, graine); f = lambda p: Sc.U(Sc.cap(p, h, b, .079, .062), Sc.U(Sc.cap(p, t + d * .01, t + d * .115, .046, .043), Sc.cap(p, t - d * .035, t + d * .16, .040, .040), .03), .05) + pli(p, 22, .004, graine); P = np.array([h, t - d * .05, t + d * .2]); sculpte(F, f, P.min(0) - .09, P.max(0) + .09, .0115, 330, C, 'cuir')
    x = np.cross(j, d); x /= np.linalg.norm(x); F.tube([t - j * .036 + d * u for u in (-.075, 0, .10, .20)], [.030, .034, .036, .026], 6, 'plastique', '#141215'); [F.tube([h + j * (-.02 - i * .034) + d * .078 + x * s * .026, h + j * (-.036 - i * .034) + d * .078 - x * s * .026], .0035, 4, 'tissu', '#5d5340') for i in range(4) for s in (-1, 1)]; return F
def gant(F, w, d, n, col='#2a2620', doigts=.5, graine=0, e=1.):
    """Main gantée : poignet w, direction d, normale du dos n ; doigts = flexion."""
    w, d, n = A3(*w), A3(*d), A3(*n); d /= np.linalg.norm(d); n = n - d * (n @ d); n /= np.linalg.norm(n); x = np.cross(n, d); L = []
    for i, (o, l) in enumerate(((.034, .078), (.012, .088), (-.011, .082), (-.033, .064))): a = w + d * .085 * e + x * o * e; b = a + (d * math.cos(doigts * .7) - n * math.sin(doigts * .7)) * l * .55 * e; c = b + (d * math.cos(doigts * 1.7) - n * math.sin(doigts * 1.7)) * l * .5 * e; L.append((a, b, c))
    pa, pb, pc = w + (d * .02 + x * .03) * e, w + (d * .055 + x * .062 - n * .012) * e, w + (d * .095 + x * .070 - n * .025) * e
    def f(p):
        q = p - np.array(w + d * .045 * e, 'f4'); u = np.stack([q @ x.astype('f4'), q @ n.astype('f4'), q @ d.astype('f4')], 1); a = Sc.U(Sc.box(u, (0, 0, 0), (.044 * e, .017 * e, .050 * e), .016 * e), Sc.cap(p, w - d * .05 * e, w + d * .01, .031 * e, .028 * e), .02)
        for A, B, C in L: a = Sc.U(a, np.minimum(Sc.cap(p, A, B, .0125 * e, .0115 * e), Sc.cap(p, B, C, .0115 * e, .0095 * e)), .008)
        return Sc.U(a, np.minimum(Sc.cap(p, pa, pb, .0155 * e, .0135 * e), Sc.cap(p, pb, pc, .0135 * e, .011 * e)), .012)
    sculpte(F, f, w - .16 * e, w + .24 * e, .0062 * e, 400, use(col, 40, .25, nuance(col, .5), .2, graine) if isinstance(col, str) else col, 'cuir'); return F
def poche(F, c, r, t=(.075, .10, .045), col='#4d4a34'):
    with F.la(c, r): F.boite((0, 0, 0), t, 'tissu', col, .010); F.boite((0, t[1] * .30, t[2] * .5), (t[0] * 1.04, t[1] * .46, .008), 'tissu', nuance(col, .82), .003); F.cyl((0, t[1] * .14, t[2] * .5 + .003), (0, t[1] * .14, t[2] * .5 + .008), .006, n=7, mat='metal', col='#5d5a4c')
    return F
def _soldat(F, J, col, graine, sang, casq, mains, bottes, lo, hi, boue=.4, sang_bas=None, tris=2300):
    """J : dictionnaire d'articulations (b bassin, t thorax, c cou, puis eG cG pG eD cD pD hG gG aG hD gD aD)."""
    j = {k: A3(*v) for k, v in J.items()}; mb, mt = (j['b'] + j['t']) / 2, j['t']; ax = j['eG'] - j['eD']; ax /= np.linalg.norm(ax); bx = j['hG'] - j['hD']; bx /= np.linalg.norm(bx)
    NO = [(j[a + s], r) for s in 'GD' for a, r in (('c', .085), ('g', .11), ('e', .11), ('h', .14), ('a', .07))] + [(mb, .15)]
    def rides(p):  # plis en anneaux autour des articulations
        w = Sc.fbm(p, 8, 2, graine + 20) * 2.6; o = 0
        for i, (c, r) in enumerate(NO): q = np.linalg.norm(p - c.astype('f4'), axis=1); o = o - .0145 * (1 - np.abs(np.sin(q * 38 + w + i))) ** 1.4 * np.exp(-(q / (r * 1.25)) ** 2)
        return o
    def f(p):
        d = Sc.U(Sc.cap(p, j['t'] - ax * .085, j['t'] + ax * .085, .118, .118), Sc.cap(p, mb - ax * .05, mb + ax * .05, .118), .09); d = Sc.U(d, Sc.cap(p, j['b'] - bx * .07, j['b'] + bx * .07, .112), .08); d = Sc.U(d, Sc.cap(p, j['t'], j['c'], .085, .066), .05); d += pli(p * np.array([1, .6, 1], 'f4'), 11, .017, graine)
        for s in 'GD': d = Sc.U(d, membre(p, [j['e' + s], (j['e' + s] + j['c' + s]) / 2, j['c' + s], (j['c' + s] + j['p' + s]) / 2, j['p' + s]], [.068, .062, .054, .054, .040], .011, 15, graine), .035); d = Sc.U(d, membre(p, [j['h' + s], (j['h' + s] + j['g' + s]) / 2, j['g' + s], (j['g' + s] + j['a' + s]) / 2, j['a' + s]], [.095, .084, .066, .066, .046], .014, 12, graine + 3), .05)
        return d + rides(p)
    sculpte(F, f, lo, hi, .0135, tris, treillis(col, graine, sang, boue), 'tissu', ech=5.5); casque(F, *casq, col=nuance(col, .9), graine=graine)
    for s, (d, n, k) in zip('GD', mains): gant(F, j['p' + s], d, n, doigts=k, graine=graine)
    for s, d in zip('GD', bottes): botte(F, j['g' + s], j['a' + s], d, graine=graine)
    return j
@obj('corps_soldat1', solide=(.75, .7, 1.15), portee=70.)
def corps_soldat1():
    """Assis, adossé à un mur (dos à z = -0,24), jambes vers +z."""
    F = Forme(); J = dict(b=(0, .115, -.10), t=(.045, .47, -.105), c=(.075, .60, -.075), eG=(.215, .515, -.075), cG=(.355, .275, .03), pG=(.165, .225, .155), eD=(-.135, .55, -.09), cD=(-.315, .335, -.10), pD=(-.395, .085, .04), hG=(.10, .115, -.03), gG=(.235, .405, .315), aG=(.225, .115, .56), hD=(-.10, .105, -.03), gD=(-.215, .115, .42), aD=(-.275, .075, .80)); Bl = A3(.03, .30, .02)
    j = _soldat(F, J, '#3c3e2e', 1, [(Bl, (.17, .17, .16), 1.), ((.0, .10, .02), (.24, .10, .20), .9), ((.165, .23, .14), (.08, .07, .09), .9)], ((.125, .705, .020), (34, 14, -13)), (((-1, -.15, .25), (0, .35, 1), .75), ((-.35, -.10, 1), (0, -1, .1), .9)), ((.10, .16, 1), (-.55, .85, .15)), (-.52, -.03, -.26), (.52, .74, .92))
    gil = lambda p: np.maximum(np.maximum(Sc.U(Sc.cap(p, j['t'] - A3(.09, 0, 0), j['t'] + A3(.09, 0, 0), .138, .138), Sc.cap(p, (-.03, .30, -.10), (.07, .30, -.10), .136), .09) + pli(p, 12, .004, 4), p[:, 1] - .575 - .5 * np.abs(p[:, 0] - .06)), .215 - p[:, 1]); sculpte(F, gil, (-.22, .18, -.27), (.30, .66, .10), .015, 520, tachee(use('#34352a', 20, .25, '#1f1f18', .2, 2), [(Bl + A3(0, .02, .04), (.13, .13, .12), 1.)], SANG_SEC, 14, 5), 'tissu', ech=5.); [poche(F, (x, .245 + .01 * i, .052), (-8, x * 60, 0)) for i, x in enumerate((-.085, .115))]; F.tube([(.17, .57, -.03), (.10, .46, .045), (.0, .36, .052), (-.10, .27, .03)], .010, 5, 'cuir', '#2f251a')
    f = lambda P: np.stack([.03 + P[:, 0], .325 + P[:, 1], .057 - 1.6 * P[:, 0] ** 2 - .8 * P[:, 1] ** 2], 1); tache(F, f, (0, 0), (.040, .034), (0, .1, 1), ('#6a1210', '#1c0404'), 'encre', 3, 14, .006, coule=.05); flaque_(F, (-.02, .16), (.36, .30), ('#3d0a0a', '#210505'), 2, y=.004); tache(F, plan_y(.0055), (.05, .34), (.10, .17), (0, 1, 0), ('#3d0a0a', '#2a0606'), 'encre', 5, 44, dents=.22); [F.cyl((x, .008, z), (x + dx, .008, z + dz), .0055, n=7, mat='metal', col='#8a6a34') for x, z, dx, dz in ((-.42, .35, .035, .01), (.42, .30, .01, .035), (.36, .45, .03, -.02), (-.10, .62, .02, .03))]
    F.tube([(.09, .535, .055), (.10, .47, .075), (.095, .44, .085)], .0018, 4, 'metal', '#77756f'); F.boite((.094, .425, .088), (.022, .034, .003), 'metal', '#8d8b84', .001, (10, 0, 8)); return F
@obj('corps_soldat2', solide=(.8, .3, 1.7), portee=70.)
def corps_soldat2():
    """Face contre terre, tête vers +z, un bras tendu en avant."""
    F = Forme(); J = dict(b=(0, .120, -.12), t=(.035, .135, .28), c=(.05, .125, .42), eG=(.205, .125, .335), cG=(.375, .075, .54), pG=(.285, .055, .79), eD=(-.135, .125, .325), cD=(-.345, .080, .155), pD=(-.375, .050, -.10), hG=(.095, .110, -.18), gG=(.325, .085, -.50), aG=(.215, .065, -.90), hD=(-.095, .110, -.18), gD=(-.165, .080, -.62), aD=(-.225, .070, -1.02)); Bl = A3(-.02, .25, .20)
    _soldat(F, J, '#383c31', 2, [(Bl, (.15, .14, .17), 1.), ((.07, .1, .40), (.16, .1, .12), .8), ((-.17, .1, -.45), (.09, .12, .12), .8)], ((.085, .125, .575), (80, 24, 10)), (((-.12, -.06, 1), (0, 1, 0), .55), ((.05, -.05, -1), (0, 1, .0), .5)), ((-.55, -.18, -.85), (-.75, -.12, -.6)), (-.50, -.03, -1.12), (.50, .30, .90), boue=.55)
    gil = lambda p: np.maximum(np.maximum(Sc.U(Sc.cap(p, (-.055, .14, .28), (.125, .14, .28), .136), Sc.cap(p, (-.04, .13, .06), (.06, .13, .06), .134), .09) + pli(p, 12, .004, 4), p[:, 2] - .36), -p[:, 2] + .01); sculpte(F, gil, (-.24, -.02, -.02), (.29, .31, .40), .015, 460, tachee(use('#33352c', 20, .25, '#1f1f18', .2, 2), [(Bl, (.12, .12, .13), 1.)], SANG_SEC, 14, 5), 'tissu', ech=5.); F.tube([(-.15, .13, -.04), (-.10, .225, -.045), (0, .245, -.05), (.10, .225, -.055), (.15, .13, -.06)], .013, 6, 'cuir', '#2f251a'); poche(F, (.095, .245, -.055), (-80, 0, -14), (.09, .12, .05)); poche(F, (-.10, .245, -.05), (-78, 0, 16), (.07, .10, .045)); [F.tube([(s * .10 + .03, .245, .05), (s * .075 + .035, .275, .18), (s * .09 + .04, .262, .34)], .010, 5, 'cuir', '#2f251a') for s in (-1, 1)]
    with F.la((.03, .30, .17), (-86, 6, 0)): F.boite((0, 0, 0), (.24, .26, .10), 'tissu', '#4a4632', .03); F.boite((0, .09, .05), (.25, .12, .02), 'tissu', '#3d3a2a', .008); [F.boite((x, .02, .056), (.02, .20, .008), 'cuir', '#2a2119', .002) for x in (-.06, .06)]
    f = lambda P: np.stack([-.10 + P[:, 0], .262 - 1.2 * P[:, 0] ** 2, .10 + P[:, 1]], 1); [tache(F, f, c, .022, (0, 1, 0), ('#5a100e', '#160303'), 'encre', i, 12, .008) for i, c in enumerate(((0, 0), (-.03, .09), (-.05, -.06)))]; flaque_(F, (.12, .42), (.46, .38), ('#3d0a0a', '#210505'), 4, y=.004); tache(F, plan_y(.0055), (.28, .66), (.17, .22), (0, 1, 0), ('#3d0a0a', '#2a0606'), 'encre', 9, 44, dents=.22); [tache(F, plan_y(.004), (x, z), r, (0, 1, 0), ('#3d0a0a', '#2a0606'), 'uni', i, 11) for i, (x, z, r) in enumerate(((-.20, -1.35, (.06, .13)), (-.14, -1.70, (.045, .16)), (.02, -1.55, (.03, .10))))]; return F
@obj('corps_drap', solide=(.6, .28, 1.75), portee=70.)
def corps_drap():
    """Corps couché sous un drap taché ; tête vers -z, bottes qui dépassent vers +z."""
    F = Forme(); from scipy.ndimage import gaussian_filter, map_coordinates
    e = .0125; X, Z = np.arange(-.60, .601, e), np.arange(-1.06, .86, e); x, z = np.meshgrid(X, Z, indexing='ij'); H = np.zeros_like(x)
    def el(c, r): return c[1] + r[1] * np.sqrt(np.maximum(1 - ((x - c[0]) / r[0]) ** 2 - ((z - c[2]) / r[2]) ** 2, 0)) * ((((x - c[0]) / r[0]) ** 2 + ((z - c[2]) / r[2]) ** 2) < 1)
    def ca(a, b, r0, r1): a, b = A3(*a), A3(*b); d = (b - a)[[0, 2]]; t = np.clip(((x - a[0]) * d[0] + (z - a[2]) * d[1]) / (d @ d), 0, 1); r = r0 + (r1 - r0) * t; D = np.hypot(x - a[0] - d[0] * t, z - a[2] - d[1] * t); return np.where(D < r, a[1] + (b[1] - a[1]) * t + np.sqrt(np.maximum(r * r - D * D, 0)), 0)
    for k in (el((0, .10, -.80), (.095, .135, .125)), el((0, .10, -.66), (.05, .10, .05)), el((0, .10, -.40), (.215, .135, .24)), el((0, .09, -.14), (.17, .11, .22)), el((0, .09, .02), (.185, .115, .16)), ca((-.18, .09, -.48), (-.29, .05, -.18), .06, .05), ca((-.29, .05, -.18), (-.27, .045, .08), .05, .04), ca((.18, .09, -.48), (.30, .05, -.22), .06, .05), ca((-.09, .09, .06), (-.12, .075, .42), .085, .06), ca((-.12, .075, .42), (-.13, .065, .80), .06, .05), ca((.09, .09, .06), (.17, .11, .44), .085, .065), ca((.17, .11, .44), (.12, .065, .80), .065, .05)): H = np.maximum(H, k)
    h = gaussian_filter(H, 1.2); B = h.copy()
    for _ in range(260): m = (np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 4; h = np.maximum(B, m - .00062); h[[0, -1]] = 0; h[:, 0] = 0; h[:, -1] = h[:, -2]
    p3 = np.stack([x, 0 * x, z], -1); gx, gz = np.gradient(h, e); pente = np.hypot(gx, gz); an = np.arctan2(gz, gx); pl = Sc.crete((p3 * [1, 1, 1]).reshape(-1, 3).astype('f4'), 9, 3).reshape(x.shape); ray = np.sin(np.arctan2(z + .3, x) * 26 + 4 * Sc.fbm(p3.reshape(-1, 3).astype('f4'), 3, 2, 5).reshape(x.shape)); h = h + .012 * np.clip(pl, -.3, 1) * (.35 + ss(.02, .4, pente)) + .010 * ray * ss(.12, .02, h) * ss(.28, .42, np.abs(x)) + .008
    nx, nz = 27, 62; bx = lambda t: .57 * np.sign(t) * np.abs(t) ** .9; U_, W_ = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(0, 1, nz + 1), indexing='ij'); q = q_(3); PX = bx(U_) * (1 + .05 * np.sin(W_ * 17 + 1) * np.abs(U_) ** 3); PZ = -1.03 + W_ * 1.78 + .05 * np.sin(U_ * 5) * (W_ > .95) - .03 * np.sin(U_ * 7 + 2) * (W_ < .03); y = map_coordinates(h, [(PX - X[0]) / e, (PZ - Z[0]) / e], order=1, mode='nearest'); y[[0, -1]] *= .35; y[:, 0] *= .3; V = np.stack([PX, np.maximum(y, .003), PZ], -1).reshape(-1, 3); a = (np.arange(nx)[:, None] * (nz + 1) + np.arange(nz)).ravel(); T = np.concatenate([np.c_[a, a + 1, a + nz + 2], np.c_[a, a + nz + 2, a + nz + 1]])
    col = tachee(use('#857d6b', 6, .14, '#5a5140', .12, 3), [((0, .1, -.82), (.13, .3, .15), .95), ((.05, .2, -.32), (.20, .3, .19), 1.), ((.22, .0, -.05), (.12, .3, .20), .8), ((-.38, .0, -.60), (.14, .3, .10), .6)], '#3d0c0a', 10, 2); c2 = lambda p, n: melc(col(p, n), C3('#6a1a14'), ss(.55, .75, 1 - np.abs(np.linalg.norm((p - A3(.05, .2, -.32)) / [.24, .6, .23], axis=1) + .3 * fbm(p, 10, 3, 42) - 1.) * 2.2) * .35); pose(F, V, T, 'tissu', c2, angle=80, ech=2.5)
    [botte(F, (s * .13 - .0, .10, .55), (s * .125, .085, .80), (s * .55, .80, .22), graine=s + 2) for s in (-1, 1)]; g = treillis('#3c3e2e', 1); [en(F, (s * .13, .095, .66), (s * .125, .088, .78), .058, g) for s in (-1, 1)]; en(F, (.24, .055, -.24), (.47, .045, -.06), .040, g); gant(F, (.475, .043, -.055), (.8, -.1, .55), (0, -1, 0), doigts=.8, graine=2); flaque_(F, (.10, -.36), (.62, .40), ('#3d0a0a', '#210505'), 6, y=.0035); flaque_(F, (.02, -.92), (.22, .24), ('#3d0a0a', '#210505'), 8, y=.0045); return F
def en(F, a, b, r, col, mat='tissu', n=9): a, b = A3(*a), A3(*b); s = Forme(); k = 5; q = q_(int(r * 1e4)); s.tube([a + (b - a) * t for t in np.linspace(0, 1, k + 1)], r * (1 + q.uniform(-.09, .09, k + 1)), n, mat, '#ffffff'); return F.brut(s.V[0], s.N[0], s.U[0], s.F[0], mat, col(s.V[0], s.N[0]) if callable(col) else col)
# ── os ──
def osc(graine=0, sale='#4a3a26', col=OS_): return use(col, 26, .2, sale, .02, graine)
def crane_(F, c, r=None, e=1., tris=900, machoire=1, graine=0, pas=.0066):
    """Crâne d'adulte (~22 cm), centre du crâne à c, regarde +z."""
    def f(p):
        q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1); d = Sc.ell(q, (0, .028, -.022), (.074, .078, .092)); d = Sc.U(d, Sc.ell(q, (0, .012, .040), (.060, .052, .040)), .03); d = Sc.U(d, Sc.cap(q, (.052, -.022, .052), (.070, -.020, -.010), .0095, .0075), .014); d = Sc.U(d, Sc.box(q, (0, -.044, .044), (.030, .026, .028), .018), .028); d = Sc.U(d, Sc.cap(q, (.0, .020, .080), (.036, .024, .069), .009), .014)
        if machoire: d = np.minimum(d, Sc.U(Sc.cap(q, (.060, -.028, .000), (.052, -.076, .014), .010, .010), Sc.cap(q, (.052, -.078, .016), (.0, -.092, .070), .0105, .0135), .012))
        d = Sc.moins(d, Sc.ell(q, (.031, .000, .078), (.0205, .0190, .030)), .007); d = Sc.moins(d, Sc.ell(q, (.0045, -.029, .082), (.0085, .0150, .022)), .004); d = Sc.moins(d, Sc.box(q, (.0, -.0665, .07), (.03, .0024, .05)), .001) if not machoire else Sc.moins(d, Sc.box(q, (.0, -.0715, .07), (.034, .0028, .04)), .002); return Sc.moins(d, Sc.ell(q, (.078, -.004, .022), (.017, .030, .026)), .012) + .0008 * Sc.fbm(p, 60, 2, graine)
    base = osc(graine); cr = lambda p, n: melc(base(p, n), C3('#0d0908'), np.clip(np.maximum(ss(1.15, .75, np.linalg.norm((np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - [.031, .0, .066]) / [.0215, .020, .022], axis=1)), ss(1.2, .8, np.linalg.norm((np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - [.0045, -.029, .070]) / [.009, .0155, .018], axis=1))), 0, 1) * .96)
    with F.la(c, r):
        s = Forme(); sculpte(s, f, (-.095, -.115, -.125), (.095, .115, .11), pas, tris, cr, 'uni'); F.brut(s.V[0] * e, s.N[0], s.U[0], s.F[0], 'uni', s.C[0]); q = q_(graine)
        for y, h in ((-.0665, .011),) + (((-.0785, .010),) if machoire else ()):
            for i in range(9):
                a = (i - 4) * .30
                if q.random() < .12: continue
                F.boite((math.sin(a) * .029 * e, y * e, (.044 + math.cos(a) * .028) * e), (.0068 * e, h * e, .006 * e), 'uni', nuance('#b3a57e', q.uniform(.7, 1.05)), .0012, (0, math.degrees(a), 0))
    return F
def osl(F, a, b, r=.012, col=OS_, n=6, tetes=1.75):
    """Os long, renflé aux bouts."""
    a, b = A3(*a), A3(*b); s = Forme(); s.tube([a + (b - a) * t for t in (0, .04, .13, .5, .87, .96, 1)], [r * tetes * .6, r * tetes, r * 1.1, r * .85, r * 1.05, r * tetes * .95, r * tetes * .6], n, 'uni', '#ffffff'); return F.brut(s.V[0], s.N[0], s.U[0], s.F[0], 'uni', osc(2, col=col)(s.V[0], s.N[0]))
def cage(F, c, r, cotes=9, casse=(), n=7):
    """Cage thoracique et colonne : origine au milieu du dos, +y vers la tête, +z vers le sternum."""
    with F.la(c, r):
        for i in range(17): y = -.30 + i * .036; z = .030 * math.sin((y + .25) * 6); F.boite((0, y, z), (.036, .023, .034), 'uni', nuance(OS_, .78 + .2 * (i % 2)), .007); F.boite((0, y - .006, z - .030), (.010, .012, .032), 'uni', nuance(OS_, .7), .003)
        for i in range(cotes):
            t = i / 8; y = .235 - i * .038; w = .070 + .072 * math.sin(min(1, t * 1.25 + .22) * math.pi * .56); pr = .085 + .070 * min(1, t * 1.6 + .2); av = 1 if i < 7 else .72
            for s in (-1, 1):
                if (i, s) in casse: av_ = .5
                else: av_ = av
                F.tube([(s * math.sin(a) * w * (1 if a < 2 else .98), y - .060 * a / 3. - .02 * math.sin(a), .012 + (1 - math.cos(a)) * pr) for a in np.linspace(.08, 2.72 * av_, n)], np.linspace(.0068, .0052, n), 5, 'uni', nuance(OS_, .82 + .16 * ((i * 7 + s) % 3) / 2))
        F.tube([(0, .19, .175), (0, .12, .200), (0, .02, .205)], [.016, .017, .010], 6, 'uni', OS_); [F.tube([(s * .015, .225, .160), (s * .09, .245, .110), (s * .165, .235, .040)], .0065, 5, 'uni', OS_) for s in (-1, 1)]; [pose(F, [(s * .06, .21, -.035), (s * .165, .225, .010), (s * .095, .06, -.045), (s * .07, .14, -.055)], [(0, 1, 3), (3, 1, 2), (0, 3, 1), (3, 2, 1)], 'uni', nuance(OS_, .85), angle=20) for s in (-1, 1)]
    return F
def bassin_(F, c, r):
    f = lambda p: (lambda q: Sc.moins(Sc.U(Sc.U(Sc.ell(q, (.075, .035, -.010), (.060, .070, .034)), Sc.ell(q, (.050, -.040, .030), (.035, .042, .030)), .03), Sc.ell(q, (0, .01, -.035), (.040, .060, .025)), .03), np.minimum(Sc.ell(q, (.0, -.01, .040), (.048, .060, .050)), Sc.ell(q, (.082, .060, .030), (.045, .060, .030))), .012))(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1))
    with F.la(c, r): sculpte(F, f, (-.16, -.11, -.09), (.16, .13, .09), .009, 420, osc(5), 'uni')
    return F
def main_os(F, w, d, n, s=1, e=1.):
    w, d, n = A3(*w), A3(*d), A3(*n); d /= np.linalg.norm(d); x = np.cross(n, d) * s; [F.tube([w + x * o * .5 * e, w + (d * .055 + x * o) * e, w + (d * (.055 + l * .5) + x * o * 1.15 + n * .012) * e, w + (d * (.055 + l) + x * o * 1.25 - n * .006) * e], [.0045, .0052, .0045, .003], 4, 'uni', nuance(OS_, .9)) for o, l in ((.034, .060), (.013, .078), (-.009, .076), (-.030, .058))]; F.tube([w, w + (d * .03 + x * .040) * e, w + (d * .062 + x * .058) * e], [.005, .005, .003], 4, 'uni', OS_); return F
def pied_os(F, a, d, up=(0, 1, 0)):
    a, d, u = A3(*a), A3(*d), A3(*up); d /= np.linalg.norm(d); x = np.cross(u, d); F.boule(a - d * .03 - u * .02, (.024, .024, .030), 7, 'uni', OS_); [F.tube([a - u * .012 + x * o * .4, a + d * .075 - u * .020 + x * o, a + d * (.075 + l) - u * .034 + x * o * 1.1], [.010, .006, .004], 5, 'uni', nuance(OS_, .9)) for o, l in ((-.028, .055), (-.010, .068), (.010, .072), (.028, .070))]; return F
def haillon(F, f, contour, col='#3d3a32', graine=0, pas=.05, y=0):
    """Lambeau d'étoffe posé sur la surface f(P)."""
    P, T, _ = decoupe(contour, (), pas, pas); V = f(P); return pose(F, np.concatenate([V, V - [0, .001, 0]]), np.concatenate([T, T[:, ::-1] + len(V)]), 'tissu', use(col, 14, .25, '#1f1b16', .25, graine), angle=60)
@obj('squelette_assis', solide=(.6, .8, .9), portee=70.)
def squelette_assis():
    """Adossé à un mur (dos à z = -0,24), veste en lambeaux."""
    F = Forme(); cage(F, (.02, .40, -.17), (6, 0, -5), casse=((3, 1), (6, -1))); bassin_(F, (0, .10, -.12), (-12, 0, 0)); crane_(F, (.085, .765, -.05), (26, 16, -12), graine=1); F.tube([(.035, .66, -.155), (.06, .70, -.125)], .015, 6, 'uni', nuance(OS_, .8))
    osl(F, (.09, .10, -.08), (.17, .42, .24), .014); osl(F, (.17, .41, .25), (.15, .07, .52), .0115); osl(F, (.185, .39, .25), (.175, .07, .52), .006); pied_os(F, (.16, .055, .54), (.15, -.05, 1)); osl(F, (-.09, .09, -.08), (-.20, .055, .33), .014); osl(F, (-.20, .05, .35), (-.28, .045, .72), .0115); osl(F, (-.215, .04, .35), (-.305, .04, .72), .006); pied_os(F, (-.29, .045, .75), (-.7, .55, .2), (.2, .3, 1))
    osl(F, (.195, .625, -.15), (.32, .36, -.10), .011); osl(F, (.32, .355, -.09), (.215, .34, .13), .008); osl(F, (.335, .345, -.085), (.225, .325, .13), .0065); main_os(F, (.215, .335, .14), (-.35, .1, 1), (.1, 1, 0)); osl(F, (-.155, .645, -.16), (-.25, .36, -.14), .011); osl(F, (-.25, .35, -.13), (-.34, .06, .02), .008); osl(F, (-.265, .35, -.135), (-.355, .06, .01), .0065); main_os(F, (-.345, .035, .03), (-.4, 0, 1), (0, 1, 0), -1)
    V_ = lambda s: (lambda p: np.maximum(np.maximum(np.maximum(np.abs(Sc.ell(p, (.02, .42, -.10), (.215, .32, .155))) - .007 + pli(p, 12, .008, 2), .17 + .10 * Sc.fbm(p, 9, 2, 3) - p[:, 1]), p[:, 1] - .655), .085 + .05 * Sc.fbm(p, 8, 2, 7) - np.abs(p[:, 0] - .02) - .9 * np.maximum(-.06 - p[:, 2], 0))); sculpte(F, V_(1), (-.26, .02, -.30), (.29, .72, .10), .0135, 900, use('#3b382f', 12, .3, '#1a1713', .3, 4), 'tissu'); flaque_(F, (0, .05), (.42, .36), ('#2a211a', '#1a1410'), 3, 'terre', .004); return salit(F, .5, '#2f2418', .5, 3, .15)
@obj('squelette_sol', solide=(.7, .22, 1.7), portee=70.)
def squelette_sol():
    """Couché sur le dos, tête vers -z, un bras levé vers la tête."""
    F = Forme(); cage(F, (0, .045, -.42), (-90, 0, 4), casse=((2, 1), (5, -1), (6, 1))); bassin_(F, (.0, .075, .02), (-88, 0, 0)); crane_(F, (.05, .080, -.88), (-62, 48, 0), graine=3)
    osl(F, (.09, .05, .06), (.19, .055, .48), .014); osl(F, (.19, .05, .51), (.12, .04, .90), .0115); osl(F, (.21, .04, .50), (.145, .035, .90), .006); pied_os(F, (.13, .045, .94), (.75, .3, .5), (-.3, .3, -1)); osl(F, (-.09, .05, .06), (-.24, .055, .45), .014); osl(F, (-.25, .045, .47), (-.13, .035, .84), .0115); osl(F, (-.27, .04, .46), (-.155, .03, .84), .006); pied_os(F, (-.13, .04, .88), (-.6, .4, .6), (.3, .3, -1))
    osl(F, (.17, .05, -.64), (.36, .035, -.82), .011); osl(F, (.365, .03, -.84), (.27, .03, -1.08), .008); osl(F, (.38, .03, -.83), (.29, .028, -1.08), .0065); main_os(F, (.275, .026, -1.10), (-.4, 0, -1), (0, 1, 0)); osl(F, (-.17, .05, -.64), (-.30, .03, -.37), .011); osl(F, (-.31, .028, -.36), (-.27, .025, -.12), .008); osl(F, (-.325, .028, -.36), (-.29, .025, -.12), .0065); main_os(F, (-.275, .026, -.10), (.1, 0, 1), (0, 1, 0), -1)
    g = lambda P: np.stack([P[:, 0], .012 + .030 * np.abs(Sc.crete(np.c_[P[:, 0], 0 * P[:, 0], P[:, 1]].astype('f4'), 6, 2)) + .10 * np.exp(-((P[:, 0] / .16) ** 2 + ((P[:, 1] - .02) / .12) ** 2)), P[:, 1]], 1); haillon(F, g, [(-.24, -.16), (-.05, -.20), (.10, -.14), (.26, -.18), (.30, .05), (.22, .28), (.12, .20), (.05, .33), (-.06, .22), (-.18, .36), (-.30, .16)], '#3d3a30', 2, .055); flaque_(F, (0, -.2), (.55, .75), ('#2a211a', '#1a1410'), 5, 'terre', .004, 30, .2); return salit(F, .3, '#2f2418', .55, 3, .15)
@obj('os_tas', solide=(1., .4, 1.), portee=60.)
def os_tas():
    F = Forme(); q = q_(5); t = lambda p: Sc.ell(p, (0, -.10, 0), (.60, .30, .52)) - .05 * Sc.fbm(p, 6, 3, 2); sculpte(F, lambda p: np.maximum(t(p), -p[:, 1]), (-.7, -.01, -.62), (.7, .28, .62), .028, 520, use('#33281d', 9, .35, '#1c1510', .1), 'terre'); h = lambda x, z: -.10 + .30 * math.sqrt(max(0, 1 - (x / .6) ** 2 - (z / .52) ** 2)) if (x / .6) ** 2 + (z / .52) ** 2 < 1 else 0
    for i in range(20): a, r, L = q.uniform(0, 6.28), math.sqrt(q.random()) * .46, q.uniform(.17, .42); x, z = math.cos(a) * r, math.sin(a) * r * .85; b = q.uniform(0, 3.14); d = A3(math.cos(b), 0, math.sin(b)) * L / 2; y = max(h(x, z), 0) + .02 + .0025 * i; osl(F, (x - d[0], max(.015, y + q.uniform(-.05, .05)), z - d[2]), (x + d[0], max(.015, y + q.uniform(-.05, .06)), z + d[2]), q.uniform(.008, .014))
    for i in range(12): a, r = q.uniform(0, 6.28), math.sqrt(q.random()) * .42; x, z = math.cos(a) * r, math.sin(a) * r * .85; b, R = q.uniform(0, 6.28), q.uniform(.07, .11); y = max(h(x, z), 0) + .03; F.tube([(x + math.cos(b + u) * R, y + .05 * math.sin(u * 1.1) + .01, z + math.sin(b + u) * R) for u in np.linspace(0, 2.4, 7)], .0055, 5, 'uni', nuance(OS_, q.uniform(.75, 1.)))
    [crane_(F, c, r, 1., 620, m, g, .0078) for c, r, m, g in (((.05, .27, .10), (-6, 14, 9), 0, 1), ((-.27, .17, .22), (18, -38, -24), 1, 2), ((.33, .13, .20), (-50, 60, 20), 0, 4))]; bassin_(F, (-.13, .215, -.12), (-60, 30, 10)); return salit(F, .30, '#2f2418', .5, 3, .16)
# ── bêtes ──
@obj('carcasse_cerf', solide=(1.5, .4, .7), portee=70.)
def carcasse_cerf():
    """Cerf éventré, couché sur le flanc : tête vers +x, ventre ouvert et pattes vers +z."""
    F = Forme(); V_ = A3(-.02, .21, .20); po = use('#46331f', 9, .28, '#2b1f14', .05, 4)
    ext = lambda p: Sc.U(Sc.U(Sc.ell(p, (-.02, .175, -.03), (.52, .175, .245)), Sc.ell(p, (-.44, .165, -.04), (.23, .165, .22)), .10), Sc.U(Sc.ell(p, (.36, .165, -.02), (.24, .165, .23)), Sc.tube(p, [(.46, .17, -.05), (.66, .13, -.12), (.84, .10, -.10)], [.135, .092, .070], 8), .10), .08)
    cav = lambda p: Sc.ell(p, V_, (.27, .13, .20)) - .018 * Sc.fbm(p, 14, 2, 3)
    def corps(p): d = Sc.moins(ext(p) - .004 * Sc.fbm(p, 26, 2, 1), cav(p), .012); return d - .010 * ss(.05, 0, cav(p)) * (np.abs(np.mod(p[:, 0] / .056, 1) - .5) < .22)
    def cc(p, n): k = ss(.024, .002, cav(p.astype('f4')) - .5 * np.maximum(0, -ext(p.astype('f4')) - .02)); b = fbm(p, 20, 3, 3); C = tachee(po, [(V_ + A3(0, -.08, .10), (.42, .16, .16), .95)], SANG_SEC, 12, 3)(p, n); C = melc(C, C3('#8a7a5c'), ss(.16, .22, p[:, 2]) * ss(.12, .05, p[:, 1]) * .5); R = np.tile(C3(CHAIR_), (len(p), 1)) * (1 + .5 * b)[:, None]; R = melc(R, C3('#a3907a'), (np.abs(np.mod(p[:, 0] / .056, 1) - .5) < .17) * ss(.10, .20, p[:, 1]) * .75); return melc(C, R, k)
    s = Sc.sculpte('x', lambda p: corps(p).astype('f4'), (-.72, -.02, -.33), (.94, .40, .30), .0165, 2000, None, None); k = cav(s.v[s.f].mean(1)) < .016; [pose(F, s.v, s.f[w], m, cc, n=s.n) for w, m in ((k, 'encre'), (~k, 'moquette'))]
    def tet(p): q = loc(p, (.955, .085, -.03), Sc.roty(.45) @ Sc.rotx(.10)); return Sc.moins(Sc.U(Sc.U(Sc.ell(q, (0, 0, 0), (.095, .078, .082)), Sc.cap(q, (.05, -.01, .02), (.205, -.028, .055), .055, .036), .05), np.minimum(Sc.ell(q, (-.085, .055, -.075), (.055, .012, .030)), Sc.ell(q, (-.10, -.035, -.07), (.055, .012, .030))), .02), Sc.ell(q, (.035, .062, .018), (.018, .016, .014)), .006)
    sculpte(F, tet, (.78, -.01, -.24), (1.22, .20, .18), .0105, 640, tachee(use('#43321f', 14, .25, '#251b12', .1, 2), [((1.17, .05, -.05), (.07, .06, .07), 1.)], '#1d1310', 20), 'moquette'); R3 = Sc.roty(.45) @ Sc.rotx(.10); o = A3(.955, .085, -.03) + np.asarray(R3) @ A3(.035, .064, .018); F.boule(o, (.013, .010, .012), 8, 'glace', '#0d0b0a')
    for (y0, z0, inc) in ((.13, -.10, .0), (.10, -.02, .5)):  # bois
        P = [(.90, y0, z0), (.84, y0 + .10 + inc * .05, z0 - .12), (.72, y0 + .20, z0 - .26 - inc * .1), (.66, y0 + .30, z0 - .42 - inc * .12)] if not inc else [(.93, .05, -.13), (.92, .03, -.27), (.84, .035, -.40), (.70, .05, -.50)]; F.tube(Sc.courbe(P, 9), np.linspace(.017, .006, 9), 6, 'bois', '#8a7450'); C_ = Sc.courbe(P, 9); [F.tube([C_[i], C_[i] + A3(*d) * .5, C_[i] + A3(*d)], [.011, .008, .003], 5, 'bois', '#97825c') for i, d in ((1, (.13, .02, -.05)), (4, (.12, .05, -.07)), (6, (.03, .07, -.13)))]
    for a, b, c, d, r in (((.34, .12, .12), (.42, .10, .36), (.62, .05, .52), (.68, .02, .62), .045), ((.30, .06, .14), (.30, .045, .42), (.38, .03, .66), (.42, .02, .76), .042), ((-.42, .13, .12), (-.30, .12, .34), (-.50, .06, .58), (-.47, .02, .72), .070), ((-.46, .06, .14), (-.42, .05, .38), (-.64, .03, .54), (-.66, .02, .66), .066)):
        s = Forme(); P = Sc.courbe([a, b, c, d], 11); s.tube(P, np.interp(np.linspace(0, 1, 11), [0, .33, .42, .66, .72, 1], [r * 1.15, r * .62, .024, .015, .019, .013]), 7, 'moquette', '#ffffff'); F.brut(s.V[0], s.N[0], s.U[0], s.F[0], 'moquette', po(s.V[0], s.N[0])); u = (A3(*d) - A3(*c)) / np.linalg.norm(A3(*d) - A3(*c)); [F.tube([A3(*d) - u * .01 + A3(0, y, 0), A3(*d) + u * .045 + A3(0, y * 1.3, 0)], [.014, .006], 5, 'encre', '#14100f') for y in (-.006, .009)]
    q = q_(6); [F.tube(Sc.courbe([V_ + A3(q.uniform(-.14, .14), -.08, -.02), V_ + A3(q.uniform(-.2, .2), -.12, .12), *[(V_[0] + q.uniform(-.26, .26), .022 + .018 * (k % 2) + .012 * j, .34 + q.uniform(-.04, .14)) for k in range(4)]], 19), r, 6, 'encre', c) for j, (r, c) in enumerate(((.020, '#6d2a26'), (.017, '#5a1a1a'), (.022, '#6a322a'), (.014, '#4a1214')))]; fo = lambda p: Sc.U(Sc.ell(p, (.14, .06, .33), (.10, .05, .07)), Sc.ell(p, (.03, .05, .38), (.08, .04, .06)), .03) - .004 * Sc.fbm(p, 30, 2, 2); sculpte(F, fo, (-.10, 0, .22), (.30, .14, .48), .013, 260, use('#3d0d0e', 24, .3, '#1c0506', .2), 'encre')
    flaque_(F, (.0, .34), (.62, .34), ('#3d0a0a', '#210505'), 7, y=.004); flaque_(F, (1.10, .02), (.16, .12), ('#3d0a0a', '#210505'), 9, y=.0045); return salit(F, .12, force=.35, graine=2, amp=.08)
@obj('carcasse_crochet', sol=False, portee=70.)
def carcasse_crochet():
    """Demi-carcasse de bœuf, 1,5 m : origine en haut, à l'attache du crochet ; côtes et chair vers +z, gras vers -z."""
    F = Forme(); F.tube(Sc.courbe([(0, 0, 0), (0, -.06, 0), (0, -.13, .0), (.035, -.185, .0), (0, -.225, .0), (-.045, -.195, .0), (-.050, -.165, 0)], 20), [.009, .003][0], 6, 'metal', '#77756f'); rebord(F, (0, .012, 0), .022, .007, 12, 'z')
    cote = lambda p: np.abs(np.mod((p[:, 1] + .22 * p[:, 0]) / .058, 1) - .5)
    ext = lambda p: Sc.U(Sc.U(Sc.U(Sc.tube(p, [(-.02, -.16, 0), (-.015, -.25, 0), (.0, -.34, 0)], [.030, .032, .062], 7), Sc.ell(p, (.035, -.48, -.01), (.185, .205, .125)), .06), Sc.ell(p, (-.045, -.74, -.01), (.120, .20, .090)), .10), Sc.U(Sc.U(Sc.ell(p, (.01, -1.07, -.01), (.215, .28, .105)), Sc.ell(p, (.05, -1.30, .0), (.165, .15, .10)), .08), np.minimum(Sc.tube(p, [(.10, -1.26, .01), (.20, -1.37, .03), (.225, -1.47, .05)], [.080, .048, .034], 7), Sc.ell(p, (-.075, -1.41, .0), (.085, .12, .075))), .05), .08) + .007 * Sc.fbm(p, 9, 3, 2)
    cav = lambda p: Sc.U(Sc.ell(p, (-.01, -.80, .105), (.085, .20, .080)), Sc.ell(p, (.02, -1.06, .112), (.155, .245, .092)), .06)
    f = lambda p: Sc.moins(ext(p), cav(p) + .007 * ss(.20, .05, cote(p)) * (p[:, 1] < -.80), .012)
    def c(p, n):
        b, v = fbm(p, 13, 3, 3), np.abs(fbm(p * [1, .35, 1], 16, 3, 8)); C = np.tile(C3(GRAS), (len(p), 1)) * (1 + .20 * b)[:, None]; C = melc(C, C3('#451512'), ss(-.02, .16, fbm(p * [1, .5, 1], 8, 3, 4)) * .9); C = melc(C, C3('#7a6a54'), ss(.05, .0, np.abs(fbm(p * [1.3, .3, 1.3], 13, 3, 12))) * .5); k = ss(-.25, .35, n[:, 2]); R = np.tile(C3('#641a16'), (len(p), 1)) * (1 + .45 * b)[:, None]; R = melc(R, C3('#86745f'), ss(.07, .02, v) * .55); C = melc(C, R, k); u = p.astype('f4'); cv = ss(.022, .0, cav(u)); co = ss(.20, .10, cote(u)) * (p[:, 1] < -.80); C = melc(C, C3('#4a1210'), cv * .8); C = melc(C, C3('#8f7d66'), cv * co * .85); return melc(C, C3('#2f0908'), ss(-1.22, -1.48, p[:, 1]) * .5)
    s = Sc.sculpte('x', lambda p: f(p).astype('f4'), (-.30, -1.55, -.17), (.30, -.12, .19), .0145, 3000, None, None); k = s.n[s.f].mean(1)[:, 2] > -.25; [pose(F, s.v, s.f[w], m, c, n=s.n) for w, m in ((k, 'encre'), (~k, 'uni'))]; F.tube([(-.10, -.66, .055), (-.115, -.90, .060), (-.13, -1.15, .075), (-.11, -1.36, .06)], [.016, .018, .020, .014], 7, 'encre', '#6d4a3c'); [F.boite((-.112 - .02 * math.sin(i * .28), -.68 - i * .046, .066 + .010 * math.sin(i * .3)), (.034, .036, .030), 'encre', nuance('#8a7862', .8 + .2 * (i % 2)), .008) for i in range(15)]; F.cyl((.0, -.40, .080), (.004, -.40, .108), .030, .026, 10, 'uni', '#8f8068', biseau=.006); F.boite((.05, -.55, -.125), (.09, .05, .004), 'uni', '#3a3f7a', .001, (0, 170, 12)) if 0 else None
    [F.tube([(x, -1.46 + dy, z), (x + .002, -1.50 + dy, z), (x, -1.53 + dy, z)], [.004, .0035, .006], 5, 'encre', '#4a0d0c') for x, z, dy in ((.03, .02, 0), (.075, .0, .03), (-.02, .03, .02))]; return F
@obj('viande')
def viande():
    F = Forme(); from nuit_petits import _papier
    _papier(F, 6, .30, .27, .030, '#9a8a68'); f = lambda p: Sc.U(Sc.ell(p, (0, .032, 0), (.092, .030, .062)), Sc.ell(p, (.045, .034, -.022), (.052, .030, .045)), .03) - .003 * Sc.fbm(p, 34, 2, 1)
    def c(p, n): b = fbm(p, 34, 3, 3); R = np.tile(C3('#6d1a17'), (len(p), 1)) * (1 + .4 * b)[:, None]; R = melc(R, C3('#a8967c'), ss(.05, .015, np.abs(fbm(p * [1, .3, 1], 30, 2, 8))) * .6); return melc(R, C3('#b3a284'), ss(-.030, -.046, p[:, 2] + .012 * b) * .9)
    sculpte(F, f, (-.12, -.005, -.09), (.12, .08, .09), .0056, 620, c, 'chair'); F.cyl((.052, .054, -.010), (.054, .0665, -.010), .0165, .0155, 12, 'uni', '#b8aa8a', biseau=.003); F.cyl((.054, .0665, -.010), (.054, .0672, -.010), .0085, n=9, mat='uni', col='#5a1f1a'); tache(F, plan_y(.013), (-.03, .085), (.075, .026), (0, 1, 0), ('#4a100e', '#300808'), 'encre', 3, 17); tache(F, plan_y(.013), (.11, .02), (.02, .05), (0, 1, 0), ('#4a100e', '#300808'), 'encre', 4, 15); F.tube([(-.10, .05, -.02), (-.03, .068, -.01), (.05, .072, .03), (.10, .035, .06)], .0016, 4, 'tissu', '#a89a78'); return F
@obj('tete_belier', solide=(.5, .35, .4), portee=60.)
def tete_belier():
    """Crâne de bélier noir posé au sol, regarde +z."""
    F = Forme(); N_ = lambda p, n: melc(np.tile(C3('#1b181b'), (len(p), 1)) * (1 + .5 * fbm(p, 24, 3, 2))[:, None], C3('#6a5f55'), ss(.18, .5, fbm(p, 30, 2, 6)) * .6)
    def f(p): q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1); d = Sc.U(Sc.ell(q, (0, .150, -.045), (.078, .082, .095)), Sc.cap(q, (0, .125, .02), (0, .050, .205), .062, .032), .05); d = Sc.U(d, Sc.cap(q, (.045, .125, .035), (.078, .130, .00), .024, .020), .02); d = Sc.U(d, Sc.cap(q, (.022, .045, .06), (.012, .030, .20), .020, .013), .02); d = Sc.moins(d, Sc.ell(q, (.072, .128, .048), (.026, .024, .024)), .008); d = Sc.moins(d, Sc.ell(q, (.010, .062, .228), (.012, .020, .045)), .006); return Sc.moins(d, Sc.ell(q, (.052, .070, .10), (.020, .016, .055)), .010) + .0012 * Sc.fbm(p, 50, 2, 1)
    sculpte(F, f, (-.12, .0, -.16), (.12, .25, .26), .0088, 1100, lambda p, n: melc(N_(p, n), C3('#050404'), ss(1.1, .7, np.linalg.norm((np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - [.068, .128, .048]) / [.028, .024, .024], axis=1))), 'uni')
    for s in (-1, 1):
        t = np.linspace(0, 1, 40); a = -.6 + t * 7.4; r = .115 * (1 - .62 * t); P = np.stack([s * (.050 + .070 * t + .115 * t ** 1.3), .175 + np.sin(a + 1.4) * r - .02, -.085 - np.cos(a + 1.4) * r + .02], 1); g = .040 * (1 - t) ** .75 + .003; s_ = Forme(); s_.tube(P, g * (1 + .10 * (np.arange(40) % 2)), 7, 'uni', '#ffffff'); F.brut(s_.V[0], s_.N[0], s_.U[0], s_.F[0], 'uni', lambda p, n: N_(p, n) * .9) if 0 else pose(F, s_.V[0], s_.F[0], 'uni', N_, n=s_.N[0])
    [F.boite((s * .012, .022, .10 + i * .018), (.009, .014, .013), 'uni', '#4a433a', .002) for s in (-1, 1) for i in range(5)]; tache(F, lambda P: np.stack([P[:, 0], .232 - 6 * P[:, 0] ** 2, P[:, 1]], 1), (0, -.045), (.035, .05), (0, 1, 0), ('#4a0f0d', '#2a0606'), 'encre', 3, 15, .002); return F
@obj('seau_sang', solide=(.32, .3, .32))
def seau_sang():
    F = Forme(); C = use('#6a6a66', 16, .22, '#5a3520', .15, 3); s = Forme(); s.tour((0, 0, 0), [(0, 0), (.105, 0), (.108, .006), (.148, .275), (.155, .280), (.155, .288), (.146, .288), (.142, .275), (.105, .012), (0, .010)], 22, 'metal', '#ffffff'); F.brut(s.V[0], s.N[0], s.U[0], s.F[0], 'metal', tachee(C, [((.10, .24, .10), (.09, .16, .10), 1.), ((-.12, .27, .03), (.06, .07, .10), .9)], SANG_SEC, 18, 2)(s.V[0], s.N[0])); F.tour((0, .205, 0), [(.133, 0), (.10, .001), (0, .002)], 22, 'encre', '#3a0808'); rebord(F, (0, .12, 0), .1265, .004, 22, col='#5d5c58'); [F.boite((x * .150, .262, 0), (.012, .045, .035), 'metal', '#5a5852', .003) for x in (-1, 1)]; F.tube([(-.155, .265, 0), (-.150, .24, .08), (-.08, .215, .155), (.0, .208, .175), (.08, .215, .155), (.150, .24, .08), (.155, .265, 0)], .0035, 5, 'metal', '#77756f'); F.cyl((-.045, .2085, .172), (.045, .2085, .172), .010, n=8, mat='bois', col='#5a4434')
    f = lambda P: np.stack([np.sin(P[:, 0]) * (.1085 + P[:, 1] * .147), P[:, 1], np.cos(P[:, 0]) * (.1085 + P[:, 1] * .147)], 1); [tache(F, f, (a, .245), (w, .035), (math.sin(a), 0, math.cos(a)), ('#4f0e0d', '#2f0707'), 'encre', i, 13, .0016, coule=l) for i, (a, w, l) in enumerate(((.7, .28, .17), (1.5, .14, .09), (-1.4, .20, .13), (3.3, .12, .06)))]; flaque_(F, (.08, .10), (.17, .13), ('#3d0a0a', '#210505'), 3, y=.003); [tache(F, plan_y(.003), (x, z), r, (0, 1, 0), ('#3d0a0a', '#2a0606'), 'encre', i, 10) for i, (x, z, r) in enumerate(((.30, .22, .025), (.26, .30, .014), (-.20, .18, .018), (.36, .10, .012)))]; return F
@obj('bras_gant')
def bras_gant():
    """Bras de mannequin arraché, posé au sol le long de x : gant noir, bois éclaté à l'épaule."""
    F = Forme(); pe = use('#a08c74', 14, .14, '#5d4a38', .15, 2); f = lambda p: Sc.tube(p, [(-.27, .052, .0), (-.12, .050, .012), (.0, .048, .02), (.12, .040, .01), (.20, .036, .0)], [.050, .046, .038, .036, .028], 10); sculpte(F, lambda p: Sc.moins(f(p), Sc.box(p, (-.34 , .05, 0), (.085 + .0, .2, .2)) + .022 * Sc.crete(p * np.array([.2, 1, 1], 'f4'), 50, 3), .0), (-.34, -.01, -.08), (.24, .13, .10), .0075, 900, lambda p, n: melc(pe(p, n), C3('#6a4a2c'), ss(-.232, -.246, p[:, 0] + .008 * fbm(p, 60, 2))), 'plastique'); q = q_(2)
    [F.tube([(-.24, .052 + math.sin(a) * r, math.cos(a) * r), (-.27 - l * .5, .052 + math.sin(a) * r * 1.02, math.cos(a) * r), (-.27 - l, .052 + math.sin(a) * r * 1.1, math.cos(a) * r * 1.1)], [.0075, .006, .0012], 4, 'bois', nuance('#8a6238', q.uniform(.7, 1.25))) for a, r, l in ((q.uniform(0, 6.28), q.uniform(.005, .040), q.uniform(.005, .075)) for _ in range(20))]; F.tube([(-.24, .052, 0), (-.33, .058, .01), (-.36, .062, .03)], .005, 5, 'metal', ROUILLE); rebord(F, (-.002, .047, .018), .0385, .0035, 14, 'x', col='#4a3a2c')
    gant(F, (.205, .034, -.002), (1, -.05, -.10), (0, 1, .25), '#141216', .55, 3, 1.12); F.cyl((.165, .038, .003), (.215, .034, -.002), .0355, .0345, 14, 'cuir', '#141216'); rebord(F, (.168, .038, .003), .0355, .0045, 14, 'x', mat='cuir', col='#1c1a1f'); tache(F, plan_y(.002), (-.30, .02), (.07, .05), (0, 1, 0), ('#4a3a26', '#2c2118'), 'uni', 2, 13); return F
# ── poupées ──
def _poupee(F, graine=0, sale=.5, tris=(420, 320)):
    """Poupée de chiffon assise (31 cm), yeux cousus, regarde +z."""
    q = q_(graine); T1 = ('#a8957a', '#9c8a72', '#ab9a82')[graine % 3]; RO = ('#4d2a2c', '#3a4038', '#3f3a4a', '#6a5a44')[graine % 4]; CH = ('#2a1a12', '#5a3a1c', '#16120f')[graine % 3]; t = q.uniform(-.25, .25); inc = q.uniform(-.2, .2)
    R = Sc.rotz(inc) @ Sc.rotx(.18); H = A3(math.sin(-inc) * .06, .222, .010); tete = lambda p: Sc.U(Sc.ell(loc(p, H, R), (0, 0, 0), (.054, .055, .049)), Sc.ell(loc(p, H, R), (0, -.022, .010), (.040, .030, .038)), .02) - .0012 * Sc.fbm(p, 50, 2, graine); peau_ = use(T1, 30, .16, '#5a4632', .55 - sale * .5, graine); sculpte(F, tete, H - .075, H + .075, .0072, tris[1], peau_, 'tissu')
    ro = lambda p: Sc.U(Sc.U(Sc.cap(p, (0, .165, 0), (0, .10, 0), .030, .050), Sc.ell(p, (0, .040, .020), (.092, .042, .085)), .05), np.minimum(Sc.cap(p, (.030, .155, 0), (.075, .095, .030), .019, .017), Sc.cap(p, (-.030, .155, 0), (-.080, .10, .020), .019, .017)), .015) + pli(p, 40, .004, graine); sculpte(F, lambda p: np.maximum(ro(p), -p[:, 1] + .001), (-.12, -.004, -.09), (.12, .205, .13), .0085, tris[0], use(RO, 26, .25, '#1f1814', .25, graine), 'tissu', ech=5.); L = [(.034, .10), (-.040, .085)]
    [F.tube([(x, .030, .06), (x * 1.2, .028, .13), (x * 1.35, .026, .175)], .0150, 7 if tris[0] > 300 else 5, 'tissu', T1) for x, _ in L]; [F.tube([(x * 1.35, .030, .172), (x * 1.45, .042, .192), (x * 1.5, .052, .190)], [.017, .018, .015], 7 if tris[0] > 300 else 5, 'cuir', '#1c1613') for x, _ in L]; [F.boule((s * .078, .088, .036) if s > 0 else (-.084, .093, .026), .0165, 7 if tris[0] > 300 else 5, 'tissu', T1) for s in (-1, 1)]; g = lambda P: H + (np.stack([P[:, 0], P[:, 1], np.sqrt(np.maximum(.0505 ** 2 - (P[:, 0] * .93) ** 2 - (P[:, 1] * .9) ** 2, .0002)) + .001], 1)) @ np.asarray(R).T
    for s in (-1, 1): [ruban(F, g, [(s * .0195 - .0085 * a, .008 - .0085 * b), (s * .0195, .008), (s * .0195 + .0085 * a, .008 + .0085 * b)], .0028, (0, 0, 1), '#0d0b0c', 'uni', .0012) for a, b in ((1, 1), (1, -1))]
    ruban(F, g, [(-.017, -.024), (-.006, -.027), (.006, -.027), (.017, -.023)], .0018, (0, 0, 1), '#3a100e', 'uni', .001); [ruban(F, g, [(x, -.0305), (x, -.0205)], .0014, (0, 0, 1), '#0d0b0c', 'uni', .0014) for x in (-.013, -.0045, .0045, .013)]; h = lambda P: g(P)
    for i in range(12): a = -2.2 + i * .4; b = A3(math.sin(a) * .050, .028 + .012 * math.cos(a), -math.cos(a) * .030 - .004); e = A3(math.sin(a) * .062, -.075 - q.uniform(0, .04), -math.cos(a) * .036 - .012); F.tube([H + np.asarray(R) @ A3(0, .054, -.004), H + np.asarray(R) @ b, H + np.asarray(R) @ ((b + e) / 2 + A3(math.sin(a) * .008, 0, 0)), H + np.asarray(R) @ e], [.008, .0115, .0100, .004], 3 if tris[0] < 300 else 5, 'tissu', nuance(CH, q.uniform(.8, 1.3)))
    F.boule(H + np.asarray(R) @ A3(0, .011, -.010), (.0565, .0565, .0495), 9 if tris[0] > 300 else 6, 'tissu', nuance(CH, .8)); F.tube([H + np.asarray(R) @ A3(-.045, .038, .022), H + np.asarray(R) @ A3(-.016, .046, .034), H + np.asarray(R) @ A3(.016, .046, .034), H + np.asarray(R) @ A3(.045, .038, .022)], [.009, .010, .010, .009], 5, 'tissu', CH); ruban(F, lambda P: np.stack([P[:, 0], P[:, 1], .034 + (.17 - P[:, 1]) * .55], 1), [(0, .158), (0, .10)], .004, (0, 0, 1), '#8a7f68', 'tissu', .008); return F
@obj('poupee')
def poupee():
    F = Forme(); _poupee(F, 0, .9, (620, 520)); tache(F, lambda P: np.stack([P[:, 0], P[:, 1], .062 + (.12 - P[:, 1]) * .55], 1), (-.02, .085), (.018, .016), (0, .3, 1), ('#4a100e', '#2a0606'), 'uni', 3, 13, .006, coule=.02); return F
@obj('poupees_mur', 'poupees_face', solide=(1.06, 1.3, .30), portee=60., force=.55)
def poupees(v):
    """Étagère de 9 poupées (1,06 × 1,32 × 0,30), dos à z = -0,15 ; elles tournent le dos (mur) ou regardent (face)."""
    F = Forme(); C = use('#4a382a', 7, .22, '#2a1e16', .1, 3); q = q_(4)
    for y in (.06, .48, .90): s = Forme(); s.boite((0, y, 0), (1.0, .024, .28), 'bois', '#ffffff', .003, decoupe=.2); F.brut(s.V[0], s.N[0], s.U[0], s.F[0], 'bois', C(s.V[0], s.N[0]))
    F.boite((0, 1.305, 0), (1.06, .028, .30), 'bois', '#4a382a', .004); [F.boite((s * .512, .652, 0), (.026, 1.30, .29), 'bois', '#46352a', .003) for s in (-1, 1)]; [F.boite((-.41 + i * .205, .67, -.143), (.200, 1.24, .010), 'bois', nuance('#33271e', .8 + .3 * q.random()), 0) for i in range(5)]
    for i in range(9): x, y = -.33 + (i % 3) * .33 + q.uniform(-.02, .02), (.072, .492, .912)[i // 3]; a = q.uniform(-9, 9); s = Forme(); F.pile.append(T_(x, y, .0 if v else -.01, 0 if v else 180, a)); _poupee(F, i, .6, (170, 170)); F.pile.pop()
    [F.tube([(x, y - .02, .141), (x + .01, y - .05, .146), (x - .005, y - .09, .143)], [.004, .003, .002], 4, 'uni', '#8a8272') for x, y in ((-.42, .92), (.18, .50))] if 0 else None; return F
def T_(x, y, z, r, a):
    F = Forme(); g = F.la((x, y, z), (0, r + a, 0)); g.__enter__(); return F.pile[-1]
# ── encre et chair ──
@obj('cocon', solide=(.9, 1.8, .4), portee=80.)
def cocon():
    """Forme humaine prise dans l'encre, contre un mur (dos à z = 0)."""
    F = Forme(); B = [((0, 1.55, .15), (.095, .125, .115)), ((0, 1.22, .13), (.20, .22, .13)), ((0, .92, .12), (.165, .20, .115))]
    def f(p):
        d = None
        for c, r in B: e = Sc.ell(p, c, r); d = e if d is None else Sc.U(d, e, .09)
        for P, R in (([(.17, 1.33, .13), (.33, 1.10, .13), (.30, .84, .19)], [.062, .052, .040]), ([(-.17, 1.33, .13), (-.36, 1.42, .11), (-.44, 1.62, .13)], [.062, .050, .038]), ([(.09, .84, .12), (.13, .48, .16), (.10, .14, .11)], [.092, .068, .052]), ([(-.09, .84, .12), (-.12, .48, .13), (-.14, .12, .10)], [.092, .068, .052])): d = Sc.U(d, Sc.tube(p, P, R, 8), .05)
        d = Sc.moins(d, Sc.ell(p, (.0, 1.505, .262), (.026, .036, .030)), .02); d = Sc.moins(d, Sc.ell(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1), (.036, 1.575, .252), (.022, .016, .022)), .015); m = Sc.ell(p, (0, .92, .0), (.40, .93, .075)) - .05 * Sc.fbm(p, 4, 3, 3); d = Sc.U(d, m, .10)
        for i, (a, l) in enumerate(((.3, .62), (.9, .58), (1.45, .60), (2.1, .62), (2.75, .60), (3.5, .62), (4.1, .7), (5.2, .72), (5.8, .66))): c = A3(0, 1.0, .02); e = c + A3(math.cos(a) * l, math.sin(a) * l * 1.22, -.012); d = Sc.U(d, Sc.tube(p, [c + (e - c) * .35, c + (e - c) * .7 + A3(.03 * math.sin(i * 2), .03, 0), e], [.060, .030, .008], 7), .05)
        return np.maximum(d - .008 * Sc.crete(p * np.array([1.6, .55, 1.6], 'f4'), 7, 4), -p[:, 2])
    def c(p, n): b = fbm(p, 7, 3, 2); C = np.tile(C3('#0f0c10'), (len(p), 1)) * (1 + .6 * b)[:, None]; return melc(C, C3('#3a0d10'), ss(.15, .45, fbm(p * [1, .5, 1], 9, 2, 5)) * .55)
    sculpte(F, f, (-.80, .0, -.02), (.80, 1.95, .34), .021, 3000, c, 'encre'); q = q_(4); [F.tube([(x, y, z), (x + .01, y - l * .5, z + .006), (x, y - l, z)], [.010, .005, .009], 5, 'encre', '#0f0c10') for x, y, z, l in ((.30, .80, .215, .14), (-.44, 1.56, .15, .10), (0, 1.47, .25, .09), (.12, .84, .215, .12))]; gant(F, (-.445, 1.66, .13), (-.25, 1, .45), (.2, .3, -1), use('#17131a', 30, .4, '#0c0a0d', .1), 1.0, 3); flaque_(F, (0, .20), (.55, .26), ('#141015', '#0b090c'), 3, y=.004); return F
@obj('amas_chair', solide=(.7, .5, .7), portee=60.)
def amas_chair():
    F = Forme(); q = q_(8); B = [(q.uniform(-.24, .24), q.uniform(.08, .34), q.uniform(-.22, .22), q.uniform(.09, .17)) for _ in range(13)]
    def f(p):
        d = Sc.ell(p, (0, .14, 0), (.34, .22, .31))
        for x, y, z, r in B: d = Sc.U(d, Sc.ell(p, (x, y, z), (r, r * .85, r)), .035)
        return np.maximum(d - .012 * Sc.crete(p, 9, 3) - .004 * Sc.fbm(p, 30, 2, 5), -p[:, 1])
    def c(p, n): b = fbm(p, 9, 3, 1); C = np.tile(C3('#4a0f10'), (len(p), 1)) * (1 + .5 * b)[:, None]; C = melc(C, C3('#8a4a3c'), ss(.12, .4, fbm(p, 7, 3, 7)) * .6); C = melc(C, C3('#a08a68'), ss(.3, .5, fbm(p, 11, 2, 11)) * .6); return melc(C, C3('#170406'), ss(.15, .5, fbm(p, 12, 2, 9)) * .8)
    sculpte(F, f, (-.46, -.01, -.44), (.46, .56, .44), .0145, 2300, c, 'encre')
    for i in range(12): a = i * .5236 + q.uniform(-.2, .2); P = [(math.cos(a + k * .16 * (1 if i % 2 else -1)) * r, y, math.sin(a + k * .16 * (1 if i % 2 else -1)) * r * .95) for k, (r, y) in enumerate(((.24, .20), (.34, .07), (.42, .014), (.50 + q.uniform(0, .10), .006), (.58 + q.uniform(0, .14), .003)))]; F.tube(Sc.courbe(P, 11), np.linspace(.019, .003, 11), 5, 'encre', nuance('#5a1614', q.uniform(.6, 1.1)))
    flaque_(F, (0, 0), (.50, .47), ('#3d0a0a', '#210505'), 3, y=.0035); return F
# ── mobilier ──
@obj('table_sangles', solide=(.86, .8, 1.98), portee=80.)
def table_sangles():
    """Lit de fer vide à sangles, long selon z (tête vers -z), dessus à 0,72 m."""
    F = Forme(); C = '#7d7d74'; T = lambda P, r=.016, n=8: F.tube(P, r, n, 'metal_peint', C)
    for s in (-1, 1): T([(s * .39, .60, -.94), (s * .39, .60, .94)], .018); [T([(s * .39, .10, z), (s * .39, h, z)], .019) for z, h in ((-.94, 1.10), (.94, .92))]; [(F.boite((s * .39, .095, z), (.03, .05, .04), 'metal', '#4a4846', .004), F.cyl((s * .39 - .014, .05, z + .02), (s * .39 + .014, .05, z + .02), .05, n=14, mat='plastique', col='#1c1b1f', biseau=.005)) for z in (-.94, .94)]
    for z, h in ((-.94, 1.10), (.94, .92)): T([(-.39, h, z), (-.37, h + .035, z), (.37, h + .035, z), (.39, h, z)]); T([(-.39, .60, z), (.39, .60, z)]); T([(-.39, .22, z), (.39, .22, z)], .012, 6); [T([(x, .60, z), (x, h + .03, z)], .009, 6) for x in (-.2, 0, .2)]
    [F.boite((0, .606, z), (.78, .006, .035), 'metal', '#5a554c', 0) for z in np.arange(-.84, .9, .21)]; ma = lambda p: Sc.box(p, (0, .672, 0), (.365, .055, .92), .045) + .010 * ss(.3, 0, np.abs(p[:, 0])) * ss(.72, .3, np.abs(p[:, 2])) + .004 * Sc.fbm(p, 9, 2, 3) + .006 * (np.exp(-((np.mod(p[:, 2] + .15, .30) - .15) / .012) ** 2) * (p[:, 1] > .69)); sculpte(F, ma, (-.40, .60, -.96), (.40, .75, .96), .0175, 1500, tachee(use('#8d846c', 7, .16, '#5a4c34', .1, 2), [((.05, .72, -.35), (.20, .1, .24), .95), ((-.10, .72, .25), (.16, .1, .20), .8), ((.0, .72, .68), (.10, .1, .14), .6)], '#3a100d', 9, 4), 'tissu'); CU = use('#3a2517', 26, .3, '#1c120c', .15)
    for z, ouv in ((-.52, 0), (-.05, 1), (.55, 0)):
        for s in (-1, 1):
            fin = .02 if not ouv else .16; P = [(s * .40, .60, z), (s * .405, .70, z), (s * .36, .735, z), (s * .22, .728, z + s * .01), (s * fin, .727, z + (0 if not ouv else s * .05))] if not (ouv and s < 0) else [(s * .40, .60, z), (s * .415, .50, z + .02), (s * .41, .38, z), (s * .43, .30, z + .04)]; V = []; P = Sc.courbe(P, 11)
            for i, p in enumerate(P): t = P[min(i + 1, 10)] - P[max(i - 1, 0)]; n = np.cross(A3(0, 0, 1), t); n = n / (np.linalg.norm(n) + 1e-9) * .004; V += [p + A3(0, 0, .026) + n, p + A3(0, 0, -.026) + n, p + A3(0, 0, -.026) - n, p + A3(0, 0, .026) - n]
            T4 = [t for i in range(10) for j in range(4) for a, b in (((i * 4 + j), (i * 4 + (j + 1) % 4)),) for t in ((a, b, b + 4), (a, b + 4, a + 4))]; pose(F, V, T4 + [(0, 3, 2), (0, 2, 1), (40, 41, 42), (40, 42, 43)], 'cuir', CU, angle=40)
        if not ouv: F.tube([(-.03, .738, z - .034), (.03, .738, z - .034), (.03, .738, z + .034), (-.03, .738, z + .034), (-.03, .738, z - .034)], .0045, 5, 'metal', '#8d8a80'); F.tube([(-.03, .740, z), (.035, .741, z)], .0032, 5, 'metal', '#8d8a80')
    flaque_(F, (.12, -.30), (.17, .24), ('#3a0f0d', '#240707'), 4, 'uni', .003); return salit(F, .35, '#3d2c1c', .5, 3, .16)
def _hache(F):
    """Hache le long de +x, fer au bout, tranchant vers -y."""
    M_ = use('#7a5c3a', 16, .22, '#3a2718', .15, 2); s = Forme(); s.tube(Sc.courbe([(-.36, .012, 0), (-.30, -.004, 0), (-.10, .004, 0), (.15, .002, 0), (.36, .0, 0)], 13), [.017, .0155, .0145, .0145, .015, .0155, .016, .0165][:1][0], 8, 'bois', '#ffffff'); V = s.V[0]; V[:, 2] *= .72; F.brut(V, s.N[0], s.U[0], s.F[0], 'bois', M_(V, s.N[0])); C = [(.275, .030), (.365, .030), (.368, -.02), (.385, -.075), (.415, -.135), (.34, -.148), (.265, -.140), (.283, -.075), (.280, -.02)]; P, T, (B,) = decoupe(C, (), .035, .03); e = .0145 * ss(-.150, -.05, P[:, 1]) + .0008; m = len(P); j = np.roll(B, -1)
    f = tachee(lambda p, n: melc(melc(np.tile(C3('#4d4b4c'), (len(p), 1)) * (1 + .35 * fbm(p, 40, 3, 3))[:, None], C3(ROUILLE), ss(.1, .5, fbm(p, 24, 2, 7)) * .8), C3('#a3a19c'), ss(-.118, -.138, p[:, 1])), [((.34, -.12, 0), (.09, .06, .05), .95)], SANG_SEC, 30, 2); pose(F, np.concatenate([np.c_[P, e], np.c_[P, -e]]), np.concatenate([T, T[:, ::-1] + m, np.c_[B, B + m, j + m], np.c_[B, j + m, j]]), 'metal', f, angle=32); return F
@obj('hache')
def hache():
    """Posée à plat, manche selon x."""
    F = Forme()
    with F.la((0, .017, 0), (-90, 0, 0)): _hache(F)
    tache(F, plan_y(.002), (.36, .13), (.06, .035), (0, 1, 0), ('#3d0a0a', '#210505'), 'encre', 3, 13); return F
@obj('billot_hache', solide=(.52, .55, .52), portee=60.)
def billot_hache():
    F = Forme(); n = 26; a = np.arange(n) / n * 2 * math.pi; q = q_(2); r = .235 * (1 + .05 * np.sin(a * 3 + 1) + .035 * np.sin(a * 7) + q.uniform(-.02, .02, n)); Y = [0, .02, .18, .36, .49, .505]; k = [1.09, 1.06, 1.0, .985, .985, .955]; V = np.concatenate([np.c_[np.cos(a) * r * s, np.full(n, y), np.sin(a) * r * s] for y, s in zip(Y, k)]); T = [t for i in range(5) for j in range(n) for A, B in ((i * n + j, i * n + (j + 1) % n),) for t in ((A, A + n, B + n), (A, B + n, B))]; pose(F, V, T, 'ecorce', use('#4a3a2c', 12, .35, '#241a13', .15), angle=60)
    C = np.array([(math.cos(x) * R_ * w, math.sin(x) * R_ * w) for w in (.2, .45, .7, .9, .955 / 1.) for x, R_ in zip(a, r)]); W = np.concatenate([[(0, .505, 0)], np.c_[C[:, 0], np.full(len(C), .505), C[:, 1]]]); W[1:, 1] += np.r_[q.uniform(-.004, .002, 4 * n), np.zeros(n)]; T = [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)] + [t for i in range(4) for j in range(n) for A, B in ((1 + i * n + j, 1 + i * n + (j + 1) % n),) for t in ((A, B, B + n), (A, B + n, A + n))]; pose(F, W, T, 'bois', tachee(lambda p, m: np.tile(C3('#8a6a46'), (len(p), 1)) * (1 + .18 * np.sin(np.hypot(p[:, 0], p[:, 2]) * 150) + .2 * fbm(p, 20, 2, 3))[:, None], [((.02, .505, .03), (.15, .1, .13), 1.), ((-.13, .505, -.08), (.08, .1, .09), .8)], '#33090a', 12, 2), angle=40); up = plan_y(.506); [ruban(F, up, [(x, z), (x + dx, z + dz)], .005, (0, 1, 0), '#1c0d0a', 'uni', .0015) for x, z, dx, dz in ((-.10, .08, .10, -.03), (-.05, .12, .11, -.02), (.05, -.08, .09, .05), (-.12, -.02, .07, .05), (.02, .06, .10, .03))]
    with F.la((-.085, .565, .02), (0, 14, 34)):
        with F.la((-.30, .115, 0), None) if 0 else F.la((-.33, .085, 0), None): _hache(F)
    f = lambda P: np.stack([np.cos(P[:, 0]) * .243, P[:, 1], np.sin(P[:, 0]) * .243], 1); [tache(F, f, (x, .47), (.22, .04), (math.cos(x), 0, math.sin(x)), ('#4a0f0d', '#2a0606'), 'encre', i, 13, .010, coule=l) for i, (x, l) in enumerate(((1.2, .26), (1.75, .14), (2.6, .20), (.4, .10)))]; flaque_(F, (.02, .30), (.20, .13), ('#3d0a0a', '#210505'), 4, y=.004); [F.boite((x, .012, z), (.11, .02, .035), 'bois', '#8a6a46', .003, (0, r_, 4)) for x, z, r_ in ((.36, .16, 20), (-.34, .22, -50), (.30, -.24, 70))]; return F
