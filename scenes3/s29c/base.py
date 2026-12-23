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

E, F, T, TG = 'erzo', 'faux', 'tangoc', 'tango'
EN, TN = 'erzon', 'tangon'                       # poses dessinées pour ce combat (tools/atelier.py)
for _c in (T, TG, EN, TN):
    compo.planche(_c)                            # chargées une fois, avant les processus de rendu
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


CIEL_OR = dict(mul=(1.10, .74, .56), add=(12, 2, 4))
SOL_OR = dict(mul=(1.08, .72, .56), add=(8, 0, 6))

# Le vrai lieu de chaque plan (retour utilisateur : « beaucoup trop » de fonds verts / rouges à effet de vitesse).
LIEU_ACTE = dict(a='cour', b='cour', c='cour', d='nuit', e='ciel_nuit', f='or', g='or', h='or')
LIEU = dict(c7='mur', c9='mur', c10='mur', c17='ciel', c18='ciel', c19='ciel', e1='nuit', g15='ciel_or')
MURS = dict(c13='ecole', d6='ecole', d12='ecole', b5='ecole', g2='ecole', g4b='ecole', a3='ecole')


def lieu(S):
    c = S.g.split('_')[0]
    return LIEU.get(c) or LIEU_ACTE[c[0]]


def decor(S, d=0., z=None, hor=None, v=0., flou=0., lum=.90, dy=0.):
    """Le lieu réel de l'action, cadré derrière un corps à corps. d = déplacement (px), v = vitesse pour le filé,
    flou = profondeur de champ (px) pour les gros plans. Le cadrage change à chaque plan, jamais pendant le plan."""
    L, c = lieu(S), S.cam
    rg = alea(S.g, 'lieu')
    off = rg.uniform(0, 5200) + d
    hor = rg.uniform(650, 740) if hor is None else hor
    z = rg.uniform(1.5, 1.85) if z is None else z
    if L.startswith('ciel'):
        S.cam = Cam(960, 540, 1 + (z - 1) * .5 + (c.z - 1) * .5, c.r)
        ciel_seul(S, x0=off, ny=rg.uniform(560, 760))
    else:
        S.cam = Cam(960, 640 + dy, z + (c.z - 1) * .7, c.r)
        if L == 'mur':
            S.fond('mur', off, -380, .8, p=1., flou=(min(96, q8(v * .7)), 1) if v > 16 else 0)
            S.ton((.80, .74, .78))
        else:
            course(S, max(v, 1.), hor=hor, t=off / max(v, 1.), lignes=False)
            if MURS.get(S.g.split('_')[0]) == 'ecole':                 # l'école en fond, pour ne pas revoir toujours la même haie
                S.aplat((212, 192, 173), (212, 192, 173))
                S.fond('ciel', off * .02, -430, p=.12)
                S.objet('ecole', 960 - (off % 700) * .5 - d * .4, hor + 60, .95, p=.5)
                S.fond('cloture', off * .62, base=hor + 60, p=.7)
                S.fond('sol_course', off, y=hor, p=1.)
    S.cam = c
    if L in ('nuit', 'ciel_nuit'):
        S.ton(**NUIT_B)
    elif L in ('or', 'ciel_or'):
        S.ton(**CIEL_OR)
    if flou:
        S.im = cv2.GaussianBlur(S.im, (0, 0), max(.6, flou * S.R))
    if lum < 1:
        S.assombrit(lum)


def pz(cle, i):
    """'erzon:ventre1' -> ('erzon', 'ventre1') ; sinon (cle, i)."""
    return tuple(i.split(':')) if ':' in i else (cle, i)


# image suivante de la même animation, sur la planche : le coup continue au lieu de rester figé
APRES = {(E, '16_17'): '16_18', (E, '15_21'): '15_22', (E, '15_22'): '15_23', (E, '1_14'): '1_15', (E, '10_2'): '10_3', (E, '9_11'): '9_12',
         (F, '33_4'): '33_5', (F, '50_0'): '50_1', (F, '48_1'): '48_2', (F, '49_1'): '49_2',
         (T, '7_12'): '7_13', (T, '7_14'): '7_15', (T, '7_17'): '7_18', (T, '8_5'): '8_6', (T, '7_7'): '7_8', (T, '7_2'): '7_3', (T, '10_6'): '10_7',
         (EN, 'ventre1'): 'ventre2', (EN, 'tete_arriere1'): 'tete_arriere2', (EN, 'joue1'): 'joue2', (EN, 'crochet2'): 'crochet3',
         (EN, 'garde1'): 'garde2', (TN, 'ventre1'): 'ventre2', (TN, 'tete_arriere1'): 'tete_arriere2', (TN, 'joue1'): 'joue2'}
