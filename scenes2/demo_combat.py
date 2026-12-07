"""DÉMONSTRATION du moteur de combat continu (engine/combat2.py) — Evan contre Metallix, cour au crépuscule.
Planches et catalogues du film 1 (evan, metallix). Montre : ruée, combo long sans pause, lanceur + combo aérien + smash,
téléportation, projection lointaine avec poursuite, clash, rafale, esquive + contre, boules, charge + rayon, ralentis à
l'impact, pause « épuisé », homing final.

  python3 -I scenes2/demo_combat.py          -> out/film2/demo_combat.mp4
  python3 -I scenes2/demo_combat.py build    construction seulement (durée, avertissements)
  python3 -I scenes2/demo_combat.py png [images…]   images de contrôle + planche
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, combat2, paths

NOM = 'demo_combat'
kit.OUT_FILM = os.path.join(paths.OUT, 'film2')


def build(duree=70.0, quiet=False):
    D, S = kit.scene(duree, vue='cour', lumiere='crepuscule')
    E = kit.acteur(D, 'evan', -130, face=1)
    M = kit.acteur(D, 'metallix', 130, face=-1)

    def main():
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.35, dur=duree, fi=0.6, fo=1.0)
        C = combat2.Combat(D, S, E, M, bornes=(-1000, 1000))
        # kits : ce que le catalogue ne dit pas tout seul
        C.regle(E, garde=('idle_tape_du_pied', 0), boule='boule_saut', a_terre=('touche_tombe_assis_sonne', 3),
                charge='en_garde_de_face', essouffle=('idle_tape_du_pied', 0), derape=('atterrit', 4))
        C.regle(M, coups_sol=['direct_en_fente', 'second_direct', 'coup_de_pied_frontal', 'second_coup_de_pied_frontal'],
                coups_air=['coup_de_pied_aerien', 'coup_de_genou', 'coup_de_pied_saute'], lanceur='uppercut',
                smash='coup_de_poing_aerien', touche='recule_en_fente', projete='vol_voute', a_terre='atterrit_accroupi',
                garde='garde', rayon='vise_au_canon', charge='se_ramasse', vol='fonce_en_vol', course='court', saut='saute',
                derape='recule_en_fente', essouffle='se_ramasse', scheme='purple')
        yield from C.epuise(E, M, dur=26, pose=False)                    # face à face, la caméra pousse doucement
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
        yield from C.frappe(M, E, 'direct_en_fente', pw=3, ralenti='moyen')
        yield from C.combo(M, E, n=5, pw=1, pw_fin=2, fin='recul')
        yield from C.projection(M, E, 'coup_de_pied_frontal', pw=4, fin='pieds', vx=19)
        yield from C.ruee(M, E, 'direct_en_fente', pw=3, ralenti='leger', reaction=dict(kind='recul', dist=46, dur=12, poussiere=True))

        # 3) choc frontal, rafale d'échanges, esquive + contre
        yield from C.clash(E, M, 'coup_de_pied_haut', 'direct_en_fente', pw=4)
        yield from C.rafale(E, M, dur=40)
        yield from C.esquive(E, M, 'coup_de_pied_frontal', sens='dos')
        yield from C.contre(E, M, 'coup_de_pied_haut', pw=3)

        # 4) Metallix prend ses distances : boules, puis charge + rayon
        yield from C.attendre(M)
        yield from C.teleport(M, x=M.x + 190 * (1 if M.x > E.x else -1))
        yield from C.boules(M, E, n=4, esquives=(0, 2), scheme='purple')
        yield from C.charge(M, dur=30, scheme='purple', niveau=1.2)
        yield from C.rayon(M, E, dur=38, scheme='purple', pousse=170, fin=dict(kind='envol', vx=12, fin='sol'))
        yield from C.attendre(E)

        # 5) pause : les deux soufflent (c'est ici qu'on placerait les répliques)
        yield from C.epuise(E, M, dur=66)
        C.reprise()

        # 6) final : Evan charge, homing attack en série, dernier coup au grand ralenti
        yield from C.charge(E, dur=22, scheme='blue', niveau=1.0)
        yield from C.homing(E, M, n=3, pw=2, fin='haut')
        yield from C.rejoint(E, M)
        yield from C.smash(E, M, 'coup_de_pied_haut', pw=5, ralenti='enorme', angle=42.0)
        yield from C.attendre(M, maxi=70)
        yield from C.epuise(E, M, dur=40, pose=False)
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
