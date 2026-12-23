"""Scène 29 « Go Erzo ! » — bases communes : musique, bruitages, recettes propres à ce combat.

Grammaire de lecture : Erzo est à DROITE (il regarde à gauche), son adversaire à GAUCHE. Quand l'adversaire domine,
tout part vers la droite ; quand Erzo domine, tout part vers la gauche. Couleurs : faux Evan bleu, Tango vert, Erzo rouge/orange.
"""
import json
import math
import os

from engine import compo
from engine.compo import *                       # noqa
from engine.compo import _e
from engine.compo_film import Montage, principal
from engine.compo_plans import *                 # noqa

compo.planche('tangoc')                          # chargée une fois, avant les processus de rendu

E, F, T, TG = 'erzo', 'faux', 'tangoc', 'tango'
SEG = [(0., 10.519), (70.147, 93.646), (102.191, 127.658), (134.068, 151.208), (157.663, 185.80)]
_s = json.load(open(os.path.join(compo.RACINE, 'assets/music/film3/reason_gods_can_die.sections.json')))
M = Montage('s29_combat', 'assets/music/film3/reason_gods_can_die.mp3', SEG, _s['mesures'], 6.5, .80)
_g = json.load(open(os.path.join(compo.RACINE, 'assets/sfx/dbz/groupes.json')))


def _n(base, n, pre=''):
    return [f'{pre}{base}_{i:02d}' for i in range(1, n + 1)]


M.GROUPES = {k: v for k, v in _g.items() if isinstance(v, list)} | {
    'lourd': _n('combat/coups/coup_poing_tres_lourd', 5), 'mat': _n('combat/coups/coup_poing_lourd', 10),
    'fouet': _n('combat/coups/coup_leger_fouette', 12), 'garde': _n('combat/parades/parade_garde', 6),
    'garde_lourde': _n('combat/parades/parade_lourde', 3), 'souffle': _n('combat/whoosh/whoosh_lourd', 17),
    'mur': _n('puissance/debris/effondrement_beton', 7), 'gravats': _n('puissance/debris/retombee_debris', 5),
    'pierre': _n('combat/sol/impact_pierre', 4), 'cailloux': _n('combat/sol/debris_pierres', 10),
    'bois': _n('combat/sol/fracas_bois', 2), 'verre': _n('puissance/verre/verre_brise', 11),
    'verre_gros': _n('puissance/verre/verre_fracas', 3), 'corps': _n('combat/chutes/chute_corps_sol', 5),
    'sol_lourd': _n('combat/chutes/impact_sol_lourd', 8), 'boum': _n('puissance/explosions/explosion_enorme', 6),
    'boum2': _n('puissance/explosions/explosion_moyenne', 9), 'flamme': _n('puissance/feu/boule_de_feu', 7),
    'elec': _n('puissance/electricite/arc_electrique', 4), 'metal': _n('combat/metal/metal_clang_fonte', 10),
    'claque': _n('combat/coups/claque', 9),
    'metal_gros': _n('combat/metal/metal_grave', 3), 'pop': _n('puissance/teleportation/disparition_pop', 6),
    'cri': _n('voix/combat_hommes/cri_attaque_homme', 6), 'aie': _n('voix/combat_hommes/coup_recu_homme', 6),
    'mal': _n('voix/combat_hommes/douleur_homme', 12), 'effort': _n('voix/combat_hommes/effort_homme', 10),
    'vent': _n('puissance/vent/rafale', 7), 'vent_long': _n('puissance/vent/vent_continu', 8),
}
# un coup = plusieurs couches : la claque de Dragon Ball + un vrai choc grave
M.COUCHES = {
    'coup': [('coup2', .75), ('mat', .8)], 'gros': [('coup3', .9), ('lourd', 1.)],
    'mega': [('coup4', 1.), ('lourd', 1.), ('boum2', .55)], 'bloc': [('garde_lourde', 1.), ('coup2', .4)],
    'crash': [('mur', 1.), ('explosion2', .5), ('gravats', .6)], 'sol': [('sol_lourd', 1.), ('pierre', .8), ('gravats', .5)],
    'explose': [('explosion3', .9), ('boum', .8), ('mur', .5)],
}

