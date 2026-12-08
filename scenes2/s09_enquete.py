"""s09 « L'enquête d'Ashura et Erzo » (film 2, acte III) — battements #0 à #51.

A. ESPACE DISCORD, serveurs morts (décor r2 `espace:morts`) : fragments de serveurs qui flottent (effet r_s09_fragment),
   arrivée par Chaos Control, « ton plan », traces violettes de Chronox, Erzo soulève une plaque : un bras robotique
   (r_s09_plaque / r_s09_bras), « le même métal », portail dissimulé qu'Ashura ouvre (r_s09_portail).
B. L'ATELIER (décor r2 `usine:capsules`, pénombre int_nuit) : écrans de serveurs (r_s09_holo), capsule « PROTOTYPE 01 »
   (#14–15), « MODÈLE 02 » (#18–19), l'enregistrement du combat de s06 sur un écran (extrait de out/film2/s06.mp4),
   le limiteur (#25) ; #30 les lumières s'allument rangée par rangée (r_s09_noir, lumière int_neon) et la caméra recule :
   des dizaines de Metallix en capsules (vrais sprites metallix2), certains encore en construction (soudure) ;
   l'écran central : CHRONOX. ; Ashura copie les données (r_s09_tel) ; une capsule s'ouvre (r_s09_pod), alerte,
   les yeux rouges s'allument en rangée.
C. POURSUITE (décor `usine:couloir`, combat2 en travelling latéral continu) : Erzo défonce les portes blindées
   (r_s09_porte), Ashura se téléporte entre les tirs, un tir frôle Erzo, la passerelle s'effondre sur un poursuivant
   (r_s09_passerelle), le Metallix devant la sortie percuté par Erzo (LE ralenti), « CHAOS CONTROL ! ».
D. L'ATELIER éclairé : Chronox apparaît, consulte l'enregistrement (hologramme), un Metallix attend ses ordres, la carte
   de Discord (r_s09_holo mode carte).

Musique : « Ominous Technology » (Soundimage) de #4 à l'alerte (bouclée par fondu enchaîné), « Alert! Outsider! »
(A. Zhelanov) de l'alerte au Chaos Control (sa partie intense calée sur le départ de la poursuite), puis « Ominous
Technology » reprise du début pour Chronox. Montage dans work/s09/.

  python3 -I scenes2/s09_enquete.py build | png [images…] | (rien) -> out/film2/s09.mp4
"""
import os, sys, math, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import cv2
from engine import kit, film2, decor2, ui, paths, combat2
from engine import fx as _fx, fx2 as X2
from engine.gfx import line_mask_draw, fill_poly, rng
from engine.render import depth_cam
from engine.director import ease
from engine.moves import sgn
from scenes2 import s19_s20_commun as CM

NOM = 's09'
MUS_A = 'assets/music/libres/01_ouverture_cyber/ominous_technology.mp3'
MUS_B = 'assets/music/libres/03_tension_intrusion/alert_outsider.mp3'
CREDIT_A = ("« Ominous Technology » by Eric Matyas www.soundimage.org — Soundimage International Public License "
            "(attribution obligatoire DANS la vidéo) — https://soundimage.org/attribution-info/")
CREDIT_B = ("« Alert! Outsider! » par Alexandr Zhelanov (https://soundcloud.com/alexandr-zhelanov) — CC-BY 3.0, "
            "OpenGameArt — https://opengameart.org/content/alert-outsider")
WORK = os.path.join(paths.ROOT, 'work', 's09')
TEINTE = (1.0, 0.93, 0.74)                # BGR : les Metallix vus à travers le liquide des capsules
YEUX = dict(amt=1.0, color='#ff2a1a', r=1.6)
NOIR = dict(per=180.0, x0=90.0, base=0.30, delay=22, step=7)      # #30 : colonnes de capsules qui s'allument


def _c(h):
    return tuple(float(v) for v in ui.hexc(h))


def _txt(dst, txt, x, y, sz, col, al, font='montbold', anchor='l', spacing=0):
    if sz < 7 or al <= 0.02: return
    if x < -2000 or x > ui.W + 2000 or y < -400 or y > ui.H + 200: return
    ui.put_text(dst, txt, x, y, font, int(sz), col, alpha=min(1.0, al), anchor=anchor, spacing=spacing)


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32)


def gain_colonne(age, k):
    """éclairement (0..1) de la colonne de capsules k (k = rang depuis le centre) à l'âge donné de l'allumage"""
    u = age - (NOIR['delay'] + abs(k) * NOIR['step'])
    b = NOIR['base']
    if u < 0: return b
    if u < 9: return 1.0 if int(u) in (0, 1, 4, 6, 7, 8) else b + 0.22
    return 1.0


# ================================================================================================ effets : l'espace mort
_FRAG = {}


def _forme(seed):
    if seed in _FRAG: return _FRAG[seed]
    r = rng(seed * 7 + 3)
    n = 9
    top = [(-0.5 + i / (n - 1), 0.03 * (r.random() - 0.5)) for i in range(n)]
    bot = []
    for i in range(11):
        u = 1 - i / 10.0
        dep = (0.22 + 0.62 * (1 - abs(u - 0.5) * 2) ** 1.4) * (0.65 + 0.55 * r.random())
        bot.append((-0.5 + u + 0.04 * (r.random() - 0.5), -dep))
    ruines = [(-0.4 + 0.8 * r.random(), 0.04 + 0.07 * r.random(), 0.08 + 0.28 * r.random(), (r.random() - 0.5) * 0.5)
              for _ in range(int(r.integers(2, 5)))]
    anneau = (-0.2 + 0.4 * r.random(), 0.14 + 0.08 * r.random(), r.random() * 6.28) if r.random() < 0.75 else None
    pix = [(-0.45 + 0.9 * r.random(), 0.02 + 0.35 * r.random(), r.random()) for _ in range(16)]
    _FRAG[seed] = (np.array(top + bot, np.float32), ruines, anneau, pix)
    return _FRAG[seed]


@_fx.fx('r_s09_fragment')
def _fragment(dst, cam, age, dur, seed, p):
    """FRAGMENT DE SERVEUR MORT qui flotte : bloc de sol arraché (dessus plat quadrillé, dessous en cône déchiqueté),
    ruines, anneau d'icône de serveur brisé, pixels qui se détachent. p : x, y, taille, forme, angle, houle, flou, alpha"""
    age = float(age)
    s = float(p.get('taille', 40.0)); k = s * cam.z
    if k < 8: return
    al = X2._env(age, dur, 12.0, 8.0) * float(p.get('alpha', 1.0))
    if al <= 0.02: return
    fs = int(p.get('forme', 1))
    poly, ruines, anneau, pix = _forme(fs)
    ph = fs * 1.7
    y = p['y'] + p.get('houle', 2.0) * math.sin(age * 0.021 + ph)
    ang = math.radians(p.get('angle', 0.0) + 1.6 * math.sin(age * 0.013 + ph))
    cx, cy = cam.w2s(p['x'], y)
    if cx < -k or cx > ui.W + k or cy < -k or cy > ui.H + k: return
    ca, sa = math.cos(ang), math.sin(ang)

    def tr(pts):
        pts = np.asarray(pts, np.float32)
        u = pts[:, 0] * k; v = pts[:, 1] * k
        return np.stack([cx + u * ca - v * sa, cy - (u * sa + v * ca)], 1).astype(np.float32)
    fl = float(p.get('flou', 0.0))
    X2._sglow(dst, cx, cy, 0.75 * k, 0.45 * k, X2._c3('violet'), 0.10 * al, p=1.6)
    fill_poly(dst, tr(poly), _c('#1c1a2e'), 0.97 * al, blur=fl)
    n = 9
    lo = [(q[0], q[1] - 0.05) for q in poly[:n]][::-1]
    fill_poly(dst, tr(list(poly[:n]) + lo), _c('#3a3f80'), 0.95 * al, blur=fl)                 # dalle du dessus
    segs = [tr([(-0.5 + i / 10.0, 0.0), (-0.5 + i / 10.0, -0.05)]) for i in range(1, 10)]
    segs.append(tr(poly[:n]))
    flick = 0.6 + 0.4 * math.sin(age * 0.11 + ph * 3)
    line_mask_draw(dst, segs, _c('#7f86ff'), width=max(1.0, 0.008 * k), alpha=0.55 * al * flick, blur=fl * 0.5)
    for q in range(3):                                                                           # strates du dessous
        yy = -0.12 - 0.12 * q
        line_mask_draw(dst, [tr([(-0.36 + 0.1 * q, yy), (0.3 - 0.08 * q, yy - 0.03)])], _c('#0c0b16'), width=max(1.0, 0.012 * k),
                       alpha=0.7 * al, blur=fl, additive=False)
    for (rx, rw, rh, lean) in ruines:                                                             # ruines (murets, piliers)
        pts = [(rx - rw / 2, 0.0), (rx + rw / 2, 0.0), (rx + rw / 2 + lean * rh * 0.3, rh), (rx - rw / 2 + lean * rh * 0.3, rh * 0.82)]
        fill_poly(dst, tr(pts), _c('#262444'), 0.97 * al, blur=fl)
        line_mask_draw(dst, [tr([pts[3], pts[2]])], _c('#a07cff'), width=max(1.0, 0.01 * k), alpha=0.5 * al, blur=fl * 0.5)
    if anneau is not None:                                                                        # icône de serveur brisée
        ax, ar, a0 = anneau
        t = np.linspace(a0, a0 + 4.6, 28)
        pts = np.stack([ax + ar * np.cos(t), 0.02 + ar + ar * np.sin(t)], 1)
        line_mask_draw(dst, [tr(pts)], _c('#4a52c8'), width=max(1.5, 0.028 * k), alpha=0.75 * al, blur=fl, additive=False)
        line_mask_draw(dst, [tr(pts)], _c('#8e96ff'), width=max(1.0, 0.008 * k), alpha=0.5 * al * flick, blur=fl * 0.5)
    gl = float(p.get('glitch', 1.0))
    for i, (px, py, pp) in enumerate(pix):                                                        # pixels qui se détachent
        t = (age * 0.006 + pp) % 1.0
        if ((int(age / 5) + i * 3) % 4) == 0: continue
        q = 0.022 * (1.0 - 0.5 * t)
        qx, qy = px + 0.03 * math.sin(age * 0.05 + i), py + t * 0.55
        sx_, sy_ = tr([(qx, qy)])[0]
        sz = q * k
        fill_poly(dst, _rect(sx_ - sz, sy_ - sz, sx_ + sz, sy_ + sz), _c('#5ef0ff' if i % 2 else '#d05cff'), 0.8 * (1 - t) * al * gl,
                  additive=True)
    if (int(age) + fs * 11) % 97 < 3:                                                            # sursaut de glitch
        line_mask_draw(dst, [np.vstack([tr(poly), tr(poly[:1])])], _c('#5ef0ff'), width=max(1.0, 0.01 * k), alpha=0.6 * al, blur=1.0)


@_fx.fx('r_s09_debris_sol')
def _debris_sol(dst, cam, age, dur, seed, p):
    """DALLES ARRACHÉES posées sur la grille du sol (ruines d'un serveur). p : x, larg, n, graine"""
    age = float(age); z = cam.z
    al = X2._env(age, dur, 6.0, 6.0)
    r = rng(int(p.get('graine', 5)))
    x0 = float(p['x']); lg = float(p.get('larg', 60.0))
    for i in range(int(p.get('n', 5))):
        cx = x0 + (r.random() - 0.5) * lg; w = 6 + 16 * r.random(); h = 2.5 + 7 * r.random(); a = math.radians((r.random() - 0.5) * 50)
        ca, sa = math.cos(a), math.sin(a)
        loc = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
        piv = loc[0] if a > 0 else loc[1]
        pts = []
        for (u, v) in loc:
            u -= piv[0]; v -= piv[1]
            pts.append(cam.w2s(cx + piv[0] + u * ca - v * sa, max(0.0, v * ca + u * sa)))
        pts = np.array(pts, np.float32)
        fill_poly(dst, pts, _c('#22244a'), 0.96 * al)
        line_mask_draw(dst, [pts[[3, 2]]], _c('#7f86ff'), width=max(1.0, 0.5 * z), alpha=0.55 * al, blur=0.5)
        if r.random() < 0.5:
            mx, my = pts.mean(0)
            if (int(age / 6) + i) % 3:
                fill_poly(dst, _rect(mx - 0.6 * z, my - 0.6 * z, mx + 0.6 * z, my + 0.6 * z), _c('#5ef0ff'), 0.6 * al, additive=True)


@_fx.fx('r_s09_plaque')
def _plaque(dst, cam, age, dur, seed, p):
    """PLAQUE MÉTALLIQUE arrachée (panneau tourné vers la caméra). p : x (centre bas), yb, w, h, rot (degrés),
    hfac (raccourci 0..1 : 1 = debout, ~0,1 = à plat), alpha"""
    age = float(age); z = cam.z
    al = float(p.get('alpha', 1.0)) * X2._env(age, dur, 0.0, 4.0)
    if al <= 0.02: return
    x, yb, w, h = float(p['x']), float(p.get('yb', 0.0)), float(p.get('w', 40.0)), float(p.get('h', 26.0))
    hf = float(p.get('hfac', 1.0)); a = math.radians(float(p.get('rot', 0.0)))
    ca, sa = math.cos(a), math.sin(a)

    def tr(u, v):
        v *= hf
        return cam.w2s(x + u * ca - v * sa, yb + v * ca + u * sa)
    q = np.array([tr(-w / 2, 0), tr(w / 2, 0), tr(w / 2, h), tr(-w / 2, h)], np.float32)
    if hf < 0.35:                                                                                  # épaisseur (à plat)
        e = np.array([q[0], q[1], (q[1][0], q[1][1] + 1.6 * z), (q[0][0], q[0][1] + 1.6 * z)], np.float32)
        fill_poly(dst, e, _c('#181b22'), al)
    fill_poly(dst, q, _c('#3a404c'), al)
    fill_poly(dst, np.array([tr(-w / 2 + 2, 2), tr(w / 2 - 2, 2), tr(w / 2 - 2, h - 2), tr(-w / 2 + 2, h - 2)], np.float32),
              _c('#4c5462'), 0.9 * al)
    segs = [np.array([tr(-w / 2 + 2, h * f), tr(w / 2 - 2, h * f)], np.float32) for f in (0.33, 0.66)]
    line_mask_draw(dst, segs, _c('#23272f'), width=max(1.0, 0.35 * z), alpha=0.9 * al, blur=0.0, additive=False)
    for (u, v) in ((-w / 2 + 3.5, 3.5), (w / 2 - 3.5, 3.5), (w / 2 - 3.5, h - 3.5), (-w / 2 + 3.5, h - 3.5)):  # rivets
        sx_, sy_ = tr(u, v); rr = max(1.0, 0.6 * z)
        fill_poly(dst, _rect(sx_ - rr, sy_ - rr, sx_ + rr, sy_ + rr), _c('#8a94a4'), 0.9 * al)
    rays = [np.array([tr(-w * 0.3, h * 0.2), tr(w * 0.1, h * 0.75)], np.float32), np.array([tr(-w * 0.05, h * 0.15), tr(w * 0.3, h * 0.6)], np.float32)]
    line_mask_draw(dst, rays, _c('#1a1d24'), width=max(1.0, 0.25 * z), alpha=0.8 * al, blur=0.0, additive=False)
    vio = float(p.get('trace', 0.6)) * (0.7 + 0.3 * math.sin(age * 0.12))                          # résidu d'énergie violette
    if vio > 0.02 and hf > 0.35:
        sx_, sy_ = tr(w * 0.12, h * 0.55)
        X2._sglow(dst, sx_, sy_, 9 * z, 5 * z, X2._c3('violet'), 0.35 * vio * al, p=1.5)
    line_mask_draw(dst, [np.vstack([q, q[:1]])], _c('#7a8494'), width=max(1.0, 0.3 * z), alpha=0.7 * al, blur=0.0)


