"""SCÈNE 20 « Tous ensemble » (story/structure.md §4 et §5) — le toit de la tour, le ciel passe de l'or à l'aube.

  python3 -I scenes/s20_tous_ensemble.py            construction + mixage + rendu -> out/film/s20.mp4
  python3 -I scenes/s20_tous_ensemble.py build      construction + timeline + crédits seulement
  python3 -I scenes/s20_tous_ensemble.py png 120 900 …   images de contrôle (out/film/s20_controle/)
  python3 -I scenes/s20_tous_ensemble.py planche    planche-contact 2 images/s + rafales ±4 images sur les impacts (work/s20/)

LE FINAL, sur SA musique (assets/music/evan_erzo_vs_metallix_3m32.wav, 155 BPM) : la scène couvre EXACTEMENT la musique
de 51,1 s à 210,2 s (image f = (t - 51,1) x 30) ; chaque moment de la table §5 tombe sur son temps musical (fonction T()).
Evan DORÉ (recoloration « or20 », engine/s20_final.py) au centre du début à la fin ; chacun avec SON pouvoir : Ink
psychokinésie (cyan), Luna feu, Ashura arrêt du temps + lances du chaos, Darky sa machine (chaîne + pince), Hanane éclairs
verts, Erzo la force (ondes de choc blanches, sol qui se fend), Sasaki vole (il porte Evan), Evan vitesse + homing attack.
Compte à rebours 02:41 -> 00:03 (cadran du toit + pastille en haut à gauche + chiffres du noyau quand l'armure a éclaté),
calculé depuis le numéro d'image : round(212 - t_musique), figé à 00:03 sur le dernier coup.
RYTHME : phrases tension -> rafale -> coup lourd (arrêt + secousse) -> projection suivie -> respiration courte ;
les deux camps attaquent ; recettes de poids de analysis/ref_combat.md §2.3 (hitfx / strike / project).
"""
import os, sys, json, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop  # noqa: F401  (avant kit : ordre d'enregistrement des décors)
from engine import s20_final as F20
F20.register()
from engine.director import Director, FPS, ease
from engine.moves import Stage
from engine.gfx import W, H, hexc
from engine import decor_tour as dt, paths, rtool, kit

OUT = os.path.join(paths.OUT, 'film')
WORK = os.path.join(ROOT, 'work', 's20')
os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
MUSIQUE = 'assets/music/evan_erzo_vs_metallix_3m32.wav'
T0 = 51.1                     # début de la scène dans la musique (s)
T1 = 210.2                    # fin
NB = int(round((T1 - T0) * FPS))          # 4773 images
F_DERNIER = int(round((209.21 - T0) * FPS))   # dernier coup de la musique : le compte à rebours se fige


def T(t):
    """temps de la musique (s) -> image de la scène"""
    return int(round((t - T0) * FPS))


def compte(f):
    """compte à rebours affiché (secondes) : 03:32 moins le temps de la musique ; figé à 3 sur le dernier coup"""
    if f >= F_DERNIER: return 3
    return int(round(212.0 - (T0 + f / FPS)))


GRADE_BG = dict(kit.GRADE_BG)
GRADE_AUBE = dict(sat=1.12, con=1.4, mul=(0.66, 0.64, 0.68), curve=0.5, pivot=0.5, shadows=(18, 0, 4), highlights=(-10, 10, 18),
                  floor=(0.5, 0.72, (30, 8, 18)))          # l'aube : le décor reste en dessous des persos (testé : work/s20/t_grade.jpg)
GRADE_POST = dict(kit.GRADE_POST)
RIM = dict(kit.RIM_CHAUD)

TL = dict(scene=20, titre='Tous ensemble', fps=FPS, coupes=[], impacts=[], repliques=[], avertissements=[], musique={})


