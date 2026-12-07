"""Image du film 2 : intégration lumineuse des SPRITES dans les décors r2 (engine/decor2.py). Pas de grain.

Les sprites restent du pixel art net ; on leur ajoute seulement ce que la lumière du lieu leur ferait :
- teinte d'ambiance (mul) + contour éclairé du côté de la lumière clé (rim, qui garde le trait noir) ;
- léger dégradé « face éclairée / face à l'ombre » en travers du sprite (shade) ;
- lumière colorée des attaques proches (évènements decor2.lumiere) ;
- ombre PORTÉE douce au sol (la silhouette couchée dans le sens de la lumière, qui se détache quand le perso saute)
  + petite ombre de contact sous les pieds ; reflet sur les sols polis / mouillés.
L'étalonnage, le bloom et la vignette de chaque lumière sont dans decor2.LUM[...]['post'] (posés par decor2.pose).
Tout est branché dans render.render_view pour les fonds 'r2.*' ; un perso peut s'en exclure : a['look'] = False."""
import math
import numpy as np
import cv2
from . import gfx

_LOOK = {}


def look_de(variant):
    """réglages d'intégration des sprites pour une variante 'r2.<décor>.<lumière>.<état>' (dict rangé dans bg['look'])"""
    lk = _LOOK.get(variant)
    if lk is not None: return dict(lk)
    from . import decor2, decor2_lieux as LX
    dec, lum, etat = decor2.parse(variant)
    de = LX.DECORS.get(dec, {})
    lum = lum or de.get('lum', ['jour'])[0]
    lm = decor2.LUM[lum]; sp = lm['sprite']
    lk = dict(mul=tuple(float(v) for v in decor2.mrgb(sp['mul'])), rim=tuple(int(v) for v in decor2.col(sp['rim'])),
              rim_amt=float(sp['rim_amt']), L=(float(lm['L'][0]), float(-lm['L'][1])), ombre=tuple(sp['ombre']), ton=tuple(sp['ton']),
              sol=True, reflet=0.0)
    ov = de.get('look')
    if callable(ov): ov = ov(lum, etat)
    lk.update(ov or {})
    _LOOK[variant] = lk
    return dict(lk)


def _look(bg):
    lk = bg.get('look')
    return lk if lk is not None else look_de(bg['variant'])


def acteur(a, bg, t=None):
    """-> copie du perso éclairée par le lieu (ne touche pas aux persos en silhouette / déjà stylisés)"""
    if a.get('look') is False or a.get('sil') is not None: return a
    lk = _look(bg)
    b = dict(a)
    m = lk['mul']; m0 = a.get('mul')
    b['mul'] = m if m0 is None else tuple(float(x) * float(y) for x, y in zip(np.broadcast_to(np.asarray(m0, np.float32), (3,)), m))
    if a.get('rim') is None and lk['rim_amt'] > 0.02:
        b['rim'] = dict(color=lk['rim'], amt=lk['rim_amt'], width=1, light=lk['L'], keep_outline=True, halo=0.0)
    if a.get('shade') is None: b['shade'] = (lk['L'][0], lk['L'][1], lk['ton'][0], lk['ton'][1])
    ev = bg.get('r2ev')
    if ev:
        t = float(bg.get('r2t', 0.0) if t is None else t)
        add = None
        for e in ev:
            if e[0] != 'lum': continue
            age = t - e[1]; dur = e[7]
            if age < 0 or age > dur: continue
            env = min(1.0, (age + 1) / 2.0) * min(1.0, max(0.0, 1 - (age - dur * 0.55) / (dur * 0.45 + 1e-6)))
            dist = math.hypot(a['x'] - e[2], a['y'] + 16 - e[3])
            k = 0.30 * e[5] * env / (1.0 + (dist / max(10.0, e[6])) ** 2)
            if k > 0.01:
                c = np.asarray(e[4], np.float32) * k
                add = c if add is None else add + c
        if add is not None:
            a0 = a.get('add')
            b['add'] = tuple(float(v) for v in (add if a0 is None else add + np.asarray(a0, np.float32)))
    return b


_GR = {}


def ombrer(pm, shade, face=1):
    """dégradé de lumière en travers du sprite (prémultiplié uint8) : + côté lumière, - côté opposé. shade = (lx, ly, clair, sombre)
    avec (lx, ly) = direction VERS la lumière dans le monde (x droite, y haut). Reste du pixel art (un multiplicateur lisse)."""
    h, w = pm.shape[:2]
    key = (h, w, round(shade[0] * face, 2), round(shade[1], 2), round(shade[2], 2), round(shade[3], 2))
    g = _GR.get(key)
    if g is None:
        if len(_GR) > 600: _GR.clear()
        lx, ly = key[2], key[3]; n = math.hypot(lx, ly) + 1e-6
        xs = (np.arange(w, dtype=np.float32) + 0.5 - w / 2) / max(1.0, w / 2)
        ys = (h / 2 - (np.arange(h, dtype=np.float32) + 0.5)) / max(1.0, h / 2)
        s = np.clip((xs[None, :] * lx + ys[:, None] * ly) / n, -1, 1)
        g = (1.0 + np.where(s > 0, s * shade[2], s * shade[3]))[..., None].astype(np.float32)
        _GR[key] = g
    out = pm.copy()
    out[..., :3] = np.minimum(pm[..., :3].astype(np.float32) * g, pm[..., 3:4].astype(np.float32)) + 0.5
    return out


