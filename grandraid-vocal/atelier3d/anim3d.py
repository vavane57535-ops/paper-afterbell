"""Les mouvements 3D, 30 images/s. Un bras = direction du bras + direction de l'avant-bras (donc toujours des arcs) ; la main suit l'avant-bras
avec un peu de retard et ne peut pas plier plus que ne le ferait un vrai poignet ; les doigts s'ouvrent l'un après l'autre.
Chaque partie du corps a son retard et son ressort : le bassin part, puis le buste, la tête, le bras, la main, les doigts."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator
IPS = 30; PLI = 34.                                                            # pli maximal du poignet (degrés)
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
# canal : (taille, retard en s, vivacité, amortissement)
CAN = dict(bas=(3, 0, 13, .85), pen=(1, 0, 13, .8), av=(1, .01, 13, .8), tor=(1, .02, 12, .75), gen=(1, 0, 14, .8), resp=(1, 0, 14, 1), tete=(3, .05, 13, .68), to=(3, .04, 13, .8), reg=(2, -.06, 30, 1), src=(1, 0, 20, .8), sri=(1, 0, 20, .8), pup=(1, 0, 26, .8), her=(1, .03, 16, .5))
for k_ in 'DG': CAN.update({'ep' + k_: (1, .02, 15, .8), 'U' + k_: (3, .03, 15, .78), 'F' + k_: (3, .06, 15, .66), 'H' + k_: (3, .09, 12.5, .55), 'P' + k_: (3, .05, 13, .85), 'o' + k_: (5, .05, 17, .75), 'e' + k_: (5, .05, 17, .85)})
DOIGT = np.array([.05, .03, .01, 0., .02])
# mains : ouverture de chaque doigt (index, majeur, annulaire, auriculaire, pouce) et angle qui les resserre
MAINS = dict(poing=((.0, 0, 0, 0, 0), (0,) * 5), molle=((.62, .52, .46, .50, .45), (-10, -3, 3, 9, 0)), ouverte=((.97, .92, .90, .93, .85), (-14, -4, 4, 13, 0)), tendue=((1.05, 1.03, 1.03, 1.05, 1.02), (0,) * 5), pouce=((.0, 0, 0, 0, 1.), (0, 0, 0, 0, 12)), pointe=((1., .06, 0, 0, .12), (-34, 0, 0, 0, 0)), crispee=((.80, .74, .74, .80, .8), (-4, 0, 0, 4, 0)))

class Anim:
    CAN = CAN
    def __init__(s, bras):
        """bras = {côté: dict(S épaule, l1, l2, U, F, H, P au repos)}"""
        s.b = bras; s.cal = {n: np.zeros(c[0]) for n, c in s.CAN.items()}; s.cal['pup'][:] = 1
        for k, b in bras.items():
            for n in 'UFHP': s.cal[n + k] = np.array(b[n], float)
            s.cal['o' + k] = np.array((.06, .03, .0, .03, .05)); s.cal['e' + k] = np.zeros(5)
        s.S = {}; s.boucles = set(); s.gestes = []; s.construit()
    def br(s, k, W, H=None, P=None, main=None, coude=None, ep=None):
        """Pose d'un bras : où est le poignet, où vont les doigts, où regarde la paume."""
        b = s.b[k]; x = 1 if k == 'D' else -1; f = np.array((x, 1, 1)); W = np.array(W) * f; d = W - b['S']; D = np.linalg.norm(d); l1, l2 = b['l1'], b['l2']; D = min(D, (l1 + l2) * .985); u = unit(d); W = b['S'] + u * D; a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(l1 * l1 - a * a, 1e-6)); g = np.array(coude or (.7, .55, -.6)) * f; g = unit(g - (g @ u) * u); E = b['S'] + u * a + g * h
        o = {'U' + k: unit(E - b['S']), 'F' + k: unit(W - E)}; o['H' + k] = unit(np.array(H) * f) if H else o['F' + k].copy()
        if P: o['P' + k] = unit(np.array(P) * f)
        if main: o['o' + k], o['e' + k] = (np.array(v, float) for v in MAINS[main])
        if ep is not None: o['ep' + k] = ep
        return o
    def suite(s, T, cles, depart=None, fin=True, souffle=1., vie=1., graine=1, vif=1., arrive=None):
        """Une prise : cles = [(temps d'arrivée, durée du mouvement, pose)] ; part du repos (ou de `depart`) et y revient."""
        n = round(T * IPS); t = np.arange(n) / IPS; R = {}; al = np.random.default_rng(graine); H = 6; tf = np.arange(-H * 6, n * H) / (IPS * H); dt = 1 / (IPS * H)
        for c, (dim, ret, w, z) in s.CAN.items():
            w, ret = w * vif, ret / vif; v0 = np.array((depart or s.cal)[c], float); K = [(-1., v0)]; av = v0
            for a, d, p in cles:
                if c not in p: continue
                v = np.broadcast_to(np.asarray(p[c], float), (dim,)).astype(float); d0 = a - d
                if d0 > K[-1][0] + .04: K.append((d0, av - .06 * (v - av)))
                K.append((max(a, K[-1][0] + .05), v)); av = v
            if fin and len(K) > 1: a = T - .40; d0 = a - .46; K += ([(d0, av - .05 * (s.cal[c] - av))] if d0 > K[-1][0] + .04 else []) + [(max(a, K[-1][0] + .1), s.cal[c])]
            K.append((T + 2, K[-1][1])); x, y = np.array([k[0] for k in K]), np.array([k[1] for k in K]); cb = PchipInterpolator(x, y)
            r = ret + (DOIGT / vif if c[0] == 'o' else 0); but = np.stack([cb(tf - (r[i] if np.ndim(r) else r))[:, i] for i in range(dim)], 1) if np.ndim(r) else cb(tf - r)
            q = but[0].copy(); v = np.zeros(dim); S = []
            for i, b in enumerate(but):
                v += ((b - q) * w * w - 2 * z * w * v) * dt; q = q + v * dt
                if i >= H * 6 and (i - H * 6) % H == 0: S.append(q)
            R[c] = np.array(S)
        # rien n'est jamais figé : respiration et petites variations lentes, nulles aux deux bouts
        f = np.minimum(1, np.minimum(t, (n / IPS - t) if fin else 9) / .35); f = f * f * (3 - 2 * f); m = max(1, round(T / 2.)); R['resp'][:, 0] += souffle * np.sin(2 * np.pi * m * t / T)
        for c, a in dict(tete=1.1, bas=.008, UD=.03, UG=.03, FD=.045, FG=.045, HD=.05, HG=.05, oD=.03, oG=.03).items():
            dim = s.CAN[c][0]; ph = al.random((3, dim)) * 6.28; fr = np.array([.55, .9, 1.45])[:, None]; R[c] = R[c] + vie * a * f[:, None] * (np.sin(2 * np.pi * fr[:, :, None] * t + ph[:, :, None]) * np.array([.6, .3, .2])[:, None, None]).sum(0).T
        if fin:                                                                # finit exactement sur la pose calme
            g = np.clip((n - 1 - np.arange(n)) / 7., 0, 1); g = (g * g * (3 - 2 * g))[:, None]
            for c in R:
                if c != 'resp': R[c] = s.cal[c] + (R[c] - s.cal[c]) * g
        if arrive:
            g = np.clip((np.arange(n) - (n - 6)) / 6., 0, 1); g = (g * g * (3 - 2 * g))[:, None]
            for c in R: R[c] = R[c] + (arrive[c] - R[c]) * g
        return R
    def boucle(s, T, base, ondes, n=None):
        """Mouvement sans fin autour d'une pose : ondes = {canal: [(amplitude, tours, phase)]}, toutes les ondes valent 0 au début."""
        n = n or round(T * IPS); a = 2 * np.pi * np.arange(n) / n; R = {c: np.repeat(np.array(base[c], float)[None], n, 0) for c in s.CAN}
        for c, L in ondes.items():
            for am, k, ph in L: R[c] = R[c] + np.outer(np.sin(k * a + ph) - math.sin(ph), np.broadcast_to(np.asarray(am, float), (s.CAN[c][0],)))
        return R
    def pose(s, *d): r = {c: v.copy() for c, v in s.cal.items()}; [r.update({c: np.broadcast_to(np.asarray(v, float), (s.CAN[c][0],)).astype(float) for c, v in x.items()}) for x in d]; return r
    def construit(s):
        b = s.br; S = s.S
        hanche = {**b('G', (.47, -.10, -1.13), H=(-.35, -.55, -.75), P=(-.75, .35, -.3), main='poing', coude=(1., .45, .1)), 'epG': .2}
        S['repos'] = s.boucle(4., s.cal, dict(resp=[(1., 2, 0)], bas=[((.022, 0, 0), 1, 0), ((0, 0, -.006), 2, .4)], pen=[(-.9, 1, 0)], tor=[(1.6, 1, .5)], gen=[(.10, 1, 0), (.05, 2, .4)], tete=[((3.4, 0, 0), 1, -.7), ((0, 1.1, .9), 2, .6), ((1.2, .5, 1.1), 1, 1.2)], reg=[((.9, 0), 1, -.3), ((.5, .3), 2, 1.)], UD=[((.022, -.02, .012), 2, -.5), ((.02, .02, 0), 1, .3)], UG=[((-.022, -.02, .012), 2, -.6), ((.02, -.02, 0), 1, .5)], FD=[((.03, -.035, 0), 2, -.9), ((.02, .03, 0), 1, 0)], FG=[((-.03, -.035, 0), 2, -1.), ((.02, -.03, 0), 1, .2)], HD=[((.04, -.05, 0), 2, -1.3)], HG=[((-.04, -.05, 0), 2, -1.4)], oD=[((.05, .05, .04, .06, .03), 2, -1.2)], oG=[((.05, .05, .04, .06, .03), 2, -1.5)], src=[(.10, 1, .4)])); s.boucles.add('repos')
        g = lambda nom, T, cles, **k: (S.__setitem__(nom, s.suite(T, cles, graine=len(S) + 3, **k)), s.gestes.append(nom))
        PAUME = dict(P=(-.35, -.35, .85), main='molle')                         # paume vers le haut, doigts souples
        g('discute', 3.6, [(.42, .36, {**b('D', (.66, -.44, -1.02), H=(.35, -.85, .25), **PAUME), **b('G', (.54, -.24, -1.20), H=(.2, -.8, -.3), P=(-.7, 0, .6), main='molle'), 'bas': (.03, 0, -.02), 'gen': .25, 'av': 2.5, 'tor': -5, 'tete': (5, -2, 3), 'src': .35}),
            (.78, .28, {**b('D', (.74, -.52, -.90), H=(.5, -.8, .35), P=(-.3, -.5, .8), main='ouverte'), 'bas': (.04, 0, .01), 'gen': 0, 'tete': (8, -5, 4), 'src': .7, 'epD': .25}), (1.04, .22, {**b('D', (.70, -.50, -1.06), H=(.45, -.85, .05), **PAUME), 'bas': (.03, 0, -.035), 'gen': .35, 'tete': (6, 5, 2), 'src': .2, 'epD': 0}),
            (1.52, .40, {**b('G', (.68, -.46, -.96), H=(.45, -.8, .35), P=(-.3, -.4, .85), main='ouverte'), **b('D', (.56, -.30, -1.20), H=(.2, -.8, -.3), P=(-.7, 0, .6), main='molle'), 'bas': (-.045, 0, 0), 'gen': 0, 'tor': 6, 'pen': 1.5, 'tete': (-9, -4, -4), 'reg': (-1.5, 0), 'src': .5, 'epG': .25}), (1.82, .24, {**b('G', (.62, -.46, -1.08), H=(.4, -.85, .0), **PAUME), 'bas': (-.04, 0, -.035), 'gen': .35, 'tete': (-6, 5, -3), 'src': .2, 'epG': 0}),
            (2.34, .42, {**b('D', (.76, -.44, -.96), H=(.65, -.65, .45), P=(-.2, -.5, .85), main='ouverte'), **b('G', (.74, -.42, -.98), H=(.65, -.65, .45), P=(-.2, -.5, .85), main='ouverte'), 'bas': (0, 0, .015), 'gen': 0, 'tor': 0, 'pen': 0, 'av': -1, 'tete': (3, -5, 5), 'reg': (0, 0), 'src': .9, 'epD': .4, 'epG': .4}), (2.66, .24, {**b('D', (.72, -.46, -1.08), H=(.6, -.75, .1), **PAUME), **b('G', (.70, -.44, -1.10), H=(.6, -.75, .1), **PAUME), 'bas': (0, 0, -.03), 'gen': .3, 'av': 2, 'tete': (4, 4, 2), 'src': .3, 'epD': 0, 'epG': 0})])
        g('explique', 2.9, [(.46, .38, {**b('D', (.92, -.38, -.68), H=(.42, -.25, .87), P=(-.35, -.9, -.1), main='ouverte', coude=(.9, .2, -.7), ep=.3), **hanche, 'bas': (-.035, 0, 0), 'pen': -1.5, 'tor': -6, 'tete': (6, -4, 4), 'src': .6}), (.84, .30, {**b('D', (.96, -.40, -.78), H=(.68, -.3, .67), P=(-.3, -.85, .3), main='ouverte', coude=(.9, .2, -.7)), 'tete': (9, 4, 1), 'bas': (-.03, 0, -.03), 'gen': .3, 'src': .2}),
            (1.22, .32, {**b('D', (.89, -.42, -.64), H=(.34, -.3, .89), P=(-.3, -.95, 0), main='ouverte', coude=(.9, .2, -.7)), 'tete': (3, -5, 5), 'bas': (-.04, 0, .005), 'gen': 0, 'src': .8}), (1.60, .30, {**b('D', (.94, -.42, -.84), H=(.77, -.45, .45), P=(-.25, -.7, .6), main='ouverte', coude=(.9, .2, -.7)), 'tete': (9, 4, 0), 'bas': (-.02, 0, -.03), 'gen': .3, 'src': .2}), (1.95, .28, {**b('D', (.80, -.46, -.86), H=(.7, -.6, .3), **PAUME), 'tete': (7, 0, 3), 'gen': .1})])
        g('pouce', 2.5, [(.30, .24, {**b('D', (.50, -.34, -1.18), H=(-.2, -.9, -.2), P=(-.9, .2, .1), main='poing'), 'bas': (.02, 0, -.045), 'gen': .5, 'av': 3, 'tete': (2, 6, -2), 'src': -.3}), (.58, .26, {**b('D', (.64, -.60, -.80), H=(-.55, -.72, .22), P=(-.72, .62, -.1), main='pouce', coude=(.8, .2, -.8), ep=.25), **hanche, 'bas': (.03, 0, .02), 'gen': 0, 'av': -1.5, 'pen': 1.5, 'tor': -9, 'tete': (8, -6, -6), 'src': .7}), (.92, .24, {**b('D', (.64, -.58, -.90), H=(-.55, -.75, .05), P=(-.72, .62, -.1), main='pouce', coude=(.8, .2, -.8)), 'tete': (7, 3, -5), 'gen': .2, 'bas': (.03, 0, -.02), 'src': .2}), (1.22, .24, {**b('D', (.66, -.62, -.82), H=(-.55, -.72, .2), P=(-.72, .62, -.1), main='pouce', coude=(.8, .2, -.8)), 'tete': (9, -3, -7), 'gen': 0, 'bas': (.035, 0, .01), 'src': .5}), (1.62, .3, {'tete': (6, 1, -5)})])
        g('pointe', 2.4, [(.28, .22, {**b('D', (.46, -.20, -.98), H=(.3, -.85, .3), P=(-.5, .1, -.85), main='poing', coude=(1., .5, .1)), 'bas': (-.03, 0, -.02), 'gen': .25, 'pen': -2, 'tor': 8, 'tete': (-2, 2, 2), 'src': -.3}), (.54, .22, {**b('D', (.92, -.56, -.72), H=(.78, -.6, .15), P=(-.2, -.1, -.95), main='pointe', coude=(.5, .5, -.9), ep=.3), **hanche, 'bas': (.05, 0, .01), 'gen': 0, 'pen': 2.5, 'av': 2, 'tor': -10, 'tete': (10, -3, 2), 'reg': (1.5, 0), 'src': -.5}), (.90, .24, {**b('D', (.84, -.52, -.86), H=(.78, -.6, -.05), P=(-.2, -.1, -.95), main='pointe', coude=(.5, .5, -.9)), 'tete': (8, 5, 0), 'bas': (.045, 0, -.025), 'gen': .25}), (1.20, .22, {**b('D', (.93, -.56, -.70), H=(.78, -.58, .2), P=(-.2, -.1, -.95), main='pointe', coude=(.5, .5, -.9)), 'tete': (11, -3, 3), 'bas': (.055, 0, .01), 'gen': 0, 'src': -.2}), (1.55, .3, {**b('D', (.88, -.54, -.76), H=(.78, -.6, .1), P=(-.2, -.1, -.95), main='pointe', coude=(.5, .5, -.9)), 'tete': (8, 0, 1)})])
        g('hausse', 2.5, [(.26, .22, {'bas': (0, 0, -.04), 'gen': .45, 'av': 3, 'tete': (2, 5, 0), 'src': -.2, **b('D', (.58, -.30, -1.20), H=(.2, -.8, -.3), P=(-.7, 0, .6), main='molle'), **b('G', (.58, -.30, -1.20), H=(.2, -.8, -.3), P=(-.7, 0, .6), main='molle')}), (.62, .32, {**b('D', (.80, -.36, -.92), H=(.85, -.35, .45), P=(-.25, -.35, .9), main='ouverte', coude=(.3, .5, -.9), ep=1.), **b('G', (.80, -.36, -.92), H=(.85, -.35, .45), P=(-.25, -.35, .9), main='ouverte', coude=(.3, .5, -.9), ep=1.), 'bas': (0, 0, .02), 'gen': 0, 'av': -2, 'tete': (3, -3, 11), 'to': (0, 0, -.03), 'src': 1.1, 'reg': (0, .8)}), (1.15, .36, {**b('D', (.84, -.38, -.97), H=(.88, -.4, .3), P=(-.25, -.3, .9), main='ouverte', coude=(.3, .5, -.9), ep=.85), **b('G', (.84, -.38, -.97), H=(.88, -.4, .3), P=(-.25, -.3, .9), main='ouverte', coude=(.3, .5, -.9), ep=.85), 'tete': (-5, -1, 7), 'reg': (-1, .3), 'src': .8}), (1.55, .3, {**b('D', (.72, -.38, -1.12), H=(.6, -.7, -.1), P=(-.6, -.1, .75), main='molle', ep=0.), **b('G', (.72, -.38, -1.12), H=(.6, -.7, -.1), P=(-.6, -.1, .75), main='molle', ep=0.), 'bas': (0, 0, -.02), 'gen': .2, 'tete': (0, 3, 2), 'to': (0, 0, 0), 'src': .2, 'reg': (0, 0)})])
        g('hoche', 2.3, [(.34, .28, {**hanche, 'bas': (-.045, 0, 0), 'pen': -2, 'tete': (4, 9, 2), 'src': -.1, **b('D', (.60, -.22, -1.24), H=(.3, -.6, -.7), P=(-.85, 0, .3), main='molle')}), (.58, .2, {'tete': (5, -6, 3), 'src': .5, 'bas': (-.04, 0, .01)}), (.84, .2, {'tete': (3, 9, 1), 'src': 0, 'bas': (-.045, 0, -.012)}), (1.08, .2, {'tete': (6, -4, 3), 'src': .45, 'bas': (-.04, 0, .005), **b('D', (.64, -.36, -1.12), H=(.3, -.85, -.1), P=(-.6, -.1, .7), main='molle')}), (1.34, .2, {'tete': (4, 6, 1), 'src': .1}), (1.6, .24, {'tete': (4, -1, 2), 'src': .2})])
        g('tourne', 2.8, [(.44, .36, {'tete': (-28, -2, -5), 'reg': (-3.5, 0), 'tor': 9, 'bas': (-.05, 0, -.01), 'pen': 2, 'gen': .15, 'src': .4, **b('D', (.56, -.30, -1.22), H=(.2, -.8, -.4), P=(-.8, 0, .5), main='molle'), **b('G', (.66, -.06, -1.28), H=(.4, -.3, -.85), P=(-.8, -.1, -.3), main='molle')}), (.95, .3, {'tete': (-25, 3, -3), 'src': .1}), (1.42, .44, {'tete': (17, -3, 5), 'reg': (2.5, 0), 'tor': -9, 'bas': (.055, 0, 0), 'pen': -2, 'gen': 0, 'src': .6, **b('D', (.72, -.42, -1.02), H=(.6, -.7, .2), P=(-.4, -.3, .8), main='ouverte'), **b('G', (.54, -.24, -1.24), H=(.2, -.7, -.5), P=(-.8, 0, .4), main='molle')}), (1.85, .3, {'tete': (13, 3, 3), 'src': .3, **b('D', (.70, -.42, -1.12), H=(.55, -.8, -.05), **PAUME)})])
        # --- il parle, tout simplement : de petits mouvements, les grands gestes restent rares
        g('parle1', 3.6, [(.50, .44, {**b('D', (.60, -.38, -1.16), H=(.30, -.88, .05), **PAUME), 'bas': (.02, 0, -.006), 'tor': -3, 'tete': (5, 2, 2), 'src': .2}), (.92, .30, {**b('D', (.64, -.43, -1.07), H=(.38, -.85, .22), **PAUME), 'tete': (7, -2, 3), 'src': .45, 'gen': .05}), (1.24, .26, {**b('D', (.61, -.40, -1.14), H=(.34, -.88, .05), **PAUME), 'tete': (6, 3, 1), 'gen': .18, 'src': .2}), (1.78, .40, {**b('D', (.67, -.40, -1.10), H=(.46, -.82, .16), P=(-.25, -.42, .85), main='ouverte'), 'tete': (-3, -1, -3), 'reg': (-.8, .2), 'bas': (-.01, 0, 0), 'gen': .05, 'src': .5}), (2.30, .36, {**b('D', (.60, -.36, -1.19), H=(.28, -.84, -.12), P=(-.55, -.2, .75), main='molle'), 'tete': (2, 2, 1), 'reg': (0, 0), 'src': .2})])
        g('parle2', 3.3, [(.46, .40, {**b('G', (.58, -.32, -1.18), H=(.26, -.86, -.06), P=(-.5, -.2, .8), main='molle'), 'bas': (-.03, 0, 0), 'tor': 4, 'pen': 1, 'tete': (-6, 1, -3), 'src': .3}), (.96, .34, {**b('G', (.63, -.38, -1.10), H=(.36, -.84, .14), **PAUME), 'tete': (-3, -3, -1), 'src': .5}), (1.34, .30, {**b('G', (.60, -.35, -1.16), H=(.32, -.86, .0), **PAUME), 'tete': (-5, 3, -2), 'gen': .16, 'src': .15}), (1.95, .42, {**b('G', (.56, -.26, -1.22), H=(.2, -.8, -.34), P=(-.7, 0, .55), main='molle'), 'bas': (.01, 0, -.004), 'tete': (6, -1, 3), 'gen': .04, 'tor': 0, 'src': .4}), (2.40, .30, {'tete': (4, 2, 1), 'src': .1})])
        g('parle3', 3.0, [(.44, .36, {'tete': (6, -3, 4), 'src': .5, 'bas': (.025, 0, 0), 'tor': -2, 'epD': .12}), (.82, .28, {'tete': (4, 4, 2), 'src': .1, 'gen': .16, 'epD': 0}), (1.30, .36, {**b('D', (.58, -.32, -1.22), H=(.24, -.82, -.28), P=(-.65, -.05, .6), main='molle'), **b('G', (.58, -.28, -1.23), H=(.24, -.80, -.32), P=(-.65, -.05, .6), main='molle'), 'tete': (-5, -2, -4), 'bas': (-.015, 0, 0), 'gen': .05, 'src': .45, 'epD': .15, 'epG': .15}), (1.76, .32, {'tete': (-2, 3, -1), 'src': .1, 'epD': 0, 'epG': 0}), (2.15, .30, {'tete': (3, -1, 2), 'src': .3})])
        # --- terreur : mains sur la tête, yeux écarquillés, tout le corps tremble
        tete = dict(main='crispee', coude=(1., .25, -.35), ep=1.)
        peur = s.pose(b('D', (.74, .02, -.12), H=(-.45, -.25, .85), P=(-.85, -.1, -.45), **tete), b('G', (.74, .02, -.12), H=(-.45, -.25, .85), P=(-.85, -.1, -.45), **tete), {'bas': (-.03, .05, -.035), 'gen': .55, 'av': -5, 'tete': (-9, -9, -3), 'to': (0, -.02, .085), 'src': 1.5, 'sri': 1., 'pup': .46, 'her': 1., 'resp': 1.2})
        S['crie_debut'] = s.suite(.50, [(.07, .07, {'bas': (.01, 0, -.08), 'gen': .8, 'av': 4, 'tete': (4, 8, 0), 'src': .9, 'sri': .3, 'pup': .7, **b('D', (.56, -.10, -1.20), main='molle'), **b('G', (.56, -.10, -1.20), main='molle')}), (.22, .15, peur)], fin=False, souffle=0, vie=0, vif=1.85, arrive=peur)
        S['crie'] = s.boucle(.8, peur, dict(bas=[((.010, 0, .006), 7, 0), ((.012, 0, -.010), 2, 0)], gen=[(.10, 5, .5)], av=[(.8, 3, 0), (.7, 1, .4)], pen=[(.9, 6, .6)], tete=[((1.6, .9, 1.5), 7, 0), ((1.2, 1.1, .8), 5, 1.4), ((2., 1.5, 1.), 1, .3)], to=[((.006, 0, .006), 9, 0)], UD=[((.02, 0, .03), 6, .4)], UG=[((-.02, 0, .03), 6, 1.3)], FD=[((.025, .02, 0), 7, .8)], FG=[((-.025, .02, 0), 7, 0)], HD=[((.05, .03, 0), 8, .8)], HG=[((-.05, .03, 0), 8, 2.)], oD=[(.05, 6, 0)], oG=[(.05, 6, 1.)], her=[(.12, 5, 0)], pup=[(.05, 4, 0)], src=[(.10, 5, 1.)], resp=[(.2, 3, 0)])); s.boucles.add('crie')
        S['crie_fin'] = s.suite(1.15, [(.20, .16, {**b('D', (.68, -.42, -1.04), H=(.3, -.75, .3), P=(-.9, .1, .3), main='molle', ep=.3), **b('G', (.68, -.42, -1.04), H=(.3, -.75, .3), P=(-.9, .1, .3), main='molle', ep=.3), 'bas': (0, 0, -.06), 'gen': .6, 'av': 4, 'tete': (2, 6.5, 2), 'to': (0, 0, 0), 'src': .8, 'sri': .7, 'pup': .8, 'her': .2, 'resp': -1.})], depart=peur, souffle=0, vie=.3)
        # --- souffle : grande inspiration, puis le buste accompagne l'air
        vent = s.pose(b('D', (.52, .10, -1.30), H=(.45, .1, -.9), P=(-.7, -.1, -.5), main='poing'), b('G', (.54, .10, -1.28), H=(.45, .1, -.9), P=(-.7, -.1, -.5), main='poing'), {'bas': (.02, -.02, -.02), 'gen': .2, 'av': 8, 'tete': (4, -9, 4), 'to': (.02, -.04, 0), 'src': -.5, 'resp': -1.})
        S['souffle_debut'] = s.suite(.50, [(.24, .22, {'av': -6, 'tete': (-3, -10, -2), 'bas': (-.02, .02, .03), 'resp': 2.4, 'epD': .7, 'epG': .7, 'src': .8, 'to': (0, .03, .02)}), (.38, .16, vent)], fin=False, souffle=0, vie=0, vif=1.35, arrive=vent)
        S['souffle'] = s.boucle(1., vent, dict(av=[(1., 1, 0)], tete=[((1.2, 1., .6), 1, .4), ((.3, .3, .4), 6, 0)], bas=[((.008, 0, -.006), 1, 0)], resp=[(-.3, 1, 0)], UD=[((0, .02, .01), 1, .5)], UG=[((0, .02, .01), 1, .9)], FD=[((.01, .03, 0), 1, 0)], FG=[((-.01, .03, 0), 1, .2)], src=[(.1, 2, 0)])); s.boucles.add('souffle')
        S['souffle_fin'] = s.suite(.9, [(.2, .16, {'av': 2, 'tete': (3, 4, 2), 'resp': 1.2, 'src': .3, 'to': (0, 0, 0)})], depart=vent, souffle=0, vie=.3)
