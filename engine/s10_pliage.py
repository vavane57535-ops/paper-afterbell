"""Effets propres à la SCÈNE 10 « Le plan » (scenes/s10_le_plan.py) — ajoutés au moteur SANS modifier ses fichiers : ils
s'enregistrent dans fx.FX et ui.UI à l'import (le rendu par morceaux part d'un fork : les processus en héritent).

  PLIAGE DE LA SALLE (la salle #bienvenue se plie comme une feuille de papier)
  fx 's10_pli_sous' + 's10_pli_sur'  (à créer ensemble avec pliage(D, …)) : le DÉCOR (image du décor seule, avant les persos)
      est découpé en quatre rabats — plafond (haut), sol (bas), murs gauche et droit — qui tournent autour de leur pli VERS la
      caméra (projection en perspective, homographie OpenCV) ; les coins se déchirent et tombent ; derrière, la cour la nuit
      (même caméra). Un rabat à moins de 90° est dessiné sous les persos (couche 'under'), au-delà il passe devant eux
      (couche 'over') et montre le DOS du papier (papier de cahier, lignes bleues, la salle qui transparaît à 12 %), avec son
      ombre portée et son contour au crayon.
      Mode 'seul' (plus de persos) : les plis s'enchaînent sur la feuille déjà pliée (groupe 0 = les quatre rabats, puis la
      boîte refermée qui se plie en deux, en quatre…), puis la petite feuille pliée s'envole (`envol`) et découvre la cour.
  fx 's10_trou'   la vitre (fenêtre 1 du fond de #bienvenue) éclatée : trou dentelé qui montre la cour la nuit + bord de verre.

  INSERT « VIDÉO DE SASAKI »
  ui 's10_lecteur'  la vidéo filmée au téléphone (sc. 6) relue : coins du viseur, point REC qui clignote, horodatage, barre de
                    lecture en bas avec la tête de lecture, pastille de vitesse (« ▶ x1 », « x0,25 », « ‖ PAUSE »).
  fx 's10_cercle'   cercle rouge tracé au feutre autour d'un point du monde (le noyau ; le viseur), qui se dessine en n images.
  fx 's10_viseur'   viseur ROUGE de Metallix sur sa cible (quatre coins + croix) + fin rayon de visée depuis son œil.

  LE PLAN
  fx 's10_craie'    l'éclair vert du doigt d'Hanane jusqu'à la tête d'écriture de la craie (di.tableau) sur le tableau.
  fx 's10_mur'      sur le tableau : « Metallix est en train d'écrire… » (trois points qui sautent) puis son message en rouge
                    qui glitche, par-dessus le plan à la craie (qui s'assombrit).
  ui 's10_image'    message de Darky avec une image jointe : la Darkymobile (composition du catalogue de Darky,
                    soucoupe_avec_darky : r10_1 + r12_0), nom de fichier, apparition qui claque.
  fx 's10_halo'     halo orange derrière la victime d'un coup lourd (ref_combat §2.3 : ~2 H, 3-6 images).
Couleurs des paramètres : BGR (comme le reste du moteur) sauf les '#rrggbb'."""
import math
import numpy as np
import cv2
from . import fx as _fx, ui as _ui, gfx, backdrop, catalog
from . import decor_interieurs as di
from .gfx import W, H, hexc

F_FOC = 2300.0                      # focale (px) de la perspective des rabats
_ST = {}                            # cache par image : décor d'origine, fond, (entre 'sous' et 'sur' d'une même image)
_TEX = {}


def _ease(u, kind='io'):
    u = min(1.0, max(0.0, u))
    if kind == 'lin': return u
    if kind == 'in': return u * u * u
    if kind == 'out': return 1 - (1 - u) ** 3
    if kind == 'back':                                  # claque : dépasse un peu puis revient
        s = 1.6
        v = u - 1
        return 1 + v * v * ((s + 1) * v + s)
    return u * u * (3 - 2 * u)


def _keys(keys, age):
    """valeur à l'âge `age` d'une suite de clés [(âge, valeur, courbe), …] (interpolation par segment)"""
    if not keys: return 0.0
    if age <= keys[0][0]: return keys[0][1]
    for (a0, v0, *_), (a1, v1, *k1) in zip(keys, keys[1:]):
        if age <= a1:
            u = (age - a0) / max(1e-6, a1 - a0)
            return v0 + (v1 - v0) * _ease(u, k1[0] if k1 else 'io')
    return keys[-1][1]


