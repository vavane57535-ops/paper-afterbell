# S11-S13 — the courtyard: everyone attacks, Metallix copies it all, removes the staff roles, Darky protects Sasaki and is
# banned, Evan's rage, Metallix steals the ownership: the sky cracks and the deletion countdown starts.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
from fight import *
CX = 240
set3d('cour', cx=CX)
GROUP = ['Evan', 'Hanane', 'Erzo', 'Ashura', 'Luna', 'Sasaki', 'Darky']
music('battle_mega_hyper_ultrastorm', 0, 2400, db=-15, fade_in=10, fade_out=40)
amb('amb_wind_strong_loop', 0, 99999, db=-30)
# ---- arrival
mx = mk('Metallix', 330, 'L', z=6, anim='hover'); mx.y(0, 60)
start = {'Evan': 214, 'Hanane': 184, 'Erzo': 156, 'Ashura': 128, 'Luna': 100, 'Sasaki': 72}
A = {}
for k, (n, x) in enumerate(start.items()):
    a = mk(n, x - 260, 'R', z=2 + k % 3)
    a.play(10 + k * 6, 'run'); a.move(10 + k * 6, 70 + k * 6, x, e='out'); a.pose(70 + k * 6, 'guard' if a.has('guard') else 'idle')
    A[n] = a
