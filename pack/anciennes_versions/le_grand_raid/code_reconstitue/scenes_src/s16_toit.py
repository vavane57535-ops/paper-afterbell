# S16-S17 — the rooftop: Erzo and Hanane can't be scanned; the rescue from the recycle bin; Hanane gives the server back;
# golden Evan; everyone's final attack; /ban Metallix.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
from fight import *
set3d('toit', cx=240)
amb('amb_wind_strong_loop', 0, 99999, db=-26); amb('amb_digital_hum_loop', 0, 99999, db=-30)
music('battle_movement_proposition', 0, 3000, db=-15, fade_in=20, fade_out=40)
mx = mk('Metallix', 340, 'L', z=6, anim='hover'); mx.y(0, 196)
ez = mk('Erzo', 150, 'R', z=3); hn = mk('Hanane', 110, 'R', z=2)
ev = mk('Evan', 40, 'R', z=1); lu = mk('Luna', 6, 'R', z=1); ash = mk('Ashura', -30, 'R', z=1)
for a in (ev, lu, ash): a.pose(0, 'idle')
ez.hide(0); hn.hide(0)
shot(0, 90, center=(240, 120), zoom=(1.0, 1.4), yaw=(-60, -20), height=(200, 60), dist=(700, 460), ease='linear')
mx.move(30, 70, 340, G, e='in'); mx.pose(70, 'idle'); sfx('mech_stomp_heavy', 70, -2); dust(70, 340, 0, size=12)
# Erzo and Hanane jump onto the roof
for a, x0, f0 in ((ez, 60, 70), (hn, 20, 78)):
    a.show(f0); a.xy(f0, x0, 120); a.once(f0, 'jump' if a.has('jump') else 'rise')
    a.move(f0, f0 + 16, a.pos(f0)[0] + 90, G, e='in'); a.once(f0 + 16, 'land' if a.has('land') else 'idle'); a.pose(f0 + 26, 'guard' if a.has('guard') else 'idle')
    sfx('land', f0 + 16, -4); dust(f0 + 16, x0 + 90, 0, size=10)
shot(90, 130, who=['Erzo', 'Hanane'], zmin=2.0, zmax=2.4, yaw=(-20, -10), height=6, dist=320)
T[0] = 130
script(L.S16_A, default_to='Erzo')
# scans fail
f = T[0]
mx.pose(f, 'scan')
for k, (who, panel) in enumerate((('Erzo', 'scan_erzo_err'), ('Hanane', 'scan_hanane_err'))):
    g = f + k * 60
    hud(g, panel, 56, x=0.5, y=0.3, w=0.38, sound='error_buzz')
    overlay(g, 56, hdp('hud_reticle'), x=0.5, y=0.48, w=0.2, fadeIn=3, fadeOut=3)
    shot(g, g + 60, who=[who], zoom=3.0, yaw=-25 + 50 * k, height=6, dist=300)
