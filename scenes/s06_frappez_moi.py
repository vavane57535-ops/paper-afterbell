"""SCÈNE 6 « Frappez-moi » (6:40 -> 9:00 dans la structure) — refaite EN ENTIER avec le rythme exigé par l'utilisateur
(« c'est lent, on se fait chier, les chorégraphies manquent de testostérone » ; « on doit sentir la puissance des coups, les
projections, la rapidité »).

  python3 -I scenes/s06_frappez_moi.py            construit, mixe, rend out/film/s06.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s06_frappez_moi.py build      construction + timeline + crédits (+ mesures de rythme)
  python3 -I scenes/s06_frappez_moi.py png [f …] images de contrôle pleine taille (out/film/s06_controle/) + planche

Déroulé (fiche §4 sc. 6 + story/scene_essai.md pour la fin) :
  #général (« Frappez-moi. ») -> ASHURA : rafales de téléportations (chaos control), Metallix pare, encaisse, contre-attaque ;
  la lance du chaos entre dans son torse (DONNÉE COPIÉE : LANCE DU CHAOS) ; il en renvoie cinq ; Ashura traverse la fenêtre et
  s'écrase dans la cour -> LUNA : combo enflammé, échanges, tornade de feu ; il en sort en marchant (DONNÉE COPIÉE : FEU) et lui
  renvoie SON feu (« …C'est mon feu. ») -> ERZO : « Suivant. » / NÉGLIGEABLE / rafale de force pure, le dernier direct le fait
  glisser… « AUCUNE DONNÉE » ; revers, pilier ; « J'suis même pas assez dans le combat… » -> EVAN : duel de vitesse (rafale,
  esquives éclair, blitz en cercle, tirs du canon esquivés, spin dash contre la garde, homing attacks en chaîne), encastré
  dans la tour ; « VAS-Y EVAN, DÉFONCE-LE !!! » ; DONNÉE COPIÉE : VITESSE DU PROPRIÉTAIRE ; écran partagé ; le combo de
  Metallix avec SES coups ; « Merci pour la vitesse. » ; Ink : « Il copie ce qui le touche. Un par un. » ; la lance -> noir.

Chaque coup suit la recette de son poids (analysis/ref_combat.md §2.3) : léger / moyen / lourd / final (anticipation, arrêt
sur image, secousse, étoile, nuage, halo, traits dans le sens du coup, recul ou projection suivie par la caméra, son
proportionnel). Musique : « Space Boss Battle Theme (Orbital Colossus) », Matthew Pablo, CC-BY 3.0 (163,98 BPM) à partir du
temps 48 du morceau (17,60 s) : la relance (temps 64) tombe sur le premier coup d'Ashura ; les coups sont posés sur la grille.
"""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop as _bd  # noqa: F401  (ordre d'import : décors école puis intérieurs, comme dans les processus de rendu)
from engine import kit, decor_ecole as de, decor_interieurs as di, ui
from engine.director import FPS, ease
from engine.camera import Cam
from engine.gfx import W, H

NOM = 's06'
MUSIC = 'assets/music/libres/05_bataille_epique/orbital_colossus_space_boss_battle.mp3'
BPM = 163.98
PER = 60.0 / BPM
PB = PER * FPS                       # 10,977 images par temps
B_P1 = 24.0                          # temps du film du 1er coup d'Ashura = la relance (temps 64 du morceau)
MO = 0.040 + (64 - B_P1) * PER       # début du passage utilisé (temps 40 du morceau, 14,68 s)


def F(b):
    """temps b du film (b = 0 au début ; .5 = croche) -> image"""
    return int(round(b * PB))


B_END = 311.0                        # coupe au noir (réglé pour un plan d'amorce de ~24 images avant la ruée)
F_NOIR = F(B_END)
N = F_NOIR + 24                      # + 0,8 s de noir

# ------------------------------------------------------------------------------------------- géographie
# #général (vue 'general', soir assombri) : Metallix sorti de la télé à gauche du centre, la bande à droite (vers la porte),
# étagée en profondeur ; le combat part vers la GAUCHE (fenêtres x -480…-200, mur du fond d 150).
G_M = -40.0
G_GANG = dict(ashura=(40.0, 0.0), luna=(92.0, 46.0), erzo=(128.0, 30.0), evan=(165.0, 58.0), darky=(212.0, 80.0),
              hanane=(252.0, 66.0), ink=(292.0, 96.0), sasaki=(338.0, 108.0))
# la cour (vue 'cour', crépuscule) — plan-masque de la scène d'essai : préau à GAUCHE (piliers -200, -345, -490…)
X_MET = 45.0
X_LUNA, D_LUNA = -15.0, 160.0
X_ASH, D_ASH = -338.0, 0.0
X_DARKY, D_DARKY = -290.0, 70.0
X_HAN, D_HAN = -410.0, 90.0
X_ERZO = -72.0
X_EVAN, D_EVAN = -125.0, 80.0
X_PIL = -200.0
X_SAS, D_SAS = -470.0, 20.0
TOUR_MX = 30.0

GRADE_INT = dict(sat=1.18, con=1.32, mul=(0.86, 0.82, 0.86), curve=0.45, pivot=0.5, shadows=(12, 0, 2), highlights=(-8, 8, 16))
LIGHT = (232, 216, 226)
RIM_CHAUD = kit.RIM_CHAUD
RIM_M = dict(color='#cfe6ff', amt=0.85, light=(1.0, 0.7), width=1, halo=0.4)
COPIES = ['evan', 'ink', 'ashura', 'luna', 'erzo', 'hanane', 'sasaki', 'darky']


