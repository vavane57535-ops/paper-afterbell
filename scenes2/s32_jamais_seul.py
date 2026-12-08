"""s32 — « Tu n'as jamais été seul » (#0–42) : Super Evan, seul dans l'espace profond, voit monter vers lui un torrent de
lumières colorées : devant l'école en ruine, Chann (main levée, relais secondaire de l'anti-raid à côté d'elle), Darky,
Sasaki et les membres qui sortent des maisons lèvent la main ; les anciens membres répondent ; le compteur « Membres en
ligne » monte (9 -> 63) ; l'aura d'Evan se stabilise ; souvenir du Maître ; le sourire et la larme ; narration ; la
surcharge est coupée (« Autodestruction interrompue. ») ; sphère bleue et dorée entre ses mains ; par le dispositif, il
parle à Ashura qui se bat contre Chronox (cristal) dans la cour : « Changement de plan. » … « Envoie-le-moi. »

Lieux : espace (profond) -> cour (ruine, crépuscule) -> espace -> memoire (flash du Maître) -> espace -> cour -> espace.
Musique imposée : assets/music/film2/dont_lose_hope.mp3, reprise là où s31 s'arrête (MUS_DEBUT_S) ; le « très fort » (48 s)
tombe sur #6 (tous les membres lèvent la main : l'énergie part vers Evan) — la scène se recale seule si MUS_DEBUT_S change.
Membres FPE (sans planche) : planches de figurants fond1..fond6 assombries / reteintées, au second plan, + avatars ronds
dans les lumières. Gros plans émus d'Evan (#23–25) : portraits r103_* d'evan2 recolorés en or (peau « s32_or »).

  python3 -I scenes2/s32_jamais_seul.py [build | png [images…]]   -> out/film2/s32.mp4
"""
import os, sys, math, colorsys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(0, ICI)
import numpy as np
import cv2
from engine import kit, film2, combat2, decor2, ui, sprites
from engine import fx as _fx, fx2 as X2
from engine.gfx import W, H, fill_poly, line_mask_draw, over_pm, hexc
from engine.camera import Cam
from engine.director import ease
import s33_s36_commun as K

FPS = 30
MUS = 'assets/music/film2/dont_lose_hope.mp3'
# Point d'arrêt de s31 dans dont_lose_hope.mp3 (secondes). scenes2/s31_pardon.py n'existait pas quand s32 a été écrite :
# calcul d'après le bloc s31 (structure.md § 6) et ses battements. La musique y part à 0 « au moment où il fait noir »
# (mots de l'utilisateur, demandes.md) = s31 #28 : #28 noir 2,0 s + #29 « Merci d'avoir été là. » 2,3 s + #30 silence
# 4 s + #31 lumière de Chann 3 s + #32 « ...Chann ? » 1,8 s + #33–35 trois lumières 4,5 s + #36 visages 4 s + #37 2 s
# + #38 l'obscurité se dissipe 3 s ≈ 26,6 s.  -> À AJUSTER À L'ASSEMBLAGE si s31 s'arrête ailleurs.
MUS_DEBUT_S = 27.0
FORT_S = 48.0                   # début du « très fort » de dont_lose_hope (beats.json) -> sur #6
XC = -560.0                     # cour : Chann devant l'aile gauche de l'école (école x −700..700, d = 560)
XA, XX = -40.0, 120.0           # cour : Ashura et Chronox (même endroit qu'au début de s33)
CIEL = (XC + 260.0, 1700.0, 0.0)   # point du ciel où convergent les lumières de la cour
COULEURS = ('#7fd8ff', '#ffd36a', '#ff8ad8', '#8affb0', '#b49cff', '#ffffff', '#ffa45a', '#6ab8ff', '#ff6b8a', '#c8ff6a')
AVATARS = ('chann', 'darky', 'sasaki', 'itsu', 'fond1', 'fond2', 'fond3', 'fond4', 'fond5', 'fond6')


# ================================================================================================ peau dorée des portraits
def _peau_or():
    """bleus de la fourrure d'evan2 (portraits r103_*) -> or de Super Evan ; yeux verts -> rouges"""
    pts = [(0.25, (120, 54, 4)), (0.36, (178, 94, 10)), (0.58, (228, 152, 26)), (0.72, (250, 198, 48)), (0.90, (255, 236, 140)),
           (1.0, (255, 250, 214))]

    def ramp(v):
        if v <= pts[0][0]: return pts[0][1]
        for (a0, c0), (a1, c1) in zip(pts, pts[1:]):
            if v <= a1:
                u = (v - a0) / (a1 - a0)
                return tuple(int(round(c0[i] + (c1[i] - c0[i]) * u)) for i in range(3))
        return pts[-1][1]
    sh = sprites.sheet('evan2'); m = {}
    for g in ('r103_0', 'r103_7', 'r103_12'):
        im = sh.frame(g, sh.faces).rgba
        for c in np.unique(im[im[..., 3] > 0][:, :3], axis=0):
            r, gg, b = (int(v) for v in c)
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, gg / 255.0, b / 255.0)
            if 195 <= h * 360 <= 248 and s >= 0.5: m[(r, gg, b)] = ramp(v)
            elif 120 <= h * 360 <= 150 and s >= 0.8: m[(r, gg, b)] = (196, 26, 34)
    return m


sprites.SKINS['s32_or'] = _peau_or()


# ================================================================================================ effets de la scène
_DC = {}


def _proj(cam, x, y, d):
    """(x, y) monde à la profondeur d -> écran (sx, sy, échelle)"""
    if not d: return cam.w2s(x, y) + (cam.z,)
    s = cam.z * 300.0 / (300.0 + max(float(d), -250.0))
    c2 = Cam(cam.cx, cam.hc + (cam.cy - cam.hc) * cam.z / s, s, cam.roll, cam.hc, cam.shx, cam.shy)
    return c2.w2s(x, y) + (s,)


def _ecran_add(dst, X0, Y0, img):
    """ajoute img (float, BGR 0..255) en mode « écran » dans dst à (X0, Y0)"""
    h, w = img.shape[:2]
    x0, y0 = max(0, X0), max(0, Y0); x1, y1 = min(dst.shape[1], X0 + w), min(dst.shape[0], Y0 + h)
    if x1 <= x0 or y1 <= y0: return
    s = np.clip(img[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0], 0, 255)
    d = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (d + s * (1.0 - d / 255.0)).astype(np.uint8)


