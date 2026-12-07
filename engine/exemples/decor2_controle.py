"""Images de contrôle des décors réalistes du film 2 (engine/decor2.py + look2.py), rendues par le vrai moteur.

  python3 -I engine/exemples/decor2_controle.py                 -> out/film2/decors/<décor>_<variante>.png (+ planche.jpg)
  python3 -I engine/exemples/decor2_controle.py cour            -> seulement les images dont le nom commence par « cour »
  python3 -I engine/exemples/decor2_controle.py reaction        -> 3 images successives d'un choc puis d'un dégât (cour)
  python3 -I engine/exemples/decor2_controle.py temps           -> coût mesuré par image (fond seul / image complète)
"""
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import cv2
import numpy as np
from engine.director import Director
from engine.moves import Stage
from engine import decor2, render, paths

OUT = os.path.join(paths.OUT, 'film2', 'decors')
# (nom, décor, lumière, état, caméra (cx, cy, z, hc), persos [(clé, x, y, face)])
MOYEN = dict(cy=34, z=6.0, hc=38)
LARGE = dict(cy=70, z=2.6, hc=46)
VUES = [
    ('cour_jour', 'cour', 'jour', 'normal', dict(cx=-40, **MOYEN), [('evan', -70, 0, 1), ('ashura', -10, 0, -1), ('luna', 34, 0, -1)]),
    ('cour_jour_large', 'cour', 'jour', 'normal', dict(cx=200, **LARGE), [('evan', 60, 0, 1), ('ashura', 330, 60, -1), ('luna', -80, 0, 1)]),
    ('cour_crepuscule_siege', 'cour', 'crepuscule', 'siege', dict(cx=520, **MOYEN), [('evan', 480, 0, 1), ('ashura', 560, 0, -1)]),
    ('cour_crepuscule_siege_large', 'cour', 'crepuscule', 'siege', dict(cx=-300, **LARGE), [('evan', -420, 0, 1), ('ashura', -150, 90, -1), ('luna', -520, 0, 1)]),
    ('cour_rouge_ruine', 'cour', 'rouge', 'ruine', dict(cx=120, **MOYEN), [('evan', 80, 0, 1), ('luna', 160, 0, -1)]),
    ('cour_rouge_ruine_large', 'cour', 'rouge', 'ruine', dict(cx=900, **LARGE), [('evan', 760, 0, 1), ('ashura', 1040, 70, -1)]),
    ('cour_dore', 'cour', 'dore', 'normal', dict(cx=-1150, **MOYEN), [('evan', -1190, 0, 1), ('luna', -1110, 0, -1)]),
    ('cour_nuit_toit', 'cour', 'nuit', 'toit', dict(cx=0, **MOYEN), [('evan', -40, 0, 1), ('ashura', 40, 0, -1)]),
    ('cour_crepuscule_toit_large', 'cour', 'crepuscule', 'toit', dict(cx=-200, **LARGE), [('evan', -330, 0, 1), ('ashura', -60, 50, -1)]),
    ('cour_jour_dome_large', 'cour', 'jour', 'dome', dict(cx=0, cy=96, z=2.2, hc=52), [('evan', -60, 0, 1), ('ashura', 80, 0, -1)]),
    ('cour_crepuscule_cratere_large', 'cour', 'crepuscule', 'cratere', dict(cx=0, **LARGE), [('evan', -150, 0, 1), ('ashura', 170, 0, -1)]),
    ('cour_orage_cratere', 'cour', 'orage', 'cratere', dict(cx=60, **MOYEN), [('evan', 20, 0, 1), ('ashura', 100, 0, -1)]),
    ('ciel_crepuscule', 'ciel', 'crepuscule', 'normal', dict(cx=0, cy=300, z=5.0, hc=300), [('evan', -50, 292, 1), ('ashura', 50, 305, -1)]),
    ('ciel_rouge_large', 'ciel', 'rouge', 'normal', dict(cx=0, cy=320, z=2.4, hc=320), [('evan', -160, 300, 1), ('ashura', 150, 350, -1)]),
    ('ciel_aube', 'ciel', 'aube', 'normal', dict(cx=0, cy=300, z=4.0, hc=300), [('evan', -60, 296, 1), ('luna', 60, 300, -1)]),
    ('ciel_crepuscule_trouee', 'ciel', 'crepuscule', 'trouee', dict(cx=0, cy=420, z=2.4, hc=330), [('evan', -120, 400, 1), ('ashura', 120, 440, -1)]),
    ('espace_profond', 'espace', 'espace', 'profond', dict(cx=0, cy=200, z=4.6, hc=200), [('evan', -60, 195, 1), ('ashura', 60, 205, -1)]),
    ('espace_profond_large', 'espace', 'noir', 'profond', dict(cx=0, cy=200, z=2.2, hc=200), [('evan', -200, 180, 1), ('ashura', 180, 230, -1)]),
    ('espace_normal', 'espace', 'espace', 'normal', dict(cx=0, **MOYEN), [('evan', -50, 0, 1), ('ashura', 50, 0, -1)]),
    ('espace_relais_large', 'espace', 'espace', 'relais', dict(cx=0, cy=110, z=2.2, hc=60), [('evan', -160, 0, 1), ('ashura', 200, 0, -1)]),
    ('espace_morts_large', 'espace', 'espace', 'morts', dict(cx=0, **LARGE), [('evan', -100, 0, 1), ('luna', 120, 0, -1)]),
    ('espace_boucliers', 'espace', 'espace', 'boucliers', dict(cx=0, cy=60, z=3.4, hc=44), [('evan', -60, 0, 1), ('luna', 60, 0, -1)]),
    ('snowdin_neige', 'snowdin', 'neige', 'normal', dict(cx=-560, **MOYEN), [('evan', -610, 0, 1), ('ashura', -520, 0, -1)]),
    ('snowdin_neige_large', 'snowdin', 'neige', 'normal', dict(cx=300, **LARGE), [('evan', 180, 0, 1), ('ashura', 430, 60, -1)]),
    ('snowdin_rouge_glitch_large', 'snowdin', 'rouge', 'glitch', dict(cx=-300, **LARGE), [('evan', -420, 0, 1), ('ashura', -180, 40, -1)]),
    ('snowdin_crepuscule_ravage', 'snowdin', 'crepuscule', 'ravage', dict(cx=800, cy=50, z=3.6, hc=42), [('evan', 730, 0, 1), ('ashura', 870, 0, -1)]),
    ('temple_jour', 'temple', 'jour', 'normal', dict(cx=-300, **MOYEN), [('evan', -340, 0, 1), ('luna', -260, 0, -1)]),
    ('temple_jour_large', 'temple', 'jour', 'normal', dict(cx=0, cy=96, z=2.2, hc=52), [('evan', -120, 0, 1), ('luna', 130, 0, -1)]),
    ('temple_orage_simulation_large', 'temple', 'orage', 'simulation', dict(cx=60, **LARGE), [('evan', -80, 0, 1), ('ashura', 200, 60, -1)]),
    ('ecole_int_couloir', 'ecole_int', 'int_neon', 'couloir', dict(cx=620, **MOYEN), [('evan', 570, 0, 1), ('ashura', 670, 0, -1)]),
    ('ecole_int_couloir_alarme_large', 'ecole_int', 'int_alarme', 'couloir', dict(cx=300, cy=60, z=3.6, hc=44), [('evan', 200, 0, 1), ('ashura', 400, 0, -1)]),
    ('ecole_int_salle_large', 'ecole_int', 'int_cyan', 'salle', dict(cx=120, cy=84, z=2.8, hc=50), [('evan', -140, 0, 1), ('ashura', 150, 0, -1)]),
    ('ecole_int_salle_alarme', 'ecole_int', 'int_alarme', 'salle', dict(cx=160, **MOYEN), [('evan', 110, 0, 1), ('ashura', 210, 0, -1)]),
    ('usine_couloir', 'usine', 'int_alarme', 'couloir', dict(cx=280, cy=56, z=3.8, hc=44), [('evan', 190, 0, 1), ('ashura', 370, 0, -1)]),
    ('usine_capsules_large', 'usine', 'int_cyan', 'capsules', dict(cx=-60, cy=100, z=2.4, hc=52), [('evan', -180, 0, 1), ('ashura', 80, 0, -1)]),
    ('usine_relais_large', 'usine', 'int_nuit', 'relais', dict(cx=0, cy=100, z=2.4, hc=52), [('evan', -200, 0, 1), ('ashura', 210, 0, -1)]),
    ('memoire', 'memoire', 'noir', 'normal', dict(cx=0, cy=50, z=4.0, hc=42), [('evan', -50, 0, 1), ('luna', 50, 0, -1)]),
    ('reunion_jour', 'reunion', 'int_jour', 'normal', dict(cx=0, cy=50, z=4.0, hc=42), [('evan', -80, 0, 1), ('ashura', 20, 0, -1), ('luna', 90, 0, -1)]),
    ('reunion_alarme_large', 'reunion', 'int_alarme', 'normal', dict(cx=0, cy=74, z=2.9, hc=48), [('evan', -150, 0, 1), ('ashura', 160, 0, -1)]),
]


