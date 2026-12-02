"""Effets propres à la SCÈNE 12 « Darky » (scenes/s12_darky.py) — ajoutés au moteur SANS modifier ses fichiers :
ils s'enregistrent dans fx.FX et ui.UI à l'import (le rendu par morceaux part d'un fork : les processus les héritent).

  fx 's12_mobile'   la Darkymobile (dôme r10_1 puis soucoupe r12_0 par-dessus : composition soucoupe_avec_darky du catalogue),
                    cabossée, chauffée par le rayon, vitre fêlée, Sasaki en REFLET dans la vitre du dôme, ou en épave
  fx 's12_dissout'  un perso qui se défait EN PIXELS (bannissement) : le corps perd ses pixels (bords d'abord) et chaque pixel
                    détaché monte en flottant avec sa couleur, pâlit vers le cyan et s'efface ; le seuil de chaque pixel est
                    fixe (même dissolution d'un plan à l'autre) ; la progression est une courbe d'images ABSOLUES (keys)
  ui 's12_ecrit'    « Darky est en train d'écrire… » en bas du salon (barre de message + trois points qui sautent, qui
                    s'arrêtent à `stop`)
Couleurs des paramètres : BGR (comme le reste du moteur)."""
import os, math, json
import numpy as np
import cv2
from . import fx as _fx, ui as _ui, gfx, sprites, paths
from .gfx import W, H, rng

_RGBA = {}
_BOX = {}


def sheet_rgba(key):
    """planche entière en RGBA (ordre R, G, B, A comme sprites.Frame.rgba)"""
    a = _RGBA.get(key)
    if a is None:
        im = cv2.imread(os.path.join(paths.SPRITES, key, 'sheet_rgba.png'), cv2.IMREAD_UNCHANGED)
        a = np.ascontiguousarray(im[..., [2, 1, 0, 3]])
        _RGBA[key] = a
    return a


def box(key, gid):
    b = _BOX.get(key)
    if b is None:
        b = {e['id']: e for e in json.load(open(os.path.join(paths.SPRITES, key, 'boxes.json')))['boxes']}
        _BOX[key] = b
    e = b[gid]
    return e['x'], e['y'], e['w'], e['h']


def crop(key, gid):
    x, y, w, h = box(key, gid)
    return sheet_rgba(key)[y:y + h, x:x + w].copy()


class _Anchor:
    __slots__ = ('ax', 'ay')

    def __init__(self, ax, ay): self.ax, self.ay = ax, ay


def _matrix(cam, w, h, ax, ay, x, y, face, s, rot=0.0):
    """coordonnées de bord du canevas (w x h, ancre ax, ay) -> écran ; s = unités monde par pixel de planche"""
    L = np.array([[face * s, 0, -face * s * ax], [0, s, -s * ay], [0, 0, 1.0]])
    if rot:
        L = gfx.affine(1, 1, rot) @ L
    return cam.M @ np.array([[1, 0, x], [0, -1, y], [0, 0, 1.0]]) @ L


# ------------------------------------------------------------------------------------------- la Darkymobile
_MOBILE = {}


