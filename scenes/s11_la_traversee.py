"""SCÈNE 11 « La traversée » (story/structure.md §4) — la cour la nuit (lune bleue + projecteurs).

  python3 -I scenes/s11_la_traversee.py            construction + mixage + rendu -> out/film/s11.mp4
  python3 -I scenes/s11_la_traversee.py build      construction + timeline seulement
  python3 -I scenes/s11_la_traversee.py png 120 900 …   images de contrôle (work/s11/controle/)
  python3 -I scenes/s11_la_traversee.py planche    planche-contact 2 images/s + rafales ±4 images sur les impacts

RYTHME (exigence de l'utilisateur : « plus rapide, plus dynamique, plus de testostérone ») : chaque perso a son moment en
rafale (3-5 contacts/s), coups lourds avec arrêt court + secousse, conséquence, respiration courte (réplique, vanne) ;
puis Metallix les prend un par un (chaque coup copié, renvoyé aussitôt), « Chaos… et feu ! » copié et renvoyé sur toute la
bande, les rôles staff retirés en plein saut, la flamme de Luna qui meurt, Sasaki touche la porte : MENACE : CRITIQUE.
Sentinelles = les boules à pointes de la planche de Metallix (+ yeux rouges), ajoutées comme des applis (compteur : 7).
"""
import os, sys, json, math, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import s11_traversee as T
T.register()
from engine.director import Director, FPS, ease
from engine.moves import Stage
from engine.camera import Cam
from engine.gfx import W, H, hexc
from engine import decor_ecole as de, paths, sprites, ui, audio, render_all, rtool, kit

OUT = os.path.join(paths.OUT, 'film')
WORK = os.path.join(ROOT, 'work', 's11')
os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
MUS1 = os.path.join(ROOT, 'assets', 'music', 'libres', '05_bataille_epique', 'arclight.mp3')
MUS2 = os.path.join(ROOT, 'assets', 'music', 'libres', '03_tension_intrusion', 'perpetual_tension.mp3')

# étalonnage : réglage de scenes/essai.py (GRADE_BG / GRADE_POST), un peu moins saturé la nuit (pas de violet saturé)
GRADE_BG = dict(sat=1.08, con=1.5, mul=(0.76, 0.74, 0.72), curve=0.5, pivot=0.5, shadows=(16, -2, 0), highlights=(-12, 14, 22),
                floor=(0.5, 0.72, (30, 8, 18)))
GRADE_POST = dict(sat=1.0, mul=(1.16, 1.16, 1.16), curve=0.45, pivot=0.5)
RIM_LUNE = dict(color='#c8dcff', amt=0.55, light=(-0.6, 1.0), width=1, halo=0.14, keep_outline=True)

TL = dict(scene=11, titre='La traversée', fps=FPS, coupes=[], impacts=[], repliques=[], avertissements=[], musique={})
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


