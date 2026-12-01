"""Fight choreography primitives (generators) on top of the Director."""
import math
from director import Director, FPS, ease
from gfx import W, H, hexc

KIT = {
    'evan': dict(idle='idle', guard='idle_2', run='run_fast_2', skid='skid', hurt=('hurt', 0), air='hurt_air', down=('down', 0), getup='getup',
                 ball='spin', scheme='blue', hw=7, head=25, fall='fall', land='land', jump='jump'),
    'erzo': dict(idle='idle', guard='guard', run='run_fast', skid='skid', hurt=('hurt', 1), air='hurt_air', down=('down', 0), getup='getup',
                 ball='spin', scheme='fire', hw=8, head=25, fall='jump', land='land', jump='jump'),
    'metallix': dict(idle='idle_glare', guard='fist_ready', run='run', skid='idle', hurt=('hurt_air', 0), air='hurt_air', down=('knocked_down', 0), getup='idle',
                     ball='spin', scheme='purple', hw=12, head=44, fall='hover', land='idle', jump='jump'),
}
# anim, fps, contact (index in anim), reach (px), hy (contact height), power, smear (r, w, a0, a1, ox, oy), snd
MOVES = {
    'evan': {
        'kick': dict(anim='kick', fps=28, contact=4, reach=19, hy=24, power=2, smear=(21, 9, -75, 80, 0, 14), snd='kick'),
        'kick_low': dict(anim='kick', fps=30, contact=2, reach=18, hy=10, power=1, smear=(19, 7, -60, 20, 0, 12), snd='kick', end=3),
        'back_kick': dict(anim='back_kick', fps=26, contact=3, reach=-20, hy=17, power=2, smear=(21, 8, 215, 150, 0, 14), snd='kick'),
        'breakdance': dict(anim='breakdance_kick', fps=24, contact=5, reach=20, hy=16, power=2, smear=(24, 9, 200, -140, 0, 12), snd='kick'),
        'flip_kick': dict(anim='flip_kick', fps=24, contact=1, reach=20, hy=18, power=3, smear=(24, 10, 80, -70, 0, 14), snd='kick'),
        'uppercut': dict(anim='uppercut', fps=20, contact=0, reach=12, hy=34, power=3, smear=(22, 9, -80, 95, 2, 14), snd='kick'),
        'slide': dict(anim='slide', fps=20, contact=0, reach=16, hy=6, power=1, smear=(20, 5, -25, 25, -4, 5), snd='kick'),
    },
    'erzo': {
        'jab': dict(anim='punch', fps=34, contact=3, reach=21, hy=20, power=1, smear=(23, 6, -24, 22, -2, 19), snd='punch'),
        'straight': dict(anim='punch_2', fps=28, contact=4, reach=25, hy=20, power=2, smear=(27, 8, -30, 26, -2, 19), snd='punch'),
        'lunge': dict(anim='lunge_punch', fps=20, contact=2, reach=31, hy=18, power=3, smear=(33, 10, -34, 30, -4, 17), snd='punch'),
        'uppercut': dict(anim='uppercut', fps=20, contact=2, reach=12, hy=32, power=3, smear=(22, 10, -85, 100, 2, 14), snd='punch', scheme='fire'),
        'kick': dict(anim='kick', fps=28, contact=3, reach=20, hy=18, power=2, smear=(22, 8, -60, 60, 0, 12), snd='kick'),
        'dash_punch': dict(anim='dash_punch', fps=30, contact=7, reach=22, hy=16, power=3, smear=(26, 9, -30, 28, -2, 15), snd='punch'),
    },
    'metallix': {
        'punch': dict(anim='punch', fps=14, contact=1, reach=33, hy=30, power=2, smear=(34, 10, -26, 24, -4, 30), snd='metal'),
        'heavy': dict(anim='punch_heavy', fps=12, contact=2, reach=36, hy=30, power=3, smear=(38, 13, 70, -30, -4, 30), snd='metal'),
        'kick': dict(anim='kick', fps=16, contact=2, reach=32, hy=26, power=2, smear=(34, 11, -50, 40, 0, 24), snd='metal'),
        'jet_kick': dict(anim='jet_kick', fps=14, contact=1, reach=34, hy=26, power=3, smear=(36, 12, -50, 40, 0, 24), snd='metal'),
        'kick_high': dict(anim='kick_high', fps=10, contact=0, reach=28, hy=46, power=3, smear=(36, 12, -70, 85, 0, 24), snd='metal'),
        'kick_side': dict(anim='kick_side', fps=10, contact=0, reach=36, hy=30, power=3, smear=(38, 11, -30, 30, -4, 28), snd='metal'),
        'claw': dict(anim='dash_claw', fps=22, contact=3, reach=36, hy=26, power=2, smear=(38, 12, 60, -40, -6, 26), snd='slash'),
        'sweep': dict(anim='sweep', fps=14, contact=1, reach=30, hy=8, power=2, smear=(34, 8, 200, -20, 0, 8), snd='metal'),
    },
}
SND = {
    'sw_s': ['sfx4/whoosh_s%d' % i for i in range(1, 6)], 'sw_m': ['sfx4/whoosh_m%d' % i for i in range(1, 6)], 'sw_l': ['sfx4/whoosh_l%d' % i for i in range(1, 5)],
    'hit_l': ['sfx4/punch_l%d' % i for i in range(1, 6)], 'hit_m': ['sfx4/punch_m%d' % i for i in range(1, 6)], 'hit_h': ['sfx4/punch_h%d' % i for i in range(1, 6)],
    'kick': ['sfx4/kick%d' % i for i in range(1, 5)], 'block': ['sfx4/block1', 'sfx4/block2', 'sfx4/block3'],
    'body': ['sfx4/body%d' % i for i in range(1, 5)], 'land': ['sfx4/land1', 'sfx4/land2', 'sfx4/land3'],
    'boom': ['sfx4/boom1', 'sfx4/boom3', 'sfx4/boom4'], 'boom_l': ['sfx4/boom2', 'f30/explosion_big_04_deep'], 'boom_low': ['sfx4/boom_low'],
    'skid': ['sfx4/skid1', 'sfx4/skid2'], 'dash': ['sfx4/dash1', 'sfx4/dash2'], 'smash': ['sfx4/smash1', 'sfx4/smash2'], 'smash_l': ['sfx4/smash3'],
    'thud': ['sfx4/thud', 'sfx4/thud2'], 'step': ['sfx4/step%d' % i for i in range(1, 5)], 'hstep': ['sfx4/hstep%d' % i for i in range(1, 5)],
    'metal': ['f30/metal_impact_02', 'f30/metal_impact_04', 'f30/metal_clank_01'], 'clang': ['f30/metal_clang_01', 'f30/metal_clang_02', 'f30/metal_impact_01'],
    'slash': ['f30/sword_slash_02', 'f30/sword_slash_03', 'f30/sword_slash_01'], 'sclash': ['f30/sword_clash_01', 'f30/sword_clash_02'],
    'tele': ['f30/teleport_04', 'f30/teleport_01'], 'zap': ['f30/elec_zap_01', 'f30/elec_zap_02', 'f30/elec_zap_03'],
    'expl': ['f30/explosion_big_02', 'f30/explosion_big_03', 'f30/explosion_ezd_01'], 'expl_l': ['f30/explosion_big_01', 'f30/explosion_big_05', 'f30/explosion_big_06'],
    'laser': ['f30/laser_large_01', 'f30/laser_large_02'], 'shot': ['f30/energy_shot_01', 'f30/energy_shot_02'],
    'servo': ['f30/robot_servo_01', 'f30/robot_servo_02', 'f30/robot_servo_whirr_01'], 'stomp': ['f30/mech_stomp_heavy'],
    'thunder': ['f30/thunder_02'], 'fire': ['f30/fire_fireball_01'], 'flame': ['sfx4/flame'],
    'v_evan': ['v/evan_1', 'v/evan_2'], 'v_erzo': ['v/erzo_1'], 'v_metallix': ['vd/robot_voice_01', 'vd/robot_blip_02', 'vd/robot_voice_02'], 'v_unknown': ['vd/robot_data_chirp_01'],
}