# ------------------------------------------------------------------------------------------- textures
def _papier_dos():
    t = _TEX.get('dos')
    if t is not None: return t
    r = np.random.default_rng(1010)
    base = np.empty((H, W, 3), np.float32)
    base[:] = np.array([128, 150, 168], np.float32)                 # papier crème (BGR ; l'étalonnage et le bloom l'éclaircissent)
    n = gfx.fbm(W // 8, H // 8, seed=77, octaves=4)
    n = cv2.resize(n.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    base *= (0.93 + 0.07 * n)[..., None]
    base += r.normal(0, 3.0, (H, W, 1)).astype(np.float32)
    img = np.clip(base, 0, 255).astype(np.uint8)
    for y in range(120, H, 52):                         # lignes de cahier (bleues) + marge rouge
        cv2.line(img, (0, y), (W, y), (170, 120, 70), 3, cv2.LINE_AA)
    cv2.line(img, (230, 0), (230, H), (70, 70, 200), 3, cv2.LINE_AA)
    for k in range(22):                                 # traces de crayon
        x0, y0 = int(r.uniform(0, W)), int(r.uniform(0, H))
        cv2.line(img, (x0, y0), (x0 + int(r.uniform(-90, 90)), y0 + int(r.uniform(-12, 12))), (150, 160, 170), 1, cv2.LINE_AA)
    _TEX['dos'] = img
    return img


def _fond(cam, p):
    """ce qu'il y a derrière la salle : la cour la nuit vue par la même caméra (ou un dégradé)"""
    var = p.get('fond', 'ecole.cour.nuit')
    if var and str(var).startswith('ecole.'):
        bd = backdrop.get(var)
        fr = backdrop.render_bg(cam.as_dict(), bd, dof=p.get('fond_dof', 1.0))
        k = p.get('fond_mul', 0.72)
        if k != 1.0: fr = cv2.convertScaleAbs(fr, alpha=k)
        return fr
    img = np.empty((H, W, 3), np.uint8)
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    c0 = np.array(hexc('#0b1430'), np.float32); c1 = np.array(hexc('#2a3a6a'), np.float32)
    img[:] = (c0 * (1 - t) + c1 * t).astype(np.uint8)
    return img


# ------------------------------------------------------------------------------------------- géométrie des rabats
def _rabats(p):
    """rectangles (screen) des rabats du groupe 0 et de leurs coins : dict côté -> (x0, y0, x1, y1)"""
    xL, xR, yT, yB = p.get('xL', 0.25) * W, p.get('xR', 0.75) * W, p.get('yT', 0.25) * H, p.get('yB', 0.75) * H
    return dict(haut=(xL, 0.0, xR, yT), bas=(xL, yB, xR, float(H)), gauche=(0.0, yT, xL, yB), droite=(xR, yT, float(W), yB)), \
        [(0.0, 0.0, xL, yT), (xR, 0.0, float(W), yT), (0.0, yB, xL, float(H)), (xR, yB, float(W), float(H))], (xL, xR, yT, yB)


def _axe(side, rect):
    """pli : point sur la ligne, normale vers le rabat"""
    x0, y0, x1, y1 = rect
    if side == 'haut': return np.array([0.0, y1]), np.array([0.0, -1.0])
    if side == 'bas': return np.array([0.0, y0]), np.array([0.0, 1.0])
    if side == 'gauche': return np.array([x1, 0.0]), np.array([-1.0, 0.0])
    return np.array([x0, 0.0]), np.array([1.0, 0.0])


def _proj_pt(pt, L, n, th):
    pt = np.asarray(pt, np.float64)
    s = float(np.dot(pt - L, n))
    q = pt - s * n
    pr = q + s * math.cos(th) * n
    Z = -s * math.sin(th)
    k = F_FOC / max(60.0, F_FOC + Z)
    return (W / 2 + (pr[0] - W / 2) * k, H / 2 + (pr[1] - H / 2) * k)


def _quad(rect):
    x0, y0, x1, y1 = rect
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32)


def _warp(img, mask, rect, dquad, M=None):
    """warp perspective du rectangle `rect` de img (et mask) vers dquad ; -> (morceau BGR, masque float, x0, y0) ou None"""
    sq = _quad(rect)
    bx0 = int(max(0, math.floor(dquad[:, 0].min()) - 2)); by0 = int(max(0, math.floor(dquad[:, 1].min()) - 2))
    bx1 = int(min(W, math.ceil(dquad[:, 0].max()) + 2)); by1 = int(min(H, math.ceil(dquad[:, 1].max()) + 2))
    if bx1 - bx0 < 2 or by1 - by0 < 2: return None
    area = abs(cv2.contourArea(dquad.astype(np.float32)))
    if area < 30: return None
    M = cv2.getPerspectiveTransform(sq, (dquad - np.array([bx0, by0], np.float32)).astype(np.float32))
    pc = cv2.warpPerspective(img, M, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    mk = cv2.warpPerspective(mask, M, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return pc, mk.astype(np.float32) / 255.0, bx0, by0


def _rect_mask(rect, base=None):
    m = np.zeros((H, W), np.uint8) if base is None else np.zeros_like(base)
    x0, y0, x1, y1 = (int(round(v)) for v in rect)
    m[max(0, y0):min(H, y1), max(0, x0):min(W, x1)] = 255
    if base is not None: m = cv2.min(m, base)
    return m


def _poser(dst, piece, ombre=0.0, contour=True, dq=None):
    pc, mk, x0, y0 = piece
    h, w = mk.shape
    reg = dst[y0:y0 + h, x0:x0 + w]
    if ombre > 0.01:                                    # ombre portée douce, décalée vers le bas-droite
        sh = cv2.GaussianBlur(mk, (0, 0), 18)
        M = np.float32([[1, 0, 10], [0, 1, 16]])
        sh = cv2.warpAffine(sh, M, (w, h)) * ombre
        reg[:] = (reg.astype(np.float32) * (1 - sh[..., None])).astype(np.uint8)
    a = mk[..., None]
    reg[:] = (pc.astype(np.float32) * a + reg.astype(np.float32) * (1 - a)).astype(np.uint8)
    if contour and dq is not None:
        pts = dq.reshape(-1, 1, 2)
        gfx.line_mask_draw(dst, [np.vstack([dq, dq[:1]])], hexc('#3a2a1c'), width=3.0, alpha=0.7, additive=False)


def _plier(rgb, alpha, side, rect, th, dos, ombre=True, half=False):
    """plie le morceau `rect` (ou le demi-plan si half) de la feuille (rgb, alpha) d'un angle th autour de son pli.
    -> (rgb, alpha) de la feuille pliée (le rabat est posé PAR-DESSUS)"""
    L, n = _axe(side, rect)
    if half:
        x0, y0, x1, y1 = rect
        big = {'haut': (0, 0, W, y1), 'bas': (0, y0, W, H), 'gauche': (0, 0, x1, H), 'droite': (x0, 0, W, H)}[side]
        rect = tuple(float(v) for v in big)
    m = _rect_mask(rect, alpha)
    if th < 0.004 or not m.any(): return rgb, alpha
    rest_a = cv2.subtract(alpha, m)
    dq = np.array([_proj_pt(c, L, n, th) for c in _quad(rect)], np.float32)
    if th <= math.pi / 2:
        tex = rgb; k = 0.42 + 0.58 * math.cos(th)
    else:
        tex = cv2.addWeighted(dos, 0.88, rgb, 0.12, 0); k = 0.66 + 0.34 * abs(math.cos(th))
    piece = _warp(tex, m, rect, dq)
    out = rgb.copy()
    if piece is None: return out, rest_a
    pc, mk, x0, y0 = piece
    pc = cv2.convertScaleAbs(pc, alpha=k)
    hh, ww = mk.shape
    _poser(out, (pc, mk, x0, y0), ombre=0.35 * math.sin(th) if ombre and th > math.pi / 2 else 0.0, contour=True, dq=dq)
    a2 = rest_a.copy()
    reg = a2[y0:y0 + hh, x0:x0 + ww]
    reg[:] = np.maximum(reg, (mk * 255).astype(np.uint8))
    return out, a2


def _angles(p, age):
    return {k: math.radians(_keys(v, age)) for k, v in p.get('rabats', {}).items()}


def _coins(dst, src, fond, coins, age, p):
    """les quatre coins se déchirent au début : ils tombent en tournant et en pâlissant"""
    t0 = p.get('coins_t0', 0)
    u = (age - t0) / 14.0
    if u <= 0: return False
    for i, rc in enumerate(coins):
        m = _rect_mask(rc)
        dst[m > 0] = fond[m > 0]
        if u >= 1: continue
        x0, y0, x1, y1 = rc
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ang = (1 if i % 2 else -1) * 35 * u
        sc = 1 - 0.25 * u
        M = cv2.getRotationMatrix2D((cx, cy), ang, sc)
        M[1, 2] += 260 * u * u; M[0, 2] += (1 if i % 2 else -1) * 60 * u
        pc = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR)
        mk = cv2.warpAffine(m, M, (W, H)).astype(np.float32) / 255.0 * (1 - u)
        a = mk[..., None]
        dst[:] = (pc.astype(np.float32) * a + dst.astype(np.float32) * (1 - a)).astype(np.uint8)
    return True


@_fx.fx('s10_pli_sous')
def fx_pli_sous(dst, cam, age, dur, seed, p):
    src = dst.copy()
    fond = _fond(cam, p)
    rab, coins, _ = _rabats(p)
    ang = _angles(p, age)
    dos = _papier_dos()
    _ST.clear(); _ST.update(src=src, fond=fond, ang=ang, age=age)
    if p.get('mode') == 'seul':                         # plus de persos : tout s'enchaîne sur la feuille
        alpha = np.full((H, W), 255, np.uint8)
        rgb = src
        if age >= p.get('coins_t0', 0):
            for rc in coins: alpha = cv2.subtract(alpha, _rect_mask(rc))
        for side in ('droite', 'haut', 'bas', 'gauche'):
            if side in ang and ang[side] > 0.004:
                rgb, alpha = _plier(rgb, alpha, side, rab[side], ang[side], dos)
        _, _, (xL, xR, yT, yB) = _rabats(p)
        box = (xL, yT, xR, yB)
        for st in p.get('suite', ()):                   # plis suivants : demi-plans de la boîte refermée
            th = math.radians(_keys(st['cles'], age))
            if th > 0.004:
                x0, y0, x1, y1 = st.get('rect', box)
                rgb, alpha = _plier(rgb, alpha, st['cote'], (x0, y0, x1, y1), th, dos, half=True)
        env = _keys(p.get('envol', []), age)
        a = alpha
        if env > 0.002:                                 # la petite feuille pliée s'envole et tombe vers la cour
            ys, xs = np.where(alpha > 8)
            cx, cy = (xs.mean(), ys.mean()) if len(xs) else (W / 2, H / 2)
            M = cv2.getRotationMatrix2D((cx, cy), -32 * env, max(0.05, 1 - 0.9 * env))
            M[0, 2] += 0.18 * W * env; M[1, 2] += 0.55 * H * env * env - 0.10 * H * env
            rgb = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR)
            a = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR)
            a = (a.astype(np.float32) * max(0.0, min(1.0, (1.0 - env) / 0.25))).astype(np.uint8)
        af = a.astype(np.float32)[..., None] / 255.0
        dst[:] = (rgb.astype(np.float32) * af + fond.astype(np.float32) * (1 - af)).astype(np.uint8)
        return
    # ---- avec persos : rabats indépendants ; < 90° ici (sous les persos), >= 90° dans 's10_pli_sur'
    out = src.copy()
    if _coins(out, src, fond, coins, age, p): pass
    for side, rc in rab.items():
        th = ang.get(side, 0.0)
        if th > 0.004:
            m = _rect_mask(rc)
            out[m > 0] = fond[m > 0]
    for side, rc in rab.items():
        th = ang.get(side, 0.0)
        if 0.004 < th <= math.pi / 2:
            L, n = _axe(side, rc)
            dq = np.array([_proj_pt(c, L, n, th) for c in _quad(rc)], np.float32)
            piece = _warp(src, _rect_mask(rc), rc, dq)
            if piece is not None:
                pc, mk, x0, y0 = piece
                _poser(out, (cv2.convertScaleAbs(pc, alpha=0.42 + 0.58 * math.cos(th)), mk, x0, y0), contour=True, dq=dq)
    dst[:] = out


