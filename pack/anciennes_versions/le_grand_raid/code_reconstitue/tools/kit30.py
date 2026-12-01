# Director kit for "Le Grand Raid" (30-minute film). One scene = one SpriteRush project built here, plus a sidecar
# JSON with what SpriteRush does not hold: subtitles (rendered later with libass) and the audio events (mixed later).
# Built on the v5 kit: exact sprite geometry from the project itself, shot-based camera with hard cuts, 3D sets.
import json, math, os, sys, random, base64, io, copy, glob
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/work/fight2')
from geo import Geo, EASE

FILM = '/home/claude/work/film30'
FPS, G = 30, 216
BASE = os.environ.get('BASE30', FILM + '/base30.srush')
geo = Geo(BASE)
base = geo.P
sc = base['scene']
sc['layers'], sc['envs'], sc['fx'], sc['audio'], sc['actors'] = [], [], [], [], []
CH = {c['name']: c for c in base['chars']}
AID = {}
for c in base['chars']:
    for a in c['anims']: AID[a['name']] = a['id']
INFO = json.load(open(FILM + '/base30_info.json'))      # per character: anims meta, heights, voices, colours
rnd = random.Random(30)
_id = [0]
def uid(p):
    _id[0] += 1
    return f'{p}_{SCENE_TAG[0]}{_id[0]:05d}'
SCENE_TAG = ['x']
def jsround(v): return math.floor(v + 0.5)

# ---------------- tracks & actors ----------------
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

ACTORS = {}
class Actor:
    def __init__(self, name, char, x, y=G, face='R', z=0, frm=0, to=None, scale=1.0, anim='idle'):
        self.name, self.cname, self.char, self.z = name, char, CH[char]['id'], z
        self.frm, self.to = frm, to
        self.T = {'x': Track(x), 'y': Track(y), 'scale': Track(scale), 'sx': Track(1), 'sy': Track(1), 'rot': Track(0),
                  'opacity': Track(1), 'flip': Track(False), 'flipY': Track(False)}
        self.anims, self.fx = [], []
        t0 = frm or 0
        self.T['x'].set(t0, x); self.T['y'].set(t0, y)
        self.T['opacity'].set(0, 1, 'step'); self.T['rot'].set(0, 0, 'step'); self.T['flip'].set(0, face == 'L', 'step')
        self.T['sx'].set(0, 1, 'step'); self.T['sy'].set(0, 1, 'step'); self.T['scale'].set(0, scale, 'step')
        ACTORS[name] = self
        if anim: self.pose(t0, anim)
    # names: 'idle' -> '<char> idle'
    def A(self, anim):
        if anim in AID and anim.startswith(self.cname + ' '): return anim
        n = self.cname + ' ' + anim
        if n in AID: return n
        if anim in AID: return anim
        alt = pick(self, anim) if '/' in anim or anim in EMO else None
        if alt and (self.cname + ' ' + alt) in AID: return self.cname + ' ' + alt
        if anim in EMO and (self.cname + ' idle') in AID:
            print(f'  (note: {self.cname} has no "{anim}", idle used)')
            return self.cname + ' idle'
        raise KeyError(f'{self.cname}: no anim "{anim}"')
    def has(self, anim): return (self.cname + ' ' + anim) in AID
    def H(self): return INFO['chars'][self.cname]['height'] * self.T['scale'].at(0)
    # --- position ---
    def x(self, f, v, e='linear'): self.T['x'].set(f, v, e)
    def y(self, f, v, e='linear'): self.T['y'].set(f, v, e)
    def xy(self, f, x, y, e='linear'): self.x(f, x, e); self.y(f, y, e)
    def pos(self, f): return self.T['x'].at(f), self.T['y'].at(f)
    def hold(self, f, e='linear'):
        x, y = self.pos(f); self.xy(f, round(x, 2), round(y, 2), e)
    def move(self, f0, f1, x1=None, y1=None, e='inout'):
        x0, y0 = self.pos(f0)
        self.xy(f0, round(x0, 2), round(y0, 2), e)
        self.xy(f1, x0 if x1 is None else x1, y0 if y1 is None else y1)
    def face(self, f, d): self.T['flip'].set(f, d == 'L', 'step')
    def face_to(self, f, other):
        ox = other.pos(f)[0] if isinstance(other, Actor) else other
        if abs(ox - self.pos(f)[0]) > 1: self.face(f, 'R' if ox > self.pos(f)[0] else 'L')
    def facing(self, f): return 'L' if self.T['flip'].at(f) else 'R'
    def dirx(self, f): return -1 if self.T['flip'].at(f) else 1
    def op(self, f, v): self.T['opacity'].set(f, v, 'step')
    def show(self, f): self.op(f, 1)
    def hide(self, f): self.op(f, 0)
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
        self._put({'f': int(f), 'anim': AID[self.A(anim)], 'mode': 'play', 'frame': int(frame), 'speed': speed, 'loop': loop})
    def still(self, f, anim, idx=0):
        a = geo.anim[self.A(anim)][1]
        idx = idx if idx >= 0 else len(a['frames']) + idx
        self._put({'f': int(f), 'anim': None, 'mode': 'sprite', 'sprite': a['frames'][idx]['sprite'], 'frame': 0, 'speed': 1})
    def hold_frame(self, f, anim, frame):
        a = geo.anim[self.A(anim)][1]
        frame = frame if frame >= 0 else len(a['frames']) + frame
        self._put({'f': int(f), 'anim': AID[self.A(anim)], 'mode': 'hold', 'frame': int(frame), 'speed': 1, 'loop': 'auto'})
    def pose(self, f, anim, idx=None):
        """the right 'standing' choice: a seamless loop plays, anything else is frozen on one frame (no visible loop)"""
        anim = self.A(anim).split(' ', 1)[1]
        m = INFO['chars'][self.cname]['anims'].get(anim) or {}
        if idx is None and m.get('loop') in ('loop', 'pingpong') and m.get('seamless') and m.get('n', 1) > 1:
            self.play(f, anim)
        else:
            self.hold_frame(f, anim, idx if idx is not None else m.get('rest', 0))
    def once(self, f, anim, speed=1, then=None, then_idx=None):
        """play an anim once, then rest on its last frame (or switch to `then`)"""
        self.play(f, anim, speed, 'once')
        if then:
            n = self.anim_len(anim, speed)
            self.pose(f + n, then, then_idx)
            return f + n
        return f + self.anim_len(anim, speed)
    def anim_len(self, anim, speed=1):
        a = geo.anim[self.A(anim)][1]
        fps = a.get('fps') or 12
        return int(math.ceil(sum((fr.get('dur') or 1) for fr in a['frames']) / fps * FPS / speed))
    def key_at(self, f):
        cur = None
        for a in self.anims:
            if a['f'] <= f and (cur is None or a['f'] >= cur['f']): cur = a
        if cur is None and self.anims: cur = self.anims[0]
        return cur
    def afx(self, t, f, dur, **p):
        e = {'id': uid('afx'), 'type': t, 'f': int(f), 'dur': int(dur), 'p': p}
        self.fx.append(e)
        return e
    def clear_from(self, f):
        for t in self.T.values():
            for k in [k for k in t.k if k >= f]: del t.k[k]
        self.anims = [a for a in self.anims if a['f'] < f]
    def json(self):
        return {'id': uid('act'), 'name': self.name, 'char': self.char, 'from': self.frm, 'to': self.to,
                'keys': {k: t.json() for k, t in self.T.items()}, 'anims': [dict(a) for a in self.anims], 'fx': self.fx}

