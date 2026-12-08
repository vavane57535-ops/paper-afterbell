"""s12 « Discord en état d'alerte » (film 2, acte III) — battements #0 à #32.

A. SALLE DE RÉUNION (décor r2 `reunion`, int_jour) : Ashura et Erzo présentent leurs découvertes à Chann, Luna et Ink ;
   l'écran géant mural (r_s12_mur) montre les images de l'installation de Chronox = vrais extraits du rendu de s09
   (rangées de capsules qui s'allument, puis les yeux rouges des Metallix), bas de l'image et sous-titres retirés ;
   « Trop. », silence #7 (la musique se tait), « On est dans une sacrée merde. »
B. #9 Ink contacte les serveurs partenaires (panneau holographique + interface s12_appel), Chann transmet les
   informations (poste de Chann, interface s12_transfert).
C. MONTAGE dans l'espace Discord (décor r2 `espace`) : les alertes circulent d'île en île (r_s12_espace : impulsions
   rouges), fil d'alertes (s12_flux : invitations fermées, quarantaines, modération rappelée) ; #11 ALERTE GÉNÉRALE
   (s12_alerte, rouge BREF), #12–13 cartons d'interface mot pour mot ; #14 des centaines de boucliers se lèvent
   progressivement autour des serveurs (dômes sur les îles + petits serveurs lointains), fondu vers l'état `boucliers`.
D. Retour salle : #15 la carte des zones encore accessibles sur l'écran mural (le relais externe s'allume quand Ashura
   en parle, #19) ; plan du relais ; Luna se tourne vers eux (#22) ; Ashura / Luna en plan à deux (main sur l'épaule
   #27) ; #32 Ink et Ashura quittent le serveur par Chaos Control.

Musique : « Perpetual Tension » (Z. Noriega, CC-BY 3.0, OpenGameArt) en un seul extrait : basse sous les répliques,
coupée au silence #7, elle remonte pour le montage d'alerte, redescend au retour dans la salle.

  python3 -I scenes2/s12_alerte.py build | png [images…] | (rien) -> out/film2/s12.mp4
"""
import os, sys, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import cv2
from engine import kit, film2, decor2, ui, paths
from engine import fx as _fx, fx2 as X2
from engine.gfx import line_mask_draw, fill_poly
from engine.director import ease
from engine.moves import sgn
from engine.render import depth_cam

NOM = 's12'
MUSIQUE = 'assets/music/libres/03_tension_intrusion/perpetual_tension.mp3'
WORK = os.path.join(paths.ROOT, 'work', 's12')

# ---- écran géant mural du décor reunion : x -160..160, y 80..214, d = 397 (on peint par-dessus, d = 396.5)
EX0, EX1, EY0, EY1, ED = -160.0, 160.0, 80.0, 214.0, 396.5
EXC, EYC = 0.0, (EY0 + EY1) / 2


def _hx(c):
    c = c.lstrip('#'); return (int(c[4:6], 16), int(c[2:4], 16), int(c[0:2], 16))


def _wtext(dst, cam, txt, u, v, taille, fill, font='monts', anchor='lm', alpha=1.0):
    """texte posé dans le monde (sur l'écran mural) : rendu à 48 px puis mis à l'échelle (comme s02)"""
    px = taille * cam.z
    if px < 5 or alpha <= 0.02: return
    sx, sy = cam.w2s(u, v)
    ui.put_text(dst, txt, sx, sy, font, 48, fill, anchor=anchor, alpha=alpha, scale=px / 48.0 * 1.25)


# ================================================================================================ extraits de s09
_VID = {}


def _video(path):
    v = _VID.get(path)
    if v is None and path and os.path.exists(path):
        v = _VID[path] = np.load(path, mmap_mode='r')
    return v


