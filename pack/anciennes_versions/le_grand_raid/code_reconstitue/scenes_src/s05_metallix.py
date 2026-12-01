# S05-S06 — Metallix comes out of the TV, scans everyone, copies the staff's powers, beats Evan with his own speed.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *

set2d('general', variant='red_alert')
TVX, TVY = TV_SCREEN
tv = tv_actor('tv_red')
amb('alarm_siren_loop', 0, 99999, db=-26)
amb('amb_digital_hum_loop', 0, 99999, db=-28)
GROUP = ['Hanane', 'Sasaki', 'Darky', 'Evan', 'Erzo', 'Ashura', 'Luna']
# everyone where s02 left them, looking at the TV
hn = mk('Hanane', 390, 'L', z=1); ss = mk('Sasaki', 440, 'L', z=4); dk = mk('Darky', 494, 'L', z=2); ev = mk('Evan', 552, 'L', z=3)
ez = mk('Erzo', 606, 'L', z=3); ash = mk('Ashura', 658, 'L', z=2); lu = mk('Luna', 712, 'L', z=1); ink = mk('Ink', 850, 'L', z=1)
mx = mk('Metallix', 336, 'R', z=5); mx.hide(0)
for a in GROUP: ACTORS[a].pose(0, pick(ACTORS[a], 'shocked/startled/surprised') or 'idle')

# ---- he comes out of the TV
music('villain_hitman', 0, 2400, db=-19, fade_in=30, fade_out=60)
f = 0
shot(0, 50, center=(TVX, TVY - 10), zoom=(4.2, 5.0), ease='in')
tv.play(20, 'tv_static'); tv.play(80, 'tv_red'); sfx('tv_static_burst_zap', 20, -6); sfx('robot_initializing', 24, -10)
static(46, 6, opacity=0.8); glitch(44, 12, 0.9)
f = 50
mx.show(f); mx.xy(f, TVX + 14, TVY + 30); mx.scale(f, 0.25); mx.pose(f, 'hover')
mx.scale(f + 16, 1.0, 'out'); mx.move(f, f + 16, 372, 196, e='out')
mx.afx('glitch', f, 18, intensity=0.8)
sfx('teleport', f, -4); flash(f, 4, '#ff3040', 0.6)
mx.move(f + 16, f + 34, 372, G, e='in')
mx.pose(f + 34, 'idle'); sfx('mech_stomp_heavy', f + 34, -2); dust(f + 34, 372, 0, size=12, count=5); shake(f + 34, 10, 4)
# the group jumps back
for a, nx in ((hn, 452), (ss, 500), (dk, 548), (ev, 600), (ez, 650), (ash, 700), (lu, 750)):
    a.move(f + 22, f + 34, nx, e='out')
shot(f, f + 50, center=(452, 172), zoom=1.75)
T[0] = f + 50
hold_shot(30, ['Metallix'], 'close')
script(L.S05_A, group=GROUP, default_to=None)

# ---- the scan
f = T[0]
mx.pose(f, 'scan')
overlay(f, 560, hdp('hud_frame'), x=0.5, y=0.5, w=1.0, fadeIn=4, fadeOut=8, opacity=0.9)
sfx('scan_computer_bleeps_loop', f, -16, dur=560, fade_out=10, loop=True)
shot(f, f + 30, who=['Metallix'], zoom=3.4)
T[0] = f + 30
SCANS = [('Evan', 'scan_evan'), ('Ink', 'scan_ink'), ('Ashura', 'scan_ashura'), ('Luna', 'scan_luna'), ('Erzo', 'scan_erzo'), ('Hanane', 'scan_hanane'),
         ('Sasaki', 'scan_sasaki'), ('Darky', 'scan_darky')]