def build(N=6000):
    for k in ('coupes', 'impacts', 'repliques', 'avertissements', 'blancs'): TL[k] = []
    load_sfx_catalogs()
    D = Director(N)
    S = Stage(D)
    cam = D.cam
    E = S.add('evan', x=-260, face=1)
    K = S.add('erzo', x=-230, face=1)
    A = S.add('ashura', x=-300, face=1)
    L = S.add('luna', x=-280, face=1)
    HN = S.add('hanane', x=-320, face=1)
    SA = S.add('sasaki', x=-240, y=30, face=1)
    DM = S.add('darkymobile', x=-340, y=48, face=1)
    M = S.add('metallix', x=420, y=120, face=-1)
    HEROES = [E, K, A, L, HN, SA, DM]
    SENT = [S.add('sentinelle', x=0, y=60, face=1, name=f's{i}', visible=False) for i in range(34)]
    ALL = HEROES + [M] + SENT
    M.z = 2
    for s in SENT:
        s.play('tourne', fps=16); s.shadow = dict(flat=0.25, amt=0.6); s.bob = True; s.by = 60.0; s.z = 1
    DM.shadow = dict(flat=0.25, amt=0.7)
    S.rim(M, '#cfe6ff', amt=0.85, light=(-0.6, 1.0), width=1, halo=0.4)
    for a_ in (E, K, A, L, HN, SA, DM): S.rim(a_, **RIM_LUNE)
    for s in SENT: S.rim(s, '#cfe6ff', amt=0.5, light=(-0.6, 1.0), width=1, halo=0.2)
    STATE = dict(stop=False)
    IMP = [None]
    cur = dict(seq='')

    # ------------------------------------------------------------------ outils
    def now(gen, cat='act'):
        t = D.go(gen, cat)
        try:
            v = next(gen); t.wait = max(0, int(v or 1) - 1)
        except StopIteration:
            t.alive = False
        return t

    def freeze(n):
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    def set_view(vue, lum='nuit', **kw):
        D.bg = de.bg(vue, lum, **kw)
        D.bg['grade'] = dict(GRADE_BG)
        D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.6
        D.post.pop('hud', None)

    def sfx(name, vol=1.0, f=None, at=None, align=True, **kw):
        if name not in CAT_SFX and not name.startswith('voix/'):
            raise KeyError(f'son hors catalogue : {name}')
        if CAT_SFX.get(name, {}).get('a_eviter'):
            raise ValueError(f'son à éviter : {name}')
        f = D.f if f is None else f
        off = 0.0
        e = CAT_SFX.get(name)
        if align and e and e.get('impact_s'): off = float(e['impact_s']) * FPS
        coup = kw.pop('coup', None)
        ev = D.sfx(name, vol, at=at, delay=(f - D.f) - off, **kw)
        if coup: ev['coup'] = int(coup)
        return ev

    ROT = {}
    FAM = {}

    def pick(base, n=None, vol=1.0, **kw):
        """bruitage d'une famille numérotée (base_01, base_02 … : celles qui existent dans les catalogues), en alternance"""
        if base not in FAM:
            FAM[base] = sorted(k for k in CAT_SFX if k.startswith(base + '_') and k[len(base) + 1:].isdigit()
                               and not CAT_SFX[k].get('a_eviter'))
            if not FAM[base]: raise KeyError(f'famille de sons inconnue : {base}')
        i = ROT.get(base, 0); ROT[base] = i + 1
        return sfx(FAM[base][i % len(FAM[base])], vol, **kw)

    def sub(who, text, pos='bas', dur=None, **kw):
        d = dur or S.reading_time(text)
        n0 = len(D.audio)
        t0_ = D.f + int(kw.get('delay', 0))
        for u in D.uis:                      # une réplique coupe TOUTE réplique encore affichée (cri / bas / haut)
            if u['kind'] == 'subtitle' and u['t0'] < t0_ and (u['dur'] is None or u['t0'] + u['dur'] > t0_):
                u['dur'] = t0_ - u['t0']
        S.sub(who, text, d, pos=pos, **kw)
        for e_ in D.audio[n0:]:
            e_['voix'] = who
            if pos == 'cri': e_['cri'] = True
        TL['repliques'].append(dict(image=D.f + kw.get('delay', 0), temps_s=round((D.f + kw.get('delay', 0)) / FPS, 3), perso=who,
                                    texte=text, duree_images=d, position=pos))
        return d

    def U():
        return H / (cam.z * cam.zmul)

    def cut(label, val, cx, cy, z, hc=None, roll=0.0, auto_hc=False, keep=()):
        for e in D.fxs:
            if e in keep or e['p'].get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in ALL: a.trail_n = 0
        cam.free()
        cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=auto_hc)
        cam.offx = cam.offy = 0.0; cam.jx = cam.jy = 0.0
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), sequence=cur['seq'], plan=label, valeur=val, z=round(z, 2)))

    def bbox(a):
        fr = a.sh.frame(a.gk, a.faces, a.air); k = a.sh.scale
        xs = sorted([a.x + a.face * (0 - fr.ax) * k * a.sx, a.x + a.face * (fr.w - fr.ax) * k * a.sx])
        return xs[0], xs[1], a.y + (fr.ay - fr.h) * k * a.sy, a.y + fr.ay * k * a.sy

    def frame_on(a, z, sx=0.5, eye=0.36, eye_k=0.78):
        x0, x1, y0, y1 = bbox(a)
        ey = y0 + (y1 - y0) * eye_k
        return a.x - (sx - 0.5) * W / z, ey - (0.5 - eye) * H / z

    def gp(a, z, sx=0.5, eye=0.36, label='GP', val='GP', hc=20, eye_k=0.78):
        cx, cy = frame_on(a, z, sx, eye, eye_k)
        cut(label, val, cx, cy, z, hc=hc)
        cam.to(60, 'out', zmul=1.04)                 # jamais immobile : légère poussée

    def center(a):
        x0, x1, y0, y1 = bbox(a)
        return (x0 + x1) / 2, (y0 + y1) / 2

    def dust(x, y, kind='dust_m', **kw):
        sc = kw.pop('scale', 1.0) * min(1.0, 7.0 / (cam.z * cam.zmul))
        return D.fx('puff', kw.pop('dur', 16), kw.pop('layer', 'over'), x=x, y=y, kind=kind, scale=sc, **kw)

    LASTW = [-999]

    def white(n=1, delay=0, force=False):
        """image(s) blanche(s) plein écran : au plus une fois toutes les 3 s (règle du film), sauf force"""
        f_ = D.f + delay
        if f_ - LASTW[0] < 90: return None                      # même « force » respecte la règle des 3 s
        LASTW[0] = f_
        TL.setdefault('blancs', []).append(f_)
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    TINT = {'W': dict(sil=(247, 253, 253)), 'r': dict(mul=(0.78, 0.78, 0.78), add=(6, 4, 48)), 'q': dict(mul=(0.88, 0.88, 0.88), add=(3, 2, 26))}

    def tint(V, seq='qWrq'):
        def g():
            for c in seq:
                t_ = TINT[c]; V.sil = t_.get('sil'); V.mul = t_.get('mul'); V.add = t_.get('add')
                yield 1
            V.sil = None; V.mul = None; V.add = None
        now(g(), 'fx')

    def log_hit(att, vic, power, kind='coup', note='', npx=None):
        IMP[0] = (len(TL['impacts']), power)
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), sequence=cur['seq'], attaquant=att, cible=vic, puissance=power,
                                  type=kind, contact_px=npx, note=note))

    HALO = ((148, 224, 234), (65, 201, 235), (29, 80, 221))          # halo orange derrière la victime (#eae094 / #ebc941 / #dd501d)
    SHK = {1: (15, 4), 2: (30, 6), 3: (60, 8), 4: (180, 14)}         # secousse px@1080, images (léger / moyen / lourd / final)
    FRZ = {1: 2, 2: 4, 3: 7, 4: 9}                                    # arrêt sur image

    def hitfx(hx, hy, power, scheme, ang, V=None, d=0.0, blanc=True, metal=True):
        """effets d'un coup selon son poids (ref_combat §2.3) : étoile + traits dans le sens du coup (léger) ; + nuage (moyen) ;
        + halo orange derrière la victime, éclats dans le sens du coup, flou radial, 1 image blanche (lourd) ; + 2 images
        blanches, lignes radiales, secousse ±180 px (final)."""
        u = U()
        r = {1: 0.055, 2: 0.075, 3: 0.10, 4: 0.125}[power] * u
        D.fx('hit', 4 + power, 'under', x=hx, y=hy, r=r, scheme=scheme, ang=ang, n=11, streaks=4 + 3 * power, d=d)
        D.fx('sparks', 8 + 2 * power, 'over', x=hx, y=hy, n=5 + 4 * power, speed=(0.010 + 0.005 * power) * u, scheme=scheme,
             ang=ang, spread=50, g=0.0012 * u, d=d)
        if power >= 2:
            D.fx('puff', 6, 'over', delay=1, x=hx + math.cos(math.radians(ang)) * 0.02 * u, y=hy, kind='white_m',
                 scale=0.22 * power * min(1.0, 7.0 / (cam.z * cam.zmul)), alpha=0.85, d=d)
        if power >= 3:
            D.fx('ring', 7 + power, 'under', x=hx, y=hy, r0=0.02 * u, r1=(0.10 + 0.035 * power) * u, flat=1.0, width=2.0, alpha=0.75, d=d)
            if V is not None:
                cx_, cy_ = center(V)
                D.fx('orb', 5 + power, 'under', x=cx_, y=cy_, r=V.sh.stand_h * (0.85 if power == 3 else 1.15), scheme=HALO,
                     alpha=0.6, fadeout=3, d=d)
            D.fx('debris', 20, 'over', x=hx, y=hy, n=4 + 2 * power, speed=0.034 * u, ang=ang, spread=40,
                 pal='metal' if metal else 'rock', size=0.45, g=0.0010 * u, d=d)
            D.zoomblur(hx, hy, 0.05 if power == 3 else 0.08, 3)
            if blanc: white(1 if power == 3 else 2, delay=1, force=(power >= 4))
        if power >= 4:
            D.fx('hit', 8, 'under', delay=2, x=hx, y=hy, r=r * 1.5, scheme=scheme, ang=ang, n=9, streaks=12, d=d)
            D.fx('lines_r', 8, 'screen', delay=3, x=hx, y=hy, n=60, inner=0.3, alpha=0.65, fadeout=5)
        a_, n_ = SHK[power]
        cam.shake(a_, n_)
        if D.split2 is not None:
            for c_ in D.panels: c_.shake(a_, n_)
        cam.punch({1: 0.0, 2: 0.06, 3: 0.22, 4: 0.28}[power])
        if V is not None: V.jit = 0.6 + 0.5 * power

    def hit_snd(power, metal=True, at=None):
        """impact + (métal) + whoosh + débris pour les lourds, tous calés sur l'image d'impact ; couche « coup » du kit"""
        cp = max(2, min(4, power))
        if power <= 1: pick('combat/coups/coup_sec_leger', vol=0.7, at=at, coup=2)
        elif power == 2: pick('combat/coups/coup_poing_moyen', vol=0.85, at=at, coup=2)
        elif power == 3: pick('combat/coups/coup_poing_lourd', vol=0.95, at=at, coup=3)
        else: pick('combat/coups/coup_poing_tres_lourd', vol=1.0, at=at, coup=4)
        if metal: pick('combat/metal/metal_clank' if power < 3 else 'puissance/metal/metal_impact_lourd', vol=0.5 + 0.1 * power, at=at, coup=cp)
        if power >= 3:
            pick('combat/whoosh/whoosh_lourd', vol=0.6, at=at, f=D.f - 3, align=False)
            pick('puissance/debris/retombee_debris', vol=0.45, at=at, f=D.f + 2, align=False)
        if power >= 4:
            pick('combat/coups/coup_tres_lourd_kungfu', vol=0.9, at=at, coup=4)

    def place_contact(Att, Vic, mv, lo=3, side=None, far=110.0):
        if side is None: side = 1 if Att.x >= Vic.x else -1
        Att.face = -side
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim']); gk = an['frames'][m['contact']]
        air = Att.air if an.get('ancre') is None else an.get('ancre') == 'centre'
        x0 = Att.x
        best = None
        for k in range(int(far * 4)):
            Att.x = Vic.x + side * (far - k * 0.25)
            if S.contact_px(Att, gk, an['faces'], air, Vic) >= lo:
                best = Att.x; break
        Att.x = x0
        return best if best is not None else Vic.x + side * 12.0

    def lead_h(Att, mv):
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim']); gk = an['frames'][m['contact']]
        air = an.get('ancre') == 'centre'
        return Att.sh.lead_point(gk, an['faces'], air)

    def contact(Att, Vic, mv, power, scheme, ang=None, note='', fx=True):
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim'])
        Att.t = float(m['contact']); Att._set()
        lr, lh = Att.sh.lead_point(Att.gk, Att.faces, Att.air)
        hx = Att.x + Att.face * (lr - 1.0); hy = Att.y + lh
        n = S.contact_px(Att, an['frames'][m['contact']], an['faces'], Att.air, Vic)
        if n == 0 or n > 40:
            msg = f'[garde-fou contact] image {D.f}: {Att.name}.{mv} -> {Vic.name} : {n} px'
            print('  ' + msg); TL['avertissements'].append(msg)
        if ang is None: ang = 0 if Att.face > 0 else 180
        if fx: hitfx(hx, hy, power, scheme, ang, Vic, d=Vic.d)
        log_hit(Att.name, Vic.name, power, 'coup', f'{Att.char}.{m["anim"]} ({Att.gk})', n)
        return hx, hy

    def strike(Att, mv, Vic, power=2, scheme='white', fps=None, side=None, ang=None, fr=None, note='', kill_v=None, react=None,
               approach=18.0, e='in', snd=True, metal=True, blocked=None):
        """coup complet sur Vic : élan, l'image d'impact du catalogue touche AU PIXEL, effets, arrêt court ; renvoie (hx, hy).
        blocked = pose de garde de Vic : le coup est PARÉ (étincelles, son de parade, petite poussée)."""
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim']); ci = m['contact']
        fps = fps or an['fps'] or 14
        nb = max(1, int(round(ci * FPS / fps)))
        if side is None: side = 1 if Att.x >= Vic.x else -1
        if blocked: Vic.pose(blocked); Vic.face = side
        xt = place_contact(Att, Vic, mv, side=side)
        Att.face = -side
        if abs(Att.x - xt) > approach * 3 or abs(Att.x - xt) < 2: Att.x = xt + side * approach
        Att.play(mv, fps=fps, loop='once')
        if nb > 1: D.go(D.move(Att, x=xt, dur=nb - 1, e=e))
        if power >= 3 and not blocked: cam.punch(0.10)                    # anticipation : la caméra pousse juste avant
        if nb > 0: yield nb
        Att.x = place_contact(Att, Vic, mv, side=side)       # recalé sur la position réelle de la cible à l'image d'impact
        if blocked:
            hx, hy = contact(Att, Vic, mv, 1, 'white', ang=ang, note=note)
            TL['impacts'][-1]['type'] = 'parade'
            pick('combat/parades/parade_garde', 6, 0.8, at=Vic, coup=2)
            D.go(D.move(Vic, dx=Att.face * 6, dur=4, e='out'))
            freeze(1); yield 1
            return hx, hy
        hx, hy = contact(Att, Vic, mv, power, scheme, ang=ang, note=note)
        if snd: hit_snd(power, metal, at=Vic)
        if Vic.char == 'sentinelle' and (kill_v is None or kill_v):
            kill(Vic, ang=(0 if Att.face > 0 else 180), power=power)
        elif react: react(Vic, Att, power)
        else: react_default(Vic, Att, power)
        f_ = fr if fr is not None else FRZ[power]
        if f_: freeze(f_); yield f_
        return hx, hy

    def kill(s, ang=0.0, power=2, big=False, fly=True):
        """la sentinelle explose (feu pixel, fumée, débris de métal, étincelles) et disparaît"""
        cx, cy = s.x, s.y + 16
        s.bob = False
        sc = (1.0 if big else 0.75) * min(1.4, 7.0 / max(2.0, cam.z * cam.zmul) * 1.4)
        D.fx('puff', 16, 'over', x=cx, y=cy, kind='fire_m', scale=sc, d=s.d)
        D.fx('puff', 30, 'over', delay=3, x=cx, y=cy, kind='smoke_m', scale=sc, vy=0.4, alpha=0.7, d=s.d)
        D.fx('debris', 26, 'over', x=cx, y=cy, n=9, speed=0.04 * U(), ang=ang, spread=140, pal='metal', size=0.5, g=0.0016 * U(), d=s.d)
        D.fx('sparks', 12, 'over', x=cx, y=cy, n=12, speed=0.02 * U(), scheme='red', ang=ang, spread=180, g=0.001 * U(), d=s.d)
        D.fx('orb', 5, 'over', x=cx, y=cy, r=10 + 6 * big, scheme='fire', alpha=0.9, d=s.d)
        pick('puissance/explosions/explosion_petite', 5, 0.42 + 0.1 * big, at=s, coup=2)
        def g():
            yield 2
            s.visible = False
        now(g(), 'fx')

    def spawn(s, x, y, d=0.0, flash=True):
        s.visible = True; s.x = x; s.y = y; s.by = y; s.d = d; s.bob = True; s.alpha = 1.0; s.rot = 0.0
        s.play('tourne', fps=16, start=(int(s.name[1:]) % 3))
        if flash:
            D.fx('orb', 6, 'over', x=x, y=y + 16, r=14, scheme='red', alpha=0.9, d=d)
            D.fx('ring', 8, 'over', x=x, y=y + 16, r0=4, r1=26, flat=1.0, color=(60, 60, 255), width=2.0, alpha=0.8, d=d)

    def bob_task():
        f = 0
        while True:
            if not STATE['stop']:
                for i, s in enumerate(SENT):
                    if s.visible and s.bob: s.y = s.by + 2.6 * math.sin(0.16 * f + i * 1.3)
                f += 1
            yield 1
    D.go(bob_task(), 'fx')

    def shot(x0, y0, x1, y1, n, draw, on_hit=None, e='lin'):
        """projectile dessiné image par image (draw(x, y, i, ang)) ; on_hit() à l'arrivée ; suit l'arrêt du temps"""
        def g():
            i = 0
            ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
            while i <= n:
                u = ease(i / n, e)
                x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
                draw(x, y, i, ang)
                yield 1
                if not STATE['stop']: i += 1
            if on_hit: on_hit()
        return now(g())

    def fireball(x, y, i, ang, k=1.0, chaos=False):
        flip = abs(ang) > 90
        if chaos:
            D.fx('orb', 1, 'over', x=x, y=y, r=13 * k, scheme=((20, 0, 40), (40, 40, 220), (10, 0, 150)), alpha=0.95)
            D.fx('s11_img', 1, 'over', sheet='luna', gk='r33_0', x=x, y=y, k=1.0 * k, flip=flip, mul=(0.45, 0.35, 1.0), add=(0, 0, 30),
                 glow=0.8, glow_col=hexc('#ff1830'))
        else:
            D.fx('s11_img', 1, 'over', sheet='luna', gk='r33_0', x=x, y=y, k=0.9 * k, flip=flip, glow=0.7, glow_col=hexc('#ff8a1c'))

    def spear(x, y, i, ang):
        a = math.radians(ang)
        D.fx('streak', 1, 'over', x=x - math.cos(a) * 26, y=y - math.sin(a) * 26, x2=x, y2=y, w=2.6, scheme='red', alpha=1.0)
        D.fx('orb', 1, 'over', x=x, y=y, r=4.5, scheme=((10, 0, 20), (60, 60, 255), (0, 0, 180)), alpha=1.0)

    def gadget(x, y, i, ang):
        D.fx('orb', 1, 'over', x=x, y=y, r=3.4, scheme='gold', alpha=1.0)

    def launch(V, vx, vy, g=0.5, anim=None, land=None, floor=0.0, fps=None):
        if anim: V.play(anim, fps=fps, loop='once')
        def gg():
            yield from D.fly(V, vx, vy, g=g, floor=floor)
            dust(V.x, floor, 'dust_m', layer='under', dur=14)
            pick('combat/chutes/chute_corps_sol', 5, 0.55, at=V)
            if land: land(V)
        return D.go(gg())

    def trail(V, n, every=2, kind='dust_s', scale=0.8):
        """traînée de poussière au sol derrière un perso qui glisse"""
        def g():
            for i in range(n):
                if i % every == 0 and V.visible and V.y < 6:
                    dust(V.x - V.face * 4, 0, kind, layer='under', dur=16, scale=scale)
                yield 1
        now(g(), 'fx')

    HURT = dict(evan=('raw', 'r15_7'), metallix=('pose', 'recule_en_fente'), luna=('anim', 'touche'), ashura=('anim', 'coup_bloque_recul'),
                erzo=('pose', 'douleur_encaisse'), hanane=('pose', 'touchee'), sasaki=('pose', 'recule_effraye'))
    PROJ = dict(evan=('projete_culbute', 'accroupi_atterrissage_de_face'), metallix=('recule_en_fente', 'atterrit_accroupi'),
                luna=('projetee_en_arriere', 'accroupie_de_face_reception'), ashura=('projete_en_arriere', 'garde_basse_apres_releve'),
                erzo=('touche', 'reception_glissee'), sasaki=('projete_et_culbute', 'etale_a_plat_ventre'), hanane=('touchee', 'genoux_flechis'))

    def set_look(V, kind, name, air=None):
        if kind == 'raw': V.raw(name)
        elif kind == 'anim': V.play(name, fps=14, loop='once', **({} if air is None else dict(air=air)))
        else: V.pose(name, **({} if air is None else dict(air=air)))

    def has_anim(V, name):
        try:
            V.sh.anim(name); return True
        except Exception:
            return False

    def recoil(V, dirx, distH, n=6, hurt=True):
        """recul de la victime (léger 0,3 H en 4 im. ; moyen 0,9 H en 6 im.) avec poussière aux pieds"""
        if hurt and V.char in HURT: set_look(V, *HURT[V.char])
        D.go(D.move(V, dx=dirx * distH * V.sh.stand_h, dur=n, e='out3'))
        if V.y < 4:
            dust(V.x, 0, 'dust_s', layer='under', dur=12, scale=0.7)
            if distH > 0.5: trail(V, n, every=2)

    def project(V, dirx, distH=1.3, n=11, up=0.25, slide=0.35, land=None, follow=False, fps=14, after=None):
        """PROJECTION (ref_combat §6.3) : pose de « projeté » du catalogue (jamais une pose de mort), trajectoire rapide qui
        décélère (+ images fantômes), retombe, glisse au sol avec une traînée de poussière ; la caméra peut la suivre."""
        an, lp = PROJ.get(V.char, (None, None))
        lp = land or lp
        if an:
            if has_anim(V, an): V.play(an, fps=fps, loop='once', air=True)
            else: V.pose(an, air=True)
        Hh = V.sh.stand_h
        x0, y0 = V.x, V.y
        dfly = dirx * distH * Hh * (1 - slide); dsl = dirx * distH * Hh * slide
        V.trail_n = 3; V.trail_alpha = 0.35; V.trail_step = 1
        if follow: cam.follow(V, z=cam.z, sp=0.45)
        def g():
            for i in range(1, n + 1):
                u = 1 - (1 - i / n) ** 2
                V.x = x0 + dfly * u
                V.y = max(0.0, y0 * (1 - i / n) + up * Hh * 4 * (i / n) * (1 - i / n))
                yield 1
            V.y = 0.0; V.trail_n = 0
            dust(V.x, 0, 'dust_m', layer='under', dur=16)
            pick('combat/chutes/chute_corps_sol', vol=0.6, at=V)
            if lp:
                if has_anim(V, lp): V.play(lp, fps=12, loop='once', air=False)
                else: V.pose(lp, air=False)
            pick('combat/chutes/glissade_terre', vol=0.45, at=V)
            trail(V, 9, every=2, kind='dust_s', scale=0.9)
            x1 = V.x
            for i in range(1, 10):
                V.x = x1 + dsl * (1 - (1 - i / 9) ** 3)
                yield 1
            dust(V.x + dirx * 6, 0, 'skid', layer='under', dur=14)
            if after: after(V)
        return D.go(g())

    def react_default(V, Att, power):
        """réaction d'un perso (pas une sentinelle) : teinte + recul ou projection selon le poids"""
        tint(V, 'qWrq' if power >= 3 else ('qWq' if power == 2 else 'q'))
        if power == 1: recoil(V, Att.face, 0.3, 4, hurt=False)
        elif power == 2: recoil(V, Att.face, 0.9, 6)
        else: project(V, Att.face, 1.3 if power == 3 else 1.8, follow=False)

    def dash(a, x, n=6, y=None, anim=None, fps=20, ghost=True, lines=True, snd=True):
        """déplacement explosif : traverse en n images (4-8), images fantômes, lignes de vitesse, poussière au départ"""
        if anim: a.play(anim, fps=fps, loop='loop')
        if ghost: a.trail_n = 4; a.trail_alpha = 0.45; a.trail_step = 1
        if a.y < 4: dust(a.x, 0, 'dust_s', layer='under', dur=12, flip=(x < a.x))
        D.fx('ring', 6, 'under', x=a.x, y=a.y + a.sh.stand_h * 0.5, r0=4, r1=26, flat=0.35, color=(255, 230, 150), width=2.0, alpha=0.7)
        if lines: D.fx('lines_d', n + 2, 'screen', ang=0 if x > a.x else 180, n=26, alpha=0.5, fadeout=3)
        if snd: pick('combat/whoosh/dash_ultra_rapide', vol=0.6, at=a)
        D.go(D.move(a, x=x, dur=n, e='out', **({} if y is None else dict(y=y))))
        def g():
            yield n + 1
            a.trail_n = 0
        now(g(), 'fx')

    def blink(a, x, y=None, face=None, scheme='blue'):
        """vitesse : disparaît et réapparaît d'un coup (traînée + anneau au départ et à l'arrivée)"""
        y = a.y if y is None else y
        D.fx('streak', 4, 'over', x=a.x, y=a.y + 16, x2=x, y2=y + 16, w=4, scheme=scheme, alpha=0.9)
        D.fx('ring', 6, 'under', x=a.x, y=a.y + 16, r0=3, r1=24, flat=0.5, color=(255, 230, 150), width=2.0, alpha=0.7)
        a.warp(x, y)
        if face is not None: a.face = face
        D.fx('ring', 6, 'under', x=x, y=y + 16, r0=24, r1=4, flat=0.5, color=(255, 230, 150), width=2.0, alpha=0.7)
        pick('combat/whoosh/whoosh_tres_court', vol=0.5, at=a)

    def aura_on(a, scheme, dur, power=0.7):
        return D.fx('aura', dur, 'under', attach=a, scheme=scheme, h=a.sh.stand_h * 1.4, w=a.sh.stand_w * 0.9, power=power, fadein=3, fadeout=3)

    def show(*acts):
        for a in ALL:
            if a.char != 'sentinelle': a.visible = a in acts

    def handheld(dur, amp=4.0, seed=3):
        r = np.random.default_rng(seed); ph = r.random(4) * 6.28
        def g():
            for i in range(dur):
                t = i / FPS
                cam.jx = amp * (0.65 * math.sin(2 * math.pi * 2.2 * t + ph[0]) + 0.35 * math.sin(2 * math.pi * 3.1 * t + ph[1]))
                cam.jy = amp * 0.6 * (0.6 * math.sin(2 * math.pi * 1.9 * t + ph[2]) + 0.4 * math.sin(2 * math.pi * 2.9 * t + ph[3]))
                yield 1
            cam.jx = cam.jy = 0.0
        return now(g(), 'fx')

    def standup(a, x, y=0.0, face=1, pose=None):
        a.x = x; a.y = y; a.face = face; a.rot = 0; a.d = 0.0; a.visible = True
        if pose: a.pose(pose)
        else: S.idle(a)

    def sents(n0, pts, d=0.0, flash=False):
        out = []
        for i, (x, y) in enumerate(pts):
            s = SENT[(n0 + i) % len(SENT)]
            spawn(s, x, y, d=d, flash=flash); out.append(s)
        return out

    CAGE = dict(on=False)

    def cage(c, sl, R=30.0, speed=0.14, ph=0.0):
        """des sentinelles qui tournent autour d'un perso (il est séparé des autres)"""
        for s in sl:
            spawn(s, c.x, 20, flash=False); s.bob = False

        def g():
            t = 0
            while CAGE['on']:
                for i, s in enumerate(sl):
                    a = ph + t * speed + i * 2 * math.pi / len(sl)
                    s.x = c.x + R * math.cos(a); s.y = 16 + 9 * math.sin(a) + 3 * math.sin(t * 0.2 + i)
                    s.z = 1 if math.sin(a) < 0 else -1
                t += 1
                yield 1
            for s in sl: s.z = 1
        now(g(), 'fx')

    def smoke_col(x, y, dur, every=7):
        def g():
            for i in range(0, dur, every):
                D.fx('puff', 40, 'over', x=x + (i % 3 - 1) * 2, y=y, kind='smoke_m', scale=0.55, vy=0.5, alpha=0.6)
                yield every
        now(g(), 'fx')

    def clear_sents():
        for s in SENT: s.visible = False; s.bob = True; s.d = 0.0

    def wave(beats, n0, sasaki=False):
            for j, (h_, mv, sc_, ps) in enumerate(beats):
                show(h_)
                standup(h_, 40 * j, face=1 if j % 2 == 0 else -1, pose=ps)
                lr_, lh_ = lead_h(h_, mv)
                sd = -1 if j % 2 == 0 else 1
                s_ = sents(n0 + j, [(h_.x - sd * 40, max(2.0, lh_ - 16))])[0]
                s_.bob = False
                z_ = (7.0, 9.0, 6.4, 8.0)[j % 4]
                cut(f'E4.{j}', 'PM' if z_ < 8 else 'GP', (h_.x + s_.x) / 2, cam.cyg(z_) + 8, z_, hc=24, roll=(-4, 3, -2, 4)[j % 4])
                D.go(D.move(s_, dx=sd * 10, dur=5, e='in'))
                yield from strike(h_, mv, s_, power=3 if j in (3, 7) else 2, scheme=sc_, side=sd, approach=12)
                yield 4
                if j == 3 and sasaki:                                           # une boule touche Sasaki, Darky râle
                    show(SA, DM)
                    standup(SA, 200, face=-1, pose='garde_combat')
                    s2 = sents(12, [(SA.x - 30, 10)])[0]; s2.bob = False
                    cut('E4.s', 'PM', SA.x - 10, cam.cyg(8.0) + 8, 8.0, hc=24)
                    D.go(D.move(s2, x=SA.x - 14, dur=5, e='in'))
                    yield 5
                    log_hit('sentinelle', 'sasaki', 2, 'charge', 'une boule percute Sasaki')
                    hitfx(SA.x - 8, 18, 2, 'red', 0, SA); tint(SA, 'qWq'); hit_snd(2, True, at=SA)
                    SA.play('touche_renverse_crie', fps=14, loop='once'); D.go(D.move(SA, dx=10, dur=6, e='out'))
                    D.go(D.move(s2, dx=-16, dy=10, dur=6, e='out'))
                    freeze(2)
                    yield 8
                    DM.x = SA.x - 70; DM.y = 50; DM.face = 1
                    R2 = 40.0
                    for i in range(12):
                        ang = -70 + 140 * ease(i / 11, 'io')
                        bx = DM.x + 10 + R2 * math.sin(math.radians(ang)); by = DM.y - 10 - R2 * math.cos(math.radians(ang))
                        D.fx('s11_chain', 1, 'over', x0=DM.x + 10, y0=DM.y - 10, x1=bx, y1=by, rot=ang)
                        if i == 6:
                            s2.x, s2.y = bx - 4, by - 16
                            log_hit('darky', s2.name, 3, 'boule', 'Darky couvre Sasaki à la boule de démolition')
                            hitfx(bx, by, 3, 'gold', 0); kill(s2, big=True); pick('puissance/metal/metal_fracas', 10, 0.7)
                            freeze(2)
                        yield 1
                    sub('darky', 'TOUCHE PAS AU GAMIN !!!', pos='cri', dur=40)
                    yield 10

    # ================================================================== LE FILM
    def main():
        set_view('cour', 'nuit')
        mem = None
        # -------------------------------------------------- A. ouverture : ils traversent, Metallix lâche les sentinelles
        cur['seq'] = 'A ouverture'
        show(E, K, A, L, HN, SA, DM, M)
        for a_, x_, an in ((E, -330, 'court'), (K, -300, 'court'), (L, -360, 'court'), (HN, -390, 'court')):
            a_.x = x_; a_.face = 1; a_.play(an, loop='loop')
        A.x = -270; A.pose('neutre'); SA.x = -350; SA.y = 26; SA.play('vol_en_avant', loop='loop'); SA.face = 1
        DM.x = -420; DM.y = 40; DM.face = 1; DM.pose('vole')
        M.x = 300; M.y = 150; M.face = -1; M.pose('vol_bras_croises')
        for a_, dx in ((E, 120), (K, 120), (L, 125), (HN, 125), (SA, 130), (DM, 130)):
            D.go(D.move(a_, dx=dx, dur=60, e='lin'))
        S.dusty(E, 50, every=4); S.dusty(K, 50, every=5)
        cut('A1', 'PE (établissement)', -180, cam.cyg(3.0) + 20, 3.0, hc=40)
        cam.to(60, 'io', cx=-60, z=3.4, cy=cam.cyg(3.4) + 18)
        sfx('ambiance/vent/vent_parc_01', 0.35, dur=8.0, fo=2.0, align=False)
        pick('tech/propulseurs/reacteur_vaisseau_grave', 3, 0.25, dur=3.0, fo=1.0, at=DM, align=False)
        pick('combat/pas/course', 6, 0.35, at=E)
        mem = S.members(7, dur=200)

        def teleport_hops():                                   # Ashura ne marche jamais : il se téléporte
            for k in range(2):
                A.play('chaos_control_disparition_sol', fps=18, loop='once')
                pick('puissance/teleportation/teleport_whoosh', 2, 0.35, at=A)
                yield 6
                A.x += 60
                A.play('chaos_control_reapparition_sol', fps=18, loop='once')
                yield 12
                A.pose('neutre')
                yield 8
        now(teleport_hops())
        yield 16
        for k, (nm, sl) in enumerate((('SENTINELLE_001', 0), ('SENTINELLE_002', 1), ('SENTINELLE_003', 2))):
            S.notify('metallix', f"a ajouté l'appli {nm}", dur=70 - 6 * k, role='intrus', slot=sl, delay=k * 6)
            sfx('tech/notifications/pop_instrument_01', 0.35, f=D.f + k * 6)
        yield 30
        # A2 : GP Metallix, la main se lève : les sentinelles apparaissent
        cut('A2', 'GP', M.x, M.y + 30, 15.0, hc=18)
        cam.to(45, 'out', zmul=1.06)
        M.pose('vol_bras_croises')
        S.eyes(M, 1.0, 40)
        sub('metallix', 'Collés, hein ?', dur=34)
        yield 14
        M.play('leve_la_main', fps=10, loop='once')
        for k, (nm, sl) in enumerate((('SENTINELLE_014', 0), ('SENTINELLE_027', 1), ('SENTINELLE_040', 2))):
            S.notify('metallix', f"a ajouté l'appli {nm}", dur=60, role='intrus', slot=sl, delay=k * 4)
        for i in range(8):
            s = SENT[i]
            spawn(s, M.x - 60 + (i % 4) * 34, M.y - 20 + (i // 4) * 40, d=40 + 30 * (i % 3), flash=False)
            D.fx('orb', 6, 'over', delay=i * 2, x=s.x, y=s.y + 16, r=12, scheme='red', alpha=0.9, d=s.d)
        sfx('tech/glitch/champ_electromagnetique_01', 0.5)
        pick('puissance/teleportation/apparition_claque', 2, 0.5)
        yield 22
        # A3 : contre-plongée : le ciel se couvre de boules à pointes aux yeux rouges (trois couches)
        cur['seq'] = 'A ciel'
        pts = []
        for i in range(30):
            lay = i % 3
            d = (0, 260, 620)[lay]
            x = -200 + (i * 53) % 520 + lay * 30
            y = 70 + ((i * 37) % 90) + lay * 40
            spawn(SENT[i], x, y, d=d, flash=False)
            SENT[i].shadow = False
        cut('A3', 'PE contre-plongée (ciel)', 60, 105, 3.6, hc=6)
        cam.to(52, 'io', cy=96, zmul=0.92)
        for i in range(30):
            if i % 3 == 0: D.fx('orb', 5, 'over', delay=(i * 3) % 30, x=SENT[i].x, y=SENT[i].y + 16, r=10, scheme='red', alpha=0.85, d=SENT[i].d)
        sfx('tech/glitch/interference_hf_01', 0.35)
        pick('puissance/grondements/grondement_sol', 3, 0.4, dur=2.0, fo=0.8, align=False)
        yield 52
        # A4 : GP Darky dans la Darkymobile
        clear_sents()
        DM.x = -170; DM.y = 40
        gp(DM, 13.0, sx=0.36, eye=0.42, label='A4', eye_k=0.8)
        sub('darky', "On touche PAS Metallix ! Les boules ! On passe !", pos='bas')
        yield 62
        # A5 : la première vague plonge sur la bande : esquive, parade, contre
        cur['seq'] = 'A premier choc'
        show(E, K, HN, DM, L)
        standup(E, -40, face=1, pose='en_garde_de_face'); standup(K, 30, face=1, pose='neutre_garde_profil')
        standup(HN, -100, face=1, pose='neutre_poings_sur_hanches'); standup(L, -150, face=1, pose='en_garde')
        DM.x = -210; DM.y = 46; DM.face = 1
        dv = sents(0, [(60, 150), (10, 170), (110, 160), (-60, 150)], flash=False)
        cut('A5', 'PM', 0, cam.cyg(4.6) + 26, 4.6, hc=26)
        handheld(110, 5, seed=2)
        for s_ in dv: s_.bob = False
        D.go(D.move(dv[1], x=E.x + 2, y=8, dur=9, e='in'))
        sfx('combat/whoosh/whoosh_moyen_02', 0.6)
        yield 7
        E.play('saute_monte', fps=14, loop='once', air=True); D.go(D.move(E, dx=-26, dy=18, dur=6, e='out'))   # esquive
        E.trail_n = 3; E.trail_alpha = 0.4; E.trail_step = 1
        yield 3
        D.fx('puff', 16, 'over', x=dv[1].x, y=2, kind='dust_m', scale=0.7); pick('combat/sol/impact_pierre', 5, 0.6)
        D.decal('crater', dv[1].x, 0, 12)
        yield 3
        E.play('tombe', fps=10, loop='once', air=True); D.go(D.move(E, y=0, dur=5, e='in'))
        yield 5
        E.pose('en_garde_de_face'); E.y = 0; E.trail_n = 0
        lr_, lh_ = lead_h(E, 'coup_de_pied_haut')
        dv[1].y = lh_ - 16; dv[1].by = dv[1].y
        yield from strike(E, 'coup_de_pied_haut', dv[1], power=2, scheme='blue', side=-1, fps=18, approach=10)
        cut('A5b', 'GP', K.x + 10, cam.cyg(9.0) + 10, 9.0, hc=22)
        D.go(D.move(dv[0], x=K.x + 22, y=14, dur=8, e='in'))
        yield 8
        log_hit('sentinelle', 'erzo', 1, 'parade', 'Erzo prend la boule sur sa garde')
        hitfx(K.x + 12, 30, 1, 'white', 180, K); pick('combat/parades/parade_lourde', 3, 0.8, at=K, coup=2)
        D.go(D.move(K, dx=-6, dur=4, e='out')); D.go(D.move(dv[0], dx=14, dy=6, dur=5, e='out'))
        freeze(2)
        yield 6
        dv[0].by = dv[0].y
        yield from strike(K, 'grand_direct_b', dv[0], power=3, scheme='white', side=-1, fps=18, approach=6)
        yield 3
        cut('A5c', 'PM', -150, cam.cyg(5.0) + 30, 5.0, hc=24)
        D.go(D.move(dv[3], x=DM.x + 40, y=40, dur=8, e='in'))
        D.go(D.move(DM, dx=34, dur=8, e='in'))
        yield 8
        log_hit('darky', dv[3].name, 3, 'percussion', 'la Darkymobile percute la boule')
        hitfx(DM.x + 26, 54, 3, 'gold', 0); kill(dv[3], ang=0, big=True); pick('puissance/metal/metal_fracas', 10, 0.7, at=DM)
        DM.jit = 1.5
        freeze(3)
        yield 3
        HN.pose('eclair_du_doigt', 1)
        D.fx('bolt', 5, 'over', x=HN.x + 16, y=34, x2=dv[2].x, y2=dv[2].y + 16, n=2, scheme='green', alpha=0.9)
        log_hit('hanane', dv[2].name, 1, 'eclair', 'éclair du doigt'); hitfx(dv[2].x, dv[2].y + 16, 1, 'green', 30)
        kill(dv[2], ang=30); pick('puissance/electricite/arc_electrique', 4, 0.5)
        yield 4
        # A5d : Luna et Ashura en même temps (deux boules plongent sur eux)
        show(L, A)
        standup(L, -40, face=1, pose='en_garde'); standup(A, 40, face=-1, pose='garde_prete')
        lr_, lh_ = lead_h(L, 'coup_de_pied_croissant_enflamme')
        d2 = sents(4, [(0, 140), (6, 150)], flash=False)
        for s_ in d2: s_.bob = False
        cut('A5d', 'PM', 0, cam.cyg(7.0) + 12, 7.0, hc=26)
        D.go(D.move(d2[0], x=L.x + 36, y=lh_ - 16, dur=7, e='in'))
        lr2_, lh2_ = lead_h(A, 'coup_de_pied_retourne')
        D.go(D.move(d2[1], x=A.x - 40, y=lh2_ - 16, dur=11, e='in'))
        sfx('combat/whoosh/whoosh_lourd_01', 0.5)
        yield 5
        yield from strike(L, 'coup_de_pied_croissant_enflamme', d2[0], power=2, scheme='fire', side=-1, fps=22, approach=6)
        yield 1
        yield from strike(A, 'coup_de_pied_retourne', d2[1], power=3, scheme='red', side=1, fps=22, approach=8)
        yield 6
        # -------------------------------------------------- B. Luna : deux coups enflammés, puis la tornade qui avale la vague
        cur['seq'] = 'B Luna'
        standup(L, -60, face=1, pose='en_garde')
        show(L, E, K, DM)
        E.x = -140; E.face = 1; E.pose('en_garde_de_face'); K.x = -175; K.face = 1; K.pose('neutre_garde_profil'); DM.x = -230; DM.y = 44
        lr_, lh_ = lead_h(L, 'coup_de_pied_croissant_enflamme')
        s1, s2 = sents(0, [(L.x + 40, lh_ - 16), (L.x + 95, lh_ - 16)])
        cut('B1', 'PM', L.x + 40, cam.cyg(6.5) + 4, 6.5, hc=28)
        cam.follow(L, z=6.5, sp=0.3, offx=30)
        handheld(70, 4)
        yield 4
        D.go(D.move(s1, dx=-14, dur=6, e='in'))
        s1.bob = False
        yield from strike(L, 'coup_de_pied_croissant_enflamme', s1, power=2, scheme='fire', side=-1)
        pick('puissance/feu/souffle_flamme', 7, 0.5, at=L)
        yield 3
        L.play('court', fps=16, loop='loop')
        D.go(D.move(L, dx=26, dur=6))
        yield 6
        s2.bob = False
        yield from strike(L, 'coup_de_pied_croissant_enflamme', s2, power=3, scheme='fire', side=-1)
        pick('puissance/feu/souffle_flamme', 7, 0.6, at=L)
        yield 6
        # B2 : la vague arrive ; Luna décolle en toupie de feu ; la tornade géante avale le ciel
        wv = []
        for i in range(12):
            s = SENT[2 + i]
            spawn(s, L.x + 120 + (i % 4) * 34, 60 + (i // 4) * 38 + (i % 2) * 8, d=0.0, flash=False)
            wv.append(s)
        cut('B2', 'PL', L.x + 60, cam.cyg(3.8) + 30, 3.8, hc=26)
        for s in wv:
            s.bob = False
            D.go(D.move(s, dx=-70, dy=-10, dur=24, e='io'))
        sfx('combat/whoosh/whoosh_lourd_01', 0.6)
        yield 12
        L.play('tornade_de_feu_ascendante', fps=16, loop='once', air=True)
        D.go(D.move(L, dy=30, dur=14, e='out'))
        pick('puissance/feu/tornade_feu', 3, 0.85, at=L)
        TX, TY = L.x + 30, 70
        tor = D.fx('s11_img', 70, 'over', sheet='luna', frames=['r30_6', 'r30_11', 'r30_12'], fps=14, x=TX, y=TY, k=1.6, grow=0.045,
                   glow=0.9, glow_col=hexc('#ff7a14'), fadein=4, fadeout=10, keep=True)
        D.fx('aura', 70, 'under', x=TX, y=0, h=220, w=120, scheme='fire', power=1.2, fadein=5, fadeout=12, keep=True)
        cam.to(30, 'io', z=3.6, cy=cam.cyg(3.6) + 50, cx=TX)
        yield 6
        L.visible = False                                       # elle est DANS le feu (pas de toupie en boucle)
        for i, s in enumerate(wv):
            def suck(s=s, i=i):
                yield 1
                x0, y0 = s.x, s.y
                n = 10
                for j in range(1, n + 1):
                    u = ease(j / n, 'in')
                    a = u * 3.0 + i
                    rr = (1 - u) * math.hypot(x0 - TX, y0 + 16 - TY)
                    s.x = TX + math.cos(a) * rr; s.y = TY - 16 + math.sin(a) * rr * 0.6 + u * 20
                    yield 1
                log_hit('luna', s.name, 2 if i % 4 else 3, 'tornade', 'avalée par la tornade de feu')
                hitfx(s.x, s.y + 16, 2, 'fire', 90)
                kill(s, ang=90, power=2)
                if i % 3 == 0: pick('combat/metal/metal_clank', 10, 0.5, at=s)
            D.go(suck())
            yield 3 if i < 11 else 1
        yield 6
        white(1)
        cam.shake(40, 10)
        sfx('puissance/explosions/explosion_moyenne_01', 0.75, coup=3)
        yield 14
        # B3 : elle retombe en garde dans les braises
        D.fx('motes', 60, 'screen', n=40, kind='ember', wind=(3.0, -2.5), alpha=0.8, fadeout=20)
        standup(L, TX - 10, 0, face=1, pose='en_garde')
        L.visible = True
        D.fx('puff', 20, 'under', x=L.x, y=0, kind='fire_l', scale=0.6, alpha=0.7)
        gp(L, 12.0, sx=0.4, eye=0.4, label='B3')
        L.pose('en_garde')
        sub('luna', 'Moi je trouve que ça se passe très bien !')
        yield 56
        # B4 : elle fonce en comète de feu à travers trois boules
        cur['seq'] = 'B comète'
        trio = sents(0, [(L.x + 70, 14), (L.x + 110, 18), (L.x + 150, 12)])
        for s_ in trio: s_.bob = False
        cut('B4', 'PM', L.x + 80, cam.cyg(5.0) + 14, 5.0, hc=24)
        cam.follow(L, z=5.0, sp=0.35, offx=40)
        yield from strike(L, 'dash_enflamme', trio[0], power=2, scheme='fire', side=-1, fps=16, approach=30)
        pick('puissance/feu/souffle_flamme', 7, 0.7, at=L)
        L.trail_n = 4; L.trail_alpha = 0.5; L.trail_step = 1; L.trail_sil = (40, 120, 255)
        for s_ in trio[1:]:
            D.go(D.move(L, x=s_.x - 10, dur=4, e='lin'))
            yield 4
            log_hit('luna', s_.name, 2, 'comete', 'traversée par la comète de feu'); hitfx(s_.x, s_.y + 16, 2, 'fire', 0); kill(s_)
            hit_snd(2, True, at=s_)
        L.trail_n = 0
        yield 10
        L.pose('en_garde'); L.y = 0; L.air = False
        yield 10
        # -------------------------------------------------- C. Ashura : de sentinelle en sentinelle, lances du chaos
        cur['seq'] = 'C Ashura'
        clear_sents()
        show(A, L, DM, E, K)
        A.x = 40; A.y = 50; A.face = 1; A.air = True
        tgt = sents(0, [(90, 40), (150, 80), (100, 115), (190, 52), (250, 96), (210, 130), (300, 60), (340, 100), (280, 130)], flash=False)
        cut('C1', 'PM', 110, 70, 7.0, hc=10, auto_hc=True)
        cam.follow(A, z=7.0, sp=0.4, offy=6)
        handheld(150, 4, seed=5)
        for k, s in enumerate(tgt[:6]):
            A.play('chaos_control_disparition_air', fps=20, loop='once', air=True)
            pick('puissance/teleportation/teleport_whoosh', 2, 0.35, at=A)
            yield 3
            side = -1 if k % 2 == 0 else 1
            s.bob = False
            A.y = s.y; A.x = s.x + side * 30
            A.play('chaos_control_apparition_air', fps=24, loop='once', air=True)
            pick('puissance/teleportation/apparition_claque', 2, 0.35, at=A)
            D.fx('ring', 6, 'under', x=A.x, y=A.y + 16, r0=3, r1=20, flat=1.0, color=(40, 40, 230), width=2.0, alpha=0.8)
            yield 4
            mv = 'vrille_coup_de_pied_aerien'
            yield from strike(A, mv, s, power=3 if k == 5 else 2, scheme='red', side=side, fps=18, approach=8)
            yield 2
        # deux lances du chaos depuis le haut sur les deux dernières
        A.y = 150; A.x = 250
        A.play('chaos_magic_air', fps=16, loop='once', air=True)
        cut('C1b', 'PM', 280, 105, 5.6, hc=10, auto_hc=True)
        yield 6
        for j, s in enumerate(tgt[6:]):
            sx_, sy_ = A.x + 8, A.y + 18
            def hit_s(s=s):
                log_hit('ashura', s.name, 2, 'lance', 'lance du chaos')
                hitfx(s.x, s.y + 16, 2, 'red', -60); kill(s, ang=-60); hit_snd(2, True, at=s)
            shot(sx_, sy_, s.x, s.y + 16, 6, spear, hit_s)
            pick('combat/whoosh/whoosh_rapide', 12, 0.5, at=A)
            yield 5
        yield 8
        # C2 : il réapparaît sur le capot de la Darkymobile
        DM.x = 120; DM.y = 40; DM.face = 1
        A.air = False; A.x = DM.x + 2; A.y = DM.y + 18; A.face = -1
        A.play('chaos_control_reapparition_sol', fps=18, loop='once')
        cut('C2', 'PM', DM.x + 4, DM.y + 22, 8.0, hc=16)
        pick('puissance/teleportation/apparition_claque', 2, 0.4, at=A)
        yield 10
        A.pose('bras_croises'); A.shadow = False
        yield 8
        gp(DM, 15.0, sx=0.5, eye=0.55, label='C2b', eye_k=0.55)
        sub('darky', 'DESCENDS DE MA CAISSE !!!', pos='cri')
        DM.jit = 1.5
        yield 38
        gp(A, 15.0, sx=0.4, eye=0.36, label='C2c')
        A.pose('bras_croises')
        sub('ashura', 'Elle est moche, ta caisse.', dur=40)
        yield 40
        A.shadow = True
        # C3 : Metallix tire sur Luna ; Ashura arrête le temps une seconde et la tire hors de la trajectoire
        cur['seq'] = 'C arrêt du temps'
        show(A, L, M, E, K, DM)
        M.x = 330; M.y = 60; M.face = -1; M.pose('vol')
        standup(L, 120, face=1, pose='en_garde')
        A.x = 70; A.y = 0; A.face = 1; A.pose('neutre')
        cut('C3', 'PM', 230, cam.cyg(4.4) + 22, 4.4, hc=26)
        M.pose('vise_au_canon')
        S.eyes(M, 1.0, 20)
        yield 8
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        bx0, by0 = M.x - lrM, M.y + lhM
        tgt_x, tgt_y = L.x, 18
        sfx('tech/lasers/decharge_electrique_hp_01', 0.7, at=M)
        bolt_st = dict(x=bx0, y=by0)

        def laser():                                            # le tir (avance image par image ; figé pendant l'arrêt du temps)
            n = 26
            i = 0
            while i <= n:
                u = i / n
                x = bx0 + (tgt_x - bx0) * u; y = by0 + (tgt_y - by0) * u
                bolt_st['x'], bolt_st['y'] = x, y
                D.fx('streak', 1, 'over', x=x + 30, y=y + (by0 - tgt_y) / n * 3, x2=x, y2=y, w=3.5, scheme='red', alpha=1.0)
                D.fx('orb', 1, 'over', x=x, y=y, r=6, scheme='red', alpha=1.0)
                yield 1
                if not STATE['stop']: i += 1
            D.fx('puff', 18, 'over', x=tgt_x, y=4, kind='fire_m', scale=0.8)
            D.fx('ring', 10, 'under', x=tgt_x, y=2, r0=4, r1=40, flat=0.3, color=(80, 80, 255), width=3, alpha=0.8)
            D.decal('scorch', tgt_x, 0, 18)
            sfx('puissance/explosions/explosion_moyenne_02', 0.6, coup=3)
        now(laser())
        yield 7
        # l'arrêt du temps : image figée, désaturée, seul Ashura bouge (1 seconde)
        STATE['stop'] = True
        D.post['grade'] = dict(GRADE_POST, sat=0.12, mul=(1.05, 1.05, 1.08))
        D.fx('ring', 12, 'screen', x=A.x, y=A.y + 18, r0=10, r1=900, flat=1.0, color=(255, 255, 255), width=4, alpha=0.8)
        D.fx('flash', 2, 'screen', color=(255, 255, 255), alpha=0.5)
        sfx('puissance/teleportation/magie_resonance_01', 0.7)
        cut('C3b', 'PM (temps arrêté)', (A.x + L.x) / 2 + 30, cam.cyg(5.5) + 20, 5.5, hc=24)
        A.play('chaos_control_disparition_sol', fps=24, loop='once')
        yield 5
        A.x = L.x - 14; A.play('chaos_control_reapparition_sol', fps=24, loop='once')
        yield 6
        A.pose('neutre')
        L.pose('en_garde')
        for a_ in (A, L): D.go(D.move(a_, dx=-55, dur=12, e='io'))
        yield 19
        STATE['stop'] = False
        D.post['grade'] = dict(GRADE_POST)
        D.fx('flash', 1, 'screen', color=(255, 255, 255), alpha=0.35)
        cut('C3c', 'PM', 160, cam.cyg(4.4) + 22, 4.4, hc=26)
        yield 14
        # C4 : GP Ashura
        L.face = 1; A.face = 1; L.x = A.x + 22
        gp(A, 15.0, sx=0.38, eye=0.38, label='C4')
        A.pose('neutre_tete_haute')
        sub('ashura', "Une seconde. C'est tout ce que j'ai.")
        yield 58
        # -------------------------------------------------- D. Erzo : trois coups, puis le sol qui fait tomber la rangée
        cur['seq'] = 'D Erzo'
        clear_sents()
        show(K, E, HN, M)
        standup(K, 0, face=1, pose='neutre_garde_profil')
        lr_, lh_ = lead_h(K, 'direct_gauche')
        q = sents(0, [(40, lh_ - 16), (-45, lh_ - 16), (60, 30)])
        cut('D1', 'PM', 8, cam.cyg(6.8) + 6, 6.8, hc=26)
        handheld(80, 4, seed=8)
        q[0].bob = False; D.go(D.move(q[0], dx=-16, dur=6, e='in'))
        yield from strike(K, 'direct_gauche', q[0], power=2, scheme='white', side=-1, fps=20)
        yield 3
        q[1].bob = False; D.go(D.move(q[1], dx=12, dur=6, e='in'))
        yield from strike(K, 'grand_direct', q[1], power=2, scheme='white', side=1, fps=18)
        yield 2
        # une sentinelle le percute de dos (il encaisse), il se retourne : uppercut tournoyant
        q[2].bob = False
        K.face = -1
        D.go(D.move(q[2], x=K.x + 12, y=12, dur=5, e='in'))
        yield 5
        log_hit('sentinelle', 'erzo', 2, 'charge', 'la sentinelle percute Erzo')
        hitfx(K.x + 6, 26, 2, 'red', 180, K); tint(K, 'qWq'); hit_snd(2, True, at=K)
        D.go(D.move(K, dx=-8, dur=5, e='out'))
        D.go(D.move(q[2], dx=18, dy=8, dur=6, e='out'))
        yield 7
        q[2].y = 30; q[2].by = 30
        yield from strike(K, 'uppercut_tournoyant', q[2], power=3, scheme='white', side=-1, fps=18, approach=10)
        K.y = 0
        yield 3
        # deux autres de chaque côté : direct à droite, puis il en PROJETTE une sur sa voisine
        K.face = 1; K.pose('neutre_garde_profil')
        lr_, lh_ = lead_h(K, 'direct_rapide_b')
        r2 = sents(8, [(K.x + 60, lh_ - 16), (K.x - 60, lh_ - 16), (K.x - 120, lh_ - 6)], flash=False)
        for s_ in r2: s_.bob = False
        D.go(D.move(r2[0], dx=-16, dur=5, e='in')); D.go(D.move(r2[1], dx=14, dur=7, e='in'))
        cam.to(10, 'out', cx=K.x - 20)
        yield from strike(K, 'direct_rapide_b', r2[0], power=2, scheme='white', side=-1, fps=22, approach=8)
        yield 1
        lr_, lh_ = lead_h(K, 'grand_direct_b')
        r2[1].y = lh_ - 16

        def bowl(V, Att, p):
            tint(V, 'qWq')
            tgt_ = r2[2]

            def g():
                x0_, y0_ = V.x, V.y
                for i in range(1, 7):
                    V.x = x0_ + (tgt_.x - x0_) * (1 - (1 - i / 6) ** 2); V.y = y0_ + (tgt_.y - y0_) * i / 6
                    yield 1
                V.rot = 0
                log_hit('erzo', tgt_.name, 3, 'projection', 'sentinelle projetée sur sa voisine')
                hitfx(tgt_.x + 8, tgt_.y + 16, 3, 'white', 180, tgt_)
                pick('puissance/metal/metal_fracas', vol=0.8, at=tgt_, coup=3)
                kill(V, ang=180, big=True); kill(tgt_, ang=180, big=True)
            D.go(g())
        yield from strike(K, 'grand_direct_b', r2[1], power=3, scheme='white', side=1, fps=20, approach=8, kill_v=False, react=bowl)
        yield 8
        # D2 : il saute ; la rangée de sentinelles au ras du sol ; il retombe poings au sol : quilles
        row = sents(4, [(70 + 30 * i, 6 + (i % 2) * 4) for i in range(8)])
        for s in row: s.shadow = dict(flat=0.25, amt=0.6)
        K.face = 1; K.x = 20
        K.play('bond_poing_leve', fps=12, loop='once', air=True)
        cut('D2', 'PL', 120, cam.cyg(4.0) + 10, 4.0, hc=30)
        D.go(D.move(K, x=48, y=60, dur=10, e='out'))
        sfx('combat/whoosh/whoosh_lourd_02', 0.6, at=K)
        yield 10
        K.play('chute', fps=10, loop='once', air=True)
        D.go(D.move(K, y=0, dur=6, e='in'))
        yield 6
        K.play('reception_lourde_poings_au_sol', fps=12, loop='once', air=False)
        K.y = 0
        log_hit('erzo', 'sol', 4, 'onde', 'poings au sol')
        hitfx(K.x + 6, 2, 4, 'white', 90)
        white(1, delay=1)
        D.fx('ring', 16, 'under', x=K.x + 6, y=1, r0=6, r1=320, flat=0.22, color=(255, 255, 255), width=4.0, alpha=0.9)
        D.decal('crack', K.x + 8, 0, 30); D.decal('crater', K.x + 8, 0, 16)
        D.fx('debris', 30, 'over', x=K.x + 8, y=2, n=18, speed=0.05 * U(), ang=90, spread=120, pal='rock', size=0.7, g=0.002 * U())
        dust(K.x + 8, 0, 'dust_l', layer='over', dur=24)
        pick('combat/chutes/impact_sol_lourd', 8, 1.0, at=K); pick('combat/sol/sol_craque', 6, 0.8, at=K)
        freeze(6)
        yield 6
        for i, s in enumerate(row):
            def pin(s=s, i=i):
                yield 1 + i * 2
                s.bob = False
                log_hit('erzo', s.name, 2, 'onde', 'quille : soufflée par l\'onde de choc')
                hitfx(s.x, s.y + 16, 2, 'white', 70)
                pick('combat/metal/metal_choc', 5, 0.5, at=s)
                yield from D.fly(s, 2.6 + 0.25 * i, 5.5 + (i % 3) * 1.2, g=0.45, floor=-200, maxf=16)
                kill(s, ang=60)
            D.go(pin())
        yield 22
        cam.to(20, 'io', cx=230, zmul=0.9)
        yield 8
        # D3 : GP Erzo qui hurle
        gp(K, 15.0, sx=0.36, eye=0.38, label='D3')
        K.pose('poing_leve_de_face')
        sub('erzo', "ÇA, C'ÉTAIT PLUS QUE QUATRE SECONDES !!!")
        yield 60
        # -------------------------------------------------- E. Hanane (3 éclairs), Sasaki (gadgets), Darky (boule de démolition)
        cur['seq'] = 'E Hanane'
        clear_sents()
        show(HN, K)
        standup(HN, 0, face=1, pose='neutre_poings_sur_hanches')
        standup(K, -46, face=1, pose='gene_se_gratte_la_tete')
        lr_, lh_ = lead_h(HN, 'eclair_du_doigt')
        trio = sents(0, [(80, 40), (120, 70), (150, 30)])
        cut('E1', 'PM', 60, cam.cyg(6.0) + 12, 6.0, hc=26)
        HN.pose('regard_en_coin')
        sub('hanane', "T'as compté sur tes doigts ?", dur=40)
        yield 12
        HN.pose('eclair_du_doigt', 0)
        yield 5
        for j, s in enumerate(trio):
            HN.pose('eclair_du_doigt', 1)
            fx_, fy_ = HN.x + lr_, HN.y + lh_
            D.fx('bolt', 5, 'over', x=fx_, y=fy_, x2=s.x, y2=s.y + 16, n=2, scheme='green', alpha=0.95)
            D.fx('sparks', 8, 'over', x=fx_, y=fy_, n=4, speed=0.006 * U(), scheme='green', ang=0, spread=50)
            log_hit('hanane', s.name, 2, 'eclair', 'éclair du doigt (petites étincelles)')
            hitfx(s.x, s.y + 16, 1, 'green', 0)
            pick('puissance/electricite/arc_electrique', 4, 0.55, at=s)
            s.bob = False
            def drop(s=s):
                yield from D.fly(s, 0.6, 1.2, g=0.5, floor=0)
                kill(s, ang=90)
            D.go(drop())
            freeze(1)
            yield 4
            HN.pose('eclair_du_doigt', 0)
            yield 5
        # une quatrième plonge sur elle par-derrière : elle ne se retourne même pas vraiment
        s4 = sents(4, [(HN.x - 150, 60)], flash=False)[0]
        s4.bob = False
        HN.pose('regard_en_coin')
        D.go(D.move(s4, x=HN.x - 40, y=lh_ - 16, dur=8, e='in'))
        sfx('combat/whoosh/whoosh_moyen_02', 0.5, at=s4)
        cam.to(8, 'out', cx=HN.x - 30)
        yield 6
        HN.face = -1; HN.pose('eclair_du_doigt', 1)
        yield 2
        fx_, fy_ = HN.x - lr_, HN.y + lh_
        D.fx('bolt', 5, 'over', x=fx_, y=fy_, x2=s4.x, y2=s4.y + 16, n=3, scheme='green', alpha=0.95)
        log_hit('hanane', s4.name, 2, 'eclair', 'éclair du doigt, sans se retourner')
        hitfx(s4.x, s4.y + 16, 2, 'green', 180, s4)
        kill(s4, ang=180)
        pick('puissance/electricite/arc_electrique', vol=0.6, at=s4)
        freeze(3)
        yield 8
        HN.face = 1; HN.pose('regard_en_coin')
        yield 8
        cur['seq'] = 'E Sasaki'
        SA.x = -20; SA.y = 75; SA.face = 1; SA.play('vol_en_avant', fps=16, loop='loop')
        low = sents(3, [(40 + 30 * i, 8 + (i % 2) * 10) for i in range(7)])
        cut('E2', 'PM', 70, 52, 5.0, hc=20)
        cam.follow(SA, z=5.0, sp=0.25, offy=-30, offx=20)
        D.go(D.move(SA, dx=230, dur=58, e='lin'))
        sub('sasaki', 'Cadeau !!!', dur=36)
        for j, s in enumerate(low):
            yield 7
            gx, gy = SA.x + 4, SA.y + 8
            def boom(s=s):
                log_hit('sasaki', s.name, 2, 'gadget', 'gadget jaune largué')
                hitfx(s.x, s.y + 16, 2, 'gold', -90)
                kill(s, ang=-90, big=True)
            shot(gx, gy, s.x, s.y + 22, 6, gadget, boom, e='in')
            sfx('combat/whoosh/whoosh_tres_court_01', 0.35, at=SA)
        yield 12
        cur['seq'] = 'E Darky'
        DM.x = 0; DM.y = 70; DM.face = 1; show(DM, SA, HN, K)
        SA.visible = False
        R = 46.0
        line = [(DM.x + R * math.sin(math.radians(a)) + 10, DM.y - 10 - R * math.cos(math.radians(a)) - 16) for a in (-50, -20, 15, 45)]
        balls = sents(9, line)
        cut('E3', 'PM', DM.x + 10, 50, 5.6, hc=18)
        handheld(60, 5, seed=11)
        sub('darky', 'STRIKE, BANDE DE BOULES !!!', pos='cri', dur=46)
        sfx('combat/whoosh/whoosh_lourd_03', 0.7, at=DM)
        n_sw = 22
        hits_at = {}
        for j, a in enumerate((-50, -20, 15, 45)):
            hits_at[int(round((a + 80) / 160 * n_sw))] = j
        for i in range(n_sw + 1):
            ang = -80 + 160 * ease(i / n_sw, 'io')
            bx = DM.x + 10 + R * math.sin(math.radians(ang)); by = DM.y - 10 - R * math.cos(math.radians(ang))
            D.fx('s11_chain', 1, 'over', x0=DM.x + 10, y0=DM.y - 10, x1=bx, y1=by, rot=ang)
            if i in hits_at:
                s = balls[hits_at[i]]
                log_hit('darky', s.name, 3 if hits_at[i] == 3 else 2, 'boule', 'boule de démolition')
                hitfx(bx, by, 3 if hits_at[i] == 3 else 2, 'gold', ang + 90)
                pick('puissance/metal/metal_fracas', 10, 0.6, at=s)
                kill(s, ang=0 if ang < 0 else 20, big=True)
                freeze(1)
            yield 1
        back = sents(13, [(DM.x + R * math.sin(math.radians(a)) + 10, DM.y - 10 - R * math.cos(math.radians(a)) - 16) for a in (55, 10, -35)],
                     flash=True)
        for s_ in back: s_.bob = False
        n_bk = 14
        hits_bk = {int(round((80 - a) / 160 * n_bk)): j for j, a in enumerate((55, 10, -35))}
        for i in range(n_bk + 1):
            ang = 80 - 160 * ease(i / n_bk, 'io')
            bx = DM.x + 10 + R * math.sin(math.radians(ang)); by = DM.y - 10 - R * math.cos(math.radians(ang))
            D.fx('s11_chain', 1, 'over', x0=DM.x + 10, y0=DM.y - 10, x1=bx, y1=by, rot=ang)
            if i in hits_bk:
                s_ = back[hits_bk[i]]
                pw = 3 if hits_bk[i] == 2 else 2
                log_hit('darky', s_.name, pw, 'boule', 'boule de démolition (retour)')
                hitfx(bx, by, pw, 'gold', ang - 90, s_)
                pick('puissance/metal/metal_fracas', vol=0.6, at=s_, coup=pw)
                kill(s_, ang=180, big=True)
                freeze(FRZ[pw] - 1)
            yield 1
        # E4 : deuxième vague : chacun couvre l'autre (montage serré, un contact par plan)
        cur['seq'] = 'E deuxième vague'
        clear_sents()
        show(E, K, A, L, HN, SA, DM)
        beats = [(K, 'direct_gauche', 'white', 'neutre_garde_profil'), (L, 'coup_de_pied_croissant_enflamme', 'fire', 'en_garde'),
                 (A, 'coup_de_pied_retourne', 'red', 'neutre'), (E, 'coup_de_pied_haut', 'blue', 'en_garde_de_face'),
                 (K, 'uppercut_tournoyant', 'white', 'neutre_garde_profil'), (L, 'balayage_et_pied_tournoyant_enflamme', 'fire', 'en_garde'),
                 (A, 'coup_tranchant', 'red', 'neutre'), (E, 'glissade_tacle', 'blue', 'en_garde_de_face')]
        beats2 = [(E, 'coup_de_pied_nonchalant', 'blue', 'en_garde_de_face'), (K, 'grand_direct', 'white', 'neutre_garde_profil'),
                  (L, 'coup_de_pied_croissant', 'fire', 'en_garde'), (A, 'coup_de_pied_haut', 'red', 'neutre'),
                  (K, 'direct_rapide_b', 'white', 'neutre_garde_profil'), (E, 'coup_de_pied_haut', 'blue', 'en_garde_de_face')]
        yield from wave(beats, 0, sasaki=True)
        yield 4
        yield from wave(beats2, 20)
        # E4b : écran partagé en diagonale : Erzo et Luna, deux combats EN MÊME TEMPS
        cur['seq'] = 'E écran partagé'
        clear_sents()
        show(K, L)
        standup(K, -520, face=1, pose='neutre_garde_profil'); standup(L, 520, face=-1, pose='en_garde')
        lrk, lhk = lead_h(K, 'direct_gauche'); lrl, lhl = lead_h(L, 'coup_de_pied_croissant_enflamme')
        sk = sents(0, [(-470, lhk - 16), (-560, lhk - 16), (-450, 30)], flash=False)
        sl_ = sents(3, [(470, lhl - 16), (565, lhl - 16), (455, lhl - 16)], flash=False)
        for s_ in sk + sl_: s_.bob = False
        Lc = D.panel(cx=-505, z=8.0); Rc = D.panel(cx=505, z=8.0)
        Lc.follow(K, z=8.0, sp=0.5); Rc.follow(L, z=8.0, sp=0.5)
        D.split_diag(Lc, Rc, ang=7.0, white={0: 1}, show=[[K] + sk, [L] + sl_])
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), sequence=cur['seq'], plan='E4b', valeur='écran partagé PM x2', z=8.0))
        sfx('combat/whoosh/whoosh_lourd_02', 0.6)

        def fight_k():
            D.go(D.move(sk[0], dx=-14, dur=5, e='in'))
            yield from strike(K, 'direct_gauche', sk[0], power=2, scheme='white', side=-1, fps=22, approach=8)
            yield 2
            D.go(D.move(sk[1], dx=14, dur=5, e='in'))
            yield from strike(K, 'grand_direct', sk[1], power=2, scheme='white', side=1, fps=22, approach=8)
            yield 2
            sk[2].y = 30
            yield from strike(K, 'uppercut_tournoyant', sk[2], power=3, scheme='white', side=-1, fps=20, approach=10)
            K.y = 0

        def fight_l():
            yield 5
            D.go(D.move(sl_[0], dx=14, dur=5, e='in'))
            yield from strike(L, 'coup_de_pied_croissant_enflamme', sl_[0], power=2, scheme='fire', side=1, fps=20, approach=8)
            yield 2
            D.go(D.move(sl_[1], dx=-14, dur=5, e='in'))
            yield from strike(L, 'balayage_et_pied_tournoyant_enflamme', sl_[1], power=2, scheme='fire', side=-1, fps=20, approach=8)
            yield 2
            yield from strike(L, 'dash_enflamme', sl_[2], power=3, scheme='fire', side=1, fps=18, approach=24)
        tk = D.go(fight_k()); tl_ = D.go(fight_l())
        yield 4
        D.go(D.split_set(40, push=0.35, e='io'))
        yield from D.join(tk, tl_)
        yield 6
        D.split_break(dur=10, crack=2, power=1.2)
        sfx('puissance/verre/vitre_brisee_01', 0.8)
        yield 2
        D.panels.clear()
        # Evan en spin dash à travers une rangée
        standup(E, -40, face=1, pose='en_garde_de_face')
        row = sents(0, [(20 + 26 * i, 4 + (i % 2) * 3) for i in range(5)])
        cut('E5', 'PM ras du sol', 40, cam.cyg(5.6) + 4, 5.6, hc=14)
        E.play('spin_dash_boule_etiree', fps=20, loop='once', air=True); E.y = 0
        pick('combat/whoosh/dash_ultra_rapide', 4, 0.7, at=E)
        yield 6
        E.play('boule_roule', fps=24, loop='once', air=True)
        for s_ in row:
            s_.bob = False
            D.go(D.move(E, x=s_.x - 8, dur=3, e='lin'))
            yield 3
            log_hit('evan', s_.name, 2, 'boule', 'Evan en boule')
            hitfx(s_.x - 6, s_.y + 16, 2, 'blue', 0); kill(s_, ang=40); hit_snd(2, True, at=s_)
            E.play('boule_roule', fps=24, loop='once', air=True)
        D.go(D.move(E, dx=30, dur=6, e='out'))
        yield 6
        E.pose('en_garde_de_face'); E.y = 0; E.air = False
        dust(E.x, 0, 'skid', layer='under')
        yield 6
        # -------------------------------------------------- F. Evan : la chaîne de homing attacks jusqu'au ciel
        cur['seq'] = 'F Evan'
        clear_sents()
        show(E, K, L)
        standup(E, 0, face=1, pose='en_garde_de_face')
        ladder = sents(0, [(50, 34), (10, 56), (62, 78), (18, 100), (70, 120), (26, 140), (82, 158)])
        gp(E, 15.0, sx=0.4, eye=0.4, label='F1')
        E.pose('sur_de_lui_yeux_mi_clos')
        sub('evan', 'Trop lents, les boules de Noël.', dur=44)
        S.homing_lock(ladder[0], dur=14)
        yield 22
        cut('F2', 'PM qui monte', 40, 60, 5.4, hc=8, auto_hc=True)
        cam.follow(E, z=5.4, sp=0.4, offy=10)
        E.y = 0
        for k, s in enumerate(ladder):
            s.bob = False
            side = -1 if E.x < s.x else 1
            E.play('saute_monte', fps=18, loop='once', air=True)          # il rebondit jusqu'à la hauteur de la suivante
            D.go(D.move(E, y=s.y, dur=4, e='out'))
            S.homing_lock(s, dur=6)
            yield 4
            pick('combat/whoosh/dash_ultra_rapide', vol=0.5, at=E)
            yield from strike(E, 'homing_attack', s, power=3 if k in (3, 6) else 2, scheme='blue', side=side, fps=26, approach=36,
                              e='out')
        white(1)
        sfx('puissance/explosions/explosion_moyenne_03', 0.6, coup=3)
        yield 4
        E.play('tombe', fps=8, loop='once', air=True)
        cut('F3', 'PL', 40, 110, 4.0, hc=6, auto_hc=True)
        cam.to(26, 'io', cy=cam.cyg(4.0) + 30)
        D.go(D.move(E, x=40, y=0, dur=26, e='in'))
        D.fx('motes', 50, 'screen', n=30, kind='ember', wind=(1.5, -2.2), alpha=0.7, fadeout=20)
        yield 26
        E.play('atterrit', fps=14, loop='once'); E.y = 0
        dust(E.x, 0, 'dust_m', layer='under')
        pick('combat/pas/atterrissage_terre', 2, 0.6, at=E)
        yield 8
        # -------------------------------------------------- G. séparés ; Metallix les prend un par un (chaque coup copié)
        cur['seq'] = 'G séparés'
        # G0 : ils foncent vers la tour, plus que quelques mètres
        show(E, K, L, HN, SA, DM, A)
        for a_, x_, an in ((E, -40, 'court'), (K, -70, 'court'), (L, -100, 'court'), (HN, -130, 'court')):
            a_.x = x_; a_.y = 0; a_.face = 1; a_.play(an, loop='loop')
        SA.x = -160; SA.y = 24; SA.face = 1; SA.play('vol_en_avant', loop='loop'); A.x = -20; A.y = 0; A.pose('neutre')
        DM.x = -190; DM.y = 50
        for a_ in (E, K, L, HN, SA, DM): D.go(D.move(a_, dx=90, dur=44, e='lin'))
        cut('G0', 'PL vers la tour', -30, cam.cyg(4.4) + 30, 4.4, hc=36)
        cam.to(44, 'io', cx=50, zmul=1.10)
        sub('evan', 'On y est presque ! Restez collés !', dur=44)
        pick('combat/pas/course', vol=0.35)
        yield 44
        # G0b : travelling latéral le long de la bande : chacun dégage sa boule au passage de la caméra
        cur['seq'] = 'G ligne droite'
        order = [(E, 'coup_de_pied_haut', 'blue', 'en_garde_de_face'), (K, 'grand_direct', 'white', 'neutre_garde_profil'),
                 (L, 'coup_de_pied_croissant_enflamme', 'fire', 'en_garde'), (A, 'coup_de_pied_retourne', 'red', 'garde_prete'),
                 (HN, None, 'green', 'neutre_poings_sur_hanches')]
        show(*[o[0] for o in order])
        tr = []
        for j, (h_, mv, sc_, ps) in enumerate(order):
            standup(h_, -120 + j * 80, face=1, pose=ps)
            lr_, lh_ = lead_h(h_, mv) if mv else (16, 30)
            s_ = sents(0 + j, [(h_.x + 70, 120)], flash=False)[0]; s_.bob = False
            tr.append(s_)
        cut('G0b', 'PM travelling', -110, cam.cyg(6.0) + 12, 6.0, hc=26)
        cam.to(62, 'lin', cx=230)
        sfx('combat/whoosh/whoosh_lourd_05', 0.5)

        def beat(j, h_, mv, sc_):
            yield 2 + j * 12
            lr_, lh_ = lead_h(h_, mv) if mv else (16, 30)
            s_ = tr[j]
            D.go(D.move(s_, x=h_.x + 40, y=max(4.0, lh_ - 16), dur=6, e='in'))
            yield 6
            if mv:
                yield from strike(h_, mv, s_, power=3 if j == 3 else 2, scheme=sc_, side=-1, fps=24, approach=6)
            else:
                h_.pose('eclair_du_doigt', 1)
                lr2, lh2 = lead_h(h_, 'eclair_du_doigt')
                D.fx('bolt', 4, 'over', x=h_.x + lr2, y=h_.y + lh2, x2=s_.x, y2=s_.y + 16, n=2, scheme='green', alpha=0.95)
                log_hit('hanane', s_.name, 2, 'eclair', 'éclair du doigt au passage')
                hitfx(s_.x, s_.y + 16, 2, 'green', 0, s_); kill(s_, ang=0)
                pick('puissance/electricite/arc_electrique', vol=0.5, at=s_)
        ts_ = [D.go(beat(j, *o[:3])) for j, o in enumerate(order)]
        yield from D.join(*ts_)
        yield 4
        # G1 : deux murs de sentinelles s'abattent entre eux
        for a_, x_ in ((E, 40), (L, 150), (A, 190), (K, 260), (HN, 300), (SA, 330)):
            standup(a_, x_, face=1)
        SA.y = 0; SA.pose('garde_combat'); DM.x = 100; DM.y = 60
        L.pose('en_garde'); A.pose('neutre'); HN.pose('neutre_poings_sur_hanches'); E.pose('en_garde_de_face')
        wall = sents(0, [(95 + (i % 2) * 6, 10 + i * 30) for i in range(5)] + [(225 + (i % 2) * 6, 10 + i * 30) for i in range(5)], flash=False)
        for s in wall:
            s.bob = False; s.by = s.y; s.y += 160
            D.go(D.move(s, y=s.by, dur=7, e='in'))
        cut('G1', 'PE', 180, cam.cyg(3.8) + 26, 3.8, hc=30)
        cam.to(30, 'io', zmul=1.06)
        sfx('combat/whoosh/whoosh_lourd_04', 0.6)
        yield 7
        pick('combat/chutes/impact_sol_lourd', vol=0.8, coup=3)
        for s in wall[::5]: dust(s.x, 0, 'dust_l', layer='under', dur=20)
        cam.shake(45, 8)
        yield 18
        # G1b : Erzo défonce le mur… il en retombe deux autres
        cur['seq'] = 'G le mur'
        clear_sents()
        show(K)
        standup(K, 40, face=1, pose='neutre_garde_profil')
        lr_, lh_ = lead_h(K, 'grand_direct')
        w2 = sents(0, [(96, lh_ - 16), (100, lh_ + 14), (96, lh_ + 44)], flash=False)
        for s in w2: s.bob = False
        cut('G1b', 'PM', 80, cam.cyg(7.0) + 14, 7.0, hc=26)
        handheld(60, 5, seed=21)
        K.pose('arme_le_poing')
        yield 4
        yield from strike(K, 'grand_direct', w2[0], power=3, scheme='white', side=-1, fps=18, approach=8)
        for j, s in enumerate(w2[1:]):
            D.go(D.move(s, y=s.y - 30, dur=5, e='in'))
        yield 4
        nw = sents(5, [(100, 170), (94, 200)], flash=True)
        for j, s in enumerate(nw):
            s.bob = False
            D.go(D.move(s, y=lh_ + 44 + 30 * j, dur=6, e='in'))
        pick('puissance/teleportation/apparition_claque', vol=0.5)
        gp(K, 14.0, sx=0.36, eye=0.38, label='G1c')
        K.pose('colere_garde_face')
        sub('erzo', 'Y en a combien, de ces trucs ?!', dur=44)
        yield 40
        # G1d : chacun dans sa cage ; Metallix se pose au milieu
        show(E, L, A, HN, M)
        clear_sents()
        standup(L, -140, face=1, pose='en_garde'); standup(A, -50, face=1, pose='garde_prete'); standup(HN, 150, face=-1, pose='neutre_poings_sur_hanches')
        standup(E, 240, face=-1, pose='en_garde_de_face')
        CAGE['on'] = True
        for k_, a_ in enumerate((L, A, HN, E)):
            cage(a_, SENT[k_ * 3:k_ * 3 + 3], R=42.0, ph=k_ * 0.9)
        M.x = 50; M.y = 220; M.face = 1; M.pose('descend_bras_ecartes', air=True); M.air = True
        cut('G1d', 'PE', 50, cam.cyg(3.8) + 34, 3.8, hc=32)
        cam.to(36, 'io', zmul=1.08)
        pick('puissance/teleportation/magie_scintille', vol=0.4)
        D.go(D.move(M, y=0, dur=10, e='in'))
        yield 10
        M.air = False; M.y = 0; M.pose('atterrit_accroupi')
        D.fx('ring', 14, 'under', x=M.x, y=1, r0=6, r1=180, flat=0.22, color=(255, 255, 255), width=3.5, alpha=0.85)
        dust(M.x - 20, 0, 'dust_l', layer='over', dur=22); dust(M.x + 20, 0, 'dust_l', layer='over', dur=22, flip=True)
        D.decal('crack', M.x, 0, 22)
        sfx('tech/pas_robot/robot_ecrase_sol_01', 0.9, coup=3) if 'tech/pas_robot/robot_ecrase_sol_01' in CAT_SFX else pick('combat/pas/reception_tres_lourde', vol=0.9, coup=3)
        cam.shake(50, 9)
        yield 16
        M.pose('defi_trois_quarts')
        yield 8
        gp(M, 13.0, sx=0.55, eye=0.38, label='G1e')
        S.eyes(M, 1.0, 34)
        sub('metallix', 'Un. Par. Un.', dur=36)
        yield 36
        CAGE['on'] = False
        # Metallix choisit : une cible à la fois
        S.scan(34, target=E, who='evan', lock_at=6, card=dict(threat='CIBLE 1/1 : PROPRIÉTAIRE', t0=12),
               roles=[('evan', 'cible'), ('ashura', ''), ('luna', ''), ('erzo', ''), ('hanane', ''), ('sasaki', ''), ('darky', '')],
               roles_label='UNE CIBLE À LA FOIS')
        sfx('tech/scan/scanner_rapide_01', 0.5)
        yield 34
        clear_sents()
        # -------------------------------------------------- G2. Evan contre Metallix : vitesse contre vitesse copiée
        cur['seq'] = 'G Evan copié'
        show(E, M)
        standup(E, -50, face=1, pose='en_garde_de_face')
        M.x = 50; M.y = 0; M.face = -1; M.pose('garde'); M.air = False
        gp(E, 14.0, sx=0.38, eye=0.38, label='G2a')
        E.pose('pointe_du_doigt_dynamique')
        sub('evan', 'Viens là, le grille-pain.', dur=38)
        yield 30
        E.pose('en_garde_de_face')
        cut('G2', 'PM', 0, cam.cyg(8.0) + 8, 8.0, hc=26)
        cam.follow(E, M, z=8.0, sp=0.4)
        handheld(200, 4, seed=13)
        yield 5
        # 1. dash + coup de pied paré
        dash(E, M.x - 46, n=5, anim='sprint', fps=24)
        yield 5
        yield from strike(E, 'coup_de_pied_haut', M, power=1, scheme='blue', side=-1, fps=22, approach=6, blocked='garde')
        yield 1
        # 2. le contre de Metallix passe dans le vide : Evan a disparu… derrière lui
        M.play('direct_en_fente', fps=22, loop='once'); pick('combat/whoosh/whoosh_rapide', vol=0.5, at=M)
        yield 2
        blink(E, M.x + 30, face=-1)
        E.pose('en_garde_de_face')
        yield 3
        # 3. coup de pied dans le dos (moyen : recul 0,9 H)
        yield from strike(E, 'coup_de_pied_nonchalant', M, power=2, scheme='blue', side=1, fps=22, approach=6)
        yield 2
        # 4. Metallix se retourne en revers… Evan se baisse
        M.face = -1
        M.play('revers_tournoyant', fps=20, loop='once'); pick('combat/whoosh/whoosh_moyen', vol=0.55, at=M)
        E.play('s_accroupit', fps=24, loop='once')
        yield 6
        M.pose('garde')
        # 5. homing attack (lourd) : Metallix projeté, il glisse sur les talons
        E.y = 0
        S.homing_lock(M, dur=6)
        yield 3
        yield from strike(E, 'homing_attack', M, power=3, scheme='blue', side=1, fps=24, approach=26)
        yield 4
        E.pose('en_garde_de_face'); E.y = 0; E.air = False
        yield 10
        # copie : le noyau s'allume
        gp(M, 12.0, sx=0.5, eye=0.4, label='G2b')
        M.pose('se_ramasse')
        S.core(M, 1.0, 26); S.core_blip(M, dur=6); S.eyes(M, 1.0, 26)
        S.scan(26, tint=0.0, copy=dict(label='VITESSE DU PROPRIÉTAIRE', who='evan', t0=2, fill=10), max_s=1.0)
        sfx('tech/glitch/modem_connexion_01', 0.35, dur=0.8, fo=0.3)
        pick('tech/bips/bip_appareil', vol=0.4)
        yield 26
        # 6. il a sa vitesse : disparaît, réapparaît dans sa figure, rafale
        standup(E, 40, face=-1, pose='en_garde_de_face')
        M.x = -40; M.y = 0; M.face = 1; M.pose('garde')
        cut('G2c', 'PM', 0, cam.cyg(8.5) + 8, 8.5, hc=26)
        cam.follow(E, M, z=8.5, sp=0.45)
        yield 3
        blink(M, E.x - 28, face=1, scheme='red')
        M.trail_n = 4; M.trail_alpha = 0.5; M.trail_step = 1; M.trail_sil = (255, 120, 60)
        yield 2
        yield from strike(M, 'direct_en_fente', E, power=2, scheme='red', side=-1, fps=22, approach=10, metal=False)
        blink(M, E.x - 26, face=1, scheme='red')
        yield 1
        yield from strike(M, 'second_direct', E, power=2, scheme='red', side=-1, fps=22, approach=8, metal=False)
        yield 1
        # Evan contre-attaque… paré
        E.pose('en_garde_de_face')
        yield from strike(E, 'coup_de_pied_haut', M, power=1, scheme='blue', side=1, fps=24, approach=6, blocked='garde')
        yield 1
        # coup de genou : Evan décolle
        M.air = True
        knee_st = {}

        def knee_react(V, Att, p):
            tint(V, 'qWrq')
            V.play('projete_culbute', fps=12, loop='once', air=True)
            x0_, y0_ = V.x, V.y
            knee_st['x0'], knee_st['y0'] = x0_, y0_

            def up():
                for i in range(1, 11):
                    u = 1 - (1 - i / 10) ** 2
                    V.x = x0_ + 38 * u; V.y = y0_ + 74 * u
                    yield 1
                knee_st['top'] = (V.x, V.y)
            D.go(up())
        yield from strike(M, 'coup_de_genou', E, power=3, scheme='red', side=-1, fps=20, approach=12, metal=False, react=knee_react)
        cam.free()
        cam.to(10, 'out', cy=cam.cy + 40, cx=E.x + 20)
        yield 3
        # il le poursuit en vol et l'écrase au sol (coup qui conclut le duel)
        M.play('fonce_en_vol', fps=16, loop='once', air=True)
        D.go(D.move(M, x=knee_st['x0'] + 38 - 30, y=knee_st['y0'] + 74 - 8, dur=6, e='out'))
        sfx('combat/whoosh/dash_ultra_rapide_02', 0.6, at=M)
        yield 7
        E.raw('r15_7', air=True)

        def smash(V, Att, p):
            tint(V, 'qWrq')
            x0_, y0_ = V.x, V.y

            def down():
                V.play('projete_culbute', fps=16, loop='once', air=True)
                for i in range(1, 6):
                    V.x = x0_ + 20 * i / 5; V.y = y0_ * (1 - i / 5)
                    yield 1
                V.y = 0
                D.decal('crater', V.x, 0, 22)
                D.fx('debris', 26, 'over', x=V.x, y=2, n=16, speed=0.05 * U(), ang=60, spread=70, pal='rock', size=0.7, g=0.002 * U())
                dust(V.x, 0, 'dust_xl', layer='over', dur=26)
                D.fx('ring', 14, 'under', x=V.x, y=1, r0=6, r1=140, flat=0.22, color=(255, 255, 255), width=3.0, alpha=0.8)
                cam.shake(40, 8)
                pick('combat/chutes/impact_sol_lourd', vol=1.0, at=V, coup=3); pick('combat/sol/sol_craque', vol=0.7, at=V)
                for i in range(1, 5):
                    V.y = 14 * math.sin(math.pi * i / 5); V.x += 3
                    yield 1
                V.y = 0
                V.pose('accroupi_atterrissage_de_face', air=False)
                trail(V, 10, every=2, kind='dust_s', scale=1.0)
                pick('combat/chutes/glissade_terre', vol=0.5, at=V)
                x1 = V.x
                for i in range(1, 11):
                    V.x = x1 + 30 * (1 - (1 - i / 10) ** 3)
                    yield 1
                V.pose('sonne_assis', air=False)
            D.go(down())
        yield from strike(M, 'coup_de_poing_aerien', E, power=4, scheme='red', side=-1, fps=22, approach=10, metal=False, react=smash)
        M.trail_n = 0
        cut('G2d', 'PL qui suit', E.x + 10, cam.cyg(5.5) + 30, 5.5, hc=30)
        cam.to(16, 'io', cx=E.x + 30, cy=cam.cyg(5.5) + 10)
        yield 26
        M.air = False; M.y = 0; M.x = E.x - 40; M.face = 1; M.pose('neutre')
        gp(M, 13.0, sx=0.45, eye=0.38, label='G2e')
        sub('metallix', 'Copié.', dur=30)
        yield 30
        gp(E, 15.0, sx=0.42, eye=0.4, label='G2f')
        E.pose('sonne_assis')
        D.fx('puff', 40, 'over', x=E.x, y=4, kind='dust_m', scale=0.5, vy=0.2, alpha=0.5)
        sub('evan', "Il m'a volé mon style, l'enfoiré…", dur=48)
        yield 48
        # -------------------------------------------------- G3. Luna : deux échanges, la comète, la boule de feu copiée et renvoyée
        cur['seq'] = 'G Luna copiée'
        show(L, M)
        standup(L, 0, face=1, pose='en_garde')
        M.x = 110; M.y = 0; M.face = -1; M.pose('garde')
        cut('G3', 'PM', 55, cam.cyg(7.5) + 10, 7.5, hc=28)
        cam.follow(L, M, z=7.5, sp=0.4)
        handheld(150, 4, seed=17)
        L.x = 60
        yield from strike(L, 'coup_de_pied_croissant_enflamme', M, power=1, scheme='fire', side=-1, fps=20, approach=12, blocked='garde')
        yield 1
        yield from strike(M, 'second_direct', L, power=1, scheme='red', side=1, fps=20, approach=8, blocked='en_garde')
        yield 1
        yield from strike(L, 'balayage_et_pied_tournoyant_enflamme', M, power=2, scheme='fire', side=-1, fps=20, approach=8)
        yield 2
        # Metallix riposte : Luna saute par-dessus en salto et retombe à distance
        M.pose('garde')
        M.play('direct_en_fente', fps=22, loop='once'); pick('combat/whoosh/whoosh_rapide', vol=0.5, at=M)
        L.play('salto', fps=20, loop='once', air=True)
        D.go(D.move(L, x=L.x - 60, y=26, dur=6, e='out'))
        yield 6
        D.go(D.move(L, y=0, dur=4, e='in'))
        yield 4
        L.pose('en_garde'); L.y = 0; L.air = False
        dust(L.x, 0, 'dust_s', layer='under')
        L.play('lance_boule_de_feu', fps=18, loop='once')
        pick('puissance/feu/allumage_chalumeau', vol=0.45, at=L)
        yield 8
        lrL, lhL = L.sh.lead_point(L.sh.anim('lance_boule_de_feu')['frames'][5], L.sh.anim('lance_boule_de_feu')['faces'], False)
        x0_, y0_ = L.x + lrL, L.y + lhL
        mx_, my_ = center(M)

        def fb_hit():
            log_hit('luna', 'metallix', 3, 'boule de feu', 'boule de feu de Luna -> copiée')
            hitfx(M.x - 6, my_, 3, 'fire', 0, M); tint(M, 'qWrq'); S.core(M, 1.0, 10)
            recoil(M, 1, 0.6, 6)
            pick('puissance/feu/boule_de_feu', vol=0.7, at=M); pick('combat/metal/metal_sourd', vol=0.6, at=M, coup=3)
        shot(x0_, y0_, M.x - 8, my_, 7, fireball, fb_hit)
        pick('puissance/feu/boule_de_feu', vol=0.6, at=L)
        yield 8
        freeze(6)
        yield 6
        S.core(M, 1.0, 20)
        S.scan(20, tint=0.0, copy=dict(label='FEU (STAFF)', who='luna', t0=1, fill=8), max_s=1.0)
        pick('tech/bips/bip_appareil', vol=0.4)
        yield 12
        M.pose('main_tendue')
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)

        def fb_back():
            log_hit('metallix', 'luna', 3, 'boule de feu', 'la même boule de feu, renvoyée')
            hitfx(L.x + 4, L.y + 24, 3, 'fire', 180, L, metal=False)
            tint(L, 'qWrq')
            pick('puissance/feu/boule_de_feu', vol=0.75, at=L); pick('combat/coups/coup_poing_lourd', vol=0.8, at=L, coup=3)
            project(L, -1, 1.5, follow=True, after=lambda V: V.pose('accroupie_de_face_reception'))
        shot(M.x - lrM, M.y + lhM, L.x + 6, L.y + 24, 5, lambda x, y, i, a: fireball(x, y, i, a, k=1.3), fb_back)
        yield 6
        freeze(7)
        yield 30
        # -------------------------------------------------- G4. Ashura : chaos control… copié
        cur['seq'] = 'G Ashura copié'
        show(A, M)
        standup(A, -40, face=1, pose='garde_prete')
        M.x = 60; M.y = 0; M.face = -1; M.pose('garde')
        cut('G4', 'PM', 10, cam.cyg(8.0) + 8, 8.0, hc=26)
        cam.follow(A, M, z=8.0, sp=0.4)
        handheld(130, 4, seed=19)
        A.x = 10
        yield from strike(A, 'coup_tranchant', M, power=1, scheme='red', side=-1, fps=20, approach=12, blocked='garde')
        yield 1
        M.play('direct_en_fente', fps=20, loop='once'); pick('combat/whoosh/whoosh_rapide', vol=0.5, at=M)
        yield 2
        A.play('chaos_control_disparition_sol', fps=24, loop='once')
        pick('puissance/teleportation/teleport_whoosh', vol=0.4, at=A)
        yield 5
        A.x = M.x + 40; A.face = -1
        A.play('chaos_control_reapparition_sol', fps=26, loop='once')
        pick('puissance/teleportation/apparition_claque', vol=0.4, at=A)
        yield 4
        yield from strike(A, 'coup_de_pied_retourne', M, power=3, scheme='red', side=1, fps=22, approach=10)
        S.core(M, 1.0, 10)
        yield 4
        S.scan(18, tint=0.0, copy=dict(label='CHAOS CONTROL', who='ashura', t0=1, fill=8), max_s=1.0)
        yield 14
        # ils disparaissent tous les deux : coups parés de chaque côté, de plus en plus vite
        M.pose('garde'); M.y = 0
        A.play('chaos_control_disparition_sol', fps=26, loop='once'); pick('puissance/teleportation/teleport_whoosh', vol=0.4, at=A)
        yield 4
        A.warp(M.x - 36); A.face = 1; A.play('chaos_control_reapparition_sol', fps=28, loop='once')
        yield 3
        yield from strike(A, 'coup_tranchant', M, power=1, scheme='red', side=-1, fps=24, approach=6, blocked='garde')
        M.alpha = 0.0; D.glitch(1, 0.5)
        yield 2
        M.alpha = 1.0; M.warp(A.x + 40); M.face = -1; A.face = 1
        yield 1
        yield from strike(M, 'direct_en_fente', A, power=1, scheme='red', side=1, fps=24, approach=8, blocked='garde_prete')
        A.play('chaos_control_disparition_sol', fps=28, loop='once')
        yield 3
        A.warp(M.x - 34, 26); A.air = True; A.face = 1
        A.play('chaos_control_apparition_air', fps=28, loop='once', air=True)
        yield 3
        yield from strike(A, 'vrille_coup_de_pied_aerien', M, power=2, scheme='red', side=-1, fps=22, approach=6,
                          react=lambda V, Att, p: (tint(V, 'qWq'), recoil(V, 1, 0.5, 5)))
        D.go(D.move(A, y=0, dur=5, e='in'))
        yield 5
        A.air = False; A.y = 0
        # Metallix disparaît à son tour et frappe là où Ashura ne regarde pas
        A.pose('garde_prete'); A.face = -1
        M.alpha = 0.0
        D.glitch(2, 0.7)
        sfx('tech/glitch/interference_hf_02', 0.4)
        yield 4
        M.alpha = 1.0; M.warp(A.x + 34); M.face = -1; A.face = 1; A.pose('surprise')
        D.fx('ring', 6, 'under', x=M.x, y=20, r0=3, r1=22, flat=1.0, color=(60, 60, 255), width=2.0, alpha=0.8)
        yield 2
        yield from strike(M, 'revers_de_main_de_face', A, power=3, scheme='red', side=1, fps=18, approach=6, metal=False,
                          react=lambda V, Att, p: (tint(V, 'qWrq'), project(V, -1, 1.5, follow=True,
                                                                             after=lambda W_: W_.pose('garde_basse_apres_releve'))))
        yield 26
        # -------------------------------------------------- G5. Erzo : « IGNORÉ » (sa force ne vient d'aucun rôle)… mais elle dort
        cur['seq'] = 'G Erzo ignoré'
        show(K, M)
        standup(K, -10, face=1, pose='neutre_garde_profil')
        M.x = 50; M.y = 0; M.face = -1; M.pose('garde')
        cut('G5', 'PM', 20, cam.cyg(8.0) + 8, 8.0, hc=26)
        cam.follow(K, M, z=8.0, sp=0.4)
        handheld(130, 4, seed=23)
        yield from strike(K, 'direct_gauche', M, power=1, scheme='white', side=-1, fps=22, approach=16, blocked='garde')
        yield 1
        yield from strike(M, 'coup_de_pied_frontal', K, power=2, scheme='red', side=1, fps=20, approach=8, metal=False)
        yield 3
        K.pose('neutre_garde_profil')
        small = lambda V, Att, p: (tint(V, 'q'), recoil(V, Att.face, 0.25, 4, hurt=False))
        yield from strike(K, 'direct_rapide_b', M, power=2, scheme='white', side=-1, fps=24, approach=14, react=small)
        yield from strike(K, 'direct_gauche', M, power=2, scheme='white', side=-1, fps=26, approach=8, react=small)
        yield from strike(K, 'direct_rapide_b', M, power=2, scheme='white', side=-1, fps=26, approach=8, react=small)
        yield 1
        yield from strike(K, 'grand_direct', M, power=3, scheme='white', side=-1, fps=18, approach=16,
                          react=lambda V, Att, p: (tint(V, 'qWq'), recoil(V, 1, 0.5, 6)))
        S.scan(22, tint=0.0, msg=dict(text='ANALYSE', mode='analyse', then='DONNÉES INCOMPLÈTES — IGNORÉ', t_switch=8, stable_at=12),
               max_s=1.0)
        sfx('tech/bips/erreur_buzz_jeu_01', 0.4)
        yield 14
        M.pose('neutre')
        gp(K, 14.0, sx=0.36, eye=0.38, label='G5b')
        K.pose('menace_poing_camera')
        sub('erzo', 'Même pas une égratignure ?!', dur=40)
        yield 34
        cut('G5c', 'PM', 20, cam.cyg(8.0) + 8, 8.0, hc=26)
        K.pose('neutre_garde_profil'); K.x = M.x - 34
        cam.follow(K, M, z=8.0, sp=0.4)
        yield 2
        yield from strike(M, 'revers_de_main_de_face', K, power=3, scheme='red', side=1, fps=18, approach=6, metal=False,
                          react=lambda V, Att, p: (tint(V, 'qWrq'), project(V, -1, 1.5, follow=True)))
        yield 24
        # -------------------------------------------------- G5h. Hanane : une étincelle… MENACE : NÉGLIGEABLE
        cur['seq'] = 'G Hanane'
        show(HN, M)
        standup(HN, -30, face=1, pose='pointe_du_doigt')
        M.x = 70; M.y = 0; M.face = -1; M.pose('garde')
        cut('G5h', 'PM', 20, cam.cyg(7.5) + 10, 7.5, hc=26)
        cam.follow(HN, M, z=7.5, sp=0.4)
        yield 4
        HN.pose('eclair_du_doigt', 1)
        lr_, lh_ = lead_h(HN, 'eclair_du_doigt')
        mx_, my_ = center(M)
        D.fx('bolt', 4, 'over', x=HN.x + lr_, y=HN.y + lh_, x2=M.x - 8, y2=my_, n=2, scheme='green', alpha=0.95)
        log_hit('hanane', 'metallix', 1, 'eclair', 'petite étincelle : sa force dort encore')
        hitfx(M.x - 8, my_, 1, 'green', 0, M)
        pick('puissance/electricite/arc_electrique', vol=0.5, at=M)
        yield 4
        HN.pose('pointe_du_doigt')
        S.scan(26, target=HN, who='hanane', lock_at=2, card=dict(threat='MENACE : NÉGLIGEABLE', t0=4), max_s=1.0)
        sfx('tech/scan/scanner_rapide_02', 0.4) if 'tech/scan/scanner_rapide_02' in CAT_SFX else pick('tech/scan/scanner_rapide', vol=0.4)
        yield 22
        HN.pose('regard_en_coin')
        yield 6
        blink(M, HN.x + 32, face=-1, scheme='red')
        yield 1
        yield from strike(M, 'revers_main_ouverte_trois_quarts', HN, power=3, scheme='red', side=1, fps=20, approach=6, metal=False)
        yield 22
        # -------------------------------------------------- G5d. Darky : la boule de démolition rattrapée d'une main
        cur['seq'] = 'G Darky'
        show(M, DM, SA)
        standup(SA, 150, face=-1, pose='se_protege_peur')
        M.x = 50; M.y = 0; M.face = 1; M.air = False
        M.play('marche', fps=10, loop='loop')
        DM.x = -30; DM.y = 70; DM.face = 1; DM.rot = 0
        cut('G6pre', 'PM', 40, cam.cyg(5.6) + 26, 5.6, hc=26)
        D.go(D.move(M, dx=24, dur=40, e='lin'))
        pick('tech/pas_robot/pas_robot_lourd', vol=0.5, at=M)
        yield 6
        sub('darky', 'HÉ ! LA BOÎTE DE CONSERVE !', pos='cri', dur=36)
        yield 26
        M.pose('regard_bas'); M.face = -1
        # le coup de boule : la chaîne part de la soucoupe, la boule arrive dans sa main
        M.pose('main_tendue')
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        hxM, hyM = M.x + M.face * lrM, M.y + lhM
        ax_, ay_ = DM.x + 10, DM.y - 10
        L_ = math.hypot(hxM - ax_, hyM - ay_)
        a_end = math.degrees(math.atan2(hxM - ax_, -(hyM - ay_)))
        sfx('combat/whoosh/whoosh_lourd_03', 0.7, at=DM)
        n_sw = 9
        for i in range(n_sw + 1):
            ang = 200 + (a_end - 200) * ease(i / n_sw, 'in')
            bx = ax_ + L_ * math.sin(math.radians(ang)); by = ay_ - L_ * math.cos(math.radians(ang))
            D.fx('s11_chain', 1, 'over', x0=ax_, y0=ay_, x1=bx, y1=by, rot=ang)
            if i < n_sw: yield 1
        log_hit('darky', 'metallix', 2, 'parade', 'Metallix rattrape la boule de démolition d\'une main')
        hitfx(hxM, hyM, 2, 'gold', 180, M, blanc=False)
        pick('combat/metal/metal_clang_fonte', vol=0.9, at=M, coup=3)
        D.go(D.move(M, dx=-5, dur=4, e='out'))

        def hold_chain(n, pull=None):
            def g():
                for i in range(n):
                    lr2, lh2 = M.sh.lead_point(M.gk, M.faces, M.air)
                    hx2, hy2 = M.x + M.face * lr2, M.y + lh2
                    D.fx('s11_chain', 1, 'over', x0=DM.x + 10, y0=DM.y - 10, x1=hx2, y1=hy2,
                         rot=math.degrees(math.atan2(hx2 - DM.x - 10, -(hy2 - DM.y + 10))))
                    yield 1
            return now(g(), 'fx')
        hold_chain(4)
        freeze(4)
        yield 4
        gp(DM, 13.0, sx=0.4, eye=0.42, label='G6pre2', eye_k=0.8)
        DM.jit = 0.8
        hold_chain(30)
        sub('darky', '…Oh merde.', dur=30)
        yield 30
        # il tire sur la chaîne : la soucoupe arrive… dans son pied
        cut('G6pre3', 'PM', (DM.x + M.x) / 2, cam.cyg(6.0) + 22, 6.0, hc=26)
        hold_chain(6)
        D.go(D.move(DM, x=M.x - 46, y=34, dur=6, e='in'))
        pick('combat/whoosh/whoosh_lourd', vol=0.7, at=DM)
        yield 6
        M.pose('garde')

        def dm_crash(V, Att, p):
            V.jit = 2.5
            x0_, y0_ = V.x, V.y
            cam.follow(V, z=6.0, sp=0.45)

            def fly_():
                for i in range(1, 13):
                    u = 1 - (1 - i / 12) ** 2
                    V.x = x0_ - 150 * u; V.y = max(14.0, y0_ + 30 * 4 * (i / 12) * (1 - i / 12) - 20 * u)
                    V.rot = 22 * math.sin(i * 0.9)
                    yield 1
                V.rot = -14; V.y = 14
                D.fx('puff', 18, 'over', x=V.x, y=V.y, kind='fire_m', scale=0.9)
                D.fx('debris', 28, 'over', x=V.x, y=V.y, n=14, speed=0.045 * U(), ang=120, spread=90, pal='metal', size=0.6, g=0.0016 * U())
                dust(V.x, 0, 'dust_l', layer='over', dur=24)
                D.decal('crater', V.x, 0, 26)
                cam.shake(50, 9)
                pick('puissance/explosions/explosion_petite', vol=0.7, at=V, coup=3); pick('puissance/metal/metal_ecrase', vol=0.8, at=V)
                smoke_col(V.x + 6, V.y + 20, 120)
                pick('combat/chutes/glissade_pierre', vol=0.5, at=V)
                trail(V, 8, every=2, kind='dust_m')
                x1 = V.x
                for i in range(1, 9):
                    V.x = x1 - 18 * (1 - (1 - i / 8) ** 3)
                    yield 1
            D.go(fly_())
        yield from strike(M, 'coup_de_pied_frontal', DM, power=3, scheme='red', side=1, fps=20, approach=6, react=dm_crash)
        yield 22
        gp(DM, 12.0, sx=0.42, eye=0.42, label='G6pre4', eye_k=0.8)
        sub('darky', 'MA CAISSE !!! ENFOIRÉ !!!', pos='cri', dur=40)
        yield 40
        # G6 : Ashura et Luna ensemble : « Chaos… et feu ! » — une seule donnée, copiée d'un bloc, renvoyée sur toute la bande
        cur['seq'] = 'G chaos et feu'
        show(A, L, M, E, K, HN, SA, DM)
        standup(A, -60, face=1, pose='determine_face'); standup(L, -30, face=1, pose='en_garde')
        standup(E, -120, face=1, pose='en_garde_de_face'); standup(K, -150, face=1, pose='neutre_garde_profil')
        standup(HN, -180, face=1, pose='neutre_poings_sur_hanches'); standup(SA, -205, face=1, pose='garde_combat')
        DM.x = -250; DM.y = 50
        smoke_col(DM.x + 6, DM.y + 18, 60)
        # G6a : à deux sur lui, de chaque côté
        show(A, L, M)
        standup(A, 20, face=1, pose='garde_prete'); standup(L, 110, face=-1, pose='en_garde')
        M.x = 66; M.y = 0; M.face = -1; M.pose('garde'); M.air = False
        cut('G6a', 'PM', 65, cam.cyg(7.5) + 10, 7.5, hc=26)
        cam.follow(A, L, M, z=7.5, sp=0.4)
        handheld(80, 4, seed=29)
        yield 3
        yield from strike(A, 'coup_de_pied_haut', M, power=1, scheme='red', side=-1, fps=22, approach=8, blocked='garde')
        M.face = 1
        yield from strike(L, 'coup_de_pied_croissant_enflamme', M, power=2, scheme='fire', side=1, fps=22, approach=8,
                          react=lambda V, Att, p: (tint(V, 'qWq'), recoil(V, -1, 0.4, 5)))
        M.face = -1; M.pose('garde')
        yield from strike(A, 'coup_tranchant', M, power=2, scheme='red', side=-1, fps=22, approach=8,
                          react=lambda V, Att, p: (tint(V, 'qWq'), recoil(V, 1, 0.4, 5)))
        M.face = 1; M.pose('garde')
        yield from strike(L, 'balayage_et_pied_tournoyant_enflamme', M, power=1, scheme='fire', side=1, fps=22, approach=8, blocked='garde')
        yield 1
        # il s'envole d'un coup (vitesse copiée)
        blink(M, 140, 30, face=-1, scheme='red'); M.pose('vol'); M.air = True
        S.thrusters(M, 40, power=0.8)
        yield 8
        show(A, L, M, E, K, HN, SA, DM)
        standup(A, -60, face=1, pose='determine_face'); standup(L, -30, face=1, pose='en_garde')
        gp(A, 15.0, sx=0.4, eye=0.38, label='G6')
        A.pose('determine_face')
        sub('ashura', 'Luna. Ensemble.')
        yield 36
        gp(L, 13.0, sx=0.62, eye=0.4, label='G6b')
        L.pose('en_garde')
        sub('luna', 'Chaos… et feu !', pos='cri')
        aA = aura_on(A, 'red', 60, 0.8); aL = aura_on(L, 'fire', 60, 0.8)
        pick('puissance/charge/montee_puissance', 3, 0.5)
        yield 30
        cut('G6c', 'PM', 40, cam.cyg(4.6) + 20, 4.6, hc=26)
        L.play('lance_boule_de_feu', fps=18, loop='once'); A.play('chaos_magic_sol', fps=20, loop='once')
        yield 8
        mx_, my_ = center(M)
        cx0, cy0 = L.x + 14, 24

        def cf_hit():
            log_hit('ashura+luna', 'metallix', 4, 'chaos+feu', 'une seule boule rouge et noire')
            hitfx(M.x - 8, my_, 4, 'red', 0, M); S.core(M, 1.0, 14); white(1, delay=1)
            pick('puissance/explosions/explosion_moyenne', 13, 0.8, at=M, coup=4)
        shot(cx0, cy0, M.x - 10, my_, 12, lambda x, y, i, a: fireball(x, y, i, a, k=1.6, chaos=True), cf_hit)
        pick('puissance/feu/boule_de_feu', 5, 0.7)
        yield 13
        freeze(4)
        yield 4
        S.scan(30, tint=0.0, copy=dict(label='CHAOS + FEU', who='ashura', t0=1, fill=10), max_s=1.2)
        pick('tech/bips/bip_appareil', 3, 0.4)
        sfx('tech/glitch/champ_electromagnetique_02', 0.4)
        yield 26
        cut('G6d', 'GP', M.x, M.y + 30, 12.0, hc=16)
        M.pose('main_tendue_tete_haute')
        S.eyes(M, 1.0, 30); S.core(M, 1.0, 30)
        D.fx('orb', 26, 'over', x=M.x - 18, y=M.y + 28, r=16, scheme=((20, 0, 40), (40, 40, 230), (10, 0, 150)), alpha=0.95, fadein=8)
        pick('puissance/charge/montee_puissance', 3, 0.6)
        yield 24
        cut('G6e', 'PE', -60, cam.cyg(3.6) + 30, 3.6, hc=32)
        mx_, my_ = M.x - 20, M.y + 28
        band = [A, L, E, K, HN, SA]

        def boom_band():
            log_hit('metallix', 'la bande', 4, 'chaos+feu', 'renvoyée en plus gros sur toute la bande')
            hitfx(-110, 20, 4, 'red', 180); white(2)
            D.fx('puff', 30, 'over', x=-110, y=10, kind='fire_xl', scale=1.4)
            D.fx('puff', 50, 'over', delay=6, x=-110, y=20, kind='smoke_xl', scale=1.3, vy=0.4, alpha=0.8)
            D.fx('ring', 16, 'under', x=-110, y=2, r0=10, r1=300, flat=0.25, color=(80, 60, 255), width=5, alpha=0.9)
            D.decal('crater', -110, 0, 40)
            sfx('puissance/explosions/explosion_enorme_01', 0.95, coup=4)
            for j, a_ in enumerate(band):
                d_ = 1 if a_.x > -110 else -1
                log_hit('metallix', a_.name, 3, 'explosion', 'projeté par la boule renvoyée')
                tint(a_, 'qWrq')
                an = {'ashura': 'projete_en_arriere', 'luna': 'projetee_en_arriere', 'evan': 'projete_culbute', 'erzo': 'projete_roule_sonne',
                      'hanane': None, 'sasaki': 'projete_et_culbute'}[a_.char]
                if a_.char == 'hanane': a_.pose('touchee')
                launch(a_, d_ * (2.5 + j * 0.4), 5.0 + (j % 3), g=0.45, anim=an, fps=14)
            DM.jit = 2.0
            D.go(D.move(DM, dx=-40, dy=-20, dur=14, e='out'))
        shot(mx_, my_, -110, 20, 12, lambda x, y, i, a: fireball(x, y, i, a, k=2.6, chaos=True), boom_band)
        sfx('combat/whoosh/whoosh_lourd_05', 0.8)
        yield 13
        cam.shake(60, 14)
        freeze(5)
        yield 40
        # -------------------------------------------------- H. les rôles retirés en plein saut ; la flamme qui meurt
        cur['seq'] = 'H rôles retirés'
        show(A, L, M, E)
        standup(A, -40, face=1, pose='neutre'); standup(L, -10, face=1, pose='en_garde'); standup(E, -110, face=1, pose='en_garde_de_face')
        M.x = 120; M.y = 40; M.face = -1; M.pose('vol')
        cut('H1', 'PM', 30, cam.cyg(4.8) + 26, 4.8, hc=26)
        aA = aura_on(A, 'red', 40, 0.9); aL = aura_on(L, 'fire', 40, 0.9)
        A.play('saute', fps=14, loop='once', air=True); L.pose('saute_ressort', air=True)
        D.go(D.move(A, x=20, y=50, dur=14, e='out')); D.go(D.move(L, x=40, y=46, dur=14, e='out'))
        sfx('combat/whoosh/whoosh_moyen_01', 0.6)
        yield 10
        S.notify('ashura', 'RÔLE STAFF : RETIRÉ', dur=110, role='staff', title='Ashura', slot=0)
        S.notify('luna', 'RÔLE STAFF : RETIRÉ', dur=104, role='staff', title='Luna', slot=1, delay=6)
        sfx('tech/bips/acces_refuse_buzzer_01', 0.5)
        yield 4
        for e_ in (aA, aL): e_['dur'] = D.f - e_['t0'] + 1
        for a_ in (A, L):
            D.fx('puff', 14, 'over', x=a_.x, y=a_.y + 16, kind='smoke_m', scale=0.6, alpha=0.6)
            a_.mul = (0.7, 0.7, 0.7)
        pick('puissance/charge/descente_puissance', 6, 0.6)
        sfx('puissance/feu/gresillement_extinction_01', 0.5, at=L)
        yield 4
        A.play('tombe', fps=10, loop='once', air=True); L.play('chute_bras_ecartes', fps=8, loop='once', air=True)
        D.go(D.move(A, y=0, dur=12, e='in')); D.go(D.move(L, y=0, dur=13, e='in'))
        yield 12
        A.mul = L.mul = None
        A.play('rebond_au_sol', fps=12, loop='once'); L.play('trebuche_et_tombe', fps=12, loop='once')
        dust(A.x, 0, 'dust_m', layer='under'); dust(L.x, 0, 'dust_m', layer='under')
        pick('combat/chutes/chute_corps_sol', 5, 0.7, at=A)
        cam.shake(14, 6)
        yield 22
        # respiration : la bande au sol, Metallix au-dessus, la fumée retombe
        show(A, L, E, K, HN, M)
        standup(K, -160, face=1, pose='assis_epuise'); standup(HN, -200, face=1, pose='genoux_flechis')
        standup(E, -110, face=1, pose='en_garde_de_face')
        A.pose('a_terre_sur_le_dos'); L.pose('a_plat_ventre', 0)
        M.x = 120; M.y = 60; M.face = -1; M.pose('vol_bras_croises')
        cut('H1b', 'PE', -40, cam.cyg(3.6) + 40, 3.6, hc=34)
        cam.to(50, 'io', zmul=1.06, cx=-20)
        D.fx('puff', 60, 'over', x=-60, y=4, kind='smoke_l', scale=0.9, vx=0.2, vy=0.15, alpha=0.5)
        S.thrusters(M, 50, power=0.8)
        yield 40
        # H2 : TGP la main de Luna : la flamme meurt
        standup(L, -10, face=1)
        L.play('flamme_dans_la_paume', fps=8, loop='once')
        fr_ = L.sh.anim('flamme_dans_la_paume')
        lrL, lhL = L.sh.lead_point(fr_['frames'][2], fr_['faces'], False)
        cut('H2', 'TGP main', L.x + lrL - 3, L.y + lhL + 4, 30.0, hc=12)
        cam.to(50, 'out', zmul=1.06)
        sfx('puissance/feu/allumage_allumette_01', 0.4, at=L)
        yield 18
        L.pose('paume_ouverte')
        D.fx('puff', 30, 'over', x=L.x + lrL - 2, y=L.y + lhL + 3, kind='smoke_m', scale=0.25, vy=0.25, alpha=0.6)
        D.fx('sparks', 8, 'over', x=L.x + lrL - 2, y=L.y + lhL + 3, n=4, speed=0.004 * U(), scheme='fire', ang=90, spread=40)
        sfx('puissance/feu/gresillement_extinction_02', 0.6, at=L)
        yield 34
        gp(L, 30.0, sx=0.5, eye=0.4, label='H2b', eye_k=0.82)
        L.pose('paume_ouverte')
        yield 26
        # H3 : Ashura tente un chaos control : rien
        standup(A, -50, face=1, pose='claquement_doigts_pret')
        gp(A, 14.0, sx=0.4, eye=0.38, label='H3')
        yield 14
        D.fx('sparks', 6, 'over', x=A.x + 8, y=30, n=3, speed=0.003 * U(), scheme='white', ang=90, spread=40)
        sfx('puissance/electricite/gresillement_01', 0.35, at=A)
        yield 16
        A.pose('regard_baisse')
        yield 22
        # H4 : Evan, à voix basse (ce n'est pas une vanne)
        standup(E, -110, face=1, pose='regarde_en_bas')
        gp(E, 16.0, sx=0.4, eye=0.38, label='H4')
        yield 6
        sub('evan', '…Je rigolais, Ashura.')
        yield 56
        # -------------------------------------------------- I. Sasaki touche la porte de la tour : MENACE : CRITIQUE
        cur['seq'] = 'I la porte'
        clear_sents()
        # I0 : personne ne fait attention à Sasaki (MENACE : AUCUNE) : il se faufile vers la tour
        show(SA, M, A, L, K)
        standup(SA, -60, face=1, pose='se_protege_peur')
        standup(K, -160, face=1, pose='assis_epuise'); A.x = -40; A.pose('a_terre_sur_le_dos'); L.x = -10; L.pose('a_plat_ventre', 0)
        M.x = 120; M.y = 60; M.face = -1; M.pose('vol_bras_croises')
        cut('I0', 'PM', -30, cam.cyg(4.6) + 30, 4.6, hc=30)
        yield 16
        SA.play('se_reprend_secoue_la_tete', fps=12, loop='once')
        yield 12
        SA.face = 1; SA.play('court_vite', fps=16, loop='loop')
        D.go(D.move(SA, dx=60, dur=12, e='in'))
        cam.to(40, 'io', cx=60)
        sd = sents(6, [(SA.x + 130, 70)], flash=True)[0]
        sd.bob = False
        D.go(D.move(sd, x=SA.x + 66, y=8, dur=12, e='in'))
        yield 10
        SA.play('boule_roule', fps=24, loop='once', air=True)
        D.go(D.move(SA, dx=56, dur=8, e='lin'))
        sfx('combat/whoosh/whoosh_rapide_03', 0.5, at=SA) if 'combat/whoosh/whoosh_rapide_03' in CAT_SFX else None
        yield 2
        D.fx('puff', 16, 'over', x=sd.x, y=2, kind='dust_m', scale=0.7); pick('combat/sol/impact_pierre', vol=0.6, at=sd)
        D.decal('crater', sd.x, 0, 12)
        kill(sd, ang=0.0, power=2)
        cam.shake(20, 6)
        yield 6
        SA.play('court_vite', fps=16, loop='loop'); SA.y = 0; SA.air = False
        D.go(D.move(SA, dx=40, dur=10, e='lin'))
        yield 10
        set_view('tour', 'nuit')
        show(SA, M)
        SA.x = -60; SA.y = 0; SA.face = 1; SA.play('court_vite', fps=16, loop='loop'); SA.d = 0
        cut('I1', 'PM', 20, cam.cyg(5.0) + 12, 5.0, hc=34)
        cam.follow(SA, z=5.0, sp=0.25, offx=20)
        D.go(D.move(SA, x=62, dur=24, e='out'))
        pick('combat/pas/course', 6, 0.3, at=SA)
        yield 24
        SA.play('tend_la_main_devant_lui', fps=12, start=5, loop='once')
        yield 12
        sfx('tech/bips/gache_electrique_01', 0.5, at=SA)
        D.fx('flare', 10, 'over', x=SA.x + 16, y=22, size=0.5, scheme='blue')
        yield 8
        set_view('cour', 'nuit')
        show(SA, M, DM, E)
        M.x = 140; M.y = 40; M.face = -1; M.pose('vol')
        SA.x = 520; SA.y = 0; SA.face = 1; SA.pose('main_tendue_devant_lui')
        S.scan(26, target=SA, who='sasaki', lock_at=4, card=dict(threat='MENACE : AUCUNE', t0=6), max_s=1.0)
        cut('I2', 'insert scanner', 420, cam.cyg(4.0) + 20, 4.0, hc=30)
        sfx('tech/scan/scanner_lent_01', 0.4, dur=1.0, fo=0.3)
        yield 24
        D.glitch(2, 1.0)
        S.scan(34, target=SA, who='sasaki', lock_at=0, card=dict(threat='MENACE : CRITIQUE', t0=0, edge='#ff1a10', edge_w=7),
               glitch_at=(2,), max_s=1.2)
        sfx('tech/alarmes/alarme_piezo_01', 0.45, dur=1.0, fo=0.3)
        yield 34
        set_view('cour', 'nuit')
        gp(M, 14.0, sx=0.6, eye=0.38, label='I3')
        M.play('regarde_par_dessus_l_epaule_en_vol', fps=10, loop='once', air=True)
        S.eyes(M, 1.0, 50, streak=0.5)
        sfx('tech/servos/servo_01', 0.4) if 'tech/servos/servo_01' in CAT_SFX else None
        yield 10
        sub('metallix', 'Toi, tu montes pas.')
        yield 46
        # I4 : il charge son laser de bannissement
        M.face = 1; M.y = 0; M.pose('vise_au_canon')
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        cut('I4', 'PM', M.x + 50, cam.cyg(6.0) + 14, 6.0, hc=26)
        cam.to(60, 'in', zmul=1.25, cx=M.x + lrM)
        S.core(M, 1.0, 60)
        D.fx('orb', 60, 'over', x=M.x + lrM + 3, y=M.y + lhM, r=14, scheme='red', alpha=1.0, fadein=40)
        D.fx('lines_r', 60, 'screen', x=M.x + lrM + 3, y=M.y + lhM, n=40, inner=0.3, alpha=0.4, fadein=20)
        sfx('puissance/charge/charge_longue_01', 0.7, dur=2.4, fo=0.4)
        yield 26
        show(SA)
        SA.x = 520; SA.face = -1; SA.pose('recule_effraye')
        gp(SA, 16.0, sx=0.45, eye=0.38, label='I5')
        D.fx('flash', 30, 'screen', color=(40, 40, 255), alpha=0.18, curve='in')
        yield 26
        show(M)
        cut('I6', 'TGP canon', M.x + lrM + 3, M.y + lhM, 26.0, hc=12)
        cam.to(32, 'in', zmul=1.15)
        D.fx('orb', 32, 'over', x=M.x + lrM + 3, y=M.y + lhM, r=16, scheme='red', alpha=1.0, grow=0.02)
        D.fx('lines_r', 32, 'screen', x=M.x + lrM + 3, y=M.y + lhM, n=48, inner=0.25, alpha=0.5, fadein=10)
        yield 32
        D.mark('fin')
        return

    D.run(main())
    return D, S