T[0] = f + 120
script(L.S16_B, default_to='Metallix')
# ---- the fight: no copies possible
f = T[0]
mx.pose(f, 'idle')
music('battle_volatile_reaction', f, f + 2400, db=-14, fade_in=6, fade_out=40)
dash_to(ez, f, f + 12, mx.pos(f)[0] - 60, 'run_fast', '#ff8040')
melee(ez, mx, f + 18, 'fire_fist' if ez.has('fire_fist') else 'punch', 'h', knock=('slide', 22, 10), dfn_pose='hurt', palette='feu', body_ok=140)
shot(f, f + 30, who=['Erzo', 'Metallix'], zmin=2.4, zmax=2.8, yaw=(-30, -15), height=8, dist=300)
f += 30
mx.pose(f, 'scan'); hud(f, 'scan_erzo_err', 34, x=0.5, y=0.25, w=0.3, sound='error_buzz'); glitch(f, 8, 0.5)
f += 30
hn.face(f, 'R'); hn.once(f, 'spin_dash'); sfx('spin', f, -6)
for k in range(0, 16, 3): fx('sparks', f + k, 6, hn.pos(f)[0], G - 12, size=10, count=6, color='#fff27a', gravity=0)
hn.play(f + 16, 'spin'); hn.move(f + 16, f + 24, mx.pos(f + 16)[0] - 40, e='in'); afterimages(hn, f + 16, 10, '#fff27a')
melee(hn, mx, f + 26, 'spin', 'h', knock=('fly', 50, 30, 20, 0), dfn_pose='hurt_air', palette='electrique', sound='elec_hit', body_ok=160, contact=0)
fx('sparks', f + 26, 16, mx.pos(f + 26)[0], G - 30, size=30, count=20, color='#fff27a', gravity=0.1)
hn.once(f + 30, 'rise' if hn.has('rise') else 'idle'); hn.move(f + 30, f + 46, 180, e='out'); hn.pose(f + 46, 'idle')
shot(f, f + 40, who=['Hanane', 'Metallix'], zmin=2.2, zmax=2.6, yaw=(20, 35), height=8, dist=300)
f += 56
mx.pose(f - 10, 'idle')
# Metallix's saber: dodged
mx.face(f, 'L'); mx.once(f, 'saber_slashes' if mx.has('saber_slashes') else 'punch'); sfx('sword_slash', f + 6, -4); sfx('sword_slash', f + 14, -4)
ez.once(f + 4, 'duck_cover' if ez.has('duck_cover') else 'crouch'); ez.pose(f + 24, 'guard')
shot(f, f + 30, who=['Metallix', 'Erzo'], zmin=2.4, zmax=2.8, yaw=-10, height=4, dist=300)
f += 30
# the double hit with a full orbit during the freeze
ez.xy(f, mx.pos(f)[0] - 70, G); hn.xy(f, mx.pos(f)[0] - 110, G)
dash_to(hn, f, f + 8, mx.pos(f)[0] - 46, 'run', '#fff27a')
fc = f + 16
strike(ez, fc, 'uppercut', contact_idx(ez, 'uppercut'))
pt = touch(ez, fc, None, mx, ov=2, mover='att', label='Erzo uppercut (double)', body_ok=200)
hn.play(fc - 6, 'spin'); hn.x(fc, ez.pos(fc)[0] - 34)
big_hit(fc, pt, ez, mx, 'x', mode='noir', palette='feu', hs=40)
fx('sparks', fc, 20, pt[0], pt[1], size=36, count=26, color='#fff27a', gravity=0)
shot(f, fc, who=['Erzo', 'Metallix'], zmin=2.4, zmax=2.8, yaw=-20, height=6, dist=300)
shot(fc, fc + 40, center=(pt[0], pt[1]), zoom=(3.0, 2.6), yaw=(-80, 80), height=(4, 24), dist=300, ease='linear', smooth=0)
mx.pose(fc, 'hurt_air'); knock_fly(mx, fc + 40, 90, 60, 26, spin=540); mx.pose(fc + 66, 'knocked_down')
shot(fc + 40, fc + 80, who=['Metallix'], zmin=1.6, zmax=2.0, yaw=20, height=30, dist=380)
hn.pose(fc + 40, 'idle'); ez.pose(fc + 44, 'guard')
f = fc + 90
# ---- his answer: the whole copied arsenal
mx.once(f, 'getup' if mx.has('getup') else 'idle'); mx.pose(f + 10, 'multi_cannon' if mx.has('multi_cannon') else 'arm_cannon')
mx.afx('aura', f + 10, 80, color='#ff2a4d', size=2); sfx('charge_up_warp', f + 10, -4)
shot(f, f + 30, who=['Metallix'], zoom=3.2, yaw=25, height=6, dist=300)
f += 30
for k, tgt in enumerate((ez, hn)):
    fh = shoot(mx, f, 'arm_cannon', tgt, proj=('Ashura', 'fx_chaos_spear'), fly=8, power='h', palette='violet', knock=('slide', 30, 10), dfn_pose='hurt_air')
    tgt.pose(fh + 20, 'hurt' if tgt.has('hurt') else 'idle')
    shot(f, fh + 10, who=['Metallix', tgt.name], zmin=1.8, zmax=2.2, yaw=-20 + 30 * k, height=10, dist=340)
    f = fh + 10