for who, panel in SCANS:
    f = T[0]
    a = ACTORS[who]
    cx, cy, z = frame_for([who], 'close', f)
    shot(f, f + 62, center=(cx, cy), zoom=z)
    overlay(f, 62, hdp('hud_reticle'), x=0.5, y=0.45, w=0.2, fadeIn=3, fadeOut=3)
    overlay(f + 6, 56, hdp(panel), x=0.97, y=0.62, w=0.36, anchor='right', pop=True, fadeIn=4, fadeOut=4)
    sfx('scan_beep', f + 6, -6)
    T[0] = f + 62
    if who == 'Erzo': script(L.S05_SCAN, group=GROUP)
    if who == 'Hanane': script(L.S05_B, group=GROUP)
    if who == 'Sasaki': script(L.S05_C, group=GROUP)
    if who == 'Darky': script(L.S05_D, group=GROUP)
mx.pose(T[0], 'idle')
for a in GROUP: ACTORS[a].pose(T[0], 'idle') if a != 'Darky' else dk.pose(T[0], pick(dk, 'angry') or 'idle')
script(L.S05_E, group=GROUP)

# ---- Ashura: chaos spear -> copied -> sent back
f = T[0]
ash.move(f, f + 16, 470, e='out'); ash.pose(f, 'run'); ash.pose(f + 16, 'guard')
shot(f, f + 18, who=['Ashura', 'Metallix'], zmin=2.0, zmax=2.4)
f += 18
fc = ash.once(f, 'chaos_spear')
sfx('energy_shot', f + 6, -4)
sp = Actor('spear1', 'Ashura', 452, y=180, z=6, anim=None); sp.hide(0); sp.show(f + 8); sp.play(f + 8, 'fx_chaos_spear'); sp.face(f + 8, 'L')
sp.move(f + 8, f + 16, 392, 182, e='linear')
mx.once(f + 10, 'claw_flex' if mx.has('claw_flex') else 'scan')
sp.hide(f + 17)
fx('shockwave', f + 16, 10, 392, 182, size=26, flat=0.9, color='#f3b8ff', thickness=2)
sfx('psychic_drain', f + 16, -4); flash(f + 16, 3, '#f3b8ff', 0.5); hitstop(f + 16, 6)
shot(f, f + 30, center=(420, 180), zoom=3.0)
f += 30
hud(f, 'copy_0', 70, x=0.5, y=0.2, w=0.34)
mx.pose(f, 'scan'); shot(f, f + 50, who=['Metallix'], zoom=3.8)
script("""
Ashura: ...quoi ? {pose=surprised; shot=close}
""", group=GROUP)
f = T[0]
mx.once(f, 'arm_cannon'); sfx('energy_cannon_blast', f + 8, -3)
sp2 = Actor('spear2', 'Ashura', 392, y=180, z=6, anim=None); sp2.hide(0); sp2.show(f + 8); sp2.play(f + 8, 'fx_chaos_spear'); sp2.face(f + 8, 'R')
sp2.move(f + 8, f + 14, 466, 180, e='linear'); sp2.hide(f + 15)
hit = f + 14
ash.pose(hit, 'hurt_air'); big_hit(hit, (468, 180), mx, ash, 'h', palette='violet', db=-2)
knock_fly(ash, hit + 8, 330, 40, 26, land=False)
ash.pose(hit + 34, 'hit_wall' if ash.has('hit_wall') else 'down')
ash.xy(hit + 34, 800, G); sfx('body_fall' if False else 'land', hit + 34, 0); shake(hit + 34, 10, 5)
ash.pose(hit + 50, 'down')
shot(f, hit + 8, who=['Metallix', 'Ashura'], zmin=2.2, zmax=2.6)
shot(hit + 8, hit + 56, who=['Ashura'], zmin=2.0, zmax=2.4, smooth=3, omega=12)
T[0] = hit + 56
script(L.S06_A, group=GROUP)

