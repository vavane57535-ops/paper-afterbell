"""Planches -> images alignées (orientation canonique : regarde à DROITE), ancres, recolorations, cache.

Les images viennent de engine/catalog.py (sheet_rgba.png + boxes.json + catalogue/<clé>.json facultatif).
Une image est désignée par son id de boxes.json (« r13_21 »).

Ancre d'une image :
  - au sol (air=False) : ax = centre de gravité du corps (couleurs du corps), ay = bas de l'image (les pieds)
  - en l'air (air=True, ou ancre « centre » du catalogue) : ay = centre de gravité + (pieds - centre) de la pose debout,
    pour que le corps reste à la même hauteur qu'un perso debout (boules, sauts, projections).
"""
import math
import numpy as np
import cv2
from . import catalog

# recolorations (forme super, etc.) : couleur exacte de la planche -> nouvelle couleur (RGB)
SKINS = {
    'gold': {(0, 64, 232): (255, 238, 110), (0, 32, 152): (240, 190, 40), (0, 0, 96): (184, 122, 14), (0, 152, 0): (210, 20, 20)},
    'fire': {(248, 32, 0): (255, 150, 44), (184, 0, 0): (250, 80, 18), (112, 0, 0): (186, 34, 8)},
}
# couleurs du corps imposées (sinon détectées : les 3 couleurs saturées les plus fréquentes de la pose debout)
BODY = {
    'evan': [(0, 64, 232), (0, 32, 152), (0, 0, 96)],
    'erzo': [(248, 32, 0), (184, 0, 0), (112, 0, 0)],
}
# ------------------------------------------------------------------ ÉCHELLES : deux familles de planches
# Les planches n'ont pas toutes la même taille de pixel. On les range en deux FAMILLES, chacune avec un facteur ENTIER
# (taille d'un pixel de planche à l'écran au plan de référence) :
#   « x3 » : petites planches GBA natives (Sonic Advance 3, Sonic Battle) -> x3   Evan 33 px -> 99, Erzo 34 -> 102,
#            Sasaki 31 -> 93, Ashura 35 -> 105, evan_alt 33 -> 99, erzo_alt 37 -> 111
#   « x2 » : grandes planches custom                                      -> x2   Metallix 54 -> 108, Ink 48 -> 96,
#            Hanane 49 -> 98, Luna 46 -> 92, Darky 56 -> 112
# (hauteurs debout : catalogue/<clé>.json « hauteur_debout_px »). L'unité du MONDE reste 1 px d'une planche « x3 » :
# un perso « x3 » est dessiné à l'échelle 1, un perso « x2 » à 2/3 (ses pixels sont 2/3 de ceux d'Evan, partout).
# Au zoom z = 3 les deux familles tombent sur des pixels entiers (x3 et x2).
# Règle (garde-fou du Director) : dans un plan, tous les persos d'une même famille ont la même taille de pixel.
FAMILLE = {'evan': 'x3', 'evan_alt': 'x3', 'erzo': 'x3', 'erzo_alt': 'x3', 'sasaki': 'x3', 'ashura': 'x3',
           'metallix': 'x2', 'ink': 'x2', 'luna': 'x2', 'hanane': 'x2', 'darky': 'x2'}
FACTEUR = {'x3': 3, 'x2': 2}
REF = 3                      # facteur de la famille qui sert d'unité du monde
# échelle imposée par perso (remplace celle de sa famille ; le garde-fou signale alors un écart dans la famille)
SCALE = {}


def family(name):
    """famille d'échelle d'une planche ('x3' | 'x2'). Planche inconnue : 'x2' si le perso debout fait >= 42 px."""
    f = FAMILLE.get(name)
    if f: return f
    try:
        h = catalog.get(name).height
    except Exception:
        h = None
    return 'x2' if (h or 0) >= 42 else 'x3'


def base_scale(name):
    """échelle d'affichage (unités monde par pixel de planche) de la planche `name`"""
    if name in SCALE: return float(SCALE[name])
    return FACTEUR[family(name)] / float(REF)


