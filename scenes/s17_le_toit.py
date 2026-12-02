"""SCÈNE 17 « Le toit » (story/structure.md §4, 20:50 -> 22:25) — le toit de la tour de l'horloge, nuit violette, le grand
cadran au sol qui décompte (07:10 -> …) ; Erzo et Hanane (force cachée, illisibles) contre Metallix ; Evan, sans aura, court.

  python3 -I scenes/s17_le_toit.py            construit, mixe, rend out/film/s17.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s17_le_toit.py build      construction + timeline + crédits (+ mesures de rythme)
  python3 -I scenes/s17_le_toit.py png [f …]  images de contrôle pleine taille (out/film/s17_controle/) + planche

Déroulé (fiche §4 sc. 17) :
  ARRIVÉE   Metallix seul sur le cadran -> Erzo grimpe la tour à mains nues, se hisse, atterrit poings au sol -> Hanane jaillit de
            la trappe (flash blanc, éclairs verts) -> scan : « ERZO — ERREUR : DONNÉES INTROUVABLES », « HANANE — ERREUR… »
            -> « …Vous n'existez pas. » / « On existe assez pour te péter la gueule. » -> Evan arrive en trombe.
  COMBAT    rafales d'Erzo (force brute, projections), éclairs d'Hanane (« SCANNER : 61 % »… « 38 % »), Metallix ne peut pas les
            viser (« CIBLE INTROUVABLE ») ; Evan, sans aura, tourne autour de lui pour attirer son regard, encaisse, se relève ;
            le poing d'Erzo cratère le toit.
  POP-UP    « Metallix veut vous attribuer le rôle Staff. » ; « Prends-le. Tu redeviens quelqu'un. » ; le curseur hésite sur
            [Accepter] ; très gros plan d'Evan (cœur) ; [Refuser] ; « J'ai jamais eu besoin d'un badge pour te défoncer. »
  12 COUPS  un par temps de la musique (deux phrases de six, chacune conclue par un coup lourd ; le 12e = coup final : il
            traverse le parapet) ; « ARMURE : FISSURÉE » ; « NÉGLIGEABLE, hein ? Là, j'suis assez dans la vidéo ?! »
  RIPOSTE   il arrose tout le toit de ce qu'il a copié (lances du chaos, feu, vitesse : pas besoin de viser) ; puis arrache par
            psychokinésie, à distance, la dalle sous leurs pieds (une zone, pas une cible) et les écrase dessous :
            « Illisibles. Pas incassables. »
  DANGER    Evan à terre ne court plus ; Metallix tourne enfin la tête vers la trappe : dans le puits, une petite silhouette
            qui monte (vue scanner, 38 %) ; « …Il en manque un. »

Rythme (analysis/ref_combat.md §2.3, §3) : moteur de rafale de scenes/s06_frappez_moi.py (recette par poids : anticipation,
arrêt sur image, secousse, étoile, nuage, halo, traits dans le sens du coup, recul / projection suivie, son proportionnel).
Musique : « Dream Raid (Cinematic Action Soundtrack) », Matthew Pablo, CC-BY 3.0, à partir de 26,0 s du morceau : la grande
relance (44,02 s) tombe sur le premier coup ; les accents de phrase (toutes les 6,76 s) portent les gros moments ; la scène
coupe sur l'accent de 112,47 s : LA SCÈNE 18 REPREND LE MORCEAU À 112,47 s (même fichier) pour le continuer.
Compte à rebours : COMPTE0 = 430 (07:10) au début, calculé à partir du numéro d'image.
"""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop as _bd  # noqa: F401  (ordre d'import des décors, comme dans les processus de rendu)
from engine import kit, decor_tour as dt, ui
from engine import s02_match as _s02  # noqa: F401  (effet 's02_force' : la force cachée d'Erzo, lueur orange + ondes)
from engine import s17_toit as _s17  # noqa: F401  (effets de la scène : pilier, dalle, lévitation, fissure, fenêtre « rôle »)
from engine.director import FPS, ease
from engine.camera import Cam
from engine.gfx import W, H

NOM = 's17'
MUSIC = 'assets/music/libres/05_bataille_epique/dream_raid_full.mp3'
MO = 26.0                                    # début du passage utilisé (s)
BEATS = np.load(os.path.join(ROOT, 'work', 's17', 'dream_beats.npy'))   # temps des battements du morceau (s)
_BI = np.arange(len(BEATS), dtype=float)
COMPTE0 = 430                                # 07:10 au début de la scène


def B_T(b):
    """indice de temps (fractionnaire) du morceau -> secondes du morceau"""
    return float(np.interp(b, _BI, BEATS))


def B_OF(t):
    """secondes du morceau -> indice de temps (fractionnaire)"""
    return float(np.interp(t, BEATS, _BI))


def F(b):
    """indice de temps du morceau -> image de la scène"""
    return int(round((B_T(b) - MO) * FPS))


def FA(t_morceau):
    """accent du morceau (s) -> image de la scène"""
    return int(round((t_morceau - MO) * FPS))


A_COMBAT = FA(44.02)        # la relance : premier coup
A2, A3, A4, A5 = FA(50.77), FA(57.53), FA(64.29), FA(71.90)
A_12 = FA(78.66)            # 12e coup de la rafale
A_RIPOSTE = FA(85.42)
A_DALLE = FA(92.17)
A_ECRASE = FA(98.93)
A_PUITS = FA(105.69)
A_FIN = FA(112.47)
N = A_FIN + 1

GRADE_TOIT = dict(kit.GRADE_BG, sat=0.72, mul=(0.78, 0.79, 0.80), highlights=(-8, 10, 14))     # violet désaturé (lisible)
GRADE_PUITS = dict(kit.GRADE_BG, sat=1.0, mul=(0.84, 0.84, 0.86))
RIM_NUIT = dict(color='#e6d4ff', amt=0.55, light=(0.5, 1.0), width=1, halo=0.14, keep_outline=True)
RIM_CHAUD = RIM_NUIT
RIM_M = dict(color='#cfe6ff', amt=0.85, light=(1.0, 0.7), width=1, halo=0.4)
COPIES = ['evan', 'ink', 'ashura', 'luna', 'erzo', 'hanane', 'sasaki', 'darky']
# géographie du toit (x monde ; profondeur d) : la dalle arrachée = dt.TROU (x -268..104, d -138..140), trappe dt.TRAPPE
X_M0 = 70.0
X_K0 = -240.0
X_HN0, D_HN0 = dt.TRAPPE
X_PIL = (-430.0, -352.0)                     # pilier de la tour (escalade)


