"""Les Abysses. Deux lieux : `abysses` (domaine de Yiero : îlots, ossements, arène, œil géant) et `abysses_vide` (Royaume du vide : salle du trône, route en spirale)."""
import sys; from mobilier import *
ROC, ROC2, SUIE, OS, OS2, ENC, BRAISE = '#5b5672', '#837c9c', '#2a2538', '#d9cfbe', '#a99d90', '#0e0a16', '#ff4632'
pi = math.pi
AR, OE = (0., 3., 18.), (0., 15., 57.); COLS = [1.07 + i * pi / 3 for i in range(6)]; AIG = ((-11.5, 32.), (11.5, 32.), (0., 35.))
CHAUSSEE = [(-8.4, 3.5, -15.6, 0), (-7.4, 3.45, -10.7, 12), (-5.2, 3.35, -6.4, 32), (-1.9, 3.2, -3.4, 60)][:4]
PONTS = [((4.5, 1.88, -60.1), 45.7, 15.)]
def onde2(x, z, g=0.): return (np.sin(x * .83 + g) * np.cos(z * .71 - g * 1.3) + .5 * np.sin(x * 1.9 + z * 1.3 + g * 2.1) + .3 * np.sin(z * 3.1 - x * 2.3 + g)) / 1.6
def grand(m, v, f, mat, col, lisse=True, solide=True, zone=None):
    F = Forme(); F.mail(v, f, mat, col, lisse); g = F.fini(); g['solide'] = solide; g['z'] = m._zone(g['v'].mean(0)) if zone is None else zone; m.decors[len(m.decors)] = g
def grille_tri(a, b, ferme=True, k0=0, inv=False):
    T = []; n = b if ferme else b - 1
    for i in range(a - 1):
        for j in range(n): p, q, r, s = i * b + j, (i + 1) * b + j, (i + 1) * b + (j + 1) % b, i * b + (j + 1) % b; T += [(p, q, r), (p, r, s)] if not inv else [(p, r, q), (p, s, r)]
    return np.array(T) + k0
def contour(R, g, ns, dent=1.): a = np.linspace(0, 2 * pi, ns, endpoint=False); return a, R * (1 + dent * (.09 * np.sin(3 * a + g) + .06 * np.sin(5 * a + g * 2.3) + .035 * np.sin(11 * a + g * 1.7) + .02 * np.sin(23 * a + g)))
def ile(m, cx, y, cz, R, g, prof=8., relief=.16, pas=.5, plat=0., c1=ROC2, c2=ROC, mat='roche', solide=True, dent=1., bandes=0, zone=None):
    """Îlot suspendu : dessus vallonné et praticable, dessous déchiqueté."""
    ns = max(14, int(2 * pi * R / pas / 1.05)); a, Rm = contour(R, g, ns, dent); nr = max(3, int(R / pas)); V, C = [], []; A, B = np.array(coul(c1), float), np.array(coul(c2), float); rg = np.random.default_rng(int(g * 97) + 5)
    for i in range(nr + 1):
        f = max(i, .02) / nr; r = f * Rm; x, z = cx + np.cos(a) * r, cz - np.sin(a) * r; h = onde2(x, z, g) * relief * np.clip((r - plat) / 1.6, 0, 1) - .22 * f ** 9; V.append(np.stack([x, y + h, z], 1)); t = np.clip(.5 + .5 * onde2(x * 1.7, z * 1.7, g + 3) - .35 * f ** 4, 0, 1)
        if bandes: t = t * .75 + .25 * (np.sin(r * bandes) > -.2)
        C.append(B + (A - B) * t[:, None])
    grand(m, np.concatenate(V), grille_tri(nr + 1, ns), mat, np.concatenate(C), True, solide, zone)
    nb = min(9, max(4, int(prof / 1.5))); n2 = max(10, int(ns / 3.2)); a2, R2 = contour(R, g, n2, dent); V, C = [], []; D = np.array(coul(ENC), float)
    for i in range(nb + 1):
        t = i / nb; r = R2 * (1 - t) ** .62 * (1 + (rg.uniform(-.16, .12, n2) if 0 < i < nb else 0)) + (.18 if i == 1 else 0); yy = y - .2 - prof * t ** 1.25 + (rg.uniform(-.6, .5, n2) * min(1., prof / 7) if 0 < i < nb else 0); r = np.maximum(r, .05); V.append(np.stack([cx + np.cos(a2) * r, np.broadcast_to(yy, r.shape), cz - np.sin(a2) * r], 1)); C.append(np.tile(B * (1 - t) * .75 + D * t, (n2, 1)))
    grand(m, np.concatenate(V), grille_tri(nb + 1, n2), 'roche', np.concatenate(C), False, False, zone)
# ── ossements ──
def osselet(F, a, b, r, col): a, b = np.asarray(a, float), np.asarray(b, float); F.tube([a, a + (b - a) * .22, b - (b - a) * .22, b], [r * 1.7, r * .75, r * .75, r * 1.7], 5, 'faience', col)
def os_(F, a, b, r=.05, col=OS, n=7):
    a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a) / max(np.linalg.norm(b - a), 1e-6); F.tube([a, a + (b - a) * .15, (a + b) / 2, b - (b - a) * .15, b], [r * 1.35, r * .8, r * .62, r * .8, r * 1.35], n, 'faience', col); w = np.cross(d, [0, 1, 0]) if abs(d[1]) < .9 else np.array([1., 0, 0]); w = w / max(np.linalg.norm(w), 1e-6) * r * .75; [F.boule(c + s * w, r * 1.12, max(5, n - 1), 'faience', col) for c in (a, b) for s in (-1, 1)]
def crane(F, c, t=.14, r=None, col=OS, n=12, machoire=1):
    """Crâne stylisé, regard vers +Z."""
    with F.la(c, r, t):
        F.boule((0, .62, -.1), (.74, .72, .86), n + 4, 'faience', col); F.boule((0, .12, .34), (.46, .34, .42), n, 'faience', col); [F.boule((s * .3, .5, .64), (.21, .24, .16), 9, 'uni', ENC) for s in (-1, 1)]; F.boule((0, .2, .76), (.08, .13, .08), 6, 'uni', ENC); [F.boite((x, -.12, .62 - abs(x) * .4), (.1, .2, .09), 'faience', nuance(col, .95), .02) for x in np.linspace(-.27, .27, 5)]
        if machoire: F.tube([(-.42, .0, .1), (-.36, -.34, .42), (0, -.42, .66), (.36, -.34, .42), (.42, .0, .1)], [.09, .1, .12, .1, .09], 6, 'faience', nuance(col, .93)); [F.boite((x, -.29, .66 - abs(x) * .5), (.09, .15, .08), 'faience', nuance(col, .9), .02) for x in np.linspace(-.24, .24, 4)]
def cotes(F, z0, z1, n, r, h, col=OS, ep=.16, ouv=.35, graine=0):
    """Cage thoracique couchée le long de z, ouverte vers le sol."""
    g = np.random.default_rng(graine); F.tube([(0, h + r * .1 + .25 * math.sin(z * .6), z) for z in np.linspace(z0 - .8, z1 + .8, 12)], ep * 1.5, 8, 'faience', col); [F.boite((0, h + r * .1 + .25 * math.sin(z * .6) + .2, z), (.3, .6, .24), 'faience', nuance(col, .95), .06) for z in np.linspace(z0 - .5, z1 + .5, n * 2)]
    for i, z in enumerate(np.linspace(z0, z1, n)):
        k = 1 - .25 * abs(2 * i / max(1, n - 1) - 1)
        for s in (-1, 1):
            c = g.random() < .12; A = np.linspace(.05, pi * (1 - ouv * .5) * (.55 if c else 1), 11); F.tube([(s * math.sin(a) * r * k, h + r * .1 - (1 - math.cos(a)) * h * .5 * k, z + .5 * math.sin(a)) for a in A], [ep * (1.1 - .75 * i_ / 10) for i_ in range(11)], 7, 'faience', nuance(col, g.uniform(.88, 1.04)))
@meuble(None)
def tas_os(graine=0, n=14, etale=1.):
    F = Forme(); g = np.random.default_rng(graine); F.boule((0, -.06, 0), (.72 * etale, .3, .72 * etale), 9, 'faience', nuance(OS, .5), bruit=.3, graine=graine)
    for i in range(n): a, r = g.uniform(0, 6.28), math.sqrt(g.random()) * .85 * etale; h = max(.05, .4 * (1 - r / etale) * g.uniform(.5, 1.)); b = g.uniform(0, 3.14); L = g.uniform(.18, .34); osselet(F, (math.cos(a) * r - math.cos(b) * L, h, math.sin(a) * r - math.sin(b) * L), (math.cos(a) * r + math.cos(b) * L, h + g.uniform(-.1, .18), math.sin(a) * r + math.sin(b) * L), g.uniform(.024, .036), nuance(OS, g.uniform(.72, 1.02)))
    for i in range(2):
        a = g.uniform(0, 6.28); c = nuance(OS, g.uniform(.85, 1.02))
        with F.la((math.cos(a) * .4 * etale, .2 + .16 * i, math.sin(a) * .4 * etale), (g.uniform(-25, 25), g.uniform(0, 360), g.uniform(-30, 30)), .14): F.boule((0, .62, -.1), (.74, .72, .86), 9, 'faience', c); F.boite((0, .06, .42), (.72, .5, .6), 'faience', c, .12); [F.boule((s_ * .3, .5, .66), (.21, .24, .14), 6, 'uni', ENC) for s_ in (-1, 1)]
    return F
def squel(F, col=OS, pose=0):
    p = pose; os = lambda a, b, r=.026: os_(F, a, b, r, col, 6); F.tube([(0, .92, 0), (0, 1.1, -.03), (0, 1.3, -.04), (0, 1.5, 0)], .032, 6, 'faience', col); [F.boule((0, y, -.03), (.05, .025, .05), 6, 'faience', col) for y in np.linspace(.95, 1.48, 8)]; crane(F, (0, 1.58, .02), .125, (12 if p else 0, 0, 14 if p else 4), col, 9)
    for i, y in enumerate((1.4, 1.32, 1.24, 1.16)):
        for s in (-1, 1): F.tube([(math.sin(a) * .15 * s * (1 - i * .06), y - .05 * math.sin(a), -.03 + (1 - math.cos(a)) * .07) for a in np.linspace(0, 2.7, 7)], .012, 5, 'faience', col)
    F.boule((0, .92, 0), (.14, .08, .08), 8, 'faience', col); q = ((-.16, 1.44, 0), (.16, 1.44, 0))
    if p: os(q[0], (-.42, 1.62, .1)); os((-.42, 1.62, .1), (-.5, 1.9, .3), .02); os(q[1], (.4, 1.3, -.14)); os((.4, 1.3, -.14), (.62, 1.5, -.02), .02); os((-.08, .9, 0), (-.2, .52, .22), .034); os((-.2, .52, .22), (-.24, .16, -.04)); os((.08, .9, 0), (.26, .6, -.2), .034); os((.26, .6, -.2), (.3, .34, -.5))
    else: os(q[0], (-.24, 1.14, .06)); os((-.24, 1.14, .06), (-.2, .86, .18), .02); os(q[1], (.24, 1.14, .06)); os((.24, 1.14, .06), (.2, .86, .18), .02); [(os((s * .08, .9, 0), (s * .1, .48, .04), .034), os((s * .1, .48, .04), (s * .1, .05, 0))) for s in (-1, 1)]
    return F