# ---------------- scene fx ----------------
FX, CAMEV, DIRS, HITS, SUBS, MIX, MUSIC = [], [], [], [], [], [], []
MARKS = {}
def mark(name, f=None): MARKS[name] = int(T[0] if f is None else f)
def hud_text(f0, f1, text): SUBS.append({'f0': int(f0), 'f1': int(f1), 'who': '', 'text': text, 'pos': 'hud', 'name': False})
def fx(t, f, dur, x=240, y=135, behind=False, zs=False, **p):
    e = {'id': uid('fx'), 'type': t, 'f': int(f), 'dur': int(dur), 'x': round(x), 'y': round(y), 'behind': behind, 'p': p}
    if zs: e['_zs'] = True
    FX.append(e)
    return e
def hitstop(f, n):
    if n > 0: fx('hitstop', f, n)
def shake(f, dur, intensity=4, axis='xy'): fx('shake', f, dur, intensity=intensity, axis=axis)
def flash(f, dur=4, color='#ffffff', opacity=1.0): fx('flash', f, dur, color=color, opacity=opacity)
def glitch(f, dur=10, intensity=0.6, **kw): fx('glitch', f, dur, intensity=intensity, seed=rnd.randint(0, 9999), **kw)
def static(f, dur=10, **kw): fx('static', f, dur, **kw)
def cam_punch(f, amount, tau=5, rot=0.0): CAMEV.append((f, amount, tau, rot))
def expect_dir(e, dirx, why):
    DIRS.append((e, dirx, why))
    return e

# ---------------- images: layers, 3D sets, HD overlays ----------------
_imgcache = {}
def embed(path):
    """put a PNG in the project (data URL), return its image id"""
    path = os.path.abspath(path)
    if path in _imgcache: return _imgcache[path]
    b = open(path, 'rb').read()
    im = Image.open(io.BytesIO(b))
    iid = 'img_' + str(abs(hash(path)) % 10 ** 10) + '_' + str(len(_imgcache))
    base['images'][iid] = {'src': 'data:image/png;base64,' + base64.b64encode(b).decode(), 'w': im.width, 'h': im.height}
    _imgcache[path] = iid
    return iid
def layer(path, parallax=1.0, front=False, x=0, y=0, scale=1.0, frm=None, to=None, repeatX=False, scrollX=0, opacity=1.0, name=None):
    l = {'id': uid('lay'), 'name': name or os.path.basename(path), 'img': embed(path), 'x': x, 'y': y, 'scale': scale,
         'parallax': parallax, 'repeatX': repeatX, 'repeatY': False, 'scrollX': scrollX, 'scrollY': 0, 'opacity': opacity,
         'from': frm, 'to': to, 'front': front}
    sc['layers'].append(l)
    return l
def env3d(name, sky, ground, objects, skyRow=236, tile=1, fog='#808080', fogNear=500, fogFar=2600, frm=None, to=None, skyStretch=3, shadows=True):
    e = {'id': uid('env'), 'name': name, 'sky': embed(sky) if sky else None, 'skyRow': skyRow, 'skyStretch': skyStretch,
         'ground': embed(ground) if ground else None, 'tile': tile, 'fog': fog, 'fogNear': fogNear, 'fogFar': fogFar,
         'shadows': shadows, 'objects': [{'img': embed(o['file']), 'x': o['x'], 'z': o['z'], 'scale': o.get('scale', 1), 'flip': o.get('flip', False)} for o in objects],
         'from': frm, 'to': to}
    sc['envs'].append(e)
    return e
def overlay(f, dur, path, **p):
    """an HD picture over the video (notification, HUD...). x,y in 0..1 of the screen, w = width fraction"""
    paths = path if isinstance(path, (list, tuple)) else [path]
    p['img'] = ','.join(embed(q) for q in paths)
    e = fx('overlay', f, dur)          # x/y are SCREEN params here (0..1), not fx()'s world position
    e['p'].update(p)
    return e