def film_height(name):
    """hauteur du perso debout en « pixels film » (planche x facteur de la famille) : 99 pour Evan, 108 pour Metallix"""
    h = catalog.get(name).height
    return None if h is None else h * FACTEUR[family(name)]


# couleurs du noyau / des tuyères (détection automatique : composantes rouges du sprite)
CORE = {}      # (clé, id) -> (x, y) du centre du noyau dans l'image de la planche (boîte de boxes.json, x droite, y bas)
THRUST = {}    # (clé, id) -> [(x, y), …] tuyères (bouts des semelles) dans l'image de la planche


def recolor_rgba(rgba, mapping):
    out = rgba.copy()
    v = rgba[..., 0].astype(np.uint32) << 16 | rgba[..., 1].astype(np.uint32) << 8 | rgba[..., 2].astype(np.uint32)
    for src, dst in mapping.items():
        m = (v == (src[0] << 16 | src[1] << 8 | src[2])) & (rgba[..., 3] > 0)
        out[m, 0], out[m, 1], out[m, 2] = dst
    return out


def detect_body(rgba, n=3):
    al = rgba[..., 3] > 0
    px = rgba[al][:, :3].astype(np.int32)
    if len(px) == 0: return None
    sat = px.max(1) - px.min(1)
    px = px[sat > 60]
    if len(px) < 12: return None
    cols, cnt = np.unique(px, axis=0, return_counts=True)
    o = np.argsort(-cnt)[:n]
    return [tuple(int(c) for c in cols[i]) for i in o]


class Frame:
    __slots__ = ('rgba', 'ax', 'ay', 'w', 'h', 'cx', 'cy', 'key', 'tx', 'ty', 'bw', 'flip')

    def __init__(self, rgba, ax, ay, cx, cy, key, tx=0, ty=0, bw=None, flip=False):
        self.rgba = rgba; self.h, self.w = rgba.shape[:2]; self.ax = ax; self.ay = ay; self.cx = cx; self.cy = cy; self.key = key
        self.tx, self.ty, self.bw, self.flip = tx, ty, (bw if bw is not None else self.w), flip   # rognage dans la boîte, miroir

    def from_box(self, x, y):
        """point de l'image de la planche (boîte de boxes.json, x droite, y bas) -> coordonnées de cette image alignée"""
        x, y = x - self.tx, y - self.ty
        if self.flip: x = self.w - x
        return x, y

    def mask(self):
        return self.rgba[..., 3] > 0


