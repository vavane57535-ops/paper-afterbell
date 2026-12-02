"""SCÈNE 18 « La tour et la corbeille » (story/structure.md §4, 22:25 -> 24:28, fiche 123 s ; rendue en ~136 s : dialogues posés,
kit.TEMPO_DIALOGUE = 1.3 / PAUSE_DIALOGUE = 15, les combats restent serrés) — compte à rebours 05:35 -> 03:32.

  python3 -I scenes/s18_la_tour.py            construit, mixe, rend out/film/s18.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s18_la_tour.py build      construction + timeline + crédits (+ mesures de rythme)
  python3 -I scenes/s18_la_tour.py png [f …]  images de contrôle pleine taille (out/film/s18_controle/) + planche
  python3 -I scenes/s18_la_tour.py planche    planche-contact 2 images/s + rafales ±4 images autour des impacts (work/s18/)

Déroulé (fiche §4 sc. 18), en montage alterné :
  A  ESCALIER (0 -> 34 s)   les sentinelles bloquent l'escalier. « On a plus de rôle. » / « On a encore nos jambes. »
                            Dos à dos, sans pouvoirs, à mains nues : 5 phrases de combat calées sur « Dream Raid » (le coup
                            lourd de chaque phrase tombe sur l'accent du morceau, toutes les 6,76 s) ; Luna débordée (les
                            sentinelles lui tapent sur la tête) : « Moi je trouve que ça se passe très bien ! » ; insert du puits :
                            Sasaki monte, derrière lui les panneaux s'effacent. Coup final à 33,8 s (dernier accent fort).
  A' PUITS (34 -> 47 s)     la musique tombe : Sasaki monte le puits des paramètres ; « #memes supprimé », « #annonces
                            supprimé » ; le panneau « Membres — Bannis : Ink, Darky » s'efface -> la corbeille.
  B  CORBEILLE (47 -> 80 s) Ink de dos, les logs qui flottent ; Darky assis ; le ciel « SUPPRESSION : 04:4x — CORBEILLE
                            INCLUSE » ; le bord part en pixels ; les répliques d'Ink et de Darky ; Darky assemble sa machine de
                            débris (même machine que la scène 19) ; la diode du vieux bot ; « Une connexion. Un message. Un seul. »
  C  PUITS (80 -> 105 s)    Sasaki atteint « Intégrations » ; Metallix, en haut du puits (il vient du toit) : « J'ai dit qu'ils
                            restaient. Pas qu'il montait. » ; tirs ; insert escalier (2e vague) ; le grand tir sur le sommet du
                            morceau (217,89 s) : Sasaki touché (le seul ralenti de la scène).
  D  CHUTE                  il tombe, se rattrape d'une main au bord du panneau, le doigt au-dessus du bouton ; il tremble.
  E  CORBEILLE              « Sasaki est aux intégrations. Il bouge plus. » ; Darky tape.
  F  PUITS (fin)            « Darky est en train d'écrire… » (ça ne s'arrête pas) -> « sasaki. règle ce problème. » ;
                            « …Y a marqué appuyer ici. » ; silence total ; le doigt descend (l'appui est la 1re image de la
                            scène 19, même position : main au bord gauche du bouton, x -134, pieds ~1790).

Musique : « Dream Raid » (Matthew Pablo, CC-BY 3.0) repris UNE MESURE avant la fin de la scène 17 (110,77 s : la mesure est
rejouée au raccord) et joué jusqu'à sa fin, avec 6 mesures du passage calme rejouées dans la corbeille (voir SH, TM, FA) : les
temps forts restent calés (les images citées ci-dessous sont celles de l'ancien montage de 123 s, SH les convertit) ; son sommet (217,89 s) tombe sur le tir qui
touche Sasaki ; il s'éteint tout seul sur le doigt (silence total). Dans la corbeille, « Perpetual Tension » (Zander
Noriega, CC-BY 3.0) très bas par-dessus, et « Dream Raid » baissé. Montage écrit dans work/s18/ (crédité).
Compte à rebours : 335 s (05:35) à l'image 0, calculé à partir du numéro d'image.
"""
import os, sys, math, json, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop as _bd  # noqa: F401  (ordre d'import des décors, comme dans les processus de rendu)
from engine import kit, decor_tour as dt, decor_cyber as dc, ui, rtool, paths
from engine import s18_tour as T
T.register()
from engine.director import FPS, ease
from engine.camera import Cam
from engine.gfx import W, H

kit.TEMPO_DIALOGUE = 1.3                      # consigne : rapide pour les combats, PAS pour les dialogues (répliques plus longues
kit.PAUSE_DIALOGUE = 15                       # à l'écran + 0,5 s de respiration après chaque réplique)

NOM = 's18'
WORK = os.path.join(ROOT, 'work', 's18')
os.makedirs(WORK, exist_ok=True)
MUSIC = 'assets/music/libres/05_bataille_epique/dream_raid_full.mp3'
MUS2 = 'assets/music/libres/03_tension_intrusion/perpetual_tension.mp3'
MO17 = 112.47                                 # « Dream Raid » : la scène 17 s'arrête là
BEATS = np.load(os.path.join(ROOT, 'work', 's17', 'dream_beats.npy'))   # temps des battements du morceau (lecture seule)
_BI = np.arange(len(BEATS), dtype=float)
# Dialogues plus posés (consigne) : la scène gagne du temps à trois endroits, sans casser les calages sur le morceau
#  1. au raccord avec la scène 17 : on reprend UNE MESURE (4 temps) plus tôt -> les deux répliques d'ouverture respirent ;
#  2. dans la corbeille (Dream Raid à -7 dB sous Perpetual Tension) : 24 temps (6 mesures) du passage calme rejoués
#     (reprise sur un temps, fondu de 60 ms) -> les répliques d'Ink et de Darky prennent leur temps ;
#  3. à la fin : 1 s de plus avant le doigt (la musique est éteinte).
_k17 = int(np.argmin(np.abs(BEATS - MO17)))
MO = MO17 - float(BEATS[_k17] - BEATS[_k17 - 4])     # ~110,77 s
K0 = int(round((MO17 - MO) * FPS))                   # ~51 images
_js = int(np.argmin(np.abs(BEATS - 169.3)))
T_S = float(BEATS[_js])                              # temps du morceau où l'on rejoue les 24 temps précédents
L_S = float(BEATS[_js] - BEATS[_js - 24])            # ~10,0 s
K_S = L_S * FPS
KB = int(round(K_S))                                 # ~301 images
KF = 30
F_SPLICE = int(round((T_S - MO) * FPS))              # image de la reprise (dans la 1re réplique d'Ink)
COMPTE0 = 335                                 # 05:35 au début de la scène
N = 3690 + K0 + KB + KF                       # ~136 s (fiche : 123 s ; +11 % : dialogues posés) ; 03:32 à la dernière image
FPS_COMPTE = 30.0 * (N - 1) / 3689.0          # le compte à rebours va de 05:35 à 03:32 sur la scène (raccord avec la 19)


def SH(f):
    """image de l'ancien montage (123 s) -> image du nouveau"""
    return f + K0 + (KB if f >= 1700 else 0) + (KF if f >= 3600 else 0)


def TM(f):
    """image de la scène -> temps du morceau"""
    return MO + f / FPS - (L_S if f >= F_SPLICE else 0.0)


def B_T(b):
    return float(np.interp(b, _BI, BEATS))


def B_OF(t):
    return float(np.interp(t, BEATS, _BI))


def F(b):
    """indice de temps du morceau -> image de la scène"""
    return FA(B_T(b))


def FA(t):
    return int(round((t - MO) * FPS + (K_S if t > T_S else 0.0)))


ACC = [round(B_OF(MO17 + 6.7565 * k)) for k in range(6)]      # accents de phrase (temps du morceau) : images 0, 203, 405, 608, 811, 1014
F_ACC = [F(b) for b in ACC]
F_DROP = FA(146.62)                           # le morceau retombe (fin de la grande partie)
F_HIT = FA(217.89)                            # le sommet du morceau : le tir qui touche Sasaki
F_A2 = SH(1068)                                   # fin de la coda de l'escalier -> le puits
F_B = SH(1420)                                    # la corbeille
F_C = SH(2400)                                    # le puits : les intégrations
F_E = SH(3268)                                    # la corbeille (2)
F_F = SH(3398)                                    # le puits (fin)
F_DOIGT = SH(3600)                                # l'insert du doigt (silence total)

GPK = 2.1                                     # facteur des gros plans (z ~ 20-30 : tête et buste)
GRADE_ESC = dict(kit.GRADE_BG, sat=0.98, mul=(0.86, 0.85, 0.84))
GRADE_PUITS = dict(kit.GRADE_BG, sat=1.0, mul=(0.84, 0.84, 0.86))
GRADE_MENACE = dict(kit.GRADE_BG, sat=1.04, mul=(0.60, 0.58, 0.66))   # Metallix est là : le puits s'assombrit (lisibilité des tirs)
GRADE_CORB = dict(kit.GRADE_BG, sat=0.92, mul=(0.86, 0.86, 0.88))
RIM_LAMPE = dict(color='#ffd8a8', amt=0.5, light=(-0.7, 1.0), width=1, halo=0.12, keep_outline=True)
RIM_PUITS = dict(color='#d8ecff', amt=0.55, light=(0.2, 1.0), width=1, halo=0.16, keep_outline=True)
RIM_CORB = dict(color='#eef6ff', amt=0.4, light=(0.6, 1.0), width=1, halo=0.12, keep_outline=True)
RIM_M = dict(color='#cfe6ff', amt=0.85, light=(0.3, 1.0), width=1, halo=0.4)
MX, MY = 170.0, 2230.0                        # Metallix en haut du puits (à droite : le tir pousse Sasaki vers la gauche)
B_ = dt.BOUTON                                # bouton « Retirer l'autorisation » : centre (0, 1806), 250 x 44
X_MAIN, Y_MAIN = B_['x'] - B_['w'] / 2 - 3.0, B_['y'] + B_['h'] / 2      # la main de Sasaki : bord haut gauche du bouton

MUS_CREDIT = ("« Dream Raid (Cinematic Action Soundtrack) » par Matthew Pablo (www.matthewpablo.com) — CC-BY 3.0, OpenGameArt "
              "(https://opengameart.org/content/dream-raid-cinematic-action-soundtrack), repris à 110,77 s (une mesure rejouée au raccord "
              "avec la scène 17, 6 mesures du passage calme rejouées dans la corbeille) jusqu'à la fin ; "
              "avec « Perpetual Tension » par Zander Noriega — CC-BY 3.0, OpenGameArt "
              "(https://opengameart.org/content/perpetual-tension), très bas dans la corbeille (montage : work/s18/)")


