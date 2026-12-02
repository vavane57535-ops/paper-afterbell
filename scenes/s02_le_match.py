"""SCÈNE 2 « Le match » (story/structure.md §4, fiche 2) — Evan contre Erzo, vitesse contre force, au coucher du soleil.

  python3 -I scenes/s02_le_match.py            construit, mixe, rend -> out/film/s02.mp4 (+ s02_timeline.json, s02_credits.txt)
  python3 -I scenes/s02_le_match.py build      construction + timeline + crédits + mesures de rythme (quelques secondes)
  python3 -I scenes/s02_le_match.py png [f …]  images de contrôle
  python3 -I scenes/s02_le_match.py planches   planche-contact 2 images/s + rafales ±4 images autour des impacts

RYTHME (exigence n° 1 : « c'est lent, les chorégraphies manquent de testostérone ») et PUISSANCE (« on doit sentir la
puissance des coups, les projections, la rapidité ») : phrases tension -> rafale (un coup toutes les 6-10 images, les deux
camps attaquent, parent, esquivent) -> coup lourd (anticipation + la caméra pousse, coupe x2 + 1 image blanche, arrêt
6-9 images, secousse ±60, halo orange, éclats dans le sens du coup) -> PROJECTION suivie par la caméra (vol qui décélère,
atterrissage, glissade avec traînée de poussière et sillon) -> respiration courte jamais vide (vanne, provocation).
Recettes par poids : analysis/ref_combat.md §2.3 (tables FREEZE, PUSH, SHAKE, STAR, TINTS ci-dessous).
Vitesse : Evan disparaît et réapparaît de l'autre côté d'Erzo en 3 images (traînée, onde, lignes), dash de 4-8 images.
Le direct trop fort d'Erzo = recette « final » : 2 images blanches, secousse ±180 + dézoom, Evan traverse la cour et plie
un pilier du préau, la caméra le suit.
Musique : « Vilified » (Matthew Pablo, CC-BY 3.0) : le grand direct d'Erzo tombe sur le temps 192,89 s du morceau ; la
musique se COUPE net sur ce coup et revient dans le creux du morceau ; la homing attack tombe sur la relance (206,45 s).

Moteur : engine/kit.py (répliques, gros plans, mixage, timeline), engine/s02_match.py (viseur REC, force d'Erzo) ;
la chorégraphie (coups au pixel, réactions, caméra) est écrite ici (outils repris de scenes/essai.py).
"""
import os, sys, math, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import kit, decor_ecole as de, paths, ui
from engine import s02_match  # noqa: F401  (effets s02_rec, s02_force)
from engine.director import FPS, ease
from engine.camera import Cam
from engine.gfx import W, H

NOM = 's02'
MUSIC = 'assets/music/libres/05_bataille_epique/vilified.mp3'
T_PUNCH = 192.89          # temps du morceau (s) sur lequel tombe le grand direct d'Erzo (un temps fort, juste avant le creux)
T_HOMING = 206.45         # relance du morceau après le creux : la homing attack d'Evan
LUM = 'coucher'

# ------------------------------------------------------------------------------------------- PLAN-MASQUE
# La cour vue depuis l'entrée ; préau et gradins à GAUCHE (x < -188, piliers à x = -200, -345, …), tour au fond (x ≈ 0).
#   la bande sous le préau : Ink (-440, d 150, de dos devant ses logs)  Hanane (-330, d 110)  Darky (-300, d 70)
#   Ashura (apparaît à -280, d 100)   Sasaki (-250, d 25, filme)   Luna, arbitre (-185, d 45)
#   le terrain : Evan (60) contre Erzo (160) ; le combat dérive entre x = 0 et 350 ; le grand direct envoie Evan
#   vers la GAUCHE : il traverse la cour et s'écrase contre le pilier x = -200 (pilier_plie), juste devant Luna.
X_EVAN0, X_ERZO0 = 60.0, 160.0
X_PIL = -200.0
BANDE = dict(sasaki=(-250.0, 25.0, 1), darky=(-300.0, 70.0, 1), hanane=(-330.0, 110.0, 1), ink=(-440.0, 150.0, 1),
             luna=(-185.0, 45.0, 1), ashura=(-280.0, 100.0, 1))
HC = 33.0                 # hauteur debout d'un perso (unités monde) : les effets se mesurent en H (ref_combat §2.3)

# coups : clé -> (feuille, animation, index de contact, images avant le contact [(décalage, index)], après [(décalage, index)])
MV = {
    'e_kick':   ('E', 'coup_de_pied_haut', 2, [(-4, 0), (-2, 1)], [(3, 3), (6, 4)]),
    'e_tacle':  ('E', 'glissade_tacle', 2, [(-5, 0), (-2, 1)], [(2, 3), (4, 4), (7, 5), (10, 6)]),
    'e_jab':    ('EA', 'jab', 0, [(-3, 'G')], [(2, 1), (4, 2)]),
    'e_direct': ('EA', 'direct_appuye', 2, [(-5, 0), (-3, 1)], [(3, 3), (6, 4)]),
    'e_lat':    ('EA', 'coup_de_pied_lateral', 1, [(-3, 0)], [(3, 2), (6, 3), (8, 4)]),
    'k_jab':    ('K', 'direct_gauche', 3, [(-4, 1), (-2, 2)], [(3, 5), (6, 8)]),
    'k_jab2':   ('K', 'direct_rapide_b', 1, [(-3, 0)], [(3, 2), (5, 3)]),
    'k_grand':  ('K', 'grand_direct', 1, [(-5, 0)], [(4, 2), (7, 3), (9, 4)]),
    'k_grandb': ('K', 'grand_direct_b', 2, [(-6, 0), (-3, 1)], [(4, 3)]),
    'k_upper':  ('K', 'uppercut_tournoyant', 3, [(-7, 0), (-5, 1), (-3, 2)], [(4, 4)]),
    'k_pied':   ('K', 'coup_de_pied_avant', 1, [(-4, 0)], [(3, 2), (6, 3), (9, 5)]),
    # le combo 3 coups d'Evan (une seule animation, trois contacts : index 0, 5, 10 — catalogue evan_alt)
    'e_c1':     ('EA', 'combo_3_coups', 0, [(-3, 'G')], [(2, 1), (4, 2)]),
    'e_c2':     ('EA', 'combo_3_coups', 5, [(-4, 3), (-2, 4)], [(3, 6), (5, 7)]),
    'e_c3':     ('EA', 'combo_3_coups', 10, [(-4, 8), (-2, 9)], [(3, 11), (6, 12), (9, 13)]),
    'e_torn':   ('E', 'tornade', 2, [(-4, 0), (-2, 1)], [(3, 3), (5, 4), (7, 5), (9, 6), (11, 7)]),
    'k_ruade':  ('K', 'ruade_arriere', 2, [(-5, 0), (-3, 1)], [(3, 3), (6, 5), (9, 7)]),   # coup de pied de mule : DOS à la cible
}
REV = {'k_ruade'}         # coups portés vers l'arrière (le frappeur tourne le dos à la cible)
# recettes par poids (1 léger, 2 moyen, 3 lourd, 4 final) — analysis/ref_combat.md §2.3
FREEZE = {1: 2, 2: 4, 3: 7, 4: 9}                         # arrêt sur image (images)
PUSH = {1: 10.0, 2: 28.0, 3: 46.0, 4: 60.0}                # recul de la cible : 0,3 H / 0,85 H / 1,4 H / envol
PUSH_N = {1: 4, 2: 6, 3: 9, 4: 10}                         # … en n images (glissade qui décélère)
SHAKE = {1: (15, 4), 2: (30, 6), 3: (60, 9), 4: (110, 12)}  # secousse (px à 1080, images)
STAR = {1: 0.30, 2: 0.45, 3: 0.60, 4: 0.72}               # rayon de l'étoile en H (diamètre 0,6 / 0,9 / 1,2 / 1,45 H)
ZPUNCH = {1: 0.02, 2: 0.07, 3: 0.12, 4: 0.16}             # impulsion de zoom
TINTS = {1: 'R', 2: 'RWRSS', 3: 'RRWRSSS', 4: 'RRWWRSSS'}  # cycle de teinte de la victime (§2.2)
PASSE = {}               # repères des passes de construction (image du grand direct, de la homing, fin)


