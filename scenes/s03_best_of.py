"""SCÈNE 3 « Le best-of » (2:40 -> 4:15 dans la structure ; fiche story/structure.md §4 sc. 3) — #général, soir chaud.
Les huit, présentés chacun par son gag en gros plan avec une étiquette façon messagerie (nom + couleur du rôle + statut).
Vannes du tac au tac (ref_serveur §1 et §5) ; le seul « coup » : Evan éteint l'alarme d'un coup de pied sauté qui défonce le
bouton (recette « moyen » de analysis/ref_combat.md §2.3), plus la tape dans la main électrique d'Hanane (« léger »).
Fin : le message piégé, Ink (de dos) prévient, « Oui oui. », la fenêtre « Autoriser » rouge dans les yeux de Sasaki, le doigt,
clic : coupure sèche, les rires continuent devant la télé.

  python3 -I scenes/s03_best_of.py            construit, mixe, rend out/film/s03.mp4 (+ _timeline.json, _credits.txt, _planche.jpg)
  python3 -I scenes/s03_best_of.py build      construction + timeline + crédits seulement (+ mesures de rythme)
  python3 -I scenes/s03_best_of.py png [f …]  images de contrôle + planche-contact

Musique : « Chillin' With My Friends » (Eric Matyas, Soundimage) = la musique du bot du serveur (elle plante à la sc. même) ;
à la télé, le jingle du best-of « Deliciously Sour » (Matthew Pablo, CC-BY 3.0), coupé sec sur le clic.
"""
import os, sys, math, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import backdrop  # noqa: F401  À IMPORTER EN PREMIER : sinon decor_ecole s'enregistre par-dessus les décors intérieurs
from engine import kit, ui, decor_interieurs as di
from engine import s03_bestof as sb
from engine.gfx import W, H
from engine.director import FPS

# consigne de l'utilisateur : « rapide pour les combats, PAS rapide pour les dialogues, rallonge un peu »
kit.TEMPO_DIALOGUE = 1.3
kit.PAUSE_DIALOGUE = 15

NOM = 's03'
ANS = 3                                   # âge du serveur (« [X] ans » : à faire valider, structure §11)
N_IMAGES = 3418                           # dernier plan (rires devant la télé) : 60 images
MUSIQUE = 'assets/music/libres/02_soiree_potes/chillin_with_my_friends.mp3'
JINGLE = 'work/s03/deliciously_sour_48k.wav'        # converti depuis assets/music/libres/02_soiree_potes/deliciously_sour.mp3
JINGLE_SRC = 'assets/music/libres/02_soiree_potes/deliciously_sour.mp3'

# étalonnage : soirée chaude mais NEUTRE et lisible (retour de l'utilisateur : « très orange ») — le décor 'soir' sort déjà
# chaud (ambiance '#b8988a' + lampes '#ffc070') : on rééquilibre le décor seul vers le neutre (bleu remonté, rouge baissé,
# saturation un peu baissée), blancs presque blancs ; les persos gardent leurs vraies couleurs (contour lumineux crème
# discret au lieu de l'orange de la cour) ; la lueur de la télé reste.
GRADE_S03 = dict(sat=0.89, con=1.30, mul=(1.13, 0.915, 0.74), curve=0.45, pivot=0.5, shadows=(12, 2, -2), highlights=(9, 6, -1),
                 floor=(0.55, 0.55, (30, 18, 20)))
RIM_S03 = dict(kit.RIM_CHAUD, color='#ffe8cc', amt=0.4, halo=0.10)

# plan des persos dans #général (vue 'general', d = 0) ; Ashura apparaît debout sur le canapé (y 13, d 44)
X = dict(ink=-330.0, luna=-160.0, erzo=-95.0, darky=-25.0, sasaki=40.0, evan=105.0, hanane=170.0, ashura=-58.0)
FACE = dict(ink=1, luna=1, erzo=1, darky=1, sasaki=-1, evan=-1, hanane=-1, ashura=-1)
POSE0 = dict(ink='de_dos', luna='neutre_bras_croises', erzo='neutre_3_4_calme', darky='neutre', sasaki='neutre_profil',
             evan='neutre_profil', hanane='neutre_poings_sur_hanches', ashura='bras_croises')
STATUT = dict(darky='râleur officiel', hanane='a créé le serveur', erzo='ancien staff', evan='le plus rapide du serveur',
              luna='trouve tout très bien', ashura='ne marche jamais', sasaki="s'occupe des bots", ink='lit les logs')
# PNJ en papier découpé au fond (x, d, hauteur, couleur, pseudo, forme, regard)
PNJ = [(-430.0, 118.0, 31.0, '#9ab0d8', 'Kévin', 0, 1), (-372.0, 126.0, 29.0, '#e8a0b0', 'Inès', 2, -1),
       (124.0, 112.0, 30.0, '#a8d8a0', 'Yanis', 1, 1), (176.0, 122.0, 28.0, '#f0c890', 'Lola', 2, -1),
       (372.0, 116.0, 31.0, '#c0a8e0', 'Tom', 0, -1)]
# canapé vu de dos (vue 'tele') : la bande assise devant la télé
TELE_X = dict(luna=-66.0, darky=-40.0, sasaki=-14.0, erzo=12.0, hanane=38.0, evan=64.0)
TELE_DOS = dict(luna='de_dos', darky='de_dos', sasaki='de_dos_debout', erzo='de_dos', hanane='de_dos', evan='de_dos')