def build():
    D, S = kit.scene(images=N, vue=dt.bg('escalier'), lumiere='nuit')
    D.bg['grade'] = dict(GRADE_ESC)
    cam = D.cam
    TL = D.kit['tl']
    TL.update(scene=18, titre='La tour et la corbeille', plans=[], esquives=[], images_blanches=[], phrases=[], tirs=[], ralenti=[],
              compte_a_rebours=dict(debut='05:35', fin='03:32', debut_s=COMPTE0),
              musique_suite=dict(fichier=MUSIC, reprise_s=round(MO, 3), fin_scene_17_s=MO17, mesure_repetee_au_raccord=True,
                                 reprise_corbeille=dict(temps_s=round(T_S, 3), duree_s=round(L_S, 3), image=F_SPLICE),
                                 sommet_s=217.89, image_sommet=F_HIT))
    A = kit.acteur(D, 'ashura', 20.0, face=1, pose='garde_prete', contour=False)
    L = kit.acteur(D, 'luna', -20.0, face=-1, pose='en_garde', contour=False)
    SA = kit.acteur(D, 'sasaki', 0.0, face=1, contour=False)
    I = kit.acteur(D, 'ink', 190.0, face=1, pose='de_dos', contour=False)
    DK = kit.acteur(D, 'darky', 60.0, face=1, pose='assis_par_terre', contour=False)
    M = kit.acteur(D, 'metallix', 40.0, face=-1, pose='neutre', contour=False)
    MA = kit.acteur(D, 's18_machine', -60.0, face=1, contour=False)
    MA.raw('r0_2')
    SENT = [S.add('s18_sentinelle', x=0, y=40, face=1, name=f's{i}', visible=False) for i in range(18)]
    HEROS = [A, L, SA, I, DK, M, MA]
    ALL = HEROS + SENT
    for s in SENT:
        s.play('tourne', fps=16, start=int(s.name[1:]) % 3); s.shadow = dict(flat=0.25, amt=0.55); s.bob = False; s.by = 40.0; s.z = 1
    for a in (SA, M): a.shadow = False
    M.z = 2
    for a in ALL: a.visible = False
    VIEW = ['escalier']
    EFF = [0]                                  # panneaux du puits effacés (du bas)
    MEN = [False]                              # Metallix est dans le puits (étalonnage plus sombre)

    # ================================================================== OUTILS (repris de la scène 17, adaptés)
    def show(*acts):
        for a in ALL: a.visible = a in acts

    def now(gen, cat='act'):
        return kit.maintenant(D, gen, cat)

    def freeze(n):
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    def til(f):
        n = int(f) - D.f
        if n > 0: yield n
        elif n < 0: print(f'  ! til({int(f)}) dépassé de {-n} images (image {D.f})')

    dec = {'escalier': [], 'puits': [], 'corbeille': []}

    def rims(vue):
        r = {'escalier': RIM_LAMPE, 'puits': RIM_PUITS, 'corbeille': RIM_CORB}[vue]
        for a in (A, L, SA, I, DK, MA): S.rim(a, **r)
        S.rim(M, **RIM_M)
        for s in SENT: S.rim(s, '#ffd0a0' if vue == 'escalier' else '#d8ecff', amt=0.45, light=(-0.6, 1.0), width=1, halo=0.16)

    def set_view(vue, eff=None, lum='pale', presse=False):
        if eff is not None: EFF[0] = eff
        if vue == 'escalier':
            D.bg = dt.bg('escalier'); D.bg['grade'] = dict(GRADE_ESC)
        elif vue == 'puits':
            D.bg = dt.bg('puits', 'bleu', efface=EFF[0], presse=presse); D.bg['grade'] = dict(GRADE_MENACE if MEN[0] else GRADE_PUITS)
        else:
            D.bg = dc.bg('corbeille', lum); D.bg['grade'] = dict(GRADE_CORB)
        D.post['grade'] = dict(kit.GRADE_POST); D.post['vignette'] = 0.6
        VIEW[0] = vue
        for u in D.uis:                                # les notifications ne passent pas d'un lieu à l'autre
            if u['kind'] == 'notify' and u['t0'] <= D.f and (u['dur'] or 0) > D.f - u['t0']: u['dur'] = max(0, D.f - u['t0'])
        D.decals = tuple(dec.get(vue, ()))
        D.kit['vue'] = vue
        rims(vue)
        for a in ALL: a.shadow = (False if (vue != 'escalier' and a in (SA, M) or a in SENT and vue != 'escalier')
                                  else (dict(flat=0.25, amt=0.55) if a in SENT else a.shadow if a.shadow else True))

    def efface(n):
        """le puits : les n panneaux du bas deviennent des fantômes (nouvelle variante du décor)"""
        EFF[0] = n
        if VIEW[0] == 'puits':
            D.bg = dt.bg('puits', 'bleu', efface=n); D.bg['grade'] = dict(GRADE_MENACE if MEN[0] else GRADE_PUITS)

    def decal(vue, kind, u, v=0.0, r=30.0):
        D.seed += 1
        dec[vue].append((kind, round(float(u), 1), round(float(v), 1), round(float(r), 1), D.seed))
        if VIEW[0] == vue: D.decals = tuple(dec[vue])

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

    def cut_puits(label, y, cx=0.0, z=3.6, regard=0.5, kind='action', val='PM', roll=0.0):
        """coupe dans le puits (caméra à la hauteur y, œil à la même hauteur : les panneaux défilent en parallaxe)"""
        cut(label, val, cx, y, z, hc=y + (regard - 0.5) * 200, auto_hc=False, kind=kind, roll=roll)
        if MEN[0]:                                   # Metallix est là : le haut de l'image s'assombrit (les tirs rouges se lisent)
            D.fx('shade', 900, 'under', y0=0.95, y1=0.0, amt=0.52, color=(60, 46, 42))

    def phrase(nom):
        TL['phrases'].append(dict(image=D.f, temps_s=round(D.f / FPS, 2), nom=nom))
        TL['plans'].append(dict(debut=D.f, debut_s=round(D.f / FPS, 3), titre=nom))

    def bbox(a):
        return kit.bbox(a)

    def ctr(a):
        b = kit.bbox(a)                                # (x0, x1, y0, y1)
        return (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0

    def top_of(a, specs=()):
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

    def gp(a, z, sx=None, hc=20, push=1.04, dur=60, label='GP', val='GP', roll=0.0, tete=0.10, taille=1.12, poses=(), dy=0.0):
        """gros plan : haut du perso à `tete` du haut de l'image ; perso <= taille x H"""
        h = kit.hauteur_debout(a)
        z = min(z * GPK, taille * H / h)                 # GPK : les valeurs de z des appels sont des plans « taille »
        if sx is None: sx = 0.36 if a.face > 0 else 0.64
        d0 = a.d
        top = (bbox(a)[3] if a.air else a.y + top_of(a, poses))
        if VIEW[0] == 'puits':
            cy_ = top - (0.5 - tete) * H / z + dy
            cut(label, val, a.x - (sx - 0.5) * W / z, cy_, z, hc=cy_, roll=roll, auto_hc=False, kind='gros')
        else:
            cut(label, val, a.x - (sx - 0.5) * W / z, top - (0.5 - tete) * H / z + dy, z, hc=hc, roll=roll, kind='gros')
        if d0: TRICHE[a] = d0; a.d = 0.0
        D.kit['cadre'] = a; D.kit['sx_parle'] = sx
        GPI.update(a=a, z=z, tete=tete, f=D.f)
        cam.to(dur, 'lin', zmul=push)

    def line(perso, texte, x=None, maxw=None, pos='bas', **kw):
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

    def claim(a):
        tok = object(); a._mtok = tok
        return tok

    def path(a, pts, e='lin', cat='act'):
        tok = claim(a)

        def g():
            for (f0, x0, y0), (f1, x1, y1) in zip(pts[:-1], pts[1:]):
                n = max(1, int(f1 - f0))
                for i in range(1, n + 1):
                    if a._mtok is not tok: return
                    u = ease(i / n, e)
                    a.x = x0 + (x1 - x0) * u; a.y = y0 + (y1 - y0) * u
                    yield 1
        return now(g(), cat)

    def frames_at(a, anim, keys, air=None, cat='act'):
        an = a.sh.anim(anim)
        for (_, k) in keys:
            gk = an['frames'][k]
            if gk in a.sh.cat.avoid:
                raise ValueError(f'frames_at : {a.char}.{anim}[{k}] = {gk} est « à éviter »')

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

    def setp(a, spec):
        if spec is None: return
        if isinstance(spec, tuple): a.pose(spec[0], k=spec[1])
        elif isinstance(spec, str) and len(spec) > 1 and spec[0] == 'r' and spec[1].isdigit() and '_' in spec: a.raw(spec)
        else: a.pose(spec)

    def gap_px(Att, Vic):
        return S.contact_px(Att, Att.gk, Att.faces, Att.air, Vic)

    def is_s(a):
        return a.char == 's18_sentinelle'

    def pin_top(a, x, y):
        """place a pour que le haut de son image affichée (la main levée) soit en (x, y)"""
        fr = a.sh.frame(a.gk, a.faces, a.air); m = fr.rgba[..., 3] > 0; k = a.sh.scale
        ys, xs = np.where(m)
        top = ys.min(); sel = ys <= top + 2
        u = xs[sel].mean() + 0.5
        a.x = x - a.face * (u - fr.ax) * k
        a.y = y - (fr.ay - top) * k

    # ================================================================== SENTINELLES
    def spawn(s, x, y, d=0.0, flash=True, bob=True):
        s.visible = True; s.x = x; s.y = y; s.by = y; s.d = d; s.bob = bob; s.alpha = 1.0; s.rot = 0.0
        s.play('tourne', fps=16, loop='loop', start=(int(s.name[1:]) % 3))
        if flash:
            D.fx('orb', 6, 'over', x=x, y=y, r=12, scheme='red', alpha=0.85, d=d)
            D.fx('ring', 8, 'over', x=x, y=y, r0=3, r1=22, flat=1.0, color=(60, 60, 255), width=2.0, alpha=0.8, d=d)

    def bob_task():
        f = 0
        while True:
            for i, s in enumerate(SENT):
                if s.visible and s.bob: s.y = s.by + 2.4 * math.sin(0.16 * f + i * 1.3)
            f += 1
            yield 1
    D.go(bob_task(), 'fx')

    def kill(s, ang=0.0, power=2, big=False, delay=0):
        """la sentinelle explose (feu pixel, fumée, débris de métal, étincelles) et disparaît"""
        def g():
            if delay: yield delay
            cx, cy = s.x, s.y
            s.bob = False
            sc = (1.0 if big else 0.75) * min(1.4, 7.0 / max(2.0, cam.z * cam.zmul) * 1.4)
            D.fx('puff', 16, 'over', x=cx, y=cy, kind='fire_m', scale=sc, d=s.d)
            D.fx('puff', 30, 'over', delay=3, x=cx, y=cy, kind='smoke_m', scale=sc, vy=0.4, alpha=0.7, d=s.d)
            D.fx('debris', 26, 'over', x=cx, y=cy, n=9, speed=0.04 * U(), ang=ang, spread=140, pal='metal', size=0.5, g=0.0016 * U(), d=s.d)
            D.fx('sparks', 12, 'over', x=cx, y=cy, n=12, speed=0.02 * U(), scheme='red', ang=ang, spread=180, g=0.001 * U(), d=s.d)
            D.fx('orb', 5, 'over', x=cx, y=cy, r=10 + 6 * big, scheme='fire', alpha=0.9, d=s.d)
            sfx(pick('puissance/explosions/explosion_petite'), 0.42 + 0.12 * big, at=s, coup=2)
            yield 2
            s.visible = False
        now(g(), 'fx')

    def eyes_flare(ss, dur=8):
        for s in ss:
            D.fx('orb', dur, 'over', attach=s, x=s.x, y=s.y, r=7, scheme='red', alpha=0.7, d=s.d)
        sfx(pick('tech/bips/bip_'), 0.3)

    def swoop(s, x, y, n, e='out', d=None):
        """la sentinelle file vers (x, y) en n images (traînée rouge)"""
        s.bob = False
        s.trail_n = 2; s.trail_alpha = 0.35; s.trail_step = 1; s.trail_sil = (40, 30, 225)
        x0, y0 = s.x, s.y
        if d is not None: s.d = d
        tok = claim(s)

        def g():
            for i in range(1, n + 1):
                if s._mtok is not tok: s.trail_n = 0; return
                u = ease(i / n, e)
                s.x = x0 + (x - x0) * u; s.y = y0 + (y - y0) * u
                yield 1
            s.by = s.y; s.trail_n = 0
        return now(g(), 'fx')

    def smash(s, side, x_mur, big=False, through=False, follow=False):
        """projection d'une sentinelle (coup lourd) : elle file dans le mur / l'escalier et explose ; poussière, cratère"""
        s.bob = False
        x0, y0 = s.x, s.y
        n = max(6, int(abs(x_mur - x0) / 22.0))
        s.trail_n = 3; s.trail_alpha = 0.4; s.trail_step = 1; s.trail_sil = (60, 160, 255)
        s.play('tourne', fps=30, loop='loop')
        if follow: cam.follow(s, z=cam.z * cam.zmul, sp=0.4, offx=side * -30)
        claim(s)

        def g():
            for i in range(1, n + 1):
                u = 1 - (1 - i / n) ** 2
                s.x = x0 + (x_mur - x0) * u; s.y = y0 + (12.0 - y0) * u * 0.5
                yield 1
            s.trail_n = 0
            dust(s.x, 0, 'dust_l', vx=-side * 0.8, layer='over', dur=26, scale=1.2 if big else 0.9)
            dust(s.x, 18, 'dust_m', vx=-side * 0.5, vy=0.3, layer='over', dur=22)
            D.fx('debris', 30, 'over', x=s.x, y=s.y, n=14 if big else 9, speed=0.035 * U(), ang=90 + side * 40, spread=120, pal='rock',
                 size=0.9, g=0.003 * U())
            decal('escalier', 'crater', s.x - side * 10, 0.0, 26.0 if big else 18.0)
            sfx(pick('combat/chutes/impact_mur'), 0.6, at=s, coup=3)
            sfx(pick('combat/sol/debris_pierres'), 0.45, at=s)
            kill(s, ang=0 if side < 0 else 180, power=3, big=big)
            cam.shake(30 if not big else 60, 8)
        return now(g(), 'fx')

    # ================================================================== MOTEUR DE RAFALE (recette par poids, ref_combat §2.3)
    READY = {'ashura': 'garde_prete', 'luna': 'en_garde'}
    HURT = {'ashura': ('touche', 1), 'luna': 'touche'}
    BLOCK = {'ashura': ('garde', 0), 'luna': 'en_garde'}
    WT = {1: dict(ant=2, hs=2, shake=(15, 5), R=0.17, rec=0.3, rdur=4, hold=2),
          2: dict(ant=3, hs=4, shake=(30, 7), R=0.22, rec=0.9, rdur=6, hold=5),
          3: dict(ant=6, hs=7, shake=(60, 10), R=0.25, rec=1.3, rdur=9, hold=8),
          4: dict(ant=9, hs=9, shake=(170, 15), R=0.28, rec=1.5, rdur=10, hold=10)}
    RECF = {'hurt': 1.0, 'block': 0.45, 'absorb': 0.0, 'none': 0.0, 'whiff': 0.0}
    SCH = {'ashura': 'white', 'luna': 'white', 's18_sentinelle': 'red'}
    ready_of = {}

    def rdy(a, spec=None):
        if is_s(a):
            a.play('tourne', fps=16, loop='loop'); return
        if spec is not None: ready_of[a.char] = spec
        setp(a, ready_of.get(a.char, READY.get(a.char)))

    def place_rel(Att, Vic, mv, ay, side, lo=3, far=110.0, adj=None):
        """distance (Att - Vic) où l'image de contact touche (>= lo px), cherchée du plus loin ; adj='vic' : la cible (sentinelle)
        peut monter/descendre de quelques unités pour être à hauteur du pied/poing ; adj='att' : c'est l'attaquant (sentinelle).
        Renvoie (rel, dy de l'attaquant)."""
        Att.face = -side; y0 = Att.y; vy0 = Vic.y
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim']); gk = an['frames'][m['contact']]
        air = (an.get('ancre') == 'centre')
        x0 = Att.x; best = None; dyb = 0.0
        for dy in ((0.0, -2.0, 2.0, -4.0, 4.0, -6.0, 6.0, -9.0, 9.0, -12.0, 12.0) if adj else (0.0,)):
            if adj == 'vic': Vic.y = vy0 + dy; Att.y = ay
            else: Att.y = ay + dy
            for k in range(int(far * 4)):
                Att.x = Vic.x + side * (far - k * 0.25)
                if S.contact_px(Att, gk, an['faces'], air, Vic) >= lo:
                    best = Att.x - Vic.x; break
            if best is not None:
                dyb = dy; break
        Att.x = x0; Att.y = y0
        if best is None:
            Vic.y = vy0
            kit.avertir(D, f'[place_rel] image {D.f}: {Att.char}.{mv}[{gk}] y={ay:.1f} ne trouve pas {Vic.char}[{Vic.gk}] y={Vic.y:.1f} (côté {side})')
        return (best if best is not None else side * 10.0), (dyb if adj == 'att' else 0.0)

    def lead_h(Att, mv):
        m = S.move_def(Att, mv); an = Att.sh.anim(m['anim']); gk = an['frames'][m['contact']]
        return Att.sh.lead_point(gk, an['faces'], an.get('ancre') == 'centre')

    def snd_for(Att, Vic, p, r):
        out = []
        if r == 'block':
            out += [(pick('combat/parades/parade_garde' if p <= 2 else 'combat/parades/parade_lourde'), 0.75 + 0.05 * p),
                    (pick('combat/metal/metal_choc'), 0.45)]
        elif is_s(Vic):
            out += [(pick({1: 'combat/coups/coup_leger_fouette', 2: 'combat/coups/coup_poing_moyen', 3: 'combat/coups/coup_poing_lourd',
                           4: 'combat/coups/coup_poing_tres_lourd'}[p]), 0.7 + 0.08 * p),
                    (pick({1: 'combat/metal/metal_leger', 2: 'combat/metal/metal_clank', 3: 'combat/metal/metal_masse',
                           4: 'combat/metal/metal_tres_lourd'}[p]), 0.45 + 0.12 * p)]
        else:
            out += [(pick({1: 'combat/metal/metal_leger', 2: 'combat/metal/metal_clank', 3: 'combat/metal/metal_masse',
                           4: 'combat/metal/metal_tres_lourd'}[p]), 0.55 + 0.08 * p),
                    (pick('combat/coups/coup_ventre'), 0.45 + 0.08 * p)]
        if p >= 3:
            out.append((pick('combat/sol/debris_pierres'), 0.35 + 0.1 * p))
        return out

    def record(Att, Vic, mv, p, r, n_px, note='', kind='coup'):
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), temps_morceau_s=round(TM(D.f), 3), coup_n=len(TL['impacts']) + 1,
                                  attaquant=Att.char if hasattr(Att, 'char') else str(Att), cible=Vic.char, coup=mv, reaction=r,
                                  contact_px=int(n_px), puissance=p, coupe=len(TL['coupes']), type=kind, note=note, vue=VIEW[0]))

    def hitfx(Vic, hx, hy, p, sch, ang):
        Hv = float(Vic.sh.stand_h) if not is_s(Vic) else 24.0
        u = U()
        R = min(WT[p]['R'] * Hv * 2.4, 0.16 * u)          # étoile ~0,5-1 H du perso
        D.fx('hit', 3 + p, 'over', x=hx, y=hy, r=R, scheme=sch, ang=ang, n=9 + p, streaks=3 + 2 * p)
        D.fx('sparks', 8 + 2 * p, 'over', x=hx, y=hy, n=3 + 3 * p, speed=(0.010 + 0.005 * p) * u, scheme=sch if p < 3 else 'gold',
             ang=ang, spread=32, g=0.0012 * u)
        if p >= 2:
            D.fx('puff', 3, 'over', x=Vic.x, y=Vic.y + (0 if is_s(Vic) else Hv * 0.5), kind='white_m', scale=min(0.3 * Hv, 0.25 * u) / 18.0, alpha=0.6)
            if Vic.y < 2: dust(Vic.x - math.cos(math.radians(ang)) * 4, 0, 'dust_m', vx=math.cos(math.radians(ang)) * 0.8, layer='under', dur=12)
        if p >= 3:
            D.fx('orb', 5, 'under', x=Vic.x, y=Vic.y + (0 if is_s(Vic) else Hv * 0.5), r=min(Hv * 0.9, 0.3 * u), scheme='fire', alpha=0.42)
            D.fx('ring', 8 + p, 'under', x=hx, y=hy, r0=0.03 * u, r1=Hv * (1.2 + 0.3 * (p - 3)), flat=1.0, width=2.2, alpha=0.8)
            D.fx('debris', 24, 'over', x=hx, y=hy, n=6 + 3 * (p - 3), speed=0.035 * u, ang=ang, spread=28,
                 pal='metal', size=0.8, g=0.003 * u)
            for k_ in range(5 + 2 * (p - 3)):                                         # traits dans le sens du coup
                a_ = math.radians(ang + (k_ - 2.5) * 9)
                D.fx('streak', 4, 'over', delay=1, x=hx + math.cos(a_) * Hv * 0.3, y=hy + math.sin(a_) * Hv * 0.3,
                     x2=hx + math.cos(a_) * Hv * (1.1 + 0.15 * k_), y2=hy + math.sin(a_) * Hv * (1.1 + 0.15 * k_), w=2.2, scheme='gold', alpha=0.9)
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
        ant = max(1, min(st.get('ant', WT[p]['ant']), fi - free))
        t0 = fi - ant
        if D.f < t0: yield t0 - D.f
        ant = max(1, fi - D.f)
        side = st.get('side') or (1 if Att.x >= Vic.x else -1)
        if st.get('pre'): st['pre']()
        Vic._mtok = None; Att._mtok = None                                # arrête les trajets / reculs en cours (contact stable)
        if is_s(Vic):
            Vic.bob = False
            if st.get('vy') is not None: Vic.y = st['vy']
            elif not is_s(Att):
                lr_, lh_ = lead_h(Att, mv); Vic.y = (st.get('y', 0.0)) + lh_ - 1.0
            Vic.raw(Vic.gk)                                               # image fixe pendant l'échange (contact au pixel stable)
        if is_s(Att):
            Att.bob = False
            Att.trail_n = 2; Att.trail_alpha = 0.35; Att.trail_step = 1; Att.trail_sil = (40, 30, 225)
        Att.face = -side
        ay = st.get('y', Att.y if air else 0.0)
        whiff = (r == 'whiff')
        if not is_s(Vic): Vic.face = side
        vimp = st.get('vpose') or (None if r in ('absorb', 'none', 'whiff') else BLOCK.get(Vic.char) if r == 'block' else HURT.get(Vic.char))
        save_gk = (Vic.gk, Vic.anim, Vic.t, Vic.air, Vic.faces, Vic.frames, Vic.loop, Vic.fps)
        if vimp is not None: setp(Vic, vimp)
        if is_s(Att) and st.get('y') is None:                             # le bélier vise une hauteur du corps (pose d'impact)
            fr_ = Vic.sh.frame(Vic.gk, Vic.faces, Vic.air)
            ay = Vic.y + fr_.ay * Vic.sh.scale * st.get('hk', 0.6)
        adj = 'vic' if (is_s(Vic) and not is_s(Att) and st.get('vy') is None) else ('att' if is_s(Att) else None)
        rel, dya = place_rel(Att, Vic, mv, ay, side, lo=st.get('lo', 3), adj=adj)
        ay += dya
        rel += (side * 4.0 if whiff else 0.0)
        if vimp is not None:
            Vic.gk, Vic.anim, Vic.t, Vic.air, Vic.faces, Vic.frames, Vic.loop, Vic.fps = save_gk
        if st.get('vpre') is not None: setp(Vic, st['vpre'])
        if r == 'block' and BLOCK.get(Vic.char): setp(Vic, BLOCK[Vic.char])
        off0 = Att.x - Vic.x
        if st.get('frm') is not None: off0 = side * abs(st['frm'])
        if side * off0 < side * rel + 1.0: off0 = rel + side * 4.0
        y0 = Att.y
        Att.play(m['anim'], fps=0, loop='once', air=air)
        pre_k = [k for k in range(c) if frs[k] not in Att.sh.cat.avoid] or [c]
        hv = float(Vic.sh.stand_h) if not is_s(Vic) else 24.0
        if st.get('cam'): st['cam']()
        if p >= 3 and st.get('push', True): cam.to(ant, 'in', zmul=cam.zmul * (1.10 if p == 3 else 1.18))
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
        if vimp is not None and not whiff: setp(Vic, vimp)
        Att.t = float(c); Att._set(); Att.face = -side
        Att.x = Vic.x + rel; Att.y = ay
        lr, lh = Att.sh.lead_point(Att.gk, Att.faces, Att.air)
        hx = Att.x + Att.face * (lr - 1.0); hy = Att.y + lh
        if is_s(Att): hx, hy = Att.x + Att.face * 9.0, Att.y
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
            while n_px < 3 and kk < 12:
                Att.x -= side * 0.25; kk += 1
                n_px = S.contact_px(Att, frs[c], an['faces'], air, Vic)
            if n_px == 0:
                kit.avertir(D, f'[contact] image {D.f}: {Att.char}.{mv} ne touche pas {Vic.char} (V {Vic.gk} y {Vic.y:.1f}, A y {Att.y:.1f} x {Att.x - Vic.x:.2f})')
            elif n_px > 70:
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
                D.fx('hit', 4, 'over', x=hx, y=hy, r=WT[max(1, p - 1)]['R'] * hv * 1.6, scheme='white', ang=ang, n=9, streaks=5)
                cam.shake(*WT[max(1, p - 1)]['shake'])
                tint(Vic, 'q')
            else:
                hitfx(Vic, hx, hy, p, sch, ang)
                tint(Vic, SEQ[p])
            if st.get('smear', True) and p >= 2 and not is_s(Att):
                D.fx('smear', 3 + p, 'over', x=hx - Att.face * 5, y=hy - 2, r=hv * (0.3 + 0.08 * p) * (1.6 if is_s(Vic) else 1.0),
                     w=hv * 0.12, a0=-60, a1=30, scheme=sch, face=Att.face, alpha=0.85)
            for nm, vol in snd_for(Att, Vic, p, r):
                sfx(nm, vol, at=Vic, coup=max(2, p))
            if st.get('cri'): sfx(pick(st['cri']), 0.5, at=Vic)
            if p >= 4:
                sfx('puissance/grondements/tremblement_01', 0.4, start=3.0, dur=0.9, fi=0.02, fo=0.6, align=False, coup=4)
                cam.to(10, 'out', zmul=cam.zmul * 0.75)          # dézoom pendant la secousse (~3 %/image)
            hs = st.get('hs', WT[p]['hs'])
            if hs: freeze(hs)
        if st.get('on_hit'): st['on_hit'](hx, hy)
        yield max(1, hs + 1)
        if p >= 3 and not whiff and st.get('cu', True) and st.get('back', True):     # retour au plan pour la conséquence
            z_ = zwide[0]
            cut(f'{Vic.char} part', 'PM', Vic.x - side * 40, cam.cyg(z_) + 8, z_, hc=30, auto_hc=True)
        # ------------------------------------------------ conséquence : recul / projection, fin du geste
        if is_s(Att) and not st.get('stay'):                     # la sentinelle rebondit après son coup de bélier
            path(Att, [(D.f, Att.x, Att.y), (D.f + 7, Att.x + side * 26.0, Att.y + 8.0)], e='out', cat='fx')
            Att.trail_n = 0
        dist = st.get('dist', WT[p]['rec'] * (hv if not is_s(Vic) else 30.0) * RECF.get(r, 0.0))
        rdur = st.get('rdur', WT[p]['rdur'])
        if st.get('kill') and not whiff:
            kill(Vic, ang=0 if side < 0 else 180, power=p, delay=1)
        elif st.get('proj') and not whiff:
            st['proj'](side)
        elif dist and not whiff:
            vx0 = Vic.x; dxv = -side * dist
            tok = claim(Vic)

            def rec():
                for i in range(1, rdur + 1):
                    if Vic._mtok is not tok: return
                    Vic.x = vx0 + dxv * ease(i / rdur, 'out3'); yield 1
                if is_s(Vic): Vic.by = Vic.y
            now(rec(), 'fx')
            if dist >= hv * 0.6 and Vic.y < 2:
                S.dusty(Vic, rdur, every=2, k='skid', back=-side * 4)
                sfx(pick('combat/chutes/glissade_pierre'), 0.35, at=Vic, dur=0.6, fo=0.25)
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
        if is_s(Vic) and Vic.visible and not st.get('kill') and not st.get('proj'): rdy(Vic)

    def fight(steps, b0, label=''):
        """une rafale (tâche 'fx' : jamais décalée par les arrêts sur image) ; b des étapes relatifs à b0 (temps du morceau)"""
        state = {'b0': b0}

        def g():
            for i, st in enumerate(steps):
                yield from run_step(st, steps[i + 1] if i + 1 < len(steps) else None, state)
        return now(g(), 'fx')

    def H_(a, mv, b, v, p=2, r='hurt', **kw):
        return dict(a=a, mv=mv, b=b, v=v, p=p, r=r, **kw)

    def R_(s, b, v, p=1, r='hurt', frm=46.0, **kw):
        """coup de bélier d'une sentinelle"""
        return dict(a=s, mv='fonce', b=b, v=v, p=p, r=r, frm=frm, ant=kw.pop('ant', 5), **kw)

    def pair(A_, V_, z, offx=0.0, label='PM', roll=0.0, hc=30, sp=0.35, dy=6.0):
        cx = (A_.x + V_.x) / 2 + offx
        cut(label, 'PM', cx, cam.cyg(z) + dy, z, hc=hc, roll=roll, auto_hc=True)
        cam.follow(A_, V_, z=z, sp=sp, sz=0.3, offx=offx, offy=dy)

    def camf(A_, V_, z, offx=0.0, label='PM', roll=0.0, hc=30, dy=6.0):
        return lambda: pair(A_, V_, z, offx=offx, label=label, roll=roll, hc=hc, dy=dy)

    def wide(cx=0.0, z=3.8, dy=12.0, label='large', roll=0.0):
        cut(label, 'PL', cx, cam.cyg(z) + dy, z, hc=36, roll=roll, auto_hc=True, kind='large')

    def hop(a, anim, n=10, h=16.0, keys=None):
        """esquive : petit saut sur place (images du catalogue) ; finit au sol, prêt"""
        x0 = a.x; f0 = D.f
        keys = keys or [(f0, 0), (f0 + 2, 1), (f0 + 5, 2), (f0 + 8, 3)]
        frames_at(a, anim, keys, air=True, cat='fx')
        path(a, [(f0, x0, 0.0), (f0 + n // 2, x0, h), (f0 + n, x0, 0.0)], e='io', cat='fx')

        def g():
            yield n + 1
            a.y = 0.0; rdy(a)
        now(g(), 'fx')

    def baisse(a):
        """esquive basse : il se baisse (garde) le temps que la sentinelle passe au-dessus"""
        if a is L: L.pose('accroupie_aux_aguets')
        else: A.pose('garde', k=2)

    # ================================================================== A. ESCALIER
    HX = {}                                      # sentinelles par phrase

    def sec_escalier():
        phrase('A0 : les sentinelles bloquent l\'escalier')
        set_view('escalier')
        show(A, L, *SENT[:8])
        # l'escalier : les sentinelles descendent en flot (au fond, sur les marches), les yeux rouges
        for i, s in enumerate(SENT[:8]):
            mx, my = dt.MARCHES_A[min(13, 5 + i)]
            spawn(s, mx + 17, my + 22, d=168.0 - (i % 3) * 6, flash=False, bob=True)
        A.x, A.y, A.d = -150.0, 0.0, 0.0; A.face = 1; A.play('freine', fps=18, loop='once')
        L.x, L.y, L.d = -175.0, 0.0, 0.0; L.face = 1; L.play('derape', fps=14, loop='once')
        cut('escalier PL', 'PL', -40, cam.cyg(2.7) + 30, 2.7, hc=60, auto_hc=True, kind='large')
        cam.to(26, 'out', zmul=1.05, cx=-20)
        D.go(D.move(A, x=10.0, dur=12, e='out')); D.go(D.move(L, x=-30.0, dur=12, e='out'))
        S.dusty(A, 12, every=2, k='skid', back=6); S.dusty(L, 12, every=2, k='skid', back=6)
        sfx(pick('combat/whoosh/dash_rapide'), 0.5, at=A); sfx(pick('combat/chutes/glissade_pierre'), 0.45, at=L, dur=0.8, fo=0.3)
        for i, s in enumerate(SENT[:8]):
            D.fx('orb', 8, 'over', delay=4 + i * 2, x=s.x, y=s.y, r=8, scheme='red', alpha=0.8, d=s.d)
        sfx(pick('tech/bips/bip_'), 0.3, f=D.f + 6)
        sfx(pick('tech/servos/mecanisme_robot'), 0.35, f=D.f + 2)
        yield 14
        A.pose('garde_prete'); L.pose('en_garde'); A.face = 1; L.face = 1
        yield 10
        # « On a plus de rôle. » / « On a encore nos jambes. »
        show(L, A)
        L.face = 1
        gp(L, 13.0, sx=0.36, push=1.04, dur=60, label='GP Luna')
        yield 2
        yield line('luna', 'On a plus de rôle.', pose='bras_croises_regard_au_loin') - 2
        show(A, L)
        A.face = -1
        gp(A, 13.0, sx=0.64, push=1.04, dur=60, label='GP Ashura')
        yield line('ashura', 'On a encore nos jambes.', pose='rictus_se_reprend', apres='garde_prete')
        # ------------------------------------------------ tension : dos à dos, elles descendent
        phrase('P1 : dos à dos')
        show(A, L, *SENT[:8])
        A.x, A.face = 16.0, 1; L.x, L.face = -16.0, -1
        A.pose('garde_prete'); L.pose('en_garde')
        cut('dos à dos', 'PM contre-plongée', 0.0, cam.cyg(6.5) + 24, 6.5, hc=12, roll=2.0, auto_hc=True)
        cam.to(22, 'io', zmul=1.06, roll=-1.0)
        s0, s1, s2, s3 = SENT[0:4]
        tgt = [(s0, -62, 30), (s1, 64, 22), (s2, -70, 18), (s3, 70, 34)]
        for i, (s, x, y) in enumerate(tgt):
            s.d = 0.0
            swoop(s, x, y, 12 + 3 * i, e='out')
        for s in SENT[4:8]: s.visible = False
        eyes_flare([s0, s1, s2, s3], 10)
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.35)
        yield from til(F(ACC[1] - 4.0) - 4)
        # ------------------------------------------------ P1 (coup lourd sur l'accent de 119,23 s)
        t = fight([
            H_(L, 'coup_de_pied_croissant', -4.0, s0, p=1, cam=camf(L, s0, 10.0, label='P1 a', roll=-2), note='premier coup : Luna'),
            R_(s1, -3.5, A, p=1, r='block', note='Ashura pare le bélier', cam=camf(A, s1, 10.5, label='P1 b', roll=2)),
            H_(A, 'coup_tranchant', -3.0, s1, p=2, note='contre : coup de taille'),
            R_(s2, -2.5, L, p=1, r='whiff', dodge=lambda: baisse(L), note='Luna se baisse', cam=camf(L, s2, 9.5, label='P1 c', roll=-3)),
            H_(L, 'balayage_et_pied_tournoyant', -2.0, s2, p=2, note='balayage'),
            H_(A, 'coup_de_pied_haut', -1.0, s3, p=2, cam=camf(A, s3, 10.0, label='P1 d', roll=3)),
            H_(A, 'coup_de_pied_retourne', 0.0, s1, p=3, note='coup lourd sur l\'accent : dans le mur',
               proj=lambda side: smash(s1, side, 290.0 if side < 0 else -290.0, follow=True), back=False),
        ], b0=ACC[1])
        yield from D.join(t)
        # conséquence : la sentinelle s'écrase dans le mur
        yield from til(F_ACC[1] + 26)
        # ------------------------------------------------ respiration : « Suivant. »
        show(A, L, s0, s2, s3)
        A.face = 1; A.x = 30.0
        gp(A, 12.0, sx=0.36, push=1.03, dur=40, label='GP Ashura suivant')
        yield line('ashura', 'Suivant.', pose='provocation_bras_ouverts', apres='garde_prete')
        # ------------------------------------------------ P2 : Luna (coup lourd sur l'accent de 125,98 s)
        phrase('P2 : Luna')
        s4, s5, s6 = SENT[4:7]
        show(A, L, s0, s2, s3, s4, s5, s6)
        L.x, L.face = -20.0, -1; A.x, A.face = 24.0, 1
        for s in (s0, s2, s3): s.visible = False
        z = 7.0
        cut('P2 elles arrivent', 'PM', -40.0, cam.cyg(z) + 14, z, hc=26, auto_hc=True)
        spawn(s4, -150.0, 60.0, flash=True, bob=False); spawn(s5, -160.0, 30.0, flash=True, bob=False)
        spawn(s6, 150.0, 40.0, flash=True, bob=False)
        swoop(s4, -72.0, 28.0, 14); swoop(s5, -96.0, 36.0, 16); swoop(s6, 74.0, 22.0, 14)
        eyes_flare([s4, s5], 10)
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.35)
        yield from til(F(ACC[2] - 6.0) - 6)
        t = fight([
            R_(s4, -6.0, L, p=1, r='block', note='Luna pare', cam=camf(L, s4, 10.0, label='P2 a', roll=-2)),
            H_(L, 'coup_de_pied_croissant', -5.5, s4, p=2, note='contre'),
            R_(s5, -5.0, L, p=1, r='hurt', note='un bélier dans le dos de la garde', cri='voix/combat_femmes/effort_femme'),
            H_(L, 'coup_de_pied_croissant', -4.0, s5, p=1, cam=camf(L, s5, 11.0, label='P2 b', roll=3)),
            H_(L, 'balayage_et_pied_tournoyant', -3.5, s5, p=2, kill=True, note='la 2e explose'),
            R_(s6, -2.5, A, p=1, r='block', cam=camf(A, s6, 10.0, label='P2 c', roll=-2)),
            H_(A, 'coup_tranchant', -2.0, s6, p=2),
            H_(L, 'balayage_et_pied_tournoyant', 0.0, s4, p=3, note='coup lourd sur l\'accent : dans l\'escalier',
               cam=camf(L, s4, 9.0, label='P2 lourd', roll=2), back=False,
               proj=lambda side: smash(s4, side, -280.0 if side > 0 else 280.0, follow=True)),
        ], b0=ACC[2])
        yield from D.join(t)
        yield from til(F_ACC[2] + 22)
        # ------------------------------------------------ insert : le puits, Sasaki monte
        yield from puits_insert_1()
        # ------------------------------------------------ P3 : ensemble (coup lourd sur l'accent de 132,74 s)
        phrase('P3 : ensemble')
        set_view('escalier')
        s7, s8, s9, s10 = SENT[7:11]
        show(A, L, s6, s7, s8, s9, s10)
        A.x, A.face, A.y = 22.0, 1, 0.0; L.x, L.face, L.y = -22.0, -1, 0.0
        A.pose('garde_prete'); L.pose('en_garde')
        s6.x, s6.y = 96.0, 30.0
        wide(0.0, z=4.2, dy=16.0, label='P3 large')
        spawn(s7, 150.0, 70.0, bob=False); spawn(s8, -150.0, 60.0, bob=False); spawn(s9, 160.0, 20.0, bob=False); spawn(s10, -170.0, 30.0, bob=False)
        swoop(s7, 66.0, 18.0, 12); swoop(s8, -68.0, 34.0, 12); swoop(s9, 92.0, 32.0, 14); swoop(s10, -98.0, 28.0, 14)
        swoop(s6, 130.0, 50.0, 10)
        eyes_flare([s7, s8, s9, s10], 10)
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.35)
        yield from til(F(ACC[3] - 5.0) - 4)
        t = fight([
            H_(A, 'coup_tranchant', -5.0, s7, p=1, cam=camf(A, s7, 10.0, label='P3 a', roll=2)),
            H_(L, 'coup_de_pied_croissant', -4.5, s8, p=1, cam=camf(L, s8, 10.0, label='P3 b', roll=-2)),
            R_(s9, -4.0, A, p=2, r='hurt', note='Ashura encaisse', cam=camf(A, s9, 9.5, label='P3 c', roll=3),
               cri='voix/combat_hommes/coup_recu_homme'),
            H_(A, 'coup_de_pied_haut', -3.0, s9, p=2, note='il rend le coup'),
            H_(L, 'balayage_et_pied_tournoyant', -2.5, s8, p=2, kill=True, cam=camf(L, s8, 10.5, label='P3 d', roll=-2)),
            R_(s10, -1.5, L, p=1, r='block'),
            H_(A, 'coup_de_pied_retourne', 0.0, s9, p=3, note='coup lourd sur l\'accent', cam=camf(A, s9, 9.0, label='P3 lourd', roll=2),
               back=False, proj=lambda side: smash(s9, side, 290.0 if side < 0 else -290.0, follow=True)),
        ], b0=ACC[3])
        yield from D.join(t)
        yield from til(F_ACC[3] + 20)
        # ------------------------------------------------ Luna débordée : elles lui tapent sur la tête
        phrase('Luna débordée')
        s11 = SENT[11]
        show(A, L, s7, s10, s11, s6)
        L.x, L.face = -24.0, -1; L.pose('en_garde'); A.x, A.face = 60.0, 1; A.pose('garde_prete')
        s7.x, s7.y = -60.0, 52.0; s10.x, s10.y = -90.0, 36.0; s6.x, s6.y = 10.0, 58.0
        spawn(s11, -150.0, 46.0, bob=False)
        for s in (s7, s10, s6): s.visible = True; s.bob = True; s.by = s.y; s.play('tourne', fps=16, loop='loop')
        swoop(s11, -40.0, 54.0, 10)
        z = 6.0
        cut('Luna débordée', 'PM', -30.0, cam.cyg(z) + 18, z, hc=26, auto_hc=True)
        cam.to(40, 'lin', zmul=1.05)
        bb = B_OF(TM(D.f + 10))
        t = fight([
            R_(s7, 0.5, L, p=1, r='hurt', y=None, hk=0.86, frm=30, note='bonk sur la tête', vpose='touche', vafter='en_garde'),
            R_(s11, 1.5, L, p=1, r='hurt', hk=0.86, frm=30, note='re-bonk', vpose='touche', vafter='cri_choc_comique',
               cri='voix/combat_femmes/douleur_femme'),
        ], b0=bb)
        yield from D.join(t)
        yield 4
        # « Moi je trouve que ça se passe très bien ! » (le rire de la scène)
        show(L, s7, s11, s10)
        L.face = -1
        s7.x, s7.y = L.x - 22.0, 44.0; s11.x, s11.y = L.x + 20.0, 46.0; s10.x, s10.y = L.x - 40.0, 30.0
        for s in (s7, s11, s10): s.bob = True; s.by = s.y; s.play('tourne', fps=16, loop='loop')
        gp(L, 11.0, sx=0.62, push=1.05, dur=80, label='GP Luna « très bien »', poses=['rire_tete_renversee'])
        n_l = line('luna', 'Moi je trouve que ça se passe très bien !', pose='rire_tete_renversee', apres='cri_choc_comique', x=760, maxw=1400)
        yield 40
        # pendant la réplique : encore un bonk (on reste sur elle)
        bb = B_OF(TM(D.f + 6))
        t = fight([R_(s7, 0.0, L, p=1, r='hurt', hk=0.9, frm=24, note='bonk pendant la réplique', vpose='cri_choc_comique',
                      vafter='cri_choc_comique', stay=False,
                      cam=lambda: cut('re-bonk', 'PM', L.x - 8.0, 16.0, 12.0, hc=20, roll=2.0, auto_hc=True))], b0=bb)
        yield from til(F_ACC[4] - 34)
        # ------------------------------------------------ P4 : Ashura vient la dégager (coup lourd sur l'accent de 139,50 s)
        phrase('P4 : Ashura la dégage')
        show(A, L, s7, s10, s11)
        L.pose('en_garde'); L.face = -1
        s7.x, s7.y = L.x - 40.0, 30.0; s11.x, s11.y = L.x - 70.0, 34.0; s10.x, s10.y = L.x - 100.0, 26.0
        for s in (s7, s10, s11): s.bob = False; s.by = s.y
        A.x = L.x + 30.0; A.face = -1
        t = fight([
            H_(A, 'coup_tranchant', -2.5, s7, p=2, frm=60, e='in', cam=camf(A, s7, 9.5, label='P4 a', roll=-3), note='Ashura arrive'),
            H_(L, 'coup_de_pied_croissant', -2.0, s7, p=2, kill=True, note='Luna finit'),
            H_(A, 'coup_de_pied_haut', -1.5, s11, p=1, cam=camf(A, s11, 10.0, label='P4 b', roll=2)),
            R_(s10, -1.0, A, p=1, r='block'),
            H_(A, 'coup_de_pied_retourne', 0.0, s11, p=3, note='coup lourd sur l\'accent', cam=camf(A, s11, 9.0, label='P4 lourd', roll=-2),
               back=False, proj=lambda side: smash(s11, side, -290.0 if side > 0 else 290.0, follow=True)),
        ], b0=ACC[4])
        yield from D.join(t)
        yield from til(F_ACC[4] + 18)
        # ------------------------------------------------ respiration : elles redescendent par dizaines
        phrase('P5 : la vague')
        s12, s13, s14, s15 = SENT[12:16]
        show(A, L, s10, *SENT[12:18])
        A.x, A.face = 20.0, 1; L.x, L.face = -20.0, -1; A.pose('rictus_se_reprend'); L.pose('accroupie_de_face_reception')
        s10.visible = False
        for i, s in enumerate(SENT[12:18]):
            mx, my = dt.MARCHES_A[min(13, 6 + i)]
            spawn(s, mx + 17, my + 22, d=166.0, flash=True, bob=True)
        wide(-30.0, z=3.8, dy=34.0, label='la vague')
        cam.to(36, 'io', zmul=1.06, cy=cam.cy + 10)
        sfx(pick('tech/servos/mecanisme_robot'), 0.4)
        for i, s in enumerate(SENT[12:18]):
            D.fx('orb', 10, 'over', delay=3 + i * 3, x=s.x, y=s.y, r=8, scheme='red', alpha=0.8, d=s.d)
            sfx(pick('tech/bips/bip_'), 0.25, f=D.f + 3 + i * 3)
        yield 24
        A.pose('garde_prete'); L.pose('en_garde')
        show(A, L, s12, s13, s14, s15)
        z = 7.0
        cut('dos à dos (2)', 'PM contre-plongée', 0.0, cam.cyg(z) + 22, z, hc=10, roll=2.5, auto_hc=True)
        cam.to(30, 'io', zmul=1.05, roll=0.5)
        for s, (x, y) in zip((s12, s13, s14, s15), ((-70.0, 30.0), (64.0, 22.0), (86.0, 34.0), (-100.0, 26.0))):
            s.d = 0.0; s.x = x * 2.2; s.y = y + 30.0; swoop(s, x, y, 12)
        eyes_flare([s12, s13, s14, s15], 10)
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.35)
        for s in SENT[16:18]: s.visible = False
        yield from til(F(ACC[5] - 8.0) - 4)
        t = fight([
            R_(s12, -8.0, L, p=1, r='block', cam=camf(L, s12, 10.0, label='P5 a', roll=-2)),
            H_(L, 'coup_de_pied_croissant', -7.5, s12, p=2),
            H_(A, 'coup_tranchant', -7.0, s13, p=1, cam=camf(A, s13, 10.0, label='P5 b', roll=2)),
            H_(A, 'coup_de_pied_haut', -6.5, s13, p=2),
            R_(s14, -5.5, A, p=1, r='whiff', dodge=lambda: baisse(A), note='Ashura se baisse', cam=camf(A, s14, 9.5, label='P5 c', roll=-3)),
            H_(A, 'coup_de_pied_retourne', -5.0, s14, p=2),
            H_(L, 'balayage_et_pied_tournoyant', -4.0, s12, p=3, note='Luna conclut', kill=True, cam=camf(L, s12, 9.0, label='P5 d', roll=2),
               back=False, white=False),
        ], b0=ACC[5])
        yield from D.join(t)
        yield from final_escalier(s13, s14, s15)

    def final_escalier(s13, s14, s15):
        """le coup final de l'escalier (accent de 146,26 s) : élan à deux, double coup de pied, les sentinelles traversent la
        rampe et l'escalier ; la caméra suit ; mur de poussière"""
        phrase('coup final de l\'escalier')
        fh = F_ACC[5]
        show(A, L, s13, s14, s15)
        s13.x, s13.y = 60.0, 26.0; s14.x, s14.y = 84.0, 30.0; s15.x, s15.y = 40.0, 44.0
        for s in (s13, s14, s15): s.bob = False; s.visible = True; s.d = 0.0; s.play('tourne', fps=16, loop='loop')
        A.x, A.face = -6.0, 1; L.x, L.face = -30.0, 1
        A.pose('garde', k=0); L.pose('accroupie_prete_a_bondir')
        n_ch = fh - D.f
        z = 7.5
        cut('élan', 'PM contre-plongée', 30.0, cam.cyg(z) + 22, z, hc=10, roll=-3.0, auto_hc=True)
        cam.to(max(1, n_ch - 6), 'in', zmul=1.16, roll=-1.0)
        sfx(pick('puissance/charge/charge_longue'), 0.45, dur=n_ch / FPS, fo=0.1)
        D.fx('lines_d', n_ch, 'screen', ang=0, n=16, speed=160, len=420, alpha=0.18, color=(255, 230, 200), fadein=4, fadeout=2)
        eyes_flare([s13, s14, s15], 10)
        yield from til(fh - 7)
        # les deux partent ; même image d'impact
        f_go = D.f
        z = 9.0
        cut('double coup', 'PM', 50.0, cam.cyg(z) + 14, z, hc=26, auto_hc=True)
        for s in (s13, s15): s._mtok = None; s.raw(s.gk)
        s13.y = lead_h(A, 'coup_de_pied_retourne')[1] - 1.0
        rA, _ = place_rel(A, s13, 'coup_de_pied_retourne', 0.0, -1, adj='vic')
        s15.y = lead_h(L, 'coup_de_pied_croissant')[1] - 1.0
        rL, _ = place_rel(L, s15, 'coup_de_pied_croissant', 0.0, -1, adj='vic')
        A.play('coup_de_pied_retourne', fps=0, loop='once'); L.play('coup_de_pied_croissant', fps=0, loop='once')
        mA = S.move_def(A, 'coup_de_pied_retourne'); mL = S.move_def(L, 'coup_de_pied_croissant')
        xa0, xl0 = A.x, L.x
        A.trail_n = 3; A.trail_alpha = 0.4; A.trail_step = 1; L.trail_n = 3; L.trail_alpha = 0.4; L.trail_step = 1
        sfx(pick('combat/whoosh/dash_ultra_rapide'), 0.6, at=A)
        sfx(pick('voix/combat_hommes/cri_attaque_homme'), 0.5, at=A)
        sfx(pick('voix/combat_femmes/cri_guerriere'), 0.5, at=L)
        f_s = D.f; n = fh - D.f
        while D.f < fh:
            i = D.f - f_s
            u = (i + 1) / float(n + 1)
            A.t = float(min(mA['contact'] - 1, int(u * mA['contact']))); A._set(); A.face = 1
            L.t = float(min(mL['contact'] - 1, int(u * mL['contact']))); L._set(); L.face = 1
            A.x = xa0 + (s13.x + rA - xa0) * ease(u, 'in'); L.x = xl0 + (s15.x + rL - xl0) * ease(u, 'in')
            yield 1
        A.t = float(mA['contact']); A._set(); A.x = s13.x + rA
        L.t = float(mL['contact']); L._set(); L.x = s15.x + rL
        nA = S.contact_px(A, A.gk, A.faces, A.air, s13); nL = S.contact_px(L, L.gk, L.faces, L.air, s15)
        if nA == 0 or nL == 0: kit.avertir(D, f'[final] contact A {nA} px, L {nL} px')
        record(A, s13, 'coup_de_pied_retourne', 4, 'hurt', nA, 'coup final (double)', kind='coup')
        record(L, s15, 'coup_de_pied_croissant', 4, 'hurt', nL, 'coup final (double)', kind='coup')
        lr, lh = A.sh.lead_point(A.gk, A.faces, A.air)
        hx, hy = A.x + (lr - 1.0), A.y + lh
        hz = min(cam.z * cam.zmul * 1.6, 15.0)
        cut('final x2', 'GP x2', hx, hy + 4, hz, hc=20)
        white(2)
        hitfx(s13, hx, hy, 4, 'white', 0)
        lr2, lh2 = L.sh.lead_point(L.gk, L.faces, L.air)
        hitfx(s15, L.x + (lr2 - 1.0), L.y + lh2, 3, 'white', 0)
        cam.shake(180, 16)
        for nm, vol in snd_for(A, s13, 4, 'hurt'): sfx(nm, vol, at=s13, coup=4)
        sfx(pick('combat/coups/coup_tres_lourd_kungfu'), 0.9, at=s13, coup=4)
        sfx('puissance/grondements/tremblement_01', 0.5, start=3.0, dur=1.2, fi=0.02, fo=0.6, align=False, coup=4)
        tint(s13, SEQ[4]); tint(s15, SEQ[3])
        freeze(9)
        yield 10
        # la caméra suit : les trois traversent la rampe et s'écrasent dans l'escalier (mur de poussière)
        z = 4.6
        cut('ils traversent', 'PL', 150.0, cam.cyg(z) + 30, z, hc=40, auto_hc=True)
        cam.to(10, 'out', zmul=0.94)
        smash(s13, -1, 286.0, big=True); smash(s15, -1, 270.0, big=False)
        swoop(s14, 250.0, 40.0, 8, e='in')
        kill(s14, ang=0, power=3, delay=9)
        A.trail_n = L.trail_n = 0

        def suite():
            yield 4
            for k in range(3):
                dust(230.0 + 22 * k, 0, 'dust_l', vx=-0.6, layer='over', dur=40, scale=1.4)
            D.fx('debris', 40, 'over', x=270, y=40, n=24, speed=0.05 * U(), ang=150, spread=90, pal='rock', size=1.1, g=0.004 * U())
            sfx(pick('puissance/explosions/explosion_debris'), 0.7, coup=3)
            sfx(pick('combat/sol/eboulement'), 0.55, dur=1.6, fo=0.6)
            cam.shake(60, 12)
        now(suite(), 'fx')
        yield 12
        A.pose('garde_basse_apres_releve'); L.pose('en_garde')
        yield 14
        A.pose('rictus_se_reprend')
        yield from til(F_A2 - 38)
        # coda : « Monte, Sasaki. On tient. » (la musique est retombée)
        show(A, L)
        A.face = -1; L.face = 1
        A.x, L.x = 20.0, -20.0
        A.pose('regarde_en_haut'); L.pose('regarde_en_haut_fixe')
        gp(A, 12.0, sx=0.62, push=1.04, dur=40, label='GP Ashura « monte »', poses=['regarde_en_haut'])
        D.fx('motes', 40, 'over', kind='dust', n=24, wind=(0.3, -0.4), alpha=0.5)
        yield line('ashura', 'Monte, Sasaki. On tient.')

    # ================================================================== PUITS : Sasaki monte
    def puits_insert_1():
        phrase('puits : Sasaki monte (1)')
        set_view('puits', eff=2)
        show(SA)
        SA.x, SA.y, SA.d = -30.0, 610.0, 0.0; SA.face = 1
        SA.play('vol_stationnaire', fps=16, loop='loop', air=True)
        cut_puits('puits montée', 650.0, cx=-10.0, z=3.6, kind='action', val='PM')
        cam.to(44, 'io', cy=800.0, hc_base=800.0)
        path(SA, [(D.f, -30.0, 610.0), (D.f + 44, -20.0, 830.0)], e='io')
        D.fx('lines_d', 44, 'screen', ang=-90, n=20, speed=300, len=500, alpha=0.22, color=(255, 240, 220), fadein=2, fadeout=4)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.4, at=SA)
        sfx(pick('tech/propulseurs/compresseur_continu'), 0.25, dur=1.4, fo=0.4)
        yield 16
        # derrière lui, « Salons » s'efface (#memes, #annonces)
        efface(3)
        D.glitch(3, 0.6)
        sfx(pick('tech/glitch/interference_hf'), 0.45, dur=0.5, fo=0.2)
        S.notify('metallix', '#memes supprimé', dur=64, slot=0, scale=1.3)
        sfx(pick('tech/notifications/'), 0.4)
        yield 28
        show(SA)
        SA.play('vol_stationnaire', fps=14, loop='loop', air=True)
        gp(SA, 11.0, sx=0.40, push=1.04, dur=40, label='GP Sasaki monte')
        path(SA, [(D.f, SA.x, SA.y), (D.f + 40, SA.x, SA.y + 46.0)], e='lin')
        cam.to(40, 'lin', cy=cam.cy + 46.0, hc_base=cam.hc_base + 46.0)
        S.notify('metallix', '#annonces supprimé', dur=50, slot=1, scale=1.3)
        sfx(pick('tech/notifications/'), 0.4, f=D.f + 2)
        sfx(pick('voix/sasaki/sasaki_haa'), 0.5, at=SA)
        yield 30

    def puits_montee():
        """A' : la musique est retombée ; il monte ; derrière lui, les panneaux s'effacent un à un (6 plans de ~1,75 s)"""
        phrase('puits : il monte (2)')
        set_view('puits', eff=3)
        show(SA)
        f0 = D.f
        SA.x, SA.y, SA.d = -20.0, 820.0, 0.0; SA.face = 1
        SA.play('s_eleve_bras_le_long_du_corps', fps=6, loop='once', air=True)
        cut_puits('puits large', 860.0, cx=0.0, z=2.6, kind='large', val='PL')
        cam.to(52, 'io', cy=950.0, hc_base=950.0)
        path(SA, [(D.f, -20.0, 820.0), (D.f + 52, -10.0, 930.0)], e='io')
        D.fx('motes', 52, 'over', kind='dust', n=22, wind=(0.0, -1.0), alpha=0.5)
        sfx(pick('ambiance/interieur/bourdonnement_piece'), 0.3, dur=12.0, fi=0.5, fo=1.0)
        yield 22
        efface(4)                                             # « Autorisations » part derrière lui
        D.glitch(3, 0.5)
        sfx(pick('tech/glitch/interference_hf'), 0.4, dur=0.5, fo=0.2)
        S.notify('metallix', 'Autorisations supprimées', dur=52, slot=0, scale=1.3)
        sfx(pick('tech/notifications/'), 0.35)
        yield 30
        # gros plan : l'effort
        show(SA)
        SA.play('vol_fatigue', fps=10, loop='loop', air=True)
        gp(SA, 11.5, sx=0.38, push=1.05, dur=52, label='GP Sasaki effort')
        path(SA, [(D.f, SA.x, SA.y), (D.f + 52, SA.x, SA.y + 40.0)], e='lin')
        cam.to(52, 'lin', cy=cam.cy + 40.0, hc_base=cam.hc_base + 40.0)
        sfx(pick('voix/sasaki/sasaki_haa'), 0.45, at=SA, f=D.f + 10)
        yield 26
        D.fx('lines_d', 26, 'screen', ang=-90, n=14, speed=160, len=300, alpha=0.16, color=(255, 240, 220), fadein=3, fadeout=4)
        yield 26
        # « Membres — Bannis : Ink, Darky » : il passe devant, le panneau s'efface -> la corbeille
        show(SA)
        SA.x, SA.y = -60.0, 900.0
        SA.play('vol_stationnaire', fps=14, loop='loop', air=True)
        cut_puits('panneau membres', 930.0, cx=-150.0, z=4.2, kind='insert', val='insert panneau')
        cam.to(54, 'lin', cy=980.0, hc_base=980.0, cx=-140.0)
        path(SA, [(D.f, -60.0, 900.0), (D.f + 54, -52.0, 1000.0)], e='lin')
        yield 28
        efface(5)
        D.glitch(4, 0.8)
        sfx(pick('tech/glitch/interference_hf'), 0.45, dur=0.6, fo=0.2)
        S.notify('metallix', 'Bannis : Ink, Darky — corbeille', dur=60, slot=0, scale=1.3)
        sfx(pick('tech/notifications/'), 0.35)
        yield 26
        # il regarde en bas : le panneau des bannis n'est plus là
        show(SA)
        SA.x, SA.y = -40.0, 1000.0; SA.face = -1
        SA.play('vol_fatigue', fps=8, loop='loop', air=True)
        gp(SA, 12.5, sx=0.62, push=1.04, dur=50, label='GP Sasaki regarde en bas')
        path(SA, [(D.f, SA.x, SA.y), (D.f + 50, SA.x, SA.y + 16.0)], e='lin')
        cam.to(50, 'lin', cy=cam.cy + 16.0, hc_base=cam.hc_base + 16.0)
        sfx(pick('ambiance/coeur/battement_coeur_unique'), 0.45, f=D.f + 12)
        yield 50
        # plan large : le puits, très haut ; il est tout petit ; il repart
        show(SA)
        SA.x, SA.y = -30.0, 1016.0; SA.face = 1
        SA.play('vol_stationnaire', fps=16, loop='loop', air=True)
        cut_puits('le puits, très haut', 1150.0, cx=0.0, z=2.3, kind='large', val='PL', roll=-2.0)
        cam.to(54, 'io', cy=1200.0, hc_base=1200.0, roll=0.0)
        path(SA, [(D.f, -30.0, 1016.0), (D.f + 54, -10.0, 1110.0)], e='in')
        D.fx('motes', 54, 'over', kind='dust', n=18, wind=(0.0, -1.4), alpha=0.45)
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.35, at=SA, f=D.f + 30)
        yield 54
        # « Invitations » s'efface derrière lui
        show(SA)
        SA.x, SA.y = -10.0, 1100.0
        SA.play('vol_stationnaire', fps=16, loop='loop', air=True)
        cut_puits('invitations', 1120.0, cx=40.0, z=3.4, kind='action')
        cam.to(max(10, F_B - D.f), 'lin', cy=1200.0, hc_base=1200.0)
        path(SA, [(D.f, -10.0, 1100.0), (F_B, 0.0, 1230.0)], e='in')
        D.fx('lines_d', max(10, F_B - D.f), 'screen', ang=-90, n=18, speed=260, len=420, alpha=0.2, color=(255, 240, 220), fadein=3, fadeout=3)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.4, at=SA)
        yield 18
        efface(6)
        D.glitch(3, 0.6)
        sfx(pick('tech/glitch/interference_hf'), 0.4, dur=0.5, fo=0.2)
        S.notify('metallix', 'Invitations supprimées', dur=40, slot=1, scale=1.3)
        sfx(pick('tech/notifications/'), 0.35)
        yield from til(F_B)

    # ================================================================== B. LA CORBEILLE
    LOGS1 = [("Metallix a supprimé #règles", '#e8b830', 0), ("Metallix a banni Ink", '#f23f43', 10), ("Metallix a banni Darky", '#f23f43', 20),
             ("Metallix a supprimé #memes", '#e8b830', 30), ("Metallix a supprimé #annonces", '#e8b830', 40)]
    LOGS2 = [("Sasaki : Autorisations", '#3a9ee8', 0), ("Sasaki : Membres", '#3a9ee8', 6), ("Sasaki : Intégrations", '#7fe8ff', 12),
             ("Sasaki : inactif", '#f23f43', 24)]
    CIEL = []

    def ciel(n, alpha=1.0):
        e = D.fx('s18_ciel', n, 'under', f0=D.f, x=-60.0, y=210.0, d=2400.0, size=26.0, alpha=alpha, fps=FPS_COMPTE); return e

    def logs(n, lignes, x, y, d=380.0, hi=-1, size=7.0, alpha=1.0):
        return D.fx('s18_logs', n, 'under', lignes=lignes, x=x, y=y, d=d, hi=hi, size=size, alpha=alpha, vy=0.05, pas=26.0)

    def corb_pl(label='corbeille PL', z=3.8, cx=-20.0, dy=0.0, kind='large'):
        cut(label, 'PL', cx, cam.cyg(z) + dy, z, hc=34, kind=kind)
        dc.premier_plan(D, 200)

    def sec_corbeille():
        phrase('B : la corbeille')
        set_view('corbeille', lum='pale')
        show(I, DK)
        I.x, I.y, I.d = 196.0, 0.0, 0.0; I.face = 1; I.pose('de_dos')
        DK.x, DK.y, DK.d = 70.0, 0.0, 0.0; DK.face = 1; DK.pose('assis_par_terre')
        # 1. plan large : le radeau, le vide, le ciel (le compte à rebours), le bord qui s'effrite
        cut('corbeille large', 'PL', 40.0, cam.cyg(2.9) + 40, 2.9, hc=60, kind='large')
        cam.to(54, 'lin', zmul=1.05)
        ciel(54)
        dc.effrite(D, 54, intensite=1.0)
        dc.premier_plan(D, 54)
        sfx(pick('ambiance/vent/vent_parc'), 0.25, dur=33.0, fi=1.0, fo=1.5)
        sfx(pick('puissance/debris/retombee_debris'), 0.25, f=D.f + 20)
        yield 50
        # 2. Ink de dos, les logs qui flottent dans le vide
        show(I, DK)
        z = 9.0
        cut('Ink de dos, logs', 'PM', I.x + 40.0, cam.cyg(z) + 22, z, hc=24, kind='action')
        cam.to(50, 'lin', zmul=1.04, cx=I.x + 48.0)
        logs(150, LOGS1, I.x + 40.0, 84.0, d=260.0, size=7.5)
        sfx(pick('tech/notifications/'), 0.2, f=D.f + 2)
        yield 50
        # 3. Darky assis
        show(DK, I)
        gp(DK, 9.0, sx=0.40, push=1.03, dur=54, label='GP Darky assis', tete=0.16)
        dc.premier_plan(D, 50)
        yield 24
        sfx(pick('puissance/debris/retombee_debris'), 0.25)
        yield 26
        # 4. le bord : les pixels tombent ; le ciel (SUPPRESSION : 04:40)
        show(I, DK)
        cut('le bord', 'PM', dc.BORD_X + 30.0, 8.0, 6.0, hc=30, kind='insert')
        dc.effrite(D, 50, intensite=1.8)
        cam.to(50, 'lin', zmul=1.04)
        sfx(pick('puissance/debris/retombee_debris'), 0.35)
        sfx(pick('combat/sol/craquement_sec'), 0.35, f=D.f + 14)
        yield from til(SH(1618))
        show()
        cut('le ciel', 'insert', 0.0, 300.0, 3.0, hc=300, kind='insert')
        cam.to(48, 'lin', zmul=1.06)
        e = D.fx('s18_ciel', 60, 'under', f0=D.f, x=0.0, y=300.0, d=2400.0, px=118, sx=0.5, sy=0.40, glitch=0.5, fps=FPS_COMPTE)
        sfx(pick('tech/glitch/interference_hf'), 0.3, dur=0.8, fo=0.3)
        yield from til(SH(1672))
        # 5. « Quand ça arrive à zéro, la corbeille part avec. Et nous avec. »
        show(I, DK)
        I.pose('trois_quarts_dos')
        gp(I, 12.0, sx=0.42, push=1.04, dur=104, label='GP Ink de dos')
        logs(104, LOGS1, I.x + 44.0, 96.0, d=260.0, size=7.5)
        n1 = line('ink', 'Quand ça arrive à zéro, la corbeille part avec. Et nous avec.')
        yield 52
        cut('le bord tombe', 'insert', dc.BORD_X + 20.0, 6.0, 7.0, hc=28, kind='insert')
        dc.effrite(D, 60, intensite=2.0)
        cam.to(50, 'lin', zmul=1.05)
        sfx(pick('puissance/debris/retombee_debris'), 0.3)
        yield n1 - 52 + 2
        # 6. « Sasaki va s'en vouloir à mort. C'est moi qui lui ai appris à cliquer partout. »
        show(DK, I)
        gp(DK, 10.0, sx=0.40, push=1.04, dur=60, label='GP Darky', tete=0.16)
        n2 = line('darky', "Sasaki va s'en vouloir à mort.", pose='assis_par_terre')
        yield n2 + 2
        show(I, DK)
        z = 9.5
        cut('Ink écoute', 'PM', (I.x + DK.x) / 2 + 6.0, cam.cyg(z) - 2.0, z, hc=28, kind='groupe')
        cam.to(36, 'lin', zmul=1.03)
        I.pose('trois_quarts_dos')
        dc.premier_plan(D, 36)
        n2 = line('darky', "C'est moi qui lui ai appris à cliquer partout.")
        yield 34
        show(DK, I)
        gp(DK, 13.0, sx=0.40, push=1.04, dur=40, label='GP Darky (2)', tete=0.14)
        yield n2 - 34 + 2
        # 7. « Le dernier truc que j'ai dit à Evan, c'est qu'il était pas tout seul. Et je l'ai laissé tout seul. »
        show(I, DK)
        I.face = -1; I.pose('presque_de_face')
        gp(I, 12.0, sx=0.60, push=1.04, dur=60, label='GP Ink face')
        n3 = line('ink', "Le dernier truc que j'ai dit à Evan,")
        yield n3 + 1
        show(DK, I)
        DK.pose('assis_par_terre')
        gp(DK, 10.0, sx=0.40, push=1.03, dur=50, label='GP Darky écoute', tete=0.16)
        n3 = line('ink', "c'est qu'il était pas tout seul.")
        yield n3 + 1
        show(I, DK)
        I.pose('yeux_fermes'); I.face = -1
        gp(I, 15.0, sx=0.60, push=1.05, dur=60, label='GP Ink yeux fermés')
        n3 = line('ink', "Et je l'ai laissé tout seul.")
        yield n3 + 2
        # 8. Darky se lève : la machine (le montage, 4 pièces, sur les temps)
        phrase('B : la machine')
        yield from machine()
        # 9. « Une connexion. Un message. Un seul. »
        yield from til(F_C)

    def piece(sheet, gk, x0, y0, x1, y1, n, spin=0.0, k=None):
        p = dict(sheet=sheet, gk=gk, x=x0, y=y0, x1=x1, y1=y1, arc=14.0, spin=spin, fadein=2)
        if k: p['k'] = k
        return D.fx('s18_img', n, 'over', **p)

    def machine():
        show(DK, I, MA)
        DK.x = 70.0; DK.face = -1
        MA.x, MA.y, MA.d = -40.0, 0.0, 0.0; MA.face = 1; MA.visible = False
        # il se lève
        z = 9.0
        cut('Darky se lève', 'PM', 20.0, cam.cyg(z) + 4, z, hc=28, kind='action')
        DK.play('se_releve', fps=8, loop='once')
        sfx(pick('combat/pas/'), 0.3, at=DK, f=D.f + 6)
        yield 10
        DK.pose('main_au_menton'); DK.face = -1
        yield 14
        DK.pose('pointe_du_doigt')
        D.fx('puff', 10, 'over', x=DK.x - 10, y=40, kind='white_m', scale=0.3, alpha=0.5)
        sfx(pick('tech/bips/bip_'), 0.3)
        yield 10
        # le montage : la coque, les roues, le piston et la pince, le panneau « #memes »
        k = MA.sh.scale
        mw, mh = T.MACHINE['size']

        def slot(nm):
            u, v = T.MACHINE[nm]
            return MA.x + (u - mw / 2.0) * k, MA.y + (mh - v) * k
        etapes = [('r0_2', None, 'coque'), ('r0_3', ('darky', 'r14_5', 'roue1'), 'roues'),
                  ('r0_4', ('darky', 'r13_25', 'pince'), 'pince'), ('r0_1', ('s18_machine', None, 'panneau'), 'panneau')]
        for i, (gk_after, src, lab) in enumerate(etapes):
            show(DK, MA)
            MA.visible = i > 0
            if i > 0: MA.raw(etapes[i - 1][0])
            z = 11.0 if i % 2 == 0 else 12.5
            cut(f'montage {lab}', 'PM', MA.x + 6.0 + (i % 2) * 8, cam.cyg(z) + 10, z, hc=26, roll=(2.0 if i % 2 else -2.0), kind='action')
            cam.to(17, 'lin', zmul=1.04)
            if i == 0:                                    # la coque (cockpit vide : jamais Darky en double)
                piece('s18_machine', 'r0_2', MA.x - 170.0, 90.0, MA.x, MA.y + mh * k / 2.0, 12, spin=0.0)
            else:
                sh_, gk_, nm = src
                tx, ty = slot(nm)
                if gk_ is None:                           # le panneau « #memes » (même cadre que la machine)
                    piece('s18_machine', 'r0_5', MA.x - 150.0, 130.0, MA.x, MA.y + mh * k / 2.0, 12, spin=0.0)
                else:
                    piece(sh_, gk_, MA.x - 170.0 + 40 * i, 120.0, tx, ty, 12, spin=40.0)
                    if nm == 'roue1':
                        tx2, ty2 = slot('roue2'); piece(sh_, gk_, MA.x - 200.0, 70.0, tx2, ty2, 12, spin=50.0)
                    if nm == 'pince':
                        tx2, ty2 = slot('piston'); piece('darky', 'r13_2', MA.x - 190.0, 150.0, tx2, ty2, 12, spin=-30.0)
            sfx(pick('combat/whoosh/whoosh_moyen'), 0.35)
            yield 12
            MA.visible = True; MA.raw(gk_after)
            D.fx('sparks', 10, 'over', x=MA.x + 4, y=MA.y + 26, n=10, speed=0.02 * U(), scheme='gold', ang=90, spread=160, g=0.002 * U())
            sfx(pick(['tech/servos/cle_a_choc', 'tech/servos/cliquet', 'combat/metal/metal_clank', 'tech/servos/mecanisme_robot'][i]), 0.55, at=MA)
            cam.shake(10, 4)
            yield 5
        # « Si on sort d'ici, je sors avec style. »
        show(DK, MA)
        DK.x = MA.x + 46.0; DK.face = -1
        gp(DK, 9.0, sx=0.62, push=1.04, dur=40, label='GP Darky style')
        n = line('darky', "Si on sort d'ici, je sors avec style.", pose='salut_chapeau')
        yield 38
        z = 6.5
        cut('Darky et sa machine', 'PM contre-plongée', (DK.x + MA.x) / 2 + 6.0, cam.cyg(z) + 16, z, hc=8, roll=-2.0, auto_hc=True, kind='groupe')
        cam.to(n - 38, 'lin', zmul=1.04)
        yield n - 38
        # le vieux bot : une diode s'allume
        show()
        cut('vieux bot', 'insert', 0.0, 30.0, 11.0, hc=30, kind='insert')
        D.fx('s18_img', 46, 'under', sheet='darky', gk='r10_13', x=0.0, y=30.0, k=1.0, rot=0.0, vy=0.02)
        cam.to(44, 'lin', zmul=1.06)

        def diode():
            yield 14
            D.fx('orb', 32, 'over', x=-12.0, y=36.0, r=3.0, scheme='green', alpha=1.0)
            D.fx('ring', 10, 'over', x=-12.0, y=36.0, r0=1.0, r1=10.0, flat=1.0, color=(120, 255, 120), width=1.6, alpha=0.8)
            sfx(pick('tech/bips/bip_'), 0.5)
        now(diode(), 'fx')
        yield 40
        # « Une connexion. Un message. Un seul. »
        show(DK, MA)
        DK.face = -1
        gp(DK, 10.0, sx=0.62, push=1.04, dur=36, label='GP Darky un message')
        n = line('darky', 'Une connexion. Un message. Un seul.', pose='pointe_du_doigt')
        yield 36
        gp(DK, 14.0, sx=0.62, push=1.04, dur=n - 36, label='GP Darky « un seul »', tete=0.12)
        yield n - 36
        # il monte dans la machine
        show(I, MA)
        MA.raw('r0_0')
        corb_pl('Darky aux commandes', z=7.0, cx=78.0, dy=0.0, kind='groupe')
        sfx(pick('tech/servos/mecanisme_robot'), 0.45, at=MA)
        I.face = -1; I.pose('presque_de_face')

    # ================================================================== C. LE PUITS : LES INTÉGRATIONS, METALLIX
    def sec_puits():
        phrase('C : les intégrations')
        set_view('puits', eff=6)
        show(SA)
        SA.x, SA.y, SA.d = 70.0, 1640.0, 0.0; SA.face = -1
        SA.play('vol_fatigue', fps=10, loop='loop', air=True)
        cut_puits('puits haut', 1700.0, cx=20.0, z=2.9, kind='large', val='PL')
        cam.to(54, 'io', cy=1790.0, hc_base=1790.0)
        path(SA, [(D.f, 70.0, 1640.0), (D.f + 54, 60.0, 1800.0)], e='io')
        sfx(pick('voix/sasaki/sasaki_haa'), 0.45, at=SA, f=D.f + 20)
        yield 24
        efface(7)                                               # « Modération » part derrière lui
        D.glitch(3, 0.5)
        sfx(pick('tech/glitch/interference_hf'), 0.4, dur=0.5, fo=0.2)
        yield 30
        # le panneau : « Intégrations — Nitro gratuit (Metallix) — Autorisé par : Sasaki — [Retirer l'autorisation] »
        show(SA)
        SA.x, SA.y = 150.0, 1820.0
        cut_puits('le panneau', B_['y'] + 40.0, cx=B_['x'], z=4.4, kind='insert', val='insert panneau')
        cam.to(56, 'lin', zmul=1.05)
        sfx(pick('ambiance/coeur/battement_coeur_unique'), 0.6)
        yield 56
        # il hésite (toute sa vie : les mauvais boutons)
        show(SA)
        SA.x, SA.y = 150.0, 1820.0; SA.face = -1
        SA.play('vol_stationnaire', fps=14, loop='loop', air=True)
        gp(SA, 12.0, sx=0.64, push=1.05, dur=52, label='GP Sasaki hésite')
        sfx(pick('ambiance/coeur/battement_coeur_unique'), 0.6, f=D.f + 18)
        yield 52
        # il tend la main… une lueur rouge descend du haut du puits
        show(SA)
        SA.play('plane_bas', fps=10, loop='loop', air=True); SA.face = -1
        cut_puits('il approche', 1830.0, cx=80.0, z=5.0, kind='action')
        path(SA, [(D.f, 150.0, 1820.0), (D.f + 40, 118.0, 1812.0)], e='io')
        D.fx('shade', 40, 'screen', y0=0.0, y1=0.6, amt=0.0, color=(40, 40, 200), x0=0.0, x1=1.0, soft=0.2)
        D.fx('rays', 40, 'over', x=MX, y=MY - 30.0, n=8, len=500, color=(60, 60, 255), alpha=0.18)
        sfx(pick('tech/scan/scanner_rapide'), 0.45, f=D.f + 16, dur=1.2, fo=0.3)
        yield 40
        # METALLIX en haut du puits (il vient du toit)
        phrase('C : Metallix')
        show(M)
        M.x, M.y, M.d = MX, MY, 0.0; M.face = -1; M.pose('descend_bras_ecartes', air=True)
        MEN[0] = True; D.bg['grade'] = dict(GRADE_MENACE)
        cut_puits('Metallix en haut', ctr(M)[1] - 10.0, cx=MX, z=7.0, kind='action', val='contre-plongée')
        cam.to(46, 'lin', zmul=1.06)
        S.thrusters(M, 400, power=0.8)
        S.eyes(M, amt=1.0, dur=46)
        D.fx('orb', 46, 'under', x=MX, y=MY + 100.0, r=90, scheme='white', alpha=0.35)
        sfx(pick('tech/propulseurs/grondement_grave_continu'), 0.35, dur=6.0, fi=0.3, fo=1.0)
        sfx(pick('voix/metallix/metallix_grave'), 0.4, f=D.f + 6)
        yield 20
        show(SA)
        cut_puits('scan Sasaki', 1830.0, cx=100.0, z=5.2, kind='insert', val='insert scanner')
        S.scan(40, target=SA, lock_at=8, card=dict(who='sasaki', threat='MENACE : CRITIQUE', t0=12, cps=2.6, x=W * 0.035, y=H * 0.255),
               glitch_at=(5, 17, 29), tint=0.5, max_s=1.5)
        sfx(pick('tech/scan/scanner_rapide'), 0.45, dur=1.3, fo=0.3)
        yield 40
        # « J'ai dit qu'ils restaient. Pas qu'il montait. »
        show(M)
        M.pose('face_vol_tete_basse', air=True); M.face = -1
        gp(M, 12.0, sx=0.62, push=1.05, dur=44, label='GP Metallix')
        S.eyes(M, amt=1.0, dur=42)
        n = line('metallix', "J'ai dit qu'ils restaient. Pas qu'il montait.")
        yield 42
        show(SA)
        SA.x, SA.y = 118.0, 1812.0; SA.face = -1
        SA.play('vol_stationnaire', fps=14, loop='loop', air=True)
        gp(SA, 12.5, sx=0.36, push=1.04, dur=n - 42, label='GP Sasaki entend')
        sfx(pick('ambiance/coeur/battement_coeur_unique'), 0.55, f=D.f + 6)
        yield n - 42
        # ------------------------------------------------ les tirs
        yield from tirs()

    def beam(x, y, ang, n, ln=700.0, w=5.0, delay=0, grow=2):
        return D.fx('beam', n, 'over', delay=delay, x=x, y=y, ang=ang, ln=ln, w=w, scheme='red', grow=grow, fade=3)

    def hands(a):
        """les deux mains de Metallix (descend_bras_ecartes) : points les plus bas à gauche et à droite"""
        fr = a.sh.frame(a.gk, a.faces, a.air); m = fr.rgba[..., 3] > 0; k = a.sh.scale
        ys, xs = np.where(m)
        out = []
        for sel in (xs < fr.w * 0.35, xs > fr.w * 0.65):
            yy, xx = ys[sel], xs[sel]
            j = np.argmax(yy)
            out.append((a.x + a.face * (xx[j] + 0.5 - fr.ax) * k, a.y + (fr.ay - yy[j] - 0.5) * k))
        return out

    def tir_panneau(x, y, big=False):
        """le tir arrache un morceau de panneau : étincelles, éclats de pixels, fumée"""
        D.fx('orb', 6, 'over', x=x, y=y, r=10 if big else 7, scheme='red', alpha=0.9)
        D.fx('sparks', 14, 'over', x=x, y=y, n=14, speed=0.03 * U(), scheme='red', ang=90, spread=170, g=0.002 * U())
        D.fx('debris', 26, 'over', x=x, y=y, n=10, speed=0.035 * U(), ang=90, spread=150, pal='metal', size=0.6, g=0.003 * U())
        D.fx('puff', 24, 'over', delay=2, x=x, y=y, kind='smoke_m', scale=0.5, vy=0.4, alpha=0.6)
        sfx(pick('puissance/electricite/arc_electrique'), 0.4)
        sfx(pick('puissance/explosions/explosion_petite'), 0.35, coup=2)
        TL['tirs'].append(dict(image=D.f, cible='panneau', x=round(x, 1), y=round(y, 1)))

    def tirs():
        phrase('C : les tirs')
        Mx, My = MX, MY
        # tir 1 : de face (il ouvre les mains vers le bas)
        show(M)
        M.x, M.y = Mx, My; M.pose('descend_bras_ecartes', air=True); M.face = -1
        cut_puits('tir 1', ctr(M)[1] - 16.0, cx=Mx, z=10.0, kind='action', roll=0.0)
        (hx1, hy1), (hx2, hy2) = hands(M)
        D.fx('flare', 6, 'over', x=hx1, y=hy1, size=40, scheme='red'); D.fx('flare', 6, 'over', x=hx2, y=hy2, size=40, scheme='red')
        beam(hx1, hy1, -96.0, 10); beam(hx2, hy2, -84.0, 10)
        sfx(pick('tech/lasers/blaster_ressort'), 0.6, at=M); sfx(pick('tech/lasers/decharge_electrique_hp'), 0.45, at=M)
        cam.shake(14, 5)
        yield 10
        # il esquive (un bond de côté), le tir arrache le panneau
        show(SA)
        SA.x, SA.y = 118.0, 1812.0; SA.face = -1
        SA.play('vol_effort_traits_de_vitesse', fps=10, loop='once', air=True)
        cut_puits('esquive 1', 1840.0, cx=90.0, z=5.0, kind='action')
        beam(118.0 + 4.0, 2300.0, -90.0, 8, ln=480.0)
        path(SA, [(D.f, 118.0, 1812.0), (D.f + 6, 170.0, 1830.0)], e='out')
        SA.trail_n = 3; SA.trail_alpha = 0.4; SA.trail_step = 1
        TL['esquives'].append(dict(image=D.f, attaquant='metallix', cible='sasaki', coup='tir'))
        sfx(pick('combat/whoosh/dash_rapide'), 0.45, at=SA)
        yield 4
        tir_panneau(120.0, 1840.0, big=True)
        sfx(pick('voix/sasaki/sasaki_hah_surprise'), 0.5, at=SA)
        cam.shake(30, 7)
        yield 10
        SA.trail_n = 0
        # tir 2 et 3 : il zigzague entre les tirs (vue de côté)
        show(SA, M)
        cut_puits('zigzag', 1872.0, cx=150.0, z=4.6, kind='action', val='PM', roll=-2.0)
        M.y = My; SA.x, SA.y = 170.0, 1830.0
        (hx1, hy1), (hx2, hy2) = hands(M)
        beam(hx1, hy1, -96.0, 8, ln=440.0); beam(hx2, hy2, -91.0, 8, ln=440.0, delay=8)
        path(SA, [(D.f, 170.0, 1830.0), (D.f + 7, 120.0, 1850.0), (D.f + 15, 175.0, 1846.0)], e='io')
        sfx(pick('tech/lasers/blaster_ressort'), 0.5, at=M); sfx(pick('tech/lasers/blaster_ressort'), 0.5, at=M, f=D.f + 8)
        yield 8
        tir_panneau(150.0, 1880.0)
        yield 8
        tir_panneau(170.0, 1870.0)
        yield 8
        # GP : la peur, il fonce quand même vers le bouton
        show(SA)
        SA.play('vol_effort_traits_de_vitesse', fps=10, loop='once', air=True); SA.face = -1
        gp(SA, 12.0, sx=0.64, push=1.05, dur=24, label='GP Sasaki peur')
        sfx(pick('ambiance/coeur/battement_coeur_unique'), 0.6)
        yield 24
        # tir 4 : vu de face, d'en dessous de lui (il ouvre les mains) ; le tir passe à côté de la caméra
        show(M)
        M.x, M.y = Mx, My; M.pose('face_vol_bras_ecartes_bas', air=True); M.face = -1
        cut_puits('tir 4', ctr(M)[1] - 14.0, cx=Mx + 8.0, z=11.0, kind='action', val='contre-plongée', roll=3.0)
        S.eyes(M, amt=1.0, dur=16)
        (hx1, hy1), (hx2, hy2) = hands(M)
        D.fx('flare', 6, 'over', x=hx2, y=hy2, size=46, scheme='red')
        beam(hx2, hy2, -70.0, 10, ln=500.0, w=6.0, delay=4)
        sfx(pick('tech/lasers/blaster_ressort'), 0.6, at=M, f=D.f + 4)
        cam.to(18, 'out', zmul=1.06)
        yield 18
        # il plonge sous le tir (le panneau saute derrière lui)
        show(SA)
        SA.x, SA.y = 175.0, 1846.0; SA.face = -1
        SA.play('vol_stationnaire', fps=16, loop='loop', air=True)
        cut_puits('il plonge', 1850.0, cx=130.0, z=4.6, kind='action', roll=-2.0)
        path(SA, [(D.f, 175.0, 1846.0), (D.f + 8, 140.0, 1826.0), (D.f + 20, 150.0, 1834.0)], e='io')
        SA.trail_n = 3; SA.trail_alpha = 0.4; SA.trail_step = 1
        beam(178.0, 2300.0, -88.0, 8, ln=470.0, delay=2)
        TL['esquives'].append(dict(image=D.f, attaquant='metallix', cible='sasaki', coup='tir'))
        sfx(pick('combat/whoosh/dash_rapide'), 0.45, at=SA)
        yield 5
        tir_panneau(185.0, 1850.0, big=True)
        cam.shake(30, 7)
        sfx(pick('voix/sasaki/sasaki_hah_surprise'), 0.5, at=SA, f=D.f + 2)
        yield 15
        SA.trail_n = 0
        # le panneau « Intégrations » prend un tir à côté du bouton (étincelles), il se protège
        show(SA)
        cut_puits('le panneau touché', B_['y'] + 10.0, cx=B_['x'] + 40.0, z=5.2, kind='insert', val='insert panneau')
        beam(Mx + 40.0, 2300.0, math.degrees(math.atan2(B_['y'] + 30.0 - 2300.0, B_['x'] + 120.0 - Mx - 40.0)), 8, ln=520.0)
        sfx(pick('tech/lasers/blaster_ressort'), 0.55)
        yield 4
        tir_panneau(B_['x'] + 120.0, B_['y'] + 30.0, big=True)
        cam.shake(40, 8)
        yield 18
        # il fonce quand même vers le bouton (bouche ouverte, l'effort)
        show(SA)
        SA.x, SA.y = 150.0, 1834.0; SA.face = -1
        SA.play('vol_effort_traits_de_vitesse', fps=10, loop='once', air=True)
        gp(SA, 13.0, sx=0.62, push=1.06, dur=22, label='GP Sasaki fonce')
        path(SA, [(D.f, 150.0, 1834.0), (D.f + 22, 160.0, 1830.0)], e='lin')
        D.fx('lines_d', 22, 'screen', ang=180, n=16, speed=220, len=380, alpha=0.18, color=(255, 240, 220), fadein=2, fadeout=3)
        sfx(pick('voix/sasaki/sasaki_haa'), 0.55, at=SA)
        yield 22
        # ------------------------------------------------ insert : l'escalier, la 2e vague (lueurs rouges d'en haut)
        yield from escalier_insert()
        # ------------------------------------------------ la charge : il vise ; Sasaki tend la main vers le bouton
        yield from charge_et_tir()

    def escalier_insert():
        phrase('insert escalier : la 2e vague')
        set_view('escalier')
        ss = SENT[0:4]
        show(A, L, *ss)
        A.x, A.face, A.y = 18.0, 1, 0.0; L.x, L.face, L.y = -18.0, -1, 0.0
        A.pose('garde_prete'); L.pose('en_garde')
        for s, (x, y) in zip(ss, ((70.0, 26.0), (-66.0, 30.0), (96.0, 34.0), (-92.0, 26.0))):
            spawn(s, x + (40 if x > 0 else -40), y + 30, flash=True, bob=False); swoop(s, x, y, 10)
        wide(0.0, z=4.4, dy=16.0, label='escalier 2e vague')
        D.fx('flash', 3, 'screen', delay=6, color=(40, 40, 230), alpha=0.25)
        sfx(pick('tech/lasers/blaster_ressort'), 0.25, f=D.f + 6)
        yield 12
        bb = B_OF(TM(D.f + 8))
        t = fight([
            H_(A, 'coup_tranchant', 0.0, ss[0], p=2, cam=camf(A, ss[0], 10.0, label='2e vague a', roll=2)),
            H_(L, 'coup_de_pied_croissant', 0.5, ss[1], p=2, cam=camf(L, ss[1], 10.0, label='2e vague b', roll=-2)),
            R_(ss[2], 1.0, A, p=1, r='block'),
            H_(A, 'coup_de_pied_haut', 1.5, ss[2], p=2, kill=True),
            H_(L, 'balayage_et_pied_tournoyant', 2.5, ss[1], p=3, kill=True, cam=camf(L, ss[1], 9.5, label='2e vague c', roll=2),
               back=False, white=False, note='Luna conclut'),
        ], b0=bb)
        yield from D.join(t)
        yield 6
        # dos à dos, essoufflés, ils lèvent les yeux (les tirs résonnent en haut)
        show(A, L)
        A.pose('regarde_en_haut'); L.pose('regarde_en_haut_fixe'); A.face = -1; L.face = 1
        z = 7.0
        cut('ils lèvent les yeux', 'PM', 0.0, cam.cyg(z) + 22, z, hc=12, kind='action')
        D.fx('flash', 3, 'screen', delay=4, color=(40, 40, 230), alpha=0.3)
        sfx(pick('puissance/explosions/explosion_petite'), 0.3, f=D.f + 4)
        yield 22
        set_view('puits')

    def charge_et_tir():
        """la charge, sur le crescendo du morceau : montage de plus en plus serré (Metallix / Sasaki / le bouton), puis le tir"""
        phrase('C : le grand tir (sommet du morceau)')
        Mx, My = MX, MY
        f_hit = F_HIT
        f0 = D.f
        n_tot = f_hit - 10 - f0
        # Sasaki avance vers le bouton pendant toute la charge (un seul trajet : raccord entre les plans)
        SA.x, SA.y = 172.0, 1834.0; SA.face = -1
        SA.play('plane_bas', fps=10, loop='loop', air=True)
        path(SA, [(f0, 172.0, 1834.0), (f_hit - 10, 140.0, 1828.0)], e='io')
        M.x, M.y = Mx, My; M.pose('vu_de_dessous_bras_serres', air=True); M.face = -1
        OX, OY = ctr(M)
        # la boule rouge grossit entre ses mains
        def orbe():
            for i in range(n_tot + 12):
                u = min(1.0, i / float(n_tot))
                if i % 2 == 0:
                    D.fx('orb', 3, 'over', x=OX, y=OY, r=3.0 + 9.0 * u, scheme='red', alpha=0.75 + 0.25 * u)
                if i % 6 == 0:
                    D.fx('ring', 6, 'over', x=OX, y=OY, r0=24.0 - 10 * u, r1=4.0, flat=1.0, color=(60, 60, 255), width=1.6, alpha=0.6)
                yield 1
        now(orbe(), 'fx')
        S.core_pulse(M, n=6, period=max(8, n_tot // 6), peak=1.0, base=0.4)
        sfx(pick('puissance/charge/charge_longue'), 0.6, at=M, dur=(f_hit - D.f) / FPS, fo=0.05)
        durs = []
        left = n_tot
        for d_ in (24, 20, 18, 16, 14, 12, 12, 10, 10, 9, 8, 8):
            if left - d_ < 8: break
            durs.append(d_); left -= d_
        durs.append(left)
        kinds = ['M', 'SA', 'B', 'M2', 'SA2', 'M', 'B', 'SA', 'M2', 'B', 'SA2', 'M', 'SA']
        for i, d_ in enumerate(durs):
            k = kinds[i % len(kinds)]
            if k in ('M', 'M2'):
                show(M)
                if k == 'M':
                    cut_puits(f'il charge {i}', OY, cx=OX, z=14.0 + 0.5 * i, kind='action', val='contre-plongée', roll=(-2.0 if i % 2 else 2.0))
                    cam.to(d_, 'in', zmul=1.08)
                else:
                    gp(M, 15.0 + 0.5 * i, sx=0.5, push=1.06, dur=d_, label=f'GP Metallix charge {i}')
                    S.eyes(M, amt=1.0, dur=d_)
                cam.shake(4 + i, d_)
            elif k in ('SA', 'SA2'):
                show(SA)
                if k == 'SA':
                    gp(SA, 11.0 + 0.4 * i, sx=0.64, push=1.06, dur=d_, label=f'GP Sasaki la main {i}')
                else:
                    gp(SA, 12.5, sx=0.60, push=1.05, dur=d_, label=f'TGP Sasaki {i}', tete=-0.07)
                sfx(pick('ambiance/coeur/battement_coeur_unique'), 0.55 + 0.02 * i)
            elif k == 'B':
                show(SA)
                cut_puits(f'si près {i}', B_['y'] + 6.0, cx=B_['x'] + 96.0, z=6.0 + 0.3 * i, kind='insert', val='insert bouton')
                cam.to(d_, 'lin', zmul=1.05)
            else:
                show(SA, M)
                cut_puits('les deux', (My + 1830.0) / 2.0, cx=(Mx + 150.0) / 2.0, z=2.0, kind='large', val='PL', roll=2.0)
                cam.to(d_, 'lin', zmul=1.04)
            yield d_
        # anticipation : la caméra pousse sur Sasaki ; le tir part
        show(SA, M)
        cut_puits('le tir part', 1862.0, cx=150.0, z=6.5, kind='action')
        cam.to(10, 'in', zmul=1.14)
        tx, ty = 140.0, 1828.0 + 14.0
        beam(OX, OY, math.degrees(math.atan2(ty - OY, tx - OX)), 22, ln=math.hypot(ty - OY, tx - OX) - 2.0, w=7.0, grow=9)
        sfx(pick('tech/lasers/decharge_electrique_hp'), 0.7, at=M)
        yield from til(f_hit)
        # ------------------------------------------------ D. IMPACT (le seul ralenti : 0,4 s)
        phrase('D : touché, il tombe, il se rattrape')
        show(SA)
        SA.play('projete_et_culbute', fps=0, loop='once', air=True); SA.t = 0.0; SA._set(); SA.face = -1
        hx, hy = SA.x + 2.0, SA.y + 14.0
        cut_puits('touché x2', SA.y + 8.0, cx=SA.x, z=12.0, kind='action', val='GP x2')
        white(1)
        D.fx('hit', 9, 'over', x=hx, y=hy, r=26.0, scheme='red', ang=-100, n=12, streaks=14)
        D.fx('orb', 8, 'under', x=hx, y=hy, r=22.0, scheme='fire', alpha=0.5)
        D.fx('ring', 12, 'under', x=hx, y=hy, r0=2.0, r1=40.0, flat=1.0, width=2.4, alpha=0.8)
        D.fx('sparks', 16, 'over', x=hx, y=hy, n=18, speed=0.02 * U(), scheme='red', ang=-100, spread=60, g=0.001 * U())
        for k_ in range(7):
            a_ = math.radians(-100 + (k_ - 3) * 9)
            D.fx('streak', 5, 'over', delay=1, x=hx + math.cos(a_) * 6, y=hy + math.sin(a_) * 6, x2=hx + math.cos(a_) * 38,
                 y2=hy + math.sin(a_) * 38, w=2.2, scheme='gold', alpha=0.9)
        D.fx('lines_r', 8, 'screen', delay=2, x=hx, y=hy, n=60, inner=0.3, alpha=0.6, fadeout=4)
        tint(SA, SEQ[3])
        cam.shake(60, 12)
        record(M, SA, 'tir', 3, 'hurt', -1, 'le grand tir touche Sasaki (sommet du morceau)', kind='tir')
        sfx(pick('combat/coups/coup_poing_tres_lourd'), 0.8, at=SA, coup=3)
        sfx(pick('puissance/explosions/explosion_petite'), 0.6, at=SA, coup=3)
        sfx(pick('voix/sasaki/sasaki_cartoon_aie'), 0.7, at=SA)
        freeze(7)
        yield 8
        # le ralenti (0,4 s : 12 images pour 6 de mouvement) : il part en arrière, culbute
        TL['ralenti'].append(dict(image=D.f, duree_images=12, note='Sasaki touché : il part en arrière (demi-vitesse)'))
        cut_puits('il tombe (ralenti)', SA.y, cx=SA.x - 24.0, z=8.0, kind='action')
        cam.to(12, 'lin', cx=SA.x - 60.0, cy=SA.y + 8.0, hc_base=SA.y + 8.0)
        x0, y0 = SA.x, SA.y
        for i in range(12):
            u = (i + 1) / 24.0
            SA.t = 0.0 if i < 6 else 1.0; SA._set()                # r35_22 puis r35_23 (jamais les images tête en bas)
            SA.x = x0 - 70.0 * u; SA.y = y0 + 20.0 * math.sin(u * math.pi)
            yield 1
        # la chute (vitesse normale), devant le panneau ; il se rattrape d'une main au bord du bouton
        SA.play('tombe_en_paniquant', fps=11, loop='once', air=True); SA.face = -1
        cut_puits('la chute', 1822.0, cx=(SA.x + X_MAIN) / 2.0, z=5.6, kind='action')
        xs0, ys0 = SA.x, SA.y
        n = 14
        sfx(pick('voix/sasaki/sasaki_ah'), 0.6, at=SA)
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.4, at=SA)
        for i in range(1, n + 1):
            u = i / n
            SA.x = xs0 + (X_MAIN + 8.0 - xs0) * u; SA.y = ys0 + (Y_MAIN - 30.0 - ys0) * u * u + 10 * math.sin(u * math.pi)
            yield 1
        # la main se referme sur le bord (il pend sous le bord du bouton, la tête au niveau du bouton)
        cam.free()
        SA.play('suspendu_d_une_main', fps=0, loop='once', air=True); SA.t = 0.0; SA._set(); SA.face = 1
        pin_top(SA, X_MAIN, Y_MAIN)
        cut_puits('il se rattrape', Y_MAIN - 14.0, cx=X_MAIN + 40.0, z=7.0, kind='action')
        cam.shake(20, 6)
        dust(X_MAIN, Y_MAIN, 'dust_s', dur=10, layer='over')
        sfx(pick('combat/chutes/chute_legere'), 0.6, at=SA)
        sfx(pick('combat/metal/metal_leger'), 0.5, at=SA)
        TL['accroche'] = dict(image=D.f, main=(round(X_MAIN, 1), round(Y_MAIN, 1)), sasaki=(round(SA.x, 1), round(SA.y, 1)))
        yield 6
        SA.t = 1.0; SA._set(); pin_top(SA, X_MAIN, Y_MAIN)
        yield 6
        SA.t = 2.0; SA._set(); pin_top(SA, X_MAIN, Y_MAIN)
        yield 6
        SA.t = 1.0; SA._set(); pin_top(SA, X_MAIN, Y_MAIN)
        # GP : il tremble (le cœur)
        gp(SA, 13.0, sx=0.42, push=1.05, dur=58, label='GP Sasaki suspendu', tete=0.14)
        SA.jit = 1.4
        sfx(pick('ambiance/coeur/battement_coeur_lent'), 0.6, dur=3.0, fo=0.5)
        yield 30
        # insert : le doigt au-dessus du bouton (il tremble)
        show()
        D.kit['plan'] = 'insert'; D.kit['cadre'] = None
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan='insert', label='le doigt (1)', valeur='TGP', z=0, vue='ui'))
        D.ui('s18_bouton', 28, tremble=9.0, sueur=0.7, entree=8)
        yield from til(F_E)
        SA.jit = 0.0

    # ================================================================== E. LA CORBEILLE (2) ; F. LE PUITS (fin)
    def sec_corbeille2():
        phrase('E : la corbeille, Ink lit les logs')
        set_view('corbeille', lum='pale')
        show(I, MA)
        I.x, I.face, I.d = 190.0, 1, 0.0; I.pose('accroupi_regarde_en_bas')
        MA.x, MA.face = -40.0, 1; MA.raw('r0_0')
        gp(I, 11.0, sx=0.40, push=1.04, dur=82, label='GP Ink logs', tete=0.18)
        logs(82, LOGS2, I.x + 30.0, 88.0, d=220.0, hi=3, size=7.5)
        dc.effrite(D, 82, intensite=0.5)
        sfx(pick('tech/notifications/'), 0.25)
        n = line('ink', 'Sasaki est aux intégrations. Il bouge plus.')
        yield 48
        # Darky tape (dans sa machine) ; la diode du vieux bot
        show(MA, I)
        cut('Darky tape', 'PM', MA.x + 4.0, cam.cyg(11.0) - 8.0, 11.0, hc=24, kind='action')
        cam.to(40, 'lin', zmul=1.05)
        sfx(pick('tech/clavier/clavier_rapide'), 0.6, at=MA, dur=4.0, fo=0.3)
        yield 40
        # le vieux bot dans la machine : la diode verte clignote (la connexion)
        show(MA)
        k = MA.sh.scale; mw, mh = T.MACHINE['size']; u, v = T.MACHINE['cockpit']
        cxm, cym = MA.x + (u - mw / 2.0) * k, MA.y + (mh - v) * k
        cut('la connexion', 'insert', cxm, cym, 16.0, hc=cym, kind='insert')
        cam.to(max(1, F_F - D.f), 'lin', zmul=1.05)
        emitter(max(1, F_F - D.f), 8, lambda i: D.fx('orb', 4, 'over', x=cxm + 6.0, y=cym + 2.0, r=1.6, scheme='green', alpha=1.0))
        sfx(pick('tech/bips/bip_'), 0.4, f=D.f + 6)
        sfx(pick('tech/bips/bip_'), 0.35, f=D.f + 22)
        yield from til(F_F)

    def sec_fin():
        phrase('F : « Darky est en train d\'écrire… »')
        set_view('puits', eff=7)
        show(SA)
        SA.play('suspendu_d_une_main', fps=0, loop='once', air=True); SA.t = 1.0; SA._set(); SA.face = 1
        pin_top(SA, X_MAIN, Y_MAIN)
        gp(SA, 12.0, sx=0.70, push=1.04, dur=80, label='GP Sasaki : Darky écrit', tete=0.14)
        SA.jit = 1.0
        ecr = D.ui('s18_ecrit', N - D.f, y=H * 0.56, msg=80)
        sfx(pick('tech/clavier/clavier_rapide'), 0.35, dur=2.6, fo=0.4)
        yield 52
        cut_puits('GP Sasaki regarde', cam.cy - 2.0, cx=cam.cx + 4.0, z=cam.z * 1.15, kind='gros', val='GP')
        D.kit['cadre'] = SA; D.kit['sx_parle'] = 0.70
        cam.to(28, 'lin', zmul=1.03)
        yield 28
        # le message : « sasaki. règle ce problème. »
        sfx(pick('tech/notifications/'), 0.45)
        yield 30
        SA.jit = 0.5
        gp(SA, 16.0, sx=0.77, push=1.03, dur=40, label='GP Sasaki lit', tete=0.12)
        yield from til(SH(3544))
        # « …Y a marqué appuyer ici. » (dans un souffle)
        ecr['dur'] = max(0, D.f - ecr['t0'])
        gp(SA, 17.0, sx=0.66, push=1.04, dur=56, label='GP « appuyer ici »', tete=0.12)
        SA.jit = 0.3
        yield line('sasaki', '…Y a marqué appuyer ici.', vol=0.6)
        # silence total : le doigt descend (l'appui est la 1re image de la scène 19)
        show()
        D.kit['plan'] = 'insert'; D.kit['cadre'] = None
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan='insert', label='le doigt (2)', valeur='TGP', z=0, vue='ui'))
        n = N - D.f
        n1 = n // 2
        D.ui('s18_bouton', n1, tremble=7.0, sueur=0.4, entree=1)
        TL['silence_total'] = dict(image=D.f, temps_s=round(D.f / FPS, 2))
        yield n1
        # plus serré : le doigt descend (sans toucher)
        n2 = N - D.f
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan='insert', label='le doigt (3)', valeur='TGP', z=0, vue='ui'))
        D.ui('s18_bouton', n2, m=1.22, tremble=6.0, sueur=0.3, entree=1, descente=(4, n2 - 1), haut=0.08)
        yield n2

    def main():
        yield from sec_escalier()
        yield from puits_montee()
        yield from sec_corbeille()
        yield from sec_puits()
        yield from sec_corbeille2()
        yield from sec_fin()

    # ------------------------------------------------------------------ musique (vrais enregistrements, montés)
    bed = music_bed()
    kit.musique(D, bed, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=0.05, cles=[(0, 0.0), (F_DOIGT - 30, 0.0), (F_DOIGT, -80.0)],
                credit=MUS_CREDIT)
    TL['musique_montage'] = json.load(open(bed + '.json'))
    D.run(main())
    rythme(D)
    return D


