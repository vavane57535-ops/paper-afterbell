"""SCÈNE D'ESSAI « Frappez-moi » (fin de la scène 6) — 25 plans de story/scene_essai.md, 56 s.

  python3 -I scenes/essai.py            construit out/essai/essai.pk, mixe le son, rend out/essai/essai.mp4
  python3 -I scenes/essai.py build      construction + timeline seulement (rapide)
  python3 -I scenes/essai.py mix        construction + mixage (out/essai/essai_mix.wav)
  python3 -I scenes/essai.py png 306 750 …   images de contrôle pleine taille (out/essai/controle/)

Une scène = du code : le Director simule le film image par image, chaque image est une fonction de sa liste
d'affichage. Musique : « Space Boss Battle Theme (Orbital Colossus) », Matthew Pablo (CC-BY 3.0), un seul passage
continu du morceau, décalé de MO secondes pour que :
  - la relance (début de la mesure 17 du morceau, 23,457 s) tombe sur la coupe du plan 11 (image 536) ;
  - les impacts des plans 6, 13, 15, 20 tombent sur des accents mesurés (carte : out/essai/orbital_colossus.beats.json) ;
  - la coupe au noir du plan 25 tombe sur l'accent de 60,604 s du morceau (image 1650 = 55,000 s).
Sons : uniquement des fichiers de assets/sfx/*/ listés dans un catalog.json + petites voix du pack.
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

OUT = os.path.join(paths.OUT, 'essai')
WORK = os.path.join(ROOT, 'work', 'essai')
MUSIC = os.path.join(ROOT, 'assets', 'music', 'libres', '05_bataille_epique', 'orbital_colossus_space_boss_battle.mp3')
N = 1680                      # 56 s : 55 s d'images + 1 s de carton
F_NOIR = 1650                 # coupe au noir (accent de la musique)
# --- carte des temps du morceau (mesurée : out/essai/orbital_colossus.beats.json) ---
BPM = 163.98
PER = 60.0 / BPM              # 0,3659 s
PH = 0.040                    # premier temps (s) ; temps forts (1er temps de la mesure) = temps k ≡ 0 (mod 4)
MO = 5.604                    # début du passage utilisé (s dans le morceau) : image f <-> morceau MO + f/30


def tf(track_s):
    """seconde du morceau -> image du film"""
    return (track_s - MO) * FPS


# ------------------------------------------------------------------------------------------- découpage
# (n°, image de début, image de fin, valeur, décor, résumé caméra) — n° = plan du découpage (story/scene_essai.md) ;
# les coupes internes (9a/9b, 12a/12b, 13a-c, 15a-c, 20a-d, 25a-d) sont notées dans TL['coupes'].
PLANS = [
    (1, 0, 90, 'PL', 'cour', "travelling de la bande (à gauche) jusqu'à Metallix au centre, légère avancée"),
    (2, 90, 150, 'TGP', 'cour', 'avancée lente (+3 %)'),
    (3, 150, 210, 'GP', 'cour', 'fixe, petit recul (-2 %), Erzo au tiers gauche'),
    (4, 210, 252, 'Insert scanner', 'cour', 'zoom numérique en deux paliers'),
    (5, 252, 302, 'PM', 'cour', 'travelling latéral rapide gauche -> droite avec Erzo'),
    (6, 302, 339, 'PR de profil', 'cour', "fixe, zoom brusque +12 % sur l'impact, relâche, puis lente poussée"),
    (7, 339, 375, 'Insert scanner (torse, en couleurs)', 'cour', "fixe, l'image saute 3 fois"),
    (8, 375, 403, 'PM à deux', 'cour', 'fixe, puis recul x0,6 et panoramique qui suit Erzo ; coupe pendant le mouvement'),
    (9, 403, 469, 'PL puis PM', 'cour', "9a suit le vol d'Erzo ; 9b PM sur le pilier qui plie"),
    (10, 469, 536, 'GP', 'cour', 'fixe, Erzo au tiers droit (ses jambes partent à droite), le sous-titre à gauche'),
    (11, 536, 596, 'TGP', 'cour', 'avancée rapide (+6 %), Evan au tiers gauche'),
    (12, 596, 634, 'TGP puis PM', 'cour', '12a TGP des chaussures ; 12b PM au ras du sol qui court avec lui (coupe dans le mouvement)'),
    (13, 634, 678, 'PM, GP, TGP', 'cour', 'trois coups, trois plans : coupe x2 + image blanche aux 2e et 3e contacts'),
    (14, 678, 711, 'PM', 'cour', 'il retombe et atterrit ; respiration, léger recul'),
    (15, 711, 810, 'PM, PM, PR', 'cour puis tour', '15a homing 1 dans la cour ; 15b raccord dans le mouvement au pied de la tour ; 15c PR sur le 2e impact'),
    (16, 810, 868, 'GP', 'cour', 'petit zoom avant, Darky au tiers gauche'),
    (17, 868, 924, 'TGP', 'tour', "torse de face : le noyau s'allume, puis il relève la tête et ses yeux s'allument"),
    (18, 924, 964, 'GP', 'tour', 'fixe, Evan au tiers gauche'),
    (19, 964, 1086, 'Écran partagé', 'tour', 'chaque case suit son perso en PM, inserts des yeux, les cases glissent, la diagonale se brise'),
    (20, 1086, 1194, 'PM, GP, TGP, PM -> PL', 'cour', "combo (11 images d'écart), coupes x2 aux contacts, recul x0,5 sur la projection, décollage"),
    (21, 1194, 1254, 'PE en plongée', 'plongee', 'descente lente'),
    (22, 1254, 1338, 'GP contre-plongée', 'cour', 'avancée lente (+3 %)'),
    (23, 1338, 1424, 'GP', 'facade', 'fixe, mise au point du premier plan vers Ink'),
    (24, 1424, 1512, 'GP', 'cour', 'légère avancée, Evan au tiers droit, le sous-titre sur le décor'),
    (25, 1512, 1650, 'PE, GP, PM, TGP', 'cour', 'la main forme la lance ; contrechamp sur Evan ; Metallix fonce vers la caméra'),
    (26, 1650, 1680, 'Carton', 'noir', "« LE GRAND RAID — scène d'essai »"),
]
P0 = {p[0]: p[1] for p in PLANS}

# positions dans la cour (x monde ; préau à gauche, piliers à -200, -345, -490…). La bande est à gauche (Ashura affalé
# au pied du pilier -490, Evan et Erzo à côté), Metallix au centre de la cour, Luna à terre à sa droite.
X_MET = 60.0          # Metallix (petit cratère)
X_LUNA = 135.0
X_ERZO = -370.0
X_EVAN = -420.0
X_ASH = -470.0        # à terre au pied du pilier -490
X_PIL = -345.0        # pilier où Erzo s'écrase (à droite d'Evan : il ne lui passe jamais au-dessus)
X_DARKY = -760.0
X_MET_POSE = -240.0   # plan 21 : Metallix se pose au milieu de la bande (entre Evan et Erzo)
TOUR_MX = 30.0        # Metallix devant le pied de la tour (vue « tour »)

TL = dict(plans=[], coupes=[], impacts=[], repliques=[], sons=[], musique={}, avertissements=[])
CAT_SFX = {}          # 'combat/coups/coup_poing_lourd_02' -> entrée de catalog.json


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


def build():
    load_sfx_catalogs()
    D = Director(N)
    S = Stage(D)
    cam = D.cam
    E = S.add('evan', x=X_EVAN, face=1)
    EA = S.add('evan_alt', x=X_EVAN, face=1, visible=False)
    K = S.add('erzo', x=X_ERZO, face=1)
    M = S.add('metallix', x=X_MET, face=-1)
    L = S.add('luna', x=X_LUNA, face=1)
    A = S.add('ashura', x=X_ASH, face=1)
    DK = S.add('darky', x=X_DARKY, face=1, visible=False)
    I = S.add('ink', x=2.0, face=1, visible=False)
    ALL = [E, EA, K, M, L, A, DK, I]
    M.z = 1

    # ------------------------------------------------------------------ outils
    def show(*acts):
        for a in ALL: a.visible = a in acts

    def now(gen, cat='act'):
        """lance une tâche dont la 1re étape s'exécute À CETTE IMAGE (D.go démarre une image plus tard)"""
        t = D.go(gen, cat)
        try:
            v = next(gen); t.wait = max(0, int(v or 1) - 1)
        except StopIteration:
            t.alive = False
        return t

    def freeze(n):
        """arrêt sur image de n images (persos et tâches 'act' gelés ; caméra, effets et le fil principal continuent)"""
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    dec = {'cour': [], 'tour': []}
    VIEW = ['cour']

    def set_view(vue, lum='crepuscule', **kw):
        D.bg = de.bg(vue, lum, **kw)
        VIEW[0] = vue
        D.decals = tuple(dec['tour' if vue == 'tour' else ('cour' if vue in ('cour', 'plongee') else 'x')] if vue != 'facade' else ())

    def decal(vue, kind, u, v=0.0, r=30.0):
        D.seed += 1
        dec[vue].append((kind, round(float(u), 1), round(float(v), 1), round(float(r), 1), D.seed))
        if VIEW[0] == vue or (vue == 'cour' and VIEW[0] == 'plongee'): D.decals = tuple(dec[vue])

    IMP = [None]           # coup en cours (indice dans TL['impacts'], puissance) : ses sons sont mis au niveau de sa puissance

    def sfx(name, vol=1.0, f=None, at=None, pan=None, align=True, imp=False, tag=None, **kw):
        """bruitage réel (fichier listé dans un catalog.json) ; align : son transitoire (impact_s du catalogue) calé sur l'image f ;
        imp=True : couche du coup courant (niveau réglé au mixage d'après sa puissance) ; tag : traitement au mixage"""
        if not os.path.splitext(name)[1] and name not in CAT_SFX and not name.startswith('voix/'):
            raise KeyError(f'son hors catalogue : {name}')
        f = D.f if f is None else f
        off = 0.0
        e = CAT_SFX.get(name)
        if align and e and e.get('impact_s'): off = float(e['impact_s']) * FPS
        ev = D.sfx(name, vol, at=at, pan=pan, delay=(f - D.f) - off, **kw)
        if imp and IMP[0] is not None: ev['imp'] = IMP[0]
        if tag: ev['tag'] = tag
        return ev

    def sub(who, text, voice, pos='bas', dur=None, f_end=None, delay=0, **kw):
        d = dur or S.reading_time(text)
        if f_end is not None: d = min(d, f_end - (D.f + delay))
        u = S.sub(who, text, d, pos=pos, voice=voice, delay=delay, **kw)
        TL['repliques'].append(dict(image=D.f + delay, temps_s=round((D.f + delay) / FPS, 3), perso=who, texte=text, voix=voice,
                                    duree_images=d, duree_lecture_images=S.reading_time(text), position=pos,
                                    x=kw.get('x'), largeur_max=kw.get('maxw')))
        return u

    def contact_x(Att, Vic, mv, y=None):
        """x où placer Att pour que l'image d'impact de mv touche Vic au pixel (recouvrement 3 unités)"""
        if y is not None: Att.y = y
        Att.look(Vic)
        m = S.move_def(Att, mv)
        tx, hx, hy, reach = S.contact_point(Att, Vic, m)
        return tx

    def contact(Att, Vic, mv, power, scheme, ang=None, label=None, fx=True):
        """À CETTE IMAGE : l'image d'impact de mv est affichée, on vérifie le contact au pixel, on pose les effets."""
        m = S.move_def(Att, mv)
        an = Att.sh.anim(m['anim'])
        Att.t = float(m['contact']); Att._set()
        lr, lh = Att.sh.lead_point(Att.gk, Att.faces, Att.air)
        hx = Att.x + Att.face * (lr - 1.0); hy = Att.y + lh
        n = S.contact_px(Att, an['frames'][m['contact']], an['faces'], Att.air, Vic)
        if n == 0:
            fv = Vic.sh.frame(Vic.gk, Vic.faces, Vic.air)
            msg = (f'[garde-fou contact] image {D.f}: {Att.char}.{mv} ne touche pas {Vic.char} '
                   f'(att x={Att.x:.1f} y={Att.y:.1f} face={Att.face} lead=({lr:.1f},{lh:.1f}) ; vic x={Vic.x:.1f} y={Vic.y:.1f} gk={Vic.gk} '
                   f'w={fv.w * Vic.sh.scale:.1f} ax={fv.ax * Vic.sh.scale:.1f})')
            print('  ' + msg); TL['avertissements'].append(msg)
        if ang is None: ang = 0 if Att.face > 0 else 180
        if fx: hitfx(Vic, hx, hy, power, scheme, ang)
        IMP[0] = (len(TL['impacts']), power)
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), temps_morceau_s=round(MO + D.f / FPS, 3),
                                  attaquant=Att.char, cible=Vic.char, entree_catalogue=f'{Att.char}.{m["anim"]}',
                                  image_planche=Att.gk, image_cible=Vic.gk, contact_px=int(n), puissance=power, plan=cur_plan[0],
                                  sous_plan=CUT[0], note=label or ''))
        D.mark(f'contact_{Att.char}_{mv}_{D.f}')
        return hx, hy

    def U():
        """unités monde par hauteur d'écran au zoom courant (les effets gardent la même taille À L'ÉCRAN dans tous les plans)"""
        return H / (cam.z * cam.zmul)

    def hitfx(Vic, hx, hy, power, scheme, ang):
        """effets d'un coup (analysis/ref_combat.md §2-§7) : étoile DERRIÈRE les deux persos (le membre qui frappe reste
        visible), étincelles dans le sens du coup, onde de choc, secousse et à-coup de zoom ; flash d'écran à l'image
        SUIVANTE (l'image de contact reste lisible)."""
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
        cam.shake({1: 10, 2: 20, 3: 36, 4: 60}[power], {1: 6, 2: 8, 3: 10, 4: 14}[power])
        cam.punch({1: 0.0, 2: 0.04, 3: 0.08, 4: 0.12}[power])
        Vic.jit = 0.6 + 0.5 * power

    def dust(x, y, kind='dust_m', **kw):
        """nuage pixel art à une taille d'écran raisonnable quel que soit le zoom"""
        sc = kw.pop('scale', 1.0) * min(1.0, 7.0 / (cam.z * cam.zmul))
        return D.fx('puff', kw.pop('dur', 16), kw.pop('layer', 'over'), x=x, y=y, kind=kind, scale=sc, **kw)

    def nb_frames(x, y, ang=0.0, big=1.0):
        """2 images d'impact noir et blanc juste APRÈS l'image de contact (silhouettes blanches + éclat dentelé, puis l'inverse)"""
        def g():
            yield 1
            c = Cam(*cam.tup()); sx, sy = c.w2s(x, y)
            d = math.cos(math.radians(ang))
            D.impact(1, bg='#000000', fg='#ffffff',
                     under=[('jag', 2, dict(sx=sx + d * 90, sy=sy, r=430 * big, n=13, rin=0.22, color=(255, 255, 255), ax=1.35, ay=0.8, rot=0.3))])
            yield 1
            D.impact(1, bg='#ffffff', fg='#000000',
                     under=[('jag', 2, dict(sx=sx + d * 60, sy=sy, r=300 * big, n=17, rin=0.5, color=(0, 0, 0), ax=1.2, ay=0.85))],
                     over=[('lines_r', 2, dict(sx=sx, sy=sy, n=64, inner=0.2, alpha=1.0, color=(0, 0, 0), thick=1.3))])
            yield 1
        now(g(), 'fx')

    def white(n=1):
        """image blanche plein écran (coupe x2 sur un coup lourd, ref_combat §4.3) ; les sous-titres restent par-dessus"""
        return D.fx('flash', n, 'top', color=(255, 255, 255), alpha=1.0, curve='hold')

    TINT = {'R': dict(sil=(34, 14, 212)), 'B': dict(sil=(247, 253, 253)), 'S': dict(mul=(0.62, 0.36, 0.52))}

    def tint(V, seq):
        """cycle de teinte de la victime (analysis/ref_combat.md §2.2) : R rouge plat, B blanc crème, S sombre/violet"""
        def g():
            for c in seq:
                V.sil = TINT[c].get('sil'); V.mul = TINT[c].get('mul')
                yield 1
            V.sil = None; V.mul = None
        now(g(), 'fx')

    def path(a, pts, e='lin'):
        """déplacement le long d'une liste [(image, x, y)] (interpolation, courbe e par segment)"""
        def g():
            for (f0, x0, y0), (f1, x1, y1) in zip(pts[:-1], pts[1:]):
                n = max(1, int(f1 - f0))
                for i in range(1, n + 1):
                    u = ease(i / n, e)
                    a.x = x0 + (x1 - x0) * u; a.y = y0 + (y1 - y0) * u
                    yield 1
        return now(g())

    def arc_path(a, f0, f1, p0, p1, h, e='lin'):
        def g():
            n = max(1, f1 - f0)
            for i in range(1, n + 1):
                u = ease(i / n, e)
                a.x = p0[0] + (p1[0] - p0[0]) * u
                a.y = p0[1] + (p1[1] - p0[1]) * u + h * 4 * u * (1 - u)
                yield 1
        return now(g())

    def fall(a, f0, f1, p0, p1):
        """chute balistique (gravité : lente en haut, rapide en bas) de p0 à p1 entre les images f0 et f1"""
        def g():
            n = max(1, f1 - f0)
            for i in range(1, n + 1):
                u = i / n
                a.x = p0[0] + (p1[0] - p0[0]) * u
                a.y = p0[1] + (p1[1] - p0[1]) * u * u
                yield 1
        return now(g())

    def frames_at(a, anim, keys, air=None):
        """joue les images d'une animation du catalogue UNE fois, à des images du film choisies : keys = [(image, index)].
        Garde-fou : refuse une image « à éviter » du catalogue (tête en bas…)."""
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
                a.t = float(k); a._set()
            yield 1
        return now(g())

    def emitter(dur, every, fn):
        def g():
            for i in range(dur):
                if i % every == 0: fn(i)
                yield 1
        return now(g(), 'fx')

    def handheld(dur, amp=1.0, roll=0.7, seed=3):
        """caméra à l'épaule : petit décalage lent (bruit lissé), sans à-coups"""
        r = np.random.default_rng(seed)
        ph = r.random(6) * 6.28

        def g():
            for i in range(dur):
                t = i / FPS
                cam.offx = amp * (0.6 * math.sin(2.1 * t + ph[0]) + 0.4 * math.sin(3.7 * t + ph[1]))
                cam.offy = amp * 0.6 * (0.6 * math.sin(1.7 * t + ph[2]) + 0.4 * math.sin(4.3 * t + ph[3]))
                cam.roll = roll * math.sin(1.3 * t + ph[4])
                yield 1
            cam.offx = cam.offy = 0.0; cam.roll = 0.0
        return now(g(), 'fx')

    def bbox(a):
        """boîte monde (x0, x1, y0, y1) de l'image affichée de a (échelle de la planche et sx/sy compris)"""
        fr = a.sh.frame(a.gk, a.faces, a.air)
        k = a.sh.scale
        xs = sorted([a.x + a.face * (0 - fr.ax) * k * a.sx, a.x + a.face * (fr.w - fr.ax) * k * a.sx])
        return xs[0], xs[1], a.y + (fr.ay - fr.h) * k * a.sy, a.y + fr.ay * k * a.sy

    def on_screen(a, margin=0.0):
        """a est-il (en partie) dans le cadre de la caméra principale ?"""
        c = Cam(*cam.tup())
        x0, x1, y0, y1 = bbox(a)
        pts = [c.w2s(x0, y0), c.w2s(x1, y1)]
        sx0, sx1 = min(p[0] for p in pts), max(p[0] for p in pts)
        sy0, sy1 = min(p[1] for p in pts), max(p[1] for p in pts)
        return sx1 > -margin and sx0 < W + margin and sy1 > -margin and sy0 < H + margin

    def frame_on(a, z, sx=0.5, eye=0.33, eye_k=0.78):
        """cadrage d'un gros plan : le perso au x écran `sx` (0..1, 0,36 = tiers gauche), ses yeux (eye_k de sa hauteur)
        à la hauteur écran `eye` (0,33 = tiers haut) -> (cx, cy)"""
        x0, x1, y0, y1 = bbox(a)
        ey = y0 + (y1 - y0) * eye_k
        return a.x - (sx - 0.5) * W / z, ey - (0.5 - eye) * H / z

    CUT = ['']

    def cut(label, val, cx, cy, z, hc=None, roll=0.0, auto_hc=False, keep=()):
        """COUPE franche : caméra + fin des effets posés dans le monde au plan précédent (sinon ils réapparaissent à une
        autre échelle : les nuages agrandis 14 fois du plan 2) + note dans la timeline"""
        for e in D.fxs:
            if e in keep or e.get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in ALL: a.trail_n = 0
        cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=auto_hc)
        CUT[0] = label
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=cur_plan[0], sous_plan=label, valeur=val, z=round(z, 2)))

    cur_plan = [0]

    def plan(n):
        """attend le début du plan n et le note dans la timeline"""
        p = next(q for q in PLANS if q[0] == n)
        yield from D.until(frame=p[1])
        cur_plan[0] = n
        TL['plans'].append(dict(plan=n, debut=p[1], fin=p[2], debut_s=round(p[1] / FPS, 3), fin_s=round(p[2] / FPS, 3),
                                duree_s=round((p[2] - p[1]) / FPS, 3), valeur=p[3], decor=p[4], camera=p[5]))
        cam.offx = cam.offy = 0.0; cam.roll = 0.0
        D.post.pop('hud', None)

    def smoke_column(x, y, dur, every=7, kind='smoke_m', scale=0.7, vy=0.35):
        return emitter(dur, every, lambda i: D.fx('puff', 34, 'under', x=x + (i % 3 - 1) * 3, y=y, kind=kind, scale=scale, vx=0.12, vy=vy, alpha=0.45, flip=(i // every) % 2 == 0))

    S.rim(M, '#cfe6ff', amt=0.85, light=(1.0, 0.7), width=1, halo=0.4)
    # coups utilisés (entrées du catalogue, image d'impact = « impact » du catalogue) ; recouvrement visé : 3 unités
    for a_, mv in ((M, 'revers_de_main_de_face'), (E, 'coup_de_pied_haut'), (E, 'glissade_tacle'), (E, 'homing_attack'), (K, 'grand_direct')):
        S.define_move(a_, mv, overlap=3.0)
    for mv in ('coup_de_genou', 'direct_en_fente', 'second_direct'):    # Evan touché (r15_7) tend la main : on frappe le CORPS,
        S.define_move(M, mv, overlap=8.0)                                # pas le bout du gant
    # 3e coup de la rafale : le même coup de pied, mais l'image où le pied est AU-DESSUS de la tête (r13_22) : au visage
    S.define_move(E, 'coup_de_pied_visage', anim='coup_de_pied_haut', contact=3, fps=15, overlap=3.0)
    # sous-titres : couleurs de l'utilisateur ; quand le perso a la même couleur que son texte (Evan bleu, Erzo rouge…),
    # le perso est cadré au tiers gauche et le bloc (plus étroit) posé à droite, sur le décor
    SUBR = dict(x=1300, maxw=1040)
    LIGHT = (232, 216, 226)       # lavande pâle (BGR) : le fond clair et pastel de ses vidéos, sous un texte foncé à contour noir

    # ================================================================== LE FILM
    def main():
        # -------------------------------------------------------------- 1. PL : la cour au crépuscule (travelling jusqu'à Metallix)
        yield from plan(1)
        set_view('cour')
        decal('cour', 'crater', X_MET, 0, 20)
        decal('cour', 'scorch', X_LUNA - 10, 2, 22)
        show(E, K, M, L, A)
        M.pose('tete_vers_camera'); M.face = -1
        L.pose('a_plat_ventre', k=2); L.face = 1
        A.pose('a_terre_sur_le_dos'); A.face = 1                       # sur le dos, tête à gauche (lisible : jamais « à l'envers »)
        K.pose('neutre_garde_profil'); K.face = 1
        E.pose('neutre_profil'); E.face = 1
        for a in ALL: a.noblur = True                                    # travelling : les persos immobiles restent nets
        cut('1', 'PL', -300, cam.cyg(4.3) + 6, 4.3, hc=38, auto_hc=True)
        cam.to(74, 'io', cx=X_MET + 4, z=4.8, cy=cam.cyg(4.8) + 4)       # de la bande (à gauche) jusqu'à Metallix, au centre
        de.premier_plan(D, 90, 'cour', 'crepuscule', objets=[('pupitre', 0.05, 0.62, False, 1.07), ('pile', 0.97, 0.6, False, 1.08)])
        S.members(8, dur=90)
        smoke_column(X_MET, 2, 88, every=8, scale=0.6)
        smoke_column(X_LUNA, 2, 88, every=11, kind='smoke_m', scale=0.4, vy=0.3)
        D.fx('motes', 90, 'over', kind='ember', n=26, wind=(1.5, -0.6), alpha=0.9, fadein=1, fadeout=8)
        sfx('ambiance/vent/vent_parc_01', 0.55, dur=25.0, fi=0.4, fo=1.5)
        sfx('ambiance/vent/vent_foret_01', 0.5, f=690, dur=25.0, fi=1.5, fo=1.5)
        sfx('ambiance/vent/vent_parc_01', 0.5, f=1420, start=3.0, dur=7.5, fi=1.5, fo=0.3)
        sfx('puissance/feu/crepitement_02', 0.35, dur=7.0, fi=0.3, fo=2.0)
        sfx('combat/metal/metal_cliquetis_01', 0.22, f=50, at=X_MET)
        sfx('combat/metal/metal_cliquetis_03', 0.18, f=72, at=X_MET)
        yield 74
        cam.to(16, 'lin', z=4.86)

        # -------------------------------------------------------------- 2. TGP Metallix « Suivant. »
        yield from plan(2)
        for a in ALL: a.noblur = False
        show(E, K, M, L, A)
        cx2, cy2 = M.sh.core_point(M.gk, M.faces, M.air)
        cut('2', 'TGP', M.x + M.face * cx2 * 0.6, M.y + 26.5, 38.0, hc=14)
        cam.to(60, 'lin', z=39.1)
        D.fx('motes', 60, 'over', kind='ember', n=10, wind=(1.2, -0.5), alpha=0.8, fadein=1, fadeout=8)
        S.core_pulse(M, n=1, period=40, peak=0.75, base=0.22)
        S.eyes(M, amt=0.65, dur=10)
        sfx('puissance/electricite/ampoule_gresille_01', 0.45, f=P0[2] + 3, at=M)
        yield 6
        sub('metallix', 'Suivant.', 'assets/sfx/voix/metallix/metallix_grave_01.wav', f_end=P0[3])

        # -------------------------------------------------------------- 3. GP Erzo « Laisse, j'm'en occupe. »
        yield from plan(3)
        K.pose('neutre_garde_profil'); K.face = 1
        cx3, cy3 = frame_on(K, 36.0, sx=0.30, eye=0.40)
        cut('3', 'GP', cx3, cy3, 36.0, hc=20)
        cam.to(60, 'lin', z=35.3)
        D.fx('motes', 60, 'over', kind='ember', n=8, wind=(1.2, -0.5), alpha=0.7, fadein=1, fadeout=8)
        yield 6
        sub('erzo', "Laisse, j'm'en occupe.", 'voix/erzo_1', f_end=P0[4], x=1390, maxw=940)
        D.fx('shade', P0[4] - D.f, 'top', y0=0.66, y1=0.98, amt=0.38, color=LIGHT)   # fond sombre éclairci sous le texte (rouge + contour noir)
        K.play('poings_entrechoques', fps=10, loop='once')            # joué une seule fois ; contact des poings = image 2
        yield 6
        lr, lh = K.sh.lead_point(K.gk, K.faces, K.air)
        D.fx('sparks', 9, 'over', x=K.x + K.face * (lr - 3), y=K.y + lh - 1, n=12, speed=0.03 * U(), scheme='white', spread=200, g=0.002 * U())
        D.fx('hit', 4, 'over', x=K.x + K.face * (lr - 3), y=K.y + lh - 1, r=0.05 * U(), scheme='white', streaks=6)
        sfx('combat/coups/claque_legere_02', 0.75, at=K)

        # -------------------------------------------------------------- 4. insert scanner : verrouillage sur Erzo (vue subjective)
        yield from plan(4)
        M.visible = False                                               # c'est SON regard : il n'est pas dans l'image
        S.core(M, 0.18, dur=4)
        K.pose('neutre_garde_profil')
        z0 = 4.2
        cut('4', 'insert scanner', K.x - 40, cam.cyg(z0) + 8, z0, hc=36, auto_hc=True)   # Erzo à droite du centre : le cadre glisse à droite
        roles = [('evan', ''), ('ink', ''), ('ashura', 'copie'), ('luna', 'copie'), ('erzo', 'cible'), ('hanane', ''), ('sasaki', ''), ('darky', '')]
        S.scan(42, target=K, lock_at=9, roles=roles, roles_label='COPIES 2/8',
               card=dict(threat='MENACE : NÉGLIGEABLE', t0=20), max_s=2.0)
        sfx('tech/scan/balayage_radio_04', 0.55, f=P0[4], dur=1.4, fi=0.05, fo=0.25)
        sfx('puissance/vent/souffle_bref_02', 0.30, f=P0[4] + 1)
        sfx('tech/bips/bip_touche_talkie_02', 0.28, f=P0[4] + 9)
        sfx('tech/bips/bip_touche_talkie_03', 0.28, f=P0[4] + 12)
        sfx('tech/bips/gache_electrique_01', 0.35, f=P0[4] + 20, dur=0.3, fo=0.1)          # « clac » du verrouillage (texturé, pas un bip pur)
        yield 8
        # Erzo démarre sa course (court_vite, petit dans le cadre) et ne s'arrête qu'au contact (plan 6)
        K.play('court_vite', fps=16, loop='loop')
        xc6 = contact_x(K, M, 'grand_direct')
        K.y = 0.0
        D.go(D.move(K, x=xc6 - 5, dur=P0[6] - D.f - 1, e='in'))
        yield 6
        cam.to(3, 'out', z=z0 * 1.33, cx=K.x - 26, cy=cam.cyg(z0 * 1.33) + 7)          # palier 1
        yield 14
        cam.to(3, 'out', z=z0 * 1.8, cx=K.x - 16, cy=cam.cyg(z0 * 1.8) + 6)            # palier 2

        # -------------------------------------------------------------- 5. PM : Erzo court, la fiche (déjà remplie) claque en rouge sur lui
        yield from plan(5)
        M.visible = True
        z5 = 8.2
        cut('5', 'PM', K.x + 40, cam.cyg(z5) + 6, z5, hc=30, auto_hc=True)
        cam.follow(K, z=z5, sp=0.55, offx=40, offy=2)                   # Erzo au tiers gauche, de l'air devant lui
        D.fx('lines_d', 48, 'screen', ang=180, n=30, speed=300, len=600, alpha=0.38, color=(250, 245, 235), fadein=3, fadeout=6)
        S.dusty(K, 48, every=4, k='dust_s', back=8)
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
        for k in range(0, 48, 5):
            sfx(f'combat/pas/pas_gravier_0{1 + (k // 5) % 4}', 0.5, f=P0[5] + k + 2, at=K)
        sfx('combat/whoosh/whoosh_moyen_04', 0.7, f=P0[5] + 30, at=K)
        sub('erzo', 'ARRÊTE DE DIRE ÇA !!!', 'voix/erzo_1', pos='cri', f_end=P0[6], x=1290, maxw=1100)

        # -------------------------------------------------------------- 6. PR de profil : grand direct d'Erzo
        yield from plan(6)
        cam.free()
        K.pose('arme_le_poing'); K.x = xc6 - 4; K.y = 0                 # anticipation : 4 images (302-305)
        F6 = int(round(tf(15.790)))                                     # 306 : accent du morceau
        cut('6', 'PR', (K.x + M.x) / 2 + 4, 29, 23.0, hc=24)
        cam.to(F6 - D.f, 'in', zmul=1.03)
        D.go(D.move(K, x=xc6, dur=F6 - D.f, e='in'))
        yield from D.until(frame=F6)
        K.play('grand_direct', fps=14, loop='once')
        K.x = xc6
        hx, hy = contact(K, M, 'grand_direct', 4, 'fire', label='poing sur le torse ; Metallix ne recule pas')
        nb_frames(hx, hy, 0)
        tint(M, 'BB')
        cam.to(2, 'out', zmul=1.12)
        cam.shake(46, 14)
        u = U()
        D.fx('ring', 16, 'under', x=M.x + 2, y=0.5, r0=0.03 * u, r1=1.15 * u, flat=0.2, width=3.0, alpha=0.85)   # onde de choc au sol (> 1 H)
        D.fx('debris', 30, 'over', x=M.x + 6, y=3, n=16, speed=0.05 * u, ang=22, spread=40, pal='rock', size=0.9, g=0.004 * u)
        dust(M.x + 10, 0, 'dust_l', vx=0.9, layer='under', dur=24)
        sfx('combat/coups/coup_poing_tres_lourd_02', 1.0, at=M, imp=True)
        sfx('combat/metal/metal_masse_02', 0.85, at=M, imp=True)
        sfx('puissance/grondements/tremblement_01', 0.7, start=3.0, dur=1.3, fi=0.02, fo=0.9, align=False, imp=True)
        freeze(7)                                                       # 2 images N/B + arrêt sur image 5 images
        yield 3
        cam.to(12, 'io', zmul=1.0)
        yield 4
        K.pose('grand_direct', k=2)                                     # le poing reste dans le torse (raccord avec le plan 7)
        D.fx('puff', 18, 'under', x=M.x - 6, y=6, kind='dust_m', vy=-0.12, vx=0.15, alpha=0.5, scale=0.5)        # la poussière retombe
        D.fx('puff', 18, 'under', x=M.x + 16, y=5, kind='dust_m', vy=-0.12, vx=0.25, alpha=0.45, scale=0.45, flip=True, delay=5)
        yield from D.until(frame=322)
        cam.to(17, 'lin', zmul=1.05)                                    # lente poussée : « il n'a pas bougé »

        # -------------------------------------------------------------- 7. insert scanner (torse, EN COULEURS) : le noyau reste éteint
        yield from plan(7)
        K.pose('grand_direct', k=2)
        S.core(M, 0.0, dur=2)                                            # le noyau reste ÉTEINT (gris, sans lueur)
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        cut('7', 'insert scanner (couleurs)', M.x + M.face * cxc - 2, M.y + cyc + 2, 27.0, hc=14)
        S.scan(36, tint=0.0, msg=dict(text='ANALYSE', mode='analyse', then='AUCUNE DONNÉE', t_switch=14, plate=True),
               glitch_at=(15, 23, 30), wave=False, gauge=False, radar=True)
        sfx('puissance/electricite/gresillement_01', 0.55, dur=1.2, fo=0.2)
        sfx('tech/glitch/interference_hf_05', 0.5, f=P0[7] + 14, dur=0.7, fi=0.01, fo=0.15, align=False)
        for g, k_ in ((15, 2), (23, 4), (30, 2)):                         # grésillements texturés (pas de bip pur)
            sfx(f'tech/glitch/ampoule_clignote_0{k_}', 0.6, f=P0[7] + g, dur=0.35, fo=0.1)

        # -------------------------------------------------------------- 8. PM à deux : le revers de main
        yield from plan(8)
        K.pose('grand_direct', k=3)                                     # le bras revient (une seule fois : r1_16 puis r1_17)
        z8 = 14.0
        cut('8', 'PM à deux', (K.x + M.x) / 2 + 2, cam.cyg(z8) + 6, z8, hc=30, auto_hc=True)
        yield 4
        K.pose('grand_direct', k=4)
        yield 2
        # il tourne la tête vers Erzo (une image : r2_12 -> r2_10, miroir car Erzo est à sa gauche)
        M.pose('tourne_la_tete', k=1); M.face = -1
        sfx('tech/servos/servo_gros_45deg_a', 0.5, at=M)
        F8 = int(round(tf(18.701)))                                     # 393 : temps 51 du morceau
        yield from D.until(frame=F8 - 8)
        K.pose('arme_le_poing')
        xe8 = contact_x(M, K, 'revers_de_main_de_face')                  # où Metallix devrait être pour toucher…
        gap = M.x - xe8
        if gap > 0.5:                                                    # … trop loin : Erzo fait UN pas (2 images de course,
            K.play('court_vite', fps=30, loop='loop')                    # pas une glissade sur une image fixe), puis réarme
            D.go(D.move(K, x=K.x + gap, dur=2, e='lin'))
            yield 2
            K.pose('arme_le_poing')
        yield from D.until(frame=F8 - 3)
        M.play('revers_de_main_de_face', fps=10, loop='once')
        sfx('combat/whoosh/whoosh_lourd_02', 0.8, f=F8, at=M)
        yield from D.until(frame=F8)
        hx, hy = contact(M, K, 'revers_de_main_de_face', 3, 'red', ang=180, label='revers vers la gauche (vers le préau)')
        D.fx('smear', 6, 'over', x=M.x - 4, y=hy - 2, r=17, w=6, a0=-40, a1=60, scheme='red', face=-1, alpha=0.9)
        tint(K, 'RBRSS')
        sfx('combat/metal/metal_sourd_05', 0.85, at=K, imp=True)
        sfx('combat/coups/coup_lourd_cuir_02', 0.8, at=K, imp=True)
        cam.shake(22, 9)
        freeze(3)
        yield 3
        # Erzo projeté (projete_roule_sonne, une seule fois) : vol à l'horizontale (r16_2), roule au sol, percute le pilier
        x0 = K.x
        F9c = int(round(tf(20.171)))                                     # 437 : temps 55 du morceau = choc contre le pilier
        K.face = 1
        frames_at(K, 'projete_roule_sonne', [(D.f, 0), (D.f + 2, 1), (F9c - 12, 2), (F9c - 9, 3), (F9c - 6, 4), (F9c - 3, 5),
                                             (F9c + 3, 6), (F9c + 10, 7)], air=True)
        f_land = F9c - 12                                                # premier vrai contact avec le sol (425)
        x_land = -275.0
        f0 = D.f

        def flight():
            # x : vol rapide (≈ 11 unités/image) puis roulade qui freine jusqu'au pilier ; y : le BAS du corps suit l'arc
            # (monte, retombe, touche le sol à f_land, roule au ras du sol)
            for f in range(f0 + 1, F9c + 1):
                if f <= f_land:
                    u = (f - f0) / (f_land - f0)
                    x = x0 + (x_land - x0) * u
                    hb = 4 + 15 * 4 * u * (1 - u) * (1 - u * 0.4) - 4 * u
                else:
                    u = (f - f_land) / (F9c - f_land)
                    x = x_land + (X_PIL + 13 - x_land) * ease(u, 'out')
                    hb = 0.0
                K.x = x
                fr0 = bbox(K)[2] - K.y
                K.y = max(hb, 0.0) - fr0
                yield 1
        now(flight())
        sfx('combat/whoosh/whoosh_lourd_01', 0.7, f=D.f + 1, at=K)
        yield 1
        cam.follow(K, z=8.4, sp=0.45, sz=0.3, offx=-30)                  # recul x0,6 et panoramique qui suit Erzo

        # -------------------------------------------------------------- 9a. PL : Erzo traverse la cour
        yield from plan(9)
        cut('9a', 'PL', K.x - 30, cam.cyg(6.0) + 9, 6.0, hc=36, auto_hc=True)
        cam.follow(K, z=6.0, sp=0.6, sz=0.2, offx=-30)
        yield from D.until(frame=f_land)
        sfx('combat/chutes/chute_corps_sol_01', 0.75, at=K)              # premier vrai contact avec le sol
        dust(K.x + 4, 0, 'dust_m', vx=0.5, dur=14)
        D.fx('debris', 16, 'over', x=K.x, y=1, n=6, speed=0.012 * U(), ang=150, spread=60, pal='rock', size=0.5, g=0.0012 * U())
        yield 3
        E.pose('sursaut'); E.face = 1                                    # Evan bondit en arrière en le voyant rouler vers lui
        sfx('combat/chutes/glissade_terre_01', 0.55, at=K)
        yield from D.until(frame=F9c - 3)
        # -------------------------------------------------------------- 9b. PM : le pilier plie (Erzo devant le nuage)
        cut('9b', 'PM', X_PIL + 34, cam.cyg(11.0) + 9, 11.0, hc=30, auto_hc=True)        # Evan (à -420) reste hors champ
        cam.to(30, 'lin', z=11.6)
        yield from D.until(frame=F9c)
        IMP[0] = None
        decal('cour', 'pilier_plie', X_PIL, 20, -24)                     # plie à hauteur du corps d'Erzo, pas au-dessus de lui
        decal('cour', 'dirt', X_PIL + 6, -6, 16)
        K.x = X_PIL + 13
        cam.shake(16, 10)
        dust(X_PIL - 4, 4, 'dust_l', vx=-0.5, layer='under', dur=24)     # poussière DERRIÈRE et sur les côtés : Erzo reste visible
        dust(X_PIL + 30, 0, 'dust_m', vx=0.8, layer='under', dur=20)
        D.fx('debris', 30, 'over', x=X_PIL, y=22, n=10, speed=0.02 * U(), ang=120, spread=110, pal='dark', size=0.7, g=0.0016 * U())
        de.feuilles(D, 60, X_PIL, 40, 0, n=12, souffle=1.6, vent=-0.3, chute=0.3, etendue=(26, 20, 40))
        sfx('combat/sol/craquement_sec_02', 0.9, at=K)
        sfx('combat/sol/fracas_bois_01', 0.8, at=K)
        sfx('combat/chutes/impact_mur_01', 0.7, at=K)
        sfx('puissance/debris/debris_bois_01', 0.6, f=F9c + 5, at=K, dur=1.4, fo=0.5)
        sfx('ambiance/papier/feuilles_qui_volent_01', 0.45, f=F9c + 3, start=0.5, dur=1.6, fi=0.05, fo=0.6)
        yield from D.until(frame=F9c + 10)
        K.y = 0; K.air = False
        K.pose('sonne_etoiles'); K.face = 1                             # = r16_8 (dernière image jouée) : assis, sonné

        # -------------------------------------------------------------- 10. GP : Erzo sonné, une feuille lui retombe sur la tête
        yield from plan(10)
        show(E, K, M, L, A)
        E.pose('neutre_profil'); E.face = 1
        K.pose('sonne_etoiles'); K.face = 1; K.x = X_PIL + 13; K.y = 0
        z10 = 28.0
        cx, cy = frame_on(K, z10, sx=0.64, eye=0.38, eye_k=0.72)
        cut('10', 'GP', cx, cy, z10, hc=20)
        D.fx('motes', 67, 'over', kind='dust', n=18, wind=(0.3, -0.4), alpha=0.6)
        dust(K.x - 12, 12, 'dust_m', vy=-0.15, alpha=0.5, dur=30, layer='under')
        x0b, x1b, y0b, y1b = bbox(K)
        de.feuilles(D, 67, K.x - 3, 3, 0, n=6, souffle=0.05, vent=0.0, chute=3.0, etendue=(46, 1, 30), taille=0.8, sol=0.4)   # débris de papier au sol
        de.feuilles(D, 67, (x0b + x1b) / 2 + 2, y1b + 22, 0, n=1, souffle=0.02, vent=0.0, chute=0.75, etendue=(0.5, 0.5, 0.5),
                    taille=1.1, sol=y1b - 2.5)                                                                              # LA feuille : sur sa tête
        decal('cour', 'dirt', K.x - 10, -3, 12)
        yield 1
        sub('erzo', "J'suis même pas assez dans le combat…", 'voix/erzo_1', f_end=P0[11], x=650, maxw=1150)
        D.fx('shade', P0[11] - D.f, 'top', y0=0.68, y1=0.98, amt=0.3, color=LIGHT)
        sfx('ambiance/papier/papier_froisse_01', 0.35, f=P0[10] + 36, start=0.2, dur=0.9, fo=0.3)

        # -------------------------------------------------------------- 11. TGP Evan « Ok. À moi, le grille-pain. »
        yield from plan(11)
        E.face = 1; E.pose('en_garde_de_face'); E.x = X_EVAN; E.y = 0
        z11 = 34.0
        cx, cy = frame_on(E, z11, sx=0.28, eye=0.36)
        cut('11', 'TGP', cx, cy, z11, hc=14)
        cam.to(60, 'out', z=36.0)
        S.members(8, dur=60)
        for (a0, n) in ((0, 7), (11, 6), (21, 9), (35, 5), (45, 8)):      # aura bleue faible qui clignote
            D.fx('aura', n, 'under', attach=E, delay=a0, scheme='blue', h=E.sh.stand_h * 1.4, w=E.sh.stand_w * 0.8, power=0.45, fadein=2, fadeout=2)
        sfx('puissance/vent/souffle_bref_03', 0.35, f=P0[11] + 1)
        yield 2
        sub('evan', 'Ok. À moi, le grille-pain.', 'voix/evan_1', f_end=P0[12], x=1420, maxw=900)
        D.fx('shade', P0[12] - D.f, 'top', y0=0.66, y1=0.98, amt=0.42, color=LIGHT)   # bleu + contour noir : il faut un fond clair

        # -------------------------------------------------------------- 12a. TGP des chaussures : le départ
        yield from plan(12)
        K.pose('sonne_etoiles')
        M.pose('idle'); M.face = -1
        E.face = 1; E.pose('accroupi'); E.y = 0                          # il se ramasse, tout bas
        cut('12a', 'TGP chaussures', E.x + 5, 6.5, 40.0, hc=6)
        D.fx('puff', 6, x=E.x - 5, y=0, kind='dust_s', vx=-0.2, scale=0.5)
        yield 5
        E.play('sprint', fps=24, loop='loop')
        xk1 = contact_x(E, M, 'coup_de_pied_haut', y=0.0)
        E.face = 1
        path(E, [(D.f, X_EVAN, 0), (D.f + 6, X_EVAN + 34, 0), (P0[13] - 6, xk1 - 40, 0), (P0[13], xk1 - 9, 0)], e='lin')
        u = U()
        D.fx('ring', 10, 'under', x=X_EVAN + 2, y=0.5, r0=0.03 * u, r1=0.5 * u, flat=0.3, color=(255, 210, 140), width=3.0, alpha=0.9)   # anneau de départ
        D.fx('ring', 8, 'under', delay=2, x=X_EVAN + 2, y=0.5, r0=0.02 * u, r1=0.35 * u, flat=0.3, color=(255, 240, 220), width=2.0, alpha=0.8)
        D.fx('puff', 14, 'under', x=X_EVAN - 4, y=0, kind='dust_m', vx=-1.2, flip=True, scale=0.9)
        D.fx('debris', 14, 'over', x=X_EVAN - 2, y=1, n=8, speed=0.02 * u, ang=165, spread=30, pal='rock', size=0.6, g=0.002 * u)
        sfx('combat/whoosh/dash_ultra_rapide_02', 1.0, at=E)
        sfx('combat/chutes/glissade_terre_04', 0.5, f=D.f + 1, at=E)
        yield from D.until(frame=606)
        # -------------------------------------------------------------- 12b. PM au ras du sol : la caméra court avec lui
        z12 = 12.0
        cut('12b', 'PM ras du sol', E.x + 24, cam.cyg(z12) + 3, z12, hc=9)
        cam.follow(E, z=z12, sp=0.55, offx=24, offy=1)
        E.trail_n = 4; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.55; E.trail_step = 1
        D.fx('trail', 28, 'under', attach=E, off=(0, E.mid), len=10, w=8, scheme='blue', alpha=0.85)
        D.fx('lines_d', 28, 'screen', ang=180, n=34, speed=380, len=700, alpha=0.4, fadein=2, fadeout=4)
        S.dusty(E, 26, every=2, k='dust_s', back=6)
        sfx('combat/whoosh/dash_ultra_rapide_04', 0.8, f=D.f + 4, at=E)
        sfx('combat/pas/pas_gravier_02', 0.35, f=D.f + 2, at=E)

        def furrow():                                                    # le sillon grandit DERRIÈRE lui
            last = E.x - 8
            for i in range(26):
                if i % 2 == 1 and E.x - 8 > last + 4:
                    decal('cour', 'sillon', last, 0, (E.x - 8) - last); last = E.x - 8
                yield 1
        now(furrow(), 'fx')

        # -------------------------------------------------------------- 13a. PM : rafale, coup 1 au torse
        yield from plan(13)
        E.trail_n = 0
        M.pose('idle'); M.face = -1
        F13 = [int(round(tf(t))) for t in (26.953, 27.319, 27.684)]     # 640, 651, 662 : un coup par temps (accent, croche, accent)
        z13 = 15.0
        mid = (E.x + M.x) / 2
        cut('13a', 'PM', mid + 4, cam.cyg(z13) + 6, z13, hc=30, roll=1.2, auto_hc=True)
        cam.to(17, 'io', cx=mid + 8, roll=-0.6, zmul=1.04)
        de.premier_plan(D, 17, 'cour', 'crepuscule', objets=[('chaise', 0.03, 0.55, False, 1.1)])      # premier plan flou (profondeur)
        S.dusty(E, 5, every=2, k='skid', back=-2)
        yield from D.until(frame=F13[0] - 5)
        xk1 = contact_x(E, M, 'coup_de_pied_haut', y=0.0)
        E.play('coup_de_pied_haut', fps=12, loop='once')
        D.go(D.move(E, x=xk1, dur=5, e='out'))
        yield from D.until(frame=F13[0])
        E.x = xk1
        hx, hy = contact(E, M, 'coup_de_pied_haut', 2, 'blue', label='au torse (r13_21, pied à hauteur du noyau)')
        D.fx('smear', 5, 'over', x=E.x + 6, y=hy - 4, r=14, w=5, a0=-70, a1=20, scheme='blue', face=1)
        tint(M, 'B')
        S.core_blip(M, dur=5, peak=0.9)
        sfx('combat/coups/coup_leger_fouette_01', 0.9, at=M, imp=True)
        sfx('combat/metal/metal_clank_01', 0.75, at=M, imp=True)
        freeze(2)
        yield 2
        # la jambe finit sa course (r13_22, r13_23) pendant qu'il rebondit d'un pas sur le métal, puis glissade
        xt2 = contact_x(E, M, 'glissade_tacle')
        frames_at(E, 'coup_de_pied_haut', [(D.f, 3), (D.f + 2, 4)])
        D.go(D.move(E, x=min(E.x, xt2) - 14, dur=3, e='out'))
        yield from D.until(frame=F13[1] - 6)
        E.play('glissade_tacle', fps=15, loop='once')
        D.go(D.move(E, x=xt2, dur=6, e='out'))
        S.dusty(E, 6, every=2, k='skid', back=10)
        sfx('combat/chutes/glissade_terre_06', 0.6, at=E)
        yield from D.until(frame=F13[1])
        # -------------------------------------------------------------- 13b. GP x2 + image blanche : coup 2 aux jambes
        E.x = xt2
        cut('13b', 'GP', (E.x + M.x) / 2 + 2, 11.0, 30.0, hc=16)
        white(1)
        hx, hy = contact(E, M, 'glissade_tacle', 2, 'blue', ang=0, label='aux jambes ; Metallix vacille')
        tint(M, 'B')
        S.core_blip(M, dur=5, peak=0.9)
        sfx('combat/coups/coup_leger_fouette_02', 0.9, at=M, imp=True)
        sfx('combat/metal/metal_clank_02', 0.75, at=M, imp=True)

        def wobble():
            for r in (4, -3.5, 3, -2.2, 1.6, -1.0, 0.5, 0):
                M.rot = r; yield 2
        now(wobble(), 'fx')
        freeze(2)
        yield 2
        # il se relève d'un bond (accroupi, de profil) et enchaîne le 3e coup : le pied AU-DESSUS de la tête (r13_22) = au visage
        E.pose('s_accroupit', k=2)
        xk3 = contact_x(E, M, 'coup_de_pied_visage', y=0.0)
        D.go(D.move(E, x=xk3 - 5, dur=3, e='out'))
        cam.to(8, 'io', cy=17.0, cx=(xk3 + M.x) / 2)
        yield from D.until(frame=F13[2] - 6)
        E.play('coup_de_pied_haut', fps=15, loop='once')               # image 3 (r13_22) à F13[2]
        D.go(D.move(E, x=xk3, dur=6, e='out'))
        sfx('combat/whoosh/whoosh_rapide_02', 0.6, at=E)
        yield from D.until(frame=F13[2])
        # -------------------------------------------------------------- 13c. TGP + image blanche : coup 3 au visage
        E.x = xk3
        mx0, mx1, my0, my1 = bbox(M)
        cut('13c', 'TGP', M.x - 7, my1 - 10, 46.0, hc=12)
        white(1)
        hx, hy = contact(E, M, 'coup_de_pied_visage', 3, 'blue', label='au visage (r13_22) : le plus lourd')
        D.fx('smear', 6, 'over', x=E.x + 6, y=hy - 4, r=15, w=6, a0=-70, a1=30, scheme='blue', face=1)
        tint(M, 'BRS')
        S.core_blip(M, dur=6, peak=1.0)
        sfx('combat/coups/coup_poing_tres_lourd_03', 1.0, at=M, imp=True)
        sfx('combat/metal/metal_masse_03', 0.9, at=M, imp=True)
        freeze(4)
        yield 4
        # la tête de Metallix part en arrière ; Evan rebondit en arrière (montée : saute_monte ; descente : tombe)
        def snap():
            for r in (-6, -5, -3.5, -2, -1, 0):
                M.rot = r; yield 2
        now(snap(), 'fx')
        D.go(D.move(M, dx=8, dur=6, e='out3'))
        cam.to(8, 'out', cx=cam.cx + 6, zmul=0.9)                        # la caméra accompagne la tête qui part en arrière
        E.play('saute_monte', fps=10, loop='once', air=True)
        arc_path(E, D.f, D.f + 6, (E.x, 0.0), (E.x - 12, 12.0), 0.0, e='out')
        yield 6
        E.play('tombe', fps=0, loop='once', air=True)                   # au sommet seulement
        fall(E, D.f, D.f + 12, (E.x, E.y), (E.x - 8, 0.0))

        # -------------------------------------------------------------- 14. PM : il atterrit ; respiration
        yield from plan(14)
        M.rot = 0
        z14 = 11.0
        cut('14', 'PM', (E.x + M.x) / 2 - 2, cam.cyg(z14) + 6, z14, hc=30, auto_hc=True)
        cam.to(33, 'out', z=10.5)                                        # léger recul
        yield from D.until(frame=684)
        E.pose('accroupi_atterrissage_de_face'); E.y = 0; E.air = False
        dust(E.x + 7, 0, 'dust_s', vx=0.7, layer='under', dur=12)        # petites bouffées au ras du sol, sur les côtés
        dust(E.x - 7, 0, 'dust_s', vx=-0.7, flip=True, layer='under', dur=12)
        sfx('combat/pas/atterrissage_terre_01', 0.5, at=E)
        yield 4
        M.pose('recule_en_fente'); M.face = -1
        D.go(D.move(M, dx=9, dur=8, e='out'))
        sfx('tech/pas_robot/pas_metal_beton_02', 0.35, f=D.f + 4, at=M)   # un pas, léger : le plan reste sous les coups
        dust(M.x - 2, 0, 'dust_s', vx=0.3, layer='under', dur=12)

        # -------------------------------------------------------------- 15a. PM : homing 1 dans la cour, Metallix sort du cadre
        yield from plan(15)
        F15 = [int(round(tf(30.610))), int(round(tf(31.341)))]           # 750, 772 : temps fort 84 puis accent du temps 86
        z15 = 9.0
        cut('15a', 'PM', M.x - 0.2 * W / z15, cam.cyg(z15) + 12, z15, hc=32, auto_hc=True)
        yield 4
        E.play('saute_monte', fps=8, loop='once', air=True)
        apex = (E.x + 10, 44.0)
        path(E, [(D.f, E.x, 0.0), (D.f + 22, apex[0], apex[1])], e='out')
        cam.to(22, 'io', cy=cam.cyg(z15) + 22)
        sfx('combat/pas/saut_complet_terre_01', 0.5, at=E)
        yield 7
        S.homing_lock(M, dur=F15[0] - D.f)                               # SON viseur bleu : disparaît à l'image de contact
        sfx('tech/bips/gache_electrique_02', 0.45, f=D.f + 3, at=M, dur=0.3, fo=0.1)
        yield from D.until(frame=F15[0] - 9)                             # plané : 4 images au sommet
        xh1 = contact_x(E, M, 'homing_attack', y=0.0)
        E.y = apex[1]
        E.play('homing_attack', fps=10, loop='once', air=True)           # image 3 (contact) 9 images plus tard
        path(E, [(D.f, E.x, apex[1]), (F15[0], xh1, 1.0)], e='in')
        E.trail_n = 3; E.trail_sil = (255, 170, 60); E.trail_alpha = 0.5
        sfx('combat/whoosh/dash_rapide_01', 0.75, f=F15[0], at=E)
        yield from D.until(frame=F15[0])
        E.x = xh1; E.y = 1.0
        hx, hy = contact(E, M, 'homing_attack', 3, 'blue', ang=-20, label='homing 1 : Metallix glisse vers la droite')
        tint(M, 'BRS')
        S.core_blip(M, dur=6, peak=1.0)
        M.pose('recule_en_fente'); M.face = -1
        sfx('combat/metal/metal_clank_05', 0.9, at=M, imp=True)
        sfx('combat/coups/coup_poing_lourd_04', 0.8, at=M, imp=True)
        freeze(3)
        yield 3
        t_m15 = D.go(D.move(M, dx=130, dur=16, e='out'))                 # il glisse et sort du cadre par la droite
        S.dusty(M, 8, every=2, k='skid', back=-6)
        sfx('combat/chutes/glissade_pierre_05', 0.6, at=M, dur=0.7, fo=0.3)
        frames_at(E, 'homing_attack', [(D.f, 4)], air=True)              # comète AU-DELÀ de lui (r7_19), 2 images
        E.x = M.x + 16; E.y = 3.0
        yield 2
        E.trail_n = 0
        E.play('boule_saut', fps=20, loop='loop', air=True)              # rebond en boule (jamais tête en bas)
        t_e15 = path(E, [(D.f, E.x, 3.0), (D.f + 8, E.x - 26, 40.0)], e='out')
        yield from D.until(frame=759)
        t_m15.alive = False; t_e15.alive = False                         # raccord : on reprend les deux mouvements dans l'autre décor
        # -------------------------------------------------------------- 15b. raccord dans le mouvement au pied de la tour
        set_view('tour')
        show(E, M)
        M.pose('recule_en_fente'); M.face = -1; M.x = TOUR_MX - 66; M.y = 0; M.rot = 0
        z15b = 7.5
        cut('15b', 'PM', TOUR_MX - 18, cam.cyg(z15b) + 14, z15b, hc=34, auto_hc=True)
        D.go(D.move(M, x=TOUR_MX, dur=7, e='out3'))                       # il entre encore en glissade par la gauche
        S.dusty(M, 7, every=2, k='skid', back=-6)
        decal('tour', 'sillon', TOUR_MX - 66, 0, 60)
        E.play('boule_saut', fps=20, loop='loop', air=True); E.x = TOUR_MX - 60; E.y = 46.0
        yield from D.until(frame=F15[1] - 6)
        xh2 = contact_x(E, M, 'homing_attack', y=1.0)
        frames_at(E, 'homing_attack', [(D.f, 2), (F15[1], 3)], air=True)   # boule enflammée, puis l'éclair au contact
        path(E, [(D.f, E.x, 46.0), (F15[1], xh2, 1.0)], e='in')            # il arrive de l'avant-haut
        E.trail_n = 3; E.trail_sil = (255, 170, 60); E.trail_alpha = 0.5
        sfx('combat/whoosh/dash_rapide_02', 0.85, f=F15[1], at=E)
        yield from D.until(frame=F15[1])
        # -------------------------------------------------------------- 15c. PR sur le 2e impact : Metallix enfoncé dans le mur
        E.x = xh2; E.y = 1.0
        cut('15c', 'PR', M.x - 4, M.y + 18, 20.0, hc=20)
        hx, hy = contact(E, M, 'homing_attack', 4, 'blue', ang=-15, label='homing 2 : contre le pied de la tour')
        nb_frames(hx, hy, -15, big=1.1)
        tint(M, 'RRBRSSS')
        S.core_blip(M, dur=8, peak=1.0)
        D.fx('ring', 12, 'under', x=M.x + 3, y=24, r0=3, r1=34, flat=1.0, width=3.0, alpha=0.85, color=(235, 240, 255))   # onde sur le mur
        decal('tour', 'mur_cratere', M.x + 3, 30, 28)
        decal('tour', 'dirt', M.x, -4, 16)

        def push_in():                                                   # recul EN PROFONDEUR : il rapetisse, il monte dans le creux
            for s, y in ((0.96, 3.5), (0.92, 7.0)):
                M.sx = M.sy = s; M.y = y; yield 1
        now(push_in(), 'fx')
        M.shadow = False
        D.fx('debris', 34, 'over', x=M.x + 6, y=30, n=16, speed=0.05 * U(), ang=25, spread=70, pal='rock', size=0.8, g=0.005 * U())
        dust(M.x + 16, 2, 'dust_l', vx=0.8, dur=24, layer='under')
        cam.shake(60, 16)
        sfx('combat/metal/metal_tres_lourd_03', 1.0, at=M, imp=True)
        sfx('combat/chutes/impact_mur_02', 0.9, at=M, imp=True)
        sfx('puissance/debris/impact_mur_pierre_01', 0.8, f=F15[1] + 2, at=M, imp=True)
        freeze(8)                                                        # 2 images N/B + arrêt sur image 6 images, en PR
        yield 8
        cam.to(16, 'io', z=8.0, cx=TOUR_MX - 34, cy=cam.cyg(8.0) + 13)   # recul
        decal('tour', 'mur_fissure', M.x - 8, 44, 40)
        # Evan rebondit en boule vers l'arrière-haut, se déroule en tombant, atterrit
        E.trail_n = 0
        E.play('boule_saut', fps=20, loop='loop', air=True)
        path(E, [(D.f, E.x, 1.0), (D.f + 9, E.x - 34, 26.0)], e='out')
        sfx('puissance/debris/retombee_pierres_02', 0.5, f=D.f + 10, at=M)
        yield 9
        E.play('tombe', fps=0, loop='once', air=True)
        fall(E, D.f, D.f + 10, (E.x, E.y), (TOUR_MX - 92, 0.0))
        yield 10
        E.play('atterrit', fps=12, loop='once', air=False); E.y = 0
        dust(E.x + 6, 0, 'dust_s', vx=0.6, layer='under', dur=12)
        dust(E.x - 6, 0, 'dust_s', vx=-0.6, flip=True, layer='under', dur=12)
        sfx('combat/pas/atterrissage_beton_01', 0.5, at=E)

        # -------------------------------------------------------------- 16. GP Darky « VAS-Y EVAN, DÉFONCE-LE !!! »
        yield from plan(16)
        set_view('cour')
        show(DK)
        DK.face = 1; DK.pose('crie_poings_leves', k=0)
        z16 = 28.0
        cx, cy = frame_on(DK, z16, sx=0.30, eye=0.34, eye_k=0.8)
        cut('16', 'GP', cx, cy, z16, hc=20)
        cam.to(58, 'out', z=30.0)
        sub('darky', 'VAS-Y EVAN, DÉFONCE-LE !!!', 'voix/darky_1', pos='cri', f_end=P0[17], x=1380, maxw=1000)
        DK.play('crie_poings_leves', fps=8, loop='loop')                 # le cri autorisé : seule la bouche change (r4_0 / r4_1)
        yield from D.until(frame=P0[17] - 6)
        DK.pose('crie_poings_leves', k=1)

        # -------------------------------------------------------------- 17. TGP : le noyau s'allume en grand, puis les yeux
        yield from plan(17)
        set_view('tour')
        show(E, M)
        M.sx = M.sy = 1.0; M.rot = 0
        M.pose('face_tete_basse'); M.face = 1; M.x = TOUR_MX + 3; M.y = 7.0     # de face dans le creux, l'emblème bien visible
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        z17 = 44.0
        cut('17', 'TGP torse', M.x + M.face * cxc, M.y + cyc + 0.6, z17, hc=14)
        cam.to(56, 'lin', zmul=1.06)
        emitter(56, 6, lambda i: cam.shake(4 + i * 0.12, 7))
        yield 3
        S.core(M, 1.0, dur=10)
        sfx('puissance/charge/montee_puissance_03', 0.75, dur=1.8, fo=0.35)
        sfx('puissance/electricite/arc_electrique_02', 0.55, f=D.f + 8, at=M)
        S.scan(53, tint=0.0, copy=dict(label='VITESSE DU PROPRIÉTAIRE', who='evan', t0=6, fill=16, y=0.665),
               wave=False, gauge=False, radar=True, max_s=2.0)
        sfx('tech/bips/bip_appareil_01', 0.45, f=D.f + 8)
        sfx('tech/bips/bip_appareil_02', 0.45, f=D.f + 26)
        yield from D.until(frame=896)
        M.pose('face')                                                    # il relève la tête : ses yeux s'allument
        eps = M.sh.eye_points(M.gk, M.faces, M.air)
        S.eyes(M, 1.0, dur=6, streak=0.6)
        for (ex, ey) in eps:
            D.fx('flare', 12, 'over', x=M.x + M.face * ex, y=M.y + ey, size=70, scheme='red')
        cam.to(14, 'io', cy=cam.cy + 3.0)
        sfx('tech/servos/servo_moyen_45deg', 0.4, at=M)

        # -------------------------------------------------------------- 18. GP Evan « …Hein ? »
        yield from plan(18)
        show(E, M)
        E.pose('choque'); E.face = 1; E.x = TOUR_MX - 92; E.y = 0; E.air = False
        z18 = 36.0
        cx, cy = frame_on(E, z18, sx=0.28, eye=0.30)
        cut('18', 'GP', cx, cy, z18, hc=20)
        cam.to(40, 'lin', zmul=1.02)
        yield 1
        sub('evan', '…Hein ?', 'voix/evan_2', f_end=P0[19], x=1420, maxw=1000)

        # -------------------------------------------------------------- 19. écran partagé : PM nets, inserts des yeux, la vitre se brise
        yield from plan(19)
        show(E, M)
        E.noblur = M.noblur = True                                       # le décor file, les persos restent NETS
        E.warp(200, 0); E.face = 1; E.play('sprint', fps=24, loop='loop'); E.air = False
        E.trail_n = 3; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.45; E.trail_step = 1
        M.sx = M.sy = 1.0; M.face = -1; M.pose('fonce_en_vol', k=1); M.air = True; M.warp(TOUR_MX - 4, 12); M.shadow = True
        M.trail_n = 3; M.trail_sil = (40, 30, 225); M.trail_alpha = 0.45; M.trail_step = 1
        zL, zR = 16.0, 15.0
        Lc = D.panel(cx=E.x, z=zL); Rc = D.panel(cx=M.x, z=zR)
        Lc.follow(E, z=zL, sp=0.9, offx=0.0, snap=True); Rc.follow(M, z=zR, sp=0.9, offx=0.0, snap=True)
        D.split_diag(Lc, Rc, ang=7.0, white={0: 1}, show=[[E], [M]])
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=19, sous_plan='19 écran partagé', valeur='PM x2', z=zL))
        t_e19 = D.go(D.move(E, dx=1250, dur=122, e='in'))
        t_m19 = D.go(D.move(M, dx=-1250, dur=122, e='in'))
        D.fx('trail', 122, 'under', attach=E, off=(0, E.mid), len=10, w=8, scheme='blue', alpha=0.75)
        D.fx('trail', 122, 'under', attach=M, off=(0, M.mid * 0.4), len=10, w=8, scheme='red', alpha=0.75)
        S.thrusters(M, 122, power=1.0, size=0.3)
        S.dusty(E, 120, every=3, k='dust_s', back=6)
        D.fx('debris', 30, 'over', x=M.x + 6, y=34, n=18, speed=5.5, ang=170, spread=80, pal='rock')
        D.fx('puff', 22, x=M.x + 4, y=20, kind='dust_l', vx=-1.2, scale=1.1)
        sfx('puissance/debris/eboulis_gravats_01', 0.6, pan=0.55, dur=1.6, fo=0.6)
        sfx('tech/propulseurs/chalumeau_oxy_allumage_01', 0.6, pan=0.6, start=0.25, dur=3.6, fo=0.8, align=False)
        sfx('combat/whoosh/dash_ultra_rapide_05', 0.9, f=P0[19] + 8, pan=-0.6)       # un whoosh à gauche (Evan)…
        sfx('combat/whoosh/dash_ultra_rapide_04', 0.9, f=P0[19] + 14, pan=0.6)       # … un à droite (Metallix)

        def eye_xy(a):
            """position des yeux sur l'image affichée (relative à l'ancre, vers l'avant) : iris verts d'Evan, yeux rouges de
            Metallix (points mesurés du moteur, sinon pixels rouges de la moitié avant de l'image)"""
            fr = a.sh.frame(a.gk, a.faces, a.air); px = fr.rgba.astype(int); k_ = a.sh.scale
            if a is M:
                eps_ = a.sh.eye_points(a.gk, a.faces, a.air)
                if eps_: return sum(p[0] for p in eps_) / len(eps_), sum(p[1] for p in eps_) / len(eps_)
                m_ = (px[..., 3] > 0) & (px[..., 0] > 170) & (px[..., 1] < 90) & (px[..., 2] < 90)    # planches en RGBA
                m_[:, :int(fr.w * 0.7)] = False                                                       # la tête (devant), pas le noyau
            else:
                m_ = (px[..., 3] > 0) & (px[..., 1] > 120) & (px[..., 1] > px[..., 2] + 40) & (px[..., 1] > px[..., 0] + 40)
            ys_, xs_ = np.where(m_)
            if len(xs_) == 0: return 3.0, a.sh.stand_h * 0.7
            return (xs_.mean() - fr.ax) * k_, (fr.ay - ys_.mean()) * k_

        def eyes_on(cam_, a, z_):
            """recadre une case sur les yeux du perso (insert TGP), en le suivant"""
            ex_, ey_ = eye_xy(a)
            cam_.follow(a, z=z_, sp=1.0, sz=1.0, offx=a.face * ex_, offy=a.y + ey_ - cam_.cyg(z_) - 0.9 * a.y, snap=True)
        yield 34                                                         # 998
        eyes_on(Lc, E, 58.0)                                             # insert : les yeux d'Evan
        sfx('combat/whoosh/dash_ultra_rapide_06', 0.5, pan=-0.45)
        yield 12
        Lc.follow(E, z=zL, sp=0.9, sz=0.14, offx=0.0, offy=0.0, snap=True)
        eyes_on(Rc, M, 52.0)                                             # insert : les yeux de Metallix
        S.eyes(M, 1.0, dur=3, streak=0.8)
        sfx('tech/glitch/ampoule_clignote_02', 0.4, pan=0.5)
        yield 12
        Rc.follow(M, z=zR, sp=0.9, sz=0.14, offx=0.0, offy=0.0, snap=True)
        yield from D.until(frame=1050)
        # les deux foncent vers le trait : chaque perso glisse vers la diagonale, les cases glissent l'une vers l'autre
        Lc.to(32, 'io', offx=-9.0); Rc.to(32, 'io', offx=9.0)
        D.go(D.split_set(32, push=0.6, e='io'))
        sfx('combat/whoosh/whoosh_lourd_01', 0.8, f=1076, pan=0.0)
        yield from D.until(frame=1084)
        D.split_break(dur=9, crack=2, power=1.4)                         # ils se croisent : la vitre se brise (éclats finis avant le genou)
        sfx('puissance/verre/vitre_brisee_01', 1.0, f=1084)
        sfx('puissance/verre/eclats_retombent_02', 0.5, f=1098)

        # -------------------------------------------------------------- 20a. PM : le combo de Metallix (SES coups), genou
        yield from plan(20)
        set_view('cour')
        D.panels.clear()
        t_e19.alive = False; t_m19.alive = False                          # les courses de l'écran partagé s'arrêtent à la coupe
        show(E, M)
        E.noblur = M.noblur = False
        F20 = [int(round(tf(t))) for t in (42.133, 42.498, 42.864)]      # 1096, 1107, 1118 : un coup par temps (accents)
        XE = [-52.0, -68.0, -84.0]                                       # Evan recule de 0,5 H à chaque coup
        E.face = 1; E.pose('touche_tombe_assis_sonne', k=0); E.warp(XE[0], 0)
        M.warp(XE[0] + 60, 2.0)                                          # Metallix arrive par la DROITE (il regarde à gauche)
        xm = contact_x(M, E, 'coup_de_genou', y=2.0)                     # où le genou touche Evan (image r15_7)
        E.play('sprint', fps=24, loop='loop'); E.warp(XE[0] - 34, 0); E.air = False
        path(E, [(D.f, E.x, 0.0), (F20[0], XE[0], 0.0)], e='out')        # il freine (sprint jusqu'à l'image où il s'arrête)
        M.pose('fonce_en_vol', k=1); M.face = -1; M.air = True; M.shadow = True
        M.warp(xm + 80, 8.0)
        path(M, [(D.f, xm + 80, 8.0), (F20[0] - 3, xm + 9, 3.0), (F20[0], xm, 2.0)], e='lin')
        M.trail_n = 4; M.trail_sil = (40, 30, 225); M.trail_alpha = 0.55; M.trail_step = 1   # images rémanentes rouges : la vitesse copiée
        z20 = 13.0
        cut('20a', 'PM', (XE[0] + xm) / 2 + 8, cam.cyg(z20) + 7, z20, hc=30, auto_hc=True)
        M.trail_n = 4
        handheld(P0[21] - D.f, amp=0.9, roll=0.5)
        S.thrusters(M, 10, power=1.2, size=0.34)
        sfx('tech/propulseurs/jet_air_comprime_03', 0.6, at=M, dur=0.6, fo=0.2)
        yield from D.until(frame=F20[0] - 3)
        M.pose('coup_de_genou'); M.air = True
        sfx('combat/whoosh/whoosh_lourd_02', 0.6, f=F20[0], at=M)
        yield from D.until(frame=F20[0])
        E.pose('touche_tombe_assis_sonne', k=0); E.x = XE[0]; E.y = 0; E.air = False
        M.x = xm; M.y = 2.0
        hx, hy = contact(M, E, 'coup_de_genou', 3, 'red', ang=180, label='genou')
        tint(E, 'RBRS')
        D.fx('smear', 5, 'over', x=M.x - 3, y=hy, r=12, w=5, a0=-30, a1=40, scheme='red', face=-1)
        sfx('combat/coups/coup_poing_lourd_06', 0.95, at=E, imp=True)
        sfx('combat/coups/coup_ventre_02', 0.8, at=E, imp=True)
        freeze(3)
        yield 3
        # Evan recule ; Metallix se pose et avance d'un pas en armant (arme_son_poing), puis direct
        D.go(D.move(E, x=XE[1], dur=7, e='out3'))
        cam.to(8, 'io', cx=(XE[1] + xm) / 2 - 4)
        M.pose('arme_son_poing'); M.air = False; M.y = 0.0
        ex0 = E.x; E.x = XE[1]
        xm2 = contact_x(M, E, 'direct_en_fente', y=0.0)
        E.x = ex0
        D.go(D.move(M, x=xm2 - 7, dur=4, e='out'))
        yield 4
        D.go(D.move(M, x=xm2, dur=F20[1] - D.f, e='in'))
        yield from D.until(frame=F20[1])
        # -------------------------------------------------------------- 20b. GP x2 + image blanche : direct
        M.pose('direct_en_fente', k=2); M.x = xm2
        E.x = XE[1]
        cut('20b', 'GP', (E.x + M.x) / 2 - 2, E.y + 17, 26.0, hc=18)
        white(1)
        hx, hy = contact(M, E, 'direct_en_fente', 3, 'red', ang=180, label='direct')
        tint(E, 'RBRS')
        sfx('combat/coups/coup_poing_lourd_07', 0.95, at=E, imp=True)
        sfx('combat/metal/metal_masse_01', 0.7, at=E, imp=True)
        freeze(3)
        yield 3
        D.go(D.move(E, x=XE[2], dur=7, e='out3'))
        cam.to(8, 'io', cx=(XE[2] + xm2) / 2 - 10)
        M.pose('arme_son_poing')
        ex0 = E.x; E.x = XE[2]
        xm3 = contact_x(M, E, 'second_direct', y=0.0)
        E.x = ex0
        D.go(D.move(M, x=xm3 - 6, dur=4, e='out'))
        yield 4
        D.go(D.move(M, x=xm3, dur=F20[2] - D.f, e='in'))
        yield from D.until(frame=F20[2])
        # -------------------------------------------------------------- 20c. TGP + noir et blanc : le direct final
        M.pose('second_direct', k=1); M.x = xm3
        E.x = XE[2]
        cut('20c', 'TGP', (E.x + M.x) / 2 - 3, E.y + 20, 42.0, hc=14)
        hx, hy = contact(M, E, 'second_direct', 4, 'red', ang=180, label="direct final : Evan s'envole")
        nb_frames(hx, hy, 180)
        tint(E, 'RRBRSSS')
        D.fx('smear', 6, 'over', x=M.x - 4, y=hy, r=14, w=6, a0=-25, a1=35, scheme='red', face=-1)
        D.fx('debris', 30, 'over', x=E.x, y=4, n=14, speed=0.05 * U(), ang=160, spread=50, pal='rock', g=0.004 * U())
        cam.shake(48, 15)
        sfx('combat/coups/coup_tres_lourd_kungfu_01', 1.0, at=E, imp=True)
        sfx('combat/coups/coup_poing_tres_lourd_04', 0.85, at=E, imp=True)
        sfx('combat/metal/metal_masse_04', 0.6, at=E, imp=True)
        sfx('puissance/grondements/tremblement_01', 0.55, start=3.0, dur=1.0, fi=0.02, fo=0.7, align=False, imp=True)
        freeze(7)
        yield 7
        # projection : Evan part en arrière (touché, r15_7), vol bas, retombe sur les fesses (r15_8 -> r15_11), glisse, reste assis
        M.trail_n = 0
        x0 = E.x
        arc_path(E, D.f, D.f + 11, (x0, 0.0), (x0 - 58, 0.0), 9.0, e='out')
        sfx('combat/whoosh/whoosh_lourd_01', 0.6, at=E)
        yield 2
        # -------------------------------------------------------------- 20d. PM -> PL : recul x0,5 qui accompagne l'envol
        cut('20d', 'PM -> PL', E.x - 12, cam.cyg(12.0) + 7, 12.0, hc=30, auto_hc=True)
        handheld(P0[21] - D.f, amp=0.7, roll=0.4, seed=5)
        cam.to(12, 'out', z=6.0, cx=-95.0, cy=cam.cyg(6.0) + 7)
        E.trail_n = 3; E.trail_sil = (250, 250, 255); E.trail_alpha = 0.3; E.trail_step = 1
        yield 9
        E.trail_n = 0
        frames_at(E, 'touche_tombe_assis_sonne', [(D.f, 1), (D.f + 3, 2), (D.f + 6, 3), (D.f + 10, 4)])
        D.go(D.move(E, dx=-22, dur=12, e='out3'))
        S.dusty(E, 10, every=2, k='skid', back=-2)
        decal('cour', 'sillon', E.x, 0, -26)
        sfx('combat/chutes/chute_corps_sol_04', 0.9, at=E)
        sfx('combat/chutes/glissade_terre_03', 0.7, f=D.f + 2, at=E)
        yield 4
        M.pose('garde'); M.face = -1                                      # 8 images après le dernier coup : en garde
        yield 10
        E.pose('etourdi_etoiles')                                         # image fixe (assis, sonné, étoiles)
        X_EV_SOL = E.x
        yield from D.until(frame=1170)
        M.pose('saute'); M.air = True                                     # il décolle (propulseurs) : il réapparaît au plan 21
        S.thrusters(M, P0[21] - D.f + 2, power=1.5, size=0.38)
        t_m20 = D.go(D.move(M, y=120.0, dur=P0[21] - D.f - 1, e='in'))
        dust(M.x, 0, 'dust_m', vx=0.0, layer='under', dur=16)
        sfx('tech/propulseurs/reacteur_decollage_01', 0.45, start=0.4, dur=0.9, fi=0.05, fo=0.3, align=False, at=M)

        # -------------------------------------------------------------- 21. PE en plongée : il se pose au milieu d'eux
        yield from plan(21)
        t_m20.alive = False
        set_view('plongee')
        show(E, K, M, L, A)
        E.pose('etourdi_etoiles'); E.face = 1; E.x = X_EV_SOL; E.y = 0
        K.pose('sonne_etoiles'); K.face = 1; K.x = X_PIL + 13; K.y = 0
        A.pose('a_terre_sur_le_dos'); L.pose('a_plat_ventre', k=2)
        M.pose('vol'); M.face = -1; M.x = -70.0; M.y = 100.0; M.air = True; M.shadow = True
        cut('21', 'PE plongée', -262, de.cy_plongee(3.45, 0.72), 3.45, hc=560)   # cadrée sur le groupe (Luna, à droite, sort du cadre)
        cam.to(60, 'io', hc_base=480, cy=de.cy_plongee(3.6, 0.77), z=3.6, cx=-258)
        path(M, [(D.f, -70.0, 100.0), (D.f + 50, X_MET_POSE, 0.0)], e='out')    # descend vers le centre du groupe
        S.thrusters(M, 52, power=1.0)
        de.feuilles(D, 60, X_MET_POSE, 4, 0, n=18, souffle=2.6, vent=0.15, chute=0.18, etendue=(70, 8, 110), vue='plongee', delay=20)
        sfx('puissance/vent/souffle_propulseur_01', 0.6, dur=2.4, fi=0.3, fo=0.6, at=M)
        sfx('puissance/grondements/grondement_fond_01', 0.4, dur=2.0, fi=0.4, fo=0.8, align=False)
        sfx('ambiance/papier/feuilles_qui_volent_02', 0.45, start=1.0, dur=2.0, fi=0.2, fo=0.6)
        yield 50
        M.play('se_pose', fps=6, loop='once', air=False); M.y = 0
        dust(M.x + 6, 0, 'dust_m', vx=0.6, dur=16); dust(M.x - 6, 0, 'dust_m', flip=True, vx=-0.6, dur=16)
        sfx('tech/pas_robot/robot_ecrase_sol_01', 0.2, at=M, tag='loin')   # plan large : lointain (passe-bas)

        # -------------------------------------------------------------- 22. GP contre-plongée « Merci pour la vitesse. »
        yield from plan(22)
        set_view('cour')
        show(M)
        M.pose('face_tete_haute'); M.face = 1; M.x = X_MET_POSE; M.y = 0; M.air = False; M.sx = M.sy = 1.0
        S.rim(M, '#cfe6ff', amt=0.9, light=(0.0, 1.0), width=1, halo=0.45)
        S.core(M, 0.95, dur=2)
        S.eyes(M, 0.8, dur=2)
        z22 = 38.0
        cut('22', 'GP contre-plongée', M.x, 23.5, z22, hc=2)             # de la taille au-dessus de la tête ; horizon bas
        cam.to(84, 'lin', z=39.2)
        sfx('tech/propulseurs/reacteur_vaisseau_grave_02', 0.35, dur=2.6, fi=0.2, fo=0.8, at=M)
        yield 10
        sub('metallix', 'Merci pour la vitesse.', 'assets/sfx/voix/metallix/metallix_grave_02.wav', f_end=P0[23])

        # -------------------------------------------------------------- 23. GP Ink dans la fenêtre brisée de #général
        yield from plan(23)
        set_view('facade')
        show(I)
        I.x = -6.0; I.y = 0.0; I.face = 1; I.shadow = False
        I.pose('reflexion_de_face')                                       # yeux ouverts, main à la paume cyan : il analyse
        z23 = 38.0
        cx, cy = frame_on(I, z23, sx=0.34, eye=0.36)
        cut('23', 'GP', cx, cy, z23, hc=28)
        de.premier_plan(D, 86, 'facade', 'crepuscule', mise_au_point=('avant', 0, 8, 30))
        D.fx('shade', 86, 'top', y0=0.64, y1=0.97, amt=0.55)              # le bas du plan assombri derrière le sous-titre clair
        yield 14
        sub('ink', 'Il copie ce qui le touche. Un par un.', 'voix/raven_1', f_end=P0[24], **SUBR)
        yield 46
        D.fx('flare', 16, 'over', x=29.0, y=34.0, size=60, scheme='cyan')   # reflet cyan sur l'éclat de vitre
        sfx('ambiance/papier/page_tournee_02', 0.25)

        # -------------------------------------------------------------- 24. TGP Evan un genou à terre
        yield from plan(24)
        set_view('cour')
        show(EA)
        EA.x = X_EV_SOL; EA.y = 0; EA.face = 1; EA.pose('un_genou_a_terre')
        z24 = 30.0
        cx = EA.x - (0.70 - 0.5) * W / z24
        cy = EA.y + (0.80 - 0.5) * H / z24                               # le genou au sol au-dessus du bloc du sous-titre
        cut('24', 'GP', cx, cy, z24, hc=14)
        cam.to(88, 'lin', z=31.2)
        yield 2
        sub('evan', 'Putain… elle est solide, la boîte de conserve.', 'voix/evan_1', f_end=P0[25], x=770, maxw=1320)

        # -------------------------------------------------------------- 25a. PE : il lève la main
        yield from plan(25)
        show(EA, K, M, L, A)
        S.rim(M, '#cfe6ff', amt=0.85, light=(1.0, 0.7), width=1, halo=0.4)
        M.pose('neutre'); M.face = 1; M.x = X_MET_POSE; M.y = 0; M.sx = M.sy = 1.0; M.air = False
        S.core(M, 0.8, dur=1); S.eyes(M, 0.7, dur=1)
        EA.pose('un_genou_a_terre'); EA.x = X_EV_SOL; EA.face = 1
        K.pose('sonne_etoiles'); K.x = X_PIL + 13
        z25 = 4.6
        cut('25a', 'PE', X_MET_POSE + 4, cam.cyg(z25) + 6, z25, hc=36, auto_hc=True)
        cam.to(22, 'lin', zmul=1.03)
        de.premier_plan(D, 22, 'cour', 'crepuscule', objets=[('pupitre', 0.04, 0.62, False, 1.08)])
        yield 6
        M.play('leve_la_main', fps=8, loop='once')
        sfx('tech/servos/servo_gros_90deg_a', 0.45, at=M)
        yield 6
        lr, lh = M.sh.lead_point(M.gk, M.faces, M.air)
        palm = (M.x + M.face * lr, M.y + lh)
        tx_, ty_ = EA.x, EA.y + 12.0                                       # elle visera Evan
        ang_aim = math.degrees(math.atan2(ty_ - (palm[1] + 6), tx_ - palm[0]))
        f_sp = D.f
        spear1 = S.spear(M, dur=1628 - D.f, palm=palm, up=6.0, ang=90.0, ang_to=ang_aim, turn=(44, 60), length=34, form=30)
        spear1['keep'] = True
        sfx('puissance/charge/montee_puissance_07', 0.7, dur=2.6, fi=0.1, fo=0.4)
        sfx('puissance/electricite/arc_continu_01', 0.35, f=D.f + 10, dur=3.2, fi=0.3, fo=0.5)
        # -------------------------------------------------------------- 25b. GP : la main, la lance se forme (filaments aspirés)
        yield from D.until(frame=1534)
        cut('25b', 'GP main + lance', palm[0] + 10, palm[1] + 16, 20.0, hc=18, keep=(spear1,))
        cam.to(55, 'lin', zmul=1.04, cx=palm[0] + 16, cy=palm[1] + 11)
        yield from D.until(frame=f_sp + 44)
        M.pose('main_tendue_tete_basse')                                 # il baisse la tête : il vise la bande à terre
        sfx('tech/servos/servo_moyen_45deg', 0.4, at=M)
        # -------------------------------------------------------------- 25c. contrechamp : Evan à terre, la pointe de la lance sur lui
        yield from D.until(frame=1589)
        cut('25c', 'PM contrechamp', EA.x - 24, cam.cyg(14.0) + 9, 14.0, hc=24, keep=(spear1,))
        cam.to(39, 'lin', zmul=1.05)
        EA.mul = (0.86, 0.86, 1.12)                                       # lueur rouge de la lance sur lui
        sfx('puissance/electricite/gresillement_01', 0.3, dur=1.2, fo=0.3)
        # -------------------------------------------------------------- 25d. il fonce vers la caméra, sur le temps fort
        F25 = int(round(tf(59.878)))                                     # 1628 : accent (temps fort 164)
        yield from D.until(frame=F25)
        EA.mul = None
        D.stop_fx(spear1)
        M.pose('face_vol_griffes'); M.face = 1; M.air = True; M.y = 6.0
        eps = M.sh.eye_points(M.gk, M.faces, M.air)
        ex = sum(p[0] for p in eps) / len(eps); ey = sum(p[1] for p in eps) / len(eps)
        de_ = abs(eps[0][0] - eps[1][0]) if len(eps) > 1 else 4.0
        lr, lh = M.sh.lead_point(M.gk, M.faces, M.air)
        z0d = 7.0
        cut('25d', 'PM -> TGP (il fonce)', M.x + ex, M.y + 18.0, z0d, hc=24)
        for a in (L, A):                                                  # hors champ : on peut les retirer (jamais un perso visible)
            if not on_screen(a, margin=40): a.visible = False
        S.eyes(M, 1.0, dur=4, streak=1.0)
        S.core(M, 1.0, dur=4)
        n25 = F_NOIR - D.f
        S.thrusters(M, n25 + 2, power=1.8, size=0.42)
        spear2 = D.fx('spear', n25 + 1, 'over', attach=M, off=(lr - 1.0, lh + 5.0), anchor='back', ang=ang_aim, len=34.0, w=4.2,
                      form=2, palm=(M.x + lr, M.y + lh), scheme='chaos', fadeout=1)
        D.fx('lines_r', n25, 'screen', sx=W / 2, sy=H * 0.45, n=60, inner=0.35, alpha=0.6, fadein=4)
        sfx('tech/propulseurs/reacteur_decollage_01', 0.55, start=0.3, dur=0.74, fi=0.3, fo=0.02, align=False)
        sfx('combat/whoosh/whoosh_lourd_01', 1.0, f=F_NOIR - 1)
        sfx('combat/whoosh/dash_ultra_rapide_03', 0.6, f=F_NOIR - 8)
        s_end = 1.8
        z_end = 0.72 * W / ((de_ + 3.0) * s_end)                          # les yeux : >= 70 % de la largeur à la dernière image
        c0 = (cam.cx, cam.cy)
        f0 = D.f

        def dash():
            for i in range(1, n25 + 1):
                u = i / n25
                s = 1.0 + (s_end - 1.0) * ease(u, 'in')                   # il grandit plus vite que le décor : il fonce vers nous
                M.sx = M.sy = s
                M.y = 6.0 + 4.0 * ease(u, 'io')
                spear2['off'] = ((lr - 1.0) * s, (lh + 5.0) * s)
                spear2['p']['len'] = 34.0 * s; spear2['p']['w'] = 4.2 * s
                spear2['p']['palm'] = (M.x + lr * s, M.y + lh * s)
                exw, eyw = M.x + M.face * ex * s, M.y + ey * s
                k = ease(min(1.0, u * 1.25), 'io')
                cam.cx = c0[0] + (exw - c0[0]) * k
                cam.cy = c0[1] + (eyw - c0[1]) * k
                cam.z = z0d * (z_end / z0d) ** (u ** 1.5)
                if i % 3 == 0: cam.shake(4 + 10 * u, 4)
                if i == n25 - 5: D.zoomblur(exw, eyw, 0.10, 5)
                yield 1
        cam.free(); cam.tw.clear()
        now(dash(), 'fx')

        # -------------------------------------------------------------- 26. carton (coupe au noir sur l'accent)
        yield from plan(26)
        D.bg = dict(kind='void', top='#000000', bottom='#000000')
        D.decals = ()
        for a in ALL: a.visible = False
        M.sx = M.sy = 1.0
        D.post.pop('hud', None)
        cut('26', 'carton', 0, 0, 4)
        D.fx('streak', N - F_NOIR, 'top', x=-215.0, y=16.0, x2=215.0, y2=16.0, w=9.0, scheme='red', alpha=0.55)   # trait rouge : l'écho des yeux
        D.ui('big_text', N - F_NOIR, text='LE GRAND RAID', y=H * 0.44, size=170, font='anton', fill='#f6f2f4', stroke=8,
             stroke_fill='#3a0006', mode='plain', fin=1, fout=1, spacing=6)
        D.ui('big_text', N - F_NOIR, text="scène d'essai", y=H * 0.60, size=58, font='montm', fill='#cfc8cc', stroke=0,
             stroke_fill='#000000', mode='plain', fin=1, fout=1)
        yield N

    D.run(main())
    TL['avertissements'] += [w.strip() for w in D.warnings]
    # garde-fou : aucune image « à éviter » du catalogue (tête en bas, perso invisible…) à l'écran, même dans une animation
    from engine.sprites import sheet as _sheet
    seen = {}
    for fr_ in D.frames:
        for a in fr_['actors']:
            why = _sheet(a['sheet']).cat.avoid.get(a['gk'])
            if why is not None: seen.setdefault((a['sheet'], a['gk'], why), []).append(fr_['f'])
    for (sh_, gk_, why), fs in sorted(seen.items()):
        msg = f'[garde-fou à éviter] {sh_}.{gk_} ({why}) affichée aux images {fs[:8]}{"…" if len(fs) > 8 else ""}'
        print('  ' + msg); TL['avertissements'].append(msg)
    return D


# ------------------------------------------------------------------------------------------- son
def decode_music():
    os.makedirs(WORK, exist_ok=True)
    wav = os.path.join(WORK, 'orbital_colossus_48k.wav')
    if not os.path.exists(wav):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', MUSIC, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_f32le', wav], check=True)
    return wav


