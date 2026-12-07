"""DÉMONSTRATION du moteur de combat continu (engine/combat2.py) — Evan contre Metallix, cour au crépuscule.
Nouvelles planches du film 2 (evan2, metallix2) et effets réalistes (engine/fx2.py). Montre : ruée, combo long sans pause,
lanceur + combo aérien + smash, téléportation, projection lointaine avec poursuite, clash, rafale, esquive + contre, boules,
charge + rayon, ralentis à l'impact, pause « épuisé » (là où iraient les répliques), homing final.

  python3 -I scenes2/demo_combat.py          -> out/film2/demo_combat.mp4
  python3 -I scenes2/demo_combat.py build    construction seulement (durée, avertissements)
  python3 -I scenes2/demo_combat.py png [images…]   images de contrôle + planche
  DECOR2=1 python3 -I scenes2/demo_combat.py …      même combat sur le décor réaliste et réactif (engine/decor2.py)
                                                    -> out/film2/demo_combat_decor2.mp4
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2

R2 = os.environ.get('DECOR2') == '1'                 # décor réaliste et réactif du film 2 (engine/decor2.py)
NOM = 'demo_combat' + ('_decor2' if R2 else '')


def build(duree=80.0, quiet=False):
    D, S = kit.scene(duree, vue='cour', lumiere='crepuscule')
    if R2:
        from engine import decor2
        decor2.pose(D, 'cour', 'crepuscule')
    E = kit.acteur(D, 'evan2', -130, face=1)
    M = kit.acteur(D, 'metallix2', 130, face=-1)
    # images de la planche regroupées pour ce combat (sans les images tête en bas des animations d'origine)
    E.sh.add_anim('boule_tourne', ['r21_5', 'r21_6', 'r21_7', 'r21_8', 'r21_9'], fps=24, loop='loop', ancre='centre')
    E.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=12)
    E.sh.add_anim('se_redresse_a_genoux', ['r56_5', 'r56_6', 'r54_0', 'r54_1', 'r54_2'], fps=8)

    def main():
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.35, dur=duree, fi=0.6, fo=1.0)
        C = combat2.Combat(D, S, E, M, bornes=(-1000, 1000))
        # kits : ce que le catalogue ne dit pas tout seul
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
        yield from C.epuise(E, M, dur=36, pose=False)                    # face à face, la caméra pousse doucement
        C.reprise()

        # 1) Evan ouvre : ruée + coup de pied (ralenti), combo sans pause, lanceur, combo aérien, smash
        yield from C.ruee(E, M, 'coup_de_pied_haut', pw=3)
        yield from C.combo(E, M, n=6, pw=1, pw_fin=2, fin='recul')
        yield from C.lanceur(E, M, pw=3)
        yield from C.combo_aerien(E, M, n=4)
        yield from C.smash(E, M, pw=4)
        yield from C.attendre(M)

        # 2) Metallix répond : téléportation dans le dos, combo, projection lointaine + poursuite
        yield from C.teleport(M, derriere=E)
        yield from C.frappe(M, E, 'coup_de_poing', pw=3, ralenti='moyen')
        yield from C.combo(M, E, n=5, pw=1, pw_fin=2, fin='recul')
        yield from C.projection(M, E, 'coup_de_pied', pw=4, fin='pieds', vx=19)
        yield from C.attendre(E)                                         # Evan vole loin, se rétablit en dérapant…
        yield from C.ruee(M, E, 'coup_de_poing_ruee', pw=3, ralenti='leger', reaction=dict(kind='recul', dist=46, dur=12, poussiere=True))
        yield from C.lanceur(M, E, pw=3)                                 # … et il l'emmène en l'air à son tour
        yield from C.combo_aerien(M, E, n=3)
        yield from C.smash(M, E, pw=4, ralenti='moyen')
        yield from C.attendre(E)

        # 3) choc frontal, rafale d'échanges, esquive + contre
        yield from C.clash(E, M, 'coup_de_poing_fort', 'coup_de_poing_fort', pw=4)
        yield from C.rafale(E, M, dur=58)
        yield from C.esquive(E, M, 'coup_de_pied', sens='dos')
        yield from C.contre(E, M, 'coup_de_pied_haut', pw=3)
        yield from C.combo(E, M, n=5, pw=1, pw_fin=2, fin='recul')
        yield from C.projection(E, M, 'coup_de_poing_fort', pw=4, vx=17, fin='pieds')   # projection lointaine…
        yield from C.attendre(M)
        yield from C.ruee(E, M, 'coup_de_pied', pw=3, res='block', ralenti=None)        # … Evan le cueille, Metallix pare

        # 4) Metallix prend ses distances : boules, puis charge + rayon ; Evan reste au sol
        yield from C.teleport(M, x=E.x + 150 * (1 if M.x > E.x else -1))   # il se dégage : il reparaît à distance de tir
        yield from C.boules(M, E, n=4, esquives=(0, 2))
        yield from C.charge(M, dur=30, niveau=1.2)
        yield from C.rayon(M, E, dur=38, pousse=110, fin=dict(kind='envol', vx=12, fin='sol', releve=False))
        yield from C.attendre(E)
        yield from C.teleport(M, devant=E, ecart=150)                    # Metallix vient le toiser

        # 5) PAUSE : le seul moment où le combat s'arrête (c'est ici qu'on placerait les répliques)
        yield from C.epuise(E, M, dur=24, pose=False)
        E.look(M); E.play('se_redresse_a_genoux', loop='once')           # Evan se redresse, à genoux, essoufflé
        yield 44
        E.play('se_releve_genou', fps=12, loop='once')                    # … puis se relève
        yield 30
        C.reprise()

        # 6) final : Evan charge, homing attack en série, dernier coup au grand ralenti
        yield from C.charge(E, dur=22, niveau=1.0)
        yield from C.homing(E, M, n=3, pw=2, fin='haut')
        yield from C.rejoint(E, M)
        yield from C.combo_aerien(E, M, n=3)
        yield from C.smash(E, M, pw=5, ralenti='enorme', angle=42.0)
        yield from C.attendre(M, maxi=70)
        yield from C.saut(E, x=M.x - 64 * (1 if M.x > E.x else -1), h=38, dur=14)   # Evan le rejoint d'un bond
        E.look(M)
        yield from C.epuise(E, M, dur=50, pose=False)
        D.mark('fin')
        yield D.N

    D.run(main())
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle du combat, la seconde construit à cette durée"""
    D = build(80.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 20) / 30.0)


if __name__ == '__main__':
    kit.run(build_juste, NOM, workers=2, fondu=(8, 14), titre='démonstration du combat continu (film 2)')
