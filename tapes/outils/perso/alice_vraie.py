"""Alice, vraie forme : démon immense et maigre, brun-prune presque noir. Tête hérissée d'un seul bloc, un seul œil fendu, diadème, longue mèche en faux,
trois paires d'os pointus dans le dos, bras cassés aux coudes finis en trois lames, jambes en aiguilles, pan noir qui flotte devant, longue queue à barbes.
Faces tournées vers l'extérieur sombres, faces intérieures pâles : c'est ainsi que le dessin détache les membres du fond.
Fabrique : python tapes/outils/perso/alice_vraie.py [sortie.glb]   (ateliers communs lus dans requiem/outils)"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils'))
from trait import *
from grands import agrandis
_lame, _tuyau = lame, tuyau
def tuyau(nom, P, cles, *a, anneaux=None, **k):
    """Choisit le nombre d'anneaux qui évite deux anneaux presque confondus (ils laissent un trait parasite dans le contour)."""
    n = anneaux or max(len(cles) * 3, 8); ts = [q[0] for q in cles]; ecart = lambda m: np.diff(np.unique(np.round(np.r_[np.linspace(0, 1, m), ts], 4))).min() * m; return _tuyau(nom, P, cles, *a, anneaux=max(range(n, n + 14), key=ecart), **k)
ENCRE = '#231518'; CORPS, NOIR, PALE, MAUVE = '#463136', '#2d1e21', '#695056', '#896571'
U = .0018          # mètres (taille humaine) par pixel du dessin
E = 2.38           # agrandissement final
LB = 24            # penché déjà présent au repos, en degrés (le dessin en montre 42)
HY = .955

def rx(v, deg): a = math.radians(deg); v = np.asarray(v, float); y, z = v[..., 1], v[..., 2]; o = v.copy(); o[..., 1] = y * math.cos(a) - z * math.sin(a); o[..., 2] = y * math.sin(a) + z * math.cos(a); return o  # + : vers l'avant
T0 = (548, 255); TB = V3(0, HY + (330 - T0[1]) * U, (575 - T0[0]) * U)
def bas(px, py, x=0.): return V3(x, HY + (330 - py) * U, (575 - px) * U)                     # sous le torse : comme dessiné
def haut(px, py, x=0.): return TB + rx(V3(0, (T0[1] - py) * U, (T0[0] - px) * U), LB - 42) + [x, 0, 0]  # torse : dessin redressé
HC = haut(396, 136)
def tt(px, py, z=0.): return HC + V3((px - 405) * U, (135 - py) * U, z)                      # tête, vue de face

def squelette():
    s = rig(H=1.6, tete=.27, epaule=.098, hanche=.062, jambe=HY / 1.6, bras=.285, avant=.35, main=.12, pied=.05, cou=.07); s.pos = [np.array(p, float) for p in s.pos]; s.bout = [np.array(p, float) for p in s.bout]
    def met(n, p, b): i = s.i(n); s.pos[i] = np.array(p, float); s.bout[i] = np.array(b, float)
    met('colonne', bas(566, 300), TB); met('bassin', (0, HY, 0), bas(566, 300)); met('torse', TB, haut(500, 178)); met('cou', haut(482, 176), haut(414, 172)); met('tete', haut(414, 172), HC + [0, .05, 0])
    d = s.d
    for g, S in ((1, 'G'), (-1, 'D')):
        m = V3(g, 1, 1); a = haut(494, 186, .098); b = a + d * .266; w = b + d * .275 + [0, 0, .010]; q = w + d * .12
        met('epaule_' + S, haut(520, 186, .03) * m, a * m); met('bras_' + S, a * m, b * m); met('avant_' + S, b * m, w * m); met('main_' + S, w * m, q * m); met('doigts_' + S, q * m, (w + d * .27) * m); met('pouce_' + S, (w + d * .010 + [0, 0, .085]) * m, (w + d * .20 + [0, 0, .20]) * m)
        h, k, c = V3(.060, HY - .012, 0), V3(.064, .505, .010), V3(.066, .028, -.004)
        met('cuisse_' + S, h * m, k * m); met('jambe_' + S, k * m, c * m); met('pied_' + S, c * m, V3(.066, .012, .008) * m); met('orteil_' + S, V3(.066, .010, .010) * m, V3(.066, .004, .018) * m)
    s.P = {n: s.pos[i] for i, n in enumerate(s.n)}; s.B = {n: s.bout[i] for i, n in enumerate(s.n)}; s.hh = .27; s.ny = float(HC[1] - .125); return s

