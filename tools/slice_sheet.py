#!/usr/bin/env python3
"""Découpe une planche de sprites en images individuelles + planches-contact numérotées.

Usage :
  python3 -I tools/slice_sheet.py <planche> <dossier_sortie> [--bg R,G,B ...] [--tol N]
         [--keep-enclosed N] [--exclude x,y,w,h ...] [--gap N] [--min-area N] [--scale N]

Sorties dans <dossier_sortie> :
  sheet_rgba.png   planche détourée (fond transparent)
  boxes.json       [{"id":"r3_7","row":3,"k":7,"x":..,"y":..,"w":..,"h":..,"area":..}, ...]
  contact_pNN.png  chaque ligne de la planche agrandie (xscale) avec l'id sous chaque image

Fond : alpha==0, index transparent des PNG à palette, et les couleurs --bg (égalité exacte ou à --tol près).
Les petites zones « couleur de fond » entièrement entourées par le sprite (yeux, gants) sont gardées
si leur aire <= --keep-enclosed.
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def load_rgba(path):
    im = Image.open(path)
    if im.mode == 'P':
        t = im.info.get('transparency')
        idx = np.array(im)
        rgba = np.array(im.convert('RGBA'))
        if isinstance(t, int):
            rgba[idx == t, 3] = 0
        return rgba
    return np.array(im.convert('RGBA'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sheet'); ap.add_argument('out')
    ap.add_argument('--bg', nargs='*', default=[])
    ap.add_argument('--tol', type=int, default=0)
    ap.add_argument('--keep-enclosed', type=int, default=48)
    ap.add_argument('--exclude', nargs='*', default=[])
    ap.add_argument('--gap', type=int, default=1, help='fusionne les morceaux séparés de <= gap px')
    ap.add_argument('--min-area', type=int, default=12)
    ap.add_argument('--scale', type=int, default=0, help='0 = auto')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rgba = load_rgba(a.sheet)
    H, W = rgba.shape[:2]
    rgb = rgba[..., :3].astype(np.int16)
    bgc = rgba[..., 3] == 0
    for c in a.bg:
        col = np.array([int(v) for v in c.split(',')], np.int16)
        bgc |= (np.abs(rgb - col).max(-1) <= a.tol) & (rgba[..., 3] > 0)
    for e in a.exclude:
        x, y, w, h = [int(v) for v in e.split(',')]
        bgc[y:y + h, x:x + w] = True
        rgba[y:y + h, x:x + w, 3] = 0
    # zones de fond : garder les petites zones fermées (yeux / gants)
    lab, n = ndi.label(bgc)
    if n:
        areas = ndi.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
        border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        keep = np.zeros(n + 1, bool)
        for i in range(1, n + 1):
            if areas[i - 1] <= a.keep_enclosed and i not in border:
                # entourée uniquement de pixels opaques non-fond ?
                keep[i] = True
        enclosed = keep[lab]
        # une zone fermée qui touche un pixel alpha==0 d'origine n'est pas un œil
        bg = bgc & ~enclosed
    else:
        bg = bgc
    out = rgba.copy(); out[bg, 3] = 0
    Image.fromarray(out).save(os.path.join(a.out, 'sheet_rgba.png'))
    fg = out[..., 3] > 0
    grow = ndi.binary_dilation(fg, iterations=a.gap) if a.gap > 0 else fg
    lab, n = ndi.label(grow, structure=np.ones((3, 3)))
    lab = lab * fg
    objs = ndi.find_objects(lab)
    boxes = []
    for i, sl in enumerate(objs):
        if sl is None: continue
        area = int((lab[sl] == i + 1).sum())
        if area < a.min_area: continue
        y0, y1 = sl[0].start, sl[0].stop; x0, x1 = sl[1].start, sl[1].stop
        boxes.append(dict(x=int(x0), y=int(y0), w=int(x1 - x0), h=int(y1 - y0), area=area))
    # lignes : regroupement par recouvrement vertical
    boxes.sort(key=lambda b: (b['y'] + b['h'] / 2))
    rows = []
    for b in boxes:
        cy0, cy1 = b['y'], b['y'] + b['h']
        placed = False
        for r in rows:
            ov = min(cy1, r['y1']) - max(cy0, r['y0'])
            if ov > 0.45 * min(b['h'], r['y1'] - r['y0']):
                r['items'].append(b); r['y0'] = min(r['y0'], cy0); r['y1'] = max(r['y1'], cy1); placed = True; break
        if not placed:
            rows.append(dict(y0=cy0, y1=cy1, items=[b]))
    rows.sort(key=lambda r: r['y0'])
    final = []
    for ri, r in enumerate(rows):
        r['items'].sort(key=lambda b: b['x'])
        for k, b in enumerate(r['items']):
            b.update(id=f'r{ri}_{k}', row=ri, k=k); final.append(b)
    json.dump(dict(sheet=os.path.abspath(a.sheet), size=[W, H], rows=len(rows), boxes=final),
              open(os.path.join(a.out, 'boxes.json'), 'w'), indent=0)
    # planches-contact
    med_h = float(np.median([b['h'] for b in final])) if final else 32
    s = a.scale or max(1, min(4, int(round(110 / max(med_h, 1)))))
    font = ImageFont.truetype(FONT, 13)
    PW, PH = 1900, 1900
    page = None; py = 0; pages = []

    def newpage():
        nonlocal page, py
        if page is not None: pages.append(page)
        page = Image.new('RGB', (PW, PH), (96, 96, 104)); py = 4

    newpage()
    src = Image.fromarray(out)
    for ri, r in enumerate(rows):
        items = r['items']
        x = 4; rh = max(b['h'] for b in items) * s + 18
        line = []
        lines = [[]]
        for b in items:
            wpx = b['w'] * s + 6
            if x + wpx > PW - 4 and lines[-1]:
                lines.append([]); x = 4
            lines[-1].append(b); x += max(wpx, 34)
        for ln in lines:
            lh = max(b['h'] for b in ln) * s + 20
            if py + lh + 16 > PH: newpage()
            d = ImageDraw.Draw(page)
            d.text((4, py), f'ligne {ri}', fill=(255, 230, 120), font=font)
            py += 15; x = 4
            for b in ln:
                crop = src.crop((b['x'], b['y'], b['x'] + b['w'], b['y'] + b['h'])).resize((b['w'] * s, b['h'] * s), Image.NEAREST)
                cell = Image.new('RGB', crop.size, (150, 150, 158))
                cell.paste(crop, (0, 0), crop)
                page.paste(cell, (x, py + (lh - 20 - crop.size[1])))
                d.text((x, py + lh - 18), str(b['k']), fill=(255, 255, 255), font=font)
                x += max(crop.size[0] + 6, 34)
            py += lh + 4
    pages.append(page)
    for i, p in enumerate(pages):
        # recadre la dernière page
        p.save(os.path.join(a.out, f'contact_p{i:02d}.png'))
    print(f'{len(final)} images, {len(rows)} lignes, échelle x{s}, {len(pages)} pages -> {a.out}')


if __name__ == '__main__':
    main()
