"""s33 — « Le dernier Chaos Control » (#0–21) : Ashura (Super, à bout), Ink, Erzo, Luna, Hanane contre Chronox cristal.
Cour en ruine au crépuscule -> ciel (trouée vers l'espace) -> retour dans la cour. Combat 14 (#11–19) d'un seul tenant.

  python3 -I scenes2/s33_dernier_chaos_control.py [build | png [images…]]   -> out/film2/s33.mp4
"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(0, ICI)
from engine import kit, film2, combat2, decor2
from engine.director import ease
import s33_s36_commun as K


def build(duree=75.0):
    D, S = kit.scene(duree, vue='r2:cour:ruine', lumiere='crepuscule')
    F = film2.Film(D, 33)
    AS = F.acteur('Ashura', x=-60, face=1, cle='superashura')
    ER = F.acteur('Erzo', x=-150, face=1, cle='hypererzo', pose='assis_epuise')
    IN = F.acteur('Ink', x=-225, face=1, cle='superink', pose='genou_a_terre')
    LU = F.acteur('Luna', x=-300, face=1, pose='accroupie_de_face')
    HN = F.acteur('Hanane', x=-370, face=1, cle='superhanane', pose='accroupie')
    X = F.acteur('Chronox', x=120, face=-1, cle='chronox2', pose='flotte_bras_croises')
    AS.sh.add_anim('chaos_control_leve', ['r5_%d' % i for i in range(0, 13)], fps=10)       # sans les 2 images où il s'efface
    AS.pose('se_releve_genou', 0)
    X.y = 12.0

    def main():
        kit.musique(D, K.DEMISE, debut_s=0.0, db=-8.0, fondu_in=1.5, fondu_out=0.3,
                    cles=[(0, -8.0), (D.marks.get('combat', 99999) - 20, -8.0), (D.marks.get('combat', 99999) + 15, -3.0),
                          (D.marks.get('parle', 99999) - 6, -3.0), (D.marks.get('parle', 99999) + 10, -8.5),
                          (D.marks.get('cc', 99999), -8.0), (D.marks.get('cc', 99999) + 20, -3.0),
                          (D.marks.get('sol', 99999), -4.0), (D.marks.get('sol', 99999) + 30, -8.0)] if D.marks else None)
        kit.sfx(D, 'ambiance/vent/vent_fort_village_01', 0.3, dur=24.0, fi=0.5, fo=1.5)
        C = combat2.Combat(D, S, X, AS, bornes=(-2400, 2400))
        K.kit_chronox(C, X); K.kit_ashura(C, AS); K.kit_hanane(C, HN); K.kit_erzo(C, ER)
        C.sujets(X, AS)
        C.camera(False)
        bob = K.flotte(D, X)
        ax = K.aura(D, X, 'violet', sombre=True, intensite=0.8)
        aa = K.aura(D, AS, 'or', intensite=[(0, 0.75), (40, 0.35), (70, 0.7), (110, 0.3), (150, 0.6), (200, 0.3), (260, 0.55), (99999, 0.4)])

        # ---- #0 : Ashura se relève, son aura dorée faiblit ; il fait toujours face à Chronox
        kit.plan_a_deux(D, AS, X, remplir=0.62)
        yield 14
        AS.play('se_releve_genou', fps=9, loop='once')
        yield 30
        AS.pose('poing_serre')
        yield 8
        yield from F.L(1, cadre='gros', pose='regarde_de_haut')
        yield from F.L(2, cadre='gros')
        # ---- #3 : les autres se remettent sur pied
        kit.plan_groupe(D, HN, LU, IN, ER)
        yield 10
        ER.play('se_retablit', fps=8, loop='once'); yield 9
        ER.pose('neutre_garde_profil'); IN.pose('pret_au_combat'); yield 9
        LU.pose('en_garde'); yield 8
        HN.pose('neutre_poings_sur_hanches'); yield 16
        AS.face = -1; AS.pose('dos_trois_quarts')                       # il se tourne à demi vers eux
        yield from F.L(4, cadre='gros')
        yield from F.L(5, cadre='gros', pose='parle_bouche_ouverte')
        yield from F.L(6, cadre='gros')
        yield from F.L(7, cadre='gros', pose='crie_bras_leve')
        yield from F.L(8, cadre='gros')
        # ---- #9 : Luna sourit et ravive ses flammes
        kit.gros_plan(D, LU)
        LU.play('flammes_dans_les_mains_3_4', fps=10, loop='once')
        al = K.aura(D, LU, 'feu', intensite=[(0, 0.0), (16, 1.0), (99999, 0.9)])
        C.son('puissance/feu/boule_de_feu_01', 0.7, at=LU)
        yield 26
        yield from F.L(10, cadre=None, pose='flamme_dans_la_paume_fixe')

        # ================= COMBAT 14 — l'ouverture (une seule phrase : Chronox passe de main en main) =================
        D.mark('combat')
        bob.alive = False
        AS.face = 1; AS.pose('garde', 3)
        IN.x = -170; HN.x = -330; ER.x = -250; LU.x = -420
        C.camera(True, coupe=True); C.reprise()
        C.sujets(X, AS, meneur=X)
        # Chronox attaque le premier ; Ashura, à bout, ne fait plus que parer
        yield from C.ruee(X, AS, 'griffe_lourde', pw=3, res='block')
        yield from C.combo(X, AS, coups=['coup_de_pied', 'griffe_ronde', 'coup_de_poing_2'], pw=2, pw_fin=3, blocs=(0, 1),
                           fin=dict(kind='recul', dist=70, dur=12, poussiere=True))
        # #11 — il arme le coup de grâce… Ink l'immobilise
        X.pose('menace_griffes_levees')
        yield 5
        IN.x = X.x - 150; IN.look(X)
        IN.play('psychokinese_aura', fps=10, loop='once')
        C.sujets(X, IN, meneur=X)
        ei = K.aura(D, X, 'cyan', dur=40, intensite=1.1, keep=False)
        D.fx('r_eclair', 34, 'over', x=IN.x + 16, y=IN.y + 26, x2=X.x - 4, y2=X.y + 22, couleur='cyan', branches=2)
        C.son('eclair', 0.7, at=X); C.son('puissance/teleportation/magie_resonance_01', 0.6, at=X, dur=2.0, fo=0.6)
        K.tremble(D, X, 34, 1.3)
        yield 14
        # Hanane fonce : décharge électrique
        C.sujets(X, HN, meneur=HN)
        yield from C.ruee(HN, X, 'attaque_en_boule', pw=3, scheme='green', reaction=dict(kind='recul', dist=26, dur=7))
        for mv, pw in (('eclair_du_doigt', 2), ('attaque_en_boule', 2), ('eclair_du_doigt', 3)):
            D.fx('r_eclair', 10, 'over', attach=X, off=(0, 18), r=26, n=5, couleur='vert')
            C.son('puissance/electricite/decharge_tesla_0%d' % (1 + pw % 2), 0.9, at=X)
            yield from C.frappe(HN, X, mv, pw=pw, vite=1.25, recup=1, pousse=12, scheme='green')
        D.fx('r_eclair', 16, 'over', attach=X, off=(0, 18), r=34, n=7, couleur='vert')
        decor2.lumiere(D, X.x, 20, '#7dff5a', 1.0, 160, 10)
        # Erzo arrive par-dessous et l'envoie dans les airs
        ER.x = X.x - 150; ER.look(X)
        C.sujets(X, ER, meneur=ER)
        yield from C.lanceur(ER, X, 'bond_explosif_uppercut', pw=5, ralenti='moyen', hauteur=190, montee=10, suit=False)
        C.sujets(X, meneur=X)
        yield 6
        # ---- coupe DANS le mouvement : Chronox crève les nuages (ciel, trouée vers l'espace)
        S.halt(X); K.coupe_fx(D)
        decor2.pose(D, 'ciel', lumiere='crepuscule', etat='trouee')
        D.mark('ciel')
        for a in (ER, HN): a.visible = False
        X.x, X.y = 0.0, 230.0; X.pose('projete', 0, air=True)
        C.rig.resync(True)
        C.effet('vent', 0, 0, 0.9, 'white', 90.0, dur=16)
        kit.sfx(D, 'puissance/vent/vent_continu_05', 0.45, dur=14.0, fi=0.2, fo=1.0)
        y0 = X.y
        for i in range(1, 15):
            X.y = y0 + 100.0 * ease(i / 14.0, 'out')
            yield 1
        X.pose('projete', 1, air=True)
        # #12 — Luna l'enferme dans un tourbillon de flammes
        LU.x, LU.y = X.x - 135, X.y - 150; LU.look(X); LU.visible = True
        C.sujets(X, LU, meneur=X)
        LU.trail_n = 4
        yield from D.move(LU, y=X.y - 4, dur=9, e='out')
        LU.trail_n = 0
        LU.play('invoque_vortex_de_feu', fps=12, loop='once')
        yield 8
        feu = [D.fx('r_aura', 99999, 'under', attach=X, off=(0, -30), h=118, l=50, couleur='feu', intensite=1.35, etincelles=16),
               D.fx('r_aura', 99999, 'over', attach=X, off=(0, -30), h=118, l=50, couleur='feu', devant=1.0, intensite=0.75, etincelles=0),
               D.fx('r_feu', 99999, 'over', mode='braises', attach=X, off=(0, -10), l=60, h=90, n=26)]
        K.garde_fx(feu)
        C.son('puissance/feu/tornade_feu_02', 0.85, at=X, dur=9.0, fi=0.15, fo=1.2)
        C.effet('onde', X.x, X.y + 18, 1.0, 'fire'); C.rig.coup(0.0, 0.3, 0.7)
        decor2.lumiere(D, X.x, X.y + 20, '#ff9a3c', 1.0, 260, 40)
        X.pose('douleur', air=True); K.tremble(D, X, 40, 1.0)
        yield 26
        # #13 — Ashura traverse le feu et lui saisit le bras
        AS.x, AS.y = X.x - 380, X.y + 4; AS.look(X)
        C.sujets(X, AS, meneur=AS)
        yield from C.ruee(AS, X, 'griffe', pw=2, reaction='aucune', scheme='gold')
        AS.pose('griffe', 3, air=True); X.look(AS); X.pose('surpris', air=True)
        D.mark('parle')
        yield 8
        C.camera(False)
        yield from F.L(14, cadre='gros')
        yield from F.L(15, cadre='gros')
        # #16 — l'énergie du Chaos Control se concentre ; Chronox se débat, Ink le ralentit de ses dernières forces
        D.mark('cc')
        C.camera(True, coupe=True)
        IN.x, IN.y = X.x + 150, X.y - 6; IN.face = -1; IN.visible = True; IN.pose('levitation_aura', 0, air=True)
        C.sujets(X, AS, IN, meneur=X)
        X.pose('douleur', air=True); K.tremble(D, X, 60, 1.6)
        D.fx('r_eclair', 60, 'over', x=IN.x - 14, y=IN.y + 26, x2=X.x + 6, y2=X.y + 20, couleur='cyan', branches=2)
        K.aura(D, X, 'cyan', dur=62, intensite=1.0, keep=False)
        C.son('puissance/teleportation/magie_resonance_02', 0.7, at=X, dur=3.0, fo=0.8)
        AS.pose('tient_emeraude', air=True)
        D.fx('r_boule', 50, 'over', x=(AS.x + X.x) / 2, y=X.y + 24, r=[(0, 3), (46, 30)], couleur='chaos', aspire=26, eclairs=4)
        yield from C.charge(AS, dur=40, scheme='green', niveau=1.4, pose=False)
        C.camera(False)
        kit.gros_plan(D, AS, taille=0.9)
        AS.play('chaos_control_leve', fps=14, loop='once')
        n = F.bg(17, pos='cri')
        yield 24
        # #18–19 — immense lumière blanche : Chronox disparaît du serveur
        K.blanc(D, 26, 9)
        C.son('explosion3', 0.9); C.son('onde', 0.9); C.son('puissance/teleportation/magie_scintille_07', 0.7)
        yield 6
        K.lache_fx(D, feu, ax, fondu=0)
        X.visible = False; IN.visible = False; LU.visible = False
        AS.pose('flotte', air=True); K.lache_fx(D, aa, fondu=30)
        kit.plan_large(D, AS.x + 40, z=4.2, pieds=0.5, hc=AS.y + 20); D.cam.cy = AS.y + 22
        D.fx('r_etincelles', 40, 'over', x=X.x, y=X.y + 20, n=40, vitesse=2.2, couleur='chaos', g=0.02, sol=None)
        D.fx('r_onde', 22, 'under', x=X.x, y=X.y + 20, r=220, force=1.0, couleur='blanc')
        yield max(34, n - 30)
        # #20 — à bout de forces, Ashura tombe…
        AS.play('chute_au_sol', fps=7, loop='once')
        yield from D.move(AS, y=AS.y - 190, dur=20, e='in')
        # … jusque dans la cour
        K.coupe_fx(D)
        decor2.pose(D, 'cour', lumiere='crepuscule', etat='ruine')
        D.mark('sol')
        AS.x, AS.y = -40.0, 210.0; AS.face = 1
        kit.plan_large(D, -30, z=4.6)
        vy = -9.0
        while AS.y > 0:
            AS.y = max(0.0, AS.y + vy); vy -= 0.9
            yield 1
        AS.pose('a_terre', 2, air=False)
        C.effet('poussiere', AS.x - 10, 0, 0.9, sens=-1); C.effet('poussiere', AS.x + 10, 0, 0.9, sens=1)
        C.son('chute', 0.9, at=AS); D.cam.shake(7, 8); decor2.choc(D, AS.x, 0, 0.5)
        yield 40
        AS.pose('se_releve_genou', 0)                                   # un genou à terre, essoufflé
        yield 12
        kit.gros_plan(D, AS, taille=1.0)
        yield from F.L(21, cadre=None)
        D.cam.to(70, 'io', cy=D.cam.cy + 26)                            # le regard monte vers le ciel
        yield 50
        C.fin(); F.fin(); D.mark('fin')
        yield D.N

    D.marks.update(getattr(build, 'marks', {}))
    D.run(main())
    return D


def build_juste():
    """2 passes : la 1re mesure (durée réelle, images des temps forts pour les niveaux de musique), la 2e construit juste"""
    D = build(90.0)
    build.marks = {k: v for k, v in D.marks.items() if k in ('combat', 'parle', 'cc', 'sol')}
    fin = D.marks.get('fin')
    return build((fin + 16) / 30.0) if fin else D


if __name__ == '__main__':
    film2.run(build_juste, 's33', workers=2, fondu=(10, 16))