beam(f, 24, mx.pos(f)[0] - 20, G - 26, mx.pos(f)[0] - ez.pos(f)[0], 180, 14, 'feu', grow=5, sound='fire_flamethrower_start')
for tgt in (ez, hn): tgt.pose(f + 10, 'down')
big_hit(f + 10, (ez.pos(f + 10)[0], G - 26), mx, ez, 'h', palette='feu')
shot(f, f + 40, who=['Metallix', 'Erzo', 'Hanane'], zmin=1.4, zmax=1.8, yaw=0, height=14, dist=360)
T[0] = f + 40
script(L.S16_C, default_to=None)
f = T[0]
mx.pose(f, 'arm_cannon_aim' if mx.has('arm_cannon_aim') else 'arm_cannon')
orb(f, 60, mx.pos(f)[0] - 26, G - 30, size=8, palette='rouge', grow=50); sfx('charge_energy_loop', f, -6, dur=60)
shot(f, f + 40, who=['Metallix'], zoom=(2.6, 3.4), yaw=30, height=6, dist=300, ease='linear')
# ---- the rescue
f += 40
ss = mk('Sasaki', -200, 'R', z=7, anim='rocket_punch', y=180, frm=0); ss.hide(0); ss.show(f - 10)
ss.move(f - 10, f + 4, mx.pos(f)[0] - 70, G, e='in'); afterimages(ss, f - 10, 14, '#4cc2ff'); sfx('rocket_flyby', f - 10, -2)
melee(ss, mx, f + 8, 'rocket_punch', 'x', knock=('fly', 60, 30, 22, 0), dfn_pose='hurt_air', mode='blanc', body_ok=200)
shot(f - 10, f + 30, who=['Sasaki', 'Metallix'], zmin=2.2, zmax=2.6, yaw=(-20, 10), height=8, dist=300, ease='linear')
mx.pose(f + 40, 'knocked_down')
FIN_F0 = f + 20
ss.pose(f + 30, 'victory' if ss.has('victory') else 'thumbs_up')
dk = mk('Darky', -70, 'R', z=3, frm=0); dk.hide(0); dk.show(f + 30); dk.afx('glitch', f + 30, 16, intensity=0.6)
ink = mk('Ink', 100, 'R', z=2, frm=0); ink.hide(0); ink.show(f + 34); ink.afx('glitch', f + 34, 16, intensity=0.6)
sfx('warp_in', f + 30, -4)
T[0] = f + 40
script(L.S17_A, default_to=None)
# ---- Ink: no role since his ban, but the old founder force is still in him. He concentrates, lifts Metallix and drags him over.
f = T[0]
ink.face(f, 'R'); ink.once(f, 'psy_concentrate'); sfx('psychic_drone', f, -8)
INK_AURA = ink.afx('aura', f + 6, 99999, color='#7ff3ff', size=2)
shot(f, f + 26, who=['Ink'], zoom=3.0, yaw=-25, height=6, dist=300)
f += 26
HOLD_F0 = f
ink.pose(f, 'psy_push_hold'); sfx('psychic_force_field', f, -4)
mx.pose(f, 'hover'); MX_AURA = mx.afx('aura', f, 99999, color='#7ff3ff', size=1)
mx.move(f, f + 40, 440, 186, e='smooth'); sfx('psychic_whoosh', f + 4, -6)
# Sasaki flies back to the group
ss.face(f, 'L'); ss.play(f, 'fly'); ss.move(f, f + 20, 330, 168, e='out'); ss.move(f + 20, f + 40, 200, G, e='in')
ss.face(f + 40, 'R'); ss.once(f + 40, 'land'); ss.pose(f + 50, 'idle')
shot(f, f + 44, who=['Ink', 'Metallix'], zmin=1.3, zmax=2.0, yaw=-10, height=14, dist=380)
T[0] = f + 44
# Erzo and Hanane get back up; Hanane walks to the robot
f = T[0]
ez.once(f, 'getup'); ez.pose(f + ez.anim_len('getup'), 'guard')
hn.pose(f, 'crouch'); hn.pose(f + 8, 'idle')
HX = 404
hn.face(f + 14, 'R'); hn.play(f + 14, 'walk', speed=0.8); hn.move(f + 14, f + 14 + int((HX - hn.pos(f)[0]) / 1.5), HX, e='linear')
fw = f + 14 + int((HX - hn.pos(f)[0]) / 1.5)
hn.pose(fw, 'idle')
shot(f, fw, who=['Hanane', 'Metallix'], zmin=1.6, zmax=2.2, yaw=(-30, -15), height=10, dist=340, ease='linear')
T[0] = fw + 4
script(L.S17_OWN, default_to=None)
# the founder takes her server back
f = T[0]
hn.face(f, 'R'); hn.once(f, 'use_emeralds'); hn.pose(f + hn.anim_len('use_emeralds'), 'power_shout')
fe = f + hn.anim_len('use_emeralds')
flash(fe - 4, 6, '#fff27a', 0.8); sfx('power_up_boost', fe - 4, -4)
for k in range(0, 44, 3):
    beam(fe + k, 3, hn.pos(fe)[0] + 12, G - 28, mx.pos(fe)[0] - hn.pos(fe)[0] - 18, 0, 3 + (k % 2), 'electrique', grow=0, muzzle=False, sound=None)
    fx('sparks', fe + k, 8, mx.pos(fe)[0] - 4, mx.pos(fe)[1] - 24, size=14, count=5, color='#fff27a', gravity=0)