@meuble(None)
def squelette(pose=1): return squel(Forme(), OS, pose)
@meuble('propre')
def main_os(h=5., graine=0):
    """Main d'os géante qui sort du sol, doigts recourbés."""
    F = Forme(); g = np.random.default_rng(graine); k = h / 5; F.solide((0, 1.2 * k, 0), (1.5 * k, 2.6 * k, .8 * k)); [os_(F, (x * k, -.4, 0), (x * .6 * k, 1.6 * k, .1), .3 * k, OS, 6) for x in (-.4, .4)]; F.boule((0, 1.9 * k, .05), (.95 * k, .5 * k, .42 * k), 9, 'faience', OS2, bruit=.12, graine=graine)
    for i, x in enumerate((-1.05, -.55, 0, .5, .95)):
        l = (2., 2.7, 3., 2.7, 1.9)[i] * k; P = [np.array([x * .75 * k, 2. * k, 0])]; an = g.uniform(-.1, .1) + x * .22
        for j in range(3): c = .22 + j * .42; d = np.array([math.sin(an), math.cos(c), math.sin(c)]); P.append(P[-1] + d / np.linalg.norm(d) * l * (.44, .32, .24)[j])
        [os_(F, P[j], P[j + 1], (.17 - .035 * j) * k, OS, 5) for j in range(3)]; F.tube([P[3], P[3] + (0, -.1 * k, .22 * k), P[3] + (0, -.4 * k, .34 * k)], [.13 * k, .09 * k, .01], 5, 'uni', ENC)
    return F
# ── yeux ──
def amande(l, h, n=22): t = np.linspace(0, 2 * pi, n, endpoint=False); return [(math.cos(a) * l * (1 + .06 * math.cos(3 * a)), math.sin(a) * h * abs(math.sin(a)) ** .35) for a in t]
@meuble(None, ombre=False)
def oeil(iris=BRAISE):
    """Œil du vide : 1 m de large, regarde vers +Z ; le script l'ouvre en l'étirant en hauteur."""
    F = Forme()
    for k, z, c, lu in ((1.12, 0., ENC, 0), (1., .012, '#4a0d14', .5)):
        with F.la((0, 0, z)): F.prisme([(x * k, y * k) for x, y in amande(.5, .26)], .01, 'uni', c, 'z', lueur=lu)
    for r, z, c, lu in ((.215, .03, iris, .95), (.15, .036, mel(iris, '#ffffff', .45), 1.)): F.cyl((0, 0, z - .02), (0, 0, z), r, n=20, mat='uni', col=c, lueur=lu)
    with F.la((0, 0, .038)): F.prisme(amande(.035, .19, 14), .008, 'uni', ENC, 'z')
    return F
@meuble(None)
def oeil_geant():
    """Globe de 14 m, regard vers +Z."""
    F = Forme(); F.boule((0, 0, 0), 7., 44, 'faience', '#c9b8c4'); g = np.random.default_rng(3)
    for r, z, c, lu in ((3.7, 6.12, '#3a0a10', .3), (3.35, 6.3, BRAISE, .8), (2.3, 6.78, '#ffb04a', .95), (1.75, 6.95, '#ffe9a8', 1.)): F.cyl((0, 0, z - .8), (0, 0, z), r + .25, r, n=48, mat='uni', col=c, lueur=lu)
    with F.la((0, 0, 6.97)): F.prisme(amande(.62, 2.7, 24), .06, 'uni', '#050308', 'z')
    for i in range(26):
        a = i / 26 * 6.28 + g.uniform(-.1, .1); P = [];
        for t in np.linspace(.62, 1.35, 8): th = t + .02 * math.sin(t * 20 + i); aa = a + .10 * math.sin(t * 9 + i * 2); P.append((math.sin(th) * math.cos(aa) * 7.03, math.sin(th) * math.sin(aa) * 7.03, math.cos(th) * 7.03))
        F.tube(P, np.linspace(.02, .09, 8), 5, 'uni', '#a3202c', lueur=.25)
    return F
@meuble(None)
def paupiere(sens=1):
    """Demi-coque ; charnière en x. Fermée, elle couvre la moitié haute (sens 1) ou basse (−1) de l'œil."""
    F = Forme(); n, k = 30, 12; V = []; C = []
    for i in range(k + 1):
        ph = i / k * pi * .52 * sens
        for j in range(n + 1): th = -pi * .5 + pi * j / n; r = 7.5 + .12 * math.sin(th * 9 + i) + .25 * math.sin(i * 1.6); V.append((math.sin(th) * r, math.sin(ph) * math.cos(th) * r, math.cos(ph) * math.cos(th) * r)); C.append(mel('#3a2033', '#150d1c', min(1, .25 + .5 * abs(math.sin(i * 1.6)) + .3 * abs(math.sin(th * 4.5)))))
    T = [];
    for i in range(k):
        for j in range(n): p, q = i * (n + 1) + j, (i + 1) * (n + 1) + j; T += [(p, p + 1, q + 1), (p, q + 1, q)] if sens > 0 else [(p, q + 1, p + 1), (p, q, q + 1)]
    V = np.array(V); T = np.array(T); F.mail(V, T, 'chair', np.array(C, float)); F.mail(V * .985, T[:, ::-1], 'chair', '#2a0f18'); L = [(math.sin(t) * 7.55, 0, math.cos(t) * 7.55) for t in np.linspace(-pi / 2, pi / 2, 24)]; F.tube(L, .22, 7, 'chair', '#4a1a2a')
    for t in np.linspace(-1.2, 1.2, 15): b = np.array([math.sin(t) * 7.55, 0, math.cos(t) * 7.55]); F.tube([b, b * 1.09 + (0, .35 * sens, 0), b * 1.15 + (0, 1.1 * sens, 0)], [.17, .1, .01], 6, 'uni', ENC)
    return F
# ── objets du script ──
@meuble(None, ombre=False)
def portail_aurore():
    """Portail coloré de 3 m : rubans de lumière en spirale."""
    F = Forme(); C = ('#ff5fb0', '#ffd24a', '#4affc0', '#4ab4ff', '#b06aff')
    for i, c in enumerate(C):
        for j in range(3): a0 = i * 1.2566 + j * .42; P = [(math.cos(a0 + t * 3.6) * (.18 + 1.42 * t), math.sin(a0 + t * 3.6) * (.18 + 1.42 * t), .1 * math.sin(t * 6 + i)) for t in np.linspace(0, 1, 18)]; F.tube(P, [.015 + .075 * math.sin(pi * min(1, t * 1.05)) for t in np.linspace(0, 1, 18)], 5, 'uni', mel(c, '#ffffff', j * .1), lueur=.42 - j * .07)
        F.tube([(math.cos(a) * (1.62 + i * .05), math.sin(a) * (1.62 + i * .05), .05 * math.sin(a * 4 + i)) for a in np.linspace(i, i + 4.6, 22)], [.05 * math.sin(pi * t) + .004 for t in np.linspace(0, 1, 22)], 5, 'uni', c, lueur=.5)
    F.cyl((0, 0, -.03), (0, 0, -.02), 1.5, n=36, mat='uni', col='#1c1040', lueur=.5); return F
@meuble(None)
def ancre_fil():
    """Pique où s'accrochent les ficelles vertes d'Amara."""
    F = Forme(); g = np.random.default_rng(8); [F.tube([(x, -.15, z), (x * .5, .55 * h, z * .5), (x * .15, h, z * .15)], [.13, .08, .01], 6, 'encre', '#1a1c26') for x, z, h in ((0, 0, 1.7), (.3, .1, .9), (-.22, .2, 1.1), (-.1, -.28, .8))]
    for i in range(5): a = i * 1.2566; F.tube([(math.cos(a) * .3, .1, math.sin(a) * .3), (math.cos(a + 1.2) * .2, .8, math.sin(a + 1.2) * .2), (0, 1.62, 0)], .012, 5, 'uni', '#46ff8c', lueur=1.)
    F.boule((0, 1.62, 0), .07, 9, 'uni', '#b8ffd4', lueur=1.); F.tube([(0, 1.62, 0), (.3, 9, .2), (0, 26, 0)], .02, 4, 'uni', '#46ff8c', lueur=1.); return F
@meuble(None)
def ombrelle(r=3.5):
    """Parapluie de tentacules d'Alice, r mètres de rayon, pied en y = 0."""
    F = Forme(); n = 9; a0 = [i / n * 2 * pi for i in range(n)]; P = lambda a, t: (math.cos(a) * r * t, 3.5 - 1.15 * t ** 2.2 + .12 * math.sin(a * 3), math.sin(a) * r * t); F.tube([(0, .9, 0), (.1, 2., .05), (0, 3.5, 0)], [.16, .12, .2], 8, 'encre', '#1c1530')
    for a in a0: F.tube([P(a, t) for t in (0, .3, .6, .85, 1.)] + [(math.cos(a) * r * 1.06, 1.9, math.sin(a) * r * 1.06), (math.cos(a + .1) * r * .98, 1.5, math.sin(a + .1) * r * .98)], [.17, .15, .13, .1, .08, .05, .01], 7, 'encre', '#241a3c'); [F.boule(P(a, t), .06, 5, 'uni', '#ff4632', lueur=.9) for t in (.5, .8)]
    V, T = [], []; k = 5; m_ = n * 3
    for i in range(k + 1):
        for j in range(m_): a = j / m_ * 2 * pi; t = i / k; x, y, z = P(a, t); d = abs(math.sin(a * n / 2)); V.append((x * (1 - .1 * d * t), y - .16 * d * t, z * (1 - .1 * d * t)))
    T = grille_tri(k + 1, m_); F.mail(np.array(V), T, 'encre', '#2f2350'); F.mail(np.array(V) - (0, .02, 0), T[:, ::-1], 'encre', '#171028'); return F
@meuble(None)
def gants_or():
    """Gants et chaussures bénits, liés par les lacets."""
    F = Forme(); c = '#ffcf5a'
    for x, r in ((-.09, 20), (.1, -25)):
        with F.la((x, .05, 0), (0, r, r)): F.boule((0, 0, 0), (.065, .075, .04), 8, 'uni', c, lueur=.8); [F.boule((-.045 + .03 * i, .085, 0), (.016, .04, .018), 5, 'uni', '#fff2b8', lueur=.9) for i in range(4)]; F.cyl((0, -.13, 0), (0, -.04, 0), .055, .05, 8, 'uni', '#e0a83a', lueur=.6)
        with F.la((x * 1.3, -.2, .04), (0, r, 0)): F.boite((0, 0, .04), (.1, .08, .24), 'uni', c, .03, lueur=.7); F.boite((0, -.05, .04), (.11, .03, .26), 'uni', '#fff6d8', .01, lueur=.9)
    return F
