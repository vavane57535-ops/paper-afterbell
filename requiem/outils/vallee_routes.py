"""Route goudronnée, pont, tunnel, buse, poteaux, glissières, panneaux, repères de la boucle."""
from vallee_socle import *
B = BOUCLE; LB = B.L
# ── terrain ──
m.terrain(-DEMI, -DEMI, DEMI, DEMI, haut, PASR, matiere, couleur, dens=3.9)
# ── ruban d'asphalte, par tronçons ──
LAT = np.array([-3.95, -3.45, -2.6, -1.2, 0, 1.2, 2.6, 3.45, 3.95]); HL = np.array([-.4, -.03, .015, .04, .05, .04, .015, -.03, -.4]); NS = 39
for k in range(NS):
    U = np.linspace(LB * k / NS, LB * (k + 1) / NS, 25); Q = np.array([[*[c for c in B.en(u % LB)[:3]]] for u in U]); D_ = np.array([(math.sin(R_(a)), math.cos(R_(a))) for a in [B.en(u % LB)[3] for u in U]]); V_ = []; C_ = []
    for (x, y, z), (a, b), u in zip(Q, D_, U):
        for l, h in zip(LAT, HL): xx, zz = x - b * l, z + a * l; V_.append((xx, y + h, zz)); n = .5 + .5 * math.sin(u * .23 + 2 * math.sin(l * .8 + u * .05)); c = np.array(coul('#3b3a3e'), float) * (.82 + .3 * n) * (.88 if 1. < abs(l) < 2. else 1); c = c * .55 + np.array(coul('#4c453d')) * .45 if abs(l) > 3. else c; sn = float(neige(xx, zz)); c = c * (1 - .5 * sn * (abs(l) > 2.)) + np.array(coul('#9aa2b4')) * .5 * sn * (abs(l) > 2.); C_.append(c)
    n = len(LAT); T_ = [t for i in range(24) for j in range(n - 1) for a in (i * n + j,) for t in ((a, a + 1, a + n), (a + 1, a + n + 1, a + n))]; m.mail(np.array(V_), T_, 'asphalte', np.clip(np.array(C_), 0, 255))
def ptr(u, l, dy=0.): x, y, z, a = B.en(u % LB, l); return x, y + dy + float(np.interp(abs(l), LAT[4:], HL[4:])), z
def bande(u0, u1, l0, l1, col, dy=.02, mat='uni'):
    p = [ptr(u0, l0, dy), ptr(u0, l1, dy), ptr(u1, l1, dy), ptr(u1, l0, dy)]; fx(*np.mean(p, 0)).quad(*p, mat, col)
for u in np.arange(2, LB - 6, 9.):
    if g.random() < .78: bande(u, u + 1.6, -.06, .07, nuance('#8c887c', g.uniform(.6, 1.05))); g.random() < .8 and bande(u + 1.6, u + 3.1, -.06, .06, nuance('#8c887c', g.uniform(.5, 1.)))
for u in np.arange(0, LB - 5, 5.):
    for s in (-1, 1):
        if g.random() < .55: bande(u, u + g.uniform(1.5, 4.6), s * 3.02, s * 3.12, nuance('#8c887c', g.uniform(.45, .85)))
for _ in range(46):  # fissures, rustines, traces de freinage
    u, l = g.uniform(0, LB), g.uniform(-2.2, 2.2); x, y, z = ptr(u, l, .03); a = B.en(u)[3]; P('decalque', (x, y, z), (-90, 0, a + g.uniform(-60, 60)), g.uniform(1., 2.4), img='fissure') if g.random() < .6 else bande(u, u + g.uniform(1, 3), l - .5, l + g.uniform(.2, .8), '#36353a', .012, 'asphalte')
