"""Scène 29 « Go Erzo ! » : Erzo contre le faux Evan puis Tango, sur « Reason Gods Can Die ».

    python3 -I scenes3/s29_combat.py liste | planche DEBUT FIN PAS SORTIE | png DOSSIER F1 F2… | rendu [H] [DEBUT] [FIN]
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scenes3.s29c.base import M, principal                    # noqa: E402

for _a in ('ab', 'c', 'd', 'e', 'f', 'gh'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 's29c', _a + '.py')):
        importlib.import_module('scenes3.s29c.' + _a)

if __name__ == '__main__':
    principal(M)
