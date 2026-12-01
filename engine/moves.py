"""Primitives de chorégraphie (générateurs) au-dessus du Director : déplacements, coups avec contact automatique,
réactions, chocs, explosions, gros plans, sous-titres, auras, fumée, vue scanner.

Tout se pilote avec des noms du catalogue (catalogue/<clé>.json) ou des ids de boxes.json.
Rôles d'un perso (le « kit ») : idle, guard, run, skid, hurt, air, down, getup, ball, fall, land, jump, talk.
Ils sont pris dans le catalogue par vocabulaire (KIT_VOCAB) ; une scène peut les imposer : S.set_kit(a, hurt='r15_20').
"""
import math, os, json
from .director import Director, FPS, ease
from .gfx import W, H, hexc
from . import paths

# rôle -> noms du catalogue essayés dans l'ordre (vocabulaire de CLAUDE.md)
KIT_VOCAB = dict(
    idle=('idle', 'garde'), guard=('garde', 'idle'), run=('court', 'sprint', 'marche'), skid=('derape',),
    hurt=('touche', 'degat'), air=('projete', 'touche'), down=('a_terre', 'ko'), getup=('se_releve',),
    ball=('boule', 'spin_dash'), fall=('tombe', 'saute'), land=('atterrit',), jump=('saute',), talk=('parole', 'parle'),
)
# rôle manquant -> rôle de repli (avec un avertissement : une mauvaise animation est pire qu'une image fixe)
KIT_FALLBACK = dict(guard='idle', run='idle', skid='idle', hurt='idle', air='hurt', down='hurt', getup='idle', ball='idle',
                    fall='jump', land='idle', jump='idle', talk='idle')
# couleur des effets (éclats, traînées, auras) par perso
SCHEME = {'evan': 'blue', 'erzo': 'fire', 'ashura': 'red', 'luna': 'purple', 'ink': 'cyan', 'hanane': 'green',
          'sasaki': 'gold', 'darky': 'red', 'metallix': 'purple'}
# petites voix (pack/references/son/petites_voix) jouées au début de chaque réplique
VOIX = {'evan': ['voix/evan_1', 'voix/evan_2'], 'erzo': ['voix/erzo_1'], 'hanane': ['voix/hanane_1'], 'luna': ['voix/luna_1'],
        'ashura': ['voix/ashura_1'], 'ink': ['voix/raven_1'], 'darky': ['voix/darky_1', 'voix/darky_0603_1', 'voix/darky_0603_2', 'voix/darky_0603_3'],
        'sasaki': [], 'metallix': []}
# groupes de bruitages : nom de groupe -> fichiers (« catégorie/fichier » sous assets/sfx). Vide = résolu au mixage
# par engine/audio.py (catalog.json de assets/sfx) ; une scène peut les remplir : moves.SND['hit_m'] = ['impacts/punch_03', …]
SND = {}
_ONSET = {}
_VFALL = {}


def voice_files(who):
    """petites voix d'un perso : VOIX[who], sinon (Sasaki, Metallix) les vrais enregistrements de
    assets/sfx/voix/<who>/catalog.json marqués « petite_voix » (de préférence « selection_conseillee »)"""
    vs = VOIX.get(who) or []
    if vs: return vs
    if who in _VFALL: return _VFALL[who]
    out = []
    cj = os.path.join(paths.SFX, 'voix', who, 'catalog.json')
    try:
        items = json.load(open(cj, encoding='utf-8'))
        sel = [e for e in items if 'petite_voix' in (e.get('tags') or [])]
        best = [e for e in sel if 'selection_conseillee' in (e.get('tags') or [])] or sel
        out = [os.path.relpath(os.path.join(paths.SFX, e['fichier']), paths.ROOT) for e in best
               if os.path.exists(os.path.join(paths.SFX, e['fichier']))]
    except Exception:
        out = []
    _VFALL[who] = out
    return out


def voice_onset(name, rel_db=-20.0, pre=0.008):
    """début réel (s) d'un enregistrement de petite voix : premier échantillon à rel_db sous la crête, moins `pre`.
    Le blip est lancé à partir de là pour que la voix parte À L'IMAGE où le sous-titre apparaît."""
    v = _ONSET.get(name)
    if v is not None: return v
    v = 0.0
    try:
        from . import audio
        import numpy as np, soundfile as sf
        pth = audio.resolve(name)
        if pth:
            x, sr = sf.read(pth, dtype='float32', always_2d=True)
            m = np.abs(x).max(1)
            if len(m) and m.max() > 0:
                i = int(np.argmax(m > m.max() * 10 ** (rel_db / 20.0)))
                v = max(0.0, i / sr - pre)
    except Exception:
        v = 0.0
    _ONSET[name] = v
    return v


def sgn(v):
    return 1 if v >= 0 else -1