def dalle_rocher(F, l, q, ep=.5, col=ROC2, graine=0, prof=1.6):
    g = np.random.default_rng(graine); F.boite((0, -ep / 2, 0), (l, ep, q), 'pierre', col, .05, decoupe=1.2); [F.boule((g.uniform(-.3, .3) * l, -ep - g.uniform(.1, .5) * prof, g.uniform(-.3, .3) * q), (l * g.uniform(.2, .34), prof * g.uniform(.4, .7), q * g.uniform(.2, .34)), 9, 'roche', nuance(ROC, .6), bruit=.35, graine=i + graine) for i in range(4)]; F.tube([(0, -ep, 0), (.1, -ep - prof, 0), (0, -ep - prof * 1.9, .1)], [min(l, q) * .3, min(l, q) * .16, .02], 8, 'roche', nuance(ROC, .45)); return F
@meuble(None)
def dalle_flottante(l=2.8, q=2.8): F = dalle_rocher(Forme(), l, q, .42, '#8d86a6', 4); [F.boite((x, .012, z), (.5, .02, .05), 'uni', '#9fd8ff', .004, a, lueur=.8) for x, z, a in ((-.7, .9, 0), (.8, -.8, 90), (0, 0, 45), (.4, .7, 20))]; return F
@meuble(None, ombre=False)
def pont_vide(l=10., q=2.2):
    """Passerelle d'encre le long de +Z, dessus à y = 0."""
    F = Forme(); n = int(l / .5); g = np.random.default_rng(2)
    for i in range(n): z = (i + .5) * l / n; e = q * (1 - .12 * abs(math.sin(i * 2.1))); F.boite((0, -.05, z), (e, .1, l / n - .05), 'encre', '#2b2350', .02); [F.boite((s * (e / 2 - .04), .012, z), (.05, .03, l / n - .08), 'uni', '#a98bff', .008, lueur=.95) for s in (-1, 1)]; i % 2 == 0 and F.tube([(g.uniform(-.7, .7), -.08, z), (g.uniform(-.8, .8), -.7, z + .1), (g.uniform(-.6, .6), -1.5 - g.random(), z)], [.09, .05, .005], 5, 'encre', '#171029')
    return F
@meuble(None)
def dalle_chaussee(l=3.4, q=3.2, graine=0): return dalle_rocher(Forme(), l, q, .5, '#8a839f', graine, 1.8)
@meuble('propre')
def colonne(h=4., r=.62, casse=1, col='#8f88a4', graine=0):
    F = Forme(); F.solide((0, h / 2, 0), (r * 1.9, h, r * 1.9)); F.boite((0, .16, 0), (r * 2.7, .32, r * 2.7), 'pierre', nuance(col, .85), .03); F.tour((0, .3, 0), [(r * 1.22, 0), (r * 1.22, .12), (r * 1.02, .24)], 20, 'pierre', nuance(col, .92)); an = np.linspace(0, 2 * pi, 24, endpoint=False)
    for i in range(12): a = i / 12 * 2 * pi; F.cyl((math.cos(a) * r * .84, .5, math.sin(a) * r * .84), (math.cos(a) * r * .8, h - .1 - (casse * .5 * abs(math.sin(a * 1.3 + graine))), math.sin(a) * r * .8), r * .24, r * .22, 7, 'pierre', col)
    F.cyl((0, .4, 0), (0, h - .35 * casse, 0), r * .84, r * .8, 14, 'pierre', nuance(col, .8))
    if not casse: F.boite((0, h + .1, 0), (r * 2.7, .3, r * 2.7), 'pierre', nuance(col, .9), .03)
    return F
def montagne(m, cx, y, cz, R, H, g, col=OS2, n=26, k=8, solide=False):
    """Montagne d'ossements : tas conique hérissé."""
    a, Rm = contour(R, g, n, 1.6); rg = np.random.default_rng(int(g * 31)); V, C = [], []
    for i in range(k + 1): t = i / k; r = Rm * (1 - t) ** .8 * (1 + rg.uniform(-.13, .13, n) * (0 < i < k)); V.append(np.stack([cx + np.cos(a) * r, y + H * t ** 1.15 + rg.uniform(-.05, .06, n) * H * (0 < i < k), cz - np.sin(a) * r], 1)); C.append(np.array(coul(col), float) * rg.uniform(.45, 1., (n, 1)) * (.55 + .45 * t))
    grand(m, np.concatenate(V), grille_tri(k + 1, n, inv=True), 'roche', np.concatenate(C), False, solide)
def aiguille(m, x, y, z, g, zone):
    n = 13; a = np.linspace(0, 2 * pi, n, endpoint=False); rg = np.random.default_rng(int(g * 53)); V, C = [], []
    for h, r in ((-1, 2.2), (.6, 1.75), (1.9, 1.15), (3.2, 1.35), (4.4, .85), (5.5, 1.0), (6.3, 1.45), (6.5, 1.35), (6.5, .02)): R2 = r * (1 + rg.uniform(-.2, .2, n) * (h < 6.2)); V.append(np.stack([x + np.cos(a + h * .12) * R2, np.broadcast_to(y + h + rg.uniform(-.25, .25, n) * (0 < h < 6), n), z - np.sin(a + h * .12) * R2], 1)); C.append(np.array(coul(ROC2), float) * rg.uniform(.55, 1., (n, 1)))
    grand(m, np.concatenate(V), grille_tri(9, n, inv=True), 'roche', np.concatenate(C), False, True, zone)