sfx('elec_arc_sustained', fe, -6, dur=50, fade_out=10); sfx('elec_mad_voltage', fe + 6, -8)
mx.afx('glitch', fe + 4, 40, intensity=0.6); mx.afx('tint', fe, 44, color='#fff27a', amount=0.35)
toast(fe + 24, 'own_metallix_hanane', 160); sfx('ui_confirm', fe + 24, -4)
shot(f, fe + 24, who=['Hanane', 'Metallix'], zoom=2.2, yaw=20, height=8, dist=320)
shot(fe + 24, fe + 50, who=['Metallix'], zoom=3.2, yaw=-15, height=6, dist=300)
T[0] = fe + 50
hn.pose(T[0], 'idle')
script(L.S17_OWN2, default_to=None)
# Evan runs up to her
f = T[0]
ev.face(f, 'R'); ev.play(f, 'run'); ev.move(f, f + 34, 360, e='out'); ev.pose(f + 34, 'idle')
hn.face(f + 30, 'L')
hold_shot(36, ['Hanane', 'Evan'], 'two', yaw=-10, height=8, dist=320)
script(L.S17_B, default_to='Evan')
# the ownership comes back: golden Evan
f = T[0]
music('finale_heroic_age', FIN_F0, f + 30, db=-14, fade_in=10, fade_out=20)
toast(f, 'own_back_evan', 140); sfx('ui_confirm', f, -4)
gold = mk('EvanGold', ev.pos(f)[0], 'R', z=4, frm=0); gold.hide(0)
flash(f + 20, 10, '#ffe14d', 1.0); sfx('power_up_boost', f + 20, 0); shake(f + 20, 20, 4)
ev.hide(f + 22); gold.show(f + 22); gold.pose(f + 22, 'idle'); GOLD_AURA = gold.afx('aura', f + 22, 99999, color='#ffe14d', size=2)
for k in range(0, 60, 4): fx('sparks', f + 22 + k, 10, gold.pos(f)[0], G - 24, size=20, count=6, color='#ffe14d', gravity=-0.4)
shot(f, f + 70, who=['EvanGold'], zoom=(2.4, 3.2), yaw=(-40, -10), height=(2, 10), dist=300, ease='linear')
GOLD_F = f
T[0] = f + 70
ALIAS['EvanGold'] = 'Evan'
script(L.S17_C.replace('Evan:', 'EvanGold:'), default_to='Metallix')
hn.face(T[0], 'R')
script(L.S17_BREAK, default_to=None)
# ---- Metallix uses Ink's own power against him: the hold breaks, everyone is thrown back
f = T[0]
MX_AURA['dur'] = f - MX_AURA['f']; INK_AURA['dur'] = f + 2 - INK_AURA['f']
sfx('psychic_hum_loop', HOLD_F0, -16, dur=f - HOLD_F0, fade_out=6, loop=True)
mx.once(f, 'roar'); MX_RED = mx.afx('aura', f, 99999, color='#ff2a4d', size=2)
flash(f, 6, '#ff2a4d', 0.7); sfx('psychic_whoosh', f, -2); sfx('explosion_electric_boom', f + 2, -4); shake(f, 24, 8)
fx('shockwave', f, 22, mx.pos(f)[0], mx.pos(f)[1] - 20, size=260, flat=0.35, color='#ff9aa8', thickness=4)
cam_punch(f, 0.3, 8)
ink.pose(f + 2, 'hurt'); knock_fly(ink, f + 4, -50, 20, 18); ink.pose(f + 22, 'block')
knock_fly(hn, f + 4, -150, 26, 20); hn.pose(f + 2, 'hurt'); hn.pose(f + 24, 'idle')
gold.pose(f + 2, 'idle'); knock_slide(gold, f + 4, -34, 12)
ez.pose(f + 2, 'hurt'); knock_slide(ez, f + 4, -30, 12); ez.pose(f + 18, 'guard')
mx.move(f + 8, f + 20, mx.pos(f)[0], G, e='in'); mx.pose(f + 20, 'idle_glare'); sfx('mech_stomp_heavy', f + 20, -2); dust(f + 20, mx.pos(f)[0], 0, size=12)
shot(f, f + 30, center=(mx.pos(f)[0] - 120, 140), zoom=1.3, yaw=0, height=40, dist=460)
T[0] = f + 30
script(L.S17_DUEL, default_to=None)

# ================= THE DUEL: golden Evan vs Metallix =================
# 1. two spin balls collide
f = T[0]
gold.face(f, 'R'); mx.face(f, 'L')
gx, mxx = gold.pos(f)[0], mx.pos(f)[0]
gold.play(f, 'spin_dash'); mx.play(f, 'spin_charge'); sfx('spin', f, -6); sfx('spin', f + 3, -8)
for k in range(0, 14, 3):
    dust(f + k, gx - 6, -1, size=8, count=2); dust(f + k, mxx + 6, 1, size=8, count=2)
