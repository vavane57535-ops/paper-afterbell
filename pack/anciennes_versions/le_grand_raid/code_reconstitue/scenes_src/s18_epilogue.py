# S18 — epilogue in #général (everything restored), the last gag, the end card and the credits.
import sys, json, glob
sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
set2d('general')
tv = tv_actor('tv_bestof')
amb('amb_room_tone_loop', 0, 99999, db=-30)
GROUP = ['Hanane', 'Sasaki', 'Darky', 'Evan', 'Erzo', 'Ashura', 'Luna', 'Ink']
POS = {'Hanane': 390, 'Sasaki': 440, 'Darky': 494, 'Evan': 552, 'Erzo': 606, 'Ashura': 658, 'Luna': 712, 'Ink': 770}
for n, x in POS.items(): mk(n, x, 'L', z=2 + (x // 50) % 3)
NPC = {}
for n, x, f in (('Kevin', 182, 'R'), ('Ines', 218, 'R'), ('Lucas', 250, 'L'), ('Raven', 156, 'R')):
    NPC[n] = mk(n, x, f, z=-2, y=207, scale=SCALE[n] * 0.86)
fx('fade', 0, 30, mode='in', color='#ffffff')
overlay(20, 100, hdp('cap_lendemain'), x=0.5, y=0.12, w=0.30, fadeIn=10, fadeOut=12)
overlay(30, 120, hdp('count_1024'), x=0.02, y=0.04, w=0.22, anchor='tl', fadeIn=8, fadeOut=10)
shot(0, 150, center=((240, 560), 172), zoom=1.55, ease='smooth')
T[0] = 150
script(L.S18_A, group=GROUP)
f = T[0]
for n in GROUP: ACTORS[n].face(f, 'L'); ACTORS[n].pose(f, 'idle')
tv.play(f, 'tv_static'); tv.play(f + 14, 'tv_bestof'); sfx('tv_static_burst_zap', f, -10)
shot(f, f + 50, center=TV_SCREEN[0:1] + (TV_SCREEN[1] - 10,), zoom=(4.0, 4.6), ease='linear')
T[0] = f + 50
script(L.S18_BESTOF, group=GROUP)
f = T[0]
toast(f - 60, 'role_erzo_staff', 130)
for a in GROUP: ACTORS[a].face(f, 'L'); ACTORS[a].pose(f, 'idle')
hold_shot(60, GROUP[:7], 'group')
# Erzo's first act as staff: ban the guy with the Metal Sonic skin (sets up the post-credits scene)
script(L.S18_RAVEN, group=GROUP)
f = T[0]
rv = NPC['Raven']
toast(f, 'ban_raven', 130)
rv.afx('glitch', f + 4, 26, intensity=0.9, dissolve=True); rv.hide(f + 30); sfx('glitch', f + 4, -6)
hold_shot(40, ['Raven'], 'close')
script(L.S18_RAVEN2, group=GROUP)
for a in GROUP: ACTORS[a].face(T[0], 'L'); ACTORS[a].pose(T[0], 'idle')
hold_shot(16, GROUP[:7], 'group')
script(L.S18_B, group=GROUP)
f = T[0]
toast(f - 40, 'link_sasaki2', 120)
glitch(f, 14, 0.9); sfx('mouse_click', f, -2); sfx('glitch', f + 2, -4); tv.play(f + 4, 'tv_red')
flash(f + 6, 4, '#ff2a4d', 0.6)
for a in GROUP: ACTORS[a].pose(f + 4, pick(ACTORS[a], 'shocked/surprised') or 'idle')
hold_shot(20, GROUP[:7], 'group')
script(L.S18_C, group=GROUP)
f = T[0]
fx('fade', f, 8, mode='out', color='#000000')
sfx('comedy_record_stop', f, -6)
music('comedy_merry_go', 0, f + 2, db=-21, fade_in=30, fade_out=3, hold=True)      # the record scratch cuts it
T[0] = f + 24
# end card + credits
E0 = T[0]
CR = json.load(open('/home/claude/work/film30/out/credits_pages.json')) if os.path.exists('/home/claude/work/film30/out/credits_pages.json') else []
f = E0 + 150
for page in CR:
    SUBS.append({'f0': f, 'f1': f + 150, 'who': '', 'text': page, 'pos': 'card', 'name': False})
    f += 160
END = max(E0 + 1620, f + 30)
music('outro_happy_boy_end_theme', E0, E0 + 1610, db=-16, fade_in=6, fade_out=40, hold=True)
music('outro_cipher', E0 + 1590, END, db=-19, fade_in=50, fade_out=60, hold=True)
overlay(E0, END - E0, hdp('end_card'), x=0.5, y=0.5, w=1.0, fadeIn=12, fadeOut=20)
shot(E0, END, center=(480, 135), zoom=1.0)
save('s18_epilogue', END)
