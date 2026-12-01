import sys; sys.path.insert(0, 'engine')
from director import Director
D = Director(110)
E = D.actor('evan', 'evan', -140, 0, 1)
K = D.actor('erzo', 'erzo', 60, 0, -1)
def main():
    cam = D.cam
    cam.follow(E, K, snap=True)
    E.play('idle'); K.play('guard')
    yield 12
    E.play('run_fast_2')
    yield from D.move(E, x=38, dur=7, e='in')
    E.play('kick', fps=30)
    yield 4
    D.fx('smear', 5, x=E.x, y=E.y + 16, r=20, w=8, a0=-50, a1=80, scheme='blue', face=E.face)
    D.fx('hit', 7, x=K.x - 6, y=22, r=14, scheme='fire')
    D.fx('sparks', 12, x=K.x - 6, y=22, n=16, speed=6)
    K.pose('hurt', 1); K.flash(2); K.jit = 3
    cam.punch(0.16); cam.shake(16, 9)
    yield from D.hitstop(4)
    K.play('hurt_air', fps=18, air=True, loop='loop')
    def kb():
        yield from D.fly(K, 9, 6.5, g=0.6, spin=-22)
        D.fx('puff', 14, x=K.x, y=0, k='dust_m'); D.fx('ring', 10, layer='under', x=K.x, y=0, r0=6, r1=50)
        cam.shake(10, 8)
        K.rot = 0; K.air = False; K.play('getup', fps=10)
    D.go(kb())
    yield 6
    E.play('idle')
    yield 60
D.run(main()); D.save('test/t_micro.pk')
print('frames', len(D.frames))