class Stage:
    def __init__(self, D):
        self.D = D
        self.cast = {}
        self._si = {}
        self._warned = set()

    # ---------------------------------------------------------------- distribution
    def add(self, key, x=0.0, y=0.0, face=1, name=None, mid=None, visible=True):
        """ajoute un perso (clé de assets/sprites/<clé>) ; mid = hauteur du centre du corps (auto)"""
        from .sprites import sheet
        sh = sheet(key)
        a = self.D.actor(name or key, key, x, y, face, mid=mid if mid is not None else sh.stand_h * 0.48)
        a.visible = visible
        a.kit_over = {}
        a.moves = {}
        self.cast[name or key] = a
        return a

    def __getitem__(self, k):
        return self.cast[k]

    def set_kit(self, a, **roles):
        """impose des animations pour des rôles : S.set_kit(E, hurt='r9_1', down=['r15_9'], run='r3_0-7')"""
        a.kit_over.update(roles)

    def role(self, a, role):
        """-> spécification d'animation (nom, id, liste d'ids) ou (spec, index) pour un rôle"""
        v = a.kit_over.get(role)
        if v is not None: return v
        v = a.sh.cat.first(*KIT_VOCAB.get(role, (role,)))
        if v is not None: return v
        fb = KIT_FALLBACK.get(role)
        k = (a.char, role)
        if k not in self._warned:
            self._warned.add(k)
            print(f'  [kit] {a.char}: pas d\'animation pour « {role} » ' + (f'-> {fb} (à corriger : S.set_kit)' if fb else '-> image debout'))
        return self.role(a, fb) if fb else a.sh.cat.stand_id

    def kit(self, a):
        return dict(scheme=SCHEME.get(a.char, 'white'), hw=a.sh.hw, head=a.sh.head)

    def _play_role(self, a, role, pose=False, k=0, **kw):
        spec = self.role(a, role)
        if isinstance(spec, tuple): spec, k = spec; pose = True
        if pose: a.pose(spec, k, air=kw.get('air'))
        else: a.play(spec, **kw)

    # ---------------------------------------------------------------- coups (définitions)
    def define_move(self, a, name, anim=None, contact=None, fps=None, reach='auto', hy='auto', power=2, smear='auto', snd='kick',
                    scheme=None, end=None, overlap=2.0):
        """définit un coup pour un perso. anim = nom du catalogue ou ids (déclarés alors comme animation « name »).
        contact = index de l'image qui touche (par défaut : « impact » du catalogue). reach/hy 'auto' = mesurés sur l'image
        d'impact (point le plus en avant) -> le moteur place l'attaquant pour que le coup touche AU PIXEL (overlap px)."""
        cat = a.sh.cat
        if anim is None: anim = name
        if not (isinstance(anim, str) and cat.has(anim)):
            cat.define(name, anim, fps=fps or 20, impact=contact, categorie='attaque')
            anim = name
        an = cat.anim(anim)
        if contact is None: contact = an.get('contact')
        if contact is None: raise ValueError(f'{a.char}.{name}: image d\'impact inconnue (contact=…)')
        a.moves[name] = dict(anim=anim, fps=fps or an.get('fps') or 20, contact=int(contact), reach=reach, hy=hy, power=power,
                             smear=smear, snd=snd, scheme=scheme, end=end, overlap=overlap)
        return a.moves[name]

    def move_def(self, a, name):
        m = a.moves.get(name)
        if m is None:
            an = a.sh.anims.get(name)
            if an is None or an.get('contact') is None:
                raise KeyError(f'{a.char}: coup « {name} » inconnu (catalogue sans impact) -> S.define_move(...)')
            snd = 'punch' if any(s in name for s in ('poing', 'punch', 'uppercut', 'direct')) else 'kick'
            m = self.define_move(a, name, snd=snd)
        return m

    # ---------------------------------------------------------------- son
    def snd(self, group, vol=1.0, at=None, rate=1.0, delay=0, pan=None):
        files = SND.get(group)
        if files:
            i = self._si.get(group, 0); self._si[group] = i + 1
            name = files[i % len(files)]
        else:
            name = group             # résolu au mixage (engine/audio.py)
        self.D.sfx(name, vol, at=at, rate=rate, delay=delay, pan=pan)

    def blip(self, who, vol=0.9, delay=0, pick=None):
        """petite voix du perso au début d'une réplique (en alternance ; pick = index ou nom de fichier imposé).
        Le silence de tête du fichier est sauté : le son démarre à l'image même du sous-titre (image D.f + delay)."""
        vs = voice_files(who)
        if not vs: return None
        if isinstance(pick, str): name = pick
        else:
            i = self._si.get('v_' + who, 0) if pick is None else int(pick)
            self._si['v_' + who] = i + 1
            name = vs[i % len(vs)]
        return self.D.sfx(name, vol, delay=delay, start=voice_onset(name))

    # ---------------------------------------------------------------- états de base
    def idle(self, a, guard=False, breathe=False):
        """perso immobile = image fixe (première image de idle/garde). breathe=True : boucle seulement si boucle « propre »."""
        a.rot = 0.0; a.air = False; a.sx = a.sy = 1.0
        role = 'guard' if guard else 'idle'
        spec = self.role(a, role)
        k = 0
        if isinstance(spec, tuple): spec, k = spec
        an = a.sh.anim(spec)
        if breathe and an.get('loop') == 'loop' and len(an['frames']) > 1: a.play(spec, air=False)
        else: a.pose(spec, k, air=False)

    def dusty(self, a, dur, every=3, k='dust_s', back=6, scale=1.0):
        D = self.D
        def g():
            for i in range(dur):
                if i % every == 0 and a.y < 2:
                    D.fx('puff', 10 if k == 'dust_s' else 12, x=a.x - a.face * back, y=0, kind=k, flip=a.face > 0, scale=scale, vx=-a.face * 0.6)
                yield 1
        return D.go(g(), 'fx')

    def dash(self, a, x, dur=None, speed=15.0, e='lin', dust=True, anim=None, trail=None, snd=True):
        D = self.D
        dist = abs(x - a.x)
        if dist < 1: return
        if dur is None: dur = max(2, int(round(dist / speed)))
        a.face = sgn(x - a.x); a.rot = 0; a.air = False
        if anim: a.play(anim, fps=26, loop='loop')
        else: self._play_role(a, 'run', fps=26, loop='loop')
        if snd: self.snd('whoosh_m', 0.5, at=a)
        if dust: self.dusty(a, dur)
        if trail: D.fx('trail', dur + 6, 'under', attach=a, off=(0, a.mid), len=9, w=7, scheme=trail, alpha=0.7)
        yield from D.move(a, x=x, dur=dur, e=e)

    def skid(self, a, dist, dur=12, face=None):
        """glisse en arrière (à l'opposé de là où il regarde) de dist px en freinant"""
        D = self.D
        if face is not None: a.face = face
        a.rot = 0; a.air = False
        self._play_role(a, 'skid', pose=True)
        self.snd('skid', 0.6, at=a)
        self.dusty(a, dur, 2, 'skid', back=-8)
        yield from D.move(a, dx=-a.face * dist, dur=dur, e='out3')

    def hop(self, a, x=None, y=0.0, dur=14, h=34.0, anim=None, land=True, spin=False):
        D = self.D
        if x is not None and abs(x - a.x) > 1 and not spin: a.face = sgn(x - a.x)
        if spin: self._play_role(a, 'ball', fps=30, loop='loop', air=True)
        elif anim: a.play(anim)
        else: self._play_role(a, 'jump', fps=16, loop='once')
        self.snd('whoosh_s', 0.5, at=a)
        yield from D.move(a, x=x if x is not None else a.x, y=y, dur=dur, e='lin', arc=h)
        if land and y <= 0.5:
            self.land_fx(a)
            a.air = False; a.rot = 0
            self._play_role(a, 'land', fps=18, loop='once', air=False)

    def land_fx(self, a, big=False, snd=True):
        D = self.D
        kk = 'dust_m' if not big else 'dust_l'
        D.fx('puff', 14, x=a.x + 6, y=0, kind=kk, vx=0.8)
        D.fx('puff', 14, x=a.x - 6, y=0, kind=kk, flip=True, vx=-0.8)
        D.fx('ring', 9, 'under', x=a.x, y=0, r0=5, r1=38 if not big else 64, width=2.0)
        if snd: self.snd('land', 0.7 if not big else 1.0, at=a)
        if big: D.cam.shake(10, 7)

    def crash(self, x, power=1.0, decal='crater'):
        """gros impact au sol en x (monde)"""
        D = self.D
        D.fx('puff', 20, x=x + 12, y=0, kind='dust_l', vx=1.2); D.fx('puff', 20, x=x - 12, y=0, kind='dust_l', flip=True, vx=-1.2)
        D.fx('puff', 18, x=x, y=2, kind='dust_xl' if power > 1.2 else 'dust_l', scale=1.0)
        D.fx('ring', 12, 'under', x=x, y=0, r0=8, r1=90 * power, width=3.5)
        D.fx('debris', 30, x=x, y=3, n=int(12 * power), speed=6.5 * power ** 0.5, pal='rock', spread=150)
        D.fx('debris', 26, x=x, y=3, n=int(8 * power), speed=5.0, pal='grass', spread=160)
        if decal: D.decal(decal, x, 2, 22 * power)
        D.cam.shake(20 * power, 12); D.cam.punch(0.06)
        self.snd('smash', 1.0, at=x); self.snd('boom', 0.7, at=x)

    def boom(self, x, y, size=1.0, scorch=True, snd='explosion', shake=True):
        D = self.D
        s = size
        D.flash(5, alpha=min(0.9, 0.45 * s))
        D.fx('puff', 12, x=x, y=y - 12 * s, kind='fire_l' if s < 1.6 else 'fire_xl', scale=s if s < 1.6 else s * 0.7)
        for i, (ox, oy, dl) in enumerate([(-16, 4, 2), (15, -2, 3), (2, 16, 4), (-8, -10, 5)]):
            D.fx('puff', 11, x=x + ox * s, y=y + oy * s - 8 * s, kind='fire_m', scale=s, delay=dl, flip=i % 2 == 0)
        D.fx('puff', 30, x=x - 6 * s, y=y - 6 * s, kind='smoke_l', scale=s * 1.1, delay=5, vy=0.5)
        D.fx('puff', 30, x=x + 12 * s, y=y - 2 * s, kind='smoke_l', scale=s * 0.9, delay=8, vy=0.6, flip=True)
        D.fx('sparks', 16, x=x, y=y, n=int(20 * s), speed=8 * s ** 0.5, scheme='fire')
        D.fx('hit', 7, x=x, y=y, r=18 * s, scheme='fire', streaks=14)
        D.fx('debris', 34, x=x, y=max(2, y), n=int(12 * s), speed=7 * s ** 0.5, pal='rock', spread=170)
        if y < 30 * s:
            D.fx('ring', 14, 'under', x=x, y=0, r0=10, r1=110 * s, width=4)
            if scorch: D.decal('scorch', x, 4, 30 * s)
        if shake: D.cam.shake(24 * s, 16); D.cam.punch(0.08)
        if snd: self.snd(snd, 1.0, at=x)

    # ---------------------------------------------------------------- coups
    def smear(self, A, m, scheme=None, cx=None, cy=None, reach=None):
        sm = m.get('smear')
        if sm is None: return
        if sm == 'auto':
            r = max(10.0, (reach or 18) * 0.95)
            sm = (r, max(5.0, r * 0.38), -62, 22, 0, (cy - A.y) if cy is not None else A.mid)
        r, w, a0, a1, ox, oy = sm
        self.D.fx('smear', 5, x=A.x + A.face * ox, y=A.y + oy, r=r, w=w, a0=a0, a1=a1, scheme=scheme or m.get('scheme') or self.kit(A)['scheme'], face=A.face)

    def impact(self, A, V, x, y, power=2, scheme=None, ang=None, quiet=False, cu=False):
        """effets au contact ; renvoie le nombre d'images d'arrêt sur image conseillé"""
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
            D.fx('sparks', 10, x=x, y=y, n=8, speed=5, scheme=scheme, ang=ang, spread=160)
            cam.punch(0.06); cam.shake(9, 6)
            if not quiet: self.snd('hit_m', 0.95, at=x)
            hs = 3
        elif power == 3:
            D.fx('hit', 7, x=x, y=y, r=17 if not cu else 8, scheme=scheme, ang=ang, streaks=12)
            D.fx('sparks', 13, x=x, y=y, n=16, speed=7 if not cu else 4, scheme=scheme, ang=ang, spread=170)
            D.fx('ring', 9, x=x, y=y, r0=5, r1=46 if not cu else 24, flat=1.0, width=2.5 if not cu else 1.2)
            D.flash(4, alpha=0.38 if not cu else 0.25)
            cam.punch(0.13); cam.shake(17, 10); cam.kick(2.2 * (1 if (A is None or A.face > 0) else -1))
            D.zoomblur(x, y, 0.05, 3)
            if not quiet: self.snd('hit_h', 1.0, at=x); self.snd('boom_low', 0.5, at=x)
            hs = 5
        else:
            D.fx('hit', 8, x=x, y=y, r=24 if not cu else 10, scheme=scheme, ang=ang, streaks=18)
            D.fx('sparks', 16, x=x, y=y, n=26, speed=9 if not cu else 5, scheme=scheme, ang=ang, spread=180)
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
        """images d'impact noir/blanc (générateur, 2 images par défaut)"""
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

    def impact_cu(self, A, V, x, y, dur=7, z=15, pal='orange', roll=None):
        """gros plan d'impact : coupe sur le point de contact, fond de vitesse coloré, puis retour à la caméra d'avant"""
        D = self.D; cam = D.cam
        st = cam.__dict__.copy(); st['tw'] = dict(cam.tw); st['targets'] = list(cam.targets); st['shakes'] = []
        old_bg = D.bg
        d = A.face if A is not None else 1
        D.bg = dict(kind='streak', pal=pal, ang=0 if d > 0 else 180, speed=140, seed=5)
        cam.cut(cx=x - d * 4, cy=y, z=z, roll=roll if roll is not None else -4 * d, hc=y, auto_hc=False)
        cam.to(dur, 'out', z=z * 1.12)
        D.fx('lines_r', dur, 'screen', x=x, y=y, n=56, inner=0.42, alpha=0.8)
        yield dur
        D.bg = old_bg
        cam.__dict__.update(st)
        if cam.mode == 'follow' and cam.targets: cam.cx, cam.cy, cam.z = cam._target()
        cam.cut_now = True

    def hurt_pose(self, V):
        V.rot = 0; V.air = False
        self._play_role(V, 'hurt', pose=True)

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

    def launch(self, V, d, vx=7.0, vy=5.5, g=0.55, spin=0.0, bounce=True, down_t=14, then='getup', floor=0.0, on_land=None, tilt=14.0):
        """projeté en l'air dans la direction d (+1 droite / -1 gauche). Par défaut pas de rotation continue (un sprite
        tourné tête en bas = « perso à l'envers ») : léger basculement `tilt` (degrés) ; la culbute doit venir des images
        « projete » du catalogue. spin (degrés/image) reste possible, le garde-fou rotation prévient au-delà de 60°."""
        D = self.D
        V.air = True
        self._play_role(V, 'air', fps=16, loop='once', air=True)
        V.rot = d * tilt * (1 if V.face == d else -1) if not spin else V.rot
        yield from D.fly(V, d * vx, vy, g=g, spin=-d * spin, floor=floor)
        if on_land: on_land()
        if then == 'feet':            # retombe sur ses pieds et glisse
            V.rot = 0; V.air = False
            self.land_fx(V)
            V.face = -d
            yield from self.skid(V, min(40.0, vx * 3.0), 9)
            self.idle(V, guard=True)
            return
        self.land_fx(V, big=True)
        self.snd('body', 0.9, at=V)
        if bounce:
            V.rot = 0.0
            yield from D.fly(V, d * vx * 0.45, max(2.5, abs(vy) * 0.42), g=g, spin=-d * spin * 0.8, floor=floor)
            self.land_fx(V)
            self.snd('body', 0.6, at=V)
        V.rot = 0; V.air = False
        self._play_role(V, 'down', pose=True)
        self.dusty(V, 8, 2, 'skid', back=0)
        yield from D.move(V, dx=d * 12, dur=8, e='out3')
        if then is None: return
        yield down_t
        if then == 'getup':
            self._play_role(V, 'getup', fps=12, loop='once', air=False)
            yield 8
            self.idle(V, guard=True)

    def spike(self, V, x=None, speed=16.0, d=0, power=1.3):
        """enfoncé dans le sol"""
        D = self.D
        V.air = True
        self._play_role(V, 'air', fps=18, loop='once', air=True)
        n = max(1, int(V.y / speed))
        tx = x if x is not None else V.x + d * n * speed * 0.5
        x0, y0 = V.x, V.y
        for i in range(1, n + 1):
            u = i / n
            V.x = x0 + (tx - x0) * u; V.y = y0 * (1 - u)
            yield 1
        V.y = 0; V.rot = 0; V.air = False
        self.crash(V.x, power)
        self._play_role(V, 'down', pose=True)

    def contact_point(self, A, V, m):
        """(x où A doit se placer, point d'impact x, y) pour que l'image d'impact de A touche V au pixel"""
        an = A.sh.anim(m['anim'])
        gk = an['frames'][m['contact']]
        air = A.air if an.get('ancre') is None else an.get('ancre') == 'centre'
        if m['reach'] == 'auto' or m['hy'] == 'auto':
            lr, lh = A.sh.lead_point(gk, an['faces'], air)
        reach = lr if m['reach'] == 'auto' else m['reach']
        hy = lh if m['hy'] == 'auto' else m['hy']
        ext = None
        if V is not None:
            side_world = -A.face                              # A est de ce côté de V
            ext = V.sh.extent_toward(V.gk, V.faces, V.air, A.y + hy - V.y, side_world * V.face)
            if ext is None: ext = V.sh.hw
        ov = m.get('overlap', 2.0)
        tx = (V.x - A.face * (reach + ext - ov)) if V is not None else A.x
        hx = tx + A.face * (reach - ov / 2)
        return tx, hx, A.y + hy, reach

    def contact_px(self, A, gkA, facesA, airA, V):
        """garde-fou contact : nombre de pixels où le masque de A (image gkA) recouvre celui de V (image actuelle)"""
        import numpy as np
        def wm(a, gk, faces, air):
            fr = a.sh.frame(gk, faces, air)
            k = a.sh.scale                                         # masque ramené à la grille du monde (échelle de la famille)
            m = fr.mask()
            if a.face < 0: m = m[:, ::-1]; x0 = a.x - (fr.w - fr.ax) * k
            else: x0 = a.x - fr.ax * k
            if abs(k - 1.0) > 1e-3:
                import cv2
                m = cv2.resize(m.astype(np.uint8), (max(1, int(round(fr.w * k))), max(1, int(round(fr.h * k)))), interpolation=cv2.INTER_NEAREST) > 0
            return m, int(round(x0)), int(round(a.y + fr.ay * k))     # colonne gauche, ligne du haut (y monde vers le haut)
        ma, xa, ya = wm(A, gkA, facesA, airA)
        mv, xv, yv = wm(V, V.gk, V.faces, V.air)
        x0, x1 = max(xa, xv), min(xa + ma.shape[1], xv + mv.shape[1])
        yt, yb = min(ya, yv), max(ya - ma.shape[0], yv - mv.shape[0])
        if x1 <= x0 or yt <= yb: return 0
        sa = ma[ya - yt:ya - yb, x0 - xa:x1 - xa]; sv = mv[yv - yt:yv - yb, x0 - xv:x1 - xv]
        return int(np.count_nonzero(sa & sv))

    def strike(self, A, V, mv, res='hit', power=None, kb=None, cancel=0, hs=None, slide_in=True, scheme=None, reach_adj=0.0, cu=None):
        """A fait le coup mv sur V. res : 'hit' | 'block' | 'whiff'. kb : réaction (None = selon la puissance).
        cancel : images de récupération gardées (0 = toutes, <0 = aucune). cu : dict -> gros plan d'impact (impact_cu)."""
        D = self.D
        m = self.move_def(A, mv)
        if V is not None: A.look(V)
        fps = m['fps']
        A.rot = 0
        A.play(m['anim'], fps=fps, loop='once')
        pre = max(1, int(round(m['contact'] * FPS / fps)))
        self.snd('whoosh_s' if (power or m['power']) <= 1 else 'whoosh_m', 0.55, at=A)
        tx, hx, hy, reach = self.contact_point(A, V, m)
        tx += -A.face * reach_adj
        if V is not None and slide_in:
            if abs(tx - A.x) > 70: tx = A.x + sgn(tx - A.x) * 70
            if abs(tx - A.x) > 0.5:
                yield from D.move(A, x=tx, dur=pre, e='in')
            else:
                yield pre
        else:
            yield pre
        A.t = float(m['contact']); A._set()          # l'image d'impact est bien celle affichée pendant l'arrêt sur image
        hx = A.x + A.face * (reach - m.get('overlap', 2.0) / 2)
        self.smear(A, m, scheme, cy=hy, reach=reach)
        pw = power if power is not None else m['power']
        d = A.face
        if V is not None and res in ('hit', 'block'):
            an = A.sh.anim(m['anim'])
            n = self.contact_px(A, an['frames'][m['contact']], an['faces'], A.air, V)
            if n == 0:
                print(f'  [garde-fou contact] image {D.f}: {A.char}.{mv} ne touche pas {V.char} (0 px en commun)')
            D.mark(f'contact_{A.char}_{mv}_{D.f}')
        if res == 'hit' and V is not None:
            hsf = self.impact(A, V, hx, hy, pw, scheme or m.get('scheme'), ang=0 if d > 0 else 180, cu=bool(cu))
            if m['snd']: self.snd(m['snd'], 0.7, at=A)
            self.hurt_pose(V)
            V.look(A)
            if pw >= 4:
                yield from self.kw_frames(hx, hy, 2)
                A.t = float(m['contact']); A._set()
            yield from D.hitstop(hs if hs is not None else hsf)
            if cu: yield from self.impact_cu(A, V, hx, hy, **cu)
            self.react(V, d, pw, kb)
        elif res == 'block' and V is not None:
            D.fx('hit', 5, x=hx, y=hy, r=7 + 2 * pw, scheme='white', streaks=6)
            D.fx('sparks', 9, x=hx, y=hy, n=6 + 3 * pw, speed=4.5, scheme='white')
            D.cam.shake(4 + 3 * pw, 5)
            self.snd('block', 0.85, at=V)
            V.jit = 1.0 + 0.5 * pw
            yield from D.hitstop(1 if pw < 3 else 3)
            D.go(D.move(V, dx=d * (4 + 4 * pw), dur=6, e='out3'))
        post = int(round((A.nframes() - 1 - m['contact']) * FPS / fps))
        if m.get('end') is not None: post = int(round((m['end'] - m['contact']) * FPS / fps))
        if cancel < 0: post = 0
        elif cancel > 0: post = min(post, cancel)
        if post > 0: yield post

    def act(self, a, gen):
        """lance une tâche de mouvement pour un perso en annulant la précédente"""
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
            return self.act(V, self.launch(V, d, kb.get('vx', 7.5), kb.get('vy', 5.5), kb.get('g', 0.55), kb.get('spin', 0.0), kb.get('bounce', True), kb.get('down_t', 14), kb.get('then', 'getup'), on_land=kb.get('on_land'), tilt=kb.get('tilt', 14.0)))
        if kind == 'up':
            def up():
                V.air = True
                self._play_role(V, 'air', fps=16, loop='once', air=True)
                yield from D.fly(V, d * kb.get('vx', 1.5), kb.get('vy', 11), g=kb.get('g', 0.55), spin=-d * kb.get('spin', 0.0), maxf=kb.get('frames', 40))
            return self.act(V, up())
        return None

    def clash(self, A, B, x=None, y=None, power=3, push=44, schemes=None, snd=True, hs=None):
        """choc : les deux se percutent en x (ils doivent déjà être collés) ; éclat, puis chacun glisse en arrière"""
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
        """déplacement instantané avec une traînée"""
        D = self.D
        y = a.y if y is None else y
        sc = scheme or self.kit(a)['scheme']
        D.fx('streak', 6, x=a.x, y=a.y + a.mid, x2=x, y2=y + a.mid, w=5, scheme=sc)
        if snd: self.snd('whoosh_m', 0.6, at=a)
        a.warp(x, y)

    # ---------------------------------------------------------------- caméra
    def closeup(self, a, dur, z=18.0, part='face', roll=0.0, dx=0.0, dy=0.0, push=1.07, lines=None, restore=True, bg=None, hc=None, flare=None):
        """gros plan (générateur) : coupe sur le visage / le corps / les pieds / le poing, léger zoom, puis retour"""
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
        """bandes noires cinéma (letterbox) qui entrent / sortent"""
        D = self.D
        v0 = D.post.get('letterbox', 0.0); v1 = 1.0 if on else 0.0
        def g():
            for i in range(1, dur + 1):
                D.post['letterbox'] = v0 + (v1 - v0) * ease(i / dur, 'io')
                yield 1
        D.go(g(), 'fx')

    # ---------------------------------------------------------------- dialogues
    def reading_time(self, text, per_char=0.041, base=0.82, min_f=40):
        """durée d'affichage (images), mesurée dans ses vidéos (analysis/ref_serveur.md §2.1) : 0,82 s + 0,041 s par
        caractère (≈ 16,5 caractères/s), au moins 1,33 s (40 images)"""
        return max(min_f, int(round(FPS * (base + per_char * len(text)))))

    def sub(self, who, text, dur=None, pos='bas', blip=True, size=None, delay=0, voice=None, **kw):
        """sous-titre « Nom: texte » (non bloquant) ; renvoie l'élément d'interface. Le sous-titre et sa petite voix
        partent À LA MÊME IMAGE (D.f + delay) ; il remplace à cette image le sous-titre précédent au même endroit.
        pos = 'bas' (gros plans, défaut) | 'haut' (plans larges) | 'cri' (1 ligne, très gros) ; size = taille de police imposée
        (sinon ui.SUB_PRESETS) ; voice = index ou fichier de la petite voix ; kw -> ui.subtitle (cap, x, name, fill,
        stroke_fill, fade_out)."""
        D = self.D
        dur = dur or self.reading_time(text)
        t0 = D.f + int(delay)
        for u in D.uis:                       # la réplique suivante REMPLACE la précédente à l'image même (pas de chevauchement)
            if u['kind'] == 'subtitle' and u['p'].get('pos', 'bas') == pos and u['t0'] < t0 and (u['dur'] is None or u['t0'] + u['dur'] > t0):
                u['dur'] = t0 - u['t0']
        if blip: self.blip(who, delay=delay, pick=voice)
        p = dict(who=who, text=text, pos=pos, **kw)
        if size: p['size'] = size
        return D.ui('subtitle', dur, delay=delay, **p)

    def say(self, who, text, hold=None, pos='bas', blip=True, box=False, side=None, cps=1.7):
        """réplique bloquante. Par défaut : sous-titre dans le style de l'utilisateur. box=True : boîte avec portrait."""
        D = self.D
        if not box:
            dur = hold if hold is not None else self.reading_time(text)
            self.sub(who, text, dur, pos, blip)
            yield dur
            return
        side = side or ('right' if who in ('metallix', 'unknown') else 'left')
        u = D.ui('dialog', who=who, text=text, shown=0, side=side, out=None)
        if blip: self.blip(who)
        n = len(text)
        i = 0
        while u['p']['shown'] < n:
            i += 1
            u['p']['shown'] = min(n, int(i * cps))
            yield 1
        yield hold if hold is not None else 20
        for k in range(4, 0, -1):
            u['p']['out'] = k - 1
            yield 1
        D.ui_off(u)

    # ---------------------------------------------------------------- auras, ambiance
    def aura(self, a, scheme, dur, h=None, w=None, power=1.0, bolts=False):
        D = self.D
        hh = h or a.sh.stand_h * 1.5; ww = w or a.sh.stand_w * 0.85
        sch_ = {'gold': 'gold_aura', 'fire': 'fire_aura'}.get(scheme, scheme)
        e1 = D.fx('aura', dur, 'under', attach=a, scheme=sch_, h=hh, w=ww, power=power, fadein=5, fadeout=6)
        e2 = D.fx('aura', dur, 'over', attach=a, scheme=sch_, h=hh * 0.8, w=ww * 0.8, power=power * (0.05 if scheme in ('gold', 'fire') else 0.12), fadein=5, fadeout=6)
        es = [e1, e2]
        if bolts: es.append(D.fx('bolt', dur, 'over', attach=a, off=(0, a.mid), r=hh * 0.6, n=2 if dur > 200 else 3, scheme=scheme))
        return es

    def stop(self, es, fade=6):
        for e in es: self.D.stop_fx(e, fade)


    # ---------------------------------------------------------------- lumière : contour lumineux, noyau, yeux
    def rim(self, a, color='#cfe6ff', amt=0.75, light=(-1.0, 0.6), width=1, halo=0.35, halo_px=0.9, halo_color=None,
            keep_outline=False):
        """CONTOUR LUMINEUX (rim light) : les pixels du bord côté lumière s'éclaircissent vers `color` (net, en pixels de
        planche) + halo doux autour. light = direction D'OÙ vient la lumière (monde : x droite, y haut ; None = tout autour).
        Metallix au crépuscule : bleu-blanc '#cfe6ff', lumière du ciel derrière lui. S.rim(a, None) l'enlève.
        keep_outline=True : le trait de contour sombre n'est jamais éclairci (la lumière tombe sur le premier pixel coloré
        derrière lui) : à utiliser pour les persos « contour noir » (en gros plan, le trait resterait sinon gris mauve)."""
        a.rim = None if color is None else dict(color=color, amt=amt, light=light, width=int(width), halo=halo, halo_px=halo_px,
                                                halo_color=halo_color, keep_outline=bool(keep_outline))

    def _light_task(self, a, attr, values, keep=None):
        """anime a.<attr>['amt'] sur une liste de valeurs (une par image) ; tâche 'fx' (continue pendant l'arrêt sur image)"""
        D = self.D
        old = getattr(a, '_t_' + attr, None)
        if old is not None: old.alive = False
        base = dict(getattr(a, attr) or {})
        def g():
            for v in values:
                d = dict(getattr(a, attr) or base); d['amt'] = max(0.0, float(v)); setattr(a, attr, d)
                yield 1
            if keep is not None:
                d = dict(getattr(a, attr) or base); d['amt'] = keep; setattr(a, attr, d)
        t = D.go(g(), 'fx'); setattr(a, '_t_' + attr, t)
        return t

    def core(self, a, amt=1.0, dur=6, color='#ff2a1a', r=4.0, spill=0.35):
        """LUEUR DU NOYAU (ancrée au torse image par image : sprites.core_point) : monte vers amt en dur images et y reste"""
        cur = (a.core or {}).get('amt', 0.0)
        a.core = dict(amt=cur, color=color, r=r, spill=spill)
        return self._light_task(a, 'core', [cur + (amt - cur) * ease(i / max(1, dur), 'io') for i in range(1, dur + 1)], keep=amt)

    def core_pulse(self, a, n=1, period=24, peak=1.0, base=0.12, color='#ff2a1a', r=4.0):
        """le noyau PULSE n fois (montée rapide, descente lente) puis reste à `base`"""
        a.core = dict(amt=base, color=color, r=r, spill=0.35)
        vals = []
        for k in range(n):
            for i in range(period):
                u = i / period
                vals.append(base + (peak - base) * (math.sin(math.pi * min(1.0, u / 0.3)) if u < 0.15 else (1 - (u - 0.15) / 0.85) ** 1.6))
        return self._light_task(a, 'core', vals, keep=base)

    def core_blip(self, a, dur=5, peak=1.0, color='#ff2a1a', r=4.0):
        """le noyau s'allume une fraction de seconde (à chaque coup reçu : il COPIE) puis s'éteint"""
        base = (a.core or {}).get('amt', 0.0)
        a.core = dict(amt=base, color=color, r=r, spill=0.4)
        vals = [peak] * 2 + [base + (peak - base) * (1 - i / max(1, dur - 2)) for i in range(1, dur - 1)]
        return self._light_task(a, 'core', vals, keep=base)

    def eyes(self, a, amt=1.0, dur=8, color='#ff2a1a', r=1.6, streak=0.0):
        """lueur des yeux (petites composantes rouges au-dessus du noyau) ; streak > 0 : traînée horizontale (reflet)"""
        cur = (a.eyes or {}).get('amt', 0.0)
        a.eyes = dict(amt=cur, color=color, r=r, streak=streak)
        return self._light_task(a, 'eyes', [cur + (amt - cur) * ease(i / max(1, dur), 'out') for i in range(1, dur + 1)], keep=amt)

    # ---------------------------------------------------------------- effets de la scène d'essai
    def homing_lock(self, target, dur=18, r=None, scheme='blue', snd=None):
        """VISEUR BLEU de la homing attack (Evan seulement) qui claque sur la cible, attaché à son torse"""
        e = self.D.fx('homing_lock', dur, 'over', attach=target, off=(0.0, target.mid), r=r or max(9.0, target.sh.stand_h * 0.38), scheme=scheme)
        if snd: self.snd(snd, 0.8, at=target, delay=3)
        return e

    def spear(self, a, dur=60, palm='lead', up=9.0, ang=0.0, ang_to=None, turn=None, length=46.0, w=4.2, form=14, scheme='chaos', snd=None,
              style='vector', px=None):
        """LANCE D'ÉNERGIE rouge et noire qui se forme au-dessus de la paume de `a` (copie de la lance du chaos).
        palm = (x, y) monde, ou 'lead' (point le plus en avant de l'image affichée = la main tendue) ; le talon de la lance flotte
        `up` unités au-dessus de la paume ; ang/ang_to (deg monde) : elle pivote autour du talon pour viser entre turn=(t0, t1).
        style='pixel' : version PIXEL ART (effet `spear_px` : gros pixels de la taille de ceux de `a`, contour, scintillement ;
        `w` = demi-largeur max, conseillé 1.5-2 ; `up` conseillé 0 : elle sort de la main) ; 'vector' : l'ancienne lance lisse."""
        if palm == 'lead':
            lr, lh = a.sh.lead_point(a.gk, a.faces, a.air)
            palm = (a.x + a.face * lr, a.y + lh)
        if style == 'pixel':
            p = dict(x=palm[0], y=palm[1] + up, ang=ang, len=length, w=w, form=form, palm=palm, scheme=scheme, fadeout=4,
                     px=px if px is not None else a.sh.scale * 1.0)
            if ang_to is not None: p['ang_to'] = ang_to; p['turn'] = turn or (form, form + 10)
            if snd: self.snd(snd, 0.9, at=a)
            return self.D.fx('spear_px', dur, 'over', **p)
        p = dict(x=palm[0], y=palm[1] + up, anchor='back', ang=ang, len=length, w=w, form=form, palm=palm, scheme=scheme, fadeout=4)
        if ang_to is not None: p['ang_to'] = ang_to; p['turn'] = turn or (form, form + 10)
        if snd: self.snd(snd, 0.9, at=a)
        return self.D.fx('spear', dur, 'over', **p)

    def thrusters(self, a, dur, power=1.0, ang=None, size=0.42, fadein=3, fadeout=5, snd=None):
        """FLAMMES DES PROPULSEURS (images de la planche : effet catalogue « flammes_propulseur ») sur les bouts des semelles
        de l'image affichée, à l'opposé du mouvement (ang imposé sinon ; immobile : vers le bas). Derrière le perso."""
        p = dict(power=power, size=size, fadein=fadein, fadeout=fadeout)
        if ang is not None: p['ang'] = ang
        if snd: self.snd(snd, 0.7, at=a)
        return self.D.fx('thruster', dur, 'under', attach=a, **p)

    # ---------------------------------------------------------------- interface « Discord »
    def members(self, n, dur=None, **kw):
        """COMPTEUR « MEMBRES : n » en haut à droite ; renvoie l'élément (S.members_set(e, 8) pour le faire chuter)"""
        return self.D.ui('members', dur, n=n, **kw)

    def members_set(self, e, n):
        """change le nombre affiché (l'ancien défile vers le haut, le nouveau clignote en rouge)"""
        p = e['p']
        p['prev'] = p['n']; p['n'] = n; p['t_change'] = self.D.f - e['t0']
        p.pop('t', None)

    def notify(self, who, text, dur=90, role=None, title=None, slot=0, snd=None, **kw):
        """NOTIFICATION en haut à droite (avatar rond, nom couleur du rôle, pastille de rôle, message)"""
        if snd: self.snd(snd, 0.6)
        return self.D.ui('notify', dur, who=who, text=text, role=role, title=title, slot=slot, **kw)

    # ---------------------------------------------------------------- vue scanner v2
    def scan(self, n, target=None, who=None, label=None, lock_at=10, reticle=True, start=(-330.0, 170.0), card=None,
             msg=None, copy=None, roles=None, roles_label=None, tint=1.0, contrast=1.0, glitch_at=(), max_s=2.0,
             visor=True, wave=True, gauge=True, radar=True, roles_size=None):
        """VUE SCANNER de Metallix pendant n images (tâche 'fx', écrit D.post['hud'] avec v=2).
        target : acteur visé (le réticule part de `start` (px écran par rapport à la cible), dérive, file vers elle avec un
        petit dépassement et se cale ; à lock_at commence le verrouillage : petit cadre qui clignote, puis grand cadre qui
        « pop » en glissant vers le bord, avatar de `who` dedans).
        card = dict(threat='MENACE : NÉGLIGEABLE', t0=lock_at+10, name=, role=, glitch=0) -> FICHE à côté du cadre.
        msg  = dict(text='ANALYSE', mode='analyse'|'plain'|'type'|'glitch', then='AUCUNE DONNÉE', t_switch=, t0=0).
        copy = dict(label='VITESSE DU PROPRIÉTAIRE', who='evan', t0=0, fill=16) -> « DONNÉE COPIÉE ».
        roles = [(clé, 'copie'|'cible'|'')] + roles_label ; glitch_at = images (relatives) où l'image saute ;
        roles / roles_label peuvent être des fonctions de i (image relative) : compteur qui bascule (« COPIES 2/8 » ->
        « 3/8 » au moment de la copie) ; roles_size = taille de police de la légende (défaut 74, réduite pour tenir) ;
        tint 0 = image en couleurs + interface rouge seulement. Garde-fou : plus de max_s secondes -> avertissement."""
        D = self.D
        if n > max_s * FPS:
            print(f'  [garde-fou rouge] image {D.f} : vue scanner de {n / FPS:.1f} s (> {max_s:.1f} s conseillées ; jamais plus de 4,5 s)')
        who = who or (target.char if target is not None else None)
        z, om = 0.45, 0.42
        wd = om * math.sqrt(1 - z * z)
        t_go = max(1, lock_at - 9)

        def ret_off(i):
            ox, oy = start
            if i < t_go: return ox + 2.6 * i, oy - 3.0 * i           # dérive lente
            x0, y0 = ox + 2.6 * t_go, oy - 3.0 * t_go
            tau = i - t_go
            k = math.exp(-z * om * tau) * (math.cos(wd * tau) + z * om / wd * math.sin(wd * tau))
            return x0 * k, y0 * k

        def frame_hud(i):
                hd = dict(v=2, amt=1.0, tint=tint, contrast=contrast, visor=visor, wave=wave, gauge=gauge, radar=radar)
                if target is not None:
                    tx, ty = target.x, target.y + target.mid
                    if reticle:
                        ox, oy = ret_off(i)
                        hd['reticle'] = dict(x=tx, y=ty, ox=ox, oy=oy)
                    if i == lock_at or side[0] is None:     # côté du glissement du cadre, fixé au verrouillage
                        side[0] = 1 if (tx - D.cam.cx) >= 0 else -1
                    if i >= lock_at:
                        hd['locks'] = [dict(x=tx, y=ty, t=i - lock_at, who=who, label=label, side=side[0])]
                if card is not None:
                    c = dict(card); c['t'] = i - c.pop('t0', lock_at + 10)
                    c.setdefault('who', who); c.setdefault('near', 0)
                    if c['t'] == 0 and target is not None and 'slot' not in card and slot[0] is None:
                        # place de la fiche choisie UNE fois (à son apparition), d'après la géométrie écran de ce moment
                        from .camera import Cam
                        from . import ui as _ui
                        cm = Cam(*D.cam.tup()); sx_, sy_ = cm.w2s(tx, ty)
                        L = dict(side=side[0])
                        w_, h_ = _ui.card_size(c)
                        slot[0] = _ui.card_place(w_, h_, _ui.lock_box(sx_, sy_, L)[0], _ui.target_box(sx_, sy_, L), side[0])[0]
                    if slot[0] is not None: c.setdefault('slot', slot[0])
                    if c['t'] >= 0: hd['card'] = c
                if msg is not None:
                    m = dict(msg); m['t'] = i - m.pop('t0', 0)
                    if m['t'] >= 0: hd['msg'] = m
                if copy is not None:
                    c = dict(copy); c['t'] = i - c.pop('t0', 0)
                    if c['t'] >= 0: hd['copy'] = c
                if roles:
                    hd['roles'] = roles(i) if callable(roles) else roles
                    hd['roles_label'] = roles_label(i) if callable(roles_label) else roles_label
                    if roles_size: hd['roles_size'] = roles_size
                if i in glitch_at: D.glitch(2, 0.9)
                D.post['hud'] = hd; mine[0] = hd

        mine = [None]; side = [None]; slot = [None]

        def g():                     # l'image 0 est posée tout de suite (sinon la vue arrive une image après la coupe)
            for i in range(1, n):
                if D.post.get('hud') is not mine[0]: return       # une autre vue scanner a pris la main
                frame_hud(i)
                yield 1
            if D.post.get('hud') is mine[0]: D.post.pop('hud', None)
        frame_hud(0)
        return D.go(g(), 'fx')


