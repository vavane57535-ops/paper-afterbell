"""Mobilier du voyage au ski (chapitre 3) : partagé par montagne.py, grotte.py et chalet.py."""
from mobilier import *
NEIGE, NEIGE2, RONDIN, ROC = '#e4e8f6', '#c9cfe6', '#6d5348', '#77738a'
SEG = {1: 'bc', 2: 'abged', 3: 'abgcd'}
def chiffre(F, c, n, h, col='#f4f1ff', ax='z', sg=1):
    """Grand chiffre peint au pochoir (sept barres)."""
    w, e = h * .5, h * .13; B = dict(a=(0, h / 2, w, e), g=(0, 0, w, e), d=(0, -h / 2, w, e), b=(w / 2, h / 4, e, h / 2), c=(w / 2, -h / 4, e, h / 2), f=(-w / 2, h / 4, e, h / 2), e=(-w / 2, -h / 4, e, h / 2))
    for s in SEG[n]: x, y, l, k = B[s]; F.boite((c[0] + x * sg, c[1] + y, c[2]) if ax == 'z' else (c[0], c[1] + y, c[2] - x * sg), (l, k, .012) if ax == 'z' else (.012, k, l), 'uni', col, .002)
def roc_mail(r, graine=0, n=18, neige=1., col=ROC):
    """Rocher unique pour m.mail : (sommets, triangles, couleurs)."""
    g = np.random.default_rng(graine); F = Forme(); F.boule((0, 0, 0), r, n, 'roche', col, bruit=.26, graine=graine); q = F.fini(); v = q['v'] + g.normal(0, .012 * np.max(r), q['v'].shape) * 0; k = np.clip((q['n'][:, 1] - .45) * 4, 0, 1)[:, None] * neige; c = np.array(coul(col), float) * (.82 + .3 * np.clip(q['n'][:, 1:2], 0, 1)); return v, q['f'], c * (1 - k) + np.array(coul(NEIGE), float) * k
# ── la route ──
@meuble('propre', portee=130.)
def bus(num=1, col='#b9842f', lum=1, ouvert=1):
    F = Forme(); c2 = nuance(col, .62)
    F.boite((0, 1.12, 0), (2.5, 1.5, 9.9), 'metal_peint', col, .11, decoupe=3.4); F.boite((0, .5, 0), (2.36, .3, 9.4), 'metal', '#3a3646', .03); F.boite((0, 1.3, 0), (2.53, .2, 9.7), 'metal_peint', c2, .02, decoupe=3.4); F.boite((0, 2.28, 0), (2.36, .92, 9.6), 'plastique', '#1b1a28', .04); F.boite((0, 2.86, 0), (2.5, .3, 9.86), 'metal_peint', col, .12, decoupe=3.4)
    F.boule((0, 2.98, .1), (1.22, .26, 4.9), 15, 'neige', NEIGE, bruit=.07, graine=num); F.boule((.3, 3.04, -2.4), (.8, .3, 1.5), 12, 'neige', NEIGE, bruit=.16, graine=num + 4)
    for i in range(7):
        z = -4.15 + i * 1.28
        for sg in (-1, 1):
            if sg > 0 and i == 6: continue
            on = lum and (i * 3 + num * 5 + (sg > 0)) % 5 not in (1,); F.boite((sg * 1.19, 2.27, z), (.02, .76, 1.08), 'uni' if on else 'glace', ('#ffcf86', '#ffbd6a', '#ffd89c')[(i + num) % 3] if on else '#26304a', .01, lueur=.62 if on else 0); F.boite((sg * 1.215, 2.27, z + .62), (.05, .94, .1), 'metal_peint', col, .01)
            on and [F.boule((sg * 1.205, 2.02 + .05 * k, z + dz), (.012, .15, .13), 7, 'uni', '#3a2a3a', lueur=.05) for k, dz in enumerate(((-.24, .2) if (i + num) % 2 else (.05,)))]
            F.boule((sg * 1.22, 1.9, z), (.04, .06, .5), 6, 'neige', NEIGE, bruit=.2, graine=i)
    # face avant
    F.boite((0, 2.24, 4.86), (2.2, 1.02, .06), 'glace', '#22304e' if not lum else '#6a5a56', .03, (-5, 0, 0), lueur=.0 if not lum else .18); [F.tube([(x, 1.78, 4.96), (x + .5, 2.2, 4.94)], .012, 6, 'metal', SOMBRE) for x in (-.7, .2)]; F.boite((0, 2.86, 4.92), (1.7, .24, .05), 'uni', '#2a2536', .01); chiffre(F, (0, 1.36, 4.965), num, .44); chiffre(F, (1.262, 1.42, 1.4), num, .56, ax='x', sg=1); chiffre(F, (-1.262, 1.42, 1.4), num, .56, ax='x', sg=-1); chiffre(F, (0, 1.4, -4.965), num, .5, sg=-1)
    for sg in (-1, 1):
        F.cyl((sg * .92, .92, 4.9), (sg * .92, .92, 4.99), .17, n=16, mat='uni', col='#fff0c4' if lum else '#5a5468', lueur=.95 if lum else 0); F.cyl((sg * .58, .92, 4.9), (sg * .58, .92, 4.98), .11, n=14, mat='uni', col='#ffb25a' if lum else '#5a4a48', lueur=.7 if lum else 0); F.boite((sg * 1.05, 1.5, -4.95), (.16, .42, .05), 'uni', '#c2303e', .02, lueur=.5 if lum else 0); F.tube([(sg * 1.2, 2.7, 4.7), (sg * 1.5, 2.66, 5.02), (sg * 1.52, 2.4, 5.04)], .022, 7, 'metal', SOMBRE); F.boite((sg * 1.52, 2.16, 5.04), (.2, .44, .07), 'plastique', SOMBRE, .03)
        for z in (3., -2.7, -3.9): F.cyl((sg * .86, .36, z), (sg * 1.2, .36, z), .46, n=13, mat='plastique', col='#1c1924', biseau=.05); F.cyl((sg * 1.18, .4, z), (sg * 1.235, .4, z), .24, n=9, mat='metal', col='#8f8a9e'); F.boule((sg * 1.06, .05, z), (.34, .09, .62), 7, 'plastique', '#1c1924', bruit=.2, graine=int(abs(z) * 7)); [F.tube([(sg * (1.2 + .1 * k), .0, z + d), (sg * (1.28 + .22 * k), .22, z + d * 1.5), (sg * (1.24 + .1 * k), .5 + .1 * k, z + d * .6)], [.05, .035, .006], 5, 'encre', '#171222') for k, d in enumerate((-.3, .24))]
        F.boite((sg * 1.255, .92, -.6), (.02, .6, 1.7), 'metal_peint', nuance(col, .92), .006); F.boite((sg * 1.255, .92, -2.35 + .0), (.02, .0001 + .55, .02), 'metal', SOMBRE, .001)
    F.boite((0, .5, 5.), (2.4, .28, .16), 'plastique', '#2a2636', .04); F.boite((0, .95, 4.95), (.7, .3, .04), 'plastique', '#2a2636', .01)
    # porte avant droite, entrouverte sur la lumière
    F.boite((1.235, 1.58, 3.9), (.03, 2.2, 1.05), 'uni', '#ffc474' if ouvert and lum else '#26304a', .01, lueur=.8 if ouvert and lum else 0); [F.boite((1.27, 1.58, 3.9 + s * .56), (.07, 2.3, .07), 'metal', '#8f8a9e', .01) for s in (-1, 1)]
    if ouvert: F.boite((1.5, 1.55, 3.32), (.5, 2.1, .05), 'metal_peint', col, .02, (0, 14, 0)); F.boite((1.52, 1.95, 3.355), (.34, .9, .02), 'glace', '#8fa0c0', .01, (0, 14, 0)); F.boite((1.5, .3, 3.9), (.5, .1, .9), 'metal', '#4a4658', .02)
    else: F.boite((1.26, 1.58, 3.9), (.04, 2.1, .95), 'metal_peint', col, .02); F.boite((1.285, 1.95, 3.9), (.012, .9, .7), 'glace', '#26304a', .01)
    F.solide((0, 1.62, 0), (2.5, 2.7, 9.9)); return F
