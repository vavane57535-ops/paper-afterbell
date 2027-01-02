import sys; sys.path.insert(0, 'persos'); from encre import *; import importlib
m = importlib.import_module(sys.argv[1]); p = Page(); getattr(m, sys.argv[2])(p); montre(p.image(), sys.argv[3], ech=float(sys.argv[4]) if len(sys.argv) > 4 else 1, grille=100)