# ------------------------------------------------------------------ musique (vrais enregistrements, montés)
def make_music_bed(n_frames, f_switch, path):
    import librosa, soundfile as sf
    sr = 48000
    y1, _ = librosa.load(MUS1, sr=sr, mono=False)
    y2, _ = librosa.load(MUS2, sr=sr, mono=False)
    if y1.ndim == 1: y1 = np.stack([y1, y1])
    if y2.ndim == 1: y2 = np.stack([y2, y2])
    n = int(round(n_frames / FPS * sr))
    ns = int(round(f_switch / FPS * sr))
    # ArcLight : départ sur une attaque forte (le passage le plus dense, mesuré à l'enveloppe)
    env = librosa.feature.rms(y=y1.mean(0), frame_length=4096, hop_length=1024)[0]
    t_env = np.arange(len(env)) * 1024 / sr
    win = int(ns / 1024)
    best, b0 = -1, 0
    for i in range(0, max(1, len(env) - win), 20):
        v = env[i:i + win].mean()
        if v > best and t_env[i] < y1.shape[1] / sr - ns / sr: best, b0 = v, i
    on = librosa.onset.onset_detect(y=y1.mean(0), sr=sr, units='samples', backtrack=True)
    s1 = int(b0 * 1024)
    cand = on[on >= s1]
    s1 = int(cand[0]) if len(cand) else s1
    a = y1[:, s1:s1 + ns + sr].copy()
    on2 = librosa.onset.onset_detect(y=y2.mean(0), sr=sr, units='samples', backtrack=True)
    s2 = int(on2[on2 > 10 * sr][0]) if (on2 > 10 * sr).any() else 0
    b = y2[:, s2:s2 + (n - ns) + sr].copy()
    xf = int(0.35 * sr)
    out = np.zeros((2, n + sr), np.float32)
    la = min(a.shape[1], ns + xf)
    fade = np.ones(la); fade[ns:la] = np.linspace(1, 0, la - ns)
    out[:, :la] += a[:, :la] * fade
    lb = min(b.shape[1], out.shape[1] - ns)
    fin = np.ones(lb); fin[:xf] = np.linspace(0, 1, xf)
    out[:, ns:ns + lb] += b[:, :lb] * fin * 0.9
    out = out[:, :n]
    k = int(0.8 * sr)
    out[:, -k:] *= np.linspace(1, 0.4, k)
    sf.write(path, out.T, sr)
    return dict(morceau_1=os.path.relpath(MUS1, ROOT), debut_1_s=round(s1 / sr, 3), morceau_2=os.path.relpath(MUS2, ROOT),
                debut_2_s=round(s2 / sr, 3), bascule_image=int(f_switch), bascule_s=round(f_switch / FPS, 3))


