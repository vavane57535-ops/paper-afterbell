"""SCÈNE 7 « De dos » (9:00 -> 10:15 dans la structure, cible 75 s, rendu plus nerveux) — Ink se sacrifie.

  python3 -I scenes/s07_de_dos.py            construit, mixe, rend out/film/s07.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s07_de_dos.py build      construction + timeline + crédits (+ mesures de rythme)
  python3 -I scenes/s07_de_dos.py png [f …]  images de contrôle pleine taille (out/film/s07_controle/) + planche

Déroulé (fiche §4 sc. 7) :
  A. La cour, devant la façade (suite directe de la sc. 6) : la lance copiée file sur Evan ; Ink saute de la fenêtre de
     #général, l'arrête d'une main (choc lourd), la dévie dans le mur (explosion, mur de poussière : rien n'est copié, la
     lance ne touche pas Metallix). « Courez. »
  B. Le couloir (lune, alarme) : la bande fuit vers l'aile archivée ; Metallix crève une fenêtre et les rattrape ; Ink, en
     courant, lui lance pupitre, chaise, porte de casier (il les pulvérise, la porte le renvoie) ; Ink s'arrête et se
     retourne : dos à ses amis, face à Metallix.
  C. Le gel (coup « final ») : il le fige en plein vol ; onde de choc, tout se soulève (casiers, pupitres, feuilles).
  D. Dialogue (fiche, mot pour mot) + « J'ai pas besoin de tenir longtemps. » ; Hanane tire Evan ; la porte vitrée se ferme.
  E. À travers la vitre : Ink, seul, frappe enfin (plafond, sol, mur, rafale d'objets, écrasement) ; DONNÉE COPIÉE :
     PSYCHOKINÉSIE ; bras de fer cyan contre rouge ; Metallix le soulève ; RÔLE FONDATEUR : RETIRÉ ; tout ce qui flottait
     s'écrase ; « Ils sont loin. » ; rayon de bannissement à bout portant (la musique coupée net) ; pixels gris ; la liste des
     membres ; le poing d'Evan contre la vitre. Pas un mot de plus.

Chaque coup suit la recette de son poids (analysis/ref_combat.md §2.3). Musique : « Leap Into Eternity », Matthew Pablo,
CC-BY 3.0, calée pour que sa montée (73 -> 88 s du morceau) arrive au rayon ; coupée net au ban ; puis un bol tibétain tenu.
"""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop as _bd  # noqa: F401  (ordre d'import : décors école puis intérieurs)
from engine import kit, decor_ecole as de, decor_interieurs as di
from engine import s07_de_dos as X  # noqa: F401  (enregistre s07_objets, s07_flux, s07_dissout, ui s07_liste)
from engine.director import FPS, ease
from engine.camera import Cam
from engine.moves import smoke_to
from engine.gfx import W, H

NOM = 's07'
MUSIC = 'assets/music/libres/06_tristesse_perte/leap_into_eternity_live_orchestra.mp3'
MUSIC_BAN_S = 88.3                      # temps du morceau qui tombe sur le rayon de bannissement (sommet de la montée)

# ------------------------------------------------------------------ géographie
# façade (cour, crépuscule) : persos devant le mur (d -8)
F_D = -8.0
# couloir de profil : l'aile archivée (porte vitrée) à GAUCHE, Metallix arrive par la droite
X_I = -150.0                             # Ink s'arrête ici, face à droite
X_M = -88.0                              # Metallix figé en plein vol
Y_M = 16.0
X_DOOR = -330.0                          # porte vitrée de l'aile archivée
CEIL = 180.0
CYAN = (240, 216, 32)                    # BGR
RED = (40, 50, 255)

RIM_M = dict(color='#cfe6ff', amt=0.85, light=(1.0, 0.7), width=1, halo=0.4)
RIM_LUNE = dict(color='#bcd4ff', amt=0.45, light=(0.6, 1.0), width=1, halo=0.12, keep_outline=True)
RIM_CYAN = dict(color='#8ff6ff', amt=0.95, light=(0.0, 1.0), width=1, halo=0.55, keep_outline=True)
RIM_ROUGE = dict(color='#ff5a40', amt=0.95, light=(1.0, 0.4), width=1, halo=0.5, keep_outline=True)
COPIES = ['evan', 'ink', 'ashura', 'luna', 'erzo', 'hanane', 'sasaki', 'darky']