# ═════════ 1. Le domaine de Yiero ═════════
def domaine():
    m = Monde('abysses', 7, couches=('vide', 'rouge', 'vert', 'aurore'), ciel={'vide': (('#39458f', .085), ('#4b3f86', .075), ('#1c1436', .03)), 'rouge': (('#7a1418', .05), ('#b0261c', .06), ('#2a0608', .05)), 'vert': (('#0f3a2c', .05), ('#1a5a40', .05), ('#081a14', .03)), 'aurore': (('#6a4ac0', .10), ('#c05a9a', .10), ('#2a2050', .04))}, volume=(1.5, 1.6), nav=.3); P = Mobilier(m); g = np.random.default_rng(12)
    for n, a, b in (('chute', (-25, -5, -104), (30, 20, -55)), ('ruines', (-25, -5, -55), (30, 20, -13)), ('arene', (-25, -5, -13), (30, 20, 45)), ('oeil', (-25, -5, 45), (30, 25, 66))): m.zone(n, a, b, ext=True)
    Z = {z['nom']: i for i, z in enumerate(m.zones)}
    def tas(x, y, z, e=1., s=0): P('tas_os', (x, y, z), g.uniform(0, 360), e, graine=int(g.integers(5)), n=(14, 9)[s], solide=False)
    def roc(x, y, z, t=1., c=ROC, s=True): P('rocher', (x, y - .1 * t, z), g.uniform(0, 360), 1., t=round(t * 2) / 2, col=c, graine=int(g.integers(4)), solide=s)
    def pieux(x, y, z, h=2.6, s=True): P('pieu_encre', (x, y - .1, z), g.uniform(0, 360), h / 2.6, graine=int(g.integers(3)), solide=s)
    def yeux(x, y, z, r, e=1.): P('oeil', (x, y, z), r, e, solide=False)
    def bord(cx, y, cz, R, n, ang0=0, ang1=360, dehors=.86):
        for i in range(n):
            a = R_(ang0 + (ang1 - ang0) * (i + g.uniform(.2, .8)) / n); r = R * g.uniform(dehors - .08, dehors + .04); k = g.random(); x, z = cx + math.cos(a) * r, cz - math.sin(a) * r
            tas(x, y, z, g.uniform(.8, 1.5)) if k < .42 else roc(x, y, z, g.uniform(.7, 1.6)) if k < .75 else pieux(x, y, z, g.uniform(1.4, 3.2))
    # ── 0. le cratère ──
    ile(m, -2, 0, -92, 7.6, 1., 10, .2); bord(-2, 0, -92, 7.6, 16, 110, 385); P('main_os', (-7.6, -.3, -94.4), 60, h=4.6, graine=1); P('main_os', (3.2, -.4, -96.6), -30, h=3.6, graine=2)
    for r, h in ((2.1, .34), (2.45, .2)): [m.fixe.boule((-2 + math.cos(a) * r + g.uniform(-.1, .1), h * .3, -92 + math.sin(a) * r), (.42, h, .3), 7, 'roche', nuance(ROC2, g.uniform(.6, 1.1)), bruit=.3, graine=int(a * 9)) for a in np.arange(0, 6.2, .42) if not .9 < a < 2.2]
    P('decalque', (-2, .06, -92), (-90, 20, 0), img='fissure', l=3.6, solide=False); P('squelette', (-4.6, .55, -89.2), (-80, 40, 0), pose=0, solide=False); P('squelette', (.8, .3, -95.2), (-84, 200, 0), pose=1, solide=False)
    for x, y, z, R, k in ((2.8, .3, -82.2, 1.9, 2.), (-.4, .8, -78.2, 1.75, 3.), (3.2, 1.3, -74.4, 1.7, 4.)): ile(m, x, y, z, R, k, 3.4, .05, .4)
    # ── 1. l'arche aux yeux ──
    ile(m, 0, 1.7, -64.5, 8.2, 2.2, 11, .18); bord(0, 1.7, -64.5, 8.2, 15, 60, 250); bord(0, 1.7, -64.5, 8.2, 5, 300, 350); F = m.fixe
    for s in (-1, 1):
        for i in range(9): F.boite((s * (2.7 - .05 * i), 1.95 + i * .52, -63.4), (1.3 - .03 * i + g.uniform(-.08, .08), .5, 1.2 + g.uniform(-.08, .08)), 'pierre', nuance('#8f88a4', g.uniform(.8, 1.08)), .04, (g.uniform(-2, 2), g.uniform(-6, 6), 0), solide=i < 5)
    for i, a in enumerate(np.linspace(0, pi, 13)): F.boite((math.cos(a) * 2.35, 6.45 + math.sin(a) * 2.1, -63.4), (.98, .62 + .4 * (i == 6), 1.25 + .2 * (i == 6)), 'pierre', nuance('#8f88a4', g.uniform(.82, 1.1)), .04, (0, 0, math.degrees(a) - 90))
    crane(m.fixe, (0, 8.55, -64.05), .95, (14, 180, 0), OS, 16); yeux(-2.6, 4.9, -64.08, 180, .62); yeux(2.6, 4.3, -64.08, 180, .5); yeux(2.62, 5.6, -64.1, 180, .4); yeux(-2.58, 3.6, -64.08, 180, .42)
    P('colonne', (-5.2, 1.7, -60.6), 20, h=2.6, graine=2); P('colonne', (5., 1.7, -67.6), 80, h=3.6, graine=5); P('decalque', (1.2, 1.76, -66.8), (-90, 0, 0), img='encre1', l=2.6, solide=False)
    # ── 2. la classe tombée dans le vide ──
    X, Y, W = 21, 2.3, -44.; ile(m, X, Y - .12, W, 8.4, 3.1, 10, .1, plat=6.4); m.z = Z['ruines']; F = m.fixe
    F.boite((X, Y - .06, W), (9.6, .14, 7.6), 'parquet', '#a5876c', .02, decoupe=.8); m.bloc((X, Y - .06, W), (9.6, .14, 7.6)); [F.boite((X + x, Y - .02, W + z), (l, .12, q), 'parquet', '#8f7058', .02, a) for x, z, l, q, a in ((-5.1, 2.4, 1.2, .5, 12), (5.2, -1.8, 1.4, .4, -9), (4.9, 2.9, .9, .5, 24), (-5.2, -2.9, .8, .4, 30))]
    MUR = ('platre', '#cdbfa8'); m.mur((X + 4.7, W + 3.7), (X - 3.4, W + 3.7), 3.2, Y, trous=[(1.2, 2.15, 0, 2.12), (5.2, 7.2, .95, 2.4)], A=MUR, B=('brique', '#7a6270'), bas=(1., 'bois', '#6a4f58')); m.mur((X + 4.7, W - 1.2), (X + 4.7, W + 3.7), 3.2, Y, A=MUR, B=('brique', '#7a6270'), bas=(1., 'bois', '#6a4f58')); m.mur((X + 4.7, W - 3.6), (X + 4.7, W - 1.2), 1.5, Y, A=MUR, B=('brique', '#7a6270'), bas=(1., 'bois', '#6a4f58'))
    P('tableau_noir', (X + 4.6, Y + 1.5, W + 1.3), -90, l=3.2, h=1.2, img='maths', solide=False); P('horloge', (X - 1.2, Y + 2.7, W + 3.6), 180, solide=False); P('affiche', (X + 1.6, Y + 1.7, W + 3.6), 180, img='courir', solide=False); P('fenetre', (X - 1.5, Y + 1.68, W + 3.7), 180, l=2., h=1.45, solide=False)
    for x, z, r in ((-2.6, -1.8, 90), (-2.7, .5, 84), (-.8, -1.7, 97), (-.9, .7, 90), (1., -.4, 62)): P('bureau_eleve', (X + x, Y, W + z), r); P('chaise_ecole', (X + x - .62, Y, W + z + .05), r + g.uniform(-20, 20))
    P('bureau_eleve', (X + .9, Y + .36, W - 2.7), (90, 30, 0)); P('chaise_ecole', (X + 2.4, Y + .22, W - 2.4), (-90, 70, 0)); P('bureau_prof', (X + 3.2, Y, W + 1.2), -90); P('lampe_table', (X + 3.2, Y + .78, W + 1.9), 0, solide=False); P('pile_livres', (X + 3.1, Y + .78, W + .5), 20, solide=False); P('etagere', (X + 1.2, Y, W + 3.4), 180, l=1.2, h=1.9, graine=4)
    for i in range(16): x, z = g.uniform(-4.4, 4.2), g.uniform(-3.4, 3.2); P('decalque', (X + x, Y + .016 + i * .0006, W + z), (-90, g.uniform(0, 360), 0), img=('dessin0', 'dessin1', 'dessin2', 'dessin3', 'maths', 'cours')[i % 6], l=.32, h=.42, solide=False)
    m.lampe((X + 3.1, Y + 1.25, W + 1.9), '#ffb45e', 5.2, 'vide', r=.1, halo=.7, portee=15); m.lampe((X - .5, Y + 3.4, W), '#ffcf8a', 4.4, 'vide', r=.4, portee=13); bord(X, Y - .1, W, 8.4, 9, 190, 330, .92); P('suspension', (X - .5, Y + 4.4, W), 0, h=.8, solide=False); F.tube([(X - .5, Y + 4.4, W), (X - .3, Y + 9, W + .3), (X - 1.4, Y + 22, W + 1)], .012, 4, 'uni', SOMBRE)
    # ── 3. le colosse d'ossements ──
    ile(m, -9, 3.5, -29, 9.2, 4.4, 12, .16); m.z = Z['ruines']; F = m.fixe
    with F.la((-8.6, 3.5, -29), 0): cotes(F, -4.6, 4.6, 8, 3.3, 5.2, OS, .19, .2, 3)
    with F.la((-8.6, 3.2, -18.9), (6, 0, 0)): F.boule((0, 5.6, -.4), (3., 2.7, 3.1), 26, 'papier', OS); F.boule((0, 3.7, 1.2), (2.1, 1.1, 1.8), 20, 'papier', OS); [F.boule((s * 1.15, 5.2, 2.25), (.85, .95, .7), 14, 'uni', ENC) for s in (-1, 1)]; F.boule((0, 4.15, 2.75), (.34, .5, .4), 9, 'uni', ENC); [F.boite((x, 2.75, 2.5 - abs(x) * .42), (.4, .8, .36), 'papier', nuance(OS, .93), .07) for x in np.linspace(-1.35, 1.35, 7)]; [F.tube([(s * 2.4, 4.2, -.4), (s * 2.5, 1.8, .2), (s * 2.1, .4, 1.4), (s * 1.75, .25, 2.4)], [.34, .4, .42, .3], 9, 'papier', nuance(OS, .9)) for s in (-1, 1)]; [F.boite((s * (1.95 - .1 * i), .85 - .05 * i, 1.6 + .34 * i), (.3, .62, .28), 'papier', nuance(OS, .9), .06) for s in (-1, 1) for i in range(3)]
    for s in (-1, 1): m.bloc((-8.6 + s * 2.3, 4.4, -18.), (.7, 2.6, 2.8)); P('oeil', (-8.6 + s * 1.15, 8.2, -15.95), (6, 0, 0), .9, solide=False)
    for i in range(8): z = -33.6 + i * 1.314; [m.bloc((-8.6 + s * 3.15, 4.6, z), (.35, 2.6, .35)) for s in (-1, 1)]
    bord(-9, 3.5, -29, 9.2, 18, 110, 330, .84); bord(-9, 3.5, -29, 9.2, 4, 30, 62, .84); P('main_os', (-15.6, 3.2, -33.4), 70, h=4.4, graine=4)
    # chaussée brisée
    for i, (x, y, z, r) in enumerate(CHAUSSEE): P('dalle_chaussee', (x, y, z), r, graine=i % 3, solide=False); m.bloc((x, y - .25, z), (3.4, .5, 3.2), r); m.repere(f'dalle{i}', (x, y, z), r, hors=True)
    # ── 4. l'arène ──
    ile(m, *AR, 21.5, 5.3, 17, .14, .5, plat=15, bandes=2.1, dent=.7); m.z = Z['arene']; F = m.fixe; ax, ay, az = AR
    for R, n, l in ((14.6, 40, 2.05), (7.2, 22, 1.8), (2.4, 10, 1.3)):
        for i in range(n):
            a = i / n * 2 * pi
            if g.random() < .16: continue
            F.boite((ax + math.cos(a) * R, ay + .02, az - math.sin(a) * R), (.34, .1, l * .94), 'pierre', nuance('#a39cba', g.uniform(.72, 1.1)), .025, math.degrees(a))
    for i in range(12): a = i / 12 * 2 * pi + .13; [F.boite((ax + math.cos(a) * r, ay + .012, az - math.sin(a) * r), (1.05, .06, .16), 'pierre', nuance('#a39cba', g.uniform(.65, 1.)), .02, math.degrees(a)) for r in np.arange(3.4, 14, 1.2) if g.random() < .8]
    for i, a in enumerate(COLS): P('colonne', (ax + math.cos(a) * 10.6, ay, az - math.sin(a) * 10.6), math.degrees(a), h=(3.4, 4.4, 2.9, 4.8, 3.2, 4.)[i], graine=i)
    for x, z, s, r, im in ((3, 21, 3.4, 10, 'griffes'), (-6, 12, 2.6, 70, 'encre0'), (7, 13, 2.2, 0, 'encre2'), (-3, 26, 3., 140, 'fissure'), (9, 24, 2.8, 200, 'griffes'), (-10, 21, 2.4, 40, 'fissure'), (0, 6, 3., 15, 'encre1')): P('decalque', (x, ay + .015, z), (-90, r, 0), img=im, l=s, solide=False)
    bord(ax, ay, az, 21.5, 34, 122, 418, .86); bord(ax, ay, az, 21.5, 20, 130, 410, .97)
    for i, (x, z) in enumerate(AIG): aiguille(m, x, ay, z, i + 1.3, Z['arene']); m.bloc((x, ay + 3.2, z), (1.7, 6.6, 1.7), 20 * i); [pieux(x + math.cos(a) * 1.8, ay, z + math.sin(a) * 1.8, g.uniform(1.4, 2.6), False) for a in np.arange(0, 6.2, 1.1)]; m.bloc((x, ay + 6.4, z), (1.8, .2, 1.8))
    for x, z, r, h, k in ((-17.4, 27, 115, 7.5, 3), (17.6, 26, -115, 7.2, 5), (-19, 12, 80, 5.6, 6), (19, 10, -75, 6., 7)): P('main_os', (x, ay - .5, z), r, h=h, graine=k)
    # ── 5. l'œil ──
    m.z = Z['oeil']; F = m.fixe; ex, ey, ez = OE
    for R, n, t in ((8.6, 26, 1.), (10.2, 22, 1.5)):
        for i in range(n): a = i / n * 2 * pi + R; F.boule((ex + math.cos(a) * R, ey + math.sin(a) * R * .94, ez + 1.4 + (R - 8.6) * .9), (t * 1.25, t, t * 1.1), 10, 'roche', nuance('#5a4058', g.uniform(.6, 1.05)), bruit=.3, graine=i); i % 2 and F.tube([(ex + math.cos(a) * R, ey + math.sin(a) * R * .94, ez + .6), (ex + math.cos(a) * (R + 1.8), ey + math.sin(a) * (R + 1.7), ez - 1.2), (ex + math.cos(a + .1) * (R + 3.1), ey + math.sin(a + .1) * (R + 2.8), ez - 3.8)], [.55, .32, .02], 7, 'uni', ENC)
    ile(m, ex, ey - 11.2, ez + 2, 11, 6.6, 13, .5, 1.1, zone=Z['oeil']); [tas(ex + g.uniform(-8, 8), ey - 10.9, ez + g.uniform(-5, 1), g.uniform(1.6, 3.2)) for _ in range(14)]
    # ── lointains : montagnes d'os, îlots, chaînes, yeux ──
    for i, (x, y, z, R, H, z_) in enumerate(((-29, -3, -84, 8, 13, 'chute'), (28, -4, -80, 9, 15, 'chute'), (31, -4, -61, 7, 10, 'chute'), (-28, -3, -52, 8, 12, 'ruines'), (-29, -2, -10, 9, 16, 'ruines'), (30, -3, -18, 8, 14, 'ruines'), (-30, -2, 34, 8, 17, 'arene'), (30, -2, 36, 8, 18, 'arene'), (30, -3, 8, 6, 11, 'arene'))): m.z = Z[z_]; ile(m, x, y, z, R, i + 1.7, 11, .3, 1.5, solide=False); montagne(m, x, y - .4, z, R * .82, H, i + 2.2); [tas(x + g.uniform(-.7, .7) * R, y, z + g.uniform(-.7, .7) * R, g.uniform(1.6, 3.)) for _ in range(5)]; yeux(x + (3 if x < 0 else -3), y + H * .42, z - .5, 90 if x < 0 else -90, 1.7); yeux(x + (4.6 if x < 0 else -4.6), y + H * .24, z + 2.4, 90 if x < 0 else -90, 1.1)
    for i in range(26): z = g.uniform(-104, 64); s = 1 if i % 2 else -1; x = s * g.uniform(12, 34); y = g.uniform(-7, 17) if abs(x) > 23 or z < -13 else g.uniform(12, 20); ile(m, x, y, z, g.uniform(.7, 2.2), i * .7, g.uniform(2, 5), .05, .8, solide=False)
    for x0, y0, z0, x1, y1, z1 in ((-9, -1, -93, -24, 14, -86), (6, 1, -63, 27, 16, -76), (-17, 2, -31, -30, 20, -14), (27, 1, -42, 34, 20, -30), (-20, 2, 22, -31, 22, 33), (20, 2, 20, 31, 21, 34)):
        A, B = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float); n = int(np.linalg.norm(B - A) / .78); m.z = m._zone((A + B) / 2)
        for k in range(n): t = k / n; q = A + (B - A) * t - np.array([0, 3 * t * (1 - t) * 1.5, 0]); an = math.degrees(math.atan2(B[0] - A[0], B[2] - A[2])); el = -math.degrees(math.atan2(B[1] - A[1], math.hypot(B[0] - A[0], B[2] - A[2]))); P('maillon', tuple(q), (el, an, 90 * (k % 2)), solide=False)
    for x, y, z, r, e in ((-14, 9, -98, 40, 1.6), (13, 7, -98, -40, 1.3), (-19, 6, -70, 70, 1.4), (12, 11, -56, 200, 1.2), (-20, 12, -44, 100, 1.8), (6, 13, -24, 180, 1.5), (33, 9, -46, -90, 1.7), (-24, 14, 2, 90, 1.6), (24, 15, 4, -90, 1.7), (-15, 17, 44, 160, 1.8), (15, 18, 45, 200, 1.6), (0, 21, -8, 0, 1.4)): yeux(x, y, z, r, e)
    # ── lumières ──
    m.lampe((-20, 40, -30), '#8fa0ff', .30, 'vide', 'soleil', r=.02, dir=(.45, -1, .35))
    for x, y, z, f, c in ((-3, 11, -93, 60, '#9fc4ff'), (1, 12, -66, 58, '#8fb0ff'), (-8.6, 14, -29, 70, '#a99bff'), (0, 17, 16, 120, '#b3bcff'), (-8.6, 10, -13, 30, '#9fb4ff')): m.lampe((x, y, z), c, f, 'vide', 'spot', r=.3, dir=(.05, -1, .04), cone=88, portee=34)
    m.lampe((-4.6, 1.2, -90.6), '#54d8ff', 2.6, 'vide', r=.2, halo=.5, portee=8); m.lampe((-11.8, 4.6, -31.4), '#c06aff', 3.4, 'vide', r=.2, halo=.6, portee=10); m.lampe((-5.6, 4.4, -25.6), '#54d8ff', 2.6, 'vide', r=.2, halo=.5, portee=8); m.lampe((3.4, .7, -82.2), '#54d8ff', 1.2, 'vide', r=.1, halo=.35, portee=5)
    for x, y, z, f in ((0, 6, -61.4, 9), (0, 4.4, -68, 8), (-3, 7, -88, 7), (18, 8, -52, 9), (-8.6, 8, -25, 9), (-3.6, 7, -9, 9), (0, 9, 6, 16), (-12, 7, 20, 14), (12, 7, 20, 14)): m.lampe((x, y, z), '#ff3a24', f, 'rouge', r=.25, portee=17)
    m.lampe((ex, ey, ez - 9), '#ff5a30', 95, 'rouge', 'spot', r=1.5, dir=(0, -.28, -1), cone=110, portee=62); m.lampe((ex, ey - 1, ez - 11), '#ff3a24', 14, 'rouge', r=1., portee=26)
    for x, z in AIG: m.lampe((x, ay + 9, z - .6), '#46ff8c', 12, 'vert', r=.3, portee=20)
    for a in np.arange(0, 6.2, 1.05): m.lampe((ax + math.cos(a) * 16.4, ay + 2.2, az - math.sin(a) * 16.4), '#3cf08a', 6.5, 'vert', r=.3, portee=13)
    m.lampe((0, 15, 18), '#b06aff', 40, 'vert', 'spot', r=.4, dir=(0, -1, 0), cone=80, portee=28)
    m.lampe((-9, 9, 4), '#ff5fb0', 34, 'aurore', r=.8, portee=32); m.lampe((10, 9, 6), '#4ab4ff', 34, 'aurore', r=.8, portee=32); m.lampe((0, 12, 24), '#ffc84a', 40, 'aurore', r=.8, portee=34); m.lampe((-14, 6, 28), '#4affc0', 16, 'aurore', r=.6, portee=22); m.lampe((14, 6, 28), '#b06aff', 18, 'aurore', r=.6, portee=22)
    # ── repères ──
    m.repere('depart', (-2, .1, -92), 6); m.repere('arche', (0, 1.8, -67), 0); m.repere('classe', (X - 4.6, Y, W - 1), 20); m.repere('colosse', (-2.8, 3.6, -31), 290); m.repere('arene', (0, 3, 3.6), 0); m.repere('centre', AR, 180)
    for i, (x, z) in enumerate(AIG): m.repere(f'aiguille{i}', (x, ay + 6.5, z), 180, hors=True)
    m.repere('oeil', OE, 180, hors=True); m.repere('pont0', PONTS[0][0], PONTS[0][1], hors=True)
    for a in (dict(nom='squelette_chute', f='squelette', pose=1), dict(nom='oeil_vif', f='oeil'), dict(nom='globe', f='oeil_geant'), dict(nom='paupiere_h', f='paupiere', sens=1), dict(nom='paupiere_b', f='paupiere', sens=-1), dict(nom='portail', f='portail_aurore'), dict(nom='ancre', f='ancre_fil'), dict(nom='dalle_mobile', f='dalle_flottante'), dict(nom='passerelle', f='pont_vide', l=PONTS[0][2]), dict(nom='ombrelle', f='ombrelle'), dict(nom='abri_or', f='disque_or', r=2.7), dict(nom='gants_or', f='gants_or')): n, f = a.pop('nom'), a.pop('f'); P.cle(f, _nom=n, **a)
    m.cuire(apercu='apercu' in sys.argv)