@meuble('propre', portee=120.)
def glissiere(l=4.): F = Forme(); [F.boite((x, .36, -.08), (.1, .76, .1), 'metal', '#6d6a80', .01) for x in (-l / 2 + .4, l / 2 - .4)]; F.prisme([(0, .42), (.05, .48), (.01, .56), (.05, .64), (0, .72), (-.03, .72), (-.03, .42)][::-1], l, 'metal', '#a3a0b6', 'x') if False else [F.boite((0, y, z), (l, .1, .04), 'metal', '#a3a0b6', .012, (a, 0, 0)) for y, z, a in ((.48, .0, 20), (.57, -.02, 0), (.66, .0, -20))]; F.boule((0, .74, -.03), (l * .5, .07, .09), 10, 'neige', NEIGE, bruit=.2, graine=2); F.solide((0, .5, 0), (l, 1., .2)); return F
@meuble('propre', portee=100.)
def panneau_route(img='danger', inc=6):
    F = Forme()
    with F.la((0, 0, 0), (0, 0, inc)): F.cyl((0, 0, 0), (0, 2.3, 0), .035, n=8, mat='metal', col='#8f8a9e'); F.boite((0, 1.95, .045), (.74, .74, .02), 'metal_peint', '#d9d5e6', .01); F.panneau_image((0, 1.95, .058), .7, .7, img); F.boule((0, 2.33, .03), (.4, .08, .1), 9, 'neige', NEIGE, bruit=.2)
    F.solide((0, 1., 0), (.14, 2., .14)); return F
@meuble('propre', portee=130.)
def tunnel():
    F = Forme(); n = 13; an = np.linspace(0, math.pi, n); R1, R2 = 4.3, 5.4
    for i in range(n - 1):
        a, b = an[i] + .02, an[i + 1] - .02; q = [(math.cos(a) * R1, 1.4 + math.sin(a) * R1), (math.cos(a) * R2, 1.4 + math.sin(a) * R2), (math.cos(b) * R2, 1.4 + math.sin(b) * R2), (math.cos(b) * R1, 1.4 + math.sin(b) * R1)]
        with F.la((0, 0, -.5)): F.prisme(q, 1.2 + .1 * (i % 2), 'pierre', nuance('#7f7a90', .9 + .2 * ((i * 7) % 5) / 5), 'z')
    [F.boite((s * 4.85, .7, .05), (1.2, 1.5, 1.3), 'pierre', '#6f6a80', .05) for s in (-1, 1)]; F.boite((0, 3., -3.), (9.6, 7.4, .2), 'uni', '#07060d', .01); F.boule((-1., -.2, -.6), (4.6, 2.7, 2.6), 20, 'neige', NEIGE2, bruit=.16, graine=5); F.boule((2.6, -.2, .3), (2.6, 1.6, 2.2), 14, 'neige', NEIGE, bruit=.2, graine=9); F.boule((0, 7.1, .2), (4.4, .6, 1.2), 14, 'neige', NEIGE, bruit=.15, graine=3); [F.boule((x, y, z), (.5 + .2 * i % .4, .4, .45), 9, 'roche', ROC, bruit=.3, graine=i) for i, (x, y, z) in enumerate(((-2.2, 1.6, 1.4), (1.2, .5, 2.2), (3.6, .9, 1.9), (-3.4, .3, 2.)))]
    F.solide((0, 2.5, -.8), (12., 8., 2.4)); F.solide((0, .8, 1.), (9., 2.4, 1.6)); return F
@meuble('propre', portee=60.)
def bonhomme(triste=1):
    F = Forme(); [F.boule((x, y, 0), r, 14, 'neige', NEIGE, bruit=.05, graine=i) for i, (x, y, r) in enumerate(((0, .36, .44), (.02, .92, .32), (.0, 1.34, .23)))]; F.cyl((0, 1.34, .2), (.03, 1.31, .46), .035, .006, 8, 'uni', '#e0813a'); [F.boule((x, 1.41, .2), .026, 8, 'uni', SOMBRE) for x in (-.08, .09)]; F.tube([(-.1, 1.23 if triste else 1.27, .19), (0, 1.25, .215), (.1, 1.23 if triste else 1.27, .19)], .009, 5, 'uni', SOMBRE); [F.boule((.02, y, .3), .024, 7, 'uni', SOMBRE) for y in (.84, .96, 1.06)]; [F.tube([(s * .28, .98, 0), (s * .55, 1.14, .04), (s * .74, 1.36 - .2 * (s > 0), .02)], [.02, .014, .006], 6, 'ecorce', '#4a3636') for s in (-1, 1)]; F.tour((0, 1.52, 0), [(.26, 0), (.26, .03), (.17, .04), (.16, .24), (0, .25)], 14, 'tissu', '#3a3452'); F.tour((0, 1.555, 0), [(.175, 0), (.172, .05)], 14, 'tissu', '#b03a4c'); F.solide((0, .7, 0), (.8, 1.4, .8)); return F
