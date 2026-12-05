"""essai du kit film 2 (répliques par numéro, cartons, carte système) — planches film 1, décor cour"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2


def build():
    D, S = kit.scene(40, vue='cour', lumiere='crepuscule')
    F = film2.Film(D, 1)
    E = F.acteur('Evan', x=-30, face=1, cle='evan')
    L = F.acteur('Luna', x=40, face=-1)

    def main():
        kit.plan_a_deux(D, E, L)
        yield 5
        yield from F.L(2)                       # narration longue (5 cartons)
        yield from F.L(8, cadre='gros')
        yield from F.L(10, cadre='gros')
        yield from F.L(12, acteur=L, cadre='gros')
        yield F.info('STATUT', 'Réunion staff : en retard de 42 minutes.', style='alerte')
        F.fin(sauf=range(0, 99))
        yield 20

    D.run(main())
    return D


if __name__ == '__main__':
    film2.run(build, '_essai_kit')
