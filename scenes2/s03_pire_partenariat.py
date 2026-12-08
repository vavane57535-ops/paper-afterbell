"""s03 « Le pire partenariat de l'histoire » (film 2, acte I) — battements #0 à #42. Scène de DIALOGUE (comédie).

A. ESPACE DISCORD (`espace`) : Luna et Ink marchent vers un portail Discord (effet « s03_portail » dessiné ici) ; #1 consigne de
   Luna, #2 « Compris. » ; ils le traversent.
B. L'USINE DE JOUETS (`poppy`, lumière normale) : ils sortent du portail dans le hall d'accueil (arche « BIENVENUE ! »), entrent
   dans le grand hall (mascottes originales, enseigne « LA FABRIQUE À CÂLINS »).
   #3 chaos : LA PELUCHE GÉANTE (costume ORIGINAL dessiné ici : lapin-nuage bleu lavande, oreilles tombantes, yeux-boutons, sourire
   cousu, fermeture éclair dans le dos — aucun personnage de jeu existant) poursuit un membre à travers le hall ; #4 un membre hurle
   dans le vocal (balcon du vocal + panneau vocal « s03_vocal » : avatar, anneau vert qui pulse) ; #5 un membre traverse l'écran à
   quatre pattes ; #6–7 silences gênants (musique coupée NET, plans fixes sur leurs visages) ; #8.
   #9–16 le Modérateur (planche sasaki recolorée en vert) ; #15 Luna regarde Ink ; #17–24 le dragueur (planche erzo recolorée en
   rose) surgit derrière Ink ; #23 Ink le soulève en télékinésie (contour et arcs cyan, lumière cyan) et le dépose de l'autre côté
   de la salle ; #25–34 le Fondateur (planche evan_alt recolorée en violet) ; #33 long silence (musique coupée NET, plans fixes,
   un grillon) ; #35 dispute derrière eux (bulles d'insultes « #@%! », réaction emoji de la mauvaise emote), le Modérateur sort
   son marteau de bannissement (animation « coup_de_marteau ») ; #36 ; #37 Luna ouvre un portail, départ immédiat, la musique
   est coupée NET quand le portail se referme.
C. ESPACE : #38 Luna sort son téléphone ; #39–40 ; #41–42 compte rendu sur le téléphone (interface « s03_tel ») : elle écrit le
   texte du battement #42, mot pour mot.
Musique : 02_soiree_potes/deliciously_sour.mp3, montée ici (morceaux A / B / C coupés net aux silences, D = la fin du morceau
sur le compte rendu envoyé).

  python3 -I scenes2/s03_pire_partenariat.py build | png [images…] | (rien) -> out/film2/s03.mp4
"""
import os, sys, math, glob, hashlib, colorsys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import cv2
from PIL import Image
from engine import kit, film2, decor2, ui, gfx, paths, sprites
from engine import fx2 as X2
from engine.fx import fx
from engine.gfx import W, H, hexc

NOM = 's03'
MP3 = 'assets/music/libres/02_soiree_potes/deliciously_sour.mp3'
CREDIT = "« Deliciously Sour » par Matthew Pablo (www.matthewpablo.com) — CC-BY 3.0, OpenGameArt — fichier %s, monté pour s03 (%s)"
CYAN = '#40e8ff'
PORTAIL_COL = '#5865f2'                  # bleu Discord
# usine : Luna et Ink au milieu du grand hall (devant l'ourson et l'enseigne)
XL, XI = -330.0, -288.0
XM = -232.0                              # le Modérateur / le Fondateur face à eux
XD = -256.0                              # le dragueur, derrière Ink
DEPOSE = (540.0, 150.0)                  # où Ink le dépose (de l'autre côté de la salle)


# ================================================================================================ recolorations (figurants)
def _skin(nom, cle, h0, h1, h_dst, smin=0.30, sat=1.0, val=1.0, garde=0.25):
    """recoloration exacte (couleur de planche -> couleur) : les teintes h0..h1 (degrés) passent vers h_dst"""
    img = np.array(Image.open(os.path.join(paths.ROOT, 'assets', 'sprites', cle, 'sheet_rgba.png')).convert('RGBA'))
    cols = np.unique(img[img[..., 3] > 0][:, :3], axis=0)
    mid = (h0 + h1) / 2.0 if h0 <= h1 else ((h0 + h1 + 360.0) / 2.0) % 360.0
    m = {}
    for r, g, b in cols.tolist():
        h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        hd = h * 360.0
        dans = (h0 <= hd <= h1) if h0 <= h1 else (hd >= h0 or hd <= h1)
        if not dans or s < smin: continue
        dh = ((hd - mid + 180.0) % 360.0) - 180.0
        nh = ((h_dst + dh * garde) % 360.0) / 360.0
        rr, gg, bb = colorsys.hsv_to_rgb(nh, min(1.0, s * sat), min(1.0, v * val))
        m[(r, g, b)] = (int(round(rr * 255)), int(round(gg * 255)), int(round(bb * 255)))
    sprites.SKINS[nom] = m


_skin('s03_modo', 'sasaki', 18, 44, 128, smin=0.45, sat=0.85)          # le Modérateur : vert menthe
_skin('s03_rampe', 'sasaki', 18, 44, 285, smin=0.45, sat=0.7)          # le membre à quatre pattes : violet
_skin('s03_fond', 'evan_alt', 195, 250, 282, smin=0.35, sat=0.9)       # le Fondateur : violet
_skin('s03_drague', 'erzo', 340, 20, 322, smin=0.45, sat=0.62, val=1.06)   # le dragueur : rose
_skin('s03_hurle', 'erzo', 340, 20, 88, smin=0.45, sat=0.75)          # celui qui hurle dans le vocal : vert pomme
_skin('s03_fuit', 'evan', 195, 250, 24, smin=0.35, sat=0.95)          # celui que la peluche poursuit : orange
_skin('s03_m1', 'evan_alt', 195, 250, 172, smin=0.35, sat=0.85)       # dispute : turquoise
_skin('s03_m2', 'erzo', 340, 20, 46, smin=0.45, sat=0.85)             # dispute : jaune
_skin('s03_m3', 'evan', 195, 250, 352, smin=0.35, sat=0.9)            # dispute : rouge
_skin('s03_e1', 'sasaki', 18, 44, 205, smin=0.45, sat=0.6)            # figurants du fond
_skin('s03_e2', 'evan', 195, 250, 140, smin=0.35, sat=0.7)


# ================================================================================================ effets dessinés ici
def _bgr(c): return np.array(hexc(c), np.float32)


BLEU_D = _bgr(PORTAIL_COL)
CYAN_P = _bgr('#8fe9ff')
FOND_P = hexc('#0c0832')


def _ouverture(age, p):
    """-> (k ouverture 0..1, hauteur relative, éclat final 0..1)"""
    ouvre = float(p.get('ouvre', 26)); fa = float(p.get('ferme_a', 1e9)); fe = float(p.get('ferme', 20))
    if age < ouvre: k = 1 - (1 - age / ouvre) ** 3
    elif age < fa: k = 1.0
    else: k = max(0.0, 1 - ((age - fa) / fe) ** 1.6)
    hy = 0.30 + 0.70 * min(1.0, age / max(1.0, ouvre * 0.45))
    if age >= fa: hy *= 0.45 + 0.55 * k
    u = (age - fa - fe + 2.0) / 10.0
    ecl = max(0.0, 1 - abs(u - 0.15) / 0.85) if -0.2 < u < 1.0 else 0.0
    return k, hy, ecl


