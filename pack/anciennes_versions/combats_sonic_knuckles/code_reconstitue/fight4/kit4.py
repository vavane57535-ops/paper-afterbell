# Director kit v4: actors animated by PUPPETS (limbs posed by angle) or by sprites (anims / still sprites),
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
import poses as PL

D = '/home/claude/work/fight4'
FPS, G = 30, 216
BASE = D + '/base4.srush'
geo = Geo(BASE)
base = geo.P
sc = base['scene']
CH = {c['name']: c for c in base['chars']}
AID = {}
for c in base['chars']:
    for a in c['anims']: AID[a['name']] = a['id']
SND = {v['name']: k for k, v in base['sounds'].items()}
SDUR = {v['name']: v['duration'] for v in base['sounds'].values()}
PARTS = {cn: {p['name']: p['id'] for p in CH[cn]['rig']['parts']} for cn in ('Sonic', 'Knuckles')}
ALTS = {cn: {((next(p['name'] for p in CH[cn]['rig']['parts'] if p['id'] == a['part'])), a['name']): a['sprite'] for a in CH[cn]['rig'].get('alts', [])} for cn in ('Sonic', 'Knuckles')}
POSES = {'Sonic': PL.sonic(), 'Knuckles': PL.knux()}
RIGS = {'Sonic': PL.RS, 'Knuckles': PL.RK}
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

def pose_copy(char, p, **mods):
    q = copy.deepcopy(POSES[char][p] if isinstance(p, str) else p)
    for k, v in mods.items():
        if v is None: q.pop(k, None)
        elif k == 'a': q['a'].update(v)
        else: q[k] = v
    return q

def lerp_pose(p0, p1, t):
    out = {'a': {}, 'ox': (p0.get('ox') or 0) + ((p1.get('ox') or 0) - (p0.get('ox') or 0)) * t,
           'oy': (p0.get('oy') or 0) + ((p1.get('oy') or 0) - (p0.get('oy') or 0)) * t}
    for k in set(p0.get('a', {})) | set(p1.get('a', {})):
        a0 = p0.get('a', {}).get(k, 0); a1 = p1.get('a', {}).get(k, 0)
        out['a'][k] = a0 + (a1 - a0) * t
    for k in ('s', 'h', 'z'):
        if p0.get(k): out[k] = p0[k]
    if p0.get('plant') is False: out['plant'] = False
    return out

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
    def rig(self, f, pose, e='smooth', **mods):
        """the puppet takes `pose` (a name from the pose library or a dict) at f; e = ease towards the next key"""
        p = pose_copy(self.cname, pose, **mods)
        self._put({'f': int(f), 'anim': None, 'mode': 'rig', 'pose': p, 'e': e, 'frame': 0, 'speed': 1})
    def key_at(self, f):
        cur = None
        for a in self.anims:
            if a['f'] <= f and (cur is None or a['f'] >= cur['f']): cur = a
        if cur is None and self.anims: cur = self.anims[0]
        return cur
    def pose_at(self, f):
        """puppet pose shown at (time-mapped) frame f, like SpriteRush (rig.poseAt)"""
        k = self.key_at(f)
        if not k or k['mode'] != 'rig': return None
        nxt = None
        for q in self.anims:
            if q['f'] > k['f'] and (nxt is None or q['f'] < nxt['f']): nxt = q
        p0 = k['pose']
        if not nxt or nxt['mode'] != 'rig' or k.get('e') == 'step' or f <= k['f']: return p0
        t = max(0.0, min(1.0, (f - k['f']) / max(1, nxt['f'] - k['f'])))
        return lerp_pose(p0, nxt['pose'], EASE.get(k.get('e') or 'smooth', EASE['smooth'])(t))
    def hold_pose(self, f, e='smooth'):
        """key the pose shown at f (to start a new move from there)"""
        p = self.pose_at(f)
        if p is not None: self.rig(f, copy.deepcopy(p), e)
    def afx(self, t, f, dur, **p): self.fx.append({'id': uid('afx'), 'type': t, 'f': int(f), 'dur': int(dur), 'p': p})
    def clear_from(self, f):
        """forget every key from frame f on (a new shot / location starts there)"""
        for t in self.T.values():
            for k in [k for k in t.k if k >= f]: del t.k[k]
        self.anims = [a for a in self.anims if a['f'] < f]
    def json(self):
        an = []
        for a in self.anims:
            a = dict(a)
            if a['mode'] == 'rig': a['pose'] = pose_ids(self.cname, a['pose'])
            an.append(a)
        return {'id': uid('act'), 'name': self.name, 'char': self.char, 'from': self.frm, 'to': self.to,
                'keys': {k: t.json() for k, t in self.T.items()}, 'anims': an, 'fx': self.fx}

