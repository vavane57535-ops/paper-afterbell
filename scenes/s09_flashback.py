"""SCÈNE 9 « Le jour où tout a commencé » (flash-back) — story/structure.md §4, fiche 9 (cible 70 s, ici ≈ 60 s : plus nerveux).
#bienvenue NEUVE, en image vieux film (sépia clair, grain, jamais sombre). Hanane raconte ; nostalgie et humour doux.

  python3 -I scenes/s09_flashback.py            construit, mixe, rend -> out/film/s09.mp4 (+ s09_timeline.json, s09_credits.txt, s09_planche.jpg)
  python3 -I scenes/s09_flashback.py build      construction + timeline + crédits + mesures de rythme (quelques secondes)
  python3 -I scenes/s09_flashback.py png [f …]  images de contrôle
  python3 -I scenes/s09_flashback.py planches   planche-contact 2 images/s + rafales ±4 images autour des impacts

Déroulé : le vieux tableau effacé (présent) se « répare » en fondu -> la salle neuve, vide : Hanane écrit BIENVENUE au tableau
d'un éclair du doigt, se retourne… personne (un grillon) -> Evan entre en trombe (feuilles qui volent) : « C'est toi la
proprio ? » -> Ink entre sans un mot, se met de dos et écrit RÈGLE N° 1 par psychokinésie -> les deux rôles Fondateur ->
Erzo : « C'est qui le plus fort ici ? » / « Moi. » -> 6-7 s de bagarre (deux rafales, le grand direct d'Erzo projette Evan,
la vitesse d'Evan, le coup de pied final envoie Erzo à travers la salle dans le mur du fond) -> « Tout ça pour ça. » ->
les arrivées en cascade (Ashura, Luna, Darky et sa machine, Sasaki qui appuie sur un bouton : « BORDEL SASAKI !!! »), la
salle se remplit, le compteur 8 -> 37 -> 300 -> 1 000 (l'aura d'Evan grandit, OR une seconde) -> 1 024 ; « Plus on était,
plus il brillait. » -> plus tard : « Il lui faut quelqu'un qui est là tous les soirs. » -> la fenêtre de transfert, le clic
-> « Personne y touchera. Jamais. »
Combat : recettes par poids de analysis/ref_combat.md §2.3 (outils repris de scenes/s02_le_match.py, eux-mêmes de essai.py).
Effets propres : engine/s09_flashback.py (fenêtre de transfert, éclair/craie du tableau, halo orange).
"""
import os, sys, math, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop  # noqa: F401  (en premier : les décors intérieurs s'enregistrent après celui de la cour)
from engine import kit, decor_interieurs as di, decor_ecole as de, ui
from engine import s03_bestof  # noqa: F401  (fx 's03_pnj' : les PNJ en papier découpé qui remplissent la salle)
from engine import s09_flashback as s9
from engine.director import FPS, ease
from engine.moves import mix_to
from engine.gfx import W, H

NOM = 's09'
MUSIC = 'assets/music/libres/07_flashback_nostalgique/i_miss_you.ogg'
HC = 33.0                 # hauteur debout (monde) : les effets se mesurent en H (ref_combat §2.3)
# étalonnage du flash-back : sépia CLAIR, riche mais jamais sombre ni violet (le décor 'neuve' est déjà peint en sépia)
GRADE_BG = dict(sat=1.10, con=1.22, mul=(0.97, 1.0, 1.05), curve=0.30, pivot=0.5, highlights=(-4, 5, 12))
GRADE_POST = dict(sat=0.94, mul=(1.03, 1.06, 1.08), curve=0.30, pivot=0.5)
FIN_COUL = '#f6ecd8'      # le flash-back se referme sur un blanc chaud

# géographie (plan des persos d = 0 ; le tableau est au fond, d = 160, x -160…160)
X_HAN, X_EVAN, X_ERZO = -130.0, 20.0, 112.0
PNJ = [(-430.0, 96.0, 31.0, '#9ab0d8', 'Kévin', 0, 1), (-300.0, 128.0, 29.0, '#e8a0b0', 'Inès', 2, 1),
       (-215.0, 62.0, 30.0, '#a8d8a0', 'Yanis', 1, 1), (205.0, 66.0, 28.0, '#f0c890', 'Lola', 2, -1),
       (318.0, 120.0, 31.0, '#c0a8e0', 'Tom', 0, -1), (440.0, 90.0, 30.0, '#f4b090', 'Maëlys', 2, -1),
       (-120.0, 140.0, 28.0, '#b0d0f0', 'Nathan', 1, 1), (125.0, 138.0, 29.0, '#e0c0e8', 'Sarah', 0, -1),
       (-370.0, 40.0, 30.0, '#c8e0a0', 'Rayan', 1, 1), (372.0, 36.0, 31.0, '#f0d090', 'Jade', 2, -1)]

# coups : clé -> (feuille, animation, index de contact, images avant le contact [(décalage, index)], après)
MV = {
    'e_kick':   ('E', 'coup_de_pied_haut', 2, [(-4, 0), (-2, 1)], [(3, 3), (6, 4)]),
    'e_jab':    ('EA', 'jab', 0, [(-3, 'G')], [(2, 1), (4, 2)]),
    'e_direct': ('EA', 'direct_appuye', 2, [(-5, 0), (-3, 1)], [(3, 3), (6, 4)]),
    'e_lat':    ('EA', 'coup_de_pied_lateral', 1, [(-3, 0)], [(3, 2), (6, 3), (8, 4)]),
    'k_jab':    ('K', 'direct_gauche', 3, [(-4, 1), (-2, 2)], [(3, 5), (6, 8)]),
    'k_jab2':   ('K', 'direct_rapide_b', 1, [(-3, 0)], [(3, 2), (5, 3)]),
    'k_grand':  ('K', 'grand_direct', 1, [(-5, 0)], [(4, 2), (7, 3), (9, 4)]),
    'k_pied':   ('K', 'coup_de_pied_avant', 1, [(-4, 0)], [(3, 2), (6, 3), (9, 5)]),
    'e_c1':     ('EA', 'combo_3_coups', 0, [(-3, 'G')], [(2, 1), (4, 2)]),
    'e_c2':     ('EA', 'combo_3_coups', 5, [(-4, 3), (-2, 4)], [(3, 6), (5, 7)]),
    'e_c3':     ('EA', 'combo_3_coups', 10, [(-4, 8), (-2, 9)], [(3, 11), (6, 12), (9, 13)]),
}
REV = set()
# recettes par poids (1 léger, 2 moyen, 3 lourd, 4 final) — analysis/ref_combat.md §2.3
FREEZE = {1: 2, 2: 4, 3: 7, 4: 9}
PUSH = {1: 10.0, 2: 28.0, 3: 46.0, 4: 60.0}
PUSH_N = {1: 4, 2: 6, 3: 9, 4: 10}
SHAKE = {1: (15, 4), 2: (30, 6), 3: (60, 9), 4: (170, 13)}
STAR = {1: 0.30, 2: 0.45, 3: 0.60, 4: 0.72}
ZPUNCH = {1: 0.02, 2: 0.07, 3: 0.12, 4: 0.16}
TINTS = {1: 'R', 2: 'RWRSS', 3: 'RRWRSSS', 4: 'RRWWRSSS'}
PASSE = {}