def lame(nom, P, w, ep, dehors, peint, att, n=9, c=8, **k):
    """Celle de l'atelier, avec les faces toujours tournées vers l'extérieur (mesuré anneau par anneau)."""
    m = _lame(nom, P, w, ep, dehors, peint, att, n=n, c=c, **k); C = m.v[:n * (c + 1)].reshape(n, c + 1, 3)[:, :c].mean(1); i = m.f[:, 0] // (c + 1); ok = i < n; g = m.v[m.f].mean(1); fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    j = np.clip(i[ok], 0, n - 2); 
    if (fn[ok] * (g[ok] - (C[j] + C[j + 1]) / 2)).sum() < 0: m.f = m.f[:, ::-1]
    m.n = norm_l(m.v, m.f); return m

def deux_tons(dehors, dedans, a0=-178, a1=-3): return lambda c: (c.fond(dehors), c.forme([(a0, -.1), (a1, -.1), (a1, 1.1), (a0, 1.1)], dedans))
def lame2(dehors, dedans): return lambda c: (c.fond(dehors), c.forme([(181, -.1), (359, -.1), (359, 1.1), (181, 1.1)], dedans))  # 0-180 : face visible, 180-360 : envers

def plaque(nom, contour, place, ep, peint, att, niv=2, **k):
    """Plaque découpée puis pliée sur une surface : contour 2D dans le repère du dessin ; place(points) -> positions, normale vers l'avant."""
    p = np.asarray(contour, float); p = p[::-1] if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) < 0 else p; f = np.array(oreilles(p)); bord = [(i, (i + 1) % len(p)) for i in range(len(p))]
    for _ in range(niv):
        P = [tuple(q) for q in p]; mil = {}; nf = []
        def m(a, b):
            c = (min(a, b), max(a, b))
            if c not in mil: mil[c] = len(P); P.append(tuple((np.array(P[a]) + np.array(P[b])) / 2))
            return mil[c]
        for a, b, c in f: x, y, z = m(a, b), m(b, c), m(c, a); nf += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
        bord = [t for a, b in bord for t in ((a, m(a, b)), (m(a, b), b))]; p, f = np.array(P), np.array(nf)
    A = place(p); n = norm_l(A, f, False); n = n if n[:, 2].mean() > 0 else -n; k0 = len(p); v = np.vstack([A + n * ep / 2, A - n * ep / 2]); F_ = list(map(tuple, f)) + [tuple(np.array(t[::-1]) + k0) for t in f] + [t for a, b in bord for t in ((a, k0 + a, k0 + b), (a, k0 + b, b))]
    return oriente(Morceau(nom, v, F_, None, None, None, peint, att, **k))