for u, l, L_ in ((172, .4, 9), (172, 1.9, 9), (388, -1.2, 12), (388, .3, 11), (690, -.6, 10), (690, .9, 8)):      # traces de pneus continues
    d_ = lambda i: l + math.sin(i * .4 + u) * .3
    for i in range(int(L_ / 1.5)): p = [ptr(u + i * 1.5, d_(i), .025), ptr(u + i * 1.5, d_(i) + .16, .025), ptr(u + i * 1.5 + 1.5, d_(i + 1) + .16, .025), ptr(u + i * 1.5 + 1.5, d_(i + 1), .025)]; fx(*np.mean(p, 0)).quad(*p, 'uni', '#1c1b1f')
# ── repères de la boucle ──
NR = int(round(LB / 12)); [m.repere(f'route{i}', ptr(LB * i / NR, 0), B.en(LB * i / NR)[3], hors=i > 0) for i in range(NR)]
# ── poteaux et fils ──
prec = None; na = 0
for u in np.arange(6, LB, 30.):
    l = 6.4 if not 40 < u < 62 else 5.6; x, y, z, a = B.en(u, -l)
    if TUNNEL[0] - 20 < u < TUNNEL[1] + 20 or PONT[0] - 3 < u < PONT[1] + 3 or min(abs(u - B.ou(px, pz)) for px, pz in ((-101, -30), (-112, -56), (0, 113), (90, -104), (91, -92), (129, 87), (-50, -148), (58, 122))) < 3.: prec = None; continue
    if 160 < u < 262: prec = None; continue
    na += 1; r = a + 90; y = Y(x, z); G_('poteau_elec', x, z, r - 90, lampe=0 if na % 3 else 1); LIBRE.append((x, z, 1.2)); H_ = []
    for q in (-.75, 0, .75): H_.append((x - math.cos(R_(a)) * q, y + 7.92, z + math.sin(R_(a)) * q))
    if prec:
        F = fx((x + prec[0][0]) / 2, y + 6, (z + prec[0][2]) / 2)
        for p, q in zip(prec, H_):
            if g.random() < .88: F.tube([tuple(np.array(p) * (1 - t) + np.array(q) * t - (0, 4 * 1.1 * t * (1 - t), 0)) for t in np.linspace(0, 1, 7)], .014, 3, 'plastique', '#0f0e12', bouts=False)
            else: F.tube([p, np.array(p) + (.5, -4, .4), np.array(p) + (.8, -7.6, 1.4)], .014, 3, 'plastique', '#0f0e12', bouts=False)
    prec = H_
# ── glissières ──
def glisse(u0, u1, s, off=4.5, casse=()):
    for i, u in enumerate(np.arange(u0, u1, 4.)): x, y, z, a = B.en(u + 2, s * off); G_('rail', x, z, a + (90 if s < 0 else -90), tordu=1 if i in casse else 0, dy=0)
