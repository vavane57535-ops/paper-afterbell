"""Décors D6 / D7 (la tour de l'horloge) + variantes de la cour D2, dans le style de engine/decor_ecole.py (école en papier
façon livre animé : papier, carton, traits de crayon, calques en profondeur, flou de profondeur, seul le plan des persos net).
Rien de Paper Afterbell. Ce module NE MODIFIE PAS decor_ecole.py : il réutilise ses outils (Card, Proj, peintres) et
s'enregistre devant lui dans backdrop (une ligne à la fin de backdrop.py).

Variantes (toujours D.bg = dict(kind='world', variant=…) ; aide : decor_tour.bg(vue, lumière, …)) :
  ecole.toit.<nuit|or|aube>[.dalle][.c<secondes>]   D7 le toit de la tour : grand cadran au sol, rebord, vue sur la cour
                                                    en contrebas ; .dalle = la dalle arrachée (trou, poutres, engrenages) ;
                                                    .c430 = le cadran affiche le compte à rebours 07:10
  ecole.escalier.lampe                              D6 en bas : escalier en colimaçon en carton, lampe chaude
  ecole.puits.bleu[.e<n>][.presse]                  D6 le puits des paramètres : panneaux d'interface géants en parallaxe ;
                                                    .e3 = les 3 panneaux du bas effacés ; .presse = bouton enfoncé
  ecole.toits.nuit                                  D2 angle « toits » (scène 13) : terrasses de l'école, la cour en bas
  ecole.ruines.<violet|…>[.c<secondes>]             D2 la cour en ruines (scènes 14-16), ciel violet fissuré lumineux
  ecole.cour.violet / ecole.tour.violet / …         les vues de decor_ecole avec la lumière « violet » (ciel fissuré)
  ecole.cour.<lum>.c<secondes>                      le cadran de la tour (au fond de la cour) affiche le compte à rebours
Les noms commencent par « ecole. » exprès : render.depth_cam donne alors aux persos la même projection que le décor.
Voir engine/README.md, section « Décor : la tour de l'horloge ».
"""
import math, os, hashlib, json
import numpy as np
import cv2
from .gfx import W, H, nfbm, fbm, smoothstep, hexc, rng
from . import paths
from . import decor_ecole as de
from .decor_ecole import Card, C, lit, F32

VERSION = 4                       # à augmenter quand la peinture change (invalide le cache)
CACHE = paths.CACHE
VUES = ('toit', 'escalier', 'puits', 'toits')          # rendues par ce module
LUMIERES = {'toit': ('nuit', 'or', 'aube'), 'escalier': ('lampe',), 'puits': ('bleu',), 'toits': ('nuit',)}
YBAS_TOIT = -640.0                # la cour, vue du toit de la tour (le toit est à y = 0)
YBAS_TOITS = -300.0               # la cour, vue des toits de l'école

# ------------------------------------------------------------------ polices
_FONTS = {}


def _font(px, w='Bold'):
    from PIL import ImageFont
    key = (px, w)
    f = _FONTS.get(key)
    if f is None:
        fp = os.path.join(paths.FONTS, f'Montserrat-{w}.ttf')
        if not os.path.exists(fp): fp = os.path.join(paths.FONTS, 'Montserrat-ExtraBold.ttf')
        f = _FONTS[key] = ImageFont.truetype(fp, px)
    return f


def _txt(c, txt, x, y, size, col, a=1.0, w='Bold', align='c'):
    """texte sur une carte : (x, y) monde = centre (align 'c') ou bord gauche-milieu (align 'g') ; size = hauteur des capitales"""
    from PIL import Image, ImageDraw
    px = max(6, int(size * c.k * 1.38))
    font = _font(px, w)
    bb = font.getbbox(txt)
    tw, th = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    im = Image.new('L', (tw, th), 0)
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), txt, fill=255, font=font)
    m = np.asarray(im, F32) / 255.0
    cx, cy = c.T(x, y)
    x0 = int(cx - tw / 2) if align == 'c' else int(cx) - 4
    c.comp((m, x0, int(cy - th / 2)), col, a, 'over', 0.0)
    return tw / c.k


