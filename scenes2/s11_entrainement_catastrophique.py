"""s11 « Un entraînement catastrophique » (film 2, acte III) — battements #0 à #38. MONTAGE COMIQUE puis fin mélancolique.

Décor `temple` (cour du temple-académie) : jour (exercice 1) -> doré (exercice 2) -> crépuscule (exercice 3) -> montage ; puis
le soir dans une chambre (décor `chambre`, lumière nuit, cadrée serrée sur le lit, la table de nuit et la fenêtre).
  #0–13  carton « Premier exercice » ; le serveur fictif = 4 fenêtres flottantes (hologrammes Discord dessinés ici, titres tirés
         du #1) ; Evan court de l'une à l'autre, tape, frappe le bot (étincelles : ça empire) ; compteur de problèmes + chrono
         (#3, #5) ; « MAIS ATTENDEZ DEUX SECONDES ! » ; ÉCHEC (#6) ; le Maître s'approche (#7) ; champ-contrechamp #8–12 ;
         silence (#13).
  #14–22 carton « Deuxième exercice » ; parcours d'obstacles (haies, mur de planches, portiques, tours d'échafaudage dessinés
         ici) ; les fondateurs reçoivent la même aura dorée ; Evan part en super-vitesse, renverse les haies, traverse le mur ;
         « Premier ! » ; tout le parcours s'effondre derrière lui (dominos de poussière) ; ÉCHEC (#19) ; dialogue #20–22.
  #23–29 carton « Troisième exercice » ; la zone obscure (brouillard noir, vision réduite autour d'Evan) ; un membre à
         l'extérieur lui fait signe d'aller à gauche ; Evan écoute, sourit, part à droite et tombe dans un trou (#25) ;
         « AÏE ! » hors champ ; le Maître accroupi au bord ; Evan au fond de la fosse (#28) ; « Bien entendu. »
  #30    montage d'échecs (4 vignettes : les autres réussissent, Evan échoue et finit dernier ; coches vertes / croix rouges).
  #31–38 le soir, allongé sur son lit : le téléphone (interface « s11_tel ») : « Classement » 29e sur 30 (#32), puis 30e (#35) ;
         il pose le téléphone, regarde la vieille photo de groupe du serveur FPE (insert « s11_photo ») ; son sourire disparaît.
Musique : 02_soiree_potes/chillin_with_my_friends.mp3 (comique) -> 06_tristesse_perte/sad_orchestral_theme.flac (photo, fin).

  python3 -I scenes2/s11_entrainement_catastrophique.py build | png [images…] | (rien) -> out/film2/s11.mp4
"""
import os, sys, math, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import cv2
from engine import kit, film2, decor2, ui, gfx, sprites, paths
from engine.fx import fx
from engine.gfx import W, H, hexc

NOM = 's11'
MUS_COMIQUE = 'assets/music/libres/02_soiree_potes/chillin_with_my_friends.mp3'
MUS_TRISTE = 'assets/music/libres/06_tristesse_perte/sad_orchestral_theme.flac'
CREDIT = ("« Chillin' With My Friends » by Eric Matyas www.soundimage.org (Soundimage, attribution DANS la vidéo) ; "
          "« Sad orchestral theme » par Gichco (obscure music, OpenGameArt, CC0)")
ROUGE, VERT = '#f23f43', '#23a55a'