# ---------------- audio events (mixed outside SpriteRush) ----------------
AUDIO_DIRS = [FILM + '/audio/sfx', FILM + '/audio/voices', FILM + '/audio/voices_dl', '/home/claude/work/sfx4', FILM + '/audio/music']
_aidx = None
def audio_index():
    global _aidx
    if _aidx is None:
        _aidx = {}
        for d in AUDIO_DIRS:
            for p in sorted(glob.glob(d + '/*')):
                if p.lower().endswith(('.wav', '.ogg', '.mp3', '.flac')):
                    _aidx.setdefault(os.path.splitext(os.path.basename(p))[0], p)
    return _aidx
_rr = {}
def sound_file(kind):
    idx = audio_index()
    if kind in idx: return idx[kind]
    names = sorted(n for n in idx if n.rstrip('0123456789_') == kind.rstrip('_'))
    if not names: raise KeyError('no sound ' + kind)
    i = _rr.get(kind, 0); _rr[kind] = i + 1
    return idx[names[i % len(names)]]
def sfx(kind, f, db=0.0, pan=0.0, dur=None, fade_out=0, offset=0.0, loop=False, kindtag='sfx'):
    if f < 0: return None
    e = {'f': int(f), 'file': sound_file(kind), 'db': db, 'pan': pan, 'dur': dur, 'fade_out': fade_out, 'offset': offset, 'loop': loop, 'kind': kindtag}
    MIX.append(e)
    return e
def amb(kind, f0, f1, db=-24.0, fade=30):
    """a looping ambience bed between f0 and f1"""
    return sfx(kind, f0, db, dur=f1 - f0, fade_out=fade, loop=True, kindtag='amb')
def music(name, f0, f1, db=-18.0, fade_in=30, fade_out=45, offset=0.0, keys=None, hold=False):
    """background music cue; keys = [(frame, db), ...] for volume automation (e.g. louder in a fight).
    At save time cues are chained: a cue ends (short crossfade) where the next one starts, and a short silence between two cues
    is filled by the earlier one, unless hold=True (the cue really stops at f1)."""
    MUSIC.append({'f0': int(f0), 'f1': int(f1), 'file': sound_file(name), 'db': db, 'fade_in': fade_in, 'fade_out': fade_out, 'offset': offset,
                  'keys': keys or [], 'hold': hold})
def chain_music(maxgap=1800, xfade=12):
    MUSIC.sort(key=lambda e: e['f0'])
    for a, b in zip(MUSIC, MUSIC[1:]):
        if b['f0'] < a['f1'] or (not a.get('hold') and b['f0'] - a['f1'] < maxgap):
            a['f1'] = b['f0'] + xfade; a['fade_out'] = min(a['fade_out'], 2 * xfade)

# ---------------- evaluation: what SpriteRush will draw ----------------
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

def bbox(act, f):
    """(left, top, right, bottom) of the drawn sprite in world px (scale/stretch included, rotation ignored)"""
    st = state(act, f)
    sid = st.get('sprite')
    if sid is None: return None
    s = geo.spr[sid]
    kx, ky = st['scale'] * st['sx'], st['scale'] * st['sy']
    dx = dy = 0
    if 'anim' in st:
        fr = geo.anim[st['anim']][1]['frames'][st['idx']]
        dx, dy = fr.get('dx', 0), fr.get('dy', 0)
    ch = geo.char_of_sprite[sid]
    mir = st['flip'] != bool(ch.get('facesLeft'))      # SpriteRush: drawn mirrored = flip XOR facesLeft
    ax, ay = st['x'], st['y']
    top = ay + ky * (-s['py'] + dy)
    left = ax + kx * (s['px'] - dx - s['w']) if mir else ax + kx * (-s['px'] + dx)
    return left, top, left + s['w'] * kx, top + s['h'] * ky

def mask(act, f, part=None):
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
    """(left, top, bool mask) of what is drawn for act at f, in world px (any scale/stretch; rotation must be ~0)"""
    st = state(act, f)
    assert abs(st['rot']) < 0.5, (act.name, f, 'mask needs no rotation')
    ax, ay = st['x'], st['y']
    sid = st.get('sprite')
    if sid is None: return None
    s = geo.spr[sid]
    m = geo.mask(sid)
    kx, ky = st['scale'] * st['sx'], st['scale'] * st['sy']
    dx = dy = 0
    if 'anim' in st:
        fr = geo.anim[st['anim']][1]['frames'][st['idx']]
        dx, dy = fr.get('dx', 0), fr.get('dy', 0)
    top = ay + ky * (-s['py'] + dy)
    if st['flip'] != bool(geo.char_of_sprite[sid].get('facesLeft')):
        left = ax + kx * (s['px'] - dx - s['w']); m = m[:, ::-1]
    else:
        left = ax + kx * (-s['px'] + dx)
    if abs(kx - 1) > 0.01 or abs(ky - 1) > 0.01:
        W, H = max(1, int(round(s['w'] * kx))), max(1, int(round(s['h'] * ky)))
        ci = np.minimum(s['w'] - 1, ((np.arange(W) + 0.5) / kx).astype(int))
        ri = np.minimum(s['h'] - 1, ((np.arange(H) + 0.5) / ky).astype(int))
        m = m[ri][:, ci]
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
def touch(att, f, part, dfn, ov=2, mover='att', vertical=False, label='', body_ok=24):
    """slide `mover` so that the attacker's band of rows `part` bites `ov` px into the defender at f; returns the contact point"""
    dirx = att.dirx(f)
    xa, ya = att.pos(f); xd, yd = dfn.pos(f)
    att.xy(f, jsround(xa), jsround(ya)); dfn.xy(f, jsround(xd), jsround(yd))
    pm = mask(att, f, part); dm = mask(dfn, f)
    if pm is None or dm is None or not pm[2].any(): raise ValueError('nothing to touch: ' + label)
    step = (0, 1) if vertical else (dirx, 0)
    if vertical == 'up': step = (0, -1)
    if vertical == 'diag': step = (dirx, 1)
    found = None
    for s in range(-220, 221):
        n, pt = overlap(shifted(pm, step[0] * s, step[1] * s), dm)
        if n > 0: found = s; break
    if found is None: raise ValueError('the strike can not reach: ' + label)
    s = found + ov - 1
    while True:
        n, pt = overlap(shifted(pm, step[0] * s, step[1] * s), dm)
        if n >= ov or s > found + 6: break
        s += 1
    if mover == 'att': att.xy(f, jsround(xa) + step[0] * s, jsround(ya) + step[1] * s)
    else: dfn.xy(f, jsround(xd) - step[0] * s, jsround(yd) - step[1] * s)
    am, dm2 = mask(att, f), mask(dfn, f)
    n, pt = overlap(mask(att, f, part), dm2)
    assert n > 0, label
    nb, _ = overlap(am, dm2)
    HITS.append(dict(f=f, a=att.name, d=dfn.name, label=label, pt=pt, dirx=dirx, n=n, body=nb - n))
    if nb - n > body_ok: raise ValueError('bodies overlap (%d px) at %s' % (nb - n, label))
    if not vertical and (dfn.pos(f)[0] - att.pos(f)[0]) * dirx <= 0: raise ValueError('attacker does not face the defender: ' + label)
    return pt