glisse(PONT[0] - 17, PONT[0] - 1, 1, 4.4); glisse(PONT[1] + 1, PONT[1] + 25, 1, 4.6, (3,)); glisse(PONT[1] + 2, PONT[1] + 14, -1, 4.6); glisse(286, 334, 1, 4.6, (5, 6)); glisse(390, 426, -1, 4.6, (4,)); glisse(548, 600, -1, 4.6, (2, 9)); glisse(DRAIN - 10, DRAIN + 10, 1, 4.3); glisse(DRAIN - 10, DRAIN + 10, -1, 4.3); glisse(626, 654, -1, 4.6)
[G_('borne', *[B.en(u, s * 4.7)[i] for i in (0, 2)], B.en(u)[3] + 180 * (s > 0)) for u in np.arange(14, LB, 26.) for s in (-1, 1) if not (PONT[0] - 18 < u < PONT[1] + 26 or TUNNEL[0] - 6 < u < TUNNEL[1] + 6 or 165 < u < 255 or 284 < u < 336 or 388 < u < 428 or 546 < u < 602 or 624 < u < 656 or abs(u - DRAIN) < 13) and g.random() < .8]
# ── panneaux ──
def signal(nom, u, s, sens=1, off=5.2, **o): x, y, z, a = B.en(u, s * off); G_(nom, x, z, a + (180 if sens > 0 else 0) + g.uniform(-6, 6), **o); LIBRE.append((x, z, 1.5))
signal('panneau_lieu', B.ou(136, 70), 1, t='LE BOURG', l=2.4); signal('panneau_lieu', B.ou(136, -27), -1, -1, t='LE BOURG', l=2.4); signal('panneau_lieu', B.ou(136, 66), -1, -1, t='LE BOURG', l=2.4, barre=1)
signal('panneau_dir', 26, 1, textes='BOURG>,LAC>,HOPITAL>', graine=1); signal('panneau_dir', B.ou(-22, 111), -1, -1, 5.4, textes='STATION<,FERME<', graine=2); signal('panneau_dir', B.ou(93, -112), -1, -1, 5.6, textes='HOPITAL>', graine=3); signal('panneau_dir', B.ou(94, -91), 1, 1, 5.6, textes='HOPITAL<,TUNNEL>', graine=4); signal('panneau_dir', B.ou(-106, -80), 1, 1, 5.6, textes='SCIERIE>,FORET>', graine=5); signal('panneau_dir', B.ou(-119, 52), -1, 1, 5.6, textes='FERME>', graine=6); signal('panneau_dir', B.ou(132, 82), -1, -1, 5.6, textes='CIMETIERE<', graine=7)
[signal('panneau_nu', u, s, k, 5.3, img=i, inc=c) for u, s, k, i, c in ((70, 1, 1, 'danger', 4), (PONT[1] + 30, -1, -1, 'danger', -9), (300, 1, 1, 'danger', 11), (430, 1, 1, 'danger', 3), (520, -1, -1, 'danger', -4), (618, 1, 1, 'interdit', 7), (760, 1, 1, 'danger', -6), (B.ou(4, 113), -1, -1, 'courir', 5))]; signal('stop_nu', B.ou(-60, 111.4), 1, 1, 5.3)
# ── pont de fer ──
F = None; n = 8; Lp = PONT[1] - PONT[0]
for i in range(n):
    u = PONT[0] + Lp * (i + .5) / n; x, y, z, a = B.en(u); l = Lp / n + .12
    for s in (-1, 1): q = B.en(u, s * 4.15); P('treillis', (q[0], q[1] - .35, q[2]), a + 90, l=round(l, 2))
    F = fx(x, y - .5, z)
    with F.la((x, y, z), a): F.boite((0, -.26, 0), (8.5, .3, l), 'metal', '#3d3436', 0); [F.boite((s * 2.6, -.75, 0), (.3, .7, l), 'metal', '#4a3a38', 0) for s in (-1, 1)]; F.boite((0, -.7, l / 2 - .1), (8.2, .5, .2), 'metal', '#4a3a38', 0); [F.boite((s * 3.9, .05, 0), (.5, .2, l), 'beton', '#4f4c50', 0) for s in (-1, 1)]
    m.bloc((x, y - .26, z), (8.5, .3, l), a)
    if i in (2, 5):
        with F.la((x, 0, z), a): [F.boite((s * 2.7, (y - 1.1 - 2.6) / 2, 0), (1.3, y - 1.1 + 2.6, 1.), 'pierre', '#4d494e', 0) for s in (-1, 1)]
        [m.bloc((x + math.cos(R_(a)) * s * 2.7, 0, z - math.sin(R_(a)) * s * 2.7), (1.3, 4, 1.), a) for s in (-1, 1)]
for u in (PONT[0] - .3, PONT[1] + .3):  # culées
    x, y, z, a = B.en(u); F = fx(x, y - 1, z)
    with F.la((x, y, z), a): F.boite((0, -1.9, 0), (10.5, 3.3, 1.1), 'pierre', '#4d494e', 0); [F.boite((s * 4.7, .7, 0), (.9, 2., 1.1), 'pierre', '#565258', .03) for s in (-1, 1)]
    m.bloc((x, y - 1.9, z), (10.5, 3.3, 1.1), a); [m.bloc((x + math.cos(R_(a)) * s * 4.7, y + .7, z - math.sin(R_(a)) * s * 4.7), (.9, 2., 1.1), a) for s in (-1, 1)]
