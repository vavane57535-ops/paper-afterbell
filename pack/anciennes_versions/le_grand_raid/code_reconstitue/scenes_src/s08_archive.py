# S08-S10 — the archived channel: grief, the flashback (how the server was born), the plan, Metallix finds them.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
GROUP = ['Hanane', 'Sasaki', 'Darky', 'Evan', 'Erzo', 'Ashura', 'Luna']
set2d('archive', to=None)
L0 = len(sc['layers'])
amb('amb_night_wind_loop', 0, 99999, db=-30)
POS = {'Hanane': 300, 'Sasaki': 352, 'Darky': 410, 'Evan': 474, 'Erzo': 536, 'Ashura': 594, 'Luna': 648}
A = {}
for k, n in enumerate(('Hanane', 'Sasaki', 'Darky', 'Erzo', 'Luna', 'Ashura', 'Evan')):
    a = mk(n, 30, 'R', z=2 + k % 3)
    g = 4 + k * 12
    a.hide(0); a.show(g); a.play(g, 'run' if k < 6 else 'walk'); a.move(g, g + 60, POS[n], e='out'); a.pose(g + 60, 'idle')
    A[n] = a
hn, ss, dk, ev, ez, ash, lu = (A[n] for n in GROUP)
fx('fade', 0, 18, mode='in', color='#000000')
sfx('door_slam', 2, -6)
overlay(20, 100, hdp('cap_archive'), x=0.5, y=0.12, w=0.42, fadeIn=10, fadeOut=12)
shot(0, 140, center=((200, 420), 170), zoom=1.5, ease='smooth')
T[0] = 140
for a in A.values(): a.face(140, 'L' if a.pos(140)[0] > 474 else 'R')
ev.face(140, 'R')
music('sad_lost_time', 140, 2100, db=-20, fade_in=40, fade_out=60)
# Evan hits the wall
f = T[0]
ev.face(f, 'R'); ev.once(f, 'raise_fist' if ev.has('raise_fist') else 'shout')
sfx('comedy_deep_boom_hit', f + 10, -6); shake(f + 10, 12, 4); dust(f + 10, 500, 0, size=8, y=150, color='#9a8f88')
script(L.S08_A, group=GROUP)
S8 = T[0]
# ---------------- S09 flashback ----------------
f0 = T[0]
static(f0, 8)
for l in sc['layers'][:L0]: l['to'] = f0 - 1
set2d('archive_new', frm=f0)
L1 = len(sc['layers'])
for a in A.values(): a.hide(f0)
FB0 = f0
music('flashback_frost_waltz', f0, f0 + 2000, db=-17, fade_in=20, fade_out=50)
overlay(f0 + 4, 100, hdp('cap_flashback'), x=0.5, y=0.45, w=0.40, fadeIn=12, fadeOut=12)
hn2 = mk('Hanane2', 470, 'R', z=2, char='Hanane', frm=f0)
toast(f0 + 30, 'flash_create', 120)
shot(f0, f0 + 120, center=((380, 470), 172), zoom=(1.7, 2.2), ease='linear')
T[0] = f0 + 120
FB = {'Evan': 'Evan2', 'Hanane': 'Hanane2', 'Ink': 'Ink2', 'Erzo': 'Erzo2'}
ALIAS.update({v: k for k, v in FB.items()})
script(remap(L.S09_A, FB), group=['Hanane2'])
f = T[0]
ev2 = mk('Evan2', 20, 'R', z=2, char='Evan', frm=f)
ev2.play(f, 'walk'); ev2.move(f, f + 60, 410, e='out'); ev2.pose(f + 60, 'idle')
toast(f + 4, 'join_evan', 110); sfx('notif_chime', f + 4, -8)
hn2.face(f + 30, 'L'); hn2.pose(f + 30, pick(hn2, 'surprised/gasp') or 'idle')
shot(f, f + 64, who=['Evan2', 'Hanane2'], zmin=2.0, zmax=2.4)
T[0] = f + 64
script(remap(L.S09_B, FB), group=['Evan2', 'Hanane2'])
f = T[0]
ink2 = mk('Ink2', 20, 'R', z=1, char='Ink', frm=f); ink2.play(f, 'walk'); ink2.move(f, f + 50, 330, e='out'); ink2.pose(f + 50, 'idle')
toast(f + 4, 'join_ink', 100)
shot(f, f + 56, who=['Ink2', 'Evan2', 'Hanane2'], zmin=1.6, zmax=2.0)
T[0] = f + 56
c_lines = remap(L.S09_C, FB).strip().splitlines()
script('\n'.join(c_lines[:3]), group=['Evan2', 'Hanane2', 'Ink2'])
f = T[0]
ez2 = mk('Erzo2', 20, 'R', z=3, char='Erzo', frm=f); ez2.play(f, 'run'); ez2.move(f, f + 30, 250, e='out'); ez2.pose(f + 30, 'idle')
toast(f + 2, 'join_erzo', 100)
shot(f, f + 34, who=['Erzo2'], zoom=2.6)
T[0] = f + 34
script(c_lines[3])
script(c_lines[4].replace('who=Evan,Hanane,Ink', 'who=Evan2,Hanane2,Ink2'), group=['Evan2', 'Hanane2', 'Ink2', 'Erzo2'])
sfx('comedy_record_scratch', T[0] - 20, -10)
# later: the transfer
f = T[0]
fx('fade', f, 14, mode='out', color='#000000'); fx('fade', f + 14, 14, mode='in', color='#000000')
for a in (ink2, ez2): a.hide(f + 14)
ev2.xy(f + 14, 420, G); hn2.xy(f + 14, 480, G); ev2.face(f + 14, 'R'); hn2.face(f + 14, 'L')
ev2.pose(f + 14, 'idle'); hn2.pose(f + 14, 'idle')
overlay(f + 16, 80, hdp('cap_lendemain'), x=0.5, y=0.14, w=0.30, fadeIn=8, fadeOut=8)
shot(f, f + 50, who=['Evan2', 'Hanane2'], zmin=2.2, zmax=2.6)
T[0] = f + 50
script(remap(L.S09_D, FB), group=['Evan2', 'Hanane2'], default_to=None)
f = T[0]
toast(f, 'own_hanane_evan', 140); sfx('ui_confirm', f, -6)
ev2.afx('aura', f + 4, 60, color='#ffd23f', size=1)
shot(f, f + 60, who=['Evan2', 'Hanane2'], zmin=2.4, zmax=2.8)
T[0] = f + 60
script(remap(L.S09_E, FB), default_to='Hanane2')
FB1 = T[0] + 10
T[0] = FB1
fx('filter', FB0, FB1 - FB0, mode='sepia', amount=0.85, grain=0.25, vignette=0.5, ramp=10)
for a in (hn2, ev2): a.to = FB1
# ---------------- S10 back to the present ----------------
f0 = T[0]
static(f0, 8)
for l in sc['layers'][L0:L1]: l['to'] = f0 - 1
set2d('archive', frm=f0)
for a in A.values(): a.show(f0)
music('comedy_sneaky_snitch', f0 + 400, f0 + 2400, db=-21, fade_in=40, fade_out=60)
shot(f0, f0 + 30, who=['Evan'], zoom=3.0)
T[0] = f0 + 30
script(L.S10_A, group=GROUP)
script(L.S10_B, group=GROUP)
# Darky's garage: the Egg Mobile
f = T[0]
dk.face(f, 'L'); dk.play(f, 'walk'); dk.move(f, f + 40, 30, e='linear'); dk.hide(f + 40)
sfx('door_slam', f + 42, -8)
shot(f, f + 50, who=['Darky'], zmin=2.0, zmax=2.4)
f += 70
sfx('mech_machine_loop', f, -10, dur=80, fade_out=20); sfx('hydraulic_release', f + 70, -6)
dk.show(f); dk.xy(f, 20, 170); dk.face(f, 'R'); dk.play(f, 'egg_mobile_fly'); dk.move(f, f + 50, 410, 176, e='out')
shot(f - 20, f + 60, center=((180, 380), 160), zoom=2.0, ease='linear')
for a in (ev, ez, lu, ash, hn, ss): a.pose(f + 30, pick(a, 'surprised/shocked') or 'idle')
T[0] = f + 60
script(L.S10_C, group=GROUP)
f = T[0]
ss.once(f - 30, 'punch_gloves'); sfx('comedy_boing', f - 26, -10)
script(L.S10_D, group=GROUP)
# ---- ten minutes of training
script(L.MONTAGE, group=GROUP)
f = T[0]
music('battle_juhani_junkala_level_1', f - 10, f + 3000, db=-21, fade_in=6, fade_out=20)     # the training montage
ss.face(f, 'R'); ez.face(f, 'L')
ez.xy(f, ss.pos(f)[0] + 62, G)
fc = f + 14
strike(ss, fc, 'punch_gloves', contact_idx(ss, 'punch_gloves'))
pt = touch(ss, fc, None, ez, ov=2, mover='att', label='Sasaki gloves on Erzo', body_ok=120)
hit_fx(fc, pt, 'm', ss, ez, sound='comedy_bonk'); ez.pose(fc, 'hurt'); knock_slide(ez, fc + 4, 18, 8)
shot(f, fc + 20, who=['Sasaki', 'Erzo'], zmin=2.6, zmax=3.0)
T[0] = fc + 20
script(L.MONTAGE_B, group=GROUP)
f = T[0]
dk.face(f, 'R'); dk.play(f, 'egg_mobile_fly'); dk.move(f, f + 20, 470, 150, e='in'); sfx('rocket_flyby', f, -8)
dk.move(f + 20, f + 30, 520, 130, e='in')
fx('impact', f + 30, 10, 540, 120, size=26, palette='blanc'); sfx('metal_impact', f + 30, -2); sfx('comedy_bonk', f + 31, -6)
shake(f + 30, 14, 5); dust(f + 30, 540, 0, size=12, y=150, color='#e8e8e8')
dk.play(f + 32, 'egg_mobile_damaged' if dk.has('egg_mobile_damaged') else 'egg_mobile_fly'); dk.move(f + 32, f + 52, 520, 190, e='in')
shot(f, f + 60, center=((420, 500), 150), zoom=2.2, ease='linear')
T[0] = f + 60
script(L.MONTAGE_C, group=GROUP)
script(L.MONTAGE_D, group=GROUP)
dk.play(T[0], 'egg_mobile_fly'); dk.move(T[0], T[0] + 20, 410, 176, e='out')
# Metallix found them
f = T[0]
music('villain_danger_storm', f, f + 300, db=-18, fade_in=4, fade_out=10)
glitch(f, 20, 0.8); sfx('glitch_06_stutter', f, -4); shake(f, 20, 3)
for a in A.values(): a.face(f, 'L'); a.pose(f, pick(a, 'shocked/surprised') or 'idle')
dk.pose(f, 'egg_mobile_fly')
shot(f, f + 30, center=(40, 168), zoom=3.0)
T[0] = f + 30
f = T[0]
blip('Metallix', f); sub('Metallix', 'archivé ne veut pas dire invisible.', f, f + 80)
shot(f, f + 80, center=(40, 168), zoom=(3.0, 3.6), ease='linear')
glitch(f + 30, 30, 1.0); flash(f + 70, 6, '#ff2a4d', 0.8); sfx('explosion_big', f + 70, -4)
T[0] = f + 80
static(T[0], 10)
END = T[0] + 10
save('s08_archive', END)