MUS_CREDIT = ("« ArcLight » par Matthew Pablo (www.matthewpablo.com) — CC-BY 3.0, OpenGameArt "
              "(https://opengameart.org/content/arclight-epic-orchestralrock-soundtrack), puis « Perpetual Tension » par "
              "Zander Noriega — CC-BY 3.0, OpenGameArt (https://opengameart.org/content/perpetual-tension) ; extraits montés "
              "(fondu enchaîné de 0,35 s au renvoi de « Chaos et feu »)")


def stats(D):
    """mesures de rythme dans la timeline : contacts/s (combat), coupes/min, plan médian"""
    n = D.N
    imp = TL['impacts']
    TL['duree_images'] = n; TL['duree_s'] = round(n / FPS, 3)
    TL['contacts'] = len(imp)
    TL['contacts_par_s'] = round(len(imp) / (n / FPS), 3)
    cs = sorted(c['image'] for c in TL['coupes'])
    TL['coupes_par_min'] = round(len([c for c in cs if c > 0]) / (n / FPS / 60), 1)
    shots = [b_ - a_ for a_, b_ in zip(cs, cs[1:] + [n])]
    TL['plan_median_s'] = round(float(np.median(shots)) / FPS, 2)
    combat = [c for c in TL['coupes'] if not c['sequence'].startswith(('H', 'I'))]
    f_c = (combat[-1]['image'] if combat else n)
    nxt = [c['image'] for c in TL['coupes'] if c['image'] > f_c]
    f_c = nxt[0] if nxt else n
    TL['combat_s'] = round(f_c / FPS, 2)
    TL['contacts_par_s_combat'] = round(len([i for i in imp if i['image'] < f_c]) / (f_c / FPS), 3)
    TL['blancs'] = sorted(set(TL.get('blancs', [])))


