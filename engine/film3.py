"""KIT DU FILM 3 — « FPE III — Hors champ » : même API que engine/film2.py (Film, run, F.L / F.bg / F.carte / F.fin),
réglé sur story/film3/scenes (tools/film3_parse.py) et out/film3. Aucun code dupliqué : on règle les tables de film2.

    from engine import film3
    F = film3.Film(D, 29); film3.run(build, 's29')
"""
import os
from . import kit, ui, moves, paths, film2

FILM = 'FPE III — Hors champ'
OUT = os.path.join(paths.OUT, 'film3')
SCENES = os.path.join(paths.ROOT, 'story', 'film3', 'scenes')
film2.FILM, film2.OUT, film2.SCENES = FILM, OUT, SCENES      # F.L / run lisent ces tables de film2
kit.OUT_FILM = OUT

# nom du script (minuscules sans accent) -> (clé sous-titres/voix, planche par défaut ; None = pas de sprite : passer cle=…)
PERSO3 = {
    'tango': ('tango', 'tango'), 'hacker': ('hacker', 'tango0'),
    'la nouvelle': ('nouvelle', None), 'le proprietaire': ('proprietaire', None), 'membre': ('membre', None),
}
film2.PERSO.update(PERSO3)
film2.PERSO['le maitre'] = ('maitre', 'maitre')
film2.FORMES.update({'tango': ('tango0', 'tango', 'supertango')})

SUB3 = {
    'tango': ('Tango', '#39ff14', '#0a2e0a'),               # vert vif, contour sombre
    'hacker': ('Hacker', '#39ff14', '#0a2e0a'),             # Tango avant qu'on connaisse son nom
    'nouvelle': ('La nouvelle', '#ffd6ec', '#7a2a55'),
    'proprietaire': ('Le propriétaire', '#f0e0b8', '#4a3a14'),
}
ui.SUB.update(SUB3)
kit.PERSOS = tuple(kit.PERSOS) + tuple(k for k in SUB3 if k not in kit.PERSOS)

# petites voix : on réutilise le catalogue du film 2 (voix de méchant pour Tango : chronox, distincte d'Evan)
_V = film2._V
def _v(k, ns): return [f'{_V}{k}_v2_{n}.wav' for n in ns]
kit.VOIX.update({'tango': _v('chronox', (5, 7, 8)), 'hacker': _v('chronox', (7, 5)),
                 'nouvelle': _v('membre', (1,)), 'proprietaire': _v('organisateur', (2, 1))})

moves.SCHEME.update({'tango': 'green', 'tango0': 'green', 'supertango': 'green'})
film2.HAUTEUR.update({'tango': 99, 'tango0': 99, 'supertango': 105})
film2._echelles()                                    # relit les catalogues (sans effet tant que catalogue/tango*.json n'existe pas)

Film = film2.Film
run = film2.run
est_ui = film2.est_ui
