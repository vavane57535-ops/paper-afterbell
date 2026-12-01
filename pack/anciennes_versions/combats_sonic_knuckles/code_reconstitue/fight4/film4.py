# Sonic vs Knuckles — "Trois terrains" (v4). Fights are played with the PUPPETS (limbs posed one by one);
# still sprites / sprite animations for runs, spins and calm moments. Sonic = speed, Knuckles = strength.
import sys, json
sys.path.insert(0, '/home/claude/work/fight4')
from kit4 import *

api({'cmd': 'project.open', 'args': {'path': BASE}})   # puppet pictures come from SpriteRush itself

S = Actor('Sonic', 'Sonic', -60, face='R', z=2)
K = Actor('Knuckles', 'Knuckles', 300, face='L', z=1)
ACT = {'S': S, 'K': K}
SAND = '#d9a47a'
LAYERS = {}

def guard(act, f0, f1, a='garde', b='garde2', period=18):
    """fighting stance that breathes (still most of the time, a slow sway)"""
    f, i = f0, 0
    while f < f1:
        act.rig(f, a if i % 2 == 0 else b, 'smooth')
        f += period // 2; i += 1

def strike(att, fc, wind, hit, wind_t=4, snap=2, hold=None):
    """anticipation then a snap to the hit pose at fc (the hit pose then holds)"""
    att.hold_pose(fc - snap - wind_t, 'out')
    att.rig(fc - snap, wind, 'in')
    att.rig(fc, hit, 'step' if hold is None else 'smooth')