def build():
    cartes = sb.cartes_tele(ANS)
    D, S = kit.scene(images=N_IMAGES, vue=di.bg('general', 'soir'), lumiere='crepuscule')
    D.bg['grade'] = dict(GRADE_S03)
    A = {}
    for k in X:
        A[k] = kit.acteur(D, k, X[k], face=FACE[k], d=44.0 if k == 'ashura' else (10.0 if k == 'ink' else 0.0), pose=POSE0[k])
    A['ashura'].y = 13.0; A['ashura'].visible = False
    A['hanane'].visible = False
    EA = kit.acteur(D, 'evan_alt', X['evan'], face=-1, pose='rire_tete_en_arriere'); EA.visible = False
    for a in list(A.values()) + [EA]:
        S.rim(a, **RIM_S03)
    I, L, K, DK, SK, E, HN, AS = (A[k] for k in ('ink', 'luna', 'erzo', 'darky', 'sasaki', 'evan', 'hanane', 'ashura'))
    st = dict(vue='general', tv=None, tv_fx=None, alarme=False, rires=[], decals=[], lueur=0.0)

    kit.musique(D, MUSIQUE, debut_s=1.0, db=0.0, fondu_in=0.3, fondu_out=0.2, cles=[(0, 0.0)])
    cles = D.kit['musique']['cles']

    # ------------------------------------------------------------------ outils
    def habille():
        """effets du décor à remettre après chaque coupe (les coupes du kit arrêtent les effets du plan précédent)"""
        if st['vue'] == 'general':
            z_plan = D.kit['tl']['coupes'][-1]['z'] if D.kit['tl']['coupes'] else 5.0
            # les PNJ en papier : seulement dans les plans larges (en gros plan ils faisaient des taches floues
            # énormes à côté des visages)
            for (x, d, h, col, nom, forme, face) in (PNJ if z_plan <= 8.0 else ()):
                D.fx('s03_pnj', 900, 'under', x=x, d=d, h=h, col=col, nom=nom, forme=forme, face=face, f0=D.f, rires=list(st['rires']))
            if st['tv']: di.ecran(D, 900, st['tv'], vue='general', lueur=0.45)
            if st['alarme']: di.alarme(D, 900, 'general', force=0.8, periode=12, layer='over')
        else:
            di.premier_plan(D, 900, 'tele', 'soir', objets=[('canape_dos', 0.0, -14.0)])
            st['tv_fx'] = di.ecran(D, 900, st['tv'] or 'eteint', vue='tele', lueur=1.0)

    def tv(contenu):
        st['tv'] = contenu
        if st['vue'] == 'tele':
            if st['tv_fx'] is not None: D.stop_fx(st['tv_fx'])
            st['tv_fx'] = di.ecran(D, 900, contenu, vue='tele', lueur=1.0)

    def vue_general(dof=None):
        if st['vue'] != 'general':
            kw = {'dof': dof} if dof else {}
            g = D.bg.get('grade')
            kit.decor(D, di.bg('general', 'soir', **kw)); D.bg['grade'] = g
            D.decals = tuple(st['decals'])
            for k, a in A.items():
                a.x = X[k]; a.y = 13.0 if k == 'ashura' else 0.0; a.d = 44.0 if k == 'ashura' else (10.0 if k == 'ink' else 0.0)
                a.face = FACE[k]; a.visible = True; a.pose(POSE0[k])
            st['vue'] = 'general'
        elif dof is not None:
            D.bg['dof'] = dof
        elif 'dof' in D.bg:
            D.bg.pop('dof')

    def vue_tele():
        g = D.bg.get('grade')
        kit.decor(D, di.bg('tele', 'soir')); D.bg['grade'] = g
        D.decals = ()
        for k, a in A.items():
            if k in TELE_X:
                a.x = TELE_X[k]; a.y = 13.0; a.d = 0.0; a.visible = True; a.pose(TELE_DOS[k])
            else:
                a.visible = False
        AS.visible = True; AS.x = 104.0; AS.y = 0.0; AS.d = 6.0; AS.pose('dos_tourne')      # Ashura ne s'assoit pas
        EA.visible = False
        st['vue'] = 'tele'

    def coupe(fn, *args, **kw):
        r = fn(D, *args, **kw)
        habille()
        return r

    def plan_tele(z=5.2, cx=-4.0, cy=None, duree=60, pousse=1.04, label='télé'):
        vue_tele()
        r = kit._coupe(D, 'large', label, cx, cy if cy is not None else 44.0, z, 30.0, duree, True, pousse)
        habille()
        return r

    def cadre_d(a, h_ecran=0.34, sx=0.5, tete=0.14, hc=30.0, duree=90, pousse=1.03, plan='gros', label=None):
        """cadrage d'un perso posé à la profondeur a.d (bouton au mur, table du gâteau) : sa hauteur debout = h_ecran de l'écran"""
        from engine import decor_ecole as de
        kit._annule_triche(D)
        s = h_ecran * H / kit.hauteur_debout(a)
        d = a.d
        z = s
        for _ in range(6):
            Dd = de.distance('general', z); z = s * (Dd + d) / Dd
        cy2 = a.y + kit.hauteur_debout(a) - (0.5 - tete) * H / s
        cy = hc + (cy2 - hc) * s / z
        cx = a.x - (sx - 0.5) * W / s
        D.kit['sx_parle'] = sx; D.kit['cadre'] = a
        r = kit._coupe(D, plan, label or f'{a.char} (profondeur {d:.0f})', cx, cy, z, hc, duree, True, pousse)
        habille()
        return r

    def gp(a, **kw):
        """gros plan ; un perso posé en profondeur (Ashura sur le canapé, Evan sur la table) est ramené au plan 0 le temps
        du plan (triche annulée au cadrage suivant) : sa tête reste à sa hauteur"""
        kit._annule_triche(D)                   # sinon un 2e gros plan d'affilée lit la profondeur déjà trichée (0)
        d0 = a.d
        a.d = 0.0
        r = coupe(kit.gros_plan, a, **kw)
        if d0: D.kit['triche'][a] = (a.x, d0)
        return r

    def champ_d(parle, ecoute, **kw):
        kit._annule_triche(D)
        d0 = parle.d
        parle.d = 0.0
        r = coupe(kit.champ, parle, ecoute, **kw)
        if d0: D.kit['triche'][parle] = (D.kit['triche'].get(parle, (parle.x, d0))[0], d0)
        return r

    def etiq(who, dur=70, side=None):
        if side is None: side = 'r' if D.kit.get('sx_parle', 0.5) < 0.5 else 'l'
        D.ui('s03_etiquette', dur, who=who, role=ui.role_of(who), statut=STATUT[who], side=side, y=0.07)

    def rire_pnj(n):
        st['rires'].append((D.f, D.f + n))
        habille_rires()

    def habille_rires():
        for e in D.fxs:
            if e['kind'] == 's03_pnj': e['p']['rires'] = list(st['rires'])

    def alt(on, pose='rire_tete_en_arriere'):
        """Evan : planche complémentaire (rire) à la place de la principale, même place, même regard"""
        if on:
            EA.x, EA.y, EA.d, EA.face = E.x, E.y, E.d, E.face
            EA.visible = True; E.visible = False; EA.pose(pose)
        else:
            EA.visible = False; E.visible = True

    def mus(f, db):
        cles.append((int(f), float(db)))

    def jingle(start_s, dur_s, vol=0.55, fi=0.05, fo=0.05):
        e = D.sfx(JINGLE, vol, start=start_s, dur=dur_s, fi=fi, fo=fo, pan=0.0)
        e['tag'] = 'tele'
        return e

    def snd(nom, vol=1.0, **kw):
        return kit.sfx(D, nom, vol, **kw)

    # ------------------------------------------------------------------ la scène
    def main():
        snd('ambiance/soiree/soiree_amis_salon_01', 0.16, dur=N_IMAGES / FPS, fi=0.4, fo=0.3)

        # 1. plan de groupe : la bande dans #général décoré (Ink de dos à ses logs, hors cadre)
        coupe(kit.plan_groupe, L, K, DK, SK, E, duree=40, label='établissement')
        yield 30
        # 2. Darky, gros plan + étiquette
        gp(DK)
        etiq('darky', 64)
        yield kit.replique(D, 'darky', 'Ce soir on regarde le best-of.', pose='main_tendue')
        # 3. plus serré : TRANQUILLE.
        gp(DK, taille=1.75, tete=0.04, pousse=1.0)
        D.cam.shake(10, 6)
        yield kit.replique(D, 'darky', 'TRANQUILLE.', pos='cri', pose='bras_tendu_poing')

        # 4. Hanane est en ligne : elle entre par la droite
        HN.visible = True; HN.x = 300.0; HN.face = -1
        coupe(kit.plan_large, 150.0, z=6.0, pieds=0.84, duree=40, label='Hanane entre')
        S.notify('hanane', 'est en ligne', dur=80)
        snd('tech/notifications/notif_gazouillis_01', 0.7)
        HN.play('marche', fps=18, loop='loop')
        D.go(D.move(HN, x=X['hanane'], dur=16, e='out'))
        yield 16
        HN.pose('neutre_poings_sur_hanches')
        yield 8
        # 5. Erzo : LA FONDATRICE !
        K.face = 1
        gp(K)
        etiq('erzo', 46)
        yield kit.replique(D, 'erzo', 'LA FONDATRICE !', pos='cri', pose='montre_du_bras')
        # 6. Hanane : Ancienne.
        gp(HN)
        etiq('hanane', 44)
        yield kit.replique(D, 'hanane', 'Ancienne.', pose='yeux_fermes')

        # 7. plan à deux : la tape dans la main électrique
        E.face = 1; HN.face = -1
        E.pose('tend_la_main'); HN.pose('neutre_poings_sur_hanches')
        coupe(kit.plan_a_deux, E, HN, remplir=0.62, duree=70)
        etiq('evan', 52)
        n = kit.replique(D, 'evan', 'Tope là, la créatrice !', pose='tend_la_main', apres='tend_la_main')
        yield n - kit.PAUSE_DIALOGUE - 8
        HN.pose('pointe_du_doigt')
        ex0, ex1, ey0, ey1 = kit.bbox(E); hx0, hx1, hy0, hy1 = kit.bbox(HN)
        gap = hx0 - ex1                                  # main d'Evan (bord droit) contre le doigt d'Hanane (bord gauche)
        D.go(D.move(HN, dx=-gap - 1.0, dur=3, e='out'))
        snd('combat/whoosh/whoosh_rapide_01', 0.5, at=HN)
        yield 3
        cxh = ex1 + 0.5; cyh = E.y + 15.5
        kit.impact(D, HN, E, 2, 'tape dans la main : étincelle verte (léger)')
        snd('combat/coups/claque_poignet_01', 0.9, at=E, coup=2)
        snd('puissance/electricite/arc_electrique_01', 0.8, at=E)
        D.fx('hit', 5, x=cxh, y=cyh, r=17, scheme='green', ang=180, streaks=9)
        D.fx('sparks', 14, x=cxh, y=cyh, n=14, speed=5, scheme='green', ang=180, spread=120)
        D.fx('bolt', 9, x=cxh, y=cyh, x2=E.x - 2, y2=E.y + 24, scheme='green', n=3)
        D.flash(2, color=(170, 255, 190), alpha=0.22)
        E.flash(3, 1.0); E.jit = 2.0
        D.cam.shake(15, 4)
        yield from D.hitstop(3)
        E.play('sursaut', fps=10, loop='once')
        D.go(D.move(E, dx=-11.0, dur=6, e='out'))
        D.fx('puff', 26, x=E.x - 4, y=E.y + 32, kind='smoke_m', scale=0.55, vy=0.7)
        snd('puissance/electricite/gresillement_01', 0.5, at=E)
        yield 12
        # 8. gros plan Evan qui fume
        E.pose('choque')
        gp(E)
        D.fx('puff', 30, x=E.x + 2, y=E.y + 33, kind='smoke_m', scale=0.7, vy=0.8)
        D.fx('sparks', 10, x=E.x + 8, y=E.y + 20, n=5, speed=2.5, scheme='green', spread=180)
        yield 6
        yield kit.replique(D, 'evan', "…J'sens plus ma main.", pose='choque')
        # 9. Hanane, gênée
        HN.pose('main_levee_pres_du_visage')
        gp(HN)
        D.fx('bolt', 12, x=HN.x - 9, y=HN.y + 24, r=5, n=2, scheme='green', alpha=0.8)
        snd('puissance/electricite/gresillement_02', 0.35, at=HN)
        yield kit.replique(D, 'hanane', 'Pardon. Ça m\'arrive encore.', pose='main_levee_pres_du_visage')

        # 10. le canapé : Ashura apparaît, Luna sursaute
        AS.visible = False; L.face = 1; L.pose('neutre_bras_croises')
        coupe(kit.plan_large, -105.0, z=6.4, pieds=0.84, duree=40, label='canapé : Ashura apparaît')
        yield 8
        AS.visible = True; AS.face = -1
        AS.play('chaos_control_reapparition_sol', fps=14, loop='once')
        D.fx('puff', 14, x=AS.x, y=AS.y + 6, kind='dark_l', scale=0.45, d=AS.d)
        D.fx('ring', 9, 'under', x=AS.x, y=AS.y, r0=4, r1=30, flat=0.3, color=(40, 30, 230), width=2.5, d=AS.d)
        D.fx('sparks', 10, x=AS.x, y=AS.y + 14, n=10, speed=4, scheme='red', spread=200, d=AS.d)
        snd('puissance/teleportation/apparition_claque_01', 0.9, at=AS)
        yield 3
        L.pose('sursaut'); L.jit = 2.5
        D.cam.shake(8, 5)
        yield 16
        AS.pose('bras_croises')
        # 11. Luna l'engueule
        L.face = 1
        gp(L)
        etiq('luna', 58)
        yield kit.replique(D, 'luna', "Arrête d'apparaître comme ça !", pose='engueule_pointe_droite')
        # 12. Ashura, impassible
        gp(AS)
        etiq('ashura', 58)
        yield kit.replique(D, 'ashura', 'Je marche pas. Je me téléporte.', pose='bras_croises')
        # 12b. gag : il disparaît… et réapparaît sous le nez de Luna
        L.pose('neutre_bras_croises')
        coupe(kit.plan_large, -105.0, z=6.4, pieds=0.84, duree=40, label='gag téléportation')
        AS.play('chaos_control_disparition_sol', fps=16, loop='once')
        snd('puissance/teleportation/disparition_pop_01', 0.8, at=AS)
        yield 6
        D.fx('streak', 6, x=AS.x, y=AS.y + 16, x2=L.x + 20, y2=16, w=4, scheme='red')
        AS.visible = False
        yield 3
        AS.visible = True; AS.d = 0.0; AS.y = 0.0; AS.x = L.x + 21; AS.face = -1
        AS.play('chaos_control_reapparition_sol', fps=16, loop='once')
        D.fx('puff', 12, x=AS.x, y=6, kind='dark_l', scale=0.4)
        snd('puissance/teleportation/apparition_claque_02', 0.9, at=AS)
        yield 2
        L.pose('cri_choc_comique'); L.jit = 3.0
        D.cam.shake(12, 6)
        yield 16
        AS.pose('bras_croises')
        yield 6
        AS.x = X['ashura']; AS.y = 13.0; AS.d = 44.0          # (il retourne sur le canapé entre deux plans)

        # 13. le bouton « APPUYER ICI »
        SK.x = 292.0; SK.d = 142.0; SK.y = 0.0; SK.face = 1; SK.pose('hm_bouche_ouverte')
        cadre_d(SK, h_ecran=0.24, sx=0.40, tete=0.30, duree=60, plan='large', label='le bouton APPUYER ICI')
        D.bg['dof'] = 0.6
        etiq('sasaki', 58, side='r')
        yield 12
        SK.play('decolle', fps=14, loop='once')
        snd('combat/whoosh/whoosh_moyen_01', 0.4, at=SK)
        yield 5
        SK.play('vol_stationnaire', fps=16, loop='loop')
        D.go(D.move(SK, y=27.0, dur=12, e='out'))
        yield 12
        SK.pose('main_tendue_devant_lui')
        x0, x1, y0, y1 = kit.bbox(SK)
        D.go(D.move(SK, dx=(di.GEN_BOUTON['x'] - 2) - x1, dur=3, e='out'))
        yield 3
        snd('tech/clavier/clic_bouton_01', 1.0, at=SK)
        st['alarme'] = True
        di.alarme(D, 900, 'general', force=0.8, periode=12, layer='over')
        al_ev = snd('tech/alarmes/alarme_incendie_01', 0.75, dur=12.0, fo=0.02)
        D.flash(3, color=(40, 40, 255), alpha=0.25)
        yield 10
        # 14. Darky : BORDEL SASAKI !!!
        gp(DK)
        D.cam.shake(12, 8)
        yield kit.replique(D, 'darky', 'BORDEL SASAKI !!!', pos='cri', geste='crie_poings_leves', fps=6, apres='poings_au_ciel_dents_serrees')
        # 15. Sasaki, la main devant la bouche
        SK.y = 0.0; SK.face = -1; SK.pose('oups_main_devant_la_bouche')
        gp(SK)
        yield kit.replique(D, 'sasaki', 'Y avait marqué appuyer ici…', pose='oups_main_devant_la_bouche')
        # 16. Evan : coup de pied sauté dans le bouton (moyen : anticipation, arrêt 5, secousse ±30, étoile + nuage, débris)
        E.x = X['evan']; E.face = 1; E.pose('sur_de_lui_yeux_mi_clos')
        gp(E, pousse=1.0)
        yield 9
        SK.visible = False
        bx, by = di.GEN_BOUTON['x'], di.GEN_BOUTON['y']
        E.d = 140.0; E.y = 0.0; E.x = bx - 28.0; E.face = 1
        rb = cadre_d(E, h_ecran=0.24, sx=0.52, tete=0.30, duree=50, plan='large', label='coup de pied dans le bouton')
        from engine import decor_ecole as de
        kb = de.distance('general', rb['z']); kb = kb / (kb + 140.0)
        # pendant le bond la caméra monte avec lui : le bouton passe à 36 % du haut (au lieu de ~13 %), sinon la secousse
        # et le punch de l'impact le sortaient du cadre par le haut
        cy_btn = 30.0 + ((by - 0.14 * H / (rb['z'] * 1.08 * kb)) - 30.0) * kb
        D.kit['cadre'] = None
        D.bg['dof'] = 0.6
        E.x = 150.0
        E.play('sprint', fps=24, loop='loop'); E.trail_n = 4; E.trail_alpha = 0.45
        D.fx('lines_d', 8, 'screen', ang=0, n=26, speed=60, len=260, thick=3, alpha=0.5, fadeout=4)
        snd('combat/whoosh/dash_ultra_rapide_01', 0.8, at=E)
        D.go(D.move(E, x=262.0, dur=5, e='lin'))
        yield 5
        # bond : il monte vers le bouton (y 47 au mur)
        E.play('coup_de_pied_nonchalant', fps=12, loop='once')
        E.trail_n = 0
        D.go(D.move(E, x=bx - 21.0, y=by - 15.0, dur=8, e='out'))
        snd('combat/whoosh/whoosh_moyen_03', 0.7, at=E)
        D.cam.to(8, 'out', zmul=1.08, cy=cy_btn)
        yield 8
        x0_, x1_, _, _ = kit.bbox(E)                     # contact au pixel : le bout du pied sur le bouton
        E.x += (bx - 2.5) - x1_; E.px = E.x
        kit.impact(D, E, 'bouton', 3, 'coup de pied sauté dans le bouton (moyen)')
        snd('combat/metal/metal_choc_01', 1.0, at=E, coup=3)
        snd('puissance/electricite/court_circuit_01', 0.8, at=E)
        snd('puissance/verre/eclats_retombent_01', 0.6, at=E)
        al_ev['dur'] = max(0.1, (D.f - al_ev['f']) / FPS)
        st['alarme'] = False
        for e in D.fxs:
            if e['kind'] == 'int_alarme': D.stop_fx(e)
        D.fx('hit', 6, x=bx - 2, y=by, r=30, scheme='blue', ang=10, streaks=12, d=140.0)
        D.fx('puff', 14, x=bx, y=by, kind='white_m', scale=0.9, d=145.0)
        D.fx('sparks', 16, x=bx, y=by, n=18, speed=6, scheme='fire', ang=180, spread=150, d=140.0)
        D.fx('debris', 30, x=bx, y=by, n=10, speed=5, ang=160, spread=90, pal='metal', d=140.0)
        D.fx('ring', 8, x=bx, y=by, r0=4, r1=28, flat=1.0, width=2.5, d=140.0)
        st['decals'].append(('mur_impact', float(bx), float(by), 16.0, 9001))
        D.decals = tuple(st['decals'])
        D.flash(2, alpha=0.3)
        D.cam.shake(30, 6); D.cam.punch(0.08)
        E.jit = 1.0
        yield from D.hitstop(5)
        D.go(D.move(E, x=bx - 30.0, y=0.0, dur=9, e='in'))
        D.cam.to(12, 'io', cy=rb['cy'])                  # elle redescend avec lui
        E.pose('bondit_poing_leve', air=True)
        yield 9
        E.pose('accroupi_atterrissage_de_face')
        D.fx('puff', 12, x=E.x + 6, y=0, kind='dust_s', d=140.0); D.fx('puff', 12, x=E.x - 6, y=0, kind='dust_s', flip=True, d=140.0)
        snd('combat/pas/atterrissage_bois_01', 0.7, at=E)
        D.fx('sparks', 20, x=bx, y=by - 3, n=6, speed=2, scheme='fire', spread=60, ang=270, d=145.0)
        yield 7
        E.face = -1; E.pose('geste_cool')
        yield 6
        # 17. Evan : Réglé.
        gp(E)
        yield kit.replique(D, 'evan', 'Réglé.', pose='geste_cool')
        # 17b. Darky : le mur
        DK.face = 1
        gp(DK)
        yield kit.replique(D, 'darky', "T'as pété le mur, abruti.", pose='bras_ouverts_exaspere')
        E.d = 0.0; E.x = X['evan']; SK.visible = True; SK.x = X['sasaki']; SK.d = 0.0; SK.y = 0.0
        D.bg.pop('dof', None)

        # 18. la télé : l'intro du best-of (la bande de dos sur le canapé)
        tv(cartes['intro'])
        plan_tele(z=4.6, cx=-2.0, duree=56, pousse=1.06, label='télé : intro du best-of')
        j1 = jingle(0.0, 23.0, vol=0.6, fi=0.02, fo=0.6)
        mus(D.f - 1, 0.0); mus(D.f + 4, -15.0)
        rire_pnj(1)
        yield 26
        tv(cartes['ashura'])
        snd('tech/notifications/pop_instrument_01', 0.4)
        yield 26
        # 19. Ashura vexé
        vue_general()
        AS.face = 1
        gp(AS)
        yield kit.replique(D, 'ashura', "Pourquoi t'as mis dans l'intro que j'aimais les latinos ?", pose='pointe_du_doigt')
        # 20. champ Evan (amorce Ashura)
        E.face = -1
        coupe(kit.champ, E, AS)
        yield kit.replique(D, 'evan', "T'aimes pas les kiki brésiliens ?", pose='satisfait_mains')
        # 21. contrechamp Ashura
        champ_d(AS, E)
        yield kit.replique(D, 'ashura', 'Je suis staff. Je peux te mute.', pose='neutre_tete_haute')
        # 22. champ Evan
        coupe(kit.champ, E, AS)
        yield kit.replique(D, 'evan', "Et moi j'suis proprio. Je peux te retirer ton staff.", pose='index_pointe_cool')
        # 23. tout le monde rit (la blague reviendra faire mal)
        AS.face = 1
        for a, p in ((K, 'tete_renversee'), (SK, 'de_face_joie'), (HN, 'yeux_fermes'), (AS, 'bras_croises')):
            a.pose(p)
        alt(True)
        coupe(kit.plan_groupe, L, K, DK, SK, E, HN, marge=0.05, duree=46, label='tout le monde rit')
        L.play('rire', fps=8, loop='once'); DK.play('rire', fps=8, loop='once')
        rire_pnj(44)
        snd('ambiance/rires/gloussements_groupe_01', 0.9, dur=2.6, fo=0.6)
        snd('voix/generique/rire_homme_01', 0.55, at=DK, dur=1.6, fo=0.4)
        snd('voix/generique/rire_femme_01', 0.5, at=L, dur=1.6, fo=0.4)
        yield 42
        # 23b. Ashura, bras croisés, vexé
        alt(False); E.pose('neutre_profil')
        AS.face = 1; AS.pose('yeux_fermes_tete_basse')
        gp(AS, pousse=1.0)
        yield 36                                       # réaction muette : la blague reviendra faire mal
        L.pose('neutre_bras_croises'); DK.pose('neutre')

        # 24. la télé : Erzo… quatre secondes
        tv(cartes['erzo'])
        plan_tele(z=7.2, cx=-4.0, cy=50.0, duree=40, pousse=1.05, label='télé : Erzo, quatre secondes')
        yield 22
        tv('neige')
        snd('tech/glitch/interference_hf_01', 0.35, dur=0.3)
        yield 3
        tv(cartes['evan'])
        yield 19
        # 25. Erzo : C'EST TOUT ?!
        vue_general()
        K.face = 1
        gp(K, pousse=1.0)
        D.cam.shake(10, 6)
        yield kit.replique(D, 'erzo', "C'EST TOUT ?!", pos='cri', pose='parle_bouche_ouverte')
        # 26. il vient coller la caméra (très gros plan, poing vers nous)
        K.pose('menace_poing_camera')
        gp(K, taille=1.9, tete=0.0, pousse=1.06)
        snd('combat/whoosh/whoosh_moyen_05', 0.7, at=K)
        D.cam.punch(0.12)
        yield kit.replique(D, 'erzo', "J'suis pas assez dans la vidéo !", pose='menace_poing_camera')
        # 27.
        K.pose('explique_bras_ouverts')
        gp(K)
        yield kit.replique(D, 'erzo', "Moi je l'aurais mieux monté.", pose='explique_bras_ouverts')
        # 28. Evan moqueur
        E.face = -1
        gp(E)
        yield kit.replique(D, 'evan', 'Et comment ? Monsieur je sais tout faire.', pose='sur_de_lui_yeux_mi_clos')
        # 29. Luna, yeux fermés, bras croisés
        gp(L)
        yield kit.replique(D, 'luna', 'Moi je trouve que la vidéo était très bien.', pose='bras_croises_face_yeux_fermes')
        # 30. Hanane, blasée
        gp(HN)
        yield kit.replique(D, 'hanane', 'Tout ça pour ça.', pose='yeux_fermes')

        # 31. Evan saute sur la table du gâteau (la musique du bot repart, la télé baisse)
        E.face = 1; E.pose('neutre_profil')
        coupe(kit.plan_large, 175.0, z=5.2, pieds=0.86, duree=34, label='Evan saute sur la table')
        j1['dur'] = max(0.2, (D.f - j1['f']) / FPS + 0.4); j1['fo'] = 0.4
        mus(D.f, -15.0); mus(D.f + 10, 0.0)
        yield 4
        E.pose('bondit_poing_leve', air=True)
        snd('combat/whoosh/whoosh_rapide_02', 0.6, at=E)
        D.go(D.move(E, x=254.0, y=30.0, dur=14, e='io', arc=26.0))
        D.go(D.tween(E, 'd', 70.0, 14, 'io'))
        yield 14
        E.pose('accroupi_atterrissage_de_face')
        D.fx('puff', 12, x=E.x + 7, y=30, kind='dust_s', d=70.0); D.fx('puff', 12, x=E.x - 7, y=30, kind='dust_s', flip=True, d=70.0)
        snd('combat/pas/atterrissage_bois_02', 0.7, at=E)
        D.cam.shake(6, 4)
        yield 6
        E.pose('poing_leve_victoire')
        yield 4
        # 32. contre-plongée : le discours
        gp(E, tete=0.16, hc=8.0, pousse=1.05)
        yield kit.replique(D, 'evan', f'{ANS} ans, bande de bâtards.', pose='poing_leve_victoire')
        gp(E, taille=1.25, tete=0.06, hc=8.0, pousse=1.04)
        yield kit.replique(D, 'evan', "Ce serveur, c'est vous.", pose='pouce_leve_de_face')
        # 33. ils l'acclament
        for a, p in ((DK, 'poing_leve'), (K, 'victoire_poing_leve'), (HN, 'yeux_fermes'), (AS, 'bras_croises'), (L, 'rire_tete_renversee')):
            a.pose(p)
        SK.pose('saute_de_joie', air=False); SK.y = 5.0
        coupe(kit.plan_groupe, L, K, DK, SK, HN, marge=0.06, duree=34, label='acclamations')
        rire_pnj(32)
        snd('ambiance/foule_reactions/acclamations_ados_01', 0.8, dur=1.9, fo=0.5)
        yield 26
        # 34. le bot de musique plante
        f_crash = D.f
        for i in range(6):
            mus(f_crash + 2 * i, -38.0 if i % 2 == 0 else -4.0)
        mus(f_crash + 12, -80.0)
        snd('tech/glitch/interference_gsm_01', 0.7, dur=0.6, fo=0.1)
        snd('tech/machines/extinction_machine_01', 0.6)
        D.glitch(3, amt=0.35)
        S.notify(None, "s'est déconnecté", dur=90, title='Bot Musique', role='membre')
        yield 8
        SK.y = 0.0; SK.pose('neutre_profil'); SK.face = -1
        for a, p in ((DK, 'neutre'), (K, 'neutre_3_4_calme'), (L, 'surprise_de_face'), (HN, 'regard_en_coin')):
            a.pose(p)
        E.pose('choque'); E.face = -1
        gp(E, tete=0.16, hc=8.0, pousse=1.0)
        yield 26
        # 35. Darky : bordel, qu'est-ce qu'il se passe encore (comme dans sa vidéo) -> Sasaki, règle ce problème.
        DK.face = 1
        gp(DK)
        yield kit.replique(D, 'darky', "Bordel… qu'est-ce qu'il se passe encore ?", pose='bras_au_ciel')
        gp(DK, taille=1.5, tete=0.06, pousse=1.0)
        yield kit.replique(D, 'darky', 'Sasaki, règle ce problème.', pose='pointe_du_doigt')
        E.d = 0.0; E.y = 0.0; E.x = X['evan']; E.pose('neutre_profil')
        coupe(kit.plan_a_deux, DK, SK, remplir=0.66, duree=70)
        yield kit.replique(D, 'darky', "C'est toi qui t'occupes des bots.", pose='pointe_du_doigt', apres='neutre')
        SK.pose('pouce_leve')
        yield 4
        # 36. le téléphone : le message piégé
        SK.pose('neutre_profil')
        gp(SK, label='insert : téléphone (Nitro)')
        D.ui('s03_tel', 46, mode='nitro', voile=0.72, zoom=0.98, pousse=0.0015)
        snd('tech/notifications/kalimba_deux_notes_01', 0.8)
        jingle(45.0, 30.0, vol=0.32, fi=0.8, fo=0.0)
        yield 46
        # 37. Ink, de dos, sans se retourner
        gp(I)
        etiq('ink', 80)
        yield kit.replique(D, 'ink', 'Sasaki. Tu cliques sur rien sans me demander.')
        # 38. Sasaki : Oui oui.
        gp(SK)
        yield kit.replique(D, 'sasaki', 'Oui oui.', pose='pouce_leve', dur=46)
        # 39. la fenêtre d'autorisation (hors champ, ils rient devant la télé)
        gp(SK, label='insert : fenêtre Autoriser')
        D.ui('s03_tel', 36, mode='auth', voile=0.72, zoom=0.98, t_fen=0, doigt=(16, None), pousse=0.002)
        snd('tech/clavier/bouton_interface_03', 0.6)
        snd('ambiance/rires/gloussements_groupe_01', 0.55, dur=4.6, fi=0.3, fo=0.5)
        rire_pnj(140)
        yield 36
        # 40. très gros plan : la fenêtre rouge dans ses yeux
        SK.face = -1; SK.pose('de_face_neutre')
        fr = SK.sh.frame(SK.gk, SK.faces, SK.air)
        k = SK.sh.scale

        def wpt(px, py):
            return (SK.x + SK.face * (px - fr.ax) * k, SK.y + (fr.ay - py) * k)
        yeux = [wpt(12.5, 11.0), wpt(15.5, 11.0)]
        vis = wpt(14.0, 12.0)
        zf = 0.62 * W / (16 * k)
        kit._annule_triche(D)
        kit._coupe(D, 'gros', 'très gros plan : les yeux de Sasaki', vis[0], vis[1] + 1.0, zf, SK.y + 20, 36, True, 1.05)
        habille()
        D.fx('s03_reflet', 36, 'over', yeux=yeux, px=k, visage=(vis[0], vis[1], 9.0), amt=1.0)
        snd('ambiance/coeur/battement_coeur_unique_01', 0.9)
        snd('voix/generique/rire_homme_01', 0.45, dur=1.4, fo=0.3)
        yield 18
        snd('ambiance/coeur/battement_coeur_unique_02', 0.9)
        yield 18
        # 41. le doigt : clic.
        SK.pose('neutre_profil')
        gp(SK, label='insert : le doigt')
        D.ui('s03_tel', 30, mode='auth', voile=0.85, zoom=2.25, foc=(sb.PH_W / 2 + 140, 705.0), t_fen=-10, doigt=(0, 16), dx=-60, dy=40)
        yield 16
        f_clic = D.f
        snd('tech/clavier/clic_bouton_01', 1.0)
        snd('tech/clavier/interrupteur_lampe_01', 0.5)
        for e in D.audio:                               # coupure sèche : la télé (le jingle) s'arrête sur le clic
            if e.get('tag') == 'tele' and e['f'] <= f_clic:
                e['dur'] = max(0.05, min(e.get('dur', 999.0), (f_clic - e['f']) / FPS)); e['fo'] = 0.01
        mus(f_clic, -80.0)
        yield 14
        # 42. hors champ, tout le monde rit devant la télé
        tv(cartes['evan'])
        plan_tele(z=4.4, cx=-2.0, duree=60, pousse=1.02, label='ils rient devant la télé')
        D.fx('flare', 40, 'over', x=TELE_X['sasaki'] + 6, y=34.0, size=10, scheme='red', halo=0.6)
        snd('ambiance/rires/gloussements_groupe_01', 0.75, dur=2.2, fo=0.8)
        snd('voix/generique/rire_femme_01', 0.4, dur=1.5, fo=0.5)
        print(f'  [s03] dernier plan à l image {D.f} (N = {D.N}, reste {D.N - D.f})')
        yield D.N - D.f

    D.run(main())
    return D


