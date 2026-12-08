"""s38 — « Ceux qui ne sont plus là » (#0–20) — FPE : Le Dernier Fondateur, acte VII. Scène de DIALOGUE recueillie.

Lieu : la cour (`cour`, état `ruine`, lumière `jour`) quelques jours plus tard : chantier de reconstruction.
  #0–1   montage : carton « Quelques jours plus tard. » ; Darky et son robot, Sasaki et son nouveau canon, Ink qui soulève une
         poutre par télékinésie (Erzo et Hanane au fond).
  #2–3   à l'écart (x 700) : Evan et Ashura devant une petite stèle (nom d'Alfa + son ancienne icône, dessinée ici) ;
         la musique devient plus calme.
  #4–18  dialogue en champ / contrechamp et gros plans (silences #10, #13, #15, #17).
  #19    Ashura dépose une fleur (dessinée ici) ; Luna arrive à côté de lui (de dos, côte à côte : la main est cachée).
  #20    Evan regarde une dernière fois l'icône et rejoint les autres.
Musique : 07_flashback_nostalgique/forget_me_not.ogg (bas sous les répliques) + oiseaux, vent, bruits de chantier réels.

  python3 -I scenes2/s38_ceux_qui_ne_sont_plus.py build | png [images…] | (rien) -> out/film2/s38.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, ui, gfx
from engine.fx import fx
from engine.gfx import W, H, hexc, fill_poly, line_mask_draw

NOM = 's38'
MP3 = 'assets/music/libres/07_flashback_nostalgique/forget_me_not.ogg'
XS = 700.0                         # la stèle d'Alfa (coin calme, à l'écart du chantier)
XA, XE = XS - 26.0, XS + 26.0      # Ashura à gauche de la stèle, Evan à droite : ils se font face par-dessus


# ================================================================================================ effets dessinés
@fx('s38_stele')
def _stele(dst, cam, age, dur, seed, p):
    """petite stèle de pierre : l'ancienne icône du serveur d'Alfa (avatar rond) et son nom gravé"""
    z = cam.z
    x = float(p['x'])
    hw, ht = 8.5, 21.0
    pts = [(x - hw, 0.0), (x + hw, 0.0), (x + hw, ht - hw)]
    for k in range(1, 12):
        a = math.pi * k / 12.0
        pts.append((x + hw * math.cos(a), ht - hw + hw * math.sin(a)))
    pts.append((x - hw, ht - hw))
    S = np.array([cam.w2s(px, py) for px, py in pts], np.float32)
    socle = np.array([cam.w2s(x - hw - 2.5, 0), cam.w2s(x + hw + 2.5, 0), cam.w2s(x + hw + 2.5, 2.2),
                      cam.w2s(x - hw - 2.5, 2.2)], np.float32)
    fill_poly(dst, socle, hexc('#6c6a66'), 1.0)
    fill_poly(dst, S, hexc('#9a9892'), 1.0)
    ombre = np.array([cam.w2s(x + hw * 0.35, 0.5), cam.w2s(x + hw, 0.5), cam.w2s(x + hw, ht - hw), cam.w2s(x + hw * 0.35, ht - 3)],
                     np.float32)
    fill_poly(dst, ombre, hexc('#7d7b76'), 0.8)
    line_mask_draw(dst, [np.vstack([S, S[:1]]), np.vstack([socle, socle[:1]])], (24, 24, 26), width=max(1.0, 0.35 * z),
                   alpha=0.9, blur=0.0, additive=False)
    # icône d'Alfa (avatar rond) encastrée
    ax, ay = cam.w2s(x, 13.2)
    d = int(max(8, 9.0 * z))
    ui.cv2_disc(dst, ax, ay, d / 2 + 0.5 * z, hexc('#3b3a38'), 1.0)
    gfx.over_pm(dst, ui.avatar_pm('alfa', d, '#2b2d31'), int(ax - d / 2), int(ay - d / 2), 0.95)
    # nom gravé
    tx, ty = cam.w2s(x, 4.6)
    ui.put_text(dst, 'ALFA', tx, ty, 'montbold', max(8, int(3.4 * z)), '#2e2d2b', stroke=0, anchor='cm', alpha=0.9)
    # la fleur déposée (#19)
    f0 = p.get('fleur')
    if f0 is not None and age >= f0:
        k = min(1.0, (age - f0) / 8.0)
        fx_, fy_ = x - hw - 3.2, 0.0
        tige = np.array([cam.w2s(fx_, fy_), cam.w2s(fx_ + 2.6, 3.0)], np.float32)
        line_mask_draw(dst, [tige], hexc('#3f8a3a'), width=max(1.0, 0.45 * z), alpha=k, blur=0.0, additive=False)
        cx, cy = cam.w2s(fx_ + 2.8, 3.3)
        for i in range(5):
            a = 2 * math.pi * i / 5 + 0.3
            ui.cv2_disc(dst, cx + math.cos(a) * 0.9 * z, cy + math.sin(a) * 0.9 * z, 0.75 * z, hexc('#f4f0f6'), k)
        ui.cv2_disc(dst, cx, cy, 0.5 * z, hexc('#f2c84b'), k)


@fx('s38_poutre')
def _poutre(dst, cam, age, dur, seed, p):
    """poutre d'acier soulevée par la télékinésie d'Ink (lueur cyan), qui monte doucement et se balance"""
    z = cam.z
    u = min(1.0, age / 90.0); u = u * u * (3 - 2 * u)
    x = float(p['x']); y = float(p.get('y0', 4.0)) + (float(p.get('y1', 60.0)) - float(p.get('y0', 4.0))) * u
    a = math.radians(6.0 * math.sin(age * 0.05) * u)
    L, e = 46.0, 3.4
    c, s = math.cos(a), math.sin(a)

    def P(dx, dy): return cam.w2s(x + dx * c - dy * s, y + dx * s + dy * c)
    poly = np.array([P(-L / 2, -e / 2), P(L / 2, -e / 2), P(L / 2, e / 2), P(-L / 2, e / 2)], np.float32)
    line_mask_draw(dst, [np.vstack([poly, poly[:1]])], hexc('#7ff0ff'), width=max(2.0, 1.6 * z), alpha=0.45 * u + 0.15,
                   blur=max(1.0, 1.2 * z), additive=True)
    fill_poly(dst, poly, hexc('#8a7a6a'), 1.0)
    for k in range(-4, 5):
        tr = np.array([P(k * 5.0, -e / 2), P(k * 5.0 + 2.5, e / 2)], np.float32)
        line_mask_draw(dst, [tr], hexc('#5a4c40'), width=max(1.0, 0.3 * z), alpha=0.9, blur=0.0, additive=False)
    line_mask_draw(dst, [np.vstack([poly, poly[:1]])], (20, 20, 22), width=max(1.0, 0.3 * z), alpha=0.9, blur=0.0, additive=False)


@fx('s38_robot')
def _robot(dst, cam, age, dur, seed, p):
    """robot de chantier de Darky : caisson rond sur chenilles, bras qui pose des briques, voyant qui clignote"""
    z = cam.z
    x = float(p['x'])
    def R(x0, y0, x1, y1, col, al=1.0):
        q = np.array([cam.w2s(x0, y0), cam.w2s(x1, y0), cam.w2s(x1, y1), cam.w2s(x0, y1)], np.float32)
        fill_poly(dst, q, hexc(col), al)
        line_mask_draw(dst, [np.vstack([q, q[:1]])], (20, 20, 22), width=max(1.0, 0.3 * z), alpha=0.9, blur=0.0, additive=False)
    R(x - 11, 0, x + 11, 5, '#3a3a40')
    R(x - 9, 5, x + 9, 20, '#c8402e')
    R(x - 6, 12, x + 6, 18, '#e9c46a')
    a = math.radians(30 + 25 * math.sin(age * 0.08))
    bx, by = x + 9, 16.0
    ex, ey = bx + 14 * math.cos(a), by + 14 * math.sin(a) - 8
    line_mask_draw(dst, [np.array([cam.w2s(bx, by), cam.w2s(ex, ey)], np.float32)], hexc('#555a60'), width=max(2.0, 1.6 * z),
                   alpha=1.0, blur=0.0, additive=False)
    R(ex - 2.5, ey - 2.5, ex + 2.5, ey + 2.0, '#9b5a3c')
    vx, vy = cam.w2s(x, 22.5)
    on = (int(age) // 12) % 2 == 0
    ui.cv2_disc(dst, vx, vy, 1.2 * z, hexc('#5cff7a' if on else '#1f5a2a'), 1.0)
    # le mur qu'il remonte (briques)
    for r in range(4):
        for k in range(3):
            xx = x + 24 + k * 7 + (3.5 if r % 2 else 0)
            R(xx, r * 4.0, xx + 6.5, r * 4.0 + 3.6, '#a0603e')


@fx('s38_canon')
def _canon(dst, cam, age, dur, seed, p):
    """le NOUVEAU canon de Sasaki, sur son affût, encore ouvert (panneau, câbles)"""
    z = cam.z
    x = float(p['x'])
    def poly(pts, col, al=1.0, trait=True):
        q = np.array([cam.w2s(a, b) for a, b in pts], np.float32)
        fill_poly(dst, q, hexc(col), al)
        if trait:
            line_mask_draw(dst, [np.vstack([q, q[:1]])], (18, 18, 22), width=max(1.0, 0.3 * z), alpha=0.9, blur=0.0, additive=False)
    poly([(x - 10, 0), (x + 10, 0), (x + 6, 8), (x - 6, 8)], '#4a4e58')
    ang = math.radians(28)
    c, s = math.cos(ang), math.sin(ang)
    def T(u, v): return (x + u * c - v * s, 10 + u * s + v * c)
    poly([T(-8, -4), T(22, -3), T(22, 3), T(-8, 4)], '#7a8496')
    poly([T(4, -4.2), T(8, -4.2), T(8, 4.2), T(4, 4.2)], '#d8b23c')
    poly([T(-6, 4), T(2, 4), T(2, 7), T(-6, 7)], '#2e3440')
    gl = cam.w2s(*T(23, 0))
    gfx.glow(dst, gl[0], gl[1], 2.0 * z, color=hexc('#9fe8ff'), gain=0.25 + 0.15 * math.sin(age * 0.2))


# ================================================================================================ la scène
def build(duree=150.0, final=False):
    D, S = kit.scene(duree, vue='r2:cour:ruine', lumiere='jour')
    F = film2.Film(D, 38)
    DK = F.acteur('Darky', x=-560.0, face=1, pose='main_tendue')
    SA = F.acteur('Sasaki', x=-320.0, face=1, pose='accroupi_attentif')
    IN = F.acteur('Ink', x=-40.0, face=-1, pose='main_tendue_stop')
    ER = F.acteur('Erzo', x=-200.0, face=1, pose='neutre_3_4_calme'); ER.d = 60.0
    HA = F.acteur('Hanane', x=-420.0, face=-1, pose='neutre_poings_sur_hanches'); HA.d = 70.0
    AS = F.acteur('Ashura', x=XA, face=1, pose='neutre')
    EV = F.acteur('Evan', x=XE, face=-1, pose='neutre_profil')
    LU = F.acteur('Luna', x=XS - 260.0, face=1, pose='neutre_bras_croises'); LU.visible = False
    TOUS = [DK, SA, IN, ER, HA, AS, EV, LU]
    st = dict(caches=[])

    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def tache(g): return kit.maintenant(D, g)

    def tous():
        for a in st['caches']: a.visible = True
        st['caches'] = []

    def seul(*garde):
        for a in TOUS:
            if a not in garde and a.visible: a.visible = False; st['caches'].append(a)

    def gp(a, taille=0.85, tete=0.11, **kw):
        tous(); seul(a)
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = (taille * 1.05 * H / hb) if hb > 1.45 * h else (taille * H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / H, **kw)

    def gpE(pose, **kw):
        EV.face = -1; EV.pose(pose)
        return gp(EV, **kw)

    def champ(parle, ecoute, **kw):
        tous()
        return kit.champ(D, parle, ecoute, **kw)

    def deux(**kw):
        tous()
        return kit.plan_a_deux(D, AS, EV, **kw)

    def marche(a, x1, vit=0.6, fps=6, fin=None, anim='marche'):
        a.visible = True; a.face = 1 if x1 > a.x else -1
        a.play(anim, fps=fps, loop='loop')
        n = max(2, int(abs(x1 - a.x) / vit))

        def pas():
            for k in range(n // 14):
                son('combat/pas/pas_herbe_0%d' % (1 + k % 4), 0.10, at=a)
                yield 14
        tache(pas())
        yield from D.move(a, x=x1, dur=n, e='lin')
        if fin: a.pose(fin)

    def ambiance():
        while True:
            son('ambiance/matin/parc_oiseaux_01', 0.30, dur=30.0, fi=2.0, fo=2.0)
            son('ambiance/vent/vent_parc_01', 0.20, dur=30.0, fi=2.0, fo=2.0)
            yield 27 * 30

    def main():
        tache(ambiance())
        e_st = D.fx('s38_stele', D.N, 'under', x=XS)
        e_st['keep'] = True
        # ======================================================== #0 : quelques jours plus tard
        AS.visible = False; EV.visible = False
        kit.plan_large(D, -300.0, z=2.2, pieds=0.84, hc=60.0, duree=150, pousse=1.04, label='#0 la cour en chantier')
        yield 10
        F.info('', 'Quelques jours plus tard.', style='neutre', pos='haut', dur=110)
        son('ambiance/foule/murmure_foule_exterieur_01', 0.10, dur=16.0, fi=1.5, fo=2.0)
        yield 130
        # ======================================================== #1 : le chantier (montage)
        kit.plan_large(D, -515.0, z=7.5, pieds=0.84, hc=30.0, duree=130, pousse=1.04, label='#1 Darky et son robot')
        D.fx('s38_robot', 125, 'under', x=-530.0)
        son('combat/metal/metal_clank_03', 0.22, f=D.f + 30); son('combat/metal/metal_clank_06', 0.2, f=D.f + 80)
        D.cam.to(130, 'io', cx=-500.0)
        yield 120
        kit.plan_large(D, -305.0, z=9.0, pieds=0.84, hc=30.0, duree=130, pousse=1.05, label='#1 Sasaki et le nouveau canon')
        D.fx('s38_canon', 125, 'under', x=-290.0)
        son('combat/metal/metal_cliquetis_01', 0.22, f=D.f + 20); son('combat/metal/metal_coup_02', 0.16, f=D.f + 70)
        yield 120
        kit.plan_large(D, -65.0, z=8.0, pieds=0.84, hc=34.0, duree=170, pousse=1.04, label='#1 Ink soulève une poutre')
        D.fx('s38_poutre', 165, 'under', x=-80.0, y0=4.0, y1=38.0)
        son('puissance/vent/aspiration_01', 0.14)
        D.cam.to(170, 'io', cy=(0.84 - 0.5) * H / 8.0 + 10.0)
        yield 160
        # ======================================================== #2–3 : à l'écart, la stèle
        tous(); AS.visible = True; EV.visible = True
        AS.face = 1; AS.pose('regard_baisse'); EV.face = -1; EV.pose('tete_baissee')
        kit.plan_large(D, XS, z=8.0, pieds=0.82, hc=30.0, duree=200, pousse=1.06, label='#2 la stèle, à l\'écart')
        D.mark('calme')
        yield 190
        kit._coupe(D, 'insert', '#2 l\'icône du serveur d\'Alfa', XS, 12.0, 26.0, 14.0, 130, True, 1.05)
        yield 120
        # ======================================================== #4–7
        EV.pose('neutre_profil'); AS.pose('neutre')
        champ(AS, EV, duree=150, label='#4 Ashura')
        yield 20
        yield from F.L(4, pose='regard_baisse', apres='neutre')
        gpE('portrait_neutre_sourire', duree=110, label='#5 Evan')
        yield 8
        yield from F.L(5)
        champ(AS, EV, duree=70, label='#6 Ouais.')
        yield 6
        yield from F.L(6, pose='neutre')
        EV.pose('neutre_profil')
        champ(EV, AS, duree=140, label='#7 Evan')
        yield 8
        yield from F.L(7, geste='haussement_epaules', fps=5, apres='neutre_profil')
        # #8 : Ashura laisse échapper un léger rire
        gp(AS, duree=80, label='#8 léger rire')
        AS.pose('yeux_fermes_tete_basse')
        yield 50
        yield from F.L(9, pose='yeux_fermes_tete_basse', apres='regard_baisse')
        # #10 : silence
        gpE('portrait_serieux', duree=100, label='#10 silence')
        yield 90
        yield from F.L(11, pose='portrait_main_poitrine')
        yield 20
        gp(AS, duree=70, label='#12 Peut-être.')
        AS.pose('regard_baisse')
        yield 10
        yield from F.L(12, pose='regard_baisse')
        # #13 : Evan baisse les yeux
        EV.pose('neutre_profil')
        gp(EV, duree=70, label='#13 Evan baisse les yeux')
        EV.play('tete_baissee_triste', fps=5, loop='once')
        yield 50
        EV.pose('tete_baissee')
        yield 10
        AS.pose('neutre')
        champ(AS, EV, duree=260, pousse=1.05, label='#14 Ashura')
        yield 8
        yield from F.L(14, pose='explique_main_tendue', apres='neutre')
        # #15 : Evan regarde la stèle
        EV.pose('tete_baissee')
        kit._coupe(D, 'insert', '#15 la stèle', XS + 6.0, 14.0, 16.0, 16.0, 80, True, 1.04)
        yield 70
        deux(duree=180, pousse=1.03, label='#16 Ashura')
        yield 6
        yield from F.L(16, acteur=AS, pose='neutre')
        # #17 : Evan hoche doucement la tête
        gp(EV, duree=80, label='#17 il hoche la tête')
        EV.pose('neutre_profil')
        yield 20
        EV.pose('tete_baissee')
        yield 14
        EV.pose('neutre_profil')
        yield 30
        gpE('portrait_main_poitrine', duree=90, label='#18 Merci.')
        yield 8
        yield from F.L(18)
        yield 30
        # ======================================================== #19 : la fleur ; Luna arrive
        EV.face = -1; EV.pose('neutre_profil'); AS.face = 1; AS.pose('regard_baisse'); AS.x = XS - 23.0
        tous()
        kit.plan_large(D, XS - 30.0, z=10.0, pieds=0.84, hc=30.0, duree=420, pousse=1.03, label='#19 la fleur')
        yield 20
        son('combat/whoosh/whoosh_tissu_01', 0.10)
        e_st['p']['fleur'] = D.f + 20 - e_st['t0']
        D.mark('fleur')
        yield 70
        LU.visible = True; LU.d = 0.0
        yield from marche(LU, XS - 38.0, vit=0.55, fps=7)
        AS.pose('dos_tourne'); LU.pose('de_dos')
        yield 100
        # ======================================================== #20 : un dernier regard, il rejoint les autres
        gp(EV, duree=80, label='#20 un dernier regard')
        EV.face = -1; EV.pose('neutre_profil')
        yield 70
        tous()
        EV.d = -6.0
        kit.plan_large(D, XS - 60.0, z=8.0, pieds=0.84, hc=30.0, duree=260, pousse=1.0, label='#20 il rejoint les autres')
        D.cam.to(240, 'io', cx=XS - 220.0, z=5.5)
        D.mark('final')
        yield from marche(EV, XS - 330.0, vit=0.85, fps=8)
        EV.visible = False
        yield 30
        D.mark('fin')
        F.fin()
        yield D.N

    D.run(main())
    m = D.marks
    cles = [(0, -7.0)]
    if 'calme' in m: cles += [(m['calme'], -7.0), (m['calme'] + 90, -12.0)]
    if 'fleur' in m: cles += [(m['fleur'], -12.0), (m['fleur'] + 60, -8.0)]
    if 'final' in m: cles += [(m['final'] + 30, -6.0)]
    kit.musique(D, MP3, debut_s=0.0, db=0.0, fondu_in=2.5, fondu_out=3.0, cles=sorted(cles))
    return D


def build_juste():
    D = build(200.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 2) / 30.0, final=True)


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(18, 30))
