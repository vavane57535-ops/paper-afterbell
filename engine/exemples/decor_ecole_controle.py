"""Images de contrôle du décor D2 « la cour de l'école en papier » (engine/decor_ecole.py), rendues par le vrai moteur
(Director -> liste d'affichage -> render.render_frame), avec des sprites d'Evan, Metallix, Erzo, Ink… pour vérifier que
les persos se détachent du fond dans chaque vue et chaque lumière.

  python3 -I engine/exemples/decor_ecole_controle.py            -> out/decor/*.png (1920x1080) + out/decor/planche.jpg
  python3 -I engine/exemples/decor_ecole_controle.py cour_nuit  -> une seule image (nom ou début de nom)
"""
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import cv2
import numpy as np
from engine.director import Director
from engine.moves import Stage
from engine import decor_ecole as de, render, paths

OUT = os.path.join(paths.OUT, 'decor')


def shots(D, S, A):
    """chaque fonction prépare UNE image (état du Director) ; renvoie son nom"""
    E, M, K, I, SH, L = A['evan'], A['metallix'], A['erzo'], A['ink'], A['ashura'], A['luna']
    cam = D.cam

    vivants = []

    def only(*acts):
        for a in A.values(): a.visible = a in acts; a.shadow = True
        while vivants: D.stop_fx(vivants.pop())          # chaque image de contrôle repart de zéro

    def pl_crepuscule():          # plan 1 de la scène d'essai : Metallix dans un petit cratère au centre, la bande défait la cour
        D.bg = de.bg('cour', 'crepuscule'); D.clear_decals()
        D.decal('crater', 40, 0, 22)
        only(E, M, SH)
        E.warp(-110, 0); E.face = 1; E.pose('neutre_profil')
        M.warp(40, 0); M.face = -1; M.pose('neutre')
        SH.warp(-212, 0); SH.face = 1; SH.pose('affale_contre_mur')
        cam.cut(cx=-20, cy=cam.cyg(3.0), z=3.0, hc=38)
        vivants.append(de.premier_plan(D, 2, 'cour', 'crepuscule'))
        return 'cour_crepuscule_PL'

    def pm_crepuscule():          # plan moyen du combat (persos ~ 2x plus grands)
        D.bg = de.bg('cour', 'crepuscule'); D.clear_decals()
        only(E, M)
        E.warp(-40, 0); E.face = 1; E.pose('en_garde_de_face')
        M.warp(42, 0); M.face = -1; M.pose('garde')
        cam.cut(cx=0, cy=cam.cyg(6.0) + 4, z=6.0, hc=30)
        return 'cour_crepuscule_PM'

    def gp_metallix():            # gros plan sur Metallix (presque noir) au crépuscule : contraste
        D.bg = de.bg('cour', 'crepuscule'); D.clear_decals()
        only(M)
        M.warp(0, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=-6, cy=26, z=17.0, hc=20)
        return 'cour_crepuscule_GP_metallix'

    def nuit():
        D.bg = de.bg('cour', 'nuit'); D.clear_decals()
        only(E, M, K)
        E.warp(-70, 0); E.face = 1; E.pose('neutre_profil')
        K.warp(-120, 0); K.face = 1; K.pose('neutre_garde_profil')
        M.warp(70, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=10, cy=cam.cyg(3.2), z=3.2, hc=38)
        vivants.append(de.premier_plan(D, 2, 'cour', 'nuit', cote='droite'))
        return 'cour_nuit_PL'

    def aube():
        D.bg = de.bg('cour', 'aube'); D.clear_decals()
        only(E, M)
        E.warp(-30, 0); E.face = 1; E.pose('neutre_profil')
        M.warp(160, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=60, cy=cam.cyg(3.0) + 20, z=3.0, hc=50)
        vivants.append(de.premier_plan(D, 2, 'cour', 'aube', cote='gauche'))
        return 'cour_aube_PL'

    def pilier():                 # Erzo dans les débris du préau, le pilier plié comme du carton, feuilles qui volent
        D.bg = de.bg('cour', 'crepuscule'); D.clear_decals()
        D.decal('pilier_plie', -200, 58, -24)
        D.decal('dirt', -200, -6, 16)
        only(K)
        K.warp(-188, 0); K.face = 1; K.pose('sonne_etoiles')
        cam.cut(cx=-170, cy=34, z=8.0, hc=26)
        vivants.append(de.feuilles(D, 60, -200, 30, 0, n=10, souffle=1.6, vent=0.3, chute=0.35, etendue=(50, 30, 80), delay=-26))
        return 'cour_crepuscule_pilier_plie'

    def tour():                   # pied de la tour : Metallix envoyé dans le mur, cratère + fissures
        D.bg = de.bg('tour', 'crepuscule'); D.clear_decals()
        D.decal('mur_cratere', 6, 34, 30)
        D.decal('dirt', 6, -4, 18)
        only(E, M)
        M.warp(6, 8); M.face = 1; M.pose('se_ramasse')
        M.shadow = False
        E.warp(-110, 0); E.face = 1; E.pose('en_garde_de_face')
        cam.cut(cx=-30, cy=cam.cyg(5.0) + 6, z=5.0, hc=34)
        return 'tour_crepuscule_cratere'

    def facade():                 # plan 23 : Ink dans l'encadrement de la fenêtre brisée de #général
        D.bg = de.bg('facade', 'crepuscule'); D.clear_decals()
        only(I)
        I.warp(2, 0); I.face = 1; I.pose('concentration_de_face'); I.shadow = False
        cam.cut(cx=2, cy=30, z=14.0, hc=28)
        vivants.append(de.premier_plan(D, 2, 'facade', 'crepuscule'))
        return 'facade_crepuscule_GP_ink'

    def plongee():                # plan 21 : la cour vue de la tour, la bande à terre, Metallix se pose au milieu
        D.bg = de.bg('plongee', 'crepuscule'); D.clear_decals()
        D.decal('crater', 30, 0, 20)
        only(E, M, K, SH, L)
        E.warp(-40, 0); E.face = 1; E.pose('assis_etourdi')
        K.warp(-185, 0); K.face = 1; K.pose('sonne_etoiles')
        SH.warp(-260, 0); SH.face = 1; SH.pose('a_terre_sur_le_dos')
        L.warp(140, 0); L.face = -1; L.pose('projetee_en_arriere', k=-1)
        M.warp(40, 26); M.face = -1; M.pose('vol')
        de.cam_plongee(cam, cx=-40, z=2.6, hauteur=560, pieds=0.60)
        vivants.append(de.feuilles(D, 80, 40, 6, 0, n=16, souffle=2.4, vent=0.2, chute=0.2, etendue=(80, 10, 120), delay=-22))
        return 'plongee_crepuscule'

    def coucher_miroir():         # lumière « coucher » (scène 2) et décor en miroir (préau à droite)
        D.bg = de.bg('cour', 'coucher', miroir=True); D.clear_decals()
        only(E, K)
        E.warp(-60, 0); E.face = 1; E.pose('neutre_profil')
        K.warp(60, 0); K.face = -1; K.pose('neutre_garde_profil')
        cam.cut(cx=40, cy=cam.cyg(3.0), z=3.0, hc=38)
        return 'cour_coucher_miroir'

    return [pl_crepuscule, pm_crepuscule, gp_metallix, nuit, aube, pilier, tour, facade, plongee, coucher_miroir]


def main():
    want = sys.argv[1] if len(sys.argv) > 1 else None
    os.makedirs(OUT, exist_ok=True)
    D = Director(12)
    S = Stage(D)
    A = {k: S.add(k, x=0, face=1) for k in ('evan', 'metallix', 'erzo', 'ink', 'ashura', 'luna')}
    fns = shots(D, S, A)
    names = []

    def run():
        for f in fns:
            names.append(f())
            yield 1
    D.run(run())
    outs = []
    for i, dl in enumerate(D.frames[:len(names)]):
        if want and not names[i].startswith(want): continue
        t = time.time()
        img = render.render_frame(dl)
        p = os.path.join(OUT, f'{i + 1:02d}_{names[i]}.png')
        cv2.imwrite(p, img)
        outs.append(p)
        print(f'{p}  ({time.time() - t:.2f} s)')
    if not want and outs:
        th = [cv2.resize(cv2.imread(p), (640, 360), interpolation=cv2.INTER_AREA) for p in outs]
        while len(th) % 3: th.append(np.zeros_like(th[0]))
        rows = [np.hstack(th[i:i + 3]) for i in range(0, len(th), 3)]
        cv2.imwrite(os.path.join(OUT, 'planche.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == '__main__':
    main()