def mesures(D):
    """contacts/s, coupes/min, durée moyenne des plans, trous entre répliques"""
    tl = D.kit['tl']
    dur = D.N / FPS
    cs = sorted({c['image'] for c in tl['coupes']})
    rep = sorted(tl['repliques'], key=lambda r: r['image'])
    trous = [(b['image'] - (a['fin_image'])) / FPS for a, b in zip(rep, rep[1:])]
    for a, b in zip(rep, rep[1:]):
        if b['image'] - a['fin_image'] > 9 + kit.PAUSE_DIALOGUE: print(f"    trou {(b['image'] - a['fin_image']) / FPS:.2f} s : {a['texte'][:30]!r} ({a['fin_image']}) -> {b['texte'][:30]!r} ({b['image']})")
    m = dict(duree_s=round(dur, 2), coupes=len(cs), coupes_par_min=round(len(cs) / dur * 60, 1),
             plan_moyen_s=round(dur / max(1, len(cs)), 2), contacts=len(tl['impacts']),
             contacts_par_s=round(len(tl['impacts']) / dur, 3), repliques=len(rep),
             trou_max_s=round(max(trous), 2) if trous else 0, trous_sup_0_3=[round(t, 2) for t in trous if t > 0.3],
             fin_derniere_replique=round(rep[-1]['fin_image'] / FPS, 2) if rep else 0)
    print('  MESURES', json.dumps(m, ensure_ascii=False))
    return m


def _build_et_mesure():
    D = build()
    mesures(D)
    return D


def credit_jingle():
    p = os.path.join(ROOT, 'out', 'film', NOM + '_credits.txt')
    if not os.path.exists(p): return
    txt = open(p, encoding='utf-8').read()
    if 'Deliciously Sour' in txt: return
    add = ['', 'MUSIQUE À LA TÉLÉ (jingle du best-of)',
           '  « Deliciously Sour » — Matthew Pablo (www.matthewpablo.com), OpenGameArt.org',
           '    Licence : CC-BY 3.0 — https://creativecommons.org/licenses/by/3.0/',
           '    Page : https://opengameart.org/content/deliciously-sour',
           f'    Fichier : {JINGLE_SRC} (converti en WAV 48 kHz : {JINGLE}) ; extraits, fondus, coupé sec sur le clic.']
    open(p, 'a', encoding='utf-8').write('\n'.join(add) + '\n')


if __name__ == '__main__':
    kit.run(_build_et_mesure, NOM, fondu=(6, 0), titre='scène 3 — Le best-of')
    credit_jingle()
