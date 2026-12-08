"""s34 — « La confrontation finale » (#0–42) : Super Evan contre Chronox cristal, espace profond. Le discours d'Evan, le
KA-ME-HA-ME-HA (inserts : les membres dans la cour, Alfa en souvenir), puis le CLASH DE RAYONS tenu pendant les répliques :
Evan repousse, Chronox reprend le dessus — la scène finit sur le duel, sans vainqueur.

  python3 -I scenes2/s34_confrontation_finale.py [build | png [images…]]   -> out/film2/s34.mp4
"""
import os, sys, math, random
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(0, ICI)
from engine import kit, film2, combat2, decor2
import s33_s36_commun as K

XS, Y = 8000.0, 400.0            # la bataille (espace profond) : loin de la cour, pas de sol
MEM = -3000.0
BLANC = (255, 255, 255)
DEBUT = 44.9                     # la musique reprend où s33 s'arrête (s33 = 1347 images)
SX = '#0c0018'                   # contour des sous-titres de Chronox : violet presque noir (son #2a0050 se perd sur ses halos violets)


def build(duree=130.0):
    D, S = kit.scene(duree, vue='r2:espace:profond', lumiere='espace')
    F = film2.Film(D, 34)
    E = F.acteur('Evan', x=XS - 150, face=1, cle='superevan')
    X = F.acteur('Chronox', x=XS + 90, face=1, cle='chronox2')
    E.y = X.y = Y; X.visible = False
    DK = F.acteur('Darky', x=-150, face=1, cle='darky'); CH = F.acteur('Chann', x=-98, face=1, cle='chann')
    ER = kit.acteur(D, 'erzo', -50, 1); AS = kit.acteur(D, 'ashura', 0, 1); LU = kit.acteur(D, 'luna', 50, -1)
    IN = kit.acteur(D, 'ink', 100, -1); HN = kit.acteur(D, 'hanane', 150, -1)
    membres = (DK, CH, ER, AS, LU, IN, HN)
    for a, n in ((DK, ('poings_au_ciel_dents_serrees', 'bras_au_ciel')), (CH, ('poing_leve', 'regarde_en_haut')), (ER, ('victoire_poing_leve',)),
                 (AS, ('bras_leves',)), (LU, ('regarde_le_ciel_bras_ecartes', 'crie_bras_leve')), (IN, ('main_tendue_aura', 'neutre')),
                 (HN, ('bras_ecartes_paumes_ouvertes',))):
        a.pose(K.nom(a, *n)); a.visible = False
    MF = kit.acteur(D, 'alfa', MEM, 1); MF.visible = False
    mk = getattr(build, 'marks', {})

    def main():
        ch, cl = mk.get('chant', 10 ** 6), mk.get('clash', 10 ** 6)
        kit.musique(D, K.DEMISE, debut_s=DEBUT, db=-11.0, fondu_in=0.4, fondu_out=0.4,
                    cles=[(0, -11.0), (ch - 20, -11.0), (ch + 40, -7.5), (cl - 10, -7.0), (cl + 12, -3.0)] if mk else None)
        C = combat2.Combat(D, S, E, X, bornes=(XS - 3000, XS + 3000), zmin=3.2)
        C.sol = -4000.0                                              # pas de sol dans l'espace profond
        K.kit_evan(C, E); K.kit_chronox(C, X)
        C.camera(False)
        C._pose(E, 'charge')                                         # mains près de la hanche
        sch = ('blue', 'purple')
        ae = K.aura(D, E, 'or', intensite=0.7)
        hx, hy = E.x - 13.0, E.y + 21.0
        sph = [D.fx('r_boule', 99999, 'under', x=hx, y=hy, r=5.5, couleur='bleu', aspire=18, eclairs=2)]   # derrière lui : il reste lisible
        K.garde_fx(sph)

        def boule(r):
            D.fx_set(sph[0], r=r * 0.6)

        rnd = random.Random(34); luc = dict(on=True)

        def lucioles():                                              # des centaines de petites lumières l'alimentent
            cs = ('cyan', 'or', 'blanc', 'vert', 'rose', 'bleu'); k = 0
            while luc['on']:
                for _ in range(2):
                    a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(140, 300); n = rnd.randint(26, 40)
                    x0, y0 = hx + d * math.cos(a), hy + d * math.sin(a) * 0.75
                    D.fx('r_lueur', n, 'over', x=[(0, x0), (n, hx)], y=[(0, y0), (n, hy)], r=2.0, couleur=cs[k % 6], intensite=0.9, sol=False)
                    k += 1
                yield 2
        D.go(lucioles(), 'fx')

        def plan(a, taille=0.82, secoue=0, n=40, **kw):
            C.camera(False); kit.gros_plan(D, a, taille=taille, **kw)
            if secoue: D.cam.shake(secoue, n)

        def large(*suj):
            C.camera(True, coupe=True); C.sujets(*suj)

        def large_duel(z=4.2, n=0, dx=0.0, dx2=None, z2=None, secoue=2):
            """plan large du clash, serré sur les deux tireurs (bouches à ~0,27 et ~0,73 de la largeur : le point de choc
            parcourt presque tout l'écran) ; travelling `dx` -> `dx2` / zoom `z` -> `z2` en n images"""
            C.camera(False)
            mx = (E.x + X.x) / 2
            kit.plan_large(D, mx + dx, z=z, pieds=0.5, hc=Y + 20); D.cam.cy = Y + 20
            if n: D.cam.to(n, 'io', cx=mx + (dx if dx2 is None else dx2), z=z2 or z)
            if secoue: D.cam.shake(secoue, max(20, n))

        rec = dict(a=0.0, b=0.0, f0=0, n=1)                         # recul d'Evan pendant le clash (unités monde)

        def rec_v():
            t = min(1.0, max(0.0, (D.f - rec['f0']) / float(rec['n']))); t = t * t * (3 - 2 * t)
            return rec['a'] + (rec['b'] - rec['a']) * t

        def recul(v, n):
            rec.update(a=rec_v(), b=float(v), f0=D.f, n=max(1, int(n)))

        def recul_tache(du):                                         # après la tâche du duel (même catégorie) : elle
            while True:                                              # remet E.x chaque image ; on le décale et on recolle
                v = rec_v()                                          # le départ du rayon sur ses mains
                if v and du.fx is not None:
                    E.x -= E.face * v
                    ax_, ay_ = C._bouche(E); D.fx_set(du.fx, xa=ax_, ya=ay_)
                yield 1

        # ================= #0–4 : Chronox réapparaît =================
        kit.plan_large(D, XS + 90, z=4.6, pieds=0.5, hc=Y + 20); D.cam.cy = Y + 20
        yield 18
        K.blanc(D, 14, 3, alpha=0.8)
        D.fx('r_teleport', 14, 'over', x=X.x, y=X.y, h=44, couleur='chaos', sens=-1)
        C.son('tp_in', 0.9, at=X); C.son('puissance/teleportation/magie_scintille_07', 0.6, at=X)
        yield 3
        X.visible = True; X.pose(K.nom(X, 'surpris'), air=True)
        yield 34
        plan(X, 0.8)
        yield from F.L(1, cadre=None, stroke_fill=SX, pose=K.nom(X, 'flotte_neutre', 'neutre'))
        # #2 : une lumière bleue éclaire son corps
        D.fx('r_lueur', 60, 'under', x=X.x - 34, y=X.y + 20, r=[(0, 4), (36, 44)], couleur='bleu', intensite=[(0, 0.0), (36, 0.85)], sol=False)
        decor2.lumiere(D, X.x - 20, X.y + 20, '#4aa8ff', 1.0, 220, 50)
        C.son('charge', 0.6, at=E)
        yield 34
        X.face = -1                                                   # #3 : il se retourne
        yield 10
        large(E, X)
        yield 64
        plan(X, 0.8)
        yield from F.L(4, cadre=None, stroke_fill=SX, pose=K.nom(X, 'colere', 'flotte_neutre'))
        # ================= #5–15 : le discours d'Evan =================
        plan(E, 0.85)
        yield from F.L(5, cadre=None)
        large(E, X)                                                   # #6 : l'énergie s'accumule
        boule(10.0); C.son('charge', 0.7, at=E)
        yield 34
        plan(E, 0.6)
        yield from F.L(7, cadre=None)
        plan(X, 0.5, secoue=2, n=50)                                  # #8 : Chronox charge sa propre énergie
        X.pose(K.nom(X, 'concentration_vol', 'cri_pouvoir_vol'), 0, air=True)
        ax = K.aura(D, X, 'violet', sombre=True, intensite=[(0, 0.0), (30, 0.95), (99999, 0.85)])
        D.fx('r_onde', 18, 'under', x=X.x, y=X.y + 20, r=110, force=0.7, couleur='violet')
        C.son('aura', 0.8, at=X); C.son('grondement', 0.6, dur=2.0, fo=0.5)
        yield 46
        plan(E, 0.95)
        yield from F.L(9, cadre=None)
        plan(X, 0.6)                                                  # #10 : les yeux dans les yeux
        yield 22
        plan(E, 0.75)
        yield from F.L(11, cadre=None)
        n13 = F.duree(13)                                             # #12–13 : la caméra tourne lentement autour de lui
        plan(E, 0.66, cote=0.62, tete=0.05)                           # travelling latéral (il glisse vers la droite de
        D.cam.roll = -3.5                                             # l'image, cadré haut : au-dessus du texte) + l'horizon qui
        D.cam.to(n13 + 16, 'io', cx=D.cam.cx - 13.0, roll=3.5, cy=D.cam.cy + 2.0)   # bascule lentement : on tourne autour de lui
        boule(12.0)
        yield 10
        yield from F.L(13, cadre=None)
        D.cam.tw.pop('roll', None); D.cam.roll = 0.0
        # #14 : son aura s'étend brutalement
        large(E, X)
        K.lache_fx(D, ae, fondu=4)
        ae = K.aura(D, E, 'or', h=E.sh.stand_h * 2.6, intensite=[(0, 0.8), (10, 1.5), (40, 1.0), (99999, 0.9)], eclairs=2)
        D.fx('r_onde', 22, 'under', x=E.x, y=E.y + 18, r=240, force=1.0, couleur='or')
        C.son('explosion2', 0.9, at=E); C.son('aura', 0.9, at=E)
        decor2.lumiere(D, E.x, E.y + 18, '#ffe9a0', 1.0, 300, 30); C.rig.coup(-1.0, 0.0, 0.8)
        yield 30
        plan(E, 1.0, secoue=4, n=50)
        yield from F.L(15, cadre=None, pos='cri')
        # ================= #16–26 : KA-ME-HA-ME-HA =================
        D.mark('chant')
        plan(E, 0.7, secoue=2, n=60)
        boule(14.0); C.son('charge', 0.8, at=E)
        yield from F.L(17, cadre=None, pos='cri')
        # #18 : dans la cour, les membres lèvent les mains vers le ciel — plan moyen sur 4 d'entre eux (~2 s), bras levés,
        # leurs petites lumières montent vers le ciel (vers Evan) et la caméra les suit en montant
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='ruine')
        grp = (DK, ER, AS, CH)
        for a, x, fc in ((DK, -78.0, 1), (ER, -28.0, 1), (AS, 24.0, -1), (CH, 72.0, -1)):
            a.warp(x, 0.0); a.face = fc; a.visible = True
        kit.plan_groupe(D, *grp, marge=0.09)
        D.cam.to(58, 'io', cy=D.cam.cy + 22.0)
        kit.sfx(D, 'ambiance/foule_reactions/acclamations_foule_01', 0.35, dur=2.0, fi=0.15, fo=0.5)
        kit.sfx(D, 'puissance/teleportation/magie_scintille_07', 0.45)
        cs = ('cyan', 'or', 'vert', 'rose', 'blanc', 'bleu', 'or')
        mains = []
        for k, a in enumerate(grp):                                   # une lueur dans leurs mains levées
            x0, x1, y0, y1 = kit.bbox(a); mains.append(((x0 + x1) / 2, y1))
            D.fx('r_lueur', 58, 'over', x=(x0 + x1) / 2, y=y1 - 2, r=[(0, 2.0), (12, 6.5)], couleur=cs[k], intensite=[(0, 0.0), (10, 0.8), (58, 0.6)], sol=False)
        for k in range(28):
            xm, ym = mains[k % 4]; xm += rnd.uniform(-4.0, 4.0)
            D.fx('r_lueur', 30, 'over', x=[(0, xm), (30, xm + rnd.uniform(-12.0, 12.0))], y=[(0, ym), (30, ym + 110.0)],
                 r=[(0, 3.0), (8, 6.0), (30, 4.5)], couleur=cs[k % 7], intensite=1.0, sol=False)
            if k % 2: yield 4
        yield 2
        for a in membres: a.visible = False
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        plan(E, 0.9, secoue=3, n=60)
        boule(16.0)
        yield from F.L(19, cadre=None, pos='cri')
        # #20 : Chronox concentre toute son énergie négative — une sphère noire
        plan(X, 0.5, secoue=3, n=50)
        C._pose(X, 'charge')
        bx, by = C._bouche(X)
        sn = D.fx('r_boule', 99999, 'over', x=bx - 14, y=by, r=[(0, 3), (40, 20), (99999, 20)], couleur='violet', sombre=True, aspire=14, eclairs=4)
        K.garde_fx(sn)
        C.son('charge', 0.9, at=X); C.son('grondement', 0.7, dur=2.2, fo=0.5)
        yield 46
        large(E, X)                                                   # #21 : face à face, les deux sphères
        boule(18.0)
        n = F.bg(21, pos='cri')
        yield n
        # #22 : Alfa, souriante — avant leur dispute
        decor2.pose(D, 'memoire', lumiere='espace', etat='normal')
        MF.visible = True; MF.play('rire', fps=6, loop='once')
        C.camera(False)
        kit.gros_plan(D, MF, taille=0.8)
        D.fx('flash', 8, 'screen', color=BLANC, alpha=0.8, curve='out')
        kit.sfx(D, 'tech/notifications/cloche_verre_01', 0.35)
        yield 26
        D.fx('flash', 5, 'screen', color=BLANC, alpha=0.8, curve='in')
        yield 4
        MF.visible = False
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        plan(E, 1.1, secoue=4, n=60)
        boule(20.0)
        yield from F.L(23, cadre=None, pos='cri')
        # #24 : Chronox relâche son rayon noir
        plan(X, 0.5, secoue=6, n=14)
        C._pose(X, 'rayon'); D.fx_set(sn, r=26.0)
        C.son('tir', 1.0, at=X); X.flash(3, 0.8)
        yield 12
        # #25 : HAAAAAAAAAA !
        plan(E, 0.8, secoue=6, n=20)
        n = F.bg(25, pos='cri')
        yield 14
        # #26 : les deux rayons se rencontrent — explosion de lumière
        D.mark('clash')
        luc['on'] = False; K.lache_fx(D, sph, sn, fondu=2)
        du = K.Duel(C, E, X, u=0.5, schemes=sch, largeur=11.0, vol=0.55)
        kit.maintenant(D, recul_tache(du))
        C.camera(False); kit.plan_large(D, XS - 30, z=3.4, pieds=0.5, hc=Y + 20); D.cam.cy = Y + 20
        C.son('tir', 1.0, at=E)
        yield 6
        px, py = du.choc()
        D.fx('r_explosion', 40, 'over', x=px, y=py, r=70, force=1.0, couleur='blanc', debris=0, sol=C.sol)
        D.fx('r_onde', 30, 'under', x=px, y=py, r=420, force=1.0, couleur='blanc')
        K.blanc(D, 16, 3, alpha=0.9)
        C.son('explosion3', 1.0); C.son('onde', 1.0)
        D.cam.shake(10, 16)
        C.ralenti('fort')                                             # le seul ralenti de la scène : la collision
        yield max(44, n - 20)
        # ================= #27–42 : le clash =================
        large_duel(4.0, n=92, z2=4.3); du.trem = 0.7                 # #27–29 : bloqués au milieu, chacun force
        du.vers(0.36, 30)
        yield 34
        du.vers(0.64, 30)
        yield 34
        du.vers(0.5, 20)
        yield 24
        plan(X, 0.82, secoue=3, n=90)
        yield from F.L(30, cadre=None, stroke_fill=SX)
        plan(E, 0.85, secoue=4, n=50)
        yield from F.L(31, cadre=None, pos='cri')
        large_duel(4.1, n=84, dx=-10.0, dx2=25.0, z2=4.4)            # #32 : le Kamehameha repousse le rayon noir
        D.fx('r_onde', 18, 'under', x=E.x, y=E.y + 18, r=160, force=0.8, couleur='or'); C.son('aura', 0.8, at=E)
        du.vers(0.86, 70)                                             # (la caméra suit le point de choc vers Chronox)
        yield 84
        # #33–35 : retour au serveur
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='ruine')
        DK.visible = CH.visible = True; DK.warp(-60, 0.0); CH.warp(70, 0.0)
        C.camera(False); kit.gros_plan(D, DK, taille=0.8)
        yield from F.L(34, cadre=None, pos='cri', pose=K.nom(DK, 'pointe_du_doigt', 'bras_au_ciel'))
        kit.gros_plan(D, CH, taille=0.8)
        yield from F.L(35, cadre=None, geste=K.nom(CH, 'appelle_deux_mains', 'agite_les_bras'))
        DK.visible = CH.visible = False
        # #36 : Chronox hurle, son aura grandit — le rayon noir se stabilise puis reprend
        decor2.pose(D, 'espace', lumiere='espace', etat='profond')
        plan(X, 0.5, secoue=5, n=40)
        K.lache_fx(D, ax, fondu=3)
        ax = K.aura(D, X, 'violet', sombre=True, h=X.sh.stand_h * 2.8, intensite=[(0, 0.9), (10, 1.8), (99999, 1.4)], eclairs=3)
        D.fx('r_onde', 20, 'under', x=X.x, y=X.y + 20, r=200, force=1.0, couleur='violet')
        C.son('explosion2', 0.9, at=X); C.son('aura', 1.0, at=X)
        du.vers(0.78, 24)
        yield 36
        large_duel(4.2, n=76, z2=4.4)                                # #37 : Evan recule (caméra fixe : on le voit glisser
        du.vers(0.38, 70); du.ja = 2.0; du.trem = 0.9; recul(16.0, 60)  # en arrière), il cède du terrain
        C.son('souffle', 0.8, at=E)
        yield 76
        plan(E, 0.7, secoue=3)
        yield from F.L(38, cadre=None)
        large_duel(4.0, n=118, dx=0.0, dx2=-30.0, z2=4.8, secoue=3)  # #39–40 : il donne tout, Chronox monte encore ;
        D.fx('r_onde', 18, 'under', x=E.x, y=E.y + 18, r=160, force=0.8, couleur='or'); C.son('aura', 0.8, at=E)
        du.vers(0.47, 22)                                             # le rayon noir arrive presque sur ses mains et la
        yield 26                                                      # caméra se resserre sur lui
        du.vers(0.10, 84); recul(28.0, 84)
        yield 92
        plan(X, 0.82, secoue=5, n=70)
        yield from F.L(41, cadre=None, pos='cri', stroke_fill=SX)
        K.lache_fx(D, ae, fondu=6)
        ae = K.aura(D, E, 'or', intensite=[(0, 0.9), (20, 0.5), (40, 0.8), (60, 0.45), (99999, 0.6)])   # son aura vacille
        plan(E, 0.5, secoue=4, n=90)                                  # #42 : il serre les dents, ses bras tremblent
        du.ja = 4.0; du.vers(0.07, 40); recul(31.0, 40)
        C.son('ambiance/coeur/battement_coeur_lent_01', 0.7, dur=2.4, fo=0.5)
        yield 74
        for e in du.evs:                                              # le son du duel s'éteint avec l'image
            e['dur'] = max(0.1, min(e.get('dur', 6.0), (D.f + 20 - e['f']) / 30.0)); e['fo'] = min(0.5, e['dur'] / 2)
        C.fin(); F.fin(); D.mark('fin')
        yield D.N

    D.run(main())
    return D


def build_juste():
    """2 passes : la 1re mesure (durée, images du chant et du clash pour les niveaux de musique), la 2e construit juste"""
    build.marks = {}
    D = build(130.0)
    fin = D.marks.get('fin')
    if not fin: return D
    build.marks = dict(D.marks)
    return build((fin + 14) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's34', workers=2, fondu=(8, 12))
