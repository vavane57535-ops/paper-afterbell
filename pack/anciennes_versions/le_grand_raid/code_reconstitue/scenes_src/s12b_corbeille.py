# S12b — meanwhile, in the recycle bin: Ink, alone, then Darky falls in.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
set3d('corbeille', cx=240)
amb('amb_night_wind_loop', 0, 99999, db=-24); amb('amb_low_drone_loop', 0, 99999, db=-30)
music('sad_emotional_piano_loop', 0, 2200, db=-20, fade_in=30, fade_out=50)
ink = mk('Ink', 300, 'R', z=1, anim='back'); ink.afx('tint', 0, 99999, color='#9aa8c8', amount=0.35)
dk = mk('Darky', 240, 'R', z=2, anim='fall', y=-40); dk.hide(0)
overlay(20, 100, hdp('cap_corbeille'), x=0.5, y=0.12, w=0.36, fadeIn=10, fadeOut=12)
fx('fade', 0, 20, mode='in', color='#ffffff')
shot(0, 120, center=(270, 150), zoom=(1.2, 1.6), yaw=(-30, -10), height=(140, 50), dist=(600, 420), ease='linear')
T[0] = 120
script(L.CORB_A, default_to=None)
f = T[0]
dk.show(f); dk.afx('tint', f, 99999, color='#9aa8c8', amount=0.35); dk.move(f, f + 26, 240, G, e='in')
sfx('comedy_slide_whistle_down', f, -8); sfx('land', f + 26, 0); shake(f + 26, 10, 4); dust(f + 26, 240, 0, size=12, color='#c8ccd8')
dk.pose(f + 26, 'down')
ink.once(f + 30, 'turn'); ink.face(f + 30 + ink.anim_len('turn'), 'L'); ink.pose(f + 30 + ink.anim_len('turn'), 'idle')
shot(f, f + 50, center=(250, 160), zoom=(1.8, 2.4), yaw=(0, 10), height=30, dist=380, ease='linear')
T[0] = f + 50
CB = L.CORB_B.strip().splitlines()
script(CB[0], default_to=None)
dk.once(T[0], 'getup'); dk.pose(T[0] + dk.anim_len('getup'), 'idle'); dk.face(T[0], 'R')
T[0] += dk.anim_len('getup')
script('\n'.join(CB[1:]), default_to=None)
f = T[0]
dk.pose(f, 'sit' if dk.has('sit') else 'idle')
hold_shot(80, ['Darky', 'Ink'], 'two', yaw=-15, height=14, dist=360)
fx('fade', T[0] - 24, 24, mode='out', color='#000000')
save('s12b_corbeille', T[0], bg='#b4bccc')
