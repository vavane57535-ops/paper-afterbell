#!/usr/bin/env python3
"""Planches de contrôle des effets réalistes (engine/fx2.py) -> out/film2/fx/<kind>.png + _tous.png
  python3 -I tools/fx2_planches.py            toutes
  python3 -I tools/fx2_planches.py r_choc r_faisceau     seulement celles-là (et _tous.png n'est pas refait)
Chaque planche : 6 instants de l'effet sur le décor cour, Evan à gauche pour l'échelle."""
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
import cv2
from engine import kit, render, fx2      # noqa: F401  (fx2 enregistre les kinds)

OUT = os.path.join(ROOT, 'out', 'film2', 'fx')
PLEIN = ('r_vent',)
Z = 5.0
# (nom du fichier, [(kind, durée, couche, params, attach?)], âges à montrer, zoom)
CAS = [
    ('r_choc', [('r_choc', 12, 'over', dict(x=6, y=20, force=0.9, angle=0, couleur='blanc'), 0)], [0, 1, 2, 4, 7, 10], 6.0),
    ('r_onde', [('r_onde', 16, 'under', dict(x=20, y=0, r=75, plat=0.26, force=0.9), 0),
                ('r_onde', 14, 'over', dict(x=20, y=30, r=45, plat=1.0, force=0.7, couleur='cyan'), 0)], [1, 3, 5, 8, 11, 14], Z),
    ('r_poussiere', [('r_poussiere', 34, 'over', dict(x=20, y=0, n=14, taille=10, couleur='sable'), 0)], [1, 4, 8, 14, 22, 30], Z),
    ('r_debris', [('r_debris', 46, 'over', dict(x=20, y=1, n=18, force=5.0, dir=90, ouverture=130, sol=0, matiere='beton'), 0),
                  ('r_poussiere', 30, 'over', dict(x=20, y=0, n=8, taille=8, couleur='beton'), 0)], [1, 4, 8, 14, 24, 40], Z),
    ('r_etincelles', [('r_etincelles', 26, 'over', dict(x=20, y=14, n=40, vitesse=5.5, dir=60, ouverture=120, sol=0, couleur='or'), 0)], [0, 2, 5, 9, 14, 22], Z),
    ('r_fissure', [('r_fissure', 400, 'under', dict(x=20, y=0, r=34, lueur='orange', lueur_duree=30), 0)], [0, 1, 3, 10, 22, 40], Z),
    ('r_cratere', [('r_cratere', 400, 'under', dict(x=20, y=0, r=30, lueur='orange', lueur_duree=30), 0)], [0, 1, 3, 10, 22, 40], Z),
    ('r_explosion', [('r_explosion', 54, 'over', dict(x=30, y=14, r=30, force=0.9, sol=0), 0)], [0, 2, 5, 11, 22, 44], 4.2),
    ('r_explosion_energie', [('r_explosion', 30, 'over', dict(x=30, y=20, r=26, force=0.9, sol=0, couleur='bleu', debris=0), 0)], [0, 2, 5, 9, 15, 24], 4.2),
    ('r_faisceau', [('r_faisceau', 44, 'over', dict(x0=-22, y0=19, x1=150, y1=19, largeur=11, couleur='bleu', pousse=6, fin=7), 0)], [0, 2, 5, 14, 30, 40], 4.6),
    ('r_faisceau_sombre', [('r_faisceau', 44, 'over', dict(x0=120, y0=24, x1=-10, y1=20, largeur=10, couleur='sombre', sombre=True, pousse=6, fin=7), 0)], [0, 2, 5, 14, 30, 40], 4.6),
    ('r_duel', [('r_duel', 60, 'over', dict(xa=-22, ya=19, xb=120, yb=20, u=[(0, 0.5), (20, 0.35), (45, 0.7), (60, 0.8)], couleur_a='bleu', couleur_b='sombre', sombre_b=True, largeur=10), 0)],
     [0, 3, 8, 20, 40, 55], 4.6),
    ('r_boule', [('r_boule', 50, 'over', dict(x=10, y=20, r=[(0, 2), (30, 9), (50, 10)], couleur='bleu', aspire=22, eclairs=3), 0),
                 ('r_boule', 50, 'over', dict(x=62, y=22, r=[(0, 2), (30, 10), (50, 11)], couleur='sombre', sombre=True, aspire=18, eclairs=2), 0)], [1, 6, 14, 24, 36, 48], Z),
    ('r_aura', [('r_aura', 60, 'under', dict(h=58, l=22, couleur='or', eclairs=2), 1),
                ('r_aura', 60, 'over', dict(h=58, l=22, couleur='or', devant=1.0, intensite=0.7, etincelles=0), 1)], [1, 5, 12, 24, 40, 57], 6.5),
    ('r_aura_sombre', [('r_aura', 60, 'under', dict(h=58, l=22, couleur='chaos', sombre=True, eclairs=2, couleur_eclairs='rouge'), 1),
                       ('r_aura', 60, 'over', dict(h=58, l=22, couleur='chaos', devant=1.0, intensite=0.6, etincelles=0), 1)], [1, 5, 12, 24, 40, 57], 6.5),
    ('r_eclair', [('r_eclair', 30, 'over', dict(x=-38, y=17, r=22, n=4, couleur='vert'), 0),
                  ('r_eclair', 30, 'over', dict(x=-20, y=22, x2=70, y2=10, couleur='vert'), 0)], [0, 2, 4, 9, 17, 28], Z),
    ('r_teleport', [('r_teleport', 12, 'over', dict(x=20, y=0, h=34, couleur='cyan', sens=1), 0),
                    ('r_teleport', 12, 'over', dict(x=70, y=0, h=34, couleur='rouge', sens=-1), 0)], [0, 1, 3, 5, 8, 11], Z),
    ('r_trainee', [('r_trainee', 14, 'under', dict(x=-30, y=17, x2=95, y2=17, l=12, couleur='bleu'), 0),
                   ('r_trainee', 14, 'under', dict(pts=[(-20, 60), (10, 78), (40, 80), (70, 66), (95, 44)], l=10, couleur='or'), 0)], [0, 2, 4, 7, 10, 13], 4.6),
    ('r_vent', [('r_vent', 40, 'under', dict(dir=180, n=0, flou=41), 0), ('r_vent', 40, 'over', dict(dir=180, n=30, alpha=0.5), 0)], [1, 4, 8, 16, 28, 38], Z),
    ('r_lueur', [('r_lueur', 40, 'under', dict(x=20, y=0, r=45, couleur='or', intensite=0.9), 0),
                 ('r_lueur', 40, 'over', dict(x=70, y=30, r=18, couleur='cyan', sol=False, coeur=True, intensite=0.9), 0)], [1, 4, 10, 20, 30, 38], Z),
    ('r_feu', [('r_feu', 60, 'over', dict(mode='foyer', x=20, y=0, l=13, h=30), 0),
               ('r_feu', 60, 'over', dict(mode='jet', x=45, y=22, dir=8, l=70, largeur=24), 0),
               ('r_feu', 60, 'over', dict(mode='braises', x=20, y=0, l=40, h=70, n=24), 0)], [1, 5, 12, 24, 40, 57], 4.6),
    ('r_cristal', [('r_cristal', 60, 'over', dict(mode='pousse', x=14, y=0, n=8, h=40, l=22), 0),
                   ('r_cristal', 50, 'over', dict(mode='eclats', x=80, y=20, n=14, force=4.5, dir=110, sol=0), 0)], [1, 3, 6, 12, 26, 44], Z),
    ('r_ombre', [('r_ombre', 60, 'over', dict(mode='tentacules', x=100, y=22, x2=-30, y2=18, n=5, largeur=6), 0),
                 ('r_ombre', 60, 'under', dict(mode='fumee', x=100, y=0, n=12, taille=11), 0)], [1, 4, 9, 18, 34, 54], 4.6),
]


