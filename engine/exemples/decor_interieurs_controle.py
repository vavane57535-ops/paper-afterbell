"""Images de contrôle des décors intérieurs (engine/decor_interieurs.py : D3 #général, D4 le couloir, D5 #bienvenue), rendues par
le vrai moteur (Director -> liste d'affichage -> render.render_frame) avec Evan et Metallix posés devant, pour vérifier que les
persos se détachent du fond dans chaque vue et chaque lumière. Mesure aussi l'écart de luminance perso / fond (L*).

  python3 -I engine/exemples/decor_interieurs_controle.py           -> out/decor/interieurs/*.png + planche.jpg
  python3 -I engine/exemples/decor_interieurs_controle.py couloir   -> seulement les images dont le nom commence par « couloir »
"""
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import cv2
import numpy as np
from engine.director import Director
from engine.moves import Stage
from engine import decor_interieurs as di, render, paths

OUT = os.path.join(paths.OUT, 'decor', 'interieurs')


def shots(D, A):
    E, M = A['evan'], A['metallix']
    cam = D.cam
    vivants = []

    def only(*acts):
        for a in A.values(): a.visible = a in acts; a.shadow = True; a.d = 0.0
        while vivants: D.stop_fx(vivants.pop())

    def duo(vue, lum, z=3.6, cx=0.0, ex=-45, mx=45, hc=34, dy=0.0):
        D.bg = di.bg(vue, lum); D.clear_decals()
        only(E, M)
        E.warp(ex, 0); E.face = 1; E.pose('neutre_profil')
        M.warp(mx, 0); M.face = -1; M.pose('neutre')
        cam.cut(cx=cx, cy=cam.cyg(z) + dy, z=z, hc=hc)

    def general_soir():
        duo('general', 'soir', z=3.4, cx=0, ex=-60, mx=60, hc=36)
        vivants.append(di.ecran(D, 2, 'bestof', vue='general'))
        return 'general_soir_PL'

    def general_soir_gp():                # gros plan de dialogue : Evan assis sur le canapé (profondeur du canapé)
        D.bg = di.bg('general', 'soir'); D.clear_decals()
        only(E)
        E.warp(-10, di.GEN_CANAPE['assise']); E.d = di.GEN_CANAPE['d'] - 2; E.face = 1; E.pose('neutre_profil')
        cam.cut(cx=-4, cy=34, z=9.0, hc=22)
        return 'general_soir_GP_canape'

    def general_noir():
        duo('general', 'noir', z=3.6, cx=-60, ex=-110, mx=-10, hc=36)
        vivants.append(di.ecran(D, 2, 'rouge', vue='general'))
        return 'general_noir_PL'

    def general_jour():
        duo('general', 'jour', z=3.4, cx=60, ex=10, mx=120, hc=36)
        return 'general_jour_PL'

    def general_bouton():                 # le bouton « APPUYER ICI » : Metallix à côté, posé à la profondeur du mur
        D.bg = di.bg('general', 'soir', dof=1.2); D.clear_decals()
        only(M)
        M.warp(di.GEN_BOUTON['x'] - 26, 0); M.d = di.GEN_BOUTON['d'] - 4; M.face = 1; M.pose('neutre')
        cam.cut(cx=di.GEN_BOUTON['x'] - 10, cy=32, z=8.0, hc=30)
        vivants.append(di.alarme(D, 2, 'general', force=0.8, periode=40, delay=-20))
        return 'general_soir_bouton_alarme'

    def tele_soir():
        duo('tele', 'soir', z=3.6, cx=0, ex=-70, mx=70, hc=34)
        vivants.append(di.ecran(D, 2, 'bestof', vue='tele'))
        return 'tele_soir_PL'

    def tele_noir():
        duo('tele', 'noir', z=4.0, cx=0, ex=-60, mx=40, hc=34)
        vivants.append(di.ecran(D, 2, 'rouge', vue='tele'))
        return 'tele_noir_PL_rouge'

    def tele_dos():                       # la bande de dos sur le canapé devant la télé (Evan assis, dos du canapé devant)
        D.bg = di.bg('tele', 'jour'); D.clear_decals()
        only(E)
        E.warp(-20, di.CANAPE_DOS['assise']); E.face = 1; E.pose('neutre_profil')
        cam.cut(cx=0, cy=40, z=5.0, hc=40)
        vivants.append(di.ecran(D, 2, 'bestof', vue='tele'))
        vivants.append(di.premier_plan(D, 2, 'tele', 'jour', objets=[('canape_dos', 0.0, -14.0)]))
        return 'tele_jour_canape_dos'

    def tele_neige():
        duo('tele', 'noir', z=6.5, cx=0, ex=-36, mx=40, hc=30, dy=8)
        vivants.append(di.ecran(D, 2, 'neige', vue='tele'))
        return 'tele_noir_PM_neige'

    def couloir():
        duo('couloir', 'lune', z=3.6, cx=-40, ex=-90, mx=10, hc=34)
        vivants.append(di.alarme(D, 2, 'couloir', force=0.45, periode=40, delay=-20))
        return 'couloir_lune_PL_alarme'

    def couloir_pm():
        duo('couloir', 'lune', z=6.0, cx=-280, ex=-320, mx=-250, hc=30)
        return 'couloir_lune_PM'

    def couloir_axe():
        D.bg = di.bg('couloir_axe', 'lune'); D.clear_decals()
        only(E, M)
        E.warp(-30, 0); E.face = 1; E.pose('neutre_profil')
        M.warp(20, 0); M.d = 160.0; M.face = -1; M.pose('neutre')
        cam.cut(cx=0, cy=cam.cyg(3.6), z=3.6, hc=40)
        vivants.append(di.alarme(D, 2, 'couloir_axe', force=0.4, periode=40, delay=-20))
        return 'couloir_axe_lune'

    def porte_vitree():                   # à travers la vitre : Metallix de l'autre côté de la porte vitrée
        D.bg = di.bg('couloir', 'lune'); D.clear_decals()
        only(M, E)
        M.warp(25, 0); M.face = -1; M.pose('neutre')
        E.warp(-25, 0); E.face = 1; E.pose('neutre_profil')
        cam.cut(cx=0, cy=cam.cyg(5.0) + 6, z=5.0, hc=32)
        vivants.append(di.premier_plan(D, 2, 'couloir', 'lune', objets=[('porte_vitree', 0.0, -40.0)]))
        return 'couloir_lune_a_travers_la_vitre'

    def bienvenue():
        duo('bienvenue', 'lampe', z=3.6, cx=0, ex=-50, mx=50, hc=34)
        vivants.append(di.poussiere(D, 2, 'bienvenue'))
        return 'bienvenue_lampe_PL'

    def bienvenue_gp():
        duo('bienvenue', 'lampe', z=8.0, cx=-14, ex=-26, mx=30, hc=24, dy=4)
        return 'bienvenue_lampe_PM'

    def bienvenue_neuve():
        duo('bienvenue', 'neuve', z=3.6, cx=0, ex=-80, mx=90, hc=34)
        vivants.append(di.tableau(D, 2, 'bienvenue', vue='bienvenue', duree=0))
        vivants.append(di.grain(D, 2))
        return 'bienvenue_neuve_flashback'

    return [general_soir, general_soir_gp, general_noir, general_jour, general_bouton, tele_soir, tele_noir, tele_dos, tele_neige,
            couloir, couloir_pm, couloir_axe, porte_vitree, bienvenue, bienvenue_gp, bienvenue_neuve]