@fx('s03_portail')
def _portail(dst, cam, age, dur, seed, p):
    """PORTAIL DISCORD debout sur le sol (même dessin que s08) : ellipse verticale, tourbillon sombre traversé de bras de lumière
    bleu Discord, anneau lumineux, flaque de lumière au sol, poussières aspirées. p : x, h, l, ouvre, ferme_a, ferme,
    mode 'plein' | 'anneau' (copie de devant, pour un perso qui passe dedans), a"""
    age = float(age)
    k, hy, ecl = _ouverture(age, p)
    al = float(p.get('a', 1.0))
    z = cam.z
    hh = float(p.get('h', 52.0)); ll = float(p.get('l', 17.0)); x = float(p['x'])
    cx, cy = cam.w2s(x, 2.0 + hh / 2)
    ry = hh / 2 * z * hy
    rx = ll * z * k
    mode = p.get('mode', 'plein')
    mix = BLEU_D * 0.55 + CYAN_P * 0.45
    if mode == 'plein' and k > 0.02:
        X2._refr_pinch(dst, cx, cy, max(rx, ry) * 1.2, 9.0 * k * al * (z / 5.0) ** 0.5)
        X2._sglow(dst, cx, cy, rx * 2.3 + 7 * z, ry * 1.35, BLEU_D, 0.42 * k * al, p=1.6)
        gx, gy = cam.w2s(x, 0.0)
        X2._sglow(dst, gx, gy, ll * z * 3.4, ll * z * 0.6, BLEU_D, 0.55 * k * al, p=1.6)
        a = np.linspace(0, 2 * math.pi, 72, endpoint=False)
        pts = np.stack([cx + np.cos(a) * rx, cy + np.sin(a) * ry], 1).astype(np.float32)
        gfx.fill_poly(dst, pts, FOND_P, 0.86 * min(1.0, k * 1.3) * al)
    if k > 0.02 and rx > 1.0:
        segs = []
        r_ = np.linspace(0.97, 0.06, 28)
        for i in range(6):
            ang = i * 2 * math.pi / 6 - age * 0.10 + r_ * 4.4
            segs.append(np.stack([cx + np.cos(ang) * rx * r_, cy + np.sin(ang) * ry * r_], 1))
        fa_ = 0.55 if mode == 'plein' else 0.35
        gfx.line_mask_draw(dst, segs, tuple(float(v) for v in BLEU_D), width=max(1.5, z * 0.9), alpha=fa_ * k * al, blur=max(1.0, z * 0.5))
        gfx.line_mask_draw(dst, segs, tuple(float(v) for v in CYAN_P), width=max(1.0, z * 0.28), alpha=fa_ * 0.6 * k * al, blur=0.6)
        if mode == 'plein':
            X2._sglow(dst, cx, cy, rx * 0.75, ry * 0.62, mix, 0.5 * k * al, p=1.8)
            X2._sglow(dst, cx, cy, rx * 0.2, ry * 0.18, X2.BLANC, 0.55 * k * al, p=1.6)
            r = gfx.rng(seed)
            A = r.random((22, 3))
            st = []
            for i in range(22):
                u = (age / (40.0 + 30.0 * A[i, 2]) + A[i, 0]) % 1.0
                rr = 1.65 - 1.55 * u
                an = A[i, 1] * 6.283 - age * 0.06 + (1 - rr) * 2.2
                p0 = (cx + math.cos(an) * rx * rr, cy + math.sin(an) * ry * rr)
                an2 = an + 0.18
                p1 = (cx + math.cos(an2) * rx * (rr + 0.08), cy + math.sin(an2) * ry * (rr + 0.08))
                st.append(np.array([p0, p1], np.float32))
            gfx.line_mask_draw(dst, st, tuple(float(v) for v in CYAN_P), width=max(1.0, z * 0.32), alpha=0.7 * k * al, blur=0.5)
        X2._ring_light(dst, cx, cy, rx, max(2.0, z * 1.1), ry / max(1.0, rx), mix, k * al * (1.0 if mode == 'plein' else 0.6))
    if mode == 'plein':
        fente = (1 - k) if age < float(p.get('ferme_a', 1e9)) else 0.0
        if fente > 0.02:
            X2._sglow(dst, cx, cy, max(2.0, z * 0.7), ry * 1.08, CYAN_P, 0.9 * fente * al, p=1.2)
            X2._sglow(dst, cx, cy, max(1.2, z * 0.25), ry * 1.02, X2.BLANC, 0.9 * fente * al, p=1.0)
        if ecl > 0.01:
            X2._sglow(dst, cx, cy, hh * z * 0.9, hh * z * 0.9, mix, 0.65 * ecl * al, p=2.0)
            X2._sglow(dst, cx, cy, hh * z * 0.25, hh * z * 0.25, X2.BLANC, 0.8 * ecl * al, p=1.6)
            gx, gy = cam.w2s(x, 0.0)
            X2._ring_light(dst, gx, gy, ll * z * (1.0 + 4.0 * (1 - ecl)), max(2.0, z * 0.6), 0.26, mix, 0.8 * ecl * al)


def _blob(cx, cy, rx, ry, rough, ph, n=56, ang=0.0):
    """contour « poilu » d'une ellipse (rayon modulé par un bruit angulaire) -> points écran"""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    r = 1.0 + rough * (0.55 * np.sin(7 * t + ph) + 0.30 * np.sin(13 * t + 1.7 * ph) + 0.15 * np.sin(23 * t + 0.6))
    c, s = math.cos(ang), math.sin(ang)
    xs = np.cos(t) * rx * r; ys = np.sin(t) * ry * r
    return np.stack([cx + c * xs - s * ys, cy + s * xs + c * ys], 1).astype(np.float32)


def _poly(dst, pts, fill, line, lw, al):
    ui.fill_poly(dst, pts, fill, al)
    if lw > 0: gfx.line_mask_draw(dst, [np.vstack([pts, pts[:1]])], line, width=lw, alpha=al, blur=0.0, additive=False)


@fx('s03_peluche')
def _peluche(dst, cam, age, dur, seed, p):
    """LA PELUCHE GÉANTE : un membre dans un costume de peluche ORIGINAL (lapin-nuage bleu lavande, ventre rose, longues oreilles
    tombantes, un œil-bouton à quatre trous et un œil cousu en croix, sourire cousu en zigzag, fermeture éclair dans le dos),
    deux fois plus grand qu'un perso, qui court les bras tendus devant lui. p : x, face (+1 droite), court (0..1), a ;
    la profondeur p['d'] est appliquée par le moteur (caméra de profondeur)."""
    al = float(p.get('a', 1.0))
    if al <= 0.01: return
    x = float(p['x']); face = 1.0 if p.get('face', 1) > 0 else -1.0
    cr = float(p.get('court', 1.0))
    ph = age * 0.55
    z = cam.z
    bob = abs(math.sin(ph)) * 3.2 * cr

    def P(u, v):
        sx, sy = cam.w2s(x + face * u, v)
        return sx, sy

    lw = max(1.5, 0.9 * z)
    OUT = (58, 30, 34)                                    # contour brun-violet sombre (BGR)
    BASE = hexc('#97a3f0'); OMB = hexc('#6a72c6'); CLAIR = hexc('#c3cbff'); VENTRE = hexc('#f4b8d4')
    # ombre portée au sol
    gx, gy = P(0, 0)
    ui.fill_poly(dst, _blob(gx, gy, 22 * z, 3.2 * z, 0.0, 0, 40), (30, 22, 30), 0.35 * al, blur=2.5 * z)
    # jambes (alternées)
    for i, sh in ((1, OMB), (0, BASE)):
        q = ph + i * math.pi
        lu = math.cos(q) * 7.0 * cr; lv = max(0.0, math.sin(q)) * 6.0 * cr
        cx_, cy_ = P(-1.5 + 6 * (i - 0.5) * 0.6 + lu, 6.5 + lv)
        _poly(dst, _blob(cx_, cy_, 6.0 * z, 7.5 * z, 0.06, i * 2.0 + ph * 0.2, 36), sh, OUT, lw, al)
        fx_, fy_ = P(1.5 + lu + 2.5, 1.6 + lv)
        _poly(dst, _blob(fx_, fy_, 6.5 * z, 3.0 * z, 0.04, i, 28), hexc('#e2d6ff'), OUT, lw, al)
    # bras du fond
    sway = math.sin(ph) * 3.0 * cr
    ax0, ay0 = P(6, 40 + bob); ax1, ay1 = P(27, 36 + bob - sway)
    gfx.line_mask_draw(dst, [np.array([(ax0, ay0), (ax1, ay1)], np.float32)], OUT, width=11.5 * z, alpha=al, additive=False)
    gfx.line_mask_draw(dst, [np.array([(ax0, ay0), (ax1, ay1)], np.float32)], OMB, width=9.0 * z, alpha=al, additive=False)
    # corps (poire poilue)
    bx, by = P(0, 30 + bob)
    _poly(dst, _blob(bx, by, 16.5 * z, 19.5 * z, 0.05, ph * 0.3, 64), BASE, OUT, lw, al)
    ui.fill_poly(dst, _blob(bx - face * 5.5 * z, by + 3 * z, 9.5 * z, 15 * z, 0.05, 1.0, 40), OMB, 0.45 * al, blur=2.0 * z)
    vx, vy = P(4.5, 27 + bob)
    _poly(dst, _blob(vx, vy, 9.5 * z, 12.0 * z, 0.03, 2.0, 40), VENTRE, OUT, max(1.0, lw * 0.6), al)
    # fermeture éclair dans le dos (c'est un costume !)
    zx0, zy0 = P(-15.0, 18 + bob); zx1, zy1 = P(-13.0, 44 + bob)
    gfx.line_mask_draw(dst, [np.array([(zx0, zy0), (zx1, zy1)], np.float32)], (60, 60, 70), width=max(1.5, 1.2 * z), alpha=al, additive=False)
    for k in range(9):
        u = k / 8.0
        tx, ty = zx0 + (zx1 - zx0) * u, zy0 + (zy1 - zy0) * u
        gfx.line_mask_draw(dst, [np.array([(tx - 1.2 * z, ty), (tx + 1.2 * z, ty)], np.float32)], (190, 190, 200), width=max(1.0, 0.5 * z),
                           alpha=al, additive=False)
    tx, ty = P(-13.6, 45 + bob)
    ui.fill_poly(dst, np.array([(tx - 1.4 * z, ty), (tx + 1.4 * z, ty), (tx + 0.9 * z, ty + 4 * z), (tx - 0.9 * z, ty + 4 * z)], np.float32),
                 (200, 200, 215), al)
    # tête
    hx, hy = P(3, 52 + bob)
    # oreilles (derrière la tête, tombantes, qui ballottent)
    for i, sh in ((0, OMB), (1, BASE)):
        flop = math.sin(ph * 1.0 + i * 0.8) * 0.25 * cr
        a0 = math.radians(-118 if face > 0 else -62) + (-0.35 + 0.5 * i) * face + flop * face
        ex, ey = P(-2 + 5 * i, 61 + bob)
        L_ = 19 * z
        cx_, cy_ = ex + math.cos(a0) * L_ * 0.5 * -1, ey + math.sin(a0) * L_ * 0.5 * -1
        ang = math.atan2(-(math.sin(a0)), -(math.cos(a0)))
        _poly(dst, _blob(cx_, cy_, L_ * 0.55, 4.6 * z, 0.03, i, 36, ang), sh, OUT, lw, al)
        ui.fill_poly(dst, _blob(cx_, cy_, L_ * 0.40, 2.2 * z, 0.0, i, 28, ang), VENTRE, 0.8 * al)
    _poly(dst, _blob(hx, hy, 13.0 * z, 12.0 * z, 0.045, 0.7 + ph * 0.2, 60), BASE, OUT, lw, al)
    ui.fill_poly(dst, _blob(hx + face * 3 * z, hy - 4 * z, 7 * z, 4 * z, 0.0, 0, 30), CLAIR, 0.45 * al, blur=1.5 * z)
    # visage : œil-bouton (4 trous) + œil cousu en croix + sourire cousu en zigzag + joues
    ex, ey = P(9.5, 54 + bob)
    ui.cv2_disc(dst, ex, ey, 2.9 * z, (40, 30, 34), al)
    ui.cv2_disc(dst, ex, ey, 2.2 * z, (92, 70, 74), al)
    for dx_, dy_ in ((-0.7, -0.7), (0.7, -0.7), (-0.7, 0.7), (0.7, 0.7)):
        ui.cv2_disc(dst, ex + dx_ * z, ey + dy_ * z, 0.42 * z, (30, 20, 24), al)
    cx_, cy_ = P(1.5, 55 + bob)
    r_ = 2.0 * z
    for s_ in (1, -1):
        gfx.line_mask_draw(dst, [np.array([(cx_ - r_, cy_ - s_ * r_), (cx_ + r_, cy_ + s_ * r_)], np.float32)], OUT, width=max(1.5, 0.9 * z),
                           alpha=al, additive=False)
    mz = [P(-0.5 + 1.7 * k, 47.5 + bob + (0.9 if k % 2 else -0.4) + 0.35 * abs(k - 3.5)) for k in range(8)]
    gfx.line_mask_draw(dst, [np.array(mz, np.float32)], OUT, width=max(1.5, 0.8 * z), alpha=al, additive=False)
    jx, jy = P(10.5, 49.5 + bob)
    ui.fill_poly(dst, _blob(jx, jy, 2.6 * z, 1.6 * z, 0.0, 0, 20), hexc('#ff9fc8'), 0.7 * al, blur=0.8 * z)
    # bras de devant, tendus vers sa proie
    ax0, ay0 = P(7, 39 + bob); ax1, ay1 = P(29, 35 + bob + sway)
    gfx.line_mask_draw(dst, [np.array([(ax0, ay0), (ax1, ay1)], np.float32)], OUT, width=12.0 * z, alpha=al, additive=False)
    gfx.line_mask_draw(dst, [np.array([(ax0, ay0), (ax1, ay1)], np.float32)], BASE, width=9.5 * z, alpha=al, additive=False)
    _poly(dst, _blob(ax1, ay1, 4.6 * z, 4.2 * z, 0.08, 3.0, 28), hexc('#e2d6ff'), OUT, lw, al)


