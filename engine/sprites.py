"""Planches -> images alignées (orientation canonique : regarde à DROITE), ancres, recolorations, cache.

Les images viennent de engine/catalog.py (sheet_rgba.png + boxes.json + catalogue/<clé>.json facultatif).
Une image est désignée par son id de boxes.json (« r13_21 »).

Ancre d'une image :
  - au sol (air=False) : ax = centre de gravité du corps (couleurs du corps), ay = bas de l'image (les pieds)
  - en l'air (air=True, ou ancre « centre » du catalogue) : ay = centre de gravité + (pieds - centre) de la pose debout,
    pour que le corps reste à la même hauteur qu'un perso debout (boules, sauts, projections).
"""
import numpy as np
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
# échelle d'affichage par perso (1.0 = taille de la planche). Garder 1.0 tant que possible (même taille de pixel).
SCALE = {}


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
    __slots__ = ('rgba', 'ax', 'ay', 'w', 'h', 'cx', 'cy', 'key')

    def __init__(self, rgba, ax, ay, cx, cy, key):
        self.rgba = rgba; self.h, self.w = rgba.shape[:2]; self.ax = ax; self.ay = ay; self.cx = cx; self.cy = cy; self.key = key

    def mask(self):
        return self.rgba[..., 3] > 0


class Sheet:
    def __init__(self, name):
        self.name = name
        self.cat = catalog.get(name)
        self.faces = self.cat.faces
        self.anims = self.cat.anims          # partagé avec le catalogue (Catalog.define y ajoute aussi)
        self.frames = {}
        self.scale = SCALE.get(name, 1.0)
        st = self.cat.crop(self.cat.stand_id)
        self.body = None
        self.body = BODY.get(name) or detect_body(st)
        f = self._extract(self.cat.stand_id, self.faces, air=False)
        self.c0 = f.ay - f.cy                 # pieds - centre de gravité (pose debout)
        self.stand_h = f.h
        self.stand_w = f.w
        self.hw = max(4.0, f.w * 0.36)       # demi-largeur du corps (distance de contact par défaut)
        self.head = f.h * 0.76               # hauteur des yeux / du visage au-dessus des pieds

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
        sub = sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        if faces == 'L': sub = sub[:, ::-1].copy()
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
        return Frame(np.ascontiguousarray(sub), ax, ay, cx, cy, gk)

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
            f = Frame(recolor_rgba(b.rgba, SKINS[skin]), b.ax, b.ay, b.cx, b.cy, b.key)
            self.frames[key] = f
        return f

    def anim_frames(self, name, air=False):
        a = self.anim(name)
        return [self.frame(gk, a['faces'], air) for gk in a['frames']]

    def lead_point(self, gk, faces=None, air=False, band=2):
        """point le plus en avant (côté où il regarde) d'une image, relatif à l'ancre, en px de planche, y vers le HAUT.
        Sert au contact automatique : (portée, hauteur du point d'impact)."""
        fr = self.frame(gk, faces, air)
        al = fr.mask()
        cols = np.where(al.any(0))[0]
        xr = cols.max()
        sel = al[:, max(0, xr - band + 1):xr + 1].any(1)
        ys = np.where(sel)[0]
        y = float(np.median(ys)) + 0.5
        return (xr + 1 - fr.ax), (fr.ay - y)

    def extent_toward(self, gk, faces, air, height, side, band=3):
        """distance horizontale (px de planche) de l'ancre au bord du corps, du côté `side` (+1 droite / -1 gauche, dans le
        repère où l'image regarde à droite), à la hauteur `height` au-dessus des pieds. None si rien à cette hauteur."""
        fr = self.frame(gk, faces, air)
        al = fr.mask()
        y = int(round(fr.ay - height))
        y0, y1 = max(0, y - band), min(fr.h, y + band + 1)
        if y1 <= y0: return None
        cols = np.where(al[y0:y1].any(0))[0]
        if len(cols) == 0: return None
        return (cols.max() + 1 - fr.ax) if side > 0 else (fr.ax - cols.min())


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