def _build(N, music_debut):
    D, S = kit.scene(images=N, vue='cour', lumiere=LUM)
    TL = D.kit['tl']
    TL.update(blancs=[], recadrages=[], phrases=[], notes=[])
    cam = D.cam
    CAT = kit.catalogue_sons()

    # ------------------------------------------------------------------ acteurs
    def act(key, x, face, d=0.0, pose=None, visible=True):
        a = kit.acteur(D, key, x, face=face, d=d, pose=pose, contour=True)
        a.visible = visible
        return a
    E = act('evan', X_EVAN0, 1, pose='neutre_profil')
    EA = act('evan_alt', X_EVAN0, 1, pose='garde_haute', visible=False)
    K = act('erzo', X_ERZO0, -1, pose='neutre_garde_profil')
    B = {}
    for k_, (x_, d_, f_) in BANDE.items():
        B[k_] = act(k_, x_, f_, d=d_)
    SK, DK, HN, IK, LN, AS = (B[k] for k in ('sasaki', 'darky', 'hanane', 'ink', 'luna', 'ashura'))
    SK.pose('trois_quarts_bras_tendu_droite'); SK.face = 1          # il tend le bras (le téléphone) vers le terrain
    DK.pose('poing_leve'); HN.pose('neutre_poings_sur_hanches'); IK.pose('de_dos'); LN.pose('bras_croises_mefiante')
    AS.pose('bras_croises'); AS.visible = False
    HOME = {a: (a.x, a.d, a.y) for a in (SK, DK, HN, IK, LN, AS)}
    EV = [E]
    OWN = {'evan': object(), 'erzo': object()}

    def ev(alt=False):
        """Evan visible = planche principale (E) ou complémentaire (EA, poings / garde / encaisse) ; même place, même sens"""
        want = EA if alt else E
        cur = EV[0]
        if want is not cur:
            for at in ('x', 'y', 'face', 'd', 'rot'): setattr(want, at, getattr(cur, at))
            want.air = cur.air; want.sil = want.mul = want.add = None
            want.trail_n = 0; cur.trail_n = 0
            want.visible = True; cur.visible = False
            EV[0] = want
        return want

    def sync():
        while True:
            v = EV[0]; h = EA if v is E else E
            h.x, h.y, h.face, h.d = v.x, v.y, v.face, v.d
            yield 1
    D.go(sync(), 'fx')

    def key_of(a): return 'erzo' if a is K else 'evan'

    def own(a):
        tok = object(); OWN[key_of(a)] = tok
        return tok

    def stance(a):
        if a is K: K.pose('neutre_garde_profil'); K.air = False; K.y = 0.0; K.rot = 0.0
        else:
            e = ev(True); e.pose('garde_haute'); e.air = False; e.y = 0.0; e.rot = 0.0

    # ------------------------------------------------------------------ outils (repris de scenes/essai.py)
    now = lambda gen, cat='act': kit.maintenant(D, gen, cat)

    def freeze(n):
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    SI = {}

    def pick(prefix):
        ks = sorted(k for k, e in CAT.items() if k.startswith(prefix) and not e.get('a_eviter'))
        if not ks: raise KeyError(prefix)
        i = SI.get(prefix, 0); SI[prefix] = i + 1
        return ks[(i * 7 + 3) % len(ks)] if len(ks) > 3 else ks[i % len(ks)]

    def sfx(name, vol=1.0, f=None, at=None, coup=None, **kw):
        if name.endswith('_') or name.endswith('/') or kit._cle_son(name)[1] is None: name = pick(name)
        return kit.sfx(D, name, vol, at=at, f=f, coup=coup, **kw)

    def U():
        return H / (cam.z * cam.zmul)

    def ccut(label, cx, cy, z, hc=30.0, roll=0.0, val='combat'):
        """COUPE franche : fin des effets posés dans le monde au plan précédent, caméra, note dans la timeline"""
        kit._annule_triche(D); untrick()
        for e in D.fxs:
            if e.get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in D.actors: a.trail_n = 0
        cam.free(); cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=False)
        D.kit['plan'] = val; D.kit['cadre'] = None
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=val, label=label, z=round(z, 2)))

    TRICK = {}

    def untrick():
        for a, (x, d, y) in TRICK.items(): a.x, a.d, a.y = x, d, y
        TRICK.clear()

    def gp(a, label, **kw):
        """gros plan (kit) d'un perso de la bande : ramené au plan 0 le temps du plan (triche annulée à la coupe suivante)"""
        untrick()
        r = kit.gros_plan(D, a, label=label, **kw)
        if a in HOME and a.d != 0:
            TRICK[a] = (a.x, a.d, a.y); a.d = 0.0; a.y = 0.0
        return r

    def white(n=1, delay=0):
        """image blanche plein écran : au plus une toutes les 3 s (garde-fou), 1-2 images"""
        f0 = D.f + delay
        if TL['blancs'] and f0 - TL['blancs'][-1]['image'] < 90:
            TL['notes'].append(f'blanc refusé à {f0} (trop près du précédent)'); return None
        TL['blancs'].append(dict(image=f0, images=n))
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    # teintes de la victime : R rouge plat #d40e22, W blanc crème, S sombre/violet, q/r variantes douces
    TINT = {'W': dict(sil=(247, 253, 253)), 'R': dict(sil=(34, 14, 212)), 'r': dict(mul=(0.78, 0.78, 0.78), add=(6, 4, 48)),
            'q': dict(mul=(0.88, 0.88, 0.88), add=(3, 2, 26)), 'S': dict(mul=(0.62, 0.55, 0.66), add=(10, 0, 10))}

    def tint(V, seq='RWRSS'):
        acts = (E, EA) if V in (E, EA) else (V,)

        def g():
            for c in seq:
                t_ = TINT[c]
                for v in acts: v.sil = t_.get('sil'); v.mul = t_.get('mul'); v.add = t_.get('add')
                yield 1
            for v in acts: v.sil = None; v.mul = None; v.add = None
        now(g(), 'fx')

    def dust(x, y, kind='dust_m', **kw):
        sc = kw.pop('scale', 1.0) * min(1.0, 7.0 / (cam.z * cam.zmul))
        return D.fx('puff', kw.pop('dur', 16), kw.pop('layer', 'over'), x=x, y=y, kind=kind, scale=sc, **kw)

    def hitfx(Vic, hx, hy, power, scheme, ang, d=1, att=None):
        """recette du poids (ref_combat §2.3) : étoile à la taille du perso, étincelles DANS LE SENS DU COUP, arc du frappeur,
        poussière aux pieds (moyen+), onde + halo orange derrière la victime (lourd+), lignes radiales (final)"""
        u = U()
        r = STAR[power] * HC
        D.fx('hit', 4 + power, 'under', x=hx, y=hy, r=r, scheme=scheme, ang=ang, n=11, streaks=4 + 3 * power)
        D.fx('sparks', 8 + 2 * power, 'over', x=hx, y=hy, n=4 + 4 * power, speed=(0.010 + 0.005 * power) * u, scheme=scheme,
             ang=ang, spread=50, g=0.0012 * u)
        if power >= 2:
            D.fx('sparks', 6, 'over', x=hx, y=hy, n=3 + 2 * power, speed=0.022 * u, scheme='white', ang=ang, spread=30, g=0.0)
            rr = HC * (0.30 + 0.08 * power)
            D.fx('smear', 3 + power // 2, 'over', x=hx - d * rr * 0.85, y=hy, r=rr, w=HC * 0.09, a0=-38, a1=38,
                 scheme=('blue' if att is not K else 'red'), face=d, alpha=0.6)
            D.fx('puff', 12, 'under', x=Vic.x, y=0, kind='dust_s', scale=0.8, vx=d * 0.5)
        if power >= 3:
            D.fx('ring', 7 + power, 'under', x=hx, y=hy, r0=0.1 * HC, r1=(0.5 + 0.15 * power) * HC, flat=1.0, width=2.0, alpha=0.75)
            D.fx('s02_force', 4 + power, 'under', x=Vic.x + d * 4, y=Vic.y + HC * 0.5, r=HC * 0.95, amt=0.8, rings=0)
        if power >= 4 and cam.z * cam.zmul < 12:       # (en gros plan, une 2e étoile mangerait tout le cadre)
            D.fx('hit', 8, 'under', delay=3, x=hx, y=hy, r=r * 1.4, scheme=scheme, ang=ang, n=9, streaks=10)
            D.fx('lines_r', 8, 'screen', delay=1, x=hx, y=hy, n=60, inner=0.34, alpha=0.6, fadeout=5)
        a_, n_ = SHAKE[power]
        cam.shake(a_, n_)
        cam.punch(ZPUNCH[power])
        Vic.jit = 0.6 + 0.5 * power

    def blockfx(hx, hy, power, ang):
        u = U()
        D.fx('hit', 4, 'under', x=hx, y=hy, r=(0.25 + 0.06 * power) * HC, scheme='white', ang=ang, n=8, streaks=5)
        D.fx('sparks', 10, 'over', x=hx, y=hy, n=12 + 4 * power, speed=0.018 * u, scheme='white', ang=ang + 180, spread=110,
             g=0.0015 * u)
        D.fx('ring', 7, 'under', x=hx, y=hy, r0=0.1 * HC, r1=(0.5 + 0.1 * power) * HC, flat=1.0, width=2.0, alpha=0.6,
             color=(255, 240, 220))
        cam.shake(12 + 8 * power, 6); cam.punch(0.04)

    def place_contact(Att, Vic, mv_anim, c, lo=3, side=None, far=110.0):
        """x où placer Att pour que l'image de contact touche Vic AU PIXEL (premier recouvrement >= lo px, en avançant de
        loin par pas de 0,25)"""
        an = Att.sh.anim(mv_anim); gk = an['frames'][c]
        air = Att.air if an.get('ancre') is None else an.get('ancre') == 'centre'
        x0 = Att.x; best = None
        for k in range(int(far * 4)):
            Att.x = Vic.x + side * (far - k * 0.25)
            if S.contact_px(Att, gk, an['faces'], air, Vic) >= lo:
                best = Att.x; break
        Att.x = x0
        return best if best is not None else Vic.x + side * 14.0

    def gap_px(a, b):
        return S.contact_px(a, a.gk, a.faces, a.air, b)

    def keep_clear(key, other, n, step=0.5):
        def g():
            for _ in range(n):
                mover = K if key == 'erzo' else EV[0]
                o = other() if callable(other) else other
                side = 1 if mover.x >= o.x else -1
                k = 0
                while gap_px(mover, o) > 0 and k < 120:
                    mover.x += side * step; k += 1
                yield 1
        return D.go(g())

    def tmove(key, x1, dur, e='out', y1=None):
        """déplacement annulé dès qu'un autre coup reprend la main sur ce perso (jeton OWN)"""
        tok = OWN[key]

        def g():
            a = K if key == 'erzo' else EV[0]
            x0, y0 = a.x, a.y
            for i in range(1, max(1, dur) + 1):
                if OWN[key] is not tok: return
                a = K if key == 'erzo' else EV[0]
                u = ease(i / max(1, dur), e)
                a.x = x0 + (x1 - x0) * u
                if y1 is not None: a.y = y0 + (y1 - y0) * u
                yield 1
        return now(g())

    def keys(a, anim, seq, tok, key, air=None):
        """joue des images choisies d'une animation (une seule fois) ; 'G' = garde ; 'S' = stance à la fin"""
        def g():
            last = 0
            for (t, k) in seq:
                if t > last:
                    yield t - last; last = t
                if OWN[key] is not tok: return
                if k == 'G': ev(True).pose('garde_haute')
                elif k == 'S': stance(a)
                else:
                    if a in (E, EA) and EV[0] is not a: ev(a is EA)
                    if a.frames is not a.sh.anim(anim)['frames'] or a.fps != 0: a.play(anim, fps=0, loop='once', air=air)
                    a.t = float(k); a._set()
            yield 1
        return now(g())

    def contact_c(A, V):
        """centre (monde) de la zone où les masques de A et V se recouvrent (repris de moves.contact_px) ; None si rien"""
        import cv2

        def wm(a, gk, faces, air):
            fr = a.sh.frame(gk, faces, air)
            k = a.sh.scale
            m = fr.mask()
            if a.face < 0: m = m[:, ::-1]; x0 = a.x - (fr.w - fr.ax) * k
            else: x0 = a.x - fr.ax * k
            if abs(k - 1.0) > 1e-3:
                m = cv2.resize(m.astype(np.uint8), (max(1, int(round(fr.w * k))), max(1, int(round(fr.h * k)))),
                               interpolation=cv2.INTER_NEAREST) > 0
            return m, int(round(x0)), int(round(a.y + fr.ay * k))
        ma, xa, ya = wm(A, A.gk, A.faces, A.air)
        mv_, xv, yv = wm(V, V.gk, V.faces, V.air)
        x0, x1 = max(xa, xv), min(xa + ma.shape[1], xv + mv_.shape[1])
        yt, yb = min(ya, yv), max(ya - ma.shape[0], yv - mv_.shape[0])
        if x1 <= x0 or yt <= yb: return None
        sa = ma[ya - yt:ya - yb, x0 - xa:x1 - xa]; sv = mv_[yv - yt:yv - yb, x0 - xv:x1 - xv]
        rr, cc = np.nonzero(sa & sv)
        if len(rr) == 0: return None
        return x0 + float(cc.mean()) + 0.5, yt - float(rr.mean()) - 0.5

    def log_impact(A, V, mv_anim, power, res, label, n, ang):
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), attaquant=A.char, cible=V.char,
                                  entree_catalogue=f'{A.char}.{mv_anim}', image_planche=A.gk, image_cible=V.gk, contact_px=int(n),
                                  puissance=power, resultat=res, note=label, phrase=PH[0]))

    PH = ['']

    def blow(mv, res='hit', power=2, push=None, camcut=None, wh=0, post=2, label='', scheme=None, back=False, stagger=False,
             hurt=None, lead=None, fz=None, react=True, anticip=None, mark=None):
        """UN coup complet, impact au pixel. res : hit | block | whiff. camcut : None | 'pr' | 'gp' | 'low' | 'pm' (coupe à
        l'image de contact, x2) ; wh = images blanches ; anticip = images d'anticipation minimales (la caméra pousse si lourd).
        Si l'attaquant est loin, il fonce (Evan : sprint + traînée ; Erzo : court) avant d'armer.
        Rend la main après l'arrêt sur image + post images."""
        while D.freeze > 0: yield 1
        sheet, anim, c, pre, posts = MV[mv]
        if sheet == 'K':
            A = K; key, vkey = 'erzo', 'evan'
            V = ev(res == 'block') if res != 'whiff' else ev(False)
        else:
            A = ev(sheet == 'EA'); key, vkey = 'evan', 'erzo'; V = K
        tokA, tokV = own(A), own(V)
        d = 1 if V.x > A.x else -1
        A.face = -d if mv in REV else d
        if not stagger and res == 'hit': stance(V); V = K if V is K else EV[0]
        if res == 'block':
            if V is K: K.pose('garde_profil_b')
            else: V = ev(True); V.pose('garde_bras_croises', k=1)
        sch = scheme or ('blue' if A is not K else 'fire')
        V.face = d if back else -d
        xk = place_contact(A, V, anim, c, lo=3, side=-d)
        if res == 'whiff':
            if V is K: K.pose('se_ramasse_3_4', k=2)
            else: V = ev(False); V.pose('accroupi')
            V.face = -d
            an = A.sh.anim(anim)
            x_save = A.x; A.x = xk; k_ = 0
            air = an.get('ancre') == 'centre'
            while S.contact_px(A, an['frames'][c], an['faces'], air, V) > 0 and k_ < 200:
                A.x -= d * 0.5; k_ += 1
            xk = A.x; A.x = x_save
        L0 = lead or max(2, -min(o for o, _ in pre))
        dist = abs(xk - A.x)
        extra = int(dist / (30.0 if A is not K else 16.0)) if dist > 36 else 0
        L = max(L0 + extra, anticip or 0)
        if extra:
            if A is K: K.play('court_vite', fps=20, loop='loop')
            else:
                r_ = ev(False); r_.play('sprint', fps=30, loop='loop'); r_.face = d
                r_.trail_n = 4; r_.trail_sil = (255, 150, 40); r_.trail_alpha = 0.5; r_.trail_step = 1
                D.fx('lines_d', extra + 3, 'screen', ang=0 if d < 0 else 180, n=26, speed=360, len=640, alpha=0.32, fadein=1, fadeout=3)
                sfx('combat/whoosh/dash_ultra_rapide_', 0.6, at=r_)
                tokA = own(r_)
        seq = [(L + o, k) for (o, k) in pre if L + o >= 0]
        keys(A, anim, seq, tokA, key)
        tmove(key, xk, L, 'in')
        keep_clear(key, V, L - 1)
        if power >= 3 and res != 'whiff': cam.to(L, 'in', zmul=cam.zmul * 1.12)     # la caméra pousse pendant l'anticipation
        sfx(pick('combat/whoosh/whoosh_tres_court_') if power <= 2 else pick('combat/whoosh/whoosh_rapide_'), 0.55,
            f=D.f + L - 1, at=A)
        if power >= 3: sfx('combat/whoosh/whoosh_lourd_', 0.45, f=D.f + L - 2, at=A)
        yield L
        # ---------------- IMAGE DE CONTACT
        if A is not K: A = ev(sheet == 'EA')
        A.trail_n = 0
        A.x = xk
        if A.frames is not A.sh.anim(anim)['frames'] or A.fps != 0: A.play(anim, fps=0, loop='once')
        A.t = float(c); A._set()
        lr, lh = A.sh.lead_point(A.gk, A.faces, A.air)
        hx = A.x + A.face * (lr - 1.0); hy = A.y + lh
        if mv in REV:                                   # coup vers l'arrière : le point d'impact = la zone de recouvrement
            cc_ = contact_c(A, V)
            hx, hy = cc_ if cc_ else (V.x - d * 6.0, A.y + 18.0)
        n = S.contact_px(A, A.gk, A.faces, A.air, V)
        ang = 0 if d > 0 else 180
        if camcut: cutfx(camcut, hx, hy)
        if wh: white(wh, delay=1 if power < 4 else 0)
        if res == 'whiff':
            if n > 0: kit.avertir(D, f'image {D.f}: {mv} esquivé mais touche ({n} px)')
            D.fx('smear', 5, 'over', x=hx - d * 4, y=hy, r=12, w=4, a0=-30, a1=30, scheme='white', face=d, alpha=0.7)
            sfx('combat/whoosh/whoosh_moyen_', 0.7, at=A)
            freeze(1)
        else:
            if n == 0: kit.avertir(D, f'[garde-fou contact] image {D.f}: {A.char}.{anim} ne touche pas {V.char}')
            if n > 18: kit.avertir(D, f'[garde-fou contact] image {D.f}: {A.char}.{anim} recouvre {V.char} de {n} px')
            log_impact(A, V, anim, power, res, label, n, ang)
            if mark: D.mark(mark)                         # repère calé sur l'IMAGE DE CONTACT (musique, homing)
            if res == 'hit':
                hitfx(V, hx, hy, power, sch, ang, d=d, att=A)
                tint(V, TINTS[power])
                if A is K:
                    sfx({1: 'combat/coups/coup_sec_leger_', 2: 'combat/coups/coup_poing_moyen_', 3: 'combat/coups/coup_poing_lourd_',
                         4: 'combat/coups/coup_poing_tres_lourd_'}[power], 1.0, at=V, coup=min(4, max(2, power)))
                    if power >= 3: sfx('combat/coups/coup_lourd_cuir_', 0.8, at=V, coup=power)
                else:
                    sfx({1: 'combat/coups/coup_leger_fouette_', 2: 'combat/coups/coup_leger_fouette_', 3: 'combat/coups/coup_tres_lourd_kungfu_',
                         4: 'combat/coups/coup_poing_tres_lourd_'}[power], 1.0, at=V, coup=min(4, max(2, power)))
                    if power >= 2: sfx('combat/coups/coup_poing_moyen_', 0.6, at=V, coup=min(4, max(2, power)))
            else:
                blockfx(hx, hy, power, ang)
                sfx('combat/parades/parade_lourde_' if power >= 3 else 'combat/parades/parade_garde_', 1.0, at=V, coup=min(4, max(2, power)))
            freeze(fz if fz is not None else (FREEZE[power] if res == 'hit' else 2 + (power >= 3)))
        # ---------------- après le contact (tâches 'act' : elles attendent la fin de l'arrêt sur image)
        pseq = [(o, k) for (o, k) in posts] + [((posts[-1][0] if posts else 0) + 3, 'S')]
        keys(A, anim, pseq, tokA, key)
        if react and res != 'whiff':
            pu = push if push is not None else (PUSH[power] if res == 'hit' else 6.0 + 4.0 * power)
            nn = PUSH_N[power] if res == 'hit' else 5
            pd = d                                            # la cible part TOUJOURS à l'opposé du frappeur
            tv = OWN[vkey]

            def reaction():
                yield 1
                if OWN[vkey] is not tv: return
                v = K if vkey == 'erzo' else EV[0]
                xs_ = v.x
                if res == 'hit':
                    if v is K:
                        if hurt: K.pose(*hurt) if isinstance(hurt, tuple) else K.pose(hurt)
                        elif power >= 3: K.pose('touche', k=2, air=False)
                        else: K.pose('touche', k=0 if power <= 1 else 1, air=False)
                    else:
                        if hurt: (lambda e_: e_.pose(*hurt) if isinstance(hurt, tuple) else e_.pose(hurt))(ev(False) if hurt[0] != 'EA' else ev(True))
                        elif power <= 2: ev(True).pose('touche_au_ventre', k=0)
                        else: ev(False).pose('accroupi')            # glissade accroupie (ref §2.4, balayage)
                    v = K if vkey == 'erzo' else EV[0]
                    v.face = pd if back else -pd
                    dust(v.x, 0, 'skid', vx=pd * 0.5, layer='under', dur=12)
                    if power >= 3:
                        sfx('combat/chutes/glissade_terre_', 0.5, at=v)
                        S.dusty(v, nn, every=2, k='skid', back=pd * 3)
                tmove(vkey, v.x + pd * pu, nn, 'out')
                if res == 'hit' and power >= 3:
                    yield 3
                    if OWN[vkey] is tv and v is K and not hurt: K.pose('reception_glissee', k=1)
                    yield nn - 3
                    if OWN[vkey] is tv: D.decal('sillon', xs_, 0, (K if vkey == 'erzo' else EV[0]).x - xs_)
                    yield 4
                else:
                    yield nn + 3
                if OWN[vkey] is tv: stance(K if vkey == 'erzo' else EV[0])
            now(reaction())
        yield (fz if fz is not None else (FREEZE[power] if res == 'hit' else 2 + (power >= 3))) + post
        return hx, hy

    def cutfx(kind, hx, hy):
        """recadrage à l'image de contact : x2 sur le point de contact (coupe franche)"""
        z0 = cam.z * cam.zmul
        if kind == 'pr':
            z = min(20.0, max(14.0, z0 * 1.9))
            ccut('PR contact', hx, hy + 0.04 * H / z, z, hc=20)
        elif kind == 'gp':
            z = min(30.0, max(22.0, z0 * 2.2))
            ccut('GP contact', hx, hy + 0.02 * H / z, z, hc=14)
        elif kind == 'low':
            z = 12.0
            ccut('contre-plongée', hx, hy + 0.10 * H / z, z, hc=8, roll=-3.0)
        elif kind == 'pm':
            pm(lab='PM retour')
        cam.to(10, 'lin', zmul=1.04)

    def pm(lab='PM', z=9.5, roll=0.0, hc=30.0):
        a, b = EV[0], K
        cx = (a.x + b.x) / 2
        ccut(lab, cx, cam.cyg(z) + 3, z, hc=hc, roll=roll)
        cam.follow(E, EA, K, zmin=7.4, zmax=11.0, padx=26, sp=0.32, sz=0.2)

    def phrase(name):
        PH[0] = name
        TL['phrases'].append(dict(nom=name, image=D.f, temps_s=round(D.f / FPS, 3)))

    def crowd(f=None, vol=0.5, dur=2.5):
        sfx('ambiance/foule_reactions/acclamations_ados_', vol, f=f, dur=dur, fi=0.05, fo=0.8, align=False)

    def zip_to(x_to, n=3, d_arc=34.0):
        """VITESSE : Evan disparaît et réapparaît en n images (passe derrière / devant Erzo en profondeur : les corps ne se
        traversent pas) ; traînée d'images fantômes, trait de vitesse, onde au départ, poussière"""
        e = ev(False); tok = own(e)
        x0 = e.x
        e.play('sprint', fps=30, loop='loop'); e.face = 1 if x_to > x0 else -1
        e.trail_n = 4; e.trail_sil = (255, 150, 40); e.trail_alpha = 0.55; e.trail_step = 1
        D.fx('streak', n + 3, 'under', x=x0, y=15, x2=x_to, y2=15, w=8, scheme='blue', alpha=0.8)
        D.fx('ring', 7, 'under', x=x0, y=16, r0=3, r1=20, flat=2.2, width=1.5, alpha=0.7, color=(255, 230, 160))
        dust(x0, 0, 'dust_s', layer='under', dur=10)
        sfx('combat/whoosh/dash_ultra_rapide_', 0.55, at=e)

        def g():
            for i in range(1, n + 1):
                if OWN['evan'] is not tok: return
                u = i / n
                e.x = x0 + (x_to - x0) * ease(u, 'io'); e.d = d_arc * math.sin(math.pi * u)
                yield 1
            e.d = 0.0; e.trail_n = 0
        now(g())
        return n

    def fly(v, key, d, dist, n_fly, apex=16.0, anim=None, land=None, slide=0.0, n_slide=0, end=None, snd=True):
        """PROJECTION : vol rapide qui décélère (pose de projeté du catalogue jouée en entier pendant le vol), atterrissage
        (colonne de poussière, secousse), glissade avec traînée de poussière et sillon au sol ; renvoie la durée totale"""
        tok = own(v)
        x0, y0 = v.x, v.y
        xl = x0 + d * dist
        if anim: v.play(anim[0], fps=anim[1], loop='once', air=(anim[2] if len(anim) > 2 else True))
        v.trail_n = 3; v.trail_sil = (255, 150, 40) if key == 'evan' else (60, 120, 255); v.trail_alpha = 0.4; v.trail_step = 1
        if snd: sfx('combat/whoosh/whoosh_lourd_', 0.8, at=v)

        def g():
            for i in range(1, n_fly + 1):
                if OWN[key] is not tok: return
                u = i / n_fly
                v.x = x0 + (xl - x0) * (1 - (1 - u) ** 1.7)
                v.y = y0 * (1 - u) + apex * 4 * u * (1 - u)
                yield 1
            v.trail_n = 0; v.y = 0.0; v.air = False
            if land: land(v)
            dust(v.x, 0, 'dust_l', layer='under', dur=18)
            dust(v.x - d * 6, 2, 'dust_m', vx=d * 0.6, dur=16)
            cam.shake(25, 7)
            if snd:
                sfx('combat/chutes/chute_corps_sol_', 0.9, at=v)
                if n_slide: sfx('combat/chutes/glissade_pierre_', 0.6, at=v)
            xs = v.x
            for i in range(1, n_slide + 1):
                if OWN[key] is not tok: return
                v.x = xs + d * slide * (1 - (1 - i / n_slide) ** 3)
                if i % 2 == 1: dust(v.x - d * 3, 0, 'skid', vx=-d * 0.4, layer='under', dur=14)
                yield 1
            if n_slide: D.decal('sillon', xs, 0, v.x - xs)
            if end: end(v)
        now(g())
        return n_fly + n_slide

    def quip(perso, texte, dur=30):
        """réplique lancée PENDANT l'action (non bloquante) : la provocation ne coupe pas le combat"""
        kit.replique(D, perso, texte, pos='haut', dur=dur)

    # ================================================================== LE FILM
    def main():
        # ============================================================ 0. OUVERTURE : les paris, la provocation (≈ 9,5 s)
        phrase('ouverture')
        sfx('ambiance/vent/vent_parc_01', 0.5, dur=11.0, fi=0.3, fo=1.0, align=False)
        kit.plan_large(D, -130, z=3.6, pieds=0.80, hc=38, duree=46, label='PL la cour au coucher', pousse=1.035)
        TL['coupes'][-1]['plan'] = 'large'
        E.pose('neutre_profil'); K.pose('neutre_garde_profil')
        D.fx('motes', 46, 'over', kind='dust', n=14, wind=(0.6, -0.2), alpha=0.5, fadein=1, fadeout=6)
        crowd(f=4, vol=0.35, dur=1.8)
        yield 44
        gp(DK, 'GP Darky', duree=50)
        yield 2
        yield kit.replique(D, 'darky', '10 balles sur Erzo.', pose='pointe_du_doigt', dur=48)
        gp(HN, 'GP Hanane', duree=50)
        HN.face = 1
        yield 2
        yield kit.replique(D, 'hanane', "T'as jamais eu 10 balles.", pose='regard_en_coin', dur=48)
        # insert : le téléphone de Sasaki filme (« REC ») — c'est la vidéo du best-of (et de la sc. 10/16)
        z4 = 7.2
        ccut('insert REC (téléphone de Sasaki)', (E.x + K.x) / 2, cam.cyg(z4) + 4, z4, hc=30, val='insert')
        cam.to(28, 'out', zmul=1.12)
        D.fx('s02_rec', 28, 'top', t0=3.0)
        sfx('tech/clavier/clic_bouton_01', 0.5)
        yield 28
        # Erzo : provocation (poings qui s'entrechoquent, étincelles)
        K.face = -1; K.pose('poings_entrechoques_fixe')
        kit.gros_plan(D, K, duree=50, label='GP Erzo')
        u = U()
        lr, lh = K.sh.lead_point(K.gk, K.faces, K.air)
        D.fx('sparks', 9, 'over', x=K.x + K.face * (lr - 3), y=K.y + lh - 1, n=12, speed=0.03 * u, scheme='white', spread=200, g=0.002 * u)
        sfx('combat/coups/claque_legere_02', 0.8, at=K)
        yield 3
        yield kit.replique(D, 'erzo', "J'vais t'enterrer, Evan.", dur=44, apres='neutre_garde_profil')
        E.face = 1
        kit.gros_plan(D, E, duree=50, label='GP Evan')
        yield 2
        yield kit.replique(D, 'evan', 'Faudrait déjà me toucher, papy.', pose='index_pointe_cool', dur=46, apres='neutre_profil')
        gp(LN, 'GP Luna (arbitre)', duree=30, pousse=1.06)
        cam.shake(8, 6)
        yield kit.replique(D, 'luna', 'GO !', pos='cri', pose='crie_bras_leve', dur=28)

        # ============================================================ 1. PHRASE 1 : le choc, la première rafale
        phrase('1 choc + rafale')
        D.mark('go')
        untrick()
        E.face = 1; K.face = -1
        z = 7.0
        ccut('PM départ', (E.x + K.x) / 2, cam.cyg(z) + 2, z, hc=30)
        cam.follow(E, EA, K, zmin=7.0, zmax=10.5, padx=26, sp=0.35, sz=0.2)
        crowd(vol=0.5, dur=2.0)
        E.play('sprint', fps=24, loop='loop'); K.play('court_vite', fps=18, loop='loop')
        E.trail_n = 3; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.45; E.trail_step = 1
        sfx('combat/whoosh/dash_ultra_rapide_02', 0.6, at=E)
        S.dusty(E, 8, every=2, k='dust_s', back=6); S.dusty(K, 8, every=2, k='dust_s', back=6)
        D.fx('lines_d', 10, 'screen', ang=180, n=28, speed=320, len=600, alpha=0.3, fadein=2, fadeout=4)
        own(E); own(K)
        tmove('evan', X_EVAN0 + 32, 7, 'in'); tmove('erzo', X_ERZO0 - 24, 7, 'in')
        yield 7
        # le CHOC : le pied d'Evan contre le poing d'Erzo (les deux images de contact à la même image)
        E.trail_n = 0
        E.play('coup_de_pied_haut', fps=0, loop='once'); E.t = 2.0; E._set()
        K.play('grand_direct', fps=0, loop='once'); K.t = 1.0; K._set()
        xk = place_contact(E, K, 'coup_de_pied_haut', 2, lo=3, side=-1)
        E.x = xk
        lr, lh = E.sh.lead_point(E.gk, E.faces, E.air)
        hx, hy = E.x + (lr - 1), E.y + lh
        n = S.contact_px(E, E.gk, E.faces, E.air, K)
        ccut('PR choc (x2)', hx, hy + 0.04 * H / 15.0, 15.0, hc=18)
        white(1, delay=1)
        log_impact(E, K, 'coup_de_pied_haut', 3, 'choc', 'choc pied contre poing', n, 0)
        hitfx(K, hx, hy, 3, 'white', 0, d=1, att=E)
        D.fx('ring', 12, 'under', x=hx, y=0.5, r0=0.02 * U(), r1=0.55 * U(), flat=0.25, width=3.0, alpha=0.8)
        dust(hx, 0, 'dust_l', layer='under', dur=20)
        sfx('combat/coups/coup_tres_lourd_kungfu_', 1.0, coup=3); sfx('combat/parades/parade_lourde_', 0.9, coup=3)
        freeze(6)
        yield 6
        own(E); own(K)
        tmove('evan', E.x - 26, 6, 'out'); tmove('erzo', K.x + 26, 6, 'out')
        S.dusty(E, 6, every=2, k='skid', back=-3); S.dusty(K, 6, every=2, k='skid', back=-3)
        sfx('combat/chutes/glissade_terre_', 0.45)
        stance(E); stance(K)
        yield 3
        pm('PM rafale 1')
        yield 2
        # rafale 1 : Erzo attaque, Evan pare, puis Evan prend le dessus
        yield from blow('k_jab', 'block', 2, post=0, label='jab bloqué')
        yield from blow('k_jab2', 'block', 2, camcut='pr', post=0, label='2e jab bloqué')
        pm('PM')
        yield from blow('e_jab', 'hit', 1, post=0, label='jab au visage')
        yield from blow('e_kick', 'hit', 2, camcut='low', post=0, label='pied au menton')
        pm('PM')
        yield from blow('k_jab2', 'hit', 2, post=0, label='Erzo touche au ventre')
        yield from blow('k_grand', 'whiff', 2, post=0, label='Evan passe dessous')
        yield from blow('e_tacle', 'hit', 3, camcut='pr', wh=1, post=6, label='tacle aux jambes : Erzo glisse sur le dos',
                        hurt=('touche', 2))
        K.pose('reception_glissee', k=1); K.y = 0
        dust(K.x, 0, 'dust_m', layer='under', dur=18)
        sfx('combat/chutes/glissade_pierre_', 0.5, at=K)
        yield 4
        # respiration : la vanne
        phrase('respiration 1 : la vanne')
        K.face = -1 if EV[0].x < K.x else 1; K.pose('colere_garde_face')
        kit.gros_plan(D, K, duree=46, label='GP Erzo')
        yield kit.replique(D, 'erzo', "C'est tout, bordel ?!", pos='cri', dur=44)
        E.face = 1 if K.x > EV[0].x else -1; ev(False).pose('sur_de_lui_yeux_mi_clos')
        kit.gros_plan(D, EV[0], duree=46, label='GP Evan')
        yield kit.replique(D, 'evan', 'Échauffement.', dur=44)

        # ============================================================ 2. PHRASE 2 : la vitesse (il passe derrière)
        phrase('2 vitesse')
        stance(E); stance(K)
        pm('PM charge', z=8.5)
        K.play('court_vite', fps=18, loop='loop'); own(K)
        tmove('erzo', EV[0].x + (46 if K.x > EV[0].x else -46), 7, 'in')
        S.dusty(K, 7, every=2, k='dust_s', back=6)
        sfx('combat/pas/course_0', 0.5, at=K)
        yield 5
        yield from blow('k_grandb', 'whiff', 2, post=0, label="Erzo frappe dans le vide : Evan n'est plus là")
        # Evan file DERRIÈRE lui (en profondeur : il ne le traverse pas), coup de pied latéral dans le dos
        s0 = 1 if EV[0].x > K.x else -1
        yield zip_to(K.x - s0 * 44, n=3, d_arc=40)
        EV[0].d = 0.0
        K.face = s0                                        # il regarde encore là où était Evan
        yield from blow('e_lat', 'hit', 3, back=True, camcut='pr', wh=1, post=1, label='pied latéral dans le dos : Erzo valdingue')
        pm('PM')
        yield from blow('k_jab', 'hit', 2, post=0, label='Erzo se retourne : jab')
        yield from blow('e_direct', 'block', 2, post=0, label="direct d'Evan bloqué")
        yield from blow('e_kick', 'hit', 2, camcut='gp', post=0, label='pied au visage')
        pm('PM')
        yield from blow('k_pied', 'hit', 3, camcut='low', post=4, label='coup de pied avant : Evan repoussé')
        yield 4
        # respiration : Darky hurle (il a parié sur Erzo)
        phrase('respiration 2 : Darky')
        DK.face = 1
        gp(DK, 'GP Darky', duree=46)
        cam.shake(6, 8)
        yield kit.replique(D, 'darky', 'DÉFONCE-LE ERZO !!!', pos='cri', pose='poings_au_ciel_dents_serrees', dur=44)

        # ============================================================ 2b. PHRASE 2b : la ruade, Evan projeté, le combo, la tornade
        phrase('2b la ruade, le combo, la tornade')
        untrick()
        stance(E); stance(K)
        e = EV[0]
        if abs(K.x - e.x) > 70: K.x = e.x + (1 if K.x > e.x else -1) * 56       # (raccord : ils se sont rapprochés)
        K.face = 1 if e.x > K.x else -1
        pm('PM', z=9.0)
        cam.to(8, 'in', zmul=cam.zmul * 1.05)               # tension : face à face, la caméra pousse
        yield 8
        s0 = 1 if e.x > K.x else -1
        yield zip_to(K.x - s0 * 42, n=3, d_arc=34)
        EV[0].d = 0.0
        yield from blow('e_jab', 'hit', 1, back=True, post=0, label='il resurgit dans son dos : jab')
        quip('evan', 'Trop lent !', dur=20)
        e = EV[0]
        s0 = 1 if e.x > K.x else -1
        K.face = s0
        yield 2
        yield zip_to(K.x - s0 * 42, n=3, d_arc=-26)
        EV[0].d = 0.0
        K.face = s0                                        # Erzo ne se retourne PAS : il l'attend, ruade arrière
        yield from blow('k_ruade', 'hit', 3, camcut='pr', wh=1, react=False, post=0, label="ruade arrière : Erzo l'attendait")
        # PROJECTION : Evan bascule sur le dos et glisse, la caméra le suit
        e = ev(True)
        dd = 1 if e.x > K.x else -1
        e.face = -dd
        z = 7.4
        ccut('PM suivi : Evan projeté sur le dos', e.x + dd * 36, cam.cyg(z) + 6, z, hc=32)
        cam.follow(E, EA, z=7.4, sp=0.5, offx=dd * 20)
        D.fx('lines_d', 10, 'screen', ang=0 if dd > 0 else 180, n=30, speed=420, len=700, alpha=0.35, fadein=1, fadeout=4)
        nf = fly(e, 'evan', dd, 74, 10, apex=12, anim=('projete_sur_le_dos', 8 / 10 * 30, False), slide=22, n_slide=8)
        yield 4
        quip('erzo', "J't'ai vu, gamin !", dur=32)
        yield nf - 4
        e = ev(True); e.pose('un_genou_a_terre'); e.face = -dd
        yield 4
        # il revient comme une balle : le combo 3 coups (jab, direct appuyé, pied latéral)
        pm('PM le combo', z=8.4)
        yield from blow('e_c1', 'hit', 1, post=0, label='combo : jab')
        yield from blow('e_c2', 'hit', 2, camcut='pr', post=0, label='combo : direct appuyé')
        pm('PM')
        yield from blow('e_c3', 'hit', 2, post=0, label='combo : pied latéral')
        yield from blow('k_jab', 'block', 2, post=0, label='Erzo riposte : paré')
        yield from blow('k_grandb', 'block', 3, camcut='gp', post=0, label='grand direct paré : Evan recule')
        pm('PM')
        yield from blow('e_torn', 'hit', 3, camcut='low', wh=1, react=False, post=0, label='tornade : Erzo balayé')
        # PROJECTION d'Erzo (la tornade le soulève), suivie par la caméra
        dk = 1 if K.x > EV[0].x else -1
        K.face = -dk
        z = 7.6
        ccut('PM suivi : Erzo balayé', K.x + dk * 30, cam.cyg(z) + 6, z, hc=32)
        cam.follow(K, z=7.6, sp=0.5, offx=dk * 18)
        D.fx('lines_d', 10, 'screen', ang=0 if dk > 0 else 180, n=30, speed=420, len=700, alpha=0.35, fadein=1, fadeout=4)
        nf = fly(K, 'erzo', dk, 64, 10, apex=10, anim=('touche', 8), land=lambda v: v.pose('reception_glissee', k=1),
                 slide=24, n_slide=8, end=lambda v: v.pose('accroupi_pret_fixe'))
        yield nf + 3
        # Erzo se jette, poing en avant, au ras du sol ; Evan saute par-dessus ; Erzo finit à plat ventre dans la poussière
        e = ev(False); own(e); own(K)
        e.face = dk; K.face = -dk
        pm('PM le plongeon', z=8.0)
        K.play('plongeon_poing_en_avant', fps=0, loop='once', air=False); K.t = 0; K._set()
        sfx('combat/whoosh/whoosh_lourd_', 0.6, f=D.f + 5, at=K)
        kx0 = K.x
        ex0 = e.x

        def dive_k():
            for i, kk in enumerate((0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 4, 4)):
                K.t = float(kk); K._set()
                if i >= 5:
                    K.x = kx0 - dk * (abs(kx0 - ex0) + 14) * ease((i - 4) / 7, 'out')     # passe SOUS Evan
                    if i % 2: dust(K.x + dk * 6, 0, 'dust_s', vx=dk * 0.5, layer='under', dur=10)
                yield 1
            K.play('glissade_ventre', fps=8, loop='loop', air=False)
            xs_ = K.x
            for i in range(1, 9):
                K.x = xs_ - dk * 26 * (1 - (1 - i / 8) ** 2)
                if i % 2: dust(K.x + dk * 4, 0, 'skid', vx=dk * 0.4, layer='under', dur=12)
                yield 1
            D.decal('sillon', xs_, 0, K.x - xs_)
            K.pose('se_ramasse_3_4', k=0)

        def hop_e():
            yield 3
            e.play('saute_monte', fps=12, loop='once', air=True)
            sfx('combat/pas/saut_complet_terre_01', 0.5, at=e)
            for i in range(1, 15):
                u_ = i / 14
                e.y = 46 * 4 * u_ * (1 - u_)
                if i == 8: e.play('tombe', fps=10, loop='once', air=True)
                yield 1
            e.y = 0; e.air = False; e.pose('accroupi_atterrissage_de_face'); e.face = -dk
            dust(e.x, 0, 'dust_s', layer='under', dur=12)
        now(dive_k()); now(hop_e())
        yield 12
        quip('evan', 'Raté !', dur=22)
        yield 10

        # ============================================================ 3. PHRASE 3 : spin dash contre les poings
        phrase('3 spin dash contre les poings')
        untrick()
        e = ev(False); own(e); own(K)
        sg = 1 if e.x < K.x else -1                         # côté d'où vient la boule (raccord avec le plongeon)
        e.face = sg; K.face = -sg
        e.x = K.x - sg * 70
        e.play('boule_roule', fps=20, loop='loop', air=True); e.y = 0.0
        z = 9.0
        ccut('PM la charge', (e.x + K.x) / 2, cam.cyg(z) + 2, z, hc=26)
        cam.to(16, 'in', zmul=1.18)
        K.pose('garde_profil_b')
        for k_ in range(0, 16, 3):
            D.fx('puff', 12, 'under', delay=k_, x=e.x - sg * 10, y=0, kind='dust_s', vx=-sg * 1.0, flip=(sg > 0), scale=0.6)
        sfx('puissance/charge/montee_puissance_03', 0.55, dur=0.7, fo=0.2, align=False)
        sfx('combat/chutes/glissade_terre_', 0.5, at=e)
        yield 16
        # départ : la boule étirée file sur Erzo
        e.play('spin_dash_boule_etiree', fps=20, loop='loop', air=True)
        xs = place_contact(e, K, 'spin_dash_boule_etiree', 0, lo=4, side=-sg)
        e.trail_n = 4; e.trail_sil = (255, 150, 40); e.trail_alpha = 0.5
        D.fx('ring', 7, 'under', x=e.x, y=14, r0=3, r1=22, flat=2.2, width=1.5, alpha=0.7, color=(255, 230, 160))
        sfx('combat/whoosh/dash_ultra_rapide_06', 0.75, at=e)
        tmove('evan', xs, 4, 'in')
        keep_clear('evan', K, 3)
        yield 4
        e.trail_n = 0
        e.x = xs

        def stick():                                       # garde la boule AU CONTACT des poings (2-30 px de recouvrement)
            k_ = 0
            while S.contact_px(e, e.gk, e.faces, e.air, K) < 3 and k_ < 80: e.x += sg * 0.25; k_ += 1
            while S.contact_px(e, e.gk, e.faces, e.air, K) > 30 and k_ < 160: e.x -= sg * 0.25; k_ += 1
        stick()
        n = S.contact_px(e, e.gk, e.faces, e.air, K)
        hx = e.x + sg * 6; hy = e.y + 14
        ccut('GP frottement (x2)', hx, hy + 0.05 * H / 20.0, 20.0, hc=12)
        white(1, delay=1)
        log_impact(e, K, 'spin_dash_boule_etiree', 3, 'bloque', 'spin dash contre les poings : frottement, étincelles', n, 0)
        blockfx(hx, hy, 3, 0 if sg > 0 else 180)
        sfx('combat/parades/parade_lourde_', 1.0, coup=3)
        sfx('puissance/metal/metal_crissement_0', 0.6, dur=0.7, fo=0.2, align=False)

        def friction():                                   # 18 images : étincelles à chaque image, 2 nouvelles poussées
            for i in range(18):
                D.fx('sparks', 7, 'over', x=hx + sg * (1 + 0.9 * i), y=hy + (i % 3) - 1, n=7, speed=0.02 * U(), scheme='fire', ang=(110 if sg > 0 else 70),
                     spread=40, g=0.002 * U())
                K.x += sg * 0.9; e.x += sg * 0.9
                stick()
                if i % 3 == 0: dust(K.x + sg * 4, 0, 'dust_s', vx=sg * 0.6, layer='under', dur=10)
                if i in (6, 12):
                    nn_ = S.contact_px(e, e.gk, e.faces, e.air, K)
                    log_impact(e, K, 'spin_dash_boule_etiree', 2, 'bloque', 'frottement : la boule pousse encore', nn_, 0)
                    TL['impacts'][-1]['continu'] = True      # contact continu (frottement) : pas de « premier contact »
                    blockfx(hx + sg * (1 + 0.9 * i), hy, 2, 0 if sg > 0 else 180)
                    sfx('combat/parades/parade_garde_', 0.9, coup=2)
                yield 1
        now(friction())
        cam.shake(30, 16)
        yield 18
        # Erzo dégage la boule d'un grand direct : elle rebondit en arrière
        yield from blow('k_grand', 'hit', 3, react=False, stagger=True, post=0, label='grand direct dans la boule : elle rebondit',
                        camcut='pm')
        e = ev(False); own(e)
        e.play('boule_saut', fps=20, loop='loop', air=True)
        x0 = e.x

        def rebound():
            for i in range(1, 13):
                u_ = i / 12
                e.x = x0 - sg * 50 * u_; e.y = 30 * 4 * u_ * (1 - u_)
                yield 1
            e.y = 0; e.air = False
        now(rebound())
        sfx('combat/whoosh/whoosh_moyen_', 0.6, at=e)
        yield 12
        e.pose('accroupi_atterrissage_de_face'); e.face = sg
        dust(e.x, 0, 'dust_s', layer='under', dur=12); sfx('combat/pas/atterrissage_terre_0', 0.5, at=e)
        yield 2
        # il revient aussitôt : 3 coups
        yield from blow('e_jab', 'hit', 1, post=0, label='jab')
        yield from blow('e_kick', 'hit', 2, camcut='pr', post=0, label='pied')
        pm('PM')
        yield from blow('e_direct', 'hit', 3, post=3, label='direct appuyé : Erzo glisse en arrière')
        phrase('respiration 3 : Ashura')
        # respiration : Ashura apparaît dans les gradins (chaos control), bras croisés ; il les juge
        AS.visible = True; AS.x, AS.d = HOME[AS][0], HOME[AS][1]
        AS.play('chaos_control_reapparition_sol', fps=16, loop='once')
        kit.plan_large(D, -300, z=6.0, pieds=0.84, hc=34, duree=24, label='PL la bande : Ashura apparaît')
        sfx('puissance/teleportation/apparition_claque_0', 0.6, at=AS)
        yield 16
        AS.pose('bras_croises')
        yield 8
        gp(AS, 'GP Ashura', duree=48)
        yield kit.replique(D, 'ashura', 'Lents. Tous les deux.', pose='bras_croises', dur=46)
        e = ev(False); e.face = 1 if K.x > e.x else -1; e.pose('proteste_bouche_ouverte')
        kit.gros_plan(D, e, duree=44, label='GP Evan vexé')
        cam.shake(6, 6)
        yield kit.replique(D, 'evan', 'Lent, MOI ?!', pos='cri', dur=42)

        # ============================================================ 3b. PHRASE 3b : il frappe de partout, projections
        phrase('3b il frappe de partout + projections')
        stance(E); stance(K)
        e = EV[0]
        K.face = 1 if e.x > K.x else -1
        z = 9.0
        ccut('PM il disparaît', (e.x + K.x) / 2, cam.cyg(z) + 3, z, hc=30)
        cam.follow(E, EA, K, zmin=7.8, zmax=10.5, padx=30, sp=0.4, sz=0.2)
        quip('erzo', "T'ES OÙ ?!", dur=40)
        for i, (mv, pw, lab) in enumerate((('e_jab', 1, 'jab : il surgit dans son dos'), ('e_kick', 2, "pied : de l'autre côté"),
                                           ('e_jab', 1, 'jab : encore derrière'), ('e_lat', 2, 'pied latéral : il est partout'))):
            e = EV[0]
            s0 = 1 if e.x > K.x else -1
            K.face = s0                                    # Erzo se tourne enfin vers lui… il n'est déjà plus là
            yield 1
            yield zip_to(K.x - s0 * 42, n=3, d_arc=34 if i % 2 == 0 else -26)
            EV[0].d = 0.0
            yield from blow(mv, 'hit', pw, back=True, post=0, label=lab, camcut=('pr' if i == 1 else None))
            if i == 1: pm('PM')
        # la 5e fois, Erzo le lit : parade, puis contre écrasant
        e = EV[0]
        s0 = 1 if e.x > K.x else -1
        K.face = s0
        yield 1
        yield zip_to(K.x - s0 * 42, n=3, d_arc=34)
        EV[0].d = 0.0
        K.face = -s0                                       # cette fois il se retourne à temps
        yield from blow('e_kick', 'block', 2, post=0, label='Erzo le lit : parade')
        yield from blow('k_grand', 'hit', 3, anticip=6, camcut='pr', wh=1, react=False, post=0,
                        label='contre : grand direct, Evan projeté')
        # PROJECTION d'Evan, suivie par la caméra
        e = ev(False)
        dd = 1 if e.x > K.x else -1
        e.face = -dd
        z = 7.2
        ccut('PM suivi : Evan projeté', e.x + dd * 40, cam.cyg(z) + 6, z, hc=32)
        cam.follow(E, EA, z=7.2, sp=0.5, offx=dd * 22)
        D.fx('lines_d', 12, 'screen', ang=0 if dd > 0 else 180, n=30, speed=420, len=700, alpha=0.35, fadein=1, fadeout=4)
        nf = fly(e, 'evan', dd, 100, 14, apex=18, anim=('projete_culbute', 6 / 14 * 30), land=lambda v: v.pose('accroupi'),
                 slide=24, n_slide=9)
        yield nf
        e = ev(False); e.face = -dd; e.pose('accroupi_atterrissage_de_face')
        yield 3
        # il repart aussitôt : dash (traverse l'écran en 6 images) + direct appuyé -> Erzo projeté à son tour
        pm('PM le retour', z=7.6)
        yield from blow('e_direct', 'hit', 3, camcut='gp', react=False, post=0, label='retour éclair : direct appuyé, Erzo projeté')
        dk = 1 if K.x > EV[0].x else -1
        K.face = -dk
        z = 7.4
        ccut('PM suivi : Erzo projeté', K.x + dk * 36, cam.cyg(z) + 6, z, hc=32)
        cam.follow(K, z=7.4, sp=0.5, offx=dk * 20)
        D.fx('lines_d', 11, 'screen', ang=0 if dk > 0 else 180, n=30, speed=420, len=700, alpha=0.35, fadein=1, fadeout=4)
        nf = fly(K, 'erzo', dk, 82, 12, apex=13, anim=('touche', 8), land=lambda v: v.pose('reception_glissee', k=1),
                 slide=30, n_slide=10, end=lambda v: v.pose('accroupi_pret_fixe'))
        yield nf + 4
        # respiration : le pari de Darky (rappel)
        phrase('respiration 3b : le pari')
        gp(DK, 'GP Darky', duree=46)
        cam.shake(6, 6)
        yield kit.replique(D, 'darky', 'MES 10 BALLES, ERZO !!!', pos='cri', pose='poings_leves_dents_serrees', dur=44)
        HN.face = 1
        gp(HN, 'GP Hanane', duree=46)
        yield kit.replique(D, 'hanane', 'Quelles 10 balles ?', pose='regard_en_coin', dur=44)

        # ============================================================ 4. PHRASE 4 : « Quand j'étais staff… », le sol se fend
        phrase("respiration 4 : Ink, « Quand j'étais staff »")
        untrick()
        e = ev(False); stance(E); stance(K)
        IK.pose('de_dos')
        gp(IK, 'GP Ink de dos (muet) : il regarde le match', duree=30, pousse=1.04)
        crowd(vol=0.35, dur=1.2)
        yield 30
        K.face = 1 if EV[0].x > K.x else -1
        kit.gros_plan(D, K, duree=54, label='GP Erzo')
        K.pose('menace_poing_camera')
        yield kit.replique(D, 'erzo', "Quand j'étais staff, je te mettais minable !", pos='cri', dur=52)
        stance(K)
        ev(False).pose('agace'); EV[0].face = 1 if K.x > EV[0].x else -1
        kit.gros_plan(D, EV[0], duree=46, label='GP Evan')
        yield kit.replique(D, 'evan', 'Dans tes rêves, gros.', dur=44)
        # Erzo bondit et frappe le sol des deux poings : le terrain se fend, Evan saute par-dessus l'onde
        phrase('4 le sol se fend, il tourne autour')
        stance(E); e = EV[0]
        if abs(K.x - e.x) > 80: K.x = e.x + (1 if K.x > e.x else -1) * 70       # (raccord : il a rejoint Evan)
        K.face = 1 if e.x > K.x else -1
        z = 7.0
        ccut('PM (plus large) : le bond', (e.x + K.x) / 2, cam.cyg(z) + 10, z, hc=34)
        K.play('bond_poing_leve', fps=12, loop='once', air=True); own(K)
        sk = K.face

        def bond():
            for i in range(1, 12):
                u_ = i / 11
                K.y = 36 * 4 * u_ * (1 - u_)
                K.x += sk * 1.4
                yield 1
            K.y = 0; K.air = False
        now(bond())
        sfx('combat/pas/saut_complet_terre_01', 0.6, at=K)
        yield 11
        K.play('reception_lourde_poings_au_sol', fps=0, loop='once', air=False); K.t = 0; K._set()
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), attaquant='erzo', cible='sol', entree_catalogue='erzo.reception_lourde_poings_au_sol',
                                  image_planche=K.gk, contact_px=None, puissance=3, resultat='sol', note='les poings frappent le sol : le terrain se fend', phrase=PH[0]))
        u = U()
        for k_, dx_ in enumerate((-10, -28, -48, -70, 16, 34)):
            D.decal('crack', K.x + dx_ * -sk, 4 + (k_ % 3) * 5, 16 + 4 * (k_ % 2))
        D.decal('crater', K.x + sk * 6, 6, 14)
        D.fx('ring', 14, 'under', x=K.x + sk * 8, y=0.5, r0=0.03 * u, r1=0.9 * u, flat=0.22, width=3.5, alpha=0.9)
        D.fx('debris', 26, 'over', x=K.x + sk * 8, y=2, n=18, speed=0.04 * u, ang=90, spread=120, pal='rock', size=0.8, g=0.004 * u)
        dust(K.x + sk * 10, 0, 'dust_xl', layer='under', dur=24)
        cam.shake(60, 12); cam.punch(0.12)
        sfx('combat/sol/impact_pierre_', 1.0, at=K, coup=3); sfx('combat/sol/debris_pierres_', 0.7, at=K); sfx('combat/chutes/impact_sol_lourd_0', 1.0, at=K, coup=3)
        sfx('puissance/grondements/grondement_sol_0', 0.6, dur=1.2, fo=0.5, align=False)
        # Evan saute au-dessus de l'onde (esquive)
        e = ev(False); own(e)
        e.play('saute_monte', fps=12, loop='once', air=True)
        ex0 = e.x
        se = 1 if e.x > K.x else -1

        def hop():
            for i in range(1, 14):
                u_ = i / 13
                e.y = 40 * 4 * u_ * (1 - u_); e.x = ex0 + se * 6 * u_
                if i == 7: e.play('tombe', fps=10, loop='once', air=True)
                yield 1
            e.y = 0; e.air = False
        now(hop())
        freeze(3)
        yield 3
        K.t = 1; K._set()
        yield 10
        e.pose('accroupi_atterrissage_de_face'); dust(e.x, 0, 'dust_s', layer='under'); sfx('combat/pas/atterrissage_terre_0', 0.5, at=e)
        K.play('reception_lourde_poings_au_sol', fps=0, loop='once'); K.t = 4; K._set()
        yield 2
        # il TOURNE AUTOUR de lui (traînée, derrière puis devant : profondeur), Erzo tourne la tête
        e = ev(False); e.play('sprint', fps=30, loop='loop'); own(e)
        e.trail_n = 5; e.trail_sil = (255, 150, 40); e.trail_alpha = 0.5; e.trail_step = 1
        z = 8.0
        ccut('PM il tourne autour', K.x, cam.cyg(z) + 6, z, hc=34)
        cam.to(14, 'lin', zmul=1.06)
        cx_, R_ = K.x, 46.0
        a0_ = 0.0 if e.x > K.x else math.pi

        def orbit():
            for i in range(1, 15):
                a_ = a0_ + i / 14 * 2 * math.pi
                e.x = cx_ + R_ * math.cos(a_); e.d = 40 * math.sin(a_)
                e.face = 1 if math.sin(a_) > 0 else -1
                if i % 5 == 0: K.face = -K.face
                yield 1
            e.d = 0.0
        now(orbit())
        sfx('combat/whoosh/dash_ultra_rapide_01', 0.7, at=e); sfx('combat/whoosh/dash_ultra_rapide_03', 0.6, f=D.f + 7, at=e)
        D.fx('motes', 16, 'over', kind='dust', n=12, wind=(1.4, -0.3), alpha=0.6)
        yield 14
        e.trail_n = 0; e.d = 0.0
        K.face = -1 if e.x > K.x else 1                    # il regarde du mauvais côté
        yield from blow('e_kick', 'hit', 2, back=True, post=0, label='pied dans le dos (il est passé derrière)')
        pm('PM')
        yield from blow('e_jab', 'hit', 1, post=0, label='jab')
        yield from blow('k_jab', 'whiff', 2, post=0, label="Erzo frappe à l'aveugle")
        yield from blow('e_lat', 'hit', 2, camcut='pr', post=0, label='pied latéral')
        pm('PM')
        yield from blow('e_jab', 'block', 1, post=0, label='Erzo pare')
        # Erzo l'attrape : uppercut tournoyant, Evan s'envole (la caméra recule pour le garder dans le cadre)
        yield from blow('k_upper', 'hit', 3, camcut='low', wh=1, react=False, post=0, label='uppercut tournoyant : Evan décolle')
        e = ev(False); own(e)
        e.play('projete_culbute', fps=6 / 18 * 30, loop='once', air=True)
        x0, d_ = e.x, (1 if e.x > K.x else -1)
        e.face = -d_

        def fly_up():
            for i in range(1, 19):
                u_ = i / 18
                e.x = x0 + d_ * 44 * u_; e.y = 52 * 4 * u_ * (1 - u_) + 6 * (1 - u_)
                yield 1
            e.y = 0; e.air = False
        now(fly_up())
        z = 6.4
        ccut('PL il décolle (la caméra recule)', x0 + d_ * 22, cam.cyg(z) + 22, z, hc=36)
        cam.follow(E, EA, K, zmin=5.6, zmax=8.0, padx=30, pady=40, sp=0.45, sz=0.3)
        sfx('combat/whoosh/whoosh_lourd_0', 0.7, at=e)
        yield 18
        e.play('touche_tombe_assis_sonne', fps=0, loop='once'); e.t = 3; e._set()
        dust(e.x, 0, 'dust_l', layer='under', dur=18); sfx('combat/chutes/chute_corps_sol_0', 0.8, at=e); cam.shake(25, 7)
        tmove('evan', e.x + d_ * 12, 8, 'out')
        S.dusty(e, 8, every=2, k='skid', back=-3)
        yield 8

        # ============================================================ 5. PHRASE 5 : « papy », la grande rafale
        phrase('respiration 5 : papy')
        e = ev(False); e.face = 1 if K.x > e.x else -1
        e.pose('pointe_du_doigt_dynamique')
        kit.gros_plan(D, e, duree=46, label='GP Evan')
        yield kit.replique(D, 'evan', 'Pas mal, papy !', dur=44)
        K.face = 1 if e.x > K.x else -1
        K.pose('colere_garde_face')
        kit.gros_plan(D, K, duree=48, label='GP Erzo')
        cam.shake(10, 10)
        yield kit.replique(D, 'erzo', "ARRÊTE AVEC PAPY !!!", pos='cri', dur=46)
        stance(E); stance(K)
        phrase('5 la grande rafale')
        pm('PM la rafale', z=9.0)
        # tension (0,4 s) : Erzo avance en garde, la caméra pousse
        own(K); K.face = 1 if EV[0].x > K.x else -1
        K.play('marche_garde_3_4_rapide', fps=14, loop='loop')
        tmove('erzo', K.x + K.face * 10, 12, 'io')
        cam.to(12, 'in', zmul=cam.zmul * 1.06)
        sfx('combat/pas/course_0', 0.35, at=K)
        yield 12
        stance(K)
        yield from blow('k_jab', 'hit', 2, post=0, label='il fonce : jab')
        quip('erzo', 'BOUGE PAS !', dur=28)
        yield from blow('e_jab', 'hit', 1, post=0, label='contre au visage')
        yield from blow('k_jab2', 'block', 2, camcut='pr', post=0, label='bloqué')
        pm('PM')
        yield from blow('e_kick', 'block', 2, post=0, label='Erzo pare le pied')
        yield from blow('k_grand', 'whiff', 2, post=0, label='Evan esquive (salto arrière)')
        # salto arrière d'Evan pour reprendre de la distance
        e = ev(False); own(e)
        e.play('salto_arriere', fps=30 * 8 / 12, loop='once', air=True)
        x0, dd = e.x, (-1 if K.x > e.x else 1)

        def salto():
            for i in range(1, 13):
                u_ = i / 12
                e.x = x0 + dd * 30 * u_; e.y = 22 * 4 * u_ * (1 - u_)
                yield 1
            e.y = 0; e.air = False
        now(salto())
        sfx('combat/whoosh/whoosh_vetement_0', 0.6, at=e)
        yield 12
        stance(E)
        yield 1
        yield from blow('e_direct', 'hit', 3, camcut='pr', post=1, label='il revient : direct appuyé, Erzo glisse')
        pm('PM')
        yield from blow('k_jab2', 'hit', 2, post=0, label='Erzo répond')
        yield from blow('e_jab', 'hit', 1, post=0, label='jab')
        yield from blow('e_tacle', 'hit', 3, camcut='pr', wh=1, post=4, label='tacle : Erzo tombe assis', hurt=('tombe_assis_sonne', 4))
        K.pose('tombe_assis_sonne', k=4)
        sfx('combat/chutes/chute_corps_sol_0', 0.7, at=K)
        dust(K.x, 0, 'dust_m', layer='under', dur=18)
        crowd(vol=0.45, dur=1.8)
        yield 8

        # ============================================================ 6. LE COUP TROP FORT (recette « final »)
        phrase('respiration 6 : il se relève')
        e = ev(False)
        # raccord : Evan à GAUCHE d'Erzo (le préau est à gauche) ; Erzo se relève, furieux
        if e.x > K.x:
            e.x, K.x = K.x, e.x
        K.pose('colere_garde_face'); K.face = -1
        e.face = 1
        kit.gros_plan(D, K, duree=46, label='GP Erzo se relève, furieux')
        D.fx('s02_force', 44, 'under', x=K.x, y=K.y + 14, r=18, amt=0.35, rings=0)
        sfx('puissance/grondements/grondement_sol_0', 0.4, dur=1.3, fo=0.5, align=False)
        yield 2
        yield kit.replique(D, 'erzo', 'Tu commences à me chauffer, toi.', dur=42)
        phrase('6 le direct trop fort')
        z = 8.5
        ccut('PM il se relève', (e.x + K.x) / 2, cam.cyg(z) + 3, z, hc=30)
        cam.to(16, 'in', zmul=1.08)
        yield 8
        stance(K)
        yield from blow('e_kick', 'block', 2, post=0, label='Erzo pare encore')
        yield from blow('e_jab', 'hit', 1, post=0, label='jab')
        # Erzo arme le poing : 3 images d'aura orange et de cailloux qui se soulèvent
        e = ev(False)
        own(K); K.pose('arme_le_poing'); K.face = 1 if e.x > K.x else -1
        lr, lh = K.sh.lead_point(K.gk, K.faces, K.air)
        fxp, fyp = K.x + K.face * (lr - 6), K.y + lh
        z = 26.0
        ccut('TGP le poing (aura)', fxp, fyp + 2, z, hc=14)
        cam.to(4, 'lin', zmul=1.06)
        D.fx('s02_force', 6, 'under', x=fxp, y=fyp, r=14, amt=1.0, rings=2)
        D.fx('debris', 12, 'over', x=K.x, y=1, n=12, speed=0.004 * U(), ang=90, spread=40, pal='rock', size=0.9, g=-0.0012 * U())
        sfx('puissance/charge/aura_0', 0.7, dur=0.5, fo=0.15, align=False)
        sfx('puissance/grondements/grondement_sol_0', 0.6, dur=0.6, fo=0.2, align=False)
        K.jit = 1.2
        yield 3
        # Evan croise les bras pour parer : la garde vole en éclats
        pm('PM')
        yield from blow('k_grand', 'block', 4, react=False, post=0, fz=10, label='LE DIRECT TROP FORT : la garde vole en éclats',
                        camcut='gp', wh=2, mark='punch')
        TL['impacts'][-1]['resultat'] = 'garde brisée'
        u = U()
        D.fx('s02_force', 12, 'under', x=K.x + K.face * 10, y=K.y + 20, r=26, amt=1.0, rings=3)
        D.fx('ring', 16, 'under', x=K.x, y=0.5, r0=0.03 * u, r1=1.4 * u, flat=0.2, width=4.0, alpha=0.9)
        D.fx('debris', 30, 'over', x=K.x, y=1, n=22, speed=0.006 * u, ang=90, spread=60, pal='rock', size=1.0, g=-0.0010 * u)
        D.fx('lines_r', 10, 'screen', delay=2, sx=W / 2, sy=H / 2, n=70, inner=0.3, alpha=0.7, fadeout=6)
        for k_, dx_ in enumerate((-14, -32, 10, 28, -52)):
            D.decal('crack', K.x + dx_, 3 + (k_ % 3) * 4, 20)
        cam.shake(180, 14); cam.to(10, 'out', zmul=cam.zmul * 0.74)        # secousse « final » + dézoom 3 %/image
        sfx('combat/coups/coup_poing_tres_lourd_02', 1.0, coup=4); sfx('combat/sol/impact_pierre_', 0.9, coup=4); sfx('combat/sol/craquement_sec_', 0.8)
        sfx('puissance/grondements/tremblement_01', 0.7, start=2.0, dur=2.5, fi=0.02, fo=1.2, align=False)
        yield 10
        # Evan TRAVERSE LA COUR (vers la gauche), suivi par la caméra, et s'écrase contre le pilier du préau
        e = ev(False); own(e)
        e.face = 1
        e.play('projete_culbute', fps=0, loop='once', air=True); e.t = 0; e._set()
        x0 = e.x; x_hit = X_PIL + 7.0
        f_fly = 20
        z = 5.4
        ccut('PL suivi : il traverse la cour', x0 - 50, cam.cyg(z) + 8, z, hc=36)

        def flight():
            for i in range(1, f_fly + 1):
                u_ = i / f_fly
                e.x = x0 + (x_hit - x0) * (1 - (1 - u_) ** 1.3)
                e.y = 10 * 4 * u_ * (1 - u_) + 8 * (1 - u_) + 6 * u_
                if i == f_fly // 2: e.t = 1.0; e._set()
                cam.cx += (e.x - 0.12 * W / z - cam.cx) * 0.5
                yield 1
        now(flight())
        e.trail_n = 3; e.trail_sil = (255, 150, 40); e.trail_alpha = 0.45; e.trail_step = 1
        sfx('combat/whoosh/whoosh_lourd_0', 0.9, at=e)
        D.fx('lines_d', f_fly, 'screen', ang=0, n=30, speed=440, len=720, alpha=0.38, fadein=1, fadeout=4)
        yield f_fly
        # le PILIER plie sous l'impact ; poussière, débris, feuilles ; Luna sursaute juste derrière
        e.trail_n = 0
        z = 9.0
        ccut('PM le pilier plie', X_PIL + 14, cam.cyg(z) + 10, z, hc=30)
        cam.to(24, 'lin', zmul=1.05)
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), attaquant='evan', cible='pilier', entree_catalogue='evan.projete_culbute',
                                  image_planche=e.gk, contact_px=None, puissance=4, resultat='décor', note='Evan plie le pilier du préau', phrase=PH[0]))
        D.decal('pilier_plie', X_PIL, 18, -22)
        D.decal('dirt', X_PIL + 6, -6, 16)
        cam.shake(70, 10)
        D.fx('hit', 6, 'under', x=X_PIL + 2, y=18, r=0.7 * HC, scheme='white', ang=180, n=10, streaks=12)
        D.fx('debris', 30, 'over', x=X_PIL, y=20, n=14, speed=0.022 * U(), ang=150, spread=90, pal='dark', size=0.7, g=0.0016 * U())
        D.fx('debris', 26, 'over', x=X_PIL, y=12, n=10, speed=0.018 * U(), ang=120, spread=110, pal='rock', size=0.6, g=0.0018 * U())
        dust(X_PIL - 6, 6, 'dust_xl', vx=-0.5, layer='under', dur=26)
        dust(X_PIL + 26, 0, 'dust_l', vx=0.9, layer='under', dur=22)
        dust(X_PIL - 30, 0, 'dust_l', vx=-0.9, flip=True, layer='under', dur=22)
        de.feuilles(D, 60, X_PIL, 40, 0, n=12, souffle=1.6, vent=-0.3, chute=0.3, etendue=(26, 20, 40))
        LN.pose('sursaut')
        sfx('combat/sol/craquement_sec_02', 0.9, at=e); sfx('combat/sol/fracas_bois_01', 0.9, at=e)
        sfx('combat/chutes/impact_mur_01', 0.9, at=e, coup=3)
        sfx('puissance/debris/debris_bois_01', 0.6, f=D.f + 5, at=e, dur=1.4, fo=0.5)
        sfx('ambiance/papier/feuilles_qui_volent_01', 0.45, f=D.f + 3, start=0.5, dur=1.6, fi=0.05, fo=0.6)
        freeze(3)
        yield 3

        def drop():                                        # il rebondit sur le pilier, finit la culbute et tombe assis
            for i, kk in enumerate((2, 3, 4, 5)):
                e.t = float(kk); e._set()
                e.x += 2.0; e.y = max(0.0, 6.0 - 2.0 * (i + 1))
                yield 1
            e.play('touche_tombe_assis_sonne', fps=0, loop='once', air=False); e.t = 3; e._set(); e.y = 0; e.air = False
            dust(e.x, 0, 'dust_m', layer='under', dur=14)
        now(drop())
        yield 5
        sfx('combat/chutes/chute_corps_sol_0', 0.9, at=e)
        cam.shake(20, 6)
        yield 12

        # ============================================================ 7. APRÈS LE COUP (silence, puis le creux du morceau)
        phrase('7 après le coup')
        e = ev(False)
        e.pose('sonne_assis'); e.face = 1
        kit.gros_plan(D, e, duree=60, label='GP Evan sonné au pied du pilier', taille=0.95)
        D.fx('motes', 60, 'over', kind='dust', n=16, wind=(0.3, -0.4), alpha=0.6)
        yield 3
        yield kit.replique(D, 'evan', '…Depuis quand tu tapes comme ça, toi ?', dur=56)
        # Erzo regarde son poing
        K.pose('arme_le_poing'); K.face = -1
        kit.gros_plan(D, K, duree=48, label='GP Erzo regarde son poing', taille=0.85)
        lr, lh = K.sh.lead_point(K.gk, K.faces, K.air)
        D.fx('s02_force', 20, 'under', x=K.x + K.face * (lr - 6), y=K.y + lh, r=10, amt=0.45, rings=1)
        yield 5
        yield kit.replique(D, 'erzo', "…J'sais pas.", dur=40)
        # gros plan muet : Hanane a vu
        HN.face = 1; HN.pose('regard_en_coin')
        gp(HN, 'TGP Hanane (muet) : elle a vu', duree=48, pousse=1.08, taille=1.15)
        sfx('ambiance/coeur/battement_coeur_unique_01', 0.8, align=False)
        yield 48
        # le téléphone de Sasaki a tout filmé
        z = 9.0
        ccut('insert REC : Erzo et son poing', K.x - 10, cam.cyg(z) + 4, z, hc=30, val='insert')
        D.fx('s02_rec', 28, 'top', t0=41.0)
        cam.to(28, 'lin', zmul=1.1)
        yield 28
        gp(DK, 'GP Darky', duree=38)
        cam.shake(6, 8)
        yield kit.replique(D, 'darky', 'VAS-Y ERZO, FINIS-LE !!!', pos='cri', pose='poings_au_ciel_dents_serrees', dur=36)
        # Evan se relève : la fin de la récréation
        e = ev(True); e.face = 1
        e.play('se_releve', fps=8, loop='once')
        kit.gros_plan(D, e, duree=46, label='GP Evan se relève')
        yield 10
        yield kit.replique(D, 'evan', 'Ok. Fini de jouer.', dur=34)

        # ============================================================ 8. LA FIN DU MATCH : rafale d'Evan + homing attack
        phrase('8 rafale finale + homing attack')
        F_H = PASSE.get('homing_cible')
        e = ev(False); own(e); own(K)
        stance(K); K.face = -1
        e.face = 1
        e.play('sprint', fps=30, loop='loop')
        e.trail_n = 5; e.trail_sil = (255, 150, 40); e.trail_alpha = 0.5; e.trail_step = 1
        z = 6.0
        ccut('PL il fonce', (e.x + K.x) / 2, cam.cyg(z) + 4, z, hc=30)
        cam.follow(E, EA, K, zmin=6.0, zmax=10.0, padx=26, sp=0.4, sz=0.2)
        D.fx('lines_d', 12, 'screen', ang=180, n=34, speed=400, len=700, alpha=0.4, fadein=2, fadeout=4)
        D.fx('ring', 7, 'under', x=e.x, y=16, r0=3, r1=22, flat=2.2, width=1.5, alpha=0.7, color=(255, 230, 160))
        sfx('combat/whoosh/dash_ultra_rapide_05', 0.8, at=e)
        xg = K.x - 40
        tmove('evan', xg, 10, 'in')
        yield 10
        e.trail_n = 0
        stance(E)
        yield from blow('e_jab', 'hit', 1, post=0, label='jab')
        yield from blow('k_jab', 'whiff', 2, post=0, label='Erzo rate')
        yield from blow('e_kick', 'hit', 2, camcut='pr', post=0, label='pied')
        pm('PM')
        yield from blow('k_jab2', 'block', 2, post=0, label='Erzo tente encore : paré')
        yield from blow('e_lat', 'hit', 2, post=0, label='pied latéral')
        yield from blow('e_direct', 'hit', 3, camcut='low', post=2, label='direct : Erzo vacille')
        # homing attack : il bondit, son viseur bleu claque sur Erzo, la boule le traverse sur la relance du morceau
        e = ev(False); own(e)
        K.pose('touche', k=0, air=False)
        e.play('saute_monte', fps=10, loop='once', air=True)
        ex0 = e.x
        sh_ = -1 if K.x > e.x else 1
        apex = (ex0 + sh_ * 8, 44.0)
        z = 7.5
        ccut('PM le saut + viseur', (e.x + K.x) / 2, cam.cyg(z) + 14, z, hc=34)
        f_imp = (F_H if F_H else D.f + 22)
        f_imp = max(f_imp, D.f + 16)
        n_up = f_imp - D.f - 8
        TL['notes'].append(f'homing : montée {n_up} images')
        S.homing_lock(K, dur=f_imp - D.f)
        sfx('combat/pas/saut_complet_terre_01', 0.6, at=e)
        sfx('tech/clavier/bouton_interface_03', 0.4, f=D.f + 4, at=K)

        def up():
            for i in range(1, n_up + 1):
                u_ = ease(i / n_up, 'out')
                e.x = ex0 + (apex[0] - ex0) * u_; e.y = apex[1] * u_
                yield 1
        now(up())
        yield n_up
        e.play('homing_attack', fps=0, loop='once', air=True); e.t = 3; e._set()
        y_hit = 2.0                                        # boule à hauteur du torse d'Erzo (ancre centre)
        ys_ = e.y; e.y = y_hit
        xh = place_contact(e, K, 'homing_attack', 3, lo=4, side=-1 if K.x > e.x else 1, far=140)
        e.y = ys_; e.t = 0; e._set()
        x1_, y1_ = e.x, e.y

        def dive():
            for i, kk in enumerate((0, 1, 1, 2, 2, 2, 2)):
                u_ = (i + 1) / 8
                e.t = float(kk); e._set()
                e.x = x1_ + (xh - x1_) * ease(u_, 'in'); e.y = y1_ + (y_hit - y1_) * ease(u_, 'in')
                yield 1
        now(dive())
        e.trail_n = 3; e.trail_sil = (255, 170, 60); e.trail_alpha = 0.5
        sfx('combat/whoosh/dash_ultra_rapide_06', 0.8, f=f_imp - 2, at=e)
        yield from D.until(frame=f_imp)
        D.mark('homing')
        e.trail_n = 0
        e.x = xh; e.y = y_hit
        e.t = 3.0; e._set()
        n = S.contact_px(e, e.gk, e.faces, e.air, K)
        if n > 40: kit.avertir(D, f'[garde-fou contact] homing : recouvrement {n} px')
        kd = 1 if K.x > e.x else -1
        hx, hy = K.x - 4 * kd, K.y + 18
        ccut('GP homing (x2)', (e.x + K.x) / 2, hy + 0.04 * H / 16.0, 16.0, hc=14)
        white(2)
        log_impact(e, K, 'homing_attack', 4, 'hit', 'HOMING ATTACK : la fin du match', n, 0 if kd > 0 else 180)
        hitfx(K, hx, hy, 4, 'blue', 0 if kd > 0 else 180, d=kd, att=e)
        tint(K, 'RRRSRSSS')                                # pas d'image « blanc » : les 2 images blanches font déjà l'éclair
        cam.shake(160, 14)
        sfx('combat/coups/coup_poing_tres_lourd_04', 1.0, coup=4); sfx('combat/coups/coup_tres_lourd_kungfu_', 0.9, coup=4)
        freeze(9)
        yield 9
        # Erzo éjecté (culbutes), retombe assis sonné ; Evan rebondit en boule et se pose
        own(K)
        K.play('projete_roule_sonne', fps=0, loop='once', air=True)
        kx0 = K.x
        kx_end = kx0 + kd * 130

        def kfly():
            for i, kk in enumerate((0, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6, 7, 7, 7)):
                u_ = (i + 1) / 16
                K.t = float(kk); K._set()
                K.x = kx0 + (kx_end - kx0) * (1 - (1 - u_) ** 1.6)
                K.y = 0 if kk >= 6 else 22 * 4 * u_ * (1 - u_)
                if kk >= 6: K.air = False
                if kk >= 6 and i % 2 == 0: dust(K.x - kd * 3, 0, 'skid', vx=-kd * 0.4, layer='under', dur=14)
                yield 1
            K.t = 7; K._set(); K.y = 0; K.air = False
            D.decal('sillon', kx0 + kd * 100, 0, K.x - (kx0 + kd * 100))

        def eroll():
            e.play('boule_saut', fps=20, loop='loop', air=True)
            ex_ = e.x
            for i in range(1, 11):
                u_ = i / 10
                e.x = ex_ - kd * 22 * u_; e.y = y_hit + 18 * 4 * u_ * (1 - u_) - y_hit * u_
                yield 1
            e.y = 0; e.air = False; e.pose('accroupi_atterrissage_de_face'); e.face = kd
        now(kfly()); now(eroll())
        z = 5.6
        ccut('PL Erzo éjecté', (kx0 + kx_end) / 2, cam.cyg(z) + 6, z, hc=34)
        cam.to(16, 'out', cx=kx_end - kd * 40)
        D.fx('lines_d', 14, 'screen', ang=0 if kd > 0 else 180, n=30, speed=420, len=700, alpha=0.35, fadein=1, fadeout=4)
        sfx('combat/whoosh/whoosh_lourd_0', 0.8, at=K)
        yield 10
        sfx('combat/chutes/chute_corps_sol_0', 0.9, at=K); dust(K.x, 0, 'dust_l', layer='under', dur=22)
        sfx('combat/chutes/glissade_pierre_', 0.6, at=K)
        cam.shake(30, 8)
        crowd(vol=0.6, dur=2.5)
        yield 10
        phrase('9 fin')
        gp(LN, 'GP Luna (arbitre)', duree=50, pousse=1.05)
        cam.shake(6, 6)
        yield kit.replique(D, 'luna', "Terminé ! Victoire d'Evan !", pos='cri', pose='main_levee', dur=48)

        # ============================================================ 9. FIN : « pas assez dans le combat » / « demain »
        K.pose('sonne_etoiles'); K.face = -kd
        kit.gros_plan(D, K, duree=62, label='GP Erzo sonné', taille=0.95)
        yield 3
        yield kit.replique(D, 'erzo', "J'suis même pas assez dans le combat.", dur=58)
        e = ev(False); e.x = K.x - kd * 40; e.face = kd; e.pose('tend_la_main')
        kit.champ(D, e, K, duree=48, label='champ Evan (Erzo en amorce)')
        yield 3
        yield kit.replique(D, 'evan', 'Demain, peut-être.', dur=44)
        # le pari (rappel) : Darky a perdu
        HN.face = 1
        gp(HN, 'GP Hanane', duree=50)
        yield kit.replique(D, 'hanane', 'Darky. Tu me dois 10 balles.', pose='regard_en_coin', dur=48)
        gp(DK, 'GP Darky', duree=50)
        yield kit.replique(D, 'darky', "…J'les ai jamais eues.", pose='bras_ouverts_exaspere', dur=48)
        # plan d'ensemble : Erzo attrape la main ; la bande applaudit, Darky a perdu son pari
        untrick()
        K.pose('neutre_3_4_calme'); K.face = -kd
        e.pose('pouce_leve_profil'); e.face = kd
        DK.pose('bras_ouverts_exaspere'); HN.pose('regard_en_coin'); LN.pose('main_levee')
        ccut('PL fin', (e.x + K.x) / 2 - 150, cam.cyg(4.2) + 10, 4.2, hc=38, val='large')
        cam.to(56, 'lin', zmul=1.05)
        crowd(vol=0.5, dur=2.2)
        D.fx('motes', 56, 'over', kind='dust', n=12, wind=(0.4, -0.2), alpha=0.5)
        yield 52
        D.mark('fin')
        yield 10 ** 6

    D.run(main())
    if 'punch' not in D.marks or 'fin' not in D.marks:
        raise RuntimeError('repères manquants : ' + str(D.marks))
    # musique : extrait continu de Vilified ; muette avant le GO ; COUPÉE NET sur le direct trop fort ; revient dans le creux
    if music_debut > 0:
        go, P = D.marks['go'], D.marks['punch']
        cles = [(0, -60), (go - 1, -60), (go, 0), (P, 0), (P + 1, -60), (P + 44, -60), (P + 75, -3), (N - 150, -3), (N - 60, -9), (N, -9)]
        kit.musique(D, MUSIC, debut_s=music_debut, db=0.0, fondu_in=0.0, fondu_out=1.8, cles=cles)
    return D