@fx('s03_bulle')
def _bulle(dst, cam, age, dur, seed, p):
    """bulle de bande dessinée au-dessus d'un membre qui s'énerve (insultes en symboles « #@%! », rien de lisible).
    p : x, y (pointe de la bulle, monde), texte, cote (+1 bulle à droite de la pointe), a, taille"""
    al = float(p.get('a', 1.0)) * min(1.0, (age + 1) / 4.0) * min(1.0, max(0.0, (dur - age) / 4.0))
    if al <= 0.01: return
    sx, sy = cam.w2s(float(p['x']), float(p['y']))
    s = cam.z / 4.0 * float(p.get('taille', 1.0)) * (1.0 + 0.25 * max(0.0, 1 - age / 5.0))
    jit = math.sin(age * 2.3 + seed) * 2.0 * s
    txt = p.get('texte', '#@%!')
    fs = int(46 * s)
    tw = ui.text_w(txt, 'bangers', fs)
    cote = p.get('cote', 1)
    w, h = tw + 34 * s, fs * 1.35
    bx0 = sx + (8 * s if cote > 0 else -8 * s - w) + jit; by1 = sy - 16 * s
    bx1, by0 = bx0 + w, by1 - h
    tail = np.array([(sx, sy), (sx + cote * 10 * s + jit, by1 - 2), (sx + cote * 24 * s + jit, by1 - 2)], np.float32)
    ui.fill_poly(dst, ui.rrect(bx0 - 3 * s, by0 - 3 * s, bx1 + 3 * s, by1 + 3 * s, 16 * s), (20, 18, 22), al)
    ui.fill_poly(dst, tail + np.array([[0, 3 * s], [0, 0], [0, 0]], np.float32), (20, 18, 22), al)
    ui.fill_poly(dst, ui.rrect(bx0, by0, bx1, by1, 14 * s), (250, 250, 252), al)
    ui.fill_poly(dst, tail, (250, 250, 252), al)
    ui.put_text(dst, txt, (bx0 + bx1) / 2, (by0 + by1) / 2, 'bangers', fs, p.get('couleur', '#d81f2a'), anchor='cm', alpha=al)


@fx('s03_emote')
def _emote(dst, cam, age, dur, seed, p):
    """réaction Discord (pastille) avec l'emote dessinée ici : un visage jaune qui tire la langue + compteur. p : x, y, a"""
    al = float(p.get('a', 1.0)) * min(1.0, (age + 1) / 5.0) * min(1.0, max(0.0, (dur - age) / 4.0))
    if al <= 0.01: return
    sx, sy = cam.w2s(float(p['x']), float(p['y']))
    s = cam.z / 4.0
    pop = 1.0 + 0.35 * max(0.0, 1 - age / 6.0)
    s *= pop
    w, h = 118 * s, 58 * s
    x0, y0 = sx - w / 2, sy - h / 2
    ui.fill_poly(dst, ui.rrect(x0, y0, x0 + w, y0 + h, h / 2), hexc('#5865f2'), al)
    ui.fill_poly(dst, ui.rrect(x0 + 3 * s, y0 + 3 * s, x0 + w - 3 * s, y0 + h - 3 * s, h / 2 - 3 * s), hexc('#3c3f71'), al)
    ex, ey, r = x0 + 32 * s, sy, 19 * s
    ui.cv2_disc(dst, ex, ey, r, hexc('#f7c02c'), al)
    ui.cv2_disc(dst, ex - 6.5 * s, ey - 5 * s, 3.0 * s, (40, 30, 30), al)
    gfx.line_mask_draw(dst, [np.array([(ex + 3 * s, ey - 7 * s), (ex + 9.5 * s, ey - 4 * s), (ex + 3 * s, ey - 1.5 * s)], np.float32)],
                       (40, 30, 30), width=max(1.5, 2.2 * s), alpha=al, additive=False)
    gfx.line_mask_draw(dst, [np.array([(ex - 9 * s, ey + 5 * s), (ex, ey + 8 * s), (ex + 9 * s, ey + 5 * s)], np.float32)],
                       (40, 30, 30), width=max(1.5, 2.2 * s), alpha=al, additive=False)
    ui.fill_poly(dst, _blob(ex + 2 * s, ey + 11 * s, 5 * s, 5.5 * s, 0.0, 0, 20), hexc('#ff5f7a'), al)
    ui.put_text(dst, '1', x0 + 84 * s, sy, 'montbold', int(34 * s), '#ffffff', anchor='cm', alpha=al)


@fx('s03_telmain')
def _telmain(dst, cam, age, dur, seed, p):
    """le téléphone de Luna, tenu dans sa main (coque lavande, écran allumé qui éclaire un peu autour). p : x, y (centre), a"""
    al = float(p.get('a', 1.0)) * min(1.0, (age + 1) / 4.0)
    if al <= 0.01: return
    cx, cy = cam.w2s(float(p['x']), float(p['y']))
    z = cam.z
    w, h = 4.2 * z, 7.2 * z
    X2._sglow(dst, cx, cy, w * 1.6, h * 1.1, _bgr('#bcd6ff'), 0.28 * al, p=1.8)
    ui.fill_poly(dst, ui.rrect(cx - w / 2 - 0.5 * z, cy - h / 2 - 0.5 * z, cx + w / 2 + 0.5 * z, cy + h / 2 + 0.5 * z, 1.2 * z), (30, 24, 30), al)
    ui.fill_poly(dst, ui.rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 1.0 * z), hexc('#b9a3e8'), al)
    ui.fill_poly(dst, ui.rrect(cx - w / 2 + 0.6 * z, cy - h / 2 + 0.7 * z, cx + w / 2 - 0.6 * z, cy + h / 2 - 0.7 * z, 0.6 * z),
                 hexc('#dfe8ff'), al)
    ui.fill_poly(dst, ui.rrect(cx - w / 2 + 0.9 * z, cy - h / 2 + 1.1 * z, cx + w / 2 - 0.9 * z, cy - h / 2 + 2.0 * z, 0.3 * z),
                 hexc('#5865f2'), al)


# ================================================================================================ interfaces
def _fade(t, dur, a=6.0, b=6.0):
    k_in = min(1.0, (t + 1) / a)
    k_out = min(1.0, max(0.0, ((dur or 10 ** 6) - t) / b))
    return max(0.0, min(k_in, k_out))


def _haut_parleur(dst, x, y, s, col, al):
    ui.fill_poly(dst, np.array([(x, y - 6 * s), (x + 7 * s, y - 6 * s), (x + 16 * s, y - 14 * s), (x + 16 * s, y + 14 * s),
                                (x + 7 * s, y + 6 * s), (x, y + 6 * s)], np.float32), hexc(col), al)
    for r_ in (10, 17):
        a = np.linspace(-0.8, 0.8, 12)
        gfx.line_mask_draw(dst, [np.stack([x + 16 * s + np.cos(a) * r_ * s, y + np.sin(a) * r_ * s], 1)], hexc(col), width=max(1.5, 3 * s),
                           alpha=al, additive=False)


