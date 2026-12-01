# S07 — Ink holds Metallix, the escape through the corridor, Ink is banned.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
GROUP = ['Hanane', 'Sasaki', 'Darky', 'Evan', 'Erzo', 'Ashura', 'Luna']
R1 = 0
# ---------------- part 1: #général (red) ----------------
lays = len(sc['layers'])
set2d('general', variant='red_alert')
tv = tv_actor('tv_red')
A = {}
for n in GROUP + ['Ink', 'Metallix']:
    x, y, fc = last_state('s05_metallix', n)
    A[n] = mk(n, x, fc, z={'Metallix': 5, 'Ink': 1}.get(n, 2), y=y)
hn, ss, dk, ev, ez, ash, lu, ink, mx = (A[n] for n in ('Hanane', 'Sasaki', 'Darky', 'Evan', 'Erzo', 'Ashura', 'Luna', 'Ink', 'Metallix'))
ev.pose(0, 'down'); ez.pose(0, 'down'); lu.pose(0, 'down'); ash.pose(0, 'down')
for a in (hn, ss, dk): a.pose(0, pick(a, 'shocked/scared') or 'idle')
# Metallix comes for Evan: Hanane, Sasaki and Darky back off behind him
for a, x, d in ((hn, 572, 4), (ss, 614, 8), (dk, 656, 12)):
    a.face(d, 'R'); a.play(d, 'run'); a.move(d, d + 18, x, e='out'); a.face(d + 18, 'L'); a.pose(d + 18, pick(a, 'shocked/scared') or 'idle')
mx.pose(0, 'idle')
amb('alarm_siren_loop', 0, 99999, db=-28); amb('amb_digital_hum_loop', 0, 99999, db=-28)
music('tension_cybermatic_pulse_loop', 0, 1500, db=-20, fade_in=20, fade_out=40)
# Metallix walks toward Evan to finish him
mx.face(0, 'R'); mx.play(0, 'walk'); mx.move(0, 46, 474, e='linear'); mx.pose(46, 'claw_flex' if mx.has('claw_flex') else 'idle')
sfx('footstep_metal_robot', 6, -8); sfx('footstep_metal_robot', 22, -8); sfx('footstep_metal_robot', 38, -8)
shot(0, 46, who=['Metallix', 'Evan'], zmin=2.0, zmax=2.4)
# Ink: psychokinesis
f = 46
ink.face(f, 'L'); ink.once(f, 'psy_charge'); sfx('psychic_charge' if False else 'charge_up', f, -6)
shot(f, f + 30, who=['Ink'], zoom=3.0)
f += 30
ink.pose(f, 'psy_push_hold'); ink.afx('aura', f, 900, color='#7ff3ff', size=2)
sfx('psychic_force_field', f, -4); sfx('psychic_hum_loop', f, -14, dur=820, fade_out=20, loop=True)
mx.pose(f, 'hover'); mx.move(f, f + 20, 474, 196, e='out'); mx.afx('aura', f, 800, color='#7ff3ff', size=1)
for k in range(0, 780, 10): mx.afx('shake', f + k, 8, intensity=1)
flash(f, 3, '#7ff3ff', 0.5)
shot(f, f + 40, who=['Metallix', 'Ink'], zmin=1.6, zmax=2.0)
T[0] = f + 40
ev.once(T[0], 'getup'); ev.pose(T[0] + ev.anim_len('getup'), 'idle'); ev.face(T[0], 'R')
script(L.S07_A, group=GROUP)
# the escape: everyone runs to the exit (right), Hanane pulls Evan last
f = T[0]
ex = 935
for k, a in enumerate((hn, ss, dk, ez, lu, ash)):
    g = f + 4 * k
    if a in (ez, lu, ash): a.once(g, 'getup' if a.has('getup') else 'idle'); g += 10
    a.face(g, 'R'); a.play(g, 'run'); a.move(g, g + 50 + 6 * k, ex, e='linear'); a.hide(g + 50 + 6 * k)
