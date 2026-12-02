"""Images de contrôle des décors D1 « le cyberespace » et D8 « la corbeille » (engine/decor_cyber.py), rendues par le vrai
moteur (Director -> liste d'affichage -> render.render_frame), avec Evan, Metallix, Ink et Darky pour vérifier que les persos
se détachent du fond dans chaque vue et chaque lumière, + les effets (repli de l'île, flux de données, bord qui s'effrite).

  python3 -I engine/exemples/decor_cyber_controle.py            -> out/decor/cyber/*.png (1920x1080) + planche.jpg
  python3 -I engine/exemples/decor_cyber_controle.py ile        -> seulement les images dont le nom commence par « ile »
"""
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import cv2
import numpy as np
from engine.director import Director
from engine.moves import Stage
from engine import decor_cyber as dc, render, paths

OUT = os.path.join(paths.OUT, 'decor', 'cyber')


def shots(D, S, A):
    E, M, I, K = A['evan'], A['metallix'], A['ink'], A['darky']
    cam = D.cam
    vivants = []

    def only(*acts):
        for a in A.values(): a.visible = a in acts; a.shadow = True; a.d = 0.0; S.rim(a, None)
        while vivants: D.stop_fx(vivants.pop())

    def large_nuit():             # scène 1 : Metallix de dos devant le vide plein d'îles ; Evan pour le contraste
        D.bg = dc.bg('large', 'nuit')
        only(E, M)
        M.warp(-60, 30); M.face = 1; M.pose('dos_vol'); M.shadow = False
        E.warp(70, 30); E.face = -1; E.pose('neutre_profil'); E.shadow = False
        S.rim(M, '#cfe6ff', amt=0.8, light=(0.3, 1.0))          # Metallix (bleu marine) : contour lumineux sur fond sombre
        cam.cut(cx=0, cy=40, z=3.2, hc=220)
        vivants.append(dc.flux(D, 300, delay=-40))
        return 'large_nuit'

    def large_zoom_arriere():     # le grand zoom arrière sur des milliers d'îles (lumière « profond »)
        D.bg = dc.bg('large', 'profond')
        only(M)
        M.warp(-20, 60); M.face = 1; M.pose('dos_vol'); M.shadow = False
        S.rim(M, '#cfe6ff', amt=0.8, light=(0.3, 1.0))
        cam.cut(cx=200, cy=60, z=1.0, hc=320)
        return 'large_profond_zoom_arriere'

    def ile_pl():                 # l'île « Les Potes du Lycée » en plan large, Evan et Metallix dessus
        D.bg = dc.bg('ile', 'nuit')
        only(E, M)
        E.warp(-60, 0); E.face = 1; E.pose('neutre_profil')
        M.warp(60, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=0, cy=55, z=2.2, hc=40)
        vivants.append(dc.flux(D, 300, delay=-60))
        return 'ile_nuit_PL'

    def ile_pm():
        D.bg = dc.bg('ile', 'nuit')
        only(E, M)
        E.warp(-38, 0); E.face = 1; E.pose('en_garde_de_face')
        M.warp(40, 0); M.face = -1; M.pose('garde')
        cam.cut(cx=0, cy=cam.cyg(5.5) + 4, z=5.5, hc=30)
        vivants.append(dc.premier_plan(D, 2))
        return 'ile_nuit_PM'

    def ile_gp():                 # gros plan de dialogue sur Metallix (presque noir) devant l'école
        D.bg = dc.bg('ile', 'nuit')
        only(M)
        M.warp(0, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=-6, cy=26, z=15.0, hc=20)
        return 'ile_nuit_GP_metallix'

    def ile_profond():
        D.bg = dc.bg('ile', 'profond')
        only(E, M)
        E.warp(-50, 0); E.face = 1; E.pose('neutre_profil')
        M.warp(50, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=0, cy=cam.cyg(3.2), z=3.2, hc=36)
        return 'ile_profond_PL'

    def corb_pl():                # la corbeille : Ink debout, Darky assis, + Evan et Metallix pour le contraste
        D.bg = dc.bg('corbeille', 'pale')
        only(E, M, I, K)
        I.warp(-160, 0); I.face = 1; I.pose('neutre')
        K.warp(-60, 0); K.face = -1; K.pose('assis_par_terre')
        E.warp(40, 0); E.face = -1; E.pose('neutre_profil')
        M.warp(130, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=-20, cy=cam.cyg(3.6), z=3.6, hc=34)
        vivants.append(dc.effrite(D, 300))
        return 'corbeille_pale_PL'

    def corb_gp():
        D.bg = dc.bg('corbeille', 'pale')
        only(I)
        I.warp(0, 0); I.face = 1; I.pose('neutre')
        cam.cut(cx=4, cy=30, z=13.0, hc=24)
        vivants.append(dc.premier_plan(D, 2))
        return 'corbeille_pale_GP_ink'

    def corb_bord():              # le bord qui s'effrite : Evan accroché (caméra du côté du vide : cx > BORD_X)
        D.bg = dc.bg('corbeille', 'pale')
        only(E, M)
        E.warp(dc.BORD_X + 4, -26); E.face = -1; E.pose('suspendu'); E.shadow = False
        M.warp(dc.BORD_X - 70, 0); M.face = 1; M.pose('neutre')
        cam.cut(cx=dc.BORD_X + 40, cy=8, z=6.0, hc=30)
        vivants.append(dc.effrite(D, 300, intensite=1.5))
        return 'corbeille_pale_bord'

    def corb_voile():
        D.bg = dc.bg('corbeille', 'voile')
        only(I, K, M)
        I.warp(-120, 0); I.face = 1; I.pose('de_dos')
        K.warp(-30, 0); K.face = -1; K.pose('assis_bras_ecartes')
        M.warp(110, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=-10, cy=cam.cyg(3.4), z=3.4, hc=36)
        vivants.append(dc.premier_plan(D, 2))
        return 'corbeille_voile_PL'

    return [large_nuit, large_zoom_arriere, ile_pl, ile_pm, ile_gp, ile_profond, corb_pl, corb_gp, corb_bord, corb_voile]


