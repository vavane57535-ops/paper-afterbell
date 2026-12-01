# S02-S04 — #général: the best of, the alarm, the logs, the kicks, Raven, the /ban that fails, the blackout.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *

M = set2d('general')
TVX, TVY = TV_SCREEN
ALARM_X = 121
# ---- cast (feet on y=216); NPC members at the back (smaller, slightly higher, behind)
ev = mk('Evan', 552, 'L', z=3); dk = mk('Darky', 494, 'L', z=2); ss = mk('Sasaki', 440, 'L', z=4); hn = mk('Hanane', 390, 'L', z=1)
ez = mk('Erzo', 606, 'L', z=3); ash = mk('Ashura', 658, 'L', z=2); lu = mk('Luna', 712, 'L', z=1); ink = mk('Ink', 850, 'R', z=1, anim='back')
ink.no_turn = True
NPC = {}
for n, x, f in (('Kevin', 182, 'R'), ('Ines', 218, 'R'), ('Lucas', 250, 'L'), ('Raven', 156, 'R')):
    NPC[n] = mk(n, x, f, z=-2, y=207, scale=SCALE[n] * 0.86)
tv = tv_actor('tv_bestof')
GROUP = ['Hanane', 'Sasaki', 'Darky', 'Evan', 'Erzo', 'Ashura', 'Luna']

# ---- opening: the room, left to right, caption
music('chill_lobby_time', 0, 2850, db=-21, fade_in=20, fade_out=90)
amb('amb_room_tone_loop', 0, 99999, db=-30)
static(0, 8)
overlay(12, 96, hdp('cap_general'), x=0.5, y=0.12, w=0.34, fadeIn=10, fadeOut=12)
shot(0, 150, center=((300, 560), 172), zoom=1.55, ease='inout')
T[0] = 150
hold_shot(60, GROUP, 'group')
script(L.S02_A, group=GROUP)
# the best of starts: everybody turns to the TV
f = T[0]
for n in GROUP: ACTORS[n].face(f, 'L'); ACTORS[n].pose(f, 'idle')
tv.play(f, 'tv_static'); tv.play(f + 14, 'tv_bestof'); sfx('tv_static_burst_zap', f, -10); sfx('comedy_finale_hit', f + 14, -12)
shot(f, f + 60, center=(TVX, TVY - 10), zoom=(4.0, 4.6), ease='linear')
T[0] = f + 60
hold_shot(50, GROUP, 'group')
script(L.S02_BESTOF, group=GROUP)
# Ink at the back, reading the logs on the black wall
hold_shot(40, ['Ink'], 'two')
script(L.S02_B, group=GROUP)
S02_END = T[0]

# ---- S03: Sasaki and the alarm
f = T[0]
ss.face(f, 'L'); ss.play(f, 'walk')
x0 = ss.pos(f)[0]
ss.move(f, f + 100, ALARM_X + 14, e='linear')
shot(f, f + 100, who=['Sasaki'], zmin=2.4, zmax=2.4, smooth=6, omega=6)
ss.pose(f + 100, 'idle')
T[0] = f + 106
script(L.S03_A, group=GROUP)
f = T[0]
# he flies up to the button (Tails' tails) and presses it
ss.once(f, 'fly_start'); ss.play(f + ss.anim_len('fly_start'), 'fly')
ss.move(f + 4, f + 26, ALARM_X + 12, 182, e='out')
sfx('rocket_engine_loop', f, -26, dur=40, fade_out=10)
ss.once(f + 30, 'punch_gloves' if ss.has('punch_gloves') else 'point')
ss.hold_frame(f + 34, 'punch_gloves', 2) if ss.has('punch_gloves') else None
shot(f, f + 40, center=(ALARM_X + 6, 170), zoom=3.6)
fa = f + 36
sfx('alarm_school_fire_loop', fa, -9, dur=150, fade_out=8)
for k in range(0, 150, 20): fx('tint', fa + k, 10, color='#ff2030', opacity=0.28)
ss.pose(fa + 6, 'fall'); ss.move(fa + 6, fa + 22, None, G, e='in'); ss.once(fa + 22, 'land'); ss.pose(fa + 30, 'shocked')
for a in (dk, hn, ev, ez, ash, lu):
    a.pose(fa + 2, pick(a, 'shocked/startled/surprised') or 'idle')
