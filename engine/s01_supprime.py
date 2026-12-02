"""Effets et interface propres à la SCÈNE 1 « Supprimé » (scenes/s01_supprime.py), enregistrés dans fx.FX et ui.UI à
l'import (le rendu par morceaux part d'un fork : les processus les héritent). Aucun fichier du moteur n'est modifié.

  fx 's01_pnj'       ('under') PNJ en silhouette de papier découpé (aplat pastel, liseré blanc d'autocollant, trait de
                     crayon, pastille de pseudo ; couronne pour le proprio) posé sur l'île du cyberespace. Son état est écrit
                     image par image par la classe Pnj (tâche 'act' : il se fige pendant un arrêt sur image) dans
                     p['etat'][âge] = (x, y, d, rot, face, bras, saut, dis, teinte, alpha, pastille, sx). dis 0..1+ : il part
                     en pixels (carrés qui s'envolent dans le sens de la projection et virent au rouge).
  fx 's01_rayon'     ('over')  rayon rouge GLITCHÉ entre deux points monde (x, y, d) du cyberespace (ou d'un point écran)
  fx 's01_onde'      ('over')  onde d'expulsion : anneau rouge au sol de l'île (ellipse en perspective) qui s'étend
  fx 's01_balayage'  ('over')  bande rouge du scanner qui balaie l'image de haut en bas
  fx 's01_bulle'     ('over')  bulle de discussion de papier au-dessus d'un PNJ (texte lisible, pop puis disparition)
  fx 's01_messages'  ('over')  essaim de messages (petites enveloppes rouges et blanches) qui filent d'un point vers les îles
  fx 's01_viseur'    ('over')  viseur rouge qui glisse d'île en île (points monde) avec une étiquette, puis se verrouille
  ui 's01_avert'     carton d'avertissement (flashs lumineux)
  ui 's01_pile'      pile de notifications en haut à droite (la plus récente en haut, les autres glissent dessous)
  ui 's01_saisie'    barre de saisie du salon + commande tapée + réponse d'erreur rouge
  ui 's01_ecrit'     « Metallix est en train d'écrire… » (trois points qui sautent) en bas à gauche
  ui 's01_compteur'  compteur rouge de Metallix « SERVEURS SUPPRIMÉS » (le chiffre claque quand il change)
  ui 's01_nitro'     le message piégé « Nitro gratuit… » (même carte que la scène 3) + barre d'envoi « 4 000 messages »
  ui 's01_fiche'     fiche rouge du serveur visé (1 024 MEMBRES — PROPRIÉTAIRE : EVAN — CE SOIR : ANNIVERSAIRE)
  ui 's01_titre'     LE GRAND RAID qui glitche puis se stabilise d'un coup sec
  ui 's01_neige'     neige de télé
  ui 's01_liste'     barre des serveurs à gauche (façon Discord) : l'icône du serveur tué tremble, rougit, part en pixels
Couleurs des paramètres : BGR sauf les '#rrggbb'."""
import math
import numpy as np
import cv2
from . import fx as _fx, ui as _ui, gfx
from .gfx import W, H, hexc, glow
from .camera import Cam

D0 = 300.0           # distance caméra -> plan des persos des décors du cyberespace (vue 'ile' : constante)
RED = (26, 42, 255)  # rouge Metallix (BGR) ≈ #ff2a1a


def _ease(u, k='out3'):
    return gfx.ease(min(1.0, max(0.0, u)), k)


def dcam(cam, d):
    """caméra équivalente à la profondeur d (même projection que render.depth_cam pour un décor qui n'est pas « école »)"""
    if not d: return cam
    d = max(float(d), -0.85 * D0)
    s = cam.z * D0 / (D0 + d)
    cy2 = cam.hc + (cam.cy - cam.hc) * cam.z / s
    return Cam(cam.cx, cy2, s, cam.roll, cam.hc, cam.shx, cam.shy)


def sigma_d(cam, d):
    return min(22.0, (0.85 * cam.z + 2.2) * abs(d) / max(1.0, D0 + d)) if d else 0.0


# ------------------------------------------------------------------------------------------- PNJ en papier découpé
def _etat(p, age):
    et = p.get('etat', {})
    a = age
    while a >= 0 and a not in et: a -= 1
    return et.get(a, p['init'])


