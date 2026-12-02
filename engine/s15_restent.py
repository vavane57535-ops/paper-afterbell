"""Briques de la SCÈNE 15 « Ceux qui restent » (scenes/s15_ceux_qui_restent.py), ajoutées SANS modifier les autres fichiers
du moteur : elles s'enregistrent dans ui.UI et fx.FX à l'import (le rendu part d'un fork : les processus héritent).
Le dessin de la notification reprend celui de engine/s19_retour.py (ui_notif) : même carte, mêmes places, pour que les
« … a essayé de rejoindre » de la scène 15 et les « … a rejoint le serveur » de la scène 19 se répondent.

  ui 's15_notif'   notification GRISE en haut à droite : initiale du PNJ (avatar désaturé), nom, pastille « Membre »,
                   « a essayé de rejoindre le serveur » + « invitations désactivées » (petit panneau sens interdit gris) ;
                   glisse depuis la droite, les anciennes descendent d'une place et s'effacent au-delà de `nmax`.
  fx 's15_etincelle' la petite étincelle rouge et noire qui meurt dans la paume d'Ashura (« Plus de chaos ») : trois
                   crépitements de plus en plus faibles, puis une fumerolle grise.
  fx 's15_cadran'  (couche 'under') redessine « MM:SS » sur le cadran de la tour avec le flou de profondeur DU PLAN
                   (D.bg['dof']) : le décor le dessine avec le flou par défaut, illisible dans les inserts serrés.
Couleurs des paramètres : BGR sauf les '#rrggbb'."""
import math
import numpy as np
import cv2
from . import fx as _fx, ui as _ui
from .gfx import W, H, hexc, fill_poly

GRIS = '#80848e'
GRIS_TEXTE = '#b5bac1'
ROUGE_SOURD = '#a8474b'
PNJ = [('Kévin', '#8a93a6'), ('Inès', '#a68f97'), ('Nina', '#8fa18c'), ('Yanis', '#a69a86'), ('Max', '#978fa8'),
       ('Lola', '#a8959b'), ('Sami', '#869ea2'), ('Tom', '#a39886'), ('Mehdi', '#8e95a8'), ('Clara', '#a8939f')]


def _ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def _sens_interdit(dst, x, y, r, al):
    """petit panneau rond barré (invitations désactivées), gris"""
    _ui.cv2_disc(dst, x, y, r, hexc(ROUGE_SOURD), al)
    fill_poly(dst, np.array([[x - r * 0.62, y - r * 0.2], [x + r * 0.62, y - r * 0.2], [x + r * 0.62, y + r * 0.2],
                             [x - r * 0.62, y + r * 0.2]], np.float32), hexc('#e8e8ea'), al)