def build():
    D, S = kit.scene(images=N, vue=dt.bg('toit', 'nuit', compte=COMPTE0), lumiere='nuit')
    D.bg['grade'] = dict(GRADE_TOIT)
    cam = D.cam
    TL = D.kit['tl']
    TL.update(scene=17, titre='Le toit', plans=[], esquives=[], images_blanches=[], images_nb=[], inserts_rec=[], phrases=[],
              compte_a_rebours=dict(debut='07:10', debut_s=COMPTE0), musique_suite=dict(fichier=MUSIC, reprise_s=112.47))
    K = kit.acteur(D, 'erzo', X_K0, face=1, pose='neutre_garde_profil', contour=False)
    HN = kit.acteur(D, 'hanane', X_HN0, face=-1, pose='genoux_flechis', contour=False)
    E = kit.acteur(D, 'evan', 260.0, face=-1, pose='neutre_profil', contour=False)
    M = kit.acteur(D, 'metallix', X_M0, face=-1, pose='neutre', contour=False)
    SA = kit.acteur(D, 'sasaki', 0.0, face=1, contour=False)
    ALL = [K, HN, E, M, SA]
    for a in (K, HN, E, SA): S.rim(a, **RIM_NUIT)
    S.rim(M, **RIM_M)
    M.z = 1
    for a in ALL: a.visible = False
    L = A = DK = None                        # (persos de la scène 6 absents : les outils ne s'en servent pas)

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
        """premier temps de la grille (1 = temps, 0.5 = croche) à partir de D.f + after (indice de temps du morceau)"""
        b = B_OF((D.f + after) / FPS + MO)
        return math.ceil(b / grid - 1e-6) * grid

    dec = {'toit': [], 'puits': []}
    VIEW = ['toit']
    DALLE = [False]

    def toit_variant():
        return dt.variante('toit', 'nuit', dalle=DALLE[0], compte=max(0, COMPTE0 - int(D.f / FPS)))

    def set_view(vue):
        if vue == 'toit':
            D.bg = dict(kind='world', variant=toit_variant(), grade=dict(GRADE_TOIT))
        else:
            D.bg = dt.bg('puits', 'bleu'); D.bg['grade'] = dict(GRADE_PUITS)
        D.post['grade'] = dict(kit.GRADE_POST); D.post['vignette'] = 0.6
        VIEW[0] = vue
        D.decals = tuple(dec.get(vue, ()))
        D.kit['vue'] = vue

    def decal(vue, kind, u, v=0.0, r=30.0):
        D.seed += 1
        dec[vue].append((kind, round(float(u), 1), round(float(v), 1), round(float(r), 1), D.seed))
        if VIEW[0] == vue: D.decals = tuple(dec[vue])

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
    READY = {'hanane': 'genoux_flechis', 'evan': 'neutre_profil', 'erzo': 'neutre_garde_profil', 'metallix': 'garde', 'luna': 'en_garde', 'ashura': 'garde_prete'}
    HURT = {'hanane': 'touchee', 'evan': ('touche_tombe_assis_sonne', 0), 'erzo': 'douleur_encaisse', 'luna': 'touche', 'ashura': ('touche', 1),
            'metallix': 'recule_en_fente'}
    BLOCK = {'metallix': 'garde', 'ashura': ('garde', 0), 'luna': 'en_garde', 'erzo': 'neutre_garde_profil'}
    WT = {1: dict(ant=2, hs=2, shake=(15, 5), R=0.17, rec=0.3, rdur=4, hold=2),
          2: dict(ant=3, hs=4, shake=(30, 7), R=0.22, rec=0.9, rdur=6, hold=5),
          3: dict(ant=6, hs=7, shake=(60, 10), R=0.25, rec=1.3, rdur=9, hold=8),
          4: dict(ant=9, hs=9, shake=(170, 15), R=0.28, rec=1.5, rdur=10, hold=10)}
    RECF = {'hurt': 1.0, 'block': 0.45, 'absorb': 0.0, 'none': 0.0, 'whiff': 0.0}
    SCH = {'hanane': 'green', 'evan': 'blue', 'erzo': 'white', 'ashura': 'red', 'luna': 'fire', 'metallix': 'red'}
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
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), temps_morceau_s=round(MO + D.f / FPS, 3), coup_n=len(TL['impacts']) + 1,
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
                if VIEW[0] == 'toit': decal(VIEW[0], 'sillon', vx0, 0, dxv)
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
        if VIEW[0] == 'toit': decal(VIEW[0], 'sillon', V.x, 0, dx * 0.9)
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

    # ================================================================== OUTILS PROPRES À LA SCÈNE 17
    HURT['metallix'] = 'recule_en_fente'
    HV = {a.char: float(a.sh.stand_h) for a in ALL}

    def each(n, fn, cat='fx'):
        def g():
            for i in range(n):
                fn(i); yield 1
        return now(g(), cat)

    def compte_task():
        while True:
            if VIEW[0] == 'toit' and D.bg.get('kind', 'world') == 'world': D.bg['variant'] = toit_variant()
            yield 1

    def body(a, k=0.58, side=0):
        x0, x1, y0, y1 = kit.bbox(a)
        x = (x0 + x1) / 2 if side == 0 else (x0 if side > 0 else x1)
        return x, y0 + (y1 - y0) * k

    def toward(a, b):
        a.face = 1 if b.x >= a.x else -1

    def hit_on(Att, Vic, hx, hy, p, sch, ang, mv, note='', kind='tir', r='hurt', vafter=None, push=None, react=True):
        """contact d'un tir / d'une onde (recette du poids p) : effets, teinte, sons, arrêt, recul ; -> images d'arrêt"""
        side = 1 if math.cos(math.radians(ang)) > 0 else -1          # sens du coup (+1 : vers la droite)
        if r == 'block':
            if BLOCK.get(Vic.char): setp(Vic, BLOCK[Vic.char])
            D.fx('sparks', 10, 'over', x=hx, y=hy, n=14, speed=0.02 * U(), scheme='gold', ang=ang + 180, spread=120, g=0.002 * U())
            D.fx('hit', 4, 'over', x=hx, y=hy, r=WT[max(1, p - 1)]['R'] * HV[Vic.char], scheme='white', ang=ang, n=9, streaks=5)
            cam.shake(*WT[max(1, p - 1)]['shake'])
            tint(Vic, 'q')
        else:
            if HURT.get(Vic.char): setp(Vic, HURT[Vic.char])
            hitfx(Vic, hx, hy, p, sch, ang)
            tint(Vic, SEQ[p])
        Vic.face = -side
        for nm, vol in snd_for(Att, Vic, p, r): sfx(nm, vol, at=Vic, coup=max(2, p))
        record(Att, Vic, mv, p, r, -1, note, kind=kind)
        hs = WT[p]['hs'] if r != 'block' else 3
        freeze(hs)
        d_ = (push if push is not None else WT[p]['rec'] * HV[Vic.char] * RECF.get(r, 0.0))

        def rec():
            yield hs + 1
            vx0 = Vic.x
            n = WT[p]['rdur']
            for i in range(1, n + 1):
                Vic.x = vx0 + side * d_ * ease(i / n, 'out3'); yield 1
            if d_ >= HV[Vic.char] * 0.6 and Vic.y < 2:
                S.dusty(Vic, 8, every=2, k='skid', back=side * 4)
            yield 4
            if vafter is not None: setp(Vic, vafter)
            elif r in ('hurt', 'block'): rdy(Vic)
        if react: now(rec(), 'fx')
        return hs

    def eclair(f_hit, Vic=None, p=1, cible=None, note='', cam_fn=None, vafter=None, ant=None):
        """l'ÉCLAIR du doigt d'Hanane (sa propre force : vert et blanc) : bras ouverts (r0_7) puis index tendu (r0_8) à f_hit"""
        A_ = HN

        def g():
            a_ = ant or (4 if p < 3 else 8)
            if D.f < f_hit - a_: yield f_hit - a_ - D.f
            if cam_fn: cam_fn()
            tx0 = Vic.x if Vic is not None else cible[0]
            side = 1 if A_.x <= tx0 else -1
            A_.face = side
            A_.play('eclair_du_doigt', fps=0, loop='once'); A_.t = 0.0; A_._set()
            n_ = max(1, f_hit - D.f)
            each(n_, lambda i: D.fx('bolt', 1, 'over', x=body(A_)[0], y=body(A_, 0.5)[1], r=HV['hanane'] * (0.35 + 0.1 * p), n=2 + (p >= 3),
                                     scheme='green'))
            if p >= 3: D.fx('flare', n_, 'over', x=body(A_)[0], y=body(A_, 0.7)[1], size=80, scheme='green')
            sfx(pick('puissance/electricite/arc_electrique'), 0.35 + 0.08 * p, at=A_)
            if D.f < f_hit: yield f_hit - D.f
            A_.t = 1.0; A_._set(); A_.face = side
            lr, lh = A_.sh.lead_point(A_.gk, A_.faces, A_.air)
            sx_, sy_ = A_.x + A_.face * (lr - 1.0), A_.y + lh
            if Vic is not None:
                tx, ty = body(Vic, 0.62, side)
                tx += side * 1.5
            else:
                tx, ty = cible
            ang = math.degrees(math.atan2(ty - sy_, tx - sx_))
            D.fx('bolt', 4 if p < 3 else 7, 'over', x=sx_, y=sy_, x2=tx, y2=ty, scheme='green', n=2 + p)
            D.fx('bolt', 3, 'over', x=sx_, y=sy_, x2=tx, y2=ty, scheme='white', n=1)
            D.fx('flare', 4, 'over', x=sx_, y=sy_, size=40 + 25 * p, scheme='green')
            sfx(pick('puissance/electricite/decharge_tesla'), 0.45 + 0.1 * p, at=Vic or A_)
            if Vic is None:
                D.fx('hit', 5, 'over', x=tx, y=ty, r=9, scheme='green', ang=ang, n=9, streaks=5)
                D.fx('sparks', 12, 'over', x=tx, y=ty, n=12, speed=0.02 * U(), scheme='green', ang=ang + 180, spread=140, g=0.002 * U())
                yield 4
            else:
                hs = hit_on(A_, Vic, tx, ty, p, 'green', ang, 'eclair_du_doigt', note=note, vafter=vafter)
                yield hs + 3
            rdy(A_)
        return now(g(), 'fx')

    def canon(f_hit, tgt, Vic=None, p=2, r='hurt', note='', vafter=None, cam_fn=None, react=True):
        """tir du bras-canon de Metallix (tir_canon_bras : impact = image 3) vers tgt (x, y monde) ; Vic=None : il rate"""
        def g():
            if D.f < f_hit - 6: yield f_hit - 6 - D.f
            if cam_fn: cam_fn()
            side = 1 if M.x <= tgt[0] else -1
            M.face = side
            frames_at(M, 'tir_canon_bras', [(D.f, 0), (D.f + 2, 1), (f_hit - 2, 2), (f_hit, 3), (f_hit + 6, 2)])
            sfx(pick('tech/servos/servo'), 0.3, at=M)
            if D.f < f_hit: yield f_hit - D.f
            lr, lh = M.sh.lead_point(M.gk, M.faces, M.air)
            mx, my = M.x + M.face * lr, M.y + lh
            tx, ty = tgt
            ang = math.degrees(math.atan2(ty - my, tx - mx))
            ln = math.hypot(tx - mx, ty - my)
            D.fx('beam', 4, 'over', x=mx, y=my, ang=ang, ln=ln, w=2.2, scheme='red', grow=1)
            D.fx('flare', 4, 'over', x=mx, y=my, size=70, scheme='red')
            sfx(pick('tech/lasers/decharge_electrique_hp'), 0.5, at=M)
            if Vic is None:
                D.fx('orb', 7, 'over', x=tx, y=ty, r=14, scheme='fire', alpha=0.85)
                D.fx('hit', 6, 'over', x=tx, y=ty, r=16, scheme='fire', ang=ang, n=10, streaks=6)
                D.fx('debris', 22, 'over', x=tx, y=ty, n=10, speed=0.03 * U(), ang=-90, spread=150, pal='rock', size=0.8, g=0.003 * U())
                dust(tx, max(0.0, ty - 8), 'dust_m', dur=18)
                cam.shake(22, 6)
                sfx(pick('puissance/explosions/explosion_seche_proche'), 0.55, at=Vic or M)
                record(M, M, 'tir_rate', 2, 'whiff', -1, note or 'tir raté', kind='rate')
                yield 6
            else:
                hs = hit_on(M, Vic, tx, ty, p, 'red', ang, 'tir_canon_bras', note=note, r=r, vafter=vafter, react=react)
                yield hs + 2
            yield 6
            rdy(M)
        return now(g(), 'fx')

    def projectile(kind, p0, p1, f0, f1, on_hit=None, size=1.0):
        """lance du chaos copiée / boule de feu copiée : une image d'effet par image (le dessin suit le vol)"""
        def g():
            if D.f < f0: yield f0 - D.f
            n = max(1, f1 - D.f)
            ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
            if kind == 'lance': sfx(pick('puissance/teleportation/teleport_whoosh'), 0.35, at=M)
            else: sfx(pick('puissance/feu/boule_de_feu'), 0.45, at=M)
            for i in range(n):
                u = (i + 1) / n
                x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] + (p1[1] - p0[1]) * u
                if kind == 'lance':
                    D.fx('spear_px', 1, 'over', x=x, y=y, ang=ang, len=26.0 * size, w=1.8 * size, form=1, px=M.sh.scale, scheme='chaos',
                         glow=1.0)
                else:
                    D.fx('orb', 1, 'over', x=x, y=y, r=5.0 * size, scheme='fire', alpha=0.95)
                    D.fx('puff', 10, 'under', x=x, y=y, kind='fire_s', scale=0.5 * size, alpha=0.8)
                yield 1
            if on_hit: on_hit(p1, ang)
        return now(g(), 'fx')

    def boom(x, y, big=1.0, fire=True):
        D.fx('orb', 7, 'over', x=x, y=y, r=12 * big, scheme='fire' if fire else 'red', alpha=0.85)
        D.fx('hit', 6, 'over', x=x, y=y, r=14 * big, scheme='fire' if fire else 'red', ang=-90, n=10, streaks=6)
        D.fx('debris', 22, 'over', x=x, y=y, n=int(8 * big), speed=0.03 * U(), ang=-90, spread=150, pal='rock', size=0.8, g=0.003 * U())
        dust(x, 0, 'dust_m', dur=18)
        decal('toit', 'scorch', x, 0, 10 * big)
        cam.shake(int(20 * big), 6)
        sfx(pick('puissance/explosions/explosion_petite' if big < 1.2 else 'puissance/explosions/explosion_moyenne'), 0.5, at=M)

    def tourne(cx, r, dd, n, th0=math.pi / 2, turns=1.0):
        """Evan court en cercle autour de (cx) : devant (d < 0) vers la droite, derrière (d > 0) vers la gauche"""
        E.visible = True
        E.play('sprint', fps=24, loop='loop'); E.y = 0.0; E.air = False
        E.trail_n = 4; E.trail_alpha = 0.4; E.trail_step = 1; E.trail_sil = (255, 150, 40)

        def g():
            for i in range(n):
                th = th0 + 2 * math.pi * turns * (i + 1) / n
                E.x = cx + r * math.cos(th); E.d = dd * math.sin(th)
                E.face = 1 if math.sin(th) < 0 else -1
                if i % 3 == 0: D.fx('puff', 10, 'under', x=E.x - E.face * 5, y=0, d=E.d, kind='dust_s', scale=0.8, vx=-E.face * 0.5)
                yield 1
            E.trail_n = 0
        return now(g())

    def suit_du_regard(n):
        """Metallix tourne la tête vers Evan qui lui tourne autour"""
        def g():
            for _ in range(n):
                toward(M, E); yield 1
        return now(g(), 'fx')

    def force(a, n, amt=0.8, r=None):
        """la force cachée d'Erzo : lueur orange + ondes (effet 's02_force', pas de flammes)"""
        each(n, lambda i: D.fx('s02_force', 1, 'under', x=body(a)[0], y=body(a, 0.5)[1], r=r or HV[a.char] * 0.9, amt=amt, rings=2))

    def crepite(a, n, k=1.0):
        """la force d'Hanane : éclairs verts et blancs qui crépitent autour d'elle"""
        each(n, lambda i: D.fx('bolt', 1, 'over', x=body(a)[0], y=body(a, 0.5)[1], r=HV[a.char] * 0.55 * k, n=2,
                                scheme='green' if i % 3 else 'white') if i % 2 == 0 else None)

    def white_full(n=1):
        return white(n)

    def scan_err(n, who, a, glitches=(10, 16, 22)):
        S.scan(n, target=a, lock_at=8, roles=None,
               card=dict(who=who, threat='ERREUR : DONNÉES INTROUVABLES', t0=12, glitch=1.0, cps=3.2, edge='#ff1a10', x=W * 0.035,
                         y=H * 0.255),
               msg=dict(text='ERREUR', mode='glitch', size=120, y=0.76, plate=True), glitch_at=glitches, max_s=2.2, tint=0.55)
        sfx('tech/glitch/interference_hf_04', 0.4, start=0.2, dur=n / FPS, fi=0.05, fo=0.25)
        sfx(pick('tech/bips/erreur_buzz_jeu'), 0.4, f=D.f + 12)
        sfx(pick('tech/bips/erreur_instrument'), 0.3, f=D.f + 20)

    def scan_msg(n, text, target=None, tint_=0.45, glitches=(3, 8, 14), size=110):
        S.scan(n, target=target, lock_at=999, msg=dict(text=text, mode='glitch', size=size, y=0.70, plate=True), glitch_at=glitches,
               visor=True, wave=False, gauge=False, radar=False, tint=tint_, max_s=1.6)
        sfx(pick('tech/glitch/interference_hf'), 0.45, dur=n / FPS, fi=0.02, fo=0.15)
        sfx(pick('tech/bips/acces_refuse_buzzer'), 0.3, f=D.f + 2, dur=0.5, fo=0.1)

    def wide(cx=0.0, z=3.4, pieds=0.74, hauteur=300.0, label='large'):
        cut(label, 'PL haut', cx, 0.0, z, kind='large')          # (coupe : effets coupés, triches de profondeur rendues)
        dt.cam_haute(cam, cx=cx, z=z, hauteur=hauteur, pieds=pieds)
        cam.free(); cam.jx = cam.jy = 0.0

    def ms(cx, z=9.0, dy=6.0, label='PM', roll=0.0):
        cut(label, 'PM', cx, cam.cyg(z) + dy, z, hc=30, roll=roll, auto_hc=True)

    def H_(a, mv, b, v, p=2, r='hurt', **kw):
        return dict(a=a, mv=mv, b=b, v=v, p=p, r=r, **kw)

    def ground(*acts):
        for a in acts: a.y = 0.0; a.air = False

    # ================================================================== A. ARRIVÉE (0 -> A_COMBAT)
    def sec_arrivee():
        phrase('arrivée : Metallix seul sur le cadran')
        set_view('toit')
        D.go(compte_task(), 'fx')
        show(M)
        M.x = X_M0; M.face = 1; M.pose('neutre'); M.d = 30.0
        wide(cx=20.0, z=2.4, pieds=0.66, label='PE toit')
        cam.to(48, 'lin', zmul=1.06)
        sfx(pick('ambiance/vent/vent_sifflement_interieur'), 0.4, dur=6.0, fi=0.4, fo=1.5)
        D.fx('motes', 48, 'over', kind='dust', n=14, wind=(-0.8, -0.2), alpha=0.5)
        S.core_pulse(M, n=1, period=40, peak=0.6, base=0.25)
        yield 48
        # ------------------------------------------------ l'escalade : le pilier de la tour, à mains nues
        phrase('Erzo grimpe la tour à mains nues')
        show(K)
        M.visible = False
        K.x = X_PIL[1] + 9.0; K.face = -1; K.d = 0.0
        K.play('grimpe', fps=18, loop='loop', air=True)
        K.y = -330.0
        z = 5.2
        cut('escalade', 'PM contre-plongée', K.x - 22, K.y + 30, z, hc=-200, auto_hc=False)
        trous = []

        def climb():
            for i in range(44):
                K.y = -330.0 + 300.0 * ease((i + 1) / 44, 'in')
                if i % 6 == 2:
                    trous.append((X_PIL[1] - 1.5, K.y + 22.0))
                    D.fx('debris', 14, 'over', x=X_PIL[1], y=K.y + 22, n=4, speed=0.012 * U(), ang=-120, spread=60, pal='rock', size=0.6,
                         g=0.002 * U())
                    sfx(pick('combat/sol/impact_pierre'), 0.45, at=K)
                cam.cy = K.y + 30; cam.hc = K.y - 170
                D.fx('s17_mur', 1, 'under', x0=X_PIL[0], x1=X_PIL[1], y0=-760.0, y1=-2.0, trous=tuple(trous))
                yield 1
        now(climb())
        D.fx('lines_d', 44, 'screen', ang=90, n=22, speed=260, len=520, alpha=0.3, color=(235, 225, 255), fadein=3, fadeout=6)
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.4, f=D.f + 30, at=K)
        yield 44
        # ------------------------------------------------ il se hisse et atterrit poings au sol (le toit se fend)
        phrase('il se hisse : réception lourde')
        show(K, M)
        M.x = X_M0; M.face = -1; M.pose('neutre'); M.d = 0.0
        K.face = 1
        z = 7.5
        ms(-255.0, z, dy=14, label='réception')
        f0 = D.f
        frames_at(K, 'bond_poing_leve', [(f0, 0), (f0 + 4, 1), (f0 + 9, 2)], air=True)
        path(K, [(f0, -372.0, -40.0), (f0 + 7, -320.0, 55.0), (f0 + 13, -262.0, 10.0)], e='lin')
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.5, at=K)
        yield 13
        ground(K); K.x = -255.0
        K.play('reception_lourde_poings_au_sol', fps=0, loop='once'); K.t = 1.0; K._set()
        decal('toit', 'crack', -246.0, 0.0, 34.0)
        D.fx('ring', 14, 'under', x=-246, y=2, r0=4, r1=70, flat=0.28, width=2.4, alpha=0.9)
        dust(-262, 0, 'dust_l', vx=-0.6, layer='under', dur=22); dust(-232, 0, 'dust_l', vx=0.6, layer='under', dur=22)
        D.fx('debris', 26, 'over', x=-246, y=4, n=12, speed=0.025 * U(), ang=-90, spread=160, pal='rock', size=0.8, g=0.003 * U())
        force(K, 22, amt=1.0)
        cam.shake(42, 9)
        white(1)
        sfx(pick('combat/chutes/impact_sol_lourd'), 0.9, at=K, coup=3)
        sfx(pick('combat/sol/craquement_sec'), 0.7, at=K)
        sfx(pick('puissance/grondements/grondement_sol'), 0.5, dur=1.2, fo=0.6)
        record(K, K, 'reception_lourde', 3, 'none', -1, 'Erzo atterrit : le toit se fend', kind='choc_decor')
        frames_at(K, 'reception_lourde_poings_au_sol', [(D.f, 1), (D.f + 2, 2), (D.f + 8, 3), (D.f + 11, 4), (D.f + 14, 5), (D.f + 17, 6)])
        yield 20
        K.pose('neutre_garde_profil')
        # ------------------------------------------------ Metallix tourne la tête ; la trappe saute : Hanane
        phrase('Hanane jaillit de la trappe')
        show(M, K)
        M.face = -1
        gp(M, 30.0, sx=0.62, push=1.03, dur=16, label='M tourne la tête')
        M.play('tourne_la_tete', fps=0, loop='once'); M.t = 0.0; M._set(); M.face = -1
        S.eyes(M, amt=0.7, dur=10)
        yield 7
        M.t = 1.0; M._set(); M.face = -1
        sfx(pick('tech/servos/servo_petit'), 0.4, at=M)
        yield 9
        show(HN, M, K)
        HN.x, HN.d = X_HN0, D_HN0
        HN.face = -1
        z = 8.0
        cut('trappe', 'PM', X_HN0 - 30, cam.cyg(z) + 18, z, hc=30, auto_hc=True)
        D.fx('orb', 6, 'over', x=X_HN0, y=20, d=D_HN0, r=34, scheme='white', alpha=0.95)
        D.fx('flare', 6, 'over', x=X_HN0, y=24, d=D_HN0, size=260, scheme='green')
        D.fx('rays', 10, 'over', x=X_HN0, y=4, d=D_HN0, n=14, len=600, color=(255, 255, 240), alpha=0.6)
        HN.pose('saut_ressort'); HN.air = True
        path(HN, [(D.f, X_HN0, -6.0), (D.f + 8, X_HN0 - 8, 52.0), (D.f + 16, X_HN0 - 16, 0.0)], e='lin')
        crepite(HN, 30, 1.2)
        sfx(pick('puissance/foudre/tonnerre_court'), 0.7, at=HN)
        sfx(pick('puissance/electricite/court_circuit'), 0.5, at=HN)
        sfx(pick('ambiance/portes/'), 0.6, at=HN)
        D.fx('debris', 20, 'over', x=X_HN0, y=4, d=D_HN0, n=10, speed=0.02 * U(), ang=-90, spread=90, pal='dark', size=0.7, g=0.002 * U())
        yield 16
        ground(HN); HN.pose('genoux_flechis')
        dust(HN.x, 0, 'dust_m', d=D_HN0, dur=14)
        yield 12
        # ------------------------------------------------ le scan : ERREUR, ERREUR
        phrase('scan : DONNÉES INTROUVABLES')
        show(K)
        z = 8.0
        cut('scan Erzo', 'insert scanner', K.x + 10, cam.cyg(z) + 8, z, hc=36, auto_hc=True)
        cam.to(52, 'lin', zmul=1.06)
        scan_err(52, 'erzo', K)
        yield 52
        show(HN)
        HN.x = X_HN0 - 16; HN.d = D_HN0
        cut('scan Hanane', 'insert scanner', HN.x - 10, cam.cyg(z) + 10, z, hc=36, auto_hc=True)
        cam.to(46, 'lin', zmul=1.06)
        scan_err(46, 'hanane', HN, glitches=(8, 12, 15, 19, 24))
        crepite(HN, 46, 0.9)
        yield 46
        # ------------------------------------------------ « …Vous n'existez pas. » / « On existe assez… »
        phrase('dialogue : vous n\'existez pas')
        show(M)
        M.pose('face_tete_basse'); M.face = -1
        gp(M, 30.0, sx=0.60, push=1.04, dur=60, label='GP Metallix')
        S.eyes(M, amt=0.9, dur=14)
        yield 2
        yield line('metallix', '…Vous n\'existez pas.')
        show(K)
        K.pose('colere_garde_face'); K.face = 1
        gp(K, 30.0, sx=0.36, push=1.05, dur=80, label='GP Erzo')
        force(K, 80, amt=0.6)
        D.fx('motes', 80, 'over', kind='dust', n=16, wind=(0.0, -1.4), alpha=0.7)
        yield 2
        n = line('erzo', 'On existe assez pour te péter la gueule.', geste='poings_entrechoques', fps=12, apres='colere_garde_face',
                 x=W / 2, maxw=1640)
        sfx(pick('combat/coups/claque_legere'), 0.6, f=D.f + 7, at=K)
        yield n
        # ------------------------------------------------ Evan arrive en trombe (sans aura)
        phrase('Evan arrive en trombe')
        show(K, HN, M, E)
        K.pose('neutre_garde_profil'); K.face = 1; K.x = X_K0; K.d = 0.0
        HN.x, HN.d = 215.0, 10.0; HN.face = -1; HN.pose('genoux_flechis')
        M.pose('garde'); M.face = -1; M.x = X_M0; M.d = 0.0
        E.x, E.d = 560.0, 60.0; E.face = -1
        z = 4.4
        cut('Evan arrive', 'PL', 20.0, cam.cyg(z) + 14, z, hc=34, auto_hc=True)
        E.play('sprint', fps=24, loop='loop')
        E.trail_n = 4; E.trail_alpha = 0.45; E.trail_step = 1; E.trail_sil = (255, 150, 40)
        D.go(D.move(E, x=340.0, dur=6, e='out'))
        D.fx('streak', 6, 'over', x=560, y=18, d=60.0, x2=340, y2=18, w=5, scheme='blue', alpha=0.8)
        sfx(pick('combat/whoosh/dash_ultra_rapide'), 0.6, at=E)
        yield 6
        E.pose('neutre_profil'); E.trail_n = 0
        S.dusty(E, 8, every=2, k='skid', back=-4)
        sfx(pick('combat/chutes/glissade_legere'), 0.4, at=E, dur=0.5, fo=0.2)
        M.face = 1
        yield 14
        # tension : Erzo se ramasse (cailloux qui montent), Hanane crépite, Metallix en garde ; la caméra pousse
        show(K, HN, M, E)
        K.pose('accroupi_pret_fixe')
        M.face = -1
        rest = A_COMBAT - 6 - D.f
        force(K, rest + 6, amt=0.9)
        crepite(HN, rest)
        sfx(pick('puissance/charge/montee_puissance'), 0.5, dur=rest / FPS + 0.2, fi=0.1, fo=0.1)
        n1, n2, n3 = 38, 26, 24
        n4 = max(12, rest - n1 - n2 - n3)
        z = 7.0
        cut('tension', 'PM', K.x + 80, cam.cyg(z) + 10, z, hc=30, auto_hc=True)
        cam.to(n1, 'in', zmul=1.08, cx=K.x + 60)
        D.fx('debris', n1, 'under', x=K.x, y=2, n=10, speed=-0.004 * U(), ang=90, spread=40, pal='rock', size=0.6, g=-0.0004 * U())
        yield n1
        show(M)
        M.pose('garde'); M.face = -1
        gp(M, 24.0, sx=0.58, push=1.05, dur=n2, label='GP Metallix en garde')
        S.eyes(M, amt=0.7, dur=n2)
        yield n2
        show(HN)
        HN.pose('genoux_flechis'); HN.face = -1
        gp(HN, 26.0, sx=0.60, push=1.05, dur=n3, label='GP Hanane crépite')
        yield n3
        show(K, HN, M, E)
        z = 10.0
        cut('tension Erzo', 'PM', K.x + 20, cam.cyg(z) + 8, z, hc=30, auto_hc=True)
        cam.to(n4, 'in', zmul=1.15)
        D.fx('debris', n4, 'under', x=K.x, y=2, n=12, speed=-0.005 * U(), ang=90, spread=40, pal='rock', size=0.6, g=-0.0004 * U())
        yield n4
        # il part : dash (4-8 images, traînée)
        K.play('court_vite', fps=20, loop='loop')
        K.trail_n = 3; K.trail_alpha = 0.4; K.trail_step = 1; K.trail_sil = (40, 120, 255)

    # ================================================================== B. LE COMBAT
    def sec_combat():
        phrase('P1 : rafale d\'Erzo (force brute)')
        show(K, HN, M, E)
        b0 = B_OF(44.02)
        t = fight([
            H_(K, 'grand_direct_b', 0.0, M, p=2, note='la relance : premier coup', cam=camf(K, M, 10.0, label='P1 a')),
            H_(K, 'direct_rapide_b', 0.5, M, p=1),
            H_(K, 'direct_gauche', 1.0, M, p=1, r='block'),
            H_(M, 'direct_en_fente', 1.5, K, p=2, r='whiff', vpre='accroupi_pret_fixe', note='Erzo se baisse',
               cam=camf(M, K, 12.0, label='P1 b', roll=-3)),
            H_(K, 'uppercut_tournoyant', 2.0, M, p=2, note='contre'),
            H_(M, 'coup_de_pied_frontal', 2.5, K, p=2, r='block', cam=camf(K, M, 11.0, label='P1 c', roll=3)),
            H_(K, 'direct_rapide_b', 3.0, M, p=1),
            H_(K, 'coup_de_pied_avant', 3.5, M, p=2),
            H_(K, 'grand_direct', 4.5, M, p=3, note='grand direct : Metallix glisse sur le cadran', dist=HV['metallix'] * 1.4, rdur=10),
        ], b0=b0)
        TL['impacts_attendus'] = 9
        yield from D.join(t)
        K.trail_n = 0
        # il essaie de verrouiller Erzo : CIBLE INTROUVABLE
        show(K, HN, E)
        z = 8.5
        cut('cible introuvable', 'insert scanner', K.x + 6, cam.cyg(z) + 8, z, hc=36, auto_hc=True)
        S.scan(22, target=K, lock_at=999, msg=dict(text='CIBLE INTROUVABLE', mode='glitch', size=104, y=0.72, plate=True),
               glitch_at=(5, 11, 17), visor=True, wave=False, gauge=False, radar=False, tint=0.5, max_s=1.2)
        sfx(pick('tech/bips/acces_refuse_buzzer'), 0.35, dur=0.6, fo=0.1)
        sfx(pick('tech/glitch/interference_hf'), 0.4, dur=0.7, fo=0.15)
        yield 22
        # ------------------------------------------------ P2 : Hanane entre ; Erzo enchaîne ; il tire sur elle, il rate
        phrase('P2 : les éclairs d\'Hanane')
        show(K, HN, M, E)
        M.y = 0.0; M.pose('garde'); toward(M, K)
        HN.x, HN.d = M.x + 95.0, 0.0
        E.x, E.d = 360.0, 60.0; E.pose('neutre_profil'); E.face = -1
        bb = B_OF((D.f + 6) / FPS + MO)
        z = 8.2
        cut('P2', 'PM', (M.x + HN.x) / 2 - 20, cam.cyg(z) + 8, z, hc=30, auto_hc=True)
        cam.follow(M, HN, z=z, sp=0.3, sz=0.3, offx=-20, offy=8)
        e1 = eclair(F(bb + 0.5), M, p=1, note='éclair 1')
        e2 = eclair(F(bb + 1.0), M, p=1, note='éclair 2', ant=3)
        e3 = eclair(F(bb + 1.5), M, p=2, note='éclair 3 : il recule vers Erzo', ant=3)
        yield from D.join(e3)
        yield from til(F(bb + 1.5) + 2)
        K.x = M.x - 60.0; toward(K, M)
        t = fight([
            H_(K, 'direct_gauche', 2.0, M, p=1, cam=camf(K, M, 11.0, label='P2 Erzo', roll=-2)),
            H_(K, 'grand_direct_b', 2.5, M, p=2, note='renvoyé vers Hanane'),
            H_(M, 'revers_de_main_de_face', 3.0, K, p=2, r='block', note='Metallix pare et repousse'),
            H_(K, 'coup_de_pied_avant', 3.5, M, p=3, cam=camf(K, M, 9.5, label='P2 Erzo b', roll=3), back=False),
        ], b0=bb)
        yield from D.join(t)
        # il vise Hanane : CIBLE INTROUVABLE (le réticule glisse) ; le tir part à côté, le parapet explose
        show(HN, M, K, E)
        toward(M, HN)
        z = 9.0
        cut('vise Hanane', 'PM', (M.x + HN.x) / 2, cam.cyg(z) + 8, z, hc=30, auto_hc=True)
        S.scan(14, target=HN, lock_at=999, msg=dict(text='CIBLE INTROUVABLE', mode='glitch', size=96, y=0.74, plate=True),
               glitch_at=(4, 9), visor=False, wave=False, gauge=False, radar=False, tint=0.4, max_s=1.0)
        c = canon(max(D.f + 8, A2), (HN.x + 30.0, 30.0), None, note='tir à côté : Hanane illisible')
        yield from D.join(c)
        # elle fonce, décharge à bout portant : SCANNER 61 %
        HN.play('court', fps=18, loop='loop'); HN.face = -1
        D.go(D.move(HN, x=M.x + 48.0, dur=8, e='in'))
        HN.trail_n = 3; HN.trail_alpha = 0.4; HN.trail_step = 1; HN.trail_sil = (80, 255, 120)
        yield 8
        HN.trail_n = 0
        e4 = eclair(D.f + 6, M, p=3, note='décharge à bout portant : le scanner grille', cam_fn=lambda: pair(HN, M, 12.0, label='décharge'))
        yield from D.join(e4)
        show(K, HN, E)
        z = 9.0
        cut('scanner 61', 'insert scanner', HN.x, cam.cyg(z) + 8, z, hc=36, auto_hc=True)
        scan_msg(26, 'SCANNER : 61 %', target=HN)
        yield 26
        show(HN)
        HN.pose('regard_en_coin'); HN.face = -1
        gp(HN, 26.0, sx=0.64, push=1.03, dur=60, label='GP Hanane')
        crepite(HN, 50, 0.7)
        yield 2
        yield line('hanane', 'Pardon. Ça m\'arrive encore.')
        # ------------------------------------------------ Evan tourne autour de lui : il attire son regard
        phrase('Evan tourne : il attire son regard')
        show(K, HN, M, E)
        M.pose('neutre'); M.y = 0
        HN.pose('genoux_flechis'); HN.x = M.x + 110.0
        K.pose('neutre_garde_profil'); K.x = M.x - 110.0; K.face = 1
        z = 6.5
        cut('Evan tourne', 'PM', M.x, cam.cyg(z) + 12, z, hc=32, auto_hc=True)
        n_t = A3 - D.f - 4
        tourne(M.x, 62.0, 95.0, n_t, turns=n_t / 22.0)
        suit_du_regard(n_t)
        D.fx('lines_d', n_t, 'screen', ang=0, n=18, speed=220, len=500, alpha=0.22, color=(255, 230, 200), fadein=2, fadeout=4)
        sfx(pick('combat/whoosh/dash_rapide'), 0.4, at=E)
        sfx(pick('combat/whoosh/dash_rapide'), 0.35, f=D.f + 22, at=E)
        yield 6
        line('evan', 'Par ici, la boîte de conserve !', x=W / 2, pos='bas')
        yield n_t - 6
        # ------------------------------------------------ P3 : il tire sur Evan (rate, puis touche) ; Erzo cratère le toit
        phrase('P3 : il tire sur Evan ; le cratère')
        show(K, HN, M, E)
        E.d = -40.0; E.x = M.x + 120.0; E.face = 1; E.play('sprint', fps=24, loop='loop')
        D.go(D.move(E, x=M.x + 200.0, dur=14, e='lin'))
        canon(D.f + 4, (E.x + 22.0, 8.0), None, cam_fn=lambda: ms((M.x + E.x) / 2 + 30, 7.0, label='tir Evan 1'), note='Evan trop rapide')
        yield 14
        E.face = -1
        D.go(D.move(E, x=M.x + 150.0, dur=10, e='lin'))
        c = canon(D.f + 8, body(E, 0.55), E, p=2, note='Evan touché (sans aura, il encaisse)', react=False,
                  cam_fn=lambda: ms((M.x + E.x) / 2, 7.5, label='tir Evan 2', roll=2))
        yield 8
        # Evan projeté : culbute (images du catalogue), retombe assis
        f0 = D.f + WT[2]['hs'] + 1
        flight(E, 'projete_culbute', [(f0, 0), (f0 + 3, 1), (f0 + 6, 2), (f0 + 9, 3), (f0 + 12, 4), (f0 + 15, 5)], f0, f0 + 16,
               (E.x, 0.0), (E.x + 70.0, 0.0), h=18.0, cat='fx')
        yield f0 + 16 - D.f
        ground(E); E.pose('sonne_assis'); E.face = -1
        S.dusty(E, 8, every=2, k='skid', back=4)
        sfx(pick('combat/chutes/chute_corps_sol'), 0.6, at=E)
        # Erzo saute très haut et plonge poing en avant : Metallix disparaît (vitesse copiée) ; le poing cratère le toit
        show(K, HN, M, E)
        toward(M, K)
        K.x = M.x - 70.0; K.face = 1
        z = 6.5
        cut('le saut', 'PL contre-plongée', M.x - 30, cam.cyg(z) + 40, z, hc=10, auto_hc=True)
        f0 = D.f
        frames_at(K, 'bond_poing_leve', [(f0, 0), (f0 + 3, 1), (f0 + 7, 2)], air=True)
        path(K, [(f0, K.x, 0.0), (f0 + 10, M.x - 30.0, 120.0)], e='out')
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.5, at=K)
        dust(K.x, 0, 'dust_m', dur=14)
        M.pose('regard_haut')
        yield 10
        f1 = D.f
        frames_at(K, 'plongeon_poing_vers_le_bas', [(f1, 3), (f1 + 3, 4), (f1 + 5, 6), (f1 + 7, 8), (f1 + 9, 10), (f1 + 13, 11), (f1 + 17, 12)],
                  air=True)
        xg = M.x + 2.0
        path(K, [(f1, K.x, 120.0), (f1 + 4, xg - 8, 110.0), (f1 + 9, xg, 2.0)], e='in')
        D.fx('lines_d', 9, 'screen', ang=-90, n=24, speed=360, len=600, alpha=0.3, color=(255, 230, 200), fadein=1, fadeout=2)
        z = 8.0
        cut('plongeon', 'PM', xg, cam.cyg(z) + 30, z, hc=30, auto_hc=True)
        yield 6
        # Metallix disparaît d'un coup (vitesse d'Evan copiée) : réapparaît en arrière
        ox = M.x
        D.fx('streak', 4, 'over', x=ox, y=20, x2=ox + 40, y2=20, w=5, scheme='red', alpha=0.85)
        D.fx('puff', 8, 'over', x=ox, y=20, kind='white_m', scale=0.35, alpha=0.6)
        M.x = ox + 40.0; M.pose('recule_en_fente'); M.face = -1
        sfx(pick('combat/whoosh/dash_ultra_rapide'), 0.5, at=M)
        TL['esquives'].append(dict(image=D.f, attaquant='erzo', cible='metallix', coup='plongeon (il disparaît)'))
        yield 3
        # impact au sol : cratère, onde de choc qui soulève Metallix
        decal('toit', 'crater', xg, 0.0, 30.0)
        D.fx('ring', 16, 'under', x=xg, y=2, r0=4, r1=110, flat=0.3, width=3.0, alpha=0.95)
        D.fx('debris', 30, 'over', x=xg, y=6, n=18, speed=0.04 * U(), ang=-90, spread=170, pal='rock', size=1.0, g=0.004 * U())
        dust(xg - 18, 0, 'dust_l', vx=-0.8, layer='under', dur=26); dust(xg + 18, 0, 'dust_l', vx=0.8, layer='under', dur=26)
        force(K, 16, amt=1.0, r=50)
        white(1)
        cam.shake(60, 10)
        sfx(pick('puissance/explosions/explosion_debris'), 0.7, at=K, coup=3)
        sfx(pick('combat/sol/eboulement'), 0.5, at=K, dur=1.4, fo=0.5)
        hit_on(K, M, M.x - 6, 14.0, 2, 'white', 0, 'onde_de_choc', note='le poing cratère le toit : l\'onde de choc soulève Metallix',
               kind='onde', vafter='recule_en_fente', push=26.0)
        M.y = 0.0
        path(M, [(D.f + 5, M.x, 0.0), (D.f + 11, M.x + 18, 26.0)], e='out', cat='fx')
        yield 9
        # en l'air : éclair d'Hanane, puis le super uppercut d'Erzo (explosion blanche sous lui)
        HN.x = M.x + 110.0; HN.face = -1
        e5 = eclair(D.f + 4, M, p=2, note='Metallix en l\'air : éclair', ant=3, cam_fn=lambda: pair(HN, M, 7.5, label='éclair en l\'air'))
        yield from D.join(e5)
        t = fight([H_(K, 'bond_explosif_uppercut', 0.0, M, p=3, note='super uppercut : Metallix projeté en l\'air',
                      cam=camf(K, M, 9.0, label='uppercut', roll=-3), back=False, proj=lambda side: proj_haut(side))],
                  b0=B_OF((D.f + 10) / FPS + MO))
        yield from D.join(t)
        # ------------------------------------------------ P4 : il se relève ; Hanane grille son scanner : 38 %
        phrase('P4 : SCANNER 38 %')
        show(K, HN, M, E)
        ground(M); M.pose('garde'); M.face = 1
        HN.x = M.x + 120.0; HN.face = -1; HN.d = 0.0
        HN.play('court', fps=18, loop='loop')
        z = 7.0
        cut('Hanane fonce', 'PM', M.x + 60, cam.cyg(z) + 8, z, hc=30, auto_hc=True)
        cam.follow(HN, z=z, sp=0.5, offx=-40, offy=8)
        D.go(D.move(HN, x=M.x + 46.0, dur=7, e='in'))
        HN.trail_n = 3; HN.trail_alpha = 0.4; HN.trail_step = 1; HN.trail_sil = (80, 255, 120)
        sfx(pick('combat/whoosh/dash_rapide'), 0.45, at=HN)
        yield 7
        HN.trail_n = 0
        e6 = eclair(D.f + 6, M, p=3, note='décharge dans le visage : le scanner grille', vafter='endommage_etincelles',
                    cam_fn=lambda: pair(HN, M, 13.0, label='38 %'))
        yield from D.join(e6)
        show(K, HN, E)
        z = 9.0
        cut('scanner 38', 'insert scanner', HN.x - 10, cam.cyg(z) + 8, z, hc=36, auto_hc=True)
        scan_msg(24, 'SCANNER : 38 %', target=HN, tint_=0.5, glitches=(2, 5, 9, 13, 18))
        yield 24

    def proj_haut(side):
        """le super uppercut : Metallix part en l'air (pose de projeté : recule_en_fente), retombe et glisse sur le cadran"""
        x0 = M.x; f0 = D.f; f_land = f0 + 16; f_end = f_land + 10
        x_land = x0 - side * 70.0                  # side = côté de l'attaquant : il part à l'opposé

        def fl():
            M.pose('recule_en_fente')
            for f in range(f0 + 1, f_end + 1):
                if f <= f_land:
                    u = (f - f0) / (f_land - f0)
                    M.x = x0 + (x_land - x0) * u; M.y = 70.0 * 4 * u * (1 - u) + 4 * (1 - u)
                else:
                    u = (f - f_land) / (f_end - f_land)
                    M.x = x_land - side * 26.0 * ease(u, 'out'); M.y = 0.0
                if f == f_land:
                    dust(M.x, 0, 'dust_l', vx=-side * 0.8, layer='under', dur=20)
                    S.dusty(M, 10, every=2, k='skid', back=-side * 4)
                    decal('toit', 'sillon', M.x, 0, -side * 26.0)
                    sfx(pick('combat/chutes/impact_sol_lourd'), 0.7, at=M)
                    sfx(pick('combat/chutes/glissade_pierre'), 0.45, at=M, dur=0.6, fo=0.25)
                    cam.shake(30, 7)
                yield 1
        now(fl(), 'fx')
        z = 5.0
        cut('Metallix en l\'air', 'PL suivi', x0 - side * 30, cam.cyg(z) + 30, z, hc=24, auto_hc=True)
        cam.follow(M, z=z, sp=0.4, offx=0, offy=20)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.6, at=M)

    # ================================================================== C. LE POP-UP « rôle Staff »
    def sec_popup():
        phrase('le pop-up : rôle Staff')
        show(K, HN, M, E)
        ground(M, K, HN, E)
        M.x = 70.0; M.d = 0.0; K.x = -20.0; K.face = 1; K.d = 0.0; HN.x = 190.0; HN.d = 20.0; HN.face = -1
        E.x, E.d = 300.0, 60.0; E.face = -1; E.pose('neutre_profil')
        M.face = -1; M.pose('endommage_etincelles')
        K.pose('neutre_garde_profil'); HN.pose('genoux_flechis')
        z = 9.0
        cut('il lève la main', 'PM', M.x - 20, cam.cyg(z) + 8, z, hc=30, auto_hc=True)
        D.fx('sparks', 10, 'over', x=M.x, y=30, n=8, speed=0.01 * U(), scheme='red', spread=200, g=0.001 * U())
        sfx(pick('puissance/electricite/gresillement'), 0.4, at=M, dur=0.8, fo=0.3)
        yield 8
        M.play('leve_la_main', fps=0, loop='once'); M.t = 0.0; M._set(); M.face = -1
        yield 4
        M.t = 1.0; M._set(); M.face = -1
        S.eyes(M, amt=0.8, dur=10)
        sfx(pick('tech/servos/servo_petit'), 0.35, at=M)
        yield 8
        # la fenêtre s'ouvre devant Erzo
        show(K)
        K.pose('serieux_3_4'); K.face = 1
        gp(K, 28.0, sx=0.27, push=1.02, dur=30, label='GP Erzo + fenêtre')
        T1 = 30
        D.ui('s17_role', T1, x=W * 0.68, y=0.42, scale=1.0, t_accepter=999, t_recul=999, t_clic=999, voile=0.2)
        sfx(pick('tech/notifications/pop_instrument'), 0.6)
        sfx(pick('tech/glitch/interference_hf'), 0.25, dur=0.4, fo=0.1)
        yield T1
        show(M)
        M.pose('main_tendue_tete_haute'); M.face = -1
        gp(M, 28.0, sx=0.62, push=1.03, dur=70, label='GP Metallix « Prends-le »')
        S.core_pulse(M, n=1, period=50, peak=0.5, base=0.2)
        yield 2
        yield line('metallix', 'Prends-le. Tu redeviens quelqu\'un.', x=W / 2, maxw=1640)
        # le curseur file vers [Accepter] et s'arrête : il hésite
        show(K)
        K.pose('pensif_profil_poing_menton'); K.face = 1
        gp(K, 30.0, sx=0.27, push=1.03, dur=36, label='GP Erzo hésite')
        T2 = 34
        D.ui('s17_role', T2, t_off=T1, x=W * 0.68, y=0.42, scale=1.0, t_accepter=T1 + 12, t_recul=999, t_clic=999, voile=0.2)
        sfx(pick('tech/clavier/pave_tactile_clic'), 0.15, f=D.f + 10)
        yield T2
        # très gros plan d'Evan qui retient son souffle
        show(E)
        E.pose('neutre_de_face'); E.face = -1
        gp(E, 46.0, sx=0.5, push=1.06, dur=32, label='TGP Evan', tete=0.16, taille=1.6)
        sfx(pick('ambiance/coeur/battement_coeur_lent'), 0.8, dur=1.2, fo=0.2)
        yield 30
        # retour à la fenêtre : il recule… [Refuser]
        show(K)
        K.pose('serieux_3_4'); K.face = 1
        gp(K, 30.0, sx=0.27, push=1.02, dur=26, label='GP Erzo refuse')
        T3 = 26
        t0 = T1 + T2 + 30
        D.ui('s17_role', T3, t_off=t0, x=W * 0.68, y=0.42, scale=1.0, t_accepter=T1 + 12, t_recul=t0 + 2, t_clic=t0 + 16, voile=0.2)
        sfx(pick('tech/clavier/souris_clic'), 0.7, f=D.f + 16)
        sfx(pick('tech/glitch/interference_hf'), 0.4, f=D.f + 21, dur=0.35, fo=0.1)
        sfx(pick('tech/bips/erreur_instrument'), 0.3, f=D.f + 21)
        yield T3
        show(K)
        K.pose('de_face_determine')
        gp(K, 30.0, sx=0.36, push=1.05, dur=90, label='GP Erzo « badge »')
        force(K, 90, amt=0.7)
        yield 2
        n = line('erzo', 'J\'ai jamais eu besoin d\'un badge pour te défoncer.', x=W / 2, maxw=1640)
        yield min(n, max(1, F(B_OF(78.66) - 11) - 10 - D.f))

    # ================================================================== D. LA RAFALE DE DOUZE COUPS (un par temps)
    def sec_rafale():
        phrase('la rafale de douze coups')
        show(K, HN, M, E)
        ground(K, M, HN, E)
        M.pose('garde'); M.face = -1; M.x = 60.0
        K.x = M.x - 75.0; K.face = 1; K.pose('neutre_garde_profil')
        HN.x, HN.d = -150.0, 50.0; E.x, E.d = -230.0, 80.0           # spectateurs à gauche : la rafale pousse vers la droite
        bR = B_OF(78.66) - 11
        moves = [('direct_rapide_b', 1), ('direct_gauche', 1), ('grand_direct_b', 2), ('coup_de_pied_avant', 2), ('uppercut_tournoyant', 2),
                 ('grand_direct', 3), ('direct_rapide_b', 1), ('direct_gauche', 1), ('grand_direct_b', 2), ('coup_de_pied_avant', 2),
                 ('uppercut_tournoyant', 2), ('grand_direct', 4)]
        cams = {0: (10.0, 0), 2: (12.5, 3), 4: (9.0, -3), 6: (10.5, 2), 8: (12.5, -3), 10: (9.5, 3)}

        def compteur(i):
            def f_(hx, hy):
                D.ui('big_text', 12 if i < 11 else 40, text=f'{i + 1}', x=W * 0.86, y=H * 0.20, size=150 if i < 11 else 190, font='mont',
                     fill='#fff4d8' if i < 11 else '#ffd060', stroke=10, stroke_fill='#1a0a10', mode='plain', fin=1, fout=3, anchor='mm')
            return f_

        steps = []
        for i, (mv, p) in enumerate(moves):
            st = H_(K, mv, float(i), M, p=p, note=f'rafale {i + 1}/12', on_hit=compteur(i))
            if i in cams:
                z_, r_ = cams[i]
                st['cam'] = camf(K, M, z_, label=f'R{i + 1}', roll=r_)
            if i == 5:
                st.update(dist=HV['metallix'] * 1.2, rdur=8, back=True, white=False)   # (l'image blanche est gardée pour le 12e)
            if i == 11:
                st.update(proj=lambda side: final_mur(side), back=False, note='12e coup : il traverse le parapet')
            steps.append(st)
        # l'élan : Erzo fonce sur lui (traînée) jusqu'au premier coup
        n_run = max(6, F(bR) - 4 - D.f)
        K.x = M.x - 75.0 - min(170.0, n_run * 4.5)
        K.play('court_vite', fps=20, loop='loop'); K.trail_n = 3; K.trail_alpha = 0.4; K.trail_step = 1; K.trail_sil = (255, 170, 60)
        z = 8.0
        cut('élan rafale', 'PM', K.x + 50, cam.cyg(z) + 10, z, hc=30, auto_hc=True)
        cam.follow(K, z=z, sp=0.4, offx=50, offy=10)
        D.go(D.move(K, x=M.x - 75.0, dur=n_run, e='in'))
        force(K, n_run, amt=0.9)
        sfx(pick('combat/pas/course'), 0.45, at=K, dur=min(1.2, n_run / FPS), fo=0.1)
        t = fight(steps, b0=bR)
        yield n_run
        K.trail_n = 0
        yield from D.join(t)
        yield from til(A_12 + 34)
        # insert : la fissure sur son torse
        show(M)
        M.pose('neutre_trois_quarts'); M.face = -1; ground(M)
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        cut('armure fissurée', 'insert TGP torse', M.x + M.face * cxc, M.y + cyc + 1.0, 46.0, hc=14)
        cam.to(34, 'lin', zmul=1.08)
        fis = D.fx('s17_fissure', N, 'over', attach=M, off='core', r=8.0, grow=10)
        fis['keep'] = True
        FIS.append(fis)
        S.scan(34, tint=0.0, msg=dict(text='ARMURE : FISSURÉE', mode='glitch', size=116, y=0.70, plate=True), glitch_at=(3, 8),
               visor=False, wave=False, gauge=False, radar=False, max_s=1.4)
        sfx(pick('puissance/metal/dechirure'), 0.7, at=M)
        sfx(pick('puissance/electricite/court_circuit'), 0.5, f=D.f + 6, at=M)
        sfx(pick('tech/bips/erreur_buzz_jeu'), 0.3, f=D.f + 4)
        yield 34
        # « NÉGLIGEABLE, hein ? »
        show(K)
        K.pose('menace_poing_camera'); K.face = 1; ground(K)
        gp(K, 26.0, sx=0.5, push=1.06, dur=95, label='GP Erzo « NÉGLIGEABLE »', tete=0.12)
        force(K, 95, amt=0.85)
        D.fx('motes', 95, 'over', kind='dust', n=20, wind=(0.0, -1.6), alpha=0.7)
        yield 2
        yield line('erzo', 'NÉGLIGEABLE, hein ?', pos='cri')
        show(K)
        K.pose('colere_garde_face'); K.face = 1
        gp(K, 30.0, sx=0.40, push=1.07, dur=60, label='GP Erzo « dans la vidéo »', tete=0.14, roll=-3)
        force(K, 60, amt=1.0)
        yield 2
        yield line('erzo', 'Là, j\'suis assez dans la vidéo ?!', pos='cri')

    FIS = []
    THR = []
    SLAB = []

    def final_mur(side):
        """12e coup (final) : Metallix traverse le parapet du toit ; la caméra le suit ; mur de poussière"""
        x0 = M.x; f0 = D.f; x_hit = dt.TOIT['x1'] - 6.0; n = 12
        M.pose('recule_en_fente'); M.face = side          # side = côté d'Erzo : il le regarde en partant à l'opposé

        def fl():
            for i in range(1, n + 1):
                u = i / n
                M.x = x0 + (x_hit - x0) * ease(u, 'out'); M.y = 10.0 * 4 * u * (1 - u)
                if i % 2 == 0: dust(M.x + side * 8, 0, 'dust_m', vx=-side * 0.6, dur=12, layer='under')
                yield 1
            M.y = 0.0
            cam.shake(70, 10)
            D.fx('debris', 34, 'over', x=x_hit + 4, y=14, n=22, speed=0.045 * U(), ang=200 if side > 0 else -20, spread=90, pal='rock', size=1.1,
                 g=0.004 * U())
            for k_ in range(5):
                dust(x_hit - 6 + k_ * 3, k_ * 10.0, 'dust_l', vx=-side * 0.4, vy=0.2, dur=34, layer='over')
            decal('toit', 'sillon', x0, 0, x_hit - x0)
            D.fx('ring', 14, 'over', x=x_hit, y=18, r0=4, r1=60, flat=1.0, width=3.0, alpha=0.8)
            sfx(pick('combat/chutes/impact_mur'), 0.85, at=M, coup=4)
            sfx(pick('puissance/debris/effondrement_beton'), 0.6, at=M, dur=1.6, fo=0.6)
            record(M, M, 'parapet', 4, 'hurt', -1, 'Metallix traverse le parapet', kind='choc_decor')
            M.pose('endommage_etincelles'); M.face = side
            D.fx('sparks', 20, 'over', x=M.x, y=30, n=12, speed=0.012 * U(), scheme='red', spread=200, g=0.001 * U())
        now(fl(), 'fx')
        z = 5.0
        cut('suivi parapet', 'PL suivi', x0 - side * 60, cam.cyg(z) + 18, z, hc=26, auto_hc=True)
        cam.follow(M, z=z, sp=0.45, offx=-side * 30, offy=14)
        D.fx('lines_d', n, 'screen', ang=180 if side > 0 else 0, n=26, speed=340, len=600, alpha=0.35, color=(255, 235, 215), fadein=1, fadeout=3)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.7, at=M)

    # ================================================================== E. LA RIPOSTE : il arrose tout le toit, puis la dalle
    def sec_riposte():
        phrase('riposte : il arrose tout le toit (lances, feu, vitesse)')
        show(K, HN, M, E)
        ground(K, HN, E)
        K.x, K.d, K.face = -150.0, 0.0, 1; K.pose('neutre_garde_profil')
        HN.x, HN.d, HN.face = 10.0, 30.0, 1; HN.pose('genoux_flechis')
        E.x, E.d, E.face = 170.0, -50.0, -1; E.pose('neutre_profil')
        M.x, M.y, M.face = 230.0, 0.0, -1; M.pose('vol'); M.air = True
        # il décolle (propulseurs)
        z = 6.0
        cut('il décolle', 'PM', M.x - 20, cam.cyg(z) + 30, z, hc=26, auto_hc=True)
        THR.append(D.fx('thruster', N, 'under', attach=M)); THR[-1]['keep'] = True
        path(M, [(D.f, M.x, 0.0), (D.f + 14, M.x - 40, 80.0)], e='out')
        sfx(pick('tech/propulseurs/reacteur_decollage'), 0.6, at=M, dur=1.6, fo=0.6)
        S.eyes(M, amt=1.0, dur=20)
        yield from til(A_RIPOSTE - 4)
        M.pose('vol_griffes')
        wide(cx=0.0, z=3.0, pieds=0.72, label='PL la pluie')
        mx, my = M.x, M.y + 20
        # pluie de lances du chaos et de boules de feu copiées (pas besoin de viser : tout le toit)
        f = A_RIPOSTE
        projectile('lance', (mx, my), (K.x + 14, 18.0), f, f + 8,
                   on_hit=lambda p1, a: hit_on(M, K, p1[0], p1[1], 2, 'red', a, 'lance_du_chaos', note='lance du chaos copiée : Erzo pare',
                                               r='block'))
        projectile('feu', (mx, my), (HN.x - 10, 0.0), f + 4, f + 12, on_hit=lambda p1, a: boom(p1[0], 0.0))
        projectile('lance', (mx, my), (-60.0, 0.0), f + 8, f + 15, on_hit=lambda p1, a: boom(p1[0], 0.0, fire=False))
        projectile('feu', (mx, my), (HN.x + 4, 22.0), f + 12, f + 20,
                   on_hit=lambda p1, a: hit_on(M, HN, p1[0], p1[1], 2, 'fire', a, 'feu_copie', note='feu copié : Hanane touchée'))
        projectile('lance', (mx, my), (E.x - 30, 0.0), f + 16, f + 22, on_hit=lambda p1, a: boom(p1[0], 0.0, fire=False))
        sfx(pick('puissance/feu/moulinet_flammes'), 0.4, f=f, dur=1.2, fo=0.4)
        yield 24
        # la vitesse copiée : il disparaît, réapparaît devant Evan : genou
        phrase('riposte : la vitesse copiée (genou dans Evan)')
        show(K, HN, M, E)
        E.play('court', fps=20, loop='loop'); E.face = -1
        D.go(D.move(E, x=E.x - 30, dur=8, e='lin'))
        ox, oy = M.x, M.y
        D.fx('streak', 5, 'over', x=ox, y=oy + 20, x2=E.x + 30, y2=22, w=5, scheme='red', alpha=0.85)
        D.fx('puff', 8, 'over', x=ox, y=oy + 20, kind='white_m', scale=0.35, alpha=0.6)
        sfx(pick('combat/whoosh/dash_ultra_rapide'), 0.55, at=M)
        M.y = 6.0; M.x = E.x + 40
        t = fight([H_(M, 'coup_de_genou', 0.0, E, p=3, note='genou (vitesse copiée) : Evan projeté', back=False, react=None,
                      cam=camf(M, E, 10.0, label='genou', roll=3), proj=lambda side: proj_evan(side))],
                  b0=B_OF((D.f + 6) / FPS + MO))
        yield from D.join(t)
        # encore : lance sur Erzo (touché), boule de feu sur Hanane
        phrase('riposte : lances et feu')
        show(K, HN, M, E)
        M.pose('vol_griffes'); M.air = True; M.x, M.y = 150.0, 90.0; M.face = -1
        z = 4.2
        cut('la pluie 2', 'PL', -60.0, cam.cyg(z) + 30, z, hc=30, auto_hc=True)
        mx, my = M.x, M.y + 20
        f = D.f + 2
        K.pose('neutre_garde_profil'); K.face = 1
        projectile('lance', (mx, my), (K.x + 8, 20.0), f, f + 7,
                   on_hit=lambda p1, a: hit_on(M, K, p1[0], p1[1], 2, 'red', a, 'lance_du_chaos', note='lance : Erzo touché, glisse',
                                               push=HV['erzo'] * 0.9))
        projectile('feu', (mx, my), (HN.x + 2, 20.0), f + 6, f + 13,
                   on_hit=lambda p1, a: hit_on(M, HN, p1[0], p1[1], 2, 'fire', a, 'feu_copie', note='feu : Hanane touchée', push=HV['hanane'] * 0.8))
        projectile('lance', (mx, my), (-100.0, 0.0), f + 10, f + 16, on_hit=lambda p1, a: boom(p1[0], 0.0, fire=False))
        projectile('feu', (mx, my), (60.0, 0.0), f + 14, f + 20, on_hit=lambda p1, a: boom(p1[0], 0.0, 1.3))
        yield 30
        # Erzo fonce dans la pluie ; la vitesse copiée le cueille (direct, puis pied : coup concluant)
        phrase('riposte : Erzo fonce, la vitesse copiée le cueille')
        show(K, HN, M, E)
        ground(K, HN)
        K.x = -230.0; K.face = 1
        K.play('court_vite', fps=20, loop='loop'); K.trail_n = 3; K.trail_alpha = 0.35; K.trail_step = 1; K.trail_sil = (255, 170, 60)
        ms(K.x + 60, z=7.5, dy=8.0, label='Erzo fonce')
        cam.follow(K, z=7.5, sp=0.4, offx=40, offy=8)
        D.go(D.move(K, x=K.x + 64, dur=12, e='lin'))
        force(K, 12, amt=0.8)
        sfx(pick('combat/pas/course'), 0.4, at=K, dur=0.5, fo=0.1)
        yield 12
        K.trail_n = 0; K.pose('neutre_garde_profil')
        ox, oy = M.x, M.y + 20
        M.y = 0.0; M.air = False; M.pose('garde'); M.face = -1
        D.fx('streak', 4, 'over', x=ox, y=oy, x2=K.x + 34, y2=24, w=5, scheme='red', alpha=0.85)
        t = fight([H_(M, 'direct_en_fente', 0.0, K, p=2, dist=HV['erzo'] * 0.3, note='vitesse copiée : direct dans Erzo',
                      cam=camf(M, K, 10.0, label='la vitesse copiée', roll=-2)),
                   H_(M, 'coup_de_pied_frontal', 1.0, K, p=3, dist=HV['erzo'] * 0.8, note='pied : Erzo repoussé (coup concluant)',
                      cam=camf(M, K, 11.0, label='pied', roll=3), white=False)],
                  b0=nextb(1.0, 6))
        yield from D.join(t)
        # Hanane tire : il n'est déjà plus là ; il réapparaît au-dessus d'elle : boule de feu à bout portant
        phrase('riposte : il esquive l\'éclair, feu à bout portant')
        show(K, HN, M, E)
        HN.x = -40.0; HN.d = 30.0; ground(HN)
        ms((HN.x + M.x) / 2, z=7.0, dy=10.0, label='éclair esquivé')
        f_e = D.f + 6
        mx0, my0 = body(M, 0.6)
        eclair(f_e, None, p=2, cible=(mx0, my0))

        def dodge():
            yield f_e - 2 - D.f
            D.fx('puff', 8, 'over', x=M.x, y=30, kind='white_m', scale=0.4, alpha=0.6)
            D.fx('streak', 4, 'over', x=M.x, y=30, x2=HN.x + 50, y2=90, w=4, scheme='red', alpha=0.8)
            sfx(pick('combat/whoosh/dash_ultra_rapide'), 0.5, at=M)
            TL['esquives'].append(dict(image=D.f, attaquant='hanane', cible='metallix', coup='éclair (vitesse copiée)'))
            M.x, M.y = HN.x + 50, 70.0; M.air = True; M.pose('vol_griffes'); M.face = -1
        now(dodge(), 'fx')
        yield f_e + 4 - D.f
        f = D.f + 1
        projectile('feu', (M.x - 8, M.y + 18), (HN.x + 4, 20.0), f, f + 5,
                   on_hit=lambda p1, a: hit_on(M, HN, p1[0], p1[1], 2, 'fire', a, 'feu_copie', note='feu à bout portant : Hanane touchée',
                                               push=HV['hanane'] * 0.9, vafter='genoux_flechis'), size=1.4)
        yield 16
        # il remonte : il « prend » la zone (yeux qui s'allument, puis bras écartés)
        phrase('la dalle : il prend la zone')
        show(M)
        M.x, M.y = 130.0, 60.0; M.air = True; M.face = -1           # (plus bas : la lune ne mange pas le fond du gros plan)
        M.play('yeux_s_allument_de_face', fps=0, loop='once', air=True); M.t = 0.0; M._set()
        n_gp = max(30, A_DALLE - 24 - D.f)
        gp(M, 22.0, sx=0.5, push=1.07, dur=n_gp, label='GP Metallix puissance', tete=0.10, poses=['face_puissance'])
        D.fx('aura', n_gp, 'under', attach=M, h=60, w=40, scheme='red', power=0.3)
        sfx(pick('puissance/charge/charge_longue'), 0.5, dur=(A_DALLE - D.f) / FPS + 0.3, fi=0.1, fo=0.2)
        yield 8
        M.t = 1.0; M._set(); S.eyes(M, amt=1.0, dur=n_gp)
        sfx(pick('tech/servos/servo_petit'), 0.4, at=M)
        yield 8
        M.pose('face_puissance')
        yield from til(D.f + n_gp - 16)
        # en bas : ils se relèvent dans la zone… le cadran se fend sous leurs pieds
        show(K, HN, E, M)
        ground(K, HN, E)
        K.x, K.d, K.face = -200.0, 10.0, 1; K.pose('douleur_encaisse')
        HN.x, HN.d, HN.face = -70.0, 40.0, 1; HN.pose('genoux_flechis')
        E.x, E.d, E.face = 20.0, -50.0, -1; E.pose('sonne_assis')
        M.x, M.y = 210.0, 110.0
        ms(-90.0, z=6.0, dy=12.0, label='ils se relèvent')
        n_ = A_DALLE - D.f
        D.fx('s17_dalle_toit', n_, 'under', pts=dt.TROU, variant=toit_variant(), fissures=0.5)
        sfx(pick('puissance/grondements/tremblement'), 0.4, dur=n_ / FPS + 0.2, fi=0.1, fo=0.1)
        yield 8
        E.pose('accroupi')
        yield from til(A_DALLE)

        yield from til(A_DALLE)

    def proj_evan(side):
        """genou : Evan projeté (projete_culbute, images du catalogue), retombe assis vers le centre du toit"""
        x0 = E.x; f0 = D.f
        E.face = side
        x1 = -40.0
        flight(E, 'projete_culbute', [(f0, 0), (f0 + 3, 1), (f0 + 6, 2), (f0 + 9, 3), (f0 + 12, 4), (f0 + 15, 5)], f0, f0 + 18,
               (x0, 6.0), (x1, 0.0), h=26.0, d0=E.d, d1=10.0, cat='fx')

        def land():
            yield 18
            ground(E); E.pose('sonne_assis'); E.face = -1
            dust(E.x, 0, 'dust_m', dur=14)
            S.dusty(E, 8, every=2, k='skid', back=4)
            sfx(pick('combat/chutes/chute_corps_sol'), 0.6, at=E)
        now(land(), 'fx')
        z = 4.6
        cut('Evan projeté', 'PL suivi', (x0 + x1) / 2, cam.cyg(z) + 20, z, hc=28, auto_hc=True)
        cam.follow(E, z=z, sp=0.4, offy=16)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.55, at=E)

    var_s = [None]

    def sec_dalle():
        phrase('la dalle arrachée')
        show(K, HN, M, E)
        ground(K, HN, E)
        K.x, K.d, K.face = -200.0, 10.0, 1
        HN.x, HN.d, HN.face = -70.0, 40.0, 1
        E.x, E.d, E.face = 20.0, -50.0, 1
        M.x, M.y, M.face = 210.0, 110.0, -1; M.pose('face_puissance'); M.air = True
        K.play('vacille_bras_ecartes_a', fps=8, loop='once'); HN.pose('genoux_flechis'); E.play('vacille_panique', fps=12, loop='loop')
        wide(cx=-40.0, z=2.7, pieds=0.70, hauteur=330.0, label='PL la dalle')
        cam.to(60, 'lin', zmul=1.05)
        var0 = toit_variant(); var_s[0] = var0
        D.fx('s17_dalle_toit', 26, 'under', pts=dt.TROU, variant=var0, fissures=1.0)
        D.fx('s17_psy', 60, 'over', x1=M.x - 8, y1=M.y + 30, x2=-80.0, y2=10.0, n=4)
        sfx(pick('puissance/grondements/tremblement'), 0.7, dur=2.4, fi=0.1, fo=0.4)
        sfx(pick('puissance/metal/metal_crissement'), 0.4, f=D.f + 10)
        each(26, lambda i: cam.shake(6, 2) if i % 2 == 0 else None)
        yield 26
        # elle s'arrache (avec eux dessus), bascule : ils tombent dans le trou
        DALLE[0] = True
        D.bg['variant'] = toit_variant()
        f0 = D.f
        lift = lambda i: 46.0 * ease(min(1.0, i / 12.0), 'out') + max(0, i - 12) * 6.0
        each(34, lambda i: D.fx('s17_dalle_toit', 1, 'under', pts=dt.TROU, variant=var0, y=lift(i), T=16.0, tilt=min(0.16, i * 0.012), glow=1.0))
        D.fx('debris', 40, 'over', x=-80, y=10, n=26, speed=0.03 * U(), ang=-90, spread=170, pal='rock', size=0.9, g=0.003 * U())
        dust(-200, 0, 'dust_l', dur=30); dust(40, 0, 'dust_l', dur=30)
        sfx(pick('puissance/debris/cassure'), 0.8, coup=3)
        sfx(pick('puissance/metal/dechirure'), 0.6)
        cam.shake(40, 10)
        for a_, dx_ in ((K, -8.0), (HN, 4.0), (E, 10.0)):
            a_.play('touche' if a_ is not E else 'projete_culbute', fps=10, loop='once', air=True)

            def ride(a=a_, dx=dx_):
                y0 = a.y
                for i in range(22):
                    if i < 10: a.y = lift(i) + 4
                    else: a.y = lift(9) + 4 - (i - 9) ** 2 * 1.1
                    a.x += dx * 0.12
                    yield 1
                a.visible = False
            now(ride(), 'fx')
        yield 22
        yield 12
        # contre-plongée depuis le trou : la dalle au-dessus d'eux, Metallix au-dessus d'elle
        phrase('la dalle au-dessus d\'eux')
        show(K, HN, E, M)
        for a_ in (K, HN, E): a_.visible = True; a_.y = -18.0; a_.air = False
        K.x, HN.x, E.x = -170.0, -60.0, 20.0
        K.pose('regarde_en_haut_fixe'); HN.pose('leve_la_tete'); E.pose('regarde_en_l_air')
        K.face = 1; HN.face = 1; E.face = -1
        M.x, M.y = -40.0, 300.0; M.pose('vu_de_dessous_envol')
        z = 3.0
        cut('contre-plongée', 'PL contre-plongée', -60.0, 150.0, z, hc=4.0, auto_hc=False)
        cam.to(44, 'lin', zmul=1.05)
        D.fx('s17_dalle', 44, 'over', x=-60.0, y=200.0, rx=190.0, fl=0.16, T=22.0, face='dessous', glow=1.0, seed=9)
        D.fx('s17_psy', 44, 'over', x1=M.x - 6, y1=M.y + 10, x2=-60.0, y2=212.0, n=3)
        D.fx('debris', 44, 'over', x=-60, y=190, n=10, speed=0.004 * U(), ang=-90, spread=60, pal='rock', size=0.6, g=0.002 * U())
        sfx(pick('tech/lasers/bourdonnement_transfo'), 0.4, dur=1.5, fo=0.4)
        yield 44
        # il serre les poings : la dalle se tend au-dessus d'eux
        show(M)
        M.pose('face_puissance'); M.face = -1
        M.x, M.y = 130.0, 60.0
        gp(M, 20.0, sx=0.5, push=1.08, dur=28, label='GP Metallix serre', tete=0.10, poses=['face_vol_bras_ecartes_bas'])
        D.fx('aura', 28, 'under', attach=M, h=60, w=40, scheme='red', power=0.35)
        sfx(pick('tech/lasers/bourdonnement_transfo'), 0.35, dur=1.0, fo=0.3)
        yield 28
        # en bas : Erzo pousse sa force, Hanane crépite ; la dalle rougeoie au-dessus
        show(K, HN, E)
        for a_ in (K, HN, E): a_.y = -18.0; a_.air = False
        K.pose('colere_garde_face'); HN.pose('cri_de_puissance'); E.pose('regarde_en_l_air')
        z = 5.5
        cut('ils résistent', 'PM contre-plongée', -90.0, 46.0, z, hc=4.0, auto_hc=False)
        cam.to(26, 'lin', zmul=1.05)
        force(K, 26, amt=1.0)
        crepite(HN, 26, k=1.2)
        D.fx('s17_dalle', 26, 'over', x=-90.0, y=150.0, rx=200.0, fl=0.16, T=22.0, face='dessous', glow=1.0, seed=9)
        D.fx('debris', 26, 'over', x=-90, y=130, n=8, speed=0.004 * U(), ang=-90, spread=60, pal='rock', size=0.6, g=0.002 * U())
        sfx(pick('puissance/grondements/tremblement'), 0.5, dur=0.9, fo=0.3)
        each(26, lambda i: cam.shake(5, 2) if i % 3 == 0 else None)
        yield 26
        # il abaisse les bras
        show(M)
        M.pose('face_vol_bras_ecartes_bas'); M.face = -1
        M.x, M.y = 130.0, 60.0
        gp(M, 20.0, sx=0.5, push=1.10, dur=A_ECRASE - 16 - D.f, label='GP Metallix abaisse', tete=0.10)
        D.fx('aura', A_ECRASE - 16 - D.f, 'under', attach=M, h=60, w=40, scheme='red', power=0.4)
        S.eyes(M, amt=1.0, dur=A_ECRASE - 16 - D.f)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.7)
        yield from til(A_ECRASE - 16)
        # la dalle retombe sur eux
        show(M, K, HN, E)
        K.x, HN.x, E.x = -170.0, -60.0, 20.0
        for a_ in (K, HN, E): a_.y = -18.0; a_.air = False
        K.pose('colere_garde_face'); HN.pose('cri_de_puissance'); E.pose('regarde_en_l_air')
        wide(cx=-40.0, z=2.7, pieds=0.70, hauteur=330.0, label='PL écrasés')
        M.pose('face_vol_bras_ecartes_bas'); M.x, M.y = 210.0, 120.0
        each(16, lambda i: D.fx('s17_dalle_toit', 1, 'over', pts=dt.TROU, variant=var0, y=210.0 * (1 - ease((i + 1) / 16.0, 'in')) + 2,
                                T=16.0, tilt=0.08 * (1 - (i + 1) / 16.0), glow=1.0 - (i + 1) / 16.0))
        yield 16
        # impact final : 2 images blanches, secousse ±180, dézoom, mur de poussière
        white(2)
        K.visible = HN.visible = False                    # sous la dalle
        cam.shake(180, 15)
        cam.to(12, 'out', zmul=cam.zmul * 0.70)
        SLAB.append(D.fx('s17_dalle_toit', N, 'under', pts=dt.TROU, variant=var0, y=2.0, T=4.0, tilt=0.0, glow=0.0, fissures=0.35)); SLAB[-1]['keep'] = True
        decal('toit', 'crack', -80.0, 0.0, 90.0)
        for k_ in range(9):
            dust(-260 + k_ * 45, 0, 'dust_l', vx=(k_ - 4) * 0.25, vy=0.25, dur=50, layer='over', scale=1.6)
        D.fx('debris', 46, 'over', x=-80, y=10, n=34, speed=0.05 * U(), ang=-90, spread=175, pal='rock', size=1.2, g=0.004 * U())
        D.fx('lines_r', 6, 'screen', delay=2, x=-80, y=10, n=60, inner=0.3, alpha=0.7, fadeout=4)
        sfx(pick('puissance/explosions/explosion_enorme'), 0.9, coup=4)
        sfx(pick('puissance/debris/effondrement_beton'), 0.8, dur=2.0, fo=0.8)
        sfx(pick('puissance/metal/metal_ecrase'), 0.6)
        sfx(pick('puissance/grondements/grondement_sol'), 0.6, dur=2.0, fo=1.0)
        for v in (K, HN, E):
            record(M, v, 'dalle', 4, 'hurt', -1, 'la dalle les écrase', kind='ecrase')
        yield 1

    # ================================================================== F. APRÈS : « Illisibles. Pas incassables. » / le puits
    def sec_fin():
        phrase('après l\'écrasement')
        show(M, E)
        K.visible = HN.visible = False
        # Evan éjecté par le souffle, au bord de la dalle
        E.x, E.d = 60.0, -60.0; E.face = -1
        f0 = D.f
        flight(E, 'projete_culbute', [(f0, 0), (f0 + 3, 1), (f0 + 6, 2), (f0 + 9, 3), (f0 + 12, 4), (f0 + 15, 5)], f0, f0 + 18,
               (60.0, 10.0), (170.0, 0.0), h=30.0, d0=-60.0, d1=-80.0, cat='fx')
        yield 18
        ground(E); E.pose('sonne_assis'); E.face = -1
        dust(E.x, 0, 'dust_m', dur=14)
        sfx(pick('combat/chutes/chute_corps_sol'), 0.6, at=E)
        yield 18
        # il redescend
        z = 4.0
        M.x, M.y = 120.0, 90.0; M.pose('vol'); M.face = -1
        cut('il redescend', 'PL', 20.0, cam.cyg(z) + 20, z, hc=30, auto_hc=True)
        cam.to(50, 'lin', zmul=1.04)
        path(M, [(D.f, 120.0, 90.0), (D.f + 30, 110.0, 0.0)], e='out')
        D.fx('motes', 60, 'over', kind='dust', n=30, wind=(0.4, -0.3), alpha=0.6)
        sfx(pick('tech/propulseurs/turbine_arret'), 0.5, at=M, dur=1.4, fo=0.5)
        yield 24
        M.play('se_pose', fps=0, loop='once', air=True); M.t = 0.0; M._set(); M.face = -1     # pointes des pieds vers le bas
        yield 6
        ground(M); M.play('se_pose', fps=0, loop='once'); M.t = 1.0; M._set(); M.face = -1     # pieds à plat
        yield 4
        M.pose('neutre'); M.face = -1
        for e_ in THR: e_['dur'] = max(0, D.f - e_['t0'])
        sfx(pick('tech/pas_robot/'), 0.5, at=M)
        yield 14
        show(M)
        M.pose('face_tete_basse'); M.face = -1
        gp(M, 28.0, sx=0.60, push=1.04, dur=66, label='GP « Illisibles »')
        S.eyes(M, amt=0.8, dur=16)
        yield 2
        yield line('metallix', 'Illisibles. Pas incassables.')
        # Evan à terre : il essaie de se relever, retombe
        phrase('Evan ne court plus')
        show(E)
        E.pose('sonne_assis'); E.face = -1
        gp(E, 26.0, sx=0.62, push=1.03, dur=60, label='GP Evan à terre')
        sfx(pick('ambiance/coeur/battement_coeur'), 0.6, dur=2.0, fo=0.4)
        yield 14
        E.pose('accroupi')
        yield 14
        E.raw('r15_10'); E.face = -1                       # touche_tombe_assis_sonne : retombe assis (dernière image)
        dust(E.x, 0, 'dust_s', dur=10)
        sfx(pick('combat/chutes/chute_legere'), 0.5, at=E)
        yield from til(A_PUITS - 2)
        # il tourne enfin la tête… vers la trappe
        phrase('le puits : il en manque un')
        show(M)
        M.pose('neutre'); M.face = -1
        gp(M, 26.0, sx=0.40, push=1.03, dur=24, label='GP il tourne la tête')
        yield 6
        M.play('tourne_la_tete', fps=0, loop='once'); M.t = 0.0; M._set(); M.face = 1     # tête vers nous…
        sfx(pick('tech/servos/servo_petit'), 0.45, at=M)
        yield 5
        M.t = 1.0; M._set(); M.face = 1                                                       # …puis de profil, vers la trappe
        S.eyes(M, amt=1.0, dur=14)
        yield 11
        # la trappe ouverte : une lueur bleu-blanc monte du puits
        show()
        z = 9.0
        cut('trappe', 'PM', X_HN0, cam.cyg(z) + 4, z, hc=40, auto_hc=True)
        D.fx('rays', 24, 'over', x=X_HN0, y=2, d=D_HN0, n=10, len=260, color=(255, 240, 220), alpha=0.3)
        D.fx('orb', 24, 'under', x=X_HN0, y=2, d=D_HN0, r=9, scheme='white', alpha=0.5)
        yield 22
        # vue scanner : dans le puits, une petite silhouette qui monte
        for e_ in SLAB + FIS: e_['dur'] = max(0, D.f - e_['t0'])
        set_view('puits')
        show(SA)
        SA.x, SA.y, SA.d = 10.0, 520.0, 0.0; SA.face = 1
        SA.play('s_eleve_bras_le_long_du_corps', fps=7.5, loop='once', air=True)     # jouée une fois sur toute la montée
        dt.cam_puits(cam, 600.0, cx=SA.x, z=2.6)
        cam.jx = cam.jy = 0.0
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan='insert', label='puits', valeur='vue scanner', z=1.5, vue='puits'))
        path(SA, [(D.f, 10.0, 520.0), (D.f + 56, 10.0, 600.0)], e='lin')
        S.scan(56, target=SA, lock_at=12, card=dict(who='sasaki', threat='MENACE : CRITIQUE', t0=20, cps=2.6, x=W * 0.035, y=H * 0.255),
               glitch_at=(5, 11, 23, 37, 44), tint=0.5, max_s=2.0)
        sfx(pick('tech/scan/scanner_rapide'), 0.5, dur=1.6, fo=0.3)
        sfx(pick('tech/glitch/interference_hf'), 0.3, dur=1.8, fo=0.4)
        sfx(pick('tech/bips/gache_electrique'), 0.3, f=D.f + 12)
        yield 56
        # « …Il en manque un. »
        set_view('toit')
        SLAB.append(D.fx('s17_dalle_toit', N, 'under', pts=dt.TROU, variant=var_s[0], y=2.0, T=4.0, tilt=0.0, glow=0.0, fissures=0.35)); SLAB[-1]['keep'] = True
        show(M)
        M.pose('neutre'); M.face = 1
        gp(M, 32.0, sx=0.40, push=1.06, dur=A_FIN - D.f + 1, label='GP « Il en manque un »', tete=0.12)
        S.eyes(M, amt=1.0, dur=A_FIN - D.f)
        S.core_pulse(M, n=1, period=60, peak=0.7, base=0.3)
        yield 4
        fis = D.fx('s17_fissure', N, 'over', attach=M, off='core', r=8.0, grow=1); fis['keep'] = True; FIS.append(fis)
        yield line('metallix', '…Il en manque un.')
        # dernier plan : derrière lui, la trappe ; la lueur monte
        show(M)
        M.pose('neutre'); M.face = 1
        z = 6.0
        cut('vers la trappe', 'PM', (M.x + X_HN0) / 2 + 10, cam.cyg(z) + 14, z, hc=34, auto_hc=True)
        cam.to(max(1, A_FIN + 1 - D.f), 'lin', zmul=1.08, cx=X_HN0 - 10)
        n_ = max(1, A_FIN + 1 - D.f)
        D.fx('orb', n_, 'under', x=X_HN0, y=2, d=D_HN0, r=9, scheme='white', alpha=0.5)
        D.fx('rays', n_, 'over', x=X_HN0, y=2, d=D_HN0, n=10, len=260, color=(225, 240, 255), alpha=0.3)
        D.fx('motes', n_, 'over', kind='dust', n=18, wind=(0.0, -1.2), alpha=0.6)
        sfx(pick('tech/scan/scanner_rapide'), 0.3, dur=1.0, fo=0.4)
        yield from til(A_FIN + 1)

    def vis_task():
        """effets attachés à Metallix : la fissure n'est dessinée que s'il est à l'image ; les flammes des semelles seulement en vol"""
        while True:
            for e_ in FIS: e_['p']['cache'] = not M.visible
            for e_ in THR: e_['p']['power'] = 1.0 if (M.visible and M.y > 3.0) else 0.0
            yield 1

    def main():
        now(vis_task(), 'fx')
        yield from sec_arrivee()
        yield from sec_combat()
        yield from sec_popup()
        yield from sec_rafale()
        yield from sec_riposte()
        yield from sec_dalle()
        yield from sec_fin()

    kit.musique(D, MUSIC, debut_s=MO, db=0.0, fondu_in=0.3, fondu_out=0.05,
                cles=[(0, -2.0), (A_COMBAT - 2, -2.0), (A_COMBAT, 0.0), (A4 - 30, 0.0), (A4, -7.0), (A5 + 40, -7.0), (A5 + 52, -2.0),
                      (A_12 - 30, 0.0), (N - 1, 0.0)])
    kit.sfx(D, pick('ambiance/vent/vent_fort_village'), 0.25, dur=N / FPS, fi=1.0, fo=0.5)
    D.run(main())
    rythme(D)
    return D