def sgn(v):
    return 1 if v >= 0 else -1


class Stage:
    def __init__(self, D):
        self.D = D
        self.E = D.actor('evan', 'evan', -100, 0, 1, mid=16.0)
        self.K = D.actor('erzo', 'erzo', 100, 0, -1, mid=16.0)
        self.M = D.actor('metallix', 'metallix', 0, 0, -1, mid=28.0)
        self.M.visible = False
        self._si = {}
        self._bars = 0.0

    # ---------------------------------------------------------------- sound
    def snd(self, group, vol=1.0, at=None, rate=1.0, delay=0, pan=None):
        files = SND.get(group)
        if files is None: name = group
        else:
            i = self._si.get(group, 0); self._si[group] = i + 1
            name = files[i % len(files)]
        self.D.sfx(name, vol, at=at, rate=rate, delay=delay, pan=pan)

    # ---------------------------------------------------------------- basic states
    def kit(self, a):
        return KIT[a.char]

    def idle(self, a, guard=False):
        k = self.kit(a)
        a.rot = 0.0; a.air = False; a.sx = a.sy = 1.0
        name = k['guard'] if guard else k['idle']
        if a.char == 'metallix': a.pose(name)
        else: a.play(name)

    def dusty(self, a, dur, every=3, k='dust_s', back=6, scale=1.0):
        D = self.D
        def g():
            for i in range(dur):
                if i % every == 0 and a.y < 2:
                    D.fx('puff', 10 if k == 'dust_s' else 12, x=a.x - a.face * back, y=0, k=k, flip=a.face > 0, scale=scale, vx=-a.face * 0.6)
                yield 1
        return D.go(g(), 'fx')

    def dash(self, a, x, dur=None, speed=15.0, e='lin', dust=True, anim=None, trail=None, snd=True):
        D = self.D
        dist = abs(x - a.x)
        if dist < 1: return
        if dur is None: dur = max(2, int(round(dist / speed)))
        a.face = sgn(x - a.x); a.rot = 0; a.air = False
        k = self.kit(a)
        a.play(anim or k['run'], fps=26, loop='loop')
        if snd: self.snd('sw_m', 0.5, at=a)
        if dust: self.dusty(a, dur)
        tr = None
        if trail: tr = D.fx('trail', dur + 6, 'under', attach=a, off=(0, a.mid), len=9, w=7, scheme=trail, alpha=0.7)
        yield from D.move(a, x=x, dur=dur, e=e)

    def skid(self, a, dist, dur=12, face=None):
        """slide backwards (away from facing) by dist px, braking"""
        D = self.D
        k = self.kit(a)
        if face is not None: a.face = face
        a.rot = 0; a.air = False
        if a.char == 'metallix': a.pose('idle')
        else: a.play(k['skid'], fps=14, loop='loop' if a.char == 'evan' else 'once')
        self.snd('skid', 0.6, at=a)
        self.dusty(a, dur, 2, 'skid', back=-8)
        yield from D.move(a, dx=-a.face * dist, dur=dur, e='out3')

    def hop(self, a, x=None, y=0.0, dur=14, h=34.0, anim=None, land=True, spin=False):
        D = self.D
        k = self.kit(a)
        if x is not None and abs(x - a.x) > 1: a.face = sgn(x - a.x) if not spin else a.face
        if spin: a.play(k['ball'], fps=30, loop='loop', air=True)
        elif anim: a.play(anim)
        elif a.char == 'evan': a.play('jump', fps=16, loop='once')
        elif a.char == 'erzo': a.play('jump', fps=16, loop='once')
        else: a.pose('jump')
        self.snd('sw_s', 0.5, at=a)
        yield from D.move(a, x=x if x is not None else a.x, y=y, dur=dur, e='lin', arc=h)
        if land and y <= 0.5:
            self.land_fx(a)
            a.air = False; a.rot = 0
            if a.char == 'metallix': a.pose('idle')
            else: a.play(k['land'], fps=18, loop='once')

    def land_fx(self, a, big=False, snd=True):
        D = self.D
        kk = 'dust_m' if not big else 'dust_l'
        D.fx('puff', 14, x=a.x + 6, y=0, k=kk, vx=0.8)
        D.fx('puff', 14, x=a.x - 6, y=0, k=kk, flip=True, vx=-0.8)
        D.fx('ring', 9, 'under', x=a.x, y=0, r0=5, r1=38 if not big else 64, width=2.0)
        if snd: self.snd('land', 0.7 if not big else 1.0, at=a)
        if big: D.cam.shake(10, 7)

    def crash(self, x, power=1.0, decal='crater'):
        """heavy ground impact at world x"""
        D = self.D
        D.fx('puff', 20, x=x + 12, y=0, k='dust_l', vx=1.2); D.fx('puff', 20, x=x - 12, y=0, k='dust_l', flip=True, vx=-1.2)
        D.fx('puff', 18, x=x, y=2, k='dust_xl' if power > 1.2 else 'dust_l', scale=1.0)
        D.fx('ring', 12, 'under', x=x, y=0, r0=8, r1=90 * power, width=3.5)
        D.fx('debris', 30, x=x, y=3, n=int(12 * power), speed=6.5 * power ** 0.5, pal='rock', spread=150)
        D.fx('debris', 26, x=x, y=3, n=int(8 * power), speed=5.0, pal='grass', spread=160)
        if decal: D.decal(decal, x, 2, 22 * power)
        D.cam.shake(20 * power, 12); D.cam.punch(0.06)
        self.snd('smash', 1.0, at=x); self.snd('boom', 0.7, at=x)

    def boom(self, x, y, size=1.0, scorch=True, snd='expl', shake=True):
        D = self.D
        s = size
        D.flash(5, alpha=min(0.9, 0.45 * s))
        D.fx('puff', 12, x=x, y=y - 12 * s, k='fire_l' if s < 1.6 else 'fire_xl', scale=s if s < 1.6 else s * 0.7)
        for i, (ox, oy, dl) in enumerate([(-16, 4, 2), (15, -2, 3), (2, 16, 4), (-8, -10, 5)]):
            D.fx('puff', 11, x=x + ox * s, y=y + oy * s - 8 * s, k='fire_m', scale=s, delay=dl, flip=i % 2 == 0)
        D.fx('puff', 30, x=x - 6 * s, y=y - 6 * s, k='smoke_l', scale=s * 1.1, delay=5, vy=0.5)
        D.fx('puff', 30, x=x + 12 * s, y=y - 2 * s, k='smoke_l', scale=s * 0.9, delay=8, vy=0.6, flip=True)
        D.fx('sparks', 16, x=x, y=y, n=int(20 * s), speed=8 * s ** 0.5, scheme='fire')
        D.fx('hit', 7, x=x, y=y, r=18 * s, scheme='fire', streaks=14)
        D.fx('debris', 34, x=x, y=max(2, y), n=int(12 * s), speed=7 * s ** 0.5, pal='rock', spread=170)
        if y < 30 * s:
            D.fx('ring', 14, 'under', x=x, y=0, r0=10, r1=110 * s, width=4)
            if scorch: D.decal('scorch', x, 4, 30 * s)
        if shake: D.cam.shake(24 * s, 16); D.cam.punch(0.08)
        if snd: self.snd(snd, 1.0, at=x)

    # ---------------------------------------------------------------- hits
    def smear(self, A, m, scheme=None):
        r, w, a0, a1, ox, oy = m['smear']
        self.D.fx('smear', 5, x=A.x + A.face * ox, y=A.y + oy, r=r, w=w, a0=a0, a1=a1, scheme=scheme or m.get('scheme') or self.kit(A)['scheme'], face=A.face)

    def impact(self, A, V, x, y, power=2, scheme=None, ang=None, quiet=False, cu=False):
        """contact effects; returns hit-stop frames"""
        D = self.D; cam = D.cam
        scheme = scheme or (self.kit(A)['scheme'] if A is not None else 'fire')
        if ang is None: ang = 0 if (A is None or A.face > 0) else 180
        if power <= 1:
            D.fx('hit', 5, x=x, y=y, r=8, scheme=scheme, ang=ang, streaks=5)
            cam.shake(5, 4)
            if not quiet: self.snd('hit_l', 0.8, at=x)
            hs = 1
        elif power == 2:
            D.fx('hit', 6, x=x, y=y, r=12, scheme=scheme, ang=ang, streaks=8)
            D.fx('sparks', 10, x=x, y=y, n=8, speed=5, scheme=scheme)
            cam.punch(0.06); cam.shake(9, 6)
            if not quiet: self.snd('hit_m', 0.95, at=x)
            hs = 3
        elif power == 3:
            D.fx('hit', 7, x=x, y=y, r=17 if not cu else 8, scheme=scheme, ang=ang, streaks=12)
            D.fx('sparks', 13, x=x, y=y, n=16, speed=7 if not cu else 4, scheme=scheme)
            D.fx('ring', 9, x=x, y=y, r0=5, r1=46 if not cu else 24, flat=1.0, width=2.5 if not cu else 1.2)
            D.flash(4, alpha=0.38 if not cu else 0.25)
            cam.punch(0.13); cam.shake(17, 10); cam.kick(2.2 * (1 if (A is None or A.face > 0) else -1))
            D.zoomblur(x, y, 0.05, 3)
            if not quiet: self.snd('hit_h', 1.0, at=x); self.snd('boom_low', 0.5, at=x)
            hs = 5
        else:
            D.fx('hit', 8, x=x, y=y, r=24 if not cu else 10, scheme=scheme, ang=ang, streaks=18)
            D.fx('sparks', 16, x=x, y=y, n=26, speed=9 if not cu else 5, scheme=scheme)
            D.fx('ring', 11, x=x, y=y, r0=6, r1=80 if not cu else 30, flat=1.0, width=3.5 if not cu else 1.4)
            D.fx('lines_r', 10, 'screen', x=x, y=y, n=60, inner=0.3, alpha=0.8, fadeout=5)
            D.flash(6, alpha=0.7 if not cu else 0.3)
            cam.punch(0.2); cam.shake(28, 14); cam.kick(3.5 * (1 if (A is None or A.face > 0) else -1))
            D.zoomblur(x, y, 0.09, 5); D.chroma(7, 5)
            if not quiet: self.snd('hit_h', 1.0, at=x); self.snd('boom', 0.9, at=x)
            hs = 7
        if V is not None:
            V.flash(2, 0.9); V.jit = 1.2 + power
        return hs

    def kw_frames(self, x, y, n=2, col_bg='#000000', col_fg='#000000', col_burst=(255, 255, 255)):
        """black/white impact frames (generator, 2 frames by default)"""
        D = self.D
        D.impact(1, bg=col_bg, fg=col_fg, under=[('jag', 2, dict(x=x, y=y, r=560, n=18, color=col_burst))])
        yield 1
        if n >= 2:
            D.impact(1, bg='#ffffff', fg='#000000', under=[('jag', 2, dict(x=x, y=y, r=340, n=22, rin=0.55, color=(0, 0, 0), alpha=0.0))],
                     over=[('lines_r', 2, dict(x=x, y=y, n=70, inner=0.16, alpha=1.0, color=(0, 0, 0), thick=1.4))])
            yield 1
        for i in range(2, n):
            D.impact(1, bg=col_bg, fg='#ffffff', under=[('jag', 2, dict(x=x, y=y, r=420, n=14, color=col_burst, alpha=0.0))])
            yield 1

    def hurt_pose(self, V, away=None):
        k = self.kit(V)
        V.rot = 0; V.air = False
        V.pose(*k['hurt'])
        if V.char == 'metallix': V.rot = 0

    def recover(self, V, guard=True):
        self.idle(V, guard=guard)

    def flinch(self, V, d, dist=6, dur=7, then=True):
        D = self.D
        self.hurt_pose(V)
        yield from D.move(V, dx=d * dist, dur=dur, e='out3')
        if then: self.recover(V)

    def slide(self, V, d, dist=30, dur=14, then=True):
        D = self.D
        self.hurt_pose(V)
        self.dusty(V, dur, 2, 'skid', back=-4)
        self.snd('skid', 0.5, at=V)
        yield from D.move(V, dx=d * dist, dur=dur, e='out3')
        if then: self.recover(V)

    def launch(self, V, d, vx=7.0, vy=5.5, g=0.55, spin=20.0, bounce=True, down_t=14, then='getup', floor=0.0, on_land=None):
        """knocked through the air in direction d (+1 right / -1 left)"""
        D = self.D
        k = self.kit(V)
        V.air = True
        if V.char == 'metallix': V.play('hurt_air', fps=8, loop='loop', air=True)
        else: V.play(k['air'], fps=16, loop='loop', air=True)
        yield from D.fly(V, d * vx, vy, g=g, spin=-d * spin, floor=floor)
        if on_land: on_land()
        if then == 'feet':            # lands on his feet and skids
            V.rot = 0; V.air = False
            self.land_fx(V)
            V.face = -d
            yield from self.skid(V, min(40.0, vx * 3.0), 9)
            self.idle(V, guard=True)
            return
        self.land_fx(V, big=True)
        self.snd('body', 0.9, at=V)
        if bounce:
            yield from D.fly(V, d * vx * 0.45, max(2.5, abs(vy) * 0.42), g=g, spin=-d * spin * 0.8, floor=floor)
            self.land_fx(V)
            self.snd('body', 0.6, at=V)
        V.rot = 0; V.air = False
        V.pose(*k['down'])
        if V.char != 'metallix':
            self.dusty(V, 8, 2, 'skid', back=0)
        yield from D.move(V, dx=d * 12, dur=8, e='out3')
        if then is None: return
        yield down_t
        if then == 'getup':
            if V.char == 'metallix':
                V.pose('idle')
            else:
                V.play(k['getup'], fps=12, loop='once')
                yield 8
                self.idle(V, guard=True)

    def spike(self, V, x=None, speed=16.0, d=0, then='down', power=1.3):
        """driven into the ground"""
        D = self.D
        k = self.kit(V)
        V.air = True
        V.play(k['air'], fps=18, loop='loop', air=True) if V.char != 'metallix' else V.pose('hurt_air', 1, air=True)
        n = max(1, int(V.y / speed))
        tx = x if x is not None else V.x + d * n * speed * 0.5
        x0, y0 = V.x, V.y
        for i in range(1, n + 1):
            u = i / n
            V.x = x0 + (tx - x0) * u; V.y = y0 * (1 - u); V.rot -= 25
            yield 1
        V.y = 0; V.rot = 0; V.air = False
        self.crash(V.x, power)
        V.pose(*k['down'])

    def strike(self, A, V, mv, res='hit', power=None, kb=None, cancel=0, hs=None, slide_in=True, scheme=None, reach_adj=0.0):
        """A performs move mv on V. res: hit | block | whiff. kb: None (auto) | dict(kind=..)
        cancel: frames of recovery to keep (0 = full recovery unless cancel<0 = none)"""
        D = self.D
        m = MOVES[A.char][mv]
        if V is not None and mv != 'back_kick': A.look(V)
        fps = m['fps']
        A.rot = 0
        A.play(m['anim'], fps=fps, loop='once')
        pre = max(1, int(round(m['contact'] * FPS / fps)))
        self.snd('sw_s' if m['power'] <= 1 else 'sw_m', 0.55, at=A)
        tx = None
        if V is not None and slide_in:
            tx = V.x - A.face * (m['reach'] + self.kit(V)['hw'] + reach_adj)
            if mv == 'back_kick': tx = V.x - A.face * (m['reach'] - self.kit(V)['hw'])
            if abs(tx - A.x) > 70: tx = A.x + sgn(tx - A.x) * 70
        if tx is not None and abs(tx - A.x) > 0.5:
            yield from D.move(A, x=tx, dur=pre, e='in')
        else:
            yield pre
        self.smear(A, m, scheme)
        cxp = A.x + A.face * (m['reach'] + (2 if m['reach'] > 0 else -2)); cyp = A.y + m['hy']
        pw = power if power is not None else m['power']
        d = A.face if mv != 'back_kick' else -A.face
        if res == 'hit' and V is not None:
            hsf = self.impact(A, V, cxp, cyp, pw, scheme or m.get('scheme'), ang=0 if d > 0 else 180, cu=bool(cu))
            if m['snd'] == 'kick': self.snd('kick', 0.7, at=A)
            if m['snd'] in ('metal', 'slash'): self.snd(m['snd'], 0.8, at=A)
            self.hurt_pose(V)
            V.look(A)
            if pw >= 4: yield from self.kw_frames(cxp, cyp, 2)
            yield from D.hitstop(hs if hs is not None else hsf)
            self.react(V, d, pw, kb)
        elif res == 'block' and V is not None:
            D.fx('hit', 5, x=cxp, y=cyp, r=7 + 2 * pw, scheme='white', streaks=6)
            D.fx('sparks', 9, x=cxp, y=cyp, n=6 + 3 * pw, speed=4.5, scheme='white')
            D.cam.shake(4 + 3 * pw, 5)
            self.snd('block', 0.85, at=V)
            V.jit = 1.0 + 0.5 * pw
            yield from D.hitstop(1 if pw < 3 else 3)
            D.go(D.move(V, dx=d * (4 + 4 * pw), dur=6, e='out3'))
        post = int(round((A.nframes() - 1 - m['contact']) * FPS / fps))
        if 'end' in m: post = int(round((m['end'] - m['contact']) * FPS / fps))
        if cancel < 0: post = 0
        elif cancel > 0: post = min(post, cancel)
        if post > 0: yield post

    def act(self, a, gen):
        """run a motion task for an actor, cancelling its previous one"""
        t = getattr(a, 'task', None)
        if t is not None and t is not self.D.cur: t.alive = False
        a.task = self.D.go(gen)
        return a.task

    def halt(self, a):
        t = getattr(a, 'task', None)
        if t is not None and t is not self.D.cur: t.alive = False
        a.task = None

    def react(self, V, d, power, kb=None):
        D = self.D
        if kb is None:
            kb = {1: dict(kind='flinch'), 2: dict(kind='slide', dist=26), 3: dict(kind='launch', vx=7.5, vy=5.5), 4: dict(kind='launch', vx=13, vy=6.5)}[min(4, max(1, power))]
        kind = kb.get('kind')
        if kind == 'none':
            self.halt(V); return None
        if kind == 'flinch': return self.act(V, self.flinch(V, d, kb.get('dist', 6), kb.get('dur', 7), kb.get('then', True)))
        if kind == 'slide': return self.act(V, self.slide(V, d, kb.get('dist', 26), kb.get('dur', 14), kb.get('then', True)))
        if kind == 'launch':
            return self.act(V, self.launch(V, d, kb.get('vx', 7.5), kb.get('vy', 5.5), kb.get('g', 0.55), kb.get('spin', 20.0), kb.get('bounce', True), kb.get('down_t', 14), kb.get('then', 'getup'), on_land=kb.get('on_land')))
        if kind == 'up':
            def up():
                V.air = True; k = self.kit(V)
                V.play(k['air'], fps=16, loop='loop', air=True) if V.char != 'metallix' else V.pose('hurt_air', 0, air=True)
                yield from D.fly(V, d * kb.get('vx', 1.5), kb.get('vy', 11), g=kb.get('g', 0.55), spin=-d * 18, maxf=kb.get('frames', 40))
            return self.act(V, up())
        return None

    def clash(self, A, B, x=None, y=None, power=3, push=44, schemes=None, snd=True, hs=None):
        """both collide at x (they must already be next to each other); burst, then both skid back (generator)"""
        D = self.D; cam = D.cam
        if x is None: x = (A.x + B.x) / 2
        if y is None: y = (A.y + B.y) / 2 + 18
        D.fx('hit', 8, x=x, y=y, r=14 + 4 * power, scheme=(schemes or ('white',))[0], streaks=16)
        D.fx('sparks', 16, x=x, y=y, n=14 + 6 * power, speed=8, scheme='gold')
        D.fx('ring', 12, x=x, y=y, r0=6, r1=40 + 22 * power, flat=1.0, width=3.5)
        if A.y < 2: D.fx('ring', 12, 'under', x=x, y=0, r0=8, r1=60 + 20 * power, width=3)
        D.flash(5, alpha=0.3 + 0.15 * power)
        cam.punch(0.08 + 0.03 * power); cam.shake(10 + 6 * power, 12)
        D.zoomblur(x, y, 0.04 + 0.015 * power, 4)
        if snd: self.snd('hit_h', 1.0, at=x); self.snd('boom', 0.6 + 0.1 * power, at=x); self.snd('block', 0.8, at=x)
        A.jit = B.jit = 3
        if power >= 4: yield from self.kw_frames(x, y, 2)
        yield from D.hitstop(3 + power if hs is None else hs)
        if push:
            t1 = D.go(self.skid(A, push, 14)); t2 = D.go(self.skid(B, push, 14))
            yield from D.join(t1, t2)

    def tele(self, a, x, y=None, scheme=None, snd=True):
        """instant dash/teleport with a streak"""
        D = self.D
        y = a.y if y is None else y
        sc = scheme or self.kit(a)['scheme']
        D.fx('streak', 6, x=a.x, y=a.y + a.mid, x2=x, y2=y + a.mid, w=5, scheme=sc)
        if snd: self.snd('sw_m', 0.6, at=a)
        a.warp(x, y)

    # ---------------------------------------------------------------- camera helpers
    def closeup(self, a, dur, z=18.0, part='face', roll=0.0, dx=0.0, dy=0.0, push=1.07, lines=None, restore=True, bg=None, hc=None, flare=None):
        D = self.D; cam = D.cam
        st = cam.__dict__.copy(); st['tw'] = dict(cam.tw); st['targets'] = list(cam.targets); st['shakes'] = []
        k = self.kit(a)
        py = {'face': k['head'] - 3, 'body': a.mid, 'feet': 5, 'full': a.mid + 2, 'fist': a.mid + 3}[part]
        cam.cut(cx=a.x + dx + a.face * 2, cy=a.y + py + dy, z=z, roll=roll, hc=hc)
        cam.to(dur, 'out', z=z * push)
        old_bg = D.bg
        if bg: D.bg = bg
        if lines == 'r': D.fx('lines_r', dur, 'screen', x=a.x, y=a.y + py, n=50, inner=0.5, alpha=0.7)
        elif lines == 'd': D.fx('lines_d', dur, 'screen', ang=0 if a.face > 0 else 180, alpha=0.6)
        if flare: D.fx('flare', min(dur, 12), 'over', x=a.x + flare[0] * a.face, y=a.y + flare[1], size=flare[2] if len(flare) > 2 else 70, scheme=flare[3] if len(flare) > 3 else 'white')
        yield dur
        if bg: D.bg = old_bg
        if restore:
            cam.__dict__.update(st)
            if cam.mode == 'follow' and cam.targets:
                cam.cx, cam.cy, cam.z = cam._target()
            cam.cut_now = True

    def bars(self, on=True, dur=8):
        D = self.D
        v0 = D.post.get('letterbox', 0.0); v1 = 1.0 if on else 0.0
        def g():
            for i in range(1, dur + 1):
                D.post['letterbox'] = v0 + (v1 - v0) * ease(i / dur, 'io')
                yield 1
        D.go(g(), 'fx')

    def say(self, who, text, hold=20, side=None, cps=1.7, blip=True):
        D = self.D
        side = side or ('right' if who in ('metallix', 'unknown') else 'left')
        u = D.ui('dialog', who=who, text=text, shown=0, side=side, out=None)
        if blip: self.snd('v_' + who, 0.9)
        n = len(text)
        i = 0
        while u['p']['shown'] < n:
            i += 1
            u['p']['shown'] = min(n, int(i * cps))
            yield 1
        yield hold
        for k in range(4, 0, -1):
            u['p']['out'] = k - 1
            yield 1
        D.ui_off(u)

    def aura(self, a, scheme, dur, h=None, w=None, power=1.0, bolts=False):
        D = self.D
        hh = h or (50 if a.char != 'metallix' else 84); ww = w or (20 if a.char != 'metallix' else 30)
        sch_ = {'gold': 'gold_aura', 'fire': 'fire_aura'}.get(scheme, scheme)
        e1 = D.fx('aura', dur, 'under', attach=a, scheme=sch_, h=hh, w=ww, power=power, fadein=5, fadeout=6)
        e2 = D.fx('aura', dur, 'over', attach=a, scheme=sch_, h=hh * 0.8, w=ww * 0.8, power=power * (0.05 if scheme in ('gold', 'fire') else 0.12), fadein=5, fadeout=6)
        es = [e1, e2]
        if bolts: es.append(D.fx('bolt', dur, 'over', attach=a, off=(0, a.mid), r=hh * 0.6, n=2 if dur > 200 else 3, scheme=scheme))
        return es

    def stop(self, es, fade=6):
        for e in es: self.D.stop_fx(e, fade)
