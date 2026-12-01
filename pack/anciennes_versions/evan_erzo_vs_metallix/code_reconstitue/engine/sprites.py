"""Sprite sheets -> aligned frames (canonical orientation: facing RIGHT), anims, cached sharp upscales."""
import json, os
import numpy as np
import cv2
from PIL import Image

SH = '/home/claude/work/film30/sheets'
CHARS = {
    'evan': dict(img=SH + '/sonic_sa3.png', an=SH + '/sonic_sa3_an.json', cat=SH + '/sonic_sa3_anims.json', white_bg=True,
                 body=[(0, 64, 232), (0, 32, 152), (0, 0, 96)], stand=(0, 4)),
    'erzo': dict(img='/home/claude/work/fight2/kn3.png', an=SH + '/knuckles_an.json', cat=SH + '/knuckles_anims.json', white_bg=False,
                 body=[(248, 32, 0), (184, 0, 0), (112, 0, 0)], stand=(0, 0)),
    'metallix': dict(img=SH + '/metallix.png', an=SH + '/metallix_an.json', cat=SH + '/metallix_anims.json', white_bg=False,
                     body=None, stand=(4, 4)),
}


SKINS = {
    'gold': {(0, 64, 232): (255, 238, 110), (0, 32, 152): (240, 190, 40), (0, 0, 96): (184, 122, 14), (0, 152, 0): (210, 20, 20)},
    'fire': {(248, 32, 0): (255, 150, 44), (184, 0, 0): (250, 80, 18), (112, 0, 0): (186, 34, 8)},
    'dark': None,
}


def recolor_rgba(rgba, mapping):
    out = rgba.copy()
    v = rgba[..., 0].astype(np.uint32) << 16 | rgba[..., 1].astype(np.uint32) << 8 | rgba[..., 2].astype(np.uint32)
    for src, dst in mapping.items():
        m = (v == (src[0] << 16 | src[1] << 8 | src[2])) & (rgba[..., 3] > 0)
        out[m, 0], out[m, 1], out[m, 2] = dst
    return out


class Frame:
    __slots__ = ('rgba', 'ax', 'ay', 'w', 'h', 'cx', 'cy', 'key', '_up')

    def __init__(self, rgba, ax, ay, cx, cy, key):
        self.rgba = rgba; self.h, self.w = rgba.shape[:2]; self.ax = ax; self.ay = ay; self.cx = cx; self.cy = cy; self.key = key; self._up = {}

    def up(self, k):
        """premultiplied float32 BGRA upscaled k x (nearest), cached"""
        u = self._up.get(k)
        if u is None:
            a = self.rgba.astype(np.float32) / 255.0
            bgr = a[..., [2, 1, 0]] * a[..., 3:4]
            pm = np.concatenate([bgr, a[..., 3:4]], -1)
            u = np.repeat(np.repeat(pm, k, 0), k, 1) if k > 1 else pm
            u = np.ascontiguousarray(u)
            self._up[k] = u
        return u


