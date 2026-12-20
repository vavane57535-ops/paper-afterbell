"""Director: tick-based simulation with coroutines. Produces one display list per frame + audio events."""
import math, pickle
from collections import deque
import numpy as np
from .gfx import W, H, ease as _ease
from .sprites import sheet

FPS = 30


def ease(t, kind='io'):
    return _ease(t, kind)


_WARNED = set()


def _guard_loop(actor, name, a, loop):
    """garde-fou « boucles » : une animation du catalogue ne se joue en boucle que si boucle == 'propre',
    et jamais une attaque / un dégât / un KO / une mort."""
    if loop != 'loop' or a.get('desc') == 'ids bruts': return
    bad = a.get('categorie') in ('attaque', 'degat', 'ko', 'mort') or a.get('boucle') not in ('propre', 'loop')
    k = (actor.char, str(name))
    if bad and k not in _WARNED:
        _WARNED.add(k)
        print(f"  [garde-fou boucle] {actor.char}.{name} jouée en boucle (boucle={a.get('boucle')}, categorie={a.get('categorie')})")



def _guard_still(actor, gk):
    """garde-fou « image fixe » : une image listée « a_eviter » dans le catalogue (tête en bas, perso invisible…)
    ne doit jamais rester affichée seule"""
    why = actor.sh.cat.avoid.get(gk)
    k = (actor.char, gk, 'still')
    if why is not None and k not in _WARNED:
        _WARNED.add(k)
        print(f"  [garde-fou image fixe] {actor.char}: {gk} est « à éviter » en image fixe ({why})")


class Task:
    __slots__ = ('gen', 'wait', 'cat', 'alive')

    def __init__(self, gen, cat):
        self.gen, self.wait, self.cat, self.alive = gen, 0, cat, True