@_fx.fx('r_s32_flot')
def _flot(dst, cam, age, dur, seed, p):
    """TORRENT DE LUMIÈRES : n petites lumières colorées qui filent des sources vers la cible (courbes, ondulation,
    scintillement), le front avance depuis les sources au départ. mode='orbite' : elles tournent autour de la cible.
    p : src=[(x, y, d)…], cible=(x, y, d), n, duree_vol (images de la source à la cible), courbe, ecart, taille ⏱,
        debit ⏱ (0..1 de n), alpha ⏱, avatars (nb de lumières qui portent un visage), r (orbite), cote ('avant'|'arriere'|None)"""
    age = float(age)
    al = float(X2._kf(p, 'alpha', age, 1.0)) * X2._env(age, dur, float(p.get('fi', 8.0)), float(p.get('fo', 10.0)))
    if al <= 0.01: return
    n = int(p.get('n', 200)); deb = max(0.0, min(1.0, float(X2._kf(p, 'debit', age, 1.0))))
    m = int(round(n * deb))
    if m <= 0: return
    rs = np.random.RandomState(int(p.get('graine', 32)))
    hh = rs.rand(n); vv = 0.75 + 0.5 * rs.rand(n); lat = rs.randn(n); ph = rs.rand(n) * 6.28; ci = rs.randint(0, len(COULEURS), n)
    tl = 0.6 + 0.8 * rs.rand(n)
    i = np.arange(m)
    tx, ty, td = p['cible']
    taille = float(X2._kf(p, 'taille', age, 1.6))
    orb = p.get('mode') == 'orbite'
    am = age + float(p.get('avance', 0.0))                               # avance : le flot est déjà établi au début du plan

    if orb:
        R = float(p.get('r', 60.0))
        rr = R * (0.55 + 0.45 * tl[i] / 1.4)

        def pos(ag):
            ang = ph[i] + ag * 0.018 * vv[i] * (1 + 0.4 * lat[i] ** 2) ** 0.5
            return (tx + np.cos(ang) * rr, ty + np.sin(ang) * rr * 0.34 + lat[i] * 6.0,
                    np.full(m, float(td)) + np.sin(ang) * float(p.get('prof', 40.0)), ang)
        X, Y, Dd, ang = pos(am)
        Xp, Yp, _, _ = pos(am - 5.0)
        vis = np.ones(m, bool)
        cote = p.get('cote')
        if cote == 'avant': vis = np.sin(ang) < 0
        elif cote == 'arriere': vis = np.sin(ang) >= 0
        fade = np.ones(m); trace = np.ones(m, bool)
    else:
        src = p['src']; k = len(src)
        S = np.array([src[j % k] for j in i], np.float64)
        T = float(p.get('duree_vol', 90.0))
        a0 = hh[i] * T                                                   # instant de départ de chaque lumière
        cx_ = (S[:, 0] + tx) / 2
        cy_ = (S[:, 1] + ty) / 2
        dx, dy = tx - S[:, 0], ty - S[:, 1]
        L = np.hypot(dx, dy) + 1e-6
        nx, ny = -dy / L, dx / L
        cb = float(p.get('courbe', 0.25)) * L
        Cx = cx_ + nx * cb * (0.6 + 0.8 * hh[i]); Cy = cy_ + ny * cb * (0.6 + 0.8 * hh[i])
        ec = float(p.get('ecart', 30.0))

        def pos(ag):
            u = ((ag - a0) / (T * vv[i])) % 1.0
            e = ec * lat[i] * np.sin(np.pi * u)
            w = np.sin(ag * 0.06 + ph[i]) * ec * 0.35 * np.sin(np.pi * u)
            return ((1 - u) ** 2 * S[:, 0] + 2 * u * (1 - u) * Cx + u ** 2 * tx + nx * (e + w),
                    (1 - u) ** 2 * S[:, 1] + 2 * u * (1 - u) * Cy + u ** 2 * ty + ny * (e + w),
                    (1 - u) * S[:, 2] + u * td, u)
        X, Y, Dd, u = pos(am)
        Xp, Yp, _, up = pos(am - 5.0)
        vis = am >= a0
        trace = up < u                                                   # pas de traînée quand la lumière vient de repartir
        fade = np.clip(u / 0.08, 0, 1) * np.clip((1 - u) / 0.12, 0, 1)
    tw = 0.65 + 0.35 * np.sin(age * 0.33 + ph[i] * 3.0)
    pts = []
    for j in range(m):
        if not vis[j] or fade[j] <= 0.02: continue
        sx, sy, sc = _proj(cam, X[j], Y[j], Dd[j])
        if -60 < sx < W + 60 and -60 < sy < H + 60:
            px_, py_, _ = _proj(cam, Xp[j], Yp[j], Dd[j]) if trace[j] else (sx, sy, sc)
            r = max(1.6, min(14.0, taille * tl[j] * (1.6 + sc * 0.35)))
            lt = float(np.hypot(px_ - sx, py_ - sy)); lmax = 8.0 + 5.0 * r              # traînée courte : une comète, pas un trait
            if lt > lmax: px_, py_ = sx + (px_ - sx) * lmax / lt, sy + (py_ - sy) * lmax / lt
            pts.append((sx, sy, r, fade[j] * tw[j], ci[j], j, px_, py_))
    if not pts: return
    xs = [q[0] for q in pts] + [q[6] for q in pts]; ys = [q[1] for q in pts] + [q[7] for q in pts]
    pad = 110                                                           # > 3 σ du grand halo : pas de bord de rectangle
    X0, Y0 = int(max(0, min(xs) - pad)), int(max(0, min(ys) - pad)); X1, Y1 = int(min(W, max(xs) + pad)), int(min(H, max(ys) + pad))
    if X1 <= X0 or Y1 <= Y0: return
    q = 2
    bw, bh = (X1 - X0) // q + 1, (Y1 - Y0) // q + 1
    buf = np.zeros((bh, bw, 3), np.float32)
    cols = [np.array(hexc(c), np.float32) for c in COULEURS]
    for sx, sy, r, a, c, j, px_, py_ in pts:
        col = cols[c] * (a * al)
        c4 = (int((sx - X0) / q * 4), int((sy - Y0) / q * 4))
        cv2.line(buf, (int((px_ - X0) / q * 4), int((py_ - Y0) / q * 4)), c4, tuple(float(v) * 0.55 for v in col),
                 max(1, int(r * 1.1 / q)), cv2.LINE_AA, 2)                # traînée
        cv2.circle(buf, c4, max(1, int(r / q * 4)), tuple(float(v) for v in col), -1, cv2.LINE_AA, 2)
    core = buf
    halo = cv2.GaussianBlur(buf, (0, 0), 5.0)
    big = cv2.GaussianBlur(buf, (0, 0), 16.0)
    out = core * 0.9 + halo * 2.4 + big * 3.0
    out = cv2.resize(out, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_LINEAR)
    _ecran_add(dst, X0, Y0, out)
    # cœurs blancs nets
    for sx, sy, r, a, c, j, _x, _y in pts:
        if a * al > 0.35:
            cv2.circle(dst, (int(sx * 4), int(sy * 4)), max(1, int(r * 0.45 * 4)), (255, 255, 255), -1, cv2.LINE_AA, 2)
    # quelques lumières portent un visage (avatar rond)
    nav = int(p.get('avatars', 0))
    for sx, sy, r, a, c, j, _x, _y in pts:
        if j >= nav or a * al < 0.25: continue
        dpx = int(max(18, min(70, r * 7.0)))
        X2._sglow(dst, sx, sy, dpx * 1.1, None, X2._c3(COULEURS[c]), 0.55 * a * al, p=1.6)
        pm = ui.avatar_pm(AVATARS[j % len(AVATARS)], dpx, '#1e1f22')
        over_pm(dst, pm, int(sx - dpx / 2), int(sy - dpx / 2), opacity=min(1.0, a * al * 1.2))
        cv2.circle(dst, (int(sx * 4), int(sy * 4)), int((dpx / 2 + 2) * 4), tuple(float(v) for v in cols[c]), 8, cv2.LINE_AA, 2)


