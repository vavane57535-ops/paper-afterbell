"""SCÈNE 13 « Seul » (story/structure.md §4, 16:40 -> 17:55) — la cour la nuit (lune bleue + projecteurs, fumée de l'épave
de la Darkymobile), puis les toits de l'école (decor_tour, angle « toits ») ; Evan seul contre Metallix, la RAGE.

  python3 -I scenes/s13_seul.py            construit, mixe, rend out/film/s13.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s13_seul.py build      construction + timeline + crédits (+ mesures de rythme)
  python3 -I scenes/s13_seul.py png [f …]  images de contrôle pleine taille (out/film/s13_controle/) + planche

Déroulé (fiche §4 sc. 13) :
  RELÈVE    raccord sc. 12 (Metallix canon braqué sur Sasaki, « MEMBRES : 6 ») : Evan à genou, son aura bleue presque
            éteinte crachote ; il se relève, l'aura se rallume de rage, il hurle ; « Restez derrière. Il est à moi. » /
            Luna : « Evan, il te copie ! » / « Ta vitesse m'appartient. » / « Alors rattrape-moi, fdp. »
  COUR      sur la relance de la musique : rafale de rage (le noyau s'allume à chaque coup : « RECOPIE… », la copie a toujours un
            coup de retard, pendant ce temps il encaisse) ; Metallix contre à la vitesse copiée, arrive là où Evan ÉTAIT ;
            les deux camps frappent ; homing attack, cratère ; tirs du canon esquivés ; homing attacks en chaîne vers le haut :
            Metallix est envoyé sur les toits.
  TOITS     Evan remonte la façade en rebondissant (il ne vole jamais), poursuite de toit en toit (sauts au-dessus des vides),
            la lame violette rate, échange aux sabres, « Copie ça, grille-pain ! », Metallix reprend le dessus une seconde,
            spin dash contre la grande lame : LA LAME SE BRISE ; rafale la plus rapide du film, l'armure se cabosse,
            « NOYAU : SURCHAUFFE » ; homing attack finale (charge, 2 images blanches, images N&B) : il traverse le vide et s'écrase dans la terrasse
            d'en face (cratère, mur de poussière). « C'est pour Darky. » Il va gagner.
  CAGES     Metallix lève la main : cages rouges sur Ashura, Luna, Sasaki (« BANNISSEMENT DANS 10 »), la musique coupe net ;
            deux cages glitchent sur Erzo et Hanane : « CIBLE INTROUVABLE » ; « Négligeables. » ; Evan s'arrête net ;
            « Un proprio, ça se bannit pas. Ça se convainc. » / « Tu peux me frapper. Ou les garder. Pas les deux. »
            Le compte à rebours des cages se fige (il clignote) quand Evan s'arrête : la scène 14 le reprend.

Rythme (analysis/ref_combat.md §2.3, §3) : moteur de rafale de scenes/s06_frappez_moi.py (recette par poids : anticipation,
arrêt sur image, secousse, étoile, nuage, halo, traits dans le sens du coup, recul / projection suivie, son proportionnel).
Musique : « Vilified », Matthew Pablo, CC-BY 3.0 (152 BPM), le passage calme (194,45 s) entre sur le cri de rage, la relance
(206,45 s) tombe sur le premier coup ; coupée net sur la première cage.
Dialogues posés (consigne : « rapide pour les combats, pas rapide pour les dialogues ») : kit.TEMPO_DIALOGUE = 1.3,
kit.PAUSE_DIALOGUE = 15 ; la relève et l'ultimatum attendent la fin de chaque réplique + une respiration.
"""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop as _bd  # noqa: F401  (ordre d'import des décors, comme dans les processus de rendu)
from engine import kit, decor_ecole as de, decor_tour as dt, ui
from engine import s13_seul as _s13  # noqa: F401  (effets de la scène : cages, éclats de la lame, étiquettes)
from engine.director import FPS, ease
from engine.camera import Cam
from engine.gfx import W, H

NOM = 's13'
# consigne de l'utilisateur : « rapide pour les combats, PAS rapide pour les dialogues » -> répliques posées
kit.TEMPO_DIALOGUE = 1.3
kit.PAUSE_DIALOGUE = 15


def LD(texte, delay=0):
    """images qu'attend `yield kit.replique(…)` : délai + affichage (tempo dialogue) + respiration"""
    return int(delay) + kit.duree_lecture(texte) + int(kit.PAUSE_DIALOGUE)


# la relève : A1-A3 (141 images) puis quatre répliques posées (le regard de Luna avant sa réplique : 12 images)
REP_A = (('evan', 'Restez derrière. Il est à moi.', 0), ('luna', 'Evan, il te copie !', 12),
         ('metallix', "Ta vitesse m'appartient.", 0), ('evan', 'Alors rattrape-moi, fdp.', 0))
MUSIC = 'assets/music/libres/05_bataille_epique/vilified.mp3'
T_RELANCE = 206.45                  # la relance du morceau (s)
PER = 0.3947                        # période du temps (152 BPM, mesurée)
PB = PER * FPS                      # 11,84 images par temps
F_DROP = 141 + sum(LD(t, d) for _, t, d in REP_A) + 9     # image du premier coup = la relance (504)
MO = T_RELANCE - F_DROP / FPS       # début de l'extrait (189,65 s) ; muet jusqu'au passage calme (194,45 s, sur le cri)
F_MUS = F_DROP - 360                # image où le passage calme commence (le cri de rage, A3)

GRADE_NUIT = dict(sat=1.08, con=1.5, mul=(0.76, 0.74, 0.72), curve=0.5, pivot=0.5, shadows=(16, -2, 0), highlights=(-12, 14, 22),
                  floor=(0.5, 0.72, (30, 8, 18)))          # étalonnage de nuit des scènes 11-12 (raccord, pas de violet saturé)
GRADE_POST = dict(sat=1.0, mul=(1.16, 1.16, 1.16), curve=0.45, pivot=0.5)
RIM_LUNE = dict(color='#c8dcff', amt=0.55, light=(-0.6, 1.0), width=1, halo=0.14, keep_outline=True)
RIM_M = dict(color='#cfe6ff', amt=0.85, light=(-0.6, 1.0), width=1, halo=0.4)
SMOKE_PAL = ('#1b2030', '#4a5468', '#aab2c4')

# la cour (raccord sc. 12 : Metallix x 140 canon braqué sur Sasaki x 520 ; Luna -10, Erzo -160 à terre)
X_M0, X_E0 = 140.0, 300.0
POS = dict(sasaki=(520.0, 30.0), luna=(-10.0, 60.0), erzo=(-160.0, 44.0), ashura=(610.0, 56.0), hanane=(-300.0, 74.0))
# les toits (decor_tour.BATIMENTS) : terrasses (-980,-430) (-340,170) (262,840) (930,1520) ; vides entre elles
T1, T2, T3 = (-980.0, -430.0), (-340.0, 170.0), (262.0, 840.0)


def F(b):
    """temps b du film (b = 0 à la relance ; .5 = croche) -> image"""
    return int(round(F_DROP + b * PB))