# aucun souffle qui traîne (« bruits d'aspirateur ») : on coupe court après le pic
M.COUPE = {'explosion1': .7, 'explosion2': 1.1, 'explosion3': 2.6, 'mur': 1.2, 'rafale': 1.0, 'charge': 1.1, 'grondement': 1.2, 'aura': 1.2,
           'boum': 1.6, 'flamme': .7, 'dash': .5, 'dbz/aura': 1.2, 'dbz/charge': 1.2, 'dbz/sol': 1.2, 'dbz/explosion': .9, 'dbz/divers': .9}

ERZO_C, FAUX_C, TANGO_C = (240, 24, 0), (0, 60, 228), (57, 255, 20)

NUIT_B = dict(mul=(.34, .50, .56), add=(4, 10, 24), cont=1.05)


def rouge(S, x, y, k=1.):
    S.fond_rayons((58, 8, 18), (255, 104, 36), x, y, var=S.t // 2, contraste=k)


def bleu(S, x, y, k=1.):
    S.fond_rayons((8, 12, 52), (70, 170, 255), x, y, var=S.t // 2, contraste=k)


def vert(S, x, y, k=1.):
    S.fond_rayons((4, 26, 20), (60, 236, 90), x, y, var=S.t // 2, contraste=k)


def violet(S, x, y, k=1.):
    S.fond_rayons((26, 8, 48), (190, 96, 255), x, y, var=S.t // 2, contraste=k)


# image suivante de la même animation, sur la planche : le coup continue au lieu de rester figé
APRES = {(E, '16_17'): '16_18', (E, '15_21'): '15_22', (E, '15_22'): '15_23', (E, '1_14'): '1_15', (E, '10_2'): '10_3', (E, '9_11'): '9_12',
         (F, '33_4'): '33_5', (F, '50_0'): '50_1', (F, '48_1'): '48_2', (F, '49_1'): '49_2',
         (T, '7_12'): '7_13', (T, '7_14'): '7_15', (T, '7_17'): '7_18', (T, '8_5'): '8_6', (T, '7_7'): '7_8', (T, '7_2'): '7_3', (T, '10_6'): '10_7'}


def frappe(S, k, A, iA, V, iV, xa, ya, e, vers, fond=None, coul='feu', prof=4., yv=None, ra=0., rv=8., da=1.2, dv=2.4,
           z=((0, 1.16), (4, 1., 'out'), (30, 1.08, 'lin')), roul=-3., r=430, var=0, ou='avant', devant=True, A_=26, R=230,
           rayons=True, dy=0., etin=(255, 214, 90), tenu=9, ombre=None, ejec=6.):
    """Coup TENU : fond abstrait, éclat derrière la victime, contact au pixel, boule blanche brève, étincelles, secousse."""
    S.cam.z = kf(k, *z)
    S.cam.r += roul * (1.4 - .4 * clamp(k / 5))
    xa2 = xa + k * da * vers
    xv, yv2, X, Y = contact(A, iA, xa2, ya, e, vers, V, iV, -vers, yv=yv, prof=prof, rot=ra, ou=ou)
    if fond:
        fond(S, X, Y)
    impact_fort(S, k, X, Y, coul, r=r, var=var, ray=rayons, tenu=tenu)
    g = kf(k, (0, 1.12), (3, 1., 'out'))                         # la victime est écrasée par le choc puis reprend sa forme
    # arrêt sur l'impact (elle tremble, collée au poing), puis elle est VRAIMENT éjectée, avec l'image suivante de sa planche
    q = max(0., k - 5)
    ej = ejec * e / 18 * q ** 1.45
    tr = 5 * (-1) ** k * clamp(1 - k / 6)
    if k >= 7:
        iV = APRES.get((V, iV), iV)
        iA = APRES.get((A, iA), iA)
    for j in (2, 1):                                             # traînée courte pendant l'éjection
        if q > 1:
            S.perso(V, iV, xv + (k * dv + ej * (1 - .22 * j)) * vers, yv2 + dy * k, e, vers=-vers, rot=rv * vers * (1 + .02 * k), al=.26 / j)
    S.perso(V, iV, xv + (k * dv + ej) * vers + tr, yv2 + dy * k - .25 * ej, e, vers=-vers, rot=rv * vers * (1 + .02 * k) + .035 * ej * vers, sx=2 - g, sy=g, ombre=ombre)
    S.perso(A, iA, xa2 + .22 * ej * vers, ya, e, vers=vers, rot=ra, ombre=ombre)
    if devant:
        impact_devant(S, k, X, Y, R, var, etin, A=A_)
    return X, Y


def elan(S, t, n, A, iA, xa0, xa1, y, e, vers, coul, ang=0., y0=None, k=1.35, L=1500, w=(20, 260)):
    """Arrivée étirée de l'attaquant (n images) avec sa traînée en cône."""
    u = _e(clamp(t / n), 'in2')
    x = xa0 + (xa1 - xa0) * u
    y0 = y if y0 is None else y0
    yy = y0 + (y - y0) * u
    S.cone(x - vers * L, yy - math.tan(math.radians(ang)) * L * vers, x, yy, w[0], w[1], coul, .85)
    S.perso(A, iA, x, yy, e, vers=vers, rot=ang, etire=(ang, k), flou=(70 * math.cos(math.radians(ang)), 70 * math.sin(math.radians(ang))))
    return x, yy


def cour(S, hor=600, z=0., ox=0., brume=((206, 222, 236), .75), ecole=True, dalle=900., lum=.80):
    """La cour, à l'arrêt ou en travelling lent (ox) : ciel, école, sol en perspective."""
    S.fond('ciel', 300 + ox * .05, -620, p=.15)
    S.fond('ville', 200 + ox * .12, base=hor + 26, p=.3)
    if ecole:
        S.objet('ecole', 1010 - ox * .3, hor + 22, .5, p=.45)
    S.fond('arbres', 700 + ox * .4, base=hor + 40, ech=.62, p=.5)
    S.sol(hor, ox * 1.2, z, haut=dalle, brume=brume, lum=lum)


def pres(S, v, sens=1, hor=700, z=1.75, t=None, **k):
    """Même cour, cadrée serré derrière un corps à corps : tout est grand et filé."""
    c = S.cam
    S.cam = Cam(960, 640, z, c.r)
    course(S, v, hor=hor, sens=sens, t=t, lignes=False, **k)
    S.cam = c
    S.lignes(26, 0 if sens > 0 else 180, v=v * 1.8, al=.6)


def mur_file(S, v, sens=1, ech=.8, ton=(.72, .66, .70), y=0, t=None):
    """Le mur de l'école qui défile juste derrière eux."""
    t = S.t if t is None else t
    S.fond('mur', v * t * sens, -300 + y, ech, p=1., flou=(min(96, q8(v * .7)), 1) if v > 16 else 0)
    S.ton(ton)
    if v > 40:
        S.lignes(30, 0 if sens > 0 else 180, v=v * 1.7, al=.55)


def trou(S, x, y, r, var=0, g=1., coul=(30, 22, 28)):
    """Cratère dans un mur : fissures, creux sombre, lèvres claires."""
    S.fissures(x, y, r * 2.3, var, 13, 9, g=g)
    rg = alea('trou', var)
    n = 16
    P = [(x + math.cos(i * TAU / n) * r * g * rg.uniform(.72, 1.1), y + math.sin(i * TAU / n) * r * g * rg.uniform(.72, 1.1)) for i in range(n)]
    for c, d in (((236, 214, 196), 1.07), (coul, 1.), (tuple(max(0, v - 14) for v in coul), .72)):
        q = np.round([S.ecran(x + (a - x) * d, y + (b - y) * d) for a, b in P]).astype(np.int32)
        cv2.fillPoly(S.im, [q], bgr(c))
