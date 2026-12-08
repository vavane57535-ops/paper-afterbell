"""s02 « Un serveur qui se vide » (film 2, acte I) — battements #0 à #53.
Salle de réunion de l'école FPE, jour (décor r2 `reunion`, lumière int_jour). Evan entre en dérapant, percute une chaise de
bureau (accessoire dessiné : r_s02_chaise, chaise pivotante vue de profil), s'y assoit comme si de rien n'était (plan large,
UNE seule prise, petit panoramique) ; Chann à son poste (écran holographique), Ink range ses cartes, Ashura et sa main de
quinze cartes (r_s02_cartes) ; Itsu désactivé, tête baissée, voyant rouge qui clignote ; la chaise vide d'Erzo (insert du
décor, x = 60, d = 95), silence #17 (pendule) ; l'écran géant mural s'allume (r_s02_mur : « INTERFACE DISCORD », courbe,
Membres : 106 …) ; notification « Un membre a quitté le serveur. » + compteur 106 -> 105 ; plan de partenariats sur l'écran ;
#46 « PROJET A.R. » ouvert puis refermé (insert, interface s02_dossier) ; #51–53 Ashura tapote la tête d'Itsu, aucune réaction.

Musique : « Night of Friday » (A. Zhelanov, CC-BY) en DEUX extraits : de l'entrée d'Evan jusqu'avant « Et Erzo ? » (le
silence #17 et le compteur qui baisse se jouent sans musique : ambiance de la pièce seulement), puis du plan de partenariats
(#39) à la fin, calé pour que la fin naturelle du morceau tombe sur Itsu qui ne réagit pas.

  python3 -I scenes2/s02_serveur_qui_se_vide.py build | png [images…] | (rien) -> out/film2/s02.mp4
"""
import os, sys, math, glob
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, decor2, ui, paths, sprites
from engine import fx as _fx, fx2 as X2
from engine.gfx import line_mask_draw, fill_poly
from engine.director import ease
from engine.moves import sgn

NOM = 's02'
MUSIQUE = 'assets/music/libres/02_soiree_potes/night_of_friday.ogg'
MUS_LEN = 43.80
CREDIT_MUS = ("« Night of Friday » par Alexandr Zhelanov (https://soundcloud.com/alexandr-zhelanov) — CC-BY 3.0, OpenGameArt "
              "(https://opengameart.org/content/night-of-friday)")
sprites.CORE[('itsu', 'r57_0')] = (18.5, 23.0)          # voyant d'Itsu = emblème du torse (mesuré, comme s05)
sprites.CORE[('itsu', 'r57_1')] = (20.0, 17.5)

# ---- placement (sol y = 0 ; profondeur d > 0 = plus loin). Table x -200..200 à d 150..270 ; chaise vide du décor x 60, d 95
XC, XL, XK, XA = -480.0, -300.0, -225.0, -150.0          # Chann (à son poste), Luna, Ink, Ashura
X_CHAISE0 = 45.0                                         # chaise d'Evan avant le choc (centre de l'assise)
SIEGE_Y = 18.0                                           # hauteur de l'assise (dessus du coussin)
FESSES = 5.0                                             # assis (r5_8) : l'assise est à 5 unités DERRIÈRE l'ancre d'Evan
XI, DI = 560.0, 0.0                                     # Itsu, dans son coin
MAIN_A = (9.7, 19.9)                                     # main levée d'Ashura (pose neutre r0_0), mesurée sur la planche
MAIN_K = (5.0, 20.5)
HC_LARGE = 80.0                                          # caméra des plans larges : à mi-hauteur (moins de plafond)                                     # main levée d'Ink (hesite_main_levee r0_6)


def _hx(c): return ui.hexc(c)


