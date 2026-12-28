"""Trousse d'objets de la refonte « nuit » : véhicules, provisions, collier d'Alice, corps et os, portes, cachettes.
Pièces : nuit_outils (outils), nuit_vehicules, nuit_petits, nuit_gore, nuit_peur.   Emploi : python nuit_objets.py [apercu]"""
import sys
import nuit_vehicules, nuit_petits, nuit_gore, nuit_peur
from nuit_outils import trousse
if __name__ == '__main__':
    L = trousse('nuit_objets', apercu='apercu' in sys.argv)
    for n, t, o, a, b in L: print(f'{n:18s} {t:6d} tri {o / 1e3:6.0f} ko', ' '.join(f'{x:6.2f}' for x in a), '|', ' '.join(f'{x:6.2f}' for x in b))
    print(len(L), 'objets', sum(x[1] for x in L), 'triangles', round(sum(x[2] for x in L) / 1e6, 2), 'Mo')