def ui_vocal(dst, f, p):
    """panneau de salon vocal façon Discord : « VOCAL GÉNÉRAL », trois membres ; celui qui parle a l'anneau vert qui pulse et
    des barres de volume ; il HURLE : tout le panneau tremble. p : t, dur, cri (0..1)"""
    t = p['t']; k = _fade(t, p.get('dur'), 7.0, 6.0)
    if k <= 0.01: return
    s = 1.0
    cri = float(p.get('cri', 1.0))
    jx = math.sin(t * 2.9) * 5 * cri; jy = math.cos(t * 3.7) * 3 * cri
    x0 = W * 0.045 + jx - (1 - min(1.0, (t + 1) / 7.0)) * 80; y0 = H * 0.30 + jy
    w, h = 640 * s, 318 * s
    ui.fill_poly(dst, ui.rrect(x0 + 8, y0 + 12, x0 + w + 8, y0 + h + 12, 22 * s), (0, 0, 0), 0.40 * k)
    ui.fill_poly(dst, ui.rrect(x0, y0, x0 + w, y0 + h, 22 * s), hexc('#2b2d31'), 0.96 * k)
    ui.fill_poly(dst, ui.rrect(x0, y0, x0 + w, y0 + 74 * s, 22 * s), hexc('#1e1f22'), 0.96 * k)
    _haut_parleur(dst, x0 + 30 * s, y0 + 37 * s, s, '#b5bac1', k)
    ui.put_text(dst, 'VOCAL GÉNÉRAL', x0 + 82 * s, y0 + 37 * s, 'montbold', int(32 * s), '#f2f3f5', anchor='lm', alpha=k, spacing=1)
    rows = [('Membre inconnu', '#3ba55d', True), ('Invité', '#5865f2', False), ('Invité', '#eb459e', False)]
    for i, (nom, col, parle) in enumerate(rows):
        cy = y0 + (122 + i * 74) * s; ax = x0 + 62 * s; r = 27 * s
        if parle:
            puls = 0.5 + 0.5 * math.sin(t * 1.3)
            ui.cv2_disc(dst, ax, cy, r + 9 * s + 3 * s * puls, hexc('#23a55a'), 0.30 * k)
            ui.cv2_circle(dst, ax, cy, r + 5 * s, hexc('#23a55a'), 6 * s, k)
        ui.cv2_disc(dst, ax, cy, r, hexc(col), k)
        ui.cv2_disc(dst, ax, cy - 7 * s, 9 * s, hexc('#ffffff'), k)                                     # silhouette d'avatar
        ui.fill_poly(dst, _blob(ax, cy + 13 * s, 15 * s, 9 * s, 0.0, 0, 24), hexc('#ffffff'), k)
        ui.put_text(dst, nom, ax + 50 * s, cy, 'montbold' if parle else 'montm', int(34 * s), '#f2f3f5' if parle else '#949ba4',
                    anchor='lm', alpha=k)
        if parle:
            bx = x0 + w - 150 * s
            for j in range(7):
                hv = (10 + 26 * abs(math.sin(t * 0.9 + j * 1.7)) * (0.6 + 0.4 * cri)) * s
                ui.fill_poly(dst, ui.rrect(bx + j * 18 * s, cy - hv, bx + j * 18 * s + 9 * s, cy + hv, 4 * s), hexc('#23a55a'), k)


ui.UI['s03_vocal'] = ui_vocal

PW, PH = 600.0, 980.0


def ui_tel(dst, f, p):
    """le téléphone de Luna, plein écran : salon « compte-rendu », carte « COMPTE RENDU DU PARTENARIAT », champ où elle
    écrit le texte du battement #42 (lettre après lettre, curseur), puis « Envoyé ». p : t, dur, texte, ecrit (t du début),
    vitesse (lettres / image), envoi (t de l'envoi)"""
    t = p['t']; k = _fade(t, p.get('dur'), 9.0, 6.0)
    if k <= 0.01: return
    s = 1.0
    kin = min(1.0, (t + 1) / 9.0); kin = 1 - (1 - kin) ** 3
    cx = W * 0.5; cy = H * 0.52 + (1 - kin) * 260 + 4 * math.sin(t * 0.05)
    vo = 0.45 * k
    dst[:] = (dst.astype(np.float32) * (1 - vo)).astype(np.uint8)
    x0, y0 = cx - PW / 2 * s, cy - PH / 2 * s
    x1, y1 = x0 + PW * s, y0 + PH * s
    ui.fill_poly(dst, ui.rrect(x0 + 16, y0 + 22, x1 + 16, y1 + 22, 70 * s), (0, 0, 0), 0.5 * k, blur=8)
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y1, 70 * s), hexc('#9b86d6'), k)                         # coque lavande
    ui.fill_poly(dst, ui.rrect(x0 + 7, y0 + 7, x1 - 7, y1 - 7, 64 * s), hexc('#141418'), k)
    sx0, sy0, sx1, sy1 = x0 + 24 * s, y0 + 24 * s, x1 - 24 * s, y1 - 24 * s
    ui.fill_poly(dst, ui.rrect(sx0, sy0, sx1, sy1, 48 * s), hexc('#313338'), k)
    ui.put_text(dst, '18:07', sx0 + 46 * s, sy0 + 34 * s, 'montbold', int(26 * s), '#ffffff', anchor='lm', alpha=k)
    ui.fill_poly(dst, ui.rrect(cx - 70 * s, sy0 + 14 * s, cx + 70 * s, sy0 + 46 * s, 16 * s), (8, 8, 10), k)
    # barre du salon
    ui.fill_poly(dst, np.array([(sx0, sy0 + 70 * s), (sx1, sy0 + 70 * s), (sx1, sy0 + 150 * s), (sx0, sy0 + 150 * s)], np.float32),
                 hexc('#2b2d31'), k)
    ui.put_text(dst, '#', sx0 + 40 * s, sy0 + 110 * s, 'montbold', int(44 * s), '#80848e', anchor='lm', alpha=k)
    ui.put_text(dst, 'compte-rendu', sx0 + 80 * s, sy0 + 110 * s, 'montbold', int(34 * s), '#f2f3f5', anchor='lm', alpha=k)
    # message de Luna
    ay = sy0 + 220 * s
    ui.cv2_disc(dst, sx0 + 62 * s, ay, 32 * s, hexc('#a35bd6'), k)
    ui.put_text(dst, 'L', sx0 + 62 * s, ay, 'montbold', int(36 * s), '#ffffff', anchor='cm', alpha=k)
    ui.put_text(dst, 'Luna', sx0 + 112 * s, ay - 14 * s, 'montbold', int(32 * s), '#d18cff', anchor='lm', alpha=k)
    ui.put_text(dst, "Aujourd'hui", sx0 + 200 * s, ay - 12 * s, 'montm', int(22 * s), '#949ba4', anchor='lm', alpha=k)
    # carte du compte rendu
    cx0, cy0, cx1, cy1 = sx0 + 34 * s, ay + 40 * s, sx1 - 30 * s, ay + 440 * s
    ui.fill_poly(dst, ui.rrect(cx0, cy0, cx1, cy1, 14 * s), hexc('#2b2d31'), k)
    ui.fill_poly(dst, ui.rrect(cx0, cy0, cx0 + 10 * s, cy1, 5 * s), hexc('#f0b232'), k)
    ui.put_text(dst, 'COMPTE RENDU', cx0 + 34 * s, cy0 + 36 * s, 'montbold', int(30 * s), '#f0b232', anchor='lm', alpha=k, spacing=2)
    ui.put_text(dst, 'DU PARTENARIAT', cx0 + 34 * s, cy0 + 74 * s, 'montbold', int(30 * s), '#f0b232', anchor='lm', alpha=k, spacing=2)
    # champ de saisie : le texte du script (#42), lettre après lettre
    txt = p.get('texte', '')
    n = int(max(0.0, (t - p.get('ecrit', 0)) * p.get('vitesse', 0.5)))
    vu = txt[:n]
    fx0, fy0, fx1, fy1 = cx0 + 30 * s, cy0 + 120 * s, cx1 - 26 * s, cy1 - 110 * s
    ui.fill_poly(dst, ui.rrect(fx0, fy0, fx1, fy1, 10 * s), hexc('#1e1f22'), k)
    fs = int(40 * s)
    lignes = ui.wrap(vu, 'montbold', fs, fx1 - fx0 - 40 * s) if vu else ['']
    yy = fy0 + 30 * s
    for ln in lignes:
        ui.put_text(dst, ln, fx0 + 22 * s, yy, 'montbold', fs, '#ffffff', alpha=k)
        yy += fs * 1.3
    env = p.get('envoi')
    if (env is None or t < env) and (int(t / 10) % 2 == 0 or n < len(txt)):
        lx = fx0 + 22 * s + (ui.text_w(lignes[-1], 'montbold', fs) if lignes[-1] else 0) + 4 * s
        ly = yy - fs * 1.3
        ui.fill_poly(dst, np.array([(lx, ly + 2), (lx + 4 * s, ly + 2), (lx + 4 * s, ly + fs * 1.1), (lx, ly + fs * 1.1)], np.float32),
                     hexc('#ffffff'), k)
    # bouton / statut
    bx0, by0, bx1, by1 = cx1 - 240 * s, cy1 - 84 * s, cx1 - 26 * s, cy1 - 28 * s
    if env is not None and t >= env:
        u = min(1.0, (t - env) / 6.0)
        ui.fill_poly(dst, ui.rrect(bx0, by0, bx1, by1, 12 * s), hexc('#23a55a'), k)
        ui.put_text(dst, 'Envoyé', (bx0 + bx1) / 2 + 14 * s, (by0 + by1) / 2, 'montbold', int(30 * s), '#ffffff', anchor='cm', alpha=k)
        ccx, ccy = bx0 + 30 * s, (by0 + by1) / 2
        gfx.line_mask_draw(dst, [np.array([(ccx - 9 * s, ccy), (ccx - 2 * s, ccy + 8 * s), (ccx + 11 * s, ccy - 9 * s)], np.float32)],
                           (255, 255, 255), width=max(2.0, 5 * s), alpha=k * u, additive=False)
        if t - env < 10:
            ui.cv2_circle(dst, (bx0 + bx1) / 2, (by0 + by1) / 2, 60 * s + 90 * s * u, (255, 255, 255), 4 * s, k * (1 - u) * 0.8)
    else:
        ui.fill_poly(dst, ui.rrect(bx0, by0, bx1, by1, 12 * s), hexc('#5865f2'), k)
        ui.put_text(dst, 'Envoyer', (bx0 + bx1) / 2, (by0 + by1) / 2, 'montbold', int(30 * s), '#ffffff', anchor='cm', alpha=k)
    ui.fill_poly(dst, np.array([(x0 + 24, y0 + 90), (x0 + 220, y0 + 24), (x0 + 330, y0 + 24), (x0 + 24, y0 + 430)], np.float32),
                 (255, 255, 255), 0.035 * k)