def _over(dst, src, x0, y0):
    a = src[..., 3:4].astype(np.float32) / 255.0
    reg = dst[y0:y0 + src.shape[0], x0:x0 + src.shape[1]]
    reg[..., :3] = (src[..., :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8)
    reg[..., 3] = np.maximum(reg[..., 3], src[..., 3])


def mobile_canvas(dome=True):
    """canevas RGBA de la Darkymobile tournée vers la DROITE, composée comme le dit le catalogue de Darky
    (effet soucoupe_avec_darky) : le dôme r10_1 (vitre + tête de Darky) D'ABORD, coin haut-gauche à (+5, -11) du coin de la
    soucoupe r12_0, puis la soucoupe PAR-DESSUS (le bas du dôme passe derrière le rebord) — même composition que la
    scène 11 ; renvoie (rgba, masque de la partie visible du dôme, ancre bas-centre)"""
    k = bool(dome)
    v = _MOBILE.get(k)
    if v is not None: return v
    s = crop('darky', 'r12_0')
    sh_, sw = s.shape[:2]
    if dome:
        d = crop('darky', 'r10_1')
        dh, dw = d.shape[:2]
        top, ox = 11, 5
        cw, ch = max(sw, ox + dw), sh_ + top
        c = np.zeros((ch, cw, 4), np.uint8)
        _over(c, d, ox, 0)
        _over(c, s, 0, top)
        dm = np.zeros((ch, cw), bool); dm[0:dh, ox:ox + dw] = d[..., 3] > 0
        sm = np.zeros((ch, cw), bool); sm[top:top + sh_, 0:sw] = s[..., 3] > 0
        m = (dm & ~sm).astype(np.uint8)
    else:
        c = s.copy(); m = np.zeros(c.shape[:2], np.uint8)
    v = (c, m, (c.shape[1] / 2.0, float(c.shape[0])))
    _MOBILE[k] = v
    return v


@_fx.fx('s12_mobile')
def fx_mobile(dst, cam, age, dur, seed, p):
    """p: x, y (bas-centre, monde), face (+1 droite), rot (deg), dome (bool), dmg 0..1 (cabossée), heat 0..1 (+ heat_to, sur la
    durée : chauffe sous le rayon), cracks 0..1 (+ cracks_to), reflect = dict(gk, alpha) (Sasaki dans la vitre), jit (px
    écran), wreck (épave noircie), alpha, shadow (opacité de l'ombre au sol, y = ground)"""
    c, m, (ax, ay) = mobile_canvas(p.get('dome', True))
    c = c.copy()
    u = age / max(1.0, dur - 1.0)
    heat = p.get('heat', 0.0) + (p.get('heat_to', p.get('heat', 0.0)) - p.get('heat', 0.0)) * u
    cracks = p.get('cracks', 0.0) + (p.get('cracks_to', p.get('cracks', 0.0)) - p.get('cracks', 0.0)) * u
    dmg = p.get('dmg', 0.0)
    h, w = c.shape[:2]
    r = rng(1234)
    if dmg > 0:                                    # bosses : taches sombres et quelques pixels noirs (fixes)
        yy, xx = np.mgrid[0:h, 0:w]
        for i in range(int(3 + 6 * dmg)):
            cx_, cy_, rr = r.random() * w, h * 0.35 + r.random() * h * 0.6, 2 + r.random() * 4
            k = ((xx - cx_) ** 2 + (yy - cy_) ** 2) < rr * rr
            c[k, :3] = (c[k, :3] * (0.55 + 0.2 * r.random())).astype(np.uint8)
        nz = r.random((h, w)) < 0.05 * dmg
        nz &= (c[..., 3] > 0) & (m == 0)
        c[nz, :3] = (22, 20, 24)
    if p.get('wreck'):
        c[..., :3] = (c[..., :3].astype(np.float32) * np.array([0.42, 0.36, 0.36])).astype(np.uint8)
    add = None; white = 0.0
    if heat > 0:
        add = (30 * heat, 50 * heat, 230 * heat)       # BGR : le rouge du rayon, puis le blanc
        white = max(0.0, heat - 0.55) * 1.4
    pm = gfx.tint_sprite(c, alpha=p.get('alpha', 1.0), white=min(1.0, white), add=add)
    s = sprites.base_scale('darky')
    face = p.get('face', 1)
    x, y = p['x'], p['y']
    jit = p.get('jit', 0.0)
    if jit:
        rj = rng(seed * 31 + age)
        x += (rj.random() - 0.5) * 2 * jit / cam.z; y += (rj.random() - 0.5) * 2 * jit / cam.z
    if face < 0:
        pm = pm[:, ::-1].copy(); mm = m[:, ::-1].copy(); face_ = 1; ax_ = w - ax
    else:
        mm = m; face_ = 1; ax_ = ax
    M = _matrix(cam, w, h, ax_, ay, x, y, face_, s, p.get('rot', 0.0))
    if p.get('shadow') is not None:                # ombre au sol (y = 0) qui pâlit avec la hauteur
        hgt = max(0.0, y - p.get('ground', 0.0))
        sa = p['shadow'] * max(0.0, 1.0 - hgt / 90.0) * p.get('alpha', 1.0)
        if sa > 0.01:
            gx, gy = cam.w2s(x, p.get('ground', 0.0))
            rx = w * s * cam.z * 0.42 * (1.0 - min(0.5, hgt / 180.0))
            pts = cv2.ellipse2Poly((int(gx), int(gy)), (max(2, int(rx)), max(2, int(rx * 0.16))), 0, 0, 360, 10).astype(np.float32)
            gfx.fill_poly(dst, pts, (10, 6, 12), sa, blur=rx * 0.15)
    gfx.warp_pm(dst, pm, M)
    if heat > 0.05:                                # le métal chauffé rayonne (rouge, puis blanc)
        cx_, cy_ = cam.w2s(x, y + h * s * 0.45)
        gfx.glow(dst, cx_, cy_, w * s * cam.z * (0.7 + 0.6 * heat), color=(70, 90, 255), gain=0.55 * heat * p.get('alpha', 1.0))
    if mm.any() and (p.get('reflect') or cracks > 0):
        A = M[:2, :]
        ms = cv2.warpAffine(mm * 255, A.astype(np.float32), (W, H), flags=cv2.INTER_NEAREST, borderValue=0)
        ys, xs = np.nonzero(ms)
        if len(xs):
            x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
            msf = cv2.GaussianBlur(ms, (0, 0), max(0.6, (x1 - x0) * 0.01)).astype(np.float32) / 255.0
            rf = p.get('reflect')
            if rf:
                _reflect(dst, msf, x0, x1, y0, y1, rf, age)
            if cracks > 0:
                _cracks(dst, msf, x0, x1, y0, y1, cracks, p.get('crack_seed', seed))


def _reflect(dst, msf, x0, x1, y0, y1, rf, age):
    """Sasaki en reflet dans la vitre du dôme : miroir, petit, pâle et bleuté, déformé en courbe (vitre bombée), clippé au dôme"""
    sh = sprites.sheet(rf.get('key', 'sasaki'))
    fr = sh.frame(rf.get('gk', 'r39_12'), rf.get('faces', 'G'), False)
    rgba = fr.rgba
    hh = (y1 - y0) * rf.get('size', 0.95)
    sc = hh / max(1, rgba.shape[0])
    cxs = x0 + (x1 - x0) * rf.get('cx', 0.40) + rf.get('dx', 0.0) * age
    cys = y0 + (y1 - y0) * rf.get('cy', 0.55)
    layer = np.zeros((H, W, 3), np.float32)
    pm = gfx.tint_sprite(rgba[:, ::-1] if rf.get('mirror', True) else rgba, alpha=1.0)
    Mr = np.array([[sc, 0, cxs - sc * rgba.shape[1] / 2], [0, sc, cys - sc * rgba.shape[0] / 2]], np.float32)
    img = cv2.warpAffine(pm, Mr, (W, H), flags=cv2.INTER_NEAREST, borderValue=(0, 0, 0, 0))
    # vitre bombée : léger étirement en tonneau
    hgt, wid = y1 - y0, x1 - x0
    if wid > 20 and hgt > 10:
        mapx, mapy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        nx = (mapx - (x0 + x1) / 2) / (wid / 2); ny = (mapy - (y0 + y1) / 2) / (hgt / 2)
        k = 1 - 0.18 * (nx * nx + ny * ny)
        sel = (mapx >= x0) & (mapx <= x1) & (mapy >= y0) & (mapy <= y1)
        mx = np.where(sel, (x0 + x1) / 2 + (mapx - (x0 + x1) / 2) * k, mapx)
        my = np.where(sel, (y0 + y1) / 2 + (mapy - (y0 + y1) / 2) * k, mapy)
        img = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_NEAREST, borderValue=(0, 0, 0, 0))
    col = img[..., :3].astype(np.float32)
    lum = col.mean(2, keepdims=True)
    pale = rf.get('pale', 0.45)
    col = col * (1 - pale) + lum * pale + np.array([28, 10, 0], np.float32)    # pâli, un peu bleuté
    al = img[..., 3:4].astype(np.float32) / 255.0 * msf[..., None] * rf.get('alpha', 0.45)
    dk = rf.get('dark', 0.35)                      # la vitre s'assombrit derrière le reflet (lisible sur un dôme clair)
    np.copyto(dst, np.clip(dst.astype(np.float32) * (1 - al * dk) + col * al, 0, 255).astype(np.uint8))


