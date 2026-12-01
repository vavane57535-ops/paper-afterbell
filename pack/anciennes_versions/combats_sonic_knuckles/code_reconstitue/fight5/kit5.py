# Director kit v5: sprites only (anims / still sprites / held frames), 3D sets with a shot-based camera,
# exact contact on the real drawn pixels (puppet pictures come from SpriteRush itself), automatic
# direction checks for every effect, one follow camera per location (hard cuts between locations),
# real recorded sounds (CC0).
import json, math, os, sys, base64, io, copy
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/work/fight2')
sys.path.insert(0, '/home/claude/work/puppet')
from geo import Geo, EASE
from sr import api

D = '/home/claude/work/fight5'
FPS, G = 30, 216
BASE = D + '/base5.srush'
geo = Geo(BASE)
base = geo.P
sc = base['scene']
CH = {c['name']: c for c in base['chars']}
AID = {}
for c in base['chars']:
    for a in c['anims']: AID[a['name']] = a['id']
SND = {v['name']: k for k, v in base['sounds'].items()}
SDUR = {v['name']: v['duration'] for v in base['sounds'].values()}
_id = [0]
def uid(p):
    _id[0] += 1
    return f'{p}_v4{_id[0]:05d}'
def jsround(v): return math.floor(v + 0.5)

class Track:
    def __init__(self, default): self.k = {}; self.default = default
    def set(self, f, v, e='linear'): self.k[int(round(f))] = (v, e)
    def at(self, f):
        if not self.k: return self.default
        fs = sorted(self.k)
        if f <= fs[0]: return self.k[fs[0]][0]
        if f >= fs[-1]: return self.k[fs[-1]][0]
        lo, hi = 0, len(fs) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if fs[mid] <= f: lo = mid
            else: hi = mid
        a, b = fs[lo], fs[hi]
        va, ea = self.k[a]; vb = self.k[b][0]
        if ea == 'step' or isinstance(va, bool) or not isinstance(va, (int, float)): return va
        return va + (vb - va) * EASE[ea]((f - a) / (b - a))
    def json(self): return [{'f': f, 'v': v, 'e': e} for f, (v, e) in sorted(self.k.items())]

