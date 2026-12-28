import sys, time, importlib, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corps import *
def un(nom, taille=1024, q=1.):
    t = time.time(); s, p, x = importlib.import_module(nom).fabrique(q); t1 = time.time(); M = cuit(p, s, taille); u = uv_visage(M, s); d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'res', 'perso'); os.makedirs(d, exist_ok=True); c = os.path.join(d, nom + '.glb'); glb(c, M, s, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, u); print(nom, len(M['f']), 'triangles', len(M['v']), 'sommets', len(s.n), 'os', os.path.getsize(c) // 1024, 'Ko', f'volumes {t1 - t:.0f}s total {time.time() - t:.0f}s', flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:]: un(n)