def ombres(dst, cam, a, bg):
    """ombre portée douce (silhouette couchée au sol dans le sens opposé à la lumière) + ombre de contact. cam = caméra du perso."""
    from . import render as R
    lk = _look(bg)
    sho = a.get('shadow', True)
    if not lk.get('sol', True) or not sho or a.get('alpha', 1.0) < 0.3: return
    amt0 = (sho.get('amt', 1.0) if isinstance(sho, dict) else 1.0) * a.get('alpha', 1.0)
    shear, flat, amt = lk['ombre']
    alt = max(0.0, a['y'])
    k = 1.0 / (1.0 + alt / 110.0)
    if amt * k * amt0 > 0.03 and alt < 420:
        sh = R.sheet(a['sheet'])
        fr = sh.frame_skin(a['gk'], a.get('faces'), a.get('air', False), a.get('skin'))
        aa = a
        if sh.scale != 1.0:
            aa = dict(a); aa['sx'] = a.get('sx', 1.0) * sh.scale; aa['sy'] = a.get('sy', 1.0) * sh.scale
        Mx = R.actor_matrix(cam, fr, aa)
        gy = cam.w2s(a['x'], 0.0)[1]
        A = np.array([[1, -shear, shear * gy], [0, flat, gy * (1 - flat)], [0, 0, 1.0]])
        pm = gfx.tint_sprite(fr.rgba, alpha=min(1.0, amt * k * amt0), sil=lk.get('ombre_c', (26, 18, 22)))
        gfx.warp_pm(dst, pm, A @ Mx, soft=max(0.9, cam.z * (0.30 + alt * 0.012)))
    if alt < 26:                                             # contact : petite tache sombre serrée sous les pieds
        b = dict(a); b['shw'] = a.get('shw', 11.0) * 0.62
        b['shadow'] = dict(flat=0.16, amt=0.85 * amt0 * (1 - alt / 26.0))
        R.draw_shadow(dst, cam, b)
    rf = lk.get('reflet', 0.0)
    if rf > 0.02 and alt < 200:                              # reflet dans un sol poli / mouillé
        sh = R.sheet(a['sheet'])
        fr = sh.frame_skin(a['gk'], a.get('faces'), a.get('air', False), a.get('skin'))
        aa = a
        if sh.scale != 1.0:
            aa = dict(a); aa['sx'] = a.get('sx', 1.0) * sh.scale; aa['sy'] = a.get('sy', 1.0) * sh.scale
        gy = cam.w2s(a['x'], 0.0)[1]
        A = np.array([[1, 0, 0], [0, -1, 2 * gy], [0, 0, 1.0]])
        pm = gfx.tint_sprite(fr.rgba, alpha=rf * a.get('alpha', 1.0) / (1.0 + alt / 80.0), mul=lk['mul'])
        gfx.warp_pm(dst, pm, A @ R.actor_matrix(cam, fr, aa), soft=max(1.0, cam.z * 0.45))


_LUT = {}


def etalonne(dst, g):
    """étalonnage rapide (post['grade'] avec rapide=True) : mul, con, lift, teinte des ombres (shadows) et des hautes lumières
    (highlights), courbe en S — le tout dans UNE table par canal — puis la saturation. Mêmes clés que render.grade."""
    key = (g.get('mul'), g.get('con', 1.0), g.get('lift'), g.get('shadows'), g.get('highlights'), g.get('curve', 0.0), g.get('pivot', 0.5))
    key = tuple(tuple(k) if isinstance(k, (list, tuple)) else k for k in key)
    lut = _LUT.get(key)
    if lut is None:
        from . import render as R
        if len(_LUT) > 64: _LUT.clear()
        v = np.arange(256, dtype=np.float32); t = v / 255.0
        mul = g.get('mul') or (1, 1, 1); con = g.get('con', 1.0); lift = g.get('lift') or (0, 0, 0)
        sh_, hl_ = g.get('shadows') or (0, 0, 0), g.get('highlights') or (0, 0, 0)
        cv_ = R._curve_lut(g['curve'], g.get('pivot', 0.5)).astype(np.float32) if g.get('curve', 0.0) > 0.003 else None
        lut = np.empty((256, 1, 3), np.uint8)
        for c in range(3):
            x = v + (1 - t) ** 2 * sh_[c] + t ** 2 * hl_[c]
            x = np.clip(x * mul[c] * con + lift[c] - (con - 1) * 110 * mul[c], 0, 255)
            if cv_ is not None: x = np.interp(x, v, cv_)
            lut[:, 0, c] = np.clip(x + 0.5, 0, 255)
        _LUT[key] = lut
    sat = g.get('sat', 1.0)
    if abs(sat - 1.0) > 0.01:
        gray = cv2.cvtColor(dst, cv2.COLOR_BGR2GRAY)
        cv2.addWeighted(dst, sat, cv2.merge([gray, gray, gray]), 1 - sat, 0, dst=dst)
    cv2.LUT(dst, lut, dst=dst)