shot(f, f + 14, center=((gx + mxx) / 2, 150), zoom=1.9, yaw=-20, height=8, dist=360)
f += 14
mid = (gx + mxx) / 2
gold.play(f, 'spin'); gold.move(f, f + 8, mid - 13, e='in'); afterimages(gold, f, 8, '#ffe14d')
mx.play(f, 'spin'); mx.move(f, f + 8, mid + 13, e='in'); afterimages(mx, f, 8, '#ff2a4d')
sfx('punch_swoosh', f, -6)
shot(f, f + 8, center=(mid, 160), zoom=2.4, yaw=-10, height=6, dist=320)
fc = f + 8
pt = (mid, G - 14)
big_hit(fc, pt, gold, mx, 'x', mode='noir', palette='feu', hs=16)
fx('shockwave', fc, 18, mid, G - 1, behind=True, size=110, flat=0.22, color='#fff2d8', thickness=4)
shot(fc, fc + 30, center=pt, zoom=(3.2, 2.6), yaw=(-70, 70), height=(4, 20), dist=300, ease='linear', smooth=0)
knock_fly(gold, fc + 16, -60, 26, 18, land=True); knock_fly(mx, fc + 16, 60, 26, 18, land=True)
gold.once(fc + 34, 'land'); gold.pose(fc + 34 + gold.anim_len('land'), 'idle_2')
mx.pose(fc + 34, 'idle_glare')
shot(fc + 30, fc + 48, who=['EvanGold', 'Metallix'], zmin=1.7, zmax=2.2, yaw=10, height=10, dist=360)
T[0] = fc + 48
# 2. the saber: Evan jumps over it and kicks him from behind
f = T[0]
mx.face(f, 'L'); mx.once(f, 'saber_slashes'); sfx('sword_slash', f + 3, -4); sfx('sword_slash', f + 9, -4)
gx, mxx = gold.pos(f)[0], mx.pos(f)[0]
gold.once(f + 2, 'jump'); sfx('whoosh_l1', f + 2, -8)
gold.x(f + 2, gx, 'linear'); gold.x(f + 20, mxx + 46, 'linear')
gold.y(f + 2, G, 'out'); gold.y(f + 11, G - 64, 'in'); gold.y(f + 20, G)
afterimages(gold, f + 2, 18, '#ffe14d')
gold.once(f + 20, 'land'); gold.face(f + 20, 'R')
shot(f, f + 22, center=((gx + mxx + 46) / 2, 140), zoom=1.7, yaw=-15, height=10, dist=360)
f += 26
mx.pose(f - 2, 'idle'); mx.face(f, 'R')
melee(gold, mx, f + 10, 'flip_kick', 'h', knock=('slide', 46, 12), dfn_pose='hurt', palette='feu', body_ok=200)
shot(f, f + 30, who=['EvanGold', 'Metallix'], zmin=2.2, zmax=2.6, yaw=25, height=8, dist=300)
T[0] = f + 30
gold.pose(T[0] - 4, 'idle_2'); mx.pose(T[0], 'idle_glare')
# 3. the copied chaos spears: Evan spins straight through them
f = T[0]
mx.face(f, 'R'); gold.face(f, 'L')
gold.once(f, 'golden_tornado'); sfx('charge_up', f, -6)
gold.play(f + 10, 'golden_tornado_loop')
for k in range(3):
    fh = shoot(mx, f + 4 + k * 12, 'arm_cannon', gold, proj=('Ashura', 'fx_chaos_spear'), fly=6, power='m', palette='violet', knock=None, dfn_pose=None, sound='laser_large')
    fx('sparks', fh, 12, gold.pos(fh)[0], G - 20, size=22, count=10, color='#ffe14d', gravity=0)
