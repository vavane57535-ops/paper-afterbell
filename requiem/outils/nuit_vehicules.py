"""Véhicules de la trousse « nuit » : camionnette, berline (et son épave), quad, vélo. Avant vers +z, gauche en +x, roues et volants séparés."""
from nuit_outils import *
# ── carrosserie : côtés paramétrés en (z, y), dessus en (z, u) avec u de -1 à 1, faces avant et arrière en (u, t) ──
class Caisse:
    def __init__(s, F, haut, larg, prof, bombe, zb=None, bosses=(), av=.08, ar=.05, pente_av=0., ybas=.4):
        """haut : ligne du bord supérieur [(z, y)…] ; larg : demi-largeur selon y ; prof : retrait selon z ; bombe : flèche du dessus selon z ; zb : avancée du pare-brise selon z."""
        s.F, s.H, s.L, s.Pr, s.B, s.Zb, s.bo, s.av, s.ar, s.ybas, s.pav = F, np.array(sorted(haut), float), np.array(larg, float), np.array(sorted(prof), float), np.array(sorted(bombe), float), np.array(zb or [(0, 0)], float), bosses, av, ar, ybas, pente_av; s.z0, s.z1 = s.H[0, 0], s.H[-1, 0]
    def ye(s, z): return np.interp(z, s.H[:, 0], s.H[:, 1])
    def xe(s, z, y): return np.interp(y, s.L[:, 0], s.L[:, 1]) - np.interp(z, s.Pr[:, 0], s.Pr[:, 1])
    def choc(s, V):
        for c, r, d in s.bo: k = np.exp(-(((V - A3(*c)) / np.broadcast_to(np.asarray(r, float), 3)) ** 2).sum(1)); V = V + k[:, None] * A3(*d)
        return V
    def cote(s, sg, e=0.):
        def f(P): z, y = P[:, 0], P[:, 1]; k = ss(.05, 0, s.ye(z) - y) * .012; return s.choc(np.stack([sg * (s.xe(z, y) - k - e), y, z], 1))
        return f
    def dessus(s, e=0.):
        def f(P): z, u = P[:, 0], P[:, 1]; a = np.abs(u); y = s.ye(z); return s.choc(np.stack([u * (s.xe(z, y) - .012), y + np.interp(z, s.B[:, 0], s.B[:, 1]) * (1 - a ** 2.6) - e, z + np.interp(z, s.Zb[:, 0], s.Zb[:, 1]) * (1 - a ** 2.4)], 1))
        return f
    def bout(s, av=1):
        z = s.z1 if av else s.z0; g = 1 if av else -1; b = s.av if av else s.ar
        def f(P): u, t = P[:, 0], P[:, 1]; yh = s.ye(z) + np.interp(z, s.B[:, 0], s.B[:, 1]) * (1 - np.abs(u) ** 2.6); y = s.ybas + t * (yh - s.ybas); return s.choc(np.stack([u * (s.xe(z, y) - .012 * ss(.9, 1, t)), y, z + g * (b + (s.pav * (1 - t) if av else 0)) * (1 - np.abs(u) ** 2.4)], 1))
        return f
def arche(z, y, r, y0, n=9): a = math.asin(np.clip((y0 - y) / r, -1, 1)); return cercle((z, y), r, math.pi - a, a, n, True)
def symz(q): return [(x, y) for x, y in q]
def jante(F, r, L, col='#77756f', trous=5, chapeau=1, rouille=.6, n=24):
    """Jante des deux côtés, face extérieure vers +x."""
    with F.la((0, 0, 0), (0, 0, -90)):
        F.tour((0, 0, 0), [(r, L * .36), (r * .93, L * .33), (r * .88, L * .14), (r * .62, L * .10), (r * .52, L * .20), (r * .30, L * .22), (0, L * .22)], n, 'metal', col); F.tour((0, 0, 0), [(0, -L * .05), (r * .6, -L * .05), (r * .9, -L * .30), (r, -L * .36)], n - 4, 'metal', nuance(col, .5))
        if chapeau: F.tour((0, 0, 0), [(r * .27, L * .20), (r * .27, L * .27), (r * .20, L * .31), (0, L * .32)], 14, 'metal', nuance(col, 1.25))
        for i in range(trous * 2):
            a = i / trous * math.pi; k = i % 2
            if k: F.cyl((math.cos(a) * r * .74, L * .05, math.sin(a) * r * .74), (math.cos(a) * r * .74, L * .127, math.sin(a) * r * .74), r * .085, n=8, mat='uni', col='#08080a')
            else: F.cyl((math.cos(a) * r * .40, L * .2, math.sin(a) * r * .40), (math.cos(a) * r * .40, L * .265, math.sin(a) * r * .40), r * .055, n=6, mat='metal', col=ROUILLE)
    q = np.random.default_rng(int(r * 1000)); f = lambda P: np.stack([np.interp(np.hypot(P[:, 0], P[:, 1]), [0, r * .30, r * .52, r * .62, r * .88, r * .93, r], [L * .22, L * .22, L * .20, L * .10, L * .14, L * .33, L * .36]), P[:, 0], P[:, 1]], 1)
    [tache(F, f, (math.cos(a) * d, math.sin(a) * d), r * q.uniform(.07, .2), (1, 0, 0), ('#7a4526', '#40200f'), 'metal', i, 9, .002) for i, (a, d) in enumerate((q.uniform(0, 6.28), q.uniform(.35, .86) * r) for _ in range(int(16 * rouille)))]; return F
def volant(F, R=.2, col='#1a191c', branches=((0, 1), (180, 1), (270, 1)), e=.015, moyeu=.055, klaxon=None):
    """Volant centré à l'origine, plan xy ; la face vue par le conducteur est tournée vers -z."""
    a = np.linspace(0, 2 * math.pi, 37); anneau(F, np.stack([np.cos(a) * R, np.sin(a) * R, 0 * a], 1), e * (1 + .10 * (np.arange(36) % 2)), 8, 'cuir', col)
    for d, _ in branches: c, s_ = math.cos(R_(d)), math.sin(R_(d)); F.tube([(c * moyeu * .6, s_ * moyeu * .6, .034), (c * R * .5, s_ * R * .5, .026), (c * (R - .004), s_ * (R - .004), 0)], [.019, .013, .011], 6, 'plastique', nuance(col, 1.15)); F.boite((c * R * .5, s_ * R * .5, .012), (R * .7, .026, .006), 'metal', '#5c5a58', .002, (0, 0, d))
    F.cyl((0, 0, .05), (0, 0, .0), moyeu, moyeu * .9, 14, 'plastique', col, biseau=.006); F.cyl((0, 0, .002), (0, 0, -.006), moyeu * .62, n=14, mat='plastique', col=klaxon or '#2c2a2e'); F.cyl((0, 0, .05), (0, 0, .16), .032, .042, 10, 'plastique', '#201f23')
    [ruban(F, plan_z(-e * .9), [(math.cos(R_(x)) * (R - .003), math.sin(R_(x)) * (R - .003)) for x in np.linspace(b, b + w, 6)], .012, (0, 0, -1), '#4b3b2c', 'cuir', .0) for b, w in ((25, 40), (118, 30))]; return F
# ── camionnette ──
VAN = dict(roues=((.80, .34, 1.62), (-.80, .34, 1.62), (.80, .34, -1.42), (-.80, .34, -1.42)), volant=(.45, 1.11, .93), incl=.66)
def _van_caisse(F): return Caisse(F, [(-2.47, 1.92), (-2.40, 1.985), (.72, 2.0), (.82, 1.97), (1.60, 1.20), (1.72, 1.14), (2.32, 1.01), (2.42, .94)], [(.35, .885), (.55, .935), (.92, .965), (1.2, .95), (2.0, .825)], [(-2.47, .05), (-2.2, .0), (1.5, 0), (2.0, .03), (2.42, .11)], [(-2.47, .03), (-2.25, .13), (.7, .14), (.86, .11), (1.6, .05), (1.75, .07), (2.42, .05)], [(-2.47, -.03), (-2.2, 0), (.5, 0), (.82, .06), (1.6, .14), (1.9, .12), (2.42, .09)], bosses=(((.95, .72, .35), (.2, .16, .34), (-.035, 0, 0)), ((-.95, .8, -.55), (.2, .22, .45), (.05, 0, 0)), ((.95, 1.05, -2.1), (.2, .2, .3), (-.03, 0, 0)), ((.55, .75, 2.5), (.25, .2, .2), (0, -.01, -.045)), ((-.3, 1.1, 2.1), (.3, .2, .25), (0, -.035, 0))), av=.09, ar=.03, ybas=.42)
def _van_teinte(p):
    C = np.tile(C3('#b3ab95'), (len(p), 1)); k = p[:, 1] < .955; C[k] = C3('#44585a'); return C
def cadran(F, c, r, val=.3, lueur=.0, col='#d8cfb0', tours=9):
    F.cyl((c[0], c[1], -.006), (c[0], c[1], .0), r * 1.1, n=18, mat='uni', col='#070709')
    for i in range(tours): a = R_(225 - 270 * i / (tours - 1)); u, v = math.cos(a), math.sin(a); w = .0016 * r / .05; F.quad((c[0] + u * r * .72 + v * w, c[1] + v * r * .72 - u * w, .0008), (c[0] + u * r * .94 + v * w, c[1] + v * r * .94 - u * w, .0008), (c[0] + u * r * .94 - v * w, c[1] + v * r * .94 + u * w, .0008), (c[0] + u * r * .72 - v * w, c[1] + v * r * .72 + u * w, .0008), 'uni', col, lueur=lueur)
    a = R_(225 - 270 * val); u, v = math.cos(a), math.sin(a); F.mail([(c[0] - v * .0025, c[1] + u * .0025, .002), (c[0] + v * .0025, c[1] - u * .0025, .002), (c[0] + u * r * .85, c[1] + v * r * .85, .002)], [(0, 1, 2)], 'uni', '#c8431f', lueur=lueur * 1.4); F.cyl((c[0], c[1], .001), (c[0], c[1], .005), r * .12, n=8, mat='plastique', col='#1a1a1c')
def _van_tableau(F, lueur=0., fond=True):
    """Bloc des cadrans, face au conducteur."""
    with F.la((.45, 1.205, 1.19), (-24, 180, 0)):
        if fond: F.boite((0, 0, -.02), (.40, .13, .03), 'uni', '#0b0b0d', .008)
        cadran(F, (-.095, 0), .052, 0, lueur); cadran(F, (.045, .0), .052, .0, lueur); cadran(F, (.145, .022), .026, .22, lueur, tours=5); cadran(F, (.145, -.036), .022, .6, lueur, tours=5)
        [F.quad(*[(x + a, -.052 + b, .001) for a, b in ((-.006, -.004), (.006, -.004), (.006, .004), (-.006, .004))], 'uni', c, lueur=lueur * 1.5 if j != 1 else lueur * .3) for j, (x, c) in enumerate(((-.035, '#c8431f'), (-.018, '#3f7a4a'), (-.001, '#c89a2f')))]
