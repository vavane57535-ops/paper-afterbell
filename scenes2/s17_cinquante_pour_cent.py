"""s17 « Cinquante pour cent » (film 2, acte IV) — battements #0 à #27.
Chronox debout sur un lampadaire au-dessus des morceaux du Metallix 02 ; il descend tranquillement, ouvre son interface
(« Puissance maximale autorisée : 50 % »). Une nouvelle unité tombe du ciel et devient SUPER METALLIX ; démonstration CONTINUE
(≈ 12 s) : Erzo frappé dès son élan (le seul ralenti de la scène), Luna esquivée puis renvoyée, éclairs d'Hanane dispersés par
l'aura, Darky et Sasaki projetés dans l'école, protection de Chann sur la façade, charge géante — « Stop. » ; le robot reprend sa
couleur, Chronox s'avance vers Erzo.

Décor : cour (crépuscule), état « siège » + dégâts du combat précédent (cratère, fissures, machine de Darky détruite, morceaux du
Metallix 02). Effets propres à la scène : lampadaire (r_s17_lampe), morceaux (r_s17_morceaux), interface holographique
(r_s17_ecran), bouclier de Chann sur l'école (r_s17_bouclier).
Musique : « They're Here » (Soundimage) pour l'arrivée de Chronox (son entrée forte, 16 s, tombe sur l'apparition de Chronox), puis
« ArcLight » (OpenGameArt) plus loin dans le morceau : 278,31 s = l'éclat de la transformation, 280,55 s = l'aura se déploie ;
coupée net sur « Stop. » ; « They're Here » revient (≈ 50 s) après le silence.

  python3 -I scenes2/s17_cinquante_pour_cent.py build | png [images…] | (rien) -> out/film2/s17.mp4
"""
import os, sys, math, glob, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine import kit, film2, combat2, decor2, paths, moves
from engine import fx as _fx, fx2 as X2
from engine.gfx import line_mask_draw, fill_poly, rng
from engine.moves import sgn

NOM = 's17'
MUS_A = 'assets/music/libres/04_arrivee_mechant/theyre_here.mp3'
MUS_B = 'assets/music/libres/05_bataille_epique/arclight.mp3'
A_SAUT = 16.0                 # They're Here : entrée forte du thème
A_REPRISE = 50.0              # They're Here : reprise après « Stop. »
B_ECLAT, B_DROP = 278.31, 280.55   # ArcLight : attaque la plus forte (éclat), puis le déploiement (après le crescendo)
XL, HL = 320.0, 104.0         # lampadaire (x, hauteur)
XP = 40.0                     # morceaux du Metallix 02
XN = 272.0                    # point de chute de la nouvelle unité
XMACH, DMACH = -560.0, 40.0   # machine de Darky détruite (x, profondeur)
VIOLET = '#9b6cff'
LAB_UI = 'Interface de Chronox'
KIT_SM = dict(coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_pied_b', 'coup_de_pied_haut'], coups_air=['uppercut_saute'],
              lanceur='uppercut_saute', smash='coup_de_pied_plongeant', garde='pose_de_combat', touche='touche', projete='projete',
              a_terre=('ko_assis', 0), se_releve='atterrit', course='dash', saut='vol_stationnaire', chute='vol_stationnaire',
              atterrit='atterrit', derape=('dash_au_sol', 0), charge='charge', rayon='tir_canon_bras', essouffle='a_genoux',
              vol='vol_avant', matiere='metal', scheme='gold')
KIT_M2 = dict(coups_sol=['coup_de_poing', 'coup_de_pied'], coups_air=['coup_de_pied_vole'], lanceur='uppercut',
              smash='coup_de_pied_plongeant', garde='idle', touche='touche', projete='projete', a_terre=('projete', 1),
              se_releve='se_releve', course='court', saut='decolle', chute='tombe', atterrit='atterrit',
              derape=('atterrit', 0), charge=('activation', 0), rayon='tir_canon_bras', essouffle='a_genoux', vol='vol_avant',
              matiere='metal', scheme='red')


# ================================================================================================ effets de la scène
def _P(cam, x0, pts, y0=0.0):
    return np.array([cam.w2s(x0 + a, y0 + b) for a, b in pts], np.float32)


@_fx.fx('r_s17_lampe')
def _lampe(dst, cam, age, dur, seed, p):
    """LAMPADAIRE au premier plan (même dessin que ceux du décor) : mât, socle, tête, lampe allumée. p : x, h, allume ⏱ (0..1)"""
    age = float(age); z = cam.z
    x = float(p.get('x', 0.0)); h = float(p.get('h', 100.0))
    on = float(X2._kf(p, 'allume', age, 1.0))
    c_mat, c_tete, c_hi = X2._c3('#3a3f48'), X2._c3('#2c3038'), X2._c3('#6a7078')
    noir = (16.0, 13.0, 13.0); lw = max(1.0, 0.32 * z)
    socle = _P(cam, x, [(-3.2, 0), (3.2, 0), (2.5, 9), (-2.5, 9)])
    mat = _P(cam, x, [(-1.45, 8), (1.45, 8), (1.15, h - 1.5), (-1.15, h - 1.5)])
    tete = _P(cam, x, [(-6.5, h + 5), (6.5, h + 5), (4.4, h - 2), (-4.4, h - 2)])
    lampe = _P(cam, x, [(-3.8, h - 3.4), (3.8, h - 3.4), (3.8, h - 1.4), (-3.8, h - 1.4)])
    lum = X2._c3('#ffd9a0')
    if on > 0.02:                                            # cône de lumière très doux vers le sol
        fill_poly(dst, _P(cam, x, [(-3.5, h - 3), (3.5, h - 3), (26, 0), (-26, 0)]), lum, 0.07 * on, blur=6.0 * z / 4.0, additive=True)
    for poly, col in ((socle, c_tete), (mat, c_mat), (tete, c_tete)):
        fill_poly(dst, poly, col, 1.0)
        line_mask_draw(dst, [np.vstack([poly, poly[:1]])], noir, width=lw, alpha=0.9, blur=0.0, additive=False)
    line_mask_draw(dst, [_P(cam, x, [(0.45, 10), (0.35, h - 3)])], c_hi, width=max(1.0, 0.35 * z), alpha=0.75, blur=0.0, additive=False)
    line_mask_draw(dst, [_P(cam, x, [(-5.6, h + 4.2), (5.6, h + 4.2)])], c_hi, width=max(1.0, 0.3 * z), alpha=0.6, blur=0.0, additive=False)
    fill_poly(dst, lampe, tuple(float(v) * (0.35 + 0.65 * on) for v in lum), 1.0)
    if on > 0.02:
        lx, ly = cam.w2s(x, h - 2.4)
        X2._sglow(dst, lx, ly, 15.0 * z, 9.0 * z, lum, 0.42 * on, p=1.6)
        X2._sglow(dst, lx, ly, 5.0 * z, 2.5 * z, (235.0, 245.0, 255.0), 0.55 * on, p=1.3)