@_fx.fx('s10_pli_sur')
def fx_pli_sur(dst, cam, age, dur, seed, p):
    if p.get('mode') == 'seul': return
    src = _ST.get('src')
    if src is None or _ST.get('age') != age: return
    rab, _, _ = _rabats(p)
    ang = _ST['ang']
    dos = _papier_dos()
    for side in ('droite', 'haut', 'bas', 'gauche'):
        th = ang.get(side, 0.0)
        if th > math.pi / 2:
            rc = rab[side]
            L, n = _axe(side, rc)
            dq = np.array([_proj_pt(c, L, n, th) for c in _quad(rc)], np.float32)
            tex = cv2.addWeighted(dos, 0.88, src, 0.12, 0)
            piece = _warp(tex, _rect_mask(rc), rc, dq)
            if piece is not None:
                pc, mk, x0, y0 = piece
                _poser(dst, (cv2.convertScaleAbs(pc, alpha=0.66 + 0.34 * abs(math.cos(th))), mk, x0, y0),
                       ombre=0.35 * math.sin(th), contour=True, dq=dq)


def pliage(D, n, rabats, delay=0, **kw):
    """crée le couple d'effets du pliage pour n images. rabats = {côté: [(âge, angle°, courbe), …]} ; kw : xL, xR, yT, yB
    (fractions), coins_t0, fond (variante de décor), mode ('seul' : plus de persos), suite=[dict(cote, cles)], envol=[(âge, 0..1)]"""
    p = dict(rabats=rabats, **kw)
    e1 = D.fx('s10_pli_sous', n, 'under', delay=delay, **p)
    e2 = D.fx('s10_pli_sur', n, 'over', delay=delay, **p)
    return e1, e2