def repli_planche():
    """le repli de l'île (vue ile, plan large) : 8 instants -> une planche"""
    n = 130
    D = Director(n)
    S = Stage(D)
    E = S.add('evan', x=0, face=1); E.visible = False

    def run():
        D.bg = dc.bg('ile', 'nuit')
        D.cam.cut(cx=0, cy=55, z=2.2, hc=40)
        yield 10
        dc.repli(D, 110)
        yield n
    D.run(run())
    ims = []
    for f in (5, 18, 30, 42, 54, 70, 90, 112):
        img = render.render_frame(D.frames[f])
        cv2.putText(img, f'image {f}', (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 2.0, (255, 255, 255), 4, cv2.LINE_AA)
        ims.append(cv2.resize(img, (640, 360), interpolation=cv2.INTER_AREA))
    rows = [np.hstack(ims[i:i + 4]) for i in range(0, 8, 4)]
    p = os.path.join(OUT, 'repli_ile_planche.jpg')
    cv2.imwrite(p, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
    cv2.imwrite(os.path.join(OUT, 'repli_ile_image42.png'), render.render_frame(D.frames[42]))
    return p


def main():
    want = sys.argv[1] if len(sys.argv) > 1 else None
    os.makedirs(OUT, exist_ok=True)
    D = Director(12)
    S = Stage(D)
    A = {k: S.add(k, x=0, face=1) for k in ('evan', 'metallix', 'ink', 'darky')}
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
    if not want or 'repli'.startswith(want) or want == 'repli':
        print(repli_planche())
    if outs and not want:
        ims = [cv2.resize(cv2.imread(p), (480, 270), interpolation=cv2.INTER_AREA) for p in outs]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(os.path.join(OUT, 'planche.jpg'), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == '__main__':
    main()