def env_db(keys, n, sr):
    """enveloppe de gain (linéaire) à partir de points (image, dB) interpolés en dB"""
    t = np.arange(n) / sr * FPS
    fs = [k[0] for k in keys]; dbs = [k[1] for k in keys]
    return (10 ** (np.interp(t, fs, dbs) / 20.0)).astype(np.float32)


def rms50_db(x, a=0, b=None):
    """crête de la RMS glissante sur 50 ms (dB), sur l'intervalle d'échantillons [a, b)"""
    import numpy as _np
    seg = x[a:b]
    if seg.ndim == 2: seg = (seg ** 2).mean(1)
    else: seg = seg ** 2
    w = int(0.05 * 48000)
    if len(seg) < w: return -120.0
    c = _np.convolve(seg, _np.ones(w, _np.float32) / w, mode='valid')
    return 10 * math.log10(max(float(c.max()), 1e-12))


# niveaux cibles des coups dans le mixage final (crête RMS 50 ms, bus des effets, avant limiteur) : la puissance s'entend
IMPACT_DB = {1: -19.0, 2: -16.0, 3: -12.0, 4: -9.0}
VOICE_DB = -17.5             # crête RMS 50 ms des petites voix (≈ +10/12 dB au-dessus de la musique sous la réplique)


def mix_audio(pk, out_wav, ceil_db=-2.0, lufs=-15.0):
    import soundfile as sf
    from scipy.signal import butter, sosfiltfilt
    from engine import audio
    SR = audio.SR
    d = pickle.load(open(pk, 'rb'))
    n = int(round(N / FPS * SR))
    ev = d['audio']
    voices = [e for e in ev if e['name'].startswith('voix/') or '/voix/' in e['name']]
    rest = [e for e in ev if e not in voices]
    imps, far, others = {}, [], []
    for e in rest:
        if e.get('imp') is not None: imps.setdefault(tuple(e['imp']), []).append(e)
        elif e.get('tag') == 'loin': far.append(e)
        else: others.append(e)
    for e in voices:
        if '/voix/metallix/' in e['name']: e['vol'] *= 0.7    # enregistrements plus forts que les petites voix du pack
    hp = butter(4, 40, 'high', fs=SR, output='sos')            # infrasons : ils ne s'entendent pas, ils déclenchent le side-chain
    lp_far = butter(4, 2000, 'low', fs=SR, output='sos')

    def HP(x): return sosfiltfilt(hp, x, axis=0).astype(np.float32)
    _, bus_v = audio.mix(voices, n)
    bus_o = HP(audio.mix(others, n)[1])
    bus_far = HP(sosfiltfilt(lp_far, audio.mix(far, n)[1], axis=0).astype(np.float32)) if far else np.zeros((n, 2), np.float32)
    bus_i = {k: HP(audio.mix(v, n)[1]) for k, v in imps.items()}
    # coupe nette des effets à la coupe au noir (fondu de 30 ms), silence pendant le carton ;
    # plan 15 : après l'arrêt sur image du 2e homing, 0,3 s de quasi-silence (les queues des impacts aussi)
    cut = int(F_NOIR / FPS * SR)
    fade = np.ones(n, np.float32); k = int(0.03 * SR)
    fade[cut:cut + k] = np.linspace(1, 0, k); fade[cut + k:] = 0
    fx_env = (fade * env_db([(0, 0), (781, 0), (783, -16), (790, -16), (795, 0), (N, 0)], n, SR))[:, None]
    # --- musique : un seul passage continu du morceau (MO -> MO + 55 s), automatisée
    x, sr = sf.read(decode_music(), dtype='float32', always_2d=True)
    s0 = int(round(MO * SR))
    mus = x[s0:s0 + n]
    if len(mus) < n: mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
    sos = butter(4, 380, 'low', fs=SR, output='sos')
    low = sosfiltfilt(sos, mus, axis=0).astype(np.float32)
    # intro grave : filtre qui s'ouvre (plans 1-4), la musique retient son souffle (plan 10), quasi-silence (plan 15),
    # elle se retire (plans 21-23) puis remonte
    lp_keys = [(0, 1.0), (150, 0.85), (210, 0.55), (252, 0.0), (469, 0.0), (476, 0.8), (535, 0.8), (536, 0.0),
               (781, 0.0), (783, 0.9), (792, 0.9), (800, 0.0), (1194, 0.0), (1236, 0.6), (1338, 0.6), (1410, 0.0)]
    t = np.arange(n) / SR * FPS
    w = np.interp(t, [k[0] for k in lp_keys], [k[1] for k in lp_keys]).astype(np.float32)[:, None]
    bed = mus * (1 - w) + low * w * 1.6
    # coupe au noir : la musique tombe à -60 dB en 100 ms (on ne garde que l'attaque de l'accent), puis silence
    g = env_db([(0, -40), (8, -16), (75, -7), (150, -5), (252, -2), (300, 0), (469, 0), (476, -9), (534, -9), (536, 0),
                (628, 0), (632, -3), (676, -3), (684, 0),                    # rafale : la musique laisse la place aux coups
                (780, 0), (782, -26), (790, -26), (800, -1), (810, 0), (1194, 0), (1240, -12), (1254, -13), (1338, -12),
                (1410, -4), (1424, -4), (1512, -2), (1560, 0), (1626, 0), (1630, 2.0), (F_NOIR, 2.0), (F_NOIR + 3, -60),
                (N, -90)], n, SR)
    # sous les petites voix SEULEMENT (de -60 ms à +250 ms après la fin du son) : -8 dB
    duck = np.zeros(n, np.float32)
    vwin = []
    for e in voices:
        p = audio.resolve(e['name'])
        if not p: continue
        info = sf.info(p)
        dv = info.frames / info.samplerate - e.get('start', 0.0)
        a = int(e['f'] / FPS * SR - 0.06 * SR); b = int(e['f'] / FPS * SR + (dv + 0.25) * SR)
        duck[max(0, a):min(n, b)] = 1.0
        vwin.append((max(0, a + int(0.06 * SR)), min(n, int(e['f'] / FPS * SR + dv * SR)), e['name']))
    kk = int(0.06 * SR)
    duck = np.convolve(duck, np.ones(kk) / kk, mode='same')
    gd = 10 ** (-8.0 * np.clip(duck, 0, 1) / 20.0)

    def sidechain(fx):
        """la musique laisse la place aux coups : -50 % au plus, maintien 120 ms, relâchement 250 ms"""
        env = np.abs(fx).max(1)
        win = int(0.012 * SR); pad = (-len(env)) % win
        e2 = np.maximum.reduceat(np.pad(env, (0, pad)), np.arange(0, len(env) + pad, win))
        hold = max(1, int(round(0.12 * SR / win)))
        e2 = np.array([e2[max(0, i - hold + 1):i + 1].max() for i in range(len(e2))], np.float32)
        o = np.zeros_like(e2); a = 0.0; rel = math.exp(-win / (0.25 * SR))
        for i, v in enumerate(e2):
            a = v if v > a else a * rel + v * (1 - rel); o[i] = a
        sc = 1.0 - 0.5 * np.clip(o / 0.6, 0, 1)
        return np.repeat(sc, win)[:n]

    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    gi = {kk_: 1.0 for kk_ in bus_i}
    gv = 0.75
    for it in range(4):
        fx = (bus_o + bus_far + sum(gi[kk_] * b_ for kk_, b_ in bus_i.items())) * fx_env
        music = bed * (0.62 * g * gd * sidechain(fx))[:, None]
        y = music + fx * 0.85 + bus_v * gv
        G = 10 ** ((lufs - meter.integrated_loudness(y)) / 20.0)
        # coups : chaque coup (toutes ses couches) au niveau de sa puissance ; voix : médiane à VOICE_DB
        for kk_, b_ in bus_i.items():
            f_imp = TL['impacts'][kk_[0]]['image'] if kk_[0] < len(TL['impacts']) else 0
            a_ = max(0, int((f_imp - 2) / FPS * SR)); b2 = min(n, int((f_imp + 10) / FPS * SR))
            lvl = rms50_db(G * 0.85 * gi[kk_] * b_ * fx_env, a_, b2)
            gi[kk_] = float(np.clip(gi[kk_] * 10 ** ((IMPACT_DB[kk_[1]] - lvl) / 20.0), 0.15, 8.0))
        lv = [rms50_db(G * gv * bus_v, a_, b2) for (a_, b2, _) in vwin if b2 > a_]
        if lv: gv *= 10 ** ((VOICE_DB - float(np.median(lv))) / 20.0)
    fx = (bus_o + bus_far + sum(gi[kk_] * b_ for kk_, b_ in bus_i.items())) * fx_env
    sc = sidechain(fx)
    music = bed * (0.62 * g * gd * sc)[:, None]
    y = music + fx * 0.85 + bus_v * gv
    G = 10 ** ((lufs - meter.integrated_loudness(y)) / 20.0)
    y = y * G
    pre = y.copy()
    y = audio.limit(y, ceil=10 ** (ceil_db / 20.0))
    sf.write(out_wav, y, SR, subtype='PCM_24')
    # rapport : niveaux par coup, voix, réduction du limiteur sur les voix
    rep = dict(impacts=[], voix=[], gain_voix=round(20 * math.log10(gv), 2))
    for kk_, b_ in sorted(bus_i.items()):
        imp = TL['impacts'][kk_[0]]
        a_ = max(0, int((imp['image'] - 2) / FPS * SR)); b2 = min(n, int((imp['image'] + 10) / FPS * SR))
        mus_l = rms50_db(G * music, a_, b2)
        rep['impacts'].append(dict(image=imp['image'], puissance=kk_[1], effets_db=round(rms50_db(G * 0.85 * gi[kk_] * b_ * fx_env, a_, b2), 1),
                                   musique_db=round(mus_l, 1), gain_couches_db=round(20 * math.log10(gi[kk_]), 1)))
        imp['niveau_rms50_db'] = rep['impacts'][-1]['effets_db']
    lim = []
    for (a_, b2, nm) in vwin:
        if b2 <= a_: continue
        lv = rms50_db(G * gv * bus_v, a_, b2)
        red = rms50_db(pre, a_, b2) - rms50_db(y, a_, b2)
        rep['voix'].append(dict(image=round(a_ / SR * FPS), fichier=nm, voix_db=round(lv, 1), musique_db=round(rms50_db(G * music, a_, b2), 1),
                                limiteur_db=round(red, 2)))
        lim.append(red)
    # sons de mouvement : bande 300-6000 Hz (haut-parleur de téléphone), au-dessus de la musique ?
    bp = butter(4, [300, 6000], 'band', fs=SR, output='sos')
    fxb = sosfiltfilt(bp, G * 0.85 * fx, axis=0); mub = sosfiltfilt(bp, G * music, axis=0)
    rep['mouvements'] = []
    for e in others:
        if not any(k_ in e['name'] for k_ in ('whoosh', 'dash_')): continue
        a_ = max(0, int(e['f'] / FPS * SR)); b2 = min(n, a_ + int(0.4 * SR))
        rep['mouvements'].append(dict(image=round(e['f'], 1), fichier=e['name'], effets_300_6000_db=round(rms50_db(fxb, a_, b2), 1),
                                      musique_300_6000_db=round(rms50_db(mub, a_, b2), 1)))
    TL['mixage'] = rep
    print('mixage :', audio.report(y), f'| plafond {ceil_db} dBFS | voix x{gv:.2f} ({rep["gain_voix"]} dB) ; limiteur sur les voix : max {max(lim or [0]):.2f} dB')
    for r in rep['impacts']:
        print(f"   coup {r['image']:5d} p{r['puissance']} : effets {r['effets_db']:6.1f} dB  musique {r['musique_db']:6.1f} dB  (couches {r['gain_couches_db']:+.1f} dB)")
    for r in rep['mouvements']:
        print(f"   mouvement {r['image']:7.1f} {r['fichier'].split('/')[-1]:24s} : {r['effets_300_6000_db']:6.1f} dB contre musique {r['musique_300_6000_db']:6.1f} dB (300-6000 Hz)")
    for r in rep['voix']:
        print(f"   voix {r['image']:5d} {r['fichier'].split('/')[-1]:22s} : {r['voix_db']:6.1f} dB  musique {r['musique_db']:6.1f} dB  limiteur {r['limiteur_db']:.2f} dB")
    TL['musique'] = dict(fichier=os.path.relpath(MUSIC, ROOT), titre='Space Boss Battle Theme (Orbital Colossus)', auteur='Matthew Pablo',
                         licence='CC-BY 3.0', debut_dans_le_morceau_s=MO, fin_dans_le_morceau_s=round(MO + F_NOIR / FPS + 0.1, 3),
                         bpm=BPM, relance_plan11=dict(image=536, morceau_s=23.457, note='1er temps de la mesure 17'),
                         coupe_au_noir=dict(image=F_NOIR, morceau_s=60.604, note='accent le plus fort de la fenêtre 57-62 s ; musique à -60 dB en 100 ms'))
    return out_wav


