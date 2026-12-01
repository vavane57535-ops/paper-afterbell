# S19 — after the credits: the recycle bin. Metallix meets Raven.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
set3d('corbeille', cx=240)
amb('amb_night_wind_loop', 0, 99999, db=-24)
mx = mk('Metallix', 300, 'L', z=2, anim='knocked_down'); mx.afx('tint', 0, 99999, color='#9aa8c8', amount=0.35)
rv = mk('Raven', 196, 'R', z=2, scale=SCALE['Raven'] * 1.0); rv.afx('tint', 0, 99999, color='#9aa8c8', amount=0.35)
fx('fade', 0, 30, mode='in', color='#000000')
shot(0, 90, center=(250, 150), zoom=(1.4, 1.8), yaw=(-20, -5), height=(60, 30), dist=(480, 400), ease='linear')
mx.once(60, 'getup' if mx.has('getup') else 'idle'); mx.pose(80, 'idle')
T[0] = 96
script(L.STINGER, default_to=None)
music('comedy_fluffing_a_duck', T[0] - 60, T[0] + 90, db=-16, fade_in=4, fade_out=40)
fx('fade', T[0] + 30, 30, mode='out', color='#000000')
save('s19_stinger', T[0] + 60)
