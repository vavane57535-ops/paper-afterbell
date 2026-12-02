"""MODÈLE DE SCÈNE DE DIALOGUE (kit de scène, engine/kit.py) — 15 s, la cour au crépuscule : Darky demande qui a cassé la
fenêtre de #général ; Evan se défile, Erzo avoue, Darky explose, Evan file en douce et laisse Erzo seul.
Plan de groupe -> champ / contrechamp Evan-Erzo (amorce floue) -> gros plan Darky (cri) -> plan à deux (le gag).

  python3 -I scenes/_modele_dialogue.py          -> out/film/_modele_dialogue.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/_modele_dialogue.py build    construction + timeline + crédits seulement
  python3 -I scenes/_modele_dialogue.py png      images de contrôle (une par plan et par réplique) + planche-contact
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit

NOM = '_modele_dialogue'


def build():
    D, S = kit.scene(15, vue='cour', lumiere='crepuscule')
    E = kit.acteur(D, 'evan', -42, face=1, pose='neutre_profil')
    K = kit.acteur(D, 'erzo', 2, face=1, pose='neutre_3_4_calme')
    DK = kit.acteur(D, 'darky', 52, face=-1, pose='neutre')
    kit.musique(D, 'assets/music/libres/02_soiree_potes/deliciously_sour.mp3', debut_s=2.0, db=-2, fondu_in=0.8, fondu_out=1.2,
                cles=[(0, 0), (240, 0), (246, -6), (290, -6), (300, 0)])          # la musique se tasse sous le cri de Darky

    def main():
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.45, dur=15.0, fi=0.6, fo=1.0)
        # 1. plan de groupe : Darky (à droite) les interpelle
        kit.plan_groupe(D, E, K, DK, duree=90)
        yield 8
        yield kit.replique(D, 'darky', 'Bon. Qui a cassé la fenêtre de #général ?', pose='bras_ouverts_exaspere')
        # 2. champ sur Evan, par-dessus l'épaule d'Erzo
        kit.champ(D, E, K, duree=90)
        yield 3
        yield kit.replique(D, 'evan', "Pas moi. J'suis trop rapide pour casser des trucs.", geste='haussement_d_epaules', fps=10)
        # 3. contrechamp sur Erzo, par-dessus l'épaule d'Evan
        kit.contrechamp(D, K, E, duree=80)
        yield 3
        yield kit.replique(D, 'erzo', "C'était un accident… Mon poing a glissé.", pose='gene_se_gratte_la_tete')
        # 4. gros plan Darky : il explose (geste joué une fois, petite secousse)
        kit.gros_plan(D, DK, duree=45)
        D.cam.shake(9, 10)
        yield kit.replique(D, 'darky', 'ERZO !!!', pos='cri', geste='crie_poings_leves', fps=8, apres='poings_au_ciel_dents_serrees')
        # 5. plan à deux : Evan se défile, Erzo reste seul
        E.face = 1; K.face = 1; E.pose('neutre_profil'); K.pose('neutre_3_4_calme')
        kit.plan_a_deux(D, E, K, duree=170)
        yield 4
        yield kit.replique(D, 'evan', '…Bon, moi j\'ai rien vu.', pose='gene_main_derriere_la_tete')
        kit.sfx(D, 'combat/whoosh/dash_rapide_01', 0.6, at=E)
        yield from S.dash(E, E.x - 170, dur=12, anim='sprint', snd=False)
        E.visible = False
        yield 10
        K.face = -1
        yield kit.replique(D, 'erzo', 'Traître.', pose='blase_yeux_mi_clos')
        yield D.N

    D.run(main())
    return D


if __name__ == '__main__':
    kit.run(build, NOM, fondu=(8, 12), titre='modèle de dialogue (kit de scène)')
