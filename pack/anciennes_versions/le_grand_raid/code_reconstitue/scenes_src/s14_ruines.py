# S14 — the red courtyard: no more roles. Despair, Hanane's speech, Sasaki's idea, the hidden powers wake up.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
from fight import *
set3d('cour_red', cx=240)
amb('alarm_storm_siren_amb', 0, 99999, db=-26); amb('amb_wind_strong_loop', 0, 99999, db=-28)
GROUP = ['Evan', 'Luna', 'Ashura', 'Erzo', 'Hanane', 'Sasaki']
ev = mk('Evan', 238, 'R', z=3, anim='down_sit'); lu = mk('Luna', 140, 'R', z=2); ash = mk('Ashura', 294, 'L', z=2)
ez = mk('Erzo', 340, 'L', z=3); hn = mk('Hanane', 88, 'R', z=1); ss = mk('Sasaki', 388, 'L', z=4)
lu.pose(0, 'look_down'); ash.pose(0, 'look_down'); ez.pose(0, 'head_bowed' if ez.has('head_bowed') else 'idle'); hn.pose(0, 'idle'); ss.pose(0, 'sad_kneel')
music('sad_bittersweet', 0, 2600, db=-19, fade_in=40, fade_out=60)
fx('fade', 0, 24, mode='in', color='#000000')
shot(0, 150, center=(250, 150), zoom=(1.2, 1.6), yaw=(-30, -10), height=(90, 40), dist=(560, 420), ease='linear')
T[0] = 150
script(L.S14_A, group=GROUP)
for n in ('Luna', 'Ashura', 'Erzo', 'Sasaki'): ACTORS[n].face(T[0], 'L' if ACTORS[n].pos(T[0])[0] > 238 else 'R')
hn.move(T[0], T[0] + 30, 192, e='out'); hn.play(T[0], 'walk'); hn.pose(T[0] + 30, 'idle'); hn.face(T[0] + 30, 'R')
hold_shot(30, ['Hanane', 'Evan'], 'two', yaw=-10, height=10, dist=320)
script(L.S14_HANANE, group=GROUP)
f = T[0]
for a in GROUP: ACTORS[a].pose(f, 'idle') if a not in ('Evan',) else None
ev.once(f, 'getup' if ev.has('getup') else 'idle'); ev.pose(f + 20, 'idle')
hold_shot(40, GROUP, 'group', yaw=10, height=20, dist=380)
music('battle_five_armies', T[0] + 400, T[0] + 3200, db=-20, fade_in=120, fade_out=60)
script(L.S14_B, group=GROUP)
script(L.S14_C, group=GROUP)
# the hidden powers
f = T[0]
ez.face(f, 'L'); hn.face(f, 'R')

ez.pose(f, 'charge' if ez.has('charge') else 'guard'); hn.pose(f, 'eyes_closed' if hn.has('eyes_closed') else 'idle')
sfx('rumble', f, -6, dur=150, fade_out=20); shake(f, 150, 2)
for k in range(0, 150, 8):
    dust(f + k, (340 if k % 16 < 8 else 192) + (k * 37) % 30 - 15, 0, size=8, count=3, color='#7a3a3a')
    fx('sparks', f + k + 4, 10, 192 + (k * 53) % 40 - 20, G - 40 - (k % 20), size=10, count=4, color='#fff27a', gravity=-0.3)
ez.afx('aura', f + 40, 400, color='#ff6a1a', size=2); hn.afx('aura', f + 70, 380, color='#fff27a', size=2)
sfx('charge_up', f + 30, -4); sfx('elec_arc_sustained', f + 70, -10, dur=200, fade_out=20)
shot(f, f + 60, who=['Erzo'], zoom=(2.8, 3.4), yaw=(-40, -25), height=4, dist=300, ease='linear')
shot(f + 60, f + 110, who=['Hanane'], zoom=(2.8, 3.4), yaw=(30, 15), height=4, dist=300, ease='linear')
hn.once(f + 110, 'use_emeralds'); flash(f + 124, 6, '#ffffff', 0.9); sfx('power_up_boost', f + 120, -2)
ez.once(f + 112, 'fire_fist' if ez.has('fire_fist') else 'charge'); fx('explosion', f + 120, 20, 352, G - 30, size=30, palette='feu')
shot(f + 110, f + 160, who=['Erzo', 'Hanane'], zmin=2.0, zmax=2.4, yaw=(-60, 0), height=(2, 20), dist=320, ease='linear')
T[0] = f + 160
hn.pose(T[0], 'idle'); ez.pose(T[0], 'guard')
for a in (lu, ash, ev, ss): a.pose(T[0] - 20, pick(a, 'surprised/shocked') or 'idle')
script(L.S14_D, group=GROUP)
f = T[0]
ss.face(f, 'R'); ss.once(f, 'fly_start'); ss.play(f + ss.anim_len('fly_start'), 'fly')
ss.move(f + 6, f + 60, 470, 40, e='in'); sfx('rocket_engine_loop', f, -12, dur=60, fade_out=20)
shot(f, f + 60, who=['Sasaki'], zoom=2.2, yaw=(20, 40), height=(6, 60), dist=320, ease='linear')
T[0] = f + 60
hold_shot(70, ['Erzo', 'Hanane', 'Evan'], 'group', yaw=-20, height=10, dist=380)
fx('fade', T[0] - 20, 20, mode='out', color='#000000')
save('s14_ruines', T[0])
