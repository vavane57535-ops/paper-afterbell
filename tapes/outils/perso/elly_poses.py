"""Pose « mains dans les poches » d'Elly : cinématique inverse du bras, posée après les animations (rotations locales)."""
import os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils'))
from corps import rig
from scipy.spatial.transform import Rotation as Ro
n = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def base(x, y): x = n(x); z = n(np.cross(x, y)); return np.stack([x, np.cross(z, x), z], 1)
def bras(s, c, poignet, main, coude):
    m = np.array([c, 1, 1]); S = 'G' if c > 0 else 'D'; a, b, w = [s.P[o + S] for o in ('bras_', 'avant_', 'main_')]; T = np.array(poignet) * m; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(w - b); D = T - a; L = min(np.linalg.norm(D), (l1 + l2) * .995); u = n(D); k = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = np.sqrt(max(0, l1 * l1 - k * k)); po = np.array(coude) * m; po = n(po - u * (po @ u)); E = a + u * k + po * h
    d0 = n(b - a); pl0 = np.array([0, 0, 1.]); e1, e2 = n(E - a), n(T - E); dev = np.array([-.35 * c, 0, 1.]); R1 = base(e1, dev) @ base(d0, pl0).T; R2 = base(e2, dev + [0, .8, 0]) @ base(n(w - b), pl0).T; R3 = base(n(np.array(main) * m), [0, 1, .15]) @ base(d0, pl0).T; q = lambda R: [round(float(x), 5) for x in Ro.from_matrix(R).as_quat()]
    return {'epaule_' + S: [0, 0, 0, 1], 'bras_' + S: q(R1), 'avant_' + S: q(R1.T @ R2), 'main_' + S: q(R2.T @ R3)}
def jambe(S, ecart, lacet, avance=-.07):
    """Jambe à peine fléchie, écartée ; pied à plat, tourné vers l'extérieur."""
    c = Ro.from_euler('XZ', [avance, ecart]); j = Ro.from_euler('X', .13); f = (c * j).inv() * Ro.from_euler('Y', lacet); return {o + S: [round(float(v), 5) for v in r.as_quat()] for o, r in (('cuisse_', c), ('jambe_', j), ('pied_', f))}
def repere(s, col, tor):
    """Dos penché : renvoie (quaternion colonne, quaternion torse, but, sens) ; but et sens ramènent un point ou une direction du repère du bassin dans celui du torse au repos."""
    Rc, Rt = [Ro.from_euler('YXZ', [y, x, z]) for x, y, z in (col, tor)]; Pc, Pt = s.P['colonne'], s.P['torse']; R = Rc * Rt; e = lambda r: [round(float(v), 5) for v in r.as_quat()]
    return e(Rc), e(Rt), lambda P: tuple(R.inv().apply(np.array(P, float) - (Pc + Rc.apply(Pt - Pc))) + Pt), lambda v: tuple(R.inv().apply(np.array(v, float)))
RIG = dict(H=1.75, tete=.338, epaule=.146, hanche=.088, jambe=.475, bras=.272, avant=.236, main=.080, pied=.25, cou=.045)
def poses():
    """« poches » : voûté, tourné d'un quart vers sa droite, tête lourde penchée et rentrée ; sa main gauche dans la poche du devant, coude dehors ; l'autre dans la poche de côté ; un pied devant, l'autre de profil."""
    s = rig(**RIG); e = lambda x, y, z: [round(float(v), 5) for v in Ro.from_euler('YXZ', [y, x, z]).as_quat()]; col, tor, but, sens = repere(s, (.13, 0, -.035), (.15, -.04, -.03))
    M = lambda q: (-q[0], q[1], q[2])
    return dict(poches={'bassin': e(0, -.20, 0), 'colonne': col, 'torse': tor, **bras(s, 1, but((.130, .950, .070)), sens((-.45, -.3, -.8)), sens((1, -.10, -.60))), **bras(s, -1, M(but((-.118, .880, -.035))), M(sens((.3, -.9, 0))), M(sens((-.45, 0, -1)))),
        **jambe('D', -.075, -.86, .05), **jambe('G', .060, .42, -.17), 'cou': e(.02, .04, .0), 'tete': e(-.20, .21, .085)})