# ── la forêt ──
@meuble(None, portee=140.)
def sapin_loin(h=7., graine=0, col='#2c3d48'):
    F = Forme(); g = np.random.default_rng(graine)
    for i in range(4): y = h * (.12 + .21 * i); R = h * .2 * (1 - i * .2); q = [(math.cos(a) * R * g.uniform(.85, 1.1), y - R * .2, math.sin(a) * R) for a in np.linspace(0, 6.283, 8)[:-1]]; V = [(0, y + h * .3, 0)] + q; F.mail(V, [(0, 1 + (j + 1) % 7, 1 + j) for j in range(7)], 'feuille', np.array([[214, 220, 238.]] + [np.array(coul(col), float) * (1.7 if j % 3 == 0 else 1.) for j in range(7)]), lisse=False)
    return F
@meuble('propre', portee=130.)
def sapin_neige(h=6.4, graine=0, col='#2f434c'):
    """Sapin chargé de neige : couronnes d'aiguilles et manteaux blancs."""
    F = Forme(); g = np.random.default_rng(graine + 40); F.cyl((0, -.2, 0), (0, h * .86 + 1.4, 0), .036 * h, .012 * h, 7, 'ecorce', '#4d3d42'); F.boule((0, .1, 0), (.1 * h, .16, .1 * h), 9, 'neige', NEIGE, bruit=.12, graine=graine); F.solide((0, .9, 0), (.3 + h * .02, 2., .3 + h * .02)); n = int(3 + h * .5); m = 8
    for i in range(n):
        t = i / (n - 1); y = h * (.17 + .68 * t) + 1.4; R = h * .245 * (1 - t) ** .85 + .17; a0 = g.uniform(0, 6); hc = h * .175 * (1 - t * .12); k = g.uniform(.85, 1.12, 2 * m); A_ = [a0 + j * math.pi / m for j in range(2 * m)]; E_ = [1. if j % 2 == 0 else .72 for j in range(2 * m)]; M_ = 2 * m
        q = [(math.cos(a) * R * e * w, y - R * (.34 if e == 1. else .16), math.sin(a) * R * e * w) for a, e, w in zip(A_, E_, k)]; V = [(0, y + hc, 0)] + q + [(x * .3, y + R * .02, z * .3) for x, _, z in q]; ca = np.array(coul(col), float) * g.uniform(.85, 1.15)
        F.mail(V, [(0, 1 + (j + 1) % M_, 1 + j) for j in range(M_)] + [t_ for j in range(M_) for t_ in ((1 + j, 1 + (j + 1) % M_, 1 + M_ + (j + 1) % M_), (1 + j, 1 + M_ + (j + 1) % M_, 1 + M_ + j))], 'feuille', np.array([ca] + [ca * (.75 if j % 2 else 1.1) for j in range(M_)] + [ca * .45] * M_), lisse=False, souple=int(8 + 30 * t))
        q2 = [(x * (.8 if j % 2 == 0 else .92) * w, yy + (y + hc - yy) * (.24 if j % 2 == 0 else .1) + .045, z * (.8 if j % 2 == 0 else .92) * w) for j, ((x, yy, z), w) in enumerate(zip(q, g.uniform(.9, 1.06, M_)))]; F.mail([(0, y + hc + .07, 0)] + q2, [(0, 1 + (j + 1) % M_, 1 + j) for j in range(M_)], 'neige', np.array([[232, 236, 248.]] + [[206, 214, 238.] if j % 2 else [228, 232, 247.] for j in range(M_)]), souple=int(8 + 30 * t))
    return F
@meuble('propre', portee=90.)
def mort(h=5., graine=0):
    """Arbre mort léger, neige sur les branches."""
    F = Forme(); g = np.random.default_rng(graine); F.solide((0, .9, 0), (.36, 1.8, .36)); P_ = [np.array([0, -.1, 0.])]; d = np.array([0, 1., 0])
    for _ in range(5): d = d + g.normal(0, .13, 3); d /= np.linalg.norm(d); P_.append(P_[-1] + d * h * .16)
    F.tube(P_, np.linspace(.035 * h, .016 * h, 6), 8, 'ecorce', '#5d5566')
    for i in (2, 3, 3, 4, 4, 5, 5):
        d = np.array([g.normal(0, 1), g.uniform(.3, .9), g.normal(0, 1)]); d /= np.linalg.norm(d); L = h * g.uniform(.2, .34); a = P_[i]; b = a + d * L * .5; c = b + (d + g.normal(0, .3, 3) + [0, .2, 0]) * L * .5; F.tube([a, b, c], [.016 * h, .01 * h, .003 * h], 6, 'ecorce', '#5d5566', souple=[0, 12, 30]); F.tube([a + [0, .02 * h, 0], b + [0, .012 * h, 0]], [.014 * h, .008 * h], 5, 'neige', NEIGE)
        for _ in range(2): e = d + g.normal(0, .7, 3); e /= np.linalg.norm(e); F.tube([b, b + e * L * .4], [.007 * h, .002 * h], 4, 'ecorce', '#5d5566', souple=[12, 34])
    return F
@meuble('propre', portee=90.)
def tronc(l=4.6, ray=.42, graine=0):
    F = Forme(); g = np.random.default_rng(graine); F.tube([(-l / 2 + l * t, ray * .86 + .05 * math.sin(t * 5), .06 * math.sin(t * 4)) for t in np.linspace(0, 1, 6)], np.linspace(ray, ray * .74, 6), 11, 'ecorce', RONDIN); F.cyl((-l / 2 - .01, ray * .86, 0), (-l / 2 + .02, ray * .86, 0), ray * .86, n=11, mat='bois', col='#b0927c'); [F.tube([(x, ray, z * .5), (x + .2, ray + .5, z), (x + .1, ray + .9, z * 1.3)], [.06, .04, .012], 6, 'ecorce', RONDIN) for x, z in ((-l * .1, .3), (l * .24, -.32))]; F.boule((.1, ray * 1.66, 0), (l * .46, .15, ray * .72), 14, 'neige', NEIGE, bruit=.18, graine=graine); F.solide((0, ray, 0), (l, ray * 2.1, ray * 1.8)); return F