# ---- Luna: fire -> copied -> sent back
f = T[0]
lu.move(f, f + 14, 470, e='out'); lu.pose(f, 'run'); lu.pose(f + 14, 'guard')
shot(f, f + 16, who=['Luna', 'Metallix'], zmin=2.0, zmax=2.4)
f += 16
lu.once(f, 'fire_throw' if lu.has('fire_throw') else 'fireball'); sfx('fire_fireball', f + 6, -3)
fb = Actor('fire1', 'Luna', 450, y=186, z=6, anim=None); fb.hide(0); fb.show(f + 8); fb.play(f + 8, 'fx_fireball_shot'); fb.face(f + 8, 'L')
fb.move(f + 8, f + 16, 394, 186, e='linear'); fb.hide(f + 17)
fx('shockwave', f + 16, 10, 394, 184, size=26, flat=0.9, color='#ffb050', thickness=2)
sfx('psychic_drain', f + 16, -4); hitstop(f + 16, 6); flash(f + 16, 3, '#ffb050', 0.4)
f += 28
hud(f, 'copy_1', 70, x=0.5, y=0.2, w=0.34)
mx.pose(f, 'scan')
shot(f - 28, f, center=(420, 180), zoom=3.0)
shot(f, f + 40, who=['Metallix'], zoom=3.8)
f += 40
mx.once(f, 'fire_blast' if mx.has('fire_blast') else 'arm_cannon')
beam(f + 6, 18, 398, 184, 70, 0, 12, 'feu', grow=4, sound='fire_flamethrower_start')
hit = f + 10
lu.pose(hit, 'hurt_air'); big_hit(hit, (466, 184), mx, lu, 'h', palette='feu', db=-2)
knock_fly(lu, hit + 8, 250, 30, 24)
lu.pose(hit + 32, 'down')
shot(f, hit + 8, who=['Metallix', 'Luna'], zmin=2.2, zmax=2.6)
shot(hit + 8, hit + 48, who=['Luna'], zmin=2.0, zmax=2.4, smooth=3, omega=12)
T[0] = hit + 48

# ---- Erzo: one finger
script(L.S06_B, group=GROUP)
f = T[0]
ez.face(f, 'L'); ez.play(f, 'run_fast'); ez.move(f, f + 16, 420, e='in'); afterimages(ez, f, 16, '#ff8080')
sfx('punch_swoosh', f + 8, -6)
fc = f + 20
strike(ez, fc, 'punch', contact_idx(ez, 'punch'))
mx.hold_frame(fc - 4, 'scan', 0)
pt = touch(ez, fc, None, mx, ov=2, mover='att', label='Erzo punch vs one finger', body_ok=60)
block_pt = pt
fx('impact', fc, 8, pt[0], pt[1], size=16, palette='blanc'); sfx('block', fc, -2); hitstop(fc, 18); shake(fc, 6, 2)
shot(f, fc, who=['Erzo', 'Metallix'], zmin=2.4, zmax=2.8)
shot(fc, fc + 30, center=(pt[0], pt[1] - 4), zoom=6.0)
sfx('comedy_record_stop', fc + 4, -8)
f = fc + 30
mx.once(f, 'punch'); fl = f + 6
ez.pose(fl, 'hurt_air'); hit_fx(fl, (pt[0] + 6, pt[1]), 'l', mx, ez, sound='comedy_bonk')
knock_fly(ez, fl + 2, 360, 60, 30, spin=720)
ez.pose(fl + 32, 'down')
sfx('comedy_slide_whistle_down', fl + 2, -10)
shot(f, fl + 4, who=['Metallix', 'Erzo'], zmin=2.4, zmax=2.8)
shot(fl + 4, fl + 46, who=['Erzo'], zmin=1.8, zmax=2.2, smooth=3, omega=12)
T[0] = fl + 46
script(L.S06_C, group=GROUP)

