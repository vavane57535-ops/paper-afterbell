"""s01 « Être fondateur » (film 2, acte I) — battements #0 à #34. Ouverture du film : DIALOGUE + MONTAGE (générique d'intro).

#0–6  décor `livre` (lumière « sombre », bougie) : noir, bruit de pages ; le livre apparaît et s'ouvre ; les illustrations du film 1
      se peignent seules (l'école, les moments calmes, le combat contre Metallix) ; l'encre s'écrit ; narration d'Evan (#2, #4, #6) ;
      #3 une page tourne sur Evan et les membres face à Metallix ; #5 le livre se referme.
#7–32 décor `chambre` (lumière « matin ») : Evan dort ; la sonnerie ; chute du lit (gag, plan fixe large) ; #9 le téléphone (appel
      vidéo de Luna) ; #10–27 l'appel en champ-contrechamp : l'écran du téléphone en gros plan (Luna plein cadre, Ink et Ashura au
      Uno derrière elle, décor `reunion`) / Evan au sol dans sa chambre ; #16 criquets ; #19 zoom brusque sur le cri ; #24 insert du
      +4 ; #28 fin d'appel, écran noir ; #29–31 salle de bain, miroir, gros plan de l'horloge ; #32 sprint à travers la maison
      (travelling latéral), il ignore la porte et sort par la fenêtre (qui vole en éclats).
#33–34 GÉNÉRIQUE D'INTRO (≈ 33 s, coupes sur les temps) : vignettes du quotidien du serveur (Evan qui court, le Uno, Chann à
      l'ordinateur, Darky et ses machines, Sasaki qui bricole, Erzo qui s'entraîne, Hanane sur le toit, Itsu immobile), puis tout le
      monde devant l'école et le carton titre #34 « FPE : LE DERNIER FONDATEUR » (sous-titre « Le Grand Raid II »).
Musique (une seule piste composée ici, GUIDE_SCENES § 5) : i_miss_you (livre) -> chillin_with_my_friends (réveil, coupée net aux
criquets) -> anime_esque intro + pont + fin (générique).

  python3 -I scenes2/s01_etre_fondateur.py build | png [images…] | (rien) -> out/film2/s01.mp4
"""
import os, sys, math, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import cv2
from engine import kit, film2, decor2, ui, gfx, paths
from engine import fx as _fx
from engine import decor2_lieu_livre as LV
from engine.gfx import W, H, hexc

NOM = 's01'
FPS = 30
MUS_LIVRE = 'assets/music/libres/07_flashback_nostalgique/i_miss_you.ogg'
MUS_REVEIL = 'assets/music/libres/02_soiree_potes/chillin_with_my_friends.mp3'
MUS_GEN = ['assets/music/libres/10_generique/anime_esque_intro_outro_intro.ogg',
           'assets/music/libres/10_generique/anime_esque_intro_outro_pont_boucle.ogg',
           'assets/music/libres/10_generique/anime_esque_intro_outro_fin.ogg']
GEN_ATTAQUE = 1.0              # le morceau du générique attaque à 1,0 s (silence de tête)
TEMPS = 60.0 / 95.6            # un temps du générique (95,6 bpm)
CREDIT = ("« I Miss You » par Patrick de Arteaga (CC-BY 4.0, OpenGameArt) ; « Chillin' With My Friends » by Eric Matyas "
          "www.soundimage.org (Soundimage, attribution DANS la vidéo) ; « Play Now » (Anime-esque Intro-Outro Theme : intro + pont + fin) "
          "par Cleyton Kauffman (CC0, OpenGameArt)")

CH = decor2.info('chambre')['reperes']
LIVRE_CAM = LV.CAMERAS


