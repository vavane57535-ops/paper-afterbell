"""Range les cadres et les petits objets pour l'appli : paquet_cadres.py DOSSIER_CADRES DOSSIER_OBJETS SORTIE"""
import sys, os, glob, json
from PIL import Image
c, o, s = sys.argv[1:4]; os.makedirs(s + '/cadres', exist_ok=True); os.makedirs(s + '/volants', exist_ok=True)
for f in sorted(glob.glob(c + '/*.json')):
    n = os.path.basename(f)[:-5]; I = [Image.open(f'{c}/{n}_{k}.png').convert('RGBA') for k in (0, 2, 1, 4)]; l, h = I[0].size; t = Image.new('RGBA', (l, 4 * h))
    for k, i in enumerate(I):
        if k > 1: i = Image.merge('RGBA', [Image.new('L', (l, h), 128)] * 3 + [i.split()[3]])
        t.paste(i, (0, k * h))
    t.save(f'{s}/cadres/{n}.webp', quality=86, method=6, alpha_quality=92); json.dump(json.load(open(f)), open(f'{s}/cadres/{n}.json', 'w'), ensure_ascii=False)
for n in sorted({os.path.basename(f)[:-7] for f in glob.glob(o + '/*_??.png')}):
    I = [Image.open(f'{o}/{n}_{k:02}.png').convert('RGBA') for k in range(24)]; l, h = I[0].size; t = Image.new('RGBA', (24 * l, h)); [t.paste(i, (k * l, 0)) for k, i in enumerate(I)]; t.save(f'{s}/volants/{n}.webp', quality=88, method=6)