def gap(a, b, f):
    ma, mb = mask(a, f), mask(b, f)
    n, _ = overlap(ma, mb)
    if n: return -n
    for d in range(1, 120):
        if overlap(shifted(ma, d), mb)[0] or overlap(shifted(ma, -d), mb)[0]: return d
    return 999

# ---------------- hits & motion helpers ----------------
def dust(f, x, dirx=0, size=10, count=4, dur=16, y=G, color='#cdc6b8'):
    d = '0' if dirx == 0 else ('1' if dirx > 0 else '-1')
    e = fx('dust', f, dur, x, y, zs=True, size=min(size, 12), dir=d, color=color, count=min(count, 5))
    if dirx: expect_dir(e, dirx, 'poussière')
    return e
def afterimages(act, f, dur, color='#8fd8ff', count=3, gap=1, opacity=0.45):
    act.afx('afterimage', f, dur, count=count, gap=gap, mode='color', color=color, opacity=opacity)
def hit_fx(f, pt, power='m', att=None, target=None, hs=None, sound=None, db=0.0, palette='feu', ring=0):
    size = {'l': 18, 'm': 28, 'h': 40, 'x': 58}[power]
    dirx = att.dirx(f) if att else 1
    x, y = pt
    fx('impact', f, 8, x, y, behind=True, zs=True, size=size, palette='blanc', rays=12)
    expect_dir(fx('splash', f, 11, x, y, zs=True, size=int(size * 0.95), palette=palette, dir=0 if dirx > 0 else 180, spread=100, count={'l': 6, 'm': 9, 'h': 13, 'x': 18}[power]), dirx, 'éclats')
    fx('sparks', f + 1, 12, x, y, zs=True, size=int(size * 0.75), count=8 + size // 5, color='#fff6c8', gravity=0.35)
    if ring: fx('shockwave', f, 12, x, y, behind=True, zs=True, size=ring, flat=0.45, color='#fff2d8', thickness=3)
    hitstop(f, {'l': 2, 'm': 4, 'h': 6, 'x': 10}[power] if hs is None else hs)
    fx('shake', f, {'l': 5, 'm': 8, 'h': 12, 'x': 18}[power], intensity={'l': 2, 'm': 3, 'h': 5, 'x': 8}[power])
    if target: target.afx('tint', f + 1, 2, color='#ffffff', amount=0.35)
    if sound != '': sfx(sound or {'l': 'punch_l', 'm': 'punch_m', 'h': 'punch_h', 'x': 'smash'}[power], f, db)
    cam_punch(f, {'l': 0.05, 'm': 0.09, 'h': 0.15, 'x': 0.26}[power], 6)
def big_hit(f, pt, att, dfn, power='h', sound=None, ring=True, frames=None, mode=None, hs=None, roll=None, db=0.0, palette='feu'):
    dirx = att.dirx(f)
    x, y = pt
    size = {'m': 30, 'h': 44, 'x': 62}[power]
    fx('impact', f, 9, x, y, behind=True, zs=True, size=size, palette='blanc', rays=14)
    expect_dir(fx('splash', f, 12, x, y, zs=True, size=int(size * 0.9), palette=palette, dir=0 if dirx > 0 else 180, spread=90, count={'m': 10, 'h': 15, 'x': 20}[power]), dirx, 'éclats du coup de ' + att.name)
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
        sfx({'m': 'punch_m', 'h': 'punch_h', 'x': 'smash'}[power], f, db)
        if power != 'm': sfx('boom_low', f, db - 5)
        if power == 'x': sfx('boom', f, db - 2)
    elif sound: sfx(sound, f, db)
    cam_punch(f + nf, {'m': 0.12, 'h': 0.22, 'x': 0.34}[power], 6, (roll if roll is not None else {'m': 1.5, 'h': 3.0, 'x': 5.0}[power]) * -dirx)
def knock_slide(act, f0, dx, dur, color='#cdc6b8', every=3):
    x0, y0 = act.pos(f0)
    act.xy(f0, round(x0), y0, 'out'); act.xy(f0 + dur, round(x0 + dx), y0)
    d = 1 if dx > 0 else -1
    for f in range(f0, f0 + dur - 2, every): dust(f, act.pos(f)[0] - d * 5, dirx=d, size=9, count=3, dur=16, color=color)
    sfx('skid', f0, -4)
def knock_fly(act, f0, dx, h, dur, spin=0, color='#cdc6b8', land=True, ground=G):
    x0, y0 = act.pos(f0)
    act.xy(f0, round(x0), y0, 'linear'); act.y(f0, y0, 'out')
    act.y(f0 + dur // 2, y0 - h, 'in'); act.y(f0 + dur, ground)
    act.x(f0 + dur, round(x0 + dx))
    if spin:
        act.rot(f0, 0, 'linear'); act.rot(f0 + dur - 1, spin, 'step'); act.rot(f0 + dur, 0, 'step')
    afterimages(act, f0, dur, color='#ffffff', count=3, gap=2, opacity=0.35)
    if land:
        dust(f0 + dur, x0 + dx, dirx=0, size=12, count=5, dur=20, color=color)
        sfx('land', f0 + dur, -2); fx('shake', f0 + dur, 8, intensity=4)
def strike(act, fc, anim, idx, speed=1.0, hold=0, wind=None):
    """play `anim` so that frame idx shows at fc (contact); optional anticipation hold"""
    _, a = geo.anim[act.A(anim)]
    fps = a.get('fps') or 12
    lead = sum((a['frames'][i].get('dur') or 1) for i in range(idx)) / fps * FPS / speed
    f0 = fc - max(1, int(round(lead)))
    if wind is not None:
        wi, wn = wind
        act.hold_frame(f0 - wn, anim, wi)
    act.play(f0, anim, speed, 'once')
    act.hold_frame(fc, anim, idx)
    return f0
def contact_idx(act, anim):
    m = INFO['chars'][act.cname]['anims'].get(anim) or {}
    return m.get('contact') if m.get('contact') is not None else max(0, m.get('n', 1) // 2)

# ---------------- camera: shots with hard cuts ----------------
SHOTS = []
BARS = [0]          # letterbox height (art px) for framing maths
def shot(f0, f1, who=None, zoom=None, zmin=1.8, zmax=3.0, dx=0.0, dy=0.0, yaw=0.0, height=None, dist=320, roll=0.0,
         ease='smooth', smooth=5, omega=8.0, ahead=4, blend=False, ground=58.0, center=None):
    """one camera set-up from f0 to f1. who = list of actor names to keep in frame (auto zoom between zmin/zmax),
    or center=(cx, cy) fixed (values or (start, end) pairs or callables of f) with zoom given.
    yaw/height/dist only matter in a 3D set."""
    if f1 <= f0: return
    SHOTS.append(dict(f0=int(f0), f1=int(f1), who=who, zoom=zoom, zmin=zmin, zmax=zmax, dx=dx, dy=dy, yaw=yaw, height=height,
                      dist=dist, roll=roll, ease=ease, smooth=smooth, omega=omega, ahead=ahead, blend=blend, ground=ground, center=center))
def _ev(v, t, f):
    if callable(v): return v(f)
    if isinstance(v, (tuple, list)): return v[0] + (v[1] - v[0]) * t
    return v

SETS2D = []         # (from frame, width, height) of each 2D set: the camera never shows past its edges
def clamp_2d(c):
    act = [e for e in SETS2D if e[0] <= c[0]]
    if not act: return
    _, W, H = max(act, key=lambda e: e[0])
    hw, hh = 240.0 / c[3], 135.0 / c[3]
    if W > 2 * hw: c[1] = min(max(c[1], hw), W - hw)
    if H > 2 * hh: c[2] = min(max(c[2], hh), H - hh)
def build_camera(length, handheld=0.35):
    ss = sorted(SHOTS, key=lambda s: s['f0'])
    # the last shot of a dialogue may end before the scene: extend; check coverage
    assert ss and ss[0]['f0'] == 0, 'camera must start at 0'
    for a, b in zip(ss, ss[1:]):
        assert a['f1'] == b['f0'], ('camera gap/overlap', a['f0'], a['f1'], b['f0'])
    assert ss[-1]['f1'] == length, ('camera must end at the scene end', ss[-1]['f1'], length)
    VIS = 270 - 2 * BARS[0]
    cam = []
    for si, sh in enumerate(ss):
        n = sh['f1'] - sh['f0']
        tgt = []
        for f in range(sh['f0'], sh['f1']):
            t = EASE[sh['ease']]((f - sh['f0']) / max(1, n - 1))
            if sh['center'] is not None:
                cx, cy = _ev(sh['center'][0], t, f), _ev(sh['center'][1], t, f)
                z = _ev(sh['zoom'], t, f)
                tgt.append((cx + _ev(sh['dx'], t, f), cy + _ev(sh['dy'], t, f), z)); continue
            pts, boxes = [], []
            for g in range(f, min(sh['f1'], f + sh['ahead'] + 1)):
                gz = freeze(g)
                for k in sh['who']:
                    a = ACTORS[k]
                    if a.T['opacity'].at(gz) > 0.5 and (a.frm is None or gz >= a.frm) and (a.to is None or gz <= a.to):
                        b = bbox(a, g)
                        if b: boxes.append(b)
            if not boxes: boxes = [(tgt[-1][0] - 20, G - 40, tgt[-1][0] + 20, G)] if tgt else [(220, G - 40, 260, G)]
            x0 = min(b[0] for b in boxes); x1 = max(b[2] for b in boxes)
            ytop = min(b[1] for b in boxes); ybot = max(b[3] for b in boxes)
            if sh['zoom'] is not None: z = _ev(sh['zoom'], t, f)
            else: z = max(sh['zmin'], min(sh['zmax'], min(480.0 / (x1 - x0 + 70.0), VIS / (ybot - ytop + 40.0))))
            cx = (x0 + x1) / 2 + _ev(sh['dx'], t, f)
            hv = VIS / z
            # keep the heads with ~12% headroom, feet low in frame
            cy = min(G + 4 - hv * 0.40, ytop - hv * 0.14 + hv / 2) + _ev(sh['dy'], t, f)
            tgt.append((cx, cy, z))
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
            goal = sm[min(n - 1, i + 2)] if sh['center'] is None else sm[i]
            if st is None or (sh['center'] is not None and not sh['blend']): st = [list(sm[i]), [0.0, 0.0, 0.0]]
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
        clamp_2d(c)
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

# ---------------- dialogue ----------------
T = [0]           # the cursor (frame) of the dialogue
LISTEN_TURN = [True]   # the listener turns to the speaker
def now(): return T[0]
def wait(n): T[0] += int(n)
def line_dur(text, extra=0):
    n = len(text)
    return int(round(min(6.5, max(2.1, 0.75 + 0.058 * n)) * FPS)) + int(extra)
VOICE_I = {}
ALIAS = {}
def remap(text, mapping):
    import re
    for a, b in mapping.items():
        text = re.sub(r'(?m)^(\s*)' + a + r':', r'\1' + b + ':', text)
        text = re.sub(r'(to|react)=' + a + r'\b', r'\1=' + b, text)
    return text
def blip(who, f, db=0.0):
    who = ALIAS.get(who, who)
    vs = INFO['chars'][who].get('voices') if who in INFO['chars'] else INFO['npc'].get(who, {}).get('voices')
    if not vs: return
    i = VOICE_I.get(who, 0); VOICE_I[who] = i + 1
    sfx(vs[i % len(vs)], f, db + INFO.get('voice_db', {}).get(who, 0.0), kindtag='voice')
def sub(who, text, f0, f1, pos='bottom', name=True):
    who = ALIAS.get(who, who)
    SUBS.append({'f0': int(f0), 'f1': int(f1), 'who': who, 'text': text, 'pos': pos, 'name': name})

def frame_for(names, kind='two', f=None, lead=0.0):
    """(cx, cy, zoom) to frame actors: 'close' (one character big), 'xcu' (face), 'two', 'group', 'wide'"""
    f = T[0] if f is None else f
    acts = [ACTORS[n] for n in names]
    boxes = [b for b in (bbox(a, f) for a in acts) if b]
    if not boxes: boxes = [(220, G - 40, 260, G)]
    x0 = min(b[0] for b in boxes); x1 = max(b[2] for b in boxes)
    ytop = min(b[1] for b in boxes); ybot = max(b[3] for b in boxes)
    h = max(20.0, ybot - ytop)
    VIS = 270 - 2 * BARS[0]
    if kind == 'xcu':
        z = max(3.0, min(5.6, VIS * 0.92 / max(14.0, h * 0.78)))
        cy = ytop + h * 0.36
    elif kind == 'close':
        z = max(2.2, min(5.2, VIS * 0.58 / h))
        cy = ytop - VIS / z * 0.14 + VIS / z / 2
    else:
        frac = {'two': 0.60, 'group': 0.48, 'wide': 0.32}[kind]
        z = min(VIS * frac / h, 480 * 0.86 / (x1 - x0 + 40))
        z = max({'two': 1.7, 'group': 1.25, 'wide': 1.0}[kind], min({'two': 4.0, 'group': 3.0, 'wide': 1.6}[kind], z))
        cy = ytop - VIS / z * 0.16 + VIS / z / 2
    cy = min(cy, G + 6 - VIS / z * 0.38) if kind != 'xcu' else cy
    cx = (x0 + x1) / 2 + lead * 480 / z
    return cx, cy, z

def say(who, text, pose=None, shot_kind=None, with_=None, dur=None, extra=0, gap=11, pos='bottom', look=True,
        push=0.0, react=None, react_pose=None, shake_it=False, blip_db=0.0, cam=True, pose_idx=None, then=None, voice=True):
    """one subtitle line: the speaker's pose, a camera shot, the voice blip, the subtitle. Returns (f0, f1)."""
    f0 = T[0]
    d = dur or line_dur(text, extra)
    f1 = f0 + d
    sp = ACTORS.get(who)
    if sp is not None:
        if look and with_:
            other = ACTORS[with_[0]] if isinstance(with_, (list, tuple)) else ACTORS[with_]
            sp.face_to(f0, other)
            if LISTEN_TURN[0] and other.cname in INFO['chars'] and not getattr(other, 'no_turn', False):
                other.face_to(f0, sp)
        if pose:
            m = INFO['chars'][sp.cname]['anims'].get(pose) or {}
            if pose_idx is not None and pose_idx < m.get('n', 1): sp.hold_frame(f0, pose, pose_idx)
            elif m.get('loop') == 'once': sp.once(f0, pose)
            else: sp.pose(f0, pose)
        if then: sp.pose(f1, then)
    if voice: blip(who, f0, blip_db)
    sub(who if who in INFO['chars'] or who in INFO['npc'] else who, text, f0, f1, pos)
    if cam and sp is not None:
        kind = shot_kind
        caps = sum(c.isupper() for c in text) > 0.6 * sum(c.isalpha() for c in text) and len(text) > 6
        if kind is None:
            kind = 'xcu' if caps else ('two' if with_ and rnd.random() < 0.35 else 'close')
        names = [who] + ([with_] if isinstance(with_, str) else list(with_ or [])) if kind in ('two', 'group') else [who]
        lead = 0.0
        if kind == 'close' and with_:
            other = ACTORS[with_ if isinstance(with_, str) else with_[0]]
            lead = 0.06 if other.pos(f0)[0] > sp.pos(f0)[0] else -0.06
        cx, cy, z = frame_for(names, kind, f0, lead)
        cut = react[2] if react and len(react) > 2 else None
        fend = f1 if not react else f0 + (cut or int(d * 0.62))
        shot(f0, fend, center=(cx, cy), zoom=(z, z * (1 + push)) if push else z)
        if react:
            rn, rk = react[0], react[1]
            if react_pose: ACTORS[rn].pose(fend, react_pose)
            rx, ry, rz = frame_for([rn], rk, fend)
            shot(fend, f1, center=(rx, ry), zoom=rz)
    if shake_it or (cam and sp is not None and shot_kind is None and sum(c.isupper() for c in text) > 0.6 * max(1, sum(c.isalpha() for c in text)) and len(text) > 6):
        fx('shake', f0, 10, intensity=3)
    T[0] = f1 + gap
    return f0, f1

def hold_shot(n, names=None, kind='group', center=None, zoom=None, **kw):
    """a camera shot over the next n frames without dialogue (reaction, beat, action)"""
    f0 = T[0]
    if center is not None: shot(f0, f0 + n, center=center, zoom=zoom, **kw)
    elif kind == 'follow': shot(f0, f0 + n, who=names, **kw)
    else:
        cx, cy, z = frame_for(names, kind, f0)
        shot(f0, f0 + n, center=(cx, cy), zoom=z if zoom is None else zoom, **kw)
    T[0] = f0 + n
    return f0, f0 + n

def fill_camera_gaps(length):
    """gaps (pauses after lines): the previous shot continues; overlaps: the later shot cuts in (it wins)"""
    order = {id(s): i for i, s in enumerate(SHOTS)}
    ss = sorted(SHOTS, key=lambda s: (s['f0'], order[id(s)]))
    keep = []
    for s in ss:
        while keep and keep[-1]['f0'] >= s['f0']: keep.pop()      # same start: the later one replaces it
        if keep and keep[-1]['f1'] > s['f0']: keep[-1]['f1'] = s['f0']
        keep.append(s)
    for a, b in zip(keep, keep[1:]):
        if a['f1'] < b['f0']: a['f1'] = b['f0']
    if keep and keep[-1]['f1'] < length: keep[-1]['f1'] = length
    keep = [s for s in keep if s['f0'] < length]
    if keep and keep[-1]['f1'] > length: keep[-1]['f1'] = length
    if keep and keep[0]['f0'] > 0: keep[0]['f0'] = 0
    SHOTS[:] = keep

# ---------------- checks ----------------
def check_dirs():
    bad = []
    for e, dirx, why in DIRS:
        p = e['p']
        if e['type'] == 'splash': ok = (p['dir'] == 0) == (dirx > 0)
        elif e['type'] == 'slash': ok = bool(p.get('flip')) == (dirx < 0)
        elif e['type'] in ('dust', 'speedlines'): ok = p['dir'] == ('1' if dirx > 0 else '-1')
        else: ok = True
        if not ok: bad.append((e['f'], e['type'], why))
    return bad
def check_facing(a, b, f0, f1, exempt=()):
    bad = []
    for f in range(f0, f1):
        if any(x0 <= f < x1 for x0, x1 in exempt): continue
        fa = freeze(f)
        if a.T['opacity'].at(fa) < 0.5 or b.T['opacity'].at(fa) < 0.5: continue
        xa, xb = a.pos(fa)[0], b.pos(fa)[0]
        if abs(xa - xb) < 2: continue
        if (xb - xa) * a.dirx(fa) < 0 or (xa - xb) * b.dirx(fa) < 0: bad.append(f)
    return bad
def check_loops(length, max_s=4.0):
    """no non-seamless loop may play longer than max_s (it would show its seam over and over)"""
    bad = []
    for a in ACTORS.values():
        ks = sorted(a.anims, key=lambda k: k['f'])
        for i, k in enumerate(ks):
            if k['mode'] != 'play': continue
            c, an = geo.anim_by_id[k['anim']]
            lp = k['loop'] if k.get('loop') and k['loop'] != 'auto' else an.get('loop')
            if lp not in ('loop', 'pingpong'): continue
            nm = an['name'].split(' ', 1)[1]
            m = INFO['chars'][a.cname]['anims'].get(nm, {})
            end = ks[i + 1]['f'] if i + 1 < len(ks) else (a.to if a.to is not None else length)
            if not m.get('seamless') and (end - k['f']) > max_s * FPS and nm not in INFO.get('loop_ok', []):
                bad.append((a.name, an['name'], k['f'], end))
    return bad

# ---------------- save ----------------
def save(name, length, title=None, letterbox=0, bg='#000000'):
    SCENE_TAG[0] = name
    fill_camera_gaps(length)
    keys, cam = build_camera(length)
    sc['camera'] = {'keys': keys}
    for e in FX:
        if e.pop('_zs', False) and 'size' in e['p']:
            z = cam[min(e['f'], len(cam) - 1)][3]
            k = max(0.35, min(1.0, 1.2 / z))
            e['p']['size'] = max(4, int(round(e['p']['size'] * k)))
    if letterbox: fx('letterbox', 0, length, size=letterbox)
    sc['actors'] = [a.json() for a in sorted(ACTORS.values(), key=lambda a: a.z)]
    order = {'letterbox': 2, 'overlay': 3}
    FX.sort(key=lambda e: order.get(e['type'], 0))
    sc['fx'] = FX
    sc['audio'] = []
    chain_music()
    sc['len'] = length
    sc['bg'] = bg
    base['name'] = title or name
    out = f'{FILM}/scenes/{name}'
    os.makedirs(f'{FILM}/scenes', exist_ok=True)
    json.dump(base, open(out + '.srush', 'w'), default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    json.dump({'name': name, 'len': length, 'subs': SUBS, 'mix': MIX, 'music': MUSIC, 'hits': HITS, 'marks': MARKS}, open(out + '.json', 'w'),
              default=lambda o: o.item() if hasattr(o, 'item') else str(o), ensure_ascii=False, indent=0)
    bad = check_dirs(); loops = check_loops(length)
    print(f'{name}: {length} f ({length / FPS:.1f} s), {len(SUBS)} lines, {len(MIX)} sounds, dirs bad {bad[:5]}, long loops {loops[:6]}')
    return cam

# ---------------- a tiny dialogue language ----------------
def pick(act, spec):
    """'angry/point/idle' -> the first anim this character has"""
    if spec is None: return None
    for n in str(spec).split('/'):
        n = n.strip()
        if n and act.has(n): return n
    return None

def script(text, default_to=None, group=None):
    """Lines:  Name: text {pose=angry/point; shot=close|two|group|xcu|wide; to=Other; react=Other,close,pose; extra=20;
                           pos=top; push=0.06; gap=12; then=idle; who=A,B (for 'Tous'); cam=0}
       Commands:  = beat N [kind] [A,B,...]   = pose Name anim   = face Name L|R|Other   = sfx name [db]   = wait N"""
    out = []
    for raw in text.strip().splitlines():
        ln = raw.strip()
        if not ln or ln.startswith('#'): continue
        if ln.startswith('='):
            w = ln[1:].split()
            c = w[0]
            if c == 'beat':
                n = int(w[1]); kind = w[2] if len(w) > 2 else 'group'
                names = w[3].split(',') if len(w) > 3 else (group or list(ACTORS))
                hold_shot(n, names, kind)
            elif c == 'pose':
                a = ACTORS[w[1]]; an = pick(a, w[2]) or 'idle'
                m = INFO['chars'][a.cname]['anims'].get(an) or {}
                if m.get('loop') == 'once': a.once(T[0], an)
                else: a.pose(T[0], an)
            elif c == 'face':
                a = ACTORS[w[1]]
                if w[2] in ('L', 'R'): a.face(T[0], w[2])
                else: a.face_to(T[0], ACTORS[w[2]])
            elif c == 'sfx': sfx(w[1], T[0], float(w[2]) if len(w) > 2 else 0.0)
            elif c == 'wait': wait(int(w[1]))
            continue
        opts = {}
        if ln.endswith('}') and '{' in ln:
            ln, o = ln[:ln.rindex('{')].rstrip(), ln[ln.rindex('{') + 1:-1]
            for kv in o.split(';'):
                if '=' in kv:
                    k, v = kv.split('=', 1); opts[k.strip()] = v.strip()
        who, txt = ln.split(':', 1)
        who, txt = who.strip(), txt.strip()
        to = opts.get('to', default_to)
        if to == who: to = None
        if who == 'Tous':
            names = opts.get('who', ','.join(group or [])).split(',')
            f0 = T[0]
            for k, nm in enumerate(names):
                if nm: blip(nm, f0 + k * 2, -3)
            for nm in names:
                if nm in ACTORS:
                    p = pick(ACTORS[nm], opts.get('pose', 'surprised/shocked/angry'))
                    if p: ACTORS[nm].pose(f0, p)
            d = line_dur(txt, int(opts.get('extra', 0)))
            sub('Tous', txt, f0, f0 + d, opts.get('pos', 'bottom'))
            cx, cy, z = frame_for([n for n in names if n in ACTORS], opts.get('shot', 'group'), f0)
            shot(f0, f0 + d, center=(cx, cy), zoom=z)
            fx('shake', f0, 12, intensity=3)
            T[0] = f0 + d + int(opts.get('gap', 8))
            out.append((f0, f0 + d)); continue
        act = ACTORS.get(who)
        pidx = {}
        if 'pose' in opts and '@' in opts['pose']:      # pose=close_eyes@1/idle : hold frame 1 of close_eyes
            parts = []
            for nm in opts['pose'].split('/'):
                if '@' in nm: nm, i = nm.split('@', 1); pidx[nm.strip()] = int(i)
                parts.append(nm)
            opts['pose'] = '/'.join(parts)
        pose = pick(act, opts['pose']) if act is not None and 'pose' in opts else None
        react = None
        if 'react' in opts:
            r = opts['react'].split(',')
            react = (r[0], r[1] if len(r) > 1 else 'close', None)
            rp = pick(ACTORS[r[0]], r[2]) if len(r) > 2 else None
        else: rp = None
        fr = say(who, txt, pose=pose, shot_kind=opts.get('shot'), with_=to, extra=int(opts.get('extra', 0)),
                 gap=int(opts.get('gap', 8)), pos=opts.get('pos', 'bottom'), push=float(opts.get('push', 0)),
                 react=react, react_pose=rp, then=pick(act, opts['then']) if act is not None and 'then' in opts else None,
                 cam=opts.get('cam', '1') != '0', dur=int(opts['dur']) if 'dur' in opts else None, pose_idx=pidx.get(pose))
        out.append(fr)
    return out

# ---------------- energy ----------------
def beam(f, dur, x, y, length, angle=0.0, width=10, palette='electrique', grow=3, muzzle=True, sound='laser_large', db=-6.0):
    e = fx('beam', f, dur, x, y, length=int(length), angle=angle, width=width, palette=palette, grow=grow, muzzle=muzzle)
    if sound:
        try: sfx(sound, f, db)
        except KeyError: pass
    return e
def orb(f, dur, x, y, size=10, palette='violet', spikes=6, grow=0):
    return fx('orb', f, dur, x, y, size=size, palette=palette, spikes=spikes, grow=grow)
def projectile(f0, f1, p0, p1, size=8, palette='violet', trail=True, arc=0.0):
    """an energy ball flying from p0 to p1 between f0 and f1 (one orb per frame, with a fading trail)"""
    n = max(1, f1 - f0)
    for i in range(n + 1):
        t = i / n
        x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t - arc * 4 * t * (1 - t)
        orb(f0 + i, 1, x, y, size=size, palette=palette, spikes=4)
        if trail and i > 0:
            fx('sparks', f0 + i, 6, x, y, size=max(4, size), count=3, color=FXPAL.get(palette, '#ffffff'), gravity=0.0)
FXPAL = {'violet': '#f3b8ff', 'feu': '#ffe14d', 'electrique': '#a6f4ff', 'rouge': '#ff9aa8', 'vert': '#c8ffb0', 'glace': '#d8fbff', 'blanc': '#ffffff', 'ombre': '#9a86d6'}