def _homing_target():
    """image cible de la homing attack : relance du morceau (T_HOMING) une fois le grand direct calé sur T_PUNCH"""
    return int(round(PASSE['punch'] + (T_HOMING - T_PUNCH) * FPS))


def build_final():
    if not PASSE:
        D0 = _build(4200, 0.0)
        PASSE.update(D0.marks)
        PASSE['homing_cible'] = _homing_target()
        D1 = _build(4200, 0.0)                        # 2e passe : homing calée, la fin bouge
        PASSE.update({k: v for k, v in D1.marks.items() if k != 'homing_cible'})
        print(f"  (passes : grand direct {PASSE['punch']}, homing {PASSE['homing']} (cible {PASSE['homing_cible']}), fin {PASSE['fin']})")
        if PASSE['homing'] != PASSE['homing_cible']:
            print(f"  ! homing hors du temps fort : {PASSE['homing']} au lieu de {PASSE['homing_cible']}")
    D = _build(PASSE['fin'] + 1, T_PUNCH - PASSE['punch'] / FPS)
    verifs(D)
    return D


# ------------------------------------------------------------------------------------------- vérifications
def verifs(D):
    """garde-fous de l'essai sur les listes d'affichage : images « à éviter », corps qui se rentrent dedans, premier contact,
    hauteur des persos ; mesures de rythme (contacts/s, coupes/min, plans de dialogue)"""
    from engine.sprites import sheet as _sheet
    from types import SimpleNamespace as _NS
    S = D.kit['S']; TL = D.kit['tl']
    seen = {}
    for fr_ in D.frames:
        for a in fr_['actors']:
            why = _sheet(a['sheet']).cat.avoid.get(a['gk'])
            if why is not None: seen.setdefault((a['sheet'], a['gk'], why), []).append(fr_['f'])
    for (sh_, gk_, why), fs in sorted(seen.items()):
        kit.avertir(D, f'[garde-fou à éviter] {sh_}.{gk_} ({why}) affichée aux images {fs[:8]}')
    imp_f = [i['image'] for i in TL['impacts']]
    worst = []
    for fr_ in D.frames:
        if fr_.get('impact') or fr_.get('split'): continue
        ac = {a['sheet']: a for a in fr_['actors']}
        ev_ = ac.get('evan') or ac.get('evan_alt'); kz = ac.get('erzo')
        if ev_ is None or kz is None or any(-2 <= fr_['f'] - fi <= 12 for fi in imp_f): continue
        if abs(ev_.get('d', 0.0) - kz.get('d', 0.0)) > 5: continue
        A_ = _NS(sh=_sheet(ev_['sheet']), x=ev_['x'], y=ev_['y'], face=ev_['face'])
        B_ = _NS(sh=_sheet('erzo'), x=kz['x'], y=kz['y'], face=kz['face'], gk=kz['gk'], faces=kz['faces'], air=kz['air'])
        n_ = S.contact_px(A_, ev_['gk'], ev_['faces'], ev_['air'], B_)
        if n_ > 12: worst.append((fr_['f'], n_))
    if worst: kit.avertir(D, '[garde-fou corps] evan/erzo se recouvrent hors contact : ' + ', '.join(f'{f}:{n}px' for f, n in worst[:16]))
    fr_by = {fr_['f']: fr_ for fr_ in D.frames}
    for imp in TL['impacts']:
        if imp.get('cible') in ('sol', 'pilier') or imp.get('continu'): continue
        bad = []
        for f_ in range(imp['image'] - 3, imp['image']):
            fr_ = fr_by.get(f_)
            if fr_ is None: continue
            ac = {a['sheet']: a for a in fr_['actors']}
            pa = ac.get(imp['attaquant']) or (ac.get('evan') or ac.get('evan_alt') if imp['attaquant'].startswith('evan') else None)
            pb = ac.get(imp['cible']) or (ac.get('evan') or ac.get('evan_alt') if imp['cible'].startswith('evan') else None)
            if pa is None or pb is None: continue
            A_ = _NS(sh=_sheet(pa['sheet']), x=pa['x'], y=pa['y'], face=pa['face'])
            B_ = _NS(sh=_sheet(pb['sheet']), x=pb['x'], y=pb['y'], face=pb['face'], gk=pb['gk'], faces=pb['faces'], air=pb['air'])
            n_ = S.contact_px(A_, pa['gk'], pa['faces'], pa['air'], B_)
            if n_ > 0: bad.append((f_, n_))
        imp['contact_avant_px'] = [n_ for _, n_ in bad]
        if bad: kit.avertir(D, f"[garde-fou premier contact] impact {imp['image']} ({imp['attaquant']} -> {imp['cible']}) : " +
                            ', '.join(f'{f}:{n}px' for f, n in bad))
    # rythme : le combat = du GO à la fin de la homing, sauf la plage de dialogue après le direct trop fort (phrase 7)
    imps = [i for i in TL['impacts'] if i.get('resultat') not in ('sol', 'décor')]
    ph = TL['phrases']
    is_c = lambda nom: nom[0] in '123456' or nom.startswith('8')
    combat = [(p['image'], q['image']) for p, q in zip(ph, ph[1:] + [dict(image=D.N)]) if is_c(p['nom'])]
    tc = sum(b - a for a, b in combat) / FPS
    nc = sum(1 for i in imps if any(a <= i['image'] < b for a, b in combat))
    cuts = sorted({c['image'] for c in TL['coupes'] if c['image'] > 0})
    cuts_combat = [c for c in cuts if any(a <= c < b for a, b in combat)]
    dial = [(p['image'], q['image']) for p, q in zip(ph, ph[1:] + [dict(image=D.N)]) if not is_c(p['nom'])]
    td = sum(b - a for a, b in dial) / FPS
    cuts_dial = [c for c in cuts if any(a <= c < b for a, b in dial)]
    gaps = []
    rep = sorted(TL['repliques'], key=lambda r: r['image'])
    for r1, r2 in zip(rep, rep[1:]):
        gaps.append(round((r2['image'] - (r1['image'] + r1['duree_images'])) / FPS, 2))
    longest = 0.0                                          # plus longue plage sans contact pendant le combat
    for a, b in combat:
        fs = [a] + sorted(i['image'] for i in imps if a <= i['image'] < b) + [b]
        longest = max(longest, max(y - x for x, y in zip(fs, fs[1:])) / FPS)
    TL['rythme'] = dict(
        duree_s=round(D.N / FPS, 2), contacts=len(imps), temps_de_combat_s=round(tc, 2), contacts_en_combat=nc,
        contacts_par_s_combat=round(nc / max(tc, 1e-6), 2), contacts_par_s_scene=round(len(imps) / (D.N / FPS), 2),
        coupes=len(cuts), coupes_par_min=round(len(cuts) / (D.N / FPS / 60), 1),
        coupes_par_min_combat=round(len(cuts_combat) / max(tc / 60, 1e-6), 1),
        plan_moyen_combat_s=round(tc / max(1, len(cuts_combat)), 2),
        plan_moyen_hors_combat_s=round(td / max(1, len(cuts_dial)), 2),
        plus_longue_plage_sans_contact_combat_s=round(longest, 2),
        images_blanches=len(TL['blancs']), trous_entre_repliques_s=gaps,
        phrases=[dict(nom=p['nom'], debut_s=p['temps_s']) for p in ph])
    ecarts = [b['image'] - a['image'] for a, b in zip(TL['blancs'], TL['blancs'][1:])]
    if any(e_ < 90 for e_ in ecarts): kit.avertir(D, f'[garde-fou blanc] deux images blanches à moins de 3 s : {ecarts}')
    print('  RYTHME :', json.dumps(TL['rythme'], ensure_ascii=False))