# ================================================================================================ outils
def _io(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _out3(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def _kf(keys, t):
    """[(t, v), …] -> valeur interpolée en douceur (nombre seul accepté)"""
    if not isinstance(keys, (list, tuple)): return keys
    if t <= keys[0][0]: return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if ta <= t < tb: return va + (vb - va) * _io((t - ta) / max(1e-6, tb - ta))
    return keys[-1][1]


def _dernier(evs, t, defaut=None):
    """valeur du dernier événement (t_e, v) avec t_e <= t"""
    v = defaut
    for (te, x) in evs:
        if te <= t: v = x
    return v


def _cam_d(cam, d):
    from engine.render import depth_cam
    return depth_cam(cam, d)


def _contour(dst, pts, col, w, al):
    P = np.asarray(pts, np.float32)
    gfx.line_mask_draw(dst, [np.vstack([P, P[:1]])], col, width=max(1.0, w), alpha=al, additive=False)


def _colle_rgba(dst, rgba, x0, y0, al=1.0):
    """colle une image RGBA (sprite) en BGR sur dst en (x0, y0) (coin haut gauche), rognée aux bords"""
    h, w = rgba.shape[:2]
    X0, Y0 = int(round(x0)), int(round(y0))
    a0, b0 = max(0, X0), max(0, Y0); a1, b1 = min(dst.shape[1], X0 + w), min(dst.shape[0], Y0 + h)
    if a1 <= a0 or b1 <= b0: return
    sub = rgba[b0 - Y0:b1 - Y0, a0 - X0:a1 - X0].astype(np.float32)
    m = sub[..., 3:4] / 255.0 * al
    d = dst[b0:b1, a0:a1].astype(np.float32)
    dst[b0:b1, a0:a1] = (sub[..., 2::-1] * m + d * (1 - m)).astype(np.uint8)


# ================================================================================================ fenêtres du serveur fictif
TITRES = dict(dispute='Une dispute entre membres', staff='Un staff absent', bot='Un bot défectueux', event='Un événement à organiser')


@fx('s11_fenetre')
def _fenetre(dst, cam, age, dur, seed, p):
    """fenêtre flottante du serveur fictif (hologramme de salon Discord) posée dans la cour. p : x (centre), y (bas), d, w, h,
    genre (dispute | staff | bot | event), pop (âge d'apparition), etats [(âge, 'rouge'|'ok'|'glitch')], badge [(âge, n)],
    choc [âges des coups reçus]"""
    t = age - p.get('pop', 0)
    if t < 0: return
    etat = _dernier(p.get('etats', ()), age, 'rouge')
    al = _out3((t + 1) / 6.0)
    tg = None
    for (te, x) in p.get('etats', ()):
        if x == 'glitch' and te <= age: tg = age - te
    if tg is not None:
        al *= max(0.0, 1.0 - tg / 9.0)
    if al <= 0.02: return
    x, y, w, h = p['x'], p['y'], p['w'], p['h']
    sc = 0.7 + 0.3 * _out3((t + 1) / 6.0)
    X0, Y1 = cam.w2s(x - w / 2 * sc, y)
    X1, Y0 = cam.w2s(x + w / 2 * sc, y + h * sc)
    if X1 < -50 or X0 > W + 50 or Y1 < -50 or Y0 > H + 50: return
    r = gfx.rng(seed + age)
    if tg is not None or any(0 <= age - c < 6 for c in p.get('choc', ())):     # glitch : la fenêtre saute
        dx = (r.random() - 0.5) * 0.08 * (X1 - X0); X0 += dx; X1 += dx
    s = Y1 - Y0
    bord = {'rouge': ROUGE, 'ok': VERT}.get(etat, ROUGE)
    pul = 0.55 + 0.45 * math.sin(age * 0.35) if etat == 'rouge' else 1.0
    # halo de l'hologramme + faisceau du projecteur au sol
    ui.fill_poly(dst, ui.rrect(X0 - 0.05 * s, Y0 - 0.05 * s, X1 + 0.05 * s, Y1 + 0.05 * s, 0.12 * s), hexc(bord), 0.20 * al * pul, blur=0.08 * s, additive=True)
    gx, gy = cam.w2s(x, 0.0)
    ui.fill_poly(dst, np.array([(gx - 0.06 * s, gy), (gx + 0.06 * s, gy), (X1 - 0.2 * (X1 - X0), Y1), (X0 + 0.2 * (X1 - X0), Y1)], np.float32),
                 hexc('#9ab8ff'), 0.10 * al, blur=0.05 * s, additive=True)
    ui.fill_poly(dst, ui.rrect(X0, Y0, X1, Y1, 0.08 * s), hexc(ui.KIT['card']), 0.93 * al)
    tb = 0.24 * s
    ui.fill_poly(dst, ui.rrect(X0, Y0, X1, Y0 + tb, 0.08 * s), hexc(ui.KIT['card2']), 0.96 * al)
    ui.fill_poly(dst, np.array([(X0, Y0 + tb * 0.6), (X1, Y0 + tb * 0.6), (X1, Y0 + tb), (X0, Y0 + tb)], np.float32), hexc(ui.KIT['card2']), 0.96 * al)
    ts = max(9, int(tb * 0.5))
    titre = TITRES[p['genre']]
    ts = ui.fit_size(titre, 'montbold', ts, (X1 - X0) * 0.80, 0, 8)
    ui.put_text(dst, '#', X0 + 0.05 * s, Y0 + tb / 2, 'montbold', int(ts * 1.1), ui.KIT['muted'], anchor='lm', alpha=al)
    ui.put_text(dst, titre, X0 + 0.05 * s + ts * 0.95, Y0 + tb / 2, 'montbold', ts, '#ffffff', anchor='lm', alpha=al)
    _contour(dst, ui.rrect(X0, Y0, X1, Y1, 0.08 * s), hexc(bord), 0.025 * s, al * pul)
    # contenu (dessins, aucun texte inventé)
    cx, cy = (X0 + X1) / 2, Y0 + tb + (Y1 - Y0 - tb) * 0.52
    g = p['genre']
    if g == 'dispute':
        rr = 0.17 * s
        tr = 0.012 * s * math.sin(age * 1.7)
        for k, (who, sx) in enumerate((('fond3', -1), ('fond4', 1))):
            d = max(8, int(2 * rr))
            gfx.over_pm(dst, ui.avatar_pm(who, d, ui.KIT['card']), int(cx + sx * 0.26 * (X1 - X0) - rr + sx * tr), int(cy - rr), al)
        ui.fill_poly(dst, gfx.star_pts(cx, cy, 0.13 * s, 0.05 * s, 7, seed=age // 3), hexc(ROUGE), al)
        ui.put_text(dst, '!!', cx, cy - 0.02 * s, 'anton', int(0.17 * s), '#ffffff', 2, '#000000', anchor='cm', alpha=al)
    elif g == 'staff':
        rr = 0.18 * s
        d = max(8, int(2 * rr))
        x0a = int(cx - 0.22 * (X1 - X0) - rr)
        gfx.over_pm(dst, ui.avatar_pm('fond5', d, ui.KIT['card']), x0a, int(cy - rr), al * 0.45)
        ui.cv2_disc(dst, x0a + 1.75 * rr, cy + 0.72 * rr, 0.3 * rr, hexc(ui.KIT['card']), al)
        ui.cv2_disc(dst, x0a + 1.75 * rr, cy + 0.72 * rr, 0.2 * rr, hexc('#80848e'), al)
        ui.cv2_disc(dst, x0a + 1.75 * rr, cy + 0.72 * rr, 0.09 * rr, hexc(ui.KIT['card']), al)
        for k in range(3):
            yy = cy - 0.18 * s + k * 0.15 * s
            ui.fill_poly(dst, ui.rrect(cx + 0.02 * (X1 - X0), yy, cx + (0.36 - 0.08 * k) * (X1 - X0), yy + 0.07 * s, 0.03 * s), hexc('#4e5058'), al)
        zz = 'z Z'
        ui.put_text(dst, zz, cx - 0.10 * (X1 - X0), cy - 0.30 * s - 0.02 * s * math.sin(age * 0.2), 'montbold', int(0.12 * s), ui.KIT['muted'], anchor='cm', alpha=al)
    elif g == 'bot':
        bw = 0.34 * s
        gl = (r.random() - 0.5) * 0.06 * s if (age // 4) % 3 == 0 else 0.0
        bx0, by0 = cx - bw / 2 + gl, cy - bw * 0.45
        ui.fill_poly(dst, np.array([(cx - 0.01 * s, by0), (cx + 0.01 * s, by0), (cx + 0.01 * s, by0 - 0.12 * s), (cx - 0.01 * s, by0 - 0.12 * s)], np.float32), hexc('#b9bbbe'), al)
        ui.cv2_disc(dst, cx, by0 - 0.13 * s, 0.03 * s, hexc(ROUGE if (age // 5) % 2 else '#ffd24a'), al)
        ui.fill_poly(dst, ui.rrect(bx0, by0, bx0 + bw, by0 + bw * 0.85, 0.06 * s), hexc('#b9bbbe'), al)
        ui.fill_poly(dst, ui.rrect(bx0 + 0.04 * s, by0 + 0.05 * s, bx0 + bw - 0.04 * s, by0 + bw * 0.85 - 0.05 * s, 0.04 * s), hexc('#1e1f22'), al)
        for ex in (-0.075, 0.075):
            ex_ = cx + ex * s + gl; ey = by0 + bw * 0.36
            q = 0.035 * s
            gfx.line_mask_draw(dst, [np.array([(ex_ - q, ey - q), (ex_ + q, ey + q)], np.float32), np.array([(ex_ - q, ey + q), (ex_ + q, ey - q)], np.float32)],
                               hexc(ROUGE), width=max(1.0, 0.025 * s), alpha=al, additive=False)
        gfx.line_mask_draw(dst, [np.array([(cx - 0.07 * s + gl, by0 + bw * 0.62), (cx - 0.02 * s + gl, by0 + bw * 0.56), (cx + 0.02 * s + gl, by0 + bw * 0.66),
                                           (cx + 0.07 * s + gl, by0 + bw * 0.58)], np.float32)], hexc('#b9bbbe'), width=max(1.0, 0.018 * s), alpha=al, additive=False)
        if (age // 3) % 4 == 0:           # étincelles du court-circuit
            for k in range(4):
                a = r.random() * 6.28; l0 = 0.18 * s; l1 = l0 + 0.08 * s * r.random()
                gfx.line_mask_draw(dst, [np.array([(cx + math.cos(a) * l0, cy + math.sin(a) * l0), (cx + math.cos(a) * l1, cy + math.sin(a) * l1)], np.float32)],
                                   hexc('#ffe45a'), width=max(1.0, 0.015 * s), alpha=al, additive=True)
    elif g == 'event':
        cw = 0.30 * s
        kx0, ky0 = cx - 0.34 * (X1 - X0), cy - cw * 0.5
        ui.fill_poly(dst, ui.rrect(kx0, ky0, kx0 + cw, ky0 + cw, 0.04 * s), hexc('#e8e8ea'), al)
        ui.fill_poly(dst, ui.rrect(kx0, ky0, kx0 + cw, ky0 + cw * 0.28, 0.04 * s), hexc(ROUGE), al)
        for i in range(3):
            for j in range(3):
                ui.fill_poly(dst, ui.rrect(kx0 + cw * (0.12 + 0.27 * i), ky0 + cw * (0.38 + 0.2 * j), kx0 + cw * (0.3 + 0.27 * i), ky0 + cw * (0.52 + 0.2 * j), 0.01 * s),
                             hexc('#9a9ca4'), al)
        for k in range(3):
            yy = ky0 + k * 0.12 * s
            bx = cx - 0.02 * (X1 - X0)
            _contour(dst, ui.rrect(bx, yy, bx + 0.07 * s, yy + 0.07 * s, 0.01 * s), hexc('#b9bbbe'), 0.012 * s, al)
            ui.fill_poly(dst, ui.rrect(bx + 0.11 * s, yy + 0.015 * s, bx + 0.11 * s + (0.30 - 0.06 * k) * (X1 - X0), yy + 0.055 * s, 0.02 * s), hexc('#4e5058'), al)
    if etat == 'ok':
        k2 = 1.0
        ui.cv2_disc(dst, cx, cy, 0.22 * s, hexc(VERT), 0.92 * al * k2)
        gfx.line_mask_draw(dst, [np.array([(cx - 0.1 * s, cy), (cx - 0.03 * s, cy + 0.08 * s), (cx + 0.11 * s, cy - 0.09 * s)], np.float32)],
                           (255, 255, 255), width=max(2.0, 0.05 * s), alpha=al, additive=False)
    n = _dernier(p.get('badge', ()), age, 0)
    if n and etat == 'rouge':
        bt = _dernier([(te, te) for (te, _) in p.get('badge', ())], age, -99)
        kb = 1.0 + 0.5 * max(0.0, 1.0 - (age - bt) / 5.0)
        rb = 0.11 * s * kb
        ui.cv2_disc(dst, X1 - 0.02 * s, Y0 + 0.02 * s, rb * 1.18, hexc(ui.KIT['card2']), al)
        ui.cv2_disc(dst, X1 - 0.02 * s, Y0 + 0.02 * s, rb, hexc(ROUGE), al)
        ui.put_text(dst, str(n), X1 - 0.02 * s, Y0 + 0.02 * s, 'montbold', max(8, int(rb * 1.25)), '#ffffff', anchor='cm', alpha=al)


# ================================================================================================ le parcours d'obstacles
BOIS, BOIS_F, LAQUE, NOIR, PIERRE = '#8a5a32', '#5e3b20', '#b0362c', '#1c1414', '#9a958c'


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _quad_ligne(a, b, e):
    (xa, ya), (xb, yb) = a, b
    L = math.hypot(xb - xa, yb - ya) or 1.0
    nx, ny = -(yb - ya) / L * e / 2, (xb - xa) / L * e / 2
    return [(xa + nx, ya + ny), (xb + nx, yb + ny), (xb - nx, yb - ny), (xa - nx, ya - ny)]


def _pieces(typ):
    """pièces (polygone local, couleur) d'un obstacle ; x local centré, sol y = 0 ; -> (pièces, demi-largeur, hauteur)"""
    P = []
    if typ == 'haie':
        P += [(_rect(-11, 0, -8.5, 16), '#e8e4dc'), (_rect(8.5, 0, 11, 16), '#e8e4dc'), (_rect(-12, 11, 12, 15), '#e8e4dc')]
        for k in range(4): P.append((_rect(-12 + k * 6, 11, -9 + k * 6, 15), '#c8322a'))
        return P, 12.0, 16.0
    if typ == 'caisses':
        for (cx_, cy_) in ((-11, 0), (0, 0), (11, 0), (-5.5, 10.5), (5.5, 10.5), (0, 21)):
            P.append((_rect(cx_ - 5, cy_, cx_ + 5, cy_ + 10), BOIS))
            P.append((_quad_ligne((cx_ - 4, cy_ + 1), (cx_ + 4, cy_ + 9), 1.3), BOIS_F))
            P.append((_quad_ligne((cx_ - 4, cy_ + 9), (cx_ + 4, cy_ + 1), 1.3), BOIS_F))
        return P, 16.0, 31.0
    if typ in ('torii', 'arrivee'):
        P += [(_rect(-25, 0, -20.5, 52), LAQUE), (_rect(20.5, 0, 25, 52), LAQUE), (_rect(-29, 38, 29, 42), LAQUE),
              (_rect(-32, 47, 32, 51), LAQUE), ([(-36, 51), (36, 51), (39, 56), (-39, 56)], NOIR), (_rect(-3, 42, 3, 47), NOIR)]
        if typ == 'arrivee':                       # bannière d'arrivée à damier
            for k in range(10):
                for j in range(2):
                    P.append((_rect(-20 + k * 4, 30 + j * 4, -16 + k * 4, 34 + j * 4), '#f4f4f4' if (k + j) % 2 == 0 else '#141414'))
        return P, 39.0, 56.0
    if typ == 'tour':
        P += [(_rect(-13, 0, -10, 66), BOIS), (_rect(10, 0, 13, 66), BOIS)]
        for y0 in (4, 26, 48):
            P.append((_quad_ligne((-11, y0), (11, y0 + 18), 1.8), BOIS_F)); P.append((_quad_ligne((11, y0), (-11, y0 + 18), 1.8), BOIS_F))
            P.append((_rect(-12, y0 + 17, 12, y0 + 19.5), BOIS))
        P += [(_rect(-16, 64, 16, 68), BOIS), (_rect(-0.8, 68, 0.8, 84), '#3a2a1a'), ([(0.8, 84), (13, 80.5), (0.8, 77)], '#c8322a')]
        return P, 16.0, 84.0
    raise ValueError(typ)


def _transforme(o, ev, age, hw):
    """-> (dx, dy, angle en degrés, pivot local x) selon l'événement de l'obstacle"""
    if ev is None or age < ev[1]: return 0.0, 0.0, 0.0, 0.0
    t = age - ev[1]
    if ev[0] == 'chute':                       # ('chute', âge, sens, durée) : bascule sur le pied du côté `sens`
        sens, T = ev[2], ev[3]
        u = min(1.0, t / T)
        a = 88.0 * u * u
        if u >= 1: a = 88.0 - 7.0 * math.exp(-(t - T) / 4.0) * abs(math.sin((t - T) * 0.8))
        return 0.0, 0.0, -sens * a, sens * hw
    if ev[0] == 'vol':                         # ('vol', âge, vx, vy, rotation/image) : projeté, retombe couché
        vx, vy, sp = ev[2], ev[3], ev[4]
        g = 0.45; tl = 2 * vy / g
        if t < tl: return vx * t, vy * t - 0.5 * g * t * t, sp * t, 0.0
        gl = min(t - tl, 10.0)
        fin = 90.0 * (1 if sp > 0 else -1)
        return vx * tl + vx * 0.5 * gl * (1 - gl / 20.0), 0.0, fin, 0.0
    return 0.0, 0.0, 0.0, 0.0


def _dessine_obj(dst, cam, o, ev, age, teinte):
    typ = o['t']
    cd, sig = _cam_d(cam, o['d'])
    z = cd.z
    if typ == 'mur':
        _dessine_mur(dst, cam, o, ev, age, teinte)
        return
    P, hw, hh = _pieces(typ)
    dx, dy, ang, piv = _transforme(o, ev, age, hw)
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts_all = []
    for (pl, col) in P:
        q = []
        for (lx, ly) in pl:
            rx, ry = lx - piv, ly
            q.append((piv + c * rx - s_ * ry + dx, s_ * rx + c * ry + dy))
        pts_all.append((q, col))
    ymin = min(py for (q, _) in pts_all for (_, py) in q)
    lift = max(0.0, -ymin)
    x0 = o['x']
    sx, sy = cd.w2s(x0 + dx, 0.0)
    if sx < -300 or sx > W + 300: return
    # ombre de contact
    rx_ = (hw + abs(s_) * hh * 0.5) * z
    ui.fill_poly(dst, np.array([(sx + rx_ * math.cos(a), sy + 0.16 * rx_ * math.sin(a)) for a in np.linspace(0, 6.283, 24)], np.float32),
                 (10, 10, 14), 0.32, blur=0.12 * rx_)
    bl = min(2.5, 0.4 * sig)
    for (q, col) in pts_all:
        S = np.array([cd.w2s(x0 + px, py + lift) for (px, py) in q], np.float32)
        cc = np.array(hexc(col), np.float32) * teinte
        ui.fill_poly(dst, S, tuple(float(v) for v in np.clip(cc, 0, 255)), 1.0, blur=bl)
        _contour(dst, S, (18, 14, 12), 0.35 * z, 0.85)
    if ev is None:                           # reflet de lumière sur le dessus
        pass


def _dessine_mur(dst, cam, o, ev, age, teinte):
    """mur de planches PERPENDICULAIRE au chemin : une dalle en volume (épaisseur 8 en x, longueur 44 en profondeur)"""
    x, dm, hmax, ep, L = o['x'], o['d'], 46.0, 8.0, 44.0
    casse = ev is not None and age >= ev[1]
    h = 9.0 if casse else hmax
    cf, _ = _cam_d(cam, dm - L / 2)
    cb, _ = _cam_d(cam, dm + L / 2)

    def Pf(px, py): return cf.w2s(px, py)

    def Pb(px, py): return cb.w2s(px, py)
    cx_scr = W / 2
    xs = x + ep / 2 if cf.w2s(x, 0)[0] < cx_scr else x - ep / 2
    col = np.array(hexc('#9a6a3e'), np.float32) * teinte
    cside = tuple(float(v) for v in np.clip(col * 0.72, 0, 255))
    ctop = tuple(float(v) for v in np.clip(col * 1.12, 0, 255))
    cfront = tuple(float(v) for v in np.clip(col, 0, 255))
    jag = [(x - ep / 2 + ep * k / 6.0, h + (1.6 if k % 2 else -1.4) * (1 if casse else 0)) for k in range(7)]
    # face latérale (vers la caméra)
    side = [Pf(xs, 0), Pf(xs, h), Pb(xs, h), Pb(xs, 0)]
    ui.fill_poly(dst, np.array(side, np.float32), cside, 1.0)
    for k in range(1, 6 if not casse else 2):
        yy = h * k / (6 if not casse else 2)
        gfx.line_mask_draw(dst, [np.array([Pf(xs, yy), Pb(xs, yy)], np.float32)], (30, 22, 16), width=max(1.0, 0.25 * cf.z), alpha=0.7, additive=False)
    _contour(dst, side, (18, 14, 12), 0.35 * cf.z, 0.85)
    top = [Pf(x - ep / 2, h), Pf(x + ep / 2, h), Pb(x + ep / 2, h), Pb(x - ep / 2, h)]
    ui.fill_poly(dst, np.array(top, np.float32), ctop, 1.0)
    front = [Pf(x - ep / 2, 0), Pf(x + ep / 2, 0)] + [Pf(px, py) for (px, py) in reversed(jag)]
    ui.fill_poly(dst, np.array(front, np.float32), cfront, 1.0)
    for k in range(1, 6 if not casse else 2):
        yy = h * k / (6 if not casse else 2)
        gfx.line_mask_draw(dst, [np.array([Pf(x - ep / 2, yy), Pf(x + ep / 2, yy)], np.float32)], (30, 22, 16), width=max(1.0, 0.25 * cf.z), alpha=0.7, additive=False)
    _contour(dst, front, (18, 14, 12), 0.35 * cf.z, 0.9)


@fx('s11_parcours')
def _parcours(dst, cam, age, dur, seed, p):
    """obstacles et constructions du parcours. p : objs [{t, x, d}], ev {indice: événement}, devant (True : seulement les
    objets marqués devant=True, à dessiner en 'over'), teinte (r, g, b) multiplicateurs de la lumière du lieu"""
    te = np.array(p.get('teinte', (1.0, 1.0, 1.0))[::-1], np.float32)       # BGR
    ev = p.get('ev', {})
    objs = [(i, o) for i, o in enumerate(p['objs']) if bool(o.get('devant')) == bool(p.get('devant'))]
    for i, o in sorted(objs, key=lambda q: -q[1]['d']):
        _dessine_obj(dst, cam, o, ev.get(i), age, te)


# ================================================================================================ trou, zone obscure, fosse
@fx('s11_trou')
def _trou(dst, cam, age, dur, seed, p):
    """trou dans le sol (ellipse au sol en perspective). p : x, dc (profondeur du centre), rx, rd"""
    x, dc, rx, rd = p['x'], p['dc'], p['rx'], p['rd']
    def pt(a, k=1.0):
        cd, _ = _cam_d(cam, dc + rd * k * math.sin(a))
        return cd.w2s(x + rx * k * math.cos(a), 0.0)
    A = np.linspace(0, 6.283, 40, endpoint=False)
    ui.fill_poly(dst, np.array([pt(a, 1.25) for a in A], np.float32), hexc('#4a3424'), 0.85, blur=2.0)
    ui.fill_poly(dst, np.array([pt(a, 1.0) for a in A], np.float32), hexc('#120c08'), 1.0)
    back = [pt(a, 0.98) for a in np.linspace(0.15, 2.99, 20)] + [pt(a, 0.6) for a in np.linspace(2.99, 0.15, 20)]
    ui.fill_poly(dst, np.array(back, np.float32), hexc('#2e2016'), 0.9, blur=1.5)
    ui.fill_poly(dst, np.array([pt(a, 0.55) for a in A], np.float32), (0, 0, 0), 1.0, blur=2.0)


_GRILLE = {}


@fx('s11_obscur')
def _obscur(dst, cam, age, dur, seed, p):
    """zone obscure (couche 'screen'). mode 'zone' : brouillard noir sur une région du monde (xc, yc, rx, ry) ;
    mode 'vue' : tout est noir sauf un rayon r autour du perso attaché (x, y = pieds). amt : intensité (nombre ou clés)"""
    amt = _kf(p.get('amt', 1.0), age)
    if amt <= 0.01: return
    gw, gh = W // 8, H // 8
    key = (gw, gh)
    G = _GRILLE.get(key)
    if G is None:
        G = np.mgrid[0:gh, 0:gw].astype(np.float32); G = (G[1] * 8 + 4, G[0] * 8 + 4); _GRILLE[key] = G
    gx, gy = G
    t = age * 0.04
    bruit = (0.5 + 0.18 * np.sin(gx * 0.011 + t * 1.3) * np.cos(gy * 0.017 - t) + 0.14 * np.sin((gx + gy) * 0.006 + t * 0.7)
             + 0.1 * np.sin(gx * 0.023 - gy * 0.019 + t * 2.1))
    if p.get('mode', 'zone') == 'vue':
        sx, sy = cam.w2s(p['x'], p['y'] + 16.0)
        R = p.get('r', 34.0) * cam.z
        dd = np.sqrt((gx - sx) ** 2 + ((gy - sy) * 1.1) ** 2) / max(1.0, R)
        a = np.clip((dd - 0.55) / 0.75, 0, 1)
    else:
        sx, sy = cam.w2s(p['xc'], p.get('yc', 40.0))
        rx, ry = p['rx'] * cam.z, p['ry'] * cam.z
        dd = np.sqrt(((gx - sx) / max(1.0, rx)) ** 2 + ((gy - sy) / max(1.0, ry)) ** 2)
        a = np.clip((1.15 - dd) / 0.45, 0, 1)
    a = np.clip(a * (0.86 + 0.28 * (bruit - 0.5)), 0, 1) * amt * p.get('max', 0.93)
    A = cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    fond = np.array(hexc(p.get('couleur', '#06040c')), np.float32)
    dst[:] = (dst.astype(np.float32) * (1 - A) + fond * A).astype(np.uint8)


@fx('s11_fosse')
def _fosse(dst, cam, age, dur, seed, p):
    """intérieur de la fosse vu depuis le fond (couche 'under', espace écran) : parois de terre, racines, ouverture sur le ciel
    du crépuscule, rai de lumière. p : x, y (pieds d'Evan pour l'ombre)"""
    img = _FOSSE.get('img')
    if img is None:
        img = _peins_fosse(); _FOSSE['img'] = img
    dst[:] = img
    ox = 6.0 * math.sin(age * 0.05)
    ui.fill_poly(dst, np.array([(W * 0.33 + ox, -10), (W * 0.67 + ox, -10), (W * 0.80, H * 0.92), (W * 0.20, H * 0.92)], np.float32),
                 hexc('#ffb070'), 0.10, blur=40, additive=True)
    for k in range(14):                          # poussière dans le rai de lumière
        r = gfx.rng(seed * 31 + k)
        px = W * (0.35 + 0.3 * r.random()) + 30 * math.sin(age * 0.03 + k)
        py = (r.random() * H + age * (0.6 + r.random())) % H
        ui.cv2_disc(dst, px, py, 2.0 + 2 * r.random(), hexc('#ffd8a8'), 0.35)
    if 'x' in p:
        sx, sy = cam.w2s(p['x'], p['y'])
        rx = 24 * cam.z
        ui.fill_poly(dst, np.array([(sx + rx * math.cos(a), sy + 0.2 * rx * math.sin(a)) for a in np.linspace(0, 6.283, 24)], np.float32),
                     (6, 4, 3), 0.55, blur=0.2 * rx)


_FOSSE = {}


def _peins_fosse():
    r = gfx.rng(11)
    img = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array(hexc('#3a2a1e'), np.float32)
    v = 0.55 + 0.45 * (yy / H)
    img[:] = base * v[..., None]
    n = 0.0
    for k in range(5):
        f = 0.004 * (2 ** k)
        n = n + (0.5 ** k) * np.sin(xx * f * 1.3 + k * 1.7 + 0.8 * np.sin(yy * f * 0.7)) * np.cos(yy * f * 2.1 - k)
    img *= (1.0 + 0.16 * n)[..., None]
    for k in range(26):                         # strates / traces de pelle verticales
        x0 = r.random() * W; w = 2 + 6 * r.random()
        img[:, int(x0):int(x0 + w)] *= 0.86 + 0.08 * r.random()
    img = np.clip(img, 0, 255).astype(np.uint8)
    # sol du fond
    ui.fill_poly(img, np.array([(-40, H * 0.80), (W + 40, H * 0.80), (W + 40, H + 10), (-40, H + 10)], np.float32), hexc('#5a4632'), 1.0, blur=18)
    for k in range(70):
        ui.cv2_disc(img, r.random() * W, H * (0.82 + 0.18 * r.random()), 2 + 5 * r.random(), hexc('#3a2c20' if k % 2 else '#7a6248'), 0.8)
    # ouverture sur le ciel (crépuscule)
    cx, cy, rx, ry = W * 0.5, H * 0.02, W * 0.42, H * 0.20
    for k in range(10):
        u = k / 9.0
        col = tuple(int(a + (b - a) * u) for a, b in zip(hexc('#ffb880'), hexc('#6a4a8a')))
        kk = 1.0 - 0.07 * k
        ui.fill_poly(img, np.array([(cx + rx * kk * math.cos(a), cy + ry * kk * math.sin(a)) for a in np.linspace(0, 6.283, 64)], np.float32), col, 1.0)
    bord = [(cx + rx * (1.02 + 0.05 * math.sin(a * 9)) * math.cos(a), cy + ry * (1.08 + 0.12 * math.sin(a * 13)) * math.sin(a)) for a in np.linspace(0, 6.283, 90)]
    _contour(img, bord, hexc('#24180f'), 26, 1.0)
    for k in range(9):                          # racines
        x0 = r.random() * W; y0 = H * (0.1 + 0.3 * r.random())
        pts = [(x0 + 14 * math.sin(j * 0.9 + k), y0 + j * 18) for j in range(6 + int(r.random() * 6))]
        gfx.line_mask_draw(img, [np.array(pts, np.float32)], hexc('#20150c'), width=3 + 3 * r.random(), alpha=0.9, additive=False)
    v2 = 1.0 - 0.55 * np.clip((np.abs(xx - W / 2) / (W / 2)) ** 2, 0, 1)
    img = (img.astype(np.float32) * v2[..., None]).astype(np.uint8)
    return img


@fx('s11_cadre')
def _cadre(dst, cam, age, dur, seed, p):
    """cadre photo posé sur la table de nuit (petit objet du monde, couche 'under'). p : x, y, d (via la caméra de profondeur)"""
    x, y = p['x'], p['y']
    X0, Y1 = cam.w2s(x - 4.0, y)
    X1, Y0 = cam.w2s(x + 4.0, y + 9.5)
    ui.fill_poly(dst, np.array([cam.w2s(x + 2.5, y), cam.w2s(x + 4.5, y), cam.w2s(x + 1.0, y + 6)], np.float32), hexc('#3a2416'), 1.0)
    ui.fill_poly(dst, ui.rrect(X0, Y0, X1, Y1, 0.5 * cam.z), hexc('#6a4226'), 1.0)
    m = 0.9 * cam.z
    ui.fill_poly(dst, np.array([(X0 + m, Y0 + m), (X1 - m, Y0 + m), (X1 - m, Y1 - m), (X0 + m, Y1 - m)], np.float32), hexc('#7aa0c8'), 1.0)
    ui.fill_poly(dst, np.array([(X0 + m, (Y0 + Y1) / 2 + m), (X1 - m, (Y0 + Y1) / 2 + m), (X1 - m, Y1 - m), (X0 + m, Y1 - m)], np.float32), hexc('#9a8a70'), 1.0)
    for k, c in enumerate(('#2a5ad8', '#e8e8f0', '#202020', '#a050c8', '#d83030')):
        ui.cv2_disc(dst, X0 + m + (X1 - X0 - 2 * m) * (0.14 + 0.18 * k), (Y0 + Y1) / 2 + 0.6 * m, 0.55 * cam.z, hexc(c), 1.0)
    ui.fill_poly(dst, np.array([(X0 + m, Y0 + m), (X0 + 2.5 * m, Y0 + m), (X0 + m, Y0 + 3 * m)], np.float32), (255, 255, 255), 0.25)


# ================================================================================================ interfaces
def ui_carton(dst, f, p):
    """carton de montage (titre d'exercice du script, mot pour mot, coupé à « : »). p : l1, l2"""
    t = p['t']; dur = p.get('dur', 90)
    k = min(_out3((t + 1) / 8.0), _out3((dur - t) / 8.0))
    if k <= 0.01: return
    y0, y1 = H * 0.36, H * 0.66
    band = np.array([(0, y0), (W, y0 - 20), (W, y1 - 20), (0, y1)], np.float32)
    ui.fill_poly(dst, band, (12, 10, 14), 0.72 * k)
    wx = W * (1 - _out3((t + 1) / 10.0)) * 0.15
    ui.fill_poly(dst, np.array([(0, y0), (W, y0 - 20), (W, y0 - 12), (0, y0 + 8)], np.float32), hexc('#d8b050'), 0.95 * k)
    ui.fill_poly(dst, np.array([(0, y1 - 8), (W, y1 - 28), (W, y1 - 20), (0, y1)], np.float32), hexc('#d8b050'), 0.95 * k)
    s1 = ui.fit_size(p['l1'], 'montbold', 64, W * 0.8, 2, 30)
    ui.put_text(dst, p['l1'], W / 2 - wx, H * 0.43, 'montbold', s1, '#e8c868', 4, '#1a1208', anchor='cm', alpha=k, spacing=2)
    s2 = ui.fit_size(p['l2'], 'anton', 118, W * 0.86, 0, 40)
    ui.put_text(dst, p['l2'], W / 2 + wx, H * 0.555, 'anton', s2, '#ffffff', 6, '#000000', anchor='cm', alpha=k)


def ui_hud(dst, f, p):
    """compteur de problèmes (#3) + chronomètre (#5). p : f0 (image de départ), fz (image où le chrono atteint zéro),
    probs [(image, n)], s0 (secondes affichées au départ)"""
    t = p['t']; dur = p.get('dur') or 10 ** 9
    k = min(_out3((t + 1) / 8.0), _out3((dur - t) / 6.0))
    if k <= 0.01: return
    fa = p['f0'] + t
    n = _dernier(p['probs'], fa, 0)
    tn = _dernier([(fe, fe) for (fe, _) in p['probs']], fa, -99)
    pop = 1.0 + 0.45 * max(0.0, 1.0 - (fa - tn) / 6.0)
    x0, y0 = 70, 70 - (1 - k) * 40
    w, h = 400, 140
    ui.fill_poly(dst, ui.rrect(x0 + 6, y0 + 8, x0 + w + 6, y0 + h + 8, 20), (0, 0, 0), 0.4 * k)
    ui.fill_poly(dst, ui.rrect(x0, y0, x0 + w, y0 + h, 20), hexc(ui.KIT['card']), 0.95 * k)
    ui.fill_poly(dst, ui.rrect(x0, y0, x0 + 12, y0 + h, 6), hexc(ROUGE), k)
    ui.put_text(dst, 'PROBLÈMES', x0 + 36, y0 + 22, 'montbold', 34, ui.KIT['muted'], alpha=k, spacing=2)
    ui.put_text(dst, str(n), x0 + 36, y0 + 98, 'anton', int(70 * pop), ROUGE if n > 6 else '#ffffff', 3, '#000000', anchor='lm', alpha=k)
    # flèche qui monte
    ax, ay = x0 + w - 70, y0 + 92
    ui.fill_poly(dst, np.array([(ax - 24, ay + 12), (ax + 24, ay + 12), (ax, ay - 22)], np.float32), hexc(ROUGE), k * (0.6 + 0.4 * math.sin(fa * 0.4)))
    # chronomètre
    s0 = p.get('s0', 30)
    u = (fa - p['f0']) / max(1.0, p['fz'] - p['f0'])
    sec = max(0, int(math.ceil(s0 * (1 - u))))
    zero = fa >= p['fz']
    w2 = 330; x1 = W - 70 - w2
    col = ROUGE if sec <= 10 else '#ffffff'
    clign = zero and (fa // 6) % 2 == 0
    ui.fill_poly(dst, ui.rrect(x1 + 6, y0 + 8, x1 + w2 + 6, y0 + h + 8, 20), (0, 0, 0), 0.4 * k)
    ui.fill_poly(dst, ui.rrect(x1, y0, x1 + w2, y0 + h, 20), hexc(ROUGE if clign else ui.KIT['card']), 0.95 * k)
    cx, cy, R = x1 + 70, y0 + h / 2 + 6, 36
    ui.cv2_disc(dst, cx, cy, R + 5, hexc('#e8e8ea'), k)
    ui.cv2_disc(dst, cx, cy, R, hexc(ui.KIT['card2']), k)
    ui.fill_poly(dst, ui.rrect(cx - 9, cy - R - 18, cx + 9, cy - R - 6, 3), hexc('#e8e8ea'), k)
    a = -math.pi / 2 + 2 * math.pi * (1 - sec / float(s0))
    gfx.line_mask_draw(dst, [np.array([(cx, cy), (cx + math.cos(a) * R * 0.8, cy + math.sin(a) * R * 0.8)], np.float32)], hexc(ROUGE), width=5, alpha=k, additive=False)
    ui.put_text(dst, '00:%02d' % sec, x1 + 128, cy, 'anton', 78, '#ffffff' if clign else col, 3, '#000000', anchor='lm', alpha=k)


def ui_marque(dst, f, p):
    """coche verte / croix rouge de montage (sans texte). p : ok, x, y (px), r"""
    t = p['t']; dur = p.get('dur', 40)
    k = min(_out3((t + 1) / 4.0), _out3((dur - t) / 5.0))
    if k <= 0.01: return
    s = 1.0 + 0.6 * (1 - _out3((t + 1) / 5.0))
    x, y, R = p['x'], p['y'], p.get('r', 70) * s
    ok = p.get('ok', False)
    ui.cv2_disc(dst, x + 5, y + 7, R, (0, 0, 0), 0.4 * k)
    ui.cv2_disc(dst, x, y, R + 6, (255, 255, 255), k)
    ui.cv2_disc(dst, x, y, R, hexc(VERT if ok else ROUGE), k)
    if ok:
        gfx.line_mask_draw(dst, [np.array([(x - R * 0.45, y), (x - R * 0.12, y + R * 0.36), (x + R * 0.5, y - R * 0.38)], np.float32)],
                           (255, 255, 255), width=R * 0.2, alpha=k, additive=False)
    else:
        q = R * 0.42
        gfx.line_mask_draw(dst, [np.array([(x - q, y - q), (x + q, y + q)], np.float32), np.array([(x - q, y + q), (x + q, y - q)], np.float32)],
                           (255, 255, 255), width=R * 0.2, alpha=k, additive=False)


# ---- téléphone (classement)
PW, PH, BORD = 560.0, 1000.0, 22.0
SW, SH = PW - 2 * BORD, PH - 2 * BORD


def _ell(cx, cy, rx, ry, ang=0.0, n=28):
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(cx + c * rx * math.cos(a) - s_ * ry * math.sin(a), cy + s_ * rx * math.cos(a) + c * ry * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def _gant(dst, pts, al, s, col='#f2f1ec'):
    P = np.array(pts, np.float32)
    gfx.line_mask_draw(dst, [np.vstack([P, P[:1]])], (16, 16, 20), width=max(2.0, 8 * s), alpha=al, additive=False)
    ui.fill_poly(dst, P, hexc(col), al)


_MASK = {}


def _masque(w, h, r):
    k = (w, h, r)
    m = _MASK.get(k)
    if m is None:
        mm = np.zeros((h * 2, w * 2), np.uint8)
        rr = int(r * 2)
        cv2.rectangle(mm, (rr, 0), (w * 2 - rr, h * 2), 255, -1); cv2.rectangle(mm, (0, rr), (w * 2, h * 2 - rr), 255, -1)
        for cx_, cy_ in ((rr, rr), (w * 2 - rr, rr), (rr, h * 2 - rr), (w * 2 - rr, h * 2 - rr)):
            cv2.circle(mm, (cx_, cy_), rr, 255, -1, cv2.LINE_AA)
        m = cv2.resize(mm, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
        _MASK[k] = m
    return m


def _colle(dst, img, x0, y0, mask, al):
    h, w = img.shape[:2]
    X0, Y0 = int(round(x0)), int(round(y0))
    a0, b0 = max(0, X0), max(0, Y0); a1, b1 = min(dst.shape[1], X0 + w), min(dst.shape[0], Y0 + h)
    if a1 <= a0 or b1 <= b0: return
    sub = img[b0 - Y0:b1 - Y0, a0 - X0:a1 - X0].astype(np.float32)
    m = mask[b0 - Y0:b1 - Y0, a0 - X0:a1 - X0, None] * al
    d = dst[b0:b1, a0:a1].astype(np.float32)
    dst[b0:b1, a0:a1] = (sub * m + d * (1 - m)).astype(np.uint8)


RANGS = [('fond6', 26), ('fond3', 27), ('fond4', 28), ('evan2', 29), ('fond5', 30)]


def _page_classement(scr, s, p, fa):
    K = ui.KIT
    def Q(v): return v * s
    ui.put_text(scr, p['label'], Q(34), Q(92), 'mont', int(52 * s), '#ffffff')
    ui.put_text(scr, 'Académie des fondateurs', Q(36), Q(160), 'montbold', int(26 * s), K['muted'])
    fr = p.get('refresh'); fn = p.get('fin_refresh', 10 ** 9)
    apres = fa >= fn
    # carte du rang d'Evan (le texte du script, mot pour mot)
    ui.fill_poly(scr, ui.rrect(Q(22), Q(214), Q(SW - 22), Q(404), Q(24)), hexc(K['card']), 1.0)
    gfx.over_pm(scr, ui.avatar_pm('evan2', int(Q(120)), K['card']), int(Q(44)), int(Q(250)), 1.0)
    txt = p['rang2'] if apres else p['rang1']
    k2 = _out3((fa - fn + 1) / 6.0) if apres else 1.0
    sz = ui.fit_size(txt, 'anton', int(84 * s), Q(SW - 240), 0, 20)
    ui.put_text(scr, txt, Q(190), Q(310), 'anton', sz, ROUGE if apres else '#ffffff', anchor='lm', alpha=1.0, scale=1.0 + 0.25 * (1 - k2))
    ui.put_text(scr, 'Evan', Q(192), Q(366), 'montbold', int(30 * s), ui.ROLES['proprietaire'][1], anchor='lm')
    if apres:
        ax, ay = Q(SW - 64), Q(300)
        ui.fill_poly(scr, np.array([(ax - Q(20), ay - Q(12)), (ax + Q(20), ay - Q(12)), (ax, ay + Q(18))], np.float32), hexc(ROUGE), 1.0)
    # liste (rangs 26 à 30) : au rafraîchissement, le 30e passe devant Evan
    en_cours = fr is not None and fr <= fa < fn
    if en_cours:
        a = (fa - fr) * 0.35
        cx, cy, R = Q(SW / 2), Q(452), Q(18)
        P = np.array([(cx + R * math.cos(a + q * 0.3), cy + R * math.sin(a + q * 0.3)) for q in range(16)], np.float32)
        gfx.line_mask_draw(scr, [P], hexc('#dbdee1'), width=max(2.0, 5 * s), alpha=0.9, additive=False)
    u = _io((fa - fn + 8) / 14.0) if fr is not None else 0.0
    if fr is None or fa < fn - 8: u = 0.0
    for (who, rg) in RANGS:
        pos = rg
        if who == 'evan2': pos = 29 + u
        if who == 'fond5': pos = 30 - u
        y = 500 + (pos - 26) * 88
        moi = who == 'evan2'
        ui.fill_poly(scr, ui.rrect(Q(22), Q(y), Q(SW - 22), Q(y + 76), Q(14)), hexc('#3a3f8a' if moi else K['card2']), 1.0)
        nrg = (30 if apres else 29) if moi else (29 if (who == 'fond5' and apres) else rg)
        ui.put_text(scr, '%de' % nrg, Q(44), Q(y + 38), 'montbold', int(30 * s), '#ffffff' if moi else K['muted'], anchor='lm')
        gfx.over_pm(scr, ui.avatar_pm(who, int(Q(54)), '#3a3f8a' if moi else K['card2']), int(Q(120)), int(Q(y + 11)), 1.0)
        if moi: ui.put_text(scr, 'Evan', Q(190), Q(y + 38), 'montbold', int(30 * s), '#ffffff', anchor='lm')
        else:
            ui.fill_poly(scr, ui.rrect(Q(190), Q(y + 28), Q(190 + 150 + 9 * (31 - rg)), Q(y + 48), Q(8)), hexc('#4e5058'), 1.0)


def ui_tel(dst, f, p):
    """téléphone d'Evan tenu dans sa main gantée, page « Classement ». p : f0, label (intitulé du script), rang1, rang2,
    refresh / fin_refresh (images absolues), voile, entree / sortie"""
    t = p['t']; dur = p.get('dur') or 10 ** 6
    fa = p['f0'] + t
    kin = _out3((t + 1) / 9.0) if p.get('entree', True) else 1.0
    kout = min(1.0, max(0.0, (dur - t) / 6.0)) if p.get('sortie', True) else 1.0
    k = min(kin, kout)
    if k <= 0.01: return
    s = p.get('zoom', 1.0)
    cx = W * 0.5
    cy = H * 0.5 + (1 - kin) * 320 + (1 - kout) * 320 + 4 * math.sin(t * 0.045) + p.get('dy', 60)
    vo = p.get('voile', 0.55) * k
    if vo > 0: dst[:] = (dst.astype(np.float32) * (1 - vo)).astype(np.uint8)

    def T(x, y): return (cx + (x - PW / 2) * s, cy + (y - PH / 2) * s)
    x0, y0 = T(0, 0); x1, y1 = T(PW, PH)
    ui.fill_poly(dst, ui.rrect(x0 + 16 * s, y0 + 20 * s, x1 + 16 * s, y1 + 20 * s, 66 * s), (0, 0, 0), 0.5 * k, blur=8)
    _gant(dst, _ell(*T(-18, PH * 0.80), 64 * s, 170 * s, 8), k, s, '#e6e5df')
    for yy in (0.55, 0.635, 0.72):
        _gant(dst, _ell(*T(PW - 6, PH * yy), 36 * s, 33 * s, 0), k, s)
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y1, 66 * s), hexc('#22408f'), k)
    ui.fill_poly(dst, ui.rrect(x0 + 5 * s, y0 + 5 * s, x1 - 5 * s, y1 - 5 * s, 61 * s), hexc('#141418'), k)
    sw, sh = int(round(SW * s)), int(round(SH * s))
    scr = np.empty((sh, sw, 3), np.uint8); scr[:] = hexc(ui.KIT['bg'])
    _page_classement(scr, s, p, fa)
    ui.put_text(scr, '22:47', 34 * s, 30 * s, 'montbold', int(24 * s), '#ffffff', anchor='lm')
    ui.fill_poly(scr, ui.rrect(sw - 82 * s, 20 * s, sw - 40 * s, 40 * s, 5 * s), hexc('#ffffff'), 1.0)
    ui.fill_poly(scr, ui.rrect(sw - 79 * s, 23 * s, sw - 70 * s, 37 * s, 3 * s), hexc(ROUGE), 1.0)
    sx0, sy0 = T(BORD, BORD)
    _colle(dst, scr, sx0, sy0, _masque(sw, sh, int(46 * s)), k)
    nx0, ny0 = T(PW / 2 - 64, 34); nx1, ny1 = T(PW / 2 + 64, 60)
    ui.fill_poly(dst, ui.rrect(nx0, ny0, nx1, ny1, 13 * s), (8, 8, 10), k)
    ui.fill_poly(dst, np.array([T(BORD, BORD + 60), T(BORD + 200, BORD), T(BORD + 300, BORD), T(BORD, BORD + 420)], np.float32),
                 (255, 255, 255), 0.04 * k)
    _gant(dst, _ell(*T(14, PH * 0.63), 24 * s, 86 * s, 24), k, s)
    # le pouce qui tire la page vers le bas (rafraîchir)
    fr = p.get('refresh')
    if fr is not None and fr - 10 <= fa < fr + 14:
        u = (fa - (fr - 10)) / 24.0
        X, Y = T(PW / 2 + 60, 380 + 260 * _io(u * 1.6))
        _gant(dst, _ell(X, Y, 34 * s, 70 * s, -20), k * (1.0 - max(0.0, (u - 0.8) / 0.2)), s)


# ---- vieille photo de groupe du serveur FPE (insert)
_PHOTO = {}
MEMBRES_PHOTO = ['sasaki', 'erzo', 'luna', 'ink', 'evan2', 'ashura', 'hanane', 'darky']


def _photo_img():
    img = _PHOTO.get('img')
    if img is not None: return img
    pw, ph = 1180, 720
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    im = np.zeros((ph, pw, 3), np.float32)
    ciel_h, ciel_b = np.array(hexc('#6aa8e8'), np.float32), np.array(hexc('#d8ecf8'), np.float32)
    u = np.clip(yy / (ph * 0.62), 0, 1)[..., None]
    im[:] = ciel_h * (1 - u) + ciel_b * u
    im = im.astype(np.uint8)
    # l'école FPE derrière eux (façade simple, fenêtres)
    ui.fill_poly(im, np.array([(140, 470), (140, 210), (590, 150), (1040, 210), (1040, 470)], np.float32), hexc('#d8cfc0'), 1.0)
    ui.fill_poly(im, np.array([(120, 214), (590, 140), (1060, 214), (1060, 232), (590, 160), (120, 232)], np.float32), hexc('#7a4a3a'), 1.0)
    for i in range(7):
        for j in range(2):
            x0 = 190 + i * 122; y0 = 250 + j * 100
            ui.fill_poly(im, np.array([(x0, y0), (x0 + 60, y0), (x0 + 60, y0 + 62), (x0, y0 + 62)], np.float32), hexc('#5a7898'), 1.0)
    ui.fill_poly(im, np.array([(540, 470), (540, 360), (640, 360), (640, 470)], np.float32), hexc('#6a4a32'), 1.0)
    ui.put_text(im, 'FPE', 590, 186, 'anton', 44, '#5865f2', 2, '#ffffff', anchor='cm')
    ui.fill_poly(im, np.array([(0, 470), (pw, 470), (pw, ph), (0, ph)], np.float32), hexc('#9aa890'), 1.0)
    ui.fill_poly(im, np.array([(0, 560), (pw, 540), (pw, ph), (0, ph)], np.float32), hexc('#8a9a7e'), 1.0)
    # les membres en rang, de face ou tournés vers le centre (échelle relative des planches respectée)
    k = 5.2
    n = len(MEMBRES_PHOTO)
    for i, who in enumerate(MEMBRES_PHOTO):
        sh = sprites.sheet(who)
        faces = 'R' if i < n / 2 else 'L'
        fr = sh.frame(sh.cat.stand_id, faces)
        f_ = k * sh.scale
        spr = cv2.resize(fr.rgba, (max(1, int(fr.w * f_)), max(1, int(fr.h * f_))), interpolation=cv2.INTER_NEAREST)
        cx = 110 + i * (pw - 220) / (n - 1)
        if who == 'evan2': cx = 590
        base = 640 if i % 2 == 0 else 610
        _colle_rgba(im, spr, cx - spr.shape[1] / 2, base - spr.shape[0])
    # vieillie : désaturée, chaude, vignette, rayures
    f32 = im.astype(np.float32)
    gris = f32.mean(-1, keepdims=True)
    f32 = f32 * 0.72 + gris * 0.28
    f32 *= np.array([0.86, 0.96, 1.06], np.float32)          # BGR : plus chaud
    vig = 1.0 - 0.35 * np.clip(((xx - pw / 2) / (pw / 2)) ** 2 + ((yy - ph / 2) / (ph / 2)) ** 2, 0, 1.4)
    f32 *= vig[..., None]
    f32 = np.clip(f32 + 14, 0, 255).astype(np.uint8)
    r = gfx.rng(7)
    for q in range(10):
        x0 = r.random() * pw
        gfx.line_mask_draw(f32, [np.array([(x0, 0), (x0 + 40 * (r.random() - 0.5), ph)], np.float32)], (240, 236, 228), width=1.0, alpha=0.18, additive=False)
    _PHOTO['img'] = f32
    return f32


def ui_photo(dst, f, p):
    """insert : la vieille photo de groupe dans son cadre, qui se rapproche lentement. p : t, dur"""
    t = p['t']; dur = p.get('dur', 120)
    k = min(_out3((t + 1) / 10.0), _out3((dur - t) / 10.0))
    if k <= 0.01: return
    ph = _photo_img()
    dst[:] = (dst.astype(np.float32) * (1 - 0.82 * k)).astype(np.uint8)
    z = 0.86 + 0.10 * (t / max(1.0, dur))
    pw_, ph_ = int(ph.shape[1] * z), int(ph.shape[0] * z)
    im = cv2.resize(ph, (pw_, ph_), interpolation=cv2.INTER_AREA)
    cx, cy = W / 2, H / 2 + 10
    x0, y0 = cx - pw_ / 2, cy - ph_ / 2
    b = 46 * z
    ui.fill_poly(dst, ui.rrect(x0 - b + 14, y0 - b + 18, x0 + pw_ + b + 14, y0 + ph_ + b + 18, 10), (0, 0, 0), 0.5 * k, blur=10)
    ui.fill_poly(dst, ui.rrect(x0 - b, y0 - b, x0 + pw_ + b, y0 + ph_ + b, 8), hexc('#5a3822'), k)
    ui.fill_poly(dst, ui.rrect(x0 - b * 0.55, y0 - b * 0.55, x0 + pw_ + b * 0.55, y0 + ph_ + b * 0.55, 6), hexc('#7a4e30'), k)
    ui.fill_poly(dst, np.array([(x0 - 6, y0 - 6), (x0 + pw_ + 6, y0 - 6), (x0 + pw_ + 6, y0 + ph_ + 6), (x0 - 6, y0 + ph_ + 6)], np.float32), hexc('#f0e8d8'), k)
    _colle(dst, im, x0, y0, np.ones((ph_, pw_), np.float32), k)
    # reflet de la vitre + lueur bleutée de la nuit
    ui.fill_poly(dst, np.array([(x0, y0 + ph_ * 0.1), (x0 + pw_ * 0.25, y0), (x0 + pw_ * 0.4, y0), (x0, y0 + ph_ * 0.6)], np.float32),
                 (255, 255, 255), 0.06 * k)
    ui.fill_poly(dst, np.array([(x0, y0), (x0 + pw_, y0), (x0 + pw_, y0 + ph_), (x0, y0 + ph_)], np.float32), hexc('#203060'), 0.10 * k)


ui.UI.update({'s11_carton': ui_carton, 's11_hud': ui_hud, 's11_marque': ui_marque, 's11_tel': ui_tel, 's11_photo': ui_photo})


# ================================================================================================ musique (une piste composée)
def _decode(rel):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(paths.ROOT, rel), '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)


def musique_s11(D, cles):
    """« Chillin' With My Friends » du début jusqu'à la photo (fondu), puis « Sad orchestral theme » jusqu'à la fin"""
    m = D.marks; N = D.N
    ft = m.get('triste', N - 300)
    nom = 's11_musique_%d_%d.wav' % (ft, N)
    p = os.path.join(paths.ROOT, 'out', 'film2', nom)
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's11_musique_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 's11_musique_*_48k.wav')):
            os.remove(old)
        SR = 48000
        out = np.zeros((int((N + 90) / 30.0 * SR), 2), np.float32)

        def pose(src, s0, t0, dur, db, fi, fo):
            i0 = int(s0 * SR); n = int(dur * SR); j0 = int(t0 * SR)
            seg = src[i0:i0 + n].copy(); n = len(seg)
            if n <= 0 or j0 >= len(out): return
            g = np.full(n, 10 ** (db / 20.0), np.float32)
            if fi > 0:
                k = min(n, int(fi * SR)); g[:k] *= np.linspace(0, 1, k, dtype=np.float32)
            if fo > 0:
                k = min(n, int(fo * SR)); g[n - k:] *= np.linspace(1, 0, k, dtype=np.float32)
            n = min(n, len(out) - j0)
            out[j0:j0 + n] += seg[:n] * g[:n, None]
        C = _decode(MUS_COMIQUE)
        dc = min(len(C) / SR, ft / 30.0 + 0.5)
        pose(C, 0.0, 0.0, dc, 0.0, 0.3, 2.5)
        R = _decode(MUS_TRISTE)
        pose(R, 0.0, ft / 30.0, min(len(R) / SR, (N - ft) / 30.0 + 1.0), -10.0, 2.0, 2.0)
        import soundfile as sf
        sf.write(p, out, SR, subtype='FLOAT')
    kit.musique(D, p, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=1.5, cles=sorted(cles), credit=CREDIT)


# ================================================================================================ la scène
FEN = [('bot', -620.0), ('dispute', -470.0), ('event', -320.0), ('staff', -170.0)]       # (genre, x) à d = 40
XP0, XP1 = 300.0, 1330.0                     # départ / arrivée du parcours
CHEMIN = [('haie', 430.0), ('haie', 600.0), ('haie', 740.0), ('mur', 880.0), ('haie', 1030.0)]
FOND = [('torii', 470, 120), ('tour', 560, 210), ('caisses', 660, 60), ('torii', 790, 250), ('tour', 960, 150),
        ('caisses', 1080, 90), ('torii', 1150, 200), ('tour', 680, 330), ('torii', 1240, 110)]
XA = 1280.0                                  # portique d'arrivée (d = 12)
XZ, XT = -1150.0, -1085.0                    # centre de la zone obscure, le trou
TEINTE = {'jour': (1.0, 1.0, 1.0), 'dore': (1.08, 0.96, 0.80), 'crepuscule': (0.92, 0.80, 0.82)}


def objets_parcours():
    objs = [dict(t=t, x=x, d=(4.0 if t != 'mur' else 0.0), devant=(t == 'mur')) for (t, x) in CHEMIN]
    objs += [dict(t=t, x=float(x), d=float(d)) for (t, x, d) in FOND]
    objs.append(dict(t='arrivee', x=XA, d=12.0))
    return objs


def build(duree=150.0, final=False, marques=None):
    marques = marques or {}
    D, S = kit.scene(duree, vue='r2:temple', lumiere='jour')
    F = film2.Film(D, 11)
    E = F.acteur('Evan', x=-560.0, face=1, pose='neutre_profil')
    M = F.acteur('Le Maître', x=-900.0, face=1, pose='neutre')
    M.visible = False
    X3 = kit.acteur(D, 'fond3', 0, 1, 0.0, 'neutre_profil')
    X4 = kit.acteur(D, 'fond4', 0, 1, 0.0, 'neutre_profil')
    X5 = kit.acteur(D, 'fond5', 0, 1, 0.0, 'neutre_3_4_calme')
    X6 = kit.acteur(D, 'fond6', 0, 1, 0.0, 'neutre_profil')
    XS = [X3, X4, X5, X6]
    for a in XS: a.visible = False
    TOUS = [E, M] + XS
    st = dict(caches=[], amb=[])

    # ---------------------------------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def tache(g): return kit.maintenant(D, g)

    def plus_tard(n, fn):
        def g():
            yield n
            fn()
        return tache(g())

    def montre(*acts):
        for a in TOUS: a.visible = a in acts

    def gp(a, taille=0.82, tete=0.11, **kw):
        """gros plan cadré sur l'image affichée (portrait compris)"""
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = (taille * 1.05 * H / hb) if hb > 1.45 * h else (taille * H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / H, **kw)

    def coupe(cx, cy, z, hc=30.0, duree=120, pousse=1.03, label=None):
        return kit._coupe(D, 'large', label, cx, cy, z, hc, duree, True, pousse)

    def lieu(nom, lum, etat='normal'):
        decor2.pose(D, nom, lumiere=lum, etat=etat)

    def ambiance(lum):
        for e in st['amb']:
            if e['f'] <= D.f: e['dur'] = (D.f - e['f']) / 30.0 + 0.8; e['fo'] = 0.8
        st['amb'] = []
        if lum == 'chambre':
            st['amb'] = [son('ambiance/interieur/piece_calme_appartement_01', 0.22, dur=60.0, fi=1.0, fo=2.0),
                         son('ambiance/nuit/nuit_grillons_campagne_01', 0.10, dur=60.0, fi=1.0, fo=2.0)]
        elif lum == 'crepuscule':
            st['amb'] = [son('ambiance/vent/vent_foret_01', 0.24, dur=60.0, fi=1.0, fo=1.0),
                         son('ambiance/nuit/nuit_insectes_vent_01', 0.12, dur=60.0, fi=1.0, fo=1.0)]
        else:
            st['amb'] = [son('ambiance/vent/vent_foret_01', 0.26, dur=60.0, fi=1.0, fo=1.0),
                         son('ambiance/matin/parc_oiseaux_01', 0.14, dur=60.0, fi=1.0, fo=1.0)]

    def carton(i, n=96):
        l1, l2 = F.texte(i).split(' : ', 1)
        D.ui('s11_carton', n, l1=l1 + ' :', l2=l2)
        son('tech/notifications/cloche_bronze_02', 0.42)
        son('combat/whoosh/whoosh_moyen_03', 0.35)
        return n

    def echec(n=62, y=H * 0.40, x=W / 2, size=230):
        D.ui('big_text', n, text='ÉCHEC', x=x, y=y, size=size, font='anton', fill='#ff3b3b', stroke=12, stroke_fill='#1a0000', rot=-7.0,
             mode='slam', spacing=6)
        son('tech/bips/erreur_buzz_jeu_02', 0.55)
        D.cam.shake(10, 8)

    def marque(ok, n=44, x=W * 0.86, y=H * 0.22):
        D.ui('s11_marque', n, ok=ok, x=x, y=y, r=74)
        son('tech/notifications/kalimba_deux_notes_01' if ok else 'tech/bips/erreur_buzz_jeu_01', 0.4)

    def court(a, x1, vit=5.0, anim='court', fps=16, pas=True):
        a.face = 1 if x1 > a.x else -1
        a.play(anim, fps=fps, loop='loop')
        n = max(2, int(abs(x1 - a.x) / vit))
        if pas:
            def g():
                for k in range(max(1, n // 6)):
                    son('combat/pas/course_0%d' % (1 + k % 6), 0.22, at=a)
                    yield 6
            tache(g())
        yield from D.move(a, x=x1, dur=n, e='lin')

    def marche(a, x1, vit=1.1, anim='marche', fps=None, fin=None, sonpas='combat/pas/pas_pierre_0%d'):
        a.visible = True; a.face = 1 if x1 > a.x else -1
        a.play(anim, fps=fps, loop='loop')
        n = max(2, int(abs(x1 - a.x) / vit))

        def g():
            for k in range(max(1, n // 12)):
                son(sonpas % (1 + k % 6), 0.18, at=a)
                yield 12
        tache(g())
        yield from D.move(a, x=x1, dur=n, e='lin')
        if fin: a.pose(fin)

    def cles_mus(*kv): st.setdefault('cles', []).extend(kv)

    # ---------------------------------------------------------------------------------------- 1. LA GESTION DE CRISE
    def exercice1():
        ambiance('jour')
        E.warp(-560.0); E.d = 0.0; E.face = 1; E.pose('neutre_profil')
        montre(E)
        # #0 : carton sur la cour du temple
        coupe(-420.0, 70.0, 2.6, duree=110, pousse=1.06, label='#0 carton exercice 1')
        D.cam.to(110, 'io', cx=-470.0)
        n = carton(0, 100)
        yield 40
        cles_mus((D.f, -4.0))
        yield n - 40
        # #1 : les fenêtres du serveur fictif s'ouvrent autour de lui
        coupe(-400.0, 58.0, 3.3, duree=90, pousse=1.04, label='#1 le serveur fictif')
        fen = []
        for k, (g, x) in enumerate(FEN):
            e = D.fx('s11_fenetre', 10 ** 4, 'under', x=x, y=8.0, d=40.0, w=88.0, h=56.0, genre=g, pop=8 + 9 * k,
                     etats=[(0, 'rouge')], badge=[(8 + 9 * k, 1)], choc=[])
            e['keep'] = True
            fen.append(e)
            son('tech/notifications/pop_instrument_01', 0.4, f=D.f + 8 + 9 * k)
        st['fen'] = fen
        E.pose('surprise')
        yield 56
        # compteur de problèmes + chrono (#3, #5)
        f0 = D.f
        probs = [(f0, 4)]
        hud = D.ui('s11_hud', None, f0=f0, fz=marques.get('chrono0', f0 + 600), probs=probs, s0=30)
        son('tech/bips/bip_montre_01', 0.4)

        def badge(i, n_, choc=False):
            e = fen[i]
            p = e['p']
            age = D.f - e['t0']
            D.fx_set(e, badge=list(p['badge']) + [(age, n_)], choc=list(p['choc']) + ([age] if choc else []))
            son('tech/notifications/notif_gazouillis_01', 0.22)

        def plus(n_):
            probs.append((D.f, n_))
        # #2 : il court d'un salon à l'autre (caméra qui le suit)
        D.cam.free(); D.cam.cut(cx=E.x + 40, cy=52.0, z=4.6, hc=30.0, auto_hc=False)
        D.kit['tl']['coupes'].append(dict(image=D.f, temps_s=round(D.f / 30.0, 3), plan='suivi', label='#2 il court partout', z=4.6))
        D.cam.follow(E, z=4.6, offx=30.0, offy=22.0, sp=0.22)
        yield from court(E, -620.0, vit=6.0)          # le bot
        E.face = 1
        E.play('coup_de_poing', fps=18, loop='once')
        yield 4
        son('combat/coups/coup_poing_moyen_01', 0.5, at=E); son('puissance/electricite/court_circuit_01', 0.45, at=E)
        D.fx('r_etincelles', 18, 'over', x=E.x + 10, y=20.0, d=40.0, n=16, vitesse=4, couleur='or')
        badge(0, 3, choc=True); plus(6)
        yield 14
        yield from court(E, -470.0, vit=6.5)          # la dispute
        E.face = 1; E.play('leve_l_index_explique', fps=14, loop='once')
        son('tech/clavier/clavier_rapide_01', 0.3, dur=0.8, fo=0.2)
        badge(1, 4); plus(7)
        yield 16
        yield from court(E, -170.0, vit=8.0, anim='sprint', fps=22)   # le staff absent
        E.face = 1; E.play('haussement_epaules', fps=14, loop='once')
        badge(3, 2); plus(9)
        yield 14
        yield from court(E, -320.0, vit=7.0)          # l'événement
        E.face = -1; E.play('frotte_les_mains', fps=14, loop='once')
        son('tech/clavier/clavier_rapide_02', 0.3, dur=0.7, fo=0.2)
        badge(2, 5); badge(1, 8); plus(12)
        yield 14
        yield from court(E, -620.0, vit=9.0, anim='sprint', fps=24)   # retour au bot
        E.face = 1; E.play('coup_de_poing', fps=18, loop='once')
        yield 4
        son('combat/coups/coup_poing_moyen_03', 0.5, at=E); son('puissance/electricite/court_circuit_02', 0.45, at=E)
        D.fx('r_etincelles', 18, 'over', x=E.x + 10, y=20.0, d=40.0, n=20, vitesse=5, couleur='or')
        badge(0, 9, choc=True); badge(3, 6); plus(17)
        yield 10
        yield from court(E, -470.0, vit=9.0, anim='sprint', fps=24)
        badge(1, 14); badge(2, 11); plus(23)
        # #4 : MAIS ATTENDEZ DEUX SECONDES !
        E.face = 1
        gp(E, taille=0.58, tete=0.12, duree=120, label='#4 MAIS ATTENDEZ')
        yield 2
        yield from F.L(4, geste='nerveux_goutte_proteste', fps=14, apres='nerveux', pos='cri')
        badge(0, 15); badge(3, 9); plus(31)
        # #5–6 : le chrono arrive à zéro ; ÉCHEC
        coupe(-445.0, 44.0, 5.2, duree=90, pousse=1.05, label='#5 chrono à zéro')
        D.marks['chrono0'] = D.f + 2
        yield 3
        son('tech/bips/acces_refuse_buzzer_02', 0.45)
        E.pose('choque_face')
        for e in fen:
            D.fx_set(e, etats=list(e['p']['etats']) + [(D.f - e['t0'], 'glitch')])
        son('tech/glitch/interference_hf_02', 0.35, dur=0.6, fo=0.2)
        yield 10
        echec(64)
        cles_mus((D.f - 4, -4.0), (D.f + 2, -26.0))
        yield 64
        hud['dur'] = D.f - hud['t0'] + 6
        for e in fen: D.stop_fx(e, 0)
        # #7 : le Maître s'approche
        M.warp(-690.0); M.d = 0.0; M.face = 1; M.visible = True
        E.face = -1; E.pose('gene')
        coupe(-578.0, 40.0, 6.2, duree=80, pousse=1.03, label='#7 le Maître s\'approche')
        cles_mus((D.f, -12.0))
        yield from marche(M, -600.0, vit=1.4, fps=8, fin='neutre')
        E.pose('neutre_profil')
        yield 10
        # #8–12 : champ / contrechamp
        kit.champ(D, M, E, duree=170, label='#8 Maître')
        yield 4
        yield from F.L(8, geste='parle_main_levee', fps=5, apres='neutre')
        kit.champ(D, E, M, duree=150, label='#9 Evan')
        yield 4
        yield from F.L(9, geste='haussement_epaules', fps=10, apres='neutre_profil')
        gp(M, taille=0.8, duree=150, label='#10 Maître')
        yield 4
        yield from F.L(10, geste='parle_explique', fps=6, apres='neutre')
        kit.champ(D, E, M, duree=120, label='#11 Evan')
        yield 4
        yield from F.L(11, pose='bras_croises')
        kit.champ(D, M, E, duree=190, label='#12 Maître')
        yield 4
        yield from F.L(12, pose='pointe_du_doigt', apres='bras_croises')
        # #13 : Evan ne répond pas
        E.pose('tete_baissee')
        gp(E, taille=0.82, duree=80, pousse=1.04, label='#13 silence')
        cles_mus((D.f - 4, -12.0), (D.f + 6, -28.0))
        yield 70

    # ---------------------------------------------------------------------------------------- 2. LE CONTRÔLE DE PUISSANCE
    def exercice2():
        lieu('temple', 'dore'); ambiance('dore')
        objs = objets_parcours()
        ev = {}
        P0 = D.fx('s11_parcours', 10 ** 5, 'under', objs=objs, ev={}, devant=False, teinte=TEINTE['dore']); P0['keep'] = True
        P1 = D.fx('s11_parcours', 10 ** 5, 'over', objs=objs, ev={}, devant=True, teinte=TEINTE['dore']); P1['keep'] = True

        def evenement(i, e_):
            ev[i] = e_
            for P in (P0, P1): D.fx_set(P, ev=dict(ev))

        def age(): return D.f - P0['t0']
        E.warp(XP0 + 10); E.d = 0.0; E.y = 0.0; E.face = 1; E.pose('pret_poings')
        for a, x, d, pz in ((X3, XP0 - 30, 40.0, 'neutre_profil'), (X4, XP0 - 70, 80.0, 'neutre_profil'), (X5, XP0 - 20, 120.0, 'neutre_garde_profil')):
            a.warp(x); a.d = d; a.face = 1; a.pose(pz)
        M.warp(XP1 + 80); M.d = 10.0; M.face = -1; M.pose('bras_croises')
        montre(E, X3, X4, X5, M)
        # #14 : carton sur le parcours
        coupe(820.0, 92.0, 2.0, duree=110, pousse=1.05, label='#14 carton exercice 2')
        D.cam.to(110, 'io', cx=760.0)
        cles_mus((D.f, -5.0))
        yield carton(14, 100)
        # #15 : même rôle, même énergie : les auras s'allument ensemble
        montre(E, X3, X4, X5)
        kit.plan_groupe(D, E, X3, X4, X5, duree=80, pousse=1.04, label='#15 même énergie')
        son('puissance/charge/aura_02', 0.4)
        auras = []
        for a in (E, X3, X4, X5):
            auras.append(D.fx('r_aura', 76, 'under', attach=a, h=42, l=16, couleur='or', intensite=[(0, 0.0), (10, 0.6)], etincelles=4))
            auras.append(D.fx('r_aura', 76, 'over', attach=a, h=42, l=16, couleur='or', devant=1.0, intensite=[(0, 0.0), (10, 0.35)], etincelles=0))
        yield 70
        # #16 : il accélère immédiatement
        gp(E, taille=0.7, duree=40, label='#16 départ')
        E.play('demarrage_super_vitesse', fps=20, loop='once')
        son('combat/whoosh/dash_rapide_01', 0.55, at=E)
        yield 12
        montre(E, X3, X4, X5, M)
        D.cam.free(); D.cam.cut(cx=E.x + 60, cy=50.0, z=4.2, hc=30.0, auto_hc=False)
        D.kit['tl']['coupes'].append(dict(image=D.f, temps_s=round(D.f / 30.0, 3), plan='suivi', label='#16 sprint', z=4.2))
        D.cam.follow(E, z=4.2, offx=70.0, offy=20.0, sp=0.3)
        cles_mus((D.f, -3.0))
        E.play('sprint', fps=26, loop='loop')
        tr = D.fx('r_trainee', 90, 'under', attach=E, off=(0, 16), l=10, couleur='or', alpha=0.6)
        fait = set()
        v = 13.0
        while E.x < XP1 - 40:
            E.x += v
            for i, (t_, xo) in enumerate(CHEMIN):
                if i in fait or E.x < xo - 8: continue
                fait.add(i)
                if t_ == 'haie':
                    evenement(i, ('vol', age(), 5.0, 3.2, -14.0))
                    son('combat/parades/choc_sec_bois_01', 0.55, at=xo); son('puissance/debris/debris_bois_01', 0.35, at=xo)
                    D.fx('r_debris', 40, 'over', x=xo, y=10.0, d=4.0, n=7, force=4.0, dir=40, ouverture=70, matiere='bois', taille=2.4)
                    D.fx('r_choc', 10, 'over', x=xo, y=12.0, force=0.45, angle=0)
                    D.cam.shake(5, 5)
                else:                                  # le mur : il le traverse
                    evenement(i, ('casse', age()))
                    son('combat/sol/fracas_bois_02', 0.7, at=xo); son('combat/chutes/impact_mur_02', 0.5, at=xo)
                    D.fx('r_choc', 14, 'over', x=xo, y=18.0, force=0.9, angle=0, couleur='or')
                    D.fx('r_debris', 55, 'over', x=xo + 4, y=20.0, n=30, force=6.5, dir=25, ouverture=80, matiere='bois', taille=3.4)
                    D.fx('r_poussiere', 40, 'over', x=xo, y=4.0, n=16, taille=11, couleur='sable')
                    decor2.choc(D, xo, 0, force=0.55)
                    D.cam.shake(14, 9)
            yield 1
        D.stop_fx(tr, 6)
        # dérape à l'arrivée
        E.play('derape', fps=16, loop='once')
        son('combat/chutes/glissade_terre_01', 0.5, at=E)
        D.fx('r_poussiere', 34, 'over', x=E.x - 6, y=2.0, n=12, taille=8, couleur='sable', dir=180)
        yield from D.move(E, x=XP1, dur=12, e='out3')
        # #17 : Premier !
        E.face = -1; E.pose('v_victoire')
        gp(E, taille=0.8, duree=70, label='#17 Premier !')
        yield 3
        yield from F.L(17, pose='v_victoire', pause=4)
        # #18 : tout le parcours s'effondre derrière lui (en chaîne depuis le mur)
        montre(E, X3, X4, X5, M)
        coupe(900.0, 86.0, 2.2, duree=90, pousse=1.07, label='#18 tout s\'effondre')
        cles_mus((D.f, -7.0))
        son('puissance/grondements/grondement_sol_01', 0.5, dur=5.0, fo=1.5)
        D.cam.shake(4, 80)
        ordre = sorted([i for i, o in enumerate(objs) if o['t'] in ('torii', 'tour', 'caisses')], key=lambda i: abs(objs[i]['x'] - 880.0))
        for k, i in enumerate(ordre):
            o = objs[i]
            sens = 1 if o['x'] >= 880.0 else -1
            T = 18 if o['t'] == 'caisses' else 22

            def tombe(i=i, o=o, sens=sens, T=T):
                evenement(i, ('chute', age(), sens, T))
                son('puissance/debris/effondrement_0%d' % (1 + i % 2), 0.4, at=o['x'], f=D.f + T)
                son('combat/sol/fracas_bois_01', 0.3, at=o['x'], f=D.f + T - 2)
                hh = _pieces(o['t'])[2]
                D.fx('r_poussiere', 46, 'under', delay=T, x=o['x'] + sens * hh * 0.6, y=2.0, d=o['d'], n=14, taille=13, couleur='sable')
                D.fx('r_debris', 44, 'under', delay=T, x=o['x'] + sens * hh * 0.7, y=4.0, d=o['d'], n=8, force=3.5, matiere='bois', taille=2.6)
            plus_tard(4 + 6 * k, tombe)
        X3.pose('neutre_profil'); X4.pose('choque'); X5.pose('peur_tombe_a_la_renverse')
        yield 4 + 6 * len(ordre) + 20
        # le portique d'arrivée tombe juste derrière lui
        E.face = -1; E.pose('regarde_par_dessus_epaule') if 'regarde_par_dessus_epaule' in E.sh.anims else E.pose('surprise')
        E.face = 1
        kit.plan_a_deux(D, E, M, duree=70, label='#18 le portique')
        ia = len(objs) - 1
        evenement(ia, ('chute', age(), -1, 20))
        son('combat/sol/fracas_bois_02', 0.5, at=XA, f=D.f + 20); son('puissance/debris/effondrement_02', 0.4, at=XA, f=D.f + 20)
        D.fx('r_poussiere', 46, 'under', delay=20, x=XA - 40, y=2.0, d=12.0, n=18, taille=14, couleur='sable')
        yield 22
        D.cam.shake(9, 8)
        E.face = -1; E.pose('surprise')
        yield 24
        # #19 : ÉCHEC
        E.pose('choque_face'); E.face = 1
        gp(E, taille=0.8, duree=80, label='#19 ÉCHEC')
        yield 6
        echec(62, y=H * 0.42, x=W * 0.74, size=200)
        cles_mus((D.f - 2, -24.0))
        yield 62
        cles_mus((D.f, -12.0))
        # #20–22
        E.face = 1; M.face = -1
        kit.champ(D, E, M, duree=110, label='#20 Evan')
        yield 3
        yield from F.L(20, geste='nerveux_goutte_proteste', fps=14, apres='nerveux')
        kit.champ(D, M, E, duree=170, label='#21 Maître')
        yield 4
        yield from F.L(21, pose='bras_croises', apres='blase')
        E.pose('neutre_profil')
        gp(E, taille=0.8, duree=110, label='#22 Evan')
        yield 6
        yield from F.L(22, geste='gene_main_derriere_tete', fps=10, apres='gene')
        yield 10
        D.stop_fx(P0, 0); D.stop_fx(P1, 0)

    # ---------------------------------------------------------------------------------------- 3. LA CONFIANCE
    def exercice3():
        lieu('temple', 'crepuscule'); ambiance('crepuscule')
        E.warp(XZ - 90); E.d = 0.0; E.y = 0.0; E.face = 1; E.pose('neutre_profil')
        X6.warp(XZ + 230); X6.d = 0.0; X6.face = -1; X6.pose('neutre_profil')
        M.warp(XZ + 330); M.d = 40.0; M.face = -1; M.pose('bras_croises')
        montre(E, X6, M)
        trou = D.fx('s11_trou', 10 ** 5, 'under', x=XT, dc=0.0, rx=19.0, rd=42.0); trou['keep'] = True
        zone = D.fx('s11_obscur', 10 ** 5, 'screen', mode='zone', xc=XZ, yc=30.0, rx=150.0, ry=95.0, amt=[(0, 0.0), (14, 1.0)]); zone['keep'] = True
        # #23 : carton
        coupe(XZ + 120, 72.0, 2.9, duree=110, pousse=1.05, label='#23 carton exercice 3')
        cles_mus((D.f, -6.0))
        yield carton(23, 100)
        # #24 : le membre à l'extérieur guide
        kit.gros_plan(D, X6, taille=0.95, duree=70, label='#24 le membre guide')
        X6.pose('appelle_crie')
        yield 34
        X6.pose('trois_quarts_bras_tendu')
        son('combat/whoosh/whoosh_tres_court_02', 0.2)
        yield 40
        # #25 : dans le noir, il écoute… puis suit son instinct
        D.stop_fx(zone, 0)
        vue = D.fx('s11_obscur', 10 ** 5, 'screen', mode='vue', attach=E, r=30.0, amt=1.0, max=0.9); vue['keep'] = True
        montre(E)
        E.pose('main_visiere')
        gp(E, taille=0.7, duree=150, pousse=1.04, label='#25 il écoute')
        cles_mus((D.f, -16.0))
        yield 44
        E.pose('reflexion')
        yield 36
        E.pose('rire_narquois')
        yield 26
        # il part à DROITE ; plan moyen : le halo autour de lui révèle le trou au sol juste devant ses pieds
        E.warp(XT - 66); E.face = 1
        D.stop_fx(vue, 0)
        vue = D.fx('s11_obscur', 10 ** 5, 'screen', mode='vue', attach=E, r=44.0, amt=1.0, max=0.88); vue['keep'] = True
        coupe(XT - 24, 30.0, 7.5, hc=20.0, duree=70, pousse=1.02, label='#25 le trou')
        E.play('marche_rapide', fps=12, loop='loop')
        n = int(54 / 1.4)
        for k in range(n):
            E.x += 1.4
            if k % 8 == 0: son('combat/pas/pas_pierre_0%d' % (1 + k % 6), 0.18, at=E)
            yield 1
        # il met le pied dans le vide : chute jouée UNE fois, il s'enfonce dans le trou
        E.play('tombe_affole', fps=14, loop='once')
        son('combat/whoosh/whoosh_rapide_04', 0.4)
        yield from D.move(E, x=XT - 2, y=-9.0, dur=13, e='in')
        # coupe franche : au fond de la fosse, il tombe du haut de l'image et s'écrase sur les fesses
        D.stop_fx(vue, 0)
        fosse = D.fx('s11_fosse', 10 ** 5, 'under', x=XT, y=0.0); fosse['keep'] = True
        E.warp(XT, 80.0); E.d = 0.0; E.face = 1
        E.play('tombe_bras_ecartes', fps=8, loop='once')
        coupe(XT, 26.0, 13.0, hc=20.0, duree=100, pousse=1.03, label='#26 il tombe au fond du trou')
        yield from D.move(E, y=0.0, dur=8, e='in')
        E.pose('assis_sol')
        son('combat/chutes/chute_corps_sourde_02', 0.6)
        D.fx('r_poussiere', 30, 'under', x=XT, y=0.0, n=8, taille=5, couleur='terre')
        D.cam.shake(8, 6)
        cles_mus((D.f, -24.0))
        yield 4
        # #26 : AÏE ! (au fond du trou, bien visible)
        yield from F.L(26, pos='cri', pause=8, yc=982)          # texte sous ses pieds, pas sur lui
        D.stop_fx(fosse, 0)
        # la zone obscure se dissipe ; le Maître accroupi au bord
        M.warp(XT - 26); M.d = 10.0; M.face = 1; M.pose('accroupi_regarde_en_bas'); M.visible = True
        montre(M)
        kit.gros_plan(D, M, taille=0.72, tete=0.18, duree=150, label='#27 Maître au bord')
        D.fx('s11_obscur', 26, 'screen', mode='zone', xc=XZ, yc=30.0, rx=150.0, ry=95.0, amt=[(0, 1.0), (24, 0.0)])
        son('puissance/teleportation/magie_scintille_02', 0.25)
        cles_mus((D.f, -13.0))
        yield 20
        yield from F.L(27)
        # #28 : au fond de la fosse
        fosse = D.fx('s11_fosse', 10 ** 5, 'under', x=XT, y=0.0); fosse['keep'] = True
        E.warp(XT, 0.0); E.d = 0.0; E.face = 1; E.pose('assis_sol'); E.visible = True
        montre(E)
        coupe(XT, 26.0, 13.0, hc=20.0, duree=140, pousse=1.03, label='#28 au fond du trou')
        yield 12
        yield from F.L(28)
        D.stop_fx(fosse, 0)
        # #29 : Bien entendu.
        M.warp(XT - 30); M.d = 6.0; M.face = 1; M.pose('blase')
        montre(M)
        gp(M, taille=0.8, duree=90, label='#29 Bien entendu.')
        yield 8
        yield from F.L(29, pose='blase', pause=24)
        D.stop_fx(trou, 0)

    # ---------------------------------------------------------------------------------------- 4. MONTAGE D'ÉCHECS (#30)
    def montage():
        cles_mus((D.f, -4.0))
        # V1 : deux fondateurs traversent le parcours sans rien abîmer
        lieu('temple', 'jour'); ambiance('jour')
        objs = objets_parcours()
        X4.warp(560.0); X4.d = 0.0; X5.warp(520.0); X5.d = 18.0
        montre(X4, X5)
        coupe(630.0, 40.0, 5.4, duree=76, pousse=1.04, label='#30 V1 les autres réussissent')
        D.fx('s11_parcours', 76, 'under', objs=objs, ev={}, devant=False, teinte=TEINTE['jour'])
        D.fx('s11_parcours', 76, 'over', objs=objs, ev={}, devant=True, teinte=TEINTE['jour'])
        D.cam.to(76, 'lin', cx=680.0)
        tache(marche(X4, 700.0, vit=1.9, fps=12, sonpas='combat/pas/pas_pierre_0%d'))
        tache(marche(X5, 660.0, vit=1.9, anim='marche', fps=12, sonpas='combat/pas/pas_pierre_0%d'))
        yield 30
        marque(True, 42)
        yield 46
        # V2 : Evan fonce, renverse une haie et s'étale
        lieu('temple', 'dore')
        objs2 = [dict(t='haie', x=600.0, d=4.0), dict(t='caisses', x=700.0, d=30.0), dict(t='torii', x=520.0, d=120.0)]
        ev2 = {}
        E.warp(510.0); E.d = 0.0; E.y = 0.0; E.face = 1; E.visible = True
        montre(E)
        coupe(585.0, 30.0, 8.0, duree=74, pousse=1.04, label='#30 V2 Evan tombe')
        Q = D.fx('s11_parcours', 74, 'under', objs=objs2, ev={}, devant=False, teinte=TEINTE['dore'])
        E.play('sprint', fps=26, loop='loop')
        son('combat/whoosh/dash_rapide_02', 0.4, at=E)
        for k in range(10):
            E.x += 9.0
            yield 1
        ev2[0] = ('vol', D.f - Q['t0'], 4.0, 3.5, -16.0); D.fx_set(Q, ev=dict(ev2))
        son('combat/parades/choc_sec_bois_01', 0.55, at=E)
        D.fx('r_debris', 36, 'over', x=600.0, y=10.0, d=4.0, n=6, force=3.5, dir=50, matiere='bois', taille=2.4)
        E.play('chute_comique_renverse', fps=8, loop='once')
        yield from D.move(E, x=E.x + 34, dur=10, e='out')
        E.pose('a_terre_dos')
        son('combat/chutes/chute_corps_sol_02', 0.5, at=E)
        D.fx('r_poussiere', 30, 'over', x=E.x, y=2.0, n=10, taille=8, couleur='sable')
        D.cam.shake(6, 6)
        yield 10
        marque(False, 40)
        yield 44
        # V3 : la gestion de crise : un fondateur calme règle tout, Evan est débordé
        lieu('temple', 'jour')
        X3.warp(-470.0); X3.d = 0.0; X3.face = 1; X3.pose('pouce_leve')
        montre(X3)
        coupe(-440.0, 46.0, 4.8, duree=44, pousse=1.03, label='#30 V3a un autre réussit')
        fs = []
        for k, (g, x) in enumerate(FEN):
            fs.append(D.fx('s11_fenetre', 44, 'under', x=x, y=8.0, d=40.0, w=88.0, h=56.0, genre=g, pop=0,
                           etats=[(0, 'rouge'), (6 + 5 * k, 'ok')], badge=[(0, 1)], choc=[]))
            son('tech/notifications/kalimba_deux_notes_01', 0.2, f=D.f + 6 + 5 * k)
        yield 44
        E.warp(-470.0); E.d = 0.0; E.y = 0.0; E.face = 1; E.pose('main_sur_la_tete')
        montre(E)
        coupe(-450.0, 42.0, 5.6, duree=46, pousse=1.06, label='#30 V3b Evan débordé')
        for k, (g, x) in enumerate(FEN):
            D.fx('s11_fenetre', 46, 'under', x=x, y=8.0, d=40.0, w=88.0, h=56.0, genre=g, pop=0, etats=[(0, 'rouge')],
                 badge=[(0, 9), (12, 21), (22, 38), (32, 64)], choc=[16, 30])
        for q in range(4): son('tech/notifications/notif_gazouillis_01', 0.2, f=D.f + 4 + 10 * q)
        yield 14
        marque(False, 32)
        yield 32
        # V4 : l'arrivée : tous sont là, Evan arrive dernier, épuisé
        lieu('temple', 'crepuscule')
        for a, x, d, pz in ((X3, 1160.0, 30.0, 'fier_poing_leve'), (X4, 1200.0, 60.0, 'pouce_leve_de_face'), (X5, 1235.0, 20.0, 'victoire_poing_leve'),
                            (X6, 1270.0, 50.0, 'pouce_leve')):
            a.warp(x); a.d = d; a.face = -1; a.pose(pz)
        E.warp(1020.0); E.d = 0.0; E.y = 0.0; E.face = 1
        montre(E, X3, X4, X5, X6)
        coupe(1125.0, 44.0, 6.0, duree=84, pousse=1.04, label='#30 V4 Evan dernier')
        yield from court(E, 1110.0, vit=3.0, anim='court', fps=10)
        E.play('epuise_a_genoux', fps=8, loop='once')
        son('voix/generique/essoufflement_homme_01', 0.4, at=E)
        yield 26
        marque(False, 40)
        yield 42

    # ---------------------------------------------------------------------------------------- 5. LE SOIR, DANS SA CHAMBRE
    def chambre():
        lieu('chambre', 'nuit', 'en_main'); ambiance('chambre')
        info = decor2.info('chambre')['reperes']
        cc = info['couche']
        E.warp(cc['x'], cc['y']); E.d = cc['d']; E.face = -1; E.pose('allonge'); E.visible = True
        montre(E)
        cles_mus((D.f, -9.0))
        # #31 : il consulte les résultats
        coupe(-450.0, 52.0, 6.2, hc=40.0, duree=90, pousse=1.05, label='#31 la chambre, le soir')
        yield 76
        # #32 : « Classement » 29e sur 30.
        f0 = D.f
        tel = D.ui('s11_tel', None, f0=f0, label=F.bat(32)['qui'], rang1=F.texte(32), rang2=F.texte(35), refresh=None, voile=0.6,
                   sortie=True)
        F.joue.append(32)
        coupe(-450.0, 40.0, 9.0, hc=40.0, duree=110, pousse=1.02, label='#32 le classement')
        son('tech/clavier/bouton_interface_03', 0.35)
        yield 100
        tel['dur'] = D.f - tel['t0'] + 6
        yield 6
        # #33
        x0, x1, y0, y1 = kit.bbox(E)
        coupe((x0 + x1) / 2 - 4, (y0 + y1) / 2 + 8, 16.0, hc=34.0, duree=150, pousse=1.04, label='#33 au moins pas dernier')
        yield 8
        yield from F.L(33, voile=0.85)
        # #34–35 : le classement s'actualise : 30e sur 30.
        f0 = D.f
        tel = D.ui('s11_tel', None, f0=f0, label=F.bat(32)['qui'], rang1=F.texte(32), rang2=F.texte(35), refresh=f0 + 26,
                   fin_refresh=f0 + 58, voile=0.6, sortie=True)
        coupe(-450.0, 40.0, 9.0, hc=40.0, duree=110, pousse=1.02, label='#34 le classement s\'actualise')
        son('tech/clavier/souris_clic_01', 0.3, f=D.f + 18)
        son('tech/notifications/ding_instrument_grave_01', 0.45, f=f0 + 58)
        yield 104
        tel['dur'] = D.f - tel['t0'] + 6
        yield 6
        # silence ; #36
        coupe((x0 + x1) / 2 - 4, (y0 + y1) / 2 + 8, 16.0, hc=34.0, duree=150, pousse=1.04, label='#36 fermer ma gueule')
        cles_mus((D.f, -20.0))
        E.play('allonge_bulle_pense', fps=5, loop='once')
        yield 46
        yield from F.L(36, pause=14, voile=0.85)
        # #37 : il pose le téléphone ; la photo de groupe
        son('ambiance/papier/livre_pose_01', 0.4)
        yield 8
        lieu('chambre', 'nuit', 'normal')
        D.mark('triste')
        cles_mus((D.f, -12.0))
        E.warp(-468.0, 0.0); E.d = 0.0; E.face = -1; E.pose('neutre_profil')
        cadre = D.fx('s11_cadre', 10 ** 4, 'under', x=-518.0, y=26.0, d=34.0); cadre['keep'] = True
        coupe(-492.0, 30.0, 8.0, hc=34.0, duree=80, pousse=1.04, label='#37 il regarde la photo')
        son('combat/pas/pas_baskets_02', 0.15, at=E)
        yield 56
        D.ui('s11_photo', 140)
        son('ambiance/papier/papier_froisse_01', 0.12)
        yield 140
        # son sourire disparaît
        E.pose('neutre_profil')
        gp(E, taille=0.6, tete=0.12, duree=150, pousse=1.04, label='#37 le sourire disparaît')
        yield 30
        E.play('tete_baissee_triste', fps=4, loop='once')
        yield 40
        # #38
        yield from F.L(38, pose='tete_baissee', vol=0.6, pause=10, voile=0.85)
        coupe(-470.0, 56.0, 5.6, hc=40.0, duree=110, pousse=0.97, label='fin : la chambre dans la nuit')
        yield 96

    def main():
        D.mark('debut')
        yield from exercice1()
        yield from exercice2()
        yield from exercice3()
        yield from montage()
        yield from chambre()
        D.mark('fin')
        F.fin()
        yield D.N

    D.run(main())
    fin = D.marks.get('fin', D.N)
    cl = st.get('cles', [])
    musique_s11(D, [(0, -5.0)] + cl + [(fin + 10, -14.0)])
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(200.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 2) / 30.0, final=True, marques=dict(D.marks))


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(10, 24))