@_fx.fx('r_s09_bras')
def _bras(dst, cam, age, dur, seed, p):
    """BRAS ROBOTIQUE arraché, couché au sol (bleu nuit, plaques argent, articulations rouges qui luisent encore,
    câbles arrachés qui crachent des étincelles). p : x0 (épaule), x1 (bout des doigts), y (sol), lueur, etincelles"""
    age = float(age); z = cam.z
    al = X2._env(age, dur, 0.0, 4.0)
    x0, x1, y = float(p['x0']), float(p['x1']), float(p.get('y', 0.0))
    L = x1 - x0
    sh = (x0 + 4.0, y + 4.6); el = (x0 + L * 0.48, y + 3.6); wr = (x0 + L * 0.84, y + 4.6)
    W2 = cam.w2s
    sx0, sy0 = W2(x0 - 2, y); sx1, sy1 = W2(x1 + 2, y)
    fill_poly(dst, np.array([(sx0, sy0 - 0.8 * z), (sx1, sy1 - 0.8 * z), (sx1, sy1 + 1.2 * z), (sx0, sy0 + 1.2 * z)], np.float32),
              (0, 0, 0), 0.45 * al, blur=1.5 * z)

    def seg(a, b, t0, t1, col, hl):
        dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1.0; nx, ny = -dy / n, dx / n
        pts = [W2(a[0] + nx * t0 / 2, a[1] + ny * t0 / 2), W2(b[0] + nx * t1 / 2, b[1] + ny * t1 / 2),
               W2(b[0] - nx * t1 / 2, b[1] - ny * t1 / 2), W2(a[0] - nx * t0 / 2, a[1] - ny * t0 / 2)]
        fill_poly(dst, np.array(pts, np.float32), _c(col), al)
        hp = np.array([W2(a[0] + nx * t0 * 0.3, a[1] + ny * t0 * 0.3), W2(b[0] + nx * t1 * 0.3, b[1] + ny * t1 * 0.3)], np.float32)
        line_mask_draw(dst, [hp], _c(hl), width=max(1.0, 0.7 * z), alpha=0.85 * al, blur=0.0, additive=False)
        line_mask_draw(dst, [np.array([pts[0], pts[1]], np.float32), np.array([pts[3], pts[2]], np.float32)], _c('#0b0d14'),
                       width=max(1.0, 0.3 * z), alpha=0.9 * al, blur=0.0, additive=False)

    def disque(c, r, col, a_=1.0):
        t = np.linspace(0, 2 * math.pi, 20)
        fill_poly(dst, np.array([W2(c[0] + r * math.cos(q), c[1] + r * math.sin(q)) for q in t], np.float32), _c(col), a_ * al)
    # câbles arrachés à l'épaule
    cab = []
    for i, (col, dy, lg) in enumerate((('#111318', 1.0, 6.5), ('#a01c22', -0.6, 5.0), ('#c8a020', 0.3, 7.5))):
        pts = [W2(x0 + 2.0, y + 4.4 + dy * 0.8)]
        for k in range(1, 6):
            u = k / 5.0
            pts.append(W2(x0 + 2.0 - lg * u, y + 4.4 + dy * 0.8 - 3.5 * u * u + 0.6 * math.sin(u * 6 + i)))
        line_mask_draw(dst, [np.array(pts, np.float32)], _c(col), width=max(1.0, 0.75 * z), alpha=al, blur=0.0, additive=False)
        cab.append(pts[-1])
    seg(sh, el, 7.0, 6.0, '#22356e', '#c9d2de')                                                    # bras
    seg(el, wr, 5.6, 4.8, '#22356e', '#c9d2de')                                                    # avant-bras
    seg((el[0] + 1.5, el[1] + 1.2), (wr[0] - 2.0, wr[1] + 1.0), 1.2, 1.0, '#d0222c', '#ff6a5a')   # liseré rouge
    for k, ang in enumerate((25.0, 0.0, -28.0)):                                                   # main : trois doigts griffus
        a = math.radians(ang); a2 = math.radians(ang - 35)
        f1 = (wr[0] + 4.5 * math.cos(a), wr[1] + 4.5 * math.sin(a)); f2 = (f1[0] + 3.2 * math.cos(a2), f1[1] + 3.2 * math.sin(a2))
        seg(wr, f1, 1.9, 1.6, '#c9d2de', '#ffffff'); seg(f1, f2, 1.5, 0.6, '#9aa6b8', '#ffffff')
    disque(wr, 2.6, '#1a2650'); disque(sh, 4.6, '#1a2650'); disque(sh, 3.0, '#c9d2de'); disque(sh, 1.6, '#d0222c')
    disque(el, 3.2, '#1a2650'); disque(el, 1.7, '#d0222c')
    lu = float(p.get('lueur', 1.0)) * (0.55 + 0.45 * math.sin(age * 0.16))
    for c, r in ((el, 6.0), (sh, 7.0)):
        sx_, sy_ = W2(*c)
        X2._sglow(dst, sx_, sy_, r * z, r * z, X2._c3('rouge'), 0.45 * lu * al, p=1.8)
    if p.get('etincelles', True):                                                                  # étincelles des câbles
        r = rng(int(age // 3) * 13 + 7)
        for i, (cx_, cy_) in enumerate(cab):
            if r.random() < 0.55: continue
            segs = []
            for q in range(3):
                aa = r.random() * 6.28; ll = (1.0 + 2.5 * r.random()) * z
                segs.append(np.array([(cx_, cy_), (cx_ + ll * math.cos(aa), cy_ + ll * math.sin(aa))], np.float32))
            line_mask_draw(dst, segs, _c('#fff2c0'), width=max(1.0, 0.35 * z), alpha=0.95 * al, blur=0.4)
            X2._sglow(dst, cx_, cy_, 3.0 * z, 3.0 * z, X2._c3('or'), 0.6 * al, p=2.0)


@_fx.fx('r_s09_portail')
def _portail(dst, cam, age, dur, seed, p):
    """PORTAIL DISSIMULÉ : ovale vertical, presque invisible (miroitement) tant que ouv ≈ 0 ; ouvert : anneau violet et
    cyan, intérieur sombre où tournent des spirales, glyphes en orbite. p : x, y, r, ouv (fixe ou clés [(âge, v)…])"""
    age = float(age); z = cam.z
    o = float(X2._kf(p, 'ouv', age, 1.0)) * X2._env(age, dur, 0.0, 6.0)
    cx, cy = cam.w2s(p['x'], p['y'])
    R = float(p.get('r', 40.0)) * z
    t = np.linspace(0, 2 * math.pi, 64)
    if o < 0.12:                                                                                  # caché : miroitement
        k = 0.18 + 0.14 * math.sin(age * 0.09)
        for i in range(10):
            a = age * 0.02 + i * 0.628
            sx_, sy_ = cx + 0.62 * R * math.cos(a), cy + R * math.sin(a)
            if (int(age / 4) + i) % 3 == 0:
                X2._sglow(dst, sx_, sy_, 0.05 * R, 0.05 * R, X2._c3('violet'), k, p=2.0)
        line_mask_draw(dst, [np.stack([cx + 0.62 * R * np.cos(t), cy + R * np.sin(t)], 1).astype(np.float32)], _c('#9a6cff'),
                       width=max(1.0, 0.012 * R), alpha=0.12 + o, blur=2.0)
        return
    rx, ry = 0.62 * R * o, R * o
    X2._sglow(dst, cx, cy, rx * 1.9, ry * 1.5, X2._c3('violet'), 0.35 * o, p=1.5)
    ell = np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1).astype(np.float32)
    fill_poly(dst, ell, _c('#12082a'), 0.88 * min(1.0, o * 1.3))
    sp = []
    for j in range(5):                                                                            # spirales intérieures
        a0 = age * 0.09 + j * 1.2566
        u = np.linspace(0.12, 0.95, 18)
        a = a0 + u * 3.2
        sp.append(np.stack([cx + rx * u * np.cos(a), cy + ry * u * np.sin(a)], 1).astype(np.float32))
    line_mask_draw(dst, sp, _c('#6a3cff'), width=max(1.0, 0.03 * R), alpha=0.55 * o, blur=1.5)
    line_mask_draw(dst, sp[::2], _c('#40e0ff'), width=max(1.0, 0.012 * R), alpha=0.45 * o, blur=0.8)
    line_mask_draw(dst, [ell], _c('#8a3cf0'), width=max(2.0, 0.09 * R), alpha=0.85 * o, blur=2.5)
    line_mask_draw(dst, [ell], _c('#d8c8ff'), width=max(1.0, 0.025 * R), alpha=0.95 * o, blur=0.6)
    for i in range(14):                                                                           # glyphes en orbite
        a = -age * 0.05 + i * 0.4488
        gx, gy = cx + rx * 1.12 * math.cos(a), cy + ry * 1.08 * math.sin(a)
        q = 0.018 * R
        fill_poly(dst, _rect(gx - q, gy - q, gx + q, gy + q), _c('#5ef0ff' if i % 3 else '#e0b0ff'), 0.8 * o, additive=True)


# ================================================================================================ effets : l'atelier
_VID = {}


def _video(path):
    v = _VID.get(path)
    if v is None and path and os.path.exists(path):
        v = _VID[path] = np.load(path, mmap_mode='r')
    return v


SERVEURS = [('UNDERTALE', 'HORS LIGNE', '#ff6a5a'), ('FPE', 'ANALYSE EN COURS — 87 %', '#ffb84a'),
            ('SERVEUR 0412', 'DÉTRUIT', '#ff6a5a'), ('SERVEUR 0388', 'DÉTRUIT', '#ff6a5a'),
            ('SERVEUR 0731', 'PROTECTION : FAIBLE', '#9ff4ff'), ('SERVEUR 0155', 'PROTECTION : MOYENNE', '#9ff4ff')]
CARTE = [('FPE', 0.68, 0.55, 1), ('UNDERTALE', 0.28, 0.20, -1), ('SERVEUR 0412', 0.15, 0.62, -1), ('SERVEUR 0388', 0.42, 0.84, -1),
         ('SERVEUR 0731', 0.52, 0.30, 0), ('SERVEUR 0155', 0.86, 0.20, 0), ('SERVEUR 0920', 0.88, 0.84, 0), ('SERVEUR 0264', 0.08, 0.38, 0)]
LIENS = [(0, 4), (0, 5), (0, 6), (0, 3), (1, 4), (1, 7), (2, 7), (2, 3), (4, 5), (3, 6)]


@_fx.fx('r_s09_holo')
def _holo(dst, cam, age, dur, seed, p):
    """ÉCRAN HOLOGRAPHIQUE de l'atelier. p : x, y (centre), w, h (monde), mode (liste | stats | video | limiteur |
    createur | replay | carte), allume (fixe ou clés), couleur, video (chemin .npy), tape (âge où le nom s'écrit)"""
    age = float(age)
    al = float(X2._kf(p, 'allume', age, 1.0)) * X2._env(age, dur, 0.0, 6.0)
    if al <= 0.02: return
    if al < 0.98: al *= 0.5 + 0.5 * (((int(age * 0.8) * 7919) % 5) > 1)            # il s'allume en clignotant
    x, y, w, h = float(p['x']), float(p['y']), float(p['w']), float(p['h'])
    x0, y0 = cam.w2s(x - w / 2, y + h / 2); x1, y1 = cam.w2s(x + w / 2, y - h / 2)
    WW, HH = x1 - x0, y1 - y0
    if x1 < -40 or x0 > ui.W + 40 or y1 < -40 or y0 > ui.H + 40 or WW < 14: return
    col = p.get('couleur', '#38d8ff'); c = _c(col)
    rect = _rect(x0, y0, x1, y1)
    X2._sglow(dst, (x0 + x1) / 2, (y0 + y1) / 2, WW * 0.7, HH * 0.9, X2._c3(col), 0.16 * al, p=1.4)
    fill_poly(dst, rect, _c('#04121a'), 0.72 * al)
    fill_poly(dst, rect, c, 0.08 * al, additive=True)
    u = HH / 100.0
    tb = 13 * u
    fill_poly(dst, _rect(x0, y0, x1, y0 + tb), c, 0.22 * al, additive=True)
    mode = p.get('mode', 'liste')
    titres = dict(liste='SERVEURS ANALYSÉS', stats='STATISTIQUES — SERVEUR FPE', video='ENREGISTREMENT — FPE',
                  limiteur='METALLIX — MODÈLE 02', createur='PROJET METALLIX', replay='ENREGISTREMENT — ATELIER',
                  carte='ESPACE DISCORD — CARTE')
    _txt(dst, titres.get(mode, ''), x0 + 3 * u, y0 + 2.6 * u, 7.5 * u, '#dff8ff', al, spacing=1)
    if mode in ('video', 'replay'):                                                               # voyant REC
        if int(age / 14) % 2 == 0:
            rr = 2.4 * u; rx_, ry_ = x1 - 22 * u, y0 + tb / 2
            fill_poly(dst, _rect(rx_ - rr, ry_ - rr, rx_ + rr, ry_ + rr), _c('#ff3a2a'), al)
        _txt(dst, 'REC', x1 - 3 * u, y0 + 2.6 * u, 7.5 * u, '#ff8a7a', al, anchor='r')
    if mode == 'liste':
        hi = int(age / 22) % len(SERVEURS)
        for i, (nm, st, cc) in enumerate(SERVEURS):
            yy = y0 + tb + 3 * u + i * 14 * u
            if i == hi: fill_poly(dst, _rect(x0 + 1.5 * u, yy - 1.2 * u, x1 - 1.5 * u, yy + 11 * u), c, 0.18 * al, additive=True)
            _txt(dst, nm, x0 + 3 * u, yy, 8.5 * u, '#e8fbff', al)
            _txt(dst, st, x1 - 3 * u, yy, 8.0 * u, cc, al, font='monts', anchor='r')
    elif mode == 'stats':
        bx0, bx1, by1 = x0 + 4 * u, x0 + WW * 0.48, y1 - 8 * u
        for i in range(9):
            hh = (0.25 + 0.6 * (0.5 + 0.5 * math.sin(age * 0.05 + i * 1.3))) * 60 * u
            xa = bx0 + i * (bx1 - bx0) / 9.0
            fill_poly(dst, _rect(xa, by1 - hh, xa + (bx1 - bx0) / 13.0, by1), c, 0.55 * al, additive=True)
        for i, (lab, val) in enumerate((('MEMBRES', '1 204'), ('ACTIFS', '312'), ('PROTECTION', 'ÉLEVÉE'), ('FAILLES', '3'))):
            yy = y0 + tb + 6 * u + i * 19 * u
            _txt(dst, lab, x0 + WW * 0.50, yy, 6.5 * u, '#9fdcef', al, font='monts')
            _txt(dst, val, x1 - 4 * u, yy, 8.0 * u, '#ffb84a' if lab == 'FAILLES' else '#e8fbff', al, anchor='r')
        pts = np.array([(x0 + 4 * u + k * (WW - 8 * u) / 40.0, y1 - 4 * u - 3 * u * (1 + math.sin(age * 0.08 + k * 0.7))) for k in range(41)], np.float32)
        line_mask_draw(dst, [pts], c, width=max(1.0, 0.5 * u), alpha=0.8 * al, blur=0.5)
    elif mode == 'video':
        vx0, vy0 = x0 + 3 * u, y0 + tb + 3 * u
        vw = WW * 0.64; vh = vw * 9.0 / 16.0
        vh = min(vh, y1 - vy0 - 12 * u); vw = vh * 16.0 / 9.0
        vid = _video(p.get('video'))
        X0, Y0, X1, Y1 = int(vx0), int(vy0), int(vx0 + vw), int(vy0 + vh)
        if vid is not None and X1 - X0 > 8 and X1 - X0 < 3000:
            fr = vid[int(age / 3.0) % len(vid)]
            im = cv2.resize(np.ascontiguousarray(fr), (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_LINEAR)
            cx0, cy0, cx1, cy1 = max(0, X0), max(0, Y0), min(ui.W, X1), min(ui.H, Y1)
            if cx1 > cx0 and cy1 > cy0:
                sub = im[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0].astype(np.float32)
                sub = sub * np.array([0.92, 0.95, 0.80], np.float32) + np.array([18, 12, 0], np.float32)
                sub[::3] *= 0.86                                                                   # lignes de balayage
                roi = dst[cy0:cy1, cx0:cx1]
                roi[:] = np.clip(roi * (1 - 0.92 * al) + sub * 0.92 * al, 0, 255).astype(np.uint8)
        line_mask_draw(dst, [np.vstack([_rect(X0, Y0, X1, Y1), _rect(X0, Y0, X1, Y1)[:1]])], c, width=max(1.0, 0.4 * u), alpha=0.8 * al, blur=0.0)
        n_att = min(47, int(age / 3.2))
        _txt(dst, 'ATTAQUES ENREGISTRÉES : %d' % n_att, X0, Y1 + 2.5 * u, 7.0 * u, '#ffb84a', al)
        cx_ = X1 + 4 * u
        _txt(dst, 'ANALYSE', cx_, vy0, 7.0 * u, '#9fdcef', al)
        for i, nm in enumerate(('Ashura', 'Erzo', 'Evan', 'Ink', 'Luna')):
            yy = vy0 + 12 * u + i * 13 * u
            _txt(dst, nm, cx_, yy, 7.0 * u, '#e8fbff', al, font='monts')
            k = min(1.0, max(0.0, (age - 10 - 14 * i) / 40.0))
            fill_poly(dst, _rect(cx_, yy + 8 * u, x1 - 3 * u, yy + 10.5 * u), c, 0.18 * al, additive=True)
            fill_poly(dst, _rect(cx_, yy + 8 * u, cx_ + (x1 - 3 * u - cx_) * k, yy + 10.5 * u), _c('#ff5a4a' if k >= 1 else col), 0.85 * al,
                      additive=True)
    elif mode == 'limiteur':
        _txt(dst, 'PUISSANCE UTILISÉE', x0 + 4 * u, y0 + tb + 8 * u, 8.0 * u, '#9fdcef', al, font='monts')
        gx0, gx1, gy0, gy1 = x0 + 4 * u, x1 - 4 * u, y0 + tb + 24 * u, y0 + tb + 42 * u
        fill_poly(dst, _rect(gx0, gy0, gx1, gy1), c, 0.12 * al, additive=True)
        k = min(0.38, max(0.0, age / 60.0))
        fill_poly(dst, _rect(gx0, gy0, gx0 + (gx1 - gx0) * k, gy1), _c('#ffb84a'), 0.85 * al, additive=True)
        for i in range(1, 10):
            xx = gx0 + (gx1 - gx0) * i / 10.0
            line_mask_draw(dst, [np.array([(xx, gy0), (xx, gy1)], np.float32)], c, width=max(1.0, 0.3 * u), alpha=0.4 * al, blur=0.0)
        _txt(dst, '%d %%' % int(round(k * 100)), gx0 + (gx1 - gx0) * k + 2 * u, gy1 + 3 * u, 10 * u, '#ffd27a', al)
        _txt(dst, '100 %', gx1, gy1 + 3 * u, 7.0 * u, '#9fdcef', al, font='monts', anchor='r')
        if int(age / 10) % 2 == 0:                                                                # cadenas qui clignote
            lx, ly, ls = x0 + 10 * u, y1 - 20 * u, 6 * u
            fill_poly(dst, _rect(lx - ls, ly, lx + ls, ly + 1.4 * ls), _c('#f0b232'), al)
            tt = np.linspace(math.pi, 2 * math.pi, 12)
            line_mask_draw(dst, [np.stack([lx + 0.7 * ls * np.cos(tt), ly + 0.9 * ls * np.sin(tt)], 1).astype(np.float32)], _c('#f0b232'),
                           width=max(1.0, 0.35 * ls), alpha=al, blur=0.0, additive=False)
            _txt(dst, 'LIMITEUR', lx + 2 * ls, ly + 0.15 * ls, 8.5 * u, '#f0b232', al)
    elif mode == 'createur':
        tp = float(p.get('tape', 30.0))
        _txt(dst, 'CRÉATEUR DU PROJET', (x0 + x1) / 2, y0 + tb + 12 * u, 9 * u, '#cdb6ff', al, font='monts', anchor='c', spacing=2)
        mot = 'CHRONOX.'
        n = max(0, min(len(mot), int((age - tp) / 4.0) + 1)) if age >= tp else 0
        if n:
            sz = 27 * u; yy = y0 + tb + 34 * u
            if (int(age / 3) % 9) == 0:
                _txt(dst, mot[:n], (x0 + x1) / 2 - 1.2 * u, yy, sz, '#40e8ff', 0.5 * al, anchor='c', spacing=3)
                _txt(dst, mot[:n], (x0 + x1) / 2 + 1.2 * u, yy, sz, '#ff40d0', 0.5 * al, anchor='c', spacing=3)
            _txt(dst, mot[:n], (x0 + x1) / 2, yy, sz, '#c49cff', al, anchor='c', spacing=3)
            X2._sglow(dst, (x0 + x1) / 2, yy + sz * 0.5, WW * 0.35, sz * 0.7, X2._c3('violet'), 0.25 * al, p=1.5)
    elif mode == 'replay':
        segs = [np.array([(x0 + 3 * u, y1 - 10 * u - i * 8 * u), (x1 - 3 * u, y1 - 10 * u - i * 8 * u)], np.float32) for i in range(4)]
        line_mask_draw(dst, segs, c, width=max(1.0, 0.25 * u), alpha=0.25 * al, blur=0.0)
        _txt(dst, '00:%02d:%02d' % (int(age / 30) // 60, int(age / 30) % 60), x0 + 3 * u, y1 - 9 * u, 7 * u, '#9fdcef', al, font='monts')
        _txt(dst, 'INTRUS : Ashura, Erzo', x1 - 3 * u, y1 - 9 * u, 7 * u, '#ffb84a', al, font='monts', anchor='r')
    elif mode == 'carte':
        P = [(x0 + WW * (0.06 + 0.88 * q[1]), y0 + tb + (HH - tb) * (0.08 + 0.84 * q[2])) for q in CARTE]
        segs = [np.array([P[a], P[b]], np.float32) for a, b in LIENS]
        line_mask_draw(dst, segs, c, width=max(1.0, 0.35 * u), alpha=0.45 * al, blur=0.4)
        for k, (a, b) in enumerate(LIENS):                                                        # données qui circulent
            t = (age * 0.02 + k * 0.37) % 1.0
            qx, qy = P[a][0] + (P[b][0] - P[a][0]) * t, P[a][1] + (P[b][1] - P[a][1]) * t
            fill_poly(dst, _rect(qx - 0.8 * u, qy - 0.8 * u, qx + 0.8 * u, qy + 0.8 * u), _c('#dff8ff'), 0.8 * al, additive=True)
        for (nm, _, _, st), (px, py) in zip(CARTE, P):
            rr = (5.0 if st == 1 else 3.0) * u
            cc = '#ff5a4a' if st == 1 else ('#5a6470' if st == -1 else col)
            tt = np.linspace(0, 2 * math.pi, 20)
            fill_poly(dst, np.stack([px + rr * np.cos(tt), py + rr * np.sin(tt)], 1).astype(np.float32), _c(cc), 0.9 * al, additive=(st != -1))
            if st == 1:
                rp = rr * (1.6 + 1.2 * ((age * 0.025) % 1.0))
                line_mask_draw(dst, [np.stack([px + rp * np.cos(tt), py + rp * np.sin(tt)], 1).astype(np.float32)], _c('#ff5a4a'),
                               width=max(1.0, 0.5 * u), alpha=0.8 * al * (1 - (age * 0.025) % 1.0), blur=0.5)
            if st == -1:
                line_mask_draw(dst, [np.array([(px - rr, py - rr), (px + rr, py + rr)], np.float32),
                                     np.array([(px - rr, py + rr), (px + rr, py - rr)], np.float32)], _c('#ff5a4a'),
                               width=max(1.0, 0.4 * u), alpha=0.8 * al, blur=0.0)
            _txt(dst, nm, px, py + rr + 1.5 * u, (9.0 if st == 1 else 6.0) * u, '#ffd0c8' if st == 1 else '#cfeaf5', al,
                 font='montbold' if st == 1 else 'monts', anchor='c')
        sw = x0 + WW * ((age * 0.008) % 1.0)                                                       # balayage
        fill_poly(dst, _rect(sw - 2 * u, y0 + tb, sw + 2 * u, y1), c, 0.10 * al, additive=True)
    for i in range(5):                                                                            # lignes de balayage
        yy = y0 + ((age * 0.9 + i * HH / 5.0) % HH)
        line_mask_draw(dst, [np.array([(x0, yy), (x1, yy)], np.float32)], c, width=max(1.0, 0.3 * u), alpha=0.10 * al, blur=0.5)
    line_mask_draw(dst, [np.vstack([rect, rect[:1]])], c, width=max(1.5, 0.6 * u), alpha=0.85 * al, blur=1.0)


@_fx.fx('r_s09_noir')
def _noir(dst, cam, age, dur, seed, p):
    """#30 : la salle encore dans le noir ; les colonnes de capsules (mur d = 520) s'allument une à une depuis le centre
    (p : cx = centre monde ; la caméra reçue est celle de la profondeur du mur)"""
    age = float(age); per, x0 = NOIR['per'], NOIR['x0']
    kc = int(round((float(p['cx']) - x0) / per))
    half = (ui.W / 2) / cam.z
    ka = int(math.floor((cam.cx - half - x0) / per)) - 1; kb = int(math.ceil((cam.cx + half - x0) / per)) + 1
    ks = list(range(ka, kb + 1))
    g = np.array([gain_colonne(age, k - kc) for k in ks], np.float32)
    if g.min() >= 0.999: return
    sx = np.array([cam.w2s(x0 + per * k, 100.0)[0] for k in ks], np.float32)
    px = np.arange(ui.W, dtype=np.float32)
    row = g[np.clip(np.searchsorted((sx[1:] + sx[:-1]) / 2, px), 0, len(g) - 1)]
    kk = int(max(3, abs(sx[1] - sx[0]) * 0.2)) | 1
    row = cv2.blur(row[None, :], (kk, 1))[0]
    g8 = np.clip(row * 128.0, 0, 128).astype(np.uint16)
    dst[:] = ((dst.astype(np.uint16) * g8[None, :, None]) >> 7).astype(np.uint8)


@_fx.fx('r_s09_tel')
def _tel(dst, cam, age, dur, seed, p):
    """TÉLÉPHONE d'Ashura : il copie les données (barre de progression). p : x, y (attaché), copie (images), w, h"""
    age = float(age); z = cam.z
    al = X2._env(age, dur, 3.0, 4.0)
    w, h = float(p.get('w', 4.0)), float(p.get('h', 7.0))
    x0, y0 = cam.w2s(p['x'] - w / 2, p['y'] + h / 2); x1, y1 = cam.w2s(p['x'] + w / 2, p['y'] - h / 2)
    fill_poly(dst, ui.rrect(x0, y0, x1, y1, 0.8 * z), _c('#101216'), al)
    m = 0.35 * z
    fill_poly(dst, _rect(x0 + m, y0 + 2 * m, x1 - m, y1 - 2 * m), _c('#0a3a4c'), al)
    X2._sglow(dst, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 1.6, (y1 - y0) * 1.1, X2._c3('cyan'), 0.35 * al, p=1.6)
    k = min(1.0, max(0.0, (age - 6) / float(p.get('copie', 90.0))))
    bx0, bx1, by = x0 + 2 * m, x1 - 2 * m, (y0 + y1) / 2 + 0.6 * z
    fill_poly(dst, _rect(bx0, by, bx1, by + 0.8 * z), _c('#12505e'), al)
    fill_poly(dst, _rect(bx0, by, bx0 + (bx1 - bx0) * k, by + 0.8 * z), _c('#40e8ff' if k < 1 else '#57f287'), al, additive=True)
    _txt(dst, 'COPIE' if k < 1 else 'COPIÉ', (x0 + x1) / 2, y0 + 1.2 * z, 0.75 * z, '#dff8ff', al, anchor='c')
    _txt(dst, '%d %%' % int(k * 100), (x0 + x1) / 2, by + 1.1 * z, 0.85 * z, '#dff8ff', al, anchor='c')


@_fx.fx('r_s09_pod')
def _pod(dst, cam, age, dur, seed, p):
    """CAPSULE isolée au milieu de l'atelier. couche 'fond' (socle, fond du tube, liquide qui se vide) ou 'verre' (vitre
    qui remonte dans la coiffe). p : x, w, h, ouv (fixe ou clés)"""
    age = float(age); z = cam.z
    al = X2._env(age, dur, 0.0, 4.0)
    x, w, h = float(p['x']), float(p.get('w', 34.0)), float(p.get('h', 62.0))
    o = float(X2._kf(p, 'ouv', age, 0.0))
    W2 = cam.w2s
    yb, yt = 9.0, 9.0 + h
    if p.get('couche', 'fond') == 'fond':
        a0, b0 = W2(x - w * 0.66, 0.0); a1, b1 = W2(x + w * 0.66, yb)
        fill_poly(dst, _rect(a0, b1, a1, b0), _c('#2a2e36'), al)
        fill_poly(dst, _rect(a0, b1, a1, b1 + 0.8 * z), _c('#6a727e'), al)
        c0, d0 = W2(x - w / 2, yt); c1, d1 = W2(x + w / 2, yb)
        fill_poly(dst, _rect(c0, d0, c1, d1), _c('#0c2c38'), 0.95 * al)
        m0, n0 = W2(x - 2.0, yt - 3.0); m1, n1 = W2(x + 2.0, yb + 3.0)
        fill_poly(dst, _rect(m0, n0, m1, n1), _c('#2fd0ff'), (0.16 + 0.22 * o) * al, additive=True)
        X2._sglow(dst, (m0 + m1) / 2, (n0 + n1) / 2, (c1 - c0) * 0.45, (d1 - d0) * 0.55, X2._c3('cyan'), (0.10 + 0.15 * o) * al, p=1.4)
        ribs = [np.array([W2(x - w / 2, yb + h * q / 6.0), W2(x + w / 2, yb + h * q / 6.0)], np.float32) for q in range(1, 6)]
        line_mask_draw(dst, ribs, _c('#163a48'), width=max(1.0, 0.4 * z), alpha=0.9 * al, blur=0.0, additive=False)
        for sx_ in (x - w / 2, x + w / 2):
            q0, r0 = W2(sx_ - 1.8, yt); q1, r1 = W2(sx_ + 1.8, yb)
            fill_poly(dst, _rect(q0, r0, q1, r1), _c('#3c434e'), al)
            fill_poly(dst, _rect(q0, r0, q0 + 0.6 * z, r1), _c('#8a94a4'), 0.8 * al)
        lv = max(0.0, 1.0 - o * 1.6)
        if lv > 0.01:
            ly = yb + (h - 4) * lv
            e0, f0 = W2(x - w / 2, ly)
            fill_poly(dst, _rect(c0, f0, c1, d1), _c('#1fb8d8'), 0.32 * al, additive=True)
            line_mask_draw(dst, [np.array([(c0, f0), (c1, f0)], np.float32)], _c('#9ff4ff'), width=max(1.0, 0.3 * z), alpha=0.6 * al, blur=0.5)
            X2._sglow(dst, (c0 + c1) / 2, (f0 + d1) / 2, (c1 - c0) * 0.9, (d1 - f0) * 0.6 + 2, X2._c3('cyan'), 0.30 * al * lv, p=1.5)
        g0, h0 = W2(x - w * 0.6, yt + 12); g1, h1 = W2(x + w * 0.6, yt)
        fill_poly(dst, _rect(g0, h0, g1, h1), _c('#2a2e36'), al)
        fill_poly(dst, _rect(g0, h1 - 0.8 * z, g1, h1), _c('#5a626e'), al)
        for q in (-0.3, 0.0, 0.3):
            line_mask_draw(dst, [np.array([W2(x + q * w, yt + 12), W2(x + q * w * 1.6, yt + 80)], np.float32)], _c('#121418'),
                           width=max(1.0, 0.9 * z), alpha=al, blur=0.0, additive=False)
        lt0, lt1 = W2(x + w * 0.3, yb - 3)
        fill_poly(dst, _rect(lt0 - 0.8 * z, lt1 - 0.8 * z, lt0 + 0.8 * z, lt1 + 0.8 * z), _c('#ff3a2a' if o > 0 else '#40e8ff'), al, additive=True)
    else:
        if o >= 0.99: return
        top = yt; bot = yb + (h) * o
        c0, d0 = W2(x - w / 2, top); c1, d1 = W2(x + w / 2, bot)
        if d1 <= d0 + 1: return
        fill_poly(dst, _rect(c0, d0, c1, d1), _c('#1fb8d8'), 0.10 * al, additive=True)
        fill_poly(dst, _rect(c0 + 0.6 * z, d0, c0 + 1.4 * z, d1), _c('#ffffff'), 0.28 * al, additive=True)
        fill_poly(dst, _rect(c1 - 1.2 * z, d0, c1 - 0.8 * z, d1), _c('#ffffff'), 0.14 * al, additive=True)
        line_mask_draw(dst, [np.array([(c0, d1), (c1, d1)], np.float32)], _c('#9ff4ff'), width=max(1.0, 0.4 * z), alpha=0.7 * al, blur=0.3)
        for q in range(6):                                                                         # bulles
            bx = c0 + (c1 - c0) * ((q * 0.37 + 0.1) % 1.0)
            by = d1 - ((age * 0.6 + q * 23) % max(1.0, d1 - d0))
            fill_poly(dst, _rect(bx - 0.4 * z, by - 0.4 * z, bx + 0.4 * z, by + 0.4 * z), _c('#bff8ff'), 0.5 * al, additive=True)


@_fx.fx('r_s09_porte')
def _porte(dst, cam, age, dur, seed, p):
    """PORTE BLINDÉE en travers du couloir (face avant d0, fond d1) ; casse=True : il ne reste que le cadre déchiré ;
    sortie=True : l'issue, grande ouverte sur une lumière blanche. p : x (face gauche), ep, h, d0, d1, label"""
    age = float(age)
    al = X2._env(age, dur, 0.0, 3.0)
    x, ep, h = float(p['x']), float(p.get('ep', 16.0)), float(p.get('h', 160.0))
    d0, d1 = float(p.get('d0', -34.0)), float(p.get('d1', 150.0))
    cf, _ = depth_cam(cam, d0); cb, _ = depth_cam(cam, d1)
    if p.get('sortie'):
        a0, b0 = cb.w2s(x, 0.0); a1, b1 = cb.w2s(x + 60.0, 118.0)
        X2._sglow(dst, (a0 + a1) / 2, (b0 + b1) / 2, (a1 - a0) * 1.5, (b0 - b1) * 0.9, X2._c3('#dff4ff'), 0.9 * al, p=1.3)
        fill_poly(dst, _rect(a0, b1, a1, b0), _c('#eaf6ff'), 0.95 * al)
        fill_poly(dst, _rect(a0 - 0.8 * cb.z * 4, b1 - cb.z * 6, a1 + cb.z * 3, b1), _c('#16181c'), al)
        _txt(dst, 'SORTIE', (a0 + a1) / 2, b1 - cb.z * 16, cb.z * 9, '#57f287', al, anchor='c', spacing=2)
        f0, g0 = cam.w2s(x - 40, 0.0); f1, g1 = cam.w2s(x + 100, 0.0)
        X2._sglow(dst, (f0 + f1) / 2, g0, (f1 - f0) * 0.7, cam.z * 10, X2._c3('#dff4ff'), 0.35 * al, p=1.5)
        return
    if p.get('casse'):
        for yy0, yy1 in ((h - 14, h), (0, 6)):
            q = np.array([cf.w2s(x, yy0), cf.w2s(x + ep, yy0), cf.w2s(x + ep, yy1), cf.w2s(x, yy1)], np.float32)
            fill_poly(dst, q, _c('#2c3038'), al)
        r = rng(int(x))
        segs = []
        for k in range(6):
            yy = h - 14 - 10 * r.random(); xx = x + ep * r.random()
            segs.append(np.array([cf.w2s(xx, h - 14), cf.w2s(xx + 2 * (r.random() - 0.5), yy)], np.float32))
        line_mask_draw(dst, segs, _c('#4a505a'), width=max(1.0, 0.8 * cf.z), alpha=al, blur=0.0, additive=False)
        return
    side = x if cam.cx < x else x + ep                                                             # face latérale visible
    q = np.array([cf.w2s(side, 0), cb.w2s(side, 0), cb.w2s(side, h), cf.w2s(side, h)], np.float32)
    fill_poly(dst, q, _c('#2a2e36'), al)
    for f in (0.25, 0.5, 0.75):
        line_mask_draw(dst, [np.array([cf.w2s(side, h * f), cb.w2s(side, h * f)], np.float32)], _c('#1a1d23'), width=max(1.0, 0.5 * cf.z),
                       alpha=al, blur=0.0, additive=False)
    fr = np.array([cf.w2s(x, 0), cf.w2s(x + ep, 0), cf.w2s(x + ep, h), cf.w2s(x, h)], np.float32)
    fill_poly(dst, fr, _c('#4a525e'), al)
    for k in range(9):                                                                             # bandes de danger
        yy0 = 8 + k * 6.0
        qq = np.array([cf.w2s(x, yy0), cf.w2s(x + ep, yy0 + 4), cf.w2s(x + ep, yy0 + 7), cf.w2s(x, yy0 + 3)], np.float32)
        fill_poly(dst, qq, _c('#d8b02a') if k % 2 == 0 else _c('#1a1a1c'), 0.95 * al)
    line_mask_draw(dst, [np.vstack([fr, fr[:1]])], _c('#1a1d23'), width=max(1.0, 0.6 * cf.z), alpha=al, blur=0.0, additive=False)
    lx, ly = cf.w2s(x + ep / 2, h * 0.62)
    k = 0.5 + 0.5 * math.sin(age * 0.3)
    fill_poly(dst, _rect(lx - 1.6 * cf.z, ly - 1.6 * cf.z, lx + 1.6 * cf.z, ly + 1.6 * cf.z), _c('#ff3a2a'), al)
    X2._sglow(dst, lx, ly, 9 * cf.z, 9 * cf.z, X2._c3('rouge'), 0.5 * k * al, p=1.8)
    tx, ty = cf.w2s(x + ep / 2, h * 0.80)
    _txt(dst, p.get('label', ''), tx, ty, cf.z * 4.0, '#d8b02a', al, anchor='c')


@_fx.fx('r_s09_passerelle')
def _passerelle(dst, cam, age, dur, seed, p):
    """PASSERELLE DE MAINTENANCE (caillebotis + garde-corps) d'un bout (xa, ya) à l'autre (xb, yb) : on la pilote en
    déplaçant ses deux bouts (elle se décroche puis tombe). p : xa, ya, xb, yb, attache (câbles tant qu'elle tient)"""
    age = float(age); z = cam.z
    al = X2._env(age, dur, 0.0, 3.0)
    xa, ya, xb, yb = float(p['xa']), float(p['ya']), float(p['xb']), float(p['yb'])
    dx, dy = xb - xa, yb - ya; n = math.hypot(dx, dy) or 1.0; nx, ny = -dy / n, dx / n
    W2 = cam.w2s
    ep = 5.0
    dalle = np.array([W2(xa, ya), W2(xb, yb), W2(xb - nx * ep, yb - ny * ep), W2(xa - nx * ep, ya - ny * ep)], np.float32)
    fill_poly(dst, dalle, _c('#30353e'), al)
    segs = []
    for k in range(int(n / 8) + 1):                                                                # treillis
        u = k * 8 / n; v = min(1.0, u + 4 / n)
        segs.append(np.array([W2(xa + dx * u, ya + dy * u), W2(xa + dx * v - nx * ep, ya + dy * v - ny * ep)], np.float32))
    line_mask_draw(dst, segs, _c('#15181d'), width=max(1.0, 0.5 * z), alpha=al, blur=0.0, additive=False)
    hr = 10.0                                                                                      # garde-corps
    rail = np.array([W2(xa + nx * hr, ya + ny * hr), W2(xb + nx * hr, yb + ny * hr)], np.float32)
    posts = [np.array([W2(xa + dx * u, ya + dy * u), W2(xa + dx * u + nx * hr, ya + dy * u + ny * hr)], np.float32) for u in np.linspace(0, 1, 7)]
    line_mask_draw(dst, [rail] + posts, _c('#d8b02a'), width=max(1.0, 0.7 * z), alpha=0.9 * al, blur=0.0, additive=False)
    line_mask_draw(dst, [np.array([W2(xa, ya), W2(xb, yb)], np.float32)], _c('#7a8290'), width=max(1.0, 0.4 * z), alpha=al, blur=0.0)
    if p.get('attache', True):
        cab = [np.array([W2(xa + dx * u, ya + dy * u), W2(xa + dx * u, 172.0)], np.float32) for u in (0.08, 0.92)]
        line_mask_draw(dst, cab, _c('#16181c'), width=max(1.0, 0.8 * z), alpha=al, blur=0.0, additive=False)


# ================================================================================================ musique, extrait vidéo
def extrait_s06():
    """images de l'enregistrement montré sur l'écran (#20) : extrait du rendu de s06 (Metallix contre Ashura, Erzo
    arrive), bas de l'image (sous-titres) retiré -> work/s09/s06_extrait.npy (10 i/s, 480 x 270)"""
    os.makedirs(WORK, exist_ok=True)
    p = os.path.join(WORK, 's06_extrait.npy')
    if os.path.exists(p): return p
    src = os.path.join(film2.OUT, 's06.mp4')
    if not os.path.exists(src): return None
    w, h = 480, 270
    cmd = ['ffmpeg', '-v', 'error', '-ss', '32.6', '-t', '6.6', '-i', src, '-vf',
           'fps=10,crop=iw*0.86:ih*0.86:iw*0.07:0,scale=%d:%d' % (w, h), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, np.uint8)
    arr = arr[:(len(arr) // (w * h * 3)) * w * h * 3].reshape(-1, h, w, 3)
    if len(arr) < 10: return None
    np.save(p, arr)
    return p


def musique_s09(D, mk):
    """compose la musique : A (Ominous Technology, bouclée) de musA0 à l'alerte ; B (Alert! Outsider!) de l'alerte au
    Chaos Control, sa partie intense (64 s) calée sur le départ de la poursuite ; A reprise du début pour Chronox."""
    import soundfile as sf
    sr = 48000
    A, _ = sf.read(kit._musique_48k(MUS_A), dtype='float32', always_2d=True)
    B, _ = sf.read(kit._musique_48k(MUS_B), dtype='float32', always_2d=True)
    n = int((D.N + 90) / 30.0 * sr)
    out = np.zeros((n, 2), np.float32)

    def fondus(x, fi, fo):
        m = len(x); i = np.arange(m, dtype=np.float32)
        g = np.clip(i / max(1.0, fi * sr), 0, 1) * np.clip((m - i) / max(1.0, fo * sr), 0, 1)
        return x * g[:, None]

    def boucle(src, L, debut=1.0, fin=69.0, reprise=10.0, xf=3.0):
        res = np.zeros((int(L * sr) + 1, 2), np.float32); pos = 0; s0 = debut; nx = int(xf * sr)
        while pos < len(res):
            seg = src[int(s0 * sr):int(fin * sr)].copy()
            i = np.arange(len(seg), dtype=np.float32)
            if pos > 0: seg *= np.sin(np.clip(i / nx, 0, 1) * math.pi / 2)[:, None]
            seg *= np.cos(np.clip((i - (len(seg) - nx)) / nx, 0, 1) * math.pi / 2)[:, None]
            m = min(len(seg), len(res) - pos); res[pos:pos + m] += seg[:m]
            pos += len(seg) - nx; s0 = reprise
        return res

    def pose(seg, f0):
        i0 = int(f0 / 30.0 * sr); m = max(0, min(len(seg), n - i0))
        out[i0:i0 + m] += seg[:m]
    a0, al = mk['musA0'], mk['alerte']
    pose(fondus(boucle(A, (al - a0) / 30.0 + 1.6), 2.5, 1.6), a0)
    bp, cc = mk['poursuite'], mk['cc']
    debut_b = max(0.0, 64.0 - (bp - al) / 30.0)
    LB = (cc - al) / 30.0 + 0.3
    pose(fondus(B[int(debut_b * sr):int((debut_b + LB) * sr)].copy(), 0.3, 0.3), al)
    c0 = mk['musC0']
    LC = min(68.0, (D.N - c0) / 30.0)
    pose(fondus(A[0:int(LC * sr)].copy(), 1.5, 3.0), c0)
    os.makedirs(WORK, exist_ok=True)
    nom = 'musique_s09_%d_%d_%d_%d_%d_n%d' % (a0, al, bp, cc, c0, D.N)
    p = os.path.join(WORK, nom + '.wav')
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(WORK, 'musique_s09_*.wav')) + glob.glob(os.path.join(kit.WORK, 'musique', 'musique_s09_*_48k.wav')):
            os.remove(old)
        sf.write(p, out, sr, subtype='FLOAT')
    cred = (CREDIT_A + ' — extraits %.0f–69 s (boucle par fondu enchaîné) puis 0–%.0f s ; ' % (1.0, LC) +
            CREDIT_B + ' — extrait %.1f–%.1f s' % (debut_b, debut_b + LB))
    return p, debut_b, cred


# ================================================================================================ la scène
def build(duree=200.0):
    D, S = kit.scene(duree, vue='r2:espace:morts', lumiere='espace')
    F = film2.Film(D, 9)
    A = F.acteur('Ashura', x=-150.0, face=1, pose='neutre')
    R = F.acteur('Erzo', x=-108.0, face=1, pose='neutre_3_4_calme')
    X = F.acteur('Chronox', x=-90.0, face=-1, pose='neutre')
    M1, M2, M3, M4, M5 = [kit.acteur(D, 'metallix2', 3000.0 + 60 * k, face=1, pose='immobile_eteint') for k in range(5)]
    HA = kit.acteur(D, 'ashura', 3500.0, face=1, pose='neutre')               # hologrammes de l'enregistrement (#46)
    HR = kit.acteur(D, 'erzo', 3550.0, face=1, pose='neutre_3_4_calme')
    for a in (A, R, X, M1, M2, M3, M4, M5, HA, HR): a.visible = False
    vid = extrait_s06()
    # ---- Metallix en capsules (mur du fond, d = 512) : colonnes x = 90 + 180 k, deux niveaux
    CAPS = {}
    for k in range(-9, 7):
        xx = NOIR['x0'] + NOIR['per'] * k
        for rang, yy in ((0, 31.0), (1, 189.0)):
            if rang == 0 and abs(xx + 90.0) < 1: continue                    # cachée derrière « PROTOTYPE 01 / MODÈLE 02 »
            m = kit.acteur(D, 'metallix2', xx, face=1, d=512.0, pose='immobile_eteint')
            m.y = yy; m.sx = m.sy = 1.72; m.shadow = False; m.visible = False; m.alpha = 0.92
            m.persp = True                                                    # sx/sy voulus (capsules du fond) : hors garde-fou d'échelle
            constr = rang == 1 and k in (-4, 1, 4)                            # encore en construction : métal brut
            if constr: m.sil = (52, 50, 56)
            CAPS[m] = dict(k=k, rang=rang, constr=constr)
    lum = dict(etat='nuit', t0=0, kc=0)
    lieu = dict(v='espace')
    etat = dict(alarme=0.0)
    cours = {}
    murs = []
    C = None

    # ---------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def gp(a, taille=None, tete=0.11, **kw):
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = ((taille or 1.0) * ui.H / hb) if hb > 1.45 * h else ((taille or 1.15) * ui.H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / ui.H, **kw)

    def insert(label, x, y, d, z, duree=90, pousse=1.03, cote=0.5):
        """plan serré sur un objet (x, y) à la profondeur d : horizon à sa hauteur -> centré verticalement"""
        s = z * 300.0 / (300.0 + d)
        return kit._coupe(D, 'insert', label, x - (cote - 0.5) * ui.W / s, y, z, y, duree, True, pousse)

    def garde(*es):
        for e in es:
            if e is not None: e['keep'] = True
        return es[0] if len(es) == 1 else es

    def stop(*es):
        for e in es:
            if e is not None: D.stop_fx(e, 0)

    def marche(a, x1, anim='marche', vit=2.3, fps=12, fin=None):
        a.visible = True; a.face = sgn(x1 - a.x) or a.face
        a.play(anim, fps=fps, loop='loop')
        yield from D.move(a, x=x1, dur=max(2, int(abs(x1 - a.x) / vit)), e='lin')
        if fin: a.pose(fin)

    def glisse(a, x1, vit=6.0, fin='neutre'):
        """Ashura se déplace en patinant (sa course), puis freine"""
        a.visible = True; a.face = sgn(x1 - a.x) or a.face
        a.play('court', fps=22, loop='loop')
        son('combat/whoosh/whoosh_vetement_02', 0.35, at=a)
        yield from D.move(a, x=x1 - a.face * 9.0, dur=max(2, int(abs(x1 - a.x) / vit)), e='lin')
        a.play('freine', fps=24, loop='once')
        son('combat/chutes/glissade_legere_01', 0.4, at=a)
        yield from D.move(a, x=x1, dur=10, e='out')
        if fin: a.pose(fin)

    def poses(a, suite):
        for nom, n in suite:
            a.pose(nom)
            yield n

    def tache(gen): return kit.maintenant(D, gen)

    def jusqua(cond, maxi=150):
        n = 0
        while not cond() and n < maxi:
            n += 1
            yield 1

    def ambiance():
        """vraies ambiances enregistrées, relancées tant que le lieu ne change pas (coupées net au changement)"""
        cur = None; t = 0; evs = []
        while True:
            if lieu['v'] != cur:
                for e in evs:
                    e['dur'] = max(0.3, (D.f - e['f']) / 30.0 + 0.4); e['fo'] = 0.4
                evs = []; cur = lieu['v']; t = 0
            if t == 0:
                if cur == 'espace':
                    evs = [son('tech/propulseurs/grondement_grave_continu_02', 0.34, dur=20.0, fi=1.2, fo=1.2)]
                elif cur in ('usine', 'usine2'):
                    evs = [son('tech/machines/serveur_nas_en_marche_01', 0.16, dur=20.0, fi=1.2, fo=1.2),
                           son('tech/propulseurs/grondement_grave_continu_01', 0.24, dur=20.0, fi=1.2, fo=1.2)]
                elif cur == 'couloir':
                    evs = [son('tech/propulseurs/grondement_grave_continu_01', 0.18, dur=20.0, fi=0.6, fo=1.2)]
            if cur == 'espace' and t % 210 == 90:
                son('tech/glitch/interference_hf_0%d' % (1 + (t // 210) % 6), 0.16, dur=2.5, fi=0.3, fo=0.8)
            if cur in ('usine', 'usine2') and t % 270 == 130:
                son('puissance/electricite/bourdonnement_ht_0%d' % (1 + (t // 270) % 4), 0.10, dur=5.0, fi=1.0, fo=1.5)
            t += 1
            if t >= 18 * 30: t = 0
            yield 1

    def eclairage():
        """les Metallix des capsules prennent la lumière de leur colonne (#30) ; alarme : pulsation rouge brève"""
        va = decor2.variante('usine', 'int_alarme', 'capsules'); amp = 0.0; k = 0
        while True:
            st = lum['etat']
            for m, c in CAPS.items():
                if not m.visible: continue
                g = 0.40 if st == 'nuit' else (gain_colonne(D.f - lum['t0'], c['k'] - lum['kc']) if st == 'revele' else 1.0)
                m.mul = (TEINTE[0] * g, TEINTE[1] * g, TEINTE[2] * g)
            amp += (etat['alarme'] - amp) * 0.15
            if amp > 0.01 and lieu['v'] == 'usine':
                b = dict(D.bg); b['mix'] = (va, max(0.0, amp * (0.30 + 0.25 * math.sin(k * 2 * math.pi / 22.0)))); D.bg = b
            elif D.bg.get('mix'):
                b = dict(D.bg); b.pop('mix', None); D.bg = b
            k += 1
            yield 1

    def net(on):
        """plans serrés sur le mur du fond : mise au point sur le mur (flou de profondeur du décor réduit)"""
        b = dict(D.bg)
        if on: b['dof'] = 2.5
        else: b.pop('dof', None)
        D.bg = b

    def caps_visibles(on):
        for m in CAPS: m.visible = on

    # ---- poursuite : déplacements continus
    def court(a, vit, anim, fps=None):
        C._libere(a); a.rot = 0.0
        cours[a] = dict(v=vit, anim=anim, fps=fps, cible=None)

    def suit(a, cible, ecart, anim, fps=None, vmax=13.0, arret=None):
        C._libere(a); a.rot = 0.0
        cours[a] = dict(v=None, anim=anim, fps=fps, cible=cible, ecart=ecart, vmax=vmax, arret=arret)

    def arrete(a):
        cours.pop(a, None)

    def course():
        k = 0
        while True:
            for a, c in list(cours.items()):
                if c['cible'] is None: dx = c['v']
                else:
                    vc = cours[c['cible']].get('ve', 0.0) if c['cible'] in cours else 0.0
                    dx = max(0.0, min(c['vmax'], vc + (c['cible'].x - c['ecart'] - a.x) * 0.22))
                if a.char != 'metallix2':                                # une porte fermée arrête les fuyards
                    for mx in murs:
                        if a.x < mx - 30.0: dx = max(0.0, min(dx, mx - 48.0 - a.x))
                c['ve'] = dx
                if dx < 1.2 and c.get('arret'):
                    if a.anim != c['arret']: a.pose(c['arret'])
                else:
                    if a.anim != c['anim']: a.play(c['anim'], fps=c['fps'], loop='loop')
                    a.x += dx
                a.face = 1
                if dx > 3 and (k + 3 * len(a.name) + int(a.x) % 5) % 9 == 0 and a.y < 2:
                    if a.char == 'metallix2': son('tech/pas_robot/pas_metal_beton_%02d' % (1 + k % 10), 0.30, at=a)
                    else: son('combat/pas/course_beton_0%d' % (1 + k % 7), 0.30, at=a, dur=0.5, fo=0.15)
            k += 1
            yield 1

    def laser(M, cible, dur=7, apres=None, reprend=None):
        """tir du bras-canon de M vers le point cible (fixé au moment du tir) ; apres(tx, ty) : impact"""
        arrete(M); C._libere(M); M.face = 1; M.pose('tir_main')
        yield 3
        x0, y0 = C._bouche(M)
        tx, ty = cible
        C.son('tir', 0.55, at=M)
        e = D.fx('r_trainee', 60, 'over', x=x0, y=y0, x2=x0 + 1.0, y2=y0, l=3.0, couleur='rouge', alpha=1.0, fadeout=1.0)
        D.fx('r_lueur', 7, 'over', x=x0, y=y0, r=9.0, couleur='rouge', intensite=1.2, sol=False)
        for i in range(1, dur + 1):
            u = i / float(dur)
            D.fx_set(e, x=x0 + (tx - x0) * max(0.0, u - 0.4), y=y0 + (ty - y0) * max(0.0, u - 0.4), x2=x0 + (tx - x0) * u, y2=y0 + (ty - y0) * u)
            yield 1
        C.stop([e], 3)
        if apres: apres(tx, ty)
        else:
            C.effet('choc', tx, ty, 0.5, 'red', 0.0); C.son('explosion1', 0.5, at=tx)
            if ty < 6:
                decor2.degat(D, tx, 'brulure', 9.0); C.effet('poussiere', tx, 0.0, 0.4)
        yield 4
        if reprend: reprend()

    def defonce(a, porte, coup, vite=1.25):
        """Erzo défonce une porte blindée : son poing touche la face gauche de la porte à l'image de contact"""
        arrete(a); C._libere(a)
        m = S.move_def(a, coup)
        a.face = 1; a.play(m['anim'], fps=m['fps'] * vite, loop='once')
        reach, hy = C._portee(a, m)
        pre = max(1, int(round(m['contact'] * 30.0 / (m['fps'] * vite))))
        xc = porte['p']['x'] - reach + 1.0
        C.son('whoosh3', 0.6, at=a)
        x0 = a.x
        for i in range(1, pre + 1):
            a.x = x0 + (xc - x0) * ease(i / float(pre), 'out')
            yield 1
        hx, hyw = porte['p']['x'], a.y + hy
        if hx in murs: murs.remove(hx)
        stop(porte)
        garde(D.fx('r_s09_porte', 100000, 'under', **dict(porte['p'], casse=True)))
        D.fx('r_debris', 70, 'over', x=hx + 8, y=hyw, n=16, force=9.0, dir=12.0, ouverture=70.0, g=0.45, sol=0.0, matiere='metal', taille=7.0)
        D.fx('r_debris', 60, 'over', x=hx + 6, y=hyw + 30, n=8, force=6.0, dir=40.0, ouverture=60.0, g=0.45, sol=0.0, matiere='metal', taille=10.0)
        C.effet('choc', hx, hyw, 1.0, 'fire', 0.0); C.effet('etincelles', hx, hyw, 1.0, 'white', 0.0)
        C.effet('poussiere', hx + 10, 0.0, 0.8, sens=1)
        decor2.choc(D, hx, hyw, 0.6)
        C.son('puissance/metal/metal_fracas_0%d' % (3 if coup == 'grand_direct' else 6), 0.95, at=hx)
        C.son('metal4', 0.8, at=hx, coup=4); C.son('puissance/metal/metal_tordu_02', 0.55, at=hx)
        C.rig.coup(1.0, 0.0, 0.7); C.rig.interet(hx, hyw, 0.8)
        D.mark('contact_porte_%d' % D.f)
        kit.impact(D, a, 'porte blindée', 4, 'Erzo défonce une porte (%s)' % coup)
        post = int(round((len(a.sh.anim(m['anim'])['frames']) - 1 - m['contact']) * 30.0 / (m['fps'] * vite)))
        yield max(3, min(8, post))

    def porte(x, label):
        p = dict(x=x, ep=16.0, h=160.0, d0=-34.0, d1=150.0, label=label)
        e = garde(D.fx('r_s09_porte', 100000, 'under', **p))
        return e

    # ---------------------------------------------------------------- décor de l'espace mort
    FRAGS = [(-430, 125, 900, 70, 1, 4, 1.2), (-170, 210, 1400, 95, 2, -3, 2.0), (160, 95, 620, 46, 3, 6, 0.8), (390, 185, 1100, 82, 4, -5, 1.5),
             (660, 115, 820, 60, 5, 3, 1.0), (-660, 62, 520, 40, 6, -7, 0.6), (930, 235, 1700, 110, 7, 2, 2.4), (-60, 270, 2300, 125, 8, -2, 3.0),
             (540, 50, 360, 26, 9, 8, 0.4), (-320, 40, 300, 22, 10, -6, 0.3), (1180, 140, 980, 64, 11, 5, 1.2), (-900, 170, 1200, 80, 12, -4, 1.6)]

    def pose_espace():
        es = [garde(D.fx('r_s09_fragment', 100000, 'under', x=float(x), y=float(y), d=float(d), taille=float(t), forme=fo, angle=float(an),
                         flou=float(fl), houle=2.0 + 0.02 * t)) for (x, y, d, t, fo, an, fl) in FRAGS]
        for (x, d, n, lg, g) in ((150.0, 34.0, 5, 70.0, 3), (-250.0, 60.0, 4, 60.0, 4), (360.0, 46.0, 5, 80.0, 6), (-480.0, 30.0, 3, 50.0, 8),
                                 (20.0, 90.0, 4, 90.0, 9)):
            es.append(garde(D.fx('r_s09_debris_sol', 100000, 'under', x=x, d=d, n=n, larg=lg, graine=g)))
        return es

    # ---------------------------------------------------------------- décor de l'atelier
    HOLOS = dict(liste=dict(x=-560.0, y=92.0, d=110.0, w=72.0, h=38.0, mode='liste'),
                 stats=dict(x=-430.0, y=108.0, d=230.0, w=70.0, h=42.0, mode='stats'),
                 limiteur=dict(x=-470.0, y=46.0, d=30.0, w=44.0, h=28.0, mode='limiteur'),
                 video=dict(x=40.0, y=98.0, d=380.0, w=106.0, h=60.0, mode='video', video=vid, allume=0.0),
                 central=dict(x=-175.0, y=238.0, d=470.0, w=170.0, h=82.0, mode='createur', couleur='#9a7cff', allume=0.0))
    POD = dict(x=150.0, d=70.0, w=34.0, h=62.0)
    atelier = {}

    def pose_atelier(lumiere):
        decor2.pose(D, 'usine', lumiere=lumiere, etat='capsules', garde=False)
        for k in list(atelier): stop(atelier.pop(k))
        for k, h in HOLOS.items():
            atelier[k] = garde(D.fx('r_s09_holo', 100000, 'over', **h))
        atelier['pod_f'] = garde(D.fx('r_s09_pod', 100000, 'under', x=POD['x'], d=POD['d'], w=POD['w'], h=POD['h'], couche='fond', ouv=0.0))
        atelier['pod_v'] = garde(D.fx('r_s09_pod', 100000, 'over', x=POD['x'], d=POD['d'] - 1.0, w=POD['w'], h=POD['h'], couche='verre', ouv=0.0))

    def allume(cle, dur=24):
        e = atelier[cle]; a0 = D.now_s() - e.get('t0s', e['t0']) if D.warp else D.f - e['t0']
        D.fx_set(e, allume=[(a0, 0.0), (a0 + dur, 1.0)])

    # ================================================================ la scène
    def main():
        nonlocal C
        C = combat2.Combat(D, S, R, A, bornes=(-2700.0, 2700.0))
        CM.kit_ashura(C, A)
        R.sh.add_anim('releve_erzo', ['r14_6', 'r11_23', 'r11_24', 'r11_25', 'r11_26', 'r11_27'], fps=12)
        C.regle(R, coups_sol=['direct_gauche', 'grand_direct', 'direct_rapide_b', 'grand_direct_b', 'coup_de_pied_avant', 'uppercut_enflamme'],
                coups_air=['uppercut_tournoyant', 'grand_direct_b', 'direct_rapide_b'], lanceur='uppercut_enflamme', smash='grand_direct_b',
                scheme='fire', vitesse=18.0, garde='neutre_garde_profil', touche=('touche', 0), projete='touche', a_terre=('tombe_assis_sonne', 4),
                se_releve='releve_erzo', course='sprint', saut='bond_poing_leve', chute='chute', atterrit='atterrit', boule=('bond_poing_leve', 1),
                derape=('derape', 2), charge=('poings_entrechoques', 2), essouffle='assis_epuise')
        for m in (M1, M2, M3, M4):
            C.inscrit(m); CM.kit_metallix(C, m); C.regle(m, a_terre='ko_assis')
        C.camera(False)
        C.poussiere = 'beton'; C.matiere = 'metal'
        D.go(ambiance(), 'real'); D.go(eclairage(), 'fx'); D.go(course(), 'act')

        # ============================================================ #0 : l'espace mort, fragments de serveurs
        esp = pose_espace()
        kit.plan_large(D, 60.0, z=2.3, pieds=0.72, duree=96, pousse=1.06, label='serveurs morts à la dérive')
        son('tech/glitch/champ_electromagnetique_03', 0.22, dur=3.5, fi=0.5, fo=1.0)
        yield 70
        kit.plan_large(D, -110.0, z=4.2, pieds=0.78, duree=140, label='arrivée par Chaos Control')
        yield 10
        for a, x in ((A, -150.0), (R, -108.0)):
            D.fx('r_teleport', 18, 'over', x=x, y=0.0, h=35.0, couleur='or', sens=-1, force=1.0)
            a.warp(x, 0.0); a.visible = True; a.face = 1
        son('puissance/teleportation/apparition_claque_01', 0.8, at=A); son('puissance/teleportation/teleport_whoosh_02', 0.5, at=A)
        decor2.lumiere(D, -130.0, 20.0, '#ffd27a', 0.8, 110.0, 16)
        A.play('chaos_control_reapparition_sol', loop='once'); R.pose('neutre_3_4_calme')
        yield 16
        A.pose('neutre')
        yield 10
        R.face = -1; R.pose('regarde_en_haut_fixe')
        yield 22
        R.face = 1
        yield 14
        # ============================================================ #1–3 : « ton plan »
        A.face = 1; R.face = -1; R.pose('neutre_3_4_calme')
        kit.champ(D, R, A, duree=200, label='champ : Erzo')
        yield 6
        yield from F.L(1, pose='explique_bras_ouverts', apres='neutre_3_4_calme')
        kit.contrechamp(D, A, R, duree=80, label='contrechamp : Ashura')
        yield 4
        yield from F.L(2, pose='neutre')
        kit.champ(D, R, A, duree=110, label='champ : Erzo')
        yield 4
        yield from F.L(3, pose='blase_yeux_mi_clos', apres='blase_yeux_mi_clos', pause=18)
        # ============================================================ #4 : traces d'énergie de Chronox
        D.mark('musA0')
        TR = -30.0
        trs = [garde(D.fx('r_lueur', 100000, 'under', x=TR, y=0.0, r=42.0, couleur='violet', intensite=0.95, sol=True, pulsation=0.5)),
               garde(D.fx('r_eclair', 100000, 'over', x=TR, y=3.0, r=15.0, n=2, couleur='violet', rythme=4, alpha=0.85, epaisseur=0.4))]
        for dx_, t_ in ((-17.0, 12.0), (0.0, 17.0), (15.0, 10.0)): decor2.degat(D, TR + dx_, 'brulure', t_)

        def fumee_traces(n=70):
            D.fx('r_ombre', n, 'under', mode='fumee', x=TR, y=0.0, n=7, taille=7.0, etale=24.0, montee=0.22, couleur='sombre', alpha=0.85)
        A.face = 1; R.face = 1; R.pose('neutre_3_4_calme')
        kit.plan_large(D, -90.0, z=4.6, pieds=0.78, duree=80, label='des traces violettes au sol')
        fumee_traces(60)
        yield 18
        A.pose('regard_baisse')
        son('tech/glitch/champ_electromagnetique_05', 0.28, at=TR, dur=3.0, fi=0.3, fo=1.0)
        yield 40
        insert('traces de Chronox', TR, 8.0, 0.0, 10.5, duree=70, pousse=1.05)
        fumee_traces(66)
        son('puissance/teleportation/magie_resonance_02', 0.30, dur=4.0, fo=2.0)
        yield 62
        # ============================================================ #5 : la plaque, le bras robotique
        PL = 78.0
        bras = garde(D.fx('r_s09_bras', 100000, 'under', x0=60.0, x1=98.0, y=0.0, d=6.0, lueur=1.0, etincelles=False))
        pl = garde(D.fx('r_s09_plaque', 100000, 'over', x=PL, yb=0.0, w=40.0, h=26.0, rot=4.0, hfac=1.0, d=-6.0, trace=0.7))
        A.warp(-75.0, 0.0); A.pose('regard_baisse'); A.face = 1
        R.warp(10.0, 0.0)
        kit.plan_large(D, 40.0, z=4.8, pieds=0.78, duree=210, label='Erzo soulève une plaque')
        yield from marche(R, 50.0, vit=2.4, fps=12, fin='neutre_3_4_calme')
        yield 8
        R.play('s_accroupit', fps=10, loop='once')
        son('combat/whoosh/whoosh_vetement_04', 0.3, at=R)
        yield 12
        R.play('bras_tendus_devant', fps=8, loop='once')
        son('puissance/metal/metal_racle_01', 0.6, at=PL)
        for i in range(1, 13):
            D.fx_set(pl, yb=9.0 * ease(i / 12.0, 'out'), rot=4.0 - 3.0 * i / 12.0)
            yield 1
        yield 8
        R.play('pousse', fps=14, loop='once')
        yield 4
        for i in range(1, 11):
            u = ease(i / 10.0, 'in')
            D.fx_set(pl, x=PL + 48.0 * u, rot=1.0 - 34.0 * u, yb=9.0 + 4.0 * math.sin(u * math.pi))
            yield 1
        for i in range(1, 7):
            u = i / 6.0
            D.fx_set(pl, rot=-33.0 + 33.0 * u, yb=9.0 * (1 - u), hfac=1.0 - 0.88 * u)
            yield 1
        son('combat/metal/metal_tres_lourd_02', 0.85, at=PL + 48); son('puissance/metal/tole_02', 0.5, at=PL + 48)
        C.effet('poussiere', PL + 48.0, 0.0, 0.7); decor2.choc(D, PL + 48.0, 0.0, 0.35); D.cam.shake(4, 8)
        D.fx_set(bras, etincelles=True)
        son('puissance/electricite/court_circuit_02', 0.45, at=80.0)
        R.pose('s_accroupit', 3)
        yield 30
        # ============================================================ #6–8 : « Ashura. » ; il s'approche ; le même métal
        R.face = -1
        gp(R, duree=70)
        yield 6
        yield from F.L(6, pause=14)
        R.face = 1
        kit.plan_large(D, 0.0, z=4.6, pieds=0.78, duree=60, label='Ashura s\'approche')
        yield 6
        yield from glisse(A, 24.0, vit=6.0, fin='regard_baisse')
        yield 12
        insert('le bras robotique', 80.0, 7.0, 6.0, 15.0, duree=70, pousse=1.05)
        son('puissance/electricite/arc_electrique_02', 0.35, at=80.0)
        yield 58
        A.face = 1
        gp(A, duree=110)
        yield 6
        yield from F.L(8, pose='regard_baisse', apres='neutre')
        R.pose('main_a_la_joue_dubitatif'); R.face = -1
        kit.champ(D, R, A, duree=110, label='champ : Erzo')
        yield 4
        yield from F.L(9)
        kit.contrechamp(D, A, R, duree=70, label='contrechamp : Ashura')
        yield 4
        yield from F.L(10, pose='neutre', pause=20)
        # ============================================================ #11 : le portail dissimulé
        PO = 250.0
        portail = garde(D.fx('r_s09_portail', 100000, 'under', x=PO, y=42.0, r=40.0, d=8.0, ouv=0.06))
        R.pose('neutre_3_4_calme'); R.face = 1; A.face = 1
        kit.plan_large(D, 150.0, z=4.0, pieds=0.78, duree=260, pousse=1.04, label='le portail dissimulé')
        A.pose('regarde_en_haut')
        son('tech/glitch/champ_electromagnetique_02', 0.25, at=PO, dur=2.5, fi=0.3, fo=0.8)
        yield 26
        tache(marche(R, 132.0, vit=2.3, fps=12, fin='neutre_3_4_calme'))
        yield from glisse(A, 172.0, vit=6.5, fin='neutre')
        yield 8
        A.pose('explique_main_tendue')
        son('puissance/teleportation/magie_resonance_01', 0.45, at=PO, dur=6.0, fo=2.5)
        son('puissance/electricite/bourdonnement_ht_02', 0.3, at=PO, dur=4.0, fi=0.5, fo=1.5)
        a0 = D.f
        for i in range(1, 27):
            D.fx_set(portail, ouv=0.06 + 0.94 * ease(i / 26.0, 'out3'))
            yield 1
        lp = garde(D.fx('r_lueur', 100000, 'under', x=PO, y=0.0, r=60.0, couleur='violet', intensite=0.8, sol=True, pulsation=0.3))
        decor2.lumiere(D, PO, 40.0, '#9a6cff', 0.9, 160.0, 120)
        R.pose('regarde_en_haut_fixe')
        yield 30
        A.pose('neutre')
        tache(marche(R, PO, vit=2.4, fps=12))
        yield 26
        A.play('court', fps=22, loop='loop')
        tache(D.move(A, x=PO, dur=14, e='in'))
        for i in range(1, 17):
            if R.x > PO - 30: R.alpha = max(0.0, R.alpha - 0.14); R.white = min(1.0, R.white + 0.15)
            if A.x > PO - 30: A.alpha = max(0.0, A.alpha - 0.18); A.white = min(1.0, A.white + 0.2)
            yield 1
        son('puissance/teleportation/teleport_envol_01', 0.6, at=PO)
        D.flash(10, alpha=0.85)
        A.visible = R.visible = False
        yield 10
        stop(*esp); stop(*trs); stop(bras, pl, portail, lp)

        # ============================================================ #12 : l'atelier (pénombre) — câbles, écrans
        lieu['v'] = 'usine'
        pose_atelier('int_nuit')
        caps_visibles(True); lum['etat'] = 'nuit'
        M1.warp(POD['x'], 9.0); M1.d = POD['d']; M1.visible = True; M1.pose('immobile_eteint'); M1.mul = (0.55, 0.52, 0.42); M1.shadow = False
        sortie = garde(D.fx('r_s09_portail', 60, 'under', x=-660.0, y=42.0, r=40.0, d=8.0, ouv=[(0, 1.0), (24, 1.0), (52, 0.0)]))
        for a, x in ((A, -650.0), (R, -680.0)):
            a.warp(x, 0.0); a.visible = True; a.alpha = 1.0; a.white = 0.0; a.face = 1
        A.pose('garde_prete'); R.pose('neutre_garde_profil')
        kit.plan_large(D, -560.0, z=4.2, pieds=0.78, duree=150, label="l'atelier, dans la pénombre")
        D.flash(6, alpha=0.5)
        son('puissance/teleportation/disparition_pop_02', 0.5, at=-660.0)
        yield 30
        R.face = -1
        yield 14
        R.face = 1
        tache(marche(R, -560.0, vit=2.2, fps=12, fin='neutre_3_4_calme'))
        yield 50
        insert('écran : serveurs analysés', HOLOS['liste']['x'], HOLOS['liste']['y'], HOLOS['liste']['d'], 26.0, duree=90, pousse=1.04)
        son('tech/bips/bip_appareil_01', 0.35); son('tech/clavier/bouton_interface_04', 0.3, f=D.f + 22)
        yield 76
        insert('écran : statistiques de FPE', HOLOS['stats']['x'], HOLOS['stats']['y'], HOLOS['stats']['d'], 26.0, duree=70, pousse=1.04)
        son('tech/scan/scanner_lent_01', 0.3, dur=2.0, fo=0.6)
        yield 60
        # ============================================================ #13–16 : la capsule vide
        A.warp(-262.0, 0.0); R.warp(-300.0, 0.0); A.face = R.face = 1
        A.pose('neutre'); R.pose('neutre_3_4_calme')
        kit.plan_large(D, -210.0, z=4.4, pieds=0.78, duree=80, label='les capsules')
        yield 46
        net(True)
        insert('capsule « PROTOTYPE 01 »', -150.0, 75.0, 494.0, 10.0, duree=130, pousse=1.04, cote=0.36)
        yield 24
        F.carte(14, style='info', pos='hd', dur=104, slot=0, son='tech/bips/bip_appareil_02')
        yield 26
        F.carte(15, style='alerte', pos='hd', dur=78, slot=1, son='tech/bips/erreur_buzz_jeu_02')
        yield 84
        net(False)
        R.face = 1
        gp(R, duree=100)
        yield 6
        yield from F.L(16, pose='main_a_la_joue_dubitatif', apres='neutre_3_4_calme')
        # ============================================================ #17–19 : la seconde capsule
        net(True)
        insert('capsule « MODÈLE 02 »', -150.0, 75.0, 494.0, 10.0, duree=150, pousse=1.02, cote=0.36)
        D.cam.to(30, 'io', cx=D.cam.cx + 100.0)
        yield 40
        F.carte(18, style='info', pos='hd', dur=100, slot=0, son='tech/bips/bip_appareil_02')
        yield 26
        F.carte(19, style='ok', pos='hd', dur=74, slot=1, son='tech/bips/bip_appareil_03')
        yield 80
        net(False)
        # ============================================================ #20–23 : l'enregistrement du combat
        allume('video', 20)
        kit.plan_large(D, -150.0, z=4.0, pieds=0.78, duree=80, label="un écran s'allume")
        son('tech/machines/demarrage_serveur_nas_01', 0.35, dur=3.0, fo=1.0)
        yield 12
        A.pose('surprise')
        yield 30
        A.pose('neutre')
        insert("l'enregistrement du combat à FPE", HOLOS['video']['x'], HOLOS['video']['y'], HOLOS['video']['d'], 31.0, duree=170, pousse=1.03)
        son('tech/radio/parasites_radio_02', 0.18, dur=1.5, fo=0.6)
        son('tech/scan/balayage_radio_03', 0.2, f=D.f + 40)
        yield 160
        A.face = 1
        gp(A, duree=100)
        yield 4
        yield from F.L(21, pose='neutre', apres='bras_croises')
        gp(R, duree=100)
        yield 4
        yield from F.L(22, pose='parle_bouche_ouverte', apres='serieux_3_4')
        gp(A, duree=80)
        yield 4
        yield from F.L(23, pose='yeux_fermes_tete_basse', apres='neutre', pause=18)
        # ============================================================ #24–29 : le limiteur
        R.face = -1; R.pose('serieux_3_4')
        gp(R, duree=50, label='Erzo aperçoit autre chose')
        yield 34
        insert('écran : limiteur', HOLOS['limiteur']['x'], HOLOS['limiteur']['y'], HOLOS['limiteur']['d'], 24.0, duree=120, pousse=1.04, cote=0.37)
        son('tech/bips/bip_onduleur_02', 0.35)
        yield 30
        F.carte(25, style='role', pos='hd', slot=0, dur=96, son='tech/bips/acces_refuse_buzzer_02', scale=1.15)
        yield 96
        R.pose('tete_baissee_de_face')
        gp(R, duree=60, pousse=1.05, label="silence d'Erzo")
        yield 48
        R.pose('montre_du_bras'); R.face = -1
        gp(R, duree=100)
        yield 4
        yield from F.L(27, apres='serieux_3_4')
        A.face = -1; A.pose('neutre')
        gp(A, duree=150, pousse=1.05, label='Ashura comprend')
        yield 20
        A.pose('surprise')
        yield 18
        A.pose('regard_baisse')
        yield 14
        yield from F.L(29, pose='poings_serres', apres='poings_serres', pause=24)
        # ============================================================ #30 : les lumières s'allument rangée par rangée
        pose_atelier('int_neon')
        for k in ('video',): D.fx_set(atelier[k], allume=1.0)
        A.warp(-205.0, 0.0); R.warp(-150.0, 0.0)
        A.pose('dos_tourne'); R.pose('de_dos'); A.face = 1; R.face = -1
        CX = -178.0
        noir = garde(D.fx('r_s09_noir', 260, 'under', d=520.0, cx=CX))
        lum.update(etat='revele', t0=D.f, kc=int(round((CX - NOIR['x0']) / NOIR['per'])))
        z0 = 4.4
        kit._coupe(D, 'large', 'les lumières s\'allument rangée par rangée', CX, 78.0, z0, 30.0, None, False, 1.0)
        yield 6
        D.cam.to(150, 'io', z=3.0, cy=76.0)
        for n in range(0, 9):
            son('tech/machines/gros_interrupteur_industriel_0%d' % (1 + n % 3), 0.55 - 0.03 * n, f=D.f + NOIR['delay'] - 6 + n * NOIR['step'])
        for (kx, yy) in ((-4, 189.0), (1, 189.0), (4, 189.0)):                # soudure des Metallix en construction
            xx = NOIR['x0'] + NOIR['per'] * kx
            for j in range(5):
                D.fx('r_eclair', 7, 'over', x=xx + 14.0, y=yy + 40.0, r=3.0, n=1, couleur='blanc', d=505.0, delay=70 + 30 * j + 9 * kx % 13)
                C.effet('etincelles', xx + 14.0, yy + 40.0, 0.45, 'gold', 250.0, d=505.0, delay=70 + 30 * j + 9 * kx % 13)
        son('tech/lasers/soudure_arc_01', 0.25, f=D.f + 100); son('tech/lasers/soudure_arc_03', 0.22, f=D.f + 160)
        yield 176
        lum['etat'] = 'jour'
        stop(noir)
        D.mark('lumieres')
        yield 14
        R.pose('regarde_en_haut_fixe'); R.face = 1
        gp(R, duree=110)
        yield 6
        yield from F.L(31, apres='regarde_en_haut_fixe', pause=16)
        # ============================================================ #32–33 : l'écran central : CHRONOX.
        R.pose('de_dos'); R.face = -1
        z1 = 3.0
        kit._coupe(D, 'large', "l'écran central s'allume", CX, 100.0, z1, 30.0, 90, True, 1.04)
        allume('central', 22)
        D.fx_set(atelier['central'], tape=D.f - atelier['central']['t0'] + 70.0)
        son('tech/machines/demarrage_serveur_nas_01', 0.35, dur=3.0, fo=0.8); son('tech/glitch/interference_gsm_02', 0.2, dur=1.5, fo=0.5)
        yield 50
        h = HOLOS['central']
        insert('CHRONOX.', h['x'], h['y'], h['d'], 22.0, duree=110, pousse=1.04)
        for j in range(8): son('tech/clavier/bouton_interface_0%d' % (1 + j % 9), 0.35, f=D.f + 20 + 4 * j)
        son('tech/notifications/ding_instrument_grave_01', 0.5, f=D.f + 52)
        yield 100
        A.pose('regarde_en_haut'); A.face = 1
        gp(A, duree=100)
        yield 4
        yield from F.L(34)
        R.pose('main_a_la_joue_dubitatif'); R.face = -1
        gp(R, duree=110)
        yield 4
        yield from F.L(35)
        A.face = 1; A.pose('neutre')
        gp(A, duree=90)
        yield 4
        yield from F.L(36, pose='neutre', apres='neutre', pause=16)
        # ============================================================ #37 : Ashura copie les données ; une capsule s'ouvre
        A.pose('main_au_menton'); A.face = 1
        tel = garde(D.fx('r_s09_tel', 220, 'over', attach=A, off=(11.4, 20.2), copie=110.0, w=3.4, h=6.0))
        gp(A, duree=100, label='Ashura copie les données')
        son('tech/bips/bip_touche_talkie_02', 0.4, at=A); son('tech/scan/scanner_rapide_01', 0.25, f=D.f + 20)
        yield 60
        R.pose('serieux_3_4'); R.face = -1
        gp(R, duree=60, label='Erzo surveille')
        yield 18
        R.face = 1
        yield 24
        kit.plan_large(D, POD['x'] - 16.0, z=7.5, pieds=0.72, duree=150, label="une capsule s'ouvre")
        pv, pf = atelier['pod_v'], atelier['pod_f']
        ag = D.f - pv['t0']
        D.fx_set(pv, ouv=[(ag, 0.0), (ag + 34, 1.0)]); D.fx_set(pf, ouv=[(ag, 0.0), (ag + 34, 1.0)])
        son('tech/propulseurs/vapeur_sifflement_01', 0.7, at=POD['x']); son('tech/servos/verin_pneumatique_02', 0.5, at=POD['x'])
        for j in range(3):
            D.fx('r_poussiere', 60, 'over', x=POD['x'] + (j - 1) * 10.0, y=12.0, n=6, taille=9.0, couleur='blanche', dir=90.0, vitesse=1.2,
                 montee=0.6, alpha=0.55, d=POD['d'] - 2.0, delay=j * 4)
        yield 40
        M1.pose('activation', 0)
        yield 10
        M1.face = -1; M1.pose('activation', 1); M1.eyes = dict(YEUX); M1.mul = None
        son('tech/servos/mecanisme_robot_03', 0.5, at=M1); son('tech/bips/bip_appareil_03', 0.4, at=M1)
        decor2.lumiere(D, POD['x'], 40.0, '#ff3a2a', 0.5, 50.0, 30)
        yield 24
        M1.play('decolle', loop='once')
        tache(D.move(M1, x=POD['x'] - 22.0, y=0.0, dur=10, e='io', arc=6.0))
        for i in range(10):
            M1.d = POD['d'] - (POD['d'] - 20.0) * (i + 1) / 10.0
            yield 1
        M1.pose('atterrit', 1); M1.shadow = True
        son('tech/pas_robot/pas_robot_lourd_02', 0.6, at=M1); D.cam.shake(3, 6)
        yield 10
        M1.pose('garde')
        yield 12
        # ============================================================ #38–41 : alerte ; les yeux rouges ; « Cours. »
        D.mark('alerte')
        etat['alarme'] = 1.0
        son('tech/alarmes/alarme_evacuation_02', 0.45, dur=5.0, fo=1.5)
        A.pose('surprise'); R.pose('colere_garde_face'); A.face = 1; R.face = 1
        kit.plan_a_deux(D, A, R, duree=110, pousse=1.04, label='alerte')
        F.info('SÉCURITÉ', F.texte(38), style='alerte', pos='haut', dur=100, scale=1.3)
        yield 64
        gp(R, duree=60)
        yield 4
        yield from F.L(39, pose='serieux_3_4', pause=8)
        etat['alarme'] = 0.35
        A.pose('recul_effraye'); R.pose('de_dos')
        XI = 540.0
        allumes = set()
        insert("les yeux rouges s'allument", XI, 141.0, 512.0, 11.0, duree=80, pousse=1.04)
        proches = sorted([m for m in CAPS if abs(m.x - XI) < 250 and not CAPS[m]['constr']], key=lambda m: (abs(m.x - XI), -CAPS[m]['rang']))
        for j, m in enumerate(proches):
            m.pose('activation', 1); m.eyes = dict(YEUX); allumes.add(m)
            son('tech/servos/mecanisme_robot_0%d' % (1 + j % 5), 0.40, at=m); son('tech/bips/bip_appareil_0%d' % (1 + j % 3), 0.22, at=m)
            yield 8
        yield 16
        z2 = 3.0
        kit._coupe(D, 'large', "des dizaines de Metallix s'éveillent", CX, 78.0, z2, 30.0, 100, True, 1.03)
        kd, kp = z2 * 300.0 / 812.0, z2 * 300.0 / 170.0

        def lueur_yeux(m):                                    # halo rouge (lisible en plan large), jamais par-dessus un pilier flou
            sx_ = ui.W / 2 + (m.x - CX) * kd
            for kk in range(-4, 5):
                xp = 380.0 + 760.0 * kk
                if abs(sx_ - (ui.W / 2 + (xp - CX) * kp)) < 22.0 * kp + 12.0: return
            D.fx('r_lueur', 110, 'over', x=m.x + 1.0, y=m.y + 47.0, d=511.0, r=6.0, couleur='rouge', intensite=0.75, sol=False, fadein=3)
        for m in allumes: lueur_yeux(m)
        reste_ = sorted([m for m in CAPS if m not in allumes and not CAPS[m]['constr']], key=lambda m: (abs(m.x - CX), CAPS[m]['rang']))
        for j, m in enumerate(reste_):
            m.pose('activation', 1); m.eyes = dict(YEUX); allumes.add(m); lueur_yeux(m)
            if j % 4 == 0: son('tech/servos/mecanisme_robot_0%d' % (1 + (j // 4) % 5), 0.30, at=m)
            if j % 6 == 0: son('tech/bips/bip_appareil_0%d' % (1 + j % 3), 0.16, at=m)
            yield 2
        yield 34
        etat['alarme'] = 0.0
        R.pose('colere_garde_face'); R.face = 1
        gp(R, duree=80)
        yield 2
        yield from F.L(41, pos='cri', pause=4)
        R.face = 1; R.play('sprint', fps=16, loop='loop')
        son('combat/pas/course_beton_03', 0.4, at=R, dur=0.6, fo=0.2)
        yield from D.move(R, x=R.x + 120.0, dur=12, e='in')
        yield 1

        # ============================================================ #42–45 : poursuite dans les couloirs
        lieu['v'] = 'couloir'
        decor2.pose(D, 'usine', lumiere='int_neon', etat='couloir', garde=False)
        for k in list(atelier): stop(atelier.pop(k))
        caps_visibles(False)
        stop(tel)
        P1X, P2X, EXX = -1880.0, -300.0, 520.0
        PSA, PSB = -1290.0, -1130.0
        SA = PSB + 60.0                                       # là où Ashura s'arrête pour faire tomber la passerelle
        p1 = porte(P1X, 'B-07'); p2 = porte(P2X, 'B-08')
        murs[:] = [P1X, P2X]
        ex = garde(D.fx('r_s09_porte', 100000, 'under', x=EXX, sortie=True, d1=150.0))
        pas_ = garde(D.fx('r_s09_passerelle', 100000, 'over', xa=PSA, ya=122.0, xb=PSB, yb=122.0, d=-4.0))
        R.warp(-2260.0, 0.0); A.warp(-2330.0, 0.0); R.face = A.face = 1
        for m, x in ((M1, -2600.0), (M2, -2700.0)):
            m.warp(x, 0.0); m.d = 0.0; m.visible = True; m.shadow = True; m.mul = None; m.eyes = dict(YEUX)
        D.mark('poursuite')
        C.sujets(R, A, meneur=R); C.camera(True, coupe=True)
        court(R, 9.0, 'sprint', 16); suit(A, R, 62.0, 'court', 22, vmax=13.0, arret='garde_prete')
        suit(M1, R, 300.0, 'court', 24, vmax=12.0); suit(M2, R, 400.0, 'court', 24, vmax=12.0)
        yield from jusqua(lambda: R.x >= P1X - 52.0, 90)
        yield from defonce(R, p1, 'grand_direct')                                                   # porte 1
        court(R, 9.0, 'sprint', 16)
        yield from jusqua(lambda: R.x >= P1X + 110.0, 60)
        C.sujets(R, A, M1, meneur=R)
        for j in range(2):                                                                         # Ashura se téléporte entre les tirs
            cible = (A.x + 26.0, 2.0)
            D.go(laser(M1, cible, dur=6, reprend=lambda: suit(M1, R, 230.0, 'court', 24, vmax=12.5)), 'act')
            yield 6
            arrete(A)
            yield from C.teleport(A, x=R.x + 60.0 if j == 0 else min(R.x + 260.0, SA - 60.0))
            suit(A, R, -60.0 if j == 0 else -260.0, 'court', 22, vmax=15.0, arret='garde_prete')
            yield 16
        C.sujets(R, A, meneur=R)
        yield from jusqua(lambda: A.x >= SA - 14.0, 90)                                           # la passerelle
        arrete(A); C._libere(A)
        A.play('freine', fps=24, loop='once'); son('combat/chutes/glissade_legere_01', 0.4, at=A)
        yield from D.move(A, x=A.x + 14.0, dur=8, e='out')
        A.face = -1; A.pose('garde_prete')
        C.camera(False)
        kit.plan_large(D, (PSA + PSB) / 2.0 + 70.0, z=3.4, pieds=0.8, duree=60, label='la passerelle')
        xt = (PSA + PSB) / 2.0 - 6.0
        reste = [5 + 5 + 10 + 8]

        def guide():                                          # M1 arrive sous la passerelle quand elle touche le sol
            if reste[0] <= 0 or M1 not in cours: return
            v = max(5.0, min(20.0, (xt - M1.x) / float(reste[0])))
            cours[M1].update(v=v, cible=None)
            reste[0] -= 1
        guide()
        A.play('chaos_magic_sol', loop='once')
        for _ in range(5):
            guide()
            yield 1
        for v in CM.tir(C, A, None, 'lance', cible=(PSA + 8.0, 125.0), dur=5, res='rate', taille=7.0):
            guide()
            yield v
        D.fx_set(pas_, attache=False)
        C.son('puissance/metal/metal_crissement_02', 0.7, at=PSA)
        Lp = PSB - PSA
        for i in range(1, 11):
            th = math.radians(36.0) * ease(i / 10.0, 'in')
            D.fx_set(pas_, xa=PSB - Lp * math.cos(th), ya=122.0 - Lp * math.sin(th))
            if i == 3: C.effet('etincelles', PSB, 122.0, 0.8, 'white', 270.0)
            guide()
            yield 1
        A.pose('garde_prete')
        ya0 = 122.0 - Lp * math.sin(math.radians(36.0)); yb0 = 122.0
        for i in range(1, 9):
            u = ease(i / 8.0, 'in')
            yb = yb0 + (8.0 - yb0) * u; ya = max(3.0, ya0 + (3.0 - ya0) * min(1.0, u * 1.3))
            D.fx_set(pas_, xa=PSB - math.sqrt(max(1.0, Lp * Lp - (yb - ya) ** 2)), ya=ya, yb=yb)
            guide()
            yield 1
        xm = (PSA + PSB) / 2.0
        C.effet('poussiere', xm, 0.0, 1.0); C.effet('debris', xm, 6.0, 0.8); decor2.choc(D, xm, 0.0, 0.7); D.cam.shake(10, 12)
        C.son('puissance/metal/metal_fracas_08', 1.0, at=xm); C.son('combat/metal/metal_tres_lourd_03', 0.8, at=xm)
        if PSA - 20.0 <= M1.x <= PSB + 10.0:
            arrete(M1); C._libere(M1); C._pose_touche(M1)
            C._impact(A, M1, M1.x, M1.y + 20.0, 4, 'white', -1)
            C._reagit(M1, -1, 4, dict(kind='envol', vx=7.0, vy=3.0, fin='sol', releve=False))
            kit.impact(D, A, M1, 4, 'la passerelle s\'écrase sur un Metallix')
        else:
            kit.avertir(D, 's09 : la passerelle tombe à côté du Metallix (x=%.0f)' % M1.x)
        arrete(M2); C._libere(M2); M2.pose('garde')                                               # M2 : bloqué derrière
        tache(D.move(M2, x=min(M2.x, PSA - 90.0), dur=10, e='out'))
        yield 14
        C.sujets(R, A, meneur=R); C.camera(True, coupe=True)
        yield from C.teleport(A, x=R.x - 60.0)
        suit(A, R, 62.0, 'court', 22, vmax=14.0, arret='garde_prete')
        C.sujets(R, A, meneur=R)
        yield from jusqua(lambda: R.x >= P2X - 420.0, 90)                                          # le tir qui frôle Erzo
        M3.warp(R.x - 520.0, 40.0); M3.visible = True; M3.eyes = dict(YEUX); M3.d = 0.0; M3.face = 1
        suit(M3, R, 210.0, 'vol_avant', 12, vmax=22.0)
        C.sujets(R, A, M3, meneur=R)
        yield from jusqua(lambda: R.x - M3.x <= 240.0, 30)

        def frole(tx, ty):
            C.effet('choc', tx, ty, 0.6, 'red', 0.0); C.effet('etincelles', tx, ty, 0.7, 'white', 180.0)
            C.son('metal2', 0.6, at=tx); C.son('explosion1', 0.5, at=tx)
        D.go(laser(M3, (P2X + 1.0, 46.0), dur=8, apres=frole, reprend=lambda: suit(M3, R, 220.0, 'vol_avant', 12, vmax=15.0)), 'act')
        yield 9
        R.jit = 2.2; son('combat/whoosh/whoosh_vetement_05', 0.5, at=R)
        yield from jusqua(lambda: R.x >= P2X - 52.0, 60)
        yield from defonce(R, p2, 'grand_direct_b')                                                 # porte 2
        court(R, 9.5, 'sprint', 16)
        C.sujets(R, A, meneur=R)
        yield 10
        cible = (A.x + 28.0, 2.0)
        D.go(laser(M3, cible, dur=6, reprend=lambda: suit(M3, R, 230.0, 'vol_avant', 12, vmax=15.0)), 'act')
        yield 6
        arrete(A)
        yield from C.teleport(A, x=R.x - 40.0)
        suit(A, R, 50.0, 'court', 22, vmax=14.0, arret='garde_prete')
        yield from jusqua(lambda: R.x >= EXX - 330.0, 90)                                         # le Metallix devant la sortie
        M4.warp(EXX - 70.0, 150.0); M4.visible = True; M4.eyes = dict(YEUX); M4.face = -1; M4.d = 0.0; M4.pose('tombe')
        C.sujets(R, A, M4, meneur=R)
        for i in range(1, 9):
            M4.y = 150.0 * (1 - ease(i / 8.0, 'in'))
            yield 1
        M4.y = 0.0; M4.play('atterrit', loop='once')
        C.effet('poussiere', M4.x, 0.0, 0.9); C.effet('choc', M4.x, 2.0, 0.6, 'white', 270.0, plat=0.3)
        decor2.degat(D, M4.x, 'fissure', 18.0); decor2.choc(D, M4.x, 0.0, 0.6); D.cam.shake(8, 10)
        C.son('tech/pas_robot/robot_ecrase_sol_01', 0.85, at=M4)
        arrete(R); C._libere(R); C._pose(R, 'skid'); son('combat/chutes/glissade_legere_01', 0.5, at=R)
        tache(D.move(R, x=R.x + 30.0, dur=8, e='out'))
        yield 8
        M4.pose('garde')
        yield 4
        C.sujets(R, M4, meneur=R)
        yield from C.projection(R, M4, 'charge_enflammee', pw=5, ralenti='fort!', vx=32.0, fin='sol')
        kit.impact(D, R, M4, 5, 'Erzo percute le Metallix devant la sortie')
        C.son('puissance/metal/metal_ecrase_01', 0.8, at=M4)
        yield 22
        C._pose(R, 'guard')
        arrete(A)
        yield from C.teleport(A, x=R.x - 36.0)
        A.face = 1
        C.sujets(R, A, meneur=R)
        yield 14
        # ---- #44–45 : CHAOS CONTROL ! ; ils disparaissent
        C.camera(False)
        for m in (M3,): arrete(m)
        A.pose('poings_serres'); A.face = -1
        gp(A, duree=60)
        yield 2
        yield from F.L(44, pos='cri', pause=2)
        kit.plan_large(D, R.x - 60.0, z=3.6, pieds=0.78, duree=90, label='ils disparaissent')
        M3.warp(R.x - 230.0, 40.0); M3.pose('vol_combat'); M3.face = 1
        for a in (A, R):
            D.fx('r_teleport', 18, 'over', x=a.x, y=0.0, h=35.0, couleur='or', sens=1, force=1.0)
        son('puissance/teleportation/disparition_pop_01', 0.7, at=A); son('puissance/teleportation/teleport_whoosh_01', 0.6, at=A)
        D.flash(6, alpha=0.7)
        xa, xr = A.x, R.x
        A.visible = R.visible = False
        D.mark('cc')
        yield 4
        D.go(laser(M3, (xa, 4.0), dur=6), 'act')
        yield 10
        D.go(laser(M3, (xr + 6.0, 4.0), dur=6), 'act')
        yield 22
        M3.pose('scan')
        yield 34
        C.fin()
        stop(p1, p2, ex, pas_)
        for e in D.fxs:
            if e['kind'] == 'r_s09_porte': stop(e)

        # ============================================================ #46–51 : Chronox
        lieu['v'] = 'usine2'
        D.mark('musC0')
        pose_atelier('int_neon')
        D.fx_set(atelier['pod_v'], ouv=1.0); D.fx_set(atelier['pod_f'], ouv=1.0)
        stop(atelier['video'])
        caps_visibles(True); lum['etat'] = 'jour'
        for m in CAPS:
            m.pose('immobile_eteint'); m.eyes = None
        for m in (M1, M2, M3, M4): m.visible = False
        X.warp(-90.0, 0.0); X.face = -1; X.visible = False
        M5.warp(-15.0, 0.0); M5.d = 10.0; M5.face = -1; M5.visible = True; M5.pose('idle'); M5.eyes = dict(YEUX)
        rp = garde(D.fx('r_s09_holo', 100000, 'under', x=-182.0, y=30.0, d=34.0, w=92.0, h=50.0, mode='replay'))
        disque = garde(D.fx('r_lueur', 100000, 'under', x=-182.0, y=0.0, r=46.0, couleur='cyan', intensite=0.7, sol=True, pulsation=0.2))
        for hh, xx in ((HA, -214.0), (HR, -232.0)):
            hh.warp(xx, 2.0); hh.d = 30.0; hh.sx = hh.sy = 0.62; hh.sil = (255, 226, 120); hh.alpha = 0.0; hh.shadow = False
            hh.persp = True                                                   # hologrammes réduits (sx/sy voulus)
        kit.plan_large(D, -120.0, z=3.0, pieds=0.72, duree=120, pousse=1.04, label="l'atelier, plus tard")
        yield 40
        kit.plan_large(D, -110.0, z=4.4, pieds=0.78, duree=120, label='Chronox arrive')
        om = garde(D.fx('r_ombre', 50, 'under', mode='fumee', x=X.x, y=0.0, n=6, taille=9.0, etale=24.0, montee=0.4, couleur='sombre', alpha=0.85))
        son('puissance/teleportation/magie_resonance_02', 0.4, at=X, dur=5.0, fo=2.0); son('tech/glitch/interference_hf_03', 0.25, dur=1.5, fo=0.5)
        yield 12
        X.visible = True; X.play('apparait', fps=8, loop='once')
        yield 24
        X.pose('neutre')
        yield 16

        def replay():
            k = 0
            while True:
                for hh, x0_, anim in ((HA, -214.0, 'court'), (HR, -232.0, 'sprint')):
                    u = (k % 70) / 70.0
                    hh.x = x0_ + 64.0 * u; hh.alpha = 0.75 * min(1.0, min(u, 1 - u) * 8.0)
                    if hh.anim != anim: hh.play(anim, fps=18, loop='loop')
                    hh.visible = True
                k += 1
                yield 1
        D.go(replay(), 'fx')
        X.pose('reflexion')
        son('tech/radio/parasites_radio_03', 0.15, dur=1.0, fo=0.4)
        kit.plan_large(D, -150.0, z=5.0, pieds=0.76, duree=110, label='il consulte les enregistrements')
        yield 90
        X.pose('main_hanche')
        gp(X, duree=100)
        yield 6
        yield from F.L(47)
        kit.plan_a_deux(D, X, M5, duree=90, label='un Metallix attend ses instructions')
        yield 50
        X.face = 1
        kit.champ(D, X, M5, duree=90, label='champ : Chronox')
        yield 4
        yield from F.L(49, pose='halte_paume', apres='neutre')
        carte = garde(D.fx('r_s09_holo', 100000, 'over', x=70.0, y=80.0, d=70.0, w=132.0, h=76.0, mode='carte', couleur='#9a7cff',
                           allume=[(0, 0.0), (22, 1.0)]))
        son('tech/machines/demarrage_serveur_nas_01', 0.3, dur=2.5, fo=0.8)
        X.pose('presentation'); X.face = 1
        kit.plan_large(D, -20.0, z=3.5, pieds=0.78, duree=90, label='la carte de Discord')
        yield 56
        insert('carte de Discord : FPE', 70.0, 80.0, 70.0, 14.0, duree=90, pousse=1.04)
        son('tech/scan/balayage_radio_05', 0.25)
        yield 80
        X.pose('ricane_main_visage'); X.face = 1
        gp(X, duree=170)
        yield 6
        yield from F.L(51, apres='ricane_main_visage', pause=20)
        X.pose('bras_croises')
        kit.plan_large(D, -10.0, z=3.0, pieds=0.78, duree=110, pousse=1.05, label='Chronox devant la carte')
        yield 80
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    mk = D.marks
    for k, v in (('musA0', 300), ('alerte', 3000), ('poursuite', 3300), ('cc', 3800), ('musC0', 3900)):
        mk.setdefault(k, v)
    wav, debut_b, cred = musique_s09(D, mk)
    al, bp, cc, c0 = mk['alerte'], mk['poursuite'], mk['cc'], mk['musC0']
    cles = [(0, -10.0), (al - 2, -10.0), (al + 6, -6.0), (bp - 2, -6.0), (bp + 4, -3.0), (cc, -3.0), (c0, -11.0), (D.N, -11.0)]
    kit.musique(D, wav, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.6, cles=cles, credit=cred)
    D.kit['s09'] = {k: v for k, v in mk.items() if not k.startswith('contact')}
    return D


def build_juste():
    D = build(230.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s09 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 30) / 30.0)
    print('  [s09] repères (images) :', D.kit['s09'])
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(10, 30))
