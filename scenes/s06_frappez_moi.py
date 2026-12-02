"""SCÈNE 6 « Frappez-moi » (6:40 -> 9:00 dans la structure) — refaite EN ENTIER avec le rythme exigé par l'utilisateur
(« c'est lent, on se fait chier, les chorégraphies manquent de testostérone »).

  python3 -I scenes/s06_frappez_moi.py            construit, mixe, rend out/film/s06.mp4 (+ timeline, crédits)
  python3 -I scenes/s06_frappez_moi.py build      construction + timeline + mesures de rythme seulement (rapide)
  python3 -I scenes/s06_frappez_moi.py png 300 …  images de contrôle pleine taille (work/s06/controle/)
  python3 -I scenes/s06_frappez_moi.py son        re-mixage + re-multiplexage (images inchangées)

Déroulé (fiche §4 sc. 6 + story/scene_essai.md pour la fin) : #général (Metallix « Frappez-moi. ») -> Ashura (rafale de
téléportations, lance du chaos copiée, cinq lances renvoyées, il traverse la fenêtre) -> la cour au crépuscule -> Luna (combo
enflammé, tornade de feu copiée, son feu renvoyé) -> Erzo (rafale, « AUCUNE DONNÉE », revers, pilier) -> Evan (duel de
vitesse, homing attacks en chaîne, encastré dans la tour) -> « VITESSE DU PROPRIÉTAIRE » copiée -> écran partagé -> le combo
de Metallix avec SES coups -> « Merci pour la vitesse. » -> Ink : « Il copie ce qui le touche. Un par un. » -> la lance.

Rythme : tous les coups sont posés sur la grille de la musique (« Space Boss Battle Theme (Orbital Colossus) », Matthew Pablo,
CC-BY 3.0, 163,98 BPM) : image du temps b du film = round(b x 10,977). Passage utilisé : à partir du temps 48 du morceau
(17,603 s), si bien que la RELANCE du morceau (temps 64) tombe sur le premier coup d'Ashura (temps 16 du film).
Un moteur de rafale (fight / hit) enchaîne les coups : contact au pixel à l'image d'impact (placement par recherche sur les
images réellement affichées), arrêt sur image court, teinte de la victime, recul, le coup suivant démarre pendant la fin du
précédent. Les deux camps attaquent, parent, esquivent.
"""
import os, sys, json, math, subprocess, pickle
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine.director import Director, FPS, ease
from engine.moves import Stage
from engine.camera import Cam
from engine.gfx import W, H, hexc
from engine import decor_ecole as de, paths, sprites, ui

OUT = os.path.join(paths.OUT, 'film')
WORK = os.path.join(ROOT, 'work', 's06')
MUSIC = os.path.join(ROOT, 'assets', 'music', 'libres', '05_bataille_epique', 'orbital_colossus_space_boss_battle.mp3')
BPM = 163.98
PER = 60.0 / BPM
PH = 0.040
MO_BEAT = 48
MO = PH + MO_BEAT * PER            # 17,603 s : début du passage utilisé


def F(b):
    """temps b du film (b = 0 au début ; b entier = temps, .5 = croche, .25 = double croche) -> image"""
    return int(round(b * PER * FPS))


B_END = 316.0                      # coupe au noir (temps fort de la musique)
F_NOIR = F(B_END)
N = F_NOIR + 24                    # + 0,8 s de noir (la queue de l'accent)

# ------------------------------------------------------------------------------------------- géographie (cour)
X_MET = 45.0
X_LUNA, D_LUNA = -15.0, 160.0
X_ASH, D_ASH = -250.0, 40.0
X_DARKY, D_DARKY = -290.0, 70.0
X_HAN, D_HAN = -335.0, 95.0
X_ERZO = -72.0
X_EVAN, D_EVAN = -125.0, 80.0
X_PIL = -200.0
TOUR_MX = 30.0

GRADE_BG = dict(sat=1.22, con=1.55, mul=(0.74, 0.71, 0.74), curve=0.5, pivot=0.5, shadows=(16, -2, 0), highlights=(-12, 14, 22),
                floor=(0.5, 0.72, (30, 8, 18)))
GRADE_POST = dict(sat=1.0, mul=(1.16, 1.16, 1.16), curve=0.45, pivot=0.5)
RIM_CHAUD = dict(color='#ffc070', amt=0.6, light=(0.45, 1.0), width=1, halo=0.16, keep_outline=True)
MV = 'assets/sfx/voix/metallix/metallix_grave_0{}.wav'

TL = dict(scene=6, titre='Frappez-moi', plans=[], coupes=[], impacts=[], repliques=[], sons=[], musique={}, avertissements=[],
          esquives=[])
CAT_SFX = {}


def load_sfx_catalogs():
    for dp, dn, fn in os.walk(paths.SFX):
        if '_raw' in dp: continue
        if 'catalog.json' in fn:
            try:
                items = json.load(open(os.path.join(dp, 'catalog.json'), encoding='utf-8'))
            except Exception:
                continue
            if not isinstance(items, list): continue
            for it in items:
                f = it.get('fichier')
                if f: CAT_SFX[os.path.splitext(f)[0]] = it