@_fx.fx('r_s32_relais')
def _relais(dst, cam, age, dur, seed, p):
    """RELAIS SECONDAIRE DE L'ANTI-RAID posé au sol : socle de métal, mât, noyau de cristal cyan qui pulse, anneaux.
    p : x, d, actif ⏱ (0..1), alpha"""
    al = float(p.get('alpha', 1.0))
    if al <= 0.02: return
    age = float(age); x = float(p['x']); d = 0.0; act = float(X2._kf(p, 'actif', age, 1.0))   # p['d'] : le rendu donne déjà la caméra de profondeur

    def P(u, v): return _proj(cam, x + u, v, d)[:2]

    def R(u0, v0, u1, v1): return np.array([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], np.float32)
    s = _proj(cam, x, 0, d)[2]
    fill_poly(dst, R(-9, 0, 9, 7), hexc('#2b3038'), al)
    fill_poly(dst, R(-9, 6, 9, 7.5), hexc('#596270'), al)
    fill_poly(dst, R(-6.5, 7, 6.5, 12), hexc('#3a414c'), al)
    fill_poly(dst, R(-1.4, 12, 1.4, 27), hexc('#4a525e'), al)
    for k in (-5.0, 5.0):
        fill_poly(dst, R(k - 0.9, 1.5, k + 0.9, 5), hexc('#22e0ff'), al * (0.4 + 0.6 * act))
    pu = 0.75 + 0.25 * math.sin(age * 0.23) + 0.1 * math.sin(age * 0.71)
    cx, cy = P(0, 31)
    cy3 = X2._c3('cyan')
    X2._sglow(dst, cx, cy, 16 * s, None, cy3, 0.55 * al * act * pu, p=1.5)
    dia = np.array([P(0, 36.5), P(3.2, 31), P(0, 25.5), P(-3.2, 31)], np.float32)
    fill_poly(dst, dia, hexc('#bff6ff'), al)
    X2._sglow(dst, cx, cy, 4.5 * s, 6.5 * s, (255, 255, 255), 0.9 * al * act * pu, p=1.3)
    for kk in range(2):
        ph = (age * 0.025 + kk * 0.5) % 1.0
        rr = (6 + 26 * ph) * s
        a = np.linspace(0, 2 * math.pi, 49)
        pts = np.stack([cx + np.cos(a) * rr, cy + np.sin(a) * rr * 0.3], 1).astype(np.float32)
        line_mask_draw(dst, [pts], tuple(float(v) for v in cy3), width=max(1.2, 0.35 * s), alpha=0.6 * al * act * (1 - ph), blur=1.0)


@_fx.fx('r_s32_mesures')
def _mesures(dst, cam, age, dur, seed, p):
    """ÉCRAN DE MESURES de Sasaki (hologramme, sans texte) : barres d'énergie qui montent, courbe, jauge.
    p : x, y (centre), d, w, h, niveau ⏱ (0..1), alpha"""
    age = float(age)
    al = float(p.get('alpha', 1.0)) * X2._env(age, dur, 6.0, 5.0)
    if al <= 0.02: return
    x, y, d = float(p['x']), float(p['y']), 0.0; w, h = float(p.get('w', 30.0)), float(p.get('h', 18.0))     # p['d'] : caméra déjà en profondeur
    niv = max(0.0, min(1.0, float(X2._kf(p, 'niveau', age, 0.5))))
    (x0, y0, s) = _proj(cam, x - w / 2, y + h / 2, d); (x1, y1, _) = _proj(cam, x + w / 2, y - h / 2, d)
    c = X2._c3('cyan'); cc = tuple(float(v) for v in c)
    rect = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32)
    X2._sglow(dst, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.7, (y1 - y0) * 0.9, c, 0.18 * al, p=1.4)
    fill_poly(dst, rect, cc, 0.14 * al, additive=True)
    line_mask_draw(dst, [np.vstack([rect, rect[:1]])], cc, width=max(1.5, 0.3 * s), alpha=0.85 * al, blur=1.0)
    nb = 9
    for k in range(nb):
        hk = niv * (0.55 + 0.45 * abs(math.sin(k * 1.7 + age * 0.12))) * (0.6 + 0.4 * (k + 1) / nb)
        bx0 = x0 + (x1 - x0) * (0.06 + 0.5 * k / nb); bx1 = bx0 + (x1 - x0) * 0.04
        by1 = y1 - (y1 - y0) * 0.1; by0 = by1 - (y1 - y0) * 0.75 * hk
        col = (120.0, 255.0, 140.0) if hk > 0.6 else cc
        fill_poly(dst, np.array([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], np.float32), col, 0.85 * al)
    t = np.linspace(0.0, 1.0, 30)
    wy = y1 - (y1 - y0) * (0.15 + 0.7 * niv * t ** 1.3) + (y1 - y0) * 0.05 * np.sin(t * 17 + age * 0.3)
    wx = x0 + (x1 - x0) * (0.62 + 0.33 * t)
    line_mask_draw(dst, [np.stack([wx, wy], 1).astype(np.float32)], (255, 255, 255), width=max(1.0, 0.22 * s), alpha=0.8 * al, blur=0.0)


@_fx.fx('r_s32_larme')
def _larme(dst, cam, age, dur, seed, p):
    """UNE LARME qui perle au coin de l'œil puis glisse sur la joue (reflet de la lumière, trace humide).
    p : x, y (coin de l'œil, monde), d, long (glissade, unités), taille"""
    age = float(age)
    x, y = float(p['x']), float(p['y']); L = float(p.get('long', 9.0)); t0 = float(p.get('perle', 26.0))
    u = 0.0 if age < t0 else ease(min(1.0, (age - t0) / max(1.0, dur - t0 - 8)), 'io')
    gonfle = min(1.0, age / t0)
    al = X2._env(age, dur, 3.0, 6.0)
    if al <= 0.02: return
    sx, sy, s = _proj(cam, x, y - L * u, 0.0)
    hx, hy, _ = _proj(cam, x, y, 0.0)
    r = float(p.get('taille', 0.9)) * s * (0.55 + 0.45 * gonfle)
    if u > 0.02:
        line_mask_draw(dst, [np.array([(hx, hy), (sx, sy - r * 0.6)], np.float32)], (255, 246, 230), width=max(1.2, r * 0.5),
                       alpha=0.45 * al, blur=1.0)
    X2._sglow(dst, sx, sy, r * 3.0, None, (255, 240, 220), 0.35 * al, p=1.6)
    pts = np.array([(sx + math.cos(a) * r * 0.85, sy + math.sin(a) * r * (1.0 if math.sin(a) > 0 else 1.4) - (r * 0.5 if math.sin(a) < 0 else 0))
                    for a in np.linspace(0, 2 * math.pi, 24)], np.float32)
    fill_poly(dst, pts, (255, 236, 214), 0.75 * al)
    cv2.circle(dst, (int((sx - r * 0.3) * 4), int((sy - r * 0.2) * 4)), max(1, int(r * 0.28 * 4)), (255, 255, 255), -1, cv2.LINE_AA, 2)


