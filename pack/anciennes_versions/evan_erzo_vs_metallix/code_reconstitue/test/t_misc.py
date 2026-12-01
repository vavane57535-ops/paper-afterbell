import sys; sys.path.insert(0, 'engine')
import numpy as np, cv2
from director import Director
from moves import Stage
D = Director(40)
S = Stage(D)
E, K, M = S.E, S.K, S.M
def main():
    cam = D.cam
    # 0: storm bg + metallix reveal
    D.bg = dict(kind='world', variant='storm')
    M.visible = True; M.warp(0, 0); M.face = -1; M.pose('idle_glare')
    E.warp(-90, 0); K.warp(-60, 0); E.face = K.face = 1
    E.skin = 'gold'; K.skin = 'fire'
    cam.cut(cx=-20, cy=cam.cyg(5.5), z=5.5)
    S.aura(E, 'gold', 30); S.aura(K, 'fire', 30); S.aura(M, 'red', 30)
    yield 4
    # 1: dawn + dialog metallix
    D.bg = dict(kind='world', variant='dawn')
    E.skin = None; K.skin = None
    cam.cut(cx=M.x - 8, cy=34, z=11, hc=14, auto_hc=False)
    u = D.ui('dialog', who='metallix', text='Analyse terminée. Vos techniques sont désormais les miennes.', shown=60, side='right', out=None)
    yield 4
    D.ui_off(u)
    # 2: unknown speaker in smoke
    D.bg = dict(kind='world', variant='gold')
    D.post['smoke'] = dict(dens=0.8)
    M.sil = (12, 10, 14)
    cam.cut(cx=M.x, cy=30, z=8, hc=20, auto_hc=False)
    D.fx('glow_eyes', 8, 'over', x=M.x, y=M.y + 44) if False else None
    u = D.ui('dialog', who='unknown', text='Deux cibles détectées.', shown=40, side='right', out=None)
    yield 4
    D.ui_off(u); D.post.pop('smoke'); M.sil = None
    # 3: HUD
    D.post['hud'] = dict(amt=1.0, targets=[(E.x, E.y + 16, 'EVAN', 1.0, 'VITESSE  98%'), (K.x, K.y + 16, 'ERZO', 0.5, '')], msg='[DONNEES COPIEES]', prog=0.7)
    cam.cut(cx=-75, cy=24, z=7.5)
    yield 4
    D.post.pop('hud')
    yield 30
D.run(main()); D.save('test/t_misc.pk')
