"""SCÈNE 8 « #bienvenue » (10:15 -> 11:15 dans la structure ; fiche story/structure.md §4 sc. 8 ; cible 60 s ; dialogues posés : TEMPO 1,3 + respiration, sauf l engueulade)
Le tout premier salon, archivé : une classe poussiéreuse, une lampe chaude, la poussière dans le rayon. Drame entre potes.

  python3 -I scenes/s08_salon_bienvenue.py            construit, mixe, rend out/film/s08.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s08_salon_bienvenue.py build      construction + timeline + crédits + mesures de rythme
  python3 -I scenes/s08_salon_bienvenue.py png [f …]  images de contrôle (out/film/s08_controle/) + planche
  python3 -I scenes/s08_salon_bienvenue.py planches   planche-contact 2 images/s + rafales ±4 images autour des contacts

Déroulé (fiche, répliques mot pour mot + quelques répliques qui se coupent pour l'engueulade) :
  1. La porte claque hors champ ; la bande déboule en courant dans la salle archivée (Ashura apparaît : il ne marche jamais),
     Hanane traîne Evan par la main (suite de la sc. 7).
  2. Hanane : « Il lit pas les salons archivés. Pas tout de suite. » — Evan serre le poing.
  3. Evan fonce au mur du fond et le FRAPPE (coup « lourd », ref_combat §2.3 : anticipation + la caméra pousse, coupe x2 avec
     une image blanche, arrêt sur image vivant, secousse ±60 px x0,7/image, halo orange, traits et éclats dans le sens du coup,
     cratère et fissures qui s'étendent, plâtre qui tombe, la lampe qui vacille) : « PUTAIN ! »
  4. Il revient sur Sasaki en un éclair : « T'as cliqué. » / « Ink est banni à cause de ton lien de merde ! » ; Sasaki se
     recroqueville ; Evan avance, Sasaki recule ; « J'voulais juste offrir le ni— » / « J'EN AI RIEN À FOUTRE DE TON NITRO ! »
  5. Darky déboule entre eux, le repousse d'une main (coup léger) : nez à nez, très gros plans alternés : « Ho. » / « Bouge. » /
     « MOI j'ai le droit de lui crier dessus. » / « Toi non. » / « Il a fait bannir Ink, Darky ! » / « Et tu crois que ça me
     fait rien ?! » ; un silence (cœur).
  6. Luna : « Il voulait nous offrir un cadeau, Evan. » ; Ashura : « On se bouffe entre nous. C'est exactement ce qu'il veut. »
  7. Evan desserre le poing, regarde Sasaki, s'éloigne vers les fenêtres (le piano entre). Hanane le rejoint, passe la main sur
     un pupitre (poussière) : « Les bannis attendent dans la corbeille. » / « Tant qu'il reste un serveur. » ; un temps ;
     « C'est ici que tout a commencé. » -> le vieux « bienvenue » effacé du tableau (la sc. 9 part de ce tableau).

Musique : presque rien (vent, bourdonnement, grondement sourd sous l'engueulade, cœur), puis « A Sad Goodbye » (Eric Matyas,
Soundimage, crédit obligatoire dans la vidéo) qui entre quand Evan s'éloigne (fichier retardé par du silence, rien de synthétisé).
"""
import os, sys, math, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import backdrop  # noqa: F401  (en premier : les décors intérieurs s'enregistrent après celui de la cour)
from engine import kit, decor_interieurs as di
# consigne de l'utilisateur : « rapide pour les combats, PAS rapide pour les dialogues » (l'engueulade garde ses répliques
# qui se coupent : rv() ci-dessous retire la respiration ; la suite — Luna, Ashura, Hanane — respire)
kit.TEMPO_DIALOGUE = 1.3 ; kit.PAUSE_DIALOGUE = 15
from engine import s08_bienvenue  # noqa: F401  (fx 's08_halo', 's08_platre')
from engine.director import FPS
from engine.camera import Cam
from engine.render import depth_cam
from engine.gfx import W, H

NOM = 's08'
WORK = os.path.join(ROOT, 'work', 's08')
MUSIC_SRC = 'assets/music/libres/06_tristesse_perte/a_sad_goodbye.mp3'
MUSIC_T0 = 0.45                      # le piano attaque à 0,6 s du fichier
HC = 33.0                            # hauteur debout d'Evan (monde) : les effets se mesurent en H (ref_combat §2.3)
WALL_D = 160.0                       # mur du fond de #bienvenue
EV_WALL = (-36.0, 142.0)             # Evan contre le mur du fond (x, d), dans l'allée centrale (pas de pupitre devant)
# où chacun s'arrête en entrant (x, d, regard) ; la porte est hors champ à gauche
POS = {'evan': (-172.0, 0.0, 1), 'hanane': (-126.0, 0.0, -1), 'erzo': (-64.0, 16.0, -1), 'luna': (-14.0, 6.0, -1),
       'ashura': (36.0, 20.0, -1), 'sasaki': (92.0, 0.0, -1), 'darky': (140.0, 0.0, -1)}
# étalonnage : lampe chaude, riche, ombres un peu froides (jamais violet saturé)
GRADE_BG = dict(kit.GRADE_BG, mul=(0.80, 0.80, 0.84), sat=1.04, con=1.36, shadows=(14, 2, -2), highlights=(-10, 6, 12))
GRADE_POST = dict(kit.GRADE_POST, mul=(1.12, 1.14, 1.16))
# recettes par poids (1 léger, 2 moyen, 3 lourd) — analysis/ref_combat.md §2.3
FREEZE = {1: 3, 2: 5, 3: 8}
SHAKE = {1: (15, 4), 2: (30, 6), 3: (60, 9)}
STAR = {1: 0.55, 2: 0.9, 3: 1.15}
TINTS = {1: 'R', 2: 'RWRSS', 3: 'RRWRSSS'}