def build(N=2700):
    D, S = kit.scene(images=N, vue='cour', lumiere='nuit')
    cam = D.cam
    TL = D.kit['tl']
    TL.update(scene=13, titre='Seul', plans=[], esquives=[], images_blanches=[], images_nb=[], phrases=[], cages=[],
              etat=dict(membres=6, cages='Ashura, Luna, Sasaki en cage ; Erzo, Hanane à terre (cages qui glitchent)'))
    E = kit.acteur(D, 'evan', X_E0, face=-1, pose='neutre_profil', contour=False)
    EA = kit.acteur(D, 'evan_alt', X_E0, face=-1, pose='un_genou_a_terre', contour=False)
    M = kit.acteur(D, 'metallix', X_M0, face=1, pose='vise_au_canon', contour=False)
    SA = kit.acteur(D, 'sasaki', POS['sasaki'][0], face=-1, d=POS['sasaki'][1], pose='de_face_tete_basse', contour=False)
    L = kit.acteur(D, 'luna', POS['luna'][0], face=1, d=POS['luna'][1], pose='au_sol_tend_la_main', contour=False)
    K = kit.acteur(D, 'erzo', POS['erzo'][0], face=1, d=POS['erzo'][1], pose='assis_epuise', contour=False)
    A_ = kit.acteur(D, 'ashura', POS['ashura'][0], face=-1, d=POS['ashura'][1], pose='blesse_debout', contour=False)
    HN = kit.acteur(D, 'hanane', POS['hanane'][0], face=1, d=POS['hanane'][1], pose='accroupie', contour=False)
    ALL = [E, EA, M, SA, L, K, A_, HN]
    GANG = [SA, L, K, A_, HN]
    for a in ALL:
        if a is not M: S.rim(a, **RIM_LUNE)
    S.rim(M, **RIM_M)
    M.z = 1; E.z = 2; EA.z = 2
    for a in ALL: a.visible = False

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

    def nextb(grid=1.0, after=0):
        """premier temps de la grille (1 = temps, 0.5 = croche) à partir de D.f + after"""
        return math.ceil(((D.f + after - F_DROP) / PB) / grid - 1e-6) * grid

    dec = {'cour': [], 'toits': []}
    VIEW = ['cour']

    def set_view(vue):
        if vue == 'toits':
            D.bg = dt.bg('toits', 'nuit'); D.post.pop('smoke', None)
        else:
            D.bg = de.bg('cour', 'nuit'); D.post['smoke'] = dict(dens=0.10, pal=SMOKE_PAL, speed=0.7)
        D.bg['grade'] = dict(GRADE_NUIT)
        D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.6
        VIEW[0] = vue
        D.decals = tuple(dec[vue])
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
        if '/' in name and name not in CATS and not any(k.startswith(name) for k in CATS): raise KeyError(name)
        if name not in CATS: name = pick(name)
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

    def bbox(a):
        return kit.bbox(a)

    def top_of(a, specs=()):
        """haut du perso (au-dessus de ses pieds) : image affichée et images des poses / gestes à venir"""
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

    def gp(a, z, sx=None, eye=None, hc=20, push=1.04, dur=60, label='GP', val='GP', roll=0.0, tete=0.10, taille=1.12, poses=()):
        """gros plan : haut du perso à `tete` du haut de l'image ; perso <= taille x H"""
        h = kit.hauteur_debout(a)
        z = min(z, taille * H / h)
        if sx is None: sx = 0.36 if a.face > 0 else 0.64
        d0 = a.d
        cut(label, val, a.x - (sx - 0.5) * W / z, a.y + top_of(a, poses) - (0.5 - tete) * H / z, z, hc=hc, roll=roll, kind='gros')
        if d0: TRICHE[a] = d0; a.d = 0.0
        D.kit['cadre'] = a; D.kit['sx_parle'] = sx
        GPI.update(a=a, z=z, tete=tete, f=D.f)
        cam.to(dur, 'lin', zmul=push)

    def line(perso, texte, x=None, maxw=None, pos='bas', **kw):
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
        if WHITE and f0 - WHITE[-1] < 92: return None
        WHITE.append(f0); TL['images_blanches'].append(dict(image=f0, n=n))
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    def nb_frames(x, y, ang=0.0, big=1.0):
        """2 images d'impact noir et blanc juste APRÈS l'image de contact (coup final)"""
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

    MV = {}

    def own(a, t):
        """rattache une tâche de déplacement à un perso (pour l'arrêter quand il attaque / est frappé)"""
        MV.setdefault(id(a), []).append(t)
        return t

    def stop_moves(a):
        for t_ in MV.pop(id(a), []): t_.alive = False

    def path(a, pts, e='lin', cat='act'):
        def g():
            for (f0, x0, y0), (f1, x1, y1) in zip(pts[:-1], pts[1:]):
                n = max(1, int(f1 - f0))
                for i in range(1, n + 1):
                    u = ease(i / n, e)
                    a.x = x0 + (x1 - x0) * u; a.y = y0 + (y1 - y0) * u
                    yield 1
        return own(a, now(g(), cat))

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

    def setp(a, spec):
        if spec is None: return
        if isinstance(spec, tuple): a.pose(spec[0], k=spec[1])
        elif isinstance(spec, str) and len(spec) > 1 and spec[0] == 'r' and spec[1].isdigit() and '_' in spec: a.raw(spec)
        else: a.pose(spec)

    def gap_px(Att, Vic):
        return S.contact_px(Att, Att.gk, Att.faces, Att.air, Vic)

    def core_pt(a=None):
        a = a or M
        cx_, cy_ = a.sh.core_point(a.gk, a.faces, a.air)
        return a.x + a.face * cx_, a.y + cy_

    # ---------------------------------------------------------------- l'aura d'Evan (un seul effet, suit le Evan visible)
    AUR = dict(pw=0.0, a=EA)
    aura_e = D.fx('aura', N, 'under', attach=EA, scheme='blue', h=EA.sh.stand_h * 1.45, w=EA.sh.stand_w * 0.85, power=0.0)
    aura_e['keep'] = True

    def aura_task():
        while True:
            a = AUR['a']
            aura_e['attach'] = a
            aura_e['p']['h'] = a.sh.stand_h * 1.45; aura_e['p']['w'] = a.sh.stand_w * 0.85
            pw = AUR['pw'] if a.visible else 0.0
            aura_e['p']['power'] = pw * (0.92 + 0.08 * math.sin(D.f * 0.8))
            yield 1

    # ---------------------------------------------------------------- « RECOPIE… » : la copie a toujours un coup de retard
    LBL = [0]
    RECOPIE = ['RECOPIE…', 'RECOPIE…', 'RETARD', 'RECOPIE…', 'COPIE 91 %', 'RECOPIE…', 'RETARD']

    def recopie(big=False):
        if not big and D.f - LBL[0] < 9: return
        LBL[0] = D.f
        i = len([1 for c in TL['impacts'] if c.get('cible') == 'metallix'])
        txt = 'RETARD' if big else RECOPIE[i % len(RECOPIE)]
        D.fx('s13_label', 12 if big else 8, 'over', attach=M, off=(0.0, M.sh.stand_h * 1.05), text=txt, size=46 if big else 36,
             dy=30.0, mode='glitch', amt=0.5)

    # ================================================================== MOTEUR DE RAFALE (recette par poids, ref_combat §2.3)
    READY = {'evan': 'neutre_profil', 'metallix': 'garde'}
    HURT = {'evan': ('touche_tombe_assis_sonne', 0), 'metallix': 'recule_en_fente'}
    BLOCK = {'metallix': 'garde'}
    WT = {1: dict(ant=2, hs=2, shake=(15, 5), R=0.17, rec=0.3, rdur=4, hold=2),
          2: dict(ant=3, hs=4, shake=(30, 7), R=0.22, rec=0.9, rdur=6, hold=5),
          3: dict(ant=6, hs=7, shake=(60, 10), R=0.25, rec=1.3, rdur=9, hold=8),
          4: dict(ant=9, hs=9, shake=(170, 15), R=0.28, rec=1.5, rdur=10, hold=10)}
    RECF = {'hurt': 1.0, 'block': 0.45, 'absorb': 0.0, 'none': 0.0, 'whiff': 0.0}
    SCH = {'evan': 'blue', 'metallix': 'red'}
    ready_of = {}

    def rdy(a, spec=None):
        if spec is not None: ready_of[a.char] = spec
        setp(a, ready_of.get(a.char, READY.get(a.char)))
        if 0.0 < a.y < 18.0: a.y = 0.0; a.air = False          # après un coup « centre » près du sol : il se repose au sol

    def place_rel(Att, Vic, mv, ay, side, lo=3, far=110.0):
        """décalage Att.x - Vic.x où l'image d'impact de mv touche Vic AU PIXEL (premier recouvrement >= lo px en arrivant
        de loin par pas de 0,25), mesuré sur la pose ACTUELLE de Vic"""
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
                    (pick('combat/metal/metal_choc'), 0.5)]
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
            out.append((pick('combat/sol/debris_pierres'), 0.35 + 0.1 * p))
        return out

    def record(Att, Vic, mv, p, r, n_px, note='', kind='coup'):
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), temps_morceau_s=round(MO + D.f / FPS, 3),
                                  attaquant=Att.char if hasattr(Att, 'char') else str(Att), cible=Vic.char, coup=mv, reaction=r,
                                  contact_px=int(n_px), puissance=p, coupe=len(TL['coupes']), type=kind, note=note))

    def hitfx(Vic, hx, hy, p, sch, ang):
        """effets d'un contact selon son poids (étoile ~0,5-1,3 H, nuage, halo orange, traits et éclats DANS LE SENS du coup)"""
        Hv = float(Vic.sh.stand_h); u = U()
        R = min(WT[p]['R'] * Hv, 0.16 * u)
        D.fx('hit', 3 + p, 'over', x=hx, y=hy, r=R, scheme=sch, ang=ang, n=9 + p, streaks=3 + 2 * p)
        D.fx('sparks', 8 + 2 * p, 'over', x=hx, y=hy, n=3 + 3 * p, speed=(0.010 + 0.005 * p) * u, scheme=sch if p < 3 else 'gold',
             ang=ang, spread=32, g=0.0012 * u)
        if Vic is M:                                                    # l'armure se cabosse : éclats de métal
            D.fx('debris', 14, 'over', x=hx, y=hy, n=2 + p, speed=0.022 * u, ang=ang, spread=35, pal='metal', size=0.6, g=0.003 * u)
        if p >= 2:
            D.fx('puff', 3, 'over', x=Vic.x, y=Vic.y + Hv * 0.5, kind='white_m', scale=min(0.3 * Hv, 0.25 * u) / 18.0, alpha=0.6)
            if Vic.y < 2: dust(Vic.x - math.cos(math.radians(ang)) * 4, 0, 'dust_m', vx=math.cos(math.radians(ang)) * 0.8, layer='under', dur=12)
        if p >= 3:
            D.fx('orb', 5, 'under', x=Vic.x, y=Vic.y + Hv * 0.5, r=min(Hv * 0.6, 0.3 * u), scheme='fire', alpha=0.42)   # halo orange
            D.fx('ring', 8 + p, 'under', x=hx, y=hy, r0=0.03 * u, r1=Hv * (0.9 + 0.3 * (p - 3)), flat=1.0, width=2.2, alpha=0.8)
            D.fx('debris', 24, 'over', x=hx, y=hy, n=6 + 3 * (p - 3), speed=0.035 * u, ang=ang, spread=28, pal='rock', size=0.8, g=0.003 * u)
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

        def jit_later():
            yield 1                                     # le perso frappé tremble APRÈS l'image de contact (contact net)
            Vic.jit = 0.6 + 0.5 * p
        now(jit_later(), 'fx')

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
        stop_moves(Att); stop_moves(Vic)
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
        ay = st.get('y')
        if callable(ay): ay = ay()
        if ay is None: ay = Att.y if air else 0.0
        whiff = (r == 'whiff')
        Vic.face = side
        vimp = st.get('vpose') or (None if r in ('absorb', 'none', 'whiff') else BLOCK.get(Vic.char) if r == 'block' else HURT.get(Vic.char))
        save_gk = (Vic.gk, Vic.anim, Vic.t, Vic.air, Vic.faces, Vic.frames, Vic.loop, Vic.fps)
        if vimp is not None: setp(Vic, vimp)
        rel = place_rel(Att, Vic, mv, ay, side, lo=st.get('lo', 3)) + (side * 3.0 if whiff else 0.0)
        if vimp is not None:
            Vic.gk, Vic.anim, Vic.t, Vic.air, Vic.faces, Vic.frames, Vic.loop, Vic.fps = save_gk
        if st.get('vpre') is not None: setp(Vic, st['vpre'])
        if r == 'block' and st.get('guard_early', True) and BLOCK.get(Vic.char): setp(Vic, BLOCK[Vic.char])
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
        Vic.jit = 0.0; Att.jit = 0.0                         # pas de tremblement résiduel sur l'image de contact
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
            while n_px < 3 and kk < 12:
                Att.x -= side * 0.25; kk += 1
                n_px = S.contact_px(Att, frs[c], an['faces'], air, Vic)
            if n_px == 0:
                rel2 = place_rel(Att, Vic, mv, ay, side, lo=st.get('lo', 3))
                kit.avertir(D, f'[contact] image {D.f}: {Att.char}.{mv} ne touche pas {Vic.char} (rel {rel:.2f} / maintenant {rel2:.2f}, '
                               f'V {Vic.gk} face {Vic.face} air {Vic.air}, A face {Att.face} x {Att.x - Vic.x:.2f})')
            elif n_px > 60:
                kit.avertir(D, f'[contact] image {D.f}: {Att.char}.{mv} recouvre {Vic.char} de {n_px} px')
            record(Att, Vic, mv, p, r, n_px, st.get('note', ''))
            if os.environ.get('S13_DBG'): print('DBG', D.f, Att.char, mv, Att.gk, round(Att.x, 2), Att.face, Vic.char, Vic.gk, round(Vic.x, 2), Vic.face, n_px)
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
                if Vic is M and Att.char == 'evan':
                    S.core_blip(M, dur=4 + p, peak=0.6 + 0.1 * p)
                    recopie(big=p >= 3)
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
            cut(f'{Vic.char} recul', 'PM', Vic.x - side * hv * 0.9, cam.cyg(z_) + 5 + (Vic.y if Vic.y > 4 else 0), z_, hc=30, auto_hc=True)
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
            own(Vic, now(rec(), 'fx'))
            if dist >= hv * 0.6 and Vic.y < 2:
                S.dusty(Vic, rdur, every=2, k='skid', back=-side * 4)
                decal(VIEW[0], 'sillon', vx0, 0, dxv)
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

    def fight(steps, b0=None, label=''):
        """une rafale (tâche 'fx' : jamais décalée par les arrêts sur image) ; b des étapes relatifs à b0 (temps du film)"""
        state = {'b0': nextb(0.5, 2) if b0 is None else b0}

        def g():
            for i, st in enumerate(steps):
                yield from run_step(st, steps[i + 1] if i + 1 < len(steps) else None, state)
        return now(g(), 'fx')

    def H_(a, mv, b, v, p=2, r='hurt', **kw):
        return dict(a=a, mv=mv, b=b, v=v, p=p, r=r, **kw)

    def pair(A_x, V_x, z, offx=0.0, label='PM', roll=0.0, hc=30, sp=0.35, dy=5.0):
        cx = (A_x.x + V_x.x) / 2 + offx
        cut(label, 'PM', cx, cam.cyg(z) + dy + max(0.0, min(A_x.y, V_x.y) * 0.5), z, hc=hc, roll=roll, auto_hc=True)
        cam.follow(A_x, V_x, z=z, sp=sp, sz=0.3, offx=offx, offy=dy)

    def camf(A_x, V_x, z, offx=0.0, label='PM', roll=0.0, hc=30, dy=5.0):
        return lambda: pair(A_x, V_x, z, offx=offx, label=label, roll=roll, hc=hc, dy=dy)

    def slide(V, dx, dur, every=2):
        own(V, D.go(D.move(V, dx=dx, dur=dur, e='out3')))
        S.dusty(V, dur, every=every, k='skid', back=-4 if dx < 0 else 4)
        decal(VIEW[0], 'sillon', V.x, 0, dx * 0.9)
        sfx(pick('combat/chutes/glissade_terre'), 0.45, at=V, dur=0.8, fo=0.3)

    def dodge_to(side_new, gap=6.0):
        """Evan esquive à la vitesse de l'éclair : il réapparaît de l'autre côté (traînée bleue, image fantôme)"""
        def f_():
            ox, oy = E.x, E.y + E.mid
            E.x = M.x + side_new * 30.0
            E.face = -side_new; E.pose('neutre_profil'); E.y = 0.0; E.air = False
            kk = 0
            while gap_px(E, M) > 0 and kk < 200:
                E.x += side_new * 0.5; kk += 1
            E.x += side_new * gap
            D.fx('streak', 5, 'over', x=ox, y=oy, x2=E.x, y2=E.y + E.mid, w=6, scheme='blue', alpha=0.9)
            D.fx('puff', 8, 'over', x=ox, y=oy, kind='blue_m', scale=0.4, alpha=0.6)
            E.trail_n = 3; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.5
            sfx(pick('combat/whoosh/dash_ultra_rapide'), 0.55, at=E)
        return f_

    def leap(a, x1, n, h, land=True, y1=0.0):
        """saut (jamais un vol) : saute_monte puis tombe, réception atterrit ; y = centre du perso en l'air"""
        x0 = a.x; yc0 = a.y + (a.mid if not a.air else 0.0); yc1 = y1 + a.mid
        a.play('saute_monte', fps=14, loop='once', air=True); a.y = yc0; a.air = True

        def g():
            for i in range(1, n + 1):
                u = i / n
                a.x = x0 + (x1 - x0) * u
                a.y = yc0 + (yc1 - yc0) * u + h * 4 * u * (1 - u)
                if i == max(1, int(n * 0.55)): a.play('tombe', fps=12, loop='once', air=True)
                yield 1
            if land:
                a.y = y1; a.air = False
                a.play('atterrit', fps=18, loop='once', air=False)
                dust(a.x, y1, 'dust_s', layer='under', dur=12)
                sfx(pick('combat/pas/atterrissage_beton'), 0.5, at=a)
        return own(a, now(g()))

    def label(text, n, at=None, size=48, dy=40.0, mode='glitch', x=None, y=None, fill='#ff4a3a'):
        if at is not None:
            return D.fx('s13_label', n, 'top', attach=at, off=(0.0, at.sh.stand_h * 1.1), text=text, size=size, dy=dy, mode=mode,
                        fill=fill, amt=0.6)
        return D.fx('s13_label', n, 'top', x=x, y=y, text=text, size=size, dy=dy, mode=mode, fill=fill, amt=0.6)

    def sparks_core(n, every=4, k=1.0):
        """le noyau qui grésille : arcs rouges, étincelles, fumée"""
        def fn(i):
            x_, y_ = core_pt()
            D.fx('bolt', 3, 'over', x=x_, y=y_, r=M.sh.stand_h * 0.28 * k, n=2, scheme='red')
            D.fx('sparks', 8, 'over', x=x_, y=y_, n=int(3 * k) + 1, speed=0.012 * U(), scheme='fire', ang=90, spread=80, g=0.002 * U())
            if i % (every * 2) == 0:
                D.fx('puff', 26, 'over', x=x_, y=y_ + 3, kind='smoke_m', scale=0.35 * k, vy=0.5, alpha=0.5)
        return emitter(n, every, fn)

    # ---------------------------------------------------------------- les cages
    CAGE_T0 = {}

    def cage(a, mode='cage', cnt_off=0, age0=0, pause=None, text=None, dur=None, lab_dy=4.0):
        hv = a.sh.stand_h
        w = max(a.sh.stand_w * 1.6, hv * 0.85); h = hv * 1.32
        prm = dict(x=a.x, y=0.0, d=a.d, w=w, h=h, mode=mode, slam=3, count0=10, tick=30, cnt_off=cnt_off, age0=age0, bars=7,
                   lab_dy=lab_dy)
        if pause is not None: prm['pause'] = pause
        if text: prm['text'] = text
        dur = dur or (D.N - D.f)
        eb = D.fx('s13_cage', dur, 'under', part='back', **prm)
        ef = D.fx('s13_cage', dur, 'over', part='front', **prm)
        eb['keep'] = ef['keep'] = True
        return [eb, ef]

    CAGES = []

    def cages_off():
        for e in CAGES: D.stop_fx(e)
        CAGES.clear()

    def cages_on(pause=None):
        """recrée les trois cages (après une coupe vers les toits) : le compte continue"""
        cages_off()
        f1 = CAGE_T0['ashura']
        for a, key in ((A_, 'ashura'), (L, 'luna'), (SA, 'sasaki')):
            t0 = CAGE_T0[key]
            CAGES.extend(cage(a, cnt_off=t0 - f1, age0=D.f - t0, pause=(pause - t0) if pause is not None else None))

    def proj_evan(side):
        x0 = E.x; f0 = D.f
        frames_at(E, 'projete_culbute', [(f0, 0), (f0 + 2, 1), (f0 + 4, 2), (f0 + 6, 3), (f0 + 8, 4), (f0 + 10, 5)], air=True)

        def fl():
            for i in range(1, 13):
                u_ = i / 12.0
                E.x = x0 - side * 66.0 * ease(u_, 'out'); E.y = 8.0 + 10.0 * 4 * u_ * (1 - u_) - 4.0 * u_
                yield 1
            # rebond : il pose les pieds au sol, glisse, repart
            E.y = 0.0; E.air = False; E.pose('neutre_profil'); E.face = side
            slide(E, -side * 18.0, 8)
            sfx(pick('combat/chutes/chute_corps_sol'), 0.5, at=E)
            cam.shake(25, 7)
        own(E, now(fl()))
        cam.follow(E, z=10.0, sp=0.3, sz=0.25, offx=-side * 10)
        sfx(pick('combat/whoosh/whoosh_lourd'), 0.5, at=E)

    def tir(fsh, tx_fn, vue, after=None, note='tir du canon'):
        """Metallix tire (canon, en vol) ; le tir arrive là où Evan ÉTAIT (un coup de retard) : explosion au sol"""
        def g():
            yield from til(fsh - 4)
            M.face = 1 if tx_fn() > M.x else -1
            M.play('tir_mitrailleuse_en_vol', fps=0, loop='once', air=True)
            M.t = 0.0; M._set()
            yield 2
            M.t = 1.0; M._set()
            lr_, lh_ = M.sh.lead_point(M.gk, M.faces, M.air)
            sx_, sy_ = M.x + M.face * lr_, M.y + lh_
            tx_ = tx_fn(); ty_ = 2.0
            D.fx('beam', 5, 'over', x=sx_, y=sy_, ang=math.degrees(math.atan2(ty_ - sy_, tx_ - sx_)), ln=math.hypot(tx_ - sx_, ty_ - sy_),
                 w=3.0, grow=2, scheme='red', fade=3)
            sfx(pick('tech/lasers/blaster_ressort'), 0.6, at=M)
            yield 2
            D.fx('puff', 18, 'over', x=tx_, y=2, kind='fire_m', scale=0.8, vy=0.4)
            D.fx('debris', 22, 'over', x=tx_, y=2, n=12, speed=0.03 * U(), ang=90, spread=120, pal='rock', size=0.7, g=0.004 * U())
            decal(vue, 'scorch', tx_, 0, 12)
            cam.shake(22, 6)
            sfx(pick('puissance/explosions/explosion_petite'), 0.7, at=tx_)
            if after: after(tx_)
            TL['esquives'].append(dict(image=D.f, attaquant='metallix', cible='evan', coup=note))
        return now(g(), 'fx')

    def line_at(f, *a, **kw):
        def g():
            yield from til(f)
            line(*a, **kw)
        return now(g(), 'fx')

    # ================================================================== A. RELÈVE (0 -> F_DROP)
    def sec_A():
        phrase('A : Evan se relève (raccord sc. 12)')
        set_view('cour')
        show(EA, M, SA, L, K, A_, HN)
        AUR['a'] = EA; AUR['pw'] = 0.0
        EA.x = X_E0; EA.face = -1; EA.pose('un_genou_a_terre'); EA.d = 0.0
        M.x = X_M0; M.face = 1; M.pose('vise_au_canon')
        S.eyes(M, 1.0, 4, streak=0.3)
        S.members(6, dur=F_DROP - 6)
        sfx('ambiance/vent/vent_fort_arbres', 0.35, dur=F_DROP / FPS - 0.7, fi=0.5, fo=1.0, align=False)
        sfx('puissance/feu/crepitement', 0.3, dur=F_DROP / FPS - 1.7, fi=0.3, fo=1.0, align=False)
        # A1 plan large : Evan à genou entre le canon et Sasaki, l'aura qui crachote
        z = 3.5
        cut('A1 PL', 'PL', 330.0, cam.cyg(z) + 14, z, hc=34, kind='large')
        cam.to(42, 'lin', zmul=1.04)
        lr, lh = M.sh.lead_point(M.gk, M.faces, M.air)
        D.fx('orb', 42, 'over', x=M.x + lr + 1.5, y=M.y + lh, r=2.4, scheme='red', alpha=1.0)
        sfx('puissance/charge/montee_puissance', 0.25, dur=1.4, fo=0.4)

        def flick(n, base=0.0):
            def g():
                for i in range(n):
                    AUR['pw'] = base + (0.22 if (i % 11) in (0, 1, 2, 6, 7) else 0.0)
                    yield 1
            return now(g(), 'fx')
        flick(42)
        sfx('puissance/electricite/gresillement', 0.3, f=D.f + 2, at=EA, dur=0.4, fo=0.1)
        yield 42
        # A2 gros plan : il se relève, l'aura se rallume
        gp(EA, 30.0, push=1.06, dur=55, label='A2 GP Evan se relève', poses=['se_releve'])
        flick(14)
        frames_at(EA, 'se_releve', [(D.f, 0), (D.f + 16, 1), (D.f + 26, 2)])

        def rise():
            yield 14
            for i in range(41):
                AUR['pw'] = 0.25 + 0.6 * ease(i / 40.0, 'in')
                yield 1
        now(rise(), 'fx')
        sfx('puissance/charge/montee_puissance', 0.6, f=D.f + 12, dur=1.6, fo=0.3)
        sfx('combat/pas/pieds_traines', 0.4, f=D.f + 16, at=EA)
        D.fx('ring', 14, 'under', delay=26, x=EA.x, y=0.5, r0=2, r1=26, flat=0.3, color=(255, 220, 160), width=2.5, alpha=0.8)
        D.fx('debris', 30, 'over', delay=30, x=EA.x, y=2, n=10, speed=0.012 * U(), ang=90, spread=60, pal='rock', size=0.5, g=0.0006 * U())
        yield 55
        # A3 le cri de rage : contre-plongée, l'aura explose
        EA.pose('hurle_tete_en_arriere'); EA.face = -1
        z3 = 12.0
        cut('A3 cri de rage', 'PM contre-plongée', EA.x, cam.cyg(z3) + 20, z3, hc=6, roll=-4)
        cam.to(44, 'out', zmul=1.12)
        AUR['pw'] = 1.25
        u = U()
        D.fx('ring', 16, 'under', x=EA.x, y=0.5, r0=0.02 * u, r1=0.5 * u, flat=0.25, color=(255, 210, 150), width=4.0, alpha=0.9)
        D.fx('lines_r', 12, 'screen', x=EA.x, y=EA.y + 18, n=60, inner=0.35, alpha=0.5, fadeout=6)
        D.fx('debris', 34, 'over', x=EA.x, y=2, n=18, speed=0.03 * u, ang=90, spread=70, pal='rock', size=0.7, g=0.002 * u)
        for s_ in (-1, 1): dust(EA.x + s_ * 8, 0, 'dust_l', vx=s_ * 1.2, layer='under', dur=22)
        cam.shake(45, 16)
        sfx('voix/combat_hommes/cri_attaque_homme', 0.9, at=EA)
        sfx('puissance/charge/aura', 0.7)
        sfx('puissance/grondements/grondement_sol', 0.6, dur=1.4, fo=0.5)
        yield 44
        # A4 « Restez derrière. Il est à moi. »
        EA.pose('colere_poing'); EA.face = -1
        (_, t4, _), (_, t5, d5), (_, t6, _), (_, t7, _) = REP_A
        gp(EA, 30.0, push=1.05, dur=LD(t4), label='A4 GP Evan')
        AUR['pw'] = 0.85
        yield line('evan', t4)
        # A5 Luna à terre : elle relève les yeux vers lui (regard muet), puis « Evan, il te copie ! »
        show(EA, M, SA, L, K, A_, HN)
        L.face = 1; L.pose('au_sol_tend_la_main')
        gp(L, 30.0, sx=0.44, push=1.04, dur=LD(t5, d5), label='A5 GP Luna', tete=-0.06, taille=0.9)   # couchée : tout le corps dans l'image
        yield line('luna', t5, delay=d5)
        # A6 Metallix : « Ta vitesse m'appartient. »
        M.pose('menace_griffes_regard_noir'); M.face = 1
        gp(M, 26.0, push=1.05, dur=LD(t6), label='A6 GP Metallix')
        S.core(M, 0.8, 8); S.eyes(M, 1.0, 6, streak=0.5)
        sfx('tech/servos/servo_moyen_45deg', 0.35, at=M)
        yield line('metallix', t6)
        S.core(M, 0.15, 6)
        # A7 Evan : « Alors rattrape-moi, fdp. » (petit temps) puis il disparaît d'un coup
        show(E, M, SA, L, K, A_, HN)
        AUR['a'] = E
        E.x = X_E0; E.face = -1; E.pose('pointe_du_doigt_dynamique'); E.y = 0.0; E.air = False
        gp(E, 30.0, push=1.05, dur=LD(t7), label='A7 GP Evan', poses=['pointe_du_doigt_dynamique'])
        line('evan', t7)
        yield from til(F_DROP - 9)

    # ================================================================== B. LA COUR : rafales de rage
    def sec_B():
        phrase('B1 : rafale de rage (sur la relance)')
        show(E, M, SA, L, K, A_, HN)
        AUR['pw'] = 0.55
        M.x = X_M0; M.face = 1; M.pose('garde'); M.y = 0.0
        E.face = -1; E.play('sprint', fps=24, loop='loop'); E.x = X_E0 + 40; E.y = 0.0
        zl = 4.6
        cut('B1 sprint', 'PL', X_M0 + 110, cam.cyg(zl) + 8, zl, hc=30, auto_hc=True)
        u = U()
        D.fx('ring', 10, 'under', x=E.x + 2, y=0.5, r0=0.02 * u, r1=0.09 * u, flat=0.3, color=(255, 210, 140), width=3.0, alpha=0.9)
        D.fx('puff', 14, 'under', x=E.x + 4, y=0, kind='dust_m', vx=1.2, flip=True, scale=0.9)
        E.trail_n = 4; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.55; E.trail_step = 1
        D.fx('lines_d', 8, 'screen', ang=0, n=34, speed=420, len=800, alpha=0.45, fadein=1, fadeout=3)
        D.go(D.move(E, x=X_M0 + 48, dur=6, e='lin'))
        sfx('combat/whoosh/dash_ultra_rapide', 0.7, at=E)
        decal('cour', 'sillon', E.x, 0, (X_M0 + 48) - E.x)
        yield 6
        t = fight([
            H_(E, 'glissade_tacle', 0.0, M, p=2, ant=2, side=1, cam=camf(E, M, 11.0, label='B1 tacle', dy=3.0, hc=18)),
            H_(E, 'coup_de_pied_haut', 0.75, M, p=1, side=-1, blink=True, blink_sch='blue'),
            H_(E, 'coup_de_pied_haut', 1.25, M, p=1, side=1, blink=True, blink_sch='blue', cam=camf(E, M, 13.5, label='B1 b', roll=3)),
            H_(E, 'glissade_tacle', 1.75, M, p=2, side=-1, blink=True, blink_sch='blue'),
            H_(E, 'coup_de_pied_haut', 2.25, M, p=1, side=1, blink=True, blink_sch='blue', cam=camf(E, M, 12.0, label='B1 c', roll=-3)),
            H_(E, 'tornade', 3.0, M, p=3, side=-1, blink=True, blink_sch='blue', note='tornade : il glisse'),
        ], 0.0)
        yield from D.join(t)
        # respiration : il recopie (le noyau s'allume) ; « …Recopie. »
        show(M, E, L, K, HN)
        M.pose('menace_griffes_regard_noir'); M.face = 1 if E.x > M.x else -1
        gp(M, 24.0, push=1.05, dur=36, label='B1r GP Metallix')
        S.core_pulse(M, n=1, period=30, peak=1.0, base=0.2)
        label('RECOPIE… 100 %', 34, at=M, size=50, dy=20.0)
        sfx('tech/servos/servo_moyen_45deg', 0.4, at=M)
        sfx('puissance/electricite/arc_electrique', 0.35, f=D.f + 4, at=M)
        line('metallix', '…Recopie.')
        yield 36
        # ================== B2 : il contre à la vitesse copiée — en retard d'un coup ; les deux camps frappent
        phrase('B2 : contre à la vitesse copiée, toujours en retard')
        show(E, M, SA, L, K, A_, HN)
        M.x = 40.0; M.face = 1; M.pose('garde'); M.y = 0.0
        E.x = 92.0; E.face = -1; E.pose('neutre_profil'); E.y = 0.0; E.air = False
        pair(M, E, 12.0, label='B2 face à face')

        def proj_crater(side):
            x0 = M.x
            M.pose('recule_en_fente')

            def fl():
                for i in range(1, 11):
                    u_ = i / 10.0
                    M.x = x0 - side * 62.0 * ease(u_, 'out'); M.y = 16.0 * 4 * u_ * (1 - u_); yield 1
                M.y = 0.0
                decal('cour', 'crater', M.x, 0, 16); decal('cour', 'dirt', M.x - side * 6, 0, 14)
                D.fx('debris', 30, 'over', x=M.x, y=2, n=14, speed=0.04 * U(), ang=90 - side * 35, spread=50, pal='rock', size=0.8, g=0.004 * U())
                dust(M.x, 0, 'dust_l', layer='under', dur=22); dust(M.x - side * 10, 0, 'dust_m', vx=-side * 1.0, dur=18)
                cam.shake(40, 9)
                sfx('combat/chutes/impact_sol_lourd', 0.85, at=M, coup=3)
                sfx('puissance/debris/retombee_pierres', 0.4, f=D.f + 6, at=M)
                slide(M, -side * 22.0, 10)
            own(M, now(fl()))
            cam.follow(M, z=9.5, sp=0.3, sz=0.25, offx=-side * 12)
        t = fight([
            H_(M, 'direct_en_fente', 0.0, E, p=2, r='whiff', blink=True, blink_sch='red', dodge=dodge_to(-1)),
            H_(E, 'coup_de_pied_haut', 0.5, M, p=1),
            H_(M, 'revers_de_main_de_face', 1.0, E, p=2, r='hurt', cam=camf(M, E, 14.0, label='B2 il touche', roll=3),
               note='Metallix touche Evan'),
            H_(E, 'glissade_tacle', 1.75, M, p=2, cam=camf(E, M, 15.0, label='B2 tacle', dy=3.0, hc=18)),
            H_(M, 'uppercut', 2.25, E, p=2, r='whiff', dodge=dodge_to(1)),
            H_(E, 'coup_de_pied_haut', 2.75, M, p=2, r='block', cam=camf(E, M, 12.5, label='B2 il pare', roll=-3)),
            H_(E, 'homing_attack', 3.5, M, p=3, y=12.0, ant=6, proj=proj_crater, note='homing attack : cratère'),
        ], nextb(0.5, 8))
        S.homing_lock(M, dur=10)
        yield from D.join(t)
        yield 6
        # respiration : « T'as toujours un coup de retard. »
        show(E, M, L, K, HN)
        E.pose('pointe_du_doigt'); E.face = 1 if M.x > E.x else -1
        gp(E, 30.0, push=1.05, dur=54, label='B2r GP Evan', poses=['pointe_du_doigt'])
        line('evan', "T'as toujours un coup de retard.")
        yield 54                    # la vanne a son temps (le sous-titre reste sur le plan suivant)
        # ================== B2b : il recopie (le noyau s'allume à chaque coup) et frappe là où Evan ÉTAIT
        phrase('B2b : il recopie, un coup trop tard')
        show(E, M, SA, L, K, A_, HN)
        M.x = -40.0; M.face = 1; M.pose('garde'); M.y = 0.0; M.air = False
        E.x = 12.0; E.face = -1; E.pose('neutre_profil'); E.y = 0.0; E.air = False
        pair(M, E, 12.0, label='B2b face à face', roll=-3)
        t = fight([
            H_(E, 'coup_de_pied_haut', 0.0, M, p=1, side=1),
            H_(M, 'direct_en_fente', 0.5, E, p=2, r='whiff', dodge=dodge_to(-1), cam=camf(M, E, 14.0, label='B2b il recopie', roll=3),
               note='il frappe là où Evan était'),
            H_(E, 'coup_de_pied_haut', 1.0, M, p=1, side=-1),
            H_(M, 'coup_de_pied_frontal', 1.5, E, p=2, r='whiff', dodge=dodge_to(1), note='encore un coup de retard'),
            H_(E, 'glissade_tacle', 2.0, M, p=2, side=1, cam=camf(E, M, 15.0, label='B2b tacle', dy=3.0, hc=18)),
            H_(M, 'uppercut', 2.5, E, p=2, r='whiff', dodge=dodge_to(-1)),
            H_(E, 'coup_de_pied_haut', 3.25, M, p=3, side=-1, note='coup de pied lourd'),
        ], nextb(0.5, 8))
        yield from D.join(t)
        # ================== B3 : il retrouve le dessus une seconde (genou, direct) ; Evan projeté, rebond, homing
        phrase('B3 : Metallix frappe, Evan rebondit')
        show(E, M, SA, L, K, A_, HN)
        M.x = -60.0; M.face = 1; M.pose('garde'); M.y = 0.0; M.air = False
        E.x = 10.0; E.face = -1; E.pose('neutre_profil'); E.y = 0.0; E.air = False
        pair(M, E, 13.0, label='B3 genou')

        def proj_up(side):
            """homing vers le haut : il décolle (propulseurs) en encaissant"""
            M.pose('garde_en_vol'); M.air = True
            path(M, [(D.f, M.x, M.y), (D.f + 9, M.x - side * 14, 60.0)], e='out')
            S.thrusters(M, 40, power=1.1, size=0.34)
            sfx('tech/propulseurs/reacteur_decollage', 0.4, start=0.4, dur=0.8, fi=0.05, fo=0.3, align=False, at=M)
        t = fight([
            H_(M, 'coup_de_genou', 0.0, E, p=2, r='hurt', y=14.0, blink=True, blink_sch='red', note='genou (vitesse copiée)'),
            H_(M, 'second_direct', 0.75, E, p=3, r='hurt', proj=proj_evan, cu=False, note='direct : Evan projeté'),
            H_(E, 'homing_attack', 2.5, M, p=2, y=12.0, ant=7, frm=60, cam=camf(E, M, 11.0, label='B3 il revient', roll=3),
               note='il revient en homing'),
            H_(E, 'coup_de_pied_haut', 3.0, M, p=1),
            H_(E, 'glissade_tacle', 3.5, M, p=2),
            H_(E, 'homing_vers_le_haut', 4.25, M, p=3, y=20.0, frm=40, ant=6, proj=proj_up, cu=False, note='homing vers le haut',
               cam=camf(E, M, 9.5, label='B3 vers le haut', dy=22.0, roll=-3)),
        ], nextb(0.5, 6))
        yield from D.join(t)
        # ================== B4 : tirs du canon esquivés ; homing attacks en chaîne : Metallix est envoyé sur les toits
        phrase('B4 : tirs esquivés, homing en chaîne vers les toits')
        show(E, M, SA, L, K, A_, HN)
        M.pose('vol'); M.air = True; M.face = 1 if E.x > M.x else -1
        zc = 6.5
        cut('B4 il tire', 'PE', (M.x + E.x) / 2, cam.cyg(zc) + 22, zc, hc=36, auto_hc=True)
        cam.follow(M, E, z=zc, sp=0.25, sz=0.2, offy=14)
        S.thrusters(M, 60, power=1.0, size=0.34)
        b0 = nextb(0.5, 4)
        for j in range(3):
            fsh = F(b0 + j * 0.75)

            def shoot(fsh=fsh, j=j):
                yield from til(fsh - 4)
                M.face = 1 if E.x > M.x else -1
                M.play('tir_mitrailleuse_en_vol', fps=0, loop='once', air=True)
                M.t = 0.0; M._set()
                yield 2
                M.t = 1.0; M._set()
                lr_, lh_ = M.sh.lead_point(M.gk, M.faces, M.air)
                sx_, sy_ = M.x + M.face * lr_, M.y + lh_
                tx_ = E.x; ty_ = 4.0
                D.fx('beam', 5, 'over', x=sx_, y=sy_, ang=math.degrees(math.atan2(ty_ - sy_, tx_ - sx_)), ln=math.hypot(tx_ - sx_, ty_ - sy_),
                     w=3.0, grow=2, scheme='red', fade=3)
                sfx(pick('tech/lasers/blaster_ressort'), 0.6, at=M)
                yield 2
                ox = E.x                                         # Evan a déjà filé : l'impact au sol là où il était
                E.x = ox + (30 if j % 2 == 0 else -34)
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
        yield from til(F(b0 + 0.75) + 6)
        cut('B4 il esquive', 'PM', (E.x + M.x) / 2, cam.cyg(7.5) + 30, 7.5, hc=24, roll=3, auto_hc=True)
        cam.follow(E, M, z=7.5, sp=0.3, sz=0.2, offy=22)
        yield from til(F(b0 + 2 * 0.75) + 6)
        E.trail_n = 0
        E.pose('neutre_profil'); E.face = 1 if M.x > E.x else -1
        M.pose('garde_en_vol')

        def up2(side):
            M.pose('garde_en_vol')
            path(M, [(D.f, M.x, M.y), (D.f + 7, M.x - side * 26, M.y + 26.0)], e='out')

        def up3(side):
            M.pose('recule_en_fente')
            path(M, [(D.f, M.x, M.y), (D.f + 12, M.x - side * 120, M.y + 150.0)], e='out')
            cam.follow(M, z=5.5, sp=0.35, sz=0.2)
            E.play('boule_saut', fps=20, loop='loop', air=True)
            path(E, [(D.f, E.x, E.y), (D.f + 10, E.x - side * 30, E.y - 18.0)], e='out')
        b1 = nextb(0.5, 6)
        t = fight([
            H_(E, 'homing_vers_le_haut', 0.0, M, p=2, y=26.0, frm=44, ant=7, vpose='garde_en_vol', vafter='garde_en_vol', proj=up2,
               cam=camf(E, M, 9.0, label='B4 homing 1', dy=18.0)),
            H_(E, 'homing_attack', 0.75, M, p=2, y=lambda: M.y, frm=40, ant=5, vpose='garde_en_vol', vafter='garde_en_vol', proj=up2,
               pre=lambda: setattr(E, 'air', True), note='homing 2 (en l\'air)'),
            H_(E, 'homing_attack', 1.5, M, p=3, y=lambda: M.y, frm=40, ant=5, proj=up3, cu=False, pre=lambda: setattr(E, 'air', True),
               cam=camf(E, M, 7.5, label='B4 homing 3', dy=30.0, roll=-4), note='homing 3 : envoyé sur les toits'),
        ], b1)
        S.homing_lock(M, dur=10)
        yield from D.join(t)
        yield 4

    # ================================================================== C. LES TOITS
    def sec_C():
        phrase('C1 : les toits (il remonte la façade)')
        set_view('toits')
        show(E, M)
        AUR['pw'] = 0.55
        # plan d'établissement (lune, terrasses) : Metallix retombe sur la terrasse 2 ; Evan remonte la façade de la terrasse 1
        z = 2.7
        cut('C1 PL toits', 'PL', -300.0, cam.cyg(z) + 40, z, hc=60, kind='large')
        cam.to(52, 'lin', cx=-250.0, zmul=1.05)
        M.pose('recule_en_fente'); M.air = False; M.face = -1; M.x = -330.0; M.y = 60.0
        path(M, [(D.f, -330.0, 60.0), (D.f + 9, -140.0, 0.0)], e='in')

        def m_land():
            yield 9
            M.y = 0.0; M.pose('atterrit_accroupi')
            S.thrusters(M, 14, power=0.8, size=0.3, ang=0.0)
            slide(M, 34.0, 12)
            D.fx('sparks', 14, 'over', x=M.x, y=2, n=14, speed=0.02 * U(), scheme='fire', ang=160, spread=40, g=0.002 * U())
            sfx('combat/metal/metal_chute', 0.7, at=M, coup=2)
            sfx('puissance/metal/metal_racle', 0.5, at=M, dur=0.6, fo=0.2)
            cam.shake(20, 6)
        now(m_land())
        E.visible = True
        E.face = 1; E.x = -470.0; E.y = -120.0; E.air = True
        E.play('saute_monte', fps=14, loop='once', air=True)
        path(E, [(D.f, -470.0, -120.0), (D.f + 12, -440.0, -40.0)], e='out')

        def e_wall():
            yield 14
            dust(-432.0, -40.0, 'dust_s', dur=12)                # il rebondit sur la façade
            sfx(pick('combat/pas/saut_complet_beton'), 0.5, at=E)
            E.face = -1
            yield from D.join(leap(E, -520.0, 14, 34.0, land=True))
        now(e_wall())
        sfx(pick('combat/whoosh/whoosh_moyen'), 0.45, at=E)
        yield 34
        # C2 poursuite : sprint, saut au-dessus du vide ; la grande lame violette rate (il est en l'air)
        phrase('C2 : poursuite de toit en toit')
        M.pose('garde'); M.face = -1
        E.face = 1; E.play('sprint', fps=24, loop='loop'); E.y = 0.0; E.air = False
        zc = 5.2
        cut('C2 sprint', 'PM travelling', E.x + 60, cam.cyg(zc) + 8, zc, hc=30, auto_hc=True)
        cam.follow(E, z=zc, sp=0.45, sz=0.2, offx=50)
        E.trail_n = 4; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.5; E.trail_step = 1
        D.fx('lines_d', 10, 'screen', ang=180, n=30, speed=420, len=700, alpha=0.4, fadein=1, fadeout=3)
        D.go(D.move(E, x=-442.0, dur=5, e='lin'))
        sfx('combat/whoosh/dash_ultra_rapide', 0.6, at=E)
        yield 5
        E.trail_n = 3
        leap(E, -300.0, 14, 46.0)
        sfx(pick('combat/pas/saut_complet_beton'), 0.45, at=E)
        yield 5
        # Metallix arrive à la vitesse copiée et taille dans le vide sous lui (esquive)
        M.face = -1; M.x = -345.0; M.y = 22.0; M.air = True; M.pose('lame_horizontale')
        D.fx('streak', 5, 'over', x=-150.0, y=20.0, x2=M.x, y2=M.y, w=6, scheme='red', alpha=0.85)
        D.fx('smear', 6, 'over', x=M.x - 10, y=M.y, r=34, w=6, a0=-30, a1=40, scheme='purple', face=-1, alpha=0.8)
        sfx('combat/whoosh/whoosh_lourd', 0.7, at=M)
        sfx('puissance/electricite/arc_electrique', 0.35, at=M)
        TL['esquives'].append(dict(image=D.f, attaquant='metallix', cible='evan', coup='lame horizontale (saut)'))
        yield 4
        # en l'air, Evan se roule en boule et lui tombe dessus (homing)
        b0 = nextb(0.5, 4)

        def m_down(side):
            M.pose('recule_en_fente'); M.air = False
            path(M, [(D.f, M.x, M.y), (D.f + 6, M.x - side * 30, 0.0)], e='in')
            dust(M.x - side * 30, 0, 'dust_m', layer='under', dur=14)
        t = fight([
            H_(E, 'homing_attack', 0.0, M, p=2, frm=30, ant=4, pre=lambda: setattr(E, 'air', True), proj=m_down,
               cam=camf(E, M, 10.0, label='C2 homing', dy=14.0), note='homing en plein saut'),
        ], b0)
        yield from D.join(t)
        E.y = 0.0; E.air = False; E.pose('neutre_profil')
        # ================== C2b : il s'envole en arrière et tire ; Evan court sous les tirs et le rattrape d'un bond
        phrase('C2b : poursuite sous les tirs')
        show(E, M)
        M.face = 1; M.pose('vol'); M.air = True; M.y = M.mid
        E.face = 1; E.play('sprint', fps=24, loop='loop'); E.y = 0.0; E.air = False
        f0 = D.f
        xm0 = M.x
        path(M, [(f0, xm0, M.mid), (f0 + 36, -40.0, 58.0)], e='io')
        S.thrusters(M, 40, power=1.0, size=0.34)
        sfx('tech/propulseurs/reacteur_decollage', 0.45, start=0.3, dur=1.0, fi=0.05, fo=0.3, align=False, at=M)
        xe0 = E.x
        path(E, [(f0, xe0, 0.0), (f0 + 34, -160.0, 0.0)])
        E.trail_n = 4; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.5; E.trail_step = 1
        zc = 4.8
        cut('C2b poursuite', 'PE', (xe0 + xm0) / 2 + 40, cam.cyg(zc) + 24, zc, hc=34, auto_hc=True)
        cam.follow(E, M, z=zc, sp=0.3, sz=0.2, offy=16)
        D.fx('lines_d', 14, 'screen', ang=180, n=26, speed=380, len=600, alpha=0.35, fadein=2, fadeout=4)
        tir(f0 + 9, lambda: E.x - 14.0, 'toits')
        tir(f0 + 21, lambda: E.x - 12.0, 'toits')
        yield 16
        cut('C2b il court', 'PM contre-plongée', E.x + 20, cam.cyg(9.0) + 12, 9.0, hc=12, roll=3, auto_hc=True)
        cam.follow(E, z=9.0, sp=0.5, sz=0.2, offx=24, offy=10)
        line_at(D.f + 2, 'evan', 'Tu vises comme une merde !')
        yield 16
        E.trail_n = 0
        t = fight([
            H_(E, 'homing_attack', 0.0, M, p=2, y=lambda: M.y, frm=110, ant=8, pre=lambda: setattr(E, 'air', True),
               cam=camf(E, M, 7.5, label='C2b homing', dy=26.0), vpose='garde_en_vol',
               proj=lambda side: path(M, [(D.f, M.x, M.y), (D.f + 9, M.x - side * 24, 0.0)], e='in'), note='homing : il le rattrape en l\'air'),
        ], nextb(0.5, 8))
        S.homing_lock(M, dur=10)
        yield from D.join(t)
        M.air = False; M.y = 0.0; M.pose('atterrit_accroupi')
        dust(M.x, 0, 'dust_m', layer='under', dur=14)
        sfx('combat/metal/metal_chute', 0.6, at=M, coup=2)
        E.play('boule_saut', fps=20, loop='loop', air=True)
        path(E, [(D.f, E.x, E.y), (D.f + 6, E.x - 14, E.mid)], e='out')
        yield 6
        # ================== C3 : échange aux sabres sur la terrasse (les deux camps)
        phrase('C3 : sabres contre vitesse')
        M.x = -60.0; M.y = 0.0; M.air = False; M.face = -1; M.pose('garde')
        E.x = -120.0; E.y = 0.0; E.air = False; E.face = 1; E.pose('neutre_profil')
        pair(M, E, 12.0, label='C3 sabres')
        t = fight([
            H_(M, 'coup_de_sabres', 0.0, E, p=2, r='hurt', blink=True, blink_sch='red', scheme='purple', y=14.0, note='sabres violets'),
            H_(E, 'coup_de_pied_haut', 0.75, M, p=1, blink=True, blink_sch='blue', side=1),
            H_(E, 'coup_de_pied_haut', 1.25, M, p=1, blink=True, blink_sch='blue', side=-1, cam=camf(E, M, 14.0, label='C3 b', roll=3)),
            H_(M, 'coup_de_sabres', 1.75, E, p=2, r='whiff', scheme='purple', y=14.0, dodge=dodge_to(1)),
            H_(E, 'glissade_tacle', 2.25, M, p=2, cam=camf(E, M, 15.0, label='C3 tacle', dy=3.0, hc=18)),
            H_(E, 'tornade', 3.0, M, p=3, note='tornade : il glisse au bord du toit'),
        ], nextb(0.5, 6))
        yield from D.join(t)
        # respiration : « Copie ça, grille-pain ! »
        show(E, M)
        E.pose('pointe_du_doigt_dynamique'); E.face = 1 if M.x > E.x else -1
        gp(E, 30.0, push=1.05, dur=56, label='Cr GP Evan', poses=['pointe_du_doigt_dynamique'])
        line('evan', 'Copie ça, grille-pain !')
        yield 56
        # ================== C3b : il reprend le dessus une seconde (la copie le rattrape), puis il reprend du retard
        phrase('C3b : la copie le rattrape une seconde')
        show(E, M)
        M.x = 110.0; M.face = -1; M.pose('garde'); M.y = 0.0; M.air = False
        E.x = 58.0; E.face = 1; E.pose('neutre_profil'); E.y = 0.0; E.air = False
        pair(M, E, 12.0, label='C3b face à face', roll=-3)
        S.core(M, 0.9, 10)
        line('metallix', 'Copié. Trop lent, proprio.')
        b0 = nextb(0.5, 10)
        t = fight([
            H_(M, 'coup_de_pied_frontal', 0.0, E, p=2, r='hurt', blink=True, blink_sch='red', note='la copie le rattrape'),
            H_(M, 'second_direct', 0.5, E, p=1, r='hurt', cam=camf(M, E, 14.0, label='C3b direct', roll=3)),
            H_(M, 'uppercut', 1.0, E, p=3, r='hurt', proj=proj_evan, note='uppercut : Evan projeté'),
            H_(M, 'coup_de_sabres', 3.0, E, p=2, r='whiff', scheme='purple', y=14.0, blink=True, blink_sch='red', dodge=dodge_to(-1),
               cam=camf(M, E, 11.0, label='C3b il rate'), note='il arrive là où Evan était'),
            H_(E, 'coup_de_pied_haut', 3.5, M, p=1, side=-1),
            H_(E, 'coup_de_pied_haut', 4.0, M, p=1, side=1, blink=True, blink_sch='blue', cam=camf(E, M, 13.0, label='C3b b', roll=4)),
            H_(E, 'homing_attack', 4.75, M, p=3, y=12.0, side=1, note='homing : retour au retard'),
        ], b0)
        line_at(F(b0 + 1.0) + 14, 'evan', 'Ta gueule, boîte de conserve !')
        yield from D.join(t)
        # ================== C4 : la grande lame violette ; spin dash ; LA LAME SE BRISE
        phrase('C4 : la lame se brise')
        show(E, M)
        M.x = 60.0; M.face = -1; M.air = True; M.y = 26.0; M.pose('lame_plongeante')
        E.x = -70.0; E.face = 1; E.y = 0.0; E.air = False
        zb = 7.0
        cut('C4 la lame', 'PM', -5.0, cam.cyg(zb) + 14, zb, hc=30, auto_hc=True)
        cam.to(26, 'in', zmul=1.10)
        S.thrusters(M, 52, power=0.8, size=0.3)
        D.fx('orb', 26, 'under', x=M.x - 10, y=M.y, r=26, scheme='purple', alpha=0.45)
        line('metallix', 'Assez joué.', delay=6)       # la vanne d'Evan a eu le temps d'être lue
        yield 12
        sfx('puissance/charge/montee_puissance', 0.5, dur=0.6, fo=0.2)
        sfx('puissance/electricite/bourdonnement_ht', 0.4, at=M, dur=0.9, fo=0.2)
        E.play('spin_dash_boule_etiree', fps=24, loop='loop', air=True); E.y = E.mid * 0.6
        for k_ in range(0, 12, 3): D.fx('puff', 10, 'under', x=E.x - 6, y=0, kind='dust_s', vx=-1.0, delay=k_, scale=0.5)
        sfx('puissance/charge/montee_puissance', 0.35, f=D.f + 2, dur=0.4, fo=0.1)
        yield 12
        # la boule part vers la lame : contact au pixel (boule contre le croissant)
        x_far = E.x
        E.play('boule_saut', fps=20, loop='loop', air=True); E.y = 18.0
        E.x = M.x - 80.0
        while gap_px(E, M) < 3 and E.x < M.x - 2: E.x += 0.25
        x_touch = E.x + 2.5; E.x = x_far                  # la boule frotte CONTRE la lame (léger recouvrement)
        path(E, [(D.f, x_far, E.mid * 0.6), (D.f + 4, x_touch, 18.0)], e='in')
        E.trail_n = 3; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.5
        sfx('combat/whoosh/dash_ultra_rapide', 0.6, at=E)
        yield 4
        record(E, M, 'spin_dash', 2, 'block', -1, 'boule contre la lame', kind='frottement')
        cut('C4 frottement', 'GP x2', (x_touch + M.x) / 2, 24.0, 11.0, hc=20)
        cam.to(14, 'lin', zmul=1.06)
        cam.shake(45, 8)
        sfx('combat/parades/parade_lourde', 0.8, at=M, coup=3)
        sfx('puissance/metal/metal_crissement', 0.6, at=M, dur=0.5, fo=0.15)

        def grind():
            for i in range(14):
                M.x += 0.35; E.x = x_touch + 0.35 * (i + 1)
                hx_ = E.x + 6; hy_ = 20.0
                D.fx('sparks', 6, 'over', x=hx_, y=hy_, n=5, speed=0.03 * U(), scheme='purple' if i % 2 else 'gold', ang=60, spread=60,
                     g=0.003 * U())
                if i % 2 == 0: cam.shake(10, 3)
                yield 1
        now(grind(), 'fx')
        yield 14
        # LA LAME SE BRISE
        hx_, hy_ = E.x + 8, 20.0
        record(E, M, 'spin_dash', 3, 'hurt', -1, 'la lame violette se brise', kind='frottement')
        M.pose('garde_en_vol')
        D.fx('s13_eclats', 30, 'over', x=hx_ + 12, y=hy_ + 4, n=26, ang=15, spread=55, speed=3.2, g=0.16, size=3.4, floor=0.0)
        hitfx(M, hx_, hy_, 3, 'purple', 0)
        tint(M, SEQ[3]); S.core_blip(M, dur=8, peak=1.0)
        white(1)
        freeze(7)
        label('LAME : DÉTRUITE', 40, at=M, size=54, dy=10.0)
        sfx('puissance/verre/verre_brise', 0.9, at=M, coup=3)
        sfx('puissance/metal/metal_fracas', 0.7, at=M, coup=3)
        for nm, vol in snd_for(E, M, 3, 'hurt'): sfx(nm, vol, at=M, coup=3)
        sfx('puissance/verre/eclats_retombent', 0.5, f=D.f + 10)
        yield 8
        cut('C4 éclats', 'PM', M.x, cam.cyg(9.0) + 16, 9.0, hc=30, auto_hc=True)
        cam.follow(M, E, z=9.0, sp=0.3, sz=0.2, offy=10)
        M.air = True
        path(M, [(D.f, M.x, M.y), (D.f + 8, M.x + 30, 0.0)], e='in')
        E.play('boule_saut', fps=20, loop='loop', air=True)
        path(E, [(D.f, E.x, E.y), (D.f + 8, E.x - 10, E.mid)], e='out')
        yield 8
        M.air = False; M.y = 0.0; M.pose('recule_en_fente')
        dust(M.x, 0, 'dust_m', layer='under', dur=12)
        E.air = False; E.y = 0.0; E.pose('neutre_profil'); E.face = 1
        t = fight([
            H_(E, 'coup_de_pied_haut', 0.0, M, p=1, blink=True, blink_sch='blue', side=-1),
            H_(E, 'glissade_tacle', 0.5, M, p=3, cam=camf(E, M, 13.0, label='C4 tacle', dy=3.0, hc=18), note='tacle lourd : il conclut'),
        ], nextb(0.5, 4))
        yield from D.join(t)
        # ================== C5 : la rafale la plus rapide ; l'armure se cabosse ; « NOYAU : SURCHAUFFE »
        phrase('C5 : la rafale la plus rapide, surchauffe')
        show(E, M)
        M.x = 60.0; M.y = 0.0; M.air = False; M.face = -1; M.pose('recule_en_fente')
        E.x = 10.0; E.face = 1; E.pose('neutre_profil'); E.y = 0.0; E.air = False
        pair(E, M, 11.0, label='C5 rafale', roll=4)
        sides = [1, -1, 1, -1, 1, -1]
        mvs = ['coup_de_pied_haut', 'coup_de_pied_haut', 'glissade_tacle', 'coup_de_pied_haut', 'coup_de_pied_haut', 'glissade_tacle']
        steps = []
        for j in range(6):
            kw_ = dict(dist=4.0) if j < 5 else dict(note='tacle lourd : il conclut la rafale')
            steps.append(H_(E, mvs[j], j * 0.5 + (0.25 if j == 5 else 0.0), M, p=3 if j == 5 else 2 if j == 2 else 1, side=sides[j],
                            blink=True, blink_sch='blue',
                            cam=(camf(E, M, 11.0 + (j % 3) * 2.0, label=f'C5 rafale {j + 1}', roll=(-4 if j % 2 else 4))
                                 if j in (2, 4) else None), **kw_))
        t = fight(steps, nextb(0.5, 4))
        yield from D.join(t)
        # insert : le noyau grésille à force de recopier
        cxc, cyc = core_pt()
        z = 44.0
        cut('C5 noyau', 'TGP torse', cxc, cyc + 0.5, z, hc=14)
        cam.to(32, 'lin', zmul=1.08)
        M.pose('endommage_etincelles'); M.face = -1
        S.core(M, 1.0, 4)
        sparks_core(32, every=3, k=1.2)
        emitter(32, 5, lambda i: cam.shake(5 + i * 0.2, 5))
        S.scan(32, tint=0.35, msg=dict(text='NOYAU : SURCHAUFFE', mode='glitch', size=96, y=0.74, plate=True), glitch_at=(6, 14, 22),
               visor=True, wave=False, gauge=False, radar=False, max_s=1.2)
        sfx('puissance/electricite/court_circuit', 0.6, at=M)
        sfx('tech/alarmes/alarme_piezo', 0.25, dur=1.0, fo=0.3)
        sfx('tech/glitch/interference_hf', 0.35, dur=1.0, fi=0.02, fo=0.2)
        yield 32
        # ================== C5b : il frappe dans le vide, la copie arrive trop tard ; Evan cogne
        phrase('C5b : la copie arrive trop tard')
        show(E, M)
        M.x = 92.0; M.face = -1; M.pose('garde'); M.y = 0.0; M.air = False
        E.x = 40.0; E.face = 1; E.pose('neutre_profil'); E.y = 0.0; E.air = False
        pair(M, E, 12.5, label='C5b face à face', roll=3)
        sparks_core(50, every=4, k=0.7)
        t = fight([
            H_(M, 'revers_de_main_de_face', 0.0, E, p=2, r='whiff', dodge=dodge_to(1), note='la copie arrive trop tard'),
            H_(E, 'coup_de_pied_haut', 0.5, M, p=2, side=1, cam=camf(E, M, 15.0, label='C5b contre', roll=-4)),
            H_(E, 'glissade_tacle', 1.0, M, p=2, side=-1, blink=True, blink_sch='blue'),
        ], nextb(0.5, 6))
        yield from D.join(t)
        # coup final : charge, homing attack, il traverse le vide et s'écrase sur la terrasse d'en face
        phrase('C5 : homing attack finale')
        show(E, M)
        M.pose('endommage_etincelles'); M.x = 120.0; M.face = -1; M.y = 0.0
        E.x = 20.0; E.face = 1; E.pose('neutre_profil'); E.y = 0.0
        zf = 8.0
        cut('C5 charge', 'PM', 70.0, cam.cyg(zf) + 10, zf, hc=26, auto_hc=True)
        cam.to(22, 'in', zmul=1.15)
        D.fx('shade', 22, 'under', y0=0.0, y1=1.0, amt=0.45, color=(20, 8, 12), fadein=6, fadeout=2)
        AUR['pw'] = 1.3
        S.homing_lock(M, dur=22, snd=None)
        sfx('tech/bips/gache_electrique', 0.3, at=M, dur=0.3, fo=0.1)
        E.play('boule_saut', fps=12, loop='loop', air=True)
        path(E, [(D.f, E.x, 0.0), (D.f + 10, E.x - 6, 22.0)], e='out')
        sfx('puissance/charge/charge_longue', 0.6, dur=0.8, fo=0.2)
        sparks_core(60, every=4, k=0.8)
        yield 10

        def proj_final(side):
            x0 = M.x; y0_ = M.y
            M.pose('recule_en_fente'); M.air = True
            x1 = 430.0

            def fl():
                for i in range(1, 15):
                    u_ = i / 14.0
                    M.x = x0 + (x1 - x0) * ease(u_, 'out'); M.y = 10.0 + 26.0 * 4 * u_ * (1 - u_) - 10.0 * u_
                    if i % 2 == 0: D.fx('puff', 14, 'under', x=M.x - 6, y=M.y + 6, kind='smoke_m', scale=0.5, alpha=0.6)
                    yield 1
                M.y = 0.0; M.air = False; M.pose('atterrit_accroupi')
                decal('toits', 'crater', M.x, 0, 22); decal('toits', 'crack', M.x + 6, 0, 26)
                D.fx('ring', 14, 'under', x=M.x, y=1, r0=4, r1=70, flat=0.3, color=(235, 240, 255), width=3.0, alpha=0.85)
                D.fx('debris', 40, 'over', x=M.x, y=4, n=26, speed=0.05 * U(), ang=90, spread=80, pal='rock', size=0.9, g=0.005 * U())
                for s_ in (-1, 1):
                    dust(M.x + s_ * 10, 0, 'dust_xl', vx=s_ * 1.3, layer='over', dur=30)
                    dust(M.x + s_ * 26, 0, 'dust_l', vx=s_ * 1.0, layer='under', dur=26)
                cam.shake(80, 12)
                sfx('combat/chutes/impact_sol_lourd', 0.95, at=M, coup=4)
                sfx('puissance/explosions/explosion_debris', 0.7, at=M, coup=4)
                sfx('puissance/debris/retombee_pierres', 0.5, f=D.f + 10, at=M)
                slide(M, 30.0, 14)
            own(M, now(fl()))
            cam.follow(M, z=6.0, sp=0.3, sz=0.15, offx=-30, offy=10)
            sfx(pick('combat/whoosh/whoosh_lourd'), 0.6, at=M)
            E.play('boule_saut', fps=20, loop='loop', air=True)
        t = fight([
            H_(E, 'homing_attack', 0.0, M, p=4, y=14.0, frm=50, ant=12, e='in3', nb=True, big=1.1, proj=proj_final, back=False, push=False,
               side=-1, note='homing finale : il traverse le vide, cratère'),
        ], nextb(0.5, 10))
        yield from D.join(t)
        yield 34
        # C6 : Evan franchit le vide ; Metallix à genoux dans le cratère, le noyau qui crache ; « C'est pour Darky. »
        phrase('C6 : « C\'est pour Darky. »')
        show(E, M)
        E.x = 220.0; E.y = E.mid; E.air = True; E.face = 1
        leap(E, 330.0, 10, 18.0)
        sparks_core(150, every=5, k=0.8)
        M.face = -1
        yield 12
        show(EA, M)
        AUR['a'] = EA; AUR['pw'] = 1.0
        EA.x = 330.0; EA.face = 1; EA.pose('colere_poing'); EA.y = 0.0; EA.d = 0.0
        tC6 = "C'est pour Darky."
        gp(EA, 30.0, push=1.05, dur=LD(tC6), label='C6 GP Evan')
        sfx('puissance/charge/aura', 0.5, at=EA)
        yield line('evan', tC6)

    # ================================================================== D. LES CAGES
    def sec_D():
        phrase('D1 : il lève la main')
        show(E, M)
        AUR['a'] = E; AUR['pw'] = 0.75
        M.x = 470.0; M.face = -1; M.y = 0.0; M.air = False
        frames_at(M, 'leve_la_main', [(D.f, 0), (D.f + 14, 1)])
        E.x = 300.0; E.face = 1; E.play('sprint', fps=24, loop='loop'); E.y = 0.0
        E.trail_n = 3; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.5
        zp = 6.0
        cut('D1 il fonce', 'PM', 400.0, cam.cyg(zp) + 10, zp, hc=30, auto_hc=True)
        D.go(D.move(E, x=360.0, dur=10, e='lin'))
        sfx('combat/whoosh/dash_ultra_rapide', 0.6, at=E)
        sparks_core(100, every=5, k=0.6)
        yield 10
        gp(M, 26.0, push=1.05, dur=16, label='D1 GP la main')
        S.eyes(M, 1.0, 4, streak=0.6)
        for (ex, ey) in M.sh.eye_points(M.gk, M.faces, M.air):
            D.fx('flare', 10, 'over', x=M.x + M.face * ex, y=M.y + ey, size=70, scheme='red')
        sfx('tech/servos/servo_moyen_45deg', 0.5, at=M)
        yield 16
        # D2-D4 : les cages claquent (la musique coupe net)
        phrase('D2 : les cages')
        set_view('cour')
        D.kit['f_cage'] = D.f
        for (a, key, pose_c, zc) in ((A_, 'ashura', 'surprise', 18.0), (L, 'luna', None, 18.0), (SA, 'sasaki', 'se_protege_peur', 18.0)):
            show(a, *(b for b in GANG if b is not a))
            CAGE_T0[key] = D.f
            hv = a.sh.stand_h
            cut(f'D2 cage {key}', 'PM', a.x, cam.cyg(zc) + hv * 0.35 + 6, zc, hc=24)
            d0 = a.d; TRICHE[a] = d0; a.d = 0.0
            cam.to(18, 'lin', zmul=1.04)
            if key == 'luna':
                L.face = 1; frames_at(L, 'accroupie_tete_rentree', [(D.f + 3, 0), (D.f + 6, 1), (D.f + 10, 2)])
            else:
                a.pose(pose_c)
            CAGES.extend(cage(a, cnt_off=D.f - CAGE_T0['ashura']))
            # la cage est à la profondeur 0 pendant le plan serré (triche annulée à la coupe suivante)
            for e in CAGES[-2:]: e['p']['d'] = 0.0
            TL['cages'].append(dict(image=D.f + 3, qui=key, texte='BANNISSEMENT DANS 10'))

            def slam(a=a):
                yield 3
                cam.shake(50, 9)
                D.fx('ring', 12, 'under', x=a.x, y=0.5, r0=3, r1=a.sh.stand_h * 1.2, flat=0.3, color=(60, 60, 255), width=3.0, alpha=0.9)
                D.fx('sparks', 12, 'over', x=a.x, y=a.sh.stand_h * 1.3, n=16, speed=0.02 * U(), scheme='red', ang=-90, spread=120, g=0.002 * U())
                dust(a.x, 0, 'dust_m', layer='under', dur=14)
            now(slam(), 'fx')
            sfx('combat/metal/metal_clang_fonte', 0.95, f=D.f + 3, at=a, coup=3)
            sfx('puissance/electricite/arc_electrique', 0.5, f=D.f + 3, at=a)
            sfx('tech/lasers/bourdonnement_transfo', 0.25, f=D.f + 3, dur=0.9, fo=0.3)
            if key == 'sasaki': sfx('voix/sasaki/sasaki_wah', 0.6, f=D.f + 4, at=a)
            if key == 'luna': sfx('voix/combat_femmes/douleur_femme', 0.45, f=D.f + 4, at=a)
            yield 18
        # D5 : deux cages essaient de se fermer sur Erzo et Hanane… et glitchent
        phrase('D5 : CIBLE INTROUVABLE')
        show(*GANG)
        K.pose('groggy'); HN.pose('leve_la_tete'); HN.face = 1
        for j, (a, dy_, nm) in enumerate(((K, 4.0, 'erzo'), (HN, 10.0, 'hanane'))):
            hv = a.sh.stand_h
            zc = 13.0
            cut(f'D5 cage {nm}', 'PM', a.x, cam.cyg(zc) + hv * 0.4 + 6, zc, hc=24)
            TRICHE[a] = a.d; a.d = 0.0
            cam.to(26, 'lin', zmul=1.04)
            for e in cage(a, mode='glitch', dur=36, lab_dy=dy_):
                e['keep'] = False; e['p']['d'] = 0.0; e['p']['lab_size'] = 92
            TL['cages'].append(dict(image=D.f + 3, qui=nm, texte='CIBLE INTROUVABLE'))
            sfx('combat/metal/metal_choc', 0.7, f=D.f + 3, coup=2)
            sfx('tech/glitch/interference_hf', 0.5, f=D.f + 4, dur=0.8, fi=0.02, fo=0.3)
            sfx('tech/bips/erreur_buzz_jeu' if j == 0 else 'tech/bips/erreur_instrument', 0.4, f=D.f + 8)

            def gl():
                yield 7
                D.glitch(dur=2, amt=0.55)
            now(gl(), 'fx')
            yield 26
        # D6 : « Négligeables. »
        cages_off()
        set_view('toits')
        show(M, E)
        M.pose('leve_la_main', k=1); M.face = -1
        tD6 = 'Négligeables.'
        gp(M, 26.0, push=1.04, dur=LD(tD6), label='D6 GP Metallix')
        sparks_core(LD(tD6), every=6, k=0.6)
        sfx('tech/lasers/bourdonnement_transfo', 0.2, dur=1.4, fo=0.4)
        yield line('metallix', tD6)
        # D7 : Evan s'arrête net
        phrase('D7 : il s\'arrête net')
        show(E, M)
        E.x = 362.0; E.face = 1; E.pose('sursaut'); E.y = 0.0; E.air = False
        AUR['pw'] = 0.6
        zs = 8.0
        cut('D7 il s\'arrête', 'PM', 410.0, cam.cyg(zs) + 10, zs, hc=28, auto_hc=True)
        S.dusty(E, 10, every=2, k='skid', back=-4)
        D.go(D.move(E, dx=14.0, dur=8, e='out3'))
        decal('toits', 'sillon', E.x, 0, 14)
        sfx(pick('combat/chutes/glissade_pierre'), 0.55, at=E, dur=0.5, fo=0.2)
        f_pause = D.f + 4
        D.kit['f_pause'] = f_pause
        TL['etat']['compte_fige'] = 10 - max(0, f_pause - CAGE_T0['ashura'] - 3) // 30
        yield 30
        # D8 : « Un proprio, ça se bannit pas. » / insert sur les cages (compte figé) : « Ça se convainc. »
        show(M, E)
        M.pose('leve_la_main', k=1)
        tD8 = 'Un proprio, ça se bannit pas.'
        gp(M, 26.0, push=1.05, dur=LD(tD8), label='D8 GP Metallix')
        sfx('ambiance/coeur/battement_coeur_lent', 0.5, f=D.f + 10, dur=6.5, fo=1.0)
        yield line('metallix', tD8)
        set_view('cour')
        show(*GANG)
        L.pose('accroupie_tete_rentree', k=2)
        zg = 11.0
        cut('D8 insert cages', 'PM', 566.0, cam.cyg(zg) + 16, zg, hc=30)
        tD8b = 'Ça se convainc.'
        cam.to(LD(tD8b), 'lin', zmul=1.04)
        cages_on(pause=f_pause)
        TL['cages'].append(dict(image=D.f, qui='tous', texte='compte figé (il clignote)'))
        yield line('metallix', tD8b)
        cages_off()
        # D9 : « Tu peux me frapper. »
        set_view('toits')
        show(M, E)
        M.pose('main_tendue_tete_basse'); M.face = -1
        tD9 = 'Tu peux me frapper.'
        gp(M, 26.0, push=1.05, dur=LD(tD9), label='D9 GP Metallix')
        yield line('metallix', tD9)
        # D10 : très gros plan Evan, le poing qui tremble, l'aura qui retombe : « Ou les garder. Pas les deux. »
        show(EA, M)
        AUR['a'] = EA
        EA.x = E.x; EA.face = 1; EA.pose('colere_poing'); EA.y = 0.0; EA.d = 0.0
        tD10 = 'Ou les garder. Pas les deux.'
        n10 = LD(tD10) + 18                     # la réplique, puis le silence : il ne bouge plus
        gp(EA, 44.0, push=1.04, dur=n10, label='D10 TGP Evan', tete=0.06, taille=1.6)
        line('metallix', tD10)
        EA.jit = 0.8

        def fall():
            for i in range(n10):
                AUR['pw'] = 0.9 - 0.6 * ease(i / (n10 - 1.0), 'io')
                EA.jit = 0.7
                yield 1
        now(fall(), 'fx')
        sfx('ambiance/coeur/battement_coeur_unique', 0.7, f=D.f + n10 - 22)
        yield n10
        D.mark('fin')
        yield D.N

    def main():
        now(aura_task(), 'fx')
        yield from sec_A()
        yield from sec_B()
        yield from sec_C()
        yield from sec_D()

    D.run(main())
    return D