dk = mk('Darky', -200, 'R', z=7, anim='egg_mobile_fly', y=170); A['Darky'] = dk
dk.move(20, 90, 40, 168, e='out')
sfx('mech_machine_loop', 20, -16, dur=120, fade_out=20)
ev, hn, ez, ash, lu, ss = (A[n] for n in ('Evan', 'Hanane', 'Erzo', 'Ashura', 'Luna', 'Sasaki'))
mx.move(60, 110, 330, G, e='in'); mx.pose(110, 'idle'); sfx('mech_stomp_heavy', 110, 0); dust(110, 330, 0, size=12, count=5); shake(110, 12, 5)
shot(0, 120, center=(180, 150), zoom=(1.1, 1.5), yaw=(-45, -5), height=(120, 40), dist=(640, 420), ease='smooth')
T[0] = 120
hold_shot(40, ['Metallix'], 'two', yaw=25, height=10, dist=300)
L11A = L.S11_A.strip().splitlines()
script('\n'.join(L11A[:2]), group=GROUP, default_to='Metallix')
# ---- Darky's charge with the wrecking ball
f = T[0]
dk.move(f, f + 24, 230, 170, e='in'); sfx('rocket_flyby', f, -6)
blip('Darky', f); sub('Darky', 'PRENDS ÇA, METAL SONIC DE WISH !!!', f, f + 70)
shot(f, f + 24, who=['Darky'], zoom=3.0, yaw=(-20, 10), height=20, dist=320, ease='linear')
ball = proj_actor('Darky', 'spike_ball', 250, 186, f + 22, f + 40, 'R')
ball.move(f + 22, f + 34, 310, 196, e='in')
fc = f + 34
mx.pose(fc, 'hurt_air'); big_hit(fc, (318, 186), dk, mx, 'h', db=-1); knock_slide(mx, fc + 8, 34, 14)
sfx('metal_impact', fc, -2)
dk.move(fc, fc + 30, 120, 150, e='out')
shot(f + 24, fc + 30, who=['Metallix'], zmin=2.2, zmax=2.6, yaw=(30, 40), height=12, dist=300)
T[0] = fc + 30
mx.pose(T[0], 'idle')
# ---- the barrage (quick cuts)
f = T[0]
# Sasaki: rocket punch
dash_to(ss, f, f + 10, mx.pos(f)[0] - 60, 'run')
melee(ss, mx, f + 16, 'rocket_punch', 'm', knock=('slide', 10, 8), dfn_pose='hurt_air', body_ok=120)
shot(f, f + 26, who=['Sasaki', 'Metallix'], zmin=2.4, zmax=2.8, yaw=-20, height=14, dist=320)
ss.move(f + 26, f + 40, 70, e='out'); ss.play(f + 26, 'fly' if ss.has('fly') else 'run')
f += 26
# Ashura: two chaos spears
ash.face(f, 'R')
fh = shoot(ash, f, 'chaos_spear', mx, proj=('Ashura', 'fx_chaos_spear'), fly=8, power='m', palette='violet', knock=('slide', 8, 6), dfn_pose='hurt')
shot(f, fh + 8, who=['Ashura', 'Metallix'], zmin=1.6, zmax=2.0, yaw=(-35, -25), height=20, dist=340)
f = fh + 8
fh = shoot(ash, f, 'chaos_spear', mx, proj=('Ashura', 'fx_chaos_spear'), fly=8, power='m', palette='violet', knock=('slide', 8, 6), dfn_pose='hurt')
shot(f, fh + 6, who=['Metallix'], zoom=3.0, yaw=35, height=10, dist=300)
f = fh + 6
# Luna: fireball
fh = shoot(lu, f, 'fire_throw' if lu.has('fire_throw') else 'fireball', mx, proj=('Luna', 'fx_fireball_shot'), fly=10, power='m', palette='feu', sound='fire_fireball', knock=('slide', 10, 8), dfn_pose='hurt')
shot(f, fh + 8, who=['Luna', 'Metallix'], zmin=1.6, zmax=2.0, yaw=(-20, -10), height=24, dist=360)
f = fh + 8
# Hanane: spin dash with sparks
hn.face(f, 'R'); hn.once(f, 'spin_dash'); sfx('spin', f, -6)
for k in range(0, 18, 3): fx('sparks', f + k, 6, hn.pos(f)[0], G - 12, size=10, count=5, color='#fff27a', gravity=0)
f2 = f + 18
hn.play(f2, 'spin'); hn.move(f2, f2 + 8, mx.pos(f2)[0] - 40, e='in'); afterimages(hn, f2, 10, '#c8ff6a')
melee(hn, mx, f2 + 10, 'spin', 'm', knock=('slide', 12, 8), palette='electrique', sound='elec_zap', body_ok=140, contact=0)
fx('sparks', f2 + 10, 14, mx.pos(f2 + 10)[0], G - 30, size=26, count=18, color='#fff27a', gravity=0.1)
hn.once(f2 + 14, 'rise' if hn.has('rise') else 'idle'); hn.move(f2 + 14, f2 + 30, 184, e='out'); hn.pose(f2 + 30, 'idle')
shot(f, f2 + 20, who=['Hanane', 'Metallix'], zmin=2.0, zmax=2.6, yaw=(15, 25), height=10, dist=320)
f = f2 + 20
# Erzo: dash + uppercut
dash_to(ez, f, f + 12, mx.pos(f)[0] - 50, 'run_fast', '#ff8080')
melee(ez, mx, f + 18, 'uppercut', 'h', knock=('fly', 40, 50, 22, 0), dfn_pose='hurt_air', palette='feu', body_ok=120)
shot(f, f + 28, who=['Erzo', 'Metallix'], zmin=2.2, zmax=2.8, yaw=(-30, 10), height=(4, 16), dist=300, ease='linear')
f += 46
mx.pose(f, 'knocked_down' if mx.has('knocked_down') else 'idle')
# Evan: spin dash charge -> boost blast
ev.face(f, 'R'); ev.once(f, 'spin_dash'); sfx('charge_up', f, -6); ev.afx('aura', f, 40, color='#7fc8ff', size=1)
shot(f, f + 30, who=['Evan'], zoom=3.2, yaw=(-40, -30), height=6, dist=300)
f += 30
mx.pose(f, 'idle')
ev.play(f, 'boost_blast'); ev.move(f, f + 10, mx.pos(f)[0] - 50, e='in'); afterimages(ev, f, 12, '#ffd060')
fc = f + 14
pt = melee(ev, mx, fc, 'boost_blast', 'x', knock=('fly', 60, 30, 22, 0), dfn_pose='hurt_air', mode='noir', body_ok=160)
explosion(fc + 12, mx.pos(fc + 12)[0], G - 20, size=80)
fx('explosion', fc + 18, 40, mx.pos(fc + 18)[0], G - 30, size=110, palette='blanc')
shot(f, fc + 12, who=['Evan', 'Metallix'], zmin=2.0, zmax=2.4, yaw=(-10, 30), height=10, dist=300, ease='linear')
shot(fc + 12, fc + 60, center=(mx.pos(fc + 12)[0], 150), zoom=1.4, yaw=-30, height=60, dist=520)
ev.once(fc + 20, 'jump'); ev.move(fc + 20, fc + 40, 250, G, e='out'); ev.pose(fc + 40, 'idle')
T[0] = fc + 60
MXX = mx.pos(T[0])[0]
for a in (ev, hn, ez, ash, lu, ss): a.face(T[0], 'R'); a.pose(T[0], 'idle')
script(L.S11_B, group=GROUP)
# ---- the reveal: intact
f = T[0]
music('villain_hitman', f, f + 1200, db=-16, fade_in=6, fade_out=30)
mx.pose(f, 'idle'); mx.afx('glitch', f, 12, intensity=0.4)
for k in range(0, 60, 6): fx('dust', f + k, 20, MXX + (k % 12) - 6, G, size=12, count=5, color='#8a8a92')
hud(f + 20, 'copy_all', 110, x=0.5, y=0.22, w=0.38)
shot(f, f + 70, who=['Metallix'], zoom=(2.2, 3.0), yaw=(20, 5), height=(4, 12), dist=300, ease='linear')
T[0] = f + 70
for a in (ev, hn, ez, ash, lu, ss): a.pose(f + 20, pick(a, 'shocked/surprised') or 'idle')
script(L.S11_C, group=GROUP)
# second wave: Ashura and Luna combine chaos and fire -- and get it back
script(L.S11_WAVE, group=GROUP)
f = T[0]
for a in (ash, lu): a.face(f, 'R')
ash.once(f, 'chaos_spear'); lu.once(f, 'fire_throw' if lu.has('fire_throw') else 'fireball')
p0 = ((ash.pos(f)[0] + lu.pos(f)[0]) / 2 + 20, G - 30); p1 = (mx.pos(f)[0] - 30, G - 30)
projectile(f + 8, f + 22, p0, p1, size=10, palette='violet'); projectile(f + 8, f + 22, (p0[0], p0[1] + 6), (p1[0], p1[1] + 6), size=9, palette='feu')
sfx('energy_shot', f + 8, -4); sfx('fire_fireball', f + 8, -6)
mx.pose(f + 18, 'scan'); fx('shockwave', f + 22, 12, p1[0], p1[1], size=30, flat=0.9, color='#ffb0ff', thickness=2)
sfx('psychic_drain', f + 22, -4); hitstop(f + 22, 10); flash(f + 22, 3, '#ffb0ff', 0.5)
shot(f, f + 22, who=['Ashura', 'Luna', 'Metallix'], zmin=1.4, zmax=1.8, yaw=-20, height=16, dist=360)
shot(f + 22, f + 40, who=['Metallix'], zoom=3.4, yaw=25, height=6, dist=300)
T[0] = f + 40
script(L.S11_WAVE2, group=GROUP)
f = T[0]
mx.once(f, 'arm_cannon')
projectile(f + 6, f + 16, (mx.pos(f)[0] - 26, G - 30), (lu.pos(f)[0] + 14, G - 30), size=12, palette='violet')
for a in (ash, lu):
    a.pose(f + 16, 'hurt_air'); knock_slide(a, f + 24, -24, 10)
