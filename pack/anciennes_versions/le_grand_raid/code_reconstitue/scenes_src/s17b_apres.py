# S17b — after the battle: the courtyard is back to normal. The channels come back, Sasaki and Evan finally talk
# ("on en parle après" from the walk), Darky's "hour" in the recycle bin, Erzo's four seconds.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
set3d('cour', cx=240)
amb('amb_night_crickets_loop', 0, 99999, db=-26); amb('amb_night_wind_loop', 0, 99999, db=-32)
GROUP = ['Darky', 'Ink', 'Sasaki', 'Evan', 'Hanane', 'Luna', 'Ashura', 'Erzo']
POS = {'Darky': (110, 'R'), 'Ink': (152, 'R'), 'Sasaki': (196, 'R'), 'Evan': (240, 'R'),
       'Hanane': (288, 'L'), 'Luna': (328, 'L'), 'Ashura': (370, 'L'), 'Erzo': (412, 'L')}
A = {n: mk(n, x, d, z=1 + k % 3) for k, (n, (x, d)) in enumerate(POS.items())}
for a in A.values(): a.pose(0, 'idle')
A['Ink'].pose(0, 'idle'); A['Ashura'].pose(0, 'cross_arms')
fx('fade', 0, 40, mode='in', color='#ffffff')
music('outro_juhani_junkala_ending', 0, 4000, db=-21, fade_in=60, fade_out=60)
shot(0, 150, center=(250, 150), zoom=(1.1, 1.5), yaw=(-40, -15), height=(150, 50), dist=(640, 440), ease='smooth')
T[0] = 150
script(L.S17B_A, group=GROUP)
f = T[0]
for k, ch in enumerate(('regles', 'annonces', 'memes')):
    toast(f + 10 + k * 24, f'chan_back_{ch}', 150, slot=k)
script(L.S17B_B, group=GROUP)
hold_shot(20, ['Sasaki', 'Evan'], 'two', yaw=10, height=8, dist=320)
script(L.S17B_C, group=GROUP)
script(L.S17B_D, group=GROUP)
# they go home together; the camera rises over the restored courtyard
f = T[0]
for k, n in enumerate(['Evan', 'Hanane', 'Luna', 'Ashura', 'Erzo', 'Sasaki', 'Ink']):
    a = A[n]; a.face(f + k * 3, 'L'); a.play(f + k * 3, 'walk' if a.has('walk') else 'idle', speed=0.75)
    if a.has('walk'): a.move(f + k * 3, f + 220, a.pos(f)[0] - 220, e='linear')
ash = A['Ashura']
ash.once(f + 30, 'teleport_out'); sfx('teleport', f + 30, -14); ash.hide(f + 30 + ash.anim_len('teleport_out'))
dk = A['Darky']; dk.face(f, 'L'); dk.play(f, 'walk', speed=0.75); dk.move(f, f + 220, dk.pos(f)[0] - 220, e='linear')
shot(f, f + 200, center=(170, (150, 110)), zoom=(1.4, 1.0), yaw=(-10, -40), height=(40, 220), dist=(460, 760), ease='smooth')
fx('fade', f + 160, 40, mode='out', color='#ffffff')
save('s17b_apres', f + 200)