def musique_retardee(f_entree):
    """la musique doit entrer à l'image f_entree (et pas au début de la scène) : copie du vrai enregistrement précédée de
    silence (kit.musique lit un extrait continu depuis l'image 0). Nom = image d'entrée (le cache 48 kHz du kit est par nom)."""
    import librosa, soundfile as sf
    os.makedirs(WORK, exist_ok=True)
    rel = f'work/s08/a_sad_goodbye_s08_f{int(f_entree)}.wav'
    out = os.path.join(ROOT, rel)
    if not os.path.exists(out):
        y, sr = librosa.load(os.path.join(ROOT, MUSIC_SRC), sr=48000, mono=False, offset=MUSIC_T0)
        y = np.atleast_2d(y)
        if y.shape[0] == 1: y = np.vstack([y, y])
        pad = np.zeros((2, int(round(f_entree / FPS * sr))), np.float32)
        sf.write(out, np.hstack([pad, y]).T.astype(np.float32), sr, subtype='FLOAT')
    return rel


def _build(N, f_piano=None):
    D, S = kit.scene(images=N, vue=di.bg('bienvenue', 'lampe'), lumiere='crepuscule')
    D.bg['grade'] = dict(GRADE_BG); D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.55
    TL = D.kit['tl']
    TL.update(blancs=[], notes=[])
    cam = D.cam
    st = dict(fin=None, f_piano=None, murs=())
    if f_piano is not None:
        kit.musique(D, musique_retardee(f_piano), debut_s=0.0, db=-1.0, fondu_in=0.0, fondu_out=0.0,
                    credit='« A Sad Goodbye » by Eric Matyas www.soundimage.org (Soundimage, crédit obligatoire dans la vidéo)')

    def keep(e):
        if isinstance(e, list):
            for x in e: x['keep'] = True
        elif e is not None: e['keep'] = True
        return e

    # ------------------------------------------------------------------ acteurs
    def act(key, pose=None, visible=True, x=None, d=None, face=None):
        px, pd, pf = POS.get(key, (0.0, 0.0, 1))
        a = kit.acteur(D, key, px if x is None else x, face=pf if face is None else face, d=pd if d is None else d, pose=pose)
        a.visible = visible
        return a
    E = act('evan', 'neutre_profil', visible=False, x=-330.0)
    EA = act('evan_alt', 'colere_poing', visible=False, x=-330.0)
    HN = act('hanane', 'neutre_poings_sur_hanches', visible=False, x=-330.0)
    K = act('erzo', 'neutre_garde_profil', visible=False, x=-330.0)
    LU = act('luna', 'neutre_bras_croises', visible=False, x=-330.0)
    AS = act('ashura', 'neutre', visible=False)
    SK = act('sasaki', 'de_face_neutre', visible=False, x=-330.0)
    DK = act('darky', 'neutre', visible=False, x=-330.0)
    EV = [E]

    def ev(alt=False):
        """Evan visible = planche principale (E : marche, court, pointe…) ou complémentaire (EA : poings, colère, coups) ;
        même place, même sens, échange à une coupe ou à un changement de pose"""
        want = EA if alt else E
        cur = EV[0]
        if want is not cur:
            for at in ('x', 'y', 'face', 'd', 'rot'): setattr(want, at, getattr(cur, at))
            want.air = cur.air; want.sil = want.mul = want.add = None
            want.trail_n = 0; cur.trail_n = 0
            want.visible = cur.visible; cur.visible = False
            EV[0] = want
        return want

    def sync():
        while True:
            v = EV[0]; h_ = EA if v is E else E
            h_.x, h_.y, h_.face, h_.d = v.x, v.y, v.face, v.d
            yield 1
    D.go(sync(), 'fx')

    # ------------------------------------------------------------------ outils
    now = lambda gen, cat='act': kit.maintenant(D, gen, cat)

    def rv(*a, **k):
        """réplique de l'ENGUEULADE : lue au tempo posé, mais sans la respiration d'après (les répliques se coupent)"""
        return kit.replique(D, *a, **k) - int(kit.PAUSE_DIALOGUE)

    def sfx(name, vol=1.0, **kw):
        return kit.sfx(D, name, vol, **kw)

    def freeze(n):
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    def U():
        return H / (cam.z * cam.zmul)

    def reset_bg():
        b = dict(D.bg); b.pop('dof', None); b['dim'] = 0.0; D.bg = b

    def maj_murs():
        """les cratères / fissures du mur ne sont pas floutés par le moteur : on ne les montre que quand le mur est net
        (plans larges, inserts) ; dans les gros plans le mur flou du fond n'en porte pas (sinon : araignée noire nette)"""
        D.decals = st['murs'] if D.kit.get('plan') in ('large', 'insert') else ()

    def coupe(fn, *args, **kw):
        """cadrage du kit + décor remis à zéro (flou de profondeur normal, lampe allumée)"""
        reset_bg()
        r = fn(D, *args, **kw)
        maj_murs()
        return r

    def gp(a, **kw):
        """gros plan sur un perso posé en profondeur : triche de place (d = 0) le temps du plan, annulée au cadrage suivant"""
        kit._annule_triche(D)
        d0 = a.d
        a.d = 0.0
        r = coupe(kit.gros_plan, a, **kw)
        if d0: D.kit['triche'][a] = (a.x, d0)
        return r

    def tgp(a, **kw):
        """TRÈS gros plan (le face-à-face) : la tête et les épaules remplissent l'image"""
        kw.setdefault('taille', 1.38 if a.char == 'darky' else 1.6); kw.setdefault('tete', 0.05); kw.setdefault('duree', 60)
        kw.setdefault('pousse', 1.035)
        return gp(a, **kw)

    def ccut(label, cx, cy, z, hc=30.0, roll=0.0, val='action'):
        """COUPE franche (action) : fin des effets posés dans le monde au plan précédent, caméra, note dans la timeline"""
        kit._annule_triche(D)
        reset_bg()
        for e in D.fxs:
            if e.get('keep'): continue
            if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
        for a in D.actors: a.trail_n = 0
        cam.free(); cam.cut(cx=cx, cy=cy, z=z, roll=roll, hc=hc, auto_hc=False)
        D.kit['plan'] = val; D.kit['cadre'] = None
        TL['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=val, label=label, z=round(z, 2)))

    def cadre_prof(label, x, yc, d, z2, sx=0.5, duree=60, dof=0.25, pousse=1.03, hc=34.0):
        """plan sur un perso posé LOIN dans la salle (profondeur d) : caméra principale calculée pour que la caméra de cette
        profondeur le cadre (zoom z2 à sa profondeur, x au point sx de l'écran, yc au centre)"""
        kit._annule_triche(D)
        reset_bg()
        z = z2 * 1.6
        cy = yc
        for _ in range(10):
            c2, _s = depth_cam(Cam(x, cy, z, 0.0, hc), d, dict(D.bg))
            z *= z2 / c2.z
            cy = hc + (yc - hc) * c2.z / z
        kit._coupe(D, 'insert', label, x - (sx - 0.5) * W / z2, cy, z, hc, duree, True, pousse)
        maj_murs()
        if dof is not None:
            b = dict(D.bg); b['dof'] = dof; D.bg = b

    def cam_now():
        return Cam(cam.cx, cam.cy, cam.z * cam.zmul, 0.0, cam.hc_base)

    def mur_xy(xf, yf, d_obj):
        """point du mur du fond (d = WALL_D) qui tombe à l'écran pile derrière le point (xf, yf) posé à la profondeur d_obj"""
        c = cam_now()
        ca, _ = depth_cam(c, d_obj, dict(D.bg))
        cw, _ = depth_cam(c, WALL_D, dict(D.bg))
        X, Y = ca.w2s(xf, yf)
        return cw.cx + (X - W / 2) / cw.z, cw.cy - (Y - H / 2) / cw.z

    def poing(a):
        """(x, y) monde du bout du poing (pixel opaque le plus en avant de l'image affichée, moyenne des lignes de ce bord)"""
        fr = a.sh.frame(a.gk, a.faces, a.air)
        m = fr.rgba[..., 3] > 0
        cols = np.where(m.any(0))[0]
        k = a.sh.scale
        cands = []
        for c in (cols.min(), cols.max()):
            xw = a.x + a.face * (c + 0.5 - fr.ax) * k * a.sx
            rows = np.where(m[:, c])[0]
            cands.append((a.face * xw, xw, a.y + (fr.ay - rows.mean()) * k * a.sy))
        _, xw, yw = max(cands)
        return xw, yw

    def white(n=1, delay=0):
        """image blanche plein écran : au plus une toutes les 3 s, 1-2 images"""
        f0 = D.f + delay
        if TL['blancs'] and f0 - TL['blancs'][-1]['image'] < 90:
            TL['notes'].append(f'blanc refusé à {f0}'); return None
        TL['blancs'].append(dict(image=f0, images=n))
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    TINT = {'W': dict(sil=(247, 253, 253)), 'R': dict(sil=(34, 14, 212)), 'S': dict(mul=(0.62, 0.55, 0.66), add=(10, 0, 10))}

    def tint(acts, seq='R'):
        def g():
            for c in seq:
                t_ = TINT[c]
                for v in acts: v.sil = t_.get('sil'); v.mul = t_.get('mul'); v.add = t_.get('add')
                yield 1
            for v in acts: v.sil = None; v.mul = None; v.add = None
        now(g(), 'fx')

    def lampe_vacille(seq=(0.42, 0.0, 0.3, 0.06, 0.22, 0.0)):
        """la lampe vacille (le décor seul s'assombrit image par image) + grésillement"""
        def g():
            for v in seq:
                b = dict(D.bg); b['dim'] = float(v); b['dim_color'] = (8, 6, 10); D.bg = b
                yield 1
            b = dict(D.bg); b['dim'] = 0.0; D.bg = b
        now(g(), 'fx')
        sfx('puissance/electricite/ampoule_gresille_01', 0.55)

    def tremble(a, n, amt=0.4):
        """le perso tremble n images (rage contenue) : a.jit entretenu (il décroît tout seul sinon)"""
        def g():
            for _ in range(n):
                a.jit = amt
                yield 1
            a.jit = 0.0
        now(g(), 'fx')

    def courir(a, anim, x1, n, fps=18, d1=None, e='out', ghosts=0, col=(255, 150, 40), puffs=True):
        """déplacement rapide : animation de course, x (et profondeur) qui décélèrent, images fantômes, poussière"""
        def g():
            x0, d0 = a.x, a.d
            a.face = 1 if x1 > x0 else -1
            a.play(anim, fps=fps, loop='loop')
            if ghosts:
                a.trail_n = ghosts; a.trail_sil = col; a.trail_alpha = 0.5; a.trail_step = 1
            for i in range(1, n + 1):
                u = i / n
                k = 1 - (1 - u) ** 2 if e == 'out' else u
                a.x = x0 + (x1 - x0) * k
                if d1 is not None: a.d = d0 + (d1 - d0) * k
                if puffs and i % 3 == 1:
                    D.fx('puff', 10, 'under', x=a.x - a.face * 6, y=0, kind='dust_s', flip=a.face > 0, scale=0.7,
                         vx=-a.face * 0.5, **({'d': a.d} if a.d else {}))
                yield 1
            a.trail_n = 0
        return now(g())

    def derape(a, anim, dist, n=6):
        """freinage : glisse encore de dist dans le sens de la course, poussière de dérapage"""
        def g():
            a.play(anim, loop='once')
            x0 = a.x
            for i in range(1, n + 1):
                a.x = x0 + a.face * dist * (1 - (1 - i / n) ** 2)
                if i % 2 == 1:
                    D.fx('puff', 12, 'under', x=a.x + a.face * 4, y=0, kind='skid', flip=a.face < 0, scale=0.8,
                         vx=a.face * 0.4, **({'d': a.d} if a.d else {}))
                yield 1
        return now(g())

    def hitfx(hx, hy, power, ang, d_=0.0, vic=None, scheme='white'):
        """recette du poids (ref_combat §2.3) : étoile à la taille du perso, étincelles DANS LE SENS DU COUP, onde, halo orange
        (lourd), éclats ; d_ = profondeur du point de contact"""
        u = U()
        r = STAR[power] * HC * 0.5
        dd = {'d': d_} if d_ else {}
        D.fx('hit', 4 + power, 'over', x=hx, y=hy, r=r, scheme=scheme, ang=ang, n=11, streaks=4 + 3 * power, **dd)
        D.fx('sparks', 8 + 2 * power, 'over', x=hx, y=hy, n=4 + 4 * power, speed=(0.010 + 0.005 * power) * u, scheme='fire',
             ang=ang, spread=50, g=0.0012 * u, **dd)
        if power >= 2:
            D.fx('sparks', 6, 'over', x=hx, y=hy, n=3 + 2 * power, speed=0.022 * u, scheme='white', ang=ang, spread=30, g=0.0, **dd)
        if power >= 3:
            D.fx('ring', 10, 'under', x=hx, y=hy, r0=0.1 * HC, r1=0.95 * HC, flat=1.0, width=2.0, alpha=0.75, **dd)
            D.fx('s08_halo', 6, 'under', x=hx, y=hy, r=HC * 1.0, **dd)
        a_, n_ = SHAKE[power]
        cam.shake(a_, n_)
        cam.punch({1: 0.02, 2: 0.07, 3: 0.12}[power])
        if vic is not None: vic.jit = 0.6 + 0.5 * power

    # ================================================================== LA SCÈNE
    def main():
        keep(di.poussiere(D, N, 'bienvenue', n=64))                      # la poussière dans le rayon de la lampe, tout du long
        sfx('ambiance/vent/vent_sifflement_interieur_01', 0.42, dur=N / FPS, fi=0.3, fo=1.5)
        sfx('ambiance/interieur/bourdonnement_piece_01', 0.3, dur=N / FPS, fi=0.5, fo=1.5)

        # ---------------------------------------------------------- 1. la bande déboule (plan large : la salle archivée)
        coupe(kit.plan_large, -40.0, z=4.6, pieds=0.84, duree=46, pousse=1.03, label='PL entrée')
        sfx('ambiance/portes/porte_claquement_02', 0.9, pan=-0.8)
        D.fx('motes', 40, 'screen', n=34, kind='dust', wind=(0.4, 2.6), alpha=0.7, size=0.8, fadeout=14)   # poussière du plafond
        cam.shake(10, 6)
        yield 3
        ordre = [(K, 'court_vite', 0, 16), (LU, 'court', 3, 14), (DK, 'court', 6, 13), (SK, 'court', 7, 13),
                 (HN, 'court', 10, 13), (E, 'avance_tire_par_la_main_rapide', 11, 13)]
        t0 = D.f

        def entree(a, anim, n, x1):
            a.x = -300.0; a.visible = True
            courir(a, anim, x1, n, fps=16, e='out', ghosts=0)

        sfx('combat/pas/course_02', 0.7, pan=-0.6)
        for a, anim, dt, n in ordre:
            while D.f < t0 + dt: yield 1
            key = a.char if a is not E else 'evan'
            x1, d1, f1 = POS[key]
            a.d = d1
            entree(a, anim, n, x1)
            if a is LU or a is K: sfx('combat/pas/course_0%d' % (3 + (a is LU)), 0.5, pan=-0.4)
        yield 2
        # Ashura apparaît (il ne marche jamais)
        AS.visible = True; AS.pose('neutre')
        D.fx('flash', 2, 'over', color=(255, 240, 230), alpha=0.35)
        D.fx('streak', 6, 'under', x=AS.x - 60, y=AS.y + 16, x2=AS.x, y2=AS.y + 16, w=5, scheme='red', alpha=0.8, d=AS.d)
        sfx('puissance/teleportation/apparition_claque_01', 0.6, at=AS)
        yield 6
        # freinages : chacun dérape à sa place et se tourne vers la porte
        derape(K, 'derape', 6, 5); derape(LU, 'derape', 5, 5)
        sfx('combat/chutes/glissade_legere_01', 0.5)
        sfx('voix/generique/essoufflement_homme_01', 0.35, pan=-0.3)
        yield 8
        for a, pose in ((K, 'neutre_garde_profil'), (LU, 'neutre_bras_croises'), (DK, 'neutre'), (SK, 'de_face_neutre'),
                        (HN, 'neutre_poings_sur_hanches')):
            a.pose(pose)
        E.pose('neutre_profil')
        for k_, a in (('erzo', K), ('luna', LU), ('darky', DK), ('sasaki', SK), ('hanane', HN), ('ashura', AS)):
            a.face = POS[k_][2]
        E.face = 1
        SK.pose('recule_effraye')
        yield max(1, t0 + 40 - D.f)

        # ---------------------------------------------------------- 2. Hanane : il lit pas les salons archivés
        HN.pose('regard_en_coin')
        gp(HN, duree=60, label='GP Hanane')
        yield 2
        n_h = kit.replique(D, 'hanane', 'Il lit pas les salons archivés. Pas tout de suite.')
        yield 58
        ea = ev(True); ea.pose('colere_poing')
        gp(ea, duree=n_h - 60, pousse=1.06, label='GP Evan poing serré')
        sfx('ambiance/coeur/battement_coeur_unique_01', 0.5)
        tremble(ea, n_h - 62, 0.35)
        yield n_h - 58 - 4

        # ---------------------------------------------------------- 3. il fonce au mur du fond et le frappe
        e = ev(False)
        coupe(kit.plan_large, -80.0, z=4.4, pieds=0.86, duree=14, pousse=1.06, label='PL Evan fonce au mur')
        sfx('combat/whoosh/dash_rapide_01', 0.7, at=e)
        courir(e, 'court_vers_le_fond', EV_WALL[0], 11, fps=22, d1=EV_WALL[1], e='out', ghosts=4)
        yield 12
        # plan rapproché contre le mur : anticipation (garde), la caméra pousse ; la bande, restée près de la porte, est
        # derrière la caméra (sinon elle passerait au premier plan, énorme, devant le mur)
        bande = [HN, K, LU, AS, SK, DK]
        for a in bande: a.visible = False
        ea = ev(True); ea.face = 1; ea.x, ea.d = EV_WALL
        ea.pose('direct_appuye', 0)
        cadre_prof('PR mur : anticipation', ea.x + 4, 18.0, EV_WALL[1], 14.0, sx=0.44, duree=8, pousse=1.0)
        sfx('combat/whoosh/whoosh_lourd_03', 0.8, at=ea)
        cam.to(7, 'in', zmul=1.32)
        yield 3
        ea.pose('direct_appuye', 1)
        yield 4
        # CONTACT : coupe x2 sur le poing + 1 image blanche, arrêt sur image vivant
        ea.pose('direct_appuye', 2)
        xf, yf = poing(ea)
        cadre_prof('PR contact (x2)', xf, yf + 1.0, EV_WALL[1], 27.0, sx=0.6, duree=14, pousse=1.05)
        white(1)
        kit.impact(D, 'evan', 'mur', 3, 'Evan frappe le mur du fond')
        freeze(FREEZE[3])
        mx, my = mur_xy(xf, yf, EV_WALL[1])
        D.decal('mur_cratere', mx, my, 6.5)
        hitfx(xf, yf, 3, 0.0, d_=EV_WALL[1])
        D.fx('debris', 22, 'over', x=xf, y=yf, n=12, speed=0.024 * U(), ang=35, spread=70, g=0.0016 * U(), pal='rock',
             size=0.9, d=EV_WALL[1])
        D.fx('debris', 18, 'over', x=xf, y=yf, n=8, speed=0.018 * U(), ang=160, spread=60, g=0.0016 * U(), pal='rock',
             size=0.7, d=EV_WALL[1])
        D.fx('puff', 18, 'over', x=xf + 2, y=yf, kind='dust_m', scale=0.45, vx=0.25, d=EV_WALL[1])
        D.fx('s08_platre', 40, 'over', x=xf, y=yf + 8, w=16, n=46, d=EV_WALL[1])
        sfx('combat/coups/coup_poing_lourd_01', 1.0, coup=3, at=ea)
        sfx('puissance/debris/impact_mur_pierre_01', 0.9, coup=3, at=ea)
        sfx('puissance/debris/cassure_02', 0.7, at=ea)
        sfx('puissance/debris/retombee_debris_02', 0.55, at=ea, f=D.f + 4)
        kit.replique(D, 'evan', 'PUTAIN !', acteur=ea, pos='cri')
        yield 3
        D.decal('mur_fissure', mx, my, 13.0)            # les fissures s'étendent
        yield 3
        D.decal('mur_fissure', mx + 4, my + 3, 17.0)
        st['murs'] = D.decals
        lampe_vacille()
        yield FREEZE[3] - 6 + 4
        ea.pose('direct_appuye', 3)
        yield 3
        ea.pose('direct_appuye', 4)                       # il retire le poing du cratère
        D.fx('debris', 14, 'over', x=xf - 1, y=yf, n=5, speed=0.008 * U(), ang=200, spread=40, g=0.0018 * U(), pal='rock',
             size=0.6, d=EV_WALL[1])
        sfx('puissance/debris/retombee_debris_02', 0.4, at=ea)
        yield 3
        ea.pose('colere_poing')
        tremble(ea, 8, 0.45)
        yield 8
        # conséquence : toute la salle encaisse (la lampe vacille, le plâtre pleut, la bande sursaute)
        for a, pose in ((SK, 'se_protege_peur'), (LU, 'sursaut'), (DK, 'surprise_main_tendue'), (AS, 'surprise'),
                        (HN, 'regard_en_coin'), (K, 'serieux_3_4')):
            a.pose(pose)
        for a in bande: a.visible = True
        coupe(kit.plan_large, -30.0, z=4.5, pieds=0.84, duree=22, pousse=1.02, label='PL la salle encaisse')
        D.fx('motes', 24, 'screen', n=40, kind='dust', wind=(0.3, 3.2), alpha=0.8, size=0.9, fadeout=10)
        cam.shake(18, 8)
        sfx('voix/sasaki/sasaki_hah_surprise_01', 0.6, at=SK)
        yield 20

        # ---------------------------------------------------------- 4. il revient sur Sasaki en un éclair
        e = ev(False)
        e.x, e.d = EV_WALL
        coupe(kit.plan_large, 30.0, z=5.2, pieds=0.86, duree=12, pousse=1.08, label='PM Evan revient en trombe')
        sfx('combat/whoosh/dash_ultra_rapide_02', 0.7, at=e)
        courir(e, 'court_vers_la_camera', 50.0, 8, fps=24, d1=0.0, e='out', ghosts=4)
        D.fx('lines_r', 8, 'screen', delay=2, sx=W * 0.5, sy=H * 0.45, n=46, inner=0.42, alpha=0.32, fadeout=4)
        yield 9
        e.face = 1; e.pose('pointe_du_doigt'); e.d = 0.0; e.x = 50.0
        SK.pose('recule_effraye'); SK.face = -1
        D.fx('puff', 12, 'under', x=e.x + 4, y=0, kind='skid', scale=0.9, vx=0.4)
        sfx('combat/chutes/glissade_legere_02', 0.5, at=e)
        coupe(kit.champ, e, SK, duree=40, label='champ Evan / Sasaki')
        yield 1
        yield rv('evan', "T'as cliqué.", acteur=e)
        # contrechamp : Sasaki se recroqueville ; la réplique d'Evan repart sur lui
        coupe(kit.contrechamp, SK, e, duree=40, label='contrechamp Sasaki')
        SK.play('se_recroqueville', fps=12, loop='once')
        sfx('voix/sasaki/sasaki_ah_01', 0.5, at=SK)
        yield 5
        n_l = rv('evan', 'Ink est banni à cause de ton lien de merde !', acteur=e)
        yield 3
        SK.pose('se_recroqueville', 3)
        yield 22
        ea = ev(True); ea.pose('crie_en_gesticulant')
        coupe(kit.gros_plan, ea, duree=50, pousse=1.05, label='GP Evan crie')
        cam.shake(8, 6)
        yield n_l - 25
        # il avance, Sasaki recule
        e = ev(False); e.pose('pointe_du_doigt_dynamique')
        coupe(kit.plan_a_deux, e, SK, duree=70, remplir=0.62, label='plan à deux : il avance')
        n_l = rv('evan', "T'appuies sur TOUT ! Tout le temps !", acteur=e)
        now((lambda: (yield from D.move(e, dx=14.0, dur=7, e='out')))())
        SK.pose('recule_effraye')
        now((lambda: (yield from D.move(SK, dx=12.0, dur=8, e='out')))())
        D.fx('puff', 10, 'under', x=SK.x + 6, y=0, kind='dust_s', scale=0.6, vx=0.4)
        sfx('combat/pas/pas_baskets_02', 0.45, at=e)
        yield 40
        K.pose('serieux_3_4'); K.face = 1                # Erzo, muet, la mâchoire serrée
        gp(K, duree=30, label='GP Erzo muet')
        yield n_l - 40
        SK.pose('gene_mains_jointes')
        gp(SK, duree=40, label='GP Sasaki')
        yield rv('sasaki', "J'voulais juste offrir le ni—", dur=33)
        # il le coupe
        ea = ev(True)
        tgp(ea, duree=40, label='TGP Evan : NITRO')
        n_l = rv('evan', "J'EN AI RIEN À FOUTRE DE TON NITRO !", acteur=ea, pos='cri', geste='gesticule_en_criant', fps=10,
                           apres='colere_poing')
        cam.shake(14, 8)
        lampe_vacille((0.3, 0.0, 0.18, 0.0))
        yield 34
        # plan à deux en contre-plongée : Evan lève le poing, Sasaki se protège… Darky déboule derrière
        ea.pose('colere_poing'); SK.pose('se_protege_peur')
        DK.x, DK.d = 150.0, 0.0
        coupe(kit.plan_a_deux, ea, SK, duree=40, remplir=0.55, label='plan à deux : Darky déboule')
        cam.to(30, 'lin', zmul=1.06, roll=-2.0)
        DK.face = -1
        courir(DK, 'court', 92.0, 9, fps=20, d1=0.0, e='lin', ghosts=0)
        DK.d = 14.0                                      # passe derrière Sasaki (les corps ne se traversent pas)
        sfx('combat/whoosh/dash_rapide_02', 0.6, at=DK)
        sfx('combat/pas/course_05', 0.5, at=DK)
        yield 9
        DK.d = 0.0
        derape(DK, 'derape', 4, 4)
        sfx('combat/chutes/glissade_legere_01', 0.55, at=DK)
        yield 4
        # Darky le repousse d'une main (coup léger : il protège Sasaki, il ne se bat pas)
        DK.pose('main_tendue')
        ev_front = kit.bbox(ea)[1]
        DK.x += (ev_front - 1.5) - kit.bbox(DK)[0]
        hx, hy = ev_front - 1.0, ea.y + HC * 0.55
        kit.impact(D, 'darky', 'evan', 1, 'Darky repousse Evan')
        freeze(FREEZE[1])
        tint([ea], TINTS[1])
        hitfx(hx, hy, 1, 180.0, vic=ea)
        sfx('combat/coups/coup_lourd_cuir_02', 0.7, coup=2, at=ea)
        TL['repliques'][-1]['coupee_par'] = 'darky'
        for u_ in D.uis:                                 # le cri d'Evan est coupé net par la main de Darky
            if u_['kind'] == 'subtitle' and u_['t0'] <= D.f and (u_['dur'] is None or u_['t0'] + u_['dur'] > D.f):
                u_['dur'] = D.f + 4 - u_['t0']
        yield FREEZE[1]
        e = ev(False); e.pose('choque'); e.face = 1
        now((lambda: (yield from D.move(e, dx=-0.35 * HC, dur=4, e='out')))())
        D.fx('puff', 12, 'under', x=e.x + 2, y=0, kind='skid', scale=0.8, vx=-0.5)
        yield 6
        DK.pose('neutre')
        # nez à nez
        DK.x += (kit.bbox(e)[1] + 3.0) - kit.bbox(DK)[0]

        # ---------------------------------------------------------- 5. le face-à-face en très gros plans alternés
        SK.x = max(SK.x, DK.x + 30.0)
        DK.pose('main_tendue')
        tgp(DK, label='TGP Darky : Ho')
        yield 1
        yield rv('darky', 'Ho.', dur=36)
        ea = ev(True); ea.pose('colere_poing')
        tgp(ea, label='TGP Evan : Bouge')
        yield rv('evan', 'Bouge.', acteur=ea, dur=34)
        DK.pose('crie_de_rage')
        tgp(DK, label='TGP Darky : MOI')
        n_l = rv('darky', "MOI j'ai le droit de lui crier dessus.")
        cam.shake(10, 6)
        yield 36
        DK.pose('poings_leves_dents_serrees')
        coupe(kit.plan_a_deux, ea, DK, duree=60, remplir=0.66, yeux=0.34, label='plan à deux : nez à nez')
        cam.to(40, 'lin', zmul=1.05, roll=2.0)
        SK.pose('hesite_main_a_la_bouche')
        yield n_l - 36
        DK.pose('pointe_du_doigt')
        tgp(DK, label='TGP Darky : Toi non')
        yield rv('darky', 'Toi non.', dur=40)
        ea.pose('crie_en_gesticulant')
        tgp(ea, label='TGP Evan : Ink')
        n_l = rv('evan', 'Il a fait bannir Ink, Darky !', acteur=ea, pos='cri')
        cam.shake(10, 6)
        yield n_l
        DK.pose('poings_leves_dents_serrees')
        tgp(DK, label='TGP Darky : tu crois que')
        yield rv('darky', 'Et tu crois que ça me fait rien ?!')
        # le silence : nez à nez, le cœur
        ea.pose('colere_poing'); DK.pose('neutre')
        coupe(kit.plan_a_deux, ea, DK, duree=40, remplir=0.62, yeux=0.32, pousse=1.04, label='silence nez à nez')
        sfx('ambiance/coeur/battement_coeur_unique_02', 0.7)
        sfx('ambiance/coeur/battement_coeur_unique_01', 0.5, f=D.f + 20)
        tremble(ea, 36, 0.4)
        yield 38
        # le rire tendu : Darky craque le premier
        tgp(DK, taille=1.2, tete=0.07, duree=120, label='GP Darky : rire tendu')
        yield rv('darky', "Heh… Ink se foutrait de nos gueules, là.", geste='rire', fps=8, apres='bras_ballants')

        # ---------------------------------------------------------- 6. Luna, Ashura
        LU.d = 0.0; LU.pose('explique_main_tendue')
        coupe(kit.champ, LU, ea, duree=70, label='champ Luna / Evan')
        yield int(kit.PAUSE_DIALOGUE)                    # la respiration après le rire : Luna regarde Evan, puis parle
        n_l = kit.replique(D, 'luna', 'Il voulait nous offrir un cadeau, Evan.')
        yield 56
        SK.pose('honteux_tete_basse')
        gp(SK, duree=n_l - 54, label='GP Sasaki honteux')
        yield n_l - 56
        AS.pose('bras_croises'); AS.face = 1
        AS.x, AS.d = ea.x - 36.0, 4.0                       # à côté d'Evan (placé à une coupe : il ne marche jamais)
        LU.x = min(LU.x, AS.x - 32.0)
        gp(AS, duree=100, label='GP Ashura')
        yield kit.replique(D, 'ashura', 'On se bouffe entre nous.')
        for a in (K, HN): a.face = 1
        ea.face = -1 if ea.x > AS.x else 1
        coupe(kit.plan_groupe, LU, AS, ea, DK, SK, duree=110, marge=0.06, label='groupe : ce qu il veut')
        yield kit.replique(D, 'ashura', "C'est exactement ce qu'il veut.")

        # ---------------------------------------------------------- 7. Evan desserre le poing et s'éloigne (le piano)
        st['f_piano'] = D.f
        ea = ev(True); ea.face = 1; ea.pose('colere_poing')
        gp(ea, duree=48, pousse=1.04, label='GP Evan : le poing se desserre')
        yield 16
        e = ev(False); e.face = 1; e.pose('regarde_en_bas')
        yield 24
        SK.pose('honteux_tete_basse'); SK.face = -1
        gp(SK, duree=40, label='GP Sasaki : Evan le regarde')
        yield 30
        e.face = -1; e.pose('neutre_profil')
        gp(e, duree=24, pousse=1.02, label='GP Evan se détourne')
        yield 14
        for a in (HN, K, LU, AS, DK): a.face = -1
        SK.face = -1
        coupe(kit.plan_large, -110.0, z=4.6, pieds=0.84, duree=60, pousse=1.02, label='PL Evan s éloigne')
        e.play('marche_rapide', fps=12, loop='loop')
        now((lambda: (yield from D.move(e, x=-292.0, dur=52, e='lin')))())
        yield 22
        HN.play('marche', fps=12, loop='loop'); HN.face = -1
        now((lambda: (yield from D.move(HN, x=-258.0, dur=48, e='out')))())
        yield 30
        ea = ev(True); ea.face = -1; ea.pose('abattu')
        yield 4
        # au fond, près des fenêtres : Hanane passe la main sur un pupitre
        HN.x = -258.0; HN.pose('profil_gauche_bras_le_long'); HN.face = -1
        t_b = 'Les bannis attendent dans la corbeille.'
        n_b = 10 + kit.duree_lecture(t_b)                # le plan dure la réplique (la respiration est sur Evan)
        coupe(kit.plan_a_deux, ea, HN, duree=n_b, remplir=0.6, yeux=0.33, label='plan à deux : le pupitre')
        av = di.premier_plan(D, n_b, 'bienvenue', 'lampe', objets=[('pupitre', HN.x - 16.0, 6.0)], layer='under')
        D.fx('puff', 26, 'over', x=HN.x - 8, y=19.0, kind='dust_m', scale=0.7, vx=-0.35, vy=0.15, alpha=0.8)
        sfx('ambiance/papier/papier_froisse_01', 0.25, at=HN)
        sfx('puissance/vent/souffle_bref_02', 0.3, at=HN)
        yield 10
        yield rv('hanane', t_b)
        gp(ea, duree=100, label='GP Evan relève la tête')
        yield int(kit.PAUSE_DIALOGUE)                    # un regard muet avant la suite
        n_l = rv('hanane', "Tant qu'il reste un serveur.")  # (la respiration d'après : le plan large « un temps »)
        yield 22
        e = ev(False); e.face = -1; e.pose('neutre_profil')
        yield n_l - 22
        # un temps : la salle, la lampe, la poussière
        coupe(kit.plan_large, -150.0, z=4.4, pieds=0.84, duree=50, pousse=1.03, label='PL un temps')
        yield 42
        HN.pose('leve_la_tete')
        gp(HN, duree=50, label='GP Hanane lève la tête')
        n_l = kit.replique(D, 'hanane', "C'est ici que tout a commencé.")
        yield 40
        # le vieux « bienvenue » du tableau (la sc. 9 part de ce tableau)
        B = di.BV_TABLEAU
        cadre_prof('le vieux tableau', -40.0, 108.0, B['d'], 6.4, sx=0.5, duree=n_l - 40 + 46, dof=None, pousse=1.12, hc=60.0)
        yield n_l - 40 + 46
        st['fin'] = D.f
        yield max(1, D.N - D.f)

    D.run(main())
    D.kit['s08'] = st
    return D


def build():
    D = _build(3000)
    n, fp = D.kit['s08']['fin'], D.kit['s08']['f_piano']
    print(f'  [s08] fin à l image {n} ({n / FPS:.2f} s) ; piano à {fp}')
    D = _build(n, fp)
    mesures(D)
    return D


def mesures(D):
    """contacts/s, coupes/min, plan moyen et plus long, trous entre répliques, part de dialogue"""
    tl = D.kit['tl']
    dur = D.N / FPS
    cs = sorted({c['image'] for c in tl['coupes']})
    rep = sorted(tl['repliques'], key=lambda r: r['image'])
    trous = [(b['image'] - a['fin_image']) / FPS for a, b in zip(rep, rep[1:])]
    for a, b in zip(rep, rep[1:]):
        if b['image'] - a['fin_image'] > 9:
            print(f"    trou {(b['image'] - a['fin_image']) / FPS:.2f} s : {a['texte'][:30]!r} ({a['fin_image']}) -> {b['texte'][:30]!r} ({b['image']})")
    plans = [(b - a) / FPS for a, b in zip(cs, cs[1:] + [D.N])]
    parole = np.zeros(D.N, bool)
    for r in rep: parole[r['image']:min(D.N, r['fin_image'])] = True
    m = dict(duree_s=round(dur, 2), coupes=len(cs), coupes_par_min=round(len(cs) / dur * 60, 1),
             plan_moyen_s=round(dur / max(1, len(cs)), 2), plan_max_s=round(max(plans), 2), contacts=len(tl['impacts']),
             contacts_par_s=round(len(tl['impacts']) / dur, 3), repliques=len(rep), dialogue_pct=round(100 * parole.mean(), 1),
             trou_max_s=round(max(trous), 2) if trous else 0, trous_sup_0_3=[round(t, 2) for t in trous if t > 0.3],
             blancs=len(tl.get('blancs', [])))
    print('  MESURES', json.dumps(m, ensure_ascii=False))
    tl['mesures_rythme'] = m
    return m


def planches(D):
    """planche-contact à 2 images/s de toute la scène + rafales ±4 images autour de chaque contact"""
    from engine import rtool
    base = os.path.join(kit.OUT_FILM, NOM)
    idx = list(range(0, D.N, 15))
    for k in range(0, len(idx), 64):
        rtool.sheet(D.frames, idx[k:k + 64], f'{base}_planche_2ips_{k // 64:02d}.jpg', cols=8, tw=320, th=180)
    fs = []
    for i in D.kit['tl']['impacts']:
        f = i['image']; fs += [g for g in range(f - 4, f + 6) if 0 <= g < D.N]
    if fs: rtool.sheet(D.frames, fs, f'{base}_rafales.jpg', cols=10, tw=320, th=180)
    print('  planches ->', base + '_planche_2ips_*.jpg', base + '_rafales.jpg')


def credit_musique():
    """la musique vient d'un fichier retardé (work/s08/…) : crédit complet du catalogue ajouté aux crédits de la scène"""
    p = os.path.join(kit.OUT_FILM, NOM + '_credits.txt')
    if not os.path.exists(p): return
    txt = open(p, encoding='utf-8').read()
    if 'Soundimage International' in txt: return
    add = ['', 'MUSIQUE (détail)',
           '  « A Sad Goodbye (Remixed) » — Eric Matyas (Soundimage.org)',
           '    Licence : Soundimage International Public License (gratuit, attribution obligatoire DANS la vidéo) — https://soundimage.org/attribution-info/',
           '    Page : https://soundimage.org/drama/',
           '    Crédit : « A Sad Goodbye » by Eric Matyas www.soundimage.org',
           '    ATTENTION : licence Soundimage = crédit obligatoire DANS la vidéo (carton de fin).',
           f'    Fichier : {MUSIC_SRC} à partir de {MUSIC_T0:.2f} s, précédé de silence pour entrer quand Evan s\'éloigne',
           '    (copie retardée du vrai enregistrement dans work/s08/, rien de synthétisé).']
    open(p, 'a', encoding='utf-8').write('\n'.join(add) + '\n')


if __name__ == '__main__':
    argv = sys.argv[1:]
    if argv and argv[0] == 'planches':
        planches(build())
    else:
        kit.run(build, NOM, fondu=(0, 0), titre='scène 8 « #bienvenue »', argv=argv)
        credit_musique()