VZ_AV, VZ_M, VZ_AR = [(.30, 1.24), (1.33, 1.24), (1.36, 1.31), (.84, 1.875), (.30, 1.88)], [(-.88, 1.24), (.12, 1.24), (.12, 1.87), (-.88, 1.87)], [(-2.26, 1.24), (-1.06, 1.24), (-1.06, 1.87), (-2.22, 1.86)]
@obj('van', solide='propre', portee=130.)
def van():
    F = Forme(); K = _van_caisse(F); z0, z1 = K.z0, K.z1; P_ = peinture(_van_teinte, .42, .62, .3, .95, 3); FO = '#6f6a5f'; av, ar = 1.62, -1.42; RA = .43
    vit = [rond(v, .05) for v in (VZ_AV, VZ_M, VZ_AR)]; bas = [(z0, .42)] + arche(ar, .35, RA, .42, 11) + arche(av, .35, RA, .42, 11) + [(z1, .42)]; C = bas + [tuple(p) for p in K.H[::-1]]
    ligne = [(z, y) for z in np.arange(-2.42, 2.3, .24) for y in (.94, .97)]
    for sg in (1, -1):
        f = K.cote(sg); d = (sg, 0, 0); tole(F, C, vit, f, d, .215, P_, ep=.03, bord='#2a2724', plus=ligne)
        tole(F, C, vit, f, d, recto=False, dedans=dict(contour=[(z0 + .03, .55)] + arche(ar, .35, RA, .55, 9) + arche(av, .35, RA, .55, 9)[:-3] + [(1.70, 1.125), (1.60, 1.185), (.81, 1.962), (.70, 1.982), (-2.36, 1.968), (z0 + .03, 1.915)], pas=.24, ep=.035, mat='plastique', col=use(FO, 5, .14, '#3b352b', .1, 7)))
        [vitre(F, v, f, d, .014, .34) for v in vit]; [ruban(F, f, v, .030, d, '#141316', 'plastique', .003, .16, True) for v in vit]
        joints = [[(.22, 2.0 - .06), (.22, .50), (1.16, .50), (1.21, .72), (1.30, .86), (1.41, 1.0), (1.41, 1.36)], [(.235, .465), (1.17, .465)]] + ([[(.16, 1.95), (.16, .47), (-1.0, .47), (-1.0, 1.95), (.16, 1.95)], [(-1.05, 1.06), (-2.36, 1.06)]] if sg < 0 else [[(-.97, 1.95), (-.97, .47)]])
        [ruban(F, f, j, .009, d, '#0b0a0c', 'uni', .0016, .16) for j in joints]; ruban(F, f, [(-2.36, .955), (-1.02, .955), (.16, .955), (1.36, .955), (2.30, .955)], .048, d, '#1b1a1d', 'plastique', .006, .2); ruban(F, f, [(-2.40, 1.945), (.70, 1.955)], .022, d, '#2a2826', 'metal_peint', .008, .3)
        with F.la((0, 0, 0)):  # poignées, rétroviseur, bavettes
            for z, y in ((.36, 1.10), (-.02 if sg < 0 else 99, 1.10)):
                if z < 9: F.boite((sg * (K.xe(z, y) + .004), y, z), (.012, .05, .15), 'plastique', '#121114', .004); F.boite((sg * (K.xe(z, y) + .022), y + .008, z), (.014, .022, .12), 'metal', '#77756f', .005)
            x = sg * .97; F.tube([(sg * .90, 1.30, 1.40), (sg * 1.02, 1.32, 1.40), (sg * 1.06, 1.40, 1.38)], .011, 6, 'metal_peint', '#19181b'); F.tube([(sg * .88, 1.44, 1.32), (sg * 1.0, 1.46, 1.38), (sg * 1.06, 1.44, 1.38)], .009, 6, 'metal_peint', '#19181b')
            with F.la((sg * 1.07, 1.43, 1.37), (0, 180 - sg * 14, 0)): F.boite((0, 0, -.02), (.15, .25, .05), 'plastique', '#17161a', .018); F.boite((0, 0, .007), (.125, .22, .004), 'encre', '#3a4245', .002); fissure(F, plan_z(.0095), (.02, .03), .12, (0, 0, 1), 4 + sg, 6, '#e6ecec', .0014, .0006) if sg < 0 else 0
            F.boite((sg * .80, .30, -1.93), (.26, .26, .012), 'plastique', '#131214', .003, (6, 0, 0)); passage(F, av, .35, RA, .42, sg * .62, sg * .90); passage(F, ar, .35, RA, .42, sg * .62, sg * .90)
        q = np.random.default_rng(11 + sg); T_ = [(-2.3, .52), (-1.95, .62), (-.9, .5), (-.6, .47), (.1, .5), (.55, .49), (1.08, .60), (2.12, .62), (2.3, .8), (-1.42, .82), (1.62, .83), (-2.38, 1.3), (.2, 1.17), (-1.0, 1.9), (1.95, 1.0)]
        [tache(F, f, (z + q.uniform(-.06, .06), y), (q.uniform(.03, .10), q.uniform(.02, .055)), d, ('#7d4524', '#2d1710'), 'metal', i + 50 * (sg > 0), 9, .002, coule=q.uniform(0, .10) if y > .6 else 0) for i, (z, y) in enumerate(T_)]
        [ruban(F, f, [(a, y), (a + l * .5, y + q.uniform(-.02, .02)), (a + l, y + q.uniform(-.05, .05))], [.002, .006, .004, .002][:4] if False else .005, d, c, 'metal', .0018, .5) for a, y, l, c in ((-.7, .78, .8, '#8d8a80'), (-.6, .74, .6, '#6e3a1e'), (.4, .66, .5, '#8d8a80'), (-2.2, 1.0, .5, '#6e3a1e'), (1.9, .75, .35, '#8d8a80'))]
    # dessus : toit, pare-brise, capot
    f = K.dessus(); up = (0, 1, 0); PB = rond([(.885, -.845), (.885, .845), (1.535, .885), (1.535, -.885)], .06); tole(F, [(z, -1) for z in K.H[:, 0]] + [(z, 1) for z in K.H[::-1, 0]], [PB], f, up, .21, P_, ep=.03, bord='#1c1a1b'); [tole(F, [], [], f, up, recto=False, dedans=dict(contour=[(.80, s * .88), (.80, s * .99), (1.62, s * .99), (1.60, s * .91)], trous=[], pas=.2, ep=.036, mat='plastique', col='#4c4941')) for s in (-1, 1)]
    tole(F, [], [], f, up, recto=False, dedans=dict(contour=[(z0 + .04, -.985), (.86, -.985), (.86, .985), (z0 + .04, .985)], trous=[], pas=.32, ep=.045, mat='uni', col=use('#6d6557', 4, .12, '#40372a', .05, 5)))
    vitre(F, PB, f, up, .014, .28); ruban(F, f, PB, .036, up, '#121114', 'plastique', .004, .14, True); [ruban(F, f, [(1.72, -.93), (1.70, 0), (1.72, .93)], .010, up), [ruban(F, f, [(1.74, s * .93), (2.40, s * .90)], .010, up) for s in (-1, 1)]]
    fissure(F, f, (1.30, -.52), .34, up, 3, 9, '#aab4b4', .0026); [tache(F, f, c, r, up, ('#5d523f', '#3d3428'), 'terre', i, 9, .002) for i, (c, r) in enumerate((((1.47, .78), (.05, .10)), ((1.49, -.70), (.04, .13)), ((1.50, .1), (.022, .16)), ((.93, -.70), (.03, .06)), ((1.1, .62), (.008, .008)), ((1.2, .1), (.007, .006)), ((1.05, -.2), (.006, .006)), ((1.36, .42), (.008, .005))))]
    [(F.tube([f(np.array([[1.66, a]]))[0] + [0, .012, 0], f(np.array([[1.52, a + .10]]))[0] + [0, .022, .012], f(np.array([[1.40, a + .52]]))[0] + [0, .012, .008]], [.008, .006, .004], 5, 'metal_peint', '#0f0e10'), F.tube([f(np.array([[1.48 + .02 * abs(t), a + .28 + t * .30]]))[0] + [0, .010, .006] for t in (-1, 0, 1)], .006, 4, 'plastique', '#0f0e10')) for a in (-.72, .06)]
    [tache(F, f, (z, u), (a, b), up, ('#7d4524', '#2d1710'), 'metal', 70 + i, 12, .002) for i, (z, u, a, b) in enumerate(((2.30, .5, .07, .10), (2.36, -.2, .03, .16), (1.85, -.75, .10, .05), (2.1, .1, .05, .04), (-2.3, .3, .06, .12), (-.9, -.93, .2, .03), (.3, .92, .14, .03)))]; [F.boite((s * .74, 2.055, z), (.05, .05, .06), 'metal_peint', '#1c1b1e', .008) for s in (-1, 1) for z in (-2.05, -.75, .45)]; [F.tube([(s * .74, 2.095, -2.15), (s * .74, 2.10, .55)], .013, 6, 'metal_peint', '#1c1b1e') for s in (-1, 1)]; [F.tube([(-.76, 2.10, z), (0, 2.165, z), (.76, 2.10, z)], .012, 6, 'metal_peint', '#1c1b1e') for z in (-2.05, -.75, .45)]
    # face avant
    f = K.bout(1); d = (0, 0, 1); q4 = [(-1, 0), (1, 0), (1, 1), (-1, 1)]; tole(F, q4, [], f, d, .18, P_); z_ = lambda u, t: f(np.array([[u, t]]))[0]
    F.boite((0, .745, 2.505), (.98, .20, .03), 'plastique', '#0e0d10', .01); [F.boite((0, .675 + .035 * i, 2.522), (.94, .012, .016), 'metal', '#6f6d68' if i != 2 else '#4a3a2c', .003, (0, 0, .8 * (i == 2))) for i in range(5)]
    for s in (-1, 1):
        x, y, z = s * .655, .745, 2.478
        with F.la((x, y, z), (0, s * 7, 0)): F.boite((0, 0, 0), (.27, .235, .04), 'plastique', '#121114', .015); F.tour((0, 0, .0), [(0, 0)], 3) if False else None
        with F.la((x, y, z + .022), (90, 0, 0)): F.tour((0, 0, 0), [(.100, 0), (.112, .012), (.104, .024), (.094, .016), (.070, -.02), (.02, -.035), (0, -.036)], 22, 'metal', '#a5a39c')
        F.boite((s * .855, .745, 2.415), (.055, .19, .05), 'plastique', '#8a4a1c', .012, (0, s * 40, 0))
    fa = lambda V: V - np.c_[0 * V[:, 0], .012 * np.sin(V[:, 0] * 5), .10 * np.abs(V[:, 0] / .95) ** 3.2 + .03 * np.exp(-((V[:, 0] - .6) / .2) ** 2)]; balaye(F, [(2.50, .37), (2.585, .385), (2.60, .43), (2.60, .53), (2.575, .565), (2.50, .565)], -.95, .95, 14, 'plastique', use('#262529', 6, .2, '#4c4a47', .25), f=fa); [balaye(F, [(2.10, .38), (2.49, .38), (2.49, .565), (2.10, .56)], s * .90, s * .955, 1, 'plastique', '#262529') for s in (-1, 1)]; plaque(F, (0, .475, 2.607))
    F.cyl((.5, .47, 2.56), (.5, .47, 2.60), .02, n=8, mat='metal', col=ROUILLE); F.tube([(-.5, .36, 2.5), (-.5, .33, 2.57), (-.44, .35, 2.60)], .012, 6, 'metal', '#5a4a3c')
    # arrière
    f = K.bout(0); d = (0, 0, -1); VR = [rond([(s * .09, .52), (s * .80, .52), (s * .77, .87), (s * .09, .87)][::s], .05) for s in (1, -1)]; tole(F, q4, VR, f, d, .21, P_, ep=.03, bord='#2a2724', dedans=dict(contour=[(-.95, .09), (.95, .09), (.95, .93), (-.95, .93)], pas=.24, ep=.035, col=use(FO, 5, .14, '#3b352b', .1, 8))); [(vitre(F, v, f, d, .014), ruban(F, f, v, .03, d, '#141316', 'plastique', .003, .12, True)) for v in VR]
    ruban(F, f, [(0, .04), (0, .97)], .012, d); ruban(F, f, [(-.93, .05), (-.93, .95), (.93, .95), (.93, .05), (-.93, .05)], .010, d); [F.cyl((s * .90, y - .05, -2.482), (s * .90, y + .05, -2.482), .014, n=7, mat='metal', col='#4d4038') for s in (-1, 1) for y in (.62, 1.12, 1.72)]; F.boite((.09, 1.08, -2.508), (.05, .13, .02), 'metal', '#77756f', .006); F.boite((-.10, 1.02, -2.508), (.16, .035, .02), 'plastique', '#121114', .006); F.tube([(.05, .52, -2.515), (.05, 1.18, -2.515), (.05, 1.78, -2.505)], .008, 5, 'metal', '#5a5854')
    [tache(F, f, c, r, d, ('#7d4524', '#2d1710'), 'metal', 90 + i, 12, .002, coule=.05) for i, (c, r) in enumerate((((-.7, .10), (.12, .04)), ((.55, .08), (.2, .03)), ((.3, .42), (.05, .03)), ((-.5, .93), (.09, .02))))]; [F.boite((s * .83, .80, -2.462), (.10, .30, .03), 'plastique', '#3a0d0e', .01) for s in (-1, 1)]; balaye(F, [(-2.47, .37), (-2.55, .39), (-2.56, .52), (-2.47, .54)], -.93, .93, 8, 'plastique', use('#262529', 6, .2, '#4c4a47', .25), f=lambda V: V + np.c_[0 * V[:, 0], 0 * V[:, 0], .05 * np.abs(V[:, 0] / .93) ** 3]); plaque(F, (-.38, .70, -2.512), (0, 180, 0)); F.tube([(-.6, .30, -1.9), (-.62, .27, -2.35), (-.62, .28, -2.52)], .028, 8, 'metal', ROUILLE)
    # dessous et plancher
    F.boite((0, .40, 0), (1.24, .05, 4.7), 'metal_peint', '#1d1b1b', .01); [F.boite((s * .80, .42, z), (.26, .04, l), 'metal_peint', '#1d1b1b', .005) for s in (-1, 1) for z, l in ((.10, 2.1), (-2.16, .55), (2.23, .3))]; F.boite((0, .535, -.38), (1.84, .03, 4.0), 'plastique', '#2b2927', .004, decoupe=.6); F.boite((0, .86, 1.67), (1.80, .72, .03), 'plastique', '#201f22', .004); F.boite((0, .66, 1.52), (1.24, .03, .36), 'plastique', '#232225', .004, (38, 0, 0)); [F.boite((0, .555, z), (1.7, .008, .012), 'metal', '#6a675f', 0) for z in (-2.2, -1.15, -.1)]
    # planche de bord
    DB = [(1.60, 1.195), (1.27, 1.185), (1.215, 1.165), (1.195, 1.12), (1.215, .94), (1.30, .86), (1.64, .84)]; balaye(F, DB, -.90, .90, 10, 'plastique', use('#34322f', 7, .16, '#171619', .2, 2), angle=50); balaye(F, [(1.40, 1.18), (1.34, 1.265), (1.20, 1.295), (1.155, 1.285), (1.165, 1.270), (1.22, 1.262), (1.24, 1.17)], .22, .68, 4, 'plastique', use('#2b2a2c', 7, .16, '#171619', .2, 2), angle=50); _van_tableau(F)
    with F.la((0, 1.055, 1.203), (-7, 180, 0)):  # console centrale : poste, chauffage, aérateurs
        F.boite((0, .02, .002), (.36, .22, .012), 'plastique', '#1a191c', .006); F.boite((0, .055, .010), (.19, .055, .012), 'plastique', '#0d0c0f', .003); F.boite((0, .062, .017), (.11, .016, .002), 'uni', '#39422f', 0); [F.cyl((s * .080, .052, .016), (s * .080, .052, .034), .013, .011, 9, 'plastique', '#3a383c') for s in (-1, 1)]; [F.boite((x, -.012, .012), (.10, .035, .006), 'plastique', '#0c0b0d', .002) for x in (-.115, .115)]; [F.boite((x, -.012 + y, .017), (.095, .005, .008), 'plastique', '#2c2a2e', 0, (24, 0, 0)) for x in (-.115, .115) for y in (-.010, 0, .010)]; [(F.cyl((x, -.062, .008), (x, -.062, .026), .017, .014, 10, 'plastique', '#29272b'), F.boite((x, -.056, .027), (.003, .012, .002), 'uni', '#c9c2ac', 0)) for x in (-.09, 0, .09)]; F.boite((0, .115, .010), (.06, .02, .008), 'plastique', '#8c2a16', .003)
    with F.la((-.50, 1.03, 1.196), (-7, 180, 0)): F.boite((0, -.01, .004), (.46, .17, .012), 'plastique', '#3a3834', .008); F.boite((0, .045, .014), (.07, .02, .01), 'plastique', '#121114', .004)
    F.boite((-.55, 1.196, 1.38), (.30, .004, .21), 'papier', '#b7ab8c', 0, (0, 17, 0)); F.boite((-.50, 1.199, 1.40), (.21, .003, .28), 'papier', '#a89a78', 0, (0, -26, 0)); tache(F, plan_y(1.2015), (-.46, 1.36), (.05, .035), up, ('#5d1a14', '#3a0f0c'), 'uni', 3); F.cyl((-.06, 1.19, 1.42), (-.055, 1.285, 1.43), .032, .038, 10, 'papier', '#a3957a'); F.boite((.80, 1.10, 1.198), (.10, .06, .01), 'plastique', '#0c0b0d', .003); [F.boite((.80, 1.10 + y, 1.190), (.09, .005, .008), 'plastique', '#2c2a2e', 0, (-24, 0, 0)) for y in (-.018, 0, .018)]
    # colonne, commodos, pédales, leviers
    a = VAN['incl']; F.cyl((.45, 1.11 - math.sin(a) * .16, .93 + math.cos(a) * .16), (.45, 1.11 - math.sin(a) * .42, .93 + math.cos(a) * .42), .045, .055, 10, 'plastique', '#232225'); [F.tube([(.45 + s * .04, .995, 1.075), (.45 + s * .14, 1.03, 1.07), (.45 + s * .19, 1.055, 1.06)], [.008, .007, .011], 6, 'plastique', '#121114') for s in (-1, 1)]; F.cyl((.40, .985, 1.13), (.392, .980, 1.105), .012, n=8, mat='metal', col='#9a9a96'); F.boite((.392, .955, 1.095), (.006, .045, .025), 'metal', '#77756f', .002); [(F.boite((x, .70, 1.33), (.055, .075, .012), 'plastique', '#1a191b', .004, (-28, 0, 0)), F.cyl((x, .72, 1.35), (x, .90, 1.46), .007, n=5, mat='metal', col='#4a4846')) for x in (.32, .45, .58)]
    F.tube([(.06, .56, .98), (.06, .78, .94), (.05, .97, .86)], [.018, .010, .009], 7, 'metal', '#55534f'); F.boule((.05, .99, .855), .027, 9, 'plastique', '#121114'); F.cyl((.06, .55, .98), (.06, .64, .97), .07, .03, 10, 'cuir', '#1a191b'); F.boite((-.02, .66, .42), (.16, .22, .50), 'plastique', '#29272a', .02); F.tube([(.02, .78, .30), (.02, .82, .48), (.02, .86, .60)], [.02, .016, .018], 7, 'plastique', '#141316')
    # sièges : 2 devant, 2 au milieu, 2 au fond
    TI = use('#5a5446', 6, .16, '#2d261d', .1, 4); assise(F, (.45, .97, .30), .52, .50, .66, '#57513f', sang=None); assise(F, (-.45, .97, .30), .52, .50, .66, '#57513f'); [assise(F, (x, .96, z), .50, .46, .60, '#4f4a3c', n=2, fin=0) for x, z in ((.42, -.70), (-.34, -.70), (.32, -1.86), (-.32, -1.86))]; [tache(F, plan_y(.972), (x, z), r, up, c, 'tissu', g, 11, .004) for x, z, r, c, g in ((-.40, .34, (.10, .07), ('#3a2119', '#22120d'), 1), (.50, .24, (.05, .07), ('#26221a', '#1a1712'), 2), (-.3, -.66, (.09, .10), ('#401410', '#240a08'), 3))]
    # garnitures de porte, pare-soleil, rétroviseur, plafonnier, poignées
    for s in (-1, 1):
        x = s * .885; F.boite((x, .98, .72), (.03, .10, .62), 'plastique', '#38352f', .012); F.boite((x, 1.16, .86), (.02, .035, .12), 'metal', '#77756f', .006); F.cyl((x, 1.10, .50), (x - s * .035, 1.10, .50), .016, n=8, mat='plastique', col='#1a191b'); F.boite((x - s * .036, 1.06, .52), (.012, .10, .018), 'plastique', '#1a191b', .004, (18, 0, 0)); F.boite((x, .70, .62), (.05, .16, .50), 'plastique', '#2b2927', .012, sauf='y+'); F.boite((s * .42, 1.955, .90), (.62, .012, .17), 'tissu', '#6c6455', .004, (24, 0, 0)); F.tube([(s * .80, 1.80, .55), (s * .765, 1.83, .60), (s * .765, 1.84, .74), (s * .78, 1.83, .80)], .009, 5, 'plastique', '#2a282a')
    F.tube([(0, 2.02, .90), (0, 1.93, .91), (0, 1.90, .89)], .010, 6, 'plastique', '#161518'); 
    with F.la((0, 1.875, .87), (8, 180 - 12, 0)): F.boite((0, 0, -.012), (.25, .075, .03), 'plastique', '#161518', .012); F.boite((0, 0, .005), (.23, .058, .004), 'encre', '#3a4245', .002)
    F.tube([(.02, 1.85, .88), (.024, 1.78, .884), (.018, 1.735, .88)], .0018, 4, 'tissu', '#6d1d18'); F.boite((.018, 1.705, .88), (.05, .065, .004), 'papier', '#b9ae93', 0, (0, 14, 6)); F.boite((0, 2.068, -.35), (.13, .022, .22), 'plastique', '#4a463e', .008); F.boite((0, 2.053, -.35), (.10, .016, .18), 'plastique', '#b5ab90', .008); [F.tube([(s * .72, 1.93, z - .10), (s * .70, 1.895, z - .06), (s * .70, 1.895, z + .06), (s * .72, 1.93, z + .10)], .008, 5, 'plastique', '#2a282a') for s in (-1, 1) for z in (-.6, -1.75)]
    [eclab(F, K.dessus(.047), c, .14, (0, -1, 0), 12, ('#4a1a12', '#2c0e0a'), g, 'tissu', .013) for c, g in (((-1.9, .3), 5),)]; F.solide((0, 1.15, 0), (1.95, 1.9, 5.05)); return salit(F, .5, force=.35, graine=2, amp=.08)
