"""Les LIEUX du film 2 (décors « r2 ») : chaque lieu est une fonction (lumière, état) -> scène, peinte par le code avec
decor2.Sc (ciel, cartes en profondeur, sol en perspective, lampes, fumées, particules) et decor2_mat (matières, façades,
arbres…). Aucune image importée. Unités : 1 = 1 px de sprite (un perso debout ≈ 33) ; un étage ≈ 95 ; y = 0 = le sol.

AJOUTER UN LIEU : écrire une fonction décorée par @lieu(nom, lumières, états, info=…) qui construit un Sc et renvoie
sc.fini() ; augmenter VERSION si la peinture d'un lieu existant change (le cache work/engine/cache/r2_*.pkz est refait)."""
import math, os
import numpy as np
import cv2
from .decor2 import Sc, mrgb, SKY_W, SKY_H
from . import decor2_mat as M
from .decor2_mat import col, F32, Toile
from .gfx import rng, smoothstep

VERSION = 1
DECORS = {}


def lieu(nom, lum, etats=('normal',), info=None, look=None):
    """enregistre un lieu : lum = lumières permises (la 1re = défaut, clés de decor2.LUM), etats, info = repères pour les
    scènes (x = limites jouables, reperes, murs…), look = réglages look2 propres au lieu (dict ou fonction (lum, etat))."""
    def deco(fn):
        DECORS[nom] = dict(fn=fn, lum=list(lum), etats=tuple(etats), info=info or {}, look=look)
        return fn
    return deco


# ------------------------------------------------------------------ outils de peinture communs
def _h(i):
    x = math.sin(i * 12.9898 + 4.1) * 43758.5453
    return x - math.floor(x)


def _peint(sc, key, fn, veg=False):
    """peinture mise en mémoire le temps de construire la scène (la même image sert à plusieurs cartes)"""
    im = sc._memo.get(('p', key))
    if im is None:
        im = fn()
        if veg: im[..., :3] *= mrgb(sc.lum['veg'])
        sc._memo[('p', key)] = im
    return im


def _txt(T, s, x, y, h, c='#ffffff', a=1.0, police='Montserrat-Black.ttf'):
    """texte centré sur x, posé sur y, de hauteur h (unités monde)"""
    from PIL import Image, ImageDraw, ImageFont
    from . import paths
    f = ImageFont.truetype(os.path.join(paths.FONTS, police), 96)
    l, t, r, b = f.getbbox(s)
    im = Image.new('L', (r - l + 8, b - t + 8), 0); ImageDraw.Draw(im).text((4 - l, 4 - t), s, 255, font=f)
    th = max(2, int(h * T.k)); tw = max(2, int(im.size[0] * th / im.size[1]))
    m = cv2.resize(np.asarray(im, F32) / 255.0, (tw, th), interpolation=cv2.INTER_AREA)
    xa, ya = int(T.X(x) - tw / 2), int(T.Y(y + h))
    x1, y1, x2, y2 = max(0, xa), max(0, ya), min(T.w, xa + tw), min(T.h, ya + th)
    if x2 > x1 and y2 > y1: T._comp((m[y1 - ya:y2 - ya, x1 - xa:x2 - xa], x1, y1), c, a)


def _eclaire(sc, T, face=0.85, bas=0.84, haut=1.06, cote=0.10):
    """lumière du lieu sur une façade peinte : teinte de la lumière clé, plus sombre vers le pied, côté opposé plus sombre"""
    T.im[..., :3] *= sc.mur(face)
    T.degrade(T.x0, T.y0, T.x1, T.y1, bas, haut)
    lx = sc.lum['L'][0]
    if abs(lx) > 0.15 and cote: T.degrade(T.x0, T.y0, T.x1, T.y1, 1 + cote * (1 if lx < 0 else -1), 1 - cote * (1 if lx < 0 else -1), horiz=True)


def _ruiner(T, x0, x1, h, seed, force=1.0, y0=0.0):
    """ravage une façade : crête effondrée, brèches noires aux bords clairs, traces de feu"""
    r = rng(seed)
    n = 14; xs = np.linspace(x0 - 8, x1 + 8, n)
    top = [h * (1 - force * (0.10 + 0.42 * r.random() ** 1.6) * (0.3 + 0.7 * abs(math.sin(i * 1.3 + seed)))) for i in range(n)]
    pts = [(xs[0], h + 80)] + [(float(xs[i]), y0 + top[i] + (r.random() - 0.5) * 14) for i in range(n)] + [(xs[-1], h + 80)]
    T.poly(pts, (0, 0, 0), 1.0, 'trou')
    for k in range(int(2 + 3 * force)):
        cx, cy = x0 + (x1 - x0) * (0.12 + 0.76 * r.random()), y0 + h * (0.12 + 0.5 * r.random()); rr = 20 + 30 * r.random()
        T.ombre(cx - rr * 1.6, cy - rr * 0.3, cx + rr * 1.6, cy + rr * 3.2, 0.5, rr * 0.5, (12, 10, 14))            # suie au-dessus
        pg = [(cx + math.cos(a) * rr * (0.45 + 0.75 * r.random()), cy + math.sin(a) * rr * (0.45 + 0.75 * r.random()) * 0.85) for a in np.linspace(0, 6.283, 25)[:-1]]
        T.poly([(px + (px - cx) * 0.10, py + (py - cy) * 0.10) for px, py in pg], '#5a4640', 0.7, 'atop')           # matière arrachée autour du trou
        T.poly(pg, '#0c0a0f', 0.97, 'atop')
        for q in range(2): T.rect(cx - rr, cy - rr * 0.5 + q * rr * 0.6, cx + rr, cy - rr * 0.5 + q * rr * 0.6 + 2.0, '#2c2830', 0.5, 'atop')   # dalles à l'intérieur
        for q in range(6):                                                                                          # fissures qui partent du trou
            a = r.random() * 6.283; px, py = cx + math.cos(a) * rr * 0.8, cy + math.sin(a) * rr * 0.7; pts = [(px, py)]
            for _ in range(int(3 + 5 * r.random())):
                a += (r.random() - 0.5) * 0.9; px += math.cos(a) * 9; py += math.sin(a) * 9; pts.append((px, py))
            T.ligne(pts, '#141016', 1.1, 0.85, 'atop')


def _bat(sc, x0, x1, d, h, mur, seed=1, etages=None, toit=None, k=1.6, fen=(36.0, 50.0), trav=30.0, porte=None, socle='beton',
         ruine=0.0, face=0.85, declare=True, apres=None, **kw):
    """immeuble / maison : façade (decor2_mat.facade) éclairée par le lieu -> carte à la profondeur d, fenêtres et mur déclarés
    (bris de vitre, trous). toit = (hauteur, couleur) : toit en pente vu de face. Renvoie (Toile, fenêtres)."""
    lm = sc.lum; th = toit[0] if toit else 0.0
    T = Toile(x0 - 8, x1 + 8, 0, h + th + 16, k)
    et = etages or max(1, int((h - 28) / 92))
    wins = M.facade(T, x0, x1, 0, h, mur, etages=et, trav=trav, fen=fen, allege=28.0, L=lm['L'], lum=lm, seed=seed,
                    socle=M.matiere(socle, 512) if socle else None, socle_h=20.0, corniche=9.0, porte=porte, allume=lm['allume'], **kw)
    if toit:
        T.poly([(x0 - 8, h), (x1 + 8, h), (x1 - th * 0.55, h + th), (x0 + th * 0.55, h + th)], toit[1])
        for q in range(1, 6): T.rect(x0 - 8, h + th * q / 6 - 0.5, x1 + 8, h + th * q / 6 + 0.5, '#000000', 0.22, 'atop')
        T.rect(x0 - 8, h - 5, x1 + 8, h, '#000000', 0.35, 'atop', 1.2)
    _eclaire(sc, T, face)
    for (a, b, c, e, on) in wins:                                       # les fenêtres allumées émettent : pas assombries par la nuit
        if on:
            T.rect(a, b, c, e, lm.get('fen_on', '#ffd08a'), 0.82); T.rect(a, b, c, b + (e - b) * 0.4, '#b06a30', 0.25)
            T.rect((a + c) / 2 - 0.5, b, (a + c) / 2 + 0.5, e, '#3a2a20', 0.8)
    if ruine > 0: _ruiner(T, x0, x1, h + th, seed + 40, ruine)
    if apres: apres(T)
    sc.carte(T, d=d)
    if declare:
        sc.fen(wins, d); sc.info['murs'].append((float(x0), float(x1), float(d), float(h)))
    return T, wins


TEINTES = dict(feuillu=('#1f3a1c', '#3f6a2a', '#7fa63c'), sapin=('#12281c', '#24492c', '#4f7a45'), cypres=('#16301c', '#2c5a2c', '#5f8a3c'),
               mort=('#1f1a18', '#3a2f28', '#5a4a3c'), automne=('#5a2a14', '#a8521c', '#e0a030'))


def _arbres(sc, xs, d, h=210.0, genre='feuillu', vent=2.4, nvar=3, seed=0, teintes=None, dj=14.0):
    """rangée d'arbres (cartes souples : ils bougent au vent et plient sous les ondes de choc)"""
    for i, x in enumerate(xs):
        v = (i * 7 + seed) % nvar
        im = _peint(sc, ('arbre', genre, v, teintes), lambda: M.arbre(400, 11 + v * 5 + seed, genre, sc.lum['L'], TEINTES[teintes or genre]), veg=True)
        hh = h * (0.82 + 0.36 * _h(i * 3 + seed)); w = hh * im.shape[1] / im.shape[0]
        sc.carte(im, x - w / 2, 0, d + dj * ((i * 5 + seed) % 3 - 1), w=w, vent=vent * hh / 200.0, pied=0.26)


def _herbe(sc, d, h=13.0, per=640.0, seed=1, teintes=('#274a1c', '#4a7a2a', '#8fb04a'), vent=1.5, dens=1.0, pied=False):
    """bande d'herbe périodique (premier plan ou bordure) : ondule au vent, s'écarte sous les pieds, se couche aux chocs"""
    im = _peint(sc, ('herbe', seed, teintes, dens, pied), lambda: M.bande_herbe(2048, 96, seed, teintes, dens, pied=pied), veg=True)
    sc.carte(im, 0, 0, d, w=per, h=h, per=per, vent=vent, herbe=True)


def _rayons(sc, d=300.0, n=5, larg=2600.0, haut=520.0, c=None, gain=0.16, seed=3):
    """rais de lumière dans l'air (soleil bas, poussière) : nappes additives obliques qui respirent lentement"""
    lm = sc.lum; lx = lm['L'][0]; r = rng(seed)
    T = Toile(-larg / 2, larg / 2, 0, haut, 0.25)
    cc = col(c or lm['sol']['c'])
    for i in range(n * 3):
        x = -larg / 2 + larg * r.random(); w = 40 + 110 * r.random(); sk = -lx * haut * 0.9
        m = T._mask_poly([(x, 0), (x + w, 0), (x + w * 0.6 - sk, haut), (x - sk, haut)], 16.0)
        if m is not None: T.im[m[2]:m[2] + m[0].shape[0], m[1]:m[1] + m[0].shape[1], :3] += cc * (m[0] * (0.25 + 0.5 * r.random()))[..., None]
    T.im[..., :3] *= np.linspace(1.0, 0.25, T.h, dtype=F32)[:, None, None] * gain
    T.im[..., 3] = 1
    sc.carte(T, d=d, add=True, brume=False, puls=(1.0, 0.18, 0.011, 0.0), net=True, per=larg)


def _lointains(sc, y0=0.0, neige=0.2, ville=True, monts=True, seed=3):
    """fonds communs : chaîne de montagnes (d = 9000) et ville lointaine (d = 3200), fondues dans la brume du lieu"""
    lm = sc.lum
    if monts:
        mo = M.montagnes(3072, 280, seed, base='#55647a', clair='#b9c2cc', L=lm['L'], haut=0.86, neige=neige, foret=0.3)
        mo[..., :3] *= sc.mur(0.75)
        sc.carte(mo, -13000, y0 - 60, 9000, w=26000, h=2300, per=26000, brume_k=0.55, flou=0.3)
    if ville:
        sk = M.skyline(3072, 230, seed + 4, c_mur='#66707e', c_fen=lm.get('fen_on', '#ffd9a0'), allume=min(0.6, lm['allume'] * 1.2), L=lm['L'])
        sk[..., :3] *= np.where((sk[..., 2:3] - sk[..., 0:1]) > 40, 1.0, sc.mur(0.7) * 0.85)      # les fenêtres allumées restent claires
        sc.carte(sk, -4600, y0, 3200, w=9200, h=690, per=9200, brume_k=0.8, flou=0.4)