ui.UI['s03_tel'] = ui_tel


# ================================================================================================ musique montée
def musique_montee(segs, n_images):
    """wav 48 kHz stéréo : morceaux (début dans la scène (s), début dans le morceau (s), longueur (s), fondu d'entrée,
    fondu de sortie) — un fondu de sortie de 0,012 s = coupe NETTE (sans clic)"""
    d = os.path.join(paths.ROOT, 'work', 's03'); os.makedirs(d, exist_ok=True)
    cle = '_'.join('%.2f-%.2f-%.2f-%.3f' % (t0, s0, ln, fo) for t0, s0, ln, _, fo in segs)
    nom = 'sour_s03_' + hashlib.md5(('%s|%d' % (cle, n_images)).encode()).hexdigest()[:8]
    p = os.path.join(d, nom + '.wav')
    if not os.path.exists(p):
        import librosa, soundfile
        for old in glob.glob(os.path.join(d, 'sour_s03_*.wav')) + glob.glob(os.path.join(kit.WORK, 'musique', 'sour_s03_*_48k.wav')):
            os.remove(old)
        y, sr = librosa.load(os.path.join(paths.ROOT, MP3), sr=48000, mono=False)
        if y.ndim == 1: y = np.stack([y, y])
        out = np.zeros((2, int((n_images / 30.0 + 2.0) * sr)), np.float32)
        for t0, s0, ln, fi, fo in segs:
            a = int(s0 * sr); b = min(y.shape[1], int((s0 + ln) * sr))
            if b <= a: continue
            seg = y[:, a:b].copy(); n = seg.shape[1]
            env = np.ones(n, np.float32)
            if fi > 0: m = min(n, int(fi * sr)); env[:m] = np.sin(np.linspace(0, 1, m) * np.pi / 2)
            if fo > 0: m = min(n, int(fo * sr)); env[n - m:] *= np.cos(np.linspace(0, 1, m) * np.pi / 2)
            o = int(t0 * sr)
            m = min(n, out.shape[1] - o)
            if m > 0: out[:, o:o + m] += seg[:, :m] * env[:m]
        soundfile.write(p, out.T, sr, subtype='FLOAT')
    return p


FIN_MORCEAU = 87.45          # dernier accord du morceau (mesuré : pic de sonie à 87,4 s, silence après 88 s)
# raccord mesuré dans le morceau (chroma + timbre synchronisés sur les temps) : 80,25 s -> 15,91 s (même passage, un tour plus tôt)
SAUT, RETOUR, XF = 80.25, 15.91, 0.3


def morceaux(t0, s0, ln, fi, fo):
    """musique de t0 (s, scène) pendant ln (s) à partir de s0 (s, morceau), sans jamais atteindre la fin du morceau : au raccord
    SAUT on repart à RETOUR (fondu enchaîné XF). -> (segments, position atteinte dans le morceau)"""
    out, src, t, reste = [], s0, t0, ln
    while True:
        if src + reste <= SAUT + XF / 2:
            out.append((t, src, reste, fi if not out else XF, fo)); return out, src + reste
        lg = SAUT + XF / 2 - src
        out.append((t, src, lg, fi if not out else XF, XF))
        t += lg - XF; reste -= lg - XF; src = RETOUR - XF / 2