# -------------------------------------------------------------------- aides (fondus de fumée, de décor, vue scanner)
def smoke_to(S, dens, dur, pal=None):
    """fumée plein écran : densité vers `dens` (0..1) en `dur` images"""
    D = S.D
    v0 = (D.post.get('smoke') or {}).get('dens', 0.0)
    def g():
        for i in range(1, dur + 1):
            v = v0 + (dens - v0) * ease(i / dur, 'io')
            if v <= 0.004: D.post.pop('smoke', None)
            else:
                d = dict(dens=v)
                if pal: d['pal'] = pal
                D.post['smoke'] = d
            yield 1
    D.go(g(), 'fx')


def mix_to(S, variant, amt, dur):
    """fondu du décor vers une autre variante (ex. 'storm') jusqu'à amt (0..1)"""
    D = S.D
    cur = D.bg.get('mix')
    v0 = cur[1] if cur and cur[0] == variant else 0.0
    def g():
        for i in range(1, dur + 1):
            b = dict(D.bg); b['mix'] = (variant, v0 + (amt - v0) * ease(i / dur, 'io')); D.bg = b
            yield 1
    D.go(g(), 'fx')


def hud_track(S, n, targets, msg=None, prog=None, amt=1.0):
    """vue scanner (rouge, lignes, viseurs) pendant n images.
    targets : [(acteur, étiquette, verrouillage 0..1 ou fonction(i), statut texte ou fonction(i))] ; msg/prog : valeur ou fonction(i)"""
    D = S.D
    def g():
        for i in range(n):
            tg = []
            for (a, label, lock, status) in targets:
                lk = lock(i) if callable(lock) else lock
                st = status(i) if callable(status) else status
                tg.append((a.x, a.y + a.mid, label, lk, st))
            D.post['hud'] = dict(amt=amt, targets=tg, msg=msg(i) if callable(msg) else msg, prog=prog(i) if callable(prog) else prog)
            yield 1
        D.post.pop('hud', None)
    D.go(g(), 'fx')
