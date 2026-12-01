# SONIC vs KNUCKLES — v5 "Le vrai combat": sprites only, 3D sets (the camera turns around the fighters,
# low and high angles), several shots per exchange, heavy hits (impact frames, hit-stop, punch-in, shake,
# ground rings), every strike placed on the real pixels, every effect pointing the right way.
import sys, json, math
sys.path.insert(0, '/home/claude/work/fight5')
from kit5 import *

S = Actor('Sonic', 'Sonic', -200, face='R', z=2)
K = Actor('Knuckles', 'Knuckles', 330, face='L', z=1)
ACT = {'S': S, 'K': K}
SAND, STONE = '#d9a47a', '#9aa4c0'
SBLUE, KRED = '#8fd8ff', '#ff8a6a'
ENVS = {}
EXEMPT = []          # moments when they do not face each other on purpose

def zip_out(act, f, color=SBLUE):
    """vanishes at full speed: afterimage, a ring, a whoosh"""
    act.hold(f)
    x, y = act.pos(f)
    afterimages(act, f - 3, 4, color=color, count=3, gap=1, opacity=0.6)
    act.op(f, 0)
    fx('shockwave', f, 6, x, y - 16, zs=True, size=24, flat=0.9, color='#ffffff', thickness=1)
    sfx('whoosh_s', f, 0.6)
def zip_in(act, f, x, face, color=SBLUE):
    act.T['x'].set(f - 1, act.pos(f - 1)[0], 'step')
    act.xy(f, x, G); act.op(f, 1); act.face(f, face)
    act.afx('tint', f, 2, color=color, amount=0.6)
    fx('shockwave', f, 6, x, G - 16, zs=True, size=20, flat=0.9, color='#ffffff', thickness=1)