def ui_notif(dst, f, p):
    """p: nom, col (avatar), texte, sous, t, dur, f0, moves=[(image absolue, place)], nmax, scale"""
    t = p['t']; dur = p.get('dur', 90); fa = p.get('f0', 0) + t
    mv = p.get('moves') or [(p.get('f0', 0), 0)]
    cur = float(mv[0][1])
    for (fm, sl) in mv[1:]:
        if fa >= fm: cur = cur + (sl - cur) * _ease((fa - fm + 1) / 4.0)
    k_in = _ease((t + 1) / 6.0)
    k_out = _ease((dur - t) / 6.0)
    nmax = p.get('nmax', 3.2)
    k_slot = max(0.0, min(1.0, nmax - cur))
    k = min(k_in, k_out, k_slot)
    if k <= 0.01: return
    s = p.get('scale', 1.0)
    role = 'membre'
    title = p.get('nom', '?')
    av = int(78 * s); pad = 17 * s
    tsz = int(36 * s); msz = int(31 * s); ssz = int(27 * s)
    text = p.get('texte', 'a essayé de rejoindre le serveur')
    sous = p.get('sous', 'invitations désactivées')
    wt = max(_ui.text_w(title, 'mont', tsz) + 14 * s + _ui.text_w(_ui.ROLES[role][0].upper(), 'montbold', int(20 * s)) + 60 * s,
             _ui.text_w(text, 'monts', msz), _ui.text_w(sous, 'monts', ssz) + 40 * s)
    w = min(W * 0.46, av + 3 * pad + wt)
    h = pad * 2 + tsz * 1.2 + msz * 1.25 + ssz * 1.25
    x1 = W * (1 - 0.035) + (1 - min(k_in, k_out)) * (w + 90) + (1 - k_slot) * 60
    y0 = H * 0.045 + cur * (h + 12 * s)
    x0 = x1 - w
    fill_poly(dst, _ui.rrect(x0 + 6, y0 + 8, x1 + 6, y0 + h + 8, 16 * s), (0, 0, 0), 0.35 * k)
    fill_poly(dst, _ui.rrect(x0, y0, x1, y0 + h, 16 * s), hexc(_ui.KIT['card']), 0.94 * k)
    fill_poly(dst, _ui.rrect(x0, y0, x0 + 8 * s, y0 + h, 4 * s), hexc(GRIS), k)                  # liseré gris
    ax, ay = x0 + pad + 6 * s, y0 + pad
    _ui.cv2_disc(dst, ax + av / 2, ay + av / 2, av / 2, hexc(p.get('col', '#8a93a6')), k * 0.85)
    _ui.put_text(dst, title[:1].upper(), ax + av / 2, ay + av / 2, 'montb', int(av * 0.55), '#e6e6e8', anchor='cm', alpha=k * 0.9)
    tx = ax + av + pad
    _ui.put_text(dst, title, tx, y0 + pad - 4 * s, 'mont', tsz, GRIS_TEXTE, alpha=k)
    _ui.role_pill(dst, tx + _ui.text_w(title, 'mont', tsz) + 14 * s, y0 + pad + 2 * s, role, int(20 * s), k)
    yy = y0 + pad + tsz * 1.2
    _ui.put_text(dst, text, tx, yy, 'monts', msz, _ui.KIT['text'], alpha=k * 0.92)
    yy += msz * 1.25
    _sens_interdit(dst, tx + 13 * s, yy + ssz * 0.62, 12 * s, k)
    _ui.put_text(dst, sous, tx + 34 * s, yy, 'monts', ssz, _ui.KIT['muted'], alpha=k)