ACTORS = []
class Actor:
    def __init__(self, name, char, x, y=G, face='R', z=0, frm=0, to=None):
        self.name, self.cname, self.char, self.z = name, char, CH[char]['id'], z
        self.frm, self.to = frm, to
        self.T = {'x': Track(x), 'y': Track(y), 'scale': Track(1), 'sx': Track(1), 'sy': Track(1), 'rot': Track(0),
                  'opacity': Track(1), 'flip': Track(False), 'flipY': Track(False)}
        self.anims, self.fx = [], []
        t0 = frm or 0
        self.T['x'].set(t0, x); self.T['y'].set(t0, y)
        self.T['opacity'].set(0, 1, 'step'); self.T['rot'].set(0, 0, 'step'); self.T['flip'].set(0, face == 'L', 'step')
        self.T['sx'].set(0, 1, 'step'); self.T['sy'].set(0, 1, 'step'); self.T['scale'].set(0, 1, 'step')
        ACTORS.append(self)
    # --- position ---
    def x(self, f, v, e='linear'): self.T['x'].set(f, v, e)
    def y(self, f, v, e='linear'): self.T['y'].set(f, v, e)
    def xy(self, f, x, y, e='linear'): self.x(f, x, e); self.y(f, y, e)
    def pos(self, f): return self.T['x'].at(f), self.T['y'].at(f)
    def hold(self, f, e='linear'):
        x, y = self.pos(f); self.xy(f, round(x, 2), round(y, 2), e)
    def move(self, f0, f1, x1=None, y1=None, e='out'):
        x0, y0 = self.pos(f0)
        self.xy(f0, round(x0, 2), round(y0, 2), e)
        self.xy(f1, x0 if x1 is None else x1, y0 if y1 is None else y1)
    def face(self, f, d): self.T['flip'].set(f, d == 'L', 'step')
    def facing(self, f): return 'L' if self.T['flip'].at(f) else 'R'
    def dirx(self, f): return -1 if self.T['flip'].at(f) else 1
    def op(self, f, v): self.T['opacity'].set(f, v, 'step')
    def rot(self, f, v, e='linear'): self.T['rot'].set(f, v, e)
    def stretch(self, f, sx, sy, e='linear'): self.T['sx'].set(f, sx, e); self.T['sy'].set(f, sy, e)
    def scale(self, f, v, e='linear'): self.T['scale'].set(f, v, e)
    def squash(self, f, k=1.0, dur=6):
        self.stretch(f - 1, 1, 1, 'step'); self.stretch(f, 1 + 0.25 * k, 1 - 0.2 * k, 'out'); self.stretch(f + dur, 1, 1, 'step')
    # --- animation ---
    def _put(self, k):
        self.anims = [a for a in self.anims if a['f'] != k['f']]
        self.anims.append(k)
        self.anims.sort(key=lambda a: a['f'])
    def play(self, f, anim, speed=1, loop='auto', frame=0):
        self._put({'f': int(f), 'anim': AID[anim], 'mode': 'play', 'frame': int(frame), 'speed': speed, 'loop': loop})
    def still(self, f, anim, idx=0):
        """a still sprite (one frame of an anim, not animated)"""
        self._put({'f': int(f), 'anim': None, 'mode': 'sprite', 'sprite': geo.anim[anim][1]['frames'][idx]['sprite'], 'frame': 0, 'speed': 1})
    def hold_frame(self, f, anim, frame):
        """freeze on one frame of an anim (the contact frame of a strike...)"""
        self._put({'f': int(f), 'anim': AID[anim], 'mode': 'hold', 'frame': int(frame), 'speed': 1, 'loop': 'auto'})
    def key_at(self, f):
        cur = None
        for a in self.anims:
            if a['f'] <= f and (cur is None or a['f'] >= cur['f']): cur = a
        if cur is None and self.anims: cur = self.anims[0]
        return cur
    def afx(self, t, f, dur, **p): self.fx.append({'id': uid('afx'), 'type': t, 'f': int(f), 'dur': int(dur), 'p': p})
    def clear_from(self, f):
        """forget every key from frame f on (a new shot / location starts there)"""
        for t in self.T.values():
            for k in [k for k in t.k if k >= f]: del t.k[k]
        self.anims = [a for a in self.anims if a['f'] < f]
    def json(self):
        an = [dict(a) for a in self.anims]
        return {'id': uid('act'), 'name': self.name, 'char': self.char, 'from': self.frm, 'to': self.to,
                'keys': {k: t.json() for k, t in self.T.items()}, 'anims': an, 'fx': self.fx}

# ---------- scene FX & sound ----------
FX, AUD, CAMEV, DIRS, HITS = [], [], [], [], []
def fx(t, f, dur, x=240, y=135, behind=False, zs=False, **p):
    e = {'id': uid('fx'), 'type': t, 'f': int(f), 'dur': int(dur), 'x': round(x), 'y': round(y), 'behind': behind, 'p': p}
    if zs: e['_zs'] = True
    FX.append(e)
    return e
def snd(name, f, vol=1.0, off=0.0, dur=None):
    if f < 0: return
    full = int(math.ceil(SDUR[name] * FPS))
    AUD.append({'id': uid('aud'), 'snd': SND[name], 'f': int(f), 'vol': round(vol * 0.6, 3), 'off': off, 'dur': int(dur or full)})
_rr = {}
def sfx(kind, f, vol=1.0, **kw):
    """a real recording of this kind, varied (punch_m -> punch_m1..5 in turn)"""
    names = sorted(n for n in SND if n.rstrip('0123456789') == kind) or [kind]
    i = _rr.get(kind, 0); _rr[kind] = i + 1
    snd(names[i % len(names)], f, vol, **kw)
def cam_punch(f, amount, tau=5, rot=0.0): CAMEV.append((f, amount, tau, rot))
def hitstop(f, n):
    if n > 0: fx('hitstop', f, n)
def expect_dir(e, dirx, why):
    """remember which way an effect must point (checked at the end)"""
    DIRS.append((e, dirx, why))
    return e