x, y, z, a = B.en(sum(PONT) / 2, .6); rep('ev_pont', x, z, a, y + .05)
# ── tunnel ──
XE, XO, ZT, YT = 29.4, -30.4, -151., 15.; ZI = {}
m.terrain(XO + .2, ZT - 12.6, XE - .2, ZT + 12.6, lambda X, Z: haut(X, Z, False) - .07 - .05 * (np.abs(Z - ZT) > 11.6), 1.4, matiere, couleur, dens=3.5)
ZI['tunnel'] = interieur('tunnel', XO, YT - 1, ZT - 6.4, XE, YT + 6.8, ZT + 4.5); LW, HW = 4.35, 3.1; NX0, NX1 = .6, 3.4  # niche
VO = [(LW, HW), (3.5, 4.7), (1.9, 5.7), (0, 6.), (-1.9, 5.7), (-3.5, 4.7), (-LW, HW)]; TC = ('beton', '#5d5a5c')
for x0, x1 in ((XO, XO + 15), (XO + 15, NX0), (NX1, 16.4), (16.4, XE)): m.pan((x0, YT - .3, ZT - LW), (x1 - x0, 0, 0), (0, HW + .3, 0), *TC)                                                      # côté nord, face vers +z
m.pan((NX0, YT + 2.3, ZT - LW), (NX1 - NX0, 0, 0), (0, HW - 2.3, 0), *TC)
for x0, x1 in ((XO, XO + 15), (XO + 15, NX0), (NX0, 16.4), (16.4, XE)): m.pan((x1, YT - .3, ZT + LW), (x0 - x1, 0, 0), (0, HW + .3, 0), *TC)
for (a0, h0), (a1, h1) in zip(VO, VO[1:]):
    for x0, x1 in ((XO, XO + 15), (XO + 15, -.5), (-.5, 14.4), (14.4, XE)): m.pan((x0, YT + h1, ZT + a1), (x1 - x0, 0, 0), (0, h0 - h1, a0 - a1), 'beton', nuance('#57545a', .92 + .08 * math.sin(a0 * 9)))
