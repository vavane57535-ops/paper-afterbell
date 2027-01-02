"""Les neuf têtes du panneau, dessinées d'avance par l'atelier (make atelier) : 128 x 128 chacune, à la suite, couleurs prémultipliées.
   python portraits.py dossier_des_peluches sortie.bin commande_de_l_atelier…"""
import sys, os, struct, subprocess, tempfile, numpy as np, cv2
PERSO = {'simon': (15., 66), 'militaire': (12.4, 76), 'lun': (13.2, 66), 'usayuko': (13.2, 70), 'ashura': (14.2, 68), 'miles': (12.2, 78), 'tirlot': (13.6, 68), 'lysia': (13.4, 66), 'frigy': (14.4, 68)}  # pixels par unité, hauteur du milieu de la tête
DOS, SORTIE, OUTIL = sys.argv[1], sys.argv[2], sys.argv[3:]; T, Z = 768, 3; o = b''
with tempfile.TemporaryDirectory(dir=os.environ.get('ICI', '.')) as d:
    f = [subprocess.Popen(OUTIL + [os.path.relpath(os.path.join(DOS, k + '.peluche')), 'assise', os.path.relpath(os.path.join(d, k)), str(T), str(T), str(s * Z), '0', '7'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL) for k, (s, _) in PERSO.items()]
    for q in f: q.wait()
    for k, (s, h) in PERSO.items():
        a = np.fromfile(os.path.join(d, k), 'u1').reshape(-1, T, T, 4)[-1]; b = open(os.path.join(DOS, k + '.peluche'), 'rb').read(); n = struct.unpack_from('<I', b, 4)[0]; y = next(struct.unpack_from('<f', b, 20 + 32 * i + 24)[0] for i in range(n) if b[20 + 32 * i:][:16].rstrip(b'\0') == b'tete')
        m = T - 1.3 * s * Z - (y - 1.64 + 2.5) * s * Z; y0, x0 = int(m - h * Z), T // 2 - 64 * Z; g = np.zeros((128 * Z, 128 * Z, 4), 'f4'); v = a[max(0, y0):y0 + 128 * Z, x0:x0 + 128 * Z]; g[max(0, -y0):max(0, -y0) + len(v)] = v; o += cv2.resize(g, (128, 128), interpolation=cv2.INTER_AREA).round().astype('u1').tobytes()
open(SORTIE, 'wb').write(o); print(len(PERSO), 'têtes,', len(o) // 1024, 'Ko')