def build_kit():
    D, S = build(6000)
    f_end = D.marks.get('fin', D.f)
    D, S = build(int(f_end))
    D.kit = dict(S=S, tl=TL, musique=None, triche={}, plan='large', voix_i={}, voile=None, lumiere='nuit')
    f_sw = next((c['image'] for c in TL['coupes'] if c['plan'] == 'G6e'), int(D.N * 0.7))
    bed = os.path.join(WORK, f'musique_s11_{D.N}_{f_sw}.wav')
    if os.path.exists(bed) and os.path.exists(bed + '.json'):
        mus = json.load(open(bed + '.json'))
    else:
        mus = make_music_bed(D.N, f_sw + 13, bed)
        json.dump(mus, open(bed + '.json', 'w'))
    TL['musique_montage'] = mus
    kit.musique(D, bed, debut_s=0.0, db=0.0, fondu_in=0.2, fondu_out=0.5, credit=MUS_CREDIT)
    stats(D)
    print(f"s11 : {D.N} images ({D.N / FPS:.1f} s), {TL['contacts']} contacts ({TL['contacts_par_s']}/s ; combat "
          f"{TL['contacts_par_s_combat']}/s sur {TL['combat_s']} s), {len(TL['coupes'])} coupes ({TL['coupes_par_min']}/min), "
          f"plan médian {TL['plan_median_s']} s, {len(TL['repliques'])} répliques, blancs {TL['blancs']}")
    return D


