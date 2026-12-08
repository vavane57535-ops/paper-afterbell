"""s39 « Une nouvelle réunion » (film 2, acte VII) — battements #0 à #47. Comédie douce.

Salle de réunion réparée et lumineuse (décor r2 `reunion`, lumière int_jour).
  #0–4   carton « Plusieurs semaines plus tard. » ; Chann à son poste, Ink et Ashura au Uno, Luna regarde l'heure.
  #5–21  Luna regarde son téléphone ; la porte s'ouvre (côté droit) : Evan, à l'heure ; silences en gros plans (#8–12) ;
         Ashura vient l'examiner ; Chann vérifie.
  #22–32 l'écran mural : compteur de membres qui MONTE, activités, nouveaux partenariats ; plan de groupe, Evan écoute.
  #33–47 Itsu redémarre (voyant rouge -> vert, HUD « Redémarrage terminé. »), relève la tête ; Erzo (et Darky) à l'entrée ;
         Itsu regarde la cour par la baie vitrée ; gags du partenariat et du cratère.
Musique : 09_epilogue_joyeux/careless_summer.mp3 (bas), coupée net au silence de l'arrivée d'Evan, reprise sur l'écran,
coupée au redémarrage d'Itsu, revient sur la chute finale. Ambiance de pièce réelle, ventilateur, clavier, cartes.

  python3 -I scenes2/s39_nouvelle_reunion.py build | png [images…] | (rien) -> out/film2/s39.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, ui, sprites
from engine import fx as _fx, fx2 as X2
from engine.gfx import line_mask_draw, fill_poly
from scenes2 import s02_serveur_qui_se_vide as S02          # accessoires dessinés de la même salle (cartes, écran du poste)

NOM = 's39'
MP3 = 'assets/music/libres/09_epilogue_joyeux/careless_summer.mp3'
H = ui.H
XC, XL, XK, XA = -480.0, -300.0, -225.0, -150.0          # Chann, Luna, Ink, Ashura (comme s02)
XE = 30.0                                                # Evan, une fois entré
XI = 560.0                                               # Itsu, dans son coin
XZ, XD = 660.0, 700.0                                    # Erzo et Darky à l'entrée
MAIN_A = (9.7, 19.9); MAIN_K = (5.0, 20.5)
EX0, EX1, EY0, EY1 = -160.0, 160.0, 80.0, 214.0           # écran géant mural


def _hx(c): return ui.hexc(c)


@_fx.fx('s39_mur')
def _mur(dst, cam, age, dur, seed, p):
    """ÉCRAN MURAL : statistiques du serveur qui REMONTENT (#23) : courbe verte, membres qui augmentent, activités, partenariats"""
    age = float(age)

    def R(u0, v0, u1, v1): return np.array([cam.w2s(u0, v0), cam.w2s(u1, v0), cam.w2s(u1, v1), cam.w2s(u0, v1)], np.float32)
    t_on = p.get('t_on')
    u = age - t_on if t_on is not None else -1.0
    if u < 0 or (u < 9 and int(u) in (0, 1, 4, 5)):
        fill_poly(dst, R(EX0, EY0, EX1, EY1), _hx('#07080b'), 1.0)
        return
    if u < 9:
        fill_poly(dst, R(EX0, EY0, EX1, EY1), _hx('#cfe0ff'), 0.85)
        return
    fill_poly(dst, R(EX0, EY0, EX1, EY1), _hx('#101826'), 1.0)
    fill_poly(dst, R(EX0, 197, EX1, EY1), _hx('#5865f2'), 1.0)
    ka = min(1.0, (u - 9) / 6.0)
    S02._wtext(dst, cam, 'SERVEUR FPE', 0.0, 205.5, 8.5, '#ffffff', 'montbold', 'cm', ka)
    gx0, gx1, gy0, gy1 = -150.0, 6.0, 90.0, 188.0
    fill_poly(dst, R(gx0, gy0, gx1, gy1), _hx('#0c121c'), 1.0)
    grid = [np.array([cam.w2s(gx0, gy0 + (gy1 - gy0) * q / 4), cam.w2s(gx1, gy0 + (gy1 - gy0) * q / 4)], np.float32) for q in range(1, 4)]
    line_mask_draw(dst, grid, (70, 80, 70), width=max(1.0, 0.18 * cam.z), alpha=0.55, blur=0.0, additive=False)
    C = [0.10, 0.12, 0.11, 0.18, 0.24, 0.22, 0.33, 0.40, 0.45, 0.52, 0.60, 0.66, 0.74, 0.82, 0.90]
    fr = min(1.0, max(0.0, (u - 12) / 90.0)); nC = len(C); m = fr * (nC - 1)
    pts = [(gx0 + 6 + (gx1 - gx0 - 12) * i / (nC - 1), gy0 + 8 + (gy1 - gy0 - 16) * C[i]) for i in range(int(m) + 1)]
    if m > int(m) and int(m) + 1 < nC:
        i = int(m); q = m - i
        pts.append((gx0 + 6 + (gx1 - gx0 - 12) * (i + q) / (nC - 1), gy0 + 8 + (gy1 - gy0 - 16) * (C[i] + (C[i + 1] - C[i]) * q)))
    if len(pts) >= 2:
        poly = [cam.w2s(px, py) for px, py in pts] + [cam.w2s(pts[-1][0], gy0 + 1), cam.w2s(pts[0][0], gy0 + 1)]
        fill_poly(dst, np.array(poly, np.float32), _hx('#3ba55d'), 0.22)
        line_mask_draw(dst, [np.array([cam.w2s(px, py) for px, py in pts], np.float32)], _hx('#57f287'),
                       width=max(1.5, 0.7 * cam.z), alpha=1.0, blur=0.6, additive=False)
        hx_, hy_ = cam.w2s(*pts[-1])
        X2._sglow(dst, hx_, hy_, 2.2 * cam.z, 2.2 * cam.z, X2._c3('vert'), 0.7, p=1.5)
    n = int(round(105 + (412 - 105) * (fr ** 1.3)))
    k1 = min(1.0, max(0.0, (u - 14) / 6.0)); k2 = min(1.0, max(0.0, (u - 50) / 6.0)); k3 = min(1.0, max(0.0, (u - 80) / 6.0))
    S02._wtext(dst, cam, '•  Membres :', 18.0, 182.0, 8.0, '#dbdee1', 'monts', 'lm', k1)
    S02._wtext(dst, cam, str(n), 30.0, 162.0, 17.0, '#57f287' if fr < 1 else '#ffffff', 'montbold', 'lm', k1)
    for kk, lab, val, vy in ((k2, '•  Activités :', 'en reprise', 136.0), (k3, '•  Partenariats :', 'nouveaux', 108.0)):
        S02._wtext(dst, cam, lab, 18.0, vy, 7.0, '#dbdee1', 'monts', 'lm', kk)
        S02._wtext(dst, cam, val, 30.0, vy - 11.0, 7.0, '#57f287', 'montbold', 'lm', kk)
        if kk > 0.02:
            tri = np.array([cam.w2s(21.0, vy - 13.5), cam.w2s(27.0, vy - 13.5), cam.w2s(24.0, vy - 8.5)], np.float32)
            fill_poly(dst, tri, _hx('#57f287'), kk)
    fill_poly(dst, np.array([cam.w2s(-120, EY1), cam.w2s(-80, EY1), cam.w2s(-10, EY0), cam.w2s(-50, EY0)], np.float32), (255, 255, 255), 0.03)


def build(duree=150.0, final=False):
    D, S = kit.scene(duree, vue='r2:reunion', lumiere='int_jour')
    F = film2.Film(D, 39)
    Ch = F.acteur('Chann', x=XC, face=-1, d=6.0, pose='neutre')
    L = F.acteur('Luna', x=XL, face=1, d=10.0, pose='neutre_bras_croises')
    K = F.acteur('Ink', x=XK, face=1, d=-4.0, pose='neutre')
    A = F.acteur('Ashura', x=XA, face=-1, d=4.0, pose='neutre')
    E = F.acteur('Evan', x=760.0, face=-1, pose='neutre_profil'); E.visible = False
    It = F.acteur('Itsu', x=XI, face=-1, pose='eteint_de_face')
    Z = F.acteur('Erzo', x=XZ, face=-1, d=20.0, pose='neutre_3_4_calme'); Z.visible = False
    DK = F.acteur('Darky', x=XD, face=-1, d=40.0, pose='neutre'); DK.visible = False
    TOUS = [Ch, L, K, A, E, It, Z, DK]
    It.core = dict(amt=0.0, color='#ff2a1a', r=2.0, spill=0.3)
    st = dict(caches=[], voyant='rouge')

    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)
    def tache(g): return kit.maintenant(D, g)

    hc_ch = kit.hauteur_debout(Ch)
    ecr = D.fx('r_s02_ecran', 100000, 'over', x=XC - 44.0, y=hc_ch * 0.82, w=24.0, h=15.0, couleur='cyan', defile=1.0, d=6.0)
    ecr['keep'] = True
    mur = D.fx('s39_mur', 100000, 'under', d=396.5)
    mur['keep'] = True
    cA = D.fx('r_s02_cartes', 100000, 'over', attach=A, off=MAIN_A, face='auto', n=7, mode='eventail', spread=70.0)
    cA['keep'] = True
    cK = D.fx('r_s02_cartes', 100000, 'over', attach=K, off=MAIN_K, face='auto', n=6, mode='eventail', spread=60.0)
    cK['keep'] = True

    def cartes(v):
        D.fx_set(cA, alpha=1.0 if v else 0.0); D.fx_set(cK, alpha=1.0 if v else 0.0)

    def tous():
        for a in st['caches']: a.visible = True
        st['caches'] = []

    def seul(*garde):
        for a in TOUS:
            if a not in garde and a.visible: a.visible = False; st['caches'].append(a)

    def gp(a, taille=0.95, tete=0.11, **kw):
        tous()
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = (taille * 1.05 * H / hb) if hb > 1.45 * h else (taille * H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / H, **kw)

    def groupe(*acts, **kw):
        tous()
        return kit.plan_groupe(D, *acts, **kw)

    def deux(a, b, **kw):
        tous()
        return kit.plan_a_deux(D, a, b, **kw)

    def large(cx, z, **kw):
        tous(); kw.setdefault('hc', 80.0)
        return kit.plan_large(D, cx, z=z, **kw)

    def marche(a, x1, vit=1.6, fps=10, anim='marche', fin=None):
        a.visible = True; a.face = 1 if x1 > a.x else -1
        a.play(anim, fps=fps, loop='loop')
        n = max(2, int(abs(x1 - a.x) / vit))

        def pas():
            for k in range(n // 12):
                son('ambiance/pas/pas_chaussures_parquet_01', 0.16, at=a, dur=0.5, fo=0.2)
                yield 12
        tache(pas())
        yield from D.move(a, x=x1, dur=n, e='lin')
        if fin: a.pose(fin)

    def voyant():
        k = 0
        while True:
            if st['voyant'] == 'rouge':
                on = (k % 40) < 14
                It.core = dict(It.core, amt=0.85 if on else 0.0, color='#ff2a1a')
            else:
                It.core = dict(It.core, amt=0.9, color='#3cff6a')
            k += 1
            yield 1

    def ambiance():
        k = 0
        while True:
            son('ambiance/interieur/piece_calme_appartement_01', 0.40, dur=30.0, fi=1.5 if k else 0.0, fo=1.5)
            if k % 2 == 0: son('tech/machines/ventilateur_ordinateur_01', 0.08, at=Ch, dur=9.9, fi=0.8, fo=0.8)
            k += 1
            yield 28 * 30

    def main():
        D.go(ambiance(), 'real'); D.go(voyant(), 'fx')
        # ============================================================ #0 : plusieurs semaines plus tard
        large(-300.0, 4.6, pieds=0.88, duree=150, pousse=1.05, label='#0 la salle réparée')
        yield 12
        F.info('', F.texte(0), style='neutre', pos='haut', dur=110)
        yield 130
        # ============================================================ #1 : Chann, le Uno, Luna regarde l'heure
        gp(Ch, taille=0.85, duree=80, label='#1 Chann à son poste')
        D.fx_set(ecr, defile=3.0)
        son('tech/clavier/clavier_rapide_02', 0.40, at=Ch, dur=2.4, fo=0.4)
        yield 72
        D.fx_set(ecr, defile=1.0)
        deux(K, A, duree=110, label='#1 Ink et Ashura au Uno')
        son('ambiance/papier/page_tournee_01', 0.30, at=K, f=D.f + 20); son('ambiance/papier/page_tournee_02', 0.25, at=A, f=D.f + 70)
        yield 104
        gp(L, duree=90, label='#1 Luna regarde l\'heure')
        L.play('attente_impatiente', fps=6, loop='once')
        yield 40
        L.pose('tape_du_pied')
        yield 40
        # ============================================================ #2–4
        yield from F.L(2, pose='bras_croises_agacee', apres='neutre_bras_croises')
        gp(K, duree=F.duree(3) + 10, label='#3 Ink')
        yield 6
        yield from F.L(3, pose='blase')
        gp(A, duree=F.duree(4) + 10, label='#4 Ashura')
        yield 6
        yield from F.L(4, pose='bras_croises', apres='neutre')
        # ============================================================ #5 : Luna prend son téléphone
        gp(L, duree=90, label='#5 le téléphone')
        L.pose('tete_et_main_regard_baisse')
        son('tech/bips/bip_appareil_01', 0.20, at=L, f=D.f + 30)
        yield 60
        # ============================================================ #6–7 : la porte s'ouvre
        D.mark('porte')
        son('ambiance/portes/porte_ouverture_01', 0.6, at=640.0)
        large(520.0, 5.5, pieds=0.88, duree=200, pousse=1.02, label='#6 la porte s\'ouvre')
        yield 10
        yield from marche(E, XE + 280.0, vit=1.7, fps=10, fin='neutre_profil')
        E.face = -1
        yield 6
        L.pose('surprise_de_face'); L.face = 1
        gp(E, duree=F.duree(7) + 20, label='#7 Salut.')
        yield 6
        yield from F.L(7, geste='pointe_puis_v', fps=8, apres='neutre_profil')
        # ============================================================ #8–12 : silence général
        D.mark('silence')
        L.pose('neutre_bras_croises')
        K.face = 1; A.face = 1; K.pose('regard_camera'); A.pose('surprise'); cartes(False)
        groupe(L, K, A, duree=90, label='#8 silence général')
        yield 80
        F.info('', F.texte(9), style='neutre', pos='haut', dur=90)
        yield 30
        son('ambiance/interieur/horloge_tic_tac_01', 0.25, dur=2.0, fo=0.4)
        yield 60
        gp(L, duree=F.duree(10) + 30, label='#10 Luna ...')
        yield 15
        yield from F.L(10, pose='surprise_de_face')
        gp(A, duree=F.duree(11) + 30, label='#11 Ashura ...')
        yield 15
        yield from F.L(11, pose='surprise')
        gp(K, duree=F.duree(12) + 30, label='#12 Ink ...')
        yield 15
        yield from F.L(12, pose='face_camera', apres='regard_camera')
        Ch.face = 1
        gp(Ch, taille=0.85, duree=F.duree(13) + 20, label='#13 Chann')
        yield 6
        yield from F.L(13, pose='surprise', apres='neutre')
        # ============================================================ #14–18 : Ashura examine Evan
        E.x = XE + 280.0; E.face = -1
        large(XE + 200.0, 6.0, pieds=0.88, duree=150, pousse=1.02, label='#14 Ashura se lève')
        A.face = 1; A.pose('main_au_menton')
        son('combat/whoosh/whoosh_tissu_01', 0.2, at=A)
        yield from D.move(A, x=XE + 250.0, dur=70, e='io')
        yield 10
        A.face = 1
        deux(A, E, duree=F.duree(15) + 30, label='#15 T\'es qui ?')
        yield 8
        yield from F.L(15, pose='main_au_menton', apres='main_au_menton')
        E.face = -1
        gp(E, duree=F.duree(16) + 14, label='#16 Mais dégage !')
        yield from F.L(16, geste='nerveux_goutte_proteste', fps=8, apres='bras_croises')
        A.pose('neutre')
        gp(L, duree=F.duree(17) + 10, label='#17 Luna')
        L.face = 1
        yield 6
        yield from F.L(17, pose='pointe_du_doigt', apres='neutre_bras_croises')
        gp(E, duree=F.duree(18) + 10, label='#18 Bah ouais.')
        yield from F.L(18, pose='haussement_epaules', apres='bras_croises')
        # ============================================================ #19–22 : vérifier Chronox
        L.face = -1
        deux(Ch, L, duree=F.duree(20) + 40, label='#19 Luna regarde Chann')
        yield 20
        yield from F.L(20, pose='explique_main_tendue', apres='neutre_bras_croises')
        Ch.face = -1
        gp(Ch, taille=0.85, duree=110, label='#21 Chann consulte les stats')
        D.fx_set(ecr, defile=4.0, couleur='vert')
        son('tech/clavier/clavier_rapide_02', 0.40, at=Ch, dur=2.0, fo=0.4)
        son('tech/bips/bip_appareil_02', 0.3, at=Ch, f=D.f + 70)
        yield 90
        D.fx_set(ecr, defile=1.0)
        Ch.face = 1
        yield 10
        yield from F.L(22, pose='main_tendue', apres='neutre')
        # ============================================================ #23 : l'écran mural, la remontée
        D.mark('reprise')
        A.x = XE - 40.0; A.face = 1; L.x = -125.0; K.x = -80.0
        L.pose('de_dos'); K.pose('de_dos'); A.pose('dos_tourne'); E.pose('de_dos'); E.x = XE
        D.fx_set(mur, t_on=float(D.f - mur['t0'] + 8))
        son('tech/machines/demarrage_serveur_nas_01', 0.30, dur=2.0, fo=0.5)
        tous()
        kit._coupe(D, 'large', '#23 l\'écran mural', 0.0, 147.0, 10.5, 147.0, 150, True, 1.04)
        yield 150
        son('tech/bips/bip_appareil_03', 0.25)
        large(-60.0, 4.0, pieds=0.92, hc=110.0, duree=110, pousse=1.03, label='#23 tous devant l\'écran')
        yield 100
        # ============================================================ #24–27
        L.pose('neutre_bras_croises'); L.face = 1; K.pose('neutre'); K.face = 1; A.pose('neutre'); A.face = -1
        E.pose('neutre_profil'); E.face = -1
        gp(L, duree=F.duree(24) + 10, label='#24 Luna')
        yield 6
        yield from F.L(24, pose='explique_main_tendue', apres='neutre_bras_croises')
        gp(K, duree=F.duree(25) + 10, label='#25 Ink')
        yield 6
        yield from F.L(25, pose='mains_ouvertes', apres='neutre')
        gp(A, duree=F.duree(26) + 10, label='#26 Ashura')
        yield 6
        yield from F.L(26, pose='bras_croises', apres='neutre')
        gp(E, duree=F.duree(27) + 20, label='#27 Evan')
        yield 6
        yield from F.L(27, pose='portrait_poing_determine', apres='neutre_profil')
        # ============================================================ #28–31
        L.face = 1
        deux(L, E, duree=F.duree(29) + 40, label='#28 Luna se tourne vers lui')
        yield 24
        yield from F.L(29, pose='explique_main_tendue', apres='neutre_bras_croises')
        groupe(L, K, A, E, duree=100, label='#30 Evan regarde chaque membre')
        E.face = -1
        yield 35
        E.face = 1
        yield 35
        E.face = -1
        yield 20
        gp(E, duree=F.duree(31) + 20, label='#31 Vous en pensez quoi ?')
        yield from F.L(31, geste='gene_main_derriere_tete', fps=6, apres='reflexion')
        # ============================================================ #32 : ils proposent, Evan écoute
        groupe(L, K, A, E, duree=230, pousse=1.04, label='#32 Evan écoute')
        son('ambiance/foule/murmure_foule_interieur_01', 0.15, dur=7.0, fi=0.5, fo=1.0)
        L.pose('explique_main_tendue')
        yield 60
        L.pose('neutre_bras_croises'); K.pose('pointe_du_doigt')
        yield 60
        K.pose('neutre'); A.pose('explique_main_tendue')
        yield 60
        A.pose('neutre')
        yield 30
        # ============================================================ #33–36 : Itsu redémarre
        D.mark('itsu')
        gp(It, duree=130, pousse=1.06, label='#33 Itsu : bruit électronique')
        yield 20
        son('tech/bips/bip_appareil_02', 0.6, at=It)
        son('tech/machines/demarrage_serveur_nas_01', 0.4, at=It, dur=3.0, fo=1.0)
        yield 30
        st['voyant'] = 'vert'
        son('tech/bips/bip_appareil_03', 0.5, at=It)
        yield 20
        F.info('ITSU', F.texte(34), style='ok', pos='haut', dur=90)
        yield 50
        It.play('releve_la_tete', fps=4, loop='once')
        son('tech/servos/servo_gros_45deg_a', 0.3, at=It)
        yield 30
        It.pose('face')
        yield 20
        yield from F.L(36)
        # ============================================================ #37–38 : tout le monde se tourne ; Erzo à l'entrée
        L.face = 1; K.face = 1; A.face = 1; E.face = 1
        L.pose('surprise_de_face'); K.pose('regard_camera'); A.pose('surprise'); E.pose('surprise')
        groupe(L, K, A, E, duree=70, label='#37 tout le monde se tourne')
        yield 60
        Z.visible = True; DK.visible = True
        gp(Z, duree=F.duree(38) + 20, label='#38 Erzo à l\'entrée')
        yield 6
        yield from F.L(38, pose='main_a_la_joue_dubitatif', apres='blase_yeux_mi_clos')
        # ============================================================ #39–40 : la fenêtre
        It.face = -1; It.pose('neutre')
        gp(It, duree=50, label='#39 Itsu tourne la tête')
        yield 20
        It.face = 1; It.play('tourne_la_tete', fps=4, loop='once')
        yield 30
        tous()
        kit._coupe(D, 'large', '#39 la cour réparée, par la baie', 820.0, 90.0, 4.5, 90.0, 90, True, 1.03)
        yield 90
        It.face = -1; It.pose('face')
        gp(It, duree=F.duree(40) + 10, label='#40 Itsu')
        yield 6
        yield from F.L(40)
        gp(DK, duree=F.duree(41) + 10, label='#41 Darky')
        yield 6
        yield from F.L(41, pose='main_au_menton', apres='neutre')
        gp(It, duree=F.duree(42) + 10, label='#42 Itsu')
        yield 6
        yield from F.L(42, pose='face')
        gp(A, duree=F.duree(43) + 30, label='#43 Ashura')
        A.pose('bras_croises')
        yield 12
        yield from F.L(43, pose='bras_croises')
        gp(It, duree=F.duree(44) + 120, label='#44–45 Ah. Long silence.')
        yield 6
        yield from F.L(44)
        D.mark('silence2')
        yield 100
        It.pose('face_tete_haute')
        yield 10
        yield from F.L(46, pause=24)
        D.mark('chute')
        E.face = -1
        gp(E, duree=F.duree(47) + 60, label='#47 Partenariat compliqué.')
        yield 4
        yield from F.L(47, geste='hausse_epaules_main_tete', fps=6, apres='gene')
        groupe(L, K, A, E, duree=110, pousse=1.03, label='fin')
        L.pose('facepalm'); A.pose('yeux_fermes_tete_basse')
        yield 100
        D.mark('fin')
        F.fin()
        yield D.N

    D.run(main())
    m = D.marks
    cles = [(0, -8.0)]
    if 'porte' in m: cles += [(m['porte'], -8.0), (m['porte'] + 6, -60.0)]
    if 'reprise' in m: cles += [(m['reprise'], -60.0), (m['reprise'] + 20, -8.0), (m['reprise'] + 150, -8.0), (m['reprise'] + 260, -11.0)]
    if 'itsu' in m: cles += [(m['itsu'], -11.0), (m['itsu'] + 15, -60.0)]
    if 'chute' in m: cles += [(m['chute'] + 30, -60.0), (m['chute'] + 50, -8.0)]
    kit.musique(D, MP3, debut_s=0.0, db=0.0, fondu_in=2.0, fondu_out=3.0, cles=sorted(cles))
    return D


def build_juste():
    D = build(200.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 2) / 30.0, final=True)


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(18, 30))
