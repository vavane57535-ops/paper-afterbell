"""s06 « Le revenant » (#0–50) — Metallix « modèle 02 à 50 % » revient ; tout le serveur contre lui ; quarantaine.

  python3 -I scenes2/s06_le_revenant.py          -> out/film2/s06.mp4
  python3 -I scenes2/s06_le_revenant.py build    construction seulement (durée, avertissements)
  python3 -I scenes2/s06_le_revenant.py png [images…]   images de contrôle + planche

Lieux : devant l'école (cratère) -> terrain de sport (C.change_lieu) -> mur de l'école / toute la cour (Evan) -> toit
(C.change_lieu) -> devant l'école (brèche, dôme de quarantaine). Ralentis : #14 (coup au visage), l'interception d'Erzo, #41.
Effets propres à la scène (dôme, barrière de modération, bulle télékinétique, brèche, pastille de rôle) : kinds r_s06_*.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, combat2, decor2
from engine import fx as _fx, fx2 as X2, ui as _ui
from engine.gfx import line_mask_draw, fill_poly, rng
from engine.director import ease
from engine.moves import sgn
from scenes2 import s19_s20_commun as CM

MUSIQUE = 'assets/music/libres/05_bataille_epique/orbital_colossus_space_boss_battle.mp3'
SECTION_B = 40.655                       # début de la section B (dense) du thème de Metallix : calée sur le coup du #14
XM = -600.0                              # où Evan percute le mur de l'école


# ================================================================================================ effets de la scène
@_fx.fx('r_s06_dome')
def _dome(dst, cam, age, dur, seed, p):
    """DÔME DE QUARANTAINE : coupole transparente géante (méridiens + parallèles) qui monte de l'horizon au zénith.
    p : x, y (monde : pied du dôme), prog (0..1, pilotable), couleur, alpha"""
    age = float(age)
    prog = float(X2._kf(p, 'prog', age, 1.0))
    al = float(X2._kf(p, 'alpha', age, 1.0)) * X2._env(age, dur, 0.0, 6.0)
    if al <= 0.01 or prog <= 0.01: return
    Hh, Ww = dst.shape[:2]
    x0, yh = cam.w2s(p.get('x', 0.0), p.get('y', 0.0))
    zx = Ww * 0.5 + (x0 - Ww * 0.5) * 0.22                 # très loin : faible parallaxe
    yb = yh - 0.05 * Hh
    R = Ww * 0.98; Ry = Hh * 1.22
    col = X2._c3(p.get('couleur', 'cyan')); c = tuple(float(v) for v in col)
    al *= 0.86 + 0.14 * math.sin(age * 0.17)
    segs = []
    for i in range(27):                                     # méridiens
        bx = math.cos(math.pi * i / 26.0)
        pts = []
        for k in range(15):
            a = (k / 14.0) * prog * math.pi / 2
            pts.append((zx + R * bx * math.cos(a), yb - Ry * math.sin(a)))
        segs.append(np.array(pts, np.float32))
    t = np.linspace(0.0, math.pi, 41)
    for j in range(1, 10):                                  # parallèles
        e = j / 10.0
        if e > prog: break
        a = e * math.pi / 2
        segs.append(np.stack([zx + R * math.cos(a) * np.cos(t), yb - Ry * math.sin(a) - 0.035 * Hh * math.cos(a) * np.sin(t)], 1).astype(np.float32))
    X2._sglow(dst, zx, yb, R, Hh * 0.55, col, 0.10 * al, p=1.3)
    line_mask_draw(dst, segs, c, width=3.0, alpha=0.34 * al, blur=2.5)
    line_mask_draw(dst, segs, (255, 255, 255), width=1.3, alpha=0.26 * al, blur=0.0)
    if prog < 0.995:                                        # front qui monte
        a = prog * math.pi / 2
        fr = np.stack([zx + R * math.cos(a) * np.cos(t), yb - Ry * math.sin(a) - 0.035 * Hh * math.cos(a) * np.sin(t)], 1).astype(np.float32)
        line_mask_draw(dst, [fr], c, width=9.0, alpha=0.8 * al, blur=7.0)
        line_mask_draw(dst, [fr], (255, 255, 255), width=3.0, alpha=0.9 * al, blur=1.0)


@_fx.fx('r_s06_barriere')
def _barriere(dst, cam, age, dur, seed, p):
    """BARRIÈRE DE MODÉRATION (Chann) : écran d'énergie vertical vu de profil. p : x, y, h, sens (côté bombé), fele 0..1"""
    age = float(age); z = cam.z
    al = X2._env(age, dur, 5.0, 2.0)
    fe = float(X2._kf(p, 'fele', age, 0.0))
    if fe > 0.25: al *= 0.72 + 0.28 * math.sin(age * 2.3)
    if al <= 0.02: return
    x, y, h = p['x'], p.get('y', 0.0), p.get('h', 60.0); s = p.get('sens', 1)
    col = X2._c3(p.get('couleur', 'or')); c = tuple(float(v) for v in col)
    us = np.linspace(0.0, 1.0, 25)
    arc = np.array([cam.w2s(x + s * 7.0 * math.sin(math.pi * u), y + h * u) for u in us], np.float32)
    arc2 = np.array([cam.w2s(x - s * 2.0 + s * 3.5 * math.sin(math.pi * u), y + h * u) for u in us], np.float32)
    sx, sy = cam.w2s(x + s * 3.0, y + h * 0.5)
    X2._sglow(dst, sx, sy, 10.0 * z, h * z * 0.62, col, 0.45 * al, p=1.4)
    line_mask_draw(dst, [arc], c, width=max(2.0, 1.3 * z), alpha=0.85 * al, blur=max(1.5, 0.9 * z))
    line_mask_draw(dst, [arc], (255, 255, 255), width=max(1.2, 0.45 * z), alpha=0.9 * al, blur=0.0)
    line_mask_draw(dst, [arc2], c, width=max(1.0, 0.5 * z), alpha=0.5 * al, blur=1.0)
    segs = []
    for k in range(1, 10):
        u = k / 10.0
        segs.append(np.array([cam.w2s(x + s * 7.0 * math.sin(math.pi * u), y + h * u), cam.w2s(x - s * 2.0 + s * 3.5 * math.sin(math.pi * u), y + h * u)], np.float32))
    line_mask_draw(dst, segs, c, width=max(1.0, 0.4 * z), alpha=0.55 * al, blur=0.0)
    if fe > 0.02:                                           # fêlures
        r = rng(seed * 13 + 5); paths = []
        for i in range(int(2 + 8 * fe)):
            u0 = 0.2 + 0.6 * r.random(); a0 = r.random() * 6.283; ln = h * (0.15 + 0.3 * r.random()) * min(1.0, fe * 1.4)
            p0 = cam.w2s(x + s * 6.0, y + h * u0); p1 = cam.w2s(x + s * 6.0 + math.cos(a0) * ln * 0.3, y + h * u0 + math.sin(a0) * ln)
            paths.append(X2._bolt_path(r, p0, p1, 0.25, 3))
        line_mask_draw(dst, paths, (255, 255, 255), width=max(1.0, 0.35 * z), alpha=min(1.0, 0.5 + fe) * al, blur=0.0)


@_fx.fx('r_s06_bulle')
def _bulle(dst, cam, age, dur, seed, p):
    """BULLE TÉLÉKINÉTIQUE (Ink). p : x, y (centre), r (pilotable), couleur"""
    age = float(age); z = cam.z
    al = X2._env(age, dur, 5.0, 3.0)
    if al <= 0.02: return
    R = float(X2._kf(p, 'r', age, 26.0)) * z * (1 + 0.03 * math.sin(age * 0.6))
    sx, sy = cam.w2s(p['x'], p['y'])
    col = X2._c3(p.get('couleur', 'cyan'))
    X2._sglow(dst, sx, sy, R * 1.25, None, col, 0.30 * al, p=1.2)
    X2._ring_light(dst, sx, sy, R, max(2.0, 0.9 * z), 1.0, col, 1.0 * al)
    a = np.linspace(math.radians(200), math.radians(290), 20)
    arc = np.stack([sx + np.cos(a) * R * 0.8, sy + np.sin(a) * R * 0.8], 1).astype(np.float32)
    line_mask_draw(dst, [arc], (255, 255, 255), width=max(1.5, 0.6 * z), alpha=0.55 * al, blur=1.5)
    for i in range(3):
        t = age * 0.21 + i * 2.094
        X2._sglow(dst, sx + math.cos(t) * R, sy + math.sin(t) * R * 0.35, 2.2 * z, None, (255, 255, 255), 0.8 * al, p=1.4)