@meuble(None)
def maillon(): F = Forme(); a = np.linspace(0, 2 * pi, 9); F.tube([(math.cos(t) * .24, 0, math.sin(t) * .46) for t in a], .09, 4, 'metal', '#6a657c', bouts=False); return F
# ═════════ 2. Le Royaume du vide ═════════
MARB, MARB2, OR_ = '#4a4668', '#6b6590', '#e0b25a'
TR, TA, TB, TC = 12., 24., 40., 32.  # piste : rayon des virages, demi-largeur, demi-longueur, centre z
PERIM = 4 * (TA - TR) + 4 * (TB - TR) + 2 * pi * TR; LONG = 690.; TROUS = [(96, 6.), (214, 7.), (331, 7.5), (452, 8.5), (571, 9.)]
def piste(s):
    """Centre, direction horizontale et dévers de la piste à l'abscisse s (même formule dans abysses.js)."""
    q = s % PERIM; a, b, c = TA - TR, 2 * (TB - TR), pi * TR / 2; k = 0
    for l, t in ((a, 0), (c, 1), (b, 0), (c, 1), (2 * a, 0), (c, 1), (b, 0), (c, 1), (a, 0)):
        if q <= l or k == 8: break
        q -= l; k += 1
    y = -1.3 - s * .05 + .55 * (math.sin(s / 13) if s > 0 else 0)
    if t:
        n = (k - 1) // 2; w = q / TR; an = -pi / 2 + n * pi / 2 + w; cx, cz = ((a, TC - b / 2), (a, TC + b / 2), (-a, TC + b / 2), (-a, TC - b / 2))[n]; return cx + math.cos(an) * TR, y, cz + math.sin(an) * TR, an + pi / 2, math.sin(pi * q / c)
    if k in (0, 8): return (q if k == 0 else q - a), y, TC - TB, 0., 0.
    if k == 2: return TA, y, TC - b / 2 + q, pi / 2, 0.
    if k == 4: return a - q, y, TC + TB, pi, 0.
    return -TA, y, TC + b / 2 - q, 1.5 * pi, 0.
VASQ = ((-11.8, 9.), (11.8, 27.5), (-11.8, 32.5), (11.8, 49.6))
COTES = ('#38d8ff', '#ff4fa8', '#ffb03a', '#58f07a')  # sud, est, nord, ouest
def cote_de(s): q = (s % PERIM); a, b, c = TA - TR, 2 * (TB - TR), pi * TR / 2; return 0 if q < a + c / 2 or q > PERIM - a - c / 2 else 1 if q < a + c * 1.5 + b else 2 if q < 3 * a + c * 2.5 + b else 3
@meuble(None)
def vitrail(c0='#7a3cff', c1='#38d8ff', graine=0, l=3.4, h=8.4):
    """Lancette brisée : verre sombre à motif d'œil, plombs d'encre."""
    F = Forme(); g = np.random.default_rng(graine); haut = lambda x: h - 2.6 + 2.6 * math.sqrt(max(0, 1 - (abs(x) / (l / 2)) ** 1.6)); nx, ny = 5, 10; P = {}
    for i in range(nx + 1):
        x = -l / 2 + l * i / nx
        for j in range(ny + 1): P[i, j] = (x + (g.uniform(-.2, .2) if 0 < i < nx and 0 < j < ny else 0), haut(x) * j / ny + (g.uniform(-.22, .22) if 0 < j < ny else 0))
    for i in range(nx):
        for j in range(ny):
            q = [P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]; cx, cy = sum(a[0] for a in q) / 4, sum(a[1] for a in q) / 4; d = math.hypot(cx / 1.1, (cy - 4.6) / .8)
            if g.random() < .2 and d > 1.2: continue
            c, lu = ('#ff4632', .55) if d < .55 else ('#ffb04a', .45) if d < 1. else (mel(c0, c1, np.clip(cy / h + g.uniform(-.25, .25), 0, 1)), g.uniform(.1, .3))
            if g.random() < .2 and d > 1: c, lu = nuance(c, .35), .05
            F.prisme([(cx + (a[0] - cx) * .93, cy + (a[1] - cy) * .93) for a in q], .05, 'uni', c, 'z', lueur=lu)
    for i in range(nx): [F.tube([(*P[i, j], .03), (*P[i + 1, j], .03)], .035, 4, 'metal', '#14101e') for j in range(0, ny + 1, 2)]
    [F.tube([(*P[i, j], .03) for j in range(0, ny + 1, 2)], .035, 4, 'metal', '#14101e') for i in range(1, nx)]; return F