def fx_etincelle(dst, cam, age, dur, seed, p):
    """étincelle rouge et noire qui crépite puis meurt (x, y monde : la paume) ; 3 sursauts, puis fumerolle"""
    x, y = p['x'], p['y']
    sx, sy = cam.w2s(x, y)
    z = cam.z
    rr = np.random.default_rng(seed + age // 2)
    bursts = p.get('bursts', (0, 9, 17))
    k = 0.0
    for i, b in enumerate(bursts):
        if b <= age < b + 6: k = max(k, (1.0 - (age - b) / 6.0) * (1.0 - 0.33 * i))
    if k > 0.02:
        g = np.zeros(dst.shape[:2], np.float32)
        cv2.circle(g, (int(sx), int(sy)), max(2, int(4.5 * z * (0.4 + k))), 1.0, -1)
        g = cv2.GaussianBlur(g, (0, 0), max(1.0, 2.6 * z))
        dst[:] = np.clip(dst + g[..., None] * np.array([40, 40, 230], np.float32) * k, 0, 255).astype(dst.dtype)
        for j in range(6):
            a = rr.uniform(0, 2 * math.pi); L = rr.uniform(0.7, 1.4) * 6.0 * z * (0.45 + k)
            pts = [(sx, sy)]
            for q in range(3):
                pts.append((sx + math.cos(a) * L * (q + 1) / 3 + rr.uniform(-1, 1) * 1.0 * z,
                            sy - math.sin(a) * L * (q + 1) / 3 + rr.uniform(-1, 1) * 1.0 * z))
            pts = np.array(pts, np.int32)
            ov = dst.copy()
            cv2.polylines(ov, [pts], False, (14, 6, 10), max(3, int(1.1 * z)), cv2.LINE_AA)       # le noir du chaos
            cv2.polylines(ov, [pts], False, (36, 30, 230), max(2, int(0.6 * z)), cv2.LINE_AA)     # le rouge
            cv2.polylines(ov, [pts], False, (225, 230, 255), max(1, int(0.22 * z)), cv2.LINE_AA)  # cœur clair
            cv2.addWeighted(ov, min(1.0, 1.2 * k), dst, 1 - min(1.0, 1.2 * k), 0, dst)
    t_s = age - bursts[-1] - 4
    if t_s > 0:                                     # la fumerolle grise qui monte et s'efface
        a = max(0.0, 1.0 - t_s / 22.0) * 0.55
        if a > 0.01:
            ov = dst.copy()
            for j in range(3):
                yy = sy - (t_s * 0.55 + j * 3.0) * z * 0.6
                xx = sx + math.sin(t_s * 0.25 + j) * 1.5 * z
                cv2.circle(ov, (int(xx), int(yy)), max(2, int((1.2 + 0.25 * t_s / 4 + j * 0.4) * z)), (150, 146, 150), -1, cv2.LINE_AA)
            ov = cv2.GaussianBlur(ov, (0, 0), 1.2)
            cv2.addWeighted(ov, a, dst, 1 - a, 0, dst)


_CAD = {}


def fx_cadran(dst, cam, age, dur, seed, p):
    """p: f0 (image absolue de départ), depart (secondes affichées à l'image 0), dof (sigma de base du plan),
    pas (secondes décomptées par image ; 1/30 = temps réel)"""
    from . import decor_ecole as de, decor_tour as dt
    sec = max(0, math.ceil(p.get('depart', 540) - (p.get('f0', 0) + age) * p.get('pas', 1 / 30.0) - 1e-6))
    cd = de._cam_dict(cam)
    if abs(cd.get('roll', 0.0)) > 0.01: return
    T = de.TOUR
    P = de.Proj(cd, 'ruines', 1.0, W, H, cd['shx'], cd['shy'])
    X, Y = P.pt(0.0, T['hor_y'], T['d'])
    r = T['hor_r'] * P.s(T['d'])
    if r < 6 or X < -r or X > W + r or Y < -r or Y > H + r: return
    key = (sec, int(r * 4))
    spr = _CAD.get(key)
    if spr is None:
        R = int(r * 1.12) + 4
        c = de.Card(-R, R, -R, R, 1.0)
        c.ellipse(0, 0, r * 0.97, r * 0.97, de.C('#fbf6ec'), grain=0)
        c.pencil([(math.cos(a) * r * 0.97, math.sin(a) * r * 0.97) for a in np.linspace(0, 6.3, 40)], de.C('#1c1424'),
                 max(1.0, r * 0.04), 0.8, seed=3, wob=0.1, over=0)
        dt._txt(c, f'{sec // 60:02d}:{sec % 60:02d}', 0, -r * 0.02, r * 0.42, de.C('#1c1424'), 1.0, 'Black')
        gl = np.zeros((c.h, c.w), np.float32)
        cv2.circle(gl, (R, R), int(r), 1.0, -1)
        gl = cv2.GaussianBlur(gl, (0, 0), max(1.0, r * 0.25))
        c.P += de.C('#ffffff')[None, None, :] * (gl * 0.25)[..., None]
        spr = c.pm8()
        if len(_CAD) > 24: _CAD.clear()
        _CAD[key] = spr
    sig = de.coc('ruines', P.z, T['d'], p.get('dof', 1.0))
    img = de.soft_blur(spr, sig) if sig > 0.4 else spr
    h, w = img.shape[:2]
    de._over(dst, img, int(round(X - w / 2)), int(round(Y - h / 2)))


_ui.UI['s15_notif'] = ui_notif
_fx.FX['s15_cadran'] = fx_cadran
_fx.FX['s15_etincelle'] = fx_etincelle