# niche de sécurité
m.pan((NX0, YT - .05, ZT - 6.2), (NX1 - NX0, 0, 0), (0, 2.35, 0), 'beton', '#6b5f4c'); m.pan((NX0, YT - .05, ZT - LW), (0, 0, LW - 6.2), (0, 2.35, 0), 'beton', '#6b5f4c'); m.pan((NX1, YT - .05, ZT - 6.2), (0, 0, 6.2 - LW), (0, 2.35, 0), 'beton', '#6b5f4c'); m.sol(NX0, ZT - 6.2, NX1, ZT - LW, YT + .02, 'beton', '#4f4c4c'); m.plafond(NX0, ZT - 6.2, NX1, ZT - LW, YT + 2.3, 'beton', '#4f4c4c')
m.z = ZI['tunnel']; F = m.fixe
for s in (-1, 1): [F.boite((x0 + 3.7, YT + .06, ZT + s * 3.9), (7.4, .2, .9), 'beton', '#4f4c4e', 0) for x0 in np.arange(XO, XE - 5, 7.47)]; F.tube([(XO, YT + 3.4, ZT + s * 4.15), (XE, YT + 3.4, ZT + s * 4.15)], .07, 6, 'metal', '#4a3a36', bouts=False); [F.boite((x, YT + 1.2, ZT + s * 4.3), (.5, .22, .05), 'uni', '#5a5e4a', 0) for x in np.arange(XO + 4, XE, 9)]
m.bloc((-.5, YT + .06, ZT + 3.9), (XE - XO, .2, .9)); [m.bloc(((a + b) / 2, YT + .06, ZT - 3.9), (b - a, .2, .9)) for a, b in ((XO, NX0), (NX1, XE))]
for i, x in enumerate(np.arange(XO + 4, XE, 6.4)): P('rail_neons', (x, YT + 5.62, ZT - .8), 90 if i != 4 else (0, 90, 14), l=1.5, lum=0)
for x, z, r, c, k in ((-17, -152.6, 74, '#5a5f66', 1), (-11.5, -149.2, 102, '#6a4a40', 1), (13.5, -152.5, 95, '#4a5560', 1), (20.5, -149.4, 61, '#59483c', 1)): P('voiture', (x, YT + .06, z), r, col=c, epave=k)
P('epave', (-23, YT + .05, -149.3), 88, graine=3); P('epave', (24.6, YT + .05, -152.4), 96, graine=1, col='#4a4440')
for k, (x, z) in enumerate(((-14, -151), (-3, -149.6), (6, -152.2), (17, -150.7))): P('debris', (x, YT + .06, z), k * 50, graine=k); P('papiers', (x + 2, YT + .07, z + .6), k * 70, graine=k)
P('valise', (3.1, YT + .06, -148.2), 30); P('peluche', (1.2, YT + .06, -149.8), 200); P('extincteur', (NX0 + .3, YT + .9, ZT - 6.1), 0); P('telephone', (NX1 - .3, YT + 1.2, ZT - 6.08), 0); P('flaque', (1.4, YT + .035, ZT - 5.), 0, graine=1); P('bougie', (NX1 - .35, YT + .03, ZT - 5.9)); P('couverture', (1.1, YT + .03, ZT - 5.75), 80) if 'couverture' in F_ else None
rep('ev_tunnel', -1.2, -151.6, 90, YT + .05); mur_r(1, -12, ZT + LW - .01, 180, YT + 1.6); butin(1, NX1 - .5, YT + .04, ZT - 4.9); butin(2, -17.8, YT + .1, -150.7)
for xp, s in ((XE, 1), (XO, -1)):  # têtes de tunnel
    r = ('pierre', '#5f5a5e'); y0 = YT - .6; ht = 11.2; W = 11.6; o = lambda z0, z1, h0, h1, d=0: m.pan((xp + s * d, YT + h0, ZT + (z1 if s > 0 else z0)), (0, 0, (z0 - z1) if s > 0 else (z1 - z0)), (0, h1 - h0, 0), *r)
    o(-W, -4.6, -.6, ht - 1); o(4.6, W, -.6, ht - 1); o(-4.6, 4.6, 6.3, ht - 1); F = fx(xp + s * 1.5, YT + 3, ZT); F.boite((xp, YT + ht - .8, ZT), (1.1, .6, 2 * W + .6), 'pierre', '#4f4b50', 0, decoupe=0)
    [F.boite((xp + s * .05, YT + h_, ZT + z_), (.5, a_, b_), 'pierre', nuance('#6a6468', .9 + .02 * i), 0, (rr, 0, 0)) for i, (h_, z_, a_, b_, rr) in enumerate([(1.45, q * 4.75, 3.6, .7, 0) for q in (-1, 1)] + [((VO[k][1] + VO[k + 1][1]) / 2 + .25, (VO[k][0] + VO[k + 1][0]) / 2 * 1.06, .62, math.hypot(VO[k][0] - VO[k + 1][0], VO[k][1] - VO[k + 1][1]) + .3, math.degrees(math.atan2(VO[k][1] - VO[k + 1][1], VO[k + 1][0] - VO[k][0]))) for k in range(6)])]
    q = [(VO[0][0] + .25, VO[0][1])] + [(a_, b_) for a_, b_ in VO[1:-1]] + [(VO[-1][0] - .25, VO[-1][1])]
    for (a0, h0), (a1, h1) in zip(q, q[1:]): F.mail([(xp + s * .02, YT + h0, ZT + a0), (xp + s * .02, YT + h1, ZT + a1), (xp + s * .02, YT + 6.35, ZT + a1), (xp + s * .02, YT + 6.35, ZT + a0)], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], *r, lisse=False)
    [m.bloc((xp, YT + 5, ZT + q_ * (W + 4.6) / 2), (.6, 12, W - 4.6)) for q_ in (-1, 1)]; F.boite((xp + s * .14, YT + 7.7, ZT), (.08, .8, 3.6), 'metal_peint', '#3a3f45', .01); ecrit(F, 'TUNNEL', (xp + s * .2, YT + 7.7, ZT), .42, '#a9a494', 90 * s, mort=(3,) if s > 0 else (1, 4))