@meuble('propre', portee=90.)
def muret(l=3., h=1.25, graine=0):
    F = Forme(); g = np.random.default_rng(graine); y = 0
    while y < h - .1:
        e = g.uniform(.2, .3); x = -l / 2 + g.uniform(0, .12)
        while x < l / 2 - .1: w = min(g.uniform(.34, .62), l / 2 - x + .06); F.boite((x + w / 2, y + e / 2 - .1, g.uniform(-.03, .03)), (w - .03, e - .02, .5 + g.uniform(-.06, .06)), 'pierre', nuance('#7f7a90', g.uniform(.8, 1.15)), .035, (0, g.uniform(-4, 4), g.uniform(-3, 3))); x += w
        y += e
    F.boule((0, h - .06, 0), (l * .5, .13, .3), 12, 'neige', NEIGE, bruit=.2, graine=graine); F.solide((0, h / 2, 0), (l, h + .1, .56)); return F
@meuble(None, portee=70.)
def congere(l=3., h=.5, graine=0): F = Forme(); F.boule((0, -.06, 0), (l * .5, h, l * .32), 15, 'neige', NEIGE, bruit=.14, graine=graine); return F
@meuble(None, False, portee=34.)
def empreintes(n=4, col='#9aa3c4', t=1.):
    """n pas dans la neige, vers +Z."""
    F = Forme()
    for i in range(n): x = (.11 if i % 2 else -.11) * t; F.tour((x, .012, (i - n / 2) * .52 * t), [(0, 0), (.07 * t, .001), (.1 * t, .004)][::-1], 7, 'neige', col)
    return F
@meuble('propre', portee=110.)
def passerelle(l=10., w=1.8, col='#7c786f'):
    F = Forme(); n = int(l / .34); g = np.random.default_rng(3); [F.boite((0, -.05 + g.uniform(-.012, .012), -l / 2 + (i + .5) * l / n), (w, .07, l / n - .03), 'bois', nuance('#7d675c', g.uniform(.8, 1.15)), .008, (0, g.uniform(-2, 2), 0), bois=0) for i in range(n)]; [F.boite((s * (w / 2 - .12), -.17, 0), (.16, .16, l), 'metal', '#5f5b70', .01) for s in (-1, 1)]
    for s in (-1, 1): [F.cyl((s * w / 2, -.1, z), (s * w / 2, 1.05, z), .035, n=8, mat='metal', col='#6d6a80') for z in np.linspace(-l / 2 + .1, l / 2 - .1, 5)]; [F.tube([(s * w / 2, y - .06 * math.sin(t * math.pi * 4) ** 2, -l / 2 + l * t) for t in np.linspace(0, 1, 17)], .018, 6, 'metal', '#8f8a9e') for y in (.55, 1.02)]; F.boule((s * (w / 2 - .2), 0, .6), (.24, .08, l * .42), 10, 'neige', NEIGE, bruit=.25, graine=4 + s); F.solide((s * w / 2, .5, 0), (.08, 1.1, l))
    F.solide((0, -.09, 0), (w, .18, l)); return F
@meuble('propre', portee=110.)
def pont_tronc(l=10.): F = Forme(); [F.tube([(x + .05 * math.sin(t * 5 + k), -.36 + .03 * math.sin(t * 7), -l / 2 + l * t) for t in np.linspace(0, 1, 7)], np.linspace(.42, .36, 7), 11, 'ecorce', nuance(RONDIN, .9 + .1 * k)) for k, x in enumerate((-.66, .02, .68))]; [F.tube([(-1.1, -.02, z), (0, .07, z), (1.1, -.02, z)], .035, 6, 'tissu', '#a08a6a') for z in (-l * .4, 0, l * .4)]; F.boule((-.1, -.04, .3), (.86, .09, l * .44), 14, 'neige', NEIGE, bruit=.12, graine=2); F.solide((0, -.25, 0), (2.1, .5, l)); return F
@meuble('propre', portee=110.)
def cabane(l=6., p=5., h=2.5):
    """Cabane de rondins ouverte devant (+Z), âtre au fond."""
    F = Forme(); r = .15; n = int(h / (r * 1.8))
    for i in range(n):
        y = r + i * r * 1.8; c = nuance(RONDIN, .82 + .3 * ((i * 5) % 4) / 4); F.cyl((-l / 2 - .3, y, -p / 2), (l / 2 + .3, y, -p / 2), r, n=8, mat='ecorce', col=c); [F.cyl((s * l / 2, y, -p / 2 - .3), (s * l / 2, y, p / 2 + .3), r, n=8, mat='ecorce', col=c) for s in (-1, 1)]
        for a, b in (((-l / 2 - .3), -.85), (.85, l / 2 + .3)): F.cyl((a, y, p / 2), (b, y, p / 2), r, n=8, mat='ecorce', col=c)
    [F.boite((x, h / 2, p / 2), (.16, h, .36), 'bois', BOIS2, .02, bois=1) for x in (-.85, .85)]; F.boite((0, h - .02, p / 2), (2., .2, .4), 'bois', BOIS2, .02, bois=0); F.boite((0, .03, 0), (l - .2, .06, p - .2), 'bois', '#6b5650', .005, decoupe=1.4, bois=0); a = 27
    for s in (-1, 1):
        with F.la((0, h + p * .28, 0), (s * a, 0, 0)): F.boite((0, 0, s * p * .33), (l + 1.2, .1, p * .76), 'bois', BOIS2, .01, bois=0, decoupe=1.8); F.boule((0, .26, s * p * .34), (l * .56, .2, p * .37), 16, 'neige', NEIGE, bruit=.08, graine=3 + s)
    for s in (-1, 1): F.prisme([(-p / 2, h - .1), (p / 2, h - .1), (0, h + p * .27)], .12, 'bois', BOIS2, 'x') if s < 0 and False else None
    for s in (-1, 1): [F.boite((s * l / 2, h + .1 + i * .3, 0), (.14, .3, p * (1 - i * .24)), 'bois', nuance(BOIS2, .9 + .1 * (i % 2)), .01, bois=2) for i in range(4)]
    F.solide((0, h / 2, -p / 2), (l + .6, h, .34)); [F.solide((s * l / 2, h / 2, 0), (.34, h, p + .4)) for s in (-1, 1)]; [F.solide((s * (l / 4 + .5), h / 2, p / 2), (l / 2 - .8, h, .34)) for s in (-1, 1)]; F.solide((0, h + .75, 0), (l + 1, .3, p + .8)); return F