big_hit(f + 16, (lu.pos(f)[0] + 14, G - 30), mx, lu, 'h', palette='violet')
shot(f, f + 44, who=['Metallix', 'Ashura', 'Luna'], zmin=1.4, zmax=1.8, yaw=(-5, 10), height=12, dist=360, ease='linear')
for a in (ash, lu): a.pose(f + 44, 'idle')
T[0] = f + 44
# ---- his counter: everything at once
f = T[0]
mx.pose(f, 'scan'); mx.afx('aura', f, 60, color='#ff2a4d', size=2); sfx('charge_up_warp', f, -4)
shot(f, f + 30, who=['Metallix'], zoom=3.4, yaw=-25, height=8, dist=300)
f += 30
for k, tgt in enumerate((ash, lu, hn)):
    fh = shoot(mx, f, 'arm_cannon', tgt, proj=('Ashura', 'fx_chaos_spear'), fly=9, power='h', palette='violet', knock=('fly', 26, 24, 18, 360),
               dfn_pose='hurt_air', sound='energy_cannon_blast')
    tgt.pose(fh + 40, 'down')
    shot(f, fh + 10, who=['Metallix', tgt.name], zmin=1.6, zmax=2.0, yaw=(-25 + 15 * k, -15 + 15 * k), height=14, dist=340)
    f = fh + 10