class Sheet:
    def __init__(self, name):
        self.name = name
        self.cat = catalog.get(name)
        self.faces = self.cat.faces
        self.anims = self.cat.anims          # partagé avec le catalogue (Catalog.define y ajoute aussi)
        self.frames = {}
        self.family = family(name)
        self.scale = base_scale(name)        # unités monde par pixel de planche (1 pour « x3 », 2/3 pour « x2 »)
        st = self.cat.crop(self.cat.stand_id)
        self.body = None
        self.body = BODY.get(name) or detect_body(st)
        f = self._extract(self.cat.stand_id, self.faces, air=False)
        k = self.scale
        self.c0 = f.ay - f.cy                 # pieds - centre de gravité (pose debout), en px de PLANCHE
        self.stand_h_px = f.h                 # en px de planche
        # tout ce qui suit est en unités du MONDE (échelle de la famille appliquée)
        self.stand_h = f.h * k
        self.stand_w = f.w * k
        self.hw = max(4.0, f.w * 0.36 * k)   # demi-largeur du corps (distance de contact par défaut)
        self.head = f.h * 0.76 * k           # hauteur des yeux / du visage au-dessus des pieds
        self._cache = {}

    # ------------------------------------------------------------------ API
    def anim(self, spec, faces=None):
        return self.cat.anim(spec, faces)

    def add_anim(self, name, frames, fps=12, loop='once', faces=None, contact=None, ancre='pieds'):
        boucle = {'loop': 'propre', 'once': 'non'}.get(loop, loop)
        return self.cat.define(name, frames, faces or self.faces, fps, boucle, contact, ancre)

    def _extract(self, gk, faces, air):
        sub = self.cat.crop(gk)
        al = sub[..., 3] > 0
        if not al.any():
            h, w = sub.shape[:2]
            return Frame(sub, w / 2, h, w / 2, h / 2, gk)
        ys, xs = np.where(al)
        ty, tx = int(ys.min()), int(xs.min())
        sub = sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        flip = faces == 'L'
        if flip: sub = sub[:, ::-1].copy()
        al = sub[..., 3] > 0
        hh, ww = al.shape
        m = al
        body = getattr(self, 'body', None)
        if body:
            bm = np.zeros_like(al)
            for (r, g_, b_) in body:
                bm |= (sub[..., 0] == r) & (sub[..., 1] == g_) & (sub[..., 2] == b_) & al
            if bm.sum() >= 12: m = bm
        ys, xs = np.where(m)
        cx = xs.mean() + 0.5; cy = ys.mean() + 0.5
        ax = round(cx)
        ay = hh if not air else None
        return Frame(np.ascontiguousarray(sub), ax, ay, cx, cy, gk, tx, ty, ww, flip)

    def frame(self, gk, faces=None, air=False):
        faces = faces or self.faces
        key = (gk, faces, air)
        f = self.frames.get(key)
        if f is None:
            f = self._extract(gk, faces, air)
            if air: f.ay = f.cy + self.c0
            self.frames[key] = f
        return f

    def frame_skin(self, gk, faces, air, skin):
        if not skin: return self.frame(gk, faces, air)
        key = (gk, faces, air, skin)
        f = self.frames.get(key)
        if f is None:
            b = self.frame(gk, faces, air)
            f = Frame(recolor_rgba(b.rgba, SKINS[skin]), b.ax, b.ay, b.cx, b.cy, b.key, b.tx, b.ty, b.bw, b.flip)
            self.frames[key] = f
        return f

    def anim_frames(self, name, air=False):
        a = self.anim(name)
        return [self.frame(gk, a['faces'], air) for gk in a['frames']]

    def lead_point(self, gk, faces=None, air=False, band=2):
        """point le plus en avant (côté où il regarde) d'une image, relatif à l'ancre, en UNITÉS MONDE, y vers le HAUT.
        Sert au contact automatique : (portée, hauteur du point d'impact)."""
        fr = self.frame(gk, faces, air)
        al = fr.mask()
        cols = np.where(al.any(0))[0]
        xr = cols.max()
        sel = al[:, max(0, xr - band + 1):xr + 1].any(1)
        ys = np.where(sel)[0]
        y = float(np.median(ys)) + 0.5
        return (xr + 1 - fr.ax) * self.scale, (fr.ay - y) * self.scale

    def extent_toward(self, gk, faces, air, height, side, band=3):
        """distance horizontale (unités monde) de l'ancre au bord du corps, du côté `side` (+1 droite / -1 gauche, dans le
        repère où l'image regarde à droite), à la hauteur `height` (unités monde) au-dessus des pieds. None si rien."""
        fr = self.frame(gk, faces, air)
        al = fr.mask()
        y = int(round(fr.ay - height / self.scale))
        y0, y1 = max(0, y - band), min(fr.h, y + band + 1)
        if y1 <= y0: return None
        cols = np.where(al[y0:y1].any(0))[0]
        if len(cols) == 0: return None
        return ((cols.max() + 1 - fr.ax) if side > 0 else (fr.ax - cols.min())) * self.scale

    # ---------------------------------------------------------------- points remarquables (noyau, tuyères)
    def _red_parts(self, fr):
        """composantes rouges saturées de l'image (yeux, emblème, semelles) : [(aire, cx, cy, masque)]"""
        k = ('red', fr.key, fr.flip, fr.w, fr.h)
        c = self._cache.get(k)
        if c is not None: return c
        rgba = fr.rgba
        al = rgba[..., 3] > 0
        r = rgba[..., 0].astype(np.int32); g = rgba[..., 1].astype(np.int32); b = rgba[..., 2].astype(np.int32)
        red = (al & (r >= 90) & (r > 1.8 * np.maximum(g, b) + 20)).astype(np.uint8)
        n, lab, st, cen = cv2.connectedComponentsWithStats(red, connectivity=8)
        c = [(int(st[i, 4]), float(cen[i, 0]) + 0.5, float(cen[i, 1]) + 0.5, lab == i) for i in range(1, n)]
        self._cache[k] = c
        return c

    def core_point(self, gk, faces=None, air=False):
        """centre du NOYAU (emblème du torse) relatif à l'ancre, en unités monde, y vers le haut.
        Ordre : table sprites.CORE[(clé, id)] (point mesuré sur la planche) ; sinon la composante rouge la plus proche du
        centre du corps (aire 4..3,5 % du sprite, score distance / √aire), hors semelles (les 2 plus grosses) ; sinon le
        centre du masque alpha, un peu haut. Contrôle : out/fxui/B_points_noyau_tuyeres.png (fxui_demo.py lumiere)."""
        fr = self.frame(gk, faces, air)
        k = ('core', gk, fr.flip, air)
        c = self._cache.get(k)
        if c is None:
            ov = CORE.get((self.name, gk))
            if ov is not None:
                px, py = fr.from_box(*ov)
            else:
                al = fr.mask()
                ys, xs = np.where(al)
                mcx, mcy = xs.mean() + 0.5, ys.mean() + 0.5
                amax = max(30.0, 0.035 * al.sum())
                best, px, py = None, mcx, mcy - 0.12 * fr.h
                parts = self._red_parts(fr)
                shoes = sorted([q for q in parts if q[0] >= max(10, 0.02 * al.sum())], key=lambda q: -q[0])[:2]   # les semelles
                for (a, cx, cy, m_) in parts:
                    if a < 4 or a > amax or any(m_ is q[3] for q in shoes): continue
                    sc = math.hypot(cx - mcx, cy - mcy) / math.sqrt(a)
                    if math.hypot(cx - mcx, cy - mcy) > 0.42 * max(fr.h, fr.w): continue
                    if best is None or sc < best: best, px, py = sc, cx, cy
            c = (float(px - fr.ax) * self.scale, float(fr.ay - py) * self.scale)
            self._cache[k] = c
        return c

    def eye_points(self, gk, faces=None, air=False):
        """yeux rouges (petites composantes rouges au-dessus du noyau et proches de lui, 2 au plus) relatifs à l'ancre,
        unités monde, y vers le haut"""
        fr = self.frame(gk, faces, air)
        k = ('eyes', gk, fr.flip, air)
        c = self._cache.get(k)
        if c is None:
            al = fr.mask()
            cxk, cyk = self.core_point(gk, faces, air)
            cx_core, cy_core = fr.ax + cxk / self.scale, fr.ay - cyk / self.scale
            amax = max(6.0, 0.02 * al.sum())
            dmax = 0.3 * max(fr.h, fr.w)
            cand = [(a, x, y) for (a, x, y, _) in self._red_parts(fr)
                    if 2 <= a <= amax and y < cy_core - 0.06 * fr.h and math.hypot(x - cx_core, y - cy_core) < dmax]
            cand.sort(key=lambda t: math.hypot(t[1] - cx_core, t[2] - cy_core))      # les plus proches du noyau
            c = [(float(x - fr.ax) * self.scale, float(fr.ay - y) * self.scale) for (a, x, y) in cand[:2]]
            self._cache[k] = c
        return c

    def thruster_points(self, gk, faces=None, air=False, ang=-90.0):
        """bouts des semelles-propulseurs (unités monde, relatifs à l'ancre, y vers le haut) pour une flamme orientée `ang`
        (degrés, repère monde, 0 = droite, -90 = bas) DANS LE REPÈRE DE L'IMAGE (regarde à droite).
        Table sprites.THRUST[(clé, id)] sinon : les 2 plus grosses composantes rouges (les semelles), et dans chacune le
        pixel le plus avancé dans la direction de la flamme."""
        fr = self.frame(gk, faces, air)
        qa = int(round(ang / 15.0)) * 15
        k = ('thr', gk, fr.flip, air, qa)
        c = self._cache.get(k)
        if c is None:
            ov = THRUST.get((self.name, gk))
            pts = []
            if ov is not None:
                pts = [fr.from_box(x, y) for (x, y) in ov]
            else:
                al = fr.mask()
                parts = sorted([p for p in self._red_parts(fr) if p[0] >= max(10, 0.02 * al.sum())], key=lambda p: -p[0])[:2]
                dx, dy = math.cos(math.radians(qa)), -math.sin(math.radians(qa))       # image : y vers le bas
                for (a, cx, cy, m) in parts:
                    ys, xs = np.where(m)
                    d = (xs + 0.5) * dx + (ys + 0.5) * dy
                    i = int(np.argmax(d))
                    pts.append((xs[i] + 0.5 + dx * 0.5, ys[i] + 0.5 + dy * 0.5))
            c = [(float(x - fr.ax) * self.scale, float(fr.ay - y) * self.scale) for (x, y) in pts]
            self._cache[k] = c
        return c

    # ---------------------------------------------------------------- contour lumineux (rim light), en pixels de planche
    def frame_rim(self, gk, faces, air, skin, rim):
        """image dont les pixels du BORD (côté lumière) sont éclaircis vers la couleur du contour lumineux.
        rim = (couleur RGB, force 0..1, largeur en px de planche (1-2), lumière (lx, ly) dans le repère de l'image
        (regarde à droite, y vers le bas) ou None = tout autour). Reste net (pixel art) à tous les zooms."""
        base = self.frame_skin(gk, faces, air, skin)
        col, amt, width, light = rim[:4]
        keep = bool(rim[4]) if len(rim) > 4 else False      # keep_outline : le contour sombre n'est jamais éclairci
        key = ('rim', gk, faces, air, skin, col, round(amt, 2), width, light, keep)
        f = self.frames.get(key)
        if f is not None: return f
        rgba = base.rgba
        al = (rgba[..., 3] > 0).astype(np.uint8)
        if keep:
            return self._rim_keep(base, rgba, al, col, amt, width, light, key)
        pad = np.pad(al, width + 1)
        edge = np.zeros_like(al, bool)
        if light is None:
            dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]
            wts = [1.0] * 8
        else:
            lx, ly = light
            L = math.hypot(lx, ly) + 1e-9; lx, ly = lx / L, ly / L
            dirs, wts = [], []
            for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]:
                w = (dx * lx + dy * ly) / math.hypot(dx, dy)
                if w > 0.25: dirs.append((dx, dy)); wts.append(w)
        strength = np.zeros(al.shape, np.float32)
        H_, W_ = al.shape
        o = width + 1
        for (dx, dy), w in zip(dirs, wts):
            for k in range(1, width + 1):
                nb = pad[o + dy * k:o + dy * k + H_, o + dx * k:o + dx * k + W_]     # voisin vers la lumière
                hit = (al > 0) & (nb == 0)
                strength = np.maximum(strength, hit * (w * (1.0 if k == 1 else 0.55)))
        out = rgba.copy()
        s3 = (strength * amt)[..., None]
        out[..., :3] = np.clip(rgba[..., :3].astype(np.float32) * (1 - s3) + np.array(col, np.float32) * s3, 0, 255).astype(np.uint8)
        f = Frame(out, base.ax, base.ay, base.cx, base.cy, base.key, base.tx, base.ty, base.bw, base.flip)
        self.frames[key] = f
        return f

    def _rim_keep(self, base, rgba, al, col, amt, width, light, key):
        """contour lumineux qui GARDE le contour noir du sprite : les pixels sombres (luminance < 70, le trait de contour)
        ne sont jamais éclaircis ; la lumière tombe sur le premier pixel COLORÉ côté lumière (juste derrière le trait).
        En gros plan, le contour reste noir et net (style « contour noir ») au lieu de virer au gris mauve."""
        rgb = rgba[..., :3].astype(np.float32)
        lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
        dark = (al > 0) & (lum < 70)
        o = width + 2
        pa = np.pad(al, o); pdk = np.pad(dark.astype(np.uint8), o)
        if light is None:
            dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]
            wts = [1.0] * 8
        else:
            lx, ly = light
            L = math.hypot(lx, ly) + 1e-9; lx, ly = lx / L, ly / L
            dirs, wts = [], []
            for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]:
                w = (dx * lx + dy * ly) / math.hypot(dx, dy)
                if w > 0.25: dirs.append((dx, dy)); wts.append(w)
        H_, W_ = al.shape
        lit = (al > 0) & ~dark
        strength = np.zeros(al.shape, np.float32)

        def nb(arr, dx, dy, k):
            return arr[o + dy * k:o + dy * k + H_, o + dx * k:o + dx * k + W_]
        for (dx, dy), w in zip(dirs, wts):
            for k in range(1, width + 1):
                # bord coloré sans trait, ou pixel coloré juste derrière un trait sombre d'1-2 px qui touche le vide
                h1 = lit & (nb(pa, dx, dy, k) == 0)
                h2 = lit & (nb(pdk, dx, dy, k) > 0) & (nb(pa, dx, dy, k + 1) == 0)
                h3 = lit & (nb(pdk, dx, dy, k) > 0) & (nb(pdk, dx, dy, k + 1) > 0) & (nb(pa, dx, dy, k + 2) == 0)
                strength = np.maximum(strength, (h1 | h2 | h3) * (w * (1.0 if k == 1 else 0.55)))
        strength[dark] = 0.0
        out = rgba.copy()
        s3 = (strength * amt)[..., None]
        out[..., :3] = np.clip(rgb * (1 - s3) + np.array(col, np.float32) * s3, 0, 255).astype(np.uint8)
        f = Frame(out, base.ax, base.ay, base.cx, base.cy, base.key, base.tx, base.ty, base.bw, base.flip)
        self.frames[key] = f
        return f


