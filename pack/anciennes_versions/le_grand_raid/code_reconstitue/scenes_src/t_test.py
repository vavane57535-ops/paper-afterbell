# kit test: dialogue framing + a few exact-contact strikes with scaled characters
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
ev = mk('Evan', 200, 'R', z=2); mx = mk('Metallix', 280, 'L', z=1); dk = mk('Darky', 120, 'R', z=1)
script("""
Evan: c'est tout ce que t'as, la boîte de conserve ? {pose=wag_finger; to=Metallix; shot=two}
Metallix: non. {shot=xcu}
Darky: VAS-Y EVAN, DÉFONCE-LE ! {pose=angry/point; to=Evan}
""")
f = T[0]
for k, anim in enumerate(('kick', 'back_kick', 'flip_kick')):
    fc = f + 14
    strike(ev, fc, anim, contact_idx(ev, anim))
    pt = touch(ev, fc, None, mx, ov=2, mover='att', label='Evan ' + anim, body_ok=80)
    hit_fx(fc, pt, 'm', ev, mx); mx.pose(fc, 'hurt_air'); knock_slide(mx, fc + 4, 10, 8)
    shot(f, fc + 12, who=['Evan', 'Metallix'], zmin=2.6, zmax=3.0)
    f = fc + 12
    mx.pose(f, 'idle')
T[0] = f
hold_shot(30, ['Evan', 'Metallix'], 'two')
save('t_test', T[0], bg='#6a7a8a')
print([(h['label'], h['body'], h['n']) for h in HITS])
