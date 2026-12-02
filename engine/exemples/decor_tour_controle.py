"""Images de contrôle des décors de la tour (engine/decor_tour.py) : toit (nuit, or, aube, dalle arrachée, compte à rebours),
escalier, puits des paramètres, toits de l'école, cour en ruines. Rendues par le vrai moteur (Director -> render_frame),
avec Evan et Metallix (et d'autres) pour vérifier que les persos se détachent du fond.

  python3 -I engine/exemples/decor_tour_controle.py            -> out/decor/tour/*.png + out/decor/tour/planche.jpg
  python3 -I engine/exemples/decor_tour_controle.py toit_nuit  -> seulement les images dont le nom commence ainsi
"""
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import cv2
import numpy as np
from engine.director import Director
from engine.moves import Stage
from engine import decor_tour as dt, render, paths

OUT = os.path.join(paths.OUT, 'decor', 'tour')


def shots(D, S, A):
    E, M, K, HN, SA, SH, L = A['evan'], A['metallix'], A['erzo'], A['hanane'], A['sasaki'], A['ashura'], A['luna']
    cam = D.cam

    def only(*acts):
        for a in A.values(): a.visible = a in acts; a.shadow = True; a.d = 0.0

    def toit_nuit_PL():
        D.bg = dt.bg('toit', 'nuit', compte=430); D.clear_decals()
        only(E, M, K, HN)
        K.warp(-150, 0); K.face = 1; K.pose('neutre_garde_profil')
        HN.warp(-95, 0); HN.face = 1; HN.pose('neutre_poings_sur_hanches')
        E.warp(-30, 0); E.face = 1; E.pose('neutre_profil')
        M.warp(90, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=-20, cy=cam.cyg(3.0), z=3.0, hc=38)
        return 'toit_nuit_PL'

    def toit_nuit_haut():
        D.bg = dt.bg('toit', 'nuit', compte=395); D.clear_decals()
        D.decal('crater', -120, -20, 20); D.decal('crack', 60, 60, 30)
        only(E, M, K)
        K.warp(-120, 0); K.face = 1; K.pose('neutre_garde_profil')
        E.warp(-10, 0); E.face = 1; E.pose('en_garde_de_face')
        M.warp(110, 0); M.face = -1; M.pose('garde')
        dt.cam_haute(cam, cx=0, z=2.0, hauteur=330, pieds=0.72)
        return 'toit_nuit_haut_cratere'

    def toit_nuit_GP():
        D.bg = dt.bg('toit', 'nuit'); D.clear_decals()
        only(M)
        M.warp(0, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=-6, cy=26, z=15.0, hc=20)
        return 'toit_nuit_GP_metallix'

    def toit_or():
        D.bg = dt.bg('toit', 'or'); D.clear_decals()
        only(E, M)
        E.warp(-60, 0); E.face = 1; E.pose('en_garde_de_face')
        M.warp(60, 0); M.face = -1; M.pose('garde')
        cam.cut(cx=0, cy=cam.cyg(5.0) + 4, z=5.0, hc=32)
        return 'toit_or_PM'

    def toit_aube():
        D.bg = dt.bg('toit', 'aube'); D.clear_decals()
        only(E, M)
        E.warp(-50, 0); E.face = 1; E.pose('neutre_profil')
        M.warp(80, 0); M.face = -1; M.pose('neutre')
        dt.cam_haute(cam, cx=0, z=2.6, hauteur=200, pieds=0.70)
        return 'toit_aube_haut'

    def toit_dalle():
        D.bg = dt.bg('toit', 'nuit', dalle=True, compte=335); D.clear_decals()
        only(E, M)
        E.warp(170, 0); E.face = -1; E.pose('neutre_profil')
        M.warp(-60, 60); M.face = 1; M.pose('vol')
        dt.cam_haute(cam, cx=0, z=2.2, hauteur=300, pieds=0.66)
        return 'toit_nuit_dalle'

    def escalier():
        D.bg = dt.bg('escalier'); D.clear_decals()
        only(SH, L, SA)
        SH.warp(-60, 0); SH.face = 1; SH.pose('garde_prete')
        L.warp(-110, 0); L.face = -1; L.pose('neutre_bras_croises')
        SA.warp(20, 0); SA.face = -1; SA.pose('garde_combat')
        cam.cut(cx=-20, cy=cam.cyg(3.2) + 10, z=3.2, hc=40)
        return 'escalier_lampe_PL'

    def escalier_metallix():
        D.bg = dt.bg('escalier'); D.clear_decals()
        only(E, M)
        E.warp(-40, 0); E.face = 1; E.pose('en_garde_de_face')
        M.warp(50, 0); M.face = -1; M.pose('garde')
        cam.cut(cx=0, cy=cam.cyg(6.0) + 4, z=6.0, hc=30)
        return 'escalier_lampe_PM'

    def puits_bas():
        D.bg = dt.bg('puits', efface=0); D.clear_decals()
        only(SA, M)
        SA.warp(-30, 0); SA.face = 1; SA.pose('main_en_visiere')
        M.warp(60, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=0, cy=cam.cyg(3.0) + 60, z=3.0, hc=120, auto_hc=False)
        return 'puits_bleu_bas'

    def puits_milieu():
        D.bg = dt.bg('puits', efface=3); D.clear_decals()
        only(SA, E)
        SA.warp(-20, 900); SA.face = 1; SA.pose('appelle_crie'); SA.shadow = False
        E.warp(70, 880); E.face = -1; E.pose('neutre_profil'); E.shadow = False
        dt.cam_puits(cam, 900, cx=0, z=2.6)
        return 'puits_bleu_milieu_efface3'

    def puits_bouton():
        D.bg = dt.bg('puits'); D.clear_decals()
        only(SA)
        B = dt.BOUTON
        SA.warp(B['x'] - 60, B['y'] - 90); SA.face = 1; SA.pose('vacille_au_bord'); SA.shadow = False
        dt.cam_puits(cam, B['y'] + 10, cx=B['x'], z=4.5)
        return 'puits_bleu_bouton'

    def toits():
        D.bg = dt.bg('toits', 'nuit'); D.clear_decals()
        only(E, M)
        E.warp(-180, 0); E.face = 1; E.pose('neutre_profil')
        M.warp(80, 0); M.face = -1; M.pose('garde')
        cam.cut(cx=-60, cy=cam.cyg(2.6), z=2.6, hc=40)
        return 'toits_nuit_PL'

    def toits_haut():
        D.bg = dt.bg('toits', 'nuit'); D.clear_decals()
        only(E, M)
        E.warp(-420, 30); E.face = 1; E.pose('neutre_profil'); E.shadow = False
        M.warp(-250, 0); M.face = -1; M.pose('garde')
        cam.cut(cx=-330, cy=cam.cyg(3.0) + 30, z=3.0, hc=110, auto_hc=False)
        return 'toits_nuit_vide'

    def ruines():
        D.bg = dt.bg('ruines', 'violet', compte=520); D.clear_decals()
        D.decal('crater', 120, 40, 22)
        only(E, M, HN, SH)
        E.warp(-60, 0); E.face = 1; E.pose('neutre_profil')
        HN.warp(20, 0); HN.face = -1; HN.pose('neutre_poings_sur_hanches')
        SH.warp(-130, 0); SH.face = 1; SH.pose('yeux_fermes_tete_basse')
        M.warp(160, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=0, cy=cam.cyg(3.0), z=3.0, hc=38)
        return 'ruines_violet_PL'

    def ruines_gp():
        D.bg = dt.bg('ruines', 'violet'); D.clear_decals()
        only(M)
        M.warp(0, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=-6, cy=26, z=15.0, hc=20)
        return 'ruines_violet_GP_metallix'

    return [toit_nuit_PL, toit_nuit_haut, toit_nuit_GP, toit_or, toit_aube, toit_dalle, escalier, escalier_metallix,
            puits_bas, puits_milieu, puits_bouton, toits, toits_haut, ruines, ruines_gp]