def fabrique():
    s = squelette(); M = []; ch, so = [], {}
    def chaine(nom, pere, pts, **r):
        l = []; p = pere
        for i in range(len(pts) - 1): o = f'{nom}{i}'; s.os(o, p, pts[i], pts[i + 1]); p = o; l.append(o)
        ch.append(l); so[l[0]] = r; return ('chaine', [pere, *l])
    def double(m): M.extend([m, reflet(m)])

    # ── tête : un seul bloc hérissé, la chevelure et le visage ne font qu'un
    R = V3(.112, .122, .114); tete = boule('tete', HC, R, CORPS, 'tete', n=36, m=24, plume=.3, ao=1.6, deforme=lambda d: np.stack([1 - .16 * np.clip(-d[:, 1] - .25, 0, 1) ** 1.2, np.ones(len(d)), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, HC[1] + R[1], R[1] * 2); M.append(tete)
    M.append(boule('crane', tt(418, 118, -.022), [.108, .104, .108], CORPS, 'tete', n=24, m=16, plume=.0, ao=1.6))
    def pic(nom, P, w, ep=(.12, .42, .55, .6), att='tete', n=11, dehors=(0, 0, 1), net=.2):  # la racine se fond dans la tête : mêmes normales, pas de trait
        m = lame(nom, P, [x * U for x in w], ep, dehors, CORPS, att, n=n, net=net, c=8, ao=1.6); u = np.clip((np.linalg.norm((m.v - HC) / R, axis=1) - 1.02) / .55, 0, 1); m.n = nz(m.n * (.25 + .75 * u[:, None]) + nz((m.v - HC) / R) * (1 - u[:, None]) * 1.4); m.plume = .75 * np.clip(u * 3, 0, 1); M.append(m)
    F_ = dict(  # (x, y) du dessin et profondeur ; demi-largeurs en pixels
        haut=([(428, 124, .058), (452, 84, .010), (474, 54, -.030), (492, 22, -.050)], (40, 32, 14, 0)),
        droite=([(434, 124, .064), (474, 110, .022), (508, 97, -.030), (542, 79, -.055)], (42, 34, 18, 0)),
        petite=([(442, 148, .066), (476, 149, .030), (502, 152, .010), (529, 154, .0)], (20, 15, 8, 0)),
        joueG=([(432, 160, .076), (444, 184, .076), (441, 204, .070), (432, 224, .064)], (22, 15, 8, 0)),
        joueD=([(384, 168, .080), (378, 194, .082), (374, 211, .074), (371, 226, .068)], (20, 13, 6, 0)),
        basD=([(376, 148, .072), (354, 172, .070), (337, 194, .052), (319, 218, .040)], (40, 30, 15, 0)),
        gauche=([(378, 126, .072), (344, 133, .060), (318, 140, .036), (291, 144, .022)], (36, 21, 8, 0)))
    for n, (P, w) in F_.items(): pic('ch_' + n, [tt(*p) for p in P], w)
    # l'arrière du crâne, que le dessin ne montre pas : les mêmes pointes franches, rabattues vers la nuque
    sp = lambda az, el, r: HC + [.018, .014, -.012] + r * V3(math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)))
    for i, (az, e0, e1, L, w) in enumerate(((180, 46, 26, .25, 40), (136, 34, 20, .25, 38), (-134, 40, 22, .25, 38), (180, 14, -8, .30, 42), (128, -2, -14, .21, 30), (-130, 4, -12, .23, 30), (156, -18, -28, .23, 30), (-156, -18, -28, .23, 30), (98, 2, -30, .205, 27), (-98, 2, -30, .205, 27))):
        pic('ch_dos%d' % i, [sp(az, e0, .055), sp(az, e0 * .6 + e1 * .4, .118), sp(az, e1, L * .74), sp(az, e1 - 4, L)], (w, w * .74, w * .34, 0), (.2, .5, .55, .6), dehors=('c', HC))

    # ── la mèche en faux : du diadème, par-dessus la tête, jusqu'au menton
    P = [tt(x / 4 + 210, y / 4, z) for x, y, z in ((740, 330, .03), (690, 285, .045), (610, 235, .055), (520, 214, .065), (430, 219, .075), (330, 240, .085), (240, 278, .095), (155, 342, .10), (90, 422, .105), (50, 512, .105), (30, 610, .10), (33, 725, .095))]
    att = chaine('meche', 'tete', [P[1], P[4], P[6], P[8], P[11]], raide=95, amorti=6, max=.34, poids=.8); M.append(lame('meche', P, [x / 4 * U for x in (9, 9, 20, 30, 42, 50, 57, 55, 45, 27, 12, 0)], .42, (0, 0, 1), CORPS, att, n=26, c=8, plume=.6))

    # ── diadème : relevé point par point sur le dessin, plié sur le front
    cc = [(887, 427), (800, 384), (700, 371), (640, 378), (600, 408), (572, 442), (520, 362), (505, 360), (483, 322), (514, 340), (520, 356), (565, 381), (503, 247), (470, 235), (447, 170), (500, 208), (506, 245), (610, 297), (728, 341), (704, 282), (680, 268), (663, 220), (713, 248), (712, 280), (790, 350)]
    def place(p):
        x, y = (p[:, 0] / 4 + 210 - 405) * U, (135 - p[:, 1] / 4) * U; r = 1.05; q = 1 - (x / (.112 * r)) ** 2 - (y * .86 / (.122 * r)) ** 2; return HC + np.stack([x, y, .114 * r * np.sqrt(np.maximum(q, 0) + .10) + .004], 1)
    M.append(plaque('diademe', cc, place, .010, MAUVE, 'tete', plume=.5, ao=1.4))

    # ── cou et torse : bréchet saillant, taille creusée
    M.append(tuyau('cou', [haut(520, 200), haut(484, 178), haut(444, 166), haut(414, 160)], [(0, .040, .040), (.35, .036, .034), (1, .034, .034)], deux_tons(CORPS, PALE, -26, 26), ['torse', 'cou', 'tete'], n=12, anneaux=9, net=.3, plume=.6))
    ch_ = [haut(486, 168), haut(502, 190), haut(512, 222), haut(530, 250), bas(550, 288), bas(570, 322), bas(584, 356)]
    def ptorse(c): c.fond(CORPS); c.forme([(-30, -.1), (30, -.1), (24, .5), (20, .68), (-20, .68), (-24, .5)], PALE); c.forme([(-185, .70), (-90, .76), (0, .66), (90, .76), (185, .70), (185, 1.1), (-185, 1.1)], NOIR)
    M.append(tuyau('torse', ch_, [(0, .050, .030), (.10, .094, .062), (.30, .082, .073), (.46, .054, .056), (.62, .042, .044), (.80, .068, .058), (1, .040, .040)], ptorse, ['bassin', 'colonne', 'torse'], n=16, anneaux=24, net=.55, sq=1.8, plume=.7, dur=.05))
    # échine : petites écailles entre les os du dos, jusqu'à la queue
    for q, r_, l_ in ((haut(572, 176), 42, .050), (haut(584, 214), 30, .045), (haut(580, 246), 14, .040), (bas(590, 286), 8, .040), (bas(610, 322), 0, .045)):
        D = rx(V3(0, .35, -1), 0); M.append(lame('echine', [q + [0, 0, .060], q, q + nz(D) * l_], [.013, .013, 0], .9, (1, 0, 0), CORPS, 'torse' if r_ > 10 else 'bassin', n=5, net=.6, c=6, plume=.5))
    # ── trois paires d'os pointus dans le dos : vers le haut, vers l'arrière, en faux
    def os_dos(nom, P, w): double(lame(nom, [haut(x - 10, y - 2, X) for x, y, X in P], [x * U for x in w], .42, (1, .15, 0), lame2(CORPS, PALE), 'torse', n=14, net=.12, c=8, plume=.7, feuille='os_dos'))
    os_dos('os_haut', [(520, 190, .046), (536, 150, .060), (545, 112, .078), (570, 72, .100), (606, 36, .122), (642, 9, .140)], (34, 24, 22, 20, 10, 0))
    os_dos('os_mil', [(528, 214, .046), (566, 194, .066), (606, 158, .096), (650, 128, .124), (694, 106, .148), (738, 96, .164)], (28, 17, 16, 15, 8, 0))
    os_dos('os_bas', [(546, 250, .034), (582, 250, .052), (620, 226, .080), (660, 214, .102), (694, 211, .116), (729, 214, .126)], (18, 11, 11, 11, 6, 0))

    # ── bras : droits, secs, cassés net aux coudes ; l'avant-bras s'élargit vers la main
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; N = V3(-d[1], d[0], 0); Zz = V3(0, 0, 1)
    M_b = tuyau('bras', [a - d * .030, a + d * .02, b - d * .02, b + d * .012], [(0, .012, .014), (.10, .032, .037), (.5, .029, .036), (.9, .030, .038), (1, .024, .030)], deux_tons(NOIR, CORPS), ['epaule_G', 'bras_G', 'avant_G'], n=10, anneaux=14, net=.7, sq=1.7, plume=.8, dur=.012); double(M_b)
    M_a = tuyau('avant_bras', [b - d * .022, b + d * .03, w - d * .06, w + d * .03], [(0, .024, .030, 0, -.004), (.12, .031, .040), (.45, .030, .046), (.80, .032, .063, 0, .004), (.95, .024, .064, 0, .010), (1, .016, .050, 0, .012)], deux_tons(NOIR, CORPS), ['bras_G', 'avant_G', 'main_G'], n=10, anneaux=16, net=.6, sq=1.7, plume=.8, dur=.012); double(M_a)
    double(lame('coude', [b + d * .050 - Zz * .010, b + d * .008 - Zz * .030, b - d * .020 - Zz * .052], [.030, .024, 0], .8, tuple(N), NOIR, 'avant_G', n=6, net=.7, plume=.7))
    # ── mains : trois lames, l'une très écartée (relevé du dessin : le long de la main, puis vers l'avant)
    mm = lambda q, l, h=0.: w + d * q * U + Zz * l * U + N * h
    double(tuyau('paume', [mm(-34, 4), mm(0, 7), mm(30, 16), mm(56, 22), mm(78, 20)], [(0, .024, .050), (.3, .0262, .0685), (.5, .025, .072), (.75, .020, .072), (1, .010, .052)], deux_tons(NOIR, PALE), ['avant_G', 'main_G'], n=10, anneaux=8, net=.5, sq=1.7, plume=.7, dur=.012))
    lm = lambda nom, P, W_, doigt: double(lame(nom, [mm(*p) for p in P], [x * U for x in W_], (.08, .22, .30, .30), tuple(N), lame2(NOIR, PALE), ['main_G', doigt], n=11, net=.25, c=8, plume=.7, feuille='lames', dur=.02))
    lm('lame_a', [(18, 26), (8, 58), (12, 84, -.002), (42, 104, -.004), (84, 119, -.008), (134, 127, -.014)], (26, 25, 19, 12, 7, 0), 'pouce_G')
    lm('lame_b', [(24, 28), (62, 42), (90, 45, -.002), (124, 38, -.006), (170, 16, -.012)], (30, 25, 13, 8, 0), 'doigts_G')
    lm('lame_c', [(24, 0), (64, -6), (92, -8, -.002), (122, -26, -.005), (152, -56, -.010)], (28, 20, 17, 10, 0), 'doigts_G')

    # ── jambes : cuisse en fuseau, genou pointu, tibia en aiguille jusqu'au sol
    h, k = s.P['cuisse_G'], s.P['jambe_G']; double(tuyau('cuisse', [h + [-.010, .062, -.012], h + [.002, .0, .0], h + [.006, -.09, .006], (h + k) / 2 + [.004, 0, .012], k + [0, .04, .008], k + [0, -.008, .020], k + [0, -.056, .034]], [(0, .020, .030), (.13, .044, .064), (.28, .053, .076), (.55, .043, .058), (.80, .032, .040), (.91, .025, .026, 0, .002), (1, .0015, .0015)], deux_tons(CORPS, PALE), ['bassin', 'cuisse_G'], n=12, anneaux=20, net=.45, sq=1.8, plume=.8, dur=.016))
    y = lambda t: k[1] * t; double(tuyau('tibia', [k + [0, .022, -.010], k + [0, -.03, -.004], V3(.066, y(.76), -.012), V3(.066, y(.4), -.004), V3(.066, y(.12), 0), V3(.066, .002, .006)], [(0, .006, .006, 0, .012), (.06, .020, .019, 0, .010), (.13, .029, .032), (.24, .035, .047, 0, -.006), (.55, .025, .034), (.85, .011, .014), (1, .0012, .0012)], deux_tons(CORPS, PALE), 'jambe_G', n=12, anneaux=22, net=.5, sq=1.8, plume=.8))

    # ── queue : par l'arrière, sous elle, puis elle passe à sa gauche et s'enroule devant
    Q = [(588, 352, 0, 40, .0), (622, 384, 0, 38, .0), (668, 432, .01, 35, .0), (704, 492, .03, 31, 0), (710, 556, .07, 28, 0), (684, 612, .15, 25, 0), (640, 630, .22, 23, 0), (594, 606, .28, 20, 0), (540, 566, .32, 16, 0), (488, 536, .34, 12, 0), (432, 532, .34, 10, 0), (384, 556, .33, 8.5, 0), (350, 602, .32, 7, 0), (340, 652, .31, 5.5, 0), (354, 688, .30, 4, 0), (390, 703, .29, 2.6, 0), (434, 700, .28, 0, 0)]
    Pq = np.array([bas(x - 5, y, X) for x, y, X, w_, _ in Q]); wq = np.array([q[3] for q in Q]) * U; Lq = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pq, axis=0), axis=1))]; Lq /= Lq[-1]
    att = chaine('queue', 'bassin', [Pq[i] for i in (0, 2, 3, 4, 6, 8, 9, 11, 13, 14, 16)], raide=120, amorti=7, max=.26, poids=.5)
    M.append(tuyau('queue', Pq, [(t, max(r, .0008) * .80, max(r, .0008)) for t, r in zip(Lq, wq)], CORPS, att, n=10, anneaux=54, net=.1, lisse_chemin=1, devant=(1, 0, 0), plume=.7))
    M[-1].v  # la largeur du dessin est dans le plan du profil
    fin = spline(Pq, 400); tq = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fin, axis=0), axis=1))]; tq /= tq[-1]
    for t, L_, w_ in ((.075, .072, 7), (.115, .096, 8), (.160, .098, 8), (.205, .096, 7.5), (.255, .080, 6.5), (.650, .078, 5), (.712, .088, 5.5), (.775, .078, 5), (.835, .060, 4)):
        i = int(np.searchsorted(tq, t)); p, T_ = fin[i], nz(fin[min(i + 4, 399)] - fin[max(i - 4, 0)]); r = np.interp(t, Lq, wq); O = nz(np.cross(T_, V3(1, 0, 0))); O = O if (t < .4 and O[2] < 0) or (t > .4 and O[2] > 0) or (t > .4 and abs(O[2]) < .3 and O[1] > 0) else -O
        s_ = .30 if t < .4 else .12; B = p + O * r * .25; M.append(lame('barbe', [B - T_ * .012, B + O * r * .30 + T_ * L_ * .30, B + O * (r * .38 + L_ * s_) + T_ * L_ * .72, B + O * (r * .38 + L_ * s_ * 1.2) + T_ * L_ * 1.20], [w_ * U, w_ * U * .8, w_ * U * .42, 0], .6, (1, 0, 0), CORPS, att, n=7, c=6, plume=.5))

    # ── le pan noir : noué à la taille, il s'envole devant et retombe en s'élargissant ; revers plus clair sur l'arête
    G = [((534, 312), (534, 314)), ((514, 346), (510, 356)), ((470, 379), (468, 412)), ((418, 386), (424, 420)), ((360, 394), (388, 433)), ((312, 416), (366, 462)), ((278, 456), (362, 500)), ((267, 508), (368, 540)), ((281, 566), (396, 599))]
    xs = [(-.066, .052), (-.080, .034), (-.100, .004), (-.120, -.020), (-.140, -.034), (-.155, -.040), (-.160, -.040), (-.162, -.034), (-.162, -.028)]; bo = np.array([[bas(*p, x=x[0]), bas(*q, x=x[1])] for (p, q), x in zip(G, xs)]); n = 20; A_, B_ = spline(bo[:, 0], n), spline(bo[:, 1], n); cen = (bo[:, 0] + bo[:, 1]) / 2
    att = chaine('pan', 'bassin', [cen[0], cen[2], cen[4], cen[6], cen[8]], raide=80, amorti=6, max=.34, poids=.6); m = 7; T_ = nz(np.gradient((A_ + B_) / 2, axis=0)); X_ = nz(B_ - A_); Nn = nz(np.cross(T_, X_)); vs, us = [], []
    for sg in (1, -1):
        for i in range(n):
            for j in range(m): u = j / (m - 1); e_ = .0045 + .010 * math.sin(math.pi * u); vs.append(A_[i] * (1 - u) + B_[i] * u + Nn[i] * (sg * e_ * .5 + .016 * math.sin(u * 5.2 + i * .22) * min(1, i / 6))); us.append((u, i / (n - 1)))
    f = []; k0 = n * m
    for i in range(n - 1):
        for j in range(m - 1): q = i * m + j; f += [(q, q + 1, q + m + 1), (q, q + m + 1, q + m), (k0 + q, k0 + q + m + 1, k0 + q + 1), (k0 + q, k0 + q + m, k0 + q + m + 1)]
        for j, sg in ((0, 1), (m - 1, -1)): q = i * m + j; f += [t[::sg] for t in ((q, q + m, k0 + q + m), (q, k0 + q + m, k0 + q))]
    for i, sg in ((0, -1), (n - 1, 1)):
        for j in range(m - 1): q = i * m + j; f += [t[::sg] for t in ((q, k0 + q + 1, q + 1), (q, k0 + q, k0 + q + 1))]
    def ppan(c): c.fond(NOIR); c.forme([(-.1, -.1), (.55, -.1), (.42, .20), (.26, .42), (.0, .60), (-.1, .60)], CORPS, True)
    vs = np.array(vs); f = np.array(f); M.append(oriente(Morceau('pan', vs, f, None, np.array(us), (.2, .75), ppan, att, a=(0, 1), plume=.7)))
    M.append(tuyau('ceinture', [bas(566, 300), bas(576, 322)], [(0, .058, .056), (.5, .066, .060), (1, .068, .062)], NOIR, ['bassin', 'colonne'], n=16, anneaux=4, net=.6, sq=1.9, plume=.6))

    V_ = dict(trait=CORPS, peau=CORPS, oeil=dict(x=0, y=.57, l=.222, h=.060, rot=-1.257, t=.0006, iris=MAUVE, blanc=MAUVE, pupille=CORPS, forme='fente', rx=.40, ry=2.6, repos=.62, iy=0, vers=0, ombre=0, pli=0), oeilD=dict(non=1), bouche=dict(non=1, y=.8, l=.1), base=dict(c=0, bas=.62, inc=0), marques=[])
    agrandis(s, M, E); poses = {'dessin': pose_dessin(s)}
    return s, M, dict(nom='Alice', visage=V_, chaines=ch, souples=so, encre=ENCRE, taille=round(1.6 * E, 2), poses=poses)