class Sheet:
    def __init__(self, name):
        c = CHARS[name]; self.name = name
        im = Image.open(c['img'])
        if im.mode == 'P':
            tr = im.info.get('transparency')
            idx = np.asarray(im)
            rgba = np.asarray(im.convert('RGBA')).copy()
            if isinstance(tr, int): rgba[idx == tr, 3] = 0
        else:
            rgba = np.asarray(im.convert('RGBA')).copy()
        self.img = rgba
        an = json.load(open(c['an'])); self.boxes = an['sprites']; self.groups = [g['sprites'] for g in an['groups']]
        cat = json.load(open(c['cat'])); self.cat = cat
        self.faces = cat.get('faces', 'R')
        self.white_bg = c['white_bg']; self.body = c['body']
        self.frames = {}
        self.anims = {}
        for a in cat['anims']:
            self.anims[a['name']] = dict(frames=[tuple(f) for f in a['frames']], fps=a['fps'], loop=a['loop'], faces=a.get('faces', self.faces),
                                         contact=a.get('contact'), desc=a.get('desc', ''))
        # standing reference: distance centroid->feet
        f = self._extract(tuple(c['stand']), 'R' if self.faces == 'R' else 'L', air=False)
        self.c0 = f.ay - f.cy
        self.stand_h = f.h

    def add_anim(self, name, frames, fps=12, loop='once', faces=None, contact=None):
        self.anims[name] = dict(frames=[tuple(f) for f in frames], fps=fps, loop=loop, faces=faces or self.faces, contact=contact, desc='')

    def _extract(self, gk, faces, air):
        g, k = gk
        b = self.boxes[self.groups[g][k]]
        x, y, w, h = b['x'], b['y'], b['w'], b['h']
        sub = self.img[y:y + h, x:x + w].copy()
        if self.white_bg:
            # remove pure white (255) connected to the border (panel background); keep enclosed white
            white = (sub[..., 0] == 255) & (sub[..., 1] == 255) & (sub[..., 2] == 255) & (sub[..., 3] > 0)
            empty = (sub[..., 3] == 0) | white
            pad = np.pad(empty.astype(np.uint8), 1, constant_values=1)
            ff = pad.copy(); mask = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8)
            cv2.floodFill(ff, mask, (0, 0), 2)
            out = (ff[1:-1, 1:-1] == 2)
            sub[out, 3] = 0
        # trim to opaque bbox
        al = sub[..., 3] > 0
        if not al.any():
            return Frame(sub, w / 2, h, w / 2, h / 2, gk)
        ys, xs = np.where(al)
        sub = sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        if faces == 'L': sub = sub[:, ::-1].copy()
        al = sub[..., 3] > 0
        hh, ww = al.shape
        # body centroid
        m = al
        if self.body is not None:
            bm = np.zeros_like(al)
            for (r, g_, b_) in self.body:
                bm |= (sub[..., 0] == r) & (sub[..., 1] == g_) & (sub[..., 2] == b_) & al
            if bm.sum() >= 12: m = bm
        ys, xs = np.where(m)
        cx = xs.mean() + 0.5; cy = ys.mean() + 0.5
        ax = round(cx)
        ay = hh if not air else None
        return Frame(sub, ax, ay, cx, cy, gk)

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
        a = self.anims[name]
        return [self.frame(gk, a['faces'], air) for gk in a['frames']]


_sheets = {}


def sheet(name):
    if name not in _sheets: _sheets[name] = Sheet(name)
    return _sheets[name]


def strip(sh, names, scale=4, air=(), bg=(40, 40, 52), cell=None):
    """debug: rows of anims with anchor crosses; returns BGR image"""
    rows = []
    for n in names:
        fr = sh.anim_frames(n, air=(n in air))
        left = max(int(np.ceil(f.ax)) for f in fr) + 3; right = max(int(np.ceil(f.w - f.ax)) for f in fr) + 3
        up = max(int(np.ceil(f.ay)) for f in fr) + 3; dn = max(int(np.ceil(f.h - f.ay)) for f in fr) + 3
        cw, ch = left + right, up + dn
        row = np.zeros((ch * scale + 16, cw * scale * len(fr), 3), np.uint8); row[:] = bg
        for i, f in enumerate(fr):
            x0 = i * cw + left - int(round(f.ax)); y0 = up - int(round(f.ay))
            pm = f.rgba
            reg = row[16:, :].reshape(ch, scale, -1, scale, 3) if False else None
            big = np.repeat(np.repeat(pm, scale, 0), scale, 1)
            ys, xs = y0 * scale + 16, x0 * scale
            a = big[..., 3:4] / 255.0
            tgt = row[ys:ys + big.shape[0], xs:xs + big.shape[1]]
            tgt[:] = (big[..., [2, 1, 0]] * a + tgt * (1 - a)).astype(np.uint8)
            ax_, ay_ = (i * cw + left) * scale, up * scale + 16
            cv2.line(row, (ax_ - 6, ay_), (ax_ + 6, ay_), (0, 255, 255), 1); cv2.line(row, (ax_, ay_ - 6), (ax_, ay_ + 6), (0, 255, 255), 1)
            cv2.line(row, (i * cw * scale, 16), (i * cw * scale, row.shape[0]), (70, 70, 90), 1)
            cv2.putText(row, f'{f.key[0]}:{f.key[1]}', (i * cw * scale + 3, row.shape[0] - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (180, 180, 180), 1)
        cv2.putText(row, f'{n}  ({len(fr)}f, fps {sh.anims[n]["fps"]}, contact {sh.anims[n]["contact"]}, faces {sh.anims[n]["faces"]})', (4, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (120, 255, 120), 1)
        rows.append(row)
    W = max(r.shape[1] for r in rows)
    out = np.zeros((sum(r.shape[0] for r in rows), W, 3), np.uint8); out[:] = bg
    y = 0
    for r in rows:
        out[y:y + r.shape[0], :r.shape[1]] = r; y += r.shape[0]
    return out