def lstar(img, mask):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    return float(lab[..., 0][mask].mean() * 100 / 255) if mask.any() else float('nan')


def main():
    want = sys.argv[1] if len(sys.argv) > 1 else None
    os.makedirs(OUT, exist_ok=True)
    D = Director(40)
    S = Stage(D)
    A = {k: S.add(k, x=0, face=1) for k in ('evan', 'metallix')}
    fns = shots(D, A)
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
        el = time.time() - t
        # lisibilité : L* de chaque perso contre le fond juste autour (le même plan rendu sans les persos)
        dl2 = dict(dl); dl2['actors'] = []
        bgi = render.render_frame(dl2, with_ui=False)
        diff = cv2.absdiff(img, bgi).max(2) > 18
        info = []
        for a in dl['actors']:
            pass
        n, lab = cv2.connectedComponents(diff.astype(np.uint8))
        for j in range(1, n):
            m = lab == j
            if m.sum() < 400: continue
            ring = cv2.dilate(m.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool) & ~cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
            info.append(f'perso {lstar(img, m):.0f} / fond {lstar(bgi, ring):.0f}')
        p = os.path.join(OUT, f'{i + 1:02d}_{names[i]}.png')
        cv2.imwrite(p, img)
        outs.append(p)
        print(f'{p}  ({el:.2f} s)  ' + ' ; '.join(info))
    if not want and outs:
        th = [cv2.resize(cv2.imread(p), (640, 360), interpolation=cv2.INTER_AREA) for p in outs]
        while len(th) % 4: th.append(np.zeros_like(th[0]))
        rows = [np.hstack(th[i:i + 4]) for i in range(0, len(th), 4)]
        cv2.imwrite(os.path.join(OUT, 'planche.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == '__main__':
    main()