# ================================================================================================ interface
def _fade(t, dur, a=6.0, b=6.0):
    return max(0.0, min(min(1.0, (t + 1) / a), min(1.0, max(0.0, ((dur or 10 ** 6) - t) / b))))


def ui_compteur(dst, f, p):
    """COMPTEUR « Membres en ligne » (texte et nombres du script, #13–17) : grande pastille sombre en haut, pastille verte
    « en ligne » qui pulse, le nombre défile vers le haut et s'illumine en vert à chaque hausse.
    p : t, dur, label, seq = [(t_relatif, 'nombre'), …]"""
    t = p['t']; k = _fade(t, p.get('dur'), 8.0, 10.0)
    if k <= 0.01: return
    seq = p['seq']
    cur, prev, tc = seq[0][1], None, 999
    for (ti, v), (_, vp) in zip(seq[1:], seq[:-1]):
        if t >= ti: cur, prev, tc = v, vp, t - ti
    size = 58
    label = p.get('label', 'Membres en ligne')
    wl = ui.text_w(label, 'montbold', size); wn = ui.text_w('000', 'montbold', int(size * 1.25))
    hh = size * 1.9; dot = size * 0.32
    w = size * 0.7 + dot * 2 + size * 0.45 + wl + size * 0.5 + wn + size * 0.7
    x0 = W / 2 - w / 2; y0 = H * 0.05 - (1 - min(1.0, (t + 1) / 8.0)) * 40
    x1 = x0 + w
    fill_poly(dst, ui.rrect(x0 + 6, y0 + 10, x1 + 6, y0 + hh + 10, hh * 0.3), (0, 0, 0), 0.35 * k)
    fill_poly(dst, ui.rrect(x0, y0, x1, y0 + hh, hh * 0.3), hexc('#1e1f22'), 0.88 * k)
    chaud = max(0.0, 1 - tc / 26.0)
    if chaud > 0:
        cv2.polylines(dst, [np.round(ui.rrect(x0, y0, x1, y0 + hh, hh * 0.3) * 4).astype(np.int32)], True, hexc('#23a55a'),
                      int(4 * (2 + 5 * chaud)), cv2.LINE_AA, 2)
    cy = y0 + hh / 2
    dx = x0 + size * 0.7 + dot
    puls = 0.5 + 0.5 * math.sin(t * 0.25)
    ui.cv2_disc(dst, dx, cy, dot * (1.6 + 0.5 * puls), hexc('#23a55a'), 0.25 * k)
    ui.cv2_disc(dst, dx, cy, dot, hexc('#23a55a'), k)
    tx = dx + dot + size * 0.45
    ui.put_text(dst, label, tx, cy, 'montbold', size, '#f2f3f5', anchor='lm', alpha=k)
    nx = tx + wl + size * 0.5
    ns = int(size * 1.25)
    if prev is not None and tc < 10:
        u = ease(min(1.0, tc / 10.0), 'out')
        ui.put_text(dst, prev, nx, cy - u * size * 0.9, 'montbold', ns, '#ffffff', anchor='lm', alpha=k * (1 - u))
        ui.put_text(dst, cur, nx, cy + (1 - u) * size * 0.9, 'montbold', ns, '#7dffa8', anchor='lm', alpha=k * u)
    else:
        col = '#7dffa8' if chaud > 0.3 else '#ffffff'
        ui.put_text(dst, cur, nx, cy, 'montbold', ns, col, anchor='lm', alpha=k)


def ui_canal(dst, f, p):
    """CANAL DU DISPOSITIF (comme un vocal Discord) : Evan et Ashura ; celui qui parle a l'anneau vert qui pulse.
    p : t, dur, parle ('evan' | 'ashura' | None), ent (fondu d'entrée)"""
    t = p['t']; k = _fade(t, p.get('dur'), float(p.get('ent', 8.0)), 6.0)
    if k <= 0.01: return
    s = 1.0
    x0 = W * 0.03 - (1 - min(1.0, (t + 1) / float(p.get('ent', 8.0)))) * 60 * (p.get('ent', 8.0) > 1); y0 = H * 0.05
    w, h = 430 * s, 200 * s
    fill_poly(dst, ui.rrect(x0 + 6, y0 + 10, x0 + w + 6, y0 + h + 10, 20), (0, 0, 0), 0.35 * k)
    fill_poly(dst, ui.rrect(x0, y0, x0 + w, y0 + h, 20), hexc('#2b2d31'), 0.92 * k)
    fill_poly(dst, ui.rrect(x0, y0, x0 + w, y0 + 18, 9), hexc('#23a55a'), 0.9 * k)
    rows = (('superevan', 'Evan', '#3aa0ff', 'evan'), ('superashura', 'Ashura', '#ff4040', 'ashura'))
    for i, (cle, nom, col, qui) in enumerate(rows):
        cy = y0 + (72 + i * 84) * s; ax = x0 + 56 * s; r = 30 * s
        parle = p.get('parle') == qui
        if parle:
            puls = 0.5 + 0.5 * math.sin(t * 0.9)
            ui.cv2_disc(dst, ax, cy, r + 9 * s + 4 * s * puls, hexc('#23a55a'), 0.30 * k)
            ui.cv2_circle(dst, ax, cy, r + 4 * s, hexc('#23a55a'), 6 * s, k)
        pm = ui.avatar_pm(cle, int(2 * r), '#1e1f22')
        over_pm(dst, pm, int(ax - r), int(cy - r), opacity=k)
        ui.put_text(dst, nom, ax + 50 * s, cy, 'montbold' if parle else 'montm', int(38 * s), col if parle else '#b5bac1',
                    anchor='lm', alpha=k)
        if parle:
            bx = x0 + w - 140 * s
            for j in range(6):
                hv = (8 + 20 * abs(math.sin(t * 0.8 + j * 1.7))) * s
                fill_poly(dst, ui.rrect(bx + j * 18 * s, cy - hv, bx + j * 18 * s + 9 * s, cy + hv, 4 * s), hexc('#23a55a'), k)


ui.UI['s32_compteur'] = ui_compteur
ui.UI['s32_canal'] = ui_canal