# ---------- evaluation: what SpriteRush will draw ----------
def freeze(f):
    m = f
    for e in FX:
        if e['type'] == 'hitstop' and e['f'] <= f < e['f'] + e['dur'] and e['f'] < m: m = e['f']
    return m
def frozen_between(a, b):
    if b <= a: return 0
    iv = sorted([max(a, e['f']), min(b, e['f'] + e['dur'])] for e in FX if e['type'] == 'hitstop' and min(b, e['f'] + e['dur']) > max(a, e['f']))
    if not iv: return 0
    tot, cs, ce = 0, iv[0][0], iv[0][1]
    for s0, e0 in iv[1:]:
        if s0 <= ce: ce = max(ce, e0)
        else: tot += ce - cs; cs, ce = s0, e0
    return tot + ce - cs

def state(act, f):
    fa = freeze(f)
    st = {k: act.T[k].at(fa) for k in ('x', 'y', 'scale', 'sx', 'sy', 'rot', 'opacity')}
    st['flip'] = bool(act.T['flip'].at(fa)); st['flipY'] = bool(act.T['flipY'].at(fa))
    st['fa'] = fa
    k = act.key_at(fa)
    st['key'] = k
    if not k: return st
    if k['mode'] == 'sprite':
        st['sprite'] = k['sprite']
    else:
        c, an = geo.anim_by_id[k['anim']]
        if k['mode'] == 'hold': idx = k.get('frame', 0)
        else:
            el = max(0, fa - k['f'] - frozen_between(k['f'], fa))
            idx = Geo.anim_index(an, el / FPS * (k.get('speed') or 1), k.get('loop'))
            if k.get('frame'):
                lp = k['loop'] if k.get('loop') and k['loop'] != 'auto' else an.get('loop')
                idx = min(idx + k['frame'], len(an['frames']) - 1) if lp == 'once' else (idx + k['frame']) % len(an['frames'])
        st['anim'], st['idx'] = an['name'], idx
        st['sprite'] = an['frames'][idx]['sprite']
    return st

def mask(act, f, part=None):
    """part = (y0, y1): only the rows of that band (relative to the feet, negative = up), e.g. the fist height"""
    m = _mask(act, f)
    if m is None or part is None: return m
    left, top, mm = m
    ay = jsround(act.pos(freeze(f))[1])
    mm = mm.copy()
    for r in range(mm.shape[0]):
        y = top + r - ay
        if y < part[0] or y > part[1]: mm[r, :] = False
    return left, top, mm

def _mask(act, f):
    """(left, top, bool mask) of what is drawn for act at frame f, in world pixels (scale 1, no rotation)"""
    st = state(act, f)
    assert abs(st['rot']) < 0.5 and abs(st['scale'] * st['sx'] - 1) < 0.02 and abs(st['scale'] * st['sy'] - 1) < 0.02, (act.name, f, 'mask needs scale 1, no rotation')
    ax, ay = jsround(st['x']), jsround(st['y'])
    sid = st.get('sprite')
    if sid is None: return None
    s = geo.spr[sid]
    m = geo.mask(sid)
    ch = geo.char_of_sprite[sid]
    mir = st['flip'] != bool(ch.get('facesLeft'))
    dx = dy = 0
    if 'anim' in st:
        fr = geo.anim[st['anim']][1]['frames'][st['idx']]
        dx, dy = fr.get('dx', 0), fr.get('dy', 0)
    top = ay + (-s['py'] + dy)
    if mir:
        left = ax + (s['px'] - dx - s['w']); m = m[:, ::-1]
    else:
        left = ax + (-s['px'] + dx)
    return int(round(left)), int(round(top)), m

def overlap(a, b):
    (ax, ay, am), (bx, by, bm) = a, b
    x0, y0 = max(ax, bx), max(ay, by)
    x1, y1 = min(ax + am.shape[1], bx + bm.shape[1]), min(ay + am.shape[0], by + bm.shape[0])
    if x1 <= x0 or y1 <= y0: return 0, None
    o = am[y0 - ay:y1 - ay, x0 - ax:x1 - ax] & bm[y0 - by:y1 - by, x0 - bx:x1 - bx]
    n = int(o.sum())
    if not n: return 0, None
    ys, xs = np.nonzero(o)
    return n, (x0 + xs.mean(), y0 + ys.mean())