def build():
    D, S = kit.scene(images=2400, vue='facade', lumiere='crepuscule')
    cam = D.cam
    TL = D.kit['tl']
    TL.update(scene=7, titre='De dos', plans=[], images_blanches=[], phrases=[], combat=[])
    E = kit.acteur(D, 'evan', -34, face=1, pose='accroupi', d=F_D)
    I = kit.acteur(D, 'ink', 0, face=1, pose='neutre', d=F_D, contour=False)
    M = kit.acteur(D, 'metallix', 150, face=-1, pose='vol', contour=False)
    HN = kit.acteur(D, 'hanane', -74, face=1, pose='genoux_flechis', d=F_D)
    DK = kit.acteur(D, 'darky', -104, face=1, pose='poings_leves_dents_serrees', d=F_D)
    L = kit.acteur(D, 'luna', -128, face=1, pose='en_garde', d=F_D + 14)
    K = kit.acteur(D, 'erzo', -160, face=1, pose='neutre_garde_profil', d=F_D + 22)
    A = kit.acteur(D, 'ashura', -190, face=1, pose='garde_prete', d=F_D + 30)
    SA = kit.acteur(D, 'sasaki', -86, face=1, pose='accroupi_attentif', d=F_D + 26)
    EA = kit.acteur(D, 'evan_alt', 0, face=1, pose='colere_poing', contour=False)
    ALL = [E, I, M, HN, DK, L, K, A, SA, EA]
    M.z = 2; I.z = 1
    S.rim(M, **RIM_M)
    for a in ALL: a.visible = False
    ST = dict(map=None, flux=[], diss=None, objs_on=True, view='facade', spear=None, dmin=None)
    MARK = {}

    # ================================================================== OUTILS (repris de scenes/s06_frappez_moi.py)
    def show(*acts):
        for a in ALL: a.visible = a in acts

    def now(gen, cat='act'):
        return kit.maintenant(D, gen, cat)

    def freeze(n):
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    def til(f):
        n = int(f) - D.f
        if n > 0: yield n

    dec = {'facade': [], 'couloir': [], 'couloir_axe': []}

    def set_view(vue):
        if vue == 'facade':
            D.bg = de.bg('facade', 'crepuscule')
            D.bg['grade'] = dict(kit.GRADE_BG, mul=(0.64, 0.60, 0.65), con=1.65, floor=(0.6, 0.5, (30, 8, 18)))
        else:
            D.bg = di.bg(vue, 'lune')
            D.bg['grade'] = dict(kit.GRADE_BG, mul=(0.80, 0.76, 0.78), sat=1.12)
        D.post['grade'] = dict(kit.GRADE_POST); D.post['vignette'] = 0.65
        ST['view'] = vue
        D.decals = tuple(dec[vue])
        D.kit['vue'] = vue

    def decal(vue, kind, u, v=0.0, r=30.0):
        D.seed += 1
        dec[vue].append((kind, round(float(u), 1), round(float(v), 1), round(float(r), 1), D.seed))
        if ST['view'] == vue: D.decals = tuple(dec[vue])

    CATS = kit.catalogue_sons()
    POOL = {}
    PI = {}

    def pick(prefix):
        if prefix not in POOL:
            POOL[prefix] = sorted(k for k, e in CATS.items() if k.startswith(prefix) and not e.get('a_eviter'))
            if not POOL[prefix]: raise KeyError(f'aucun son pour {prefix}')
        lst = POOL[prefix]; i = PI.get(prefix, 0); PI[prefix] = i + 1
        return lst[(i * 5 + 1) % len(lst)]

    def sfx(name, vol=1.0, f=None, at=None, pan=None, align=True, coup=None, **kw):
        return kit.sfx(D, name, vol, at=at, f=f, pan=pan, align=align, coup=coup, **kw)

    def U():
        return H / (cam.z * cam.zmul)

    TRICHE = {}

    def cut(label, cx, cy, z, hc=None, roll=0.0, kind='action', keep=(), view=None, alarm=True, dmin=None):
        """coupe franche : (changement de décor), effets du plan précédent arrêtés, caméra posée"""
        for a_, d_ in TRICHE.items(): a_.d = d_
        TRICHE.clear()
        ST['dmin'] = dmin
        if view is not None and view != ST['view']: set_view(view)
        for e in D.fxs:
            if e in keep or e.get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in ALL: a.trail_n = 0
        cam.free(); cam.tw.clear()
        cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc if hc is not None else (30 if z < 16 else 20 if z < 30 else 14), auto_hc=False)
        cam.jx = cam.jy = 0.0
        D.kit['plan'] = kind
        if kind not in ('gros', 'champ'): D.kit['cadre'] = None
        if alarm and ST['view'] in ('couloir', 'couloir_axe'):
            e = di.alarme(D, 400, ST['view'], force=0.42, periode=38)
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=kind, label=label, z=round(z, 2), vue=ST['view']))

    def phrase(nom):
        TL['phrases'].append(dict(image=D.f, temps_s=round(D.f / FPS, 2), nom=nom))
        D.post.pop('hud', None)

    def bbox(a):
        return kit.bbox(a)

    def frame_on(a, z, sx=0.5, eye=0.33, eye_k=0.78):
        x0, x1, y0, y1 = bbox(a)
        ey = y0 + (y1 - y0) * eye_k
        return a.x - (sx - 0.5) * W / z, ey - (0.5 - eye) * H / z

    def gp(a, z=None, sx=None, tete=0.12, taille=1.05, hc=20, push=1.04, dur=60, label='GP', roll=0.0, view=None, kind='gros'):
        """gros plan : haut du perso à `tete` du haut de l'image ; perso <= taille x H"""
        h = kit.hauteur_debout(a)
        z = min(z or 99.0, taille * H / h)
        if sx is None: sx = 0.36 if a.face > 0 else 0.64
        d0 = a.d
        top = max(h, bbox(a)[3] - a.y)
        cut(label, a.x - (sx - 0.5) * W / z, a.y + top - (0.5 - tete) * H / z, z, hc=hc, roll=roll, kind=kind, view=view)
        if d0: TRICHE[a] = d0; a.d = 0.0
        ST['dmin'] = 3.0                                      # gros plan : aucun objet entre la caméra et le perso
        D.kit['cadre'] = a; D.kit['sx_parle'] = sx
        cam.to(dur, 'lin', zmul=push)

    def line(perso, texte, x=None, maxw=None, pos='bas', **kw):
        if x is None and pos != 'cri':
            sx = D.kit.get('sx_parle', 0.5) if D.kit.get('plan') == 'gros' else 0.5
            if sx < 0.45: x, maxw = 1390, maxw or 960
            elif sx > 0.55: x, maxw = 530, maxw or 960
        return kit.replique(D, perso, texte, pos=pos, x=x, maxw=maxw, **kw)

    def dust(x, y, kind='dust_m', d=0.0, **kw):
        sc = kw.pop('scale', 1.0) * min(1.0, 7.0 / (cam.z * cam.zmul))
        return D.fx('puff', kw.pop('dur', 16), kw.pop('layer', 'over'), x=x, y=y, d=d, kind=kind, scale=sc, **kw)

    WHITE = []

    def white(n=1, delay=0):
        """image(s) blanche(s) plein écran (garde-fou : au plus une toutes les 3 s)"""
        f0 = D.f + delay
        if WHITE and f0 - WHITE[-1] < 90:
            kit.avertir(D, f'image blanche refusée à {f0} (< 3 s après {WHITE[-1]})'); return None
        WHITE.append(f0); TL['images_blanches'].append(dict(image=f0, n=n))
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    TINT = {'R': dict(sil=(34, 14, 212)), 'W': dict(sil=(247, 253, 253)), 'S': dict(mul=(0.55, 0.45, 0.6), add=(30, 4, 24)),
            'C': dict(sil=(255, 250, 170))}
    SEQ = {1: 'R', 2: 'RWRSS', 3: 'RRWRSSS', 4: 'RRWRSSSS'}

    def tint(V, seq):
        def g():
            for c in seq:
                t_ = TINT[c]; V.sil = t_.get('sil'); V.mul = t_.get('mul'); V.add = t_.get('add')
                yield 1
            V.sil = None; V.mul = None; V.add = None
        now(g(), 'fx')

    def path(a, pts, e='lin', cat='act', dkey=False):
        """pts = [(image, x, y[, d])] : le perso suit la ligne brisée"""
        def g():
            for p0, p1 in zip(pts[:-1], pts[1:]):
                n = max(1, int(p1[0] - p0[0]))
                for i in range(1, n + 1):
                    u = ease(i / n, e)
                    a.x = p0[1] + (p1[1] - p0[1]) * u; a.y = p0[2] + (p1[2] - p0[2]) * u
                    if len(p0) > 3: a.d = p0[3] + (p1[3] - p0[3]) * u
                    yield 1
        return now(g(), cat)

    def run_x(a, vx, n, cat='act'):
        def g():
            for _ in range(n):
                a.x += vx; yield 1
        return now(g(), cat)

    def emitter(dur, every, fn):
        def g():
            for i in range(dur):
                if i % every == 0: fn(i)
                yield 1
        return now(g(), 'fx')

    def handheld(dur, amp=5.0, seed=3):
        r = np.random.default_rng(seed); ph = r.random(6) * 6.28

        def g():
            for i in range(dur):
                t = i / FPS
                cam.jx = amp * (0.65 * math.sin(2 * math.pi * 2.2 * t + ph[0]) + 0.35 * math.sin(2 * math.pi * 3.1 * t + ph[1]))
                cam.jy = amp * 0.6 * (0.6 * math.sin(2 * math.pi * 1.9 * t + ph[2]) + 0.4 * math.sin(2 * math.pi * 2.9 * t + ph[3]))
                yield 1
            cam.jx = cam.jy = 0.0
        return now(g(), 'fx')

    def lead(a):
        """point avant (main, poing, canon) de l'image affichée, en monde"""
        lr, lh = a.sh.lead_point(a.gk, a.faces, a.air)
        return a.x + a.face * lr, a.y + lh

    def front(a, k=0.55):
        """bord avant du perso (côté où il regarde) à la hauteur k de son image"""
        x0, x1, y0, y1 = bbox(a)
        return (x1 if a.face > 0 else x0), y0 + (y1 - y0) * k

    WT = {1: dict(hs=2, shake=(15, 4), R=0.6, rec=0.3),
          2: dict(hs=4, shake=(30, 6), R=0.9, rec=0.9),
          3: dict(hs=7, shake=(60, 8), R=1.15, rec=1.3),
          4: dict(hs=9, shake=(170, 14), R=1.3, rec=1.5)}

    def record(att, vic, p, note='', kind='coup'):
        kit.impact(D, att, vic, p, note)
        TL['impacts'][-1].update(type=kind, coupe=len(TL['coupes']))

    def hitfx(hx, hy, p, sch, ang, hv=34.0, d=0.0, pal='dark', halo_at=None, debris=True):
        """effets d'un contact selon son poids : étoile, nuage, halo orange (lourd), traits et éclats DANS LE SENS du coup"""
        u = U()
        R = min(WT[p]['R'] * hv * 0.5, 0.16 * u)
        D.fx('hit', 3 + p, 'over', x=hx, y=hy, d=d, r=R, scheme=sch, ang=ang, n=9 + p, streaks=3 + 2 * p)
        D.fx('sparks', 8 + 2 * p, 'over', x=hx, y=hy, d=d, n=3 + 3 * p, speed=(0.010 + 0.005 * p) * u, scheme=sch if p < 3 else 'gold',
             ang=ang, spread=32, g=0.0012 * u)
        if p >= 2:
            D.fx('puff', 3, 'over', x=hx, y=hy, d=d, kind='white_m', scale=min(0.3 * hv, 0.25 * u) / 18.0, alpha=0.6)
        if p >= 3:
            hx2, hy2 = halo_at or (hx, hy)
            D.fx('orb', 6, 'under', x=hx2, y=hy2, d=d, r=min(hv * 1.0, 0.3 * u), scheme='fire', alpha=0.45)      # halo orange
            D.fx('ring', 8 + p, 'under', x=hx, y=hy, d=d, r0=0.03 * u, r1=hv * (0.9 + 0.3 * (p - 3)), flat=1.0, width=2.2, alpha=0.8)
            if debris: D.fx('debris', 24, 'over', x=hx, y=hy, d=d, n=6 + 3 * (p - 3), speed=0.035 * u, ang=ang, spread=28, pal=pal, size=0.8, g=0.003 * u)
            for k_ in range(5 + 2 * (p - 3)):                                         # traits dans le sens du coup
                a_ = math.radians(ang + (k_ - 2.5) * 9)
                D.fx('streak', 4, 'over', delay=1, x=hx + math.cos(a_) * hv * 0.2, y=hy + math.sin(a_) * hv * 0.2, d=d,
                     x2=hx + math.cos(a_) * hv * (0.8 + 0.12 * k_), y2=hy + math.sin(a_) * hv * (0.8 + 0.12 * k_), w=2.2, scheme='gold', alpha=0.9)
        if p >= 4:
            D.fx('lines_r', 6, 'screen', delay=2, x=hx, y=hy, n=60, inner=0.3, alpha=0.7, fadeout=4)
        a_, d_ = WT[p]['shake']
        cam.shake(a_, d_)
        if p == 2: cam.punch(0.07)

    def snd_hit(p, metal=True, bois=False, at=None, f=None):
        """couches d'un contact (vrais enregistrements) proportionnelles au poids, calées sur l'image d'impact"""
        coup = max(2, p)
        sfx(pick({1: 'combat/coups/coup_leger_fouette', 2: 'combat/coups/coup_poing_moyen', 3: 'combat/coups/coup_poing_lourd',
                  4: 'combat/coups/coup_poing_tres_lourd'}[p]), 0.7 + 0.08 * p, at=at, f=f, coup=coup)
        if metal:
            sfx(pick({1: 'combat/metal/metal_leger', 2: 'combat/metal/metal_clank', 3: 'combat/metal/metal_masse',
                      4: 'combat/metal/metal_tres_lourd'}[p] if p != 4 else 'puissance/metal/metal_impact_lourd'), 0.45 + 0.12 * p, at=at, f=f, coup=coup)
        if bois: sfx(pick('combat/sol/fracas_bois'), 0.5 + 0.1 * p, at=at, f=f)
        if p >= 3:
            sfx(pick('combat/whoosh/whoosh_lourd'), 0.55, at=at, f=(f or D.f) - 3)
            sfx(pick('puissance/debris/retombee_debris'), 0.35 + 0.1 * p, at=at, f=f)

    # ================================================================== OBJETS SOULEVÉS (émis une image à la fois)
    OBJ = []
    PH = [0]

    def obj(name, rest, flt=None, t_lift=None, lift=18, glow=1.0, col=CYAN, size=1.0, bob=2.6, wob=6.0, spin=0.0, flip=None):
        PH[0] += 1
        o = dict(name=name, rest=tuple(rest), flt=tuple(flt) if flt else tuple(rest), t_lift=t_lift, lift=lift, glow=glow, col=col,
                 size=size, bob=bob, wob=wob, ph=PH[0] * 1.37, spin=spin, flip=flip, t_on=-10 ** 9, t_off=10 ** 9)
        OBJ.append(o)
        return o

    def obj_at(o, f):
        """(x, y, d, rot, glow, col) de l'objet à l'image f (ou None : détruit / pas encore là)"""
        if f < o['t_on'] or f >= o['t_off']: return None
        rx, ry, rd, rr = o['rest']
        fx_, fy, fd, fr = o['flt']
        g = 0.0
        x, y, d, r = rx, ry, rd, rr
        if o['t_lift'] is not None and f >= o['t_lift']:
            u = ease(min(1.0, (f - o['t_lift']) / max(1, o['lift'])), 'out3')
            x = rx + (fx_ - rx) * u; y = ry + (fy - ry) * u; d = rd + (fd - rd) * u; r = rr + (fr - rr) * u
            y += u * o['bob'] * math.sin(f * 0.085 + o['ph'])
            r += u * o['wob'] * math.sin(f * 0.055 + o['ph'] * 2.1) + o['spin'] * u * (f - o['t_lift'])
            g = u * o['glow']
        col = o['col']
        th = o.get('throw')
        if th is not None and f >= th['t0']:
            if f >= th['t1']:
                if th.get('stay') is None: return None
                x, y, d, r = th['stay']; g = 0.0
            else:
                u = ease((f - th['t0']) / max(1, th['t1'] - th['t0']), th.get('e', 'in'))
                x0, y0, d0, r0 = th['p0']; x1, y1, d1 = th['to']
                x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u; d = d0 + (d1 - d0) * u
                r = r0 + th.get('spin', 0.0) * (f - th['t0'])
                g = th.get('glow', o['glow']); col = th.get('col', col)
        dr = o.get('drop')
        if dr is not None and f >= dr['t0']:
            x0, y0, d0, r0 = dr['p0']
            t = f - dr['t0']
            yy = y0 - 0.5 * 1.9 * t * t
            floor = dr['floor']
            if yy <= floor:
                tb = math.sqrt(2 * (y0 - floor) / 1.9)
                tt = t - tb
                yy = floor + max(0.0, 3.0 * tt - 0.5 * 1.9 * tt * tt) if tt < 3.2 else floor
                r = dr['r1']
            else:
                r = r0 + (dr['r1'] - r0) * min(1.0, t / max(1.0, math.sqrt(2 * max(1.0, y0 - floor) / 1.9)))
            x = x0 + dr.get('vx', 0.0) * min(t, 12); y = yy; d = d0; g = 0.0
        return (x, y, d, r, g, col)

    def throw(o, t0, t1, to, spin=0.0, stay=None, e='in', glow=None, col=None):
        p = obj_at(o, t0)
        if p is None: p = (o['rest'][0], o['rest'][1], o['rest'][2], o['rest'][3], 0, CYAN)
        o['throw'] = dict(t0=t0, t1=t1, p0=p[:4], to=to, spin=spin, stay=stay, e=e)
        if glow is not None: o['throw']['glow'] = glow
        if col is not None: o['throw']['col'] = col

    def drop(o, t0, vx=0.0):
        p = obj_at(o, t0)
        if p is None: return
        x, y, d, r = p[:4]
        hh = {'feuille': 0.4, 'pupitre': 2.0, 'chaise': 2.0, 'pile': 8.0, 'cartable': 6.0, 'boule': 3.0}.get(o['name'], 3.0)
        r1 = 90.0 if o['name'].startswith('casier') else (0.0 if o['name'] in ('pile', 'cartable') else (180.0 if o['name'] == 'feuille' else 8.0))
        if o['name'] in ('pupitre', 'chaise'): r1 = (-1) ** (len(OBJ) % 2) * 12.0
        o['drop'] = dict(t0=t0, p0=(x, y, d, r), floor=hh if not o['name'].startswith('casier') else 3.0, r1=r1, vx=vx)

    def to_axe(x, y, d, base_d=18.0, x_off=-37.0):
        """profil du couloir -> vue dans l'axe depuis la porte vitrée (Ink au premier plan, Metallix au fond, un peu décalé
        pour qu'on le voie par-dessus l'épaule d'Ink)"""
        return (x_off + (d - 10.0) * 1.1 + (x - X_I) * 0.28, y, base_d + (x - X_I))

    def emit_task():
        while True:
            f = D.f
            vue = ST['view']
            if ST['objs_on'] and vue in ('couloir', 'couloir_axe'):
                lst = []
                for o in OBJ:
                    p = obj_at(o, f)
                    if p is None: continue
                    x, y, d, r, g, col = p
                    if vue == 'couloir_axe':
                        if ST['map'] is None: continue
                        x, y, d = ST['map'](x, y, d)
                        if d < -30: continue
                    if ST['dmin'] is not None and d < ST['dmin']: continue
                    flip = 1.0 if o['flip'] is None else math.cos(f * o['flip'] + o['ph'])
                    lst.append((o['name'], x, y, d, r, g, col, o['size'], flip if abs(flip) > 0.08 else 0.08))
                # derrière le plan des persos -> sous les persos ('under') ; devant -> par-dessus ('over')
                dsplit = 20.0 if vue == 'couloir_axe' else 2.0
                lu = [o_ for o_ in lst if o_[3] > dsplit]; lo = [o_ for o_ in lst if o_[3] <= dsplit]
                if lu: D.fx('s07_objets', 1, 'under', objs=lu, vue=vue, lum='lune')
                if lo: D.fx('s07_objets', 1, 'over', objs=lo, vue=vue, lum='lune')
            for fl in ST['flux']:
                p = dict(fl); p['f'] = f
                pts = p.pop('pts', None)
                if pts:
                    (x0, y0), (x1, y1) = pts()
                    p.update(x=x0, y=y0, x2=x1, y2=y1)
                D.fx('s07_flux', 1, p.pop('layer', 'over'), **p)
            if ST['diss'] is not None:
                p = dict(ST['diss']); p['f0'] = f
                if ST['view'] == 'couloir_axe' and ST['map'] is not None:
                    x_, y_, d_ = ST['map'](p['x'], p['y'], 0.0)
                    p.update(x=x_, y=y_, d=d_)
                D.fx('s07_dissout', 1, p.pop('layer', 'over'), **p)
            sp = ST['spear']
            if sp is not None:
                e_ = D.fx('spear_px', 1, 'over', **sp)
                e_['t0'] = f - 24; e_['dur'] = 25                     # âge 24 : la lance est déjà formée (pas de pixels de formation)
            yield 1

    # ================================================================== A. LA LANCE (cour, façade)
    def sec_lance():
        phrase('A. la lance déviée')
        set_view('facade')
        show(E, HN, DK, L, SA, M)
        for a_ in (E, HN, DK, L, SA): S.rim(a_, **kit.RIM_CHAUD)
        S.rim(I, **kit.RIM_CHAUD)
        M.x = 175.0; M.y = 44.0; M.d = F_D; M.face = -1; M.pose('vol_griffes'); M.air = True
        S.eyes(M, 0.9, dur=60); S.core(M, 0.8, dur=60)
        f0 = D.f
        F_HIT = f0 + 30                                   # la lance touche le champ d'Ink
        tip_end = (-6.0, 15.0)                            # point d'arrêt (devant la paume d'Ink, à x -12)
        src = (M.x - 12.0, M.y + 18.0)

        def lance_go():
            n = F_HIT - D.f
            ang = math.degrees(math.atan2(tip_end[1] - src[1], tip_end[0] - src[0]))
            for i in range(n + 1):
                u = i / max(1, n)
                tx = src[0] + (tip_end[0] - src[0]) * u; ty = src[1] + (tip_end[1] - src[1]) * u
                ln = 26.0
                hx = tx - math.cos(math.radians(ang)) * ln; hy = ty - math.sin(math.radians(ang)) * ln
                ST['spear'] = dict(x=hx, y=hy, ang=ang, len=ln, w=1.9, px=M.sh.scale, form=1, scheme='chaos', glow=1.0, d=F_D)
                yield 1
        now(lance_go(), 'fx')
        sfx(pick('puissance/teleportation/teleport_whoosh'), 0.55, f=f0 + 4)
        sfx('puissance/electricite/arc_continu_01', 0.3, dur=1.2, fi=0.05, fo=0.3)
        # A1 : TGP Evan, la lumière rouge de la lance grandit sur lui
        E.x = -34.0; E.d = F_D; E.face = 1
        gp(E, 26.0, sx=0.40, tete=0.30, hc=16, push=1.06, dur=14, label='A1 TGP Evan, la lance arrive', roll=-3)
        D.kit['plan'] = 'action'

        def red_on_evan():
            for i in range(14):
                E.add = (0, int(8 + 4 * i), int(30 + 9 * i)); yield 1
            E.add = None
        now(red_on_evan(), 'fx')
        yield 13
        # A2 : PM : la lance file, Ink tombe de la fenêtre devant Evan
        show(E, HN, DK, L, SA, M, I)
        I.x = -12.0; I.y = 62.0; I.d = F_D; I.face = 1; I.play('tombe', fps=10, loop='loop'); I.air = True
        cut('A2 PM Ink tombe devant Evan', 40.0, cam.cyg(6.2) + 8, 6.2, hc=14, roll=-2)
        cam.to(16, 'lin', zmul=1.06, cx=28.0)
        path(I, [(D.f, -12.0, 62.0), (D.f + 8, -12.0, 0.0)], e='in')
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.5, f=D.f + 3, at=I)
        yield 8
        I.y = 0.0; I.air = False; I.pose('accroupi_regarde_en_bas')
        dust(I.x - 6, 0, 'dust_s', d=F_D, vx=-0.4, layer='under', dur=12); dust(I.x + 6, 0, 'dust_s', d=F_D, vx=0.4, flip=True, layer='under', dur=12)
        sfx(pick('combat/pas/atterrissage_beton'), 0.7, at=I)
        yield 2
        I.pose('psychokinese_aura', k=0)
        yield 2
        I.pose('psychokinese_aura', k=1)
        S.rim(I, **RIM_CYAN)
        D.fx('flare', 8, 'over', x=lead(I)[0], y=lead(I)[1], d=F_D, size=60, scheme='cyan')
        sfx(pick('puissance/charge/aura'), 0.35, dur=0.6, fo=0.2, at=I)
        yield from til(F_HIT)
        # A3 : CONTACT (lourd) : la lance contre le champ d'Ink — coupe x2 + 1 image blanche
        hx, hy = tip_end
        cut('A3 TGP la lance contre la paume', hx - 5.0, hy + 2.0, 30.0, hc=12, roll=4)
        white(1)
        record('ink', 'lance', 3, 'il arrête la lance copiée d\'une main (champ psychique)', kind='parade')
        D.fx('ring', 14, 'over', x=hx, y=hy, d=F_D, r0=1.0, r1=14.0, flat=1.0, color=CYAN, width=1.6, alpha=0.95)
        D.fx('orb', 16, 'under', x=hx, y=hy, d=F_D, r=7.0, scheme='cyan', alpha=0.7)
        hitfx(hx, hy, 3, 'red', 180.0, hv=32.0, d=F_D, debris=False)
        emitter(16, 2, lambda i: D.fx('sparks', 10, 'over', x=hx, y=hy, d=F_D, n=6, speed=0.03 * U(), scheme='red' if i % 4 else 'cyan',
                                        ang=150.0 + (i % 5) * 14, spread=40, g=0.002 * U()))
        emitter(16, 3, lambda i: D.fx('bolt', 3, 'over', x=hx, y=hy, d=F_D, r=8.0, n=2, scheme='cyan', alpha=0.9))
        tint(I, 'CC')
        freeze(7)
        sfx(pick('combat/parades/parade_lourde'), 0.95, coup=3)
        sfx(pick('puissance/electricite/decharge_tesla'), 0.7, coup=3)
        sfx(pick('puissance/electricite/arc_electrique'), 0.55)
        sfx('combat/metal/metal_impact_01', 0.5, coup=3)
        ST['spear']['x'] += 0.0
        cam.to(14, 'lin', zmul=1.08)
        yield 14
        # A4 : PM : il balaie : la lance pivote et file dans le mur
        cut('A4 PM Ink dévie la lance', -40.0, cam.cyg(5.4) + 10, 5.4, hc=22, roll=-3)
        I.pose('poussee_psychique', k=0)
        D.fx('smear', 5, 'over', x=I.x + 8, y=I.y + 20, d=F_D, r=16.0, w=5.0, a0=-40, a1=70, scheme='cyan', face=1)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.7, at=I)
        wall = (30.0, 92.0)                       # haut dans la façade, à droite d'Ink : loin de la bande (à gauche)
        f1 = D.f

        def deflect():
            # la lance pivote autour de la paume (sa queue reste à hauteur de main, jamais sous le sol) puis file dans le mur
            a_w = math.degrees(math.atan2(wall[1] - tip_end[1], wall[0] - tip_end[0]))
            x0 = tip_end[0] + math.cos(math.radians(a_w)) * 26.0; y0 = tip_end[1] + math.sin(math.radians(a_w)) * 26.0
            for i in range(1, 7):
                u = ease(i / 6, 'in')
                tx = x0 + (wall[0] - x0) * u; ty = y0 + (wall[1] - y0) * u
                a_ = math.degrees(math.atan2(wall[1] - y0, wall[0] - x0))
                hx_ = tx - math.cos(math.radians(a_)) * 26.0; hy_ = ty - math.sin(math.radians(a_)) * 26.0
                ST['spear'] = dict(x=hx_, y=hy_, ang=a_, len=26.0, w=1.9, px=M.sh.scale, form=1, scheme='chaos', glow=1.0, d=F_D)
                ln_ = min(30.0, math.hypot(tx - x0, ty - y0) + 4.0)          # traînée = chemin parcouru (pas sous le sol)
                D.fx('streak', 4, 'over', x=hx_, y=hy_, x2=hx_ + math.cos(math.radians(a_ + 180)) * ln_, y2=hy_ + math.sin(math.radians(a_ + 180)) * ln_,
                     d=F_D, w=3.0, scheme='red', alpha=0.7)
                yield 1
            ST['spear'] = None
        now(deflect(), 'fx')
        cam.to(6, 'in', cx=6.0, cy=cam.cyg(5.4) + 34)
        yield 1
        I.pose('poussee_psychique', k=1)
        yield 5
        # A5 : l'explosion dans le mur (coup final de la lance : pas d'image blanche, trop tôt après A3 : flash orange)
        cut('A5 PL explosion dans le mur', -50.0, cam.cyg(4.0) + 30, 4.0, hc=30)
        record('lance', 'mur', 4, 'la lance déviée explose dans la façade (rien n\'est copié)', kind='explosion')
        wx, wy = wall
        decal('facade', 'mur_cratere', wx, wy, 26.0)
        D.fx('flash', 3, 'screen', color=(120, 190, 255), alpha=0.55, curve='out')
        D.fx('puff', 16, 'over', x=wx, y=wy - 6, d=F_D, kind='fire_xl', scale=1.1)
        for i, (ox, oy, dl) in enumerate([(-16, 4, 2), (15, -2, 3), (2, 16, 4), (-8, -10, 5)]):
            D.fx('puff', 12, 'over', x=wx + ox, y=wy + oy, d=F_D, kind='fire_m', scale=1.2, delay=dl, flip=i % 2 == 0)
        D.fx('hit', 8, 'over', x=wx, y=wy, d=F_D, r=26.0, scheme='fire', ang=60.0, streaks=16)
        D.fx('debris', 40, 'over', x=wx, y=wy, d=F_D, n=26, speed=7.0, ang=-90.0, spread=150, pal='rock', size=1.1)
        D.fx('sparks', 20, 'over', x=wx, y=wy, d=F_D, n=30, speed=6.0, scheme='white', ang=-60, spread=170, g=0.25)
        D.fx('ring', 16, 'under', x=wx, y=wy, d=F_D, r0=6.0, r1=90.0, flat=1.0, width=3.0, alpha=0.7)
        D.fx('lines_r', 6, 'screen', delay=1, x=wx, y=wy, n=60, inner=0.3, alpha=0.6, fadeout=4)
        de.feuilles(D, 70, wx + 20, 20, -10, n=14, souffle=3.2, vent=0.8, chute=0.25, lumiere='crepuscule', vue='facade', taille=1.2)
        cam.shake(160, 15)
        cam.to(12, 'out', zmul=0.70)
        for a_ in (E, HN, DK, L, SA):
            a_.jit = 1.5
        sfx(pick('puissance/explosions/explosion_enorme'), 1.0, coup=4)
        sfx(pick('puissance/debris/effondrement_beton'), 0.7)
        sfx(pick('puissance/verre/verre_brise'), 0.6, f=D.f + 2)
        sfx(pick('puissance/grondements/grondement_sol'), 0.5, dur=2.0, fo=0.8)
        for k_ in range(8):                                                  # mur de poussière qui retombe et roule sur eux (les cache)
            D.fx('puff', 40, 'over', delay=2 + k_ * 2, x=wx + 10 - k_ * 30, y=6 + 10 * (k_ % 3), d=F_D - 2, kind='dust_xl', scale=1.4,
                 vx=-0.3 - 0.12 * k_, alpha=0.75, flip=k_ % 2 == 0)
        smoke_to(S, 0.36, 16)
        yield 10
        I.pose('main_tendue_aura')
        for a_ in (E, HN, DK, L, SA): a_.jit = 0.0
        yield 14
        # A6 : dans la poussière, les yeux rouges de Metallix balaient : il ne voit plus rien
        show(M)
        M.x = 120.0; M.y = 36.0; M.pose('vol_tete_basse'); M.face = -1
        S.eyes(M, 1.0, dur=40, streak=0.6); S.core(M, 0.9, dur=40)
        gp(M, 30.0, sx=0.55, tete=0.30, hc=12, push=1.05, dur=22, label='A6 TGP Metallix aveuglé par la poussière', kind='action')
        sfx(pick('tech/scan/balayage_radio'), 0.4, at=M)
        sfx('tech/servos/servo_moyen_45deg', 0.35, at=M, f=D.f + 6)
        handheld(22, amp=3.0, seed=4)
        yield 22
        # A7 : GP Ink dans la poussière, la main cyan : « Courez. »
        show(I, E, HN)
        smoke_to(S, 0.22, 24)
        I.pose('main_tendue_aura'); I.face = 1
        gp(I, 30.0, sx=0.62, tete=0.14, hc=18, push=1.05, dur=44, label='A7 GP Ink : Courez.')
        I.face = 1
        D.fx('flare', 20, 'over', x=lead(I)[0], y=lead(I)[1], d=0.0, size=50, scheme='cyan')
        yield 4
        yield line('ink', 'Courez.', x=560, maxw=900)
        sfx(pick('combat/pas/course_beton'), 0.45, at=-60)
        yield 4

    # ================================================================== B. LA FUITE (couloir)
    RUN = {}

    def sec_fuite():
        phrase('B. la fuite dans le couloir')
        smoke_to(S, 0.0, 1)
        for a_ in (E, HN, DK, L, SA, K, A, I): S.rim(a_, **RIM_LUNE); a_.d = 0.0; a_.add = None
        S.rim(M, **RIM_M)
        # la bande traverse le couloir de droite à gauche (vers l'aile archivée)
        V = -7.6
        x0s = dict(hanane=576.0, evan=598.0, sasaki=622.0, luna=644.0, darky=670.0, erzo=698.0, ashura=726.0, ink=756.0)
        acts = dict(hanane=HN, evan=E, sasaki=SA, luna=L, darky=DK, erzo=K, ashura=A, ink=I)
        anims = dict(hanane=('court', 16), evan=('avance_tire_par_la_main_rapide', 16), sasaki=('vol_en_avant', 16), luna=('court', 14),
                     darky=('court', 13), erzo=('court_vite', 16), ashura=('court', 24), ink=('court', 15))
        for k_, a_ in acts.items():
            a_.x = x0s[k_]; a_.y = 0.0; a_.face = -1; a_.air = False; a_.d = {'sasaki': 6.0, 'luna': 14.0, 'darky': 22.0, 'erzo': 8.0, 'ashura': 18.0}.get(k_, 0.0)
            a_.play(anims[k_][0], fps=anims[k_][1], loop='loop')
        SA.y = 20.0; SA.air = True
        RUN['t0'] = D.f
        RUN['tasks'] = [run_x(a_, V, 200) for k_, a_ in acts.items() if k_ != 'ink']
        RUN['tasks'].append(run_x(I, V, 150))
        show(E, HN, DK, L, SA, K, A, I)
        sfx('tech/alarmes/alarme_evacuation_01', 0.28, dur=5.0, fi=0.2)
        sfx('tech/alarmes/alarme_evacuation_02', 0.24, f=D.f + 150, dur=5.0)
        sfx(pick('combat/pas/course_beton'), 0.55)
        sfx(pick('combat/pas/course_beton'), 0.5, f=D.f + 22)
        # B1 : PL, panoramique filé avec eux
        z = 3.7
        cut('B1 PL la bande fuit (panoramique)', 680.0, cam.cyg(z) + 18, z, hc=34, view='couloir')
        cam.to(20, 'lin', cx=680.0 + V * 20)
        D.fx('lines_d', 20, 'screen', ang=0.0, n=26, speed=60, len=260, thick=2.0, alpha=0.30, fadein=2)
        yield 20
        # B2 : PM : Hanane tire Evan par la main
        cut('B2 PM Hanane tire Evan', HN.x + 14.0, cam.cyg(7.5) + 12, 7.5, hc=24, roll=2)
        cam.follow(HN, E, z=7.5, sp=0.6, sz=0.3, offx=8.0, offy=12.0)
        yield 14
        # B2b : Ashura se téléporte en tête de la bande (vitesse)
        cut('B2b PM Ashura se téléporte', A.x - 36.0, cam.cyg(6.5) + 14, 6.5, hc=24, roll=-2)
        cam.follow(A, z=6.5, sp=0.5, sz=0.3, offx=-34.0, offy=14.0)
        yield 4
        S.tele(A, A.x - 74.0, snd=False)
        D.fx('flare', 6, 'over', x=A.x, y=A.y + 16, d=A.d, size=40, scheme='gold')
        sfx(pick('puissance/teleportation/teleport_whoosh'), 0.5, at=A)
        yield 12
        # B3 : la fenêtre explose : Metallix entre en volant derrière eux
        show(E, HN, DK, L, SA, K, A, I, M)
        wx = 850.0
        M.x = wx; M.y = 70.0; M.d = 58.0; M.face = -1; M.pose('fonce_en_vol', k=0); M.air = True
        S.eyes(M, 1.0, dur=200); S.core(M, 0.7, dur=200)
        thr = S.thrusters(M, 220, power=1.4, size=0.45); thr['keep'] = True; RUN['thr'] = thr
        cut('B3 PM contre-plongée : Metallix crève la fenêtre', wx - 30.0, cam.cyg(5.0) + 30, 5.0, hc=8, roll=-5)
        path(M, [(D.f, wx, 70.0, 58.0), (D.f + 8, wx - 60.0, 22.0, 0.0)], e='out')
        D.fx('sparks', 20, 'over', x=wx, y=70.0, d=58.0, n=34, speed=5.0, scheme='white', ang=200.0, spread=80, g=0.2)
        D.fx('debris', 30, 'over', x=wx, y=70.0, d=40.0, n=18, speed=5.0, ang=210.0, spread=70, pal='metal', size=0.8)
        D.fx('flash', 2, 'screen', color=(255, 220, 200), alpha=0.35, curve='out')
        cam.shake(40, 8)
        sfx(pick('puissance/verre/verre_fracas'), 0.95)
        sfx('tech/propulseurs/reacteur_decollage_01', 0.55, dur=1.2, fo=0.4, at=M)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.6, at=M)
        sfx(pick('puissance/verre/eclats_retombent'), 0.45, f=D.f + 8)
        yield 8
        M.pose('fonce_en_vol', k=1)
        RUN['m'] = run_x(M, -12.0, 52)
        yield 6
        # B4 : PM, Ink court, ses yeux s'allument (il entend)
        I.play('court_aura_legere', fps=15, loop='loop')
        cut('B4 PM Ink court, les yeux cyan', I.x - 10.0, cam.cyg(7.0) + 14, 7.0, hc=22, roll=-2)
        cam.follow(I, z=7.0, sp=0.7, sz=0.3, offx=-14.0, offy=14.0)
        sfx(pick('puissance/charge/aura'), 0.3, dur=0.5, fo=0.2, at=I)
        yield 10
        # B5-B7 : rafale d'objets lancés derrière lui ; Metallix les pulvérise ; la porte de casier le renvoie
        phrase('B5 rafale d\'objets')
        TL['combat'].append(dict(debut=D.f, nom='poursuite'))

        def obj_hit(o, p, pose_m, note, bois=True, pal='rock'):
            """l'objet arrive sur le bord avant de Metallix (pose de frappe) : contact"""
            M.pose(pose_m)
            fxp, fyp = front(M, 0.62)
            return fxp, fyp

        # B5 : un pupitre se soulève et file sur lui : coup de poing qui le pulvérise (moyen)
        cut('B5 PM Metallix fonce, le pupitre arrive', M.x - 30.0, cam.cyg(5.6) + 16, 5.6, hc=20, roll=3)
        cam.follow(M, z=5.6, sp=0.55, sz=0.3, offx=-30.0, offy=16.0)
        D.fx('lines_d', 30, 'screen', ang=180.0, n=20, speed=70, len=240, thick=2.0, alpha=0.28)
        t_hit = D.f + 8
        o1 = obj('pupitre', (M.x - 95.0, 2.0, 0.0, 0.0), flt=(M.x - 95.0, 26.0, 0.0, 15.0), t_lift=D.f, lift=4)
        o1['t_on'] = D.f
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.5, f=D.f + 4)
        yield 4
        M.pose('coup_de_poing_vole')
        fxp, fyp = front(M, 0.62)
        throw(o1, D.f, t_hit, (fxp - 10.0 - 12.0 * (t_hit - D.f), fyp, 0.0), spin=-9.0)
        yield from til(t_hit)
        fxp, fyp = front(M, 0.62)
        record('metallix', 'pupitre', 2, 'il pulvérise le pupitre d\'un coup de poing')
        hitfx(fxp, fyp, 2, 'white', 180.0, hv=36.0)
        D.fx('debris', 26, 'over', x=fxp, y=fyp, n=12, speed=0.04 * U(), ang=200.0, spread=60, pal='rock', size=1.0, g=0.003 * U())
        dust(fxp, fyp, 'dust_m', vx=-0.8)
        freeze(4)
        snd_hit(2, metal=True, bois=True, at=M)
        yield 5
        M.pose('fonce_en_vol', k=1)
        yield 3
        # B6 : une chaise : coup de genou (moyen)
        t_hit = D.f + 7
        o2 = obj('chaise', (M.x - 80.0, 30.0, -6.0, 0.0), flt=(M.x - 80.0, 30.0, -6.0, -20.0), t_lift=D.f, lift=2)
        o2['t_on'] = D.f
        cut('B6 PM la chaise : genou', M.x - 26.0, cam.cyg(6.4) + 18, 6.4, hc=26, roll=-4)
        cam.follow(M, z=6.4, sp=0.55, sz=0.3, offx=-26.0, offy=18.0)
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.5, f=D.f + 3)
        yield 3
        M.pose('genou_leve_bras_arme')
        fxp, fyp = front(M, 0.40)
        throw(o2, D.f, t_hit, (fxp - 8.0 - 12.0 * (t_hit - D.f), fyp, 0.0), spin=14.0)
        yield from til(t_hit)
        fxp, fyp = front(M, 0.40)
        record('metallix', 'chaise', 2, 'coup de genou : la chaise vole en éclats')
        hitfx(fxp, fyp, 2, 'white', 190.0, hv=36.0)
        D.fx('debris', 24, 'over', x=fxp, y=fyp, n=10, speed=0.04 * U(), ang=170.0, spread=70, pal='metal', size=0.8, g=0.003 * U())
        freeze(4)
        snd_hit(2, metal=True, bois=True, at=M)
        yield 5
        M.pose('fonce_en_vol', k=1)
        yield 2
        # B7 : une porte de casier arrachée le frappe en pleine tête (lourd) : il est renvoyé en arrière
        o3 = obj('casier_r', (M.x - 70.0, 36.0, 56.0, 0.0), t_lift=None, glow=1.0)
        o3['t_on'] = D.f
        cut('B7a PM la porte de casier s\'arrache', M.x - 40.0, cam.cyg(5.0) + 22, 5.0, hc=26, roll=2)
        cam.to(8, 'in', zmul=1.25, cx=M.x - 60.0)                    # la caméra pousse (anticipation)
        sfx(pick('puissance/metal/metal_tordu'), 0.7)
        t_hit = D.f + 6
        fxp, fyp = front(M, 0.70)
        o3['flt'] = (M.x - 70.0, 40.0, 40.0, -30.0); o3['t_lift'] = D.f; o3['lift'] = 2
        throw(o3, D.f + 2, t_hit, (fxp - 6.0 - 12.0 * (t_hit - D.f), fyp, 0.0), spin=-16.0, glow=1.0)
        yield from til(t_hit)
        # coupe x2 sur l'impact (pas d'image blanche : on la garde pour le gel)
        RUN['m'].alive = False
        fxp, fyp = front(M, 0.70)
        cut('B7b TGP la porte en pleine tête', fxp + 6.0, fyp + 1.0, 13.0, hc=16, roll=-6)
        record('ink', 'metallix', 3, 'la porte de casier le frappe en pleine tête : renvoyé en arrière')
        hitfx(fxp, fyp, 3, 'cyan', 0.0, hv=36.0, pal='metal', halo_at=(M.x, M.y + 18))
        D.fx('debris', 30, 'over', x=fxp, y=fyp, n=14, speed=0.05 * U(), ang=10.0, spread=50, pal='metal', size=1.1, g=0.003 * U())
        tint(M, SEQ[3])
        freeze(7)
        snd_hit(3, metal=True, at=M)
        sfx(pick('puissance/metal/metal_fracas'), 0.7, coup=3)
        sfx(pick('voix/metallix/metallix_douleur'), 0.5, f=D.f + 2)
        M.pose('vol_voute'); M.rot = -12.0
        yield 8
        # conséquence : projeté en arrière 1,3 H (la caméra suit), puis il se redresse
        cut('B7c PM projeté en arrière', M.x + 40.0, cam.cyg(5.2) + 18, 5.2, hc=24)
        cam.follow(M, z=5.2, sp=0.5, sz=0.3, offx=10.0, offy=16.0)
        path(M, [(D.f, M.x, M.y), (D.f + 9, M.x + 50.0, M.y + 6.0)], e='out3')
        D.fx('lines_d', 10, 'screen', ang=0.0, n=18, speed=80, len=280, thick=2.0, alpha=0.35)
        emitter(9, 2, lambda i: D.fx('sparks', 10, 'over', x=M.x - 6, y=M.y + 16, n=5, speed=3.0, scheme='gold', ang=180.0, spread=40, g=0.2))
        sfx(pick('combat/whoosh/whoosh_rapide'), 0.5, at=M)
        yield 9
        M.rot = 0.0; M.pose('vol_griffes_regard_noir')
        S.eyes(M, 1.0, dur=40, streak=0.8)
        D.fx('flare', 12, 'over', x=M.x - 4, y=M.y + 30, size=50, scheme='red')
        sfx(pick('tech/servos/servo_gros'), 0.5, at=M)
        sfx('tech/propulseurs/reacteur_vaisseau_grave_01', 0.5, dur=1.4, fi=0.05, fo=0.4, at=M)
        yield 8
        TL['combat'][-1]['fin'] = D.f
        # B8 : dans l'axe, côté Metallix : Ink dérape et se retourne — dos à ses amis, face à Metallix
        phrase('B8 Ink se retourne')
        for t_ in RUN['tasks']: t_.alive = False
        RUN['thr']['dur'] = max(0, D.f - RUN['thr']['t0'])
        show(E, HN, DK, L, SA, K, A, I)
        ST['map'] = None
        # vue dans l'axe vers l'aile archivée : Ink au premier plan, la bande court vers la porte du fond
        I.x = 6.0; I.d = 50.0; I.y = 0.0; I.face = -1; I.play('court_aura_legere', fps=15, loop='loop')
        far = dict(hanane=(-20.0, 470.0), evan=(-8.0, 460.0), sasaki=(18.0, 430.0), luna=(30.0, 380.0), darky=(-34.0, 360.0),
                   erzo=(8.0, 330.0), ashura=(40.0, 300.0))
        for k_, (xx, dd) in far.items():
            a_ = acts[k_]; a_.x = xx; a_.d = dd; a_.face = -1 if xx > 0 else 1
        # ils s'éloignent (vers le fond) : on ne joue pas de course « de face » ; ils glissent vers le fond en image de course
        # (de dos impossible pour tous) -> on les montre petits, qui disparaissent dans la lumière chaude de la porte
        for k_ in far:
            a_ = acts[k_]
            path(a_, [(D.f, a_.x, a_.y, a_.d), (D.f + 30, a_.x * 0.6, a_.y, min(700.0, a_.d + 150.0))])
        cut('B8 axe : Ink dérape et se retourne', 0.0, 46.0, 5.2, hc=38, view='couloir_axe')
        cam.to(28, 'io', zmul=1.12, cy=40.0)
        D.fx('lines_r', 26, 'screen', sx=W / 2, sy=H * 0.45, n=40, inner=0.45, alpha=0.25)
        yield 4
        I.play('court', fps=15, loop='loop')
        path(I, [(D.f, I.x, 0.0, I.d), (D.f + 6, I.x, 0.0, I.d - 8.0)], e='out')
        dust(I.x, 0, 'skid', d=I.d, vx=0.0)
        sfx(pick('combat/chutes/glissade_legere'), 0.55, at=I)
        yield 6
        I.play('se_retourne_main_tendue', fps=10, loop='once'); I.face = -1
        sfx(pick('combat/whoosh/whoosh_tissu'), 0.4, at=I)
        yield 4
        # se_retourne_main_tendue finit en regardant vers nous (Metallix derrière la caméra)
        yield 12

    # ================================================================== C. LE GEL
    def sec_gel():
        phrase('C. le gel')
        TL['combat'].append(dict(debut=D.f, nom='le gel'))
        show(I, M)
        I.x = X_I; I.y = 0.0; I.d = 0.0; I.face = 1
        M.x = X_M + 168.0; M.y = Y_M; M.d = 0.0; M.face = -1; M.pose('fonce_en_vol', k=1); M.air = True; M.rot = 0.0
        # C1 : GP Ink : l'aura monte, le décor s'assombrit
        I.play('psychokinese_aura', fps=0, loop='once'); I.t = 0.0; I._set()
        gp(I, 34.0, sx=0.40, tete=0.16, hc=16, push=1.08, dur=12, label='C1 GP Ink : l\'aura monte', view='couloir')
        D.kit['plan'] = 'action'
        D.fx('shade', 34, 'under', y0=0.0, y1=1.0, amt=0.5, color=(20, 8, 10), fadein=10)
        S.rim(I, **RIM_CYAN)
        sfx(pick('puissance/charge/montee_puissance'), 0.7, dur=1.3, fi=0.05, fo=0.3)
        sfx(pick('puissance/charge/aura'), 0.4, dur=1.4, fo=0.4, at=I)

        def aura_up():
            for k_ in (0, 1, 2):
                I.t = float(k_); I._set(); yield 4
        now(aura_up())
        yield 4
        ex, ey = lead(I)
        D.fx('flare', 10, 'over', x=ex, y=ey, size=70, scheme='cyan')
        yield 8
        # C2 : Metallix fonce sur lui (la caméra pousse)
        z = 6.0
        cut('C2 PM Metallix fonce', M.x - 20.0, cam.cyg(z) + 12, z, hc=14, roll=5)
        cam.to(8, 'in', zmul=1.35)
        mt = run_x(M, -12.0, 14)
        D.fx('lines_r', 8, 'screen', sx=W * 0.42, sy=H * 0.5, n=50, inner=0.35, alpha=0.4)
        sfx(pick('combat/whoosh/dash_ultra_rapide'), 0.6, at=M)
        yield 8
        # C3 : TGP la main d'Ink se ferme
        I.face = 1
        I.play('saisie_psychique_poing', fps=0, loop='once'); I.t = 0.0; I._set()
        ex, ey = lead(I)
        cut('C3 TGP la main se ferme', ex - 2.0, ey + 1.0, 32.0, hc=12, roll=-4)
        cam.to(6, 'lin', zmul=1.06)
        yield 3
        I.t = 1.0; I._set()
        yield 3
        I.t = 2.0; I._set()
        # C4 : CONTACT — coup final : 2 images blanches, il est figé net en plein vol
        mt.alive = False
        M.x = X_M
        cut('C4 PL : figé en plein vol', (X_I + X_M) / 2 + 6.0, cam.cyg(5.2) + 22, 5.2, hc=26)
        white(2)
        MARK['gel'] = D.f
        record('ink', 'metallix', 4, 'IL LE FIGE EN PLEIN VOL (psychokinèse, coup final)', kind='psy')
        mx, my = M.x, M.y + 18.0
        D.fx('ring', 18, 'over', x=mx, y=my, r0=4.0, r1=150.0, flat=1.0, color=CYAN, width=3.0, alpha=0.9)
        D.fx('ring', 22, 'under', x=mx, y=my, delay=3, r0=4.0, r1=230.0, flat=1.0, color=(255, 250, 200), width=2.0, alpha=0.6)
        D.fx('orb', 14, 'under', x=mx, y=my, r=40.0, scheme='cyan', alpha=0.6)
        D.fx('hit', 10, 'over', x=mx, y=my, r=40.0, scheme='cyan', ang=0.0, n=12, streaks=16)
        D.fx('lines_r', 8, 'screen', delay=2, x=mx, y=my, n=70, inner=0.3, alpha=0.7, color=(255, 250, 190), fadeout=5)
        emitter(60, 3, lambda i: D.fx('bolt', 4, 'over', x=M.x, y=M.y + 18, r=26.0, n=3, scheme='cyan', alpha=0.9))
        de.feuilles(D, 80, (X_I + X_M) / 2, 30, 10, n=22, souffle=3.4, vent=0.4, chute=0.08, etendue=(90, 40, 40), lumiere='nuit', vue='couloir', taille=1.0)
        D.fx('debris', 30, 'over', x=mx, y=my, n=16, speed=6.0, ang=0.0, spread=180, pal='dark', size=0.8)
        for k_, xx in enumerate((X_M + 60, X_M + 150, X_I - 70)):
            decal('couloir', 'mur_fissure', xx, 70 + 25 * (k_ % 2), 30.0)
        cam.shake(170, 15)
        cam.to(12, 'out', zmul=0.80)
        M.jit = 2.6
        S.rim(M, **dict(RIM_CYAN, amt=0.8))
        S.eyes(M, 1.0, dur=120)
        sfx(pick('puissance/vent/souffle_puissant'), 0.9, coup=4)
        sfx('puissance/explosions/explosion_seche_proche_01', 0.9, coup=4)
        sfx(pick('puissance/electricite/decharge_tesla'), 0.8, coup=4)
        sfx(pick('puissance/verre/verre_brise'), 0.7, f=D.f + 3)
        sfx(pick('puissance/metal/metal_tordu'), 0.6, f=D.f + 4)
        sfx(pick('puissance/verre/ampoule_eclate'), 0.5, f=D.f + 7)
        sfx(pick('puissance/grondements/grondement_sol'), 0.6, dur=2.5, fo=1.0)
        sfx('puissance/electricite/arc_continu_02', 0.35, f=D.f + 6, dur=9.0, fi=0.3, fo=0.6)
        sfx('tech/propulseurs/reacteur_vaisseau_grave_02', 0.4, f=D.f + 4, dur=10.0, fi=0.2, fo=0.8, at=M)
        ST['flux'] = [dict(pts=lambda: (lead(I), (M.x + 2.0, M.y + 18.0)), scheme='cyan', w=3.4, n=6, alpha=1.0, layer='over')]
        yield 2
        I.pose('main_tendue_aura')
        yield 20
        # C5 : tout se soulève (pupitres, chaises, portes de casier, feuilles) ; il tremble dans la prise
        f_l = D.f - 8
        floaters = [('pupitre', (X_I - 52, 2, 22, 0), (X_I - 52, 72, 22, 14)), ('chaise', (X_I + 8, 2, 36, 0), (X_I + 10, 104, 36, -22)),
                    ('casier_r', (X_I - 18, 36, 57, 0), (X_I - 24, 126, 46, 12)), ('pile', (X_I + 36, 8, -12, 0), (X_I + 40, 56, -12, -8)),
                    ('cartable', (X_I - 82, 6, 4, 0), (X_I - 84, 42, 4, 18)), ('casier_v', (X_M + 44, 36, 57, 0), (X_M + 40, 112, 44, -16)),
                    ('pupitre', (X_M + 12, 2, 30, 0), (X_M + 14, 140, 30, 22)), ('chaise', (X_I - 112, 2, 16, 0), (X_I - 112, 88, 16, 30)),
                    ('casier_m', (X_M + 92, 36, 57, 0), (X_M + 86, 70, 30, 8)), ('pile', (X_I - 140, 8, 26, 0), (X_I - 136, 120, 26, -14))]
        FL.clear()
        for i, (nm, rest, flt) in enumerate(floaters):
            FL.append(obj(nm, rest, flt=flt, t_lift=f_l + 2 * i, lift=22))
        rr = np.random.default_rng(7)
        for i in range(16):
            x_ = X_I - 120 + rr.random() * 240; y_ = 20 + rr.random() * 130; d_ = -20 + rr.random() * 70
            FL.append(obj('feuille', (x_, 0.6, d_, 180.0), flt=(x_, y_, d_, rr.random() * 360), t_lift=f_l + i, lift=26, size=1.3,
                          spin=1.8 * (1 if i % 2 else -1), flip=0.11 + 0.05 * rr.random(), bob=4.0))
        z = 4.3
        cut('C5 PL contre-plongée : tout se soulève', (X_I + X_M) / 2 + 10.0, cam.cyg(z) + 36, z, hc=10, roll=-2)
        cam.to(46, 'lin', zmul=1.10, cy=cam.cy + 6)
        sfx(pick('puissance/metal/metal_tordu'), 0.55)
        sfx(pick('puissance/metal/metal_crissement'), 0.45, f=D.f + 10)
        sfx(pick('ambiance/papier/feuilles_qui_volent'), 0.55)
        sfx(pick('tech/servos/servo_gros'), 0.4, f=D.f + 18, at=M)
        yield 46
        # C6 : TGP Metallix figé : les réacteurs hurlent, il ne bouge pas d'un pixel
        cut('C6 TGP Metallix figé dans la prise', M.x - 2.0, M.y + 22.0, 18.0, hc=12, roll=-5, dmin=3.0)
        S.thrusters(M, 26, power=1.8, size=0.5)
        S.eyes(M, 1.0, dur=26, streak=0.8)
        M.jit = 3.0
        emitter(26, 3, lambda i: D.fx('bolt', 4, 'over', x=M.x, y=M.y + 18, r=22.0, n=2, scheme='cyan', alpha=0.9))
        sfx('tech/propulseurs/reacteur_decollage_01', 0.6, dur=0.9, fo=0.3, at=M)
        sfx(pick('tech/servos/servo_gros'), 0.45, f=D.f + 8, at=M)
        cam.to(26, 'lin', zmul=1.06)
        yield 26
        M.jit = 2.6
        TL['combat'][-1]['fin'] = D.f

    FL = []
    RUNSTOP = [False]

    # ================================================================== D. DIALOGUE
    def sec_dialogue():
        phrase('D. dialogue')
        show(I, M, E, HN)
        E.x = X_DOOR + 40.0; E.y = 0.0; E.d = 0.0; E.face = 1; E.pose('neutre_profil'); E.air = False
        HN.x = X_DOOR + 6.0; HN.y = 0.0; HN.d = 0.0; HN.face = 1; HN.pose('regard_en_coin'); HN.air = False
        # D0 : PL : Ink tient Metallix figé au milieu du couloir ; derrière lui, la bande arrive à l'aile archivée
        show(I, M, E, HN, L, DK, K, SA, A)
        for k_, (a_, xx) in enumerate([(L, -20.0), (DK, -46.0), (K, -70.0), (SA, -8.0), (A, -96.0)]):
            a_.x = X_DOOR + xx; a_.face = -1
            run_x(a_, -7.6, 36)
        z = 3.6
        cut('D0 PL : Ink tient Metallix, la bande à la porte', (X_DOOR + X_M) / 2 + 14.0, cam.cyg(z) + 28, z, hc=30, view='couloir')
        cam.to(36, 'lin', zmul=1.05)
        sfx(pick('combat/pas/course_beton'), 0.4, at=X_DOOR)
        yield 14
        E.pose('choque')
        yield 22
        show(I, M, E, HN)
        # D1 : GP Ink : « Hanane. Emmène-les au premier salon. »
        gp(I, 30.0, sx=0.40, tete=0.14, hc=18, push=1.04, dur=46, label='D1 GP Ink : Hanane.', view='couloir')
        yield 2
        n1 = line('ink', 'Hanane. Emmène-les au premier salon.', x=960, maxw=1600)
        yield 42
        # réaction : Hanane comprend (elle ferme les yeux)
        gp(HN, 30.0, sx=0.36, tete=0.14, hc=18, push=1.03, dur=n1 - 42 + 2, label='D1b GP Hanane comprend')
        HN.pose('yeux_fermes')
        yield n1 - 42 + 2
        # D2 : GP Evan : « J'te laisse pas ! »
        E.pose('proteste_bouche_ouverte')
        gp(E, 30.0, sx=0.34, tete=0.18, hc=18, push=1.05, dur=44, label='D2 GP Evan : J\'te laisse pas !')
        yield 1
        yield line('evan', 'J\'te laisse pas !', pos='cri')
        # D3a : dans l'axe, côté de la porte : Ink de dos, Metallix figé au fond
        ST['map'] = lambda x, y, d: to_axe(x, y, d)
        I.pose('de_dos'); S.rim(I, **RIM_CYAN)
        ix, iy, idd = to_axe(I.x, 0.0, 0.0); mx_, my_, md = to_axe(M.x, M.y, 0.0)
        I.x, I.d = ix, idd; M.x, M.d = mx_, md
        FLX = ST['flux']; ST['flux'] = [dict(pts=lambda: ((I.x + 4.0, I.y + 26.0), (M.x, M.y + 16.0)), scheme='cyan', w=3.0, n=6, alpha=0.9, layer='under')]
        cut('D3a axe : Ink de dos, Metallix figé', ix + 6.0, 46.0, 6.0, hc=34, view='couloir_axe', kind='champ', dmin=10.0)
        cam.to(52, 'lin', zmul=1.05)
        yield 1
        n3 = line('ink', 'Si je lâche, il vous rattrape. J\'ai besoin de mes deux mains.')
        yield 50
        # D3b : TGP Metallix dans la prise : il force (il gagne un pas), Ink serre : choc
        I.x, I.d = X_I, 0.0; M.x, M.d = X_M, 0.0
        ST['flux'] = FLX
        mxx, myy = M.x, M.y + 20.0
        cut('D3b TGP Metallix force la prise', mxx + 2.0, myy + 2.0, 20.0, hc=14, roll=6, view='couloir')
        D.kit['plan'] = 'action'
        cam.to(n3 - 50, 'lin', zmul=1.06)
        sfx('tech/servos/servo_gros2_45deg', 0.5, at=M)
        path(M, [(D.f, M.x, M.y), (D.f + 8, M.x - 3.0, M.y)], e='in')
        sfx('tech/propulseurs/jet_air_comprime_03', 0.5, at=M)
        yield 9
        record('ink', 'metallix', 2, 'Metallix force, Ink serre : il le repousse', kind='psy')
        hitfx(M.x + 2, M.y + 18, 2, 'cyan', 0.0, hv=36.0)
        path(M, [(D.f, M.x, M.y), (D.f + 5, X_M, M.y)], e='out')
        D.fx('bolt', 8, 'over', x=M.x, y=M.y + 18, r=30.0, n=5, scheme='cyan')
        sfx(pick('puissance/electricite/arc_electrique'), 0.7, coup=2)
        sfx(pick('combat/metal/metal_clank'), 0.5, coup=2, at=M)
        M.jit = 3.2
        yield max(1, n3 - 50 - 9)
        M.jit = 2.6
        # D4 : GP Evan : « Ink… »
        E.pose('tend_la_main')
        gp(E, 32.0, sx=0.34, tete=0.18, hc=18, push=1.04, dur=40, label='D4 GP Evan : Ink…')
        yield 1
        yield line('evan', 'Ink…', vol=0.7)
        # D5a : par-dessus l'épaule d'Evan (amorce floue), Ink de dos : « T'es pas tout seul, Evan… »
        ST['map'] = lambda x, y, d: to_axe(x, y, d)
        I.pose('de_dos')
        ix, iy, idd = to_axe(X_I, 0.0, 0.0); mx_, my_, md = to_axe(X_M, Y_M, 0.0)
        I.x, I.d = ix, idd; M.x, M.d = mx_, md
        E.x, E.d = ix - 26.0, -44.0; E.face = 1; E.pose('de_dos')
        ST['flux'] = [dict(pts=lambda: ((I.x + 4.0, I.y + 26.0), (M.x, M.y + 16.0)), scheme='cyan', w=3.0, n=6, alpha=0.9, layer='under')]
        cut('D5a amorce Evan, Ink de dos', ix + 2.0, 44.0, 6.6, hc=34, view='couloir_axe', kind='champ', dmin=10.0)
        cam.to(44, 'lin', zmul=1.04)
        yield 1
        n5 = line('ink', 'T\'es pas tout seul, Evan. Arrête de faire comme si.')
        yield 44
        # D5b : GP Ink, il ne se retourne pas
        I.x, I.d = X_I, 0.0; M.x, M.d = X_M, 0.0; E.x, E.d = X_DOOR + 40.0, 0.0; E.pose('neutre_profil'); E.face = 1
        ST['flux'] = FLX
        I.pose('main_tendue_aura')
        gp(I, 34.0, sx=0.40, tete=0.20, hc=16, push=1.05, dur=n5 - 44 + 4, label='D5b GP Ink ne se retourne pas', view='couloir')
        yield n5 - 44 + 4
        # D6a : GP Metallix, figé dans la prise, la voix qui grésille : « Tu ne tiendras pas. »
        M.pose('fonce_en_vol', k=1)
        gp(M, 30.0, sx=0.62, tete=0.24, hc=14, push=1.04, dur=48, label='D6a GP Metallix figé : Tu ne tiendras pas.')
        M.jit = 2.0
        sfx(pick('tech/servos/servo_gros'), 0.35, at=M)
        yield 1
        nm = line('metallix', 'Tu ne tiendras pas.', x=960, maxw=1700)
        yield nm
        M.jit = 2.6
        # D6b : TGP Ink, la main qui tremble : « J'ai pas besoin de tenir longtemps. »
        I.pose('pleine_puissance')
        gp(I, 36.0, sx=0.40, tete=0.22, hc=14, push=1.05, dur=60, label='D6b TGP Ink : tenir')
        I.jit = 0.8
        yield 1
        n6 = line('ink', 'J\'ai pas besoin de tenir longtemps.')
        yield n6
        I.jit = 0.0
        # D7a : plan à deux : Hanane attrape Evan : « Evan. Maintenant. »
        HN.face = 1; HN.pose('crie_bras_tendu'); E.pose('choque'); E.face = 1
        HN.x = X_DOOR + 6.0; E.x = X_DOOR + 40.0; HN.d = E.d = 0.0
        kit.plan_a_deux(D, HN, E, duree=46, label='D7a Hanane attrape Evan')
        yield 1
        n7a = line('hanane', 'Evan. Maintenant.', pos='haut')
        yield n7a
        # D7b : GP Evan tiré en arrière, la main tendue vers Ink : « INK !!! »
        E.pose('tend_la_main'); E.face = 1
        gp(E, 28.0, sx=0.42, tete=0.18, hc=18, push=1.0, dur=34, label='D7b GP Evan tiré en arrière : INK !!!')
        path(E, [(D.f, E.x, 0.0), (D.f + 30, E.x - 16.0, 0.0)], e='in')
        cam.to(30, 'in', cx=cam.cx - 14.0)
        sfx(pick('combat/chutes/glissade_legere'), 0.4, at=E)
        yield 1
        n7 = line('evan', 'INK !!!', pos='cri')
        yield 30
        # D8 : la porte vitrée se ferme (on est du côté d'Ink : Hanane et Evan derrière la vitre, chacun dans un battant)
        XD = X_DOOR + 6.0
        HN.x = XD - 37.0; E.x = XD + 37.0; HN.face = 1; E.face = 1; HN.y = E.y = 0.0
        show(I, M, E, HN)
        HN.play('pousse', fps=8, loop='once'); E.pose('proteste_bouche_ouverte')
        z = 11.0
        cut('D8 la porte vitrée se ferme', XD, 30.0, z, hc=24, view='couloir', dmin=3.0)
        ST['objs_on'] = False
        di.premier_plan(D, 40, 'couloir', 'lune', objets=[('porte_vitree', XD, -8.0, False, -16.0)])
        cam.to(40, 'lin', zmul=1.05)
        yield 8
        sfx(pick('ambiance/portes/porte_claquement'), 0.9, at=XD)
        cam.shake(14, 5)
        D.fx('sparks', 6, 'over', x=XD, y=60, d=-40, n=4, speed=2.0, scheme='white', ang=-90, spread=90, g=0.1)
        yield max(12, n7 - 31 - 8)
        HN.visible = False
        E.pose('choque')
        yield 12

    # ================================================================== E. À TRAVERS LA VITRE
    def sec_vitre():
        phrase('E. à travers la vitre')
        show(I, M)
        I.x, I.d, I.y = X_I, 0.0, 0.0; M.x, M.d, M.y = X_M, 0.0, Y_M
        # E1 : depuis l'aile archivée, à travers la vitre : Ink de dos, seul, face à Metallix
        ST['map'] = lambda x, y, d: to_axe(x, y, d)
        I.pose('de_dos'); S.rim(I, **RIM_CYAN)
        ix, iy, idd = to_axe(X_I, 0.0, 0.0); mx_, my_, md = to_axe(X_M, Y_M, 0.0)
        I.x, I.d = ix, idd; M.x, M.d = mx_, md
        FLX = ST['flux']
        ST['flux'] = [dict(pts=lambda: ((I.x + 4.0, I.y + 26.0), (M.x, M.y + 16.0)), scheme='cyan', w=3.0, n=6, alpha=0.9, layer='under')]
        ST['objs_on'] = True
        cut('E1 à travers la vitre : Ink de dos, seul', ix + 22.0, 38.0, 10.0, hc=40, view='couloir_axe', dmin=10.0)
        di.premier_plan(D, 40, 'couloir_axe', 'lune', objets=[('porte_vitree', ix + 36.0, -8.0, False, -16.0)])
        cam.to(40, 'lin', zmul=1.05)
        sfx('ambiance/interieur/couloir_hopital_01', 0.25, dur=3.0, fi=0.2, fo=0.6)
        sfx(pick('ambiance/coeur/battement_coeur_unique'), 0.5, f=D.f + 18)
        yield 38
        I.x, I.d = X_I, 0.0; M.x, M.d = X_M, 0.0
        ST['flux'] = FLX
        # ---------------- E2 : seul, il frappe enfin : plafond, sol, mur
        phrase('E2 Ink frappe : plafond, sol, mur')
        TL['combat'].append(dict(debut=D.f, nom='Ink se déchaîne'))
        I.face = 1
        I.play('saisie_psychique_poing', fps=0, loop='once'); I.t = 1.0; I._set()
        gp(I, 34.0, sx=0.38, tete=0.18, hc=14, push=1.08, dur=10, label='E2a GP Ink arme la prise', view='couloir')
        D.kit['plan'] = 'action'
        sfx(pick('puissance/charge/aura'), 0.45, dur=0.5, fo=0.2, at=I)
        yield 6
        I.t = 2.0; I._set()
        yield 4
        # plafond (moyen-lourd)
        z = 3.6
        cut('E2b PL : projeté au plafond', X_M - 10.0, 92.0, z, hc=30, roll=-3)
        I.pose('souleve')
        M.pose('vol_voute'); M.jit = 0.0
        t_hit = D.f + 5
        path(M, [(D.f, X_M, Y_M), (t_hit, X_M + 8.0, CEIL - 40.0)], e='in')
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.7, at=M)
        D.fx('lines_d', 6, 'screen', ang=-90.0, n=16, speed=80, len=200, thick=2.0, alpha=0.3)
        yield 5
        hx, hy = M.x, CEIL - 2.0
        record('ink', 'metallix', 3, 'projeté au plafond')
        hitfx(hx, hy, 3, 'cyan', 90.0, hv=36.0, pal='dark', halo_at=(M.x, M.y + 20))
        D.fx('debris', 40, 'over', x=hx, y=hy, n=18, speed=4.0, ang=-90.0, spread=120, pal='dark', size=1.0, g=0.25)
        D.fx('puff', 24, 'over', x=hx, y=hy - 6, kind='dust_l', scale=0.9, vy=-0.3, alpha=0.8)
        tint(M, SEQ[2])
        freeze(5)
        snd_hit(3, metal=True, at=M)
        sfx(pick('puissance/debris/eboulis_gravats'), 0.6)
        yield 6
        # sol (lourd : conclut la phrase)
        I.pose('crie')
        t_hit = D.f + 4
        path(M, [(D.f, M.x, M.y), (t_hit, M.x + 4.0, 0.0)], e='in')
        cam.to(4, 'in', cy=40.0, zmul=1.15)
        yield 4
        M.pose('atterrit_accroupi')
        hx, hy = M.x, 2.0
        cut('E2c PM : écrasé au sol', M.x + 4.0, cam.cyg(7.4) + 10, 7.4, hc=18, roll=4)
        record('ink', 'metallix', 3, 'écrasé au sol (conclut la phrase)')
        hitfx(hx, hy + 1, 3, 'cyan', -90.0, hv=20.0, pal='dark', halo_at=(M.x, M.y + 14))      # étoile au point de contact (sol) : il reste visible
        decal('couloir', 'crater', M.x, 6.0, 34.0)
        decal('couloir', 'crack', M.x + 14, 4.0, 40.0)
        D.fx('ring', 14, 'under', x=hx, y=0.0, r0=6.0, r1=70.0, flat=0.25, width=3.0, alpha=0.8)
        dust(hx - 14, 0, 'dust_l', vx=-1.0, layer='under', dur=18); dust(hx + 14, 0, 'dust_l', vx=1.0, flip=True, layer='under', dur=18)
        tint(M, SEQ[3])
        freeze(7)
        snd_hit(3, metal=True, at=M)
        sfx('tech/pas_robot/robot_ecrase_sol_01', 0.8, coup=3)
        sfx(pick('combat/sol/sol_craque'), 0.6)
        yield 8
        # rebond (conséquence)
        path(M, [(D.f, M.x, 0.0), (D.f + 5, M.x + 6.0, 9.0), (D.f + 9, M.x + 8.0, 0.0)], e='io')
        M.pose('vol_voute')
        yield 9
        M.pose('accroupi_de_face_main_levee')
        # mur (moyen) : arraché du sol et plaqué contre le mur du fond
        cut('E2d PL : plaqué contre le mur', M.x - 30.0, cam.cyg(4.2) + 28, 4.2, hc=30, roll=-2)
        I.pose('poussee_psychique', k=0)
        D.fx('smear', 5, 'over', x=I.x + 10, y=I.y + 22, r=18.0, w=6.0, a0=-30, a1=50, scheme='cyan', face=1)
        M.pose('vol_griffes')
        t_hit = D.f + 4
        path(M, [(D.f, M.x, 0.0, 0.0), (t_hit, M.x + 12.0, 22.0, 54.0)], e='in')
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.6, at=M)
        yield 4
        I.pose('poussee_psychique', k=1)
        record('ink', 'metallix', 2, 'plaqué contre le mur du fond')
        decal('couloir', 'mur_cratere', M.x, 44.0, 26.0)
        hitfx(M.x, M.y + 20, 2, 'cyan', 90.0, hv=36.0, d=54.0)
        D.fx('debris', 26, 'over', x=M.x, y=M.y + 20, d=50.0, n=12, speed=4.0, ang=-90.0, spread=160, pal='dark', size=0.9, g=0.2)
        tint(M, SEQ[2])
        freeze(4)
        snd_hit(2, metal=True, at=M)
        sfx(pick('combat/chutes/impact_mur'), 0.7, coup=2)
        yield 5
        # il retombe au pied du mur, à genoux
        path(M, [(D.f, M.x, M.y, M.d), (D.f + 6, M.x, 0.0, 30.0)], e='in')
        yield 6
        M.pose('accroupi_de_face_bras_ecartes')
        dust(M.x, 0, 'dust_m', d=30.0, layer='under')
        sfx(pick('combat/chutes/chute_corps_carrelage'), 0.6, at=M)
        # ---------------- rafale d'objets : pupitre, chaise, porte de casier, pile ; puis l'écrasement
        phrase('E2e rafale d\'objets et écrasement')
        tx, ty, td = M.x, M.y + 14.0, M.d
        z = 5.0
        cut('E2e PM : la rafale d\'objets', (I.x + M.x) / 2 + 20.0, cam.cyg(z) + 22, z, hc=22)
        cam.to(48, 'lin', zmul=1.10, cx=M.x - 10.0)
        I.pose('main_tendue_aura')
        seq = [(FL[0], 1, 8, 'rock'), (FL[1], 1, 8, 'metal'), (FL[2], 2, 8, 'metal'), (FL[3], 1, 7, 'rock')]
        for (o, p, gap, pal) in seq:
            t1 = D.f + 5
            throw(o, D.f, t1, (tx - 4.0, ty + (6 if p == 2 else 0), td), spin=(-14.0 if o['name'] != 'pile' else 6.0),
                  stay=(tx + (6 if p == 2 else -8), 3.0 if not o['name'].startswith('casier') else 3.0, td - 4, 90.0 if o['name'].startswith('casier') else 10.0))
            sfx(pick('combat/whoosh/whoosh_rapide'), 0.5, at=M)
            yield 5
            record('ink', 'metallix', p, f'objet lancé : {o["name"]}')
            hitfx(tx - 4, ty, p, 'cyan', 0.0, hv=36.0, d=td)
            D.fx('debris', 18, 'over', x=tx, y=ty, d=td, n=8, speed=3.0, ang=20.0, spread=60, pal=pal, size=0.8, g=0.2)
            tint(M, SEQ[p])
            freeze(WT[p]['hs'])
            snd_hit(p, metal=True, bois=(o['name'] in ('pupitre', 'chaise')), at=M)
            yield gap - 5 + WT[p]['hs'] - 2
        # l'écrasement (lourd) : tout le reste du tas lui tombe dessus — coupe x2 + 1 image blanche
        I.pose('pleine_puissance')
        cam.to(6, 'in', zmul=1.3)                                 # la caméra pousse
        crush = [FL[4], FL[5], FL[6]]
        t1 = D.f + 6
        for j, o in enumerate(crush):
            throw(o, D.f, t1, (tx + (j - 1) * 8.0, ty + 20.0, td), spin=10.0 * (1 if j % 2 else -1),
                  stay=(tx + (j - 1) * 12.0, 4.0 + 6 * j, td - 6, 90.0 if o['name'].startswith('casier') else (-14.0 + 20 * j)))
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.8, at=M)
        yield 6
        cut('E2f TGP : écrasé sous le tas', tx, ty + 6.0, 12.0, hc=16, roll=-5)
        white(1)
        record('ink', 'metallix', 3, 'tout le tas lui tombe dessus (conclut la rafale)')
        hitfx(tx, ty + 8, 3, 'cyan', -90.0, hv=36.0, d=td, pal='rock', halo_at=(tx, ty))
        D.fx('puff', 30, 'over', x=tx, y=ty, d=td, kind='dust_xl', scale=1.0, alpha=0.85)
        D.fx('debris', 40, 'over', x=tx, y=ty + 10, d=td, n=24, speed=5.0, ang=90.0, spread=170, pal='rock', size=1.1, g=0.25)
        tint(M, SEQ[3])
        freeze(8)
        snd_hit(3, metal=True, bois=True, at=M)
        sfx(pick('puissance/metal/metal_fracas'), 0.8, coup=3)
        sfx(pick('puissance/debris/effondrement_beton'), 0.6)
        yield 9
        M.visible = False                                          # il est sous le tas
        cut('E2g PL : la poussière retombe', (I.x + tx) / 2 + 10.0, cam.cyg(4.4) + 24, 4.4, hc=28)
        cam.to(28, 'lin', zmul=1.04)
        D.fx('puff', 40, 'over', x=tx, y=10, d=td, kind='smoke_l', scale=1.0, vy=0.2, alpha=0.55)
        I.pose('souleve'); I.jit = 0.0
        ST['flux'] = []
        sfx(pick('puissance/debris/retombee_pierres'), 0.45)
        sfx('voix/generique/essoufflement_homme_01', 0.4, at=I)
        yield 32
        TL['combat'][-1]['fin'] = D.f
        # ---------------- E3 : la copie
        phrase('E3 DONNÉE COPIÉE : PSYCHOKINÉSIE')
        ST['objs_on'] = False
        M.visible = True
        M.x, M.y, M.d = tx, 0.0, td
        M.pose('accroupi_de_face_bras_ecartes')
        MARK['copie'] = D.f
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        cut('E3 TGP le noyau sous les débris', M.x + M.face * cxc, M.y + cyc + 0.6, 40.0, hc=14, view='couloir')
        cam.to(38, 'lin', zmul=1.07)
        emitter(38, 6, lambda i: cam.shake(4 + i * 0.12, 7))
        S.core(M, 1.0, dur=40)
        before = ['ashura', 'luna', 'evan']; after = before + ['ink']
        roles = lambda c: [(k, 'copie' if k in c else '') for k in COPIES]
        S.scan(38, tint=0.0, copy=dict(label='PSYCHOKINÉSIE', who='ink', t0=4, fill=14, y=0.665), wave=False, gauge=False, radar=False, max_s=2.0,
               roles=lambda i: roles(before) if i < 22 else roles(after), roles_label=lambda i: 'COPIES 3/8' if i < 22 else 'COPIES 4/8', roles_size=100)
        sfx(pick('puissance/charge/montee_puissance'), 0.8, start=0.6, dur=38 / FPS + 0.2, fi=0.05, fo=0.3)
        sfx(pick('puissance/electricite/arc_electrique'), 0.5, f=D.f + 6, at=M)
        sfx('tech/clavier/clavier_rapide_04', 0.16, f=D.f + 8, start=2.2, dur=0.32, fi=0.01, fo=0.06)
        sfx(pick('puissance/electricite/disjoncteur'), 0.45, f=D.f + 22)
        yield 38
        D.post.pop('hud', None)
        # ---------------- E4 : il se relève, rouge ; le tas vole ; il tend la main
        phrase('E4 il se relève')
        I.pose('main_tendue_aura')
        z = 4.6
        cut('E4 PL : le tas explose, il se relève (rouge)', (I.x + tx) / 2 + 12.0, cam.cyg(z) + 22, z, hc=26, roll=3)
        cam.to(30, 'lin', zmul=1.06)
        S.rim(M, **RIM_ROUGE)
        S.core(M, 1.0, dur=200); S.eyes(M, 1.0, dur=200)
        ST['objs_on'] = True
        for j, o in enumerate([FL[0], FL[1], FL[2], FL[3], FL[4], FL[5], FL[6]]):
            o.pop('throw', None)
            o['rest'] = (tx + (j - 3) * 10.0, 4.0, td - 4, 0.0)
            if j < 4:                                   # arrachés par Metallix (rouge) : ils montent autour de lui
                o['flt'] = (X_M + 4 + 15 * j, 48 + 16 * (j % 2), -8 + 9 * j, (-1) ** j * 16.0); o['col'] = RED
            else:                                       # Ink garde les siens (cyan), en bouclier devant lui
                o['flt'] = (X_I - 40 + 22 * (j - 4), 66 + 14 * (j % 2), -10 + 10 * (j - 4), (-1) ** j * 12.0); o['col'] = CYAN
            o['t_lift'] = D.f; o['lift'] = 16
        D.fx('ring', 16, 'over', x=tx, y=14.0, d=td, r0=4.0, r1=90.0, flat=1.0, color=RED, width=3.0, alpha=0.9)
        D.fx('debris', 30, 'over', x=tx, y=10.0, d=td, n=20, speed=5.0, ang=90.0, spread=170, pal='dark', size=1.0, g=0.2)
        cam.shake(40, 8)
        sfx(pick('puissance/explosions/explosion_moyenne'), 0.7, coup=3)
        sfx(pick('puissance/debris/retombee_debris'), 0.5, f=D.f + 6)
        path(M, [(D.f, tx, 0.0, td), (D.f + 12, X_M + 6.0, 0.0, 0.0)], e='io')
        yield 4
        M.pose('accroupi_de_face_main_levee')
        yield 8
        M.pose('main_tendue_tete_haute'); M.face = -1; M.jit = 0.0
        sfx('tech/servos/servo_gros2_90deg', 0.5, at=M)
        yield 14
        # ---------------- E4b : il retourne le pouvoir copié contre Ink : les débris rouges filent sur lui ; Ink les dévie
        phrase('E4b riposte : Metallix renvoie les débris')
        TL['combat'].append(dict(debut=D.f, nom='riposte de Metallix'))
        I.pose('main_tendue_aura'); I.y = 0.0
        z = 5.6
        cut('E4b PM : Metallix lance les débris (rouge)', (I.x + M.x) / 2 + 4.0, cam.cyg(z) + 24, z, hc=20, roll=-3)
        cam.to(40, 'lin', zmul=1.08)
        sfx(pick('puissance/charge/montee_puissance'), 0.4, dur=0.5, fo=0.2)
        yield 4
        shots = [(FL[0], 1, 105.0, 'rock', 10.0, 'revers'), (FL[1], 1, -75.0, 'metal', 7.0, 'main'), (FL[2], 3, 180.0, 'metal', 6.0, 'main')]
        for (o, p, ang_out, pal, half, geste) in shots:
            if geste == 'revers':
                M.play('revers_main_ouverte_trois_quarts', fps=0, loop='once'); M.t = 1.0; M._set()
            else:
                M.pose('main_tendue_tete_haute')
            D.fx('flare', 6, 'over', x=lead(M)[0], y=lead(M)[1], size=40, scheme='red')
            bx, by = lead(I)
            bx += 9.0
            n_fly = 5
            if p == 3: cam.to(n_fly, 'in', zmul=1.22)                     # anticipation : la caméra pousse
            throw(o, D.f, D.f + n_fly, (bx + half, by, 0.0), spin=-20.0 if p < 3 else 14.0, glow=1.0, col=RED)
            sfx(pick('combat/whoosh/whoosh_rapide' if p < 3 else 'combat/whoosh/whoosh_lourd'), 0.6, at=M)
            I.pose('poussee_psychique', k=0)
            yield n_fly
            if p == 3:
                cut('E4c TGP la porte de casier contre la barrière', bx + 4.0, by + 2.0, 16.0, hc=14, roll=6)
                white(1)
            I.pose('poussee_psychique', k=1)
            record('metallix', 'ink', p, f'riposte : {o["name"]} renvoyé sur Ink (il le dévie)', kind='parade')
            D.fx('ring', 8, 'over', x=bx, y=by, r0=2.0, r1=10.0 + 5 * p, flat=0.35, color=CYAN, width=2.0, alpha=0.95)
            hitfx(bx + 2, by, p, 'red', ang_out, hv=34.0, pal=pal, halo_at=(I.x, I.y + 16))
            D.fx('debris', 22, 'over', x=bx + 4, y=by, n=10 + 4 * p, speed=4.0, ang=ang_out, spread=50, pal=pal, size=0.9, g=0.2)
            tint(I, 'C' if p < 3 else 'CWCC')
            freeze(WT[p]['hs'])
            sfx(pick('combat/parades/parade_lourde' if p >= 3 else 'combat/parades/parade_garde'), 0.8, coup=max(2, p))
            snd_hit(p, metal=(pal == 'metal'), bois=(o['name'] in ('pupitre', 'chaise')), at=I)
            yield WT[p]['hs'] + (3 if p < 3 else 1)
        # conséquence : Ink repoussé d'un corps, les pieds labourent le sol
        z = 6.4
        cut('E4d PM : Ink repoussé, il glisse', I.x - 4.0, cam.cyg(z) + 16, z, hc=20)
        I.pose('crie')
        path(I, [(D.f, I.x, 0.0), (D.f + 9, I.x - 22.0, 0.0)], e='out3')
        S.dusty(I, 10, every=2, k='skid', back=6)
        D.fx('lines_d', 8, 'screen', ang=180.0, n=16, speed=70, len=220, thick=2.0, alpha=0.3)
        sfx(pick('combat/chutes/glissade_pierre'), 0.6, at=I)
        sfx(pick('voix/combat_hommes/coup_recu_homme'), 0.4, at=I)
        yield 10
        I.pose('main_tendue_aura')                     # respiration : il se redresse, la main de nouveau tendue
        sfx('voix/generique/essoufflement_homme_01', 0.3, at=I, dur=0.8, fo=0.3)
        yield 10
        TL['combat'][-1]['fin'] = D.f
        # ---------------- E5 : le bras de fer, cyan contre rouge
        phrase('E5 bras de fer')
        TL['combat'].append(dict(debut=D.f, nom='bras de fer'))
        CL = dict(u=0.5)
        PX = dict(i=I.x, m=M.x)
        I.pose('main_tendue_aura')

        def pts_c():
            (ax_, ay_), (bx_, by_) = lead(I), lead(M)
            return (ax_, ay_), (bx_, by_), (ax_ + (bx_ - ax_) * CL['u'], ay_ + (by_ - ay_) * CL['u'])

        ST['flux'] = [dict(pts=lambda: (pts_c()[0], pts_c()[2]), scheme='cyan', w=3.6, n=6, alpha=1.0, layer='over'),
                      dict(pts=lambda: (pts_c()[1], pts_c()[2]), scheme='red', w=3.6, n=6, alpha=1.0, layer='over', clash=4.0)]
        sfx('puissance/electricite/arc_continu_01', 0.45, dur=4.0, fi=0.1, fo=0.4)
        sfx('tech/lasers/soudure_arc_continu_01', 0.3, dur=4.0, fi=0.2, fo=0.4)

        def clash(u_to, p, label, view_fn):
            view_fn()
            def g():
                u0 = CL['u']
                for i in range(1, 5):
                    CL['u'] = u0 + (u_to - u0) * ease(i / 4, 'out'); yield 1
            now(g(), 'fx')
            (_, _), (_, _), (cx_, cy_) = pts_c()
            record('ink' if u_to > 0.5 else 'metallix', 'metallix' if u_to > 0.5 else 'ink', p, label, kind='bras_de_fer')
            D.fx('hit', 5, 'over', x=cx_, y=cy_, r=14.0, scheme='white', ang=0.0 if u_to > 0.5 else 180.0, n=10, streaks=8)
            D.fx('sparks', 12, 'over', x=cx_, y=cy_, n=14, speed=4.0, scheme='cyan' if u_to > 0.5 else 'red', ang=-90, spread=170, g=0.2)
            D.fx('bolt', 6, 'over', x=cx_, y=cy_, r=16.0, n=4, scheme='cyan' if u_to > 0.5 else 'red')
            cam.shake(*WT[p]['shake']); cam.punch(0.05)
            freeze(WT[p]['hs'])
            sfx(pick('puissance/electricite/decharge_tesla'), 0.75, coup=p)
            sfx(pick('combat/parades/parade_sourde'), 0.6, coup=p)

        def v_pm():
            z_ = 6.0
            cut('E5 PM bras de fer', (I.x + M.x) / 2 + 2.0, cam.cyg(z_) + 18, z_, hc=18, roll=-2, view='couloir')
            D.kit['plan'] = 'action'

        def v_vitre():
            ST['map'] = lambda x, y, d: to_axe(x, y, d)
            I.pose('de_dos'); S.rim(I, **RIM_CYAN)
            PX['i'], PX['m'] = I.x, M.x
            ix_, _, id_ = to_axe(I.x, 0.0, 0.0); mx2, _, md2 = to_axe(M.x, 0.0, 0.0)
            I.x, I.d = ix_, id_; M.x, M.d = mx2, md2
            cut('E5 à travers la vitre : de dos, cyan contre rouge', ix_ + 22.0, 38.0, 10.0, hc=36, view='couloir_axe', dmin=10.0)
            di.premier_plan(D, 30, 'couloir_axe', 'lune', objets=[('porte_vitree', ix_ + 38.0, -8.0, False, -16.0)])

        def back_profile():
            I.x, I.d = PX['i'], 0.0; M.x, M.d = PX['m'], 0.0; I.pose('main_tendue_aura')

        v_pm()
        yield 10
        clash(0.68, 2, 'Ink pousse : le choc recule vers Metallix', lambda: None)
        yield 12
        clash(0.42, 2, 'Metallix repousse', lambda: None)
        I.pose('pleine_puissance')
        yield 10
        clash(0.62, 2, 'Ink regagne', v_vitre)
        yield 22
        back_profile()
        I.pose('pleine_puissance')
        gp(I, 34.0, sx=0.40, tete=0.20, hc=14, push=1.06, dur=16, label='E5 GP Ink serre les dents')
        D.kit['plan'] = 'action'
        I.jit = 1.0
        clash(0.52, 2, 'les deux forces se bloquent', lambda: None)
        yield 16
        I.jit = 0.0
        back_profile()
        hx_, hy_ = lead(M)
        cut('E5 TGP la main de Metallix avance', hx_ - 6.0, hy_, 24.0, hc=12, roll=5, view='couloir')
        clash(0.30, 2, 'Metallix gagne du terrain', lambda: None)
        yield 12
        # Ink recule, les pieds glissent (poussière)
        I.pose('pleine_puissance'); I.jit = 1.4
        z = 7.0
        cut('E5 PM : Ink glisse en arrière', I.x + 10.0, cam.cyg(z) + 14, z, hc=18)
        path(I, [(D.f, I.x, 0.0), (D.f + 10, I.x - 8.0, 0.0)], e='out')
        S.dusty(I, 10, every=2, k='skid', back=6)
        sfx(pick('combat/chutes/glissade_legere'), 0.55, at=I)
        def g_u():
            u0 = CL['u']
            for i in range(1, 11):
                CL['u'] = u0 + (0.14 - u0) * ease(i / 10, 'in'); yield 1
        now(g_u(), 'fx')
        yield 12
        # la rupture (lourd) : le courant cyan casse, Ink est arraché du sol
        phrase('E5b la rupture')
        cut('E5b PL : la prise d\'Ink casse', (I.x + M.x) / 2, cam.cyg(4.8) + 26, 4.8, hc=26, roll=-4)
        (ax_, ay_), _, (cx_, cy_) = pts_c()
        record('metallix', 'ink', 3, 'la prise d\'Ink casse : le rouge l\'emporte')
        hitfx(ax_ + 4, ay_, 3, 'red', 180.0, hv=32.0, halo_at=(I.x, I.y + 16))
        ST['flux'] = [dict(pts=lambda: (lead(M), (I.x + 2.0, I.y + 22.0)), scheme='red', w=3.8, n=7, alpha=1.0, layer='over')]
        tint(I, SEQ[3])
        freeze(7)
        sfx(pick('puissance/electricite/court_circuit'), 0.8, coup=3)
        sfx(pick('combat/coups/coup_poing_lourd'), 0.7, coup=3)
        sfx(pick('voix/combat_hommes/douleur_homme'), 0.45, f=D.f + 2, at=I)
        yield 8
        TL['combat'][-1]['fin'] = D.f
        # ---------------- E6 : Metallix le soulève avec son propre pouvoir : « Tu aurais dû courir. »
        phrase('E6 il le soulève')
        I.pose('levitation_calme'); I.air = True; I.jit = 1.2
        S.rim(I, **dict(RIM_ROUGE, amt=0.7))
        path(I, [(D.f, I.x, 0.0), (D.f + 14, I.x + 4.0, 24.0)], e='out')
        M.pose('main_tendue_tete_haute')
        z = 5.0
        cut('E6 PM contre-plongée : Ink soulevé', (I.x + M.x) / 2, cam.cyg(z) + 34, z, hc=6, roll=3)
        cam.to(50, 'lin', zmul=1.06)
        emitter(50, 4, lambda i: D.fx('bolt', 4, 'over', x=I.x, y=I.y + 16, r=20.0, n=2, scheme='red', alpha=0.8))
        sfx(pick('tech/servos/servo_gros'), 0.4, at=M)
        sfx(pick('puissance/charge/descente_puissance'), 0.35, dur=1.5, fo=0.5)
        yield 14
        gp(M, 30.0, sx=0.62, tete=0.20, hc=12, push=1.04, dur=40, label='E6b GP Metallix : Tu aurais dû courir.')
        yield 1
        yield line('metallix', 'Tu aurais dû courir.', x=960, maxw=1700)
        # ---------------- E7 : RÔLE FONDATEUR : RETIRÉ — sa lueur s'éteint, tout ce qui flottait s'écrase
        phrase('E7 rôle retiré, tout retombe')
        show(I, M)
        I.y, I.d = 24.0, 0.0
        z = 4.2
        cut('E7 PL : RÔLE FONDATEUR : RETIRÉ', (I.x + M.x) / 2 - 6.0, cam.cyg(z) + 28, z, hc=28)
        S.notify('ink', 'RÔLE FONDATEUR : RETIRÉ', dur=96, role='fondateur', title='Ink', slot=0)
        sfx(pick('tech/bips/acces_refuse_buzzer'), 0.6)
        yield 6
        f_drop = D.f
        MARK['retire'] = D.f
        ST['flux'] = [dict(pts=lambda: (lead(M), (I.x + 2.0, I.y + 18.0)), scheme='red', w=3.0, n=5, alpha=0.9, layer='over')]
        S.rim(I, **dict(RIM_ROUGE, amt=0.6))
        for o in FL:
            if obj_at(o, D.f) is not None and o.get('drop') is None: drop(o, D.f)
        record('ink', 'sol', 3, 'sa lueur s\'éteint : tout ce qui flottait s\'écrase d\'un coup', kind='chute')
        cam.shake(60, 8)
        sfx(pick('tech/machines/disjoncteur_coupure'), 0.7)
        sfx(pick('puissance/charge/descente_puissance'), 0.5, dur=1.2, fo=0.4)
        sfx(pick('puissance/metal/metal_fracas'), 0.85, f=D.f + 9, coup=3)
        sfx(pick('combat/sol/fracas_bois'), 0.7, f=D.f + 10)
        sfx(pick('combat/metal/metal_chute'), 0.6, f=D.f + 12)
        sfx(pick('ambiance/papier/feuilles_qui_volent'), 0.5, f=D.f + 4)
        yield 9
        dust(X_I - 40, 0, 'dust_l', vx=-0.6, layer='under', dur=20); dust(X_I + 30, 0, 'dust_l', vx=0.6, flip=True, layer='under', dur=20)
        dust(X_M + 40, 0, 'dust_m', vx=0.8, layer='under', dur=18)
        cam.shake(60, 8)
        yield 18
        # il le lâche : Ink retombe, un genou à terre
        ST['flux'] = []
        S.rim(I, **RIM_LUNE)
        path(I, [(D.f, I.x, I.y), (D.f + 6, I.x, 0.0)], e='in')
        I.pose('tombe'); I.jit = 0.0
        M.pose('neutre')
        yield 6
        I.pose('genou_a_terre'); I.air = False
        dust(I.x, 0, 'dust_m', layer='under')
        record('ink', 'sol', 1, 'il retombe, un genou à terre', kind='chute')
        cam.shake(15, 4)
        sfx(pick('combat/chutes/chute_corps_carrelage'), 0.7, at=I)
        yield 10
        # ---------------- E8 : « Ils sont loin. »
        gp(I, 32.0, sx=0.40, tete=0.30, hc=12, push=1.04, dur=50, label='E8 GP Ink à genoux : Ils sont loin.')
        yield 6
        yield line('ink', 'Ils sont loin.', vol=0.75)
        yield 4
        # ---------------- E9 : le rayon de bannissement, à bout portant
        phrase('E9 le ban')
        TL['combat'].append(dict(debut=D.f, nom='le ban'))
        M.x = I.x + 30.0; M.face = -1; M.y = 0.0; M.d = 0.0
        M.play('tir_canon_bras', fps=0, loop='once'); M.t = 0.0; M._set()
        z = 8.0
        cut('E9a PM : il pose le canon sur lui', (I.x + M.x) / 2 + 2.0, cam.cyg(z) + 16, z, hc=12, roll=-3, dmin=3.0)
        cam.to(24, 'in', zmul=1.25)
        D.fx('shade', 60, 'under', y0=0.0, y1=1.0, amt=0.55, color=(10, 6, 30), fadein=16)
        sfx(pick('tech/servos/moteur_electrique_bras'), 0.55, at=M)
        def canon():
            for k_ in (1, 2):
                yield 4
                M.t = float(k_); M._set()
        now(canon())
        yield 9
        hx, hy = lead(M)
        emitter(16, 2, lambda i: D.fx('orb', 3, 'over', x=lead(M)[0], y=lead(M)[1], r=2.0 + i * 0.35, scheme='red', alpha=0.9))
        sfx(pick('puissance/charge/montee_puissance'), 0.7, dur=0.7, fo=0.1)
        sfx('tech/lasers/grand_ressort_tension_01', 0.4, dur=0.6, fo=0.1, at=M)
        yield 4
        hx, hy = lead(M)
        cut('E9b TGP Ink lève les yeux vers le canon', I.x + 6.0, I.y + 22.0, 26.0, hc=10, roll=4, dmin=3.0)
        cam.to(12, 'lin', zmul=1.05)
        yield 12
        # tir : 2 images blanches, la musique coupée net
        M.t = 3.0; M._set()
        hx, hy = lead(M)
        z = 5.4
        cut('E9c PM : le rayon rouge', (I.x + M.x) / 2, cam.cyg(z) + 16, z, hc=14, dmin=3.0)
        white(2)
        MARK['ban'] = D.f
        record('metallix', 'ink', 4, 'rayon de bannissement à bout portant (la musique coupe)', kind='ban')
        ang = math.degrees(math.atan2((I.y + 20) - hy, I.x - hx))
        D.fx('beam', 26, 'over', x=hx, y=hy, ang=ang, ln=80.0, w=5.0, grow=2, scheme='red', fade=8)
        D.fx('hit', 10, 'over', x=I.x + 4, y=I.y + 18, r=34.0, scheme='red', ang=180.0, n=12, streaks=16)
        D.fx('lines_r', 8, 'screen', delay=2, x=I.x, y=I.y + 18, n=70, inner=0.3, alpha=0.75, color=(200, 200, 255), fadeout=5)
        D.fx('ring', 16, 'over', x=I.x, y=I.y + 18, r0=4.0, r1=80.0, flat=1.0, color=RED, width=3.0, alpha=0.9)
        D.fx('orb', 22, 'under', x=I.x, y=I.y + 18, r=30.0, scheme='red', alpha=0.6)
        I.sil = (60, 40, 230)
        cam.shake(190, 15)
        cam.to(12, 'out', zmul=0.70)
        sfx(pick('tech/lasers/decharge_electrique_hp'), 0.9, coup=4)
        sfx('puissance/explosions/explosion_seche_proche_01', 0.8, coup=4)
        sfx(pick('puissance/electricite/court_circuit'), 0.7)
        sfx('puissance/teleportation/magie_resonance_01', 0.75, f=D.f + 4, dur=9.0, fo=3.0)
        yield 14
        TL['combat'][-1]['fin'] = D.f
        # ---------------- E10 : il part en pixels gris ; la liste des membres ; le poing d'Evan
        phrase('E10 pixels gris')
        I.sil = None
        f_d = D.f
        ST['diss'] = dict(key='ink', gk=I.gk, faces=I.faces, x=I.x, y=0.0, face=I.face,
                          keys=[(f_d - 1, 0.0), (f_d + 20, 0.10), (f_d + 70, 0.55), (f_d + 120, 1.0)],
                          life=46.0, rise=0.42, drift=-0.10, glitch=0.5, shadow=0.35, glow=0.35, desat=0.0, layer='over')
        I.visible = False
        gp(I, 30.0, sx=0.40, tete=0.30, hc=12, push=1.05, dur=36, label='E10a GP : les premiers pixels gris')
        I.visible = False
        sfx(pick('puissance/teleportation/magie_scintille'), 0.5, at=I.x)
        sfx(pick('tech/glitch/interference_hf'), 0.25, dur=1.5, fo=0.6)
        yield 36
        # à travers la vitre (point de vue d'Evan) : la silhouette qui s'efface, la liste des membres
        ST['map'] = lambda x, y, d: to_axe(x, y, d)
        ix_, _, id_ = to_axe(I.x, 0.0, 0.0); mx2, _, md2 = to_axe(M.x, 0.0, 0.0)
        M.x, M.d = mx2, md2; M.pose('neutre')
        cut('E10b à travers la vitre : il s\'efface', ix_ + 26.0, 38.0, 9.0, hc=36, view='couloir_axe', dmin=10.0)
        di.premier_plan(D, 88, 'couloir_axe', 'lune', objets=[('porte_vitree', ix_ + 36.0, -8.0, False, -16.0)])
        cam.to(88, 'lin', zmul=1.04)
        ST['diss']['desat'] = 0.6
        mem = S.members(8, dur=88)
        lst = D.ui('s07_liste', 88, t_gris=14, t_parti=52, t_msg=30)
        yield 16
        sfx(pick('tech/notifications/ding_instrument_grave'), 0.55)
        yield 14
        sfx(pick('tech/bips/erreur_instrument'), 0.4)
        yield 22
        S.members_set(mem, 7)
        sfx(pick('puissance/teleportation/magie_scintille'), 0.4)
        yield 36
        # E11 : GP Evan derrière la vitre, le poing contre le verre (pas un mot)
        phrase('E11 le poing d\'Evan')
        show(EA)
        ST['diss'] = None
        ST['map'] = None
        EA.x = X_DOOR + 10.0; EA.y = 0.0; EA.d = 0.0; EA.face = 1; EA.pose('colere_poing')
        S.rim(EA, **RIM_LUNE)
        z = 17.0
        top = kit.bbox(EA)[3]
        XD = EA.x - 37.0                                # Evan dans le battant droit de la porte vitrée
        cut('E11 GP Evan, le poing contre la vitre', EA.x - 12.0, top - (0.5 - 0.20) * H / z, z, hc=16, view='couloir', kind='gros',
            alarm=True, dmin=3.0)
        D.kit['cadre'] = EA
        ST['objs_on'] = False
        di.premier_plan(D, 112, 'couloir', 'lune', objets=[('porte_vitree', XD, -8.0, False, -16.0)])
        cam.to(112, 'lin', zmul=1.06)
        D.fx('motes', 112, 'over', n=26, kind='dust', size=1.6, alpha=0.55, cols=[(200, 200, 205), (170, 170, 175)], wind=(0.3, 1.0))
        yield 10
        sfx(pick('ambiance/portes/porte_frapper'), 0.8, at=EA)
        cam.shake(8, 4)
        yield 40
        # second coup, plus fort : la vitre se fêle sous son poing (la rage), puis plus rien
        fx_, fy_ = lead(EA)
        D.fx('ring', 8, 'over', x=fx_ + 2.0, y=fy_, d=-8.0, r0=0.5, r1=7.0, flat=1.0, color=(255, 255, 255), width=1.2, alpha=0.8)
        D.fx('hit', 4, 'over', x=fx_ + 2.0, y=fy_, d=-8.0, r=5.0, scheme='white', ang=0.0, n=8, streaks=10)
        D.fx('sparks', 10, 'over', x=fx_ + 2.0, y=fy_, d=-8.0, n=6, speed=1.2, scheme='white', ang=-90, spread=160, g=0.08)
        cam.shake(22, 6)
        sfx(pick('ambiance/portes/porte_frapper'), 0.9, at=EA)
        sfx(pick('puissance/verre/glace_craque'), 0.7, at=EA)
        yield 62

    # ================================================================== MAIN
    def main():
        now(emit_task(), 'fx')
        yield from sec_lance()
        yield from sec_fuite()
        yield from sec_gel()
        yield from sec_dialogue()
        yield from sec_vitre()
        MARK['fin'] = D.f
        yield D.N

    D.run(main())
    # durée réelle : on coupe le Director à la fin de la dernière action
    n = MARK.get('fin', D.N)
    if n < D.N:
        D.frames = D.frames[:n]; D.N = n
    # musique : la montée du morceau arrive sur le rayon ; coupée net au ban
    fb = MARK.get('ban', n - 200)
    debut = MUSIC_BAN_S - fb / FPS
    kit.musique(D, MUSIC, debut_s=debut, db=0.0, fondu_in=1.2, fondu_out=0.05,
                cles=[(0, -3), (MARK.get('gel', 300), -3), (MARK.get('gel', 300) + 30, 0), (fb - 1, 1.5), (fb, -80)])
    rythme(D)
    return D


