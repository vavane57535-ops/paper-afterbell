"""EVAN VS ERZO ... VS METALLIX — choreography. Build: python3 film.py [end_seconds]  -> out/film.pk"""
import sys, math
sys.path.insert(0, '/home/claude/work/clash/engine')
from director import Director, FPS, ease
from moves import Stage, sgn, smoke_to, mix_to, hud_track, shot, double_hit
from gfx import W, H, hexc

DUR = 212.856
NF = int(math.ceil(DUR * FPS))            # 6386


def T(s):
    return int(round(s * FPS))


# =====================================================================================================================
# ACT 0 — intro (0 .. 14.1 s)
# =====================================================================================================================
def intro(S):
    D, E, K, cam = S.D, S.E, S.K, S.D.cam
    E.warp(-120, 0); E.face = 1; K.warp(120, 0); K.face = -1
    E.play('idle'); K.play('idle')
    D.bg = dict(kind='world', variant='gold')
    D.post['fade'] = ('#000000', 1.0)
    D.sfx('sfx4/wind_amb', 0.55, dur=14.6, fi=1.2, fo=1.2)
    cam.cut(cx=0, cy=330, z=3.2)
    yield 6

    def fade_in():
        for i in range(1, 31):
            D.post['fade'] = ('#000000', 1 - i / 30.0)
            yield 1
        D.post.pop('fade', None)
    D.go(fade_in(), 'fx')
    cam.to(44, 'io3', cy=cam.cyg(3.2) + 4)
    D.fx('motes', 425 - D.f, 'top', kind='leaf', n=20, wind=(12, 1.4), fadein=24, fadeout=10)
    yield from D.until(50)
    # ---- title on the first stab
    D.flash(7, alpha=0.95); cam.shake(26, 14); cam.punch(0.10)
    S.snd('boom_l', 1.0); S.snd('hit_h', 0.9)
    title = D.ui('title_vs', a='EVAN', b='ERZO', ca='#2a6cff', cb='#ff3a1c')
    cam.to(66, 'lin', z=3.7, cy=cam.cyg(3.7) + 2)
    yield from D.until(t=3.72)
    S.snd('sw_l', 0.6)
    for k in range(6, -1, -1):
        title['p']['out'] = k
        yield 1
    D.ui_off(title)
    yield from D.until(t=4.0)
    # ---- Erzo
    S.bars(True, 6)
    cam.cut(cx=K.x - 14, cy=21, z=13.0, roll=-3, hc=13, auto_hc=False); cam.to(76, 'lin', z=14.5)
    K.play('fist_palm', fps=10, loop='once')
    S.snd('hit_l', 0.5, delay=6)
    yield 20
    K.play('talk', fps=7, loop='loop')
    yield from S.say('erzo', "Aujourd'hui, c'est moi qui gagne, Evan.", hold=16)
    K.play('guard')
    yield from D.until(t=6.5)
    # ---- Evan
    cam.cut(cx=E.x + 14, cy=21, z=13.0, roll=3, hc=13, auto_hc=False); cam.to(78, 'lin', z=14.5)
    E.play('talk_2', fps=7, loop='loop')
    yield from S.say('evan', 'Tu dis ça à chaque fois, Erzo.', hold=14)
    E.play('wag_finger', fps=9, loop='pingpong')
    yield from D.until(272)
    # ---- accent burst: three quick cuts (9.07 / 9.26 / 9.65 s)
    S.bars(False, 3)
    E.play('idle_2'); K.play('guard')
    cam.cut(cx=E.x + 3, cy=E.y + 24.5, z=38, roll=-6, hc=20, auto_hc=False); cam.to(6, 'out', z=42)
    D.fx('lines_r', 6, 'screen', sx=W / 2, sy=H / 2, n=44, inner=0.55, alpha=0.75)
    D.fx('flare', 6, x=E.x + 6.5, y=E.y + 25, size=110, scheme='blue')
    D.flash(3, alpha=0.6); S.snd('sw_m', 0.8); S.snd('hit_m', 0.6)
    yield from D.until(278)
    K.pose('charge', 1)
    cam.cut(cx=K.x - 9, cy=K.y + 15, z=34, roll=6, hc=12, auto_hc=False); cam.to(12, 'out', z=39)
    D.fx('lines_r', 12, 'screen', sx=W / 2, sy=H / 2, n=44, inner=0.55, alpha=0.75)
    D.fx('flare', 10, x=K.x - 13, y=K.y + 14, size=110, scheme='fire')
    D.flash(3, alpha=0.6); S.snd('sw_m', 0.8); S.snd('hit_m', 0.6)
    yield from D.until(290)
    K.play('guard')
    cam.cut(cx=0, cy=34, z=5.6, roll=0, hc=7, auto_hc=False); cam.to(8, 'out', z=6.0)
    D.flash(3, alpha=0.6); S.snd('hit_h', 0.7)
    D.fx('puff', 12, x=E.x - 8, y=0, k='dust_m', flip=True); D.fx('puff', 12, x=K.x + 8, y=0, k='dust_m')
    yield from D.until(297)
    # ---- stare-down
    S.bars(True, 5)
    cam.cut(cx=0, cy=cam.cyg(4.3), z=4.3, roll=0, hc=38, auto_hc=True); cam.to(383 - D.f, 'lin', z=5.0, cy=cam.cyg(5.0))
    S.snd('sfx4/wind_gust', 0.5, dur=3.5, fo=1.0)
    yield 26
    E.play('impatient', fps=9, loop='pingpong')
    S.dusty(E, 50, 5, 'dust_s', back=7)
    yield 20
    K.play('charge', fps=6, loop='pingpong')
    yield from D.until(383)
    # ---- power build (12.75 s)
    S.bars(False, 6)
    n = 425 - D.f
    E.play('peel_out', fps=30, loop='loop'); S.dusty(E, n, 2, 'skid', back=9)
    au = S.aura(E, 'blue', n, power=0.8) + S.aura(K, 'fire', n, power=0.8)
    S.snd('sfx4/rev', 0.8, at=E); S.snd('f30/charge_up_04', 0.6)
    cam.shake(7, n); cam.to(n, 'in', z=5.9, cy=cam.cyg(5.9))
    D.fx('lines_r', n, 'screen', sx=W / 2, sy=H * 0.56, n=40, inner=0.6, alpha=0.5, fadein=12)
    D.fx('puff', 14, x=K.x + 4, y=0, k='dust_m', delay=6); D.fx('ring', 12, 'under', x=K.x, y=0, r0=6, r1=48, delay=4)
    yield from D.until(425)
    S.stop(au, 3)


# =====================================================================================================================
# ACT 1 — the duel (14.3 .. 51.1 s).  Beat grid: B(n) = 429 + 11.613 n
# =====================================================================================================================
def B(n):
    return 429 + int(round(11.613 * n))