def build(N=NB):
    for k in ('coupes', 'impacts', 'repliques', 'avertissements', 'blancs'): TL[k] = []
    CAT = kit.catalogue_sons()
    D = Director(N)
    S = Stage(D)
    cam = D.cam
    E = S.add('evan', x=-80, face=1); E.skin = 'or20'
    EA = S.add('evan_alt', x=-80, face=1); EA.skin = 'or20'; EA.visible = False
    M = S.add('metallix', x=60, face=-1)
    I = S.add('ink', x=-200, face=1)
    A = S.add('ashura', x=200, face=-1)
    L = S.add('luna', x=-160, face=1)
    K = S.add('erzo', x=160, face=-1)
    HN = S.add('hanane', x=240, face=-1)
    SA = S.add('sasaki', x=-240, face=1)
    DM = S.add('darkymachine', x=-210, face=1)
    HEROES = [E, EA, I, A, L, K, HN, SA, DM]
    ALL = HEROES + [M]
    M.z = 2
    E.z = EA.z = 1        # Evan doré au centre : toujours dessiné devant les alliés (jamais caché derrière eux dans la mêlée)
    S.rim(M, '#ffe6c0', amt=0.7, light=(-0.6, 1.0), width=1, halo=0.3)
    for a_ in HEROES: S.rim(a_, **RIM)
    DM.shadow = dict(flat=0.25, amt=0.7)
    STATE = dict(stop=False, lum='or', mix=0.0, anchor=None, core_open=False)
    IMP = [None]
    cur = dict(seq='')

    # ================================================================== outils (repris de la scène 11, adaptés)
    def now(gen, cat='act'):
        t = D.go(gen, cat)
        try:
            v = next(gen); t.wait = max(0, int(v or 1) - 1)
        except StopIteration:
            t.alive = False
        return t

    MV = {}

    def kill_moves(a):
        for t_ in MV.pop(a.name, []): t_.alive = False

    def mgo(a, gen):
        """tâche de déplacement d'un perso : remplace celle d'avant (un seul mouvement à la fois par perso)"""
        kill_moves(a)
        t_ = D.go(gen)
        MV[a.name] = [t_]
        return t_

    def freeze(n):
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    def sfx(name, vol=1.0, f=None, at=None, align=True, **kw):
        coup = kw.pop('coup', None)
        ev = kit.sfx(D, name, vol, at=at, f=f, align=align, coup=coup, **kw)
        return ev

    ROT, FAM = {}, {}

    def pick(base, vol=1.0, **kw):
        """bruitage d'une famille numérotée (base_01, base_02 …), en alternance"""
        if base not in FAM:
            FAM[base] = sorted(k for k in CAT if k.startswith(base + '_') and k[len(base) + 1:].isdigit() and not CAT[k].get('a_eviter'))
            if not FAM[base]: raise KeyError(f'famille de sons inconnue : {base}')
        i = ROT.get(base, 0); ROT[base] = i + 1
        return sfx(FAM[base][i % len(FAM[base])], vol, **kw)

    def sub(who, text, pos='bas', dur=None, **kw):
        d = dur or S.reading_time(text)
        n0 = len(D.audio)
        t0_ = D.f + int(kw.get('delay', 0))
        for u in D.uis:                      # une réplique coupe TOUTE réplique encore affichée
            if u['kind'] == 'subtitle' and u['t0'] < t0_ and (u['dur'] is None or u['t0'] + u['dur'] > t0_):
                u['dur'] = t0_ - u['t0']
        S.sub(who, text, d, pos=pos, **kw)
        for e_ in D.audio[n0:]:
            e_['voix'] = who
            if pos == 'cri': e_['cri'] = True
        TL['repliques'].append(dict(image=t0_, temps_s=round(t0_ / FPS, 3), perso=who, texte=text, duree_images=d, position=pos))
        return d

    def U():
        return H / (cam.z * cam.zmul)

    def cut(label, cx, cy, z, hc=24.0, roll=0.0, val='', auto_hc=False, keep=()):
        for e in D.fxs:
            if e in keep or e['p'].get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in ALL: a.trail_n = 0
        if D.split2 is not None or D.split: D.split_off()
        D.panels.clear(); STATE['split3'] = None
        cam.free()
        cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=auto_hc)
        cam.offx = cam.offy = 0.0; cam.jx = cam.jy = 0.0; cam.zmul = 1.0
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), sequence=cur['seq'], plan=label, valeur=val, z=round(z, 2)))
        apply_bg()

    def bbox(a):
        fr = a.sh.frame(a.gk, a.faces, a.air); k = a.sh.scale
        xs = sorted([a.x + a.face * (0 - fr.ax) * k * a.sx, a.x + a.face * (fr.w - fr.ax) * k * a.sx])
        return xs[0], xs[1], a.y + (fr.ay - fr.h) * k * a.sy, a.y + fr.ay * k * a.sy

    def center(a):
        x0, x1, y0, y1 = bbox(a)
        return (x0 + x1) / 2, (y0 + y1) / 2

    def frame_on(a, z, sx=0.5, eye=0.36, eye_k=0.78):
        x0, x1, y0, y1 = bbox(a)
        ey = y0 + (y1 - y0) * eye_k
        return a.x - (sx - 0.5) * W / z, ey - (0.5 - eye) * H / z

    def gp(a, z=14.0, sx=0.5, eye=0.36, label='GP', hc=20, roll=0.0, push=1.04):
        cx, cy = frame_on(a, z, sx, eye)
        cut(label, cx, cy, z, hc=hc, roll=roll, val='GP')
        cam.to(60, 'out', zmul=push)

    def pm(acts, z=6.5, label='PM', hc=24.0, roll=0.0, dy=0.0, dx=0.0, val='PM'):
        """plan sur un groupe d'acteurs : centré entre eux, sol en bas (ou plus haut s'ils sont en l'air)"""
        cs = [center(a) for a in acts]
        cx = sum(c[0] for c in cs) / len(cs) + dx
        ylo = min(a.y for a in acts)
        cy = max(cam.cyg(z) + 8, ylo + cam.cyg(z) + 8) + dy
        cut(label, cx, cy, z, hc=hc, roll=roll, val=val)

    def dust(x, y, kind='dust_m', **kw):
        sc = kw.pop('scale', 1.0) * min(1.0, 7.0 / (cam.z * cam.zmul))
        return D.fx('puff', kw.pop('dur', 16), kw.pop('layer', 'over'), x=x, y=y, kind=kind, scale=sc, **kw)

    LASTW = [-999]

    def white(n=1, delay=0):
        """image(s) blanche(s) plein écran : au plus une fois toutes les 3 s (règle du film)"""
        f_ = D.f + delay
        if f_ - LASTW[0] < 90: return None
        LASTW[0] = f_
        TL['blancs'].append(f_)
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    TINT = {'W': dict(sil=(247, 253, 253)), 'R': dict(sil=(34, 14, 212)), 'r': dict(mul=(0.78, 0.78, 0.78), add=(6, 4, 48)),
            'q': dict(mul=(0.88, 0.88, 0.88), add=(3, 2, 26)), 'S': dict(mul=(0.55, 0.42, 0.55), add=(20, 8, 18))}

    def tint(V, seq='RWRS'):
        def g():
            for c in seq:
                t_ = TINT[c]; V.sil = t_.get('sil'); V.mul = t_.get('mul'); V.add = t_.get('add')
                yield 1
            V.sil = None; V.mul = None; V.add = None
        now(g(), 'fx')

    def log_hit(att, vic, power, kind='coup', note='', npx=None):
        IMP[0] = (len(TL['impacts']), power)
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), musique_s=round(T0 + D.f / FPS, 2), sequence=cur['seq'],
                                  attaquant=getattr(att, 'char', att), cible=getattr(vic, 'char', vic), puissance=power, type=kind,
                                  contact_px=npx, note=note))

    HALO = ((148, 224, 234), (65, 201, 235), (29, 80, 221))
    SHK = {1: (15, 4), 2: (30, 6), 3: (60, 8), 4: (180, 14)}
    FRZ = {1: 2, 2: 4, 3: 7, 4: 9}

    def hitfx(hx, hy, power, scheme, ang, V=None, d=0.0, blanc=True, metal=True):
        """effets d'un coup selon son poids (ref_combat §2.3)"""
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
                D.fx('orb', 5 + power, 'under', x=cx_, y=cy_, r=V.sh.stand_h * (0.6 if power == 3 else 0.8), scheme=HALO,
                     alpha=0.45, fadeout=3, d=d)
            D.fx('debris', 20, 'over', x=hx, y=hy, n=4 + 2 * power, speed=0.034 * u, ang=ang, spread=40,
                 pal='metal' if metal else 'rock', size=0.45, g=0.0010 * u, d=d)
            D.zoomblur(hx, hy, 0.05 if power == 3 else 0.08, 3)
            if blanc: white(1 if power == 3 else 2, delay=1)
        if power >= 4:
            D.fx('hit', 8, 'under', delay=2, x=hx, y=hy, r=r * 1.5, scheme=scheme, ang=ang, n=9, streaks=12, d=d)
            D.fx('lines_r', 8, 'screen', delay=3, x=hx, y=hy, n=60, inner=0.3, alpha=0.65, fadeout=5)
        a_, n_ = SHK[power]
        cam.shake(a_, n_)
        for c_ in D.panels: c_.shake(a_, n_)
        cam.punch({1: 0.03, 2: 0.07, 3: 0.22, 4: 0.28}[power])
        if V is not None: V.jit = 0.6 + 0.5 * power

    def hit_snd(power, metal=True, at=None):
        cp = max(2, min(4, power))
        if power <= 1: pick('combat/coups/coup_sec_leger', vol=0.7, at=at, coup=2)
        elif power == 2: pick('combat/coups/coup_poing_moyen', vol=0.85, at=at, coup=2)
        elif power == 3: pick('combat/coups/coup_poing_lourd', vol=0.95, at=at, coup=3)
        else: pick('combat/coups/coup_poing_tres_lourd', vol=1.0, at=at, coup=4)
        if metal: pick('combat/metal/metal_clank' if power < 3 else 'combat/metal/metal_tres_lourd', vol=0.45 + 0.1 * power, at=at, coup=cp)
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
        if fx: hitfx(hx, hy, power, scheme, ang, Vic, d=Vic.d, metal=(Vic is M))
        log_hit(Att, Vic, power, 'coup', f'{Att.char}.{m["anim"]} ({Att.gk})' + (f' — {note}' if note else ''), n)
        return hx, hy

    def strike(Att, mv, Vic, power=2, scheme='white', fps=None, side=None, ang=None, fr=None, note='', react=None,
               approach=18.0, e='in', snd=True, blocked=None):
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
        if nb > 1: mgo(Att, D.move(Att, x=xt, dur=nb - 1, e=e))
        if power >= 3 and not blocked: cam.punch(0.10)
        if nb > 0: yield nb
        Att.x = place_contact(Att, Vic, mv, side=side)
        if blocked:
            hx, hy = contact(Att, Vic, mv, 1, 'white', ang=ang, note='paré')
            TL['impacts'][-1]['type'] = 'parade'
            pick('combat/parades/parade_garde', 0.8, at=Vic, coup=2)
            mgo(Vic, D.move(Vic, dx=Att.face * 6, dur=4, e='out'))
            freeze(1); yield 1
            return hx, hy
        hx, hy = contact(Att, Vic, mv, power, scheme, ang=ang, note=note)
        if snd: hit_snd(power, Vic is M, at=Vic)
        if react: react(Vic, Att, power)
        else: react_default(Vic, Att, power)
        f_ = fr if fr is not None else FRZ[power]
        if f_: freeze(f_); yield f_
        return hx, hy

    def launch(V, vx, vy, g=0.5, anim=None, land=None, floor=0.0, fps=None):
        if anim: V.play(anim, fps=fps, loop='once')
        def gg():
            yield from D.fly(V, vx, vy, g=g, floor=floor)
            dust(V.x, floor, 'dust_m', layer='under', dur=14)
            pick('combat/chutes/chute_corps_sol', 0.55, at=V)
            if land: land(V)
        return mgo(V, gg())

    def trail(V, n, every=2, kind='dust_s', scale=0.8):
        def g():
            for i in range(n):
                if i % every == 0 and V.visible and V.y < 6:
                    dust(V.x - V.face * 4, 0, kind, layer='under', dur=16, scale=scale)
                yield 1
        now(g(), 'fx')

    HURT = dict(evan=('raw', 'r15_7'), metallix=('pose', 'recule_en_fente'), luna=('anim', 'touche'), ashura=('anim', 'coup_bloque_recul'),
                erzo=('pose', 'douleur_encaisse'), hanane=('pose', 'touchee'), sasaki=('pose', 'recule_effraye'), ink=('pose', 'garde_de_face'))
    PROJ = dict(evan=('projete_culbute', 'accroupi_atterrissage_de_face'), metallix=('recule_en_fente', 'atterrit_accroupi'),
                luna=('projetee_en_arriere', 'accroupie_de_face_reception'), ashura=('projete_en_arriere', 'garde_basse_apres_releve'),
                erzo=('touche', 'reception_glissee'), sasaki=('projete_et_culbute', 'etale_a_plat_ventre'), hanane=('touchee', 'genoux_flechis'),
                ink=('projete_en_arriere', 'genou_a_terre'))

    def has_anim(V, name):
        try:
            V.sh.anim(name); return True
        except Exception:
            return False

    def set_look(V, kind, name, air=None):
        if kind == 'raw': V.raw(name)
        elif kind == 'anim': V.play(name, fps=14, loop='once', **({} if air is None else dict(air=air)))
        else: V.pose(name, **({} if air is None else dict(air=air)))

    def recoil(V, dirx, distH, n=6, hurt=True):
        if hurt and V.char in HURT: set_look(V, *HURT[V.char])
        mgo(V, D.move(V, dx=dirx * distH * V.sh.stand_h, dur=n, e='out3'))
        if V.y < 4:
            dust(V.x, 0, 'dust_s', layer='under', dur=12, scale=0.7)
            if distH > 0.5: trail(V, n, every=2)

    def clampx(x, m=320.0):
        return max(-m, min(m, x))

    def project(V, dirx, distH=1.3, n=11, up=0.25, slide=0.35, land=None, follow=False, fps=14, after=None, wall=None):
        """PROJECTION (ref_combat §6.3) : pose de projeté du catalogue, trajectoire rapide qui décélère (+ images fantômes),
        retombe, glisse au sol avec une traînée de poussière ; wall = x d'un rebord : le corps s'y écrase (éclats, marque)"""
        an, lp = PROJ.get(V.char, (None, None))
        lp = land or lp
        if an:
            if has_anim(V, an): V.play(an, fps=fps, loop='once', air=True)
            else: V.pose(an, air=True)
        Hh = V.sh.stand_h
        x0, y0 = V.x, V.y
        dfly = dirx * distH * Hh * (1 - slide); dsl = dirx * distH * Hh * slide
        if wall is not None:
            dfly = (wall - x0); dsl = -dirx * 0.25 * Hh
        else:
            xend = clampx(x0 + dfly + dsl)
            k_ = (xend - x0) / (dfly + dsl) if abs(dfly + dsl) > 1e-3 else 1.0
            dfly *= k_; dsl *= k_
        V.trail_n = 3; V.trail_alpha = 0.35; V.trail_step = 1
        if follow: cam.follow(V, z=cam.z, sp=0.45)
        def g():
            for i in range(1, n + 1):
                u = 1 - (1 - i / n) ** 2
                V.x = x0 + dfly * u
                V.y = max(0.0, y0 * (1 - i / n) + up * Hh * 4 * (i / n) * (1 - i / n))
                yield 1
            V.trail_n = 0
            if wall is not None:
                wall_hit(V, dirx)
            V.y = 0.0
            dust(V.x, 0, 'dust_m', layer='under', dur=16)
            pick('combat/chutes/chute_corps_sol', 0.6, at=V)
            if lp:
                if has_anim(V, lp): V.play(lp, fps=12, loop='once', air=False)
                else: V.pose(lp, air=False)
            pick('combat/chutes/glissade_pierre', 0.45, at=V)
            trail(V, 9, every=2, kind='dust_s', scale=0.9)
            x1 = V.x
            for i in range(1, 10):
                V.x = x1 + dsl * (1 - (1 - i / 9) ** 3)
                yield 1
            dust(V.x + dirx * 6, 0, 'skid', layer='under', dur=14)
            if after: after(V)
        t_ = mgo(V, g())
        PJ[V.name] = t_
        return t_

    PJ = {}

    def stop_proj(V):
        PJ.pop(V.name, None)
        kill_moves(V)
        V.trail_n = 0

    def wall_hit(V, dirx):
        """le corps s'écrase contre le rebord du toit : éclair vertical, éclats de carton, marque, secousse horizontale"""
        x = V.x + dirx * 4
        D.fx('streak', 4, 'over', x=x, y=-6, x2=x, y2=V.sh.stand_h * 1.8, w=6, scheme='red', alpha=0.9)
        D.fx('debris', 24, 'over', x=x, y=10, n=12, speed=0.03 * U(), ang=90 + dirx * 60, spread=70, pal='rock', size=0.6, g=0.0016 * U())
        D.fx('puff', 20, 'over', x=x, y=8, kind='dust_l', scale=0.6, vy=0.5)
        D.decal('crack', V.x, 6.0, 26)
        cam.shake(40, 7)
        pick('combat/chutes/impact_mur', 0.8, at=V, coup=3)
        pick('combat/sol/debris_pierres', 0.5, at=V)

    def react_default(V, Att, power):
        tint(V, 'RWRS' if power >= 3 else ('RWS' if power == 2 else 'R'))
        if power == 1: recoil(V, Att.face, 0.3, 4, hurt=False)
        elif power == 2: recoil(V, Att.face, 0.9, 6)
        else: project(V, Att.face, 1.3 if power == 3 else 1.8)

    def react_stay(V, Att, power):
        """la victime est TENUE (ancrée, saisie) : teinte + petit recul seulement"""
        tint(V, 'RWRS' if power >= 3 else 'RW')
        set_look(V, *HURT.get(V.char, ('pose', 'garde')))
        mgo(V, D.move(V, dx=Att.face * (3 + 3 * power), dur=4, e='out'))

    def dash(a, x, n=6, y=None, anim=None, fps=20, ghost=True, lines=True, snd=True):
        """déplacement explosif : traverse en n images (4-8), images fantômes, lignes de vitesse, poussière au départ"""
        if anim: a.play(anim, fps=fps, loop='loop')
        if ghost: a.trail_n = 4; a.trail_alpha = 0.45; a.trail_step = 1
        if a.y < 4: dust(a.x, 0, 'dust_s', layer='under', dur=12, flip=(x < a.x))
        D.fx('ring', 6, 'under', x=a.x, y=a.y + a.sh.stand_h * 0.5, r0=4, r1=26, flat=0.35, color=(150, 230, 255), width=2.0, alpha=0.7)
        if lines: D.fx('lines_d', n + 2, 'screen', ang=0 if x > a.x else 180, n=26, alpha=0.5, fadeout=3)
        if snd: pick('combat/whoosh/dash_ultra_rapide', 0.6, at=a)
        mgo(a, D.move(a, x=x, dur=n, e='out', **({} if y is None else dict(y=y))))
        def g():
            yield n + 1
            a.trail_n = 0
        now(g(), 'fx')

    def blink(a, x, y=None, face=None, scheme='gold'):
        """vitesse : disparaît et réapparaît d'un coup (traînée + anneaux au départ et à l'arrivée)"""
        y = a.y if y is None else y
        D.fx('streak', 4, 'over', x=a.x, y=a.y + 16, x2=x, y2=y + 16, w=4, scheme=scheme, alpha=0.9)
        D.fx('ring', 6, 'under', x=a.x, y=a.y + 16, r0=3, r1=24, flat=0.5, color=(120, 220, 255), width=2.0, alpha=0.7)
        kill_moves(a)
        a.warp(x, y)
        if face is not None: a.face = face
        D.fx('ring', 6, 'under', x=x, y=y + 16, r0=24, r1=4, flat=0.5, color=(120, 220, 255), width=2.0, alpha=0.7)
        pick('combat/whoosh/whoosh_tres_court', 0.5, at=a)

    def chaos_tp(a, x, y=0.0, face=None):
        """Ashura ne marche jamais : il se téléporte (chaos control), éclat rouge et noir"""
        D.fx('orb', 5, 'over', x=a.x, y=a.y + 18, r=16, scheme=((20, 0, 40), (40, 40, 220), (10, 0, 150)), alpha=0.9)
        D.fx('ring', 7, 'under', x=a.x, y=a.y + 18, r0=4, r1=30, flat=0.6, color=(40, 30, 230), width=2.0, alpha=0.8)
        kill_moves(a)
        a.warp(x, y)
        if face is not None: a.face = face
        a.play('chaos_control_reapparition_sol' if y < 4 else 'chaos_control_apparition_air', fps=20, loop='once')
        D.fx('ring', 7, 'under', x=x, y=y + 18, r0=30, r1=4, flat=0.6, color=(40, 30, 230), width=2.0, alpha=0.8)
        pick('puissance/teleportation/apparition_claque', 0.5, at=a)

    def aura_on(a, scheme, dur, power=0.7):
        return D.fx('aura', dur, 'under', attach=a, scheme=scheme, h=a.sh.stand_h * 1.4, w=a.sh.stand_w * 0.9, power=power, fadein=3, fadeout=3)

    def show(*acts):
        for a in ALL: a.visible = a in acts

    def standup(a, x, y=0.0, face=1, pose=None, air=None):
        kill_moves(a); PJ.pop(a.name, None)
        a.x = x; a.y = y; a.face = face; a.rot = 0; a.d = 0.0; a.visible = True; a.sil = a.mul = a.add = None; a.alpha = 1.0
        a.trail_n = 0; a.sx = a.sy = 1.0
        if pose: a.pose(pose, **({} if air is None else dict(air=air)))
        else: S.idle(a)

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

    # ================================================================== lumière, compte à rebours, interface
    def apply_bg():
        """décor du toit avec la lumière du moment (nuit violette -> aube, au fil des coupes) et le cadran à la bonne seconde"""
        if STATE.get('bg_lock'): return
        sec = compte(D.f)
        mx = STATE['mix']
        if mx <= 0.02: D.bg = dt.bg('toit', 'nuit', compte=sec)
        elif mx >= 0.98: D.bg = dt.bg('toit', 'aube', compte=sec)
        else: D.bg = dt.bg('toit', 'nuit', compte=sec, mix=('aube', mx))
        D.bg['grade'] = dict(GRADE_AUBE if mx >= 0.5 else GRADE_BG)
        STATE['sec'] = sec

    D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.6
    STATE['mix'] = 0.0
    apply_bg()
    HUD = D.ui('s20_compte', dur=None, sec=compte(0), frozen=False, alpha=1.0)
    CORE = [None]

    def ticker():
        """chaque image (même pendant les arrêts sur image) : cadran, pastille et chiffres du noyau à la bonne seconde"""
        while True:
            sec = STATE['sec_hold'] if STATE.get('sec_hold') is not None else compte(D.f)
            if sec != STATE.get('sec') and not STATE.get('bg_lock') and STATE.get('sec_hold') is None: apply_bg()
            HUD['p']['sec'] = sec; HUD['p']['frozen'] = D.f >= F_DERNIER
            ha = STATE.get('hud', 1.0)
            if D.post.get('hud') is not None or D.post.get('_kw'): ha = 0.0
            HUD['p']['alpha'] = ha
            if CORE[0] is not None:
                CORE[0]['p']['sec'] = sec; CORE[0]['p']['frozen'] = D.f >= F_DERNIER
            yield 1
    D.go(ticker(), 'fx')

    def light(mx):
        """la lumière avance vers l'aube (appliquée tout de suite : à appeler juste après une coupe)"""
        STATE['mix'] = max(STATE['mix'], float(mx)); apply_bg()

    # ================================================================== porteurs d'effets (projectiles)
    CARRIERS = [S.add('sasaki', x=0, face=1, name=f'porteur{i}') for i in range(4)]
    for c_ in CARRIERS: c_.visible = False
    SLABS = [S.add('sasaki', x=0, face=1, name=f'dalle{i}') for i in range(10)]
    for c_ in SLABS: c_.visible = False
    CI = [0]

    def carrier(x, y):
        c_ = CARRIERS[CI[0] % len(CARRIERS)]; CI[0] += 1
        c_.x, c_.y = x, y
        return c_

    def shoot(kind, x0, y0, x1, y1, n, on_hit=None, arc=0.0, r=6.0):
        """projectile d'un pouvoir (copié ou pas) de (x0, y0) à (x1, y1) en n images ; on_hit(x, y) à l'arrivée"""
        P = carrier(x0, y0)
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        if kind == 'spear':
            D.fx('spear', n + 1, 'over', attach=P, off=(0.0, 0.0), ang=ang, len=44.0, w=3.6, form=3, fadeout=1)
        elif kind == 'fire':
            D.fx('orb', n + 1, 'over', attach=P, r=r, scheme='fire', pulse=0.3)
        elif kind == 'psy':
            D.fx('s20_slab', n + 1, 'over', attach=P, w=30, h=12, rot=ang, spin=14, aura=1.0)
        elif kind == 'gold':
            D.fx('orb', n + 1, 'over', attach=P, r=r, scheme='gold', pulse=0.3)
        elif kind == 'bolt':
            pass

        def g():
            for i in range(1, n + 1):
                u = i / n
                P.x = x0 + (x1 - x0) * u; P.y = y0 + (y1 - y0) * u + arc * 4 * u * (1 - u)
                if kind == 'fire' and i % 2 == 0: D.fx('puff', 12, 'under', x=P.x, y=P.y, kind='fire_s', scale=0.6)
                if kind == 'spear' and i % 2 == 0: D.fx('sparks', 6, 'over', x=P.x, y=P.y, n=3, speed=0.4, scheme='red', ang=ang + 180, spread=30)
                yield 1
            if on_hit: on_hit(x1, y1)
        return D.go(g())

    def blast(x, y, kind='fire', size=1.0, snd=True):
        """explosion d'un projectile qui rate (sur le toit, derrière)"""
        if kind == 'fire':
            D.fx('puff', 18, 'over', x=x, y=y, kind='fire_l', scale=0.6 * size)
            D.fx('puff', 26, 'under', x=x, y=y + 6, kind='smoke_m', scale=0.7 * size)
            if snd: pick('puissance/feu/boule_de_feu', 0.6, at=x)
        elif kind == 'spear':
            D.fx('hit', 7, 'over', x=x, y=y, r=16 * size, scheme='red', ang=90, n=9, streaks=6)
            D.fx('puff', 20, 'under', x=x, y=y, kind='dark_l', scale=0.45 * size)
            if snd: pick('puissance/explosions/explosion_petite', 0.6, at=x)
        else:
            D.fx('debris', 22, 'over', x=x, y=y, n=10, speed=1.6, pal='rock', size=0.6, g=0.12)
            D.fx('puff', 18, 'under', x=x, y=y, kind='dust_l', scale=0.6 * size)
            if snd: pick('combat/sol/impact_pierre', 0.6, at=x)
        if y < 8: D.decal('scorch' if kind != 'psy' else 'crack', x, 2, 14 * size)
        cam.shake(10 * size, 5)

    # ================================================================== déplacements, poses
    def land(a, dur=6):
        """retombe au sol (pose de chute puis réception)"""
        if a.y <= 0.5: a.y = 0.0; return
        def g():
            if has_anim(a, 'tombe'): a.play('tombe', fps=12, loop='once', air=True)
            yield from D.move(a, y=0.0, dur=dur, e='in')
            if has_anim(a, 'atterrit'): a.play('atterrit', fps=16, loop='once', air=False)
            dust(a.x, 0, 'dust_s', layer='under', dur=10, scale=0.6)
        mgo(a, g())

    def fly_pose(a, name='vol'):
        a.pose(name, air=True)

    def tipw():
        """bout du piston de la machine de Darky (monde)"""
        fr = DM.sh.frame(DM.gk, DM.faces, DM.air); k = DM.sh.scale
        return DM.x + DM.face * (F20.MACHINE_TIP[0] - fr.ax) * k, DM.y + (fr.ay - F20.MACHINE_TIP[1]) * k

    ANCHOR = [None]

    def chain_on(keep=True, sag=6.0):
        """la chaîne de Darky : du piston de la machine à la cheville de Metallix (le bout suit Metallix)"""
        if ANCHOR[0] is not None and ANCHOR[0]['t0'] + ANCHOR[0]['dur'] > D.f: return ANCHOR[0]
        x0, y0 = tipw()
        DM.pose('pince_partie')
        ANCHOR[0] = D.fx('s20_chain', 99999, 'under', attach=M, off=(-3.0, 3.0), x0=x0, y0=y0, sag=sag, kp=0.7, keep=keep)
        return ANCHOR[0]

    def chain_refresh():
        """la machine a bougé (nouveau plan) : on repose la chaîne depuis le bout du piston"""
        if ANCHOR[0] is None: return
        ANCHOR[0]['dur'] = max(0, D.f - ANCHOR[0]['t0'])
        ANCHOR[0] = None
        chain_on()

    # ================================================================== phrases de combat
    EV_MOVES = ['coup_de_pied_haut', 'tornade', 'homing_attack', 'glissade_tacle', 'coup_de_pied_nonchalant', 'homing_attack']
    EVI = [0]

    def ev_move():
        mv = EV_MOVES[EVI[0] % len(EV_MOVES)]; EVI[0] += 1
        return mv

    def prep_evan(mv, V):
        """hauteur d'Evan pour que l'image d'impact du coup soit à la hauteur de la cible"""
        if mv.startswith('homing'):
            E.y = max(0.0, V.y + V.sh.stand_h * 0.45 - E.sh.stand_h * 0.45)
        else:
            E.y = V.y if V.y < 4 else V.y

    FR = [(5.4, -2.5, 24.0), (7.0, 3.0, 14.0), (9.0, -4.0, 30.0), (6.0, 1.5, 40.0), (8.0, 4.5, 10.0), (4.6, 0.0, 26.0)]
    FRI = [0]

    def fight_cut(A, V, label, k=None, zk=1.0, dx=0.0):
        """recadrage de combat : variante suivante (valeur, roulis, hauteur de caméra), centré entre les deux"""
        if k is None: k = FRI[0]; FRI[0] += 1
        z, roll, hc = FR[k % len(FR)]
        z *= zk
        cs = [center(A), center(V)]
        cx = (cs[0][0] + cs[1][0]) / 2 + dx
        ylo = min(A.y, V.y)
        cy = max(cam.cyg(z) + 8, ylo + cam.cyg(z) + 8)
        if ylo > 10: cy = (cs[0][1] + cs[1][1]) / 2 + 6
        cut(label, cx, cy, z, hc=hc, roll=roll, val='PM' if z < 6 else 'PR')
        if ANCHOR[0] is not None: pass

    def ev_hit(V, mv, power, side=None, react=None, fr=None, note='', ang=None):
        """un coup d'Evan : il réapparaît d'un côté (vitesse), frappe au pixel"""
        prep_evan(mv, V)
        if side is None: side = 1 if E.x >= V.x else -1
        if mv.startswith('homing'):
            S.homing_lock(V, dur=6, scheme='gold')
        r = yield from strike(E, mv, V, power=power, scheme='gold', side=side, react=react, fr=fr, note=note, ang=ang)
        return r

    def m_react(V, Att, power):
        """réaction de Metallix : projeté tant qu'il est libre, tenu (petits reculs) une fois ancré"""
        if STATE.get('anchored'):
            react_stay(V, Att, power)
            if power >= 3:
                set_look(V, 'pose', 'recule_en_fente')
                mgo(V, D.move(V, dx=Att.face * 14, dur=5, e='out'))
                def back():
                    yield 8
                    mgo(V, D.move(V, dx=-Att.face * 10, dur=8, e='io'))      # la chaîne le ramène
                now(back())
        else:
            react_default(V, Att, power)
        S.core_blip(V, dur=4)

    def ev_burst(V, n=4, heavy=True, label='rafale', side0=None, react_heavy=None, last='homing_attack', zk=1.0, until=None):
        """RAFALE d'Evan : n coups légers/moyens (un toutes les 6-10 images, il change de côté à chaque coup), recadrage tous
        les deux coups, puis le coup lourd (arrêt + secousse, projection)"""
        side = side0 if side0 is not None else (1 if E.x >= V.x else -1)
        stop_proj(V)
        if V.y < 0.5: V.y = 0.0
        for i in range(n):
            if until is not None and D.f + 12 > until: heavy = heavy and D.f + 18 <= until; break
            if i % 2 == 0: fight_cut(E, V, f'{label}{i}', zk=zk)
            mv = ev_move()
            if i > 0:
                side = -side
                blink(E, V.x + side * 34, face=-side)
            yield from ev_hit(V, mv, 2 if i % 3 == 2 else 1, side=side, react=m_react)
            yield 1
        if heavy and (until is None or D.f + 18 <= until):
            stop_proj(V)
            fight_cut(E, V, f'{label}L', k=2, zk=zk)
            side = -side
            blink(E, V.x + side * 44, face=-side)
            cam.to(6, 'in', zmul=1.12)
            yield 2
            yield from ev_hit(V, last, 3, side=side, react=react_heavy or m_react)
            yield 1
            land(E)

    def assist(H_, mv, V, power, scheme, label, side=None, react=None, cutz=None, fr=None, note=''):
        """un allié frappe (chacun SON coup du catalogue)"""
        H_.visible = True
        if side is None: side = 1 if H_.x >= V.x else -1
        if cutz: fight_cut(H_, V, label, k=cutz)
        r = yield from strike(H_, mv, V, power=power, scheme=scheme, side=side, react=react or m_react, fr=fr, note=note)
        return r

    def m_counter(V, mv='direct_en_fente', power=2, dodge=False, label='riposte', scheme='red'):
        """RIPOSTE de Metallix (vitesse copiée : il disparaît et réapparaît) ; dodge : la cible l'esquive (vitesse d'Evan)"""
        side = 1 if M.x >= V.x else -1
        if STATE.get('anchored'):                       # ancré : c'est la cible qui est près de lui
            kill_moves(V); V.x = M.x - side * 40; M.face = -side
        else:
            D.fx('streak', 4, 'over', x=M.x, y=M.y + 18, x2=V.x + side * 30, y2=V.y + 18, w=4, scheme='red', alpha=0.85)
            kill_moves(M); M.warp(V.x + side * 40, max(0.0, V.y)); M.face = -side
        fight_cut(M, V, label)
        if dodge:
            m = S.move_def(M, mv); an = M.sh.anim(m['anim'])
            M.play(mv, fps=an['fps'] or 14, loop='once')
            yield max(2, int(round(m['contact'] * FPS / (an['fps'] or 14))) - 1)
            blink(V, V.x - side * 60, face=side)
            pick('combat/whoosh/whoosh_rapide', 0.7, at=M)
            yield 4
            return None
        r = yield from strike(M, mv, V, power=power, scheme=scheme, side=side)
        return r

    def persist(e):
        """effet qui survit aux coupes"""
        if isinstance(e, list):
            for x in e: x['p']['keep'] = True
        elif e is not None: e['p']['keep'] = True
        return e

    def sync(frame, label=''):
        """attend l'image `frame` (temps musical) ; prévient si la phrase a débordé"""
        n = frame - D.f
        if n < 0:
            msg = f'[débordement] {label} : image {D.f} > {frame} ({-n} images)'
            print('  ' + msg); TL['avertissements'].append(msg)
            return
        if n > 0: yield n

    def fill(until_f, gen_fn, margin=0):
        """répète une phrase tant qu'elle tient avant until_f"""
        while D.f < until_f - margin:
            yield from gen_fn(until_f)

    # ================================================================== A : partie pleine (51,1 -> 88,66)
    THR = [None]
    MAURA = [None]
    EAURA = [None]

    def segA():
        # ---- A0 (51,1) : Evan devient DORÉ
        cur['seq'] = 'A0'
        show(EA)
        standup(EA, -60, face=1)
        EA.play('charge_d_energie', fps=20, loop='once')
        gp(EA, 10.5, sx=0.5, eye=0.42, label='A0 doré')
        white(1)
        aura_on(EA, 'gold_aura', 13, 1.0)
        D.fx('rays', 12, 'under', x=EA.x, y=EA.y + 18, n=16, len=1100, color=(90, 225, 255), alpha=0.55)
        D.fx('ring', 10, 'under', x=EA.x, y=EA.y + 16, r0=4, r1=60, flat=0.6, color=(110, 235, 255), width=3.0, alpha=0.9)
        D.fx('lines_r', 12, 'screen', x=EA.x, y=EA.y + 18, n=50, inner=0.3, alpha=0.5)
        pick('puissance/charge/montee_puissance', 0.8, align=False)
        pick('puissance/explosions/explosion_enorme', 0.75)
        cam.shake(40, 10)
        yield from sync(T(51.495), 'A0')

        # ---- A1 (51,5) : Metallix lâche TOUTES ses copies ; Evan doré esquive tout
        cur['seq'] = 'A1'
        show(E, M)
        standup(E, -120, face=1, pose='pointe_du_doigt_dynamique')
        standup(M, 80, y=46, face=-1); fly_pose(M, 'vol_griffes')
        THR[0] = persist(S.thrusters(M, 99999, power=0.9))
        MAURA[0] = persist(D.fx('aura', 99999, 'under', attach=M, scheme='purple', h=M.sh.stand_h * 1.3, w=M.sh.stand_w * 0.8, power=0.3, fadein=5))
        S.rim(M, '#cfe6ff', amt=0.7, light=(-0.6, 1.0), width=1, halo=0.3)
        S.eyes(M, 1.0, 4)
        pm([E, M], z=3.4, label='A1 large', hc=34, dy=10)
        EAURA[0] = persist(aura_on(E, 'gold_aura', 99999, 0.4))
        pick('tech/propulseurs/reacteur_vaisseau_grave', 0.35, dur=3.0, fo=0.6, align=False)
        yield 8
        # copie 1 : la lance du chaos (pouvoir d'Ashura)
        M.pose('crie_poing_arme', air=True)
        S.spear(M, dur=10, form=6, ang=200, length=40, w=3.4)
        pick('puissance/charge/aura', 0.5, align=False)
        yield 8
        lx, ly = M.x - 14, M.y + 26
        shoot('spear', lx, ly, E.x + 6, 10, 6, on_hit=lambda x, y: blast(x, 2, 'spear'))
        pick('combat/whoosh/whoosh_lourd', 0.7, at=M)
        yield 4
        blink(E, -40, face=1)                      # il n'est déjà plus là
        yield 4
        # copie 2 : le feu (pouvoir de Luna) — deux boules
        cut('A1b feu', M.x - 40, cam.cyg(5.0) + 26, 5.0, hc=18, roll=-3)
        M.pose('main_tendue', air=True)
        D.fx('orb', 8, 'over', x=M.x - 20, y=M.y + 22, r=8, scheme='fire', fadein=4)
        pick('puissance/feu/souffle_flamme', 0.7, at=M)
        yield 5
        shoot('fire', M.x - 20, M.y + 22, E.x - 10, 8, 6, on_hit=lambda x, y: blast(x, 4, 'fire'))
        yield 3
        shoot('fire', M.x - 20, M.y + 22, E.x + 30, 8, 7, on_hit=lambda x, y: blast(x, 4, 'fire'))
        yield 3
        blink(E, 10, face=1)
        yield 5
        # copie 3 : la psychokinésie (pouvoir d'Ink) — des dalles arrachées au toit
        cut('A1c psy', (E.x + M.x) / 2, cam.cyg(4.2) + 20, 4.2, hc=40, roll=2)
        M.pose('poings_leves', air=True)
        D.fx('aura', 14, 'under', attach=M, scheme='cyan', h=M.sh.stand_h * 1.4, w=M.sh.stand_w * 0.9, power=0.8, fadein=2)
        pick('puissance/vent/aspiration', 0.6, at=M, align=False)
        for k_ in range(3):
            shoot('psy', E.x - 60 + 40 * k_, 2, E.x - 8 + 14 * k_, 22, 6 + 2 * k_, arc=20, on_hit=lambda x, y: blast(x, 6, 'psy', 0.7))
        yield 7
        blink(E, M.x - 70, face=1)                 # et il est sous lui
        yield 5
        # PREMIER CONTACT : homing attack dorée -> le noyau essaie de copier
        cur['seq'] = 'A1d'
        fight_cut(E, M, 'A1d contact', k=1)
        yield from ev_hit(M, 'homing_attack', 2, side=-1, react=lambda V, A_, p: (tint(V, 'RWS'), S.core_blip(V, 8)))
        land(E, 8)
        yield from sync(T(53.817), 'A1d')
        # vue scanner : COPIE IMPOSSIBLE
        cur['seq'] = 'A1e'
        cut('A1e scanner', E.x + 20, cam.cyg(6.0) + 10, 6.0, hc=40)
        E.pose('sur_de_lui_yeux_mi_clos')
        S.scan(40, target=E, who='evan', label='EVAN', lock_at=6, tint=0.55,
               msg=dict(text='COPIE…', mode='analyse', then='COPIE IMPOSSIBLE — 1 024 SOURCES', t_switch=12, stable_at=22, t0=2),
               glitch_at=(14, 30), max_s=1.5)
        pick('tech/scan/scanner_rapide', 0.6, align=False)
        pick('tech/bips/erreur_buzz_jeu', 0.7, f=D.f + 14)
        pick('tech/glitch/interference_hf', 0.6, f=D.f + 16, align=False)
        yield 26
        sub('evan', 'Mille vingt-quatre. Bonne chance.', dur=50)
        yield 14
        # le noyau grille : il recule (en vol)
        cur['seq'] = 'A1f'
        fight_cut(M, E, 'A1f grille', k=4)
        M.pose('endommage_etincelles', air=True)
        S.core_blip(M, 10)
        D.fx('sparks', 14, 'over', attach=M, off='core', n=16, speed=1.2, scheme='red', ang=90, spread=170)
        D.fx('bolt', 10, 'over', attach=M, off=(0, M.mid), r=14, n=3, scheme='red')
        pick('puissance/electricite/court_circuit', 0.7, at=M)
        mgo(M, D.move(M, dx=30, dy=8, dur=10, e='out'))
        yield 12
        # ---- A2 : Evan le prend de face, rafales (coups lourds sur 57,31 et 57,69)
        cur['seq'] = 'A2'
        M.pose('garde_en_vol', air=True)
        DL = T(57.307) - 16
        while D.f < DL - 14:
            yield from ev_burst(M, n=3, heavy=False, label='A2r', until=DL)
            if D.f < DL - 16: yield from m_counter(E, mv='coup_de_poing_aerien', dodge=True, label='A2esq')
        # gros coup 57,31 : homing attack lourde (projection) / 57,69 : Erzo le renvoie
        yield from sync(T(57.307) - 14, 'A2 avant 57,31')
        fight_cut(E, M, 'A2L1', k=2)
        side = 1 if E.x >= M.x else -1
        blink(E, M.x + side * 50, face=-side)
        cam.to(10, 'in', zmul=1.15)
        prep_evan('homing_attack', M)
        S.homing_lock(M, dur=10, scheme='gold')
        pick('combat/whoosh/whoosh_lourd', 0.6, at=E)
        yield from sync(T(57.307) - 6, 'A2L1b')
        yield from ev_hit(M, 'homing_attack', 3, side=side)
        land(E, 8)
        yield from sync(T(57.69) - 6, 'A2L2')
        stop_proj(M)
        show(E, M, K)
        standup(K, M.x - side * 60, face=side)
        K.y = max(0.0, M.y - 4)
        fight_cut(K, M, 'A2L2 Erzo', k=3)
        yield from strike(K, 'plongeon_poing_en_avant', M, power=3, scheme='white', side=-side, react=m_react,
                          note='Erzo le renvoie')
        land(K, 8)


    # ================================================================== alliés : chacun SON geste
    def lead(Att, mv, fps=None):
        """images entre le début d'un coup et son image d'impact"""
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim'])
        fps = fps or an['fps'] or 14
        return max(1, int(round(m['contact'] * FPS / fps)))

    HM = {'erzo': (['direct_gauche', 'grand_direct', 'direct_rapide_b', 'grand_direct_b', 'coup_de_pied_avant'], 'white'),
          'ashura': (['coup_tranchant', 'coup_de_pied_haut', 'coup_de_pied_retourne'], 'red'),
          'luna': (['coup_de_pied_croissant_enflamme', 'coup_de_pied_croissant', 'balayage_de_feu_circulaire'], 'fire'),
          'sasaki': (['coup_de_queue_tournoyant'], 'white')}
    HMI = {}
    GUARD = {'erzo': 'garde_profil_b', 'ashura': 'garde_prete', 'luna': 'en_garde', 'sasaki': 'garde_combat', 'ink': 'garde_poings_leves',
             'hanane': 'neutre_poings_sur_hanches'}

    def hmove(H_):
        lst, sc = HM[H_.char]
        i = HMI.get(H_.char, 0); HMI[H_.char] = i + 1
        return lst[i % len(lst)], sc

    def ground(*acts):
        for a in acts:
            stop_proj(a); a.y = 0.0; a.rot = 0.0

    def hero_hit(H_, V, power, label, side=None, until=None, react=None, k=None):
        """coup d'un allié sur V : corps à corps (Erzo, Ashura, Luna, Sasaki), éclair (Hanane), poussée psychique (Ink)"""
        if until is not None and D.f + 14 > until: return
        stop_proj(V)
        H_.visible = True; H_.alpha = 1.0
        if side is None: side = 1 if H_.x >= V.x else -1
        if H_.char in HM:
            mv, sc = hmove(H_)
            if H_.char == 'ashura':
                chaos_tp(A, V.x + side * 46, V.y if V.y > 4 else 0.0, face=-side)
            elif abs(H_.x - V.x) > 80:
                H_.x = V.x + side * 70; H_.face = -side
            H_.y = 0.0 if V.y < 6 else V.y
            fight_cut(H_, V, label, k=k)
            yield from strike(H_, mv, V, power=power, scheme=sc, side=side, react=react or m_react)
            if H_.y > 0.5: land(H_)
        elif H_.char == 'hanane':
            yield from hanane_bolt(V, power, label, side=side, react=react)
        elif H_.char == 'ink':
            yield from ink_push(V, power, label, side=side, react=react)

    def hanane_bolt(V, power, label, side=None, react=None, cutit=True):
        """ÉCLAIR VERT du doigt d'Hanane : l'éclair part de son index et touche V (contact = le bout de l'éclair)"""
        if side is None: side = 1 if HN.x >= V.x else -1
        HN.visible = True
        if abs(HN.x - V.x) < 70 or abs(HN.x - V.x) > 200: HN.x = V.x + side * 120
        HN.y = 0.0; HN.face = -side
        if cutit: fight_cut(HN, V, label, k=5)
        HN.play('eclair_du_doigt', fps=8, loop='once')
        D.fx('bolt', 5, 'over', attach=HN, off=(-side * 4, HN.sh.stand_h * 0.62), r=8, n=2, scheme='green')
        pick('puissance/electricite/arc_electrique', 0.6, at=HN)
        yield 4
        lr, lh = HN.sh.lead_point(HN.gk, HN.faces, HN.air)
        hx, hy = HN.x + HN.face * lr, HN.y + lh
        cx_, cy_ = center(V)
        D.fx('bolt', 6 + power, 'over', x=hx, y=hy, x2=cx_, y2=cy_, r=6, n=3, scheme='green')
        D.fx('flash', 2, 'screen', color=(120, 255, 150), alpha=0.25)
        hitfx(cx_, cy_, power, 'green', 0 if HN.face > 0 else 180, V)
        log_hit(HN, V, power, 'eclair', "hanane.eclair_du_doigt (bout de l'éclair)")
        pick('puissance/foudre/tonnerre_court' if power >= 3 else 'puissance/electricite/decharge_tesla', 0.8, at=V, coup=min(4, max(2, power)))
        (react or m_react)(V, HN, power)
        freeze(FRZ[power]); yield FRZ[power]

    def ink_push(V, power, label, side=None, react=None, cutit=True):
        """POUSSÉE PSYCHIQUE d'Ink : paume projetée, onde cyan qui frappe V à distance"""
        if side is None: side = 1 if I.x >= V.x else -1
        I.visible = True
        if abs(I.x - V.x) < 60 or abs(I.x - V.x) > 180: I.x = V.x + side * 100
        I.y = 0.0; I.face = -side
        if cutit: fight_cut(I, V, label, k=3)
        I.pose('main_tendue_psychokinese')
        D.fx('aura', 8, 'under', attach=I, scheme='cyan', h=I.sh.stand_h * 1.3, w=I.sh.stand_w * 0.9, power=0.7, fadein=2)
        yield 3
        I.play('poussee_psychique', fps=10, loop='once')
        lr, lh = I.sh.lead_point(I.gk, I.faces, I.air)
        hx, hy = I.x + I.face * lr, I.y + lh
        cx_, cy_ = center(V)
        D.fx('ring', 6, 'over', x=hx, y=hy, r0=4, r1=24, flat=0.5, color=(255, 240, 120), width=3.0, alpha=0.9)
        D.fx('streak', 4, 'over', x=hx, y=hy, x2=cx_, y2=cy_, w=7, scheme='cyan', alpha=0.85)
        pick('puissance/vent/souffle_puissant', 0.6, at=I)
        yield 2
        hitfx(cx_, cy_, power, 'cyan', 0 if I.face > 0 else 180, V)
        log_hit(I, V, power, 'psychokinese', "ink.poussee_psychique (onde)")
        hit_snd(power, V is M, at=V)
        (react or m_react)(V, I, power)
        freeze(FRZ[power]); yield FRZ[power]

    def m_shoot(V, kind, label, hit=False, power=2):
        """Metallix tire avec un pouvoir COPIÉ (feu de Luna, lance d'Ashura) ; hit=False : V esquive / pare"""
        side = 1 if M.x >= V.x else -1
        M.face = -side
        fight_cut(M, V, label, k=0)
        if kind == 'spear':
            M.pose('main_tendue' if M.y < 4 else 'garde_en_vol', air=M.y > 4)
            S.spear(M, dur=9, form=5, ang=180 if side > 0 else 0, length=38, w=3.2)
            pick('puissance/charge/aura', 0.45, align=False)
            yield 6
        else:
            M.pose('main_tendue' if M.y < 4 else 'garde_en_vol', air=M.y > 4)
            D.fx('orb', 6, 'over', attach=M, off=(14, M.sh.stand_h * 0.55), r=7, scheme='fire', fadein=3)
            pick('puissance/feu/souffle_flamme', 0.6, at=M)
            yield 4
        lr, lh = M.sh.lead_point(M.gk, M.faces, M.air)
        x0, y0 = M.x + M.face * lr, M.y + lh
        cx_, cy_ = center(V)
        if hit:
            shoot(kind, x0, y0, cx_, cy_, 5)
            yield 5
            hitfx(cx_, cy_, power, 'fire' if kind == 'fire' else 'red', 0 if M.face > 0 else 180, V)
            log_hit(M, V, power, 'tir copié', f'metallix : {kind} copié')
            hit_snd(power, False, at=V)
            pick('puissance/feu/boule_de_feu' if kind == 'fire' else 'puissance/explosions/explosion_petite', 0.6, at=V)
            react_default(V, M, power)
            freeze(FRZ[power]); yield FRZ[power]
        else:
            shoot(kind, x0, y0, cx_ - side * 80, 4, 7, on_hit=lambda x, y: blast(x, 3, kind))
            yield 3
            if V is E: blink(E, E.x - side * 50, face=side)
            elif V.char in GUARD: V.pose(GUARD[V.char])
            yield 4

    def m_strike(V, mv, power=2, label='riposte', blocked=None):
        """Metallix frappe (vitesse copiée : traînée rouge, il est déjà là) ; blocked = pose de garde : PARÉ"""
        side = 1 if M.x >= V.x else -1
        if abs(M.x - V.x) > 70 and STATE.get('anchored'):
            kill_moves(V); V.x = M.x - side * 50
        elif abs(M.x - V.x) > 70:
            D.fx('streak', 4, 'over', x=M.x, y=M.y + 18, x2=V.x + side * 34, y2=max(0, V.y) + 18, w=4, scheme='red', alpha=0.85)
            kill_moves(M); M.warp(V.x + side * 44, M.y if M.y > 4 else 0.0)
            pick('combat/whoosh/whoosh_tres_court', 0.5, at=M)
        fight_cut(M, V, label)
        r = yield from strike(M, mv, V, power=power, scheme='red', side=side, blocked=blocked)
        return r


    # ================================================================== mêlée générale, coups lourds calés sur la musique
    def m_air_react(V, Att, power):
        """Metallix touché EN VOL : il recule dans l'air (propulseurs), sans tomber"""
        tint(V, 'RWRS' if power >= 3 else 'RW')
        set_look(V, 'pose', 'recule_en_fente', air=True)
        mgo(V, D.move(V, dx=Att.face * (8 + 12 * power), dy=4 * (power - 1), dur=5 + power, e='out3'))
        V.trail_n = 3; V.trail_alpha = 0.3
        def g():
            yield 8
            V.trail_n = 0
            if V.y > 4: V.pose('garde_en_vol', air=True)
        now(g())
        S.core_blip(V, dur=4)

    def hv_evan(f_hit, label, power=3, react=None, side=None):
        """coup lourd d'Evan pile sur l'image f_hit (homing attack)"""
        stop_proj(M)
        yield from sync(f_hit - lead(E, 'homing_attack') - 4, label)
        if side is None: side = 1 if E.x >= M.x else -1
        fight_cut(E, M, label, k=2)
        blink(E, M.x + side * 48, face=-side)
        cam.to(8, 'in', zmul=1.14)
        yield from sync(f_hit - lead(E, 'homing_attack'), label)
        yield from ev_hit(M, 'homing_attack', power, side=side, react=react)
        land(E, 8)

    def hv_hero(H_, mv, f_hit, label, power=3, sc=None, react=None, side=None):
        """coup lourd d'un allié pile sur l'image f_hit (son coup à lui)"""
        stop_proj(M)
        if side is None: side = 1 if H_.x >= M.x else -1
        nb = lead(H_, mv)
        yield from sync(f_hit - nb - 2, label)
        H_.visible = True
        if H_ is A: chaos_tp(A, M.x + side * 46, M.y if M.y > 4 else 0.0, face=-side)
        else: H_.x = M.x + side * 60; H_.face = -side
        H_.y = 0.0 if M.y < 6 else M.y
        fight_cut(H_, M, label, k=2)
        cam.to(nb + 2, 'in', zmul=1.12)
        yield from sync(f_hit - nb, label)
        sc = sc or HM.get(H_.char, ([], 'white'))[1]
        yield from strike(H_, mv, M, power=power, scheme=sc, side=side, react=react or m_react)
        if H_.y > 0.5: land(H_)

    def hv_bolt(f_hit, label, power=3):
        yield from sync(f_hit - 4, label)
        yield from hanane_bolt(M, power, label)

    def hv_push(f_hit, label, power=3):
        yield from sync(f_hit - 5, label)
        yield from ink_push(M, power, label)

    BRI = [0]

    def brawl(until, cast, label, heavies=(), counters=True):
        """MÊLÉE jusqu'à `until` : rafales d'Evan, coups des alliés, ripostes de Metallix (esquivées, parées ou qui
        touchent) ; heavies = [(image, générateur)] : coups lourds calés sur la musique"""
        hv = sorted(heavies, key=lambda h: h[0])
        for (fh, fn) in hv + [(until + 40, None)]:
            end = fh - 12 if fn is not None else until
            while D.f < end - 8:
                f_before = D.f
                k = BRI[0]; BRI[0] += 1
                r = k % 5
                if r in (0, 3):
                    yield from ev_burst(M, n=3 if r == 0 else 2, heavy=False, label=f'{label}e', until=end)
                elif r in (1, 4):
                    H_ = cast[(k // 5 + (r == 4)) % len(cast)]
                    yield from hero_hit(H_, M, 2 if (k % 3 == 0) else 1, f'{label}h', until=end)
                elif counters and D.f + 18 < end:
                    c = (k // 5) % 4
                    tgt = [E, K, A, L][c % 4]
                    if tgt is not E and tgt not in cast: tgt = E
                    if c == 0:
                        yield from m_counter(E, mv='direct_en_fente', dodge=True, label=f'{label}esq')
                    elif c == 1 and tgt.char in GUARD:
                        tgt.visible = True; tgt.y = 0.0
                        if abs(tgt.x - M.x) > 70: tgt.x = M.x - 50
                        yield from m_strike(tgt, 'coup_de_pied_frontal', 2, f'{label}par', blocked=GUARD[tgt.char])
                    elif c == 2:
                        yield from m_strike(E, 'direct_en_fente', 2, f'{label}tou')
                        land(E)
                    else:
                        yield from m_shoot(tgt if tgt.char in GUARD else E, 'fire' if k % 2 else 'spear', f'{label}tir')
                else:
                    yield from ev_burst(M, n=2, heavy=False, label=f'{label}e', until=end)
                if D.f == f_before: yield 1
            if fn is not None:
                yield from fn
        yield from sync(until, label + ' fin')


    def split2(left_acts, right_acts, lz=7.0, rz=7.0, ang=8.0, label='split', lsx=0.0, rsx=0.0, ly=None, ry=None):
        """écran partagé en 2 cases (diagonale) : chaque case ne montre que ses persos"""
        cut(label, 0.0, cam.cyg(5.0), 5.0, val='split')
        def cxy(acts, z, dx, y):
            cs = [center(a) for a in acts]
            cx = sum(c[0] for c in cs) / len(cs) + dx
            cy = (sum(c[1] for c in cs) / len(cs) + 2) if y is None else y
            return cx, cy
        lx, ly_ = cxy(left_acts, lz, lsx, ly); rx, ry_ = cxy(right_acts, rz, rsx, ry)
        pl = D.panel(cx=lx, cy=ly_, z=lz, hc=20.0); pr = D.panel(cx=rx, cy=ry_, z=rz, hc=20.0)
        D.split_diag(pl, pr, ang=ang, show=[list(left_acts), list(right_acts)], white={0: 1})
        return pl, pr

    # ================================================================== A (suite) : le bras de fer d'Ink, 57,7 -> 63,5
    def segA2():
        cur['seq'] = 'A3'
        yield from sync(T(57.69) + 10, 'A3')
        # Metallix retombe sur le toit et ATTRAPE Evan avec la psychokinésie copiée d'Ink
        stop_proj(M); stop_proj(E)
        show(E, M)
        standup(M, 40, face=-1, pose='main_tendue')
        standup(E, -36, y=22, face=1, pose='vacille_panique', air=True)
        cut('A3a prise', 0, cam.cyg(5.6) + 14, 5.6, hc=22, roll=-2)
        persist(D.fx('aura', 80, 'under', attach=M, scheme='cyan', h=M.sh.stand_h * 1.3, w=M.sh.stand_w * 0.85, power=0.5, fadein=3))
        HOLD = persist(D.fx('aura', 80, 'under', attach=E, scheme='cyan', h=E.sh.stand_h * 1.3, w=E.sh.stand_w, power=0.5, fadein=3))
        BOLT = persist(D.fx('bolt', 80, 'over', x=M.x - 12, y=M.y + 22, x2=E.x + 4, y2=E.y + 16, r=5, n=2, scheme='cyan'))
        SL = [persist(D.fx('s20_slab', 80, 'over', x=-80 + 50 * k_, y=34 + 10 * (k_ % 2), w=30, h=12, rot=8 - 9 * k_, aura=1.0,
                           bob=2.5, fadein=6)) for k_ in range(3)]
        pick('puissance/vent/aspiration', 0.7, at=M, align=False)
        pick('puissance/charge/aura', 0.5, align=False)
        mgo(E, D.move(E, y=30, dur=18, e='out'))
        yield 20
        # écran partagé : Ink | Metallix, chacun la main tendue
        cur['seq'] = 'A3b'
        standup(I, -260, face=1, pose='main_tendue_psychokinese')
        persist(D.fx('aura', 60, 'under', attach=I, scheme='cyan', h=I.sh.stand_h * 1.25, w=I.sh.stand_w * 0.8, power=0.45, fadein=3))
        split2([I], [M, E], lz=9.0, rz=6.5, ang=8.0, label='A3b split', lsx=4, rsx=-10)
        sub('ink', "C'est MA psychokinésie.", dur=34)
        pick('puissance/charge/montee_puissance', 0.5, align=False)
        yield 26
        cur['seq'] = 'A3c'
        gp(I, 13.0, sx=0.5, eye=0.38, label='A3c GP Ink', push=1.06)
        I.pose('main_tendue_aura')
        sub('ink', 'Je sais où elle lâche.', dur=42)
        yield 11
        cur['seq'] = 'A3d'
        cut('A3d champ', (E.x + M.x) / 2, cam.cyg(7.0) + 22, 7.0, hc=14, roll=3)
        M.pose('poings_leves')
        D.fx('bolt', 9, 'over', attach=E, off=(0, 16), r=14, n=3, scheme='cyan')
        D.fx('sparks', 9, 'over', x=M.x - 10, y=M.y + 22, n=10, speed=0.8, scheme='cyan', ang=150, spread=60)
        pick('puissance/electricite/gresillement', 0.6, at=M)
        handheld(9, 6.0)
        yield from sync(T(60.407) - 4, 'A3d')
        # 60,41 : Ink serre le poing -> le champ lâche, les dalles reviennent sur Metallix
        cur['seq'] = 'A3e'
        show(I, E, M)
        I.x = M.x - 170; I.face = 1
        I.play('saisie_psychique_poing', fps=14, loop='once')
        cut('A3e lâche', M.x - 70, cam.cyg(4.6) + 12, 4.6, hc=26, roll=-3)
        for e_ in [HOLD, BOLT] + SL: e_['dur'] = max(0, D.f - e_['t0'])
        for k_ in range(3):
            shoot('psy', -80 + 50 * k_, 34 + 10 * (k_ % 2), M.x - 4 + 4 * k_, M.y + 18 + 4 * k_, 4)
        pick('combat/whoosh/whoosh_lourd', 0.7, at=M)
        yield 4
        cx_, cy_ = center(M)
        hitfx(cx_, cy_, 3, 'cyan', 0, M)
        log_hit(I, M, 3, 'psychokinese', "les dalles d'Ink reviennent sur Metallix")
        hit_snd(3, True, at=M); pick('combat/sol/fracas_bois', 0.6, at=M)
        blast(M.x, M.y + 18, 'psy', 1.0, snd=False)
        project(M, 1, 1.5)
        E.pose('tombe', air=True); land(E, 7)
        freeze(7); yield 7
        # 60,4 -> 61,95 : Evan enchaîne ; 61,95 : Ashura (chaos control) ; 63,49 : l'éclair d'Hanane
        cur['seq'] = 'A4'
        yield from brawl(T(63.495) + 10, [K, L, HN, I], 'A4',
                         heavies=[(T(61.951), hv_hero(A, 'coup_de_pied_retourne', T(61.951), 'A4 Ashura 61,95')),
                                  (T(63.495), hv_bolt(T(63.495), 'A4 éclair 63,49'))])

    # ================================================================== A (suite) : poursuite dans le ciel, 63,5 -> 70,08
    def ev_air_hit(power, label, side=None):
        """Evan saute d'une dalle (Ink les fait flotter) et frappe Metallix en vol (homing attack)"""
        if side is None: side = 1 if E.x >= M.x else -1
        stop_proj(E)
        E.x = M.x + side * 70; E.y = max(0.0, M.y - 30); E.face = -side
        sx_ = E.x
        D.fx('s20_slab', 14, 'under', x=sx_, y=E.y - 3, w=30, h=10, rot=4 * side, aura=1.0, fadein=2)
        E.play('jaillit_vers_le_haut', fps=14, loop='once', air=True)
        fight_cut(E, M, label)
        pick('combat/whoosh/whoosh_rapide', 0.6, at=E)
        mgo(E, D.move(E, y=M.y - 6, dx=-side * 18, dur=4, e='out'))
        yield 4
        r = yield from ev_hit(M, 'homing_attack', power, side=side, react=m_air_react)
        mgo(E, D.move(E, dx=side * 30, dy=14, dur=6, e='out'))       # rebond (le contrecoup de la homing attack)
        E.play('salto_arriere', fps=18, loop='once', air=True)
        def g():
            yield 7
            land(E, 8)
        now(g())
        return r

    def segA3():
        cur['seq'] = 'A5'
        yield from sync(T(63.495) + 12, 'A5')
        # il redécolle (il a encore ses propulseurs) : « Vous rampez. Moi, je vole. »
        ground(M)
        show(M, E, I, HN)
        standup(M, 30, face=-1); fly_pose(M, 'vol_bras_croises_tete_haute')
        standup(E, -60, face=1, pose='pointe_du_doigt_dynamique')
        standup(I, -150, face=1, pose='souleve')
        cut('A5a décolle', M.x - 20, cam.cyg(4.4) + 30, 4.4, hc=8, roll=-4)
        mgo(M, D.move(M, y=64, dur=22, e='out'))
        pick('tech/propulseurs/reacteur_decollage', 0.6, at=M, align=False)
        THR[0]['p']['power'] = 1.3
        sub('metallix', 'Vous rampez. Moi, je vole.', dur=46)
        yield 22
        # Ink fait flotter des dalles : Evan s'en sert comme tremplins
        cur['seq'] = 'A5b'
        cut('A5b dalles', I.x + 60, cam.cyg(5.0) + 26, 5.0, hc=20, roll=2)
        I.pose('souleve')
        aura_on(I, 'cyan', 18, 0.45)
        for k_ in range(3):
            D.fx('s20_slab', 18, 'over', x=I.x + 20 + 40 * k_, y=8 + 16 * k_, w=30, h=11, rot=-6 + 7 * k_, aura=1.0, fadein=4, bob=1.5)
        pick('puissance/vent/aspiration', 0.55, at=I, align=False)
        sub('ink', 'Evan ! Les dalles !', dur=34)
        yield 16
        cur['seq'] = 'A5c'
        M.y = 64
        DL = T(66.98) - 6
        k_ = 0
        while D.f < DL - 22:
            yield from ev_air_hit(2 if k_ % 3 == 2 else 1, f'A5c{k_}', side=1 if k_ % 2 else -1)
            k_ += 1
            if k_ % 2 == 0 and D.f < DL - 26:
                # il riposte en vol : coup de pied plongeant sur Evan (Evan touché, culbute)
                stop_proj(E)
                side = 1 if M.x >= E.x else -1
                E.y = M.y - 4; E.pose('tombe', air=True)
                yield from m_strike(E, 'coup_de_pied_aerien', 2, f'A5r{k_}')
                land(E, 10)
        # Sasaki (il vole, lui) et Ashura (chaos control en l'air) le harcèlent
        cur['seq'] = 'A5d'
        yield from sync(T(66.98) - 4, 'A5d')
        side = -1
        standup(SA, M.x + side * 60, y=M.y, face=-side); SA.play('vol_en_avant', fps=16, loop='loop', air=True)
        fight_cut(SA, M, 'A5d Sasaki', k=4)
        mgo(SA, D.move(SA, x=M.x + side * 30, dur=4, e='out'))
        yield 4
        yield from strike(SA, 'tornade_de_queues', M, power=2, scheme='white', side=side, react=m_air_react)
        yield 2
        A.visible = True
        chaos_tp(A, M.x - side * 40, y=M.y + 4, face=side)
        yield 3
        fight_cut(A, M, 'A5e Ashura air', k=1)
        yield from strike(A, 'vrille_coup_de_pied_aerien', M, power=2, scheme='red', side=-side, react=m_air_react)
        land(A, 10)
        SA.play('vol_stationnaire', fps=12, loop='loop', air=True)
        # Hanane le tire comme un pigeon depuis le toit
        cur['seq'] = 'A5f'
        standup(HN, M.x + 110, face=-1)
        yield from hanane_bolt(M, 2, 'A5f éclair', side=1, react=m_air_react)
        # il crache du feu copié sur tout le monde
        cur['seq'] = 'A5g'
        yield from m_shoot(SA, 'fire', 'A5g feu sur Sasaki', hit=True, power=2)
        SA.pose('recule_effraye', air=True)
        mgo(SA, D.move(SA, y=10, dur=12, e='io'))
        DL = T(70.078) - 16
        k_ = 0
        while D.f < DL - 22:
            yield from ev_air_hit(1 + (k_ % 2), f'A5h{k_}', side=1 if k_ % 2 else -1)
            k_ += 1
        # 70,08 : LUNA brûle ses propulseurs
        cur['seq'] = 'A6'
        yield from sync(T(70.078) - 12, 'A6')
        side = -1                                         # elle arrive par derrière lui (il regarde à droite)
        M.face = 1; M.pose('vol', air=True)
        standup(L, M.x + side * 90, y=M.y, face=-side)
        L.play('dash_enflamme', fps=14, loop='once', air=True)
        cut('A6a Luna', (L.x + M.x) / 2, M.y + 20, 5.6, hc=40, roll=-5)
        pick('puissance/feu/jet_de_flammes', 0.7, at=L)
        D.fx('puff', 12, 'under', x=L.x, y=L.y + 14, kind='fire_m', scale=0.8)
        yield from sync(T(70.078) - lead(L, 'dash_enflamme'), 'A6 dash')
        def burn(V, Att, power):
            tint(V, 'RWRS')
            THR[0]['dur'] = max(0, D.f - THR[0]['t0'])                 # plus de flammes aux semelles
            D.fx('puff', 30, 'over', attach=V, off=(0, 2), kind='fire_l', scale=0.7)
            for k2 in range(6):
                D.fx('puff', 26, 'under', delay=4 + 5 * k2, attach=V, off=(0, 0), kind='smoke_m', scale=0.7)
            D.fx('sparks', 16, 'over', x=V.x, y=V.y + 2, n=18, speed=1.4, scheme='fire', ang=-90, spread=120)
            pick('puissance/explosions/explosion_moyenne', 0.8, at=V)
            pick('tech/propulseurs/turbine_arret', 0.7, at=V, align=False)
            set_look(V, 'pose', 'recule_en_fente', air=True)
        yield from strike(L, 'dash_enflamme', M, power=3, scheme='fire', side=side, react=burn, note='brûle les propulseurs')
        land(L, 10)
        # il tombe comme une pierre
        cur['seq'] = 'A6b'
        M.pose('descend_bras_ecartes', air=True)
        cut('A6b chute', M.x + 10, cam.cyg(4.2) + 30, 4.2, hc=60, roll=6)
        def fall():
            yield from D.move(M, y=0.0, dx=24, dur=9, e='in')
            S.crash(M.x, 1.2)
            M.pose('atterrit_accroupi')
            pick('combat/chutes/impact_sol_lourd', 0.9, at=M, coup=3)
            cam.shake(60, 10)
        mgo(M, fall())
        yield 12
        cur['seq'] = 'A6c'
        standup(L, M.x - 80, face=1, pose='flamme_dans_la_paume_fixe')
        show(L, M)
        cut('A6c Luna', L.x + 30, cam.cyg(7.0) + 10, 7.0, hc=24)
        cam.to(40, 'out', zmul=1.05)
        sub('luna', 'Plus de propulseurs, boîte de conserve.', dur=48)
        yield 12

    # ================================================================== A (suite) : au sol, tout le monde, 70,1 -> 80,1 ; la pince
    def segA4():
        cur['seq'] = 'A7'
        ground(M, E, K, A, L, HN, I, SA)
        for a_, x_ in ((E, -60), (K, 90), (A, 150), (L, -130), (HN, 210), (I, -210), (SA, -260)):
            standup(a_, x_, face=1 if x_ < 0 else -1)
        standup(M, 20, face=-1, pose='garde')
        M.visible = True
        yield from brawl(T(80.142) - 30, [K, A, L, HN, I, SA], 'A7',
                         heavies=[(T(72.017), hv_evan(T(72.017), 'A7 72,02')),
                                  (T(72.795), hv_hero(K, 'grand_direct', T(72.795), 'A7 Erzo 72,80')),
                                  (T(74.339), hv_push(T(74.339), 'A7 Ink 74,34')),
                                  (T(77.043), hv_hero(L, 'balayage_de_feu_circulaire', T(77.043), 'A7 Luna 77,04')),
                                  (T(78.593), hv_evan(T(78.593), 'A7 78,59'))])
        # il veut fuir (vitesse copiée), plus de propulseurs : la PINCE de Darky l'ancre au toit (80,14)
        cur['seq'] = 'A8'
        stop_proj(M); ground(M)
        show(M, DM, E, K)
        standup(DM, -210, face=1, pose='machine')
        standup(M, 10, face=1, pose='saute')
        cut('A8a fuite', M.x + 40, cam.cyg(4.8) + 16, 4.8, hc=24, roll=3)
        D.fx('streak', 5, 'over', x=M.x - 60, y=18, x2=M.x, y2=18, w=4, scheme='red', alpha=0.8)
        D.fx('puff', 14, 'under', x=M.x, y=2, kind='smoke_m', scale=0.6)
        pick('tech/propulseurs/turbine_arret', 0.5, at=M, align=False)
        mgo(M, D.move(M, x=M.x + 50, y=18, dur=10, e='out'))
        yield 8
        # la chaîne part du piston de la machine
        cur['seq'] = 'A8b'
        cut('A8b pince', (DM.x + M.x) / 2, cam.cyg(5.0) + 20, 5.0, hc=30, roll=-3)
        x0, y0 = tipw()
        DM.pose('pince_partie')
        P = carrier(x0, y0)
        D.fx('s20_chain', 7, 'under', attach=P, x0=x0, y0=y0, sag=0.0, kp=0.7, open=True)
        def fly_p():
            for i in range(1, 7):
                P.x = x0 + (M.x - 2 - x0) * i / 6; P.y = y0 + (M.y + 3 - y0) * i / 6
                yield 1
        D.go(fly_p())
        sfx('tech/servos/treuil_electrique_01', 0.7, at=DM, align=False)
        pick('combat/whoosh/whoosh_lourd', 0.6, at=DM)
        yield from sync(T(80.142), 'A8 pince')
        STATE['anchored'] = True
        chain_on()
        cx_, cy_ = M.x, M.y + 3
        hitfx(cx_, cy_, 2, 'white', 180, M)
        log_hit(DM, M, 2, 'chope', 'la pince de Darky se referme sur la cheville')
        pick('combat/metal/metal_tres_lourd', 0.9, at=M, coup=3)
        pick('tech/servos/verin_pneumatique', 0.6, at=M)
        M.pose('recule_en_fente', air=True)
        def yank():
            yield from D.move(M, x=M.x - 26, y=0.0, dur=7, e='in')
            M.pose('atterrit_accroupi')
            S.crash(M.x, 0.7, decal='crack')
        mgo(M, yank())
        freeze(4); yield 4
        yield 6
        cur['seq'] = 'A8c'
        gp(DM, 9.0, sx=0.42, eye=0.36, label='A8c Darky', push=1.05)
        sub('darky', 'TU BOUGES PLUS, GRILLE-PAIN !', pos='cri', dur=46)
        handheld(30, 5.0)
        yield 24
        chain_refresh()

    def hv_double(f1, H1, mv1, f2, label):
        """deux coups lourds rapprochés (12 images) : un allié puis Evan qui enchaîne"""
        yield from hv_hero(H1, mv1, f1, label + ' a')
        side = 1 if H1.x < M.x else -1                       # Evan arrive de l'autre côté
        blink(E, M.x + side * 46, face=-side)
        prep_evan('homing_attack', M)
        fight_cut(E, M, label + ' b', k=1)
        yield from sync(f2 - lead(E, 'homing_attack'), label + ' b')
        yield from ev_hit(M, 'homing_attack', 3, side=side)
        land(E, 8)

    # ================================================================== A (fin) : il est ancré, ils frappent, 80,1 -> 88,66
    def segA5():
        cur['seq'] = 'A9'
        ground(M, E, K, A, L, HN, I, SA)
        standup(M, 20, face=-1, pose='garde')
        chain_refresh()
        for a_, x_ in ((E, -50), (K, 90), (A, 150), (L, -120), (HN, 210), (I, -170), (SA, 260)):
            standup(a_, x_, face=1 if x_ < 0 else -1)
        yield from brawl(T(88.66), [K, A, L, HN, I, SA], 'A9',
                         heavies=[(T(82.083), hv_double(T(82.083), K, 'grand_direct_b', T(82.466), 'A9 82,08')),
                                  (T(83.627), hv_hero(L, 'coup_de_pied_croissant_enflamme', T(83.627), 'A9 Luna 83,63')),
                                  (T(84.021) + 6, hv_bolt(T(84.021) + 6, 'A9 éclair 84,02')),
                                  (T(88.271), hv_evan(T(88.271), 'A9 88,27'))])

    # ================================================================== B : partie légère, 88,66 -> 101,04 — il copie un par un
    def m_copy(V, label, what, n=34):
        """vue scanner : il verrouille V et COPIE son pouvoir (« DONNÉE COPIÉE : … »)"""
        cut(label, V.x, cam.cyg(6.5) + 10, 6.5, hc=30)
        S.scan(n, target=V, who=V.char, lock_at=5, tint=0.5, copy=dict(label=what, who=V.char, t0=8, fill=12), max_s=1.3)
        pick('tech/scan/scanner_rapide', 0.55, align=False)
        S.core_pulse(M, 1, period=n, peak=1.0)
        yield n

    def segB():
        cur['seq'] = 'B1'
        STATE['hud'] = 1.0
        ground(M, E, K, A, L, HN, I, SA)
        standup(M, 20, face=1, pose='garde')
        chain_refresh()
        for a_, x_ in ((E, -60), (K, -120), (A, 150), (L, 100), (HN, 210), (I, -180), (SA, 250)):
            standup(a_, x_, face=1 if x_ < M.x else -1)
        # il copie Ink... et s'en sert sur Luna
        yield from m_copy(I, 'B1 copie Ink', 'PSYCHOKINÉSIE')
        cur['seq'] = 'B1b'
        show(M, L, E, K, A, HN, I, SA, DM)
        M.face = 1; M.pose('main_tendue')
        D.fx('aura', 20, 'under', attach=M, scheme='cyan', h=M.sh.stand_h * 1.3, w=M.sh.stand_w * 0.85, power=0.5, fadein=2)
        fight_cut(M, L, 'B1b sur Luna', k=0)
        shoot('psy', M.x + 10, 30, L.x - 4, 22, 6)
        pick('puissance/vent/souffle_puissant', 0.5, at=M)
        yield 6
        cx_, cy_ = center(L)
        hitfx(cx_, cy_, 2, 'cyan', 0, L); log_hit(M, L, 2, 'tir copié', 'dalle (psychokinésie copiée) sur Luna')
        hit_snd(2, False, at=L); pick('combat/sol/fracas_bois', 0.5, at=L)
        react_default(L, M, 2)
        freeze(4); yield 4
        yield 10
        # ... puis Luna : le feu, sur Erzo
        cur['seq'] = 'B2'
        yield from m_copy(L, 'B2 copie Luna', 'FEU')
        cur['seq'] = 'B2b'
        M.face = -1
        yield from m_shoot(K, 'fire', 'B2b feu sur Erzo', hit=True, power=2)
        yield 8
        # Evan tente une rafale : Metallix pare (il a ses yeux partout)
        cur['seq'] = 'B3'
        yield from ev_burst(M, n=2, heavy=False, label='B3e')
        yield 4
        # ... puis Ashura : le chaos, sur Hanane
        cur['seq'] = 'B4'
        yield from m_copy(A, 'B4 copie Ashura', 'CHAOS CONTROL')
        cur['seq'] = 'B4b'
        M.face = 1
        yield from m_shoot(HN, 'spear', 'B4b lance sur Hanane', hit=True, power=2)
        yield 8
        # Evan comprend
        cur['seq'] = 'B5'
        standup(E, M.x - 70, face=1, pose='regarde_en_bas')
        show(E, M, K, L, HN)
        gp(E, 12.0, sx=0.45, eye=0.38, label='B5 GP Evan')
        sub('evan', 'Il nous prend un par un…', dur=52)
        yield 52
        cur['seq'] = 'B6'
        standup(EA, M.x - 70, face=1, pose='colere_poing')
        show(EA, M)
        gp(EA, 11.0, sx=0.5, eye=0.4, label='B6 souvenir')
        STATE['hud'] = 0.0
        D.fx('flash', 6, 'screen', color=(255, 255, 255), alpha=0.35)
        sub('evan', "Comme dans #bienvenue.", dur=44)
        yield 44
        STATE['hud'] = 1.0
        cur['seq'] = 'B7'
        standup(EA, M.x - 80, face=1, pose='crie_en_gesticulant')
        show(EA, K, L, A, HN, I, SA, DM, M)
        for a_, x_ in ((K, -150), (L, -200), (I, -250), (SA, -110)):
            standup(a_, x_, face=1)
        cut('B7 cri', EA.x - 40, cam.cyg(5.6) + 12, 5.6, hc=20, roll=-2)
        cam.to(30, 'out', zmul=1.08)
        sub('evan', 'TOUS EN MÊME TEMPS !', pos='cri', dur=34)
        yield 30
        cur['seq'] = 'B8'
        gp(EA, 10.0, sx=0.5, eye=0.4, label='B8 signal')
        EA.pose('colere_poing')
        sub('evan', 'À MON SIGNAL !', pos='cri', dur=30)
        yield 24
        cur['seq'] = 'B9'
        show(K, L, A, HN, I, SA, DM, M)
        K.pose('poings_entrechoques_fixe'); L.pose('flamme_dans_la_paume_fixe'); I.pose('poing_serre'); SA.pose('garde_combat')
        A.pose('claquement_doigts_pret'); HN.pose('cri_de_puissance')
        pm([K, L, I, SA], z=5.0, label='B9 ils hochent la tête', hc=26)
        yield from sync(T(101.044), 'B fin')

    # ================================================================== écran partagé en 3 cases
    def split3(specs, label, ang=7.0):
        """3 cases verticales penchées ; specs = [(cx, cy, z)] (chaque case filme un autre endroit du toit)"""
        cut(label, specs[1][0], specs[1][1], specs[1][2], val='split3')
        cams = [D.panel(cx=cx, cy=cy, z=z, hc=22.0) for (cx, cy, z) in specs]
        t_ = math.tan(math.radians(ang))
        b1, b2 = W / 3, 2 * W / 3
        polys = [[(0.0, 0.0), (b1 - t_ * H / 2, 0.0), (b1 + t_ * H / 2, float(H)), (0.0, float(H))],
                 [(b1 - t_ * H / 2, 0.0), (b2 - t_ * H / 2, 0.0), (b2 + t_ * H / 2, float(H)), (b1 + t_ * H / 2, float(H))],
                 [(b2 - t_ * H / 2, 0.0), (float(W), 0.0), (float(W), float(H)), (b2 + t_ * H / 2, float(H))]]
        centres = [b1 / 2, W / 2, (b2 + W) / 2]
        tok = object(); STATE['split3'] = tok
        def g():
            while STATE.get('split3') is tok:
                sp = []
                for c, poly, cxp in zip(cams, polys, centres):
                    tt = list(c.tup()); tt[5] += cxp - W / 2
                    sp.append((tuple(tt), poly))
                D.split = sp
                yield 1
        D.go(g(), 'fx')
        return cams

    # ================================================================== C : chacun se place (101,04 -> 115,27), une coupe par temps
    BEAT = 0.387 * FPS

    def segC():
        cur['seq'] = 'C'
        light(0.12)
        ground(M, E, K, A, L, HN, I, SA)
        standup(M, 0, face=-1, pose='garde')
        chain_refresh()
        spots = dict(K=(-70,), L=(90,), A=(140,), HN=(230,), I=(-190,), SA=(-120,))
        standup(K, -260, face=1); standup(L, 300, face=-1); standup(A, 200, face=-1); standup(HN, 320, face=-1)
        standup(I, -320, face=1); standup(SA, -300, face=1)
        standup(E, -50, face=1)
        b0 = T(101.044)
        nb = int((T(115.27) - b0) / BEAT)
        plan = ['ev', 'K', 'ev', 'L', 'S3a', 'ev', 'A', 'ev', 'I', 'ev', 'SA', 'S3b', 'ev', 'HN', 'ev', 'DM', 'ev', 'K2', 'S3c',
                'ev', 'L2', 'ev', 'A2', 'ev', 'I2', 'ev', 'S3d', 'ev', 'SA2', 'ev', 'M', 'ev', 'HN2', 'ev', 'ev', 'ev', 'ev']
        for bi in range(nb):
            fb = b0 + int(round(bi * BEAT))
            yield from sync(fb, f'C temps {bi}')
            what = plan[bi % len(plan)]
            cur['seq'] = f'C{bi:02d}'
            if what == 'ev':
                # Evan l'occupe : un coup sur le temps
                side = 1 if bi % 4 < 2 else -1
                mv = ['coup_de_pied_haut', 'homing_attack', 'tornade', 'coup_de_pied_nonchalant'][bi % 4]
                stop_proj(M); M.y = 0.0
                kill_moves(E); E.x = M.x + side * 60; E.face = -side
                prep_evan(mv, M)
                fight_cut(E, M, f'C{bi} Evan')
                yield from ev_hit(M, mv, 2 if bi % 5 == 0 else 1, side=side, fr=2)
                if E.y > 0.5: land(E, 6)
            elif what in ('K', 'K2'):
                K.x = -150 if what == 'K' else -100; K.face = 1
                K.play('marche_garde_3_4_rapide' if what == 'K' else 'poings_entrechoques', fps=12, loop='once')
                mgo(K, D.move(K, x=K.x + 30, dur=10, e='out'))
                gp(K, 9.0, sx=0.5, eye=0.4, label=f'C{bi} Erzo se place', push=1.05)
                pick('combat/pas/reception_lourde' if what == 'K' else 'combat/coups/coup_poing_moyen', 0.45, at=K)
            elif what in ('L', 'L2'):
                L.x = 140; L.face = -1
                if what == 'L': L.play('court', fps=16, loop='loop'); mgo(L, D.move(L, x=110, dur=10, e='out'))
                else: L.pose('flamme_dans_la_paume_fixe'); D.fx('puff', 12, 'over', attach=L, off=(-8, 22), kind='fire_s', scale=0.6)
                gp(L, 7.5, sx=0.5, eye=0.4, label=f'C{bi} Luna se place')
                if what == 'L2': pick('puissance/feu/allumage_briquet', 0.6, at=L)
            elif what in ('A', 'A2'):
                chaos_tp(A, 160 if what == 'A' else 60, 0.0, face=-1)
                gp(A, 8.0, sx=0.5, eye=0.4, label=f'C{bi} Ashura se place')
            elif what in ('I', 'I2'):
                I.x = -170; I.face = 1
                if what == 'I': I.play('activation_levitation', fps=12, loop='once')
                else: I.pose('levitation_aura', air=True); I.y = 16
                aura_on(I, 'cyan', 12, 0.4)
                gp(I, 7.5, sx=0.5, eye=0.42, label=f'C{bi} Ink se place')
                pick('puissance/vent/aspiration', 0.4, at=I, align=False)
            elif what in ('SA', 'SA2'):
                SA.x = -110; SA.face = 1
                if what == 'SA': SA.play('decolle', fps=14, loop='once'); mgo(SA, D.move(SA, y=34, dur=10, e='out'))
                else: SA.play('vol_stationnaire', fps=14, loop='loop', air=True); SA.y = 40
                gp(SA, 8.0, sx=0.5, eye=0.42, label=f'C{bi} Sasaki se place')
                if what == 'SA': sfx('tech/propulseurs/turbine_demarrage_01', 0.4, at=SA, align=False)
            elif what in ('HN', 'HN2'):
                HN.x = 220; HN.face = -1
                HN.pose('cri_de_puissance' if what == 'HN' else 'crie_bras_tendu')
                D.fx('bolt', 10, 'over', attach=HN, off=(0, HN.sh.stand_h * 0.6), r=16, n=3, scheme='green')
                gp(HN, 7.0, sx=0.5, eye=0.4, label=f'C{bi} Hanane se place')
                pick('puissance/electricite/arc_electrique', 0.5, at=HN)
            elif what == 'DM':
                gp(DM, 6.0, sx=0.45, eye=0.4, label=f'C{bi} Darky tend la chaîne')
                sfx('tech/servos/servo_gros_90deg_a', 0.6, at=DM)
                handheld(10, 3.0)
            elif what == 'M':
                M.pose('regard_bas')
                gp(M, 9.0, sx=0.5, eye=0.4, label=f'C{bi} Metallix regarde autour')
                S.eyes(M, 1.0, 4)
                pick('tech/scan/balayage_radio', 0.4, at=M)
            elif what.startswith('S3'):
                # écran partagé en 3 : trois alliés en mouvement en même temps
                if what == 'S3a':
                    trio = [(I, 'activation_levitation'), (K, 'poings_entrechoques'), (L, 'allume_flamme_main')]
                elif what == 'S3b':
                    trio = [(SA, 'vol_stationnaire'), (A, 'charge_poings_serres'), (HN, 'cri_de_puissance')]
                elif what == 'S3c':
                    trio = [(K, 'poings_entrechoques'), (DM, 'machine'), (L, 'flammes_dans_les_mains_3_4')]
                else:
                    trio = [(I, 'levitation_aura'), (A, 'claquement_doigts_pret'), (SA, 'vol_stationnaire')]
                xs = [-250, 0, 250]
                specs = []
                for (a_, an_), x_ in zip(trio, xs):
                    if a_ is DM:
                        specs.append((DM.x + 10, DM.y + 32, 6.0)); continue
                    if has_anim(a_, an_): a_.play(an_, fps=12, loop='once', air=a_.y > 4)
                    else: a_.pose(an_, air=a_.y > 4)
                    cx_, cy_ = center(a_)
                    specs.append((cx_, cy_ + 4, 8.0))
                split3(specs, f'C{bi} 3 cases')
                pick('combat/whoosh/whoosh_moyen', 0.5, align=False)
        yield from sync(T(115.27), 'C fin')

    # ================================================================== D : « MAINTENANT ! », le roulement, le DROP (118,07)
    F_DROP = T(118.073)

    def segD():
        cur['seq'] = 'D1'
        light(0.16)
        STATE['hud'] = 1.0
        ground(M, E, K, A, L, HN, I, SA)
        standup(M, 0, face=-1, pose='garde')
        chain_refresh()
        standup(EA, -90, face=1, pose='hurle_tete_en_arriere')
        show(EA, M)
        gp(EA, 10.0, sx=0.5, eye=0.42, label='D1 MAINTENANT')
        sub('evan', 'MAINTENANT !', pos='cri', dur=36)
        aura_on(EA, 'gold_aura', 20, 0.9)
        D.fx('ring', 10, 'under', x=EA.x, y=16, r0=4, r1=50, flat=0.5, color=(110, 235, 255), width=3.0, alpha=0.8)
        pick('puissance/charge/montee_puissance', 0.6, align=False)
        cam.shake(20, 8)
        yield 20
        # ils s'élancent tous vers lui
        cur['seq'] = 'D2'
        show(*[a_ for a_ in ALL if a_ is not EA])
        EA.visible = False
        for a_, x_, y_ in ((E, -150, 0), (K, -230, 0), (L, 220, 0), (A, 280, 0), (HN, 300, 0), (I, -300, 10), (SA, -260, 40)):
            standup(a_, x_, y=y_, face=1 if x_ < 0 else -1)
        dt.cam_haute(cam, cx=0, z=2.6, hauteur=300, pieds=0.66)
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), sequence=cur['seq'], plan='D2 plongée : ils foncent', valeur='PE', z=2.6))
        for a_ in (K, L):
            a_.play('court_vite' if a_ is K else 'sprint', fps=18, loop='loop')
        E.play('sprint', fps=20, loop='loop')
        SA.play('vol_en_avant', fps=16, loop='loop', air=True)
        I.pose('levitation_aura', air=True)
        HN.play('court', fps=16, loop='loop')
        for a_ in (E, K, L, HN, SA, I):
            mgo(a_, D.move(a_, x=a_.x * 0.55, dur=18, e='in'))
            a_.trail_n = 3; a_.trail_alpha = 0.3
        chaos_tp(A, 150, 0.0, face=-1)
        D.fx('lines_r', 18, 'screen', x=0, y=20, n=70, inner=0.25, alpha=0.5, fadein=6)
        pick('combat/whoosh/dash_ultra_rapide', 0.7, align=False)
        yield from sync(T(116.529), 'D2')
        # le roulement : une coupe par coup de caisse claire, chacun en pleine course
        roll = [T(116.529), T(116.82), T(117.098), T(117.388), T(117.586), T(117.876)]
        who = [(K, 'D3 Erzo'), (L, 'D3 Luna'), (A, 'D3 Ashura'), (I, 'D3 Ink'), (SA, 'D3 Sasaki'), (HN, 'D3 Hanane')]
        for (fr_, (a_, lab)) in zip(roll, who):
            yield from sync(fr_, lab)
            cur['seq'] = 'D3'
            for b_ in ALL: b_.trail_n = 0
            if a_ is A: chaos_tp(A, 90, 0.0, face=-1); A.play('shadow_slider', fps=15, loop='once')
            if a_ is HN: HN.pose('crie_bras_tendu'); D.fx('bolt', 8, 'over', attach=HN, off=(0, 30), r=16, n=3, scheme='green')
            if a_ is L: L.play('dash_enflamme', fps=14, loop='once', air=True); L.y = 10
            if a_ is I: I.pose('pouvoir_deploye_de_face', air=True); D.fx('aura', 8, 'under', attach=I, scheme='cyan', h=60, w=30, power=0.6)
            gp(a_, 9.0 + (fr_ % 3), sx=0.5, eye=0.42, label=lab, roll=(-6 if fr_ % 2 else 6), push=1.12)
            D.fx('lines_d', 9, 'screen', ang=0 if a_.face > 0 else 180, n=30, alpha=0.55)
            pick('combat/whoosh/whoosh_rapide', 0.5, at=a_)
        # ---- le DROP : les huit frappent à la même image
        cur['seq'] = 'D4'
        yield from sync(F_DROP - 3, 'D4')
        ground(M)
        standup(M, 0, face=-1, pose='garde')
        show(*[a_ for a_ in ALL if a_ is not EA])
        EA.visible = False
        plan_ = [(K, 'grand_direct', -1, 0.0, 'white'), (L, 'coup_de_pied_croissant_enflamme', 1, 0.0, 'fire'),
                 (A, 'vrille_coup_de_pied_aerien', 1, 18.0, 'red'), (SA, 'tornade_de_queues', -1, 20.0, 'white'),
                 (E, 'homing_attack', -1, 14.0, 'gold')]
        for (a_, mv, sd, y_, sc) in plan_:
            stop_proj(a_)
            a_.y = y_; a_.face = -sd
            a_.x = place_contact(a_, M, mv, side=sd)
            a_.play(mv, fps=None, loop='once', air=y_ > 0)
        standup(I, -150, y=8, face=1, pose='main_tendue_psychokinese', air=True)
        standup(HN, 150, face=-1)
        HN.play('eclair_du_doigt', fps=8, loop='once')
        cut('D4 DROP', 0, cam.cyg(4.4) + 14, 4.4, hc=26)
        yield from sync(F_DROP, 'DROP')
        for (a_, mv, sd, y_, sc) in plan_:
            contact(a_, M, mv, 3, sc, note='DROP : les huit ensemble')
        for a_, sc in ((I, 'cyan'), (HN, 'green')):
            lr, lh = a_.sh.lead_point(a_.gk, a_.faces, a_.air)
            cx_, cy_ = center(M)
            if a_ is HN: D.fx('bolt', 10, 'over', x=a_.x + a_.face * lr, y=a_.y + lh, x2=cx_, y2=cy_, r=6, n=3, scheme='green')
            else: D.fx('streak', 6, 'over', x=a_.x + a_.face * lr, y=a_.y + lh, x2=cx_, y2=cy_, w=7, scheme='cyan', alpha=0.85)
            hitfx(cx_, cy_ - 4, 3, sc, 0 if a_.face > 0 else 180, M, blanc=False)
            log_hit(a_, M, 3, 'eclair' if a_ is HN else 'psychokinese', 'DROP : les huit ensemble')
        log_hit(DM, M, 2, 'chope', 'DROP : la pince tire sur la cheville')
        TL['impacts'][-1]['type'] = 'chope'
        tint(M, 'WRWRS')
        white(2)
        cam.shake(160, 16); cam.punch(0.3)
        D.fx('ring', 14, 'under', x=0, y=18, r0=10, r1=200, flat=0.5, width=4.0, alpha=0.8)
        D.fx('lines_r', 12, 'screen', x=0, y=20, n=80, inner=0.2, alpha=0.7)
        S.crash(0, 1.3, decal='crack')
        pick('combat/coups/coup_poing_tres_lourd', 1.0, coup=4)
        pick('combat/coups/coup_tres_lourd_kungfu', 0.9, coup=4)
        pick('combat/metal/metal_tres_lourd', 0.9, coup=4)
        pick('puissance/foudre/tonnerre_court', 0.7)
        pick('puissance/explosions/explosion_enorme', 0.8)
        freeze(9); yield 9
        # vue scanner saturée : ERREUR : TROP DE CIBLES
        cur['seq'] = 'D5'
        M.visible = False
        cut('D5 trop de cibles', 0, cam.cyg(3.6) + 16, 3.6, hc=30)
        tg = [E, K, L, A, SA, I, HN, DM]
        def hud_sat():
            n = 36
            for i in range(n):
                locks = []
                for j, a_ in enumerate(tg):
                    cx_, cy_ = center(a_)
                    locks.append(dict(x=cx_, y=cy_, t=i - 2 * j, who=a_.char if a_ is not DM else 'darky', label=None,
                                      side=1 if cx_ > cam.cx else -1, w=W * 0.075))
                hd = dict(v=2, amt=1.0, tint=0.45, contrast=1.1, locks=locks,
                          msg=dict(text='ERREUR : TROP DE CIBLES', mode='glitch' if i % 6 < 4 else 'plain', t=i, glitch=0.7, plate=True))
                if i in (10, 22, 30): D.glitch(2, 0.8)
                D.post['hud'] = hd
                yield 1
            D.post.pop('hud', None)
        D.go(hud_sat(), 'fx')
        pick('tech/bips/erreur_buzz_jeu', 0.8, align=False)
        pick('tech/alarmes/alarme_piezo', 0.45, align=False)
        pick('tech/glitch/interference_hf', 0.6, f=D.f + 12, align=False)
        yield 36
        # Hanane plonge dans son champ de vision et le SURCHARGE
        cur['seq'] = 'D6'
        M.visible = True
        standup(HN, M.x + 26, y=16, face=-1, pose='cri_de_puissance', air=True)
        gp(HN, 12.0, sx=0.5, eye=0.45, label='D6 Hanane surcharge', push=1.1)
        D.fx('bolt', 34, 'over', attach=HN, off=(0, 26), r=30, n=4, scheme='green')
        D.fx('aura', 34, 'under', attach=HN, scheme='green', h=HN.sh.stand_h * 1.5, w=HN.sh.stand_w, power=0.8, fadein=3)
        def hud_over():
            n = 40
            for i in range(n):
                hd = dict(v=2, amt=1.0, tint=0.6, contrast=1.2,
                          msg=dict(text='SURCHARGE…', mode='analyse', then='SCANNER : DÉTRUIT — COPIES PERDUES', t_switch=12,
                                   stable_at=24, t=i, plate=True))
                if i in (6, 14, 20, 28, 34): D.glitch(2, 1.0)
                D.post['hud'] = hd
                yield 1
            D.post.pop('hud', None)
        D.go(hud_over(), 'fx')
        log_hit(HN, M, 2, 'eclair', 'surcharge du scanner (éclairs dans son champ de vision)')
        pick('puissance/electricite/decharge_tesla', 0.8, coup=2)
        pick('puissance/electricite/court_circuit', 0.8, f=D.f + 14, align=False)
        pick('puissance/verre/ampoule_eclate', 0.7, f=D.f + 26)
        yield 40
        # les pouvoirs volés s'échappent de lui en traînées de couleur
        cur['seq'] = 'D7'
        M.pose('face_puissance')
        for a_, x_ in ((I, -200), (L, 170), (A, 230), (E, -110), (K, -60), (SA, -260)):
            standup(a_, x_, face=1 if x_ < 0 else -1)
        HN.y = 0; HN.x = 120; HN.pose('fiere_yeux_fermes_bras_ecartes')
        show(*[a_ for a_ in ALL if a_ is not EA])
        cut('D7 traînées', 0, cam.cyg(3.8) + 30, 3.8, hc=14, roll=-2)
        cam.to(40, 'out', zmul=1.06)
        cx_, cy_ = center(M)
        cols = [((255, 240, 90), (255, 255, 220), I), ((40, 140, 255), (120, 230, 255), L), ((40, 20, 200), (60, 60, 255), A),
                ((255, 150, 40), (255, 225, 170), E)]
        for k_, (c1, c2, owner) in enumerate(cols):
            ox, oy = center(owner)
            D.fx('s20_ribbon', 30, 'over', delay=2 * k_, x0=cx_, y0=cy_, x1=ox, y1=oy, arc=40 + 20 * k_, tail=0.5, wob=4, col=c1, col2=c2, w=5)
        D.fx('sparks', 30, 'over', x=cx_, y=cy_, n=40, speed=1.6, scheme='white', ang=90, spread=180)
        D.fx('flash', 6, 'screen', color=(255, 255, 255), alpha=0.3)
        S.core_blip(M, 12)
        pick('puissance/teleportation/magie_resonance', 0.7, align=False)
        pick('puissance/charge/descente_puissance', 0.7, align=False)
        yield 20

    # ================================================================== E : après le DROP, plus de copies (118 -> 129)
    def segE():
        cur['seq'] = 'E1'
        light(0.22)
        ground(M, E, K, A, L, HN, I, SA)
        standup(M, 0, face=-1, pose='crie_poings_bas')
        chain_refresh()
        for a_, x_ in ((E, -70), (K, -130), (A, 120), (L, 160), (HN, 230), (I, -200), (SA, -260)):
            standup(a_, x_, face=1 if x_ < 0 else -1)
        show(*[a_ for a_ in ALL if a_ is not EA])
        gp(M, 10.0, sx=0.5, eye=0.4, label='E1 Metallix enragé')
        sub('metallix', 'Vous êtes des PNJ ! Des PNJ !', dur=44)
        S.eyes(M, 1.0, 3, streak=0.6)
        pick('tech/glitch/larsen_aigu', 0.35, at=M, align=False)
        cur['seq'] = 'E2'
        yield from hv_hero(K, 'grand_direct_b', T(122.334), 'E2 Erzo 122,33')
        cur['seq'] = 'E3'
        standup(K, M.x - 60, face=1, pose='menace_poing_camera')
        gp(K, 11.0, sx=0.5, eye=0.4, label='E3 Erzo')
        sub('erzo', "Sans tes copies, t'es qu'un grille-pain.", dur=48)
        yield 22
        yield from brawl(T(129.0) - 4, [A, L, HN, I, SA, K], 'E4',
                         heavies=[(T(125.434), hv_evan(T(125.434), 'E4 125,43'))])

    # ================================================================== F : « Chaos… et feu ! » (129 -> 142,85)
    def segF():
        cur['seq'] = 'F1'
        light(0.3)
        ground(M, E, K, A, L, HN, I, SA)
        standup(M, -10, face=1, pose='garde')
        chain_refresh()
        standup(A, 80, face=-1, pose='claquement_doigts_pret')
        standup(L, 130, face=-1, pose='flamme_dans_la_paume_fixe')
        show(A, L, M, DM)
        gp(A, 12.0, sx=0.55, eye=0.38, label='F1 Chaos')
        sub('ashura', 'Chaos…', dur=24)
        S.spear(A, dur=44, form=14, ang=180, length=40, w=3.6)
        pick('puissance/charge/aura', 0.5, align=False)
        yield 22
        cur['seq'] = 'F2'
        gp(L, 12.0, sx=0.45, eye=0.38, label='F2 et feu')
        L.pose('flammes_dans_les_mains_3_4')
        sub('luna', '…et feu !', dur=26)
        D.fx('aura', 22, 'under', attach=L, scheme='fire_aura', h=L.sh.stand_h * 1.3, w=L.sh.stand_w, power=0.7, fadein=3)
        pick('puissance/feu/allumage_chalumeau', 0.6, at=L)
        yield from sync(T(130.47) - 8, 'F2')
        # la frappe de reprise (130,47) : la lance du chaos et la boule de feu s'enroulent l'une autour de l'autre
        cur['seq'] = 'F3'
        A.play('chaos_magic_sol', fps=18, loop='once')
        L.play('lance_boule_de_feu_elan', fps=18, loop='once')
        cut('F3 attaque combinée', (L.x + M.x) / 2, cam.cyg(5.2) + 14, 5.2, hc=18, roll=3)
        cx_, cy_ = center(M)
        for k_, (c1, c2) in enumerate((((40, 20, 210), (120, 120, 255)), ((40, 150, 255), (170, 235, 255)))):
            src = A if k_ == 0 else L
            sx_, sy_ = center(src)
            D.fx('s20_ribbon', 10, 'over', x0=sx_ - 10, y0=sy_, x1=cx_, y1=cy_, arc=18 if k_ == 0 else -18, tail=0.8, wob=6, col=c1, col2=c2, w=7)
        pick('puissance/feu/tornade_feu', 0.7, align=False)
        yield from sync(T(130.47), 'F3 impact')
        hitfx(cx_, cy_, 4, 'fire', 180, M)
        D.fx('hit', 9, 'under', x=cx_, y=cy_, r=22, scheme='red', ang=180, n=11, streaks=10)
        log_hit(A, M, 3, 'chaos', 'lance du chaos (combinée avec le feu de Luna)')
        log_hit(L, M, 3, 'feu', 'boule de feu (combinée avec la lance du chaos)')
        pick('puissance/explosions/explosion_enorme', 0.9, at=M, coup=4)
        hit_snd(4, True, at=M)
        react_stay(M, A, 4)
        set_look(M, 'pose', 'recule_en_fente')
        D.fx('puff', 30, 'over', x=cx_, y=cy_, kind='fire_xl', scale=0.6)
        freeze(9); yield 9
        cur['seq'] = 'F4'
        standup(L, L.x, face=-1, pose='bras_croises_face_mi_clos')
        gp(L, 12.0, sx=0.5, eye=0.4, label='F4 notre attaque')
        sub('luna', "C'est NOTRE attaque.", dur=44)
        yield 26
        cur['seq'] = 'F5'
        light(0.36)
        # tout le monde revient dans la mêlée (F1-F4 ne montraient qu'Ashura et Luna) : Evan doré au centre
        for a_, x_ in ((E, M.x - 46), (K, M.x - 104), (HN, 230), (I, -200), (SA, -250)):
            standup(a_, x_, face=1 if x_ < M.x else -1)
        show(*[a_ for a_ in ALL if a_ is not EA])
        yield from brawl(T(142.854), [K, A, L, HN, I, SA], 'F5',
                         heavies=[(T(133.178), hv_hero(K, 'grand_direct', T(133.178), 'F5 Erzo 133,18')),
                                  (T(136.278), hv_evan(T(136.278), 'F5 136,28')),
                                  (T(137.822), hv_bolt(T(137.822), 'F5 éclair 137,82')),
                                  (T(139.378), hv_hero(A, 'coup_de_pied_retourne', T(139.378), 'F5 Ashura 139,38')),
                                  (T(141.306), hv_evan(T(141.306), 'F5 141,31'))])

    # ================================================================== G : le passage calme (142,85 -> 155,06) — Evan & Erzo
    def segG():
        cur['seq'] = 'G1'
        light(0.45)
        ground(M, E, K, A, L, HN, I, SA)
        STATE['hud'] = 1.0
        standup(M, 40, face=-1, pose='accroupi_de_face_main_levee')
        chain_refresh()
        standup(E, -50, face=1, pose='neutre_profil'); standup(K, -90, face=1, pose='neutre_garde_profil')
        for a_, x_ in ((A, 150), (L, 200), (HN, 260), (I, -200), (SA, -250)):
            standup(a_, x_, face=1 if x_ < 0 else -1)
        A.pose('blesse_debout'); L.pose('bras_croises_tete_baissee'); HN.pose('genoux_flechis'); I.pose('genou_a_terre')
        SA.pose('epuise_plie_en_deux')
        show(*[a_ for a_ in ALL if a_ is not EA])
        cut('G1 souffle', 20, cam.cyg(3.6) + 20, 3.6, hc=40)
        cam.to(46, 'io', zmul=1.08, cx=0)
        D.fx('puff', 46, 'over', x=M.x, y=20, kind='smoke_l', scale=0.6, vy=0.3)
        D.fx('sparks', 20, 'over', attach=M, off='core', n=8, speed=0.6, scheme='red', ang=90, spread=90)
        pick('puissance/electricite/gresillement', 0.4, at=M, align=False)
        yield from sync(T(144.405) - 4, 'G1')
        # coup sourd (144,4) : il frappe le toit, se relève, ses yeux se rallument
        cur['seq'] = 'G2'
        gp(M, 9.0, sx=0.5, eye=0.4, label='G2 il se relève', push=1.04)
        M.pose('crie_poings_bas')
        yield 4
        S.crash(M.x, 0.9, decal='crack')
        S.eyes(M, 1.0, 6, streak=0.8)
        S.core_pulse(M, 2, period=26, peak=1.0, base=0.4)
        pick('combat/sol/sol_craque', 0.8, at=M, coup=3)
        pick('puissance/grondements/grondement_sol', 0.6, align=False)
        cam.shake(40, 10)
        yield 40
        # Evan et Erzo, côte à côte
        cur['seq'] = 'G3'
        show(E, K, M, DM)
        cut('G3 côte à côte', (E.x + K.x) / 2 + 6, cam.cyg(7.6) + 10, 7.6, hc=20)
        cam.to(56, 'io', zmul=1.06)
        E.pose('neutre_profil'); K.pose('serieux_3_4')
        yield 24
        cur['seq'] = 'G4'
        gp(E, 13.0, sx=0.45, eye=0.38, label='G4 Evan')
        E.pose('sur_de_lui_yeux_mi_clos')
        sub('evan', 'Erzo… on le finit ?', dur=54)
        yield 54
        cur['seq'] = 'G5'
        gp(K, 13.0, sx=0.55, eye=0.38, label='G5 Erzo')
        K.play('poings_entrechoques', fps=10, loop='once')
        sub('erzo', 'On le finit.', dur=46)
        def clack():
            yield int(2 * FPS / 10)
            pick('combat/coups/coup_poing_moyen', 0.6, at=K)
            D.fx('sparks', 8, 'over', attach=K, off=(10, 22), n=8, speed=0.6, scheme='white', ang=90, spread=120)
        now(clack(), 'fx')
        yield 46
        # il charge son canon ; tout le monde se relève (on ne reste jamais deux secondes sans rien)
        cur['seq'] = 'G6'
        show(*[a_ for a_ in ALL if a_ is not EA])
        M.pose('vise_au_canon'); M.face = -1
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        cut('G6 canon', M.x - 30, cam.cyg(6.2) + 18, 6.2, hc=16, roll=3)
        cam.to(44, 'in', zmul=1.15)
        D.fx('orb', 44, 'over', x=M.x + M.face * lrM, y=M.y + lhM, r=10, scheme='red', fadein=30)
        D.fx('lines_r', 44, 'screen', x=M.x + M.face * lrM, y=M.y + lhM, n=40, inner=0.3, alpha=0.35, fadein=20)
        sfx('puissance/charge/charge_longue_01', 0.6, dur=1.6, fo=0.3, align=False)
        yield 22
        cur['seq'] = 'G7'
        for a_, pz in ((A, 'garde_basse_apres_releve'), (L, 'en_garde'), (HN, 'neutre_poings_sur_hanches'), (I, 'pret_au_combat'),
                       (SA, 'garde_combat')):
            a_.pose(pz)
        pm([A, L, HN], z=5.0, label='G7 ils se relèvent', hc=20)
        A.play('se_releve', fps=12, loop='once')
        pick('combat/pas/reception_lourde', 0.4, at=A)
        yield 22
        # le tir part : Evan et Erzo l'esquivent chacun à sa façon
        cur['seq'] = 'G8'
        show(*[a_ for a_ in ALL if a_ is not EA])
        cut('G8 tir', (E.x + M.x) / 2, cam.cyg(5.0) + 14, 5.0, hc=24)
        M.play('tir_canon_bras', fps=10, loop='once')
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        D.fx('beam', 10, 'over', x=M.x + M.face * lrM, y=M.y + lhM, ang=180, ln=260, w=5, scheme='red', grow=3)
        pick('tech/lasers/decharge_electrique_hp', 0.7, at=M)
        yield 3
        blink(E, E.x - 10, y=0, face=1)
        E.play('salto_arriere', fps=16, loop='once', air=True); mgo(E, D.move(E, y=26, dx=-10, dur=8, e='out'))
        K.play('roulade_avant', fps=16, loop='once'); mgo(K, D.move(K, dx=40, dur=10, e='out'))
        blast(-160, 2, 'fire', 1.2)
        yield 12
        land(E, 6)
        # ils répondent à deux : Evan puis Erzo ; Metallix pare le troisième
        cur['seq'] = 'G9'
        yield from ev_burst(M, n=2, heavy=False, label='G9e', until=T(155.06) - 50)
        yield from hero_hit(K, M, 2, 'G9 Erzo', until=T(155.06) - 36)
        if D.f < T(155.06) - 34:
            stop_proj(M); ground(M)
            side = 1 if E.x >= M.x else -1
            fight_cut(E, M, 'G9 paré', k=1)
            yield from strike(E, 'coup_de_pied_haut', M, power=1, scheme='gold', side=side, blocked='garde')
            M.pose('rire_griffes')
            yield 6
        # plongée : ils l'encerclent, le cadran au sol
        cur['seq'] = 'G10'
        ground(M, E, K, A, L, HN, I, SA)
        for a_, x_ in ((E, -60), (K, -110), (A, 110), (L, 160), (HN, 220), (I, -190), (SA, -250)):
            standup(a_, x_, face=1 if x_ < M.x else -1)
        for a_, pz in ((A, 'garde_prete'), (L, 'en_garde'), (HN, 'pointe_du_doigt'), (I, 'pret_au_combat'), (SA, 'garde_combat'),
                       (K, 'garde_profil_b'), (E, 'pointe_du_doigt_dynamique')):
            a_.pose(pz)
        M.pose('garde')
        show(*[a_ for a_ in ALL if a_ is not EA])
        dt.cam_haute(cam, cx=0, z=2.5, hauteur=300, pieds=0.62)
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), sequence=cur['seq'], plan='G10 plongée : encerclé', valeur='PE', z=2.5))
        cam.to(60, 'io', zmul=1.12)
        pick('puissance/grondements/grondement_fond', 0.5, align=False)
        yield from sync(T(155.06), 'G fin')

    # ================================================================== H : la montée (155,06 -> 167,59) — LANCE-ERZO
    def segH():
        cur['seq'] = 'H1'
        light(0.5)
        ground(M, E, K, A, L, HN, I, SA)
        standup(M, 20, face=-1, pose='garde')
        chain_refresh()
        # coups isolés sur les attaques de la montée : un perso par coup
        hits = [(T(156.758), lambda f_: hv_hero(A, 'coup_tranchant', f_, 'H1 Ashura 156,76', power=2)),
                (T(158.314), lambda f_: hv_evan(f_, 'H1 158,31', power=2)),
                (T(159.858), lambda f_: hv_hero(L, 'coup_de_pied_croissant_enflamme', f_, 'H1 Luna 159,86', power=2)),
                (T(160.636), lambda f_: hv_push(f_, 'H1 Ink 160,64', power=2)),
                (T(161.414), lambda f_: hv_evan(f_, 'H1 161,41', power=3)),
                (T(162.969), lambda f_: hv_bolt(f_, 'H1 éclair 162,97', power=2))]
        prev = None
        for (fh, fn) in hits:
            # entre deux coups : une rafale courte d'Evan s'il y a la place
            if D.f < fh - 34:
                yield from ev_burst(M, n=2, heavy=False, label='H1e', until=fh - 14)
            yield from fn(fh)
        # la pince de Darky ATTRAPE ERZO
        cur['seq'] = 'H2'
        stop_proj(K); ground(K)
        standup(K, DM.x + 120, face=-1, pose='neutre_garde_profil')
        show(DM, K, M, E)
        x0, y0 = tipw()
        DM.pose('pince_partie')
        ARM = persist(D.fx('s20_arm', 99999, 'under', attach=K, off=(0.0, 24.0), x0=x0, y0=y0, bend=26, label='LANCE-ERZO', open=False))
        cut('H2 la pince attrape Erzo', (DM.x + K.x) / 2, cam.cyg(5.4) + 22, 5.4, hc=20, roll=-3)
        K.pose('peur_tombe_a_la_renverse')
        sfx('tech/servos/servo_gros_90deg_a', 0.7, at=DM)
        pick('combat/metal/metal_clank', 0.7, at=K)
        mgo(K, D.move(K, x=DM.x + 90, y=40, dur=10, e='out'))
        yield 10
        cur['seq'] = 'H3'
        gp(DM, 8.0, sx=0.42, eye=0.34, label='H3 LANCE-ERZO')
        sub('darky', 'LANCE-ERZO !!!', pos='cri', dur=40)
        handheld(30, 5.0)
        yield 30
        cur['seq'] = 'H4'
        K.pose('peur_tombe_a_la_renverse', air=True)
        gp(K, 12.0, sx=0.5, eye=0.42, label='H4 mon nom', roll=-5)
        sub('erzo', 'POURQUOI Y A MON NOM DESSUS ?!', pos='cri', dur=46)
        yield 22
        # le bras fait un grand tour : Erzo est LANCÉ (il ne vole pas : c'est la pince qui le jette)
        cur['seq'] = 'H5'
        cut('H5 le bras tourne', DM.x + 70, cam.cyg(3.8) + 40, 3.8, hc=30)
        SPIN = dict(a=110.0, w=-8.0, on=True, last=110.0)
        def swing():
            cx0, cy0 = x0, y0
            while SPIN['on']:
                SPIN['a'] += SPIN['w']; SPIN['w'] = max(-30.0, SPIN['w'] * 1.035)
                a_ = math.radians(SPIN['a'])
                K.x = cx0 + math.cos(a_) * 78; K.y = max(8.0, cy0 + 16 + math.sin(a_) * 46)
                if SPIN['last'] - SPIN['a'] >= 180:
                    SPIN['last'] = SPIN['a']
                    pick('combat/whoosh/whoosh_lourd', 0.55, at=K, align=False)
                yield 1
        mgo(K, swing())
        pick('combat/whoosh/whoosh_lourd', 0.8, at=K)
        sfx('tech/servos/servo_gros2_180deg_a', 0.7, at=DM)
        yield 14
        # pendant qu'il tourne : Evan occupe Metallix (166,07)
        yield from hv_evan(T(166.067), 'H5 Evan 166,07', power=2)
        cur['seq'] = 'H5b'
        cut('H5b de plus en plus vite', DM.x + 70, cam.cyg(4.4) + 36, 4.4, hc=26, roll=-4)
        cam.to(24, 'in', zmul=1.12)
        D.fx('lines_r', 24, 'screen', x=x0, y=y0, n=40, inner=0.35, alpha=0.35, fadein=6)
        yield from sync(T(167.593) - 12, 'H5')
        SPIN['on'] = False
        ARM['dur'] = max(0, D.f - ARM['t0'])
        DM.pose('machine')
        # vol plané forcé, poing en avant, droit sur le torse
        cur['seq'] = 'H6'
        stop_proj(K)
        side = -1
        K.y = 14; K.face = 1
        K.play('plongeon_poing_en_avant', fps=12, loop='once', air=True)
        xt = place_contact(K, M, 'plongeon_poing_en_avant', side=side)
        K.x = xt - 120
        K.trail_n = 4; K.trail_alpha = 0.4
        cut('H6 projectile Erzo', M.x - 34, cam.cyg(5.6) + 18, 5.6, hc=18, roll=4)
        cam.to(12, 'in', zmul=1.2)
        D.fx('lines_d', 12, 'screen', ang=0, n=40, alpha=0.6)
        mgo(K, D.move(K, x=xt, dur=12, e='in'))
        pick('puissance/vent/souffle_puissant', 0.8, at=K)
        yield from sync(T(167.593), 'GROS COUP')
        # ---- 167,59 : LE GROS COUP — l'armure éclate, le noyau et ses chiffres apparaissent
        cur['seq'] = 'H7'
        K.trail_n = 0
        kill_moves(K); K.x = place_contact(K, M, 'plongeon_poing_en_avant', side=side)
        contact(K, M, 'plongeon_poing_en_avant', 4, 'white', note="GROS COUP : l'armure du torse éclate")
        hit_snd(4, True, at=M)
        pick('puissance/metal/metal_fracas', 1.0, at=M, coup=4)
        pick('puissance/explosions/explosion_enorme', 0.8, at=M)
        white(2)
        tint(M, 'WRWRS')
        cx_, cy_ = M.sh.core_point(M.gk, M.faces, M.air)
        cx_ = M.x + M.face * cx_; cy_ = M.y + cy_
        D.fx('debris', 34, 'over', x=cx_, y=cy_, n=26, speed=2.2, ang=0, spread=160, pal='metal', size=0.8, g=0.09)
        D.fx('ring', 14, 'under', x=cx_, y=cy_, r0=6, r1=140, flat=0.8, width=4.0, alpha=0.85)
        CORE[0] = persist(D.fx('s20_core', 99999, 'over', attach=M, off='core', r=3.2, sec=compte(D.f), frozen=False, crack=0.0))
        if MAURA[0] is not None: MAURA[0]['p']['power'] = 0.16
        cam.shake(180, 18); cam.punch(0.3)
        freeze(9); yield 9
        cur['seq'] = 'H8'
        K.play('salto_en_boule', fps=16, loop='once', air=True)
        mgo(K, D.move(K, dx=-40, y=0, dur=12, e='out'))
        M.pose('endommage_etincelles')
        gp(M, 13.0, sx=0.5, eye=0.5, label='H8 le noyau', push=1.1)
        D.fx('sparks', 30, 'over', attach=M, off='core', n=18, speed=0.8, scheme='red', ang=90, spread=160)
        pick('puissance/electricite/court_circuit', 0.7, at=M)
        S.core(M, 1.0, 6, r=4.5)
        yield 26

    # ================================================================== outils de la fin : ciel, porté, épinglé, escalier
    def skycut(label, acts, z, look='up', dx=0.0, dy=0.0, roll=0.0, val='PM'):
        """plan dans le ciel : centré sur les persos ; look='up' (contre-plongée, le toit sort du cadre en bas) ou 'down'"""
        cs = [center(a) for a in acts]
        cx = sum(c[0] for c in cs) / len(cs) + dx; cy = sum(c[1] for c in cs) / len(cs) + dy
        hc = cy - 0.22 * H / z if look == 'up' else cy + 0.30 * H / z
        cut(label, cx, cy, z, hc=max(2.0, hc), roll=roll, val=val)

    CARRY = dict(on=False, dx=1.0, dy=-31.0)

    def hide_e():
        """Evan hors champ pour de vrai (son aura, attachée, le suit)"""
        kill_moves(E); stop_proj(E)
        E.visible = False; E.x = 5000.0; E.y = 0.0; E.trail_n = 0

    TRK = [0]

    def track(a_, n, k=0.45, look='up'):
        """la caméra suit a_ pendant n images (plan dans le ciel) ; s'arrête à la coupe suivante"""
        TRK[0] += 1; tok = TRK[0]; ns = [None]
        def g():
            for _ in range(n):
                if ns[0] is None: ns[0] = D.shot
                if TRK[0] != tok or D.shot != ns[0]: return
                cx_, cy_ = center(a_)
                cam.cx += (cx_ - cam.cx) * k; cam.cy += (cy_ - cam.cy) * k
                cam.hc = max(2.0, cam.cy - 0.22 * H / cam.z) if look == 'up' else cam.cy + 0.30 * H / cam.z
                yield 1
        D.go(g(), 'fx')

    def carry_on(dx=None, dy=None):
        """Sasaki porte Evan : Evan, suspendu à ses mains, suit Sasaki à chaque image (Evan ne vole jamais)"""
        if dx is not None: CARRY['dx'] = dx
        if dy is not None: CARRY['dy'] = dy
        kill_moves(E); stop_proj(E)
        E.pose('suspendu', air=True); E.face = SA.face
        SA.play('vol_mains_vers_le_bas', fps=12, loop='loop', air=True); SA.frames = SA.frames[:4]
        if CARRY['on']: return
        CARRY['on'] = True
        def g():
            while CARRY['on']:
                E.x = SA.x + SA.face * CARRY['dx']; E.y = SA.y + CARRY['dy']; E.face = SA.face
                yield 1
        D.go(g(), 'fx')

    def react_pinned(V, Att, power):
        """Metallix ÉPINGLÉ (lances, anneau, chaîne, psychokinésie) : il encaisse sur place"""
        tint(V, 'RWRS' if power >= 3 else 'RW')
        V.jit = 0.8 + 0.5 * power
        S.core_blip(V, dur=4)

    def place_px(Att, Vic, side, lo=3, far=90.0):
        """x où l'image COURANTE d'Att touche Vic au pixel"""
        Att.face = -side; x0 = Att.x; best = None
        for k_ in range(int(far * 4)):
            Att.x = Vic.x + side * (far - k_ * 0.25)
            if S.contact_px(Att, Att.gk, Att.faces, Att.air, Vic) >= lo: best = Att.x; break
        Att.x = x0
        return best if best is not None else Vic.x + side * 12.0

    CHAOS_SC = ((20, 0, 40), (40, 40, 220), (10, 0, 150))

    def chaos_puff(a_, out=True, orb=True):
        if orb: D.fx('orb', 5, 'over', x=a_.x, y=a_.y + 16, r=9, scheme=CHAOS_SC, alpha=0.6)
        D.fx('ring', 7, 'under', x=a_.x, y=a_.y + 16, r0=4 if out else 30, r1=30 if out else 4, flat=0.6, color=(40, 30, 230),
             width=2.0, alpha=0.8)

    STAIR = [(-55, 42), (95, 62), (-75, 84), (115, 104), (-90, 126), (130, 146), (-100, 168), (140, 188), (-105, 210), (145, 232)]
    SLAB_FX = []

    def stair_on():
        """les débris du toit montent et se figent en escalier (psychokinésie d'Ink)"""
        rnd = np.random.default_rng(20)
        for i, sl in enumerate(SLABS):
            sx_, sy_ = STAIR[i]
            sx_ += M.x - 20
            sl.x = sx_ + rnd.uniform(-30, 30); sl.y = 2.0
            SLAB_FX.append(persist(D.fx('s20_slab', 99999, 'over', attach=sl, w=32, h=10, rot=float(rnd.uniform(-8, 8)), aura=0.8,
                                        bob=1.0, fadein=3)))
            mgo(sl, D.move(sl, x=sx_, y=float(sy_), dur=14 + 2 * i, e='out'))
            D.fx('debris', 18, 'over', x=sl.x, y=3, n=6, speed=1.3, ang=90, spread=60, pal='rock', size=0.6, g=0.05)

    def stair_off():
        for e in SLAB_FX: e['dur'] = max(0, D.f - e['t0'])
        SLAB_FX.clear()

    FIRE_RING = dict(on=False)

    def fire_ring_on(r=58.0):
        """l'ANNEAU DE FEU de Luna autour de Metallix : des flammes renaissent sans arrêt sur un cercle (devant et derrière)"""
        if FIRE_RING['on']: return
        FIRE_RING['on'] = True
        rnd = np.random.default_rng(7)
        def g():
            k_ = 0
            while FIRE_RING['on']:
                if k_ % 3 == 0:
                    D.fx('ring', 7, 'under', x=M.x, y=1.0, r0=r, r1=r, flat=0.32, color=(40, 120, 255), width=2.6, alpha=0.85, soft=1.5)
                if k_ % 2 == 0:
                    for _ in range(4):
                        th = rnd.uniform(0, 2 * math.pi)
                        D.fx('puff', 12, 'over' if math.sin(th) < 0 else 'under', x=M.x + r * math.cos(th), y=1.0 + 8 * math.sin(th) * 0.32,
                             kind='fire_s', scale=0.9, vy=0.25, alpha=0.95, flip=bool(rnd.random() < 0.5))
                k_ += 1
                yield 1
        D.go(g(), 'fx')

    SPEARS = []

    def spear_pin(hand_x, hand_y, tx, ty, label, n=5):
        """une LANCE d'Ashura part de sa main et se plante dans le bras de Metallix (elle y reste)"""
        shoot('spear', hand_x, hand_y, tx, ty, n)
        pick('puissance/charge/aura', 0.4, at=A, align=False)
        pick('combat/whoosh/whoosh_rapide', 0.6, at=A)
        yield n
        ang = math.degrees(math.atan2(ty - hand_y, tx - hand_x))
        dxu, dyu = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        L_ = 27.0
        cx_, cy_ = tx - dxu * (L_ / 2 - 5), ty - dyu * (L_ / 2 - 5)
        SPEARS.append(persist(D.fx('spear', 99999, 'over', attach=M, off=((cx_ - M.x) * M.face, cy_ - M.y), ang=ang, len=L_, w=1.5,
                                   form=1, fadeout=6)))
        hitfx(tx, ty, 2, 'red', ang, M, blanc=False)
        log_hit(A, M, 2, 'lance', f"ashura : lance du chaos plantée dans le bras ({label})")
        pick('combat/metal/metal_impact', 0.8, at=M, coup=3)
        react_pinned(M, A, 2)
        freeze(3); yield 3

    # ================================================================== I : grosses frappes (167,6 -> 180) — le temps s'arrête
    def segI():
        cur['seq'] = 'I1'
        light(0.6)
        ground(M, E, K, A, L, HN, I, SA)
        standup(M, 20, face=-1, pose='endommage_etincelles')
        chain_refresh()
        for a_, x_ in ((K, -60), (A, 130), (L, 180), (HN, 240), (I, -170), (SA, 95)):
            standup(a_, x_, face=1 if x_ < M.x else -1, pose=GUARD.get(a_.char))
        show(*[a_ for a_ in ALL if a_ is not EA])
        yield from hv_evan(T(169.141), 'I1 169,14', power=3)
        yield from ev_burst(M, n=3, heavy=False, label='I2e', until=T(170.695) - 18)
        SA.visible = True; ground(SA)
        if abs(SA.x - M.x) > 90: SA.x = M.x + 70; SA.face = -1
        yield from hv_hero(SA, 'coup_de_queue_tournoyant', T(170.695), 'I2 Sasaki 170,70', power=3)
        # il touche Sasaki ; Evan se met devant lui (il protège au lieu de frapper)
        cur['seq'] = 'I3'
        ground(SA, M)
        yield from m_strike(SA, 'coup_de_pied_frontal', 2, 'I3 il touche Sasaki')
        sd = 1 if SA.x >= M.x else -1
        kill_moves(SA)
        SA.play('tombe_sur_les_fesses_panique', fps=12, loop='once')
        mgo(SA, D.move(SA, x=M.x + sd * 78, dur=6, e='out'))
        yield 7
        cur['seq'] = 'I4'
        ground(E)
        blink(E, M.x + sd * 46, y=0, face=-sd)
        E.pose('tend_la_main')
        M.face = sd; M.pose('vise_au_canon')
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        cxn, cyn = M.x + M.face * lrM, M.y + lhM
        gp(M, 10.0, sx=0.5 - 0.1 * sd, eye=0.42, label='I4 il vise à bout portant', push=1.08)
        ORB = persist(D.fx('orb', 99999, 'over', x=cxn, y=cyn, r=6, scheme='red', fadein=16, pulse=0.3))
        S.eyes(M, 1.0, 10, streak=0.6)
        sfx('puissance/charge/charge_longue_01', 0.6, dur=1.0, fo=0.3, align=False)
        yield 12
        cur['seq'] = 'I5'
        pm([M, E, SA], z=6.4, label='I5 à bout portant : Evan devant Sasaki', dx=sd * 6, hc=18, roll=-2 * sd)
        cam.to(12, 'in', zmul=1.08)
        M.play('tir_canon_bras', fps=10, loop='once')
        yield from sync(T(172.242) - 2, 'I5')
        ORB['dur'] = max(0, D.f - ORB['t0'])
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        cxn, cyn = M.x + M.face * lrM, M.y + lhM
        dist = max(4.0, abs(E.x - cxn) - 9)
        BEAM = persist(D.fx('beam', 99999, 'over', x=cxn, y=cyn, ang=0 if sd > 0 else 180, ln=dist, w=4.5, scheme='red', grow=2))
        pick('tech/lasers/decharge_electrique_hp', 0.7, at=M)
        yield 2
        # ---- 172,24 : ASHURA ARRÊTE LE TEMPS (une seconde : tout se fige, désaturé ; lui seul bouge)
        cur['seq'] = 'I7'
        x_e = E.x
        STATE['sec_hold'] = compte(D.f)
        D.freeze = 31; D.freeze_owner = None
        g_ = dict(GRADE_POST); g_['sat'] = 0.14
        D.post['grade'] = g_
        AU_ = [(e_, e_['p'].get('power', 1.0)) for e_ in (EAURA[0], MAURA[0]) if e_ is not None]
        for e_, _ in AU_: e_['p']['power'] = 0.08
        standup(A, M.x - sd * 120, face=sd, pose='bras_leves')
        cut("I7 le temps s'arrête", M.x - sd * 20, cam.cyg(5.0) + 18, 5.0, hc=24)
        D.fx('ring', 14, 'over', x=A.x, y=22, r0=6, r1=430, flat=0.55, color=(70, 40, 210), width=5.0, alpha=0.85)
        D.fx('flash', 3, 'screen', color=(255, 235, 235), alpha=0.35)
        pick('puissance/teleportation/magie_resonance', 0.9, at=A)
        pick('ambiance/interieur/horloge_tic_tac', 0.5, dur=1.0, fo=0.2, align=False)
        yield 9
        cur['seq'] = 'I8'
        chaos_puff(A, orb=False)
        A.x = SA.x + sd * 20; A.face = -sd
        chaos_puff(A, out=False, orb=False)
        pick('puissance/teleportation/apparition_claque', 0.6, at=A)
        pm([A, E, SA], z=8.4, label='I8 Ashura les attrape', hc=20)
        for k_ in range(4):
            A.pose('chaos_control_reapparition_sol', k=k_); yield 2
        A.pose('explique_main_tendue')
        yield 3
        for a_ in (A, E, SA): chaos_puff(a_, orb=False)
        pick('puissance/teleportation/disparition_pop', 0.7, at=A)
        yield 2
        for a_ in (A, E, SA): a_.visible = False
        yield 2
        cur['seq'] = 'I9'
        nx = M.x + sd * 190
        standup(SA, nx + sd * 16, face=-sd); SA.pose('tombe_sur_les_fesses_panique', k=4)
        standup(E, nx - sd * 8, face=-sd, pose='accroupi')
        standup(A, nx - sd * 36, face=-sd)
        cut("I9 à l'écart", (M.x + nx) / 2 + sd * 10, cam.cyg(4.6) + 16, 4.6, hc=22)
        for a_ in (A, E, SA): chaos_puff(a_, out=False, orb=False)
        pick('puissance/teleportation/apparition_claque', 0.7, at=A)
        for k_ in range(4):
            A.pose('chaos_control_reapparition_sol', k=k_); yield 2
        A.pose('garde_prete')
        yield from sync(T(172.242) + 29, 'I9')
        # le temps repart : le tir traverse l'endroit vide et explose sur le toit
        cur['seq'] = 'I10'
        D.freeze = 0
        D.post['grade'] = dict(GRADE_POST)
        STATE['sec_hold'] = None
        for e_, pw_ in AU_: e_['p']['power'] = pw_
        BEAM['dur'] = max(0, D.f - BEAM['t0'])
        D.fx('beam', 9, 'over', x=cxn, y=cyn, ang=0 if sd > 0 else 180, ln=abs(x_e - cxn) + 30, w=5.0, scheme='red', grow=2, fade=4)
        blast(x_e + sd * 20, 2, 'fire', 1.4)
        pick('puissance/explosions/explosion_moyenne', 0.8, at=M)
        cam.shake(30, 8)
        M.pose('crie_griffe')
        light(0.7)
        yield 8
        yield from hv_hero(A, 'coup_tranchant', T(173.79), 'I11 Ashura 173,79', power=3)
        light(0.76)
        yield from brawl(T(179.993) - 2, [K, L, A, HN, I], 'I12', heavies=[
            (T(175.344), hv_hero(L, 'coup_de_pied_croissant_enflamme', T(175.344), 'I12 Luna 175,34', power=3)),
            (T(176.896), hv_hero(K, 'grand_direct_b', T(176.896), 'I12 Erzo 176,90', power=3)),
            (T(178.447), hv_evan(T(178.447), 'I12 178,45', power=3))])

    # ================================================================== J : Sasaki emporte Evan ; l'escalier de débris (180 -> 189,27)
    def ground_fill(until, cast, label):
        """mêlée SANS Evan (il est dans le ciel) : les alliés frappent, Metallix pare"""
        k_ = 0
        while D.f < until - 20:
            f_before = D.f
            H_ = cast[k_ % len(cast)]; k_ += 1
            if k_ % 4 == 0 and D.f + 24 < until and H_.char in ('erzo', 'ashura', 'luna'):
                H_.visible = True; H_.y = 0.0
                yield from m_strike(H_, 'coup_de_pied_frontal', 2, f'{label}par', blocked=GUARD[H_.char])
            else:
                yield from hero_hit(H_, M, 2 if k_ % 3 == 0 else 1, f'{label}h', until=until)
            if D.f == f_before: yield 1
        yield from sync(until, label)

    def segJ():
        cur['seq'] = 'J1'
        light(0.84)
        ground(M, E, K, A, L, HN, I)
        standup(M, 20, face=-1, pose='garde'); chain_refresh()
        standup(E, M.x - 70, face=1, pose='regarde_en_l_air')
        standup(SA, E.x - 130, y=74, face=1, pose='vol_effort_traits_de_vitesse', air=True)
        for a_, x_ in ((K, 75), (A, 130), (L, -130), (HN, 200), (I, -190)):
            standup(a_, x_, face=1 if x_ < M.x else -1, pose=GUARD.get(a_.char))
        show(*[a_ for a_ in ALL if a_ is not EA])
        cut('J1 Sasaki fond sur Evan', E.x - 40, cam.cyg(6.0) + 26, 6.0, hc=14, roll=-3)
        SA.trail_n = 3; SA.trail_alpha = 0.35
        mgo(SA, D.move(SA, x=E.x - 1, y=44, dur=10, e='out'))
        pick('combat/whoosh/whoosh_rapide', 0.7, at=SA)
        yield 5
        E.play('jaillit_vers_le_haut', fps=12, loop='once', air=True)
        mgo(E, D.move(E, y=12, dur=5, e='out'))
        yield 5
        cur['seq'] = 'J2'
        SA.trail_n = 0
        carry_on()
        skycut('J2 la prise', [SA, E], 8.0, look='up', dy=-4)
        cam.to(12, 'io', zmul=1.05)
        mgo(SA, D.move(SA, y=150, dur=60, e='in'))
        pick('combat/whoosh/whoosh_vetement', 0.7, at=E)
        yield 12
        cur['seq'] = 'J3'
        skycut("J3 vers l'aube", [SA, E], 3.6, look='up', dy=30)
        cam.to(20, 'io', cy=cam.cy + 34)
        light(0.9)
        yield 14
        yield from hv_hero(K, 'grand_direct', T(181.536), 'J4 Erzo 181,54', power=3)
        yield from ground_fill(T(183.076) - 40, [A, L, HN], 'J5')
        cur['seq'] = 'J6'
        mgo(SA, D.move(SA, y=SA.y + 110, dur=100, e='io'))
        skycut('J6 Sasaki tient bon', [SA, E], 7.0, look='up', dy=-2, roll=3)
        yield 13
        yield from hv_hero(L, 'coup_de_pied_croissant_enflamme', T(183.076), 'J7 Luna 183,08', power=3)
        yield from ground_fill(T(184.621) - 30, [K, A, I], 'J8')
        cur['seq'] = 'J9'
        skycut('J9 très haut', [SA, E], 4.6, look='down', dy=-10)
        yield 13
        yield from hv_bolt(T(184.621), 'J10 éclair 184,62', power=3)
        # ---- Ink fait flotter l'escalier de débris (185,41)
        cur['seq'] = 'J11'
        standup(I, M.x - 135, face=1, pose='pleine_puissance')
        gp(I, 9.5, sx=0.5, eye=0.4, label='J11 Ink pleine puissance', push=1.1)
        pick('puissance/charge/montee_puissance', 0.6, at=I, align=False)
        yield from sync(T(185.411) - 1, 'J11')
        cur['seq'] = 'J12'
        cut("J12 les débris montent", M.x - 10, cam.cyg(3.4) + 50, 3.4, hc=34)
        stair_on()
        cam.to(24, 'io', cy=cam.cy + 26, hc=cam.hc + 26)
        pick('puissance/vent/aspiration', 0.7, at=I)
        pick('combat/sol/debris_rocher', 0.7, coup=3)
        pick('puissance/grondements/grondement_sol', 0.5, align=False)
        yield 24
        cur['seq'] = 'J13'
        light(1.0)
        cut("J13 l'escalier", M.x + 10, 132, 2.9, hc=84)
        cam.to(16, 'io', zmul=1.06)
        yield 15
        yield from ground_fill(T(187.719) - 34, [K, L, HN], 'J14')
        yield from hv_hero(A, 'coup_de_pied_retourne', T(187.719), 'J15 Ashura 187,72', power=3)
        # Sasaki dépose Evan sur la première marche
        cur['seq'] = 'J16'
        s0 = SLABS[0]
        kill_moves(SA)
        SA.x = s0.x - 4; SA.y = s0.y + 36 + 34; SA.face = 1
        skycut('J16 première marche', [SA, s0], 6.5, look='up', dy=10)
        mgo(SA, D.move(SA, y=s0.y + 6 + 34, dur=8, e='out'))
        yield 8
        CARRY['on'] = False
        kill_moves(E)
        E.x = s0.x; E.y = s0.y + 5; E.face = 1 if M.x > s0.x else -1; E.pose('accroupi')
        dust(E.x, E.y, 'dust_s', layer='under', dur=8, scale=0.5)
        SA.pose('vol_neutre', air=True)
        mgo(SA, D.move(SA, y=SA.y + 60, dx=-20, dur=20, e='in'))
        pick('combat/pas/reception_lourde', 0.4, at=E)

    # ================================================================== K : de débris en débris, un coup par temps (189,27 -> 193,9)
    def bounce_hit(fb, k_, power):
        Lh = lead(E, 'homing_attack', fps=24)
        sl = SLABS[k_]
        side = 1 if sl.x >= M.x else -1
        yield from sync(fb - Lh - 4, f'K{k_}')
        cur['seq'] = f'K{k_}'
        kill_moves(E); stop_proj(E)
        E.x = sl.x; E.y = sl.y + 5; E.face = -side; E.pose('accroupi')
        if k_ % 3 == 0:
            cut(f'K{k_} escalier', (sl.x + M.x) / 2, max(cam.cyg(3.7) + 8, sl.y * 0.5 + 20), 3.7, hc=max(12.0, sl.y * 0.5 - 40), roll=2 * side)
        else:
            zz = 5.2 if k_ % 3 == 1 else 6.2
            cut(f'K{k_}', M.x + side * 26, cam.cyg(zz) + 10 + min(28.0, sl.y * 0.15), zz, hc=18, roll=-3 * side)
        yield 4
        yt = max(0.0, M.y + M.sh.stand_h * 0.45 - E.sh.stand_h * 0.45)
        ys = E.y; E.y = yt
        E.play('homing_attack', fps=24, loop='once', air=True)
        xt = place_contact(E, M, 'homing_attack', side=side)
        E.y = ys
        D.fx('streak', 3, 'over', x=E.x, y=E.y + 14, x2=xt, y2=yt + 14, w=2.2, scheme='gold', alpha=0.55)
        E.trail_n = 3; E.trail_alpha = 0.45; E.trail_step = 1
        S.homing_lock(M, dur=Lh + 1, scheme='gold')
        mgo(E, D.move(E, x=xt, y=yt, dur=Lh, e='in'))
        pick('combat/whoosh/whoosh_rapide', 0.55, at=E)
        yield from sync(fb, f'K{k_} impact')
        kill_moves(E); E.x = xt; E.y = yt; E.trail_n = 0
        contact(E, M, 'homing_attack', power, 'gold', note=f'de débris en débris ({k_ + 1}/10)')
        hit_snd(power, True, at=M)
        react_pinned(M, E, power)
        freeze(2); yield 2
        if k_ + 1 < len(SLABS):
            # rebond (vitesse : il disparaît et réapparaît sur la dalle suivante ; traînée fine, pas un rayon)
            nx_ = SLABS[k_ + 1]
            D.fx('streak', 2, 'over', x=E.x, y=E.y + 14, x2=nx_.x, y2=nx_.y + 18, w=1.6, scheme='gold', alpha=0.45)
            D.fx('ring', 6, 'under', x=nx_.x, y=nx_.y + 18, r0=20, r1=4, flat=0.5, color=(120, 220, 255), width=2.0, alpha=0.7)
            kill_moves(E); E.warp(nx_.x, nx_.y + 5); E.face = -1 if nx_.x >= M.x else 1
            pick('combat/whoosh/whoosh_tres_court', 0.45, at=E)
            E.pose('accroupi')

    def segK():
        for a_ in (K, A, L, HN, I): a_.visible = True
        pw = [1, 1, 2, 1, 2, 3, 1, 2, 2, 3]
        for k_ in range(10):
            yield from bounce_hit(T(189.271 + 0.38705 * k_), k_, pw[k_])

    # ================================================================== L : Sasaki le lâche tout en haut (193,9 -> 195,47)
    def segL():
        cur['seq'] = 'L1'
        kill_moves(E)
        E.play('jaillit_vers_le_haut', fps=12, loop='once', air=True)
        kill_moves(SA)
        SA.visible = True; SA.x = E.x - 10; SA.y = E.y + 110; SA.face = 1 if M.x > E.x else -1
        SA.play('vol_mains_vers_le_bas', fps=12, loop='loop', air=True); SA.frames = SA.frames[:4]
        mgo(E, D.move(E, y=SA.y - 31, x=SA.x + SA.face * 1.0, dur=10, e='out'))
        skycut('L1 il saute vers Sasaki', [E, SA], 4.4, look='up', dy=20)
        pick('combat/whoosh/whoosh_rapide', 0.6, at=E)
        yield 10
        cur['seq'] = 'L2'
        carry_on()
        stair_off()
        mgo(SA, D.move(SA, y=SA.y + 90, dur=24, e='io'))
        skycut('L2 tout en haut, dans l\'aube', [SA, E], 3.6, look='up', dy=20)
        track(SA, 23, k=0.25)
        pick('puissance/vent/souffle_continu', 0.5, align=False)
        yield from sync(T(193.924), 'L2')
        cur['seq'] = 'L3'
        CARRY['on'] = False
        SA.pose('vol_crie', air=True)
        skycut('L3 il le lâche', [SA, E], 8.0, look='up', dy=-6)
        E.play('tombe', fps=8, loop='once', air=True)
        mgo(E, D.move(E, y=E.y - 40, dur=12, e='in'))
        pick('combat/whoosh/whoosh_vetement', 0.6, at=E)
        yield 12
        cur['seq'] = 'L4'
        skycut('L4 Evan retombe, doré', [E], 10.0, look='up')
        cam.to(16, 'out', zmul=1.1)
        aura_on(E, 'gold_aura', 18, 0.5)
        D.fx('lines_d', 16, 'screen', ang=90, n=36, alpha=0.5)
        mgo(E, D.move(E, y=E.y - 50, dur=16, e='in'))
        yield 16
        cur['seq'] = 'L5'
        skycut('L5 le toit, tout en bas', [E], 2.6, look='down', dy=-110)
        mgo(E, D.move(E, y=E.y - 40, dur=18, e='in'))
        yield from sync(T(195.471) - 9, 'L5')

    # ================================================================== M : chacun en action (195,47 -> 201,66)
    def segM():
        cur['seq'] = 'M1'
        ground(M, K, A, L, HN, I)
        standup(M, 20, face=-1, pose='endommage_etincelles'); chain_refresh()
        for a_, x_ in ((L, M.x + 82), (HN, M.x + 200), (I, M.x - 140)):
            standup(a_, x_, face=1 if x_ < M.x else -1, pose=GUARD.get(a_.char))
        standup(K, M.x - 70, face=1, pose='garde_profil_b')
        standup(A, M.x + 80, y=30, face=-1, air=True)
        hide_e()
        show(*[a_ for a_ in ALL if a_ not in (EA, E, SA)])
        x0_, x1_, y0_, y1_ = bbox(M)
        # première lance (chaos control en l'air, il lance vers le bas) : le bras de derrière
        cut('M1 Ashura : les lances', M.x + 40, 40, 6.4, hc=26, roll=3)
        A.play('chaos_magic_air', fps=14, loop='once', air=True)
        yield from sync(T(195.471) - 5 - 1, 'M1')
        lr, lh = A.sh.lead_point(A.gk, A.faces, A.air)
        yield from spear_pin(A.x + A.face * lr, A.y + lh, x1_ - 5, y0_ + 0.6 * (y1_ - y0_), 'bras droit')
        cur['seq'] = 'M1b'
        chaos_puff(A); A.warp(M.x - 78, 30); A.face = 1; chaos_puff(A, out=False)
        A.play('chaos_magic_air', fps=14, loop='once', air=True)
        cut('M1b la deuxième', M.x - 30, 40, 6.4, hc=26, roll=-3)
        yield 3
        lr, lh = A.sh.lead_point(A.gk, A.faces, A.air)
        yield from spear_pin(A.x + A.face * lr, A.y + lh, x0_ + 5, y0_ + 0.55 * (y1_ - y0_), 'bras gauche')
        M.pose('crie_poings_bas'); M.face = -1
        land(A, 6)
        yield 6
        cur['seq'] = 'M2'
        standup(E, 0, y=260, face=1); E.pose('tombe', k=2, air=True)
        skycut('M2 Evan tombe', [E], 9.0, look='up')
        aura_on(E, 'gold_aura', 12, 0.8)
        D.fx('lines_d', 12, 'screen', ang=90, n=36, alpha=0.5)
        mgo(E, D.move(E, y=240, dur=12, e='in'))
        yield 12
        # Luna : l'anneau de feu (197,02)
        cur['seq'] = 'M3'
        hide_e()
        L.visible = True
        yield from hv_hero(L, 'balayage_de_feu_circulaire', T(197.017), 'M3 Luna : anneau de feu', power=2, react=react_pinned)
        fire_ring_on()
        pick('puissance/feu/tornade_feu', 0.6, at=M, align=False)
        cur['seq'] = 'M3b'
        cut("M3b l'anneau", M.x, cam.cyg(4.2) + 14, 4.2, hc=30)
        yield 14
        cur['seq'] = 'M4'
        standup(E, 0, y=200, face=1); E.pose('tombe', k=2, air=True)
        skycut('M4 Evan plus près', [E], 7.5, look='down')
        aura_on(E, 'gold_aura', 12, 0.8)
        mgo(E, D.move(E, y=180, dur=12, e='in'))
        yield 12
        hide_e()
        yield from hv_bolt(T(198.564), 'M5 Hanane 198,56', power=3)
        # Ink tient (199,34)
        cur['seq'] = 'M6'
        I.pose('main_tendue_psychokinese'); I.face = 1
        gp(I, 9.0, sx=0.42, eye=0.4, label='M6 Ink tient', push=1.06)
        lrI, lhI = I.sh.lead_point(I.gk, I.faces, I.air)
        cxm, cym = center(M)
        D.fx('streak', 12, 'over', x=I.x + I.face * lrI, y=I.y + lhI, x2=cxm, y2=cym, w=3.0, scheme='cyan', alpha=0.5)
        D.fx('ring', 12, 'over', x=cxm, y=cym - 10, r0=26, r1=20, flat=0.9, color=(255, 230, 120), width=2.0, alpha=0.7)
        pick('puissance/electricite/bourdonnement_ht', 0.4, align=False)
        yield from sync(T(199.726) - 1, 'M6')
        # Darky ancre (199,73)
        cur['seq'] = 'M7'
        cut('M7 Darky ancre', DM.x + 50, cam.cyg(5.6) + 18, 5.6, hc=18, roll=3)
        mgo(DM, D.move(DM, dx=-5, dur=8, e='out'))
        D.fx('puff', 12, 'under', x=DM.x - 14, y=0, kind='skid', flip=True, scale=0.9)
        D.fx('sparks', 10, 'over', x=DM.x - 10, y=3, n=10, speed=0.7, scheme='white', ang=150, spread=40)
        sfx('tech/servos/servo_gros_90deg_a', 0.6, at=DM)
        pick('puissance/metal/metal_racle', 0.6, at=DM)
        yield from sync(T(200.11) - 1, 'M7')
        # Erzo garde l'armure ouverte (200,11)
        cur['seq'] = 'M8'
        K.visible = True; K.y = 0.0
        K.play('pousse', fps=12, loop='loop')
        K.x = place_px(K, M, -1)
        gp(K, 9.5, sx=0.6, eye=0.42, label="M8 Erzo garde l'armure ouverte", push=1.06)
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        D.fx('sparks', 12, 'over', x=M.x + M.face * cxc, y=M.y + cyc, n=14, speed=0.8, scheme='white', ang=90, spread=140)
        log_hit(K, M, 2, 'chope', "erzo.pousse : il garde l'armure ouverte")
        TL['impacts'][-1]['type'] = 'chope'
        pick('puissance/metal/metal_tordu', 0.8, at=M, coup=3)
        react_pinned(M, K, 2)
        yield from sync(T(200.504) - 1, 'M8')
        cur['seq'] = 'M9'
        gp(M, 14.0, sx=0.5, eye=0.5, label='M9 le noyau', push=1.12)
        S.core(M, 1.0, 8, r=5.0)
        pick('puissance/electricite/court_circuit', 0.6, at=M)
        yield from sync(T(200.887) - 1, 'M9')
        cur['seq'] = 'M10'
        standup(E, 0, y=150, face=1)
        E.play('boule_saut', fps=16, loop='loop', air=True)
        skycut('M10 il se met en boule', [E], 8.5, look='up')
        aura_on(E, 'gold_aura', 14, 0.9)
        pick('combat/whoosh/dash_rapide', 0.6, at=E)
        yield from sync(T(201.271) - 1, 'M10')
        cur['seq'] = 'M11'
        hide_e()
        dt.cam_haute(cam, cx=M.x, z=3.0, hauteur=260, pieds=0.6)
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), sequence=cur['seq'], plan='M11 plongée : ils le tiennent', valeur='PE', z=3.0))
        yield from sync(T(201.66), 'M fin')

    # ================================================================== N : la plongée, homing attack dorée en spirale (201,66 -> 210,2)
    SPI = dict(on=False)

    def spiral(f_end, x1, y1):
        """trajectoire en spirale qui se resserre autour de Metallix, de très haut jusqu'au point de départ du dernier coup"""
        f0 = D.f; n = f_end - f0
        th0 = math.radians(200); turns = 2.6
        y0 = 300.0
        for i in range(n + 1):
            if not SPI['on']: return
            u = i / max(1, n); ue = 1 - (1 - u) ** 1.6
            R = 120 * (1 - ue) + abs(x1 - M.x) * ue
            th = th0 + turns * 2 * math.pi * ue
            th_end = th0 + turns * 2 * math.pi
            th = th + (math.pi - (th_end % (2 * math.pi))) * ue          # finit du côté gauche (cos = -1)
            E.x = M.x + R * math.cos(th)
            E.d = float(34 * math.sin(th) * (1 - ue))
            E.y = y0 * (1 - ue) + y1 * ue
            yield 1

    def segN():
        cur['seq'] = 'N1'
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        gp(M, 12.0, sx=0.5, eye=0.48, label='N1 verrouillage', push=1.08)
        S.homing_lock(M, dur=14, scheme='gold')
        pick('tech/bips/bip_appareil', 0.5, align=False)
        # la spirale tourne pendant toute la séquence
        standup(E, M.x - 120, y=300, face=1)
        E.visible = True
        E.play('boule_saut', fps=16, loop='loop', air=True)
        E.trail_n = 5; E.trail_alpha = 0.5
        SPI['on'] = True
        yt = max(0.0, M.y + M.sh.stand_h * 0.45 - E.sh.stand_h * 0.45)
        mgo(E, spiral(T(208.446), M.x - 74, yt + 62))
        yield 12
        yield from hv_bolt(T(202.246), 'N2 Hanane 202,25', power=2)
        cur['seq'] = 'N3'
        skycut('N3 la spirale', [E], 6.0, look='up', dy=-8)
        track(E, 14)
        E.trail_n = 5
        yield 13
        yield from hv_hero(L, 'coup_de_pied_croissant_enflamme', T(203.418), 'N4 Luna 203,42', power=2, react=react_pinned)
        cur['seq'] = 'N5'
        skycut('N5 Evan, le toit tout en bas', [E], 6.5, look='down')
        track(E, 13, k=0.6, look='down')
        E.trail_n = 5
        pick('combat/whoosh/dash_rapide', 0.6, at=E)
        yield 12
        yield from hv_hero(A, 'coup_tranchant', T(204.769), 'N6 Ashura 204,77', power=2, react=react_pinned)
        cur['seq'] = 'N7'
        skycut('N7 elle se resserre', [E, M], 4.0, look='up', dy=4)
        E.trail_n = 5
        yield 8
        yield from hv_push(T(205.346), 'N8 Ink 205,35', power=2)
        cur['seq'] = 'N9'
        dt.cam_haute(cam, cx=M.x, z=3.8, hauteur=240, pieds=0.62)
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), sequence=cur['seq'], plan='N9 plongée : tous le tiennent', valeur='PE', z=3.2))
        yield from sync(T(206.316) + 4, 'N9')
        cur['seq'] = 'N10'
        gp(M, 11.0, sx=0.5, eye=0.42, label='N10 il se débat', push=1.08)
        M.pose('crie_griffe'); M.face = -1
        M.jit = 1.6
        S.eyes(M, 1.0, 12, streak=0.8)
        pick('puissance/metal/metal_crissement', 0.5, at=M)
        yield 13
        cur['seq'] = 'N11'
        cut('N11 la pince tire', DM.x + 60, cam.cyg(5.4) + 16, 5.4, hc=18, roll=-3)
        mgo(DM, D.move(DM, dx=-6, dur=8, e='out'))
        D.fx('puff', 12, 'under', x=DM.x - 14, y=0, kind='skid', flip=True, scale=0.9)
        log_hit(DM, M, 2, 'chope', 'la pince tire sur la chaîne : il ne bouge plus')
        TL['impacts'][-1]['type'] = 'chope'
        react_pinned(M, DM, 2)
        sfx('tech/servos/servo_gros2_90deg', 0.6, at=DM)
        pick('combat/metal/metal_cliquetis', 0.6, at=DM)
        yield 12
        cur['seq'] = 'N12'
        skycut('N12 Evan, tout près', [E], 7.0, look='up', dy=-4)
        track(E, 30, k=0.5)
        E.trail_n = 5
        yield from sync(T(208.446) - 1, 'N12')
        # ---- 208,45 : le trou de la musique. Erzo s'écarte ; ralenti (0,4 s) ; puis l'impact
        cur['seq'] = 'N13'
        SPI['on'] = False
        kill_moves(E)
        side = -1
        M.face = -1; M.pose('crie_griffe')
        yt = max(0.0, M.y + M.sh.stand_h * 0.45 - E.sh.stand_h * 0.45)
        ys = E.y; E.y = yt; E.d = 0.0
        xt = place_contact(E, M, 'homing_attack', side=side)
        E.y = ys
        kill_moves(K)
        K.play('salto_en_boule', fps=16, loop='once', air=True)
        mgo(K, D.move(K, x=M.x - 130, y=0, dur=10, e='out'))
        for a_, x_ in ((A, M.x + 120), (L, M.x + 84), (HN, M.x + 190)):
            kill_moves(a_); a_.x = x_; a_.y = 0.0; a_.face = -1
            if a_.char in GUARD: a_.pose(GUARD[a_.char])
        E.x = M.x - 74; E.y = yt + 62
        E.play('homing_attack', fps=16, loop='once', air=True)
        E.trail_n = 5
        cut('N13 la plongée', (E.x + M.x) / 2, (E.y + yt) / 2 + 16, 6.0, hc=24, roll=-4)
        mgo(E, D.move(E, x=xt - 30, y=yt + 20, dur=8, e='io'))
        pick('combat/whoosh/whoosh_lourd', 0.8, at=E)
        yield 8
        # RALENTI : 12 images (0,4 s) — le seul du film
        cur['seq'] = 'N14'
        cut('N14 ralenti', xt + 16, yt + 18, 9.0, hc=26, roll=3)
        E.play('homing_attack', fps=3, loop='once', air=True, start=1)
        E.trail_n = 3; E.trail_alpha = 0.3; E.trail_step = 1
        mgo(E, D.move(E, x=xt - 12, y=yt + 4, dur=12, e='lin'))
        D.fx('lines_r', 14, 'screen', x=M.x + M.face * cxc, y=M.y + cyc, n=60, inner=0.3, alpha=0.4, fadein=4)
        S.core(M, 1.0, 14, r=5.5)
        pick('combat/whoosh/whoosh_lourd', 0.7, at=E, rate=0.55, align=False)
        TL['ralenti'] = dict(image=D.f, duree_images=12)
        yield 12
        E.play('homing_attack', fps=24, loop='once', air=True, start=2)
        mgo(E, D.move(E, x=xt, y=yt, dur=2, e='in'))
        yield from sync(F_DERNIER, 'DERNIER COUP')
        # ---- 209,21 : LE DERNIER COUP — à travers le noyau ; noir et blanc ; blanc ; 00:03 figé
        cur['seq'] = 'N15'
        kill_moves(E); E.x = xt; E.y = yt
        LASTW[0] = D.f                     # le blanc vient après les images noir et blanc (pas pendant)
        hx, hy = contact(E, M, 'homing_attack', 4, 'gold', note='LE DERNIER COUP : à travers le noyau')
        hit_snd(4, True, at=M)
        pick('puissance/metal/metal_fracas', 1.0, at=M, coup=4)
        pick('puissance/verre/verre_fracas', 0.8, at=M)
        pick('puissance/explosions/explosion_enorme', 0.8, at=M)
        if CORE[0] is not None: CORE[0]['p']['crack'] = 1.0
        STATE['hud'] = 0.0; HUD['p']['alpha'] = 0.0
        yield from S.kw_frames(hx, hy, n=4)
        D.fx('flash', 5, 'top', color=(255, 255, 255), alpha=1.0, curve='hold')
        TL['blancs'].append(D.f)
        yield 5
        # tenue : il est passé à travers ; le compte à rebours reste figé sur 00:03
        cur['seq'] = 'N16'
        STATE['hud'] = 1.0
        FIRE_RING['on'] = False
        for e_ in SPEARS: e_['dur'] = max(0, D.f - e_['t0'])      # les lances se dissipent : il n'y a plus rien à tenir
        E.trail_n = 0; E.d = 0.0
        standup(E, M.x + 64, face=-1, pose='accroupi_atterrissage_de_face')
        standup(K, M.x + 120, face=-1, pose='garde_profil_b')
        M.pose('endommage_etincelles'); M.face = -1; M.jit = 0.0
        cut('N16 00:03', M.x + 20, cam.cyg(5.2) + 16, 5.2, hc=20)
        cam.to(30, 'out', zmul=1.04)
        D.fx('sparks', 30, 'over', attach=M, off='core', n=16, speed=0.6, scheme='red', ang=90, spread=160)
        D.fx('puff', 30, 'over', x=M.x, y=20, kind='smoke_l', scale=0.6, vy=0.3)
        pick('puissance/electricite/court_circuit', 0.6, at=M)
        yield 10
        # le noyau fendu, figé sur 00:03
        cur['seq'] = 'N17'
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        cut('N17 00:03 figé', M.x + M.face * cxc, M.y + cyc, 14.0, hc=M.y + cyc, val='TGP')
        cam.to(20, 'out', zmul=1.04)
        yield from sync(NB, 'fin')

    # ================================================================== LE DÉROULÉ (calé sur la musique)
    SEGS = []

    def main():
        for sg in SEGS:
            yield from sg()
        cur['seq'] = 'FIN'
        D.mark('fin')
        while True: yield 1

    SEGS.extend([segA, segA2, segA3, segA4, segA5, segB, segC, segD, segE, segF, segG, segH, segI, segJ, segK, segL, segM, segN])
    D.run(main())
    return D, S