@meuble('propre', portee=130.)
def gare(l=8., p=6.):
    """Gare basse du télésiège abandonné : quai couvert, cabine de commande, grande poulie."""
    F = Forme(); F.boite((0, .06, 0), (l, .28, p), 'beton', '#8a869a', .03, decoupe=2.); [F.boite((x, 1.9, z), (.22, 3.5, .22), 'metal_peint', '#6a4a52', .02) for x in (-l / 2 + .3, l / 2 - .3) for z in (-p / 2 + .3, p / 2 - .3)]
    with F.la((0, 3.75, 0), (6, 0, 0)): F.boite((0, 0, 0), (l + 1., .09, p + 1.2), 'metal_peint', '#7a5560', .01, decoupe=1.5); [F.boite((x, .07, 0), (.06, .06, p + 1.2), 'metal_peint', '#6a4a52', .01) for x in np.arange(-l / 2, l / 2 + .1, .8)]; F.boule((-.4, .32, -.2), (l * .5, .28, p * .5), 16, 'neige', NEIGE, bruit=.09, graine=6)
    # cabine
    with F.la((-l / 2 + 1.35, .2, -.4)):
        F.boite((0, 1.2, -1.1), (2.3, 2.4, .1), 'bois', '#5d6a74', .01, bois=0, decoupe=1.); F.boite((-1.1, 1.2, 0), (.1, 2.4, 2.2), 'bois', '#5d6a74', .01, bois=2, decoupe=1.); F.boite((0, .5, 1.05), (2.3, 1., .1), 'bois', '#5d6a74', .01, bois=0); F.boite((0, 2.25, 1.05), (2.3, .3, .1), 'bois', '#5d6a74', .01, bois=0); F.boite((0, 1.55, 1.05), (2.1, 1.1, .02), 'glace', '#8fa6c8', .004); F.boite((1.1, 1.2, -.75), (.1, 2.4, .7), 'bois', '#5d6a74', .01, bois=2); F.boite((0, 2.45, 0), (2.5, .1, 2.4), 'metal', '#5f5b70', .01); F.boite((-.2, .85, .75), (1.5, .08, .5), 'metal_peint', '#4a5a5e', .01); [F.cyl((-.7 + i * .25, .89, .75), (-.7 + i * .25, .93, .75), .045, n=9, mat='plastique', col=c) for i, c in enumerate(('#c2303e', '#d8a83a', '#4a8a5a', '#3a3648'))]; F.panneau_image((.2, 1.5, -1.04), .9, .66, 'plan'); F.solide((0, 1.2, -1.1), (2.3, 2.4, .14)); F.solide((-1.1, 1.2, 0), (.14, 2.4, 2.2)); F.solide((0, 1.2, 1.05), (2.3, 2.4, .14))
    # poulie et machinerie
    F.cyl((1.7, .2, -1.), (1.7, 3.3, -1.), .16, n=12, mat='metal', col='#5f5b70'); F.tour((1.7, 2.75, -1.), [(1.42, 0), (1.55, .05), (1.46, .11), (1.55, .17), (1.42, .22)], 26, 'metal_peint', '#b0503e'); [F.boite((1.7 + math.cos(a) * .72, 2.86, -1. + math.sin(a) * .72), (1.44, .08, .1), 'metal_peint', '#b0503e', .01, (0, -math.degrees(a), 0)) for a in np.arange(0, 6.2, 1.0472)]; F.boite((1.7, .75, -1.), (1.1, 1.1, .9), 'metal_peint', '#5a6a6e', .04); F.boite((1.7, 1.34, -1.), (.7, .12, .6), 'metal', SOMBRE, .02)
    F.panneau_image((l / 2 - .45, 2.2, p / 2 - .18), .5, .5, 'interdit'); F.solide((0, .06, 0), (l, .28, p)); [F.solide((x, 1.9, z), (.24, 3.6, .24)) for x in (-l / 2 + .3, l / 2 - .3) for z in (-p / 2 + .3, p / 2 - .3)]; F.solide((1.7, 1., -1.), (1.1, 1.9, .9)); [F.boule((x, .2, z), (.9, .4, .5), 9, 'neige', NEIGE, bruit=.2, graine=i) for i, (x, z) in enumerate(((3.2, 2.6), (-3., 2.9), (3.4, -2.8)))]; return F
@meuble('propre', portee=150.)
def pylone(h=9., w=3.6): F = Forme(); F.cyl((0, -.6, 0), (0, h, 0), .3, .2, 12, 'metal_peint', '#6f8088'); F.boite((0, h, 0), (w, .26, .3), 'metal_peint', '#6f8088', .03); [(F.boite((s * w / 2, h - .3, 0), (.12, .5, 1.5), 'metal_peint', '#5a666e', .02), [F.cyl((s * w / 2 - .1, h - .55, z), (s * w / 2 + .1, h - .55, z), .15, n=10, mat='metal', col='#3f3b4c') for z in (-.55, 0, .55)]) for s in (-1, 1)]; [F.boite((.31, y, 0), (.05, .04, .4), 'metal', '#8f8a9e', .005) for y in np.arange(.6, h - .4, .42)]; F.boule((0, h + .16, 0), (w * .45, .1, .2), 9, 'neige', NEIGE, bruit=.2); F.boule((0, 0, 0), (.9, .3, .9), 10, 'neige', NEIGE, bruit=.2, graine=3); F.solide((0, 1.4, 0), (.6, 3.4, .6)); return F
@meuble(None, portee=120.)
def siege(h=2.7, casse=0):
    """Siège de télésiège ; origine au câble (casse : posé au sol)."""
    F = Forme(); y = -h if not casse else .28; F.tube([(0, 0 if not casse else y + 2.2, -.1), (0, y + 1.3, -.34), (0, y + .5, -.34)], .035, 8, 'metal', '#8f8a9e'); F.boite((0, y, .05), (1.5, .07, .5), 'bois', '#8a4a44', .015, bois=0); [F.boite((0, y + .28 + i * .22, -.24 - i * .03), (1.5, .15, .04), 'bois', '#8a4a44', .012, (-8, 0, 0), bois=0) for i in range(2)]; [F.tube([(s * .72, y, .28), (s * .74, y + .34, .3), (s * .74, y + .36, -.26)], .022, 7, 'metal', '#8f8a9e') for s in (-1, 1)]; F.boule((.1, y + .08, .05), (.6, .1, .24), 9, 'neige', NEIGE, bruit=.2); return F