@meuble(None)
def rosace(R=6.4):
    F = Forme(); g = np.random.default_rng(5)
    for k, (r0, r1, n, c, lu) in enumerate(((.5, 1.9, 12, '#ff4632', .75), (2.05, 3.3, 18, '#ffb04a', .5), (3.45, 4.7, 24, '#a23cff', .38), (4.85, 6.2, 30, '#2f5bff', .26))):
        for i in range(n):
            if k > 1 and g.random() < .13: continue
            a0, a1 = (i + .06) / n * 2 * pi, (i + .94) / n * 2 * pi; am = (a0 + a1) / 2; F.prisme([(math.cos(a) * r, math.sin(a) * r) for a, r in ((a0, r0), (a1, r0), (a1, r1 * .93), (am, r1), (a0, r1 * .93))], .06, 'uni', mel(c, '#ffffff', g.uniform(0, .15)) if g.random() > .15 else nuance(c, .4), 'z', lueur=lu * g.uniform(.6, 1.1))
    F.prisme(amande(.42, 1.35), .1, 'uni', '#07040c', 'z')
    for r in (.45, 1.98, 3.38, 4.78, 6.35): F.tube([(math.cos(a) * r, math.sin(a) * r, .03) for a in np.linspace(0, 2 * pi, 40)], .09 if r < 6 else .3, 6, 'pierre', '#2b2742', bouts=False)
    for i in range(12): a = i / 12 * 2 * pi; F.tube([(math.cos(a) * .5, math.sin(a) * .5, .05), (math.cos(a) * 6.3, math.sin(a) * 6.3, .05)], .07, 5, 'pierre', '#2b2742'); F.tube([(math.cos(a) * 6.4, math.sin(a) * 6.4, 0), (math.cos(a + .05) * 7.4, math.sin(a + .05) * 7.4, .1), (math.cos(a + .16) * 8.6, math.sin(a + .16) * 8.6, .3)], [.34, .2, .02], 7, 'encre', '#171226')
    return F
@meuble('propre')
def pilier_vide(h=17., graine=0):
    """Grand pilier fasciculé, chapiteau d'os, bagues dorées."""
    F = Forme(); g = np.random.default_rng(graine); F.solide((0, h / 2, 0), (2.3, h, 2.3)); [F.boite((0, y, 0), (e, q, e), 'pierre', nuance(MARB2, k), .05, r) for y, e, q, k, r in ((.22, 3.1, .44, .8, 0), (.6, 2.7, .34, .95, 45), (.86, 2.5, .24, 1.05, 0))]; F.cyl((0, .9, 0), (0, h - 1, 0), .8, .74, 12, 'pierre', nuance(MARB, .8))
    for i in range(8): a = i / 8 * 2 * pi; F.cyl((math.cos(a) * .82, .95, math.sin(a) * .82), (math.cos(a) * .76, h - 1.4, math.sin(a) * .76), .27, .24, 7, 'pierre', nuance(MARB2, g.uniform(.82, 1.08)))
    for y in (h * .3, h * .62): F.tube([(math.cos(a) * 1.12, y, math.sin(a) * 1.12) for a in np.linspace(0, 2 * pi, 20)], .13, 6, 'metal', OR_, bouts=False)
    for i in range(8): a = i / 8 * 2 * pi; F.tube([(math.cos(a) * .8, h - 1.5, math.sin(a) * .8), (math.cos(a) * 1.25, h - .8, math.sin(a) * 1.25), (math.cos(a) * 1.7, h - .5, math.sin(a) * 1.7), (math.cos(a) * 1.95, h - .1, math.sin(a) * 1.95)], [.2, .19, .14, .05], 6, 'faience', nuance(OS, .85))
    F.boite((0, h + .1, 0), (2.9, .4, 2.9), 'pierre', nuance(MARB2, .85), .05); return F
def arc_brise(F, a, b, fleche, ep=.7, col=MARB2, n=8, casse=0):
    """Arc en ogive de a à b, sommet relevé de `fleche` ; casse : retire les derniers claveaux."""
    a, b = np.array(a, float), np.array(b, float); m_ = (a + b) / 2 + (0, fleche, 0)
    for A, k in ((a, 0), (b, casse)): P = [A * (1 - t) ** 2 + 2 * t * (1 - t) * (A + (0, fleche * .82, 0)) + m_ * t * t for t in np.linspace(0, 1, n + 1)][:n + 1 - k]; F.tube(P, ep * .5, 6, 'pierre', col); F.tube([p + (0, -ep * .45, 0) for p in P], ep * .22, 5, 'metal', OR_)
@meuble('propre')
def trone():
    """Trône de Yiero : dossier de 9 m hérissé, os et encre, regard vers +Z."""
    F = Forme(); D = [(-1.9, 0), (1.9, 0), (2.2, 3.6), (1.5, 6.2), (0, 7.6), (-1.5, 6.2), (-2.2, 3.6)]; F.solide((0, .8, 0), (4.4, 1.6, 2.8)); F.solide((0, 4.4, -1.4), (4.2, 7, .9)); F.boite((0, .5, .1), (4.6, 1., 3.2), 'pierre', nuance(MARB, .7), .08); F.boite((0, 1.2, .1), (4., .5, 2.8), 'pierre', nuance(MARB2, .8), .06); F.boite((0, 1.55, .2), (3.2, .22, 2.3), 'velours', '#6a1424', .1)
    with F.la((0, 1.4, -1.35)): F.prisme(D, .6, 'pierre', nuance(MARB, .62), 'z')
    with F.la((0, 1.8, -1.05)): F.prisme([(-1.3, 0), (1.3, 0), (1.5, 3.3), (0, 5.8), (-1.5, 3.3)], .1, 'velours', '#7a182a', 'z')
    for i in range(13): t = i / 12 * 2 - 1; an = t * 1.25; x, y = math.sin(an) * 2.2, 5.2 + math.cos(an) * 3.; L = 2.9 - 1.5 * abs(t) + (.7 if i % 2 else 0); F.tube([(x * .8, y - .8, -1.35), (x, y, -1.4), (x + math.sin(an) * L * .6, y + math.cos(an) * L * .6, -1.7), (x + math.sin(an) * L * .8, y + math.cos(an) * L, -2.2)], [.3, .24, .12, .01], 7, 'encre' if i % 2 else 'faience', '#120d1c' if i % 2 else nuance(OS, .9))
    for s in (-1, 1): F.boite((s * 1.95, 2.1, .1), (.55, .5, 2.7), 'pierre', nuance(MARB2, .9), .08); crane(F, (s * 1.95, 2.55, 1.35), .42, (0, 0, 0), OS, 12); [F.tube([(s * 1.95, 2.3, -.8 + j * .7), (s * 2.5, 1.6, -.8 + j * .7), (s * 2.5, .4, -.7 + j * .7)], [.12, .1, .04], 6, 'faience', nuance(OS, .85)) for j in range(3)]
    return F
@meuble('propre')
def vasque():
    F = Forme(); F.solide((0, .6, 0), (.8, 1.2, .8)); F.tour((0, 0, 0), [(.62, 0), (.62, .12), (.4, .22), (.2, .5), (.18, .8), (.34, .98), (.8, 1.16), (.86, 1.24), (.7, 1.24), (.3, 1.08), (0, 1.06)], 16, 'metal', nuance(OR_, .8)); [os_(F, (math.cos(a) * .5, .02, math.sin(a) * .5), (math.cos(a + .5) * .3, 1., math.sin(a + .5) * .3), .05, OS, 6) for a in (0, 2.1, 4.2)]; return F
@meuble(None, ombre=False)
def flamme_or():
    F = Forme(); [F.tube([(math.cos(a) * .3, 0, math.sin(a) * .3), (math.cos(a + .7) * .26, .35, math.sin(a + .7) * .26), (math.cos(a + 1.4) * .1, .75 + .3 * (i % 3), math.sin(a + 1.4) * .1)], [.17, .13, .005], 6, 'uni', ('#ffd86a', '#fff2b8', '#ffb03a')[i % 3], lueur=1.) for i, a in enumerate(np.arange(0, 6.2, .7))]; F.boule((0, .16, 0), (.3, .2, .3), 8, 'uni', '#fff6cf', lueur=1.); return F
@meuble(None, ombre=False)
def panneau_vide(l=3.6, q=2.5, c='#ffd86a'):
    F = Forme(); F.boite((0, -.08, 0), (l, .16, q), 'pierre', '#5f588a', .03, decoupe=1.2); [F.boite((x, .006, z), (a, .02, b), 'uni', c, .004, lueur=.75) for x, z, a, b in ((0, q / 2 - .08, l - .1, .05), (0, .08 - q / 2, l - .1, .05), (l / 2 - .08, 0, .05, q - .1), (.08 - l / 2, 0, .05, q - .1))]; return F
@meuble(None)
def grande_dalle(l=31., q=5.4):
    F = Forme(); n = int(l / 2.6); [F.boite((-l / 2 + (i + .5) * l / n, -.2, (j - .5) * q / 2), (l / n - .03, .4, q / 2 - .03), 'pierre', nuance(MARB, .8 + .3 * ((i * 7 + j * 3) % 5) / 5), .03) for i in range(n) for j in range(2)]; [F.boite((0, .008, z), (l, .02, .05), 'uni', '#ffd86a', .004, lueur=.6) for z in (-q / 2 + .05, q / 2 - .05)]; return F
@meuble(None)
def main_vide():
    """Main géante de Yiero, paume vers le bas (y = 0 au sol), doigts vers +Z."""
    F = Forme(); c, d = '#1a1428', '#2c2342'; F.boule((0, .75, -.2), (1.5, .62, 1.3), 16, 'encre', d, bruit=.1); F.tube([(0, .9, -1.), (.1, 1.9, -2.2), (.2, 3.6, -2.9), (.3, 7.5, -3.)], [.7, .52, .6, .8], 10, 'encre', c)
    for i, (x, l) in enumerate(((-1.45, 1.5), (-.85, 2.3), (-.1, 2.6), (.65, 2.35), (1.35, 1.7))): z0 = .3 if i else -.5; P = [(x, .75, z0), (x * 1.3, 1.25, z0 + l * .4), (x * 1.45, .85, z0 + l * .75), (x * 1.5, .12, z0 + l)]; F.tube(P, [.38, .32, .26, .1], 8, 'encre', d); F.tube([P[2], P[3], (x * 1.52, .02, z0 + l * 1.18)], [.22, .13, .01], 7, 'uni', '#d9cfe6'); [F.boule(p, .33 - .05 * j, 8, 'encre', c) for j, p in enumerate(P[1:3])]
    for a in np.arange(0, 6.2, .5): F.tube([(math.cos(a) * .72, 1.22, math.sin(a) * .6 - .2), (math.cos(a) * .95, 1.5, math.sin(a) * .8 - .2)], [.12, .01], 5, 'uni', '#0a0712')
    return F
@meuble(None, ombre=False)
def disque_or(r=2.4):
    F = Forme(); [F.tube([(math.cos(a) * q, .03, math.sin(a) * q) for a in np.linspace(0, 2 * pi, 44)], e, 5, 'uni', c, bouts=False, lueur=.62) for q, e, c in ((r, .07, '#ffd86a'), (r * .86, .03, '#fff2b8'), (r * .4, .03, '#ffb03a'))]
    for i in range(12): a = i / 12 * 2 * pi; F.tube([(math.cos(a) * r * .44, .03, math.sin(a) * r * .44), (math.cos(a + .1) * r * .82, .03, math.sin(a + .1) * r * .82)], .025, 4, 'uni', '#ffe9a8', lueur=.5)
    F.cyl((0, .0, 0), (0, .012, 0), r * .98, n=36, mat='uni', col='#a8701c', lueur=.16); return F