def fix_credits(path):
    L_ = open(path, encoding='utf-8').read().split('\n')
    out = []
    for l in L_:
        if l.strip() == 'sentinelle : assets/sprites/sentinelle':
            l = "  sentinelles : boules à pointes de la planche de Metallix (catalogue/metallix.json, r15_0-2) + deux yeux rouges (engine/s11_traversee.py)"
        if l.strip() == 'darkymobile : assets/sprites/darkymobile':
            l = "  Darkymobile : composition « soucoupe_avec_darky » du catalogue de Darky (r10_1 + r12_0)"
        out.append(l)
    open(path, 'w', encoding='utf-8').write('\n'.join(out))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'planche':
        D = build_kit()
        pk = os.path.join(WORK, 's11.pk'); D.save(pk)
        planches(pk)
        return
    kit.run(build_kit, 's11', workers=1, fondu=(6, 0), titre='Scène 11 « La traversée »')
    cp = os.path.join(OUT, 's11_credits.txt')
    if os.path.exists(cp): fix_credits(cp)


def planches(pk):
    dl = rtool.load(pk)['frames']
    n = len(dl)
    idx = list(range(0, n, 15))
    for k in range(0, len(idx), 48):
        rtool.sheet(dl, idx[k:k + 48], os.path.join(WORK, f'planche_2ips_{k // 48:02d}.jpg'), cols=8, tw=320, th=180)
    imps = [c['image'] for c in TL['impacts']]
    sel = []
    for f in imps:
        if not sel or f - sel[-1] > 12: sel.append(f)
    for k in range(0, len(sel), 6):
        fr = []
        for f in sel[k:k + 6]:
            fr += [max(0, min(n - 1, f + d)) for d in (-4, -2, -1, 0, 1, 2, 4)]
        rtool.sheet(dl, fr, os.path.join(WORK, f'rafales_{k // 6:02d}.jpg'), cols=7, tw=320, th=180)


if __name__ == '__main__':
    main()