def planches(D):
    """planche-contact à 2 images/s de toute la scène + rafales ±4 images autour de chaque impact"""
    from engine import rtool
    base = os.path.join(kit.OUT_FILM, NOM)
    idx = list(range(0, D.N, 15))
    for k in range(0, len(idx), 64):
        rtool.sheet(D.frames, idx[k:k + 64], f'{base}_planche_2ips_{k // 64:02d}.jpg', cols=8, tw=320, th=180)
    imps = [i['image'] for i in D.kit['tl']['impacts']]
    sel = os.environ.get('S02_RAFALES')                  # ex. S02_RAFALES=0-12 : seulement ces impacts
    if sel:
        a_, b_ = (int(v) for v in sel.split('-')); imps = imps[a_:b_]
    fs = []
    for f in imps:
        fs += [g for g in range(f - 4, f + 5) if 0 <= g < D.N]
    for k in range(0, len(fs), 72):
        rtool.sheet(D.frames, fs[k:k + 72], f'{base}_rafales_{k // 72:02d}.jpg', cols=9, tw=320, th=180)
    print('  planches ->', base + '_planche_2ips_*.jpg', base + '_rafales_*.jpg')


if __name__ == '__main__':
    argv = sys.argv[1:]
    if argv and argv[0] == 'planches':
        D = build_final()
        planches(D)
    else:
        kit.run(build_final, NOM, fondu=(6, 14), titre='scène 2 « Le match »', argv=argv)