@meuble(None)
def couronne(r=.17):
    """La couronne des voix : cercle noir, pointes d'os, une goutte de braise."""
    F = Forme(); F.tube([(math.cos(a) * r, 0, math.sin(a) * r) for a in np.linspace(0, 2 * pi, 22)], .022, 6, 'encre', '#2a1c40', bouts=False)
    for i in range(9): a = i / 9 * 2 * pi; h = .2 if i % 3 == 0 else .12; F.tube([(math.cos(a) * r, .01, math.sin(a) * r), (math.cos(a) * r * 1.12, h * .6, math.sin(a) * r * 1.12), (math.cos(a) * r * 1.02, h, math.sin(a) * r * 1.02)], [.024, .016, .002], 5, 'faience', OS); (F.boule((math.cos(a) * r * 1.12, .02, math.sin(a) * r * 1.12), .022, 6, 'uni', BRAISE, lueur=.9) if i % 3 == 0 else None)
    return F
@meuble(None)
def crocs(l=2.4):
    F = Forme(); g = np.random.default_rng(6); n = int(l / .42); [F.tube([(-l / 2 + (i + .5) * l / n, -.2, g.uniform(-.1, .1)), (-l / 2 + (i + .5) * l / n + g.uniform(-.1, .1), .4, .05), (-l / 2 + (i + .5) * l / n, g.uniform(.7, 1.05), -.12)], [.2, .14, .01], 6, 'faience', nuance(OS, g.uniform(.8, 1.05))) for i in range(n)]; F.boite((0, .03, 0), (l, .14, .5), 'chair', '#4a1a2a', .05); return F
@meuble(None)
def tentacule_dresse(h=4.):
    F = Forme(); P = [(math.sin(t * 2.4) * .5 * t, h * t, -math.cos(t * 1.8) * .5 * t + .4 * t) for t in np.linspace(0, 1, 10)]; F.tube(P, [.62 * (1 - t) ** .8 + .04 for t in np.linspace(0, 1, 10)], 9, 'encre', '#1c1530'); [F.boule((p[0], p[1], p[2] + .55 * (1 - i / 9) ** .8), .11 * (1.2 - i / 10), 6, 'uni', '#ff4632', lueur=.8) for i, p in enumerate(P[1:-1])]; return F
@meuble(None, ombre=False)
def chevrons():
    F = Forme(); [F.prisme([(-1.1, z), (0, z + .7), (1.1, z), (1.1, z + .35), (0, z + 1.05), (-1.1, z + .35)], .02, 'uni', c, 'y', lueur=1.) for z, c in ((-1.4, '#ffb03a'), (-.5, '#ffd86a'), (.4, '#fff2b8'))]; return F
@meuble(None, ombre=False)
def dalle_pixel(c='#3ff0ff'):
    F = Forme(); g = np.random.default_rng(1); [F.boite((x * .6 - 1.2, -.1 + g.uniform(-.03, .02), z * .6 - 1.2), (.56, .2, .56), 'uni', mel(c, '#ffffff', g.uniform(0, .5)), .01, lueur=g.uniform(.22, .6)) for x in range(5) for z in range(5) if g.random() > .1]; return F
@meuble(None)
def cote_garde(c='#38d8ff'):
    """Côte recourbée qui borde la piste ; se penche vers +X."""
    F = Forme(); F.tube([(0, -.9, 0), (-.35, .1, 0), (-.3, 1., .05), (.15, 1.75, .1), (.5, 2.05, .12)], [.2, .17, .13, .09, .015], 7, 'faience', nuance(OS, .85)); F.boule((-.33, .5, 0), .15, 7, 'uni', c, lueur=1.); return F
@meuble(None)
def cage_arche(r=5.2):
    F = Forme(); [F.tube([(s * math.sin(a) * r, 4.6 - (1 - math.cos(a)) * 3.4, 1.2 * math.sin(a * 1.3)) for a in np.linspace(0, 2.35, 12)], [.36 - .025 * i for i in range(12)], 8, 'papier', OS) for s in (-1, 1)]; [F.boite((0, 4.95, z), (.6, 1.1, .4), 'papier', nuance(OS, .9), .1) for z in (-.3, .3)]; crane(F, (0, 4.5, .55), .8, (16, 0, 0), OS, 14); return F
