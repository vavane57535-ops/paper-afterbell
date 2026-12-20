"""Essai du moteur de combat 3 : Erzo contre Tango, caméra rapprochée découpée, pantins, 2,5D, image d'impact.
  python3 -I scenes3/_essai_combat3.py build | png f1 f2 … | (rien : rendu complet)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film3, combat3


def regles(C, E, T):
    E.sh.add_anim('releve_erzo', ['r14_6', 'r11_23', 'r11_24', 'r11_25', 'r11_26', 'r11_27'], fps=12)
    C.regle(E, coups_sol=['p_direct', 'p_crochet', 'p_coude', 'p_genou', 'p_chasse', 'p_epaule'], coups_air=['p_marteau', 'p_direct'],
            lanceur='p_uppercut', smash='p_marteau', scheme='fire', vitesse=18.0, garde='p_garde', touche=('touche', 0),
            projete='touche', a_terre=('tombe_assis_sonne', 4), se_releve='releve_erzo', course='sprint', saut='bond_poing_leve',
            chute='chute', atterrit='atterrit', derape=('derape', 2))
    C.regle(T, coups_sol=['p_direct', 'p_ventre', 'p_circulaire', 'p_chasse', 'p_genou', 'p_coude', 'p_direct_ar'],
            coups_air=['p_talon', 'p_direct'], lanceur='p_uppercut', smash='p_ecrase', scheme='green', vitesse=20.0,
            garde='p_garde', touche=('touche', 0), projete='projete', a_terre=('a_terre', 0), se_releve='se_releve',
            course='p_course', saut='p_vol_poing', chute='projete', atterrit=('s_accroupit', 1), derape=('derape', 0))


def build(duree=19.0):
    D, S = kit.scene(duree, vue='r2:cour:siege', lumiere='jour')
    E = kit.acteur(D, 'erzo', -30, face=1)
    T = kit.acteur(D, 'tango', 30, face=-1)

    def main():
        C = combat3.Combat3(D, S, E, T, bornes=(-620, 620))
        regles(C, E, T)
        C._pose(E, 'guard'); C._pose(T, 'guard')
        B = [C.banc(60.0, 120.0), C.banc(95.0, 240.0), C.banc(125.0, 360.0)]
        bl = C.bloc(-70.0, 30.0, 40.0, 12.0)
        C.plan('PM', E, T, coupe=True, note='face à face')
        yield 18
        C.plan('GP', T, dur=14, dx=0.1, note='regard Tango')
        yield 14
        C.auto()
        # 1. Tango attaque, Erzo dévie puis renvoie
        yield from C.esquive(E, T, 'p_direct', dist=14.0)
        yield from C.redirige(E, T, 'p_direct', pw=3)
        yield from C.attendre(T)
        yield from C.frappe(T, E, 'p_circulaire', pw=2, res='block')
        yield from C.frappe(E, T, 'p_renvoi', pw=3)
        yield from C.attendre(T)
        # 2. échange serré
        yield from C.combo(T, E, ['p_direct', 'p_ventre', 'p_genou', 'p_coude'], pw=1, pw_fin=2, blocs=(1,))
        yield from C.combo(E, T, ['p_crochet', 'p_coude', 'p_genou', 'p_epaule'], pw=1, pw_fin=3, fin='recul')
        yield from C.attendre(T)
        # 3. profondeur : Tango contourne Erzo par derrière et frappe dans le dos
        yield from C.tourne(T, E, dur=11)
        yield from C.frappe(T, E, 'p_chasse', pw=3)
        yield from C.attendre(E)
        # 4. Erzo s'efface en profondeur, saisit, tire, coup de tête
        t = D.go(C.pas_de_cote(E, dd=20.0, dur=4, retour=5, attente=4))
        yield from C.frappe(T, E, 'p_direct', pw=2, res='whiff', glisse=9999.0)
        yield from D.join(t)
        yield from C.frappe(E, T, 'p_coup_de_tete', pw=3, reaction='recul')
        # 5. le gros coup : uppercut, image d'impact, Tango part vers la façade (profondeur)
        yield from C.frappe(E, T, 'p_uppercut', pw=5, reaction='aucune', recup=4)
        C.plan('PD', T, cadre='corps', w=14.0, note='vol vers la façade')
        def bancs():
            for b in B:
                while T.d < b['d'] - 10: yield 1
                C.casse(b, 0.9)
        D.go(bancs())
        yield from C.vol(T, 160.0, 150.0, d=540.0, dur=22, arc=30.0, rot=-12.0)
        C.choc_decor(160.0, 150.0, d=555.0, force=1.0, mur=True)
        C.plan('PL', (160.0, 120.0, 555.0), cadre='corps', dur=20, note='impact façade')
        yield from C.vol(T, 150.0, 0.0, d=480.0, dur=14, courbe='in')
        C.choc_decor(150.0, 0.0, d=480.0, force=0.6, son='sol')
        C._pose(T, 'down')
        yield 16
        C.plan('PR', E, hc=8.0, dx=-0.15, note='Erzo, contre-plongée')
        C._pose(E, 'guard')
        yield 40
        C.fin(); D.mark('fin')
        for j in C.real.journal: print('   plan', j)
    D.run(main())
    return D


if __name__ == '__main__':
    film3.run(build, '_essai_combat3', workers=3)
