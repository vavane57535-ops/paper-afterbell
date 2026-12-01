# S07b — Metallix back in his data space with the founder's power: his story (an old welcome bot), and where they hide.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
set3d('void', cx=240)
mx = mk('Metallix', 240, 'R', z=2, anim='idle')
bust = mk('MxBust', 1600, 'L', z=2, char='Metallix', anim='portrait_bust')
music('tension_dark_techno_city', 0, 2300, db=-19, fade_in=20, fade_out=50)
amb('amb_digital_drone_loop', 0, 99999, db=-24)
static(0, 10, ramp=0)
shot(0, 90, who=['Metallix'], zoom=(1.6, 2.2), yaw=(40, 15), height=(60, 20), dist=(520, 380), ease='linear')
mx.pose(30, 'scan'); hud(40, 'copy_3', 80, x=0.5, y=0.24, w=0.36)
T[0] = 90
LA = L.LAIR_A.strip().splitlines()
script('\n'.join(LA[:3]), default_to=None)
# his story, on the big portrait
for k, blk in enumerate(LA[3:8]):
    f = T[0]
    txt = blk.split(':', 1)[1].split('{')[0].strip(); d = line_dur(txt, 8)
    blip('Metallix', f); sub('Metallix', txt, f, f + d)
    shot(f, f + d, center=(1600, 186), zoom=(3.6 + 0.1 * k, 3.8 + 0.1 * k), yaw=0, height=20, dist=330, ease='linear')
    if k == 1: overlay(f + 10, d + 40, hdp('bot_welcome'), x=0.5, y=0.12, w=0.5, pop=True)
    if k == 4: overlay(f, d + 30, hdp('kick_metallix_old'), x=0.5, y=0.12, w=0.46, pop=True, fadeIn=6, fadeOut=10); sfx('notif_pop', f, -6)
    T[0] = f + d + 10
f = T[0]
LA2 = LA[8:]
shot(f, f + 40, center=(1600, 186), zoom=(4.6, 4.8), yaw=0, height=20, dist=330, ease='linear')
T[0] = f + 40
script('\n'.join(LA2[:1]), default_to=None)
f = T[0]
mx.pose(f, 'scan'); hud(f + 10, 'hud_search', 100, x=0.5, y=0.3, w=0.4)
sfx('scan_sonar', f + 10, -8)
shot(f, f + 110, who=['Metallix'], zoom=(2.2, 3.0), yaw=(-30, -5), height=(20, 8), dist=340, ease='linear')
T[0] = f + 110
script('\n'.join(LA2[1:]), default_to=None)
f = T[0]
mx.afx('glitch', f, 24, intensity=1.0, dissolve=True); mx.hide(f + 24); sfx('teleport', f, -4); glitch(f + 4, 12, 0.8)
static(f + 26, 10, ramp=0)
save('s07b_lair', f + 36, bg='#000000')
