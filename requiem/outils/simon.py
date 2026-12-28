from corps import *
def fabrique(q=1.):
    s = rig(H=1.52, tete=.355, epaule=.13, hanche=.07, jambe=.45, bras=.215, avant=.2, main=.08, pied=.155); P, h = s.P, s.hh; pcs = []; sy, hy = s.sy, s.hy
    for i in range(1, 5): pass
    # chaînes de cheveux : longue crinière en pics dans le dos, épi au sommet
    c0 = np.array([0, s.ny + .62 * h, -.36 * h]); ch = []
    for j, (x, n) in enumerate(((0, 'a'), (.2, 'b'), (-.2, 'c'))):
        a = c0 + np.array([x * h, .06 * h * (1 if j == 0 else -1), 0]); b = a + np.array([x * .35 * h, -.12 * h, -.34 * h]); d = b + np.array([x * .3 * h, -.36 * h, -.22 * h]); e = d + np.array([0, -.36 * h, -.06 * h]); s.os(f'ch_{n}1', 'tete', a, b); s.os(f'ch_{n}2', f'ch_{n}1', b, d); s.os(f'ch_{n}3', f'ch_{n}2', d, e); ch.append([f'ch_{n}1', f'ch_{n}2', f'ch_{n}3'])
    ep0 = sur_crane(s, 0, 88, 1.0); s.os('ep_1', 'tete', ep0, ep0 + np.array([.02, .16, -.02]) * 1.)
    PE = '#e9e2f1'
    pk = peau(PE, '#ddcfe6')
    pcs.append(sculpte('peau', tete_sdf(s), (-.21, s.sy - .06, -.2), (.21, s.H + .01, .22), .0042 / q, 3600, pk, ['tete', 'cou', 'torse'], ao=1))
    lo, hi = boite_main(s); m = sculpte('main', main_sdf(s), lo, hi, .0026 / q, 1300, pk, ['avant_G', 'main_G', 'doigts_G', 'pouce_G']); pcs += [m, en_miroir(m)]
    # ── veste : corps sombre, manches claires
    a, e, w = P['bras_G'], P['avant_G'], P['main_G']; d = V(*s.d); hem = hy - .015
    tr_ = lambda p: tronc(p, [hem, hem + .035, hy + .06, sy - .10, sy - .03, sy + .012], [.136, .152, .146, .136, .108, .064], [.096, .110, .106, .098, .082, .06], [0, 0, .002, .004, -.002, -.006], .02, 2.25)
    mn_ = lambda q: tube(q, [a - d * .035, a + d * .04, (a + e) / 2, e + V(0, 0, -.006), (e + w) / 2, w - d * .03], [.050, .058, .060, .060, .064, .05], 12)
    def veste(p):
        q = miroir(p); t = tr_(p); m = mn_(q); k = ss(-.01, .03, t - m); y = p[..., 1]; n = bruit(p, 7, 11); taille = np.exp(-((y - hem - .06) / .055) ** 2) * drape(y * 78 + np.sin(p[..., 0] * 13) * 1.2 + n * 1.4) * .006; aiss = np.exp(-((q[..., 0] - .10) / .045) ** 2 - ((y - sy + .12) / .08) ** 2) * drape((q[..., 0] * .8 + y) * 95 + n) * .006; return U(t, m, .028) + plis_bras(p, s, amp=.010) * k + (taille + aiss) * (1 - k)
    def pv(p, n, A):
        q = miroir(p); u = (q - V(*a)) @ d; kt = tr_(p) - mn_(q); c, r, z, b = tissu('#35303f', '#1b1723', .8)(p, n); c2 = tissu('#ddd3e6', '#a79bb8', .82)(p, n)[0]; S = ss(.0008, .0032, kt)[:, None]; c = c * (1 - S) + c2 * S; c = trait(c, kt - .002, w=.0032); Hh = b.copy() - .0015 * np.exp(-((kt - .002) / .003) ** 2)
        zip_ = np.abs(p[..., 0]) * (n[..., 2] > .2) + 9 * (n[..., 2] <= .2); dents = (np.sin(p[..., 1] * 900) > 0); c = bande(c, zip_, '#8f879c', .0065); c = mix(c, hexa('#d9d3e2') * np.ones_like(c), (dents & (zip_ < .0045)).astype(F)); c = trait(c, zip_ - .0085, w=.0014); Hh = Hh + .0012 * (zip_ < .0065)
        po = np.abs((q[..., 0] - .072) * .8 + (p[..., 1] - hem - .075) * .45); po = np.where((np.abs(p[..., 1] - hem - .075) < .034) & (n[..., 2] > .2), po, 9); c = trait(c, po, '#0f0c15', .003); Hh = Hh - .0015 * (po < .003); ep = np.abs(p[..., 1] - (sy - .055)); c = trait(c, np.where((q[..., 0] < .11) & (np.abs(n[..., 2]) > .25), ep, 9), w=.0012, f=.55); return c, r, z, Hh
    pcs.append(sculpte('veste', veste, (-.44, hem - .02, -.16), (.44, sy + .05, .16), .0046 / q, 4600, pv, ['bassin', 'colonne', 'torse', 'cou', 'epaule_G', 'bras_G', 'avant_G', 'epaule_D', 'bras_D', 'avant_D']))
    cote = lambda q, k: .0016 * np.cos(k)
    def bords(p):
        q = miroir(p); t = tronc(p, [hem - .038, hem - .03, hem + .012], [.146, .150, .146], [.104, .109, .106], None, .008, 2.25); an = np.arctan2(p[..., 2], p[..., 0]); t = t + .0014 * np.cos(an * 74); m = cap(q, w - d * .036, w - d * .002, .042, .0365); f = V(0, 0, 1); g = np.cross(d, f); r = q - V(*w); m = m + .0012 * np.cos(np.arctan2(r @ f, r @ g) * 26); return np.minimum(t, np.maximum(m, np.abs((q - V(*(w - d * .019))) @ d) - .021))
    pcs.append(sculpte('bords', bords, (-.36, hem - .06, -.13), (.36, sy - .1, .13), .0034 / q, 2200, tissu('#8d8499', '#554d63', .9), ['bassin', 'colonne', 'avant_G', 'main_G', 'avant_D', 'main_D']))
    # ── capuche claire rabattue, cordons
    def capuche(p):
        q = miroir(p); a = tore(p, (0, sy + .012, -.012), .073, .021, 1, (1.05, 1, 1.0)); a = np.where(p[..., 2] > .03, a + (p[..., 2] - .03) * .25, a); b = ell(p, (0, sy - .035, -.108), (.092, .07, .052)); b = moins(b, ell(p, (0, sy + .02, -.105), (.066, .055, .036)), .02); return U(a, b, .035) - .003 * np.clip(crete(p, 20, 21, 1), -.3, 1)
    pcs.append(sculpte('capuche', capuche, (-.13, sy - .13, -.19), (.13, sy + .06, .11), .0038 / q, 1700, tissu('#e8e1ef', '#9f93b1', .88), ['torse', 'cou']))
    def cordons(p): q = miroir(p); return np.minimum(tube(q, [(.034, sy + .004, .062), (.037, sy - .04, .088), (.034, sy - .10, .101)], [.0042, .004, .004], 8), cap(q, (.034, sy - .10, .101), (.034, sy - .118, .1015), .0055))
    pcs.append(sculpte('cordons', cordons, (-.06, sy - .14, .04), (.06, sy + .03, .13), .0022, 420, tissu('#cfc5da', '#8f84a0', .7), ['torse']))
    # ── broche en étoile de ninja
    cb = np.array([.066, sy - .075, .1]); etoile = []
    def broche(p):
        q = (p - V(*cb)) @ roty(-.32); r = np.hypot(q[..., 0], q[..., 1]); an = np.arctan2(q[..., 1], q[..., 0]) + .25 - r * 6; k = np.abs(((an / (math.pi / 2)) % 1) - .5) * 2; lim = .0135 + .034 * k ** 3.2; d = np.maximum((r - lim) * .55, np.abs(q[..., 2]) - .0045 * (1 - .55 * np.clip(r / .045, 0, 1))); return np.maximum(d, .0055 - r)
    pcs.append(sculpte('broche', broche, cb - .055, cb + .055, .0016, 900, lambda p, n, A: (np.tile(hexa('#d8dbe8'), (len(p), 1)), np.full(len(p), .28), np.full(len(p), .42), bruit(p, 200) * .0002), ['torse']))
    # ── pantalon ample
    k, an = P['jambe_G'], P['pied_G']
    def pant(p):
        q = miroir(p); t = tronc(p, [hy - .095, hy - .05, hy + .015, hy + .03], [.105, .113, .100, .096], [.082, .088, .078, .074], None, .02, 2.2); l = tube(q, [(s.ha * .98, hy - .03, 0), (s.ha * 1.03, (hy + k[1]) / 2, .004), (k[0] * 1.04, k[1], .008), (k[0] * 1.12, (k[1] + an[1]) / 2, -.004), (an[0] * 1.06, an[1] + .065, -.004)], [.085, .084, .082, .090, .074], 12); return entrejambe(U(t, l, .03) + plis_jambe(p, s, .013), p, s)
    def pp(p, n, A):
        q = miroir(p); c, r, z, b = tissu('#6b6572', '#3b3643', .9)(p, n); lat = np.abs(p[..., 2] + .002) + 9 * (n[..., 0] * np.sign(p[..., 0]) < .25); c = bande(c, lat, '#e4dcec', .0105); c = trait(c, lat - .0105, w=.0016); c = trait(c, lat - .0, '#8b8097', .0012, .6); fr = np.where((n[..., 2] > .2) & (p[..., 1] > hy - .06), np.abs(p[..., 0]), 9); c = trait(c, fr, w=.0014, f=.6); return c, r, z, b
    pcs.append(sculpte('pantalon', pant, (-.2, .06, -.14), (.2, hy + .04, .14), .0045 / q, 3400, pp, ['bassin', 'cuisse_G', 'jambe_G', 'pied_G', 'cuisse_D', 'jambe_D', 'pied_D']))
    def cheville(p): q = miroir(p); t = cap(q, (an[0], an[1] + .012, -.012), (an[0] * 1.03, an[1] + .062, -.008), .044, .052); t = np.maximum(t, np.abs(q[..., 1] - an[1] - .036) - .03); return t + .0013 * np.cos(np.arctan2(q[..., 2] + .01, q[..., 0] - an[0]) * 30)
    pcs.append(sculpte('chevilles', cheville, (-.15, an[1] - .02, -.09), (.15, an[1] + .09, .07), .0034, 900, tissu('#4b4553', '#2b2633', .9), ['jambe_G', 'pied_G', 'jambe_D', 'pied_D']))
    # ── baskets
    se, ti, la, x, L, hb, W = basket(s, gros=1.28); lo, hi = boite_pied(s, 1.28); os = ['pied_G', 'orteil_G']
    def pse(p, n, A): c = np.tile(hexa('#e6dff0'), (len(p), 1)); c = bande(c, np.abs(p[..., 1] - .017), '#2a2433', .0035); c = bande(c, p[..., 1], '#3a3344', .007); return c, np.full(len(p), .7), np.zeros(len(p)), bruit(p, 120) * .0004
    def pti(p, n, A):
        c, r, z, b = tissu('#2b2633', '#141019', .55)(p, n); c = bande(c, ell(p, (x, .03, L * .72), (.05, .05, .045)), '#efe9f5', 0); c = trait(c, ell(p, (x, .03, L * .72), (.05, .05, .045)), w=.002); g = np.abs(p[..., 1] - .062 + (p[..., 2]) * .28) + 9 * (np.abs(n[..., 0]) < .35) + 9 * (p[..., 2] > .055); c = bande(c, g, '#efe9f5', .008); c = trait(c, g - .008, w=.0014)
        for i in range(4): t = i / 3; o = np.linalg.norm(miroir(p) * 0 + p - V(0, 0, 0) - V(0, 0, 0), axis=-1) * 0 + np.minimum(*[np.linalg.norm(p - V(x + sgn * W * (.56 - .1 * t), hb * (.93 + .42 * t) - .008, L * (.44 - .3 * t)), axis=-1) for sgn in (1, -1)]); c = bande(c, o, '#e39a4e', .0065)
        return c, r, z, b
    for nm, f, tr, pe, st in (('semelle', se, 800, pse, .0034), ('tige', ti, 1500, pti, .0032), ('lacets', la, 700, tissu('#f1ecf6', '#b5aac3', .8), .002)): t = sculpte(nm, f, lo, hi, st, tr, pe, os); pcs += [t, en_miroir(t)]
    # ── cheveux
    pc = peint_cheveux('#241f2e', '#3d3550', '#100d16', '#7a6b98', .5); L_ = []; add = lambda m, o=None: L_.append((*m, o or ['tete']))
    calotte = sculpte('calotte', lambda p: np.maximum(crane(s, .05)(p), -(p[..., 1] - (s.ny + .50 * h) + np.maximum(p[..., 2], -.10 * h) * -.95)), (-.22, s.ny + .1 * h, -.24), (.22, s.H + .04, .22), .005, 900, lambda p, n, A: (np.tile(hexa('#15121c'), (len(p), 1)), np.full(len(p), .7), np.zeros(len(p)), None), ['tete']); pcs.append(calotte)
    M = lambda az, el, dd, lg, **k: add(pousse(s, az, el, dd, lg, n=k.pop('n', 12), c=10, r=1.07, **{**dict(hors=.06, ep=.26, creux=.35, profil=[.55, .95, 1, .9, .62, .3, .02]), **k}))
    # frange en grandes mèches qui se chevauchent et tombent entre les yeux
    for az, el, dd, lg in ((-6, 62, [(-.03, -.08, .13), (-.05, -.24, .055), (.03, -.25, -.02)], .19), (15, 64, [(.05, -.06, .12), (.06, -.22, .05), (-.02, -.17, -.01)], .18), (-28, 60, [(-.09, -.08, .11), (-.05, -.26, .04), (.03, -.27, -.02)], .20), (37, 60, [(.11, -.08, .09), (.05, -.26, .03), (-.02, -.25, -.01)], .20), (-50, 58, [(-.12, -.06, .06), (-.05, -.28, .02), (.03, -.30, .0)], .18), (58, 58, [(.12, -.06, .05), (.05, -.28, .02), (-.03, -.28, .0)], .18), (6, 80, [(.02, .02, .20), (.03, -.16, .13), (.05, -.24, .02)], .15)): M(az, el, dd, lg)
    for sg in (1, -1):
        for az, el, dd, lg in ((92, 44, [(.1, -.12, .0), (.05, -.28, .0), (-.01, -.3, .03)], .18), (112, 34, [(.1, -.14, -.06), (.07, -.28, -.05), (.04, -.26, -.02)], .19), (84, 66, [(.2, .0, .0), (.17, -.13, -.04), (.13, -.16, -.03)], .19)): M(sg * az, el, [(sg * a_, b_, c_) for a_, b_, c_ in dd], lg)
    # dessus : pics balayés vers l'arrière, comme sur le dessin
    for az, el, dd, lg in ((30, 82, [(.14, .10, -.02), (.2, .04, -.14), (.18, -.05, -.14)], .22), (-30, 82, [(-.12, .11, -.02), (-.17, .08, -.16), (-.14, -.02, -.18)], .22), (100, 70, [(.2, .08, -.08), (.26, .0, -.14), (.2, -.08, -.12)], .22), (-100, 70, [(-.2, .08, -.08), (-.24, .0, -.16), (-.16, -.1, -.14)], .22), (0, 90, [(.02, .14, -.08), (.05, .10, -.24), (.06, .0, -.26)], .23), (150, 60, [(.16, .08, -.18), (.2, .0, -.26), (.14, -.12, -.2)], .24), (-150, 60, [(-.15, .08, -.18), (-.18, .02, -.27), (-.1, -.12, -.22)], .24), (180, 66, [(0, .1, -.2), (.03, .03, -.3), (.03, -.1, -.26)], .25), (126, 44, [(.18, .0, -.14), (.18, -.12, -.2), (.08, -.22, -.14)], .22), (-126, 44, [(-.18, .0, -.14), (-.18, -.12, -.2), (-.08, -.22, -.14)], .22)): M(az, el, dd, lg, ep=.42, n=12, profil=[.6, 1, 1, .85, .6, .3, .02])
    # crinière du dos, longue et pointue
    for i, (x0, y0, bas, lg, cc, dx) in enumerate(((0, .70, -.80, .27, 0, .05), (.17, .62, -.62, .25, 1, .12), (-.17, .62, -.62, .25, 2, -.12), (.27, .50, -.42, .21, 1, .22), (-.27, .50, -.42, .21, 2, -.22), (.09, .48, -1.0, .24, 0, .02), (-.10, .46, -.92, .23, 0, -.06), (.20, .36, -.74, .20, 1, .10), (-.20, .36, -.74, .20, 2, -.10), (0, .30, -.84, .20, 0, .0))):
        b0 = np.array([x0 * h, s.ny + y0 * h, -.30 * h]); pts = [b0, b0 + np.array([x0 * .4, .02, -.18]) * h, b0 + np.array([x0 * .8 + dx * .3, bas * .25, -.36]) * h, b0 + np.array([x0 * .9 + dx * .8, bas * .62, -.38]) * h, b0 + np.array([x0 * .8 + dx * 1.7, bas, -.26 + .05 * (i % 3)]) * h]; add(meche(pts, lg * h, ep=.40, n=15, c=10, haut=(0, .5, -1), creux=.3, profil=[.5, .9, 1, .95, .8, .55, .28, .02]), ch[cc])
    ah = meche([ep0 - np.array([0, .02, 0]), ep0 + np.array([-.01, .07, .02]), ep0 + np.array([-.03, .14, .0]), ep0 + np.array([.015, .185, -.02]), ep0 + np.array([.08, .15, -.02])], .02, ep=.6, n=16, haut=(0, 0, 1), profil=[1, 1, .95, .9, .65, .05]); add(ah, ['ep_1'])
    pcs.append(assemble('cheveux', L_, pc, ['tete']))
    # ── casque clair dans les cheveux
    def casque(p): q = miroir(p); b = tore(p, (0, s.ny + .55 * h, -.02 * h), .47 * h, .017 * h, 2, (1, 1.02, 1)); b = np.maximum(b, s.ny + .5 * h - p[..., 1]); b = np.maximum(np.abs((p[..., 2] + .02 * h)) - .035 * h, np.maximum(np.abs(np.hypot(p[..., 0], (p[..., 1] - s.ny - .55 * h) / 1.02) - .47 * h) - .014 * h, s.ny + .5 * h - p[..., 1])) - .003; e = cap(q, (.40 * h, s.ny + .45 * h, -.02 * h), (.50 * h, s.ny + .45 * h, -.02 * h), .095 * h, .085 * h); e = np.maximum(e, np.abs(q[..., 0] - .45 * h) - .045 * h) - .002; return U(b, e, .008)
    pcs.append(sculpte('casque', casque, (-.21, s.ny + .28 * h, -.06), (.21, s.H + .045, .05), .0036, 1500, lambda p, n, A: (bande(np.tile(hexa('#e9e3f1'), (len(p), 1)), np.abs(np.abs(p[..., 0]) - .435 * h), '#4a4356', .012 * h), np.full(len(p), .38), np.zeros(len(p)), bruit(p, 90) * .0001), ['tete']))
    return s, pcs, dict(nom='Simon', visage=dict(trait='#17121f', oeil=dict(x=.168, y=.56, l=.102, h=.088, r=.076, t=.021, iris='#5b4f74', iris2='#8d7cae', lueur='#b49bff', monte=.10, cerne='#8f7ea6'), sourcil=dict(l=.092, e=.018, y=.026, col='#1d1827'), bouche=dict(y=.795, l=.062, t=.009), base=dict(h=.78, m=.45, asy=.6)), chaines=[[*c] for c in ch] + [['ep_1']])