def _cracks(dst, msf, x0, x1, y0, y1, amt, seed):
    """fêlures blanches qui partent d'un point d'impact (côté gauche, là où le rayon entre), clippées au dôme"""
    r = rng(seed * 7 + 3)
    lay = np.zeros((H, W), np.uint8)
    ox, oy = x0 + (x1 - x0) * 0.22, y0 + (y1 - y0) * 0.62
    n = int(3 + 12 * amt)
    L = (x1 - x0) * (0.25 + 0.75 * amt)
    th = max(1, int((x1 - x0) / 220))
    for i in range(n):
        a = r.random() * 2 * math.pi
        px, py = ox, oy
        seg = 3 + int(r.random() * 4)
        for j in range(seg):
            a += (r.random() - 0.5) * 0.9
            ln = L / seg * (0.6 + 0.8 * r.random())
            qx, qy = px + math.cos(a) * ln, py + math.sin(a) * ln
            cv2.line(lay, (int(px), int(py)), (int(qx), int(qy)), 255, th, cv2.LINE_AA)
            px, py = qx, qy
    cv2.circle(lay, (int(ox), int(oy)), max(2, int((x1 - x0) * 0.02)), 255, -1, cv2.LINE_AA)
    al = (lay.astype(np.float32) / 255.0) * msf * 0.9
    np.copyto(dst, np.clip(dst.astype(np.float32) * (1 - al[..., None]) + 245 * al[..., None], 0, 255).astype(np.uint8))


