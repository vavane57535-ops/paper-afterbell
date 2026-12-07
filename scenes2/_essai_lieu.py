"""Essai : changement de lieu en plein combat (combat2.change_lieu), ralentis rares, projections lointaines.
  python3 -I scenes2/_essai_lieu.py png   -> out/film2/_essai_lieu_planche.jpg"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2, decor2


def build(duree=26.0):
    D, S = kit.scene(duree, vue='r2:cour:siege', lumiere='crepuscule')
    E = kit.acteur(D, 'evan2', -130, face=1)
    M = kit.acteur(D, 'metallix2', 130, face=-1)
    E.sh.add_anim('boule_tourne', ['r21_5', 'r21_6', 'r21_7', 'r21_8', 'r21_9'], fps=24, loop='loop', ancre='centre')
    E.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=12)

    def main():
        C = combat2.Combat(D, S, E, M, bornes=(-2400, 2400))
        C.regle(E, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_poing_fort'],
                coups_air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'], lanceur='uppercut_pied_montant',
                smash='coup_en_pique', garde=('garde_bloque', 2), touche=('touche_leger', 1),
                projete=('touche_lourd_assis', 1), a_terre=('projete_en_arriere_au_sol', 9), se_releve='releve_court',
                course='sprint', saut='saute', chute='tombe_bras_ecartes', atterrit='atterrit', boule='boule_tourne',
                derape=('derape', 3), charge='charge_poings_serres', essouffle=('epuise_a_genoux', 2))
        C.regle(M, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_ruee', 'coup_de_pied_haut', 'coup_de_poing_fort'],
                coups_air=['coup_de_pied_vole', 'coup_de_pied_retourne', 'uppercut_saute'], lanceur='uppercut',
                smash='coup_de_pied_plongeant', garde='garde', touche='touche', projete='projete', a_terre=('projete', 1),
                se_releve='se_releve', course='court', saut='decolle', chute='tombe', atterrit='atterrit',
                derape=('atterrit', 0), charge='charge', rayon='tir_canon_bras', essouffle='a_genoux', vol='vol_avant')
        yield from C.ruee(E, M, 'coup_de_pied_haut', pw=3)
        yield from C.combo(E, M, n=5, pw=1, pw_fin=2, fin='recul')
        yield from C.projection(E, M, 'coup_de_poing_fort', pw=4, fin='pieds')      # loin dans la cour
        yield from C.attendre(M)
        yield from C.ruee(E, M, pw=3)
        yield from C.combo(E, M, n=4, pw=1, pw_fin=2, fin='recul')
        D.mark('lieu1')
        yield from C.change_lieu(E, M, 'temple', lumiere='crepuscule', coup='coup_de_pied', x=100)   # envoyé au temple
        yield from C.attendre(M)
        yield from C.teleport(E, devant=M)
        yield from C.combo(E, M, n=5, pw=1, pw_fin=3, fin='recul')
        D.mark('lieu2')
        yield from C.change_lieu(M, E, 'snowdin', lumiere='neige', coup='coup_de_poing_fort', x=0, fin='pieds')
        yield from C.attendre(E)
        yield from C.ruee(M, E, pw=3)
        yield from C.epuise(E, M, dur=30)
        C.fin(); D.mark('fin')
    D.run(main())
    return D


if __name__ == '__main__':
    kit.run(build, '_essai_lieu', workers=2)