# ======================= SCENE 1 — CANYON =======================
def scene1():
    F0, F1 = 0, 330
    LAYERS['Canyon'] = (F0, F1 - 1)
    # Knuckles waits, arms crossed, eyes closed (idle loop)
    K.xy(0, 300, G); K.play(0, 'K Bras croises')
    snd('wind_amb2', 0, 0.5, dur=F1)
    # Sonic arrives as a blue streak, brakes
    S.xy(58, -60, G); S.play(58, 'S Course', speed=1.6)
    S.xy(72, 214, G, 'linear')
    afterimages(S, 58, 15)
    snd('dash1', 56, 0.8)
    S.play(72, 'S Dérapage'); S.xy(72, 214, G, 'out'); S.xy(86, 238, G)
    for f in range(72, 84, 3): dust(f, S.pos(f)[0] + 6, dirx=1, size=9, count=3, dur=16, color=SAND)
    sfx('skid', 72, 0.8)
    # face-off
    S.still(86, 'S Attente', 0)
    S.play(92, 'S Doigt')                         # tss tss
    K.play(104, 'K Decroise')                     # opens his eyes, uncrosses his arms
    K.play(118, 'K Poing paume')                  # fist into the palm
    sfx('punch_l', 125, 0.7)
    fx('sparks', 125, 8, K.pos(125)[0] - 12, G - 22, zs=True, size=10, count=8, color='#ffffff', gravity=0.1)
    S.rig(124, 'garde'); guard(S, 124, 152)
    K.rig(138, 'garde'); guard(K, 138, 152, period=22)
    # ---- first exchange: Sonic's speed against Knuckles' guard ----
    # jab, jab, cross — all blocked
    S.rig(150, 'jab_arme', 'in'); S.x(150, 238, 'in')
    afterimages(S, 150, 7)
    sfx('whoosh_s', 151, 0.6)
    K.hold_pose(150); K.rig(154, 'bloque', 'out')
    S.rig(156, 'jab', 'step'); S.x(156, 262)
    pt = touch(S, 156, 'gant_av', K, ov=1, label='jab 1 bloqué')
    block_fx(156, pt, S)
    S.rig(158, 'jab', 'out'); S.rig(160, 'jab_arme', 'in'); S.rig(162, 'jab', 'step'); S.hold(160)
    K.x(158, K.pos(156)[0], 'out'); K.x(162, K.pos(156)[0] + 3)
    pt = touch(S, 162, 'gant_av', K, ov=1, label='jab 2 bloqué')
    block_fx(162, pt, S)
    sfx('whoosh_s', 160, 0.5)
    S.rig(164, 'jab', 'out'); S.rig(166, 'jab_arme', 'in'); S.rig(168, 'direct', 'step'); S.hold(165)
    K.x(164, K.pos(162)[0], 'out'); K.x(168, K.pos(162)[0] + 3)
    pt = touch(S, 168, 'gant_ar', K, ov=1, label='direct bloqué')
    block_fx(168, pt, S, hs=3)
    K.x(171, K.pos(168)[0], 'out'); K.x(178, K.pos(168)[0] + 7)
    for f in (172, 175): dust(f, K.pos(f)[0] + 4, dirx=1, size=7, count=2, dur=12, color=SAND)
    # high kick to the head... Knuckles ducks under it
    S.rig(171, 'direct', 'smooth'); S.rig(175, 'pied_arme', 'in'); S.rig(180, 'pied_haut', 'out')
    S.hold(171); S.x(180, S.pos(171)[0] + 6, 'out')
    K.rig(171, 'bloque', 'out'); K.rig(177, 'accroupi', 'smooth')
    sfx('whoosh_m', 177, 0.8)
    afterimages(S, 177, 5, count=2)
    K.rig(182, 'accroupi', 'out'); K.rig(186, 'uppercut_arme', 'in')
    # ...and comes back up with an uppercut that Sonic dodges by leaning back
    S.rig(184, 'pied_haut', 'smooth'); S.rig(188, 'esquive_arriere', 'out')
    K.rig(191, 'uppercut', 'step')
    K.hold(186); K.x(191, K.pos(186)[0] - 4, 'out')
    sfx('whoosh_l', 188, 0.9); snd('wind_gust', 189, 0.5)
    afterimages(K, 188, 4, color='#ff9a7a', count=2)
    S.hold(186); S.x(191, S.pos(186)[0] - 3, 'out')
    g = miss(K, 191, S, want=3)
    print('uppercut misses by', g)
    # Sonic springs away in a spin and lands
    K.rig(196, 'uppercut', 'smooth'); K.rig(204, 'garde', 'smooth')
    S.play(194, 'S Saut boule', speed=1.2)
    x0 = S.pos(194)[0]
    S.xy(194, x0, G, 'out'); S.y(203, G - 34, 'in'); S.x(212, x0 - 52); S.y(212, G)
    S.x(203, x0 - 30, 'out')
    sfx('whoosh_m', 194, 0.5)
    S.play(212, 'S Atterrit'); sfx('land', 212, 0.7)
    dust(212, x0 - 52, dirx=0, size=9, count=4, color=SAND)
    S.rig(222, 'garde'); guard(S, 222, 236)
    guard(K, 206, 222, period=20)
    # ---- Knuckles' strength: he charges and swings a haymaker, Sonic blocks and is driven back ----
    kx = K.pos(222)[0]
    K.hold(222, 'in')
    for i, f in enumerate(range(222, 238, 3)):
        K.rig(f, 'course_a' if i % 2 == 0 else 'course_b', 'linear')
        sfx('hstep', f + 1, 0.5)
    K.x(238, kx - 34, 'out')
    K.rig(238, 'charge', 'in'); K.rig(243, 'grand_coup', 'step')
    S.rig(236, 'garde', 'out'); S.rig(240, 'bloque', 'smooth')
    sfx('whoosh_l', 241, 0.8)
    pt = touch(K, 243, 'gant_av', S, ov=2, mover='att', label='grand coup bloqué')
    hit_fx(243, pt, 'h', att=K, target=S, hs=6, ring=34, sound='smash', zp=0.18)
    sfx('block', 243, 0.8)
    S.rig(249, 'bloque', 'smooth')
    skid(S, 249, 268, S.pos(243)[0] - 44, color=SAND)
    K.rig(249, 'grand_coup', 'smooth'); K.rig(258, 'garde', 'smooth')
    K.hold(249); K.x(256, K.pos(249)[0] - 6, 'out')
    S.rig(268, 'garde', 'smooth'); guard(S, 268, 282)
    guard(K, 258, 280, period=20)
    # Sonic grins, springs over Knuckles and bounces off his head, then runs away to the right
    S.play(280, 'S Impulsion')
    sx0 = S.pos(280)[0]
    S.hold(280)
    S.play(286, 'S Saut boule', speed=1.4)
    sfx('whoosh_m', 286, 0.6)
    kx = K.pos(296)[0]
    S.xy(286, sx0, G, 'linear'); S.y(286, G, 'out')
    S.x(296, kx, 'linear'); S.y(296, G - 46, 'linear')
    # the ball lands on Knuckles' head
    K.rig(294, 'garde', 'smooth'); K.rig(297, 'touche_ventre', 'out')
    pt = touch(S, 296, None, K, ov=2, mover='att', vertical=True, label='rebond sur la tête')
    S.y(300, G - 70, 'out'); S.x(300, kx + 10)
    S.y(312, G, 'in'); S.x(312, kx + 58)
    fx('impact', 296, 7, pt[0], pt[1], behind=True, zs=True, size=18, palette='blanc', rays=10)
    fx('sparks', 296, 10, pt[0], pt[1], zs=True, size=14, count=10, color='#fff6c8', gravity=0.4)
    sfx('kick', 296, 0.8); hitstop(296, 3); cam_punch(296, 0.08, 5)
    K.afx('tint', 297, 2, color='#ffffff', amount=0.35)
    K.rig(304, 'touche_ventre', 'smooth'); K.rig(312, 'garde', 'smooth')
    S.play(312, 'S Atterrit'); sfx('land', 312, 0.6)
    S.play(318, 'S Course', speed=1.6); S.face(318, 'R')
    S.x(318, kx + 58, 'in'); S.x(334, kx + 260)
    afterimages(S, 318, 14)
    snd('dash2', 318, 0.7)
    for f in (318, 321): dust(f, kx + 54, dirx=-1, size=9, count=3, color=SAND)
    K.face(316, 'R')
    K.rig(316, 'garde', 'smooth')
    K.play(324, 'K Course', speed=1.3); K.x(324, K.pos(316)[0], 'in'); K.x(340, K.pos(316)[0] + 180)
    sfx('hstep', 325, 0.5)
    # camera
    focus(0, 56, who=lambda f: (300 - 40 * (1 - min(1, f / 56)), 150), zoom=lambda f: 1.15 + 0.85 * sstep(f / 56.0), smooth=4)
    focus(56, 92, who='SK', zmin=1.6, zmax=2.2, ahead=10)
    focus(92, 118, who='S', zoom=2.9, dx=10, ahead=4)
    focus(118, 140, who='K', zoom=2.9, dx=-10, ahead=4)
    focus(140, 330, who='SK', zmin=1.8, zmax=2.7, ahead=8)
    return F1

def sstep(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

if __name__ == '__main__':
    L = scene1()
    fx('letterbox', 0, L, size=BARS, color='#000000')
    bad = check_dirs()
    print('direction problems:', bad)
    print('facing problems:', check_facing(S, K, 140, 316)[:20])
    for h in HITS: print('hit', h['f'], h['label'], 'tip px', h['n'], 'body px', h['body'], 'dir', h['dirx'])
    cam = save(D + '/film4.srush', L, 'Sonic vs Knuckles — Trois terrains', ACT, LAYERS)
    print('saved', L)
