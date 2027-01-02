"""Le caractère de chacun : visage, pose calme, gestes, cri, souffle, accessoires. Ink : télékinésie. Luna : le feu. Erzo : la force.
Repère des poses de bras : x vers l'extérieur du corps, -y devant, z haut (corps au repos, avant d'être tourné de trois quarts)."""
import math, numpy as np
from osseux import *
import anim3d
from anim3d import Anim, MAINS, IPS
rd = math.radians
MAINS.update(deux=((1., .98, 0, 0, .15), (-4, 4, 0, 0, 0)), griffe=((.70, .66, .66, .70, .75), (-12, -4, 4, 12, 0)), coupe=((.80, .76, .76, .82, .85), (4, 0, 0, -6, 0)), plate=((1., 1., 1., 1., .9), (4, 1, -1, -4, 0)), serre=((-.12, -.12, -.12, -.12, -.1), (0,) * 5))
class AnimOs(Anim):
    CAN = {**Anim.CAN, 'vol': (1, 0, 8, .9), 'bas_x': (1, 0, 13, .9), 'x': (8, .02, 15, .9), 'pau': (1, 0, 26, 1.), 'pente': (1, 0, 20, .9), 'sou': (1, 0, 18, .9), 'jD': (3, 0, 11, .85), 'jG': (3, .02, 11, .85), 'cD': (2, .04, 11, .75), 'cG': (2, .06, 11, .75), 'q1': (3, .05, 9, .62), 'q2': (3, .09, 9, .62), 'q3': (3, .13, 9, .62), 'a1': (3, .05, 9, .5), 'a2': (3, .09, 9, .5), 'a3': (3, .13, 9, .5)}
    def prend(s, nom, T, cles, geste=True, **k):
        s.S[nom] = s.suite(T, cles, graine=len(s.S) + 3, **k)
        if geste: s.gestes.append(nom)
        return s.S[nom]