@obj('van_roue', portee=130.)
def van_roue(): F = Forme(); pneu_(F, .34, .21, .205); jante(F, .205, .21, '#7f7b70', 5); return salit(F, 2, force=.0, amp=.22)
@obj('van_volant', sol=False)
def van_volant(): return volant(Forme(), .205, klaxon='#3a2c22')
@obj('van_phares', sol=False, portee=160.)
def van_phares():
    F = Forme()
    for s in (-1, 1):
        with F.la((s * .655, .745, 2.500), (90, 0, 0)): F.tour((0, 0, 0), [(.093, .018), (.08, .030), (.045, .040), (0, .043)], 18, 'uni', '#ffe9bd', 1.)
    return F
@obj('van_feux', sol=False, portee=160.)
def van_feux(): F = Forme(); [(F.boite((s * .83, .845, -2.482), (.086, .13, .012), 'uni', '#ff2a18', .004, lueur=.9), F.boite((s * .83, .70, -2.482), (.086, .07, .012), 'uni', '#c24a18', .004, lueur=.35)) for s in (-1, 1)]; return F
@obj('van_cadrans', sol=False)
def van_cadrans(): F = Forme(); _van_tableau(F, .55, False); F.boite((0, 1.120, 1.184), (.11, .016, .002), 'uni', '#8fb060', 0, lueur=.7); return F
@obj('van_plafonnier', sol=False)
def van_plafonnier(): F = Forme(); F.boite((0, 2.050, -.35), (.102, .016, .182), 'uni', '#ffdca0', .008, lueur=1.); return F
# ── berline fatiguée et épave ──
AUTO = dict(roues=((.70, .29, 1.28), (-.70, .29, 1.28), (.70, .29, -1.22), (-.70, .29, -1.22)), volant=(.36, .815, .44), incl=.42)
def _auto(F, teinte, rouille=.35, sale=.6, epave=0, graine=0):
    bo = [((.8, .6, -.4), (.2, .14, .3), (-.03, 0, 0)), ((-.8, .62, .6), (.2, .16, .3), (.045, 0, 0)), ((-.6, .55, -2.1), (.22, .16, .2), (0, 0, .05))]
    if epave: bo += [((.45, .62, 2.05), (.50, .5, .40), (-.02, .02, -.52)), ((-.6, .62, 2.05), (.40, .4, .30), (.02, -.02, -.24)), ((.2, .9, 1.48), (.6, .22, .20), (0, .20, 0)), ((.75, .6, 1.75), (.2, .3, .25), (.09, .02, 0)), ((.1, 1.38, .1), (.40, .2, .35), (0, -.06, 0)), ((.75, .85, -1.7), (.2, .2, .4), (-.08, -.02, 0))]
    K = Caisse(F, [(-2.02, .80), (-1.96, .865), (-1.45, .905), (-1.30, .92), (-.80, 1.295), (-.70, 1.325), (.28, 1.33), (.37, 1.305), (1.02, .90), (1.12, .87), (1.90, .775), (1.98, .72)], [(.26, .74), (.45, .80), (.65, .835), (.88, .812), (1.33, .625)], [(-2.02, .07), (-1.7, .0), (1.2, 0), (1.6, .02), (1.98, .10)], [(-2.02, .025), (-1.32, .035), (-.8, .065), (-.5, .08), (.28, .08), (.38, .06), (1.02, .03), (1.98, .035)], [(-2.02, -.04), (-1.5, -.02), (-1.28, -.08), (-.8, -.05), (-.5, 0), (.1, 0), (.36, .05), (1.02, .11), (1.2, .09), (1.98, .07)], bosses=bo, av=.07, ar=.04, ybas=.30)
    z0, z1 = K.z0, K.z1; av, ar, RA, up = 1.28, -1.22, .345, (0, 1, 0); P_ = peinture(teinte, rouille, sale, .2, .7, graine); GA = use('#5d574a', 5, .14, '#2f2a22', .1, 7); V1, V2 = rond([(-.09, .955), (.80, .955), (.83, .985), (.37, 1.255), (-.09, 1.27)], .035), rond([(-.92, .955), (-.20, .955), (-.20, 1.27), (-.70, 1.265), (-.93, 1.09)], .035)
    PO1, PO2 = [(-.145, .345), (.90, .345), (.915, .60), (.925, .92), (.36, 1.288), (-.145, 1.302)], [(-.99, .70), (-.90, .52), (-.82, .345), (-.155, .345), (-.155, 1.302), (-.72, 1.298), (-1.03, 1.07), (-1.03, .85)]; ouv = {1: ((PO1, V1, 64, .925), (PO2, V2, 0, -.155)), -1: ((PO1, V1, 38, .925), (PO2, V2, 58, -.155))} if epave else {1: (), -1: ()}
    C = [(z0, .30)] + arche(ar, .29, RA, .30, 11) + arche(av, .29, RA, .30, 11) + [(z1, .30)] + [tuple(p) for p in K.H[::-1]]
    for sg in (1, -1):
        f = K.cote(sg); d = (sg, 0, 0); O_ = [o for o in ouv[sg] if o[2]]; ferme = [V1, V2] if not epave else [v for p, v, a, h in ouv[sg] if not a]; tole(F, C, ferme + [o[0] for o in O_], f, d, .13 if not epave else .23, P_, ep=.03, bord='#242124')
        tole(F, C, [], f, d, recto=False, dedans=dict(contour=[(-1.62, .30)] + arche(ar, .29, RA, .31, 9) + [(.95, .30), (1.05, .872), (.367, 1.297), (.28, 1.318), (-.70, 1.313), (-.80, 1.282), (-1.29, .912), (-1.62, .878)], trous=[V1, V2] if not epave else ferme + [o[0] for o in O_], pas=.21 if not epave else .30, ep=.03, col=GA))
        for v in ferme: vitre(F, v, f, d, .012, .3); ruban(F, f, v, .024, d, '#141316', 'plastique', .003, .13, True)
        for p, v, a, h in O_:  # portes ouvertes de l'épave
            X = f(np.array([[h, .62]]))[0]; X = A3(X[0], 0, X[2])
            with F.la(X, (0, -sg * a, 0)):
                with F.la(-X): tole(F, p, [v], f, d, .19, P_, ep=.045, bord=nuance(teinte, .55)); tole(F, p, [v], f, d, recto=False, dedans=dict(contour=p, trous=[v], pas=.30, ep=.05, col=GA)); ruban(F, f, v, .024, d, '#141316', 'plastique', .003, .13, True); q = v[v[:, 1] < 1.02]; F.boite((sg * .755, .74, h - .42), (.05, .07, .40), 'plastique', '#26242a', .012); F.boite((sg * .765, .47, h - .40), (.05, .14, .46), 'plastique', '#2b2927', .012, sauf='y+'); F.boite((sg * (K.xe(h - .9, .84) + .018), .84, h - .92), (.022, .025, .13), 'metal', '#77756f', .006); vitre(F, [(z, y) for z, y in ((v[:, 0].min() + .02, .95), (v[:, 0].max() - .06, .95), (v[:, 0].max() - .16, 1.03), (v[:, 0].max() - .30, 1.0), (v[:, 0].min() + .2, 1.11), (v[:, 0].min() + .12, 1.05), (v[:, 0].min() + .02, 1.16))], f, d, .014)
        if not epave: [ruban(F, f, j, .008, d, '#0b0a0c', 'uni', .0016, .14) for j in (PO1[:1] + PO1[1:4] + PO1[4:] + PO1[:1], PO2[:] + PO2[:1])]
        else: [ruban(F, f, p + p[:1], .008, d, '#0b0a0c', 'uni', .0016, .14) for p, v, a, h in ouv[sg] if not a]
        ruban(F, f, [(-1.96, .665), (-1.0, .665), (0, .665), (.90, .665)] if epave and not O_ or not epave else [(-1.96, .665), (-1.06, .665)], .030, d, '#1b1a1d', 'plastique', .005, .2); [ruban(F, f, l, .008, d, nuance(teinte, .5), 'metal_peint', .002, .25) for l in ([(-1.9, .80), (-1.05, .80)], [(.95, .80), (1.9, .74)])]
        if not epave:
            for z in (-.02, -.94 + .06): F.boite((sg * (K.xe(z, .84) + .002), .84, z), (.01, .045, .15), 'plastique', '#121114', .003); F.boite((sg * (K.xe(z, .84) + .018), .845, z), (.016, .020, .12), 'metal', '#87857e', .006)
            F.tube([(sg * .77, .93, .80), (sg * .84, .96, .79), (sg * .87, .985, .78)], .012, 6, 'plastique', '#161518')
            with F.la((sg * .89, 1.015, .77), (0, 180 - sg * 16, 0)): F.boite((0, 0, -.02), (.15, .095, .05), 'plastique', '#17161a', .018); F.boite((0, 0, .007), (.130, .075, .004), 'encre', '#3a4245', .002)
        passage(F, av, .29, RA, .30, sg * .52, sg * .78); passage(F, ar, .29, RA, .30, sg * .52, sg * .78); q = np.random.default_rng(graine + sg); T_ = [(-1.8, .42), (-1.66, .55), (-.80, .36), (-.4, .34), (.3, .35), (.80, .42), (1.72, .45), (1.68, .6), (-1.22, .66), (1.28, .65), (-1.9, .75), (1.0, .82), (-1.0, .55)]
        for i, (z, y) in enumerate(T_):
            if any(dans(o[0], np.array([[z, y]]))[0] for o in O_): continue
            tache(F, f, (z + q.uniform(-.05, .05), y), (q.uniform(.03, .10), q.uniform(.018, .05)), d, ('#7d4524', '#2d1710'), 'metal', i + 50 * (sg > 0) + graine, 9, .002, coule=q.uniform(0, .06))
    f = K.dessus(); PB, LU = rond([(.42, -.84), (.42, .84), (.965, .90), (.965, -.90)], .05), rond([(-1.235, -.87), (-1.235, .87), (-.845, .82), (-.845, -.82)], .05); tole(F, [(z, -1) for z in K.H[:, 0]] + [(z, 1) for z in K.H[::-1, 0]], [PB, LU], f, up, .14 if not epave else .18, P_, ep=.025, bord='#1c1a1b')
    tole(F, [], [], f, up, recto=False, dedans=dict(contour=[(-.835, -.985), (.41, -.985), (.41, .985), (-.835, .985)], trous=[], pas=.26, ep=.035, mat='uni', col=use('#6a6254', 4, .12, '#40372a', .05, 5))); [tole(F, [], [], f, up, recto=False, dedans=dict(contour=[(a, s * b), (a, s * .99), (c, s * .99), (c, s * e)], trous=[], pas=.2, ep=.03, mat='plastique', col='#4c4941')) for s in (-1, 1) for a, b, c, e in ((.36, .85, 1.02, .905), (-1.28, .875, -.80, .825))]
    vitre(F, LU, f, up, .012, .3); [ruban(F, f, v, .028, up, '#121114', 'plastique', .003, .12, True) for v in (PB, LU)]; [ruban(F, f, [(z, -.95), (z + .01 * (z > 0), 0), (z, .95)], .009, up) for z in (1.10, -1.36)]; [ruban(F, f, [(1.12, s * .95), (1.96, s * .92)], .008, up) for s in (-1, 1)]; [ruban(F, f, [(-1.38, s * .93), (-2.0, s * .90)], .008, up) for s in (-1, 1)]
    if epave:
        t = [(.42 + .27 + math.sin(a) * .19 * k, .28 + math.cos(a) * .42 * k) for a, k in zip(np.arange(15) / 15 * 6.283, np.random.default_rng(4).uniform(.6, 1.15, 15))]; P, T, _ = decoupe(PB, [t], .12); V = f(P) - nf(f, P, up) * .012; pose(F, V, T, VERRE, '#c8d4d0', angle=60); [fissure(F, f, t[i], .30, up, i, 5, '#b4bebe', .003) for i in range(0, 15, 3)]; [tache(F, f, c, r, up, ('#4a100e', '#280908'), 'uni', i, 11, .003, coule=.05) for i, (c, r) in enumerate((((.75, .62), (.05, .10)), ((.60, .75), (.03, .05))))]
    else:
        vitre(F, PB, f, up, .012, .26); fissure(F, f, (.86, .55), .30, up, 8, 8, '#aab4b4', .0024); [tache(F, f, c, r, up, ('#5d523f', '#3d3428'), 'terre', i, 9, .002) for i, (c, r) in enumerate((((.92, .78), (.04, .10)), ((.94, -.70), (.03, .15)), ((.44, -.5), (.02, .08)), ((.6, .1), (.006, .006)), ((.72, -.3), (.006, .007))))]
        [(F.tube([f(np.array([[1.06, a]]))[0] + [0, .010, 0], f(np.array([[.95, a + .10]]))[0] + [0, .020, .010], f(np.array([[.86, a + .5]]))[0] + [0, .012, .008]], [.007, .005, .004], 5, 'metal_peint', '#0f0e10'), F.tube([f(np.array([[.93, a + .28 + t * .30]]))[0] + [0, .010, .006] for t in (-1, 0, 1)], .005, 4, 'plastique', '#0f0e10')) for a in (-.72, .06)]
    [tache(F, f, (z, u), (a, b), up, ('#7d4524', '#2d1710'), 'metal', 70 + i + graine, 12, .002) for i, (z, u, a, b) in enumerate(((1.90, .5, .06, .10), (1.93, -.3, .03, .16), (1.4, -.8, .10, .05), (-1.9, .3, .05, .12), (-.3, -.92, .2, .03), (1.55, .3, .04, .05)))]; f0 = f
    q4 = [(-1, 0), (1, 0), (1, 1), (-1, 1)]; f = K.bout(1); d = (0, 0, 1); tole(F, q4, [], f, d, .2, P_); W = lambda V: K.choc(V)
    balaye(F, [(2.00, .515), (2.058, .515), (2.062, .69), (2.00, .70)], -.46, .46, 8, 'plastique', '#0e0d10', f=lambda V: W(V - np.c_[0 * V[:, :2], .03 * (V[:, 0] / .46) ** 2])); [balaye(F, [(2.055, y), (2.074, y), (2.074, y + .010), (2.055, y + .010)], -.44, .44, 6, 'metal', '#77756f', f=lambda V: W(V - np.c_[0 * V[:, :2], .03 * (V[:, 0] / .46) ** 2])) for y in (.54, .575, .61, .645)]
    fb = lambda V: W(V - np.c_[0 * V[:, :2], .11 * np.abs(V[:, 0] / .82) ** 3.2]); balaye(F, [(2.02, .33), (2.105, .345), (2.115, .39), (2.112, .46), (2.09, .485), (2.02, .485)], -.82, .82, 14, 'metal' if not epave else 'plastique', use('#6d6b66' if not epave else '#2a292c', 6, .2, ROUILLE, .15), f=fb)
    for s in (-1, 1):
        c = W(np.array([[s * .575, .605, 2.018]]))[0]
        if epave and s > 0: F.boite(c, (.22, .14, .06), 'plastique', '#121114', .012, (20, -18, 14)); fissure(F, lambda P: np.stack([P[:, 0], P[:, 1], np.full(len(P), c[2] + .05)], 1), (c[0], c[1]), .1, d, 3, 7); continue
        with F.la(c, (0, s * 8, 0)): F.boite((0, 0, 0), (.23, .165, .05), 'plastique', '#121114', .012); F.boite((0, 0, .022), (.205, .14, .012), 'metal', '#a5a39c', .005); F.boite((s * .138, 0, -.03), (.045, .13, .05), 'plastique', '#8a4a1c', .01, (0, s * 30, 0))
    plaque(F, W(np.array([[0, .40, 2.125]]))[0], (0, 0, 7) if epave else None, .46, .10, txt='LK 903 AX' if not epave else 'NB 114 KL'); f = K.bout(0); d = (0, 0, -1); tole(F, q4, [], f, d, .2, P_); balaye(F, [(-2.03, .33), (-2.115, .345), (-2.12, .46), (-2.09, .485), (-2.03, .485)], -.80, .80, 10, 'metal' if not epave else 'plastique', use('#6d6b66' if not epave else '#2a292c', 6, .2, ROUILLE, .15), f=lambda V: V + np.c_[0 * V[:, :2], .09 * np.abs(V[:, 0] / .80) ** 3])
    [F.boite((s * .58, .665, -2.043), (.26, .11, .025), 'plastique', '#3a0d0e', .008, (0, s * -5, 0)) for s in (-1, 1)]; plaque(F, (0, .60, -2.068), (0, 180, 0), .46, .10, txt='LK 903 AX' if not epave else 'NB 114 KL'); F.boite((0, .765, -2.062), (.10, .02, .02), 'metal', '#77756f', .005); F.tube([(-.45, .22, -1.5), (-.46, .21, -1.95), (-.46, .215, -2.12)], .022, 8, 'metal', ROUILLE)
    # plancher, planche de bord, sièges
    F.boite((0, .235, .05), (1.44 if 0 else 1.04, .05, 3.7), 'metal_peint', '#1d1b1b', .006); F.boite((0, .275, -.02), (1.50, .03, 1.84), 'moquette', '#26231f', 0, decoupe=.6); F.boite((0, .57, 1.02), (1.44, .60, .03), 'plastique', '#201f22', .004); F.boite((0, .58, -1.24), (1.02, .60, .05), 'tissu', '#2b2820', .004); F.boite((0, .90, -1.16), (1.36, .02, .34), 'tissu', '#3a352b', .004); F.boite((0, .33, .1), (.16, .10, 1.5), 'moquette', '#1f1d1a', .02)
    DB = [(1.04, .905), (.70, .900), (.655, .885), (.64, .85), (.66, .70), (.74, .62), (1.04, .60)]; balaye(F, DB, -.745, .745, 8, 'plastique', use('#2c2a29', 7, .16, '#151417', .2, 2), angle=50); balaye(F, [(.82, .895), (.76, .955), (.655, .975), (.625, .968), (.635, .957), (.68, .950), (.70, .89)], .16, .57, 4, 'plastique', use('#242326', 7, .16, '#151417', .2, 2), angle=50); _auto_tableau(F)
    with F.la((0, .775, .645), (-7, 180, 0)): F.boite((0, 0, .002), (.26, .19, .012), 'plastique', '#1a191c', .006); F.boite((0, .045, .010), (.18, .05, .012), 'plastique', '#0d0c0f', .003); F.boite((0, .052, .017), (.10, .015, .002), 'uni', '#39422f', 0); [F.cyl((s * .076, .042, .016), (s * .076, .042, .034), .012, .010, 9, 'plastique', '#3a383c') for s in (-1, 1)]; [(F.cyl((x, -.045, .008), (x, -.045, .024), .015, .012, 9, 'plastique', '#29272b')) for x in (-.07, 0, .07)]
    F.boite((-.42, .80, .632), (.40, .12, .012), 'plastique', '#38352f' if not epave else '#1c1a1a', .005, (7, 0, 0)); F.boite((-.42, .845, .622), (.06, .018, .01), 'plastique', '#121114', 0); epave and (F.boite((-.40, .735, .58), (.38, .012, .12), 'plastique', '#38352f', .004, (28, 0, 0)), [F.boite((x, .30, z), (.21, .003, .28), 'papier', '#b7ab8c', 0, (0, a, 0)) for x, z, a in ((-.3, .45, 20), (-.42, .3, -40), (-.2, .2, 70))])
    a = AUTO['incl']; F.cyl((.36, .815 - math.sin(a) * .15, .44 + math.cos(a) * .15), (.36, .815 - math.sin(a) * .36, .44 + math.cos(a) * .36), .04, .05, 10, 'plastique', '#232225'); [F.tube([(.36 + s * .04, .755, .585), (.36 + s * .13, .785, .575), (.36 + s * .175, .80, .565)], [.007, .006, .010], 6, 'plastique', '#121114') for s in (-1, 1)]; [(F.boite((x, .40, .86), (.05, .065, .012), 'plastique', '#1a191b', .004, (-28, 0, 0)), F.cyl((x, .42, .88), (x, .56, .98), .006, n=5, mat='metal', col='#4a4846')) for x in (.25, .36, .47)]; F.tube([(0, .36, .40), (0, .50, .36), (-.005, .585, .31)], [.014, .008, .007], 7, 'metal', '#55534f'); F.boule((-.005, .60, .305), .023, 8, 'plastique', '#121114'); F.cyl((0, .36, .40), (0, .42, .385), .055, .022, 9, 'cuir', '#1a191b'); F.tube([(.0, .40, .06), (0, .46, -.02), (0, .485, -.12)][::-1], [.014, .011, .012], 7, 'plastique', '#141316')
    s1 = [(.05, .40, .30, .24, 1), (-.2, .75, .16, .14, 2), (.25, .16, .15, .12, 6)] if epave else None; TS = '#4a4a4e' if not epave else '#6d6350'; assise(F, (.36, .505, -.14), .47, .47, .56, TS, base=.10, sang=s1); assise(F, (-.36, .505, -.14), .47, .47, .56, TS, base=.10); coussin(F, (0, .455, -.84), (1.30, .13, .46), 'moquette', TS, .3, 3); F.boite((0, .32, -.84), (1.2, .14, .40), 'tissu', nuance(TS, .6), 0)
    with F.la((0, .47, -1.05), (-20, 0, 0)): [(coussin(F, (s * .33, .27, 0), (.62, .52, .12), 'tissu', TS, .3, 3)) for s in (-1, 1)]
    if epave: [tache(F, plan_y(.512), (x, z), r, up, ('#4a0f0d', '#230707'), 'encre', g, 13, .004) for x, z, r, g in ((.38, -.10, (.15, .13), 1), (.30, .02, (.08, .06), 4))]; [tache(F, plan_y(.294), (x, z), r, up, ('#3f0d0c', '#1f0606'), 'encre', g, 13, .003) for x, z, r, g in ((.42, .30, (.16, .14), 7),)]; volant_l = F.la(AUTO['volant'], (R_(1) * 0 + math.degrees(AUTO['incl']), 0, 0))
    else: tache(F, plan_y(.512), (-.38, -.10), (.12, .08), up, ('#26221a', '#1a1712'), 'tissu', 1, 11, .004)
    for s in (-1, 1):
        if not epave: x = s * .765; F.boite((x, .72, .34), (.03, .06, .46), 'plastique', '#26242a', .012); F.boite((x, .82, .56), (.018, .028, .10), 'metal', '#77756f', .005); F.cyl((x, .78, .16), (x - s * .03, .78, .16), .014, n=8, mat='plastique', col='#1a191b'); F.boite((x - s * .032, .745, .18), (.012, .085, .016), 'plastique', '#1a191b', .004, (18, 0, 0)); F.boite((x, .48, .30), (.05, .13, .46), 'plastique', '#2b2927', .012, sauf='y+')
        F.boite((s * .33, 1.285, .42), (.46, .010, .13), 'moquette', '#6c6455', .004, (22, 0, 0)) if not (epave and s < 0) else F.boite((-.33, 1.22, .40), (.46, .010, .13), 'moquette', '#6c6455', .004, (72, 0, 6))
    F.tube([(0, 1.35, .40), (0, 1.29, .42), (0, 1.265, .41)], .008, 6, 'plastique', '#161518')
    with F.la((0, 1.243, .395), (6, 168, 24 if epave else 0)): F.boite((0, 0, -.012), (.22, .06, .026), 'plastique', '#161518', .010); F.boite((0, 0, .004), (.20, .046, .004), 'encre', '#3a4245', .002)
    F.boite((0, 1.352, -.22), (.10, .022, .16), 'plastique', '#b5ab90', .008); F.solide((0, .55, 0), (1.68, .9, 4.1)); F.solide((0, 1.1, -.25), (1.4, .6, 1.9)); return K
