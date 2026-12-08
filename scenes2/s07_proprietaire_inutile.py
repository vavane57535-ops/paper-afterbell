"""s07 « Le propriétaire inutile » (film 2, acte II) — battements #0 à #28. Scène de DIALOGUE.

Salle principale de l'école (décor `reunion`, soir) : Luna soigne Ashura (flamme douce dans la paume), Sasaki examine les
dégâts sur le poste de Chann, Erzo debout près de la table ; Evan assis par terre à l'écart, près de la baie vitrée.
Ink vient s'asseoir à côté de lui (deux plans rapprochés, champ / contrechamp ; gros plans d'Evan = portraits r103 de evan2) ;
#17 les autres se tournent vers lui ; Luna, Erzo ; #23 Evan se lève et sort.
Puis, de nuit, le toit de l'école (`cour`, état `toit`, lumière `nuit`) : les lumières du serveur, le téléphone (interface
« s07_tel » dessinée ici) : compteur « 101 membres » (#25), page du camp (#26–27), long doigt hésitant puis validation (#28).
Musique : 06_tristesse_perte/a_sad_goodbye.mp3, lancée quand les autres se tournent (#17) — copie précédée de silence
(kit.musique ne sait pas démarrer un morceau en cours de scène) ; avant : ambiance de la pièce seule.

  python3 -I scenes2/s07_proprietaire_inutile.py build | png [images…] | (rien) -> out/film2/s07.mp4
"""
import os, sys, math, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import cv2
from engine import kit, film2, decor2, ui, gfx, paths
from engine.gfx import W, H, hexc

NOM = 's07'
MP3 = 'assets/music/libres/06_tristesse_perte/a_sad_goodbye.mp3'
CREDIT = ("« A Sad Goodbye » by Eric Matyas www.soundimage.org — Soundimage International Public License (attribution "
          "obligatoire DANS la vidéo, carton de fin) — fichier %s, lancé à l'image %d" % (MP3, 0))
XE = 430.0                     # Evan assis par terre, près de la baie vitrée de droite
XI = 398.0                     # Ink assis à côté de lui
XR = 150.0                     # Evan sur le toit (nuit)

# ================================================================================================ le téléphone d'Evan
PW, PH = 560.0, 1000.0         # téléphone (px à zoom 1)
BORD = 22.0                    # bord de la coque
SW, SH = PW - 2 * BORD, PH - 2 * BORD