mx.once(f, 'fire_blast' if mx.has('fire_blast') else 'arm_cannon')
beam(f + 6, 22, mx.pos(f)[0] - 18, G - 26, mx.pos(f)[0] - ez.pos(f)[0] + 10, 180, 14, 'feu', grow=5, sound='fire_flamethrower_start')
fh = f + 12
ez.pose(fh, 'hurt_air'); big_hit(fh, (ez.pos(fh)[0] + 10, G - 26), mx, ez, 'h', palette='feu'); knock_fly(ez, fh + 8, -70, 26, 22); ez.pose(fh + 32, 'down')
shot(f, fh + 30, who=['Metallix', 'Erzo'], zmin=1.6, zmax=2.0, yaw=(-5, 5), height=10, dist=340)
f = fh + 30
mx.play(f, 'spin'); mx.move(f, f + 10, ev.pos(f)[0] + 30, e='in'); afterimages(mx, f, 12, '#ff3040'); sfx('spin', f, -4)
fc = f + 12
ev.face(fc, 'R')
pt = touch(mx, fc, None, ev, ov=3, mover='att', label='Metallix spin on Evan', body_ok=160)
ev.pose(fc, 'hurt_air'); big_hit(fc, pt, mx, ev, 'x', mode='rouge'); knock_fly(ev, fc + 12, 174 - ev.pos(fc + 12)[0], 40, 26, spin=-720); ev.pose(fc + 38, 'knocked_down')
mx.pose(fc + 4, 'idle'); mx.move(fc + 4, fc + 16, 330, e='out')
shot(f, fc + 12, who=['Metallix', 'Evan'], zmin=2.4, zmax=2.8, yaw=(20, 40), height=6, dist=300, ease='linear')
shot(fc + 12, fc + 50, who=['Evan'], zmin=1.8, zmax=2.2, yaw=-20, height=30, dist=360)
f = fc + 50
# staff roles removed
for k, (who, panel) in enumerate((('Ashura', 'role_ashura'), ('Luna', 'role_luna'))):
    a = A[who]
    hud(f, panel, 70, x=0.5, y=0.2, w=0.4); a.afx('aura', f, 26, color='#c8a8ff' if who == 'Ashura' else '#ffb050', size=2)
    a.afx('glitch', f + 22, 10, intensity=0.5); sfx('power_down', f + 22, -4)
    shot(f, f + 50, who=[who], zoom=2.8, yaw=-15, height=8, dist=320)
    f += 50