def construire():
    D = build(2700)
    fin = D.marks.get('fin', D.N)
    D = build(fin)
    fc = D.kit.get('f_cage', D.N - 300)
    kit.musique(D, MUSIC, debut_s=MO, db=0.0, fondu_in=0.6, fondu_out=0.04,
                cles=[(0, -60.0), (F_MUS, -60.0), (F_MUS + 18, -7.0), (F_DROP - 40, -7.0), (F_DROP - 2, -3.0), (F_DROP, 0.0),
                      (fc + 2, 0.0), (fc + 3, -60.0)],   # entre sur le cri de rage ; coupée net au claquement
                credit='« Vilified » par Matthew Pablo (www.matthewpablo.com) — CC-BY 3.0, OpenGameArt')
    verif_contacts(D)
    rythme(D)
    return D


def verif_contacts(D):
    """contrôle a posteriori : recouvrement des masques attaquant / cible sur l'image ENREGISTRÉE de chaque contact"""
    import cv2
    acts = {a.char: a for a in D.actors}

    def wm(e):
        a = acts[e['sheet']]; fr = a.sh.frame(e['gk'], e['faces'], e['air']); k = a.sh.scale; m = fr.mask()
        if e['face'] < 0: m = m[:, ::-1]; x0 = e['x'] - (fr.w - fr.ax) * k
        else: x0 = e['x'] - fr.ax * k
        m = cv2.resize(m.astype(np.uint8), (max(1, int(round(fr.w * k))), max(1, int(round(fr.h * k)))), interpolation=cv2.INTER_NEAREST) > 0
        return m, int(round(x0)), int(round(e['y'] + fr.ay * k))
    bad = []
    for i in D.kit['tl']['impacts']:
        if i.get('type') != 'coup': continue
        fr_ = D.frames[i['image']]
        ents = {e['sheet']: e for e in fr_['actors'] if e.get('sheet') in (i['attaquant'], i['cible'])}
        if len(ents) < 2: bad.append((i['image'], 'absent')); continue
        (ma, xa, ya), (mv, xv, yv) = wm(ents[i['attaquant']]), wm(ents[i['cible']])
        x0, x1 = max(xa, xv), min(xa + ma.shape[1], xv + mv.shape[1])
        y0, y1 = min(ya, yv), max(ya - ma.shape[0], yv - mv.shape[0])
        n = 0
        if x1 > x0 and y0 > y1:
            sa = ma[ya - y0: ya - y1, x0 - xa: x1 - xa]; sv = mv[yv - y0: yv - y1, x0 - xv: x1 - xv]
            n = int((sa & sv).sum())
        i['contact_px_image'] = n
        if n < 1: bad.append((i['image'], i['attaquant'], i['coup'], n))
    print('  CONTACTS VÉRIFIÉS sur les images :', 'tous OK' if not bad else bad)
    for b in bad: kit.avertir(D, f'[contact image] {b}')