def pose_ids(cname, p):
    P = PARTS[cname]
    o = {'a': {P[k]: round(v, 3) for k, v in p.get('a', {}).items() if k in P}, 'ox': p.get('ox', 0), 'oy': p.get('oy', 0)}
    if p.get('s'): o['s'] = {P[k]: ALTS[cname].get((k, v), v) for k, v in p['s'].items()}
    if p.get('h'): o['h'] = {P[k]: True for k in p['h']}
    if p.get('z'): o['z'] = {P[k]: v for k, v in p['z'].items()}
    if p.get('plant') is False: o['plant'] = False
    return o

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

_comp = {}
def qkey(cname, p):
    a = ','.join('%s=%d' % (k, (((jsround(v / 2) * 2) + 180) % 360) - 180) for k, v in sorted(p.get('a', {}).items()))
    return cname + '|' + a + '|%d,%d|' % (jsround(p.get('ox', 0)), jsround(p.get('oy', 0))) + json.dumps(p.get('s'), sort_keys=True) + json.dumps(p.get('h'), sort_keys=True) + json.dumps(p.get('z'), sort_keys=True) + str(p.get('plant', True))
def compose(cname, p):
    """the puppet picture SpriteRush draws for pose p: alpha mask, part-index map, pivot"""
    k = qkey(cname, p)
    if k in _comp: return _comp[k]
    pose = {'a': p.get('a', {}), 'ox': p.get('ox', 0), 'oy': p.get('oy', 0)}
    for kk in ('s', 'h', 'z'):
        if p.get(kk): pose[kk] = p[kk]
    if p.get('plant') is False: pose['plant'] = False
    r = api({'cmd': 'rig.compose', 'args': {'char': cname, 'pose': pose, 'map': True}})
    im = np.array(Image.open(io.BytesIO(base64.b64decode(r['png'].split(',', 1)[1]))).convert('RGBA'))
    mp = np.array(Image.open(io.BytesIO(base64.b64decode(r['map'].split(',', 1)[1]))).convert('RGBA'))
    order = r['mapOrder']
    idx = np.where(mp[:, :, 3] > 0, mp[:, :, 0].astype(int) - 1, -1)
    c = dict(alpha=im[:, :, 3] > 16, idx=idx, order=order, px=r['px'], py=r['py'], w=r['w'], h=r['h'], img=im)
    _comp[k] = c
    return c

def state(act, f):
    fa = freeze(f)
    st = {k: act.T[k].at(fa) for k in ('x', 'y', 'scale', 'sx', 'sy', 'rot', 'opacity')}
    st['flip'] = bool(act.T['flip'].at(fa)); st['flipY'] = bool(act.T['flipY'].at(fa))
    st['fa'] = fa
    k = act.key_at(fa)
    st['key'] = k
    if not k: return st
    if k['mode'] == 'rig':
        st['pose'] = act.pose_at(fa)
    elif k['mode'] == 'sprite':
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
    """(left, top, bool mask) of what is drawn for act at frame f, in world pixels; part = only that puppet part.
    Valid for scale 1 and no rotation (asserted)."""
    st = state(act, f)
    assert abs(st['rot']) < 0.5 and abs(st['scale'] * st['sx'] - 1) < 0.02 and abs(st['scale'] * st['sy'] - 1) < 0.02, (act.name, f, 'mask needs scale 1, no rotation')
    ax, ay = jsround(st['x']), jsround(st['y'])
    if 'pose' in st:
        c = compose(act.cname, st['pose'])
        m = c['alpha'] if part is None else (c['idx'] == c['order'].index(part))
        flip = st['flip']   # puppets are cut looking right
        left = ax + c['px'] - c['w'] if flip else ax - c['px']
        if flip: m = m[:, ::-1]
        return left, ay - c['py'], m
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
    for s in range(-60, 61):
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

