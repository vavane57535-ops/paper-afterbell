"""L'icône du logiciel : la tête de Simon, d'après une image de l'atelier (1100 x 1100, 84 pixels par unité).  python icone.py image.raw sortie.ico"""
import sys
import numpy as np
from PIL import Image
a = np.fromfile(sys.argv[1], 'u1').reshape(-1, 1100, 1100, 4)[-1].astype('f4'); al = a[..., 3:] / 255; c = np.where(al > 0, a[..., 2::-1] / np.maximum(al, 1e-3), 0).clip(0, 255); im = Image.fromarray(np.concatenate([c, a[..., 3:]], -1).astype('u1'))
b = im.getbbox(); cote = int((b[2] - b[0]) * 1.02); x = (b[0] + b[2]) // 2 - cote // 2; im = im.crop((x, b[1] - cote // 60, x + cote, b[1] - cote // 60 + cote)); bas = np.asarray(im).copy(); im = Image.fromarray(bas)
tailles = [16, 20, 24, 32, 40, 48, 64, 128, 256]; im.resize((256, 256), Image.LANCZOS).save(sys.argv[2], sizes=[(t, t) for t in tailles])