ev.face(f + 30, 'R'); ev.play(f + 30, 'run'); ev.move(f + 30, f + 80, ex, e='linear'); ev.hide(f + 80)
sfx('door_slam', f + 82, -4)
shot(f, f + 84, center=((640, 800), 176), zoom=1.7, ease='linear')
T[0] = f + 84
S1 = T[0]
# ---------------- part 2: the corridor (red), they run ----------------
for l in sc['layers'][lays:]: l['to'] = S1 - 1
set2d('couloir', frm=S1, variant='red_alert')
tv.hide(S1)
C = {}
DOOR = 2020
order = ('Hanane', 'Sasaki', 'Darky', 'Erzo', 'Luna', 'Ashura', 'Evan')
stop = {'Hanane': DOOR, 'Sasaki': 2072, 'Darky': DOOR, 'Erzo': 1972, 'Luna': 1932, 'Ashura': 1892, 'Evan': 1840}
for k, n in enumerate(order):
    a = A[n]
    a.show(S1); a.face(S1, 'R'); a.xy(S1, 1450 - k * 46, G); a.play(S1, 'run')
    a.move(S1, S1 + 110 + k * 4, stop[n], e='out'); a.pose(S1 + 110 + k * 4, 'idle')
mx.hide(S1); ink.hide(S1)
hn.hide(S1 + 112)
sfx('run_steps', S1, -10)
shot(S1, S1 + 120, who=['Hanane', 'Darky', 'Evan'], zmin=1.4, zmax=1.7, smooth=6, omega=6)
T[0] = S1 + 120
ev.face(T[0], 'L')
dk.pose(T[0], 'shocked')
DL = L.S07_DOOR.strip().splitlines()
# Hanane calls from inside: her voice, the camera on the door
f = T[0]
blip('Hanane', f); txt = DL[0].split(':', 1)[1].split('{')[0].strip(); d = line_dur(txt)
sub('Hanane', txt, f, f + d); shot(f, f + d, center=(DOOR, 176), zoom=2.6)
T[0] = f + d + 8
script('\n'.join(DL[1:6]), group=['Darky', 'Erzo', 'Sasaki', 'Luna', 'Ashura'])
script(DL[6], group=['Darky', 'Erzo', 'Luna', 'Ashura', 'Sasaki'])
f = T[0]
for a, x in ((ez, DOOR - 30), (lu, DOOR - 64), (ash, DOOR - 98)):
    a.face(f, 'R'); a.move(f, f + 10, x, e='out'); a.pose(f + 10, 'push' if a.has('push') else 'guard')
ss.face(f, 'L'); ss.pose(f + 6, 'push' if ss.has('push') else 'idle')
dk.stretch(f + 12, 1.18, 0.86, 'linear'); dk.stretch(f + 40, 1.24, 0.82, 'out')
sfx('punch_swoosh', f + 12, -10); sfx('comedy_twang_planted', f + 20, -8)
shot(f, f + 46, who=['Darky', 'Erzo', 'Luna', 'Sasaki'], zmin=2.0, zmax=2.4)
f += 46
dk.stretch(f, 1, 1, 'step'); dk.hide(f); sfx('comedy_boing_big', f, -4); shake(f, 8, 3)
for k, a in enumerate((ez, lu, ash, ss)):
    a.face(f + 4, 'R' if a.pos(f)[0] < DOOR else 'L'); a.play(f + 4 + k * 4, 'run'); a.move(f + 4 + k * 4, f + 16 + k * 4, DOOR, e='in'); a.hide(f + 16 + k * 4)
shot(f, f + 40, center=(DOOR - 40, 172), zoom=2.0)
f += 40
ev.face(f, 'L'); ev.pose(f, 'look_down' if ev.has('look_down') else 'idle')
shot(f, f + 40, who=['Evan'], zoom=3.0)
T[0] = f + 40
S2 = T[0]
# ---------------- part 3: back in #général: the founder role removed, Ink banned ----------------
for l in sc['layers']: l['to'] = l['to'] if l['to'] is not None else S2 - 1
for l in list(sc['layers']):
    if l['to'] is None or l['to'] >= S2: l['to'] = S2 - 1