def measure(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    txt = r.stderr
    I = TP = None
    for line in txt.splitlines()[::-1]:
        s = line.strip()
        if s.startswith('I:') and I is None: I = float(s.split()[1])
        if s.startswith('Peak:') and TP is None: TP = float(s.split()[1])
    return I, TP


def mux(video, wav, out):
    tmp = out + '.part.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)


# ------------------------------------------------------------------------------------------- timeline, crédits
def export_timeline(D, path):
    TL['sons'] = []
    from engine import audio
    for e in sorted(D.audio, key=lambda e: e['f']):
        p = audio.resolve(e['name'])
        rel = os.path.relpath(p, ROOT) if p else None
        TL['sons'].append(dict(image=round(e['f'], 2), temps_s=round(e['f'] / FPS, 3), fichier=rel, volume=e['vol'], pan=round(e['pan'], 2),
                               debut_dans_le_fichier_s=round(e.get('start', 0.0), 3), duree_s=e.get('dur'),
                               coup=e['imp'][0] if e.get('imp') else None, traitement=e.get('tag')))
    nc = len(TL['coupes'])
    TL['film'] = dict(images=N, fps=FPS, duree_s=N / FPS, resolution='1920x1080', coupe_au_noir=F_NOIR, coupes=nc,
                      coupes_par_minute=round(nc / (F_NOIR / FPS / 60.0), 1))
    json.dump(TL, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('timeline ->', os.path.relpath(path, ROOT))


LICENCES = {'CC-BY 3.0': 'https://creativecommons.org/licenses/by/3.0/', 'CC-BY 4.0': 'https://creativecommons.org/licenses/by/4.0/'}


def write_credits(D, path):
    from engine import audio
    used = sorted({os.path.relpath(audio.resolve(e['name']), ROOT) for e in D.audio if audio.resolve(e['name'])})
    L = ["LE GRAND RAID — scène d'essai « Frappez-moi » — crédits", '',
         'MUSIQUE', "  « Space Boss Battle Theme (Orbital Colossus) » — Matthew Pablo (www.matthewpablo.com)",
         '    Licence : CC-BY 3.0 — https://creativecommons.org/licenses/by/3.0/',
         '    Page : https://opengameart.org/content/space-boss-battle-theme',
         f'    Passage utilisé : {MO:.3f} s -> {MO + F_NOIR / FPS:.3f} s du morceau (fichier original non modifié dans le dépôt ;',
         '    dans le film : extrait découpé, filtre grave en ouverture, volume automatisé, baissé sous les voix et les coups).', '',
         'PETITES VOIX (enregistrements des vidéos du serveur, pack de l\'utilisateur)']
    for u in used:
        if u.startswith('pack/references/son/petites_voix'): L.append('  ' + u)
    L += ['', 'BRUITAGES ET VOIX DE METALLIX (vrais enregistrements libres de droits, d\'après les catalog.json de assets/sfx)']
    for u in used:
        if not u.startswith('assets/sfx/'): continue
        key = os.path.splitext(os.path.relpath(u, paths.SFX))[0]
        e = CAT_SFX.get(key, {})
        lic = e.get('licence', '?')
        L.append(f'  {os.path.relpath(u, paths.SFX)}')
        L.append(f'    auteur : {e.get("auteur", "?")} — pack : {e.get("pack", "?")}')
        L.append(f'    licence : {lic} — source : {e.get("source", "?")}')
        if lic in LICENCES:
            mod = ('extrait découpé (silence de tête retiré), niveau modifié' if '/voix/' in u else
                   'extrait découpé, fondus et niveau modifiés, filtré (passe-haut 40 Hz' + (', passe-bas 2 kHz' if 'robot_ecrase_sol' in u else '') + ')')
            L.append(f'    texte de la licence : {LICENCES[lic]} — modifications : {mod}')
    L += ['', 'POLICES : Montserrat (Julieta Ulanovsky et al.), Anton (Vernon Adams), SIL Open Font License 1.1 — assets/fonts/CREDITS-POLICES.txt',
          'SPRITES : planches du pack de l\'utilisateur (voir catalogue/*.json, champ « planche »).',
          'DÉCOR : « la cour de l\'école en papier », peint par le moteur (engine/decor_ecole.py).', '']
    open(path, 'w', encoding='utf-8').write('\n'.join(L))
    print('crédits ->', os.path.relpath(path, ROOT), f'({len(used)} fichiers son)')


def main():
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    D = build()
    pk = os.path.join(OUT, 'essai.pk')
    D.save(pk)
    print(f'construction : {len(D.frames)} images, {len(D.audio)} évènements audio, {len(TL["impacts"])} impacts, '
          f'{len(TL["repliques"])} répliques, {len(TL["coupes"])} coupes, {len(TL["avertissements"])} avertissements')
    for w in TL['avertissements']: print('  !', w)
    if what == 'png':
        import cv2
        from engine import render
        od = os.path.join(OUT, 'controle'); os.makedirs(od, exist_ok=True)
        for f in [int(v) for v in sys.argv[2:]]:
            cv2.imwrite(os.path.join(od, f'f{f:04d}.png'), render.render_frame(D.frames[f]))
            print('  ->', os.path.join(od, f'f{f:04d}.png'))
        return
    wav = os.path.join(OUT, 'essai_mix.wav')
    lufs, ceil = -14.6, -2.0
    if what in ('all', 'mix'):
        mix_audio(pk, wav, ceil_db=ceil, lufs=lufs)
    export_timeline(D, os.path.join(OUT, 'timeline.json'))
    write_credits(D, os.path.join(OUT, 'CREDITS-ESSAI.txt'))
    if what != 'all': return
    from engine import render_all
    video = os.path.join(OUT, 'essai_video.mp4')
    render_all.render_film(pk, video, workers=2, chunk=120, crf=19)
    final = os.path.join(OUT, 'essai.mp4')
    for it in range(5):
        mux(video, wav, final)
        I, TP = measure(final)
        print(f'  après AAC : {I} LUFS, crête réelle {TP} dBTP (cible -15,0 ±0,3 LUFS ; plafond {ceil} dBFS)')
        if I is None or TP is None: break
        ok_i = -15.3 <= I <= -14.7; ok_tp = TP <= -1.0
        if ok_i and ok_tp: break
        if not ok_i: lufs += (-15.0 - I)
        if not ok_tp: ceil -= (TP + 1.2)
        mix_audio(pk, wav, ceil_db=ceil, lufs=lufs)
    TL['mesure_son'] = dict(lufs_integre=I, crete_reelle_dbtp=TP, mesure='ffmpeg ebur128 sur essai.mp4 (après encodage AAC)')
    export_timeline(D, os.path.join(OUT, 'timeline.json'))
    print('->', final)


if __name__ == '__main__':
    main()
