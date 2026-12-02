"""SCÈNE 2 « Le match » (story/structure.md §4, fiche 2) — Evan contre Erzo, vitesse contre force, au coucher du soleil.

  python3 -I scenes/s02_le_match.py            construit, mixe, rend -> out/film/s02.mp4 (+ s02_timeline.json, s02_credits.txt)
  python3 -I scenes/s02_le_match.py build      construction + timeline + crédits + mesures de rythme (quelques secondes)
  python3 -I scenes/s02_le_match.py png [f …]  images de contrôle
  python3 -I scenes/s02_le_match.py planches   planche-contact 2 images/s + rafales ±4 images autour des impacts

RYTHME (exigence n° 1 de l'utilisateur : « c'est lent, les chorégraphies manquent de testostérone ») : phrases de combat
tension -> rafale (un coup toutes les 6-9 images, les deux camps attaquent, parent, esquivent) -> coup lourd (arrêt sur image,
secousse, coupe x2) -> conséquence (glissade, projection suivie) -> respiration courte jamais vide (vanne, provocation).
Musique : « Vilified » (Matthew Pablo, CC-BY 3.0), 152 BPM (un temps = 12 images) : le grand direct d'Erzo tombe sur le
temps 192,89 s du morceau ; la musique se COUPE net sur ce coup (silence, grondement) et revient dans le creux du morceau ;
la homing attack tombe sur la relance de 206,45 s.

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
T_PUNCH = 192.89          # temps du morceau (s) sur lequel tombe le grand direct d'Erzo (un temps fort, 152 BPM)
T_HOMING = 206.45         # relance du morceau après le creux : la homing attack d'Evan
LUM = 'coucher'

# ------------------------------------------------------------------------------------------- PLAN-MASQUE
# La cour vue depuis l'entrée ; préau et gradins à GAUCHE (x < -188), tour de l'horloge au fond (x ≈ 0).
#   la bande sous le préau, devant les gradins :  Ink (-440, d 150, de dos devant ses logs)  Hanane (-330, d 110)
#   Darky (-300, d 70)   Ashura (apparaît à -280, d 100)   Sasaki (-250, d 25, filme)   Luna, arbitre (-185, d 45)
#   le terrain : Evan (60) contre Erzo (160) ; le combat dérive entre x = 0 et 320 ; le grand direct envoie Evan
#   vers la GAUCHE (vers la bande) : il retombe et laboure le gravier jusqu'aux pieds de Luna (x ≈ -130).
X_EVAN0, X_ERZO0 = 60.0, 160.0
BANDE = dict(sasaki=(-250.0, 25.0, 1), darky=(-300.0, 70.0, 1), hanane=(-330.0, 110.0, 1), ink=(-440.0, 150.0, 1),
             luna=(-185.0, 45.0, 1), ashura=(-280.0, 100.0, 1))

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
}
FREEZE = {1: 2, 2: 3, 3: 6, 4: 9}
PASSE = {}               # 1re construction : repères (image du grand direct, fin) pour caler la musique et la durée


def build():
    if not PASSE:
        D0 = _build(3600, 0.0)
        PASSE.update(D0.marks)
        print(f"  (1re passe : grand direct à l'image {PASSE['punch']}, homing {PASSE['homing']}, fin {PASSE['fin']})")
    debut = T_PUNCH - PASSE['punch'] / FPS
    return _build(PASSE['fin'], debut)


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

    TINT = {'W': dict(sil=(247, 253, 253)), 'r': dict(mul=(0.78, 0.78, 0.78), add=(6, 4, 48)),
            'q': dict(mul=(0.88, 0.88, 0.88), add=(3, 2, 26)), 'S': dict(mul=(0.62, 0.55, 0.66), add=(10, 0, 10))}

    def tint(V, seq='qWrq'):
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

    def hitfx(Vic, hx, hy, power, scheme, ang):
        u = U()
        r = {1: 0.05, 2: 0.066, 3: 0.085, 4: 0.11}[power] * u
        D.fx('hit', 4 + power, 'under', x=hx, y=hy, r=r, scheme=scheme, ang=ang, n=11, streaks=4 + 3 * power)
        D.fx('sparks', 8 + 2 * power, 'over', x=hx, y=hy, n=5 + 4 * power, speed=(0.010 + 0.004 * power) * u, scheme=scheme,
             ang=ang, spread=60, g=0.0012 * u)
        if power >= 3:
            D.fx('ring', 7 + power, 'under', x=hx, y=hy, r0=0.02 * u, r1=(0.10 + 0.035 * power) * u, flat=1.0, width=2.0, alpha=0.75)
        if power >= 4:
            D.fx('hit', 8, 'under', delay=3, x=hx, y=hy, r=r * 1.5, scheme=scheme, ang=ang, n=9, streaks=10)
            D.fx('lines_r', 8, 'screen', delay=2, x=hx, y=hy, n=56, inner=0.34, alpha=0.6, fadeout=5)
        cam.shake({1: 12, 2: 22, 3: 40, 4: 64}[power], {1: 5, 2: 7, 3: 10, 4: 14}[power])
        cam.punch({1: 0.03, 2: 0.06, 3: 0.10, 4: 0.14}[power])
        Vic.jit = 0.6 + 0.5 * power

    def blockfx(hx, hy, power, ang):
        u = U()
        D.fx('hit', 4, 'under', x=hx, y=hy, r=0.05 * u, scheme='white', ang=ang, n=8, streaks=5)
        D.fx('sparks', 10, 'over', x=hx, y=hy, n=12 + 4 * power, speed=0.018 * u, scheme='white', ang=ang + 180, spread=110,
             g=0.0015 * u)
        D.fx('ring', 7, 'under', x=hx, y=hy, r0=0.02 * u, r1=0.11 * u, flat=1.0, width=2.0, alpha=0.6, color=(255, 240, 220))
        cam.shake(10 + 6 * power, 6); cam.punch(0.03)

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
        """joue des images choisies d'une animation (une seule fois) ; ('G',) = garde ; stance à la fin"""
        def g():
            last = 0
            for (t, k) in seq:
                if t > last:
                    yield t - last; last = t
                if OWN[key] is not tok: return
                if k == 'G': ev(True).pose('garde_haute')
                elif k == 'S': stance(a)
                else:
                    if a.frames is not a.sh.anim(anim)['frames'] or a.fps != 0: a.play(anim, fps=0, loop='once', air=air)
                    a.t = float(k); a._set()
            yield 1
        return now(g())

    def log_impact(A, V, mv_anim, power, res, label, n, ang):
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), attaquant=A.char, cible=V.char,
                                  entree_catalogue=f'{A.char}.{mv_anim}', image_planche=A.gk, image_cible=V.gk, contact_px=int(n),
                                  puissance=power, resultat=res, note=label, phrase=PH[0]))

    PH = ['']
    STATS = dict(dernier=None)

    def blow(mv, res='hit', power=2, push=None, camcut=None, wh=0, post=2, label='', scheme=None, back=False, stagger=False,
             hurt=None, lead=None, fz=None, react=True):
        """UN coup complet, impact au pixel à l'image F = maintenant + lead. res : hit | block | whiff.
        camcut : None | 'pr' | 'gp' | 'low' | 'pm' (coupe à l'image de contact, x2) ; wh = images blanches.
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
        A.face = d
        V.face = d if back else -d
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
        L = lead or max(2, -min(o for o, _ in pre))
        seq = [(L + o, k) for (o, k) in pre if L + o >= 0]
        keys(A, anim, seq, tokA, key)
        tmove(key, xk, L, 'in')
        keep_clear(key, V, L - 1)
        sfx(pick('combat/whoosh/whoosh_tres_court_') if power <= 2 else pick('combat/whoosh/whoosh_rapide_'), 0.55,
            f=D.f + L - 1, at=A)
        yield L
        # ---------------- IMAGE DE CONTACT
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
                hitfx(V, hx, hy, power, sch, ang)
                tint(V, {1: 'qq', 2: 'qWq', 3: 'qWrq', 4: 'qWWrS'}[power])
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
            freeze(fz if fz is not None else (FREEZE[power] if res == 'hit' else 2))
        # ---------------- après le contact (tâches 'act' : elles attendent la fin de l'arrêt sur image)
        pseq = [(o, k) for (o, k) in posts] + [((posts[-1][0] if posts else 0) + 3, 'S')]
        keys(A, anim, pseq, tokA, key)
        if react and res != 'whiff':
            pu = push if push is not None else ({1: 4, 2: 8, 3: 16, 4: 24}[power] if res == 'hit' else 4 + 2 * power)
            pd = 1 if back else d
            tv = OWN[vkey]

            def reaction():
                yield 1
                if OWN[vkey] is not tv: return
                v = K if vkey == 'erzo' else EV[0]
                if res == 'hit':
                    if v is K:
                        K.pose('touche', k=0 if power <= 1 else 1, air=False)
                        if hurt: K.pose(*hurt) if isinstance(hurt, tuple) else K.pose(hurt)
                    else:
                        if hurt: (lambda e_: e_.pose(*hurt) if isinstance(hurt, tuple) else e_.pose(hurt))(ev(False) if hurt[0] != 'EA' else ev(True))
                        elif power <= 2: ev(True).pose('touche_au_ventre', k=0)
                        else: ev(False).pose('touche_tombe_assis_sonne', k=1)
                    v = K if vkey == 'erzo' else EV[0]
                    v.face = -pd if not back else pd
                    dust(v.x, 0, 'skid', vx=pd * 0.5, layer='under', dur=12)
                    if power >= 3: sfx('combat/chutes/glissade_terre_', 0.45, at=v)
                tmove(vkey, v.x + pd * pu, 5 if res == 'block' else 6, 'out')
                yield 9
                if OWN[vkey] is tv: stance(K if vkey == 'erzo' else EV[0])
            now(reaction())
        yield (fz if fz is not None else (FREEZE[power] if res == 'hit' else 2)) + post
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

    def wait_freeze():
        while D.freeze > 0: yield 1

    def flare_eye(a, scheme='blue', size=30):
        fr = a.sh.frame(a.gk, a.faces, a.air)
        D.fx('flare', 8, 'over', x=a.x + a.face * 2, y=a.y + a.sh.stand_h * 0.78, size=size, scheme=scheme)

    def crowd(f=None, vol=0.5, dur=2.5):
        sfx('ambiance/foule_reactions/acclamations_ados_', vol, f=f, dur=dur, fi=0.05, fo=0.8, align=False)

    # ================================================================== LE FILM
    def main():
        # ============================================================ 0. OUVERTURE : les paris, la provocation (≈ 10 s)
        phrase('ouverture')
        sfx('ambiance/vent/vent_parc_01', 0.5, dur=11.0, fi=0.3, fo=1.0, align=False)
        # P1 plan d'ensemble (1,6 s) : le soleil couchant, les deux face à face, la bande sous le préau
        kit.plan_large(D, -130, z=3.6, pieds=0.80, hc=38, duree=48, label='PL la cour au coucher', pousse=1.035)
        TL['coupes'][-1]['plan'] = 'large'
        E.pose('neutre_profil'); K.pose('neutre_garde_profil')
        D.fx('motes', 48, 'over', kind='dust', n=14, wind=(0.6, -0.2), alpha=0.5, fadein=1, fadeout=6)
        crowd(f=4, vol=0.35, dur=1.8)
        yield 46
        # P2 Darky (gros plan) : le pari
        gp(DK, 'GP Darky', duree=48)
        yield 2
        yield kit.replique(D, 'darky', '10 balles sur Erzo.', pose='pointe_du_doigt', dur=44)
        # P3 Hanane
        gp(HN, 'GP Hanane', duree=46)
        HN.face = 1
        yield 2
        yield kit.replique(D, 'hanane', "T'as jamais eu 10 balles.", pose='regard_en_coin', dur=44)
        # P4 insert : le téléphone de Sasaki filme (« REC ») — c'est la vidéo du best-of (et de la sc. 10/16)
        z4 = 7.2
        ccut('insert REC (téléphone de Sasaki)', (E.x + K.x) / 2, cam.cyg(z4) + 4, z4, hc=30, val='insert')
        cam.to(30, 'out', zmul=1.12)
        D.fx('s02_rec', 30, 'top', t0=3.0)
        sfx('tech/clavier/clic_bouton_01', 0.5)
        yield 30
        # P5 Erzo : provocation (poings qui s'entrechoquent, étincelles)
        K.face = -1; K.pose('poings_entrechoques_fixe')
        kit.gros_plan(D, K, duree=52, label='GP Erzo')
        u = U()
        lr, lh = K.sh.lead_point(K.gk, K.faces, K.air)
        D.fx('sparks', 9, 'over', x=K.x + K.face * (lr - 3), y=K.y + lh - 1, n=12, speed=0.03 * u, scheme='white', spread=200, g=0.002 * u)
        sfx('combat/coups/claque_legere_02', 0.8, at=K)
        yield 3
        yield kit.replique(D, 'erzo', "J'vais t'enterrer, Evan.", dur=46, apres='neutre_garde_profil')
        # P6 Evan : la réponse
        E.face = 1
        kit.gros_plan(D, E, duree=52, label='GP Evan')
        yield 2
        yield kit.replique(D, 'evan', 'Faudrait déjà me toucher, papy.', pose='index_pointe_cool', dur=48, apres='neutre_profil')
        # P7 Luna, arbitre : GO
        gp(LN, 'GP Luna (arbitre)', duree=24, pousse=1.06)
        cam.shake(8, 6)
        yield kit.replique(D, 'luna', 'GO !', pos='cri', pose='crie_bras_leve', dur=22)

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
        sfx('combat/whoosh/dash_ultra_rapide_02', 0.6, at=E)
        S.dusty(E, 8, every=2, k='dust_s', back=6); S.dusty(K, 8, every=2, k='dust_s', back=6)
        D.fx('lines_d', 10, 'screen', ang=180, n=28, speed=320, len=600, alpha=0.3, fadein=2, fadeout=4)
        own(E); own(K)
        tmove('evan', X_EVAN0 + 32, 8, 'in'); tmove('erzo', X_ERZO0 - 24, 8, 'in')
        yield 8
        # le CHOC : le pied d'Evan contre le poing d'Erzo (les deux images de contact à la même image)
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
        hitfx(K, hx, hy, 3, 'white', 0)
        D.fx('ring', 12, 'under', x=hx, y=0.5, r0=0.02 * U(), r1=0.55 * U(), flat=0.25, width=3.0, alpha=0.8)
        dust(hx, 0, 'dust_l', layer='under', dur=20)
        sfx('combat/coups/coup_tres_lourd_kungfu_', 1.0, coup=3); sfx('combat/parades/parade_lourde_', 0.9, coup=3)
        freeze(6)
        yield 6
        tok = own(E); own(K)
        tmove('evan', E.x - 14, 6, 'out'); tmove('erzo', K.x + 14, 6, 'out')
        dust(E.x, 0, 'skid', vx=-0.5, layer='under'); dust(K.x, 0, 'skid', vx=0.5, layer='under')
        stance(E); stance(K)
        yield 3
        pm('PM rafale 1')
        yield 3
        # rafale 1 : Erzo attaque, Evan pare, puis Evan prend le dessus
        yield from blow('k_jab', 'block', 2, label='jab bloqué')
        yield from blow('k_jab2', 'block', 2, camcut='pr', post=1, label='2e jab bloqué')
        pm('PM')
        yield from blow('e_jab', 'hit', 1, post=1, label='jab au visage')
        yield from blow('e_kick', 'hit', 2, camcut='low', label='pied au menton')
        pm('PM')
        yield from blow('k_jab2', 'hit', 2, post=1, label='Erzo touche au ventre')
        yield from blow('k_grand', 'whiff', 2, post=0, label='Evan passe dessous')
        yield from blow('e_tacle', 'hit', 3, camcut='pr', wh=1, push=30, post=6, label='tacle aux jambes : Erzo glisse sur le dos',
                        hurt=('touche', 2))
        # conséquence : Erzo glisse en arrière (réception glissée), poussière
        K.pose('reception_glissee', k=1); K.y = 0
        dust(K.x, 0, 'dust_m', layer='under', dur=18)
        sfx('combat/chutes/glissade_pierre_', 0.5, at=K)
        yield 6
        # respiration : la vanne
        K.face = -1; K.pose('colere_garde_face'); K.x = K.x
        kit.gros_plan(D, K, duree=44, label='GP Erzo')
        yield kit.replique(D, 'erzo', "C'est tout ?!", pos='cri', dur=34)
        E.face = 1; ev(False).pose('sur_de_lui_yeux_mi_clos')
        kit.gros_plan(D, EV[0], duree=40, label='GP Evan')
        yield kit.replique(D, 'evan', 'Échauffement.', dur=36)

        # ============================================================ 2. PHRASE 2 : la vitesse (il passe derrière)
        phrase('2 vitesse')
        stance(E); stance(K)
        pm('PM charge', z=8.5)
        K.play('court_vite', fps=18, loop='loop'); own(K)
        tmove('erzo', EV[0].x + 46, 8, 'in')
        sfx('combat/pas/course_0', 0.5, at=K)
        yield 6
        yield from blow('k_grandb', 'whiff', 2, post=0, label="Erzo frappe dans le vide : Evan n'est plus là")
        # Evan file derrière lui (traînée), coup de pied latéral dans le dos
        e = ev(False); own(e)
        x_from = e.x
        e.play('sprint', fps=24, loop='loop')
        e.trail_n = 4; e.trail_sil = (255, 150, 40); e.trail_alpha = 0.5; e.trail_step = 1
        x_to = K.x + 40
        D.fx('streak', 5, 'under', x=x_from, y=16, x2=x_to, y2=16, w=10, scheme='blue', alpha=0.85)
        sfx('combat/whoosh/dash_ultra_rapide_04', 0.7, at=e)
        tmove('evan', x_to, 4, 'out')
        yield 4
        e.trail_n = 0
        K.face = -1                                        # il regarde encore là où était Evan
        yield from blow('e_lat', 'hit', 3, back=True, camcut='pr', wh=1, push=18, label='pied latéral dans le dos')
        pm('PM')
        K.face = 1
        yield from blow('k_jab', 'hit', 2, post=1, label='Erzo se retourne : jab')
        yield from blow('e_direct', 'block', 2, post=1, label='direct d\'Evan bloqué')
        yield from blow('e_kick', 'hit', 2, camcut='gp', label='pied au visage')
        pm('PM')
        yield from blow('k_pied', 'hit', 3, camcut='low', push=34, post=6, label='coup de pied avant : Evan repoussé')
        e = ev(False); e.pose('accroupi'); dust(e.x, 0, 'dust_m', layer='under', dur=16)
        sfx('combat/chutes/glissade_terre_', 0.5, at=e)
        yield 4
        # respiration : Darky hurle (il a parié sur Erzo)
        DK.face = 1
        gp(DK, 'GP Darky', duree=40)
        cam.shake(6, 8)
        yield kit.replique(D, 'darky', 'DÉFONCE-LE ERZO !!!', pos='cri', pose='poings_au_ciel_dents_serrees', dur=38)

        # ============================================================ 3. PHRASE 3 : spin dash contre les poings
        phrase('3 spin dash contre les poings')
        untrick()
        e = ev(False); own(e); own(K)
        e.face = 1; K.face = -1
        e.x = K.x - 70
        e.play('boule_roule', fps=20, loop='loop', air=True); e.y = 0.0
        z = 9.0
        ccut('PM la charge', (e.x + K.x) / 2, cam.cyg(z) + 2, z, hc=26)
        cam.to(20, 'in', zmul=1.15)
        K.pose('garde_profil_b')
        for k_ in range(0, 18, 3):
            D.fx('puff', 12, 'under', delay=k_, x=e.x - 10, y=0, kind='dust_s', vx=-1.0, flip=True, scale=0.6)
        sfx('puissance/charge/montee_puissance_03', 0.55, dur=0.8, fo=0.2, align=False)
        sfx('combat/chutes/glissade_terre_', 0.5, at=e)
        yield 18
        # départ : la boule étirée file sur Erzo
        e.play('spin_dash_boule_etiree', fps=20, loop='loop', air=True)
        xs = place_contact(e, K, 'spin_dash_boule_etiree', 0, lo=4, side=-1)
        e.trail_n = 4; e.trail_sil = (255, 150, 40); e.trail_alpha = 0.5
        sfx('combat/whoosh/dash_ultra_rapide_06', 0.75, at=e)
        tmove('evan', xs, 5, 'in')
        keep_clear('evan', K, 4)
        yield 5
        e.trail_n = 0
        e.x = xs
        n = S.contact_px(e, e.gk, e.faces, e.air, K)
        hx = e.x + 6; hy = e.y + 14
        ccut('GP frottement (x2)', hx, hy + 0.05 * H / 20.0, 20.0, hc=12)
        white(1, delay=1)
        log_impact(e, K, 'spin_dash_boule_etiree', 3, 'bloque', 'spin dash contre les poings : frottement, étincelles', n, 0)
        blockfx(hx, hy, 3, 0)
        sfx('combat/parades/parade_lourde_', 1.0, coup=3)
        sfx('puissance/metal/metal_crissement_0', 0.6, dur=0.7, fo=0.2, align=False)
        # frottement : 16 images, étincelles à chaque image, Erzo glisse en arrière en tenant sa garde
        def friction():
            for i in range(16):
                D.fx('sparks', 7, 'over', x=hx + 1, y=hy + (i % 3) - 1, n=7, speed=0.02 * U(), scheme='fire', ang=110, spread=40,
                     g=0.002 * U())
                K.x += 0.9; e.x += 0.9
                if i % 3 == 0: dust(K.x + 4, 0, 'dust_s', vx=0.6, layer='under', dur=10)
                yield 1
        now(friction())
        cam.shake(30, 16)
        yield 16
        # Erzo dégage la boule d'un grand direct : elle rebondit en arrière
        yield from blow('k_grand', 'hit', 3, push=0, react=False, post=0, label='grand direct dans la boule : elle rebondit', camcut='pm')
        e = ev(False); own(e)
        e.play('boule_saut', fps=20, loop='loop', air=True)
        x0 = e.x

        def rebound():
            for i in range(1, 15):
                u_ = i / 14
                e.x = x0 - 46 * u_; e.y = 30 * 4 * u_ * (1 - u_)
                yield 1
            e.y = 0; e.air = False
        now(rebound())
        sfx('combat/whoosh/whoosh_moyen_', 0.6, at=e)
        yield 14
        e.pose('accroupi_atterrissage_de_face'); e.face = 1
        dust(e.x, 0, 'dust_s', layer='under', dur=12); sfx('combat/pas/atterrissage_terre_0', 0.5, at=e)
        yield 3
        # il revient aussitôt : 3 coups
        yield from blow('e_jab', 'hit', 1, post=1, label='jab')
        yield from blow('e_kick', 'hit', 2, camcut='pr', label='pied')
        pm('PM')
        yield from blow('e_direct', 'hit', 3, post=4, push=20, label='direct appuyé : Erzo recule')
        # respiration muette : Ashura apparaît dans les gradins (chaos control), bras croisés
        AS.visible = True; AS.x, AS.d = HOME[AS][0], HOME[AS][1]
        AS.play('chaos_control_reapparition_sol', fps=14, loop='once')
        plan_bande = (HN.x + SK.x) / 2
        kit.plan_large(D, -300, z=6.0, pieds=0.84, hc=34, duree=30, label='PL la bande : Ashura apparaît')
        sfx('puissance/teleportation/apparition_claque_0', 0.6, at=AS)
        yield 18
        AS.pose('bras_croises')
        yield 8

        # ============================================================ 4. PHRASE 4 : « Quand j'étais staff… », le sol se fend
        phrase('4 le sol se fend, il tourne autour')
        e = ev(False); e.face = 1; stance(E); stance(K); K.face = -1
        kit.gros_plan(D, K, duree=58, label='GP Erzo')
        K.pose('menace_poing_camera')
        yield kit.replique(D, 'erzo', "Quand j'étais staff, je te mettais minable !", dur=56)
        stance(K)
        ev(False).pose('agace'); EV[0].face = 1
        kit.gros_plan(D, EV[0], duree=36, label='GP Evan')
        yield kit.replique(D, 'evan', 'Dans tes rêves, gros.', dur=34)
        # Erzo bondit et frappe le sol des deux poings : le terrain se fend, Evan saute par-dessus l'onde
        stance(E); e = EV[0]
        z = 7.0
        ccut('PM (plus large) : le bond', (e.x + K.x) / 2, cam.cyg(z) + 10, z, hc=34)
        K.play('bond_poing_leve', fps=12, loop='once', air=True); own(K)
        y0k = K.y

        def bond():
            for i in range(1, 13):
                u_ = i / 12
                K.y = 34 * 4 * u_ * (1 - u_)
                K.x -= 1.2
                yield 1
            K.y = 0; K.air = False
        now(bond())
        sfx('combat/pas/saut_complet_terre_01', 0.6, at=K)
        yield 12
        K.play('reception_lourde_poings_au_sol', fps=0, loop='once', air=False); K.t = 0; K._set()
        F = D.f
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), attaquant='erzo', cible='sol', entree_catalogue='erzo.reception_lourde_poings_au_sol',
                                  image_planche=K.gk, contact_px=None, puissance=3, resultat='sol', note='les poings frappent le sol : le terrain se fend', phrase=PH[0]))
        u = U()
        for k_, dx_ in enumerate((-10, -28, -48, -70, 16, 34)):
            D.decal('crack', K.x + dx_ * K.face, 4 + (k_ % 3) * 5, 16 + 4 * (k_ % 2))
        D.fx('ring', 14, 'under', x=K.x - 8, y=0.5, r0=0.03 * u, r1=0.9 * u, flat=0.22, width=3.5, alpha=0.9)
        D.fx('debris', 26, 'over', x=K.x - 8, y=2, n=18, speed=0.04 * u, ang=90, spread=120, pal='rock', size=0.8, g=0.004 * u)
        dust(K.x - 10, 0, 'dust_xl', layer='under', dur=24)
        cam.shake(50, 14); cam.punch(0.12)
        sfx('combat/sol/impact_pierre_', 1.0, at=K, coup=3); sfx('combat/sol/debris_pierres_', 0.7, at=K); sfx('combat/chutes/impact_sol_lourd_0', 1.0, at=K, coup=3)
        sfx('puissance/grondements/grondement_sol_0', 0.6, dur=1.2, fo=0.5, align=False)
        # Evan saute au-dessus de l'onde (esquive)
        e = ev(False); own(e)
        e.play('saute_monte', fps=12, loop='once', air=True)
        ex0 = e.x

        def hop():
            for i in range(1, 15):
                u_ = i / 14
                e.y = 40 * 4 * u_ * (1 - u_); e.x = ex0 - 6 * u_
                if i == 8: e.play('tombe', fps=10, loop='once', air=True)
                yield 1
            e.y = 0; e.air = False
        now(hop())
        freeze(3)
        yield 3
        K.t = 1; K._set()
        yield 11
        e.pose('accroupi_atterrissage_de_face'); dust(e.x, 0, 'dust_s', layer='under'); sfx('combat/pas/atterrissage_terre_0', 0.5, at=e)
        K.play('reception_lourde_poings_au_sol', fps=0, loop='once'); K.t = 4; K._set()
        yield 3
        # il TOURNE AUTOUR de lui (traînée, devant puis derrière : profondeur), Erzo tourne la tête
        e = ev(False); e.play('sprint', fps=26, loop='loop'); own(e)
        e.trail_n = 5; e.trail_sil = (255, 150, 40); e.trail_alpha = 0.5; e.trail_step = 1
        z = 8.0
        ccut('PM il tourne autour', K.x, cam.cyg(z) + 6, z, hc=34)
        cam.to(20, 'lin', zmul=1.06)
        cx_, R_ = K.x, 46.0

        def orbit():
            for i in range(1, 19):
                a_ = math.pi + i / 18 * 2 * math.pi
                e.x = cx_ + R_ * math.cos(a_); e.d = -40 * math.sin(a_)
                e.face = 1 if math.sin(a_) < 0 else -1
                if i % 6 == 0: K.face = -K.face
                yield 1
            e.d = 0.0
        now(orbit())
        sfx('combat/whoosh/dash_ultra_rapide_01', 0.7, at=e); sfx('combat/whoosh/dash_ultra_rapide_03', 0.6, f=D.f + 9, at=e)
        D.fx('motes', 20, 'over', kind='dust', n=12, wind=(1.4, -0.3), alpha=0.6)
        yield 18
        e.trail_n = 0; e.d = 0.0
        K.face = 1 if e.x > K.x else -1
        yield from blow('e_kick', 'hit', 2, back=True, label='pied dans le dos (il est passé derrière)')
        pm('PM')
        yield from blow('e_jab', 'hit', 1, post=0, label='jab')
        yield from blow('k_jab', 'whiff', 2, post=0, label="Erzo frappe à l'aveugle")
        yield from blow('e_lat', 'hit', 2, camcut='pr', label='pied latéral')
        pm('PM')
        yield from blow('e_jab', 'block', 1, post=0, label='Erzo pare')
        # Erzo l'attrape : uppercut tournoyant, Evan s'envole
        yield from blow('k_upper', 'hit', 3, camcut='low', wh=1, push=0, react=False, post=0, label='uppercut tournoyant : Evan décolle')
        e = ev(False); own(e)
        e.play('projete_culbute', fps=14, loop='once', air=True)
        x0, d_ = e.x, (1 if e.x > K.x else -1)

        def fly_up():
            for i in range(1, 19):
                u_ = i / 18
                e.x = x0 + d_ * 40 * u_; e.y = 46 * 4 * u_ * (1 - u_) * 1.0 + 6 * (1 - u_)
                yield 1
            e.y = 0; e.air = False
        now(fly_up())
        cam.follow(E, EA, K, zmin=6.0, zmax=9.0, padx=30, sp=0.4, sz=0.25)
        sfx('combat/whoosh/whoosh_lourd_0', 0.7, at=e)
        yield 18
        e.play('atterrit', fps=14, loop='once'); dust(e.x, 0, 'dust_m', layer='under'); sfx('combat/pas/reception_lourde_01', 0.6, at=e)
        tmove('evan', e.x + d_ * 10, 8, 'out')
        yield 8

        # ============================================================ 5. PHRASE 5 : « papy », la grande rafale
        phrase('5 la grande rafale')
        e = ev(False); e.face = -d_ if False else (1 if K.x > e.x else -1)
        e.pose('pointe_du_doigt_dynamique')
        kit.gros_plan(D, e, duree=36, label='GP Evan')
        yield kit.replique(D, 'evan', 'Pas mal, papy !', dur=34)
        K.face = 1 if e.x > K.x else -1
        K.pose('colere_garde_face')
        kit.gros_plan(D, K, duree=40, label='GP Erzo')
        cam.shake(10, 10)
        yield kit.replique(D, 'erzo', "ARRÊTE AVEC PAPY !!!", pos='cri', dur=38)
        stance(E); stance(K)
        pm('PM la rafale', z=9.0)
        K.play('court_vite', fps=18, loop='loop'); own(K)
        tmove('erzo', EV[0].x + (34 if K.x > EV[0].x else -34), 6, 'in')
        yield 4
        yield from blow('k_jab', 'hit', 2, post=0, label='jab')
        yield from blow('e_jab', 'hit', 1, post=0, label='contre au visage')
        yield from blow('k_jab2', 'block', 2, camcut='pr', post=0, label='bloqué')
        pm('PM')
        yield from blow('e_kick', 'block', 2, post=0, label='Erzo pare le pied')
        yield from blow('k_grand', 'whiff', 2, post=0, label='Evan esquive (salto arrière)')
        # salto arrière d'Evan pour reprendre de la distance
        e = ev(False); own(e)
        e.play('salto_arriere', fps=18, loop='once', air=True)
        x0, dd = e.x, (-1 if K.x > e.x else 1)

        def salto():
            for i in range(1, 15):
                u_ = i / 14
                e.x = x0 + dd * 30 * u_; e.y = 22 * 4 * u_ * (1 - u_)
                yield 1
            e.y = 0; e.air = False
        now(salto())
        sfx('combat/whoosh/whoosh_vetement_0', 0.6, at=e)
        yield 14
        stance(E)
        yield 1
        yield from blow('e_direct', 'hit', 2, post=0, label='il revient : direct')
        yield from blow('k_jab2', 'hit', 2, camcut='gp', post=0, label='Erzo répond')
        pm('PM')
        yield from blow('e_tacle', 'hit', 3, camcut='pr', wh=1, push=26, post=4, label='tacle : Erzo tombe assis', hurt=('tombe_assis_sonne', 4))
        K.pose('tombe_assis_sonne', k=4)
        sfx('combat/chutes/chute_corps_sol_0', 0.7, at=K)
        dust(K.x, 0, 'dust_m', layer='under', dur=18)
        crowd(vol=0.45, dur=1.8)
        yield 10

        # ============================================================ 6. LE COUP TROP FORT
        phrase('6 le direct trop fort')
        # Erzo se relève, furieux ; Evan fonce pour finir
        K.pose('colere_garde_face'); K.face = 1 if EV[0].x > K.x else -1
        e = ev(False); e.face = 1 if K.x > e.x else -1
        z = 8.5
        ccut('PM il se relève', (e.x + K.x) / 2, cam.cyg(z) + 3, z, hc=30)
        cam.to(18, 'in', zmul=1.08)
        yield 10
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
        # Evan arrive, croise les bras pour parer : la garde vole en éclats
        pm('PM')
        yield from blow('k_grand', 'block', 4, push=0, react=False, post=0, fz=10, label='LE DIRECT TROP FORT : la garde vole en éclats',
                        camcut='gp', wh=2)
        D.mark('punch')
        P = TL['impacts'][-1]['image']
        TL['impacts'][-1]['resultat'] = 'garde brisée'
        u = U()
        hx_, hy_ = TL['impacts'][-1].get('hx', K.x), 0
        D.fx('s02_force', 12, 'under', x=K.x + K.face * 10, y=K.y + 20, r=26, amt=1.0, rings=3)
        D.fx('ring', 16, 'under', x=K.x, y=0.5, r0=0.03 * u, r1=1.4 * u, flat=0.2, width=4.0, alpha=0.9)
        D.fx('debris', 30, 'over', x=K.x, y=1, n=22, speed=0.006 * u, ang=90, spread=60, pal='rock', size=1.0, g=-0.0010 * u)
        D.fx('lines_r', 10, 'screen', delay=2, sx=W / 2, sy=H / 2, n=70, inner=0.3, alpha=0.7, fadeout=6)
        for k_, dx_ in enumerate((-14, -32, 10, 28, -52)):
            D.decal('crack', K.x + dx_, 3 + (k_ % 3) * 4, 20)
        cam.shake(120, 18)
        sfx('combat/coups/coup_poing_tres_lourd_02', 1.0, coup=4); sfx('combat/sol/impact_pierre_', 0.9, coup=4); sfx('combat/sol/craquement_sec_', 0.8)
        sfx('puissance/grondements/tremblement_01', 0.7, start=2.0, dur=2.5, fi=0.02, fo=1.2, align=False)
        yield 10
        # Evan TRAVERSE LA COUR : projeté vers la gauche, suivi par la caméra, il laboure le gravier jusqu'aux pieds de Luna
        e = ev(False); own(e)
        d_ = -1 if K.x > e.x else 1
        e.face = -d_
        e.play('projete_culbute', fps=12, loop='once', air=True)
        x0 = e.x; x_land = -60.0; x_end = -128.0
        f_fly = 22; f_slide = 14
        cam.free()
        ccut('PL suivi : il traverse la cour', x0 + d_ * 40, cam.cyg(5.2) + 8, 5.2, hc=36)

        def flight():
            for i in range(1, f_fly + 1):
                u_ = i / f_fly
                e.x = x0 + (x_land - x0) * (1 - (1 - u_) ** 1.4)
                e.y = 18 * 4 * u_ * (1 - u_) + 8 * (1 - u_)
                cam.cx += (e.x - 30 * d_ - cam.cx) * 0.45
                yield 1
            e.play('touche_tombe_assis_sonne', fps=0, loop='once', air=False); e.t = 3; e._set(); e.y = 0; e.air = False
            last = e.x
            for i in range(1, f_slide + 1):
                u_ = i / f_slide
                e.x = x_land + (x_end - x_land) * ease(u_, 'out')
                if i % 2 == 0:
                    D.decal('sillon', last, 0, e.x - last); last = e.x
                    dust(e.x + 4, 0, 'skid', vx=0.6, layer='under', dur=12)
                cam.cx += (e.x - 20 * d_ - cam.cx) * 0.3
                yield 1
            e.play('assis_etourdi', fps=0, loop='once'); e.t = 0; e._set()
        now(flight())
        e.trail_n = 3; e.trail_sil = (255, 150, 40); e.trail_alpha = 0.45
        sfx('combat/whoosh/whoosh_lourd_0', 0.9, at=e)
        D.fx('lines_d', f_fly, 'screen', ang=0, n=30, speed=400, len=700, alpha=0.35, fadein=1, fadeout=4)
        yield f_fly
        e.trail_n = 0
        sfx('combat/chutes/chute_corps_sol_0', 1.0, at=e, coup=3); sfx('combat/chutes/glissade_pierre_', 0.8, at=e)
        cam.shake(30, 10)
        LN.pose('sursaut') if 'sursaut' in [p['nom'] for p in LN.sh.cat.raw.get('poses_fixes', [])] else None
        yield f_slide + 4

        # ============================================================ 7. APRÈS LE COUP (silence, puis le creux du morceau)
        phrase('7 après le coup')
        e = ev(False)
        e.pose('sonne_assis'); e.face = 1
        kit.gros_plan(D, e, duree=62, label='GP Evan sonné', taille=0.95)
        D.fx('motes', 62, 'over', kind='dust', n=16, wind=(0.3, -0.4), alpha=0.6)
        yield 4
        e.pose('choque')
        yield kit.replique(D, 'evan', '…Depuis quand tu tapes comme ça, toi ?', dur=58)
        # Erzo regarde son poing
        K.pose('arme_le_poing'); K.face = -1
        kit.gros_plan(D, K, duree=50, label='GP Erzo regarde son poing')
        lr, lh = K.sh.lead_point(K.gk, K.faces, K.air)
        D.fx('s02_force', 20, 'under', x=K.x + K.face * (lr - 6), y=K.y + lh, r=10, amt=0.45, rings=1)
        yield 6
        yield kit.replique(D, 'erzo', "…J'sais pas.", dur=42)
        # gros plan muet : Hanane a vu
        HN.face = 1; HN.pose('regard_en_coin')
        gp(HN, 'TGP Hanane (muet) : elle a vu', duree=52, pousse=1.08, taille=1.5)
        sfx('ambiance/coeur/battement_coeur_unique_01', 0.8, align=False)
        yield 52
        # le téléphone de Sasaki a tout filmé
        z = 9.0
        ccut('insert REC : Erzo et son poing', K.x - 10, cam.cyg(z) + 4, z, hc=30, val='insert')
        D.fx('s02_rec', 30, 'top', t0=41.0)
        cam.to(30, 'lin', zmul=1.1)
        yield 30
        # Darky : son pari revit
        gp(DK, 'GP Darky', duree=40)
        cam.shake(6, 8)
        yield kit.replique(D, 'darky', 'VAS-Y ERZO, FINIS-LE !!!', pos='cri', pose='poings_au_ciel_dents_serrees', dur=38)
        # Evan se relève : la fin de la récréation
        e = ev(True); e.face = 1
        e.play('se_releve', fps=8, loop='once')
        kit.gros_plan(D, e, duree=48, label='GP Evan se relève')
        yield 10
        yield kit.replique(D, 'evan', 'Ok. Fini de jouer.', dur=36)
        # ============================================================ 8. LA FIN DU MATCH : rafale d'Evan + homing attack
        phrase('8 rafale finale + homing attack')
        F_H = PASSE.get('homing_cible')
        e = ev(False); own(e); own(K)
        stance(K); K.face = -1
        e.face = 1
        e.play('sprint', fps=26, loop='loop')
        e.trail_n = 5; e.trail_sil = (255, 150, 40); e.trail_alpha = 0.5; e.trail_step = 1
        z = 6.0
        ccut('PL il fonce', (e.x + K.x) / 2, cam.cyg(z) + 4, z, hc=30)
        cam.follow(E, EA, K, zmin=6.0, zmax=10.0, padx=26, sp=0.35, sz=0.2)
        D.fx('lines_d', 14, 'screen', ang=180, n=34, speed=380, len=700, alpha=0.4, fadein=2, fadeout=4)
        sfx('combat/whoosh/dash_ultra_rapide_05', 0.8, at=e)
        xg = K.x - 40
        dist = xg - e.x
        tmove('evan', xg, 12, 'in')
        yield 12
        e.trail_n = 0
        stance(E)
        yield from blow('e_jab', 'hit', 1, post=0, label='jab')
        yield from blow('k_jab', 'whiff', 2, post=0, label='Erzo rate')
        yield from blow('e_kick', 'hit', 2, camcut='pr', post=0, label='pied')
        pm('PM')
        yield from blow('e_lat', 'hit', 2, post=0, label='pied latéral')
        yield from blow('e_direct', 'hit', 3, camcut='low', push=22, post=2, label='direct : Erzo vacille')
        # homing attack : il bondit, son viseur bleu claque sur Erzo, la boule le traverse sur la relance du morceau
        e = ev(False); own(e)
        K.pose('touche', k=0, air=False)
        e.play('saute_monte', fps=10, loop='once', air=True)
        ex0 = e.x
        apex = (ex0 - 6, 44.0)
        z = 7.5
        ccut('PM le saut + viseur', (e.x + K.x) / 2, cam.cyg(z) + 14, z, hc=34)
        lead_h = 22
        f_imp = (F_H if F_H else D.f + lead_h)
        f_imp = max(f_imp, D.f + 16)
        n_up = f_imp - D.f - 8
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
        e.play('homing_attack', fps=0, loop='once', air=True); e.t = 0; e._set()
        xh = place_contact(e, K, 'homing_attack', 3, lo=4, side=-1 if K.x > e.x else 1, far=120)
        x1_, y1_ = e.x, e.y

        def dive():
            for i, kk in enumerate((0, 1, 1, 2, 2, 2, 2)):
                u_ = (i + 1) / 8
                e.t = float(kk); e._set()
                e.x = x1_ + (xh - x1_) * ease(u_, 'in'); e.y = y1_ + (2.0 - y1_) * ease(u_, 'in')
                yield 1
        now(dive())
        keep_clear('evan', K, 7)
        e.trail_n = 3; e.trail_sil = (255, 170, 60); e.trail_alpha = 0.5
        sfx('combat/whoosh/dash_ultra_rapide_06', 0.8, f=f_imp - 2, at=e)
        yield from D.until(frame=f_imp)
        D.mark('homing')
        e.trail_n = 0
        e.x = xh; e.y = 2.0
        e.t = 3.0; e._set()
        n = S.contact_px(e, e.gk, e.faces, e.air, K)
        hx, hy = K.x - 4 * K.face, K.y + 18
        ccut('GP homing (x2)', (e.x + K.x) / 2, hy + 0.04 * H / 16.0, 16.0, hc=14)
        white(2)
        log_impact(e, K, 'homing_attack', 4, 'hit', 'HOMING ATTACK : la fin du match', n, 0)
        hitfx(K, hx, hy, 4, 'blue', 0)
        tint(K, 'qWWrS')
        sfx('combat/coups/coup_poing_tres_lourd_04', 1.0, coup=4); sfx('combat/coups/coup_tres_lourd_kungfu_', 0.9, coup=4)
        freeze(9)
        yield 9
        # Erzo projeté (culbute), retombe assis sonné
        e.play('homing_attack', fps=0, loop='once', air=True)
        own(K)
        K.play('projete_roule_sonne', fps=0, loop='once', air=True)
        kx0 = K.x; kd = 1 if K.x > e.x else -1
        kx_end = kx0 + kd * 120

        def kfly():
            for i, kk in enumerate((0, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6, 7, 7, 7)):
                u_ = (i + 1) / 16
                K.t = float(kk); K._set()
                K.x = kx0 + (kx_end - kx0) * (1 - (1 - u_) ** 1.6)
                K.y = 0 if kk >= 6 else 22 * 4 * u_ * (1 - u_)
                if kk >= 6: K.air = False
                yield 1
            K.t = 7; K._set(); K.y = 0; K.air = False

        def eroll():
            for i, kk in enumerate((4, 4, 5, 5, 6, 6, 7, 7)):
                e.t = float(kk); e._set()
                e.x += kd * 3; e.y = max(0.0, e.y - 1)
                yield 1
            e.y = 0; e.air = False; e.pose('accroupi_atterrissage_de_face')
        now(kfly()); now(eroll())
        z = 5.6
        ccut('PL Erzo éjecté', (kx0 + kx_end) / 2, cam.cyg(z) + 6, z, hc=34)
        cam.to(16, 'out', cx=kx_end - kd * 40)
        sfx('combat/whoosh/whoosh_lourd_0', 0.8, at=K)
        yield 16
        sfx('combat/chutes/chute_corps_sol_0', 0.9, at=K); dust(K.x, 0, 'dust_l', layer='under', dur=22)
        cam.shake(20, 8)
        crowd(vol=0.6, dur=2.5)
        yield 10

        # ============================================================ 9. FIN : « pas assez dans le combat » / « demain »
        phrase('9 fin')
        K.pose('sonne_etoiles'); K.face = -kd
        kit.gros_plan(D, K, duree=66, label='GP Erzo sonné', taille=0.95)
        yield 4
        yield kit.replique(D, 'erzo', "J'suis même pas assez dans le combat.", dur=60)
        e = ev(False); e.x = K.x - kd * 30; e.face = kd; e.pose('tend_la_main')
        kit.champ(D, e, K, duree=52, label='champ Evan (Erzo en amorce)')
        yield 3
        yield kit.replique(D, 'evan', 'Demain, peut-être.', dur=46)
        # plan d'ensemble : Erzo attrape la main ; la bande applaudit, Darky a perdu son pari
        untrick()
        K.pose('neutre_3_4_calme'); K.face = -kd
        e.pose('pouce_leve_profil'); e.face = kd
        DK.pose('bras_ouverts_exaspere'); HN.pose('regard_en_coin'); LN.pose('main_levee')
        ccut('PL fin', (e.x + K.x) / 2 - 150, cam.cyg(4.2) + 10, 4.2, hc=38, val='large')
        cam.to(70, 'lin', zmul=1.05)
        crowd(vol=0.5, dur=2.4)
        D.fx('motes', 70, 'over', kind='dust', n=12, wind=(0.4, -0.2), alpha=0.5)
        yield 64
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
    if 'homing' in D.marks:
        D.marks.setdefault('homing_cible', None)
    return D


def _homing_target():
    """image cible de la homing attack : relance du morceau (T_HOMING) une fois le grand direct calé sur T_PUNCH"""
    return int(round(PASSE['punch'] + (T_HOMING - T_PUNCH) * FPS))


def build_final():
    if not PASSE:
        D0 = _build(3600, 0.0)
        PASSE.update(D0.marks)
        PASSE['homing_cible'] = _homing_target()
        D1 = _build(3600, 0.0)                        # 2e passe : homing calée, la fin bouge
        PASSE.update({k: v for k, v in D1.marks.items() if k != 'homing_cible'})
        print(f"  (passes : grand direct {PASSE['punch']}, homing {PASSE['homing']} (cible {PASSE['homing_cible']}), fin {PASSE['fin']})")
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
        if imp.get('cible') == 'sol': continue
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
    # rythme
    imps = [i for i in TL['impacts'] if i.get('resultat') != 'sol']
    ph = TL['phrases']
    combat = [(p['image'], q['image']) for p, q in zip(ph, ph[1:] + [dict(image=D.N)]) if p['nom'][0] in '123456' or p['nom'].startswith('8')]
    tc = sum(b - a for a, b in combat) / FPS
    nc = sum(1 for i in imps if any(a <= i['image'] < b for a, b in combat))
    cuts = sorted({c['image'] for c in TL['coupes'] if c['image'] > 0})
    cuts_combat = [c for c in cuts if any(a <= c < b for a, b in combat)]
    dial = [(p['image'], q['image']) for p, q in zip(ph, ph[1:] + [dict(image=D.N)]) if not (p['nom'][0] in '123456' or p['nom'].startswith('8'))]
    td = sum(b - a for a, b in dial) / FPS
    cuts_dial = [c for c in cuts if any(a <= c < b for a, b in dial)]
    gaps = []
    rep = sorted(TL['repliques'], key=lambda r: r['image'])
    for r1, r2 in zip(rep, rep[1:]):
        gaps.append(round((r2['image'] - (r1['image'] + r1['duree_images'])) / FPS, 2))
    TL['rythme'] = dict(
        duree_s=round(D.N / FPS, 2), contacts=len(imps), temps_de_combat_s=round(tc, 2), contacts_en_combat=nc,
        contacts_par_s_combat=round(nc / max(tc, 1e-6), 2), contacts_par_s_scene=round(len(imps) / (D.N / FPS), 2),
        coupes=len(cuts), coupes_par_min=round(len(cuts) / (D.N / FPS / 60), 1),
        coupes_par_min_combat=round(len(cuts_combat) / max(tc / 60, 1e-6), 1),
        plan_moyen_combat_s=round(tc / max(1, len(cuts_combat)), 2),
        plan_moyen_hors_combat_s=round(td / max(1, len(cuts_dial)), 2),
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
    for k in range(0, len(idx), 60):
        rtool.sheet(D.frames, idx[k:k + 60], f'{base}_planche_2ips_{k // 60:02d}.jpg', cols=8, tw=320, th=180)
    imps = [i['image'] for i in D.kit['tl']['impacts']]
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