class Actor:
    def __init__(self, D, name, sheet_name, x=0.0, y=0.0, face=1, mid=16.0):
        self.D = D; self.name = name; self.char = sheet_name; self.sh = sheet(sheet_name)
        self.x, self.y, self.face = float(x), float(y), face
        self.px, self.py = self.x, self.y
        self.rot = 0.0; self.sx = 1.0; self.sy = 1.0; self.alpha = 1.0; self.white = 0.0
        self.mul = None; self.sil = None; self.add = None; self.skin = None; self.outline = 0.0
        self.visible = True; self.z = 0; self.shadow = True; self.mid = mid
        self.d = 0.0                 # PROFONDEUR (unités monde, + = plus loin de la caméra, - = plus près) : ligne de sol,
                                     # échelle, flou et ordre d'affichage propres au perso (render.depth_cam)
        self.frames = None; self.t = 0.0; self.fps = 10.0; self.loop = 'loop'; self.rate = 1.0
        self.air = False; self.faces = None; self.anim = None
        self.gk = None
        self.jit = 0.0; self.jit_d = 0.7
        self.trail_n = 0; self.trail_alpha = 0.5; self.trail_sil = None; self.trail_step = 2
        self.hist = deque(maxlen=40)
        self.noblur = False
        self.flash_t = 0
        # lumière : contour lumineux (rim light), noyau (lueur ancrée au torse), yeux. None = rien.
        #   rim  = dict(color='#cfe6ff', amt=0.85, width=1, light=(-1, 0.6) ou None, halo=0.35, halo_color=None)
        #   core = dict(amt=0..1, color='#ff2a1a', r=3.0)        (S.core_on / S.core_pulse / S.core_blip)
        #   eyes = dict(amt=0..1, color='#ff2a1a', r=1.6)
        self.rim = None; self.core = None; self.eyes = None
        self.pose(self.sh.cat.first('idle', 'garde') or self.sh.cat.stand_id)

    # ---- animation
    # `name` = nom d'animation du catalogue, nom de pose, id de boxes.json ('r13_21'), plage ('r13_18-22') ou liste d'ids.
    def play(self, name, fps=None, loop=None, air=None, start=0, rate=1.0):
        a = self.sh.anim(name)
        self.anim = name if isinstance(name, str) else None
        self.frames = list(a['frames']); self.faces = a['faces']
        self.fps = float(fps if fps is not None else (a['fps'] or 10.0)); self.loop = loop or a['loop']
        self.t = float(start); self.rate = rate
        if air is not None: self.air = air
        elif a.get('ancre') in ('centre', 'pieds'): self.air = (a['ancre'] == 'centre')
        _guard_loop(self, name, a, self.loop)
        self._set()
        return self

    def pose(self, name, k=0, air=None):
        """image fixe (perso immobile = une seule image, pas d'effet GIF)"""
        a = self.sh.anim(name)
        self.anim = name if isinstance(name, str) else None
        self.frames = [a['frames'][k % len(a['frames'])]]; self.faces = a['faces']
        self.fps = 0.0; self.loop = 'once'; self.t = 0.0
        _guard_still(self, self.frames[0])
        if air is not None: self.air = air
        elif a.get('ancre') in ('centre', 'pieds'): self.air = (a['ancre'] == 'centre')
        self._set()
        return self

    def raw(self, gk, faces=None, air=None):
        self.anim = None; self.frames = [gk]; self.faces = faces or self.sh.faces; self.fps = 0.0; self.t = 0.0
        _guard_still(self, gk)
        if air is not None: self.air = air
        self._set()
        return self

    def nframes(self):
        return len(self.frames)

    def done(self):
        return self.loop == 'once' and self.t >= len(self.frames) - 1

    def _set(self):
        n = len(self.frames); i = int(math.floor(self.t + 1e-6))
        if self.loop == 'loop': i %= n
        elif self.loop == 'pingpong':
            m = max(1, 2 * n - 2); i %= m
            if i >= n: i = m - i
        else: i = min(n - 1, i)
        self.gk = self.frames[max(0, i)]

    def advance(self):
        if self.fps > 0:
            self.t += self.fps / FPS * self.rate
            self._set()
        if self.jit > 0.05: self.jit *= self.jit_d
        else: self.jit = 0.0
        if self.flash_t > 0:
            self.flash_t -= 1
            if self.flash_t == 0: self.white = 0.0

    # ---- helpers
    def warp(self, x=None, y=None):
        if x is not None: self.x = float(x)
        if y is not None: self.y = float(y)
        self.px, self.py = self.x, self.y
        self.hist.clear()
        self._nolerp = True          # temps continu (D.warp) : pas d'interpolation à travers ce saut

    # ---- temps continu (Director.warp) : état interpolable d'un pas de simulation au suivant
    # 'char' et 'sh' en font partie : un changement de planche (combat2.devient) ne doit pas afficher l'ancienne image avec la
    # nouvelle planche entre deux pas (KeyError au rendu)
    _DISC = ('gk', 'faces', 'air', 'face', 'visible', 'white', 'anim', 'mul', 'sil', 'add', 'skin', 'char', 'sh')

    def _state(self):
        return (self.x, self.y, self.rot, self.sx, self.sy, self.alpha, self.d) + tuple(getattr(self, k) for k in self._DISC)

    def _restore(self, st):
        self.x, self.y, self.rot, self.sx, self.sy, self.alpha, self.d = st[:7]
        for k, v in zip(self._DISC, st[7:]): setattr(self, k, v)

    def _display(self, prev, u):
        """état AFFICHÉ entre le pas précédent (prev) et le pas courant : positions interpolées (u dans ]0, 1[),
        pose / sens / visibilité du pas précédent (une pose ne change qu'à son instant exact)"""
        cur = (self.x, self.y, self.rot, self.sx, self.sy, self.alpha, self.d)
        if getattr(self, '_nolerp', False):
            self.x, self.y, self.rot, self.sx, self.sy, self.alpha, self.d = prev[:7]
            self.px, self.py = self.x, self.y
        else:
            self.x, self.y, self.rot, self.sx, self.sy, self.alpha, self.d = [a + (b - a) * u for a, b in zip(prev[:7], cur)]
        for k, v in zip(self._DISC, prev[7:]): setattr(self, k, v)

    def look(self, other):
        self.face = 1 if (other.x if hasattr(other, 'x') else other) >= self.x else -1

    def flash(self, n=2, amt=1.0):
        self.white = amt; self.flash_t = n

    def cx(self): return self.x

    def cy(self): return self.y + self.mid

    def snap(self, D):
        cam = D.cam
        r = ((self.rot + 180.0) % 360.0) - 180.0
        if abs(r) > 60 and (self.char, 'rot') not in _WARNED:
            _WARNED.add((self.char, 'rot'))
            print(f"  [garde-fou rotation] image {D.f}: {self.char} tourné de {r:.0f}° (risque de « perso à l'envers »)")
        jx = jy = 0.0
        if self.jit > 0:
            jx = (D.rs.random() - 0.5) * 2 * self.jit; jy = (D.rs.random() - 0.5) * self.jit
        e = dict(sheet=self.char, gk=self.gk, faces=self.faces, air=self.air, x=self.x + jx, y=self.y + jy, face=self.face, name=self.name)
        if self.rot: e['rot'] = self.rot; e['pivot'] = self.sh.c0 * self.sh.scale if self.air else 0.0
        if self.sx != 1.0: e['sx'] = self.sx
        if self.sy != 1.0: e['sy'] = self.sy
        if self.alpha != 1.0: e['alpha'] = self.alpha
        if self.white: e['white'] = self.white
        if self.mul is not None: e['mul'] = self.mul
        if self.sil is not None: e['sil'] = self.sil
        if self.add is not None: e['add'] = self.add
        if self.skin: e['skin'] = self.skin
        if self.outline: e['outline'] = self.outline
        if not self.shadow: e['shadow'] = False
        elif isinstance(self.shadow, dict): e['shadow'] = dict(self.shadow)     # ombre réglée : dict(flat=, amt=)
        if self.d: e['d'] = float(self.d)
        if getattr(self, 'persp', False): e['persp'] = True                # grandit en fonçant vers la caméra : hors garde-fou d'échelle
        e['shw'] = self.sh.stand_w * 0.48
        if self.rim: e['rim'] = dict(self.rim)
        if self.core and self.core.get('amt', 0) > 0.004: e['core'] = dict(self.core)
        if self.eyes and self.eyes.get('amt', 0) > 0.004: e['eyes'] = dict(self.eyes)
        if not cam.cut_now and not self.noblur:
            kd = 300.0 / (300.0 + self.d) if self.d > 0 else 1.0     # un perso en profondeur bouge moins vite à l'écran
            dxw = ((self.x - self.px) - (cam.cx - cam.pcx)) * kd; dyw = (self.y - self.py) * kd - (cam.cy - cam.pcy)
            bx, by = dxw * cam.zeff * 0.55, -dyw * cam.zeff * 0.55
            L = math.hypot(bx, by)
            if L > 16:
                if L > 240: bx, by = bx * 240 / L, by * 240 / L
                e['blur'] = (bx, by)
        if self.trail_n > 0 and len(self.hist) > 1:
            gs = []
            n = self.trail_n
            for i in range(n, 0, -1):
                j = len(self.hist) - 1 - i * self.trail_step
                if j < 0: continue
                h = self.hist[j]
                g = dict(h); g['alpha'] = self.trail_alpha * (1 - i / (n + 1)) * self.alpha
                if self.trail_sil is not None: g['sil'] = self.trail_sil
                gs.append(g)
            if gs: e['ghosts'] = gs
        st = dict(gk=self.gk, faces=self.faces, air=self.air, x=self.x, y=self.y, face=self.face)
        if self.d: st['d'] = float(self.d)
        if self.rot: st['rot'] = self.rot; st['pivot'] = e['pivot']
        if self.sx != 1.0: st['sx'] = self.sx
        if self.sy != 1.0: st['sy'] = self.sy
        self.hist.append(st)
        self.px, self.py = self.x, self.y
        return e