def _build(N):
    D, S = kit.scene(images=N, vue=di.bg('bienvenue', 'lampe'), lumiere='neuve', etalonnage=False)
    D.bg['grade'] = dict(GRADE_BG); D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.5
    TL = D.kit['tl']
    TL.update(blancs=[], phrases=[], notes=[])
    cam = D.cam
    CAT = kit.catalogue_sons()
    kit.musique(D, MUSIC, debut_s=0.0, db=-1, fondu_in=0.6, fondu_out=1.2, cles=[(0, -4), (40, 0)])

    def keep(e):
        if isinstance(e, list):
            for x in e: x['keep'] = True
        elif e is not None: e['keep'] = True
        return e

    # ------------------------------------------------------------------ acteurs
    def act(key, x, face, pose=None, visible=True, d=0.0):
        a = kit.acteur(D, key, x, face=face, d=d, pose=pose)
        a.visible = visible
        return a
    HN = act('hanane', X_HAN, 1, 'neutre_poings_sur_hanches')
    E = act('evan', -700.0, 1, 'neutre_profil', visible=False)
    EA = act('evan_alt', -700.0, 1, 'garde_haute', visible=False)
    IK = act('ink', 220.0, -1, 'neutre', visible=False, d=70.0)
    K = act('erzo', 300.0, -1, 'neutre_garde_profil', visible=False)
    AS = act('ashura', 95.0, -1, 'bras_croises', visible=False)
    LN = act('luna', -95.0, 1, 'neutre_bras_croises', visible=False)
    DK = act('darky', 120.0, -1, 'aux_commandes_machine_ronde', visible=False)
    SK = act('sasaki', 205.0, -1, 'neutre_profil', visible=False)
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

    # ------------------------------------------------------------------ outils (repris de scenes/s02_le_match.py)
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
        """COUPE franche (combat) : fin des effets posés dans le monde au plan précédent, caméra, note dans la timeline"""
        kit._annule_triche(D)
        for e in D.fxs:
            if e.get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in D.actors: a.trail_n = 0
        cam.free(); cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=False)
        D.kit['plan'] = val; D.kit['cadre'] = None
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=val, label=label, z=round(z, 2)))

    def white(n=1, delay=0):
        """image blanche plein écran : au plus une toutes les 3 s (garde-fou), 1-2 images"""
        f0 = D.f + delay
        if TL['blancs'] and f0 - TL['blancs'][-1]['image'] < 90:
            TL['notes'].append(f'blanc refusé à {f0} (trop près du précédent)'); return None
        TL['blancs'].append(dict(image=f0, images=n))
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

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

    def feuilles(x, y, d, n, souffle, vent, dur=60, **kw):
        return de.feuilles(D, dur, x, y, d, n=n, souffle=souffle, vent=vent, lumiere='aube', **kw)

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
            D.fx('s09_halo', 4 + power, 'under', x=Vic.x + d * 4, y=Vic.y + HC * 0.5, r=HC * 1.0)
            D.fx('sparks', 10, 'over', x=hx, y=hy, n=8, speed=0.03 * u, scheme='fire', ang=ang, spread=24, g=0.0008 * u)
        if power >= 4 and cam.z * cam.zmul < 12:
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
        """x où placer Att pour que l'image de contact touche Vic AU PIXEL"""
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

    PH = ['']

    def log_impact(A, V, mv_anim, power, res, label, n, ang):
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), attaquant=A.char, cible=V.char,
                                  entree_catalogue=f'{A.char}.{mv_anim}', image_planche=A.gk, image_cible=V.gk, contact_px=int(n),
                                  puissance=power, resultat=res, note=label, phrase=PH[0]))

    def blow(mv, res='hit', power=2, push=None, camcut=None, wh=0, post=2, label='', scheme=None, back=False, stagger=False,
             hurt=None, lead=None, fz=None, react=True, anticip=None):
        """UN coup complet, impact au pixel (voir scenes/s02_le_match.py)"""
        while D.freeze > 0: yield 1
        sheet, anim, c, pre, posts = MV[mv]
        if sheet == 'K':
            A = K; key, vkey = 'erzo', 'evan'
            V = ev(res == 'block') if res != 'whiff' else ev(False)
        else:
            A = ev(sheet == 'EA'); key, vkey = 'evan', 'erzo'; V = K
        tokA, tokV = own(A), own(V)
        d = 1 if V.x > A.x else -1
        A.face = d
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
        if power >= 3 and res != 'whiff': cam.to(L, 'in', zmul=cam.zmul * 1.12)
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
                if power >= 3:
                    sfx('voix/combat_hommes/coup_recu_homme_', 0.55, at=V)
            else:
                blockfx(hx, hy, power, ang)
                sfx('combat/parades/parade_lourde_' if power >= 3 else 'combat/parades/parade_garde_', 1.0, at=V, coup=min(4, max(2, power)))
            freeze(fz if fz is not None else (FREEZE[power] if res == 'hit' else 2 + (power >= 3)))
        pseq = [(o, k) for (o, k) in posts] + [((posts[-1][0] if posts else 0) + 3, 'S')]
        keys(A, anim, pseq, tokA, key)
        if react and res != 'whiff':
            pu = push if push is not None else (PUSH[power] if res == 'hit' else 6.0 + 4.0 * power)
            nn = PUSH_N[power] if res == 'hit' else 5
            pd = d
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
                        if power <= 2: ev(True).pose('touche_au_ventre', k=0)
                        else: ev(False).pose('accroupi')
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
        cam.to(10, 'lin', zmul=1.04)

    def pm(lab='PM', z=9.0, roll=0.0, hc=30.0):
        a, b = EV[0], K
        cx = (a.x + b.x) / 2
        ccut(lab, cx, cam.cyg(z) + 3, z, hc=hc, roll=roll)
        cam.follow(E, EA, K, zmin=7.4, zmax=11.0, padx=26, sp=0.32, sz=0.2)

    def phrase(name):
        PH[0] = name
        TL['phrases'].append(dict(nom=name, image=D.f, temps_s=round(D.f / FPS, 3)))

    def zip_to(x_to, n=3, d_arc=34.0):
        """VITESSE : Evan disparaît et réapparaît en n images (passe derrière / devant en profondeur : les corps ne se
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

    def fly(v, key, d, dist, n_fly, apex=16.0, anim=None, land=None, slide=0.0, n_slide=0, end=None):
        """PROJECTION : vol rapide qui décélère (pose de projeté du catalogue), atterrissage (poussière, secousse), glissade
        avec traînée de poussière et sillon au sol ; renvoie la durée totale"""
        tok = own(v)
        x0, y0 = v.x, v.y
        xl = x0 + d * dist
        if anim: v.play(anim[0], fps=anim[1], loop='once', air=(anim[2] if len(anim) > 2 else True))
        v.trail_n = 3; v.trail_sil = (255, 150, 40) if key == 'evan' else (60, 120, 255); v.trail_alpha = 0.4; v.trail_step = 1
        sfx('combat/whoosh/whoosh_lourd_', 0.8, at=v)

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
            sfx('combat/chutes/chute_corps_carrelage_', 0.9, at=v)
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
        kit.replique(D, perso, texte, pos='bas', dur=dur)

    # ------------------------------------------------------------------ interface « Discord » du flash-back
    MEM = {}

    def membres(n):
        txt = f'{n:,}'.replace(',', ' ') if isinstance(n, int) else str(n)
        if 'e' not in MEM:
            MEM['e'] = S.members(txt, dur=None)
        else:
            S.members_set(MEM['e'], txt)

    def notif(who, text, role='membre', slot=0, dur=70, snd='tech/notifications/kalimba_deux_notes_01', vol=0.55, title=None):
        if snd: sfx(snd, vol)
        return D.ui('notify', dur, who=who, text=text, role=role, title=title, slot=slot)

    AURA = {'es': [], 'p': 0.0}

    def aura(power, scheme='blue', dur=None):
        """aura d'Evan (bleue ; 'gold' une seconde au millième membre) : traverse les coupes (keep) ; remplace la précédente"""
        for e in AURA['es']: D.stop_fx(e, 4)
        AURA['es'] = []
        AURA['p'] = power
        if power <= 0: return
        es = S.aura(E, scheme, dur or 3000, power=power)
        AURA['es'] = keep(es)

    def eclat(a, big=False):
        """éclat de l'aura d'Evan à chaque arrivée (R1) : onde au sol, étincelles bleues, petit scintillement"""
        D.fx('ring', 10, 'under', x=a.x, y=1.0, r0=4, r1=34 if big else 24, flat=0.3, width=2.0, alpha=0.8, color=(255, 210, 120))
        D.fx('sparks', 12, 'over', x=a.x, y=a.y + 18, n=14 if big else 9, speed=0.02 * U(), scheme='blue', spread=360, g=0.0004 * U())
        sfx('puissance/teleportation/magie_scintille_0', 0.35)

    def pnj_pop(i, f0=None):
        x, d, h, col, nom, forme, face = PNJ[i]
        e = D.fx('s03_pnj', 3000, 'under', x=x, d=d, h=h, col=col, nom=nom, forme=forme, face=face, f0=D.f, rires=[])
        e['keep'] = True
        return e

    def cadre_prof(label, x, yc, d, z2, sx=0.5, duree=60, dof=0.25, pousse=1.03):
        """plan sur un perso posé LOIN dans la salle (profondeur d) : caméra principale calculée pour que la caméra de cette
        profondeur le cadre (zoom z2 à sa profondeur, centre (x, yc)) ; flou de profondeur réduit le temps du plan"""
        from engine.render import depth_cam
        from engine.camera import Cam
        hc = 34.0
        z = z2 * 1.6
        cy = yc
        for _ in range(8):
            c2, _s = depth_cam(Cam(x, cy, z, 0.0, hc), d, dict(D.bg))
            z *= z2 / c2.z
            cy = hc + (yc - hc) * c2.z / z
        kit._coupe(D, 'insert', label, x - (sx - 0.5) * W / z2, cy, z, hc, duree, True, pousse)
        if dof is not None: D.bg['dof'] = dof

    # ================================================================== LE FILM
    def main():
        sfx('ambiance/interieur/piece_calme_appartement_01', 0.25, dur=60.0, fi=1.0, fo=1.5, align=False)
        # ============================================================ 1. le vieux tableau se « répare » : on entre dans le passé
        phrase('ouverture')
        z = 5.2
        kit.plan_large(D, 0, z=z, pieds=0.80, hc=100, duree=40, label='le vieux tableau (présent) -> neuf', pousse=1.05)
        cam.cut(cx=0, cy=104.0, z=z, hc=100, auto_hc=False)
        cam.to(40, 'lin', zmul=1.05)
        keep(di.poussiere(D, 30, 'bienvenue', n=50))
        yield 12
        mix_to(S, 'ecole.bienvenue.neuve', 1.0, 20)
        keep(D.fx('flash', 20, 'top', color=(220, 236, 246), alpha=0.35, curve='in'))
        sfx('ambiance/papier/page_tournee_0', 0.6)
        sfx('puissance/teleportation/magie_scintille_07', 0.3, dur=2.2, fo=0.8, align=False)
        yield 20
        D.bg = di.bg('bienvenue', 'neuve'); D.bg['grade'] = dict(GRADE_BG)
        keep(di.grain(D, 4000, force=0.055))
        keep(di.grain(D, 4000, force=0.025, scintillement=0.02, layer='top'))
        # ============================================================ 2. la salle vide : Hanane écrit BIENVENUE (éclair du doigt)
        kit.plan_large(D, -40, z=3.3, pieds=0.82, hc=34, duree=46, label='PL la salle neuve, vide : Hanane seule', pousse=1.04)
        HN.face = 1; HN.pose('neutre_poings_sur_hanches')
        membres(1)
        notif('hanane', 'a créé le serveur.', role='proprietaire', dur=80, snd='tech/notifications/ding_metallophone_01', vol=0.45)
        yield 6
        kit.replique(D, 'hanane', 'Au début, y avait que moi.', pos='bas')
        yield 4
        HN.play('eclair_du_doigt', fps=8, loop='once')
        yield 4
        txt1 = 'BIENVENUE\n '
        segs1 = s9.craie_segments(txt1)
        lr, lh = HN.sh.lead_point(HN.gk, HN.faces, HN.air)
        doigt = (HN.x + HN.face * (lr - 1.0), HN.y + lh)
        keep(di.tableau(D, 4000, txt1, debut=0, duree=30))
        D.fx('s09_craie', 32, 'over', segs=segs1, debut=0, duree=30, mode='eclair', doigt=doigt)
        sfx('puissance/electricite/arc_electrique_0', 0.5, dur=1.0, fo=0.3)
        yield 14
        # insert : le tableau qui s'écrit
        ccut('insert : BIENVENUE à l\'éclair', 0, 104.0, 6.6, hc=100, val='insert')
        cam.to(30, 'lin', zmul=1.04)
        D.fx('s09_craie', 18, 'over', segs=segs1, debut=-14, duree=30, mode='eclair', doigt=doigt)
        yield 22
        # elle se retourne : personne (le grillon)
        HN.pose('de_face_poings_sur_hanches')
        kit.gros_plan(D, HN, duree=50, label='GP Hanane : personne', cote=0.5)
        sfx('ambiance/nuit/grillon_seul_01', 0.55, dur=1.6, fi=0.05, fo=0.4, align=False)
        yield 14
        HN.pose('tape_du_pied'); HN.play('tape_du_pied', fps=6, loop='once')
        yield 12
        HN.pose('pied_leve_impatiente')
        yield 10
        HN.pose('neutre_poings_sur_hanches'); HN.face = 1
        # ============================================================ 3. Evan entre en trombe
        phrase('Evan')
        kit.plan_large(D, -60, z=3.5, pieds=0.82, hc=34, duree=40, label='PL Evan entre en trombe', pousse=1.03)
        membres(2)
        notif('evan', 'a rejoint le serveur.', slot=0, dur=70)
        E.visible = True; E.x = -520.0; E.face = 1; E.d = 0.0
        E.play('sprint', fps=30, loop='loop')
        E.trail_n = 5; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.5; E.trail_step = 1
        D.fx('lines_d', 9, 'screen', ang=180, n=26, speed=380, len=640, alpha=0.3, fadein=1, fadeout=4)
        sfx('combat/whoosh/dash_ultra_rapide_0', 0.65, at=E)
        x0 = E.x
        for i in range(1, 7):
            u = i / 6
            E.x = x0 + (X_EVAN + 30 - x0) * ease(u, 'out'); E.d = 46 * math.sin(math.pi * min(1.0, u * 1.15))
            if i % 2 == 0: dust(E.x - 8, 0, 'dust_s', layer='under', dur=10)
            yield 1
        E.d = 0.0; E.trail_n = 0
        E.face = -1; E.pose('accroupi')
        sfx('combat/chutes/glissade_legere_0', 0.6, at=E)
        S.dusty(E, 6, every=2, k='skid', back=-8)
        def skid():
            for i in range(1, 7):
                E.x = X_EVAN + 30 - 30 * ease(i / 6, 'out3'); yield 1
        now(skid())
        feuilles(-180, 26, 30, 12, 2.2, 0.9, dur=70, etendue=(70.0, 18.0, 50.0))
        sfx('ambiance/papier/feuilles_qui_volent_0', 0.6)
        HN.play('passe_la_main_dans_les_cheveux', fps=6, loop='once')
        yield 7
        E.pose('neutre_profil'); E.face = -1
        yield 6
        HN.pose('neutre_poings_sur_hanches')
        kit.champ(D, E, HN, duree=86, label='champ Evan')
        yield 2
        yield kit.replique(D, 'evan', "C'est toi la proprio ? Il est vide, ton serveur.", pose='pointe_du_doigt', dur=80)
        kit.contrechamp(D, HN, E, duree=48, label='contrechamp Hanane')
        yield kit.replique(D, 'hanane', "T'es le premier.", pose='regard_en_coin', dur=44)
        E.face = -1
        kit.gros_plan(D, E, duree=56, label='GP Evan crâneur')
        yield kit.replique(D, 'evan', "Alors j'suis le meilleur.", geste='geste_cool_du_doigt', fps=14, apres='sur_de_lui_yeux_mi_clos', dur=54)
        # ============================================================ 4. Ink entre sans un mot, de dos, écrit RÈGLE N° 1
        phrase('Ink')
        E.pose('neutre_profil'); E.face = -1
        IK.visible = True; IK.x = 230.0; IK.d = 70.0; IK.face = -1
        IK.play('marche', fps=14, loop='loop')
        kit.plan_a_deux(D, HN, E, duree=150, label='deux : Hanane / Evan, Ink passe au fond', remplir=0.8)
        membres(3)
        notif('ink', 'a rejoint le serveur.', slot=0, dur=70)
        sfx('ambiance/pas/pas_parquet_02', 0.35, dur=1.3, fo=0.3, align=False)

        def ink_marche():
            x0_ = IK.x
            for i in range(1, 37):
                IK.x = x0_ + (-10.0 - x0_) * (i / 36); yield 1
            IK.play('se_retourne_de_dos', fps=14, loop='once')
            yield 5
            IK.pose('de_dos')
        now(ink_marche())
        E.face = 1; E.look(IK)
        yield 26
        E.face = -1
        yield kit.replique(D, 'evan', 'Il dit jamais bonjour, lui ?', pose='pointe_du_doigt', dur=50)
        txt2 = '\nRÈGLE N° 1'
        segs2 = s9.craie_segments(txt2)
        keep(di.tableau(D, 4000, txt2, debut=0, duree=34))
        e_psy = D.fx('s09_craie', 36, 'over', segs=segs2, debut=0, duree=34, mode='psy')
        keep(e_psy)
        sfx('puissance/teleportation/magie_resonance_01', 0.25, dur=1.6, fo=0.6, align=False)
        ccut('insert : RÈGLE N° 1 (psychokinésie)', 0, 100.0, 5.6, hc=100, val='insert')
        cam.to(60, 'lin', zmul=1.05)
        yield kit.replique(D, 'hanane', 'Il écrit les règles. Laisse-le.', dur=58)
        # les deux rôles Fondateur
        E.face = -1
        kit.gros_plan(D, E, duree=50, label='GP Evan : rôle Fondateur')
        notif('evan', 'a reçu le rôle Fondateur', role='fondateur', slot=0, dur=64, snd='tech/notifications/ding_metallophone_01', vol=0.5)
        E.play('poing_leve_puis_pouce', fps=10, loop='once')
        yield 16
        notif('ink', 'a reçu le rôle Fondateur', role='fondateur', slot=1, dur=50, snd='tech/notifications/pop_instrument_01', vol=0.5)
        yield 12
        IK.pose('de_dos')
        cadre_prof('Ink, de dos, n\'a même pas réagi', IK.x, 24.0, IK.d, 12.0, duree=32, pousse=1.04)
        yield 32
        D.bg.pop('dof', None)
        # ============================================================ 5. Erzo : « C'est qui le plus fort ici ? »
        phrase('Erzo')
        E.pose('neutre_profil'); E.face = 1
        K.visible = True; K.x = X_ERZO; K.face = -1; K.d = 0.0
        K.pose('neutre_garde_profil')
        kit.plan_a_deux(D, E, K, duree=60, label='deux : Erzo débarque', remplir=0.8)
        K.x = 290.0
        K.play('marche_garde_3_4_rapide', fps=18, loop='loop')
        membres(4)
        notif('erzo', 'a rejoint le serveur.', slot=0, dur=66)

        def erzo_entre():
            x0_ = K.x
            for i in range(1, 19):
                K.x = x0_ + (X_ERZO - x0_) * ease(i / 18, 'out'); yield 1
                if i % 4 == 0: sfx('combat/pas/pas_baskets_0', 0.35, at=K)
            K.play('poings_entrechoques', fps=14, loop='once')
            yield 2
            u = U()
            lr_, lh_ = K.sh.lead_point(K.gk, K.faces, K.air)
            D.fx('sparks', 9, 'over', x=K.x + K.face * (lr_ - 3), y=K.y + lh_ - 1, n=12, speed=0.03 * u, scheme='white', spread=200, g=0.002 * u)
            sfx('combat/coups/claque_legere_02', 0.8, at=K)
            yield 3
            K.pose('poings_entrechoques_fixe')
        now(erzo_entre())
        HN.x = -175.0
        yield 26
        kit.gros_plan(D, K, duree=60, label='GP Erzo')
        yield kit.replique(D, 'erzo', "C'est qui le plus fort ici ?", pose='parle_bouche_ouverte', apres='neutre_garde_profil', dur=54)
        kit.gros_plan(D, E, duree=40, label='GP Evan : « Moi. »')
        yield kit.replique(D, 'evan', 'Moi.', pose='index_pointe_cool', dur=39)
        # ============================================================ 6. LA BAGARRE (≈ 6,5 s)
        phrase('combat 1 : rafale')
        D.kit['musique']['cles'] += [(D.f - 4, 0), (D.f + 6, -7)]
        E.face = 1; K.face = -1
        stance(E); stance(K)
        z = 8.6
        ccut('PM face à face', (EV[0].x + K.x) / 2, cam.cyg(z) + 3, z, hc=30)
        cam.follow(E, EA, K, zmin=7.4, zmax=11.0, padx=26, sp=0.35, sz=0.2)
        cam.to(16, 'in', zmul=1.08)
        sfx('combat/whoosh/whoosh_tres_court_0', 0.4)
        yield 16
        yield from blow('k_jab', 'block', 2, post=0, label='jab d\'Erzo paré')
        yield from blow('e_jab', 'hit', 1, camcut='pr', post=0, label='jab d\'Evan')
        pm('PM')
        yield from blow('e_kick', 'hit', 2, post=0, label='pied au menton')
        yield from blow('k_jab2', 'hit', 2, camcut='low', post=0, label='Erzo touche au ventre')
        pm('PM')
        yield from blow('e_direct', 'block', 2, post=0, label='direct d\'Evan paré')
        yield from blow('k_grand', 'hit', 3, camcut='pr', wh=1, react=False, post=0, label='GRAND DIRECT : Evan projeté')
        # PROJECTION d'Evan (sur le dos), suivie par la caméra
        e = ev(True)
        dd = 1 if e.x > K.x else -1
        e.face = -dd
        z = 7.6
        ccut('PM suivi : Evan projeté', e.x + dd * 34, cam.cyg(z) + 6, z, hc=32)
        cam.follow(E, EA, z=7.6, sp=0.5, offx=dd * 20)
        D.fx('lines_d', 10, 'screen', ang=0 if dd > 0 else 180, n=30, speed=420, len=700, alpha=0.35, fadein=1, fadeout=4)
        feuilles(e.x + dd * 30, 18, 20, 8, 1.6, dd * 0.8, dur=60, etendue=(30.0, 14.0, 40.0))
        nf = fly(e, 'evan', dd, 52, 10, apex=12, anim=('projete_sur_le_dos', 24, False), slide=20, n_slide=8)
        yield 4
        quip('erzo', 'Alors, le meilleur ?!', dur=34)
        yield nf - 4
        e = ev(True); e.pose('un_genou_a_terre'); e.face = -dd
        yield 5
        e = ev(True); e.face = -dd; e.play('se_releve', fps=10, loop='once')
        yield 9
        # ---------------------------------------------------------- 2e rafale : la vitesse, le combo, le coup final
        phrase('combat 2 : vitesse + final')
        pm('PM', z=8.4)
        s0 = 1 if EV[0].x > K.x else -1
        yield zip_to(K.x - s0 * 42, n=3, d_arc=38)
        EV[0].d = 0.0
        K.face = s0
        yield from blow('e_jab', 'hit', 1, back=True, post=0, label='il resurgit dans son dos : jab')
        quip('evan', 'Trop lent, papy !', dur=26)
        s0 = 1 if EV[0].x > K.x else -1
        yield 1
        yield zip_to(K.x - s0 * 42, n=3, d_arc=-30)
        EV[0].d = 0.0
        yield from blow('e_c1', 'hit', 1, post=0, label='combo : jab')
        yield from blow('e_c2', 'hit', 2, camcut='gp', post=0, label='combo : direct appuyé')
        pm('PM', z=8.0)
        yield from blow('e_c3', 'hit', 2, post=0, label='combo : pied latéral')
        # le coup FINAL : charge (la caméra pousse, fond qui s'assombrit), coup de pied haut, Erzo traverse la salle
        e = ev(False); e.pose('accroupi'); e.face = 1 if K.x > e.x else -1
        dk = e.face
        K.pose('touche', k=1); K.face = -dk
        D.fx('aura', 18, 'under', attach=e, scheme='blue', h=HC * 1.4, w=HC * 0.9, power=0.9, fadein=3, fadeout=3)
        D.fx('flash', 16, 'screen', color=(40, 30, 30), alpha=0.35, curve='in')
        D.fx('sparks', 14, 'over', x=e.x, y=10, n=14, speed=0.02 * U(), scheme='blue', spread=140, ang=90, g=0.0006 * U())
        sfx('puissance/charge/montee_puissance_0', 0.55, dur=0.7, fo=0.2)
        cam.to(16, 'in', zmul=cam.zmul * 1.18)
        yield 16
        hx, hy = yield from blow('e_kick', 'hit', 4, camcut='pr', wh=2, react=False, post=0, label='COUP FINAL : Erzo traverse la salle')
        sfx('combat/sol/craquement_sec_0', 0.6, at=K)

        def apres_kick(a=e):
            yield 8                                       # la jambe est redescendue : il regarde Erzo partir, sûr de lui
            a.pose('sur_de_lui_yeux_mi_clos'); a.face = dk
        now(apres_kick())
        cam.to(12, 'out', zmul=cam.zmul * 0.70)            # dézoom pendant la secousse (recette « final »)
        # PROJECTION en profondeur : Erzo part vers le fond de la salle et s'écrase dans le mur, sous le tableau
        xk0 = K.x; xk1 = max(-125.0, min(125.0, K.x + dk * 60))
        print(f'  [vol final] K.x={K.x:.1f} dk={dk} -> {xk1:.1f}')
        ccut('PL suivi : Erzo traverse la salle', xk0 + (xk1 - xk0) * 0.25, 40.0, 6.2, hc=40)
        cam.to(14, 'out', cx=xk1, zmul=1.06)
        K.pose('touche', k=2, air=True)
        K.trail_n = 3; K.trail_sil = (60, 120, 255); K.trail_alpha = 0.4; K.trail_step = 1
        sfx('combat/whoosh/whoosh_lourd_', 0.9, at=K)
        D.fx('lines_d', 12, 'screen', ang=0 if dk < 0 else 180, n=30, speed=420, len=700, alpha=0.32, fadein=1, fadeout=4)
        own(K)
        for i in range(1, 15):
            u = 1 - (1 - i / 14) ** 1.6
            K.x = xk0 + (xk1 - xk0) * u; K.d = 150.0 * u; K.y = 22.0 * math.sin(math.pi * min(1.0, u * 0.62)) + 4 * u
            if i % 3 == 0: dust(K.x, 0, 'dust_s', layer='under', dur=10, d=K.d)
            yield 1
        K.trail_n = 0
        cadre_prof('impact : Erzo dans le mur sous le tableau', K.x, 36.0, K.d, 10.0, duree=24, pousse=1.0)
        D.decal('mur_cratere', K.x, 30.0, 18.0)
        D.fx('debris', 22, 'over', x=K.x, y=30, n=16, speed=1.5, ang=-90 * dk + 90, spread=120, g=0.12, pal='rock', size=1.2)
        dust(K.x, 30, 'dust_l', dur=22, d=K.d)
        feuilles(K.x, 40, 140, 14, 2.4, -dk * 0.6, dur=70, etendue=(40.0, 20.0, 20.0))
        cam.shake(60, 10)
        sfx('puissance/debris/impact_mur_pierre_01', 1.0, coup=4)
        sfx('puissance/debris/retombee_debris_0', 0.6)
        kit.impact(D, E, 'mur', 4, 'Erzo dans le mur du fond (mur_cratere)')
        TL['impacts'][-1]['resultat'] = 'décor'
        yield 4
        for i in range(1, 7):
            K.y = 34.0 * (1 - ease(i / 6, 'in')); yield 1
        K.y = 0.0; K.air = False
        K.play('tombe_assis_sonne', fps=10, loop='once')
        dust(K.x, 0, 'dust_m', dur=16, d=K.d)
        sfx('combat/chutes/chute_corps_sourde_0', 0.7)
        yield 6
        D.kit['musique']['cles'] += [(D.f, -7), (D.f + 10, 0)]
        # ============================================================ 7. « Tout ça pour ça. »
        phrase('Tout ça pour ça')
        D.bg.pop('dof', None)
        HN.x = X_HAN; HN.face = 1; HN.pose('regard_camera')
        kit.gros_plan(D, HN, duree=46, label='GP Hanane blasée')
        yield kit.replique(D, 'hanane', 'Tout ça pour ça.', dur=44)
        K.pose('sonne_etoiles')
        cadre_prof('Erzo sonné sous le cratère', K.x, 26.0, K.d, 15.0, duree=50)
        yield kit.replique(D, 'erzo', '…Revanche demain.', dur=46)
        D.bg.pop('dof', None)
        e = ev(False); e.face = 1; e.pose('sur_de_lui_yeux_mi_clos')
        kit.gros_plan(D, e, duree=44, label='GP Evan : « Quand tu veux. »')
        yield kit.replique(D, 'evan', 'Quand tu veux.', pose='pouce_leve_profil', dur=42)
        # ============================================================ 8. les arrivées en cascade
        phrase('montage : les arrivées')
        K.visible = False; IK.visible = False
        K.d = 0.0; K.x = X_ERZO
        e = ev(False); e.x = 0.0; e.d = 0.0; e.y = 0.0; e.face = 1; e.pose('neutre_profil')
        HN.visible = False
        aura(0.30)
        # Ashura apparaît (chaos control)
        AS.visible = True; AS.x = 95.0; AS.face = -1
        AS.play('chaos_control_reapparition_sol', fps=12, loop='once')
        kit.plan_a_deux(D, E, AS, duree=34, label='Ashura apparaît', remplir=0.72)
        D.fx('ring', 10, 'under', x=AS.x, y=16, r0=4, r1=30, flat=1.0, width=2.0, alpha=0.7, color=(150, 255, 190))
        sfx('puissance/teleportation/apparition_claque_01', 0.7, at=AS)
        membres(5)
        notif('ashura', 'a rejoint le serveur.', slot=0, dur=40, snd='tech/notifications/pop_instrument_01', vol=0.5)
        yield 4
        aura(0.42); eclat(E)
        yield 6
        AS.pose('bras_croises')
        yield 4
        yield kit.replique(D, 'ashura', 'Je marche pas, moi. Je me téléporte.', dur=62)
        # Luna arrive en courant et dérape
        AS.visible = False
        LN.visible = True; LN.x = -95.0; LN.face = 1; LN.pose('neutre_bras_croises')
        e = ev(False); e.face = -1
        kit.plan_a_deux(D, LN, E, duree=34, label='Luna dérape', remplir=0.62)
        LN.x = -330.0
        LN.play('court', fps=22, loop='loop')

        def luna_entre():
            x0_ = LN.x
            for i in range(1, 9):
                LN.x = x0_ + (-95.0 - x0_) * ease(i / 8, 'out'); yield 1
            LN.play('derape', fps=14, loop='once'); dust(LN.x, 0, 'skid', layer='under', dur=12, vx=0.5)
            sfx('combat/chutes/glissade_legere_0', 0.5, at=LN)
            yield 6
            LN.play('leve_le_nez_hmph', fps=10, loop='once')
        now(luna_entre())
        sfx('combat/pas/course_0', 0.4, at=LN)
        yield 8
        membres(6)
        notif('luna', 'a rejoint le serveur.', slot=0, dur=36, snd='tech/notifications/pop_instrument_01', vol=0.5)
        aura(0.55); eclat(E)
        yield 12
        yield kit.replique(D, 'luna', 'Moi je trouve ça très bien, ici.', pose='nez_en_l_air_hmph', dur=56)
        # Darky descend dans sa machine
        LN.visible = False
        e = ev(False); e.face = 1; e.pose('regarde_en_l_air')
        DK.visible = True; DK.x = 120.0; DK.face = -1; DK.y = 70.0; DK.pose('aux_commandes_machine_ronde')
        kit.plan_a_deux(D, E, DK, duree=34, label='Darky et sa machine', remplir=0.7)
        cam.cut(cx=cam.cx, cy=cam.cy + 6, z=cam.z * 0.92, hc=cam.hc_base, auto_hc=False)
        cam.to(34, 'lin', zmul=1.03)
        sfx('puissance/vent/souffle_propulseur_0', 0.45, dur=1.4, fo=0.4)

        def darky_descend():
            for i in range(1, 15):
                DK.y = 70.0 - 58.0 * ease(i / 14, 'out'); yield 1
            for i in range(60):
                DK.y = 12.0 + 1.5 * math.sin(i * 0.25); yield 1
        now(darky_descend())
        yield 8
        membres(7)
        notif('darky', 'a rejoint le serveur.', slot=0, dur=36, snd='tech/notifications/pop_instrument_01', vol=0.5)
        aura(0.68); eclat(E)
        yield 22
        # Sasaki arrive… et appuie déjà sur un bouton (celui de la machine de Darky)
        e = ev(False); e.visible = False
        SK.visible = True; SK.x = 215.0; SK.face = -1; SK.pose('neutre_profil')
        kit.plan_a_deux(D, DK, SK, duree=46, label='Sasaki appuie sur le bouton', remplir=0.7)
        SK.play('petit_saut', fps=10, loop='once')
        membres(8)
        notif('sasaki', 'a rejoint le serveur.', slot=0, dur=40, snd='tech/notifications/pop_instrument_01', vol=0.5)
        yield 8
        SK.play('tend_la_main_devant_lui', fps=14, loop='once')
        yield 8
        sfx('tech/clavier/bouton_interface_08', 0.8, at=SK)
        yield 5
        D.fx('puff', 22, 'over', x=DK.x, y=DK.y + 24, kind='smoke_m', scale=1.3)
        D.fx('puff', 14, 'over', x=DK.x + 6, y=DK.y + 18, kind='fire_s', scale=1.0)
        D.fx('sparks', 12, 'over', x=DK.x, y=DK.y + 24, n=16, speed=0.02 * U(), scheme='fire', spread=360, g=0.001 * U())
        cam.shake(24, 8)
        sfx('puissance/explosions/explosion_moyenne_0', 0.65, at=DK)
        sfx('puissance/electricite/court_circuit_0', 0.5, at=DK)
        SK.pose('oups_main_devant_la_bouche')
        yield 8
        # « BORDEL SASAKI !!! »
        DK.pose('choque_moustache_roussie'); DK.y = 0.0
        kit.gros_plan(D, DK, duree=40, label='GP Darky roussi', cote=0.5)
        D.fx('puff', 30, 'over', x=DK.x - 8, y=DK.y + 30, kind='smoke_m', scale=0.9, vy=0.3)
        cam.shake(10, 8)
        yield kit.replique(D, 'darky', 'BORDEL SASAKI !!!', pos='cri', dur=40)
        # la salle se remplit (plan d'établissement < 2 s), le compteur s'emballe, l'aura grandit
        phrase('montage : la salle se remplit')
        DK.visible = False; SK.visible = False
        e = ev(False); e.visible = True; e.x = 0.0; e.face = 1; e.pose('neutre_profil')
        for a, x_, f_, p_ in ((HN, -70.0, 1, 'neutre_poings_sur_hanches'), (K, 75.0, -1, 'neutre_3_4_calme'),
                              (AS, 140.0, -1, 'bras_croises'), (LN, -135.0, 1, 'neutre_bras_croises'),
                              (DK, -205.0, 1, 'neutre'), (SK, 200.0, -1, 'neutre_profil')):
            a.visible = True; a.x = x_; a.face = f_; a.pose(p_); a.d = 0.0; a.y = 0.0
        IK.visible = True; IK.x = -10.0; IK.d = 70.0; IK.pose('de_dos')
        kit.plan_large(D, 0, z=3.0, pieds=0.72, hc=34, duree=56, label='PL la salle se remplit', pousse=1.03)
        aura(0.85)
        PNJS = []
        kit.replique(D, 'hanane', 'Plus on était, plus il brillait.', pos='bas', dur=70)
        for i in range(len(PNJ)):
            PNJS.append(pnj_pop(i))
            D.fx('puff', 10, 'under', x=PNJ[i][0], y=0, kind='white_m', scale=0.7, d=PNJ[i][1])
            if i % 2 == 0: sfx('tech/notifications/pop_instrument_01', 0.30)
            if i in (1, 4, 7):
                notif(None, 'a rejoint le serveur.', title=PNJ[i][4], slot={1: 0, 4: 1, 7: 2}[i], dur=22, snd=None)
            if i == 3: membres(37)
            if i == 7: membres(300)
            yield 4
        eclat(E, big=True)
        yield 12
        # gros plan : l'aura grandit… le millième membre : OR une seconde (on la reverra au final)
        kit.gros_plan(D, E, duree=80, label='GP Evan : l\'aura grandit, OR au millième', pousse=1.06)
        aura(1.15); eclat(E, big=True)
        membres(999)
        sfx('puissance/charge/aura_0', 0.5, dur=1.0, fo=0.3)
        yield 12
        membres(1000)
        notif(None, 'a rejoint le serveur.', title='Membre n° 1 000', slot=0, dur=40, snd='tech/notifications/jingle_metallophone_01', vol=0.5)
        E.skin = 'gold'
        aura(1.4, 'gold', dur=30)
        D.fx('rays', 30, 'under', x=E.x, y=E.y + 18, n=14, len=2.2 * HC, color=(120, 220, 255), alpha=0.55, spin=0.6, fadein=3, fadeout=8)
        D.fx('flash', 6, 'top', color=(150, 230, 255), alpha=0.45, curve='out')
        D.fx('sparks', 20, 'over', x=E.x, y=E.y + 18, n=24, speed=0.025 * U(), scheme='gold', spread=360, g=0.0004 * U())
        cam.shake(14, 8); cam.punch(0.06)
        sfx('puissance/teleportation/magie_scintille_05', 0.6)
        sfx('puissance/charge/montee_puissance_0', 0.4, dur=1.0, fo=0.3)
        yield 30
        E.skin = None
        aura(1.0)
        membres(1024)
        yield 14
        # ============================================================ 9. plus tard : la propriété
        phrase('plus tard : le transfert')
        for e_ in PNJS: D.stop_fx(e_, 1)
        for a in (K, AS, LN, DK, SK, IK): a.visible = False
        aura(0)
        e = ev(False); e.x = X_EVAN; e.face = -1; e.pose('neutre_profil')
        HN.x = X_HAN + 30; HN.face = 1; HN.pose('neutre_poings_sur_hanches')
        D.fx('flash', 10, 'top', color=(230, 240, 248), alpha=0.6, curve='out')
        sfx('ambiance/papier/page_tournee_0', 0.45)
        kit.champ(D, HN, E, duree=90, label='champ Hanane (plus tard)')
        yield 3
        yield kit.replique(D, 'hanane', "Il lui faut quelqu'un qui est là tous les soirs.", pose='bras_ecartes_paumes_ouvertes', dur=80)
        kit.gros_plan(D, HN, duree=56, label='GP Hanane')
        yield kit.replique(D, 'hanane', "T'es là tous les soirs.", geste='ecarte_les_bras_puis_pointe', fps=5, apres='pointe_du_doigt', dur=54)
        kit.gros_plan(D, E, duree=46, label='GP Evan : « Moi ? »')
        yield kit.replique(D, 'evan', 'Moi ?', pose='gene_main_derriere_la_tete', dur=40)
        kit.gros_plan(D, HN, duree=40, label='GP Hanane : « Toi. »')
        yield kit.replique(D, 'hanane', 'Toi.', pose='regard_en_coin', dur=36)
        # la fenêtre de transfert (on la reverra à la scène 14)
        E.pose('neutre_profil'); HN.pose('neutre_poings_sur_hanches')
        kit.plan_a_deux(D, HN, E, duree=40, label='deux : la fenêtre de transfert', remplir=0.66)
        D.ui('s09_transfert', 94, cible='Evan', avatar='evan', t_clic=66, voile=0.45)
        sfx('tech/notifications/ding_instrument_01', 0.45)
        yield 38
        HN.pose('yeux_fermes'); E.pose('gene_sueur')
        kit.plan_a_deux(D, HN, E, duree=30, label='deux serré : Hanane hésite, puis clique', remplir=0.94)
        yield 18
        HN.pose('regard_en_coin')
        yield 10
        sfx('tech/clavier/clic_bouton_01', 0.9); sfx('tech/clavier/bouton_interface_02', 0.5)
        yield 4
        HN.pose('neutre_poings_sur_hanches'); E.pose('neutre_profil')
        kit.plan_a_deux(D, HN, E, duree=40, label='deux : propriété transférée', remplir=0.66)
        yield 12
        notif('evan', 'est maintenant propriétaire du serveur.', role='proprietaire', slot=0, dur=80,
              snd='tech/notifications/jingle_metallophone_01', vol=0.55)
        aura(0.9); eclat(E, big=True)
        yield 14
        kit.gros_plan(D, E, duree=80, label='GP Evan : « Personne y touchera. »', pousse=1.05)
        aura(0.22)
        e = ev(True); e.face = -1
        yield kit.replique(D, 'evan', 'Personne y touchera. Jamais.', acteur=EA, pose='colere_poing', dur=62)
        # dernier plan (≤ 2 s) : tous les deux de dos devant le tableau BIENVENUE / RÈGLE N° 1, la caméra recule
        e = ev(False); e.x = X_EVAN - 10; e.pose('de_dos')
        HN.x = X_HAN + 40; HN.pose('de_dos')
        kit.plan_large(D, -35.0, z=5.0, pieds=0.90, hc=60, duree=60, pousse=0.93, label='PL final : de dos devant le tableau')
        keep(di.poussiere(D, 60, 'bienvenue', n=40))
        yield 36
        D.mark('fin')
        yield 1

    D.run(main())
    return D