def _ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def _io(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _kf(keys, t):
    """keyframes [(t, v), …] -> valeur interpolée (douce)"""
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
    """forme de gant blanc à contour noir (main d'Evan)"""
    P = np.array(pts, np.float32)
    gfx.line_mask_draw(dst, [np.vstack([P, P[:1]])], (16, 16, 20), width=max(2.0, 8 * s), alpha=al, additive=False)
    ui.fill_poly(dst, P, hexc(col), al)


def _doigt(dst, X, Y, s, al):
    """index ganté (main droite d'Evan) dont le bout est en (X, Y), venant du bas à droite"""
    ang = -30.0
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def rot(px, py): return (X + c * px - sn * py, Y + sn * px + c * py)
    fw, fl = 50 * s, 330 * s
    finger = [rot(px, py) for (px, py) in [(-fw / 2, fw * 0.45), (-fw * 0.42, fw * 0.12), (-fw * 0.25, -fw * 0.02), (0, -fw * 0.06),
                                           (fw * 0.25, -fw * 0.02), (fw * 0.42, fw * 0.12), (fw / 2, fw * 0.45), (fw / 2, fl), (-fw / 2, fl)]]
    palm = [rot(px, py) for (px, py) in [(-fw * 0.7, fl * 0.62), (fw * 2.5, fl * 0.55), (fw * 2.9, fl * 1.5), (-fw * 0.9, fl * 1.5)]]
    _gant(dst, palm, al, s, '#e9e8e2'); _gant(dst, finger, al, s)
    for k_ in (0.42, 0.56):
        a_, b_ = rot(-fw * 0.3, fl * k_), rot(fw * 0.3, fl * k_)
        gfx.line_mask_draw(dst, [np.array([a_, b_], np.float32)], (150, 150, 160), width=max(1.0, 4 * s), alpha=al, additive=False)


def _colle(dst, img, x0, y0, mask, al):
    """colle img (BGR) en (x0, y0) avec un masque flottant 0..1, opacité al (rognée aux bords de dst)"""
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


def _icone_membres(dst, x, y, r, col, al):
    """deux silhouettes (icône « membres ») centrées en (x, y)"""
    for dx, k in ((-0.42, 0.8), (0.18, 1.0)):
        cx_ = x + dx * r
        ui.cv2_disc(dst, cx_, y - 0.32 * r * k, 0.30 * r * k, hexc(col), al)
        ui.fill_poly(dst, np.array(_ell(cx_, y + 0.45 * r * k, 0.55 * r * k, 0.42 * r * k), np.float32), hexc(col), al)


def _page_serveur(scr, s, p):
    K = ui.KIT
    def Q(v): return v * s
    # en-tête : icône du serveur + nom
    ui.fill_poly(scr, ui.rrect(Q(28), Q(84), Q(112), Q(168), Q(26)), hexc('#5865f2'), 1.0)
    ui.put_text(scr, 'FPE', Q(70), Q(126), 'mont', int(30 * s), '#ffffff', anchor='cm')
    ui.put_text(scr, 'FPE', Q(132), Q(126), 'mont', int(44 * s), '#ffffff', anchor='lm')
    gfx.line_mask_draw(scr, [np.array([(Q(20), Q(196)), (Q(SW - 20), Q(196))], np.float32)], (60, 60, 64), width=max(1.0, 2 * s),
                       alpha=1.0, additive=False)
    # le compteur de membres (#25, mot pour mot)
    ui.fill_poly(scr, ui.rrect(Q(22), Q(222), Q(SW - 22), Q(420), Q(22)), hexc(K['card']), 1.0)
    _icone_membres(scr, Q(84), Q(318), Q(44), K['muted'], 1.0)
    txt = p.get('compteur', '')
    sz = ui.fit_size(txt, 'mont', int(56 * s), Q(SW - 236), 0, 18)
    ui.put_text(scr, txt, Q(150), Q(318), 'mont', sz, '#ffffff', anchor='lm')
    # petite flèche rouge qui descend (le serveur se vide)
    X, Y = Q(SW - 58), Q(318)
    pul = 0.75 + 0.25 * math.sin(p['t'] * 0.25)
    ui.fill_poly(scr, np.array([(X - Q(16), Y - Q(10)), (X + Q(16), Y - Q(10)), (X, Y + Q(14))], np.float32), hexc(K['red']), pul)
    # liste des membres (noms du serveur)
    ui.put_text(scr, 'MEMBRES', Q(30), Q(452), 'montbold', int(24 * s), K['muted'])
    for i, who in enumerate(('evan', 'ink', 'ashura', 'luna', 'erzo', 'sasaki')):
        y = 500 + i * 76
        av = int(Q(56))
        gfx.over_pm(scr, ui.avatar_pm(who, av, K['bg']), int(Q(30)), int(Q(y)), 1.0)
        nom, col = ui.ROLES[ui.MEMBER_ROLE[who]]
        ui.put_text(scr, ui.SUB.get(who, (who.capitalize(),))[0], Q(104), Q(y + 28), 'montbold', int(32 * s), col, anchor='lm')


def _page_camp(scr, s, p):
    K = ui.KIT
    def Q(v): return v * s
    # bannière : montagne au crépuscule et le temple-académie
    by0, by1 = 70.0, 400.0
    for k in range(12):
        u = k / 11.0
        col = tuple(int(a + (b - a) * u) for a, b in zip(hexc('#3a2a6a'), hexc('#f0a060')))
        ui.fill_poly(scr, np.array([(0, Q(by0 + (by1 - by0) * k / 12)), (Q(SW), Q(by0 + (by1 - by0) * k / 12)),
                                    (Q(SW), Q(by0 + (by1 - by0) * (k + 1) / 12) + 1), (0, Q(by0 + (by1 - by0) * (k + 1) / 12) + 1)], np.float32), col, 1.0)
    ui.cv2_disc(scr, Q(SW * 0.72), Q(250), Q(46), hexc('#ffd890'), 0.9)
    ui.fill_poly(scr, np.array([(0, Q(400)), (0, Q(300)), (Q(90), Q(230)), (Q(170), Q(290)), (Q(250), Q(190)), (Q(330), Q(270)),
                                (Q(420), Q(215)), (Q(SW), Q(300)), (Q(SW), Q(400))], np.float32), hexc('#2b2550'), 1.0)
    ui.fill_poly(scr, np.array([(0, Q(400)), (0, Q(350)), (Q(120), Q(320)), (Q(260), Q(345)), (Q(400), Q(312)), (Q(SW), Q(340)),
                                (Q(SW), Q(400))], np.float32), hexc('#1a1838'), 1.0)
    tx, ty = 250.0, 190.0                     # le temple au sommet
    ui.fill_poly(scr, np.array([(Q(tx - 34), Q(ty)), (Q(tx + 34), Q(ty)), (Q(tx + 22), Q(ty - 14)), (Q(tx - 22), Q(ty - 14))], np.float32),
                 hexc('#141230'), 1.0)
    ui.fill_poly(scr, np.array([(Q(tx - 44), Q(ty - 12)), (Q(tx + 44), Q(ty - 12)), (Q(tx + 16), Q(ty - 34)), (Q(tx - 16), Q(ty - 34))], np.float32),
                 hexc('#141230'), 1.0)
    ui.fill_poly(scr, np.array([(Q(tx - 26), Q(ty - 32)), (Q(tx + 26), Q(ty - 32)), (Q(tx), Q(ty - 52))], np.float32), hexc('#141230'), 1.0)
    for lx in (-18, 0, 18):
        ui.cv2_disc(scr, Q(tx + lx), Q(ty - 6), Q(3), hexc('#ffc060'), 1.0)
    # titre (mots du battement #26) + accroche (#27, mot pour mot)
    t1 = "CAMP D'ENTRAÎNEMENT"
    sz = ui.fit_size(t1, 'mont', int(42 * s), Q(SW - 56), 0, 16)
    ui.put_text(scr, t1, Q(SW / 2), Q(440), 'mont', sz, '#ffffff', anchor='c')
    ui.put_text(scr, 'destiné aux fondateurs', Q(SW / 2), Q(500), 'montbold', int(28 * s), '#f0b232', anchor='c')
    ui.fill_poly(scr, ui.rrect(Q(26), Q(560), Q(SW - 26), Q(790), Q(18)), hexc(K['card']), 1.0)
    lignes = ui.wrap(p.get('accroche', ''), 'monts', int(31 * s), Q(SW - 100))
    for i, ln in enumerate(lignes[:4]):
        ui.put_text(scr, ln, Q(SW / 2), Q(675 + (i - (len(lignes[:4]) - 1) / 2.0) * 46), 'monts', int(31 * s), K['text'], anchor='cm')
    # bouton de validation
    t = p['t']; tc = p.get('clic')
    ok = tc is not None and t >= tc + 3
    presse = tc is not None and tc <= t < tc + 3
    col = K['green'] if ok else ('#3a4bc0' if presse else '#5865f2')
    b0x, b0y, b1x, b1y = Q(40), Q(830), Q(SW - 40), Q(916)
    if presse: b0x += Q(4); b0y += Q(3); b1x -= Q(4); b1y -= Q(3)
    ui.fill_poly(scr, ui.rrect(b0x, b0y, b1x, b1y, Q(16)), hexc(col), 1.0)
    lab = 'Inscription validée' if ok else "Valider l'inscription"
    if ok:
        cxk = Q(78); cyk = (b0y + b1y) / 2
        gfx.line_mask_draw(scr, [np.array([(cxk - Q(14), cyk), (cxk - Q(4), cyk + Q(11)), (cxk + Q(15), cyk - Q(12))], np.float32)],
                           (255, 255, 255), width=max(2.0, 6 * s), alpha=1.0, additive=False)
    ui.put_text(scr, lab, (b0x + b1x) / 2 + (Q(14) if ok else 0), (b0y + b1y) / 2, 'montbold', int(32 * s), '#ffffff', anchor='cm')
    if tc is not None and t >= tc:
        u = (t - tc) / 12.0
        if u < 1:
            r_ = Q(40 + 200 * _ease(u))
            cxb, cyb = (b0x + b1x) / 2, (b0y + b1y) / 2
            P = np.array([(cxb + math.cos(a) * r_, cyb + math.sin(a) * r_ * 0.45) for a in np.linspace(0, 2 * math.pi, 48)], np.float32)
            gfx.line_mask_draw(scr, [P], (255, 255, 255), width=max(1.0, 6 * s * (1 - u)), alpha=1 - u, additive=True)


def ui_tel(dst, f, p):
    """téléphone d'Evan tenu dans sa main gantée. p : page ('serveur' | 'camp'), glisse (t du passage serveur -> camp),
    compteur, accroche (textes du script), doigt = [(t, u)…] (u : 0 hors champ -> 1 sur le bouton), clic (t de l'appui),
    voile, zoom, entree / sortie (glissement)"""
    t = p['t']; dur = p.get('dur') or 10 ** 6
    kin = _ease((t + 1) / 9.0) if p.get('entree', True) else 1.0
    kout = min(1.0, max(0.0, (dur - t) / 5.0)) if p.get('sortie', True) else 1.0
    k = min(kin, kout)
    if k <= 0.01: return
    s = p.get('zoom', 1.3)
    foc = _kf(p.get('foc', [(0, PH / 2)]), t)          # point du téléphone (y) mis au centre de l'image
    cx = W * 0.5 + p.get('dx', 0.0)
    cy = H * 0.5 + (PH / 2 - foc) * s + (1 - kin) * 300 + (1 - kout) * 300 + 5 * math.sin(t * 0.045)
    vo = p.get('voile', 0.5) * k
    if vo > 0: dst[:] = (dst.astype(np.float32) * (1 - vo)).astype(np.uint8)

    def T(x, y): return (cx + (x - PW / 2) * s, cy + (y - PH / 2) * s)
    x0, y0 = T(0, 0); x1, y1 = T(PW, PH)
    ui.fill_poly(dst, ui.rrect(x0 + 16 * s, y0 + 20 * s, x1 + 16 * s, y1 + 20 * s, 66 * s), (0, 0, 0), 0.5 * k, blur=8)
    # main gauche DERRIÈRE le téléphone : paume qui dépasse à gauche, bouts des doigts qui dépassent à droite
    _gant(dst, _ell(*T(-18, PH * 0.80), 64 * s, 170 * s, 8), k, s, '#e6e5df')
    for yy in (0.55, 0.635, 0.72):
        _gant(dst, _ell(*T(PW - 6, PH * yy), 36 * s, 33 * s, 0), k, s)
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y1, 66 * s), hexc('#22408f'), k)                        # coque bleue
    ui.fill_poly(dst, ui.rrect(x0 + 5 * s, y0 + 5 * s, x1 - 5 * s, y1 - 5 * s, 61 * s), hexc('#141418'), k)
    # écran (dessiné à part puis collé : les pages glissent sans déborder)
    sw, sh = int(round(SW * s)), int(round(SH * s))
    scr = np.empty((sh, sw, 3), np.uint8); scr[:] = hexc(ui.KIT['bg'])
    g = p.get('glisse')
    u = 0.0 if g is None else _io((t - g) / 12.0)
    if p.get('page', 'serveur') == 'camp' and g is None: u = 1.0
    for page, off in ((_page_serveur, -u), (_page_camp, 1.0 - u)):
        if -1.0 < off < 1.0:
            tmp = np.empty_like(scr); tmp[:] = hexc(ui.KIT['bg'])
            page(tmp, s, p)
            dx = int(round(off * sw))
            if dx >= 0: scr[:, dx:] = tmp[:, :sw - dx]
            else: scr[:, :sw + dx] = tmp[:, -dx:]
    # barre d'état
    ui.put_text(scr, '23:41', 34 * s, 30 * s, 'montbold', int(24 * s), '#ffffff', anchor='lm')
    ui.fill_poly(scr, ui.rrect(sw - 82 * s, 20 * s, sw - 40 * s, 40 * s, 5 * s), hexc('#ffffff'), 1.0)
    ui.fill_poly(scr, ui.rrect(sw - 79 * s, 23 * s, sw - 62 * s, 37 * s, 3 * s), hexc('#f0b232'), 1.0)
    sx0, sy0 = T(BORD, BORD)
    _colle(dst, scr, sx0, sy0, _masque(sw, sh, int(46 * s)), k)
    nx0, ny0 = T(PW / 2 - 64, 34); nx1, ny1 = T(PW / 2 + 64, 60)
    ui.fill_poly(dst, ui.rrect(nx0, ny0, nx1, ny1, 13 * s), (8, 8, 10), k)
    # reflet léger sur la vitre
    ui.fill_poly(dst, np.array([T(BORD, BORD + 60), T(BORD + 200, BORD), T(BORD + 300, BORD), T(BORD, BORD + 420)], np.float32),
                 (255, 255, 255), 0.04 * k)
    # le pouce, devant, sur le bord gauche
    _gant(dst, _ell(*T(14, PH * 0.63), 24 * s, 86 * s, 24), k, s)
    # le doigt qui hésite puis valide (main droite)
    d = p.get('doigt')
    if d:
        uu = _kf(d, t)
        if uu > 0.01:
            bx, by = T(PW / 2 + 40, BORD + 873)
            trem = 3.5 * s * math.sin(t * 0.9) * (1.0 if 0.45 < uu < 0.995 else 0.0)
            press = 0.0
            tc = p.get('clic')
            if tc is not None and tc - 1 <= t < tc + 5: press = 1.0
            X = bx + (1 - uu) * 420 * s + trem; Y = by + (1 - uu) * 640 * s + press * 8 * s
            _doigt(dst, X, Y, s * (1.0 + 0.10 * (1 - uu)), k)