T[0] = f
# ---- Darky protects Sasaki
f = T[0]
fh = shoot(mx, f - 40, 'arm_cannon', ss, proj=None, fly=10, power='m', palette='rouge', knock=('fly', 120, 26, 20, 0), dfn_pose='hurt_air', orb_size=6)
shot(f - 40, f, who=['Metallix', 'Sasaki'], zmin=1.4, zmax=1.8, yaw=-10, height=14, dist=360)
ss.pose(f, 'down_sit' if ss.has('down_sit') else 'down'); ss.xy(f, -60, G); ss.face(f, 'R')
mx.face(f, 'L'); mx.pose(f, 'arm_cannon_aim' if mx.has('arm_cannon_aim') else 'arm_cannon')
orb(f + 10, 60, mx.pos(f)[0] - 26, G - 30, size=6, palette='rouge', grow=40)
sfx('charge_energy_loop', f + 10, -6, dur=60, fade_out=6)
shot(f, f + 34, who=['Metallix'], zoom=3.0, yaw=30, height=6, dist=300)
shot(f + 34, f + 70, who=['Sasaki'], zoom=3.2, yaw=-30, height=4, dist=300)
ss.pose(f + 34, 'scared' if ss.has('scared') else 'shocked')
f += 70
dk.show(f); dk.xy(f, -200, 150); dk.play(f, 'egg_mobile_fly'); dk.face(f, 'R'); dk.move(f, f + 14, -12, 186, e='in'); sfx('rocket_flyby', f, -4)
blip('Darky', f); sub('Darky', 'TOUCHE PAS AU PETIT !!!', f, f + 60)
shot(f, f + 14, who=['Darky', 'Sasaki'], zmin=2.0, zmax=2.4, yaw=-10, height=10, dist=320)
fb = f + 16
beam(fb, 20, mx.pos(fb)[0] - 26, G - 30, mx.pos(fb)[0] - 26 + 4, 180, 16, 'rouge', grow=5, sound='laser_large')
fx('impactframe', fb + 4, 3, -8, 186, mode='rouge', alternate=True, rays=30)
hitstop(fb + 4, 14); shake(fb + 4, 16, 8)
explosion(fb + 18, -8, 180, size=70)
dk.play(fb + 18, 'egg_mobile_damaged' if dk.has('egg_mobile_damaged') else 'egg_mobile_fly')
dk.move(fb + 18, fb + 40, -10, G - 4, e='in')
dk.pose(fb + 42, 'down'); dk.xy(fb + 42, -14, G); sfx('land', fb + 42, 0); dust(fb + 42, -14, 0, size=12)
shot(fb, fb + 50, center=(-30, 176), zoom=(2.6, 2.2), yaw=(-10, -30), height=10, dist=320, ease='linear')
T[0] = fb + 50
music('sad_heartbreaking', T[0], T[0] + 1300, db=-17, fade_in=20, fade_out=40)
ss.once(T[0], 'stand_up' if ss.has('stand_up') else 'idle'); ss.pose(T[0] + 12, 'sad_kneel' if ss.has('sad_kneel') else 'idle'); ss.move(T[0], T[0] + 12, -66, G); ss.face(T[0], 'R')
script(L.S12_B, group=GROUP)
f = T[0]
dk.afx('glitch', f, 60, intensity=0.9, dissolve=True); dk.hide(f + 60)
sfx('glitch_corruption_long', f, -6); toast(f + 30, 'ban_darky', 150)
shot(f, f + 80, center=(-36, 196), zoom=(3.0, 2.6), yaw=-20, height=8, dist=300, ease='linear')
T[0] = f + 80
script(L.S12_C, group=GROUP)
# ---- Evan's rage
f = T[0]
ev.once(f, 'getup'); ev.pose(f + ev.anim_len('getup'), 'idle'); ev.face(f, 'R')
RAGE = ev.afx('aura', f + 20, 2400, color='#4cc2ff', size=2)
shot(f, f + 40, who=['Evan'], zoom=2.6, yaw=-35, height=4, dist=300)
T[0] = f + 40
script(L.S12_D, group=GROUP)
f = T[0]
music('battle_epic_boss_battle', f, f + 1500, db=-14, fade_in=4, fade_out=30)
sfx('power_up_boost', f, -2); flash(f, 4, '#4cc2ff', 0.6); shake(f, 14, 4)
dash_to(ev, f, f + 10, mx.pos(f)[0] - 60, 'run_fast', '#4cc2ff')
f += 10
COMBO = [('kick', 'm', ('slide', 8, 6)), ('back_kick', 'm', ('slide', 8, 6)), ('uppercut', 'h', None), ('flip_kick', 'h', ('slide', 16, 10)),
         ('breakdance_kick', 'm', ('slide', 10, 8))]
for k, (anim, pw, kn) in enumerate(COMBO):
    fc = f + 12
    melee(ev, mx, fc, anim, pw, knock=kn, dfn_pose='hurt' if pw == 'm' else 'hurt_air', palette='electrique', body_ok=160)
    shot(f, fc + 6, who=['Evan', 'Metallix'], zmin=2.6, zmax=3.2, yaw=(-30 + 20 * (k % 3), -20 + 20 * (k % 3)), height=6 + 6 * (k % 2), dist=300)
    f = fc + 6
    mx.pose(f + 4, 'idle')