# ------------------------------------------------------------------ musique
FEN_CORB = [(F_B - 10, SH(2405)), (F_E - 6, F_F + 4)]      # fenêtres « corbeille » (images) : Dream Raid baissé, Perpetual Tension très bas


def music_bed():
    sig = hashlib.md5(json.dumps([MO, N, FEN_CORB, T_S, L_S, 4]).encode()).hexdigest()[:8]
    path = os.path.join(WORK, f'musique_s18_{sig}.wav')
    if os.path.exists(path) and os.path.exists(path + '.json'): return path
    import librosa, soundfile as sf
    sr = 48000
    y1, _ = librosa.load(os.path.join(ROOT, MUSIC), sr=sr, mono=False)
    y2, _ = librosa.load(os.path.join(ROOT, MUS2), sr=sr, mono=False)
    if y1.ndim == 1: y1 = np.stack([y1, y1])
    if y2.ndim == 1: y2 = np.stack([y2, y2])
    n = int(round(N / FPS * sr)) + sr // 2
    s1 = int(round(MO * sr))
    a = np.zeros((2, n), np.float32)
    # lecture du morceau avec UNE reprise : à T_S on rejoue les L_S secondes précédentes (sur un temps, fondu de 60 ms)
    p_ = int(round((T_S - MO) * sr)); Ls = int(round(L_S * sr)); h = int(0.03 * sr)
    idx = s1 + np.arange(n); idx[p_:] -= Ls
    ok = idx < y1.shape[1]
    a[:, ok] = y1[:, idx[ok]]
    ii = np.arange(p_ - h, p_ + h)
    w = (ii - (p_ - h)) / (2.0 * h)
    a_cont = y1[:, np.clip(s1 + ii, 0, y1.shape[1] - 1)]
    a_jump = y1[:, np.clip(s1 + ii - Ls, 0, y1.shape[1] - 1)]
    a[:, p_ - h:p_ + h] = a_cont * np.sqrt(1 - w) + a_jump * np.sqrt(w)
    t = np.arange(n) / sr
    g1 = np.ones(n, np.float32); g2 = np.zeros(n, np.float32)
    xf = 0.8
    for f0, f1 in FEN_CORB:
        t0, t1 = f0 / FPS, f1 / FPS
        w = np.clip(np.minimum((t - t0) / xf, (t1 - t) / xf), 0, 1)
        w = w * w * (3 - 2 * w)
        g1 = np.minimum(g1, 1 - 0.55 * w)                    # Dream Raid -7 dB
        g2 = np.maximum(g2, w)
    # Perpetual Tension : à partir de 10 s du morceau (après son intro), niveau réglé sous la partie calme de Dream Raid
    s2 = int(10.0 * sr)
    b = np.zeros((2, n), np.float32)
    L_ = min(n, y2.shape[1] - s2); b[:, :L_] = y2[:, s2:s2 + L_]
    calm = a[:, int(40 * sr):int(95 * sr)]
    rms_a = float(np.sqrt(np.mean(calm ** 2)) + 1e-9)
    rms_b = float(np.sqrt(np.mean(b[:, :int(30 * sr)] ** 2)) + 1e-9)
    kb = rms_a / rms_b * 10 ** (-5.0 / 20)                    # « très bas » : 5 dB sous la partie calme de Dream Raid
    out = a * g1 + b * g2 * kb
    sf.write(path, out.T, sr)
    info = dict(morceau_1=MUSIC, debut_1_s=round(MO, 3), fin_1_s=round(MO + n / sr - L_S, 2), morceau_2=MUS2, debut_2_s=10.0,
                reprise_s=round(T_S, 3), reprise_duree_s=round(L_S, 3), reprise_image=F_SPLICE,
                fenetres_corbeille_images=FEN_CORB, gain_2_db=round(20 * math.log10(kb), 1), dream_raid_dans_la_corbeille_db=-7.0,
                sommet_217_89_image=F_HIT)
    json.dump(info, open(path + '.json', 'w'), ensure_ascii=False, indent=1)
    return path


