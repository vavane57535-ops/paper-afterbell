"""s19 « Ink et Ashura, mission extérieure » (#0–24) — carton, relais dans l'espace Discord, Combat 6 dans le couloir
(Ink : télékinésie ; Ashura : Chaos Spears ; Metallix incomplets), dilemme devant le noyau, explosion, Chaos Control.

  python3 -I scenes2/s19_mission_exterieure.py [build | png images…]
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import kit, film2, combat2, decor2
from engine.moves import sgn
from scenes2.s19_s20_commun import kit_ink, kit_ashura, kit_metallix, garde_fx, tir, tk_tient, tk_lance

MUS = 'assets/music/libres/05_bataille_epique/dream_raid_full.mp3'
ROBOTS = (250.0, 330.0, 640.0, 930.0, 1180.0, 1330.0, 1580.0, 1640.0)
FOND = 1940.0                      # porte blindée du noyau, au bout du couloir
ZC = 5.0                           # zoom mini de la caméra de combat (persos ≥ 110 px : Ashura ~175 px, Ink ~160 px)


def build(duree=90.0, quiet=False):
    D, S = kit.scene(duree, vue='r2:espace:profond', lumiere='espace')
    F = film2.Film(D, 19)
    I = F.acteur('Ink', x=-90.0, face=1)
    A = F.acteur('Ashura', x=-150.0, face=1)
    R = [kit.acteur(D, 'metallix2', x, face=-1) for x in ROBOTS]
    K = dict(fin6=False, tk=False, ecart=90.0)

    def main():
        kit.musique(D, MUS, debut_s=0.0, db=-5.0, fondu_in=1.5, fondu_out=2.5)
        C = combat2.Combat(D, S, I, A, bornes=(-600.0, FOND), zmin=ZC)
        kit_ink(C, I); kit_ashura(C, A)
        for r in R:
            C.inscrit(r); kit_metallix(C, r); C.regle(r, a_terre='a_genoux_eteint')
            r.mul = (0.80, 0.84, 0.88); r.pose('garde'); r.visible = False       # incomplets : métal terne
        C.camera(False)
        I.visible = A.visible = False; I.pose('neutre'); A.pose('neutre')

        def apparait(a, x, on=True):
            C.effet('teleport', x, 18.0, 1.0, 'gold'); C.son('tp_in' if on else 'tp_out', 0.8, at=x)
            if on: a.warp(x, 0.0)
            a.visible = on

        def court(a, x, v=9.0, anim='court'):
            C._libere(a); a.face = sgn(x - a.x) or a.face; a.play(anim, loop='loop'); a.air = False
            while abs(x - a.x) > v:
                a.x += v * a.face
                yield 1
            a.x = x; C._pose(a, 'guard', air=False)

        def hors_service(r, d, vx=22.0, mur=None):
            return dict(kind='envol', vx=vx, vy=6.0, fin='sol', mur=mur, releve=False)

        # ============================================================ #0 : carton
        kit.plan_large(D, 0.0, z=3.0)
        D.ui('big_text', 84, text='Quelques minutes plus tôt', mode='fade')
        yield 88

        # ============================================================ #1–3 : devant le relais
        decor2.pose(D, 'espace', lumiere='espace', etat='relais')
        kit.plan_large(D, -60.0, z=4.0)
        yield 14
        apparait(A, -150.0); apparait(I, -92.0)                             # Chaos Control : ils arrivent ensemble
        A.pose('neutre'); I.pose('neutre')
        for k in range(5):                                                 # flux d'énergie le long de la structure
            D.fx('r_eclair', 26, 'over', x=-30.0 + 15 * k, y=60.0 + 50.0 * k, x2=40.0 - 12 * k, y2=150.0 + 50.0 * k, couleur='violet',
                 d=690.0, delay=4 + 9 * k)
        yield 30
        kit.plan_a_deux(D, I, A)
        yield from F.L(2)                                                  # « C'est ça ? »
        yield from F.L(3)                                                  # « Normalement. »
        kit.plan_large(D, 40.0, z=4.2)
        ta = D.go(court(A, 330.0), 'act')                                  # #4 : ils entrent
        yield from court(I, 260.0, 12.0, 'court_aura_legere')
        ta.alive = False

        # ============================================================ #4–6 : Combat 6 — le couloir, en travelling continu
        decor2.pose(D, 'usine', lumiere='int_neon', etat='couloir')
        I.warp(-80.0, 0.0); A.warp(-10.0, 0.0); I.face = A.face = 1
        for r in R: r.visible = True

        def cadre(*suj, meneur=None, zmin=ZC):
            """caméra de combat SERRÉE : ce qu'elle suit, et jusqu'où elle a le droit de s'ouvrir (zmin)"""
            C.rig.zmin = zmin; C.rig.serre = 1.0
            C.sujets(*suj, meneur=meneur)

        cadre(A, I, meneur=A); C.camera(True, coupe=True)
        C._pose(A, 'guard', air=False)

        def ink_avance():
            """Ink suit Ashura, main tendue (elle court quand il prend de l'avance) ; immobile quand elle tient une prise"""
            mode, cours = '-', False
            while not K['fin6']:
                if K['tk']:
                    mode = '-'; cours = False; I.face = 1; I.air = False
                    yield 1
                    continue
                ecart = A.x - K['ecart'] - I.x
                cours = ecart > (25.0 if cours else 85.0)
                m_ = 'court_aura_legere' if cours else ('marche_main_tendue' if ecart > 5.0 else None)
                if m_ != mode:
                    if m_: I.play(m_, loop='loop')
                    else: I.pose('main_tendue_psychokinese')
                    mode = m_
                if m_: I.x += min(11.0 if cours else 4.2, ecart)
                I.face = 1; I.air = False
                yield 1

        def ink_saisit(anim='psychokinese_aura'):
            K['tk'] = True; C._libere(I); I.face = 1; I.play(anim, loop='once')

        I.pose('main_tendue_psychokinese')
        D.go(ink_avance(), 'act')
        D.go(court(R[0], 62.0, 7.0), 'act'); D.go(court(R[1], 112.0, 7.0), 'act')      # deux robots foncent sur eux (assez près : tout le monde au cadre)
        yield 18
        ink_saisit()                                                        # #5 : Ink tend la main (plan serré sur elle)…
        cadre(I, A, meneur=I)
        yield 8
        tk_tient(C, I, R[0], dur=76, leve=30.0, geste=None)                 # … et les immobilise tous les deux en pleine course
        tk_tient(C, I, R[1], dur=76, leve=46.0, geste=None)
        C.son('servo' if 'servo' in C.sons else 'metal1', 0.5, at=R[0])
        cadre(I, R[0], R[1], zmin=4.3)                                      # la caméra découvre les deux robots figés en l'air
        yield 22
        cadre(A, R[0], R[1], meneur=A)
        C._libere(A); A.look(R[0]); A.play('chaos_magic_sol', loop='once')   # … Ashura les traverse de ses Chaos Spears
        yield 5
        t1 = D.go(tir(C, A, R[0], 'lance', dur=6, pw=4, reaction=hors_service(R[0], 1)), 'fx')
        t2 = D.go(tir(C, A, R[1], 'lance', dur=7, pw=4, reaction=hors_service(R[1], 1, 26.0), attente=5), 'fx')
        yield 16
        K['tk'] = False
        cadre(A, R[2], meneur=A)
        yield from court(A, R[2].x - 70.0)                                  # #6 : ils avancent, méthodiquement
        yield from C.ruee(A, R[2], 'coup_tranchant', pw=2, res='block')
        yield from C.combo(A, R[2], n=3, pw=1, pw_fin=2, fin='recul', blocs=(1,))
        yield from C.esquive(A, R[2], 'coup_de_poing', sens='dos')
        yield from C.contre(A, R[2], 'coup_de_pied_retourne', pw=4, ralenti='moyen', reaction=hors_service(R[2], -1, 30.0))
        A.face = 1
        cadre(A, R[3], meneur=A)
        D.go(court(R[3], A.x + 120.0, 9.0), 'act')                          # un robot se jette sur eux : plaqué au plafond
        yield 6
        ink_saisit('psychokinese_tend_la_main')
        cadre(I, R[3], meneur=I, zmin=4.3)
        yield 6
        tk_tient(C, I, R[3], dur=900, leve=112.0, tremble=0.4, geste=None, chute=False)
        cadre(R[3], meneur=R[3])                                            # gros plan bref : le robot monte s'écraser au plafond
        yield 9
        C.effet('choc', R[3].x, 168.0, 0.8, 'cyan', 90.0); C.effet('etincelles', R[3].x, 166.0, 0.8, 'white', 270.0)
        C.son('metal3', 0.9, at=R[3]); C.rig.coup(0.0, 1.0, 0.5)
        kit.impact(D, I, R[3], 3, 'robot plaqué au plafond (télékinésie)')
        yield 12
        K['tk'] = False
        cadre(A, I, meneur=A)
        yield from court(A, R[4].x - 150.0)                                 # ils passent dessous sans s'arrêter
        cadre(A, R[4], R[5], meneur=A)
        yield from C.teleport(A, au_dessus=R[4])                           # Chaos Control : d'en haut, trois lances
        A.play('chaos_magic_air', loop='once', air=True)
        yield 3
        D.go(tir(C, A, R[4], 'lance', dur=5, pw=2, reaction=dict(kind='recul', dist=10.0, dur=4)), 'fx')
        D.go(tir(C, A, R[4], 'lance', dur=5, pw=4, reaction=hors_service(R[4], -1, 18.0), attente=5), 'fx')
        D.go(tir(C, A, R[5], 'lance', dur=6, pw=2, reaction=dict(kind='recul', dist=14.0, dur=5), attente=10), 'fx')
        yield 18
        yield from C.frappe(A, R[5], 'plongeon_eagle', pw=4, glisse=9999.0, reaction=hors_service(R[5], 1, 30.0, FOND - 40.0))
        yield from C.retombe(A)
        K['ecart'] = 45.0                                                  # Ink remonte à hauteur d'Ashura : les deux derniers sont pour elle
        cadre(A, I, meneur=A)
        yield from court(A, R[6].x - 120.0)
        for _ in range(30):                                                # (elle arrive à sa hauteur)
            if I.x > A.x - 60.0: break
            yield 1
        ink_saisit()
        cadre(I, R[6], R[7], meneur=I, zmin=4.2)
        yield 6
        tk_tient(C, I, R[6], dur=40, leve=40.0, geste=None); tk_tient(C, I, R[7], dur=40, leve=40.0, geste=None)   # les deux derniers :
        yield 12                                                           # jetés l'un contre l'autre
        cadre(R[6], R[7], meneur=None)                                     # gros plan bref sur le choc
        C._libere(R[6]); C._libere(R[7])
        x6, x7 = R[6].x, R[7].x; m = (x6 + x7) / 2.0
        for i in range(1, 6):
            u = i / 5.0; R[6].x = x6 + (m - 12.0 - x6) * u; R[7].x = x7 + (m + 12.0 - x7) * u
            yield 1
        C._impact(I, R[6], m, R[6].y + 27.0, 4, 'cyan', 1); C.effet('etincelles', m, R[6].y + 27.0, 1.0, 'white', 90.0)
        C.son('metal4', 1.0, at=m); kit.impact(D, I, R[7], 4, "robots jetés l'un contre l'autre (télékinésie)")
        C._reagit(R[6], -1, 4, dict(kind='envol', vx=9.0, vy=3.0, fin='sol', releve=False))
        C._reagit(R[7], 1, 4, dict(kind='envol', vx=9.0, vy=3.0, fin='sol', releve=False))
        yield 10
        cadre(I, R[7], meneur=I, zmin=4.3)                                 # Ink finit le travail : onde de la paume, le robot file
        yield from tk_lance(C, I, R[7], vx=42.0, vy=6.0, fin='sol', pw=5)   # jusqu'au bout du couloir
        yield 4
        K['tk'] = False
        cadre(A, R[7], meneur=R[7])
        yield from C.attendre(R[7], maxi=40)
        cadre(A, I, meneur=A)
        yield from court(A, FOND - 110.0)                                   # la voie du noyau est libre
        yield 10
        K['fin6'] = True
        C.fin(); C.camera(False)

        # ============================================================ #7–17 : le noyau — le message de Chann, le dilemme
        decor2.pose(D, 'usine', lumiere='int_cyan', etat='relais')
        for r in R: r.visible = False
        portail = garde_fx(D.fx('r_lueur', 100000, 'under', x=-330.0, y=40.0, r=48, couleur='violet', intensite=0.7, sol=False,
                                pulsation=0.6))
        I.warp(-420.0, 0.0); A.warp(-480.0, 0.0)
        kit.plan_large(D, -110.0, z=4.4)
        D.go(court(A, -150.0, 11.0), 'act')
        yield from court(I, -80.0, 11.0, 'court_aura_legere')
        I.pose('neutre'); I.face = 1
        yield 8
        A.pose('neutre'); A.face = 1
        kit.gros_plan(D, A)                                                # #7–8 : message de Chann
        C.son('tech/notifications/ding_instrument_01', 0.8)
        F.info('Chann', F.texte(8), style='alerte', pos='haut', dur=100)    # « Quarantaine compromise. »
        yield 50
        yield from F.L(9)                                                  # « Merde. »
        A.look(I)
        yield from F.L(10, cadre='gros')                                   # « Quoi ? »
        I.look(A)
        kit.plan_a_deux(D, I, A)
        yield from F.L(11)                                                 # « Ils sont rentrés. »
        I.face = 1                                                         # #12 : Ink regarde le noyau… puis le portail de retour
        yield 20
        I.face = -1
        yield 20
        yield from F.L(13, cadre='gros')
        yield from F.L(14, cadre='gros')                                   # « Luna est là-bas. »
        yield from F.L(15, cadre='gros')                                   # « Je sais. »
        A.pose('poings_serres')                                            # #16
        kit.gros_plan(D, A)
        yield 30
        yield from F.L(17)                                                 # « Alors on fait vite. »

        # ============================================================ #18–20 : le noyau saute
        kit.plan_large(D, -70.0, z=4.4)
        I.face = 1; I.pose('pleine_puissance'); A.face = 1
        C.son('charge', 0.7, at=I); D.fx('r_lueur', 60, 'over', x=4.0, y=90.0, r=60, couleur='cyan', intensite=0.7, sol=False)
        for k in range(4):                                                 # Ink arrache les protections du noyau
            y = 50.0 + 34.0 * k
            C.effet('etincelles', 2.0, y, 0.9, 'cyan', 180.0); C.son('metal%d' % (1 + k % 4), 0.8, at=0.0); C.son('craque', 0.6, at=0.0)
            D.go(tir(C, I, None, 'bloc', depart=(2.0, y), ctrl=(-70.0, 170.0), cible=(-250.0 - 45.0 * k, 3.0), dur=11, res='rate',
                     taille=6.5), 'fx')
            D.cam.shake(4.0, 6)
            yield 9
        yield from C.charge(A, dur=22, niveau=1.2)                          # Ashura concentre l'énergie du Chaos…
        A.play('chaos_magic_sol', loop='once')
        yield 5
        yield from tir(C, A, None, 'lance', cible=(4.0, 74.0), dur=6, res='rate', taille=10.0)
        C.explosion(4.0, 74.0, 1.3, 'gold'); D.flash(6, alpha=0.85); D.cam.shake(16.0, 14)     # … et la libère au cœur du noyau
        A.pose('neutre'); I.pose('neutre')
        yield 16
        decor2.pose(D, 'usine', lumiere='int_alarme', etat='relais')        # #19 : le relais entier tremble
        D.cam.shake(9.0, 80); C.son('puissance/grondements/tremblement_01', 0.9); C.son('grondement', 0.8, dur=3.0, fo=0.5)
        F.info('', F.texte(20), style='alerte', pos='haut', dur=96)         # RÉSEAU DE DÉPLOIEMENT INTERROMPU.
        C.son('tech/alarmes/alarme_evacuation_01', 0.35, dur=2.6, fo=0.4)
        for k in range(7):
            C.effet('debris', -260.0 + 75.0 * k + 20.0 * math.sin(k * 2.1), 300.0, 0.6); C.son('debris', 0.4, at=-200.0 + 60.0 * k)
            yield 10

        # ============================================================ #21 : les portails de Chronox s'éteignent
        decor2.pose(D, 'espace', lumiere='espace', etat='relais')
        I.visible = A.visible = False
        kit.plan_large(D, 0.0, z=3.0)
        rnd = random.Random(19)
        pts = [garde_fx(D.fx('r_lueur', 100000, 'over', x=rnd.uniform(-330, 330), y=rnd.uniform(30, 300), r=rnd.uniform(15, 24),
                             couleur='rose' if k % 3 else 'cyan', intensite=1.0, sol=False, coeur=0.6, pulsation=0.4)) for k in range(28)]
        C.son('grondement', 0.6, dur=3.0, fo=0.6)
        yield 26
        for k, e in enumerate(pts):
            C.stop([e], 5)
            if k % 3 == 0: C.son('puissance/charge/descente_puissance_0%d' % (1 + (k // 3) % 6), 0.45)
            yield 2
        yield 22

        # ============================================================ #22–24 : Chaos Control, juste avant l'explosion
        decor2.pose(D, 'usine', lumiere='int_cyan', etat='relais')
        I.visible = A.visible = True; I.face = -1; A.face = 1; I.look(A); A.look(I)
        D.cam.shake(7.0, 200); C.son('puissance/grondements/tremblement_01', 0.8)
        kit.gros_plan(D, I)                                                 # texte clair d'Ink sur ses piquants clairs :
        D.fx('shade', 112, 'over', y0=0.56, y1=0.84, amt=0.68, fadein=3, fadeout=6)   # bande sombre derrière le sous-titre
        yield from F.L(22)
        A.pose('charge_poings_serres', 0)
        yield from F.L(23, cadre='gros', pos='cri')                        # « Chaos Control ! »
        kit.plan_large(D, -115.0, z=5.0)
        yield 4
        apparait(A, A.x, False); apparait(I, I.x, False); D.flash(4, alpha=0.6)
        yield 10
        decor2.pose(D, 'espace', lumiere='espace', etat='relais')           # #24 : le relais explose
        kit.plan_large(D, 0.0, z=3.0)
        yield 8
        D.flash(12, alpha=1.0); D.cam.shake(22.0, 40)
        C.son('puissance/explosions/explosion_enorme_01', 1.0); C.son('explosion3', 0.9)
        yield 2
        decor2.pose(D, 'espace', lumiere='espace', etat='normal')           # sous l'éclair blanc : le relais n'existe plus
        for k in range(4): C.effet('debris', -60.0 + 40.0 * k, 90.0 + 60.0 * k, 1.4, d=620.0, delay=3 * k)
        for k, (x, y, r, dl) in enumerate(((0, 170, 150, 0), (-70, 90, 90, 5), (60, 260, 110, 9), (10, 40, 120, 14), (-30, 330, 90, 19))):
            D.fx('r_explosion', 50, 'over', x=float(x), y=float(y), r=float(r), force=1.0, couleur='violet' if k % 2 else 'or', d=620.0,
                 delay=dl)
        yield 30
        C.son('puissance/explosions/explosion_enorme_02', 0.7)
        yield 70
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    return D


def build_juste():
    D = build(100.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 30) / 30.0)


if __name__ == '__main__':
    film2.run(build_juste, 's19', workers=int(os.environ.get('WORKERS', '2')), fondu=(10, 30))