def rock(f, x, y, vx, h, life, k=0, z=3, spin=360, scale=0.6, land=G):
    a = Actor('roche', 'Décor', x, y, z=z, frm=f, to=f + life)
    a.play(f, 'E Roche %d' % (k % 5)); a.T['scale'].k.clear(); a.scale(f, scale, 'step')
    a.xy(f, x, y, 'out'); a.y(f + life // 2, y - h, 'in'); a.y(f + life, land)
    a.x(f, x, 'linear'); a.x(f + life, x + vx * life)
    a.rot(f, 0, 'linear'); a.rot(f + life, spin)
    return a
def debris(f, x, n=7, power=1.0, k0=0):
    for i in range(n):
        rock(f, x + (i - n / 2) * 3, G - 3, (i - n / 2) * 1.4 * power, (24 + (i * 11) % 30) * power, 18 + (i * 7) % 12, k=i + k0)

def crater(f, x, to=None):
    a = Actor('cratère', 'Décor', x, G + 3, z=0, frm=f, to=to)
    a.play(f, 'E Cratère')
    return a

# ============================== PART 1 — THE CANYON ==============================
def part1():
    F1 = 690
    ENVS['Canyon'] = (0, F1 - 1)
    snd('wind_amb2', 0, 0.5, dur=F1)
    # ---- establishing shot: crane down around the arena, Knuckles waits
    K.xy(0, 330, G); K.play(0, 'K Bras croises')
    S.op(0, 0)
    fx('fade', 0, 22, mode='in', color='#000000')
    fx('text', 18, 40, x=240, y=78, text='SONIC  vs  KNUCKLES', size=22, color='#ffffff', outline='#1c1930', pop=True)
    shot(0, 64, who=(330, G - 30), zoom=(1.3, 2.0), yaw=(-75, -22), height=(120, 46), dist=(620, 380), smooth=2, omega=12)
    # ---- low angle on Knuckles: he opens his eyes
    K.play(68, 'K Decroise'); K.play(82, 'K Garde')
    sfx('whoosh_s', 70, 0.4)
    shot(64, 88, who='K', zoom=3.4, yaw=(22, 12), height=5, dist=300, dx=-6, smooth=2)
    # ---- Sonic arrives as a blue blur and brakes
    S.op(88, 1); S.xy(88, -160, G, 'linear'); S.play(88, 'S Course', speed=1.8)
    S.x(106, 252)
    afterimages(S, 88, 18, count=4)
    expect_dir(fx('speedlines', 88, 18, mode='h', density=18, color='#ffffff', opacity=0.5, dir='-1'), -1, 'Sonic court vers la droite')
    snd('dash1', 86, 0.8)
    for f in range(90, 106, 3): dust(f, S.pos(f)[0] - 10, dirx=-1, size=8, count=3, color=SAND)
    S.play(106, 'S Dérapage'); S.x(106, 252, 'out'); S.x(120, 274)
    for f in range(106, 118, 3): dust(f, S.pos(f)[0] + 8, dirx=1, size=10, count=3, color=SAND)
    sfx('skid', 106, 0.8)
    shot(88, 106, who='S', zoom=2.4, yaw=(58, 40), height=20, dist=300, ahead=8, smooth=2, omega=14)
    shot(106, 122, who='SK', zmin=2.0, zmax=2.4, yaw=(40, 0), height=(20, 32), blend=True, omega=10)
    # ---- face-off: the finger wag... and the fist in the palm
    S.still(120, 'S Attente', 0); S.play(126, 'S Doigt')
    shot(122, 160, who='SK', zmin=2.2, zmax=2.6, yaw=(0, 6), height=34)
    K.play(164, 'K Poing paume')
    palm = 170
    fist = (K.pos(palm)[0] - 13, G - 17)
    fx('sparks', palm, 10, fist[0], fist[1], zs=True, size=14, count=12, color='#ffffff', gravity=0.05)
    fx('shockwave', palm, 10, fist[0], fist[1], zs=True, size=22, flat=0.9, color='#ffffff', thickness=2)
    fx('shockwave', palm, 14, K.pos(palm)[0], G - 1, behind=True, zs=True, size=40, flat=0.22, color='#ffd8b0', thickness=2)
    dust(palm + 1, K.pos(palm)[0], dirx=0, size=10, count=5, color=SAND)
    sfx('punch_m', palm, 0.9); snd('boom_low', palm, 0.35); fx('shake', palm, 8, intensity=2)
    S.play(158, 'S Garde'); K.play(182, 'K Garde')
    shot(160, 186, who='K', zoom=3.2, yaw=(-32, -24), height=8, dist=300, dx=-8)
    # ---- over the shoulder of Sonic, the tension
    snd('wind_gust', 188, 0.5)
    shot(186, 210, who='SK', zoom=(2.5, 2.8), yaw=38, height=26)

    # ---- CLASH 1: they rush at each other, fist against fist; time stops, the camera turns around them
    S.play(210, 'S Course', speed=1.8); S.x(210, S.pos(210)[0], 'in')
    K.play(212, 'K Course', speed=1.5); K.x(212, K.pos(212)[0], 'in')
    snd('dash2', 210, 0.7); sfx('hstep', 214, 0.5); sfx('hstep', 219, 0.5)
    cf = 228
    strike(S, cf, 'S Coup elan', 2, speed=1.3)
    strike(K, cf, 'K Fente', 2, speed=1.2)
    K.x(cf, 318)
    S.x(cf, 290)
    pt = touch(S, cf, (-26, -14), K, ov=2, mover='att', label='poing contre poing')
    sfx('whoosh_l', cf - 3, 0.8)
    big_hit(cf, pt, S, K, 'x', hs=20, frames=3, mode='noir')
    fx('shockwave', cf + 3, 18, pt[0], G - 2, behind=True, zs=True, size=150, flat=0.2, color='#ffe2b8', thickness=3)
    debris(cf + 2, pt[0], 9, 1.3)
    snd('rumble', cf, 0.5, dur=24)
    for f in range(cf + 3, cf + 20, 4):
        fx('sparks', f, 8, pt[0], pt[1], zs=True, size=18, count=10, color='#fff6c8', gravity=0.1)
    # blown apart on their feet
    S.play(cf + 20, 'S Dérapage'); knock_slide(S, cf + 20, -42, 16, color=SAND)
    K.play(cf + 20, 'K Derapage'); knock_slide(K, cf + 20, 34, 18, color=SAND)
    S.play(cf + 38, 'S Garde'); K.play(cf + 40, 'K Garde')
    shot(210, cf, who='SK', zmin=1.9, zmax=2.3, yaw=(10, 0), height=22, ahead=6, omega=10)
    shot(cf, cf + 20, who=pt, zoom=(3.0, 2.7), yaw=(-28, 42), height=(14, 22), dist=300, ease='linear', smooth=0, omega=30)
    shot(cf + 20, 270, who='SK', zmin=1.9, zmax=2.3, yaw=0, height=30)

    # ---- EXCHANGE: Knuckles pushes, Sonic's guard holds... then Sonic's speed
    j = 280
    strike(K, j, 'K Jab', 3, speed=1.1)
    K.x(272, K.pos(272)[0], 'out'); K.x(j, K.pos(272)[0] - 20)
    S.play(274, 'S Bloque'); S.hold_frame(j, 'S Bloque', 2)
    pt = touch(K, j, (-24, -12), S, ov=1, mover='att', label='jab bloqué')
    block_fx(j, pt, K, hs=3)
    knock_slide(S, j + 3, -8, 6, color=SAND)
    shot(270, 284, who='SK', zoom=2.7, yaw=-10, height=30)
    d = 296
    strike(K, d, 'K Direct', 4, speed=1.2, wind=(3, 4))
    K.x(286, K.pos(286)[0], 'in'); K.x(d, K.pos(286)[0] - 10)
    S.hold_frame(d, 'S Bloque', 2)
    pt = touch(K, d, (-26, -12), S, ov=2, mover='att', label='direct dans la garde')
    sfx('whoosh_m', d - 3, 0.7)
    big_hit(d, pt, K, S, 'h', sound='punch_h')
    sfx('block', d, 0.8)
    S.hold_frame(d + 8, 'S Bloque', 2)
    knock_slide(S, d + 8, -34, 14, color=SAND)
    K.play(d + 10, 'K Garde')
    shot(284, d + 8, who='SK', zoom=2.8, yaw=-42, height=10, dist=300)
    # Sonic vanishes and strikes Knuckles in the back
    S.play(d + 22, 'S Garde')
    zo = d + 30
    zip_out(S, zo)
    kx = K.pos(zo)[0]
    zi = zo + 6
    zip_in(S, zi, kx + 30, 'L')
    EXEMPT.append((zo, zi + 30))
    k1 = zi + 4
    strike(S, k1, 'S Coup lateral', 2, speed=1.2)
    S.x(k1, kx + 28)
    pt = touch(S, k1, (-20, -8), K, ov=2, mover='att', label='coup de pied dans le dos')
    big_hit(k1, pt, S, K, 'm', sound='kick')
    K.play(k1 + 5, 'K Touche'); knock_slide(K, k1 + 5, -12, 8, color=SAND)
    shot(d + 8, k1 + 5, who='SK', zmin=2.3, zmax=2.8, yaw=(12, 20), height=24)
    # Knuckles turns round: rising kick to the chin, he is launched
    K.face(k1 + 12, 'R'); K.play(k1 + 12, 'K Garde')
    up = k1 + 22
    strike(S, up, 'S Coup montant', 2, speed=1.2, wind=(1, 3))
    S.x(up - 6, S.pos(up - 6)[0], 'in'); S.x(up, K.pos(k1 + 13)[0] + 26)
    K.hold_frame(up, 'K Garde', 0)
    pt = touch(S, up, (-34, -18), K, ov=2, mover='att', label='coup de pied montant')
    sfx('whoosh_m', up - 3, 0.7)
    big_hit(up, pt, S, K, 'h', sound='kick')
    sfx('punch_h', up, 0.6)
    K.play(up + 8, 'K Touche')
    knock_fly(K, up + 8, -46, 28, 18, color=SAND)
    K.play(up + 26, 'K Atterrit'); knock_slide(K, up + 26, -10, 8, color=SAND)
    K.play(up + 38, 'K Garde')
    S.play(up + 12, 'S Garde')
    shot(k1 + 5, up, who='SK', zoom=3.0, yaw=(30, 24), height=6, dist=280)
    shot(up, up + 40, who='SK', zmin=1.8, zmax=2.2, yaw=(-18, -8), height=(90, 50), dist=340)

    # ---- Knuckles' power: braced, the ground shakes; the charge that smashes the guard
    p0 = up + 40
    K.play(p0, 'K Ancrage')
    K.afx('aura', p0 + 4, 46, color='#ff6a2a', size=2, flicker=True)
    K.afx('shake', p0 + 10, 40, intensity=1)
    snd('rumble', p0, 0.6, dur=50); snd('flame', p0 + 6, 0.45)
    for i, f in enumerate(range(p0 + 6, p0 + 46, 10)):
        fx('shockwave', f, 14, K.pos(f)[0], G - 1, behind=True, zs=True, size=60 + i * 12, flat=0.2, color='#ffb070', thickness=2)
    for i in range(6):
        r = rock(p0 + 4 + i * 3, K.pos(p0)[0] + (i - 2.5) * 16, G - 2, 0, 16 + i * 4, 44, k=i, spin=60, scale=0.5)
    S.play(p0, 'S Garde')
    shot(p0, p0 + 30, who='K', zoom=(2.8, 3.3), yaw=(55, 20), height=8, dist=280, ease='linear', smooth=2, dx=-4)
    shot(p0 + 30, p0 + 46, who='S', zoom=3.2, yaw=24, height=28, dx=6)
    c0 = p0 + 46
    ch = c0 + 14
    strike(K, ch, 'K Charge', 7, speed=1.0)
    K.x(c0, K.pos(c0)[0], 'in')
    S.play(ch - 6, 'S Bloque'); S.hold_frame(ch, 'S Bloque', 2)
    K.x(ch, S.pos(ch)[0] - 24)
    pt = touch(K, ch, (-16, -6), S, ov=2, mover='att', label='la charge de Knuckles')
    afterimages(K, c0 + 2, 12, color=KRED, count=3)
    sfx('whoosh_l', ch - 4, 0.9)
    big_hit(ch, pt, K, S, 'x', mode='rouge', hs=12)
    S.still(ch + 12, 'S Touché air', 0)
    knock_fly(S, ch + 12, 150, 44, 26, color=SAND)
    S.play(ch + 38, 'S Boule', speed=1.2)
    knock_slide(S, ch + 38, 26, 12, color=SAND)
    S.play(ch + 52, 'S Sonne')
    K.play(ch + 14, 'K Garde')
    shot(c0, ch, who='SK', zmin=2.0, zmax=2.6, yaw=(0, -8), height=18, ahead=6, omega=12)
    shot(ch, ch + 52, who='S', zoom=1.6, yaw=26, height=(150, 90), dist=360, ahead=6, omega=9)

    # ---- Sonic's answer: spin dash into the stomach, launch, diving kick: Knuckles is driven into the ground
    sd = ch + 80
    S.play(sd, 'S Accroupi'); S.play(sd + 3, 'S Rev')
    for i, f in enumerate(range(sd + 4, sd + 34, 10)):
        snd('rev', f, 0.7)
        dust(f, S.pos(f)[0] + 10, dirx=1, size=10, count=4, color=SAND)
    S.face(sd, 'L')
    K.face(sd, 'R')
    shot(ch + 52, sd, who='S', zoom=3.2, yaw=(-30, -22), height=20, dx=4)
    shot(sd, sd + 34, who='SK', zmin=1.7, zmax=2.4, yaw=(-30, -22), height=12, smooth=2)
    lb = sd + 34
    S.play(lb, 'S Boost'); snd('dash2', lb, 0.9)
    S.play(lb + 5, 'S Boule', speed=1.6)
    hb = lb + 10
    S.x(lb, S.pos(lb)[0], 'in'); S.x(hb, K.pos(hb)[0] + 20)
    afterimages(S, lb, 10, count=4)
    K.hold_frame(hb, 'K Garde', 0)
    pt = touch(S, hb, None, K, ov=3, mover='att', label='spin dash dans le ventre')
    big_hit(hb, pt, S, K, 'h', sound='kick')
    sfx('body', hb, 0.8)
    K.play(hb + 8, 'K Touche')
    kx = K.pos(hb)[0]
    K.xy(hb + 8, kx, G, 'out'); K.xy(hb + 26, kx - 18, G - 70)
    afterimages(K, hb + 8, 18, color='#ffffff', count=3, gap=2, opacity=0.35)
    S.play(hb + 8, 'S Saut boule', speed=1.3)
    sx = S.pos(hb)[0]
    S.xy(hb + 8, sx, G, 'out'); S.xy(hb + 24, kx + 6, G - 96)
    snd('spin', hb + 8, 0.6)
    dk = hb + 30
    strike(S, dk, 'S Pied plongeant', 2, speed=1.2)
    S.xy(dk, kx - 2, G - 70)
    K.xy(dk, kx - 18, G - 66)
    pt = touch(S, dk, None, K, ov=2, mover='att', vertical='diag', label='pied plongeant')
    big_hit(dk, pt, S, K, 'x', mode='noir', ring=False)
    # Knuckles is driven into the ground: crater
    sl = dk + 14
    K.still(dk + 12, 'K Touche', 3)
    K.y(dk + 12, K.pos(dk)[1], 'in'); K.xy(sl, kx - 22, G)
    K.play(sl, 'K KO')
    crater(sl, kx - 22, to=F1)
    fx('explosion', sl, 20, kx - 22, G - 6, zs=True, size=40, palette='feu', smoke='#b9a58c')
    fx('shockwave', sl, 16, kx - 22, G - 1, behind=True, zs=True, size=150, flat=0.2, color='#fff2d8', thickness=3)
    debris(sl + 1, kx - 22, 9, 1.4)
    hitstop(sl, 6); fx('shake', sl, 18, intensity=9)
    snd('boom1', sl, 0.9); snd('cavein', sl + 2, 0.6); cam_punch(sl, 0.25, 7)
    S.play(dk + 6, 'S Saut boule', speed=1.3)
    S.xy(dk + 6, S.pos(dk)[0], S.pos(dk)[1], 'out'); S.xy(dk + 18, kx + 40, G - 40, 'in'); S.xy(dk + 28, kx + 52, G)
    S.play(dk + 28, 'S Atterrit'); sfx('land', dk + 28, 0.6)
    S.play(dk + 36, 'S Garde')
    shot(lb, dk, who='SK', zoom=2.1, yaw=(8, 14), height=(30, 50), ahead=6, omega=12)
    shot(dk, dk + 40, who=(kx - 10, G - 30), zoom=1.9, yaw=(0, 10), height=(230, 200), dist=320, smooth=2)

    # ---- Knuckles bursts out of the crater with a flaming uppercut: Sonic is sent into the sky
    eu = dk + 62
    S.x(dk + 44, S.pos(dk + 44)[0], 'smooth'); S.x(eu - 8, kx - 22 + 26)
    S.play(dk + 44, 'S Garde')
    K.play(eu - 10, 'K Atterrit')
    strike(K, eu, 'K Uppercut feu', 1, speed=1.2)
    K.face(eu - 10, 'R')
    S.face(dk + 44, 'L')
    S.hold_frame(eu, 'S Garde', 0)
    pt = touch(K, eu, (-30, -14), S, ov=2, mover='att', label='uppercut de feu')
    snd('fire', eu - 2, 0.6); sfx('whoosh_l', eu - 2, 0.8)
    big_hit(eu, pt, K, S, 'x', mode='rouge', hs=10)
    snd('flame', eu, 0.6)
    S.still(eu + 10, 'S Touché air', 0)
    sy0 = S.pos(eu)
    S.xy(eu + 10, sy0[0], G, 'out'); S.xy(eu + 40, sy0[0] + 140, G - 420)
    S.rot(eu + 10, 0, 'linear'); S.rot(eu + 40, 900)
    afterimages(S, eu + 10, 30, color='#ffffff', count=3, gap=2, opacity=0.4)
    K.play(eu + 3, 'K Uppercut feu', frame=2)
    K.hold_frame(eu + 10, 'K Uppercut feu', 2)
    K.play(eu + 30, 'K Garde')
    fx('flash', F1 - 6, 6, color='#ffffff', opacity=1.0)
    snd('wind_gust', F1 - 14, 0.6)
    shot(dk + 40, eu, who='SK', zoom=2.8, yaw=-26, height=6, dist=280)
    shot(eu, F1, who=lambda f: (S.pos(freeze(f))[0] * 0.6 + K.pos(freeze(f))[0] * 0.4, min(G - 20, S.pos(freeze(f))[1] + 10)), zoom=1.7, yaw=(20, 30), height=2, dist=340, smooth=3, omega=10)
    return F1


def teleport(act, f, x, y=G):
    x0, y0 = act.pos(f - 1)
    flip = act.T['flip'].at(f - 1)
    act.clear_from(f)
    act.xy(f - 1, round(x0, 2), round(y0, 2), 'step')
    act.xy(f, x, y)
    act.T['flip'].set(f, flip, 'step')
    for k in ('rot', 'sx', 'sy', 'scale'):
        act.T[k].set(f, act.T[k].default, 'step')
    act.op(f, 1)

# ============================== PART 2 — THE RUINS AT NIGHT ==============================
XR = 6000
def part2(F0):
    F1 = F0 + 500
    ENVS['Ruines'] = (F0, F1 - 1)
    fx('fade', F0, 10, mode='in', color='#ffffff')
    snd('wind_amb', F0, 0.45, dur=F1 - F0)
    # Sonic falls out of the night sky and crashes into the plaza
    teleport(S, F0, XR - 20, G - 260); S.face(F0, 'R')
    S.play(F0, 'S Boule', speed=1.2)
    S.y(F0, G - 260, 'in'); S.y(F0 + 24, G)
    la = F0 + 24
    S.play(la, 'S Atterrit'); sfx('land', la, 0.9); sfx('thud', la, 0.6)
    fx('shockwave', la, 14, XR - 20, G - 1, behind=True, zs=True, size=60, flat=0.22, color='#d8e0ff', thickness=2)
    dust(la, XR - 20, dirx=0, size=12, count=5, dur=20, color=STONE); fx('shake', la, 8, intensity=4)
    S.squash(la, 0.9, 5)
    S.play(la + 10, 'S Garde')
    snd('spin', F0 + 4, 0.5)
    teleport(K, F0, XR + 60, G - 300); K.face(F0, 'L'); K.op(F0, 0)
    shot(F0, la + 6, who=(XR + 10, G - 40), zoom=(1.3, 1.8), yaw=(-50, -18), height=(90, 40), dist=(560, 400), smooth=2)
    # Knuckles drill-dives down: the stone explodes
    kd = la + 16
    K.op(kd, 1); K.play(kd, 'K Plongeon'); K.xy(kd, XR + 56, G - 200, 'in')
    afterimages(K, kd, 14, color=KRED)
    sfx('whoosh_l', kd, 0.8)
    li = kd + 14
    K.xy(li, XR + 60, G)
    K.play(li, 'K Impact sol')
    fx('explosion', li, 20, XR + 60, G - 6, zs=True, size=42, palette='feu', smoke='#8890a8')
    fx('impactframe', li, 2, XR + 60, G - 10, mode='noir', alternate=True, rays=30)
    fx('shockwave', li, 16, XR + 60, G - 1, behind=True, zs=True, size=150, flat=0.2, color='#e8eeff', thickness=3)
    hitstop(li, 6); fx('shake', li, 20, intensity=9)
    snd('boom3', li, 0.9); snd('cavein', li + 2, 0.6); cam_punch(li, 0.25, 8, -3)
    debris(li + 1, XR + 60, 10, 1.4)
    S.play(li - 2, 'S Bloque'); S.hold_frame(li + 4, 'S Bloque', 2)
    knock_slide(S, li + 6, -14, 10, color=STONE)
    S.play(li + 20, 'S Garde')
    K.play(li + 14, 'K Garde')
    shot(la + 6, li, who='S', zoom=2.0, yaw=(14, 22), height=6, dist=320, dy=-22, dx=24, smooth=2)
    shot(li, li + 24, who='SK', zmin=2.0, zmax=2.4, yaw=(-14, -6), height=40, smooth=2)
    # stand-off by torchlight
    so = li + 24
    K.play(so, 'K Garde'); S.still(so, 'S Garde', 0)
    K.still(so + 1, 'K Garde', 0)
    snd('wind_gust', so + 4, 0.5)
    shot(so, so + 14, who='S', zoom=3.4, yaw=-28, height=22, dx=6)
    shot(so + 14, so + 28, who='K', zoom=3.4, yaw=28, height=22, dx=-6)

    # ---- the last exchange: speed against strength, cut by cut
    e0 = so + 28
    # Knuckles lunges... at an afterimage: Sonic is already behind him
    l1 = e0 + 10
    strike(K, l1, 'K Fente', 2, speed=1.2, wind=(1, 3))
    K.x(e0 + 4, K.pos(e0)[0], 'in'); K.x(l1, S.pos(e0)[0] + 26)
    zo = l1 - 2
    zip_out(S, zo)
    sfx('whoosh_l', l1 - 1, 0.7)
    fx('shockwave', l1, 8, S.pos(zo)[0], G - 18, zs=True, size=26, flat=0.9, color='#bff4ff', thickness=1)
    zi = l1 + 4
    kx = K.pos(l1)[0]
    zip_in(S, zi, kx + 34, 'L')
    k1 = zi + 4
    strike(S, k1, 'S Coup feu', 1, speed=1.1)
    S.x(k1, kx + 30)
    K.hold_frame(k1, 'K Fente', 3)
    pt = touch(S, k1, (-18, -6), K, ov=2, mover='att', label='coup de pied de feu dans le dos')
    big_hit(k1, pt, S, K, 'h', sound='kick')
    snd('flame', k1, 0.5)
    K.play(k1 + 8, 'K Touche'); knock_slide(K, k1 + 8, -22, 10, color=STONE)
    EXEMPT.append((zo, k1 + 24))
    shot(e0, l1, who='SK', zoom=2.6, yaw=-8, height=24)
    shot(l1, k1, who='SK', zoom=2.4, yaw=(30, 36), height=14, smooth=2)
    shot(k1, k1 + 20, who='K', zoom=2.9, yaw=-32, height=8, dist=300, dx=8)
    # Knuckles turns round, jab... another afterimage; roundhouse in the ribs
    K.face(k1 + 20, 'R'); K.play(k1 + 20, 'K Garde')
    j2 = k1 + 30
    strike(K, j2, 'K Jab', 3, speed=1.2)
    zo2 = j2 - 2
    zip_out(S, zo2)
    sfx('whoosh_m', j2 - 1, 0.6)
    kx = K.pos(j2)[0]
    zi2 = j2 + 4
    zip_in(S, zi2, kx - 34, 'R')
    k2 = zi2 + 4
    strike(S, k2, 'S Roundhouse', 1, speed=1.1)
    S.x(k2, kx - 30)
    K.hold_frame(k2, 'K Jab', 4)
    pt = touch(S, k2, (-22, -8), K, ov=2, mover='att', label='roundhouse dans les côtes')
    big_hit(k2, pt, S, K, 'h', sound='kick')
    sfx('body', k2, 0.7)
    K.play(k2 + 8, 'K Touche'); knock_slide(K, k2 + 8, 22, 10, color=STONE)
    EXEMPT.append((zo2, k2 + 26))
    shot(k1 + 20, k2, who='SK', zoom=2.7, yaw=(20, 10), height=30)
    shot(k2, k2 + 22, who='SK', zoom=2.6, yaw=-36, height=6, dist=280)
    # Knuckles reads the third one: front kick, Sonic is caught and driven back
    K.face(k2 + 22, 'L'); K.play(k2 + 22, 'K Garde')
    kk = k2 + 34
    S.play(kk - 10, 'S Garde')
    strike(K, kk, 'K Coup de pied', 1, speed=1.2, wind=(0, 4))
    K.x(kk - 6, K.pos(kk - 6)[0], 'in'); K.x(kk, S.pos(kk - 6)[0] + 24)
    S.play(kk - 4, 'S Bloque'); S.hold_frame(kk, 'S Bloque', 2)
    pt = touch(K, kk, (-30, -14), S, ov=2, mover='att', label='coup de pied de Knuckles')
    sfx('whoosh_m', kk - 3, 0.7)
    big_hit(kk, pt, K, S, 'h', sound='kick')
    sfx('block', kk, 0.7)
    S.hold_frame(kk + 8, 'S Bloque', 2); knock_slide(S, kk + 8, -40, 16, color=STONE)
    K.play(kk + 10, 'K Garde')
    shot(k2 + 22, kk, who='SK', zoom=2.8, yaw=-12, height=26)
    shot(kk, kk + 30, who='SK', zmin=2.1, zmax=2.5, yaw=(22, 30), height=12, ahead=6)

    # ---- CLIMAX: spin dash against the flaming fist
    c0 = kk + 30
    S.play(c0, 'S Accroupi'); S.play(c0 + 3, 'S Rev')
    for i, f in enumerate(range(c0 + 4, c0 + 52, 10)):
        snd('rev', f, 0.75)
        dust(f, S.pos(f)[0] - 10, dirx=-1, size=11, count=4, color=STONE)
    K.play(c0 + 4, 'K Ancrage')
    K.afx('aura', c0 + 8, 46, color='#ff6a2a', size=2, flicker=True)
    S.afx('aura', c0 + 24, 30, color='#7fe8ff', size=1, flicker=True)
    snd('rumble', c0 + 4, 0.65, dur=52); snd('flame', c0 + 10, 0.5)
    kx0 = K.pos(c0)[0]
    for i in range(7):
        rock(c0 + 6 + i * 3, kx0 - 60 + i * 20, G - 2, 0, 14 + (i % 3) * 8, 46, k=i, spin=70, scale=0.5)
    for i, f in enumerate(range(c0 + 10, c0 + 50, 12)):
        fx('shockwave', f, 14, kx0, G - 1, behind=True, zs=True, size=60 + i * 14, flat=0.2, color='#ffb070', thickness=2)
    shot(c0, c0 + 16, who='S', zoom=3.4, yaw=-30, height=10, dx=8)
    shot(c0 + 16, c0 + 32, who='K', zoom=3.4, yaw=30, height=10, dx=-8)
    shot(c0 + 32, c0 + 52, who='SK', zoom=(1.9, 2.2), yaw=(-60, -20), height=(30, 16), ease='linear', smooth=2)
    lb = c0 + 52
    S.play(lb, 'S Boost'); snd('dash2', lb, 1.0)
    S.play(lb + 5, 'S Boule', speed=1.6); snd('spin', lb + 4, 0.6)
    sxa, kxa = S.pos(lb)[0], K.pos(lb)[0]
    mid = round((sxa + kxa) / 2)
    S.x(lb, sxa, 'in'); S.x(lb + 10, mid - 12)
    afterimages(S, lb, 12, count=4)
    K.play(lb, 'K Charge'); K.x(lb, kxa, 'in')
    cl = lb + 10
    K.hold_frame(cl, 'K Fente', 2); K.x(cl, mid + 18)
    for f in range(lb + 2, cl, 2): fx('sparks', f, 6, K.pos(f)[0] - 18, G - 20, zs=True, size=10, count=6, color='#ffb050', gravity=-0.2)
    afterimages(K, lb + 2, 8, color=KRED, count=3)
    pt = touch(K, cl, None, S, ov=3, mover='att', label='LE CHOC FINAL')
    big_hit(cl, pt, K, S, 'x', hs=56, frames=4, mode='noir')
    snd('boom1', cl, 1.0); snd('fire', cl, 0.6)
    fx('shockwave', cl + 4, 18, pt[0], G - 2, behind=True, zs=True, size=170, flat=0.2, color='#ffffff', thickness=4)
    for f in range(cl + 4, cl + 56, 4):
        fx('sparks', f, 8, pt[0], pt[1], zs=True, size=22, count=14, color='#fff6c8' if f % 8 else '#ffb050', gravity=0.1)
        fx('impact', f, 4, pt[0], pt[1], behind=True, zs=True, size=18 + (f - cl) // 3, palette='feu' if f % 8 else 'blanc', rays=10)
    fx('shake', cl + 4, 52, intensity=3)
    snd('rumble', cl + 4, 0.8, dur=52)
    debris(cl + 4, pt[0], 10, 1.6)
    # the explosion: both thrown apart
    ex = cl + 56
    fx('flash', ex, 7, color='#ffffff', opacity=1.0)
    fx('impactframe', ex, 2, pt[0], pt[1], mode='blanc', alternate=True, rays=40)
    fx('explosion', ex, 28, pt[0], pt[1] - 4, zs=True, size=90, palette='blanc', smoke='#b8c0dc')
    fx('shockwave', ex, 20, pt[0], G - 2, behind=True, zs=True, size=200, flat=0.2, color='#ffffff', thickness=4)
    hitstop(ex, 4); fx('shake', ex, 26, intensity=12)
    snd('boom2', ex, 1.0); snd('boom4', ex + 1, 0.8); snd('boom_low', ex, 0.7); cam_punch(ex, 0.3, 10, 4)
    debris(ex + 1, pt[0], 10, 2.0, k0=3)
    S.still(ex + 4, 'S Touché air', 0); K.play(ex + 4, 'K Touche')
    knock_fly(S, ex + 4, -62, 36, 24, spin=-720, color=STONE)
    knock_fly(K, ex + 4, 52, 30, 22, spin=540, color=STONE)
    S.play(ex + 28, 'S Dérapage'); knock_slide(S, ex + 28, -10, 10, color=STONE)
    K.play(ex + 28, 'K Assis')
    shot(lb, cl, who='SK', zmin=2.0, zmax=2.6, yaw=(0, -6), height=14, ahead=6, omega=12)
    shot(cl, ex, who=pt, zoom=(3.3, 2.7), yaw=(-75, 75), height=(10, 28), dist=300, ease='linear', smooth=0, omega=30)
    shot(ex, ex + 40, who='SK', zmin=1.6, zmax=2.0, yaw=(10, 0), height=(40, 30), ahead=8)

    # ---- aftermath: still standing... respect
    af = ex + 48
    S.play(af - 6, 'S Attente')
    K.play(af + 20, 'K Atterrit'); K.play(af + 30, 'K Garde')
    snd('wind_gust', af, 0.5)
    S.play(af + 44, 'S Pouce')
    K.play(af + 56, 'K Bras croises')
    shot(ex + 40, af + 40, who='SK', zmin=1.7, zmax=2.3, yaw=(-20, 12), height=30, smooth=4, ease='linear')
    shot(af + 40, F1 - 30, who='SK', zmin=1.8, zmax=2.6, yaw=16, height=26, smooth=4)
    shot(F1 - 30, F1, who='SK', zmin=1.4, zmax=2.0, zoom=(2.3, 1.5), yaw=(16, 30), height=(26, 110), smooth=4, ease='linear')
    fx('fade', F1 - 24, 24, mode='out', color='#000000')
    return F1

if __name__ == '__main__':
    L = part1()
    L = part2(L)
    fx('letterbox', 0, L, size=BARS, color='#000000')
    print('direction problems:', check_dirs())
    print('facing problems:', check_facing(S, K, 190, L, exempt=EXEMPT + [(630, 760)])[:20])
    for h in HITS: print('hit', h['f'], h['label'], 'px', h['n'], 'body', h['body'])
    save(D + '/film5.srush', L, 'Sonic vs Knuckles — Le vrai combat', ACT, ENVS)
    print('saved', L)