# ================================================================================================ la scène
def build(duree=95.0):
    D, S = kit.scene(duree, vue='r2:espace:profond', lumiere='espace')
    F = film2.Film(D, 32)
    EV = F.acteur('Evan', x=0, face=-1, cle='superevan', pose='face_camera')
    EV.shadow = False
    EP = S.add('evan2', x=0, face=-1, name='evan_portrait', visible=False); EP.skin = 's32_or'; EP.shadow = False
    EP.raw('r103_0')
    CH = F.acteur('Chann', x=XC, face=1, pose='salue')
    DK = F.acteur('Darky', x=XC - 62, face=1, pose='neutre')
    SA = F.acteur('Sasaki', x=XC + 66, face=-1, pose='neutre_profil')
    MA = F.acteur('Le Maître', x=-9000, face=-1, cle='maitre', pose='yeux_fermes_serein')
    AS = F.acteur('Ashura', x=XA, face=1, cle='superashura', pose='garde_prete')
    X = F.acteur('Chronox', x=XX, face=-1, cle='chronox2', pose='neutre')
    # membres FPE (figurants recolorés, plus sombres et teintés : ils ne se confondent pas avec les persos)
    MEMBRES = [  # planche, x, d, teinte, pose finale (main levée), blessé
        ('fond1', XC - 300, 150, (0.80, 0.86, 1.00), 'poing_leve_victoire', False),
        ('fond3', XC - 200, 260, (1.00, 0.82, 0.88), 'salue', False),
        ('fond2', XC - 130, 120, (0.86, 0.92, 0.80), 'victoire_poing_leve', True),
        ('fond6', XC + 160, 180, (0.84, 0.88, 1.00), 'appelle_crie', False),
        ('fond4', XC + 250, 110, (1.00, 0.90, 0.80), 'poing_leve_victoire', True),
        ('fond5', XC + 330, 280, (0.82, 1.00, 0.95), 'victoire_poing_leve', False),
        ('fond3', XC - 390, 360, (0.80, 0.80, 0.95), 'salue', False),
        ('fond1', XC + 420, 380, (0.95, 0.80, 1.00), 'poing_leve_victoire', False),
        ('fond6', XC - 40, 420, (0.90, 0.90, 0.90), 'salue', False),
        ('fond4', XC + 90, 330, (0.85, 0.80, 0.75), 'poing_leve_victoire', False),
    ]
    MB = []
    for k, (cle, x, d, mul, pf, blesse) in enumerate(MEMBRES):
        a = S.add(cle, x=x, face=1 if x < XC else -1, name=f'membre{k}', visible=False)
        a.d = float(d); a.mul = mul; a.pose(K.nom(a, 'neutre_profil', 'neutre_3_4_calme', 'idle'))
        MB.append((a, pf, blesse))
    COUR = [CH, DK, SA] + [m[0] for m in MB]
    COMBAT = [AS, X]
    for a in COUR + COMBAT: a.visible = False
    F.lie('Evan', EV)

    def main():
        cles = []                                    # automatisation de la musique (image, dB)
        LIEU = dict(nom='espace', fx=[])
        NIV = [-9.0]

        def vol(db, rampe=12):
            """la musique passe du niveau courant à db en `rampe` images (à partir de maintenant)"""
            cles.append((D.f, NIV[0])); cles.append((D.f + int(rampe), float(db))); NIV[0] = float(db)

        def garde(e):
            e['keep'] = True; LIEU['fx'].append(e); return e

        def vide():
            for e in LIEU['fx']:
                e['keep'] = False; D.stop_fx(e, 0)
            LIEU['fx'] = []
            K.coupe_fx(D)

        def montre(*grp):
            for a in [EV, EP, MA] + COUR + COMBAT: a.visible = False
            for g in grp:
                for a in (g if isinstance(g, (list, tuple)) else [g]): a.visible = True

        def cale(s_musique, nom):
            cible = int(round((s_musique - MUS_DEBUT_S) * FPS))
            print(f'  [calage] {nom} : image {D.f}, cible {cible} ({(cible - D.f) / FPS:+.1f} s)')
            while D.f < cible: (yield 1)

        # ---------------------------------------------------------------- lieux
        def espace(aura='blanc', flots=(), orbite=0.0):
            vide()
            decor2.pose(D, 'espace', lumiere='espace', etat='profond')
            montre(EV)
            EV.warp(0.0, 0.0); EV.d = 0.0
            if aura == 'blanc':
                for e in K.aura(D, EV, 'blanc', intensite=[(0, 0.9), (9, 0.35), (17, 1.05), (26, 0.3), (36, 0.95), (47, 0.4),
                                                           (60, 1.0), (72, 0.3), (86, 0.9), (100000, 0.6)], eclairs=2): garde(e)
            else:
                for e in K.aura(D, EV, 'or', intensite=0.85): garde(e)
            for fl in flots: garde(D.fx('r_s32_flot', 100000, 'under', **fl))
            if orbite > 0:
                for cote, lay in (('arriere', 'under'), ('avant', 'over')):
                    garde(D.fx('r_s32_flot', 100000, lay, mode='orbite', cible=(EV.x, EV.y + 18, 0.0), r=62.0, n=int(90 * orbite),
                               taille=1.5, cote=cote, avatars=4 if cote == 'avant' else 0, graine=7, alpha=[(0, 0.0), (30, 1.0)]))
            LIEU['nom'] = 'espace'

        def cour(montee=False, membres=True):
            vide()
            decor2.pose(D, 'cour', lumiere='crepuscule', etat='ruine')
            grp = [CH, DK, SA] + ([m[0] for m in MB if m[0].alpha > 0.5 and m[0].x > -5000] if membres else [])
            montre(grp)
            garde(D.fx('r_s32_relais', 100000, 'under', x=XC + 24, d=8.0, actif=1.0))
            garde(D.fx('r_s32_flot', 100000, 'under', src=[(XC + 24, 31, 8.0)], cible=CIEL, n=70, duree_vol=80, courbe=0.08,
                       ecart=10, taille=1.4, graine=3, avance=120))
            if montee: mains(fort=True, avance=150)
            LIEU['nom'] = 'cour'

        def mains(fort=False, avance=0.0):
            """les lumières montent de chaque main levée vers le ciel"""
            src = [(CH.x + 7 * CH.face, 44, 0.0), (DK.x + 6, 70, 0.0), (SA.x - 4, 44, 0.0)]
            for a, pf, b in MB:
                if a.visible: src.append((a.x + 5 * a.face, a.y + a.sh.stand_h * 1.25, a.d))
            return garde(D.fx('r_s32_flot', 100000, 'under', src=src, cible=CIEL, n=260 if fort else 120, duree_vol=95,
                              courbe=0.10, ecart=16, taille=1.6, avatars=6 if fort else 0, graine=11, avance=avance,
                              debit=[(0, 0.2), (40, 1.0)] if not avance else 1.0))

        def flot_arrivee(debit=1.0, avatars=0, n=240, avance=240.0):
            return dict(src=[(-760.0, -620.0, 0.0), (-520.0, -700.0, 0.0), (-900.0, -480.0, 0.0)], cible=(EV.x, EV.y + 18, 0.0), n=n,
                        duree_vol=120, courbe=0.18, ecart=34, taille=1.7, avatars=avatars, graine=21, avance=avance,
                        debit=debit if not isinstance(debit, (int, float)) else [(0, debit)])

        def flots_tous():
            return [flot_arrivee(1.0, 8, 300),
                    dict(src=[(900.0, -520.0, 0.0), (1100.0, 300.0, 0.0), (700.0, 700.0, 0.0)], cible=(EV.x, EV.y + 18, 0.0), n=160,
                         duree_vol=130, courbe=-0.2, ecart=40, taille=1.5, avatars=4, graine=44, avance=240.0),
                    dict(src=[(-1000.0, 500.0, 0.0), (-300.0, 900.0, 0.0)], cible=(EV.x, EV.y + 18, 0.0), n=120, duree_vol=140,
                         courbe=0.22, ecart=40, taille=1.4, avatars=3, graine=55, avance=240.0)]

        def large_espace(z=2.1, cx=-170.0, cy=-120.0, duree=200, pousse=1.06):
            kit._coupe(D, 'large', 'espace : le torrent de lumières', cx, cy, z, 30.0, duree, True, pousse)

        def gros(a, **kw):
            kit.gros_plan(D, a, **kw)

        def portrait(gk, cote=0.62, duree=150):
            montre(EP); EP.raw(gk); EP.warp(0.0, -20.0)
            x0, x1, y0, y1 = kit.bbox(EP)
            z = 0.84 * H / max(1.0, y1 - y0)
            cx = (x0 + x1) / 2 - (cote - 0.5) * W / z
            cy = (y0 + y1) / 2 - 0.05 * H / z
            D.kit['sx_parle'] = cote; D.kit['cadre'] = EP
            kit._coupe(D, 'gros', 'portrait doré', cx, cy, z, (y0 + y1) / 2, duree, True, 1.035)

        def oeil():
            """coin de l'œil visible du portrait (pixels verts de l'image d'origine) -> (x, y) monde"""
            fr = EP.sh.frame(EP.gk, EP.faces, EP.air)
            im = fr.rgba
            m = (im[..., 1] > 120) & (im[..., 0] < 40) & (im[..., 2] < 90) & (im[..., 3] > 0)
            ys, xs = np.where(m)
            if len(xs) == 0: return EP.x, EP.y + 50
            k = EP.sh.scale
            px, py = xs.mean(), ys.max() + 1.0
            return EP.x + EP.face * (px - fr.ax) * k, EP.y + (fr.ay - py) * k

        # ================================================================ #0 : Evan ouvre les yeux ; le torrent de lumières monte
        espace('blanc', [flot_arrivee([(0, 0.35), (160, 1.0)], 3, avance=70.0)])
        D.flash(12, alpha=0.8)
        cles.append((0, -9.0))
        kit.sfx(D, 'puissance/charge/aura_03', 0.35, dur=8.0, fi=0.5, fo=1.5)
        kit.sfx(D, 'puissance/vent/souffle_continu_01', 0.25, dur=12.0, fi=1.0, fo=2.0)
        gros(EV, taille=1.0, duree=80)
        yield 34
        EV.pose('neutre')
        yield 16
        large_espace(z=2.3, cx=-190.0, cy=-40.0, duree=170)
        kit.sfx(D, 'puissance/teleportation/magie_scintille_02', 0.55)
        kit.sfx(D, 'puissance/vent/souffle_puissant_02', 0.35)
        yield 120
        # ================================================================ #1
        EV.pose('face_camera')
        yield from F.L(1, cadre='gros')
        # ================================================================ #2–4 : retour au serveur — Chann, le relais, Darky et Sasaki
        cour(membres=False)
        D.flash(6, alpha=0.6)
        kit.sfx(D, 'ambiance/vent/vent_fort_village_01', 0.32, dur=60.0, fi=0.4, fo=2.0)
        kit.sfx(D, 'puissance/electricite/bourdonnement_ht_01', 0.22, dur=10.0, fi=0.4, fo=1.0, at=XC + 24)
        CH.pose('salue'); DK.pose('neutre'); SA.pose('neutre_profil'); SA.face = -1
        kit.plan_large(D, XC + 30, z=3.1, pieds=0.80, duree=110, pousse=1.04)        # l'école en ruine derrière eux
        yield 50
        kit._coupe(D, 'deux', 'Chann et le relais', XC + 14, 34.0, 8.6, 30.0, 110, True, 1.03)
        yield 78                                                                  # #3 : main levée, le relais est actif
        # #4 : Darky et Sasaki lèvent la main à leur tour
        kit.plan_groupe(D, DK, CH, SA, duree=110)
        yield 22
        DK.pose('poing_leve'); kit.sfx(D, 'puissance/teleportation/magie_scintille_04', 0.4)
        garde(D.fx('r_s32_flot', 100000, 'under', src=[(DK.x + 6, 70, 0.0)], cible=CIEL, n=40, duree_vol=80, courbe=0.1, ecart=10,
                   taille=1.4, graine=5))
        yield 16
        SA.face = 1; SA.pose('salue'); kit.sfx(D, 'puissance/teleportation/magie_scintille_05', 0.4)
        garde(D.fx('r_s32_flot', 100000, 'under', src=[(SA.x - 4, 44, 0.0)], cible=CIEL, n=40, duree_vol=80, courbe=0.1, ecart=10,
                   taille=1.4, graine=6))
        yield 46
        # ================================================================ #5 : les membres sortent des maisons, des bâtiments, des salons
        kit.plan_large(D, XC, z=3.0, pieds=0.84, duree=260, pousse=1.05)
        kit.sfx(D, 'ambiance/foule/murmure_foule_exterieur_01', 0.18, dur=14.0, fi=1.5, fo=2.0)

        def sort(a, i, blesse):
            yield 8 + 14 * i
            x1 = a.x; a.x = x1 - a.face * (70.0 + 10 * (i % 3)); a.px = a.x
            a.visible = True; a.alpha = 0.0
            a.play(K.nom(a, 'marche'), fps=7 if blesse else 10, loop='loop')
            n = 70 if blesse else 46
            for k in range(1, n + 1):
                a.alpha = min(1.0, k / 10.0)
                a.x = x1 - a.face * (70.0 + 10 * (i % 3)) * (1 - k / n)
                yield 1
            a.alpha = 1.0
            a.pose(K.nom(a, 'main_sur_la_tete', 'tete_baissee_triste', 'neutre_profil') if blesse else
                   K.nom(a, 'regarde_en_l_air', 'regarde_en_haut_fixe', 'leve_les_yeux_au_ciel', 'neutre_profil'))
        for i, (a, pf, blesse) in enumerate(MB):
            kit.maintenant(D, sort(a, i, blesse))
        yield 150
        # ================================================================ #6 : tous lèvent la main — l'énergie part (« très fort »)
        yield from cale(FORT_S - 0.2, '#6 très fort')
        D.mark('fort')
        for a, pf, blesse in MB:
            a.alpha = 1.0; a.pose(K.nom(a, pf, 'salue', 'poing_leve_victoire'))
        CH.pose('salue')
        mains(fort=True)
        D.flash(5, alpha=0.35)
        decor2.lumiere(D, XC, 60, '#bfe8ff', 0.9, 700.0, 160)
        kit.sfx(D, 'puissance/vent/souffle_puissant_04', 0.55)
        kit.sfx(D, 'puissance/charge/montee_puissance_03', 0.45)
        vol(-2.5, 8)
        kit.plan_large(D, XC, z=3.3, pieds=0.84, duree=10, douce=False)
        D.cam.to(120, 'io', cy=D.cam.cy + 40.0, z=3.0)                       # la caméra suit les lumières vers le ciel
        yield 92
        vol(-9.5, 12)
        yield 12
        # ================================================================ #7–10
        yield from F.L(7, cadre='gros', pose='salue')
        # #8 : Sasaki regarde les mesures d'énergie
        ec = garde(D.fx('r_s32_mesures', 100000, 'over', x=SA.x + 24, y=40.0, d=-6.0, w=30.0, h=18.0,
                        niveau=[(0, 0.25), (50, 0.55), (120, 0.9), (300, 1.0)]))
        SA.face = 1; SA.pose('neutre_profil')
        kit._coupe(D, 'deux', 'Sasaki et ses mesures', SA.x + 16, 30.0, 9.0, 30.0, 90, True, 1.03)
        kit.sfx(D, 'tech/scan/balayage_radio_02', 0.35)
        yield 50
        yield from F.L(9, cadre='gros', pose='fier_poing_leve')
        D.stop_fx(ec, 6)
        D.cam.shake(6, 14)
        yield from F.L(10, cadre='gros', pos='cri', pose='poing_leve')
        kit.sfx(D, 'ambiance/foule_reactions/acclamations_foule_rythmees_01', 0.3, dur=5.0, fi=0.2, fo=1.5)
        kit.plan_large(D, XC, z=3.0, pieds=0.84, duree=60, pousse=1.04)
        yield 22
        # ================================================================ #11 : les anciens membres répondent — tout converge vers Evan
        espace('blanc', flots_tous())
        large_espace(z=2.0, cx=-80.0, cy=10.0, duree=240, pousse=1.10)
        kit.sfx(D, 'puissance/teleportation/magie_resonance_01', 0.5)
        kit.sfx(D, 'puissance/vent/souffle_puissant_01', 0.4)
        vol(-3.0)
        yield 64
        # ================================================================ #12–17 : le compteur de membres
        F.joue.append(13)                                    # #13 « Membres en ligne : 9. » = le compteur à l'écran (UI)
        nb = [F.texte(13).rstrip('.')] + [F.texte(i).rstrip('.') for i in (14, 15, 16, 17)]
        seq = [(0, nb[0])] + [(30 + 32 * k, v) for k, v in enumerate(nb[1:])]
        D.ui('s32_compteur', 30 + 32 * 4 + 70, label=F.bat(13)['qui'], seq=seq)
        for k in range(5):
            kit.sfx(D, 'tech/notifications/pop_instrument_01', 0.5, f=D.f + (seq[k][0] if k else 4))
        yield 30
        # insert : la cour, toutes les mains levées
        cour(montee=True)
        for a, pf, blesse in MB: a.pose(K.nom(a, pf, 'salue', 'poing_leve_victoire'))
        kit.plan_large(D, XC + 40, z=3.3, pieds=0.84, duree=70, pousse=1.05)
        yield 42
        espace('blanc', flots_tous())
        gros(EV, taille=0.8, duree=70); EV.pose('regarde_en_haut')
        yield 36
        large_espace(z=2.2, cx=-40.0, cy=10.0, duree=120, pousse=1.06)
        yield 56
        # ================================================================ #18–19 : l'aura se stabilise ; il observe les lumières
        vol(-5.0)
        EV.play('power_up_bras_ecartes', fps=8, loop='once')
        kit.sfx(D, 'puissance/charge/montee_puissance_06', 0.55)
        kit._coupe(D, 'moyen', 'Evan reçoit l\'énergie', EV.x, EV.y + 20, 6.4, 30.0, 110, True, 1.05)
        yield 26
        for e in list(LIEU['fx']):
            if e['kind'] == 'r_aura': e['keep'] = False; D.stop_fx(e, 12)
        for e in K.aura(D, EV, 'or', intensite=[(0, 0.2), (30, 0.9), (100000, 0.85)]): garde(e)
        D.flash(8, alpha=0.5, color=(150, 225, 255))
        decor2.lumiere(D, EV.x, EV.y + 20, '#ffd36a', 1.0, 300.0, 90)
        yield 40
        EV.pose('regarde_en_haut')
        gros(EV, taille=0.85, duree=90)
        yield 44
        # ================================================================ #20–21 : flashback du Maître
        vol(-11.0, 8)
        D.flash(7, alpha=0.9)
        vide()
        decor2.pose(D, 'memoire', lumiere='espace')
        montre(MA); MA.warp(-9000.0, 0.0); MA.face = -1; MA.pose('yeux_fermes_serein')
        kit.sfx(D, 'puissance/teleportation/magie_resonance_02', 0.45)
        gros(MA, taille=0.9, duree=150)
        yield 10
        yield from F.L(21, pose='yeux_fermes_serein', pause=12)
        D.flash(7, alpha=0.9)
        # ================================================================ #22 : Evan regarde de nouveau le serveur
        espace('or', flots_tous())
        EV.pose('dos_trois_quarts')
        large_espace(z=3.0, cx=-60.0, cy=-10.0, duree=110, pousse=1.04)
        yield 44
        # ================================================================ #23–25 : « Vous êtes vraiment des cons... » ; la larme ; « Putain... »
        portrait('r103_0')
        g = garde(D.fx('r_lueur', 100000, 'under', x=EP.x + 4, y=EP.y + 44, r=70.0, couleur='or', intensite=0.45, sol=False))
        yield 8
        yield from F.L(23, acteur=EP, pause=10)
        ox, oy = oeil()                                                         # #24 : il sourit ; une larme s'échappe
        larme = garde(D.fx('r_s32_larme', 150, 'over', x=ox, y=oy - 1.0, long=11.0, taille=1.1, perle=30.0))
        D.cam.to(100, 'io', z=D.cam.z * 1.06)
        yield 70
        EP.raw('r103_7')
        yield from F.L(25, acteur=EP, pause=12)
        # ================================================================ #26–29 : il comprend ; narration ; les lumières tournent autour de lui
        espace('or', flots_tous(), orbite=1.0)
        EV.pose('vol_immobile')
        large_espace(z=2.6, cx=0.0, cy=10.0, duree=200, pousse=1.07)
        vol(-8.0)
        kit.sfx(D, 'puissance/teleportation/magie_scintille_06', 0.45)
        yield 30
        kit._coupe(D, 'moyen', 'narration', EV.x + 30, EV.y + 30, 5.2, 30.0, 220, True, 1.06)
        yield from F.L(27, pause=12)
        D.cam.to(70, 'io', roll=2.0)                                            # #28 : les lumières tournent autour de lui
        kit.sfx(D, 'puissance/vent/vent_continu_02', 0.3, dur=4.0, fi=0.5, fo=1.5)
        yield 44
        yield from F.L(29, pause=14)
        # ================================================================ #30–32 : surcharge coupée ; « Autodestruction interrompue. » ; la sphère
        EV.play('charge_poings_serres', fps=8, loop='once')
        kit._coupe(D, 'moyen', 'il coupe la surcharge', EV.x, EV.y + 22, 7.0, 30.0, 90, True, 1.04)
        kit.sfx(D, 'puissance/charge/descente_puissance_02', 0.5)
        yield 24
        n31 = F.info('DISPOSITIF ANTI-RAID', F.texte(31), style='ok', pos='haut', dur=110)
        kit.sfx(D, 'tech/notifications/carillon_instrument_01', 0.55)
        yield 36
        EV.pose('charge_tir_deux_mains', 4)                                     # mains près de la hanche (comme au début de s34)
        hx, hy = EV.x - 13.0 * EV.face, EV.y + 21.0                              # mains à la hanche, côté dos (comme s34)
        sph = [garde(D.fx('r_boule', 100000, 'under', x=hx, y=hy, r=[(0, 1.0), (90, 6.5), (100000, 6.5)], couleur='bleu',
                          aspire=18, eclairs=2)),
               garde(D.fx('r_lueur', 100000, 'under', x=hx, y=hy, r=[(0, 6.0), (90, 26.0), (100000, 26.0)], couleur='or',
                          intensite=0.8, sol=False))]
        garde(D.fx('r_s32_flot', 100000, 'under', src=[(-700.0, -600.0, 0.0), (800.0, -500.0, 0.0), (-500.0, 700.0, 0.0)],
                   cible=(hx, hy, 0.0), n=120, duree_vol=110, courbe=0.2, ecart=26, taille=1.3, graine=77))
        kit.sfx(D, 'puissance/charge/montee_puissance_08', 0.55)
        vol(-5.0)
        kit._coupe(D, 'moyen', 'sphère bleue et dorée', EV.x, EV.y + 22, 6.0, 30.0, 140, True, 1.06)
        yield max(20, n31 - 62)
        yield 40
        # ================================================================ #33–34 : par le dispositif, il appelle Ashura
        vol(-10.0, 10)
        D.ui('s32_canal', 70, parle=None)
        kit.sfx(D, 'tech/radio/talkie_allumage_01', 0.5)
        gros(EV, taille=0.85, duree=120)
        yield 30
        D.ui('s32_canal', F.duree(34) + 4, parle='evan', ent=1.0)
        yield from F.L(34)
        # ================================================================ #35 : Ashura, toujours en train de combattre, entend sa voix
        vide()
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='ruine')
        montre(COMBAT)
        AS.warp(XA, 0.0); X.warp(XX - 60.0, 0.0); AS.face = 1; X.face = -1
        AS.pose('garde_prete'); X.pose('idle_combat')
        garde(D.fx('r_s32_flot', 100000, 'under', src=[(XC - 300.0, 60.0, 600.0), (XC, 60.0, 600.0)], cible=(XC + 900.0, 2200.0, 0.0),
                   n=110, duree_vol=110, courbe=0.12, ecart=20, taille=1.6, graine=12))
        aa = K.aura(D, AS, 'or', intensite=0.6); ax_ = K.aura(D, X, 'violet', sombre=True, intensite=0.7)
        for e in aa + ax_: garde(e)
        vol(-6.0)
        C = combat2.Combat(D, S, X, AS, bornes=(-2400, 2400))
        K.kit_chronox(C, X); K.kit_ashura(C, AS)
        C.sujets(X, AS)
        C.camera(True, coupe=True)
        yield from C.combo(AS, X, n=5, pw=1, pw_fin=2, blocs=(0, 1, 2, 3, 4))
        yield from C.rafale(AS, X, dur=28)
        yield from C.frappe(X, AS, 'griffe_lourde', pw=3, res='block', reaction=dict(kind='recul', dist=70, dur=16))
        yield from C.attendre(AS)
        C.camera(False)
        AS.look(X); X.look(AS)
        AS.pose('garde_prete')
        X.pose('flotte_bras_croises'); X.y = 12.0
        K.flotte(D, X)
        D.ui('s32_canal', 50, parle='evan', ent=1.0)
        kit.sfx(D, 'tech/bips/bip_touche_talkie_02', 0.45)
        kit.plan_a_deux(D, AS, X, remplir=0.62, duree=90)
        yield 32
        # ================================================================ #36–42 : « Changement de plan. »
        vol(-10.0, 10)

        def ash(i, pose, apres=None):
            D.ui('s32_canal', F.duree(i) + 4, parle='ashura', ent=1.0)
            gros(AS, taille=0.95)
            yield from F.L(i, pose=pose, apres=apres)

        def ev(i):
            D.ui('s32_canal', F.duree(i) + 4, parle='evan', ent=1.0)
            gros(EV, taille=0.85)
            yield from F.L(i)

        def va_espace():
            espace('or', [], orbite=0.6)
            EV.pose('charge_tir_deux_mains', 4)
            for e in (D.fx('r_boule', 100000, 'under', x=hx, y=hy, r=6.5, couleur='bleu', aspire=18, eclairs=2),
                      D.fx('r_lueur', 100000, 'under', x=hx, y=hy, r=26.0, couleur='or', intensite=0.8, sol=False),
                      D.fx('r_s32_flot', 100000, 'under', src=[(-700.0, -600.0, 0.0), (800.0, -500.0, 0.0)], cible=(hx, hy, 0.0),
                           n=90, duree_vol=110, courbe=0.2, ecart=26, taille=1.3, graine=78)):
                garde(e)

        def va_cour():
            vide()
            decor2.pose(D, 'cour', lumiere='crepuscule', etat='ruine')
            montre(COMBAT)
            for e in K.aura(D, AS, 'or', intensite=0.55) + K.aura(D, X, 'violet', sombre=True, intensite=0.7): garde(e)
            garde(D.fx('r_s32_flot', 100000, 'under', src=[(XC - 300.0, 60.0, 600.0), (XC, 60.0, 600.0)],
                       cible=(XC + 900.0, 2200.0, 0.0), n=110, duree_vol=110, courbe=0.12, ecart=20, taille=1.6, graine=12))

        yield from ash(36, 'cri', apres='garde_prete')
        va_espace()
        yield from ev(37)
        va_cour()
        AS.pose('idle_face', 0)                    # PAS 'face_camera' : r38_22 contient deux Ashura collés sur la planche
        yield from ash(38, None)                                                 # pose posée avant (idle_face 0)
        va_espace()
        yield from ev(39)
        va_cour()                                                                # #40 : surpris… puis il sourit
        AS.pose('idle_face', 0)
        D.ui('s32_canal', 90, parle=None, ent=1.0)
        gros(AS, taille=0.95, duree=110)
        yield 28
        AS.play('cligne_sourire', fps=8, loop='once')
        yield 26
        AS.pose('sourire_narquois')
        yield 10
        yield from ash(41, 'sourire_narquois')
        AS.look(X); AS.pose('garde_prete')                                       # il se retourne vers Chronox
        kit.plan_a_deux(D, AS, X, remplir=0.6, duree=60)
        kit.sfx(D, 'puissance/charge/aura_05', 0.4)
        yield 22
        C.fin()
        # ================================================================ #42 : « Envoie-le-moi. »
        va_espace()
        vol(-9.0)
        yield from ev(42)
        kit._coupe(D, 'large', 'fin : Evan et sa sphère', EV.x, EV.y + 16, 3.4, 30.0, 110, True, 1.08)
        vol(-3.0, 10)
        kit.sfx(D, 'puissance/charge/montee_puissance_10', 0.45)
        yield 50
        F.fin()
        D.mark('fin')
        print(f'  [calage] fin : image {D.f} (musique {MUS_DEBUT_S + D.f / FPS:.1f} s)')
        kit.musique(D, MUS, debut_s=MUS_DEBUT_S, db=-3.0, fondu_in=0.3, fondu_out=1.5, cles=sorted(cles))
        yield D.N

    D.run(main())
    return D


def build_juste():
    D = build(150.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 12) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's32', workers=2, fondu=(8, 30))