def rythme(D):
    """mesures : contacts / s (scène et temps de combat), coupes / min (scène, combat, dialogue), temps de parole"""
    tl = D.kit['tl']
    imp = [i for i in tl['impacts'] if i.get('type') in ('coup', 'tir')]
    cuts = sorted({c['image'] for c in tl['coupes'] if 0 < c['image'] < D.N})
    dur = D.N / FPS
    reps = tl['repliques']
    talk = sum(r['duree_images'] for r in reps) / FPS
    # temps de combat : de 15 images avant le premier contact d'une phrase à 30 images après le dernier
    ph = tl['phrases'] + [dict(image=D.N, nom='fin')]
    combat_f = 0
    spans = []
    for p_, q_ in zip(ph[:-1], ph[1:]):
        ii = [i['image'] for i in imp if p_['image'] <= i['image'] < q_['image']]
        if ii:
            a_, b_ = max(p_['image'], min(ii) - 15), min(q_['image'], max(ii) + 30)
            combat_f += b_ - a_; spans.append((a_, b_))
    in_combat = lambda f: any(a_ <= f < b_ for a_, b_ in spans)
    gaps = np.diff([0] + cuts + [D.N]).tolist()
    cc = [c for c in cuts if in_combat(c)]
    dial_f = D.N - combat_f
    tl['rythme'] = dict(duree_s=round(dur, 2), contacts=len(imp), contacts_par_s=round(len(imp) / dur, 2),
                        temps_de_combat_s=round(combat_f / FPS, 1), contacts_par_s_combat=round(len(imp) / max(1, combat_f / FPS), 2),
                        coupes=len(cuts), coupes_par_min=round(len(cuts) / (dur / 60.0), 1),
                        coupes_par_min_combat=round(len(cc) / max(1e-6, combat_f / FPS / 60.0), 1),
                        coupes_par_min_hors_combat=round((len(cuts) - len(cc)) / max(1e-6, dial_f / FPS / 60.0), 1),
                        plan_median_s=round(float(np.median(gaps)) / FPS, 2), plus_long_plan_s=round(max(gaps) / FPS, 2),
                        repliques=len(reps), temps_de_parole_s=round(talk, 1), esquives=len(tl['esquives']),
                        images_blanches=len(tl['images_blanches']), tirs_sur_panneaux=len(tl.get('tirs', [])),
                        fin_compte_a_rebours=T.compte(D.N - 1, COMPTE0, FPS_COMPTE))
    print('  RYTHME', tl['rythme'])
    long_ = [(c, g) for c, g in zip([0] + cuts, gaps) if g > 2.2 * FPS]
    if long_: print('  plans > 2,2 s :', [(c, round(g / FPS, 2)) for c, g in long_])