# ------------------------------------------------------------------ musique, mesures, rendu
MUS_CREDIT = ("« Hide & Seek V2 (Rage Mode) x Shock The World (Melody Version) (Mashup) » — miranaevan, made with suno "
              "(musique fournie par l'utilisateur : la musique de « Evan & Erzo vs Metallix ») ; extrait 51,1 s -> 210,2 s, sans fondu")


def stats(D):
    """mesures de rythme dans la timeline : contacts/s, coupes/min, plan médian, blancs"""
    n = D.N
    imp = TL['impacts']
    TL['duree_images'] = n; TL['duree_s'] = round(n / FPS, 3)
    TL['contacts'] = len(imp)
    TL['contacts_par_s'] = round(len(imp) / (n / FPS), 3)
    cs = sorted(c['image'] for c in TL['coupes'])
    TL['coupes_par_min'] = round(len([c for c in cs if c > 0]) / (n / FPS / 60), 1)
    shots = [b_ - a_ for a_, b_ in zip(cs, cs[1:] + [n])]
    TL['plan_median_s'] = round(float(np.median(shots)) / FPS, 2) if shots else 0
    TL['plan_max_s'] = round(max(shots) / FPS, 2) if shots else 0
    TL['blancs'] = sorted(set(TL.get('blancs', [])))
    # densité par fenêtre de 10 s (contrôle du rythme)
    TL['contacts_par_10s'] = [len([i for i in imp if k * 300 <= i['image'] < (k + 1) * 300]) for k in range(int(math.ceil(n / 300)))]