def main():
    want = sys.argv[1] if len(sys.argv) > 1 else None
    os.makedirs(OUT, exist_ok=True)
    D = Director(40)
    S = Stage(D)
    A = {k: S.add(k, x=0, face=1) for k in ('evan', 'metallix', 'erzo', 'hanane', 'sasaki', 'ashura', 'luna')}
    fns = shots(D, S, A)
    D.N = len(fns) if not want else 40
    if want: fns = [f for f in fns if f.__name__.startswith(want) or want in f.__name__]
    names = []

    def run():
        for f in fns:
            names.append(f())
            yield 1
    D.run(run())
    outs = []
    for i, dl in enumerate(D.frames[:len(names)]):
        t = time.time()
        img = render.render_frame(dl)
        p = os.path.join(OUT, f'{names[i]}.png')
        cv2.imwrite(p, img)
        outs.append(p)
        print(f'{p}  ({time.time() - t:.2f} s)', flush=True)
    if not want and outs:
        th = [cv2.resize(cv2.imread(p), (640, 360), interpolation=cv2.INTER_AREA) for p in outs]
        while len(th) % 3: th.append(np.zeros_like(th[0]))
        rows = [np.hstack(th[i:i + 3]) for i in range(0, len(th), 3)]
        cv2.imwrite(os.path.join(OUT, 'planche.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == '__main__':
    main()