for n in NPC.values(): n.pose(fa + 3, pick(n, 'surprised/shocked') or 'idle')
shot(fa, fa + 34, center=(470, 176), zoom=1.9)
T[0] = fa + 34
script(L.S03_B, group=GROUP)
# Evan dashes to the alarm and kicks it quiet
f = T[0]
ev.face(f, 'L'); ev.play(f, 'run_fast'); afterimages(ev, f, 14)
ev.move(f, f + 14, ALARM_X + 30, e='in'); sfx('punch_swoosh', f, -6)
ev.once(f + 14, 'jump'); ev.move(f + 14, f + 22, ALARM_X + 22, 168, e='out')
kf = f + 24
ev.hold_frame(kf - 2, 'flip_kick', 1) if ev.has('flip_kick') else ev.once(kf - 2, 'kick')
fx('sparks', kf, 12, ALARM_X, 150, size=18, count=14, color='#fff27a')
fx('impact', kf, 8, ALARM_X, 150, size=20, palette='blanc')
sfx('metal_clang', kf, -2); hitstop(kf, 4); cam_punch(kf, 0.1, 5)
ev.pose(kf + 4, 'fall'); ev.move(kf + 4, kf + 16, ALARM_X + 40, G, e='in'); ev.once(kf + 16, 'land'); ev.pose(kf + 26, 'idle')
shot(f, kf + 30, who=['Evan'], zmin=2.2, zmax=2.6, smooth=4, omega=9)
T[0] = kf + 34
for a in (dk, hn, ez, ash, lu, ss): a.pose(T[0] - 6, 'idle')
for n in NPC.values(): n.pose(T[0] - 6, 'idle')
# Evan walks back to his place while talking
ev.face(T[0], 'R'); ev.play(T[0], 'walk'); ev.move(T[0], T[0] + 70, 552, e='linear'); ev.pose(T[0] + 70, 'idle')
ss.face(T[0], 'R'); ss.play(T[0], 'walk'); ss.move(T[0], T[0] + 70, 440, e='linear'); ss.pose(T[0] + 70, 'idle')
hold_shot(72, ['Evan', 'Sasaki', 'Hanane', 'Darky'], 'group')
script(L.S03_C, group=GROUP)
# Ink turns around
f = T[0]
ink.once(f, 'turn'); ink.pose(f + ink.anim_len('turn'), 'idle'); ink.face(f + ink.anim_len('turn'), 'L')
shot(f, f + 30, center=(846, 186), zoom=3.2)
T[0] = f + 32
script(L.S03_D, group=GROUP, default_to=None)
# the kicks begin: members glitch away, notifications pile up
f = T[0]
music('comedy_investigations', 2850, f, db=-22) if f > 2850 else None
music('tension_chase_pulse', f, f + 1500, db=-20, fade_in=40, fade_out=60)
for k, (n, note) in enumerate((('Kevin', 'kick_kevin'), ('Ines', 'kick_ines'), ('Lucas', 'kick_lucas'))):
    g = f + 10 + k * 26
    a = NPC[n]
    a.afx('glitch', g, 24, intensity=0.9, dissolve=True); a.hide(g + 24)
    sfx('glitch', g, -8); toast(g, note, 150, slot=k)
for k, note in enumerate(('kick_noah', 'kick_jade', 'kick_yanis')):
    toast(f + 96 + k * 14, note, 110, slot=k)
overlay(f + 20, 150, hdp('count_612'), x=0.02, y=0.04, w=0.22, anchor='tl', fadeIn=6)
shot(f, f + 90, center=(230, 182), zoom=2.4)
hold_shot(0, GROUP)
T[0] = f + 90
for a in (ez, lu, ash, dk, ev, hn, ss): a.pose(f + 40, pick(a, 'shocked/startled/surprised') or 'idle')
hold_shot(50, GROUP, 'group')
for a in (ez, lu, ash, dk, ev, hn, ss): a.pose(T[0], 'idle')
script(L.S03_E, group=GROUP)
S03_END = T[0]

# ---- S04: the confession, Raven, the /ban
everyone = GROUP
for a in (ez, lu, ash, dk, ev, hn): a.face_to(T[0], ss)
script(L.S04_A, group=GROUP)
script(L.S04_B, group=GROUP)
overlay(T[0] - 20, 120, hdp('msg_raven'), x=0.5, y=0.26, w=0.5, pop=True)
sfx('notif_ping', T[0] - 20, -8)
rv = NPC['Raven']
rv.y(T[0], 207); hold_shot(30, ['Raven'], 'two')
ez.face_to(T[0], rv)
script(L.S04_C, group=GROUP)
script(L.S04_D, group=GROUP)
f = T[0]
overlay(f, 70, hdp('cmd_ban_typing'), x=0.5, y=0.24, w=0.52, slide='down', fadeIn=8, fadeOut=4)
sfx('keyboard_typing_slow', f, -10, dur=50)
overlay(f + 70, 110, hdp('cmd_ban_fail'), x=0.5, y=0.24, w=0.52, fadeIn=0, fadeOut=10)
sfx('error_computer_says_no', f + 70, -6)
hold_shot(80, ['Evan'], 'close')
script(L.S04_E, group=GROUP)
# the counter falls, Raven goes too
f = T[0]
overlay(f, 40, hdp('count_612'), x=0.02, y=0.04, w=0.22, anchor='tl', fadeIn=0, fadeOut=0)
overlay(f + 40, 40, hdp('count_87'), x=0.02, y=0.04, w=0.22, anchor='tl', fadeIn=0, fadeOut=0)
overlay(f + 80, 200, hdp('count_9'), x=0.02, y=0.04, w=0.22, anchor='tl', fadeIn=0, fadeOut=20)
for k in range(3): sfx('notif_pop', f + 40 * k + 2, -10)
rv.afx('glitch', f + 60, 26, intensity=0.9, dissolve=True); rv.hide(f + 86); sfx('glitch', f + 60, -6); toast(f + 60, 'kick_raven', 140)
shot(f, f + 100, center=(170, 184), zoom=2.6)
T[0] = f + 100
script("""
Erzo: ...bon c'était pas lui. {pose=look_up/idle; shot=close}
""", group=GROUP)
script(L.S04_F, group=GROUP)
# the blackout
f = T[0]
for l in sc['layers']: l['to'] = f - 1
set2d('general', frm=f, variant='red_alert')
sfx('power_cut_big_switch', f, -2); sfx('power_down', f + 2, -6)
tv.play(f, 'tv_red')
flash(f, 3, '#000000', 1.0)
music('villain_the_machine_has_become_self_aware', f + 20, f + 900, db=-20, fade_in=10, fade_out=30)
sfx('alarm_siren_loop', f + 30, -22, dur=99999, loop=True)
for a in GROUP: ACTORS[a].pose(f + 2, pick(ACTORS[a], 'shocked/startled/surprised/scared') or 'idle')
hold_shot(70, GROUP, 'wide')
script(L.S04_G, group=GROUP)
END = T[0] + 20
for a in GROUP + ['Ink']: ACTORS[a].face_to(T[0], tv)
hold_shot(20, GROUP, 'group')
mark('end')
save('s02_general', END)