def shifted(m, dx, dy=0): return (m[0] + dx, m[1] + dy, m[2])

def touch(att, f, part, dfn, ov=2, mover='att', vertical=False, label='', body_ok=6):
    """Slide `mover` (horizontally, or vertically) so that the attacker's `part` (gant_av, pied_av...) bites
    `ov` px into the defender at frame f (keys the positions at f). Returns the contact point."""
    dirx = att.dirx(f)
    xa, ya = att.pos(f); xd, yd = dfn.pos(f)
    att.xy(f, jsround(xa), jsround(ya)); dfn.xy(f, jsround(xd), jsround(yd))
    pm = mask(att, f, part)
    dm = mask(dfn, f)
    if pm is None or dm is None or not pm[2].any(): raise ValueError('nothing to touch: ' + label)
    step = (0, 1) if vertical else (dirx, 0)
    if vertical == 'up': step = (0, -1)
    if vertical == 'diag': step = (dirx, 1)          # a kick coming down at an angle
    found = None
    for s in range(-200, 201):
        n, pt = overlap(shifted(pm, step[0] * s, step[1] * s), dm)
        if n > 0:
            found = s; break
    if found is None: raise ValueError('the strike can not reach: ' + label)
    s = found + ov - 1
    while True:   # the tip must really bite ov px
        n, pt = overlap(shifted(pm, step[0] * s, step[1] * s), dm)
        if n >= ov or s > found + 6: break
        s += 1
    if mover == 'att':
        att.xy(f, jsround(xa) + step[0] * s, jsround(ya) + step[1] * s)
    else:
        dfn.xy(f, jsround(xd) - step[0] * s, jsround(yd) - step[1] * s)
    am, dm2 = mask(att, f), mask(dfn, f)
    n, pt = overlap(mask(att, f, part), dm2)
    assert n > 0, label
    nb, _ = overlap(am, dm2)
    HITS.append(dict(f=f, a=att.name, d=dfn.name, part=part, label=label, pt=pt, dirx=dirx, n=n, body=nb - n))
    if not vertical and (dfn.pos(f)[0] - att.pos(f)[0]) * dirx <= 0:
        raise ValueError('attacker does not face the defender: ' + label)
    return pt

def gap(a, b, f):
    """free pixels between two actors at f (0 = touching)"""
    ma, mb = mask(a, f), mask(b, f)
    n, _ = overlap(ma, mb)
    if n: return -n
    for d in range(1, 80):
        if overlap(shifted(ma, d), mb)[0] or overlap(shifted(ma, -d), mb)[0]: return d
    return 99