def build(cas):
    nom, fxs, ages, z = cas
    N = max(ages) + 4
    D, S = kit.scene(images=N, vue='cour', lumiere='crepuscule')
    E = kit.acteur(D, 'evan', x=-38, face=1)

    def main():
        D.cam.cut(cx=28 if z < 5.6 else 0, cy=D.cam.cyg(z) + 4, z=z)
        yield 1
        for (kind, dur, layer, params, att) in fxs:
            D.fx(kind, dur, layer, attach=E if att else None, **params)
        yield N
    D.run(main())
    return D


def planche(cas):
    nom, fxs, ages, z = cas
    t0 = time.time()
    D = build(cas)
    ims = []
    dt = []
    for a in ages:
        t1 = time.time()
        fr = render.render_frame(D.frames[1 + a], with_ui=False)
        dt.append(time.time() - t1)
        if z >= 5.0 and nom not in PLEIN: fr = np.ascontiguousarray(fr[330:870, 480:1440])      # détail à l'échelle 1
        else: fr = cv2.resize(fr, (960, 540), interpolation=cv2.INTER_AREA)
        cv2.putText(fr, f'{nom}  age {a}', (14, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(fr, f'{nom}  age {a}', (14, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
        ims.append(fr)
    sheet = np.vstack([np.hstack(ims[:3]), np.hstack(ims[3:])])
    cv2.imwrite(os.path.join(OUT, nom + '.png'), sheet)
    print(f'{nom:22s} rendu moyen {np.mean(dt) * 1000:.0f} ms/image (max {max(dt) * 1000:.0f})  total {time.time() - t0:.1f} s', flush=True)
    return ims


def main():
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    tous = []
    for cas in CAS:
        if only and cas[0] not in only: continue
        ims = planche(cas)
        tous.append(cv2.resize(ims[3], (640, 360), interpolation=cv2.INTER_AREA))
    if not only:
        while len(tous) % 4: tous.append(np.zeros_like(tous[0]))
        rows = [np.hstack(tous[i:i + 4]) for i in range(0, len(tous), 4)]
        cv2.imwrite(os.path.join(OUT, '_tous.png'), np.vstack(rows))


if __name__ == '__main__':
    main()