def build_kit(N=NB):
    D, S = build(N)
    D.kit = dict(S=S, tl=TL, musique=None, triche={}, plan='large', voix_i={}, voile=None, lumiere='or')
    kit.musique(D, MUSIQUE, debut_s=T0, db=0.0, fondu_in=0.0, fondu_out=0.0, credit=MUS_CREDIT)
    TL['musique'] = dict(fichier=MUSIQUE, debut_s=T0, fin_s=T1)
    stats(D)
    print(f"s20 : {D.N} images ({D.N / FPS:.1f} s), {TL['contacts']} contacts ({TL['contacts_par_s']}/s), {len(TL['coupes'])} coupes "
          f"({TL['coupes_par_min']}/min), plan médian {TL['plan_median_s']} s (max {TL['plan_max_s']} s), {len(TL['repliques'])} répliques, "
          f"blancs {len(TL['blancs'])}")
    print('  contacts / 10 s :', TL['contacts_par_10s'])
    return D


def planches(D, f0=0, f1=None):
    dl = D.frames
    n = len(dl) if f1 is None else min(len(dl), f1)
    idx = list(range(f0, n, 15))
    for k in range(0, len(idx), 48):
        rtool.sheet(dl, idx[k:k + 48], os.path.join(WORK, f'planche_2ips_{(f0 // 15 + k) // 48:02d}.jpg'), cols=8, tw=320, th=180)
    imps = [c['image'] for c in TL['impacts'] if f0 <= c['image'] < n]
    sel = []
    for f in imps:
        if not sel or f - sel[-1] > 12: sel.append(f)
    for k in range(0, len(sel), 6):
        fr = []
        for f in sel[k:k + 6]:
            fr += [max(0, min(n - 1, f + d)) for d in (-4, -2, -1, 0, 1, 2, 4)]
        rtool.sheet(dl, fr, os.path.join(WORK, f'rafales_{f0:05d}_{k // 6:02d}.jpg'), cols=7, tw=320, th=180)