G_('barrage', 38, -148.2, 95)
# ── buse sous la route ──
xb, yb, zb, ab = B.en(DRAIN); u_ = RUIS.ou(xb, zb); xr, _, zr, ar = RUIS.en(u_); LB2 = 5.4; HB = 2.12; cy, sy = math.cos(R_(ar)), math.sin(R_(ar)); DX, GX = np.array((sy, 0, cy)), np.array((-cy, 0, sy)); OB = np.array((xr, YD, zr)); BC = ('beton', '#4f4d4c'); lb = 1.45
ZI['buse'] = None
m.pan(OB - DX * LB2 + GX * lb - (0, .1, 0), DX * 2 * LB2, (0, HB + .1, 0), *BC) if np.dot(np.cross(DX, (0, 1, 0)), -GX) > 0 else m.pan(OB + DX * LB2 + GX * lb - (0, .1, 0), -DX * 2 * LB2, (0, HB + .1, 0), *BC)
m.pan(OB - DX * LB2 - GX * lb - (0, .1, 0), DX * 2 * LB2, (0, HB + .1, 0), *BC) if np.dot(np.cross(DX, (0, 1, 0)), GX) > 0 else m.pan(OB + DX * LB2 - GX * lb - (0, .1, 0), -DX * 2 * LB2, (0, HB + .1, 0), *BC)
o_, u__, v__ = OB - DX * LB2 - GX * lb + (0, HB, 0), GX * 2 * lb, DX * 2 * LB2; m.pan(o_, *((u__, v__) if np.cross(u__, v__)[1] < 0 else (v__, u__)), *BC); o_ = o_ - (0, HB, 0); m.pan(o_, *((u__, v__) if np.cross(u__, v__)[1] > 0 else (v__, u__)), 'beton', '#2f2c2a')
F = fx(xr, YD + 1, zr)
for s in (-1, 1):
    with F.la(OB + DX * s * LB2, ar): [F.boite((q * 3.25, 1.05, 0), (3.6, 2.5, .4), 'beton', '#5a5756', 0, decoupe=0) for q in (-1, 1)]; F.boite((0, HB + .28, 0), (10.1, .6, .44), 'beton', '#5f5c5b', .02); [F.cyl((q, 0, s * .1), (q, HB, s * .1), .02, n=4, mat='metal', col=ROUILLE) for q in ((-1.2, -.95) if s < 0 else (1.2,))]
    [m.bloc(OB + DX * s * LB2 + GX * q * 3.25 + (0, 1.05, 0), (3.6, 2.5, .4), ar) for q in (-1, 1)]; m.bloc(OB + DX * s * LB2 + (0, HB + .28, 0), (10.1, .6, .44), ar)
def buse(a, b, dy=0.): return OB + DX * a + GX * b + (0, dy, 0)
P('flaque_eau', buse(1.5, .2, .03), 0, 1.6); P('flaque_eau', buse(-2.5, -.2, .03), 90, 1.4, graine=1); P('matelas', buse(-2.6, -.75, .02), ar + 90, .9, col='#4a4a44'); P('debris', buse(2.6, .2, .02), 0, .8, graine=4); P('bougie', buse(-1.2, -1.2, .02)); P('seau', buse(3.4, -1.1, .01), 0); P('crane', buse(-3.6, -1.1, .3), 40)
q = buse(0, .35); rep('ev_drain', q[0], q[2], ar, YD); q = buse(.4, 1.44, 1.35); mur_r(2, -105.4, 151.11, 0, 1.5 + 1.6); butin(3, *buse(-1.7, -1.1, .22))
NOTE['buse'] = [round(float(v), 2) for v in (*OB, ar)]