@_fx.fx('r_s06_breche')
def _breche(dst, cam, age, dur, seed, p):
    """BRÈCHE vers l'extérieur du serveur : déchirure sombre aux bords vifs. p : x, y, rx, ry, ouv (0..1), couleur"""
    age = float(age); z = cam.z
    o = float(X2._kf(p, 'ouv', age, 1.0))
    if o <= 0.03: return
    sx, sy = cam.w2s(p['x'], p['y'])
    rx = p.get('rx', 15.0) * z * o; ry = p.get('ry', 40.0) * z * (0.3 + 0.7 * o)
    col = X2._c3(p.get('couleur', 'violet')); c = tuple(float(v) for v in col)
    r = rng(seed * 3 + int(age / 2.0))
    n = 40; a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    jit = 1.0 + 0.16 * (r.random(n) - 0.5)
    pts = np.stack([sx + np.cos(a) * rx * jit, sy + np.sin(a) * ry * jit], 1).astype(np.float32)
    X2._sglow(dst, sx, sy, rx * 3.4 + 6, ry * 1.5, col, 0.55, p=1.5)
    fill_poly(dst, pts, (16, 5, 12), 0.96)
    segs = []
    for i in range(8):                                      # lignes de données dans le vide
        v = ((i * 0.37 + age * 0.03) % 1.0) * 2 - 1
        w = math.sqrt(max(0.0, 1 - v * v)) * rx * 0.8
        if w > 2: segs.append(np.array([(sx - w, sy + v * ry * 0.9), (sx - w + 2 * w * (0.25 + 0.6 * ((i * 7) % 5) / 5.0), sy + v * ry * 0.9)], np.float32))
    if segs: line_mask_draw(dst, segs, tuple(float(q) for q in X2._c3('cyan')), width=max(1.0, 0.35 * z), alpha=0.6, blur=0.0)
    clos = np.vstack([pts, pts[:1]])
    line_mask_draw(dst, [clos], c, width=max(2.5, 1.2 * z), alpha=0.9, blur=max(2.0, 1.2 * z))
    line_mask_draw(dst, [clos], (255, 255, 255), width=max(1.2, 0.45 * z), alpha=0.95, blur=0.0)


@_fx.fx('r_s06_role')
def _role(dst, cam, age, dur, seed, p):
    """pastille du RÔLE « PROPRIÉTAIRE » au-dessus de la tête. p : x, y (monde, bas de la pastille), size"""
    age = float(age)
    al = X2._env(age, dur, 6.0, 8.0)
    if al <= 0.02: return
    sx, sy = cam.w2s(p['x'], p['y'])
    gp = min(2.0, max(1.0, cam.z / 12.0))                   # plus grosse en gros plan : toujours lisible
    size = int(round(float(p.get('size', 30.0)) * gp * (1.0 + 0.3 * max(0.0, 1 - age / 5.0))))
    w = size * 2.04 + _ui.text_w('PROPRIÉTAIRE', 'montbold', size); h = size * 1.55
    X2._sglow(dst, sx, sy - h * 0.5, w * 0.75, h * 1.7, X2._c3('or'), 0.35 * al, p=1.6)
    _ui.role_pill(dst, sx - w / 2, sy - h, 'proprietaire', size=size, alpha=al)