class CamCtl:
    def __init__(self, D):
        self.D = D
        self.cx, self.cy, self.z, self.roll = 0.0, 40.0, 4.0, 0.0
        self.hc_base = 38.0; self.hc = 38.0; self.auto_hc = True
        self.mode = 'free'; self.targets = []; self.fz = None; self.zmin = 2.4; self.zmax = 8.0
        self.padx = 46.0; self.pady = 34.0; self.offx = 0.0; self.offy = 0.0; self.sp = 0.2; self.sz = 0.14
        self.zmul = 1.0
        self.tw = {}
        self.punch_v = 0.0; self.punch_d = 0.72; self.kick_v = 0.0; self.kick_d = 0.7
        self.shakes = []
        self.cut_now = True
        self.pcx, self.pcy = self.cx, self.cy
        self.zeff = self.z; self.shx = self.shy = 0.0; self.roll_eff = 0.0
        self.jx = self.jy = 0.0      # caméra « à l'épaule » : décalage écran (px) ajouté à chaque image (cx/cy/follow intacts)
        self.alt = True              # tremblement ALTERNÉ : le signe horizontal change à chaque image (recette MunkyBoi)

    def cyg(self, z):
        return 0.19 * H / z

    def cut(self, cx=None, cy=None, z=None, roll=None, hc=None, auto_hc=None):
        self.mode = 'free'; self.tw.clear(); self.zmul = 1.0; self.offx = self.offy = 0.0
        if cx is not None: self.cx = float(cx)
        if z is not None: self.z = float(z)
        if cy is not None: self.cy = float(cy)
        if roll is not None: self.roll = float(roll)
        if hc is not None: self.hc_base = float(hc)
        if auto_hc is not None: self.auto_hc = auto_hc
        self.cut_now = True; self.punch_v = 0.0; self.kick_v = 0.0
        return self

    def to(self, dur, ease='io', **kw):
        for k, v in kw.items():
            self.tw[k] = [getattr(self, k), float(v), 0, max(1, int(dur)), ease]
        return self

    def follow(self, *actors, z=None, zmin=None, zmax=None, padx=None, pady=None, offx=None, offy=None, snap=False, sp=None, sz=None):
        self.mode = 'follow'; self.targets = list(actors); self.fz = z
        for k in ('cx', 'cy', 'z'): self.tw.pop(k, None)
        if zmin is not None: self.zmin = zmin
        if zmax is not None: self.zmax = zmax
        if padx is not None: self.padx = padx
        if pady is not None: self.pady = pady
        if offx is not None: self.offx = offx; self.tw.pop('offx', None)
        if offy is not None: self.offy = offy; self.tw.pop('offy', None)
        if sp is not None: self.sp = sp
        if sz is not None: self.sz = sz
        if snap:
            cx, cy, z_ = self._target()
            self.cx, self.cy, self.z = cx, cy, z_
            self.cut_now = True; self.zmul = 1.0; self.tw.pop('zmul', None)
        return self

    def free(self):
        self.mode = 'free'
        return self

    def punch(self, amt=0.10, decay=0.72):
        if self.D._defer(lambda: self.punch(amt, decay)): return
        self.punch_v = max(self.punch_v, amt); self.punch_d = decay

    def kick(self, deg=3.0, decay=0.7):
        if self.D._defer(lambda: self.kick(deg, decay)): return
        self.kick_v = deg; self.kick_d = decay

    def shake(self, amp=14.0, dur=10):
        if self.D._defer(lambda: self.shake(amp, dur)): return
        self.shakes.append([float(amp), int(dur), 0])

    def _target(self):
        xs = [a.x for a in self.targets]; ys = [a.y + a.mid for a in self.targets]
        minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
        if self.fz is not None: zt = self.fz
        else:
            zt = min(W * 0.70 / (maxx - minx + 2 * self.padx), H * 0.62 / (maxy - miny + 2 * self.pady))
            zt = max(self.zmin, min(self.zmax, zt))
        cx = (minx + maxx) / 2 + self.offx
        mid = (miny + maxy) / 2
        base = min(a.mid for a in self.targets)
        cy = self.cyg(zt) + max(0.0, mid - base) * 0.9 + self.offy
        return cx, cy, zt

    def update(self):
        self.pcx, self.pcy = self.cx, self.cy
        for k in list(self.tw.keys()):
            v0, v1, t, dur, e = self.tw[k]
            t += 1
            u = ease(t / dur, e)
            setattr(self, k, v0 + (v1 - v0) * u)
            if t >= dur: del self.tw[k]
            else: self.tw[k][2] = t
        if self.mode == 'follow' and self.targets:
            cx, cy, zt = self._target()
            self.cx += (cx - self.cx) * self.sp; self.cy += (cy - self.cy) * self.sp
            self.z *= (zt / self.z) ** self.sz
        ze = self.z * self.zmul
        if self.auto_hc: self.hc = self.hc_base + 0.5 * max(0.0, self.cy - self.cyg(ze))
        else: self.hc = self.hc_base
        self.zeff = ze * (1 + self.punch_v)
        self.punch_v *= self.punch_d
        if self.punch_v < 0.003: self.punch_v = 0.0
        self.roll_eff = self.roll + self.kick_v
        self.kick_v *= -self.kick_d if abs(self.kick_v) > 0.15 else 0.0
        sx = sy = 0.0
        rs = self.D.rs
        for s in self.shakes:
            a = s[0] * (1 - s[2] / s[1]) ** 1.3
            ang = rs.random() * 2 * math.pi
            if self.alt:             # gauche / droite une image sur deux (le tremblement « claque », il ne dérive pas)
                # signe de l'image n du tremblement (n = s[2]) : (-1)^n. (Avant : (D.f + n) % 2, dont la parité ne change
                # jamais puisque D.f et n avancent ensemble -> le signe restait figé et l'image glissait d'un seul côté.)
                n = s[2]
                sg = 1.0 if n % 2 == 0 else -1.0
                k = 0.8 + 0.2 * abs(math.cos(ang))
                if self.D.freeze > 0:    # arrêt sur image : tremblement en DIAGONALE, vertical ≈ 2 x horizontal, signes opposés (ref §5)
                    sx += sg * k * a * 0.55
                    sy -= sg * k * a * 0.9
                else:                    # sinon : horizontal alterné, vertical qui change toutes les 2 images (carré en 4 images)
                    sx += sg * k * a
                    sy += (1.0 if (n // 2) % 2 == 0 else -1.0) * k * a * 0.6
            else:
                sx += math.cos(ang) * a; sy += math.sin(ang) * a * 0.8
            s[2] += 1
        self.shakes = [s for s in self.shakes if s[2] < s[1]]
        self.shx, self.shy = sx + self.jx, sy + self.jy

    def tup(self):
        return (self.cx, self.cy, self.zeff, self.roll_eff, self.hc, self.shx, self.shy)


class Director:
    def __init__(self, n_frames):
        self.N = n_frames; self.f = 0
        self.rs = np.random.default_rng(20261114)
        self.actors = []
        self.cam = CamCtl(self)
        self.bg = dict(kind='world', variant='gold')
        self.post = {}
        self.timed = []      # (key, t0, dur, fn)
        self.fxs = []
        self.uis = []
        self.tasks = []
        self.frames = []
        self.audio = []
        self.freeze = 0; self.freeze_owner = None; self.cur = None
        self.decals = ()
        self._impact = None
        self.split = None
        self.split2 = None          # écran partagé en diagonale (split_diag), prioritaire sur self.split
        self.panels = []            # caméras supplémentaires (une par case d'écran partagé), mises à jour à chaque image
        self._shatter = None
        self.marks = {}
        self.seed = 1
        self.shot = 0               # numéro de plan (incrémenté à chaque coupe franche de la caméra principale)
        self._scale_bad = {}
        self.warnings = []
        # ---- TEMPS CONTINU (engine/combat2.py) : désactivé par défaut -> le film 1 tourne exactement comme avant.
        # warp_on() : la simulation (tâches, animations, effets) avance de `vitesse` pas par image au lieu de 1 ; l'image
        # affichée interpole entre deux pas -> vrais ralentis (slowmo), sans gel. Les tâches de catégorie 'real' (caméra de
        # combat) tournent, elles, à chaque image réelle.
        self.warp = False
        self.ts = 1.0               # vitesse de base du temps (1 = normal)
        self.ts_eff = 1.0           # vitesse effective de l'image (ralentis compris), lissée
        self._acc = 1.0             # position entre le pas précédent et le pas courant, dans ]0, 1]
        self.simclock = 0           # numéro du pas de simulation courant
        self.simt = 0.0             # temps de simulation AFFICHÉ
        self._pend = []             # (temps sim, fn) : déclenchés quand l'affichage atteint ce temps (sons, secousses…)
        self._slow = []             # fenêtres de ralenti (s0, s1, facteur, rampe d'entrée, rampe de sortie)
        self._in_real = False

    # ---- temps continu
    def warp_on(self):
        if not self.warp:
            self.warp = True; self.simclock = self.f; self.simt = float(self.f); self._acc = 1.0; self.ts_eff = self.ts
            for a in self.actors: a._prev = None; a._nolerp = False
        return self

    def now_s(self):
        """temps de simulation « maintenant » pour le code qui s'exécute (pas courant ; temps affiché pour une tâche 'real')"""
        if not self.warp: return float(self.f)
        return self.simt if self._in_real else float(self.simclock)

    def _defer(self, fn):
        """temps continu : un évènement demandé pendant un pas de simulation est déclenché quand l'IMAGE atteint ce pas
        (au ralenti, le pas est calculé plusieurs images avant d'être affiché). Renvoie True si l'appel est différé."""
        if not self.warp or self._in_real or self._acc >= 1.0 - 1e-6: return False
        self._pend.append((float(self.simclock), fn))
        return True

    def slowmo(self, scale=0.25, at=0.0, avant=1.0, apres=2.0, rin=2.0, rout=3.0):
        """RALENTI réel (temps continu) autour de l'instant `at` (en pas de simulation à partir de maintenant) : la vitesse
        descend à `scale` sur `rin` pas, reste basse de at-avant à at+apres, puis remonte sur `rout` pas. Sans effet hors warp."""
        c = self.now_s() + at
        self._slow.append((c - avant, c + apres, float(scale), max(0.01, float(rin)), max(0.01, float(rout))))

    def _slow_factor(self, s):
        k = 1.0; keep = []
        for w in self._slow:
            s0, s1, sc, rin, rout = w
            if s > s1 + rout: continue
            keep.append(w)
            if s < s0 - rin: continue
            if s < s0: u = (s0 - s) / rin
            elif s <= s1: u = 0.0
            else: u = (s - s1) / rout
            u = u * u * (3 - 2 * u)
            k = min(k, sc + (1.0 - sc) * u)
        self._slow = keep
        return k

    # ---- actors
    def actor(self, name, sheet_name, x=0, y=0, face=1, mid=16.0):
        a = Actor(self, name, sheet_name, x, y, face, mid)
        self.actors.append(a)
        return a

    # ---- tasks
    def go(self, gen, cat='act'):
        t = Task(gen, cat); self.tasks.append(t)
        return t

    def _step(self, real=False):
        for t in list(self.tasks):
            if not t.alive: continue
            if self.warp and (t.cat == 'real') != real: continue
            if self.freeze > 0 and t.cat == 'act' and t is not self.freeze_owner: continue
            if t.wait > 0:
                t.wait -= 1; continue
            self.cur = t
            try:
                v = next(t.gen)
                t.wait = max(0, int(v or 1) - 1)
            except StopIteration:
                t.alive = False
        self.cur = None
        self.tasks = [t for t in self.tasks if t.alive]

    def _tick_warp(self):
        """une image en temps continu : 0, 1 ou plusieurs pas de simulation, puis affichage interpolé"""
        tgt = max(0.04, self.ts * self._slow_factor(self.simt))
        self.ts_eff += (tgt - self.ts_eff) * 0.6
        if abs(tgt - self.ts_eff) < 0.004: self.ts_eff = tgt
        self._acc += self.ts_eff
        while self._acc > 1.0 + 1e-6:
            self._acc -= 1.0
            for a in self.actors:
                if getattr(a, '_nolerp', False):          # téléportation du pas précédent jamais affichée « arrivée »
                    a.px, a.py = a.x, a.y; a.hist.clear()
                a._nolerp = False
                a._prev = a._state()
            if self.freeze == 0:
                for a in self.actors: a.advance()
            self.simclock += 1
            self._step()
            if self.freeze > 0:
                self.freeze -= 1
                if self.freeze == 0: self.freeze_owner = None
        u = min(1.0, self._acc)
        self.simt = self.simclock - 1 + u
        if self._pend:                                    # évènements dont l'instant est atteint à l'image
            due = [e for e in self._pend if e[0] <= self.simt + 1e-6]
            if due:
                self._pend = [e for e in self._pend if e[0] > self.simt + 1e-6]
                self._in_real = True
                for _, fn in due: fn()
                self._in_real = False
        saved = []
        for a in self.actors:
            if u < 1.0 - 1e-6:
                p = getattr(a, '_prev', None)
                if p is not None:
                    saved.append((a, a._state()))
                    a._display(p, u)
            elif getattr(a, '_nolerp', False):            # arrivée d'une téléportation : pas de flou ni de traînée en travers
                a.px, a.py = a.x, a.y; a.hist.clear(); a._nolerp = False
        self._in_real = True
        self._step(real=True)                             # caméra de combat : à chaque image réelle, sur l'état affiché
        self._in_real = False
        self.cam.update()
        for c in self.panels: c.update()
        if self.cam.cut_now: self.shot += 1
        self._snapshot()
        self.cam.cut_now = False
        for c in self.panels: c.cut_now = False
        for a, st in saved: a._restore(st)
        self.f += 1

    def tick(self):
        if self.warp: return self._tick_warp()
        if self.freeze == 0:
            for a in self.actors: a.advance()
        self._step()
        self.cam.update()
        for c in self.panels: c.update()
        if self.cam.cut_now: self.shot += 1
        self._snapshot()
        self.cam.cut_now = False
        for c in self.panels: c.cut_now = False
        if self.freeze > 0:
            self.freeze -= 1
            if self.freeze == 0: self.freeze_owner = None
        self.f += 1

    def run(self, main):
        self.go(main, 'main')
        while self.f < self.N:
            self.tick()
        return self

    # ---- timing helpers (generators)
    def wait(self, n):
        if n > 0: yield int(n)

    def until(self, frame=None, t=None, soft=0):
        if t is not None: frame = int(round(t * FPS))
        n = frame - self.f
        if n < 0:
            if -n <= soft:
                print(f'  (soft overrun {-n}f at {frame})')
                return
            raise RuntimeError(f'timeline overrun: now {self.f} ({self.f / FPS:.2f}s) > target {frame} ({frame / FPS:.2f}s)')
        if n > 0: yield n

    def left(self, frame=None, t=None):
        if t is not None: frame = int(round(t * FPS))
        return frame - self.f

    def join(self, *tasks):
        while any(t.alive for t in tasks):
            yield 1

    def hitstop(self, n):
        if n <= 0: return
        self.freeze = max(self.freeze, int(n)); self.freeze_owner = self.cur
        yield int(n)

    def mark(self, name):
        self.marks[name] = self.f

    # ---- tweens (generators)
    def move(self, a, x=None, y=None, dur=10, e='io', dx=None, dy=None, arc=0.0):
        x0, y0 = a.x, a.y
        x1 = x0 + dx if dx is not None else (x if x is not None else x0)
        y1 = y0 + dy if dy is not None else (y if y is not None else y0)
        dur = max(1, int(dur))
        for i in range(1, dur + 1):
            u = i / dur; k = ease(u, e)
            a.x = x0 + (x1 - x0) * k
            a.y = y0 + (y1 - y0) * k + arc * 4 * u * (1 - u)
            yield 1

    def tween(self, obj, attr, v1, dur=10, e='io'):
        v0 = getattr(obj, attr); dur = max(1, int(dur))
        for i in range(1, dur + 1):
            setattr(obj, attr, v0 + (v1 - v0) * ease(i / dur, e))
            yield 1

    def fly(self, a, vx, vy, g=0.55, spin=0.0, floor=0.0, maxf=200, drag=1.0):
        """ballistic until the floor is reached"""
        for i in range(maxf):
            a.x += vx; a.y += vy; vy -= g; vx *= drag; a.rot += spin
            if a.y <= floor and vy < 0:
                a.y = floor
                return
            yield 1

    # ---- fx
    def fx(self, _kind, dur=8, layer='over', attach=None, off=(0.0, 0.0), delay=0, **p):
        self.seed += 1
        e = dict(kind=_kind, t0=self.f + delay, dur=int(dur), seed=self.seed, p=p, layer=layer, attach=attach, off=off)
        if self.warp: e['t0s'] = self.now_s() + delay      # temps continu : l'effet naît (et vieillit) en temps de simulation
        self.fxs.append(e)
        return e

    def fx_set(self, e, **k):
        """change les paramètres d'un effet EN COURS (rayon qui suit sa cible, boule qui vole…) : nouveau dict, les images déjà
        construites gardent les leurs ; en temps continu les valeurs numériques glissent entre deux pas (ralenti fluide)."""
        if e is None: return
        if e.get('p0s') != self.simclock:
            e['p0'] = e['p']; e['p0s'] = self.simclock
        e['p'] = dict(e['p'], **k)

    def stop_fx(self, e, fade=0):
        if e is None: return
        if self.warp:
            e['dur'] = min(e['dur'], int(math.ceil(self.now_s() - e.get('t0s', e['t0']))) + int(fade))
            return
        if fade:
            e['dur'] = min(e['dur'], self.f - e['t0'] + fade)
        else:
            e['dur'] = min(e['dur'], self.f - e['t0'])

    def decal(self, kind, u, v=0.0, r=30.0):
        if self._defer(lambda: self.decal(kind, u, v, r)): return
        self.seed += 1
        self.decals = self.decals + ((kind, round(float(u), 1), round(float(v), 1), round(float(r), 1), self.seed),)

    def clear_decals(self):
        self.decals = ()

    def impact(self, n=2, bg='#000000', fg='#ffffff', under=(), over=()):
        """under/over: lists of (kind, dur, params)"""
        self.seed += 1
        self._impact = dict(left=int(n), n=int(n), bg=bg, fg=fg, under=[(k, d, self.seed + i, p) for i, (k, d, p) in enumerate(under)], over=[(k, d, self.seed + 50 + i, p) for i, (k, d, p) in enumerate(over)])

    def tpost(self, key, dur, fn):
        if self._defer(lambda: self.tpost(key, dur, fn)): return
        self.timed.append((key, self.f, int(dur), fn))

    def flash(self, dur=5, color=(255, 255, 255), alpha=1.0, layer='screen', **kw):
        return self.fx('flash', dur, layer, color=color, alpha=alpha, **kw)

    def zoomblur(self, x, y, amt=0.08, dur=4):
        """x, y in world coords"""
        def fn(age, d=dur, a=amt, x=x, y=y):
            return ('w', x, y, a * (1 - age / d))
        self.tpost('zoomblur', dur, fn)

    def chroma(self, px=6, dur=4):
        self.tpost('chroma', dur, lambda age, d=dur, p=px: p * (1 - age / d))

    def glitch(self, dur=2, amt=1.0, jump=True, rgb=True):
        """image qui « saute » (glitch numérique) pendant dur images : bandes horizontales décalées, couches RVB séparées,
        saut vertical de toute l'image (jump). amt 0..1. Graine = image -> chaque image est différente."""
        self.seed += 1
        sd = self.seed
        self.tpost('glitch', dur, lambda age, a=amt, j=jump, c=rgb, s=sd: dict(amt=a, jump=j, rgb=c, seed=s * 31 + age))

    # ---- écran partagé en diagonale (2 cases, chacune sa caméra) -------------------------------------------
    def panel(self, cx=0.0, cy=None, z=4.0, **kw):
        """caméra d'une case d'écran partagé (CamCtl complète : cut, to, follow, punch, shake…), mise à jour à chaque image"""
        c = CamCtl(self)
        c.cut(cx=cx, cy=c.cyg(z) if cy is None else cy, z=z, **kw)
        self.panels.append(c)
        return c

    def split_diag(self, left, right, ang=7.0, pos=0.5, width=17, push=0.0, white=None, show=None):
        """écran partagé en diagonale. left/right = caméras (D.panel). Le trait noir passe par (pos*W, H/2), incliné de
        `ang` degrés par rapport à la verticale (haut à gauche -> bas à droite pour ang > 0), épaisseur `width` px.
        Chaque caméra est recentrée sur SA case (le perso suivi est au centre de sa case, pas sur le trait).
        push 0..1 : le centre de chaque case glisse vers le trait (les deux persos se rapprochent du trait).
        white = {0: n} : la case 0 (gauche) ou 1 (droite) est blanche pendant n images (entrée « flash »).
        show = [[acteurs de la case 0], [acteurs de la case 1]] : chaque case ne montre QUE ses persos (et leurs effets
        attachés) -> deux plans indépendants, pas de perso en double quand ils se rapprochent. None = tout le monde."""
        self.split2 = dict(cams=[left, right], ang=float(ang), pos=float(pos), width=float(width), push=float(push), t0=self.f,
                           white=dict(white or {}), show=None if show is None else [[a.name for a in grp] for grp in show])
        return self.split2

    def split_set(self, dur=0, e='io', **kw):
        """anime les réglages de l'écran partagé (pos, ang, push, width) : D.go(D.split_set(30, push=0.8))"""
        sp = self.split2
        if sp is None: return
        v0 = {k: sp[k] for k in kw}
        dur = max(1, int(dur))
        for i in range(1, dur + 1):
            if self.split2 is not sp: return
            u = ease(i / dur, e)
            for k, v in kw.items(): sp[k] = v0[k] + (float(v) - v0[k]) * u
            yield 1

    def split_off(self):
        self.split2 = None; self.split = None

    def split_break(self, dur=22, at=None, crack=2, n=34, band=230, power=1.0):
        """la diagonale se BRISE comme une vitre : `crack` images de fissures sur le trait, puis l'écran partagé disparaît
        (la caméra principale reprend en plein cadre) et des éclats du trait et des deux cases volent pendant `dur` images.
        at = (sx, sy) point d'impact à l'écran (défaut : milieu du trait). Renvoie l'image de la cassure."""
        sp = self.split2
        if sp is None: return None
        self.seed += 1
        self._shatter = dict(t0=self.f, dur=int(dur) + int(crack), crack=int(crack), at=at, n=int(n), band=float(band),
                             power=float(power), seed=self.seed, sp=sp, frozen=None)
        return self.f
    # ---- ui
    def ui(self, _kind, dur=None, delay=0, **p):
        """élément d'interface ; delay = images avant son apparition (la petite voix d'un sous-titre est décalée d'autant)"""
        e = dict(kind=_kind, t0=self.f + int(delay), dur=dur, p=p)
        self.uis.append(e)
        return e

    def ui_off(self, e):
        if e in self.uis: self.uis.remove(e)

    # ---- audio
    def sfx(self, name, vol=1.0, at=None, pan=None, rate=1.0, delay=0, dur=None, fi=0.0, fo=0.0, start=0.0):
        """at: actor or world x for auto-pan. dur/fi/fo/start in seconds (for long ambiences)."""
        if pan is None:
            if at is not None:
                x = at.x if hasattr(at, 'x') else float(at)
                pan = max(-0.75, min(0.75, (x - self.cam.cx) * self.cam.z / (W / 2) * 0.6))
            else: pan = 0.0
        e = dict(f=self.f + delay, name=name, vol=float(vol), pan=float(pan), rate=float(rate))
        if dur is not None: e['dur'] = float(dur)
        if fi: e['fi'] = float(fi)
        if fo: e['fo'] = float(fo)
        if start: e['start'] = float(start)
        if self.warp and not self._in_real and (self._acc < 1.0 - 1e-6 or delay > 0):
            neg = min(0.0, delay)                          # avance d'alignement (transitoire du fichier) : en temps réel
            def emit(e=e, neg=neg):
                e['f'] = self.f + neg; self.audio.append(e)
            self._pend.append((self.simclock + max(0.0, delay), emit))
            return e
        self.audio.append(e)
        return e

    # ---- snapshot
    def _snapshot(self):
        cam = self.cam
        f = self.f
        bg = dict(self.bg)
        if bg.get('kind', 'world') == 'world':
            bg['decals'] = self.decals
            if not cam.cut_now:
                bl = abs(cam.cx - cam.pcx) * cam.zeff * 0.6
                if bl > 14: bg['blur_x'] = min(140.0, bl)
        # ordre d'affichage : du plus loin au plus près (profondeur d), puis a.z à profondeur égale
        acts = [a.snap(self) for a in sorted([a for a in self.actors if a.visible], key=lambda a: (-a.d, a.z))]
        for a in self.actors:
            if not a.visible: a.px, a.py = a.x, a.y
        fxl = []
        keep = []
        for e in self.fxs:
            if self.warp:
                age = self.simt - e.get('t0s', e['t0'])
                if age >= e['dur']: continue
                keep.append(e)
                if age < -1e-6: continue
                # effets réalistes (kinds « r_… ») : âge en flottant (ralenti fluide) ; effets du film 1 : âge entier
                age = max(0.0, age) if (e['kind'].startswith('r_') or e['p'].get('fage')) else int(age + 1e-6)
            else:
                age = f - e['t0']
                if age >= e['dur']: continue
                keep.append(e)
                if age < 0: continue
            p = e['p']
            if self.warp and e.get('p0s') == self.simclock and self._acc < 1.0 - 1e-6:
                p0 = e['p0']; u_ = self._acc                  # paramètres changés à ce pas (fx_set) : ils glissent, comme les persos
                num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
                p = {k: (p0[k] + (v - p0[k]) * u_ if (num(v) and num(p0.get(k))) else v) for k, v in p.items()}
            at = e['attach']
            if at is not None:
                p = dict(p)
                if e['kind'] in ('trail', 'r_trainee'):
                    n = p.get('len', 10)
                    hs = list(at.hist)[-n:]
                    p['pts'] = [(h['x'] + e['off'][0], h['y'] + e['off'][1]) for h in hs]
                elif e['kind'] == 'thruster':
                    # tuyères mesurées sur l'image affichée ; flamme opposée au mouvement (ou p['ang'] imposé)
                    ang = p.get('ang')
                    if ang is None:
                        hs = list(at.hist)
                        vx, vy = (hs[-1]['x'] - hs[-2]['x'], hs[-1]['y'] - hs[-2]['y']) if len(hs) > 1 else (0.0, 0.0)
                        ang = math.degrees(math.atan2(-vy, -vx)) if math.hypot(vx, vy) > p.get('vmin', 1.2) else -90.0
                        prev = e.get('_ang')                  # lissage : la flamme tourne, elle ne saute pas
                        if prev is not None:
                            dlt = (ang - prev + 180.0) % 360.0 - 180.0
                            ang = prev + dlt * p.get('turn', 0.35)
                        e['_ang'] = ang
                    ang_img = ang if at.face > 0 else 180.0 - ang
                    pts = at.sh.thruster_points(at.gk, at.faces, at.air, ang_img)
                    # le sprite est agrandi autour de son ancre (sx, sy) : les tuyères et la taille des flammes suivent
                    p['pts'] = [(at.x + at.face * dx * at.sx, at.y + dy * at.sy) for (dx, dy) in pts]
                    p['ang'] = ang; p['k'] = at.sh.scale * math.sqrt(abs(at.sx * at.sy))
                elif e['off'] in ('core', 'eyes'):
                    cx_, cy_ = at.sh.core_point(at.gk, at.faces, at.air)
                    p['x'] = at.x + at.face * cx_; p['y'] = at.y + cy_
                else:
                    p['x'] = at.x + e['off'][0] * at.face; p['y'] = at.y + e['off'][1]
                    if 'face' in e['p'] and e['p']['face'] == 'auto': p['face'] = at.face
                if at.d and 'd' not in e['p']: p['d'] = float(at.d)          # l'effet suit la profondeur du perso
            fxl.append((e['kind'], age, e['dur'], e['seed'], p, e['layer'], at.name if at is not None else None))
        self.fxs = keep
        uil = []
        for u in list(self.uis):
            t = f - u['t0']
            if t < 0: continue
            if u['dur'] is not None and t >= u['dur']:
                self.uis.remove(u); continue
            p = dict(u['p']); p.setdefault('t', t)
            if u['dur'] is not None: p.setdefault('dur', u['dur'])
            uil.append((u['kind'], p))
        post = dict(self.post)
        keep = []
        for (key, t0, dur, fn) in self.timed:
            age = f - t0
            if age >= dur: continue
            keep.append((key, t0, dur, fn))
            v = fn(age)
            if key == 'zoomblur' and v[0] == 'w':
                from .camera import Cam
                c = Cam(*cam.tup()); sx, sy = c.w2s(v[1], v[2])
                v = (sx, sy, v[3])
            post[key] = v
        self.timed = keep
        dl = dict(f=f, cam=cam.tup(), cut=cam.cut_now, bg=bg, actors=acts, fx=fxl, ui=uil, post=post, shot=self.shot)
        self._guard_scale(acts)
        sh = self._shatter
        if sh is not None:
            age = f - sh['t0']
            if age >= sh['dur']:
                self._shatter = None
            elif age < sh['crack']:
                sp = sh['sp']
                dl['split'], dl['split_line'] = self._split_geom(sp)
                dl['split_white'] = [k for k, n in sp['white'].items() if f - sp['t0'] < n]
                dl['crack'] = dict(age=age, n=sh['crack'], at=sh['at'] or self._split_mid(sp), seed=sh['seed'], line=dl['split_line'])
                if age == sh['crack'] - 1:
                    fz = dict(dl); fz['ui'] = []; fz.pop('crack', None)
                    sh['frozen'] = fz
            else:
                if sh['frozen'] is None:
                    sp = sh['sp']; fz = dict(dl); fz['ui'] = []
                    fz['split'], fz['split_line'] = self._split_geom(sp)
                    sh['frozen'] = fz
                    self.split2 = None
                if self.split2 is sh['sp']: self.split2 = None
                dl['shatter'] = dict(age=age - sh['crack'], dur=sh['dur'] - sh['crack'], at=sh['at'] or self._split_mid(sh['sp']),
                                     n=sh['n'], band=sh['band'], power=sh['power'], seed=sh['seed'], line=sh['frozen']['split_line'],
                                     frozen=sh['frozen'], fkey=sh['t0'])
        if self.split2 is not None and 'split' not in dl:
            sp = self.split2
            dl['split'], dl['split_line'] = self._split_geom(sp)
            dl['split_white'] = [k for k, n in sp['white'].items() if f - sp['t0'] < n]
        elif self.split and 'split' not in dl: dl['split'] = [(tuple(c), [tuple(p) for p in poly]) for (c, poly) in self.split]
        if self._impact is not None:
            im = self._impact
            age = im['n'] - im['left']
            dl['impact'] = dict(bg=im['bg'], fg=im['fg'], under=[(k, age, d, s, p) for (k, d, s, p) in im['under']], over=[(k, age, d, s, p) for (k, d, s, p) in im['over']])
            im['left'] -= 1
            if im['left'] <= 0: self._impact = None
        self.frames.append(dl)

    def _split_line(self, sp):
        t = math.tan(math.radians(sp['ang']))
        xm = sp['pos'] * W
        return xm - t * H / 2, xm + t * H / 2          # x du trait en haut, en bas

    def _split_mid(self, sp):
        xt, xb = self._split_line(sp)
        return ((xt + xb) / 2, H / 2)

    def _split_geom(self, sp):
        """-> ([(tuple caméra recentrée, polygone écran)] x 2, (x_haut, x_bas, épaisseur))"""
        xt, xb = self._split_line(sp)
        xm = (xt + xb) / 2
        polys = [[(0.0, 0.0), (xt, 0.0), (xb, float(H)), (0.0, float(H))], [(xt, 0.0), (float(W), 0.0), (float(W), float(H)), (xb, float(H))]]
        centres = [xm / 2, (xm + W) / 2]
        out = []
        for c, poly, cxp in zip(sp['cams'], polys, centres):
            cxp = cxp + (xm - cxp) * sp['push']
            t = list(c.tup() if hasattr(c, 'tup') else c)
            t[5] += cxp - W / 2                                    # recentrer la caméra sur sa case (décalage écran)
            out.append((tuple(t), poly))
        if sp.get('show'):
            out = [(ct, poly, tuple(names)) for (ct, poly), names in zip(out, sp['show'])]
        return out, (xt, xb, sp['width'])

    def _guard_scale(self, acts):
        """garde-fou ÉCHELLE : dans un plan, deux persos d'une même famille de planches (sprites.FAMILLE) doivent avoir la
        même taille de pixel (échelle de la planche x sx, sy). Signalé si l'écart dure 3 images ou plus."""
        from .sprites import sheet as _sheet
        fam = {}
        for a in acts:
            if a.get('alpha', 1.0) < 0.2 or a.get('persp'): continue      # perso qui fonce vers la caméra (sx/sy voulus)
            sh = _sheet(a['sheet'])
            k = sh.scale * math.sqrt(abs(a.get('sx', 1.0) * a.get('sy', 1.0)))
            fam.setdefault(sh.family, []).append((a['sheet'], k))
        for fm, lst in fam.items():
            if len(lst) < 2: continue
            ks = [k for _, k in lst]
            key = (self.shot, fm)
            if max(ks) / max(1e-6, min(ks)) > 1.02:
                n = self._scale_bad.get(key, 0) + 1
                self._scale_bad[key] = n
                if n == 3:
                    msg = (f"  [garde-fou échelle] image {self.f} (plan {self.shot}) : famille {fm} à des échelles différentes : "
                           + ', '.join(f'{nm} x{k:.3f}' for nm, k in lst))
                    print(msg); self.warnings.append(msg)
            else:
                self._scale_bad.pop(key, None)

    def save(self, path):
        with open(path, 'wb') as fh:
            pickle.dump(dict(frames=self.frames, audio=self.audio, marks=self.marks, n=self.N, warnings=self.warnings), fh, protocol=pickle.HIGHEST_PROTOCOL)