shot(f, f + 46, who=['Metallix', 'EvanGold'], zmin=1.8, zmax=2.3, yaw=-25, height=10, dist=340)
f += 46
gx = gold.pos(f)[0]; mxx = mx.pos(f)[0]
gold.move(f, f + 12, mxx + 34, e='in'); afterimages(gold, f, 12, '#ffe14d'); sfx('fire_whoosh', f, -6)
mx.pose(f, 'idle')
fc = f + 16
gold.face(fc - 4, 'L')
strike(gold, fc, 'uppercut', 0)
pt = touch(gold, fc, None, mx, ov=2, mover='att', label='gold uppercut', body_ok=220)
big_hit(fc, pt, gold, mx, 'h', palette='feu')
mx.pose(fc, 'hurt_air'); mx.move(fc + 8, fc + 26, mxx - 6, G - 112, e='out')
shot(f, fc + 8, who=['EvanGold', 'Metallix'], zmin=2.2, zmax=2.6, yaw=-20, height=6, dist=300)
shot(fc + 8, fc + 26, center=(mxx, 120), zoom=1.6, yaw=-5, height=-10, dist=380)
T[0] = fc + 26
# 4. in the air: Evan rockets up to him and smashes him into the roof
f = T[0]
mx.pose(f, 'hurt_air')
gold.once(f, 'boost_up'); sfx('power_up_boost', f, -6)
gold.move(f, f + 10, mx.pos(f)[0] + 4, G - 96, e='in'); afterimages(gold, f, 10, '#ffe14d')
fc = f + 10
pt = (mx.pos(fc)[0], mx.pos(fc)[1] - 18)
big_hit(fc, pt, gold, mx, 'x', mode='blanc', palette='feu', hs=14)
shot(f, fc, center=(mx.pos(f)[0], 100), zoom=2.0, yaw=10, height=-30, dist=360)
shot(fc, fc + 30, center=pt, zoom=(3.0, 2.4), yaw=(60, -60), height=(-20, 10), dist=300, ease='linear', smooth=0)
gold.play(fc + 14, 'corkscrew'); sfx('spin', fc + 14, -6)
mx.pose(fc + 14, 'hurt_air'); mx.move(fc + 16, fc + 26, mx.pos(fc)[0] + 10, G, e='in'); mx.rot(fc + 16, 0); mx.rot(fc + 26, 0)
fg = fc + 26
mx.pose(fg, 'knocked_down')
fx('shockwave', fg, 20, mx.pos(fg)[0], G - 1, behind=True, size=140, flat=0.22, color='#fff2d8', thickness=4)
dust(fg, mx.pos(fg)[0], 0, size=12, count=5, dur=24); dust(fg + 2, mx.pos(fg)[0] - 20, -1, size=12, count=5); dust(fg + 2, mx.pos(fg)[0] + 20, 1, size=12, count=5)
sfx('smash', fg, -1); sfx('boom', fg, -3); shake(fg, 24, 9); cam_punch(fg, 0.3, 8); flash(fg, 3, '#ffffff', 0.5)
gold.play(fg - 2, 'fall'); gold.move(fg - 2, fg + 14, mx.pos(fg)[0] - 44, G, e='in')
gold.once(fg + 14, 'land'); gold.face(fg + 14, 'R'); gold.pose(fg + 14 + gold.anim_len('land'), 'idle')
shot(fc + 30, fg + 34, center=(mx.pos(fg)[0] - 10, 150), zoom=1.6, yaw=-30, height=30, dist=420)
T[0] = fg + 34
# 5. "chaos and fire": the copied combined beam. Evan, curled up, drills into it... and is pushed back
f = T[0]
mx.pose(f, 'damaged'); sfx('elec_spark_tesla', f + 6, -10)
shot(f, f + 30, who=['Metallix'], zoom=2.8, yaw=20, height=4, dist=300)
T[0] = f + 30
mx.pose(T[0], 'idle_glare')
script(L.S17_BEAM, default_to=None)
f = T[0]
mx.face(f, 'L'); mx.pose(f, 'arm_cannon_aim'); sfx('charge_up_warp', f, -4)
orb(f, 14, mx.pos(f)[0] - 22, G - 27, size=6, palette='violet', grow=14)
gold.face(f, 'R'); gold.play(f, 'spin_dash'); sfx('spin', f, -6)
B0 = f + 14
mz = mx.pos(B0)[0] - 22
g0 = gold.pos(B0)[0]
gold.play(B0, 'spin')
BEAM_END = [None]
def beam_frames(f0, f1):
    for k in range(f0, f1, 2):
        gxk = gold.pos(k)[0] + 10
        ln = max(4, mz - gxk)
        beam(k, 3, mz, G - 27, ln, 180, 15, 'violet', grow=0, muzzle=(k == f0), sound=None)
        beam(k, 3, mz, G - 27, ln, 180, 7, 'feu', grow=0, muzzle=False, sound=None)
        fx('sparks', k, 8, gxk, G - 22, size=16, count=5, color='#ffd27a', gravity=0)
sfx('laser_large', B0, -2); sfx('beam_sustained_whine', B0, -8, dur=900, fade_out=10, loop=True)
# he gets 30 px closer, then is pushed back
gold.move(B0, B0 + 60, g0 + 30, e='smooth')
gold.move(B0 + 60, B0 + 150, g0 - 40, e='smooth')
T[0] = B0
shot(B0, B0 + 40, center=((g0 + mz) / 2, 160), zoom=1.8, yaw=-20, height=8, dist=360)
T[0] = B0 + 40
script(L.S17_PUSH, default_to=None)
# the roles come back
f = T[0]
for k, (n, img, col) in enumerate((('Ashura', 'role_ashura_back', '#ff3b3b'), ('Luna', 'role_luna_back', '#ff8a1a'), ('Ink', 'role_ink_back', '#7ff3ff'))):
    toast(f + k * 10, img, 150, slot=k); sfx('ui_confirm', f + k * 10, -8)
    ACTORS[n].afx('aura', f + k * 10, 99999, color=col, size=2)