# ---------- hits, blocks, dust (directions come from the geometry, never typed) ----------
def hit_fx(f, pt, power='m', att=None, target=None, hs=None, slash=None, vol=1.0, sound=None, ring=0, flash=0.0, zp=None, rot=0.0):
    size = {'l': 18, 'm': 28, 'h': 40, 'x': 58}[power]
    dirx = att.dirx(f) if att else 1
    x, y = pt
    fx('impact', f, 8, x, y, behind=True, zs=True, size=size, palette='blanc', rays=12)
    expect_dir(fx('splash', f, 11, x, y, zs=True, size=int(size * 0.95), palette='feu', dir=0 if dirx > 0 else 180, spread=100, count={'l': 6, 'm': 9, 'h': 13, 'x': 18}[power]), dirx, 'éclats du coup de ' + (att.name if att else '?'))
    fx('sparks', f + 1, 12, x, y, zs=True, size=int(size * 0.75), count=8 + size // 5, color='#fff6c8', gravity=0.35)
    if ring: fx('shockwave', f, 12, x, y, behind=True, zs=True, size=ring, flat=0.45, color='#fff2d8', thickness=3)
    if slash:
        ang, sweep, sz = slash
        expect_dir(fx('slash', f - 2, 7, x - dirx * 6, y, zs=True, size=sz, angle=ang, sweep=sweep, thickness=5, palette='electrique' if att and att.cname == 'Sonic' else 'feu', flip=dirx < 0), dirx, 'traînée du coup de ' + att.name)
    hitstop(f, {'l': 2, 'm': 4, 'h': 6, 'x': 10}[power] if hs is None else hs)
    fx('shake', f, {'l': 5, 'm': 8, 'h': 12, 'x': 18}[power], intensity={'l': 2, 'm': 3, 'h': 5, 'x': 8}[power])
    if flash: fx('flash', f, 2, color='#ffffff', opacity=flash)
    if target:
        target.afx('tint', f + 1, 2, color='#ffffff', amount=0.35)
    if sound != '':
        sfx(sound or {'l': 'punch_l', 'm': 'punch_m', 'h': 'punch_h', 'x': 'smash'}[power], f, vol)
    cam_punch(f, zp if zp is not None else {'l': 0.05, 'm': 0.09, 'h': 0.15, 'x': 0.26}[power], 6, rot)

def block_fx(f, pt, att, hs=2):
    x, y = pt
    fx('sparks', f, 9, x, y, zs=True, size=16, count=12, color='#ffffff', gravity=0.1)
    fx('shockwave', f, 8, x, y, behind=True, zs=True, size=26, flat=0.9, color='#ffffff', thickness=2)
    fx('impact', f, 6, x, y, behind=True, zs=True, size=12, palette='blanc', rays=8)
    hitstop(f, hs); fx('shake', f, 5, intensity=2)
    sfx('block', f, 0.9); cam_punch(f, 0.04, 4)

def dust(f, x, dirx=0, size=10, count=4, dur=16, y=G, color='#cdb8a0'):
    """small puffs at the feet; dirx = way they are blown (+1 right, -1 left, 0 both)"""
    d = '0' if dirx == 0 else ('1' if dirx > 0 else '-1')
    e = fx('dust', f, dur, x, y, zs=True, size=min(size, 12), dir=d, color=color, count=min(count, 5))
    if dirx: expect_dir(e, dirx, 'poussière')
    return e

def skid(act, f0, f1, x1, color='#cdb8a0', every=3, e='out'):
    """pushed back on the feet: slide with dust puffs blown the way of the slide"""
    x0, y0 = act.pos(f0)
    act.xy(f0, round(x0), y0, e); act.xy(f1, x1, y0)
    dirx = 1 if x1 > x0 else -1
    for f in range(f0, f1 - 2, every):
        dust(f, act.pos(f)[0] - dirx * 4, dirx=dirx, size=8, count=3, dur=14, color=color)
    sfx('skid', f0, 0.5)

def afterimages(act, f, dur, color='#8fd8ff', count=3, gap=1, opacity=0.45):
    act.afx('afterimage', f, dur, count=count, gap=gap, mode='color', color=color, opacity=opacity)

# ---------- camera: a list of SHOTS (hard cuts between them), each its own angle in the 3D set ----------
SHOTS = []
BARS = 28
HALF = 135 - BARS
VIS = 2 * HALF
def shot(f0, f1, who='SK', zoom=None, zmin=1.8, zmax=2.8, dx=0.0, dy=0.0, yaw=0.0, height=None, dist=320, roll=0.0,
         ease='smooth', smooth=5, omega=8.0, ahead=4, blend=False, ground=58.0):
    """from f0 to f1 one camera set-up: who it looks at, zoom (auto from the fighters if None),
    yaw / height / dist / roll = value or (start, end) over the shot (3D: turn around, low/high angle, perspective)"""
    SHOTS.append(dict(f0=f0, f1=f1, who=who, zoom=zoom, zmin=zmin, zmax=zmax, dx=dx, dy=dy, yaw=yaw, height=height, dist=dist,
                      roll=roll, ease=ease, smooth=smooth, omega=omega, ahead=ahead, blend=blend, ground=ground))

def _ev(v, t, f):
    if callable(v): return v(f)
    if isinstance(v, (tuple, list)): return v[0] + (v[1] - v[0]) * t
    return v

def build_camera(length, actors, handheld=0.5):
    ss = sorted(SHOTS, key=lambda s: s['f0'])
    assert ss[0]['f0'] == 0 and ss[-1]['f1'] == length, ('camera must cover the film', ss[0]['f0'], ss[-1]['f1'], length)
    for a, b in zip(ss, ss[1:]): assert a['f1'] == b['f0'], ('camera gap/overlap', a['f0'], a['f1'], b['f0'])
    cam = []
    for si, sh in enumerate(ss):
        n = sh['f1'] - sh['f0']
        tgt = []
        for f in range(sh['f0'], sh['f1']):
            t = EASE[sh['ease']]((f - sh['f0']) / max(1, n - 1))
            fz = freeze(f)
            who = sh['who']
            if callable(who): pts = [who(f)]
            elif isinstance(who, tuple): pts = [who]
            else:
                pts = []
                for g in range(f, min(sh['f1'], f + sh['ahead'] + 1)):
                    gz = freeze(g)
                    for k in who:
                        a = actors[k]
                        if a.T['opacity'].at(gz) > 0.5 and (a.frm is None or gz >= a.frm) and (a.to is None or gz <= a.to):
                            pts.append(a.pos(gz))
                if not pts: pts = [tgt[-1][:2]] if tgt else [(240, G)]
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            x0, x1, ytop, ybot = min(xs), max(xs), min(ys) - 40, max(ys)
            z = _ev(sh['zoom'], t, f) if sh['zoom'] is not None else max(sh['zmin'], min(sh['zmax'], min(480.0 / (x1 - x0 + 100.0), VIS / (ybot - ytop + 34.0))))
            cx = (x0 + x1) / 2 + _ev(sh['dx'], t, f)
            cy = G - sh['ground'] / z
            if not (callable(who) or isinstance(who, tuple)):
                if cy - HALF / z > ytop - 10: cy = ytop - 10 + HALF / z
            cy += _ev(sh['dy'], t, f)
            tgt.append((cx, cy, z))
        # smooth inside the shot
        W = sh['smooth']
        sm = []
        for i in range(n):
            acc = [0.0, 0.0, 0.0]; tw = 0.0
            for j in range(-W, W + 1):
                g = min(n - 1, max(0, i + j)); wt = W + 1 - abs(j)
                for q in range(3): acc[q] += tgt[g][q] * wt
                tw += wt
            sm.append([v / tw for v in acc])
        st = None
        dt = 1.0 / FPS
        if sh['blend'] and cam: st = [list(cam[-1][1:4]), [0.0, 0.0, 0.0]]
        for i in range(n):
            f = sh['f0'] + i
            goal = sm[min(n - 1, i + 2)]
            if st is None: st = [list(sm[i]), [0.0, 0.0, 0.0]]
            else:
                w = sh['omega']
                for q in range(3):
                    x, v = st[0][q], st[1][q]
                    fct = 1 + 2 * dt * w; hoo = dt * w * w; hhoo = dt * hoo; det = 1 / (fct + hhoo)
                    st[0][q] = (fct * x + dt * v + hhoo * goal[q]) * det
                    st[1][q] = (v + hoo * (goal[q] - x)) * det
            t = EASE[sh['ease']](i / max(1, n - 1))
            cam.append([f, st[0][0], st[0][1], st[0][2], _ev(sh['roll'], t, f), _ev(sh['yaw'], t, f), _ev(sh['height'], t, f), _ev(sh['dist'], t, f), si])
    for c in cam:
        f = c[0]
        for (f0, amt, tau, rot) in CAMEV:
            if f >= f0 and cam[min(len(cam) - 1, f0)][8] == c[8]:
                k = math.exp(-(f - f0) / tau)
                c[3] *= 1 + amt * k
                c[4] += rot * k
        c[1] += handheld * (0.55 * math.sin(f * 0.071) + 0.35 * math.sin(f * 0.137 + 1.3)) / c[3]
        c[2] += handheld * (0.45 * math.sin(f * 0.059 + 0.7) + 0.3 * math.sin(f * 0.151 + 2.1)) / c[3]
    starts = set(s['f0'] for s in ss if not s['blend'])
    keys = {k: [] for k in ('x', 'y', 'zoom', 'rot', 'yaw', 'height', 'dist')}
    for f, x, y, z, r, yaw, h, d, si in cam:
        e = 'step' if (f + 1) in starts else 'linear'
        keys['x'].append({'f': f, 'v': round(x, 2), 'e': e})
        keys['y'].append({'f': f, 'v': round(y, 2), 'e': e})
        keys['zoom'].append({'f': f, 'v': round(z, 4), 'e': e})
        keys['rot'].append({'f': f, 'v': round(r, 3), 'e': e})
        keys['yaw'].append({'f': f, 'v': round(yaw, 3), 'e': e})
        keys['height'].append({'f': f, 'v': round(h if h is not None else (G - y), 3), 'e': e})
        keys['dist'].append({'f': f, 'v': round(d, 2), 'e': e})
    return keys, cam

# ---------- heavy hits: the whole package (impact frames, hit-stop, punch-in, shake, lines, ground ring) ----------
def big_hit(f, pt, att, dfn, power='h', sound=None, ring=True, frames=None, mode=None, hs=None, roll=None, vol=1.0):
    dirx = att.dirx(f)
    x, y = pt
    size = {'m': 30, 'h': 44, 'x': 62}[power]
    fx('impact', f, 9, x, y, behind=True, zs=True, size=size, palette='blanc', rays=14)
    expect_dir(fx('splash', f, 12, x, y, zs=True, size=int(size * 0.9), palette='feu', dir=0 if dirx > 0 else 180, spread=90, count={'m': 10, 'h': 15, 'x': 20}[power]), dirx, 'éclats du coup de ' + att.name)
    fx('sparks', f + 1, 14, x, y, zs=True, size=int(size * 0.8), count=12 + size // 4, color='#fff6c8', gravity=0.3)
    nf = frames if frames is not None else {'m': 0, 'h': 2, 'x': 3}[power]
    if nf: fx('impactframe', f, nf, x, y, mode=mode or ('blanc' if power != 'x' else 'noir'), alternate=True, rays=30)
    hitstop(f, hs if hs is not None else {'m': 5, 'h': 8, 'x': 12}[power])
    fx('shake', f, {'m': 10, 'h': 14, 'x': 20}[power], intensity={'m': 4, 'h': 7, 'x': 11}[power], axis='xy')
    if power != 'm':
        expect_dir(fx('speedlines', f + nf, 8, mode='radial', density=28, color='#ffffff', opacity=0.7, dir='1' if dirx > 0 else '-1'), dirx, 'lignes du choc')
    if ring:
        fx('shockwave', f, 14, dfn.pos(f)[0], G - 1, behind=True, zs=True, size={'m': 30, 'h': 48, 'x': 80}[power], flat=0.22, color='#fff2d8', thickness=3)
        dust(f + 1, dfn.pos(f)[0], dirx=dirx, size=12, count=5, dur=20)
    dfn.afx('tint', f + nf, 3, color='#ffffff', amount=0.5)
    if sound is None:
        sfx({'m': 'punch_m', 'h': 'punch_h', 'x': 'smash'}[power], f, vol)
        if power != 'm': snd('boom_low', f, 0.55 * vol)
        if power == 'x': sfx('boom', f, 0.8 * vol)
    elif sound: sfx(sound, f, vol)
    cam_punch(f + nf, {'m': 0.12, 'h': 0.22, 'x': 0.34}[power], 6, (roll if roll is not None else {'m': 1.5, 'h': 3.0, 'x': 5.0}[power]) * -dirx)

def knock_slide(act, f0, dx, dur, color='#d9a47a', every=3):
    """driven back on the feet: a trench of dust"""
    x0, y0 = act.pos(f0)
    act.xy(f0, round(x0), y0, 'out'); act.xy(f0 + dur, round(x0 + dx), y0)
    d = 1 if dx > 0 else -1
    for f in range(f0, f0 + dur - 2, every):
        dust(f, act.pos(f)[0] - d * 5, dirx=d, size=9, count=3, dur=16, color=color)
    sfx('skid', f0, 0.6)

def knock_fly(act, f0, dx, h, dur, spin=0, color='#d9a47a', land=True):
    """launched: an arc with afterimages, then the landing (dust, thud)"""
    x0, y0 = act.pos(f0)
    act.xy(f0, round(x0), y0, 'linear'); act.y(f0, y0, 'out')
    act.y(f0 + dur // 2, y0 - h, 'in'); act.y(f0 + dur, G)
    act.x(f0 + dur, round(x0 + dx))
    if spin:
        act.rot(f0, 0, 'linear'); act.rot(f0 + dur - 1, spin, 'step'); act.rot(f0 + dur, 0, 'step')
    afterimages(act, f0, dur, color='#ffffff', count=3, gap=2, opacity=0.35)
    if land:
        dust(f0 + dur, x0 + dx, dirx=0, size=12, count=5, dur=20, color=color)
        sfx('thud', f0 + dur, 0.8); fx('shake', f0 + dur, 8, intensity=4)
# ---------- checks ----------
def check_dirs():
    bad = []
    for e, dirx, why in DIRS:
        p = e['p']
        if e['type'] == 'splash':
            ok = (p['dir'] == 0) == (dirx > 0)
        elif e['type'] == 'slash':
            ok = bool(p.get('flip')) == (dirx < 0)
        elif e['type'] == 'dust':
            ok = p['dir'] == ('1' if dirx > 0 else '-1')
        elif e['type'] == 'speedlines':
            ok = p['dir'] == ('1' if dirx > 0 else '-1')
        else: ok = True
        if not ok: bad.append((e['f'], e['type'], why))
    return bad

def check_facing(a, b, f0, f1, exempt=()):
    """the two fighters look at each other on [f0, f1) (outside exempt ranges)"""
    bad = []
    for f in range(f0, f1):
        if any(x0 <= f < x1 for x0, x1 in exempt): continue
        fa = freeze(f)
        if a.T['opacity'].at(fa) < 0.5 or b.T['opacity'].at(fa) < 0.5: continue
        xa, xb = a.pos(fa)[0], b.pos(fa)[0]
        if abs(xa - xb) < 2: continue
        if (xb - xa) * a.dirx(fa) < 0 or (xa - xb) * b.dirx(fa) < 0: bad.append(f)
    return bad


def miss(att, f, dfn, want=3, mover='dfn'):
    """a near miss: slide `mover` so that the strike passes `want` px from the other fighter at f"""
    dirx = att.dirx(f)
    m = dfn if mover == 'dfn' else att
    x, y = m.pos(f)
    m.xy(f, jsround(x), jsround(y))
    away = (dirx if mover == 'dfn' else -dirx)
    for _ in range(80):
        g = gap(att, dfn, f)
        if g == want: break
        m.x(f, m.pos(f)[0] + (away if g < want else -away))
    return gap(att, dfn, f)

def strike(act, fc, anim, idx, speed=1.0, hold=0, wind=None):
    """play `anim` so that frame idx shows at fc; optionally hold the anticipation frame `wind` (a pause
    before the blow) and the contact frame for `hold` frames"""
    _, a = geo.anim[anim]
    fps = a.get('fps') or 12
    lead = sum((a['frames'][i].get('dur') or 1) for i in range(idx)) / fps * FPS / speed
    f0 = fc - max(1, int(round(lead)))
    if wind is not None:
        wi, wn = wind
        act.hold_frame(f0 - wn, anim, wi)
    act.play(f0, anim, speed, 'once')
    act.hold_frame(fc, anim, idx)
    return f0

def save(path, length, name, actors, envs):
    keys, cam = build_camera(length, actors)
    sc['camera'] = {'keys': keys}
    for e in FX:
        if e.pop('_zs', False) and 'size' in e['p']:
            z = cam[min(e['f'], len(cam) - 1)][3]
            k = max(0.35, min(1.0, 1.2 / z))
            e['p']['size'] = max(4, int(round(e['p']['size'] * k)))
    sc['actors'] = [a.json() for a in sorted(ACTORS, key=lambda a: a.z)]
    FX.sort(key=lambda e: e['type'] == 'letterbox')
    sc['fx'] = FX
    sc['audio'] = sorted(AUD, key=lambda a: a['f'])
    sc['len'] = length
    sc['layers'] = []
    for e in sc['envs']:
        e['from'], e['to'] = envs.get(e['name'], (999999, 999999))
        e['skyStretch'] = 3
    base['name'] = name
    json.dump(base, open(path, 'w'), default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    return cam