# ---------- camera: a follow camera per location (hard cuts between locations) ----------
FOCUS, CUTS = [], []
BARS = 30
HALF = 135 - BARS
VIS = 2 * HALF
def focus(f0, f1, who='SK', zoom=None, zmul=1.0, dx=0.0, dy=0.0, zmin=1.75, zmax=2.6, ahead=6, smooth=7, omega=6.5):
    FOCUS.append(dict(f0=f0, f1=f1, who=who, zoom=zoom, zmul=zmul, dx=dx, dy=dy, zmin=zmin, zmax=zmax, ahead=ahead, smooth=smooth, omega=omega))
def cut(f): CUTS.append(f)

def follow_camera(length, actors, handheld=0.6):
    specs, boxes = [], []
    for f in range(length):
        spec = None
        for s_ in FOCUS:
            if s_['f0'] <= f < s_['f1']: spec = s_
        spec = spec or dict(who='SK', zoom=None, zmul=1.0, dx=0, dy=0, zmin=1.75, zmax=2.6, ahead=6, smooth=7, omega=6.5)
        specs.append(spec)
        fz = freeze(f)
        if isinstance(spec['who'], tuple) or callable(spec['who']):
            p = spec['who'](f) if callable(spec['who']) else spec['who']
            pts = [p]
        else:
            pts = []
            for k in spec['who']:
                a = actors[k]
                if a.T['opacity'].at(fz) > 0.5 and (a.frm is None or fz >= a.frm) and (a.to is None or fz <= a.to):
                    pts.append(a.pos(fz))
        if not pts:
            boxes.append(None); continue
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        boxes.append((min(xs), max(xs), min(ys) - 40, max(ys)))
    last = next(b for b in boxes if b)
    for f in range(length):
        if boxes[f] is None: boxes[f] = last
        last = boxes[f]
    cuts = sorted(set([0] + [c for c in CUTS if 0 < c < length] + [length]))
    seg_of = [0] * length
    for i in range(len(cuts) - 1):
        for f in range(cuts[i], cuts[i + 1]): seg_of[f] = i
    led = []
    for f in range(length):
        spec = specs[f]
        if spec['zoom'] is not None and not callable(spec['zoom']) and isinstance(spec['who'], tuple):
            led.append((spec['who'][0] + spec['dx'], spec['who'][1] + spec['dy'], spec['zoom'])); continue
        win = [boxes[g] for g in range(f, min(length, f + spec['ahead'] + 1)) if seg_of[g] == seg_of[f] and (specs[g] is spec or g == f)]
        x0 = min(b[0] for b in win); x1 = max(b[1] for b in win)
        ytop = min(b[2] for b in win); ybot = max(b[3] for b in win)
        if spec['zoom']:
            z = spec['zoom'](f) if callable(spec['zoom']) else spec['zoom']
        else:
            zf = min(480.0 / (x1 - x0 + 110.0), VIS / (ybot - ytop + 60.0))
            z = max(spec['zmin'], min(spec['zmax'], zf))
        z *= spec['zmul']
        top_need, bot_need = ytop - 10, ybot + 14
        z = min(z, VIS / (bot_need - top_need), 480.0 / (x1 - x0 + 70.0))
        cx = (x0 + x1) / 2 + spec['dx']
        cy = G - 58.0 / z
        if cy - HALF / z > top_need: cy = top_need + HALF / z
        if cy + HALF / z < bot_need: cy = bot_need - HALF / z
        cy += spec['dy']
        led.append((cx, cy, z))
    # smoothing inside each location only
    sm = []
    for f in range(length):
        W = specs[f]['smooth']
        acc = [0.0, 0.0, 0.0]; tw = 0.0
        for i in range(-W, W + 1):
            g = min(length - 1, max(0, f + i))
            if seg_of[g] != seg_of[f]: continue
            wt = W + 1 - abs(i)
            for j in range(3): acc[j] += led[g][j] * wt
            tw += wt
        sm.append(tuple(v / tw for v in acc))
    cam = []
    st = None
    dt = 1.0 / FPS
    for f in range(length):
        tgt = sm[min(length - 1, f + 2)] if seg_of[min(length - 1, f + 2)] == seg_of[f] else sm[f]
        if st is None or f in cuts:
            st = [list(sm[f]), [0.0, 0.0, 0.0]]
        else:
            w0 = specs[f]['omega']
            for i in range(3):
                w = w0 * (0.85 if i == 2 else 1.0)
                x, v = st[0][i], st[1][i]
                fct = 1 + 2 * dt * w; hoo = dt * w * w; hhoo = dt * hoo; det = 1 / (fct + hhoo)
                st[0][i] = (fct * x + dt * v + hhoo * tgt[i]) * det
                st[1][i] = (v + hoo * (tgt[i] - x)) * det
        cam.append([f, st[0][0], st[0][1], st[0][2], 0.0])
    for c in cam:
        f = c[0]
        for (f0, amt, tau, rot) in CAMEV:
            if f >= f0 and seg_of[min(length - 1, f0)] == seg_of[f]:
                k = math.exp(-(f - f0) / tau)
                c[3] *= 1 + amt * k
                c[4] += rot * k
        c[1] += handheld * (0.55 * math.sin(f * 0.071) + 0.35 * math.sin(f * 0.137 + 1.3)) / c[3]
        c[2] += handheld * (0.45 * math.sin(f * 0.059 + 0.7) + 0.3 * math.sin(f * 0.151 + 2.1)) / c[3]
    keys = {'x': [], 'y': [], 'zoom': [], 'rot': []}
    for f, x, y, z, r in cam:
        e = 'step' if (f + 1) in cuts else 'linear'
        keys['x'].append({'f': f, 'v': round(x, 2), 'e': e})
        keys['y'].append({'f': f, 'v': round(y, 2), 'e': e})
        keys['zoom'].append({'f': f, 'v': round(z, 4), 'e': e})
        keys['rot'].append({'f': f, 'v': round(r, 3), 'e': e})
    return keys, cam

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