def _auto_tableau(F, lueur=0., fond=True):
    with F.la((.36, .915, .665), (-16, 180, 0)):
        if fond: F.boite((0, 0, -.02), (.37, .10, .03), 'uni', '#0b0b0d', .008)
        cadran(F, (-.09, 0), .042, 0, lueur); cadran(F, (.02, .0), .042, .0, lueur); cadran(F, (.115, .0), .032, .12, lueur, tours=5); [F.quad(*[(x + a, -.041 + b, .001) for a, b in ((-.005, -.003), (.005, -.003), (.005, .003), (-.005, .003))], 'uni', c, lueur=lueur * 1.5 if j != 1 else lueur * .3) for j, (x, c) in enumerate(((-.045, '#c8431f'), (-.031, '#3f7a4a'), (.075, '#c89a2f')))]
@obj('auto', solide='propre', portee=130.)
def auto(): F = Forme(); _auto(F, '#5b6a70', .4, .65, 0, 4); return salit(F, .42, force=.35, graine=5, amp=.08)
@obj('auto_roue', portee=130.)
def auto_roue(): F = Forme(); pneu_(F, .29, .165, .175, paves=30, sculp=.006); jante(F, .175, .165, '#8b8880', 4); return salit(F, 2, force=.0, amp=.22)
@obj('auto_volant', sol=False)
def auto_volant(): return volant(Forme(), .185, branches=((200, 1), (340, 1)), e=.013, klaxon='#2a2a30')
@obj('auto_phares', sol=False, portee=160.)
def auto_phares():
    F = Forme()
    for s in (-1, 1):
        with F.la((s * .575, .605, 2.018), (0, s * 8, 0)): F.boite((0, 0, .032), (.19, .125, .016), 'uni', '#ffe9bd', .006, lueur=1.)
    return F