ui.UI['s07_tel'] = ui_tel


# F.L garde `maxw` pour découper les cartons sans le transmettre au sous-titre : `largeur` (propre à cette scène) le transmet,
# pour que le bloc de côté des gros plans portrait d'Evan passe vraiment sur deux lignes étroites (pas sur son corps)
_replique0 = kit.replique


def _replique_s07(D, perso, texte, *a, largeur=None, **k):
    if largeur is not None and k.get('maxw') is None: k['maxw'] = largeur
    return _replique0(D, perso, texte, *a, **k)


kit.replique = _replique_s07


# ================================================================================================ musique décalée
def musique_decalee(F0, n_images):
    """copie du morceau précédée de F0 images de silence (même procédé que s18)"""
    d = os.path.join(paths.ROOT, 'work', 's07'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'a_sad_goodbye_s07_f%d_n%d.wav' % (F0, n_images))
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(d, 'a_sad_goodbye_s07_f*.wav')) + glob.glob(os.path.join(kit.WORK, 'musique', 'a_sad_goodbye_s07_f*_48k.wav')):
            os.remove(old)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(paths.ROOT, MP3), '-af', 'adelay=%d:all=1,apad' % round(F0 / 30.0 * 1000),
                        '-t', '%.2f' % (n_images / 30.0 + 2.0), '-ar', '48000', '-ac', '2', p], check=True)
    return p