def extrait_s09():
    """images de l'installation montrées sur l'écran mural : deux extraits du rendu de s09 (10 i/s, 576 x 240, format de
    l'écran 2,4:1). B = les rangées de capsules qui s'allument (s09 images 2870–3030, recadré sur les capsules, sans les
    persos) ; A = gros plan des capsules, les yeux rouges s'allument (s09 images 3872–3925). -> chemin .npy (B puis A)"""
    os.makedirs(WORK, exist_ok=True)
    p = os.path.join(WORK, 'installation.npy')
    if os.path.exists(p): return p
    src = os.path.join(film2.OUT, 's09.mp4')
    if not os.path.exists(src): return None
    w, h = 576, 240
    out = []
    for (f0, f1, crop) in ((2870, 3030, 'crop=iw*0.59:ih*0.44:iw*0.21:ih*0.18'), (3872, 3925, 'crop=iw:ih*0.744:0:ih*0.12')):
        cmd = ['ffmpeg', '-v', 'error', '-ss', '%.3f' % (f0 / 30.0), '-t', '%.3f' % ((f1 - f0) / 30.0), '-i', src, '-vf',
               'fps=10,%s,scale=%d:%d' % (crop, w, h), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout
        arr = np.frombuffer(raw, np.uint8)
        arr = arr[:(len(arr) // (w * h * 3)) * w * h * 3].reshape(-1, h, w, 3)
        out.append(arr)
    arr = np.concatenate(out, 0)
    if len(arr) < 10: return None
    np.save(p, arr)
    return p


# ================================================================================================ écran mural
# carte des zones encore accessibles : (nom, u, v, état) ; u, v dans 0..1 (v = 0 en bas de la zone de carte)
CARTE = [('FPE', 0.50, 0.46, 'fpe'), ('SERVEUR 0731', 0.30, 0.70, 'ok'), ('SERVEUR 0155', 0.70, 0.74, 'ok'),
         ('SERVEUR 0920', 0.74, 0.22, 'ok'), ('SERVEUR 0264', 0.22, 0.26, 'ferme'), ('SERVEUR 0547', 0.10, 0.58, 'ferme'),
         ('SERVEUR 0618', 0.90, 0.50, 'ferme'), ('SERVEUR 0093', 0.52, 0.86, 'ferme'), ('SERVEUR 0870', 0.42, 0.12, 'ok'),
         ('RELAIS EXTERNE', 0.93, 0.88, 'relais')]
LIENS = [(0, 1), (0, 2), (0, 3), (0, 8), (1, 7), (2, 7), (1, 5), (3, 6), (8, 4), (2, 6)]
COUL = {'fpe': '#5865f2', 'ok': '#3ba55d', 'ferme': '#ed4245', 'relais': '#f0b232'}


@_fx.fx('r_s12_mur')
def _mur(dst, cam, age, dur, seed, p):
    """ÉCRAN GÉANT MURAL : éteint -> images de l'installation (extraits de s09) -> carte des zones encore accessibles.
    p : t_on, vid_t0, carte_t0, relais_t0 (âges en images, None = pas encore), video (chemin .npy)"""
    age = float(age)
    if p.get('cache'): return                                            # hors de la salle (montage dans l'espace)

    def R(u0, v0, u1, v1): return np.array([cam.w2s(u0, v0), cam.w2s(u1, v0), cam.w2s(u1, v1), cam.w2s(u0, v1)], np.float32)
    sx0, sy0 = cam.w2s(EX0, EY1); sx1, sy1 = cam.w2s(EX1, EY0)
    if sx1 < 0 or sx0 > ui.W or sy1 < 0 or sy0 > ui.H: return
    t_on = p.get('t_on')
    u = age - t_on if t_on is not None else -1.0
    if u < 0 or (u < 9 and int(u) in (0, 1, 4, 5)):                       # éteint (et papillotement de l'allumage)
        fill_poly(dst, R(EX0, EY0, EX1, EY1), _hx('#07080b'), 1.0)
        fill_poly(dst, np.array([cam.w2s(-120, EY1), cam.w2s(-60, EY1), cam.w2s(10, EY0), cam.w2s(-50, EY0)], np.float32),
                  (255, 255, 255), 0.045)
        return
    if u < 9:
        fill_poly(dst, R(EX0, EY0, EX1, EY1), _hx('#cfe0ff'), 0.85)
        return
    fill_poly(dst, R(EX0, EY0, EX1, EY1), _hx('#0b111b'), 1.0)
    ct = p.get('carte_t0')
    kc = 0.0 if ct is None else min(1.0, max(0.0, (age - ct) / 10.0))
    vt = p.get('vid_t0')
    if vt is not None and kc < 1.0:                                       # ---------- images de l'installation
        vid = _video(p.get('video'))
        X0, Y0, X1, Y1 = int(round(sx0)), int(round(sy0)), int(round(sx1)), int(round(sy1))
        a = (1.0 - kc) * min(1.0, max(0.0, (age - vt) / 6.0))
        if vid is not None and X1 - X0 > 8 and X1 - X0 < 4000 and a > 0.01:
            i = int(max(0.0, age - vt) / 3.0)
            fr = vid[min(i, len(vid) - 1)]                                 # jouées UNE fois, puis la dernière image tenue
            im = cv2.resize(np.ascontiguousarray(fr), (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_LINEAR)
            cx0, cy0, cx1, cy1 = max(0, X0), max(0, Y0), min(ui.W, X1), min(ui.H, Y1)
            if cx1 > cx0 and cy1 > cy0:
                sub = im[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0].astype(np.float32)
                sub = sub * np.array([1.0, 0.97, 0.92], np.float32) + 6.0
                ls = max(2, int(round((Y1 - Y0) / 90.0)))
                sub[::ls] *= 0.88                                          # lignes de l'écran
                roi = dst[cy0:cy1, cx0:cx1]
                roi[:] = np.clip(roi * (1 - a) + sub * a, 0, 255).astype(np.uint8)
            if int(age / 15) % 2 == 0:                                     # REC qui clignote
                rx, ry = cam.w2s(EX0 + 10, EY1 - 10)
                X2._sglow(dst, rx, ry, 2.4 * cam.z, 2.4 * cam.z, X2._c3('rouge'), 0.9 * a, p=1.3)
                _wtext(dst, cam, 'REC', EX0 + 15, EY1 - 10, 6.0, '#ff5a52', 'montbold', 'lm', a)
            s = int(max(0.0, age - vt) / 30.0)
            _wtext(dst, cam, '00:%02d:%02d' % (s // 60, s % 60), EX1 - 8, EY1 - 10, 5.5, '#ffffff', 'mono', 'rm', 0.85 * a)
    if kc > 0:                                                            # ---------- carte des zones encore accessibles
        a = kc
        fill_poly(dst, R(EX0, EY0, EX1, EY1), _hx('#0b1220'), a)
        grid = [np.array([cam.w2s(EX0, EY0 + (EY1 - EY0) * q / 6), cam.w2s(EX1, EY0 + (EY1 - EY0) * q / 6)], np.float32) for q in range(1, 6)]
        grid += [np.array([cam.w2s(EX0 + (EX1 - EX0) * q / 12, EY0), cam.w2s(EX0 + (EX1 - EX0) * q / 12, EY1)], np.float32) for q in range(1, 12)]
        line_mask_draw(dst, grid, (70, 60, 50), width=max(1.0, 0.15 * cam.z), alpha=0.5 * a, blur=0.0, additive=False)
        fill_poly(dst, R(EX0, EY1 - 16, EX1, EY1), _hx('#5865f2'), a)
        _wtext(dst, cam, 'ZONES ENCORE ACCESSIBLES', 0.0, EY1 - 8.0, 8.0, '#ffffff', 'montbold', 'cm', a)
        mx0, mx1, my0, my1 = EX0 + 10, EX1 - 10, EY0 + 16, EY1 - 22

        def P(uu, vv): return (mx0 + (mx1 - mx0) * uu, my0 + (my1 - my0) * vv)
        ages = [ct + 8 + 4 * k for k in range(len(CARTE))]
        rt = p.get('relais_t0')
        segs_ok, segs_ko = [], []
        for (i, j) in LIENS:
            if age < max(ages[i], ages[j]): continue
            xi, yi = P(*CARTE[i][1:3]); xj, yj = P(*CARTE[j][1:3])
            seg = np.array([cam.w2s(xi, yi), cam.w2s(xj, yj)], np.float32)
            (segs_ko if 'ferme' in (CARTE[i][3], CARTE[j][3]) else segs_ok).append(seg)
        if segs_ok: line_mask_draw(dst, segs_ok, _hx('#57f287'), width=max(1.0, 0.45 * cam.z), alpha=0.7 * a, blur=0.4)
        if segs_ko: line_mask_draw(dst, segs_ko, _hx('#ed4245'), width=max(1.0, 0.3 * cam.z), alpha=0.45 * a, blur=0.4)
        if rt is not None and age >= rt:                                  # le relais : liaisons violettes vers les serveurs fermés
            kr = min(1.0, (age - rt) / 10.0)
            xr, yr = P(*CARTE[-1][1:3])
            segs = []
            for (nm, uu, vv, et) in CARTE:
                if et != 'ferme': continue
                xa, ya = P(uu, vv)
                n = 14
                for q in range(n):                                          # pointillés qui défilent vers les serveurs
                    q0 = (q + ((age - rt) * 0.12) % 1.0) / n; q1 = q0 + 0.45 / n
                    if q1 > 1: continue
                    segs.append(np.array([cam.w2s(xr + (xa - xr) * q0, yr + (ya - yr) * q0),
                                          cam.w2s(xr + (xa - xr) * q1, yr + (ya - yr) * q1)], np.float32))
            if segs: line_mask_draw(dst, segs, _hx('#b47cff'), width=max(1.0, 0.4 * cam.z), alpha=0.8 * a * kr, blur=0.4)
        ang = np.linspace(0, 2 * math.pi, 26, endpoint=False)
        for k, (nm, uu, vv, et) in enumerate(CARTE):
            kk = a * min(1.0, max(0.0, (age - ages[k]) / 5.0))
            if et == 'relais':
                if rt is None or age < rt: continue
                kk = a * min(1.0, (age - rt) / 6.0) * (0.55 + 0.45 * (0.5 + 0.5 * math.cos((age - rt) * 0.35)))
            if kk <= 0.02: continue
            x, y = P(uu, vv); sx, sy = cam.w2s(x, y)
            r = (7.0 if et == 'fpe' else 5.0 if et == 'relais' else 4.2) * cam.z
            col = _hx(COUL[et])
            X2._sglow(dst, sx, sy, r * 2.2, r * 2.2, col, 0.45 * kk, p=1.5)
            fill_poly(dst, np.stack([sx + r * np.cos(ang), sy + r * np.sin(ang)], 1).astype(np.float32), col, kk)
            if et == 'ferme':                                              # croix : invitations fermées / quarantaine
                d = r * 0.5
                line_mask_draw(dst, [np.array([(sx - d, sy - d), (sx + d, sy + d)], np.float32),
                                     np.array([(sx - d, sy + d), (sx + d, sy - d)], np.float32)], (255, 255, 255),
                               width=max(1.0, 0.3 * cam.z), alpha=kk, blur=0.0, additive=False)
            elif et == 'fpe':
                _wtext(dst, cam, 'FPE', x, y, 4.8, '#ffffff', 'montbold', 'cm', kk)
            lab = nm if et != 'fpe' else ''
            if lab:
                _wtext(dst, cam, lab, x, y - (8.5 if et != 'relais' else 10.0), 3.8 if et != 'relais' else 5.0,
                       '#ffd27a' if et == 'relais' else '#c9cdd6', 'montbold' if et == 'relais' else 'monts', 'cm', kk)
        # légende
        for q, (lab, c) in enumerate((('accessible', '#3ba55d'), ('fermé', '#ed4245'))):
            lx, ly = EX0 + 14 + q * 46, EY0 + 7
            sx, sy = cam.w2s(lx, ly)
            fill_poly(dst, np.stack([sx + 2.2 * cam.z * np.cos(ang), sy + 2.2 * cam.z * np.sin(ang)], 1).astype(np.float32), _hx(c), a)
            _wtext(dst, cam, lab, lx + 5, ly, 4.2, '#c9cdd6', 'monts', 'lm', a)
    fill_poly(dst, np.array([cam.w2s(-120, EY1), cam.w2s(-80, EY1), cam.w2s(-10, EY0), cam.w2s(-50, EY0)], np.float32), (255, 255, 255), 0.03)
    if cam.z < 2.2:                                                       # plan large : l'écran suit le flou du fond
        X0, Y0, X1, Y1 = max(0, int(sx0) - 3), max(0, int(sy0) - 3), min(ui.W, int(sx1) + 4), min(ui.H, int(sy1) + 4)
        if X1 - X0 > 6 and Y1 - Y0 > 6:
            dst[Y0:Y1, X0:X1] = cv2.GaussianBlur(dst[Y0:Y1, X0:X1], (0, 0), 1.3)


@_fx.fx('r_s12_holo')
def _holo(dst, cam, age, dur, seed, p):
    """PANNEAU HOLOGRAPHIQUE (poste de Chann, interface d'Ink) : panneau translucide, lignes de données qui défilent."""
    age = float(age)
    al = float(p.get('alpha', 1.0)) * X2._env(age, dur, 6.0, 5.0) * (0.9 + 0.1 * math.sin(age * 1.7))
    if al <= 0.02: return
    x, y, w, h = float(p['x']), float(p['y']), float(p.get('w', 26.0)), float(p.get('h', 16.0))
    col = X2._c3(p.get('couleur', 'cyan')); c = tuple(float(v) for v in col)
    x0, y0 = cam.w2s(x - w / 2, y + h / 2); x1, y1 = cam.w2s(x + w / 2, y - h / 2)
    rect = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32)
    X2._sglow(dst, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.75, (y1 - y0) * 0.9, col, 0.20 * al, p=1.4)
    fill_poly(dst, rect, c, 0.16 * al, additive=True)
    line_mask_draw(dst, [np.vstack([rect, rect[:1]])], c, width=max(1.5, 0.32 * cam.z), alpha=0.85 * al, blur=1.0)
    vit = float(p.get('defile', 1.0)); segs = []
    for i in range(7):
        v = (i / 7.0 + age * 0.012 * vit) % 1.0
        yy = y0 + (y1 - y0) * (0.12 + 0.76 * v)
        ln = 0.25 + 0.6 * ((i * 37 + int(age * 0.05 * vit + i)) % 7) / 7.0
        segs.append(np.array([(x0 + (x1 - x0) * 0.08, yy), (x0 + (x1 - x0) * (0.08 + 0.8 * ln), yy)], np.float32))
    line_mask_draw(dst, segs, c, width=max(1.0, 0.2 * cam.z), alpha=0.75 * al, blur=0.0)


# ================================================================================================ l'espace en alerte
# îles-serveurs du décor `espace` (decor2_lieux.espace) : (x, y, d, w, (amplitude, période, phase) du flottement)
ILES = [(-900, 330, 1500, 420), (760, 520, 2300, 520), (-2300, 760, 3600, 700), (2400, 240, 3100, 560),
        (300, 1050, 5200, 900), (-600, 80, 6400, 760), (1700, 900, 7800, 1100)]
ILES = [(x, y, d, w, (14 + w * 0.02, 380 + 60 * i, i * 1.7)) for i, (x, y, d, w) in enumerate(ILES)]
PALETTE = ['#5865f2', '#3ba55d', '#ed4245', '#faa61a', '#eb459e', '#57f287', '#9b59b6', '#1abc9c', '#e67e22']


def _ile_y(i, f):
    x, y, d, w, (amp, per, ph) = ILES[i]
    return y + amp * math.sin(6.2832 * f / per + ph)


def _proj(cam, x, y, d):
    c = depth_cam(cam, d)[0]
    sx, sy = c.w2s(x, y)
    return sx, sy, c.z


def _mini_liste(n=230, graine=12):
    """petits serveurs lointains (x, y, d, rayon, couleur, ordre d'apparition du bouclier 0..1)"""
    r = np.random.default_rng(graine)
    out = []
    for k in range(n):
        d = float(r.choice([2000.0, 2900.0, 4100.0, 5600.0]))
        s1 = 2.4 * 300.0 / (300.0 + d)                      # échelle vue à z = 2,4 : on remplit ~1,3 écran de large
        xr = 1.3 * ui.W / 2 / s1
        x = float(r.uniform(-xr, xr)); y = float(r.uniform(150.0, 2600.0 * (d / 2000.0) ** 0.6))
        out.append((x, y, d, float(r.uniform(26.0, 60.0)), PALETTE[k % len(PALETTE)], float(r.random())))
    return out


MINIS = _mini_liste()


@_fx.fx('r_s12_espace')
def _espace(dst, cam, age, dur, seed, p):
    """L'ESPACE DISCORD EN ALERTE. p : f0 (image de création), alertes=(f_debut, f_fin) impulsions rouges entre les îles ;
    domes=[f_pop par île ou None] ; minis=(f_debut, f_fin) les boucliers des petits serveurs lointains se lèvent dans
    cet intervalle (avant f_debut : les petits serveurs sont là, sans bouclier)."""
    f = float(p['f0']) + float(age)
    H_, W_ = dst.shape[:2]
    ov = np.zeros_like(dst)
    tg = lambda c, k: tuple(int(v * k) for v in _hx(c))
    # ---- petits serveurs lointains (disques) et leurs boucliers
    m0, m1 = p.get('minis', (None, None))
    disques = p.get('disques', 0.0)
    if disques > 0.01 or m0 is not None:
        for (x, y, d, rr, c, o) in MINIS:
            sx, sy, s = _proj(cam, x, y, d)
            R = rr * s
            if R < 1.2 or sx < -3 * R or sx > W_ + 3 * R or sy < -3 * R or sy > H_ + 3 * R: continue
            ci = (int(round(sx)), int(round(sy)))
            if disques > 0.01:
                cv2.circle(ov, ci, max(1, int(R * 0.42)), tg(c, 0.55 * disques), -1, cv2.LINE_AA)
            if m0 is not None:
                fp = m0 + o * (m1 - m0)
                if f >= fp:
                    q = min(1.0, (f - fp) / 8.0); e = ease(q, 'out3')
                    flash = max(0.0, 1.0 - (f - fp) / 10.0)
                    rad = max(1, int(R * (0.45 + 0.55 * e)))
                    cv2.circle(ov, ci, rad, tg('#3a7ae0', 0.20 + 0.5 * flash), -1, cv2.LINE_AA)
                    cv2.circle(ov, ci, rad, tg('#8ae4ff', 0.75 + 0.25 * flash), max(1, int(round(0.10 * R))), cv2.LINE_AA)
    # ---- les dômes autour des îles
    for i, fp in enumerate(p.get('domes', [])):
        if fp is None or f < fp: continue
        x, y, d, w, _ = ILES[i]
        yc = _ile_y(i, f) + 0.62 * w
        sx, sy, s = _proj(cam, x, yc, d)
        q = min(1.0, (f - fp) / 12.0); e = ease(q, 'out3')
        flash = max(0.0, 1.0 - (f - fp) / 14.0)
        rx, ry = 0.66 * w * s * (0.3 + 0.7 * e), 0.64 * w * s * (0.3 + 0.7 * e)
        if rx < 2 or sx < -rx - 10 or sx > W_ + rx + 10: continue
        ci = (int(round(sx)), int(round(sy)))
        cv2.ellipse(ov, ci, (int(rx), int(ry)), 0, 0, 360, tg('#2a5ac0', 0.16 + 0.45 * flash), -1, cv2.LINE_AA)
        th = max(1, int(round(0.012 * w * s + 1)))
        cv2.ellipse(ov, ci, (int(rx), int(ry)), 0, 0, 360, tg('#8ae4ff', 0.85), th, cv2.LINE_AA)
        for k_ in (0.42, 0.78):                                      # parallèles : on lit une sphère
            cv2.ellipse(ov, ci, (int(rx), int(ry * k_ * 0.35)), 0, 180, 360, tg('#6ad8ff', 0.35), max(1, th // 2), cv2.LINE_AA)
        cv2.ellipse(ov, ci, (int(rx * 0.45), int(ry)), 0, 0, 360, tg('#6ad8ff', 0.22), max(1, th // 2), cv2.LINE_AA)
        hx_, hy_ = int(sx - rx * 0.42), int(sy - ry * 0.5)                # reflet
        cv2.ellipse(ov, (hx_, hy_), (max(1, int(rx * 0.16)), max(1, int(ry * 0.08))), -35, 0, 360, tg('#ffffff', 0.35), -1, cv2.LINE_AA)
    # ---- impulsions d'alerte entre les îles (icônes)
    a0, a1 = p.get('alertes', (None, None))
    if a0 is not None and a0 <= f <= a1 + 40:
        ka = min(1.0, (f - a0) / 10.0) * min(1.0, max(0.0, (a1 + 40 - f) / 30.0))
        paires = [(0, 1), (0, 3), (1, 4), (2, 0), (3, 6), (1, 5), (2, 5), (4, 6)]
        for k, (i, j) in enumerate(paires):
            xi, yi, di = ILES[i][0], _ile_y(i, f) + 0.97 * ILES[i][3], ILES[i][2]
            xj, yj, dj = ILES[j][0], _ile_y(j, f) + 0.97 * ILES[j][3], ILES[j][2]
            pts = []
            for q in np.linspace(0, 1, 24):
                dd = di + (dj - di) * q
                pts.append(_proj(cam, xi + (xj - xi) * q, yi + (yj - yi) * q + math.sin(math.pi * q) * 260.0, dd)[:2])
            pts = np.array(pts, np.float32)
            cv2.polylines(ov, [pts.astype(np.int32)], False, tg('#ff4a3a', 0.30 * ka), 2, cv2.LINE_AA)
            for rep in range(2):                                         # deux impulsions par liaison
                q = ((f - a0) / 44.0 + k * 0.137 + rep * 0.5) % 1.0
                iq = q * 23; i0 = int(iq); t_ = iq - i0
                px_, py_ = pts[i0] * (1 - t_) + pts[min(23, i0 + 1)] * t_
                cv2.circle(ov, (int(px_), int(py_)), 5, tg('#ffb0a0', ka), -1, cv2.LINE_AA)
                cv2.circle(ov, (int(px_), int(py_)), 11, tg('#ff3a2a', 0.6 * ka), -1, cv2.LINE_AA)
    if not ov.any(): return
    small = cv2.resize(ov, (W_ // 4, H_ // 4), interpolation=cv2.INTER_AREA)
    glow = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3.0), (W_, H_), interpolation=cv2.INTER_LINEAR)
    cv2.add(dst, ov, dst)
    cv2.addWeighted(dst, 1.0, glow, 0.9, 0.0, dst)


# ================================================================================================ interfaces (écran)
def _disque(dst, cx, cy, r, col, k):
    ang = np.linspace(0, 2 * math.pi, 32, endpoint=False)
    fill_poly(dst, np.stack([cx + r * np.cos(ang), cy + r * np.sin(ang)], 1).astype(np.float32), ui.hexc(col), k)


def _env_ui(t, dur, fi=7.0, fo=6.0):
    return min(ease(min(1.0, (t + 1) / fi), 'out3'), ease(min(1.0, max(0.0, (dur - t) / fo)), 'out'))


APPEL = [('SERVEUR 0731', '#3ba55d'), ('SERVEUR 0155', '#eb459e'), ('SERVEUR 0920', '#faa61a'), ('SERVEUR 0870', '#9b59b6'),
         ('SERVEUR 0412', '#1abc9c'), ('SERVEUR 0388', '#e67e22')]


def appel_ui(dst, f, p):
    """#9 : Ink contacte les serveurs partenaires (appels qui se connectent un par un)"""
    t = p['t']; dur = p.get('dur', 150)
    k = _env_ui(t, dur)
    if k <= 0.01: return
    K = ui.KIT
    w, rh = 620.0, 74.0
    x1 = ui.W * 0.965 + (1 - k) * 120; x0 = x1 - w
    y0 = ui.H * 0.12; h = 86 + rh * len(APPEL) + 14
    fill_poly(dst, ui.rrect(x0 + 6, y0 + 9, x1 + 6, y0 + h + 9, 20), (0, 0, 0), 0.38 * k)
    fill_poly(dst, ui.rrect(x0, y0, x1, y0 + h, 20), ui.hexc(K['card']), 0.95 * k)
    fill_poly(dst, ui.rrect(x0, y0, x0 + 10, y0 + h, 5), ui.hexc('#5ad8ff'), k)
    ui.put_text(dst, 'SERVEURS PARTENAIRES', x0 + 38, y0 + 24, 'montbold', 32, '#5ad8ff', alpha=k, spacing=2)
    for i, (nm, c) in enumerate(APPEL):
        yy = y0 + 86 + i * rh
        ki = k * ease(min(1.0, max(0.0, (t - 6 - 5 * i) / 6.0)), 'out3')
        if ki <= 0.01: continue
        _disque(dst, x0 + 62, yy + 26, 24, c, ki)
        ui.put_text(dst, nm[-4:], x0 + 62, yy + 26, 'montbold', 17, '#ffffff', anchor='cm', alpha=ki)
        ui.put_text(dst, nm, x0 + 102, yy + 8, 'monts', 32, K['text'], alpha=ki)
        tc = 30 + 15 * i
        if t < tc:
            pts = '.' * (1 + int(t / 6) % 3)
            ui.put_text(dst, 'Appel' + pts, x1 - 210, yy + 10, 'monts', 30, K['muted'], alpha=ki)
        else:
            kc = ki * ease(min(1.0, (t - tc + 1) / 5.0), 'out3')
            ui.put_text(dst, 'Connecté', x1 - 210, yy + 10, 'montbold', 30, '#3ba55d', alpha=kc)


def transfert_ui(dst, f, p):
    """#9 : Chann transmet les informations recueillies (deux envois avec barre de progression)"""
    t = p['t']; dur = p.get('dur', 110)
    k = _env_ui(t, dur)
    if k <= 0.01: return
    K = ui.KIT
    w, h = 760.0, 300.0
    x0 = ui.W * 0.035 - (1 - k) * 120; x1 = x0 + w; y0 = ui.H * 0.10
    fill_poly(dst, ui.rrect(x0 + 6, y0 + 9, x1 + 6, y0 + h + 9, 20), (0, 0, 0), 0.38 * k)
    fill_poly(dst, ui.rrect(x0, y0, x1, y0 + h, 20), ui.hexc(K['card']), 0.95 * k)
    fill_poly(dst, ui.rrect(x0, y0, x0 + 10, y0 + h, 5), ui.hexc('#f0a0c0'), k)
    ui.put_text(dst, 'TRANSMISSION AUX PARTENAIRES', x0 + 38, y0 + 24, 'montbold', 32, '#f0a0c0', alpha=k, spacing=2)
    for i, lab in enumerate(("Images de l'installation", 'Informations recueillies')):
        yy = y0 + 92 + i * 96
        t0 = 8 + 30 * i
        pr = min(1.0, max(0.0, (t - t0) / 34.0))
        ui.put_text(dst, lab, x0 + 38, yy, 'monts', 34, K['text'], alpha=k)
        bx0, bx1, by = x0 + 38, x1 - 150, yy + 52
        fill_poly(dst, ui.rrect(bx0, by, bx1, by + 14, 7), ui.hexc(K['card2']), k)
        if pr > 0.01: fill_poly(dst, ui.rrect(bx0, by, bx0 + (bx1 - bx0) * pr, by + 14, 7), ui.hexc('#3ba55d' if pr >= 1 else '#5865f2'), k)
        ui.put_text(dst, ('%d %%' % int(pr * 100)) if pr < 1 else 'Envoyé', x1 - 130, by - 12, 'montbold', 28,
                    '#3ba55d' if pr >= 1 else K['muted'], alpha=k)


FLUX = [('SERVEUR 0731', 'Invitations fermées', '#ed4245'), ('SERVEUR 0155', 'Quarantaine activée', '#5ad8ff'),
        ('SERVEUR 0920', 'Équipe de modération rappelée', '#f0b232'), ('SERVEUR 0870', 'Invitations fermées', '#ed4245'),
        ('SERVEUR 0264', 'Quarantaine activée', '#5ad8ff'), ('SERVEUR 0547', 'Invitations fermées', '#ed4245'),
        ('SERVEUR 0618', 'Équipe de modération rappelée', '#f0b232'), ('SERVEUR 0093', 'Quarantaine activée', '#5ad8ff'),
        ('SERVEUR 0342', 'Invitations fermées', '#ed4245'), ('SERVEUR 0412', 'Quarantaine activée', '#5ad8ff')]
FLUX_PAS = 16


def flux_ui(dst, f, p):
    """#10 : fil d'alertes qui circulent (une ligne toutes les FLUX_PAS images, 5 visibles, les anciennes montent et s'effacent)"""
    t = p['t']; dur = p.get('dur', 200)
    k = _env_ui(t, dur, 6.0, 8.0)
    if k <= 0.01: return
    K = ui.KIT
    w, rh = 700.0, 88.0
    x1 = ui.W * 0.965; x0 = x1 - w
    yb = ui.H * 0.80                                          # bas de la pile
    n = min(len(FLUX), int(t / FLUX_PAS) + 1)
    for i in range(n):
        ti = t - i * FLUX_PAS
        kin = ease(min(1.0, (ti + 1) / 7.0), 'out3')
        pos = (n - 1 - i) + (1 - ease(min(1.0, (t - (n - 1) * FLUX_PAS + 1) / 7.0), 'out3')) * (-1 if i < n - 1 else 0)
        if pos > 5.2: continue
        ka = k * kin * min(1.0, max(0.0, 5.2 - pos))
        if ka <= 0.01: continue
        yy = yb - (pos + 1) * rh
        xx0 = x0 + (1 - kin) * 260
        nm, st, c = FLUX[i]
        fill_poly(dst, ui.rrect(xx0 + 5, yy + 7, x1 + 5, yy + rh - 6, 16), (0, 0, 0), 0.32 * ka)
        fill_poly(dst, ui.rrect(xx0, yy, x1, yy + rh - 12, 16), ui.hexc(K['card']), 0.94 * ka)
        fill_poly(dst, ui.rrect(xx0, yy, xx0 + 9, yy + rh - 12, 4), ui.hexc(c), ka)
        _disque(dst, xx0 + 52, yy + (rh - 12) / 2, 24, PALETTE[i % len(PALETTE)], ka)
        ui.put_text(dst, nm[-4:], xx0 + 52, yy + (rh - 12) / 2, 'montbold', 17, '#ffffff', anchor='cm', alpha=ka)
        ui.put_text(dst, nm, xx0 + 92, yy + 6, 'montbold', 24, K['muted'], alpha=ka, spacing=1)
        ui.put_text(dst, st, xx0 + 92, yy + 34, 'monts', 32, c, alpha=ka)


_MASQUE = {}


def _masque_bord():
    m = _MASQUE.get('m')
    if m is None:
        yy, xx = np.mgrid[0:ui.H, 0:ui.W].astype(np.float32)
        dx = np.abs(xx - ui.W / 2) / (ui.W / 2); dy = np.abs(yy - ui.H / 2) / (ui.H / 2)
        r = np.maximum(dx, dy) * 0.55 + np.sqrt(dx * dx + dy * dy) * 0.45
        m = _MASQUE['m'] = (np.clip((r - 0.55) / 0.55, 0, 1) ** 1.6)[..., None].astype(np.float32)
    return m


def alerte_ui(dst, f, p):
    """#11 ALERTE GÉNÉRALE : bords de l'écran qui pulsent en rouge (deux fois, puis s'apaisent) + le texte du script"""
    t = p['t']; dur = p.get('dur', 170)
    k = _env_ui(t, dur, 4.0, 12.0)
    if k <= 0.01: return
    puls = (0.45 + 0.55 * (0.5 + 0.5 * math.cos(t * 2 * math.pi / 26.0))) * max(0.35, 1.0 - t / 140.0)
    m = _masque_bord() * (0.85 * k * puls)
    dst[:] = (dst.astype(np.float32) * (1 - m) + np.array([20, 20, 210], np.float32) * m).astype(np.uint8)
    txt = p['text']
    ks = k * ease(min(1.0, (t + 1) / 5.0), 'out3')
    sc = 1.0 + 0.5 * (1 - ks)
    yc = ui.H * 0.24
    bw = ui.text_w(txt, 'anton', 150) * sc + 160
    fill_poly(dst, ui.rrect(ui.W / 2 - bw / 2, yc - 105, ui.W / 2 + bw / 2, yc + 105, 18), (10, 10, 60), 0.72 * ks)
    for yb in (yc - 105, yc + 89):                             # bandes de danger
        fill_poly(dst, np.array([(ui.W / 2 - bw / 2, yb), (ui.W / 2 + bw / 2, yb), (ui.W / 2 + bw / 2, yb + 16),
                                 (ui.W / 2 - bw / 2, yb + 16)], np.float32), (40, 40, 230), 0.9 * ks)
    ui.put_text(dst, txt, ui.W / 2, yc, 'anton', 150, '#ffffff', 8, '#8a0000', anchor='cm', alpha=ks, scale=sc, spacing=4)


ui.UI['s12_appel'] = appel_ui
ui.UI['s12_transfert'] = transfert_ui
ui.UI['s12_flux'] = flux_ui
ui.UI['s12_alerte'] = alerte_ui


# ================================================================================================ la scène
def build(duree=150.0):
    D, S = kit.scene(duree, vue='r2:reunion', lumiere='int_jour')
    F = film2.Film(D, 12)
    # placement : écran mural au centre (x = 0, au fond) ; le public à gauche, Ashura et Erzo devant l'écran, à droite
    Ch = F.acteur('Chann', x=-400.0, face=1, pose='neutre')
    L = F.acteur('Luna', x=-262.0, face=1, pose='neutre_bras_croises')
    K = F.acteur('Ink', x=-198.0, face=1, d=6.0, pose='neutre')
    A = F.acteur('Ashura', x=58.0, face=-1, pose='explique_main_tendue')
    R = F.acteur('Erzo', x=124.0, face=-1, d=4.0, pose='neutre_3_4_calme')
    vid = extrait_s09()
    if vid is None: kit.avertir(D, 's12 : out/film2/s09.mp4 absent : l\'écran mural restera sans images de l\'installation')
    mur = D.fx('r_s12_mur', 100000, 'under', d=ED, video=vid, t_on=None, vid_t0=None, carte_t0=None, relais_t0=None)
    mur['keep'] = True
    amb = dict(evs=[])

    # ---------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def age(e): return D.f - e['t0']

    def gp(a, taille=None, tete=0.11, **kw):
        h = kit.hauteur_debout(a)
        return kit.gros_plan(D, a, z=(taille or 1.15) * ui.H / h, tete=tete, **kw)

    def insert(label, x, y, d, z, duree=90, pousse=1.03):
        """plan serré sur un objet (x, y) à la profondeur d : horizon à sa hauteur -> centré verticalement"""
        return kit._coupe(D, 'insert', label, x, y, z, y, duree, True, pousse)

    def libre(label, cx, cy, z, hc, duree=120, pousse=1.03):
        return kit._coupe(D, 'large', label, cx, cy, z, hc, duree, True, pousse)

    def marche(a, x1, anim='marche', vit=2.2, fps=10, fin=None):
        a.visible = True; a.face = sgn(x1 - a.x) or a.face
        a.play(anim, fps=fps, loop='loop')
        yield from D.move(a, x=x1, dur=max(2, int(abs(x1 - a.x) / vit)), e='lin')
        if fin: a.pose(fin)

    def ambiance(nom, vol, n_morceaux=8, extra=None):
        """ton d'un lieu (vrai enregistrement) relancé en continu ; coupe_ambiance() l'arrête à la coupe suivante"""
        for k in range(n_morceaux):
            amb['evs'].append(son(nom, vol, f=D.f + k * 27 * 30, dur=29.0, fi=1.5 if k else 0.3, fo=1.5))
            if extra and k % 2 == 0:
                amb['evs'].append(son(extra[0], extra[1], f=D.f + k * 27 * 30, dur=9.9, fi=0.8, fo=0.8))

    def coupe_ambiance():
        for e in amb['evs']:
            if e['f'] >= D.f: e['vol'] = 0.0; e['dur'] = 0.05
            elif e['f'] + e.get('dur', 30.0) * 30 > D.f: e['dur'] = (D.f - e['f']) / 30.0 + 0.3; e['fo'] = 0.3
        amb['evs'] = []

    def tous(v):
        for a in (Ch, L, K, A, R): a.visible = v

    def main():
        ambiance('ambiance/interieur/piece_calme_appartement_01', 0.40, extra=('tech/machines/ventilateur_ordinateur_01', 0.10))
        # ============================================================ #0 : Ashura et Erzo présentent leurs découvertes
        kit.plan_large(D, -140.0, z=2.75, pieds=0.80, duree=96, pousse=1.04, label="la salle de réunion : Ashura et Erzo présentent")
        son('ambiance/pas/pas_chaussures_parquet_01', 0.22, at=R, dur=1.0, fo=0.3)
        yield 40
        R.pose('explique_bras_ouverts')
        son('combat/whoosh/whoosh_vetement_02', 0.25, at=R)
        yield 36
        # ============================================================ #1 : les images de l'installation sur l'écran
        kit.plan_large(D, 30.0, z=3.9, pieds=0.84, duree=90, pousse=1.03, label="l'écran mural s'allume")
        A.pose('explique_main_tendue'); A.face = -1
        yield 12
        D.fx_set(mur, t_on=age(mur))
        son('tech/machines/demarrage_serveur_nas_01', 0.35, dur=3.0, fo=0.8)
        son('tech/glitch/interference_gsm_02', 0.16, dur=1.2, fo=0.4)
        yield 14
        D.fx_set(mur, vid_t0=age(mur))
        L.pose('main_a_la_bouche'); K.pose('neutre'); Ch.pose('neutre')
        yield 30
        insert("images de l'installation de Chronox", EXC, EYC, ED, 12.0, duree=170, pousse=1.05)
        son('tech/radio/parasites_radio_01', 0.10, dur=4.0, fi=0.5, fo=1.0)
        yield 120
        # ============================================================ #2–6 : « Ils sont combien ? »
        L.face = 1
        gp(L, duree=F.duree(2) + 20)
        yield 6
        yield from F.L(2, pose='surprise_de_face', apres='main_a_la_bouche')
        R.face = -1
        gp(R, duree=F.duree(3) + 20)
        yield 4
        yield from F.L(3, pose='serieux_3_4', apres='serieux_3_4', pause=20)
        Ch.face = 1
        gp(Ch, taille=1.05, duree=F.duree(4) + 10)
        yield 4
        yield from F.L(4, pose='surprise', apres='choc')
        A.face = -1
        gp(A, duree=F.duree(5) + 30)
        yield 10
        yield from F.L(5, pose='regard_baisse', apres='regard_baisse', pause=18)
        kit.champ(D, K, A, duree=F.duree(6) + 20, label='champ : Ink')
        yield 4
        yield from F.L(6, pose='poing_serre', apres='poing_serre')
        # ============================================================ #7 : silence
        D.mark('sil0')
        Ch.pose('triste'); L.pose('bras_croises_tete_baissee'); A.pose('yeux_fermes_tete_basse'); K.pose('yeux_fermes')
        R.pose('tete_baissee_de_face')
        kit.plan_large(D, -130.0, z=3.1, pieds=0.82, duree=76, pousse=1.03, label='silence')
        yield 70
        D.mark('sil1')
        gp(R, duree=F.duree(8) + 20)
        yield 4
        yield from F.L(8, pose='facepalm', apres='serieux_3_4', pause=14)
        # ============================================================ #9 : Ink contacte les partenaires, Chann transmet
        D.mark('mont0')
        K.warp(-150.0, 0.0); K.face = 1; K.pose('main_tendue_stop')
        hk = kit.hauteur_debout(K)
        hol_k = D.fx('r_s12_holo', 150, 'over', x=K.x + 24.0, y=hk * 0.62, w=22.0, h=15.0, couleur='cyan', defile=2.0, d=K.d - 1.0)
        hol_k['keep'] = True
        libre('Ink contacte les serveurs partenaires', K.x + 40.0, hk * 0.55, 9.5, hk * 0.6, duree=150, pousse=1.04)
        D.ui('s12_appel', 140)
        son('tech/bips/bip_touche_talkie_02', 0.4, at=K)
        for i in range(6):
            son('tech/radio/talkie_allumage_0%d' % (1 + i % 3), 0.22, at=K, f=D.f + 30 + 15 * i)
            son('tech/notifications/pop_instrument_01', 0.22, f=D.f + 30 + 15 * i)
        yield 120
        Ch.warp(-488.0, 0.0); Ch.face = -1; Ch.pose('main_tendue')
        hc = kit.hauteur_debout(Ch)
        hol_c = D.fx('r_s12_holo', 120, 'over', x=Ch.x - 27.0, y=hc * 0.66, w=24.0, h=15.0, couleur='cyan', defile=3.0, d=-1.0)
        hol_c['keep'] = True
        libre('Chann transmet les informations', Ch.x - 22.0, hc * 0.6, 8.0, hc * 0.6, duree=110, pousse=1.04)
        D.ui('s12_transfert', 104)
        son('tech/clavier/clavier_rapide_01', 0.42, at=Ch, dur=2.2, fo=0.3)
        son('tech/clavier/clavier_rapide_03', 0.36, at=Ch, f=D.f + 50, dur=1.6, fo=0.3)
        son('tech/notifications/ding_instrument_01', 0.35, f=D.f + 80)
        yield 100
        # ============================================================ #10 : montage à travers Discord
        coupe_ambiance()
        tous(False)
        D.fx_set(mur, cache=True)
        decor2.pose(D, 'espace', lumiere='espace', etat='normal', garde=False)
        son('tech/glitch/champ_electromagnetique_03', 0.18, dur=14.0, fi=0.6, fo=1.5)
        son('tech/machines/serveur_nas_en_marche_01', 0.10, dur=14.0, fi=1.0, fo=1.5)
        f0 = D.f
        T_AL = (f0, f0 + 230)
        DOMES = [f0 + 126, f0 + 196, None, None, None, None, None]
        esp = D.fx('r_s12_espace', 100000, 'under', f0=f0, alertes=T_AL, domes=list(DOMES), minis=(None, None), disques=1.0)
        esp['keep'] = True
        libre('montage : les alertes circulent', -700.0, 70.0, 3.3, 44.0, duree=96, pousse=1.0)
        D.cam.to(96, 'io', cx=-120.0)
        n_flux = 210
        D.ui('s12_flux', n_flux)
        for i in range(len(FLUX)):
            if i * FLUX_PAS < n_flux - 20:
                son('tech/notifications/%s' % ('cloche_verre_0%d' % (1 + i % 4) if i % 2 == 0 else 'ding_metallophone_01'), 0.26,
                    f=D.f + i * FLUX_PAS)
        son('tech/bips/bip_appareil_01', 0.25, f=D.f + 30)
        yield 96
        libre('quarantaine : un bouclier se lève', -900.0, 120.0, 4.6, 70.0, duree=70, pousse=1.04)
        son('puissance/teleportation/magie_resonance_01', 0.5, f=DOMES[0])
        son('tech/glitch/champ_electromagnetique_05', 0.25, f=DOMES[0], dur=1.5, fo=0.6)
        yield 70
        libre('un autre serveur se protège', 760.0, 140.0, 4.0, 60.0, duree=60, pousse=1.04)
        D.cam.to(60, 'io', cx=640.0)
        son('puissance/teleportation/magie_resonance_02', 0.5, f=DOMES[1])
        yield 44
        # ============================================================ #11–13 : ALERTE GÉNÉRALE
        D.mark('alerte')
        f_al = D.f
        libre('ALERTE GÉNÉRALE', 0.0, 66.0, 3.0, 44.0, duree=330, pousse=1.0)
        D.cam.to(330, 'io', z=1.9, cy=80.0)
        D.ui('s12_alerte', 176, text=F.texte(11).rstrip('.'))
        son('tech/alarmes/sirene_alerte_nationale_01', 0.32, dur=5.0, fi=0.1, fo=2.0)
        son('tech/bips/erreur_buzz_jeu_01', 0.45)
        D.cam.shake(3, 8)
        yield 34
        F.carte(12, style='alerte', pos='centre', slot=0, dur=142, scale=1.25)
        son('tech/bips/acces_refuse_buzzer_02', 0.35)
        yield 30
        F.carte(13, style='alerte', pos='bas', slot=0, dur=112, scale=1.25)
        son('tech/bips/acces_refuse_buzzer_03', 0.35)
        yield 50
        # ============================================================ #14 : des centaines de boucliers
        D.mark('boucliers')
        fb = D.f
        domes = list(DOMES)
        for i, df in ((0, None), (1, None), (3, 10), (2, 34), (4, 58), (5, 80), (6, 100)):
            if df is not None: domes[i] = fb + df
        D.fx_set(esp, domes=domes, minis=(fb + 6, fb + 160))
        for j in range(10):
            son('puissance/teleportation/magie_scintille_0%d' % (1 + j % 8), 0.20 + 0.02 * (j % 3), f=fb + 8 + 16 * j)
        son('tech/glitch/champ_electromagnetique_01', 0.22, f=fb, dur=6.0, fi=0.8, fo=2.0)
        son('puissance/teleportation/magie_resonance_01', 0.4, f=fb + 34)

        def fondu_boucliers():                             # le décor passe peu à peu à l'état « boucliers »
            vb = decor2.variante('espace', 'espace', 'boucliers')
            for i in range(170):
                b = dict(D.bg); b['mix'] = (vb, ease(min(1.0, i / 160.0), 'io') * 0.85); D.bg = b
                yield 1
        D.go(fondu_boucliers(), 'fx')
        yield 210
        D.mark('fin_montage')
        # ============================================================ #15 : retour : la carte des zones encore accessibles
        D.stop_fx(esp, 0)
        b = dict(D.bg); b.pop('mix', None); D.bg = b
        decor2.pose(D, 'reunion', lumiere='int_jour', garde=False)
        ambiance('ambiance/interieur/piece_calme_appartement_02', 0.38, n_morceaux=4, extra=('tech/machines/ventilateur_ordinateur_01', 0.08))
        tous(True)
        D.fx_set(mur, carte_t0=age(mur) - 20, cache=False)
        Ch.warp(-196.0, 0.0); Ch.face = 1; Ch.pose('neutre')
        L.warp(-128.0, 0.0); L.face = 1; L.pose('neutre_bras_croises'); L.d = 4.0
        K.warp(-40.0, 0.0); K.face = 1; K.pose('de_dos'); K.d = 8.0
        A.warp(40.0, 0.0); A.face = -1; A.pose('main_au_menton'); A.d = 0.0
        R.warp(104.0, 0.0); R.face = -1; R.pose('serieux_3_4'); R.d = 6.0
        kit.plan_large(D, -30.0, z=4.2, pieds=0.84, duree=90, pousse=1.04, label='Ink devant la carte des zones')
        son('tech/bips/bip_appareil_03', 0.3)
        yield 56
        insert('carte des zones encore accessibles', EXC, EYC, ED, 12.0, duree=80, pousse=1.04)
        son('tech/scan/balayage_radio_03', 0.18, dur=2.0, fo=0.6)
        yield 70
        # ============================================================ #16–21 : le relais
        K.face = 1
        kit.plan_large(D, -40.0, z=6.0, pieds=0.80, duree=40, label='Ink se retourne')
        K.play('se_retourne_depuis_le_dos', fps=10, loop='once')
        yield 20
        K.face = -1; K.pose('neutre')
        yield 6
        gp(K, duree=F.duree(16) + 20)
        yield 4
        yield from F.L(16, pose='reflexion', apres='neutre')
        gp(A, duree=F.duree(17) + 20)
        yield 4
        yield from F.L(17, pose='main_au_menton', apres='neutre')
        R.face = -1
        kit.champ(D, R, A, duree=F.duree(18) + 20, label='champ : Erzo')
        yield 4
        yield from F.L(18, pose='main_a_la_joue_dubitatif', apres='serieux_3_4')
        L.pose('de_dos')                                      # Luna se tourne vers la carte
        kit.contrechamp(D, A, R, duree=110, label='contrechamp : Ashura')
        yield 4
        n19 = F.bg(19, pose='explique_main_tendue', apres='neutre')
        c19 = film2.cartons('Ashura', F.texte(19))
        d1 = film2.duree_carton(c19[0], True) + kit.PAUSE_DIALOGUE
        yield d1
        insert('le relais externe', EXC + 44.0, EYC + 12.0, ED, 13.0, duree=n19 - d1 + 20, pousse=1.05)
        D.fx_set(mur, relais_t0=age(mur) + 8)
        son('tech/bips/bip_montre_01', 0.35, f=D.f + 8)
        son('tech/scan/scanner_rapide_01', 0.18, f=D.f + 14)
        yield n19 - d1
        Ch.face = 1
        gp(Ch, taille=1.05, duree=F.duree(20) + 20)
        yield 4
        yield from F.L(20, pose='doigt_leve', apres='neutre')
        K.face = 1
        kit.champ(D, K, A, duree=F.duree(21) + 30, label='champ : Ink')
        yield 6
        yield from F.L(21, pose='poing_serre', apres='neutre', pause=16)
        # ============================================================ #22 : Luna se tourne vers eux
        A.face = -1; K.face = 1
        kit.plan_a_deux(D, L, K, duree=60, label='Luna se tourne vers eux')
        yield 12
        L.play(['r14_6', 'r14_5', 'r14_4', 'r14_3', 'r14_2'], fps=9, loop='once')
        yield 22
        L.pose('bras_croises_mefiante'); L.face = 1
        yield 18
        gp(L, duree=F.duree(23) + 20)
        yield 4
        yield from F.L(23, pose='bras_croises_mefiante', apres='bras_croises_mefiante')
        K.face = -1
        gp(K, duree=F.duree(24) + 20)
        yield 4
        yield from F.L(24, pose='mains_ouvertes', apres='neutre')
        A.warp(L.x + 21.0, 0.0); A.face = -1; A.d = 2.0      # (hors champ depuis #22) : Ashura est venu près de Luna
        gp(A, duree=F.duree(25) + 20)
        yield 4
        yield from F.L(25, pose='neutre', apres='neutre')
        gp(L, duree=F.duree(26) + 20)
        yield 4
        yield from F.L(26, pose='bras_croises_agacee', apres='bras_croises_agacee', pause=14)
        # ============================================================ #27–31 : Ashura et Luna
        D.mark('epaule')
        L.face = -1; L.pose('bras_croises_hmph')                  # elle boude, détournée ; il vient derrière elle
        A.warp(L.x + 17.0, 0.0); A.face = -1; A.d = -2.0; A.pose('neutre')     # main posée sur l'épaule de Luna
        kit.plan_a_deux(D, L, A, duree=60 + F.duree(28), pousse=1.04, label="main sur l'épaule de Luna")
        son('combat/whoosh/whoosh_vetement_01', 0.25, at=A)
        yield 40
        L.pose('bras_croises_tete_baissee')
        yield 20
        yield from F.L(28, pose='neutre', apres='neutre')
        L.face = 1; A.warp(L.x + 30.0, 0.0); A.d = 0.0; A.face = -1     # elle se retourne vers lui
        gp(L, duree=F.duree(29) + 20)
        yield 4
        yield from F.L(29, pose='bras_croises_regard_noir', apres='bras_croises_hmph')
        gp(A, duree=F.duree(30) + 20)
        yield 4
        yield from F.L(30, pose='bras_croises', apres='bras_croises')
        gp(L, duree=F.duree(31) + 26)
        yield 4
        yield from F.L(31, pose='regard_noir_par_en_dessous', apres='bras_croises_agacee', pause=22)
        # ============================================================ #32 : Ink et Ashura quittent le serveur
        D.mark('depart')
        A.warp(L.x + 34.0, 0.0); A.face = 1; A.d = 0.0; A.pose('neutre')
        L.pose('bras_croises_hmph'); Ch.pose('neutre'); R.pose('neutre_3_4_bras_le_long')
        kit.plan_groupe(D, Ch, L, A, K, R, duree=200, pousse=1.03, label='Ink et Ashura partent')
        yield 10
        son('ambiance/pas/pas_chaussures_parquet_01', 0.25, at=K, dur=1.6, fo=0.3)
        yield from marche(K, A.x + 20.0, vit=2.4, fps=10, fin='neutre')
        K.face = -1
        yield 12
        A.face = 1
        A.play('chaos_control_disparition_sol', fps=12, loop='once')
        son('puissance/teleportation/teleport_whoosh_01', 0.55, at=A)
        yield 18
        for a in (A, K):
            D.fx('r_teleport', 18, 'over', x=a.x, y=0.0, h=38.0, couleur='or', sens=1, force=1.0)
        decor2.lumiere(D, (A.x + K.x) / 2, 20.0, '#ffd27a', 0.9, 120.0, 18)
        decor2.choc(D, A.x, 0.0, force=0.25)
        son('puissance/teleportation/apparition_claque_01', 0.8, at=A)
        A.visible = K.visible = False
        L.pose('surprise_de_face'); R.pose('regarde_en_haut_fixe'); Ch.pose('surprise')
        yield 34
        L.pose('bras_croises_tete_baissee')
        gp(L, duree=96, pousse=1.05, label='Luna, seule')
        yield 90
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    mk = D.marks
    s0, s1, m0 = mk.get('sil0', 900), mk.get('sil1', 980), mk.get('mont0', 1100)
    al, fm, fin = mk.get('alerte', 1500), mk.get('fin_montage', 1900), mk.get('fin', D.N - 30)
    cles = [(0, -13.0), (s0 - 6, -13.0), (s0 + 6, -60.0), (m0 - 10, -60.0), (m0 + 30, -10.0), (al - 30, -7.0), (al + 2, -4.0),
            (fm - 20, -5.0), (fm + 20, -13.0), (fin, -13.0), (fin + 30, -30.0)]
    kit.musique(D, MUSIQUE, debut_s=0.0, db=0.0, fondu_in=1.5, fondu_out=1.0, cles=cles)
    D.kit['s12'] = {k: v for k, v in mk.items()}
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(150.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s12 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 24) / 30.0)
    print('  [s12] repères (images) :', D.kit['s12'])
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(10, 24))