def duel(S):
    D, E, K, cam = S.D, S.E, S.K, S.D.cam
    # ---- P1 (429): first clash + exchange ---------------------------------------------------------------------------
    cam.cut(cx=0, cy=cam.cyg(5.9), z=5.9, hc=38, auto_hc=True)
    cam.follow(E, K, zmin=3.6, zmax=8.6, sp=0.3, sz=0.22)
    t1 = D.go(S.dash(E, -22, dur=4, trail='blue')); t2 = D.go(S.dash(K, 22, dur=4, trail='fire'))
    yield from D.join(t1, t2)                                   # 429
    E.pose('kick', 4); K.pose('punch_2', 4)
    yield from S.clash(E, K, power=4, push=46)
    S.idle(E, True); S.idle(K, True)
    yield from D.until(B(2) + 5)
    yield from S.dash(E, K.x - 34, dur=4, trail='blue')
    yield from S.strike(E, K, 'kick_low', 'block', cancel=2)
    yield from S.strike(E, K, 'kick', 'block', cancel=3)
    yield from S.strike(E, K, 'breakdance', 'block', power=3, cancel=6)
    D.go(S.hop(E, x=E.x - 42, dur=10, h=16))                    # Evan springs back as Erzo jabs
    yield from S.strike(K, E, 'jab', 'whiff', cancel=4, slide_in=False)
    S.idle(K, True)
    yield from D.until(B(6))
    yield from S.dash(E, K.x - 30, dur=3, trail='blue')
    K.pose('crouch', 1)                                         # Erzo ducks under the high kick
    yield from S.strike(E, K, 'kick', 'whiff', cancel=5, slide_in=False)
    yield from D.until(B(8) - 4)
    yield from S.strike(K, E, 'straight', 'hit', power=3, kb=dict(kind='slide', dist=62, dur=16), cu=dict(dur=6, pal='orange'))   # 522
    # ---- P2 (522): Evan answers ------------------------------------------------------------------------------------
    S.idle(K, True)
    yield from D.until(B(8) + 17)
    E.play('backflip', fps=30, loop='once')
    yield from D.move(E, dx=-16, dur=7, e='out', arc=14)
    S.idle(E, True)
    yield from D.until(B(10) + 2)
    E.face = -1
    S.tele(E, K.x + 28)                                         # behind Erzo
    D.fx('puff', 10, x=E.x + 6, y=0, k='dust_s')
    yield from S.strike(E, K, 'kick', 'hit', power=2, kb=dict(kind='slide', dist=20, dur=8, then=False), cancel=2)     # ~B(11)
    yield from D.until(B(12) - 3)
    E.play('slide', fps=20, loop='loop'); S.dusty(E, 5, 1, 'dust_s')
    yield from D.move(E, x=K.x + 14, dur=3, e='lin')
    hs = S.impact(E, K, K.x + 4, 6, 2)
    yield from D.hitstop(2)
    S.act(K, D.fly(K, -1.2, 10.5, g=0.62, spin=24))             # popped into the air
    K.play('hurt_air', fps=16, loop='loop', air=True)
    cam.follow(E, K, zmin=3.6, zmax=8.0, sp=0.34, sz=0.25)
    yield 3
    E.play('jump', fps=18, loop='once')
    S.snd('sw_m', 0.6, at=E)
    yield from D.move(E, x=K.x + 20, y=58, dur=B(13) - D.f - 1, e='out')
    E.face = -1
    yield from S.strike(E, K, 'flip_kick', 'hit', power=3, kb=dict(kind='none'), cancel=-1, slide_in=False)            # B(13)
    t = S.act(K, S.spike(K, x=K.x - 46, speed=15))
    E.play('flip_kick', fps=22, loop='once', start=3)
    yield from D.move(E, dx=-4, y=0, dur=10, e='in')
    S.land_fx(E); E.play('land', fps=18, loop='once')
    yield from D.join(t)
    yield 5
    E.face = -1
    E.play('dust_hands', fps=11, loop='once')
    yield from D.until(B(16))
    # ---- P3 (615): Erzo gets angry ---------------------------------------------------------------------------------
    E.pose('idle', 0)
    K.face = 1
    cam.cut(cx=K.x + 6, cy=13, z=15, roll=-4, hc=9, auto_hc=False); cam.to(34, 'out', z=17.5, cy=17)
    K.pose('knocked_down', 2)
    D.fx('puff', 26, x=K.x - 14, y=0, k='smoke_m', scale=0.8, alpha=0.6)
    yield 7
    K.play('getup', fps=7, loop='once')
    yield from D.until(B(17))
    D.fx('flare', 12, x=K.x + 5, y=K.y + 22, size=95, scheme='fire')
    au = S.aura(K, 'fire', 60, power=0.9)
    cam.shake(7, 22); S.snd('fire', 0.8, at=K); S.snd('f30/charge_up_04', 0.5)
    D.fx('lines_r', 20, 'screen', x=K.x, y=K.y + 20, n=44, inner=0.55, alpha=0.6, fadein=4)
    yield from D.until(B(18) + 4)
    cam.cut(cx=(E.x + K.x) / 2, cy=cam.cyg(5.2), z=5.2, hc=38, auto_hc=True)
    cam.follow(E, K, zmin=3.4, zmax=8.0, sp=0.32, sz=0.22)
    K.play('fire_dash', fps=0); K.pose('fire_dash', 0)
    D.fx('ring', 10, 'under', x=K.x, y=0, r0=6, r1=56)
    yield from D.until(B(19) - 2)
    K.pose('fire_dash', 1)
    E.face = -1; E.play('startled', fps=10, loop='once')
    yield 2
    # the flaming tackle
    K.play('fire_dash', fps=12, loop='once', start=2)
    S.snd('sw_l', 0.8, at=K); S.snd('flame', 0.9, at=K)
    D.fx('trail', 20, 'under', attach=K, off=(0, 14), len=9, w=9, scheme='fire', alpha=0.8)
    S.dusty(K, 10, 1, 'skid', back=10)
    yield from D.move(K, x=E.x - 22, dur=B(20) - D.f, e='in')                                                    # B(20)
    hx = E.x - 8
    hsf = S.impact(K, E, hx, 18, 4, 'fire')
    S.hurt_pose(E); E.face = -1
    yield from S.kw_frames(hx, 18, 2)
    yield from S.impact_cu(K, E, hx, 18, dur=7, z=15, pal='orange')
    S.stop(au, 4)
    S.boom(hx, 14, 0.8, scorch=True)
    cam.follow(E, z=6.2, sp=0.5, sz=0.3)                        # track the tumbling body
    t = S.act(E, S.launch(E, 1, vx=14.0, vy=6.2, spin=26, bounce=False, then=None))
    K.pose('fire_dash', 5)
    D.go(S.skid(K, -30, 12))
    yield from D.join(t)
    S.idle(K, True)
    yield from D.until(B(24), soft=3)
    # ---- P4 (708): the spin dash ------------------------------------------------------------------------------------
    E.face = -1
    cam.cut(cx=E.x - 12, cy=20, z=14.5, roll=4, hc=12, auto_hc=False); cam.to(22, 'out', z=16)
    E.play('getup', fps=12, loop='once')
    yield 8
    E.play('dust_hands', fps=16, loop='once', start=2)
    yield 8
    E.play('wag_finger', fps=10, loop='pingpong')
    D.fx('flare', 9, x=E.x - 6, y=E.y + 25, size=70, scheme='blue')
    yield from D.until(B(26))
    cam.cut(cx=E.x - 22, cy=15, z=9.5, roll=-3, hc=9, auto_hc=False); cam.to(B(27) + 4 - D.f, 'lin', z=11.0)
    K.face = 1; K.play('charge', fps=7, loop='pingpong')
    E.play('spin_dash', fps=30, loop='loop')
    n = B(28) - D.f
    sw = D.fx('swirl', n + 40, 'over', attach=E, off=(0, 10), r=15, scheme='blue')
    S.dusty(E, n, 1, 'skid', back=-9)
    S.snd('sfx4/rev', 1.0, at=E); S.snd('sfx4/spin', 0.7, at=E, dur=2.6, fo=0.3)
    cam.shake(5, n)
    au = S.aura(K, 'fire', n + 44, power=0.6)
    yield from D.until(B(27) + 4)
    cam.cut(cx=K.x + 14, cy=17, z=11, roll=3, hc=9, auto_hc=False); cam.to(B(28) - D.f, 'lin', z=12.0)
    D.fx('flare', 7, x=K.x + 6, y=K.y + 21, size=60, scheme='fire')
    yield from D.until(B(28))
    cam.cut(cx=E.x - 40, cy=cam.cyg(5.0), z=5.0, roll=0, hc=38, auto_hc=True)
    cam.follow(E, z=5.4, sp=0.6, offx=-30)
    # release
    S.snd('sw_l', 0.9, at=E)
    D.fx('ring', 10, 'under', x=E.x, y=0, r0=8, r1=70); D.fx('puff', 16, x=E.x + 10, y=0, k='dust_l')
    D.fx('trail', 46, 'under', attach=E, off=(0, 10), len=10, w=9, scheme='blue', alpha=0.85)
    K.play('guard')
    yield from D.move(E, x=K.x + 22, dur=5, e='in')
    # grinding against the guard
    cam.follow(E, K, z=None, zmin=5.0, zmax=9.0, sp=0.3, sz=0.2, offx=0)
    cam.to(B(32) - D.f - 3, 'in', zmul=1.75)
    D.fx('lines_r', B(32) - D.f - 3, 'screen', x=K.x + 12, y=14, n=40, inner=0.5, alpha=0.55, fadein=6)
    S.snd('block', 1.0, at=K)
    n = B(32) - D.f - 3
    for i in range(n):
        K.x -= 1.15; E.x = K.x + 22 + (0.8 if i % 2 else -0.8)
        K.jit = 1.2
        if i % 2 == 0:
            D.fx('sparks', 7, x=K.x + 11, y=13, n=7, speed=6, ang=40, spread=110, scheme='gold')
            D.fx('hit', 3, x=K.x + 11, y=13, r=5, scheme='white', streaks=4)
        if i % 3 == 0: D.fx('puff', 10, x=K.x - 6, y=0, k='dust_s', flip=True)
        if i % 5 == 0: S.snd('block', 0.5, at=K, rate=1.15 + 0.05 * (i % 3))
        yield 1
    # ---- P5 (801): launcher + air fight ----------------------------------------------------------------------------
    cam.to(6, 'out', zmul=1.0)
    D.stop_fx(sw, 0); S.stop(au, 3)
    E.play('spin', fps=30, loop='loop', air=True)
    yield from S.strike(K, E, 'uppercut', 'hit', power=3, kb=dict(kind='none'), cancel=4, slide_in=False, scheme='fire')     # B(32)
    cam.follow(E, K, zmin=3.0, zmax=7.0, sp=0.42, sz=0.3)
    S.act(E, D.fly(E, 1.5, 14.0, g=0.62, spin=-24))
    E.play('hurt_air', fps=16, loop='loop', air=True)
    yield 3
    K.play('rocket_jump', fps=14, loop='once')
    yield 3
    S.snd('f30/fire_burst_ignite', 0.6, at=K, dur=1.2, fo=0.4); D.fx('puff', 12, x=K.x, y=0, k='fire_m'); D.fx('ring', 10, 'under', x=K.x, y=0, r0=6, r1=60)
    yield from D.move(K, x=E.x - 30, y=150, dur=B(34) - D.f - 1, e='out')
    S.halt(E); E.rot = 0
    E.y = 158; E.play('air_dash', fps=10, loop='pingpong', air=False); E.face = -1
    K.face = 1; K.pose('punch_2', 4)
    # three mid-air clashes (zig-zag)
    pts = [(E.x - 14, 158), (E.x + 70, 205), (E.x - 10, 250)]
    for i, (px, py) in enumerate(pts):
        if i > 0:
            S.tele(E, px + 13, py); S.tele(K, px - 13, py - 2)
        else:
            E.warp(px + 13, py); K.warp(px - 13, py - 2)
        E.face = -1; K.face = 1
        E.pose('kick', 4) if i % 2 == 0 else E.pose('air_dash', 1)
        K.pose('punch_2', 4) if i != 1 else K.pose('kick', 3)
        yield from S.clash(E, K, x=px, y=py + 16, power=2 if i < 2 else 3, push=0)
        if i < 2:
            t1 = D.go(D.move(E, dx=20, dy=6, dur=5, e='out')); t2 = D.go(D.move(K, dx=-20, dy=6, dur=5, e='out'))
            yield from D.until(B(35 + i) - 1)
    # Erzo gets above and dives
    E.play('hurt_air', fps=14, loop='loop', air=True)
    S.act(E, D.fly(E, 3.0, 3.0, g=0.35, spin=-14))
    S.tele(K, E.x + 6, E.y + 52)
    K.face = 1; K.play('drill_dive', fps=12, loop='once', air=False)
    yield from D.until(B(37))
    S.halt(E)
    S.snd('sw_l', 1.0, at=K); S.snd('flame', 0.8, at=K)
    D.fx('trail', 16, 'under', attach=K, off=(0, 16), len=8, w=9, scheme='fire', alpha=0.8)
    yield from D.move(K, x=E.x, y=E.y + 16, dur=2, e='in')
    hsf = S.impact(K, E, E.x, E.y + 14, 3, 'fire')
    yield from D.hitstop(4)
    n = B(38) - D.f
    x0, y0 = E.x, E.y
    gx = x0 + 60
    D.fx('lines_d', n + 2, 'screen', ang=62, n=40, alpha=0.6, speed=300)
    for i in range(1, n + 1):
        u = (i / n) ** 1.6
        E.x = x0 + (gx - x0) * u; E.y = y0 * (1 - u); E.rot -= 30
        K.x = E.x - 4; K.y = E.y + 16
        yield 1
    # ground explosion
    E.rot = 0; E.y = 0; E.air = False; E.pose('down', 0)
    K.y = 0; K.play('drill_impact', fps=14, loop='once')
    S.crash(gx, 1.6); S.boom(gx, 8, 1.3)
    D.fx('puff', 26, x=gx - 30, y=0, k='dust_xl', flip=True, vx=-1.0); D.fx('puff', 26, x=gx + 30, y=0, k='dust_xl', vx=1.0)
    D.flash(6, alpha=0.8)
    cam.follow(E, K, zmin=3.4, zmax=6.0, sp=0.3, sz=0.2)
    yield from D.hitstop(3)
    t = S.act(E, S.launch(E, 1, vx=8.0, vy=4.4, spin=22, bounce=False, then=None))
    yield 8
    S.idle(K, False)
    yield from D.join(t)
    yield from D.until(B(40), soft=6)
    # ---- P6 (894): a breather ---------------------------------------------------------------------------------------
    E.face = -1; K.face = 1; S.idle(K, False)
    E.play('getup', fps=11, loop='once')
    yield 9
    S.idle(E, False)
    S.bars(True, 6)
    cam.cut(cx=E.x - 16, cy=21, z=12.5, roll=3, hc=12, auto_hc=False); cam.to(44, 'lin', z=13.6)
    E.play('talk_2', fps=7, loop='loop'); E.face = -1
    yield from S.say('evan', "Pas mal. T'as progressé.", hold=14)
    cam.cut(cx=K.x + 16, cy=21, z=12.5, roll=-3, hc=12, auto_hc=False); cam.to(46, 'lin', z=13.6)
    E.play('idle'); K.play('talk', fps=7, loop='loop')
    yield from S.say('erzo', "Et toi, t'as ralenti.", hold=14)
    K.play('guard')
    S.bars(False, 5)
    yield from D.until(B(48) - 6, soft=6)
    # ---- P7 (987): Evan's blitz ------------------------------------------------------------------------------------
    n = B(49) - 2 - D.f
    cam.cut(cx=E.x - 14, cy=17, z=10.5, roll=-4, hc=10, auto_hc=False); cam.to(n, 'lin', z=12)
    E.play('wag_finger', fps=12, loop='once')
    yield 6
    E.play('peel_out', fps=30, loop='loop'); S.dusty(E, n - 6, 1, 'skid', back=-9)
    au = S.aura(E, 'blue', n, power=0.7)
    S.snd('sfx4/rev', 0.9, at=E)
    yield from D.until(B(49) - 2)
    cam.cut(cx=K.x, cy=cam.cyg(6.0), z=6.0, roll=0, hc=38, auto_hc=True)
    cam.follow(K, z=6.6, sp=0.3)
    E.trail_n = 4; E.trail_alpha = 0.55; E.trail_sil = (255, 150, 60)
    S.snd('sw_l', 0.9, at=E)
    # three passes: left, right, left
    for i, (side, mv) in enumerate([(-1, 'kick'), (1, 'back_kick'), (-1, 'kick_low')]):
        tx = K.x + side * 30
        E.play('run_fast_2', fps=30, loop='loop'); E.face = sgn(tx - E.x)
        D.fx('streak', 7, x=E.x, y=E.y + 16, x2=tx, y2=16, w=6, scheme='blue')
        yield from D.move(E, x=tx, dur=3, e='out')
        if mv == 'back_kick': E.face = 1
        yield from S.strike(E, K, mv, 'hit', power=2, hs=2, kb=dict(kind='flinch', dist=7, then=False), cancel=1 if i < 2 else -1, slide_in=(mv != 'back_kick'))
        if i < 2: K.play('turn_around', fps=24, loop='once')
    E.trail_n = 0
    # Erzo closes his eyes and reads the next one
    E.play('run_fast_2', fps=30, loop='loop'); E.face = 1
    yield from D.move(E, x=K.x + 170, dur=3, e='in')
    E.visible = False
    K.face = 1; K.pose('eyes_closed', 0)
    cam.follow(K, z=11.0, sp=0.5, sz=0.4, offy=4)
    D.bg = dict(D.bg, dim=0.45, dim_color=(40, 10, 30))
    D.fx('lines_r', 12, 'screen', x=K.x, y=22, n=30, inner=0.6, alpha=0.4, fadein=3)
    S.snd('f30/heartbeat_single', 0.9)
    yield from D.until(B(53) - 4)
    D.bg = dict(kind='world', variant='gold')
    D.fx('flare', 6, x=K.x + 5, y=K.y + 22, size=70, scheme='fire')
    cam.follow(E, K, zmin=4.6, zmax=8.6, sp=0.5, sz=0.4)
    E.visible = True; E.warp(K.x - 110, 0); E.face = 1; E.play('run_fast_2', fps=30, loop='loop')
    D.fx('streak', 6, x=E.x, y=16, x2=K.x - 40, y2=16, w=6, scheme='blue')
    D.go(D.move(E, x=K.x - 34, dur=3, e='lin'))
    K.face = -1
    yield from S.strike(K, E, 'lunge', 'hit', power=4, kb=dict(kind='none'), cancel=4, slide_in=False, cu=dict(dur=7, pal='orange', z=15))     # B(53)
    cam.follow(E, z=6.0, sp=0.5, sz=0.3)
    t = S.act(E, S.launch(E, -1, vx=11.0, vy=3.8, spin=26, then='feet'))
    yield 8
    yield from S.dash(K, E.x - 20, dur=max(4, B(56) - 6 - D.f), e='io', trail='fire')
    cam.follow(E, K, zmin=4.6, zmax=8.8, sp=0.35, sz=0.25)
    yield from D.join(t)
    # ---- P8 (1080): Erzo's barrage ---------------------------------------------------------------------------------
    yield from D.until(B(56) - 3, soft=8)
    E.face = 1; K.face = -1
    yield from D.move(K, x=E.x + 30, dur=3, e='out')
    K.play('combo', fps=30, loop='loop')
    cam.to(30, 'in', zmul=1.25)
    n = B(59) + 4 - D.f
    for i in range(n):
        if i % 3 == 0:
            hx = E.x + 9; hy = 12 + (i * 7) % 16
            D.fx('hit', 4, x=hx, y=hy, r=7, scheme='fire', streaks=4, ang=180)
            S.snd('hit_l' if i % 6 else 'hit_m', 0.8, at=E)
            S.hurt_pose(E); E.jit = 2.2; E.flash(1, 0.7)
            cam.shake(6, 4)
            D.fx('smear', 3, x=K.x - 4, y=hy - 1, r=20, w=5, a0=160, a1=200, scheme='fire', face=1)
        E.x -= 1.3; K.x -= 1.3
        if i % 4 == 0: D.fx('puff', 9, x=E.x - 5, y=0, k='dust_s', flip=True)
        yield 1
    cam.to(5, 'out', zmul=1.0)
    yield from S.strike(K, E, 'uppercut', 'hit', power=3, kb=dict(kind='none'), cancel=5, slide_in=False, scheme='fire')        # B(60)
    cam.follow(E, K, zmin=3.4, zmax=7.5, sp=0.4, sz=0.3)
    S.act(E, D.fly(E, -1.0, 12.5, g=0.6, spin=22))
    E.play('hurt_air', fps=16, loop='loop', air=True)
    S.idle(K, True)
    yield from D.until(B(61) + 2)
    # Evan recovers at the top and dives back with a flip kick; Erzo guards
    S.halt(E); E.rot = 0; E.air = False; E.face = 1
    E.play('air_tricks', fps=20, loop='once')
    D.fx('flare', 6, x=E.x, y=E.y + 16, size=60, scheme='blue')
    yield 5
    E.play('flip_kick', fps=0); E.pose('flip_kick', 1)
    D.fx('trail', 14, 'under', attach=E, off=(0, 14), len=8, w=8, scheme='blue', alpha=0.8)
    S.snd('sw_l', 0.9, at=E)
    K.play('guard')
    yield from D.move(E, x=K.x - 20, y=6, dur=max(2, B(62) - D.f), e='in')
    yield from S.strike(E, K, 'flip_kick', 'block', power=3, cancel=-1, slide_in=False)                                    # B(62)
    D.fx('ring', 10, 'under', x=K.x, y=0, r0=8, r1=70)
    E.play('backflip', fps=26, loop='once')
    t1 = D.go(D.move(E, dx=-56, y=0, dur=12, e='out', arc=26)); t2 = D.go(S.skid(K, 30, 12))
    yield from D.join(t1, t2)
    S.land_fx(E); S.idle(E, True); S.idle(K, True)
    yield from D.until(B(64), soft=4)
    # ---- P9 (1172): both power up ----------------------------------------------------------------------------------
    E.face = 1; K.face = -1
    n1 = 43
    cam.cut(cx=K.x - 6, cy=22, z=11.5, roll=5, hc=6, auto_hc=False); cam.to(n1, 'out', z=13.5)
    K.pose('fire_fist', 0)
    auk = S.aura(K, 'fire', 110, power=1.0, bolts=False)
    D.fx('ring', 12, 'under', x=K.x, y=0, r0=6, r1=80, width=3); D.decal('crack', K.x, 2, 26)
    D.fx('sparks', 60, 'over', x=K.x, y=4, n=26, speed=2.4, g=-0.12, ang=90, spread=70, scheme='fire')
    D.fx('lines_r', n1, 'screen', x=K.x, y=24, n=40, inner=0.5, alpha=0.6, fadein=4)
    D.fx('flare', 12, x=K.x - 12, y=K.y + 38, size=120, scheme='fire')
    cam.shake(8, n1); S.snd('fire', 0.9, at=K); S.snd('f30/charge_up_02', 0.7); S.snd('sfx4/rumble', 0.6, dur=3.4, fi=0.2, fo=0.5)
    yield n1
    cam.cut(cx=E.x + 6, cy=20, z=11.5, roll=-5, hc=6, auto_hc=False); cam.to(n1, 'out', z=13.5)
    E.play('taunt_lunge', fps=10, loop='once')
    aue = S.aura(E, 'blue', 70, power=1.0, bolts=True)
    D.fx('ring', 12, 'under', x=E.x, y=0, r0=6, r1=80, width=3); D.decal('crack', E.x, 2, 26)
    D.fx('sparks', 60, 'over', x=E.x, y=4, n=26, speed=2.4, g=-0.12, ang=90, spread=70, scheme='blue')
    D.fx('lines_r', n1, 'screen', x=E.x, y=22, n=40, inner=0.5, alpha=0.6, fadein=4)
    D.fx('flare', 12, x=E.x + 8, y=E.y + 24, size=110, scheme='blue')
    cam.shake(8, n1); S.snd('zap', 0.8, at=E); S.snd('f30/charge_up_04', 0.7)
    yield n1
    cam.cut(cx=(E.x + K.x) / 2, cy=30, z=4.4, roll=0, hc=7, auto_hc=False); cam.to(1274 - D.f, 'in', z=5.4)
    cam.shake(10, 1274 - D.f)
    D.fx('lines_r', 1274 - D.f, 'screen', sx=W / 2, sy=H * 0.6, n=50, inner=0.5, alpha=0.5, fadein=4)
    E.pose('boost_blast', 0); K.pose('fire_dash', 1)
    yield from D.until(1274)
    # ---- section B (42.46): comet vs flame ------------------------------------------------------------------------
    cam.cut(cx=(E.x + K.x) / 2, cy=cam.cyg(4.8), z=4.8, hc=38, auto_hc=True)
    cam.follow(E, K, zmin=4.2, zmax=9.0, sp=0.35, sz=0.25)
    mid = (E.x + K.x) / 2
    E.play('boost_blast', fps=10, loop='once', start=1); K.play('fire_dash', fps=8, loop='once', start=2)
    D.fx('trail', 40, 'under', attach=E, off=(0, 14), len=10, w=10, scheme='blue', alpha=0.9)
    D.fx('trail', 40, 'under', attach=K, off=(0, 14), len=10, w=10, scheme='fire', alpha=0.9)
    S.snd('sw_l', 1.0, at=E); S.snd('flame', 1.0, at=K); S.snd('f30/rocket_flyby_01', 0.6)
    S.dusty(E, 24, 1, 'skid', back=10); S.dusty(K, 24, 1, 'skid', back=10)
    D.fx('lines_d', 26, 'screen', ang=0, n=30, alpha=0.4, speed=320)
    t1 = D.go(D.move(E, x=mid - 17, dur=1300 - D.f, e='in3')); t2 = D.go(D.move(K, x=mid + 17, dur=1300 - D.f, e='in3'))
    yield from D.join(t1, t2)                                   # 1300 (43.33)
    S.stop(auk, 2); S.stop(aue, 2)
    E.pose('boost_blast', 2); K.pose('fire_dash', 4)
    yield from S.clash(E, K, x=mid, y=15, power=4, push=0)
    D.decal('crater', mid, 2, 30)
    # the lock: both push
    cam.follow(E, K, z=8.2, sp=0.4, sz=0.3)
    n = 1343 - D.f
    cam.to(n, 'in', zmul=1.45, roll=6)
    orb = D.fx('orb', n, 'over', x=mid, y=15, r=3, scheme='gold')
    D.fx('bolt', n, 'over', x=mid, y=15, r=44, n=4, scheme='gold')
    D.fx('lines_r', n, 'screen', x=mid, y=15, n=56, inner=0.34, alpha=0.6, fadein=4)
    S.snd('f30/elec_arc_sustained_01', 0.7, dur=n / 30.0, fo=0.15); S.snd('sfx4/rumble', 0.8, dur=n / 30.0, fo=0.2)
    for i in range(n):
        E.jit = 1.6; K.jit = 1.6
        orb['p']['r'] = 3 + 4 * (i / n)
        if i % 2 == 0:
            D.fx('sparks', 8, x=mid, y=15, n=9, speed=7, scheme='gold' if i % 4 else 'blue')
        if i % 6 == 0:
            D.fx('ring', 10, 'under', x=mid, y=0, r0=10, r1=90, width=2.5)
            D.fx('debris', 22, x=mid + (i % 12 - 6) * 5, y=2, n=5, speed=5, pal='rock', spread=120)
        if i % 9 == 0: S.snd('zap', 0.6, at=mid)
        cam.shake(5 + 10 * i / n, 2)
        yield 1
    # 44.80: it blows
    cam.to(4, 'out', zmul=1.0, roll=0)
    S.boom(mid, 14, 1.5); D.flash(7, alpha=0.95)
    yield from S.kw_frames(mid, 15, 2)
    cam.follow(E, K, zmin=3.8, zmax=8.6, sp=0.4, sz=0.3)
    t1 = S.act(E, S.launch(E, -1, vx=9.5, vy=3.4, spin=24, then='feet')); t2 = S.act(K, S.launch(K, 1, vx=9.5, vy=3.4, spin=24, then='feet'))
    yield from D.join(t1, t2)
    yield from D.until(1393 - 8, soft=4)
    # 46.43: Evan's kick into the guard (close)
    yield from S.dash(E, K.x - 34, dur=4, trail='blue')
    cam.follow(E, K, z=9.5, sp=0.6, sz=0.5); cam.roll = -7
    yield from S.strike(E, K, 'kick', 'block', power=3, cancel=4)                                                    # 1393
    yield from D.until(1405 - 4, soft=3)
    # 46.82: Erzo's straight -- Evan is already behind him
    cam.roll = 6
    D.go(S.strike(K, E, 'straight', 'whiff', cancel=6, slide_in=False))
    yield 3
    S.tele(E, K.x + 26); E.face = -1; E.pose('kick', 1)
    yield from D.until(1416 - 4, soft=3)
    cam.roll = -4
    yield from S.strike(E, K, 'kick', 'hit', power=2, kb=dict(kind='slide', dist=30, dur=10, then=False), cancel=3)   # 1416
    S.idle(E, True)
    yield from D.until(1433 - 8, soft=3)
    # 47.78 / 47.97: Erzo turns and answers twice
    cam.roll = 0; cam.follow(E, K, zmin=4.4, zmax=9.0, sp=0.4, sz=0.3)
    K.face = 1; K.play('turn_around', fps=30, loop='once', start=4)
    yield 4
    yield from D.move(K, x=E.x - 31, dur=max(1, 1433 - 3 - D.f), e='in')
    yield from S.strike(K, E, 'jab', 'hit', power=2, hs=2, kb=dict(kind='flinch', dist=6, then=False), cancel=-1)       # 1433
    yield from D.until(1439 - 4, soft=3)
    yield from S.strike(K, E, 'straight', 'hit', power=3, kb=dict(kind='slide', dist=44, dur=10), cancel=3)             # 1439
    S.idle(K, True)
    # 48.36 / 48.75 / 49.53 / 49.91 / 50.29: five clashes, closer and closer
    plan = [(1451, 3, 0, 6.6, 'blue'), (1463, 3, 0, 7.6, 'fire'), (1486, 3, 34, 8.6, 'blue'), (1497, 3, 60, 9.8, 'fire'), (1509, 4, 0, 11.0, 'white')]
    for i, (fr, pw, yy, zz, sc) in enumerate(plan):
        mid = (E.x + K.x) / 2
        cam.follow(E, K, z=zz, sp=0.6, sz=0.5); cam.roll = (-6, 7, -8, 9, 0)[i]
        pre = 3
        yield from D.until(fr - pre, soft=3)
        E.face = 1; K.face = -1
        if yy == 0:
            E.play('run_fast_2', fps=30, loop='loop'); K.play('run_fast', fps=30, loop='loop')
        else:
            E.play('spin', fps=30, loop='loop', air=True); K.play('spin', fps=30, loop='loop', air=True)
        D.fx('streak', 6, x=E.x, y=E.y + 16, x2=mid - 20, y2=yy + 16, w=6, scheme='blue'); D.fx('streak', 6, x=K.x, y=K.y + 16, x2=mid + 20, y2=yy + 16, w=6, scheme='fire')
        t1 = D.go(D.move(E, x=mid - 20, y=yy, dur=pre, e='in')); t2 = D.go(D.move(K, x=mid + 20, y=yy, dur=pre, e='in'))
        yield from D.join(t1, t2)
        E.rot = K.rot = 0; E.air = K.air = False
        E.pose('kick', 4) if i % 2 == 0 else E.pose('flip_kick', 1)
        K.pose('punch_2', 4) if i % 2 == 0 else K.pose('lunge_punch', 2)
        yield from S.clash(E, K, x=mid, y=yy + 18, power=pw, push=0, schemes=(sc,), hs=4)
        if i < 4:
            # recoil
            rd = max(2, min(6, plan[i + 1][0] - D.f - 3))
            t1 = D.go(D.move(E, dx=-36, y=0 if i != 2 else 60, dur=rd, e='out', arc=10 if yy == 0 else 0)); t2 = D.go(D.move(K, dx=36, y=0 if i != 2 else 60, dur=rd, e='out', arc=10 if yy == 0 else 0))
            E.play('backflip', fps=30, loop='once', start=2) if yy == 0 else None
            yield from D.join(t1, t2)
            if yy == 0 and i != 2: S.idle(E, True); S.idle(K, True)
    cam.roll = 0
    cam.follow(E, K, zmin=3.6, zmax=7.0, sp=0.3, sz=0.2)
    t1 = D.go(S.skid(E, 60, 8)); t2 = D.go(S.skid(K, 60, 8))
    yield from D.join(t1, t2)
    # last charge
    E.play('peel_out', fps=30, loop='loop'); K.pose('dash_punch', 2)
    S.aura(E, 'blue', 10, power=0.8); S.aura(K, 'fire', 10, power=0.8)
    yield from D.until(1526, soft=4)
    mid = (E.x + K.x) / 2
    D.go(S.dash(E, mid - 26, dur=1531 - D.f + 2, e='in', trail='blue')); D.go(S.dash(K, mid + 26, dur=1531 - D.f + 2, e='in', trail='fire'))
    yield from D.until(1531)