def build_final():
    if 'fin' not in PASSE:
        D0 = _build(3000)
        PASSE['fin'] = D0.marks['fin'] + 24
        print(f"  (passe 1 : fin à l'image {PASSE['fin']})")
    D = _build(PASSE['fin'])
    # le flash-back se referme sur un blanc chaud (14 dernières images)
    N = len(D.frames)
    for i in range(N - 14, N):
        a = (i - (N - 14) + 0.5) / 14
        D.frames[i]['post'] = dict(D.frames[i]['post']); D.frames[i]['post']['fade'] = (FIN_COUL, min(1.0, a))
    verifs(D)
    return D


# ------------------------------------------------------------------------------------------- vérifications
def verifs(D):
    """garde-fous (images « à éviter », corps qui se rentrent dedans, premier contact) et mesures de rythme"""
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
        if fr_.get('impact'): continue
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
        if imp.get('resultat') == 'décor': continue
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
    # rythme : combat = phrases « combat … » jusqu'à la phrase suivante
    imps = [i for i in TL['impacts'] if i.get('resultat') != 'décor']
    ph = TL['phrases']
    spans = [(p['image'], q['image'], p['nom']) for p, q in zip(ph, ph[1:] + [dict(image=D.N)])]
    combat = [(a, b) for a, b, n in spans if n.startswith('combat')]
    tc = sum(b - a for a, b in combat) / FPS
    nc = sum(1 for i in imps if any(a <= i['image'] < b for a, b in combat))
    cuts = sorted({c['image'] for c in TL['coupes'] if c['image'] > 0})
    cuts_combat = [c for c in cuts if any(a <= c < b for a, b in combat)]
    dial = [(a, b) for a, b, n in spans if not n.startswith('combat')]
    td = sum(b - a for a, b in dial) / FPS
    cuts_dial = [c for c in cuts if any(a <= c < b for a, b in dial)]
    gaps = []
    rep = sorted(TL['repliques'], key=lambda r: r['image'])
    for r1, r2 in zip(rep, rep[1:]):
        gaps.append(round((r2['image'] - (r1['image'] + r1['duree_images'])) / FPS, 2))
    longest = 0.0
    for a, b in combat:
        fs = [a] + sorted(i['image'] for i in imps if a <= i['image'] < b) + [b]
        longest = max(longest, max(y - x for x, y in zip(fs, fs[1:])) / FPS)
    allcuts = [0] + cuts + [D.N]
    longest_shot = max((b - a) / FPS for a, b in zip(allcuts, allcuts[1:]))
    TL['rythme'] = dict(
        duree_s=round(D.N / FPS, 2), contacts=len(imps), temps_de_combat_s=round(tc, 2), contacts_en_combat=nc,
        contacts_par_s_combat=round(nc / max(tc, 1e-6), 2), contacts_par_s_scene=round(len(imps) / (D.N / FPS), 2),
        coupes=len(cuts), coupes_par_min=round(len(cuts) / (D.N / FPS / 60), 1),
        coupes_par_min_combat=round(len(cuts_combat) / max(tc / 60, 1e-6), 1),
        plan_moyen_combat_s=round(tc / max(1, len(cuts_combat) + 1), 2),
        plan_moyen_hors_combat_s=round(td / max(1, len(cuts_dial)), 2),
        plus_long_plan_s=round(longest_shot, 2),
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
    sel = os.environ.get('S09_RAFALES')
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
        kit.run(build_final, NOM, fondu=(6, 0), titre='scène 9 « Le jour où tout a commencé »', argv=argv)