@obj('auto_feux', sol=False, portee=160.)
def auto_feux(): F = Forme(); [F.boite((s * .60, .665, -2.056), (.20, .085, .014), 'uni', '#ff2a18', .004, (0, s * -5, 0), lueur=.9) for s in (-1, 1)]; return F
@obj('auto_cadrans', sol=False)
def auto_cadrans(): F = Forme(); _auto_tableau(F, .55, False); F.boite((0, .8285, .621), (.10, .015, .002), 'uni', '#8fb060', 0, lueur=.7); return F
@obj('epave', solide='propre', portee=130.)
def epave():
    F = Forme(); _auto(F, '#62685a', .6, .75, 1, 9)
    for i, (x, y, z) in enumerate(AUTO['roues']):
        with F.la((x, y - (.0 if i else .05), z - (.16 if not i else 0)), (0, (0 if x > 0 else 180) + (24 if i == 0 else 0), (-9 if i == 0 else 0))): pneu_(F, .29 if i else .25, .165 + (.03 if not i else 0), .175, paves=0, n=16); jante(F, .175, .165, '#77746a', 0, rouille=.25, n=15)
    with F.la(AUTO['volant'], (math.degrees(AUTO['incl']), 8, 30)): volant(F, .185, branches=((200, 1), (340, 1)), e=.013, klaxon='#2a2a30')
    q = np.random.default_rng(5); [F.boite((q.uniform(-.2, 1.3), .004, q.uniform(1.5, 2.6)), (q.uniform(.01, .05), .004, q.uniform(.01, .05)), 'glace', '#aebcbc', 0, (0, q.uniform(0, 90), 0)) for _ in range(18)]; F.boite((.75, .05, 2.45), (.5, .09, .05), 'plastique', '#1a191c', .01, (0, 34, 4)); flaque_(F, (1.05, .10), (.34, .26), graine=3); flaque_(F, (.0, 1.7), (.42, .30), ('#141216', '#0a090b'), 8); [tache(F, plan_y(.003), (1.35 + .28 * i, .1 - .16 * i), (.14, .055), (0, 1, 0), ('#4a100e', '#2c0a09'), 'uni', 20 + i, 11, .002) for i in range(4)]; return salit(F, .42, force=.4, graine=5, amp=.08)