_MORCEAUX = [   # (dx, polygone local, couleur) : la carcasse du Metallix 02 éparpillée au sol
    (-10.0, [(-6, 0), (-7, 4), (-13, 5.5), (-6, 7), (-3, 9.5), (-5.5, 14), (0, 9.8), (4, 8.6), (10, 10.5), (6.5, 5), (6.5, 0)], '#3346b0'),
    (-8.5, [(0, 1), (5, 1), (5, 5.2), (1, 6)], '#c8ccd8'),
    (22.0, [(-7.5, 0), (7.5, 0), (6.4, 6.4), (-6, 7.2)], '#2f40a0'),
    (22.0, [(-3, 1.6), (3, 1.6), (2.6, 5.4), (-2.6, 5.6)], '#c8ccd8'),
    (49.0, [(-9, 0), (9, 0), (9, 2.6), (-9, 3.3)], '#3346b0'),
    (59.5, [(0, 0), (4.6, 0), (4.8, 3.6), (0.4, 4.4)], '#d0d4dc'),
    (-33.0, [(-4.5, 0), (5, 0), (5, 2.8), (-4.5, 2.8)], '#3346b0'),
    (-26.0, [(-2, 0), (6.5, 0), (6.5, 3.4), (0, 4.2)], '#c42818'),
    (8.0, [(-2.2, 0), (2.6, 0), (0.2, 3.4)], '#8a90a0'),
    (35.0, [(-1.8, 0), (2.4, 0), (1.2, 2.6)], '#3346b0'),
    (68.0, [(-2.6, 0), (2.2, 0), (-0.4, 2.2)], '#8a90a0'),
    (-48.0, [(-2.0, 0), (2.8, 0), (0.6, 3.0)], '#2f40a0'),
    (-58.0, [(-1.4, 0), (1.8, 0), (0.0, 1.8)], '#8a90a0'),
]