# ================================================================================================ la scène
def build(duree=215.0):
    D, S = kit.scene(duree, vue='r2:cour', lumiere='jour')
    F = film2.Film(D, 6)
    M = F.acteur('Metallix', x=0.0, face=-1)
    E = F.acteur('Evan', x=-150, face=1)
    A = F.acteur('Ashura', x=-185, face=1)
    I = F.acteur('Ink', x=-220, face=1)
    L = F.acteur('Luna', x=-252, face=1)
    R = F.acteur('Erzo', x=-286, face=1)
    H = F.acteur('Hanane', x=-318, face=1)
    T = F.acteur('Sasaki', x=-350, face=1)
    Dk = F.acteur('Darky', x=-385, face=1)
    Ch = F.acteur('Chann', x=-418, face=1)
    groupe = [E, A, I, L, R, H, T, Dk, Ch]
    machines_ = []
    for k in range(2):                                       # les machines de Darky (images de sa planche)
        mm = S.add('darky', x=-3000.0 - 80 * k, y=140.0, face=1, name='machine%d' % (k + 1), visible=False)
        mm.raw('r12_1'); machines_.append(mm)
    E.sh.add_anim('boule_tourne', ['r21_5', 'r21_6', 'r21_7', 'r21_8', 'r21_9'], fps=24, loop='loop', ancre='centre')
    E.sh.add_anim('releve_court', ['r56_5', 'r56_6', 'r56_7'], fps=12)
    NEUTRE = {E: 'neutre_profil', A: 'neutre', I: 'neutre', L: 'neutre_bras_croises', R: 'neutre_3_4_calme', H: 'neutre_poings_sur_hanches',
              T: 'neutre_profil', Dk: 'neutre', Ch: 'neutre'}
    GARDE = {E: 'pret_poings', A: 'garde_prete', I: 'pret_au_combat', L: 'en_garde', R: 'neutre_garde_profil', H: 'genoux_flechis',
             T: 'garde_combat', Dk: 'neutre', Ch: 'neutre'}

    def main():
        C = combat2.Combat(D, S, E, M, bornes=(-2500.0, 2500.0))
        for a in (A, I, L, R, H, T, Dk, Ch): C.inscrit(a)
        C.regle(E, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_2', 'crochet_trainee', 'coup_de_poing_fort', 'coup_de_pied_haut',
                              'rafale_de_poings', 'coup_de_pied_arriere'],
                coups_air=['coup_de_poing_2', 'coup_de_pied', 'crochet_trainee'], lanceur='uppercut_pied_montant', smash='coup_en_pique',
                garde=('garde_bloque', 2), touche=('touche_leger', 1), projete=('touche_lourd_assis', 1), a_terre=('projete_en_arriere_au_sol', 9),
                se_releve='releve_court', course='sprint', saut='saute', chute='tombe_bras_ecartes', atterrit='atterrit', boule='boule_tourne',
                derape=('derape', 3), charge='charge_poings_serres', essouffle=('epuise_a_genoux', 2), scheme='blue')
        CM.kit_metallix(C, M); CM.kit_ink(C, I); CM.kit_ashura(C, A)
        C.regle(A, vole=False, scheme='red', coups_sol=['coup_tranchant', 'coup_de_pied_haut', 'chaos_upper', 'coup_de_pied_retourne', 'shadow_slider'])
        C.regle(L, coups_sol=['coup_de_pied_croissant_enflamme'], garde='en_garde', touche=('touche', 0), projete=('projetee_en_arriere', 0),
                a_terre='assise_jambes_tendues', se_releve=False, course='court', atterrit=False, boule=False, derape=('derape', 1),
                rayon=('lance_boule_de_feu', 5), essouffle='en_garde', scheme='fire')
        C.regle(R, coups_sol=['grand_direct', 'direct_rapide_b', 'direct_gauche', 'coup_de_pied_avant', 'grand_direct_b'], lanceur='uppercut_enflamme',
                garde='neutre_garde_profil', touche=('touche', 0), projete=('touche', 1), a_terre='groggy', se_releve=False, course='sprint',
                saut='s_elance_vers_le_haut', chute='chute', atterrit='atterrit', boule=False, derape=('derape', 1), essouffle='assis_epuise',
                scheme='fire')
        C.regle(H, coups_sol=['eclair_du_doigt'], garde='genoux_flechis', touche='touchee', projete='touchee', a_terre='ko_face_contre_terre',
                se_releve=False, course='court', atterrit=False, boule=False, derape='genoux_flechis', essouffle='accroupie', scheme='green',
                vitesse=26.0)
        C.regle(T, garde='garde_combat', touche=('touche_renverse_crie', 0), projete=('projete_et_culbute', 1), a_terre='assis_sonne_blesse',
                se_releve=False, course='court', atterrit=False, boule=False, derape='garde_combat', rayon='trois_quarts_bras_tendu',
                essouffle='epuise_plie_en_deux', scheme='gold')
        C.regle(Dk, garde='neutre', touche=('touche', 0), course='marche_mains_jointes', se_releve=False, atterrit=False, boule=False)
        C.regle(Ch, garde='neutre', touche='touchee', course='court', se_releve=False, atterrit=False, boule=False, scheme='gold')
        C.camera(False)

        # ---------------------------------------------------------------- outils de la scène
        def sfx(nom, vol=0.7, **kw):
            return C.son(nom, vol, **kw)

        def ambiance():                                       # vraie ambiance de la cour, tout du long (vent), oiseaux au début
            k = 0
            while True:
                kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.30, dur=25.0, fi=1.5, fo=1.5)
                if k == 0: kit.sfx(D, 'ambiance/matin/parc_oiseaux_01', 0.32, dur=24.0, fi=1.0, fo=4.0)
                k += 1
                yield 700

        def veille_degats():                                  # chaque lieu (cour, toit, mémoire) garde SES dégâts
            cur = D.bg.get('variant'); store = {}; dern = D.bg.get('r2dg', ())
            while True:
                v = D.bg.get('variant')
                if v != cur:
                    store[cur] = dern; D.bg['r2dg'] = store.get(v, ()); cur = v
                dern = D.bg.get('r2dg', ())
                yield 1

        def coupe_sous_titres():
            for u in D.uis:
                if u.get('kind') == 'subtitle' and u['t0'] <= D.f and (u.get('dur') or 0) > D.f - u['t0']: u['dur'] = max(1, D.f - u['t0'])

        def entre(a, x1, dur=14, retard=0, fin=None):
            """le perso arrive en courant jusqu'à x1 (tâche)"""
            def g():
                if retard: yield int(retard)
                a.visible = True; a.y = 0.0; a.rot = 0.0; a.face = sgn(x1 - a.x) or 1
                C._joue(a, 'run', fps=22, loop='loop', air=False)
                yield from D.move(a, x=x1, dur=dur, e='out')
                if fin: fin()
                else: C._pose(a, 'guard', air=False)
            return S.act(a, g())

        def tir_simple(x, y, couleur='jaune', vit=17.0, r=3.6, pw=1):
            """petit projectile d'énergie (Sasaki, machines de Darky) vers Metallix, sans réaction imposée"""
            e = D.fx('r_boule', 300, 'over', x=x, y=y, r=r, couleur=couleur, sol=None)
            sfx('tir', 0.55, at=x)
            for _ in range(80):
                tx, ty = M.x, M.y + M.mid; dx, dy = tx - x, ty - y; dist = math.hypot(dx, dy)
                if dist <= vit: break
                x += dx / dist * vit; y += dy / dist * vit
                D.fx_set(e, x=x, y=y)
                yield 1
            C.stop([e], 0)
            if M.visible:
                C.effet('choc', x, y, 0.5, 'gold', 0.0); C.effet('etincelles', x, y, 0.5, 'gold', 90.0, spread=360)
                sfx('explosion1', 0.5, at=x); M.jit = 1.6
                decor2.lumiere(D, x, y, '#ffd060', 0.6, 90.0, 5)

        D.go(ambiance(), 'real'); D.go(veille_degats(), 'real')

        # ================================================================ #0 : le cratère, la silhouette, la poussière
        for a in groupe: a.visible = False
        decor2.degat(D, 0.0, 'cratere', 52.0); decor2.degat(D, -56.0, 'fissure', 36.0); decor2.degat(D, 62.0, 'fissure', 30.0)
        M.pose('a_genoux_eteint'); M.mul = (0.30, 0.30, 0.34)
        kit.plan_large(D, 0.0, z=3.7, duree=90, pousse=1.07)
        for k, (dx, ta) in enumerate(((-34, 15), (12, 19), (40, 14), (-10, 23), (24, 17), (-52, 13))):
            D.fx('r_poussiere', 120, 'over', x=float(dx), y=5.0 + 6 * (k % 3), n=11, taille=float(ta), couleur='beton', vitesse=0.45, alpha=0.8, delay=2 * k)
        kit.sfx(D, 'puissance/debris/eboulis_gravats_01', 0.5, fo=0.8); kit.sfx(D, 'puissance/debris/retombee_debris_01', 0.5)
        yield 34
        D.mark('apparition')
        kit.sfx(D, 'puissance/debris/retombee_debris_03', 0.4)
        yield 48
        # ================================================================ #1 : Evan arrive avec le groupe
        kit.plan_large(D, -235.0, z=3.3, duree=80)
        for k, a in enumerate(groupe):
            x1 = a.x; a.warp(x1 - 470.0 - 12 * k, 0.0)
            entre(a, x1, dur=30 + 3 * k, retard=1 + 2 * k, fin=(lambda a=a: a.pose(NEUTRE[a])))
        kit.sfx(D, 'ambiance/pas/course_baskets_beton_01', 0.5, dur=1.6, fo=0.4)
        yield 66
        yield from F.L(2, pose='bras_ballants', cadre='gros')
        yield from F.L(3, pose='surprise_main_tendue', cadre=None)
        yield from F.L(4, pose='choque', cadre='gros')
        yield from F.L(5, cadre='gros')
        yield from F.L(6, cadre='gros')
        # ================================================================ #7 : il relève la tête, ses yeux s'allument
        kit.gros_plan(D, M, taille=0.8)
        yield 8
        M.mul = None; M.play('se_rallume', fps=4, loop='once')
        D.fx('r_lueur', 46, 'over', x=M.x - 3, y=M.y + 21, r=24.0, couleur='rouge', intensite=[(0, 0.0), (5, 1.0), (46, 0.3)], sol=False)
        try: S.eyes(M, 1.0, dur=10)
        except Exception: pass
        kit.sfx(D, 'tech/machines/gros_interrupteur_industriel_01', 0.7); kit.sfx(D, 'tech/servos/mecanisme_robot_04', 0.6)
        D.mark('yeux')
        yield 20
        M.play('se_releve', fps=8, loop='once')
        kit.sfx(D, 'tech/servos/mecanisme_robot_05', 0.6)
        yield 14
        M.pose('idle')
        kit.sfx(D, 'tech/scan/scanner_rapide_01', 0.45, dur=1.5, fo=0.4)
        yield from F.L(8, pose='scan', cadre=None)
        for a in groupe: a.pose(GARDE[a])
        yield from F.L(9, cadre='gros')
        yield from F.L(10, cadre='gros')
        kit.gros_plan(D, M)                                            # #11 : il incline la tête
        M.pose('menace'); kit.sfx(D, 'tech/servos/mecanisme_robot_01', 0.6)
        yield 20
        D.glitch(3); kit.sfx(D, 'tech/bips/bip_appareil_01', 0.5)
        yield from F.L(12, cadre=None)
        M.pose('idle')
        # ================================================================ #13–14 : « Du quoi ? » — le coup au visage
        E.pose('neutre_profil')
        kit.plan_a_deux(D, E, M)
        n = F.bg(13)
        yield int(n * 0.5)
        C.camera(True); C.sujets(E, M, meneur=M); C.rig.zmin = 3.4
        yield from C.teleport(M, devant=E)
        coupe_sous_titres()                                            # il n'a pas fini sa phrase
        yield from C.frappe(M, E, 'coup_de_poing_fort', pw=5, ralenti='fort!', reaction='aucune', recup=2)

        def vol_mur():                                                 # Evan traverse la cour et percute le mur de l'école
            C._joue(E, 'air', air=True); E.face = 1
            E.trail_n = 4; E.trail_alpha = 0.4; E.trail_step = 1
            C.effet('vent', 0, 0, 0.8, 'white', 180.0, dur=20); sfx('whoosh3', 0.7, at=E)
            x0, y0 = E.x, E.y
            for i in range(1, 21):
                u = i / 20.0
                E.x = x0 + (XM - x0) * u; E.y = y0 + (50.0 - y0) * u + 30.0 * u * (1 - u); E.d = 535.0 * u ** 1.25
                yield 1
            E.trail_n = 0
            decor2.degat(D, XM, 'mur', 34.0, y=52.0); decor2.choc(D, XM, 52.0, 1.0, profondeur=540.0)
            C.effet('choc', XM, 52.0, 1.2, 'white', 180.0, d=530.0); C.effet('debris', XM, 50.0, 1.3, d=528.0)
            C.effet('poussiere', XM, 42.0, 1.3, d=526.0); C.effet('poussiere', XM, 8.0, 1.0, d=520.0)
            sfx('mur', 1.0, at=XM, coup=4); sfx('debris', 0.8, at=XM); sfx('puissance/verre/verre_fracas_01', 0.6, at=XM)
            sfx('puissance/debris/effondrement_beton_02', 0.6, at=XM, dur=2.6, fo=0.9)
            C.rig.coup(-1.0, 0.0, 1.0)
            yield 2
            E.visible = False
        tv = S.act(E, vol_mur()); C.rig.meneur = E
        yield 5
        F.bg(15, pose='crie_bras_leve', pos='cri')
        yield from D.join(tv)
        yield 14
        # ================================================================ #16 : Ashura — tout est analysé et contré
        C.sujets(A, M, meneur=A); C.rig.coupe()
        M.look(A); C._pose(M, 'guard')
        yield from C.ruee(A, M, 'shadow_slider', pw=2, res='block', pousse=64.0)
        yield from C.frappe(A, M, 'coup_tranchant', pw=1, res='block', vite=1.5, recup=1, pousse=54.0)
        yield from C.frappe(A, M, 'coup_de_pied_haut', pw=2, res='block', vite=1.5, recup=1, pousse=54.0)
        yield from C.teleport(A, derriere=M)
        yield from C.frappe(A, M, 'coup_tranchant', pw=2, res='block', vite=1.4, recup=1, pousse=10.0)
        yield from C.esquive(M, A, 'chaos_upper', sens='arriere')
        yield from C.contre(M, A, 'coup_de_pied', pw=2, reaction=dict(kind='recul', dist=24, dur=7, poussiere=True))
        yield from C.combo(M, A, coups=['coup_de_poing', 'coup_de_pied_haut'], pw=1, pw_fin=2, fin='recul')
        # ---- LIEU 2 : le terrain de sport (Ashura traverse la cour)
        yield from C.change_lieu(M, A, None, coup='coup_de_poing_fort', x=610.0, vx=34.0, fin='sol')
        yield from C.attendre(A, maxi=80)
        yield from C.teleport(M, devant=A)
        yield from C.frappe(M, A, 'coup_de_pied_haut', pw=3, reaction=dict(kind='sol', glisse=34.0, releve=False))
        yield 8
        # ================================================================ #17 : Ink arrache le sol
        xm = M.x
        I.warp(xm - 640.0, 60.0); I.visible = True
        C.sujets(I, M, meneur=I)
        yield from CM.vol(C, I, xm - 250.0, 0.0, dur=11, face=M)
        M.look(I); C._pose(M, 'guard')
        I.pose('pleine_puissance'); sfx('puissance/teleportation/magie_resonance_01', 0.5, at=I, dur=2.6, fo=0.8)
        sfx('grondement', 0.5, at=I, dur=1.6, fi=0.2, fo=0.5)

        def bloc(k, x, retard):
            e = D.fx('r_debris', 900, 'over', x=x, y=1.0, n=3, force=0.0, g=0.0, matiere='beton', taille=6.0 + (k % 2))
            g_ = D.fx('r_lueur', 900, 'over', x=x, y=1.0, r=12.0, couleur='cyan', intensite=0.55, sol=False)
            decor2.degat(D, x, 'fissure', 24.0); C.effet('poussiere', x, 0.0, 0.6, sens=0); sfx('craque', 0.6, at=x)
            y = 1.0; h = 34.0 + 10.0 * (k % 2)
            for i in range(1, 15):
                y = h * ease(i / 14.0, 'out'); D.fx_set(e, y=y); D.fx_set(g_, y=y)
                yield 1
            yield int(retard)
            sfx('whoosh2', 0.5, at=x)
            for _ in range(60):
                tx, ty = M.x, M.y + M.mid; dx, dy = tx - x, ty - y; dist = math.hypot(dx, dy)
                if dist <= 15.0: break
                x += dx / dist * 15.0; y += dy / dist * 15.0
                D.fx_set(e, x=x, y=y); D.fx_set(g_, x=x, y=y)
                yield 1
            C.stop([e, g_], 0)
            C.effet('debris', x, y, 0.8); C.effet('choc', x, y, 0.6, 'white', 0.0); C.effet('poussiere', x, y, 0.7, sens=0)
            sfx('debris', 0.7, at=x); sfx('combat/sol/impact_pierre_0%d' % (1 + k % 5), 0.7, at=x)
            M.jit = 1.6
        tb = [D.go(bloc(k, I.x + 46.0 + 38.0 * k, 3 + 4 * k), 'fx') for k in range(4)]
        yield 17
        I.pose('main_tendue_aura')
        # Metallix traverse les débris et fonce sur lui
        C.sujets(I, M, meneur=M)
        S.act(M, C._fonce(M, I, vitesse=8.5, ecart=70.0))
        R.warp(I.x - 420.0, 0.0); R.visible = True; R.face = 1
        k = 0
        while M.x - I.x > 150.0 and k < 40:
            k += 1
            yield 1
        # ================================================================ #18–19 : Erzo intercepte
        C.sujets(R, M, meneur=R)
        yield from C.ruee(R, M, 'grand_direct', pw=4, ralenti='leger', reaction=dict(kind='recul', dist=90, dur=12, poussiere=True))
        M.trail_n = 0
        decor2.choc(D, M.x, 20.0, 0.75, rayon=1700.0)                 # les fenêtres de l'école tremblent
        D.go(CM.vol(C, I, I.x - 300.0, 64.0, dur=12), 'act')          # Ink se dégage
        F.bg(19, pos='cri')
        yield from C.frappe(R, M, 'direct_rapide_b', pw=2, res='block', vite=1.2, recup=1)
        yield from C.frappe(R, M, 'direct_gauche', pw=3, res='block', vite=1.3, recup=1)
        yield from C.frappe(R, M, 'grand_direct', pw=3, res='block', recup=1, pousse=0.0)
        # ================================================================ #20–21 : il attrape son bras et le projette sur Darky
        R.pose('grand_direct', 2); M.pose('tend_la_main'); sfx('garde_l', 0.8, at=M); R.jit = 2.0
        d = 1 if M.x > R.x else -1
        Dk.warp(M.x + d * 560.0, 0.0); entre(Dk, M.x + d * 300.0, dur=10, fin=lambda: Dk.pose('surprise_main_tendue'))
        I.visible = False
        yield 11

        def jete():
            C._libere(R); C._libere(M)
            M.face = d; M.play('coup_de_poing_ruee', loop='once'); sfx('whoosh3', 0.7, at=M)
            R.face = -d; C._joue(R, 'air', air=True); R.trail_n = 4; R.trail_alpha = 0.4; R.trail_step = 1
            yield from D.move(R, x=Dk.x - d * 18.0, y=0.0, dur=13, e='lin', arc=30.0)
            hx = Dk.x - d * 8.0
            C.effet('choc', hx, 22.0, 1.0, 'white', 0.0 if d > 0 else 180.0); sfx('coup3', 0.9, at=hx, coup=3); sfx('chute', 0.8, at=hx)
            C.rig.coup(d, 0.0, 0.7); decor2.choc(D, hx, 20.0, 0.5)
            Dk.face = -d; Dk.play('projete', fps=8, loop='once')
            xa, xb = R.x, Dk.x
            for i in range(1, 11):
                u = ease(i / 10.0, 'out3'); R.x = xa + d * 46.0 * u; Dk.x = xb + d * 64.0 * u
                if i % 3 == 0: C.effet('poussiere', Dk.x, 0.0, 0.4, sens=-d)
                yield 1
            R.trail_n = 0; R.y = 0.0; C._pose(R, 'down', air=False); Dk.y = 0.0; Dk.pose('a_terre')
            C._pose(M, 'guard')
        C.sujets(R, M, meneur=R)
        tj = D.go(jete(), 'act')
        yield from D.join(tj)
        C.sujets(Dk, R, meneur=Dk)
        n = F.bg(21, pose='assis_bras_ecartes', pos='cri', apres='assis_par_terre')
        yield 26
        # ================================================================ #22 : Sasaki tire, Hanane frappe par-derrière, Luna : cercle de flammes
        xm = M.x; g = -d                                               # g : côté de Sasaki / Chann / Luna (à l'opposé de Darky)
        T.warp(xm + g * 640.0, 0.0); Ch.warp(xm + g * 720.0, 0.0); L.warp(xm + g * 580.0, 0.0); H.warp(xm - g * 640.0, 0.0)
        entre(T, xm + g * 300.0, 12); entre(Ch, xm + g * 368.0, 14, 2); L.d = -16.0; entre(L, xm + g * 178.0, 12, 4)
        entre(H, xm + d * 160.0, 10)

        def ashura_degage():                                           # il se relève et laisse la place à Hanane
            yield from C._releve(A)
            A.face = d; C._joue(A, 'run', fps=22, loop='loop', air=False)
            yield from D.move(A, x=xm + d * 262.0, dur=9, e='out')
            A.look(M); C._pose(A, 'guard', air=False)
        S.act(A, ashura_degage())
        C.sujets(T, M, meneur=M); M.look(T)
        yield 15
        H.pose('genoux_flechis')
        D.fx('r_eclair', 40, 'over', attach=H, off=(0.0, H.mid), r=20.0, n=4, couleur='vert')
        sfx('puissance/electricite/gresillement_01', 0.5, at=H, dur=1.2, fo=0.3)
        yield from C.boules(T, M, n=4, pw=1, scheme='gold', intervalle=4)
        C.sujets(H, M, meneur=H)
        yield from C.ruee(H, M, 'eclair_du_doigt', pw=3, reaction=dict(kind='recul', dist=16, dur=6))
        D.fx('r_eclair', 14, 'over', x=M.x, y=M.y + M.mid, r=28.0, n=5, couleur='vert')
        sfx('eclair', 0.9, at=M); sfx('puissance/electricite/decharge_tesla_01', 0.8, at=M)
        decor2.lumiere(D, M.x, M.y + M.mid, '#60ff80', 0.9, 150.0, 8)
        D.go(C.recule(H, 46.0, 8), 'act')
        C.sujets(M, L, meneur=M)
        L.look(M); L.play('balayage_de_feu_circulaire', loop='once')
        sfx('puissance/feu/moulinet_flammes_01', 0.7, at=L)
        yield 11
        feux = []
        for k in range(10):
            th = 2 * math.pi * k / 10.0; dd = 15.0 * math.sin(th)
            p = dict(x=M.x + 46.0 * math.cos(th), y=0.0, l=7.0, h=21.0 + 6 * (k % 2), fumee=False, fadein=4.0, delay=k)
            if abs(dd) > 0.5: p['d'] = dd
            feux.append(D.fx('r_feu', 900, 'under' if dd > 0 else 'over', **p))
        CM.garde_fx(feux)
        sfx('puissance/feu/tornade_feu_01', 0.55, at=M, dur=3.4, fo=0.8)
        C._pose(M, 'guard'); M.look(T)
        yield 14
        # ================================================================ #23–24 : immobile, ses yeux brillent
        M.pose('idle'); C._pose(L, 'guard')
        D.fx('r_lueur', 24, 'over', x=M.x, y=M.y + 27.0, r=16.0, couleur='rouge', intensite=[(0, 0.0), (6, 0.9), (24, 0.5)], sol=False)
        kit.sfx(D, 'tech/scan/scanner_rapide_01', 0.4, dur=1.2, fo=0.3)
        yield 12
        C.camera(False)
        yield from F.L(24, pose='scan', cadre='gros', pause=4)
        # ================================================================ #25 : il se libère, coup de coude sur Hanane, fonce vers Sasaki
        C.camera(True, coupe=True); C.sujets(M, H, meneur=M)
        C.effet('onde', M.x, M.y + M.mid, 1.3, 'red'); C.effet('onde', M.x, 0.0, 1.0, sol=True)
        sfx('souffle', 0.9, at=M); sfx('onde', 0.8, at=M); sfx('puissance/feu/gresillement_extinction_01', 0.6, at=M)
        for e in feux: e['keep'] = False
        C.stop(feux, 4)
        L.d = -16.0; S.act(L, C._r_recul(L, g, 62.0, 10, poussiere=True))
        yield 4
        yield from C.frappe(M, H, 'coup_de_poing_ruee', pw=4, reaction=dict(kind='envol', vx=34.0, fin='sol', releve=False))
        # ================================================================ #26–27 : la barrière de modération de Chann
        C.sujets(M, T, meneur=M)
        bx = T.x - g * 58.0
        Ch.look(M); Ch.play('ordonne_pointe', loop='once')
        barr = D.fx('r_s06_barriere', 900, 'over', x=bx, y=0.0, h=64.0, couleur='or', sens=-g, fele=0.0); barr['keep'] = True
        sfx('puissance/teleportation/magie_scintille_02', 0.7, at=bx)
        M.face = g; C._joue(M, 'run', fps=26, loop='loop', air=False); M.trail_n = 4; M.trail_alpha = 0.4; M.trail_step = 1
        sfx('dash', 0.6, at=M)
        k = 0
        while (M.x - (bx - g * 44.0)) * (-g) > 0.5 and k < 40:
            M.x += g * min(15.0, abs(M.x - (bx - g * 44.0)))
            if k % 3 == 1: C.effet('poussiere', M.x, 0.0, 0.25, sens=-g)
            k += 1
            yield 1
        M.trail_n = 0
        M.pose('coup_de_poing', 3)                                     # le poing contre l'écran : il RALENTIT
        lr = M.sh.lead_point(M.gk, M.faces, M.air)[0]
        M.x = bx - g * (8.0 + lr)
        sfx('garde_l', 0.9, at=bx); sfx('tech/glitch/champ_electromagnetique_01', 0.6, at=bx, dur=1.7, fo=0.3)
        for i in range(46):
            u = i / 45.0
            D.fx_set(barr, fele=u)
            M.x += g * 0.16; M.jit = 0.8 + 1.2 * u; C.rig.trem = 0.25 + 0.5 * u
            if i % 4 == 0: C.effet('etincelles', bx - g * 7.0, 27.0 + 5.0 * math.sin(i * 1.3), 0.45 + 0.4 * u, 'gold', 0.0 if g < 0 else 180.0)
            if i in (14, 30): sfx('puissance/verre/glace_craque_0%d' % (1 if i == 14 else 2), 0.8, at=bx)
            yield 1
        C.rig.trem = 0.0
        barr['keep'] = False; C.stop([barr], 0)
        D.fx('r_debris', 50, 'over', x=bx, y=30.0, n=18, force=6.5, matiere='metal', sol=0.0, taille=2.3)
        C.effet('choc', bx, 30.0, 1.3, 'gold', 0.0 if g > 0 else 180.0); C.effet('onde', bx, 30.0, 1.0, 'gold')
        sfx('puissance/verre/verre_fracas_01', 0.9, at=bx); D.flash(3, alpha=0.45); C.rig.coup(g, 0.0, 0.9)
        F.bg(27, pose='choc', pos='cri', apres='peur_mains_visage')
        yield from C.projection(M, T, 'coup_de_pied', pw=4, ralenti=None, vx=38.0, fin='sol', releve=False)
        yield 22
        C.sujets(M, Ch, meneur=M); M.look(Ch); M.pose('menace')
        yield 22
        # ================================================================ #28–29 : Evan se relève — le rôle de propriétaire, l'aura bleue
        C.camera(False)
        xs = M.x                                                      # là où est Metallix sur le terrain de sport
        L.d = 0.0; L.warp(xs - g * 430.0, 0.0); L.face = g; C._pose(L, 'guard')
        Ch.pose('peur_mains_visage')
        E.d = 0.0; E.rot = 0.0; E.warp(XM + 48.0, 0.0); E.face = 1; E.visible = True; C._pose(E, 'essouffle', air=False)
        kit.gros_plan(D, E, tete=0.2, taille=0.95)
        D.fx('r_poussiere', 70, 'over', x=E.x - 14.0, y=26.0, n=8, taille=9.0, couleur='beton', vitesse=0.5, alpha=0.5)
        kit.sfx(D, 'puissance/debris/retombee_debris_02', 0.5)
        yield 20
        E.play('se_releve_genou', fps=11, loop='once')
        yield 32
        E.pose('charge_poings')
        pill = D.fx('r_s06_role', 170, 'over', attach=E, off=(0.0, E.sh.stand_h + 2.2), size=30.0); pill['keep'] = True
        aur = C.aura(E, 'blue', dur=330, niveau=1.1); CM.garde_fx(aur)
        kit.sfx(D, 'tech/notifications/ding_instrument_grave_01', 0.7); sfx('aura', 0.5, at=E, dur=3.2, fo=1.2)
        decor2.lumiere(D, E.x, 18.0, '#2a8cff', 0.8, 120.0, 30)
        yield 12
        yield from F.L(29, cadre=None)
        # ================================================================ #30–31 : il traverse toute la cour ; tous ses coups sont bloqués
        Ch.warp(xs + g * 520.0, 0.0)                                   # Chann s'est mise à l'abri
        C.camera(True, coupe=True); C.sujets(E, M, meneur=E)
        M.look(E); C._pose(M, 'guard')
        sfx('puissance/grondements/passage_rapide_01', 0.6, at=E, dur=1.2, fo=0.4)

        def contourne(a, v):                                           # passe dans son dos (derrière lui, en profondeur)
            C._libere(a); dd = sgn(v.x - a.x) or 1
            a.face = dd; C._joue(a, 'run', fps=28, loop='loop', air=False)
            a.trail_n = 5; a.trail_alpha = 0.5; a.trail_step = 1; sfx('dash', 0.5, at=a)
            x0 = a.x; x1 = v.x + dd * 46.0
            for i in range(1, 7):
                u = i / 6.0; a.x = x0 + (x1 - x0) * u; a.d = 22.0 * math.sin(math.pi * u)
                yield 1
            a.d = 0.0; a.trail_n = 0; a.look(v); C._pose(a, 'guard')
        yield from C.ruee(E, M, 'coup_de_pied_haut', pw=3, res='block')
        yield from C.frappe(E, M, 'coup_de_poing_2', pw=2, res='block', vite=1.4, recup=1, pousse=6.0)
        yield from contourne(E, M)
        yield from C.frappe(E, M, 'crochet_trainee', pw=2, res='block', vite=1.4, recup=1, pousse=6.0)
        yield from C.esquive(M, E, 'coup_de_pied', sens='arriere')
        F.bg(31, pos='cri')
        yield from C.saut(E, x=M.x + 42.0 * sgn(M.x - E.x), h=46.0, dur=9, boule=True)
        yield from C.frappe(E, M, 'coup_de_poing_fort', pw=3, res='block', recup=1)
        yield from C.esquive(M, E, 'coup_de_pied_arriere', sens='dos')
        yield from C.rafale(E, M, dur=30)
        yield from contourne(E, M)
        yield from C.frappe(E, M, 'rafale_de_poings', pw=2, res='block', vite=1.3, recup=2, pousse=5.0)
        for e in aur: e['keep'] = False
        pill['keep'] = False
        C.stop(aur, 8); C.stop([pill], 6)
        # ---- LIEU 3 : le toit de l'école (#32)
        yield from C.change_lieu(M, E, 'cour', lumiere='jour', etat='toit', coup='uppercut', x=0.0, vx=22.0, fin='sol')
        for a in (A, I, L, R, H, T, Dk, Ch): a.visible = False
        yield from C.attendre(E, maxi=90)                               # il essaie de se relever…
        yield from C.teleport(M, au_dessus=E, ecart=76.0)
        yield from C.frappe(M, E, 'coup_de_pied_plongeant', pw=4, reaction=dict(kind='sol', glisse=6.0, releve=False))
        C._crash(E.x, 0.9)
        yield from C.retombe(M)
        yield from C.attendre(E, maxi=30)
        M.warp(E.x, 4.5); M.look(E.x + E.face); M.pose('idle')        # un pied sur son torse
        sfx('tech/pas_robot/robot_ecrase_sol_01', 0.7, at=M)
        E.jit = 1.4
        yield 10
        # ================================================================ #33 : « Propriétaire du serveur identifié. »
        C.camera(False)
        kit.plan_a_deux(D, M, E, z=13.0)                               # on voit le pied sur le torse
        try: S.scan(54, target=E, who='evan', lock_at=8, tint=0.5)
        except Exception as ex: kit.avertir(D, 'vue scanner abandonnée : %s' % ex)
        kit.sfx(D, 'tech/scan/scanner_rapide_01', 0.45, dur=1.6, fo=0.4)
        yield from F.L(33, pose='scan', cadre=None, pause=4)
        # ================================================================ #34 : il charge une attaque dans sa main
        C.camera(True, coupe=True); C.sujets(E, M, meneur=M)
        M.pose('tend_la_main')
        hx, hy = C._bouche(M)
        boule = D.fx('r_boule', 90, 'over', x=hx, y=hy, r=[(0, 1.5), (36, 8.5)], couleur='rouge', eclairs=2, aspire=10, sol=None)
        sfx('charge', 0.8, at=M, dur=1.5, fo=0.3)
        for i in range(34):
            C.rig.trem = 0.2 + 0.6 * i / 33.0; E.jit = 0.8
            if i % 8 == 0: decor2.lumiere(D, hx, hy, '#ff3020', 0.7, 110.0, 9)
            yield 1
        C.rig.trem = 0.0
        # ================================================================ #35–36 : Ink le repousse par télékinésie
        sd = -M.face
        I.warp(M.x + sd * 430.0, 80.0); I.visible = True
        C.sujets(I, M, meneur=M)
        yield from CM.vol(C, I, M.x + sd * 150.0, 36.0, dur=7, face=M)
        C.stop([boule], 1)
        yield from CM.tk_lance(C, I, M, vx=40.0, vy=7.0, fin='sol', pw=4)
        yield from CM.vol(C, I, I.x - sd * 36.0, 0.0, dur=5, face=E)
        C.sujets(I, E, meneur=I)
        S.act(E, C._releve(E))
        n = F.bg(36, pose='crie', pos='cri')
        yield 34
        # ---- LIEU 4 : retour devant l'école (#37) : Metallix retombe dans la cour
        decor2.pose(D, 'cour', lumiere='jour', etat='normal'); C.bornes = (-2500.0, 2500.0); C.sol = 0.0
        for a in (E, I): a.visible = False
        C._libere(M); M.visible = True; M.rot = 0.0; M.warp(-560.0, 96.0)
        S.act(M, C._r_envol(M, 1, vx=24.0, vy=1.0, fin='pieds'))
        C.sujets(M, meneur=M); C.rig.resync(True); C.rig.zmin = 3.0
        yield from C.attendre(M, maxi=100)
        xm = M.x
        # ================================================================ #37 : l'assaut coordonné
        A.d = 0.0; A.warp(xm - 520.0, 0.0); A.visible = True; C._pose(A, 'guard')
        L.d = 0.0; L.warp(xm - 620.0, 0.0); T.warp(xm - 700.0, 0.0); Dk.warp(xm - 780.0, 0.0); H.warp(xm + 580.0, 0.0); Ch.warp(xm + 690.0, 0.0)
        entre(L, xm - 215.0, 14); entre(T, xm - 300.0, 16, 3); entre(Dk, xm - 385.0, 22, 4, fin=lambda: Dk.pose('pointe_du_doigt'))
        entre(H, xm + 160.0, 12, 2); entre(Ch, xm + 292.0, 16, 10)
        C.sujets(M, L, H, meneur=M)
        yield from C.teleport(A, derriere=M)                           # Ashura apparaît derrière lui
        yield from C.frappe(A, M, 'coup_de_pied_retourne', pw=3, reaction=dict(kind='recul', dist=26, dur=8, poussiere=True))
        yield from C.teleport(A, x=M.x - 66.0, y=0.0); A.d = 22.0; A.look(M)

        def concentre(dur=26):                                         # Luna et Hanane concentrent leurs attaques au même endroit
            C._libere(L); C._libere(H); L.look(M); H.look(M)
            L.pose('lance_boule_de_feu', 5); H.pose('eclair_du_doigt', 1)
            lx, ly = C._bouche(L); ex, ey = C._bouche(H)
            tx, ty = M.x, M.y + M.mid
            jet = D.fx('r_feu', dur + 4, 'over', mode='jet', x=lx, y=ly, dir=math.degrees(math.atan2(ty - ly, tx - lx)),
                       l=max(20.0, math.hypot(tx - lx, ty - ly) - 6.0), largeur=15.0, pousse=5.0)
            arc = D.fx('r_eclair', dur + 2, 'over', x=ex, y=ey, x2=tx, y2=ty, couleur='vert', epaisseur=0.6)
            sfx('puissance/feu/souffle_flamme_06', 0.7, at=L, dur=dur / 30.0 + 0.3, fo=0.3); sfx('puissance/feu/jet_de_flammes_01', 0.8, at=L)
            sfx('puissance/electricite/arc_continu_01', 0.6, at=H, dur=dur / 30.0 + 0.2, fo=0.2); sfx('eclair', 0.8, at=H)
            for i in range(int(dur)):
                tx, ty = M.x, M.y + M.mid
                D.fx_set(jet, dir=math.degrees(math.atan2(ty - ly, tx - lx)), l=max(20.0, math.hypot(tx - lx, ty - ly) - 6.0))
                D.fx_set(arc, x2=tx + 3.0, y2=ty)
                M.jit = 1.4
                if i % 3 == 0: C.effet('etincelles', tx, ty, 0.5, 'fire' if i % 2 else 'green', 90.0, spread=300)
                if i % 6 == 0: decor2.lumiere(D, tx, ty, '#ffb060', 0.7, 140.0, 8)
                yield 1
            C._pose(L, 'guard'); C._pose(H, 'guard')
        C._libere(M); C._pose(M, 'guard')
        yield from concentre(26)
        # Erzo frappe le sol
        R.d = 0.0; R.warp(xm + 540.0, 0.0); R.visible = True
        yield from C.saut(R, x=M.x + 82.0, h=66.0, dur=14, atterrit=False)
        R.y = 0.0; R.look(M); R.play('reception_lourde_poings_au_sol', loop='once')
        C._crash(R.x - 14.0, 1.1); decor2.degat(D, (R.x + M.x) / 2, 'fissure', 46.0); decor2.choc(D, R.x, 0.0, 0.8, rayon=900.0)
        C._libere(M); C._pose_touche(M, R); S.act(M, C._r_haut(M, sgn(M.x - R.x) or -1, hauteur=24.0, dx=10.0, montee=5, flotte=4))
        yield 10
        R.d = 22.0
        # Sasaki tire, les machines de Darky aussi
        def machines():
            for k, (mm, ox, oy) in enumerate(((machines_[0], -135.0, 74.0), (machines_[1], -62.0, 98.0))):
                mm.warp(xm - 560.0 - 70.0 * k, 160.0); mm.visible = True; mm.face = 1
                D.go(D.move(mm, x=xm + ox, y=oy, dur=16, e='out'), 'act')
            sfx('tech/propulseurs/reacteur_vaisseau_grave_01', 0.6, at=xm - 200.0)
            yield 18
            for s in range(3):
                for mm in machines_:
                    D.go(tir_simple(mm.x + 24.0, mm.y + 11.0, 'jaune'), 'fx')
                    yield 5
        tmach = D.go(machines(), 'act')
        yield from C.attendre(M, maxi=50)
        T.look(M); C._pose(T, 'rayon')
        yield from C.boules(T, M, n=3, pw=1, scheme='gold', intervalle=4)
        # ================================================================ #38–39 : Chann ouvre une brèche
        C.sujets(M, Ch, meneur=M)
        bx, by = xm + 238.0, 34.0
        Ch.look(M); Ch.play('ordonne_pointe', loop='once')
        br = D.fx('r_s06_breche', 100000, 'under', x=bx, y=by, rx=15.0, ry=40.0, ouv=0.0, couleur='violet'); br['keep'] = True
        sfx('puissance/teleportation/magie_resonance_02', 0.6, at=bx, dur=5.0, fo=1.2); sfx('puissance/vent/aspiration_01', 0.5, at=bx, dur=4.5, fo=1.0)
        for i in range(1, 19):
            D.fx_set(br, ouv=ease(i / 18.0, 'out'))
            if i == 10: F.bg(39, pose='pointe', pos='cri')
            yield 1
        yield 8
        # ================================================================ #40 : la bulle d'Ink, le Chaos Control d'Ashura
        I.warp(xm - 580.0, 96.0); I.visible = True
        C.sujets(M, Ch, I, meneur=M)
        yield from CM.vol(C, I, M.x - 122.0, 54.0, dur=8, face=M)
        I.pose('levitation_aura')
        C._libere(M); C._pose(M, 'air', air=True)
        bul = D.fx('r_s06_bulle', 100000, 'over', attach=M, off=(0.0, M.mid), r=[(0, 6.0), (10, 27.0)], couleur='cyan'); bul['keep'] = True
        CM.tk_onde(C, I, M, 0.9); sfx('puissance/teleportation/magie_scintille_07', 0.6, at=M, dur=3.0, fo=1.0)
        y0 = M.y
        for i in range(1, 13):
            M.y = y0 + (34.0 - y0) * ease(i / 12.0, 'out'); M.jit = 0.8
            yield 1
        A.d = 0.0; A.look(M); A.pose('claquement_doigts_pret')
        yield 5
        A.pose('pointe_du_doigt')                                      # Chaos Control très court : il se fige
        D.flash(3, alpha=0.5); C.effet('onde', M.x, M.y + M.mid, 1.0, 'red')
        D.fx('r_eclair', 60, 'over', attach=M, off=(0.0, M.mid), r=30.0, n=4, couleur='chaos')
        sfx('puissance/teleportation/magie_scintille_03', 0.8, at=M); sfx('tp_in', 0.8, at=M)
        yield 8
        # ================================================================ #41 : tous concentrent leurs attaques — à travers la brèche
        E.d = 0.0; E.rot = 0.0; E.warp(xm - 720.0, 0.0); entre(E, xm - 340.0, 12)
        tc = D.go(concentre(34), 'act')
        for k in range(3): D.go(tir_simple(T.x + 12.0, 20.0, 'or', r=4.0), 'fx');
        for k in range(3):
            D.go(CM.tir(C, A, M, 'lance', depart=(A.x + 6.0, A.y + 30.0), ctrl=(A.x + 20.0, 96.0 + 10 * k), dur=8, pw=1, reaction='aucune',
                        attente=3 + 7 * k), 'act')
        for mm in machines_: D.go(tir_simple(mm.x + 24.0, mm.y + 11.0, 'jaune'), 'fx')
        yield 14
        R.d = 0.0
        yield from C.frappe(R, M, 'uppercut_enflamme', pw=3, reaction='aucune', glisse=40.0)
        D.go(C.retombe(R), 'act')
        yield from D.join(tc)

        def ejecte():
            k = 0
            while M.x < bx - 26.0 and k < 400:
                k += 1
                yield 1
            M.visible = False; S.halt(M); M.trail_n = 0
            D.mark('ejection'); D.flash(4, alpha=0.7)
            C.effet('onde', bx, by, 1.3, 'purple'); C.effet('etincelles', bx, by, 1.0, 'purple', 180.0, spread=200)
            sfx('puissance/teleportation/teleport_envol_01', 0.9, at=bx); sfx('puissance/vent/aspiration_02', 0.8, at=bx); sfx('explosion2', 0.6, at=bx)
            C.rig.coup(1.0, 0.0, 0.9)
        tej = D.go(ejecte(), 'act')
        C.sujets(E, M, meneur=E)
        yield from C.homing(E, M, n=2, pw=3, ralenti_fin='fort!', fin=dict(kind='envol', vx=48.0, vy=1.5, g=0.1, fin='sol', releve=False))
        bul['keep'] = False; C.stop([bul], 2)
        C.effet('etincelles', M.x, M.y + M.mid, 0.9, 'cyan', 90.0, spread=360)
        yield from D.join(tej)
        D.go(C.retombe(E), 'act')
        # ================================================================ #42 : « FERMEZ TOUT ! »
        C.sujets(E, Ch, meneur=Ch)
        F.bg(42, pose='choc', pos='cri', apres='neutre')
        yield 12
        for i in range(1, 19):
            D.fx_set(br, ouv=1.0 - ease(i / 18.0, 'in'))
            yield 1
        br['keep'] = False; C.stop([br], 0)
        C.effet('onde', bx, by, 0.8, 'purple'); sfx('tech/machines/gros_interrupteur_industriel_02', 0.8, at=bx)
        for mm in machines_: D.go(D.move(mm, x=mm.x - 500.0, y=190.0, dur=22, e='in'), 'act')
        I.pose('levitation_calme')
        yield 26
        # ================================================================ #43–44 : Evan active la quarantaine
        C.camera(False)
        c0 = E.x
        E.y = 0.0; E.rot = 0.0; E.face = 1; C._libere(E)
        ligne = [Dk, T, H, L, E, I, A, R, Ch]
        FIN = {Dk: 'bras_ballants', T: 'epuise_plie_en_deux', H: 'accroupie', L: 'en_garde', I: 'genou_a_terre', A: 'blesse_debout',
               R: 'assis_epuise', Ch: 'neutre'}
        for k, a in enumerate(ligne):
            if a is E: continue
            C._libere(a); a.d = 0.0; a.rot = 0.0; a.trail_n = 0; a.visible = True
            a.warp(c0 + (k - 4) * 44.0, 0.0); a.face = 1 if k < 4 else -1; a.pose(FIN[a]); a.air = False
        for mm in machines_: mm.visible = False
        E.pose('poing_leve')
        kit.gros_plan(D, E, tete=0.2, taille=0.95)
        pill = D.fx('r_s06_role', 60, 'over', attach=E, off=(0.0, E.sh.stand_h + 2.2), size=30.0); pill['keep'] = True
        kit.sfx(D, 'tech/notifications/ding_instrument_grave_01', 0.7); kit.sfx(D, 'tech/machines/gros_interrupteur_industriel_03', 0.8)
        yield 34
        kit.plan_large(D, c0, z=3.6, duree=220, pousse=0.94)
        dome = D.fx('r_s06_dome', 100000, 'under', x=c0, y=0.0, prog=[(0, 0.0), (72, 1.0)], couleur='cyan'); dome['keep'] = True
        kit.sfx(D, 'puissance/charge/descente_puissance_01', 0.7); kit.sfx(D, 'tech/glitch/champ_electromagnetique_02', 0.45, dur=6.0, fi=0.5, fo=2.0)
        kit.sfx(D, 'puissance/grondements/grondement_sol_01', 0.5, dur=3.0, fi=0.3, fo=1.0)
        decor2.choc(D, c0, 0.0, 0.4, rayon=1500.0)
        yield 46
        yield F.carte(44, style='alerte', pos='haut')
        C.fin()
        # ================================================================ #45 : le silence, tous épuisés
        C._pose(E, 'essouffle', air=False)
        kit.plan_groupe(D, *ligne, duree=160)
        kit.sfx(D, 'voix/generique/essoufflement_homme_01', 0.35, dur=4.0, fi=0.3, fo=1.0)
        kit.sfx(D, 'ambiance/matin/parc_oiseaux_01', 0.22, dur=20.0, fi=2.0, fo=4.0)
        yield 70
        yield from F.L(46, cadre='gros')
        yield from F.L(47, cadre='gros')
        yield from F.L(48, pose='neutre_3_4_calme', cadre='gros')
        yield from F.L(49, cadre='gros')
        # ================================================================ #50 : Evan regarde ses mains — mini-flashback
        E.pose('tete_baissee')
        kit.gros_plan(D, E, taille=0.95)
        yield 44
        dome['keep'] = False; D.stop_fx(dome, 0)
        ex0 = E.x
        for a in ligne:
            if a is not E: a.visible = False
        M.visible = True; M.rot = 0.0; M.y = 0.0; M.d = 0.0; M.mul = None
        tableaux = (
            lambda: (M.warp(ex0 + 27.0, 0.0), M.look(E), M.pose('coup_de_poing_fort', 0), C._pose(E, 'hurt', air=False)),
            lambda: (M.warp(ex0 + 30.0, 0.0), M.look(E), C._pose(M, 'guard'), E.pose('coup_de_poing', 2)),
            lambda: (M.warp(ex0, 4.5), M.pose('idle'), C._pose(E, 'down', air=False)),
        )
        for k, pose_t in enumerate(tableaux):
            D.flash(4, alpha=0.9)
            if k == 0: decor2.pose(D, 'memoire', lumiere='noir')
            E.face = 1; pose_t()
            kit.plan_a_deux(D, E, M, z=9.0, duree=30, pousse=1.06)
            kit.sfx(D, 'ambiance/coeur/battement_coeur_unique_01', 0.9); sfx('coup%d' % (3 + k % 2), 0.5)
            yield 27
        D.flash(5, alpha=0.9)
        decor2.pose(D, 'cour', lumiere='jour', etat='normal')
        M.visible = False
        for a in ligne: a.visible = True
        E.warp(ex0, 0.0); E.face = 1; E.pose('abattu')
        dome = D.fx('r_s06_dome', 100000, 'under', x=c0, y=0.0, prog=1.0, couleur='cyan'); dome['keep'] = True
        kit.gros_plan(D, E, taille=0.95, duree=90, pousse=1.05)
        yield 62
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    # ---- musique : le thème de Metallix, à partir de son apparition ; la section B tombe sur le coup du #14
    mk = D.marks
    c14 = next((v for k, v in mk.items() if k.startswith('contact_metallix2_coup_de_poing_fort')), 900)
    app = mk.get('apparition', 34); yeux = mk.get('yeux', app + 300); ej = mk.get('ejection', D.N - 400)
    debut = max(0.0, min(SECTION_B - c14 / 30.0, 144.0 - ej / 30.0))
    cles = sorted({0: -60.0, max(1, app - 1): -60.0, app + 50: -15.0, max(app + 51, yeux - 4): -15.0, yeux + 8: -10.0,
                   max(yeux + 9, c14 - 16): -10.0, c14: -3.0, ej + 16: -3.0, ej + 110: -60.0, D.N: -60.0}.items())
    kit.musique(D, MUSIQUE, debut_s=debut, db=0.0, fondu_in=0.0, fondu_out=1.0, cles=cles)
    D.kit['s06'] = dict(c14=c14, apparition=app, yeux=yeux, ejection=ej, fin=mk.get('fin'), debut_musique=round(debut, 2),
                        marques={k: v for k, v in mk.items() if not k.startswith('contact_') and not k.startswith('clash_')})
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(215.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s06 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 26) / 30.0)
    print('  [s06] repères (images) :', D.kit['s06'])
    return D


if __name__ == '__main__':
    film2.run(build_juste, 's06', workers=2, fondu=(10, 36))
