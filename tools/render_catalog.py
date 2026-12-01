#!/usr/bin/env python3
"""Rend un catalogue de perso en planches de relecture : une ligne par animation / pose.

Usage : python3 -I tools/render_catalog.py catalogue/<perso>.json [sortie_dir] [--scale N]
Chaque ligne : nom (catégorie, regarde G/D, boucle), puis les images agrandies au plus proche voisin,
l'image d'impact encadrée en rouge, une flèche indiquant le sens du regard déclaré.
Sortie : <sortie_dir>/<perso>_review_pNN.png  (défaut : analysis/catalogue_review/)
"""
import json, os, sys, argparse
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cat'); ap.add_argument('out', nargs='?', default='analysis/catalogue_review')
    ap.add_argument('--scale', type=int, default=0)
    a = ap.parse_args()
    cat = json.load(open(a.cat))
    root = os.path.dirname(os.path.abspath(a.cat))
    bdir = cat['dossier_sprites']
    if not os.path.isabs(bdir): bdir = os.path.join(os.path.dirname(root), bdir)
    boxes = {b['id']: b for b in json.load(open(os.path.join(bdir, 'boxes.json')))['boxes']}
    sheet = Image.open(os.path.join(bdir, 'sheet_rgba.png')).convert('RGBA')
    hs = [boxes[i]['h'] for an in cat.get('animations', []) for i in an['images'] if i in boxes]
    med = sorted(hs)[len(hs) // 2] if hs else 40
    s = a.scale or max(1, min(4, round(100 / med)))
    f = ImageFont.truetype(FONT, 14); fs = ImageFont.truetype(FONT, 11)
    PW, PH = 1900, 1900
    os.makedirs(a.out, exist_ok=True)
    pages = []; page = None; y = 0

    def newpage():
        nonlocal page, y
        if page is not None: pages.append(page)
        page = Image.new('RGB', (PW, PH), (88, 88, 96)); y = 6
    newpage()
    entries = [(an, 'anim') for an in cat.get('animations', [])] + \
              [(dict(nom=p['nom'], images=[p['image']], regarde=p.get('regarde', cat.get('regarde_par_defaut', 'G')),
                     categorie='pose', description=p.get('description', '')), 'pose') for p in cat.get('poses_fixes', [])]
    for an, kind in entries:
        ims = [i for i in an['images'] if i in boxes]
        missing = [i for i in an['images'] if i not in boxes]
        hh = max([boxes[i]['h'] for i in ims] or [10]) * s
        lines = [[]]; x = 6
        for i in ims:
            w = boxes[i]['w'] * s + 8
            if x + w > PW - 6 and lines[-1]: lines.append([]); x = 6
            lines[-1].append(i); x += max(w, 30)
        need = 20 + len(lines) * (hh + 18)
        if y + need > PH: newpage()
        d = ImageDraw.Draw(page)
        title = f"{an['nom']}  [{an.get('categorie','?')}]  regarde={an.get('regarde','?')}  boucle={an.get('boucle','-')}  impact={an.get('impact','-')}"
        if missing: title += f'  !! ids absents: {missing}'
        d.text((6, y), title, fill=(255, 225, 110), font=f)
        desc = an.get('description', '')[:150]
        d.text((6 + d.textlength(title, font=f) + 16, y + 2), desc, fill=(210, 210, 220), font=fs)
        y += 20
        n = 0
        for ln in lines:
            x = 6
            for i in ln:
                b = boxes[i]
                cr = sheet.crop((b['x'], b['y'], b['x'] + b['w'], b['y'] + b['h'])).resize((b['w'] * s, b['h'] * s), Image.NEAREST)
                cell = Image.new('RGB', cr.size, (150, 150, 158)); cell.paste(cr, (0, 0), cr)
                py = y + hh - cr.size[1]
                page.paste(cell, (x, py))
                if an.get('impact') is not None and n == an.get('impact'):
                    d.rectangle([x - 2, py - 2, x + cr.size[0] + 1, py + cr.size[1] + 1], outline=(255, 40, 40), width=2)
                d.text((x, y + hh + 2), f'{n}:{i}', fill=(255, 255, 255), font=fs)
                x += max(cr.size[0] + 8, 30); n += 1
            y += hh + 18
        y += 4
    pages.append(page)
    key = cat.get('key', os.path.splitext(os.path.basename(a.cat))[0])
    for k, p in enumerate(pages):
        p.save(os.path.join(a.out, f'{key}_review_p{k:02d}.png'))
    print(f'{len(entries)} entrées, {len(pages)} pages, échelle x{s}')


if __name__ == '__main__':
    main()