# ================================================================================================ la scène
def build(duree=170.0):
    D, S = kit.scene(duree, vue='r2:reunion', lumiere='int_soir')
    F = film2.Film(D, 7)
    E = F.acteur('Evan', x=XE, face=1, pose='assis_sol')
    I = F.acteur('Ink', x=-30, face=-1, pose='neutre')
    L = F.acteur('Luna', x=-152, face=1, pose='s_accroupit'); L.pose('s_accroupit', 1)
    A = F.acteur('Ashura', x=-122, face=-1, pose='blesse_debout')
    R = F.acteur('Erzo', x=22, face=-1, pose='neutre_3_4_bras_le_long')
    T = F.acteur('Sasaki', x=-548, face=1, d=120, pose='de_dos_regarde_le_fond')
    E.sh.add_anim('s07_se_leve', ['r5_8', 'r5_7', 'r5_6', 'r5_5', 'r5_4'], fps=9)
    TOUS = (E, I, L, A, R, T)
    st = dict(caches=[], soin=[], mus=None)

    # ---------------------------------------------------------------------------------------- cadrages
    def tous():
        for a in st['caches']: a.visible = True
        st['caches'] = []

    def seul(*garde):
        for a in TOUS:
            if a not in garde and a.visible:
                a.visible = False; st['caches'].append(a)

    def evan_assis():
        """le grand portrait r103 d'Evan n'existe que dans SON gros plan : dans tout autre plan il redevient assis"""
        if (E.anim or '').startswith('portrait'): E.pose('assis_sol')

    def gros(a, taille=0.8, duree=None, pousse=1.03, cote='auto', seul_=False, tete=0.11, label=None):
        """gros plan / plan rapproché cadré sur l'image AFFICHÉE (assis, portrait r103…) : taille = part de la hauteur d'image"""
        kit._annule_triche(D); tous()
        if a is not E: evan_assis()
        h = kit.hauteur_debout(a)
        top = kit.bbox(a)[3]; hp = max(6.0, top - a.y)
        z = taille * H / hp
        if seul_: seul(a)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - top) * z / H, hc=a.y + 0.8 * hp, cote=cote, duree=duree, pousse=pousse,
                             label=label)

    def portrait(nom, face, taille=0.95, duree=None, pousse=1.035, label=None, tete=0.05, cote=None):
        """gros plan d'Evan avec son grand portrait (r103), poussé sur le côté (le sous-titre passe dans l'air devant son
        regard, pas sur lui) ; les autres (plus petits) sortent du cadre le temps du plan"""
        E.face = face; E.pose(nom)
        return gros(E, taille=taille, duree=duree, pousse=pousse, seul_=True, tete=tete, cote=cote if cote is not None else (0.22 if face > 0 else 0.78), label=label)

    def cote_texte(face):
        """sous-titre d'Evan en gros plan portrait : bloc étroit dans l'air devant son regard (pas sur son corps bleu)"""
        return dict(x=W * (0.31 if face < 0 else 0.69), size=96, maxw=960, largeur=960)

    def cadre(acts, remplir=0.72, haut=0.6, duree=None, pousse=1.025, label='deux', dx=0.0):
        """plan à deux / de groupe cadré sur les images affichées (persos assis compris)"""
        kit._annule_triche(D); tous(); evan_assis()
        bs = [kit.bbox(a) for a in acts]
        xl, xr = min(b[0] for b in bs), max(b[1] for b in bs)
        top, bot = max(b[3] for b in bs), min(b[2] for b in bs)
        z = min(remplir * W / max(1.0, xr - xl), haut * H / max(1.0, top - bot))
        return kit._coupe(D, 'deux', label, (xl + xr) / 2 + dx, top - (0.5 - 0.2) * H / z, z, bot + 0.7 * (top - bot), duree, True, pousse)

    def champ(parle, ecoute, taille=1.2, duree=None):
        """champ par-dessus l'épaule de `ecoute`, corrigé pour un perso assis"""
        kit._annule_triche(D); tous(); evan_assis()
        h = kit.hauteur_debout(parle); z = taille * H / h
        top = kit.bbox(parle)[3]
        return kit.champ(D, parle, ecoute, z=z, tete=0.12 - (parle.y + h - top) * z / H, duree=duree)

    # ---------------------------------------------------------------------------------------- sons
    def ambiance_salle():
        while True:
            kit.sfx(D, 'ambiance/interieur/piece_calme_appartement_01', 0.42, dur=30.0, fi=2.0, fo=2.0)
            kit.sfx(D, 'ambiance/ville/ville_par_fenetre_01', 0.16, dur=30.0, fi=2.0, fo=2.0)
            yield 27 * 30

    def ambiance_toit():
        while True:
            kit.sfx(D, 'ambiance/nuit/nuit_insectes_vent_01', 0.40, dur=25.0, fi=2.0, fo=2.0)
            kit.sfx(D, 'ambiance/ville/ville_nuit_paris_01', 0.13, dur=25.0, fi=2.0, fo=2.0)
            yield 23 * 30

    def soin(dur=100000):
        """Luna soigne Ashura : petite flamme douce dans sa paume, braises qui montent sur lui, lumière chaude"""
        hx, hy = L.x + 13.0, 11.0
        es = [D.fx('r_feu', dur, 'over', x=hx, y=hy, l=1.5, h=4.5, couleur='feu', intensite=0.75, sol=False, fumee=False, fadein=8),
              D.fx('r_feu', dur, 'over', mode='braises', x=A.x, y=4.0, l=6.0, h=24.0, n=10, couleur='feu', intensite=0.55, fadein=12),
              D.fx('r_lueur', dur, 'under', x=A.x - 4, y=14.0, r=26.0, couleur='or', sol=False, intensite=0.32, pulsation=0.6, fadein=10)]
        for e in es: e['keep'] = True
        decor2.lumiere(D, (hx + A.x) / 2, 14.0, '#ffa850', 0.55, 70.0, min(dur, 3000))
        st['soin'] += es

    def stop_soin(fondu=10):
        for e in st['soin']:
            e['keep'] = False; D.stop_fx(e, fondu)
        st['soin'] = []

    def marche(a, x1, dur, anim='marche', pas=None):
        def g():
            a.face = 1 if x1 >= a.x else -1
            a.play(anim, loop='loop')
            if pas: kit.sfx(D, pas, 0.32, dur=dur / 30.0, fi=0.2, fo=0.3)
            yield from D.move(a, x=x1, dur=dur, e='lin')
        return g()

    def plus_tard(n, fn):
        def g():
            yield n
            fn()
        return D.go(g())

    # ---------------------------------------------------------------------------------------- la scène
    def main():
        D.go(ambiance_salle(), 'real')
        # ======================================================== #0 : quelques heures plus tard, la salle principale
        soin()
        kit.sfx(D, 'puissance/feu/crepitement_02', 0.10, dur=10.0, fi=1.5, fo=2.0)
        kit.plan_large(D, -260.0, z=3.3, duree=90, pousse=1.04, label='salle principale')
        yield 78
        cadre([L, A], remplir=0.5, haut=0.55, duree=100, pousse=1.04, label='Luna soigne Ashura')
        yield 92
        gros(T, taille=0.55, duree=70, pousse=1.04, label='Sasaki examine les dégâts')
        kit.sfx(D, 'tech/clavier/clavier_lent_01', 0.18, dur=2.2, fo=0.4)
        yield 64
        # ======================================================== #1 : Evan assis à l'écart (travelling de la salle jusqu'à lui)
        kit.plan_large(D, -120.0, z=3.1, duree=150, douce=False, label='travelling vers Evan')
        D.cam.to(150, 'io', cx=XE - 70.0)
        yield 150
        gros(E, taille=0.62, duree=80, pousse=1.04, label='Evan seul')
        yield 66
        # ======================================================== #2–5 : Ink vient le voir
        I.warp(XE - 175.0, 0.0); I.face = 1
        cadre([E], remplir=0.4, haut=0.32, duree=120, pousse=1.02, label='Ink arrive', dx=-55.0)
        D.go(marche(I, XE - 34.0, 78, pas='ambiance/pas/pas_couloir_sol_plastique_01'))
        yield 80
        I.pose('neutre')
        yield 8
        cadre([I, E], remplir=0.62, haut=0.62, duree=200, pousse=1.03)
        yield 6
        yield from F.L(2)
        yield 8
        gros(E, taille=0.7, duree=70)
        yield from F.L(3)
        gros(I, taille=0.85, duree=70)
        yield from F.L(4, pose='hesite_main_levee')
        cadre([I, E], remplir=0.62, haut=0.62, duree=160, pousse=1.03)
        yield 4
        yield from F.L(5)
        yield 18
        # ======================================================== #6 : Ink s'assoit à côté de lui
        I.warp(XI, 0.0); I.face = 1
        I.pose('genou_a_terre')
        kit.sfx(D, 'voix/generique/soupir_homme_02', 0.32, dur=2.2, fo=0.6)
        yield 6
        I.pose('accroupi_regarde_en_bas')
        yield 40
        # ======================================================== #7–16 : les deux plans rapprochés, champ / contrechamp
        gros(I, taille=0.62, duree=120, pousse=1.04, label='plan rapproché Ink')
        yield 4
        yield from F.L(7)
        portrait('portrait_bras_croises', 1, duree=80)
        yield 4
        yield from F.L(8, **cote_texte(1))
        gros(I, taille=0.66, duree=60)
        yield from F.L(9)
        portrait('portrait_explique', -1, duree=120)
        yield 4
        yield from F.L(10, **cote_texte(-1))
        # #11 : Ink ne répond pas tout de suite
        gros(I, taille=0.7, duree=60, pousse=1.05, label='Ink ne répond pas')
        yield 48
        E.face = -1; E.pose('assis_sol')
        champ(E, I, taille=0.85, duree=260)
        yield 4
        yield from F.L(12, x=W * 0.30, size=96, maxw=900, largeur=900)     # sur l'amorce d'Ink, pas sur Evan
        champ(I, E, taille=0.85, duree=90)
        yield from F.L(13, x=W * 0.68, size=96, maxw=900, largeur=900)     # sur l'amorce d'Evan, pas sur Ink
        portrait('portrait_main_poitrine', -1, duree=80)
        yield from F.L(14, **cote_texte(-1))
        gros(I, taille=0.66, duree=60)
        yield from F.L(15)
        portrait('portrait_colere_poings', -1, taille=1.1, duree=110, pousse=1.06, cote=0.85)   # poings tendus : plus à droite
        D.cam.shake(3, 8)
        yield from F.L(16, x=W * 0.25, size=96, maxw=860, largeur=860)
        # ======================================================== #17 : les autres regardent en direction d'Evan
        E.pose('assis_sol')
        cadre([L, A, R], remplir=0.7, haut=0.5, duree=140, pousse=1.03, label='les autres se tournent', dx=-20.0)
        D.mark('m17')
        yield 14

        def tourne():
            stop_soin(12); L.pose('accroupie_aux_aguets', 2)
            yield 7
            A.face = 1; A.pose('regard_baisse')
            yield 7
            R.face = 1; R.pose('neutre_3_4_bras_le_long')
            yield 6
            T.face = 1; T.pose('trois_quarts_droite')
        yield from tourne()
        yield 48
        # ======================================================== #18 : « Même dans l'autre serveur… » (trois cartons, trois plans)
        b = F.bat(18)
        cs = film2.cartons(ui.SUB['evan'][0], b['x'], cote_texte(-1)['maxw'])
        ds = [film2.duree_carton(c, k == 0) + int(kit.PAUSE_DIALOGUE) for k, c in enumerate(cs)]
        portrait('portrait_serieux', -1, duree=ds[0] + 10, pousse=1.04)

        def plans_18():                      # coupe 1 image avant le carton suivant (le sous-titre se place selon le plan)
            if len(ds) > 1:
                yield ds[0] - 1
                E.pose('assis_sol'); E.face = -1
                cadre([I, E], remplir=0.6, haut=0.6, duree=sum(ds[1:-1]) + 10, pousse=1.05)
            if len(ds) > 2:
                yield sum(ds[1:-1])
                portrait('portrait_serieux', -1, taille=1.3, duree=ds[-1] + 30, pousse=1.05, tete=-0.19)
        D.go(plans_18())
        yield 1
        yield from F.L(18, **cote_texte(-1))
        yield 16
        # ======================================================== #19–22 : Luna, Erzo
        E.pose('assis_sol'); E.face = -1
        L.face = 1; L.pose('parle_bras_croises')
        gros(L, taille=0.85, duree=80)
        yield 6
        yield from F.L(19)
        R.face = 1
        gros(R, taille=0.85, duree=150, cote=0.27)
        yield from F.L(20, pose='blase_yeux_mi_clos', x=W * 0.69, size=96, maxw=960, largeur=960)
        portrait('portrait_yeux_fermes', -1, duree=70)
        yield 6
        yield from F.L(21, **dict(cote_texte(-1), x=W * 0.26))
        gros(R, taille=0.9, duree=70, cote=0.27)
        yield from F.L(22, pose='explique_bras_ouverts', apres='neutre_3_4_bras_le_long', x=W * 0.69, size=96, maxw=960, largeur=960)
        yield 20
        # ======================================================== #23 : Evan se lève et quitte la salle
        E.face = 1; E.pose('assis_sol')
        kit.plan_large(D, 180.0, z=3.2, duree=260, pousse=1.03, label='Evan sort')
        yield 16
        E.play('s07_se_leve', fps=9)
        yield 22
        E.pose('tete_baissee')
        yield 14
        D.go(marche(E, XE + 330.0, 150, pas='ambiance/pas/pas_couloir_sol_plastique_01'))
        yield 50
        I.face = 1
        yield 70
        E.visible = False
        kit.sfx(D, 'ambiance/portes/porte_fermeture_01', 0.35)
        cadre([I], remplir=0.4, haut=0.34, duree=90, pousse=1.04, label='Ink seul', dx=40.0)
        yield 62
        D.mark('nuit')
        # ======================================================== #24 : la nuit, sur le toit de l'école
        decor2.pose(D, 'cour', lumiere='nuit', etat='toit', garde=False)
        for a in (I, L, A, R, T): a.visible = False
        st['caches'] = []
        D.go(ambiance_toit(), 'real')
        E.visible = True; E.warp(XR, 0.0); E.face = 1; E.pose('assis_sol')
        kit.plan_large(D, XR + 70.0, z=2.9, pieds=0.8, hc=40.0, duree=170, pousse=1.06, label='toit, nuit')
        yield 150
        gros(E, taille=0.6, duree=90, pousse=1.04, label='Evan regarde les lumières')
        yield 78
        # #25 : le téléphone affiche le compteur de membres
        decor2.lumiere(D, XR + 7.0, 13.0, '#a8c8ff', 0.7, 45.0, 2000)
        kit.sfx(D, 'tech/clavier/bouton_interface_03', 0.4)
        compteur = F.texte(25).rstrip('.')
        accroche = F.texte(27)
        n1 = 120
        D.ui('s07_tel', n1, page='serveur', compteur=compteur, accroche=accroche, voile=0.55, sortie=True, foc=[(0, 400), (n1, 440)])
        yield n1
        E.pose('portrait_serieux')
        gros(E, taille=1.15, duree=70, pousse=1.03, seul_=True, tete=-0.12, label='Evan, lumière du téléphone')
        kit.sfx(D, 'voix/generique/soupir_homme_01', 0.30, dur=2.4, fo=0.8)
        yield 62
        # #26–28 : la page du camp, le doigt qui hésite longuement
        E.pose('assis_sol')
        gros(E, taille=0.6, duree=400, pousse=1.02)
        kit.sfx(D, 'tech/clavier/bouton_interface_05', 0.4)
        n2 = 250
        D.ui('s07_tel', n2, page='serveur', glisse=4, compteur=compteur, accroche=accroche, voile=0.55, entree=False, sortie=True,
             foc=[(0, 440), (16, 520), (90, 600), (130, 700)],
             doigt=[(110, 0.0), (140, 0.82), (186, 0.86), (214, 0.40), (240, 0.30)])
        yield n2
        E.pose('portrait_serieux')
        gros(E, taille=1.35, duree=58, pousse=1.05, seul_=True, tete=-0.21, label='il hésite')
        yield 54
        E.pose('assis_sol')
        gros(E, taille=0.6, duree=200, pousse=1.02)
        n3 = 120
        D.ui('s07_tel', n3, page='camp', compteur=compteur, accroche=accroche, voile=0.55, entree=False, sortie=True, foc=[(0, 700)],
             doigt=[(0, 0.30), (18, 0.55), (40, 0.62), (60, 1.0), (72, 1.0), (92, 0.0)], clic=60)
        plus_tard(60, lambda: kit.sfx(D, 'tech/clavier/bouton_interface_01', 0.55))
        plus_tard(64, lambda: kit.sfx(D, 'tech/notifications/ding_instrument_01', 0.45))
        yield n3
        # fin : Evan seul sur le toit, les lumières du serveur
        E.pose('assis_sol')
        kit.plan_large(D, XR + 60.0, z=3.0, pieds=0.8, hc=40.0, duree=170, pousse=0.93, label='fin, le toit')
        yield 150
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    # ---- transition au noir entre la salle et le toit (plus tard, de nuit)
    fn = D.marks.get('nuit')
    if fn is not None:
        for i in range(max(0, fn - 14), min(len(D.frames), fn + 16)):
            a = 1.0 - abs(i - fn + 0.5) / (14.0 if i < fn else 16.0)
            if a > 0:
                fr = D.frames[i]; fr['post'] = dict(fr['post']); fr['post']['fade'] = ('#000000', min(1.0, max(0.0, a * 1.15)))
    # ---- musique : lancée quand les autres se tournent (#17)
    m17 = D.marks.get('m17', 0)
    F0 = int(m17 + 6)
    D.kit['s07'] = dict(m17=m17, nuit=fn, fin=D.marks.get('fin'), F0=F0)
    if D.marks.get('fin') is not None:
        cles = [(0, -10.0), (fn - 30 if fn else D.N, -10.0), ((fn or D.N) + 40, -3.0), (D.N, -3.0)]
        kit.musique(D, musique_decalee(F0, D.N), debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=2.5, cles=cles,
                    credit=CREDIT.replace("l'image 0", "l'image %d" % F0))
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(170.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s07 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 4) / 30.0)
    print('  [s07] repères (images) :', D.kit['s07'], '| durée', round(D.N / 30.0, 1), 's')
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(10, 40))
