"""Fen : prédatrice noire et filiforme, immense chevelure orange trempée d'encre qui cache le visage, yeux pâles luisants, t-shirt trop grand, griffes-lames, piques au dos, queue tranchante."""
from ski import *
ENCRE = '#120d18'; NOIR, NOIR2, CHEV, CHEV2, POINTE, TEE, TEE2, JEAN, JEAN2, LAME, PALE = '#231d2e', '#17121f', '#d2602b', '#f59a56', '#3a1420', '#d9d2e4', '#a79cbc', '#5a6c93', '#40506f', '#cfe0ef', '#e4f5ff'
def fabrique():
    s = rig(H=3.05, tete=.50, epaule=.34, hanche=.175, jambe=.50, bras=.66, avant=.62, main=.25, pied=.5, cou=.16); cheville(s, .20); bouge(s, ['cou'], (0, 0, .06)); bouge(s, ['tete'], (0, -.05, .20)); M = []; hy, sy = s.hy, s.sy; Hc = s.P['tete'] + V3(0, .22, .01); R = V3(.245, .250, .240); tp = sur(Hc, R); chs = []; sou = {}; T3 = ['bassin', 'colonne', 'torse']
    # ── tête noire, à peine visible sous les cheveux ──
    tete = boule_tete(s, Hc, R, NOIR2, menton=.20, plume=1.6); tete.lueur = .75; M.append(tete)
    M.append(tuyau('cou', [(0, sy - .16, -.02), (0, sy + .04, .06), Hc + V3(0, -.12, -.04)], [(0, .16, .15), (.4, .105, .105), (1, .095, .095)], NOIR, ['torse', 'cou', 'tete'], n=12, anneaux=6, lisse_chemin=1, plume=1.4, dur=.06))
    # ── chevelure ──
    def ph(c):
        c.fond(CHEV); c.degrade(.0, .16, '#a5401f', .8, 0.); c.forme([(-5, .13), (14, .17), (34, .12), (52, .19), (74, .13), (96, .20), (120, .13), (142, .18), (164, .13), (185, .17), (185, .22), (164, .185), (142, .245), (120, .19), (96, .285), (74, .19), (52, .26), (34, .175), (14, .23), (-5, .19)], CHEV2); c.degrade(.60, .90, POINTE, 0., 1.); c.degrade(.84, 1., ENCRE, 0., 1.)
        for a, e, t0 in ((46, 10, .05), (88, 14, .24), (134, 11, .08)): c.trait([(a, t0), (a + (90 - a) * .12, .45), (90 + (a - 90) * .3, .94)], e, '#4a1518', (.15, 1, .1))
        c.trait([(262, .1), (270, .5), (270, .9)], 12, '#4a1518')
    H_ = ('c', Hc - V3(0, .10, .02))
    def me(nom, P, w, ep=.40, i0=None, n=12, fin=H_, k=3, soup=None, net=.15, **o):
        att = 'tete'
        if i0 is not None: Q = coupe_os(P[i0:], k); a = chaine_os(s, nom, Q); chs.append(a); sou[a[0]] = soup or dict(raide=46, amorti=5, max=.85, poids=4.); att = ('chaine', ['tete', *a])
        M.append(lame(nom, P, w, ep, fin, ph, att, n=n, net=net, feuille='cheveux', plume=1.7, **o))
    M.append(calotte(Hc, R, CHEV, k=1.10, front=.10, creux=.16, n=18, m=11, plume=1.5))
    # rideau de devant : trois mèches ; les yeux luisent dans les fentes
    me('mil', [tp(-6, 84, 1.04), tp(-12, 58, 1.24), tp(-9, 34, 1.27), tp(-2, 10, 1.22), tp(1, -20, 1.24), Hc + V3(-.03, -.36, .33)], [.05, .088, .066, .022, .017, 0], .45, n=11)
    for g, S in ((1, 'G'), (-1, 'D')):
        y1 = 1.30 if g > 0 else 1.08
        me('av' + S, [tp(20 * g, 82, 1.04), tp(50 * g, 50, 1.28), tp(59 * g, 8, 1.34), tp(44 * g, -34, 1.40), Hc + V3(.135 * g, -.48, .34), Hc + V3(.205 * g, -.82, .36), Hc + V3(.10 * g, -y1, .36)], [.06, .125, .118, .125, .118, .085, 0], .36, 3, n=16, k=3)
        me('fr' + S, [tp(10 * g, 80, 1.05), tp(24 * g, 58, 1.25), tp(35 * g, 36, 1.30), tp(38 * g, 17, 1.25)], [.05, .080, .060, 0], .40, n=8)
        me('co' + S, [tp(80 * g, 80, 1.03), tp(84 * g, 46, 1.32), tp(88 * g, 4, 1.46), Hc + V3(.40 * g, -.42, -.02), Hc + V3(.45 * g, -.80, .02), Hc + V3(.36 * g, -1.16, .06), Hc + V3(.46 * g, -1.50, .0)], [.07, .150, .155, .155, .145, .100, 0], .36, 2, n=15, k=4)
        me('de' + S, [tp(140 * g, 80, 1.03), tp(140 * g, 46, 1.34), tp(142 * g, 2, 1.50), Hc + V3(.33 * g, -.46, -.36), Hc + V3(.42 * g, -.92, -.42), Hc + V3(.28 * g, -1.34, -.40), Hc + V3(.46 * g, -1.76, -.36)], [.07, .165, .170, .175, .160, .110, 0], .36, 2, n=15, k=4, fin=(.45 * g, 0, -1))
        # cornes de cheveux
        me('corne' + S, [tp(50 * g, 56, .95), tp(56 * g, 60, 1.62), tp(74 * g, 57, 2.25), tp(96 * g, 48, 3.15)], [.085, .130, .098, 0], .60, 1, n=8, k=2, net=.6, soup=dict(raide=200, amorti=9, max=.35, poids=.6), fin=(.3 * g, .2, 1))
    me('dos', [tp(180, 84, 1.03), tp(180, 48, 1.36), tp(180, 0, 1.52), Hc + V3(.02, -.52, -.42), Hc + V3(-.05, -1.00, -.48), Hc + V3(.05, -1.45, -.46), Hc + V3(-.10, -1.90, -.42)], [.08, .185, .19, .19, .175, .12, 0], .34, 2, n=15, k=4, fin=(0, 0, -1))
    for g in (1, -1): # barrettes en croc
        p = tp(52 * g, 34, 1.46); M.append(cone('barrette', [p + V3(-.035 * g, .05, .01), p + V3(.0, 0, .02), p + V3(.03 * g, -.085, -.005)], .030, LAME, 'tete', n=5, plume=1., brille=.6))
    # ── t-shirt trop grand, imprimé d'une petite peluche ──
    def pt(c):
        c.fond(TEE); c.degrade(.55, 1., TEE2, 0., .75); c.bande(-.1, .022, TEE2); c.ligne([(-180, .024), (180, .024)], 7)
        for g in (1, -1): c.trait([(g * 52, .16), (g * 40, .30), (g * 46, .40)], 11); c.trait([(g * 70, .52), (g * 40, .60), (g * 16, .62)], 12); c.trait([(g * 66, .74), (g * 44, .80), (g * 20, .79)], 11); c.trait([(g * 90, .2), (g * 88, .55), (g * 94, 1.)], 10); c.trait([(g * 120, .4), (g * 150, .5), (g * 165, .48)], 11); c.trait([(g * 130, .75), (g * 155, .7)], 11)
        o = lambda P, y0=.36, k=1.: [(x * 26 * k, y0 + y * .085 * k) for x, y in P]; tet = [(math.cos(q) * 1.0, math.sin(q) * .95) for q in np.linspace(.0, 6.28, 20)]; c.forme(o([(-.95, -.4), (-1.15, -1.7), (-.35, -.85)]), CHEV, trait=9); c.forme(o([(.95, -.4), (1.15, -1.7), (.35, -.85)]), CHEV, trait=9); c.forme(o(tet), CHEV, True, trait=9)
        for g in (1, -1): c.forme(o([(g * .42 + math.cos(q) * .20, -.02 + math.sin(q) * .26) for q in np.linspace(0, 6.28, 10)]), ENCRE)
        c.ligne(o([(-.55, .45), (-.3, .62), (0, .5), (.3, .62), (.55, .45)]), 8); c.ligne(o([(0, -.95), (0, -.60)]), 7); [c.ligne(o([(-.10, -.9 + i * .1), (.10, -.9 + i * .1)]), 5) for i in range(4)]
        for a, t, k in ((-70, .60, 1.), (110, .30, .8), (-128, .55, 1.1), (48, .90, .8)): c.forme([(a + 7 * k * math.cos(q) * (1 if i % 2 else .55), t + .030 * k * math.sin(q) * (1 if i % 2 else .55)) for i, q in enumerate(np.linspace(0, 6.28, 11)[:-1])], NOIR2, trait=7)
    NT = 11; tt = tuyau('tee', [(0, sy - .02, -.01), (0, sy - .5, .0), (0, hy - .20, 0)], [(0, .150, .150), (.05, .235, .185), (.13, .315, .215), (.35, .300, .225), (.65, .285, .235), (1, .325, .270)], pt, T3, n=NT * 2, anneaux=12, sq=2.3, net=.5, bouts=(True, False), plume=1.8, dur=.08); q = np.round(tt.uv[:, 0] * NT * 2).astype(int); tt.v[:, 1] -= tt.uv[:, 1] ** 6 * np.where(q % 2, .075 + .035 * np.sin(q * 2.3), -.025); tt.n = norm_l(tt.v, tt.f); tt.att = Libre(['torse', 'colonne', 'bassin', 'cuisse_G', 'cuisse_D'], lambda v: (lambda y, x: np.stack([ss(hy + .42, hy + .75, y), ss(hy + .10, hy + .35, y) * (1 - ss(hy + .42, hy + .75, y)), (1 - ss(hy + .10, hy + .35, y)) * (.35 + .65 * ss(hy - .28, hy + .05, y)), (1 - ss(hy - .28, hy + .05, y)) * .65 * (.5 + .5 * np.clip(x / .2, -1, 1)), (1 - ss(hy - .28, hy + .05, y)) * .65 * (.5 - .5 * np.clip(x / .2, -1, 1))], 1))(v[:, 1], v[:, 0])); M.append(tt)
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; no = V3(math.sin(ANG), math.cos(ANG), 0)
    m = tuyau('manchette_G', [a - d * .15 + V3(0, .02, 0), a + d * .02, a + d * .36], [(0, .10, .12), (.35, .155, .165), (.7, .165, .175), (1, .185, .195)], lambda c: (c.fond(TEE), c.degrade(.5, 1., TEE2, 0., .7), c.ligne([(-180, .88), (180, .88)], 6), c.trait([(20, .3), (40, .5), (36, .75)], 11), c.trait([(100, .4), (84, .6)], 10), c.trait([(170, .3), (150, .6)], 10)), ['torse', 'epaule_G', 'bras_G'], n=16, anneaux=7, bouts=(True, False), net=.5, plume=1.8, dur=.06); q = np.round(m.uv[:, 0] * 16).astype(int); m.v += d * (m.uv[:, 1] ** 5 * np.where(q % 2, .045, -.02))[:, None]; m.n = norm_l(m.v, m.f); M += [m, miroite(m)]
    # ── bras noirs, avant-bras en massue ──
    def pn(c):
        c.fond(NOIR); c.degrade(.5, 1., NOIR2, 0., 1.)
        for A in (0, 90, 180, -90): c.trait([(A, .52), (A + 14, .70), (A + 4, .92)], 10, '#4c4362', (.1, 1, .1))
    m = tuyau('bras_G', [a, b, w + d * .02], [(0, .090, .095), (.25, .085, .088), (.47, .066, .070), (.55, .078, .082), (.80, .118, .122), (1, .085, .095)], pn, ['epaule_G', 'bras_G', 'avant_G'], n=12, anneaux=12, net=.4, plume=1.6, dur=.05); M += [m, miroite(m)]
    B = [cone('pic', [b - no * .0 + V3(0, 0, -.04) - d * .02, b + V3(0, 0, -.18) - d * .10, b + V3(0, 0, -.36) - d * .26], .060, NOIR2, ['avant_G'], n=6, plume=1.5)]
    for u in (.34, .56): p = b + d * u; B.append(cone('pic', [p + no * .05, p + no * .17 - d * .04, p + no * .27 - d * .15], .050, NOIR2, 'avant_G', n=6, plume=1.4))
    M += B + [miroite(q) for q in B]
    for g in 'GD': M += patte(s, g, NOIR, LAME, doigts=4, taille=1.06, Lg=1.15, plume=1.5, gros=1.0, courbe=.40, eventail=.42)
    # ── short de jean, jambes, pieds en pointe ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    m = tuyau('jambe_G', [h + V3(0, .02, 0), h + V3(.01, -.10, 0), k + V3(.01, 0, .02), an], [(0, .135, .16), (.25, .150, .175, 0, .01), (.44, .088, .105, 0, .02), (.52, .092, .120, 0, .02), (.66, .095, .130, 0, -.06), (.84, .052, .064, 0, -.085), (1, .066, .080)], pn, ['bassin', 'cuisse_G', 'jambe_G'], n=12, anneaux=14, net=.4, plume=1.6, dur=.06); M += [m, miroite(m)]
    m = tuyau('short_G', [h + V3(-.005, .20, 0), h + V3(.005, -.10, 0), h + V3(.012, -.46, .006)], [(0, .15, .165), (.35, .168, .185), (1, .172, .188)], lambda c: (c.fond(JEAN), c.degrade(.5, 1., JEAN2, 0., .8), c.trait([(90, 0), (92, .5), (90, 1)], 9), c.trait([(-40, .42), (0, .50), (30, .46)], 11), c.trait([(40, .7), (10, .78)], 10), c.trait([(160, .5), (178, .55)], 10), c.forme([(-24, .66), (12, .64), (18, .76), (-20, .78)], NOIR2, trait=6), *[c.ligne([(-20 + i * 7, .655), (-18 + i * 7, .77)], 4, TEE) for i in range(5)]), ['bassin', 'cuisse_G'], n=14, anneaux=7, bouts=(True, False), net=.5, plume=1.7, dur=.06); q = np.round(m.uv[:, 0] * 14).astype(int); m.v[:, 1] -= m.uv[:, 1] ** 6 * np.where(q % 2, .05, -.02); m.v[:, 0] = np.maximum(m.v[:, 0], .012); m.n = norm_l(m.v, m.f); M += [m, miroite(m)]
    B = [tuyau('pied', [an + V3(0, .02, -.02), an + V3(.004, -.09, .10), an + V3(.008, -.155, .30)], [(0, .070, .080), (.35, .085, .075), (.75, .075, .050), (1, .050, .032)], NOIR, ['pied_G', 'orteil_G'], n=10, anneaux=6, devant=(0, 1, 0), net=.5, plume=1.5, dur=.04), cone('ergot', [an + V3(0, .0, -.05), an + V3(0, -.08, -.14), an + V3(0, -.19, -.17)], .045, LAME, 'pied_G', n=6, plume=1.2, brille=.5)]
    for x in (-.045, .015, .070): p = an + V3(.004 + x, -.150, .27 - abs(x)); B.append(cone('serre', [p, p + V3(x * .5, .022, .12), p + V3(x * .9, -.035, .28)], .036, LAME, 'orteil_G', n=6, plume=1.2, brille=.5))
    for u in (.18, .34): p = k + (an - k) * u; B.append(cone('pic', [p + V3(.02, 0, -.06), p + V3(.04, .05, -.24), p + V3(.05, .16, -.36)], .050, NOIR2, 'jambe_G', n=6, plume=1.4))
    M += B + [miroite(q) for q in B]
    # ── piques du dos : deux rangées qui percent le t-shirt et les cheveux ──
    def pp(c): c.fond(NOIR2); c.degrade(.45, 1., LAME, 0., 1.)
    for i, (y, z, l, os_) in enumerate(((sy - .10, -.12, .74, 'torse'), (sy - .36, -.17, .86, 'torse'), (sy - .64, -.18, .76, 'colonne'), (sy - .92, -.17, .56, 'bassin'))):
        for g in (1, -1): p = V3(.10 * g, y, z); u = nz(V3(.52 * g, .30 - .10 * i, -1)); M.append(cone('pique', [p - u * .04, p + u * l * .5 + V3(0, .02, 0), p + u * l + V3(0, .16, 0)], .068, pp, os_, n=7, feuille='pique', plume=1.6, brille=.4, ventre=.8, anneaux=5))
    # ── queue : fouet noir, ailerons, lame de faux ──
    P = [V3(0, hy + .02, -.12), V3(.03, hy - .08, -.52), V3(.06, 1.22, -.95), V3(.02, .86, -1.35), V3(-.10, .66, -1.85), V3(-.12, .84, -2.35), V3(0, 1.22, -2.70)]; Q = coupe_os(P, 6); T = nz(Q[-1] - Q[-2]); a_ = chaine_os(s, 'queue', [*Q, Q[-1] + T * .5], 'bassin'); chs.append(a_); sou[a_[0]] = dict(raide=60, amorti=5, max=.5, poids=.3); att = ('chaine', ['bassin', *a_])
    M.append(tuyau('queue', P, [(0, .085, .085), (.3, .074, .074), (.7, .052, .052), (1, .040, .040)], lambda c: (c.fond(NOIR), [c.ligne([(-180, .06 + i * .062), (180, .06 + i * .062)], 6, '#4c4362') for i in range(15)]), att, n=9, anneaux=22, lisse_chemin=1, net=0, plume=1.6))
    for u, l in ((.30, .20), (.44, .22), (.58, .22), (.72, .20)): c_, t_ = le_long(P, [u])[0][0], None; t_ = nz(le_long(P, [u + .03])[0][0] - c_); up = nz(np.cross(t_, (1, 0, 0))); up = up if up[1] > 0 else -up; M.append(cone('aileron', [c_ + up * .02, c_ + up * l * .6 + t_ * .06, c_ + up * l + t_ * .22], .045, NOIR2, att, n=5, plume=1.4))
    X = nz(np.cross(T, (1, 0, 0))); X = X if X[1] > 0 else -X; lam = [(-.03, -.10), (.035, -.10), (.10, .05), (.13, .26), (.08, .52), (-.06, .82), (-.02, .52), (-.06, .30), (-.13, .16), (-.06, .08)]
    M.append(extrude('faux', lam, .036, .013, (Q[-1] + T * .02, -X, T), lambda c: (c.fond(NOIR2), c.forme([(.60, 1.1), (.62, .85), (.70, .60), (.52, .32), (.18, -.02), (.5, -.1), (1.1, .2), (1.1, 1.)], LAME), c.trait([(.62, .85), (.70, .60), (.52, .32), (.2, 0)], 9)), att, plume=1.7, brille=.9))
    V_ = dict(trait=PALE, peau=NOIR2, oeil=dict(x=.190, y=.500, l=.122, h=.125, iris='#e4f5ff', pupille='#17121f', forme='fente', rx=.62, ry=1.0, blanc='#f4fbff', repos=.60, queue=-.24, inc=.24, t=.010, pli=0, ombre=0, vers=-.04), base=dict(c=1.2, w=1.2), bouche=dict(y=.775, l=.165, t=.010, crocs=1.2, rictus=1, fond='#e4f5ff', dents='#17121f', langue='#17121f'))
    return s, M, dict(nom='Fen', visage=V_, chaines=chs, souples=sou, encre=ENCRE, taille=3.1, contour='#a8705c')