def installe(D, S, A, vue):
    nom, dec, lum, etat, cam, persos = vue
    for a in A.values(): a.visible = False
    decor2.pose(D, dec, lum, etat, garde=False)
    for (k, x, y, face) in persos:
        a = A[k]; a.visible = True; a.warp(x, y); a.face = face; S.idle(a)
    D.cam.cut(cx=cam['cx'], cy=cam['cy'], z=cam['z'], hc=cam['hc'], auto_hc=False)
    return nom


def rendre(vues, n_avant=40):
    """une image par vue, après n_avant images de vie (vent, poussière)"""
    D = Director(len(vues) * (n_avant + 1) + 4); S = Stage(D)
    A = {k: S.add(k, x=0, face=1) for k in ('evan', 'ashura', 'luna')}
    noms = []

    def run():
        for v in vues:
            noms.append(installe(D, S, A, v))
            yield n_avant + 1
    D.run(run())
    outs = []
    for i, nom in enumerate(noms):
        dl = D.frames[i * (n_avant + 1) + n_avant]
        t = time.time(); img = render.render_frame(dl); dt = time.time() - t
        t = time.time(); img = render.render_frame(dl); dt2 = time.time() - t
        p = os.path.join(OUT, nom + '.png'); cv2.imwrite(p, img); outs.append(p)
        print(f'{p}  (1re image {dt:.2f} s, suivante {dt2:.3f} s)', flush=True)
    return outs