# ---- Evan vs Metallix
f = T[0]
music('battle_cyborg_ninja', f, f + 900, db=-15, fade_in=4, fade_out=20)
ev.face(f, 'L'); ev.once(f, 'spin_dash'); sfx('rev' if False else 'spin', f, -6)
shot(f, f + 30, who=['Evan'], zoom=3.2)
f += 30
ev.play(f, 'spin'); ev.move(f, f + 8, 420, e='in'); afterimages(ev, f, 10)
sfx('dash1' if False else 'punch_swoosh', f, -4)
fc = f + 8
pt = touch(ev, fc, None, mx, ov=3, mover='att', label='Evan spin dash', body_ok=80)
big_hit(fc, pt, ev, mx, 'h', db=-1)
mx.pose(fc, 'hurt_air' if mx.has('hurt_air') else 'idle'); knock_slide(mx, fc + 8, -26, 14)
ev.once(fc + 2, 'jump_2' if ev.has('jump_2') else 'jump'); ev.move(fc + 2, fc + 14, 446, G)
ev.pose(fc + 14, 'fight_pose_R' if ev.has('fight_pose_R') else 'idle')
shot(f, fc + 4, who=['Evan', 'Metallix'], zmin=2.4, zmax=2.8)
shot(fc + 4, fc + 30, who=['Evan', 'Metallix'], zmin=2.0, zmax=2.4, smooth=2)
f = fc + 30
mx.pose(f - 6, 'idle')
# a quick kick string
for k, (anim, power) in enumerate((('kick', 'm'), ('back_kick', 'm'), ('flip_kick', 'h'))):
    fc = f + 14
    ev.x(f, ev.pos(f)[0])
    strike(ev, fc, anim, contact_idx(ev, anim))
    pt = touch(ev, fc, None, mx, ov=2, mover='att', label='Evan ' + anim, body_ok=60)
    if power == 'h':
        big_hit(fc, pt, ev, mx, 'h', db=-1); mx.pose(fc, 'hurt_air'); knock_fly(mx, fc + 8, -1 * 0 + (-60), 24, 18)
    else:
        hit_fx(fc, pt, power, ev, mx); mx.pose(fc, 'hurt_air' if mx.has('hurt_air') else 'idle'); knock_slide(mx, fc + 4, -10, 8)
    shot(f, fc + 10, who=['Evan', 'Metallix'], zmin=2.6, zmax=3.0, dx=-6 if k % 2 else 6)
    f = fc + 10
    mx.pose(f, 'idle')
ev.pose(f, 'idle')
T[0] = f
script(L.S06_D, group=GROUP)
f = T[0]
# he gets up: copies the owner's speed
mx.pose(f, 'scan'); hud(f, 'copy_2', 80, x=0.5, y=0.2, w=0.4); shot(f, f + 40, who=['Metallix'], zoom=3.8)
T[0] = f + 40
script(L.S06_E, group=GROUP)
f = T[0]
mx.play(f, 'dash_claw' if mx.has('dash_claw') else 'dash'); afterimages(mx, f, 10, '#ff3040'); sfx('punch_swoosh', f, -2)
mx.move(f, f + 6, ev.pos(f)[0] - 50, e='in')
hits = [('punch', 'm'), ('kick', 'm'), ('punch_heavy', 'h'), ('flying_kick', 'x')]
f += 6
for k, (anim, pw) in enumerate(hits):
    fc = f + 8
    strike(mx, fc, anim, contact_idx(mx, anim))
    pt = touch(mx, fc, None, ev, ov=2, mover='att', label='Metallix ' + anim, body_ok=80)
    ev.pose(fc, 'hurt' if pw != 'x' else 'hurt_air')
    if pw == 'x':
        big_hit(fc, pt, mx, ev, 'x', mode='rouge', db=0); knock_fly(ev, fc + 12, 130, 50, 26, spin=-720); ev.pose(fc + 38, 'knocked_down' if ev.has('knocked_down') else 'down')
        shot(f, fc + 12, who=['Metallix', 'Evan'], zmin=2.8, zmax=3.2)
        shot(fc + 12, fc + 60, who=['Evan'], zmin=2.0, zmax=2.4, smooth=3, omega=12)
        f = fc + 60
    else:
        hit_fx(fc, pt, pw, mx, ev, palette='rouge'); knock_slide(ev, fc + 3, 8, 6)
        shot(f, fc + 6, who=['Metallix', 'Evan'], zmin=2.8, zmax=3.4, dx=8 if k % 2 else -8)
        f = fc + 6
ev.pose(f, 'down')
T[0] = f
hold_shot(30, ['Darky', 'Sasaki', 'Hanane'], 'group')
for a in ('Darky', 'Sasaki', 'Hanane'): ACTORS[a].pose(T[0] - 30, pick(ACTORS[a], 'shocked/scared') or 'idle')
mark('end')
END = T[0]
save('s05_metallix', END)
print('hits', [(h['label'], h['body']) for h in HITS])