@meuble('propre', portee=70.)
def tas_bois(l=1.8, graine=0): F = Forme(); g = np.random.default_rng(graine); [F.cyl((-l / 2 + g.uniform(-.06, .06), .13 + j * .22, (i - (3 - j) / 2) * .25), (l / 2 + g.uniform(-.06, .06), .13 + j * .22, (i - (3 - j) / 2) * .25), .12, n=8, mat='ecorce', col=nuance(RONDIN, g.uniform(.8, 1.2))) for j in range(3) for i in range(4 - j)]; F.boule((0, .74, 0), (l * .46, .09, .3), 10, 'neige', NEIGE, bruit=.2); F.solide((0, .36, 0), (l, .8, 1.)); return F
@meuble('propre', portee=90.)
def foyer(): F = Forme(); [F.boule((math.cos(a) * .5, .07, math.sin(a) * .5), (.15, .13, .12), 8, 'roche', '#5d586c', bruit=.25, graine=int(a * 9)) for a in np.arange(0, 6.2, .62)]; [F.cyl((math.cos(a) * .38, .05, math.sin(a) * .38), (-math.cos(a) * .06, .36, -math.sin(a) * .06), .055, n=7, mat='ecorce', col='#3a2b30') for a in (0, 1.3, 2.5, 3.8, 5.)]; F.tour((0, .015, 0), [(.44, 0), (.3, .02), (0, .03)], 14, 'encre', '#1f1a28'); F.solide((0, .15, 0), (.8, .3, .8)); return F
@meuble('propre', portee=60.)
def tente(col='#7a4a3e'): F = Forme(); F.mail([(-1.3, 0, -1.1), (1.3, 0, -1.1), (1.3, 0, 1.1), (-1.3, 0, 1.1), (-1.2, 1.5, 0), (1.2, 1.5, 0)], [(3, 2, 5), (3, 5, 4), (1, 0, 4), (1, 4, 5)] + [(2, 3, 5), (5, 3, 4), (0, 1, 4), (4, 1, 5)], 'tissu', col, lisse=False); [F.tube([(x, 0, -1.2), (x * .93, 1.62, .05)], .03, 6, 'bois', RONDIN) for x in (-1.3, 1.3)]; F.boite((0, .06, 0), (2.2, .1, 1.5), 'tissu', '#4f5a7a', .04); F.solide((0, .7, -.9), (2.6, 1.2, .3)); return F
@meuble('propre', portee=140.)
def chalet_dehors():
    F = Forme(); l, p, h = 7., 5.4, 2.7; [F.boite((0, .2 + i * .34, 0), (l + .06 * (i % 2), .32, p + .06 * (i % 2)), 'bois', nuance('#6a4a40', .9 + .12 * (i % 3)), .05, bois=0) for i in range(8)]; F.prisme([(-p / 2, h), (p / 2, h), (0, h + 2.1)], l, 'bois', '#5a4038', 'x') if False else [F.boite((0, h + .15 + i * .34, 0), (l - .1, .34, p * (1 - i * .165)), 'bois', nuance('#5a4038', 1 + .1 * (i % 2)), .02, bois=0) for i in range(6)]
    for s in (-1, 1):
        with F.la((0, h + 2.15, 0), (s * 38, 0, 0)): F.boite((0, 0, s * 2.1), (l + 1.4, .14, 4.4), 'bois', '#40303a', .02, bois=0); F.boule((0, .32, s * 2.1), (l * .6, .26, 2.2), 16, 'neige', NEIGE, bruit=.07, graine=2 + s)
    F.boite((1.6, 1.6, p / 2 + .06), (1.3, 1.1, .06), 'uni', '#ffb45a', .01, lueur=.95); [F.boite((1.6 + x, 1.6, p / 2 + .1), (.07, 1.2, .05), 'bois', '#3a2a30', .01) for x in (-.65, 0, .65)]; [F.boite((1.6, 1.6 + y, p / 2 + .1), (1.4, .07, .05), 'bois', '#3a2a30', .01) for y in (-.55, 0, .55)]; F.boite((-1.5, 1.1, p / 2 + .06), (1.05, 2.1, .1), 'bois', '#3f2e34', .02, bois=1); F.boite((2.2, h + 1.9, -.6), (.8, 2.4, .8), 'pierre', '#6a6478', .04); F.solide((0, 2., 0), (l, 4., p)); return F
