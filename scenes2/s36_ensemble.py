"""s36 — « Ensemble » (#0–84) : la finale. Super Evan + le canon de Sasaki + l'énergie de tous contre Chronox cristal.
Espace profond (duel de rayons tenu) -> ciel (les cinq) -> cour (Darky, Chann) -> espace (le dispositif) -> souvenirs
(17 flashbacks) -> poussée finale, désintégration, écran blanc, silence, interface.

  python3 -I scenes2/s36_ensemble.py [build | png [images…]]   -> out/film2/s36.mp4
"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(0, ICI)
from engine import kit, film2, combat2, decor2
import s33_s36_commun as K

XS, Y = 8000.0, 400.0            # la bataille (espace profond) : loin de la cour, pas de sol
CX, CY = 3000.0, 300.0           # les cinq, dans le ciel
MEM = -3000.0                    # souvenirs (décor memoire)
BLANC = (255, 255, 255)


def build(duree=175.0, debut=0.0):
    D, S = kit.scene(duree, vue='r2:espace:profond', lumiere='espace')
    F = film2.Film(D, 36)
    E = F.acteur('Evan', x=XS - 150, face=1, cle='superevan')
    X = F.acteur('Chronox', x=XS + 90, face=-1, cle='chronox2')
    SA = F.acteur('Sasaki', x=XS + 275, face=-1, cle='sasaki')
    E.y = X.y = Y; SA.y = Y + 85; SA.visible = False
    # les cinq (formes normales : ils ont tout donné), tenus en l'air par la télékinésie d'Ink
    ER = F.acteur('Erzo', x=CX - 190, face=1, cle='erzo')
    AS = F.acteur('Ashura', x=CX - 95, face=1, cle='ashura')
    IN = F.acteur('Ink', x=CX, face=1, cle='ink')
    LU = F.acteur('Luna', x=CX + 95, face=-1, cle='luna')
    HN = F.acteur('Hanane', x=CX + 190, face=-1, cle='hanane')
    cinq = (ER, AS, IN, LU, HN)
    for a, n, dy in ((ER, ('regarde_en_haut_fixe',), 0), (AS, ('regarde_en_haut',), 8), (IN, ('levitation_aura', 'levitation_calme'), 30),
                     (LU, ('regarde_en_haut_fixe', 'regarde_le_ciel_de_face'), 6), (HN, ('leve_la_tete', 'neutre_poings_sur_hanches'), -4)):
        a.y = CY + dy; a.pose(K.nom(a, *n), air=True); a.visible = False
    DK = F.acteur('Darky', x=-60, face=1, cle='darky'); DK.pose(K.nom(DK, 'poings_au_ciel_dents_serrees', 'bras_au_ciel'))
    CH = F.acteur('Chann', x=70, face=1, cle='chann'); CH.pose(K.nom(CH, 'regarde_en_haut'))
    DK.visible = CH.visible = False
    # souvenirs
    ME = kit.acteur(D, 'evan2', MEM, 1); MS = kit.acteur(D, 'sasaki', MEM, 1); MF = kit.acteur(D, 'alfa', MEM, 1)
    MT = kit.acteur(D, 'itsu', MEM, 1); MX = kit.acteur(D, 'metallix', MEM, -1)
    mem = (ME, MS, MF, MT, MX, ER, AS, IN, LU, HN, DK, CH)
    for a in (ME, MS, MF, MT, MX): a.visible = False
    mk = getattr(build, 'marks', {})

    def main():
        m, p, b = (mk.get(k, 10 ** 6) for k in ('montage', 'push', 'blanc'))
        kit.musique(D, K.MINORITY, debut_s=debut, db=-8.5, fondu_in=1.2, fondu_out=0.1,
                    cles=[(0, -8.5), (m - 40, -8.5), (m + 20, -4.0), (p, -4.0), (p + 60, -2.5), (b - 1, -2.5), (b + 6, -90.0)] if mk else None)
        C = combat2.Combat(D, S, E, X, bornes=(XS - 3000, XS + 3000), zmin=3.2)
        C.sol = -4000.0                                              # pas de sol : rien ne « retombe », pas d'effet de sol
        K.kit_evan(C, E); K.kit_chronox(C, X); C.inscrit(SA)
        ae = K.aura(D, E, 'or', intensite=0.75)
        ax = K.aura(D, X, 'violet', sombre=True, intensite=0.9)
        sch = ('blue', 'purple')
        du = K.Duel(C, E, X, u=0.32, schemes=sch, largeur=11.0)
        C.sujets(E, X)
        C.camera(False); kit.plan_large(D, XS - 30, z=3.6, pieds=0.5, hc=Y + 20); D.cam.cy = Y + 20; D.cam.shake(1.5, 46)

        def trio(secoue=2, n=70, z=3.25):
            """plan large fixe sur les trois (Evan, Chronox, Sasaki) : trop écartés pour la caméra de combat"""
            C.camera(False)
            kit.plan_large(D, XS + 62, z=z, pieds=0.5, hc=Y + 48); D.cam.cy = Y + 48
            if secoue: D.cam.shake(secoue, n)

        def plan(a, taille=0.82, secoue=0, n=40):
            C.camera(False); kit.gros_plan(D, a, taille=taille)
            if secoue: D.cam.shake(secoue, n)

        def large(*suj):
            C.camera(True, coupe=True); C.sujets(*suj)

        # ================= #0–3 : Chronox repousse le Kamehameha =================
        du.vers(0.24, 70)
        yield 46
        plan(X, secoue=2, n=70)
        yield from F.L(1, cadre=None)
        plan(E, 0.85)                                                # #2 : il voudrait répondre — l'effort l'en empêche
        C.son('ambiance/coeur/battement_coeur_lent_01', 0.5, dur=2.2, fo=0.4)
        yield 34
        large(E, X)
        du.vers(0.13, 60); du.trem = 0.6                             # #3 : le rayon noir à quelques mètres de lui
        yield 64
        # ================= #4–10 : Sasaki et son canon =================
        sx, sy = SA.x, SA.y
        gx, gy = sx - 24.0, sy + 10.0
        gl = [D.fx('r_lueur', 99999, 'over', x=gx, y=gy, r=[(0, 3), (30, 24), (99999, 20)], couleur=c, intensite=0.9, sol=False)
              for c in ('rose', 'cyan')]
        K.garde_fx(gl)
        D.fx('r_etincelles', 30, 'over', x=gx, y=gy, n=24, vitesse=2.5, couleur='blanc', g=0.0, sol=None)
        C.son('tech/notifications/cloche_verre_02', 0.7, at=sx); C.son('puissance/teleportation/magie_scintille_07', 0.6, at=sx)
        trio(0)                                                      # le cadre s'ouvre vers le signal
        yield 28
        plan(X)
        yield from F.L(5, cadre=None)
        large(X, SA)                                                 # #6 : Sasaki arrive, canon chargé
        SA.warp(sx + 300, sy + 110); SA.visible = True; SA.pose(K.nom(SA, 'vol_en_avant'), 3, air=True); SA.trail_n = 5
        C.son('dash', 0.8, at=SA)
        yield from D.move(SA, x=sx, y=sy, dur=14, e='out')
        SA.trail_n = 0; SA.pose(K.nom(SA, 'vol_gants_en_avant'), 0, air=True)
        gx, gy = C._bouche(SA)
        for q in gl: D.fx_set(q, x=gx, y=gy)
        yield 8
        plan(SA, 0.8, secoue=2)
        yield from F.L(7, cadre=None, pos='cri')
        plan(X, 0.7)                                                 # #8 : Chronox l'a vu
        yield 18
        plan(SA, 0.8, secoue=3, n=60)
        sph = D.fx('r_boule', 99999, 'over', x=gx, y=gy, r=[(0, 3), (50, 10), (99999, 10)], couleur='blanc', aspire=10, eclairs=3)
        K.garde_fx(sph)
        C.son('charge', 0.8, at=SA)
        yield from F.L(9, cadre=None, pos='cri')
        # #10 : il tire — un immense rayon multicolore frappe Chronox de côté
        trio()
        tx, ty = X.x + 9.0, X.y + 20.0
        K.lache_fx(D, sph, fondu=3)
        bs = [D.fx('r_faisceau', 99999, 'over', x0=gx, y0=gy + o, x1=tx, y1=ty + o, largeur=3.4, couleur=c, pousse=4, sol=C.sol)
              for o, c in ((9.0, 'rose'), (3.0, 'jaune'), (-3.0, 'vert'), (-9.0, 'cyan'))]
        K.garde_fx(bs)
        C.son('tir', 1.0, at=SA); C.son('explosion2', 0.8, at=X)
        tir = dict(on=True)

        def gerbes():
            k = 0; cs = ('rose', 'jaune', 'cyan', 'vert')
            while tir['on']:
                D.fx('r_etincelles', 12, 'over', x=tx, y=ty, n=5, vitesse=3.0, dir=30, ouverture=120, couleur=cs[k % 4], g=0.0, sol=None)
                k += 1
                yield 5
        D.go(gerbes(), 'fx')
        yield 4
        D.fx('r_explosion', 26, 'over', x=tx, y=ty, r=26, force=0.7, couleur='blanc', debris=0, sol=C.sol)
        X.flash(3, 1.0); C.rig.coup(-1.0, -0.3, 0.7)
        # #11 : cri de douleur, son attaque vacille — Evan regagne quelques mètres
        du.jb = 3.0
        D.fx('r_cristal', 40, 'over', mode='eclats', x=tx, y=ty, n=10, force=3.0, dir=30, ouverture=100, taille=2, sol=C.sol)
        C.son('puissance/verre/glace_craque_01', 0.9, at=X)
        du.vers(0.38, 50)
        yield 54
        large(E, X)
        du.jb = 1.6; du.vers(0.47, 70)                                # #12 : les deux rayons le frappent ensemble
        yield 76
        # #13 : son aura se redéploie, ses fissures se referment
        plan(X, 0.45)
        K.lache_fx(D, ax, fondu=10)
        ax = K.aura(D, X, 'violet', sombre=True, h=X.sh.stand_h * 2.4, intensite=[(0, 0.9), (30, 1.5), (99999, 1.3)], eclairs=2)
        D.fx('r_onde', 20, 'under', x=X.x, y=X.y + 20, r=150, force=0.9, couleur='violet')
        C.son('aura', 0.9, at=X); C.son('charge', 0.6, at=X)
        du.jb = 1.0; du.vers(0.33, 60)
        yield 62
        plan(SA, 0.8, secoue=3, n=70)
        yield from F.L(14, cadre=None, pos='cri')
        # #15 : le canon surchauffe
        surch = [D.fx('r_feu', 99999, 'over', mode='braises', x=gx, y=gy, l=10, h=16, n=10),
                 D.fx('r_lueur', 99999, 'over', x=gx, y=gy, r=14, couleur='rouge', intensite=[(0, 0.0), (20, 0.9), (99999, 0.8)], sol=False)]
        K.garde_fx(surch)
        C.son('tech/bips/bip_appareil_02', 0.7, at=SA); C.son('puissance/metal/metal_tordu_01', 0.7, at=SA)
        yield 32

        # ================= #16–21 : les cinq, dans le ciel =================
        D.mark('ciel')
        decor2.pose(D, 'ciel', lumiere='crepuscule', etat='trouee')
        for a in cinq: a.visible = True
        C.camera(False)
        kit.plan_large(D, CX, z=3.6, pieds=0.5, hc=CY + 30); D.cam.cy = CY + 30
        kit.sfx(D, 'puissance/vent/vent_continu_02', 0.35, dur=sum(F.duree(i) for i in range(17, 22)) / 30.0 + 1.2, fi=0.2, fo=0.8)
        tk = [D.fx('r_aura', 99999, 'under', attach=a, h=a.sh.stand_h * 1.5, l=a.sh.stand_h * 0.5, couleur='cyan', intensite=0.5,
                   etincelles=2) for a in (ER, AS, LU, HN)] + K.aura(D, IN, 'cyan', intensite=0.9)
        tk += [D.fx('r_lueur', 99999, 'under', x=CX + 30 + 50 * k, y=CY + 158, r=[(0, 30), (40, 46), (80, 30), (120, 48), (99999, 38)],
                    couleur=c, intensite=0.9, sol=False) for k, c in enumerate(('bleu', 'violet'))]
        K.garde_fx(tk)
        bobs = [K.flotte(D, a, amp=2.0, per=58 + 7 * k) for k, a in enumerate(cinq)]
        yield 14
        yield from F.L(17, cadre=None, pos='haut', pose=K.nom(ER, 'victoire_poing_leve'))
        yield from F.L(18, cadre=None, pos='haut', pose=K.nom(LU, 'crie_bras_leve', 'hurle_de_rage'))
        kit.gros_plan(D, AS, taille=0.8)
        yield from F.L(19, cadre=None, pose=K.nom(AS, 'colere_explose', 'poings_serres'))
        kit.gros_plan(D, IN, taille=0.8)
        yield from F.L(20, cadre=None)
        kit.gros_plan(D, HN, taille=0.8)
        yield from F.L(21, cadre=None, pos='cri', pose=K.nom(HN, 'crie_bras_tendu', 'cri_de_puissance', 'victoire_cornes_du_diable'))
        for t in bobs: t.alive = False
        K.lache_fx(D, tk, fondu=0)
        for a in cinq: a.visible = False
        # ================= #22–25 : dans le serveur =================
        D.mark('cour')
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='ruine')
        DK.visible = CH.visible = True
        kit.gros_plan(D, DK, taille=0.8)
        yield from F.L(23, cadre=None, geste=K.nom(DK, 'crie_poings_leves', 'crie_bras_ouverts'))
        kit.gros_plan(D, CH, taille=0.8)                              # #24 : Chann surveille les mesures
        F.info('Réserve restante', '31 %.', style='alerte', pos='hd', dur=70); kit.sfx(D, 'tech/bips/bip_appareil_01', 0.6)
        yield 44
        CH.pose(K.nom(CH, 'triste', 'gene', 'neutre'))
        yield from F.L(25, cadre=None)
        DK.visible = CH.visible = False
        # ================= #26–37 : le dispositif =================
        D.mark('reserve')
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        plan(E, 0.85)
        yield 16
        d = F.carte(27, style='alerte', pos='hd', son='tech/bips/bip_appareil_03')
        yield d - 24
        yield from F.L(29, cadre=None)
        kit.sfx(D, 'tech/clavier/bouton_interface_04', 0.6)           # #30–32 : l'interface du projet, une option
        n31 = 34 + 70 + F.duree(34)
        F.info('Option', F.texte(31), style='info', pos='hd', dur=n31, slot=0)
        yield 34
        F.carte(32, style='alerte', pos='hd', slot=1, dur=n31 - 34)
        yield 70
        yield from F.L(34, cadre=None)
        kit.sfx(D, 'tech/clavier/bouton_interface_09', 0.8); kit.sfx(D, 'tech/notifications/cloche_verre_03', 0.6)   # #35 : il valide
        F.info('Option', F.texte(31), style='ok', pos='hd', dur=46)
        yield 24
        # #36 : le dispositif se fissure, toute l'énergie passe dans ses bras
        trio()
        C.son('puissance/verre/glace_craque_02', 0.9, at=E); C.son('puissance/electricite/decharge_tesla_01', 0.8, at=E)
        D.fx('r_eclair', 40, 'over', attach=E, off=(6, 18), r=22, n=6, couleur='or')
        D.fx('r_etincelles', 30, 'over', x=E.x + 4, y=E.y + 16, n=20, vitesse=3.0, couleur='or', g=0.0, sol=None)
        K.lache_fx(D, ae, fondu=8)
        ae = K.aura(D, E, 'or', h=E.sh.stand_h * 2.3, intensite=[(0, 0.8), (30, 1.4), (99999, 1.2)], eclairs=2)
        du.vers(0.30, 45)
        yield 50
        # #37–38 : le temps semble ralentir
        plan(E, 0.9)
        C.son('puissance/charge/descente_puissance_03', 0.7); C.son('ambiance/coeur/battement_coeur_lent_01', 0.7, dur=3.0, fo=0.5)
        yield 44
        D.fx('flash', 9, 'screen', color=BLANC, alpha=0.85, curve='in')
        yield 8
        du.stop(fondu=0)

        # ================= #39–55 : les souvenirs (17 × 1,4 s) =================
        D.mark('montage')

        def vig(decor, lum, etat, x0, qui, n=42, z=None, jeu=None):
            for a in mem: a.visible = False
            decor2.pose(D, decor, lumiere=lum, etat=etat)
            xs = []
            for a, dx, face, quoi in qui:
                a.warp(x0 + dx, 0.0); a.face = face; a.visible = True; a.alpha = 1.0; a.trail_n = 0
                if isinstance(quoi, tuple): a.play(K.nom(a, quoi[0]), fps=quoi[1], loop='once', air=False)
                else: a.pose(K.nom(a, *quoi.split('|')), air=False)
                xs.append(x0 + dx)
            cx = (min(xs) + max(xs)) / 2.0
            kit.plan_large(D, cx, z=z or min(5.2, 1920 * 0.6 / (max(xs) - min(xs) + 110.0)), pieds=0.76)
            D.cam.to(n, 'io', cx=cx + 5.0)
            D.fx('flash', 8, 'screen', color=BLANC, alpha=0.55, curve='out')
            if jeu: kit.maintenant(D, jeu(x0), 'fx')
            yield n

        def j_rp(x0):
            DK.play('marche_chapeau_canne', fps=8, loop='loop')
            yield from D.move(DK, x=DK.x + 34, dur=40)

        def j_spar(x0):
            yield 18
            ME.pose('pret_poings')

        def j_tp(x0):
            yield 6
            AS.play('chaos_control_disparition_sol', fps=14, loop='once')
            D.fx('r_teleport', 12, 'over', x=AS.x, y=0, h=36, couleur='chaos', sens=1); C.son('tp_out', 0.5, at=AS)
            yield 9
            AS.warp(x0 + 40, 0.0)
            AS.play('chaos_control_reapparition_sol', fps=14, loop='once')
            D.fx('r_teleport', 12, 'over', x=AS.x, y=0, h=36, couleur='chaos', sens=-1); C.son('tp_in', 0.5, at=AS)
            yield 9
            AS.pose('bras_croises')

        def j_raid(x0):
            for dx in (-95, 105):
                D.fx('r_explosion', 40, 'under', x=x0 + dx, y=26, r=20, force=0.6)
                kit.sfx(D, 'puissance/explosions/explosion_lointaine_01', 0.4)
                yield 16

        def j_repare(x0):
            kit.sfx(D, 'tech/clavier/bouton_interface_06', 0.4)
            for k in range(3):
                D.fx('r_etincelles', 12, 'over', x=MS.x + 10 * MS.face, y=16, n=6, vitesse=2.0, couleur='cyan', sol=0)
                yield 12

        def j_protege(x0):
            D.fx('r_lueur', 40, 'over', x=CH.x, y=18, r=[(0, 6), (30, 30)], couleur='vert', intensite=0.8, sol=False)
            D.fx('r_onde', 30, 'under', x=CH.x, y=16, r=80, force=0.5, couleur='vert')
            kit.sfx(D, 'puissance/teleportation/magie_resonance_01', 0.4, dur=1.3, fo=0.4)
            yield 1

        def j_tk(x0):
            for a, h in ((ER, 52.0), (HN, 70.0)):
                a.warp(a.x, h); a.air = True
                D.fx('r_aura', 42, 'under', attach=a, h=a.sh.stand_h * 1.5, l=a.sh.stand_h * 0.5, couleur='cyan', intensite=0.7, etincelles=2)
                D.go(D.move(a, y=h - 20, dur=38), 'fx')
            kit.sfx(D, 'puissance/teleportation/magie_resonance_02', 0.4, dur=1.3, fo=0.4)
            yield 1

        J, N_ = 'jour', 'normal'
        for v in (
            ('cour', 'aube', N_, 0, [(ME, -34, 1, ('s_etire', 9)), (IN, 34, -1, 'neutre')]),                                         # 39
            ('cour', J, N_, 0, [(ME, -100, 1, ('leve_l_index_explique', 6)), (AS, -10, -1, 'bras_croises'),
                                (LU, 45, -1, 'neutre_bras_croises'), (ER, 100, -1, 'neutre_3_4_calme|neutre_garde_profil')]),        # 40
            ('cour', J, N_, 0, [(ME, -115, 1, ('nerveux_goutte_proteste', 10)), (LU, -55, -1, 'hurle_de_rage'),
                                (AS, 10, -1, 'yeux_fermes_tete_basse|bras_croises'), (IN, 65, -1, 'bras_croises'),
                                (ER, 120, -1, ('gene_puis_facepalm', 12))]),                                                        # 41
            ('memoire', 'espace', N_, MEM, [(ME, -80, 1, 'assis_sol'), (LU, -28, 1, 'assise_jambes_tendues'),
                                            (MS, 28, -1, 'assis_detendu'), (DK, 88, -1, 'assis_poings_leves|assis_par_terre')]),    # 42
            ('cour', 'dore', N_, 0, [(HN, -70, 1, 'victoire_cornes_du_diable'), (DK, -10, 1, 'neutre'), (CH, 80, -1, 'joie_face')],
             42, None, j_rp),                                                                                                       # 43
            ('cour', J, N_, 0, [(ME, -32, 1, ('shadow_boxing_impatient', 10)), (ER, 32, -1, 'neutre_garde_profil')], 42, None, j_spar),  # 44
            ('cour', J, N_, 0, [(AS, -80, 1, 'neutre'), (LU, 110, -1, 'facepalm')], 42, None, j_tp),                                # 45
            ('cour', 'crepuscule', N_, 0, [(DK, 0, 1, 'assis_par_terre')], 42, 4.6, j_raid),                                        # 46
            ('memoire', 'espace', N_, MEM, [(MS, 0, 1, ('accroupi_main_levee', 8))], 42, None, j_repare),                           # 47
            ('memoire', 'espace', N_, MEM, [(CH, 0, 1, ('tient_emeraude', 10))], 42, None, j_protege),                              # 48
            ('cour', J, N_, 0, [(LU, -36, 1, ('engueule_en_pointant', 8)), (ME, 36, -1, ('gene_main_derriere_tete', 8))]),          # 49
            ('cour', 'crepuscule', N_, 0, [(IN, -90, 1, ('psychokinese_tend_la_main', 8)), (ER, 30, -1, 'chute_bras_ecartes'),
                                           (HN, 95, -1, 'bras_ecartes_paumes_ouvertes')], 42, None, j_tk),                         # 50
            ('cour', J, N_, 0, [(LU, -115, 1, 'rire_tete_renversee'), (ME, -60, 1, 'rire'), (MT, 0, 1, 'neutre'),
                                (MS, 55, -1, 'de_face_joie|saute_de_joie'), (DK, 115, -1, 'rire_fixe'), (CH, 165, -1, 'joie_face')]),  # 51
            ('cour', 'dore', N_, 0, [(ME, -50, 1, 'rire'), (MF, 0, -1, ('rire', 6)), (AS, 50, -1, 'neutre_tete_haute')]),           # 52
            ('cour', 'dore', N_, 0, [(ME, -138, 1, 'v_victoire'), (ER, -92, 1, 'victoire_poing_leve'), (HN, -46, 1, 'victoire_cornes_du_diable'),
                                     (MS, 0, 1, 'victoire_poing_en_l_air'), (CH, 46, -1, 'victoire|joie_face'),
                                     (LU, 92, -1, 'rire_tete_renversee'), (AS, 138, -1, 'bras_croises')]),                          # 53
            ('cour', 'rouge', N_, 0, [(ME, -60, 1, 'garde|pret_poings'), (MX, 60, -1, 'menace_griffes')]),                          # 54
            ('cour', 'crepuscule', N_, 0, [(ER, -200, 1, 'neutre_garde_profil'), (IN, -160, 1, 'pret_au_combat|neutre'), (LU, -120, 1, 'en_garde'),
                                           (AS, -80, 1, 'garde_prete'), (ME, -40, 1, 'pret_poings'), (MX, 80, -1, 'bras_croises')]),  # 55
        ):
            yield from vig(*v)
        for a in mem: a.visible = False

        # ================= #56–70 : la poussée finale =================
        D.mark('push')
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        du = K.Duel(C, E, X, u=0.30, schemes=sch, largeur=11.0)
        plan(X, 0.8)                                                  # #56 : retour sur Chronox
        D.fx('flash', 8, 'screen', color=BLANC, alpha=0.7, curve='out')
        yield 36
        plan(E, 0.9)                                                  # #57 : Evan ouvre les yeux
        yield 28
        D.fx('r_onde', 16, 'over', x=E.x, y=E.y + 18, r=90, force=0.8, couleur='or'); C.son('aura', 0.9, at=E)
        yield 12
        D.cam.shake(4, 80)
        yield from F.L(58, cadre=None, pos='cri')
        # #59–60 : toute l'énergie du dispositif dans le Kamehameha
        trio()
        du.puissance(1.6); du.trem = 0.9
        K.lache_fx(D, ae, fondu=4)
        ae = K.aura(D, E, 'or', h=E.sh.stand_h * 3.0, intensite=1.5, eclairs=3) + K.aura(D, E, 'bleu', h=E.sh.stand_h * 2.0, intensite=0.8)
        D.fx('r_onde', 22, 'under', x=E.x, y=E.y + 18, r=220, force=1.0, couleur='or')
        C.son('explosion2', 0.9, at=E); C.son('onde', 0.9, at=E)
        decor2.lumiere(D, E.x, E.y + 18, '#ffe9a0', 1.0, 300, 30)
        du.vers(0.56, 44)
        yield 50
        plan(SA, 0.8, secoue=3)                                       # #61–63
        C.son('tech/bips/bip_appareil_02', 0.6, at=SA)
        yield from F.L(62, cadre=None, pos='cri')
        plan(E, 0.85, secoue=3)
        yield from F.L(63, cadre=None, pos='cri')
        # #64 : Sasaki vide son canon, des pièces s'en détachent
        trio()
        for q in bs: D.fx_set(q, largeur=5.5)
        D.fx('r_debris', 60, 'over', x=gx + 6, y=gy, n=9, force=3.0, dir=30, ouverture=140, g=0.0, sol=C.sol, matiere='metal', taille=3)
        D.fx('r_explosion', 24, 'over', x=gx, y=gy, r=16, force=0.6, couleur='blanc', debris=0, sol=C.sol)
        C.son('puissance/metal/metal_tordu_03', 0.9, at=SA); C.son('explosion1', 0.8, at=SA)
        du.vers(0.68, 40)
        yield 34
        # #65 : Chronox perd le contrôle, son rayon noir se fissure
        large(E, X)
        px, py = du.choc()
        D.fx('r_eclair', 46, 'over', x=X.x - 24, y=py, x2=px + 30, y2=py, couleur='blanc', branches=3)
        C.son('puissance/verre/glace_craque_01', 0.9, at=X)
        du.jb = 2.5; du.vers(0.80, 50)
        yield 44
        plan(X, 0.8, secoue=4)
        yield from F.L(66, cadre=None, pos='cri')
        # #67 : il veut encore monter en puissance — l'attaque combinée traverse son aura
        large(E, X)
        K.lache_fx(D, ax, fondu=3)
        ax = K.aura(D, X, 'violet', sombre=True, h=X.sh.stand_h * 3.0, intensite=[(0, 1.2), (14, 1.8), (30, 0.5), (99999, 0.35)], eclairs=3)
        C.son('aura', 1.0, at=X)
        yield 16
        D.fx('r_onde', 18, 'over', x=X.x, y=X.y + 20, r=130, force=1.0, couleur='blanc'); C.son('coup4', 0.9, at=X); X.flash(3, 1.0)
        du.vers(0.88, 30)
        yield 22
        plan(X, 0.8, secoue=4, n=70)
        yield from F.L(68, cadre=None, pos='cri')
        plan(E, 0.85, secoue=5, n=60)
        yield from F.L(70, cadre=None, pos='cri')
        # ================= #71–76 : le rayon noir cède — Chronox se désintègre =================
        D.mark('final')
        trio(4, 60)
        du.vers(0.985, 12); du.trem = 1.2
        yield 12
        du.stop(fondu=0)
        ex, ey = C._bouche(E)
        kame = [D.fx('r_faisceau', 99999, 'over', x0=ex, y0=ey, x1=XS + 1500, y1=ey, largeur=l, couleur=c, pousse=5, sol=C.sol, impact=False)
                for l, c in ((24.0, 'or'), (15.0, 'bleu'))]
        K.garde_fx(kame)
        K.tremble(D, E, 400, 0.6)
        X.look(E); X.pose(K.nom(X, 'douleur'), air=True)
        D.fx('r_explosion', 30, 'over', x=X.x, y=X.y + 20, r=40, force=1.0, couleur='bleu', debris=0, sol=C.sol)
        C.son('explosion3', 1.0, at=X); C.son('rayon', 0.9, at=E, dur=6.0, fo=1.5); C.son('onde', 0.9)
        C.rig.coup(1.0, 0.0, 1.0)
        C.ralenti('fort!')                                            # LE coup décisif du film : le seul ralenti de la scène

        def desintegre():
            n = 170
            for i in range(n):
                X.alpha = max(0.0, 1.0 - i / float(n)); X.jit = 1.5
                if i % 3 == 0:
                    D.fx('r_etincelles', 26, 'over', x=X.x + 6, y=X.y + 6 + (i * 7) % 30, n=4, vitesse=5.0, dir=0, ouverture=50,
                         couleur='sombre', g=0.0, sol=None)
                if i % 14 == 0:
                    D.fx('r_cristal', 40, 'over', mode='eclats', x=X.x, y=X.y + 20, n=5, force=4.0, dir=0, ouverture=70, taille=2, sol=C.sol)
                if i % 24 == 0: C.son('puissance/verre/glace_craque_0%d' % (1 + (i // 24) % 2), 0.6, at=X)
                yield 1
        D.go(desintegre(), 'fx')
        yield 30
        C.camera(False)                                               # plan moyen : il se défait dans le rayon
        kit.plan_large(D, X.x - 24, z=6.4, pieds=0.5, hc=Y + 26); D.cam.cy = Y + 26; D.cam.shake(4, 60)
        yield from F.L(73, cadre=None, pos='cri')
        # #74–75 : la lumière monte
        trio(3, 140)
        n75 = F.duree(75)
        lum = D.fx('flash', n75 + 70, 'screen', color=(255, 252, 240), alpha=0.55, curve='in'); K.garde_fx(lum)
        yield 20
        F.bg(75, pos='cri')
        yield n75
        # #76 : le Kamehameha l'emporte loin de tous les serveurs ; immense explosion silencieuse
        tir['on'] = False; K.lache_fx(D, bs, surch, gl, fondu=6)
        C.camera(False)
        kit.plan_large(D, XS + 110, z=3.2, pieds=0.5, hc=Y + 45); D.cam.cy = Y + 45
        X.trail_n = 5
        D.go(D.move(X, x=X.x + 560, dur=24, e='in'), 'fx')
        yield 26
        X.visible = False
        D.fx('r_explosion', 44, 'over', x=XS + 385, y=Y + 22, r=120, force=1.0, couleur='blanc', debris=0, sol=C.sol)
        D.fx('r_onde', 30, 'under', x=XS + 385, y=Y + 22, r=420, force=1.0, couleur='blanc')
        yield 24
        # ================= #77–84 : écran blanc, la musique s'interrompt, silence, l'interface =================
        D.mark('blanc')
        K.blanc(D, 34, 14)
        yield 5
        K.lache_fx(D, kame, ae, ax, lum, fondu=0)
        C.fin()
        E.jit = 0.0; E.pose(K.nom(E, 'epuise', 'vol_immobile'), air=True); SA.pose(K.nom(SA, 'vol_fatigue', 'vol_neutre'), 0, air=True)
        K.aura(D, E, 'or', intensite=0.3)
        kit.plan_large(D, XS + 62, z=3.25, pieds=0.5, hc=Y + 48); D.cam.cy = Y + 48
        yield 125                                                     # plusieurs secondes de silence total
        for k, i in enumerate((81, 82, 83, 84)):
            F.info('', F.texte(i), style='ok' if i == 84 else 'info', pos='centre', dur=(4 - k) * 54 + 80, slot=k - 1.5)
            kit.sfx(D, 'tech/clavier/bouton_interface_0%d' % (2 + k), 0.3)
            yield 54
        yield 76
        F.fin(); D.mark('fin')
        yield D.N

    D.run(main())
    return D


def build_juste():
    """2 passes : la 1re mesure (durée, images des temps forts), la 2e cale la musique : l'écran blanc tombe sur la fin du
    grand final de « Heroic Minority » (≈ 122,6 s), donc la montée couvre les souvenirs et la poussée finale"""
    build.marks = {}
    D = build(175.0, 0.0)
    fin, b = D.marks.get('fin'), D.marks.get('blanc')
    if not fin or not b: return D
    build.marks = dict(D.marks)
    return build((fin + 20) / 30.0, max(0.0, 122.6 - b / 30.0))


if __name__ == '__main__':
    film2.run(build_juste, 's36', workers=2, fondu=(10, 24))
