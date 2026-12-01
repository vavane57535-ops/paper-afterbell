# S00 — cold open: Metallix in his data space deletes servers one after another, then locks onto "FPE RP".
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
set3d('void', cx=240)
mx = mk('Metallix', 240, 'R', z=2, anim='back')
bust = mk('MxBust', 1600, 'L', z=2, char='Metallix', anim='portrait_bust')      # close-up insert, far away in the void
full = mk('MxFull', 2400, 'L', z=2, char='Metallix', anim='portrait_full')
music('tension_ominous_technology', 0, 2200, db=-17, fade_in=6, fade_out=50)
amb('amb_digital_drone_loop', 0, 99999, db=-22)
static(0, 14, ramp=0); sfx('tv_static_burst_zap', 0, -8)
# the void, from high above, Metallix tiny in the middle, his back to us
shot(0, 210, who=['Metallix'], zoom=(1.1, 1.6), yaw=(-70, -25), height=(150, 60), dist=(700, 420), smooth=2, ease='linear')
sfx('keyboard_typing_hacker', 30, -14, dur=420, fade_out=20)
T[0] = 210
# servers deleted one after the other
mx.pose(210, 'scan')
for k in range(4):
    f = 210 + k * 78
    hud(f, f'hud_srv{k}', 70, x=0.5, y=0.42, w=0.44, sound='error_beep')
    sfx('explosion_distant', f + 50, -10); glitch(f + 50, 8, 0.55); shake(f + 50, 8, 2)
    shot(f, f + 78, who=['Metallix'], zoom=(2.0 + 0.25 * k, 2.15 + 0.25 * k), yaw=(-20 + 14 * k, -14 + 14 * k), height=(30, 26), dist=360, ease='linear')
T[0] = 210 + 4 * 78
mx.pose(T[0], 'idle')
f = T[0]
shot(f, f + 60, who=['Metallix'], zoom=3.2, yaw=(30, 18), height=8, dist=300)
T[0] = f + 60
# close-ups for the monologue
def bust_shot(n):
    f = T[0]; shot(f, f + n, center=(1600, 186), zoom=(4.0, 4.3), yaw=0, height=20, dist=330, ease='linear')
for i, blk in enumerate(L.S00_A.strip().splitlines()):
    if i == 0:      # first line on the big portrait insert
        f = T[0]
        txt = blk.split(':', 1)[1].split('{')[0].strip()
        d = line_dur(txt, 10)
        shot(f, f + d, center=(1600, 186), zoom=(3.8, 4.2), yaw=0, height=20, dist=330, ease='linear')
        blip('Metallix', f); sub('Metallix', txt, f, f + d); T[0] = f + d + 8
    else:
        script(blk, default_to=None)
f = T[0]
hud(f, 'hud_target', 150, x=0.5, y=0.44, w=0.46, sound='scan_beep')
overlay(f + 10, 140, hdp('hud_reticle'), x=0.5, y=0.45, w=0.22, fadeIn=6, fadeOut=8)
sfx('scan_radar_beeps', f, -10)
shot(f, f + 150, who=['Metallix'], zoom=(2.4, 3.0), yaw=(-30, -10), height=(40, 20), dist=360, ease='linear')
T[0] = f + 150
for blk in L.S00_B.strip().splitlines():
    if 'evan.' in blk:
        f = T[0]
        shot(f, f + 70, center=(2400, 150), zoom=(3.2, 3.6), yaw=0, height=40, dist=340, ease='linear')
        blip('Metallix', f); sub('Metallix', 'evan.', f, f + 60); T[0] = f + 70
        continue
    script(blk, default_to=None)
# he leaves for the server: dissolves in red glitches
f = T[0]
mx.pose(f, 'fist_up' if mx.has('fist_up') else 'scan')
shot(f, f + 70, who=['Metallix'], zoom=(2.6, 3.4), yaw=(10, 40), height=(10, 4), dist=300, ease='linear')
sfx('charge_up', f + 6, -6)
mx.afx('aura', f + 6, 40, color='#ff2a4d', size=2)
mx.afx('glitch', f + 40, 26, intensity=1.0, dissolve=True); mx.hide(f + 66)
sfx('teleport', f + 40, -2); glitch(f + 44, 16, 0.9); flash(f + 60, 4, '#ff2a4d', 0.8)
static(f + 66, 10, ramp=0); sfx('tv_static_burst_zap', f + 66, -6)
END = f + 76
save('s00_open', END, bg='#000000')