set2d('general', frm=S2, to=None, variant='red_alert')
L2 = len(sc['layers'])
for n in GROUP: A[n].hide(S2)
ink.show(S2); mx.show(S2); tv.show(S2)
f = S2
mx.pose(f, 'hover')
shot(f, f + 50, who=['Metallix', 'Ink'], zmin=1.8, zmax=2.2)
mx.pose(f + 20, 'scan')
hud(f + 24, 'role_ink', 90, x=0.5, y=0.22, w=0.4)
sfx('power_down', f + 30, -4)
f += 50
ink.pose(f, 'hurt'); ink.fx = [e for e in ink.fx if e['type'] != 'aura' or e['f'] + e['dur'] < f]
ink.afx('aura', S2 if False else f - 50, 50, color='#7ff3ff', size=2)
mx.fx = [e for e in mx.fx if not (e['type'] in ('aura', 'shake') and e['f'] + e['dur'] > S2)]
mx.move(f, f + 10, 440, G, e='in'); mx.pose(f + 10, 'idle'); sfx('mech_stomp_heavy', f + 10, -4)
shot(f, f + 30, who=['Ink'], zoom=3.0)
T[0] = f + 30
script(L.S07_B.strip().splitlines()[0], default_to='Ink')
# he strikes
f = T[0]
mx.face(f, 'R'); mx.play(f, 'dash_claw' if mx.has('dash_claw') else 'dash'); afterimages(mx, f, 8, '#ff3040')
mx.move(f, f + 8, 780, e='in')
fc = f + 10
mx.hold_frame(fc, 'dash_claw' if mx.has('dash_claw') else 'dash', -1)
pt = touch(mx, fc, None, ink, ov=2, mover='att', label='Metallix claw on Ink', body_ok=90)
big_hit(fc, pt, mx, ink, 'h', mode='rouge', db=0)
ink.pose(fc, 'hurt'); knock_fly(ink, fc + 8, 40, 20, 14, land=False)
ink.rot(fc + 22, -82, 'step'); ink.y(fc + 22, G + 2); sfx('land', fc + 22, -2); dust(fc + 22, ink.pos(fc + 22)[0], 0, size=10)
shot(f, fc + 8, who=['Metallix', 'Ink'], zmin=2.2, zmax=2.6)
shot(fc + 8, fc + 40, center=(ink.pos(fc + 22)[0] + 20, 196), zoom=3.4)
T[0] = fc + 40
music('sad_heartbreaking', T[0], T[0] + 900, db=-18, fade_in=30, fade_out=40)
for blk in L.S07_B.strip().splitlines()[1:]:
    f = T[0]
    txt = blk.split(':', 1)[1].split('{')[0].strip()
    d = line_dur(txt, 14)
    blip('Ink', f, -4); sub('Ink', txt, f, f + d)
    shot(f, f + d, center=(ink.pos(f)[0] + 6, 200), zoom=(4.2, 4.6), ease='linear')
    T[0] = f + d + 10
f = T[0]
ink.afx('glitch', f, 46, intensity=0.9, dissolve=True); ink.hide(f + 46)
sfx('glitch_corruption_long', f, -6); toast(f + 20, 'ban_ink', 160)
shot(f, f + 70, center=(ink.pos(f)[0] + 6, 196), zoom=(3.6, 3.0), ease='linear')
T[0] = f + 70
S3 = T[0]
# ---------------- part 4: the corridor: Evan sees the notification ----------------
for l in sc['layers'][L2 - 4:]:
    if l['to'] is None or l['to'] >= S3: l['to'] = S3 - 1
set2d('couloir', frm=S3, variant='red_alert')
ink.hide(S3); mx.hide(S3); tv.hide(S3)
hn.show(S3); hn.xy(S3, DOOR, G); hn.face(S3, 'L'); hn.pose(S3, 'idle')
ev.show(S3); ev.xy(S3, 1840, G); ev.face(S3, 'L'); ev.pose(S3, 'idle')
toast(S3 + 16, 'ban_ink', 120)
ev.face(S3 + 30, 'L'); ev.pose(S3 + 30, pick(ev, 'shocked/surprised') or 'idle')
shot(S3, S3 + 40, who=['Evan', 'Hanane'], zmin=2.2, zmax=2.6)
T[0] = S3 + 40
script("""
Evan: ...INK !!! {pose=shout/shocked; shot=xcu; extra=6}
Hanane: evan ! viens ! {pose=point/idle; to=Evan; shot=two}
""", group=GROUP)
f = T[0]
hn.face(f, 'R'); hn.hide(f + 2)
ev.face(f + 6, 'R'); ev.play(f + 6, 'run'); ev.move(f + 6, f + 30, DOOR, e='linear'); ev.hide(f + 30)
sfx('door_slam', f + 32, -4)
shot(f, f + 50, center=(2000, 172), zoom=2.0)
fx('fade', f + 34, 16, mode='out', color='#000000')
END = f + 50
save('s07_escape', END)