_sheets = {}


def sheet(name):
    if name not in _sheets: _sheets[name] = Sheet(name)
    return _sheets[name]


def reload(name=None):
    catalog.reload(name)
    if name is None: _sheets.clear()
    else: _sheets.pop(name, None)


def strip(sh, names, scale=4, air=(), bg=(40, 40, 52)):
    """debug : une ligne par animation, croix jaune = ancre ; renvoie une image BGR"""
    import cv2
    rows = []
    for n in names:
        fr = sh.anim_frames(n, air=(n in air))
        a = sh.anim(n)
        left = max(int(np.ceil(f.ax)) for f in fr) + 3; right = max(int(np.ceil(f.w - f.ax)) for f in fr) + 3
        up = max(int(np.ceil(f.ay)) for f in fr) + 3; dn = max(int(np.ceil(f.h - f.ay)) for f in fr) + 3
        cw, ch = left + right, up + dn
        row = np.zeros((ch * scale + 16, cw * scale * len(fr), 3), np.uint8); row[:] = bg
        for i, f in enumerate(fr):
            x0 = i * cw + left - int(round(f.ax)); y0 = up - int(round(f.ay))
            big = np.repeat(np.repeat(f.rgba, scale, 0), scale, 1)
            ys, xs = y0 * scale + 16, x0 * scale
            al = big[..., 3:4] / 255.0
            tgt = row[ys:ys + big.shape[0], xs:xs + big.shape[1]]
            tgt[:] = (big[..., [2, 1, 0]] * al + tgt * (1 - al)).astype(np.uint8)
            ax_, ay_ = (i * cw + left) * scale, up * scale + 16
            cv2.line(row, (ax_ - 6, ay_), (ax_ + 6, ay_), (0, 255, 255), 1); cv2.line(row, (ax_, ay_ - 6), (ax_, ay_ + 6), (0, 255, 255), 1)
            cv2.line(row, (i * cw * scale, 16), (i * cw * scale, row.shape[0]), (70, 70, 90), 1)
            cv2.putText(row, str(f.key), (i * cw * scale + 3, row.shape[0] - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (180, 180, 180), 1)
        cv2.putText(row, f'{n}  ({len(fr)} im, fps {a["fps"]}, impact {a["contact"]}, regarde {a["faces"]})', (4, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (120, 255, 120), 1)
        rows.append(row)
    Wd = max(r.shape[1] for r in rows)
    out = np.zeros((sum(r.shape[0] for r in rows), Wd, 3), np.uint8); out[:] = bg
    y = 0
    for r in rows:
        out[y:y + r.shape[0], :r.shape[1]] = r; y += r.shape[0]
    return out