# ── quad ──
QUAD = dict(roues=((.42, .27, .62), (-.42, .27, .62), (.41, .27, -.58), (-.41, .27, -.58)), guidon=(0, .90, .30), incl=-.42)
def ressort(F, a, b, r=.032, e=.007, tours=6, col='#8a2a1c'):
    a, b = A3(*a), A3(*b); d = (b - a) / np.linalg.norm(b - a); x = np.cross(d, (1., 0, 0) if abs(d[0]) < .9 else (0, 1., 0)); x /= np.linalg.norm(x); y = np.cross(d, x); F.cyl(a, b, r * .45, n=7, mat='metal', col='#3c3a3d'); F.tube([a + (b - a) * (.12 + .76 * t) + (x * math.cos(t * tours * 6.283) + y * math.sin(t * tours * 6.283)) * r for t in np.linspace(0, 1, tours * 9)], e, 5, 'metal_peint', col); [F.cyl(p - d * .012, p + d * .012, r * 1.05, n=9, mat='metal', col='#55534f') for p in (a + (b - a) * .1, a + (b - a) * .9)]; return F
@obj('quad', solide='propre', portee=110.)
def quad():
    F = Forme(); S_ = Sc; ROUGE = '#56211a'
    def coque(p):
        q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1); d = None
        for zc, xc, w, a0, a1, r in ((.62, .42, .135, -.25, 2.75, .345), (-.58, .40, .165, .30, 3.35, .345)):  # ailes
            y, z = q[:, 1] - .27, q[:, 2] - zc; rr = np.hypot(y, z); an = np.arctan2(y, z); m = (a0 + a1) / 2; an = np.mod(an - m + math.pi, 2 * math.pi) - math.pi; e = np.maximum(np.abs(rr - r) - .009, np.maximum(np.abs(q[:, 0] - xc) - w, (np.abs(an) - (a1 - a0) / 2) * r)); bo = np.maximum(np.abs(q[:, 0] - (xc + w)) - .010, np.maximum(np.maximum(rr - r - .008, r - .045 - rr), (np.abs(an) - (a1 - a0) / 2) * r)); e = Sc.U(e, bo, .012); d = e if d is None else np.minimum(d, e)
        c = Sc.box(q, (0, .70, .60), (.30, .055, .20), .05); c = Sc.U(c, Sc.ell(q, (0, .76, .60), (.17, .10, .24)), .06); c = Sc.moins(c, Sc.box(q, (0, .60, .60), (.27, .06, .17), .03), .01); d = Sc.U(d, c, .05); t = Sc.U(Sc.ell(q, (0, .73, .22), (.155, .125, .24)), Sc.box(q, (0, .60, .10), (.13, .09, .30), .05), .06); d = Sc.U(d, t, .035)
        b = Sc.box(q, (0, .655, -.60), (.26, .03, .30), .028); b = Sc.U(b, Sc.box(q, (.20, .60, -.30), (.05, .08, .12), .03), .06); return Sc.U(d, b, .05)
    teint = peinture(ROUGE, .10, .75, .25, .95, 6, .16); sculpte(F, coque, (-.60, .20, -1.02), (.60, .90, 1.04), .013, 4600, teint, 'plastique')
    selle = lambda p: Sc.U(Sc.box(p, (0, .755, -.30), (.135, .055, .34), .05), Sc.ell(p, (0, .80, -.56), (.13, .055, .14)), .06) + .004 * np.sin(p[:, 2] * 60) * (np.abs(p[:, 0]) < .09); sculpte(F, selle, (-.2, .66, -.76), (.2, .90, .12), .014, 620, use('#1d1c1f', 9, .25, '#3a362f', .15), 'cuir'); ruban(F, lambda P: np.stack([P[:, 0], .812 + 0 * P[:, 0], P[:, 1]], 1), [(-.08, -.10), (-.02, -.18), (.03, -.16)], .012, (0, 1, 0), '#8b8064', 'tissu', .003)
    G_ = '#222125'; T = lambda P, r=.016, c=G_, n=7: F.tube(P, r, n, 'metal_peint', c)
    for s in (-1, 1):
        T([(s * .15, .30, .74), (s * .16, .27, .30), (s * .16, .27, -.35), (s * .14, .40, -.70)], .018); T([(s * .14, .55, .60), (s * .15, .50, .20), (s * .15, .52, -.30), (s * .13, .62, -.62)], .015); T([(s * .15, .30, .72), (s * .14, .60, .66)], .014); T([(s * .16, .28, .20), (s * .14, .56, .16)], .014); T([(s * .16, .28, -.30), (s * .14, .55, -.34)], .014)
        F.boite((s * .37, .285, .02), (.24, .025, .46), 'metal_peint', G_, .008); [F.boite((s * .37, .302, z), (.22, .012, .012), 'metal', '#6f6d68', 0) for z in np.arange(-.16, .21, .055)]; T([(s * .16, .275, .16), (s * .47, .275, .18)], .012); T([(s * .16, .275, -.14), (s * .47, .275, -.16)], .012)
        for z, xr in ((.62, .33), (-.58, .30)): [T([(s * .13, y, z + dz), (s * xr, .27 + (y - .30) * .5, z)], .013, '#4b4a4e') for y, dz in ((.29, .11), (.29, -.11), (.42, 0))]; ressort(F, (s * .27, .32, z - .04), (s * .13, .64, z - .09)); F.cyl((s * .10, .28, z), (s * (xr + .02), .27, z), .017, n=8, mat='metal', col='#4a4846'); F.cyl((s * xr, .27, z), (s * (xr + .05), .27, z), .075, n=14, mat='metal', col='#5a5550')
        with F.la((s * .125, .70, .815), (90 - 8, 0, 0)): F.tour((0, 0, 0), [(.062, -.02), (.070, .006), (.064, .016), (.056, .010), (.040, -.018), (0, -.024)], 16, 'metal', '#a5a39c')
        F.boite((s * .16, .665, -.915), (.09, .045, .02), 'plastique', '#5a1512', .008)
    F.boite((0, .42, .02), (.20, .24, .34), 'metal', '#4c4a49', .02); F.cyl((0, .50, .10), (0, .62, .15), .075, n=14, mat='metal', col='#5d5b58'); [F.cyl((0, .515 + i * .02, .105 + i * .005), (0, .521 + i * .02, .106 + i * .005), .092, n=14, mat='metal', col='#6d6a66') for i in range(5)]; F.cyl((.10, .40, -.02), (.145, .40, -.02), .085, n=16, mat='metal', col='#6a6762'); F.cyl((-.10, .38, .02), (-.14, .38, .02), .095, n=16, mat='metal', col='#5a5754')
    F.tube([(-.05, .56, .22), (-.15, .48, .30), (-.19, .36, .10), (-.19, .38, -.30), (-.19, .46, -.52)], .020, 8, 'metal', ROUILLE); F.cyl((-.19, .455, -.50), (-.19, .52, -.88), .045, .042, 12, 'metal', '#6a5a4c', biseau=.01); F.cyl((-.19, .52, -.88), (-.19, .527, -.93), .018, n=8, mat='metal', col='#2a2524')
    # pare-buffle, porte-bagages, câbles, batterie
    T([(-.20, .30, .74), (-.22, .32, .90), (-.24, .56, .94), (-.12, .66, .93), (.12, .66, .93), (.24, .56, .94), (.22, .32, .90), (.20, .30, .74)], .015, '#2c2a2d', 8); [T([(-.235, y, .93), (0, y - .004, .95), (.235, y, .93)], .010, '#2c2a2d', 6) for y in (.42, .52)]
    for z0, z1, y, l in ((.46, .92, .835, .33), (-.90, -.52, .79, .34)):
        [T([(x, y, z0), (x, y, z1)], .008, '#2c2a2d', 6) for x in np.linspace(-l + .06, l - .06, 5)]; T([(-l, y, z0), (l, y, z0)], .012, '#2c2a2d'); T([(-l, y, z1), (l, y, z1)], .012, '#2c2a2d'); [T([(s * l, y, z0), (s * l, y, z1)], .012, '#2c2a2d') for s in (-1, 1)]; [T([(s * .2, y, z), (s * .2, y - .12, z)], .010, '#2c2a2d', 6) for s in (-1, 1) for z in (z0 + .06, z1 - .08)]
    F.boite((-.03, .89, .70), (.36, .095, .20), 'tissu', '#3c3c2e', .035); [F.boite((x, .89, .70), (.022, .103, .208), 'cuir', '#2a2119', .004) for x in (-.14, .07)]; F.cyl((0, .86, .16), (0, .885, .165), .035, n=12, mat='plastique', col='#17161a'); F.cyl((0, .60, .42), (0, .87, .315), .022, n=8, mat='metal', col='#3c3a3d'); plaque(F, (0, .60, -.925), (0, 180, 0), .22, .12, txt='7 KX'); F.tube([(.06, .84, .36), (.12, .66, .44), (.10, .50, .30)], .006, 5, 'plastique', NOIR)
    f = lambda P: np.stack([.42 + .1 * 0 + P[:, 0], .27 + .354 * np.sin(P[:, 1]), .62 + .354 * np.cos(P[:, 1])], 1); [tache(F, f, (x, a), (.05, .10), (0, .5, .8), ('#51432f', '#392e20'), 'terre', i, 26, .003, dents=.25) for i, (x, a) in enumerate(((.05, .3), (-.05, .7), (-.86, .5), (-.8, 1.2)))]; F.solide((0, .5, 0), (1.05, .9, 1.9)); return salit(F, .75, force=.55, graine=7, amp=.12)