ash.face(f, 'R'); lu.face(f, 'R'); ink.face(f, 'R')
# Sasaki takes off (he will come back from the other side)
ss.face(f, 'R'); ss.once(f + 4, 'fly_start'); nfs = ss.anim_len('fly_start')
ss.play(f + 4 + nfs, 'fly'); sfx('rocket_engine_loop', f + 4, -16, dur=40, fade_out=10)
ss.move(f + 4 + nfs, f + 34 + nfs, ss.pos(f)[0] + 40, -80, e='in'); ss.hide(f + 34 + nfs)
ash.once(f, 'power_up_start'); ash.play(f + ash.anim_len('power_up_start'), 'power_up'); sfx('charge_up', f, -6)
lu.play(f + 10, 'power_up'); sfx('fire_whoosh', f + 10, -6)
ink.once(f + 20, 'psy_aura_guard'); sfx('psychic_force_field', f + 20, -8)
shot(f, f + 24, who=['Ashura'], zoom=2.8, yaw=-30, height=4, dist=300)
shot(f + 24, f + 48, who=['Luna'], zoom=2.8, yaw=30, height=4, dist=300)
T[0] = f + 48
script(L.S17_COMBO, default_to=None)
# ---- everyone's attack
f = T[0]
# Ashura: Chaos Control behind him, the spear point-blank into his back
ax0 = ash.pos(f)[0]
ash.once(f, 'teleport_out'); sfx('teleport', f, -6); ash.hide(f + ash.anim_len('teleport_out'))
ga = f + ash.anim_len('teleport_out') + 4
ash.x(ga - 1, ax0, 'step'); ash.x(ga, mx.pos(ga)[0] + 52, 'linear'); ash.face(ga, 'L'); ash.show(ga)
ash.play(ga, 'teleport_in', 1, 'once'); sfx('teleport', ga, -6)
# Luna's fireball flies high over Evan
fl = ga
fh1 = shoot(lu, fl, 'fire_throw', mx, proj=('Luna', 'fx_fireball_shot'), fly=12, power='h', palette='feu', sound='fire_fireball', knock=None, dfn_pose='hurt', y_off=-40)
fh2 = shoot(ash, ga + 8, 'chaos_spear', mx, proj=('Ashura', 'fx_chaos_spear'), fly=4, power='h', palette='violet', knock=None, dfn_pose='hurt')
BEAM_END[0] = max(fh1, fh2)
gb = fh2 + 10
ash.once(gb, 'teleport_out'); sfx('teleport', gb, -8); nto = ash.anim_len('teleport_out'); ash.hide(gb + nto)
ash.x(gb + nto + 5, ash.pos(gb)[0], 'step'); ash.x(gb + nto + 6, ax0, 'linear'); ash.face(gb + nto + 6, 'R')
ash.show(gb + nto + 6); ash.play(gb + nto + 6, 'teleport_in', 1, 'once'); ash.pose(gb + nto + 6 + ash.anim_len('teleport_in') - 2, 'idle')
shot(f, ga + 6, who=['Ashura'], zoom=2.6, yaw=-20, height=6, dist=300)
shot(ga + 6, BEAM_END[0] + 10, who=['Metallix', 'Ashura'], zmin=2.0, zmax=2.4, yaw=15, height=6, dist=320)
fb = BEAM_END[0]
beam_frames(B0, fb)
sfx('power_down', fb, -6)
fx('explosion', fb, 18, mz, G - 27, size=34, palette='violet'); sfx('explosion_electric_boom', fb, -4)
mx.pose(fb, 'hurt'); flash(fb, 4, '#ffffff', 0.6)
gold.move(fb, fb + 2, gold.pos(fb)[0], e='linear')
T[0] = BEAM_END[0] + 10
# Ink, Darky, Sasaki, then Erzo and Hanane from above
f = T[0]
ink.once(f, 'psy_push'); sfx('psychic_whoosh', f + 4, -4)
fx('shockwave', f + 6, 14, mx.pos(f)[0], G - 30, size=60, flat=0.6, color='#7ff3ff', thickness=4)
hit_fx(f + 6, (mx.pos(f)[0] - 4, G - 30), 'm', ink, mx, palette='electrique')
shot(f, f + 16, who=['Ink'], zoom=2.6, yaw=-25, height=6, dist=300)
f += 16
dk.face(f, 'R')
fh = shoot(dk, f, 'punch', mx, proj=('Darky', 'spike_ball'), fly=12, power='m', palette='feu', knock=None, dfn_pose='hurt', sound='rocket_launch', y_off=-46)
shot(f, fh + 6, who=['Darky', 'Metallix'], zmin=1.4, zmax=2.0, yaw=10, height=10, dist=360)
f = fh + 6
ss.show(f); ss.face(f, 'L'); ss.xy(f, mx.pos(f)[0] + 140, 120); ss.play(f, 'fly_side')
ss.move(f, f + 10, mx.pos(f)[0] + 40, G - 12, e='in'); afterimages(ss, f, 10, '#4cc2ff')
melee(ss, mx, f + 14, 'rocket_punch', 'h', knock=None, dfn_pose='hurt', palette='blanc', body_ok=220)
ss.move(f + 22, f + 40, mx.pos(f)[0] + 150, -70, e='out'); ss.play(f + 22, 'fly'); ss.hide(f + 40)
shot(f, f + 26, who=['Sasaki', 'Metallix'], zmin=2.0, zmax=2.4, yaw=30, height=8, dist=320)
f += 26
for a in (ez, hn): a.face(f, 'R')
ez.once(f, 'rocket_jump'); hn.play(f + 2, 'spin'); sfx('fire_whoosh', f, -6); sfx('spin', f + 2, -6)
ez.move(f + 6, f + 18, mx.pos(f)[0] - 6, G - 90, e='out'); hn.move(f + 4, f + 18, mx.pos(f)[0] + 8, G - 100, e='out')
ez.play(f + 18, 'drill_dive'); ez.move(f + 18, f + 26, mx.pos(f)[0] - 4, G - 30, e='in')
hn.move(f + 18, f + 26, mx.pos(f)[0] + 4, G - 34, e='in')
fc = f + 26
big_hit(fc, (mx.pos(fc)[0], G - 36), ez, mx, 'x', mode='noir', palette='feu', hs=12)
fx('sparks', fc, 18, mx.pos(fc)[0], G - 36, size=34, count=24, color='#fff27a', gravity=0)
mx.pose(fc, 'damaged')
ez.move(fc + 12, fc + 24, mx.pos(fc)[0] - 90, G, e='in'); ez.once(fc + 24, 'land'); ez.pose(fc + 24 + ez.anim_len('land'), 'guard')
hn.move(fc + 12, fc + 24, mx.pos(fc)[0] - 130, G, e='in'); hn.pose(fc + 24, 'idle')
shot(f, fc, center=(mx.pos(f)[0], 130), zoom=1.8, yaw=-10, height=-20, dist=360)
shot(fc, fc + 28, center=(mx.pos(fc)[0], G - 40), zoom=(3.0, 2.5), yaw=(-50, 40), height=(6, 16), dist=300, ease='linear', smooth=0)
T[0] = fc + 28
# ---- golden Evan goes through him
f = T[0]
MX_RED['dur'] = f + 10 - MX_RED['f']
gold.face(f, 'R'); gold.pose(f, 'idle'); gold.once(f + 2, 'spin_dash'); sfx('charge_up', f, -2)
for k in range(0, 24, 3): dust(f + k, gold.pos(f)[0] - 8, -1, size=9, count=3)
shot(f, f + 24, who=['EvanGold'], zoom=3.4, yaw=-35, height=4, dist=300)
f += 24
gold.play(f, 'boost_blast'); gold.move(f, f + 10, mx.pos(f)[0] - 60, mx.pos(f)[1], e='in'); afterimages(gold, f, 14, '#ffe14d')
fc = f + 14
mx.pose(fc - 4, 'hurt_air')
pt = (mx.pos(fc)[0] - 6, mx.pos(fc)[1] - 30)
gold.x(fc, mx.pos(fc)[0] - 40)
big_hit(fc, pt, gold, mx, 'x', mode='blanc', palette='feu', frames=4, hs=48)
shot(f, fc, who=['EvanGold', 'Metallix'], zmin=2.4, zmax=2.8, yaw=-15, height=6, dist=300)
shot(fc, fc + 48, center=pt, zoom=(3.4, 2.8), yaw=(-90, 90), height=(6, 30), dist=300, ease='linear', smooth=0)
gold.move(fc + 48, fc + 60, mx.pos(fc)[0] + 120, G, e='out'); gold.pose(fc + 60, 'idle'); gold.face(fc + 62, 'L')
explosion(fc + 50, mx.pos(fc)[0], mx.pos(fc)[1] - 20, size=110)
fx('explosion', fc + 56, 50, mx.pos(fc)[0], G - 30, size=150, palette='blanc')
mx.pose(fc + 50, 'damaged'); mx.move(fc + 50, fc + 70, mx.pos(fc)[0], G, e='in')
shot(fc + 48, fc + 100, center=(mx.pos(fc)[0], 150), zoom=1.4, yaw=-30, height=60, dist=520)
music('battle_maximum_overdrive', GOLD_F + 20, fc + 60, db=-14, fade_in=4, fade_out=24)
T[0] = fc + 100
FINAL_HIT = fc
# /ban
f = T[0]
music('finale_heroic_age', f - 40, f + 900, db=-13, fade_in=30, fade_out=60, offset=40)
overlay(f, 60, hdp('cmd_ban_typing'), x=0.5, y=0.24, w=0.52, slide='down', fadeIn=8, fadeOut=0)
sfx('keyboard_typing_slow', f, -10, dur=50)
overlay(f + 60, 46, hdp('cmd_ban_ok'), x=0.5, y=0.24, w=0.52, fadeIn=0, fadeOut=10)
sfx('ui_confirm', f + 60, -4)
blip('Evan', f + 10); sub('Evan', '/ban Metallix', f + 10, f + 60)
shot(f, f + 60, who=['EvanGold'], zoom=3.2, yaw=20, height=8, dist=300)
mark('count_end', f + 60)
toast(f + 70, 'ban_metallix', 150)
shot(f + 60, f + 100, who=['Metallix'], zoom=3.0, yaw=-10, height=6, dist=300)
T[0] = f + 100
script(L.S17_D, default_to=None)
f = T[0]
mx.afx('glitch', f, 60, intensity=1.0, dissolve=True); mx.hide(f + 60)
sfx('glitch_corruption_long', f, -2); sfx('villain_cyber_laugh', f + 4, -14)
shot(f, f + 70, who=['Metallix'], zoom=(3.0, 2.4), yaw=(0, 30), height=8, dist=300, ease='linear')
fx('fade', f + 70, 30, mode='out', color='#ffffff')
sfx('power_up_boost', f + 70, -8)
END = f + 100
GOLD_AURA['dur'] = END - GOLD_AURA['f']
save('s16_toit', END)
print('hits', len(HITS))