# puis, une fois vraiment éjecté, il vole le dos en avant
ENVOL = {(EN, 'ventre2'), (EN, 'joue2'), (EN, 'tete_arriere2'), (TN, 'ventre2'), (TN, 'joue2'), (TN, 'tete_arriere2')}


def corps_a(V, iV, k, ejec=6., n1=5, n2=11):
    """Image de la victime k images après le contact : impact, suite du mouvement, vol plané."""
    c, i = pz(V, iV)
    if k >= (n1 if c in (EN, TN) else 7):
        i = APRES.get((c, i), i)
    if k >= n2 and ejec > 2 and (c, i) in ENVOL:
        i = 'projete1' if k % 6 < 3 else 'projete2'
    return c, i


def cadre(S, *q, marge=56):
    """Recentre (et recule au besoin) la caméra pour que les persos donnés tiennent entiers à l'écran.
    q = (planche, image, x, y, échelle, vers) ; à appeler avant de dessiner."""
    X0, X1, Y0, Y1 = [], [], [], []
    for c, i, x, y, e, v in q:
        im = compo.image(c, i)
        cx, _, cy = corps(c, i)
        g, d = cx * e, (im.shape[1] - cx) * e
        if v != compo.SENS.get(c, 1):
            g, d = d, g
        X0.append(x - g), X1.append(x + d), Y0.append(y - cy * e), Y1.append(y + (im.shape[0] - cy) * e)
    x0, x1, y0, y1 = min(X0), max(X1), min(Y0), max(Y1)
    z = S.cam.z
    zm = min(z, (1920 - 2 * marge) / max(1, x1 - x0), (1080 - 2 * marge) / max(1, y1 - y0))
    S.cam.z = zm
    hx, hy = 960 / zm - marge / zm, 540 / zm - marge / zm
    S.cam.x = min(max(S.cam.x, x1 - hx), x0 + hx)
    S.cam.y = min(max(S.cam.y, y1 - hy), y0 + hy)


def cote(c, i, sens, vers):
    """Distance (px de planche) du centre du corps au bord du dessin, du côté `sens`, quand il regarde vers `vers`."""
    w, cx = compo.image(c, i).shape[1], corps(c, i)[0]
    return cx if (sens < 0) == (vers == compo.SENS.get(c, 1)) else w - cx


