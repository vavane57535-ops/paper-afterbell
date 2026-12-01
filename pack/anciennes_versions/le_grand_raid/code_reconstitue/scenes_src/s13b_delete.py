# S13b — on the roof, Metallix (now owner) deletes the channels one by one; only #général is left.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
set3d('toit', cx=240)
amb('amb_wind_strong_loop', 0, 99999, db=-26)
music('tension_cephalopod', 0, 1200, db=-19, fade_in=20, fade_out=40)
mx = mk('Metallix', 240, 'R', z=2, anim='idle')
fx('fade', 0, 20, mode='in', color='#000000')
shot(0, 100, center=(240, 120), zoom=(1.0, 1.3), yaw=(160, 200), height=(160, 80), dist=(700, 520), ease='linear')
mx.pose(64, 'scan'); sfx('scan_beep', 70, -10)
PANEL = dict(x=0.79, y=0.40, w=0.30)
overlay(80, 40, hdp('del_0'), pop=True, fadeIn=6, fadeOut=0, **PANEL)
T[0] = 100
ANG = [dict(yaw=-25, height=4, dist=300, zoom=2.6),
       dict(yaw=160, height=30, dist=340, zoom=2.0),
       dict(yaw=35, height=110, dist=420, zoom=1.6)]
panel_f = 120
DL = L.DELETE.strip().splitlines()
for k, ln in enumerate(DL[:3]):
    f = T[0]
    txt = ln.split(':', 1)[1].split('{')[0].strip()
    d = line_dur(txt, 6)
    blip('Metallix', f); sub('Metallix', txt, f, f + d)
    a = ANG[k]
    shot(f, f + d + 16, who=['Metallix'], zoom=a['zoom'], yaw=a['yaw'], height=a['height'], dist=a['dist'])
    fd = f + 34                                       # the channel goes
    overlay(panel_f, fd - panel_f, hdp(f'del_{k}'), fadeIn=0, fadeOut=0, **PANEL)
    panel_f = fd
    glitch(fd, 8, 0.6); sfx('glitch', fd, -8); sfx('explosion_distant', fd + 2, -12); shake(fd + 2, 10, 2)
    flash(fd, 3, '#ff2a4d', 0.35)
    T[0] = f + d + 16
f = T[0]
overlay(panel_f, f + 40 - panel_f, hdp('del_3'), fadeIn=0, fadeOut=10, **PANEL)
mx.pose(f, 'idle')
txt = DL[3].split(':', 1)[1].split('{')[0].strip()
d = line_dur(txt, 10)
blip('Metallix', f); sub('Metallix', txt, f, f + d)
shot(f, f + d, who=['Metallix'], zoom=(3.1, 3.5), yaw=-10, height=6, dist=280, ease='linear')
f += d + 6
shot(f, f + 70, who=['Metallix'], zoom=(2.0, 1.5), yaw=(-20, -45), height=(10, 70), dist=(300, 440), ease='linear')
fx('fade', f + 50, 20, mode='out', color='#000000')
save('s13b_delete', f + 70)
