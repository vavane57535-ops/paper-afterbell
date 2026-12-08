"""s16 « La deuxième intrusion » (#0–42) — Metallix perce la quarantaine ; combat 4 : Erzo, Luna, Hanane, Darky, Sasaki
(+ Chann à distance, depuis la salle de réunion) contre Metallix ; Itsu, désactivé, capte ses signaux ; le tir de Sasaki
dans le noyau ; « HORS SERVICE. » ; les applaudissements de Chronox.

  python3 -I scenes2/s16_deuxieme_intrusion.py          -> out/film2/s16.mp4
  python3 -I scenes2/s16_deuxieme_intrusion.py build    construction seulement (durée, avertissements)
  python3 -I scenes2/s16_deuxieme_intrusion.py png [images…]   images de contrôle + planche

Lieux : salle de réunion (alarme rouge brève) -> extérieur, la main traverse la quarantaine -> cour devant l'école
(échange d'ouverture, plaques d'Erzo, flammes de Luna) -> terrain de sport (C.change_lieu) pour tout le reste ; montage
parallèle salle / terrain (#17–25). Ralentis : l'éclair d'Hanane (#13) et le tir décisif de Sasaki (#31), c'est tout.
Effets propres à la scène : écran holographique, canon de Sasaki, visée, dalles soulevées, poutre métallique, cage des
permissions (kinds r_s16_*) ; dôme, barrière et brèche repris de s06.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, combat2, decor2
from engine import fx as _fx, fx2 as X2
from engine.gfx import line_mask_draw, fill_poly, rng
from engine.director import ease
from engine.moves import sgn
from scenes2 import s19_s20_commun as CM
from scenes2 import s06_le_revenant as _S06          # enregistre r_s06_dome / r_s06_barriere / r_s06_breche  # noqa: F401

MUSIQUE = 'assets/music/libres/05_bataille_epique/arclight.mp3'
FORT = 24.0                               # début de la partie forte d'Arclight (s) : calé sur le début du combat
XT = 1250.0                               # terrain de sport (x 900..1500)
LAMPES = (-2400.0, -1920.0, -1440.0, -960.0, -480.0, 480.0, 960.0, 1440.0, 1920.0, 2400.0)   # lampadaires (d = 262)


# ================================================================================================ effets de la scène
def _cc(c):
    return tuple(float(v) for v in X2._c3(c))


@_fx.fx('r_s16_ecran')
def _ecran(dst, cam, age, dur, seed, p):
    """ÉCRAN HOLOGRAPHIQUE (poste de Chann, écran interne d'Itsu) : panneau translucide, lignes de données qui défilent,
    forme d'onde, barre d'analyse. p : x, y (centre), w, h, couleur, prog (None = pas de barre), alpha"""
    age = float(age); z = cam.z
    al = float(X2._kf(p, 'alpha', age, 1.0)) * X2._env(age, dur, 6.0, 5.0) * (0.9 + 0.1 * math.sin(age * 1.7))
    if al <= 0.02: return
    x, y = float(p['x']), float(p['y']); w, h = float(p.get('w', 26.0)), float(p.get('h', 16.0))
    col = X2._c3(p.get('couleur', 'cyan')); c = tuple(float(v) for v in col)
    x0, y0 = cam.w2s(x - w / 2, y + h / 2); x1, y1 = cam.w2s(x + w / 2, y - h / 2)
    rect = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32)
    X2._sglow(dst, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.75, (y1 - y0) * 0.9, col, 0.20 * al, p=1.4)
    fill_poly(dst, rect, c, 0.16 * al, additive=True)
    line_mask_draw(dst, [np.vstack([rect, rect[:1]])], c, width=max(1.5, 0.32 * z), alpha=0.85 * al, blur=1.0)
    segs = []
    vit = float(p.get('defile', 1.0))
    for i in range(7):
        v = (i / 7.0 + age * 0.012 * vit) % 1.0
        yy = y0 + (y1 - y0) * (0.12 + 0.62 * v)
        ln = 0.25 + 0.6 * ((i * 37 + int(age * 0.05 * vit + i)) % 7) / 7.0
        segs.append(np.array([(x0 + (x1 - x0) * 0.07, yy), (x0 + (x1 - x0) * (0.07 + 0.5 * ln), yy)], np.float32))
    line_mask_draw(dst, segs, c, width=max(1.0, 0.2 * z), alpha=0.75 * al, blur=0.0)
    t = np.linspace(0.0, 1.0, 26)
    amp = float(p.get('onde', 1.0))
    wy = (y0 + y1) / 2 - (y1 - y0) * 0.1 + (y1 - y0) * 0.2 * amp * np.sin(t * 13 + age * 0.4) * (0.5 + 0.5 * np.sin(t * 3 + age * 0.13))
    wx = x0 + (x1 - x0) * (0.66 + 0.28 * t)
    line_mask_draw(dst, [np.stack([wx, wy], 1).astype(np.float32)], (255, 255, 255), width=max(1.0, 0.2 * z), alpha=0.65 * al, blur=0.0)
    if p.get('prog') is not None:
        pr = max(0.0, min(1.0, float(X2._kf(p, 'prog', age, 0.0))))
        by = y0 + (y1 - y0) * 0.88
        line_mask_draw(dst, [np.array([(x0 + (x1 - x0) * 0.07, by), (x1 - (x1 - x0) * 0.07, by)], np.float32)], c,
                       width=max(1.5, 0.45 * z), alpha=0.3 * al, blur=0.0)
        if pr > 0.01:
            line_mask_draw(dst, [np.array([(x0 + (x1 - x0) * 0.07, by), (x0 + (x1 - x0) * (0.07 + 0.86 * pr), by)], np.float32)],
                           (255, 255, 255), width=max(1.5, 0.45 * z), alpha=0.9 * al, blur=0.5)


@_fx.fx('r_s16_canon')
def _canon(dst, cam, age, dur, seed, p):
    """CANON DE SASAKI tenu au poing : tube d'acier à bague dorée, lueur de charge à la bouche.
    p : x, y (main), ang (degrés, 0 = droite), long, larg, charge 0..1, alpha"""
    z = cam.z
    al = float(p.get('alpha', 1.0))
    if al <= 0.02: return
    x, y = float(p['x']), float(p['y']); a = math.radians(float(p.get('ang', 0.0)))
    Lc, Wc = float(p.get('long', 12.0)), float(p.get('larg', 4.4))
    ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux

    def P(u, v):
        return cam.w2s(x + ux * u + nx * v, y + uy * u + ny * v)
    corps = np.array([P(-3.5, -Wc / 2), P(Lc * 0.62, -Wc / 2), P(Lc * 0.62, Wc / 2), P(-3.5, Wc / 2)], np.float32)
    bout = np.array([P(Lc * 0.6, -Wc * 0.36), P(Lc, -Wc * 0.36), P(Lc, Wc * 0.36), P(Lc * 0.6, Wc * 0.36)], np.float32)
    bague = np.array([P(Lc * 0.2, -Wc / 2), P(Lc * 0.33, -Wc / 2), P(Lc * 0.33, Wc / 2), P(Lc * 0.2, Wc / 2)], np.float32)
    fill_poly(dst, corps, (78, 84, 96), al)
    fill_poly(dst, bout, (56, 60, 68), al)
    fill_poly(dst, bague, _cc('or'), al)
    line_mask_draw(dst, [np.array([P(-3.0, Wc * 0.28), P(Lc * 0.98, Wc * 0.22)], np.float32)], (205, 214, 228),
                   width=max(1.0, 0.25 * z), alpha=0.65 * al, blur=0.0, additive=False)
    for poly in (corps, bout):
        line_mask_draw(dst, [np.vstack([poly, poly[:1]])], (18, 18, 22), width=max(1.0, 0.24 * z), alpha=0.85 * al, blur=0.0,
                       additive=False)
    ch = float(p.get('charge', 0.0))
    if ch > 0.01:
        mx, my = P(Lc + 0.6, 0.0)
        col = X2._c3(p.get('couleur', 'or'))
        X2._sglow(dst, mx, my, (2.5 + 4.5 * ch) * z, None, col, 0.95 * ch * al, p=1.4)
        X2._sglow(dst, mx, my, (1.0 + 1.6 * ch) * z, None, (255, 255, 255), 0.95 * ch * al, p=1.2)


@_fx.fx('r_s16_visee')
def _visee(dst, cam, age, dur, seed, p):
    """LIGNE DE VISÉE (laser rouge) de la bouche du canon jusqu'au point visé. p : x, y, x2, y2, couleur"""
    age = float(age)
    al = X2._env(age, dur, 4.0, 3.0) * float(X2._kf(p, 'alpha', age, 1.0)) * (0.75 + 0.25 * math.sin(age * 1.3))
    if al <= 0.02: return
    x0, y0 = cam.w2s(p['x'], p['y']); x1, y1 = cam.w2s(p['x2'], p['y2'])
    col = X2._c3(p.get('couleur', 'rouge')); c = tuple(float(v) for v in col)
    seg = np.array([(x0, y0), (x1, y1)], np.float32)
    line_mask_draw(dst, [seg], c, width=max(2.0, 0.5 * cam.z), alpha=0.45 * al, blur=2.0)
    line_mask_draw(dst, [seg], (255, 255, 255), width=1.2, alpha=0.45 * al, blur=0.0)
    X2._sglow(dst, x1, y1, 4.0 * cam.z, None, col, 0.85 * al, p=1.5)
    X2._sglow(dst, x1, y1, 1.4 * cam.z, None, (255, 255, 255), 0.7 * al, p=1.3)


@_fx.fx('r_s16_dalle')
def _dalle(dst, cam, age, dur, seed, p):
    """DALLE DU SOL soulevée par Erzo : plaque de béton déchiquetée qui sort du sol. p : x, w, h, prog 0..1, incl (degrés)"""
    age = float(age); z = cam.z
    pr = float(X2._kf(p, 'prog', age, 1.0))
    al = float(X2._kf(p, 'alpha', age, 1.0)) * X2._env(age, dur, 0.0, 3.0)
    if pr <= 0.01 or al <= 0.02: return
    x = float(p['x']); w = float(p.get('w', 22.0)); h = float(p.get('h', 26.0)) * pr
    inc = math.radians(float(p.get('incl', 0.0))); ci, si = math.cos(inc), math.sin(inc)
    r = rng(seed * 7 + 3)
    n = 6
    top = [(-w / 2 + w * i / (n - 1), h * (0.84 + 0.16 * r.random())) for i in range(n)]
    ep = 4.0

    def tr(u, v):
        return cam.w2s(x + u * ci - v * si, u * si + v * ci)
    face = np.array([tr(-w / 2, -2.0)] + [tr(u, v) for u, v in top] + [tr(w / 2, -2.0)], np.float32)
    cote = np.array([tr(w / 2, -2.0), tr(w / 2, top[-1][1]), tr(w / 2 + ep * 0.8, top[-1][1] + ep * 0.5), tr(w / 2 + ep * 0.8, ep * 0.3)], np.float32)
    dessus = np.array([tr(u, v) for u, v in top] + [tr(u + ep * 0.8, v + ep * 0.5) for u, v in reversed(top)], np.float32)
    fill_poly(dst, cote, (80, 88, 96), al)
    fill_poly(dst, dessus, (160, 168, 176), al)
    fill_poly(dst, face, (118, 128, 138), al)
    fill_poly(dst, np.array([tr(-w / 2, -2.0), tr(w / 2, -2.0), tr(w / 2, h * 0.3), tr(-w / 2, h * 0.3)], np.float32), (70, 76, 84), 0.45 * al)
    fis = []
    for k in range(3):
        u0 = -w / 2 + w * (0.2 + 0.3 * k); pts = [tr(u0, h * 0.8)]
        for j in range(1, 4):
            pts.append(tr(u0 + (r.random() - 0.5) * w * 0.25, h * (0.8 - 0.22 * j)))
        fis.append(np.array(pts, np.float32))
    line_mask_draw(dst, fis, (40, 44, 50), width=max(1.0, 0.22 * z), alpha=0.7 * al, blur=0.0, additive=False)
    line_mask_draw(dst, [np.vstack([face, face[:1]]), dessus], (28, 30, 36), width=max(1.0, 0.28 * z), alpha=0.8 * al, blur=0.0,
                   additive=False)


@_fx.fx('r_s16_poutre')
def _poutre(dst, cam, age, dur, seed, p):
    """POUTRE MÉTALLIQUE en treillis (structure d'un bâtiment voisin). p : x, y (centre), ang (degrés), longueur, largeur, alpha"""
    age = float(age); z = cam.z
    al = float(X2._kf(p, 'alpha', age, 1.0)) * X2._env(age, dur, 0.0, 4.0)
    if al <= 0.02: return
    x, y = float(p['x']), float(p['y']); a = math.radians(float(p.get('ang', 0.0)))
    Lg, Wd = float(p.get('longueur', 68.0)), float(p.get('largeur', 8.0))
    ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux

    def P(u, v):
        return cam.w2s(x + ux * u + nx * v, y + uy * u + ny * v)
    rails = [np.array([P(-Lg / 2, s * Wd / 2), P(Lg / 2, s * Wd / 2)], np.float32) for s in (-1, 1)]
    nseg = max(2, int(Lg / Wd))
    treillis = []
    for i in range(nseg + 1):
        u0 = -Lg / 2 + Lg * i / nseg
        treillis.append(np.array([P(u0, -Wd / 2), P(u0, Wd / 2)], np.float32))
        if i < nseg:
            u1 = -Lg / 2 + Lg * (i + 1) / nseg; s = 1 if i % 2 == 0 else -1
            treillis.append(np.array([P(u0, -s * Wd / 2), P(u1, s * Wd / 2)], np.float32))
    line_mask_draw(dst, treillis, (22, 24, 28), width=max(1.6, 0.75 * z), alpha=al, blur=0.0, additive=False)
    line_mask_draw(dst, treillis, (64, 74, 88), width=max(1.0, 0.42 * z), alpha=al, blur=0.0, additive=False)
    line_mask_draw(dst, rails, (22, 24, 28), width=max(2.4, 1.5 * z), alpha=al, blur=0.0, additive=False)
    line_mask_draw(dst, rails, (70, 82, 98), width=max(1.6, 1.0 * z), alpha=al, blur=0.0, additive=False)
    line_mask_draw(dst, rails, (150, 162, 178), width=max(1.0, 0.3 * z), alpha=0.7 * al, blur=0.0, additive=False)


@_fx.fx('r_s16_perm')
def _perm(dst, cam, age, dur, seed, p):
    """CAGE DES PERMISSIONS (Chann) : anneaux dorés en tirets qui se resserrent et tournent, barreaux, petit cadenas.
    p : x, y (centre du torse), r, h, prog 0..1 (fermeture), couleur, alpha"""
    age = float(age); z = cam.z
    al = X2._env(age, dur, 4.0, 4.0) * float(X2._kf(p, 'alpha', age, 1.0))
    pr = float(X2._kf(p, 'prog', age, 1.0))
    if al <= 0.02 or pr <= 0.01: return
    sx, sy = cam.w2s(p['x'], p['y'])
    R = float(p.get('r', 24.0)) * z * (1.9 - 0.9 * pr)
    hh = float(p.get('h', 22.0)) * z
    col = X2._c3(p.get('couleur', 'or')); c = tuple(float(v) for v in col)
    a_ = al * min(1.0, pr * 1.5)
    X2._sglow(dst, sx, sy, R * 1.1, hh * 1.3, col, 0.16 * a_, p=1.4)
    rings = []
    for k, yy in enumerate((-0.85, 0.0, 0.85)):
        ph = age * (0.07 if k % 2 == 0 else -0.09) + k
        for j in range(6):
            tt = np.linspace(ph + j * math.pi / 3, ph + j * math.pi / 3 + math.pi / 4.2, 10)
            rings.append(np.stack([sx + np.cos(tt) * R, sy + yy * hh + np.sin(tt) * R * 0.26], 1).astype(np.float32))
    line_mask_draw(dst, rings, c, width=max(2.0, 0.7 * z), alpha=0.9 * a_, blur=max(1.0, 0.5 * z))
    line_mask_draw(dst, rings, (255, 255, 255), width=max(1.0, 0.25 * z), alpha=0.7 * a_, blur=0.0)
    bars = []
    for j in range(8):
        th = age * 0.035 + j * math.pi / 4
        if math.sin(th) < -0.2: continue
        bx = sx + math.cos(th) * R; dy = math.sin(th) * R * 0.26
        bars.append(np.array([(bx, sy - 0.85 * hh + dy), (bx, sy + 0.85 * hh + dy)], np.float32))
    if bars: line_mask_draw(dst, bars, c, width=max(1.2, 0.35 * z), alpha=0.55 * a_, blur=0.5)
    lx, ly = sx, sy - hh * 1.45
    s_ = max(5.0, 2.2 * z)
    corps = np.array([(lx - s_, ly), (lx + s_, ly), (lx + s_, ly + 1.4 * s_), (lx - s_, ly + 1.4 * s_)], np.float32)
    fill_poly(dst, corps, c, 0.85 * a_, additive=True)
    ta = np.linspace(math.pi, 2 * math.pi, 14)
    anse = np.stack([lx + np.cos(ta) * s_ * 0.65, ly + np.sin(ta) * s_ * 0.95], 1).astype(np.float32)
    line_mask_draw(dst, [anse], c, width=max(1.5, 0.5 * z), alpha=0.9 * a_, blur=0.5)


# ================================================================================================ la scène
def build(duree=120.0):
    D, S = kit.scene(duree, vue='r2:reunion', lumiere='int_soir')
    F = film2.Film(D, 16)
    M = F.acteur('Metallix', x=60.0, face=-1)
    R = F.acteur('Erzo', x=-110.0, face=1)
    L = F.acteur('Luna', x=232.0, face=-1)
    H = F.acteur('Hanane', x=276.0, face=-1)
    T = F.acteur('Sasaki', x=-180.0, face=1)
    Dk = F.acteur('Darky', x=-228.0, face=1)
    X = F.acteur('Chronox', x=960.0, face=1)
    Ch = F.acteur('Chann', x=-470.0, face=-1)
    It = F.acteur('Itsu', x=560.0, face=-1)
    machines_ = []
    for k in range(3):                                       # les machines de Darky (images de sa planche)
        mm = S.add('darky', x=-3000.0 - 80 * k, y=140.0, face=1, name='machine%d' % (k + 1), visible=False)
        mm.raw('r12_1'); machines_.append(mm)
    P = S.add('darky', x=0.0, y=0.0, face=1, name='cible_camera', visible=False)     # cible invisible de la caméra (#31)
    M.sh.add_anim('cri_court', ['r21_1', 'r21_2', 'r21_3'], fps=10)                    # r21_0 (yeux éteints) écarté
    R.sh.add_anim('releve_erzo', ['r14_6', 'r11_23', 'r11_24', 'r11_25', 'r11_26', 'r11_27'], fps=12)
    L.sh.add_anim('releve_luna', ['r21_13', 'r25_7'], fps=8)
    T.sh.add_anim('baisse_canon', ['r25_12', 'r25_7', 'r25_6', 'r0_0'], fps=9)
    COUR = [M, R, L, H, T, Dk] + machines_
    etat = dict(alarme=0.0, canon=0.0, tilt=0.0, charge=0.0, orbite=False)

    def main():
        C = combat2.Combat(D, S, R, M, bornes=(-2500.0, 2500.0))
        for a in (L, H, T, Dk): C.inscrit(a)
        CM.kit_metallix(C, M)
        C.regle(M, a_terre='a_genoux', projete=('projete', 0), se_releve='se_releve')      # ko_assis a les yeux éteints : pas avant #33
        C.regle(R, coups_sol=['direct_gauche', 'grand_direct', 'direct_rapide_b', 'grand_direct_b', 'coup_de_pied_avant', 'uppercut_enflamme'],
                coups_air=['uppercut_tournoyant', 'grand_direct_b', 'direct_rapide_b'], lanceur='uppercut_enflamme', smash='grand_direct_b',
                scheme='fire', vitesse=18.0, garde='neutre_garde_profil', touche=('touche', 0), projete='touche', a_terre=('tombe_assis_sonne', 4),
                se_releve='releve_erzo', course='sprint', saut='bond_poing_leve', chute='chute', atterrit='atterrit', boule=('bond_poing_leve', 1),
                derape=('derape', 2), charge=('poings_entrechoques', 2), essouffle='assis_epuise')
        C.regle(L, coups_sol=['coup_de_pied_croissant_enflamme', 'balayage_et_pied_tournoyant_enflamme'], coups_air=['coup_de_pied_croissant_enflamme'],
                lanceur='coup_de_pied_croissant_enflamme', smash='coup_de_pied_croissant_enflamme', scheme='fire', vitesse=19.0, garde='en_garde',
                touche=('touche', 0), projete='projetee_en_arriere', a_terre=('a_plat_ventre', 2), se_releve='releve_luna', course='sprint',
                saut=('projetee_en_arriere', 0), chute=('projetee_en_arriere', 1), atterrit=('idle', 0), boule=('projetee_en_arriere', 0),
                derape=('derape', 1), charge=('flammes_dans_les_mains_3_4', 3), rayon=('lance_boule_de_feu', 5), essouffle='en_garde')
        C.regle(H, coups_sol=['eclair_du_doigt', 'attaque_en_boule'], coups_air=['attaque_en_boule'], garde='genoux_flechis', touche='touchee',
                projete='touchee', a_terre='ko_face_contre_terre', se_releve=False, course='court', saut='saut_ressort', boule='boule',
                derape='genoux_flechis', essouffle='accroupie', scheme='green', vitesse=26.0)
        C.regle(T, garde='garde_combat', touche=('touche_renverse_crie', 0), projete=('projete_et_culbute', 1), a_terre='assis_sonne_blesse',
                se_releve=False, course='court', atterrit=False, boule=False, derape='garde_combat', rayon=('main_tendue_devant_lui', 5),
                essouffle='epuise_plie_en_deux', scheme='gold')
        C.regle(Dk, garde='neutre', touche=('touche', 0), course='court', se_releve=False, atterrit=False, boule=False)
        C.camera(False)
        C.rig.zmin = 3.2

        # ---------------------------------------------------------------- outils de la scène
        def sfx(nom, vol=0.7, **kw):
            return C.son(nom, vol, **kw)

        def veille_degats():                                  # la cour garde SES dégâts pendant les plans dans la salle
            cur = D.bg.get('variant'); store = {}; dern = D.bg.get('r2dg', ())
            while True:
                v = D.bg.get('variant')
                if v != cur:
                    store[cur] = dern; D.bg['r2dg'] = store.get(v, ()); cur = v
                dern = D.bg.get('r2dg', ())
                yield 1

        def pulse_alarme():                                   # lumière d'alarme : pulsation rouge, seulement dans la salle
            va = decor2.variante('reunion', 'int_alarme'); amp = 0.0; k = 0
            while True:
                amp += (etat['alarme'] - amp) * 0.07
                v = str(D.bg.get('variant', ''))
                if v.startswith('r2.reunion') and amp > 0.01:
                    b = dict(D.bg); b['mix'] = (va, max(0.0, amp * (0.40 + 0.34 * math.sin(k * 2 * math.pi / 26.0)))); D.bg = b
                elif D.bg.get('mix'):
                    b = dict(D.bg); b.pop('mix', None); D.bg = b
                k += 1
                yield 1

        canon = D.fx('r_s16_canon', 100000, 'over', x=0.0, y=0.0, ang=0.0, alpha=0.0, long=12.0, larg=4.4, charge=0.0)
        canon['keep'] = True

        def suit_canon():                                     # le canon de Sasaki suit sa main quand il vise
            a = 0.0
            while True:
                vise = T.visible and etat['canon'] > 0 and T.gk in ('r25_12', 'r25_13', 'r25_14', 'r25_15', 'r25_16', 'r25_17', 'r25_7')
                a += ((etat['canon'] if vise else 0.0) - a) * 0.4
                if a > 0.01:
                    hx, hy = C._bouche(T)
                    ang = (0.0 if T.face > 0 else 180.0) - T.face * etat['tilt']
                    D.fx_set(canon, x=hx - T.face * 5.0, y=hy - 0.5, ang=ang, alpha=a, charge=etat['charge'])
                elif canon['p'].get('alpha', 0.0) != 0.0:
                    D.fx_set(canon, alpha=0.0)
                yield 1

        def bouche_canon():
            hx, hy = C._bouche(T)
            return hx - T.face * 5.0 + T.face * 12.6, hy - 0.5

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

        def vole_vers(a, x1, y1, dur=16, retard=0, fin=None):
            """Sasaki arrive en volant (queues en hélice) et se pose"""
            def g():
                if retard: yield int(retard)
                a.visible = True; a.rot = 0.0; a.face = sgn(x1 - a.x) or 1
                a.play('vol_en_avant', fps=18, loop='loop'); a.air = True
                sfx('whoosh2', 0.4, at=a)
                yield from D.move(a, x=x1, y=y1 + 18.0, dur=dur, e='out')
                a.play('se_pose', fps=12, loop='once')
                yield from D.move(a, y=y1, dur=5, e='in')
                a.air = False
                if fin: fin()
                else: C._pose(a, 'guard', air=False)
            return S.act(a, g())

        def projectile(x, y, x1, y1, couleur='or', vit=16.0, r=3.6, d0=0.0, d1=0.0, sol=None, cible=None, haut=0.0):
            """projectile d'énergie de (x, y) vers (x1, y1) (ou vers un acteur `cible`, qu'il suit) ; d0 -> d1 : il file en profondeur.
            -> renvoie (x, y) d'arrivée (générateur : `pos = yield from projectile(…)`)"""
            p = dict(x=x, y=y, r=r, couleur=couleur, sol=sol)
            if d0 or d1: p['d'] = d0
            e = D.fx('r_boule', 400, 'over', **p)
            x0, y0 = x, y
            dist0 = max(1.0, math.hypot(x1 - x, y1 - y)); n = max(2, int(dist0 / vit)); i = 0
            while True:
                if cible is not None:
                    x1, y1 = cible.x, cible.y + cible.mid
                    dx, dy = x1 - x, y1 - y; dist = math.hypot(dx, dy)
                    if dist <= vit: x, y = x1, y1; break
                    x += dx / dist * vit; y += dy / dist * vit
                else:
                    i += 1; u = i / n
                    x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u + haut * 4 * u * (1 - u)
                    k = dict(x=x, y=y)
                    if d0 or d1: k['d'] = d0 + (d1 - d0) * u
                    D.fx_set(e, **k)
                    if i >= n: break
                    yield 1
                    continue
                D.fx_set(e, x=x, y=y)
                yield 1
            C.stop([e], 0)
            return x, y

        def tir_machine(mm):
            """petit tir d'une machine de Darky sur Metallix (gêne, sans réaction imposée)"""
            x0, y0 = mm.x + mm.face * 22.0, mm.y + 10.0
            sfx('tir', 0.45, at=x0)
            x, y = yield from projectile(x0, y0, 0.0, 0.0, couleur='jaune', vit=17.0, r=3.0, cible=M)
            if M.visible:
                C.effet('choc', x, y, 0.45, 'gold', 0.0); C.effet('etincelles', x, y, 0.45, 'gold', 90.0, spread=360)
                sfx('explosion1', 0.4, at=x); M.jit = 1.4
                decor2.lumiere(D, x, y, '#ffd060', 0.5, 80.0, 4)

        reunion_fx = []
        memo = {}

        def vers_reunion(lum='int_soir'):
            C.camera(False)
            if not memo:
                for a in COUR + [X]:
                    memo[a] = a.visible; a.visible = False
            decor2.pose(D, 'reunion', lumiere=lum)
            Ch.visible = True; It.visible = True
            kit.sfx(D, 'tech/machines/ventilateur_ordinateur_01', 0.16, dur=5.0, fi=0.3, fo=0.8)

        def vers_cour():
            Ch.visible = False; It.visible = False
            for e in reunion_fx:
                e['keep'] = False; D.stop_fx(e, 0)
            del reunion_fx[:]
            decor2.pose(D, 'cour', lumiere='crepuscule')
            for a, v in memo.items(): a.visible = v
            memo.clear()
            kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.18, dur=9.0, fi=0.6, fo=1.2)

        def ecran(x, y, w, h, couleur, **kw):
            e = D.fx('r_s16_ecran', 100000, 'over', x=x, y=y, w=w, h=h, couleur=couleur, **kw); e['keep'] = True
            reunion_fx.append(e)
            return e

        D.go(veille_degats(), 'real'); D.go(pulse_alarme(), 'fx'); D.go(suit_canon(), 'act')

        # ================================================================ #0–2 : la salle de réunion, les alarmes
        for a in COUR + [X]: a.visible = False
        Ch.pose('neutre'); It.pose('eteint_profil')
        hc_ch = kit.hauteur_debout(Ch)
        ecr = ecran(Ch.x - 48.0, hc_ch * 0.85, 26.0, 16.0, 'cyan')
        kit.plan_large(D, -400.0, z=4.4, duree=80)
        kit.sfx(D, 'tech/machines/ventilateur_ordinateur_01', 0.22, dur=9.0, fi=0.5, fo=1.0)
        kit.sfx(D, 'tech/clavier/clavier_rapide_03', 0.3, dur=1.4, fo=0.4)
        yield 38
        etat['alarme'] = 1.0
        D.fx_set(ecr, couleur='rouge', defile=3.0)
        kit.sfx(D, 'tech/alarmes/alarme_incendie_01', 0.5, dur=6.0, fo=1.5)
        kit.sfx(D, 'tech/alarmes/alarme_evacuation_01', 0.3, dur=4.0, fi=0.3, fo=1.0)
        Ch.play('surprise_saute', loop='once')
        F.info('SÉCURITÉ', F.texte(1), style='alerte', pos='haut', dur=104, slot=0)
        yield 22
        F.info('SÉCURITÉ', F.texte(2), style='alerte', pos='haut', dur=82, slot=1)
        Ch.pose('surprise')
        kit.gros_plan(D, Ch, taille=0.95)
        yield 50
        # ================================================================ #3–4 : elle appelle Ink — #5 : aucune réponse
        etat['alarme'] = 0.35
        Ch.pose('main_tendue'); D.fx_set(ecr, couleur='bleu', defile=1.0)
        for k in range(3):
            kit.sfx(D, 'tech/bips/bip_touche_talkie_0%d' % (k + 1), 0.55, f=D.f + 7 * k)
        yield 20
        yield from F.L(4, cadre='gros', pose='main_tendue', apres='main_tendue')
        etat['alarme'] = 0.0
        kit.sfx(D, 'tech/bips/bip_touche_talkie_04', 0.5)
        kit.sfx(D, 'tech/glitch/interference_hf_02', 0.22, dur=1.8, fo=0.6)
        D.fx_set(ecr, onde=0.08)
        kit.gros_plan(D, It, taille=0.95)
        yield 46
        Ch.pose('triste'); kit.gros_plan(D, Ch, taille=1.0)
        yield 30

        # ================================================================ #6 : la main traverse la quarantaine
        vers_cour()
        for a in COUR: a.visible = False
        M.visible = True; M.warp(60.0, 132.0); M.air = True; M.pose('vol_stationnaire'); M.look(M.x - 1)
        dome = D.fx('r_s06_dome', 100000, 'under', x=60.0, y=0.0, prog=1.0, couleur='cyan'); dome['keep'] = True
        kit.plan_large(D, 60.0, z=2.7, pieds=0.88, duree=60, pousse=1.04)
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.25, dur=12.0, fi=1.0, fo=1.5)
        kit.sfx(D, 'tech/glitch/champ_electromagnetique_02', 0.35, dur=4.5, fi=0.4, fo=1.0)
        yield 36
        M.pose('tend_la_main')
        hx, hy = C._bouche(M)
        kit.gros_plan(D, M, taille=0.85, duree=90, pousse=1.05)
        mem = D.fx('r_s06_barriere', 900, 'over', x=hx - 2.0, y=M.y - 18.0, h=74.0, couleur='cyan', sens=-1, fele=0.0); mem['keep'] = True
        kit.sfx(D, 'tech/glitch/champ_electromagnetique_01', 0.6, dur=2.4, fo=0.4)
        kit.sfx(D, 'tech/servos/mecanisme_robot_02', 0.5)
        for i in range(48):
            u = i / 47.0
            D.fx_set(mem, fele=u)
            M.x -= 0.12; M.jit = 0.5 + 1.0 * u
            if i % 4 == 0: C.effet('etincelles', hx - 3.0, hy + 4.0 * math.sin(i * 1.7), 0.35 + 0.4 * u, 'cyan', 180.0, spread=120)
            if i % 9 == 0: C.effet('onde', hx - 2.0, hy, 0.35 + 0.3 * u, 'cyan')
            if i in (16, 34): kit.sfx(D, 'puissance/verre/glace_craque_0%d' % (1 if i == 16 else 2), 0.7)
            yield 1
        mem['keep'] = False; D.stop_fx(mem, 0)
        br = D.fx('r_s06_breche', 100000, 'under', x=hx - 4.0, y=hy, rx=12.0, ry=34.0, ouv=0.0, couleur='violet'); br['keep'] = True
        C.effet('onde', hx, hy, 1.0, 'cyan'); D.flash(3, alpha=0.4)
        kit.sfx(D, 'puissance/verre/verre_fracas_01', 0.8); kit.sfx(D, 'puissance/teleportation/magie_resonance_02', 0.5, dur=3.0, fo=1.0)
        for i in range(1, 15):
            D.fx_set(br, ouv=ease(i / 14.0, 'out'))
            yield 1
        M.pose('vol_stationnaire')
        yield 6
        # il plonge dans la cour
        kit.plan_large(D, 20.0, z=3.3, duree=80, pousse=1.03)
        M.trail_n = 4; M.trail_alpha = 0.45; M.trail_step = 1
        C._joue(M, 'fall', fps=12, air=True)
        sfx('whoosh3', 0.7, at=M)
        yield from D.move(M, x=60.0, y=0.0, dur=11, e='in')
        M.trail_n = 0; M.air = False
        C._crash(60.0, 1.15)
        decor2.degat(D, -10.0, 'fissure', 34.0); decor2.degat(D, 120.0, 'fissure', 28.0)
        M.play('atterrit', fps=10, loop='once')
        for i in range(1, 13):
            D.fx_set(br, ouv=1.0 - ease(i / 12.0, 'in'))
            yield 1
        br['keep'] = False; D.stop_fx(br, 0)
        dome['keep'] = False; D.stop_fx(dome, 24)
        M.pose('idle')
        D.mark('arrivee')

        # ================================================================ #7 : Erzo, Luna, Hanane arrivent ; Darky et Sasaki les rejoignent
        R.warp(-560.0, 0.0); L.warp(640.0, 0.0); H.warp(700.0, 0.0); Dk.warp(-680.0, 0.0); T.warp(-720.0, 40.0)
        entre(R, -110.0, dur=26, retard=2, fin=lambda: R.pose('neutre_garde_profil'))
        entre(L, 232.0, dur=26, retard=6, fin=lambda: L.pose('en_garde'))
        entre(H, 276.0, dur=24, retard=10, fin=lambda: H.pose('genoux_flechis'))
        kit.sfx(D, 'ambiance/pas/course_baskets_beton_01', 0.45, dur=1.6, fo=0.4)
        kit.plan_large(D, 60.0, z=2.5, pieds=0.84, duree=110, pousse=1.02)
        yield 34
        entre(Dk, -228.0, dur=30, fin=lambda: Dk.pose('neutre'))
        vole_vers(T, -180.0, 0.0, dur=24, retard=4, fin=lambda: T.pose('garde_combat'))
        yield 40
        M.look(R)
        # ================================================================ #8–12 : les répliques
        yield from F.L(8, cadre='gros', geste='poings_entrechoques', apres='neutre_garde_profil')
        yield from F.L(9, cadre='gros', pose='flamme_dans_la_paume_fixe', apres='en_garde')
        kit.gros_plan(D, M, taille=0.85)                                 # #10 : il les observe
        M.pose('scan'); S.eyes(M, 1.0, dur=6)
        kit.sfx(D, 'tech/scan/scanner_rapide_01', 0.45, dur=1.5, fo=0.4)
        yield 18
        kit.plan_groupe(D, Dk, T, R)
        try: S.scan(50, target=R, who='erzo', lock_at=10, tint=0.5)
        except Exception as ex: kit.avertir(D, 'vue scanner abandonnée : %s' % ex)
        yield 50
        yield from F.L(11, pose='scan', cadre='gros')
        yield from F.L(12, cadre='gros', pose='arme_le_poing')
        M.pose('idle')

        # ================================================================ combat : l'échange d'ouverture (il esquive tout, contre Erzo deux fois)
        D.mark('combat')
        C.camera(True, coupe=True); C.sujets(R, M, meneur=R)
        M.look(R); C._pose(M, 'guard')
        for a in (L, H, T, Dk): C._pose(a, 'guard')
        yield from C._fonce(R, M, marge=6.0, ecart=58.0)
        yield from C.esquive(M, R, 'grand_direct', sens='arriere')
        C.sujets(L, M, meneur=L)
        yield from C._fonce(L, M, marge=6.0, ecart=52.0)
        yield from C.esquive(M, L, 'coup_de_pied_croissant_enflamme', sens='arriere', dist=40.0)
        D.go(C.recule(L, 46.0, 8), 'act')
        C.sujets(R, M, meneur=R)
        yield from C.frappe(R, M, 'direct_rapide_b', pw=2, res='block', vite=1.3, recup=1, pousse=10.0)
        yield from C.frappe(R, M, 'direct_gauche', pw=2, res='block', vite=1.3, recup=1, pousse=10.0)
        yield from C.contre(M, R, 'combo_griffes', pw=3, reaction=dict(kind='recul', dist=40, dur=10, poussiere=True))   # contre n° 1
        yield 4
        yield from C.ruee(R, M, 'grand_direct_b', pw=3, res='block', pousse=18.0)
        yield from C.esquive(M, R, 'uppercut_enflamme', sens='arriere', dist=34.0)
        yield from C.contre(M, R, 'coup_de_poing_ruee', pw=4, reaction=dict(kind='envol', vx=34.0, vy=5.0, fin='pieds'))  # contre n° 2
        yield from C.attendre(R, maxi=50)

        # ================================================================ #13 : les plaques d'Erzo, l'éclair d'Hanane, les flammes de Luna
        C.sujets(M, meneur=M); C.rig.zmin = 3.6
        if abs(M.x - R.x) < 255.0: yield from C.recule(R, 255.0 - abs(M.x - R.x), 10)
        xR = R.x; d = sgn(R.x - M.x) or -1                              # d : sens de la course de Metallix (vers Erzo)
        C._libere(M); M.face = d
        C._joue(M, 'run', fps=26, loop='loop', air=False); M.trail_n = 4; M.trail_alpha = 0.4; M.trail_step = 1
        sfx('dash', 0.6, at=M)
        arret = xR - d * 140.0
        plaques = {}

        def dalle(k, x, retard):
            yield int(retard)
            e = D.fx('r_s16_dalle', 100000, 'under', x=x, w=22.0 + 2 * k, h=24.0 + 4 * k, prog=0.0, incl=-d * (4.0 + 3 * k)); e['keep'] = True
            plaques[k] = e
            decor2.degat(D, x, 'fissure', 22.0); C.effet('poussiere', x, 0.0, 0.7, sens=0); C.effet('debris', x, 4.0, 0.5)
            sfx('combat/sol/impact_pierre_0%d' % (1 + k % 5), 0.7, at=x); sfx('craque', 0.5, at=x)
            for i in range(1, 6):
                D.fx_set(e, prog=ease(i / 5.0, 'out'))
                yield 1

        def frappe_sol():
            C._libere(R); R.look(M); R.play('reception_lourde_poings_au_sol', fps=16, loop='once')
            yield 4
            C._crash(R.x + d * 6.0, 0.7, cratere=False); decor2.degat(D, R.x - d * 40.0, 'fissure', 40.0)
            decor2.choc(D, R.x, 0.0, 0.7, rayon=900.0)
            for k, kk in enumerate((56.0, 90.0, 124.0)):
                D.go(dalle(k, R.x - d * kk, 2 + 3 * k), 'fx')
            yield 8
            C._pose(R, 'guard')
        frappe = False; k = 0
        while (arret - M.x) * d > 0.5 and k < 70:
            M.x += d * min(10.0, abs(arret - M.x))
            if k % 3 == 1: C.effet('poussiere', M.x, 0.0, 0.25, sens=-d)
            if not frappe and abs(M.x - xR) < 250.0:
                frappe = True; S.act(R, frappe_sol()); C.sujets(M, R, meneur=M)
            k += 1
            yield 1
        M.trail_n = 0
        # il percute la dalle, qui vole en éclats
        xd = xR - d * 124.0
        C._pose_touche(M); M.jit = 2.0
        if 2 in plaques:
            plaques[2]['keep'] = False; D.stop_fx(plaques[2], 0)
        D.fx('r_debris', 60, 'over', x=xd, y=12.0, n=16, force=6.0, matiere='beton', sol=0.0, taille=3.2)
        C.effet('choc', xd, 18.0, 1.0, 'white', 0.0 if d > 0 else 180.0); C.effet('poussiere', xd, 6.0, 1.0, sens=-d)
        sfx('debris', 0.8, at=xd); sfx('combat/sol/impact_pierre_03', 0.9, at=xd); sfx('coup3', 0.6, at=xd)
        C.rig.coup(-d, 0.0, 0.8)
        S.act(M, C._r_recul(M, -d, 18.0, 7))
        yield 8
        # Hanane arrive par le côté : coup électrique
        H.warp(M.x - d * 380.0, 0.0); H.visible = True
        C.sujets(H, M, meneur=H)
        yield from C.ruee(H, M, 'eclair_du_doigt', pw=3, ralenti='moyen', reaction=dict(kind='recul', dist=14, dur=6))
        ex_, ey_ = C._bouche(H)
        D.fx('r_eclair', 12, 'over', x=ex_, y=ey_, x2=M.x, y2=M.y + M.mid, couleur='vert', epaisseur=0.8)
        D.fx('r_eclair', 16, 'over', x=M.x, y=M.y + M.mid, r=26.0, n=5, couleur='vert')
        sfx('eclair', 0.9, at=M); sfx('puissance/electricite/decharge_tesla_01', 0.8, at=M)
        decor2.lumiere(D, M.x, M.y + M.mid, '#60ff80', 0.9, 150.0, 8)
        M.jit = 2.0
        D.go(C.recule(H, 40.0, 8), 'act')
        yield 6
        # Luna : deux murs de flammes l'enferment côté Hanane
        L.d = 0.0; L.warp(M.x - d * 300.0, 0.0); L.visible = True
        entre(L, M.x - d * 170.0, dur=9)
        yield 9
        C.sujets(L, M, meneur=M)
        L.look(M); L.play('balayage_de_feu_circulaire', loop='once')
        sfx('puissance/feu/moulinet_flammes_01', 0.7, at=L)
        yield 9
        feux = []
        for rang, xo in enumerate((58.0, 84.0)):
            for j, dd in enumerate((-14.0, -4.0, 6.0, 16.0)):
                p = dict(x=M.x - d * xo + 3.0 * j * d, y=0.0, l=7.0, h=24.0 + 5 * ((j + rang) % 2) - 4 * rang, fumee=rang == 1, fadein=4.0,
                         delay=j + 2 * rang)
                if abs(dd) > 0.5: p['d'] = dd
                feux.append(D.fx('r_feu', 100000, 'under' if dd > 0 else 'over', **p))
        CM.garde_fx(feux)
        sfx('puissance/feu/jet_de_flammes_01', 0.7, at=M); sfx('puissance/feu/tornade_feu_01', 0.45, at=M, dur=4.0, fo=1.0)
        decor2.lumiere(D, M.x - d * 70.0, 20.0, '#ff8a30', 0.8, 160.0, 30)
        C._pose(M, 'guard'); M.look(L)
        yield 10
        # il essaie de passer : les flammes le repoussent
        C._libere(M); M.face = -d; C._joue(M, 'run', fps=26, loop='loop', air=False)
        for i in range(5):
            M.x -= d * 5.0
            yield 1
        C._pose_touche(M); M.jit = 1.6
        C.effet('etincelles', M.x - d * 14.0, 20.0, 0.7, 'fire', 0.0 if d < 0 else 180.0, spread=160)
        sfx('puissance/feu/souffle_flamme_06', 0.7, at=M, dur=1.0, fo=0.3); sfx('coup2', 0.5, at=M)
        S.act(M, C._r_recul(M, d, 22.0, 8))
        yield 10
        M.look(L); C._pose(M, 'guard')
        yield 4
        # Erzo saute par-dessus les dalles : LIEU 2, le terrain de sport (à travers les flammes)
        C.sujets(R, M, meneur=R)
        yield from C.saut(R, x=M.x + d * 70.0, h=50.0, dur=12)
        for e in feux: e['keep'] = False
        for e in plaques.values(): e['keep'] = False
        yield from C.change_lieu(R, M, None, coup='grand_direct', x=XT - 60.0, vx=36.0, fin='pieds')
        for e in feux + list(plaques.values()): D.stop_fx(e, 0)
        for a in (L, H, T, Dk): a.visible = False
        yield from C.attendre(M, maxi=80)
        xm = M.x

        # ================================================================ #14 : le tir « raté » de Sasaki, la poutre
        T.warp(xm - 520.0, 30.0); T.visible = True
        vole_vers(T, xm - 270.0, 0.0, dur=14, fin=lambda: T.pose('main_tendue_devant_lui', 5))
        C.sujets(T, M, meneur=M); M.look(T); C._pose(M, 'guard')
        yield 20
        etat['canon'] = 1.0
        yield 6
        xb, yb = xm + 130.0, 96.0                                       # le bâtiment vide derrière lui (d = 660)
        for i in range(10):
            etat['charge'] = (i + 1) / 10.0
            yield 1
        mx_, my_ = bouche_canon()
        etat['charge'] = 0.0
        sfx('tech/lasers/blaster_ressort_03', 0.8, at=T); C.effet('choc', mx_, my_, 0.4, 'gold', 0.0)

        def esquive_tir():                                             # il croit que c'est pour lui : il esquive
            yield 3
            C._libere(M); M.trail_n = 5; M.trail_alpha = 0.55; M.trail_step = 1
            sfx('whoosh1', 0.6, at=M); C._pose(M, 'skid')
            x0 = M.x
            for i in range(1, 7):
                M.x = x0 + 30.0 * ease(i / 6.0, 'out3')
                yield 1
            M.trail_n = 0; M.look(T); C._pose(M, 'guard')
        S.act(M, esquive_tir())
        C.rig.meneur = M
        x_, y_ = yield from projectile(mx_, my_, xb, yb, couleur='or', vit=26.0, r=4.0, d0=0.0, d1=660.0)
        C.effet('explosion', xb, yb, 1.0, 'fire', d=660.0); C.effet('debris', xb, yb, 1.0, d=655.0)
        decor2.choc(D, xb, yb, 0.8, profondeur=660.0)
        sfx('explosion2', 0.8, at=xb); sfx('puissance/verre/verre_fracas_01', 0.6, at=xb)
        etat['canon'] = 0.0; T.pose('pointe_du_doigt_parle')
        yield 8
        # la structure métallique tombe derrière lui
        xg = M.x + 38.0
        pou = D.fx('r_s16_poutre', 100000, 'under', x=xb, y=yb, ang=6.0, longueur=70.0, largeur=8.0, d=650.0); pou['keep'] = True
        sfx('puissance/metal/metal_crissement_02', 0.6, at=xb)
        C.sujets(M, meneur=M); C.rig.zmin = 3.0
        for i in range(1, 17):
            u = ease(i / 16.0, 'in')
            D.fx_set(pou, x=xb + (xg + 7.0 - xb) * u, y=yb + (34.0 - yb) * u, d=650.0 + (8.0 - 650.0) * u, ang=6.0 + 72.0 * u)
            yield 1
        C.effet('poussiere', xg, 0.0, 1.1, sens=0); C.effet('debris', xg, 4.0, 0.8); C.effet('onde', xg, 0.0, 0.6, sol=True)
        decor2.degat(D, xg, 'fissure', 24.0); decor2.choc(D, xg, 0.0, 0.8)
        sfx('puissance/metal/metal_ecrase_01', 0.9, at=xg); sfx('sol', 0.7, at=xg, coup=3); C.rig.coup(0.0, -1.0, 0.9)
        M.look(xg); M.jit = 1.0
        yield 12
        # Erzo revient : Metallix recule… et bute contre la poutre
        R.d = 0.0; R.warp(M.x - 420.0, 0.0); R.visible = True
        C.sujets(R, M, meneur=R); M.look(R); C._pose(M, 'guard')
        yield from C.ruee(R, M, 'charge_enflammee', pw=3, res='block', pousse=0.0)
        C._libere(M)
        x0 = M.x; xstop = xg - 15.0
        for i in range(1, 7):
            M.x = x0 + (xstop - x0) * ease(i / 6.0, 'out3')
            yield 1
        M.jit = 2.0; sfx('garde_l', 0.9, at=xg); sfx('puissance/metal/metal_crissement_01', 0.6, at=xg)
        C.effet('etincelles', xg - 4.0, 24.0, 0.8, 'white', 0.0, spread=140); C.rig.coup(1.0, 0.0, 0.6)
        yield 3
        yield from C.combo(R, M, coups=['direct_gauche', 'grand_direct', 'uppercut_enflamme'], pw=1, pw_fin=3, pousse=1.0,
                           fin=dict(kind='recul', dist=2, dur=4))
        M.jit = 1.6
        yield 4

        # ================================================================ #15–16 : les machines de Darky
        Dk.d = 0.0; Dk.warp(M.x - 600.0, 0.0); Dk.visible = True
        entre(Dk, M.x - 330.0, dur=18, fin=lambda: Dk.pose('pointe_du_doigt'))
        S.act(R, C.recule(R, 50.0, 8))
        C.sujets(M, meneur=M); C.rig.zmin = 2.8
        xm = M.x
        sfx('tech/propulseurs/bruleur_gaz_continu_01', 0.35, at=xm, dur=4.0, fi=0.3, fo=1.0)
        etat['orbite'] = True

        def orbite(mm, k):
            mm.warp(xm - 560.0 - 60.0 * k, 150.0 + 20 * k); mm.visible = True; mm.rot = 0.0
            th0 = 2.0 * math.pi * k / 3.0; i = 0
            # entrée
            x1 = xm + 72.0 * math.cos(th0); y1 = 46.0 + 22.0 * math.sin(th0 * 1.3)
            yield from D.move(mm, x=x1, y=y1, dur=16 + 3 * k, e='out')
            while etat['orbite']:
                th = th0 + i * 0.07
                mm.x = M.x + 72.0 * math.cos(th); mm.y = 46.0 + 22.0 * math.sin(th * 1.3); mm.d = 34.0 * math.sin(th)
                mm.face = 1 if M.x > mm.x else -1
                i += 1
                yield 1
        for k, mm in enumerate(machines_): S.act(mm, orbite(mm, k))
        yield 22

        def brouillage():                                              # tirs + arcs qui brouillent ses capteurs
            for s in range(4):
                for mm in machines_:
                    D.go(tir_machine(mm), 'fx')
                    if s % 2 == 0:
                        D.fx('r_eclair', 8, 'over', x=mm.x + mm.face * 16.0, y=mm.y + 8.0, x2=M.x, y2=M.y + 30.0, couleur='jaune', epaisseur=0.4)
                    yield 4
                D.glitch(2, 0.5); sfx('tech/glitch/interference_gsm_02', 0.4, at=M, dur=0.8, fo=0.2)
                M.face = -M.face; C._pose(M, 'guard'); M.jit = 1.4
        tb = D.go(brouillage(), 'act')
        try: S.scan(26, target=Dk, who='darky', lock_at=30, tint=0.6, glitch_at=(5, 11, 17, 22))
        except Exception as ex: kit.avertir(D, 'vue scanner abandonnée : %s' % ex)
        yield 12
        C.sujets(M, Dk, meneur=M)
        n16 = F.bg(16, pos='cri', pose='pointe_du_doigt')
        yield from D.join(tb)
        yield max(4, n16 - 50)
        # Erzo en profite : rafale, puis Metallix se dégage
        R.look(M); C.sujets(R, M, meneur=R)
        yield from C.rafale(R, M, dur=28, pw=1, fin=None)
        yield from C.frappe(M, R, 'coup_de_pied_haut', pw=3, reaction=dict(kind='recul', dist=46, dur=10, poussiere=True))

        # ================================================================ #17 : Chann modifie les permissions de la zone
        D.mark('montage')
        vers_reunion()
        Ch.d = 0.0; Ch.pose('neutre')
        ecr = ecran(Ch.x - 48.0, hc_ch * 0.85, 26.0, 16.0, 'or', defile=2.5)
        kit.gros_plan(D, Ch, taille=0.95)
        Ch.play('ordonne_pointe', loop='once')
        kit.sfx(D, 'tech/clavier/clavier_rapide_03', 0.45, dur=1.2, fo=0.3)
        kit.sfx(D, 'puissance/teleportation/magie_scintille_02', 0.55)
        yield 36
        vers_cour()
        C.camera(True, coupe=True); C.sujets(M, L, meneur=M); C.rig.zmin = 3.0
        L.d = 0.0; L.warp(M.x + 230.0, 0.0); L.visible = True; L.look(M); C._pose(L, 'guard')
        H.d = 0.0; H.warp(M.x + 300.0, 0.0); H.visible = True; H.look(M); C._pose(H, 'guard')
        perm = D.fx('r_s16_perm', 100000, 'over', attach=M, off=(0.0, M.mid), r=24.0, h=22.0, prog=0.0, couleur='or'); perm['keep'] = True
        sfx('puissance/teleportation/magie_scintille_05', 0.7, at=M); sfx('tech/glitch/champ_electromagnetique_03', 0.45, at=M, dur=2.0, fo=0.5)
        for i in range(1, 15):
            D.fx_set(perm, prog=ease(i / 14.0, 'out'))
            if i % 4 == 0: C.effet('etincelles', M.x, M.y + M.mid, 0.5, 'gold', 90.0, spread=360)
            yield 1
        decor2.lumiere(D, M.x, M.y + M.mid, '#ffc040', 0.6, 120.0, 20)
        # ralenti par les protections : Luna esquive sans peine et contre
        M.look(L)
        yield from C._fonce(M, L, marge=6.0, ecart=50.0, vitesse=4.5)
        yield from C.esquive(L, M, 'coup_de_poing_fort', sens='dos', vite=0.45)
        yield from C.frappe(L, M, 'balayage_et_pied_tournoyant_enflamme', pw=3, reaction=dict(kind='recul', dist=26, dur=9, poussiere=True))
        C.sujets(H, M, meneur=H)
        yield from C.ruee(H, M, 'attaque_en_boule', pw=3, reaction=dict(kind='recul', dist=30, dur=9, poussiere=True))
        yield 2
        C._pose(H, 'guard')
        C.sujets(R, M, meneur=R)
        R.d = 0.0
        yield from C.frappe(R, M, 'bond_explosif_uppercut', pw=3, reaction=dict(kind='recul', dist=34, dur=10, poussiere=True))
        D.go(C.retombe(R), 'act')
        yield 6
        C.sujets(M, H, meneur=M)
        H.look(M); C._pose(H, 'guard')

        # ================================================================ #18–21 : Itsu capte les signaux (montage parallèle)
        vers_reunion()
        hi = kit.hauteur_debout(It)
        It.pose('eteint_de_face')
        kit.gros_plan(D, It, taille=0.95, duree=120)
        voy = D.fx('r_lueur', 400, 'over', x=It.x, y=It.y + hi * 0.55, r=6.0, couleur='bleu',
                   intensite=[(0, 0.0), (5, 1.0), (10, 0.15), (15, 1.0), (20, 0.2), (26, 1.0), (400, 0.9)], sol=False)
        voy['keep'] = True; reunion_fx.append(voy)
        kit.sfx(D, 'tech/bips/bip_appareil_02', 0.55); kit.sfx(D, 'tech/machines/demarrage_serveur_nas_01', 0.35, dur=3.0, fo=1.0)
        yield 16
        ecran(It.x - 28.0, It.y + hi * 0.66, 24.0, 15.0, 'bleu', prog=[(0, 0.0), (90, 1.0)], defile=2.0)
        F.info('ITSU', F.texte(19), style='sombre', pos='haut', dur=80, slot=0)
        kit.sfx(D, 'tech/bips/bip_appareil_03', 0.5)
        yield 40
        F.info('ITSU', F.texte(20), style='info', pos='haut', dur=76, slot=1)
        kit.sfx(D, 'tech/scan/scanner_rapide_01', 0.4, dur=1.4, fo=0.4)
        yield 44
        # pendant ce temps, sur le terrain : le robot ralenti continue de frapper
        vers_cour()
        C.camera(True, coupe=True); C.sujets(M, H, meneur=M)
        yield from C.esquive(H, M, 'coup_de_pied', sens='arriere', vite=0.5)
        yield from C.frappe(M, H, 'coup_de_poing', pw=2, res='block', vite=0.55, recup=4)
        yield 4
        # Chann reçoit les données
        vers_reunion()
        Ch.pose('neutre')
        ecr = ecran(Ch.x - 48.0, hc_ch * 0.85, 26.0, 16.0, 'bleu', prog=[(0, 0.4), (40, 1.0)], defile=3.0)
        kit.gros_plan(D, Ch, taille=1.0)
        kit.sfx(D, 'tech/bips/bip_appareil_01', 0.55, f=D.f + 6)
        yield 12
        Ch.play('surprise_saute', loop='once')
        yield 14
        Ch.pose('surprise')
        yield 10
        # ================================================================ #22–25 : les répliques (salle / terrain)
        yield from F.L(22, cadre='gros', pose='pointe', pos='cri')
        vers_cour()
        T.d = 0.0; T.warp(M.x - 270.0, 0.0); T.visible = True; T.look(M); T.pose('choque')
        Dk.d = 0.0; Dk.warp(M.x - 330.0, 0.0); Dk.visible = True; Dk.look(M)
        yield from F.L(23, cadre='gros', pose='choque', apres='garde_combat')
        vers_reunion()
        yield from F.L(24, cadre='gros', geste='idee_doigt_leve', apres='doigt_leve')
        vers_cour()
        yield from F.L(25, cadre='gros', pose='bras_ouverts_exaspere', pos='cri', apres='pointe_du_doigt')

        # ================================================================ #26 : il se libère, détruit les machines ; Erzo agrippe son bras
        D.mark('liberation')
        C.camera(True, coupe=True); C.sujets(M, meneur=M); C.rig.zmin = 2.8
        C._libere(M); M.look(T)
        M.play('cri_court', loop='once')
        sfx('tech/servos/mecanisme_robot_03', 0.7, at=M); sfx('souffle', 0.8, at=M)
        yield 7
        C.effet('onde', M.x, M.y + M.mid, 1.4, 'red'); C.effet('onde', M.x, 0.0, 1.0, sol=True)
        perm['keep'] = False; D.stop_fx(perm, 0)
        C.effet('etincelles', M.x, M.y + M.mid, 1.1, 'gold', 90.0, spread=360)
        D.fx('r_debris', 50, 'over', x=M.x, y=M.y + M.mid, n=14, force=5.5, matiere='metal', sol=0.0, taille=1.8)
        sfx('puissance/verre/verre_fracas_01', 0.8, at=M); sfx('onde', 0.9, at=M)
        D.flash(3, alpha=0.4); C.rig.coup(0.0, 0.0, 1.0)
        for a in (R, L, H):
            if a.visible and abs(a.x - M.x) < 260.0:
                S.act(a, C._r_recul(a, sgn(a.x - M.x) or 1, 34.0, 9, poussiere=True))

        def poutre_vole():
            x0, a0 = pou['p']['x'], pou['p'].get('ang', 78.0)
            for i in range(1, 15):
                u = ease(i / 14.0, 'out')
                D.fx_set(pou, x=x0 + 60.0 * u, ang=a0 + 70.0 * u, y=34.0 - 20.0 * u, alpha=1.0 - u)
                yield 1
            pou['keep'] = False; D.stop_fx(pou, 0)
        D.go(poutre_vole(), 'fx'); sfx('puissance/metal/metal_crissement_03', 0.6, at=xg)
        yield 10
        # le minigun sur les machines
        etat['orbite'] = False

        def chute_machine(mm):
            C.explosion(mm.x, mm.y + 8.0, 0.55, 'fire')
            sfx('explosion%d' % (1 + machines_.index(mm) % 3), 0.7, at=mm)
            vy = 1.0; sens = 1 if mm.x > M.x else -1
            while mm.y > 2.0:
                vy -= 0.8; mm.y = max(0.0, mm.y + vy); mm.x += sens * 2.0; mm.rot = max(-50.0, min(50.0, mm.rot + sens * 5.0))
                yield 1
            C.explosion(mm.x, 6.0, 0.7, 'fire'); C.effet('debris', mm.x, 4.0, 0.7)
            sfx('debris', 0.6, at=mm); sfx('puissance/metal/metal_ecrase_01', 0.5, at=mm)
            mm.visible = False; mm.rot = 0.0
        for mm in machines_:
            S.halt(mm)
            if not mm.visible: continue
            M.look(mm); M.play('tir_minigun', fps=24, loop='loop')
            sfx('tir', 0.6, at=M)
            for j in range(6):
                bx_, by_ = C._bouche(M)
                D.go(projectile(bx_, by_, mm.x, mm.y + 8.0, couleur='rouge', vit=34.0, r=1.5), 'fx')
                if j % 2 == 0: sfx('tech/lasers/blaster_ressort_0%d' % (5 + j % 3), 0.35, at=M)
                yield 2
            C.effet('etincelles', mm.x, mm.y + 8.0, 0.6, 'red', 90.0, spread=360)
            D.go(chute_machine(mm), 'act')
            yield 3
        M.look(T); C._pose(M, 'guard')
        yield 6
        # il charge son gros canon sur Sasaki
        C.sujets(M, T, meneur=M)
        M.look(T); M.pose('tir_charge')
        hx, hy = C._bouche(M)
        boule = D.fx('r_boule', 100000, 'over', x=hx, y=hy, r=[(0, 1.5), (24, 6.5)], couleur='rouge', eclairs=2, aspire=10, sol=None)
        boule['keep'] = True
        sfx('charge', 0.8, at=M, dur=2.5, fo=0.4); sfx('tech/servos/mecanisme_robot_05', 0.6, at=M)
        T.look(M); T.pose('se_protege_peur')
        yield 10
        # Erzo s'accroche à son bras
        dgr = sgn(M.x - T.x) or 1
        R.d = 0.0; R.visible = True; R.pose('bras_tendus_devant', 1); R.face = dgr
        lr, lh = R.sh.lead_point(R.gk, R.faces, R.air)
        xgr = hx - dgr * (lr - 3.0)
        R.warp(xgr - dgr * 120.0, 0.0)
        C.sujets(R, M, meneur=M)
        C._joue(R, 'run', fps=26, loop='loop', air=False); R.face = dgr
        sfx('dash', 0.5, at=R)
        yield from D.move(R, x=xgr, dur=6, e='out')
        R.pose('bras_tendus_devant', 1)
        sfx('garde_l', 0.9, at=hx); sfx('puissance/metal/metal_crissement_04', 0.6, at=hx)
        C.effet('etincelles', hx, hy, 0.7, 'white', 90.0, spread=200); C.rig.coup(dgr, 0.0, 0.7)
        # Luna brûle les articulations, Hanane envoie une décharge dans le torse
        L.d = -10.0; L.warp(M.x + dgr * 104.0, 0.0); L.visible = True; L.face = -dgr; L.pose('lance_boule_de_feu', 5)
        H.d = 14.0; H.warp(M.x + dgr * 150.0, 0.0); H.visible = True; H.face = -dgr; H.pose('eclair_du_doigt', 1)
        lx, ly = C._bouche(L); ex_, ey_ = C._bouche(H)
        joints = [(M.x - dgr * 7.0, M.y + 25.0), (M.x + dgr * 2.0, M.y + 9.0)]
        jet = D.fx('r_feu', 100000, 'over', mode='jet', x=lx, y=ly, dir=0.0, l=40.0, largeur=13.0, pousse=5.0, d=L.d); jet['keep'] = True
        arc = D.fx('r_eclair', 100000, 'over', x=ex_, y=ey_, x2=M.x, y2=M.y + M.mid + 2.0, couleur='vert', epaisseur=0.65, d=H.d); arc['keep'] = True
        sfx('puissance/feu/jet_de_flammes_01', 0.8, at=L); sfx('puissance/electricite/arc_continu_01', 0.55, at=H, dur=8.0, fo=1.0)
        sfx('puissance/feu/souffle_flamme_06', 0.55, at=L, dur=8.0, fo=1.0)
        etat['lutte'] = True

        def lutte():
            i = 0
            while etat.get('lutte'):
                tx, ty = joints[(i // 14) % 2]
                D.fx_set(jet, dir=math.degrees(math.atan2(ty - ly, tx - lx)), l=max(20.0, math.hypot(tx - lx, ty - ly) - 4.0))
                D.fx_set(arc, x2=M.x + 1.5 * math.sin(i * 0.9), y2=M.y + M.mid + 2.0)
                M.jit = 1.2; R.jit = 0.9
                rr = 6.5 * (0.55 + 0.45 * abs(math.sin(i * 0.23)))          # la charge n'arrive pas à se former
                D.fx_set(boule, r=rr)
                if i % 4 == 0: C.effet('etincelles', tx, ty, 0.45, 'fire', 90.0, spread=260)
                if i % 5 == 2: C.effet('etincelles', M.x, M.y + M.mid, 0.4, 'green', 90.0, spread=300)
                if i % 8 == 0: decor2.lumiere(D, M.x, M.y + 20.0, '#ffa050' if i % 16 else '#70ff90', 0.6, 130.0, 8)
                i += 1
                yield 1
        D.go(lutte(), 'fx')
        yield 40

        # ================================================================ #27–30 : Sasaki vise le noyau — « TIRE ! »
        D.mark('visee')
        C.camera(False)
        T.look(M); T.pose('main_tendue_devant_lui', 5)
        etat['canon'] = 1.0; etat['tilt'] = 0.0
        kit.gros_plan(D, T, taille=0.95, duree=60)
        yield 4
        mx_, my_ = bouche_canon()
        vis = D.fx('r_s16_visee', 100000, 'over', x=mx_, y=my_, x2=M.x, y2=M.y + M.mid + 2.0, couleur='rouge'); vis['keep'] = True
        kit.sfx(D, 'tech/scan/scanner_rapide_01', 0.35, dur=0.9, fo=0.3)
        for i in range(20):
            etat['charge'] = 0.25 * (i + 1) / 20.0
            yield 1
        yield from F.L(28, acteur=R, cadre='gros', pos='cri')
        yield from F.L(29, cadre='gros', pos='cri')
        yield from F.L(30, acteur=R, cadre='gros', pos='cri')

        # ================================================================ #31 : Erzo lâche au dernier moment ; le projectile dans le noyau (ralenti)
        D.mark('tir')
        vis['keep'] = False; D.stop_fx(vis, 0)
        mx_, my_ = bouche_canon()
        cx_, cy_ = M.x, M.y + M.mid + 2.0
        P.warp(mx_, my_ - P.mid)
        D.cam.cut(cx=mx_ + dgr * 30.0, cy=my_, z=9.5, auto_hc=False)
        D.cam.follow(P, z=9.0, sp=0.4)
        etat['charge'] = 1.0
        yield 3
        etat['charge'] = 0.0
        sfx('tech/lasers/blaster_ressort_01', 1.0, at=T); sfx('whoosh3', 0.6, at=T)
        C.effet('choc', mx_, my_, 0.7, 'gold', 0.0 if dgr > 0 else 180.0); D.cam.punch(0.05)
        D.slowmo(scale=0.24, at=10.0, avant=10.0, apres=10.0, rin=2.0, rout=7.0)
        C._ral_f = int(D.f)
        e_p = D.fx('r_boule', 300, 'over', x=mx_, y=my_, r=4.2, couleur='or', sol=None)
        tr_ = C.effet('trainee', 0.0, 0.0, 0.7, 'gold', 0.0, attach=P, off=(0.0, P.mid), dur=300, l=26.0)
        n_ = max(8, int(abs(cx_ - mx_) / 12.0)); lache = False
        for i in range(1, n_ + 1):
            u = i / n_
            bx_, by_ = mx_ + (cx_ - mx_) * u, my_ + (cy_ - my_) * u
            D.fx_set(e_p, x=bx_, y=by_); P.warp(bx_, by_ - P.mid)
            if not lache and (R.x - bx_) * dgr < 66.0:
                lache = True; etat['lutte'] = False
                C._libere(R); R.jit = 0.0
                S.act(R, C.saut(R, x=R.x - dgr * 46.0, h=58.0, dur=16, boule=True))
                sfx('whoosh2', 0.6, at=R)
            yield 1
        C.stop([e_p, tr_], 0)
        etat['lutte'] = False
        for e in (jet, arc, boule): e['keep'] = False
        D.stop_fx(jet, 3); D.stop_fx(arc, 0); D.stop_fx(boule, 0)
        D.mark('noyau')
        D.flash(2, alpha=0.45); C.effet('choc', cx_, cy_, 1.4, 'gold', 0.0 if dgr > 0 else 180.0); C.effet('onde', cx_, cy_, 1.2, 'gold')
        S.core(M, 1.0, dur=2, color='#ffb040', r=5.0)
        sfx('coup4', 1.0, at=M, coup=4); sfx('explosion3', 0.9, at=M); D.cam.shake(10.0, 10)
        M.pose('touche_lourd'); M.jit = 2.4
        L.d = 0.0; H.d = 0.0; L.pose('en_garde'); H.pose('genoux_flechis')
        yield 4
        D.cam.free()
        kit.plan_a_deux(D, M, R, z=6.0, duree=80, pousse=1.04)
        for k, (ox, oy) in enumerate(((-6.0, 30.0), (8.0, 14.0), (-4.0, 8.0), (7.0, 26.0), (0.0, 20.0), (-8.0, 18.0))):
            C.explosion(M.x + ox, M.y + oy, 0.45 + 0.05 * k, 'fire')
            D.fx('r_eclair', 10, 'over', x=M.x + ox, y=M.y + oy, r=14.0, n=3, couleur='rouge')
            sfx('explosion%d' % (1 + k % 3), 0.65, at=M); M.jit = 2.0
            yield 5
        S.core(M, 0.25, dur=12, color='#ff2a1a', r=4.0)
        # ================================================================ #32 : à genoux ; Luna et Hanane l'écrasent contre le sol
        M.pose('a_genoux'); S.eyes(M, 1.0, dur=3)
        sfx('tech/pas_robot/robot_ecrase_sol_01', 0.7, at=M); C.effet('poussiere', M.x, 0.0, 0.6, sens=0)
        yield 10
        C.camera(True, coupe=True)
        L.warp(M.x + dgr * 130.0, 0.0); L.look(M); H.warp(M.x + dgr * 170.0, 0.0); H.look(M)
        C.sujets(M, L, H, meneur=M); C.rig.zmin = 3.0
        yield 6
        L.play('lance_boule_de_feu_elan', fps=14, loop='once'); H.pose('eclair_du_doigt', 1)
        sfx('puissance/feu/jet_de_flammes_01', 0.8, at=L); sfx('eclair', 0.8, at=H)
        yield 11
        lx, ly = C._bouche(L); ex_, ey_ = C._bouche(H)
        fb = D.fx('r_boule', 200, 'over', x=lx, y=ly, r=6.0, couleur='feu', sol=None)
        wr = D.fx('r_eclair', 200, 'over', x=lx, y=ly, r=11.0, n=4, couleur='vert')
        lien = D.fx('r_eclair', 200, 'over', x=ex_, y=ey_, x2=lx, y2=ly, couleur='vert', epaisseur=0.55)
        sfx('puissance/electricite/decharge_tesla_01', 0.7, at=H)
        tx, ty = M.x, M.y + 18.0
        nb = 14
        for i in range(1, nb + 1):
            u = i / nb
            bx_ = lx + (tx - lx) * u; by_ = ly + (ty - ly) * u + 52.0 * 4 * u * (1 - u)
            D.fx_set(fb, x=bx_, y=by_); D.fx_set(wr, x=bx_, y=by_); D.fx_set(lien, x2=bx_, y2=by_)
            yield 1
        C.stop([fb, wr, lien], 0)
        D.flash(3, alpha=0.6)
        C.explosion(tx, ty, 1.1, 'fire'); C.effet('onde', tx, ty, 1.0, 'green'); D.fx('r_eclair', 16, 'over', x=tx, y=ty, r=26.0, n=5, couleur='vert')
        sfx('explosion2', 1.0, at=M); sfx('puissance/electricite/decharge_tesla_01', 0.8, at=M)
        M.pose('touche_lourd')
        y0 = M.y
        for i in range(1, 5):
            M.y = y0 + 12.0 * ease(i / 4.0, 'out')
            yield 1
        for i in range(1, 4):
            M.y = y0 + 12.0 * (1 - i / 3.0)
            yield 1
        M.y = 0.0
        C._crash(M.x, 1.25)
        decor2.degat(D, M.x - 30.0, 'fissure', 40.0); decor2.degat(D, M.x + 34.0, 'fissure', 36.0); decor2.degat(D, M.x, 'brulure', 30.0)
        M.pose('a_genoux'); M.jit = 1.0
        L.pose('en_garde'); H.pose('genoux_flechis')
        yield 20

        # ================================================================ #33 : ses yeux s'éteignent — #34 « HORS SERVICE. »
        C.camera(False)
        kit.gros_plan(D, M, taille=0.85, duree=110, pousse=1.04)
        yield 14
        S.eyes(M, 0.0, dur=22); S.core(M, 0.0, dur=20)
        kit.sfx(D, 'tech/machines/extinction_machine_01', 0.8)
        D.fx('r_lueur', 30, 'over', x=M.x - M.face * 2.0, y=M.y + 20.0, r=16.0, couleur='rouge', intensite=[(0, 0.6), (30, 0.0)], sol=False)
        yield 14
        M.play('court_circuit', fps=6, loop='once')
        kit.sfx(D, 'puissance/electricite/gresillement_01', 0.45, dur=1.6, fo=0.6)
        D.mark('eteint')
        yield 22
        M.pose('a_genoux_eteint'); M.mul = (0.82, 0.82, 0.88)
        yield 14
        D.glitch(3, 0.6)
        kit.sfx(D, 'tech/bips/erreur_instrument_01', 0.5)
        n34 = F.carte(34, style='alerte', pos='centre')
        yield n34 - 10
        D.mark('fin_musique')
        C.fin()

        # ================================================================ #35–39 : le silence, la joie
        xm = M.x                                                        # le groupe se place du côté du lampadaire de Chronox
        lg = max([q for q in LAMPES if q < xm - 250.0] or [xm - 400.0]); ld = min([q for q in LAMPES if q > xm + 250.0] or [xm + 400.0])
        cote = -1 if (xm - 210.0) - lg <= ld - (xm + 210.0) else 1
        lamp = lg if cote < 0 else ld
        ordre = [(H, 62.0), (L, 98.0), (R, 134.0), (T, 172.0), (Dk, 210.0)]
        for a, ox in ordre:
            S.halt(a); a.d = 0.0; a.rot = 0.0; a.trail_n = 0; a.visible = True; a.y = 0.0; a.air = False
            a.warp(xm + cote * ox, 0.0); a.face = -cote
        etat['canon'] = 0.0
        R.pose('neutre_garde_profil'); L.pose('en_garde'); H.pose('genoux_flechis'); T.pose('garde_combat'); Dk.pose('neutre')
        M.face = cote
        kit.plan_groupe(D, Dk, T, R, L, H, M, duree=120)
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.3, dur=20.0, fi=1.0, fo=3.0)
        yield 62
        yield from F.L(36, cadre='gros', pose='main_a_la_joue_dubitatif')
        yield from F.L(37, cadre='gros', geste='victoire', pos='cri', apres='victoire_cornes_du_diable')
        yield from F.L(38, cadre='gros', geste='crie_poings_leves', pos='cri', apres='poing_leve')
        L.pose('soupir_en_l_air'); kit.gros_plan(D, L, taille=1.0)
        kit.sfx(D, 'voix/generique/soupir_femme_01', 0.7)
        yield 40
        T.pose('main_tendue_devant_lui', 5); etat['canon'] = 1.0; etat['tilt'] = 0.0
        kit.gros_plan(D, T, taille=1.0)
        yield 10
        for i in range(10):
            etat['tilt'] = 3.0 * (i + 1)
            yield 1
        T.play('baisse_canon', loop='once'); etat['canon'] = 0.0
        kit.sfx(D, 'tech/servos/mecanisme_robot_01', 0.35)
        yield 26
        T.pose('neutre_profil')
        # ================================================================ #40–42 : des applaudissements ; Chronox sur le lampadaire
        kit.plan_groupe(D, Dk, T, R, L, H, duree=100)
        for k in range(6):
            kit.sfx(D, 'combat/coups/claque_0%d' % (1 + k % 6), 0.55, f=D.f + 4 + 22 * k)
        yield 40
        for a in (H, L, R, T, Dk): a.face = cote                        # #41 : tous se retournent
        R.pose('neutre_garde_profil'); L.pose('en_garde'); H.pose('genoux_flechis'); T.pose('garde_combat'); Dk.pose('surprise_main_tendue')
        X.visible = True; X.warp(lamp, 155.0); X.d = 262.0; X.face = -cote; X.play('frotte_mains', fps=6, loop='loop')
        kit.plan_large(D, (lamp + xm) / 2 + cote * 10.0, z=max(2.8, min(4.6, 1550.0 / max(200.0, abs(xm - lamp) + 70.0))), pieds=0.9, duree=90)
        kit.sfx(D, 'ambiance/pas/course_baskets_beton_01', 0.2, dur=0.6, fo=0.3)
        yield 56
        X.d = 0.0; X.pose('regarde_de_haut')
        yield from F.L(42, cadre='gros')
        yield 24
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    # ---- musique : Arclight, à partir de l'arrivée ; la partie forte démarre avec le combat ; rien pendant l'intro
    mk = D.marks
    arr = mk.get('arrivee', 400); cb = mk.get('combat', arr + 500); fm = mk.get('fin_musique', D.N - 400)
    mo = mk.get('montage', cb + 600); li = mk.get('liberation', mo + 500); vi = mk.get('visee', li + 200); ti = mk.get('tir', vi + 200)
    debut = max(0.0, FORT - cb / 30.0)
    cles = sorted({0: -60.0, max(1, arr - 2): -60.0, arr + 40: -12.0, max(arr + 41, cb - 8): -11.0, cb + 6: -3.0,
                   mo - 4: -3.0, mo + 6: -8.0, li - 4: -8.0, li + 4: -3.0, vi + 2: -3.0, vi + 14: -7.0, ti - 2: -7.0, ti + 4: -2.0,
                   fm - 30: -3.0, fm + 40: -60.0, D.N: -60.0}.items())
    kit.musique(D, MUSIQUE, debut_s=debut, db=0.0, fondu_in=0.0, fondu_out=1.0, cles=cles)
    D.kit['s16'] = dict(arrivee=arr, combat=cb, fin_musique=fm, fin=mk.get('fin'), debut_musique=round(debut, 2),
                        musique_s_a_la_fin=round(debut + (fm + 40) / 30.0, 2),
                        marques={k: v for k, v in mk.items() if not k.startswith('contact_') and not k.startswith('clash_')})
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(160.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s16 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 26) / 30.0)
    print('  [s16] repères (images) :', D.kit['s16'])
    return D


if __name__ == '__main__':
    film2.run(build_juste, 's16', workers=2, fondu=(10, 36))