# ================================================================================================ accessoires (effets r_)
@_fx.fx('r_s02_chaise')
def _chaise(dst, cam, age, dur, seed, p):
    """CHAISE DE BUREAU PIVOTANTE vue de profil (dessinée) : piétement étoile à roulettes, vérin, assise, dossier.
    p : x (centre de l'assise), y (sol), dos (côté du dossier : -1 gauche, +1 droite), rot (pivotement, rad : 0 = dossier
    de profil du côté `dos`, pi/2 = dossier vu de face, large), tilt (bascule, rad, autour de la roulette `piv`), alpha,
    part ('tout' | 'dossier' : seulement le dossier, couche 'over' quand Evan est assis de dos)."""
    al = float(p.get('alpha', 1.0))
    if al <= 0.02: return
    x0, y0 = float(p['x']), float(p.get('y', 0.0))
    dos, rot, tilt = float(p.get('dos', 1.0)), float(p.get('rot', 0.0)), float(p.get('tilt', 0.0))
    piv = float(p.get('piv', 0.0)); ct, st = math.cos(tilt), math.sin(tilt)
    part = p.get('part', 'tout')

    def P(pts):
        out = []
        for (u, v) in pts:
            u2 = piv + (u - piv) * ct - v * st; v2 = (u - piv) * st + v * ct
            out.append(cam.w2s(x0 + u2, y0 + v2))
        return np.array(out, np.float32)

    def R(u0, v0, u1, v1): return P([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    def E(cu, cv, ru, rv, n=18): return P([(cu + ru * math.cos(t), cv + rv * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])

    cr = math.cos(rot); sr = abs(math.sin(rot))
    bx = dos * 12.0 * cr; bw = 2.3 + 11.5 * sr
    dossier = [(bx - bw, 23.0), (bx + bw, 23.0), (bx + bw * 1.05, 44.0), (bx + bw * 0.8, 46.5), (bx - bw * 0.8, 46.5), (bx - bw * 1.05, 44.0)]
    if part == 'dossier':
        fill_poly(dst, P(dossier), _hx('#2a3038'), al)
        fill_poly(dst, P([(bx - bw * 0.8, 45.2), (bx + bw * 0.8, 45.2), (bx + bw * 0.8, 46.4), (bx - bw * 0.8, 46.4)]), _hx('#ffffff'), 0.10 * al)
        fill_poly(dst, P([(bx - bw, 23.0), (bx - bw * 0.55, 23.0), (bx - bw * 0.6, 44.0), (bx - bw * 1.02, 44.0)]), _hx('#000000'), 0.22 * al)
        return
    # ombre au sol (sans bascule)
    sh = np.array([cam.w2s(x0 + 15 * math.cos(t), 0.0 + 2.2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)], np.float32)
    fill_poly(dst, sh, (0, 0, 0), 0.30 * al, blur=2.0)
    # piétement : deux branches visibles + roulettes
    fill_poly(dst, R(-14.0, 1.8, 14.0, 3.6), _hx('#1a1c20'), al)
    for u in (-13.0, 0.0, 13.0):
        fill_poly(dst, E(u, 1.3, 1.7, 1.3), _hx('#0e0f12'), al)
    fill_poly(dst, R(-1.4, 3.4, 1.4, 15.2), _hx('#3c4048'), al)                       # vérin
    fill_poly(dst, R(-1.4, 3.4, -0.5, 15.2), _hx('#a0a6ae'), 0.5 * al)
    # bras du dossier puis dossier (derrière l'assise quand il est de profil)
    bras = [(dos * 9.0 * cr - 1.2, 16.0), (dos * 9.0 * cr + 1.2, 16.0), (bx + 1.2, 24.5), (bx - 1.2, 24.5)]
    fill_poly(dst, P(bras), _hx('#1a1c20'), al)
    fill_poly(dst, P(dossier), _hx('#2c323c'), al)
    fill_poly(dst, P([(bx - bw * 0.8, 45.2), (bx + bw * 0.8, 45.2), (bx + bw * 0.8, 46.4), (bx - bw * 0.8, 46.4)]), _hx('#ffffff'), 0.12 * al)
    # assise (coussin)
    fill_poly(dst, P([(-13.5, 15.0), (13.5, 15.0), (13.0, 19.4), (-13.0, 19.4)]), _hx('#2c323c'), al)
    fill_poly(dst, R(-13.0, 18.6, 13.0, 19.4), _hx('#ffffff'), 0.14 * al)
    fill_poly(dst, R(-13.5, 15.0, 13.5, 15.9), _hx('#000000'), 0.35 * al)


CARTES = ['#d8302c', '#f2c12e', '#2f9e4a', '#2a6fd8']


@_fx.fx('r_s02_cartes')
def _cartes(dst, cam, age, dur, seed, p):
    """CARTES À JOUER tenues en main. p : x, y (la main ; attach + off), face, n, mode 'eventail' (faces colorées en éventail
    au-dessus de la main) | 'paquet' (paquet de dos, qui se tasse : tasse = images), alpha."""
    al = float(p.get('alpha', 1.0))
    if al <= 0.02: return
    x, y, f = float(p['x']), float(p['y']), float(p.get('face', 1) or 1)
    n = int(p.get('n', 15)); cw, ch = 2.7, 4.0

    def quad(cx, cy, a, w, h):
        ux, uy = math.cos(a), math.sin(a)                     # axe long de la carte
        vx, vy = -uy, ux
        pts = [(cx + ux * h / 2 + vx * w / 2, cy + uy * h / 2 + vy * w / 2), (cx + ux * h / 2 - vx * w / 2, cy + uy * h / 2 - vy * w / 2),
               (cx - ux * h / 2 - vx * w / 2, cy - uy * h / 2 - vy * w / 2), (cx - ux * h / 2 + vx * w / 2, cy - uy * h / 2 + vy * w / 2)]
        return np.array([cam.w2s(px, py) for px, py in pts], np.float32)

    def ovale(cx, cy, a, rw, rh):
        ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
        pts = [(cx + ux * rh * math.cos(t) + vx * rw * math.sin(t), cy + uy * rh * math.cos(t) + vy * rw * math.sin(t))
               for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
        return np.array([cam.w2s(px, py) for px, py in pts], np.float32)

    lw = max(1.0, 0.12 * cam.z)
    if p.get('mode', 'eventail') == 'eventail':
        spread = math.radians(float(p.get('spread', 112.0)))
        base = math.radians(90.0 - 14.0 * f)
        for i in range(n):
            a = base + spread * (0.5 - i / max(1, n - 1)) * f
            cx, cy = x + math.cos(a) * 2.5, y + math.sin(a) * 2.5
            q = quad(cx, cy, a, cw, ch)
            fill_poly(dst, q, _hx('#f6f3ea'), al)
            fill_poly(dst, quad(cx, cy, a, cw * 0.74, ch * 0.80), _hx(CARTES[(i * 7 + 3) % 4]), al)
            fill_poly(dst, ovale(cx + math.cos(a) * 0.15, cy + math.sin(a) * 0.15, a + 0.5, 0.75, 1.15), _hx('#ffffff'), 0.85 * al)
            line_mask_draw(dst, [np.vstack([q, q[:1]])], (40, 40, 40), width=lw, alpha=0.55 * al, blur=0.0, additive=False)
    else:
        t0 = p.get('tasse0')
        tas = 1.0 if t0 is None else min(1.0, max(0.0, 1.0 - (float(age) - float(t0)) / max(1.0, float(p.get('tasse', 36)))))
        r = np.random.default_rng(seed)
        a0 = math.radians(90.0 - 16.0 * f)
        for i in range(n):
            j = (r.random(3) - 0.5) * np.array([1.6, 1.2, 0.5]) * tas
            cx, cy, a = x + j[0] + 0.05 * i * f, y + j[1] + 0.07 * i, a0 + j[2]
            q = quad(cx, cy, a, cw, ch)
            fill_poly(dst, q, _hx('#f6f3ea'), al)
            fill_poly(dst, quad(cx, cy, a, cw * 0.76, ch * 0.82), _hx('#1c1c20'), al)
            fill_poly(dst, ovale(cx, cy, a + 0.5, 0.8, 1.25), _hx('#c8282a'), al)
            line_mask_draw(dst, [np.vstack([q, q[:1]])], (40, 40, 40), width=lw, alpha=0.5 * al, blur=0.0, additive=False)


@_fx.fx('r_s02_ecran')
def _ecran(dst, cam, age, dur, seed, p):
    """ÉCRAN HOLOGRAPHIQUE du poste de Chann (comme s05) : panneau translucide, lignes de données qui défilent."""
    age = float(age); z = cam.z
    al = float(p.get('alpha', 1.0)) * (0.9 + 0.1 * math.sin(age * 1.7))
    if al <= 0.02: return
    x, y, w, h = float(p['x']), float(p['y']), float(p.get('w', 26.0)), float(p.get('h', 16.0))
    col = X2._c3(p.get('couleur', 'cyan')); c = tuple(float(v) for v in col)
    x0, y0 = cam.w2s(x - w / 2, y + h / 2); x1, y1 = cam.w2s(x + w / 2, y - h / 2)
    rect = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32)
    X2._sglow(dst, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.75, (y1 - y0) * 0.9, col, 0.20 * al, p=1.4)
    fill_poly(dst, rect, c, 0.16 * al, additive=True)
    line_mask_draw(dst, [np.vstack([rect, rect[:1]])], c, width=max(1.5, 0.32 * z), alpha=0.85 * al, blur=1.0)
    vit = float(p.get('defile', 1.0)); segs = []
    for i in range(7):
        v = (i / 7.0 + age * 0.012 * vit) % 1.0
        yy = y0 + (y1 - y0) * (0.12 + 0.76 * v)
        ln = 0.25 + 0.6 * ((i * 37 + int(age * 0.05 * vit + i)) % 7) / 7.0
        segs.append(np.array([(x0 + (x1 - x0) * 0.08, yy), (x0 + (x1 - x0) * (0.08 + 0.8 * ln), yy)], np.float32))
    line_mask_draw(dst, segs, c, width=max(1.0, 0.2 * z), alpha=0.75 * al, blur=0.0)


# ---- écran géant mural (décor : x -160..160, y 80..214, d = 397) : éteint, puis statistiques, puis partenariats
EX0, EX1, EY0, EY1 = -160.0, 160.0, 80.0, 214.0
COURBE = [0.93, 0.90, 0.92, 0.84, 0.80, 0.82, 0.71, 0.66, 0.62, 0.55, 0.49, 0.46, 0.37, 0.33, 0.27]


def _wtext(dst, cam, txt, u, v, taille, fill, font='monts', anchor='lm', alpha=1.0):
    """texte posé dans le monde (sur l'écran mural) : rendu à 48 px puis mis à l'échelle"""
    px = taille * cam.z
    if px < 5 or alpha <= 0.02: return
    sx, sy = cam.w2s(u, v)
    ui.put_text(dst, txt, sx, sy, font, 48, fill, anchor=anchor, alpha=alpha, scale=px / 48.0 * 1.25)


@_fx.fx('r_s02_mur')
def _mur(dst, cam, age, dur, seed, p):
    age = float(age)

    def R(u0, v0, u1, v1): return np.array([cam.w2s(u0, v0), cam.w2s(u1, v0), cam.w2s(u1, v1), cam.w2s(u0, v1)], np.float32)
    t_on = p.get('t_on')
    u = age - t_on if t_on is not None else -1.0
    if u < 0 or (u < 9 and int(u) in (0, 1, 4, 5)):            # éteint (et papillotement de l'allumage)
        fill_poly(dst, R(EX0, EY0, EX1, EY1), _hx('#07080b'), 1.0)
        fill_poly(dst, np.array([cam.w2s(-120, EY1), cam.w2s(-60, EY1), cam.w2s(10, EY0), cam.w2s(-50, EY0)], np.float32),
                  (255, 255, 255), 0.045)
        lx, ly = cam.w2s(150, 85)
        X2._sglow(dst, lx, ly, 0.9 * cam.z, 0.9 * cam.z, X2._c3('rouge'), 0.6, p=1.6)
        return
    if u < 9:                                                   # flash blanc-bleu de l'allumage
        fill_poly(dst, R(EX0, EY0, EX1, EY1), _hx('#cfe0ff'), 0.85)
        return
    k_part = min(1.0, max(0.0, (age - p['t_part']) / 10.0)) if p.get('t_part') is not None else 0.0
    fill_poly(dst, R(EX0, EY0, EX1, EY1), _hx('#101826'), 1.0)
    fill_poly(dst, R(EX0, EY0, EX1, (EY0 + EY1) / 2), _hx('#0a0f18'), 0.5)
    fill_poly(dst, R(EX0, 197, EX1, EY1), _hx('#5865f2'), 1.0)
    titre = 'SERVEURS POTENTIELS' if k_part >= 0.5 else 'INTERFACE DISCORD'
    ka = min(1.0, (u - 9) / 6.0)
    _wtext(dst, cam, titre, 0.0, 205.5, 8.5, '#ffffff', 'montbold', 'cm', ka)
    if k_part < 1.0:                                            # ---------- statistiques
        a = 1.0 - k_part
        gx0, gx1, gy0, gy1 = -150.0, 6.0, 90.0, 188.0
        fill_poly(dst, R(gx0, gy0, gx1, gy1), _hx('#0c121c'), a)
        grid = [np.array([cam.w2s(gx0, gy0 + (gy1 - gy0) * q / 4), cam.w2s(gx1, gy0 + (gy1 - gy0) * q / 4)], np.float32) for q in range(1, 4)]
        grid += [np.array([cam.w2s(gx0 + (gx1 - gx0) * q / 5, gy0), cam.w2s(gx0 + (gx1 - gx0) * q / 5, gy1)], np.float32) for q in range(1, 5)]
        line_mask_draw(dst, grid, (80, 70, 60), width=max(1.0, 0.18 * cam.z), alpha=0.55 * a, blur=0.0, additive=False)
        fr = min(1.0, max(0.0, (u - 12) / 44.0))
        if fr > 0:
            nC = len(COURBE); m = fr * (nC - 1)
            pts = []
            for i in range(int(m) + 1):
                pts.append((gx0 + 6 + (gx1 - gx0 - 12) * i / (nC - 1), gy0 + 8 + (gy1 - gy0 - 16) * COURBE[i]))
            if m > int(m) and int(m) + 1 < nC:
                i = int(m); q = m - i
                va = COURBE[i] + (COURBE[i + 1] - COURBE[i]) * q
                pts.append((gx0 + 6 + (gx1 - gx0 - 12) * (i + q) / (nC - 1), gy0 + 8 + (gy1 - gy0 - 16) * va))
            if len(pts) >= 2:
                poly = [cam.w2s(px, py) for px, py in pts] + [cam.w2s(pts[-1][0], gy0 + 1), cam.w2s(pts[0][0], gy0 + 1)]
                fill_poly(dst, np.array(poly, np.float32), _hx('#f23f43'), 0.20 * a)
                line_mask_draw(dst, [np.array([cam.w2s(px, py) for px, py in pts], np.float32)], _hx('#ff5a52'),
                               width=max(1.5, 0.7 * cam.z), alpha=a, blur=0.6, additive=False)
                hx_, hy_ = cam.w2s(*pts[-1])
                X2._sglow(dst, hx_, hy_, 2.2 * cam.z, 2.2 * cam.z, X2._c3('rouge'), 0.7 * a, p=1.5)
        # colonne de droite : les lignes du script (#23–25), mot pour mot
        n, n0, t_n = p.get('n', 106), p.get('n_prev'), p.get('t_n')
        k1 = min(1.0, max(0.0, (u - 40) / 6.0)) * a
        k2 = min(1.0, max(0.0, (u - 72) / 6.0)) * a
        k3 = min(1.0, max(0.0, (u - 104) / 6.0)) * a
        _wtext(dst, cam, '•  Membres :', 18.0, 182.0, 8.0, '#dbdee1', 'monts', 'lm', k1)
        if n0 is not None and t_n is not None and age >= t_n:
            tc = age - t_n; q = min(1.0, tc / 8.0); hot = max(0.0, 1.0 - tc / 40.0)
            if q < 1: _wtext(dst, cam, str(n0), 30.0, 162.0 + q * 14, 17.0, '#ffffff', 'montbold', 'lm', k1 * (1 - q))
            _wtext(dst, cam, str(n), 30.0, 162.0 - (1 - q) * 14, 17.0, '#ff6a5a' if hot > 0.3 else '#ffffff', 'montbold', 'lm', k1 * q)
            if hot > 0:
                gx, gy = cam.w2s(84.0, 162.0)
                X2._sglow(dst, gx, gy, 14 * cam.z, 8 * cam.z, X2._c3('rouge'), 0.35 * hot * k1, p=1.4)
        else:
            _wtext(dst, cam, str(n0 if (n0 is not None and t_n is not None and age < t_n) else n), 30.0, 162.0, 17.0, '#ffffff',
                   'montbold', 'lm', k1)
        for kk, lab, val, vy in ((k2, '•  Activité générale :', 'en baisse', 136.0), (k3, '•  Partenariats actifs :', 'en diminution', 108.0)):
            _wtext(dst, cam, lab, 18.0, vy, 7.0, '#dbdee1', 'monts', 'lm', kk)
            _wtext(dst, cam, val, 30.0, vy - 11.0, 7.0, '#ff6a5a', 'montbold', 'lm', kk)
            if kk > 0.02:                                     # petite flèche rouge vers le bas
                tri = np.array([cam.w2s(21.0, vy - 8.5), cam.w2s(27.0, vy - 8.5), cam.w2s(24.0, vy - 13.5)], np.float32)
                fill_poly(dst, tri, _hx('#ff5a52'), kk)
    if k_part > 0:                                              # ---------- liste des serveurs potentiels
        a = k_part
        icones = [('#eb459e', 'RP'), ('#57f287', 'AN'), ('#fee75c', 'JV'), ('#ed4245', 'MG'),
                  ('#5865f2', 'CR'), ('#9b59b6', 'FA'), ('#1abc9c', 'PX'), ('#e67e22', 'SK')]
        kg = min(1.0, max(0.0, (age - p['t_grp']) / 8.0)) if p.get('t_grp') is not None else 0.0
        for col_i, xc in enumerate((-150.0, 10.0)):
            if kg > 0:
                fill_poly(dst, R(xc - 2, 92, xc + 142, 192), _hx('#5865f2' if col_i == 0 else '#f0b232'), 0.16 * kg * a)
                _wtext(dst, cam, ('GROUPE 1 : INK · LUNA' if col_i == 0 else 'GROUPE 2 : EVAN · ASHURA'), xc + 4, 186.0, 6.2,
                       '#ffffff', 'montbold', 'lm', kg * a)
            for j in range(4):
                c, ini = icones[col_i * 4 + j]
                kj = a * min(1.0, max(0.0, (age - p['t_part'] - 6 - 5 * (col_i * 4 + j)) / 6.0))
                if kj <= 0.02: continue
                vy = 168.0 - j * 20.0
                cxs, cys = cam.w2s(xc + 12, vy)
                ang = np.linspace(0, 2 * math.pi, 22, endpoint=False)
                circ = np.stack([cxs + 7.5 * cam.z * np.cos(ang), cys + 7.5 * cam.z * np.sin(ang)], 1).astype(np.float32)
                fill_poly(dst, circ, _hx(c), kj)
                _wtext(dst, cam, ini, xc + 12, vy, 5.5, '#ffffff', 'montbold', 'cm', kj)
                fill_poly(dst, R(xc + 26, vy + 1.5, xc + 26 + 70 + 25 * ((j * 3 + col_i) % 3), vy + 5.0), _hx('#dbdee1'), 0.75 * kj)
                fill_poly(dst, R(xc + 26, vy - 5.0, xc + 26 + 40 + 15 * ((j + col_i) % 2), vy - 2.5), _hx('#949ba4'), 0.6 * kj)
    fill_poly(dst, np.array([cam.w2s(-120, EY1), cam.w2s(-80, EY1), cam.w2s(-10, EY0), cam.w2s(-50, EY0)], np.float32), (255, 255, 255), 0.03)


# ================================================================================================ interfaces (écran)
def notif_ui(dst, f, p):
    """NOTIFICATION système (#36) sous le compteur de membres : « Un membre a quitté le serveur. » (texte du script)"""
    t = p['t']; dur = p.get('dur', 90)
    k = min(ease(min(1.0, (t + 1) / 7.0), 'out3'), ease(min(1.0, max(0.0, (dur - t) / 6.0)), 'out'))
    if k <= 0.01: return
    K = ui.KIT
    txt = p['text']; tsz = 38
    w = ui.text_w(txt, 'monts', tsz) + 190; h = 128
    x1 = ui.W * 0.965 + (1 - k) * (w + 90); x0 = x1 - w
    y0 = ui.H * 0.045 + 40 * 1.6 + 22
    fill_poly(dst, ui.rrect(x0 + 6, y0 + 8, x1 + 6, y0 + h + 8, 16), (0, 0, 0), 0.35 * k)
    fill_poly(dst, ui.rrect(x0, y0, x1, y0 + h, 16), ui.hexc(K['card']), 0.96 * k)
    fill_poly(dst, ui.rrect(x0, y0, x0 + 8, y0 + h, 4), ui.hexc(K['red']), k)
    cx, cy, r = x0 + 70, y0 + h / 2, 34
    ang = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    fill_poly(dst, np.stack([cx + r * np.cos(ang), cy + r * np.sin(ang)], 1).astype(np.float32), ui.hexc('#3a1c1e'), k)
    fl = np.array([(cx - 16, cy - 5), (cx + 4, cy - 5), (cx + 4, cy - 15), (cx + 20, cy), (cx + 4, cy + 15), (cx + 4, cy + 5), (cx - 16, cy + 5)], np.float32)
    fill_poly(dst, fl, ui.hexc(K['red']), k)                       # flèche qui sort (quelqu'un part)
    ui.put_text(dst, 'SERVEUR FPE', x0 + 126, y0 + 22, 'montbold', 24, K['muted'], alpha=k, spacing=2)
    ui.put_text(dst, txt, x0 + 126, y0 + 58, 'monts', tsz, K['text'], alpha=k)


DOSSIER = dict(clic=26, ouvert=34, ferme=60)


def dossier_ui(dst, f, p):
    """#46 : explorateur de fichiers du poste de Chann. Le curseur va sur « PROJET A.R. », double-clic, le dossier s'ouvre…
    et la fenêtre se referme presque aussitôt. Le reste = habillage d'interface sans texte inventé important."""
    t = p['t']; dur = p.get('dur', 70)
    k = min(ease(min(1.0, (t + 1) / 6.0), 'out3'), ease(min(1.0, max(0.0, (DOSSIER['ferme'] + 5 - t) / 5.0)), 'out'))
    if k <= 0.01: return
    K = ui.KIT
    w, h = 1080.0, 600.0
    sc = 1.0 - 0.06 * (1 - k)
    x0 = (ui.W - w * sc) / 2 - 120; y0 = (ui.H - h * sc) / 2 - 50; x1, y1 = x0 + w * sc, y0 + h * sc
    fill_poly(dst, ui.rrect(x0 + 10, y0 + 14, x1 + 10, y1 + 14, 22), (0, 0, 0), 0.45 * k)
    fill_poly(dst, ui.rrect(x0, y0, x1, y1, 22), ui.hexc(K['card']), 0.97 * k)
    fill_poly(dst, ui.rrect(x0, y0, x1, y0 + 74, 22), ui.hexc(K['card2']), k)
    for i, c in enumerate(('#ed6a5e', '#f5bf4f', '#61c454')):
        ang = np.linspace(0, 2 * math.pi, 24, endpoint=False)
        fill_poly(dst, np.stack([x0 + 40 + 34 * i + 10 * np.cos(ang), y0 + 37 + 10 * np.sin(ang)], 1).astype(np.float32), ui.hexc(c), k)
    ouvert = t >= DOSSIER['ouvert']
    chemin = 'SÉCURITÉ  ›  PROJET A.R.' if ouvert else 'SÉCURITÉ'
    ui.put_text(dst, chemin, x0 + 160, y0 + 37, 'montbold', 30, K['text'], anchor='lm', alpha=k, spacing=1)

    def dossier_icone(cx, cy, nom, sel=False):
        if sel: fill_poly(dst, ui.rrect(cx - 92, cy - 70, cx + 92, cy + 92, 14), ui.hexc('#5865f2'), 0.35 * k)
        fill_poly(dst, np.array([(cx - 56, cy - 40), (cx - 16, cy - 40), (cx - 6, cy - 28), (cx + 56, cy - 28), (cx + 56, cy + 40), (cx - 56, cy + 40)], np.float32),
                  ui.hexc('#c99a3c'), k)
        fill_poly(dst, ui.rrect(cx - 56, cy - 20, cx + 56, cy + 40, 6), ui.hexc('#f0c05a'), k)
        ui.put_text(dst, nom, cx, cy + 62, 'monts', 26, '#ffffff' if sel else K['text'], anchor='cm', alpha=k)
    if not ouvert:
        noms = ['journaux', 'pare-feu', 'PROJET A.R.', 'sauvegardes']
        for i, nm in enumerate(noms):
            dossier_icone(x0 + 150 + i * 250, y0 + 250, nm, sel=(nm == 'PROJET A.R.' and t >= DOSSIER['clic'] - 4))
        # curseur qui glisse vers le dossier
        u = ease(min(1.0, max(0.0, (t - 4) / 18.0)), 'io')
        cx = x0 + 820 + (x0 + 650 - x0 - 820) * u; cy = y0 + 470 + (y0 + 262 - y0 - 470) * u
    else:
        lig = [('noyau_test', '03/12'), ('relais_02', '04/12'), ('schema_v3', '06/12')]
        for i, (nm, dt) in enumerate(lig):
            ki = k * min(1.0, max(0.0, (t - DOSSIER['ouvert'] - 2 * i) / 4.0))
            ry = y0 + 130 + i * 92
            fill_poly(dst, ui.rrect(x0 + 40, ry, x1 - 40, ry + 74, 12), ui.hexc(K['card2']), 0.95 * ki)
            fill_poly(dst, ui.rrect(x0 + 62, ry + 16, x0 + 96, ry + 58, 4), ui.hexc('#8fa0ff'), ki)
            ui.put_text(dst, nm, x0 + 120, ry + 37, 'monts', 30, K['text'], anchor='lm', alpha=ki)
            ui.put_text(dst, dt, x1 - 70, ry + 37, 'monts', 26, K['muted'], anchor='rm', alpha=ki)
        cx, cy = x0 + 650, y0 + 262
    if t < DOSSIER['ferme'] - 6:                                   # pointeur (flèche)
        cur = np.array([(cx, cy), (cx, cy + 46), (cx + 12, cy + 35), (cx + 22, cy + 56), (cx + 30, cy + 52), (cx + 20, cy + 32), (cx + 36, cy + 32)], np.float32)
        fill_poly(dst, cur + 2, (0, 0, 0), 0.5 * k)
        fill_poly(dst, cur, (255, 255, 255), k)
        line_mask_draw(dst, [np.vstack([cur, cur[:1]])], (0, 0, 0), width=2, alpha=k, blur=0.0, additive=False)


ui.UI['s02_notif'] = notif_ui
ui.UI['s02_dossier'] = dossier_ui


# ================================================================================================ musique (deux extraits)
def musique_en_deux(D, a0, a1, b0, b1):
    """« Night of Friday » : A = début du morceau aux images a0..a1 (fondu de sortie), B = les (b1 - b0) DERNIÈRES secondes du
    morceau aux images b0..b1 (la fin naturelle tombe sur la fin de la scène). -> .wav composé (work/s02/), image 0 = début"""
    import soundfile as sf
    sr = 48000
    src, _ = sf.read(kit._musique_48k(MUSIQUE), dtype='float32', always_2d=True)
    la, lb = int((a1 - a0) / 30.0 * sr), int((b1 - b0) / 30.0 * sr)
    la = min(la, len(src)); lb = min(lb, len(src))
    A = src[:la].copy(); B = src[len(src) - lb:].copy()

    def fondus(x, fi, fo):
        n = len(x); i = np.arange(n, dtype=np.float32)
        g = np.clip(i / max(1.0, fi * sr), 0, 1) * np.clip((n - i) / max(1.0, fo * sr), 0, 1)
        return x * g[:, None]
    A = fondus(A, 0.05, 1.6); B = fondus(B, 2.0, 0.3)
    n = int((D.N + 60) / 30.0 * sr)
    out = np.zeros((n, 2), np.float32)
    for seg, f0 in ((A, a0), (B, b0)):
        i0 = int(f0 / 30.0 * sr); m = max(0, min(len(seg), n - i0))
        out[i0:i0 + m] += seg[:m]
    d = os.path.join(paths.ROOT, 'work', 's02'); os.makedirs(d, exist_ok=True)
    nom = 'night_of_friday_s02_%d_%d_%d_%d_n%d' % (a0, a1, b0, b1, D.N)
    p = os.path.join(d, nom + '.wav')
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(d, 'night_of_friday_s02_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 'night_of_friday_s02_*_48k.wav')):
            os.remove(old)
        sf.write(p, out, sr, subtype='FLOAT')
    return p, la / sr, lb / sr


# ================================================================================================ la scène
def build(duree=150.0):
    D, S = kit.scene(duree, vue='r2:reunion', lumiere='int_jour')
    F = film2.Film(D, 2)
    Ch = F.acteur('Chann', x=XC, face=-1, d=6.0, pose='neutre')
    L = F.acteur('Luna', x=XL, face=1, d=10.0, pose='neutre_bras_croises')
    K = F.acteur('Ink', x=XK, face=1, d=-4.0, pose='hesite_main_levee')
    A = F.acteur('Ashura', x=XA, face=-1, d=4.0, pose='neutre')
    E = F.acteur('Evan', x=640.0, face=-1, pose='court')
    It = F.acteur('Itsu', x=XI, face=-1, d=DI, pose='eteint_de_face')
    E.visible = False
    It.core = dict(amt=0.7, color='#ff2a1a', r=2.0, spill=0.3)
    st = dict(assis=False, dos=False, chaise_x=X_CHAISE0, rot=0.0, tilt=0.0, piv=0.0, cligne=True, sx=0.0)

    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)
    def tache(gen): return kit.maintenant(D, gen)

    # ---------------------------------------------------------------- accessoires permanents
    hc_ch = kit.hauteur_debout(Ch)
    ecr = D.fx('r_s02_ecran', 100000, 'over', x=XC - 44.0, y=hc_ch * 0.82, w=24.0, h=15.0, couleur='cyan', defile=1.0, d=6.0)
    ecr['keep'] = True
    mur = D.fx('r_s02_mur', 100000, 'under', d=396.5, n=106)
    mur['keep'] = True
    ch_tout = D.fx('r_s02_chaise', 100000, 'under', x=X_CHAISE0, y=0.0, dos=1.0, rot=0.0, d=0.5)
    ch_tout['keep'] = True
    ch_dos = D.fx('r_s02_chaise', 100000, 'over', x=0.0, y=0.0, dos=1.0, rot=math.pi / 2, part='dossier', alpha=0.0, d=-0.5)
    ch_dos['keep'] = True
    cartes_A = D.fx('r_s02_cartes', 100000, 'over', attach=A, off=MAIN_A, face='auto', n=15, mode='eventail')
    cartes_A['keep'] = True
    cartes_K = D.fx('r_s02_cartes', 100000, 'over', attach=K, off=MAIN_K, face='auto', n=22, mode='paquet', tasse=40)
    cartes_K['keep'] = True

    def mur_age(): return D.f - mur['t0']

    def portrait(): return 'r103_' in str(E.gk) or (E.anim or '').startswith('portrait')

    def chaise_suit():                                 # la chaise suit Evan assis (pivote avec lui) ; cachée dans ses gros plans
        while True:
            if st['assis']:
                if st['dos']:
                    D.fx_set(ch_tout, x=st['sx'], dos=1.0, rot=math.pi / 2, tilt=0.0, alpha=1.0)
                    D.fx_set(ch_dos, alpha=1.0)
                else:
                    D.fx_set(ch_tout, x=E.x - E.face * FESSES, dos=-float(E.face), rot=0.0, tilt=0.0, alpha=0.0 if portrait() else 1.0)
                    if ch_dos['p'].get('alpha', 0.0) > 0: D.fx_set(ch_dos, alpha=0.0)
            else:
                D.fx_set(ch_tout, x=st['chaise_x'], rot=st['rot'], tilt=st['tilt'], piv=st['piv'])
            yield 1

    def voyant():                                      # le petit voyant rouge d'Itsu clignote (désactivé)
        k = 0
        while True:
            on = st['cligne'] and (k % 40) < 14
            It.core = dict(It.core, amt=0.85 if on else 0.0)
            k += 1
            yield 1

    def ambiance():
        k = 0
        while True:
            son('ambiance/interieur/piece_calme_appartement_01', 0.40, dur=30.0, fi=1.5 if k else 0.0, fo=1.5)
            if k % 2 == 0: son('tech/machines/ventilateur_ordinateur_01', 0.09, at=Ch, dur=9.9, fi=0.8, fo=0.8)
            k += 1
            yield 28 * 30

    # ---------------------------------------------------------------- cadrages
    def evan_assis():
        """le grand portrait r103 d'Evan n'existe que dans SON gros plan : partout ailleurs il redevient assis"""
        if st['assis'] and portrait(): E.pose('assis_sol')

    def evan_face(f):
        if st['assis'] and not st['dos']: E.x = st['sx'] + f * FESSES
        E.face = f

    def evan_dos(v):
        """assis sur sa chaise pivotante, tourné vers l'écran mural : on voit le dossier, sa tête dépasse"""
        st['dos'] = v
        if v:
            E.pose('de_dos'); E.x = st['sx'] - 1.0; E.y = SIEGE_Y + 6.0
        else:
            E.pose('assis_sol'); E.y = SIEGE_Y; evan_face(E.face)

    def gp(a, taille=None, tete=0.11, **kw):
        """gros plan cadré sur l'image AFFICHÉE (assis, ou grand portrait d'Evan compris)"""
        if a is not E: evan_assis()
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = ((taille or 1.0) * ui.H / hb) if hb > 1.45 * h else ((taille or 1.15) * ui.H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / ui.H, **kw)

    def ge(pose, face=None, **kw):
        """gros plan d'Evan (portrait), tourné vers `face`"""
        if st['dos']: evan_dos(False)
        if face is not None: evan_face(face)
        E.pose(pose)
        return gp(E, **kw)

    def groupe(*acts, **kw):
        evan_assis()
        return kit.plan_groupe(D, *acts, **kw)

    def large(cx, z, **kw):
        evan_assis()
        kw.setdefault('hc', HC_LARGE)
        return kit.plan_large(D, cx, z=z, **kw)

    def deux(a, b, **kw):
        evan_assis()
        return kit.plan_a_deux(D, a, b, **kw)

    def ecran_mural(z=10.5, duree=150, pousse=1.05, label='écran mural'):
        """plan serré sur l'écran mural (caméra à sa hauteur : personne dans le cadre)"""
        evan_assis()
        return kit._coupe(D, 'large', label, 0.0, 147.0, z, 147.0, duree, True, pousse)

    def tous_ecran(v):
        """tout le monde se tourne vers l'écran mural (de dos) / revient"""
        if v:
            L.pose('de_dos'); K.pose('de_dos'); A.pose('dos_tourne'); evan_dos(True)
        else:
            L.pose('neutre_bras_croises'); K.pose('neutre'); A.pose('neutre'); evan_dos(False)

    def main():
        D.go(ambiance(), 'real'); D.go(voyant(), 'fx'); D.go(chaise_suit(), 'fx')
        D.mark('musA0')
        # ============================================================ #0 : l'entrée en dérapage, la chaise (UNE seule prise)
        large(80.0, 4.6, pieds=0.90, duree=60, pousse=1.0, label='#0 : entrée en dérapage (prise unique)')
        son('ambiance/pas/course_baskets_beton_01', 0.45, at=300.0, dur=1.2, fo=0.3)
        yield 10
        E.visible = True; E.play('sprint', fps=24, loop='loop'); E.trail_n = 3; E.trail_alpha = 0.3
        vx = -15.0; touche = False; vc = 0.0
        for i in range(60):
            if not touche:
                if E.x < 210.0 and E.anim != 'derape':
                    E.play('derape', fps=12, loop='once'); E.trail_n = 0
                    son('combat/chutes/glissade_pierre_03', 0.5, at=E, dur=1.0, fo=0.3)
                if E.anim == 'derape': vx = min(-3.0, vx * 0.93)
                E.x += vx
                if E.x - 9.0 <= st['chaise_x'] + 13.5:                  # contact : le pied avant touche l'assise
                    touche = True; vc = vx * 1.15
                    son('combat/metal/metal_cliquetis_02', 0.55, at=E); son('combat/coups/claque_poignet_02', 0.35, at=E)
                    son('combat/chutes/glissade_legere_02', 0.45, at=st['chaise_x'])
                    D.cam.shake(2, 5); D.cam.to(80, 'io', cx=-135.0, z=4.8)
            else:
                E.x += vx * 0.25; vx *= 0.6
            if touche:
                st['chaise_x'] += vc; vc *= 0.88
                st['rot'] += vc * 0.09
                st['piv'] = -13.0; st['tilt'] = max(0.0, min(0.22, st['tilt'] + (0.05 if abs(vc) > 3 else -0.04)))
            yield 1
        st['tilt'] = 0.0
        for i in range(12):                                            # la chaise finit de tourner
            st['rot'] += 0.25 * (1 - i / 12.0); yield 1
        st['rot'] = math.pi * round(st['rot'] / math.pi)
        E.pose('neutre_profil')
        yield 8
        # il va s'asseoir comme si de rien n'était (petit bond sur l'assise)
        x_av = st['chaise_x'] + 16.0
        if E.x > x_av + 3:
            E.play('marche_2', fps=12, loop='loop'); son('ambiance/pas/pas_chaussures_parquet_01', 0.25, at=E, dur=1.0, fo=0.3)
            yield from D.move(E, x=x_av, dur=max(4, int(abs(E.x - x_av) / 2.3)), e='lin')
        E.play(['r5_5', 'r5_6', 'r5_7'], fps=10, loop='once')
        son('combat/whoosh/whoosh_vetement_02', 0.35, at=E)
        yield 8
        st['sx'] = st['chaise_x']; D.fx_set(ch_dos, x=st['sx'])
        yield from D.move(E, x=st['sx'] + E.face * FESSES, y=SIEGE_Y, dur=8, e='out', arc=6.0)
        E.pose('assis_sol'); st['assis'] = True
        son('combat/pas/atterrissage_beton_01', 0.18, at=E); son('combat/chutes/glissade_legere_01', 0.2, at=E)
        yield 18
        # ============================================================ #1–5 : toujours la même prise (léger travelling avant)
        D.cam.to(F.duree(1) + F.duree(2) + F.duree(3) + F.duree(4) + F.duree(5) + 60, 'lin', zmul=1.06)
        yield from F.L(1)
        L.face = 1
        yield 6
        yield from F.L(2, pose='tape_du_pied', apres='blasee_yeux_mi_clos')
        yield from F.L(3)
        A.face = 1
        yield 8
        yield from F.L(4, apres='neutre')
        yield from F.L(5, pause=26)
        # ============================================================ #6 : Chann à l'ordinateur, Ink range ses cartes, Ashura et ses 15 cartes
        A.face = -1; L.pose('neutre_bras_croises')
        gp(Ch, taille=0.85, duree=80, label='#6 : Chann à son poste')
        D.fx_set(ecr, defile=3.0)
        son('tech/clavier/clavier_rapide_02', 0.42, at=Ch, dur=2.4, fo=0.4)
        yield 70
        D.fx_set(ecr, defile=1.0)
        D.fx_set(cartes_K, tasse0=float(D.f - cartes_K['t0'] + 6))
        gp(K, duree=70, label='#6 : Ink range ses cartes')
        son('ambiance/papier/page_tournee_01', 0.35, at=K); son('ambiance/papier/page_tournee_03', 0.25, at=K, f=D.f + 22)
        yield 62
        D.stop_fx(cartes_K)
        K.pose('neutre')
        gp(A, duree=90, label='#6 : Ashura et sa main de quinze cartes')
        yield 40
        son('ambiance/papier/page_tournee_02', 0.18, at=A)
        yield 46
        # ============================================================ #7 : Itsu, désactivé, voyant rouge qui clignote
        gp(It, taille=0.95, duree=130, pousse=1.06, label='#7 : Itsu désactivé')
        son('tech/bips/bip_appareil_01', 0.12, at=It, f=D.f + 30)
        yield 120
        # ============================================================ #8–14
        ge('portrait_explique', face=1, duree=F.duree(8) + 20, label='#8 : Evan regarde Itsu')
        yield 6
        yield from F.L(8)
        Ch.face = 1
        gp(Ch, taille=0.85, duree=F.duree(9) + 10)
        yield 4
        yield from F.L(9, pose='main_tendue')
        ge('portrait_serieux', face=1, duree=F.duree(10) + 10)
        yield 2
        yield from F.L(10)
        gp(A, duree=F.duree(11) + 16, label='Ashura répond sans lever les yeux de ses cartes')
        yield 4
        yield from F.L(11)
        ge('portrait_neutre_sourire', face=-1, duree=F.duree(12) + 10)
        yield 2
        yield from F.L(12, pose='portrait_explique')
        K.face = 1
        gp(K, duree=F.duree(13) + 16)
        yield 4
        yield from F.L(13, pose='blase', apres='blase')
        ge('portrait_serieux', face=1, duree=F.duree(14) + 40)
        yield 10
        yield from F.L(14, pause=24)
        # ============================================================ #15–20 : la chaise vide ; silence
        D.stop_fx(cartes_A); A.pose('neutre'); K.pose('neutre')
        evan_face(1); E.pose('assis_sol')
        zc = min(15.0, ui.W / (60.0 - E.x + 56.0))
        kit._coupe(D, 'large', '#15 : Evan remarque la chaise vide', (E.x + 60.0) / 2.0 + 4.0, 36.0, zc, 30.0, 70, True, 1.03)
        yield 46
        kit._coupe(D, 'large', '#15 : la chaise vide (insert)', max(70.0, E.x + 72.0), 26.0, 21.0, 24.0, 40 + F.duree(16) + 20, True, 1.05)
        yield 30
        D.mark('musA1')
        yield 10
        yield from F.L(16)
        L.pose('bras_croises_tete_baissee'); K.pose('yeux_fermes'); A.pose('regard_baisse')
        L.face = K.face = 1; A.face = 1
        groupe(L, K, A, duree=84, pousse=1.02, label='#17 : silence général')
        son('ambiance/interieur/horloge_tic_tac_01', 0.32, dur=3.0, fi=0.2, fo=0.6)
        yield 84
        gp(L, duree=F.duree(18) + 14)
        yield 4
        yield from F.L(18, pose='bras_croises_tete_baissee', apres='neutre_bras_croises')
        ge('portrait_neutre_sourire', face=-1, duree=F.duree(19) + 10)
        yield 2
        yield from F.L(19, pose='portrait_yeux_fermes')
        gp(A, duree=F.duree(20) + 26)
        yield 6
        yield from F.L(20, pose='bras_croises', apres='bras_croises', pause=24)
        # ============================================================ #21 : Chann allume l'écran géant, la courbe descend
        Ch.face = -1; Ch.pose('main_tendue')
        gp(Ch, taille=0.85, duree=50, label='#21 : Chann allume l\'écran')
        son('tech/clavier/clavier_lent_01', 0.4, at=Ch, dur=1.0, fo=0.2)
        yield 26
        son('tech/clavier/clic_bouton_01', 0.5, at=Ch)
        yield 6
        A.pose('neutre')
        large(-95.0, 4.0, pieds=0.92, duree=110, pousse=1.04, label='#21 : l\'écran mural s\'allume')
        D.fx_set(mur, t_on=float(mur_age() + 10))
        son('tech/machines/demarrage_serveur_nas_01', 0.30, f=D.f + 10, dur=2.5, fo=0.8)
        son('tech/clavier/interrupteur_micro_01', 0.4, f=D.f + 10)
        yield 22
        tous_ecran(True)
        decor2.lumiere(D, 0.0, 147.0, '#9fb8ff', 0.5, 260.0, 60)
        son('combat/whoosh/whoosh_vetement_01', 0.25)
        yield 40
        # ============================================================ #22–25 : INTERFACE DISCORD (l'écran, en grand)
        ecran_mural(z=10.5, duree=150, pousse=1.05, label='#22–25 : INTERFACE DISCORD')
        son('tech/clavier/bouton_interface_03', 0.35, f=D.f + 2)
        son('tech/clavier/bouton_interface_05', 0.30, f=D.f + 28)
        son('tech/clavier/bouton_interface_05', 0.30, f=D.f + 60)
        son('tech/clavier/bouton_interface_05', 0.30, f=D.f + 92)
        yield 148
        # ============================================================ #26–34
        tous_ecran(False)
        ge('portrait_serieux', face=-1, duree=F.duree(26) + 10, label='#26 : Evan se retourne')
        yield 4
        yield from F.L(26, pose='portrait_explique')
        Ch.face = 1
        gp(Ch, taille=0.85, duree=F.duree(27) + 10)
        yield 4
        yield from F.L(27, pose='triste', apres='triste')
        ge('portrait_serieux', face=-1, duree=F.duree(28) + 10)
        yield 2
        yield from F.L(28)
        gp(K, duree=F.duree(29) + 10)
        yield 4
        yield from F.L(29, pose='yeux_fermes', apres='neutre')
        D.mark('visage')
        ge('portrait_neutre_sourire', face=-1, duree=150, pousse=1.07, label='#30 : le visage d\'Evan change')
        yield 44
        E.pose('portrait_serieux')
        yield 44
        E.pose('portrait_main_poitrine')
        yield 30
        yield from F.L(31, pose='portrait_main_poitrine')
        gp(L, duree=F.duree(32) + 10)
        yield 4
        yield from F.L(32, pose='explique_main_tendue', apres='neutre_bras_croises')
        gp(A, duree=F.duree(33) + 10)
        yield 4
        yield from F.L(33, pose='yeux_fermes_tete_basse', apres='neutre')
        ge('portrait_main_poitrine', face=-1, duree=F.duree(34) + 30)
        yield 4
        yield from F.L(34, pose='portrait_serieux', pause=24)
        # ============================================================ #35–38 : notification, compteur -> 105
        large(-95.0, 4.0, pieds=0.92, duree=150, pousse=1.03, label='#35–37 : un membre a quitté le serveur')
        son('tech/notifications/pop_instrument_01', 0.55)
        D.ui('s02_notif', 120, text=F.bat(36)['x'])
        D.ui('members', 150, n=105, prev=106, t_change=40, fade=6)
        yield 20
        tous_ecran(True)
        son('combat/whoosh/whoosh_vetement_03', 0.25)
        yield 18
        D.fx_set(mur, n=105, n_prev=106, t_n=float(mur_age() + 2))
        son('tech/clavier/bouton_interface_09', 0.4)
        yield 6
        ecran_mural(z=12.5, duree=50, pousse=1.04, label='#37 : 106 -> 105')
        yield 44
        large(-95.0, 4.0, pieds=0.92, duree=50, pousse=1.02, label='#37 : ils détournent le regard')
        yield 26
        tous_ecran(False)
        yield 16
        ge('portrait_bras_croises', face=-1, duree=F.duree(38) + 20)
        yield 4
        yield from F.L(38, pause=20)
        # ============================================================ #39–45 : plan de partenariats
        D.mark('musB0')
        gp(K, duree=F.duree(39) + 10)
        yield 4
        yield from F.L(39, pose='mains_ouvertes', apres='neutre')
        Ch.face = 1
        gp(Ch, taille=0.85, duree=F.duree(40) + 10)
        D.fx_set(mur, t_part=float(mur_age() + 20))
        yield 4
        yield from F.L(40, pose='doigt_leve', apres='neutre')
        L.face = 1
        large(-110.0, 4.0, pieds=0.92, duree=F.duree(41) + 20, pousse=1.04, label='#41 : le plan de partenariats')
        D.fx_set(mur, t_grp=float(mur_age() + F.duree(41) // 2))
        yield 6
        yield from F.L(41, pose='index_leve', apres='neutre_bras_croises')
        A.face = -1
        gp(A, duree=F.duree(42) + 10)
        yield 4
        yield from F.L(42, pose='explique_main_tendue', apres='neutre')
        ge('portrait_colere_poings', face=-1, duree=F.duree(43) + 6)
        yield 2
        yield from F.L(43, pos='cri')
        gp(A, duree=F.duree(44) + 14)
        yield 2
        yield from F.L(44, pose='regard_baisse', apres='neutre')
        gp(Ch, taille=0.85, duree=F.duree(45) + 10)
        yield 4
        yield from F.L(45, pose='neutre', apres='neutre')
        # ============================================================ #46 : regard Evan / Chann ; « PROJET A.R. »
        ge('portrait_serieux', face=-1, duree=40, label='#46 : Evan regarde Chann')
        yield 36
        gp(Ch, taille=0.85, duree=36)
        yield 14
        Ch.play('demi_tour', fps=10, loop='once')
        yield 10
        Ch.face = -1; Ch.pose('main_tendue')
        yield 8
        kit._coupe(D, 'large', '#46 : PROJET A.R. (insert écran)', XC - 44.0, 24.0, 26.0, 24.0, 72, True, 1.03)
        D.fx_set(ecr, couleur='cyan', defile=0.3)
        D.ui('s02_dossier', 70)
        son('tech/clavier/souris_clic_01', 0.45, f=D.f + DOSSIER['clic'] - 6)
        son('tech/clavier/souris_double_clic_01', 0.5, f=D.f + DOSSIER['clic'])
        son('tech/clavier/souris_clic_02', 0.5, f=D.f + DOSSIER['ferme'] - 2)
        yield 70
        Ch.face = 1; Ch.pose('neutre')
        ge('portrait_neutre_sourire', face=-1, duree=F.duree(47) + 10)
        yield 4
        yield from F.L(47)
        gp(Ch, taille=0.85, duree=F.duree(48) + 10)
        yield 4
        yield from F.L(48, pose='doigt_leve', apres='neutre')
        ge('portrait_yeux_fermes', face=-1, duree=F.duree(49) + 6)
        yield 2
        yield from F.L(49)
        gp(Ch, taille=0.85, duree=F.duree(50) + 20)
        yield 4
        yield from F.L(50, pose='souriante_mains_jointes', apres='souriante_mains_jointes', pause=22)
        # ============================================================ #51 : ils se lèvent ; Ashura va voir Itsu
        large(-95.0, 4.0, pieds=0.90, duree=110, pousse=1.02, label='#51 : les quatre se lèvent')
        evan_face(1)
        yield 6
        st['assis'] = False; st['chaise_x'] = E.x - E.face * FESSES; st['rot'] = 0.0
        D.fx_set(ch_tout, dos=-1.0)
        yield from D.move(E, x=E.x + 14.0, y=0.0, dur=8, e='in', arc=4.0)
        E.play(['r5_7', 'r5_6', 'r5_5'], fps=10, loop='once')
        son('combat/pas/atterrissage_beton_01', 0.2, at=E)
        yield 8
        for a, x1, an, v in ((L, 520.0, 'marche', 2.2), (K, 520.0, 'marche', 2.2), (E, 520.0, 'marche_2', 2.4)):
            a.face = 1
            tache(_marche(D, a, x1, an, v))
        son('ambiance/pas/pas_chaussures_parquet_01', 0.28, dur=3.5, fo=0.6)
        yield 14
        A.face = 1; A.pose('neutre_tete_haute')
        yield 46
        # Ashura arrive près d'Itsu en patinant (sa façon de se déplacer : il n'a pas de marche), freine à côté de lui
        for a in (L, K, E): a.visible = False
        A.x = XI - 150.0; A.d = DI - 2.0; A.face = 1
        evan_assis()
        kit._coupe(D, 'deux', '#51 : Ashura et Itsu', XI - 22.0, (0.84 - 0.5) * ui.H / 14.0, 14.0, 26.0, 200, True, 1.03)
        A.x = XI - 260.0
        A.play('court', fps=20, loop='loop')
        son('combat/chutes/glissade_legere_02', 0.3, at=A)
        yield from D.move(A, x=XI - 40.0, dur=26, e='lin')
        A.play('freine', fps=22, loop='once'); son('combat/chutes/glissade_legere_01', 0.35, at=A)
        yield from D.move(A, x=XI - 12.5, dur=10, e="out")
        A.pose('neutre')
        yield 16
        A.face = 1
        for k in range(2):                                             # deux petites tapes sur la tête
            A.pose('claquement_doigts_pret')
            yield 4
            son('combat/metal/metal_leger_0%d' % (k + 1), 0.45, at=It)
            yield 5
            A.pose('neutre')
            yield 7
        yield 6
        # ============================================================ #52–53
        gp(A, duree=F.duree(52) + 10)
        yield 4
        yield from F.L(52, pose='neutre')
        gp(It, taille=0.95, duree=150, pousse=1.05, label='#53 : Itsu ne réagit pas')
        yield 26
        A.face = -1; A.pose('neutre')
        yield 14
        A.play('court', fps=20, loop='loop')
        tache(_glisse(D, A, XI - 300.0, 30))
        yield 90
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    # ---- musique : deux extraits (entrée -> avant « Et Erzo ? » ; plan de partenariats -> fin)
    mk = D.marks
    a0, a1 = mk.get('musA0', 0), mk.get('musA1', 1000)
    b0, b1 = mk.get('musB0', 2500), mk.get('fin', D.N - 20) + 18
    b0 = max(b0, b1 - int(MUS_LEN * 30) + 4)
    wav, la, lb = musique_en_deux(D, a0, a1, b0, b1)
    cles = [(0, -9.0), (mk.get('musA0', 0) + 60, -9.0), (mk.get('musA0', 0) + 150, -13.0), (b0, -14.0), (b1, -12.0)]
    kit.musique(D, wav, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.5, cles=cles,
                credit=CREDIT_MUS + ' — deux extraits : 0–%.1f s et %.1f–%.1f s du morceau' % (la, MUS_LEN - lb, MUS_LEN))
    D.kit['s02'] = {k: v for k, v in mk.items()}
    return D


def _marche(D, a, x1, anim='marche', vit=2.2, fin=None):
    a.visible = True; a.face = sgn(x1 - a.x) or a.face
    a.play(anim, fps=12, loop='loop')
    yield from D.move(a, x=x1, dur=max(2, int(abs(x1 - a.x) / vit)), e='lin')
    if fin: a.pose(fin)


def _glisse(D, a, x1, n):
    yield from D.move(a, x=x1, dur=n, e='in')
    a.visible = False


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(170.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s02 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 20) / 30.0)
    print('  [s02] repères (images) :', D.kit['s02'])
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(8, 16))