def build():
    D, S = kit.scene(images=N, vue='cour', lumiere='crepuscule')
    cam = D.cam
    TL = D.kit['tl']
    TL.update(scene=6, titre='Frappez-moi', plans=[], esquives=[], images_blanches=[], images_nb=[], inserts_rec=[], phrases=[])
    E = kit.acteur(D, 'evan', X_EVAN, face=1, pose='neutre_profil')
    K = kit.acteur(D, 'erzo', X_ERZO, face=1, pose='neutre_garde_profil')
    M = kit.acteur(D, 'metallix', X_MET, face=-1, pose='neutre', contour=False)
    L = kit.acteur(D, 'luna', X_LUNA, face=1, pose='en_garde')
    A = kit.acteur(D, 'ashura', X_ASH, face=1, pose='garde_prete')
    DK = kit.acteur(D, 'darky', X_DARKY, face=1, pose='poings_leves_dents_serrees')
    I = kit.acteur(D, 'ink', 0.0, face=1, pose='bras_croises')
    HN = kit.acteur(D, 'hanane', X_HAN, face=1, pose='neutre_poings_sur_hanches')
    SA = kit.acteur(D, 'sasaki', X_SAS, face=1, pose='accroupi_attentif')
    ALL = [E, K, M, L, A, DK, I, HN, SA]
    BY = {a.char: a for a in ALL}
    M.z = 1
    S.rim(M, **RIM_M)
    for a in ALL: a.visible = False
    S.define_move(E, 'coup_de_pied_visage', anim='coup_de_pied_haut', contact=2, fps=15, overlap=3.0)

    # ================================================================== OUTILS (repris de scenes/essai.py, adaptés au kit)
    def show(*acts):
        for a in ALL: a.visible = a in acts

    def now(gen, cat='act'):
        return kit.maintenant(D, gen, cat)

    def freeze(n):
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    def til(f):
        n = int(f) - D.f
        if n > 0: yield n

    def nextb(grid=1.0, after=0):
        """premier temps de la grille (1 = temps, 0.5 = croche) à partir de D.f + after"""
        return math.ceil(((D.f + after) / PB) / grid - 1e-6) * grid

    dec = {'cour': [], 'tour': [], 'facade': [], 'general': []}
    VIEW = ['cour']

    def set_view(vue, lum='crepuscule'):
        if vue == 'general':
            D.bg = di.bg('general', 'soir', mix=('noir', 0.42))
            D.bg['grade'] = dict(GRADE_INT)
        else:
            D.bg = de.bg(vue, lum)
            D.bg['grade'] = (dict(kit.GRADE_BG) if vue not in ('facade', 'plongee') else
                             dict(kit.GRADE_BG, mul=(0.64, 0.60, 0.65), con=1.65, floor=(0.6, 0.5, (30, 8, 18))) if vue == 'facade' else
                             dict(kit.GRADE_BG, mul=(0.68, 0.64, 0.68), floor=(0.45, 0.5, (34, 10, 22))))
        D.post['grade'] = dict(kit.GRADE_POST); D.post['vignette'] = 0.65
        if vue == 'plongee': D.post['bloom_gain'] = 0.18
        else: D.post.pop('bloom_gain', None)
        VIEW[0] = vue
        key = {'plongee': 'cour'}.get(vue, vue)
        D.decals = tuple(dec.get(key, ()))
        D.kit['vue'] = vue

    def decal(vue, kind, u, v=0.0, r=30.0):
        D.seed += 1
        dec[vue].append((kind, round(float(u), 1), round(float(v), 1), round(float(r), 1), D.seed))
        if VIEW[0] == vue or (vue == 'cour' and VIEW[0] == 'plongee'): D.decals = tuple(dec[vue])

    CATS = kit.catalogue_sons()
    POOL = {}
    PI = {}

    def pick(prefix):
        """un fichier du catalogue dont la clé commence par prefix, en alternance (jamais deux fois de suite le même)"""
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
    GPI = {}

    def cut(label, val, cx, cy, z, hc=None, roll=0.0, auto_hc=False, keep=(), kind='action'):
        for a_, d_ in TRICHE.items(): a_.d = d_
        TRICHE.clear(); GPI.clear()
        for e in D.fxs:
            if e in keep or e.get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in ALL: a.trail_n = 0
        cam.free(); cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc if hc is not None else (30 if z < 16 else 20 if z < 30 else 14),
                            auto_hc=auto_hc)
        cam.jx = cam.jy = 0.0
        D.kit['plan'] = kind
        if kind not in ('gros', 'champ'): D.kit['cadre'] = None
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=kind, label=label, valeur=val, z=round(z, 2),
                                 vue=VIEW[0]))

    def phrase(nom):
        TL['phrases'].append(dict(image=D.f, temps_s=round(D.f / FPS, 2), nom=nom))
        TL['plans'].append(dict(debut=D.f, debut_s=round(D.f / FPS, 3), titre=nom))
        D.post.pop('hud', None)

    def bbox(a):
        return kit.bbox(a)

    def frame_on(a, z, sx=0.5, eye=0.33, eye_k=0.78):
        x0, x1, y0, y1 = bbox(a)
        ey = y0 + (y1 - y0) * eye_k
        return a.x - (sx - 0.5) * W / z, ey - (0.5 - eye) * H / z

    def top_of(a, specs=()):
        """haut du perso (au-dessus de ses pieds) : image affichée et images des poses / gestes à venir (bras levés compris)"""
        k = a.sh.scale
        h = kit.hauteur_debout(a)
        tops = [h, kit.bbox(a)[3] - a.y]
        for sp in specs:
            if not sp: continue
            name = sp[0] if isinstance(sp, tuple) else sp
            try:
                an = a.sh.anim(name)
            except Exception:
                continue
            for gk in an['frames']:
                if gk in a.sh.cat.avoid: continue
                fr = a.sh.frame(gk, an['faces'], an.get('ancre') == 'centre')
                tops.append(fr.ay * k)
        return min(max(tops), 1.45 * h)

    def gp(a, z, sx=None, eye=None, eye_k=None, hc=20, push=1.04, dur=60, label='GP', val='GP', roll=0.0, tete=0.10, taille=1.12,
           poses=()):
        """gros plan : haut du perso (image affichée, poses à venir) à `tete` du haut de l'image ; perso <= taille x H"""
        h = kit.hauteur_debout(a)
        z = min(z, taille * H / h)
        if sx is None: sx = 0.36 if a.face > 0 else 0.64
        d0 = a.d
        cut(label, val, a.x - (sx - 0.5) * W / z, a.y + top_of(a, poses) - (0.5 - tete) * H / z, z, hc=hc, roll=roll, kind='gros')
        if d0: TRICHE[a] = d0; a.d = 0.0                  # le gros plan se fait au premier plan (rendu à la coupe suivante)
        D.kit['cadre'] = a; D.kit['sx_parle'] = sx
        GPI.update(a=a, z=z, tete=tete, f=D.f)
        cam.to(dur, 'lin', zmul=push)

    def line(perso, texte, x=None, maxw=None, pos='bas', **kw):
        a_ = GPI.get('a')
        if a_ is not None and a_.char == perso and D.f - GPI['f'] <= 4 and (kw.get('pose') or kw.get('geste')):
            cy_ = a_.y + top_of(a_, [kw.get('pose'), kw.get('geste'), kw.get('apres')]) - (0.5 - GPI['tete']) * H / GPI['z']
            if cy_ > cam.cy: cam.cy = cy_                  # la pose / le geste dépasse : on recadre avant qu'il commence
        if x is None and pos != 'cri':
            sx = D.kit.get('sx_parle', 0.5) if D.kit.get('plan') == 'gros' else 0.5
            if sx < 0.45: x, maxw = 1390, maxw or 960
            elif sx > 0.55: x, maxw = 530, maxw or 960
        return kit.replique(D, perso, texte, pos=pos, x=x, maxw=maxw, **kw)

    def dust(x, y, kind='dust_m', **kw):
        sc = kw.pop('scale', 1.0) * min(1.0, 7.0 / (cam.z * cam.zmul))
        return D.fx('puff', kw.pop('dur', 16), kw.pop('layer', 'over'), x=x, y=y, kind=kind, scale=sc, **kw)

    WHITE = []

    def white(n=1, delay=0):
        """image(s) blanche(s) plein écran (garde-fou : au plus une toutes les 3 s)"""
        f0 = D.f + delay
        if WHITE and f0 - WHITE[-1] < 90: return None
        WHITE.append(f0); TL['images_blanches'].append(dict(image=f0, n=n))
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    def nb_frames(x, y, ang=0.0, big=1.0):
        """2 images d'impact noir et blanc juste APRÈS l'image de contact"""
        def g():
            yield 1
            c = Cam(*cam.tup()); sx, sy = c.w2s(x, y)
            d_ = math.cos(math.radians(ang))
            D.impact(1, bg='#000000', fg='#ffffff',
                     under=[('jag', 2, dict(sx=sx + d_ * 90, sy=sy, r=430 * big, n=13, rin=0.22, color=(255, 255, 255), ax=1.35, ay=0.8, rot=0.3))])
            yield 1
            D.impact(1, bg='#ffffff', fg='#000000',
                     under=[('jag', 2, dict(sx=sx + d_ * 60, sy=sy, r=300 * big, n=17, rin=0.5, color=(0, 0, 0), ax=1.2, ay=0.85))],
                     over=[('lines_r', 2, dict(sx=sx, sy=sy, n=64, inner=0.2, alpha=1.0, color=(0, 0, 0), thick=1.3))])
            yield 1
        now(g(), 'fx')
        TL['images_nb'].append(D.f + 1)

    TINT = {'R': dict(sil=(34, 14, 212)), 'W': dict(sil=(247, 253, 253)), 'S': dict(mul=(0.55, 0.45, 0.6), add=(30, 4, 24)),
            'q': dict(mul=(0.85, 0.85, 0.85), add=(4, 2, 24))}
    SEQ = {1: 'R', 2: 'RWRSS', 3: 'RRWRSSS', 4: 'RRWRSSSS'}

    def tint(V, seq):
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
        r = np.random.default_rng(seed); ph = r.random(6) * 6.28

        def g():
            for i in range(dur):
                t = i / FPS
                cam.jx = amp * (0.65 * math.sin(2 * math.pi * 2.2 * t + ph[0]) + 0.35 * math.sin(2 * math.pi * 3.1 * t + ph[1]))
                cam.jy = amp * 0.6 * (0.6 * math.sin(2 * math.pi * 1.9 * t + ph[2]) + 0.4 * math.sin(2 * math.pi * 2.9 * t + ph[3]))
                yield 1
            cam.jx = cam.jy = 0.0
        return now(g(), 'fx')

    def head_point(a):
        fr = a.sh.frame(a.gk, a.faces, a.air); m = fr.rgba[..., 3] > 0; k = a.sh.scale
        ys, xs = np.where(m)
        top = ys.min(); sel = ys <= top + max(2, (ys.max() - top) // 5)
        return a.x + a.face * (xs[sel].mean() + 0.5 - fr.ax) * k, a.y + (fr.ay - top) * k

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
        return emitter(dur, every, lambda i: D.fx('puff', 34, 'under', x=x + (i % 3 - 1) * 3, y=y, d=d, kind=kind, scale=scale, vx=0.12,
                                                  vy=vy, alpha=0.45, flip=(i // every) % 2 == 0))

    def setp(a, spec):
        if spec is None: return
        if isinstance(spec, tuple): a.pose(spec[0], k=spec[1])
        elif isinstance(spec, str) and len(spec) > 1 and spec[0] == 'r' and spec[1].isdigit() and '_' in spec: a.raw(spec)
        else: a.pose(spec)

    def gap_px(Att, Vic):
        return S.contact_px(Att, Att.gk, Att.faces, Att.air, Vic)

    def keep_clear(mover, other, n, step=0.5):
        def g():
            for _ in range(n):
                side = 1 if mover.x >= other.x else -1
                k = 0
                while gap_px(mover, other) > 0 and k < 120:
                    mover.x += side * step; k += 1
                yield 1
        return D.go(g())

    def rec_overlay(dur):
        """insert « REC » du téléphone de Sasaki : coins du viseur, point rouge qui clignote, compteur (vidéo de la sc. 10)"""
        mg, ln, th = 70, 120, 8
        for (x0, y0, sxn, syn) in ((mg, mg, 1, 1), (W - mg, mg, -1, 1), (mg, H - mg, 1, -1), (W - mg, H - mg, -1, -1)):
            D.ui('panel', dur, pts=[(x0, y0), (x0 + sxn * ln, y0), (x0 + sxn * ln, y0 + syn * th), (x0 + sxn * th, y0 + syn * th),
                                    (x0 + sxn * th, y0 + syn * ln), (x0, y0 + syn * ln)], color='#f4f4f4', alpha=0.9)
        for k in range(0, dur, 16):
            n_ = min(10, dur - k)
            pts = [(150 + 22 * math.cos(a_), 150 + 22 * math.sin(a_)) for a_ in np.linspace(0, 2 * math.pi, 18)]
            D.ui('panel', n_, delay=k, pts=pts, color='#ff2020', alpha=1.0)
        for k in range(0, dur, 6):
            s_ = int((D.f + k) / FPS)
            D.ui('big_text', min(6, dur - k), delay=k, text=f'REC  00:{s_ // 60:02d}:{s_ % 60:02d}', x=330, y=152, size=58, font='mono',
                 fill='#ffffff', stroke=4, stroke_fill='#000000', mode='plain', fin=1, fout=1, anchor='lm')
        handheld(dur, amp=7.0, seed=11 + D.f % 7)
        TL['inserts_rec'].append(dict(image=D.f, duree_images=dur))

    def roles_of(copied, target=None):
        return [(k, 'copie' if k in copied else ('cible' if k == target else '')) for k in COPIES]

    COPIED = []

    # ================================================================== MOTEUR DE RAFALE (recette par poids, ref_combat §2.3)
    READY = {'evan': 'neutre_profil', 'erzo': 'neutre_garde_profil', 'metallix': 'garde', 'luna': 'en_garde', 'ashura': 'garde_prete'}
    HURT = {'evan': ('touche_tombe_assis_sonne', 0), 'erzo': 'douleur_encaisse', 'luna': 'touche', 'ashura': ('touche', 1),
            'metallix': 'recule_en_fente'}
    BLOCK = {'metallix': 'garde', 'ashura': ('garde', 0), 'luna': 'en_garde', 'erzo': 'neutre_garde_profil'}
    WT = {1: dict(ant=2, hs=2, shake=(15, 5), R=0.17, rec=0.3, rdur=4, hold=2),
          2: dict(ant=3, hs=4, shake=(30, 7), R=0.22, rec=0.9, rdur=6, hold=5),
          3: dict(ant=6, hs=7, shake=(60, 10), R=0.25, rec=1.3, rdur=9, hold=8),
          4: dict(ant=9, hs=9, shake=(170, 15), R=0.28, rec=1.5, rdur=10, hold=10)}
    RECF = {'hurt': 1.0, 'block': 0.45, 'absorb': 0.0, 'none': 0.0, 'whiff': 0.0}
    SCH = {'evan': 'blue', 'erzo': 'white', 'ashura': 'red', 'luna': 'fire', 'metallix': 'red'}
    POWER = {'evan', 'ashura', 'luna', 'ink'}          # pouvoirs de rôle : le noyau s'allume (il copie) ; Erzo, Hanane : rien
    ready_of = {}

    def rdy(a, spec=None):
        if spec is not None: ready_of[a.char] = spec
        setp(a, ready_of.get(a.char, READY.get(a.char)))

    def place_rel(Att, Vic, mv, ay, side, lo=3, far=110.0):
        """décalage Att.x - Vic.x où l'image d'impact de mv touche Vic AU PIXEL (premier recouvrement >= lo px en arrivant
        de loin par pas de 0,25), mesuré sur la pose ACTUELLE de Vic (sa pose à l'impact)"""
        Att.face = -side; y0 = Att.y; Att.y = ay
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim']); gk = an['frames'][m['contact']]
        air = (an.get('ancre') == 'centre')
        x0 = Att.x; best = None
        for k in range(int(far * 4)):
            Att.x = Vic.x + side * (far - k * 0.25)
            if S.contact_px(Att, gk, an['faces'], air, Vic) >= lo:
                best = Att.x - Vic.x; break
        Att.x = x0; Att.y = y0
        if best is None:
            kit.avertir(D, f'[place_rel] image {D.f}: {Att.char}.{mv}[{gk}] y={ay:.1f} ne trouve pas {Vic.char}[{Vic.gk}] (face {Vic.face}, côté {side})')
        return best if best is not None else side * 10.0

    def snd_for(Att, Vic, p, r):
        """couches sonores d'un contact (vrais enregistrements) selon le poids et la réaction"""
        out = []
        if r == 'block':
            out += [(pick('combat/parades/parade_garde' if p <= 2 else 'combat/parades/parade_lourde'), 0.75 + 0.05 * p),
                    (pick('combat/metal/metal_choc') if Vic is M else pick('combat/coups/claque_0'), 0.5)]
        elif Vic is M:
            out += [(pick({1: 'combat/coups/coup_leger_fouette', 2: 'combat/coups/coup_poing_moyen', 3: 'combat/coups/coup_poing_lourd',
                           4: 'combat/coups/coup_poing_tres_lourd'}[p]), 0.7 + 0.08 * p),
                    (pick({1: 'combat/metal/metal_leger', 2: 'combat/metal/metal_clank', 3: 'combat/metal/metal_masse',
                           4: 'combat/metal/metal_tres_lourd'}[p]), 0.45 + 0.12 * p)]
        else:
            out += [(pick({1: 'combat/coups/coup_sec_leger', 2: 'combat/coups/coup_poing_lourd', 3: 'combat/coups/coup_poing_tres_lourd',
                           4: 'combat/coups/coup_tres_lourd_kungfu'}[p]), 0.75 + 0.06 * p),
                    (pick('combat/coups/coup_ventre' if p <= 2 else 'combat/metal/metal_sourd'), 0.4 + 0.08 * p)]
        if p >= 3:
            out.append((pick('combat/sol/debris_pierres' if VIEW[0] != 'general' else 'puissance/debris/eclats_ceramique'), 0.35 + 0.1 * p))
        return out

    def record(Att, Vic, mv, p, r, n_px, note='', kind='coup'):
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), temps_morceau_s=round(MO + D.f / FPS, 3),
                                  attaquant=Att.char if hasattr(Att, 'char') else str(Att), cible=Vic.char, coup=mv, reaction=r,
                                  contact_px=int(n_px), puissance=p, coupe=len(TL['coupes']), type=kind, note=note))

    def hitfx(Vic, hx, hy, p, sch, ang):
        """effets d'un contact selon son poids (étoile ~0,5-1,3 H, nuage, halo orange, traits et éclats DANS LE SENS du coup)"""
        Hv = float(Vic.sh.stand_h); u = U()
        R = min(WT[p]['R'] * Hv, 0.16 * u)          # étoile ~0,6-1 H du perso, jamais plus d'un demi-écran en gros plan
        D.fx('hit', 3 + p, 'over', x=hx, y=hy, r=R, scheme=sch, ang=ang, n=9 + p, streaks=3 + 2 * p)
        D.fx('sparks', 8 + 2 * p, 'over', x=hx, y=hy, n=3 + 3 * p, speed=(0.010 + 0.005 * p) * u, scheme=sch if p < 3 else 'gold',
             ang=ang, spread=32, g=0.0012 * u)
        if p >= 2:
            D.fx('puff', 3, 'over', x=Vic.x, y=Vic.y + Hv * 0.5, kind='white_m', scale=min(0.3 * Hv, 0.25 * u) / 18.0, alpha=0.6)
            if Vic.y < 2: dust(Vic.x - math.cos(math.radians(ang)) * 4, 0, 'dust_m', vx=math.cos(math.radians(ang)) * 0.8, layer='under', dur=12)
        if p >= 3:
            D.fx('orb', 5, 'under', x=Vic.x, y=Vic.y + Hv * 0.5, r=min(Hv * 0.6, 0.3 * u), scheme='fire', alpha=0.42)   # halo orange
            D.fx('ring', 8 + p, 'under', x=hx, y=hy, r0=0.03 * u, r1=Hv * (0.9 + 0.3 * (p - 3)), flat=1.0, width=2.2, alpha=0.8)
            D.fx('debris', 24, 'over', x=hx, y=hy, n=6 + 3 * (p - 3), speed=0.035 * u, ang=ang, spread=28,
                 pal='rock' if VIEW[0] != 'general' else 'dark', size=0.8, g=0.003 * u)
            for k_ in range(5 + 2 * (p - 3)):                                         # traits dans le sens du coup
                a_ = math.radians(ang + (k_ - 2.5) * 9)
                D.fx('streak', 4, 'over', delay=1, x=hx + math.cos(a_) * Hv * 0.2, y=hy + math.sin(a_) * Hv * 0.2,
                     x2=hx + math.cos(a_) * Hv * (0.8 + 0.12 * k_), y2=hy + math.sin(a_) * Hv * (0.8 + 0.12 * k_), w=2.2, scheme='gold', alpha=0.9)
        if p >= 4:
            D.fx('lines_r', 6, 'screen', delay=2, x=hx, y=hy, n=60, inner=0.3, alpha=0.7, fadeout=4)
            D.fx('hit', 8, 'over', delay=2, x=hx, y=hy, r=R * 1.15, scheme=sch, ang=ang, n=9, streaks=12)
        a_, d_ = WT[p]['shake']
        cam.shake(a_, d_)
        if p == 2: cam.punch(0.07)
        Vic.jit = 0.6 + 0.5 * p

    def run_step(st, nxt, state):
        Att, Vic = st['a'], st['v']; mv = st['mv']; p = st['p']; r = st['r']
        b0 = state['b0']
        fi = F(b0 + st['b'])
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim']); frs = an['frames']; c = m['contact']
        air = (an.get('ancre') == 'centre')
        free = state.get('free', D.f)
        ant = max(1, min(st.get('ant', WT[p]['ant'] if p < 4 else WT[4]['ant']), fi - free))
        t0 = fi - ant
        if D.f < t0: yield t0 - D.f
        ant = max(1, fi - D.f)
        side = st.get('side') or (1 if Att.x >= Vic.x else -1)
        if st.get('blink'):                                       # disparaît / réapparaît de l'autre côté d'un coup
            ox, oy = Att.x, Att.y + Att.mid
            Att.x = Vic.x + side * (st.get('blink_d', 34.0))
            sch_b = st.get('blink_sch', SCH.get(Att.char, 'white'))
            D.fx('streak', 5, 'over', x=ox, y=oy, x2=Att.x, y2=Att.y + Att.mid, w=5, scheme=sch_b, alpha=0.85)
            D.fx('puff', 8, 'over', x=ox, y=oy, kind='white_m', scale=0.35, alpha=0.6)
            Att.trail_n = 3; Att.trail_alpha = 0.45; Att.trail_step = 1
            Att.trail_sil = {'blue': (255, 150, 40), 'red': (40, 30, 225), 'gold': (60, 200, 255)}.get(sch_b, (240, 240, 240))
            sfx(pick(st.get('blink_snd', 'combat/whoosh/dash_ultra_rapide')), 0.5, at=Att)
        if st.get('pre'): st['pre']()
        Att.face = -side
        ay = st.get('y', Att.y if air else 0.0)
        whiff = (r == 'whiff')
        Vic.face = side
        vimp = st.get('vpose') or (None if r in ('absorb', 'none', 'whiff') else BLOCK.get(Vic.char) if r == 'block' else HURT.get(Vic.char))
        save_gk = (Vic.gk, Vic.anim, Vic.t, Vic.air, Vic.faces, Vic.frames, Vic.loop, Vic.fps)
        if vimp is not None: setp(Vic, vimp)
        rel = place_rel(Att, Vic, mv, ay, side, lo=st.get('lo', 3)) + (side * 3.0 if whiff else 0.0)
        if vimp is not None:
            Vic.gk, Vic.anim, Vic.t, Vic.air, Vic.faces, Vic.frames, Vic.loop, Vic.fps = save_gk
        if st.get('vpre') is not None: setp(Vic, st['vpre'])
        if r == 'block' and st.get('guard_early', True) and BLOCK.get(Vic.char): setp(Vic, BLOCK[Vic.char])   # il lève la garde
        off0 = Att.x - Vic.x
        if st.get('frm') is not None: off0 = side * abs(st['frm'])
        if side * off0 < side * rel + 1.0: off0 = rel + side * 4.0
        y0 = Att.y
        Att.play(m['anim'], fps=0, loop='once', air=air)
        pre_k = [k for k in range(c) if frs[k] not in Att.sh.cat.avoid] or [c]
        hv = float(Vic.sh.stand_h)
        if st.get('cam'): st['cam']()
        if p >= 3 and st.get('push', True): cam.to(ant, 'in', zmul=cam.zmul * (1.10 if p == 3 else 1.18))
        if p >= 4 and st.get('charge', True):
            D.fx('flare', min(ant, 10), 'over', x=Att.x - side * 4, y=Att.y + Att.mid, size=60, scheme=SCH.get(Att.char, 'white'))
        for i in range(ant):
            u = (i + 1) / float(ant + 1)
            k = pre_k[min(len(pre_k) - 1, int(u * len(pre_k)))]
            Att.t = float(k); Att._set(); Att.face = -side
            Att.x = Vic.x + off0 + (rel - off0) * ease(u, st.get('e', 'in'))
            Att.y = y0 + (ay - y0) * ease(u, 'out')
            if not whiff:
                kk = 0
                while gap_px(Att, Vic) > 0 and kk < 160:
                    Att.x += side * 0.5; kk += 1
            if i == ant - 2 or ant == 1:
                sfx(pick({1: 'combat/whoosh/whoosh_rapide', 2: 'combat/whoosh/whoosh_moyen', 3: 'combat/whoosh/whoosh_lourd',
                          4: 'combat/whoosh/whoosh_lourd'}[p]), 0.3 + 0.07 * p, at=Att)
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
        zwide = (cam.z, cam.zmul)
        if whiff:
            if st.get('dodge'): st['dodge']()
            D.fx('smear', 5, 'over', x=hx - Att.face * 4, y=hy, r=hv * 0.4, w=hv * 0.1, a0=-50, a1=40, scheme=sch, face=Att.face, alpha=0.7)
            sfx(pick('combat/whoosh/whoosh_lourd'), 0.55, at=Att)
            TL['esquives'].append(dict(image=D.f, attaquant=Att.char, cible=Vic.char, coup=mv))
            hs = 0
        else:
            n_px = S.contact_px(Att, frs[c], an['faces'], air, Vic)
            kk = 0
            while n_px < 3 and kk < 12:                           # arrondi au pixel : on rapproche d'un quart de pixel
                Att.x -= side * 0.25; kk += 1
                n_px = S.contact_px(Att, frs[c], an['faces'], air, Vic)
            if n_px == 0:
                rel2 = place_rel(Att, Vic, mv, ay, side, lo=st.get('lo', 3))
                kit.avertir(D, f'[contact] image {D.f}: {Att.char}.{mv} ne touche pas {Vic.char} (rel {rel:.2f} / maintenant {rel2:.2f}, '
                               f'V {Vic.gk} face {Vic.face} air {Vic.air}, A face {Att.face} x {Att.x - Vic.x:.2f})')
            elif n_px > 60:
                kit.avertir(D, f'[contact] image {D.f}: {Att.char}.{mv} recouvre {Vic.char} de {n_px} px')
            record(Att, Vic, mv, p, r, n_px, st.get('note', ''))
            if p >= 3 and st.get('cu', True):                     # coupe x2 sur le coup lourd (+ 1 image blanche)
                hmax = max(hv, float(Att.sh.stand_h))
                z2 = min(cam.z * cam.zmul * 1.7, 0.74 * H / hmax)
                cut(f'{Att.char}>{Vic.char} x2', 'GP x2', (hx + Vic.x) / 2, min(Att.y, Vic.y) + hmax * 0.52, z2, hc=20)
                if p == 3 and st.get('white', True): white(1)
            if p >= 4 and st.get('white', True): white(2)
            if r == 'block':
                D.fx('sparks', 10, 'over', x=hx, y=hy, n=14, speed=0.02 * U(), scheme='gold', ang=ang + 180, spread=120, g=0.002 * U())
                D.fx('hit', 4, 'over', x=hx, y=hy, r=WT[max(1, p - 1)]['R'] * hv, scheme='white', ang=ang, n=9, streaks=5)
                cam.shake(*WT[max(1, p - 1)]['shake'])
                tint(Vic, 'q')
            else:
                hitfx(Vic, hx, hy, p, sch, ang)
                tint(Vic, SEQ[p])
                if Vic is M and st.get('core', Att.char in POWER): S.core_blip(M, dur=4 + p, peak=0.6 + 0.1 * p)
            if st.get('smear', True) and p >= 2:
                D.fx('smear', 3 + p, 'over', x=hx - Att.face * 5, y=hy - 2, r=hv * (0.3 + 0.08 * p), w=hv * 0.12, a0=-60, a1=30, scheme=sch,
                     face=Att.face, alpha=0.85)
            for nm, vol in snd_for(Att, Vic, p, r):
                sfx(nm, vol, at=Vic, coup=max(2, p))
            if p >= 4:
                sfx('puissance/grondements/tremblement_01', 0.4, start=3.0, dur=0.9, fi=0.02, fo=0.6, align=False, coup=4)
                cam.to(10, 'out', zmul=cam.zmul * 0.75)          # dézoom pendant la secousse (~3 %/image)
            hs = st.get('hs', WT[p]['hs'])
            if st.get('nb'): nb_frames(hx, hy, ang, big=st.get('big', 1.0))
            if hs: freeze(hs)
        if st.get('on_hit'): st['on_hit'](hx, hy)
        yield max(1, hs + 1)
        if p >= 3 and not whiff and st.get('cu', True) and st.get('back', True):     # retour au plan large pour la conséquence
            z_ = zwide[0]
            cut(f'{Vic.char} recul', 'PM', Vic.x - side * hv * 0.9, cam.cyg(z_) + 5, z_, hc=30, auto_hc=True)
            cam.follow(Vic, Att, z=z_, sp=0.35, sz=0.3, offx=-side * hv * 0.5)
        # ------------------------------------------------ conséquence : recul / projection, fin du geste
        dist = st.get('dist', WT[p]['rec'] * hv * RECF.get(r, 0.0))
        rdur = st.get('rdur', WT[p]['rdur'])
        if st.get('proj'):
            st['proj'](side)
        elif dist and not whiff:
            vx0 = Vic.x; dxv = -side * dist

            def rec():
                for i in range(1, rdur + 1):
                    Vic.x = vx0 + dxv * ease(i / rdur, 'out3'); yield 1
            now(rec(), 'fx')
            if dist >= hv * 0.6 and Vic.y < 2:
                S.dusty(Vic, rdur, every=2, k='skid', back=-side * 4)
                if VIEW[0] in ('cour', 'tour'): decal(VIEW[0], 'sillon', vx0, 0, dxv)
                sfx(pick('combat/chutes/glissade_pierre' if VIEW[0] != 'general' else 'combat/chutes/glissade_legere'), 0.35, at=Vic,
                    dur=0.6, fo=0.25)
        nf = (F(b0 + nxt['b']) - max(1, min(WT[nxt['p']]['ant'], 7))) if nxt else None
        t_end = nf if nf is not None else D.f + st.get('tail', 10)
        state['free'] = D.f
        hold = st.get('hold', WT[p]['hold'])
        k = c + 1; t_hold = D.f + hold
        vback = D.f + st.get('vhold', 3 + (p >= 3) * 3)
        while D.f < t_end:
            if D.f >= t_hold and k < len(frs):
                if frs[k] not in Att.sh.cat.avoid:
                    Att.t = float(k); Att._set()
                k += 1
            if D.f >= vback and not whiff and r in ('hurt', 'block') and st.get('vafter') is None and vback >= 0:
                if not (nxt and nxt['a'] is Vic): rdy(Vic)
                vback = -1
            yield 1
        Att.trail_n = 0
        if st.get('vafter') is not None: setp(Vic, st['vafter'])
        elif not whiff and r in ('hurt', 'block') and vback >= 0 and not (nxt and nxt['a'] is Vic): rdy(Vic)
        if st.get('aafter') is not None: setp(Att, st['aafter'])
        elif not (nxt and nxt['a'] is Att): rdy(Att)

    def fight(steps, b0=None, label=''):
        """une rafale (tâche 'fx' : jamais décalée par les arrêts sur image) ; b des étapes relatifs à b0 (temps du film)"""
        state = {'b0': nextb(0.5, 2) if b0 is None else b0}

        def g():
            for i, st in enumerate(steps):
                yield from run_step(st, steps[i + 1] if i + 1 < len(steps) else None, state)
        return now(g(), 'fx')

    def H_(a, mv, b, v, p=2, r='hurt', **kw):
        return dict(a=a, mv=mv, b=b, v=v, p=p, r=r, **kw)

    def pair(A_, V_, z, offx=0.0, label='PM', roll=0.0, hc=30, sp=0.35, dy=5.0):
        cx = (A_.x + V_.x) / 2 + offx
        cut(label, 'PM', cx, cam.cyg(z) + dy, z, hc=hc, roll=roll, auto_hc=True)
        cam.follow(A_, V_, z=z, sp=sp, sz=0.3, offx=offx, offy=dy)

    def camf(A_, V_, z, offx=0.0, label='PM', roll=0.0, hc=30, dy=5.0):
        return lambda: pair(A_, V_, z, offx=offx, label=label, roll=roll, hc=hc, dy=dy)

    def shot_proj(Att, Vic, f_launch, f_hit, kind, p=2, src=None, r='hurt', note='', vafter=None, nb=False, size=1.0, after=None):
        """tir (lance du chaos, boule de feu) : part de src (x, y) à f_launch, touche le corps de Vic à f_hit"""
        def g():
            if D.f < f_launch: yield f_launch - D.f
            sx0, sy0 = src() if callable(src) else src
            side = 1 if sx0 >= Vic.x else -1
            if kind == 'lance':
                e = D.fx('spear_px', f_hit - D.f + 1, 'over', x=sx0, y=sy0, ang=0.0 if side < 0 else 180.0, len=26.0 * size, w=1.8 * size,
                         form=1, px=M.sh.scale, scheme='chaos', glow=1.0)
                sfx(pick('puissance/teleportation/teleport_whoosh'), 0.45, at=Vic)
            else:
                e = D.fx('orb', f_hit - D.f + 1, 'over', x=sx0, y=sy0, r=5.0 * size, scheme='fire', alpha=0.95)
                sfx(pick('puissance/feu/boule_de_feu'), 0.55, at=Vic)
            e['keep'] = True                                  # le projectile traverse les coupes
            n = max(1, f_hit - D.f)
            hv = float(Vic.sh.stand_h)
            for i in range(1, n + 1):
                uu = i / n
                tx = Vic.x + side * hv * 0.25; ty = Vic.y + hv * 0.55
                x = sx0 + (tx - sx0) * uu; y = sy0 + (ty - sy0) * uu
                e['p']['x'] = x; e['p']['y'] = y
                if kind == 'lance': e['p']['ang'] = math.degrees(math.atan2(ty - sy0, tx - sx0)) + 180.0
                else: D.fx('puff', 10, 'under', x=x, y=y, kind='fire_s', scale=0.5 * size, alpha=0.8)
                yield 1
            hx, hy = Vic.x + side * hv * 0.25, Vic.y + hv * 0.55
            ang = 180 if side > 0 else 0
            if r == 'block':
                if BLOCK.get(Vic.char): setp(Vic, BLOCK[Vic.char])
                D.fx('sparks', 12, 'over', x=hx, y=hy, n=16, speed=0.02 * U(), scheme='red' if kind == 'lance' else 'fire', ang=ang + 180,
                     spread=130, g=0.002 * U())
                D.fx('hit', 4, 'over', x=hx, y=hy, r=WT[1]['R'] * hv, scheme='white', ang=ang, n=9, streaks=5)
                cam.shake(*WT[2]['shake'])
                for nm, vol in snd_for(Att, Vic, p, 'block'): sfx(nm, vol, at=Vic, coup=max(2, p))
            else:
                if r == 'hurt' and HURT.get(Vic.char): setp(Vic, HURT[Vic.char])
                hitfx(Vic, hx, hy, p, 'red' if kind == 'lance' else 'fire', ang)
                tint(Vic, SEQ[p])
                if kind == 'feu':
                    D.fx('puff', 18, 'over', x=hx, y=hy, kind='fire_m', scale=0.7 * size, vx=-side * 0.4)
                    sfx(pick('puissance/feu/jet_de_flammes'), 0.4, at=Vic)
                for nm, vol in snd_for(Att, Vic, p, r): sfx(nm, vol, at=Vic, coup=max(2, p))
            Vic.face = side
            record(Att, Vic, kind, p, r, -1, note, kind='tir')
            if nb: nb_frames(hx, hy, ang)
            if p >= 4: white(2)
            freeze(WT[p]['hs'] if r != 'block' else 3)
            yield (WT[p]['hs'] if r != 'block' else 3) + 1
            if after: after(side); return
            d_ = WT[p]['rec'] * hv * RECF.get(r, 0.0)
            if d_:
                vx0 = Vic.x
                for i in range(1, 7):
                    Vic.x = vx0 - side * d_ * ease(i / 6, 'out3'); yield 1
            if vafter: setp(Vic, vafter)
        return now(g(), 'fx')

    def flight(V, anim, keys, f0, f1, p0, p1, h=10.0, d0=None, d1=None, cat='act', e='out', grow=None):
        """projection : V suit une cloche de p0 à p1 entre f0 et f1 (images de « projeté » du catalogue aux clés données)"""
        frames_at(V, anim, keys, air=True)

        def g():
            n = max(1, f1 - f0)
            for i in range(1, n + 1):
                u = i / n; ue = ease(u, e)
                V.x = p0[0] + (p1[0] - p0[0]) * ue
                V.y = p0[1] + (p1[1] - p0[1]) * u + h * 4 * u * (1 - u)
                if d0 is not None: V.d = d0 + (d1 - d0) * ue
                if grow: V.sx = V.sy = 1.0 + (grow - 1.0) * ease(u, 'in')
                yield 1
        return now(g(), cat)

    def slide(V, dx, dur, every=2):
        D.go(D.move(V, dx=dx, dur=dur, e='out3'))
        S.dusty(V, dur, every=every, k='skid', back=-4 if dx < 0 else 4)
        if VIEW[0] in ('cour', 'tour'): decal(VIEW[0], 'sillon', V.x, 0, dx * 0.9)
        sfx(pick('combat/chutes/glissade_terre' if VIEW[0] != 'general' else 'combat/chutes/glissade_legere'), 0.45, at=V, dur=0.8, fo=0.3)

    def copy_insert(n, label, who, copied_before, copied_after, f_switch=24):
        """TGP du torse de Metallix : le noyau s'allume, « DONNÉE COPIÉE : … », le compteur des copies bascule"""
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        z = 46.0
        cut('copie ' + who, 'TGP torse', M.x + M.face * cxc, M.y + cyc + 0.6, z, hc=14)
        cam.to(n, 'lin', zmul=1.07)
        emitter(n, 6, lambda i: cam.shake(4 + i * 0.12, 7))
        S.core(M, 1.0, dur=8)
        kb = len(copied_before); ka = len(copied_after)
        S.scan(n, tint=0.0, copy=dict(label=label, who=who, t0=4, fill=14, y=0.665), wave=False, gauge=False, radar=False, max_s=2.0,
               roles=lambda i: roles_of(copied_before) if i < f_switch else roles_of(copied_after),
               roles_label=lambda i: f'COPIES {kb}/8' if i < f_switch else f'COPIES {ka}/8', roles_size=100)
        sfx(pick('puissance/charge/montee_puissance'), 0.8, start=0.6, dur=n / FPS + 0.2, fi=0.05, fo=0.3)
        sfx(pick('puissance/electricite/arc_electrique'), 0.5, f=D.f + 6, at=M)
        sfx('tech/clavier/clavier_rapide_04', 0.16, f=D.f + 8, start=2.2, dur=0.32, fi=0.01, fo=0.06)
        sfx(pick('puissance/electricite/disjoncteur'), 0.4, f=D.f + f_switch)

    # ================================================================== LE FILM
    def sec_intro():
        # -------------------------------------------------------------- insert REC : la vidéo de Sasaki (sc. 10) commence
        phrase('intro #général : « Frappez-moi. »')
        set_view('general')
        M.x = G_M; M.face = 1; M.d = 0.0; M.pose('posture_ouverte')
        for k_, (x_, d_) in G_GANG.items():
            a = BY[k_]; a.x = x_; a.d = d_; a.face = -1
        A.pose('poings_serres'); L.pose('en_garde'); K.pose('colere_garde_face'); E.pose('neutre_profil'); DK.pose('poings_leves_dents_serrees')
        HN.pose('regard_en_coin'); I.pose('bras_croises'); SA.pose('accroupi_attentif')
        show(*ALL)
        S.core(M, 0.15, dur=2); S.eyes(M, 0.7, dur=2)
        z0 = 4.6
        cut('REC', 'PE (téléphone)', 60.0, cam.cyg(z0) + 6, z0, hc=34)
        cam.to(38, 'lin', zmul=1.04, cx=40.0)
        rec_overlay(38)
        D.ui('members', 38, n=8)
        di.ecran(D, 38, 'rouge', vue='general')
        sfx('ambiance/interieur/bourdonnement_piece_01', 0.3, dur=6.0, fi=0.2, fo=1.0)
        sfx(pick('tech/servos/servo_gros_90deg'), 0.35, f=D.f + 6, at=M)
        yield 38
        # -------------------------------------------------------------- vue scanner : il passe la bande en revue (8 cibles)
        show(A, L, K, E, DK, HN, I, SA)
        zsc = 6.2
        cut('scanner bande', 'insert scanner', 150.0, cam.cyg(zsc) + 8, zsc, hc=34, auto_hc=True)
        cam.to(40, 'lin', cx=110.0, zmul=1.05)
        S.scan(40, target=A, lock_at=14, roles=roles_of([], 'ashura'), roles_label='COPIES 0/8', roles_size=96, max_s=2.0,
               start=(420.0, 120.0))
        sfx('tech/glitch/interference_hf_04', 0.35, start=0.2, dur=1.25, fi=0.05, fo=0.25)
        sfx('tech/servos/servo_petit_20deg', 0.3, f=D.f + 14, dur=0.2, fo=0.05)
        sfx('tech/bips/gache_electrique_01', 0.25, f=D.f + 15, dur=0.3, fo=0.1)
        yield 40
        # -------------------------------------------------------------- GP Metallix « Frappez-moi. » (contre-plongée)
        show(M)
        gp(M, 30.0, sx=0.36, eye=0.36, hc=-4.0, push=1.05, dur=44, roll=-3.0)
        S.core_pulse(M, n=1, period=36, peak=0.6, base=0.18)
        di.ecran(D, 44, 'rouge', vue='general')
        yield 3
        line('metallix', 'Frappez-moi.')
        yield 41
        # -------------------------------------------------------------- GP Darky (réaction)
        show(DK, HN, I)
        gp(DK, 30.0, push=1.05, dur=42)
        line('darky', 'Il est malade, lui ?!', pose='surprise_main_tendue')
        yield 42
        # -------------------------------------------------------------- GP Ashura « Avec plaisir, tas de ferraille. »
        show(A, L, K)
        A.face = -1; A.pose('poings_serres')
        gp(A, 30.0, sx=0.64, eye=0.36, hc=20, push=1.05, dur=50)
        di.ecran(D, 50, 'rouge', vue='general')
        n_l = line('ashura', 'Avec plaisir, tas de ferraille.')
        yield 30
        A.play('chaos_control_disparition_sol', fps=0, loop='once')
        frames_at(A, 'chaos_control_disparition_sol', [(D.f, 0), (D.f + 3, 1), (D.f + 6, 2), (D.f + 9, 3)])
        sfx(pick('puissance/teleportation/magie_resonance'), 0.4, at=A)
        yield 12
        D.fx('puff', 10, 'over', x=A.x, y=A.y + A.mid, kind='white_m', scale=0.5, alpha=0.7)
        D.fx('sparks', 10, 'over', x=A.x, y=A.y + A.mid, n=16, speed=0.03 * U(), scheme='gold', spread=360, g=0.0)
        sfx(pick('puissance/teleportation/disparition_pop'), 0.6, at=A)
        A.visible = False
        yield 3
        # -------------------------------------------------------------- PM : Metallix tourne la tête ; Ashura réapparaît DERRIÈRE lui
        show(M, A)
        A.visible = False
        M.pose('garde'); M.face = 1
        z1 = 11.0
        cut('il cherche', 'PM', M.x - 10, cam.cyg(z1) + 6, z1, hc=30, auto_hc=True)
        handheld(30, amp=4.0)
        sfx(pick('tech/servos/servo_moyen_45deg'), 0.4, at=M)
        yield from til(F(B_P1) - 9)
        A.x = M.x - 30; A.face = 1; A.y = 0; A.d = 0.0; A.visible = True
        frames_at(A, 'chaos_control_reapparition_sol', [(D.f, 1), (D.f + 2, 2), (D.f + 4, 3)])
        D.fx('puff', 8, 'over', x=A.x, y=A.y + A.mid, kind='white_m', scale=0.45, alpha=0.7)
        sfx(pick('puissance/teleportation/apparition_claque'), 0.6, at=A)
        yield from til(F(B_P1) - 3)

    def sec_ashura():
        # ================== P1 : la rafale d'Ashura (téléportations), Metallix pare puis encaisse ; chaos nightmare
        phrase('Ashura P1 : rafale (chaos control)')
        b0 = B_P1
        t = fight([
            H_(A, 'coup_tranchant', 0.0, M, p=1, r='block', side=-1, cam=camf(A, M, 12.0, offx=4, label='A1')),
            H_(A, 'coup_de_pied_haut', 0.75, M, p=1, r='block', side=-1),
            H_(A, 'coup_de_pied_retourne', 1.5, M, p=2, r='hurt', side=-1, cam=camf(A, M, 15.0, offx=-6, label='A3', roll=3)),
            H_(A, 'coup_tranchant', 2.25, M, p=1, r='hurt', side=1, blink=True, blink_sch='gold', cam=camf(M, A, 12.5, label='A4')),
            H_(A, 'coup_de_pied_haut', 3.0, M, p=2, r='hurt', side=-1, blink=True, blink_sch='gold', cam=camf(A, M, 14.0, label='A5', roll=-3)),
            H_(A, 'chaos_nightmare', 4.0, M, p=3, r='hurt', side=-1, frm=40, note='chaos nightmare : Metallix glisse'),
        ], b0)
        yield from D.join(t)
        # respiration : il se redresse, le noyau grésille ; Ashura le nargue
        show(M, A)
        M.pose('garde')
        gp(A, 30.0, sx=0.36 if A.face > 0 else 0.64, eye=0.36, push=1.04, dur=46)
        line('ashura', "Tu l'as demandé.", pose='provocation_bras_ouverts')
        yield 22
        gp(M, 34.0, sx=0.64 if M.face < 0 else 0.36, eye=0.36, push=1.06, dur=26, hc=16)
        S.core_blip(M, dur=10, peak=0.7)
        sfx(pick('puissance/electricite/gresillement'), 0.4, at=M, dur=0.6, fo=0.2)
        sfx(pick('tech/servos/servo_gros_45deg'), 0.45, f=D.f + 8, at=M)
        yield 22
        # ================== P2 : Metallix contre-attaque, Ashura pare, contre, se fait cueillir (uppercut)
        phrase('Ashura P2 : contre de Metallix')
        A.face = 1 if A.x < M.x else -1
        t = fight([
            H_(M, 'direct_en_fente', 0.0, A, p=2, r='block', cam=camf(M, A, 12.0, label='M1')),
            H_(M, 'second_direct', 0.75, A, p=2, r='block'),
            H_(A, 'coup_de_pied_haut', 1.5, M, p=2, r='block', cam=camf(A, M, 14.0, offx=5, label='A6', roll=3)),
            H_(M, 'uppercut', 2.25, A, p=3, r='hurt', note='uppercut : Ashura glisse'),
        ])
        yield from D.join(t)
        show(A)
        gp(A, 30.0, sx=0.36 if A.face > 0 else 0.64, eye=0.36, push=1.04, dur=24)
        A.pose('rictus_se_reprend')
        sfx(pick('combat/pas/pas_dur'), 0.4, at=A)
        yield 16
        # ================== P2b : il repart : glissade, chaos upper, vrille aérienne ; Metallix pare et le cueille du pied
        phrase('Ashura P2b : glissade, vrille, contre')
        show(M, A)
        t = fight([
            H_(A, 'shadow_slider', 0.0, M, p=1, r='hurt', frm=72, ant=6, cam=camf(A, M, 11.0, label='A slider')),
            H_(A, 'chaos_upper', 0.75, M, p=2, r='hurt', cam=camf(A, M, 14.5, label='A upper', roll=-3)),
            H_(M, 'revers_main_ouverte_trois_quarts', 1.5, A, p=2, r='block'),
            H_(A, 'vrille_coup_de_pied_aerien', 2.0, M, p=2, r='hurt', y=12.0, cam=camf(A, M, 12.5, label='A vrille', dy=8.0)),
            H_(M, 'coup_de_pied_frontal', 3.0, A, p=3, r='hurt', note='pied frontal : Ashura glisse',
               pre=lambda: path(A, [(D.f, A.x, A.y), (D.f + 4, A.x, 0.0)], e='in')),
        ])
        yield from D.join(t)
        A.y = 0.0
        show(A)
        gp(A, 30.0, push=1.04, dur=32)
        line('ashura', "C'est tout, tas de boulons ?!", pose='provocation_bras_ouverts')
        yield 32
        show(M)
        gp(M, 34.0, push=1.05, dur=27, hc=16)
        S.core_blip(M, dur=8, peak=0.6)
        sfx(pick('tech/servos/servo_moyen_45deg'), 0.4, at=M)
        yield 27
        # ================== P3 : blitz de téléportations autour de lui (4 coups), revers paré, chaos nightmare
        phrase('Ashura P3 : blitz de téléportations')
        show(M, A)
        t = fight([
            H_(A, 'coup_de_pied_retourne', 0.0, M, p=1, r='hurt', side=1, blink=True, blink_sch='gold', cam=camf(A, M, 11.0, label='A7')),
            H_(A, 'coup_tranchant', 0.5, M, p=1, r='hurt', side=-1, blink=True, blink_sch='gold'),
            H_(A, 'coup_de_pied_haut', 1.0, M, p=2, r='hurt', side=1, blink=True, blink_sch='gold', cam=camf(A, M, 15.0, label='A9', roll=-4)),
            H_(A, 'coup_tranchant', 1.5, M, p=1, r='hurt', side=-1, blink=True, blink_sch='gold'),
            H_(M, 'revers_de_main_de_face', 2.25, A, p=2, r='block', cam=camf(M, A, 12.0, label='M revers')),
            H_(A, 'chaos_nightmare', 3.25, M, p=3, r='hurt', note='2e chaos nightmare'),
        ])
        yield from D.join(t)
        # respiration : « Encore. »
        show(M)
        M.pose('garde'); S.core(M, 0.35, dur=6)
        gp(M, 32.0, sx=0.64 if M.face < 0 else 0.36, eye=0.36, push=1.05, dur=40, hc=16)
        line('metallix', 'Encore.', pose='poings_leves_tete_haute')
        S.core_pulse(M, n=1, period=30, peak=0.8, base=0.35)
        yield 40
        # ================== P4 : la lance du chaos (copiée)
        phrase('Ashura P4 : la lance du chaos')
        show(M, A)
        M.pose('garde'); M.face = 1 if A.x > M.x else -1
        # Ashura se téléporte en l'air au-dessus de lui, côté gauche
        zs = 7.5
        cut('lance', 'PE', M.x - 20, cam.cyg(zs) + 16, zs, hc=34, auto_hc=True)
        frames_at(A, 'chaos_control_disparition_sol', [(D.f, 0), (D.f + 2, 1), (D.f + 4, 2), (D.f + 6, 3)])
        sfx(pick('puissance/teleportation/disparition_pop'), 0.55, f=D.f + 7, at=A)
        yield 8
        A.visible = False
        yield 4
        A.x = M.x - 52; A.y = 44.0; A.face = 1; A.visible = True; A.d = 0.0
        frames_at(A, 'chaos_control_apparition_air', [(D.f, 1), (D.f + 2, 2), (D.f + 4, 3), (D.f + 6, 4)], air=True)
        M.face = -1; M.pose('regard_haut')
        sfx(pick('puissance/teleportation/apparition_claque'), 0.6, at=A)
        cam.to(10, 'io', cy=cam.cyg(zs) + 22)
        yield 8
        f_throw = D.f + 9
        frames_at(A, 'chaos_magic_air', [(D.f, 0), (D.f + 3, 1), (D.f + 6, 2), (f_throw, 3), (f_throw + 4, 4), (f_throw + 8, 5)], air=True)
        D.fx('flare', 9, 'over', x=A.x + 6, y=A.y + A.mid + 4, size=60, scheme='red')
        sfx(pick('puissance/charge/aura'), 0.4, at=A, dur=0.5, fo=0.2)
        yield 9
        lr, lh = A.sh.lead_point(A.gk, A.faces, A.air)
        f_hit = D.f + 7
        M.pose('neutre'); M.face = -1
        shot_proj(A, M, D.f, f_hit, 'lance', p=3, src=(A.x + A.face * lr, A.y + lh), r='absorb', note='la lance entre dans son torse')
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.5, at=A)
        yield 7
        S.core(M, 1.0, dur=4)
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        D.fx('ring', 12, 'under', x=M.x + M.face * cxc, y=M.y + cyc, r0=1.0, r1=26.0, flat=1.0, width=3.0, alpha=0.9, color=(60, 40, 255))
        yield 9
        # insert : DONNÉE COPIÉE : LANCE DU CHAOS
        A.play('tombe', fps=0, loop='once', air=True)
        copy_insert(34, 'LANCE DU CHAOS', 'ashura', [], ['ashura'], f_switch=20)
        COPIED.append('ashura')
        yield 34
        # Ashura retombe (à gauche) ; Metallix lève la main : CINQ lances se forment en éventail au-dessus de lui
        A.x = M.x - 118; A.y = 0; A.air = False; A.face = 1; A.pose('garde_prete')
        M.face = -1; M.play('leve_la_main', fps=8, loop='once')
        z5 = 7.0
        cut('5 lances', 'PE', (A.x + M.x) / 2 + 6, cam.cyg(z5) + 14, z5, hc=32, auto_hc=True)
        cam.to(30, 'lin', zmul=1.05)
        yield 6
        M.pose('leve_la_main', k=1)
        lr, lh = M.sh.lead_point(M.gk, M.faces, M.air)
        palm = (M.x + M.face * lr, M.y + lh)
        SP = []
        for i_ in range(5):
            ang_ = 140.0 + i_ * 20.0 - (0 if M.face < 0 else 100)
            sx_, sy_ = palm[0] + (i_ - 2) * 9.0, palm[1] + 16.0 + (2 - abs(i_ - 2)) * 5.0
            e_ = D.fx('spear_px', 60, 'over', x=sx_, y=sy_, ang=90.0, ang_to=180.0 if M.face < 0 else 0.0, turn=(10 + i_ * 2, 18 + i_ * 2),
                      len=22.0, w=1.6, form=12, px=M.sh.scale, scheme='chaos', glow=0.9)
            e_['keep'] = True
            SP.append((e_, sx_, sy_))
        sfx(pick('puissance/charge/montee_puissance'), 0.6, dur=1.6, fi=0.05, fo=0.3)
        sfx('puissance/electricite/arc_continu_01', 0.3, dur=1.6, fi=0.2, fo=0.4)
        yield 16
        # TGP Ashura : « …Oh merde. »
        show(A)
        gp(A, 34.0, sx=0.36, eye=0.36, push=1.05, dur=30)
        A.pose('surprise')
        line('ashura', '…Oh merde.', pose='recul_effraye')
        yield 22
        # ================== P5 : les cinq lances renvoyées ; garde brisée ; à travers la fenêtre
        phrase('Ashura P5 : cinq lances renvoyées, la fenêtre')
        show(M, A)
        setp(A, ('garde', 0)); A.face = 1
        cut('lances', 'PM', (A.x + M.x) / 2 - 10, cam.cyg(9.0) + 8, 9.0, hc=30, auto_hc=True, keep=[s[0] for s in SP])
        cam.follow(A, M, z=9.0, sp=0.3, sz=0.2, offx=-10, offy=8)
        b0 = nextb(0.5, 3)
        hits = [(0.0, 'block', 2), (0.5, 'block', 2), (1.0, 'hurt', 2), (1.5, 'hurt', 3), (2.25, 'hurt', 4)]
        for j, (bb, rr, pp) in enumerate(hits):
            e_, sx_, sy_ = SP[j]
            fl = F(b0 + bb) - 5
            e_['dur'] = max(1, fl - e_['t0'])
            shot_proj(M, A, fl, F(b0 + bb), 'lance', p=pp, src=(sx_, sy_), r=rr, note=f'lance {j + 1}/5', nb=(pp >= 4),
                      after=(None if pp < 4 else (lambda side: None)))
        yield from til(F(b0 + 0.5) - 3)
        cut('lance 2', 'PM', A.x + 8, cam.cyg(13.0) + 6, 13.0, hc=28, auto_hc=True, keep=[s_[0] for s_ in SP])
        cam.follow(A, z=13.0, sp=0.4, offx=12)
        yield from til(F(b0 + 1.5) + 2)
        cut('lance 4', 'PM', A.x + 10, cam.cyg(12.0) + 6, 12.0, hc=28, auto_hc=True)
        cam.follow(A, z=12.0, sp=0.4, offx=20)
        yield from til(F(b0 + 2.25) + WT[4]['hs'] + 1)
        # la projection : vers le fond, à travers la fenêtre de #général (x -320…-200, y 54-162, d 150)
        f0 = D.f; f1 = f0 + 12
        flight(A, 'projete_en_arriere', [(f0, 0), (f0 + 2, 1), (f0 + 5, 2), (f0 + 9, 5), (f1, 6)], f0, f1, (A.x, A.y), (-262.0, 70.0),
               h=14.0, d0=0.0, d1=150.0, e='out')
        cam.follow(A, z=8.0, sp=0.3, sz=0.25)
        cam.to(12, 'out', zmul=0.85)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.6, at=A)
        yield 12
        D.fx('debris', 26, 'over', x=-262.0, y=80.0, d=150.0, n=22, speed=4.0, ang=90, spread=160, pal='metal', size=0.9, g=0.2)
        D.fx('sparks', 16, 'over', x=-262.0, y=85.0, d=150.0, n=30, speed=3.0, scheme='white', spread=360, g=0.12)
        sfx('puissance/verre/vitre_brisee_01', 1.0, at=A)
        A.visible = False
        yield 3
        # facade : il jaillit de la fenêtre vers nous dans une pluie de verre
        set_view('facade')
        show(A)
        A.visible = True; A.d = 0.0; A.x = 0.0; A.y = 26.0; A.face = -1; A.sx = A.sy = 1.0; A.persp = True; A.noblur = True
        cut('fenêtre', 'PM extérieur', 20.0, 32.0, 10.0, hc=28)
        f0 = D.f
        flight(A, 'projete_en_arriere', [(f0, 5), (f0 + 6, 6), (f0 + 12, 7)], f0, f0 + 14, (0.0, 26.0), (-26.0, -24.0), h=10.0, grow=2.4)
        D.fx('debris', 30, 'over', x=0.0, y=30.0, n=34, speed=6.0, ang=-90, spread=150, pal='metal', size=1.2, g=0.35)
        D.fx('sparks', 14, 'over', x=0.0, y=30.0, n=30, speed=5.0, scheme='white', spread=300, g=0.2)
        de.premier_plan(D, 14, 'facade', 'crepuscule', objets=[('eclats', 0.42, 0.74, False, 1.0)])
        cam.shake(40, 10)
        sfx('puissance/verre/verre_fracas_01', 0.8, at=A)
        sfx(pick('puissance/verre/eclats_retombent'), 0.5, f=D.f + 10)
        yield 14
        A.sx = A.sy = 1.0; A.persp = False; A.noblur = False
        # la cour : il retombe, s'écrase, rebondit, glisse contre un pilier du préau
        set_view('cour')
        show(A, DK, HN)
        DK.x = X_DARKY; DK.d = D_DARKY; DK.face = 1; DK.pose('surprise_main_tendue')
        HN.x = X_HAN; HN.d = D_HAN; HN.face = 1; HN.pose('regard_en_coin')
        zc = 6.0
        A.x = X_ASH + 60; A.y = 70.0; A.d = 0.0; A.face = 1
        cut('cour chute', 'PE', X_ASH + 40, cam.cyg(zc) + 10, zc, hc=34, auto_hc=True)
        f0 = D.f
        frames_at(A, 'projete_en_arriere', [(f0, 6), (f0 + 4, 7)], air=True)
        D.go(D.move(A, y=0.0, x=X_ASH + 34, dur=7, e='in'))
        yield 7
        A.y = 0; A.air = False
        frames_at(A, 'rebond_au_sol', [(D.f, 0), (D.f + 2, 1), (D.f + 4, 2), (D.f + 7, 3), (D.f + 10, 4), (D.f + 13, 5)])
        cam.shake(45, 10)
        dust(A.x, 0, 'dust_l', vx=-0.6, layer='under', dur=22)
        decal('cour', 'dirt', A.x, 0, 14)
        sfx(pick('combat/chutes/impact_sol_lourd'), 0.9, at=A, coup=3)
        record(A, A, 'sol', 3, 'hurt', -1, 'Ashura s\'écrase dans la cour', kind='chute')
        slide(A, X_ASH - A.x, 14)
        yield 14
        A.pose('affale_contre_mur'); A.x = X_ASH
        sfx(pick('combat/chutes/impact_mur'), 0.6, at=A)
        D.fx('debris', 20, 'over', x=X_ASH - 6, y=22, n=8, speed=0.02 * U(), ang=120, spread=90, pal='dark', size=0.6, g=0.0016 * U())
        yield 6
        # #général : Darky hurle pour sa fenêtre ; Erzo est mort de rire (1er rire)
        set_view('general')
        for k_, (x_, d_) in G_GANG.items():
            a = BY[k_]; a.x = x_; a.d = d_; a.face = -1
        show(DK, HN, I)
        DK.d = 0.0; DK.face = -1
        gp(DK, 28.0, push=1.05, dur=40)
        line('darky', 'LA FENÊTRE DE #GÉNÉRAL !!!', pos='cri', geste='crie_poings_leves', fps=8, apres='poings_leves_dents_serrees')
        D.cam.shake(8, 8)
        yield 40
        show(K, E, L)
        K.d = 0.0; K.face = -1; K.pose('tete_renversee')
        gp(K, 30.0, push=1.04, dur=40)
        line('erzo', "HAHA ! Il s'est pris la fenêtre !", pose='tete_renversee')
        emitter(40, 7, lambda i: cam.shake(4, 4))
        yield 40
        # Luna, déjà à la fenêtre : elle saute
        show(L, K, E)
        L.d = 0.0; L.face = -1; L.pose('hurle_de_rage')
        gp(L, 30.0, push=1.05, dur=30)
        line('luna', 'Pas touche à mes potes !', pose='hurle_de_rage')
        yield 28
        L.play('dash_enflamme', fps=0, loop='once', air=True); L.t = 1.0; L._set()
        D.go(D.move(L, dx=-60.0, dur=6, e='in'))
        D.fx('trail', 6, 'under', attach=L, off=(0, 12), len=8, w=10, scheme='fire', alpha=0.8)
        sfx(pick('puissance/feu/boule_de_feu'), 0.5, at=L)
        yield 6
        for k_, (x_, d_) in G_GANG.items(): BY[k_].d = d_

    def sec_luna():
        # ================== P6 : Metallix se pose (cratère) ; Luna arrive en comète de feu ; combo enflammé
        phrase('Luna P6 : atterrissage, combo enflammé')
        set_view('cour')
        show(M, A)
        A.pose('affale_contre_mur'); A.x = X_ASH; A.d = 0.0
        K.x = X_ERZO; K.d = 0.0; K.face = 1; K.pose('neutre_garde_profil')
        E.x = X_EVAN; E.d = D_EVAN; E.face = 1; E.pose('neutre_profil')
        L.x = -110.0; L.d = 0.0; L.face = 1; L.pose('en_garde'); L.y = 0.0; L.air = False
        DK.x = X_DARKY; DK.d = D_DARKY; DK.face = 1; DK.pose('poings_leves_dents_serrees')
        HN.x = X_HAN; HN.d = D_HAN; HN.face = 1; HN.pose('regard_en_coin')
        I.visible = False
        zc = 5.4
        cut('il se pose', 'PE', X_MET - 40, cam.cyg(zc) + 12, zc, hc=34, auto_hc=True)
        M.visible = True; M.face = -1; M.d = 0.0
        M.pose('fonce_en_vol', k=1); M.air = True
        S.thrusters(M, 16, power=1.2, size=0.36)
        path(M, [(D.f, X_MET - 120, 120.0), (D.f + 12, X_MET, 4.0)], e='in')
        M.trail_n = 3; M.trail_sil = (40, 30, 225); M.trail_alpha = 0.4; M.trail_step = 1
        sfx(pick('tech/propulseurs/jet_air_comprime'), 0.5, at=M, dur=0.5, fo=0.2)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.5, f=D.f + 8, at=M)
        yield 12
        M.trail_n = 0
        M.pose('accroupi_de_face'); M.air = False; M.y = 0; M.x = X_MET
        decal('cour', 'crater', X_MET, 0, 26)
        u = U()
        D.fx('ring', 14, 'under', x=X_MET, y=0.5, r0=0.03 * u, r1=0.9 * u, flat=0.25, width=3.0, alpha=0.9)
        dust(X_MET - 14, 0, 'dust_l', vx=-1.0, flip=True, layer='under', dur=26)
        dust(X_MET + 14, 0, 'dust_l', vx=1.0, layer='under', dur=26)
        D.fx('debris', 30, 'over', x=X_MET, y=2, n=18, speed=0.04 * u, ang=90, spread=140, pal='rock', size=0.8, g=0.004 * u)
        cam.shake(70, 12)
        sfx('tech/pas_robot/robot_ecrase_sol_01', 0.9, at=M, coup=3)
        sfx(pick('puissance/debris/retombee_pierres'), 0.5, f=D.f + 4, at=M)
        smoke_column(X_MET + 2, 3, 120, every=7, kind='smoke_l', scale=0.6, vy=0.5)
        yield 8
        M.play('se_pose_de_face', fps=0, loop='once'); M.pose('face_tete_haute')
        yield 14
        show(M, L, A)
        M.pose('garde'); M.face = -1
        L.x = M.x - 80
        t = fight([
            H_(L, 'dash_enflamme', 0.0, M, p=2, r='block', y=14.0, frm=70, cam=camf(L, M, 9.0, offx=6, label='L dash'), ant=6),
            H_(L, 'coup_de_pied_croissant_enflamme', 0.75, M, p=1, r='hurt', cam=camf(L, M, 12.5, label='L2', roll=3)),
            H_(L, 'balayage_et_pied_tournoyant_enflamme', 1.5, M, p=2, r='hurt'),
            H_(L, 'coup_de_pied_croissant_enflamme', 2.25, M, p=1, r='hurt', cam=camf(L, M, 15.0, label='L4', roll=-3)),
            H_(L, 'balayage_de_feu_circulaire', 3.0, M, p=3, r='hurt', note='balayage de feu : il glisse',
               on_hit=lambda hx, hy: (decal('cour', 'scorch', M.x, 0, 18), D.fx('puff', 20, 'over', x=hx, y=hy, kind='fire_m', scale=0.7))),
        ])
        yield from D.join(t)
        show(DK, HN, K, E)
        DK.d = 0.0
        gp(DK, 28.0, push=1.05, dur=44)
        line('darky', 'HAHAHA ! CRAME-LE, LUNA !!!', pos='cri', geste='rire', fps=9, apres='poings_leves_dents_serrees')
        yield 44
        DK.d = D_DARKY
        # insert REC : Sasaki filme, accroupi derrière un pilier du préau
        show(M, L, A, SA)
        SA.x = X_SAS; SA.d = D_SAS; SA.face = 1; SA.pose('accroupi_attentif')
        zr = 5.2
        cut('REC Luna', 'PE (téléphone)', (M.x + L.x) / 2 - 24, cam.cyg(zr) + 8, zr, hc=32)
        cam.to(24, 'lin', zmul=1.05)
        rec_overlay(24)
        yield 24
        # ================== P7 : Metallix contre ; Luna pare ; deux boules de feu qu'il ENCAISSE en avançant
        phrase('Luna P7 : contre de Metallix, boules de feu encaissées')
        show(M, L, A, DK, HN, K, E)
        t = fight([
            H_(M, 'coup_de_pied_frontal', 0.0, L, p=2, r='block', cam=camf(M, L, 12.0, label='M frontal')),
            H_(M, 'direct_en_fente', 0.75, L, p=2, r='block'),
            H_(L, 'coup_de_pied_croissant_enflamme', 1.5, M, p=2, r='block', cam=camf(L, M, 14.0, label='L contre', roll=3)),
            H_(M, 'second_direct', 2.25, L, p=3, r='hurt', note='direct : Luna glisse'),
        ])
        yield from D.join(t)
        # ================== P7b : elle repart aussitôt ; échange serré ; second balayage de feu
        phrase('Luna P7b : échange serré')
        scorch = lambda hx, hy: (decal('cour', 'scorch', M.x, 0, 18), D.fx('puff', 20, 'over', x=hx, y=hy, kind='fire_m', scale=0.7))
        t = fight([
            H_(L, 'dash_enflamme', 0.0, M, p=2, r='hurt', y=14.0, frm=62, ant=5, cam=camf(L, M, 11.0, label='L dash 2')),
            H_(L, 'balayage_et_pied_tournoyant_enflamme', 0.75, M, p=1, r='hurt'),
            H_(M, 'uppercut', 1.5, L, p=2, r='block', cam=camf(M, L, 14.0, label='M upper', roll=-3)),
            H_(L, 'coup_de_pied_croissant_enflamme', 2.0, M, p=2, r='hurt'),
            H_(M, 'revers_de_main_de_face', 2.75, L, p=2, r='block', cam=camf(M, L, 12.5, label='M revers L', roll=3)),
            H_(L, 'balayage_de_feu_circulaire', 3.5, M, p=3, r='hurt', note='2e balayage de feu', on_hit=scorch),
        ], nextb(0.5, 4))
        yield from D.join(t)
        show(M, L, A, DK, HN, K, E)
        L.pose('en_garde'); L.face = 1; M.face = -1; M.pose('garde')
        zq = 8.0
        cut('boules de feu', 'PM', (L.x + M.x) / 2, cam.cyg(zq) + 7, zq, hc=30, auto_hc=True)
        cam.follow(L, M, z=zq, sp=0.3, sz=0.2, offy=7)
        b0 = nextb(0.5, 4)
        for j, bb in enumerate((0.0, 1.0)):
            fth = F(b0 + bb) - 8
            frames_at(L, 'lance_boule_de_feu', [(fth - 6, 1), (fth - 3, 3), (fth, 5), (fth + 4, 6), (fth + 8, 7)])
            src_ = lambda: (L.x + L.face * 14.0, L.y + 18.0)
            shot_proj(L, M, fth, F(b0 + bb), 'feu', p=2, src=src_, r='absorb', note=f'boule de feu {j + 1} encaissée')
        M_walk = D.go(D.move(M, dx=-10.0, dur=F(b0 + 1.0) - D.f + 8, e='lin'))
        yield from til(F(b0 + 1.0) + 10)
        M.pose('neutre'); M.face = -1
        S.core(M, 0.4, dur=4)
        sfx(pick('tech/pas_robot/pas_metal_beton'), 0.5, at=M)
        yield 4
        show(M)
        gp(M, 34.0, push=1.05, dur=40, hc=16)
        S.core_pulse(M, n=1, period=30, peak=0.8, base=0.4)
        line('metallix', 'Plus fort.')
        yield 40
        # ================== P8 : la tornade de feu (multi-coups) ; il en sort en marchant ; DONNÉE COPIÉE : FEU
        phrase('Luna P8 : tornade de feu, copie du feu')
        show(L)
        gp(L, 30.0, sx=0.36, eye=0.36, push=1.06, dur=18)
        L.pose('hurle_de_rage')
        sfx(pick('puissance/feu/allumage_chalumeau'), 0.5, at=L)
        yield 14
        show(M, L, A, DK, HN, K, E)
        zt = 7.0
        cut('tornade', 'PE', M.x - 10, cam.cyg(zt) + 14, zt, hc=34, auto_hc=True)
        cam.to(60, 'lin', zmul=1.08)
        b0 = nextb(0.5, 6)
        L.y = 4.0
        frames_at(L, 'tornade_de_feu_ascendante', [(D.f, 0), (D.f + max(1, (F(b0) - D.f) // 2), 1)], air=True)   # jouée UNE fois
        D.go(D.move(L, x=M.x - 10, y=10.0, dur=F(b0) - D.f, e='in'))
        D.fx('trail', F(b0) - D.f, 'under', attach=L, off=(0, 12), len=8, w=10, scheme='fire', alpha=0.8)
        sfx(pick('puissance/feu/moulinet_flammes'), 0.6, at=L, dur=2.2, fo=0.4)
        yield from til(F(b0))
        L.visible = False                       # elle EST la tornade : on ne voit plus que le feu qui tourne autour de lui
        D.fx('puff', 12, 'over', x=M.x - 8, y=14, kind='fire_l', scale=0.8, vy=0.4)
        sw = D.fx('swirl', F(b0 + 3.0) - D.f, 'over', x=M.x, y=M.y + 20, r=26.0, scheme='fire', flat=0.35, face=1, alpha=0.68)
        au = D.fx('aura', F(b0 + 3.0) - D.f, 'under', x=M.x, y=0, h=60.0, w=24.0, scheme='fire', power=0.5, fadein=3, fadeout=6)   # assez doux : on doit voir Metallix encaisser
        sw['keep'] = au['keep'] = True

        def tcut():
            yield from til(F(b0 + 1.5) - 2)
            cut('tornade PM', 'PM contre-plongée', M.x + 4, M.y + 24, 13.0, hc=10)
            cam.to(F(b0 + 3.0) - D.f, 'lin', zmul=1.08)
        now(tcut(), 'fx')
        emitter(F(b0 + 3.0) - D.f, 1, lambda i: cam.shake(10, 3) if i % 3 == 0 else None)
        for j in range(6):
            bj = b0 + j * 0.5

            def hit_t(j=j):
                hx, hy = M.x + (6 if j % 2 else -6), M.y + 10 + j * 3
                hitfx(M, hx, hy, 1 if j < 5 else 3, 'fire', 0 if j % 2 else 180)
                tint(M, SEQ[1]); S.core_blip(M, dur=5, peak=0.8)
                record(L, M, 'tornade_de_feu_ascendante', 1 if j < 5 else 3, 'absorb', -1, f'tornade {j + 1}/6', kind='multi')
                D.fx('puff', 14, 'over', x=hx, y=hy, kind='fire_m', scale=0.6, vy=0.3)
                for nm, vol in snd_for(L, M, 1, 'hurt'): sfx(nm, vol * 0.85, at=M, coup=2)
            def tsk(f_=F(bj), fn=hit_t):
                yield from til(f_)
                fn()
            now(tsk(), 'fx')
        yield from til(F(b0 + 3.0))
        # elle sort de la tornade et retombe à gauche ; lui reste dans les flammes (plan plus large : on voit les deux)
        cut('elle sort de la tornade', 'PM large', M.x - 36, cam.cyg(9.0) + 10, 9.0, hc=24, auto_hc=True)
        cam.to(22, 'lin', zmul=1.04)
        L.visible = True; L.x = M.x - 12; L.y = 30.0; L.face = 1
        D.fx('puff', 12, 'over', x=L.x, y=L.y + 10, kind='fire_m', scale=0.7, vy=0.3)
        L.play('salto', fps=14, loop='once', air=True)
        path(L, [(D.f, L.x, L.y), (D.f + 10, M.x - 70, 0.0)], e='out')
        yield 10
        L.pose('accroupie_de_face_reception'); L.air = False; L.y = 0
        dust(L.x, 0, 'dust_s', layer='under', dur=10)
        sfx(pick('combat/pas/atterrissage_terre'), 0.5, at=L)
        emitter(28, 3, lambda i: D.fx('puff', 20, 'over', x=M.x + (i % 5 - 2) * 4, y=4 + (i % 4) * 6, kind='fire_m' if i > 12 else 'fire_l', scale=0.55, vy=0.5, alpha=0.8))
        sfx(pick('puissance/feu/brasier'), 0.5, at=M, dur=2.0, fi=0.1, fo=0.6)
        yield 12
        M.play('marche', fps=10, loop='loop'); M.face = -1
        zw = 11.0
        cut('il sort du feu', 'PM', M.x - 16, cam.cyg(zw) + 6, zw, hc=26, auto_hc=True)
        D.go(D.move(M, dx=-14.0, dur=20, e='lin'))
        for k_ in range(0, 20, 5): sfx(pick('tech/pas_robot/pas_metal_beton'), 0.5, f=D.f + k_ + 2, at=M)
        yield 20
        M.pose('neutre'); M.face = -1
        copy_insert(34, 'FEU', 'luna', ['ashura'], ['ashura', 'luna'], f_switch=20)
        COPIED.append('luna')
        yield 34
        # Ink, à la fenêtre brisée de #général : il observe (réaction muette)
        set_view('facade')
        show(I)
        I.x = -4.0; I.y = 0.0; I.face = 1; I.shadow = False; I.d = 0.0; I.visible = True
        I.pose('concentration_de_face')
        S.rim(I, '#ffd9a0', amt=0.5, light=(0.0, 1.0), width=1, halo=0.25, keep_outline=True)
        cut('Ink observe', 'PM (la fenêtre)', 12.0, 30.0, 14.0, hc=28)
        cam.to(30, 'lin', zmul=1.06)
        yield 30
        S.rim(I, **RIM_CHAUD)
        set_view('cour')
        # ================== P9 : il lui renvoie SON feu (coup final), elle est projetée au fond ; « …C'est mon feu. »
        phrase('Luna P9 : son feu renvoyé')
        show(M, L, A, DK, HN, K, E)
        L.pose('en_garde'); L.face = 1
        M.play('leve_la_main', fps=8, loop='once')
        zf = 9.0
        cut('le feu', 'PM', (L.x + M.x) / 2 + 8, cam.cyg(zf) + 8, zf, hc=28, auto_hc=True)
        cam.to(22, 'in', zmul=1.12)
        yield 6
        M.pose('main_tendue_tete_haute')
        lr, lh = M.sh.lead_point(M.gk, M.faces, M.air)
        pal = (M.x + M.face * lr, M.y + lh)
        orb = D.fx('orb', 18, 'over', x=pal[0], y=pal[1] + 2, r=3.0, scheme='fire', alpha=0.95)
        emitter(18, 2, lambda i: (orb['p'].__setitem__('r', 3.0 + i * 0.35), D.fx('puff', 10, 'over', x=pal[0], y=pal[1] + 3, kind='fire_s', scale=0.5, vy=0.4)))
        sfx(pick('puissance/feu/allumage_fusee'), 0.6, at=M)
        yield 10
        show(L)
        gp(L, 34.0, sx=0.36, eye=0.36, push=1.05, dur=12)
        L.pose('surprise_de_face')
        yield 10
        show(M, L, A, DK, HN, K, E)
        cut('il tire', 'PM', (L.x + M.x) / 2, cam.cyg(9.5) + 8, 9.5, hc=28, auto_hc=True)
        b_ = nextb(0.5, 8)

        def proj_luna(side):
            f0 = D.f
            flight(L, 'projetee_en_arriere', [(f0, 0), (f0 + 6, 1)], f0, f0 + 16, (L.x, L.y), (X_LUNA, 0.0), h=16.0, d0=0.0, d1=D_LUNA, e='out')
            cam.follow(L, z=7.0, sp=0.3, sz=0.25, offx=10)
            cam.to(16, 'out', zmul=0.85)
            sfx(pick('combat/whoosh/whoosh_lourd'), 0.5, at=L)

            def land():
                yield 16
                L.air = False; L.y = 0
                frames_at(L, 'a_plat_ventre', [(D.f, 0), (D.f + 4, 1), (D.f + 9, 2)])
                dust(L.x, 0, 'dust_m', d=D_LUNA, layer='under', dur=16)
                decal('cour', 'dirt', L.x + 6, D_LUNA, 18)
                sfx(pick('combat/chutes/chute_corps_sol'), 0.7, at=L)
                cam.shake(25, 7)
                emitter(60, 9, lambda i: D.fx('puff', 30, 'under', x=L.x + 6 + (i % 3) * 3, y=2, d=D_LUNA, kind='smoke_m', scale=0.45, vx=0.1,
                                              vy=0.3, alpha=0.45))
            now(land(), 'fx')
        M.pose('main_tendue')
        D.stop_fx(orb) if hasattr(D, 'stop_fx') else None
        shot_proj(M, L, D.f + 1, F(b_), 'feu', p=4, src=(pal[0], pal[1] + 2), r='hurt', note='son feu renvoyé : Luna projetée', nb=True,
                  size=2.2, after=proj_luna)
        sfx(pick('puissance/feu/jet_de_flammes'), 0.6, at=M)
        yield from til(F(b_) + WT[4]['hs'] + 1 + 30)
        # GP Luna, à terre (on la ramène au plan 0 pour le gros plan)
        show(L)
        L.d = 0.0; L.pose('au_sol_tend_la_main'); L.face = 1
        gp(L, 30.0, sx=0.36, eye=0.40, eye_k=0.6, push=1.04, dur=46)
        emitter(46, 8, lambda i: D.fx('puff', 26, 'under', x=L.x + 10 + (i % 3) * 3, y=2, kind='smoke_m', scale=0.4, vx=0.1, vy=0.3, alpha=0.45))
        line('luna', "…C'est mon feu.")
        yield 44
        L.d = D_LUNA; L.pose('a_plat_ventre', k=2); L.face = -1
        # il enjambe la fumée et marche vers la bande (contre-plongée, pas lourds)
        show(M, L, A, DK, HN, K, E)
        M.x = X_MET + 34; M.y = 0; M.face = -1; M.air = False; M.d = 0.0
        M.play('marche', fps=10, loop='loop')
        zw2 = 15.0
        cut('il avance', 'PM contre-plongée', M.x - 14, M.y + M.sh.stand_h * 0.55, zw2, hc=10, auto_hc=False)
        cam.follow(M, z=zw2, sp=0.25, sz=0.0, offx=-12, offy=2)
        D.go(D.move(M, x=X_MET + 4, dur=30, e='lin'))
        for k_ in range(2, 30, 7):
            sfx(pick('tech/pas_robot/pas_metal_beton'), 0.6, f=D.f + k_, at=M)
            D.fx('puff', 10, 'under', delay=k_, x=M.x - k_ * 1.0, y=0, kind='dust_s', scale=0.4)
        emitter(30, 7, lambda i: cam.shake(6, 4))
        yield 30
        M.pose('neutre')

    def sec_erzo():
        # ================== Erzo : « Suivant. » / scanner NÉGLIGEABLE / rafale de force pure / AUCUNE DONNÉE / revers / pilier
        phrase('Erzo : « Suivant. »')
        show(M, E, K, L, A, DK, HN)
        M.x = X_MET + 4; M.face = -1; M.pose('tete_vers_camera'); M.y = 0; M.d = 0.0
        cx2, cy2 = M.sh.core_point(M.gk, M.faces, M.air)
        cut('Suivant', 'TGP', M.x + M.face * cx2 * 0.6, M.y + 26.5, 38.0, hc=14, kind='gros')
        D.kit['cadre'] = M; D.kit['sx_parle'] = 0.5
        cam.to(40, 'lin', z=39.1)
        S.core_pulse(M, n=1, period=36, peak=0.85, base=0.35)
        S.eyes(M, amt=0.65, dur=10)
        D.fx('motes', 40, 'over', kind='ember', n=10, wind=(1.2, -0.5), alpha=0.8, fadein=1, fadeout=8)
        yield 3
        line('metallix', 'Suivant.', x=1390, maxw=900)
        yield 37
        # GP Erzo « Laisse, j'm'en occupe. » (à Evan, à côté de lui)
        K.x = X_ERZO; K.face = 1; K.d = 0.0; K.pose('neutre_garde_profil')
        show(K, E)
        gp(K, 34.0, sx=0.30, eye=0.30, push=0.98, dur=48)
        K.play('poings_entrechoques', fps=12, loop='once')
        yield 5
        lr, lh = K.sh.lead_point(K.gk, K.faces, K.air)
        D.fx('sparks', 9, 'over', x=K.x + K.face * (lr - 3), y=K.y + lh - 1, n=12, speed=0.03 * U(), scheme='white', spread=200, g=0.002 * U())
        D.fx('hit', 4, 'over', x=K.x + K.face * (lr - 3), y=K.y + lh - 1, r=4.0, scheme='white', streaks=6)
        sfx(pick('combat/coups/claque_legere'), 0.75, at=K)
        yield 2
        line('erzo', "Laisse, j'm'en occupe.")
        yield 40
        # insert scanner : verrouillage, NÉGLIGEABLE
        S.rim(K, '#ffe8e0', amt=0.95, light=None, width=1, halo=0.7)
        show(K, E, L, A, DK, HN)
        M.visible = False
        K.noblur = True; K.white = 0.22
        z0 = 7.0
        cut('scanner Erzo', 'insert scanner', K.x - 30, cam.cyg(z0) + 8, z0, hc=36, auto_hc=True)
        S.scan(38, target=K, lock_at=8, roles=roles_of(COPIED, 'erzo'), roles_label=f'COPIES {len(COPIED)}/8', roles_size=96,
               card=dict(threat='MENACE : NÉGLIGEABLE', t0=16, x=W * 0.035, y=H * 0.255), max_s=2.0)
        sfx('tech/glitch/interference_hf_04', 0.4, start=0.2, dur=1.25, fi=0.05, fo=0.25)
        sfx('tech/servos/servo_petit_20deg', 0.35, f=D.f + 8, dur=0.2, fo=0.05)
        sfx('puissance/electricite/disjoncteur_01', 0.4, f=D.f + 8)
        sfx('tech/bips/gache_electrique_01', 0.28, f=D.f + 16, dur=0.3, fo=0.1)
        yield 10
        K.play('court_vite', fps=18, loop='loop')
        D.go(D.move(K, dx=40.0, dur=28, e='in'))
        cam.to(3, 'out', z=z0 * 1.3, cx=K.x - 10, cy=cam.cyg(z0 * 1.3) + 7)
        yield 14
        cam.to(3, 'out', z=z0 * 1.6, cx=K.x + 4, cy=cam.cyg(z0 * 1.6) + 6)
        yield 14
        # PM : il court ; la fiche claque en rouge sur lui ; « ARRÊTE DE DIRE ÇA !!! »
        S.rim(K, **RIM_CHAUD)
        K.noblur = False; K.white = 0.0
        show(M, K, E, L, A, DK, HN)
        M.visible = True; M.pose('neutre'); M.face = -1
        z5 = 11.0
        cut('Erzo court', 'PM', K.x + 30, cam.cyg(z5) + 6, z5, hc=30, auto_hc=True)
        cam.follow(K, z=z5, sp=0.55, offx=30, offy=2)
        D.fx('lines_d', 40, 'screen', ang=180, n=30, speed=300, len=600, alpha=0.38, color=(250, 245, 235), fadein=3, fadeout=6)
        S.dusty(K, 40, every=4, k='dust_s', back=8)
        D.glitch(2, 0.6)

        def red_card():
            for i in range(16):
                c = Cam(*cam.tup()); sx, sy = c.w2s(K.x, K.y + K.sh.stand_h)
                cw, ch = ui.card_size(dict(who='erzo', threat='MENACE : NÉGLIGEABLE'))
                D.post['hud'] = dict(v=2, amt=1.0, tint=0.0, visor=False, wave=False, gauge=False, radar=False,
                                     card=dict(who='erzo', threat='MENACE : NÉGLIGEABLE', t=60, x=sx - cw * 0.35, y=sy - ch - 40,
                                               edge='#ff1a10', edge_w=7, fond=(4, 0, 60), glitch=1.0 if i < 2 else 0))
                yield 1
            D.post.pop('hud', None)
        now(red_card(), 'fx')
        for k_ in range(12, 40, 5): sfx(pick('combat/pas/pas_gravier'), 0.5, f=D.f + k_, at=K)
        line('erzo', 'ARRÊTE DE DIRE ÇA !!!', pos='cri')
        D.go(D.move(K, x=M.x - 46, dur=36, e='lin'))
        yield 34
        # ================== P10 : rafale d'Erzo (force pure : le noyau reste éteint) ; le dernier direct le fait glisser
        phrase('Erzo P10 : rafale de force pure')
        M.pose('garde')
        t = fight([
            H_(K, 'direct_rapide_b', 0.0, M, p=1, r='hurt', core=False, cam=camf(K, M, 13.0, label='K1')),
            H_(K, 'direct_gauche', 0.75, M, p=2, r='hurt', core=False),
            H_(K, 'grand_direct_b', 1.5, M, p=2, r='hurt', core=False, cam=camf(K, M, 15.0, label='K3', roll=3)),
            H_(K, 'uppercut_tournoyant', 2.25, M, p=2, r='hurt', core=False),
            H_(K, 'coup_de_pied_avant', 3.0, M, p=2, r='hurt', core=False, cam=camf(K, M, 12.0, label='K5', roll=-3)),
            H_(K, 'grand_direct', 4.0, M, p=4, r='hurt', core=False, nb=True, note='grand direct : Metallix glisse, noyau éteint',
               dist=60.0, rdur=12),
        ])
        yield from D.join(t)
        # insert : le noyau reste ÉTEINT, « AUCUNE DONNÉE »
        show(M, K)
        M.pose('recule_en_fente')
        S.core(M, 0.0, dur=2); M.core['dark'] = 0.72
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        z7 = 52.0
        cut('aucune donnée', 'insert TGP torse', M.x + M.face * cxc, M.y + cyc + 2.5, z7, hc=14)
        cam.to(38, 'lin', zmul=1.1)
        S.scan(38, tint=0.0, msg=dict(text='ANALYSE', mode='analyse', then='AUCUNE DONNÉE', t_switch=10, stable_at=18, plate=True, size=124,
                                      y=0.62), glitch_at=(11, 15, 18), visor=False, wave=False, gauge=False, radar=False)
        sfx('puissance/electricite/gresillement_01', 0.55, dur=1.1, fo=0.2)
        sfx('tech/glitch/interference_hf_05', 0.5, f=D.f + 11, dur=0.6, fi=0.01, fo=0.15, align=False)
        sfx('tech/bips/gache_electrique_03', 0.18, f=D.f + 11, dur=0.4, fi=0.01, fo=0.15)
        yield 38
        M.core['dark'] = 0.0
        # ================== P11 : Erzo recharge ; Metallix pare d'une main, puis LE revers : Erzo vole jusqu'au pilier
        phrase('Erzo P11 : le revers, le pilier')
        show(M, K, E, L, A, DK, HN)
        M.pose('garde'); M.face = -1
        K.face = 1
        K.x = M.x - 60

        def proj_erzo(side):
            x0 = K.x; f0 = D.f
            f9c = f0 + 36; f_land = f9c - 5
            K.face = 1
            frames_at(K, 'projete_roule_sonne', [(f0, 0), (f0 + 3, 1), (f0 + 9, 2), (f0 + 15, 3), (f0 + 21, 4), (f0 + 27, 5), (f_land, 6), (f9c, 7)],
                      air=True)
            x_end = X_PIL + 13; x_land = x_end + 11.0

            def fl():
                for f in range(f0 + 1, f9c + 1):
                    if f < f_land:
                        u = (f - f0) / (f_land - f0)
                        x = x0 + (x_land - x0) * (1 - (1 - u) ** 1.35); hb = 3 + 22 * 4 * u * (1 - u) - 3 * u
                    else:
                        u = (f - f_land) / (f9c - f_land); x = x_land + (x_end - x_land) * ease(u, 'out'); hb = 0.0
                    K.x = x
                    if f >= f_land: K.air = False; K.y = 0.0
                    else: K.y = max(hb, 0.0) - (bbox(K)[2] - K.y)
                    yield 1
            now(fl())
            sfx(pick('combat/whoosh/whoosh_lourd'), 0.7, f=D.f + 1, at=K)

            def seq():
                yield 6
                set_view('plongee')
                show(E, K, M, L, A, DK, HN)
                E.d = D_EVAN; E.x = X_EVAN; E.face = 1; E.pose('neutre_profil')
                z9 = 6.4
                cut('9a plongée', 'PE plongée', K.x - 34, de.cy_plongee(z9, 0.74), z9, hc=560)

                def pan():
                    while D.f < f9c - 3:
                        cam.cx += (max(K.x - 30, X_PIL + 52) - cam.cx) * 0.35; yield 1
                now(pan(), 'fx')
                yield from til(f_land)
                sfx(pick('combat/chutes/chute_corps_sol'), 0.75, at=K)
                dust(K.x + 4, 0, 'dust_m', vx=0.5, dur=14)
                S.dusty(K, f9c - D.f, every=2, k='skid', back=-4)
                E.raw('r0_19'); E.face = 1
                yield from til(f9c - 3)
                set_view('cour')
                z9b = 14.0
                cut('9b pilier', 'PM', X_PIL + 0.12 * W / z9b, cam.cyg(z9b) + 10, z9b, hc=30, auto_hc=True)
                cam.to(30, 'lin', zmul=1.06)
                yield from til(f9c)
                decal('cour', 'pilier_plie', X_PIL, 20, -24)
                decal('cour', 'dirt', X_PIL + 6, -6, 16)
                K.x = x_end
                E.face = -1; E.pose('choque')
                cam.shake(40, 10)
                record(K, K, 'pilier', 3, 'hurt', -1, 'Erzo plie le pilier du préau', kind='choc_decor')
                dust(X_PIL - 4, 4, 'dust_l', vx=-0.5, layer='under', dur=24)
                dust(X_PIL + 30, 0, 'dust_m', vx=0.8, layer='under', dur=20)
                D.fx('debris', 30, 'over', x=X_PIL, y=22, n=12, speed=0.02 * U(), ang=120, spread=110, pal='dark', size=0.7, g=0.0016 * U())
                de.feuilles(D, 60, X_PIL, 40, 0, n=12, souffle=1.6, vent=-0.3, chute=0.3, etendue=(26, 20, 40))
                sfx('combat/sol/craquement_sec_02', 0.9, at=K, coup=3)
                sfx('combat/sol/fracas_bois_01', 0.8, at=K)
                sfx(pick('combat/chutes/impact_mur'), 0.7, at=K)
                sfx('puissance/debris/debris_bois_01', 0.6, f=f9c + 5, at=K, dur=1.4, fo=0.5)
                sfx('ambiance/papier/feuilles_qui_volent_01', 0.45, f=f9c + 3, start=0.5, dur=1.6, fi=0.05, fo=0.6)
            now(seq(), 'fx')

        t = fight([
            H_(K, 'direct_gauche', 0.0, M, p=1, r='block', core=False, cam=camf(K, M, 13.0, label='K6')),
            H_(K, 'grand_direct_b', 0.75, M, p=2, r='block', core=False),
            H_(M, 'revers_de_main_de_face', 2.0, K, p=3, r='hurt', cu=False, note='revers : Erzo vers le préau', proj=proj_erzo,
               cam=camf(M, K, 14.0, label='M revers', roll=-3), ang=180),
        ])
        yield from D.join(t)
        yield 40
        # GP Erzo sonné : « J'suis même pas assez dans le combat… »
        show(E, K, M, L, A, DK, HN)
        K.pose('sonne_etoiles'); K.face = 1; K.x = X_PIL + 13; K.y = 0; K.air = False
        S.rim(K, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        z10 = 28.0
        cx, cy = frame_on(K, z10, sx=0.64, eye=0.38, eye_k=0.72)
        cut('Erzo sonné', 'GP', cx, cy, z10, hc=20, kind='gros')
        D.kit['cadre'] = K; D.kit['sx_parle'] = 0.64
        cam.to(70, 'lin', zmul=1.04)
        D.fx('motes', 70, 'over', kind='dust', n=18, wind=(0.3, -0.4), alpha=0.6)
        dust(K.x - 12, 12, 'dust_m', vy=-0.15, alpha=0.5, dur=30, layer='under')
        de.feuilles(D, 70, K.x - 3, 3, 0, n=6, souffle=0.05, vent=0.0, chute=3.0, etendue=(46, 1, 30), taille=0.8, sol=0.4)
        yield 1
        line('erzo', "J'suis même pas assez dans le combat…", x=650, maxw=1150)
        sfx('ambiance/papier/papier_froisse_01', 0.35, f=D.f + 36, start=0.2, dur=0.9, fo=0.3)
        yield 42
        S.rim(K, **RIM_CHAUD)

    def sec_evan():
        # ================== « Ok. À moi, le grille-pain. »
        phrase('Evan : « À moi, le grille-pain. »')
        show(HN, DK)
        HN.x = X_HAN; HN.d = 0.0; HN.face = 1; HN.pose('regard_en_coin')
        gp(HN, 30.0, push=1.04, dur=32)
        sfx('ambiance/papier/feuilles_qui_volent_01', 0.25, start=0.5, dur=1.0, fi=0.05, fo=0.4)
        yield 32
        HN.d = D_HAN
        show(E)
        E.face = 1; E.pose('en_garde_de_face'); E.x = X_EVAN + 30; E.y = 0; E.d = 0.0
        S.rim(E, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        gp(E, 34.0, sx=0.28, eye=0.36, push=1.06, dur=58)
        S.members(8, dur=58)
        for (a0, n) in ((0, 7), (11, 6), (21, 9), (35, 5), (45, 8)):
            D.fx('aura', n, 'under', attach=E, delay=a0, scheme='blue', h=E.sh.stand_h * 1.4, w=E.sh.stand_w * 0.8, power=0.45, fadein=2, fadeout=2)
        sfx('puissance/vent/souffle_bref_03', 0.35, f=D.f + 1)
        yield 2
        line('evan', 'Ok. À moi, le grille-pain.')
        yield 56
        S.rim(E, **RIM_CHAUD)
        # ================== P12 : sprint (l'écran traversé en 6 images) ; rafale
        phrase('Evan P12 : sprint et rafale')
        show(E, M, K, L, A, DK, HN)
        K.pose('sonne_etoiles')
        M.x = X_MET - 20; M.face = -1; M.pose('garde'); M.y = 0
        E.face = 1; E.pose('accroupi'); E.y = 0
        cut('chaussures', 'TGP chaussures', E.x + 5, 6.5, 40.0, hc=6)
        D.fx('puff', 6, 'over', x=E.x - 5, y=0, kind='dust_s', vx=-0.2, scale=0.5)
        yield 5
        zl = 4.2
        cut('sprint', 'PL', (E.x + M.x) / 2, cam.cyg(zl) + 8, zl, hc=30, auto_hc=True)
        E.play('sprint', fps=24, loop='loop')
        x_start = E.x
        u = U()
        D.fx('ring', 10, 'under', x=x_start + 2, y=0.5, r0=0.02 * u, r1=0.09 * u, flat=0.3, color=(255, 210, 140), width=3.0, alpha=0.9)
        D.fx('ring', 8, 'under', delay=2, x=x_start + 2, y=0.5, r0=0.02 * u, r1=0.06 * u, flat=0.3, color=(255, 240, 220), width=2.0, alpha=0.8)
        D.fx('puff', 14, 'under', x=x_start - 4, y=0, kind='dust_m', vx=-1.2, flip=True, scale=0.9)
        E.trail_n = 4; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.55; E.trail_step = 1
        D.fx('lines_d', 8, 'screen', ang=180, n=34, speed=420, len=800, alpha=0.45, fadein=1, fadeout=3)
        D.go(D.move(E, x=M.x - 60, dur=6, e='lin'))
        sfx('combat/whoosh/dash_ultra_rapide_02', 0.7, at=E)
        sfx(pick('combat/chutes/glissade_terre'), 0.45, f=D.f + 1, at=E)
        decal('cour', 'sillon', x_start + 4, 0, (M.x - 64) - x_start)
        yield 4
        t = fight([
            H_(E, 'coup_de_pied_haut', 0.0, M, p=1, r='hurt', cam=camf(E, M, 13.0, label='E1')),
            H_(E, 'coup_de_pied_nonchalant', 0.5, M, p=1, r='hurt'),
            H_(E, 'glissade_tacle', 1.25, M, p=2, r='hurt', cam=camf(E, M, 15.0, label='E tacle', dy=3.0, hc=18)),
            H_(E, 'coup_de_pied_visage', 2.0, M, p=3, r='hurt', note='pied au visage : il glisse'),
        ], nextb(0.5, 0))
        yield from D.join(t)
        show(M)
        M.pose('garde')
        gp(M, 34.0, push=1.05, dur=40, hc=16)
        S.core_blip(M, dur=12, peak=0.9)
        line('metallix', 'Intéressant.')
        sfx(pick('puissance/electricite/gresillement'), 0.35, at=M, dur=0.6, fo=0.2)
        yield 40
        # ================== P13 : Metallix contre — Evan esquive à la vitesse de l'éclair et répond à chaque fois
        phrase('Evan P13 : esquives éclair')

        def dodge_to(side_new):
            def f_():
                ox, oy = E.x, E.y + E.mid
                E.x = M.x + side_new * 30.0
                E.face = -side_new; E.pose('neutre_profil')
                kk = 0
                while gap_px(E, M) > 0 and kk < 200:
                    E.x += side_new * 0.5; kk += 1
                E.x += side_new * 6.0
                D.fx('streak', 5, 'over', x=ox, y=oy, x2=E.x, y2=E.y + E.mid, w=6, scheme='blue', alpha=0.9)
                D.fx('puff', 8, 'over', x=ox, y=oy, kind='blue_m', scale=0.4, alpha=0.6)
                E.trail_n = 3; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.5
                sfx(pick('combat/whoosh/dash_ultra_rapide'), 0.55, at=E)
            return f_
        t = fight([
            H_(M, 'direct_en_fente', 0.0, E, p=2, r='whiff', dodge=dodge_to(1), cam=camf(M, E, 12.0, label='M rate 1')),
            H_(E, 'coup_de_pied_haut', 0.75, M, p=2, r='hurt', side=1),
            H_(M, 'revers_de_main_de_face', 1.5, E, p=2, r='whiff', dodge=dodge_to(-1), cam=camf(M, E, 14.0, label='M rate 2', roll=3)),
            H_(E, 'coup_de_pied_haut', 2.25, M, p=2, r='hurt', side=-1),
            H_(M, 'uppercut', 3.0, E, p=2, r='whiff', dodge=dodge_to(1), cam=camf(M, E, 12.5, label='M rate 3', roll=-3)),
            H_(E, 'tornade', 3.75, M, p=3, r='hurt', side=1, note='tornade : il glisse'),
        ])
        yield from D.join(t)
        # respiration : la provocation
        show(E)
        E.d = 0.0
        gp(E, 32.0, sx=0.36 if E.face > 0 else 0.64, eye=0.36, push=1.05, dur=44)
        line('evan', 'Trop lent, papy !', geste='geste_cool_du_doigt', fps=14, apres='sur_de_lui_yeux_mi_clos')
        yield 42
        # ================== P14 : blitz en cercle (il disparaît / réapparaît de chaque côté) ; pied au visage
        phrase('Evan P14 : blitz en cercle')
        show(E, M, K, L, A, DK, HN)
        M.pose('garde')
        sides = [1, -1, 1, -1, 1]
        moves_ = ['coup_de_pied_haut', 'coup_de_pied_nonchalant', 'coup_de_pied_haut', 'coup_de_pied_nonchalant', 'coup_de_pied_haut']
        steps = []
        for j in range(5):
            steps.append(H_(E, moves_[j], j * 0.5, M, p=1 if j % 2 == 0 else 2, r='hurt', side=sides[j], blink=True, blink_sch='blue',
                            cam=(camf(E, M, 11.0 + (j % 2) * 3.0, label=f'blitz {j + 1}', roll=(-3 if j % 2 else 3)) if j % 2 == 0 else None)))
        steps.append(H_(E, 'coup_de_pied_visage', 3.0, M, p=3, r='hurt', side=-1, blink=True, blink_sch='blue', note='blitz : pied au visage'))
        t = fight(steps)
        yield from D.join(t)
        # insert REC (Sasaki filme, derrière un pilier)
        show(M, E, SA)
        SA.x = X_SAS; SA.d = D_SAS; SA.face = 1; SA.pose('accroupi_attentif')
        zr = 5.0
        cut('REC 2', 'PE (téléphone)', (M.x + E.x) / 2 - 20, cam.cyg(zr) + 8, zr, hc=32)
        cam.to(28, 'lin', zmul=1.06)
        rec_overlay(28)
        M.pose('recule_en_fente')
        yield 28
        # ================== P14b : Metallix veut le cueillir ; Evan file à chaque fois et riposte
        phrase('Evan P14b : il file, il riposte')
        show(E, M, K, L, A, DK, HN)
        M.pose('garde'); M.face = -1 if E.x < M.x else 1
        E.face = 1 if M.x > E.x else -1; E.pose('neutre_profil')

        def dodge_behind():
            dodge_to(-M.face)()
        t = fight([
            H_(M, 'coup_de_pied_frontal', 0.0, E, p=2, r='whiff', dodge=dodge_behind, cam=camf(M, E, 12.0, label='M rate 4')),
            H_(E, 'coup_de_pied_nonchalant', 0.75, M, p=1, r='hurt'),
            H_(M, 'second_direct', 1.25, E, p=2, r='whiff', dodge=dodge_behind, cam=camf(M, E, 14.5, label='M rate 5', roll=3)),
            H_(E, 'glissade_tacle', 2.0, M, p=2, r='hurt', cam=camf(E, M, 15.0, label='E tacle 2', dy=3.0, hc=18)),
            H_(E, 'coup_de_pied_visage', 2.75, M, p=3, r='hurt', note='pied au visage (2)'),
        ])
        yield from D.join(t)
        # ================== P15 : il s'envole et tire au canon ; Evan zigzague ; homing attack vers le haut
        phrase('Evan P15 : tirs du canon esquivés')
        show(E, M, K, L, A, DK, HN)
        M.pose('vol'); M.air = True
        S.thrusters(M, 70, power=1.1, size=0.34)
        path(M, [(D.f, M.x, 0.0), (D.f + 10, M.x + 30, 44.0)], e='out')
        sfx('tech/propulseurs/reacteur_decollage_01', 0.35, start=0.4, dur=0.8, fi=0.05, fo=0.3, align=False, at=M)
        dust(M.x, 0, 'dust_m', layer='under', dur=14)
        zc = 6.5
        cut('il décolle', 'PE', M.x - 30, cam.cyg(zc) + 18, zc, hc=36, auto_hc=True)
        cam.follow(M, E, z=zc, sp=0.25, sz=0.2, offy=10)
        yield 10
        b0 = nextb(0.5, 4)
        ex_list = [E.x]
        for j in range(4):
            fsh = F(b0 + j * 0.75)

            def shoot(fsh=fsh, j=j):
                yield from til(fsh - 4)
                M.play('tir_mitrailleuse_en_vol', fps=0, loop='once', air=True)
                M.t = 0.0; M._set()
                yield 2
                M.t = 1.0; M._set()
                lr_, lh_ = M.sh.lead_point(M.gk, M.faces, M.air)
                sx_, sy_ = M.x + M.face * lr_, M.y + lh_
                tx_ = E.x; ty_ = 4.0
                D.fx('beam', 5, 'over', x=sx_, y=sy_, ang=math.degrees(math.atan2(ty_ - sy_, tx_ - sx_)), ln=math.hypot(tx_ - sx_, ty_ - sy_), w=3.0,
                     grow=2, scheme='red', fade=3)
                sfx(pick('tech/lasers/blaster_ressort'), 0.6, at=M)
                yield 2
                # Evan a déjà filé : l'impact au sol là où il était
                ox = E.x
                E.x = ox + (-34 if j % 2 == 0 else 30)
                D.fx('streak', 5, 'over', x=ox, y=E.mid, x2=E.x, y2=E.mid, w=6, scheme='blue', alpha=0.9)
                E.play('sprint', fps=24, loop='loop'); E.face = 1 if E.x > ox else -1
                E.trail_n = 3; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.5
                D.fx('puff', 18, 'over', x=ox, y=2, kind='fire_m', scale=0.8, vy=0.4)
                D.fx('debris', 22, 'over', x=ox, y=2, n=12, speed=0.03 * U(), ang=90, spread=120, pal='rock', size=0.7, g=0.004 * U())
                decal('cour', 'scorch', ox, 0, 12)
                cam.shake(22, 6)
                sfx(pick('puissance/explosions/explosion_petite'), 0.7, at=ox)
                sfx(pick('combat/whoosh/dash_ultra_rapide'), 0.45, at=E)
                TL['esquives'].append(dict(image=D.f, attaquant='metallix', cible='evan', coup='tir du canon'))
            now(shoot(), 'fx')
        yield from til(F(b0 + 3 * 0.75) + 6)
        E.trail_n = 0
        # il bondit : homing attack VERS LE HAUT dans le ventre du robot en vol
        E.pose('neutre_profil'); E.face = 1 if M.x > E.x else -1
        b1 = nextb(0.5, 8)
        t = fight([
            H_(E, 'homing_vers_le_haut', 0.0, M, p=3, r='hurt', y=24.0, frm=46, ant=8, vpose='vol', note='homing vers le haut : il tombe',
               cam=camf(E, M, 9.0, label='homing haut', dy=14.0),
               proj=lambda side: (M.pose('recule_en_fente'), path(M, [(D.f, M.x, M.y), (D.f + 9, M.x - side * 40, 0.0)], e='in'),
                                  S.homing_lock(M, dur=20))),
        ], b1)
        S.homing_lock(M, dur=8)
        yield from D.join(t)
        M.air = False; M.y = 0.0
        dust(M.x, 0, 'dust_l', layer='under', dur=18); cam.shake(40, 8)
        sfx(pick('combat/chutes/impact_sol_lourd'), 0.8, at=M, coup=3)
        record(M, M, 'sol', 3, 'hurt', -1, 'Metallix retombe', kind='chute')
        E.play('boule_saut', fps=20, loop='loop', air=True)
        path(E, [(D.f, E.x, E.y), (D.f + 8, E.x - 26, 0.0)], e='out')
        yield 8
        E.pose('neutre_profil'); E.air = False; E.y = 0
        # ================== P16 : spin dash contre la garde (frottement), garde brisée ; homing ×2 -> le pied de la tour
        phrase('Evan P16 : spin dash, homing attacks, la tour')
        M.pose('garde'); M.face = -1 if E.x < M.x else 1
        E.face = 1 if M.x > E.x else -1
        zsd = 10.0
        cut('spin dash', 'PM', (E.x + M.x) / 2, cam.cyg(zsd) + 6, zsd, hc=26, auto_hc=True)
        cam.follow(E, M, z=zsd, sp=0.35, sz=0.2, offy=5)
        E.play('spin_dash_boule_etiree', fps=24, loop='loop', air=False)
        for k_ in range(0, 10, 3): D.fx('puff', 10, 'under', x=E.x - E.face * 6, y=0, kind='dust_s', vx=-E.face * 1.0, delay=k_, scale=0.5)
        sfx(pick('puissance/charge/montee_puissance'), 0.4, dur=0.5, fo=0.15)
        yield 10
        side = -E.face                      # côté d'Evan par rapport à Metallix (-1 : à gauche)
        x_far = E.x
        E.x = M.x + side * 60.0                # distance de contact AU PIXEL de la boule contre la garde (2 à 6 px)
        while gap_px(E, M) < 3 and abs(E.x - M.x) > 4: E.x -= side * 0.25
        dtouch = abs(E.x - M.x); E.x = x_far
        x_touch = M.x + side * dtouch
        D.go(D.move(E, x=x_touch, dur=4, e='in'))
        yield 4
        # frottement : 20 images de boule contre la garde ; Metallix recule pied à pied, étincelles vers le haut-arrière
        record(E, M, 'spin_dash', 2, 'block', -1, 'spin dash contre la garde', kind='frottement')
        cam.shake(55, 8)
        sfx(pick('combat/parades/parade_lourde'), 0.8, at=M, coup=3)
        sfx(pick('puissance/metal/metal_crissement'), 0.6, at=M, dur=0.75, fo=0.2)
        cut('frottement', 'GP x2', x_touch - side * 6, 16.0, 20.0, hc=20)
        cam.to(20, 'lin', cx=x_touch - side * 16)

        def grind():
            for i in range(20):
                M.x -= side * 0.5; E.x = M.x + side * dtouch
                hx_ = E.x - side * (dtouch * 0.45); hy_ = 12.0
                D.fx('sparks', 6, 'over', x=hx_, y=hy_, n=5, speed=0.03 * U(), scheme='fire', ang=90 + side * 50, spread=40, g=0.003 * U())
                if i % 3 == 0: D.fx('puff', 10, 'under', x=M.x - side * 3, y=0, kind='dust_s', scale=0.6, vx=-side * 0.6)
                if i % 2 == 0: cam.shake(10, 3)
                yield 1
        now(grind(), 'fx')
        yield 20
        # garde brisée
        hx_, hy_ = E.x - side * (dtouch * 0.45), 14.0
        record(E, M, 'spin_dash', 3, 'hurt', -1, 'garde brisée', kind='frottement')
        M.pose('recule_en_fente')
        hitfx(M, hx_, hy_, 3, 'blue', 0 if side < 0 else 180)
        tint(M, SEQ[3]); S.core_blip(M, dur=8, peak=1.0)
        white(1)
        freeze(6)
        for nm, vol in snd_for(E, M, 3, 'hurt'): sfx(nm, vol, at=M, coup=3)
        yield 7
        E.play('boule_saut', fps=20, loop='loop', air=True)
        path(E, [(D.f, E.x, 0.0), (D.f + 8, E.x + side * 30, 34.0)], e='out')
        slide(M, -side * 46.0, 10)
        cut('garde brisée', 'PM', M.x + side * 14, cam.cyg(9.0) + 12, 9.0, hc=30, auto_hc=True)
        cam.follow(M, E, z=9.0, sp=0.35, sz=0.2, offy=10)
        yield 8
        # homing ×2 : le premier le fait glisser, le second l'encastre dans le pied de la tour
        S.homing_lock(M, dur=12)
        sfx('tech/bips/gache_electrique_02', 0.3, at=M, dur=0.3, fo=0.1)
        E.face = -side

        def proj_h1(sd):
            M.pose('recule_en_fente')
            slide(M, -sd * 70.0, 14)
            cam.follow(M, z=9.0, sp=0.33, sz=0.0, offx=-sd * 24, offy=8)
            E.play('boule_saut', fps=20, loop='loop', air=True)
            path(E, [(D.f, E.x, E.y), (D.f + 9, E.x + sd * 18, 38.0)], e='out')
        b2 = nextb(0.5, 6)
        t = fight([
            H_(E, 'homing_attack', 0.0, M, p=3, r='hurt', y=10.0, cu=False, proj=proj_h1, note='homing 1 : il glisse', ant=8),
        ], b2)
        yield from D.join(t)
        # la tour : homing 2 -> cratère dans le mur
        set_view('tour')
        show(E, M)
        M.pose('recule_en_fente'); M.face = 1 if side > 0 else -1; M.x = TOUR_MX; M.y = 0; M.d = 0.0
        sd2 = 1 if M.face < 0 else -1          # côté d'où vient Evan (devant le mur, la tour derrière Metallix)
        M.face = -1; sd2 = -1
        E.x = TOUR_MX - 70; E.y = 36.0; E.d = -30.0
        E.play('boule_saut', fps=20, loop='loop', air=True)
        z15b = 7.5
        cut('tour', 'PM', TOUR_MX - 22, cam.cyg(z15b) + 14, z15b, hc=34, auto_hc=True)
        D.go(D.move(E, d=0.0, dur=8, e='in')) if False else None

        def ed():
            for i in range(8):
                E.d = -30.0 * (1 - (i + 1) / 8.0); yield 1
        now(ed(), 'fx')

        def proj_tour(sd):
            decal('tour', 'mur_cratere', M.x + 5, 30, 28)
            decal('tour', 'dirt', M.x, -4, 16)
            D.fx('ring', 12, 'under', x=M.x + 3, y=24, d=10.0, r0=3, r1=34, flat=1.0, width=3.0, alpha=0.85, color=(235, 240, 255))

            def push_in():
                for (dxp, y_, d_) in ((2.0, 3.5, 5.0), (3.5, 7.0, 9.5)):
                    M.x = TOUR_MX + dxp; M.y = y_; M.d = d_; yield 1
            now(push_in(), 'fx')
            M.shadow = False
            D.fx('debris', 34, 'over', x=M.x + 6, y=30, d=8.0, n=18, speed=0.05 * U(), ang=40, spread=80, pal='rock', size=0.8, g=0.005 * U())
            dust(M.x + 16, 2, 'dust_l', vx=0.8, dur=24, layer='under')
            sfx(pick('combat/chutes/impact_mur'), 0.9, at=M, coup=4)
            sfx('puissance/debris/impact_mur_pierre_01', 0.8, f=D.f + 2, at=M)
            sfx(pick('puissance/debris/retombee_pierres'), 0.5, f=D.f + 10, at=M)
            cam.follow(M, z=7.0, sp=0.3, sz=0.2, offx=-30, offy=10)
            E.play('boule_saut', fps=20, loop='loop', air=True)
            path(E, [(D.f, E.x, E.y), (D.f + 10, E.x - 60, 30.0), (D.f + 20, TOUR_MX - 150, 0.0)], e='out')
        b3 = nextb(0.5, 6)
        t = fight([
            H_(E, 'homing_attack', 0.0, M, p=4, r='hurt', y=6.0, side=-1, nb=True, big=1.1, proj=proj_tour, ant=6, push=False,
               note='homing 2 : encastré dans le pied de la tour', back=False),
        ], b3)
        yield from D.join(t)
        yield 6
        E.pose('neutre_profil'); E.air = False; E.y = 0
        # ================== Darky ; la copie ; « …Hein ? »
        set_view('cour')
        show(DK)
        DK.face = 1; DK.pose('secoue_le_poing', k=0); DK.d = 0.0
        S.rim(DK, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        gp(DK, 16.0, push=1.05, dur=42, taille=0.8, tete=0.16, label='PM Darky', val='PM')   # plan moyen : le poing cache sa bouche
        line('darky', 'VAS-Y EVAN, DÉFONCE-LE !!!', pos='cri', voix='voix/darky_0603_2')
        frames_at(DK, 'secoue_le_poing', [(D.f, 0), (D.f + 7, 1)])
        yield 42
        S.rim(DK, **RIM_CHAUD); DK.d = D_DARKY
        set_view('tour')
        show(E, M)
        M.sx = M.sy = 1.0; M.rot = 0; M.d = 0.0; M.shadow = True
        M.pose('face_tete_basse'); M.face = 1; M.x = TOUR_MX + 3; M.y = 7.0
        copy_insert(50, 'VITESSE DU PROPRIÉTAIRE', 'evan', list(COPIED), list(COPIED) + ['evan'], f_switch=24)
        COPIED.append('evan')
        yield 42
        M.pose('face')
        eps = M.sh.eye_points(M.gk, M.faces, M.air)
        S.eyes(M, 1.0, dur=6, streak=0.6)
        for (ex, ey) in eps: D.fx('flare', 10, 'over', x=M.x + M.face * ex, y=M.y + ey, size=70, scheme='red')
        sfx('tech/servos/servo_moyen_45deg', 0.4, at=M)
        sfx('puissance/electricite/decharge_tesla_02', 0.3, at=M)
        yield 8
        show(E, M)
        E.pose('choque'); E.face = 1; E.x = TOUR_MX - 150; E.y = 0; E.air = False; E.d = 0.0
        S.rim(E, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        gp(E, 36.0, sx=0.28, eye=0.30, push=1.02, dur=38)
        yield 1
        line('evan', '…Hein ?')
        yield 37
        S.rim(E, **RIM_CHAUD)
        # ================== écran partagé : la même vitesse ; la vitre se brise
        phrase('écran partagé')
        show(E, M)
        E.noblur = M.noblur = True
        E.warp(200, 0); E.face = 1; E.play('sprint', fps=24, loop='loop'); E.air = False
        E.trail_n = 3; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.45; E.trail_step = 1
        M.sx = M.sy = 1.0; M.face = -1; M.pose('fonce_en_vol', k=1); M.air = True; M.warp(TOUR_MX - 4, 12); M.shadow = True; M.d = 0.0
        M.trail_n = 3; M.trail_sil = (40, 30, 225); M.trail_alpha = 0.45; M.trail_step = 1
        n19 = 84
        zL, zR = 16.0, 15.0
        Lc = D.panel(cx=E.x, z=zL); Rc = D.panel(cx=M.x, z=zR)
        Lc.follow(E, z=zL, sp=0.9, offx=0.0, snap=True); Rc.follow(M, z=zR, sp=0.9, offx=0.0, snap=True)
        D.split_diag(Lc, Rc, ang=7.0, white={0: 1}, show=[[E], [M]])
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan='split', label='écran partagé', valeur='PM x2', z=zL, vue=VIEW[0]))
        t_e = D.go(D.move(E, dx=900, dur=n19, e='in'))
        t_m = D.go(D.move(M, dx=-900, dur=n19, e='in'))
        D.fx('trail', n19, 'under', attach=E, off=(0, E.mid), len=10, w=8, scheme='blue', alpha=0.75)
        D.fx('trail', n19, 'under', attach=M, off=(0, M.mid * 0.4), len=10, w=8, scheme='red', alpha=0.75)
        S.thrusters(M, n19, power=1.0, size=0.3)
        S.dusty(E, n19 - 2, every=3, k='dust_s', back=6)
        sfx('puissance/debris/eboulis_gravats_01', 0.6, pan=0.55, dur=1.4, fo=0.6)
        sfx('tech/propulseurs/chalumeau_oxy_allumage_01', 0.45, pan=0.6, start=0.25, dur=2.6, fo=0.8, align=False)
        sfx('combat/whoosh/dash_ultra_rapide_05', 0.9, f=D.f + 6, pan=-0.6)
        sfx('combat/whoosh/dash_ultra_rapide_04', 0.9, f=D.f + 10, pan=0.6)
        yield 30
        Lc.to(36, 'io', offx=-9.0); Rc.to(36, 'io', offx=9.0)
        D.go(D.split_set(36, push=0.6, e='io'))
        sfx('combat/whoosh/whoosh_lourd_01', 0.8, f=D.f + 26, pan=0.0)
        yield n19 - 30 - 2
        xt_, xb_ = D._split_line(D.split2)
        D.split_break(dur=9, crack=2, power=1.4, at=((xt_ + xb_) / 2 + (xb_ - xt_) * 0.06, H * 0.56))
        sfx('puissance/verre/vitre_brisee_01', 1.0)
        sfx('puissance/verre/eclats_retombent_02', 0.5, f=D.f + 12)
        yield 2
        # ================== P17 : le combo de Metallix avec SES coups, à la vitesse copiée ; Evan au sol
        phrase('Metallix P17 : le combo à la vitesse copiée')
        set_view('cour')
        D.panels.clear()
        t_e.alive = False; t_m.alive = False
        E.noblur = M.noblur = False
        show(E, M, L, A, K, DK, HN)
        K.pose('sonne_etoiles'); K.x = X_PIL + 13; K.d = 0.0
        DK.pose('poings_leves_dents_serrees'); DK.x = X_DARKY; DK.d = D_DARKY
        L.x = X_LUNA; L.d = D_LUNA; L.pose('a_plat_ventre', k=2); L.face = -1
        E.x = 10.0; E.y = 0; E.face = 1; E.pose('neutre_profil'); E.air = False
        M.x = 60.0; M.y = 0; M.face = -1; M.air = False; M.pose('garde'); M.shadow = True
        M.trail_n = 0
        handheld(150, amp=5.0)

        def proj_evan(side):
            x0 = E.x; f0 = D.f
            frames_at(E, 'projete_culbute', [(f0, 0), (f0 + 2, 1), (f0 + 4, 2), (f0 + 6, 3), (f0 + 8, 4), (f0 + 10, 5)], air=True)

            def fl():
                for i in range(1, 13):
                    u = i / 12.0
                    E.x = x0 - side * 70.0 * ease(u, 'out'); E.y = 6.0 + 10.0 * 4 * u * (1 - u) - 6.0 * u
                    yield 1
                E.y = 0.0; E.air = False
                frames_at(E, 'touche_tombe_assis_sonne', [(D.f, 1), (D.f + 3, 2), (D.f + 6, 3), (D.f + 10, 4)])
                slide(E, -side * 24.0, 12)
                sfx(pick('combat/chutes/chute_corps_sol'), 0.6, at=E)
                cam.shake(25, 7)
            now(fl())
            cam.follow(E, z=9.5, sp=0.3, sz=0.25, offx=-side * 10)
            sfx(pick('combat/whoosh/whoosh_lourd'), 0.5, at=E)
        t = fight([
            H_(M, 'coup_de_genou', 0.0, E, p=2, r='hurt', y=3.0, frm=40, cam=camf(M, E, 13.0, label='M genou'), blink=True, blink_sch='red'),
            H_(M, 'direct_en_fente', 0.75, E, p=2, r='hurt'),
            H_(E, 'coup_de_pied_haut', 1.5, M, p=2, r='block', cam=camf(E, M, 15.0, label='E pare', roll=3)),
            H_(M, 'second_direct', 2.25, E, p=2, r='hurt'),
            H_(M, 'coup_de_sabres', 3.0, E, p=3, r='hurt', side=-1 if E.x < M.x else 1, blink=True, blink_sch='red',
               note='sabres violets (vitesse copiée)', scheme='purple'),
            H_(M, 'coup_de_pied_saute', 4.5, E, p=4, r='hurt', y=4.0, nb=True, proj=proj_evan, note="coup de pied sauté : Evan s'envole",
               cam=camf(M, E, 11.0, label='M final', roll=-3), back=False),
        ])
        yield from D.join(t)
        yield 10
        E.pose('etourdi_etoiles')
        # Metallix s'élève en vol stationnaire au-dessus d'eux
        M.pose('vol'); M.air = True; M.face = -1
        S.thrusters(M, 30, power=0.9, size=0.34)
        path(M, [(D.f, M.x, M.y), (D.f + 22, M.x + 2.0, 26.0)], e='out')
        sfx('tech/propulseurs/reacteur_decollage_01', 0.22, start=0.4, dur=0.8, fi=0.05, fo=0.3, align=False, at=M)
        yield 16

    def sec_fin():
        phrase('fin : « Merci pour la vitesse. »')
        X_EV_SOL = E.x
        X_MET_POSE = X_EV_SOL + 110.0
        set_view('plongee')
        show(E, K, M, L, A, DK, HN)
        E.pose('etourdi_etoiles'); E.face = 1; E.y = 0; E.d = 0.0
        K.pose('sonne_etoiles'); K.face = 1; K.x = X_PIL + 13; K.y = 0
        A.pose('affale_contre_mur'); A.face = 1; A.x = X_ASH; A.d = D_ASH
        L.pose('a_plat_ventre', k=2); L.face = -1; L.x = X_LUNA; L.d = D_LUNA
        DK.pose('surprise_main_tendue'); DK.face = 1; DK.x = X_DARKY; DK.d = D_DARKY
        HN.pose('regard_en_coin'); HN.x = X_HAN; HN.d = D_HAN
        M.pose('vol'); M.face = -1; M.air = True; M.d = 0.0
        M.shadow = dict(flat=0.55, amt=2.0)
        m21 = (M.x, M.y)
        cxg = (X_PIL + X_MET_POSE) / 2 - 22
        z21 = 5.0
        cut('plongée', 'PE plongée', cxg, de.cy_plongee(z21, 0.70), z21, hc=560)
        cam.to(54, 'io', hc_base=470, cy=de.cy_plongee(5.4, 0.74), z=5.4, cx=cxg + 4)
        path(M, [(D.f, m21[0], m21[1]), (D.f + 44, X_MET_POSE, 0.0)], e='io')
        S.thrusters(M, 46, power=1.0)
        de.feuilles(D, 54, X_MET_POSE, 4, 0, n=18, souffle=2.6, vent=0.15, chute=0.18, etendue=(70, 8, 110), vue='plongee', delay=16)
        sfx('puissance/vent/souffle_propulseur_01', 0.15, dur=1.4, fi=0.3, fo=0.6, at=M)
        sfx('puissance/grondements/grondement_fond_01', 0.15, dur=1.8, fi=0.4, fo=0.8, align=False)
        yield 44
        M.play('se_pose', fps=6, loop='once', air=False); M.y = 0
        dust(M.x + 6, 0, 'dust_m', vx=0.6, dur=16); dust(M.x - 6, 0, 'dust_m', flip=True, vx=-0.6, dur=16)
        sfx('tech/pas_robot/pas_metal_beton_05', 0.3, f=D.f + 1, at=M)
        yield 10
        # GP contre-plongée « Merci pour la vitesse. »
        set_view('cour')
        show(M)
        M.pose('face_tete_haute'); M.face = 1; M.x = X_MET_POSE; M.y = 0; M.air = False; M.sx = M.sy = 1.0; M.shadow = True
        S.rim(M, '#cfe6ff', amt=0.9, light=(0.0, 1.0), width=1, halo=0.45)
        S.core(M, 0.95, dur=2)
        S.core_pulse(M, n=2, period=36, peak=1.0, base=0.75)
        S.eyes(M, 0.8, dur=2)
        cut('Merci', 'GP contre-plongée', M.x + 1.0, 25.0, 38.0, hc=-6.0, roll=5.0, kind='gros')
        D.kit['cadre'] = M; D.kit['sx_parle'] = 0.5
        cam.to(74, 'io', z=41.5, cy=26.0, roll=2.0)
        sfx('puissance/electricite/bourdonnement_ht_03', 0.12, dur=2.4, fi=0.3, fo=0.8, at=M)
        yield 6
        line('metallix', 'Merci pour la vitesse.', yc=940)
        yield 42
        # réaction muette : Darky, sous le préau, n'en revient pas
        S.rim(M, **RIM_M)
        show(DK, HN)
        DK.x = X_DARKY; DK.face = 1; DK.pose('surprise_main_tendue')
        gp(DK, 28.0, push=1.04, dur=26)
        sfx('puissance/electricite/bourdonnement_ht_03', 0.08, dur=0.9, fi=0.1, fo=0.4)
        yield 26
        # Ink, dans l'encadrement de la fenêtre brisée de #général
        set_view('facade')
        show(I)
        I.x = -4.0; I.y = 0.0; I.face = 1; I.shadow = False; I.d = 0.0
        I.pose('reflexion_de_face')
        S.rim(I, '#ffd9a0', amt=0.5, light=(0.0, 1.0), width=1, halo=0.25, keep_outline=True)
        cut('fenêtre', 'PM (la fenêtre)', 30.0, 32.0, 11.0, hc=28)
        cam.to(12, 'io', zmul=1.06, cx=26.0)
        de.premier_plan(D, 12, 'facade', 'crepuscule', objets=[('cartable', 0.07, 0.62, False, 1.03), ('eclats', 0.42, 0.74, False, 1.0),
                                                               ('pile', 0.93, 0.6, True, 1.04)], mise_au_point=('avant', 0, 1, 9))
        yield 12
        cx23, cy23 = frame_on(I, 60.0, sx=0.36, eye=0.40, eye_k=0.50)
        cut('Ink', 'GP', cx23, cy23, 60.0, hc=24, kind='gros')
        D.kit['cadre'] = I; D.kit['sx_parle'] = 0.36
        S.rim(I, '#ffd9a0', amt=0.35, light=(0.0, 1.0), width=1, halo=0.06, keep_outline=True)
        D.post['bloom_gain'] = 0.15
        cam.to(84, 'lin', zmul=1.04)
        de.premier_plan(D, 84, 'facade', 'crepuscule', objets=[('eclats', 0.80, 0.70, False, 1.02)])
        line('ink', 'Il copie ce qui le touche. Un par un.', x=1390, maxw=1000)
        D.fx('shade', 84, 'under', y0=0.62, y1=0.92, amt=0.72, x0=0.48, x1=0.98)
        yield 26
        ex_i, ey_i = eye_of(I)
        D.fx('flare', 34, 'over', x=ex_i, y=ey_i, size=40, scheme='cyan')
        sfx('ambiance/papier/page_tournee_02', 0.25)
        yield 22
        D.post.pop('bloom_gain', None)
        # « Un par un. » : son noyau, qui bat (les copies)
        set_view('cour')
        show(M)
        M.x = X_MET_POSE; M.y = 0; M.face = -1; M.air = False; M.pose('face'); M.d = 0.0
        S.core(M, 0.9, dur=2); S.core_pulse(M, n=1, period=30, peak=1.0, base=0.7)
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        cut('noyau', 'TGP torse', M.x + M.face * cxc + 0.17 * W / 40.0, M.y + cyc + 1.5, 40.0, hc=14, kind='gros')   # noyau au tiers gauche (texte à droite)
        cam.to(36, 'lin', zmul=1.06)
        sfx('puissance/electricite/bourdonnement_ht_03', 0.12, dur=1.2, fi=0.1, fo=0.4, at=M)
        yield 36
        # TGP Evan, ramassé tête basse
        set_view('cour')
        show(E)
        E.x = X_EV_SOL; E.y = 0; E.face = 1; E.d = 0.0; E.air = False; E.pose('accroupi')
        S.rim(E, **dict(RIM_CHAUD, amt=0.45, halo=0.1))
        z24 = 30.0
        bx0, bx1, by0, by1 = bbox(E)
        cx = E.x - (0.34 - 0.5) * W / z24; cy = by1 - (540 - 70) / z24
        cut('Evan tête basse', 'TGP', cx, cy, z24, hc=14, kind='gros')
        D.kit['cadre'] = E; D.kit['sx_parle'] = 0.5
        cam.to(84, 'lin', z=z24 * 1.04, cx=cx + 3.0)
        de.feuilles(D, 84, E.x + 26, 22, -70, n=4, souffle=0.25, vent=-0.45, chute=0.10, etendue=(40, 16, 30), taille=1.3)
        yield 2
        line('evan', 'Putain… elle est solide, la boîte de conserve.')
        yield 44
        S.rim(E, **RIM_CHAUD)
        # Metallix le toise (contre-plongée)
        show(M, E)
        M.pose('tete_vers_camera'); M.face = -1
        gp(M, 30.0, push=1.05, dur=38, hc=-4.0, roll=-3.0)
        sfx('tech/servos/servo_moyen_45deg', 0.35, f=D.f + 10, at=M)
        yield 38
        # la lance : il lève la main, elle se forme, il la pointe sur Evan ; il fonce sur nous -> noir
        phrase('fin : la lance')
        show(E, K, M, L, A, DK, HN)
        S.rim(M, **RIM_M)
        M.pose('neutre'); M.face = -1; M.x = X_MET_POSE; M.y = 0; M.sx = M.sy = 1.0; M.air = False; M.d = 0.0; M.shadow = True
        S.core(M, 0.8, dur=1); S.eyes(M, 0.7, dur=1)
        E.pose('accroupi'); E.x = X_EV_SOL; E.face = 1; E.d = 0.0
        z25 = 6.0
        cut('lance PE', 'PE de groupe', (X_PIL + 13 + X_MET_POSE) / 2 - 18, cam.cyg(z25) + 4, z25, hc=34, auto_hc=True)
        cam.to(20, 'lin', zmul=1.03)
        yield 5
        M.play('leve_la_main', fps=8, loop='once')
        sfx('tech/servos/servo_gros_90deg_a', 0.45, at=M)
        yield 6
        M.pose('leve_la_main', k=1)
        lr, lh = M.sh.lead_point(M.gk, M.faces, M.air)
        tx_, ty_ = E.x, E.y + 10.0
        ang_aim = math.degrees(math.atan2(ty_ - (M.y + lh + 4), tx_ - (M.x + M.face * lr)))
        SP_FORM, SP_TURN = 20, (36, 46)
        spear1 = D.fx('spear_px', F_NOIR - D.f, 'over', attach=M, off=(lr - 1.0, lh + 1.0), ang=90.0, ang_to=ang_aim, turn=SP_TURN,
                      len=28.0, w=2.0, form=SP_FORM, px=M.sh.scale, scheme='chaos', glow=1.0, palm=(M.x + M.face * lr, M.y + lh))
        spear1['keep'] = True
        sfx(pick('puissance/charge/montee_puissance'), 0.55, dur=2.4, fi=0.1, fo=0.4)
        sfx('puissance/electricite/arc_continu_01', 0.3, f=D.f + 10, dur=3.0, fi=0.3, fo=0.5)
        yield 10
        palm = (M.x + M.face * lr, M.y + lh)
        cut('main lance', 'GP main + lance', palm[0] - 3, palm[1] + 0.32 * H / 30.0, 30.0, hc=14, keep=(spear1,))
        cam.to(28, 'lin', zmul=1.05)
        emitter(20, 3, lambda i: cam.shake(5 + i * 0.25, 4))
        yield 26
        M.pose('main_tendue_tete_basse')
        lr2, lh2 = M.sh.lead_point(M.gk, M.faces, M.air)
        spear1['off'] = (lr2 - 1.0, lh2 + 1.0)
        spear1['p']['palm'] = (M.x + M.face * lr2, M.y + lh2)
        cut('lance vers Evan', 'PM à deux (caméra basse)', (E.x + M.x) / 2 + 14, cam.cyg(11.0) + 5, 11.0, hc=12, keep=(spear1,))
        cam.to(30, 'io', zmul=1.12, cx=(E.x + M.x) / 2 + 20)
        sfx('tech/servos/servo_moyen_45deg', 0.4, at=M)
        yield 30
        E.d = -44.0
        cut('amorce Evan', 'PM amorce (par-dessus Evan)', (E.x + M.x) / 2 + 5, cam.cyg(10.0) + 10, 10.0, hc=26, keep=(spear1,))
        cam.to(20, 'lin', zmul=1.03)
        sfx('puissance/electricite/gresillement_01', 0.3, dur=1.2, fo=0.3)
        n_am = F_NOIR - 22 - D.f
        if not 16 <= n_am <= 40: kit.avertir(D, f'[fin] plan amorce de {n_am} images (B_END à régler : 16..40)')
        yield from til(F_NOIR - 22)
        # il fonce vers nous, lance en avant ; ses yeux remplissent l'écran
        M.pose('face_vol_griffes'); M.face = -1; M.air = True; M.y = 6.0; M.d = 0.0; M.noblur = True
        M.persp = True
        lr3, lh3 = M.sh.lead_point(M.gk, M.faces, M.air)
        eps = M.sh.eye_points(M.gk, M.faces, M.air)
        ex = sum(p[0] for p in eps) / len(eps); ey = sum(p[1] for p in eps) / len(eps)
        S.eyes(M, 1.0, dur=4, streak=1.0); S.core(M, 1.0, dur=4)
        S.thrusters(M, F_NOIR - D.f, power=1.4, size=0.4)
        n25 = F_NOIR - D.f
        glow_ = D.fx('orb', n25 + 1, 'under', attach=M, off=(0.0, 16.0), r=10.0, scheme='fire', alpha=0.55)
        D.fx('lines_r', n25, 'under', sx=W / 2, sy=H * 0.45, n=60, inner=0.30, alpha=0.55, fadein=3)
        sfx('tech/propulseurs/reacteur_decollage_01', 0.45, start=0.3, dur=0.64, fi=0.3, fo=0.12, align=False)
        sfx('combat/whoosh/dash_ultra_rapide_03', 0.5, f=F_NOIR - 8, dur=0.18, fo=0.08)
        sfx('combat/whoosh/whoosh_lourd_01', 0.8, f=F_NOIR - 3, dur=0.27, fo=0.07)
        sfx('puissance/explosions/explosion_lointaine_01', 0.9, f=F_NOIR, dur=0.93, fo=0.55)
        de_ = abs(eps[0][0] - eps[1][0]) if len(eps) > 1 else 4.0
        z0d = cam.z * cam.zmul
        s_end = min(9.0, 0.62 * W / ((de_ + 3.0) * z0d * 1.25))
        sx0, sy0 = Cam(*cam.tup()).w2s(M.x + M.face * ex, M.y + ey)
        cam.free(); cam.tw.clear(); cam.z = z0d; cam.zmul = 1.0
        cxd = cam.cx; cyd = cam.cy
        from engine.render import depth_cam as _dc
        ce2, _ = _dc(Cam(*cam.tup()), E.d, D.bg)
        ex_s, ey_s = ce2.w2s(E.x, E.y + 14.0)

        def dash():
            for i in range(1, n25 + 1):
                u = i / n25
                s = 1.0 + (s_end - 1.0) * ease(u, 'in3')
                M.sx = M.sy = s
                zc = z0d * (1.0 + 0.20 * ease(u, 'io'))
                cam.z = zc
                tsx = sx0 + (W / 2 - sx0) * ease(u, 'io'); tsy = sy0 + (H * 0.40 - sy0) * ease(u, 'io')
                wx = cxd + (tsx - W / 2) / zc; wy = cyd - (tsy - H / 2) / zc
                M.x = wx - M.face * ex * s; M.y = wy - ey * s
                glow_['p']['r'] = 10.0 * s; glow_['off'] = (0.0, 16.0 * s)
                spear1['off'] = ((lr3 - 1.0) * s, (lh3 + 1.0) * s)
                spear1['p']['px'] = M.sh.scale * s
                hx_, hy_ = Cam(cxd, cyd, zc, 0.0, cam.hc).w2s(M.x + M.face * (lr3 - 1.0) * s, M.y + (lh3 + 1.0) * s)
                a_ = math.degrees(math.atan2(-(ey_s - hy_), ex_s - hx_))
                spear1['p']['ang'] = spear1['p']['ang_to'] = a_
                spear1['p'].pop('palm', None)
                if i % 3 == 0: cam.shake(3 + 8 * u, 4)
                yield 1
        now(dash(), 'fx')
        yield from til(F_NOIR)
        # coupe au noir
        D.bg = dict(kind='void', top='#000000', bottom='#000000')
        D.decals = ()
        D.post.pop('grade', None)
        for a in ALL: a.visible = False
        M.sx = M.sy = 1.0; M.persp = False
        D.post.pop('hud', None)
        cut('noir', 'noir', 0, 0, 4, kind='large')
        yield N

    def main():
        yield from sec_intro()
        yield from sec_ashura()
        yield from sec_luna()
        yield from sec_erzo()
        yield from sec_evan()
        yield from sec_fin()

    kit.musique(D, MUSIC, debut_s=MO, db=0.0, fondu_in=0.05, fondu_out=0.05,
                cles=[(0, -3.0), (F(B_P1) - 2, -3.0), (F(B_P1), 0.0), (F_NOIR - 1, 0.0), (F_NOIR + 1, -60.0)])
    D.run(main())
    rythme(D)
    return D


def rythme(D):
    """mesures : contacts / s (sur toute la scène et sur le temps de combat), coupes / min, temps de dialogue"""
    tl = D.kit['tl']
    imp = [i for i in tl['impacts'] if i.get('type') in ('coup', 'tir', 'multi', 'frottement')]
    cuts = [c for c in tl['coupes'] if 0 < c['image'] < F_NOIR]
    dur = F_NOIR / FPS
    reps = tl['repliques']
    talk = sum(r['duree_images'] for r in reps) / FPS
    # temps de combat = des premières images de chaque phrase de combat jusqu'à la dernière image d'impact + 1 s
    ph = tl['phrases'] + [dict(image=F_NOIR, nom='fin')]
    combat_f = 0
    for p_, q_ in zip(ph[:-1], ph[1:]):
        ii = [i['image'] for i in imp if p_['image'] <= i['image'] < q_['image']]
        if ii: combat_f += min(q_['image'], max(ii) + 30) - min(ii) + 15
    gaps = sorted(np.diff(sorted({c['image'] for c in cuts})).tolist()) if len(cuts) > 2 else []
    tl['rythme'] = dict(duree_s=round(D.N / FPS, 2), contacts=len(imp), contacts_par_s=round(len(imp) / dur, 2),
                        temps_de_combat_s=round(combat_f / FPS, 1), contacts_par_s_combat=round(len(imp) / max(1, combat_f / FPS), 2),
                        coupes=len(cuts), coupes_par_min=round(len(cuts) / (dur / 60.0), 1),
                        plan_median_s=round(float(np.median(gaps)) / FPS, 2) if gaps else None,
                        repliques=len(reps), temps_de_parole_s=round(talk, 1), esquives=len(tl['esquives']),
                        images_blanches=len(tl['images_blanches']), images_nb=len(tl['images_nb']))
    print('  RYTHME', tl['rythme'])


if __name__ == '__main__':
    kit.run(build, NOM, fondu=(0, 0), titre='Scène 6 — Frappez-moi')