def frappe(S, k, A, iA, V, iV, xa, ya, e, vers, fond=True, coul='feu', prof=4., yv=None, ra=0., rv=8., da=1.2, dv=2.4,
           z=((0, 1.16), (4, 1., 'out'), (30, 1.08, 'lin')), roul=-3., r=430, var=0, ou='avant', devant=True, A_=26, R=230,
           rayons=True, dy=0., etin=(255, 214, 90), tenu=9, ombre=None, ejec=6., cam=True):
    """Coup TENU dans le vrai décor : éclat derrière la victime, contact au pixel, boule blanche brève, étincelles, secousse,
    puis la victime est vraiment éjectée et la caméra part avec elle. fond=False : le plan a déjà dessiné son décor."""
    A, iA = pz(A, iA)
    V, iV0 = pz(V, iV)
    S.cam.z = kf(k, *z)
    S.cam.r += roul * (1.4 - .4 * clamp(k / 5))
    xa2 = xa + k * da * vers
    xv, yv2, X, Y = contact(A, iA, xa2, ya, e, vers, V, iV0, -vers, yv=yv, prof=prof, rot=ra, ou=ou)
    g = kf(k, (0, 1.12), (3, 1., 'out'))                         # la victime est écrasée par le choc puis reprend sa forme

    def vol(k):
        """(image, x, y) de la victime k images après le contact : collée au poing, puis VRAIMENT éjectée. Dès qu'elle vole,
        ses jambes et ses bras (qui traînent vers l'attaquant) ont quitté son corps : les deux dessins ne se mélangent pas."""
        q = max(0., k - 5)
        c, i = corps_a(V, iV0, k, ejec)
        ej = ejec * e / 18 * q ** 1.45
        x = xv + (k * dv + ej) * vers
        if i.startswith('projete') and i != iV0:
            x = vers * max(vers * x, vers * X + (cote(c, i, -vers, -vers) - 6 + 1.6 * (k - 11)) * e)
        return c, i, x, yv2 + dy * k - .25 * ej, ej
    q = max(0., k - 5)
    if cam:
        cadre(S, (A, iA, xa2, ya, e, vers), (V, iV0, xv, yv2, e, -vers))
        def manque(kk):
            c, i, x, _, _ = vol(max(0, kk))
            return max(0., vers * (x - S.cam.x) + cote(c, i, vers, -vers) * e + 50 - 960 / S.cam.z)
        S.cam.x += vers * sum(manque(k - n) for n in range(4)) / 4
    if fond:
        fond(S, X, Y) if callable(fond) else decor(S, d=vers * 11 * q ** 1.45 * ejec / 6 + .8 * (S.cam.x - 960), v=26 * clamp((k - 6) / 4) * ejec / 6)
    impact_fort(S, k, X, Y, coul, r=r, var=var, ray=rayons, tenu=tenu)
    tr = 5 * (-1) ** k * clamp(1 - k / 6)
    cV, iV, xk, yk, ej = vol(k)
    if k >= 11:                                                  # le bras ne retombe que quand la victime est partie
        iA = APRES.get((A, iA), iA)
    if V in (EN, TN):                                            # pose dessinée pour ce moment : on la penche à peine
        rv *= .35
    rot = rv * vers * (1 + .02 * k)
    if (A, iA) in compo.PROCHE:
        S.perso(A, iA, xa2 + .22 * ej * vers, ya, e, vers=vers, rot=ra, ombre=ombre)
        iA += '~p'
    for n in (2, 1):                                             # traînée courte pendant l'éjection
        if q > 1:
            S.perso(cV, iV, xk - vers * n * (.22 * ej + dv), yk, e, vers=-vers, rot=rot, al=.26 / n)
    S.perso(cV, iV, xk + tr, yk, e, vers=-vers, rot=rot + (.012 if V in (EN, TN) else .035) * ej * vers, sx=2 - g, sy=g, ombre=ombre)
    S.perso(A, iA, xa2 + .22 * ej * vers, ya, e, vers=vers, rot=ra, ombre=ombre)
    if devant:
        impact_devant(S, k, X, Y, R, var, etin, A=A_)
    return X, Y


def colle(S, A, iA, xa, ya, e, vers, V, iV, rot=0., prof=4., devant='A', tr=0., **k):
    """Deux persos soudés par le geste (prise, poussée) : la main ou le pied de A tient exactement le point `touche` de V."""
    A, iA = pz(A, iA)
    V, iV = pz(V, iV)
    xv, yv, X, Y = contact(A, iA, xa, ya, e, vers, V, iV, -vers, yv=ya, prof=prof, rot=rot)
    if (A, iA) in compo.PROCHE:
        S.perso(A, iA, xa, ya, e, vers=vers, rot=rot, **k)
        iA += '~p'
    if devant == 'A':
        S.perso(V, iV, xv + tr, yv, e, vers=-vers, rot=rot, **k)
    S.perso(A, iA, xa, ya, e, vers=vers, rot=rot, **k)
    if devant != 'A':
        S.perso(V, iV, xv + tr, yv, e, vers=-vers, rot=rot, **k)
    return X, Y


def mur_profil(S, x, d=0., ton=((16, 40, 50), .25, .72)):
    """Un mur vu par la tranche : il occupe tout ce qui est à droite de x (d = défilement vers le haut)."""
    im = plaque('mur', .7, 0, ton, False)
    hh = im.shape[0]
    M0 = S.m()
    for j in range(-1, 3):
        A = M0 @ compo._T(x, -(d % hh) + j * hh)
        cv2.warpAffine(im[..., :3], A[:2], (S.W, S.H), dst=S.im, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)


def elan(S, t, n, A, iA, xa0, xa1, y, e, vers, coul, ang=0., y0=None, k=1.35, L=1500, w=(20, 260)):
    """Arrivée étirée de l'attaquant (n images) avec sa traînée en cône."""
    u = _e(clamp(t / n), 'in2')
    x = xa0 + (xa1 - xa0) * u
    y0 = y if y0 is None else y0
    yy = y0 + (y - y0) * u
    A, iA = pz(A, iA)
    S.cone(x - vers * L, yy - math.tan(math.radians(ang)) * L * vers, x, yy, w[0], w[1], coul, .7)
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
    if v > 100:
        S.lignes(12, 0 if sens > 0 else 180, v=v * 1.8, al=.4)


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