# ── grotte et objets du jeu ──
@meuble('propre', portee=70.)
def stalagmite(h=1.8, ray=.45, graine=0, col='#6f6a86'): F = Forme(); g = np.random.default_rng(graine); [F.tour((x, -.1, z), [(ray * k, 0), (ray * k * .72, h * k * .25), (ray * k * .4, h * k * .6), (0, h * k)], 9, 'roche', nuance(col, g.uniform(.85, 1.15))) for x, z, k in ((0, 0, 1), (ray * 1.3, ray * .4, .55), (-ray * .9, ray * .9, .42))]; F.solide((0, h * .35, 0), (ray * 1.9, h * .8, ray * 1.7)); return F
@meuble(None, portee=70.)
def stalactite(h=1.6, ray=.35, graine=0, col='#6f6a86', mat='roche'): F = Forme(); g = np.random.default_rng(graine); [F.tour((x, -h * k, z), [(0, 0), (ray * k * .34, h * k * .4), (ray * k * .7, h * k * .8), (ray * k * 1.1, h * k + .15)], 8, mat, nuance(col, g.uniform(.85, 1.15))) for x, z, k in ((0, 0, 1), (ray * 1.4, ray * .3, .6), (-ray, ray, .45))]; return F
@meuble('propre', portee=80.)
def cristaux(t=1., col='#7fd0e6', graine=0, lu=.5): F = Forme(); g = np.random.default_rng(graine); [F.cyl((x * t, -.1, z * t), (x * t + math.sin(a) * L * t * .5, L * t, z * t + math.cos(a) * L * t * .5), .1 * t * k, .03 * t * k, 6, 'glace', nuance(col, g.uniform(.8, 1.15)), lueur=lu) for x, z, a, L, k in ((0, 0, .3, 1., 1.2), (.2, .1, 1.6, .7, 1.), (-.18, .12, 4.4, .75, 1.), (.05, -.2, 3.2, .55, .9), (-.1, -.12, 5.4, .42, .7))]; F.solide((0, .4 * t, 0), (.6 * t, .8 * t, .6 * t)); return F
@meuble(None, False, portee=60.)
def flammes(t=1.):
    F = Forme(); [F.boule((x * t, (.2 + q * .42) * t, z * t), (.12 * t, (q * .62 + .1) * t, .12 * t), 9, 'uni', c, lueur=1., souple=20) for x, z, q, c in ((0, 0, .62, '#ffe08a'), (.13, .05, .42, '#ffab3e'), (-.12, .07, .46, '#ff9230'), (.02, -.13, .38, '#ff7a2a'), (.2, -.08, .24, '#ff6a24'), (-.2, -.05, .26, '#ff6a24'))]; return F
@meuble(None, portee=40.)
def branches(): F = Forme(); [F.tube([(-.42, .06 + .07 * i, z), (0, .08 + .07 * i, z + .03), (.44, .05 + .07 * i, z - .02)], [.045, .04, .03], 7, 'ecorce', nuance(RONDIN, .9 + .1 * i)) for i, z in ((0, -.1), (0, .02), (0, .13), (1, -.04), (1, .08))]; F.tube([(-.05, .0, -.18), (-.04, .22, 0), (-.05, .0, .2)], .012, 5, 'tissu', '#c9a86a'); return F
@meuble(None, portee=34.)
def mors(ouvert=1):
    """Piège à mâchoires."""
    F = Forme(); a0 = 8 if ouvert else 74; F.tour((0, .015, 0), [(.12, 0), (.12, .015), (0, .02)], 10, 'metal', '#6d6a80'); F.boite((0, .02, 0), (.92, .025, .07), 'metal', '#4a4658', .004); [F.boite((s * .42, .035, 0), (.1, .05, .16), 'metal', '#5f5b70', .01) for s in (-1, 1)]
    for s in (-1, 1):
        with F.la((0, .04, 0), (-s * a0, 0, 0)): P_ = [(math.cos(t) * .38, 0, s * math.sin(t) * .34) for t in np.linspace(0, math.pi, 11)]; F.tube(P_, .018, 6, 'metal', '#7a768e'); [F.cyl(P_[i], (P_[i][0] * .97, .085, P_[i][2] * .97), .016, .002, 5, 'metal', '#a9a4b8') for i in range(1, 10)]
    F.tube([(.46, .02, 0), (.6, .02, .1), (.74, .01, .02), (.9, .0, .1)], .014, 5, 'metal', '#5f5b70'); return F
@meuble(None, False, portee=40.)
def lapin(col='#eef2ff'):
    """Lapin de nuage de Miss Cloud."""
    F = Forme(); lu = .28; [F.boule(c, r, 11, 'uni', nuance(col, k), lueur=lu, bruit=.09, graine=i, souple=8) for i, (c, r, k) in enumerate((((0, .2, -.06), (.17, .17, .23), 1.), ((0, .36, .16), (.12, .115, .13), 1.), ((.07, .12, -.18), (.09, .09, .13), .94), ((-.07, .12, -.18), (.09, .09, .13), .94), ((0, .22, -.29), (.075, .075, .07), 1.), ((.06, .07, .12), (.05, .06, .08), .95), ((-.06, .07, .12), (.05, .06, .08), .95), ((.05, .57, .12), (.035, .16, .045), 1.), ((-.05, .57, .1), (.035, .16, .045), 1.)))]; [F.boule((s * .062, .385, .265), .016, 7, 'uni', '#2a2a4a') for s in (-1, 1)]; F.boule((0, .345, .29), .014, 6, 'uni', '#e9a0b8'); return F