def reaction():
    """cour (jour) : 3 images successives d'un choc (onde, poussière, arbres couchés, vitres), puis d'un dégât (cratère + mur)"""
    D = Director(200); S = Stage(D)
    A = {k: S.add(k, x=0, face=1) for k in ('evan', 'ashura', 'luna')}
    prises = {}

    def run():
        installe(D, S, A, ('x', 'cour', 'jour', 'normal', dict(cx=40, cy=62, z=3.4, hc=44), [('evan', -40, 0, 1), ('ashura', 120, 0, -1)]))
        yield 30
        decor2.choc(D, 40, 0, 1.0); decor2.lumiere(D, 40, 20, '#9ad0ff', 1.4, 160, 26)
        for k, n in enumerate((3, 10, 22)):
            yield n - (0 if k == 0 else (3, 10, 22)[k - 1]); prises[f'cour_choc_{k + 1}'] = D.f - 1
        yield 40
        decor2.degat(D, 40, 'cratere', 90); decor2.degat(D, -205, 'mur', 100, y=105); decor2.degat(D, -150, 'fissure', 120, profondeur=-40)
        decor2.degat(D, -60, 'vitre', y=150); decor2.degat(D, 390, 'vitre', y=60)
        decor2.choc(D, 40, 0, 0.7)
        for k, n in enumerate((2, 12, 40)):
            yield n - (0 if k == 0 else (2, 12, 40)[k - 1]); prises[f'cour_degat_{k + 1}'] = D.f - 1
        yield 2
    D.run(run())
    outs = []
    for nom, f in prises.items():
        p = os.path.join(OUT, nom + '.png'); cv2.imwrite(p, render.render_frame(D.frames[f])); outs.append(p); print(p, flush=True)
    return outs


def temps():
    """coût par image 1080p, un seul cœur : fond r2 seul, image complète r2, image complète décor du film 1"""
    cv2.setNumThreads(1)
    from engine import kit
    D = Director(40); S = Stage(D)
    A = {k: S.add(k, x=0, face=1) for k in ('evan', 'ashura', 'luna')}

    def run():
        installe(D, S, A, VUES[0]); yield 12
        installe(D, S, A, VUES[1]); yield 12
    D.run(run())
    for nom, f in (('moyen', 6), ('large', 18)):
        dl = D.frames[f]; render.render_frame(dl)
        cam = dict(zip(('cx', 'cy', 'z', 'roll', 'hc', 'shx', 'shy'), dl['cam']))
        t = time.time()
        for _ in range(5): decor2.render(cam, dl['bg'], dl['f'], dl)
        a = (time.time() - t) / 5
        t = time.time()
        for _ in range(5): render.render_frame(dl)
        b = (time.time() - t) / 5
        print(f'cour {nom} : fond r2 {a * 1000:.0f} ms ; image complète {b * 1000:.0f} ms')
    D1, S1 = kit.scene(1.0, vue='cour', lumiere='crepuscule')
    a1 = kit.acteur(D1, 'evan', -30); a2 = kit.acteur(D1, 'ashura', 30, face=-1)
    D1.cam.cut(cx=0, cy=34, z=6.0)

    def run1():
        yield 5
    D1.run(run1())
    dl = D1.frames[2]; render.render_frame(dl)
    t = time.time()
    for _ in range(5): render.render_frame(dl)
    print(f'film 1 (cour, crépuscule) : image complète {(time.time() - t) / 5 * 1000:.0f} ms')


def main():
    want = sys.argv[1] if len(sys.argv) > 1 else None
    os.makedirs(OUT, exist_ok=True)
    if want == 'temps': return temps()
    if want == 'reaction': return reaction()
    outs = rendre([v for v in VUES if not want or v[0].startswith(want)])
    if not want: outs += reaction()
    if outs and not want:
        ims = [cv2.resize(cv2.imread(p), (480, 270), interpolation=cv2.INTER_AREA) for p in outs]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(os.path.join(OUT, 'planche.jpg'), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == '__main__':
    main()