# ------------------------------------------------------------------------------------------- vitre éclatée
def _depth_pts(cam, pts, d, bg):
    from .render import depth_cam
    c2 = depth_cam(cam, d, bg)[0]
    return np.array([c2.w2s(x, y) for (x, y) in pts], np.float32)


@_fx.fx('s10_trou')
def fx_trou(dst, cam, age, dur, seed, p):
    """p: rect=(x0, x1, y0, y1) monde du carreau, d (fond), bg (dict du décor), fond (variante)"""
    x0, x1, y0, y1 = p['rect']
    d = p.get('dd', 160.0)
    r = np.random.default_rng(seed + 5)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pts = []
    n = 22
    for k in range(n):                                   # trou dentelé (étoile irrégulière inscrite dans le carreau)
        a = 2 * math.pi * k / n
        rr = (0.55 + 0.45 * r.random()) if k % 2 == 0 else (0.25 + 0.25 * r.random())
        ex, ey = math.cos(a), math.sin(a)
        sx = (x1 - x0) / 2 / max(1e-3, abs(ex)) if abs(ex) > 1e-3 else 1e9
        sy = (y1 - y0) / 2 / max(1e-3, abs(ey)) if abs(ey) > 1e-3 else 1e9
        R = min(sx, sy) * (0.98 if k % 2 == 0 else rr * 1.6)
        R = min(R, min(sx, sy))
        pts.append((cx + ex * R * (1.0 if k % 2 == 0 else 0.75), cy + ey * R * (1.0 if k % 2 == 0 else 0.75)))
    u = min(1.0, (age + 1) / 3.0)
    pts = [(cx + (x - cx) * u, cy + (y - cy) * u) for (x, y) in pts]
    sp = _depth_pts(cam, pts, d, p.get('bg'))
    fdx, fdy = p.get('fond_dx', 0.0), p.get('fond_dy', 0.0)
    if fdx or fdy:                                       # derrière la vitre : le ciel de nuit et les toits (pas le dessous du préau)
        class _C:
            def as_dict(s_):
                c = cam.as_dict(); c['cx'] += fdx; c['cy'] += fdy; return c
        fond = _fond(_C(), p)
    else:
        fond = _fond(cam, p)
    m, mx, my = gfx.poly_mask(sp, pad=2)
    if m is None: return
    h, w = m.shape
    X0, Y0, X1, Y1 = max(0, mx), max(0, my), min(W, mx + w), min(H, my + h)
    if X1 <= X0 or Y1 <= Y0: return
    mm = m[Y0 - my:Y1 - my, X0 - mx:X1 - mx].astype(np.float32)[..., None] / 255.0
    reg = dst[Y0:Y1, X0:X1]
    reg[:] = (fond[Y0:Y1, X0:X1].astype(np.float32) * mm + reg.astype(np.float32) * (1 - mm)).astype(np.uint8)
    gfx.line_mask_draw(dst, [np.vstack([sp, sp[:1]])], (235, 245, 250), width=3.0, alpha=0.85, additive=False)
    for k in range(0, len(sp), 2):                       # fissures qui partent des pointes
        a, b = sp[k], sp[k] + (sp[k] - sp.mean(0)) * 0.35
        gfx.line_mask_draw(dst, [np.array([a, b])], (235, 245, 250), width=2.0, alpha=0.6, additive=False)


