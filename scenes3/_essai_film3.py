"""essai du kit film 3 : 2 répliques de la scène 29 (Erzo, Evan), planches existantes"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film3


def build():
    D, S = kit.scene(40, vue='cour', lumiere='crepuscule')
    F = film3.Film(D, 29)
    reps = [b['i'] for b in F.b if b['t'] == 'rep' and b['qui'] in ('Erzo', 'Evan')][:2]
    A = {'Erzo': F.acteur('Erzo', x=-30, face=1), 'Evan': F.acteur('Evan', x=40, face=-1)}

    def main():
        kit.plan_a_deux(D, A['Erzo'], A['Evan'])
        yield 5
        for i in reps:
            yield from F.L(i, cadre='gros')
        F.fin(sauf=range(0, 99))
        yield 20

    D.run(main())
    return D


if __name__ == '__main__':
    film3.run(build, '_essai_film3')