def rythme(D):
    """mesures de rythme (timeline) : contacts/s, coupes/min, plans, phrases de combat"""
    tl = D.kit['tl']
    n = D.N
    dur = n / FPS
    imp = tl['impacts']; cps = tl['coupes']
    m = dict(duree_s=round(dur, 2), contacts=len(imp), contacts_par_s=round(len(imp) / dur, 3), coupes=len(cps),
             coupes_par_min=round(len(cps) / dur * 60, 1), plan_moyen_s=round(dur / max(1, len(cps)), 2),
             repliques=len(tl['repliques']), images_blanches=len(tl['images_blanches']))
    comb = []
    for c in tl.get('combat', []):
        a, b = c['debut'], c.get('fin', c['debut'] + 30)
        k = sum(1 for i in imp if a <= i['image'] < b)
        nc = sum(1 for c_ in cps if a <= c_['image'] < b)
        comb.append(dict(nom=c['nom'], debut_s=round(a / FPS, 2), duree_s=round((b - a) / FPS, 2), contacts=k,
                         contacts_par_s=round(k / max(0.1, (b - a) / FPS), 2), coupes_par_min=round(nc / max(0.1, (b - a) / FPS) * 60, 1)))
    m['combat'] = comb
    tot_c = sum(c['contacts'] for c in comb); tot_d = sum(c['duree_s'] for c in comb)
    m['combat_total'] = dict(duree_s=round(tot_d, 2), contacts=tot_c, contacts_par_s=round(tot_c / max(0.1, tot_d), 2))
    # dialogue : trous entre répliques
    rs = sorted(tl['repliques'], key=lambda r: r['image'])
    m['trous_repliques_images'] = [rs[i + 1]['image'] - rs[i]['fin_image'] for i in range(len(rs) - 1)]
    tl['rythme'] = m
    print('  rythme :', {k: v for k, v in m.items() if k not in ('combat',)})
    for c in comb: print('   ', c)
    return m


if __name__ == '__main__':
    kit.run(build, NOM, fondu=(0, 14), titre='Scène 7 — De dos')