@obj('quad_guidon', portee=110., sol=False)
def quad_guidon():
    """Origine sur l'axe de direction, axe = y local ; à incliner de QUAD['incl'] autour de x."""
    F = Forme(); T = lambda P, r=.011, c='#5d5b5a', n=8: F.tube(P, r, n, 'metal', c); F.cyl((0, -.10, 0), (0, .07, 0), .020, n=9, mat='metal', col='#3c3a3d'); F.boite((0, .075, 0), (.10, .035, .05), 'metal', '#4b4a4e', .008); T([(-.37, .15, -.13), (-.24, .155, -.09), (-.12, .10, -.01), (-.05, .09, 0), (.05, .09, 0), (.12, .10, -.01), (.24, .155, -.09), (.37, .15, -.13)]); T([(-.13, .108, -.015), (.13, .108, -.015)], .008); F.cyl((-.07, .115, -.012), (.07, .115, -.012), .022, n=10, mat='cuir', col='#1a191b')
    for s in (-1, 1):
        a, b = A3(s * .265, .1545, -.099), A3(s * .385, .1500, -.135); F.cyl(a, b, .017, .018, 10, 'plastique', '#141316'); [F.cyl(a + (b - a) * t, a + (b - a) * (t + .05), .0195, n=10, mat='plastique', col='#1c1b1e', bouts=False) for t in np.arange(.08, .95, .14)]; F.boite((s * .235, .155, -.082), (.045, .045, .04), 'plastique', '#17161a', .01, (0, s * 16, 0)); F.tube([(s * .235, .155, -.055), (s * .29, .148, -.052), (s * .37, .145, -.078)], [.007, .006, .007], 6, 'metal', '#77756f'); F.tube([(s * .23, .16, -.065), (s * .14, .13, .05), (s * .05, .02, .06), (s * .03, -.09, .02)], .005, 5, 'plastique', NOIR)
        F.tube([(s * .21, .15, -.075), (s * .25, .25, -.06), (s * .29, .28, -.06)], .006, 5, 'metal_peint', '#19181b')
        with F.la((s * .32, .285, -.055), (8, 180 - s * 10, 0)): F.boite((0, 0, -.01), (.115, .075, .022), 'plastique', '#17161a', .01); F.boite((0, 0, .0035), (.10, .06, .003), 'encre', '#3a4245', 0)
    with F.la((0, .125, .035), (-58, 180, 0)): F.boite((0, 0, -.018), (.13, .10, .035), 'plastique', '#17161a', .012); cadran(F, (0, .008), .036, 0, 0); [F.cyl((x, -.036, -.002), (x, -.036, .003), .005, n=6, mat='uni', col=c) for x, c in ((-.03, '#c8431f'), (0, '#3f7a4a'), (.03, '#c89a2f'))]
    F.boite((.05, .10, -.045), (.012, .012, .03), 'metal', '#8d9096', .002); F.boite((.05, .085, -.075), (.022, .04, .003), 'cuir', '#5a2017', 0); return salit(F, .4, force=.0, amp=.2)
@obj('quad_roue', portee=110.)
def quad_roue(): F = Forme(); pneu_(F, .27, .21, .135, paves=16, sculp=.022, n=24); jante(F, .135, .21, '#4d4b4a', 4, 1, .4); return salit(F, 2, force=0, amp=.3)
@obj('quad_phares', sol=False, portee=150.)
def quad_phares():
    F = Forme()
    for s in (-1, 1):
        with F.la((s * .125, .70, .815), (82, 0, 0)): F.tour((0, 0, 0), [(.055, .010), (.045, .018), (.025, .024), (0, .026)], 14, 'uni', '#ffe9bd', 1.)
    return F