def moyen(c, a): return lambda *n: c.poids(*[x for x in n if x in c.i])
class Perso:
    pose_base = {}; chaines = []; taille = 1.; pouce = (.7, .7); plis = (72, 92, 55); plis_pouce = (18, 42, 50); demi = []; oeil = (2,); iris = np.array((.5, -.5)); pupille = 1.1; regard0 = (0., 0.); ecart_cri = 0.; baisse_cri = 0.; paupiere = None; paup0 = 0.; poids_x = np.zeros(8); regard_cam = (.10, 0, -1.12); champ = 4.9; poils = ()
    def __init__(s): pass
    def prepare(s, c): s.souffle_de(c)
    def souffle_de(s, c): w = c.poids('Spine1'); s.souffle_poitrine = w * (c.P[:, 2] < c.o('Head')[2]); s.axe_poitrine = c.o('Spine1') * (1, 1, 1) + (0, 0, .15)
    def os_en_plus(s, j, p, R, dep, ech):
        d, r = p.get('_face', ({}, {}))
        for n, v in d.items(): dep[n] = np.asarray(v, float) + dep.get(n, 0)
        for n, v in r.items(): R[n] = R[n] @ v if n in R else v
        s.plus(j, p, R, dep, ech)
    def plus(s, j, p, R, dep, ech): pass
    def cils(s, j, W, f, pente): pass
    def retouche(s, j, W, p, bo): return W
    def yeux_ouverts(s, nom, i): return nom in ('crie', 'crie_debut')
    def bouche_de(s, nom, i, b):
        if nom == 'crie_debut': return 'rond' if i < 2 else 'cri1' if i < 6 else 'cri2'
        if nom == 'crie': return 'cri2' if (i // 2) % 3 else 'cri1'
        if nom == 'souffle_debut': return 'rond' if i < 9 else 'souffle'
        if nom == 'souffle': return 'souffle'
        if nom == 'crie_fin' and i < 9 and b == 0: return ('grande', 'petite')[i >= 5]
        return ('ferme', 'entre', 'petite', 'grande', 'rond')[b]
    def croquis(s, j, nom, i, p, D): return []
    def accessoires(s, pl): return {}
    def place(s, pl, nom, i, p, D, bo, n): pass
def cercle(T, n, f): t = np.arange(n) / IPS / T; return f(t)
def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class AnimInk(AnimOs):
    """Calme, sérieux, un peu au-dessus de tout le monde : il ne touche plus le sol, et ses affaires non plus."""
    def construit(s):
        b, g = s.br, s.prend
        O1, O2, O3 = (1.34, -.55, -1.02), (-1.46, -.45, -1.62), (1.28, -.35, -2.30)
        s.cal.update({**b('D', (.56, -.16, -1.58), H=(.42, -.42, -.80), P=(-.55, -.72, .10), main='molle'), **b('G', (.58, -.10, -1.56), H=(.50, -.34, -.80), P=(-.50, -.78, .10), main='molle')}); c = s.cal
        for k, v in dict(vol=.24, jD=(0, .05, 0), jG=(.0, .30, .30), cD=(30, 4), cG=(46, 6), q1=O1, q2=O2, q3=O3, a1=(8, -14, 10), a2=(0, 12, -14), a3=(4, 10, 14), x=(.25, .25, 0, 0, 0, 0, 0, 0)).items(): c[k] = np.array(v, float).reshape(-1)
        PAUME = dict(P=(-.18, -.16, .97), main='coupe', coude=(.6, .6, -.9)); FLOTTE = {'vol': .30}
        s.S['repos'] = s.boucle(5., c, dict(resp=[(1., 2, 0)], vol=[(.055, 1, 0), (.014, 2, .8)], bas=[((.018, 0, 0), 1, 1.)], pen=[(-1.2, 1, .6)], tor=[(2., 1, .9)], tete=[((3., 0, 0), 1, -.9), ((0, 1.3, 1.), 2, .9)], reg=[((.8, .2), 1, -.3)], UD=[((.03, -.02, .02), 1, .2)], UG=[((-.03, -.02, .02), 1, .6)], FD=[((.05, -.04, .03), 1, -.3)], FG=[((-.05, -.04, .03), 1, .1)], HD=[((.07, -.06, .05), 1, -.8)], HG=[((-.07, -.06, .05), 1, -.4)], oD=[((.05, .07, .07, .06, .03), 2, -1.2)], oG=[((.05, .07, .07, .06, .03), 2, -.5)], jD=[((0, .05, .02), 1, -.6)], jG=[((0, .06, .05), 1, -1.)], cD=[((6, 0), 1, -1.)], cG=[((7, 0), 1, -1.4)],
            q1=[((.05, .05, 0), 1, 0), ((0, 0, .085), 1, .9)], q2=[((.06, .04, 0), 1, 2.), ((0, 0, .09), 1, 2.6)], q3=[((.05, .05, 0), 1, 4.), ((0, 0, .075), 1, 4.4)], a1=[((7, 9, 16), 1, .4)], a2=[((8, 10, -18), 1, 1.8)], a3=[((9, 7, 15), 1, 3.)], x=[((.12, .12, 0, 0, 0, 0, 0, 0), 1, 1.)])); s.boucles.add('repos')
        # il fait monter un objet au-dessus de sa paume, le regarde, puis le renvoie
        g('montre', 3.5, [(.52, .44, {**b('D', (.72, -.44, -1.16), H=(.45, -.88, .12), **PAUME), 'q1': (1.18, -.95, -.52), 'a1': (4, -8, -22), 'x': (1., .3, 0, 0, 0, 0, 0, 0), 'vol': .32, 'tor': -7, 'bas': (-.03, 0, 0), 'tete': (17, -2, 4), 'reg': (1.6, .2), 'src': .5, 'pente': -.1}),
            (1.05, .40, {**b('D', (.76, -.46, -1.02), H=(.45, -.84, .30), **PAUME), 'q1': (1.24, -1.0, -.22), 'a1': (-10, 14, 40), 'vol': .27, 'tete': (18, -8, 6), 'reg': (1.6, .9), 'src': .8}), (1.60, .42, {**b('D', (.66, -.50, -1.14), H=(.25, -.95, .10), **PAUME), 'q1': (1.08, -1.05, -.50), 'a1': (8, -12, 5), 'vol': .33, 'tete': (4, 3, -3), 'reg': (0, 0), 'src': .2, 'tor': -3}),
            (2.20, .36, {**b('D', (.84, -.38, -1.06), H=(.84, -.50, .20), P=(.15, -.75, .62), main='ouverte', coude=(.4, .5, -.9)), 'q1': (1.52, -.75, -.78), 'a1': (20, 25, 30), 'tete': (10, -3, 3), 'vol': .28, 'src': .5, 'tor': -8})])
        # il balaie l'air de la main : tout ce qui flotte suit, en vague
        g('balaie', 3.1, [(.40, .34, {**b('G', (.10, -.52, -1.34), H=(-.78, -.60, .10), P=(.30, -.45, .84), main='molle', coude=(.9, .2, -.5)), 'tor': 9, 'bas': (.03, 0, 0), 'tete': (12, 2, -3), 'reg': (1.5, 0), 'x': (.4, 1., 0, 0, 0, 0, 0, 0), 'q1': (1.48, -.50, -.92), 'q2': (-1.22, -.60, -1.60), 'q3': (1.50, -.35, -2.2)}),
            (.98, .46, {**b('G', (.86, -.28, -1.30), H=(.92, -.36, .02), P=(.15, -.80, .56), main='plate', coude=(.5, .5, -.8)), 'tor': -10, 'bas': (-.06, 0, 0), 'pen': -3, 'tete': (-20, -3, -4), 'reg': (-2.6, 0), 'src': .5, 'vol': .33, 'q1': (1.02, -.75, -.62), 'q2': (-1.62, -.55, -1.02), 'q3': (1.02, -.35, -2.42), 'a1': (20, -40, 10), 'a2': (-10, 42, 20), 'a3': (10, -40, 5)}),
            (1.55, .36, {**b('G', (.74, -.34, -1.42), H=(.72, -.66, -.02), **PAUME), 'tor': -4, 'tete': (-6, 3, 0), 'reg': (0, 0), 'src': .2, 'vol': .27, 'q2': (-1.58, -.60, -1.22), 'q1': (1.28, -.60, -.96), 'q3': (1.24, -.35, -2.25)}), (2.05, .34, {**b('G', (.80, -.30, -1.34), H=(.80, -.58, .14), P=(-.05, -.50, .86), main='ouverte'), 'tete': (2, -4, 4), 'src': .6, 'vol': .31, 'bas': (-.02, 0, 0)})])
        # deux doigts sur la tempe : il se concentre, tout tourne autour de lui
        t = g('tempe', 3.6, [(.50, .42, {**b('G', (.74, -.14, -.98), H=(-.16, -.16, .97), P=(-.72, .20, -.66), main='deux', coude=(1., .15, -.5), ep=.4), **b('D', (.72, -.46, -1.12), H=(.50, -.76, .40), P=(.10, -.42, .90), main='ouverte'), 'pau': .36, 'pente': .55, 'src': -.2, 'vol': .36, 'tete': (6, 4, -5), 'x': (1., .8, 0, 0, 0, 0, 0, 0), 'tor': 4}), (1.3, .5, {**b('D', (.78, -.42, -1.00), H=(.58, -.66, .48), P=(.10, -.55, .83), main='ouverte'), 'vol': .31, 'tete': (4, 1, -6)}), (2.1, .5, {**b('D', (.72, -.48, -1.10), H=(.45, -.80, .40), P=(.10, -.42, .90), main='ouverte'), 'vol': .37, 'tete': (8, 4, -4)}), (2.7, .36, {'pau': 0., 'pente': 0., 'src': .5, 'tete': (4, -3, 2)})])
        n = len(t['pen']); k = np.arange(n) / (n - 1); th = 2 * math.pi * lisse(.08, .92, k); w = (lisse(.0, .22, k) * (1 - lisse(.80, 1., k)))[:, None]
        for q, a, C, r in (('q1', 'a1', O1, -.60), ('q2', 'a2', O2, -.95), ('q3', 'a3', O3, -1.45)):
            f0 = math.atan2(C[1] / .62, C[0]); E = np.stack([1.45 * np.cos(f0 + th), .95 * np.sin(f0 + th) * (1 + 0 * k), r - .25 + .12 * np.sin(2 * (f0 + th))], 1); t[q] = t[q] * (1 - w) + E * w; t[a] = t[a] + w * np.stack([12 * np.sin(th * 2), 16 * np.sin(th), 0 * th], 1) + np.stack([0 * th, 0 * th, 360 * lisse(.08, .92, k)], 1)
        # main au menton, il réfléchit, les yeux en l'air
        g('pense', 3.3, [(.48, .40, {**b('D', (.20, -.50, -1.44), H=(-.14, -.10, .98), P=(-.25, .95, .05), main='pense', coude=(.9, .2, -.6)), **b('G', (-.02, -.42, -1.52), H=(-.96, -.20, .10), P=(.05, .95, -.20), main='molle', coude=(1., .1, -.5)), 'tete': (-9, -5, 6), 'reg': (-1.6, 1.6), 'src': .3, 'pen': 2, 'tor': -3, 'x': (.3, .3, 0, 0, 0, 0, 0, 0), 'vol': .28}), (1.25, .4, {'tete': (-4, -2, 3), 'reg': (-.6, 1.2), 'vol': .24, 'src': .1}), (1.75, .36, {'tete': (7, 3, -2), 'reg': (.4, 0), 'src': .5, 'vol': .30}), (2.30, .36, {**b('D', (.66, -.48, -1.10), H=(.35, -.75, .55), P=(-.15, -.55, .82), main='pointe'), 'tete': (5, -4, 3), 'src': .8})])
        # assis dans le vide, tranquille, il explique d'une main
        ASSIS = {'jD': (.02, .42, .56), 'jG': (.02, .36, .50), 'cD': (62, 4), 'cG': (56, 6)}
        g('assis', 3.9, [(.62, .54, {**ASSIS, 'vol': .20, 'bas_x': -9., 'av': 5, **b('G', (.46, -.42, -1.56), H=(.10, -.90, -.35), P=(-.10, -.30, -.94), main='molle'), **b('D', (.70, -.44, -1.18), H=(.45, -.82, .25), **PAUME), 'tete': (8, -2, 3), 'src': .4, 'x': (.7, .4, 0, 0, 0, 0, 0, 0)}), (1.20, .40, {**b('D', (.80, -.42, -1.02), H=(.62, -.66, .42), P=(0, -.52, .85), main='ouverte'), 'tete': (11, -6, 5), 'src': .8, 'vol': .26}), (1.65, .32, {**b('D', (.72, -.46, -1.18), H=(.45, -.86, .10), **PAUME), 'tete': (8, 4, 1), 'src': .2, 'vol': .22}), (2.25, .42, {**b('G', (.78, -.30, -1.36), H=(.78, -.60, .14), P=(0, -.40, .91), main='ouverte'), 'tete': (-8, -3, -4), 'reg': (-1.3, 0), 'tor': 5, 'vol': .27, 'src': .6}), (2.75, .34, {**b('G', (.66, -.36, -1.48), H=(.50, -.82, -.12), **PAUME), 'tete': (0, 3, 0), 'reg': (0, 0), 'src': .2, 'vol': .22})])
        # il parle, tout simplement : une main s'ouvre à peine, la tête accompagne
        g('parle1', 3.7, [(.55, .48, {**b('D', (.62, -.34, -1.40), H=(.42, -.82, -.20), P=(-.20, -.45, .85), main='molle', coude=(.6, .6, -.9)), 'tete': (6, 1, 2), 'src': .2, 'tor': -2, 'x': (.45, .25, 0, 0, 0, 0, 0, 0)}), (1.05, .36, {**b('D', (.67, -.40, -1.30), H=(.45, -.86, .10), **PAUME), 'tete': (8, -3, 3), 'src': .45, 'vol': .27}), (1.45, .30, {**b('D', (.64, -.37, -1.38), H=(.45, -.86, -.05), **PAUME), 'tete': (6, 3, 1), 'src': .15, 'vol': .24}), (2.05, .42, {**b('D', (.70, -.36, -1.34), H=(.60, -.72, .05), P=(-.10, -.50, .85), main='ouverte', coude=(.6, .6, -.9)), 'tete': (-2, -1, -3), 'reg': (-.7, .1), 'src': .4}), (2.55, .36, {'tete': (3, 2, 1), 'reg': (0, 0), 'src': .1})])
        g('parle2', 3.4, [(.52, .46, {**b('G', (.64, -.26, -1.42), H=(.48, -.74, -.24), P=(-.15, -.55, .80), main='molle', coude=(.6, .6, -.9)), 'tete': (-7, 1, -3), 'src': .2, 'tor': 3, 'x': (.25, .45, 0, 0, 0, 0, 0, 0)}), (1.05, .38, {**b('G', (.68, -.32, -1.32), H=(.55, -.78, .05), **PAUME), 'tete': (-4, -3, -1), 'src': .45, 'vol': .27}), (1.50, .32, {**b('G', (.65, -.28, -1.41), H=(.50, -.80, -.12), **PAUME), 'tete': (-6, 3, -2), 'src': .1, 'vol': .23}), (2.10, .42, {'tete': (4, -1, 3), 'src': .35, 'vol': .25}), (2.55, .30, {'tete': (3, 2, 1), 'src': .1})])
        g('parle3', 3.1, [(.48, .40, {'tete': (7, -2, 4), 'src': .4, 'tor': -2, 'vol': .27}), (.90, .30, {'tete': (5, 4, 2), 'src': 0, 'vol': .24}), (1.45, .38, {**b('D', (.60, -.24, -1.50), H=(.46, -.62, -.56), P=(-.35, -.60, .55), main='molle'), **b('G', (.62, -.18, -1.49), H=(.52, -.56, -.56), P=(-.30, -.62, .55), main='molle'), 'tete': (-5, -2, -3), 'src': .4, 'vol': .28, 'x': (.4, .4, 0, 0, 0, 0, 0, 0)}), (1.95, .34, {'tete': (-2, 3, -1), 'src': .1, 'vol': .24}), (2.35, .30, {'tete': (3, -1, 2), 'src': .2})])
        # --- cri : explosion de pouvoir
        cri = s.pose(b('D', (.84, -.06, -1.16), H=(.90, -.25, .22), P=(.15, -.85, -.45), main='griffe', coude=(.2, .6, -.9), ep=.7), b('G', (.84, -.06, -1.16), H=(.90, -.25, .22), P=(.15, -.85, -.45), main='griffe', coude=(.2, .6, -.9), ep=.7), {'vol': .40, 'av': -9, 'tete': (0, -11, 0), 'to': (0, 0, .02), 'src': -.9, 'pente': .75, 'pup': .72, 'her': 1., 'resp': 1.4, 'jD': (.10, .10, .22), 'jG': (.10, .24, .36), 'cD': (48, 10), 'cG': (56, 12), 'q1': (1.62, -.75, -.38), 'q2': (-1.62, -.65, -1.05), 'q3': (1.60, -.55, -2.35), 'a1': (24, -30, 20), 'a2': (-20, 34, -25), 'a3': (20, 30, 25), 'x': (1.5, 1.5, 0, 0, 1., 0, 0, 0)})
        s.S['crie_debut'] = s.suite(.50, [(.09, .08, {'vol': .12, 'gen': 0, 'av': 9, 'tete': (4, 12, 0), 'her': -.3, 'pente': .6, 'x': (1.2, 1.2, 0, 0, .3, 0, 0, 0), **b('D', (.34, -.46, -1.30), H=(-.5, -.5, .6), P=(-.3, .8, .4), main='poing'), **b('G', (.34, -.46, -1.30), H=(-.5, -.5, .6), P=(-.3, .8, .4), main='poing'), 'q1': (1.05, -.60, -.95), 'q2': (-1.15, -.50, -1.45), 'q3': (1.0, -.4, -2.1)}), (.24, .14, cri)], fin=False, souffle=0, vie=0, vif=1.9, arrive=cri)
        s.S['crie'] = s.boucle(.8, cri, dict(vol=[(.03, 2, 0), (.010, 7, 0)], bas=[((.010, 0, .004), 7, .5)], av=[(1.2, 2, 0)], tete=[((1.4, 1., 1.2), 6, 0), ((2., 1.6, 1.), 1, .3)], UD=[((.02, 0, .035), 5, .4)], UG=[((-.02, 0, .035), 5, 1.2)], FD=[((.03, .02, .02), 6, .8)], FG=[((-.03, .02, .02), 6, 0)], HD=[((.05, .03, .03), 7, .8)], HG=[((-.05, .03, .03), 7, 2.)], oD=[(.07, 5, 0)], oG=[(.07, 5, 1.)], her=[(.14, 4, 0)], q1=[((.05, .03, .06), 4, 0), ((.02, 0, .02), 9, 0)], q2=[((.05, .03, .06), 4, 1.5), ((.02, 0, .02), 9, 1.)], q3=[((.05, .03, .05), 4, 3.), ((.02, 0, .02), 9, 2.)], a1=[((8, 9, 9), 5, 0)], a2=[((9, 8, 8), 5, 1.)], a3=[((8, 9, 9), 5, 2.)], x=[((.3, .3, 0, 0, .25, 0, 0, 0), 2, 1.)])); s.boucles.add('crie')
        s.S['crie_fin'] = s.suite(1.3, [(.30, .26, {**b('D', (.66, -.30, -1.42), H=(.35, -.70, -.45), P=(-.4, -.6, .5), main='molle', ep=.1), **b('G', (.66, -.30, -1.42), H=(.35, -.70, -.45), P=(-.4, -.6, .5), main='molle', ep=.1), 'vol': .18, 'av': 5, 'tete': (2, 8, 1), 'src': .3, 'pente': 0., 'pup': 1., 'her': .1, 'resp': -1., 'x': (.5, .5, 0, 0, 0, 0, 0, 0)})], depart=cri, souffle=0, vie=.3)
        # --- souffle : il souffle sur sa paume, une poussière de lumière s'envole
        vent = s.pose(b('G', (.16, -.60, -1.34), H=(-.22, -.96, .14), P=(.02, .10, .99), main='plate', coude=(1., .1, -.5)), b('D', (.60, -.20, -1.50), H=(.50, -.55, -.65), P=(-.4, -.7, .5), main='molle'), {'vol': .27, 'av': 7, 'bas_x': 2., 'tete': (2, 4, 3), 'src': -.1, 'pau': .30, 'resp': -1., 'x': (.3, 1., 0, 0, 0, 1., 0, 0), 'q1': (1.55, -.35, -.86), 'q2': (-1.50, -.45, -1.66), 'q3': (1.46, -.3, -2.2), 'a1': (8, -24, 26)})
        s.S['souffle_debut'] = s.suite(.50, [(.26, .24, {**b('G', (.24, -.52, -1.36), H=(-.25, -.90, .30), P=(.02, .25, .96), main='coupe', coude=(1., .1, -.5)), 'av': -5, 'tete': (0, -8, 1), 'vol': .34, 'resp': 2.2, 'src': .5, 'pau': .15}), (.40, .16, vent)], fin=False, souffle=0, vie=0, vif=1.35, arrive=vent)
        s.S['souffle'] = s.boucle(1., vent, dict(vol=[(.02, 1, 0)], av=[(.8, 1, 0)], tete=[((1., 1., .6), 1, .4), ((.3, .3, .3), 6, 0)], resp=[(-.3, 1, 0)], FG=[((.01, .01, .02), 2, 0)], q1=[((.04, .0, .05), 1, 0)], q2=[((.04, 0, .05), 1, 1.)], q3=[((.04, 0, .05), 1, 2.)], a1=[((6, 8, 6), 1, 0)])); s.boucles.add('souffle')
        s.S['souffle_fin'] = s.suite(1., [(.26, .22, {'av': 1, 'tete': (4, -1, 3), 'resp': 1., 'src': .4, 'pau': 0., 'x': (.3, .5, 0, 0, 0, 0, 0, 0), **b('G', (.50, -.46, -1.30), H=(.2, -.9, .1), P=(-.1, -.1, .98), main='coupe')})], depart=vent, souffle=0, vie=.3)
MAINS['serree'] = ((.55, .50, .48, .46, .5), (2, 1, -1, -3, 0))
MAINS['pense'] = ((.42, .10, .05, .03, .75), (-10, 0, 0, 0, 0))
class Ink(Perso):
    Anim = AnimInk; oeil = (2,); iris = np.array((.5, -.5)); demi = [('Elbow_L', 'ForeArm_L'), ('Elbow_R', 'ForeArm_R'), ('Knee_L', 'Calf_L'), ('Knee_R', 'Calf_R')]; poids_x = np.array((.1, .1, 0, 0, .5, .5, 0, 0)); regard0 = (.008, .055); ecart_cri = .28; baisse_cri = -.12; pupille = 1.22; paup0 = .46
    chaines = [(('Needle_A_C', 'Needle1_A_C'), 62, 30, .22, .5)] + [((f'Needle_{a}_{x}', f'Needle1_{a}_{x}'), k, 32, .24, .5) for a, k in (('B', 58), ('C', 44), ('D', 50)) for x in 'LR'] + [((f'Ear_{x}',), 180, 20, .2, .4) for x in 'LR'] + [((f'Wing_{x}',), 90, 24, .2, .5) for x in 'LR'] + [(('Tail',), 110, 24, .2, .5), (('Fur', 'Fur1'), 120, 14, .12, .6)]
    def paupiere(s, c): return np.where((c.poids('Eyelid_bones', 'EyeLidUp1_L', 'EyeLidUp2_L', 'EyeLidUp_C', 'EyeLidUp1_R', 'EyeLidUp2_R') > .5) & (c.P[:, 2] > -.695) & (c.P[:, 1] < -.05))[0]
    def visage(s, bo, p, ferme):
        o, z, l, cr = {'ferme': (0, 0, 0, 0), 'entre': (.026, .002, .004, .004), 'petite': (.050, .006, .014, .012), 'grande': (.082, .016, .018, .014), 'rond': (.058, .026, -.045, 0), 'cri1': (.20, .05, .06, .05), 'cri2': (.25, .06, .07, .06), 'souffle': (.085, .05, -.055, 0)}[bo]; av = {'rond': -.035, 'souffle': -.07}.get(bo, 0); sou = float(p['sou'][0])
        d = {'Jaw': (-.01 * (o > .1), av, -o), 'Lip_C': (0, av, z), 'Lip_L': (l, av * .8, -.3 * o), 'Lip_R': (-l, av * .5, -.25 * o + cr + .03 * sou)}; br = .07 * float(p['src'][0]) - .05 * float(p['pente'][0]); d['BrowA_C'] = (0, 0, br); d['BrowA_L'] = d['BrowA_R'] = (0, 0, .06 * float(p['src'][0])); d['Teeth_Low'] = (0, .03, -.25 * max(0, o - .12)); return d, {}, {}
    def plus(s, j, p, R, dep, ech):
        h = float(p['her'][0])
        if h:
            for n in j.c.os:
                if n.startswith('Needle_'): u = unit(j.c.o(n.replace('Needle_', 'Needle1_')) - j.c.o(n)); a = {'A': -14, 'B': -14, 'C': -30, 'D': -18}[n[7]] * h; R[n] = axe((1, 0, 0), rd(-a if n[7] in 'CD' else -a)) @ R.get(n, np.eye(3))
    def croquis(s, j, nom, i, p, D): return [(p[f'q{k}'], .28, (255, 240, 60)) for k in (1, 2, 3)]
    def accessoires(s, pl):
        import objets as O; cy = '#35f0ff'; C = O.contour('trait', cy, 1.6); A = dict(C=C); A['o'] = []
        for me in (O.manette(), O.tasse(), O.casque()): A['o'].append((O.obj(me), O.obj(O.coque(me, .026, C)), O.halo('h' + me.name, '#22d8ff', .5)))
        A['mains'] = [O.halo(f'main{k}', '#22d8ff', .5) for k in 'DG']; A['corps'] = O.halo('corps', '#16c8ff', .5); A['lampe'] = O.lampe('l', '#4de8ff', .3); e = O.plastique('#8ff6ff', .3, 0., 3.); m = O.piece('grain', [(O.boule((1, 1, 1), 1., 7), None, e)]); A['grains'] = [O.obj(m) for _ in range(26)]
        for o in A['grains']: o.visible_shadow = False
        for _, q, h in A['o']: q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
        A['lueur'] = [m.node_tree.nodes['lueur'] for m in pl.me.materials if m.node_tree and 'lueur' in m.node_tree.nodes]; A['l0'] = [q.inputs[1].default_value for q in A['lueur']]; return A
    def place(s, pl, nom, i, p, D, bo, n):
        import objets as O; A, c, x = pl.acc, pl.j.c, p['x']; E = [1.15, 1.15, 1.12]
        for k, (o, q, h) in enumerate(A['o']):
            P, a = p[f'q{k + 1}'], p[f'a{k + 1}']; M = O.T(*P, *a, E[k]); O.met(o, M); O.met(q, M); O.met(h, O.T(P[0], P[1] + .45, P[2], e=.62 + .06 * x[:2].max())); O.halo_force(h, .30 + .22 * min(1.6, x[:2].max()))
        for h, k, t in zip(A['mains'], 'DG', (0, 1)): X = 'L' if k == 'D' else 'R'; b = pl.j.B[k]; q = ap(D[c.i['Hand_' + X]], (c.o('Hand_' + X) + .36 * b['h0'])[None])[0]; O.met(h, O.T(q[0], q[1] + .35, q[2], e=.62)); O.halo_force(h, .10 + .50 * min(1.5, x[t]))
        t = c.o('Spine1'); q = ap(D[c.i['Spine1']], t[None])[0]; f = float(x[4]); O.met(A['corps'], O.T(q[0], q[1] + 1.5, q[2] + .2, e=2.35 + .1 * f), f > .02); O.halo_force(A['corps'], .62 * f); A['lampe'].location = (q[0] - .6, -2.2, q[2] - .2); A['lampe'].data.energy = 8 * x[:2].mean() + 60 * f
        for m, v in zip(A['lueur'], A['l0']): m.inputs[1].default_value = v * (.8 + .9 * x[:2].max())
        w = float(x[5]); T_ = (i / n if nom == 'souffle' else 0.) * 2; h = D[c.i['Hand_R']]; b = pl.j.B['G']; o = ap(h, (c.o('Hand_R') + .5 * b['h0'] + .16 * b['p0'])[None])[0]; av = D[c.i['Head']][:3, :3] @ np.array((.10, -1., .0))
        for k, g in enumerate(A['grains']):
            q = (T_ + k / 26 * 2 + .13 * (k % 3)) % 1 if nom == 'souffle' else ((i - 10) / 30 * 2 - k / 26) if nom == 'souffle_debut' else 1.; v = w > .5 and 0 < q < 1 and nom in ('souffle', 'souffle_debut')
            if v: r = .10 + .55 * q; a = k * 2.4 + 5 * q; P = o + av * (1.55 * q ** .8) + np.array((math.cos(a) * r * .5, math.sin(a) * r * .3, .25 * q + math.sin(a) * r * .5)); O.met(g, O.T(*P, e=(.016 + .020 * ((k * 7) % 5) / 4) * min(1, q * 8) * min(1, (1 - q) * 3) + 1e-4))
            else: O.met(g, None, False)

# ------------------------------------------------------------------------------------------------ LUNA
E5 = np.eye(5)
def vague(A, k, ph, pas=.55): return [(E5[j] * a, k, ph - pas * j) for j, a in enumerate(A)]
class AnimLuna(AnimOs):
    """Élégante, posée, un peu distante : une flamme de bougie au bout du doigt, la queue qui ondule. Mais si elle s'énerve, tout brûle."""
    CAN = {**AnimOs.CAN, 'ta': (5, .03, 9, .6), 'tl': (5, .03, 9, .6), 'ore': (2, 0, 24, .6)}
    def construit(s):
        b, g = s.br, s.prend; BOUGIE = b('D', (.66, -.40, -1.30), H=(.16, -.26, .95), P=(-.80, -.58, -.05), main='pointe', coude=(.7, .45, -.6)); HANCHE = b('G', (.46, -.10, -1.47), H=(-.38, -.62, -.66), P=(-.82, .36, .10), main='molle', coude=(1., .45, .15))
        s.cal.update({**BOUGIE, **HANCHE}); c = s.cal
        for k, v in dict(x=(1., 0, 0, 0, 0, 0, 0, 0), jD=(.05, -.10, 0), jG=(.0, .06, 0), cD=(0, 16), cG=(0, 6), tl=(2, 14, 24, 20, -30), ta=(46, 18, 2, -12, -18), bas=(-.05, 0, 0), pen=-2.5, pau=.12).items(): c[k] = np.broadcast_to(np.asarray(v, float), (s.CAN[k][0],)).copy()
        s.S['repos'] = s.boucle(5., c, dict(resp=[(1., 2, 0)], bas=[((.022, 0, 0), 1, .2)], pen=[(-.9, 1, .2)], tor=[(1.3, 1, .6)], tete=[((4.5, 0, 0), 1, -.5), ((0, 1.4, 1.3), 2, 1.)], reg=[((1.1, -.1), 1, -.2)], ta=vague((9, 10, 11, 12, 13), 1, 0) + vague((2, 3, 4, 5, 6), 3, .5), tl=vague((3, 4, 5, 6, 8), 2, .8), UD=[((.015, -.01, .015), 2, 0)], FD=[((.02, -.02, .02), 2, -.5)], HD=[((.04, -.03, .01), 1, -.8)], FG=[((-.01, -.015, .01), 2, .3)], ore=[((2, 0), 2, 0), ((0, 3), 3, 1.)], oD=[((.02, .03, .03, .03, .02), 2, -1.)], x=[((.10, 0, 0, 0, 0, 0, 0, 0), 4, 0)])); s.boucles.add('repos')
        R = s.S['repos']; n = len(R['pen']); k = np.arange(n); [R['ore'].__setitem__((slice(None), 1), R['ore'][:, 1] + a * np.exp(-((k - u) / 2.2) ** 2)) for u, a in ((96, -22), (104, -16))]    # une oreille frémit
        CREUX = dict(P=(-.16, -.14, .98), main='coupe', coude=(.6, .6, -.9)); ELEG = dict(P=(-.20, -.40, .90), main='molle')
        # la bougie devient une grande flamme dans sa paume, elle la fait danser
        g('flamme', 3.5, [(.48, .40, {**b('D', (.72, -.46, -1.32), H=(.42, -.89, .10), **CREUX), 'x': (0, 1.5, 0, 0, 0, 0, 0, 0), 'tete': (14, 4, 4), 'reg': (1.5, -.4), 'tor': -6, 'src': .2, 'pau': .25}), (1.05, .42, {**b('D', (.80, -.44, -1.14), H=(.55, -.80, .24), **CREUX), 'x': (0, 2.3, 0, 0, 0, 0, 0, 0), 'tete': (16, -4, 7), 'reg': (1.5, .5), 'src': .7, 'pau': 0, 'bas': (.0, 0, .01)}), (1.62, .42, {**b('D', (.66, -.52, -1.26), H=(.20, -.97, .10), **CREUX), 'x': (0, 1.7, 0, 0, 0, 0, 0, 0), 'tete': (5, 2, -2), 'reg': (.2, 0), 'src': .3, 'tor': 2, 'bas': (-.03, 0, 0), 'pau': .1}), (2.15, .36, {**b('D', (.82, -.42, -1.20), H=(.68, -.70, .20), **CREUX), 'x': (0, 2., 0, 0, 0, 0, 0, 0), 'tete': (11, -2, 4), 'src': .5, 'tor': -5}), (2.72, .30, {**BOUGIE, 'x': (1.5, 0, 0, 0, 0, 0, 0, 0)})])
        # elle allume l'autre doigt, tient les deux, puis referme la main
        g('deux', 3.6, [(.50, .42, {**b('D', (.30, -.62, -1.56), H=(-.20, -.30, .93), P=(-.60, -.60, -.3), main='pointe'), **b('G', (.20, -.58, -1.58), H=(-.16, -.34, .92), P=(-.60, -.60, -.3), main='pointe'), 'tete': (5, 8, 0), 'reg': (.2, -1.), 'pau': .42, 'bas': (-.02, 0, 0), 'pen': 0}), (.78, .16, {'x': (1.1, 0, 1.1, 0, 0, 0, 0, 0)}), (1.25, .42, {**b('D', (.82, -.42, -1.34), H=(.40, -.40, .82), P=(-.40, -.85, -.2), main='pointe'), **b('G', (.84, -.34, -1.46), H=(.52, -.42, .74), P=(-.40, -.85, -.2), main='pointe'), 'tete': (6, -5, 6), 'reg': (0, 0), 'pau': 0, 'src': .8, 'bas': (-.03, 0, .01), 'epD': .2, 'epG': .2}), (1.75, .34, {**b('D', (.76, -.44, -1.44), H=(.30, -.42, .85), P=(-.40, -.85, -.2), main='pointe'), **b('G', (.78, -.36, -1.56), H=(.42, -.45, .78), P=(-.40, -.85, -.2), main='pointe'), 'tete': (4, 2, 0), 'src': .3}), (2.25, .24, {**b('G', (.72, -.34, -1.60), H=(.30, -.70, .62), P=(-.3, -.5, .80), main='poing'), 'x': (1., 0, 0, 0, 0, 0, 0, 0), 'tete': (-7, 3, -3), 'reg': (-1., -.4)})])
        # elle dessine un huit de feu dans l'air
        t = g('dessine', 3.5, [(.45, .38, {**b('D', (.70, -.52, -1.26), H=(.30, -.66, .68), P=(-.55, -.80, -.1), main='pointe'), 'tete': (14, 0, 3), 'reg': (1.5, 0), 'src': .2, 'pau': .15, 'x': (.7, 0, 0, 0, 0, 0, 1., 0)}), (2.45, .10, {'x': (.7, 0, 0, 0, 0, 0, 1., 0)}), (2.75, .3, {**BOUGIE, 'x': (1.2, 0, 0, 0, 0, 0, 0, 0), 'src': .6, 'tete': (5, -2, 3), 'reg': (0, 0)})])
        n = len(t['pen']); k = np.arange(n) / IPS; w = (lisse(.35, .6, k) * (1 - lisse(2.25, 2.5, k)))[:, None]; a = 2 * math.pi * np.clip((k - .45) / 2., 0, 1) * 2
        for q, A in dict(U=(.16, .05, .16), F=(.34, .05, .34), H=(.52, .05, .44)).items(): t[q + 'D'] = t[q + 'D'] + w * np.stack([A[0] * np.sin(a), 0 * a, A[2] * np.sin(2 * a) * .8], 1)
        t['tete'] = t['tete'] + w * np.stack([5 * np.sin(a - .3), 0 * a, 2 * np.sin(a - .3)], 1); t['reg'] = t['reg'] + w * np.stack([.8 * np.sin(a), .5 * np.sin(2 * a)], 1)
        # la main sous la queue de cheval : elle la rejette en arrière
        g('cheveux', 3.1, [(.50, .42, {**b('G', (.72, -.06, -.98), H=(-.10, .16, .98), P=(-.90, .20, -.30), main='molle', coude=(1., .2, -.4), ep=.7), 'tete': (-9, 3, -9), 'reg': (-1.2, 0), 'pau': .5, 'pen': 1., 'x': (.8, 0, 0, 0, 0, 0, 0, 0)}), (.86, .26, {**b('G', (.90, .04, -1.02), H=(.62, .22, .72), P=(.20, .30, .90), main='ouverte', coude=(.8, .4, -.7), ep=.5), 'tete': (13, -7, 7), 'reg': (1., .3), 'pau': .2, 'src': .6, 'tl': (14, 32, 36, 18, -42)}), (1.35, .40, {**b('G', (.84, -.28, -1.38), H=(.72, -.62, .12), **ELEG), 'tete': (5, 2, 2), 'reg': (0, 0), 'src': .3, 'pau': .1}), (1.85, .34, {**b('G', (.80, -.32, -1.44), H=(.62, -.74, -.02), **ELEG), 'tete': (8, -3, 4), 'src': .5})])
        # un bras sous le coude, elle regarde ailleurs, la queue s'impatiente
        t = g('croise', 3.6, [(.50, .42, {**b('D', (.64, -.42, -1.24), H=(.14, -.16, .97), P=(-.80, -.58, -.05), main='pointe', coude=(.9, .35, -.7)), **b('G', (.02, -.42, -1.50), H=(-.97, -.06, .10), P=(.08, .95, .25), main='serree', coude=(1., .12, -.5)), 'x': (.9, 0, 0, 0, 0, 0, 0, 0), 'pau': .55, 'tete': (-16, -4, -5), 'reg': (-2.2, 0), 'src': -.2, 'pente': .2, 'tor': 4, 'pen': -1}), (1.35, .36, {'tete': (-6, 2, 2), 'reg': (1.4, 0), 'pau': .45}), (1.95, .34, {'tete': (6, -2, 3), 'reg': (.6, 0), 'pau': .2, 'src': .5, 'pente': 0}), (2.45, .30, {'tete': (4, 4, 0), 'src': .1})])
        n = len(t['pen']); k = np.arange(n) / IPS; w = (lisse(.3, .7, k) * (1 - lisse(2.5, 3.1, k)))[:, None]; t['ta'] = t['ta'] + w * np.stack([(5 + 4 * j) * np.sin(2 * math.pi * 1.25 * k - .6 * j) for j in range(5)], 1)
        # « tss tss » : le doigt allumé fait non
        t = g('tss', 2.7, [(.36, .30, {**b('D', (.66, -.54, -1.24), H=(.10, -.40, .91), P=(-.25, -.95, -.2), main='pointe', coude=(.8, .3, -.6)), 'pau': .7, 'tete': (4, -4, 4), 'src': .5, 'bas': (-.03, 0, 0)}), (1.55, .24, {'pau': .15, 'tete': (7, 3, 3), 'src': .2})])
        n = len(t['pen']); k = np.arange(n) / IPS; w = (lisse(.34, .55, k) * (1 - lisse(1.45, 1.7, k)))[:, None]; a = 2 * math.pi * 2.3 * (k - .4); t['HD'] = t['HD'] + w * np.stack([.55 * np.sin(a), 0 * a, 0 * a], 1); t['FD'] = t['FD'] + w * np.stack([.20 * np.sin(a + .5), 0 * a, 0 * a], 1); t['tete'] = t['tete'] + w * np.stack([6 * np.sin(a * .5 + .4), 0 * a, 3 * np.sin(a * .5)], 1)
        # elle parle, tout simplement : la bougie accompagne à peine les mots
        g('parle1', 3.6, [(.52, .46, {**b('D', (.70, -.44, -1.26), H=(.22, -.34, .90), P=(-.74, -.64, -.05), main='pointe', coude=(.7, .45, -.6)), 'tete': (7, 1, 3), 'src': .2, 'tor': -2}), (1.00, .34, {**b('D', (.66, -.47, -1.31), H=(.14, -.42, .88), P=(-.74, -.64, -.05), main='pointe', coude=(.7, .45, -.6)), 'tete': (5, 3, 1), 'src': .1, 'bas': (-.04, 0, -.01)}), (1.48, .36, {**b('D', (.72, -.42, -1.24), H=(.26, -.32, .90), P=(-.74, -.64, -.05), main='pointe', coude=(.7, .45, -.6)), 'tete': (8, -3, 4), 'src': .45, 'bas': (-.05, 0, 0)}), (2.10, .42, {**BOUGIE, 'tete': (-4, 0, -2), 'reg': (-.8, 0), 'src': .2, 'pau': .25}), (2.60, .30, {'tete': (3, 2, 1), 'reg': (0, 0), 'pau': .12})])
        g('parle2', 3.5, [(.54, .48, {**b('G', (.60, -.30, -1.44), H=(.34, -.78, -.18), P=(-.35, -.40, .80), main='molle', coude=(.9, .4, -.5)), 'tete': (-5, 1, -3), 'src': .2, 'pen': -1}), (1.06, .38, {**b('G', (.67, -.37, -1.34), H=(.46, -.84, .06), **ELEG), 'tete': (-2, -3, 0), 'src': .5, 'pau': .05}), (1.50, .32, {**b('G', (.63, -.34, -1.40), H=(.42, -.84, -.06), **ELEG), 'tete': (-4, 3, -2), 'src': .15}), (2.12, .44, {**b('G', (.58, -.24, -1.46), H=(.20, -.78, -.40), P=(-.55, -.20, .65), main='molle', coude=(.9, .4, -.5)), 'tete': (5, -1, 3), 'src': .35}), (2.60, .36, {'tete': (4, 2, 1), 'src': .1})])
        g('parle3', 3.1, [(.46, .38, {'tete': (8, -2, 5), 'src': .4, 'bas': (-.03, 0, 0), 'pen': -1.5}), (.90, .30, {'tete': (6, 4, 3), 'src': 0, 'pau': .3}), (1.42, .36, {'tete': (-5, -2, -4), 'src': .45, 'pau': .05, 'bas': (-.06, 0, 0), 'tor': 2, 'epG': .15}), (1.90, .32, {'tete': (-2, 3, -2), 'src': .1, 'epG': 0}), (2.34, .30, {'tete': (3, -1, 2), 'src': .2, 'pau': .15})])
        # --- cri : la colère prend feu
        cri = s.pose(b('D', (.70, -.34, -1.42), H=(.42, -.66, .10), P=(-.30, -.30, .88), main='poing', coude=(1., .3, -.1), ep=.5), b('G', (.78, -.20, -1.50), H=(.56, -.58, .06), P=(-.30, -.30, .88), main='poing', coude=(1., .3, -.1), ep=.5), {'bas': (.03, -.03, -.05), 'gen': .5, 'av': 9, 'pen': 0, 'tete': (-3, -9, 0), 'to': (0, -.03, 0), 'src': -.4, 'pente': 1., 'pup': .70, 'her': 1., 'resp': 1.2, 'pau': 0, 'x': (0, 0, 0, 0, 1., 0, 0, 0), 'tl': (34, 32, 16, 4, -4), 'ta': (0,) * 5, 'ore': (-34, -34), 'jD': (.12, -.16, 0), 'jG': (.08, .14, 0)})
        s.S['crie_debut'] = s.suite(.50, [(.08, .07, {'bas': (0, .02, -.08), 'gen': .7, 'av': -4, 'tete': (4, 12, 0), 'pente': .8, 'x': (.3, 0, 0, 0, .25, 0, 0, 0), 'ore': (-18, -18), **b('D', (.40, -.48, -1.46), H=(-.2, -.5, .6), P=(-.3, .8, .4), main='poing'), **b('G', (.42, -.44, -1.48), H=(-.2, -.5, .6), P=(-.3, .8, .4), main='poing')}), (.24, .15, cri)], fin=False, souffle=0, vie=0, vif=1.9, arrive=cri)
        s.S['crie'] = s.boucle(.8, cri, dict(bas=[((.010, 0, .006), 7, 0), ((.0, 0, -.010), 2, 0)], av=[(1.1, 2, 0)], tete=[((1.6, 1., 1.3), 6, 0), ((2.4, 1.6, 1.), 1, .3)], UD=[((.02, 0, .025), 6, .4)], UG=[((-.02, 0, .025), 6, 1.3)], FD=[((.03, .02, .02), 7, .8)], FG=[((-.03, .02, .02), 7, 0)], her=[(.14, 4, 0)], ta=[((4, 4, 4, 5, 6), 7, 0)], ore=[((3, 3), 6, 0)], x=[((0, 0, 0, 0, .15, 0, 0, 0), 2, 0)])); s.boucles.add('crie')
        s.S['crie_fin'] = s.suite(1.3, [(.28, .24, {**b('D', (.60, -.36, -1.50), H=(.20, -.70, -.40), P=(-.6, -.3, .5), main='molle', ep=.1), **b('G', (.62, -.26, -1.54), H=(.25, -.65, -.5), P=(-.6, -.3, .5), main='molle', ep=.1), 'bas': (-.02, 0, -.04), 'gen': .4, 'av': 4, 'tete': (2, 7, 1), 'to': (0, 0, 0), 'pente': .2, 'pup': 1., 'her': .1, 'pau': .5, 'resp': -1., 'ore': (-6, -6), 'x': (0, 0, 0, 0, .1, 0, 0, 0)}), (.70, .30, {'x': (0, 0, 0, 0, 0, 0, 0, 0), 'pau': .3})], depart=cri, souffle=0, vie=.3)
        # --- souffle : elle souffle sa bougie
        vent = s.pose(b('D', (.20, -.74, -1.66), H=(-.14, -.24, .95), P=(-.75, -.60, -.1), main='pointe', coude=(1., .1, -.5)), {'av': 7, 'tete': (2, 5, 2), 'to': (0, -.03, 0), 'src': .1, 'pau': .38, 'resp': -1., 'bas': (-.02, 0, -.01), 'x': (1., 0, 0, 0, 0, 1., 0, 0)})
        s.S['souffle_debut'] = s.suite(.50, [(.28, .26, {**b('D', (.26, -.70, -1.64), H=(-.10, -.24, .95), P=(-.75, -.60, -.1), main='pointe', coude=(1., .1, -.5)), 'av': -4, 'tete': (1, -6, 1), 'resp': 2., 'src': .5, 'pau': .15}), (.42, .15, vent)], fin=False, souffle=0, vie=0, vif=1.35, arrive=vent)
        s.S['souffle'] = s.boucle(1., vent, dict(av=[(.8, 1, 0)], tete=[((1., 1., .6), 1, .4), ((.3, .3, .3), 6, 0)], resp=[(-.3, 1, 0)], FD=[((.01, .01, .01), 2, 0)], ta=vague((3, 4, 5, 6, 7), 1, 0), x=[((.15, 0, 0, 0, 0, .12, 0, 0), 3, 0)])); s.boucles.add('souffle')
        s.S['souffle_fin'] = s.suite(1.3, [(.10, .09, {'x': (0, 0, 0, 0, 0, .8, 0, 1.)}), (.34, .22, {'av': 1, 'tete': (6, -2, 4), 'resp': 1., 'src': .6, 'pau': .5, 'x': (0, 0, 0, 0, 0, 0, 0, 1.)}), (.80, .12, {'x': (0, 0, 0, 0, 0, 0, 0, 0), 'pau': .1}), (1.0, .14, {'x': (1.4, 0, 0, 0, 0, 0, 0, 0)})], depart=vent, souffle=0, vie=.3)
class Luna(Perso):
    Anim = AnimLuna; oeil = (15,); iris = np.array((.5, 1.5)); demi = [('Elbow_L', 'ForeArm_L'), ('Elbow_R', 'ForeArm_R'), ('Knee_L', 'Calf_L'), ('Knee_R', 'Calf_R')]; poids_x = np.array((.1, .2, .2, .2, .5, .3, .2, .2)); pupille = 1.12; ecart_cri = .16; baisse_cri = .06; paup0 = .30; regard0 = (0, .0)
    chaines = [((f'Hair1_{x}', f'Hair2_{x}'), k, 30, .24, .45) for x, k in (('F', 62), ('B', 48), ('R', 54), ('L', 54))] + [((f'Ear_{x}',), 200, 18, .18, .4) for x in 'LR'] + [((f'Skirt1_{x}', f'Skirt2_{x}'), 90, 22, .16, .6) for x in 'LR']
    def prepare(s, c):
        """Le modèle n'a pas de paupières : on en fait avec la surface de l'œil, juste devant."""
        from scipy.sparse import vstack, csr_matrix
        m = c.mat == 15; u, inv = np.unique(c.tri[m], return_inverse=True); n0 = len(c.P); N = np.zeros_like(c.P); t = c.tri[m]; f = np.cross(c.P[t[:, 1]] - c.P[t[:, 0]], c.P[t[:, 2]] - c.P[t[:, 0]]); [np.add.at(N, t[:, k], f) for k in range(3)]; X = c.P[u] + unit(N[u]) * .010; w = csr_matrix((np.ones(len(u)), (np.arange(len(u)), np.full(len(u), c.i['Head']))), (len(u), len(c.os))); c.P = np.vstack([c.P, X]); c.W = csr_matrix(vstack([c.W, w])); c.formes = {}; c.tri = np.vstack([c.tri, (inv.reshape(t.shape) + n0).astype(c.tri.dtype)]); c.uv = np.concatenate([c.uv, c.uv[m]]); c.mat = np.r_[c.mat, np.full(m.sum(), 30)]; s.ip = np.arange(n0, len(c.P)); s.souffle_de(c)
        W = c.W.tolil(); t = c.i['Head']; x = np.clip((.160 - np.abs(c.P[:, 0])) / .060, 0, 1); x = x * x * (3 - 2 * x)                # la bouche s'ouvre au milieu, ses coins restent fermés
        for b in ('Lip_btm_C', 'Lip_btm_side_L', 'Lip_btm_side_R', 'Lip_top_side_L', 'Lip_top_side_R'): k = c.i[b]; w0 = W[:, k].toarray()[:, 0]; W[:, k] = (w0 * x)[:, None]; W[:, t] = (W[:, t].toarray()[:, 0] + w0 * (1 - x))[:, None]
        c.W = W.tocsr()
        q = np.unique(c.tri[c.mat == 26]); q = q[(np.abs(c.P[q, 0]) < .47)]; s.icil = np.unique(c.tri[c.mat == 26]); L = np.abs(c.P[q, 0]); xs = np.linspace(.05, .44, 14); z = [np.median(c.P[q][np.abs(L - x) < .05][:, 2]) for x in xs]; s.zcil = lambda x: np.interp(np.abs(x), xs, z)
        s.ongle = {}
        for X in 'LR': w = c.poids('Index3_' + X) > .5; qq = c.P[w]; d = unit(c.o('Index3_' + X) - c.o('Index1_' + X)); zz = qq @ d; s.ongle[X] = qq[zz > zz.max() - .05].mean(0) + d * (zz.max() - zz[zz > zz.max() - .05].mean())
    def paupiere(s, c): return s.ip
    def cils(s, j, W, f, pente):
        if f <= 0: return
        k = s.icil; x = W[k, 0]; a = np.clip(1 - (np.abs(x) - .40) / .22, 0, 1); d = np.minimum(0, j.ligne(np.sign(x) * np.minimum(np.abs(x), .40), f, pente) + .01 - s.zcil(x)) * a; y0 = j.surf(x, s.zcil(x)); W[k, 1] += (j.surf(x, s.zcil(x) + d) - y0) * a; W[k, 2] += d
    def visage(s, bo, p, ferme):
        o, l, z, h = {'ferme': (0, 0, .006, 0), 'entre': (.020, .004, .008, 0), 'petite': (.038, .014, .014, 0), 'grande': (.068, .016, .016, .002), 'rond': (.050, -.030, 0, .006), 'cri1': (.112, .050, .028, .016), 'cri2': (.130, .056, .030, .020), 'souffle': (.05, -.062, 0, .010)}[bo]; av = {'rond': -.012, 'souffle': -.05}.get(bo, 0); d = {'Lip_btm_C': (0, av, -o), 'Lip_top_C': (0, av, h), 'Teeth_Low': (0, .065 * min(1, o * 12), -o * .66 - .01)}
        for x, k in (('L', 1), ('R', -1)): d['Lip_top_side_' + x] = (l * k, av * .7, z); d['Lip_btm_side_' + x] = (l * k, av * .7, z - .42 * o)
        src, pe = float(p['src'][0]), float(p['pente'][0])
        for x in 'LR': d['Brow1_' + x] = (0, 0, .065 * src - .065 * pe); d['Brow2_' + x] = (0, 0, .045 * src + .03 * pe)
        return d, {}, {}
    def plus(s, j, p, R, dep, ech):
        h = float(p['her'][0]); N = ('Tail', 'Tail1', 'Tail2', 'Tail3', 'Tail4')
        for k, n in enumerate(N):
            R[n] = axe((0, 0, 1), rd(float(p['ta'][k]))) @ axe((1, 0, 0), rd(float(p['tl'][k])))
            if h > .05 and k: ech[n] = (1 + .16 * h * (k < 4),) * 3 if k == 1 else ech.get(n)
        ech = {k: v for k, v in ech.items() if v is not None}
        for x, k in (('L', 0), ('R', 1)): R['Ear_' + x] = axe((1, 0, 0), rd(float(p['ore'][k]))) @ R.get('Ear_' + x, np.eye(3))
        if h:
            for x, ax in (('F', (1, 0, 0)), ('B', (-1, 0, 0)), ('L', (0, 1, 0)), ('R', (0, -1, 0))): R['Hair1_' + x] = axe(ax, rd(13 * h)) @ R.get('Hair1_' + x, np.eye(3))
    def bout(s, j, D, k): X = 'L' if k == 'D' else 'R'; return ap(D[j.c.i['Index3_' + X]], (s.ongle[X] + .015 * j.B[k]['h0'])[None])[0]
    def paume(s, j, D, k): X = 'L' if k == 'D' else 'R'; b = j.B[k]; return ap(D[j.c.i['Hand_' + X]], (j.c.o('Hand_' + X) + .40 * b['h0'] + .13 * b['p0'])[None])[0]
    def feux(s, j, nom, i, p, D):
        """[(base, rayon, hauteur, vent)] des cinq flammes : doigt D, paume D, doigt G, poing D, poing G."""
        x = p['x']; L = []; n = len(j.S[nom]['pen']); q = {k: v[(i - 2) % n if nom in j.a.boucles else max(i - 2, 0)] for k, v in j.S[nom].items()}; D2 = j.corps(q); av = D[j.c.i['Head']][:3, :3] @ np.array((.05, -1., .10))
        for f, k, t, r, h in ((s.bout, 'D', x[0], .050, .24), (s.paume, 'D', x[1], .105, .42), (s.bout, 'G', x[2], .050, .24), (s.paume, 'D', x[4] * 2.4, .115, .42), (s.paume, 'G', x[4] * 2.4, .115, .42)): P = f(j, D, k); v = (f(j, D2, k) - P); v = v / (1 + np.linalg.norm(v) * 2.2) * .9 + av * .34 * float(x[5]) * (f == s.bout); t = max(0., float(t)); L.append((P, r * t ** .75, h * t * (1 - .45 * min(1, float(x[5]))), v))
        return L
    def croquis(s, j, nom, i, p, D): return [(P + (0, 0, h / 2), h / 2, (40, 160, 255)) for P, r, h, v in s.feux(j, nom, i, p, D) if h > .03]
    def accessoires(s, pl):
        import objets as O; A = dict(f=[O.flamme(f'f{k}') for k in range(5)], h=[O.halo(f'hf{k}', '#ff8a2a', .5) for k in range(5)], l=[O.lampe(f'l{k}', '#ffa24a', .15) for k in range(5)]); m = O.fumee('fumee', '#dfe4ee', .55, .25); A['fu'] = [O.obj(m) for _ in range(7)]; e = O.fumee('braise', '#ff8a1e', .9, 1.3); A['tr'] = [O.obj(e) for _ in range(64)]
        for o in A['fu'] + A['tr']: o.visible_shadow = False
        return A
    def place(s, pl, nom, i, p, D, bo, n):
        import objets as O; A, j = pl.acc, pl.j; t = i / n; tours = max(1, round(n / 24)); x = p['x']
        for k, (P, r, h, v) in enumerate(s.feux(j, nom, i, p, D)):
            vis = h > .03; O.met(A['f'][k], O.T(*P) if vis else None, vis)
            if vis: O.flamme_forme(A['f'][k], r, h, (t * tours) % 1, v, k * 1.7)
            e = 1.9 * h + .10; O.met(A['h'][k], O.T(P[0], P[1] + .30 + 2.4 * max(0., h - .25), P[2] + h * .4, e=e) if vis else None, vis); O.halo_force(A['h'][k], .42 * min(1, h * 5) * (1 + .08 * math.sin(2 * math.pi * 5 * t * tours))); A['l'][k].location = (P[0], P[1] - .05, P[2] + .5 * h + .05); A['l'][k].data.energy = (9 * min(1, h * 4) + 7 * max(0, h - .3)) * (1 + .10 * math.sin(2 * math.pi * 4 * t * tours + k)) if vis else 0.
        # fumée quand la bougie s'éteint
        f = float(x[7]); P = s.bout(j, D, 'D')
        for k, o in enumerate(A['fu']): a = (i - 3 - 3 * k) / 22.; v = nom == 'souffle_fin' and 0 < a < 1; O.met(o, O.T(P[0] + .07 * math.sin(5 * a + k), P[1], P[2] + .04 + .62 * a, e=(.022 + .07 * a) * min(1, a * 6) * (1 - a) ** .5 + 1e-4) if v else None, v)
        # traînée de feu
        tr = float(x[6]); R = j.S[nom]
        for k, o in enumerate(A['tr']):
            q = i - k * .24; v = tr > .05 and q >= 0
            if v: i0 = int(q); a = q - i0; i1 = min(i0 + 1, n - 1); pp = {c: R[c][i0] * (1 - a) + R[c][i1] * a for c in R}; v = float(pp['x'][6]) > .25
            if v: P = s.bout(j, j.corps(pp), 'D'); z = k / 64; O.met(o, O.T(P[0], P[1] + .006 * k, P[2] + .05 + .05 * z, e=.060 * (1 - z) ** .8 * min(1, float(pp['x'][6])) + 1e-4))
            else: O.met(o, None, False)
# ------------------------------------------------------------------------------------------------ ERZO
MAINS.update(moufle=((.72, .7, .7, .72, .6), (-6, 0, 0, 6, 0)), large=((1., .97, .97, 1., .95), (-9, 0, 0, 9, 0)), pouce_e=((0, 0, 0, 0, 1.05), (0, 0, 0, 0, 0)))
class AnimErzo(AnimOs):
    """Une montagne de muscles, franc et fier : il frappe du poing, montre ses bras, écrase des cailloux."""
    CAN = {**AnimOs.CAN, 'mus': (2, .02, 13, .5)}
    def construit(s):
        b, g = s.br, s.prend; POING = dict(main='serre')
        s.cal.update({**b('D', (.92, -.30, -1.22), H=(.22, -.50, -.84), P=(-.95, .10, -.28), **POING), **b('G', (.94, -.26, -1.22), H=(.24, -.46, -.85), P=(-.95, .10, -.28), **POING)}); c = s.cal
        for k, v in dict(jD=(.16, -.08, 0), jG=(.14, .06, 0), cD=(0, 14), cG=(0, 10), bas=(0, 0, -.05), gen=.15, av=3, mus=(0, 0)).items(): c[k] = np.broadcast_to(np.asarray(v, float), (s.CAN[k][0],)).copy()
        LOIN = b('G', (.92, -.34, -1.12), H=(.20, -.60, -.77), P=(-.95, .05, -.30), **POING)
        s.S['repos'] = s.boucle(4., c, dict(resp=[(1.6, 2, 0)], bas=[((.03, 0, 0), 1, .2), ((0, 0, -.016), 2, .5)], gen=[(.10, 2, .5)], pen=[(1.1, 1, .2)], tor=[(2.4, 1, .6)], tete=[((3., 0, 0), 1, -.7), ((0, 1.6, .6), 2, .9)], reg=[((.8, 0), 1, -.3)], epD=[(.10, 2, 0)], epG=[(.10, 2, .1)], UD=[((.03, -.02, .02), 2, 0)], UG=[((-.03, -.02, .02), 2, .1)], FD=[((.04, -.05, .03), 2, -.4)], FG=[((-.04, -.05, .03), 2, -.5)], HD=[((.03, -.05, .02), 2, -.9)], HG=[((-.03, -.05, .02), 2, -1.)], oD=[((.05, .05, .05, .05, .05), 1, 0)], oG=[((.05, .05, .05, .05, .05), 1, 1.)])); s.boucles.add('repos')
        # poing dans la paume, deux fois
        PA = b('G', (.34, -.66, -1.46), H=(-.62, -.78, .02), P=(-.10, .10, .99), main='moufle', coude=(1., .2, -.4)); ARME = b('D', (.90, -.66, -.62), H=(-.20, -.80, .56), P=(-.60, -.50, -.62), coude=(1., .4, -.1), **POING); COUP = b('D', (.62, -.86, -1.02), H=(-.58, -.62, -.52), P=(-.50, .30, -.80), coude=(1., .2, -.1), **POING)
        g('frappe', 3.0, [(.34, .28, {**PA, **ARME, 'tor': -12, 'bas': (.02, .03, -.04), 'av': -2, 'tete': (6, -3, 2), 'src': .3, 'pente': .3}), (.50, .12, {**COUP, 'tor': 8, 'av': 6, 'bas': (-.02, -.03, -.08), 'gen': .4, 'tete': (-2, 7, -2), 'src': -.3, 'pente': .7, 'x': (0, 0, 1., 0, 0, 0, 0, 0)}), (.66, .12, {'x': (0,) * 8}), (.98, .24, {**ARME, 'tor': -10, 'bas': (.02, .02, -.04), 'gen': .15, 'av': 0, 'tete': (6, -2, 2)}), (1.16, .12, {**COUP, 'tor': 8, 'av': 7, 'bas': (-.02, -.03, -.09), 'gen': .45, 'tete': (0, 7, -2), 'x': (0, 0, 1.15, 0, 0, 0, 0, 0)}), (1.32, .12, {'x': (0,) * 8}), (1.75, .34, {'tete': (8, -4, 4), 'src': .4, 'pente': .2, 'bas': (0, 0, -.03), 'gen': .1, 'av': 2, 'tor': -2})])
        # il montre ses muscles
        g('muscle', 3.2, [(.46, .38, {**b('D', (1.00, -.22, -.16), H=(-.50, -.16, .85), P=(-.85, .10, -.45), coude=(.9, .1, -.9), ep=.5, **POING), **LOIN, 'pen': -3, 'tor': -6, 'bas': (-.03, 0, -.02), 'tete': (17, -1, 5), 'reg': (1.8, .4), 'src': .4, 'mus': (1., 0)}), (.95, .30, {**b('D', (.92, -.26, -.12), H=(-.64, -.20, .74), P=(-.78, .10, -.60), coude=(.9, .1, -.9), ep=.8, **POING), 'mus': (1.9, 0), 'tete': (18, 2, 6), 'bas': (-.03, 0, -.05), 'gen': .3}), (1.30, .26, {**b('D', (1.00, -.22, -.16), H=(-.50, -.16, .85), P=(-.85, .10, -.45), coude=(.9, .1, -.9), ep=.5, **POING), 'mus': (.9, 0), 'tete': (4, -3, 2), 'reg': (0, 0), 'src': .8, 'bas': (-.03, 0, -.01), 'gen': .05}), (1.66, .28, {**b('D', (.92, -.26, -.12), H=(-.64, -.20, .74), P=(-.78, .10, -.60), coude=(.9, .1, -.9), ep=.8, **POING), 'mus': (2., 0), 'tete': (8, 1, 4), 'gen': .3, 'bas': (-.03, 0, -.05)}), (2.15, .34, {'mus': (.4, 0), 'src': .5, 'tete': (2, -3, 0)})])
        # il écrase un caillou dans sa main
        TIENT = b('D', (.72, -.72, -.98), H=(-.06, -.97, .22), P=(-.12, .20, .97), main='moufle', coude=(.8, .4, -.7))
        g('caillou', 3.5, [(.48, .40, {**TIENT, **LOIN, 'x': (1., 0, 0, 0, 0, 0, 0, 0), 'tete': (12, 3, 3), 'reg': (1.4, -.5), 'tor': -5, 'src': .4, 'bas': (-.02, 0, -.04)}), (.95, .34, {**b('D', (.76, -.74, -.84), H=(-.04, -.94, .34), P=(-.16, .30, .94), main='moufle', coude=(.8, .4, -.7)), 'tete': (9, -3, 4), 'reg': (0, 0), 'src': .7}), (1.45, .26, {**b('D', (.70, -.74, -.96), H=(-.08, -.97, .20), P=(-.12, .20, .97), main='serre', coude=(.8, .4, -.7)), 'x': (1., 1., 0, 0, 0, 0, 0, 0), 'pente': .8, 'src': -.3, 'tete': (11, 7, 2), 'bas': (-.01, 0, -.09), 'gen': .45, 'av': 7, 'mus': (.8, 0), 'epD': .3}), (1.85, .3, {'pente': .5, 'mus': (1., 0)}), (2.35, .32, {**b('D', (.74, -.68, -.94), H=(.05, -.97, .20), P=(-.20, .05, .97), main='large', coude=(.8, .4, -.7)), 'x': (1., 1., 0, 1., 0, 0, 0, 0), 'pente': 0, 'src': .7, 'tete': (6, -4, 4), 'bas': (-.02, 0, -.02), 'gen': .05, 'av': 1, 'mus': (0, 0), 'epD': 0}), (2.72, .2, {'x': (0, 0, 0, 0, 0, 0, 0, 0)})])
        # quelques coups dans le vide
        GA = {**b('D', (.72, -.70, -.78), H=(-.30, -.60, .74), P=(-.72, .50, -.48), coude=(1., .2, -.7), **POING), **b('G', (.86, -.46, -1.22), H=(-.18, -.84, .46), P=(-.78, .30, -.52), coude=(1., .2, -.7), **POING)}
        g('boxe', 3.0, [(.34, .28, {**GA, 'bas': (.02, 0, -.08), 'gen': .35, 'av': 5, 'tete': (4, 4, 0), 'pente': .5, 'tor': -3}), (.56, .13, {**b('D', (.62, -1.28, -.60), H=(-.14, -.98, .05), P=(-.25, .05, -.96), coude=(1., .3, -.3), ep=.4, **POING), 'tor': 7, 'bas': (.04, -.06, -.08), 'x': (0, 0, 0, 0, 1., 0, 0, 0)}), (.78, .18, {**GA, 'tor': -2, 'bas': (.01, 0, -.06), 'x': (0,) * 8}), (1.02, .14, {**b('D', (.62, -1.28, -.60), H=(-.14, -.98, .05), P=(-.25, .05, -.96), coude=(1., .3, -.3), ep=.4, **POING), 'tor': 8, 'bas': (.05, -.07, -.08), 'x': (0, 0, 0, 0, 1., 0, 0, 0)}), (1.24, .18, {**GA, 'tor': 6, 'bas': (-.03, 0, -.10), 'gen': .5, 'x': (0,) * 8}), (1.52, .17, {**b('D', (.78, -.92, -.34), H=(-.16, -.34, .92), P=(-.20, .92, .25), coude=(.9, .3, -.8), ep=.8, **POING), 'tor': -9, 'bas': (.02, -.03, .02), 'gen': 0, 'av': -4, 'tete': (8, -7, 4), 'src': .3, 'x': (0, 0, 0, 0, 1.2, 0, 0, 0)}), (1.95, .30, {'x': (0,) * 8, 'tete': (6, 0, 2), 'pente': .1, 'src': .5, 'bas': (0, 0, -.04), 'gen': .15, 'av': 2, 'tor': -2})])
        # « moi » : il se frappe la poitrine, fier
        TORSE = b('D', (.56, -.78, -.98), H=(-.84, .36, .10), P=(-.10, .55, -.82), coude=(1., .1, -.2), **POING)
        g('torse', 2.9, [(.34, .28, {**b('D', (.74, -.94, -.96), H=(-.80, -.05, .26), P=(-.10, .55, -.82), coude=(1., .1, -.2), **POING), **LOIN, 'tor': -5, 'tete': (4, -3, 2), 'src': .4}), (.50, .12, {**TORSE, 'av': -3, 'bas': (0, .02, -.05), 'tete': (3, -7, 3), 'src': .6, 'x': (0, 0, 0, 0, 0, .8, 0, 0)}), (.74, .18, {**b('D', (.70, -.94, -.96), H=(-.80, -.05, .26), P=(-.10, .55, -.82), coude=(1., .1, -.2), **POING), 'x': (0,) * 8}), (.92, .12, {**TORSE, 'av': -5, 'tete': (5, -9, 4), 'bas': (0, .03, -.03), 'x': (0, 0, 0, 0, 0, .9, 0, 0)}), (1.5, .3, {'x': (0,) * 8, 'tete': (7, -5, 5), 'src': .5}), (2.0, .32, {**b('D', (.80, -.70, -1.0), H=(.06, -.96, .26), P=(-.20, -.20, .95), main='large', coude=(.8, .4, -.7)), 'av': 1, 'tete': (6, 1, 2), 'src': .5, 'tor': -3})])
        # gêné, il se gratte derrière la tête
        t = g('gratte', 3.2, [(.50, .42, {**b('D', (1.04, .02, -.18), H=(-.84, .22, .48), P=(-.66, .10, -.74), main='moufle', coude=(1., .2, -.3), ep=.8), **LOIN, 'tete': (-9, 4, -7), 'reg': (-1.6, .2), 'src': 1.1, 'pente': -.5, 'pen': 1.5, 'tor': -3}), (1.75, .34, {'tete': (4, -2, -3), 'reg': (.3, 0), 'src': .9}), (2.25, .36, {**b('D', (.84, -.64, -1.06), H=(.14, -.97, .10), P=(-.25, -.25, .93), main='large', coude=(.8, .4, -.7), ep=.2), 'tete': (5, 2, 2), 'src': .5, 'pente': 0})])
        n = len(t['pen']); k = np.arange(n) / IPS; w = (lisse(.5, .7, k) * (1 - lisse(1.6, 1.85, k)))[:, None]; a = 2 * math.pi * 3.2 * k; t['HD'] = t['HD'] + w * np.stack([.05 * np.sin(a), 0 * a, .16 * np.sin(a)], 1); t['FD'] = t['FD'] + w * np.stack([0 * a, 0 * a, .05 * np.sin(a + .4)], 1)
        # il parle, tout simplement : un poing qui s'ouvre à peine, un coup de menton
        g('parle1', 3.5, [(.50, .44, {**b('D', (.88, -.48, -1.14), H=(.20, -.86, -.20), P=(-.70, -.20, .55), main='moufle', coude=(.9, .4, -.5)), 'tete': (6, 1, 2), 'src': .2, 'tor': -3, 'bas': (.02, 0, -.05)}), (.95, .32, {**b('D', (.90, -.55, -1.04), H=(.24, -.92, .06), P=(-.45, -.25, .82), main='moufle', coude=(.9, .4, -.5)), 'tete': (8, -3, 3), 'src': .4}), (1.30, .28, {**b('D', (.88, -.51, -1.12), H=(.22, -.92, -.08), P=(-.45, -.25, .82), main='moufle', coude=(.9, .4, -.5)), 'tete': (6, 4, 1), 'src': .1, 'gen': .25}), (1.90, .42, {**b('D', (.92, -.40, -1.16), H=(.24, -.74, -.52), P=(-.85, 0, .25), main='moufle', coude=(.9, .4, -.5)), 'tete': (-4, -1, -3), 'src': .35, 'gen': .12, 'reg': (-.8, 0)}), (2.40, .34, {'tete': (2, 2, 1), 'reg': (0, 0), 'src': .1})])
        g('parle2', 3.3, [(.48, .42, {**b('G', (.92, -.42, -1.13), H=(.20, -.84, -.24), P=(-.72, -.15, .55), main='moufle', coude=(.9, .4, -.5)), 'tete': (-7, 1, -3), 'src': .2, 'tor': 4, 'bas': (-.03, 0, -.05)}), (.98, .36, {**b('G', (.94, -.49, -1.04), H=(.26, -.90, .04), P=(-.45, -.25, .82), main='moufle', coude=(.9, .4, -.5)), 'tete': (-4, -3, -1), 'src': .4}), (1.38, .30, {**b('G', (.92, -.45, -1.11), H=(.22, -.90, -.10), P=(-.50, -.22, .80), main='moufle', coude=(.9, .4, -.5)), 'tete': (-6, 4, -2), 'src': .1, 'gen': .26}), (1.98, .42, {'tete': (5, -1, 3), 'src': .3, 'gen': .12}), (2.42, .30, {'tete': (3, 2, 1), 'src': .1})])
        g('parle3', 3.0, [(.44, .36, {'tete': (7, -4, 3), 'src': .4, 'bas': (.03, 0, -.045), 'epD': .2, 'epG': .2}), (.84, .30, {'tete': (5, 5, 1), 'src': 0, 'gen': .28, 'epD': 0, 'epG': 0}), (1.36, .36, {**b('D', (.92, -.36, -1.19), H=(.24, -.62, -.72), P=(-.92, .05, 0.), main='moufle'), **b('G', (.94, -.31, -1.19), H=(.26, -.58, -.74), P=(-.92, .05, 0.), main='moufle'), 'tete': (-5, -2, -4), 'src': .4, 'gen': .12, 'bas': (-.02, 0, -.045)}), (1.84, .32, {'tete': (-2, 4, -2), 'src': .05, 'gen': .2}), (2.25, .30, {'tete': (3, -1, 2), 'src': .2, 'gen': .15})])
        # --- cri : il rugit, les poings serrés de chaque côté, le sol saute sous lui
        K = lambda k, W: b(k, W, H=(.10, -.80, .58) if k == 'D' else (.16, -.72, .60), P=(-.62, .50, .58), coude=(1., .5, .0), ep=.7, **POING)
        cri = s.pose(K('D', (.96, -.46, -1.06)), K('G', (1.06, -.24, -1.14)), {'bas': (0, .03, -.12), 'gen': .5, 'av': -6, 'tete': (-2, -12, 0), 'to': (0, .02, .02), 'src': -.3, 'pente': 1., 'pup': .7, 'her': 1., 'resp': 2.2, 'jD': (.26, -.10, 0), 'jG': (.24, .08, 0), 'x': (0, 0, 0, 0, 0, 0, 1., 0), 'mus': (1., 1.)})
        s.S['crie_debut'] = s.suite(.50, [(.10, .09, {'bas': (0, -.02, -.16), 'gen': .9, 'av': 12, 'tete': (4, 12, 0), 'pente': .9, 'src': -.3, **b('D', (.80, -.62, -1.20), H=(-.3, -.8, .3), P=(-.7, .5, .4), **POING), **b('G', (.86, -.50, -1.24), H=(-.3, -.8, .3), P=(-.7, .5, .4), **POING), 'resp': 2.}), (.26, .15, cri)], fin=False, souffle=0, vie=0, vif=1.8, arrive=cri)
        s.S['crie'] = s.boucle(.8, cri, dict(bas=[((.010, 0, .008), 7, 0), ((0, 0, -.022), 2, 0)], gen=[(.14, 2, 0)], tete=[((1.6, 1., 1.3), 7, 0), ((2.2, 1.6, 1.), 1, .3)], av=[(1.2, 2, .4)], resp=[(.3, 2, 0)], her=[(.13, 5, 0)], pen=[(1.0, 1, 0)], UD=[((.02, -.02, .07), 2, 0), ((.01, 0, .02), 7, 0)], UG=[((-.02, -.02, .07), 2, .3), ((.01, 0, .02), 7, 1.)], FD=[((.02, -.03, .10), 2, -.4), ((.02, .01, .02), 7, .5)], FG=[((-.02, -.03, .10), 2, -.1), ((.02, .01, .02), 7, 1.5)], HD=[((.02, -.03, .08), 2, -.8)], HG=[((-.02, -.03, .08), 2, -.5)], mus=[((.25, .25), 2, 0)])); s.boucles.add('crie')
        s.S['crie_fin'] = s.suite(1.25, [(.28, .24, {**b('D', (.94, -.44, -1.20), H=(.12, -.66, -.66), P=(-.9, .1, -.3), main='moufle', ep=.1), **b('G', (.94, -.44, -1.12), H=(.12, -.66, -.64), P=(-.9, .1, -.3), main='moufle', ep=.1), 'bas': (0, 0, -.14), 'gen': .7, 'av': 9, 'tete': (2, 8, 1), 'to': (0, 0, 0), 'pente': .2, 'src': .2, 'pup': 1., 'her': .1, 'resp': -1.4, 'x': (0,) * 8, 'mus': (0, 0), 'jD': (.18, -.08, 0), 'jG': (.16, .06, 0)})], depart=cri, souffle=0, vie=.3)
class Erzo(Perso):
    Anim = AnimErzo; oeil = (4,); iris = np.array((.5, -.5)); taille = 1.35; pouce = (.9, .45); plis = (62, 78, 62); plis_pouce = (22, 40, 40); demi = [('Elbow_L', 'ForeArm_L'), ('Elbow_R', 'ForeArm_R'), ('Knee_L', 'Calf_L'), ('Knee_R', 'Calf_R')]; regard_cam = (.21, 0, -1.12); champ = 4.9; poids_x = np.array((.3, .2, .1, .2, .05, .05, .3, 0)); regard0 = (0., .02); pupille = 1.12; paup0 = 0.
    chaines = [((f'Hair_{a}_{x}', f'Hair1_{a}_{x}'), k, 34, .20, .5) for a, k in (('B', 46), ('S', 54), ('F', 62)) for x in 'LR'] + [(('Hair_C', 'Hair1_C'), 44, 32, .20, .5), (('Tail 1', 'Tail 2', 'Tail 3'), 70, 26, .24, .5)]
    def visage(s, bo, p, ferme):
        K = [k for k in s.formes_]; a, e, i_, o_, u_, ni, ba, ferm, col, las, inq = K[:11]; src, pe = float(p['src'][0]), float(p['pente'][0])
        o, l, z, cr, F = {'ferme': (0, 0, 0, 0, {ni: .55}), 'entre': (.012, .004, .004, .004, {e: .42}), 'petite': (.024, .01, .008, .01, {e: .78}), 'grande': (.050, .014, .014, .012, {a: .62}), 'rond': (.044, -.035, .014, 0, {o_: .62}), 'cri1': (.115, .075, .05, .045, {a: 1.1}), 'cri2': (.145, .085, .06, .045, {a: 1.2}), 'souffle': (.03, -.05, .02, 0, {u_: 1.})}[bo]; av = {'rond': -.04}.get(bo, 0)
        d = {}
        for X, k in (('L', 1), ('R', -1)): d['Jaw_.' + X] = (0, av, -o); d['Lip_C_.' + X] = (0, av, z); d['Lip_L_.' + X] = (-l * k, av, -.3 * o); d['Lip_R_.' + X] = (l * k, av * .5, -.25 * o + cr); d['Brow_' + X] = (0, 0, .07 * src - .03 * pe)
        f = max(ferme, float(p['pau'][0])); F = dict(F); F[ferm] = f; F[col] = max(0, pe) * .55 * (1 - f); F[inq] = max(0, -pe) * .8 * (1 - f); return d, {}, F
    def prepare(s, c):
        """Le museau est attaché aux dents du côté sans bouche : on le rattache à la tête, sinon il descend tout entier."""
        W = c.W.tolil(); i, t = c.i['Teeth_Low_.L'], c.i['Head']; W[:, t] = W[:, t] + W[:, i]; W[:, i] = 0; c.W = W.tocsr(); s.formes_ = list(c.formes); s.souffle_de(c)
    def plus(s, j, p, R, dep, ech):
        for X, k in (('L', 0), ('R', 1)):
            m = float(p['mus'][k])
            if abs(m) > .01: ech['UpperArm_' + X] = (1 + .17 * m,) * 3; ech['ForeArm_' + X] = (1 / (1 + .17 * m),) * 3
        h = float(p['her'][0])
        if h:
            for a, u in (('B', -13), ('S', -12), ('F', -9)):
                for X, k in (('L', 1), ('R', -1)): n = f'Hair_{a}_{X}'; R[n] = axe((0, 1, 0), rd(u * k * h)) @ axe((1, 0, 0), rd(7 * h)) @ R.get(n, np.eye(3))
            R['Hair_C'] = axe((1, 0, 0), rd(12 * h)) @ R.get('Hair_C', np.eye(3))
    def poing(s, j, D, k, f=.42, q=.10): X = 'L' if k == 'D' else 'R'; b = j.B[k]; return ap(D[j.c.i['Hand_' + X]], (j.c.o('Hand_' + X) + f * b['h0'] + q * b['p0'])[None])[0]
    def croquis(s, j, nom, i, p, D): x = p['x']; L = []; P = s.poing(j, D, 'D', .55, .26); return ([(P, .24 * x[0] * (1 - x[1]), (150, 160, 170))] if x[0] > .05 and x[1] < .9 else []) + ([(s.poing(j, D, 'D', .75, 0), .3, (60, 230, 255))] if x[2] > .5 else [])
    def accessoires(s, pl):
        import objets as O; A = dict(roc=O.obj(O.caillou('roc', 3)), ecl=[O.obj(O.caillou(f'e{k}', 10 + k)) for k in range(12)], sol=[O.obj(O.caillou(f's{k}', 40 + k)) for k in range(7)]); m = O.fumee('poussiere', '#cfc3b2', .55, .2); A['pou'] = [O.obj(m) for _ in range(8)]; m2 = O.fumee('poussiere2', '#d8cdbd', .45, .2); A['pied'] = [O.obj(m2) for _ in range(8)]
        for o in A['pou'] + A['pied']: o.visible_shadow = False
        import bpy; a = np.linspace(0, 2 * math.pi, 20, endpoint=False); r = np.where(np.arange(20) % 2, .38, 1.) * (1 + .25 * np.sin(np.arange(20) * 2.2)); et = []
        for nm, c, e, q in (('e1', '#ffb300', 1.5, 1.), ('e2', '#fff6c8', 2.2, .62)): me = bpy.data.meshes.new(nm); me.from_pydata([(0, -.01 * (q < 1), 0)] + [(q * u * math.cos(t), -.01 * (q < 1), q * u * math.sin(t)) for t, u in zip(a, r)], [], [(0, 1 + k, 1 + (k + 1) % 20) for k in range(20)]); me.materials.append(O.plastique(c, .5, 0., e)); o = O.obj(me); o.visible_shadow = False; et.append(o)
        A['etoile'] = et; A['l'] = O.lampe('l', '#ffd27a', .2); return A
    def place(s, pl, nom, i, p, D, bo, n):
        import objets as O; A, j, x = pl.acc, pl.j, p['x']; R = j.S[nom]
        X = R['x']; casse = next((k for k in range(n) if X[k, 1] > .5), None) if nom == 'caillou' else None
        P = s.poing(j, D, 'D', .55, .26); v = x[0] > .03 and (casse is None or i < casse); O.met(A['roc'], O.T(*P, rx=20, rz=30, e=.27 * min(1.05, float(x[0])) + 1e-4) if v else None, v)
        if casse is not None and i >= casse: Dc = j.corps({c: q[casse] for c, q in R.items()}); P0 = s.poing(j, Dc, 'D', .55, .20)
        for k, o in enumerate(A['ecl']):
            t = (i - casse) / IPS if casse is not None else -1; a = k * 2.4; z = P0[2] + (1.1 + .5 * math.sin(k * 3.)) * t - 4.6 * t * t if t >= 0 else 0; z = max(z, -2.98) if t >= 0 else 0; w = t >= 0 and t < 1.15; O.met(o, O.T(P0[0] + math.cos(a) * (.10 + .85 * min(t, .9)), P0[1] + math.sin(a) * (.08 + .5 * min(t, .9)), z, rx=300 * t + 40 * k, ry=200 * t, e=(.055 + .035 * ((k * 5) % 4) / 3) * min(1, (1.15 - t) * 5)) if w else None, w)
        for k, o in enumerate(A['pou']): t = (i - casse) / 20. - k * .04 if casse is not None else -1; w = 0 < t < 1; a = k * .8; O.met(o, O.T(P0[0] + math.cos(a) * .42 * t ** .6, P0[1] - .1, P0[2] + math.sin(a) * .30 * t ** .6 - .1 * t, e=(.07 + .17 * t) * min(1, t * 8) * (1 - t) ** .5 + 1e-4) if w else None, w)
        e = max(float(x[2]), .75 * float(x[5])); v = e > .12; Q = s.poing(j, D, 'D', .62, .0) if x[2] > .1 else s.poing(j, D, 'D', .75, -.1)
        for o, q in zip(A['etoile'], (1, 1)): O.met(o, O.T(Q[0], Q[1] - .48, Q[2] + .02, ry=17 * (i % 3), e=.46 * e) if v else None, v)
        A['l'].location = (Q[0], Q[1] - .5, Q[2]); A['l'].data.energy = 30 * e if v else 0
        # cri : le sol saute
        g = float(x[6]); t0 = (i / n * 2) if nom == 'crie' else 0.
        for k, o in enumerate(A['sol']):
            t = (t0 + .5 * (k % 2)) % 1; a = -2.9 + .46 * k * (1 + .06 * math.sin(k * 5)); v = g > .5 and nom == 'crie'; O.met(o, O.T(.05 + 1.5 * math.cos(a), .9 * math.sin(a) * .6 - .2, -2.97 + .30 * 4 * t * (1 - t) * (.6 + .4 * ((k * 3) % 4) / 3), rx=120 * t + 50 * k, rz=40 * k, e=.05 + .035 * ((k * 5) % 3) / 2) if v else None, v)
        for k, o in enumerate(A['pied']): t = (t0 + k / 8 * 2) % 1; v = g > .5 and nom == 'crie'; c = 1 if k % 2 else -1; O.met(o, O.T(c * (.75 + .62 * t ** .7) + .05, -.25 + .12 * k / 8, -2.95 + .16 * t, e=(.08 + .14 * t) * min(1, t * 8) * (1 - t) ** .5 + 1e-4) if v else None, v)
PERSOS = dict(ink=Ink(), luna=Luna(), erzo=Erzo())