def royaume():
    m = Monde('abysses_vide', 7, couches=('vide', 'or', 'rouge', 'cyan'), ciel={'vide': (('#2a2f6a', .05), ('#3a2f70', .055), ('#160f30', .03)), 'or': (('#5a4a2a', .035), ('#6a5030', .04), ('#1a1020', .02)), 'rouge': (('#6a1018', .05), ('#a02420', .06), ('#300810', .06)), 'cyan': (('#104a6a', .06), ('#1a7a9a', .06), ('#0a2030', .04))}, volume=(1.5, 1.6), nav=.3); P = Mobilier(m); g = np.random.default_rng(21)
    for n, a, b in (('salle', (-18, -2.5, -3), (18, 24, 68)), ('piste', (-32, -44, -18), (32, -2.5, 82)), ('autour', (-32, -2.5, -18), (32, 24, 82))): m.zone(n, a, b, ext=True)
    Z = {z['nom']: i for i, z in enumerate(m.zones)}; m.z = Z['salle']; F = m.fixe
    # ── sol en trois plateaux ──
    for z0, z1 in ((0, 17), (22, 38), (43, 66)):
        nx, nz = 13, max(3, int(round((z1 - z0) / 2.45)))
        for i in range(nx):
            for j in range(nz):
                x, z = -16 + (i + .5) * 32 / nx, z0 + (j + .5) * (z1 - z0) / nz; b = i in (0, nx - 1) or (j == 0 and z0) or (j == nz - 1 and z1 < 60)
                if i in (0, nx - 1) and g.random() < .3: continue
                F.boite((x, -.21 + (g.uniform(-.03, .0) if b else 0), z), (32 / nx - .02, .42, (z1 - z0) / nz - .02), 'pierre', nuance(MARB if abs(i - 6) > 1 else '#5a5078', g.uniform(.72, 1.1)), .03, (g.uniform(-1.5, 1.5), 0, g.uniform(-1.5, 1.5)) if b else 0, solide=False)
        m.bloc((0, -.25, (z0 + z1) / 2), (32, .5, z1 - z0)); [F.boite((s * 3.72, .006, (z0 + z1) / 2), (.08, .03, z1 - z0 - .2), 'metal', OR_, .004, lueur=.12) for s in (-1, 1)]
        ile(m, 0, -.6, (z0 + z1) / 2, 13.5, z0 + 1.3, 11, .02, 1.6, solide=False, zone=Z['piste'])
    for z, r in ((9, 3.), (30, 4.2), (49.6, 3.2)): [F.tube([(math.cos(a) * q, .01, z + math.sin(a) * q) for a in np.linspace(0, 2 * pi, 40)], .035, 4, 'metal', OR_, bouts=False, lueur=.12) for q in (r, r * .82)]; P('decalque', (0, .02, z), (-90, 0, 0), img='cercle_rituel', l=r * 1.5, solide=False)
    # ── piliers, arcs, vitraux ──
    ZP = (4.5, 13.2, 25.6, 34.4, 46.6, 55.2)
    for i, z in enumerate(ZP):
        for s in (-1, 1): P('pilier_vide', (s * 8.6, 0, z), 0, h=(17., 15.)[(i + (s > 0)) % 2], graine=i % 2)
        arc_brise(F, (-8.6, 16.4, z), (8.6, 16.4, z), 6.5, 1., nuance(MARB2, .85), 9, casse=(0, 3, 1, 5, 0, 2)[i])
        for s in (-1, 1): F.boite((s * 15.7, 5.6, z), (1.1, 11.2, 1.5), 'pierre', nuance(MARB, .85), .06); m.bloc((s * 15.7, 3, z), (1.2, 6, 1.6)); F.boite((s * 15.4, .5, z), (1.6, 1., 2.), 'pierre', nuance(MARB2, .85), .06); F.tube([(s * 15.7, 11, z), (s * 15.9, 13.2, z), (s * 16.8, 15.8, z)], [.55, .4, .02], 7, 'encre', '#171226'); arc_brise(F, (s * 15.4, 11, z), (s * 8.9, 15.4, z), 1.6, .6, nuance(MARB2, .8), 6, casse=2 if (i + (s > 0)) % 3 == 0 else 0)
    V = (('#3a4cff', '#38d8ff', 1), ('#7a3cff', '#ff4fa8', 2), ('#2f8a6a', '#58f07a', 3))
    for i in range(5):
        z = (ZP[i] + ZP[i + 1]) / 2; w = ZP[i + 1] - ZP[i] - 1.5
        for s in (-1, 1):
            c0, c1, gr = V[(i + (s > 0)) % 3]; [P('vitrail', (s * 15.75, .5, z + d), -90 * s, c0=c0, c1=c1, graine=gr, solide=False) for d in ((-w / 4, w / 4) if w > 9 else (0,))]; F.boite((s * 15.7, .25, z), (.7, .5, w), 'pierre', nuance(MARB2, .8), .05); m.bloc((s * 16., 4, z), (.5, 8, w)); arc_brise(F, (s * 15.7, 6.4, z - w / 2), (s * 15.7, 6.4, z + w / 2), 3.9, .55, nuance(MARB2, .9), 7)
    # ── porte sud ──
    for s in (-1, 1): F.boite((s * 4.2, 4.5, -.3), (1.5, 9, 1.6), 'pierre', nuance(MARB2, .8), .07); m.bloc((s * 4.2, 3, -.3), (1.5, 6, 1.6)); [F.boite((s * 9.9, y, -.2), (9.8, 1.9, .8), 'pierre', nuance(MARB, g.uniform(.7, .95)), .06) for y in (.9, 2.8, 4.7)]; m.bloc((s * 9.9, 3, -.2), (9.9, 6, .8)); crane(F, (s * 4.2, 9.6, .1), .8, (0, 0, 0), OS, 12); P('main_os', (s * 7.6, 5.6, -.1), -20 * s, h=4., graine=3 + s, solide=False)
    arc_brise(F, (-4.2, 8.4, -.3), (4.2, 8.4, -.3), 4., 1.1, nuance(MARB2, .9), 9); P('oeil', (0, 10.9, .5), 0, 2.2, solide=False)
    # ── trône ──
    for i in range(5): F.boite((0, .16 + .32 * i, 61.6 + .53 * i), (20 - i * 1.6, .32, 10.2 - i * 1.1), 'pierre', nuance(MARB2, .7 + .07 * i), .04); m.bloc((0, .16 + .32 * i, 61.6 + .53 * i), (20 - i * 1.6, .32, 10.2 - i * 1.1)); F.boite((0, .33 + .32 * i, 56.53 + 1.08 * i), (19.8 - i * 1.6, .03, .06), 'metal', OR_, .004, lueur=.15)
    P('trone', (0, 1.6, 63.6), 180); P('rosace', (0, 10.6, 67.2), 180, solide=False); m.bloc((0, 4, 66.6), (32, 8, .6)); F.boite((0, 1.2, 66.7), (32, 2.6, .9), 'pierre', nuance(MARB, .7), .06)
    for s in (-1, 1): [F.boite((s * x, h / 2, 66.8), (2.6, h, 1.), 'pierre', nuance(MARB, g.uniform(.62, .9)), .07) for x, h in ((14.6, 6.), (12, 8.4), (9.4, 11.))]; P('main_os', (s * 12.4, -.2, 62.6), -40 * s, h=5.6, graine=5 + s); P('tas_os', (s * 7.4, 1.6, 64.2), 40 * s, 1.8, graine=1, n=14, solide=False)
    for x, z, e, s in ((-13, 2.6, 1.6, 0), (13.4, 15, 1.4, 1), (-13.6, 23.8, 1.5, 2), (13, 36, 1.7, 3), (-13, 45, 1.5, 4), (12.6, 51.6, 1.6, 0), (-6.2, 2.2, 1., 1), (6.4, 44.4, 1.1, 2)): P('tas_os', (x, 0, z), g.uniform(0, 360), e, graine=s, n=14, solide=False)
    for x, z, im, l in ((-4, 12, 'griffes', 2.6), (5.4, 27, 'encre2', 2.4), (-6, 33, 'fissure', 3.2), (2.6, 46, 'griffes', 3.), (-2, 53, 'encre0', 2.8), (10.6, 8, 'encre1', 2.2), (11.4, 48, 'fissure', 3.)): P('decalque', (x, .022, z), (-90, g.uniform(0, 360), 0), img=im, l=l, solide=False)
    # ── piste ──
    ds = 1.5; W = 3.9; us = (-W - .35, -W, -2.2, 0, 2.2, W, W + .35)
    def bout(s0, s1):
        n = max(2, int((s1 - s0) / ds)); V, C, D, E_ = [], [], [], []
        for i in range(n + 1):
            s = s0 + (s1 - s0) * i / n; x, y, z, an, dv = piste(s); nx, nz = -math.sin(an), math.cos(an); co = np.array(coul(COTES[cote_de(s)]), float); jag = g.uniform(-.25, .25, 2) if i in (0, n) else (0, 0)
            V.append([(x + nx * u + math.cos(an) * jag[k % 2], y - .16 * dv * u + (-.12 if abs(u) > W else 0), z + nz * u + math.sin(an) * jag[k % 2]) for k, u in enumerate(us)]); b = np.array(coul('#6f6894'), float) * g.uniform(.72, 1.08); C.append([b * .7 if abs(u) > W else b * (.86 + .14 * (u == 0)) + co * .06 for u in us]); ep = g.uniform(.9, 1.7); D.append([(x + nx * u * k, y - .16 * dv * u * k - h, z + nz * u * k) for u, k, h in ((-W - .35, 1, .12), (-W, .92, ep * .6), (0, .5, ep * 1.7), (W, .92, ep * .6), (W + .35, 1, .12))]); E_.append([np.array(coul(ENC), float) * 1.6] * 5)
        k = len(us); grand(m, np.array(V).reshape(-1, 3), grille_tri(n + 1, k, False, inv=True), 'dalle', np.array(C).reshape(-1, 3), True, True, Z['piste']); grand(m, np.array(D).reshape(-1, 3), grille_tri(n + 1, 5, False), 'roche', np.array(E_).reshape(-1, 3), False, False, Z['piste']); m.z = Z['piste']
        for c in range(4):
            for sg in (-1, 1):
                Q = []
                for i in range(n + 2):
                    s = s0 + (s1 - s0) * min(i, n) / n
                    if i <= n and cote_de(s) == c: x, y, z, an, dv = piste(s); Q.append((x - math.sin(an) * sg * (W - .12), y - .16 * dv * sg * (W - .12) + .03, z + math.cos(an) * sg * (W - .12)))
                    else: len(Q) > 1 and m.fixe.tube(Q, .06, 4, 'uni', COTES[c], lueur=1.); Q = []
    a = -5.
    for s, l in TROUS: bout(a, s); a = s + l
    bout(a, LONG); s = 6.
    while s < LONG - 6:
        x, y, z, an, dv = piste(s)
        if s > 12 and not any(t - 2 < s < t + l + 2 for t, l in TROUS): [P('cote_garde', (x - math.sin(an) * sg * (W + .15), y - .16 * dv * sg * W, z + math.cos(an) * sg * (W + .15)), -math.degrees(an) + (90 if sg > 0 else -90), g.uniform(.85, 1.2), c=COTES[cote_de(s)], solide=False) for sg in (-1, 1)]
        s += 7.4
    for s in (30, 84, 150, 205, 262, 318, 380, 440, 500, 560, 625): x, y, z, an, dv = piste(s); P('cage_arche', (x, y - .1, z), -math.degrees(an) - 90, solide=False)
    for s in (52, 128, 190, 240, 300, 360, 415, 475, 530, 600, 655): x, y, z, an, dv = piste(s); o = 7.8; P('main_os', (x + math.sin(an) * o, y - 5, z - math.cos(an) * o), -math.degrees(an) + g.uniform(-30, 30), h=float(g.choice([6., 7.5])), graine=int(g.integers(3)), solide=False)
    x, y, z, an, dv = piste(LONG); ca, sa = math.cos(an), math.sin(an); fx, fz = x + ca * 8, z + sa * 8; ile(m, fx, y, fz, 8.6, 2.7, 9, .06, .7, plat=6, zone=Z['piste']); m.z = Z['piste']
    m.repere('sortie', (fx, y, fz), 90 - math.degrees(an), hors=True); m.repere('sortie_porte', (x + ca * 14.4, y, z + sa * 14.4), 270 - math.degrees(an), hors=True); arc_brise(m.fixe, (x + ca * 14.6 - sa * 2.8, y - .3, z + sa * 14.6 + ca * 2.8), (x + ca * 14.6 + sa * 2.8, y - .3, z + sa * 14.6 - ca * 2.8), 5.6, 1., MARB2, 9)
    # ── mer d'encre et lointains ──
    n = 26; xs = np.linspace(-34, 34, n); zs = np.linspace(-20, 84, n + 8); grand(m, np.array([(x, -43 + .7 * math.sin(x * .5 + z * .23) + .5 * math.sin(z * .7 - x * .2), z) for x in xs for z in zs]), grille_tri(n, n + 8, False, inv=True), 'encre', '#1a1330', True, False, Z['piste'])
    for i in range(16): m.z = Z['piste']; P('main_os', (g.uniform(-14, 14), -45.5, g.uniform(2, 62)), g.uniform(0, 360), h=float(g.choice([9., 12.])), graine=int(g.integers(3)), solide=False)
    for i in range(10): ile(m, g.uniform(-10, 10), g.uniform(-34, -18), g.uniform(6, 60), g.uniform(1.2, 3.4), i * .9, g.uniform(4, 8), .05, .9, solide=False, zone=Z['piste'])
    for x, y, z, r, e in ((0, -20, 8, 0, 5.), (2, -29, 34, 60, 6.5), (-3, -24, 56, 180, 5.5), (29, 8, 10, -90, 2.4), (30, 13, 34, -90, 3.2), (29, 6, 58, -90, 2.2), (-29, 9, 14, 90, 2.6), (-30, 14, 40, 90, 3.4), (-29, 5, 60, 90, 2.2), (-12, 16, -12, 0, 2.6), (12, 13, -13, 0, 2.)): P('oeil', (x, y, z), r, e, solide=False)
    # ── lumières ──
    m.lampe((10, 40, 20), '#7f8cff', .10, 'vide', 'soleil', r=.02, dir=(-.35, -1, .25))
    for z in (9, 30, 50): m.lampe((0, 15.5, z), '#8f9cff', 48, 'vide', 'spot', r=.4, dir=(0, -1, 0), cone=78, portee=24)
    for s in (-1, 1):
        for i, c in enumerate(('#38d8ff', '#a24cff', '#38d8ff', '#58f07a', '#a24cff')): m.lampe((s * 14.9, 4.8, (ZP[i] + ZP[i + 1]) / 2), c, 3.2, 'vide', r=.6, portee=9)
        for x, z in VASQ: x * s > 0 and m.lampe((x, 2.3, z), '#ffcf7a', 26, 'or', r=.25, portee=19)
        m.lampe((s * 6.4, 5.5, 58), '#ffc27a', 22, 'or', r=.3, portee=17)
    m.lampe((0, 14, 32), '#ffe0a4', 150, 'or', 'spot', r=.6, dir=(0, -1, 0), cone=100, portee=26); m.lampe((0, 14, 8), '#ffe0a4', 80, 'or', 'spot', r=.6, dir=(0, -1, 0), cone=90, portee=24)
    m.lampe((0, 10.6, 65.6), '#ff4a30', 26, 'vide', r=.8, portee=22); m.lampe((0, 10.6, 65), '#ff3a24', 170, 'rouge', r=1., portee=44); [m.lampe((s * 12, 9, z), '#ff4a30', 38, 'rouge', r=.6, portee=22) for s in (-1, 1) for z in (12, 32, 50)]
    [m.lampe((0, 7, z), '#38f0ff', 44, 'cyan', r=.5, portee=24) for z in (2, 22, 42)]
    for s in np.arange(14, LONG, 26.): x, y, z, an, dv = piste(s); m.lampe((x, y + 5.2, z), mel(COTES[cote_de(s)], '#ffffff', .22), 34, 'vide', r=.3, portee=18)
    m.lampe((fx, piste(LONG)[1] + 7, fz), '#ffe0a0', 30, 'vide', r=.4, portee=20); m.lampe((0, -16, 30), '#ff3a24', 60, 'vide', r=2., portee=34)
    # ── repères ──
    m.repere('depart', (0, 0, 5), 0); m.repere('milieu', (0, 0, 30), 0, hors=True); m.repere('trone', (0, 1.6, 60.6), 180, hors=True); m.repere('fond', (0, 0, 50), 0, hors=True); m.repere('piste', (0, -1.3, -8), 90, hors=True)
    for i, (x, z) in enumerate(VASQ): m.repere(f'vasque{i}', (x, 0, z), 0, hors=True)
    for a in (dict(nom='vasque_or', f='vasque'), dict(nom='flamme', f='flamme_or'), dict(nom='panneau', f='panneau_vide'), dict(nom='dalle_large', f='grande_dalle'), dict(nom='main_vide', f='main_vide'), dict(nom='disque', f='disque_or'), dict(nom='crocs', f='crocs'), dict(nom='couronne', f='couronne'), dict(nom='tentacule', f='tentacule_dresse'), dict(nom='chevrons', f='chevrons'), dict(nom='pixel', f='dalle_pixel'), dict(nom='oeil_vif', f='oeil'), dict(nom='portail', f='portail_aurore'), dict(nom='pan_pilier', f='colonne', h=4.4, r=1., casse=1, col=MARB2)): n, f = a.pop('nom'), a.pop('f'); P.cle(f, _nom=n, **a)
    import cuisson; vrai = cuisson.praticable
    def praticable(M, ct, mn, mx, *r):
        T = []
        for z0, z1 in ((16.8, 22.2), (37.8, 43.2)): a, b, c, d = (-15.4, 0., z0), (15.4, 0., z0), (15.4, 0., z1), (-15.4, 0., z1); T += [(a, c, b), (a, d, c)]
        return vrai(M, np.concatenate([np.asarray(ct), np.array(T, dtype=np.asarray(ct).dtype)]), mn, mx, *r)
    cuisson.praticable = praticable; m.cuire(apercu='apercu' in sys.argv)
if __name__ == '__main__':
    if 'vide' in sys.argv: royaume()
    else: domaine()