@_fx.fx('r_s17_morceaux')
def _morceaux(dst, cam, age, dur, seed, p):
    """MORCEAUX du Metallix 02 (tête à pointes, plastron, bras, jambe et chaussure rouge, éclats) posés au sol. p : x, sombre"""
    z = cam.z; x = float(p.get('x', 0.0)); sombre = float(p.get('sombre', 0.72))
    noir = (14.0, 11.0, 11.0); lw = max(1.0, 0.3 * z)
    for dx, poly, col in _MORCEAUX:
        pts = _P(cam, x + dx, poly)
        c = tuple(float(v) * sombre for v in X2._c3(col))
        fill_poly(dst, pts, c, 1.0)
        line_mask_draw(dst, [np.vstack([pts, pts[:1]])], noir, width=lw, alpha=0.95, blur=0.0, additive=False)
    ex, ey = cam.w2s(x - 6.5, 4.2)                           # œil éteint (rouge sombre), qui grésille parfois
    vif = 0.55 + 0.45 * (1.0 if (int(age) // 3) % 23 == 0 else 0.0)
    X2._sglow(dst, ex, ey, 1.6 * z, 1.1 * z, X2._c3('#b01810'), vif, p=1.4)
    cx, cy = cam.w2s(x + 22.0, 3.4)                          # câbles arrachés du plastron
    r = rng(seed * 7 + 3); segs = []
    for k in range(4):
        a = math.radians(30 + 35 * k + 8 * r.random())
        segs.append(np.array([(cx, cy), (cx + math.cos(a) * 5.5 * z, cy - math.sin(a) * 3.2 * z)], np.float32))
    line_mask_draw(dst, segs, (40.0, 40.0, 46.0), width=max(1.0, 0.35 * z), alpha=0.9, blur=0.0, additive=False)


@_fx.fx('r_s17_ecran')
def _ecran(dst, cam, age, dur, seed, p):
    """INTERFACE HOLOGRAPHIQUE de Chronox (violette, dossiers, jauge). p : x, y (centre), w, h, prog ⏱ (ouverture 0..1), jauge (0..1)"""
    age = float(age); z = cam.z
    prog = float(X2._kf(p, 'prog', age, 1.0)) * X2._env(age, dur, 0.0, 6.0)
    if prog <= 0.02: return
    x, y = float(p['x']), float(p['y']); w, h = float(p.get('w', 26.0)), float(p.get('h', 16.0)) * prog
    col = X2._c3(p.get('couleur', VIOLET)); c = tuple(float(v) for v in col)
    al = 0.85 + 0.15 * math.sin(age * 0.5)
    cadre = _P(cam, x, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], y)
    fill_poly(dst, cadre, (52.0, 18.0, 34.0), 0.45 * al)
    fill_poly(dst, cadre, c, 0.10 * al, additive=True)
    sx, sy = cam.w2s(x, y)
    X2._sglow(dst, sx, sy, w * 0.75 * z, h * 0.8 * z + 2, col, 0.22 * al, p=1.5)
    line_mask_draw(dst, [np.vstack([cadre, cadre[:1]])], c, width=max(1.5, 0.45 * z), alpha=0.95 * al, blur=1.2)
    line_mask_draw(dst, [np.vstack([cadre, cadre[:1]])], (255.0, 240.0, 245.0), width=max(1.0, 0.15 * z), alpha=0.6 * al, blur=0.0)
    if prog < 0.9: return
    segs = []
    for k in range(3):                                       # dossiers
        yy = y + h / 2 - 3.0 - 3.2 * k
        segs.append(_P(cam, x, [(-w / 2 + 2, 0), (-w / 2 + 4, 0), (-w / 2 + 4.6, -0.8), (-w / 2 + 2, -0.8)], yy))
        segs.append(_P(cam, x, [(-w / 2 + 6, -0.4), (w / 2 - 3 - 4 * ((k * 5 + seed) % 3), -0.4)], yy))
    line_mask_draw(dst, segs, c, width=max(1.0, 0.25 * z), alpha=0.85 * al, blur=0.6)
    j = float(p.get('jauge', 0.5)); yj = y - h / 2 + 2.6           # jauge : remplie à moitié
    bar = _P(cam, x, [(-w / 2 + 2, -1.1), (w / 2 - 2, -1.1), (w / 2 - 2, 1.1), (-w / 2 + 2, 1.1)], yj)
    line_mask_draw(dst, [np.vstack([bar, bar[:1]])], c, width=max(1.0, 0.25 * z), alpha=0.9 * al, blur=0.4)
    fill_poly(dst, _P(cam, x, [(-w / 2 + 2, -1.1), (-w / 2 + 2 + (w - 4) * j, -1.1), (-w / 2 + 2 + (w - 4) * j, 1.1), (-w / 2 + 2, 1.1)], yj),
              (255.0, 200.0, 235.0), 0.75 * al, additive=True)


@_fx.fx('r_s17_bouclier')
def _bouclier(dst, cam, age, dur, seed, p):
    """PROTECTION DE CHANN : panneau d'hexagones dorés translucides plaqué sur la façade de l'école (passer d= sa profondeur).
    p : x0, x1, y1 (haut), prog ⏱ (0..1, monte du sol), alpha ⏱"""
    age = float(age); z = cam.z
    prog = float(X2._kf(p, 'prog', age, 1.0))
    al = float(X2._kf(p, 'alpha', age, 1.0)) * X2._env(age, dur, 0.0, 8.0)
    if al <= 0.01 or prog <= 0.01: return
    x0, x1, y1 = float(p.get('x0', -700.0)), float(p.get('x1', 700.0)), float(p.get('y1', 300.0))
    s = float(p.get('s', 36.0)); hs = math.sqrt(3.0) * s
    al *= min(1.0, max(0.0, (150.0 - s * z) / 50.0))          # gros plans : la façade est floue au loin, le maillage s'efface
    if al <= 0.01: return
    col = X2._c3(p.get('couleur', 'or')); c = tuple(float(v) for v in col)
    ytop = prog * y1
    al *= 0.82 + 0.18 * math.sin(age * 0.23)
    fill_poly(dst, _P(cam, 0.0, [(x0, 0), (x1, 0), (x1, ytop), (x0, ytop)]), c, 0.09 * al, additive=True)
    segs = []; vifs = []
    n_i = int((x1 - x0) / (1.5 * s)) + 2; n_j = int(y1 / hs) + 2
    for i in range(n_i):
        cx = x0 + i * 1.5 * s
        for j in range(n_j):
            cy = j * hs + (hs / 2 if i % 2 else 0.0)
            if cy - s * 0.4 > ytop or cy > y1 + s * 0.3: continue
            pts = _P(cam, cx, [(s * math.cos(math.radians(60 * k)), s * 0.98 * math.sin(math.radians(60 * k))) for k in range(7)], cy)
            segs.append(pts)
            if (i * 7 + j * 13 + int(age / 3)) % 17 == 0: vifs.append(pts[:6])
    if segs:
        line_mask_draw(dst, segs, c, width=max(1.4, 0.55 * z), alpha=0.55 * al, blur=1.6)
        line_mask_draw(dst, segs, (235.0, 250.0, 255.0), width=max(0.8, 0.18 * z), alpha=0.32 * al, blur=0.0)
    for v in vifs:
        fill_poly(dst, v, c, 0.18 * al, additive=True)
    if prog < 0.995:                                         # front qui monte
        fr = _P(cam, 0.0, [(x0, ytop), (x1, ytop)])
        line_mask_draw(dst, [fr], c, width=max(3.0, 1.6 * z), alpha=0.85 * al, blur=4.0)
        line_mask_draw(dst, [fr], (255.0, 255.0, 255.0), width=max(1.2, 0.4 * z), alpha=0.9 * al, blur=0.0)


# ================================================================================================ musique
def _decode(rel):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(paths.ROOT, rel), '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)


def musique_composee(D):
    """une seule piste (kit.musique n'en prend qu'une) : They're Here (arrivée) -> ArcLight (transformation + démonstration,
    coupée sur « Stop. ») -> They're Here (après le silence). Fichier nommé par ses repères (cache de kit._musique_48k)."""
    m = D.marks
    fA, ft, ff, fs, fr, N = m['chronox'], m['trans'], m['eclat'], m['stop'], m['reprise'], D.N
    fb = ft - 15
    a0 = max(0.0, A_SAUT - fA / 30.0)
    b0 = B_ECLAT - (ff - fb) / 30.0
    nom = 's17_musique_%d_%d_%d_%d_%d_%d.wav' % (fA, ft, ff, fs, fr, N)
    p = os.path.join(paths.ROOT, 'out', 'film2', nom)
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(paths.ROOT, 'out', 'film2', 's17_musique_*.wav')) + \
                glob.glob(os.path.join(kit.WORK, 'musique', 's17_musique_*_48k.wav')):
            os.remove(old)
        SR = 48000
        A, B = _decode(MUS_A), _decode(MUS_B)
        out = np.zeros((int((N + 90) / 30.0 * SR), 2), np.float32)

        def pose(src, s0, t0, dur, db, fi, fo):
            i0 = int(s0 * SR); n = int(dur * SR); j0 = int(t0 * SR)
            seg = src[i0:i0 + n].copy(); n = len(seg)
            if n <= 0: return
            g = np.full(n, 10 ** (db / 20.0), np.float32)
            if fi > 0: g[:int(fi * SR)] *= np.linspace(0, 1, len(g[:int(fi * SR)]), dtype=np.float32)
            if fo > 0:
                k = min(n, int(fo * SR)); g[n - k:] *= np.linspace(1, 0, k, dtype=np.float32)
            n = min(n, len(out) - j0)
            out[j0:j0 + n] += seg[:n] * g[:n, None]
        pose(A, a0, 0.0, (fb + 45) / 30.0, 8.5, 0.0, 1.5)                    # They're Here : arrivée de Chronox
        pose(B, b0, fb / 30.0, (fs + 8 - fb) / 30.0, -3.5, 1.2, 0.25)        # ArcLight : transformation + démonstration
        pose(A, A_REPRISE, fr / 30.0, (N - fr) / 30.0 + 1.5, 6.5, 2.5, 1.5)  # They're Here : après « Stop. »
        import soundfile as sf
        sf.write(p, out, SR, subtype='FLOAT')
    kit.musique(D, p, debut_s=0.0, db=0.0, fondu_in=0.0, fondu_out=1.0, cles=[],
                credit="« They're Here » par Eric Matyas, www.soundimage.org (Soundimage, attribution) ; "
                       "« ArcLight » par Matthew Pablo, www.matthewpablo.com (CC-BY 3.0, OpenGameArt)")
    print('  [s17] musique : They\'re Here dès %.2f s ; ArcLight à l\'image %d (%.2f s du morceau), éclat image %d, drop image %d, '
          'coupe image %d, reprise image %d' % (a0, fb, b0, ff, ff + int(round((B_DROP - B_ECLAT) * 30)), fs, fr))