def fx_pnj(dst, cam0, age, dur, seed, p):
    x, y, d, rot, face, bras, saut, dis, teinte, alpha, pastille, sxk = _etat(p, age)
    if alpha <= 0.01: return
    cam = dcam(cam0, d)
    sig = sigma_d(cam0, d)
    s = cam.z
    h = p.get('h', 34.0)
    forme = p.get('forme', 0)
    hw = h * (0.30 + 0.04 * (forme % 2))
    hr = h * 0.17
    y = y + saut
    body = [(-hw, 0), (hw, 0), (hw * 0.82, h * 0.58), (hw * 0.55, h * 0.66), (-hw * 0.55, h * 0.66), (-hw * 0.82, h * 0.58)]
    if forme == 2:
        body = [(-hw * 1.1, 0), (hw * 1.1, 0), (hw * 0.6, h * 0.64), (-hw * 0.6, h * 0.64)]
    head_c = (0.0, h * 0.66 + hr * 0.92)
    if bras == 'leves':          # surprise / peur : bras en l'air
        arm = [(hw * 0.7, h * 0.56), (hw * 1.35, h * 0.92), (hw * 1.15, h * 0.98), (hw * 0.6, h * 0.64)]
        arm2 = None
    elif bras == 'cours':        # fuite : un bras devant, un derrière
        arm = [(hw * 0.7, h * 0.56), (hw * 1.45, h * 0.50), (hw * 1.40, h * 0.40), (hw * 0.62, h * 0.44)]
        arm2 = [(-hw * 0.7, h * 0.56), (-hw * 1.35, h * 0.28), (-hw * 1.20, h * 0.22), (-hw * 0.62, h * 0.44)]
    elif bras == 'tape':         # tape sur un clavier invisible : bras devant
        arm = [(hw * 0.7, h * 0.56), (hw * 1.40, h * 0.42), (hw * 1.36, h * 0.33), (hw * 0.62, h * 0.44)]
        arm2 = [(-hw * 0.5, h * 0.56), (hw * 0.9, h * 0.40), (hw * 0.86, h * 0.31), (-hw * 0.4, h * 0.44)]
    elif saut > 0.3:             # rire : bras qui montent
        arm = [(hw * 0.7, h * 0.56), (hw * 1.3, h * 0.86), (hw * 1.12, h * 0.9), (hw * 0.62, h * 0.62)]
        arm2 = None
    else:
        arm = [(hw * 0.7, h * 0.56), (hw * 1.25, h * 0.30), (hw * 1.08, h * 0.24), (hw * 0.62, h * 0.44)]
        arm2 = None
    if arm2 is None: arm2 = [(-ax_, ay_) for (ax_, ay_) in arm]
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pivot_y = h * 0.45

    def tw(px, py):              # repère du PNJ -> monde (miroir, rotation autour du ventre, étirement de vitesse)
        px *= face * sxk
        py -= pivot_y
        return x + cr * px - sr * py, y + pivot_y + sr * px + cr * py

    def scr(pts):
        return np.array([cam.w2s(*tw(px, py)) for (px, py) in pts], np.float32)
    head = [(head_c[0] + math.cos(a) * hr, head_c[1] + math.sin(a) * hr) for a in np.linspace(0, 2 * math.pi, 28)]
    parts = [scr(body), scr(head), scr(arm), scr(arm2)]
    allp = np.vstack(parts)
    pad = int(8 + sig * 3 + 1.6 * s)
    x0, y0 = int(allp[:, 0].min()) - pad, int(allp[:, 1].min()) - pad
    x1, y1 = int(allp[:, 0].max()) + pad, int(allp[:, 1].max()) + pad
    ww, hh = x1 - x0, y1 - y0
    if ww <= 2 or hh <= 2 or x1 < -400 or y1 < -400 or x0 > W + 400 or y0 > H + 400: return
    lay = np.zeros((hh, ww, 3), np.uint8)
    msk = np.zeros((hh, ww), np.uint8)
    off = np.array([x0, y0], np.float32)
    col = hexc(p.get('col', '#9ab0d8'))
    if teinte == 'r': col = (40, 40, 235)
    elif teinte == 'w': col = (250, 250, 252)
    bord = max(2, int(round(1.3 * s)))
    for P in parts:                                           # liseré blanc d'autocollant
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.fillPoly(msk, [q], 255, cv2.LINE_AA, 2)
        cv2.polylines(msk, [q], True, 255, bord * 8, cv2.LINE_AA, 2)
        cv2.fillPoly(lay, [q], (240, 244, 246), cv2.LINE_AA, 2)
        cv2.polylines(lay, [q], True, (240, 244, 246), bord * 8, cv2.LINE_AA, 2)
    for P in parts:
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.fillPoly(lay, [q], col, cv2.LINE_AA, 2)
    pen = (64, 33, 44) if teinte != 'r' else (20, 10, 90)
    for P in parts:
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.polylines(lay, [q], True, pen, max(1, int(round(0.35 * s))) * 4, cv2.LINE_AA, 2)
    eye_y = head_c[1] + 0.1 * hr
    for ex in (-0.35, 0.35):                                  # petit visage (deux points ; ronds écarquillés si peur)
        Xe, Ye = cam.w2s(*tw(head_c[0] + ex * hr + 0.25 * hr, eye_y))
        rr = max(1, int(0.32 * s * (1.5 if bras == 'leves' else 1.0)))
        cv2.circle(lay, (int((Xe - x0) * 4), int((Ye - y0) * 4)), rr * 4, (40, 30, 40), -1, cv2.LINE_AA, 2)
    if sig > 0.6:
        lay = cv2.GaussianBlur(lay, (0, 0), sig); msk = cv2.GaussianBlur(msk, (0, 0), sig)
    m = msk.astype(np.float32) / 255.0 * alpha
    flying = []
    if dis > 0:                                               # dissolution en pixels
        life = 0.35
        bs = max(4, int(round(h * s / 13)))
        gh, gw = int(math.ceil(hh / bs)), int(math.ceil(ww / bs))
        r = gfx.rng(int(seed) * 31 + 7)
        jj, ii = np.mgrid[0:gh, 0:gw]
        ddx, ddy = p.get('dis_dir', (0.0, -1.0))
        # ordre : le côté qui reçoit le coup part en premier (dis_dir = sens de la projection, écran)
        proj = (ii / max(1, gw - 1) - 0.5) * (-ddx) + (jj / max(1, gh - 1) - 0.5) * (-ddy)
        thr = np.clip(0.55 * r.random((gh, gw)) + 0.45 * (proj + 0.5), 0.0, 1.0)
        gone = dis > thr
        if gone.any():
            pm = np.zeros((gh * bs, gw * bs), np.float32); pm[:hh, :ww] = m
            pl = np.zeros((gh * bs, gw * bs, 3), np.float32); pl[:hh, :ww] = lay
            msum = cv2.resize(pm, (gw, gh), interpolation=cv2.INTER_AREA)
            csum = cv2.resize(pl * pm[..., None], (gw, gh), interpolation=cv2.INTER_AREA)
            keepm = cv2.resize((~gone).astype(np.float32), (gw * bs, gh * bs), interpolation=cv2.INTER_NEAREST)[:hh, :ww]
            m = m * keepm
            gcol = np.array(p.get('dis_col', RED), np.float32)
            vx = r.normal(ddx * 1.6, 0.7, (gh, gw)); vy = r.normal(ddy * 1.6 - 0.4, 0.7, (gh, gw))
            for j, i in zip(*np.nonzero(gone)):
                ab = (dis - thr[j, i]) / life
                if ab >= 1.0 or msum[j, i] < 0.05: continue
                c = csum[j, i] / max(1e-3, msum[j, i])
                c = c * (1 - ab) + gcol * ab
                sz = bs * (1 - 0.5 * ab)
                cx = x0 + (i + 0.5) * bs + vx[j, i] * ab * bs * 6
                cy = y0 + (j + 0.5) * bs + vy[j, i] * ab * bs * 6
                flying.append((cx, cy, sz, c, (1 - ab) * alpha))
    roi_c = gfx.clip_roi(x0, y0, ww, hh, W, H)
    if roi_c is not None:
        cx0, cy0, cx1, cy1 = roi_c
        mm = m[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0][..., None]
        ll = lay[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
        roi = dst[cy0:cy1, cx0:cx1]
        roi[:] = (ll * mm + roi * (1 - mm)).astype(np.uint8)
    if flying:
        addl = np.zeros_like(dst)
        for (cx, cy, sz, c, a) in flying:
            X0, Y0, X1, Y1 = int(cx - sz / 2), int(cy - sz / 2), int(cx + sz / 2), int(cy + sz / 2)
            if X1 <= 0 or Y1 <= 0 or X0 >= W or Y0 >= H: continue
            sub = dst[max(0, Y0):min(H, Y1), max(0, X0):min(W, X1)]
            sub[:] = (sub * (1 - a) + c * a).astype(np.uint8)
            cv2.rectangle(addl, (X0 - 2, Y0 - 2), (X1 + 2, Y1 + 2), tuple(float(v) * 0.5 * a for v in p.get('dis_col', RED)), -1)
        addl = cv2.GaussianBlur(addl, (0, 0), 5)
        cv2.add(dst, addl, dst)
    # pastille de pseudo (+ couronne du proprio)
    nom = p.get('nom')
    if nom and pastille > 0.02 and dis < 0.15:
        Xn, Yn = cam.w2s(x, y + head_c[1] + hr + 5.0)
        sz = int(max(22, min(46, 1.1 * s * 4.2)))
        role = p.get('role')
        fg = '#f0b232' if role == 'proprietaire' else ('#3aa0ff' if role == 'staff' else '#dbdee1')
        wn = _ui.text_w(nom, 'montbold', sz)
        a = pastille * alpha
        _ui.fill_poly(dst, _ui.rrect(Xn - wn / 2 - sz * 0.5, Yn - sz * 0.8, Xn + wn / 2 + sz * 0.5, Yn + sz * 0.55, sz * 0.6), hexc(_ui.KIT['card2']), 0.85 * a)
        _ui.put_text(dst, nom, Xn, Yn - sz * 0.12, 'montbold', sz, fg, anchor='cm', alpha=0.97 * a)
        if role == 'proprietaire':
            cxr, cyr, rr = Xn, Yn - sz * 1.25, sz * 0.55
            crown = np.array([(cxr - rr, cyr + rr * 0.5), (cxr - rr, cyr - rr * 0.35), (cxr - rr * 0.5, cyr + rr * 0.05), (cxr, cyr - rr * 0.6),
                              (cxr + rr * 0.5, cyr + rr * 0.05), (cxr + rr, cyr - rr * 0.35), (cxr + rr, cyr + rr * 0.5)], np.float32)
            _ui.fill_poly(dst, crown, hexc('#f0b232'), a)


class Pnj:
    """un PNJ de papier piloté par la scène : ses attributs (x, y, d, rot, face, bras, saut, dis, teinte, alpha, pastille, sx)
    sont recopiés à chaque image dans l'effet (tâche 'act' : figée pendant D.hitstop)."""
    CHAMPS = ('x', 'y', 'd', 'rot', 'face', 'bras', 'saut', 'dis', 'teinte', 'alpha', 'pastille', 'sx')

    def __init__(self, D, nom, x, d=0.0, col='#9ab0d8', forme=0, face=1, h=34.0, role=None, dur=None, dis_col=RED, dis_dir=(0.0, -1.0)):
        self.D = D
        self.x, self.y, self.d, self.rot, self.face = float(x), 0.0, float(d), 0.0, face
        self.bras, self.saut, self.dis, self.teinte, self.alpha, self.pastille, self.sx = 'normal', 0.0, 0.0, None, 1.0, 1.0, 1.0
        self.nom = nom
        self.e = D.fx('s01_pnj', dur or (D.N - D.f), 'under', h=h, col=col, nom=nom, forme=forme, role=role, etat={},
                      init=self.etat(), dis_col=dis_col, dis_dir=dis_dir)
        self.e['keep'] = True
        self.vivant = True
        t = D.go(self._tick(), 'act')
        t.wait = 0
        self.e['p']['etat'][0] = self.etat()

    def etat(self):
        return tuple(getattr(self, k) for k in self.CHAMPS)

    def _tick(self):
        while self.vivant:
            age = self.D.f - self.e['t0']
            if age >= self.e['dur']: return
            self.e['p']['etat'][age] = self.etat()
            yield 1

    def fin(self):
        self.vivant = False
        self.e['dur'] = max(0, self.D.f - self.e['t0'] + 1)


# ------------------------------------------------------------------------------------------- rayon rouge glitché
def _pt(cam, a):
    if a is None: return None
    if len(a) == 2: return float(a[0]), float(a[1]), cam.z
    return cam.depth(a[0], a[1], a[2])


def fx_rayon(dst, cam, age, dur, seed, p):
    """p: a=(x, y, d) monde ou sa=(sx, sy) écran ; b=(x, y, d) ; w (px), grow (images), fade, glow"""
    ax, ay, _ = _pt(cam, p['sa']) if p.get('sa') else _pt(cam, p['a'])
    bx, by, _ = _pt(cam, p['b'])
    g = max(1, int(p.get('grow', 2)))
    u = min(1.0, (age + 1) / g)
    ex, ey = ax + (bx - ax) * u, ay + (by - ay) * u
    fade = max(1, int(p.get('fade', 4)))
    k = 1.0 if age < dur - fade else max(0.0, (dur - age) / fade)
    if k <= 0.01: return
    w = float(p.get('w', 30)) * (0.55 + 0.45 * k)
    L = math.hypot(ex - ax, ey - ay) + 1e-6
    nx, ny = -(ey - ay) / L, (ex - ax) / L
    r = np.random.default_rng(int(seed) * 7919 + age * 31 + 3)
    n = 12
    pts = []
    for i in range(n + 1):
        t = i / n
        o = 0.0 if i in (0, n) else r.normal(0.0, w * 0.30)
        pts.append((ax + (ex - ax) * t + nx * o, ay + (ey - ay) * t + ny * o))
    pts = np.array(pts, np.float32)
    q = 4
    sm = np.zeros((H // q, W // q, 3), np.float32)
    cv2.polylines(sm, [np.round(pts / q).astype(np.int32)], False, (40.0, 30.0, 255.0), max(1, int(w * 2.4 / q)), cv2.LINE_AA)
    sm = cv2.GaussianBlur(sm, (0, 0), max(1.0, w * 0.9 / q))
    big = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR) * (0.9 * k * p.get('glow', 1.0))
    dst[:] = np.clip(dst.astype(np.float32) + big, 0, 255).astype(np.uint8)
    ip = np.round(pts).astype(np.int32)
    sh = int(w * 0.35) * (1 if (age // 2) % 2 == 0 else -1)
    cv2.polylines(dst, [ip + np.array([sh, 0], np.int32)], False, (255, 230, 90), max(2, int(w * 0.25)), cv2.LINE_AA)
    cv2.polylines(dst, [ip], False, (36, 24, 240), max(3, int(w * 0.80)), cv2.LINE_AA)
    cv2.polylines(dst, [ip], False, (235, 240, 255), max(2, int(w * 0.28)), cv2.LINE_AA)
    glow(dst, ex, ey, w * 2.2, color=(60, 60, 255), gain=0.9 * k)
    glow(dst, ax, ay, w * 1.6, color=(60, 60, 255), gain=0.7 * k)


# ------------------------------------------------------------------------------------------- onde d'expulsion
def fx_onde(dst, cam, age, dur, seed, p):
    """p: x, d (centre au sol), r0, r1 (rayon monde), flat (aplatissement), w (px), col (BGR)"""
    u = _ease(age / max(1, dur - 1), 'out3')
    r = p.get('r0', 10.0) + (p.get('r1', 400.0) - p.get('r0', 10.0)) * u
    k = (1 - age / max(1, dur)) ** 0.8
    if k <= 0.01: return
    pts = []
    for a in np.linspace(0, 2 * math.pi, 120):
        X, Y, s = cam.depth(p['x'] + math.cos(a) * r, p.get('y', 0.0), p.get('d', 0.0) + math.sin(a) * r * p.get('flat', 0.6))
        pts.append((X, Y))
    pts = np.array(pts, np.float32)
    col = p.get('col', (40, 40, 255))
    wpx = p.get('w', 26.0) * (0.6 + 0.4 * k)
    q = 4
    sm = np.zeros((H // q, W // q, 3), np.float32)
    cv2.polylines(sm, [np.round(pts / q).astype(np.int32)], True, tuple(float(c) for c in col), max(1, int(wpx * 2 / q)), cv2.LINE_AA)
    sm = cv2.GaussianBlur(sm, (0, 0), max(1.0, wpx / q))
    big = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR) * (1.1 * k)
    dst[:] = np.clip(dst.astype(np.float32) + big, 0, 255).astype(np.uint8)
    gfx.line_mask_draw(dst, [np.vstack([pts, pts[:1]])], (230, 236, 255), width=max(2.0, wpx * 0.25), alpha=0.9 * k, additive=False)


# ------------------------------------------------------------------------------------------- bande du scanner
def fx_balayage(dst, cam, age, dur, seed, p):
    """bande rouge qui descend (ou monte) sur toute l'image ; p: sens (1 = vers le bas), larg (px), alpha"""
    u = age / max(1, dur - 1)
    sens = p.get('sens', 1)
    y = -150 + (H + 300) * (u if sens > 0 else 1 - u)
    lg = p.get('larg', 160)
    al = p.get('alpha', 0.55)
    y0, y1 = int(max(0, y - lg)), int(min(H, y + 8))
    if y1 > y0:
        ramp = np.linspace(0.0, 1.0, y1 - y0, dtype=np.float32) ** 2
        if sens < 0: ramp = ramp[::-1]
        sub = dst[y0:y1].astype(np.float32)
        red = np.array([30, 30, 255], np.float32)
        a = (ramp * al)[:, None, None]
        lum = sub.mean(axis=2, keepdims=True)
        sub = sub * (1 - a) + (lum * 0.35 + red * 0.75) * a
        dst[y0:y1] = np.clip(sub, 0, 255).astype(np.uint8)
    yl = int(y)
    if 0 <= yl < H:
        gfx.line_mask_draw(dst, [np.array([(0, yl), (W, yl)], np.float32)], (200, 210, 255), width=4.0, alpha=0.95, additive=False)
        glow(dst, W / 2, yl, W * 0.6, 26, color=(40, 40, 255), gain=0.8)


# ------------------------------------------------------------------------------------------- bulle de discussion
def fx_bulle(dst, cam, age, dur, seed, p):
    """p: x, y (bas de la bulle, monde), dd (profondeur), texte, size (px), col ('#hex' du texte)"""
    c = dcam(cam, p.get('dd', 0.0))
    X, Y = c.w2s(p['x'], p['y'])
    k_in = _ease((age + 1) / 4.0, 'back') if age < 4 else 1.0
    k_out = min(1.0, max(0.0, (dur - age) / 3.0))
    k = min(k_in, 1.15) * k_out
    if k <= 0.02: return
    sz = int(p.get('size', 40))
    txt = p['texte']
    wt = _ui.text_w(txt, 'montbold', sz)
    bw, bh = (wt + sz * 1.1) * k, sz * 1.7 * k
    x0, y1 = X - bw / 2, Y - sz * 0.5 * k
    x0 = min(max(x0, W * 0.03), W * 0.97 - bw)
    y0 = y1 - bh
    a = min(1.0, k_out)
    _ui.fill_poly(dst, _ui.rrect(x0 + 5, y0 + 6, x0 + bw + 5, y1 + 6, bh * 0.4), (0, 0, 0), 0.30 * a)
    tail = np.array([(X - sz * 0.35 * k, y1 - 2), (X + sz * 0.1 * k, y1 - 2), (X - sz * 0.15 * k, Y)], np.float32)
    _ui.fill_poly(dst, tail, (246, 248, 250), a)
    _ui.fill_poly(dst, _ui.rrect(x0, y0, x0 + bw, y1, bh * 0.4), (246, 248, 250), a)
    gfx.line_mask_draw(dst, [np.vstack([_ui.rrect(x0, y0, x0 + bw, y1, bh * 0.4)])], (64, 33, 44), width=3.0, alpha=0.9 * a, additive=False)
    if k > 0.85:
        _ui.put_text(dst, txt, x0 + bw / 2, (y0 + y1) / 2, 'montbold', sz, p.get('col', '#2b2d31'), anchor='cm', alpha=a)


# ------------------------------------------------------------------------------------------- essaim de messages
def fx_messages(dst, cam, age, dur, seed, p):
    """p: src=(sx, sy) écran, n, every (images entre deux départs, fraction ok), vol (images de vol), zone=(x0, y0, x1, y1) écran"""
    r = np.random.default_rng(int(seed) * 13 + 5)
    n = int(p.get('n', 80))
    sx, sy = p.get('src', (W * 0.2, H * 0.7))
    x0z, y0z, x1z, y1z = p.get('zone', (0, 0, W, H * 0.8))
    vol = p.get('vol', 12)
    every = p.get('every', 0.5)
    tx = r.uniform(x0z, x1z, n); ty = r.uniform(y0z, y1z, n)
    bend = r.normal(0, 120, n)
    addl = np.zeros((H // 2, W // 2, 3), np.float32)
    for i in range(n):
        t0 = i * every
        a = age - t0
        if a < 0 or a > vol + 6: continue
        u = min(1.0, a / vol)
        e = 1 - (1 - u) ** 2
        mx, my = (sx + tx[i]) / 2 + bend[i], (sy + ty[i]) / 2 - abs(bend[i]) * 0.6
        def bez(t):
            return ((1 - t) ** 2 * sx + 2 * (1 - t) * t * mx + t * t * tx[i], (1 - t) ** 2 * sy + 2 * (1 - t) * t * my + t * t * ty[i])
        X, Y = bez(e)
        if u < 1:
            tl = [bez(max(0.0, e - 0.18 * j / 4)) for j in range(5)]
            cv2.polylines(addl, [np.round(np.array(tl) / 2).astype(np.int32)], False, (60.0, 60.0, 255.0), 3, cv2.LINE_AA)
            sz = 16
            env = np.array([(X - sz, Y - sz * 0.65), (X + sz, Y - sz * 0.65), (X + sz, Y + sz * 0.65), (X - sz, Y + sz * 0.65)], np.float32)
            _ui.fill_poly(dst, env, (245, 245, 255) if i % 3 else (60, 60, 240), 1.0)
            gfx.line_mask_draw(dst, [np.array([(X - sz, Y - sz * 0.65), (X, Y + sz * 0.1), (X + sz, Y - sz * 0.65)], np.float32)], (40, 30, 160), width=2.5, alpha=1.0, additive=False)
        else:                     # arrivée : petit anneau rouge
            b = (a - vol) / 6.0
            cv2.circle(addl, (int(X / 2), int(Y / 2)), int(4 + 14 * b), (50.0 * (1 - b), 50.0 * (1 - b), 255.0 * (1 - b)), 2, cv2.LINE_AA)
    big = cv2.resize(cv2.GaussianBlur(addl, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_LINEAR)
    dst[:] = np.clip(dst.astype(np.float32) + big, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------- viseur rouge
def _brackets(dst, X, Y, R, col, wpx, a):
    segs = []
    L = R * 0.45
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            cx, cy = X + sx_ * R, Y + sy_ * R
            segs.append(np.array([(cx - sx_ * L, cy), (cx, cy), (cx, cy - sy_ * L)], np.float32))
    gfx.line_mask_draw(dst, segs, col, width=wpx, alpha=a, additive=False)


def fx_viseur(dst, cam, age, dur, seed, p):
    """p: stops=[(âge, x, y, d, étiquette)] (le viseur file de l'un à l'autre en 5 images, ease out), lock=âge du verrouillage,
    lock_label, R (px)"""
    stops = p['stops']
    pos = []
    if p.get('vue') == 'large':          # vue large du cyberespace : la distance de la caméra dépend du zoom
        from . import decor_cyber as dc
        cd = dc._cam_dict(cam)
        P = dc.Proj(cd, 'large', 1.0, W, H, cd['shx'], cd['shy'])
        prj = lambda x, y, d: P.pt(x, y, d)
    elif isinstance(p.get('vue'), (tuple, list)) and p['vue'][0] == 'ecole':     # décor de l'école : ('ecole', 'cour')
        from . import decor_ecole as de
        cd = de._cam_dict(cam)
        P = de.Proj(cd, p['vue'][1], 1.0, W, H, cd['shx'], cd['shy'])
        prj = lambda x, y, d: P.pt(x, y, d)
    else:
        prj = lambda x, y, d: cam.depth(x, y, d)[:2]
    for (a, x, y, d, lab) in stops:
        X, Y = prj(x, y, d)
        pos.append((a, X, Y, lab))
    cur = pos[0]
    X, Y = pos[0][1], pos[0][2]
    lab = None
    for i, (a, Xs, Ys, lb) in enumerate(pos):
        if age >= a:
            if i == 0: X, Y = Xs, Ys
            else:
                pa, pX, pY = pos[i - 1][0], pos[i - 1][1], pos[i - 1][2]
                u = _ease((age - a) / 5.0, 'out3')
                X, Y = pX + (Xs - pX) * u, pY + (Ys - pY) * u
            lab = lb if age - a >= 4 else None
    R = p.get('R', 70.0)
    col = hexc('#ff3020')
    lock = p.get('lock')
    if lock is not None and age >= lock:
        t = age - lock
        k = _ease(t / 4.0, 'out3')
        Rl = R * (2.3 - 1.4 * k)
        _brackets(dst, X, Y, Rl, (255, 249, 240), 7.0, 1.0)
        if t >= 3:
            gfx.line_mask_draw(dst, [np.array([(X - Rl * 1.25, Y), (X - Rl * 0.6, Y)], np.float32), np.array([(X + Rl * 0.6, Y), (X + Rl * 1.25, Y)], np.float32),
                                     np.array([(X, Y - Rl * 1.25), (X, Y - Rl * 0.6)], np.float32), np.array([(X, Y + Rl * 0.6), (X, Y + Rl * 1.25)], np.float32)],
                               col, width=5.0, alpha=1.0, additive=False)
        if t < 3: glow(dst, X, Y, Rl * 1.6, color=(60, 60, 255), gain=0.9)
        if t >= 2 and ((t // 3) % 2 == 0 or t > 10):
            txt = p.get('lock_label', 'CIBLE VERROUILLÉE')
            if not txt: return
            sz = 66
            wt = _ui.text_w(txt, 'vt', sz) + 4 * (len(txt) - 1)        # + l'espacement des lettres
            tx = min(max(X + Rl + 30, W * 0.06), W * 0.94 - wt - 30)
            ty = Y - sz * 0.6
            if tx < X < tx + wt + 30: tx = X - Rl - 30 - wt - 30
            if p.get('label_pos') == 'bas':                 # sous la cible (quand la pile de notifications occupe la droite)
                tx = min(max(X - wt / 2, W * 0.06), W * 0.94 - wt); ty = Y + Rl + 24
            _ui.fill_poly(dst, np.array([(tx - 16, ty - 10), (tx + wt + 16, ty - 10), (tx + wt + 16, ty + sz + 6), (tx - 16, ty + sz + 6)], np.float32), (4, 0, 70), 0.85)
            gfx.line_mask_draw(dst, [np.array([(tx - 16, ty - 10), (tx + wt + 16, ty - 10), (tx + wt + 16, ty + sz + 6), (tx - 16, ty + sz + 6), (tx - 16, ty - 10)], np.float32)],
                               (16, 26, 255), width=4.0, alpha=1.0, additive=False)
            _ui.put_text(dst, txt, tx, ty, 'vt', sz, '#ffe2dc', spacing=4)
        return
    # viseur qui cherche : cercle à arcs qui tourne + croix
    segs = []
    rot = age * 6.0
    for k in range(4):
        a0 = rot + 90 * k + 10; a1 = a0 + 60
        segs.append(np.array([(X + math.cos(math.radians(u)) * R, Y - math.sin(math.radians(u)) * R) for u in np.linspace(a0, a1, 12)], np.float32))
    for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        segs.append(np.array([(X + dx * R * 0.35, Y + dy * R * 0.35), (X + dx * R * 1.35, Y + dy * R * 1.35)], np.float32))
    gfx.line_mask_draw(dst, segs, col, width=4.0, alpha=0.95, additive=False)
    _ui.cv2_disc(dst, X, Y, 4.0, col, 1.0)
    if lab:
        sz = 52
        wt = _ui.text_w(lab, 'vt', sz) + 3 * (len(lab) - 1)
        tx = min(max(X + R * 1.2, W * 0.06), W * 0.94 - wt - 20)
        ty = Y + R * 0.5
        _ui.fill_poly(dst, np.array([(tx - 12, ty - 6), (tx + wt + 12, ty - 6), (tx + wt + 12, ty + sz + 2), (tx - 12, ty + sz + 2)], np.float32), (4, 0, 50), 0.8)
        _ui.put_text(dst, lab, tx, ty, 'vt', sz, '#ffb4a8', spacing=3)


# ------------------------------------------------------------------------------------------- œil rouge (silhouette de dos)
def fx_oeil(dst, cam, age, dur, seed, p):
    """œil rouge qui s'allume sur la silhouette (les vues de dos n'ont pas de point d'œil mesuré) ; attacher au perso avec
    off=(dx, dy) ; p: amt (0..1 ou liste par âge), r (monde), streak (px), allume (images de montée)"""
    X, Y = cam.w2s(p['x'], p['y'])
    up = max(1, int(p.get('allume', 4)))
    k = min(1.0, (age + 1) / up) * min(1.0, max(0.0, (dur - age) / 3.0))
    k *= p.get('amt', 1.0)
    if k <= 0.01: return
    R = p.get('r', 1.1) * cam.z
    fl = 1.0 + 0.08 * math.sin(age * 0.9)
    glow(dst, X, Y, R * 6.0 * fl, color=(30, 30, 255), gain=0.75 * k)
    glow(dst, X, Y, R * 2.2, color=(60, 70, 255), gain=1.0 * k, p=1.4)
    glow(dst, X, Y, R * 0.9, color=(225, 235, 255), gain=1.0 * k, p=1.2)
    st = p.get('streak', 0.0)
    if st > 0: glow(dst, X, Y, R * 16 * st, R * 0.55, color=(40, 40, 255), gain=0.9 * k, p=1.5)


# =========================================================================================== interface
def ui_avert(dst, f, p):
    """carton d'avertissement : fond bleu nuit, panneau, textes centrés (dans la zone de sécurité)"""
    t = p['t']; dur = p.get('dur', 90)
    dst[:] = (40, 14, 8)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    dst[:] = np.clip(dst.astype(np.float32) * (1.15 - 0.4 * np.abs(yy - 0.5)), 0, 255).astype(np.uint8)
    k = min(1.0, (t + 1) / 6.0) * min(1.0, (dur - t) / 6.0)
    cx, cy = W / 2, H * 0.30
    r = 92
    tri = np.array([(cx, cy - r), (cx + r * 1.12, cy + r * 0.85), (cx - r * 1.12, cy + r * 0.85)], np.float32)
    _ui.fill_poly(dst, tri, hexc('#ffcc33'), k)
    _ui.put_text(dst, '!', cx, cy + 18, 'montb', 120, '#1e1f22', anchor='cm', alpha=k)
    _ui.put_text(dst, 'ATTENTION', cx, H * 0.52, 'montb', 96, '#ffffff', anchor='cm', alpha=k, spacing=6)
    _ui.put_text(dst, 'Ce film contient des flashs lumineux', cx, H * 0.65, 'montbold', 62, '#dbe4ff', anchor='cm', alpha=k)
    _ui.put_text(dst, 'et des images qui clignotent.', cx, H * 0.73, 'montbold', 62, '#dbe4ff', anchor='cm', alpha=k)


def _avatar_lettre(dst, X, Y, R, lettre, col, a):
    _ui.cv2_disc(dst, X, Y, R, hexc(col), a)
    _ui.put_text(dst, lettre, X, Y, 'montb', int(R * 1.15), '#ffffff', anchor='cm', alpha=a)


def ui_pile(dst, f, p):
    """pile de notifications en haut à droite : items=[(t_arrivée, titre, texte, couleur du titre '#hex', couleur avatar,
    lettre, liseré '#hex')], la plus récente en haut ; max = nombre visible ; sous le compteur de membres si compteur=True"""
    t = p['t']
    items = [it for it in p['items'] if it[0] <= t]
    if not items: return
    mx = p.get('max', 4)
    s = p.get('scale', 1.0)
    av = 76 * s; pad = 16 * s; tsz = int(34 * s); msz = int(31 * s)
    h = av + 2 * pad
    gap = 12 * s
    y_top = H * 0.045 + (40 * 1.6 + 18 if p.get('compteur', True) else 0)
    fin = p.get('dur')
    k_end = 1.0 if fin is None else min(1.0, max(0.0, (fin - t) / 6.0))
    vis = items[-(mx + 1):]
    n = len(vis)
    for idx, it in enumerate(vis):
        rank = n - 1 - idx                          # 0 = la plus récente
        ta, titre, texte, tcol, acol, lettre, lis = it
        age = t - ta
        # glissement : chaque nouvelle arrivée pousse les autres d'un cran (6 images)
        pos = 0.0
        for jt in items:
            if jt[0] > ta: pos += _ease((t - jt[0] + 1) / 6.0, 'out3')
        if pos > mx - 0.001 + 0.999:
            continue
        a_rank = 1.0 if pos <= mx - 1 else max(0.0, 1.0 - (pos - (mx - 1)))
        k_in = _ease((age + 1) / 6.0, 'out3')
        a = a_rank * k_end
        if a <= 0.01: continue
        wt = max(_ui.text_w(titre, 'mont', tsz), _ui.text_w(texte, 'monts', msz))
        w = min(W * 0.46, av + 3 * pad + wt + 10 * s)
        x1 = W * (1 - 0.035) + (1 - k_in) * (w + 90)
        y0 = y_top + pos * (h + gap)
        x0 = x1 - w
        _ui.fill_poly(dst, _ui.rrect(x0 + 6, y0 + 8, x1 + 6, y0 + h + 8, 16 * s), (0, 0, 0), 0.35 * a)
        _ui.fill_poly(dst, _ui.rrect(x0, y0, x1, y0 + h, 16 * s), hexc(_ui.KIT['card']), 0.96 * a)
        _ui.fill_poly(dst, _ui.rrect(x0, y0, x0 + 8 * s, y0 + h, 4 * s), hexc(lis), a)
        if age < 4:
            _ui.fill_poly(dst, _ui.rrect(x0, y0, x1, y0 + h, 16 * s), hexc(lis), 0.35 * (1 - age / 4.0) * a)
        _avatar_lettre(dst, x0 + pad + 6 * s + av / 2, y0 + h / 2, av / 2, lettre, acol, a)
        tx = x0 + pad * 2 + 6 * s + av
        _ui.put_text(dst, titre, tx, y0 + pad - 2 * s, 'mont', tsz, tcol, alpha=a)
        _ui.put_text(dst, texte, tx, y0 + pad + tsz * 1.2, 'monts', msz, _ui.KIT['text'], alpha=a)


def ui_saisie(dst, f, p):
    """barre de saisie : p: salon, texte, t_tape (début), cps (caractères par image), t_entree, t_err, err, t (auto)"""
    t = p['t']
    k = _ease((t + 1) / 5.0)
    x0, x1 = W * 0.12, W * 0.88
    y0 = H * 0.80
    hh = 118
    yo = (1 - k) * 60
    _ui.fill_poly(dst, _ui.rrect(x0 + 6, y0 + 8 + yo, x1 + 6, y0 + hh + 8 + yo, 22), (0, 0, 0), 0.4 * k)
    _ui.fill_poly(dst, _ui.rrect(x0, y0 + yo, x1, y0 + hh + yo, 22), hexc('#383a40'), 0.97 * k)
    n = int(max(0, (t - p.get('t_tape', 8)) * p.get('cps', 0.6)))
    txt = p['texte'][:n]
    te = p.get('t_entree', 10 ** 6)
    if t >= te: txt = ''
    sz = 64
    tx = x0 + 44
    ty = y0 + hh / 2 + yo
    if not txt:
        _ui.put_text(dst, f"Envoyer un message dans {p.get('salon', '#général')}", tx, ty, 'monts', 50, '#80848e', anchor='lm', alpha=k)
    else:
        if txt.startswith('/'):
            cmd = txt.split(' ')[0]
            _ui.put_text(dst, cmd, tx, ty, 'montbold', sz, '#c9cdfb', anchor='lm', alpha=k)
            rest = txt[len(cmd):]
            if rest: _ui.put_text(dst, rest, tx + _ui.text_w(cmd, 'montbold', sz), ty, 'montbold', sz, '#ffffff', anchor='lm', alpha=k)
        else:
            _ui.put_text(dst, txt, tx, ty, 'montbold', sz, '#ffffff', anchor='lm', alpha=k)
    if (t // 8) % 2 == 0 and t < te:
        cxp = tx + (_ui.text_w(txt, 'montbold', sz) if txt else 0) + 6
        _ui.fill_poly(dst, np.array([(cxp, ty - 34), (cxp + 5, ty - 34), (cxp + 5, ty + 34), (cxp, ty + 34)], np.float32), (255, 255, 255), k)
    if t >= te and t < te + 3:
        _ui.fill_poly(dst, _ui.rrect(x0, y0 + yo, x1, y0 + hh + yo, 22), (255, 255, 255), 0.25 * k)
    # la commande envoyée, puis la réponse rouge
    if t >= te:
        ys = y0 - 150
        _ui.put_text(dst, p['texte'], x0 + 30, ys, 'montbold', 58, '#c9cdfb', anchor='lm', alpha=1.0)
    te2 = p.get('t_err', 10 ** 6)
    if t >= te2:
        u = t - te2
        sc = 1.0 + 0.35 * max(0.0, 1 - u / 4.0)
        err = p.get('err', 'ERREUR : UTILISATEUR INTROUVABLE')
        sz2 = int(78 * sc)
        wt = _ui.text_w(err, 'montb', sz2)
        if wt > W * 0.88:
            sz2 = int(sz2 * W * 0.88 / wt); wt = _ui.text_w(err, 'montb', sz2)
        cy = H * 0.50
        bx0, bx1 = W / 2 - wt / 2 - 40, W / 2 + wt / 2 + 40
        _ui.fill_poly(dst, _ui.rrect(bx0, cy - sz2 * 0.9, bx1, cy + sz2 * 0.9, 18), hexc('#2b0306'), 0.92)
        gfx.line_mask_draw(dst, [np.vstack([_ui.rrect(bx0, cy - sz2 * 0.9, bx1, cy + sz2 * 0.9, 18)])], (40, 40, 242), width=6.0, alpha=1.0, additive=False)
        if u < 14:
            _ui.glitch_text(dst, err, W / 2, cy - sz2 * 0.62, fname='montb', size=sz2, fill='#ff4a4a', f=f, amt=0.8, seed=11, spacing=2)
        else:
            _ui.put_text(dst, err, W / 2, cy, 'montb', sz2, '#ff4a4a', anchor='cm', spacing=2)


def ui_ecrit(dst, f, p):
    """« Metallix est en train d'écrire… » en bas à gauche (3 points qui sautent)"""
    t = p['t']
    nom = p.get('nom', 'Metallix')
    x, y = W * 0.055, H * 0.905
    sz = 40
    for i in range(3):
        b = max(0.0, math.sin((t * 0.35) - i * 0.9))
        _ui.cv2_disc(dst, x + 14 + i * 26, y - b * 10, 8.5, (230, 230, 235), 0.95)
    tx = x + 100
    _ui.put_text(dst, nom, tx, y, 'montb', sz, '#ff3a2a', anchor='lm', stroke=5, stroke_fill='#000000')
    _ui.put_text(dst, " est en train d'écrire…", tx + _ui.text_w(nom, 'montb', sz), y, 'montbold', sz, '#ffffff', anchor='lm', stroke=5, stroke_fill='#000000')


def _scanlines(dst, y0, y1, a=0.18):
    for yy in range(int(max(0, y0)), int(min(H, y1)), 6):
        dst[yy:yy + 2] = (dst[yy:yy + 2] * (1 - a)).astype(np.uint8)


def ui_compteur(dst, f, p):
    """compteur rouge de Metallix ; p: n0, n1, t_change, label, t, px, py, pw ; rouge vif, police VT323, lignes de balayage"""
    t = p['t']
    k = min(1.0, (t + 1) / 3.0)
    label = p.get('label', 'SERVEURS SUPPRIMÉS')
    tc = p.get('t_change', 10 ** 6)
    cx, cy = W * p.get('px', 0.5), H * p.get('py', 0.52)          # px, py, pw : place et largeur de la plaque (fractions de l'image)
    # plaque sombre
    pw, ph = W * p.get('pw', 0.62), H * 0.40
    _ui.fill_poly(dst, np.array([(cx - pw / 2, cy - ph / 2), (cx + pw / 2, cy - ph / 2), (cx + pw / 2, cy + ph / 2), (cx - pw / 2, cy + ph / 2)], np.float32), (2, 0, 26), 0.78 * k)
    gfx.line_mask_draw(dst, [np.array([(cx - pw / 2, cy - ph / 2), (cx + pw / 2, cy - ph / 2), (cx + pw / 2, cy + ph / 2), (cx - pw / 2, cy + ph / 2), (cx - pw / 2, cy - ph / 2)], np.float32)],
                       (30, 40, 255), width=5.0, alpha=k, additive=False)
    _ui.put_text(dst, label, cx, cy - ph * 0.30, 'vt', 84, '#ff6a5a', anchor='cm', alpha=k, spacing=6)
    def fmt(n):
        return f'{n:,}'.replace(',', ' ')
    big = 250
    if t < tc:
        _ui.put_text(dst, fmt(p['n0']), cx, cy + ph * 0.10, 'vt', big, '#ff2a1a', anchor='cm', alpha=k, spacing=8)
    else:
        u = t - tc
        if u < 4:
            _ui.put_text(dst, fmt(p['n0']), cx, cy + ph * 0.10 - u * 40, 'vt', big, '#ff2a1a', anchor='cm', alpha=max(0.0, 1 - u / 4.0), spacing=8)
        sc = 1.0 + 0.5 * max(0.0, 1 - u / 5.0)
        col = '#ffffff' if u < 3 else '#ff2a1a'
        _ui.put_text(dst, fmt(p['n1']), cx, cy + ph * 0.10, 'vt', int(big * sc), col, anchor='cm', spacing=8)
        if u < 8: glow(dst, cx, cy + ph * 0.1, pw * 0.5, ph * 0.3, color=(40, 40, 255), gain=0.8 * (1 - u / 8.0))
    _scanlines(dst, cy - ph / 2, cy + ph / 2, 0.22)


def ui_nitro(dst, f, p):
    """le message piégé (carte de la scène 3) au centre ; p: t, t_envoi (début de l'envoi), n_total, dur_envoi,
    t_essaim (les copies s'envolent)"""
    t = p['t']
    k = _ease((t + 1) / 5.0, 'back')
    te = p.get('t_essaim', 10 ** 6)
    if t >= te:
        k *= max(0.0, 1 - (t - te) / 6.0)
    if k <= 0.01: return
    s = 1.18 * k
    cw, ch = 980 * s, 560 * s
    cx, cy = W * 0.5, H * 0.44
    x0, y0 = cx - cw / 2, cy - ch / 2

    def T(x, y):
        return x0 + x * s, y0 + y * s
    _ui.fill_poly(dst, _ui.rrect(x0 + 10, y0 + 14, x0 + cw + 10, y0 + ch + 14, 26 * s), (0, 0, 0), 0.45)
    _ui.fill_poly(dst, _ui.rrect(x0, y0, x0 + cw, y0 + ch, 26 * s), hexc('#313338'), 0.98)
    ax_, ay_ = T(40, 34)
    _ui.cv2_disc(dst, ax_ + 40 * s, ay_ + 40 * s, 40 * s, hexc('#5a3fd0'), 1.0)
    _gift(dst, ax_ + 40 * s, ay_ + 44 * s, 21 * s, 1.0)
    nx, ny = T(140, 36)
    _ui.put_text(dst, 'Cadeau Anniv', nx, ny, 'montbold', int(38 * s), '#ffffff')
    wtag = _ui.text_w('Cadeau Anniv', 'montbold', int(38 * s))
    _ui.fill_poly(dst, _ui.rrect(nx + wtag + 12 * s, ny + 8 * s, nx + wtag + 110 * s, ny + 44 * s, 7 * s), hexc('#5a6cf0'), 1.0)
    _ui.put_text(dst, 'APPLI', nx + wtag + 61 * s, ny + 26 * s, 'montbold', int(23 * s), '#ffffff', anchor='cm')
    lines = ["Nitro gratuit pour l'anniversaire", 'de ton serveur !', 'Offert à tous les membres']
    for i, ln in enumerate(lines):
        X, Y = T(140, 100 + i * 54)
        _ui.put_text(dst, ln, X, Y, 'monts', int(42 * s), _ui.KIT['text'] if i < 2 else '#ffd166')
    gx0, gy0 = T(140, 290); gx1, gy1 = T(940, 410)
    _ui.fill_poly(dst, _ui.rrect(gx0, gy0, gx1, gy1, 18 * s), hexc('#2b2d31'), 1.0)
    _gift(dst, gx0 + 70 * s, (gy0 + gy1) / 2 + 6 * s, 34 * s, 1.0)
    bx0, by0 = gx0 + 560 * s, gy0 + 28 * s
    bx1, by1 = gx1 - 28 * s, gy1 - 28 * s
    _ui.fill_poly(dst, _ui.rrect(bx0, by0, bx1, by1, 12 * s), hexc(_ui.KIT['green']), 1.0)
    _ui.put_text(dst, 'Récupérer', (bx0 + bx1) / 2, (by0 + by1) / 2, 'montbold', int(36 * s), '#ffffff', anchor='cm')
    _ui.put_text(dst, 'Nitro offert', gx0 + 140 * s, (gy0 + gy1) / 2, 'montbold', int(40 * s), '#ffffff', anchor='lm')
    # barre d'envoi en masse (rouge, langage de Metallix)
    t_env = p.get('t_envoi', 10 ** 6)
    if t >= t_env:
        u = min(1.0, (t - t_env) / max(1, p.get('dur_envoi', 40)))
        u = _ease(u, 'in3') if u < 1 else 1.0
        n = int(round(p.get('n_total', 4000) * u))
        bx0, by0 = T(40, 452); bx1, by1 = T(940, 530)
        _ui.fill_poly(dst, np.array([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], np.float32), (2, 0, 30), 1.0)
        _ui.fill_poly(dst, np.array([(bx0, by0), (bx0 + (bx1 - bx0) * u, by0), (bx0 + (bx1 - bx0) * u, by1), (bx0, by1)], np.float32), (24, 30, 210), 1.0)
        txt = f"ENVOI : {n:,} / {p.get('n_total', 4000):,} MESSAGES".replace(',', ' ')
        _ui.put_text(dst, txt, (bx0 + bx1) / 2, (by0 + by1) / 2, 'vt', int(60 * s), '#ffe2dc', anchor='cm', spacing=3)
    if t >= te:      # les copies s'envolent dans toutes les directions
        u = t - te
        r = np.random.default_rng(5)
        for i in range(26):
            ang = r.uniform(0, 2 * math.pi); sp = r.uniform(60, 130)
            d_ = sp * u
            X, Y = cx + math.cos(ang) * d_, cy + math.sin(ang) * d_ * 0.7
            sc = max(0.06, 0.22 - 0.012 * u)
            ww, hh = 980 * sc, 560 * sc
            al = max(0.0, 1 - u / 16.0)
            _ui.fill_poly(dst, _ui.rrect(X - ww / 2, Y - hh / 2, X + ww / 2, Y + hh / 2, 8), hexc('#313338'), al)
            _ui.fill_poly(dst, _ui.rrect(X - ww * 0.42, Y + hh * 0.1, X + ww * 0.42, Y + hh * 0.38, 4), hexc(_ui.KIT['green']), al)
            _ui.cv2_disc(dst, X - ww * 0.36, Y - hh * 0.22, hh * 0.14, hexc('#5a3fd0'), al)


def _gift(dst, X, Y, rr, al):
    _ui.fill_poly(dst, _ui.rrect(X - rr, Y - rr * 0.55, X + rr, Y + rr, rr * 0.15), hexc('#e84a5f'), al)
    _ui.fill_poly(dst, _ui.rrect(X - rr * 1.12, Y - rr * 0.85, X + rr * 1.12, Y - rr * 0.35, rr * 0.12), hexc('#ff6b81'), al)
    _ui.fill_poly(dst, _ui.rrect(X - rr * 0.16, Y - rr * 0.85, X + rr * 0.16, Y + rr, 2), hexc('#ffd166'), al)
    for sg in (-1, 1):
        _ui.fill_poly(dst, np.array([(X, Y - rr * 0.85), (X + sg * rr * 0.75, Y - rr * 1.35), (X + sg * rr * 0.45, Y - rr * 0.8)], np.float32), hexc('#ffd166'), al)


def ui_fiche(dst, f, p):
    """fiche rouge du serveur visé ; p: lignes=[(texte, '#hex')], t0 (début), cps (car./image), titre"""
    t = p['t'] - p.get('t0', 0)
    if t < 0: return
    k = _ease((t + 1) / 5.0, 'out3')
    x0, y0 = W * p.get('x', 0.055), H * 0.20          # x : bord gauche de la fiche (fraction de l'image ; 0,445 = moitié droite)
    w, hh = W * 0.50, H * 0.50
    x0 += (1 - k) * 80 * (1 if p.get('x', 0.055) > 0.3 else -1)
    _ui.fill_poly(dst, np.array([(x0, y0), (x0 + w, y0), (x0 + w, y0 + hh), (x0, y0 + hh)], np.float32), (4, 0, 60), 0.86 * k)
    gfx.line_mask_draw(dst, [np.array([(x0, y0), (x0 + w, y0), (x0 + w, y0 + hh), (x0, y0 + hh), (x0, y0)], np.float32)], (16, 26, 255), width=7.0, alpha=k, additive=False)
    titre = p.get('titre', 'CIBLE VERROUILLÉE')
    _ui.fill_poly(dst, np.array([(x0, y0), (x0 + w, y0), (x0 + w, y0 + 96), (x0, y0 + 96)], np.float32), (0, 15, 190), k)
    _ui.put_text(dst, titre, x0 + 34, y0 + 48, 'vt', 80, '#fff9f0', anchor='lm', alpha=k, spacing=5)
    av = 150
    _ui.cv2_disc(dst, x0 + w - 40 - av / 2, y0 + 96 + 30 + av / 2, av / 2 + 6, (16, 26, 255), k)
    gfx.over_pm(dst, _ui.avatar_pm('evan', av, '#1e1f22', mono='red'), int(x0 + w - 40 - av), int(y0 + 96 + 30), k)
    cps = p.get('cps', 1.4)
    yy = y0 + 140
    budget = t * cps
    for (txt, col) in p['lignes']:
        n = int(max(0, min(len(txt), budget)))
        budget -= len(txt) + 4
        if n <= 0: break
        _ui.put_text(dst, txt[:n], x0 + 34, yy, 'vt', 74, col, alpha=k, spacing=3)
        yy += 92
    _scanlines(dst, y0, y0 + hh, 0.16)


def ui_titre(dst, f, p):
    """LE GRAND RAID : glitch jusqu'à t_stab, puis net (coup sec) ; p: t, t_stab"""
    t = p['t']
    ts = p.get('t_stab', 30)
    txt = p.get('texte', 'LE GRAND RAID')
    sz = 236
    wt = _ui.text_w(txt, 'montb', sz)
    if wt > W * 0.86: sz = int(sz * W * 0.86 / wt)
    y = H * 0.40
    if t < ts:
        amt = 1.0 if t < ts - 6 else 0.6
        _ui.glitch_text(dst, txt, W / 2, y, fname='montb', size=sz, fill='#ffffff', f=f * 3 + t, amt=amt, seed=7, spacing=10, ghost='#ff2a1a')
        r = np.random.default_rng(f)
        if r.random() < 0.6:
            _ui.glitch_text(dst, txt, W / 2 - 14, y + 4, fname='montb', size=sz, fill='#3ad8ff', f=f * 5 + 1, amt=amt, seed=3, spacing=10, alpha=0.45)
    else:
        u = t - ts
        sc = 1.0 + 0.12 * max(0.0, 1 - u / 4.0)
        s2 = int(sz * sc)
        if u < 10:
            _ui.put_text(dst, txt, W / 2 + 8, y + s2 * 0.6, 'montb', s2, '#ff2a1a', anchor='cm', spacing=10, alpha=0.7 * (1 - u / 10.0))
        _ui.put_text(dst, txt, W / 2, y + s2 * 0.6, 'montb', s2, '#ffffff', anchor='cm', spacing=10)
        gfx.line_mask_draw(dst, [np.array([(W / 2 - wt * 0.42, y + sz * 1.32), (W / 2 + wt * 0.42, y + sz * 1.32)], np.float32)], (30, 40, 255), width=8.0, alpha=1.0, additive=False)
        if u < 8: glow(dst, W / 2, y + sz * 0.6, wt * 0.6, sz * 0.8, color=(60, 60, 255), gain=0.7 * (1 - u / 8.0))


def ui_neige(dst, f, p):
    """neige de télé plein écran ; p: alpha (0..1), t"""
    a = p.get('alpha', 1.0)
    t = p['t']; dur = p.get('dur', 30)
    a *= min(1.0, (t + 1) / 2.0)
    r = np.random.default_rng(f * 17 + 3)
    n = r.integers(0, 255, (H // 3, W // 3), dtype=np.uint8)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST)
    nb = cv2.cvtColor(n, cv2.COLOR_GRAY2BGR).astype(np.float32)
    band = int((t * 37) % H)
    nb[max(0, band - 40):band] *= 1.4
    dst[:] = np.clip(dst * (1 - a) + nb * a, 0, 255).astype(np.uint8)
    _scanlines(dst, 0, H, 0.25)


def ui_liste(dst, f, p):
    """barre des serveurs à gauche (façon Discord, sans logo) : icônes rondes empilées ; l'icône `cible` tremble, vire au rouge
    et part en pixels à t_suppr, les suivantes remontent ; p: icones=[(lettres, '#hex')], cible, t_suppr, nom (bulle de nom
    de la cible, affichée tant qu'elle existe), t, dur"""
    t = p['t']; dur = p.get('dur')
    k = _ease((t + 1) / 6.0, 'out3')
    if dur is not None: k *= min(1.0, max(0.0, (dur - t) / 5.0))
    if k <= 0.01: return
    icons = p['icones']; ci = p.get('cible', 2); ts = p.get('t_suppr', 10 ** 6)
    sl = (1 - k) * 190
    bw = 168
    _ui.fill_poly(dst, np.array([(0, 0), (bw - sl, 0), (bw - sl, H), (0, H)], np.float32), hexc('#1e1f22'), 0.95 * min(1.0, k * 1.3))
    gfx.line_mask_draw(dst, [np.array([(bw - sl, 0), (bw - sl, H)], np.float32)], (255, 255, 255), width=2.0, alpha=0.06, additive=True)
    R = 52; gap = 22; y = 96
    xc = bw / 2 - sl
    u_up = _ease(min(1.0, max(0.0, (t - ts - 15) / 7.0)), 'out3')
    for i, (lt, col) in enumerate(icons):
        yy = y + i * (2 * R + gap) + R
        if i > ci: yy -= u_up * (2 * R + gap)
        if i == ci:
            u = t - ts
            if u >= 15: continue
            X = xc + (math.sin(u * 2.3) * 7 * min(1.0, u / 3.0) if 0 <= u < 8 else 0.0)
            red = min(1.0, max(0.0, u / 5.0)) if u >= 0 else 0.0
            c0 = np.array(hexc(col), np.float32)
            cc = tuple(float(v) for v in c0 * (1 - red) + np.array(RED, np.float32) * red)
            if u < 7:
                _ui.cv2_disc(dst, X, yy, R + 7, (255, 255, 255), 0.9 * k)                 # pastille blanche : serveur ouvert
                _ui.cv2_disc(dst, X, yy, R, cc, k)
                _ui.put_text(dst, lt, X, yy, 'montb', 40, '#ffffff', anchor='cm', alpha=k)
                if u < 0:                                                              # nom du serveur (bulle à droite)
                    nm = p.get('nom', '')
                    if nm:
                        wt = _ui.text_w(nm, 'montb', 34)
                        bx = X + R + 30
                        _ui.fill_poly(dst, _ui.rrect(bx, yy - 32, bx + wt + 40, yy + 32, 14), (12, 12, 14), 0.92 * k)
                        _ui.fill_poly(dst, np.array([(bx - 10, yy), (bx + 2, yy - 10), (bx + 2, yy + 10)], np.float32), (12, 12, 14), 0.92 * k)
                        _ui.put_text(dst, nm, bx + 20, yy, 'montb', 34, '#f2f3f5', anchor='lm', alpha=k)
                    gfx.line_mask_draw(dst, [np.array([(0, yy - 26), (0, yy + 26)], np.float32)], (255, 255, 255), width=12.0, alpha=k, additive=False)
            else:                                                                      # part en pixels (carrés rouges qui s'envolent)
                r = gfx.rng(int(f) * 0 + 77)
                v = (u - 7) / 8.0
                for j in range(26):
                    a0 = r.uniform(0, 2 * math.pi); sp = r.uniform(40, 150); s0 = r.uniform(9, 20)
                    px = X + math.cos(a0) * sp * v + r.normal(0, 18); py = yy + math.sin(a0) * sp * v - 60 * v * v + r.normal(0, 18)
                    s_ = s0 * (1 - v)
                    if s_ < 1: continue
                    cv2.rectangle(dst, (int(px - s_ / 2), int(py - s_ / 2)), (int(px + s_ / 2), int(py + s_ / 2)), RED if j % 3 else (230, 235, 255), -1)
                glow(dst, X, yy, R * 2.2, color=(40, 40, 255), gain=0.8 * (1 - v))
            continue
        _ui.cv2_disc(dst, xc, yy, R, hexc(col), k)
        _ui.put_text(dst, lt, xc, yy, 'montb', 40, '#ffffff', anchor='cm', alpha=k)


_fx.FX['s01_pnj'] = fx_pnj
_fx.FX['s01_rayon'] = fx_rayon
_fx.FX['s01_onde'] = fx_onde
_fx.FX['s01_balayage'] = fx_balayage
_fx.FX['s01_bulle'] = fx_bulle
_fx.FX['s01_messages'] = fx_messages
_fx.FX['s01_viseur'] = fx_viseur
_fx.FX['s01_oeil'] = fx_oeil
for _k, _f in (('s01_avert', ui_avert), ('s01_pile', ui_pile), ('s01_saisie', ui_saisie), ('s01_ecrit', ui_ecrit),
               ('s01_compteur', ui_compteur), ('s01_nitro', ui_nitro), ('s01_fiche', ui_fiche), ('s01_titre', ui_titre),
               ('s01_neige', ui_neige), ('s01_liste', ui_liste)):
    _ui.UI[_k] = _f
