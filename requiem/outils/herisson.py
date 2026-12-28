"""Le démon hérisson, 4,5 m : montagne voûtée couverte de piquants à bouts d'os, cornes de rouille, longs bras à griffes, sourire immense aux dents soudées, yeux de braise."""
from renfort import *
ENCRE = '#08070d'; NOIR, NOIR2, PEAU, PEAU2, OS, OS2, ROUILLE, ROUILLE2, BRAISE, ACIER, ACIER2 = '#1b1826', '#2d283c', '#3f384f', '#5b5270', '#eadfc6', '#b09f80', '#9c3d1e', '#5d2010', '#ff5a14', '#8f97aa', '#555c70'
P2 = dict(plume=2.)
def piq(c): c.fond(NOIR); c.forme([(-180, 1.05), (180, 1.05), (180, .52)] + [(q, .52 + (.13 if i % 2 else -.03)) for i, q in enumerate(range(144, -181, -36))], OS, trait=6); c.forme([(40, .50), (110, .56), (150, .52), (150, 1.05), (40, 1.05)], OS2, trait=0); c.trait([(-40, .04), (-30, .46)], 9, NOIR2, (1, 1, .2)); c.trait([(90, .05), (84, .44)], 8, NOIR2, (1, 1, .2))
def fabrique():
    A = Atelier(H=4.50, tete=1.20, epaule=.66, hanche=.40, jambe=.345, bras=.90, avant=.86, main=.40, pied=.62, cou=.02); s, ny, hy, sy, d = A.s, A.ny, A.hy, A.sy, A.d; rg = np.random.default_rng(11)
    # ── tête large, projetée en avant : le visage se dessine dessus ──
    def pt(c): c.fond(NOIR); c.forme([(-70, .36), (-40, .24), (0, .30), (40, .24), (70, .36), (84, .60), (60, .88), (0, .97), (-60, .88), (-84, .60)], '#2a2536', trait=0)
    t = A.tete((.74, .60, .66), pt, menton=.04, dy=-.10, dz=.34, haut=-.04, face=(2.75, None, None), n=30, m=20, lueur=.16, brille=.0, **P2); Hc, R, tp = A.Hc, A.R, A.tp
    # museau : deux narines fendues
    # ── tronc en poire, voûté ──
    zc = lambda y: -.10 - .28 * math.sin(math.pi * min(1, max(0, (y - hy + .3) / (sy - hy + .9)))); tr = [V3(0, y, zc(y)) for y in (sy + .42, sy - .05, sy - .60, hy + .30, hy - .30)]
    def pb(c):
        c.fond(NOIR); c.forme([(-46, .12), (0, .06), (46, .12), (62, .40), (58, .74), (30, .96), (-30, .96), (-58, .74), (-62, .40)], PEAU, trait=6)
        for i in range(7): y = .24 + i * .105; k = 46 - abs(i - 3) * 5; c.trait([(-k, y - .02), (0, y + .02), (k, y - .02)], 7, ENCRE if i % 2 else PEAU2, (.05, 1, .05))
        [c.trait([(q, .2), (q + 4, .5), (q, .85)], 7, NOIR2, (.05, 1, .05)) for q in (-160, -130, -100, -76, 76, 100, 130, 160)]
        x = 18; c.trait([(x, .40), (x + 5, .52), (x - 3, .66)], 8, ROUILLE, (1, 1, 1)); [c.trait([(x - 7, y - .012), (x + 9, y + .012)], 6, OS2, (1, 1, 1)) for y in (.43, .49, .55, .61)]
    A.aj(tuyau('tronc', tr, [(0, .34, .30), (.14, .66, .52), (.34, .92, .74), (.60, 1.00, .82), (.84, .80, .68), (1, .46, .44)], pb, ['bassin', 'colonne', 'torse'], n=26, anneaux=15, net=.1, lisse_chemin=1, dur=.20, dens=.6, **P2))
    # ── piquants : tête, nuque, dos, épaules ──
    def pique(nom, o, v, l, r, att, courbe=.16, n=5): v = nz(V3(v)); cb = V3(0, -1, 0) * courbe * l; A.aj(tuyau(nom, [o - v * r * 1.2, o + v * l * .45 + cb * .22, o + v * l + cb], [(0, r, r), (.32, r * .90, r * .90), (.72, r * .50, r * .50), (1, .006, .006)], piq, att, n=n, anneaux=4, net=.4, lisse_chemin=1, dens=.6, feuille='piquant', dur=.12, plume=1.5))
    for j, (el, n_, l, r) in enumerate(((76, 3, 1.15, .150), (50, 5, 1.35, .165), (22, 6, 1.40, .165), (-6, 6, 1.15, .150))):
        for i in range(n_): az = lerp(-104, 104, (i + .5) / n_) + 180 + rg.uniform(-5, 5); q = tp(az, el, .93); u = nz((q - Hc) / R ** 2); pique('pt', q, u + V3(0, .16, -.38), l * rg.uniform(.82, 1.15), r, 'tete', .10)
    tC = spline(np.array(tr), 60); tab = np.array([(0, .34, .30), (.14, .66, .52), (.34, .92, .74), (.60, 1.00, .82), (.84, .80, .68), (1, .46, .44)]); Lc = 0
    for j, (tt, n_, l, r) in enumerate(((.12, 5, 1.55, .175), (.25, 6, 1.75, .190), (.39, 7, 1.70, .190), (.54, 7, 1.45, .175), (.69, 6, 1.20, .160), (.83, 5, .92, .140))):
        for i in range(n_):
            q = math.radians(lerp(-98, 98, (i + .5 * (1 + .0 * j)) / n_) + 180 + rg.uniform(-5, 5)); rx, rz = np.interp(tt, tab[:, 0], tab[:, 1]), np.interp(tt, tab[:, 0], tab[:, 2]); o = tC[int(tt * 59)] + V3(math.sin(q) * rx * .92, rg.uniform(-.05, .05), math.cos(q) * rz * .92); u = nz(V3(math.sin(q) / rx, 0, math.cos(q) / rz)); k = l * rg.uniform(.82, 1.18) * (1.12 - .35 * abs(math.sin(q)))
            if i in (n_ // 2, n_ // 2 - 1) and j in (1, 2, 3): lo = A.chaine(f'pq{j}{i}_', ('torse', 'torse', 'colonne')[j - 1], [o, o + u * k], 1, raide=150, amorti=7, max=.22, poids=.0); at = lo[0]
            else: at = ['torse', 'colonne', 'bassin']
            pique('pd', o, u + V3(0, .34 - .75 * tt, 0), k, r, at, .16)
    # ── cornes de taureau ──
    def pco(c): c.fond(ROUILLE); [c.ligne([(-180, y), (180, y)], 9, ROUILLE2) for y in np.arange(.10, .72, .075)]; c.degrade(.70, .92, OS, 0., 1.)
    for g in (1, -1): A.aj(corne('corne', [tp(58 * g, 46, .92), V3(g * .90, Hc[1] + .56, Hc[2] + .10), V3(g * 1.30, Hc[1] + .66, Hc[2] + .34), V3(g * 1.42, Hc[1] + .98, Hc[2] + .56), V3(g * 1.22, Hc[1] + 1.30, Hc[2] + .60)], [.200, .185, .150, .095, .003], pco, n=9, anneaux=15, brille=.6, **P2))
    # ── bras : épaules massives, avant-bras énormes, bracelets brisés ──
    a, b, w = A.P('bras_G'), A.P('avant_G'), A.P('main_G'); no = V3(math.sin(ANG), math.cos(ANG), 0)
    def pbr(c): c.fond(NOIR); c.degrade(.58, 1., PEAU, 0., 1.); [c.trait([(q, .12), (q + 10, .40), (q, .70)], 8, NOIR2, (.05, 1, .05)) for q in range(-160, 180, 50)]; [c.trait([(-50, y), (0, y + .02), (44, y)], 7, ENCRE, (.05, 1, .05)) for y in (.45, .50, .56)]
    A.duo(tuyau('bras_G', [a - d * .34 + V3(0, .02, -.10), a, b + no * .02, w + d * .04], [(0, .26, .26), (.14, .36, .38), (.34, .26, .28), (.52, .20, .21), (.60, .24, .25), (.80, .30, .31), (1, .19, .20)], pbr, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=14, anneaux=14, net=.1, dur=.09, dens=.6, **P2))
    for i, (t_, q, l, r) in enumerate(((.14, 0, 1.05, .140), (.32, .5, .80, .115), (.20, -.8, .85, .120), (.60, .1, .80, .115), (.72, -.6, .70, .105), (.76, .7, .66, .100))): o = lerp(a, w, t_) + no * .16 * math.cos(q) - V3(0, 0, 1) * .16 * math.sin(q); u = no * math.cos(q) - V3(0, 0, 1) * math.sin(q) - d * .35 + V3(0, 0, -.35); n0 = len(A.M); pique('pb', o, u, l, r, ['epaule_G', 'bras_G'] if t_ < .5 else 'avant_G', .08); A.M.append(reflet(A.M[-1]))
    A.duo(tuyau('bracelet_G', [w - d * .30, w - d * .10], [(0, .27, .28), (.2, .30, .31), (.8, .27, .28), (1, .24, .25)], lambda c: (c.fond(ACIER), c.ligne([(-180, .22), (180, .22)], 7, ACIER2), c.ligne([(-180, .78), (180, .78)], 7, ACIER2), *[c.forme(cercle(q, .5, 9, 10, .14), ACIER2) for q in range(-150, 180, 60)]), 'avant_G', n=14, anneaux=4, net=1, brille=.7, dens=.6, **P2))
    # maillons qui pendent
    for g, nb in ((1, 4), (-1, 2)):
        m_ = V3(g, 1, 1); o = (w - d * .20 - no * .26) * m_; Q = [o + V3(0, -.21 * i, 0) for i in range(nb + 1)]; l = A.chaine(f'ma{"GD"[g < 0]}_', 'avant_' + 'GD'[g < 0], Q, nb, raide=10, amorti=1.6, max=1.4, poids=1.8)
        for i in range(nb): c_ = (Q[i] + Q[i + 1]) / 2; X = V3(1, 0, 0) if i % 2 else V3(0, 0, 1); A.aj(tuyau('maillon', [c_ + X * math.sin(q) * .075 + V3(0, 1, 0) * math.cos(q) * .135 for q in np.linspace(0, 6.55, 10)], [(0, .028, .028), (1, .028, .028)], ACIER, l[i], n=5, anneaux=10, net=1, brille=.8, dens=.5, plume=1.6))
    A.duo(griffes(A, PEAU, OS, k=1.0, r=.066, doigts=((.32, 1.0), (0., 1.2), (-.32, 1.0)), g=1.0, brille=.6, plume=1.8, paume=1.15, n=7))
    # ── jambes courtes, pieds à trois griffes ──
    h, k, an = A.P('cuisse_G'), A.P('jambe_G'), A.P('pied_G'); m = tuyau('jambe_G', [h + V3(.02, .24, -.10), k + V3(.06, 0, .08), an + V3(.02, .06, 0)], [(0, .12, .14), (.07, .26, .28), (.18, .35, .37), (.38, .38, .40), (.64, .26, .28), (1, .22, .25)], lambda c: (c.fond(NOIR), c.degrade(.55, 1., PEAU, 0., 1.), *[c.trait([(q, .16), (q + 6, .32), (q, .50)], 8, NOIR2, (.05, 1, .05)) for q in (-60, 10, 70)], *[c.trait([(-46, y), (0, y + .03), (46, y)], 7, ENCRE, (.05, 1, .05)) for y in (.60, .70, .82)]), ['bassin', 'cuisse_G', 'jambe_G'], n=14, anneaux=9, net=.1, dur=.10, dens=.6, **P2); m.v[:, 0] = np.maximum(m.v[:, 0], .02); A.duo(m)
    A.duo(boule('pied_G', V3(an[0] + .04, .13, .16), (.27, .15, .40), PEAU, ['pied_G', 'orteil_G'], n=14, m=9, dur=.05, dens=.5, deforme=lambda q: np.stack([np.ones(len(q)), np.where(q[:, 1] < 0, .86, 1. - .3 * np.maximum(q[:, 2], 0)), np.ones(len(q))], 1), **P2))
    for i, x in enumerate((-.17, .0, .17)): o = V3(an[0] + .04 + x, .12, .46 - abs(x) * .4); A.duo(corne(f'gr{i}_G', [o, o + V3(x * .3, .05, .17), o + V3(x * .6, -.09, .33)], [.075, .056, .003], lambda c: (c.fond(OS), c.trait([(20, .1), (10, .9)], 6, OS2)), n=7, anneaux=6, os='orteil_G', plume=1.7, brille=.6, dens=.5))
    # ── queue annelée ──
    Q = [V3(0, hy - .02, -.60), V3(.10, hy - .46, -1.10), V3(.34, .52, -1.65), V3(.72, .44, -2.10), V3(1.05, .74, -2.36), V3(1.12, 1.16, -2.36)]; l = A.chaine('queue', 'bassin', Q, 6, raide=46, amorti=5, max=.5, poids=.1); A.aj(corde('queue', Q, [.30, .23, .17, .12, .08, .004], lambda c: (c.fond(NOIR), c.degrade(.5, 1., ROUILLE2, 0., 1.), *[c.ligne([(-180, y), (180, y)], 8, NOIR2) for y in np.arange(.06, .9, .07)]), ('chaine', ['bassin', *l]), n=10, anneaux=17, dens=.6, **P2)); fq = spline(np.array(Q), 60)
    for i, k_ in enumerate((10, 19, 28, 37, 46)): v = nz(fq[k_ + 1] - fq[k_ - 1]); pique('pq', fq[k_] + V3(0, .10 - .012 * i, 0), V3(0, 1, 0) + v * .5, .50 - .05 * i, .075 - .007 * i, ('chaine', ['bassin', *l]), .05)
    for i, (x, z) in enumerate(((.16, .10), (-.12, .14), (.02, -.20))): e = Q[-1]; pique('pq', e - V3(0, .14, 0), V3(x, .28, z), .46, .062, l[-1], .0)
    mq = [dict(f='poly', p=[(.5 + g * x, y) for x, y in ((.016, .520), (.052, .500), (.040, .560))], col=ENCRE, m=0) for g in (1, -1)] + [dict(f='ligne', p=[(.5 + g * x, y) for x, y in ((.060, .30), (.150, .215), (.270, .235))], col=ENCRE, l=.018, m=0) for g in (1, -1)]
    V_ = dict(trait=ENCRE, peau='#2a2536', oeil=dict(x=.190, y=.390, l=.150, h=.128, t=.018, blanc=BRAISE, iris='#ffd23a', pupille='#2a0a04', forme='fente', rx=.24, ry=.60, repos=.72, queue=-.34, iy=.02, inc=.22, pli=0, ombre=0), base=dict(c=1.9, w=1.9, o=.80, dent=2), marques=mq, bouche=dict(y=.700, l=.250, t=.020, crocs=.0, fond='#cbb48a', langue='#cbb48a', dents='#f6edd6'))
    return A.fin('Le démon hérisson', V_, ENCRE, '#6d6784')