def main():
    a = sys.argv[1:]
    if a and a[0] == 'test':          # test 'test N f0 f1' : construit N images, planche de f0 à f1
        N = int(a[1]) if len(a) > 1 else NB
        D = build_kit(N)
        f0 = int(a[2]) if len(a) > 2 else 0
        f1 = int(a[3]) if len(a) > 3 else N
        if len(a) > 4 and a[4] == 'planche': planches(D, f0, f1)
        return
    if a and a[0] == 'planche':
        D = build_kit()
        planches(D)
        return
    if a and a[0] == 'reprise':       # comme kit.run, mais garde les morceaux déjà rendus (supprimer ceux à refaire)
        from engine import render_all
        D = build_kit()
        base = os.path.join(OUT, 's20')
        D.save(base + '.pk')
        for w in TL['avertissements'] + list(D.warnings): print('  !', w)
        video = base + '_video.mp4'
        render_all.render_film(base + '.pk', video, workers=1, chunk=150, crf=19, force=False)
        kit.mix_et_multiplexe(D, video, base + '_mix.wav', base + '.mp4')
        kit.export_timeline(D, base + '_timeline.json')
        kit.ecrire_credits(D, base + '_credits.txt', 'Scène 20 « Tous ensemble »')
        rtool.sheet(D.frames, kit.images_controle(D), base + '_planche.jpg', cols=4, tw=480, th=270)
        print('->', os.path.relpath(base + '.mp4', ROOT))
        return
    kit.run(build_kit, 's20', workers=1, fondu=(0, 0), titre='Scène 20 « Tous ensemble »')


if __name__ == '__main__':
    main()