# ───────────── la pose du dessin (rangée dans le .glb, extras.poses.dessin : rotations locales + place du bassin) ─────────────
def quat(m):
    from scipy.spatial.transform import Rotation; return Rotation.from_matrix(m).as_quat()
def repere(y, z): y = nz(y); z = nz(np.asarray(z, float) - y * (np.asarray(z, float) @ y)); return np.stack([np.cross(y, z), y, z], 1)
def pose_dessin(s):
    from scipy.spatial.transform import Rotation as Ro; D = lambda n: nz(s.B[n] - s.P[n]); A = {n: np.eye(3) for n in s.n}; X = lambda t, l=0, r=0: Ro.from_euler('YXZ', [l, t, r], degrees=True).as_matrix()
    A['bassin'] = X(0); A['colonne'] = X(8); A['torse'] = X(42 - LB, 9, -5); A['cou'] = X(42 - LB, 20); A['tete'] = X(0, 84, 0)
    vise = lambda n, y, z, z0=(0, 0, 1): A.__setitem__(n, repere(V3(*y), V3(*z)) @ repere(D(n), V3(*z0)).T)
    for S, g in (('G', 1), ('D', -1)):
        A['epaule_' + S] = A['torse']; A_ = ((.52, .26, -1.), (.06, -1, .13), (.05, -1, .22)) if g > 0 else ((-.75, .02, -.85), (.16, -1, .14), (.10, -1, .22))
        vise('bras_' + S, A_[0], (0, -1, -.27)); vise('avant_' + S, A_[1], (0, .0, 1)); vise('main_' + S, A_[2], (0, 0, 1)); A['doigts_' + S] = A['main_' + S]; A['pouce_' + S] = A['main_' + S]
    vise('cuisse_G', (.10, -.18, .205), (0, 1, .8)); vise('jambe_G', (.0, .043, -.285), (0, -1, 0)); vise('cuisse_D', (-.135, -.182, .067), (0, .4, 1)); vise('jambe_D', (.03, -.297, -.095), (0, -.33, 1))
    for S in 'GD': A['pied_' + S] = A['orteil_' + S] = A['jambe_' + S]
    base = [n for n in s.n if n in A and not any(n.startswith(p) for p in ('queue', 'pan', 'meche'))]; loc, W = {}, {}
    for n in s.n:
        if n not in base: continue
        i = s.pere[s.i(n)]; pn = s.n[i] if i >= 0 else None; loc[n] = quat((A[pn].T if pn else np.eye(3)) @ A[n]); W[n] = (W[pn] + A[pn] @ (s.P[n] - s.P[pn])) if pn else s.P[n]
    tip = W['jambe_D'] + A['jambe_D'] @ (V3(-.066, .002, .006) * E - s.P['jambe_D']); b = s.P['bassin'].copy(); b[1] -= tip[1]; return dict(bassin=[round(float(x), 4) for x in b], q={n: [round(float(x), 4) for x in q] for n, q in loc.items() if n != 'racine'})

if __name__ == '__main__':
    s, M, x = fabrique(); d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', '..', 'res', 'perso', 'alice_vraie.glb'); assemble_perso(s, M, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, d, 2048, ENCRE)