def rythme(D):
    """mesures : contacts / s (scène et temps de combat), coupes / min, temps de parole"""
    tl = D.kit['tl']
    imp = [i for i in tl['impacts'] if i.get('type') in ('coup', 'tir', 'multi', 'frottement')]
    cuts = [c for c in tl['coupes'] if 0 < c['image'] < D.N]
    dur = D.N / FPS
    reps = tl['repliques']
    talk = sum(r['duree_images'] for r in reps) / FPS
    ph = tl['phrases'] + [dict(image=D.N, nom='fin')]
    combat_f = 0
    for p_, q_ in zip(ph[:-1], ph[1:]):
        ii = [i['image'] for i in imp if p_['image'] <= i['image'] < q_['image']]
        if ii: combat_f += min(q_['image'], max(ii) + 30) - min(ii) + 15
    fight_cuts = [c for c in cuts if F_DROP - 10 <= c['image'] <= (D.kit.get('f_cage', D.N))]
    fight_s = (D.kit.get('f_cage', D.N) - F_DROP + 10) / FPS
    gaps = sorted(np.diff(sorted({c['image'] for c in cuts})).tolist()) if len(cuts) > 2 else []
    tl['rythme'] = dict(duree_s=round(D.N / FPS, 2), contacts=len(imp), contacts_par_s=round(len(imp) / dur, 2),
                        temps_de_combat_s=round(combat_f / FPS, 1), contacts_par_s_combat=round(len(imp) / max(1, combat_f / FPS), 2),
                        contacts_par_s_partie_combat=round(len(imp) / fight_s, 2),
                        coupes=len(cuts), coupes_par_min=round(len(cuts) / (dur / 60.0), 1),
                        coupes_par_min_combat=round(len(fight_cuts) / (fight_s / 60.0), 1),
                        plan_median_s=round(float(np.median(gaps)) / FPS, 2) if gaps else None,
                        repliques=len(reps), temps_de_parole_s=round(talk, 1), esquives=len(tl['esquives']),
                        images_blanches=len(tl['images_blanches']), images_nb=len(tl['images_nb']))
    print('  RYTHME', tl['rythme'])


if __name__ == '__main__':
    kit.run(construire, NOM, fondu=(0, 0), titre='Scène 13 — Seul')