# ------------------------------------------------------------------------------------------- insert vidéo
def ui_lecteur(dst, f, p):
    """lecteur de la vidéo de Sasaki. p: t, dur, vitesse ('x1' | 'x0,25' | 'pause'), prog=(début, fin) de la tête de lecture
    (0..1) sur la durée de l'effet, tc0 (s, horodatage au début), tc_rate (secondes de vidéo par seconde de film).
    Tout est en haut et tout en bas : les sous-titres « bas » (2 lignes : 776-1034 px) passent entre les deux."""
    t = p['t']; dur = max(1, p.get('dur', 60))
    mg, ln, th = 48, 110, 8
    for (x0, y0, sxn, syn) in ((mg, mg, 1, 1), (W - mg, mg, -1, 1), (mg, H - mg, 1, -1), (W - mg, H - mg, -1, -1)):
        pts = np.array([(x0, y0), (x0 + sxn * ln, y0), (x0 + sxn * ln, y0 + syn * th), (x0 + sxn * th, y0 + syn * th),
                        (x0 + sxn * th, y0 + syn * ln), (x0, y0 + syn * ln)], np.float32)
        gfx.fill_poly(dst, pts + 3, (0, 0, 0), 0.45)
        gfx.fill_poly(dst, pts, (244, 244, 244), 0.92)
    tc = p.get('tc0', 34.0) + t / 30.0 * p.get('tc_rate', 1.0)
    if p.get('vitesse') == 'pause' or (f // 15) % 2 == 0: _ui.cv2_disc(dst, 120, 120, 19, (40, 40, 255), 1.0)
    _ui.put_text(dst, f"REC  00:{int(tc) // 60:02d}:{int(tc) % 60:02d}", 154, 120, 'mono', 50, '#ffffff', stroke=4, stroke_fill='#000000',
                 anchor='lm')
    # barre de lecture tout en bas
    y = H - 30
    x0, x1 = 190, W - 190
    gfx.fill_poly(dst, _ui.rrect(x0, y - 5, x1, y + 5, 5), (0, 0, 0), 0.5)
    gfx.fill_poly(dst, _ui.rrect(x0, y - 4, x1, y + 4, 4), (150, 150, 150), 0.9)
    pr0, pr1 = p.get('prog', (0.3, 0.4))
    u = pr0 + (pr1 - pr0) * min(1.0, t / dur)
    xp = x0 + (x1 - x0) * u
    gfx.fill_poly(dst, _ui.rrect(x0, y - 4, xp, y + 4, 4), (60, 60, 240), 1.0)
    _ui.cv2_disc(dst, xp, y, 13, (255, 255, 255), 1.0)
    # pastille de vitesse en haut à droite
    v = p.get('vitesse', 'x1')
    size = 54
    lab = 'PAUSE' if v == 'pause' else ('▶  x1' if v == 'x1' else f'▶  {v}')
    col = '#ffffff' if v == 'x1' else '#ffd23c'
    ic = 46 if v == 'pause' else 0
    w = _ui.text_w(lab, 'montbold', size) + 56 + ic
    bx1 = W - 190; bx0 = bx1 - w; by0 = 78; by1 = by0 + 84
    gfx.fill_poly(dst, _ui.rrect(bx0, by0, bx1, by1, 18), (16, 14, 14), 0.8)
    if v == 'pause':                                       # deux barres dessinées (le glyphe n'existe pas dans la police)
        for k in range(2):
            xb = bx0 + 28 + k * 20
            gfx.fill_poly(dst, np.array([(xb, by0 + 22), (xb + 12, by0 + 22), (xb + 12, by1 - 22), (xb, by1 - 22)], np.float32),
                          gfx.hexc(col), 1.0)
    _ui.put_text(dst, lab, bx0 + 28 + ic, (by0 + by1) / 2, 'montbold', size, col, anchor='lm')


_ui.UI['s10_lecteur'] = ui_lecteur


@_fx.fx('s10_cercle')
def fx_cercle(dst, cam, age, dur, seed, p):
    """cercle rouge au feutre autour de (x, y) monde, rayon r (px écran), tracé en `trace` images (1,15 tour)"""
    x, y = cam.w2s(p['x'], p['y'])
    r = p.get('r', 80.0)
    u = min(1.0, (age + 1) / max(1, p.get('trace', 8)))
    rng = np.random.default_rng(seed + 31)
    a0 = math.radians(p.get('a0', 120.0))
    tot = 2 * math.pi * 1.18 * _ease(u, 'out')
    nseg = max(3, int(72 * tot / (2 * math.pi)))
    ph = rng.random() * 6
    pts = []
    for k in range(nseg + 1):
        a = a0 - tot * k / nseg
        rr = r * (1.0 + 0.06 * math.sin(3 * a + ph) + 0.05 * k / max(1, nseg))
        pts.append((x + math.cos(a) * rr * 1.12, y - math.sin(a) * rr * 0.92))
    pts = np.array(pts, np.float32)
    gfx.line_mask_draw(dst, [pts], (0, 0, 0), width=p.get('w', 11) + 6, alpha=0.55, additive=False)
    gfx.line_mask_draw(dst, [pts], hexc(p.get('color', '#ff2b2b')), width=p.get('w', 11), alpha=1.0, additive=False)


@_fx.fx('s10_viseur')
def fx_viseur(dst, cam, age, dur, seed, p):
    """viseur rouge sur la cible (x, y, r monde) + rayon de visée depuis (ex, ey) ; apparition qui se resserre en 4 images"""
    x, y = cam.w2s(p['x'], p['y'])
    R = p.get('r', 20.0) * cam.z
    u = min(1.0, (age + 1) / 4.0)
    R = R * (1.8 - 0.8 * _ease(u, 'out'))
    al = min(1.0, (dur - age) / 3.0)
    col = hexc('#ff2626')
    if 'ex' in p:
        ex, ey = cam.w2s(p['ex'], p['ey'])
        gfx.line_mask_draw(dst, [np.array([(ex, ey), (x, y)], np.float32)], col, width=3.0, alpha=0.55 * al, additive=False)
        gfx.line_mask_draw(dst, [np.array([(ex, ey), (x, y)], np.float32)], (180, 200, 255), width=1.0, alpha=0.7 * al, additive=True)
        gfx.glow(dst, ex, ey, 18, color=col, gain=0.8 * al)
    segs = []
    c = R * 0.42
    for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        cxp, cyp = x + sx_ * R, y + sy_ * R
        segs.append(np.array([(cxp - sx_ * c, cyp), (cxp, cyp), (cxp, cyp - sy_ * c)], np.float32))
    segs += [np.array([(x - R * 0.35, y), (x + R * 0.35, y)], np.float32), np.array([(x, y - R * 0.35), (x, y + R * 0.35)], np.float32)]
    gfx.line_mask_draw(dst, segs, (0, 0, 0), width=8.0, alpha=0.5 * al, additive=False)
    gfx.line_mask_draw(dst, segs, col, width=5.0, alpha=al, additive=False)
    if (age // 4) % 2 == 0: _ui.cv2_disc(dst, x, y, 5, col, al)


# ------------------------------------------------------------------------------------------- le plan au tableau
def _board(cam, p):
    B = di.TABLEAUX[p.get('vue', 'bienvenue')]
    pts = [(B['x0'], B['y1']), (B['x1'], B['y1']), (B['x1'], B['y0']), (B['x0'], B['y0'])]
    return _depth_pts(cam, pts, B['d'], p.get('bg')), B


def tete_craie(texte, u, taille=None, vue='bienvenue', police='Bangers-Regular.ttf'):
    """position monde (x, y) de la tête d'écriture de di.tableau à l'avancement u (0..1)"""
    B = di.TABLEAUX[vue]
    t = di._tab_tex(vue, texte, taille, '#f4f2ea', police)
    k = t['k']
    tot = sum(sp[4] for sp in t['spans']) or 1
    left = u * tot
    for (Y0, Y1, X0, X1, nch) in t['spans']:
        if left <= nch or (Y0, Y1, X0, X1, nch) == t['spans'][-1]:
            fr = min(1.0, left / max(1, nch))
            return B['x0'] + (X0 + (X1 - X0) * fr) / k, B['y1'] - (Y0 + Y1) / 2.0 / k
        left -= nch
    return (B['x0'] + B['x1']) / 2, (B['y0'] + B['y1']) / 2


@_fx.fx('s10_craie')
def fx_craie(dst, cam, age, dur, seed, p):
    """éclair vert du doigt (fx, fy monde, plan des persos) à la tête d'écriture (texte, debut, duree de di.tableau)"""
    n = max(1, p['duree'])
    u = (age - p.get('debut', 0)) / n
    if u < 0 or u > 1.02: return
    hx, hy = tete_craie(p['texte'], min(1.0, u), p.get('taille'))
    B = di.TABLEAUX['bienvenue']
    tx, ty = _depth_pts(cam, [(hx, hy)], B['d'], p.get('bg'))[0]
    fx_, fy_ = cam.w2s(p['fx'], p['fy'])
    rng = np.random.default_rng(seed * 7 + age)
    for k in range(2):
        pts = [(fx_, fy_)]
        m = 9
        for i in range(1, m):
            v = i / m
            px = fx_ + (tx - fx_) * v; py = fy_ + (ty - fy_) * v
            nx, ny = -(ty - fy_), (tx - fx_)
            nl = math.hypot(nx, ny) or 1
            j = rng.normal(0, 16) * math.sin(math.pi * v)
            pts.append((px + nx / nl * j, py + ny / nl * j))
        pts.append((tx, ty))
        pts = np.array(pts, np.float32)
        gfx.line_mask_draw(dst, [pts], hexc('#3cff9a'), width=7.0 - 3 * k, alpha=0.55, blur=2.0, additive=True)
        gfx.line_mask_draw(dst, [pts], (235, 255, 240), width=2.5 - k, alpha=0.95, additive=True)
    gfx.glow(dst, tx, ty, 26, color=hexc('#3cff9a'), gain=0.9)
    gfx.glow(dst, fx_, fy_, 20, color=hexc('#3cff9a'), gain=0.7)


@_fx.fx('s10_mur')
def fx_mur(dst, cam, age, dur, seed, p):
    """« Metallix est en train d'écrire… » puis son message, sur le tableau. p: t_msg (âge du message), texte, bg"""
    q, B = _board(cam, p)
    x0, y0 = q[:, 0].min(), q[:, 1].min(); x1, y1 = q[:, 0].max(), q[:, 1].max()
    bw, bh = x1 - x0, y1 - y0
    k_dim = min(1.0, (age + 1) / 6.0)                    # le tableau s'assombrit en rouge (la craie s'éteint)
    gfx.fill_poly(dst, q, (14, 6, 40), 0.62 * k_dim)
    if (age % 9) < 2:                                    # lignes de balayage qui glitchent
        yy = y0 + (age * 37 % max(1, int(bh)))
        gfx.fill_poly(dst, np.array([(x0, yy), (x1, yy), (x1, yy + bh * 0.05), (x0, yy + bh * 0.05)], np.float32), (40, 30, 230), 0.5)
    tm = p.get('t_msg', 30)
    if age < tm:
        sz = int(bh * 0.16)
        cx = (x0 + x1) / 2
        lab = 'Metallix est en train d’écrire…'
        tw = _ui.text_w(lab, 'monts', sz)
        while tw > bw * 0.80 and sz > 14:
            sz -= 2; tw = _ui.text_w(lab, 'monts', sz)
        dx0 = cx - (tw + 3 * sz * 0.75) / 2
        yb = (y0 + y1) / 2
        for i in range(3):
            ph = ((age / 18.0) - i * 0.18) % 1.0
            jump = max(0.0, math.sin(ph * 2 * math.pi)) * sz * 0.25
            _ui.cv2_disc(dst, dx0 + i * sz * 0.62 + sz * 0.2, yb - jump, sz * 0.2, (60, 60, 255), 1.0)
        _ui.put_text(dst, lab, dx0 + 3 * sz * 0.62 + sz * 0.3, yb, 'monts', sz, '#ffd0d0', anchor='lm', stroke=3, stroke_fill='#200000')
        return
    a = age - tm
    lines = p.get('texte', "J'ai lu le plan.\nIl est mignon.").split('\n')
    n_ch = sum(len(l) for l in lines)
    shown = min(n_ch, int(a * p.get('cps', 2.2)) + 1)
    sz = int(bh * 0.30)
    while max(_ui.text_w(l, 'vt', sz) for l in lines) > bw * 0.86 and sz > 16: sz -= 2
    yy = (y0 + y1) / 2 - sz * 0.62 * len(lines) + sz * 0.1
    left = shown
    for l in lines:
        s = l[:max(0, left)]; left -= len(l)
        if s:
            xl = (x0 + x1) / 2 - _ui.text_w(l, 'vt', sz) / 2
            _ui.glitch_text(dst, s, xl, yy, fname='vt', size=sz, fill='#ff3030', f=age, amt=0.8 if a < 40 else 0.35, seed=seed,
                            anchor='l', spacing=2, ghost='#ffffff')
        yy += sz * 1.15
    gfx.glow(dst, (x0 + x1) / 2, (y0 + y1) / 2, bw * 0.45, bh * 0.4, color=(30, 30, 255), gain=0.25)


# ------------------------------------------------------------------------------------------- l'image de la Darkymobile
def darkymobile_pm(k=6):
    """Darkymobile = soucoupe_avec_darky (catalogue de Darky : r10_1 puis r12_0 décalé de (0, 11), dôme à x+5),
    agrandie au plus proche voisin -> BGRA prémultiplié"""
    key = ('dkm', k)
    t = _TEX.get(key)
    if t is not None: return t
    dk = catalog.get('darky')
    dome = dk.crop('r10_1'); sou = dk.crop('r12_0')
    Hc = sou.shape[0] + 11; Wc = max(sou.shape[1], dome.shape[1] + 5)
    c = np.zeros((Hc, Wc, 4), np.uint8)

    def over(src, x0, y0):
        a = src[..., 3:4] / 255.0
        reg = c[y0:y0 + src.shape[0], x0:x0 + src.shape[1]]
        reg[..., :3] = (src[..., :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8)
        reg[..., 3] = np.maximum(reg[..., 3], src[..., 3])
    over(dome, 5, 0)
    over(sou, 0, 11)
    c = cv2.resize(c, (Wc * k, Hc * k), interpolation=cv2.INTER_NEAREST)
    al = c[..., 3:4].astype(np.float32) / 255.0
    pm = np.empty_like(c)
    pm[..., :3] = (c[..., [2, 1, 0]].astype(np.float32) * al).astype(np.uint8)
    pm[..., 3] = c[..., 3]
    _TEX[key] = pm
    return pm


def ui_image(dst, f, p):
    """message de Darky + image jointe (la Darkymobile) ; claque en 4 images. p: t, dur, x, y (coin haut-gauche), fichier"""
    t = p['t']; dur = p.get('dur', 40)
    k = _ease(min(1.0, (t + 1) / 4.0), 'back')
    ko = min(1.0, max(0.0, (dur - t) / 3.0))
    if ko <= 0.01: return
    pm = darkymobile_pm(p.get('k', 7))
    ih, iw = pm.shape[:2]
    pad = 26; av = 86
    fichier = p.get('fichier', 'darkymobile_v3_FINAL.png')
    w_tete = pad + av + 20 + _ui.text_w('Darky', 'mont', 42) + 18 + _ui.text_w("aujourd'hui à 21:47", 'monts', 26) + pad
    w_msg = pad + av + 20 + _ui.text_w('la bête est prête.', 'monts', 34) + pad
    w = max(iw + 2 * pad + 40, w_tete, w_msg, _ui.text_w(fichier, 'monts', 30) + 2 * pad)   # le texte tient dans la carte
    h = av + ih + 3 * pad + 80
    x0 = p.get('x', W * 0.52); y0 = p.get('y', H * 0.10)
    cx, cy = x0 + w / 2, y0 + h / 2
    s = 0.6 + 0.4 * k
    X0, Y0 = cx - w / 2 * s, cy - h / 2 * s
    gfx.fill_poly(dst, _ui.rrect(X0 + 8, Y0 + 10, X0 + w * s + 8, Y0 + h * s + 10, 20), (0, 0, 0), 0.35 * ko)
    gfx.fill_poly(dst, _ui.rrect(X0, Y0, X0 + w * s, Y0 + h * s, 20), hexc(_ui.KIT['card']), 0.96 * ko)
    if s < 0.98: return
    rcol = _ui.ROLES.get(_ui.role_of('darky'), ('', '#99aab5'))[1]
    _ui.cv2_disc(dst, X0 + pad + av / 2, Y0 + pad + av / 2, av / 2 + 4, hexc(rcol), ko)
    _ui.over_pm(dst, _ui.avatar_pm('darky', av, _ui.KIT['card2']), int(X0 + pad), int(Y0 + pad), ko)
    _ui.put_text(dst, 'Darky', X0 + pad + av + 20, Y0 + pad + 8, 'mont', 42, rcol, alpha=ko)
    _ui.put_text(dst, "aujourd'hui à 21:47", X0 + pad + av + 20 + _ui.text_w('Darky', 'mont', 42) + 18, Y0 + pad + 20, 'monts', 26,
                 _ui.KIT['muted'], alpha=ko)
    _ui.put_text(dst, 'la bête est prête.', X0 + pad + av + 20, Y0 + pad + 58, 'monts', 34, _ui.KIT['text'], alpha=ko)
    iy = Y0 + av + 2 * pad
    gfx.fill_poly(dst, _ui.rrect(X0 + pad, iy, X0 + w - pad, iy + ih + 40, 14), (52, 40, 34), ko)
    gfx.glow(dst, X0 + w / 2, iy + ih / 2 + 20, iw * 0.6, ih * 0.5, color=(120, 200, 255), gain=0.35 * ko)
    _ui.over_pm(dst, pm, int(X0 + w / 2 - iw / 2), int(iy + 20), ko)
    _ui.put_text(dst, fichier, X0 + pad, iy + ih + 54, 'monts', 30, '#00a8fc', alpha=ko)


_ui.UI['s10_image'] = ui_image


@_fx.fx('s10_halo')
def fx_halo(dst, cam, age, dur, seed, p):
    """halo orange (~2 H) derrière la victime : monte en 1 image, décroît sur la durée"""
    x, y = cam.w2s(p['x'], p['y'])
    r = p.get('r', 40.0) * cam.z
    a = (1.0 - age / max(1, dur)) ** 1.4
    gfx.glow(dst, x, y, r, color=hexc('#ff8a1e'), gain=1.1 * a)
    gfx.glow(dst, x, y, r * 0.45, color=hexc('#fff0b0'), gain=0.8 * a)