def fix_credits(path):
    if not os.path.exists(path): return
    L_ = open(path, encoding='utf-8').read().split('\n')
    out = []
    for l in L_:
        if l.strip().startswith('s18_sentinelle'):
            l = "  sentinelles : boules à pointes de la planche de Metallix (catalogue/metallix.json, r15_0-2) + deux yeux rouges (engine/s18_tour.py)"
        if l.strip().startswith('s18_machine'):
            l = ("  machine de débris de Darky : pièces de SA planche (catalogue/darky.json : r14_0, r14_5, r13_2, r13_25) + panneau "
                 "« #memes » dessiné (engine/s18_tour.py, même composition que la scène 19)")
        out.append(l)
    open(path, 'w', encoding='utf-8').write('\n'.join(out))


def planches(pk, D):
    dl = rtool.load(pk)['frames']
    n = len(dl)
    idx = list(range(0, n, 15))
    for k in range(0, len(idx), 48):
        rtool.sheet(dl, idx[k:k + 48], os.path.join(WORK, f'planche_2ips_{k // 48:02d}.jpg'), cols=8, tw=320, th=180)
    imps = [c['image'] for c in D.kit['tl']['impacts']]
    sel = []
    for f in imps:
        if not sel or f - sel[-1] > 12: sel.append(f)
    for k in range(0, len(sel), 6):
        fr = []
        for f in sel[k:k + 6]:
            fr += [max(0, min(n - 1, f + d)) for d in (-4, -2, -1, 0, 1, 2, 4)]
        rtool.sheet(dl, fr, os.path.join(WORK, f'rafales_{k // 6:02d}.jpg'), cols=7, tw=320, th=180)
    print('  planches ->', os.path.relpath(WORK, ROOT))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'planche':
        D = build()
        pk = os.path.join(WORK, 's18.pk'); D.save(pk)
        planches(pk, D)
    else:
        kit.run(build, NOM, workers=1, fondu=(0, 0), titre='Scène 18 — La tour et la corbeille')
        fix_credits(os.path.join(paths.OUT, 'film', 's18_credits.txt'))
