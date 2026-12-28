import sys, time, importlib, json, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from trait import assemble_perso
def un(nom, taille=2048, apercu=False):
    s, M, x = importlib.import_module(nom).fabrique(); d = os.path.join(ICI, '..', 'res', 'perso'); os.makedirs(d, exist_ok=True); im = assemble_perso(s, M, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, os.path.join(d, nom + '.glb'), taille, x.get('encre', '#1b1424'))
    if apercu: im.save(apercu)
if __name__ == '__main__':
    for n in sys.argv[1:]: un(n)