# ================================================================================================ la scène
def build(duree=110.0, final=False):
    D, S = kit.scene(duree, vue='r2:cour:siege', lumiere='crepuscule')
    F = film2.Film(D, 17)
    R = F.acteur('Erzo', x=-100, face=1, pose='neutre_garde_profil')
    L = F.acteur('Luna', x=-148, face=1, d=-6, pose='bras_croises_mefiante')
    H = F.acteur('Hanane', x=-196, face=1, d=6, pose='neutre_poings_sur_hanches')
    Dk = F.acteur('Darky', x=-248, face=1, d=10, pose='neutre')
    T = F.acteur('Sasaki', x=-296, face=1, d=-4, pose='neutre_profil')
    Ch = F.acteur('Chann', x=-340, face=1, d=12, pose='neutre')
    X = F.acteur('Chronox', x=XL, face=-1, pose='bras_croises')
    M = F.acteur('Metallix', x=XN, face=-1, cle='metallix2', pose='tombe')
    GROUPE = [R, L, H, Dk, T, Ch]
    R.sh.add_anim('releve_erzo', ['r14_6', 'r11_23', 'r11_24', 'r11_25', 'r11_26', 'r11_27'], fps=12)
    mach = S.add('darky', x=XMACH, y=0.0, face=1, name='machine_detruite')
    mach.raw('r12_1'); mach.d = DMACH; mach.rot = 12.0; mach.mul = (0.40, 0.40, 0.44); mach.shadow = False

    C = combat2.Combat(D, S, M, R, bornes=(-2500.0, 2500.0))
    C.camera(False)
    for a in (L, H, Dk, T, Ch): C.inscrit(a)
    C.regle(M, **KIT_M2)
    C.regle(R, coups_sol=['direct_gauche', 'grand_direct', 'direct_rapide_b', 'grand_direct_b', 'coup_de_pied_avant', 'uppercut_enflamme'],
            coups_air=['uppercut_tournoyant', 'grand_direct_b', 'direct_rapide_b'], lanceur='uppercut_enflamme', smash='grand_direct_b',
            scheme='fire', vitesse=18.0, garde='neutre_garde_profil', touche=('touche', 0), projete='touche', a_terre=('tombe_assis_sonne', 4),
            se_releve='releve_erzo', course='sprint', saut='bond_poing_leve', chute='chute', atterrit='atterrit', boule=('bond_poing_leve', 1),
            derape=('derape', 2), charge=('poings_entrechoques', 2), essouffle='assis_epuise')
    C.regle(L, coups_sol=['coup_de_pied_croissant_enflamme', 'balayage_et_pied_tournoyant_enflamme'], coups_air=['coup_de_pied_croissant_enflamme'],
            lanceur='coup_de_pied_croissant_enflamme', smash='coup_de_pied_croissant_enflamme', scheme='fire', vitesse=19.0, garde='en_garde',
            touche=('touche', 0), projete='projetee_en_arriere', a_terre=('a_plat_ventre', 2), se_releve=False, course='sprint',
            saut=('projetee_en_arriere', 0), chute=('projetee_en_arriere', 1), atterrit=('idle', 0), boule=('projetee_en_arriere', 0),
            derape=('derape', 1), charge=('flammes_dans_les_mains_3_4', 3), rayon=('lance_boule_de_feu', 5), essouffle='en_garde')
    C.regle(H, coups_sol=['eclair_du_doigt'], garde='genoux_flechis', touche='touchee', projete='touchee', a_terre='ko_face_contre_terre',
            se_releve=False, course='court', atterrit=False, boule=False, derape='genoux_flechis', essouffle='accroupie', scheme='green',
            vitesse=26.0)
    C.regle(T, garde='garde_combat', touche=('touche_renverse_crie', 0), projete=('projete_et_culbute', 1), a_terre='assis_sonne_blesse',
            se_releve=False, course='court', atterrit=False, boule=False, derape='garde_combat', rayon='trois_quarts_bras_tendu',
            essouffle='epuise_plie_en_deux', scheme='gold')
    C.regle(Dk, garde='neutre', touche=('touche', 0), projete=('projete', 0), course='marche_mains_jointes', se_releve=False, atterrit=False,
            boule=False)
    C.regle(Ch, garde='neutre', touche='touchee', course='court', se_releve=False, atterrit=False, boule=False, scheme='gold')
    COUL = combat2.COUL
    DORE = decor2.variante('cour', 'dore', 'siege')
    st = dict(etinc=True, vib=dict(on=False, u=0.0), auras=[], lampe=None)

    # ---------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw):
        return C.son(nom, vol, **kw)

    def garde(e):
        for q in (e if isinstance(e, (list, tuple)) else [e]):
            if isinstance(q, dict): q['keep'] = True
        return e

    def ambiance():                                       # vent de la cour + crépitement de la machine en feu, tout du long
        while True:
            kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.26, dur=24.0, fi=1.5, fo=1.5)
            kit.sfx(D, 'puissance/feu/crepitement_01', 0.13, at=XMACH, dur=24.0, fi=1.0, fo=1.5)
            yield 690

    def fumees():                                         # la carcasse grésille et fume ; la machine de Darky brûle doucement
        k = 0
        while True:
            if st['etinc']:
                dx = (-10.0, 22.0, 49.0, -30.0)[k % 4]
                D.fx('r_poussiere', 70, 'over', x=XP + dx, y=4.0, n=4, taille=6.0, couleur='fumee', dir=95.0, ouverture=25.0, vitesse=0.45,
                     montee=0.35, alpha=0.42)
                if k % 3 == 1:
                    C.effet('etincelles', XP + dx, 5.0, 0.3, 'gold', 90.0, spread=120)
                    if k % 6 == 1: son('puissance/electricite/gresillement_01', 0.16, at=XP)
            D.fx('r_poussiere', 80, 'over', x=XMACH + 4, y=14.0, n=4, taille=9.0, couleur='fumee', dir=92.0, ouverture=20.0, vitesse=0.5,
                 montee=0.4, alpha=0.5, d=DMACH)
            k += 1
            yield 34

    def vibre():                                          # #14 : il vibre, l'armure vire progressivement à l'or, les yeux s'allument
        v = st['vib']
        while v['on']:
            u = v['u']
            M.jit = 0.3 + 1.6 * u
            M.mul = (1.0 - 0.55 * u, 1.0 - 0.05 * u, 1.0 + 0.25 * u)
            M.add = (0.0, 38.0 * u, 95.0 * u)
            M.eyes = dict(amt=0.25 + 0.95 * u, color='#ffd24a', r=1.5 + 0.6 * u)
            yield 1

    def deplace(a, dx, dur, dd=0.0, pose=None):          # petit recul (souffle de l'aura), tâche
        def g():
            if pose: a.pose(pose)
            x0, d0 = a.x, a.d
            for i in range(1, dur + 1):
                u = 1 - (1 - i / dur) ** 3
                a.x = x0 + dx * u; a.d = d0 + dd * u
                yield 1
        return S.act(a, g())

    def course(a, v, n, frein=0):                         # le perso court (tâche) puis freine
        def g():
            a.y = 0.0; C._joue(a, 'run', fps=24, loop='loop', air=False)
            C._sillage(a, n, 2, 0.35)
            for _ in range(n):
                a.x += a.face * v
                yield 1
            if frein:
                C._pose(a, 'skid', air=False)
                for i in range(frein):
                    a.x += a.face * v * 0.45 * (1 - i / frein)
                    yield 1
        return S.act(a, g())

    def vol_ecole(a, xt, yt, pose, vitre=False, n=17, arc=26.0):
        """projeté DANS l'école : il file en profondeur jusqu'à la façade (trou dans le mur / vitre), puis disparaît"""
        def g():
            a.pose(*pose) if isinstance(pose, tuple) else a.pose(pose)
            a.trail_n = 4; a.trail_alpha = 0.45; a.trail_step = 1
            son('whoosh3', 0.7, at=a)
            x0, y0 = a.x, a.y
            for i in range(1, n + 1):
                u = i / n
                a.x = x0 + (xt - x0) * u; a.y = y0 + (yt - y0) * u + arc * u * (1 - u); a.d = 552.0 * u ** 1.3
                yield 1
            a.trail_n = 0
            if vitre: decor2.degat(D, xt, 'vitre', 30.0, y=yt)
            decor2.degat(D, xt, 'mur', 30.0, y=yt); decor2.choc(D, xt, yt, 1.0, profondeur=555.0)
            C.effet('choc', xt, yt, 1.1, 'white', 180.0, d=548.0); C.effet('debris', xt, yt, 1.2, d=546.0)
            C.effet('poussiere', xt, yt - 6, 1.2, d=545.0); C.effet('poussiere', xt, 6.0, 0.9, d=540.0)
            son('mur', 1.0, at=xt, coup=4); son('debris', 0.8, at=xt)
            if vitre: son('puissance/verre/verre_fracas_01', 0.7, at=xt)
            else: son('puissance/verre/verre_brise_03', 0.5, at=xt)
            son('puissance/debris/effondrement_beton_02', 0.55, at=xt, dur=2.4, fo=0.8)
            C.rig.coup(-1.0, 0.0, 0.8)
            yield 2
            a.visible = False; a.d = 0.0
        return S.act(a, g())

    def eclair_hanane(k):
        """un éclair d'Hanane : il part de son doigt, se heurte à l'aura et s'y disperse en arcs"""
        H.play('eclair_du_doigt', fps=14, loop='once')
        yield 2
        hx, hy = C._bouche(H)
        cx, cy = M.x, M.y + M.mid
        a = math.radians((-14.0, 12.0, -2.0)[k % 3])
        ex, ey = cx - sgn(cx - hx) * 31.0 * math.cos(a), cy + 31.0 * math.sin(a)
        D.fx('r_eclair', 9, 'over', x=hx, y=hy, x2=ex, y2=ey, couleur='vert', branches=3, epaisseur=0.6)
        decor2.lumiere(D, (hx + ex) / 2, hy, '#3cd040', 0.9, 260.0, 8)
        son('eclair', 0.85, at=H); son('puissance/electricite/arc_electrique_0%d' % (1 + k % 3), 0.6, at=M)
        yield 3
        D.fx('r_eclair', 14, 'over', x=cx, y=cy, r=36.0, n=6, couleur='vert', epaisseur=0.5)
        C.effet('etincelles', ex, ey, 0.6, 'green', 180.0 if hx < cx else 0.0, spread=200)
        C.effet('onde', cx, cy, 0.5, 'gold')
        son('puissance/electricite/gresillement_02', 0.45, at=M, dur=0.6, fo=0.2)
        M.jit = 0.4

    # ================================================================ la scène
    def main():
        # ---- état de la cour après le combat précédent (s16)
        decor2.degat(D, XP, 'cratere', 46.0); decor2.degat(D, XP - 74, 'fissure', 32.0); decor2.degat(D, XP + 96, 'fissure', 26.0)
        decor2.degat(D, -300.0, 'fissure', 34.0); decor2.degat(D, XMACH + 40, 'brulure', 70.0); decor2.degat(D, 150.0, 'fissure', 22.0)
        garde(D.fx('r_s17_morceaux', 100000, 'under', x=XP))
        st['lampe'] = garde(D.fx('r_s17_lampe', 100000, 'under', x=XL, h=HL))
        garde(D.fx('r_lueur', 100000, 'under', x=XL, y=0.0, r=46.0, couleur='#ffd9a0', intensite=0.32, sol=True))
        garde(D.fx('r_feu', 100000, 'over', mode='foyer', x=XMACH + 6, y=10.0, l=6.0, h=12.0, fumee=True, intensite=0.6, d=DMACH))
        X.warp(XL, HL + 5.0); X.shadow = False; X.face = -1; X.pose('bras_croises')
        M.visible = False
        D.go(ambiance(), 'real'); D.go(fumees(), 'real')

        # ============================================================ #0 : les morceaux ; la caméra remonte jusqu'à Chronox
        kit.plan_large(D, XP + 6, z=6.4, pieds=0.66, duree=130, pousse=1.03, label='les morceaux du Metallix 02')
        son('puissance/debris/retombee_debris_03', 0.35, at=XP)
        yield 40
        C.effet('etincelles', XP - 8, 6.0, 0.5, 'gold', 80.0, spread=140); son('puissance/electricite/arc_electrique_02', 0.35, at=XP)
        D.cam.to(72, 'io', cx=XL - 36, cy=HL + 2, z=5.2)
        yield 64
        D.mark('chronox')
        yield 44
        kit.plan_groupe(D, *GROUPE, label='le groupe face à Chronox')
        yield 42
        # ============================================================ #1–2
        kit.gros_plan(D, R); yield from F.L(1, pose='serieux_3_4')
        yield from F.L(2, cadre='gros', pose='bras_croises_mefiante')
        # ============================================================ #3 : il descend tranquillement
        kit.plan_large(D, XL - 64, z=3.7, pieds=0.88, duree=150, pousse=1.03, label='Chronox descend')
        yield 12
        X.shadow = True
        X.play('saute', fps=10, loop='once'); son('whoosh1', 0.35, at=X)
        vy, tombe = 2.2, False
        while True:
            X.x -= 1.3; X.y += vy; vy -= 0.30
            if vy < 0 and not tombe:
                tombe = True; X.play('tombe', fps=10, loop='once')
            if X.y <= 0.0:
                X.y = 0.0; break
            yield 1
        X.play('atterrit', fps=10, loop='once')
        C.effet('poussiere', X.x, 0.0, 0.45); decor2.choc(D, X.x, 0.0, 0.25)
        son('combat/pas/atterrissage_beton_01', 0.6, at=X)
        yield 9
        X.pose('neutre')
        yield 14
        X.play('marche_lente', fps=8, loop='loop')
        D.cam.to(66, 'lin', cx=X.x - 60 - 50)
        for i in range(66):
            X.x -= 0.9
            if i % 15 == 7: son('combat/pas/pas_dur_0%d' % (1 + (i // 15) % 4), 0.45, at=X)
            yield 1
        X.pose('main_hanche')
        yield 10
        # ============================================================ #4–6
        kit.champ(D, X, R); yield from F.L(4, pose='main_hanche')
        kit.gros_plan(D, Dk); yield from F.L(5, pose='surprise_main_tendue')
        kit.gros_plan(D, X); yield from F.L(6, geste='parle_geste', fps=8, apres='bras_croises')
        # ============================================================ #7–9 : l'interface
        kit.gros_plan(D, X, taille=0.75, tete=0.26, label='il ouvre une interface')
        X.pose('presentation')
        ecran = D.fx('r_s17_ecran', 400, 'over', x=X.x - 26.0, y=X.y + 16.0, w=22.0, h=12.0, prog=[(0, 0.0), (7, 1.0)], jauge=0.5)
        son('tech/scan/scanner_rapide_01', 0.45, at=X, dur=1.2, fo=0.3); son('tech/bips/bip_appareil_02', 0.5, at=X)
        decor2.lumiere(D, X.x - 26, X.y + 16, VIOLET, 0.5, 90.0, 60)
        yield 18
        F.carte(8, style='sombre', pos='haut', son='tech/bips/bip_appareil_01')
        yield 34
        yield from F.L(9, pose='presentation')
        D.stop_fx(ecran, 6); son('tech/bips/bip_appareil_03', 0.35, at=X)
        X.pose('bras_croises')
        # ============================================================ #10–11 : le sourire d'Hanane disparaît
        kit.gros_plan(D, H, label="le sourire d'Hanane disparaît")
        H.pose('neutre_poings_sur_hanches')
        yield 28
        H.pose('regard_en_coin')
        yield 16
        yield from F.L(11, pose='regard_en_coin')
        # ============================================================ #12 : une deuxième silhouette tombe du ciel
        kit.plan_large(D, X.x + 34, z=3.5, pieds=0.88, duree=110, pousse=1.03, label='la nouvelle unité tombe du ciel')
        son('puissance/grondements/passage_puissant_01', 0.6, at=XN, dur=1.6, fo=0.4)
        yield 14
        M.warp(XN, 330.0); M.visible = True; M.face = -1; M.pose('tombe'); M.trail_n = 4; M.trail_alpha = 0.4; M.trail_step = 1
        son('whoosh3', 0.8, at=M)
        vy = -9.0
        while M.y > 0.0:
            M.y = max(0.0, M.y + vy); vy -= 1.0
            yield 1
        M.trail_n = 0
        M.play('atterrit', fps=8, loop='once')
        C._crash(M.x, 0.9); decor2.degat(D, M.x, 'cratere', 32.0)
        son('tech/pas_robot/robot_ecrase_sol_01', 0.9, at=M); son('puissance/debris/retombee_debris_02', 0.5, at=M)
        D.cam.shake(8.0, 10)
        yield 16
        M.pose('idle'); M.eyes = dict(amt=0.9, color='#ff2a1a', r=1.5)
        son('tech/servos/mecanisme_robot_04', 0.5, at=M)
        yield 12
        for a, p_ in ((R, 'neutre_garde_profil'), (L, 'en_garde'), (H, 'genoux_flechis'), (Dk, 'bras_ballants'), (T, 'garde_combat'), (Ch, 'choc')):
            a.pose(p_)
        kit.plan_groupe(D, *GROUPE, label='le groupe se met en garde')
        yield 32
        # ============================================================ #13
        kit.gros_plan(D, X); yield from F.L(13, pose='griffe_levee', apres='main_hanche')
        # ============================================================ #14–16 : transformation
        kit.plan_large(D, (X.x + M.x) / 2 + 6, z=4.5, pieds=0.84, duree=150, pousse=1.07, label='le limiteur saute')
        D.mark('trans'); st['etinc'] = False
        st['vib']['on'] = True; D.go(vibre(), 'act')
        fiss = []

        def progres():                                    # vibration, énergie aux articulations, sol qui se fissure
            for i in range(72):
                st['vib']['u'] = min(1.0, i / 66.0)
                if i % 7 == 3:
                    for (dx, dy) in ((-6, 13), (6, 13), (-7, 24), (7, 24), (0, 30)):
                        if (i + dx) % 2 == 0: C.effet('etincelles', M.x + dx, M.y + dy, 0.35 + 0.3 * i / 72, 'gold', 90.0 + 12 * dx, spread=90)
                if i in (14, 34, 54):
                    k = (14, 34, 54).index(i)
                    fiss.append(garde(D.fx('r_fissure', 100000, 'under', x=M.x + (-18, 22, 2)[k], y=0.0, r=22.0 + 9 * k, n=6 + k,
                                           lueur='or', lueur_duree=80)))
                    son('craque', 0.6, at=M); decor2.degat(D, M.x + (-18, 22, 2)[k], 'fissure', 18.0 + 8 * k)
                if i == 40:
                    F.info(LAB_UI, F.texte(15), style='sombre', pos='haut', dur=96); son('tech/bips/acces_refuse_buzzer_01', 0.45)
                yield 1
        kit.maintenant(D, progres())
        son('tech/machines/gros_interrupteur_industriel_01', 0.6, at=M)

        def change():
            st['vib']['on'] = False
            M.mul = None; M.add = None; M.jit = 0.0
            C.devient(M, 'supermetallix', **KIT_SM)
            M.face = -1; M.pose('pose_de_combat')
            M.eyes = dict(amt=1.0, color='#ffd24a', r=1.8)
            D.mark('eclat')
            F.info(LAB_UI, F.texte(16), style='sombre', pos='haut', slot=1, dur=84)
            D.ui('big_text', 50, text=F.texte(16).rstrip('.'), y=kit.H * 0.80, size=124, fill='#ffd24a', stroke=9)
            son('tech/notifications/ding_instrument_grave_01', 0.5)

        au = yield from C.transformation(M, dur=72, scheme='gold', change=change, niveau=1.3, ralenti=False)
        garde(au); st['auras'] += list(au if isinstance(au, (list, tuple)) else [au])
        ff = D.marks['eclat']
        kit.gros_plan(D, M, taille=0.95, label='Super Metallix')
        son('tech/servos/mecanisme_robot_05', 0.5, at=M)
        yield 24
        kit.plan_large(D, 130.0, z=3.3, pieds=0.88, duree=110, pousse=0.97, label="l'aura se déploie")
        yield from C.jusqua(ff + int(round((B_DROP - B_ECLAT) * 30)) - 4)
        # ============================================================ #17 : une gigantesque aura dorée se déploie
        M.play('cri_de_puissance', fps=6, loop='once')
        yield 4
        D.mark('aura')
        D.flash(5, alpha=0.75); D.cam.shake(14.0, 22)
        g1 = garde(D.fx('r_aura', 100000, 'under', attach=M, h=92.0, l=34.0, couleur='or', intensite=[(0, 0.2), (8, 1.5), (40, 0.6)], eclairs=3,
                        fadein=6))
        g2 = garde(D.fx('r_aura', 100000, 'over', attach=M, h=84.0, l=30.0, couleur='or', intensite=[(0, 0.2), (8, 1.0), (40, 0.3)],
                        devant=1.0, etincelles=0, fadein=6))
        st['auras'] += [g1, g2]
        garde(D.fx('r_aura', 40, 'under', attach=M, h=160.0, l=62.0, couleur='or', intensite=[(0, 0.3), (6, 1.6), (40, 0.0)], eclairs=4,
                   fadeout=16))
        C.effet('onde', M.x, M.y + 20, 2.6, 'gold'); C.effet('onde', M.x, 0.0, 2.4, sol=True)
        C.effet('poussiere', M.x - 40, 0.0, 1.4, sens=-1); C.effet('poussiere', M.x + 40, 0.0, 1.4, sens=1)
        C.effet('debris', M.x, 2.0, 1.3); C.effet('vent', 0, 0, 1.2, 'gold', 180.0, dur=26)
        decor2.choc(D, M.x, 20.0, 1.0, rayon=700.0); decor2.lumiere(D, M.x, 40.0, COUL['gold'], 1.4, 700.0, 40)
        a0 = D.f - st['lampe']['t0']
        D.fx_set(st['lampe'], allume=[(a0, 1.0), (a0 + 2, 0.15), (a0 + 4, 0.9), (a0 + 6, 0.05), (a0 + 9, 0.8), (a0 + 12, 1.0)])
        son('explosion2', 0.9, at=M); son('onde', 0.9, at=M); son('souffle', 0.8, at=M); son('puissance/vent/rafale_01', 0.7)
        son('puissance/charge/aura_01', 0.5, at=M, dur=16.0, fi=0.5, fo=2.0)
        moves.mix_to(S, DORE, 0.22, 40)
        for a, dx, pz in ((R, -10, 'neutre_garde_profil'), (L, -12, 'en_garde'), (H, -9, 'genoux_flechis'), (Dk, -14, 'bras_ballants'),
                          (T, -12, 'garde_combat'), (Ch, -10, 'choc')):
            deplace(a, dx, 10, pose=pz)
        yield 10
        M.pose('pose_de_combat')
        yield 22
        # ============================================================ #18 : démonstration (continue)
        C.camera(True, coupe=True); C.sujets(M, R, meneur=M); C.rig.zmin = 3.1
        for a in GROUPE: a.d = 0.0
        # -- Erzo fonce : Super Metallix apparaît devant lui et le frappe
        R.face = 1; course(R, 13.0, 9, frein=6); son('dash', 0.6, at=R)
        yield 7
        yield from C.teleport(M, devant=R, ecart=40.0)
        yield from C.frappe(M, R, 'coup_de_poing', pw=5, ralenti='fort!', reaction=dict(kind='envol', vx=26.0, vy=7.0, fin='sol', releve=False),
                            recup=3)
        yield 12
        # -- Luna tente de l'intercepter : esquivée, renvoyée de l'autre côté
        C.sujets(M, L, meneur=M)
        M.look(L); C._pose(M, 'guard')
        L.face = 1
        n_l = max(3, int((M.x - 58.0 - L.x) / 15.0))
        tl = course(L, 15.0, n_l); son('dash', 0.5, at=L)
        yield from D.join(tl)
        yield from C.esquive(M, L, 'coup_de_pied_croissant_enflamme', sens='dos')
        yield from C.contre(M, L, 'coup_de_pied_b', pw=4, reaction=dict(kind='envol', vx=30.0, vy=7.5, fin='sol', releve=False), recup=4)
        yield 10
        # -- Hanane : plusieurs éclairs, dispersés par l'aura
        C.sujets(M, H, meneur=H)
        M.look(H); M.pose('bras_croises')
        H.look(M)
        for k in range(3):
            yield from eclair_hanane(k)
            yield 6
        M.play('cri_de_puissance', fps=8, loop='once')                    # l'aura pulse et la repousse
        C.effet('onde', M.x, M.y + M.mid, 1.6, 'gold'); decor2.lumiere(D, M.x, 30.0, COUL['gold'], 1.0, 300.0, 10)
        son('onde', 0.8, at=M); son('souffle', 0.6, at=M); D.cam.shake(6.0, 8)
        deplace(H, -22.0, 9, dd=18.0, pose='touchee')
        C.effet('poussiere', H.x, 0.0, 0.6, sens=-1)
        yield 10
        H.pose('genoux_flechis')
        M.pose('pose_de_combat')
        yield 4
        # -- Darky et Sasaki projetés à l'intérieur de l'école
        C.sujets(M, Dk, meneur=M)
        Dk.look(M); T.look(M)
        yield from C.frappe(M, Dk, 'coup_de_pied', pw=4, reaction='aucune', recup=2)
        vol_ecole(Dk, -470.0, 48.0, ('projete', 0))
        C.sujets(M, T, meneur=M)
        yield from C.frappe(M, T, 'coup_de_poing', pw=4, reaction='aucune', recup=3)
        tv = vol_ecole(T, -330.0, 132.0, ('projete_et_culbute', 1), vitre=True, arc=34.0)
        C.rig.meneur = T
        yield from D.join(tv)
        # -- le bâtiment tremble : la façade commence à s'effondrer
        son('puissance/debris/effondrement_beton_01', 0.7, at=-400.0, dur=3.0, fo=1.0); son('grondement', 0.6, at=-400.0, dur=2.0, fo=0.6)
        D.cam.shake(5.0, 26)
        chutes = []
        for k, (xx, yy) in enumerate(((-520, 250), (-380, 280), (-250, 230), (-450, 170), (-300, 290))):
            chutes.append(D.fx('r_debris', 46, 'over', x=float(xx), y=float(yy), n=7, force=1.4, dir=-90.0, ouverture=40.0, g=0.35, sol=0.0,
                               matiere='beton', taille=4.0, d=556.0, delay=3 * k))
            chutes.append(D.fx('r_poussiere', 50, 'over', x=float(xx), y=float(yy), n=6, taille=14.0, couleur='beton', dir=-80.0, vitesse=0.8,
                               alpha=0.6, d=556.0, delay=3 * k))
        yield 14
        # ============================================================ #19 (suite) : Chann protège l'école
        C.camera(False)
        Ch.face = 1; Ch.d = 0.0
        kit.plan_large(D, -300.0, z=3.45, pieds=0.92, duree=80, pousse=1.03, label="Chann protège l'école")
        Ch.play('appelle_deux_mains', fps=10, loop='once')
        son('puissance/teleportation/magie_resonance_01', 0.7, at=Ch, dur=3.0, fo=1.0)
        yield 6
        bouclier = garde(D.fx('r_s17_bouclier', 100000, 'under', x0=-700.0, x1=700.0, y1=300.0, prog=[(0, 0.0), (22, 1.0)], d=548.0))
        decor2.lumiere(D, Ch.x, 30.0, COUL['gold'], 0.8, 260.0, 30)
        son('puissance/teleportation/magie_scintille_02', 0.6)
        yield 22
        for e in chutes: D.stop_fx(e, 6)
        son('puissance/teleportation/magie_scintille_05', 0.45)
        yield 18
        # ============================================================ #20 : la charge géante
        H.pose('leve_la_tete')
        XS = -40.0
        kit.plan_large(D, XS + 70.0, z=2.95, pieds=0.90, duree=110, pousse=1.10, label='la charge géante')
        M.face = 1
        M.pose('decolle'); son('tp_out', 0.4, at=M); son('puissance/charge/montee_puissance_04', 0.8, at=M, dur=4.6, fo=0.4)
        x0 = M.x
        C.effet('poussiere', M.x, 0.0, 1.0); C.effet('onde', M.x, 0.0, 1.0, sol=True)
        for i in range(1, 23):
            u = 1 - (1 - i / 22) ** 2
            M.x = x0 + (XS - x0) * u; M.y = 112.0 * u
            yield 1
        M.pose('pointe_vers_le_haut')
        top = M.y + M.sh.stand_h + 4.0
        NCH = 96
        sphere = D.fx('r_boule', NCH + 30, 'over', x=M.x - 1.0 * M.face, y=top + 6, r=[(0, 3.0), (NCH, 62.0)], couleur='or', aspire=40, eclairs=6,
                      puissance=[(0, 0.6), (NCH, 1.6)], sol=0.0, fadein=4)
        son('charge', 0.8, at=M, dur=NCH / 30.0 + 0.4, fo=0.3); son('grondement', 0.7, dur=NCH / 30.0 + 0.6, fi=0.3, fo=0.3)
        son('puissance/vent/vent_continu_01', 0.55, dur=NCH / 30.0 + 0.5, fi=0.5, fo=0.3)
        son('puissance/electricite/bourdonnement_ht_02', 0.4, at=M, dur=NCH / 30.0, fi=0.5, fo=0.3)
        moves.mix_to(S, DORE, 0.55, 60)
        vent = D.fx('r_vent', NCH, 'over', dir=0.0, n=22, alpha=0.3, couleur='or', fadein=10)
        D.cam.to(NCH, 'io', cy=150.0)
        for i in range(NCH):
            u = i / NCH
            C.rig.trem = 0.0
            r_ = 3.0 + 59.0 * u
            if i % 9 == 0:
                D.cam.shake(1.5 + 5.0 * u, 9)
                for xx in (-260.0, -140.0, 60.0, 160.0):
                    D.fx('r_debris', 70, 'over', x=xx + 30 * ((i // 9) % 3), y=1.0, n=4, force=1.6, dir=90.0, ouverture=30.0, g=-0.03, sol=-1000.0,
                         matiere='beton', taille=3.0)
            if i % 12 == 5:
                C.effet('eclair', M.x, top + 6 + r_, 0.6 + 0.6 * u, 'gold', 30.0 * i)
                decor2.lumiere(D, M.x, top, COUL['gold'], 0.8 + 0.6 * u, 300.0 + 400.0 * u, 12)
            if i in (30, 60):
                decor2.degat(D, M.x + (-60 if i == 30 else 70), 'fissure', 40.0); C.effet('poussiere', M.x, 0.0, 1.0)
            if i == 40:
                Ch.pose('choc')
            yield 1
        # ============================================================ #21–22 : « Stop. » — il s'immobilise instantanément
        D.mark('stop')
        kit.gros_plan(D, X, label='Stop.')
        X.face = -1
        yield from F.L(21, pose='halte_paume')
        D.mark('reprise0')
        kit.plan_large(D, XS + 70.0, z=2.95, pieds=0.90, duree=80, pousse=1.02, label="il s'immobilise")
        D.stop_fx(vent, 0)
        ag = D.f - sphere['t0']
        D.fx_set(sphere, r=[(ag, 62.0), (ag + 7, 0.0)], puissance=[(ag, 1.6), (ag + 7, 0.0)])
        son('puissance/charge/descente_puissance_01', 0.7, at=M)
        C.stop(st['auras'], 10)
        moves.mix_to(S, DORE, 0.0, 26)
        yield 8
        D.stop_fx(sphere, 0)
        yield 26
        D.mark('reprise')
        D.stop_fx(bouclier, 30); Ch.pose('neutre'); son('puissance/teleportation/magie_scintille_03', 0.35)
        # ============================================================ #23–25
        kit.gros_plan(D, X); yield from F.L(23, pose='reflexion', apres='main_hanche')
        kit.plan_large(D, (M.x + X.x) / 2, z=3.6, pieds=0.86, duree=100, pousse=1.03, label='il abaisse ses bras')
        M.pose('vol_stationnaire')
        y0 = M.y
        for i in range(1, 19):
            M.y = y0 * (1 - (i / 18) ** 1.5)
            yield 1
        M.y = 0.0
        M.play('atterrit', fps=8, loop='once'); C.effet('poussiere', M.x, 0.0, 0.5); son('combat/pas/reception_lourde_01', 0.6, at=M)
        yield 10
        C.devient(M, 'metallix2', **KIT_M2)
        M.face = -1; M.pose('idle')
        D.flash(3, alpha=0.4); son('puissance/charge/descente_puissance_02', 0.6, at=M); son('tech/servos/mecanisme_robot_05', 0.5, at=M)
        for i in range(36):
            u = 1 - i / 36
            M.mul = (1.0 - 0.55 * u, 1.0 - 0.05 * u, 1.0 + 0.25 * u); M.add = (0.0, 38.0 * u, 95.0 * u)
            M.eyes = dict(amt=0.5 + 0.5 * u, color='#ffd24a' if u > 0.5 else '#ff2a1a', r=1.5)
            yield 1
        M.mul = None; M.add = None
        yield 14
        kit.gros_plan(D, X); yield from F.L(25, pose='regarde_de_haut', apres='main_hanche')
        # ============================================================ #26 : il s'avance vers Erzo
        X.face = -1
        kit.plan_large(D, X.x - 50, z=3.6, pieds=0.86, duree=80, pousse=1.02, label="il s'avance vers Erzo")
        X.play('marche_lente', fps=8, loop='loop')
        D.cam.to(64, 'lin', cx=X.x - 50 - 58)
        for i in range(64):
            X.x -= 0.9
            if i % 15 == 7: son('combat/pas/pas_dur_0%d' % (1 + (i // 15) % 4), 0.45, at=X)
            yield 1
        # -- ellipse : Erzo se relève ; Chronox entre dans le champ
        R.visible = True; R.d = 0.0; R.face = 1; R.y = 0.0
        xr = R.x
        kit.plan_large(D, xr + 150.0, z=3.9, pieds=0.86, duree=200, pousse=1.03, label='Erzo se relève')
        R.play('releve_erzo', fps=9, loop='once'); son('combat/pas/pas_dur_02', 0.4, at=R)
        X.warp(xr + 385.0, 0.0); X.face = -1; X.play('marche_lente', fps=8, loop='loop')
        for i in range(108):
            X.x -= 0.9
            if i == 22: R.pose('neutre_garde_profil')
            if i % 15 == 7: son('combat/pas/pas_dur_0%d' % (1 + (i // 15) % 4), 0.45, at=X)
            yield 1
        X.pose('main_hanche')
        yield 12
        # ============================================================ #27
        kit.gros_plan(D, X); yield from F.L(27, pose='main_hanche')
        kit.plan_a_deux(D, R, X, label='Erzo face à Chronox')
        R.pose('neutre_garde_profil')
        yield 44
        D.mark('fin'); F.fin(); C.fin()
        yield D.N

    D.run(main())
    if final:
        musique_composee(D)
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée (et compose la musique)"""
    D = build(110.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s17 : la scène dépasse la durée prévue (marque « fin » absente)'); return D
    D = build((fin + 22) / 30.0, final=True)
    mk = D.marks
    print('  [s17] repères :', {k: v for k, v in mk.items() if not k.startswith('contact_') and not k.startswith('clash_')})
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(10, 20))