# =====================================================================================================================
# ACT 2 — Metallix (51.0 .. 88.3 s).  Phrase hits every 93 frames: 1716 1809 1901 1994 2087 2180 2273 2366 2459 2552 2645
# =====================================================================================================================
def eyes(S, a, dur=10, size=60, dx=1.6, dy=41.0, layer='screen'):
    D = S.D
    D.fx('flare', dur, layer, x=a.x + a.face * (dx - 2.2), y=a.y + dy, size=size, scheme='red', halo=False)
    D.fx('flare', dur, layer, x=a.x + a.face * (dx + 2.2), y=a.y + dy, size=size, scheme='red', halo=False)


def arrival(S):
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    yield from D.until(1531, soft=2)
    mid = (E.x + K.x) / 2
    # ---- the beam from nowhere
    cam.cut(cx=mid + 30, cy=cam.cyg(3.4) + 20, z=3.4, roll=0, hc=38, auto_hc=True)
    ang = math.degrees(math.atan2(-380.0, -420.0))
    D.fx('beam', 6, 'over', x=mid + 420, y=380, ang=ang, ln=567, w=8, grow=2, scheme='pink', fade=2)
    S.snd('f30/energy_cannon_blast', 1.0); S.snd('laser', 0.7)
    yield 2
    E.pose('startled', 1); K.pose('hurt', 0)
    yield from S.kw_frames(mid, 6, 2)
    S.boom(mid, 10, 1.9); D.flash(8, alpha=1.0)
    S.snd('expl_l', 1.0); S.snd('boom_l', 1.0)
    D.decal('crater', mid, 4, 34)
    cam.follow(E, K, zmin=2.8, zmax=6.0, sp=0.3, sz=0.2)
    S.act(E, S.launch(E, -1, vx=8.5, vy=7.5, spin=26, then=None))
    S.act(K, S.launch(K, 1, vx=8.5, vy=7.5, spin=26, then=None))
    D.fx('puff', 60, x=mid, y=0, k='smoke_xl', scale=1.4, vy=0.25)
    D.fx('puff', 60, x=mid - 40, y=0, k='dust_xl', scale=1.2, vx=-0.4, delay=4)
    D.fx('puff', 60, x=mid + 40, y=0, k='dust_xl', scale=1.2, vx=0.4, delay=6, flip=True)
    yield 8
    smoke_to(S, 0.92, 46)
    S.snd('sfx4/rumble', 0.5, dur=4.0, fi=0.3, fo=1.5)
    yield from D.until(1600)
    # ---- inside the smoke
    smoke_to(S, 0.55, 8)
    K.face = -1; K.pose('sit_dazed', 0); K.rot = 0; K.air = False
    cam.cut(cx=K.x - 10, cy=17, z=12, roll=-3, hc=9, auto_hc=False); cam.to(46, 'lin', z=13.2)
    K.play('sit_dazed', fps=7, loop='once')
    yield 10
    yield from S.say('erzo', "Putain, c'était quoi ÇA ?!", hold=10, cps=2.0)
    E.face = 1; E.rot = 0; E.air = False; E.play('getup', fps=10, loop='once')
    cam.cut(cx=E.x + 10, cy=19, z=12, roll=3, hc=11, auto_hc=False); cam.to(46, 'lin', z=13.2)
    yield 8
    E.play('nervous', fps=6, loop='pingpong')
    yield from S.say('evan', "C'est pas moi, j'te jure !", hold=8, cps=2.0)
    S.idle(E, False); S.idle(K, False); K.face = 1; K.pose('idle', 0)
    # ---- a shape in the smoke
    M.visible = True; M.warp(mid + 130, 0); M.face = -1; M.pose('idle_glare'); M.sil = (14, 10, 16); M.shadow = False
    smoke_to(S, 0.45, 6)
    cam.cut(cx=M.x, cy=31, z=6.2, roll=0, hc=22, auto_hc=False); cam.to(1716 - D.f, 'in', z=9.0)
    D.fx('motes', 1716 - D.f, 'top', kind='dust', n=18, wind=(-3.0, -0.6), size=0.7, alpha=0.6, fadein=10)
    S.snd('f30/heartbeat_single', 1.0); S.snd('f30/heartbeat_single', 0.8, delay=12)
    yield from D.until(1716, soft=4)
    # ---- red eyes (57.19)
    eyes(S, M, 18, 80)
    cam.punch(0.08); cam.shake(8, 8)
    S.snd('boom_low', 0.9); S.snd('f30/scan_beep_01', 0.8); S.snd('servo', 0.7)
    yield 10
    # ---- Metallix's POV: HUD scan
    smoke_to(S, 0.22, 6)
    E.face = 1; K.face = -1
    E.warp(M.x - 150, 0); K.warp(M.x - 100, 0)
    S.idle(E, True); S.idle(K, True)
    E.play('look_up', fps=6, loop='once')
    M.visible = False
    cam.cut(cx=(E.x + K.x) / 2, cy=22, z=9.0, roll=0, hc=18, auto_hc=False); cam.to(1809 - D.f, 'lin', z=10.5)
    n = 1809 - D.f
    def lock(start):
        return lambda i, s=start: min(1.0, max(0.0, (i - s) / 18.0))
    def msg(i):
        if i < 26: return 'ANALYSE EN COURS' + '.' * ((i // 5) % 4)
        if i < 52: return 'EVAN  //  VITESSE : MAXIMALE'
        if i < 70: return 'ERZO  //  FORCE : ELEVEE'
        return '[DONNEES COPIEES]'
    hud_track(S, n, [(E, 'EVAN', lock(8), lambda i: 'VITESSE  %d%%' % min(99, i * 3) if i > 26 else ''), (K, 'ERZO', lock(30), lambda i: 'FORCE  %d%%' % min(94, (i - 30) * 3) if i > 50 else '')],
              msg=msg, prog=lambda i: min(1.0, i / 76.0))
    S.snd('f30/scan_computer_bleeps_loop', 0.6, dur=n / 30.0, fo=0.3)
    S.snd('f30/scan_beep_01', 0.7, delay=26); S.snd('f30/scan_beep_01', 0.7, delay=48); S.snd('vd/robot_data_chirp_01', 0.8, delay=70)
    yield from D.until(1809, soft=3)
    # ---- "??????"
    M.visible = True
    smoke_to(S, 0.5, 5)
    cam.cut(cx=M.x - 14, cy=36, z=9.5, roll=-4, hc=26, auto_hc=False); cam.to(1901 - D.f, 'lin', z=10.5)
    eyes(S, M, 40, 50)
    yield 4
    yield from S.say('unknown', 'Deux cibles. Parfait.', hold=1901 - D.f - 18, cps=1.6)
    yield from D.until(1901, soft=4)
    # ---- the smoke is blown away (63.38)
    smoke_to(S, 0.0, 16)
    M.sil = None; M.shadow = True
    D.decal('scorch', M.x, 6, 46); D.decal('crater', M.x, 4, 26)
    for i in range(6):
        D.fx('puff', 12, x=M.x + (-8 if i % 2 else 8), y=0, k='fire_m', delay=i * 2, flip=i % 2 == 0)
    D.fx('ring', 18, 'under', x=M.x, y=0, r0=10, r1=220, width=4)
    D.fx('lines_r', 18, 'screen', x=M.x, y=26, n=60, inner=0.3, alpha=0.75, fadeout=8)
    D.flash(6, alpha=0.6)
    S.snd('f30/rocket_launch_02', 1.0, dur=2.2, fo=0.6); S.snd('boom_l', 0.9); S.snd('sfx4/wind_gust', 0.8, dur=2.5, fo=1.0)
    mix_to(S, 'storm', 0.88, 70)
    cam.cut(cx=(E.x + M.x) / 2, cy=cam.cyg(3.3) + 6, z=3.3, roll=0, hc=38, auto_hc=True); cam.to(24, 'out', z=3.8, cy=cam.cyg(3.8) + 6)
    M.pose('idle_glare')
    E.face = 1; K.face = 1
    S.idle(E, True); S.idle(K, True)
    yield 24
    # ---- hero shot: the big Metallix
    MP = D.actor('mp', 'metallix', M.x, 0, -1, mid=80)
    MP.raw((29, 0), faces='R'); MP.shadow = False
    M.visible = False; E.visible = False; K.visible = False
    cam.cut(cx=MP.x - 4, cy=96, z=5.6, roll=-5, hc=12, auto_hc=False); cam.to(34, 'out', z=6.6, cy=100)
    au = S.aura(MP, 'red', 34, h=170, w=60, power=0.3)
    D.fx('lines_r', 34, 'screen', x=MP.x, y=110, n=40, inner=0.55, alpha=0.55, fadein=6)
    yield 6
    D.fx('flare', 14, 'over', x=MP.x - 15, y=97, size=130, scheme='red')
    S.snd('servo', 0.9); S.snd('f30/metal_clang_02', 0.6)
    yield from D.until(1960, soft=4)
    MP.visible = False; M.visible = True; E.visible = True; K.visible = True
    # ---- roar
    M.play('roar', fps=6, loop='once')
    cam.cut(cx=M.x, cy=34, z=8.0, roll=4, hc=16, auto_hc=False); cam.to(1994 - D.f, 'out', z=9.4)
    cam.shake(16, 1994 - D.f)
    S.aura(M, 'red', 1994 - D.f + 4, power=1.0, bolts=True)
    D.fx('ring', 14, 'under', x=M.x, y=0, r0=10, r1=110, width=3); D.decal('crack', M.x, 2, 34)
    D.fx('debris', 30, x=M.x, y=3, n=16, speed=6, pal='rock', spread=150)
    D.fx('lines_r', 1994 - D.f, 'screen', x=M.x, y=40, n=56, inner=0.45, alpha=0.7)
    S.snd('f30/explosion_electric_boom', 0.7, dur=1.4, fo=0.5); S.snd('thunder', 0.7); S.snd('vd/robot_voice_02', 0.9)
    yield from D.until(1994, soft=3)
    # ---- introductions
    M.pose('idle_3q_glare')
    cam.cut(cx=M.x - 14, cy=36, z=9.0, roll=-3, hc=20, auto_hc=False); cam.to(52, 'lin', z=9.8)
    yield from S.say('metallix', "Je suis Metallix. Vos données m'appartiennent.", hold=16, cps=1.8)
    cam.cut(cx=E.x + 10, cy=19, z=12, roll=3, hc=11, auto_hc=False); cam.to(40, 'lin', z=13)
    E.face = 1; E.play('shrug', fps=4, loop='pingpong')
    yield from S.say('evan', "Il sort d'où, ce grille-pain ?", hold=8, cps=2.1)
    cam.cut(cx=K.x + 10, cy=19, z=12, roll=-3, hc=11, auto_hc=False); cam.to(40, 'lin', z=13)
    K.face = 1; K.play('fist_palm', fps=12, loop='once')
    yield from S.say('erzo', 'On était occupés, là ! DÉGAGE !', hold=4, cps=2.2)
    # stand-off: low angle, Erzo powers up and walks forward
    cam.cut(cx=(K.x + M.x) / 2 - 20, cy=26, z=4.6, roll=0, hc=6, auto_hc=False); cam.to(2150 - D.f, 'lin', z=5.6, cx=(K.x + M.x) / 2)
    K.pose('fire_fist', 0)
    au = S.aura(K, 'fire', 2150 - D.f + 6, power=0.9)
    D.fx('ring', 12, 'under', x=K.x, y=0, r0=6, r1=60, width=2.5); D.decal('crack', K.x, 2, 22)
    D.fx('sparks', 50, 'over', x=K.x, y=4, n=20, speed=2.2, g=-0.1, ang=90, spread=60, scheme='fire')
    S.snd('fire', 0.8, at=K); S.snd('sfx4/wind_gust', 0.6, dur=2.0, fo=0.8)
    D.fx('motes', 2150 - D.f, 'top', kind='ember', n=16, wind=(2.0, -3.0), alpha=0.8, fadein=8)
    yield 22
    K.play('guard_walk', fps=8, loop='loop')
    def walk():
        for i in range(2150 - D.f):
            K.x += 0.9
            if i % 9 == 0: S.snd('step', 0.35, at=K)
            yield 1
    D.go(walk())
    yield 12
    M.pose('idle_3q_glare'); eyes(S, M, 10, 40)
    S.snd('servo', 0.6, at=M)
    yield from D.until(2150, soft=6)
    S.stop(au, 4)


def mtx_fight(S):
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    # ---- Erzo charges, Metallix doesn't even move
    cam.cut(cx=(K.x + M.x) / 2, cy=cam.cyg(5.4), z=5.4, roll=0, hc=38, auto_hc=True)
    cam.follow(K, M, zmin=4.4, zmax=8.6, sp=0.35, sz=0.25)
    M.pose('idle_glare'); M.face = -1
    yield from S.dash(K, M.x - 46, dur=2172 - 6 - D.f, e='in', trail='fire')
    yield from S.strike(K, M, 'lunge', 'block', power=3, cancel=-1)
    M.pose('cross_arms'); M.jit = 0.5
    S.snd('clang', 0.9, at=M)
    yield from D.until(2176, soft=3)
    M.pose('idle_glare')
    cam.follow(K, M, z=9.0, sp=0.5, sz=0.4)
    yield from D.until(2178)
    yield from S.strike(M, K, 'heavy', 'hit', power=4, kb=dict(kind='none'), cancel=4, slide_in=False, cu=dict(dur=7, pal='red', z=13))   # 2180
    cam.follow(K, z=4.0, sp=0.45, sz=0.3)
    t = S.act(K, S.launch(K, -1, vx=16.0, vy=6.0, spin=30, bounce=True, down_t=40, then=None))
    D.fx('trail', 24, 'under', attach=K, off=(0, 14), len=10, w=7, scheme='fire', alpha=0.6)
    yield 26
    S.snd('smash', 0.8, at=K)
    # ---- Evan's turn
    cam.cut(cx=E.x + 8, cy=19, z=11, roll=4, hc=10, auto_hc=False); cam.to(20, 'out', z=12)
    E.face = 1; E.play('startled', fps=12, loop='once')
    yield 8
    E.play('taunt_lunge', fps=16, loop='once')
    D.fx('flare', 8, x=E.x + 6, y=E.y + 25, size=70, scheme='blue')
    yield from D.until(2222, soft=6)
    cam.cut(cx=(E.x + M.x) / 2, cy=cam.cyg(5.0), z=5.0, roll=0, hc=38, auto_hc=True)
    cam.follow(E, M, zmin=4.0, zmax=8.6, sp=0.4, sz=0.3)
    M.face = -1
    yield from S.dash(E, M.x - 40, dur=6, e='in', trail='blue')
    # Metallix vanishes, Evan's kick hits air
    D.go(S.strike(E, None, 'kick', 'whiff', cancel=6, slide_in=False))
    yield 2
    S.tele(M, E.x + 48, scheme='pink'); M.face = -1
    S.snd('tele', 0.8, at=M)
    yield 7
    E.look(M)
    yield from S.strike(M, E, 'kick_side', 'hit', power=3, kb=dict(kind='slide', dist=60, dur=14), cancel=6, slide_in=False)
    M.pose('idle_glare')
    yield from D.until(2273 - 30, soft=4)
    # ---- spin dash vs one hand (75.77)
    E.face = 1; M.face = -1
    cam.cut(cx=E.x - 10, cy=14, z=10, roll=-4, hc=8, auto_hc=False); cam.to(20, 'lin', z=11)
    E.play('spin_dash', fps=30, loop='loop')
    sw = D.fx('swirl', 60, 'over', attach=E, off=(0, 10), r=15, scheme='blue')
    S.dusty(E, 20, 1, 'skid', back=-9); S.snd('sfx4/rev', 0.9, at=E)
    yield 20
    cam.cut(cx=(E.x + M.x) / 2, cy=cam.cyg(6.0), z=6.0, roll=0, hc=38, auto_hc=True)
    cam.follow(E, M, zmin=5.0, zmax=9.0, sp=0.4, sz=0.3)
    S.snd('sw_l', 0.9, at=E)
    D.fx('trail', 20, 'under', attach=E, off=(0, 10), len=10, w=9, scheme='blue', alpha=0.85)
    yield from D.move(E, x=M.x - 26, dur=max(2, 2273 - D.f), e='in')
    M.pose('claw_flex'); M.jit = 1.0
    S.impact(E, M, M.x - 14, 14, 3, 'white')
    S.snd('clang', 1.0, at=M)
    n = 40
    cam.to(n, 'in', zmul=1.6)
    for i in range(n):
        E.x = M.x - 26 + (0.8 if i % 2 else -0.8); E.jit = 1.2
        if i % 2 == 0:
            D.fx('sparks', 7, x=M.x - 14, y=14, n=8, speed=6, ang=150, spread=100, scheme='gold')
            D.fx('hit', 3, x=M.x - 14, y=14, r=5, scheme='white', streaks=4)
        if i % 6 == 0: S.snd('block', 0.5, at=M, rate=1.2)
        if i == 10:
            hud_track(S, 26, [(E, 'SPIN DASH', 1.0, 'ANALYSE...')], msg='[DONNEES COPIEES]', prog=None, amt=1.0)
            S.snd('vd/robot_data_chirp_01', 0.9); S.snd('f30/scan_beep_01', 0.8)
        yield 1
    D.stop_fx(sw)
    cam.to(5, 'out', zmul=1.0)
    # throws him off
    M.pose('punch_heavy', 2)
    S.impact(M, E, M.x - 22, 16, 2, 'pink')
    S.act(E, S.launch(E, -1, vx=7.0, vy=5.0, spin=24, then='feet'))
    yield 16
    # copied spin dash
    M.play('spin_start', fps=10, loop='once')
    yield 6
    M.play('spin_charge', fps=30, loop='loop')
    S.snd('sfx4/rev', 1.0, at=M, rate=0.8)
    S.dusty(M, 14, 1, 'skid', back=-14, scale=1.4)
    sw2 = D.fx('swirl', 40, 'over', attach=M, off=(0, 18), r=24, scheme='pink')
    yield from D.until(2366 - 5, soft=4)
    M.play('spin', fps=30, loop='loop')
    D.fx('trail', 16, 'under', attach=M, off=(0, 18), len=10, w=13, scheme='pink', alpha=0.85)
    S.snd('sw_l', 1.0, at=M)
    yield from D.move(M, x=E.x + 24, dur=5, e='in')
    D.stop_fx(sw2)
    hs = S.impact(M, E, E.x + 4, 16, 4, 'pink')
    S.hurt_pose(E)
    yield from S.kw_frames(E.x, 16, 2)
    yield from S.impact_cu(M, E, E.x + 4, 16, dur=6, z=13, pal='purple')
    M.pose('idle_glare'); M.face = -1
    cam.follow(E, z=4.2, sp=0.45, sz=0.3)
    t = S.act(E, S.launch(E, -1, vx=13.0, vy=7.0, spin=28, bounce=True, down_t=10, then=None))
    yield 24
    # ---- Erzo drops from the sky
    K.warp(M.x - 20, 260); K.face = 1; K.rot = 0; K.air = False; K.visible = True
    K.play('drill_dive', fps=12, loop='once')
    cam.cut(cx=M.x, cy=cam.cyg(4.4) + 30, z=4.4, roll=0, hc=38, auto_hc=True)
    cam.follow(K, M, zmin=3.4, zmax=7.5, sp=0.5, sz=0.4)
    S.snd('sw_l', 1.0, at=K); S.snd('flame', 0.9, at=K)
    D.fx('trail', 16, 'under', attach=K, off=(0, 16), len=8, w=9, scheme='fire', alpha=0.8)
    yield from D.move(K, x=M.x - 4, y=40, dur=8, e='in')
    S.tele(M, M.x + 70, scheme='pink'); M.face = -1
    yield from D.move(K, y=0, dur=3, e='in')
    K.play('drill_impact', fps=16, loop='once')
    S.crash(K.x, 1.4); S.boom(K.x, 6, 1.1)
    yield 8
    S.idle(K, True); K.look(M)
    yield from D.until(2425, soft=6)
    yield from S.strike(M, K, 'jet_kick', 'hit', power=3, kb=dict(kind='launch', vx=8.0, vy=4.0, then='feet'), cancel=4)
    cam.follow(E, K, M, zmin=3.6, zmax=7.0, sp=0.35, sz=0.25)
    yield from D.until(2440, soft=8)
    # ---- both at once, saber slashes (81.96)
    E.rot = 0; E.air = False; S.idle(E, True); S.idle(K, True)
    E.warp(M.x - 120, 0); K.warp(M.x + 120, 0); E.face = 1; K.face = -1
    cam.cut(cx=M.x, cy=cam.cyg(4.6), z=4.6, roll=0, hc=38, auto_hc=True)
    cam.follow(E, K, M, zmin=4.0, zmax=8.0, sp=0.4, sz=0.3)
    t1 = D.go(S.dash(E, M.x - 30, dur=2459 - 4 - D.f, e='in', trail='blue')); t2 = D.go(S.dash(K, M.x + 30, dur=2459 - 4 - D.f, e='in', trail='fire'))
    M.pose('saber_raise')
    S.snd('f30/sword_blade_slide', 0.8, at=M)
    yield from D.join(t1, t2)
    E.pose('kick', 3); K.pose('punch_2', 3)
    yield 4
    M.play('saber_slashes', fps=14, loop='once')
    for k in range(3): S.snd('slash', 1.0, at=M, delay=k * 2)
    D.fx('smear', 7, x=M.x, y=28, r=40, w=14, a0=200, a1=-20, scheme='pink', face=1)
    D.fx('smear', 7, x=M.x, y=28, r=36, w=12, a0=200, a1=-20, scheme='pink', face=-1, delay=2)
    S.impact(M, E, E.x + 6, 18, 3, 'pink', quiet=True); S.impact(M, K, K.x - 6, 18, 3, 'pink')
    S.hurt_pose(E); S.hurt_pose(K)
    yield from S.kw_frames(M.x, 30, 2)
    yield from D.hitstop(4)
    cam.follow(E, K, M, zmin=2.8, zmax=6.0, sp=0.35, sz=0.25)
    S.act(E, S.launch(E, -1, vx=11.0, vy=6.0, spin=26, then=None))
    S.act(K, S.launch(K, 1, vx=11.0, vy=6.0, spin=26, then=None))
    yield 10
    M.pose('saber_stance')
    yield from D.until(2490, soft=6)
    # ---- arm cannon (85.06)
    M.pose('hover'); M.face = -1
    S.snd('f30/rocket_engine_loop', 0.6, at=M, dur=2.0, fi=0.2, fo=0.5)
    D.fx('puff', 10, x=M.x, y=0, k='fire_m'); D.fx('ring', 10, 'under', x=M.x, y=0, r0=6, r1=60)
    yield from D.move(M, y=70, dur=14, e='out')
    M.face = -1
    tx = (E.x + K.x) / 2
    M.pose('arm_cannon_aim')
    cam.cut(cx=M.x - 18, cy=M.y + 30, z=11, roll=-6, hc=M.y + 6, auto_hc=False); cam.to(2552 - 4 - D.f, 'lin', z=12.5)
    orb = D.fx('orb', 2552 - D.f, 'over', x=M.x - 22, y=M.y + 31, r=3, scheme='pink')
    D.fx('bolt', 2552 - D.f, 'over', x=M.x - 22, y=M.y + 31, r=14, n=2, scheme='pink')
    S.snd('f30/charge_up_02', 0.9, at=M)
    n = 2552 - 4 - D.f
    for i in range(n):
        orb['p']['r'] = 3 + 6 * i / n
        yield 1
    cam.cut(cx=(M.x + tx) / 2, cy=cam.cyg(3.2) + 30, z=3.2, roll=0, hc=38, auto_hc=True)
    M.play('arm_cannon', fps=14, loop='once', start=1)
    yield 4
    a = math.degrees(math.atan2(-(M.y + 31), tx - (M.x - 22)))
    D.fx('beam', 12, 'over', x=M.x - 22, y=M.y + 31, ang=a, ln=math.hypot(tx - M.x + 22, M.y + 31), w=7, grow=2, scheme='pink', fade=5)
    S.snd('f30/energy_blast_02', 1.0, dur=2.0, fo=0.6)
    yield 3
    S.boom(tx, 6, 2.0); D.decal('crater', tx, 4, 36)
    S.snd('expl_l', 1.0); S.snd('boom_l', 1.0)
    yield from S.kw_frames(tx, 10, 2)
    S.act(E, S.launch(E, -1, vx=5.0, vy=6.0, spin=20, then=None)); S.act(K, S.launch(K, 1, vx=5.0, vy=6.0, spin=20, then=None))
    smoke_to(S, 0.35, 10)
    yield 30
    smoke_to(S, 0.0, 30)
    M.pose('hover_front_crossed')
    cam.cut(cx=M.x, cy=M.y + 36, z=8.5, roll=3, hc=M.y - 2, auto_hc=False); cam.to(2640 - D.f, 'lin', z=9.5)
    yield 6
    yield from S.say('metallix', 'Insuffisant.', hold=24, cps=1.4)
    yield from D.until(2649, soft=8)


# =====================================================================================================================
# ACT 3 — team-up (88.3 .. 143.0 s)
# =====================================================================================================================
def teamup(S):
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    smoke_to(S, 0.0, 2)
    tx = (E.x + K.x) / 2
    E.warp(tx - 34, 0); K.warp(tx + 34, 0); E.face = 1; K.face = -1
    E.rot = K.rot = 0; E.air = K.air = False
    E.pose('down', 0); K.pose('knocked_down', 2)
    M.warp(tx + 300, 70); M.pose('hover_front_crossed')
    S.snd('sfx4/wind_amb', 0.45, dur=14.0, fi=1.0, fo=2.0)
    D.fx('motes', 3066 - D.f, 'top', kind='ember', n=12, wind=(1.5, -1.2), alpha=0.6, fadein=20, fadeout=20)
    # Evan on the ground
    cam.cut(cx=E.x + 4, cy=7, z=14, roll=-7, hc=5, auto_hc=False); cam.to(64, 'lin', z=15.5)
    D.fx('puff', 40, x=E.x + 18, y=0, k='smoke_m', scale=0.8, alpha=0.5, vy=0.3)
    yield 16
    yield from S.say('evan', "Erzo... t'es vivant ?", hold=10)
    cam.cut(cx=K.x - 4, cy=7, z=14, roll=7, hc=5, auto_hc=False); cam.to(60, 'lin', z=15.5)
    yield 4
    yield from S.say('erzo', 'Ouais... malheureusement.', hold=10)
    # both get up
    cam.cut(cx=tx, cy=cam.cyg(8.0), z=8.0, roll=0, hc=38, auto_hc=True); cam.to(150, 'lin', z=9.0, cy=cam.cyg(9.0))
    E.play('getup', fps=8, loop='once'); K.play('getup', fps=7, loop='once')
    S.snd('step', 0.4, at=E, delay=6); S.snd('step', 0.4, at=K, delay=10)
    yield 16
    S.idle(E, False); S.idle(K, False)
    K.play('talk', fps=7, loop='loop')
    yield from S.say('erzo', "Ce tas de ferraille copie tout ce qu'on fait.", hold=10)
    K.play('idle'); E.play('talk_2', fps=7, loop='loop'); E.face = 1
    yield from S.say('evan', "Alors on fait un truc qu'il peut pas copier.", hold=10)
    E.play('idle'); K.play('think', fps=6, loop='once')
    cam.cut(cx=K.x - 6, cy=21, z=13, roll=-3, hc=13, auto_hc=False); cam.to(40, 'lin', z=14)
    yield from S.say('erzo', '... Genre quoi ?', hold=6)
    cam.cut(cx=E.x + 6, cy=21, z=13, roll=3, hc=13, auto_hc=False); cam.to(46, 'lin', z=14.2)
    E.play('point', fps=10, loop='once')
    D.fx('flare', 8, x=E.x + 6, y=E.y + 25, size=60, scheme='blue')
    yield from S.say('evan', 'Se battre ENSEMBLE.', hold=12)
    cam.cut(cx=tx, cy=cam.cyg(9.0), z=9.0, roll=0, hc=38, auto_hc=True); cam.to(3060 - D.f, 'lin', z=10.5, cy=cam.cyg(10.5))
    K.play('cross_arms', fps=4, loop='loop'); E.play('idle')
    yield from S.say('erzo', "Pff... juste pour cette fois.", hold=6)
    # Metallix cuts in from above
    M.warp(tx + 120, 80); M.face = -1; M.pose('hover_front_crossed'); M.shadow = False
    cam.cut(cx=M.x, cy=M.y + 36, z=7.5, roll=-4, hc=M.y - 4, auto_hc=False); cam.to(60, 'lin', z=8.4)
    eyes(S, M, 10, 46, dx=-1.0, dy=45.8)
    S.snd('servo', 0.6, at=M)
    yield 6
    yield from S.say('metallix', 'Probabilité de victoire : 0 %.', hold=10, cps=1.8)
    cam.cut(cx=E.x + 8, cy=21, z=12.5, roll=3, hc=13, auto_hc=False); cam.to(50, 'lin', z=13.5)
    E.face = 1; E.play('wag_finger', fps=10, loop='pingpong')
    yield from S.say('evan', "J'adore quand on me dit ça.", hold=8)
    cam.cut(cx=K.x - 8, cy=21, z=12.5, roll=-3, hc=13, auto_hc=False); cam.to(50, 'lin', z=13.5)
    K.face = 1; K.play('fist_palm', fps=10, loop='once')
    yield from S.say('erzo', 'Et toi, tu parles trop.', hold=4)
    # Evan walks up and holds out his hand; Erzo hesitates
    cam.cut(cx=tx, cy=15, z=7.4, roll=0, hc=7, auto_hc=False); cam.to(3066 - D.f, 'lin', z=10.2, cy=19)
    E.face = 1; K.face = -1
    E.play('walk', fps=9, loop='loop'); K.play('cross_arms', fps=3, loop='loop')
    def approach():
        while E.x < K.x - 40:
            E.x += 0.9
            if int(E.x) % 9 == 0: S.snd('step', 0.3, at=E)
            yield 1
        E.play('reach_out', fps=7, loop='once', start=2)
    D.go(approach())
    yield from D.until(3036, soft=6)
    K.play('uncross_arms', fps=6, loop='once')
    yield from D.until(3056, soft=4)
    K.play('punch', fps=18, loop='once')
    yield from D.until(3066, soft=2)
    E.pose('reach_out', 5); K.pose('punch', 3)
    E.x = K.x - 34
    cx = (E.x + K.x) / 2
    D.fx('hit', 6, x=cx, y=19, r=10, scheme='gold', streaks=14)
    D.fx('ring', 14, x=cx, y=19, r0=4, r1=60, flat=1.0, width=2.5)
    D.fx('ring', 16, 'under', x=cx, y=0, r0=8, r1=120, width=3)
    D.flash(6, alpha=0.7)
    cam.punch(0.12); cam.shake(12, 10)
    S.snd('hit_h', 0.9); S.snd('boom_l', 0.8); S.snd('f30/power_up_boost', 0.8)
    aue = S.aura(E, 'blue', 70, power=0.9, bolts=True); auk = S.aura(K, 'fire', 70, power=0.9)
    D.fx('lines_r', 20, 'screen', x=cx, y=19, n=56, inner=0.35, alpha=0.7, fadeout=8)
    mix_to(S, 'gold', 0.35, 40)
    yield 18
    # turn toward Metallix
    E.face = 1; K.face = 1
    S.idle(E, True); S.idle(K, True)
    cam.cut(cx=E.x - 30, cy=17, z=7.5, roll=-3, hc=6, auto_hc=False); cam.to(26, 'lin', cx=E.x + 10, z=8.2)
    yield 26
    # Metallix lands
    M.warp(K.x + 200, 70); M.face = -1; M.pose('hover')
    cam.cut(cx=M.x, cy=cam.cyg(6.0) + 20, z=6.0, roll=0, hc=38, auto_hc=True)
    cam.follow(M, z=6.0, sp=0.3)
    yield from D.move(M, y=0, dur=10, e='in')
    M.pose('idle_glare')
    S.land_fx(M, big=True); S.snd('stomp', 1.0, at=M); D.decal('crack', M.x, 2, 26)
    eyes(S, M, 10, 50)
    yield 14


def team_attack(S):
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    # ---- the charge, side by side; Metallix fires
    E.warp(M.x - 320, 0); K.warp(M.x - 300, 0); E.face = K.face = 1; M.face = -1
    cam.cut(cx=E.x + 40, cy=cam.cyg(5.4), z=5.4, roll=0, hc=38, auto_hc=True)
    cam.follow(E, K, z=5.4, sp=0.5, offx=60)
    E.play('run_fast_2', fps=26, loop='loop'); K.play('run_fast', fps=24, loop='loop')
    S.dusty(E, 60, 3); S.dusty(K, 60, 3)
    D.fx('trail', 60, 'under', attach=E, off=(0, 16), len=8, w=5, scheme='blue', alpha=0.5)
    D.fx('trail', 60, 'under', attach=K, off=(0, 16), len=8, w=5, scheme='fire', alpha=0.5)
    S.snd('sfx4/run_steps', 0.5, dur=2.0, fo=0.4)
    def run(a, sp, n):
        for i in range(n):
            a.x += sp
            yield 1
    D.go(run(E, 4.2, 56)); D.go(run(K, 4.2, 56))
    M.pose('arm_cannon_aim')
    for i in range(3):
        yield 10
        tgt = (E if i % 2 == 0 else K)
        D.go(shot(S, M.x - 22, 31, tgt.x + 4.2 * 8, 4, 8, 'pink', 5, 0.7))
        M.play('arm_cannon', fps=14, loop='once', start=1)
        yield 6
        # dodge
        if tgt is E:
            D.go(S.hop(E, x=E.x + 30, dur=10, h=30)); 
        else:
            K.play('jump', fps=18, loop='once'); D.go(D.move(K, dy=0, dur=10, e='lin', arc=26))
        yield 2
    yield 6
    E.play('run_fast_2', fps=26, loop='loop'); K.play('run_fast', fps=24, loop='loop')
    yield from D.until(3196, soft=6)
    # ---- the fastball: Evan curls up, Erzo punches him like a baseball
    cam.cut(cx=K.x + 10, cy=17, z=10, roll=-5, hc=8, auto_hc=False); cam.to(20, 'lin', z=11)
    E.warp(K.x + 26, 18); E.face = 1; E.play('spin', fps=30, loop='loop', air=True)
    K.face = 1; K.play('punch_2', fps=18, loop='once')
    S.snd('sw_m', 0.7, at=K)
    yield 10
    K.pose('punch_2', 4)
    S.impact(K, E, E.x - 6, 18, 2, 'fire')
    S.snd('kick', 0.8, at=E)
    yield from D.hitstop(3)
    cam.cut(cx=E.x + 60, cy=cam.cyg(6.5), z=6.5, roll=0, hc=38, auto_hc=True)
    cam.follow(E, M, zmin=5.0, zmax=9.0, sp=0.5, sz=0.4)
    D.fx('trail', 30, 'under', attach=E, off=(0, 16), len=10, w=10, scheme='blue', alpha=0.9)
    S.snd('sw_l', 1.0, at=E)
    M.pose('saber_stance')
    S.snd('f30/sword_blade_slide', 0.7, at=M)
    yield from D.move(E, x=M.x - 26, y=24, dur=6, e='in')
    # grind against the saber
    S.impact(E, M, M.x - 14, 26, 2, 'white')
    S.snd('sclash', 1.0, at=M)
    for i in range(14):
        E.x = M.x - 26 + (0.8 if i % 2 else -0.8); E.jit = 1.0; M.jit = 0.8
        if i % 2 == 0: D.fx('sparks', 7, x=M.x - 14, y=26, n=8, speed=6, ang=150, spread=90, scheme='purple')
        if i % 4 == 0: S.snd('block', 0.5, at=M, rate=1.2)
        if i == 2:
            K.warp(M.x - 110, 0); K.face = 1; K.play('run_fast', fps=26, loop='loop')
            D.go(S.dash(K, M.x - 22, dur=10, e='in', trail='fire'))
        yield 1
    # Erzo's flaming uppercut from below
    yield from S.strike(K, M, 'uppercut', 'hit', power=4, kb=dict(kind='none'), cancel=4, slide_in=False, scheme='fire', cu=dict(dur=7, pal='orange', z=12))
    S.act(M, D.fly(M, 0.5, 13.5, g=0.6, spin=-14))
    M.pose('hurt_air', 0, air=True)
    cam.follow(E, K, M, zmin=3.4, zmax=7.0, sp=0.45, sz=0.35)
    # Evan bounces off upward, then comes down with a flip kick
    E.play('spin', fps=30, loop='loop', air=True)
    yield from D.move(E, x=M.x - 4, y=M.y + 90, dur=14, e='out')
    S.halt(M)
    E.rot = 0; E.air = False; E.face = 1; E.pose('flip_kick', 1)
    D.fx('flare', 6, x=E.x, y=E.y + 16, size=70, scheme='blue')
    yield 3
    yield from D.move(E, x=M.x - 18, y=M.y + 4, dur=3, e='in')
    yield from S.strike(E, M, 'flip_kick', 'hit', power=3, kb=dict(kind='none'), cancel=-1, slide_in=False)
    t = S.act(M, S.spike(M, x=M.x + 30, speed=14, power=1.5))
    E.play('backflip', fps=26, loop='once')
    yield from D.move(E, dx=-30, y=0, dur=14, e='in', arc=10)
    S.land_fx(E); S.idle(E, True)
    yield from D.join(t)
    K.face = 1; S.idle(K, True)
    # a quick look between the two
    cam.cut(cx=(E.x + K.x) / 2, cy=20, z=10.5, roll=0, hc=12, auto_hc=False); cam.to(3345 - D.f, 'lin', z=11.5)
    E.face = 1; K.face = -1
    E.play('dust_hands', fps=14, loop='once'); K.play('fist_palm', fps=12, loop='once')
    S.snd('hit_l', 0.4, at=K, delay=10)
    yield 18
    K.face = 1; E.play('thumbs_up', fps=1, loop='once')
    yield from D.until(3345, soft=10)
    # ---- Metallix gets up and tries to copy... ERROR
    M.pose('idle_3q_glare'); M.rot = 0; M.air = False
    cam.cut(cx=(E.x + M.x) / 2, cy=24, z=6.8, roll=0, hc=18, auto_hc=False); cam.to(3420 - D.f, 'lin', z=7.6)
    eyes(S, M, 8, 40)
    def emsg(i):
        if i < 16: return 'COPIE EN COURS' + '.' * ((i // 4) % 4)
        if (i // 3) % 2 == 0: return 'ERREUR : DEUX CIBLES'
        return 'ERREUR : DEUX CIBLES '
    def glitch_prog(i):
        return min(1.0, i / 16.0) if i < 16 else (0.35 + 0.6 * ((i * 37) % 11) / 11.0)
    hud_track(S, 3420 - D.f, [(E, 'EVAN', 1.0, ''), (K, 'ERZO', 1.0, '')], msg=emsg, prog=glitch_prog)
    S.snd('f30/scan_beep_01', 0.7); S.snd('f30/error_buzz_01', 0.9, delay=16); S.snd('f30/glitch_07', 0.6, delay=18); S.snd('f30/error_buzz_01', 0.7, delay=30)
    D.chroma(6, 3420 - D.f)
    yield from D.until(3420, soft=6)
    # angry
    M.play('roar', fps=6, loop='once')
    cam.cut(cx=M.x, cy=36, z=8.5, roll=4, hc=14, auto_hc=False); cam.to(3450 - D.f, 'out', z=9.5)
    S.aura(M, 'red', 3452 - D.f, power=1.0, bolts=True)
    cam.shake(14, 3450 - D.f)
    S.snd('vd/robot_voice_02', 1.0); S.snd('f30/explosion_electric_boom', 0.6, dur=1.0, fo=0.4)
    D.fx('lines_r', 3450 - D.f, 'screen', x=M.x, y=40, n=50, inner=0.45, alpha=0.6)
    yield from D.until(3450, soft=4)


def team_combo(S):
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    # ---- bass drop-out: the stand-off (115.0 .. 116.7)
    M.pose('idle_glare'); M.face = -1
    E.warp(M.x - 110, 0); K.warp(M.x + 110, 0); E.face = 1; K.face = -1
    S.idle(E, True); S.idle(K, True)
    cam.cut(cx=M.x, cy=cam.cyg(4.6), z=4.6, roll=0, hc=38, auto_hc=True); cam.to(3500 - D.f, 'lin', z=5.6, cy=cam.cyg(5.6))
    D.fx('motes', 3500 - D.f, 'top', kind='dust', n=14, wind=(6.0, 0.4), size=0.7, alpha=0.6)
    S.snd('sfx4/wind_gust', 0.6, dur=1.8, fo=0.8)
    yield from D.until(3500)
    # ---- five cuts on the fill (116.70 / 116.99 / 117.28 / 117.57 / 117.84)
    cuts = [(3501, E, 'feet', 24, -8), (3510, K, 'fist', 22, 8), (3518, M, 'face', 26, -6), (3527, E, 'face', 30, 6), (3535, K, 'face', 30, -6)]
    E.play('peel_out', fps=30, loop='loop'); K.pose('charge', 1)
    for (fr, a, part, zz, rr) in cuts:
        yield from D.until(fr, soft=1)
        kk = S.kit(a)
        py = {'feet': 5, 'fist': 15, 'face': kk['head'] - 3}[part]
        cam.cut(cx=a.x + a.face * (8 if part != 'face' else 3), cy=a.y + py, z=zz, roll=rr, hc=a.y + py - 10, auto_hc=False); cam.to(8, 'out', z=zz * 1.1)
        D.fx('lines_r', 8, 'screen', sx=W / 2, sy=H / 2, n=40, inner=0.55, alpha=0.7)
        D.flash(2, alpha=0.5)
        if a is M: eyes(S, M, 8, 70)
        elif part == 'face': D.fx('flare', 8, x=a.x + a.face * 5, y=a.y + kk['head'] - 1, size=90, scheme='blue' if a is E else 'fire')
        if part == 'feet': S.dusty(E, 8, 1, 'skid', back=-9)
        if part == 'fist': S.aura(K, 'fire', 8, power=0.8)
        S.snd('hit_m', 0.6); S.snd('sw_s', 0.5)
    yield from D.until(3545, soft=1)
    # ---- DROP (118.24): both rush in, double hit on 118.65
    cam.cut(cx=M.x, cy=cam.cyg(6.0), z=6.0, roll=0, hc=38, auto_hc=True)
    cam.follow(E, K, M, zmin=7.0, zmax=10.5, sp=0.5, sz=0.4, padx=30)
    D.go(S.dash(E, M.x - 26, dur=3560 - 4 - D.f, e='in', trail='blue')); D.go(S.dash(K, M.x + 26, dur=3560 - 4 - D.f, e='in', trail='fire'))
    D.flash(4, alpha=0.6); S.snd('boom_l', 0.8)
    yield from D.until(3556)
    E.play('kick', fps=30, loop='once'); K.play('punch_2', fps=30, loop='once')
    yield from D.until(3560)
    E.pose('kick', 4); K.pose('punch_2', 4)
    yield from double_hit(S, E, K, M, M.x, 26, 4, kb=None)
    # ---- the combo, on the beat (11.6 f)
    seq = [
        (3583, K, 'jab', 2), (3595, K, 'straight', 3),
        (3606, E, 'breakdance', 3), (3630, E, 'kick', 2), (3641, E, 'back_kick', 3),
        (3653, K, 'lunge', 3),
    ]
    for (fr, A, mv, pw) in seq:
        A.look(M)
        m_ = __import__('moves').MOVES[A.char][mv]
        pre = max(1, int(round(m_['contact'] * 30 / m_['fps'])))
        yield from D.until(fr - pre, soft=4)
        if mv == 'back_kick':
            S.tele(E, M.x + 22); E.face = -1
        yield from S.strike(A, M, mv, 'hit', power=pw, hs=3, kb=dict(kind='flinch', dist=5, then=False), cancel=-1, slide_in=(mv != 'back_kick'))
        M.face = -A.face
    # launcher: both at once (121.43 -> 3676)
    yield from D.until(3668, soft=4)
    E.warp(M.x - 22, 0); K.warp(M.x + 22, 0); E.face = 1; K.face = -1
    E.pose('uppercut', 0); K.play('uppercut', fps=20, loop='once')
    yield from D.until(3676, soft=2)
    K.pose('uppercut', 2)
    S.smear(K, __import__('moves').MOVES['erzo']['uppercut'], 'fire')
    D.fx('smear', 5, x=E.x + 2, y=14, r=22, w=9, a0=-80, a1=95, scheme='blue', face=1)
    yield from double_hit(S, E, K, M, M.x, 34, 4, kb=None, cu=dict(dur=7, pal='gold', z=11, roll=0))
    S.act(M, D.fly(M, 0.0, 15.0, g=0.55, spin=-20))
    M.pose('hurt_air', 0, air=True)
    # ---- air combo with speed background
    yield 10
    S.halt(M); M.rot = 0
    yv = M.y
    D.bg = dict(kind='streak', pal='blue', ang=-90, speed=120.0, seed=4)
    cam.cut(cx=M.x, cy=M.y + 25, z=7.5, roll=0)
    cam.follow(M, z=7.5, sp=0.6, offy=0)
    zig = [(-1, 3711), (1, 3722), (-1, 3734), (1, 3745)]
    for i, (side, fr) in enumerate(zig):
        A = E if i % 2 == 0 else K
        A.warp(M.x + side * 70, M.y + 10 * (i % 2)); A.face = -side
        A.play('spin', fps=30, loop='loop', air=True) if A is E else A.pose('dash_punch', 6)
        D.fx('trail', 10, 'under', attach=A, off=(0, 16), len=6, w=7, scheme='blue' if A is E else 'fire', alpha=0.8)
        yield from D.until(fr - 3, soft=3)
        yield from D.move(A, x=M.x + side * 18, y=M.y + 6, dur=3, e='in')
        S.impact(A, M, M.x + side * 8, M.y + 26, 3, 'blue' if A is E else 'fire')
        S.hurt_pose(M); M.jit = 3
        yield from D.hitstop(2)
        D.go(D.move(A, x=M.x + side * 80, y=A.y + 30, dur=6, e='out'))
        M.y += 6
    # second round: Erzo's air barrage, then Evan's homing hits
    yield from D.until(3762, soft=4)
    K.warp(M.x + 26, M.y); K.face = -1; K.play('combo', fps=30, loop='loop')
    cam.follow(K, M, z=9.0, sp=0.6, sz=0.5)
    for i in range(18):
        if i % 3 == 0:
            hy = M.y + 16 + (i * 7) % 16
            D.fx('hit', 4, x=M.x + 8, y=hy, r=7, scheme='fire', streaks=4, ang=180)
            S.snd('hit_l' if i % 6 else 'hit_m', 0.8, at=M)
            S.hurt_pose(M); M.jit = 2.2; M.flash(1, 0.7)
            cam.shake(6, 4)
        M.x -= 1.0; K.x -= 1.0
        yield 1
    K.pose('punch_2', 4)
    S.impact(K, M, M.x + 10, M.y + 26, 3, 'fire')
    yield from D.hitstop(3)
    D.go(D.move(M, dx=-40, dy=10, dur=6, e='out'))
    for k, (side, fr) in enumerate([(-1, 3791), (1, 3803)]):
        E.warp(M.x + side * 70, M.y + 20); E.face = -side
        E.play('spin', fps=30, loop='loop', air=True)
        D.fx('trail', 10, 'under', attach=E, off=(0, 16), len=6, w=7, scheme='blue', alpha=0.8)
        cam.follow(E, M, z=8.5, sp=0.6, sz=0.5)
        yield from D.until(fr - 3, soft=3)
        yield from D.move(E, x=M.x + side * 18, y=M.y + 6, dur=3, e='in')
        S.impact(E, M, M.x + side * 8, M.y + 26, 3, 'blue')
        S.hurt_pose(M); M.jit = 3
        yield from D.hitstop(2)
        D.go(D.move(E, x=M.x + side * 80, y=E.y + 30, dur=6, e='out'))
        M.y += 8
    # both above: the spike
    yield from D.until(3818, soft=4)
    D.bg = dict(kind='world', variant='storm', mix=('gold', 0.35))
    E.warp(M.x - 12, M.y + 60); K.warp(M.x + 12, M.y + 64); E.face = 1; K.face = -1
    E.rot = K.rot = 0; E.air = K.air = False
    E.pose('flip_kick', 1); K.play('drill_dive', fps=12, loop='once')
    cam.cut(cx=M.x, cy=M.y + 30, z=5.2, roll=0, hc=38, auto_hc=True)
    cam.follow(E, K, M, zmin=4.0, zmax=7.0, sp=0.5, sz=0.4)
    yield 3
    yield from D.move(E, y=M.y + 22, dur=3, e='in')
    S.impact(E, M, M.x, M.y + 30, 4, 'gold')
    yield from S.kw_frames(M.x, M.y + 30, 2)
    yield from D.hitstop(4)
    # dive together to the ground (128.71 = 3861)
    n = 3861 - D.f
    x0, y0 = M.x, M.y
    D.fx('lines_d', n, 'screen', ang=90, n=46, alpha=0.6, speed=340)
    D.fx('trail', n + 6, 'under', attach=M, off=(0, 20), len=10, w=12, scheme='gold', alpha=0.8)
    M.pose('hurt_air', 1, air=True)
    for i in range(1, n + 1):
        u = (i / n) ** 2.0
        M.y = y0 * (1 - u); M.rot -= 24
        E.x, E.y = M.x - 14, M.y + 22; K.x, K.y = M.x + 14, M.y + 24
        yield 1
    M.y = 0; M.rot = 0; M.air = False; M.pose('knocked_down', 0)
    E.y = K.y = 0
    S.crash(M.x, 2.2); S.boom(M.x, 6, 2.2)
    D.decal('crater', M.x, 4, 50)
    yield from S.kw_frames(M.x, 10, 2)
    D.flash(8, alpha=0.9)
    cam.cut(cx=M.x, cy=cam.cyg(3.2) + 10, z=3.2, roll=0, hc=38, auto_hc=True)
    cam.follow(E, K, M, zmin=2.8, zmax=4.6, sp=0.3, sz=0.2)
    t1 = S.act(E, S.launch(E, -1, vx=6.0, vy=4.6, spin=0, then='feet')); t2 = S.act(K, S.launch(K, 1, vx=6.0, vy=4.6, spin=0, then='feet'))
    E.play('backflip', fps=20, loop='once'); K.play('jump', fps=12, loop='once')
    smoke_to(S, 0.4, 14)
    yield from D.join(t1, t2)
    # ---- the dip (129.2 .. 130.4): they look at each other
    smoke_to(S, 0.15, 20)
    cam.cut(cx=(E.x + K.x) / 2, cy=cam.cyg(4.2), z=4.2, roll=0, hc=38, auto_hc=True); cam.to(3912 - D.f, 'lin', z=4.8, cy=cam.cyg(4.8))
    E.face = 1; K.face = -1
    E.play('thumbs_up_2', fps=10, loop='once'); K.play('fist_palm', fps=10, loop='once')
    yield from D.until(3912, soft=4)


def mtx_rage(S):
    """130.45 .. 143.0: Metallix adapts and crushes them"""
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    # ---- he bursts out of the crater
    smoke_to(S, 0.0, 6)
    M.pose('roar', 1); M.rot = 0; M.air = False; M.shadow = True
    cam.cut(cx=M.x, cy=cam.cyg(4.4) + 16, z=4.4, roll=0, hc=38, auto_hc=True); cam.to(26, 'out', z=5.2, cy=cam.cyg(5.2) + 16)
    S.boom(M.x, 10, 1.6, scorch=False, snd=None)
    au = S.aura(M, 'red', 60, power=1.0, bolts=True)
    D.fx('rays', 26, 'over', x=M.x, y=30, n=16, len=1600, color=(60, 60, 255), alpha=0.45, fadeout=8)
    D.fx('ring', 16, 'under', x=M.x, y=0, r0=10, r1=160, width=4)
    D.fx('debris', 34, x=M.x, y=3, n=20, speed=8, pal='rock', spread=160)
    cam.shake(22, 20)
    S.snd('f30/explosion_electric_boom', 0.9, dur=2.0, fo=0.6); S.snd('boom_l', 1.0); S.snd('vd/robot_voice_02', 1.0, delay=4)
    yield 10
    hud_track(S, 18, [(E, 'EVAN', 1.0, 'COPIE'), (K, 'ERZO', 1.0, 'COPIE')], msg='ADAPTATION : 100 %', prog=1.0)
    S.snd('vd/robot_data_chirp_01', 0.9); S.snd('f30/scan_beep_01', 0.7)
    yield 18
    M.pose('idle_glare')
    E.face = 1; K.face = -1
    E.warp(M.x - 90, 0); K.warp(M.x + 90, 0); S.idle(E, True); S.idle(K, True)
    cam.cut(cx=M.x, cy=cam.cyg(6.6), z=6.6, roll=0, hc=38, auto_hc=True)
    cam.follow(E, K, M, zmin=6.0, zmax=9.5, sp=0.45, sz=0.35)
    M.trail_n = 4; M.trail_alpha = 0.5; M.trail_sil = (200, 60, 255)
    # 1: in front of Erzo -> heavy punch, blocked
    yield from D.until(3951, soft=6)
    S.tele(M, K.x - 40, scheme='pink'); M.face = 1; S.snd('tele', 0.8, at=M)
    yield from S.strike(M, K, 'heavy', 'block', power=3, cancel=2)
    # 2: behind Evan -> high kick
    yield from D.until(3978, soft=6)
    S.tele(M, E.x - 38, scheme='pink'); M.face = 1; S.snd('tele', 0.8, at=M)
    E.face = 1
    yield from S.strike(M, E, 'kick_high', 'hit', power=3, kb=dict(kind='slide', dist=40, dur=10), cancel=3, slide_in=False)
    # 3: Erzo's fire dash is caught, then a hammer blow
    yield from D.until(4000, soft=6)
    K.look(M); K.play('fire_dash', fps=12, loop='once', start=2)
    D.fx('trail', 14, 'under', attach=K, off=(0, 14), len=8, w=8, scheme='fire', alpha=0.8)
    S.snd('flame', 0.9, at=K)
    yield from D.move(K, x=M.x + K.face * -34, dur=6, e='in')
    M.look(K); M.pose('claw_flex'); M.jit = 1.5
    S.impact(K, M, M.x - M.face * 14, 18, 2, 'fire')
    S.snd('clang', 0.9, at=M)
    yield from D.hitstop(5)
    K.pose('hurt', 1)
    yield 3
    yield from S.strike(M, K, 'punch', 'hit', power=4, kb=dict(kind='launch', vx=9.0, vy=5.0, then=None), cancel=4, slide_in=False)
    # 4: Evan comes back, M copies the spin dash and runs him over
    yield from D.until(4041 - 18, soft=8)
    E.look(M); E.play('run_fast_2', fps=26, loop='loop')
    yield from D.move(E, x=M.x - M.face * 50 if False else (M.x - 60 if E.x < M.x else M.x + 60), dur=6, e='in')
    M.look(E); M.play('spin', fps=30, loop='loop')
    D.fx('trail', 14, 'under', attach=M, off=(0, 18), len=10, w=13, scheme='pink', alpha=0.85)
    S.snd('sw_l', 1.0, at=M)
    yield from D.move(M, x=E.x + (14 if M.x > E.x else -14), dur=4, e='in')
    hs = S.impact(M, E, E.x, 16, 4, 'pink')
    S.hurt_pose(E)
    yield from S.kw_frames(E.x, 16, 2)
    yield from D.hitstop(4)
    M.pose('idle_glare')
    S.act(E, S.launch(E, -M.face if False else (1 if E.x > M.x else -1), vx=11.0, vy=7.0, spin=26, then=None))
    yield 18
    M.trail_n = 0
    # ---- bombardment from above
    yield from D.until(4075, soft=10)
    M.pose('hover'); M.face = -1
    D.fx('puff', 10, x=M.x, y=0, k='fire_m'); D.fx('ring', 10, 'under', x=M.x, y=0, r0=6, r1=60)
    S.snd('f30/rocket_launch_02', 0.7, dur=1.5, fo=0.4)
    yield from D.move(M, y=90, dur=12, e='out')
    E.rot = K.rot = 0; E.air = K.air = False
    E.warp(M.x - 120, 0); K.warp(M.x - 60, 0); E.face = K.face = 1
    E.play('getup', fps=10, loop='once'); K.play('getup', fps=10, loop='once')
    cam.cut(cx=M.x - 50, cy=cam.cyg(3.6) + 30, z=3.6, roll=0, hc=38, auto_hc=True); cam.to(110, 'lin', z=4.1, cx=M.x - 70)
    M.pose('arm_cannon_aim')
    for i in range(7):
        tx = E.x + (-40 + i * 23) + (i % 2) * 10
        D.go(shot(S, M.x - 22, M.y + 31, tx, 2, 7, 'pink', 5, 0.9))
        M.play('arm_cannon', fps=16, loop='once', start=1)
        if i == 3:
            D.go(S.hop(E, x=E.x - 30, dur=10, h=24)); K.pose('duck_cover', 3)
        yield 13
    smoke_to(S, 0.35, 10)
    yield from D.until(4200, soft=8)
    # ---- saber wave
    smoke_to(S, 0.0, 12)
    M.pose('saber_raise')
    cam.cut(cx=M.x, cy=M.y + 40, z=7.5, roll=-5, hc=M.y - 10, auto_hc=False); cam.to(24, 'out', z=8.4)
    S.aura(M, 'purple', 26, power=0.9, bolts=True)
    S.snd('f30/sword_blade_slide', 1.0, at=M); S.snd('f30/charge_up_04', 0.8)
    D.fx('flare', 14, x=M.x + 6, y=M.y + 70, size=110, scheme='purple')
    yield 24
    M.pose('saber_wave')
    tx = (E.x + K.x) / 2
    cam.cut(cx=(M.x + tx) / 2, cy=cam.cyg(3.3) + 40, z=3.3, roll=0, hc=38, auto_hc=True)
    D.fx('smear', 8, x=M.x, y=M.y + 30, r=70, w=26, a0=100, a1=-80, scheme='purple', face=-1)
    D.fx('beam', 10, 'over', x=M.x - 10, y=M.y + 20, ang=math.degrees(math.atan2(-(M.y + 20), tx - M.x + 10)), ln=math.hypot(tx - M.x, M.y + 20), w=10, grow=3, scheme='purple', fade=4)
    for k in range(3): S.snd('slash', 1.0, at=M, delay=k)
    yield 4
    S.boom(tx, 6, 2.2); D.decal('crater', tx, 4, 40)
    S.snd('expl_l', 1.0); S.snd('boom_l', 1.0)
    yield from S.kw_frames(tx, 10, 2)
    M.pose('hover')
    S.act(E, S.launch(E, -1, vx=8.0, vy=8.0, spin=24, bounce=True, then=None))
    S.act(K, S.launch(K, 1, vx=8.0, vy=8.0, spin=24, bounce=True, then=None))
    smoke_to(S, 0.5, 12)
    cam.follow(E, K, zmin=2.6, zmax=4.0, sp=0.3, sz=0.2)
    yield from D.until(4290, soft=8)


# =====================================================================================================================
# ACT 4 — breakdown and power-up (143.0 .. 167.58 s)
# =====================================================================================================================
def breakdown(S):
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    smoke_to(S, 0.22, 30)
    D.bg = dict(D.bg, dim=0.30, dim_color=(30, 10, 20))
    D.fx('motes', 4656 - D.f, 'top', kind='ember', n=18, wind=(-1.0, -1.6), alpha=0.7, fadein=20, fadeout=20)
    S.snd('sfx4/wind_amb2', 0.5, dur=12.0, fi=1.0, fo=2.0)
    # they lie in the rubble
    E.rot = K.rot = 0; E.air = K.air = False
    E.warp(M.x - 60, 0); K.warp(M.x + 50, 0); E.face = 1; K.face = -1
    E.pose('down', 0); K.pose('down', 0)
    M.warp(M.x + 220, 0); M.pose('idle_glare'); M.face = -1; M.shadow = True
    cam.cut(cx=(E.x + K.x) / 2, cy=cam.cyg(5.0) + 4, z=5.0, roll=-3, hc=38, auto_hc=True); cam.to(70, 'lin', z=5.8, cy=cam.cyg(5.8) + 4)
    yield 70
    # heavy steps: Metallix walks toward Evan
    cam.cut(cx=M.x, cy=6, z=12, roll=-4, hc=4, auto_hc=False)
    cam.follow(M, z=12, sp=0.5, offy=-10, offx=0)
    M.play('walk', fps=7, loop='loop'); M.face = -1
    def walk(n):
        for i in range(n):
            M.x -= 1.6
            if i % 13 == 6:
                S.snd('stomp', 0.8, at=M); cam.shake(5, 4)
                D.fx('puff', 10, x=M.x, y=0, k='dust_s')
            yield 1
    D.go(walk(60))
    yield 40
    cam.cut(cx=E.x + 10, cy=10, z=10, roll=4, hc=8, auto_hc=False); cam.to(70, 'lin', z=11)
    M.warp(E.x + 46); M.pose('idle_glare')
    yield 6
    yield from S.say('metallix', 'Fin de la simulation.', hold=12, cps=1.5)
    # arm cannon to Evan's head
    M.pose('arm_cannon_aim')
    cam.cut(cx=E.x + 26, cy=18, z=13, roll=-5, hc=10, auto_hc=False); cam.to(40, 'lin', z=14)
    orb = D.fx('orb', 70, 'over', x=M.x - 22, y=31, r=2, scheme='pink')
    S.snd('f30/charge_up_02', 0.7, at=M)
    yield 22
    # Erzo calls him out
    K.play('getup', fps=6, loop='once')
    cam.cut(cx=K.x - 6, cy=15, z=12, roll=4, hc=8, auto_hc=False); cam.to(56, 'lin', z=13)
    yield 10
    K.play('talk', fps=7, loop='loop')
    yield from S.say('erzo', 'Hé... la boîte de conserve...', hold=6)
    yield from S.say('erzo', "Ton adversaire, c'est MOI.", hold=8)
    M.face = 1; M.pose('idle_glare'); D.stop_fx(orb, 3)
    S.snd('servo', 0.7, at=M)
    # meanwhile Evan stands up behind him
    cam.cut(cx=E.x + 4, cy=20, z=11, roll=-3, hc=12, auto_hc=False); cam.to(60, 'lin', z=12.5)
    E.play('getup_2', fps=8, loop='once')
    yield 12
    E.face = 1; E.pose('eyes_closed', 2)
    yield 8
    yield from S.say('evan', 'Erzo... on le finit ?', hold=8)
    cam.cut(cx=K.x - 4, cy=20, z=11, roll=3, hc=12, auto_hc=False); cam.to(50, 'lin', z=12.5)
    K.pose('head_bowed', 0)
    yield 6
    yield from S.say('erzo', 'On le finit.', hold=4)
    yield from D.until(4656, soft=24)


def powerup(S):
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    # 4640-4656: silence, then the swell
    E.face = 1; K.face = -1
    E.warp(M.x - 70, 0); K.warp(M.x + 70, 0); M.face = -1
    E.pose('eyes_closed', 2); K.pose('head_bowed', 0)
    M.pose('idle_3q_glare')
    cam.cut(cx=M.x, cy=24, z=6.4, roll=0, hc=10, auto_hc=False); cam.to(4702 - D.f, 'in', z=8.2, cy=26)
    for x in (E.x - 30, E.x + 26, K.x - 26, K.x + 30):
        D.fx('debris', 4702 - D.f + 30, 'under', x=x, y=1, n=4, speed=0.7, g=-0.03, ang=90, spread=50, pal='rock', ground=False, size=1.2)
    D.bg = dict(D.bg, dim=0.45, dim_color=(20, 6, 14))
    S.snd('sfx4/rumble', 0.8, dur=2.2, fi=0.8, fo=0.3)
    S.snd('f30/heartbeat_single', 1.0, delay=16); S.snd('f30/heartbeat_single', 1.0, delay=34)
    cam.shake(4, 4702 - D.f)
    yield from D.until(4702, soft=2)
    # 156.76: Evan's eyes
    D.bg = dict(D.bg, dim=0.2)
    cam.cut(cx=E.x + 3, cy=E.y + 24.5, z=34, roll=-6, hc=E.y + 12, auto_hc=False); cam.to(30, 'out', z=38)
    E.pose('idle', 0)
    D.fx('flare', 18, x=E.x + 6.5, y=E.y + 25, size=150, scheme='gold')
    D.fx('lines_r', 30, 'screen', sx=W / 2, sy=H / 2, n=50, inner=0.5, alpha=0.7)
    D.flash(4, alpha=0.7, color=(120, 230, 255))
    S.snd('zap', 0.9); S.snd('boom_low', 0.8)
    yield from D.until(4749, soft=2)
    # 158.31: Erzo's fist
    K.pose('fire_fist', 0)
    cam.cut(cx=K.x - 12, cy=K.y + 38, z=22, roll=6, hc=K.y + 22, auto_hc=False); cam.to(30, 'out', z=25)
    S.aura(K, 'fire', 40, power=1.0)
    D.fx('flare', 18, x=K.x - 12, y=K.y + 38, size=170, scheme='fire')
    D.fx('lines_r', 30, 'screen', sx=W / 2, sy=H / 2, n=50, inner=0.5, alpha=0.7)
    D.flash(4, alpha=0.7, color=(80, 180, 255))
    S.snd('fire', 1.0); S.snd('boom_low', 0.8)
    yield from D.until(4795, soft=2)
    # 159.86: the ground breaks, rocks rise
    cam.cut(cx=M.x, cy=cam.cyg(5.2) + 12, z=5.2, roll=-4, hc=38, auto_hc=True); cam.to(24, 'lin', z=5.8)
    E.pose('taunt_lunge', 3); K.pose('charge', 1)
    for x in (E.x, K.x):
        D.decal('crack', x, 2, 40)
        D.fx('ring', 20, 'under', x=x, y=0, r0=8, r1=140, width=3.5)
        D.fx('debris', 50, x=x, y=2, n=18, speed=1.6, g=-0.06, ang=90, spread=80, pal='rock', ground=False, size=2.0)
    cam.shake(14, 24)
    S.snd('sfx4/cavein', 0.8, dur=2.0, fo=0.6); S.snd('boom_l', 0.8)
    yield from D.until(4819, soft=2)
    # 160.64: Evan transforms
    E.skin = 'gold'; E.outline = 0.9; E.play('raise_fist', fps=12, loop='once'); E.face = 1
    cam.cut(cx=E.x, cy=E.y + 22, z=10.5, roll=-4, hc=E.y + 4, auto_hc=False); cam.to(23, 'out', z=11.5)
    S.aura(E, 'gold', 1000, power=0.8, bolts=True)
    D.fx('rays', 23, 'over', x=E.x, y=E.y + 20, n=18, len=1700, color=(120, 230, 255), alpha=0.5, fadeout=8)
    D.fx('ring', 16, 'under', x=E.x, y=0, r0=8, r1=120, width=4)
    D.fx('hit', 8, x=E.x, y=E.y + 18, r=20, scheme='gold', streaks=20)
    D.flash(6, alpha=0.85, color=(140, 240, 255))
    cam.shake(18, 14)
    S.snd('f30/power_up_boost', 1.0); S.snd('boom', 0.9); S.snd('zap', 0.8)
    yield from D.until(4842, soft=2)
    # 161.41: Erzo transforms
    K.skin = 'fire'; K.outline = 0.9; K.pose('fire_fist', 0); K.face = -1
    cam.cut(cx=K.x, cy=K.y + 22, z=10.5, roll=4, hc=K.y + 4, auto_hc=False); cam.to(46, 'out', z=11.8)
    S.aura(K, 'fire', 1000, power=0.8)
    D.fx('rays', 30, 'over', x=K.x, y=K.y + 20, n=18, len=1700, color=(60, 160, 255), alpha=0.5, fadeout=8)
    D.fx('ring', 16, 'under', x=K.x, y=0, r0=8, r1=120, width=4)
    D.fx('hit', 8, x=K.x, y=K.y + 18, r=20, scheme='fire', streaks=20)
    D.fx('sparks', 60, 'over', x=K.x, y=4, n=30, speed=2.6, g=-0.12, ang=90, spread=70, scheme='fire')
    D.flash(6, alpha=0.85, color=(80, 170, 255))
    cam.shake(18, 14)
    S.snd('f30/fire_burst_ignite', 0.9, dur=2.0, fo=0.5); S.snd('boom', 0.9)
    yield from D.until(4889, soft=2)
    # 162.97: wide low angle, the clouds open
    D.bg = dict(kind='world', variant='storm', mix=('gold', 0.35))
    mix_to(S, 'gold', 0.9, 60)
    smoke_to(S, 0.0, 20)
    cam.cut(cx=M.x, cy=26, z=4.2, roll=0, hc=4, auto_hc=False); cam.to(4935 - D.f, 'lin', z=4.8)
    E.play('idle_2'); K.play('guard')
    D.fx('rays', 4935 - D.f, 'over', sx=W / 2, sy=-60, n=14, len=1500, color=(140, 220, 255), alpha=0.35, fadein=10)
    D.fx('motes', 4935 - D.f, 'top', kind='ember', n=24, wind=(0.5, -4.0), alpha=0.8)
    S.snd('thunder', 0.7)
    yield from D.until(4935, soft=2)
    # 164.51: Metallix's HUD breaks down
    cam.cut(cx=(E.x + K.x) / 2, cy=24, z=6.6, roll=0, hc=16, auto_hc=False); cam.to(4981 - D.f, 'lin', z=7.4)
    def gm(i):
        return ('ERREUR : PUISSANCE INCONNUE' if (i // 3) % 3 else 'ERR0R : PU1SSANCE 1NC0NNUE')
    hud_track(S, 4981 - D.f, [(E, '???', lambda i: 1.0, lambda i: 'VITESSE  %d%%' % (100 + i * 37)), (K, '???', lambda i: 1.0, lambda i: 'FORCE  %d%%' % (100 + i * 41))], msg=gm, prog=lambda i: ((i * 53) % 17) / 16.0)
    D.chroma(10, 4981 - D.f)
    S.snd('f30/glitch_corruption_long', 0.7, dur=1.5, fo=0.3); S.snd('f30/error_buzz_01', 0.8); S.snd('f30/error_buzz_01', 0.8, delay=14)
    yield from D.until(4981, soft=2)
    # 166.02: split screen, the three of them
    E.face = 1; K.face = -1
    E.pose('idle', 0); K.pose('guard', 0)
    M.pose('idle_3q_glare')
    eyes(S, M, 37, 60, dx=1.5, dy=41.0, layer='over')
    D.fx('flare', 37, 'over', x=E.x + 6.5, y=E.y + 25, size=90, scheme='gold')
    D.fx('flare', 37, 'over', x=K.x - 6, y=K.y + 22, size=90, scheme='fire')
    S.snd('sw_m', 0.8); S.snd('hit_m', 0.6); S.snd('f30/sword_clash_02', 0.6)
    polys = [[(0, 0), (700, 0), (560, H), (0, H)], [(700, 0), (1240, 0), (1100, H), (560, H)], [(1240, 0), (W, 0), (W, H), (1100, H)]]
    n = 5018 - D.f
    for i in range(n):
        k = i / max(1, n - 1)
        cE = (E.x + 3, E.y + 22, 15 + 3 * k, -4.0, E.y + 8, 0.0, 0.0)
        cM = (M.x + 1, M.y + 38, 14 + 3 * k, 0.0, M.y + 22, 0.0, 0.0)
        cK = (K.x - 3, K.y + 21, 15 + 3 * k, 4.0, K.y + 8, 0.0, 0.0)
        cE = (cE[0] + (W / 2 - 350) / cE[2], ) + cE[1:]
        cK = (cK[0] - (1580 - W / 2) / cK[2] * -1 * -1, ) + cK[1:]
        D.split = [(cE, polys[0]), (cM, polys[1]), (cK, polys[2])]
        yield 1
    D.split = None
    E.play('peel_out', fps=30, loop='loop'); K.pose('fire_dash', 1)
    S.dusty(E, 10, 1, 'skid', back=-9); S.snd('sfx4/rev', 1.0, at=E)
    cam.cut(cx=M.x, cy=cam.cyg(5.6), z=5.6, roll=0, hc=38, auto_hc=True)
    cam.follow(E, K, M, zmin=5.0, zmax=9.0, sp=0.4, sz=0.3)
    M.pose('saber_stance')
    E.trail_n = 4; E.trail_alpha = 0.5; E.trail_sil = (80, 230, 255)
    K.trail_n = 4; K.trail_alpha = 0.5; K.trail_sil = (40, 140, 255)
    D.go(S.dash(E, M.x - 22, dur=5027 - 4 - D.f, e='in', trail='gold')); K.play('fire_dash', fps=12, loop='once', start=2)
    D.fx('trail', 14, 'under', attach=K, off=(0, 14), len=8, w=9, scheme='fire', alpha=0.85)
    yield from D.move(K, x=M.x + 24, dur=5027 - 4 - D.f, e='in')
    yield from D.until(5023, soft=2)


# =====================================================================================================================
# ACT 5 — the final battle (167.58 .. 212.86 s)
# =====================================================================================================================
def finale(S):
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    E.play('kick', fps=30, loop='once'); K.pose('fire_dash', 4)
    yield from D.until(5027)
    E.pose('kick', 4)
    S.impact(E, M, M.x - 8, 22, 4, 'gold'); S.impact(K, M, M.x + 8, 20, 4, 'fire', quiet=True)
    S.hurt_pose(M); M.face = -1
    S.snd('boom_l', 1.0)
    yield from S.kw_frames(M.x, 22, 2)
    yield from S.impact_cu(E, M, M.x, 22, dur=8, z=11, pal='gold', roll=0)
    K.play('guard'); E.play('idle_2')
    cam.follow(M, z=5.0, sp=0.5, sz=0.4)
    t = S.act(M, D.fly(M, 0.0, 16.0, g=0.5, spin=-18))
    M.pose('hurt_air', 0, air=True)
    yield 14
    # Evan and Erzo take off after him
    cam.cut(cx=E.x + 4, cy=E.y + 18, z=11, roll=-6, hc=E.y + 4, auto_hc=False); cam.to(16, 'out', z=12)
    E.face = 1; E.pose('jump', 0)
    yield 9
    E.play('rise', fps=14, loop='once')
    D.fx('ring', 10, 'under', x=E.x, y=0, r0=6, r1=60, width=3); D.fx('puff', 14, x=E.x, y=0, k='dust_l')
    D.fx('lines_d', 10, 'screen', ang=-90, n=40, alpha=0.6, speed=360)
    S.snd('sw_l', 1.0, at=E); S.snd('boom', 0.6, at=E)
    D.fx('trail', 14, 'under', attach=E, off=(0, 16), len=8, w=8, scheme='gold', alpha=0.9)
    yield from D.move(E, dy=160, dur=13, e='in')
    cam.cut(cx=K.x - 4, cy=K.y + 18, z=11, roll=6, hc=K.y + 4, auto_hc=False); cam.to(16, 'out', z=12)
    K.face = -1; K.play('rocket_jump', fps=16, loop='once')
    yield 8
    D.fx('ring', 10, 'under', x=K.x, y=0, r0=6, r1=60, width=3); D.fx('puff', 14, x=K.x, y=0, k='fire_m')
    D.fx('lines_d', 10, 'screen', ang=-90, n=40, alpha=0.6, speed=360)
    S.snd('f30/fire_burst_ignite', 0.7, at=K, dur=1.2, fo=0.4)
    D.fx('trail', 14, 'under', attach=K, off=(0, 16), len=8, w=9, scheme='fire', alpha=0.9)
    yield from D.move(K, dy=160, dur=13, e='in')
    yield from D.until(5100, soft=6)
    # 1 (170.68): Evan above -> axe kick down
    S.halt(M); M.rot = 0
    E.warp(M.x - 6, M.y + 50); E.face = 1; E.pose('flip_kick', 1)
    cam.cut(cx=M.x, cy=M.y + 20, z=6.5, roll=0, hc=38, auto_hc=True)
    cam.follow(E, M, z=6.5, sp=0.6, sz=0.5)
    D.fx('flare', 8, x=E.x, y=E.y + 16, size=80, scheme='gold')
    yield from D.until(5117, soft=4)
    yield from D.move(E, y=M.y + 20, dur=3, e='in')
    S.impact(E, M, M.x, M.y + 26, 4, 'gold')
    yield from S.kw_frames(M.x, M.y + 26, 1)
    yield from D.hitstop(3)
    t = S.act(M, S.spike(M, x=M.x + 10, speed=18, power=1.8))
    cam.follow(M, z=4.4, sp=0.5, sz=0.4)
    E.play('backflip', fps=24, loop='once')
    D.go(D.move(E, dx=-50, y=0, dur=16, e='in', arc=20))
    yield from D.join(t)
    # 2 (172.20): Erzo's uppercut out of the crater
    yield from D.until(5156, soft=6)
    K.warp(M.x - 26, 0); K.face = 1
    cam.follow(K, M, z=7.5, sp=0.6, sz=0.5)
    yield from S.strike(K, M, 'uppercut', 'hit', power=4, kb=dict(kind='none'), cancel=3, slide_in=False, scheme='fire')
    S.act(M, D.fly(M, 1.0, 15.0, g=0.5, spin=-20)); M.pose('hurt_air', 0, air=True)
    cam.follow(M, z=7.0, sp=0.6, sz=0.5)
    E.warp(M.x - 70, M.y - 30); E.face = 1; E.play('rise', fps=14, loop='once', start=2); E.visible = True
    D.go(D.move(E, x=M.x - 80, y=M.y + 40, dur=24, e='out'))
    # 3 (173.75): golden homing in the air, speed background
    yield from D.until(5200, soft=6)
    S.halt(M); M.rot = 0
    D.bg = dict(kind='streak', pal='gold', ang=-90, speed=140.0, seed=6)
    cam.cut(cx=M.x, cy=M.y + 25, z=8.0, roll=6)
    cam.follow(M, z=8.0, sp=0.6)
    E.warp(M.x - 80, M.y - 20); E.face = 1; E.play('spin', fps=30, loop='loop', air=True)
    D.fx('trail', 14, 'under', attach=E, off=(0, 16), len=8, w=9, scheme='gold', alpha=0.9)
    yield from D.until(5209, soft=3)
    yield from D.move(E, x=M.x - 16, y=M.y + 8, dur=3, e='in')
    S.impact(E, M, M.x - 6, M.y + 26, 4, 'gold')
    S.hurt_pose(M)
    yield from S.kw_frames(M.x, M.y + 26, 1)
    yield from D.hitstop(3)
    D.go(D.move(E, dx=60, dy=40, dur=8, e='out'))
    D.go(D.move(M, dx=40, dy=30, dur=10, e='out'))
    # 4 (175.31): Erzo's drill dive drives him down
    yield from D.until(5244, soft=6)
    D.bg = dict(kind='world', variant='storm', mix=('gold', 0.9))
    K.warp(M.x + 4, M.y + 60); K.face = 1; K.play('drill_dive', fps=14, loop='once')
    cam.cut(cx=M.x, cy=M.y + 30, z=5.6, roll=0, hc=38, auto_hc=True)
    cam.follow(K, M, z=5.6, sp=0.6, sz=0.5)
    D.fx('trail', 16, 'under', attach=K, off=(0, 16), len=8, w=10, scheme='fire', alpha=0.85)
    yield from D.until(5255, soft=4)
    yield from D.move(K, y=M.y + 20, dur=4, e='in')
    S.impact(K, M, M.x, M.y + 30, 4, 'fire')
    yield from D.hitstop(3)
    t = S.act(M, S.spike(M, x=M.x + 6, speed=18, power=2.0))
    D.go(D.move(K, y=0, dur=12, e='in'))
    yield from D.join(t)
    K.play('drill_impact', fps=14, loop='once')
    # 5 (176.87): Metallix gets up and slashes; Evan's afterimage dodge and counter
    yield from D.until(5286, soft=8)
    M.pose('saber_stance'); M.face = -1; M.rot = 0; M.air = False
    E.warp(M.x - 70, 0); E.face = 1; E.play('idle_2')
    K.warp(M.x + 90, 0); K.face = -1; S.idle(K, True)
    cam.cut(cx=M.x - 30, cy=cam.cyg(7.5), z=7.5, roll=-3, hc=38, auto_hc=True)
    cam.follow(E, M, zmin=6.5, zmax=9.0, sp=0.5, sz=0.4)
    yield 4
    M.play('saber_slashes', fps=14, loop='once')
    S.snd('slash', 1.0, at=M)
    D.fx('smear', 7, x=M.x, y=28, r=40, w=14, a0=200, a1=-20, scheme='pink', face=-1)
    yield 3
    S.tele(E, M.x + 30, scheme='gold'); E.face = -1
    yield from D.until(5306 - 4, soft=4)
    yield from S.strike(E, M, 'kick', 'hit', power=4, kb=dict(kind='slide', dist=34, dur=10, then=False), cancel=3)
    M.pose('idle_glare')
    # 6 (178.40): Erzo's barrage ending on a straight
    yield from D.until(5326, soft=6)
    K.look(M); M.look(K)
    yield from D.move(K, x=M.x + (30 if K.x > M.x else -30), dur=4, e='in')
    K.play('combo', fps=30, loop='loop')
    cam.follow(K, M, z=9.0, sp=0.6, sz=0.5)
    for i in range(18):
        if i % 3 == 0:
            hy = 14 + (i * 7) % 18
            D.fx('hit', 4, x=M.x - K.face * -10, y=hy, r=8, scheme='fire', streaks=4, ang=0 if K.face > 0 else 180)
            S.snd('hit_l' if i % 6 else 'hit_m', 0.8, at=M)
            S.hurt_pose(M); M.jit = 2.2; M.flash(1, 0.7); cam.shake(6, 4)
        yield 1
    yield from D.until(5352 - 4, soft=4)
    yield from S.strike(K, M, 'straight', 'hit', power=4, kb=dict(kind='launch', vx=9.0, vy=4.0, then='feet'), cancel=3, slide_in=False)
    # 7 (179.98): point-blank cannon, Erzo punches through the blast
    yield from D.until(5380, soft=8)
    M.rot = 0; M.air = False; M.look(K); M.pose('arm_cannon_aim')
    cam.cut(cx=(K.x + M.x) / 2, cy=22, z=7.5, roll=4, hc=14, auto_hc=False)
    cam.follow(K, M, z=7.5, sp=0.5, sz=0.4)
    yield 4
    M.play('arm_cannon', fps=16, loop='once', start=1)
    a = 0 if K.x > M.x else 180
    D.fx('beam', 10, 'over', x=M.x + M.face * 22, y=31, ang=a, ln=abs(K.x - M.x), w=7, grow=2, scheme='pink', fade=4)
    S.snd('laser', 1.0, at=M)
    K.look(M); K.pose('fire_fist', 0)
    yield 4
    S.boom(K.x - K.face * -6, 22, 0.9, scorch=False)
    yield 6
    yield from D.until(5399 - 6, soft=4)
    K.play('run_fast', fps=30, loop='loop')
    yield from D.move(K, x=M.x - K.face * 30, dur=3, e='in')
    yield from S.strike(K, M, 'lunge', 'hit', power=4, kb=dict(kind='launch', vx=10.0, vy=5.0, then='feet'), cancel=2, slide_in=False, cu=dict(dur=6, pal='orange', z=12))
    # 8 (181.50): Evan from behind
    yield from D.until(5426, soft=8)
    M.rot = 0; M.air = False; M.pose('idle_glare')
    S.tele(E, M.x + 24 * (1 if M.face < 0 else -1), scheme='gold'); E.face = -1 if E.x > M.x else 1
    cam.follow(E, M, z=8.5, sp=0.6, sz=0.5)
    yield from D.until(5445 - 3, soft=4)
    yield from S.strike(E, M, 'breakdance', 'hit', power=4, kb=dict(kind='slide', dist=40, dur=12, then=False), cancel=3)
    # 9 (183.07): spin dash vs copied spin dash
    yield from D.until(5466, soft=8)
    M.rot = 0; M.air = False
    E.warp(M.x - 110, 0); E.face = 1; M.face = -1
    cam.cut(cx=(E.x + M.x) / 2, cy=cam.cyg(6.0), z=6.0, roll=0, hc=38, auto_hc=True)
    cam.follow(E, M, zmin=5.0, zmax=9.0, sp=0.5, sz=0.4)
    E.play('spin_dash', fps=30, loop='loop'); M.play('spin_charge', fps=30, loop='loop')
    sw1 = D.fx('swirl', 40, 'over', attach=E, off=(0, 10), r=16, scheme='gold'); sw2 = D.fx('swirl', 40, 'over', attach=M, off=(0, 18), r=24, scheme='pink')
    S.snd('sfx4/rev', 1.0, at=E); S.snd('sfx4/rev', 0.8, at=M, rate=0.8)
    yield from D.until(5486, soft=4)
    E.play('spin', fps=30, loop='loop', air=True); M.play('spin', fps=30, loop='loop')
    mid = (E.x + M.x) / 2
    D.fx('trail', 12, 'under', attach=E, off=(0, 14), len=8, w=10, scheme='gold', alpha=0.9); D.fx('trail', 12, 'under', attach=M, off=(0, 18), len=8, w=13, scheme='pink', alpha=0.9)
    t1 = D.go(D.move(E, x=mid - 16, y=8, dur=5492 - D.f, e='in')); t2 = D.go(D.move(M, x=mid + 22, dur=5492 - D.f, e='in'))
    yield from D.join(t1, t2)
    D.stop_fx(sw1); D.stop_fx(sw2)
    yield from S.clash(E, M, x=mid + 2, y=18, power=4, push=0, schemes=('gold',))
    S.act(M, S.launch(M, 1, vx=10.0, vy=6.0, spin=20, then='feet'))
    E.rot = 0; E.air = False; E.y = 0; E.play('unroll', fps=18, loop='once')
    # 10 (184.59): Erzo slams him into the ground
    yield from D.until(5520, soft=10)
    M.rot = 0; M.air = False
    K.warp(M.x + 60, 70); K.face = -1; K.play('jump', fps=14, loop='once')
    cam.follow(K, M, z=6.5, sp=0.6, sz=0.5)
    yield from D.move(K, x=M.x + 24, y=34, dur=5538 - 4 - D.f, e='in')
    K.pose('punch_2', 4)
    S.impact(K, M, M.x + 6, 26, 4, 'fire'); S.hurt_pose(M)
    yield from S.kw_frames(M.x, 26, 1)
    yield from D.hitstop(3)
    S.crash(M.x, 1.6); M.pose('knocked_down', 0)
    D.go(D.move(K, y=0, dur=6, e='in'))
    # 11 (185.39 / 186.17): two quick kicks as he rises
    yield from D.until(5556, soft=6)
    M.pose('idle_glare'); M.face = -1
    E.warp(M.x - 24, 0); E.face = 1
    yield from S.strike(E, M, 'kick_low', 'hit', power=3, kb=dict(kind='flinch', dist=6, then=False), cancel=-1, slide_in=False)
    yield from D.until(5585 - 3, soft=4)
    K.warp(M.x + 22, 0); K.face = -1
    yield from S.strike(K, M, 'kick', 'hit', power=3, kb=dict(kind='flinch', dist=6, then=False), cancel=-1, slide_in=False)
    # 12 (187.69): double uppercut
    yield from D.until(5622, soft=6)
    E.warp(M.x - 22, 0); K.warp(M.x + 22, 0); E.face = 1; K.face = -1
    E.pose('uppercut', 0); K.play('uppercut', fps=20, loop='once')
    cam.follow(E, K, M, z=8.0, sp=0.6, sz=0.5)
    yield from D.until(5631, soft=2)
    K.pose('uppercut', 2)
    D.fx('smear', 5, x=E.x + 2, y=14, r=22, w=9, a0=-80, a1=95, scheme='gold', face=1)
    yield from double_hit(S, E, K, M, M.x, 34, 4, kb=None, cu=dict(dur=6, pal='gold', z=11, roll=0))
    S.act(M, D.fly(M, 0.0, 16.0, g=0.5, spin=-22)); M.pose('hurt_air', 0, air=True)
    cam.follow(M, z=4.4, sp=0.5, sz=0.4)
    # 13 (189.24): double spike, everything explodes
    yield from D.until(5660, soft=8)
    S.halt(M); M.rot = 0
    E.warp(M.x - 12, M.y + 56); K.warp(M.x + 12, M.y + 60); E.face = 1; K.face = -1
    E.pose('flip_kick', 1); K.play('drill_dive', fps=12, loop='once')
    cam.cut(cx=M.x, cy=M.y + 30, z=5.2, roll=0, hc=38, auto_hc=True)
    cam.follow(E, K, M, zmin=4.0, zmax=6.5, sp=0.5, sz=0.4)
    yield from D.until(5674, soft=4)
    yield from D.move(E, y=M.y + 22, dur=3, e='in')
    S.impact(E, M, M.x, M.y + 30, 4, 'gold'); S.impact(K, M, M.x, M.y + 34, 4, 'fire', quiet=True)
    yield from S.kw_frames(M.x, M.y + 30, 2)
    n = 5712 - D.f
    y0 = M.y
    D.fx('lines_d', n, 'screen', ang=90, n=46, alpha=0.6, speed=340)
    M.pose('hurt_air', 1, air=True)
    for i in range(1, n + 1):
        u = (i / n) ** 2.0
        M.y = y0 * (1 - u); M.rot -= 26
        E.x, E.y = M.x - 14, M.y + 22; K.x, K.y = M.x + 14, M.y + 24
        yield 1
    M.y = 0; M.rot = 0; M.air = False; M.pose('knocked_down', 0); E.y = K.y = 0
    S.crash(M.x, 2.4); S.boom(M.x, 6, 2.4); D.decal('crater', M.x, 4, 56)
    yield from S.kw_frames(M.x, 10, 2)
    D.flash(8, alpha=0.95)
    cam.cut(cx=M.x, cy=cam.cyg(3.0) + 10, z=3.0, roll=0, hc=38, auto_hc=True)
    t1 = S.act(E, S.launch(E, -1, vx=6.0, vy=5.0, spin=0, then='feet')); t2 = S.act(K, S.launch(K, 1, vx=6.0, vy=5.0, spin=0, then='feet'))
    E.play('backflip', fps=20, loop='once'); K.play('jump', fps=12, loop='once')
    smoke_to(S, 0.45, 12)
    yield 18
    S.boom(M.x - 40, 4, 1.2, scorch=False); 
    yield 12
    S.boom(M.x + 36, 6, 1.0, scorch=False)
    yield from D.until(5745, soft=8)


def last_stand(S):
    """191.5 .. 202.0: the damaged Metallix charges everything; the heroes push through his beam"""
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    smoke_to(S, 0.15, 20)
    E.face = 1; K.face = -1
    # he rises, damaged
    M.raw((32, 0), faces='R'); M.face = -1; M.rot = 0; M.air = False
    cam.cut(cx=M.x, cy=30, z=8.0, roll=-4, hc=14, auto_hc=False); cam.to(50, 'lin', z=9.0)
    D.fx('bolt', 50, 'over', x=M.x, y=28, r=30, n=3, scheme='red')
    D.fx('sparks', 50, 'over', x=M.x, y=30, n=10, speed=3.0, scheme='fire')
    S.snd('f30/elec_arc_sustained_01', 0.6, dur=1.8, fo=0.4); S.snd('f30/glitch_04', 0.8)
    yield 10
    yield from S.say('metallix', 'IMPOSSIBLE... IMPOSSIBLE !!', hold=4, cps=2.4)
    # take-off
    hx = (E.x + K.x) / 2
    M.pose('hover_front_claws'); M.face = -1
    S.snd('f30/rocket_launch_02', 0.8, dur=1.5, fo=0.4)
    D.fx('puff', 10, x=M.x, y=0, k='fire_m'); D.fx('ring', 10, 'under', x=M.x, y=0, r0=6, r1=60)
    cam.cut(cx=M.x, cy=60, z=4.4, roll=0, hc=38, auto_hc=True)
    cam.follow(M, z=4.4, sp=0.5)
    yield from D.move(M, x=hx + 150, y=140, dur=14, e='out')
    OX, OY = M.x, M.y + 74                       # where the orb sits, above his head
    n_all = 5863 - D.f
    orb = D.fx('orb', n_all + 6, 'over', x=OX, y=OY, r=4, scheme='pink')
    D.fx('bolt', n_all, 'over', x=OX, y=OY, r=46, n=3, scheme='pink')
    S.snd('f30/charge_up_05', 0.9, dur=n_all / 30.0 + 0.2, fo=0.2); S.snd('sfx4/rumble', 0.8, dur=n_all / 30.0, fi=0.5)
    E.warp(hx - 14, 0); K.warp(hx + 14, 0); E.face = K.face = 1; E.play('idle_2'); K.play('guard')
    start = D.f
    # a: low angle on Metallix, the orb growing above him
    cam.cut(cx=M.x, cy=M.y + 52, z=6.4, roll=-5, hc=M.y - 30, auto_hc=False); cam.to(24, 'lin', z=6.9)
    D.fx('lines_r', 24, 'screen', x=OX, y=OY, n=44, inner=0.4, alpha=0.5, fadein=6)
    def grow():
        for i in range(n_all):
            orb['p']['r'] = 4 + 26 * (i / n_all) ** 1.25
            if i % 2 == 0: cam.shake(3 + 8 * i / n_all, 2)
            yield 1
    D.go(grow(), 'fx')
    yield 24
    # b: from the ground, the two of them looking up
    cam.cut(cx=(hx + M.x) / 2, cy=(OY + 10) / 2 + 6, z=3.7, roll=3, hc=38, auto_hc=True); cam.to(22, 'lin', z=3.9)
    E.play('look_up', fps=8, loop='once'); K.play('look_up', fps=8, loop='once')
    yield 22
    # c: Metallix's face
    cam.cut(cx=M.x - 1, cy=M.y + 40, z=18, roll=-6, hc=M.y + 10, auto_hc=False); cam.to(5863 - D.f, 'lin', z=21)
    D.fx('flare', 5863 - D.f, 'over', x=M.x - 4.0, y=M.y + 45.8, size=90, scheme='red', halo=False)
    D.fx('flare', 5863 - D.f, 'over', x=M.x + 2.0, y=M.y + 45.8, size=90, scheme='red', halo=False)
    S.snd('vd/robot_voice_02', 0.9)
    yield from D.until(5863, soft=2)
    # ---- 195.44: the beam; the heroes fly straight into it
    D.stop_fx(orb, 4)
    S0x, S0y = hx + 6, 22
    dx, dy = OX - S0x, OY - S0y
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    ang_in = math.degrees(math.atan2(-dy, -dx))            # beam direction (towards the heroes)
    beam = D.fx('beam', 220, 'over', x=OX, y=OY, ang=ang_in, ln=L, w=9, grow=5, scheme='pink')
    glowO = D.fx('orb', 220, 'over', x=OX, y=OY, r=18, scheme='pink')
    D.flash(5, alpha=0.8, color=(200, 120, 255))
    S.snd('f30/energy_blast_02', 1.0, dur=3.0, fo=0.8); S.snd('f30/beam_sustained_whine', 0.7, dur=6.4, fi=0.2, fo=0.5)
    cam.cut(cx=(S0x + OX) / 2, cy=(S0y + OY) / 2, z=3.1, roll=0, hc=38, auto_hc=True)
    E.play('air_dash', fps=10, loop='pingpong', air=True); K.play('glide', fps=6, loop='pingpong', air=True)
    tilt = math.degrees(math.atan2(dy, dx))
    core = D.fx('orb', 210, 'over', x=S0x, y=S0y, r=7, scheme='gold')
    bolt = D.fx('bolt', 210, 'over', x=S0x, y=S0y, r=40, n=3, scheme='gold')
    sw = None
    plan = [(5863, 0.0), (5880, 0.05), (5955, 0.14), (5979, 0.22), (5991, 0.30), (6002, 0.38), (6014, 0.47), (6026, 0.57), (6037, 0.68), (6049, 0.80), (6058, 0.90)]
    cuts = {5880: 'heroes', 5910: 'wide', 5935: 'clash', 5956: 'mtx', 5979: 'heroes', 5991: 'wide', 6002: 'clash', 6014: 'heroes', 6026: 'mtx', 6037: 'clash', 6049: 'wide'}
    def u_at(f):
        for (f0, u0), (f1, u1) in zip(plan, plan[1:]):
            if f0 <= f < f1: return u0 + (u1 - u0) * (f - f0) / (f1 - f0)
        return plan[-1][1]
    i = 0
    while D.f < 6058:
        f = D.f
        u = u_at(f)
        px, py = S0x + dx * u, S0y + dy * u
        E.x, E.y = px + 12 * uy, py - 12 * ux - E.sh.c0
        K.x, K.y = px - 12 * uy, py + 12 * ux - K.sh.c0
        E.face = K.face = 1; E.rot = K.rot = tilt
        hx2, hy2 = px + ux * 26, py + uy * 26              # contact point, just in front of their fists
        beam['p'].update(ln=max(4.0, math.hypot(OX - hx2, OY - hy2)))
        core['p'].update(x=hx2, y=hy2, r=6 + 2 * math.sin(f * 0.7) + 5 * u); bolt['p'].update(x=hx2, y=hy2)
        E.jit = 1.4; K.jit = 1.4
        if f % 2 == 0: D.fx('sparks', 8, x=hx2, y=hy2, n=7, speed=6, ang=tilt + 180, spread=150, scheme='gold' if f % 4 else 'pink')
        if f % 9 == 0: D.fx('ring', 10, x=hx2, y=hy2, r0=6, r1=56, flat=1.0, width=2.5)
        if f % 14 == 0: S.snd('zap', 0.5, at=hx2)
        kind = cuts.get(f)
        if kind:
            k = list(cuts).index(f)
            rr = (-1) ** k * (3 + k * 0.6)
            if kind == 'wide':
                cam.cut(cx=(px + OX) / 2, cy=(py + OY) / 2, z=3.1 + 0.25 * u * 4, roll=rr * 0.5, hc=38, auto_hc=True)
            elif kind == 'heroes':
                cam.cut(cx=px + 4, cy=py + 6, z=8.5 + 2 * u, roll=rr)
            elif kind == 'clash':
                cam.cut(cx=hx2, cy=hy2, z=11 + 2 * u, roll=-rr)
            else:
                cam.cut(cx=M.x, cy=M.y + 40, z=7.5 + 2 * u, roll=rr, hc=M.y + 6, auto_hc=False)
                D.fx('sparks', 12, x=M.x, y=M.y + 30, n=8, speed=4, scheme='fire')
            cam.to(14, 'out', zmul=1.06)
            if f >= 5979:
                D.flash(2, alpha=0.35); S.snd('boom', 0.55, at=hx2); cam.shake(10 + k, 8)
        if f % 3 == 0: cam.shake(5, 3)
        i += 1
        yield 1
    S.stop([beam, glowO, core, bolt], 2)
    E.rot = K.rot = 0
    yield from D.until(6058, soft=2)


def climax(S):
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    # 202.0: they break through and hit him
    D.flash(4, alpha=1.0)
    E.warp(M.x - 16, M.y + 6); K.warp(M.x + 16, M.y + 2); E.face = 1; K.face = -1
    E.rot = K.rot = 0; E.air = K.air = False
    E.pose('kick', 4); K.pose('lunge_punch', 2)
    M.raw((32, 0), faces='R'); M.face = -1
    cam.cut(cx=M.x, cy=M.y + 26, z=7.0, roll=0)
    yield from D.until(6060, soft=2)
    S.impact(E, M, M.x - 6, M.y + 28, 4, 'gold'); S.impact(K, M, M.x + 6, M.y + 26, 4, 'fire', quiet=True)
    S.snd('boom_l', 1.0); S.snd('expl_l', 1.0)
    yield from S.kw_frames(M.x, M.y + 28, 3)
    yield from S.impact_cu(E, M, M.x, M.y + 28, dur=10, z=10, pal='gold', roll=0)
    # Metallix breaks apart in the sky: a chain of explosions
    cam.cut(cx=M.x, cy=M.y + 26, z=5.2, roll=0, hc=M.y - 40, auto_hc=False); cam.to(90, 'lin', z=4.4)
    E.play('spin', fps=30, loop='loop', air=True); K.play('spin', fps=30, loop='loop', air=True)
    D.go(D.move(E, dx=-120, y=0, dur=40, e='io', arc=40)); D.go(D.move(K, dx=120, y=0, dur=40, e='io', arc=40))
    M.jit = 4; M.jit_d = 0.95
    for i, (dx, dy, sz, fr) in enumerate([(0, 30, 1.6, 6083), (-24, 50, 1.2, 6094), (22, 10, 1.4, 6106), (0, 30, 2.6, 6130)]):
        yield from D.until(fr, soft=3)
        S.boom(M.x + dx, M.y + dy, sz, scorch=False, snd='expl_l')
        D.fx('bolt', 10, 'over', x=M.x, y=M.y + 30, r=50, n=4, scheme='red')
        if i == 3:
            M.visible = False
            D.fx('debris', 50, x=M.x, y=M.y + 30, n=30, speed=8, pal='metal', spread=360, g=0.3, ground=False)
            D.fx('ring', 18, x=M.x, y=M.y + 30, r0=10, r1=260, flat=1.0, width=5)
            D.flash(10, alpha=1.0)
            cam.shake(30, 24)
            S.snd('boom_l', 1.0); S.snd('f30/explosion_electric_boom', 0.9, dur=3.0, fo=1.0)
    yield from D.until(6155, soft=6)
    # they land, the sky clears
    E.rot = K.rot = 0; E.air = K.air = False; E.y = K.y = 0
    E.warp(M.x - 40, 0); K.warp(M.x + 40, 0); E.face = 1; K.face = -1
    S.land_fx(E); S.land_fx(K)
    E.play('land', fps=14, loop='once'); K.play('land', fps=14, loop='once')
    D.bg = dict(kind='world', variant='gold')
    mix_to(S, 'dawn', 1.0, 80)
    smoke_to(S, 0.0, 30)
    cam.cut(cx=M.x, cy=cam.cyg(6.0), z=6.0, roll=0, hc=38, auto_hc=True); cam.to(6250 - D.f, 'lin', z=7.4, cy=cam.cyg(7.4))
    D.fx('puff', 60, x=M.x, y=0, k='smoke_l', scale=1.2, vy=0.4, alpha=0.7)
    D.fx('motes', 6250 - D.f, 'top', kind='ember', n=16, wind=(0.5, -2.0), alpha=0.7, fadein=10)
    yield 16
    E.play('idle'); K.play('idle')
    yield from D.until(6200, soft=6)
    # back to normal
    for a in (E, K):
        a.flash(4, 1.0)
    E.skin = None; K.skin = None; E.outline = K.outline = 0.0
    E.trail_n = K.trail_n = 0
    for e in list(D.fxs):
        if e['kind'] == 'aura': D.stop_fx(e, 6)
    S.snd('f30/power_down_01', 0.6, dur=1.6, fo=0.5)
    yield from D.until(6248, soft=4)
    # 208.3 .. 208.9: white
    D.flash(20, alpha=1.0, curve='hold')
    S.snd('sfx4/wind_gust', 0.5, dur=2.0, fo=1.0)
    yield from D.until(6268, soft=2)


def epilogue(S):
    D, E, K, M, cam = S.D, S.E, S.K, S.M, S.D.cam
    # 209.0: dawn, the two of them, side by side
    D.bg = dict(kind='world', variant='dawn')
    D.fx('flash', 12, 'screen', alpha=1.0, curve='out', pow=2.0)
    E.face = 1; K.face = -1
    E.warp(M.x - 22, 0); K.warp(M.x + 22, 0)
    E.play('idle'); K.play('idle')
    cam.cut(cx=M.x, cy=20, z=10.5, roll=0, hc=12, auto_hc=False); cam.to(6386 - D.f, 'lin', z=11.5)
    D.fx('motes', 6386 - D.f, 'top', kind='leaf', n=16, wind=(6.0, 1.0), alpha=0.9)
    D.fx('rays', 6386 - D.f, 'over', sx=W * 0.8, sy=-80, n=12, len=1600, color=(150, 230, 255), alpha=0.25, fadein=10)
    S.snd('sfx4/wind_amb', 0.4, dur=4.0, fi=0.5, fo=1.0)
    yield 6
    K.play('talk', fps=7, loop='loop')
    yield from S.say('erzo', 'On reprend notre combat ?', hold=6, cps=2.4)
    K.play('idle'); E.play('thumbs_up_2', fps=10, loop='once')
    yield from S.say('evan', 'Demain.', hold=14, cps=2.0)
    n = 6386 - D.f
    def fade():
        for i in range(1, n + 1):
            D.post['fade'] = ('#000000', min(1.0, (i / max(1, n - 4)) ** 1.5))
            yield 1
    D.go(fade(), 'fx')
    yield n


# =====================================================================================================================
def main(S, end):
    D = S.D
    yield from intro(S)
    if end <= 14.2: return
    yield from duel(S)
    if end <= 51.2: return
    yield from arrival(S)
    if end <= 71.6: return
    yield from mtx_fight(S)
    if end <= 88.4: return
    yield from teamup(S)
    yield from team_attack(S)
    if end <= 115.1: return
    yield from team_combo(S)
    if end <= 130.5: return
    yield from mtx_rage(S)
    if end <= 143.1: return
    yield from breakdown(S)
    yield from powerup(S)
    if end <= 167.7: return
    yield from finale(S)
    if end <= 191.6: return
    yield from last_stand(S)
    yield from climax(S)
    yield from epilogue(S)


def build(end=DUR, out='/home/claude/work/clash/out/film.pk'):
    n = min(NF, T(end))
    D = Director(n)
    S = Stage(D)
    D.run(main(S, end))
    D.save(out)
    return D


if __name__ == '__main__':
    end = float(sys.argv[1]) if len(sys.argv) > 1 else DUR
    D = build(end)
    print('frames', len(D.frames), 'audio events', len(D.audio), 'marks', D.marks)