# ================================================================================================ petits outils de dessin
def _ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def _io(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _kf(keys, t):
    if not keys: return 0.0
    if t <= keys[0][0]: return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if ta <= t < tb: return va + (vb - va) * _io((t - ta) / max(1e-6, tb - ta))
    return keys[-1][1]


def _ell(cx, cy, rx, ry, ang=0.0, n=28):
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(cx + c * rx * math.cos(a) - s_ * ry * math.sin(a), cy + s_ * rx * math.cos(a) + c * ry * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def _gant(dst, pts, al, s, col='#f2f1ec'):
    """forme de gant blanc à contour noir"""
    P = np.array(pts, np.float32)
    gfx.line_mask_draw(dst, [np.vstack([P, P[:1]])], (16, 16, 20), width=max(2.0, 8 * s), alpha=al, additive=False)
    ui.fill_poly(dst, P, hexc(col), al)


def _colle(dst, img, x0, y0, mask, al):
    h, w = img.shape[:2]
    X0, Y0 = int(round(x0)), int(round(y0))
    a0, b0 = max(0, X0), max(0, Y0); a1, b1 = min(dst.shape[1], X0 + w), min(dst.shape[0], Y0 + h)
    if a1 <= a0 or b1 <= b0: return
    sub = img[b0 - Y0:b1 - Y0, a0 - X0:a1 - X0].astype(np.float32)
    m = mask[b0 - Y0:b1 - Y0, a0 - X0:a1 - X0, None] * al
    d = dst[b0:b1, a0:a1].astype(np.float32)
    dst[b0:b1, a0:a1] = (sub * m + d * (1 - m)).astype(np.uint8)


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


def _rect_tourne(dst, cx, cy, w, h, ang, col, al=1.0, bord=None, bw=2.0):
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = np.array([(cx + c * x - s_ * y, cy + s_ * x + c * y) for x, y in
                  ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], np.float32)
    ui.fill_poly(dst, P, hexc(col) if isinstance(col, str) else col, al)
    if bord:
        gfx.line_mask_draw(dst, [np.vstack([P, P[:1]])], hexc(bord), width=bw, alpha=al, additive=False)
    return P


UNO = {'r': '#d8262b', 'b': '#1f6fd0', 'v': '#2b9a3c', 'j': '#f2c21a', 'n': '#151515'}


def _carte_uno(dst, cx, cy, w, ang, coul, texte='', al=1.0, dos=False):
    """carte de Uno vue de face (couleur, ovale blanc, chiffre) ou de dos (noire, ovale rouge) ; w = largeur en px"""
    h = w * 1.5
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def R(x, y): return (cx + c * x - s_ * y, cy + s_ * x + c * y)
    ui.fill_poly(dst, np.array([R(*p) for p in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], np.float32),
                 hexc('#fbfbf6'), al)
    m = w * 0.07
    ui.fill_poly(dst, np.array([R(*p) for p in ((-w / 2 + m, -h / 2 + m), (w / 2 - m, -h / 2 + m), (w / 2 - m, h / 2 - m),
                                                 (-w / 2 + m, h / 2 - m))], np.float32), hexc(UNO['n'] if dos else UNO[coul]), al)
    ov = np.array([R(x, y) for x, y in _ell(0, 0, w * 0.30, h * 0.40, 0, 24)], np.float32)
    rot = np.array([((p[0] - cx) * math.cos(math.radians(-30)) - (p[1] - cy) * math.sin(math.radians(-30)) + cx,
                     (p[0] - cx) * math.sin(math.radians(-30)) + (p[1] - cy) * math.cos(math.radians(-30)) + cy) for p in ov], np.float32)
    if dos:
        ui.fill_poly(dst, rot, hexc('#d8262b'), al)
        if w > 40: ui.put_text(dst, 'UNO', cx, cy, 'anton', int(w * 0.26), '#f2c21a', max(1, int(w * 0.02)), '#151515', anchor='cm', alpha=al, rot=-ang + 30)
        return
    if coul == 'n':                                   # +4 : ovale découpé en quatre couleurs
        ca, sa = math.cos(math.radians(ang - 30)), math.sin(math.radians(ang - 30))
        for k, cc in enumerate(('r', 'b', 'j', 'v')):
            pts = [(cx, cy)]
            for th in np.linspace(k * math.pi / 2, (k + 1) * math.pi / 2, 10):
                ex, ey = w * 0.30 * math.cos(th), h * 0.40 * math.sin(th)
                pts.append((cx + ca * ex - sa * ey, cy + sa * ex + ca * ey))
            ui.fill_poly(dst, np.array(pts, np.float32), hexc(UNO[cc]), al)
    else:
        ui.fill_poly(dst, rot, hexc('#fbfbf6'), al)
    if texte and w > 30:
        ui.put_text(dst, texte, cx, cy, 'anton', int(w * (0.42 if coul != 'n' else 0.36)), '#ffffff' if coul == 'n' else UNO[coul],
                    max(1, int(w * 0.03)), '#151515', anchor='cm', alpha=al, rot=-ang)
        for sx_, sy_ in ((-0.31, -0.36), (0.31, 0.36)):
            X, Y = R(w * sx_, h * sy_)
            ui.put_text(dst, texte, X, Y, 'anton', int(w * 0.16), '#ffffff', max(1, int(w * 0.015)), '#151515', anchor='cm', alpha=al, rot=-ang)


# ================================================================================================ effets dans le monde
@_fx.fx('s01_zzz')
def fx_zzz(dst, cam, age, dur, seed, p):
    """« z » qui montent au-dessus de la tête d'un dormeur"""
    al0 = min(1.0, age / 10.0) * min(1.0, max(0.0, (dur - age) / 8.0))
    for i in range(3):
        ph = (age / 54.0 + i / 3.0) % 1.0
        X, Y = cam.w2s(p['x'] + 7 * ph + 1.5 * math.sin(ph * 6 + i), p['y'] + 16 * ph)
        sz = int((3.5 + 4.5 * ph) * cam.z)
        a = al0 * math.sin(math.pi * ph)
        if a > 0.02 and sz > 6:
            ui.put_text(dst, 'z', X, Y, 'mont', sz, '#ffffff', max(2, sz // 9), '#2a3a5c', anchor='cm', alpha=a)


@_fx.fx('s01_cartes')
def fx_cartes(dst, cam, age, dur, seed, p):
    """le Uno sur la table (pile + cartes en main), dessiné à sa profondeur. p : pile (x, y), dessus (couleur du dessus),
    mains [(x, y, ang, n)], w (largeur d'une carte en unités)"""
    w = p.get('w', 3.4) * cam.z
    x, y = p['pile']
    X, Y = cam.w2s(x, y)
    for k, (cc, a) in enumerate((('b', -14), ('v', 9), ('j', -4))):
        _carte_uno(dst, X + (k - 1) * w * 0.12, Y - k * 0.6, w, a + 90 * 0, cc, '', 1.0)
    dessus = p.get('dessus', 'r')
    _carte_uno(dst, X + w * 0.1, Y - 2, w, 6, dessus, '+4' if dessus == 'n' else '7')
    for (mx, my, ang, n) in p.get('mains', ()):
        X, Y = cam.w2s(mx, my)
        for k in range(n):
            _carte_uno(dst, X + (k - (n - 1) / 2) * w * 0.28, Y, w * 0.9, ang + (k - (n - 1) / 2) * 12, 'r', '', 1.0, dos=True)


# ================================================================================================ interfaces (écran)
def ui_tel(dst, f, p):
    """le téléphone d'Evan dans sa main gantée, en gros plan. p : page 'appel' (appel vidéo entrant de Luna, le pouce accepte à
    p['clic']) | 'noir' (écran éteint après l'appel) ; voile"""
    t = p['t']; dur = p.get('dur') or 10 ** 6
    kin = _ease((t + 1) / 8.0)
    kout = min(1.0, max(0.0, (dur - t) / 5.0))
    k = min(kin, kout)
    if k <= 0.01: return
    PW, PH, BORD = 520.0, 960.0, 22.0
    SW, SH = PW - 2 * BORD, PH - 2 * BORD
    s = 0.92
    vo = p.get('voile', 0.55) * k
    if vo > 0: dst[:] = (dst.astype(np.float32) * (1 - vo)).astype(np.uint8)
    cx = W * 0.5; cy = H * 0.53 + (1 - kin) * 260 + (1 - kout) * 260 + 4 * math.sin(t * 0.05)
    def T(x, y): return (cx + (x - PW / 2) * s, cy + (y - PH / 2) * s)
    x0, y0 = T(0, 0); x1, y1 = T(PW, PH)
    ui.fill_poly(dst, ui.rrect(x0 + 16 * s, y0 + 20 * s, x1 + 16 * s, y1 + 20 * s, 64 * s), (0, 0, 0), 0.5 * k, blur=8)
    _gant(dst, _ell(*T(-18, PH * 0.80), 64 * s, 170 * s, 8), k, s, '#e6e5df')
    for yy in (0.55, 0.635, 0.72):
        _gant(dst, _ell(*T(PW - 6, PH * yy), 36 * s, 33 * s, 0), k, s)
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y1, 64 * s), hexc('#22408f'), k)
    ui.fill_poly(dst, ui.rrect(x0 + 5 * s, y0 + 5 * s, x1 - 5 * s, y1 - 5 * s, 59 * s), hexc('#141418'), k)
    sw, sh = int(round(SW * s)), int(round(SH * s))
    scr = np.empty((sh, sw, 3), np.uint8)
    def Q(v): return v * s
    page = p.get('page', 'appel')
    if page == 'appel':
        g0, g1 = np.array(hexc('#2b2d31'), np.float32), np.array(hexc('#111214'), np.float32)
        u = np.linspace(0, 1, sh, dtype=np.float32)[:, None, None]
        scr[:] = (g0 * (1 - u) + g1 * u).astype(np.uint8)
        tc = p.get('clic')
        accepte = tc is not None and t >= tc
        ui.put_text(scr, 'Appel vidéo entrant…' if not accepte else 'Connexion…', Q(SW / 2), Q(150), 'monts', int(30 * s), ui.KIT['muted'], anchor='cm')
        AV = int(Q(230))
        ac_x, ac_y = Q(SW / 2), Q(390)
        for r_k in range(3):                       # ondes qui pulsent autour de l'avatar
            ph = ((t / 34.0) + r_k / 3.0) % 1.0
            if accepte: break
            rr = Q(130 + 110 * ph)
            P = np.array([(ac_x + math.cos(a) * rr, ac_y + math.sin(a) * rr) for a in np.linspace(0, 2 * math.pi, 64)], np.float32)
            gfx.line_mask_draw(scr, [P], hexc('#23a55a'), width=max(1.0, 5 * s), alpha=0.7 * (1 - ph), additive=False)
        gfx.over_pm(scr, ui.avatar_pm('luna', AV, '#2b2d31'), int(ac_x - AV / 2), int(ac_y - AV / 2), 1.0)
        ui.put_text(scr, 'Luna', Q(SW / 2), Q(580), 'mont', int(62 * s), '#ffffff', anchor='cm')
        ui.role_pill(scr, Q(SW / 2 - 70), Q(622), 'staff', size=int(28 * s))
        # boutons : refuser (rouge) / accepter (vert, caméra)
        for bx, col, lab in ((SW * 0.27, ui.KIT['red'], 'Refuser'), (SW * 0.73, ui.KIT['green'], 'Accepter')):
            presse = (lab == 'Accepter' and tc is not None and tc - 1 <= t < tc + 4)
            r_ = Q(62) * (0.9 if presse else (1.0 + (0.05 * math.sin(t * 0.4) if lab == 'Accepter' and not accepte else 0)))
            ui.cv2_disc(scr, Q(bx), Q(800), r_, hexc(col), 1.0)
            if lab == 'Refuser':
                gfx.line_mask_draw(scr, [np.array([(Q(bx - 26), Q(806)), (Q(bx), Q(796)), (Q(bx + 26), Q(806))], np.float32)],
                                   (255, 255, 255), width=max(2.0, 12 * s), alpha=1.0, additive=False)
            else:
                ui.fill_poly(scr, ui.rrect(Q(bx - 30), Q(782), Q(bx + 10), Q(818), Q(6)), (255, 255, 255), 1.0)
                ui.fill_poly(scr, np.array([(Q(bx + 12), Q(800)), (Q(bx + 30), Q(786)), (Q(bx + 30), Q(814))], np.float32), (255, 255, 255), 1.0)
            ui.put_text(scr, lab, Q(bx), Q(890), 'montbold', int(26 * s), '#ffffff', anchor='cm')
        if accepte:
            u = (t - tc) / 10.0
            if u < 1:
                cxb, cyb = Q(SW * 0.73), Q(800)
                r_ = Q(60 + 260 * _ease(u))
                P = np.array([(cxb + math.cos(a) * r_, cyb + math.sin(a) * r_) for a in np.linspace(0, 2 * math.pi, 64)], np.float32)
                gfx.line_mask_draw(scr, [P], (255, 255, 255), width=max(1.0, 8 * s * (1 - u)), alpha=1 - u, additive=True)
    else:                                          # écran éteint : noir, reflet ; « Appel terminé » qui s'efface
        scr[:] = (6, 6, 8)
        a = min(1.0, max(0.0, (26 - t) / 10.0))
        if a > 0:
            ui.put_text(scr, 'Appel terminé', Q(SW / 2), Q(SH / 2 - 20), 'mont', int(44 * s), '#ffffff', anchor='cm', alpha=a)
            ui.put_text(scr, p.get('duree_appel', ''), Q(SW / 2), Q(SH / 2 + 40), 'monts', int(30 * s), ui.KIT['muted'], anchor='cm', alpha=a)
    if page == 'appel':
        ui.put_text(scr, '11:47', Q(34), Q(30), 'montbold', int(24 * s), '#ffffff', anchor='lm')
    sx0, sy0 = T(BORD, BORD)
    _colle(dst, scr, sx0, sy0, _masque(sw, sh, int(44 * s)), k)
    nx0, ny0 = T(PW / 2 - 60, 34); nx1, ny1 = T(PW / 2 + 60, 58)
    ui.fill_poly(dst, ui.rrect(nx0, ny0, nx1, ny1, 12 * s), (8, 8, 10), k)
    ui.fill_poly(dst, np.array([T(BORD, BORD + 60), T(BORD + 200, BORD), T(BORD + 300, BORD), T(BORD, BORD + 420)], np.float32),
                 (255, 255, 255), (0.10 if page == 'noir' else 0.04) * k)
    _gant(dst, _ell(*T(14, PH * 0.63), 24 * s, 86 * s, 24), k, s)
    # le pouce droit qui vient appuyer sur « Accepter »
    tc = p.get('clic')
    if page == 'appel' and tc is not None:
        uu = _kf([(tc - 14, 0.0), (tc - 1, 1.0), (tc + 6, 1.0), (tc + 16, 0.0)], t)
        if uu > 0.01:
            bx, by = T(BORD + SW * 0.73, BORD + 812)
            X = bx + (1 - uu) * 380 * s; Y = by + (1 - uu) * 520 * s
            _gant(dst, _ell(X + 40 * s, Y + 70 * s, 34 * s, 92 * s, -35), k * min(1.0, uu * 1.5), s)


VISIO_M = 34.0          # bord de la coque autour de l'écran (px)


def ui_visio(dst, f, p):
    """APPEL VIDÉO : la scène filmée (Luna, le Uno) est l'écran du téléphone tenu à l'horizontale, en gros plan. Coque, doigts
    gantés sur les bords, pastille « Luna » + minuterie, vignette d'Evan (son avatar), boutons ; fin = « Appel terminé »."""
    t = p['t']; m = VISIO_M
    sec = int((p.get('t0', 0) + t) / FPS)
    tremble = 2.5 * math.sin((p.get('t0', 0) + t) * 0.07)
    x0, y0, x1, y1 = m, m + tremble, W - m, H - m + tremble
    # coque : tout ce qui est hors de l'écran
    msk = np.zeros((H, W), np.uint8)
    cv2.fillPoly(msk, [np.round(ui.rrect(x0, y0, x1, y1, 58)).astype(np.int32)], 255, cv2.LINE_AA)
    hors = (255 - msk).astype(np.float32)[..., None] / 255.0
    coque = np.empty_like(dst); coque[:] = hexc('#101014')
    dst[:] = (dst.astype(np.float32) * (1 - hors) + coque.astype(np.float32) * hors).astype(np.uint8)
    gfx.line_mask_draw(dst, [np.vstack([ui.rrect(x0 - 10, y0 - 10, x1 + 10, y1 + 10, 66), ui.rrect(x0 - 10, y0 - 10, x1 + 10, y1 + 10, 66)[:1]])],
                       hexc('#22408f'), width=8, alpha=1.0, additive=False)
    for yy in (0.36, 0.50, 0.64):                  # doigts de la main droite qui dépassent sur le bord droit
        _gant(dst, _ell(W - 6, H * yy + tremble, 30, 38, 0), 1.0, 0.8)
    _gant(dst, _ell(10, H * 0.60 + tremble, 34, 120, 0, 24), 1.0, 0.8, '#e6e5df')
    fin = p.get('fin')
    if fin is not None and t >= fin:               # l'appel se termine : l'écran passe au noir, « Appel terminé »
        a = min(1.0, (t - fin + 1) / 4.0)
        sub = dst[int(y0):int(y1), int(x0):int(x1)]
        sub[:] = (sub.astype(np.float32) * (1 - a) + 8 * a).astype(np.uint8)
        b = min(1.0, (t - fin) / 6.0)
        ui.put_text(dst, 'Appel terminé', W / 2, H / 2 - 20 + tremble, 'mont', 64, '#ffffff', anchor='cm', alpha=b)
        ui.put_text(dst, p.get('duree_appel', ''), W / 2, H / 2 + 50 + tremble, 'monts', 40, ui.KIT['muted'], anchor='cm', alpha=b)
        return
    # pastille : avatar + nom + minuterie
    ui.fill_poly(dst, ui.rrect(x0 + 26, y0 + 24, x0 + 420, y0 + 104, 40), (20, 20, 24), 0.62)
    gfx.over_pm(dst, ui.avatar_pm('luna', 60, '#2b2d31'), int(x0 + 36), int(y0 + 34), 1.0)
    parle = p.get('parle')
    if parle == 'luna':
        P = np.array([(x0 + 66 + math.cos(a) * 33, y0 + 64 + math.sin(a) * 33) for a in np.linspace(0, 2 * math.pi, 48)], np.float32)
        gfx.line_mask_draw(dst, [P], hexc('#23a55a'), width=4, alpha=1.0, additive=False)
    ui.put_text(dst, 'Luna', x0 + 112, y0 + 52, 'mont', 34, '#ffffff', anchor='lm')
    ui.put_text(dst, '%02d:%02d' % (sec // 60, sec % 60), x0 + 112, y0 + 84, 'monts', 26, ui.KIT['muted'], anchor='lm')
    ui.cv2_disc(dst, x0 + 250, y0 + 84, 7, hexc('#f23f43'), 0.6 + 0.4 * math.sin(t * 0.2))
    ui.put_text(dst, 'EN DIRECT', x0 + 264, y0 + 84, 'montbold', 22, '#ffffff', anchor='lm')
    # vignette d'Evan (caméra coupée : son avatar)
    vx0, vy0, vx1, vy1 = x1 - 290, y0 + 24, x1 - 26, y0 + 184
    ui.fill_poly(dst, ui.rrect(vx0 + 6, vy0 + 8, vx1 + 6, vy1 + 8, 22), (0, 0, 0), 0.4, blur=6)
    ui.fill_poly(dst, ui.rrect(vx0, vy0, vx1, vy1, 22), hexc('#232428'), 1.0)
    gfx.over_pm(dst, ui.avatar_pm('evan', 100, '#232428'), int((vx0 + vx1) / 2 - 50), int(vy0 + 18), 1.0)
    ui.put_text(dst, 'Evan', vx0 + 16, vy1 - 18, 'montbold', 24, '#ffffff', anchor='lm')
    if parle == 'evan':
        gfx.line_mask_draw(dst, [np.vstack([ui.rrect(vx0, vy0, vx1, vy1, 22), ui.rrect(vx0, vy0, vx1, vy1, 22)[:1]])],
                           hexc('#23a55a'), width=5, alpha=1.0, additive=False)
    # boutons (micro, caméra, raccrocher) en haut au centre
    bxs = (W / 2 - 110, W / 2, W / 2 + 110)
    for k_, bx in enumerate(bxs):
        col = '#f23f43' if k_ == 2 else '#2b2d31'
        ui.cv2_disc(dst, bx, y0 + 64, 38, hexc(col), 0.85)
    gfx.line_mask_draw(dst, [np.array([(bxs[2] - 18, y0 + 70), (bxs[2], y0 + 62), (bxs[2] + 18, y0 + 70)], np.float32)], (255, 255, 255),
                       width=8, alpha=1.0, additive=False)
    ui.fill_poly(dst, ui.rrect(bxs[0] - 8, y0 + 44, bxs[0] + 8, y0 + 76, 8), (255, 255, 255), 1.0)
    gfx.line_mask_draw(dst, [np.array([(bxs[0] - 15, y0 + 70), (bxs[0] - 13, y0 + 82), (bxs[0] + 13, y0 + 82), (bxs[0] + 15, y0 + 70)], np.float32)],
                       (255, 255, 255), width=4, alpha=1.0, additive=False)
    ui.fill_poly(dst, ui.rrect(bxs[1] - 20, y0 + 50, bxs[1] + 6, y0 + 78, 5), (255, 255, 255), 1.0)
    ui.fill_poly(dst, np.array([(bxs[1] + 8, y0 + 64), (bxs[1] + 22, y0 + 52), (bxs[1] + 22, y0 + 76)], np.float32), (255, 255, 255), 1.0)


def ui_uno(dst, f, p):
    """INSERT #24 : la main gantée d'Ink pose un +4 sur la pile, sur la table de la salle de réunion"""
    t = p['t']; dur = p.get('dur') or 60
    zoom = 1.0 + 0.05 * (t / max(1.0, dur))
    # table en bois (dégradé + veines)
    g0, g1 = np.array(hexc('#8a5a34'), np.float32), np.array(hexc('#4e2f1a'), np.float32)
    u = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    dst[:] = (g0 * (1 - u) + g1 * u).astype(np.uint8)
    rr = np.random.RandomState(7)
    for i in range(26):
        y = rr.uniform(0, H); a = rr.uniform(0.04, 0.12)
        pts = np.array([(x, y + 14 * math.sin(x * 0.004 + i)) for x in np.linspace(-20, W + 20, 40)], np.float32)
        gfx.line_mask_draw(dst, [pts], hexc('#2e1a0c'), width=rr.uniform(2, 6), alpha=a, additive=False)
    # lumière de la pièce (halo doux)
    ui.fill_poly(dst, np.array(_ell(W * 0.55, H * 0.40, W * 0.55, H * 0.5, 0, 40), np.float32), (200, 225, 255), 0.10, blur=60)
    cw = 250 * zoom
    cx, cy = W * 0.5, H * 0.56
    for k, (cc, a, dx, dy) in enumerate((('b', -18, -30, 10), ('v', 11, 25, -6), ('j', -5, -8, 4))):
        ui.fill_poly(dst, np.array(_ell(cx + dx * zoom + 10, cy + dy * zoom + 14, cw * 0.55, cw * 0.8, a, 20), np.float32), (0, 0, 0), 0.18, blur=10)
        _carte_uno(dst, cx + dx * zoom, cy + dy * zoom, cw, a, cc, {'b': '2', 'v': '5', 'j': '9'}[cc])
    _carte_uno(dst, cx + 8 * zoom, cy - 6 * zoom, cw, 4, 'r', '7')
    # le +4 arrive d'en haut à droite dans la main d'Ink et claque sur la pile
    tl = p.get('pose', 16)
    v = _ease(t / float(tl))
    px = cx + 30 * zoom + (1 - v) * 760; py = cy - 18 * zoom - (1 - v) * 520
    ang = 16 + (1 - v) * 40
    if t >= tl:
        bump = math.exp(-(t - tl) / 3.0) * math.sin((t - tl) * 1.6) * 6
        px += bump
    ui.fill_poly(dst, np.array(_ell(px + 14, py + 20, cw * 0.55, cw * 0.8, ang, 20), np.float32), (0, 0, 0), 0.25 * v, blur=12)
    _carte_uno(dst, px, py, cw, ang, 'n', '+4')
    # la main gantée (gant blanc à cercle cyan) qui tient la carte puis repart
    hv = _kf([(0, 1.0), (tl + 3, 1.0), (tl + 11, 0.0)], t)
    if hv > 0.01:
        hx = px + cw * 0.30 + (1 - hv) * 900; hy = py - cw * 0.55 - (1 - hv) * 640
        bras = np.array([(hx + 60, hy - 70), (hx + 120, hy + 10), (hx + 1100, hy - 640), (hx + 980, hy - 760)], np.float32)
        ui.fill_poly(dst, bras, hexc('#d8dde6'), 1.0)
        gfx.line_mask_draw(dst, [bras[[1, 2]], bras[[3, 0]]], (16, 16, 20), width=8, alpha=1.0, additive=False)
        _gant(dst, [(hx + 70, hy - 110), (hx + 170, hy - 20), (hx + 120, hy + 40), (hx + 20, hy - 50)], 1.0, 1.0)   # manchette
        for kk in range(4):                                                    # doigts posés sur le coin de la carte
            _gant(dst, _ell(hx - 40 + kk * 22, hy + 30 + kk * 22, 70, 24, 40, 20), 1.0, 0.9)
        _gant(dst, _ell(hx + 30, hy + 20, 90, 70, 40, 30), 1.0, 1.0)            # paume
        ui.cv2_disc(dst, hx + 34, hy + 18, 24, hexc('#3ad8f0'), 0.9)
    if t >= tl:                                    # petit choc : traits autour de la pile
        a = max(0.0, 1 - (t - tl) / 8.0)
        for k in range(8):
            th = k * math.pi / 4 + 0.3
            r0, r1 = cw * 1.0, cw * (1.25 + 0.3 * (1 - a))
            gfx.line_mask_draw(dst, [np.array([(cx + math.cos(th) * r0, cy + math.sin(th) * r0 * 0.8),
                                                (cx + math.cos(th) * r1, cy + math.sin(th) * r1 * 0.8)], np.float32)],
                               (255, 255, 255), width=6, alpha=a, additive=False)
    al = min(1.0, (t + 1) / 3.0) * min(1.0, (dur - t) / 3.0)
    if al < 1: dst[:] = (dst.astype(np.float32) * al).astype(np.uint8)


def ui_nom(dst, f, p):
    """nom du perso dans une vignette du générique : en bas à gauche, glisse, soulignement de sa couleur"""
    t = p['t']; dur = p.get('dur') or 60
    a = min(1.0, (t + 1) / 6.0) * min(1.0, max(0.0, (dur - t) / 5.0))
    k = _ease((t + 1) / 9.0)
    x = 96 - (1 - k) * 160; y = H - 150
    txt = p['texte']
    sz = ui.fit_size(txt, 'anton', 104, W * 0.62)
    ui.put_text(dst, txt, x, y, 'anton', sz, '#ffffff', 7, '#101018', anchor='lm', alpha=a, shadow=('#000000', 6, 6, 0.5))
    cols = p.get('couleurs', ['#ffffff'])
    lw = (W * 0.62) * _ease((t - 2) / 12.0)
    n = len(cols)
    for i, c in enumerate(cols):
        ui.fill_poly(dst, np.array([(x + lw * i / n, y + 62), (x + lw * (i + 1) / n, y + 62), (x + lw * (i + 1) / n, y + 72),
                                    (x + lw * i / n, y + 72)], np.float32), hexc(c), a)


def ui_titre(dst, f, p):
    """CARTON TITRE #34 : « FPE : LE DERNIER FONDATEUR » (texte du script) + « Le Grand Raid II », sur le plan de groupe"""
    t = p['t']; dur = p.get('dur') or 300
    a = min(1.0, (t + 1) / 4.0) * min(1.0, max(0.0, (dur - t) / 24.0))
    # voile sombre en haut (lisibilité)
    hh = int(H * 0.52)
    u = np.linspace(1, 0, hh, dtype=np.float32)[:, None, None] ** 1.3
    sub = dst[:hh].astype(np.float32)
    dst[:hh] = (sub * (1 - 0.62 * a * u) + np.array(hexc('#0a0a18'), np.float32) * 0.62 * a * u).astype(np.uint8)
    txt = p['texte']
    sz = ui.fit_size(txt, 'anton', 168, W * 0.86)
    sc = 1.0 + 0.5 * (1 - _ease((t + 1) / 9.0))
    y = H * 0.25
    ui.put_text(dst, txt, W / 2, y, 'anton', sz, '#ffd86a', 9, '#1a0e00', anchor='cm', alpha=a, scale=sc, shadow=('#000000', 10, 10, 0.6))
    # reflet qui balaie le titre
    sw = (t - 8) / 26.0
    if 0 < sw < 1:
        X = W * (0.04 + 0.92 * sw)
        ui.fill_poly(dst, np.array([(X - 40, y - 110), (X + 30, y - 110), (X - 10, y + 110), (X - 80, y + 110)], np.float32),
                     (255, 255, 255), 0.35 * a, blur=10, additive=True)
    lw = W * 0.30 * _ease((t - 6) / 14.0)
    ui.fill_poly(dst, np.array([(W / 2 - lw, y + 102), (W / 2 + lw, y + 102), (W / 2 + lw, y + 108), (W / 2 - lw, y + 108)], np.float32),
                 hexc('#ffd86a'), a)
    b = min(1.0, max(0.0, (t - 12) / 12.0)) * a
    ui.put_text(dst, p['sous_titre'], W / 2, y + 170, 'mont', 70, '#ffffff', 6, '#101018', anchor='cm', alpha=b, spacing=6)
    if t < 6:                                      # éclair blanc à l'arrivée
        fl = (1 - t / 6.0) * 0.55
        dst[:] = np.clip(dst.astype(np.float32) + 255 * fl, 0, 255).astype(np.uint8)


ui.UI.update({'s01_tel': ui_tel, 's01_visio': ui_visio, 's01_uno': ui_uno, 's01_nom': ui_nom, 's01_titre': ui_titre})


# ================================================================================================ musique composée
def _decode(rel):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(paths.ROOT, rel), '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)


def musique_s01(D):
    """une seule piste : i_miss_you (livre) -> chillin (réveil ; coupée net aux criquets, reprise après) -> générique
    (intro + pont + fin, attaque calée sur le début du générique)"""
    m = D.marks; N = D.N
    fl, fc, fq0, fq1, fg = m['livre_fin'], m['reveil'], m['criquets'], m['criquets_fin'], m['generique']
    nom = 's01_musique_%d_%d_%d_%d_%d_%d.wav' % (fl, fc, fq0, fq1, fg, N)
    p = os.path.join(paths.ROOT, 'out', 'film2', nom)
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's01_musique_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 's01_musique_*_48k.wav')):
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
        A = _decode(MUS_LIVRE)
        pose(A, 0.0, 0.0, fl / 30.0 + 2.5, -4.0, 2.5, 2.5)
        B = _decode(MUS_REVEIL)
        b0 = 1.0                                                     # le morceau commence après 1 s de silence
        d1 = (fq0 - fc) / 30.0
        pose(B, b0, fc / 30.0, d1 + 0.08, -6.0, 0.6, 0.08)          # coupée net aux criquets
        d2 = (fg - fq1) / 30.0 - 0.6
        pose(B, b0 + d1, fq1 / 30.0, d2 + 0.5, -6.0, 0.25, 0.9)     # reprise, puis s'efface juste avant le générique
        G = np.concatenate([_decode(MUS_GEN[0]), _decode(MUS_GEN[1]), _decode(MUS_GEN[2])])
        pose(G, 0.0, fg / 30.0 - GEN_ATTAQUE, len(G) / SR, 0.0, 0.0, 1.2)
        import soundfile as sf
        sf.write(p, out, SR, subtype='FLOAT')
    kit.musique(D, p, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=1.0, cles=[], credit=CREDIT)


# ================================================================================================ la scène
def build(duree=170.0):
    D, S = kit.scene(duree, vue='r2:livre:ferme', lumiere='sombre')
    F = film2.Film(D, 1)
    E = F.acteur('Evan', x=CH['couche']['x'], face=-1, pose='allonge')
    L = F.acteur('Luna', x=-70.0, face=1, pose='tete_face_blasee')
    I = F.acteur('Ink', x=-8.0, face=1, d=130.0, pose='reflexion')
    A = F.acteur('Ashura', x=52.0, face=-1, d=130.0, pose='neutre')
    R = F.acteur('Erzo', x=1100.0, face=1, pose='neutre_garde_profil')
    Hn = F.acteur('Hanane', x=0.0, face=1, pose='neutre_poings_sur_hanches')
    T = F.acteur('Sasaki', x=0.0, face=1, pose='neutre_profil')
    Dk = F.acteur('Darky', x=0.0, face=1, pose='neutre')
    Cn = F.acteur('Chann', x=0.0, face=-1, pose='neutre')
    It = F.acteur('Itsu', x=0.0, face=-1, pose='neutre')
    TOUS = (E, L, I, A, R, Hn, T, Dk, Cn, It)
    for a in TOUS: a.visible = False
    st = dict(visio=None, amb=[], cartes=None, zzz=None)

    # ---------------------------------------------------------------------------------------- outils
    def seuls(*acts):
        for a in TOUS: a.visible = a in acts

    def coupe(label, cx, cy, z, hc, plan='large', roll=0.0):
        """coupe franche, caméra libre (pour les plans hors des cadrages du kit)"""
        D.cam.free(); D.cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=False)
        D.kit['plan'] = plan
        if plan not in ('gros', 'champ'): D.kit['cadre'] = None
        D.kit['tl']['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=plan, label=label, z=round(z, 2)))

    def ui_dessous(kind, dur, **p):
        """élément d'interface dessiné SOUS les sous-titres (en tête de liste)"""
        e = D.ui(kind, dur, **p)
        D.uis.remove(e); D.uis.insert(0, e)
        return e

    def stop_visio():
        e = st['visio']
        if e is not None and e['t0'] + (e['dur'] or 0) > D.f: e['dur'] = max(0, D.f - e['t0'])
        st['visio'] = None

    def amb(nom, vol, dur):
        st['amb'].append(kit.sfx(D, nom, vol, dur=dur, fi=0.8, fo=0.8))

    def gros(a, taille=0.8, duree=None, pousse=1.03, cote='auto', tete=0.11, label=None):
        """gros plan cadré sur l'image AFFICHÉE (assis, portrait r103…) : taille = part de la hauteur d'image"""
        kit._annule_triche(D)
        h = kit.hauteur_debout(a)
        top = kit.bbox(a)[3]; hp = max(6.0, top - kit.bbox(a)[2])
        z = taille * H / hp
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - top) * z / H, hc=a.y + 0.8 * hp, cote=cote, duree=duree, pousse=pousse,
                             label=label)

    def portrait(nom, taille=0.95, duree=None, pousse=1.035, label=None):
        E.face = 1; E.pose(nom)
        return gros(E, taille=taille, duree=duree, pousse=pousse, tete=0.05, cote=0.24, label=label)

    COTE_E = dict(x=W * 0.68, size=104, maxw=1000)          # sous-titre d'Evan en gros plan : dans l'air devant son regard

    def chambre(etat='en_main'):
        decor2.pose(D, 'chambre', lumiere='matin', etat=etat)

    def visio(cadre='luna', duree=200, parle='luna', fin=None):
        """plan « écran du téléphone » : la salle de réunion filmée par le téléphone de Luna"""
        stop_visio()
        decor2.pose(D, 'reunion', lumiere='int_jour')
        seuls(L, I, A)
        bL = kit.bbox(L)
        hL = bL[3] - bL[2]
        yc = (bL[2] + bL[3]) / 2
        if cadre == 'luna':          # Luna plein cadre, le Uno derrière elle à droite
            z = 0.50 * H / hL
            cx = L.x + 0.19 * W / z
            cy = yc - 0.09 * H / z
            coupe('visio Luna', cx, cy, z, yc, plan='gros')
            D.kit['sx_parle'] = 0.31; D.kit['cadre'] = L
        elif cadre == 'cri':         # zoom brusque sur son visage
            z = 0.80 * H / hL
            coupe('visio cri', L.x + 0.04 * W / z, yc - 0.08 * H / z, z, yc, plan='gros')
            D.kit['sx_parle'] = 0.46; D.kit['cadre'] = L
        else:                        # la table : Ink et Ashura (Luna floue au bord gauche)
            z = 15.0
            coupe('visio table', (I.x + A.x) / 2 + 4, 22.0, z, 20.0, plan='gros')
            D.kit['sx_parle'] = 0.6; D.kit['cadre'] = A
        D.cam.to(duree, 'lin', zmul=1.025)
        st['visio'] = ui_dessous('s01_visio', 10 ** 5, t0=D.f - st['t_appel'], parle=parle, fin=fin,
                                 duree_appel=st.get('duree_appel', ''))
        return st['visio']

    def evan_sol(nom='assis_sol', taille=0.62, duree=120, label='Evan au sol'):
        stop_visio(); chambre('en_main'); seuls(E)
        E.warp(CH['chute_du_lit']['x'], 0.0); E.d = 0.0; E.face = 1; E.pose(nom)
        decor2.lumiere(D, E.x + 9.0, 14.0, '#a8c8ff', 0.5, 40.0, 4000)
        return gros(E, taille=taille, duree=duree, label=label)

    def evan_gp(nom, taille=0.95, duree=120, label=None):
        stop_visio(); chambre('en_main'); seuls(E)
        E.warp(CH['chute_du_lit']['x'], 0.0); E.d = 0.0
        decor2.lumiere(D, E.x + 9.0, 22.0, '#a8c8ff', 0.5, 40.0, 4000)
        if nom.startswith('portrait'): return portrait(nom, taille=taille, duree=duree, label=label)
        E.face = 1; E.pose(nom)
        return gros(E, taille=taille, duree=duree, cote=0.30, label=label)

    def plus_tard(n, fn):
        def g():
            yield n
            fn()
        return D.go(g())

    def luna_parle(anim='parle_tete_face', apres='tete_face_blasee', n=None):
        L.play(anim, fps=7, loop='loop')
        if n: plus_tard(n, lambda: L.pose(apres))

    # ---------------------------------------------------------------------------------------- #0–6 : le livre
    def livre():
        cam0 = LIVRE_CAM['plongee_fermee']
        coupe('livre fermé', cam0['cx'], cam0['cy'], cam0['z'] * 0.9, cam0['hc'])
        D.cam.to(110, 'io', z=cam0['z'])
        kit.sfx(D, 'ambiance/papier/feuilles_qui_volent_01', 0.30, dur=3.5, fi=0.4, fo=1.2)
        kit.sfx(D, 'puissance/feu/crepitement_02', 0.12, dur=48.0, fi=3.0, fo=3.0)
        kit.sfx(D, 'ambiance/interieur/piece_calme_appartement_02', 0.25, dur=48.0, fi=3.0, fo=3.0)
        D.mark('livre_debut')
        yield 24
        kit.sfx(D, 'ambiance/papier/page_tournee_02', 0.30, f=D.f + 14)
        yield 50
        # #1 : le livre s'ouvre, les illustrations se peignent, l'encre s'écrit
        LV.ouvre(D, duree=44)
        kit.sfx(D, 'ambiance/papier/livre_ouvert_01', 0.6)
        c = LIVRE_CAM['plongee']
        D.cam.to(70, 'io', cx=c['cx'], cy=c['cy'], z=c['z'], hc_base=c['hc'])
        yield 46
        LV.aquarelle(D, 'ecole', page='g', duree=66, cadre=True, graine=2)
        LV.portrait(D, 'evan', x=-170, d=6, hauteur=40, debut=50, duree=30)
        LV.portrait(D, 'ink', x=-130, d=10, hauteur=40, debut=60, duree=30, regarde='D')
        LV.portrait(D, 'luna', x=-90, d=8, hauteur=38, debut=70, duree=30, regarde='G')
        LV.portrait(D, 'ashura', x=-52, d=6, hauteur=38, debut=80, duree=30, regarde='G')
        LV.aquarelle(D, 'calme', page='d', debut=24, duree=60, rect=(26.0, 58.0, 214.0, 128.0), cadre=True, graine=3)
        LV.encre(D, 'Le serveur FPE', page='d', debut=70, taille=11, align='centre', rect=(26.0, 8.0, 214.0, 50.0))
        yield 16
        c = LIVRE_CAM['page_g']
        D.cam.to(150, 'io', cx=c['cx'], cy=c['cy'], z=c['z'] * 0.92, hc_base=c['hc'])
        D.kit['plan'] = 'large'
        yield from F.L(2, pos='bas', maxw=1500)
        c = LIVRE_CAM['page_d']
        D.cam.to(90, 'io', cx=c['cx'], cy=c['cy'], z=c['z'] * 0.92, hc_base=c['hc'])
        LV.encre(D, 'Le Grand Raid', page='d', debut=6, taille=7, align='centre', rect=(26.0, -16.0, 214.0, 12.0))
        yield 44
        # #3 : une page se tourne : Evan et les membres face à Metallix
        c = LIVRE_CAM['plongee']
        D.cam.to(40, 'io', cx=c['cx'], cy=c['cy'], z=c['z'], hc_base=c['hc'])
        LV.tourne(D, duree=34)
        kit.sfx(D, 'ambiance/papier/page_tournee_04', 0.55)
        yield 36
        LV.aquarelle(D, 'combat', page='double', duree=64, graine=5, cadre=True)
        for k, (cle, x, d) in enumerate((('evan', -150, 10), ('erzo', -186, 26), ('ink', -118, 30), ('ashura', -88, 18),
                                          ('luna', -200, 4), ('hanane', -60, 34))):
            LV.portrait(D, cle, x=x, d=d, hauteur=40, debut=34 + 8 * k, duree=30, regarde='D')
        LV.portrait(D, 'metallix', x=150, d=22, hauteur=48, debut=70, duree=34, regarde='G')
        yield 34
        D.cam.to(200, 'io', cx=-60.0, cy=c['cy'] + 6, z=c['z'] * 1.45, hc_base=c['hc'] - 10)
        yield from F.L(4, pos='bas', maxw=1500)
        D.cam.to(80, 'io', cx=110.0, z=c['z'] * 1.35)
        yield 26
        # #5 : le livre se referme
        cf = LIVRE_CAM['plongee_fermee']
        LV.ferme(D, duree=44)
        kit.sfx(D, 'ambiance/papier/livre_ferme_01', 0.6, f=D.f + 40)
        D.cam.to(70, 'io', cx=cf['cx'], cy=cf['cy'], z=cf['z'], hc_base=cf['hc'])
        yield 52
        D.cam.to(200, 'lin', z=cf['z'] * 1.12)
        yield from F.L(6, pos='bas')
        yield 24
        D.mark('livre_fin')
        yield 20                      # fondu au noir (voir après D.run)

    # ---------------------------------------------------------------------------------------- #7–9 : réveil
    def reveil():
        D.mark('chambre')
        chambre('normal'); seuls(E)
        E.warp(CH['couche']['x'], CH['couche']['y']); E.d = CH['couche']['d']; E.face = -1; E.pose('allonge')
        E.shadow = False
        c = CH['cameras']['lit_large']
        coupe('chambre, Evan dort', c['cx'] + 10, c['cy'] - 14, 6.2, c['hc'])
        D.cam.to(150, 'lin', zmul=1.03)
        amb('ambiance/matin/oiseaux_reveil_01', 0.30, 80.0)
        amb('ambiance/interieur/piece_calme_appartement_01', 0.30, 80.0)
        st['zzz'] = D.fx('s01_zzz', 150, 'over', x=E.x - 14.0, y=E.y + 12.0, d=E.d)
        st['zzz']['keep'] = True
        yield 116
        # la sonnerie
        chambre('sonne')
        for k in range(4):
            kit.sfx(D, 'tech/notifications/jingle_metallophone_01', 0.55, f=D.f + k * 80, dur=2.7, fo=0.2)
        D.stop_fx(st['zzz'], 4)
        yield 26
        # il saute du lit (gag : plan fixe large)
        coupe('chute du lit', c['cx'] + 14, c['cy'] - 18, 6.6, c['hc'])
        E.play('tombe_affole', fps=16, loop='once')
        kit.sfx(D, 'voix/generique/surprise_homme_02', 0.6)
        D.go(D.move(E, x=CH['chute_du_lit']['x'], y=0.0, dur=13, e='in', arc=12.0))
        D.go(D.tween(E, 'd', CH['chute_du_lit']['d'], 13))
        yield 13
        E.shadow = True
        E.pose('chute_comique_renverse', 0)
        kit.sfx(D, 'combat/chutes/chute_corps_sol_02', 0.85)
        D.cam.shake(5, 8)
        D.fx('r_poussiere', 30, 'over', x=E.x, y=1.0, n=10, taille=6.0, couleur='beton', alpha=0.5)
        decor2.choc(D, E.x, 0.0, force=0.15)
        yield 12
        E.pose('a_terre_dos')
        yield 34
        yield from F.L(8, pos='haut')
        yield 6
        # #9 : il regarde son téléphone : appel vidéo de Luna, il répond
        chambre('en_main')
        E.warp(CH['chute_du_lit']['x'], 0.0); E.face = 1; E.pose('assis_sol')
        decor2.lumiere(D, E.x + 9.0, 14.0, '#a8c8ff', 0.5, 40.0, 4000)
        gros(E, taille=0.6, duree=140, label='Evan regarde son téléphone')
        D.mark('reveil')
        n = 112
        ui_dessous('s01_tel', n, page='appel', clic=76, voile=0.55)
        plus_tard(76, lambda: kit.sfx(D, 'tech/clavier/bouton_interface_03', 0.55))
        yield n
        st['t_appel'] = D.f

    # ---------------------------------------------------------------------------------------- #10–29 : l'appel vidéo
    def appel():
        amb_salle = kit.sfx(D, 'ambiance/interieur/bourdonnement_piece_01', 0.12, dur=95.0, fi=0.5, fo=1.0)
        cartes = D.fx('s01_cartes', 10 ** 5, 'over', d=172.0, pile=(22.0, 25.0), dessus='r', w=3.4,
                      mains=[(I.x + 9.0, 15.0, 20, 4), (A.x - 9.0, 15.0, -20, 5)])
        cartes['keep'] = True; st['cartes'] = cartes
        L.shadow = False; L.persp = True            # le visage tout près de l'objectif du téléphone : échelle voulue
        L.sx = L.sy = 3.0
        b0 = kit.bbox(L); L.y += 22.0 - (b0[2] + b0[3]) / 2           # visage à hauteur des têtes d'Ink et d'Ashura
        I.pose('reflexion'); A.pose('main_au_menton')
        # #10
        evan_gp('portrait_neutre_sourire', duree=110, label='Evan répond')
        yield 6
        yield from F.L(10, **COTE_E)
        # #11 : Luna soupire
        L.face = 1; L.pose('tete_face_blasee')
        visio('luna', duree=120, parle=None)
        yield 16
        kit.sfx(D, 'voix/generique/soupir_femme_01', 0.7)
        yield 44
        # #12
        st['visio']['p']['parle'] = 'luna'
        luna_parle(n=F.duree(12) - 10)
        yield from F.L(12)
        # #13
        evan_gp('portrait_explique', duree=150)
        yield 4
        b = F.duree(13)
        plus_tard(b // 2 + 10, lambda: E.pose('portrait_yeux_fermes'))
        yield from F.L(13, **COTE_E)
        # #14
        L.pose('tete_face_blasee_traits')
        visio('luna', duree=110)
        yield 6
        luna_parle(n=F.duree(14) - 10, apres='tete_face_blasee_traits')
        yield from F.L(14)
        # #15–16 : « Hum... » puis les criquets (silence comique)
        evan_gp('reflexion', taille=0.85, duree=150)
        yield 6
        yield from F.L(15, **COTE_E)
        D.mark('criquets')
        kit.sfx(D, 'ambiance/nuit/grillon_seul_01', 0.55, dur=3.3, fi=0.1, fo=0.4)
        yield 52
        L.pose('tete_face_yeux_en_points')
        visio('luna', duree=60, parle=None)
        yield 40
        evan_gp('gene', taille=0.85, duree=100)
        yield 8
        D.mark('criquets_fin')
        # #17
        yield from F.L(17, **COTE_E)
        # #18 : Luna commence à perdre patience
        L.pose('tete_face_colere')
        visio('luna', duree=40, parle=None)
        kit.sfx(D, 'voix/generique/grognement_agace_femme_01', 0.6, f=D.f + 10)
        yield 34
        # #19 : le cri (zoom brusque)
        luna_parle('crie_tete_face', apres='tete_face_colere', n=F.duree(19) - 14)
        visio('cri', duree=60)
        D.cam.shake(9, 14)
        yield from F.L(19, pos='cri')
        evan_gp('nerveux', taille=0.8, duree=40)
        kit.sfx(D, 'voix/generique/halete_homme_01', 0.45)
        yield 30
        # #20 : derrière elle, Ink et Ashura au Uno ; Ashura regarde vers le téléphone
        L.pose('tete_face_colere')
        I.pose('reflexion'); A.pose('main_au_menton')
        visio('table', duree=170, parle=None)
        kit.sfx(D, 'ambiance/papier/page_tournee_05', 0.35, f=D.f + 20, dur=0.6)
        yield 40
        A.face = -1; A.pose('face_camera')
        yield 24
        # #21
        yield from F.L(21)
        # #22 : Luna se retourne vers Ashura
        L.face = 1; L.pose('tete_profil_colere')
        visio('luna', duree=150)
        yield 6
        yield from F.L(22)
        # #23
        L.pose('tete_profil_colere')
        A.pose('regard_baisse')
        visio('table', duree=80, parle=None)
        yield 6
        yield from F.L(23)
        # #24 : Ink pose un +4 devant Ashura (insert)
        stop_visio()
        n = 62
        ui_dessous('s01_uno', n, pose=16)
        D.kit['tl']['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan='insert', label='insert +4', z=0.0))
        kit.sfx(D, 'combat/whoosh/whoosh_tres_court_03', 0.4, f=D.f + 8)
        kit.sfx(D, 'ambiance/papier/livre_pose_01', 0.55, f=D.f + 16, dur=0.8, fo=0.3)
        yield n
        cartes['p'] = dict(cartes['p'], dessus='n')
        # #25
        A.face = -1; A.pose('poings_serres'); I.pose('regard_camera')
        visio('table', duree=110, parle=None)
        yield 10
        yield from F.L(25)
        # #26
        evan_gp('r7_33', taille=0.85, duree=130)
        yield 4
        yield from F.L(26, **COTE_E)
        # #27
        L.pose('tete_face_colere'); A.pose('neutre')
        visio('luna', duree=200)
        yield 4
        luna_parle('crie_tete_face', apres='tete_face_colere', n=F.duree(27) - 10)
        yield from F.L(27)
        # #28 : fin de l'appel
        sec = int((D.f - st['t_appel']) / FPS)
        st['duree_appel'] = '%02d:%02d' % (sec // 60, sec % 60)
        st['visio']['p']['fin'] = D.f - st['visio']['t0'] + 2
        st['visio']['p']['duree_appel'] = st['duree_appel']
        kit.sfx(D, 'tech/notifications/kalimba_deux_notes_01', 0.5, f=D.f + 2)
        yield 32
        stop_visio()
        D.stop_fx(cartes, 0); cartes['keep'] = False
        amb_salle['dur'] = max(0.5, (D.f - amb_salle['f']) / FPS)
        evan_sol('assis_sol', taille=0.6, duree=120, label='écran noir du téléphone')
        n = 64
        ui_dessous('s01_tel', n, page='noir', duree_appel=st['duree_appel'], voile=0.55)
        yield n - 4
        kit.sfx(D, 'voix/generique/soupir_homme_02', 0.5, dur=2.2, fo=0.6)
        evan_gp('r9_10', taille=0.8, duree=90, label='il lève la tête')
        yield 44
        # #29
        evan_gp('portrait_yeux_fermes', duree=120)
        yield 4
        yield from F.L(29, **COTE_E)
        yield 6

    # ---------------------------------------------------------------------------------------- #30–32 : salle de bain, sprint, fenêtre
    def maison():
        chambre('en_main'); seuls(E)
        E.warp(CH['chute_du_lit']['x'] + 10, 0.0); E.face = 1; E.pose('neutre_profil')
        kit.plan_large(D, -380.0, z=4.0, duree=70, pousse=1.02, label='il se lève')
        yield 10
        E.play('marche', fps=10, loop='loop')
        kit.sfx(D, 'ambiance/pas/pas_chaussures_parquet_01', 0.35, dur=2.0, fo=0.3)
        D.go(D.move(E, x=-250.0, dur=60, e='lin'))
        yield 50
        # #30 : la salle de bain, le miroir
        c = CH['cameras']['miroir']
        E.warp(-150.0, 0.0); E.face = 1; E.play('marche', fps=10, loop='loop')
        coupe('salle de bain', c['cx'], c['cy'], c['z'], c['hc'])
        D.cam.to(110, 'lin', zmul=1.04)
        kit.sfx(D, 'ambiance/pas/pas_chaussons_carrelage_01', 0.35, dur=1.6, fo=0.3)
        D.go(D.move(E, x=-88.0, dur=40, e='out'))
        yield 40
        E.pose('de_dos')
        yield 40
        E.face = 1; E.pose('neutre_profil')
        yield 12
        E.pose('regarde_par_dessus_epaule')
        yield 8
        E.face = 1; E.pose('neutre_profil')
        yield 10
        # gros plan de l'horloge
        ch = CH['cameras']['horloge_gros_plan']
        coupe('horloge 11 h 50', ch['cx'], ch['cy'], ch['z'] * 0.85, ch['hc'], plan='insert')
        D.cam.to(44, 'in', z=ch['z'] * 1.1)
        kit.sfx(D, 'ambiance/interieur/horloge_tic_tac_01', 0.6, dur=1.6, fo=0.2)
        yield 44
        # #31 : « ATTENDS, QUOI ?! » (zoom brusque)
        E.face = 1; E.pose('choque_face')
        gros(E, taille=0.75, duree=10, pousse=1.12, cote=0.5, label='ATTENDS, QUOI')
        D.cam.shake(10, 14)
        yield from F.L(31, pos='cri')
        # #32 : il traverse la maison à toute vitesse (travelling latéral)
        E.warp(-60.0, 0.0); E.face = 1; E.play('sprint', fps=18, loop='loop')
        coupe('sprint', -10.0, 50.0, 4.0, 44.0)
        D.cam.follow(E, z=4.0, offx=26.0, snap=True)
        kit.sfx(D, 'combat/whoosh/dash_rapide_01', 0.6)
        kit.sfx(D, 'combat/pas/course_02', 0.5, dur=2.0, fo=0.3)
        D.go(D.move(E, x=600.0, dur=44, e='in'))
        yield 44
        E.pose('derape', 2)
        kit.sfx(D, 'combat/chutes/glissade_legere_01', 0.5)
        D.go(D.move(E, x=622.0, dur=6, e='out'))
        yield 6
        E.pose('accroupi')                              # il enfile ses chaussures
        kit.sfx(D, 'combat/whoosh/whoosh_vetement_02', 0.55)
        kit.sfx(D, 'combat/whoosh/whoosh_vetement_04', 0.45, f=D.f + 6)
        yield 14
        E.play('sprint', fps=18, loop='loop')
        D.go(D.move(E, x=716.0, dur=9, e='in'))
        yield 9
        # la porte est juste là… il saute par la fenêtre
        D.cam.free()
        ce = CH['cameras']['entree']
        D.cam.to(16, 'out', cx=ce['cx'] + 10, cy=ce['cy'], z=ce['z'])
        fe = CH['fenetre_entree']
        E.play('saute', fps=16, loop='once')
        kit.sfx(D, 'combat/whoosh/whoosh_moyen_03', 0.55)
        D.go(D.move(E, x=fe['centre'], y=fe['y'][0] + 8.0, dur=14, e='out', arc=10.0))
        D.go(D.tween(E, 'd', fe['d'] - 2.0, 14))
        yield 14
        E.visible = False
        decor2.degat(D, fe['centre'], 'vitre', y=(fe['y'][0] + fe['y'][1]) / 2)
        kit.sfx(D, 'puissance/verre/vitre_brisee_01', 0.7)
        kit.sfx(D, 'puissance/verre/eclats_retombent_02', 0.4, f=D.f + 14)
        D.cam.shake(4, 8)
        yield 50
        D.mark('generique_avant')

    # ---------------------------------------------------------------------------------------- #33–34 : générique
    def generique():
        for a in TOUS: a.sx = a.sy = 1.0; a.d = 0.0; a.shadow = True; a.persp = False
        D.mark('generique')
        bt = TEMPS * FPS
        t0 = D.f

        def cible(k):                       # image du k-ième temps du générique
            return t0 + int(round(k * bt))

        def vignette(nom, couleurs, k_fin):
            D.ui('s01_nom', cible(k_fin) - D.f, texte=nom, couleurs=couleurs)
            return cible(k_fin) - D.f

        def col(cle): return ui.SUB.get(cle, ('', '#ffffff'))[1]
        # 1. Evan court vers l'école
        decor2.pose(D, 'cour', lumiere='jour', garde=False)
        seuls(E); E.visible = True
        E.warp(-1500.0, 0.0); E.face = 1; E.play('sprint', fps=18, loop='loop')
        coupe('générique : Evan', -1440.0, 40.0, 3.6, 30.0)
        D.cam.follow(E, z=3.6, offx=40.0, snap=True)
        D.go(D.move(E, x=-650.0, dur=cible(4) - D.f, e='lin'))
        yield vignette('EVAN', [col('evan')], 4)
        # 2. le Uno (Ink, Ashura, Luna)
        decor2.pose(D, 'reunion', lumiere='int_jour')
        seuls(I, A, L)
        I.warp(-60.0, 0.0); I.d = 150.0; I.face = 1; I.pose('reflexion')
        A.warp(60.0, 0.0); A.d = 150.0; A.face = -1; A.pose('claquement_doigts_pret')
        L.warp(0.0, 0.0); L.d = 110.0; L.face = 1; L.play('attente_impatiente', fps=5, loop='once')
        L.shadow = True
        crt = D.fx('s01_cartes', cible(8) - D.f, 'over', d=190.0, pile=(0.0, 25.0), dessus='b', w=3.4,
                   mains=[(I.x + 9.0, 15.0, 20, 4), (A.x - 9.0, 15.0, -20, 4)])
        crt['keep'] = True
        coupe('générique : Uno', 0.0, 26.0, 6.2, 22.0)
        D.cam.to(cible(8) - D.f, 'lin', zmul=1.06)
        kit.sfx(D, 'ambiance/papier/page_tournee_05', 0.25, f=D.f + 30, dur=0.6)
        plus_tard(40, lambda: A.pose('pointe_du_doigt'))
        yield vignette('INK · ASHURA · LUNA', [col('ink'), col('ashura'), col('luna')], 8)
        # 3. Chann à l'ordinateur
        seuls(Cn)
        Cn.warp(-500.0, 0.0); Cn.d = 210.0; Cn.face = -1; Cn.pose('neutre')
        coupe('générique : Chann', -520.0, 40.0, 7.0, 26.0)
        D.cam.to(cible(12) - D.f, 'lin', zmul=1.05)
        kit.sfx(D, 'tech/clavier/clavier_rapide_01', 0.35, dur=2.3, fo=0.3)
        plus_tard(36, lambda: Cn.pose('salue'))
        plus_tard(36, lambda: setattr(Cn, 'face', 1))
        yield vignette('CHANN', [col('chann')], 12)
        # 4. Darky et ses machines
        decor2.pose(D, 'usine', lumiere='int_cyan', etat='capsules')
        seuls(Dk)
        Dk.warp(-100.0, 0.0); Dk.face = 1; Dk.pose('pupitre_travaille')
        coupe('générique : Darky', -90.0, 36.0, 4.2, 30.0)
        D.cam.to(cible(16) - D.f, 'lin', zmul=1.05, cx=-70.0)
        kit.sfx(D, 'tech/servos/mecanisme_robot_02', 0.4)
        kit.sfx(D, 'tech/machines/serveur_nas_en_marche_01', 0.25, dur=2.4, fo=0.4)
        plus_tard(44, lambda: Dk.play('rire', fps=8, loop='once'))
        yield vignette('DARKY', [col('darky')], 16)
        # 5. Sasaki qui bricole
        decor2.pose(D, 'ecole_int', lumiere='int_cyan', etat='salle')
        seuls(T)
        T.warp(350.0, 0.0); T.face = 1; T.play('accroupi_main_levee', fps=8, loop='loop')
        coupe('générique : Sasaki', 368.0, 26.0, 6.0, 22.0)
        D.cam.to(cible(20) - D.f, 'lin', zmul=1.06)
        for k in range(3):
            D.fx('r_etincelles', 20, 'over', x=T.x + 12.0, y=10.0, n=14, vitesse=3.0, dir=70.0, ouverture=120.0, sol=0.0,
                 couleur='or', taille=0.8, delay=8 + k * 22)
            kit.sfx(D, 'tech/lasers/soudure_arc_01', 0.35, f=D.f + 8 + k * 22, dur=0.5, fo=0.1)
        decor2.lumiere(D, T.x + 12.0, 10.0, '#ffd890', 0.7, 40.0, cible(20) - D.f)
        yield vignette('SASAKI', [col('sasaki')], 20)
        # 6. Erzo qui s'entraîne
        decor2.pose(D, 'cour', lumiere='jour', garde=False)
        seuls(R)
        R.warp(1150.0, 0.0); R.face = 1; R.pose('neutre_garde_profil')
        coupe('générique : Erzo', 1180.0, 40.0, 5.0, 30.0)
        D.cam.to(cible(24) - D.f, 'lin', zmul=1.05)

        def coups():
            for k, nm in enumerate(('direct_gauche', 'grand_direct', 'direct_rapide_b')):
                R.play(nm, fps=16, loop='once')
                kit.sfx(D, 'combat/whoosh/whoosh_rapide_0%d' % (k + 2), 0.5, f=D.f + 4)
                D.fx('r_poussiere', 18, 'over', x=R.x, y=1.0, n=6, taille=4.0, couleur='terre', alpha=0.4, delay=4)
                decor2.choc(D, R.x + 20, 10.0, force=0.12)
                yield 22
            R.pose('neutre_garde_profil')
        D.go(coups())
        yield vignette('ERZO', [col('erzo')], 24)
        # 7. Hanane sur le toit
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='toit', garde=False)
        seuls(Hn)
        Hn.warp(-200.0, 0.0); Hn.face = 1; Hn.pose('neutre_poings_sur_hanches')
        coupe('générique : Hanane', -150.0, 40.0, 4.6, 32.0)
        D.cam.to(cible(28) - D.f, 'lin', zmul=1.05, cx=-170.0)
        kit.sfx(D, 'ambiance/vent/vent_sifflement_interieur_01', 0.2, dur=2.5, fi=0.3, fo=0.5)
        plus_tard(40, lambda: Hn.play('victoire', fps=6, loop='once'))
        yield vignette('HANANE', [col('hanane')], 28)
        # 8. Itsu, immobile
        decor2.pose(D, 'reunion', lumiere='int_jour')
        seuls(It)
        It.warp(520.0, 0.0); It.d = 120.0; It.face = -1; It.pose('neutre')
        coupe('générique : Itsu', 520.0, 36.0, 6.5, 28.0)
        D.cam.to(cible(32) - D.f, 'lin', zmul=1.07)
        yield vignette('ITSU', [col('itsu')], 32)
        # #34 : tout le monde devant l'école, le titre
        decor2.pose(D, 'cour', lumiere='dore', garde=False)
        rang = [(Hn, 'neutre_poings_sur_hanches', 1), (R, 'neutre_3_4_calme', 1), (I, 'bras_croises', 1), (L, 'neutre_bras_croises', 1),
                (None, None, 0), (A, 'bras_croises', -1), (T, 'neutre_profil', -1), (Dk, 'neutre', -1), (Cn, 'neutre', -1), (It, 'neutre', -1)]
        seuls(*[a for a, _, _ in rang if a is not None])
        for k, (a, ps, fc) in enumerate(rang):
            if a is None: continue
            a.warp(-180.0 + k * 40.0, 0.0); a.d = 20.0; a.face = fc; a.pose(ps)
        coupe('générique : titre', 0.0, 70.0, 3.3, 30.0)
        D.cam.to(330, 'lin', z=3.6, cy=64.0)
        # Evan arrive en retard et dérape à sa place
        E.visible = True; E.warp(-900.0, 0.0); E.d = 20.0; E.face = 1; E.play('sprint', fps=18, loop='loop')
        kit.sfx(D, 'combat/whoosh/dash_rapide_02', 0.5, f=D.f + 10)

        def arrive():
            yield from D.move(E, x=-34.0, dur=26, e='lin')
            E.pose('derape', 2)
            kit.sfx(D, 'combat/chutes/glissade_terre_02', 0.45)
            yield from D.move(E, x=-20.0, dur=8, e='out')
            E.pose('pouce_leve')
        D.go(arrive())
        yield int(round(0.4 * FPS))
        D.ui('s01_titre', 10 ** 5, texte=F.texte(34), sous_titre='Le Grand Raid II')
        F.joue.append(34)
        D.mark('titre')

    def main():
        yield from livre()
        yield from reveil()
        yield from appel()
        yield from maison()
        yield from generique()
        # la fin : le titre tient jusqu'à la fin du morceau (fin du générique ≈ 32,5 s après son attaque)
        fin = D.marks['generique'] + int(round(32.4 * FPS))
        if D.f < fin: yield fin - D.f
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    # ---- fondus : ouverture au noir, livre -> chambre au noir
    def fondu(a0, a1, sens):
        for i in range(max(0, a0), min(len(D.frames), a1)):
            u = (i - a0 + 0.5) / max(1, a1 - a0)
            a = (1 - u) if sens < 0 else u
            fr = D.frames[i]; fr['post'] = dict(fr['post']); fr['post']['fade'] = ('#000000', min(1.0, max(0.0, a)))
    m = D.marks
    fondu(0, 50, -1)
    if 'livre_fin' in m and 'chambre' in m:
        fondu(m['livre_fin'], m['chambre'], +1)
        fondu(m['chambre'], m['chambre'] + 30, -1)
    if all(k in m for k in ('livre_fin', 'reveil', 'criquets', 'criquets_fin', 'generique', 'fin')):
        musique_s01(D)
    D.kit['s01'] = {k: v for k, v in m.items()}
    return D


def build_juste():
    D = build(200.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s01 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 2) / 30.0)
    print('  [s01] repères (images) :', D.kit['s01'], '| durée', round(D.N / 30.0, 1), 's')
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(0, 30))