def _air(sc, x=1100.0, y=(4.0, 230.0), n=46, d=(-140.0, 520.0)):
    """particules d'ambiance selon la lumière : pollen au soleil, poussière dorée, lucioles la nuit, cendres / braises"""
    g = sc.lum.get('part')
    if g == 'pollen': sc.particules('pollen', n, x, y, d, '#fff6d8', 1.0, (0.22, 0.03), 0.42)
    elif g == 'poussiere': sc.particules('poussiere', n, x, y, d, sc.lum['sol']['c'], 1.0, (0.16, 0.02), 0.40)
    elif g == 'lucioles': sc.particules('lucioles', n // 2, x, (4, 90), d, '#d8ff9a', 1.2, (0.05, 0.0), 0.75)
    elif g == 'cendres': sc.particules('cendres', n, x, y, d, '#3a3a40', 1.3, (0.5, -0.25), 0.8)
    elif g == 'braises': sc.particules('braises', n, x, y, d, '#ff7a3a', 1.1, (0.3, 0.5), 0.8)
    elif g == 'pixels': sc.particules('pixels', n, x, y, d, '#8fa0ff', 1.6, (0.1, 0.12), 0.7)
    elif g == 'brume': sc.particules('volutes', 14, x * 1.4, (0, 46), (60, 520), sc.lum['brume'], 60.0, (0.12, 0.0), 0.16)
    elif g == 'lueurs': sc.particules('lucioles', n // 2, x, y, d, '#e8ecff', 1.3, (0.03, 0.04), 0.7)


def _sol_bruit(T, seed=9, a=0.20, c=(0, 0, 0), base=5):
    """voile irrégulier (salissures, usure) sur la trace du sol : casse la répétition de la tuile"""
    nz = M.bruit(T.w, T.h, seed, base=base, octv=4, tile=False)
    al = np.clip((nz - 0.42) * 2.2, 0, 1) * a
    T.im[..., :3] = np.asarray(c, F32) * al[..., None]; T.im[..., 3] = al


def _ombre_bat(sc, T, x0, x1, v, h, a=0.36):
    """ombre portée d'un bâtiment sur le sol (dans le sens de la lumière du lieu) + occlusion à son pied"""
    shear, flat, _ = sc.lum['sprite']['ombre']
    T.ombre(x0 - 8, v - 16, x1 + 8, v + 30, 0.40, 9.0)
    if flat < 0:                                                       # contre-jour : l'ombre vient vers la caméra
        ln = min(520.0, -flat * h * 1.5)
        T.ombre(x0 + shear * h * 0.3, v - ln, x1 + shear * h * 0.3, v + 10, a, 18.0)
    elif abs(shear) > 0.3:                                             # lumière de côté : l'ombre s'étire sur le côté
        dx = min(500.0, abs(shear) * h * 0.8)
        T.ombre((x1 if shear > 0 else x0 - dx), v - 150, (x1 + dx if shear > 0 else x0), v + 10, a * 0.9, 20.0)


# ================================================================== LA COUR DE L'ÉCOLE FPE
_COUR_LAMPES = [-2400, -1920, -1440, -960, -480, 480, 960, 1440, 1920, 2400]


@lieu('cour', ['jour', 'crepuscule', 'rouge', 'dore', 'aube', 'nuit', 'orage'], ('normal', 'siege', 'ruine', 'toit'),
      info=dict(x=(-2600.0, 2600.0), reperes=dict(entree=0.0, ecole=(-700.0, 700.0), drapeaux=(-150.0, 150.0), terrain=(900.0, 1500.0),
                                                 lampes=_COUR_LAMPES, pelouse_d=(300.0, 520.0), toit=dict(x=(-1400.0, 1400.0), edicule=-520.0)),
                murs=[(-700.0, 700.0, 560.0, 300.0)], sol='dur'),
      )
def cour(lum, etat):
    """états : normal ; siege (fumées, incendies au loin, vitres brisées) ; ruine (école éventrée, cratères, gravats, poussière) ;
    toit (sous-décor : le toit de l'école)."""
    if etat == 'toit': return _toit(lum)
    sc = Sc('cour', lum, etat); lm = sc.lum; L = lm['L']; r = rng(5)
    siege, ruine = etat in ('siege', 'ruine'), etat == 'ruine'
    sc.ciel()
    _lointains(sc)
    # ---- quartiers du serveur : maisons et salons au loin (d = 1250), une rangée périodique
    T = Toile(-1500, 1500, 0, 330, 1.0)
    x = -1500.0; i = 0; allw = []
    mats = [('crepi', '#d9cdb8'), ('brique', '#93503c'), ('crepi', '#c9b9a6'), ('crepi', '#b8c4c8'), ('brique', '#7f5a48'), ('crepi', '#e0d2a8')]
    while x < 1500 - 150:
        w = 170 + 150 * r.random(); h = 130 + 130 * r.random(); nm, tt = mats[i % len(mats)]
        w = min(w, 1500 - x - 8)
        wins = M.facade(T, x, x + w, 0, h, M.matiere(nm, 512, teinte=tt), etages=max(1, int(h / 85)), trav=26, fen=(26, 36), allege=22, L=L, lum=lm,
                        seed=20 + i, socle_h=10, corniche=5, allume=lm['allume'])
        th = 30 + 30 * r.random()
        T.poly([(x - 5, h), (x + w + 5, h), (x + w - th * 0.6, h + th), (x + th * 0.6, h + th)], ['#6a4034', '#4a4f5a', '#7a5a44'][i % 3])
        T.rect(x - 5, h - 4, x + w + 5, h, '#000000', 0.3, 'atop', 1.0)
        allw += wins
        x += w + (30 + 90 * r.random() if i % 3 else 6); i += 1
    T.im[..., :3] *= sc.mur(0.8) * 0.95
    for (a, b, c, e, on) in allw:
        if on: T.rect(a, b, c, e, '#ffd08a', 0.85)
    sc.carte(T, d=1250, per=3000, flou=0.6)
    _arbres(sc, [-1380 + k * 310 + 60 * _h(k) for k in range(10)], 1120, 230, 'feuillu', 1.2, seed=4)
    # ---- bâtiments autour de la cour (maisons de membres, salons, bâtiments vides) : d = 620..760
    bx = [(-2700, -2330, 250, 'brique', '#8a4a3a', 700), (-2290, -1900, 200, 'crepi', '#d6c8b0', 640), (-1860, -1420, 300, 'beton', '#9a9a98', 740),
          (-1380, -1030, 210, 'crepi', '#c7b8a2', 660), (-1000, -740, 170, 'brique', '#9a5a44', 690),
          (740, 1010, 180, 'crepi', '#cfd2c4', 690), (1040, 1400, 240, 'brique', '#86503e', 660), (1440, 1880, 310, 'beton', '#a09c94', 740),
          (1920, 2300, 200, 'crepi', '#dcc9a8', 640), (2340, 2700, 260, 'brique', '#7f4a3c', 700)]
    for i, (x0, x1, h, nm, tt, d) in enumerate(bx):
        toit = (38 + 10 * (i % 3), ['#5a3830', '#474c56', '#6a4c3a'][i % 3]) if h < 260 else None
        _bat(sc, x0, x1, d, h, M.matiere(nm, 512, teinte=tt), seed=60 + i, toit=toit, k=1.4, ruine=(0.9 if ruine and i % 2 == 0 else 0.4 if ruine else 0.0),
             porte=((x0 + x1) / 2 + 40, 44, 62))
    # ---- l'école : deux ailes en crépi clair, un corps central en brique plus haut (entrée, horloge, enseigne)
    T = Toile(-712, 712, 0, 400, 2.0)
    cre, bri, soc = M.matiere('crepi', 1024, teinte='#e3d8c2'), M.matiere('brique', 1024, teinte='#9a5540', rangs=26, par_rang=9), M.matiere('beton', 512, teinte='#8f8b84')
    w_all = []
    for (a, b) in ((-700, -170), (170, 700)):
        w_all += M.facade(T, a, b, 0, 300, cre, etages=3, trav=32, fen=(38, 52), allege=30, L=L, lum=lm, seed=7 + int(a), socle=soc, socle_h=22, corniche=10, allume=lm['allume'])
    w_all += M.facade(T, -170, 170, 0, 352, bri, etages=3, trav=34, fen=(40, 60), allege=40, L=L, lum=lm, seed=3, socle=soc, socle_h=22, corniche=12,
                      porte=(0, 78, 84), cadre='#efe9dc', allume=lm['allume'])
    T.rect(-176, 0, -170, 352, '#000000', 0.28, 'atop'); T.rect(170, 0, 176, 352, '#000000', 0.28, 'atop')         # décrochement du corps central
    T.rect(-64, 84, 64, 96, '#d9d2c2'); T.rect(-64, 80, 64, 84, '#000000', 0.35)                                   # auvent de l'entrée
    T.rect(-120, 318, 120, 344, '#efe9dc'); T.rect(-120, 314, 120, 318, '#000000', 0.25)                            # bandeau de l'enseigne
    _txt(T, 'ÉCOLE FPE', 0, 322, 17, '#3a2a26')
    T.mat(-34, 352, 34, 394, bri, ech=2.0); T.ell(0, 372, 20, 20, '#efe9dc'); T.ell(0, 372, 16.5, 16.5, '#f8f6f0')                    # fronton + horloge
    T.ligne([(0, 372), (0, 384)], '#2a2228', 1.6); T.ligne([(0, 372), (8, 368)], '#2a2228', 1.6); T.rect(-36, 392, 36, 397, '#efe9dc')
    for xa in (-560, -330, 380, 590):                                                                               # édicules et cheminées du toit
        T.rect(xa, 300, xa + 44, 322, '#8a8680'); T.rect(xa, 318, xa + 44, 322, '#5a5650')
    T.ligne([(-470, 300), (-470, 372)], '#4a4a50', 1.6); T.ligne([(-484, 352), (-456, 352)], '#4a4a50', 1.2)        # antenne
    _eclaire(sc, T, 0.9)
    for (a, b, c, e, on) in w_all:
        if on: T.rect(a, b, c, e, '#ffd08a', 0.82); T.rect(a, b, c, b + (e - b) * 0.4, '#b06a30', 0.25); T.rect((a + c) / 2 - 0.6, b, (a + c) / 2 + 0.6, e, '#3a2a20', 0.8)
    if siege:                                                                                                       # vitres déjà brisées, traces de feu
        for k, (a, b, c, e, on) in enumerate(w_all):
            if _h(k * 3.7) < (0.5 if ruine else 0.22):
                T.rect(a, b, c, e, '#0b0a0e', 0.95); T.ombre(a - 6, e - 4, c + 6, e + 46, 0.45, 8.0, (10, 9, 12))
    if ruine: _ruiner(T, -700, 700, 352, 77, 0.55)
    sc.carte(T, d=560); sc.fen(w_all, 560); sc.info['murs'].append((-700.0, 700.0, 560.0, 300.0))
    if lm['allume'] > 0.2 and not ruine:                                                                            # lueur des fenêtres allumées (respire)
        G = Toile(-712, 712, 0, 400, 0.25)
        for (a, b, c, e, on) in w_all:
            if on: G.lueur((a + c) / 2, (b + e) / 2, 60, 62, '#ffb060', 0.30, libre=True)
        G.im[..., 3] = 1; sc.carte(G, d=559, add=True, brume=False, puls=(1.0, 0.07, 0.05, 0.0), net=True)
    # marches du perron + mâts et drapeaux (souples : ils claquent au vent et aux chocs)
    P_ = Toile(-80, 80, 0, 14, 2.0)
    for q in range(3): P_.mat(-78 + q * 8, 0, 78 - q * 8, 5 + q * 4.5, soc, mul=1.15 - 0.1 * q)
    _eclaire(sc, P_, 0.95, 0.9, 1.05, 0); sc.carte(P_, d=548)
    for sx, cf in ((-150, '#3a56c8'), (150, '#c83a3a')):
        Pm = Toile(-3, 3, 0, 250, 2.0); Pm.rect(-1.1, 0, 1.1, 250, '#b9bcc2'); Pm.rect(-2.2, 0, 2.2, 8, '#6a6c72'); Pm.ell(0, 250, 2.4, 2.4, '#d8c070')
        _eclaire(sc, Pm, 0.9); sc.carte(Pm, sx - 3, 0, 524)
        if not ruine:
            F = Toile(0, 62, 0, 40, 2.0); F.rect(0, 0, 62, 40, cf); F.rect(0, 14, 62, 26, '#f4f2ea'); F.ell(31, 20, 7, 7, cf); F.degrade(0, 0, 62, 40, 0.8, 1.08)
            F.im[..., :3] *= sc.mur(0.95); sc.carte(F, sx + 1.5, 204, 524, souple=2.6)
    # ---- arbres de la pelouse (d ~ 400), bancs, lampadaires
    xs = [x for x in range(-2560, 2561, 236) if abs(x) > 210]
    _arbres(sc, [x + 50 * (_h(x) - 0.5) for x in xs], 410, 215, 'mort' if ruine else 'feuillu', 2.6, seed=1)
    B = Toile(-26, 26, 0, 26, 2.2)
    bo = M.matiere('bois', 256, teinte='#8a5a34', lames=6)
    for (ya, yb) in ((11, 14), (17, 20), (22, 25)): B.mat(-24, ya, 24, yb, bo, ech=3)
    for xa in (-21, 18): B.rect(xa, 0, xa + 3, 25, '#2e3036')
    B.rect(-24, 9.5, 24, 11, '#000000', 0.4, 'atop'); _eclaire(sc, B, 0.9, 0.9, 1.05, 0)
    for xb in (-1700, -1200, -720, 720, 1200, 1700): sc.carte(B, xb - 26, 0, 318)
    for xl in _COUR_LAMPES: sc.lampe(xl, 262, 150, '#ffd9a0', 150, 30, flick=(0.5 if siege and _h(xl) > 0.55 else 0.0))
    # ---- sol : dalles + tracé (pelouse, allée, terrain de sport, ombres portées, usure)
    S_ = Toile(-2760, 2760, -290, 630, 1.0)
    _sol_bruit(S_, 9, 0.24)
    he = M.matiere('herbe', 1024, teinte='#4d7a2c' if not ruine else '#5a6a34', seche=0.3 if not ruine else 0.7)
    S_.mat(-2760, 530, 2760, 630, M.matiere('beton', 512, teinte='#9c9890'), ech=1.6)                                  # trottoir au pied des bâtiments
    S_.mat(-170, 300, 170, 548, M.matiere('dalles', 512, teinte='#c2b8a6', nx=6, ny=6), ech=2.0)                      # allée de l'entrée
    for xa in (-170, 170): S_.rect(xa - 4, 300, xa + 4, 530, '#cfc8b8')
    S_.rect(-2760, 296, 2760, 304, '#cfc8b8'); S_.rect(-2760, 293, 2760, 296, '#000000', 0.3)
    S_.rect(-2760, -121, 2760, -114, '#cfc8b8')                                                                      # bordure de la pelouse du premier plan
    tx0, tx1, tv0, tv1 = 900, 1500, 40, 250                                                                        # terrain de sport
    S_.rect(tx0, tv0, tx1, tv1, '#3f6f8f', 0.55)
    for pts in ([(tx0, tv0), (tx1, tv0), (tx1, tv1), (tx0, tv1), (tx0, tv0)], [((tx0 + tx1) / 2, tv0), ((tx0 + tx1) / 2, tv1)]): S_.ligne(pts, '#f2f2ee', 3.0, 0.9)
    S_.ligne([((tx0 + tx1) / 2 + 60 * math.cos(a), (tv0 + tv1) / 2 + 60 * math.sin(a)) for a in np.linspace(0, 6.283, 40)], '#f2f2ee', 3.0, 0.9)
    _ombre_bat(sc, S_, -700, 700, 556, 310)
    for (x0, x1, h, nm, tt, d) in bx: _ombre_bat(sc, S_, x0, x1, 600, h, 0.30)
    for x in xs: S_.ombre(x - 70, 380, x + 70, 430, 0.30, 22.0)                                                    # ombre des arbres sur la pelouse
    if ruine:
        for k in range(16):
            cx, cv, rr = -2400 + 4800 * _h(k * 1.7), -60 + 420 * _h(k * 5.1 + 2), 40 + 70 * _h(k * 9.3)
            S_.ell(cx, cv, rr * 1.5, rr * 0.9, '#b9b0a0', 0.5, blur=6.0); S_.ell(cx, cv, rr, rr * 0.6, '#1c1a1e', 0.85, blur=7.0)
        for k in range(160):                                                                                       # gravats
            cx, cv = -2700 + 5400 * _h(k * 2.3 + 1), 420 + 190 * _h(k * 7.7) ** 1.5; q = 3 + 9 * _h(k * 4.1)
            S_.rect(cx, cv, cx + q * 1.6, cv + q, ['#8f8a82', '#6a6660', '#a8a096'][k % 3], 0.9)
    sc.sol(M.matiere('dalles', 1024, teinte='#a39c8f', teinte2='#8c877e', nx=12, ny=12, joint=3), tk=3.0, trace=S_,
           zones=[(-400, -118, he, 5.0), (300, 530, he, 3.0)])
    # ---- premier plan : herbes floues qui bougent ; air ; rais de lumière ; état de siège
    _herbe(sc, -122, 9.0, 420.0, 1, dens=1.5)
    _herbe(sc, 300, 9.0, 480.0, 3, vent=1.0)
    _air(sc)
    if lum in ('jour', 'matin'): sc.particules('oiseaux', 7, 4000, (1000, 2300), (1800, 3200), '#2a2c34', 1.0, (1.6, 0.0), 1.0)
    if lum in ('dore', 'aube', 'crepuscule'): _rayons(sc, 330)
    if siege:
        for k, (fx, fd, fh) in enumerate(((-1650, 900, 520), (-420, 1300, 640), (980, 880, 560), (2100, 1250, 600), (260, 2400, 900))):
            sc.fumee(fx, fd, 120 + 60 * (k % 2), fh, 70 + 14 * k, '#26222a', 0.85, 12, 0.0045, 170, feu='#ff6a2a')
        for fx in (-1280, 1620): sc.fumee(fx, 470, 4, 260, 24, '#2a262c', 0.8, 9, 0.008, 80, feu='#ff7a2a')      # foyers sur la pelouse
        sc.particules('braises', 34, 1300, (0, 260), (-100, 500), '#ff8a3a', 1.1, (0.35, 0.55), 0.85)
        sc.particules('cendres', 30, 1300, (0, 280), (-100, 480), '#2c2a2e', 1.2, (0.5, -0.2), 0.8)
    if ruine:
        for k, fx in enumerate((-520, 330, 1380, -1900)): sc.fumee(fx, 540 + 30 * (k % 2), 40 + 150 * (k % 2), 420, 48, '#3a363c', 0.75, 10, 0.005, 120, feu=('#ff6a2a' if k % 2 else None))
        sc.particules('volutes', 12, 1600, (0, 60), (40, 480), '#8a8078', 70.0, (0.25, 0.0), 0.20)
    sc.info.update(x=(-2600.0, 2600.0), poussiere='#b8ab98', sol='dur')
    return sc.fini()


def _toit(lum):
    """sous-décor : le toit de l'école (gravier, garde-corps, édicule de l'escalier, groupes de ventilation, antenne) ; la ville au loin"""
    sc = Sc('cour', lum, 'toit'); lm = sc.lum; L = lm['L']
    sc.ciel()
    _lointains(sc, y0=-320)
    _arbres(sc, [-1500 + k * 260 for k in range(13)], 900, 250, 'feuillu', 1.4, seed=6)          # cimes des arbres de la cour, en contrebas
    for c in sc.cartes[-13:]: c['y0'] = -235.0
    beton = M.matiere('beton', 512, teinte='#a8a49c')
    G = Toile(0, 400, 0, 34, 2.0)                                                               # garde-corps (périodique)
    G.mat(0, 0, 400, 20, beton, ech=2.0); G.rect(0, 20, 400, 23, '#d0ccc4'); G.rect(0, 17.5, 400, 20, '#000000', 0.3, 'atop')
    for q in range(0, 400, 50): G.rect(q + 24, 23, q + 26, 34, '#5a5e66')
    G.rect(0, 32, 400, 34, '#6a6e76'); _eclaire(sc, G, 0.9, 0.85, 1.05, 0)
    sc.carte(G, 0, 0, 330, per=400)
    E = Toile(-110, 110, 0, 110, 2.0)                                                           # édicule de l'escalier
    M.facade(E, -100, 100, 0, 100, M.matiere('crepi', 512, teinte='#d8ccb6'), etages=1, trav=200, fen=(1, 1), L=L, lum=lm, socle=beton, socle_h=10, corniche=7,
             porte=(-30, 40, 70), cadre='#e6e0d2')
    _eclaire(sc, E, 0.9); sc.carte(E, -630, 0, 200); sc.info['murs'].append((-620.0, -420.0, 200.0, 100.0))
    me = M.matiere('metal', 512, teinte='#8c949a', rouille=0.25)
    for i, (x, d, w, h) in enumerate(((-140, 230, 110, 46), (260, 250, 140, 54), (700, 215, 100, 42), (-1000, 240, 130, 50), (1100, 260, 120, 48))):
        V = Toile(0, w, 0, h + 14, 2.0); V.mat(0, 4, w, h, me, ech=2.0); V.rect(4, 0, 10, 4, '#3a3c42'); V.rect(w - 10, 0, w - 4, 4, '#3a3c42')
        for q in range(6): V.rect(w * 0.12, h * (0.25 + 0.1 * q), w * 0.6, h * (0.25 + 0.1 * q) + 1.4, '#000000', 0.5)
        V.ell(w * 0.8, h * 0.55, 10, 10, '#2a2c32'); V.ell(w * 0.8, h * 0.55, 7, 7, '#5a5e66'); _eclaire(sc, V, 0.9)
        sc.carte(V, x, 0, d)
        if i % 2 == 0: sc.fumee(x + w * 0.8, d, h + 4, 120, 10, '#d8d8dc', 0.16, 6, 0.012, 50)
    A = Toile(-30, 30, 0, 240, 2.0)                                                             # antenne
    A.ligne([(0, 0), (0, 240)], '#6a6e76', 2.2)
    for q in range(5): A.ligne([(-18 + q * 2, 150 + q * 18), (18 - q * 2, 150 + q * 18)], '#6a6e76', 1.4)
    A.ell(0, 238, 2.5, 2.5, '#ff4030'); _eclaire(sc, A, 0.9, 0.9, 1.0, 0); sc.carte(A, 430, 0, 280)
    Lr = Toile(-12, 12, -12, 12, 4.0); Lr.lueur(0, 0, 11, 11, '#ff4030', 1.0, libre=True); Lr.im[..., 3] = 1
    sc.carte(Lr, 418, 226, 279, add=True, brume=False, puls=(0.55, 0.45, 0.16, 0.0), net=True)
    for xl in (-900, -300, 300, 900): sc.lampe(xl, 322, 60, '#ffe0b0', 110, 20)
    S_ = Toile(-1700, 1700, -290, 340, 1.0)
    _sol_bruit(S_, 13, 0.28)
    for q in range(-1600, 1601, 400): S_.rect(q - 2, -290, q + 2, 330, '#2a2a2e', 0.55)          # joints d'étanchéité
    S_.ombre(-1700, 300, 1700, 340, 0.45, 8.0); S_.ombre(-640, 150, -400, 215, 0.4, 10.0)
    S_.rect(-1700, -122, 1700, -112, '#d8d02a', 0.5)
    sc.sol(M.matiere('beton', 1024, teinte='#807e7a', joints=512, sale=0.9), tk=3.0, trace=S_)
    _air(sc, y=(4, 200))
    sc.particules('feuilles', 10, 1200, (0, 120), (-100, 300), '#6a7a3a', 1.6, (1.1, -0.1), 0.9)
    sc.info.update(x=(-1400.0, 1400.0), poussiere='#a8a49c', sol='dur')
    return sc.fini()


# ------------------------------------------------------------------ outils des autres lieux
def _decoupe(T, pts):
    """ne garde de la toile que l'intérieur du polygone"""
    mk = T._mask_poly(pts); full = np.zeros((T.h, T.w, 1), F32)
    if mk is not None: full[mk[2]:mk[2] + mk[0].shape[0], mk[1]:mk[1] + mk[0].shape[1], 0] = mk[0]
    T.im *= full


def _pixeliser(T, seed, force=0.5, pas=14.0):
    """le décor « bugue » : des blocs carrés disparaissent, d'autres virent au magenta / cyan"""
    r = rng(seed)
    for _ in range(int(40 * force)):
        x = T.x0 + pas * int(r.random() * (T.x1 - T.x0) / pas); y = T.y0 + pas * int(r.random() * (T.y1 - T.y0) / pas)
        w, h = pas * int(1 + 3 * r.random()), pas * int(1 + 2 * r.random())
        if r.random() < 0.6: T.trou(x, y, x + w, y + h)
        else: T.rect(x, y, x + w, y + h, ['#ff2ad0', '#2ae0ff', '#ffffff'][int(r.random() * 3)], 0.8, 'atop')


def _ile(sc, seed, w=320.0, icone='#5865f2', lettre='F', mort=False, k=1.2):
    """île-serveur flottante : dessous rocheux en pointe, plateau et petits bâtiments, grande icône ronde au-dessus -> Toile
    (origine : centre du plateau)"""
    r = rng(seed); hb, ht = w * 0.55, w * 0.62
    T = Toile(-w / 2 - 4, w / 2 + 4, -hb, ht, k)
    T.mat(-w / 2, -hb, w / 2, 4, M.matiere('roche', 512, teinte='#5a5870' if not mort else '#3c3c46'), ech=k * 1.3)
    n = 11
    _decoupe(T, [(-w * 0.48, 4), (w * 0.48, 4)] + [(w * 0.48 - w * 0.96 * (i + 1) / (n + 1), -hb * (1 - abs((i + 1) / (n + 1) * 2 - 1) ** 1.5) * (0.5 + 0.5 * r.random()))
                                                   for i in range(n)])
    T.degrade(-w / 2, -hb, w / 2, 4, 0.40, 1.0)
    T.rect(-w * 0.49, 0, w * 0.49, 7, '#7c7aa0' if not mort else '#4a4a55'); T.rect(-w * 0.49, 5.5, w * 0.49, 7, '#c8c6e6' if not mort else '#5c5c68')
    lits = []
    for q in range(6):
        bx = -w * 0.42 + w * 0.74 * r.random(); bw = w * (0.05 + 0.06 * r.random()); bh = w * (0.06 + 0.13 * r.random())
        T.rect(bx, 7, bx + bw, 7 + bh, '#4a4868' if not mort else '#34343e')
        for e in range(int(bh / 9)):
            if not mort and r.random() < 0.6: lits.append((bx + bw * 0.2, 10 + e * 9, bx + bw * 0.8, 14 + e * 9))
    T.im[..., :3] *= sc.mur(0.8)
    if mort:
        for q in range(3):
            cx = -w * 0.35 + w * 0.7 * r.random(); T.poly([(cx - w * 0.07, ht), (cx + w * 0.05, ht), (cx + w * 0.01, -hb * (0.3 + 0.5 * r.random()))], (0, 0, 0), 1.0, 'trou')
    else:
        for (a, b, c, e) in lits: T.rect(a, b, c, e, '#ffd9a0')
        cy, R = ht - w * 0.2, w * 0.17
        T.ell(0, cy, R * 1.13, R * 1.13, '#f4f4ff', 0.95); T.ell(0, cy, R, R, icone); T.degrade(-R, cy - R, R, cy + R, 0.82, 1.12)
        _txt(T, lettre, 0, cy - R * 0.52, R * 1.05, '#ffffff')
    return T


def _halo(sc, x, y, d, r, c, gain=1.0, puls=(1.0, 0.12, 0.07, 0.0), flick=0.0, rx=None, **kw):
    """lueur additive ronde (ou ovale) qui respire : icône, écran, noyau d'énergie, lanterne"""
    key = ('halo', c, round(gain, 2))
    T = sc._memo.get(('p', key))
    if T is None:
        T = Toile(-10, 10, -10, 10, 3.2); T.lueur(0, 0, 10, 10, c, gain, libre=True); T.im[..., 3] = 1; sc._memo[('p', key)] = T
    rx = rx or r
    sc.carte(T.im, x - rx, y - r, d, w=2 * rx, h=2 * r, add=True, brume=False, puls=(puls[0], puls[1], puls[2], puls[3] + x * 0.01), flick=flick, net=True, **kw)


def m_neige(n=1024, seed=5):
    g = M.bruit(n, n, seed, base=3, octv=4); f = cv2.GaussianBlur(M.bruit(n, n, seed + 1, base=22, octv=3), (0, 0), 3.0); sp = M.bruit(n, n, seed + 2, base=260, octv=1)
    c = col('#e9eef8')[None, None] * (0.90 + 0.12 * g[..., None]) * M.relief(f, (-0.5, -0.6), 0.45)[..., None] + smoothstep(0.88, 0.98, sp)[..., None] * 22.0
    return np.clip(c, 0, 255).astype(F32)


TEINTES['sapin_neige'] = ('#14302c', '#2f5a50', '#eef4fa')


# ================================================================== LE CIEL (combats aériens, défilement infini)
@lieu('ciel', ['crepuscule', 'rouge', 'aube', 'dore', 'jour', 'nuit', 'orage'], ('normal', 'trouee'),
      info=dict(x=(-1e6, 1e6), reperes={}, murs=[], sol=None, infini=True), look=dict(sol=False))
def ciel(lum, etat):
    """pas de sol : bancs de nuages à cinq profondeurs qui dérivent et se répètent en largeur ET en hauteur, îles-serveurs au loin.
    état trouee : le zénith s'ouvre sur l'espace (noir étoilé)."""
    sc = Sc('ciel', lum, etat); lm = sc.lum; nu = lm['nu']
    if etat == 'trouee': lm['zen'] = '#05030f'; lm['mid'] = '#2a1c4a'; lm['etoiles'] = 2.2
    if lum == 'aube': lm['sol'] = dict(lm['sol'], halo=0.75)
    sc.ciel(vitesse=2.5, dessous='degrade', sans_nuages=(etat == 'trouee'))
    win = (np.clip(np.sin(np.pi * np.linspace(0, 1, 448, dtype=F32)), 0, 1) ** 0.8)[:, None, None]
    for i, (d, w, cov, vx) in enumerate(((5200, 9000, 0.50, 0.5), (2600, 5600, 0.42, 0.9), (1300, 3400, 0.36, 1.5), (600, 2300, 0.30, 2.4), (-150, 1500, 0.22, 4.5))):
        im = M.nuages(1536, 448, 40 + i * 9, couvert=cov, L=lm['L'], sombre=nu['sombre'], clair=nu['clair'], bord=nu['bord'], echelle=3 + i % 2, doux=0.24) * win
        h = w * 448 / 1536
        sc.carte(im, i * 700, -h * 0.5 + i * 130, d, w=w, per=w, pery=h * 1.6, derive=(vx, 0.0), brume_k=0.6, a=(0.7 if d < 0 else 1.0))
    for i, (x, y, d, w, c, l) in enumerate(((-2600, -500, 6200, 900, '#5865f2', 'F'), (3400, 300, 7400, 700, '#3ba55d', 'S'), (600, -1100, 5200, 600, '#ed4245', 'A'))):
        T = _ile(sc, 30 + i, w, c, l, k=0.5)
        sc.carte(T, x - w / 2, y, d, per=15000 + 2000 * i, flotte=(30, 900 + 100 * i, i), brume_k=0.7)
    sc.particules('volutes', 16, 1900, (-520, 520), (-150, 700), nu['clair'], 90.0, (3.2, 0.0), 0.20, suivi=True)
    sc.particules('poussiere', 26, 1500, (-400, 400), (-140, 500), lm['sol']['c'], 1.0, (1.6, 0.05), 0.35, suivi=True)
    sc.info.update(x=(-1e6, 1e6), poussiere=None, sol=None)
    return sc.fini()


# ================================================================== L'ESPACE DISCORD
def _nebuleuse(force=1.0):
    def f(g):
        n1 = M.bruit(SKY_W, SKY_H, 21, base=3, octv=5); n2 = M.bruit(SKY_W, SKY_H, 22, base=4, octv=5)
        g += (col('#6a3ad0') * (smoothstep(0.50, 0.90, n1) * 0.55)[..., None] + col('#2a6ae0') * (smoothstep(0.52, 0.92, n2) * 0.50)[..., None]
              + col('#e04a9a') * (smoothstep(0.30, 0.60, n1 * n2) * 0.32)[..., None]) * force
        return g
    return f


@lieu('espace', ['espace', 'noir'], ('normal', 'morts', 'boucliers', 'relais', 'profond'),
      info=dict(x=(-1e6, 1e6), reperes=dict(relais=0.0), murs=[], sol='plateforme lumineuse (aucun sol dans « profond »)', infini=True),
      look=lambda lum, etat: dict(sol=etat != 'profond', reflet=0.0 if etat == 'profond' else 0.26))
def espace(lum, etat):
    """états : normal (îles-serveurs, portails, flux de données, plateforme translucide) ; morts (îles brisées, éteintes) ; boucliers
    (bulles de protection par centaines) ; relais (tour du relais extérieur, noyau cyan) ; profond (aucun sol : noir, étoiles,
    petites lumières des membres au loin)."""
    sc = Sc('espace', lum, etat); lm = sc.lum
    profond, morts = etat == 'profond', etat == 'morts'
    sc.ciel(etoiles=3.0 if profond else 2.2, sans_nuages=True, extra=_nebuleuse(0.22 if profond else 0.6 if morts else 1.0), dessous='miroir' if profond else None)
    iles = [(-900, 330, 1500, 420, '#5865f2', 'F'), (760, 520, 2300, 520, '#3ba55d', 'S'), (-2300, 760, 3600, 700, '#ed4245', 'A'), (2400, 240, 3100, 560, '#faa61a', 'G'),
            (300, 1050, 5200, 900, '#eb459e', 'M'), (-600, 80, 6400, 760, '#57f287', 'T'), (1700, 900, 7800, 1100, '#5865f2', 'D')]
    for i, (x, y, d, w, c, l) in enumerate(iles):
        if profond and d < 5000: continue
        T = _ile(sc, 50 + i, w, c, l, mort=morts, k=(1.0 if d < 2500 else 0.5))
        sc.carte(T, x - w / 2, y, d, per=7000 + 900 * i + d, pery=(5200 + 700 * i if profond else None), flotte=(14 + w * 0.02, 380 + 60 * i, i * 1.7), brume_k=0.5)
        if not morts:
            _halo(sc, x, y + w * 0.97, d - 1, w * 0.36, c, 0.55, per=7000 + 900 * i + d, pery=(5200 + 700 * i if profond else None), flotte=(14 + w * 0.02, 380 + 60 * i, i * 1.7))
    if etat == 'boucliers':                                                       # bulles de protection : anneaux qui respirent
        for q, (d, n) in enumerate(((1100, 18), (2600, 30))):
            B = Toile(0, 3200, 0, 1500, 0.4); r = rng(3 + q)
            for _ in range(n):
                R = 60 + 130 * r.random(); cx, cy = 2.2 * R + (3200 - 4.4 * R) * r.random(), 2.2 * R + (1500 - 4.4 * R) * r.random()   # (rien de coupé au bord)
                B.ligne([(cx + R * math.cos(a), cy + R * math.sin(a)) for a in np.linspace(0, 6.283, 40)], '#6ad8ff', 5.0, 0.55); B.lueur(cx, cy, R, R, '#3a7ae0', 0.22, libre=True)
            B.im[..., 3] = 1; sc.carte(B, 0, -300, d, add=True, brume=False, per=3200, puls=(0.8, 0.25, 0.05 + 0.02 * q, q), net=True)
    if not profond and not morts:                                                 # portails : anneaux de lumière
        for q, (x, y, d) in enumerate(((-1500, 240, 1900), (1900, 420, 2700))):
            Pt = Toile(-110, 110, -150, 150, 0.8)
            for k_, cc in ((1.0, '#8a6aff'), (0.8, '#c0b0ff')):
                Pt.ligne([(100 * k_ * math.cos(a), 140 * k_ * math.sin(a)) for a in np.linspace(0, 6.283, 50)], cc, 7.0 * k_, 0.9)
            Pt.lueur(0, 0, 95, 135, '#6a4ae0', 0.5, libre=True); Pt.im[..., 3] = 1
            sc.carte(Pt, x - 110, y - 150, d, add=True, brume=False, per=9000, puls=(0.85, 0.15, 0.09, q), net=True)
    if etat == 'relais':                                                          # tour du relais extérieur : fût métallique, anneaux, noyau cyan
        R_ = Toile(-170, 170, 0, 640, 1.2); me = M.matiere('metal', 512, teinte='#5a6474', rouille=0.1)
        R_.mat(-46, 0, 46, 600, me, ech=1.5); R_.mat(-120, 0, 120, 40, me, ech=1.5, mul=0.8)
        for q, yy in enumerate((150, 300, 450)): R_.mat(-90 - 12 * q, yy, 90 + 12 * q, yy + 16, me, ech=1.5, mul=1.2)
        R_.poly([(-150, 600), (150, 600), (60, 640), (-60, 640)], '#3a4250'); R_.degrade(-170, 0, 170, 640, 0.75, 1.1, horiz=True); R_.im[..., :3] *= sc.mur(0.85)
        for yy in (95, 225, 375, 525): R_.rect(-30, yy - 22, 30, yy + 22, '#bff6ff')
        sc.carte(R_, -170, 0, 700); sc.info['murs'].append((-120.0, 120.0, 700.0, 600.0))
        for yy in (95, 225, 375, 525): _halo(sc, 0, yy, 699, 90, '#5ae8ff', 0.8, puls=(0.75, 0.25, 0.16, yy))
        sc.flaque(0, 690, 260, '#5ae8ff', 0.5, puls=(0.8, 0.2, 0.16, 0.0))
    if not profond:
        cyan = etat == 'relais'
        sc.sol(M.matiere('tech', 1024, teinte='#161830', trait=('#35d6f0' if cyan else '#5865f2'), maille=128, lueur=1.0), tk=2.2, a=0.66, reflet=0.30, reflet_d=520,
               mul='#ffffff', horizon='#2a1c66')
    sc.particules('pixels', 44, 2600, (-260, 560), (120, 2600), '#8fa0ff', 2.2, (2.6, 0.0), 0.8, suivi=True)          # flux de données
    sc.particules('pixels', 18, 1500, (-200, 400), (-140, 100), '#c8d0ff', 1.6, (1.2, 0.1), 0.6, suivi=True)
    if profond:
        for c in ('#8fa0ff', '#57f287', '#eb459e', '#faa61a'): sc.particules('lucioles', 14, 4200, (-900, 900), (1500, 5000), c, 5.0, (0.1, 0.0), 0.9, suivi=True)
    if morts: sc.particules('cendres', 40, 2200, (-300, 600), (-100, 1500), '#4a4a58', 2.6, (0.25, -0.06), 0.9, suivi=True)
    sc.info.update(x=(-1e6, 1e6), poussiere=(None if profond else '#8a8ad8'), sol=(None if profond else 'plateforme'))
    return sc.fini()


# ================================================================== LE VILLAGE ENNEIGÉ
_SNOW_MAISONS = [(-2380, 330, 190, 600), (-1900, 280, 160, 560), (-1420, 360, 205, 620), (-900, 300, 170, 560), (-380, 340, 195, 600),
                 (240, 300, 165, 560), (700, 380, 210, 620), (1240, 290, 170, 570), (1700, 340, 190, 600), (2180, 300, 175, 580)]


@lieu('snowdin', ['neige', 'crepuscule', 'nuit', 'rouge'], ('normal', 'glitch', 'ravage'),
      info=dict(x=(-2500.0, 2500.0), reperes=dict(panneau=-560.0, maisons=[(x, x + w) for (x, w, h, d) in _SNOW_MAISONS], lampes=[-2100, -1500, -900, -300, 300, 900, 1500, 2100]),
                murs=[(float(x), float(x + w), float(d), float(h)) for (x, w, h, d) in _SNOW_MAISONS], sol='neige'))
def snowdin(lum, etat):
    """états : normal (paisible, fenêtres chaudes, guirlandes) ; glitch (des pans de décor disparaissent en blocs, pixels dans l'air) ;
    ravage (maisons éventrées, arbres nus, terre à nu, fumées)."""
    sc = Sc('snowdin', lum, etat); lm = sc.lum; L = lm['L']; r = rng(12)
    glitch, ravage = etat == 'glitch', etat == 'ravage'
    if glitch: lm['glitch'] = True
    sc.ciel()
    _lointains(sc, neige=0.75, ville=False, seed=9)
    F_ = Toile(0, 3000, 0, 330, 0.8)                                               # forêt de sapins dans la brume (périodique)
    for i in range(34):
        im = _peint(sc, ('arbre', 'sapin', i % 3, 'sapin_neige'), lambda: M.arbre(400, 11 + (i % 3) * 5, 'sapin', L, TEINTES['sapin_neige']), veg=True)
        hh = 200 + 120 * r.random(); F_.colle(im, 3000 * r.random() - 50, 0, hh * im.shape[1] / im.shape[0], hh)
    sc.carte(F_, 0, 0, 1500, per=3000, flou=0.5); sc.carte(F_, 900, 0, 1050, per=3000, flou=0.6)
    bois = [M.matiere('bois', 512, teinte=t, lames=12) for t in ('#7a4a2c', '#8a5a38', '#6a3f2a')]
    guir = Toile(0, 240, 0, 26, 2.0)
    for q in range(13):
        xx = 9 + q * 18.5; yy = 20 - 12 * math.sin(math.pi * q / 12); guir.lueur(xx, yy, 7, 7, ['#ff4a4a', '#4aff7a', '#4aa0ff', '#ffd84a'][q % 4], 1.0, libre=True)
    guir.im[..., 3] = 1
    for i, (x, w, h, d) in enumerate(_SNOW_MAISONS):
        apres = (lambda T, i=i: _pixeliser(T, 5 + i, 0.6)) if glitch and i % 2 == 0 else None
        _bat(sc, x, x + w, d, h, bois[i % 3], seed=80 + i, toit=(46 + 8 * (i % 3), '#eef2f8'), k=1.6, fen=(30, 38), trav=40, socle='roche', porte=(x + w * 0.5, 40, 62),
             cadre='#f0ece0', ruine=(1.0 if ravage and i % 3 != 1 else 0.0), apres=apres)
        if not ravage: sc.carte(guir, x + w / 2 - 120, h - 30, d - 2, add=True, brume=False, puls=(0.8, 0.2, 0.09, i), net=True)
    xs = [x + 60 * (_h(x) - 0.5) for x in range(-2500, 2501, 270)]
    _arbres(sc, xs, 430, 205, 'mort' if ravage else 'sapin', 1.3, seed=2, teintes=None if ravage else 'sapin_neige')
    Pn = Toile(-60, 60, 0, 78, 2.0)                                                # panneau d'accueil en bois
    Pn.mat(-52, 34, 52, 72, bois[1], ech=3.0); Pn.rect(-52, 70, 52, 76, '#eef2f8'); Pn.rect(-40, 0, -34, 36, '#4a3020'); Pn.rect(34, 0, 40, 36, '#4a3020')
    _txt(Pn, 'BIENVENUE', 0, 46, 13, '#f4ecd8'); _eclaire(sc, Pn, 0.9, 0.9, 1.05, 0); sc.carte(Pn, -620, 0, 300)
    for xl in (-2100, -1500, -900, -300, 300, 900, 1500, 2100): sc.lampe(xl, 262, 120, '#ffc27a', 150, 28, flick=(0.5 if ravage and _h(xl) > 0.5 else 0.0))
    S_ = Toile(-2700, 2700, -290, 660, 0.8)
    _sol_bruit(S_, 4, 0.10, (150, 110, 80))
    S_.rect(-2700, -46, 2700, 60, '#c4d0e4', 0.55, blur=10.0)                        # chemin de neige tassée (là où l'on se bat)
    for q in range(140): S_.ell(-2700 + 5400 * _h(q * 1.3) , -30 + 70 * _h(q * 7.1), 5, 3, '#9aa8c4', 0.5)      # traces de pas
    for (x, w, h, d) in _SNOW_MAISONS: _ombre_bat(sc, S_, x, x + w, d - 6, h, 0.26)
    if ravage:
        for k in range(14):
            cx, cv, rr = -2400 + 4800 * _h(k * 1.9), -80 + 460 * _h(k * 4.3 + 1), 50 + 80 * _h(k * 8.1)
            S_.ell(cx, cv, rr * 1.6, rr, '#5a4a3c', 0.85, blur=8.0); S_.ell(cx, cv, rr * 0.8, rr * 0.5, '#2a2420', 0.8, blur=6.0)
    sc.sol(m_neige(), tk=2.6, trace=S_)
    _herbe(sc, 290, 8.0, 520.0, 5, ('#8a9aa8', '#c8d4e0', '#f4f8fc'), vent=1.0, dens=0.5)
    sc.particules('neige', 60, 1400, (0, 340), (20, 620), '#ffffff', 1.3, (-0.5, -1.1), 0.85)
    sc.particules('neige', 22, 1000, (0, 260), (-150, 10), '#ffffff', 1.5, (-0.8, -1.5), 0.9)
    if glitch: sc.particules('pixels', 60, 1500, (0, 300), (-100, 600), '#ff4ad8', 3.0, (0.4, 0.5), 0.9); sc.particules('pixels', 40, 1500, (0, 300), (-100, 600), '#4ae8ff', 2.4, (-0.3, 0.6), 0.9)
    if ravage:
        for k, fx in enumerate((-1500, -200, 900, 2000)): sc.fumee(fx, 560, 60, 420, 46, '#34323a', 0.75, 10, 0.005, 130, feu=('#ff6a2a' if k % 2 else None))
        sc.particules('volutes', 12, 1600, (0, 70), (40, 480), '#e8eef6', 70.0, (0.9, 0.0), 0.22)
    sc.info.update(x=(-2500.0, 2500.0), poussiere='#eef2f8', sol='neige')
    return sc.fini()


# ================================================================== LE TEMPLE-ACADÉMIE
def _lanterne(sc, x, d):
    T = sc._memo.get(('p', 'lanterne'))
    if T is None:
        T = Toile(-10, 10, 0, 52, 2.4); st = M.matiere('roche', 256, teinte='#8f8a82')
        T.mat(-7, 0, 7, 6, st, ech=3); T.mat(-3.5, 6, 3.5, 30, st, ech=3); T.mat(-8, 30, 8, 44, st, ech=3); T.poly([(-10, 44), (10, 44), (0, 52)], '#5a5650')
        T.im[..., :3] *= sc.mur(0.85); T.rect(-5, 33, 5, 41, '#ffcf8a' if sc.lum.get('lampes') else '#2a2620'); sc._memo[('p', 'lanterne')] = T
    sc.carte(T, x - 10, 0, d)
    if sc.lum.get('lampes'):
        _halo(sc, x, 37, d - 0.5, 20, '#ffb060', 0.9, puls=(0.9, 0.1, 0.33, 0.0), choc_flick=True); sc.flaque(x, d, 100, '#ffb060', 0.36, puls=(0.9, 0.1, 0.33, x * 0.01))
    sc.info['reperes'].setdefault('lanternes', []).append(float(x))


@lieu('temple', ['jour', 'dore', 'crepuscule', 'nuit', 'orage', 'rouge'], ('normal', 'simulation'),
      info=dict(x=(-1800.0, 1800.0), reperes=dict(porte=0.0, marches=(-210.0, 210.0), cercle=(0.0, 110.0), lanternes=[-1500, -1100, -700, -300, 300, 700, 1100, 1500]),
                murs=[(-1900.0, 1900.0, 640.0, 150.0), (-240.0, 240.0, 610.0, 330.0)], sol='dur'))
def temple(lum, etat):
    """cour dallée du temple-académie, porte monumentale, murs d'enceinte, dortoirs, lanternes de pierre, bannières ; montagnes
    et serveurs flottants au fond. état simulation : porte explosée, énergie noire, décor qui se défait en pixels."""
    sc = Sc('temple', lum, etat); lm = sc.lum; L = lm['L']; simu = etat == 'simulation'
    if simu: lm['glitch'] = True
    sc.ciel()
    _lointains(sc, neige=0.6, ville=False, seed=6)
    mo = M.montagnes(2048, 420, 14, base='#5a6878', clair='#c4ccd4', L=L, haut=0.95, rude=0.6, neige=0.42, foret=0.4); mo[..., :3] *= sc.mur(0.8)
    sc.carte(mo, -6000, -80, 4200, w=12000, h=2100, per=12000, brume_k=0.7, flou=0.4)
    for i, (x, y, d, w, c, l) in enumerate(((-1700, 1150, 3600, 620, '#5865f2', 'F'), (1500, 1500, 5200, 800, '#3ba55d', 'S'), (300, 1900, 6800, 900, '#faa61a', 'G'))):
        sc.carte(_ile(sc, 70 + i, w, c, l, k=0.6), x - w / 2, y, d, flotte=(24, 520 + 80 * i, i), brume_k=0.6)
    pierre, tuiles = M.matiere('roche', 1024, teinte='#9a958c', strates=0.2), '#3f5a50'
    crepi = M.matiere('crepi', 512, teinte='#e6dfd0')
    for i, (x0, x1, h) in enumerate(((-1750, -1180, 210), (-1080, -520, 180), (520, 1100, 190), (1200, 1750, 220))):       # dortoirs et salles
        _bat(sc, x0, x1, 780, h, crepi, seed=90 + i, toit=(54, tuiles), k=1.3, fen=(30, 40), trav=44, socle='roche', porte=((x0 + x1) / 2, 46, 66), cadre='#6a3a2a',
             ruine=(0.8 if simu and i in (1, 2) else 0.0))
    _arbres(sc, [-1960 + k * 280 for k in range(15) if abs(-1960 + k * 280) > 330], 720, 250, 'cypres', 1.5, seed=3)
    Wm = Toile(0, 600, 0, 172, 1.6)                                                # mur d'enceinte (périodique) : soubassement de pierre, enduit, faîtage de tuiles
    Wm.mat(0, 0, 600, 150, crepi, ech=1.6); Wm.mat(0, 0, 600, 46, pierre, ech=2.0); Wm.rect(0, 44, 600, 48, '#000000', 0.3, 'atop', 1.0)
    for q in range(0, 600, 150): Wm.mat(q - 9, 0, q + 9, 150, pierre, ech=2.0, mul=1.1)
    Wm.poly([(0, 150), (600, 150), (600, 172), (0, 172)], tuiles)
    for q in range(0, 600, 12): Wm.rect(q, 150, q + 1.5, 172, '#000000', 0.25, 'atop')
    Wm.rect(0, 143, 600, 150, '#000000', 0.38, 'atop', 1.5); _eclaire(sc, Wm, 0.88, 0.85, 1.05, 0)
    if simu: _pixeliser(Wm, 4, 0.35)
    sc.carte(Wm, 0, 0, 640, per=600); sc.info['murs'].append((-1900.0, 1900.0, 640.0, 150.0))
    G = Toile(-290, 290, 0, 440, 1.8)                                              # porte monumentale
    for sx in (-1, 1): G.mat(min(sx * 150, sx * 236), 0, max(sx * 150, sx * 236), 330, pierre, ech=2.2)
    bo = M.matiere('bois', 512, teinte='#7a2a22', lames=4)
    G.mat(-150, 0, 150, 270, bo, ech=2.0); G.rect(-1.5, 0, 1.5, 270, '#000000', 0.6)
    for sx in (-1, 1):
        for q in range(4):
            for e in range(5): G.ell(sx * (28 + q * 30), 30 + e * 52, 3.4, 3.4, '#d8b050')
        G.ell(sx * 22, 135, 9, 9, '#d8b050'); G.ell(sx * 22, 135, 6, 6, '#7a2a22')
        G.ell(sx * 193, 220, 24, 24, '#d8b050', 0.9); G.ell(sx * 193, 220, 19, 19, '#8f8a82'); G.poly([(sx * 193, 236), (sx * 207, 212), (sx * 179, 212)], '#d8b050', 0.9)   # symboles de rôles
        G.ell(sx * 193, 120, 20, 20, '#d8b050', 0.9); G.ell(sx * 193, 120, 15, 15, '#8f8a82'); G.rect(sx * 193 - 8, 112, sx * 193 + 8, 128, '#d8b050', 0.9)
    G.mat(-250, 270, 250, 330, pierre, ech=2.2, mul=0.9); G.rect(-150, 262, 150, 270, '#000000', 0.45, 'atop', 1.5)
    _txt(G, 'ACADÉMIE DES FONDATEURS', 0, 290, 18, '#e8c868')
    G.poly([(-290, 330), (290, 330), (236, 372), (-236, 372)], tuiles); G.poly([(-250, 372), (250, 372), (190, 398), (-190, 398)], '#6a2a22')
    G.poly([(-270, 398), (270, 398), (150, 440), (-150, 440)], tuiles); G.rect(-290, 322, 290, 330, '#000000', 0.4, 'atop', 1.5)
    _eclaire(sc, G, 0.92)
    if simu: _ruiner(G, -150, 150, 360, 5, 1.0); G.poly([(-120, 0), (120, 0), (90, 230), (10, 280), (-80, 240)], '#08040c', 0.97, 'atop'); _pixeliser(G, 9, 0.5)
    sc.carte(G, d=610); sc.info['murs'].append((-240.0, 240.0, 610.0, 330.0))
    Mm = Toile(-240, 240, 0, 30, 1.8)                                              # marches
    for q in range(5): Mm.mat(-236 + q * 9, 0, 236 - q * 9, 6 + q * 6, pierre, ech=2.2, mul=1.2 - 0.07 * q)
    _eclaire(sc, Mm, 0.95, 0.92, 1.05, 0); sc.carte(Mm, d=585)
    for sx, cf in ((-330, '#8a2a2a'), (330, '#8a2a2a'), (-900, '#2a4a8a'), (900, '#2a4a8a')):                       # bannières (souples)
        Pm = Toile(-3, 3, 0, 230, 2.0); Pm.rect(-1.2, 0, 1.2, 230, '#4a3a2a'); Pm.rect(-1.2, 222, 40, 225, '#4a3a2a'); _eclaire(sc, Pm, 0.9); sc.carte(Pm, sx - 3, 0, 560)
        Bn = Toile(0, 110, 0, 34, 2.0); Bn.rect(0, 0, 110, 34, cf); Bn.rect(0, 0, 110, 4, '#d8b050'); Bn.rect(0, 30, 110, 34, '#d8b050'); Bn.ell(55, 17, 9, 9, '#d8b050')
        Bn.im[..., :3] *= sc.mur(0.95)
        sc.carte(np.ascontiguousarray(np.rot90(Bn.im, 3)), sx + 4, 112, 560, w=34, h=110, vent=1.6, inv=True)           # pend du mât : c'est le bas qui flotte
    for xl in (-1500, -1100, -700, -300, 300, 700, 1100, 1500): _lanterne(sc, xl, 270)
    S_ = Toile(-2000, 2000, -290, 660, 1.0)
    _sol_bruit(S_, 6, 0.22, (30, 44, 30))                                           # mousse et salissures
    S_.rect(-130, -290, 130, 590, '#cfc6b4', 0.5, blur=2.0); S_.rect(-134, -290, -128, 590, '#6a655c', 0.6); S_.rect(128, -290, 134, 590, '#6a655c', 0.6)
    for R in (150, 138, 92):                                                       # grand cercle gravé de la cour
        S_.ligne([(R * math.cos(a), 110 + R * 0.92 * math.sin(a)) for a in np.linspace(0, 6.283, 80)], '#5a554c', 4.0 if R > 100 else 2.5, 0.8)
    for q in range(8): S_.ligne([(92 * math.cos(q * 0.785), 110 + 85 * math.sin(q * 0.785)), (138 * math.cos(q * 0.785), 110 + 127 * math.sin(q * 0.785))], '#5a554c', 2.5, 0.8)
    S_.ell(0, 110, 40, 37, '#d8b050', 0.35)
    _ombre_bat(sc, S_, -240, 240, 600, 420, 0.34); _ombre_bat(sc, S_, -2000, 2000, 636, 150, 0.24)
    if simu:
        for q in range(9):
            a = 3.6 + q * 0.28; S_.ligne([(40 * math.cos(a), 590 + 30 * math.sin(a)), (420 * math.cos(a) + 60 * _h(q), 590 + 520 * math.sin(a))], '#141016', 4.0, 0.9)
        S_.ell(0, 540, 300, 110, '#141018', 0.7, blur=20.0)
    sc.sol(M.matiere('dalles', 1024, teinte='#b0a898', teinte2='#98928a', nx=6, ny=6, joint=4), tk=3.0, trace=S_)
    _air(sc)
    if lum in ('dore', 'crepuscule'): _rayons(sc, 340)
    if lum == 'jour': sc.particules('oiseaux', 6, 4000, (1100, 2400), (1800, 3400), '#2a2c34', 1.0, (1.5, 0.0), 1.0)
    if simu:
        for k, fx in enumerate((-90, 0, 100)): sc.fumee(fx, 606, 40, 520, 54, '#160a22', 0.9, 11, 0.006, 60, feu='#8a2ae0')
        sc.particules('pixels', 70, 1500, (0, 320), (-100, 620), '#b06aff', 2.8, (0.3, 0.7), 0.9)
    sc.info.update(x=(-1800.0, 1800.0), poussiere='#b8b0a0', sol='dur')
    return sc.fini()


# ================================================================== INTÉRIEURS : outils
def _plafonnier(sc, x, d, h, c='#fff2d8', r=150.0, g=0.40, flick=0.0, cone=True):
    """lampe suspendue : abat-jour, cône de lumière dans l'air (additif), tache de lumière au sol ; clignote aux chocs"""
    T = sc._memo.get(('p', 'abatjour'))
    if T is None:
        T = Toile(-14, 14, 0, 40, 2.0); T.rect(-0.8, 12, 0.8, 40, '#1c1e24'); T.poly([(-13, 0), (13, 0), (6, 12), (-6, 12)], '#2a2e36'); T.rect(-11, 0, 11, 2, c)
        sc._memo[('p', 'abatjour')] = T
    sc.carte(T, x - 14, h - 40, d)
    if cone:
        C = sc._memo.get(('p', 'cone', c))
        if C is None:
            C = Toile(-90, 90, 0, 200, 0.5); m = C._mask_poly([(-10, 200), (10, 200), (88, 0), (-88, 0)], 10.0)
            C.im[m[2]:m[2] + m[0].shape[0], m[1]:m[1] + m[0].shape[1], :3] = col(c) * m[0][..., None] * 0.16
            C.im[..., :3] *= np.linspace(1.0, 0.2, C.h, dtype=F32)[:, None, None]; C.im[..., 3] = 1; sc._memo[('p', 'cone', c)] = C
        sc.carte(C, x - 90, h - 40 - 200, d - 0.4, add=True, brume=False, puls=(1.0, 0.05, 0.4, x * 0.1), flick=flick, choc_flick=True, net=True)
    _halo(sc, x, h - 40, d - 0.5, 16, c, 1.0, puls=(1.0, 0.05, 0.4, 0.0), flick=flick, choc_flick=True)
    sc.flaques.append(dict(x=float(x), d=float(d), r=float(r), c=tuple(float(v) for v in col(c)), g=float(g), flick=flick))


def _ecran(T, x0, y0, x1, y1, c='#35d6f0', seed=1, genre='courbes'):
    """écran allumé (à peindre APRÈS _eclaire : il émet) : fond sombre, courbes / barres / lignes de texte"""
    r = rng(seed); cc = col(c)
    T.rect(x0 - 2, y0 - 2, x1 + 2, y1 + 2, '#101218'); T.rect(x0, y0, x1, y1, cc * 0.16)
    w, h = x1 - x0, y1 - y0
    if genre == 'courbes':
        for q in range(2):
            pts = [(x0 + w * i / 14, y0 + h * (0.2 + 0.6 * r.random())) for i in range(15)]; T.ligne(pts, cc * (1.0 - 0.3 * q), 1.4, 0.95)
        for i in range(1, 5): T.rect(x0, y0 + h * i / 5, x1, y0 + h * i / 5 + 0.4, cc, 0.25)
    elif genre == 'barres':
        for i in range(9): T.rect(x0 + w * (0.06 + i * 0.1), y0 + h * 0.1, x0 + w * (0.06 + i * 0.1) + w * 0.06, y0 + h * (0.15 + 0.7 * r.random()), cc, 0.9)
    else:
        for i in range(int(h / 6)): T.rect(x0 + w * 0.06, y1 - 5 - i * 6, x0 + w * (0.2 + 0.7 * r.random()), y1 - 3 - i * 6, cc, 0.8)


def _capsule(T, x, y, w=46.0, h=112.0, c='#2ad8f0', vide=False, seed=1):
    """capsule de l'atelier : socle et coiffe de métal, tube de verre rempli d'un liquide lumineux, silhouette endormie dedans"""
    r = rng(seed); cc = col(c)
    T.rect(x - w * 0.62, y, x + w * 0.62, y + 12, '#2a2e36'); T.rect(x - w * 0.56, y + h - 10, x + w * 0.56, y + h, '#2a2e36'); T.rect(x - w * 0.62, y + 10, x + w * 0.62, y + 12, '#5a626e')
    T.rect(x - w / 2, y + 12, x + w / 2, y + h - 10, cc * 0.30); T.degrade(x - w / 2, y + 12, x + w / 2, y + h - 10, 1.25, 0.7)
    if not vide:
        T.ell(x, y + h * 0.40, w * 0.2, h * 0.24, '#06141a', 0.85, blur=1.0); T.ell(x, y + h * 0.70, w * 0.16, w * 0.16, '#06141a', 0.85, blur=1.0)
        for q in range(5): T.ell(x + (r.random() - 0.5) * w * 0.7, y + 16 + r.random() * (h - 34), 1.2, 1.2, cc, 0.7)      # bulles
    T.rect(x - w / 2 + 3, y + 14, x - w / 2 + 6, y + h - 12, '#ffffff', 0.28); T.rect(x + w / 2 - 5, y + 14, x + w / 2 - 3.5, y + h - 12, '#ffffff', 0.12)
    T.rect(x - w / 2, y + 12, x - w / 2 + 1.2, y + h - 10, '#0a0c10', 0.7); T.rect(x + w / 2 - 1.2, y + 12, x + w / 2, y + h - 10, '#0a0c10', 0.7)


# ================================================================== L'ATELIER DE CHRONOX
@lieu('usine', ['int_nuit', 'int_alarme', 'int_cyan', 'int_neon'], ('capsules', 'couloir', 'relais'),
      info=dict(x=(-2600.0, 2600.0), reperes=dict(prototype_01=-150.0, modele_02=-50.0, noyau=0.0, portes_couloir='tous les 560 (… -280, 280, 840 …)',
                                                 piliers_avant='tous les 760 (flous, devant les persos)'),
                murs=[(-1e5, 1e5, 520.0, 330.0)], sol='dur', plafond=dict(capsules=330.0, relais=330.0, couloir=172.0), boucle=dict(capsules=900.0, couloir=1120.0)),
      look=dict(reflet=0.22))
def usine(lum, etat):
    """états : capsules (grande salle : deux niveaux de capsules, passerelle, écrans, câbles ; « prototype 01 » vide et « modèle 02 ») ;
    couloir (couloir industriel en boucle : portes blindées, tuyaux, feux d'alarme) ; relais (la salle autour d'un noyau d'énergie)."""
    if etat == 'normal': etat = 'capsules'
    sc = Sc('usine', lum, etat); lm = sc.lum; sc.ciel_ = None
    me = M.matiere('metal', 1024, teinte='#4c545e', panneaux=4, rouille=0.3); sombre = M.matiere('metal', 512, teinte='#2e333b', panneaux=2, rouille=0.15)
    acc = {'int_alarme': '#ff4a3a', 'int_cyan': '#35d6f0'}.get(lum, '#2ad8f0')
    if etat == 'couloir':
        Hc, dw, per = 172.0, 150.0, 1120.0
        T = Toile(0, per, 0, Hc, 2.0)
        T.mat(0, 0, per, Hc, me, ech=2.0)
        for yy, cc in ((150, '#6a4a2a'), (138, '#3a5a6a'), (128, '#5a5e66')): T.rect(0, yy, per, yy + 7, cc); T.rect(0, yy, per, yy + 1.6, '#000000', 0.4); T.rect(0, yy + 5.6, per, yy + 7, '#ffffff', 0.18)
        for q in range(0, int(per), 140): T.rect(q, 126, q + 5, 160, '#2a2e36')                                       # colliers des tuyaux
        T.rect(0, 0, per, 16, '#1c1e24')
        for q in range(0, int(per), 24): T.poly([(q, 0), (q + 12, 0), (q + 24, 16), (q + 12, 16)], '#d8b02a', 0.9)    # bande de danger
        for px in (280, 840):                                                                                        # portes blindées
            T.mat(px - 46, 0, px + 46, 112, sombre, ech=2.0); T.rect(px - 50, 0, px - 46, 116, '#16181c'); T.rect(px + 46, 0, px + 50, 116, '#16181c'); T.rect(px - 50, 112, px + 50, 118, '#16181c')
            T.rect(px - 1, 0, px + 1, 112, '#0a0a0c'); T.ell(px - 14, 58, 7, 7, '#5a626e'); T.ell(px - 14, 58, 4, 4, '#1c1e24'); T.rect(px + 16, 60, px + 34, 84, '#0c0e12')
        _eclaire(sc, T, 0.8, 0.8, 1.0, 0)
        for px in (280, 840): _txt(T, 'B-%02d' % (px // 280), px + 25, 66, 9, acc); T.rect(px - 8, 122, px + 8, 127, acc)
        sc.carte(T, 0, 0, dw, per=per); sc.info['murs'] = [(-1e5, 1e5, dw, Hc)]
        for px in (280, 840): _halo(sc, px, 124, dw - 0.5, 26, acc, 0.9, puls=(0.7, 0.3, 0.2 if lum == 'int_alarme' else 0.05, px), per=per, choc_flick=True)
        for k in range(-9, 10): sc.flaque(280 + k * 560, dw - 30, 150, acc, 0.30, puls=(0.7, 0.3, 0.2 if lum == 'int_alarme' else 0.05, 0.0))
        for k in range(-7, 8): _plafonnier(sc, k * 380.0, 70, Hc + 14, '#dfe8f4', 150, 0.34, flick=(0.5 if k % 3 == 0 else 0.0), cone=False)
        sc.sol(sombre, tk=2.5, plafond=True, h=Hc)
        S_ = Toile(-2800, 2800, -290, 160, 0.8); _sol_bruit(S_, 3, 0.25)
        S_.rect(-2800, 132, 2800, 150, '#000000', 0.45, blur=4.0); S_.rect(-2800, -64, 2800, -58, '#d8b02a', 0.6); S_.rect(-2800, 96, 2800, 101, '#d8b02a', 0.5)
        sc.sol(M.matiere('metal', 1024, teinte='#565c66', panneaux=8, rouille=0.2), tk=3.0, trace=S_, reflet=0.26, reflet_d=dw)
        Tu = Toile(0, 900, 0, 30, 1.0)                                                                               # tuyaux flous du premier plan (en haut)
        Tu.rect(0, 6, 900, 22, '#2a2e36'); Tu.rect(0, 17, 900, 19, '#6a727e', 0.6)
        for q in range(0, 900, 300): Tu.rect(q, 2, q + 14, 26, '#1c1e24')
        Tu.im[..., :3] *= sc.mur(0.7); sc.carte(Tu, 0, 128, -90, per=900)
        sc.particules('poussiere', 30, 1100, (4, 160), (-80, 140), '#dfe8f4', 0.9, (0.2, 0.02), 0.35)
        sc.info.update(x=(-2600.0, 2600.0), poussiere='#8a8e96', sol='dur')
        return sc.fini()
    Hc, dw, per = 330.0, 520.0, 900.0
    T = Toile(0, per, 0, Hc, 1.6)                                                                                    # mur du fond (périodique)
    T.mat(0, 0, per, Hc, me, ech=1.6); T.rect(0, 0, per, 14, '#1c1e24')
    T.mat(0, 158, per, 172, sombre, ech=1.6); T.rect(0, 155, per, 158, '#000000', 0.45, 'atop', 1.0)                 # passerelle du 2e niveau
    for q in range(0, int(per), 30): T.rect(q, 172, q + 1.5, 196, '#3a3f48')
    T.rect(0, 195, per, 197.5, '#5a626e')
    caps = [(90 + i * 180, yy) for yy in (16, 174) for i in range(5)]
    for i, (cx, yy) in enumerate(caps):
        if etat == 'relais' and yy < 100: continue
        _capsule(T, cx, yy, 46, 112 if yy < 100 else 106, acc, seed=i)
        for q in range(2): T.ligne([(cx - 10 + q * 20, yy + 112), (cx - 16 + q * 34, min(Hc, yy + 140)), (cx - 30 + q * 60, Hc)] if yy > 100 else [(cx - 10 + q * 20, yy + 112), (cx - 22 + q * 44, 156)], '#16181c', 2.2)
    for q in range(4):                                                                                               # câbles en guirlande
        x0 = 40 + q * 220; T.ligne([(x0 + 200 * i / 12, Hc - 6 - 26 * math.sin(math.pi * i / 12)) for i in range(13)], '#121418', 2.4)
    _eclaire(sc, T, 0.75, 0.75, 1.0, 0)
    T.im[..., :3] *= 0.9
    for i, (cx, yy) in enumerate(caps):                                                                              # le liquide des capsules émet
        if not (etat == 'relais' and yy < 100): T.rect(cx - 20, yy + 14, cx + 20, yy + 100, acc, 0.22)
    _ecran(T, 20, 60, 70, 110, acc, 2, 'courbes'); _ecran(T, 470, 222, 520, 262, '#57f287', 5, 'barres'); _ecran(T, 830, 70, 880, 120, acc, 7, 'texte')
    sc.carte(T, 0, 0, dw, per=per); sc.info['murs'] = [(-1e5, 1e5, dw, Hc)]
    G = Toile(0, per, 0, Hc, 0.25)                                                                                   # lueur des capsules et des écrans (respire)
    for (cx, yy) in caps:
        if not (etat == 'relais' and yy < 100): G.lueur(cx, yy + 56, 52, 80, acc, 0.42, libre=True)
    G.im[..., 3] = 1; sc.carte(G, 0, 0, dw - 1, add=True, brume=False, per=per, puls=(0.85, 0.15, 0.06, 0.0), net=True, choc_flick=True)
    if etat == 'capsules':                                                                                           # les deux capsules de l'histoire
        E = Toile(-190, -10, 0, 150, 2.0)
        _capsule(E, -150, 16, 50, 118, acc, vide=True, seed=3); _capsule(E, -50, 16, 50, 118, acc, seed=4)
        E.im[..., :3] *= sc.mur(0.8); E.rect(-176, 2, -124, 13, '#d8dce4'); E.rect(-76, 2, -24, 13, '#d8dce4')
        _txt(E, 'PROTOTYPE 01', -150, 4.5, 6, '#101218'); _txt(E, 'MODÈLE 02', -50, 4.5, 6, '#101218')
        sc.carte(E, d=dw - 26)
        for cx in (-150, -50): _halo(sc, cx, 76, dw - 27, 70, acc, 0.5, puls=(0.8, 0.2, 0.07, cx))
    else:                                                                                                            # relais : noyau d'énergie entre deux anneaux
        N = Toile(-150, 150, 0, Hc, 1.4)
        N.mat(-120, 0, 120, 34, sombre, ech=2.0); N.mat(-120, Hc - 34, 120, Hc, sombre, ech=2.0); N.mat(-70, 34, 70, 52, me, ech=2.0); N.mat(-70, Hc - 52, 70, Hc - 34, me, ech=2.0)
        N.im[..., :3] *= sc.mur(0.8); N.rect(-34, 52, 34, Hc - 52, '#bff6ff'); N.degrade(-34, 52, 34, Hc - 52, 0.9, 1.0)
        sc.carte(N, d=dw - 120); sc.info['murs'].append((-120.0, 120.0, dw - 120, Hc))
        for yy in (80, 165, 250): _halo(sc, 0, yy, dw - 121, 120, '#5ae8ff', 0.9, puls=(0.72, 0.28, 0.21, yy * 0.1), rx=150, choc_flick=True)
        sc.flaque(0, dw - 140, 330, '#5ae8ff', 0.6, puls=(0.75, 0.25, 0.21, 0.0))
        sc.particules('braises', 40, 700, (10, 300), (200, 480), '#8af0ff', 1.2, (0.0, 1.0), 0.9)
    for k in range(-6, 7): _plafonnier(sc, k * 450.0 + 225, 300, Hc + 6, '#dfe8f4' if lum != 'int_alarme' else '#ff6a5a', 190, 0.36, flick=(0.5 if k % 4 == 1 else 0.0))
    sc.sol(sombre, tk=2.0, plafond=True, h=Hc)
    S_ = Toile(-2800, 2800, -290, 540, 0.8); _sol_bruit(S_, 5, 0.28)
    S_.rect(-2800, 500, 2800, 540, '#000000', 0.5, blur=6.0)
    for vv in (-70, 120): S_.rect(-2800, vv, 2800, vv + 6, '#d8b02a', 0.55)
    for q in range(-2700, 2701, 450): S_.rect(q - 3, -290, q + 3, 500, '#1c1e24', 0.5)
    sc.sol(M.matiere('beton', 1024, teinte='#5c6068', joints=256, sale=0.8), tk=3.0, trace=S_, reflet=0.30, reflet_d=dw)
    Pl = Toile(-22, 22, 0, 420, 1.0)                                                                                 # piliers flous du premier plan
    Pl.mat(-16, 0, 16, 420, sombre, ech=1.5); Pl.rect(-22, 0, 22, 14, '#16181c'); Pl.rect(-16, 0, -11, 420, '#000000', 0.4); Pl.im[..., :3] *= sc.mur(0.55)
    sc.carte(Pl, 380 - 22, 0, -130, per=760)
    sc.particules('poussiere', 36, 1200, (4, 300), (-100, 480), '#dfe8f4', 1.0, (0.12, 0.03), 0.34)
    sc.info.update(x=(-2600.0, 2600.0), poussiere='#8a8e96', sol='dur')
    return sc.fini()


# ================================================================== L'INTÉRIEUR DE L'ÉCOLE
@lieu('ecole_int', ['int_neon', 'int_alarme', 'int_soir', 'int_cyan', 'int_nuit'], ('couloir', 'salle'),
      info=dict(x=(-2600.0, 2600.0), reperes=dict(portes_couloir='tous les 1200 (x = 680 + k·1200)', casiers='x = 40..520 + k·1200', caisson=0.0, relais=380.0,
                                                 ecrans=(-420.0, 420.0)),
                murs=[(-1e5, 1e5, 165.0, 150.0)], sol='dur', plafond=dict(couloir=150.0, salle=260.0), boucle=dict(couloir=1200.0)),
      look=dict(reflet=0.24))
def ecole_int(lum, etat):
    """états : couloir (long couloir en boucle : casiers, portes de classes, panneaux d'affichage, néons qui grésillent) ;
    salle (salle secrète anti-raid : mur d'écrans, baies de serveurs, caisson de verre et son noyau instable, relais)."""
    if etat == 'normal': etat = 'couloir'
    sc = Sc('ecole_int', lum, etat); lm = sc.lum; sc.ciel_ = None
    neon = {'int_alarme': '#ff5a4a', 'int_soir': '#ffd9a8', 'int_cyan': '#8af0ff'}.get(lum, '#eaf6ff')
    if etat == 'couloir':
        Hc, dw, per = 150.0, 165.0, 1200.0
        T = Toile(0, per, 0, Hc, 2.2)
        T.mat(0, 0, per, Hc, M.matiere('crepi', 1024, teinte='#e4dfd0', sale=0.6), ech=2.2); T.rect(0, 0, per, 54, '#5f918e', 0.92); T.rect(0, 53, per, 56, '#3f6a68'); T.rect(0, 0, per, 6, '#3a3a3e')
        mc = M.matiere('metal', 512, teinte='#6f8092', panneaux=8, rouille=0.08)
        for i in range(28):                                                                                          # casiers
            x0 = 40 + i * 17.2; T.mat(x0, 6, x0 + 16.4, 70, mc, ech=2.2, mul=(1.0, 1.0, 1.0) if i % 2 else (0.9, 0.93, 1.0))
            for q in range(3): T.rect(x0 + 3, 60 - q * 2.6, x0 + 13.4, 61 - q * 2.6, '#000000', 0.5)
            T.rect(x0 + 12, 36, x0 + 13.6, 41, '#d8dce4'); T.rect(x0 + 16.2, 6, x0 + 17.2, 70, '#000000', 0.55)
        T.rect(40, 70, 40 + 28 * 17.2, 72, '#3a4450'); T.rect(40, 72, 40 + 28 * 17.2, 76, '#000000', 0.25, 'atop', 1.2)
        T.rect(636, 0, 724, 90, '#d8d2c2'); T.mat(642, 0, 718, 86, M.matiere('bois', 512, teinte='#9a6a3c', lames=2), ech=2.5)      # porte de classe
        T.rect(664, 48, 696, 78, '#1c2a34'); T.rect(664, 48, 696, 78, lm['vitre_b'], 0.4); T.ell(710, 42, 2.2, 2.2, '#c8ccd0')
        T.rect(730, 62, 770, 76, '#2a4a8a'); T.mat(820, 46, 960, 96, M.matiere('bois', 256, teinte='#b08a58', lames=1), ech=2.0); T.rect(818, 44, 962, 98, '#6a4a2a', 0.0)
        r = rng(4)
        for q in range(11):
            ax, ay = 826 + 122 * r.random(), 50 + 32 * r.random(); T.rect(ax, ay, ax + 10 + 8 * r.random(), ay + 12, ['#f4f0e4', '#f8e08a', '#a8d8f0', '#f0a8a8'][q % 4])
        T.ell(1090, 104, 11, 11, '#2a2a2e'); T.ell(1090, 104, 9.4, 9.4, '#f4f2ec'); T.ligne([(1090, 104), (1090, 111)], '#1a1a1e', 1.0); T.ligne([(1090, 104), (1095, 102)], '#1a1a1e', 1.0)
        T.ombre(0, 138, per, 152, 0.3, 4.0); _eclaire(sc, T, 0.92, 0.88, 1.04, 0)
        _txt(T, 'SALLE %d' % 12, 750, 65, 7, '#f4f4f4')
        sc.carte(T, 0, 0, dw, per=per); sc.info['murs'] = [(-1e5, 1e5, dw, Hc)]
        sc.fen([(664.0 + k * per, 48.0, 696.0 + k * per, 78.0, False) for k in range(-3, 3)], dw)
        Nt = Toile(-46, 46, -6, 6, 2.0); Nt.rect(-40, -1.6, 40, 1.6, neon); Nt.lueur(0, 0, 46, 6, neon, 0.8, libre=True); Nt.im[..., 3] = 1
        for k in range(-9, 10):                                                                                      # néons du plafond : certains grésillent
            x = k * 300.0 + 150; fk = 0.75 if k % 4 == 0 else 0.12 if k % 3 == 0 else 0.0
            sc.carte(Nt, x - 46, Hc - 9, 95, add=True, brume=False, puls=(1.0, 0.04, 1.3, k), flick=fk, choc_flick=True, net=True)
            sc.flaques.append(dict(x=x, d=95.0, r=170.0, c=tuple(float(v) for v in col(neon)), g=0.26, flick=fk))
        sc.sol(M.matiere('dalles', 512, teinte='#d0d2d0', nx=8, ny=8, joint=2, var=0.06), tk=2.4, plafond=True, h=Hc)
        S_ = Toile(-2800, 2800, -290, 175, 0.8); _sol_bruit(S_, 8, 0.16)
        S_.rect(-2800, 150, 2800, 175, '#000000', 0.42, blur=4.0)
        sc.sol(M.matiere('dalles', 1024, teinte='#b9b4a6', teinte2='#8fa09c', nx=12, ny=12, joint=2, var=0.10, decale=False, poli=0.9), tk=3.0, trace=S_, reflet=0.30, reflet_d=dw)
        sc.particules('poussiere', 26, 1100, (4, 140), (-80, 150), '#ffffff', 0.9, (0.1, 0.02), 0.30)
        sc.info.update(x=(-2600.0, 2600.0), poussiere='#c8c4b8', sol='dur')
        return sc.fini()
    Hc, dw = 260.0, 420.0                                                                                            # ---- salle secrète anti-raid
    acc = {'int_alarme': '#ff4a3a'}.get(lum, '#35d6f0')
    sombre = M.matiere('metal', 512, teinte='#2c313a', panneaux=2, rouille=0.1)
    T = Toile(0, 700, 0, Hc, 1.6); T.mat(0, 0, 700, Hc, sombre, ech=1.6)                                             # mur de baies de serveurs (périodique)
    for q in range(5):
        x0 = 30 + q * 136; T.rect(x0, 10, x0 + 100, 190, '#14161a'); T.rect(x0 + 4, 14, x0 + 96, 186, '#1e2128')
        for e in range(14): T.rect(x0 + 8, 20 + e * 12, x0 + 92, 28 + e * 12, '#101216')
    _eclaire(sc, T, 0.7, 0.75, 1.0, 0); r = rng(6)
    for q in range(5):
        for e in range(14):
            for z_ in range(3):
                if r.random() < 0.7: T.rect(36 + q * 136 + 8 + z_ * 7, 23 + e * 12, 36 + q * 136 + 11 + z_ * 7, 25.5 + e * 12, [acc, '#57f287', '#faa61a'][int(r.random() * 3)])
    sc.carte(T, 0, 0, dw, per=700); sc.info['murs'] = [(-1e5, 1e5, dw, Hc)]
    E = Toile(-430, 430, 60, 250, 1.6)                                                                               # mur d'écrans
    for i, (x0, x1, g) in enumerate(((-420, -160, 'texte'), (-150, 150, 'courbes'), (160, 420, 'barres'))): _ecran(E, x0, 80, x1, 240, [acc, '#8fa0ff', '#57f287'][i], 11 + i, g)
    _txt(E, 'ANTI-RAID', 0, 216, 16, '#ffffff')
    sc.carte(E, d=dw - 4)
    for x0 in (-290, 0, 290): _halo(sc, x0, 160, dw - 5, 110, acc, 0.42, puls=(0.9, 0.1, 0.5, x0), flick=0.15, rx=170, choc_flick=True)
    C = Toile(-80, 80, 0, 170, 2.0)                                                                                  # caisson de verre du noyau
    C.mat(-74, 0, 74, 22, sombre, ech=2.0); C.mat(-74, 148, 74, 170, sombre, ech=2.0); C.im[..., :3] *= sc.mur(0.8)
    C.rect(-66, 22, 66, 148, '#bfe8f4', 0.10); C.rect(-66, 22, -63, 148, '#ffffff', 0.35); C.rect(63, 22, 66, 148, '#ffffff', 0.2); C.rect(-52, 24, -46, 146, '#ffffff', 0.10)
    sc.carte(C, d=300)
    _halo(sc, 0, 86, 299, 44, '#ffffff', 1.0, puls=(0.75, 0.25, 0.9, 0.0), flick=0.35, choc_flick=True)               # le noyau instable
    _halo(sc, 0, 86, 298, 120, acc, 0.7, puls=(0.7, 0.3, 0.9, 0.5), flick=0.35, choc_flick=True)
    sc.flaque(0, 290, 260, acc, 0.55, puls=(0.7, 0.3, 0.9, 0.0))
    Rl = Toile(-30, 30, 0, 150, 2.0); Rl.mat(-20, 0, 20, 140, M.matiere('metal', 512, teinte='#5a6474', rouille=0.1), ech=2.0); Rl.rect(-26, 0, 26, 10, '#16181c'); Rl.im[..., :3] *= sc.mur(0.8)
    for e in range(5): Rl.rect(-12, 30 + e * 20, 12, 38 + e * 20, acc)
    sc.carte(Rl, 380 - 30, 0, 320); _halo(sc, 380, 78, 319, 60, acc, 0.4, puls=(0.8, 0.2, 0.3, 0.0))
    for k in range(-4, 5): _plafonnier(sc, k * 420.0 + 210, 240, Hc + 6, neon, 170, 0.22, flick=(0.6 if k % 2 else 0.0))
    sc.sol(sombre, tk=2.0, plafond=True, h=Hc)
    S_ = Toile(-2000, 2000, -290, 440, 0.8); _sol_bruit(S_, 2, 0.26)
    S_.rect(-2000, 400, 2000, 440, '#000000', 0.5, blur=6.0)
    for q in range(7):                                                                                               # câbles au sol vers le caisson
        a = 0.5 + q * 0.38; S_.ligne([(70 * math.cos(a), 300 + 30 * math.sin(a)), (300 * math.cos(a) + 80 * _h(q), 300 + 110 * math.sin(a)), (700 * math.cos(a), 410)], '#101216', 5.0, 0.9)
    sc.sol(M.matiere('tech', 1024, teinte='#1c2028', trait=acc, maille=128, lueur=0.45), tk=2.4, trace=S_, reflet=0.34, reflet_d=dw, mul='#ffffff')
    sc.particules('poussiere', 30, 1000, (4, 240), (-90, 400), '#dff6ff', 0.9, (0.1, 0.04), 0.34)
    sc.info.update(x=(-1700.0, 1700.0), poussiere='#8a8e96', sol='dur')
    return sc.fini()


# ================================================================== LA SALLE DE RÉUNION DE L'ÉCOLE FPE
_RE_BAIES = [(-1180.0, -300.0), (300.0, 1180.0)]


def _chaise(T, x, y=0.0, dos=True, c='#2c3038', s=1.0):
    """chaise de bureau vue de face (ou de dos) : piétement étoile, vérin, assise, dossier rembourré"""
    T.rect(x - 15 * s, y, x + 15 * s, y + 2.4 * s, '#1a1c20'); T.ell(x - 14 * s, y + 1.2 * s, 2 * s, 1.4 * s, '#101114'); T.ell(x + 14 * s, y + 1.2 * s, 2 * s, 1.4 * s, '#101114')
    T.rect(x - 1.4 * s, y + 2, x + 1.4 * s, y + 15 * s, '#3c4048'); T.rect(x - 1.4 * s, y + 2, x - 0.6 * s, y + 15 * s, '#9aa0a8', 0.5)
    T.rect(x - 13 * s, y + 15 * s, x + 13 * s, y + 19 * s, c); T.rect(x - 13 * s, y + 18.2 * s, x + 13 * s, y + 19 * s, '#ffffff', 0.12)
    if dos:
        T.rect(x - 2 * s, y + 19 * s, x + 2 * s, y + 24 * s, '#1a1c20')
        T.poly([(x - 12 * s, y + 23 * s), (x + 12 * s, y + 23 * s), (x + 13 * s, y + 44 * s), (x + 10 * s, y + 47 * s), (x - 10 * s, y + 47 * s), (x - 13 * s, y + 44 * s)], c)
        T.degrade(x - 13 * s, y + 23 * s, x + 13 * s, y + 47 * s, 0.82, 1.08); T.rect(x - 10 * s, y + 45.6 * s, x + 10 * s, y + 47 * s, '#ffffff', 0.10)


@lieu('reunion', ['int_jour', 'int_soir', 'int_alarme'], ('normal',),
      info=dict(x=(-700.0, 700.0), reperes=dict(table=(-200.0, 200.0), table_d=(150.0, 270.0), ecran=0.0, poste_chann=-540.0, coin_itsu=540.0,
                                                 baies=_RE_BAIES, chaises=[-150.0, -50.0, 150.0], chaise_vide=60.0),
                murs=[(-1e5, 1e5, 400.0, 250.0)], sol='dur', plafond=250.0),
      look=dict(reflet=0.20))
def reunion(lum, etat):
    """salle de réunion de l'école FPE : grande table et chaises (une repoussée, vide), écran géant mural (x = 0, lueur qui
    respire), poste informatique de Chann (x = -540), coin d'Itsu et sa borne au voyant (x = 540), baies vitrées sur la cour,
    sol poli, dalles lumineuses au plafond. Mur du fond d = 400, plafond 250."""
    sc = Sc('reunion', lum, etat); lm = sc.lum; sc.ciel_ = None
    Hc, dw = 250.0, 400.0
    alarme = lum == 'int_alarme'
    acc = '#ff4a3a' if alarme else '#35d6f0'
    pan = {'int_soir': '#ffe2b8', 'int_alarme': '#ffb0a0'}.get(lum, '#f4f8ff')
    # ---- dehors (derrière les baies) : ciel, bâtiments de l'école, arbres de la cour. Carte opaque BORNÉE en hauteur (y -10..358 à
    #      d = 890) : vue par les baies (y 36..216 à d = 400) pour toute caméra hc 30..80, sans déborder sur le plafond ni le sol
    O = Toile(-2600, 2600, -10, 358, 0.35)
    zen, mid, hor = col(lm['zen']), col(lm['mid']), col(lm['hor'])
    v = np.linspace(1, 0, O.h, dtype=F32)[:, None, None]                         # 1 en haut, 0 en bas
    O.im[..., :3] = np.where(v > 0.45, mid + (zen - mid) * ((v - 0.45) / 0.55), hor + (mid - hor) * (v / 0.45)); O.im[..., 3] = 1
    if not alarme: O.lueur(-900, 120, 900, 200, lm['sol']['c'], 0.35 if lum == 'int_jour' else 0.7, libre=True)
    r = rng(23); x = -2600.0
    while x < 2600:                                                                  # silhouettes d'immeubles / ailes de l'école
        w, h = 160 + 260 * r.random(), 90 + 170 * r.random() ** 1.4
        O.rect(x, -10, x + w, h, col('#b8b4ac') * sc.mur(0.55) * 0.95 if not alarme else '#2a1418')
        for yy in range(30, int(h) - 30, 40):
            for xx in range(int(x) + 18, int(x + w) - 26, 40):
                on = r.random() < lm['allume']
                O.rect(xx, yy, xx + 20, yy + 22, lm.get('fen_on', '#ffd08a') if on else lm['vitre_h'], 0.8 if on else 0.55)
        x += w + 30 * r.random()
    O.rect(-2600, -10, 2600, 22, '#4a6a34' if lum == 'int_jour' else '#3a4030' if lum == 'int_soir' else '#1c1012')      # pelouse de la cour
    O.brume(lm['brume'] if not alarme else '#3a0c12', 0.18)
    sc.carte(O, d=890, brume=False, flou=0.8)
    _arbres(sc, [-1350, -980, -640, 620, 960, 1320], 860, h=230, vent=1.2, seed=4, dj=0.0)
    # ---- mur du fond : crépi clair, soubassement bois, baies vitrées, panneau d'acoustique derrière l'écran
    crepi = M.matiere('crepi', 1024, teinte='#e6e1d6', sale=0.25, grain=0.3)
    bois = M.matiere('bois', 512, teinte='#8a6440', lames=3)
    T = Toile(-1500, 1500, 0, Hc, 1.4)
    T.mat(-1500, 0, 1500, Hc, crepi, ech=1.4)
    T.mat(-1500, 0, 1500, 28, bois, ech=1.6); T.rect(-1500, 27, 1500, 29.5, '#5a3e26'); T.rect(-1500, 0, 1500, 4, '#3a2a1e')
    T.mat(-250, 40, 250, 236, M.matiere('bois', 512, teinte='#6e5236', lames=10), ech=1.6)                     # panneau bois derrière l'écran
    for q in range(-250, 251, 25): T.rect(q - 0.6, 40, q + 0.6, 236, '#000000', 0.25)
    T.ombre(-250, 34, 250, 42, 0.35, 3.0)
    wins = []
    for (a, b) in _RE_BAIES:                                                         # baies : cadre alu, meneaux, vitres (trous)
        n = int(round((b - a) / 110)); wp = (b - a) / n
        T.rect(a - 6, 30, b + 6, 222, '#c8ccd0')
        for i in range(n):
            x0, x1 = a + i * wp + 3, a + (i + 1) * wp - 3
            T.trou(x0, 36, x1, 216); wins.append((x0, 36.0, x1, 216.0, False))
        T.rect(a - 6, 92, b + 6, 95, '#c8ccd0')                                      # traverse (garde-corps)
    _eclaire(sc, T, 0.92, 0.86, 1.04, 0.06)
    for (x0, y0, x1, y1, _) in wins:                                                 # vitre : léger voile + reflets obliques
        T.rect(x0, y0, x1, y1, lm['vitre_b'], 0.10)
        T.poly([(x0 + 10, y0), (x0 + 30, y0), (x0 + 70, y1), (x0 + 50, y1)], '#ffffff', 0.07)
    T.ombre(-1500, 222, 1500, 252, 0.25, 6.0)
    sc.carte(T, d=dw); sc.info['murs'] = [(-1e5, 1e5, dw, Hc)]
    sc.fen(wins, dw)
    # ---- écran géant mural (allumé) : diaporama de l'école
    E = Toile(-170, 170, 70, 222, 2.0)
    E.rect(-166, 74, 166, 220, '#0c0d10'); E.rect(-160, 80, 160, 214, '#121820')
    if alarme:
        E.rect(-160, 80, 160, 214, '#3a0a0e'); E.rect(-160, 196, 160, 214, '#c0201c')
        _txt(E, 'ALERTE RAID', 0, 199, 11, '#ffffff'); _txt(E, 'SERVEUR ATTAQUÉ', 0, 150, 16, '#ff6a5a')
        _ecran(E, -140, 92, 140, 136, '#ff4a3a', 31, 'courbes')
    else:
        E.rect(-160, 80, 160, 214, '#16243a'); E.degrade(-160, 80, 160, 214, 0.8, 1.25)
        E.rect(-160, 196, 160, 214, '#5865f2'); _txt(E, 'ÉCOLE FPE — RÉUNION', 0, 199.5, 10, '#ffffff')
        _ecran(E, -146, 92, -10, 184, '#57f287', 32, 'barres'); _ecran(E, 6, 92, 146, 184, '#35d6f0', 33, 'courbes')
    E.rect(-160, 210, 160, 214, '#ffffff', 0.10)
    sc.carte(E, d=dw - 3)
    _halo(sc, 0, 147, dw - 4, 110, acc if alarme else '#8fb4ff', 0.30, puls=(0.88, 0.12, 0.05, 0.0), rx=230)
    sc.flaque(0, dw - 40, 260, acc if alarme else '#8fb4ff', 0.22, puls=(0.88, 0.12, 0.05, 0.0))
    # ---- poste de Chann (côté gauche) : bureau, trois écrans, tour, chaise
    P = Toile(-640, -440, 0, 80, 2.0)
    P.rect(-620, 27, -460, 30, '#d8d4cc'); P.rect(-620, 25, -460, 27, '#8a8478')
    P.rect(-616, 0, -612, 25, '#5a5650'); P.rect(-468, 0, -464, 25, '#5a5650'); P.rect(-604, 0, -580, 22, '#22252b'); P.rect(-600, 18, -584, 19, acc, 0.9)
    for xm in (-575, -540, -505): P.rect(xm - 2, 30, xm + 2, 36, '#2a2c30'); P.rect(xm - 8, 30, xm + 8, 31.5, '#2a2c30')
    P.rect(-555, 30.5, -525, 32, '#3a3c42')
    _eclaire(sc, P, 0.85, 0.8, 1.0, 0)
    for i, xm in enumerate((-575, -540, -505)): _ecran(P, xm - 16, 37, xm + 16, 57, ['#35d6f0', '#57f287', '#8fa0ff'][i] if not alarme else '#ff4a3a', 40 + i, ['texte', 'courbes', 'barres'][i])
    _txt(P, 'CHANN', -540, 6, 5, '#ffffff', 0.55)
    sc.carte(P, d=300)
    _halo(sc, -540, 47, 299, 34, '#8fc8ff' if not alarme else acc, 0.45, puls=(0.9, 0.1, 0.4, 1.0), rx=70)
    sc.flaque(-540, 280, 120, '#8fc8ff' if not alarme else acc, 0.20)
    Cc = Toile(-560, -520, 0, 50, 2.0); _chaise(Cc, -540, 0, True, '#24282e', 0.95); Cc.im[..., :3] *= sc.mur(0.85); sc.carte(Cc, d=262)
    # ---- coin d'Itsu (côté droit) : tapis, borne avec voyant, plante, pouf
    I = Toile(450, 640, 0, 100, 2.0)
    I.rect(520, 0, 560, 6, '#2a2e36'); I.rect(526, 6, 554, 62, '#d8dce2'); I.rect(526, 6, 530, 62, '#ffffff', 0.35); I.rect(550, 6, 554, 62, '#000000', 0.18)
    I.rect(522, 62, 558, 68, '#2a2e36'); I.rect(530, 40, 550, 56, '#14161a')
    I.rect(600, 0, 620, 18, '#b0805a'); I.rect(600, 15, 620, 18, '#8a5a3a')                                   # pot + plante
    for q in range(9):
        a_ = -1.25 + q * 0.31; I.poly([(610, 17), (610 + 30 * math.sin(a_) - 3, 17 + 34 * math.cos(a_) ** 0.6), (610 + 30 * math.sin(a_) + 3, 17 + 34 * math.cos(a_) ** 0.6)], ['#2f5a2a', '#46793a', '#3a6a30'][q % 3])
    I.ell(478, 8, 18, 9, '#6a5a8a'); I.ell(478, 12, 16, 4, '#ffffff', 0.10)                                   # pouf
    _eclaire(sc, I, 0.88, 0.82, 1.02, 0)
    _ecran(I, 531, 41, 549, 55, acc if alarme else '#b58cff', 50, 'texte')
    _txt(I, 'ITSU', 540, 20, 5, '#4a4e58', 0.8)
    sc.carte(I, d=300)
    _halo(sc, 540, 74, 299, 9, acc if alarme else '#b58cff', 1.0, puls=(0.6, 0.4, 0.12, 0.0), choc_flick=True)    # voyant de la borne
    _halo(sc, 540, 48, 298.6, 30, acc if alarme else '#b58cff', 0.35, puls=(0.7, 0.3, 0.12, 0.0))
    sc.flaque(540, 280, 90, acc if alarme else '#b58cff', 0.18, puls=(0.7, 0.3, 0.12, 0.0))
    # ---- chaises du fond (derrière la table), table, chaises de devant (une repoussée, vide)
    C1 = Toile(-240, 240, 0, 50, 2.0)
    for xc in (-150, -50, 50, 150): _chaise(C1, xc, 0, True, '#3a4250')
    C1.im[..., :3] *= sc.mur(0.85); sc.carte(C1, d=285)
    Tb = Toile(-215, 215, 0, 34, 2.0)                                                 # table : plateau vu par-dessus, chant, pieds
    Tb.rect(-205, 0, -195, 22, '#3a3c42'); Tb.rect(195, 0, 205, 22, '#3a3c42'); Tb.rect(-90, 0, -80, 22, '#3a3c42'); Tb.rect(80, 0, 90, 22, '#3a3c42')
    Tb.rect(-210, 22, 210, 26.5, '#5a3c26'); Tb.rect(-210, 26.5, 210, 33, '#9a7450'); Tb.degrade(-210, 26.5, 210, 33, 0.92, 1.12)
    Tb.rect(-210, 26.3, 210, 27, '#ffffff', 0.22)
    for xs, c_ in ((-120, '#e8e6e0'), (-30, '#3a3c42'), (70, '#e8e6e0'), (140, '#c8a060')): Tb.rect(xs, 29, xs + 16, 30.4, c_, 0.9)   # papiers, portable
    _eclaire(sc, Tb, 0.9, 0.85, 1.02, 0.05)
    sc.carte(Tb, d=150)
    C2 = Toile(-200, 200, 0, 50, 2.0)
    for xc in (-150, -50, 150): _chaise(C2, xc, 0, True, '#2c323c')
    C2.im[..., :3] *= sc.mur(0.8); sc.carte(C2, d=128)
    C3 = Toile(40, 80, 0, 50, 2.0); _chaise(C3, 60, 0, True, '#2c323c'); C3.im[..., :3] *= sc.mur(0.8); sc.carte(C3, d=95)     # la chaise vide, repoussée
    # ---- plafond : dalles lumineuses encastrées
    Nt = Toile(-40, 40, -10, 10, 2.0); Nt.rect(-34, -6, 34, 6, pan); Nt.lueur(0, 0, 40, 10, pan, 0.6, libre=True); Nt.im[..., 3] = 1
    for dd in (120.0, 290.0):
        for k in range(-3, 4):
            x = k * 280.0; fk = (0.6 if (alarme and k % 2) else 0.0)
            sc.carte(Nt, x - 40, Hc - 10, dd, add=True, brume=False, puls=(1.0, 0.03, 1.1, k), flick=fk, choc_flick=True, net=True)
            sc.flaques.append(dict(x=x, d=dd, r=170.0, c=tuple(float(v) for v in col(pan)), g=0.18 if alarme else 0.24, flick=fk))
    if alarme:                                                                        # gyrophares d'alarme au-dessus des baies
        for xa in (-740.0, 740.0):
            _halo(sc, xa, 238, dw - 2, 14, '#ff3a2a', 1.0, puls=(0.5, 0.5, 0.35, 0.0), choc_flick=True)
            _halo(sc, xa, 200, dw - 3, 90, '#ff3a2a', 0.35, puls=(0.5, 0.5, 0.35, 0.0), rx=200)
    sc.sol(M.matiere('dalles', 512, teinte='#f0eee8', nx=4, ny=4, joint=1, var=0.04), tk=2.0, plafond=True, h=Hc)
    S_ = Toile(-1800, 1800, -290, 420, 0.8); _sol_bruit(S_, 6, 0.10)
    S_.rect(-1800, 385, 1800, 420, '#000000', 0.40, blur=6.0)                         # occlusion au pied du mur
    S_.rect(-330, 105, 330, 330, '#3a4658', 0.55, blur=1.5); S_.rect(-322, 112, 322, 323, '#4a586c', 0.35)       # tapis sous la table
    S_.ell(0, 205, 230, 60, '#000000', 0.30, blur=12.0)                               # ombre de la table
    S_.ell(-540, 300, 100, 26, '#000000', 0.28, blur=8.0); S_.ell(540, 300, 70, 22, '#000000', 0.25, blur=8.0)
    sc.sol(M.matiere('dalles', 1024, teinte='#c8c4bc', teinte2='#b4b0a8', nx=6, ny=6, joint=1, var=0.05, decale=False, poli=1.0), tk=2.6, trace=S_,
           reflet=0.22, reflet_d=dw)
    sc.particules('poussiere', 22, 1000, (4, 220), (-80, 380), '#ffffff', 0.9, (0.08, 0.02), 0.25)
    sc.info.update(x=(-700.0, 700.0), poussiere='#c8c4b8', sol='dur')
    return sc.fini()


# ================================================================== LA MÉMOIRE (fond noir des souvenirs)
@lieu('memoire', ['noir', 'espace'], ('normal', 'vide'),
      info=dict(x=(-1e6, 1e6), reperes={}, murs=[], sol='miroir noir', infini=True), look=dict(reflet=0.34))
def memoire(lum, etat):
    """noir profond, miroir sombre au sol, petites lumières qui naissent, cadres de souvenirs flous et désaturés qui flottent
    au loin (état vide : sans les cadres)."""
    sc = Sc('memoire', lum, etat); lm = sc.lum; r = rng(15)
    sc.ciel(etoiles=0.35, sans_nuages=True)
    if etat != 'vide':
        for i in range(9):                                                         # cadres de souvenirs : formes vagues, délavées
            w, h = 150 + 120 * r.random(), 100 + 70 * r.random()
            T = Toile(0, w, 0, h, 0.6); base = col(['#6a6e80', '#807468', '#5e7078', '#786a78'][i % 4])
            T.rect(0, 0, w, h, base * 0.55); T.rect(0, 0, w, h * 0.42, base * 0.36)
            for q in range(3): T.ell(w * (0.25 + 0.25 * q), h * 0.42, w * 0.07, h * 0.20, base * 0.16, 0.9, blur=2.0); T.ell(w * (0.25 + 0.25 * q), h * 0.68, w * 0.045, w * 0.045, base * 0.16, 0.9, blur=2.0)
            T.im *= 0.9
            for (a, b, c, e) in ((0, 0, w, 3), (0, h - 3, w, h), (0, 0, 3, h), (w - 3, 0, w, h)): T.rect(a, b, c, e, '#c8ccd8', 0.55)
            sc.carte(T, -1700 + 400 * i + 150 * r.random(), 60 + 260 * r.random(), 500 + 900 * r.random(), per=3900, flotte=(10 + 10 * r.random(), 300 + 200 * r.random(), i),
                     flou=1.6, a=0.75, brume_k=0.5)
    sc.sol(M.matiere('tech', 512, teinte='#0c0c12', trait='#2a2c40', maille=256, lueur=0.25), tk=1.6, a=0.85, reflet=0.42, reflet_d=600, mul='#ffffff', horizon='#06060a')
    sc.particules('lucioles', 34, 1500, (4, 320), (-120, 900), '#e8ecff', 1.5, (0.04, 0.10), 0.85, suivi=True)
    sc.particules('volutes', 10, 1800, (0, 80), (60, 700), '#1a1c2c', 90.0, (0.2, 0.0), 0.30)
    sc.info.update(x=(-1e6, 1e6), poussiere=None, sol='miroir')
    return sc.fini()
from . import decor2_lieu_livre  # noqa: E402,F401  (lieu « livre » : engine/decor2_lieu_livre.py)
from . import decor2_lieu_chambre  # noqa: E402,F401  (lieu « chambre » : engine/decor2_lieu_chambre.py)
from . import decor2_lieu_sommet  # noqa: E402,F401  (lieu « sommet » : engine/decor2_lieu_sommet.py)
from . import decor2_lieu_poppy  # noqa: E402,F401  (lieu « poppy » : engine/decor2_lieu_poppy.py)