# ------------------------------------------------------------------------------------------- dissolution en pixels
_THR = {}


def _thresholds(key, gk, faces):
    """seuil fixe de chaque pixel opaque (0 = part le premier) : bords et extrémités d'abord, bruit à gros grain"""
    k = (key, gk, faces)
    v = _THR.get(k)
    if v is not None: return v
    fr = sprites.sheet(key).frame(gk, faces, False)
    a = (fr.rgba[..., 3] > 0).astype(np.uint8)
    dist = cv2.distanceTransform(a, cv2.DIST_L2, 3)
    dn = dist / max(1.0, float(dist.max()))
    r = rng(97)
    h, w = a.shape
    coarse = cv2.resize(r.random((max(2, h // 3), max(2, w // 3))).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST)
    fine = r.random((h, w)).astype(np.float32)
    thr = 0.40 * dn + 0.35 * coarse + 0.25 * fine
    thr = (thr - thr[a > 0].min()) / max(1e-6, (thr[a > 0].max() - thr[a > 0].min()))
    thr[a == 0] = -1
    v = (fr, thr.astype(np.float32))
    _THR[k] = v
    return v


def _prog(keys, f):
    fs = [k[0] for k in keys]; ps = [k[1] for k in keys]
    return float(np.interp(f, fs, ps))


def _detach_frame(keys, thr):
    """image (absolue) où la progression passe le seuil thr (vectorisé)"""
    fs = np.array([k[0] for k in keys], np.float32); ps = np.array([k[1] for k in keys], np.float32)
    ps = np.maximum.accumulate(ps)
    out = np.full(thr.shape, 1e9, np.float32)
    for i in range(len(fs) - 1):
        p0, p1 = ps[i], ps[i + 1]
        if p1 <= p0: continue
        sel = (thr > p0) & (thr <= p1)
        out[sel] = fs[i] + (thr[sel] - p0) / (p1 - p0) * (fs[i + 1] - fs[i])
    out[thr <= ps[0]] = fs[0] - 1000            # déjà partis avant la courbe
    return out


@_fx.fx('s12_dissout')
def fx_dissout(dst, cam, age, dur, seed, p):
    """p: key, gk, faces, x, y (pieds, monde), face, f0 (image absolue de la 1re image de l'effet), keys [(image abs, prog)],
    life (images de vol d'un pixel), rise (montée, unités monde / image), glitch (0..1), shadow (alpha), body (dessiner le
    corps, défaut oui), d (profondeur)"""
    f = p['f0'] + age
    key = p['key']
    fr, thr = _thresholds(key, p['gk'], p.get('faces'))
    pr = _prog(p['keys'], f)
    sh = sprites.sheet(key)
    s = sh.scale
    face = p.get('face', 1)
    x, y = p['x'], p['y']
    rgba = fr.rgba
    h, w = rgba.shape[:2]
    M = _matrix(cam, w, h, fr.ax, fr.ay, x, y, face, s)
    spx = abs(M[0, 0]) if abs(M[0, 0]) > 1e-6 else abs(M[0, 1])
    # ombre au sol qui pâlit
    sha = p.get('shadow', 0.35) * (1 - pr)
    if sha > 0.01:
        sx0, sy0 = cam.w2s(x, y)
        rx = w * spx * 0.45
        pts = cv2.ellipse2Poly((int(sx0), int(sy0)), (int(rx), max(2, int(rx * 0.16))), 0, 0, 360, 10).astype(np.float32)
        gfx.fill_poly(dst, pts, (10, 6, 12), sha, blur=rx * 0.15)
    # le corps (pixels encore là)
    if p.get('body', True) and pr < 1.0:
        c = rgba.copy()
        keep = thr > pr
        c[..., 3] = np.where(keep, c[..., 3], 0).astype(np.uint8)
        g = p.get('glitch', 0.0)
        rg = rng(seed * 13 + f)
        if g > 0 and (f % 7) < 2:                         # tranches qui sautent de 1-2 pixels
            for _ in range(1 + int(2 * g)):
                yy = int(rg.random() * h); hh = 1 + int(rg.random() * 3)
                sft = int(rg.choice([-2, -1, 1, 2]))
                c[yy:yy + hh] = np.roll(c[yy:yy + hh], sft, axis=1)
        # les pixels qui vont partir bientôt brillent (cyan)
        soon = keep & (thr < pr + 0.08) & (rgba[..., 3] > 0)
        cc = c[..., :3].astype(np.float32)
        cc[soon] = cc[soon] * 0.5 + np.array([150, 255, 255], np.float32) * 0.5        # RGB
        c[..., :3] = cc.astype(np.uint8)
        white = 0.0
        if g > 0 and (f % 11) == 0: white = 0.35 * g
        pm = gfx.tint_sprite(c, alpha=1.0, white=white)
        gfx.warp_pm(dst, pm, M)
        if g > 0 and (f % 9) in (3, 4):                    # double rouge / cyan décalé (glitch)
            off = 2.0 * spx * (1 if (f % 2) else -1)
            Ms = M.copy(); Ms[0, 2] += off
            gfx.warp_pm(dst, gfx.tint_sprite(c, alpha=0.25, mul=(0.2, 0.2, 1.4)), Ms)
    # les pixels détachés qui montent
    if not p.get('parts', True): return
    life = p.get('life', 40.0)
    fd = _detach_frame(p['keys'], thr)
    ys, xs = np.nonzero((thr >= 0) & (fd <= f) & (f - fd < life))
    if len(xs):
        a_ = (f - fd[ys, xs]).astype(np.float32)
        rr = rng(seed_px(key, p['gk']))
        ph = rr.random((h, w)).astype(np.float32)[ys, xs]
        rise = p.get('rise', 0.55)
        # position monde du centre du pixel
        pxw = x + face * ((xs + 0.5) - fr.ax) * s
        pyw = y + (fr.ay - (ys + 0.5)) * s
        pxw = pxw + np.sin(a_ * 0.13 + ph * 6.28) * 1.6 * s + (ph - 0.5) * a_ * 0.22 * s
        pyw = pyw + rise * a_ + 0.006 * a_ * a_
        sxs = cam.M[0, 0] * pxw + cam.M[0, 1] * pyw + cam.M[0, 2]
        sys_ = cam.M[1, 0] * pxw + cam.M[1, 1] * pyw + cam.M[1, 2]
        k = np.clip(a_ / life, 0, 1)
        al = (1 - k) ** 1.2
        size = spx * (1.0 - 0.45 * k) * (0.8 + 0.4 * ph)
        col = rgba[ys, xs, :3].astype(np.float32)[:, ::-1]           # RGB -> BGR
        tgt = np.array([255, 255, 200], np.float32)                 # BGR : cyan pâle
        mix = np.clip(0.25 + 0.75 * k, 0, 1)[:, None]
        col = col * (1 - mix) + tgt * mix
        order = np.argsort(-a_)
        ov = dst.copy()
        for i in order:
            hs = size[i] / 2
            x0_, y0_ = int(round(sxs[i] - hs)), int(round(sys_[i] - hs))
            x1_, y1_ = int(round(sxs[i] + hs)), int(round(sys_[i] + hs))
            if x1_ < 0 or y1_ < 0 or x0_ >= W or y0_ >= H: continue
            cv2.rectangle(ov, (x0_, y0_), (max(x0_, x1_ - 1), max(y0_, y1_ - 1)), tuple(float(v) for v in col[i]), -1)
        # opacité moyenne par pixel (les carrés transparents ne sont pas mélangés un par un : coût) -> mélange global pondéré
        amean = float(al.mean()) if len(al) else 0.0
        np.copyto(dst, cv2.addWeighted(ov, 0.35 + 0.65 * amean, dst, 0.65 - 0.65 * amean, 0))
        if p.get('glow', 0.5) > 0:
            for i in order[::max(1, len(order) // 24)]:
                gfx.glow(dst, float(sxs[i]), float(sys_[i]), size[i] * 2.2, color=(255, 250, 190), gain=0.18 * p.get('glow', 0.5) * al[i])


def seed_px(key, gk):
    return (sum(ord(ch) for ch in key + gk) * 7919) % 100003


# ------------------------------------------------------------------------------------------- « … est en train d'écrire… »
def ui_ecrit(dst, f, p):
    """barre de message « Envoyer un message à @Darky » + « • • • Darky est en train d'écrire… » en bas à gauche du
    salon ; les trois points sautent (période 18 images) puis s'ARRÊTENT à p['stop'] (images depuis l'apparition) ;
    apparition sèche. p: t, dur, who ('Darky'), to ('Darky' : la boîte de message du MP vue par Sasaki), stop, banni (images
    depuis l'apparition : la ligne devient « Darky a été banni du serveur. » avec la flèche rouge)"""
    t = p['t']
    stop = p.get('stop', 10 ** 9)
    al = 1.0
    x0, x1 = W * 0.055, W * 0.60
    by0 = H * 0.775; bh = 92
    _ui.fill_poly(dst, _ui.rrect(x0 + 5, by0 + 7, x1 + 5, by0 + bh + 7, 18), (0, 0, 0), 0.35 * al)
    _ui.fill_poly(dst, _ui.rrect(x0, by0, x1, by0 + bh, 18), gfx.hexc(_ui.KIT['card']), 0.94 * al)
    # bouton « + » rond
    _ui.cv2_disc(dst, x0 + 52, by0 + bh / 2, 24, gfx.hexc(_ui.KIT['muted']), al)
    _ui.put_text(dst, '+', x0 + 52, by0 + bh / 2 - 2, 'montbold', 40, _ui.KIT['card'], anchor='cm', alpha=al)
    _ui.put_text(dst, f"Envoyer un message à @{p.get('to', 'Darky')}", x0 + 100, by0 + bh / 2, 'monts', 38, _ui.KIT['muted'],
                 anchor='lm', alpha=al)
    ty = by0 + bh + 44
    dx0 = x0 + 18
    ban = p.get('banni')
    if ban is not None and t >= ban:              # message système : la flèche rouge + « Darky a été banni du serveur. »
        who = p.get('who', 'Darky')
        ax0 = dx0 + 6
        pts = np.array([[ax0, ty - 3], [ax0 + 30, ty - 3], [ax0 + 30, ty - 13], [ax0 + 50, ty + 2], [ax0 + 30, ty + 17],
                        [ax0 + 30, ty + 7], [ax0, ty + 7]], np.float32)
        _ui.fill_poly(dst, pts, gfx.hexc('#f23f43'), al)
        tx = ax0 + 66
        _ui.put_text(dst, who, tx, ty, 'montbold', 40, '#ffffff', anchor='lm', alpha=al)
        _ui.put_text(dst, ' a été banni du serveur.', tx + _ui.text_w(who, 'montbold', 40), ty, 'monts', 40, _ui.KIT['text'],
                     anchor='lm', alpha=al)
        return
    # indicateur de frappe
    for i in range(3):
        if t < stop:
            ph = ((t * 1.0 / 18.0) - i * 0.18) % 1.0
            jump = max(0.0, math.sin(ph * 2 * math.pi)) * 9
            lum = 0.55 + 0.45 * max(0.0, math.sin(ph * 2 * math.pi))
        else:
            jump, lum = 0.0, 0.45
        col = tuple(int(v * lum) for v in gfx.hexc('#ffffff'))
        _ui.cv2_disc(dst, dx0 + i * 26, ty - jump, 8.5, col, al)
    who = p.get('who', 'Darky')
    tx = dx0 + 3 * 26 + 14
    _ui.put_text(dst, who, tx, ty, 'montbold', 40, '#ffffff', anchor='lm', alpha=al)
    _ui.put_text(dst, ' est en train d\'écrire…', tx + _ui.text_w(who, 'montbold', 40), ty, 'monts', 40, _ui.KIT['text'],
                 anchor='lm', alpha=al)


_ui.UI['s12_ecrit'] = ui_ecrit
