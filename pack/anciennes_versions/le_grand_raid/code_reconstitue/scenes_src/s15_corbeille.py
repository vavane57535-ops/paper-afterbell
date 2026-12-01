# S15 — the recycle bin: Sasaki finds Darky and Ink, and for once he presses the button on purpose.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
set3d('corbeille', cx=240)
amb('amb_night_wind_loop', 0, 99999, db=-24); amb('amb_low_drone_loop', 0, 99999, db=-30)
music('chill_pamgaea', 0, 2400, db=-22, fade_in=40, fade_out=60)
ss = mk('Sasaki', 160, 'R', z=3, anim='fly', y=60)
dk = mk('Darky', 300, 'L', z=2, anim='sit'); ink = mk('Ink', 378, 'R', z=1, anim='back')
for a in (dk, ink): a.afx('tint', 0, 99999, color='#9aa8c8', amount=0.35)
overlay(20, 100, hdp('cap_corbeille'), x=0.5, y=0.12, w=0.36, fadeIn=10, fadeOut=12)
fx('fade', 0, 20, mode='in', color='#ffffff')
shot(0, 110, center=(240, 140), zoom=(1.1, 1.4), yaw=(-40, -15), height=(160, 60), dist=(640, 440), ease='linear')
ss.move(10, 80, 196, G, e='out'); ss.once(80, 'land'); ss.pose(92, 'idle')
T[0] = 110
lines = L.S15_A.strip().splitlines()
script('\n'.join(lines[:2]), default_to=None)
# Darky answers from his corner
script(lines[2], default_to='Sasaki')
dk.face(T[0], 'L')
script('\n'.join(lines[3:7]), default_to=None)
# Ink, of course, has his back turned
f = T[0]
hold_shot(30, ['Ink'], 'close', yaw=-20, height=10, dist=320)
ink.once(T[0], 'turn'); ink.face(T[0] + ink.anim_len('turn'), 'L'); ink.pose(T[0] + ink.anim_len('turn'), 'idle')
hold_shot(24, ['Ink'], 'close', yaw=-20, height=10, dist=320)
script('\n'.join(lines[7:]), default_to=None)
# the button
f = T[0]
overlay(f, 70, '/home/claude/work/film30/bg/props/appuyer_ici_closeup.png', x=0.5, y=0.5, w=0.36, pop=True, fadeIn=6, fadeOut=0)
sfx('switch_click', f + 50, -2); shake(f + 50, 8, 2)
ss.face(f, 'R'); ss.once(f + 40, 'point' if ss.has('point') else 'idle')
hold_shot(70, ['Sasaki'], 'close', yaw=0, height=10, dist=320)
f = T[0]
flash(f, 18, '#ffffff', 1.0); sfx('warp_in', f, -2); sfx('ui_confirm', f + 4, -6)
for a in (dk, ink, ss):
    a.afx('glitch', f + 4, 26, intensity=0.8, dissolve=True); a.hide(f + 30)
toast(f + 10, 'restore_ink', 110, slot=0); toast(f + 18, 'restore_darky', 110, slot=1)
hold_shot(60, ['Sasaki', 'Darky', 'Ink'], 'group', yaw=10, height=20, dist=380)
fx('fade', T[0] - 20, 20, mode='out', color='#ffffff')
save('s15_corbeille', T[0], bg='#b4bccc')