def save(path, length, name, actors, layers=None):
    keys, cam = follow_camera(length, actors)
    sc['camera'] = {'keys': keys}
    for e in FX:
        if e.pop('_zs', False) and 'size' in e['p']:
            z = cam[min(e['f'], len(cam) - 1)][3]
            k = max(0.3, min(1.0, 1.15 / z))
            e['p']['size'] = max(4, int(round(e['p']['size'] * k)))
    sc['actors'] = [a.json() for a in sorted(ACTORS, key=lambda a: a.z)]
    FX.sort(key=lambda e: e['type'] == 'letterbox')
    sc['fx'] = FX
    sc['audio'] = sorted(AUD, key=lambda a: a['f'])
    sc['len'] = length
    if layers:
        for l in sc['layers']:
            l['from'], l['to'] = 999999, 999999        # a location not used: hidden
            for pre, (f0, f1) in layers.items():
                if l['name'].startswith(pre): l['from'], l['to'] = f0, f1
    base['name'] = name
    json.dump(base, open(path, 'w'), default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    return cam

def miss(att, f, dfn, want=3, mover='dfn', vertical=False):
    """a near miss: slide `mover` so that the strike passes `want` px from the other fighter at f"""
    dirx = att.dirx(f)
    m = dfn if mover == 'dfn' else att
    x, y = m.pos(f)
    m.xy(f, jsround(x), jsround(y))
    away = (dirx if mover == 'dfn' else -dirx)
    for _ in range(80):
        g = gap(att, dfn, f)
        if g == want: break
        x0, y0 = m.pos(f)
        step = away if (g < want) else -away
        if vertical: m.y(f, y0 + (-1 if g < want else 1))
        else: m.x(f, x0 + step)
    return gap(att, dfn, f)