@meuble(None, portee=40.)
def couverture(col='#a8484e'): F = Forme(); [coussin(F, (0, .05 + i * .075, 0), (.52, .09, .38), 'tissu', nuance(col, 1 - .08 * (i % 2)), .3, 4) for i in range(3)]; F.boite((0, .13, 0), (.07, .25, .39), 'tissu', '#e6d9c2', .01); return F
@meuble(None, portee=40.)
def conserve(): F = Forme(); [(F.cyl((x, y, z), (x, y + .13, z), .05, n=12, mat='papier', col=c), F.cyl((x, y + .13, z), (x, y + .138, z), .052, n=12, mat='metal', col='#c9c6d8')) for x, y, z, c in ((-.06, 0, 0, '#c8553d'), (.06, 0, .02, '#4a8a6a'), (0, .14, .01, '#d8a83a'))]; return F
@meuble(None, portee=40.)
def bouteille(): F = Forme(); [(F.tour((x, 0, z), [(.045, 0), (.047, .2), (.02, .25), (.018, .28)], 10, 'glace', '#9ad0ea'), F.cyl((x, .28, z), (x, .3, z), .02, n=8, mat='plastique', col='#3a6ab0'), F.cyl((x, .08, z), (x, .16, z), .0475, n=10, mat='papier', col='#e6ecf6')) for x, z in ((-.06, 0), (.05, .03), (0, -.07))]; return F
@meuble('propre', portee=80.)
def sac_geant(col='#5a6a52'): F = Forme(); F.boule((0, .8, 0), (.95, .86, .8), 18, 'tissu', col, bruit=.1, graine=3); F.boule((.1, 1.62, 0), (.34, .24, .3), 11, 'tissu', nuance(col, .85), bruit=.15); F.tour((.1, 1.44, 0), [(.3, 0), (.32, .05), (.3, .1)], 12, 'tissu', '#c9a86a'); [coussin(F, (x, y, z), (.5, .16, .3), 'tissu', c, .3, 3, (0, a, 20)) for x, y, z, c, a in ((.55, 1.35, .2, '#a8484e', 30), (-.5, 1.42, .1, '#4f6a9a', -20))]; F.solide((0, .7, 0), (1.5, 1.5, 1.3)); return F
@meuble(None, portee=40.)
def hachette(): F = Forme(); F.cyl((0, 0, 0), (0, .62, 0), .018, n=8, mat='bois', col='#9a7a5a'); F.prisme([(-.03, .5), (.16, .46), (.18, .56), (.17, .64), (-.03, .6)], .03, 'metal', '#a9a4b8', 'z'); return F
@meuble(None, portee=70.)
def pioche(): F = Forme(); F.cyl((0, 0, 0), (0, 2.2, 0), .045, n=9, mat='bois', col='#5a4540'); F.tube([(-.75, 1.86, 0), (-.4, 2.06, 0), (0, 2.12, 0), (.4, 2.06, 0), (.75, 1.86, 0)], [.012, .05, .085, .05, .012], 8, 'metal', '#5f5b70'); F.boite((0, 2.1, 0), (.2, .2, .16), 'metal', '#4a4658', .02); return F
@meuble(None, portee=60.)
def cerf(col='#8d6549'):
    """Cerf couché, trois longues griffures d'encre sur le flanc."""
    F = Forme(); cl = nuance(col, 1.35); F.boule((0, .27, 0), (.25, .25, .52), 16, 'uni', col, bruit=.05, graine=1); F.boule((0, .3, .34), (.22, .24, .26), 12, 'uni', col, bruit=.05, graine=2); F.boule((0, .2, -.02), (.2, .17, .44), 12, 'uni', cl); F.tube([(0, .34, .46), (.05, .46, .68), (.1, .36, .86)], [.15, .11, .09], 9, 'uni', col); F.boule((.13, .29, .98), (.085, .09, .16), 11, 'uni', col); F.boule((.15, .25, 1.12), (.055, .055, .07), 9, 'uni', '#3a2a28')
    for s in (-1, 1): F.boule((.13 + s * .1, .38, .9), (.07, .03, .04), 7, 'uni', cl); F.tube([(.12 + s * .05, .37, .92), (.12 + s * .2, .62, .86), (.12 + s * .28, .86, .98)], [.022, .018, .008], 6, 'uni', '#d8c6a4'); [F.tube([(.12 + s * x, y, z), (.12 + s * (x + .1), y + .14, z + .1)], [.014, .006], 5, 'uni', '#d8c6a4') for x, y, z in ((.13, .5, .89), (.21, .66, .88))]
    for x, z, a, b in ((.12, .4, .5, .16), (-.1, .36, .44, .3), (.1, -.36, .46, -.2), (-.12, -.4, .4, -.4)): F.tube([(x, .16, z), (x + .34, .1, z + b * .6), (x + a + .14, .035, z + b)], [.06, .038, .022], 7, 'uni', nuance(col, .85)); F.boule((x + a + .16, .03, z + b), (.045, .03, .03), 6, 'uni', '#2c2226')
    F.boule((0, .34, -.54), (.05, .1, .06), 7, 'uni', '#efe6d8'); [F.tube([(.13, .47, -.16 + i * .1), (.23, .36, -.12 + i * .1), (.255, .23, -.05 + i * .1)], [.006, .017, .005], 5, 'uni', '#120d16') for i in range(3)]; return F
@meuble(None, portee=40.)
def bonnet(col='#6e50a8'): F = Forme(); F.tour((0, 0, 0), [(.135, 0), (.14, .06), (.13, .065), (.12, .12), (.06, .19), (0, .2)], 14, 'tissu', col); F.tour((0, 0, 0), [(.146, 0), (.15, .03), (.146, .062)], 14, 'tissu', '#e9e2d2'); F.boule((0, .22, 0), .045, 9, 'tissu', '#e9e2d2', bruit=.2); return F
@meuble('propre', portee=70.)
def tertre():
    """Une petite tombe sans nom, au pied d'un arbre."""
    F = Forme(); F.boule((0, 0, 0), (.45, .24, .85), 14, 'neige', NEIGE, bruit=.08, graine=2); [F.boule((math.cos(a) * .5, .05, math.sin(a) * .92), (.12, .09, .11), 8, 'roche', '#6d6878', bruit=.25, graine=int(a * 7)) for a in np.arange(0, 6.2, .52)]; F.cyl((0, .1, -.7), (0, .86, -.72), .025, n=7, mat='ecorce', col=RONDIN); F.cyl((-.22, .6, -.7), (.22, .62, -.71), .02, n=7, mat='ecorce', col=RONDIN); F.solide((0, .1, 0), (.8, .3, 1.6)); return F
@meuble(None, portee=40.)
def porte_voix(): F = Forme(); F.tour((0, 0, 0), [(.03, 0), (.035, .06), (.05, .14), (.13, .3), (.125, .3)], 14, 'plastique', '#d9534a'); F.boite((0, .06, .05), (.03, .1, .05), 'plastique', SOMBRE, .008); return F
@meuble(None, portee=34.)
def grenade(): F = Forme(); F.cyl((0, 0, 0), (0, .13, 0), .03, n=12, mat='metal_peint', col='#4a5a4a'); F.cyl((0, .04, 0), (0, .07, 0), .031, n=12, mat='uni', col='#e6e2f0'); F.cyl((0, .13, 0), (0, .16, 0), .018, n=8, mat='metal', col='#c9ccd6'); return F
@meuble(None, portee=60.)
def aiguille(h=1.3): F = Forme(); F.tour((0, 0, 0), [(0, 0), (.1, h * .4), (.17, h * .8), (.24, h)], 8, 'glace', '#a9d4ee'); return F
@meuble('propre', portee=60.)
def os_foyer(graine=0): F = Forme(); g = np.random.default_rng(graine); [F.cyl((x, .05, z), (x + math.cos(a) * .4, .07, z + math.sin(a) * .4), .028, n=6, mat='pierre', col='#c9c2b6') for x, z, a in zip(g.uniform(-.6, .6, 7), g.uniform(-.6, .6, 7), g.uniform(0, 6, 7))]; [F.tube([(x, .1, z), (x + .1, .35, z + .1), (x + .4 * s, .62, z + .05), (x + .3 * s, .9, z)], [.03, .025, .018, .006], 6, 'pierre', '#b3a894') for x, z, s in ((.2, .2, 1), (.1, .3, -1))]; return F
