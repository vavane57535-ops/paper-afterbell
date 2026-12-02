"""SCÈNE 12 « Darky » (story/structure.md §4) — la cour la nuit, dans la fumée, sous les projecteurs (lumière « nuit »).

  python3 -I scenes/s12_darky.py            construction + mixage + rendu -> out/film/s12.mp4 (+ _timeline.json, _credits.txt,
                                            _planche.jpg)
  python3 -I scenes/s12_darky.py build      construction + timeline + crédits seulement
  python3 -I scenes/s12_darky.py png [f …]  images de contrôle (out/film/s12_controle/) + planche-contact

Le laser de bannissement part vers Sasaki ; la Darkymobile traverse la cour en un éclair et se jette devant (« PAS LE
GAMIN !!! ») ; le rayon la frappe dans le dos (coup lourd : arrêt, secousse, gerbe d'étincelles dans le sens du rayon), la
pousse, la chauffe, fend la vitre — UN SEUL ralenti (0,5 s) : Sasaki en reflet dans la vitre qui se fend — puis elle explose
(coup final : 2 images blanches, secousse ±180 px, dézoom) ; Darky est éjecté, la caméra le suit, il s'écrase, rebondit,
glisse dans une traînée de poussière ; l'épave s'écrase plus loin et brûle. Silence, la note tenue (le premier accord de la
musique), puis « Sad orchestral theme ». Darky commence à se défaire en pixels (bannissement = dissolution, jamais une mort) ;
Sasaki rampe jusqu'à lui ; « Darky… pardon… pardon… » / « C'est pas ta faute, gamin. » / un temps / « …Bordel, Sasaki. » ;
« Darky est en train d'écrire… » … qui s'arrête quand le dernier pixel s'envole ; « Darky a été banni du serveur. »
(compteur 7 -> 6) ; « …Darky ? » ; il hurle. Metallix rallume son canon : « Suivant. » (raccord avec la scène 13 : Evan se
relève). Aucune vanne.
"""
import os, sys, math
from types import SimpleNamespace
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import kit
kit.TEMPO_DIALOGUE = 1.3 ; kit.PAUSE_DIALOGUE = 15          # dialogues posés (« rapide pour les combats, pas pour les dialogues »)
from engine import s12_darky as X                     # enregistre fx s12_mobile, s12_dissout et ui s12_ecrit
from engine.director import FPS
from engine.gfx import W, H
from engine import decor_ecole as de
from engine.moves import smoke_to

NOM = 's12'
MUS = 'assets/music/libres/06_tristesse_perte/sad_orchestral_theme.flac'

# étalonnage de nuit de la scène 11 (raccord) : un peu moins saturé que le crépuscule, pas de violet saturé
# (éclairci : l'image était jugée trop sombre -> nuit lisible)
GRADE_BG = dict(sat=1.08, con=1.5, mul=(0.80, 0.78, 0.76), curve=0.5, pivot=0.5, shadows=(18, 0, 0), highlights=(-12, 14, 22),
                floor=(0.5, 0.68, (30, 8, 18)))
GRADE_POST = dict(sat=1.0, mul=(1.19, 1.19, 1.19), lift=(5, 5, 5), curve=0.45, pivot=0.5)
RIM_LUNE = dict(color='#c8dcff', amt=0.55, light=(-0.6, 1.0), width=1, halo=0.14, keep_outline=True)
SMOKE_PAL = ('#1b2030', '#4a5468', '#aab2c4')         # fumée froide, éclairée par les projecteurs

X_M, X_SA = 140.0, 520.0                              # Metallix (au sol, canon braqué) et Sasaki (devant la tour), raccord sc. 11
X_MOB, Y_MOB = 468.0, 5.0                             # la Darkymobile s'arrête dans la trajectoire du rayon
MOB_K = 2.0 / 3.0                                     # unités monde par pixel de la planche de Darky