# sons des coups (noms vérifiés contre les catalog.json au moment de la construction)
SND_HIT = {
    'leger': ['combat/coups/coup_leger_fouette_0{}'.format(i) for i in range(1, 10)],
    'lourd': ['combat/coups/coup_poing_lourd_0{}'.format(i) for i in range(1, 8)],
    'tres_lourd': ['combat/coups/coup_poing_tres_lourd_0{}'.format(i) for i in (2, 3, 4)],
    'clank': ['combat/metal/metal_clank_{:02d}'.format(i) for i in range(1, 11)],
    'masse': ['combat/metal/metal_masse_0{}'.format(i) for i in (1, 2, 3, 4)],
    'sourd': ['combat/metal/metal_sourd_0{}'.format(i) for i in (5, 6, 7)],
    'choc': ['combat/metal/metal_choc_0{}'.format(i) for i in range(1, 6)],
    'claque': ['combat/coups/claque_0{}'.format(i) for i in range(1, 10)],
    'cuir': ['combat/coups/coup_lourd_cuir_0{}'.format(i) for i in range(1, 5)],
    'whoosh': ['combat/whoosh/whoosh_rapide_0{}'.format(i) for i in range(1, 6)],
    'whoosh_m': ['combat/whoosh/whoosh_moyen_{:02d}'.format(i) for i in range(1, 13)],
    'whoosh_l': ['combat/whoosh/whoosh_lourd_{:02d}'.format(i) for i in range(1, 12)],
}