def _rrect(cx, cy, w, h, r, n=6):
    """rectangle aux coins arrondis (points monde)"""
    pts = []
    for (qx, qy, a0) in ((cx + w / 2 - r, cy + h / 2 - r, 0), (cx - w / 2 + r, cy + h / 2 - r, 90),
                         (cx - w / 2 + r, cy - h / 2 + r, 180), (cx + w / 2 - r, cy - h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((qx + math.cos(a) * r, qy + math.sin(a) * r))
    return pts


# ------------------------------------------------------------------ lumières (palettes : clés de decor_ecole + les nôtres)
def _pal(base, **kw):
    p = dict(de.PAL[base]); p.update(kw); p['_tour_v'] = VERSION
    return p


PALS = {
    ('toit', 'nuit'): _pal('nuit',
        sky=['#140a30', '#21124c', '#321b66', '#4a267e', '#653494', '#8248a6', '#a262b4', '#c486c2', '#e2acd0'],
        band='#cf98dc', band_k=0.55, glow='#f4cbee', glow_k=0.40, glow_x=-600.0,
        cloud=('#1c1046', '#3e2672', '#a878c6', '#efc8f2'), cover=(0.60, 0.80), stars=0.9,
        moon=dict(x=1700.0, y=1650.0, r=190.0, col='#f2e0ff', halo='#b890ff'),
        face='#a294cc', face_top='#cdb9e6', haut='#e2ccff', rim='#ecd0ff', rim_k=0.75,
        haze='#5e4290', haze_k=0.50, paper='#eee6e2', card='#b48c6a', card2='#88664a', flute='#604634',
        roof='#3c2e6e', roof2='#291f52', fascia='#a2405c', fascia2='#742c46', win_lit='#ffc874', win_dark='#2a1e52',
        lit_frac=0.45, tree=('#1a1238', '#2c2252', '#463a6e', '#6a5a8c'), trunk='#2c2238',
        gravel=('#6c6086', '#7a6e92', '#887ca0', '#968aac'), sol_far='#4c3c7a', pencil='#1a1232', shadow='#3a2c64',
        lamp='#ffe2a8', pools=0.9, bokeh=1.3,
        tile='#c4b4d8', dial='#fff6e4', dial_glow='#ffe0a0', dial_k=0.55, ink='#221a46', hole_glow='#ffa850'),
    ('toit', 'or'): _pal('crepuscule',
        sky=['#2c1450', '#4a2264', '#7a3a74', '#ae5a6e', '#dc8a5e', '#f2b050', '#ffd062', '#ffe48c', '#fff4c4'],
        band='#ffd062', band_k=0.9, glow='#fff2b4', glow_k=1.0, glow_x=0.0,
        cloud=('#3a1c5a', '#8a4a74', '#ffb060', '#fff0b0'), cover=(0.56, 0.76), stars=0.15, moon=None,
        face='#e8c08a', face_top='#ffe2a0', haut='#ffe6a8', rim='#ffdc6a', rim_k=1.0,
        haze='#e0a070', haze_k=0.45, paper='#f6ead2', card='#d09a5e', card2='#a87446', roof='#6a4486', roof2='#4a3068',
        fascia='#c4583c', fascia2='#963c34', win_lit='#ffd27e', win_dark='#4a3060', lit_frac=0.5,
        tree=('#3a2848', '#5a4060', '#8a6a6a', '#c09a72'), gravel=('#b49a8a', '#c2a896', '#cfb6a0', '#dcc4aa'),
        sol_far='#d09a86', pencil='#2c1a2c', shadow='#7a5070', lamp=None, pools=0.0, bokeh=1.2,
        tile='#e8c89a', dial='#fff4d6', dial_glow='#ffd060', dial_k=0.75, ink='#3a1a20', hole_glow='#ffc060'),
    ('toit', 'aube'): _pal('aube',
        sky=['#5a5aa8', '#7a6cb8', '#a882c2', '#d49cc2', '#f2b4b6', '#ffc8a8', '#ffd8a0', '#ffe8b8', '#fff6dc'],
        band='#ffd4a0', band_k=0.75, glow='#fff4d0', glow_k=1.0, glow_x=1100.0,
        cloud=('#8a84c0', '#d8b8d8', '#ffc8a8', '#fff2e0'), cover=(0.56, 0.74), stars=0.0, moon=None,
        face='#ecd2dc', face_top='#fff0e4', haut='#fff0dc', rim='#ffdcb0', rim_k=0.7,
        haze='#e8c8d8', haze_k=0.45, tile='#e6d6e0', dial='#fffaf0', dial_glow='#ffe8c0', dial_k=0.35, ink='#2c2448',
        hole_glow='#ffc890'),
    ('escalier', 'lampe'): _pal('crepuscule',
        face='#ffcf98', face_top='#ffe2b4', haut='#ffd8a0', rim='#ffc070', rim_k=0.6, haze='#5a3a3a', haze_k=0.0,
        paper='#efe0c8', card='#c8955c', card2='#9c6c40', flute='#6e4a2c', pencil='#2a1a18', shadow='#4a2c28',
        lamp='#ffd890', bokeh=1.0, win_dark='#2a1e52', wall='#d8b48a', night='#4a2e7a'),
    ('puits', 'bleu'): _pal('aube',
        face='#eef4ff', face_top='#ffffff', haut='#ffffff', rim='#ffffff', rim_k=0.5, haze='#dce8ff', haze_k=0.35,
        haze_d=900.0, paper='#fbfcff', pencil='#26345e', shadow='#7a8cc0', wall_lo='#c6d6f6', wall_hi='#f8fbff',
        accent='#4a6ee0', text='#1c2848', soft='#5a6a92', danger='#d8443e', ok='#3ba55d'),
}
PALS[('toits', 'nuit')] = _pal('nuit')

# la cour en ruines : lumière ajoutée à decor_ecole (enveloppe : une entrée de plus dans son dictionnaire de palettes)
PAL_VIOLET = _pal('crepuscule',
    sky=['#2c1a52', '#3e2468', '#553280', '#6e4294', '#8a56a4', '#a46eb2', '#bc8cc0', '#d0aacc', '#e4cad8'],
    band='#d8aad2', band_k=0.5, glow='#f2d2ec', glow_k=0.45, glow_x=0.0,
    cloud=('#2a1a4c', '#4c3470', '#9a7ab0', '#dcc4e2'), cover=(0.56, 0.76), stars=0.25, moon=None,
    face='#9e94b2', face_top='#c4bace', haut='#d8cce4', rim='#e6d0f2', rim_k=0.55,
    haze='#7c6896', haze_k=0.55, paper='#ddd8d6', ruled='#8c98c0', margin='#b0787a', card='#a28e7e', card2='#7e6e62',
    flute='#5c5048', roof='#4e4668', roof2='#3a3452', fascia='#8a5c66', fascia2='#664450', slab='#9a94a6',
    win_lit='#c8b494', win_dark='#2e2846', lit_frac=0.04, glass='#8a90b0',
    tree=('#2a2640', '#3c3858', '#585470', '#7a7690'), trunk='#3a3240',
    gravel=('#8a8494', '#98929e', '#a6a0aa', '#b4aeb6'), sol='#ffffff', sol_far='#6c5c88',
    chalk='#e8e2ea', pencil='#221c30', shadow='#4a4062', shadow_k=0.22, shade_dir=(0.0, 1.0),
    lamp=None, pools=0.0, bokeh=0.7, interior='#a08070',
    fissures=True, fis_col='#ff3e5e', fis_glow='#ff6a86', fis_core='#fff2f4')


def _install_ecole():
    """ajouts à decor_ecole (sans toucher au fichier) : lumière « violet », vue « ruines », peintres, ciel fissuré"""
    de.PAL.setdefault('violet', PAL_VIOLET)
    for k in list(PALS):           # palettes du toit pour les marques au sol (fissures, cratères) de decor_ecole
        de.PAL.setdefault(_dkey(k), PALS[k])
    if 'ruines' not in de.SCENES:
        de.SCENES['ruines'] = scene_ruines
        de.FLOOR_VUE['ruines'] = 'ruines'
        de.WALLS['ruines'] = de.WALLS['cour']; de.WALL_RECT['ruines'] = de.WALL_RECT['cour']
        og_sky = de.PAINTERS['ciel']
        de.PAINTERS['ciel'] = lambda p, s: _cracked(og_sky(p, s), p, s) if p.get('fissures') else og_sky(p, s)
        de.PAINTERS['ecole_ruine'] = lambda p, s: _damage(de.paint_school(p, s + 30), p, s + 500, n=9)
        de.PAINTERS['centre_ruine'] = lambda p, s: _damage(de.paint_centre(p, s + 10), p, s + 510, n=4)
        for i in range(3):
            de.PAINTERS[f'gravats_{i}'] = (lambda i: (lambda p, s: paint_gravats(p, s + 600 + i, i)))(i)
        og_floor = de.paint_floor_layout

        def floor(p, seed, vue='cour'):
            if vue != 'ruines': return og_floor(p, seed, vue)
            return _floor_ruines(og_floor(p, seed, 'cour'), p, seed)
        de.paint_floor_layout = floor


def _dkey(k):
    return f'_tour_{k[0]}_{k[1]}'


# ------------------------------------------------------------------ cour en ruines (peintres)
def _crack_paths(rr, x, y, ang, L, depth, out, spread=0.55, seg=6):
    pts = [(x, y)]
    a = ang
    for s in range(seg):
        a += (rr.random() - 0.5) * spread
        x += math.cos(a) * L / seg; y += math.sin(a) * L / seg
        pts.append((x, y))
        if depth > 0 and rr.random() < 0.38:
            _crack_paths(rr, x, y, a + (1 if rr.random() < 0.5 else -1) * (0.5 + 0.6 * rr.random()), L * 0.45, depth - 1, out, spread, 4)
    out.append((pts, depth))


def _cracked(c, p, seed):
    """ciel fissuré : réseau de fissures lumineuses (cœur clair, liseré rouge, halo) sur le ciel violet (jamais un aplat rouge)"""
    rr = rng(seed + 901)
    paths_ = []
    for (ox, oy, n) in ((-900.0, 3300.0, 7), (2600.0, 2500.0, 5), (-3600.0, 2100.0, 4), (300.0, 4300.0, 4)):
        for i in range(n):
            _crack_paths(rr, ox, oy, 2 * math.pi * i / n + rr.random() * 0.7, 1500 + 1700 * rr.random(), 2, paths_)
    halo = np.zeros((c.h, c.w), np.uint8); red = np.zeros_like(halo); core = np.zeros_like(halo)
    for pts, dpt in paths_:
        tp = np.round(c.TP(pts) * 16).astype(np.int32)
        wd = 1.0 + dpt * 0.8
        cv2.polylines(halo, [tp], False, 255, int(9 * wd), cv2.LINE_AA, 4)
        cv2.polylines(red, [tp], False, 255, max(1, int(2.2 * wd)), cv2.LINE_AA, 4)
        cv2.polylines(core, [tp], False, 255, max(1, int(0.9 * wd)), cv2.LINE_AA, 4)
    hl = cv2.GaussianBlur(halo.astype(F32) / 255.0, (0, 0), 7.0)
    rd = cv2.GaussianBlur(red.astype(F32) / 255.0, (0, 0), 0.8)
    co = cv2.GaussianBlur(core.astype(F32) / 255.0, (0, 0), 0.5)
    c.P = c.P + C(p['fis_glow'])[None, None, :] * (hl * 0.45)[..., None]
    c.P = c.P * (1 - rd[..., None]) + C(p['fis_col'])[None, None, :] * rd[..., None]
    c.P = c.P * (1 - co[..., None]) + C(p['fis_core'])[None, None, :] * co[..., None]
    c.P = np.clip(c.P, 0, 255)
    return c


def _damage(c, p, seed, n=8):
    """bâtiment abîmé : trous déchirés (carton visible), toits entamés, fissures au crayon, traces de brûlé"""
    rr = rng(seed)
    pc = C(p['pencil'])
    for i in range(n):
        x = c.x0 + (c.x1 - c.x0) * (0.06 + 0.88 * rr.random())
        y = 40 + rr.random() * 150
        r = 18 + 30 * rr.random()
        pts = [(x + math.cos(a) * r * (0.7 + 0.5 * rr.random()), y + math.sin(a) * r * (0.6 + 0.5 * rr.random())) for a in np.linspace(0, 6.28, 13)[:-1]]
        m = c.mask_poly(c.TP(pts))
        c.comp(m, lit(p, p['card2'], 'face') * 0.45, 1.0, 'atop', 0.08)
        inner = [(x + (px - x) * 0.6, y + (py - y) * 0.6 - 3) for (px, py) in pts]
        c.comp(c.mask_poly(c.TP(inner)), C(p['win_dark']) * 0.6, 1.0, 'atop', 0.05)
        c.pencil(pts, pc, 1.6, 0.8, closed=True, seed=seed + i, wob=0.8)
        for j in range(4):
            a = rr.random() * 6.28
            L = r * (1.0 + rr.random())
            c.pencil([(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8), (x + math.cos(a + 0.2) * (r + L), y + math.sin(a + 0.2) * (r + L))], pc, 1.3, 0.6, seed=seed + 40 + i * 5 + j, wob=0.6)
        if i % 3 == 0:       # entaille dans le toit
            c.comp(c.mask_poly(c.TP([(x - r, 400), (x + r * 1.2, 400), (x + r * 0.3, y + 90 + rr.random() * 40)])), np.zeros(3, F32), 1.0, 'erase')
        if i % 2 == 0:       # suie
            m2 = c.mask_poly(c.TP([(x - r * 1.4, y + r * 0.2), (x + r * 1.4, y + r * 0.2), (x + r * 0.5, y + r * 3.0), (x - r * 0.6, y + r * 2.6)]))
            c.comp((cv2.GaussianBlur(np.pad(m2[0], 8), (0, 0), 5.0), m2[1] - 8, m2[2] - 8), C('#241c2c'), 0.35, 'atop')
    return c


def paint_gravats(p, seed, i):
    """tas de gravats : blocs de carton cassés, feuilles déchirées, planches fendues"""
    c = Card(-80, 80, -2, 56, 3.0, lw=1.3, la=1.1)
    rr = rng(seed)
    pc = C(p['pencil'])
    hump = lambda x: 44 * max(0.0, 1 - (x / 72.0) ** 2) ** 0.8
    base = [(x, hump(x) * (0.8 + 0.2 * math.sin(x * 0.2 + i))) for x in np.linspace(-78, 78, 24)] + [(78, 0), (-78, 0)]
    mk = c.poly(base, lit(p, p['card2'], 'face') * 0.62, grain=0.12)
    c.shadow(mk, pc, 0.3, dx=0, dy=-1, blur=2.0, mode='under')
    for j in range(34):
        x = (rr.random() - 0.5) * 140
        y = rr.random() * hump(x) * 0.95
        w, h = 6 + 16 * rr.random(), 4 + 10 * rr.random()
        a = rr.random() * 3.14
        ca, sa = math.cos(a), math.sin(a)
        pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy) for (dx, dy) in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
        kind = rr.random()
        col = lit(p, p['paper'], 'face') * (0.85 + 0.15 * rr.random()) if kind < 0.35 else (lit(p, p['card'], 'face') * (0.8 + 0.25 * rr.random()) if kind < 0.8 else lit(p, p['fascia'], 'face') * 0.9)
        m = c.poly(pts, col, grain=0.08)
        c.shadow(m, pc, 0.25, dx=0.8, dy=-0.8, blur=1.0, mode='atop')
        c.pencil(pts, pc, 1.0, 0.6, closed=True, seed=seed + j, wob=0.3)
    for j in range(3):      # planches fendues qui dépassent
        x = (rr.random() - 0.5) * 90; a = rr.random() * 1.2 - 0.6
        L = 40 + 30 * rr.random()
        pts = [(x, 6), (x + math.sin(a) * L, 6 + math.cos(a) * L * 0.8), (x + math.sin(a) * L + 5, 6 + math.cos(a) * L * 0.8 - 2), (x + 5, 4)]
        c.poly(pts, lit(p, p['card'], 'face') * 1.05, grain=0.1)
        c.pencil(pts, pc, 1.1, 0.7, closed=True, seed=seed + 80 + j, wob=0.3)
    c.vgrad(0, 30, 0.75, 1.0)
    c.rim(p['rim'], p['rim_k'] * 0.6, w=1.5)
    return c


def _floor_ruines(lay, p, seed):
    """sol de la cour en ruines : la carte de la cour + fissures, brûlures, plaques de gravier labouré"""
    L = de.LAY
    c = Card(L['u0'], L['u1'], L['v0'], L['v1'], L['k'])
    c.P = lay[..., :3].astype(F32); c.A = lay[..., 3].astype(F32) / 255.0
    rr = rng(seed + 31)
    pc = C(p['pencil'])
    for (u, v, r) in ((-200, 80, 160), (520, 260, 200), (-700, 300, 140), (1100, 60, 180), (150, 520, 220), (-1300, 120, 150)):
        m = c.mask_ellipse(*c.T(u, v), r * c.k, r * 0.6 * c.k)
        c.comp((cv2.GaussianBlur(m[0], (0, 0), r * c.k * 0.3), m[1], m[2]), C('#3a3044'), 0.30, 'atop')
        for j in range(8):
            a = rr.random() * 6.28
            pts = [(u, v)]
            for s in range(5):
                a += (rr.random() - 0.5) * 0.8
                pts.append((pts[-1][0] + math.cos(a) * r * 0.3, pts[-1][1] + math.sin(a) * r * 0.25))
            c.pencil(pts, pc, 1.2, 0.55, seed=seed + j + int(u), wob=0.3)
    return c.pm8()


def scene_ruines():
    cards = []
    for cd in de.scene_cour():
        cd = dict(cd)
        if cd['t'] in ('ecole', 'centre'): cd['t'] += '_ruine'
        cards.append(cd)
    for j, (x, d, s) in enumerate(((-560, 60, 1.0), (330, 30, 0.8), (880, 150, 1.2), (-140, 250, 0.9), (640, 420, 1.3),
                                   (-930, 380, 1.1), (1350, 90, 1.0), (-1500, 200, 1.2), (60, 640, 1.4))):
        cards.append(dict(t=f'gravats_{j % 3}', k='front', x0=x - 80 * s, x1=x + 80 * s, y0=-2 * s, y1=56 * s, d=d))
    for (x, v, ang) in ((40, -100, 30), (300, 120, -60), (-420, -20, 80), (760, -60, 10), (-60, 330, -30), (980, 300, 45)):
        cards.append(dict(t='boule_sol', k='sol', x=x, v=v, ang=ang, s=1.0))
    return cards


# ------------------------------------------------------------------ peintres communs
def _blocks(c, p, x0, x1, y0, y1, seed, bw=40.0, bh=22.0, base=None, a_line=0.4, var=0.09):
    """appareil de blocs de carton (mur ou dalle), joints au crayon"""
    pc = C(p['pencil'])
    base = lit(p, p['paper'], 'face') if base is None else base
    r = rng(seed)
    yb, row = y0, 0
    while yb < y1 - 0.5:
        hh = min(bh, y1 - yb)
        off = 0 if row % 2 == 0 else bw / 2
        x = x0 - off
        while x < x1:
            xa, xb = max(x0, x), min(x1, x + bw)
            if xb - xa > 1:
                c.rect(xa + 0.6, yb + 0.6, xb - 0.6, yb + hh - 0.6, base * (1 - var / 2 + var * r.random()), mode='atop', grain=0.07)
            x += bw
        c.pencil([(x0, yb + hh), (x1, yb + hh)], pc, 1.0, a_line, seed=seed + row, wob=0.3, over=0, step=14)
        x = x0 - off + bw
        while x < x1:
            c.pencil([(x, yb), (x, yb + hh)], pc, 1.0, a_line * 0.9, seed=seed + row * 31 + int(x), wob=0.2, over=0)
            x += bw
        yb += hh; row += 1


def _hills(p, seed, x0, x1, ylo, ytops, d, k=0.25):
    """collines de papier au loin (plusieurs épaisseurs), petites maisons aux fenêtres allumées sur la plus proche"""
    c = Card(x0, x1, ylo, max(ytops) + 60, k, lw=3.0, la=1.3)
    pc = C(p['pencil'])
    rr = rng(seed)
    n = len(ytops)
    for li, yt in enumerate(ytops):
        xs = np.linspace(x0, x1, 90)
        ph = rr.random() * 6.28
        ys = yt + 60 * np.sin(xs / 900.0 + ph) + 35 * np.sin(xs / 370.0 + ph * 2) + 18 * np.sin(xs / 150.0 + ph * 3)
        pts = list(zip(xs, ys)) + [(x1, ylo), (x0, ylo)]
        f = (li + 1) / n
        col = lit(p, p['tree'][min(3, li + 1)], 'face', 0.4) * (0.75 + 0.15 * f)
        col = col * (1 - 0.55 * (1 - f)) + C(p['haze']) * 0.55 * (1 - f)
        mk = c.poly(pts, col, grain=0.06)
        c.pencil(list(zip(xs, ys)), pc, 1.2, 0.35 + 0.3 * f, seed=seed + li, wob=0.4, over=0)
        if li == n - 1:
            for j in range(70):
                x = x0 + (x1 - x0) * rr.random()
                yy = float(np.interp(x, xs, ys)) - 8 - rr.random() * 40
                w, h = 18 + 18 * rr.random(), 14 + 10 * rr.random()
                c.rect(x, yy, x + w, yy + h, lit(p, p['paper'], 'face') * 0.7, mode='atop', grain=0.05)
                c.poly([(x - 3, yy + h), (x + w + 3, yy + h), (x + w / 2, yy + h + 10)], lit(p, p['roof'], 'face', 0.5), mode='atop', grain=0.05)
                if rr.random() < max(0.15, p['lit_frac']):
                    c.rect(x + w * 0.3, yy + h * 0.35, x + w * 0.55, yy + h * 0.7, C(p['win_lit']), mode='atop', grain=0)
        c.rim(p['rim'], p['rim_k'] * 0.5 * f, w=8.0)
    c.haze(p['haze'], min(0.75, de.haze_amt(p, d) * 1.1))
    return c


def _cour_vue_haut(p, seed, u0, u1, v0, v1, k, ecole=None):
    """la cour vue d'en haut (plan horizontal, carte u = x, v = profondeur) : gravier, terrain à la craie, toit du préau,
    cimes des arbres, bancs, flaques de lumière des projecteurs (nuit) — la cour de decor_ecole vue de la tour"""
    c = Card(u0, u1, v0, v1, k, lw=2.2, la=1.2)
    h, w = c.h, c.w
    g = [C(x) for x in p['gravel']]
    t = 0.6 * nfbm(w, h, seed, octaves=5, base=12, persistence=0.55) + 0.4 * nfbm(w, h, seed + 1, octaves=3, base=50)
    t = 0.2 + 0.6 * smoothstep(0.05, 0.95, t)
    col = np.zeros((h, w, 3), F32)
    for ch in range(3): col[..., ch] = np.interp(t, [0.0, 0.35, 0.7, 1.0], [g[0][ch], g[1][ch], g[2][ch], g[3][ch]])
    c.P = col; c.A[:] = 1.0
    pc = C(p['pencil']); ch_ = C(p['chalk'])
    eu0, eu1, ev0, ev1 = ecole or (u0, u1, v0, v1)
    rr = rng(seed + 3)
    if ecole:      # hors de l'école : prés et quartier de maisons de papier vus d'en haut
        us = c.x0 + (np.arange(w, dtype=F32) + 0.5) / c.k
        vs = c.y1 - (np.arange(h, dtype=F32) + 0.5) / c.k
        out = 1 - (smoothstep(eu0 - 60, eu0, us)[None, :] * smoothstep(eu1 + 60, eu1, us)[None, :] * smoothstep(ev1 + 60, ev1, vs)[:, None])
        tr = C(p['tree'][1]) * 0.6 + C(p['tree'][2]) * 0.4
        c.P = c.P * (1 - out[..., None]) + (tr * (0.8 + 0.35 * nfbm(w, h, seed + 8, octaves=4, base=20))[..., None]) * out[..., None]
        for j in range(int((u1 - u0) * (v1 - v0) / 60000)):
            hx, hv = u0 + rr.random() * (u1 - u0), v0 + rr.random() * (v1 - v0)
            if eu0 - 80 < hx < eu1 + 80 and hv < ev1 + 80: continue
            hw, hd = 90 + 90 * rr.random(), 70 + 60 * rr.random()
            rc = p['fascia'] if rr.random() < 0.4 else (p['paper'] if rr.random() < 0.5 else p['roof'])
            m = c.rect(hx, hv, hx + hw, hv + hd, lit(p, rc, 'face_top', 0.6) * (0.85 + 0.25 * rr.random()), grain=0.05)
            c.shadow(m, C(p['shadow']), 0.5, dx=8, dy=-8, blur=5, mode='under')
            c.pencil([(hx + hw / 2, hv), (hx + hw / 2, hv + hd)], pc, 1.0, 0.4, seed=seed + j, wob=0.2, over=0)
            if p.get('pools') and rr.random() < 0.3:
                c.ellipse(hx + hw / 2, hv - 6, 8, 5, C(p['win_lit']), a=0.8, grain=0)
        c.pencil([(eu0, ev0), (eu0, ev1), (eu1, ev1), (eu1, ev0)], lit(p, p['paper'], 'face_top'), 3.0, 0.7, seed=seed + 2, wob=0.4, over=0)
    cu, cv = 0.5 * (eu0 + eu1), ev0 + 0.45 * (ev1 - ev0)
    # terrain à la craie
    fw, fh = min(900.0, (eu1 - eu0) * 0.22), min(560.0, (ev1 - ev0) * 0.2)
    for (a, b) in (((cu - fw, cv - fh), (cu + fw, cv - fh)), ((cu + fw, cv - fh), (cu + fw, cv + fh)), ((cu + fw, cv + fh), (cu - fw, cv + fh)),
                   ((cu - fw, cv + fh), (cu - fw, cv - fh)), ((cu, cv - fh), (cu, cv + fh))):
        c.pencil([a, b], ch_, 2.2, 0.8, seed=seed + int(a[0]), wob=0.6, over=0)
    c.pencil([(cu + math.cos(a) * fh * 0.35, cv + math.sin(a) * fh * 0.35) for a in np.linspace(0, 6.3, 30)], ch_, 2.0, 0.75, seed=seed + 7, wob=0.5, over=0)
    # toit du préau (papier plié rouge) et sa dalle
    px0, px1, pv0, pv1 = cu - fw * 2.0, cu - fw * 1.25, cv - fh * 0.6, cv + fh * 0.9
    c.rect(px0 - 20, pv0 - 30, px1 + 20, pv1 + 20, lit(p, p['slab'], 'face_top') * 0.9, grain=0.05)
    m = c.rect(px0, pv0, px1, pv1, lit(p, p['fascia'], 'face_top', 0.6), grain=0.06)
    c.shadow(m, C(p['shadow']), 0.45, dx=14, dy=-14, blur=10, mode='under')
    for x in np.arange(px0, px1, 26):
        c.pencil([(x, pv0), (x, pv1)], pc, 1.0, 0.3, seed=seed + int(x), wob=0.2, over=0)
    c.pencil([(px0, pv0), (px1, pv0), (px1, pv1), (px0, pv1)], pc, 1.6, 0.7, closed=True, seed=seed + 9)
    # bancs, marelle
    for j in range(8):
        bx, bv = cu + (rr.random() - 0.5) * fw * 3.2, cv + (1 if j % 2 else -1) * fh * (1.25 + 0.2 * rr.random())
        m = c.rect(bx - 40, bv - 6, bx + 40, bv + 6, lit(p, p['card'], 'face_top'), grain=0.06)
        c.shadow(m, C(p['shadow']), 0.4, dx=4, dy=-4, blur=3, mode='under')
    # cimes des arbres (vues de dessus : ronds en trois papiers) avec ombre
    tr = [C(x) for x in p['tree']]
    for j in range(26):
        side = -1 if j % 2 else 1
        tx = cu + side * (fw * 1.5 + rr.random() * (eu1 - eu0) * 0.3)
        tv = ev0 + (ev1 - ev0) * (0.12 + 0.8 * rr.random())
        if abs(tx - cu) < fw * 1.3 and abs(tv - cv) < fh * 1.3: continue
        r = 70 + 60 * rr.random()
        m = c.ellipse(tx, tv, r, r, tr[1], grain=0.05)
        c.shadow(m, C(p['shadow']), 0.5, dx=r * 0.25, dy=-r * 0.25, blur=r * 0.15, mode='under')
        c.ellipse(tx - r * 0.12, tv + r * 0.12, r * 0.72, r * 0.72, tr[2], grain=0.05)
        c.ellipse(tx - r * 0.22, tv + r * 0.22, r * 0.38, r * 0.38, tr[3], grain=0.05)
        c.pencil([(tx + math.cos(a) * r, tv + math.sin(a) * r) for a in np.linspace(0, 6.3, 24)], pc, 1.4, 0.55, seed=seed + 100 + j, wob=0.8, over=0)
    # flaques de lumière (projecteurs, nuit)
    if p.get('pools'):
        for (lu, lv) in ((cu - fw, cv - fh * 1.1), (cu + fw, cv - fh * 1.1), (cu - fw, cv + fh * 1.1), (cu + fw, cv + fh * 1.1)):
            m = c.mask_ellipse(*c.T(lu, lv), fw * 0.7 * k, fh * 0.9 * k)
            c.comp((cv2.GaussianBlur(m[0], (0, 0), fw * 0.25 * k), m[1], m[2]), C(p['lamp'] or '#ffe0a0') * 0.35, p['pools'], 'add')
    c.P *= (1.0 + 0.04 * de.grain_roi(0, 0, w, h))[..., None]
    return c


# ------------------------------------------------------------------ D7 : le toit de la tour
TOIT = dict(x0=-340.0, x1=340.0, d0=-180.0, d1=300.0, cv=78.0, R=172.0, hp=18.0)
TRAPPE = (252.0, -96.0)                          # trappe dans le toit (x, profondeur) : Hanane en surgit
TROU = [(-268, -40), (-250, -96), (-196, -132), (-120, -118), (-60, -138), (8, -104), (52, -60), (96, -48), (104, 4),
        (70, 52), (92, 96), (30, 130), (-46, 112), (-110, 140), (-170, 108), (-232, 92), (-262, 40)]


def paint_toit_sol(p, seed, trou=False):
    T = TOIT
    c = Card(T['x0'], T['x1'], T['d0'], T['d1'], 2.0, lw=1.0, la=1.0)
    pc = C(p['pencil'])
    tile = lit(p, p['tile'], 'face_top', 0.5)
    c.rect(T['x0'], T['d0'], T['x1'], T['d1'], tile, grain=0.05)
    _blocks(c, p, T['x0'], T['x1'], T['d0'], T['d1'], seed, bw=44, bh=44, base=tile, a_line=0.32, var=0.12)
    cx, cv, R = 0.0, T['cv'], T['R']
    # ombre douce au pied du rebord
    us = c.x0 + (np.arange(c.w, dtype=F32) + 0.5) / c.k
    vs = c.y1 - (np.arange(c.h, dtype=F32) + 0.5) / c.k
    e = np.minimum(np.minimum(us[None, :] - T['x0'], T['x1'] - us[None, :]), np.minimum(vs[:, None] - T['d0'], T['d1'] - vs[:, None]))
    c.P *= (0.72 + 0.28 * smoothstep(0, 40, e))[..., None]
    # le cadran : anneau rouge, papier qui luit (lumière en dessous), graduations, chiffres romains, aiguilles
    ring = c.ellipse(cx, cv, R + 14, R + 14, lit(p, p['fascia'], 'face_top', 0.5), grain=0.05)
    c.shadow(ring, pc, 0.35, dx=-3, dy=-4, blur=4, mode='atop')
    c.ellipse(cx, cv, R + 4, R + 4, lit(p, p['fascia2'], 'face_top', 0.5), grain=0.05)
    dial = C(p['dial'])
    c.ellipse(cx, cv, R, R, dial, grain=0.03)
    dd = np.hypot(us[None, :] - cx, vs[:, None] - cv) / R
    glow = (1 - smoothstep(0.0, 1.0, dd)) * (dd < 1.0)
    c.P += (C(p['dial_glow']) * 0.30 * p['dial_k'])[None, None, :] * glow[..., None]
    c.P *= (1.0 - 0.10 * smoothstep(0.75, 1.0, dd) * (dd < 1.0))[..., None]
    for rr_ in (R * 0.98, R * 0.80, R * 0.30):
        c.pencil([(cx + math.cos(a) * rr_, cv + math.sin(a) * rr_) for a in np.linspace(0, 6.3, 80)], pc, 1.6, 0.55, seed=seed + int(rr_), wob=0.4, over=0)
    for i in range(60):
        a = i / 60 * 2 * math.pi
        l0 = R * (0.83 if i % 5 == 0 else 0.90)
        c.pencil([(cx + math.sin(a) * l0, cv + math.cos(a) * l0), (cx + math.sin(a) * R * 0.96, cv + math.cos(a) * R * 0.96)], pc,
                 3.4 if i % 5 == 0 else 1.6, 0.85 if i % 5 == 0 else 0.5, seed=seed + 100 + i, wob=0.1, over=0)
    ink = C(p['ink'])
    for i, s in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        a = i / 12 * 2 * math.pi
        _txt(c, s, cx + math.sin(a) * R * 0.68, cv + math.cos(a) * R * 0.68 - 2, 15 if len(s) < 4 else 12, ink, 0.9, 'ExtraBold')
    for (ang, ln, wd) in ((math.radians(6 * 10), 0.74, 7.0), (math.radians(-30 * 1.83), 0.50, 10.0)):     # 10 h 10 : aiguilles vers le fond
        tipx, tipv = cx + math.sin(ang) * R * ln, cv + math.cos(ang) * R * ln
        nx, nv = math.cos(ang) * wd / 2, -math.sin(ang) * wd / 2
        pts = [(cx - nx, cv - nv), (cx - math.sin(ang) * 16 - nx * 0.6, cv - math.cos(ang) * 16 - nv * 0.6),
               (cx - math.sin(ang) * 16 + nx * 0.6, cv - math.cos(ang) * 16 + nv * 0.6), (cx + nx, cv + nv), (tipx, tipv)]
        m = c.poly([(cx - nx, cv - nv), (cx + nx, cv + nv), (tipx + nx * 0.3, tipv + nv * 0.3), (tipx - nx * 0.3, tipv - nv * 0.3)], C('#1c1424'), grain=0.03)
        c.shadow(m, pc, 0.35, dx=2.5, dy=-2.5, blur=2.0, mode='under')
    c.ellipse(cx, cv, 9, 9, lit(p, '#d8a848', 'face_top'), grain=0.04)
    c.pencil([(cx + math.cos(a) * 9, cv + math.sin(a) * 9) for a in np.linspace(0, 6.3, 16)], pc, 1.2, 0.7, seed=seed + 7, wob=0.1, over=0)
    # trappe en bois (anneau), grilles d'évacuation, papiers
    tx, tv = TRAPPE
    m = c.rect(tx - 26, tv - 26, tx + 26, tv + 26, lit(p, p['card'], 'face_top', 0.6), grain=0.08)
    c.shadow(m, pc, 0.4, dx=-1.5, dy=-1.5, blur=1.5, mode='atop')
    for x in (tx - 13, tx, tx + 13):
        c.pencil([(x, tv - 26), (x, tv + 26)], pc, 1.2, 0.5, seed=seed + int(x), wob=0.2, over=0)
    c.pencil_rect(tx - 26, tv - 26, tx + 26, tv + 26, pc, 1.6, 0.8, seed=seed + 11)
    c.pencil([(tx + 8 + math.cos(a) * 6, tv + math.sin(a) * 6) for a in np.linspace(0, 6.3, 14)], C('#3a3040'), 2.2, 0.8, seed=seed + 12, wob=0.1, over=0)
    for (gx, gv) in ((-300, 200), (300, 200), (-300, -140)):
        c.rect(gx - 10, gv - 10, gx + 10, gv + 10, C(p['pencil']) * 1.6, a=0.6, grain=0)
        for j in range(4): c.pencil([(gx - 8, gv - 7 + j * 4.5), (gx + 8, gv - 7 + j * 4.5)], lit(p, p['tile'], 'face_top'), 1.0, 0.5, seed=seed + j, wob=0, over=0)
    rr = rng(seed + 5)
    for j in range(7):
        x, v = T['x0'] + 30 + rr.random() * 620, T['d0'] + 20 + rr.random() * 380
        if math.hypot(x, v - cv) < R + 30: continue
        a = rr.random() * 3.14; ca, sa = math.cos(a), math.sin(a)
        pts = [(x + ca * ex - sa * ev, v + sa * ex + ca * ev) for (ex, ev) in ((-6, -8), (6, -8), (6, 8), (-6, 8))]
        m = c.poly(pts, lit(p, p['paper'], 'face_top') * 0.98, grain=0.03)
        c.shadow(m, pc, 0.3, dx=1, dy=-1, blur=1.2, mode='under')
    if trou: _paint_trou(c, p, seed + 50)
    return c


def _paint_trou(c, p, seed):
    """la dalle arrachée : trou aux bords déchirés, tranche de carton, poutres, engrenages, lueur chaude d'en bas"""
    pc = C(p['pencil'])
    rr = rng(seed)
    m, x0, y0 = c.mask_poly(c.TP(TROU))
    c.comp((m, x0, y0), C('#120c16'), 1.0, 'over', 0.05)
    # lueur chaude au fond (la lampe de l'escalier)
    xs = c.x0 + (np.arange(m.shape[1]) + x0 + 0.5) / c.k
    vs = c.y1 - (np.arange(m.shape[0]) + y0 + 0.5) / c.k
    gl = np.exp(-(((xs[None, :] + 80) / 120.0) ** 2 + ((vs[:, None] - 0) / 90.0) ** 2))
    c.comp((m * gl, x0, y0), C(p['hole_glow']), 0.55, 'over', 0.0)
    # poutres de carton et engrenage
    for j, v in enumerate((-70, 0, 74)):
        bm = c.mask_poly(c.TP([(-290, v - 9), (120, v - 9), (120, v + 9), (-290, v + 9)]))
        c.comp((bm[0] * _crop(m, x0, y0, bm), bm[1], bm[2]), lit(p, p['card'], 'face_top', 0.5) * 0.85, 1.0, 'over', 0.1)
        c.comp((cv2.GaussianBlur(bm[0], (0, 0), 4.0) * _crop(m, x0, y0, bm), bm[1], bm[2] - int(12 * c.k)), np.zeros(3, F32), 0.6, 'over', 0.0)
        c.pencil([(-290, v - 9), (120, v - 9)], pc, 1.2, 0.6, seed=seed + 60 + j, wob=0.3, over=0)
    gx, gv, gr = -150.0, -30.0, 46.0
    teeth = []
    for i in range(32):
        a = i / 32 * 2 * math.pi
        r_ = gr if i % 2 == 0 else gr * 0.86
        teeth.append((gx + math.cos(a) * r_, gv + math.sin(a) * r_))
    gm = c.mask_poly(c.TP(teeth))
    c.comp((gm[0] * _crop(m, x0, y0, gm), gm[1], gm[2]), C('#c89a48') * 0.8, 1.0, 'over', 0.05)
    c.pencil(teeth, pc, 1.4, 0.7, closed=True, seed=seed + 3, wob=0.2)
    c.ellipse(gx, gv, gr * 0.35, gr * 0.35, C('#6a4a28'), grain=0.04)
    # tranche de la dalle (bord du fond visible d'en haut) : couches de carton
    band = [(x, v - 12) for (x, v) in TROU]
    for k_ in range(len(TROU)):
        (xa, va), (xb, vb) = TROU[k_], TROU[(k_ + 1) % len(TROU)]
        if va + vb < 40: continue           # seulement le bord du fond
        q = [(xa, va), (xb, vb), (xb, vb - 13), (xa, va - 13)]
        qm = c.mask_poly(c.TP(q))
        c.comp(qm, lit(p, p['card'], 'face', 0.6) * 0.9, 1.0, 'over', 0.1)
        for t_ in (4.0, 8.5):
            c.pencil([(xa, va - t_), (xb, vb - t_)], C(p['flute']), 1.0, 0.6, seed=seed + k_ + int(t_), wob=0.2, over=0)
    c.pencil(TROU, pc, 2.4, 0.9, closed=True, seed=seed + 9, wob=0.8)
    # fissures autour, éclats
    for j in range(16):
        x, v = TROU[j % len(TROU)]
        a = math.atan2(v - 0, x + 80) + (rr.random() - 0.5) * 0.8
        pts = [(x, v)]
        for s in range(4):
            a += (rr.random() - 0.5) * 0.6
            pts.append((pts[-1][0] + math.cos(a) * 14, pts[-1][1] + math.sin(a) * 14))
        c.pencil(pts, pc, 1.8, 0.75, seed=seed + 20 + j, wob=0.3)
    for j in range(22):
        x, v = TROU[rr.integers(0, len(TROU))]
        a = rr.random() * 6.28; dd = 12 + 40 * rr.random()
        x += math.cos(a) * dd; v += math.sin(a) * dd
        s = 3 + 5 * rr.random()
        pts = [(x - s, v - s * 0.6), (x + s, v - s * 0.4), (x + s * 0.3, v + s)]
        mm = c.poly(pts, lit(p, p['tile'], 'face_top', 0.5) * 0.95, grain=0.05)
        c.shadow(mm, pc, 0.4, dx=1, dy=-1, blur=1.0, mode='under')


def _crop(m, x0, y0, mk):
    """masque m (en x0, y0) recadré sur la boîte du masque mk"""
    mm, bx, by = mk
    out = np.zeros_like(mm)
    X0, Y0 = max(bx, x0), max(by, y0)
    X1, Y1 = min(bx + mm.shape[1], x0 + m.shape[1]), min(by + mm.shape[0], y0 + m.shape[0])
    if X1 > X0 and Y1 > Y0:
        out[Y0 - by:Y1 - by, X0 - bx:X1 - bx] = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    return out


def paint_parapet(p, seed, L=720.0, hp=18.0):
    c = Card(-L / 2, L / 2, -2, hp + 6, 2.5, lw=1.2, la=1.1)
    pc = C(p['pencil'])
    wall = lit(p, p['paper'], 'face') * 0.95
    c.rect(-L / 2, -2, L / 2, hp, wall, grain=0.05)
    _blocks(c, p, -L / 2, L / 2, -2, hp, seed, bw=34, bh=10, base=wall, a_line=0.35)
    m = c.rect(-L / 2, hp, L / 2, hp + 5, lit(p, p['paper'], 'face_top') * 1.02, grain=0.04)
    c.shadow(m, pc, 0.3, dx=0, dy=-2, blur=1.5, mode='atop')
    c.pencil([(-L / 2, hp), (L / 2, hp)], pc, 1.4, 0.7, seed=seed + 1, wob=0.3, over=0)
    c.pencil([(-L / 2, hp + 5), (L / 2, hp + 5)], pc, 1.4, 0.7, seed=seed + 2, wob=0.3, over=0)
    c.vgrad(-2, 10, 0.8, 1.0)
    c.rim(p['rim'], p['rim_k'], w=1.5, side=(0.0, 1.0))
    return c


def paint_facade_tour(p, seed, L):
    """le haut de la tour sous le bord avant du toit (on le voit quand la caméra plonge) : tranche de la dalle, corniche, blocs"""
    yb = YBAS_TOIT
    c = Card(-L / 2, L / 2, yb, 2, 0.8, lw=1.6, la=1.2)
    pc = C(p['pencil'])
    wall = lit(p, p['paper'], 'face') * 0.9
    c.rect(-L / 2, yb, L / 2, 2, wall, grain=0.05)
    _blocks(c, p, -L / 2, L / 2, yb, -14, seed, bw=40, bh=22, base=wall, a_line=0.35)
    c.rect(-L / 2 - 4, -14, L / 2 + 4, 2, lit(p, p['paper'], 'face_top') * 0.98, grain=0.04)
    c.pencil([(-L / 2, -14), (L / 2, -14)], pc, 1.4, 0.7, seed=seed + 1, wob=0.3, over=0)
    c.vgrad(yb, -20, 0.55, 1.0)
    return c


def paint_pinacle(p, seed):
    c = Card(-18, 18, -2, 74, 3.0, lw=1.2, la=1.1)
    pc = C(p['pencil'])
    m = c.rect(-13, -2, 13, 30, lit(p, p['paper'], 'face') * 0.95, grain=0.05)
    c.shadow(m, pc, 0.3, dx=-1.5, dy=-1, blur=2, mode='under')
    c.rect(-16, 28, 16, 34, lit(p, p['paper'], 'face_top'), grain=0.04)
    c.pencil_rect(-13, -2, 13, 30, pc, 1.2, 0.7, seed=seed)
    c.poly([(-15, 34), (0, 34), (0, 70)], lit(p, p['roof'], 'face_top', 0.6) * 1.12, grain=0.05)
    c.poly([(0, 34), (15, 34), (0, 70)], lit(p, p['roof2'], 'face', 0.6), grain=0.05)
    c.pencil([(-15, 34), (0, 70), (15, 34)], pc, 1.3, 0.8, seed=seed + 1)
    c.pencil([(0, 34), (0, 70)], pc, 1.0, 0.5, seed=seed + 2)
    c.rim(p['rim'], p['rim_k'], w=1.5, side=(0.0, 1.0))
    return c


def paint_mat(p, seed):
    """mât et girouette : avion de papier (rappel de la tour vue de la cour)"""
    c = Card(-40, 40, -2, 190, 2.5, lw=1.2, la=1.1)
    pc = C(p['pencil'])
    c.rect(-1.6, -2, 1.6, 160, C('#3a3040') * (0.6 + 0.4 * C(p['face']) / 255.0), grain=0)
    c.rect(-7, -2, 7, 6, lit(p, p['card'], 'face'), grain=0.05)
    for (lt, x, y) in (('N', 0, 150), ('S', 0, 128), ('E', 18, 139), ('O', -18, 139)):
        _txt(c, lt, x, y, 7, pc, 0.8, 'ExtraBold')
    c.pencil([(-18, 139), (18, 139)], pc, 1.4, 0.8, seed=seed, wob=0, over=0)
    plane = [(-30, 166), (32, 174), (-10, 182)]
    c.poly(plane, C('#fbf6ea') * (0.6 + 0.4 * C(p['face_top']) / 255.0), grain=0.03)
    c.poly([(-30, 166), (32, 174), (-6, 162)], C('#fbf6ea') * (0.5 + 0.35 * C(p['face']) / 255.0), grain=0.03)
    c.pencil(plane + [(-6, 162), (-30, 166)], pc, 1.1, 0.8, seed=seed + 1, wob=0.2)
    c.rim(p['rim'], p['rim_k'], w=1.0, side=(0.0, 1.0))
    return c


def scene_toit(spec):
    T = TOIT
    yb = YBAS_TOIT
    L = T['x1'] - T['x0'] + 20
    sk = de
    items = [
        dict(t='ciel', k='front', x0=sk.SKY_X0, x1=sk.SKY_X1, y0=sk.SKY_Y0 - 600, y1=sk.SKY_Y1 - 600, d=sk.SKY_D, sky=True),
        dict(t='collines', k='front', x0=-12000, x1=12000, y0=yb - 10, y1=960, d=7200.0),
        dict(t='cour_bas', k='plane', y=yb, u0=-7000, u1=7000, v0=300, v1=7000, kt=0.18, dsort=7000.0, fog=True),
        dict(t='ecole_loin', k='front', x0=-2600, x1=2600, y0=yb - 10, y1=yb + 330, d=3500.0),
        dict(t='arbres_loin', k='front', x0=-2700, x1=2700, y0=yb - 5, y1=yb + 320, d=2900.0),
        dict(t='toit_sol_trou' if 'dalle' in spec['opts'] else 'toit_sol', k='plane', y=0.0, u0=T['x0'], u1=T['x1'], v0=T['d0'], v1=T['d1'],
             kt=2.0, dsort=T['d1'] + 8, decal=True),
        dict(t='parapet', k='front', x0=-L / 2, x1=L / 2, y0=-2, y1=T['hp'] + 6, d=T['d1'] + 2),
        dict(t='parapet_cote', k='side', x=T['x0'] - 2, d0=T['d0'] - 8, d1=T['d1'] + 8, y0=-2, y1=T['hp'] + 6, face=1, dsort=T['d1'] - 30),
        dict(t='parapet_cote', k='side', x=T['x1'] + 2, d0=T['d0'] - 8, d1=T['d1'] + 8, y0=-2, y1=T['hp'] + 6, face=-1, dsort=T['d1'] - 30),
        dict(t='mat', k='front', x0=-330, x1=-250, y0=-2, y1=190, d=T['d1'] - 30),
        dict(t='facade_tour', k='front', x0=-L / 2, x1=L / 2, y0=yb, y1=1, d=T['d0']),      # bord avant : pas de rebord (il cacherait les pieds)
    ]
    for (x, d) in ((T['x0'], T['d1'] + 4), (T['x1'], T['d1'] + 4)):
        items.append(dict(t='pinacle', k='front', x0=x - 18, x1=x + 18, y0=-2, y1=74, d=d - 0.5))
    return items


# ------------------------------------------------------------------ D6 : l'escalier en colimaçon
ESC = dict(x0=-300.0, x1=300.0, d0=-240.0, d1=196.0, hmax=600.0)
MARCHES_A = [(-262.0 + i * 34.0, 14.0 * (i + 1)) for i in range(14)]           # (x gauche, hauteur du dessus), d 150..190
MARCHES_B = [(150.0 - i * 34.0, 14.0 * (15 + i)) for i in range(12)]           # (profondeur du bord du fond, hauteur), x 226..294


def paint_esc_mur(p, seed):
    E = ESC
    c = Card(E['x0'] - 20, E['x1'] + 20, -5, E['hmax'], 1.5, lw=1.4, la=1.15)
    pc = C(p['pencil'])
    wall = C(p['wall'])
    c.rect(c.x0, c.y0, c.x1, c.y1, wall, grain=0.05)
    _blocks(c, p, c.x0, c.x1, -5, E['hmax'], seed, bw=56, bh=30, base=wall, a_line=0.38, var=0.14)
    # lumière de la lampe (x -30, y 150) et cylindre : bords et haut dans l'ombre
    xs = c.x0 + (np.arange(c.w, dtype=F32) + 0.5) / c.k
    ys = c.y1 - (np.arange(c.h, dtype=F32) + 0.5) / c.k
    lamp = np.exp(-(((xs[None, :] + 30) / 260.0) ** 2 + ((ys[:, None] - 170) / 230.0) ** 2))
    cyl = 1 - 0.45 * (np.abs(xs[None, :]) / 320.0) ** 2
    top = 1 - 0.55 * smoothstep(260, 600, ys[:, None])
    c.P *= (0.42 + 0.75 * lamp)[..., None] * cyl[..., None] * top[..., None]
    # meurtrière sur la nuit violette
    m = c.poly([(156, 210), (176, 210), (176, 276), (166, 286), (156, 276)], C(p['night']), grain=0.03)
    c.ellipse(170, 262, 4, 4, C('#f0e0ff'), grain=0)
    c.pencil([(156, 210), (176, 210), (176, 276), (166, 286), (156, 276), (156, 210)], pc, 1.4, 0.8, seed=seed + 1)
    c.shadow(m, pc, 0.4, dx=2, dy=-2, blur=2, mode='atop')
    # affiche
    ax = 104
    m = c.rect(ax - 46, 34, ax + 46, 112, C('#f6eedc') * 0.92, grain=0.04)
    c.shadow(m, pc, 0.35, dx=-2, dy=-2, blur=2.5, mode='under')
    _txt(c, 'TOUR DE', ax, 98, 9, C('#2a1a18'), 0.95, 'ExtraBold')
    _txt(c, "L'HORLOGE", ax, 84, 9, C('#2a1a18'), 0.95, 'ExtraBold')
    _txt(c, 'Accès réservé', ax, 63, 6.5, C('#8a2a2a'), 0.95, 'Bold')
    _txt(c, 'au staff', ax, 52, 6.5, C('#8a2a2a'), 0.95, 'Bold')
    c.ellipse(ax, 108, 2.4, 2.4, C('#c83a3a'), grain=0)
    # engrenages du mécanisme
    for (gx, gy, gr, n) in ((-150, 400, 52, 28), (-82, 352, 30, 18), (-40, 430, 22, 14)):
        teeth = [(gx + math.cos(i / (2 * n) * 6.283) * (gr if i % 2 == 0 else gr * 0.84), gy + math.sin(i / (2 * n) * 6.283) * (gr if i % 2 == 0 else gr * 0.84)) for i in range(2 * n)]
        gm = c.poly(teeth, lit(p, '#c89a48', 'face') * 0.75, grain=0.05)
        c.shadow(gm, pc, 0.45, dx=3, dy=-3, blur=3, mode='under')
        c.ellipse(gx, gy, gr * 0.3, gr * 0.3, lit(p, '#6a4a28', 'face') * 0.7, grain=0.03)
        c.pencil(teeth, pc, 1.2, 0.7, closed=True, seed=seed + gx, wob=0.2)
    # le tour suivant de l'escalier, plus haut, dans la pénombre
    for i in range(12):
        x = 280 - i * 40; y = 470 + i * 12
        mm = c.poly([(x, y), (x - 40, y), (x - 40, y - 8), (x, y - 8)], lit(p, p['card'], 'face') * 0.5, grain=0.05)
        c.shadow(mm, pc, 0.4, dx=0, dy=-6, blur=4, mode='under')
    c.rim(p['rim'], 0.0, w=1.0)
    return c


def paint_esc_cote(p, seed):
    E = ESC
    c = Card(E['d0'], E['d1'], -5, E['hmax'], 1.0, lw=1.6, la=1.2)
    wall = C(p['wall']) * 0.62
    c.rect(c.x0, c.y0, c.x1, c.y1, wall, grain=0.05)
    _blocks(c, p, c.x0, c.x1, -5, E['hmax'], seed, bw=56, bh=30, base=wall, a_line=0.35, var=0.14)
    xs = c.x0 + (np.arange(c.w, dtype=F32) + 0.5) / c.k
    ys = c.y1 - (np.arange(c.h, dtype=F32) + 0.5) / c.k
    c.P *= (0.55 + 0.45 * smoothstep(-240, 196, xs[None, :]))[..., None] * (1 - 0.5 * smoothstep(250, 600, ys[:, None]))[..., None]
    return c


def paint_marche(p, seed, kind):
    pc = C(p['pencil'])
    if kind == 'face':
        c = Card(0, 34, 0, 9, 5.0, lw=1.0, la=1.0)
        c.rect(0, 0, 34, 9, lit(p, p['card'], 'face'), grain=0.08)
        c.rect(0, 2.5, 34, 6.5, lit(p, p['flute'], 'face') * 1.1, mode='atop', grain=0.1)
        for x in np.arange(1.2, 34, 2.4):
            c.pencil([(x, 2.7), (x, 6.3)], pc, 0.8, 0.35, seed=seed + int(x * 10), wob=0, over=0)
        c.pencil_rect(0, 0, 34, 9, pc, 1.2, 0.8, seed=seed)
    elif kind == 'dessus':
        c = Card(0, 34, 0, 40, 3.0, lw=1.0, la=1.0)
        m = c.rect(0, 0, 34, 40, lit(p, p['card'], 'face_top'), grain=0.08)
        c.rect(0, 0, 34, 5, lit(p, p['card2'], 'face_top'), grain=0.06)
        c.rect(14, 0, 22, 40, C('#e8d8b0') * (C(p['face_top']) / 255.0), a=0.55, grain=0.03)
        c.pencil_rect(0, 0, 34, 40, pc, 1.1, 0.7, seed=seed)
    else:
        c = Card(0, 34, 0, 40, 2.0, lw=1.0, la=1.0)
        c.rect(0, 0, 34, 40, lit(p, p['card2'], 'face') * 0.55, grain=0.08)
        c.pencil_rect(0, 0, 34, 40, pc, 1.1, 0.6, seed=seed)
    return c


def paint_rampe(p, seed):
    c = Card(-280, 240, -2, 260, 2.0, lw=1.2, la=1.1)
    pc = C(p['pencil'])
    rope = []
    for i, (x, y) in enumerate(MARCHES_A):
        if i % 2 == 0:
            c.rect(x + 15, y, x + 19, y + 34, lit(p, p['card2'], 'face'), grain=0.05)
            c.pencil([(x + 15, y), (x + 15, y + 34)], pc, 1.0, 0.6, seed=seed + i, wob=0.1, over=0)
        rope.append((x + 17, y + 32))
    c.pencil(rope, C('#8a5a30') * (C(p['face']) / 255.0), 4.0, 0.95, seed=seed + 50, wob=0.6, over=0)
    c.pencil([(x, y + 1.2) for (x, y) in rope], C('#e0b070') * (C(p['face']) / 255.0), 1.4, 0.7, seed=seed + 51, wob=0.6, over=0)
    return c


def paint_lampe(p, seed):
    c = Card(-60, 60, 100, 600, 3.0, lw=1.2, la=1.1)
    pc = C(p['pencil'])
    c.rect(-0.8, 196, 0.8, 600, C('#2a2020'), grain=0)
    shade = [(-16, 196), (16, 196), (30, 168), (-30, 168)]
    m = c.poly(shade, C('#f4e2c0') * 0.95, grain=0.04)
    c.pencil(shade, pc, 1.3, 0.8, closed=True, seed=seed)
    c.ellipse(0, 166, 30, 4, C('#fff4d8'), grain=0)
    c.ellipse(0, 162, 9, 9, C('#fff8e8'), grain=0)
    gl = np.zeros((c.h, c.w), F32)
    cx, cy = c.T(0, 158)
    cv2.circle(gl, (int(cx), int(cy)), int(14 * c.k), 1.0, -1)
    gl = cv2.GaussianBlur(gl, (0, 0), 22 * c.k / 3)
    c.P += (C(p['lamp']) * 0.9)[None, None, :] * gl[..., None]
    # cône de lumière sous l'abat-jour
    cone = c.mask_poly(c.TP([(-28, 168), (28, 168), (60, 100), (-60, 100)]))
    c.comp((cv2.GaussianBlur(cone[0], (0, 0), 10.0), cone[1], cone[2]), C(p['lamp']) * 0.18, 1.0, 'add')
    return c


def paint_caisses(p, seed):
    c = Card(-70, 70, -2, 86, 2.5, lw=1.3, la=1.1)
    pc = C(p['pencil'])
    for (x0, y0, w, h, lab) in ((-66, 0, 64, 46, 'FRAGILE'), (0, 0, 60, 40, 'DÉCOS'), (-44, 46, 52, 36, '')):
        m = c.rect(x0, y0, x0 + w, y0 + h, lit(p, p['card'], 'face') * 0.9, grain=0.08)
        c.shadow(m, pc, 0.35, dx=-2, dy=-1, blur=2, mode='under')
        c.rect(x0 + w * 0.42, y0, x0 + w * 0.58, y0 + h, C('#d8c090') * (C(p['face']) / 255.0), a=0.6, mode='atop', grain=0.03)
        if lab: _txt(c, lab, x0 + w / 2, y0 + h * 0.6, 6.5, C('#8a2a2a'), 0.85, 'ExtraBold')
        c.pencil_rect(x0, y0, x0 + w, y0 + h, pc, 1.3, 0.75, seed=seed + int(x0))
    return c


def paint_esc_sol(p, seed):
    E = ESC
    c = Card(E['x0'], E['x1'], E['d0'], E['d1'], 1.5, lw=1.0, la=1.0)
    pc = C(p['pencil'])
    rr = rng(seed)
    base = lit(p, p['card'], 'face_top', 0.7)
    c.rect(c.x0, c.y0, c.x1, c.y1, base, grain=0.06)
    v = E['d0']
    while v < E['d1']:
        tone = 0.86 + 0.18 * rr.random()
        c.rect(c.x0, v, c.x1, v + 28, base * tone, mode='atop', grain=0.08)
        c.pencil([(c.x0, v), (c.x1, v)], pc, 1.0, 0.45, seed=seed + int(v), wob=0.2, over=0)
        x = c.x0 + rr.random() * 120
        while x < c.x1:
            c.pencil([(x, v), (x, v + 28)], pc, 1.0, 0.35, seed=seed + int(x + v), wob=0.1, over=0)
            x += 120 + rr.random() * 80
        v += 28
    us = c.x0 + (np.arange(c.w, dtype=F32) + 0.5) / c.k
    vs = c.y1 - (np.arange(c.h, dtype=F32) + 0.5) / c.k
    pool = np.exp(-(((us[None, :] + 30) / 200.0) ** 2 + ((vs[:, None] - 40) / 150.0) ** 2))
    c.P *= (0.45 + 0.75 * pool)[..., None]
    return c


def scene_escalier(spec):
    E = ESC
    items = [
        dict(t='esc_mur', k='front', x0=E['x0'] - 20, x1=E['x1'] + 20, y0=-5, y1=E['hmax'], d=E['d1']),
        dict(t='esc_cote', k='side', x=E['x0'], d0=E['d0'], d1=E['d1'], y0=-5, y1=E['hmax'], face=1, dsort=E['d1'] - 1),
        dict(t='esc_cote', k='side', x=E['x1'], d0=E['d0'], d1=E['d1'], y0=-5, y1=E['hmax'], face=-1, dsort=E['d1'] - 1),
        dict(t='esc_sol', k='plane', y=0.0, u0=E['x0'], u1=E['x1'], v0=E['d0'], v1=E['d1'], kt=1.5, dsort=E['d1'] - 2, decal=True),
        dict(t='rampe', k='front', x0=-280, x1=240, y0=-2, y1=260, d=149.0),
        dict(t='lampe', k='front', x0=-90, x1=30, y0=100, y1=600, d=40.0),
        dict(t='caisses', k='front', x0=-300, x1=-160, y0=-2, y1=86, d=-90.0),
    ]
    for i, (x, y) in enumerate(MARCHES_A):
        items.append(dict(t='marche_dessus', k='top', x0=x, x1=x + 34, d0=150, d1=190, y=y, dsort=171 - i * 0.01))
        items.append(dict(t='marche_dessous', k='bottom', x0=x, x1=x + 34, d0=150, d1=190, y=y - 9, dsort=171 - i * 0.01))
        items.append(dict(t='marche_face', k='front', x0=x, x1=x + 34, y0=y - 9, y1=y, d=150.0 - i * 0.01))
    for i, (d, y) in enumerate(MARCHES_B):
        items.append(dict(t='marche_dessous', k='bottom', x0=226, x1=294, d0=d - 34, d1=d, y=y - 9, dsort=d - 17))
        items.append(dict(t='marche_dessus', k='top', x0=226, x1=294, d0=d - 34, d1=d, y=y, dsort=d - 17))
        items.append(dict(t='marche_face', k='front', x0=226, x1=294, y0=y - 9, y1=y, d=d - 34))
    return items


# ------------------------------------------------------------------ D6 : le puits des paramètres
PANNEAUX = [   # (titre, lignes, x, y bas, d) ; lignes : texte, ('t', texte, on) = interrupteur, ('r', texte, couleur) = rôle
    ("Vue d'ensemble", ['Nom du serveur : Le Grand Raid', 'Propriétaire : Metallix', 'Membres : 6'], -150, 110, 230),
    ('Rôles', [('r', 'Propriétaire', '#e8b830'), ('r', 'Fondateur', '#9a7ae8'), ('r', 'Staff', '#3a9ee8'), ('r', 'Membres', '#8a96a8')], 185, 280, 120),
    ('Salons', ['# règles', '# memes', '# annonces', '# général', '# bienvenue'], -200, 470, 70),
    ('Autorisations', [('t', 'Gérer le serveur', True), ('t', 'Bannir des membres', True), ('t', 'Expulser des membres', False)], 160, 690, 250),
    ('Membres', ['Evan · Ashura · Luna', 'Erzo · Hanane · Sasaki', 'Bannis : Ink, Darky'], -150, 860, 150),
    ('Invitations', ['Invitations désactivées', 'Liens expirés : 14'], 190, 1050, 60),
    ('Modération', ['Bannissements : 2', 'Expulsions : 13', 'Filtre : maximal'], -180, 1210, 260),
    ('Applications connectées', ['Nitro gratuit (Metallix)', 'Autorisé par : Sasaki', 'Accès : administrateur'], 150, 1380, 170),
    ("Journal d'audit", ['Metallix a supprimé #règles', 'Metallix a banni Ink', 'Metallix a banni Darky'], -170, 1560, 100),
]
FG_PANNEAUX = [('Emojis', ['128 emojis sur 150'], -330, 380, -150), ('Sécurité', ['Vérification : élevée'], 330, 1000, -160),
               ('Webhooks', ['Aucun webhook'], -320, 1520, -140)]
TS, BS, LH, HB = 18.0, 13.5, 34.0, 46.0          # taille du titre, du texte, interligne, bandeau (px monde)
INTEG = dict(x=0.0, y=1760.0, d=6.0, w=400.0, h=230.0)          # le panneau du bouton (plan des persos)
BOUTON = dict(x=0.0, y=INTEG['y'] + 46.0, d=INTEG['d'], w=250.0, h=44.0)   # centre du bouton « Retirer l'autorisation »


def _tw(txt, size, w='Bold'):
    """largeur (px monde) d'un texte de hauteur de capitales size"""
    f = _font(max(6, int(size * 4 * 1.38)), w)
    return (f.getbbox(txt)[2] - f.getbbox(txt)[0]) / 4.0


def _dims(title, lines, sc=1.0):
    """largeur et hauteur d'un panneau qui contient tout son texte (jamais de texte rogné)"""
    ws = [_tw(title, TS * sc, 'ExtraBold') + 40]
    for ln in lines:
        if isinstance(ln, tuple) and ln[0] == 't': ws.append(_tw(ln[1], BS * sc) + 40 + 70 * sc)
        elif isinstance(ln, tuple): ws.append(_tw(ln[1], BS * sc) + 60 * sc)
        else: ws.append(_tw(ln, BS * sc) + 40)
    return max(ws + [220.0 * sc]), (HB + 26 + LH * len(lines)) * sc


PUITS = dict(x0=-360.0, x1=360.0, d0=-260.0, d1=340.0, hmax=2400.0)


def paint_panneau(p, seed, title, lines, w, h, k=2.4, bouton=None, presse=False, sc=1.0):
    c = Card(-w / 2 - 12, w / 2 + 12, -12, h + 6, k, lw=1.0, la=1.0)
    pc = C(p['pencil'])
    body = _rrect(0, h / 2, w, h, 14)
    m = c.poly(body, C(p['paper']), grain=0.02)
    c.shadow(m, C(p['shadow']), 0.45, dx=5, dy=-6, blur=5, mode='under')
    hb = HB * sc
    hm = c.mask_poly(c.TP(_rrect(0, h - hb / 2, w, hb, 14)))
    c.comp(hm, C(p['accent']), 1.0, 'atop', 0.0)
    c.rect(-w / 2, h - hb, w / 2, h - hb + 12, C(p['accent']), mode='atop', grain=0)
    _txt(c, title, -w / 2 + 20, h - hb / 2, TS * sc, C('#ffffff'), 1.0, 'ExtraBold', align='g')
    ink, soft = C(p['text']), C(p['soft'])
    y = h - hb - 26 * sc
    for ln in lines:
        if isinstance(ln, tuple) and ln[0] == 't':
            _txt(c, ln[1], -w / 2 + 20, y, BS * sc, ink, 1.0, 'Bold', align='g')
            on = ln[2]
            px = w / 2 - 46 * sc
            c.poly(_rrect(px, y, 48 * sc, 24 * sc, 12 * sc), C(p['ok'] if on else '#a8b0c4'), grain=0)
            c.ellipse(px + (11 if on else -11) * sc, y, 9.5 * sc, 9.5 * sc, C('#ffffff'), grain=0)
        elif isinstance(ln, tuple) and ln[0] == 'r':
            c.ellipse(-w / 2 + 28, y, 8 * sc, 8 * sc, C(ln[2]), grain=0)
            _txt(c, ln[1], -w / 2 + 28 + 20 * sc, y, BS * sc, ink, 1.0, 'Bold', align='g')
        else:
            _txt(c, ln, -w / 2 + 20, y, BS * sc, ink if not str(ln).startswith('#') else soft, 1.0, 'Bold', align='g')
        y -= LH * sc
    if bouton:
        bx, by, bw, bh = bouton
        if presse: by -= 2
        bm = c.poly(_rrect(bx, by, bw, bh, 10), C(p['danger']) * (0.78 if presse else 1.0), grain=0)
        if not presse: c.shadow(bm, C('#7a1a18'), 0.6, dx=0, dy=-3.5, blur=0.6, mode='under')
        _txt(c, "Retirer l'autorisation", bx, by, 13.0, C('#ffffff'), 1.0, 'ExtraBold')
    c.pencil(body, pc, 1.2, 0.35, closed=True, seed=seed, wob=0.3)
    return c


def paint_puits_fond(p, seed):
    P_ = PUITS
    c = Card(P_['x0'] - 20, P_['x1'] + 20, -10, P_['hmax'] + 200, 0.6, lw=2.0, la=1.0)
    ys = c.y1 - (np.arange(c.h, dtype=F32) + 0.5) / c.k
    xs = c.x0 + (np.arange(c.w, dtype=F32) + 0.5) / c.k
    t = smoothstep(-200, P_['hmax'], ys)[:, None]
    lo, hi = C(p['wall_lo']), C(p['wall_hi'])
    c.P = (lo[None, None, :] * (1 - t[..., None]) + hi[None, None, :] * t[..., None]) * np.ones((1, c.w, 1), F32)
    c.P *= (1 - 0.12 * (np.abs(xs[None, :]) / 380.0) ** 2)[..., None]
    c.A[:] = 1.0
    pc = C(p['accent'])
    for y in np.arange(0, P_['hmax'] + 200, 60):
        c.pencil([(c.x0, y), (c.x1, y)], pc, 1.0, 0.12, seed=seed + int(y), wob=0.1, over=0, step=40)
    for x in np.arange(-360, 380, 60):
        c.pencil([(x, -10), (x, P_['hmax'] + 200)], pc, 1.0, 0.08, seed=seed + int(x) + 999, wob=0.1, over=0, step=40)
    for j, y in enumerate(range(300, int(P_['hmax']), 520)):
        _txt(c, 'PARAMÈTRES DU SERVEUR', 0, y, 34, pc, 0.07, 'Black')
    return c


def paint_puits_cote(p, seed):
    P_ = PUITS
    c = Card(P_['d0'], P_['d1'], -10, P_['hmax'] + 200, 0.5, lw=2.0, la=1.0)
    ys = c.y1 - (np.arange(c.h, dtype=F32) + 0.5) / c.k
    t = smoothstep(-200, P_['hmax'], ys)[:, None]
    lo, hi = C(p['wall_lo']) * 0.9, C(p['wall_hi']) * 0.97
    c.P = (lo[None, None, :] * (1 - t[..., None]) + hi[None, None, :] * t[..., None]) * np.ones((1, c.w, 1), F32)
    c.A[:] = 1.0
    for y in np.arange(0, P_['hmax'] + 200, 60):
        c.pencil([(c.x0, y), (c.x1, y)], C(p['accent']), 1.0, 0.08, seed=seed + int(y), wob=0.1, over=0, step=40)
    return c


def paint_puits_sol(p, seed):
    P_ = PUITS
    c = Card(P_['x0'], P_['x1'], P_['d0'], P_['d1'], 1.0, lw=1.0, la=1.0)
    c.rect(c.x0, c.y0, c.x1, c.y1, C(p['wall_lo']) * 0.95, grain=0.03)
    _blocks(c, p, c.x0, c.x1, c.y0, c.y1, seed, bw=60, bh=60, base=C(p['wall_lo']) * 0.95, a_line=0.2, var=0.06)
    return c


def scene_puits(spec):
    P_ = PUITS
    opts = spec['opts']
    ne = 0
    for o in opts:
        if o.startswith('e') and o[1:].isdigit(): ne = int(o[1:])
    items = [
        dict(t='puits_fond', k='front', x0=P_['x0'] - 20, x1=P_['x1'] + 20, y0=-10, y1=P_['hmax'] + 200, d=P_['d1']),
        dict(t='puits_cote', k='side', x=P_['x0'], d0=P_['d0'], d1=P_['d1'], y0=-10, y1=P_['hmax'] + 200, face=1, dsort=P_['d1'] - 1),
        dict(t='puits_cote', k='side', x=P_['x1'], d0=P_['d0'], d1=P_['d1'], y0=-10, y1=P_['hmax'] + 200, face=-1, dsort=P_['d1'] - 1),
        dict(t='puits_sol', k='plane', y=0.0, u0=P_['x0'], u1=P_['x1'], v0=P_['d0'], v1=P_['d1'], kt=1.0, dsort=P_['d1'] - 2, decal=True),
    ]
    for i, (ti, ln, x, y, d) in enumerate(PANNEAUX):
        w, h = _dims(ti, ln)
        items.append(dict(t=f'pan_{i}' + ('_fantome' if i < ne else ''), k='front', x0=x - w / 2 - 12, x1=x + w / 2 + 12, y0=y - 12, y1=y + h + 6, d=d))
    for i, (ti, ln, x, y, d) in enumerate(FG_PANNEAUX):
        w, h = _dims(ti, ln)
        items.append(dict(t=f'fg_{i}', k='front', x0=x - w / 2 - 12, x1=x + w / 2 + 12, y0=y - 12, y1=y + h + 6, d=d))
    I = INTEG
    items.append(dict(t='integ_presse' if 'presse' in opts else 'integ', k='front', x0=I['x'] - I['w'] / 2 - 12, x1=I['x'] + I['w'] / 2 + 12,
                      y0=I['y'] - 12, y1=I['y'] + I['h'] + 6, d=I['d']))
    return items


# ------------------------------------------------------------------ D2 angle « toits » (scène 13)
BATIMENTS = [(-980.0, -430.0), (-340.0, 170.0), (262.0, 840.0), (930.0, 1520.0), (1610.0, 2240.0)]   # terrasses (x0, x1), vides entre
TT = dict(d0=-50.0, d1=92.0, ybas=YBAS_TOITS)


def paint_tt_facade(p, seed, x0, x1):
    yb = TT['ybas']
    c = Card(x0, x1, yb - 4, 6, 1.2, lw=1.6, la=1.2)
    pc = C(p['pencil'])
    de._wall(c, p, x0, x1, yb, 0, seed, ruled=True)
    for f in range(3):
        y0 = yb + 40 + f * 85
        de._windows_row(c, p, x0 + 20, x1 - 20, y0, y0 + 50, 22, 20, seed + f, p['lit_frac'] * 1.2)
    c.rect(x0, -6, x1, 6, lit(p, p['paper'], 'face_top'), grain=0.04)
    c.pencil([(x0, -6), (x1, -6)], pc, 1.4, 0.7, seed=seed + 5, wob=0.3, over=0)
    c.pencil_rect(x0, yb, x1, 6, pc, 1.6, 0.75, seed=seed + 7)
    c.vgrad(yb, yb + 120, 0.55, 1.0)
    c.rim(p['rim'], p['rim_k'] * 0.6, w=2.0, side=(0.0, 1.0))
    return c


def paint_tt_cote(p, seed):
    yb = TT['ybas']
    c = Card(TT['d0'], TT['d1'], yb - 4, 6, 1.2, lw=1.6, la=1.2)
    c.rect(c.x0, c.y0, c.x1, c.y1, lit(p, p['paper'], 'face') * 0.62, grain=0.05)
    de._ruled(c, p, c.x0, c.x1, yb, 6, gap=9.0, margin=False, a=0.25)
    c.vgrad(yb, yb + 120, 0.5, 1.0)
    c.pencil_rect(c.x0, yb, c.x1, 6, C(p['pencil']), 1.4, 0.7, seed=seed)
    return c


def paint_tt_terrasse(p, seed):
    x0, x1 = BATIMENTS[0][0], BATIMENTS[-1][1]
    c = Card(x0, x1, TT['d0'], TT['d1'], 1.5, lw=1.0, la=1.0)
    pc = C(p['pencil'])
    g = [C(x) for x in p['gravel']]
    for i, (a, b) in enumerate(BATIMENTS):
        base = lit(p, p['slab'], 'face_top', 0.6) * 1.05
        m = c.rect(a, TT['d0'], b, TT['d1'], base, grain=0.08)
        _blocks(c, p, a, b, TT['d0'], TT['d1'], seed + i * 10, bw=48, bh=36, base=base, a_line=0.25, var=0.1)
        c.rect(a, TT['d0'], b, TT['d0'] + 4, lit(p, p['paper'], 'face_top'), grain=0.03)
        c.pencil([(a, TT['d0']), (b, TT['d0']), (b, TT['d1']), (a, TT['d1'])], pc, 1.6, 0.75, closed=True, seed=seed + i, wob=0.3)
        # lucarne / plaque d'égout de toit
        sx = a + (b - a) * (0.3 + 0.4 * ((i * 37) % 10) / 10)
        c.rect(sx - 18, 20, sx + 18, 52, C(p['glass']) * 0.7, grain=0.03)
        c.pencil_rect(sx - 18, 20, sx + 18, 52, pc, 1.2, 0.7, seed=seed + 40 + i)
        c.pencil([(sx, 20), (sx, 52)], pc, 1.0, 0.6, seed=seed + 50 + i, wob=0, over=0)
    us = c.x0 + (np.arange(c.w, dtype=F32) + 0.5) / c.k
    if p.get('pools'):
        for (lx, _) in de.POTEAUX[:3]:
            c.P += (C(p['lamp']) * 0.10)[None, None, :] * np.exp(-((us[None, :] - lx + 300) / 400.0) ** 2)[..., None] * c.A[..., None]
    return c


def paint_tt_toit(p, seed, x0, x1, i):
    """toit en accordéon derrière la terrasse + cheminée / réservoir / antenne"""
    c = Card(x0 - 10, x1 + 10, -2, 110, 1.2, lw=1.6, la=1.2)
    pc = C(p['pencil'])
    de._roof(c, p, x0 + 6, x1 - 6, 0, 46, 'croupe', seed=seed, inset=40)
    if i % 2 == 0:
        cx = x0 + (x1 - x0) * 0.72
        c.rect(cx, 20, cx + 22, 70, lit(p, p['card'], 'face'), grain=0.08)
        c.rect(cx - 3, 70, cx + 25, 76, lit(p, p['card2'], 'face'), grain=0.05)
        c.pencil_rect(cx, 20, cx + 22, 70, pc, 1.2, 0.7, seed=seed + 3)
    else:
        cx = x0 + (x1 - x0) * 0.25
        c.rect(cx - 2, 0, cx, 100, C('#2a2a3a'), grain=0)
        for j, y in enumerate((70, 84, 96)):
            c.pencil([(cx - 16 + j * 3, y), (cx + 14 - j * 3, y)], pc, 1.4, 0.8, seed=seed + j, wob=0, over=0)
        tx = x0 + (x1 - x0) * 0.68
        m = c.rect(tx - 26, 30, tx + 26, 74, lit(p, p['card'], 'face') * 0.9, grain=0.08)
        c.ellipse(tx, 74, 26, 6, lit(p, p['card'], 'face_top'), grain=0.05)
        for y in (40, 52, 64): c.pencil([(tx - 26, y), (tx + 26, y)], pc, 1.0, 0.5, seed=seed + y, wob=0.2, over=0)
        c.pencil_rect(tx - 26, 30, tx + 26, 74, pc, 1.2, 0.7, seed=seed + 9)
        for lx in (tx - 20, tx + 20): c.rect(lx - 1.5, 0, lx + 1.5, 30, C('#2a2a3a'), grain=0)
    c.rim(p['rim'], p['rim_k'], w=2.5, side=(0.0, 1.0))
    c.haze(p['haze'], de.haze_amt(p, 92) * 0.5)
    return c


def paint_tt_projecteurs(p, seed):
    yb = TT['ybas']
    c = Card(-1400, 2600, yb - 4, 160, 1.0, lw=1.8, la=1.2)
    pc = C(p['pencil'])
    for j, x in enumerate((-900, 560, 1900)):
        c.rect(x - 3, yb, x + 3, 120, C('#3a3a4a') * (0.5 + 0.5 * C(p['face']) / 255.0), grain=0.02)
        for k_ in range(6): c.pencil([(x - 5, yb + 30 + k_ * 60), (x + 5, yb + 60 + k_ * 60)], pc, 1.0, 0.5, seed=seed + j * 9 + k_, wob=0, over=0)
        m = c.rect(x - 26, 120, x + 26, 146, C('#3a3a4a'), grain=0.02)
        for i in range(4):
            for jj in range(2):
                c.ellipse(x - 18 + i * 12, 127 + jj * 12, 4.5, 4.5, C('#fff4d8'), grain=0)
        if p.get('lamp'):
            gl = np.zeros((c.h, c.w), F32)
            cx, cy = c.T(x, 133)
            cv2.circle(gl, (int(cx), int(cy)), int(30 * c.k), 1.0, -1)
            gl = cv2.GaussianBlur(gl, (0, 0), 30.0)
            c.P += (C(p['lamp']) * 0.8)[None, None, :] * gl[..., None]
            cone = c.mask_poly(c.TP([(x - 24, 122), (x + 24, 122), (x + 330, yb), (x - 330, yb)]))
            c.comp((cv2.GaussianBlur(cone[0], (0, 0), 16.0), cone[1], cone[2]), C(p['lamp']) * 0.10, 1.0, 'add')
    return c


def scene_toits(spec):
    yb = TT['ybas']
    sk = de
    items = [
        dict(t='ciel', k='front', x0=sk.SKY_X0, x1=sk.SKY_X1, y0=sk.SKY_Y0 - 260, y1=sk.SKY_Y1 - 260, d=sk.SKY_D, sky=True),
        dict(t='tt_sol_bas', k='plane', y=yb, u0=-2200, u1=3200, v0=-60, v1=3000, kt=0.35, dsort=2900.0, fog=True),
        dict(t='centre', k='front', x0=-420 + 650, x1=420 + 650, y0=yb - 10, y1=yb + 380, d=1500.0),
        dict(t='tour', k='front', x0=de.TOUR['x0'] - 40 + 650, x1=de.TOUR['x1'] + 40 + 650, y0=yb - 10, y1=yb + de.TOUR['toit'] + 70, d=1150.0),
        dict(t='ecole', k='front', x0=-2600, x1=2600, y0=yb - 10, y1=yb + 330, d=1700.0),
        dict(t='arbres_fond', k='front', x0=-2700, x1=2700, y0=yb - 5, y1=yb + 320, d=820.0),
        dict(t='tt_projecteurs', k='front', x0=-1400, x1=2600, y0=yb - 4, y1=160, d=420.0),
        dict(t='arbres_milieu', k='front', x0=-2700, x1=2700, y0=yb - 5, y1=yb + 320, d=300.0),
        dict(t='tt_terrasse', k='plane', y=0.0, u0=BATIMENTS[0][0], u1=BATIMENTS[-1][1], v0=TT['d0'], v1=TT['d1'], kt=1.5, dsort=TT['d1'] + 4, decal=True),
    ]
    for i, (a, b) in enumerate(BATIMENTS):
        items.append(dict(t=f'tt_toit_{i}', k='front', x0=a - 10, x1=b + 10, y0=-2, y1=110, d=TT['d1'] + 1))
        items.append(dict(t=f'tt_facade_{i}', k='front', x0=a, x1=b, y0=yb - 4, y1=6, d=TT['d0']))
        items.append(dict(t='tt_cote', k='side', x=b, d0=TT['d0'], d1=TT['d1'], y0=yb - 4, y1=6, face=1, dsort=TT['d1'] + 2))
        items.append(dict(t='tt_cote', k='side', x=a, d0=TT['d0'], d1=TT['d1'], y0=yb - 4, y1=6, face=-1, dsort=TT['d1'] + 2))
    return items


# ------------------------------------------------------------------ peintres par vue
def _painters(vue, spec_lum):
    if vue == 'toit':
        T = TOIT
        return {
            'ciel': lambda p, s: de.paint_sky(p, s),
            'collines': lambda p, s: _hills(p, s + 5, -12000, 12000, YBAS_TOIT - 10, [420, 650, 880], 7200.0, k=0.14),
            'cour_bas': lambda p, s: _cour_vue_haut(p, s + 10, -7000, 7000, 300, 7000, 0.18, ecole=(-2600, 2600, 300, 4300)),
            'ecole_loin': lambda p, s: de.paint_school(p, s + 30),
            'arbres_loin': lambda p, s: de.paint_trees(p, s + 40, de.ARBRES_FOND, 2900.0),
            'toit_sol': lambda p, s: paint_toit_sol(p, s + 50),
            'toit_sol_trou': lambda p, s: paint_toit_sol(p, s + 50, trou=True),
            'parapet': lambda p, s: paint_parapet(p, s + 60, T['x1'] - T['x0'] + 20, T['hp']),
            'parapet_cote': lambda p, s: _side_from_front(paint_parapet(p, s + 61, T['d1'] - T['d0'] + 16, T['hp']), T['d0'] - 8, T['d1'] + 8, 0.82),
            'pinacle': lambda p, s: paint_pinacle(p, s + 70),
            'facade_tour': lambda p, s: paint_facade_tour(p, s + 90, T['x1'] - T['x0'] + 20),
            'mat': lambda p, s: paint_mat(p, s + 80),
        }
    if vue == 'escalier':
        return {
            'esc_mur': lambda p, s: paint_esc_mur(p, s + 10), 'esc_cote': lambda p, s: paint_esc_cote(p, s + 20),
            'esc_sol': lambda p, s: paint_esc_sol(p, s + 30), 'rampe': lambda p, s: paint_rampe(p, s + 40),
            'lampe': lambda p, s: paint_lampe(p, s + 50), 'caisses': lambda p, s: paint_caisses(p, s + 60),
            'marche_face': lambda p, s: paint_marche(p, s + 70, 'face'), 'marche_dessus': lambda p, s: paint_marche(p, s + 71, 'dessus'),
            'marche_dessous': lambda p, s: paint_marche(p, s + 72, 'dessous'),
        }
    if vue == 'puits':
        d = {'puits_fond': lambda p, s: paint_puits_fond(p, s + 10), 'puits_cote': lambda p, s: paint_puits_cote(p, s + 20),
             'puits_sol': lambda p, s: paint_puits_sol(p, s + 30)}
        for i, (ti, ln, x, y, dd) in enumerate(PANNEAUX):
            w, h = _dims(ti, ln)
            d[f'pan_{i}'] = (lambda ti, ln, w, h, i: (lambda p, s: paint_panneau(p, s + 100 + i, ti, ln, w, h)))(ti, ln, w, h, i)
            d[f'pan_{i}_fantome'] = (lambda ti, ln, w, h, i: (lambda p, s: _fantome(paint_panneau(p, s + 100 + i, ti, ln, w, h))))(ti, ln, w, h, i)
        for i, (ti, ln, x, y, dd) in enumerate(FG_PANNEAUX):
            w, h = _dims(ti, ln)
            d[f'fg_{i}'] = (lambda ti, ln, w, h, i: (lambda p, s: _fantome(paint_panneau(p, s + 200 + i, ti, ln, w, h, k=1.2), 0.6)))(ti, ln, w, h, i)
        I, B = INTEG, BOUTON
        lines = ['Nitro gratuit (Metallix)', 'Autorisé par : Sasaki']
        bt = (B['x'] - I['x'], B['y'] - I['y'], B['w'], B['h'])
        d['integ'] = lambda p, s: paint_panneau(p, s + 300, 'Intégrations', lines, I['w'], I['h'], k=3.0, bouton=bt, sc=1.15)
        d['integ_presse'] = lambda p, s: paint_panneau(p, s + 300, 'Intégrations', lines, I['w'], I['h'], k=3.0, bouton=bt, presse=True, sc=1.15)
        return d
    if vue == 'toits':
        d = {'ciel': lambda p, s: de.paint_sky(p, s), 'centre': lambda p, s: de.paint_centre(p, s + 10),
             'tour': lambda p, s: de.paint_tower(p, s + 20), 'ecole': lambda p, s: de.paint_school(p, s + 30),
             'arbres_fond': lambda p, s: de.paint_trees(p, s + 40, de.ARBRES_FOND, 820.0),
             'arbres_milieu': lambda p, s: de.paint_trees(p, s + 50, de.ARBRES_MILIEU, 300.0),
             'tt_sol_bas': lambda p, s: _cour_vue_haut(p, s + 60, -2200, 3200, -60, 3000, 0.35, ecole=(-2200, 3200, -60, 2400)),
             'tt_projecteurs': lambda p, s: paint_tt_projecteurs(p, s + 70),
             'tt_terrasse': lambda p, s: paint_tt_terrasse(p, s + 80), 'tt_cote': lambda p, s: paint_tt_cote(p, s + 90)}
        for i, (a, b) in enumerate(BATIMENTS):
            d[f'tt_toit_{i}'] = (lambda a, b, i: (lambda p, s: paint_tt_toit(p, s + 100 + i * 7, a, b, i)))(a, b, i)
            d[f'tt_facade_{i}'] = (lambda a, b, i: (lambda p, s: paint_tt_facade(p, s + 200 + i * 7, a, b)))(a, b, i)
        return d
    raise ValueError(vue)


def _side_from_front(c, d0, d1, shade):
    """réutilise une carte de face comme tranche (colonnes = profondeur), un peu plus sombre"""
    c.P *= shade
    return c


def _fantome(c, a=0.18):
    """panneau effacé (18 % d'opacité) ; aussi les panneaux du premier plan (60 %)"""
    c.P *= a; c.A *= a
    return c


SCENES = {'toit': scene_toit, 'escalier': scene_escalier, 'puits': scene_puits, 'toits': scene_toits}


# ------------------------------------------------------------------ cache des textures
_TEX = {}


def textures(vue, lum):
    key = (vue, lum)
    t = _TEX.get(key)
    if t is not None: return t
    p = PALS[(vue, lum)]
    h = hashlib.md5(json.dumps([VERSION, de.VERSION, vue, p], sort_keys=True, default=str).encode()).hexdigest()[:10]
    path = os.path.join(CACHE, f'tour_{vue}_{lum}_{h}.npz')
    if os.path.exists(path):
        d = np.load(path)
        t = {k: d[k] for k in d.files}
        manque = [n for n in _painters(vue, lum) if n not in t]
        if manque:                     # peintre ajouté sans changer VERSION : on complète le cache
            for n in manque:
                r = _painters(vue, lum)[n](p, 7000)
                t[n] = r.pm8() if isinstance(r, Card) else r
            tmp = path[:-4] + f'.{os.getpid()}.tmp.npz'
            np.savez_compressed(tmp, **t); os.replace(tmp, path)
    else:
        seed = 7000
        t = {}
        for n, fn in _painters(vue, lum).items():
            r = fn(p, seed)
            t[n] = r.pm8() if isinstance(r, Card) else r
        os.makedirs(CACHE, exist_ok=True)
        tmp = path[:-4] + f'.{os.getpid()}.tmp.npz'
        np.savez_compressed(tmp, **t)
        os.replace(tmp, path)
    _TEX[key] = t
    return t


# ------------------------------------------------------------------ rendu
def parse(variant):
    parts = str(variant).split('.')
    vue = parts[1]
    lums = LUMIERES[vue]
    lum = parts[2] if len(parts) > 2 and parts[2] else lums[0]
    if lum not in lums: raise ValueError(f"décor tour « {vue} » : lumière inconnue « {lum} » (lumières : {', '.join(lums)})")
    opts = set(parts[3:])
    return dict(vue=vue, lum=lum, miroir=('miroir' in opts), opts=opts, compte=_compte(opts))


def _compte(opts):
    for o in opts:
        if o.startswith('c') and o[1:].isdigit(): return int(o[1:])
    return None


def _depth(it):
    if 'dsort' in it: return it['dsort']
    if 'd' in it: return it['d']
    return 0.5 * (it['d0'] + it['d1'])


def _band(dep):
    for i, (lo, hi) in enumerate(de.BANDES):
        if lo <= dep < hi: return i
    return len(de.BANDES) - 1


def _draw(buf, t, it, P, four=True):
    tex = t.get(it['t'])
    if tex is None: return
    if it['k'] == 'front': de._draw_front(buf, tex, it, P, four)
    else: de._draw_quad(buf, tex, it, P, four)


def _plane(P, tex, pl, pal, dof, blur_x, decs=()):
    """plan horizontal (sol, toit, cour en contrebas) : chaque ligne du tampon -> une profondeur ; mip par ligne,
    marques, brume, flou de profondeur par ligne. Renvoie (BGRA prémultiplié, ligne de départ) ou (None, 0)."""
    hh = P.hc - pl['y']
    if abs(hh) < 0.3: return None, 0
    Wb, Hb = P.Wb, P.Hb
    if hh > 0: r0, r1 = max(0, int(math.floor(P.yh)) + 1), Hb
    else: r0, r1 = 0, min(Hb, int(math.ceil(P.yh)) - 1)
    if r1 <= r0: return None, 0
    rows = np.arange(r0, r1, dtype=F32) + 0.5 - P.yh
    srow = np.maximum(rows / hh, 1e-4)
    v = P.Fq / srow - P.D
    ok = (v >= pl['v0'] - 2) & (v <= pl['v1'] + 2)
    if not ok.any(): return None, 0
    idx = np.nonzero(ok)[0]
    a, b = int(idx[0]), int(idx[-1]) + 1
    srow, v = srow[a:b], v[a:b]
    xs = np.arange(Wb, dtype=F32) + 0.5 - P.xc
    u = P.cx + xs[None, :] / srow[:, None]
    kt = pl['kt']
    tu = (u - pl['u0']) * kt
    tv = np.broadcast_to(((pl['v1'] - v) * kt)[:, None], u.shape)
    fp = kt / srow
    lvl = np.clip(np.floor(np.log2(np.maximum(fp, 1e-6) / 1.4)) + 1, 0, 6).astype(int)
    out = np.zeros((len(v), Wb, 4), np.uint8)
    for L in np.unique(lvl):
        rs = np.nonzero(lvl == L)[0]
        tx = de.mip(tex, pl['t'], int(L))
        f = tex.shape[1] / tx.shape[1]
        out[rs] = cv2.remap(tx, (tu[rs] / f - 0.5).astype(F32), (tv[rs] / f - 0.5).astype(F32), cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if decs:
        fl = out.astype(F32)
        pa = fl[..., 3:4] / 255.0
        for dc in decs:
            k = dc['k']
            if dc.get('lisible'):
                vis = float(smoothstep(0.10, 0.26, (P.hc - pl['y']) / (P.D + dc['lisible'])))
                if vis < 0.02: continue
            else: vis = 1.0
            du = ((u - dc['u0']) * k - 0.5).astype(F32)
            dv = np.broadcast_to(((dc['v1'] - v) * k - 0.5)[:, None], u.shape).astype(F32)
            im = cv2.remap(dc['img'], du, dv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(F32)
            al = im[..., 3:4] / 255.0 * pa * vis
            fl[..., :3] = fl[..., :3] * (1 - al) + im[..., :3] * pa * vis
        out = np.clip(fl, 0, 255).astype(np.uint8)
    if pl.get('fog'):
        dist = P.D + v
        hz = np.clip(pal['haze_k'] * 1.3 * (1 - np.exp(-dist / (pal['haze_d'] * 0.8))), 0, 0.92)[:, None, None]
        fl = out.astype(F32)
        fl[..., :3] = fl[..., :3] * (1 - hz) + C(pal['sol_far'])[None, None, :] * (fl[..., 3:4] / 255.0) * hz
        out = np.clip(fl, 0, 255).astype(np.uint8)
    sig = np.array([de.coc(P.vue, P.z, float(vv), dof) for vv in v[::6]], F32) * P.q
    sig = np.interp(np.arange(len(v)), np.arange(0, len(v), 6), sig).astype(F32)
    smax = float(sig.max()) if len(sig) else 0.0
    if smax > 0.6:
        s1 = min(smax, 2.5)
        o = out.astype(F32)
        b1 = de.soft_blur(out, s1).astype(F32)
        w1 = np.clip(sig / s1, 0, 1)[:, None, None]
        o = o * (1 - w1) + b1 * w1
        if smax > s1 + 0.5:
            b2 = de.soft_blur(out, smax).astype(F32)
            w2 = np.clip((sig - s1) / (smax - s1), 0, 1)[:, None, None]
            o = o * (1 - w2) + b2 * w2
        out = np.clip(o, 0, 255).astype(np.uint8)
    if blur_x * P.q > 3: out = cv2.blur(out, (int(blur_x * P.q) | 1, 1))
    return out, r0 + a


_CD = {}


def compte_tex(sec, pal, trou=False):
    """chiffres du compte à rebours écrits sur le cadran du toit (carte au sol, u = x, v = profondeur)"""
    key = (sec, id(pal), trou)
    t = _CD.get(key)
    if t is not None: return t
    T = TOIT
    R = T['R']
    c = Card(-R, R, T['cv'] - R, T['cv'] + R, 2.0)
    txt = f'{sec // 60:02d}:{sec % 60:02d}'
    ink = C(pal['ink'])
    disc = c.ellipse(0, T['cv'], R * 0.62, R * 0.36, C(pal['dial']), a=0.92, grain=0)
    _txt(c, txt, 0, T['cv'] - 2, 54, ink, 1.0, 'Black')
    if trou:
        m, x0, y0 = c.mask_poly(c.TP(TROU))
        c.comp((m, x0, y0), np.zeros(3, F32), 1.0, 'erase')
    t = dict(img=c.pm8(), u0=c.x0, v1=c.y1, k=c.k, lisible=T['cv'])
    if len(_CD) > 24: _CD.clear()
    _CD[key] = t
    return t


SOL_KINDS = ('crater', 'scorch', 'dirt', 'crack', 'sillon')


def render(cam, spec, decal=None, dof=None, blur_x=0.0):
    vue, lum = spec['vue'], spec['lum']
    if isinstance(decal, de._Decals): raw = decal.raw
    elif isinstance(decal, (tuple, list)): raw = tuple(decal)
    else: raw = ()
    sol_dec = tuple(d for d in raw if str(d[0]) in SOL_KINDS)
    cam = dict(cam)
    if spec.get('miroir'):
        cam['cx'] = -cam['cx']; cam['roll'] = -cam.get('roll', 0.0); cam['shx'] = -cam.get('shx', 0.0)
        sol_dec = tuple((k, -u - (r if k == 'sillon' else 0), v, r, s) for (k, u, v, r, s) in sol_dec)
    pal = PALS[(vue, lum)]
    decs = []
    if sol_dec:
        dt = de.floor_decal_tex(sol_dec, _dkey((vue, lum)))
        if dt: decs.append(dt)
    if spec.get('compte') is not None and vue == 'toit':
        decs.append(compte_tex(spec['compte'], pal, 'dalle' in spec['opts']))
    roll = cam.get('roll', 0.0)
    shx, shy = cam.get('shx', 0.0), cam.get('shy', 0.0)
    q = 0.5
    if abs(roll) > 0.01:
        cr, sr = abs(math.cos(math.radians(roll))), abs(math.sin(math.radians(roll)))
        Wf, Hf = int(W * cr + H * sr) + 8, int(W * sr + H * cr) + 8
        ox = oy = 0.0
    else:
        Wf, Hf = W, H
        ox, oy = shx, shy
    Wb, Hb = int(math.ceil(Wf * q)), int(math.ceil(Hf * q))
    P = de.Proj(cam, vue, q, Wb, Hb, ox * q, oy * q)
    t = textures(vue, lum)
    items = sorted(SCENES[vue](spec), key=lambda it: -_depth(it))
    buf = np.zeros((Hb, Wb, 3), np.uint8)
    buf[:] = C(pal['sky'][-1] if 'sky' in pal else '#000000').astype(np.uint8)
    near, fg = [], []
    state = dict(layer=None, band=None, deps=[])

    def flush():
        L = state['layer']
        if L is None: return
        dm = float(np.median(state['deps']))
        sig = de.coc(vue, P.z, min(dm, 6000.0), dof) * q
        if state['band'] == 0: sig = max(sig, 1.2)
        L = de.soft_blur(L, sig)
        sp = P.s(dm) / max(1e-6, P.s(0.0))
        if blur_x * q * sp > 2: L = cv2.blur(L, (int(blur_x * q * sp) | 1, 1))
        de._over(buf, L, 0, 0)
        state['layer'] = None; state['band'] = None; state['deps'] = []

    for it in items:
        dep = _depth(it)
        if it['k'] == 'plane':
            flush()
            img, y0 = _plane(P, t[it['t']], it, pal, dof, blur_x, decs if it.get('decal') else ())
            if img is not None: de._over(buf, img, 0, y0)
            continue
        if dep < -30 and abs(roll) <= 0.01: fg.append(it); continue
        bi = _band(dep)
        if bi == len(de.BANDES) - 1 and abs(roll) <= 0.01: near.append(it); continue
        if state['band'] != bi:
            flush()
            state['layer'] = np.zeros((Hb, Wb, 4), np.uint8); state['band'] = bi
        _draw(state['layer'], t, it, P)
        state['deps'].append(dep)
    flush()
    if abs(roll) > 0.01:
        c_, s_ = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        R = np.array([[c_, s_, 0], [-s_, c_, 0], [0, 0, 1.0]])
        M = np.array([[1, 0, W / 2 + shx], [0, 1, H / 2 + shy], [0, 0, 1.0]]) @ R @ np.array([[1 / q, 0, -Wb / (2 * q)], [0, 1 / q, -Hb / (2 * q)], [0, 0, 1.0]])
        out = cv2.warpAffine(buf, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    else:
        out = cv2.resize(buf, (W, H), interpolation=cv2.INTER_LINEAR)
        P2 = de.Proj(cam, vue, 1.0, W, H, ox, oy)
        if near:
            sig = de.coc(vue, P2.z, 40.0, dof)
            if sig < 1.0 and blur_x < 3:
                for it in near: _draw(out, t, it, P2, four=False)
            else:
                layer = np.zeros((H, W, 4), np.uint8)
                for it in near: _draw(layer, t, it, P2)
                layer = de.soft_blur(layer, sig)
                if blur_x > 3: layer = cv2.blur(layer, (int(blur_x) | 1, 1))
                de._over(out, layer, 0, 0)
        for it in sorted(fg, key=lambda it: -_depth(it)):          # premier plan du décor (rebord, marches au-dessus, caisses)
            layer = np.zeros((H, W, 4), np.uint8)
            _draw(layer, t, it, P2)
            sig = de.coc(vue, P2.z, _depth(it), dof)
            layer = de.soft_blur(layer, sig)
            if blur_x > 3: layer = cv2.blur(layer, (int(blur_x * 1.3) | 1, 1))
            de._over(out, layer, 0, 0)
    if spec.get('miroir'):
        out = cv2.flip(out, 1)
    return out


# ------------------------------------------------------------------ compte à rebours sur le cadran de la tour (vues cour / ruines)
_CT = {}


def _overlay_compte_tour(out, cam, spec):
    """dessine « MM:SS » sur le cadran de la tour de l'horloge au fond de la cour (vues cour, ruines), flou de profondeur compris"""
    sec = _compte(spec['opts'])
    if sec is None or spec['vue'] not in ('cour', 'ruines') or abs(cam.get('roll', 0.0)) > 0.01: return out
    T = de.TOUR
    cx = -cam['cx'] if spec.get('miroir') else cam['cx']
    cm = dict(cam); cm['cx'] = cx
    P = de.Proj(cm, spec['vue'], 1.0, W, H, cam.get('shx', 0.0) * (-1 if spec.get('miroir') else 1), cam.get('shy', 0.0))
    X, Y = P.pt(0.0, T['hor_y'], T['d'])
    r = T['hor_r'] * P.s(T['d'])
    if r < 6 or X < -r or X > W + r or Y < -r or Y > H + r: return out
    if spec.get('miroir'): X = W - X
    key = (sec, int(r * 4))
    spr = _CT.get(key)
    if spr is None:
        R = int(r * 1.15) + 4
        c = Card(-R, R, -R, R, 1.0)
        c.ellipse(0, 0, r * 0.97, r * 0.97, C('#fbf6ec'), grain=0)
        c.pencil([(math.cos(a) * r * 0.97, math.sin(a) * r * 0.97) for a in np.linspace(0, 6.3, 40)], C('#1c1424'), max(1.0, r * 0.04), 0.8, seed=3, wob=0.1, over=0)
        _txt(c, f'{sec // 60:02d}:{sec % 60:02d}', 0, -r * 0.02, r * 0.42, C('#1c1424'), 1.0, 'Black')
        gl = np.zeros((c.h, c.w), F32)
        cv2.circle(gl, (R, R), int(r), 1.0, -1)
        gl = cv2.GaussianBlur(gl, (0, 0), max(1.0, r * 0.25))
        c.P += C('#ffffff')[None, None, :] * (gl * 0.25)[..., None]
        spr = c.pm8()
        if len(_CT) > 32: _CT.clear()
        _CT[key] = spr
    sig = de.coc(spec['vue'], P.z, T['d'], None)
    img = de.soft_blur(spr, sig) if sig > 0.4 else spr
    h, w = img.shape[:2]
    de._over(out, img, int(round(X - w / 2)), int(round(Y - h / 2)))
    return out


# ------------------------------------------------------------------ API pour les scènes
def variante(vue='toit', lumiere=None, miroir=False, dalle=False, compte=None, efface=0, presse=False):
    if vue in LUMIERES: lumiere = lumiere or LUMIERES[vue][0]
    else: lumiere = lumiere or 'violet'
    v = f'ecole.{vue}.{lumiere}'
    if dalle: v += '.dalle'
    if compte is not None: v += f'.c{int(max(0, compte))}'
    if efface: v += f'.e{int(efface)}'
    if presse: v += '.presse'
    if miroir: v += '.miroir'
    return v


def bg(vue='toit', lumiere=None, miroir=False, dalle=False, compte=None, efface=0, presse=False, mix=None, **kw):
    """dict pour D.bg. compte=430 : le cadran affiche 07:10 (toit : au sol ; cour/ruines : sur la tour au fond).
    mix=('or', 0.4) : mélange avec une autre lumière de la même vue (fondu)."""
    d = dict(kind='world', variant=variante(vue, lumiere, miroir, dalle, compte, efface, presse), **kw)
    if mix: d['mix'] = (variante(vue, mix[0], miroir, dalle, compte, efface, presse), float(mix[1]))
    return d


def cam_puits(cam, y, cx=0.0, z=3.0, regard=0.5):
    """caméra dans le puits des paramètres : centrée sur la hauteur y, œil à la même hauteur (les panneaux défilent en
    parallaxe quand on monte). Montée : cam.to(n, 'io', cy=Y, hc_base=Y) (auto_hc reste coupé)."""
    cam.cut(cx=cx, cy=y, z=z, hc=y + (regard - 0.5) * 200, auto_hc=False)
    return cam


def cam_haute(cam, cx=0.0, z=2.2, hauteur=320.0, pieds=0.70):
    """caméra haute sur le toit (le cadran se lit, la cour apparaît derrière le rebord) : pieds = hauteur à l'écran (0..1)
    de la ligne des pieds (y = 0, d = 0)"""
    cam.cut(cx=cx, cy=(pieds * H - H / 2) / z, z=z, hc=hauteur, auto_hc=False)
    return cam


# ------------------------------------------------------------------ enregistrement (devant decor_ecole)
def install():
    from . import backdrop
    if getattr(backdrop, '_tour_installe', False): return
    _install_ecole()
    og, orb = backdrop.get, backdrop.render_bg

    def get(variant):
        if isinstance(variant, str) and variant.startswith('ecole.'):
            parts = variant.split('.')
            if len(parts) > 1 and parts[1] in SCENES:
                return {'_tour': parse(variant)}
        return og(variant)

    def render_bg(cam, bd, decal=None, dof=None, blur_x=0.0):
        if isinstance(bd, dict) and '_tour' in bd:
            return render(cam, bd['_tour'], decal=decal, dof=dof, blur_x=blur_x)
        out = orb(cam, bd, decal=decal, dof=dof, blur_x=blur_x)
        if isinstance(bd, dict) and '_ecole' in bd and _compte(bd['_ecole'].get('opts', ())) is not None:
            out = _overlay_compte_tour(out, cam, bd['_ecole'])
        return out

    backdrop.get, backdrop.render_bg = get, render_bg
    backdrop._tour_installe = True


install()