def construire(N):
    D, S = kit.scene(images=N, vue='cour', lumiere='nuit')
    D.bg['grade'] = dict(GRADE_BG); D.post['grade'] = dict(GRADE_POST); D.post['vignette'] = 0.52
    D.post['smoke'] = dict(dens=0.14, pal=SMOKE_PAL, speed=0.7)
    cam = D.cam
    TL = D.kit['tl']; TL['blancs'] = []; TL['ralenti'] = []

    M = kit.acteur(D, 'metallix', X_M, face=1, pose='vise_au_canon', contour=False)
    SA = kit.acteur(D, 'sasaki', X_SA, face=-1, pose='recule_effraye', contour=False)
    DK = kit.acteur(D, 'darky', X_MOB, face=-1, pose='a_terre', contour=False)
    L = kit.acteur(D, 'luna', -10, face=1, pose='au_sol_tend_la_main', contour=False)
    K = kit.acteur(D, 'erzo', -160, face=1, pose='assis_epuise', contour=False)
    DK.visible = False
    S.rim(M, '#cfe6ff', amt=0.85, light=(-0.6, 1.0), width=1, halo=0.4)
    for a_ in (SA, DK, L, K): S.rim(a_, **RIM_LUNE)
    ALL = (M, SA, DK, L, K)

    # --------------------------------------------------------------------------------------------- état des effets continus
    MOB = SimpleNamespace(on=False, x=-260.0, y=Y_MOB + 40, rot=0.0, heat=0.0, cracks=0.0, dmg=0.35, jit=0.0, dome=True,
                          wreck=False, alpha=1.0, reflect=None, ghosts=0, layer='under', hist=[])
    BEAM = SimpleNamespace(on=False, x0=0.0, y0=0.0, head=0.0, stop=None, w=4.2, tip=0.0)
    DISS = dict(on=False, keys=[], glitch=0.5, gone=False)
    FIRE = dict(on=False, x=0.0, y=0.0, k=0)

    def fxk(*a_, **k_):
        """effet continu (ré-émis à chaque image) : survit aux coupes (sinon il disparaît une image à chaque coupe)"""
        e_ = D.fx(*a_, **k_); e_['keep'] = True
        return e_

    def emit_mob():
        while True:
            if MOB.on:
                MOB.hist.append((MOB.x, MOB.y, MOB.rot))
                MOB.hist = MOB.hist[-8:]
                for gi in range(MOB.ghosts, 0, -1):                       # images fantômes de la vitesse
                    if len(MOB.hist) > gi * 1:
                        gx, gy, gr = MOB.hist[-1 - gi]
                        fxk('s12_mobile', 1, MOB.layer, x=gx, y=gy, face=1, rot=gr, dome=MOB.dome, dmg=MOB.dmg,
                             alpha=0.42 * (1 - gi / (MOB.ghosts + 1)), heat=MOB.heat, wreck=MOB.wreck)
                fxk('s12_mobile', 1, MOB.layer, x=MOB.x, y=MOB.y, face=1, rot=MOB.rot, dome=MOB.dome, dmg=MOB.dmg, heat=MOB.heat,
                     cracks=MOB.cracks, jit=MOB.jit, wreck=MOB.wreck, alpha=MOB.alpha, reflect=MOB.reflect, shadow=0.55,
                     crack_seed=11)
            yield 1

    def emit_beam():
        while True:
            if BEAM.on:
                end = BEAM.head if BEAM.stop is None else min(BEAM.head, BEAM.stop)
                ln = max(2.0, end - BEAM.x0)
                w = BEAM.w * (0.9 + 0.14 * math.sin(D.f * 1.9))
                fxk('beam', 1, 'over', x=BEAM.x0, y=BEAM.y0, ang=0.0, ln=ln, w=w, grow=1, scheme='red')
                if BEAM.stop is None or BEAM.head < BEAM.stop:
                    fxk('orb', 1, 'over', x=end, y=BEAM.y0, r=w * 1.6, scheme='red', alpha=1.0)
                if BEAM.tip > 0:                                           # la pointe qui ressort par la vitre avant
                    fxk('beam', 1, 'over', x=MOB.x + 14, y=BEAM.y0 + 1, ang=0.0, ln=BEAM.tip, w=w * 0.8, grow=1, scheme='red')
            yield 1

    def emit_diss():
        while True:
            if DISS['on'] and DISS['keys']:
                fxk('s12_dissout', 1, 'under', key='darky', gk='r9_7', faces=DK.faces, x=DK.x, y=DK.y, face=DK.face, f0=D.f,
                     keys=DISS['keys'], life=44.0, rise=0.5, glitch=DISS['glitch'], shadow=0.4, glow=0.6)
            yield 1

    def emit_fire():
        while True:
            if FIRE['on']:
                k = FIRE['k']; FIRE['k'] += 1
                if k % 5 == 0:
                    fxk('puff', 22, 'under', x=FIRE['x'] + (k % 3 - 1) * 4, y=FIRE['y'] + 8, kind='fire_m', scale=0.55,
                         vy=0.35, flip=(k // 5) % 2 == 0)
                if k % 7 == 0:
                    fxk('puff', 46, 'under', x=FIRE['x'] + (k % 2) * 5, y=FIRE['y'] + 18, kind='smoke_m', scale=0.8, vx=0.15,
                         vy=0.45, alpha=0.55, flip=(k // 7) % 2 == 0)
                if k % 11 == 0:
                    fxk('sparks', 14, 'under', x=FIRE['x'], y=FIRE['y'] + 10, n=4, speed=1.2, ang=90, spread=50, scheme='fire', g=0.05)
            yield 1

    for g_ in (emit_mob(), emit_beam(), emit_diss(), emit_fire()):
        D.go(g_, 'fx')

    # --------------------------------------------------------------------------------------------- outils
    def sfx(nom, vol=1.0, f=None, at=None, coup=None, **kw):
        return kit.sfx(D, nom, vol, at=at, f=f, coup=coup, **kw)

    def cut(plan, label, cx, cy, z, hc=30.0, duree=None, douce=True, pousse=1.03, roll=0.0):
        r = kit._coupe(D, plan, label, cx, cy, z, hc, duree, douce, pousse, roll)
        cam.jx = cam.jy = 0.0
        if plan not in ('gros', 'champ'): D.kit['cadre'] = None
        return r

    def pt(a, fx_, fy_):
        """point monde d'une fraction (fx_, fy_) de l'image affichée de a (fractions de la planche, x vers la droite de la
        planche, y vers le bas)"""
        fr = a.sh.frame(a.gk, a.faces, a.air); k = a.sh.scale
        px, py = fx_ * fr.w, fy_ * fr.h
        return a.x + a.face * (px - fr.ax) * k * a.sx, a.y + (fr.ay - py) * k * a.sy

    def gp(a, z, fxy=(0.5, 0.25), sx=0.36, sy=0.36, label='GP', hc=None, duree=None, pousse=1.04, plan='gros', parle=True,
           douce=True):
        x_, y_ = pt(a, *fxy)
        cx, cy = x_ - (sx - 0.5) * W / z, y_ - (0.5 - sy) * H / z
        r = cut(plan, label, cx, cy, z, hc if hc is not None else max(8.0, y_), duree, douce, pousse)
        if parle:
            D.kit['cadre'] = a; D.kit['sx_parle'] = sx
        if hauteur_ecran(a, z) < 110: kit.avertir(D, f'image {D.f} ({label}) : {a.char} {hauteur_ecran(a, z):.0f} px')
        return r

    def hauteur_ecran(a, z):
        x0, x1, y0, y1 = kit.bbox(a)
        return (y1 - y0) * z

    def freeze(n):
        """arrêt sur image (persos et tâches 'act' gelés, sauf la tâche principale) ; caméra, effets, tremblement continuent"""
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    def vf(nom):
        """chemin d'une voix du catalogue des bruitages (pour imposer la voix d'une réplique)"""
        k, e = kit._cle_son(nom)
        return 'assets/sfx/' + e['fichier']

    def white(n=1, delay=0):
        TL['blancs'].append(D.f + delay)
        return D.fx('flash', n, 'top', delay=delay, color=(255, 255, 255), alpha=1.0, curve='hold')

    TINT = {'R': dict(sil=(34, 14, 212)), 'W': dict(sil=(247, 253, 253)), 'S': dict(mul=(0.55, 0.45, 0.55), add=(30, 10, 30)),
            'q': dict(mul=(0.85, 0.85, 0.85), add=(3, 2, 26))}

    def tint(V, seq):
        def g():
            for c in seq:
                t_ = TINT[c]; V.sil = t_.get('sil'); V.mul = t_.get('mul'); V.add = t_.get('add')
                yield 1
            V.sil = None; V.mul = None; V.add = None
        kit.maintenant(D, g(), 'fx')

    def show(*acts):
        """seuls ces persos sont visibles ; Darky jamais pendant qu'il se dissout (l'effet dessine son corps) ni après"""
        for a_ in ALL: a_.visible = a_ in acts and not (a_ is DK and (DISS['on'] or DISS['gone']))

    def handheld(dur, amp=4.0, seed=3):
        r = np.random.default_rng(seed); ph = r.random(4) * 6.28

        def g():
            for i in range(dur):
                t = i / FPS
                cam.jx = amp * (0.65 * math.sin(2 * math.pi * 2.2 * t + ph[0]) + 0.35 * math.sin(2 * math.pi * 3.1 * t + ph[1]))
                cam.jy = amp * 0.6 * (0.6 * math.sin(2 * math.pi * 1.9 * t + ph[2]) + 0.4 * math.sin(2 * math.pi * 2.9 * t + ph[3]))
                yield 1
            cam.jx = cam.jy = 0.0
        D.go(g(), 'fx')

    def red_light(a, dur, amt=1.0, pulse=0.0):
        """lumière rouge du canon / du rayon sur un perso (teinte additive qui monte)"""
        def g():
            for i in range(dur):
                u = (i + 1) / dur
                v = amt * u * (1 + pulse * math.sin(i * 1.7))
                a.add = (int(4 * v), int(6 * v), int(70 * v)); a.mul = (1 - 0.18 * v, 1 - 0.16 * v, 1.0)
                yield 1
            a.add = None; a.mul = None
        kit.maintenant(D, g(), 'fx')

    def sparks_beam(x, y, n=7, sp=3.2, life=10, big=False):
        """gerbe d'étincelles au point d'impact du rayon : DANS LE SENS DU RAYON (vers la droite et le haut, déviée par la
        coque) + quelques éclats renvoyés vers l'arrière"""
        D.fx('sparks', life, 'over', x=x, y=y, n=n, speed=sp, ang=28, spread=55, scheme='fire', g=0.12)
        D.fx('sparks', life - 2, 'over', x=x, y=y, n=max(2, n // 3), speed=sp * 0.8, ang=150, spread=40, scheme='red', g=0.12)
        if big:
            D.fx('sparks', life + 4, 'over', x=x, y=y, n=n * 2, speed=sp * 1.5, ang=20, spread=70, scheme='white', g=0.15)

    # --------------------------------------------------------------------------------------------- la scène
    def main():
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        bx, by = M.x + lrM + 1.0, M.y + lhM
        CX = X_MOB - 16.0                                         # dos de la soucoupe (là où le rayon frappe)

        # ============================================ A. LE TIR
        # A1 : TGP sur la bouche du canon qui se charge (raccord direct avec la fin de la scène 11)
        show(M)
        cut('gros', 'A1 TGP canon', bx + 6, by + 2, 24.0, hc=12, duree=16, pousse=1.07)
        D.fx('orb', 16, 'over', x=bx + 1.5, y=by, r=3.6, scheme='red', alpha=1.0, grow=0.03)
        D.fx('lines_r', 16, 'screen', x=bx + 2, y=by, n=44, inner=0.28, alpha=0.45, fadein=4)
        D.fx('flare', 16, 'over', x=bx + 2, y=by, size=0.6, scheme='red')
        S.eyes(M, 1.0, 16, streak=0.5); S.core(M, 1.0, 16)
        cam.shake(5, 16)
        sfx('puissance/charge/montee_puissance_02', 0.55, start=1.4, dur=1.7, fo=0.25)
        yield 16
        # A2 : GP Sasaki, pétrifié, la lumière rouge monte sur lui
        show(SA, M)
        kit.gros_plan(D, SA, taille=0.8, duree=13, pousse=1.09, label='A2 GP Sasaki')
        red_light(SA, 13, 1.0)
        sfx('voix/sasaki/sasaki_hah_surprise_02', 0.7, at=SA)
        yield 13
        # A2b : Erzo, à terre, épuisé, impuissant (réaction muette ; la lumière rouge balaie la cour)
        show(K)
        kit.gros_plan(D, K, taille=0.95, duree=11, pousse=1.06, label='A2b GP Erzo impuissant')
        D.kit['cadre'] = None
        red_light(K, 11, 0.7)
        handheld(11, 4.0, 9)
        yield 11
        # A3 : la Darkymobile (Darky dans le dôme) : il voit, il fonce. « PAS LE GAMIN !!! »
        show()
        MOB.on = True; MOB.x, MOB.y, MOB.rot = -150.0, Y_MOB + 14, 0.0; MOB.jit = 1.5
        zA3 = 15.0
        cut('gros', 'A3 GP Darkymobile', MOB.x - (0.40 - 0.5) * W / zA3, MOB.y + 24 - (0.5 - 0.42) * H / zA3, zA3, hc=MOB.y + 26,
            duree=24, pousse=1.06)
        yield 2
        kit.replique(D, 'darky', 'PAS LE GAMIN !!!', pos='cri', dur=44)          # action : durée d'origine
        cam.shake(12, 8)
        D.go(D.tween(MOB, 'rot', -9.0, 10, 'out'))                     # il pique du nez : départ
        yield 12
        # décollage : la soucoupe sort du cadre en 3 images (traînée, souffle, anneau)
        MOB.ghosts = 4; MOB.jit = 0.0
        D.fx('puff', 16, 'over', x=MOB.x - 20, y=MOB.y + 10, kind='fire_m', scale=0.9, vx=-1.5, flip=True)
        D.fx('ring', 9, 'over', x=MOB.x - 14, y=MOB.y + 12, r0=4, r1=34, flat=0.45, color=(255, 230, 200), width=3, alpha=0.8)
        D.fx('lines_d', 10, 'screen', ang=0, n=26, speed=90, len=0.5, thick=3, alpha=0.6)
        de.feuilles(D, 40, MOB.x - 10, MOB.y, 0, n=8, souffle=3.0, vent=-0.8, chute=0.3, lumiere='nuit')
        sfx('combat/whoosh/dash_ultra_rapide_01', 0.9)
        sfx('tech/propulseurs/reacteur_decollage_01', 0.75, start=1.2, dur=1.4, fo=0.5)
        cam.kick(-3)
        D.go(D.move(MOB, dx=110, dur=3, e='in'))
        yield 10
        # A4 : Metallix tire (PM de profil) : recul, flash rouge, le rayon part
        show(M, SA)
        MOB.on = False; MOB.ghosts = 0
        cut('moyen', 'A4 PM tir', M.x + 70, cam.cyg(7.0) + 14, 7.0, hc=26, duree=12, pousse=1.02)
        M.pose('tir_canon_bras', k=3)
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        bx, by = M.x + lrM + 1.0, M.y + lhM
        BEAM.on = True; BEAM.x0, BEAM.y0, BEAM.head, BEAM.stop = bx, by, bx + 6, None
        D.fx('flash', 2, 'screen', color=(40, 40, 255), alpha=0.35)
        D.fx('ring', 8, 'over', x=bx, y=by, r0=3, r1=26, flat=1.0, color=(80, 80, 255), width=3, alpha=0.9)
        D.fx('hit', 4, 'over', x=bx, y=by, r=9, scheme='red', ang=0, n=8, streaks=6)
        cam.shake(30, 6); cam.punch(0.05)
        kit.impact(D, 'metallix', 'tir', 2, 'le laser de bannissement part (recul du canon)')
        sfx('tech/lasers/decharge_electrique_hp_01', 1.0, at=M)
        sfx('combat/whoosh/whoosh_lourd_03', 0.8, at=M)
        sfx('tech/lasers/soudure_arc_continu_01', 0.55, dur=2.6, fi=0.03, fo=0.35)
        D.go(D.move(M, dx=-6, dur=4, e='out'))

        def beam_go():                                                    # la pointe file (12 u/image) jusqu'à l'obstacle
            while BEAM.head < CX:
                BEAM.head = min(CX, BEAM.head + 12.0)
                yield 1
        D.go(beam_go(), 'fx')
        yield 12
        # A5 : PL de côté : le rayon traverse la cour ; la Darkymobile surgit de la gauche en 5 images et s'interpose
        show(M, SA)
        cut('large', 'A5 PL interception', 335, cam.cyg(3.6) + 16, 3.6, hc=34, duree=20, pousse=1.04)
        yield 2
        MOB.on = True; MOB.x, MOB.y, MOB.rot = -60.0, Y_MOB + 16, -10.0; MOB.ghosts = 5
        D.fx('lines_d', 9, 'screen', ang=0, n=30, speed=110, len=0.6, thick=3, alpha=0.55)
        sfx('combat/whoosh/dash_ultra_rapide_03', 1.0, at=X_MOB)
        D.go(D.move(MOB, x=X_MOB + 8, y=Y_MOB, dur=5, e='out'))
        for i in range(5):
            D.fx('puff', 14, 'under', x=-60 + (X_MOB + 68) * (i + 1) / 5.0, y=0, kind='dust_s', scale=0.8, vx=0.8)
            D.fx('streak', 3, 'under', x=-60 + (X_MOB + 68) * i / 5.0, y=Y_MOB + 14, x2=-60 + (X_MOB + 68) * (i + 1) / 5.0,
                 y2=Y_MOB + 14, w=7, scheme='white', alpha=0.6)
            yield 1
        MOB.ghosts = 2
        D.go(D.move(MOB, x=X_MOB, dur=4, e='io')); D.go(D.tween(MOB, 'rot', 0.0, 4, 'out'))
        D.fx('puff', 14, 'under', x=X_MOB + 10, y=0, kind='skid', scale=0.9, vx=0.6)
        yield 2
        MOB.ghosts = 0
        while BEAM.head < CX:
            yield 1
        # CONTACT (lourd) : le rayon frappe la soucoupe dans le dos
        BEAM.stop = CX
        kit.impact(D, 'metallix', 'darky', 4, 'le laser frappe la Darkymobile dans le dos (coup lourd)')
        D.fx('hit', 4, 'over', x=CX, y=BEAM.y0, r=24, scheme='fire', ang=0, n=11, streaks=12)
        D.fx('orb', 6, 'under', x=X_MOB, y=Y_MOB + 15, r=46, scheme='fire', alpha=0.55)          # halo orange derrière
        sparks_beam(CX, BEAM.y0, n=16, sp=4.5, life=12, big=True)
        D.fx('ring', 8, 'over', x=CX, y=BEAM.y0, r0=4, r1=40, flat=1.0, color=(160, 200, 255), width=3, alpha=0.8)
        cam.shake(60, 9); cam.punch(0.06)
        MOB.heat = 0.25; MOB.jit = 3.0
        sfx('puissance/metal/metal_impact_lourd_01', 1.0, at=X_MOB, coup=4)
        sfx('combat/coups/coup_poing_tres_lourd_02', 0.8, at=X_MOB, coup=4)
        sfx('puissance/metal/metal_crissement_02', 0.7, at=X_MOB)
        yield 1
        D.fx('flash', 1, 'top', color=(70, 150, 255), alpha=0.6, curve='hold')     # éclair orange (pas de blanc : le
        yield 1                                                                    # coup final a les 2 images blanches)
        # A6 : coupe x2 : le rayon pousse la soucoupe (recul 0,5 H, étincelles en gerbe, la coque chauffe, la vitre se fend)
        show(M, SA)
        cut('moyen', 'A6 PM x2 rayon', X_MOB - 10, Y_MOB + 16, 6.6, hc=20, duree=14, pousse=1.06)
        freeze(6)
        D.go(D.tween(MOB, 'heat', 0.42, 42, 'in'))
        D.go(D.tween(MOB, 'cracks', 0.3, 42, 'in'))
        D.go(D.tween(MOB, 'dmg', 0.6, 42, 'in'))
        handheld(14, 5.0, 4)

        def push():
            for i in range(42):
                MOB.x += 0.45
                BEAM.stop = MOB.x - 16.0
                yield 1
        D.go(push())
        for i in range(14):
            if i % 2 == 0: sparks_beam(MOB.x - 16, BEAM.y0, n=6, sp=3.6, life=9)
            yield 1
        # A6b : TGP sur le point d'impact : la tôle se déchire, gerbes d'étincelles ; le rayon redouble (deuxième choc)
        show(M, SA)
        cut('gros', 'A6b TGP impact', MOB.x - 10, BEAM.y0 + 1, 15.0, hc=BEAM.y0, duree=14, douce=False, pousse=1.05)
        handheld(14, 6.0, 5)
        for i in range(14):
            if i % 2 == 1: sparks_beam(MOB.x - 16, BEAM.y0, n=5, sp=3.0, life=8)
            if i == 3:                                                     # le rayon redouble : deuxième choc
                kit.impact(D, 'metallix', 'darky', 2, 'le rayon redouble (surtension) : la tôle se déchire')
                D.fx('hit', 3, 'over', x=MOB.x - 16, y=BEAM.y0, r=10, scheme='fire', ang=0, n=9, streaks=8)
                sparks_beam(MOB.x - 16, BEAM.y0, n=12, sp=4.0, life=11, big=True)
                D.fx('debris', 22, 'over', x=MOB.x - 15, y=BEAM.y0 + 1, n=7, speed=2.6, ang=35, spread=50, pal='metal', size=0.45, g=0.12)
                D.fx('puff', 18, 'over', x=MOB.x - 15, y=BEAM.y0 + 2, kind='smoke_m', scale=0.3, vx=0.4, vy=0.3, alpha=0.6)
                cam.shake(34, 6); cam.punch(0.04); BEAM.w = 5.2
                sfx('puissance/metal/metal_crissement_03', 0.75, at=X_MOB, coup=2)
                sfx('tech/lasers/decharge_electrique_hp_02', 0.8)
            yield 1
        # A6c : plan large : le rayon pousse la soucoupe vers Sasaki, qui recule
        show(M, SA)
        cut('large', 'A6c PL poussee', MOB.x - 20, cam.cyg(5.0) + 12, 5.0, hc=30, duree=14, douce=False, pousse=1.03)
        D.go(D.move(SA, dx=4, dur=10, e='out'))
        for i in range(14):
            if i % 2 == 0: sparks_beam(MOB.x - 16, BEAM.y0, n=6, sp=3.6, life=9)
            yield 1
        # A7 : GP Sasaki : la soucoupe rougeoie devant lui
        show(SA)
        kit.gros_plan(D, SA, taille=0.8, duree=12, pousse=1.08, label='A7 GP Sasaki')
        red_light(SA, 12, 1.4, pulse=0.25)
        yield 12
        # A8 : LE RALENTI (15 images = 0,5 s, le seul de la scène) : TGP vitre : Sasaki en reflet, la vitre se fend, blanchit
        show()
        TL['ralenti'].append(dict(image=D.f, duree_images=15, note='la vitre se fend, Sasaki en reflet'))
        dome_y = MOB.y + 38 * MOB_K
        cut('gros', 'A8 TGP vitre ralenti', MOB.x + 3, dome_y, 30.0, hc=dome_y, duree=15, douce=False)
        cam.to(15, 'lin', zmul=1.05)
        MOB.reflect = dict(key='sasaki', gk='r39_12', faces='G', alpha=0.95, size=0.95, cx=0.55, cy=0.55, mirror=True,
                           dark=0.85, pale=0.2)
        MOB.jit = 0.4; BEAM.w = 4.0
        D.go(D.tween(MOB, 'cracks', 1.0, 15, 'lin')); D.go(D.tween(MOB, 'heat', 0.6, 15, 'in'))
        D.fx('sparks', 15, 'over', x=MOB.x - 12, y=dome_y - 2, n=5, speed=0.12, ang=40, spread=90, scheme='white', g=0.002)
        D.fx('rays', 15, 'over', x=MOB.x - 4, y=dome_y - 1, n=10, len=0.35, color=(120, 140, 255), alpha=0.15, spin=0.3, fadein=12)
        sfx('ambiance/coeur/battement_coeur_unique_01', 1.0)
        sfx('puissance/verre/glace_craque_01', 0.8, rate=0.6)
        sfx('puissance/grondements/grondement_fond_01', 0.7, dur=1.2, fo=0.4)
        yield 13
        BEAM.tip = 8.0                                                   # la pointe du rayon perce la vitre
        yield 2
        # A9 : COUP FINAL : 2 images blanches, explosion, secousse ±180 px qui décroît, dézoom 3 %/image
        MOB.reflect = None
        white(2)
        yield 2
        BEAM.on = False; BEAM.tip = 0.0
        show(M, SA, DK)
        cut('moyen', 'A9 PM explosion', X_MOB + 40, cam.cyg(4.6) + 26, 4.6, hc=30, duree=1, douce=False)
        cam.to(10, 'out', zmul=0.74)
        kit.impact(D, 'metallix', 'darky', 4, 'la Darkymobile explose (coup final)')
        ex, ey = MOB.x, MOB.y + 16
        D.fx('flash', 4, 'screen', color=(150, 220, 255), alpha=0.7)
        D.fx('orb', 8, 'over', x=ex, y=ey, r=44, scheme='fire', alpha=1.0)
        D.fx('puff', 20, 'over', x=ex, y=ey - 4, kind='fire_xl', scale=1.25)
        for i, (ox, oy, dl) in enumerate([(-14, 6, 2), (16, -2, 3), (4, 18, 4), (24, 8, 5), (-6, -8, 6)]):
            D.fx('puff', 14, 'over', x=ex + ox, y=ey + oy, kind='fire_l', scale=0.9, delay=dl, flip=i % 2 == 0, vx=0.6)
        D.fx('puff', 60, 'over', x=ex + 6, y=ey + 10, kind='smoke_xl', scale=1.2, delay=6, vx=0.35, vy=0.45, alpha=0.8)
        D.fx('hit', 6, 'over', x=ex, y=ey, r=40, scheme='fire', ang=0, n=12, streaks=16)
        D.fx('debris', 40, 'over', x=ex, y=ey, n=26, speed=6.5, ang=25, spread=110, pal='metal', size=0.7, g=0.35)
        D.fx('debris', 34, 'over', x=ex, y=ey, n=12, speed=5.0, ang=150, spread=60, pal='metal', size=0.5, g=0.35)
        D.fx('sparks', 20, 'over', x=ex, y=ey, n=40, speed=6.0, ang=20, spread=150, scheme='fire', g=0.2)
        D.fx('ring', 16, 'under', x=ex, y=1, r0=10, r1=210, flat=0.25, color=(150, 190, 255), width=5, alpha=0.9)
        D.fx('lines_r', 6, 'screen', x=ex, y=ey, n=60, inner=0.30, alpha=0.65, fadeout=4)
        D.zoomblur(ex, ey, 0.10, 3); D.chroma(8, 4)
        D.decal('scorch', ex, 4, 40)
        cam.shake(190, 15); cam.kick(4)
        smoke_to(S, 0.34, 20, pal=SMOKE_PAL)
        sfx('puissance/explosions/explosion_enorme_03', 1.0, at=ex, coup=4)
        sfx('puissance/explosions/explosion_debris_01', 0.85, at=ex)
        sfx('puissance/metal/metal_fracas_03', 0.8, at=ex)
        sfx('puissance/verre/verre_fracas_01', 0.7, at=ex)
        # l'épave (sans dôme) part en tournoyant vers la droite
        MOB.dome = False; MOB.wreck = True; MOB.heat = 0.5; MOB.cracks = 0.0; MOB.jit = 0.0; MOB.layer = 'under'

        def wreck_fly():
            vx, vy, g = 9.0, 7.5, 0.5
            while True:
                MOB.x += vx; MOB.y += vy; vy -= g; MOB.rot -= 7.0
                MOB.heat = max(0.0, MOB.heat - 0.02)
                if MOB.y <= 0 and vy < 0:
                    MOB.y = 0.0; break
                if D.f % 2 == 0:
                    D.fx('puff', 30, 'under', x=MOB.x, y=MOB.y + 12, kind='smoke_m', scale=0.6, vy=0.3, alpha=0.6)
                yield 1
            MOB.rot = -16.0
            kit.impact(D, 'darkymobile', 'sol', 3, "l'épave s'écrase et explose une seconde fois")
            S.boom(MOB.x, 10, size=1.1, snd=None, shake=False)
            D.decal('crater', MOB.x, 2, 26)
            cam.shake(40, 8)
            sfx('puissance/explosions/explosion_moyenne_04', 0.85, at=MOB.x, coup=3)
            sfx('puissance/metal/metal_ecrase_01', 0.8, at=MOB.x)
            FIRE['on'] = True; FIRE['x'] = MOB.x; FIRE['y'] = 6.0
        D.go(wreck_fly(), 'fx')
        # Darky éjecté (pose du catalogue « éjecté de sa machine qui explose »), puis projeté vers l'arrière (droite)
        DK.visible = True; DK.face = -1; DK.x, DK.y = ex + 2, ey + 18
        DK.pose('ejecte_bras_en_l_air'); DK.rot = 0.0
        tint(DK, 'RRWRSSS')
        DK.trail_n = 4; DK.trail_alpha = 0.35
        # Sasaki soufflé en arrière (le souffle vient de face)
        SA.face = -1; SA.play('touche_renverse_crie', fps=14, loop='once')
        tint(SA, 'RWRSS')
        kit.impact(D, 'metallix', 'sasaki', 3, 'Sasaki soufflé par l\'explosion')
        sfx('voix/sasaki/sasaki_cartoon_aie_01', 0.75, at=SA)

        def sasaki_fly():
            yield from D.fly(SA, 3.4, 4.2, g=0.5)
            SA.pose('etale_a_plat_ventre')
            S.land_fx(SA, snd=False)
            sfx('combat/chutes/chute_corps_sourde_02', 0.8, at=SA, coup=2)
            kit.impact(D, 'sol', 'sasaki', 2, 'Sasaki retombe à plat ventre')
            D.fx('puff', 16, 'under', x=SA.x - 6, y=0, kind='skid', scale=0.7, flip=True)
            yield from D.move(SA, dx=10, dur=8, e='out3')
        D.go(sasaki_fly())
        DKF = dict(vx=4.5, vy=8.0, g=0.45)

        def darky_fly():
            for i in range(6):
                DK.x += DKF['vx']; DK.y += DKF['vy']; DKF['vy'] -= DKF['g']
                yield 1
            DK.play('projete', fps=8, loop='once')
            sfx('voix/combat_hommes/coup_recu_homme_02', 0.8, at=DK)
            while True:
                DK.x += DKF['vx']; DK.y += DKF['vy']; DKF['vy'] -= DKF['g']
                if DK.y <= 16 and DKF['vy'] < 0: break
                if D.f % 2 == 0:
                    D.fx('puff', 22, 'under', x=DK.x - 6, y=DK.y, kind='smoke_m', scale=0.35, vy=0.2, alpha=0.5)
                yield 1
        D.go(darky_fly())
        yield 8
        # la caméra suit Darky (panoramique filé)
        cam.follow(DK, z=4.6 * 0.74, sp=0.28, offy=6)
        yield 10
        # A10 : plus près, en vol : traînée de fumée, lignes de vitesse
        show(M, SA, DK)
        cut('moyen', 'A10 suivi Darky', DK.x + 10, DK.y - 4, 6.0, hc=30, duree=18, douce=False)
        cam.follow(DK, z=6.0, sp=0.35, offx=14, offy=-4)
        DK.trail_n = 4; DK.trail_alpha = 0.35
        D.fx('lines_d', 18, 'screen', ang=-28, n=22, speed=70, len=0.5, thick=2, alpha=0.35)
        sfx('combat/whoosh/whoosh_lourd_07', 0.7, at=DK)
        while DK.y > 16 or DKF['vy'] > 0:
            yield 1
        # A11 : l'atterrissage (coup lourd au sol) : rebond, glissade, traînée de poussière, sillon
        cam.free()
        DK.trail_n = 0
        DK.pose('a_terre'); DK.y = 0.0; DK.rot = 0.0
        cut('moyen', 'A11 PM chute', DK.x + 30, cam.cyg(5.2) + 14, 5.2, hc=30, duree=30, pousse=1.02)
        kit.impact(D, 'sol', 'darky', 3, 'Darky s\'écrase au sol')
        S.crash(DK.x, 0.9, decal=None)
        tint(DK, 'RWRSS')
        D.fx('puff', 26, 'over', x=DK.x, y=4, kind='dust_xl', scale=0.8)
        cam.shake(42, 8)
        sfx('combat/chutes/impact_sol_lourd_03', 1.0, at=DK, coup=3)
        sfx('combat/chutes/chute_corps_sol_02', 0.8, at=DK)
        freeze(4)
        yield 4

        def slide():
            DK.y = 0
            yield from D.move(DK, dx=12, dy=5, dur=5, e='out')
            yield from D.move(DK, dx=8, dy=-5, dur=5, e='in')
            D.fx('puff', 12, 'under', x=DK.x, y=0, kind='dust_m', scale=0.7)
            x0 = DK.x
            for i in range(16):
                DK.x = x0 + 26 * (1 - (1 - (i + 1) / 16) ** 3)
                if i % 3 == 0:
                    D.fx('puff', 18, 'under', x=DK.x - 8, y=0, kind='skid', scale=0.75, flip=True, vx=-0.3)
                yield 1
            D.decal('sillon', x0, 1, DK.x - x0)
        sfx('combat/chutes/glissade_terre_03', 0.8, at=DK)
        D.go(slide())
        yield 26

        # ============================================ B. AU SOL, DANS LA FUMÉE
        F_NOTE = D.f                                                      # la note tenue : le premier accord de la musique
        D.kit['f_note'] = F_NOTE
        sfx('puissance/teleportation/magie_resonance_01', 0.45, dur=9.0, fo=3.0)
        # B0 : plan large dans la fumée : l'épave brûle, des feuilles de cahier retombent
        show(SA, DK)
        cut('large', 'B0 PL fumée', (SA.x + MOB.x) / 2 + 10, cam.cyg(3.2) + 22, 3.2, hc=40, duree=62, pousse=1.04)
        de.feuilles(D, 70, DK.x + 20, 90, 30, n=12, souffle=0.6, vent=0.25, chute=0.35, lumiere='nuit', etendue=(140.0, 30.0, 80.0))
        D.fx('debris', 30, 'over', x=DK.x + 30, y=80, n=10, speed=1.2, ang=-90, spread=60, pal='metal', size=0.5, g=0.2)
        sfx('puissance/debris/retombee_debris_02', 0.6, at=DK)
        sfx('puissance/debris/retombee_debris_03', 0.45, at=MOB.x, f=D.f + 20)
        sfx('puissance/feu/brasier_02', 0.32, dur=9.0, fi=0.5, fo=2.0)
        smoke_to(S, 0.24, 50, pal=SMOKE_PAL)
        handheld(62, 3.0, 7)
        yield 60
        # B0b : l'épave de la Darkymobile brûle (gros plan, silence, le feu crépite)
        show()
        cut('gros', 'B0b GP epave brule', MOB.x - 4, 20.0, 11.0, hc=14, duree=42, pousse=1.05)
        D.fx('sparks', 42, 'over', x=MOB.x, y=14, n=10, speed=0.9, ang=90, spread=40, scheme='fire', g=-0.01)
        sfx('puissance/feu/brasier_02', 0.35, dur=1.5, fi=0.1, fo=0.5)
        yield 42
        # B0c : Metallix, impassible, le canon qui fume encore
        show(M)
        kit.gros_plan(D, M, taille=0.95, duree=42, pousse=1.04, label='B0c GP Metallix impassible')
        D.kit['cadre'] = None
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        for k_ in range(3):
            D.fx('puff', 30, 'over', x=M.x + lrM + 1.5, y=M.y + lhM + 1, kind='smoke_m', scale=0.16, vx=0.05, vy=0.25,
                 alpha=0.5, delay=k_ * 13, flip=k_ % 2 == 0)
        S.eyes(M, 0.7, 42, streak=0.2)
        yield 42
        # B1 : GP Sasaki à plat ventre : il relève la tête
        show(SA, DK)
        SA.face = 1; SA.pose('a_plat_ventre_pivote', 0)
        gp(SA, 30.0, fxy=(0.72, 0.25), sx=0.40, sy=0.48, label='B1 GP Sasaki au sol', hc=14, duree=60, pousse=1.05)
        DISS['keys'].extend([(D.f + 60, 0.0)])
        sfx('voix/sasaki/sasaki_oh_02', 0.55, at=SA, f=D.f + 24)
        yield 59
        DISS['on'] = True           # la dissolution (qui dessine Darky) est émise dès l'image suivante, avant la coupe
        yield 1
        # B2 : GP Darky assis par terre : ses premiers pixels se détachent (bannissement)
        show(SA, DK)
        gp(DK, 26.0, fxy=(0.40, 0.18), sx=0.58, sy=0.36, label='B2 GP Darky pixels', hc=18, duree=64, pousse=1.05)
        D.glitch(2, 0.5)
        sfx('puissance/teleportation/magie_scintille_02', 0.5, at=DK)
        sfx('puissance/electricite/gresillement_01', 0.35, at=DK, dur=1.3, fo=0.4)
        sfx('voix/combat_hommes/douleur_homme_05', 0.45, at=DK, f=D.f + 14)
        yield 64
        # B3 : il rampe jusqu'à lui (trois poussées, poussière sous les mains) ; Darky se défait à droite
        show(SA, DK)
        cut('moyen', 'B3 PM rampe', (SA.x + DK.x) / 2 + 4, cam.cyg(7.0) + 4, 7.0, hc=24, duree=38, pousse=1.02)

        def ramper(push):
            D.go(D.move(SA, dx=12, dur=7, e='out'))
            SA.sy = 0.95
            D.fx('puff', 14, 'under', x=SA.x + 14, y=0, kind='dust_s', scale=0.5)
            sfx('combat/pas/pieds_traines_0%d' % (push % 4 + 1), 0.55, at=SA)
            yield 3
            SA.sy = 1.0
            yield 15
        for push in range(2):
            yield from ramper(push)
        yield 2
        # B3b : au ras du sol, plus près : il se traîne encore (Darky flou au fond, qui se défait)
        gp(SA, 16.0, fxy=(0.5, 0.45), sx=0.40, sy=0.56, label='B3b rampe pres', hc=6, duree=42, pousse=1.02, plan='moyen',
           parle=False)
        cam.to(40, 'io', cx=cam.cx + 24)
        for push in range(2, 4):
            yield from ramper(push)
        yield 6
        # B4 : réaction muette : Luna, à terre au loin, tend la main vers eux
        show(L)
        gp(L, 22.0, fxy=(0.62, 0.30), sx=0.42, sy=0.42, label='B4 GP Luna tend la main', hc=12, duree=60, pousse=1.04, parle=False)
        yield 60
        # B5 : plan à deux : Sasaki à genoux, la main tendue vers Darky
        show(SA, DK)
        SA.x = DK.x - 30; SA.face = 1; SA.pose('accroupi_main_levee')
        kit.plan_a_deux(D, SA, DK, duree=100, label='B5 deux')
        DISS['keys'].append((D.f, 0.06))
        yield 18
        yield kit.replique(D, 'sasaki', 'Darky… pardon… pardon…')
        # B6 : GP Darky
        gp(DK, 26.0, fxy=(0.40, 0.18), sx=0.60, sy=0.36, label='B6 GP Darky', hc=18, duree=96)
        yield 14
        yield kit.replique(D, 'darky', "C'est pas ta faute, gamin.", vol=0.75)
        # B7 : GP Sasaki, tête basse, yeux fermés (réaction muette)
        SA.pose('accroupi_main_levee')
        gp(SA, 30.0, fxy=(0.5, 0.3), sx=0.40, sy=0.40, label='B7 GP Sasaki ferme les yeux', hc=14, duree=60, parle=False)
        SA.play('accroupi_ferme_les_yeux', fps=5, loop='once')
        sfx('voix/sasaki/sasaki_he_03', 0.35, at=SA, f=D.f + 12)
        yield 60
        # B8 : TGP Darky : un temps… puis, tout doucement
        DISS['keys'].append((D.f, 0.16))
        gp(DK, 34.0, fxy=(0.40, 0.18), sx=0.60, sy=0.40, label='B8 TGP Darky', hc=18, duree=110, pousse=1.06)
        yield 34
        yield kit.replique(D, 'darky', '…Bordel, Sasaki.', vol=0.55)
        # B9 : « Darky est en train d'écrire… » ; il part en pixels ; les points s'arrêtent avec le dernier pixel
        SA.pose('accroupi_main_levee')
        kit.plan_a_deux(D, SA, DK, z=16.0, yeux=0.26, duree=64, pousse=1.03, label='B9a deux ecrit')
        f_ecrit = D.f + 4
        DISS['keys'].append((f_ecrit, 0.22))
        mem = S.members(7)
        yield 4
        ecrit = D.ui('s12_ecrit', None, who='Darky', to='Darky')
        sfx('tech/clavier/clavier_lent_01', 0.22, dur=3.0, fi=0.2, fo=0.6)
        sfx('ambiance/coeur/battement_coeur_lent_01', 0.45, dur=7.5, fi=0.5, fo=1.2)
        yield 60
        show(SA, DK)
        gp(SA, 30.0, fxy=(0.64, 0.3), sx=0.40, sy=0.40, label='B9b GP Sasaki', hc=14, duree=48, pousse=1.05)
        D.fx('motes', 48, 'over', n=26, kind='dust', size=1.4, alpha=0.6, wind=(-1.0, 1.5))
        yield 48
        # B9d : TGP : le corps de Darky part en pixels
        gp(DK, 30.0, fxy=(0.5, 0.5), sx=0.52, sy=0.42, label='B9d TGP Darky se defait', hc=10, duree=44, pousse=1.06, parle=False)
        DISS['keys'].append((D.f + 4, 0.34))
        sfx('puissance/electricite/gresillement_01', 0.3, at=DK, dur=1.4, fo=0.5)
        yield 44
        cut('large', 'B9c PL pixels montent', DK.x - 8, 23.0, 5.6, hc=36, duree=74, pousse=1.03)
        cam.to(74, 'io', cy=36.0)
        f_stop = D.f + 34
        DISS['keys'].extend([(D.f + 10, 0.55), (f_stop, 1.0)])
        ecrit['p']['stop'] = f_stop - ecrit['t0']
        sfx('puissance/teleportation/magie_scintille_01', 0.55, at=DK)
        sfx('puissance/teleportation/magie_scintille_03', 0.45, at=DK, f=D.f + 20)
        yield 34
        DISS['glitch'] = 0.0
        yield 40
        # B10 : « Darky a été banni du serveur. » (compteur 7 -> 6) ; la main de Sasaki dans le vide
        show(SA, DK)
        kit.plan_a_deux(D, SA, DK, z=16.0, yeux=0.26, duree=68, pousse=1.04, label='B10 banni')
        ecrit['p']['banni'] = D.f - ecrit['t0']
        S.members_set(mem, 6)
        sfx('tech/notifications/ding_instrument_grave_01', 0.6)
        yield 64
        ecrit['dur'] = D.f - ecrit['t0']
        DISS['on'] = False; DISS['gone'] = True
        # B10b : la main de Sasaki, levée vers le vide où était Darky ; les derniers pixels montent
        show(SA)
        gp(SA, 28.0, fxy=(0.62, 0.35), sx=0.34, sy=0.45, label='B10b main dans le vide', hc=14, duree=56, pousse=1.04,
           parle=False)
        D.fx('motes', 56, 'over', n=18, kind='dust', size=1.2, alpha=0.5, wind=(0.2, 1.2))
        yield 56
        # B10c : Erzo serre les dents (réaction muette)
        show(K)
        kit.gros_plan(D, K, taille=0.95, duree=48, pousse=1.05, label='B10c GP Erzo')
        D.kit['cadre'] = None
        handheld(48, 2.0, 12)
        yield 48
        # B11 : TGP Luna, des larmes (réaction muette ; Luna porte les larmes)
        show(L)
        L.pose('tete_profil_pleure')
        gp(L, 34.0, fxy=(0.5, 0.45), sx=0.40, sy=0.45, label='B11 TGP Luna pleure', hc=12, duree=62, pousse=1.04, parle=False)
        yield 62
        # B12 : GP Sasaki : « …Darky ? »
        show(SA)
        SA.pose('accroupi_main_levee')
        gp(SA, 30.0, fxy=(0.64, 0.3), sx=0.40, sy=0.40, label='B12 GP Sasaki', hc=14, duree=96)
        yield 14
        yield kit.replique(D, 'sasaki', '…Darky ?', voix=vf('voix/sasaki/sasaki_oh_03'), vol=0.7)
        yield 4
        # B13 : il hurle : de face, la tête qui tombe puis le cri ; la caméra recule d'un coup jusqu'au plan large
        SA.face = 1; SA.play('baisse_la_tete_puis_crie', fps=8, loop='once')
        gp(SA, 38.0, fxy=(0.5, 0.24), sx=0.5, sy=0.40, label='B13 cri', hc=16, duree=1, douce=False)
        cam.to(12, 'lin', zmul=1.03)
        yield 12
        D.kit['f_cri'] = D.f
        kit.replique(D, 'sasaki', 'DARKY !!!', pos='cri', voix=vf('voix/combat_femmes/douleur_femme_03'), vol=1.0)
        sfx('voix/combat_femmes/cri_guerriere_03', 0.6, rate=0.9)
        cam.shake(14, 20)
        show(SA, M, L, K)
        cam.to(56, 'out3', zmul=0.105)
        D.fx('ring', 24, 'over', x=SA.x, y=20, r0=6, r1=80, flat=1.0, color=(220, 230, 255), width=2, alpha=0.35)
        yield 66
        # B14 : Metallix rallume son canon : « Suivant. » (vers la scène 13)
        show(M)
        M.pose('vise_au_canon'); M.face = 1
        lrM, lhM = M.sh.lead_point(M.gk, M.faces, M.air)
        bx, by = M.x + lrM + 1.0, M.y + lhM
        kit.gros_plan(D, M, duree=84, pousse=1.06, label='B14 GP Metallix')
        D.fx('orb', 84, 'over', x=bx + 1.5, y=by, r=2.4, scheme='red', alpha=1.0, fadein=36)
        S.eyes(M, 1.0, 84, streak=0.4)
        sfx('puissance/charge/montee_puissance_01', 0.4, f=D.f + 6, dur=1.8, fo=0.3)
        yield 16
        yield kit.replique(D, 'metallix', 'Suivant.')
        yield 14
        D.mark('fin')
        yield D.N

    D.run(main())
    return D


def build():
    D = construire(2400)
    fin = D.marks.get('fin', D.N)
    D = construire(fin)
    F = D.kit['f_note']
    # la note tenue = l'accord de 12 s de « Sad orchestral theme » qui tombe pile au silence d'après l'explosion ; la musique
    # monte avec le cri de Sasaki
    fc = D.kit.get('f_cri', D.N - 90)
    kit.musique(D, MUS, debut_s=12.0 - F / FPS, db=-4.0, fondu_in=0.0, fondu_out=0.8,
                cles=[(0, -80.0), (F - 1, -80.0), (F, -2.0), (fc - 10, -2.0), (fc + 6, 3.0), (D.N, 1.0)])
    return D


if __name__ == '__main__':
    kit.run(build, NOM, fondu=(0, 14), titre='Scène 12 — Darky')
