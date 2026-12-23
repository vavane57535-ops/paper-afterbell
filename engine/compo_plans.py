"""Recettes de plans pour les combats composés (compo.py) : fonds qui défilent, contacts, gros coups tenus."""
import math

from engine.compo import (BLANC, CREME, CYAN, NOIR, ORANGE, ROUGE, SENS, VERT, alea, bord, clamp, corps, kf, planche, pointe, _e)


# ------------------------------------------------------------------ temps
def gel(t, *arrets):
    """Temps ralenti/figé : arrets = (debut, durée réelle, temps écoulé pendant l'arrêt). Entre les arrêts le temps est normal."""
    d = 0.
    for a, n, r in arrets:
        if t < a:
            break
        if t < a + n:
            return a - d + (t - a) / n * r
        d += n - r
    return t - d


def boucle(ids, t, v=3):
    return ids[int(t // v) % len(ids)]


def suite(ids, t, v=2):
    """Animation jouée une seule fois ; reste sur la dernière image."""
    return ids[int(clamp(t // v, 0, len(ids) - 1))]


def ids(cle, a, b):
    o = list(planche(cle)[1])
    return tuple(o[o.index('r' + a):o.index('r' + b) + 1])


# ------------------------------------------------------------------ contact au pixel
def repere(cle, iid, champ, vers):
    """Point noté par le dessinateur sur une pose neuve (« touche » ou « frappe »), depuis le centre du corps, orienté ; None sinon."""
    q = planche(cle)[1][iid if iid.startswith('r') else 'r' + iid].get(champ)
    if not q:
        return None
    cx, _, cy = corps(cle, iid)
    s = SENS.get(cle, 1)
    return (q[0] + 1.5 - cx) * (1 if (vers or s) == s else -1), q[1] + 1.5 - cy


def contact(cA, iA, xa, ya, e, versA, cV, iV, versV, yv=None, prof=3., rot=0., ou='avant', eV=None):
    """Place la victime pour que le poing/pied de A s'enfonce de `prof` px dans son dessin.
    Rend (x de la victime, y de la victime, x du contact, y du contact)."""
    eV = eV or e
    dx, dy = repere(cA, iA, 'frappe', versA) or pointe(cA, iA, ou, versA)
    r = math.radians(rot)
    X, Y = xa + (dx * math.cos(r) - dy * math.sin(r)) * e, ya + (dx * math.sin(r) + dy * math.cos(r)) * e
    q = repere(cV, iV, 'touche', versV)
    if q:                                            # le coup arrive exactement là où le dessin le reçoit
        return X - q[0] * eV, Y - q[1] * eV, X, Y
    yv = Y if yv is None else yv
    b = bord(cV, iV, versV, round((Y - yv) / eV), -versA)
    return X - b * eV - versA * prof * e, yv, X, Y


def pieds(cle, iid, y_sol, e):
    """y du centre du corps pour que les pieds touchent y_sol."""
    _, by, cy = corps(cle, iid)
    return y_sol - (by - cy) * e


# ------------------------------------------------------------------ fonds
def q8(v):
    return int(round(v / 8.)) * 8


def course(S, v, hor=690, lignes=True, ciel=-430, sens=1, arbres=True, ville=True, cloture=True, t=None, ech=1.):
    """Cour qui défile à v px/image (sens 1 : les persos vont vers la droite)."""
    t = S.t if t is None else t
    d = v * t * sens
    f = min(96, q8(v * .7))
    S.aplat((212, 192, 173), (212, 192, 173))     # jamais de coin noir quand la caméra penche
    S.fond('ciel', d * .02 + 300, ciel, p=.12)
    if ville:
        S.fond('ville', d * .10 + 500, base=hor + 30, p=.25)
    if arbres:
        S.fond('arbres', d * .35, base=hor + 45, p=.45, flou=(min(48, q8(v * .25)), 1) if v > 30 else 0)
    if cloture:
        S.fond('cloture', d * .62, base=hor + 60, p=.7, flou=(min(80, q8(v * .5)), 1) if v > 20 else 0)
    S.fond('sol_course', d, y=hor, p=1., flou=(f, 1) if f > 8 else 0)
    if lignes and v > 30:
        S.lignes(int(14 + v * .16), 0 if sens > 0 else 180, v=v * 1.6, al=.62)


def ciel_seul(S, v=(0, 0), haut=False, ech=1., nuages=True, x0=0, y0=0, ny=560, ang=None, lignes=0):
    """Plein ciel : v = défilement (px/image) du monde."""
    n = 'ciel_haut' if haut else 'ciel'
    h = 1620 * 1.2 if n == 'ciel' else 2160
    y = max(1080 + 190 - h, min(-190, y0 - 190 - v[1] * S.t * .12))      # jamais de bord visible, même penché
    S.fond(n, x0 + v[0] * S.t * .12, y, ech * (1.2 if n == 'ciel' else 1.), p=.2)
    S.ton((.86, .90, .98))
    if nuages:
        S.fond('nuages_pres', x0 + v[0] * S.t * .8, ny if not v[1] else 1300 - (v[1] * S.t * .8 + 500) % 2600, 1., p=.8,
               flou=(min(64, q8(abs(v[0]) * .3)), min(64, q8(abs(v[1]) * .3))) if max(map(abs, v)) > 20 else 0)
    if lignes:
        S.lignes(lignes, math.degrees(math.atan2(v[1], v[0])) if ang is None else ang, v=max(120, math.hypot(*v) * 1.5), al=.7)


NUIT = dict(mul=(.40, .62, .60), add=(0, 6, 14))              # après la révélation de Tango : ciel vert d'orage
OR = dict(mul=(1.12, .80, .58), add=(16, 0, -6))              # final : soleil couchant
POUSSIERE = dict(mul=(.72, .70, .72), add=(34, 30, 34), cont=.86)


# ------------------------------------------------------------------ gros coups
def impact_fort(S, t, x, y, coul='feu', dirn=None, r=430, lum=True, var=0, n=30, ray=True, tenu=9):
    """Tout ce qui entoure un coup tenu (à dessiner ENTRE le fond et les persos, puis `impact_devant`)."""
    if t < 0:
        return
    if ray and t < 4:                                # un flash de rayons, pas un fond permanent
        S.rayons(x, y, n, al=.55 * (1 - t / 4), r0=r * .55, ep=24)
    S.eclat(x, y, r, t, coul, var, dur=13, dirn=dirn, tenu=tenu)


def impact_devant(S, t, x, y, r=260, var=0, coul=(255, 214, 90), n=26, A=26):
    """Petite boule blanche SUR le contact, 2 images (elle ne cache pas la pose), étincelles, secousse, bords colorés."""
    if t < 0:
        return
    if t < 4:
        k = (1., .8, .4, .15)[int(t)]
        S.lumiere(x, y, r * (.52 + .1 * t), BLANC, k, 'boule')
        S.lumiere(x, y, r * 1.6, BLANC, .4 * k, 'halo')
    S.etincelles(x, y, t, n, 40, coul, var)
    S.secoue(t, A, 12)
    S.chroma += max(0., 9 - 1.1 * t)