def build():
    load_sfx_catalogs()
    D = Director(N)
    S = Stage(D)
    cam = D.cam
    E = S.add('evan', x=X_EVAN, face=1)
    K = S.add('erzo', x=X_ERZO, face=1)
    M = S.add('metallix', x=X_MET, face=-1)
    L = S.add('luna', x=-90, face=1)
    A = S.add('ashura', x=X_ASH, face=1)
    DK = S.add('darky', x=X_DARKY, face=1)
    I = S.add('ink', x=0.0, face=1)
    HN = S.add('hanane', x=X_HAN, face=1)
    SA = S.add('sasaki', x=-360.0, face=1)
    ALL = [E, K, M, L, A, DK, I, HN, SA]
    M.z = 1
    for a in ALL: a.visible = False

    # ------------------------------------------------------------------ outils (repris de scenes/essai.py)
    def show(*acts):
        for a in ALL: a.visible = a in acts

    def now(gen, cat='act'):
        t = D.go(gen, cat)
        try:
            v = next(gen); t.wait = max(0, int(v or 1) - 1)
        except StopIteration:
            t.alive = False
        return t

    def freeze(n):
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    def at(b):
        """attend le temps b de la musique (erreur si la construction est en retard)"""
        yield from D.until(frame=F(b))

    dec = {'cour': [], 'tour': [], 'facade': []}
    VIEW = ['cour']

    def set_view(vue, lum='crepuscule', **kw):
        D.bg = de.bg(vue, lum, **kw)
        D.bg['grade'] = (dict(GRADE_BG) if vue not in ('facade', 'plongee') else
                         dict(GRADE_BG, mul=(0.64, 0.60, 0.65), con=1.65, floor=(0.6, 0.5, (30, 8, 18))) if vue == 'facade' else
                         dict(GRADE_BG, mul=(0.68, 0.64, 0.68), floor=(0.45, 0.5, (34, 10, 22))))
        D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.65
        if vue == 'plongee': D.post['bloom_gain'] = 0.18
        else: D.post.pop('bloom_gain', None)
        VIEW[0] = vue
        key = 'tour' if vue == 'tour' else ('cour' if vue in ('cour', 'plongee') else 'facade')
        D.decals = tuple(dec[key]) if vue != 'facade' else ()

    def decal(vue, kind, u, v=0.0, r=30.0):
        D.seed += 1
        dec[vue].append((kind, round(float(u), 1), round(float(v), 1), round(float(r), 1), D.seed))
        if VIEW[0] == vue or (vue == 'cour' and VIEW[0] == 'plongee'): D.decals = tuple(dec[vue])

    IMP = [None]
    SI = {}

    def pick(group):
        i = SI.get(group, 0); SI[group] = i + 1
        lst = SND_HIT[group]
        return lst[(i * 7 + 3) % len(lst)]

    def sfx(name, vol=1.0, f=None, at=None, pan=None, align=True, imp=False, tag=None, **kw):
        """bruitage réel (fichier listé dans un catalog.json) ; align : transitoire calé sur l'image f ; imp : couche du coup
        courant. Garde-fou : un son marqué « a_eviter » est refusé."""
        if not os.path.splitext(name)[1] and name not in CAT_SFX and not name.startswith('voix/'):
            raise KeyError(f'son hors catalogue : {name}')
        if CAT_SFX.get(name, {}).get('a_eviter'):
            raise ValueError(f'son à éviter : {name}')
        f = D.f if f is None else f
        off = 0.0
        e = CAT_SFX.get(name)
        if align and e and e.get('impact_s'): off = float(e['impact_s']) * FPS
        ev = D.sfx(name, vol, at=at, pan=pan, delay=(f - D.f) - off, **kw)
        if imp and IMP[0] is not None: ev['imp'] = IMP[0]
        if tag: ev['tag'] = tag
        return ev

    def sub(who, text, voice=None, pos='bas', dur=None, f_end=None, delay=0, **kw):
        d = dur or S.reading_time(text)
        if f_end is not None: d = min(d, f_end - (D.f + delay))
        u = S.sub(who, text, d, pos=pos, voice=voice, delay=delay, **kw)
        TL['repliques'].append(dict(image=D.f + delay, temps_s=round((D.f + delay) / FPS, 3), perso=who, texte=text, voix=voice,
                                    duree_images=d, duree_lecture_images=S.reading_time(text), position=pos))
        return u

    def U():
        return H / (cam.z * cam.zmul)

    CUT = ['']
    cur_plan = [0]

    def cut(label, val, cx, cy, z, hc=None, roll=0.0, auto_hc=False, keep=()):
        for e in D.fxs:
            if e in keep or e.get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in ALL: a.trail_n = 0
        cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=auto_hc)
        cam.jx = cam.jy = 0.0
        CUT[0] = label
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=cur_plan[0], sous_plan=label, valeur=val, z=round(z, 2)))

    def plan(n, titre=''):
        cur_plan[0] = n
        TL['plans'].append(dict(plan=n, debut=D.f, debut_s=round(D.f / FPS, 3), titre=titre))
        cam.offx = cam.offy = 0.0; cam.roll = 0.0; cam.jx = cam.jy = 0.0
        D.post.pop('hud', None)

    def hitfx(Vic, hx, hy, power, scheme, ang):
        u = U()
        r = {1: 0.05, 2: 0.066, 3: 0.085, 4: 0.105}[power] * u
        D.fx('hit', 4 + power, 'under', x=hx, y=hy, r=r, scheme=scheme, ang=ang, n=11, streaks=4 + 3 * power)
        D.fx('sparks', 8 + 2 * power, 'over', x=hx, y=hy, n=5 + 4 * power, speed=(0.010 + 0.004 * power) * u, scheme=scheme,
             ang=ang, spread=60, g=0.0012 * u)
        if power >= 3:
            D.fx('ring', 7 + power, 'under', x=hx, y=hy, r0=0.02 * u, r1=(0.10 + 0.035 * power) * u, flat=1.0, width=2.0, alpha=0.75)
            D.fx('flash', 2, 'screen', delay=1 if power == 3 else 3, color=(255, 255, 255), alpha=0.22)
        if power >= 4:
            D.fx('hit', 8, 'under', delay=3, x=hx, y=hy, r=r * 1.5, scheme=scheme, ang=ang, n=9, streaks=10)
            D.fx('lines_r', 8, 'screen', delay=3, x=hx, y=hy, n=56, inner=0.34, alpha=0.65, fadeout=5)
        cam.shake({1: 10, 2: 22, 3: 38, 4: 60}[power], {1: 5, 2: 7, 3: 9, 4: 13}[power])
        cam.punch({1: 0.0, 2: 0.05, 3: 0.09, 4: 0.13}[power])
        Vic.jit = 0.6 + 0.5 * power

    def dust(x, y, kind='dust_m', **kw):
        sc = kw.pop('scale', 1.0) * min(1.0, 7.0 / (cam.z * cam.zmul))
        return D.fx('puff', kw.pop('dur', 16), kw.pop('layer', 'over'), x=x, y=y, kind=kind, scale=sc, **kw)

    def nb_frames(x, y, ang=0.0, big=1.0):
        """2 images d'impact noir et blanc juste APRÈS l'image de contact"""
        def g():
            yield 1
            c = Cam(*cam.tup())
            sx, sy = c.w2s(x, y)
            d_ = math.cos(math.radians(ang))
            D.impact(1, bg='#000000', fg='#ffffff',
                     under=[('jag', 2, dict(sx=sx + d_ * 90, sy=sy, r=430 * big, n=13, rin=0.22, color=(255, 255, 255), ax=1.35, ay=0.8, rot=0.3))])
            yield 1
            D.impact(1, bg='#ffffff', fg='#000000',
                     under=[('jag', 2, dict(sx=sx + d_ * 60, sy=sy, r=300 * big, n=17, rin=0.5, color=(0, 0, 0), ax=1.2, ay=0.85))],
                     over=[('lines_r', 2, dict(sx=sx, sy=sy, n=64, inner=0.2, alpha=1.0, color=(0, 0, 0), thick=1.3))])
            yield 1
        now(g(), 'fx')
        TL.setdefault('images_nb', []).append(D.f + 1)

    WHITE = []

    def white(n=1, delay=0):
        """image blanche plein écran (garde-fou : au plus une toutes les 3 s)"""
        f0 = D.f + delay
        if WHITE and f0 - WHITE[-1] < 90:
            return None
        WHITE.append(f0)
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    TINT = {'W': dict(sil=(247, 253, 253)), 'r': dict(mul=(0.78, 0.78, 0.78), add=(6, 4, 48)), 'q': dict(mul=(0.88, 0.88, 0.88), add=(3, 2, 26))}

    def tint(V, seq='qWrq'):
        def g():
            for c in seq:
                t_ = TINT[c]; V.sil = t_.get('sil'); V.mul = t_.get('mul'); V.add = t_.get('add')
                yield 1
            V.sil = None; V.mul = None; V.add = None
        now(g(), 'fx')

    def path(a, pts, e='lin', cat='act'):
        def g():
            for (f0, x0, y0), (f1, x1, y1) in zip(pts[:-1], pts[1:]):
                n = max(1, int(f1 - f0))
                for i in range(1, n + 1):
                    u = ease(i / n, e)
                    a.x = x0 + (x1 - x0) * u; a.y = y0 + (y1 - y0) * u
                    yield 1
        return now(g(), cat)

    def arc_path(a, f0, f1, p0, p1, h, e='lin', cat='act'):
        def g():
            n = max(1, f1 - f0)
            for i in range(1, n + 1):
                u = ease(i / n, e)
                a.x = p0[0] + (p1[0] - p0[0]) * u
                a.y = p0[1] + (p1[1] - p0[1]) * u + h * 4 * u * (1 - u)
                yield 1
        return now(g(), cat)

    def frames_at(a, anim, keys, air=None, cat='act'):
        an = a.sh.anim(anim)
        for (_, k) in keys:
            gk = an['frames'][k]
            if gk in a.sh.cat.avoid:
                raise ValueError(f'frames_at : {a.char}.{anim}[{k}] = {gk} est « à éviter » ({a.sh.cat.avoid[gk]})')

        def g():
            a.play(anim, fps=0, loop='once', air=air)
            last = D.f
            for (f, k) in keys:
                if f > last: yield f - last
                last = f
                if D.f > f + 1: continue
                a.t = float(k); a._set()
            yield 1
        old_t = getattr(a, '_fa_task', None)
        if old_t is not None: old_t.alive = False
        a._fa_task = now(g(), cat)
        return a._fa_task

    def emitter(dur, every, fn):
        def g():
            for i in range(dur):
                if i % every == 0: fn(i)
                yield 1
        return now(g(), 'fx')

    def handheld(dur, amp=5.0, seed=3):
        r = np.random.default_rng(seed)
        ph = r.random(6) * 6.28

        def g():
            for i in range(dur):
                t = i / FPS
                cam.jx = amp * (0.65 * math.sin(2 * math.pi * 2.2 * t + ph[0]) + 0.35 * math.sin(2 * math.pi * 3.1 * t + ph[1]))
                cam.jy = amp * 0.6 * (0.6 * math.sin(2 * math.pi * 1.9 * t + ph[2]) + 0.4 * math.sin(2 * math.pi * 2.9 * t + ph[3]))
                yield 1
            cam.jx = cam.jy = 0.0
        return now(g(), 'fx')

    def bbox(a):
        fr = a.sh.frame(a.gk, a.faces, a.air)
        k = a.sh.scale
        xs = sorted([a.x + a.face * (0 - fr.ax) * k * a.sx, a.x + a.face * (fr.w - fr.ax) * k * a.sx])
        return xs[0], xs[1], a.y + (fr.ay - fr.h) * k * a.sy, a.y + fr.ay * k * a.sy

    def frame_on(a, z, sx=0.5, eye=0.33, eye_k=0.78):
        x0, x1, y0, y1 = bbox(a)
        ey = y0 + (y1 - y0) * eye_k
        return a.x - (sx - 0.5) * W / z, ey - (0.5 - eye) * H / z

    def gap_px(Att, Vic):
        return S.contact_px(Att, Att.gk, Att.faces, Att.air, Vic)

    def head_point(a):
        fr = a.sh.frame(a.gk, a.faces, a.air); m = fr.rgba[..., 3] > 0; k = a.sh.scale
        ys, xs = np.where(m)
        top = ys.min(); sel = ys <= top + max(2, (ys.max() - top) // 5)
        hx = (xs[sel].mean() + 0.5 - fr.ax) * k
        return a.x + a.face * hx, a.y + (fr.ay - top) * k

    def eye_of(a):
        fr = a.sh.frame(a.gk, a.faces, a.air); px = fr.rgba.astype(int); k = a.sh.scale
        al = px[..., 3] > 0
        ys0 = np.where(al)[0]; top, bot = ys0.min(), ys0.max()
        band = np.zeros_like(al); band[top + int((bot - top) * 0.12):top + max(3, int((bot - top) * 0.45))] = True
        m = al & band & (((px[..., 0] > 170) & (px[..., 1] > 140) & (px[..., 2] < 110)) |
                         ((px[..., 1] > 120) & (px[..., 1] > px[..., 0] + 40) & (px[..., 1] > px[..., 2] + 40)))
        ys, xs = np.where(m)
        if len(xs) == 0:
            hx_, hy_ = head_point(a); return hx_, hy_ - 6.0
        return a.x + a.face * (xs.mean() + 0.5 - fr.ax) * k, a.y + (fr.ay - ys.mean() - 0.5) * k

    def smoke_column(x, y, dur, every=7, kind='smoke_m', scale=0.7, vy=0.35, d=0.0):
        return emitter(dur, every, lambda i: D.fx('puff', 34, 'under', x=x + (i % 3 - 1) * 3, y=y, d=d, kind=kind, scale=scale, vx=0.12, vy=vy, alpha=0.45, flip=(i // every) % 2 == 0))

    def setp(a, spec):
        """pose fixe : nom de pose / d'animation, (animation, k), ou id brut"""
        if spec is None: return
        if isinstance(spec, tuple): a.pose(spec[0], k=spec[1])
        elif isinstance(spec, str) and len(spec) > 1 and spec[0] == 'r' and spec[1].isdigit() and '_' in spec: a.raw(spec)
        else: a.pose(spec)

    # ------------------------------------------------------------------ éclairage des persos
    S.rim(M, '#cfe6ff', amt=0.85, light=(1.0, 0.7), width=1, halo=0.4)
    for a_ in (E, K, L, A, DK, I, HN, SA):
        S.rim(a_, **RIM_CHAUD)
    for a_, mv in ((M, 'revers_de_main_de_face'), (E, 'coup_de_pied_haut'), (E, 'homing_attack'), (K, 'grand_direct')):
        S.define_move(a_, mv, overlap=3.0)
    S.define_move(E, 'coup_de_pied_visage', anim='coup_de_pied_haut', contact=3, fps=15, overlap=3.0)
    S.define_move(E, 'glissade_tacle', anim='glissade_tacle', contact=2, fps=15, overlap=3.0)

    # ------------------------------------------------------------------ MOTEUR DE RAFALE
    READY = {'evan': 'neutre_profil', 'erzo': 'neutre_garde_profil', 'metallix': 'garde', 'luna': 'en_garde',
             'ashura': ('garde', 1)}
    HURT = {'evan': ('touche_tombe_assis_sonne', 0), 'erzo': 'douleur_encaisse', 'luna': 'touche', 'ashura': ('touche', 0),
            'metallix': 'recule_en_fente'}
    BLOCK = {'metallix': 'garde', 'ashura': ('coup_bloque_recul', 0)}
    HS = {1: 2, 2: 3, 3: 4, 4: 7}
    DIST = {'hurt': {1: 3, 2: 6, 3: 10, 4: 16}, 'block': {1: 2, 2: 3, 3: 6, 4: 9}, 'absorb': {1: 0.5, 2: 1.5, 3: 4, 4: 8},
            'none': {1: 0, 2: 0, 3: 0, 4: 0}}
    SCH = {'evan': 'blue', 'erzo': 'white', 'ashura': 'red', 'luna': 'fire', 'metallix': 'red'}
    ready_of = {}

    def rdy(a, spec=None):
        if spec is not None: ready_of[a.char] = spec
        setp(a, ready_of.get(a.char, READY.get(a.char)))

    def place_rel(Att, Vic, mv, ay, side, lo=3, far=90.0):
        """décalage Att.x - Vic.x où l'image d'impact de mv touche Vic AU PIXEL (premier recouvrement >= lo px, en
        s'approchant de loin par pas de 0,25 unité), mesuré sur l'image ACTUELLE de Vic (sa pose à l'impact)"""
        Att.face = -side; Att.y = ay
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim']); gk = an['frames'][m['contact']]
        air = (an.get('ancre') == 'centre')
        x0 = Att.x
        best = None
        for k in range(int(far * 4)):
            Att.x = Vic.x + side * (far - k * 0.25)
            if S.contact_px(Att, gk, an['faces'], air, Vic) >= lo:
                best = Att.x - Vic.x; break
        Att.x = x0
        return best if best is not None else side * 10.0

    def snd_for(Att, Vic, p, r):
        """couches sonores d'un contact (vrais enregistrements) selon la puissance et la réaction"""
        out = []
        if r == 'block':
            out += [(pick('claque'), 0.7), (pick('choc') if Vic is M else pick('cuir'), 0.55 + 0.1 * p)]
        elif Vic is M:                                    # un héros frappe le métal
            out += [(pick('leger') if p <= 2 else pick('lourd') if p == 3 else pick('tres_lourd'), 0.75 + 0.08 * p),
                    (pick('clank') if p <= 3 else pick('masse'), 0.5 + 0.12 * p)]
        else:                                             # Metallix (ou un tir) frappe un héros
            out += [(pick('lourd') if p <= 3 else pick('tres_lourd'), 0.8 + 0.06 * p), (pick('sourd'), 0.45 + 0.08 * p)]
        return out

    def record(Att, Vic, mv, p, r, n_px, note='', kind='coup'):
        IMP[0] = (len(TL['impacts']), p)
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), temps_morceau_s=round(MO + D.f / FPS, 3),
                                  attaquant=Att.char, cible=Vic.char, coup=mv, reaction=r, contact_px=int(n_px), puissance=p,
                                  plan=cur_plan[0], sous_plan=CUT[0], type=kind, note=note))

    def H_(a, mv=None, b=0.0, v=None, p=2, r='hurt', **kw):
        """une étape de rafale : a frappe v avec mv, contact au temps b"""
        return dict(a=a, mv=mv, b=b, v=v, p=p, r=r, **kw)

    def run_step(st, nxt, state):
        Att, Vic = st['a'], st['v']; mv = st['mv']; p = st['p']; r = st['r']
        fi = F(st['b']) + st.get('df', 0)
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim']); frs = an['frames']; c = m['contact']
        air = (an.get('ancre') == 'centre')
        free = state.get('free', D.f)
        ant = st.get('ant') or max(1, min(7, 2 * c + 2, fi - free))
        t0 = fi - ant
        if D.f < t0: yield t0 - D.f
        if st.get('pre'): st['pre']()
        side = st.get('side') or (1 if Att.x >= Vic.x else -1)
        Att.face = -side
        ay = st.get('y', Att.y if air else 0.0)
        whiff = (r == 'whiff')
        if not whiff and st.get('turn', True): Vic.face = side
        vimp = st.get('vpose') or (None if r in ('absorb', 'none') else BLOCK.get(Vic.char) if r == 'block' else HURT.get(Vic.char))
        save_gk = (Vic.gk, Vic.anim, Vic.t, Vic.air, Vic.faces, Vic.frames, Vic.loop, Vic.fps)
        if vimp is not None: setp(Vic, vimp)
        if whiff:
            rel = st.get('rel', side * 14.0)
        else:
            rel = place_rel(Att, Vic, mv, ay, side, lo=st.get('lo', 3))
        if vimp is not None:                              # pendant l'élan, la victime garde sa pose d'avant
            Vic.gk, Vic.anim, Vic.t, Vic.air, Vic.faces, Vic.frames, Vic.loop, Vic.fps = save_gk
        if st.get('vpre') is not None: setp(Vic, st['vpre'])
        off0 = Att.x - Vic.x
        if st.get('frm') is not None: off0 = side * abs(st['frm'])
        if side * off0 < side * rel + 1.0: off0 = rel + side * 4.0
        y0 = Att.y
        Att.play(m['anim'], fps=0, loop='once', air=air)
        for i in range(ant):
            u = (i + 1) / float(ant + 1)
            k = min(max(0, c - 1), int(u * c + 0.5)) if c > 0 else 0
            Att.t = float(k); Att._set()
            Att.face = -side
            Att.x = Vic.x + off0 + (rel - off0) * ease(u, st.get('e', 'in'))
            Att.y = y0 + (ay - y0) * ease(u, 'out')
            if not whiff:
                kk = 0
                while gap_px(Att, Vic) > 0 and kk < 160:
                    Att.x += side * 0.5; kk += 1
            if i == ant - 2 and st.get('snd_pre', True):
                sfx(pick('whoosh') if p <= 2 else pick('whoosh_m'), 0.35 + 0.06 * p, at=Att)
            yield 1
        # ------------------------------------------------ image d'impact
        if st.get('on_hit_pre'): st['on_hit_pre']()
        if vimp is not None and not whiff: setp(Vic, vimp)
        Att.t = float(c); Att._set(); Att.face = -side
        Att.x = Vic.x + rel; Att.y = ay
        lr, lh = Att.sh.lead_point(Att.gk, Att.faces, Att.air)
        hx = Att.x + Att.face * (lr - 1.0); hy = Att.y + lh
        sch = st.get('scheme', SCH.get(Att.char, 'white'))
        ang = st.get('ang', 0 if Att.face > 0 else 180)
        if whiff:
            if st.get('dodge'): st['dodge']()
            D.fx('smear', 5, 'over', x=hx - Att.face * 4, y=hy, r=12, w=4, a0=-50, a1=40, scheme=sch, face=Att.face, alpha=0.7)
            sfx(pick('whoosh_m'), 0.6, at=Att)
            TL['esquives'].append(dict(image=D.f, attaquant=Att.char, cible=Vic.char, coup=mv))
            hs = 0
        else:
            n_px = S.contact_px(Att, frs[c], an['faces'], air, Vic)
            if n_px == 0:
                msg = f'[garde-fou contact] image {D.f}: {Att.char}.{mv} ne touche pas {Vic.char}'
                print('  ' + msg); TL['avertissements'].append(msg)
            if n_px > 40:
                msg = f'[garde-fou contact] image {D.f}: {Att.char}.{mv} recouvre {Vic.char} de {n_px} px'
                print('  ' + msg); TL['avertissements'].append(msg)
            record(Att, Vic, mv, p, r, n_px, st.get('note', ''))
            if r == 'block':
                u_ = U()
                D.fx('sparks', 10, 'over', x=hx, y=hy, n=14, speed=0.02 * u_, scheme='gold', ang=ang + 180, spread=120, g=0.002 * u_)
                D.fx('hit', 4, 'under', x=hx, y=hy, r=0.05 * u_, scheme='white', ang=ang, n=9, streaks=5)
                cam.shake(14 + 6 * p, 6)
                tint(Vic, 'q')
            else:
                hitfx(Vic, hx, hy, p, sch, ang)
                tint(Vic, {1: 'q', 2: 'qWq', 3: 'qWrq', 4: 'qWrrq'}[p])
                if Vic is M: S.core_blip(M, dur=4 + p, peak=0.6 + 0.1 * p)
            if st.get('smear', True) and p >= 2:
                D.fx('smear', 4 + p // 2, 'over', x=hx - Att.face * 5, y=hy - 2, r=10 + 2 * p, w=3 + p, a0=-60, a1=30, scheme=sch,
                     face=Att.face, alpha=0.8)
            for nm, vol in snd_for(Att, Vic, p, r):
                sfx(nm, vol, at=Vic, imp=True)
            if p >= 4:
                sfx('puissance/grondements/tremblement_01', 0.35, start=3.0, dur=0.9, fi=0.02, fo=0.6, align=False, imp=True)
            hs = st.get('hs', HS[p])
            if st.get('nb'): nb_frames(hx, hy, ang, big=st.get('big', 1.0))
            if st.get('white'): white(1, delay=1)
            if hs: freeze(hs)
        if st.get('on_hit'): st['on_hit'](hx, hy)
        D.mark(f'impact_{Att.char}_{mv}_{D.f}')
        yield max(1, hs + 1)
        # ------------------------------------------------ conséquence : recul de la victime, fin du geste
        dist = st.get('dist', DIST.get(r, DIST['none'])[p] if not whiff else 0)
        rdur = st.get('rdur', 4 + (p >= 3) * 2)
        if st.get('after'):
            st['after']()
        elif dist:
            vx0 = Vic.x; dxv = -side * dist

            def rec():
                for i in range(1, rdur + 1):
                    Vic.x = vx0 + dxv * ease(i / rdur, 'out3'); yield 1
            now(rec(), 'fx')
            if dist >= 6 and not Vic.air: dust(Vic.x, 0, 'skid', vx=-side * 0.5, layer='under', dur=12)
        nf = (F(nxt['b']) + nxt.get('df', 0) - max(1, min(7, 2 * c + 2))) if nxt else None
        t_end = nf if nf is not None else D.f + st.get('tail', 2 * (len(frs) - c))
        state['free'] = D.f
        k = c + 1
        vback = D.f + st.get('vhold', 2 + (p >= 3) * 2)
        while D.f < t_end:
            if k < len(frs) and frs[k] not in Att.sh.cat.avoid:
                Att.t = float(k); Att._set(); k += 1
            if D.f >= vback and not whiff and r in ('hurt', 'block') and st.get('vafter') is None and vback >= 0:
                if not (nxt and nxt['a'] is Vic): rdy(Vic)
                vback = -1
            yield 1
        if st.get('vafter') is not None: setp(Vic, st['vafter'])
        elif not whiff and r in ('hurt', 'block') and vback >= 0 and not (nxt and nxt['a'] is Vic): rdy(Vic)
        if st.get('aafter') is not None: setp(Att, st['aafter'])
        elif k >= len(frs) and not (nxt and nxt['a'] is Att): rdy(Att)

    def fight(steps):
        """une rafale (tâche 'fx' : jamais décalée par les arrêts sur image -> les coups restent sur la grille de la musique)"""
        state = {}

        def g():
            for i, st in enumerate(steps):
                yield from run_step(st, steps[i + 1] if i + 1 < len(steps) else None, state)
        return now(g(), 'fx')

    def shot_proj(Att, Vic, f_launch, f_hit, kind, p=2, src=None, r='hurt', dist=None, note='', vafter=None, ang=None, nb=False):
        """tir (lance du chaos, boule de feu) : part de src (x, y) à f_launch, touche le corps de Vic à f_hit"""
        def g():
            if D.f < f_launch: yield f_launch - D.f
            sx0, sy0 = src() if callable(src) else src
            side = 1 if sx0 >= Vic.x else -1
            e = None
            if kind == 'lance':
                e = D.fx('spear_px', f_hit - D.f + 1, 'over', x=sx0, y=sy0, ang=0.0 if side < 0 else 180.0, len=26.0, w=1.8, form=1,
                         px=M.sh.scale, scheme='chaos', glow=1.0)
                sfx('puissance/tele/teleport_whoosh_01', 0.5, at=Vic)
            else:
                e = D.fx('orb', f_hit - D.f + 1, 'over', x=sx0, y=sy0, r=5.0, scheme='fire', alpha=0.95)
                sfx('puissance/feu/boule_de_feu_0{}'.format(1 + (f_hit % 7)), 0.55, at=Vic)
            n = max(1, f_hit - D.f)
            ty = Vic.y + Vic.sh.stand_h * 0.55
            ext = Vic.sh.hw * 0.6
            for i in range(1, n + 1):
                u = i / n
                tx = Vic.x + side * ext
                x = sx0 + (tx - sx0) * u; y = sy0 + (ty - sy0) * u
                e['p']['x'] = x; e['p']['y'] = y
                if kind == 'lance':
                    e['p']['ang'] = math.degrees(math.atan2(ty - sy0, tx - sx0)) + 180.0
                else:
                    D.fx('puff', 10, 'under', x=x, y=y, kind='fire_s', scale=0.5, alpha=0.8)
                yield 1
            hx, hy = Vic.x + side * ext, ty
            if r == 'hurt' and HURT.get(Vic.char): setp(Vic, HURT[Vic.char])
            Vic.face = side
            record(Att, Vic, kind, p, r, -1, note, kind='tir')
            hitfx(Vic, hx, hy, p, 'red' if kind == 'lance' else 'fire', ang if ang is not None else (180 if side > 0 else 0))
            tint(Vic, {1: 'q', 2: 'qWq', 3: 'qWrq', 4: 'qWrrq'}[p])
            if kind == 'feu':
                D.fx('puff', 18, 'over', x=hx, y=hy, kind='fire_m', scale=0.7, vx=-side * 0.4)
                sfx('puissance/feu/jet_de_flammes_02', 0.4, at=Vic, imp=True)
            for nm, vol in snd_for(Att, Vic, p, r):
                sfx(nm, vol, at=Vic, imp=True)
            if nb: nb_frames(hx, hy, 180 if side > 0 else 0)
            freeze(HS[p])
            yield HS[p] + 1
            d_ = dist if dist is not None else DIST['hurt'][p]
            if d_:
                vx0 = Vic.x
                for i in range(1, 6):
                    Vic.x = vx0 - side * d_ * ease(i / 5, 'out3'); yield 1
            if vafter: setp(Vic, vafter)
        return now(g(), 'fx')

    # ------------------------------------------------------------------ caméra
    def HC(z):
        return 30 if z < 16 else (20 if z < 30 else 14)

    def oy(z, cy_target):
        return cy_target - cam.cyg(z)

    def pair(A_, V_, z, cyt=None, offx=0.0, sp=0.35, label='', val='PM', do_cut=True, roll=0.0, hc=None, sz=0.3):
        """cadre deux combattants (coupe franche si do_cut) puis les suit (ressort ~3 images)"""
        if cyt is None: cyt = max(cam.cyg(z) + 4, min(20.0, 0.38 * H / z + 4))
        cx = (A_.x + V_.x) / 2 + offx
        if do_cut: cut(label, val, cx, cyt, z, hc=hc if hc is not None else HC(z), roll=roll)
        cam.follow(A_, V_, z=z, sp=sp, sz=sz, offx=offx, offy=cyt - cam.cyg(z))

    def solo(a, z, sx=0.5, eye=0.36, eye_k=0.78, label='', val='GP', hc=None, roll=0.0):
        cx, cy = frame_on(a, z, sx=sx, eye=eye, eye_k=eye_k)
        cut(label, val, cx, cy, z, hc=hc if hc is not None else HC(z), roll=roll)
        cam.free()

    def rec_overlay(dur, t0_s=0.0):
        """insert « REC » du téléphone de Sasaki : coins du viseur, point rouge qui clignote, compteur"""
        mg, ln, th = 70, 120, 8
        for (x0, y0, sxn, syn) in ((mg, mg, 1, 1), (W - mg, mg, -1, 1), (mg, H - mg, 1, -1), (W - mg, H - mg, -1, -1)):
            D.ui('panel', dur, pts=[(x0, y0), (x0 + sxn * ln, y0), (x0 + sxn * ln, y0 + syn * th), (x0 + sxn * th, y0 + syn * th),
                                    (x0 + sxn * th, y0 + syn * ln), (x0, y0 + syn * ln)], color='#f4f4f4', alpha=0.9)
        for k in range(0, dur, 16):
            n_ = min(10, dur - k)
            pts = [(150 + 22 * math.cos(a_), 150 + 22 * math.sin(a_)) for a_ in np.linspace(0, 2 * math.pi, 18)]
            D.ui('panel', n_, delay=k, pts=pts, color='#ff2020', alpha=1.0)
        for k in range(dur):
            if k % 6: continue
            s_ = int(t0_s + (D.f + k) / FPS)
            D.ui('big_text', min(6, dur - k), delay=k, text=f'REC  00:{s_:02d}', x=330, y=152, size=58, font='mono', fill='#ffffff',
                 stroke=4, stroke_fill='#000000', mode='plain', fin=1, fout=1, anchor='lm')
        handheld(dur, amp=7.0, seed=11)
        TL.setdefault('inserts_rec', []).append(dict(image=D.f, duree_images=dur))

    def music_ok():
        pass

    # ================================================================== LE FILM
    def main():
        yield from intro_ashura()
        yield from luna_round()
        yield from erzo_round()
        yield from evan_round()
        yield from fin()

    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_s06_choreo.py'), encoding='utf-8').read(), locals())
    return D, S, locals()