# ── vélo ──
VELO = dict(roue_ar=(0, .34, -.52), roue_av=(0, .34, .53), guidon=(0, .86, .30), incl=-.35, essieu=(0, -.567, .038))
@obj('velo', solide='propre', portee=90.)
def velo():
    F = Forme(); V_ = '#2f4238'; P_ = use(V_, 14, .22, '#5f3219', .22, 3); BB, SE, TT, TB = A3(0, .28, -.05), A3(0, .74, -.20), A3(0, .845, .305), A3(0, .70, .358)
    def T(a, b, r=.015, n=9): d = A3(*b) - A3(*a); L = np.linalg.norm(d); k = max(2, int(L / .07)); s0 = Forme(); s0.tube([A3(*a) + d * t for t in np.linspace(0, 1, k + 1)], r, n, 'metal_peint', V_); F.brut(s0.V[0], s0.N[0], s0.U[0], s0.F[0], 'metal_peint', P_(s0.V[0], s0.N[0]))
    T(BB, SE); T(BB, TB, .017); T(SE - [0, .04, -.012], TT - [0, .03, -.012], .014); T(TB - [0, .02, -.007], TT + [0, .015, -.005], .021)
    for s in (-1, 1): T((s * .015, .28, -.06), (s * .055, .34, -.52), .009, 7); T((s * .012, .72, -.195), (s * .055, .34, -.52), .008, 7); F.boite((s * .055, .34, -.52), (.008, .05, .05), 'metal', '#5a5754', 0); F.tube([(s * .06, .345, -.52), (s * .075, .55, -.60), (s * .07, .705, -.62)], .005, 5, 'metal', '#6a6762')
    F.cyl((-.045, .28, -.05), (.045, .28, -.05), .024, n=12, mat='metal', col='#4b4744'); F.cyl(SE, SE + [0, .13, -.042], .012, n=8, mat='metal', col='#8d8b86')
    sel = lambda p: Sc.U(Sc.ell(p, (0, .915, -.30), (.095, .035, .085)), Sc.cap(p, (0, .915, -.28), (0, .910, -.10), .042, .018), .05); sculpte(F, sel, (-.12, .85, -.41), (.12, .97, -.05), .009, 420, use('#3a2519', 12, .3, '#17100c', .1), 'cuir'); [ressort(F, (s * .05, .845, -.33), (s * .05, .905, -.33), .017, .004, 3, '#5d5b58') for s in (-1, 1)]
    an = np.linspace(0, 2 * math.pi, 29); anneau(F, np.stack([0 * an + .050, .28 + np.cos(an) * .088, -.05 + np.sin(an) * .088], 1), .0055, 5, 'metal', ROUILLE); [F.boite((.050, .28 + math.cos(a) * .092, -.05 + math.sin(a) * .092), (.004, .010, .008), 'metal', '#5a3826', 0, (math.degrees(a), 0, 0)) for a in np.arange(0, 6.28, .285)]; [F.tube([(.050, .28, -.05), (.050, .28 + math.cos(a) * .085, -.05 + math.sin(a) * .085)], .006, 5, 'metal', '#5a5754') for a in (.3, 2.4, 4.5)]
    for s, a in ((1, 1.15), (-1, 1.15 + math.pi)):  # manivelles et pédales
        e = A3(s * .075, .28 + math.cos(a) * .165, -.05 + math.sin(a) * .165); F.tube([(s * .058, .28, -.05), e], [.012, .009], 7, 'metal', '#77756f'); F.boite(e + [s * .05, 0, 0], (.085, .022, .062), 'plastique', '#17161a', .005); F.cyl(e, e + [s * .09, 0, 0], .006, n=6, mat='metal', col='#5a5754')
    ch = [(.050, .28 + .09 * math.cos(a), -.05 + .09 * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(.050, .34 - .034, -.52)] + [(.050, .34 - .034 * math.cos(a), -.52 - .034 * math.sin(a)) for a in np.linspace(.4, math.pi - .3, 5)] + [(.050, .374, -.50), (.050, .368, -.10)]; anneau(F, ch + ch[:1], .0055, 4, 'metal', '#3c2a20')
    ga = [(.066, .28 + .115 * math.cos(a), -.05 + .115 * math.sin(a)) for a in np.linspace(-.3, 1.7, 8)]; f = lambda P: np.stack([.030 * np.sin(P[:, 0]) * 0 + P[:, 0], .34 + .372 * np.sin(P[:, 1]) - .010 * (P[:, 0] / .03) ** 2, -.52 + .372 * np.cos(P[:, 1])], 1); g2 = [(x, a) for x, a in ((-.03, .75), (.03, .75), (.03, 3.35), (-.03, 3.35))]; P, Tt, _ = decoupe(g2, (), .06, .10); pose(F, f(P), Tt, 'metal_peint', P_)
    [F.tube([(s * .012 if 0 else s * .065, .715, -.36), (s * .065, .72, -.74)], .006, 6, 'metal', '#5d5b58') for s in (-1, 1)]; [F.tube([(-.065, .72, z), (.065, .72, z)], .005, 5, 'metal', '#5d5b58') for z in (-.36, -.45, -.54, -.63, -.74)]; F.boite((0, .70, -.77), (.055, .035, .02), 'plastique', '#5a1512', .008); F.cyl((.10, .56, -.47), (.10, .66, -.49), .018, .022, 9, 'metal', '#5d5b58'); F.tube([(.08, .60, -.48), (.05, .60, -.44)], .005, 5, 'metal', '#5d5b58'); F.tube([(-.05, .27, -.16), (-.10, .15, -.14), (-.16, .02, -.10)], .007, 6, 'metal', '#5a5754') if 0 else F.tube([(-.04, .29, -.40), (-.09, .27, -.55), (-.09, .27, -.68)], .007, 6, 'metal', '#5a5754')
    F.solide((0, .5, 0), (.30, 1., 1.6)); return salit(F, .6, force=.45, graine=3, amp=.18)
@obj('velo_guidon', portee=90., sol=False)
def velo_guidon():
    """Origine sur l'axe de direction, axe = y local ; fourche vers le bas ; la roue avant se fixe en VELO['essieu']."""
    F = Forme(); V_ = '#2f4238'; CH = '#8a8882'; F.cyl((0, -.18, 0), (0, .06, 0), .013, n=8, mat='metal', col=CH); F.boite((0, -.185, 0), (.10, .025, .03), 'metal_peint', V_, .006); [F.tube([(s * .045, -.185, 0), (s * .050, -.36, .004), (s * .052, -.50, .018), (s * .052, -.567, .038)], [.012, .011, .009, .008], 7, 'metal_peint', V_) for s in (-1, 1)]; F.cyl((-.062, -.567, .038), (.062, -.567, .038), .008, n=7, mat='metal', col='#5a5754')
    F.tube([(0, .05, 0), (0, .075, .03), (0, .08, .06)], .012, 7, 'metal', CH); F.tube([(-.27, .115, -.17), (-.265, .12, -.06), (-.20, .115, .04), (-.08, .085, .065), (0, .08, .065), (.08, .085, .065), (.20, .115, .04), (.265, .12, -.06), (.27, .115, -.17)], .0105, 8, 'metal', CH)
    for s in (-1, 1): F.cyl((s * .2665, .1185, -.08), (s * .270, .115, -.185), .0155, .017, 10, 'cuir', '#2a1c14'); F.tube([(s * .245, .118, -.02), (s * .235, .10, -.05), (s * .24, .095, -.13)], [.006, .005, .006], 6, 'metal', '#77756f'); F.tube([(s * .235, .11, -.01), (s * .16, .15, .12), (s * .05, .02, .10), (s * .02, -.17, .03)], .0035, 4, 'plastique', NOIR)
    F.tour((.115, .108, .045), [(.026, 0), (.027, .008), (.020, .022), (0, .028)], 14, 'metal', '#9a9890'); F.tube([(0, -.02, .02), (0, -.02, .07)], .007, 6, 'metal', CH)
    with F.la((0, -.02, .075), (90, 0, 0)): F.tour((0, 0, 0), [(0, -.03), (.03, -.02), (.040, .02), (.042, .035), (.034, .032), (0, .010)], 14, 'metal', '#5d5b58'); F.cyl((0, .024, 0), (0, .028, 0), .034, n=14, mat='glace', col='#a9b0a8')
    # panier d'osier
    q = np.random.default_rng(2); W = lambda t, k: (math.cos(t), math.sin(t)); H, z0 = .20, .20
    ov = lambda t, r, y: (r * .165 * np.sign(math.cos(t)) * abs(math.cos(t)) ** .7, y, z0 + r * .105 * np.sign(math.sin(t)) * abs(math.sin(t)) ** .7); an = np.linspace(0, 2 * math.pi, 25); [anneau(F, [ov(t, .82 + .18 * k / 5 + .012 * math.sin(t * 12 + k * 3.14), -.13 + H * k / 5) for t in an], .0075 if k % 5 else .011, 4, 'paille', nuance('#7a5a38', q.uniform(.75, 1.1))) for k in range(6)]; [F.tube([ov(t, .82, -.13), ov(t, 1., .07)], .005, 4, 'paille', '#5f452b', bouts=False) for t in an[:-1]]; P = [ov(t, .82, -.128) for t in an[:-1]]; F.mail([(0, -.128, z0)] + P, [(0, 1 + (i + 1) % 24, 1 + i) for i in range(24)], 'paille', '#5f452b'); F.boite((.03, -.09, z0), (.17, .06, .11), 'tissu', '#5d5545', .02, (0, 20, 6)); return salit(F, .8, force=.0, amp=.25)
@obj('velo_roue', portee=90.)
def velo_roue():
    F = Forme(); R = .34; an = np.linspace(0, 2 * math.pi, 41); anneau(F, np.stack([0 * an, np.cos(an) * (R - .017), np.sin(an) * (R - .017)], 1), .017, 8, 'plastique', '#1f1d1e'); anneau(F, np.stack([0 * an, np.cos(an) * (R - .040), np.sin(an) * (R - .040)], 1), .010, 6, 'metal', '#7d776c'); F.cyl((-.04, 0, 0), (.04, 0, 0), .013, n=9, mat='metal', col='#77756f'); [F.cyl((s * .032, 0, 0), (s * .036, 0, 0), .024, n=12, mat='metal', col='#77756f') for s in (-1, 1)]
    for i in range(28): a = i / 28 * 2 * math.pi; s = 1 if i % 2 else -1; b = a + (.42 if (i // 2) % 2 else -.42); F.cyl((s * .034, math.cos(b) * .021, math.sin(b) * .021), (0, math.cos(a) * (R - .046), math.sin(a) * (R - .046)), .0013, n=3, mat='metal', col='#8a867d', bouts=False)
    F.boite((.012, R - .13, 0), (.004, .05, .03), 'plastique', '#a8541c', 0); return salit(F, 1, force=0, amp=.25)