# ================================================================================================ la scène
def build(duree=150.0, final=False):
    D, S = kit.scene(duree, vue='r2:espace', lumiere='espace')
    F = film2.Film(D, 3)
    L = F.acteur('Luna', x=-170.0, face=1, pose='neutre_bras_croises')
    I = F.acteur('Ink', x=-212.0, face=1, d=4.0, pose='neutre')
    M = F.acteur('Modérateur', x=200.0, face=-1, d=6.0, cle='sasaki', pose='neutre_profil'); M.skin = 's03_modo'
    FO = F.acteur('Fondateur', x=XM, face=-1, d=6.0, cle='evan_alt', pose='bras_croises'); FO.skin = 's03_fond'
    DR = kit.acteur(D, 'erzo', XD, -1, 12.0, 'gene_se_gratte_la_tete'); DR.skin = 's03_drague'        # le dragueur (membre)
    HU = kit.acteur(D, 'erzo', 912.0, -1, 10.0, 'explique_bras_ouverts'); HU.skin = 's03_hurle'        # il hurle dans le vocal
    HU.y = 96.0; HU.shadow = False
    FU = kit.acteur(D, 'evan', 300.0, -1, 80.0, 'neutre_profil'); FU.skin = 's03_fuit'                 # poursuivi par la peluche
    RA = kit.acteur(D, 'sasaki', 0.0, -1, -16.0, 'accroupi_attend'); RA.skin = 's03_rampe'              # à quatre pattes
    M1 = kit.acteur(D, 'evan_alt', -470.0, 1, 112.0, 'crie_en_gesticulant'); M1.skin = 's03_m1'          # la dispute
    M2 = kit.acteur(D, 'erzo', -420.0, -1, 116.0, 'colere_garde_face'); M2.skin = 's03_m2'
    M3 = kit.acteur(D, 'evan', -510.0, 1, 108.0, 'pointe_du_doigt_defi_de_face'); M3.skin = 's03_m3'
    E1 = kit.acteur(D, 'sasaki', 140.0, -1, 160.0, 'assis_detendu'); E1.skin = 's03_e1'                   # figurants du fond
    E2 = kit.acteur(D, 'evan', 330.0, -1, 150.0, 'neutre_de_face'); E2.skin = 's03_e2'
    POPPY = (M, FO, DR, HU, FU, RA, M1, M2, M3, E1, E2)
    for a in POPPY: a.visible = False
    TOUS = (L, I) + POPPY
    st = dict(leve=[], caches=[])
    lieu = dict(v='espace')

    # ---------------------------------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def tache(gen): return kit.maintenant(D, gen)

    def plus_tard(n, fn):
        def g():
            yield n
            fn()
        return D.go(g())

    def garde(e):
        e['keep'] = True
        return e

    def pas(n, vol=0.20, tous_les=12, nom='combat/pas/pas_baskets_0%d'):
        def g():
            for k in range(max(1, n // tous_les)):
                son(nom % (1 + k % 4), vol)
                yield tous_les
        return D.go(g())

    def marche(a, x1, vit=1.5, anim='marche', fps=None, vol=0.2, fin=None):
        a.visible = True
        a.face = 1 if x1 >= a.x else -1
        a.play(anim, fps=fps, loop='loop')
        dur = max(4, int(abs(x1 - a.x) / vit))
        if vol: pas(dur, vol)
        yield from D.move(a, x=x1, dur=dur, e='lin')
        if fin: a.pose(fin)

    # ---------------------------------------------------------------------------------------- cadrages
    def tous():
        for a in st['caches']: a.visible = True
        st['caches'] = []

    def seul(*garde_):
        for a in TOUS:
            if a not in garde_ and a.visible:
                a.visible = False; st['caches'].append(a)

    def retablir():
        for a, y0, sh0 in st['leve']: a.y = y0; a.shadow = sh0
        st['leve'] = []
        kit._annule_triche(D); tous()

    def gros(a, taille=1.05, duree=None, pousse=1.03, cote='auto', tete=0.11, fixe=False, label=None):
        """gros plan cadré sur l'image AFFICHÉE : taille = part de la hauteur d'image prise par le perso"""
        retablir()
        h = kit.hauteur_debout(a)
        top = kit.bbox(a)[3]; hp = max(6.0, top - a.y)
        z = taille * H / hp
        seul(*[b for b in TOUS if b.d >= a.d - 2.0])
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - top) * z / H, hc=a.y + 0.8 * hp, cote=cote, duree=duree,
                             pousse=1.0 if fixe else pousse, label=label)

    def tete(a, nom, taille=0.82, duree=None, pousse=1.02, fixe=False, tete_=0.20, label=None):
        """très gros plan sur une TÊTE seule (poses « tete_* » de Luna) : la tête est remontée à sa hauteur debout (sans ombre)
        et cadrée, sous-titre à l'écart"""
        retablir()
        a.pose(nom)
        h = kit.hauteur_debout(a)
        x0, x1, y0, y1 = kit.bbox(a); hp = y1 - y0
        st['leve'].append((a, a.y, a.shadow))
        a.y = a.y + max(0.0, h - y1); a.shadow = False       # (la pose « tête » est déjà ancrée à hauteur de tête)
        x0, x1, y0, y1 = kit.bbox(a); top = y1
        z = taille * H / hp
        seul(*[b for b in TOUS if b.d >= a.d - 2.0])
        sx = 0.36 if a.face > 0 else 0.64
        D.kit['sx_parle'] = sx; D.kit['cadre'] = a
        return kit._coupe(D, 'gros', label or 'tete', (x0 + x1) / 2 - (sx - 0.5) * W / z, top - (0.5 - tete_) * H / z, z, top - hp * 0.35,
                          duree, True, 1.0 if fixe else pousse)

    def deux(a, b, duree=None, pousse=1.03, label=None, remplir=0.8):
        retablir()
        return kit.plan_a_deux(D, a, b, duree=duree, pousse=pousse, label=label, remplir=remplir)

    def groupe(*acts, duree=None, pousse=1.025, label=None, marge=0.12):
        retablir()
        return kit.plan_groupe(D, *acts, duree=duree, pousse=pousse, label=label, marge=marge)

    def large(cx, z, duree=None, pousse=1.03, label=None, pieds=0.8, hc=30.0):
        retablir()
        return kit.plan_large(D, cx, z=z, pieds=pieds, hc=hc, duree=duree, pousse=pousse, label=label)

    def champ(parle, ecoute, taille=0.95, duree=None):
        retablir()
        return kit.champ(D, parle, ecoute, z=taille * H / kit.hauteur_debout(parle), duree=duree)

    def dit(i, a, pose=None, plan=None, attente=6, **kw):
        """réplique #i de a ; plan = fonction de cadrage appelée avant (ou None : on garde le plan)"""
        if pose: a.pose(pose)
        if plan: plan()
        if attente: yield attente
        yield from F.L(i, acteur=a, **kw)

    # ---------------------------------------------------------------------------------------- ambiance
    def ambiance():
        cur = None; t = 0; evs = []
        while True:
            if lieu['v'] != cur:
                for e in evs:
                    e['dur'] = max(0.3, (D.f - e['f']) / 30.0 + 0.3); e['fo'] = 0.25
                evs = []; cur = lieu['v']; t = 0
            if t == 0:
                if cur == 'espace':
                    evs = [son('tech/propulseurs/grondement_grave_continu_02', 0.22, dur=24.0, fi=1.0, fo=1.0),
                           son('ambiance/vent/vent_sifflement_interieur_01', 0.07, dur=24.0, fi=1.5, fo=1.5)]
                elif cur == 'usine':
                    evs = [son('ambiance/interieur/bourdonnement_piece_01', 0.30, dur=24.0, fi=0.4, fo=1.0),
                           son('tech/machines/serveur_nas_en_marche_01', 0.12, dur=24.0, fi=0.4, fo=1.0),
                           son('ambiance/foule/murmure_foule_interieur_01', 0.10, dur=24.0, fi=0.6, fo=1.0)]
            if cur == 'usine' and t % 330 == 160:
                son('tech/servos/moteur_pas_a_pas_0%d' % (1 + (t // 330) % 3), 0.05, dur=3.0, fi=0.3, fo=0.8)
            t += 1
            if t >= 22 * 30: t = 0
            yield 1

    def portail(x, ouvre=24, sons=True, h=52.0):
        po = garde(D.fx('s03_portail', 100000, 'under', x=x, h=h, l=17.0, ouvre=ouvre))
        if sons:
            son('puissance/teleportation/magie_resonance_01', 0.36, fo=2.5)
            son('puissance/vent/rafale_02', 0.20)
        return po

    def ferme(po, fe=18):
        age = D.f - po['t0']
        D.fx_set(po, ferme_a=age, ferme=fe)
        po['dur'] = age + fe + 14
        son('puissance/vent/aspiration_02', 0.30)
        plus_tard(fe - 3, lambda: son('puissance/teleportation/disparition_pop_06', 0.42))

    def entre(a, po, x_po, vit=2.4, anim='marche', fps=None):
        """a marche jusqu'au portail et s'y efface (anneau dessiné devant lui)"""
        a.face = 1 if x_po >= a.x else -1
        a.play(anim, fps=fps, loop='loop')
        dur = max(4, int(abs(x_po - a.x) / vit))
        pas(dur, 0.18)
        yield from D.move(a, x=x_po - a.face * 6.0, dur=dur, e='lin')
        ann = D.fx('s03_portail', 16, 'over', x=x_po, h=52.0, l=17.0, ouvre=1, mode='anneau', a=0.85)
        son('puissance/teleportation/teleport_whoosh_01', 0.45, at=a)
        for k in range(8):
            a.x += a.face * 1.2; a.alpha = max(0.0, 1 - (k + 1) / 8.0)
            yield 1
        a.visible = False; a.alpha = 1.0
        return ann

    def sort(a, x0, x1, vit=1.6, anim='marche', fin=None):
        """a sort du portail (apparaît en fondu) et fait quelques pas"""
        a.visible = True; a.x = x0; a.alpha = 0.0
        a.face = 1 if x1 >= x0 else -1
        a.play(anim, loop='loop')
        son('puissance/teleportation/teleport_whoosh_02', 0.40, at=a)
        dur = max(6, int(abs(x1 - x0) / vit))
        pas(dur, 0.18)

        def fondu():
            for k in range(8):
                a.alpha = (k + 1) / 8.0
                yield 1
        tache(fondu())
        yield from D.move(a, x=x1, dur=dur, e='out')
        if fin: a.pose(fin)

    def pose_usine():
        decor2.pose(D, 'poppy', lumiere='normal', etat='normal', garde=False)
        lieu['v'] = 'usine'

    def pose_espace():
        decor2.pose(D, 'espace', lumiere='espace', etat='normal', garde=False)
        lieu['v'] = 'espace'

    # ---------------------------------------------------------------------------------------- l'action
    def main():
        D.go(ambiance(), 'real')
        # ============================================================ A. ESPACE : #0 le portail, #1–2
        D.mark('debut')
        po = portail(40.0, ouvre=30)
        large(-70.0, 3.3, duree=200, pousse=1.05, label='#0 espace : Luna et Ink vers le portail')
        tache(marche(I, -78.0, vit=1.45, fin='neutre'))
        yield from marche(L, -36.0, vit=1.45, fin='neutre_bras_croises')
        yield 12
        L.face = -1; I.face = 1
        L.pose('index_leve')
        champ(L, I, taille=1.0)
        yield 8
        yield from F.L(1, acteur=L, pose='index_leve', apres='neutre_bras_croises')
        champ(I, L, taille=1.0)
        yield 6
        yield from F.L(2, acteur=I, pose='neutre')
        yield 10
        large(-20.0, 3.6, duree=110, pousse=1.04, label='#0 ils traversent le portail')
        L.face = 1
        yield 8
        tache(entre(L, po, 40.0, vit=2.0))
        yield 16
        yield from entre(I, po, 40.0, vit=2.0)
        yield 6
        ferme(po, 16)
        yield 20

        # ============================================================ B. L'USINE
        pose_usine()
        for a in (L, I): a.visible = False
        po = portail(-1110.0, ouvre=16, h=54.0)
        large(-1010.0, 2.7, duree=150, pousse=1.04, pieds=0.78, label='#0 arrivée : hall d\'accueil, « BIENVENUE ! »')
        yield 14
        tache(sort(L, -1108.0, -1040.0, fin='neutre_bras_croises'))
        yield 12
        yield from sort(I, -1108.0, -1080.0, fin='neutre')
        yield 8
        ferme(po, 16)
        yield 34
        # le grand hall : ils entrent (l'ambiance étonnamment joyeuse)
        L.x, I.x = XL - 190.0, XI - 200.0
        L.visible = I.visible = True
        for a in (E1, E2): a.visible = True
        large(-230.0, 2.25, duree=170, pousse=1.06, pieds=0.84, label='#0 le grand hall de l\'usine de jouets')
        tache(marche(I, XI, vit=1.7, fin='neutre'))
        yield from marche(L, XL, vit=1.7, fin='neutre_bras_croises')
        yield 20

        # ============================================================ #3 : la peluche géante poursuit un membre
        D.mark('chasse')
        large(-250.0, 3.0, duree=170, pousse=1.03, pieds=0.84, label='#3 la peluche géante poursuit un membre')
        FU.visible = True; FU.x = 130.0; FU.d = 70.0; FU.face = -1
        FU.play('court', loop='loop', fps=16)
        pel = garde(D.fx('s03_peluche', 100000, 'under', x=215.0, d=88.0, face=-1, court=1.0))
        son('ambiance/pas/pas_rapides_beton_01', 0.45, dur=4.5, fo=0.6)
        son('combat/whoosh/whoosh_moyen_04', 0.30)

        def poursuite():
            for i in range(150):
                FU.x -= 7.2
                px = 215.0 - 7.0 * i
                D.fx_set(pel, x=px)
                if i % 9 == 0: son('combat/pas/pas_dur_0%d' % (1 + (i // 9) % 4), 0.30, rate=0.78)
                if i == 34: son('ambiance/rires/rire_enfant_chatouilles_01', 0.16, dur=2.5, fo=0.8)
                if i == 46:
                    L.face = -1
                if i == 54:
                    I.face = -1
                yield 1
            FU.visible = False
            pel['dur'] = D.f - pel['t0']
        tache(poursuite())
        yield 158

        # ============================================================ #4 : un membre hurle dans le vocal (balcon)
        L.face = I.face = 1
        HU.visible = True
        retablir()
        z = 5.0
        D.kit['sx_parle'] = 0.64; D.kit['cadre'] = HU
        kit._coupe(D, 'gros', '#4 le vocal hurle (balcon du vocal)', 975.0, 140.0, z, 104.0, 120, True, 1.05)
        yield 8
        D.ui('s03_vocal', F.duree(4) + 14, cri=1.0)
        son('tech/glitch/larsen_megaphone_01', 0.16, dur=1.2, fo=0.4)
        D.cam.shake(5.0, 30)
        yield from F.L(4, acteur=HU, pos='cri', vol=1.0)
        HU.visible = False

        # ============================================================ #5 : un membre traverse l'écran à quatre pattes
        RA.visible = True; RA.x = XI + 80.0; RA.d = -16.0; RA.face = -1
        RA.play('accroupi_attend', loop='loop')
        deux(L, I, duree=150, pousse=1.03, label='#5 un membre traverse à quatre pattes')
        son('combat/chutes/glissade_legere_02', 0.18)

        def rampe():
            for i in range(140):
                RA.x -= 1.05
                RA.y = 0.6 * abs(math.sin(i * 0.33))
                if i % 22 == 0: son('ambiance/pas/pas_couloir_sol_plastique_01', 0.10, dur=0.6)
                if i == 60: I.face = -1
                if i == 80: L.face = -1
                yield 1
            RA.visible = False
        tache(rampe())
        yield 146

        # ============================================================ #6–8 : silences gênants (plans fixes, musique coupée net)
        D.mark('cut6')
        L.face = 1; I.face = -1
        tete(L, 'tete_profil_yeux_en_points', fixe=True, label='#6 silence gênant : Luna')
        yield 14
        yield from F.L(6, acteur=L, pause=26)
        gros(I, 1.05, fixe=True, label='#7 silence gênant : Ink')
        I.pose('blase')
        yield 14
        yield from F.L(7, acteur=I, pause=26)
        L.pose('blasee_yeux_mi_clos')
        gros(L, 1.05, pousse=1.02, label='#8 « On vient d\'arriver. »')
        yield 10
        yield from F.L(8, acteur=L, pose='blasee_yeux_mi_clos')
        yield 6

        # ============================================================ #9–16 : le Modérateur
        D.mark('m9')
        I.face = 1; L.face = 1
        L.pose('neutre_bras_croises'); I.pose('neutre')
        M.visible = True; M.x = XM + 120.0; M.d = 6.0
        large(-250.0, 3.4, duree=150, pousse=1.03, pieds=0.84, label='#9 un modérateur s\'approche')
        yield from marche(M, XM, vit=1.4, vol=0.18, fin='neutre_profil')
        M.face = -1
        groupe(L, I, M, duree=200, label='#10 le modérateur')
        M.play('salue_de_la_main', loop='once')
        son('tech/notifications/ding_instrument_01', 0.20)
        yield 10
        yield from F.L(10, acteur=M, apres='de_face_parle')
        yield from dit(11, L, pose='parle_bras_croises', plan=lambda: champ(L, M, taille=0.95), attente=4)
        L.pose('neutre_bras_croises')
        M.pose('explique_main_tendue')
        champ(M, L, taille=0.95)
        yield 6
        for k, v in enumerate(F.L(12, acteur=M, pose='explique_main_tendue', apres='idee_index_leve_parle')):
            yield v
            if k == 0:                                  # réplique longue : second carton sur un autre plan
                M.pose('idee_index_leve_parle')
                deux(L, M, duree=200, pousse=1.03, label='#12 (suite)')
        I.pose('blase')
        gros(I, 1.0)
        yield 10
        yield from F.L(13, acteur=I, pose='mains_ouvertes', apres='blase')
        M.pose('de_face_parle')
        gros(M, 1.0)
        yield 6
        yield from F.L(14, acteur=M, pose='de_face_parle')
        # #15 Luna regarde Ink (le modérateur repart)
        deux(L, I, duree=90, pousse=1.02, label='#15 Luna regarde Ink')
        L.pose('blasee_yeux_mi_clos')
        tache(marche(M, 260.0, vit=1.6, vol=0.12))
        yield 16
        I.face = -1; I.pose('blase')
        yield 40
        L.pose('facepalm')
        gros(L, 1.0, pousse=1.025, label='#16 « Dis-moi que j\'ai mal entendu. »')
        yield 8
        yield from F.L(16, acteur=L, pose='facepalm', apres='blasee_yeux_mi_clos')
        M.visible = False

        # ============================================================ #17–24 : le dragueur, la télékinésie
        deux(L, I, duree=140, pousse=1.03, remplir=0.72, label='#17 un membre apparaît derrière Ink')
        yield 18
        DR.visible = True; DR.x = XD; DR.d = 12.0; DR.face = -1; DR.pose('gene_se_gratte_la_tete')
        DR.y = 6.0
        tache(D.move(DR, y=0.0, dur=6, e='out'))
        son('puissance/teleportation/disparition_pop_02', 0.40, at=DR)
        yield 22
        L.pose('bras_croises_mefiante')
        DR.pose('gene_se_gratte_la_tete')
        champ(DR, I, taille=0.9)
        yield 6
        yield from F.L(18, acteur=DR, pose='gene_se_gratte_la_tete')
        I.face = 1; I.pose('blase')
        champ(I, DR, taille=0.95)
        yield 10
        yield from F.L(19, acteur=I, pose='blase')
        champ(DR, I, taille=0.9)
        yield 4
        yield from F.L(20, acteur=DR, pose='explique_bras_ouverts', apres='gene_se_gratte_la_tete')
        champ(I, DR, taille=0.95)
        yield 4
        yield from F.L(21, acteur=I, pose='yeux_fermes', apres='blase')
        champ(DR, I, taille=0.9)
        yield 4
        yield from F.L(22, acteur=DR, pose='ouvre_un_oeil', apres='ouvre_un_oeil')
        yield 8
        # #23 : Ink le soulève avec sa télékinésie et le dépose de l'autre côté de la salle
        D.mark('tk')
        deux(I, DR, duree=60, pousse=1.04, remplir=0.62, label='#23 télékinésie')
        I.play('psychokinese_tend_la_main', loop='once', fps=10)
        yield 8
        I.pose('souleve')
        S.rim(DR, CYAN, amt=0.95, light=None, width=1, halo=0.9)
        DR.pose('peur_tombe_a_la_renverse')
        hx, hy = I.x + 13.0, I.y + 20.0
        D.fx('r_trainee', 8, 'over', x=hx, y=hy, x2=DR.x, y2=DR.y + 16.0, l=5.0, couleur='cyan', alpha=0.55)
        D.fx('r_eclair', 9, 'over', x=DR.x, y=DR.y + 16.0, r=16, n=3, couleur='cyan')
        son('puissance/teleportation/magie_resonance_02', 0.45, at=DR)
        aura = son('puissance/charge/aura_02', 0.26, dur=5.5, fi=0.2, fo=1.0)
        lu = garde(D.fx('r_lueur', 100000, 'over', x=DR.x, y=DR.y + 16.0, r=26, couleur='cyan', intensite=0.55, pulsation=0.4))

        def tk():
            x0, d0 = DR.x, DR.d
            # 1) il décolle (tremble, arcs cyan)
            for i in range(26):
                DR.y = 30.0 * (1 - (1 - (i + 1) / 26.0) ** 2); DR.jit = 0.7
                D.fx_set(lu, x=DR.x, y=DR.y + 16.0)
                if i % 9 == 4: D.fx('r_eclair', 6, 'over', x=DR.x, y=DR.y + 16.0, r=15, n=2, couleur='cyan')
                decor2.lumiere(D, DR.x, DR.y + 16.0, CYAN, 0.7, 70.0, 3)
                yield 1
            # 2) traversée de la salle
            n = 96
            for i in range(n):
                u = (i + 1) / float(n); k = u * u * (3 - 2 * u)
                DR.x = x0 + (DEPOSE[0] - x0) * k
                DR.d = d0 + (DEPOSE[1] - d0) * k
                DR.y = 30.0 + 36.0 * math.sin(math.pi * u); DR.jit = 0.5
                D.fx_set(lu, x=DR.x, y=DR.y + 16.0)
                if i % 12 == 6: D.fx('r_eclair', 6, 'over', x=DR.x, y=DR.y + 16.0, r=15, n=2, couleur='cyan')
                decor2.lumiere(D, DR.x, DR.y + 16.0, CYAN, 0.6, 70.0, 3)
                yield 1
            # 3) posé (pas lâché) de l'autre côté
            for i in range(20):
                DR.y = 30.0 * (1 - (i + 1) / 20.0) ** 1.5; DR.jit = 0.3
                D.fx_set(lu, x=DR.x, y=DR.y + 16.0)
                yield 1
            DR.y = 0.0; DR.jit = 0.0
            DR.pose('choque_assis')
            S.rim(DR, None)
            lu['dur'] = D.f - lu['t0'] + 6
            son('combat/chutes/chute_legere_01', 0.32, at=DR)
            D.fx('r_poussiere', 26, 'under', x=DR.x, y=0.0, d=DR.d, n=5, taille=5.0, couleur='blanche')
            decor2.choc(D, DR.x, 0.0, 0.15)
        tache(tk())
        yield 18
        # plan large qui suit le vol (de la gauche du hall vers la droite)
        retablir()
        z = 2.5
        kit._coupe(D, 'large', '#23 il le dépose de l\'autre côté de la salle', -60.0, (0.84 - 0.5) * H / z, z, 30.0, 10, False, 1.0)
        D.cam.to(110, 'io', cx=330.0)
        yield 118
        I.pose('neutre')
        gros(I, 1.0, pousse=1.025, label='#24 « Très sûr. »')
        yield 10
        yield from F.L(24, acteur=I, pose='neutre')
        yield 6

        # ============================================================ #25–34 : le Fondateur
        D.mark('fondateur')
        DR.visible = False
        deux(L, I, duree=80, pousse=1.02, label='#25 des pas : le fondateur arrive')
        L.pose('neutre_bras_croises'); I.pose('neutre')
        pas(60, 0.24, 15, 'combat/pas/pas_dur_0%d')
        yield 36
        L.face = I.face = 1
        yield 26
        FO.visible = True; FO.x = XM; FO.face = -1; FO.pose('bras_croises')
        retablir()
        h = kit.hauteur_debout(FO)
        z = 0.95 * H / h
        D.kit['sx_parle'] = 0.64; D.kit['cadre'] = FO
        kit._coupe(D, 'gros', '#25 le fondateur (contre-plongée)', FO.x - (0.64 - 0.5) * W / z, h * 0.52, z, 6.0, 90, True, 1.06)
        son('tech/notifications/cloche_bronze_01', 0.16)
        yield 30
        yield from F.L(26, acteur=FO, pose='bras_croises')
        yield from dit(27, L, pose='parle_bras_croises', plan=lambda: champ(L, FO, taille=0.95), attente=4)
        L.pose('neutre_bras_croises')
        champ(FO, L, taille=0.95)
        yield 4
        yield from F.L(28, acteur=FO, geste='detourne_la_tete_hautain', fps=10, apres='sourire_malicieux')
        yield from dit(29, L, pose='bras_croises_agacee', plan=lambda: champ(L, FO, taille=0.95), attente=4)
        champ(FO, L, taille=0.95)
        yield 4
        yield from F.L(30, acteur=FO, pose='sourire_malicieux')
        I.pose('reflexion')
        gros(I, 1.0)
        yield 8
        yield from F.L(31, acteur=I, pose='reflexion', apres='neutre')
        FO.pose('sourire_mains_jointes')
        gros(FO, 1.0)
        yield 6
        yield from F.L(32, acteur=FO, pose='sourire_mains_jointes')
        # #33 long silence : plans fixes, un grillon
        D.mark('cut33')
        tete(L, 'tete_profil_blasee_traits', fixe=True, label='#33 long silence : Luna')
        yield 40
        son('ambiance/nuit/grillon_seul_01', 0.50, dur=4.5, fi=0.1, fo=1.0)
        I.pose('yeux_fermes')
        gros(I, 1.0, fixe=True, label='#33 long silence : Ink')
        yield 42
        gros(FO, 1.0, fixe=True, label='#33 long silence : le fondateur sourit')
        yield 40
        L.pose('neutre_bras_croises')
        groupe(L, I, FO, duree=60, pousse=1.0, label='#33 long silence : les trois')
        yield 50
        L.pose('parle_bras_croises')
        gros(L, 1.0, pousse=1.02, label='#34 « On va réfléchir. »')
        yield 6
        yield from F.L(34, acteur=L, pose='parle_bras_croises', apres='neutre_bras_croises')

        # ============================================================ #35–37 : la dispute, le marteau, le portail
        D.mark('m35')
        for a in (M1, M2, M3): a.visible = True
        M.visible = True; M.x = -350.0; M.d = 118.0; M.face = -1; M.pose('neutre_profil')
        I.pose('neutre'); L.pose('neutre_bras_croises')
        large(-380.0, 3.3, duree=200, pousse=1.04, pieds=0.84, label='#35 une dispute éclate derrière eux')
        son('ambiance/foule_reactions/foule_cris_01', 0.38, dur=7.0, fi=0.2, fo=1.0)
        garde(D.fx('s03_emote', 200, 'over', x=-420.0, y=46.0, d=116.0))
        b1 = garde(D.fx('s03_bulle', 160, 'over', x=-468.0, y=36.0, d=112.0, texte='#@%!', cote=-1, delay=10))
        b2 = garde(D.fx('s03_bulle', 150, 'over', x=-506.0, y=34.0, d=108.0, texte='&$#!!', cote=-1, delay=26))
        b3 = garde(D.fx('s03_bulle', 140, 'over', x=-418.0, y=40.0, d=116.0, texte='%@#?!', cote=1, delay=40, couleur='#b0127a'))

        def gesticule():
            seq = [(M1, 'crie_en_gesticulant'), (M2, 'parle_bouche_ouverte'), (M3, 'agite_l_index'), (M2, 'colere_garde_face'),
                   (M1, 'crie_en_gesticulant'), (M3, 'pointe_du_doigt_defi_de_face')]
            for a, ps in seq:
                a.pose(ps); a.jit = 0.5
                yield 14
            for a in (M1, M2, M3): a.jit = 0.0
        tache(gesticule())
        yield 26
        L.face = -1; I.face = -1
        yield 34
        # le modérateur sort son marteau de bannissement
        M.play('coup_de_marteau', loop='once', fps=12)
        son('combat/whoosh/whoosh_lourd_03', 0.40, at=M)
        an = M.sh.anim('coup_de_marteau')
        n_imp = int(round(8 * 30.0 / 12.0))

        def frappe():
            yield n_imp
            son('combat/chutes/impact_sol_lourd_02', 0.75, at=M, coup=3)
            son('puissance/metal/tole_02', 0.30, at=M)
            D.cam.shake(9.0, 14)
            decor2.choc(D, M.x - 12.0, 0.0, 0.55, profondeur=M.d)
            D.fx('r_poussiere', 30, 'under', x=M.x - 14.0, y=0.0, d=M.d, n=6, taille=6.0, couleur='beton')
            for a in (M1, M2, M3): a.jit = 1.2
            yield 8
            for a in (M1, M2, M3): a.jit = 0.0
        tache(frappe())
        yield len(an['frames']) * 30 // 12 + 8
        I.pose('yeux_fermes')
        gros(I, 1.0, pousse=1.03, label='#36 « On a suffisamment réfléchi. »')
        yield 8
        yield from F.L(36, acteur=I, pose='yeux_fermes', apres='blase')
        # #37 Luna ouvre un portail : départ immédiat
        D.mark('portail')
        for a in (M1, M2, M3, M): a.visible = False
        L.face = -1; I.face = -1
        L.pose('main_levee')
        retablir()
        xp = XL - 74.0
        pt = portail(xp, ouvre=10)
        z = 3.9
        kit._coupe(D, 'groupe', '#37 Luna ouvre un portail', (xp + XM) / 2 - 6.0, (0.84 - 0.5) * H / z, z, 30.0, 60, True, 1.02)
        FO.pose('quoi_de_face')
        yield 12
        tache(entre(L, pt, xp, vit=3.2, anim='court'))
        yield 5
        yield from entre(I, pt, xp, vit=3.4, anim='court')
        ferme(pt, 10)
        D.mark('coupe_musique')
        yield 12

        # ============================================================ C. ESPACE : #38–42
        pose_espace()
        FO.visible = False
        po = portail(-60.0, ouvre=8, sons=False, h=54.0)
        large(-10.0, 3.5, duree=150, pousse=1.04, label='#38 de retour dans l\'espace Discord')
        yield 4
        tache(sort(L, -58.0, 6.0, fin='neutre_bras_croises'))
        yield 6
        yield from sort(I, -58.0, -26.0, fin='neutre')
        ferme(po, 14)
        yield 20
        # #38 Luna prend son téléphone
        L.face = 1
        L.pose('paume_ouverte')
        tel = garde(D.fx('s03_telmain', 100000, 'over', x=L.x + 9.0, y=L.y + 15.0))
        son('tech/clavier/pave_tactile_clic_01', 0.35, at=L)
        deux(L, I, duree=80, pousse=1.03, label='#38 Luna prend son téléphone')
        yield 46
        I.face = 1
        tel['dur'] = D.f - tel['t0']
        tete(L, 'tete_profil_colere', label='#39 « Je vais tuer Chann… »')
        yield 8
        yield from F.L(39, acteur=L)
        I.pose('mains_ouvertes')
        gros(I, 1.0)
        yield 8
        yield from F.L(40, acteur=I, pose='mains_ouvertes', apres='blase')
        # #41–42 : le compte rendu
        L.pose('paume_ouverte')
        tel = garde(D.fx('s03_telmain', 100000, 'over', x=L.x + 9.0, y=L.y + 15.0))
        deux(L, I, duree=60, pousse=1.02, label='#41 elle écrit le compte rendu')
        son('tech/clavier/pave_tactile_clic_02', 0.30)
        yield 34
        D.mark('m42')
        txt = F.texte(42)
        vit = 0.5
        n_ecrit = int(len(txt) / vit) + 2
        t_env = 20 + n_ecrit + 26
        dur_tel = t_env + 60
        D.ui('s03_tel', dur_tel, texte=txt, ecrit=20, vitesse=vit, envoi=t_env)
        D.kit['plan'] = 'insert'
        yield 20
        son('tech/clavier/clavier_portable_01', 0.40, dur=n_ecrit / 30.0 + 0.2, fo=0.15)
        yield n_ecrit + 26
        D.mark('envoi')
        son('tech/notifications/pop_instrument_01', 0.45)
        yield 60
        tel['dur'] = D.f - tel['t0'] + 200
        L.pose('nez_en_l_air_hmph'); I.pose('blase')
        deux(L, I, duree=80, pousse=1.02, label='fin : Luna satisfaite, Ink blasé')
        yield 70
        D.mark('fin')
        F.fin()
        yield 1000

    D.run(main())

    # ---------------------------------------------------------------------------------------- musique montée
    mk = D.marks
    D.kit['s03'] = {k: mk.get(k) for k in ('cut6', 'm9', 'cut33', 'm35', 'coupe_musique', 'm42', 'envoi', 'fin')}
    if final and mk.get('fin') is not None:
        def s(f): return f / 30.0
        sa, pa = morceaux(0.0, 0.0, s(mk['cut6']), 0.4, 0.012)                       # coupée NET au silence gênant (#6)
        sb, pb = morceaux(s(mk['m9']), pa, s(mk['cut33'] - mk['m9']), 0.25, 0.012)   # reprend au modérateur, coupée NET au #33
        sc, pc = morceaux(s(mk['m35']), pb, s(mk['coupe_musique'] - mk['m35']), 0.06, 0.012)   # la dispute -> coupe NETTE (portail)
        t_hit = s(mk['envoi'])
        ld = s(mk['fin'] - mk['m42']) + 1.5
        srcd = max(66.0, FIN_MORCEAU - (t_hit - s(mk['m42'])))                       # la fin du morceau tombe sur « Envoyé »
        segs = sa + sb + sc + [(s(mk['m42']), srcd, min(ld, 92.7 - srcd), 0.6, 0.6)]
        D.kit['s03']['segments'] = segs
        cles = [(0, -7.0), (mk['chasse'], -7.0), (mk['chasse'] + 15, -3.5), (mk['cut6'] - 20, -5.0), (mk['m9'], -9.0),
                (mk['m35'], -4.0), (mk['coupe_musique'], -4.0), (mk['m42'], -9.0), (mk['envoi'], -4.0), (D.N, -4.0)]
        kit.musique(D, musique_montee(segs, D.N), debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.0, cles=cles,
                    credit=CREDIT % (MP3, ', '.join('à %.1f s : %.1f–%.1f s' % (t0, s0, s0 + ln) for t0, s0, ln, _, _ in segs)))
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée (musique calée)"""
    D = build(200.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s03 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 2) / 30.0, final=True)
    print('  [s03] repères (images) :', D.kit['s03'], '| durée', round(D.N / 30.0, 1), 's')
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(10, 30))