# the big one: boost blast with an orbit during the hit-stop
fc = f + 16
ev.play(f, 'boost_blast'); afterimages(ev, f, 14, '#ffd060')
pt = melee(ev, mx, fc, 'boost_blast', 'x', knock=('fly', 90, 40, 24, 0), dfn_pose='hurt_air', mode='noir', body_ok=200)
hitstop(fc, 30)
shot(f, fc, who=['Evan', 'Metallix'], zmin=2.4, zmax=2.8, yaw=-20, height=8, dist=300)
shot(fc, fc + 30, center=(pt[0], pt[1]), zoom=(3.2, 2.8), yaw=(-60, 60), height=(6, 20), dist=300, ease='linear', smooth=0)
shot(fc + 30, fc + 70, who=['Metallix'], zmin=1.8, zmax=2.2, yaw=10, height=20, dist=360)
mx.pose(fc + 64, 'knocked_down'); explosion(fc + 64, mx.pos(fc + 64)[0], G - 10, size=60)
f = fc + 80
# Metallix gets up; Evan's last kick is caught
mx.once(f, 'idle'); ev.face(f, 'R')
dash_to(ev, f + 10, f + 20, mx.pos(f)[0] - 70, 'run_fast', '#4cc2ff')
fc = f + 30
strike(ev, fc, 'flip_kick', contact_idx(ev, 'flip_kick'))
mx.hold_frame(fc - 2, 'claw_flex' if mx.has('claw_flex') else 'scan', 0)
pt = touch(ev, fc, None, mx, ov=1, mover='att', label='Evan kick caught', body_ok=200)
fx('impact', fc, 8, pt[0], pt[1], size=18, palette='rouge'); sfx('metal_clang', fc, -2); hitstop(fc, 40)
flash(fc, 3, '#ff2a4d', 0.6)
shot(f, fc, who=['Evan', 'Metallix'], zmin=2.4, zmax=2.8, yaw=15, height=8, dist=300)
shot(fc, fc + 40, center=(pt[0], pt[1]), zoom=4.4, yaw=(10, 25), height=8, dist=280, ease='linear')
T[0] = fc + 40
script(L.S13_A, group=GROUP, default_to='Evan')
f = T[0]
mx.once(f, 'punch_heavy' if mx.has('punch_heavy') else 'punch')
ev.pose(f + 8, 'hurt_air'); big_hit(f + 8, (pt[0] - 6, pt[1] + 6), mx, ev, 'h', mode='rouge'); knock_fly(ev, f + 16, -70, 20, 18); ev.pose(f + 34, 'knocked_down')
hud(f + 40, 'transfer_metallix', 120, x=0.5, y=0.22, w=0.44); toast(f + 50, 'own_evan_metallix', 150)
RAGE['dur'] = f + 44 - RAGE['f']
sfx('power_down', f + 44, -2); ev.afx('glitch', f + 44, 14, intensity=0.6)
shot(f, f + 40, who=['Metallix', 'Evan'], zmin=2.0, zmax=2.4, yaw=-15, height=10, dist=320)
shot(f + 40, f + 100, who=['Evan'], zoom=(2.6, 3.2), yaw=-30, height=4, dist=300, ease='linear')
T[0] = f + 100
# the sky cracks: the red courtyard
f = T[0]
glitch(f, 20, 1.0); flash(f + 16, 6, '#ff2a4d', 1.0); sfx('thunder', f + 10, -2); sfx('explosion_electric_boom', f + 14, -6); shake(f, 40, 6)
sc['envs'][0]['to'] = f + 17
set3d('cour_red', frm=f + 18, cx=CX)
amb('alarm_storm_siren_amb', f + 18, 99999, db=-24)
music('villain_the_machine_has_become_self_aware', f + 18, f + 700, db=-17, fade_in=10, fade_out=40)
shot(f, f + 80, center=(240, 120), zoom=(1.6, 1.1), yaw=(-10, 20), height=(40, 140), dist=(360, 640), ease='linear')
mark('count_start', f + 60)
T[0] = f + 80
mx.pose(T[0], 'idle')
script(L.S13_B, group=GROUP)
f = T[0]
mx.pose(f, 'hover'); mx.move(f, f + 40, 330, 40, e='in'); sfx('rocket_launch', f, -6)
shot(f, f + 50, who=['Metallix'], zoom=2.2, yaw=20, height=(4, 60), dist=320, ease='linear')
fx('fade', f + 40, 20, mode='out', color='#000000')
END = f + 60
save('s11_cour', END)
print('hits', len(HITS), [h['label'] for h in HITS if h['body'] > 60])