def rythme(D):
    """mesures : contacts / s (scène et temps de combat), coupes / min, temps de parole"""
    tl = D.kit['tl']
    imp = [i for i in tl['impacts'] if i.get('type') in ('coup', 'tir', 'onde', 'ecrase')]
    cuts = [c for c in tl['coupes'] if 0 < c['image'] < D.N]
    dur = D.N / FPS
    reps = tl['repliques']
    talk = sum(r['duree_images'] for r in reps) / FPS
    ph = tl['phrases'] + [dict(image=D.N, nom='fin')]
    combat_f = 0
    for p_, q_ in zip(ph[:-1], ph[1:]):
        ii = [i['image'] for i in imp if p_['image'] <= i['image'] < q_['image']]
        if ii: combat_f += min(q_['image'], max(ii) + 30) - min(ii) + 15
    cf = sorted({c['image'] for c in cuts})
    gaps = np.diff(cf).tolist() if len(cf) > 2 else []
    combat_cuts = [c for c in cf if any(abs(c - i['image']) < 60 for i in imp)]
    tl['rythme'] = dict(duree_s=round(dur, 2), contacts=len(imp), contacts_par_s=round(len(imp) / dur, 2),
                        temps_de_combat_s=round(combat_f / FPS, 1), contacts_par_s_combat=round(len(imp) / max(1, combat_f / FPS), 2),
                        coupes=len(cuts), coupes_par_min=round(len(cuts) / (dur / 60.0), 1),
                        coupes_pres_des_coups=len(combat_cuts),
                        plan_median_s=round(float(np.median(gaps)) / FPS, 2) if gaps else None,
                        plus_long_plan_s=round(max(gaps) / FPS, 2) if gaps else None,
                        repliques=len(reps), temps_de_parole_s=round(talk, 1), esquives=len(tl['esquives']),
                        images_blanches=len(tl['images_blanches']), fin_compte_a_rebours=f'{(COMPTE0 - int(D.N / FPS)) // 60:02d}:{(COMPTE0 - int(D.N / FPS)) % 60:02d}')
    print('  RYTHME', tl['rythme'])


if __name__ == '__main__':
    kit.run(build, NOM, fondu=(0, 0), titre='Scène 17 — Le toit')
